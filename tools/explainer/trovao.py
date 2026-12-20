"""CuboLab: "Quão longe caiu esse raio?" (one clay town on the desk under a stormy clay sky).

Facts shown: light arrives almost at once; sound travels about 343 m a second in air, so about 1 km every
3 seconds: count the seconds from the flash to the thunder and divide by 3 to get km. Thunder in under 30 s means
the lightning is within about 10 km; if you can hear thunder, lightning is close enough to hit you: go indoors.
The sound is a teal ring of beads on the ground that grows from the strike at the true speed of sound for the
model's scale (2.4 model units = 1 km, so the ring grows 2.4 x 0.343 = 0.823 units a second, in real time).
Strike 1 (the hook, and the replay) is 9 s of sound away from VOCÊ (3,087 km ≈ 3 km); strike 2 is 3 s away
(1,029 km ≈ 1 km). Everything is a pure function of the frame index.
    python tools/explainer/trovao.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

bpy = kit.bpy
V = kit.Vector
END = 45.0
N = int(END * FPS)

# ---- timing (keep in step with trovao_overlay.py) ----
T_S1, T_S2, T_RE = 0.0, 11.4, 20.0          # the flashes: hook, the near one, the replay of the hook
D1, D2 = 9.0, 3.0                            # seconds of sound from each strike to VOCÊ
T_CAM1, T_CAM1B = 10.0, 11.2                 # in to the near strike
T_CAM2, T_CAM2B = 17.6, 19.4                 # back out for the replay
T_PUSH0, T_PUSH1 = 21.0, 29.0                # slow push towards VOCÊ while the ring comes in
T_CAM3, T_CAM3B = 30.6, 32.4                 # in to VOCÊ and the house
T_WALK0, T_WALK1, T_SHUT = 36.0, 38.2, 38.5
T_CARD = 40.0
BOLT_ON = 0.2
STRIKES = [(T_S1 - 0.04, "s1"), (T_S2, "s2"), (T_RE - 0.04, "s1")]

# ---- the model: 3 units = 1 km ----
KM = 2.4
C_SOUND = 0.343 * KM                          # ring growth, units per second
SW, SD = 12.0, 15.0                           # slab
YOU = (-1.2, -5.2)


def _away(ang, sec):
    d = C_SOUND * sec
    a = math.radians(ang)
    return (YOU[0] + d * math.sin(a), YOU[1] + d * math.cos(a))


P1 = _away(10.0, D1)                          # (0.09, 2.10): the lone tree in the far field
P2 = _away(64.0, D2)                          # (1.02, -4.12): the field by the fence
U1 = V(((YOU[0] - P1[0]) / (C_SOUND * D1), (YOU[1] - P1[1]) / (C_SOUND * D1), 0))     # from strike 1 to VOCÊ
POSTS = [(P1[0] + U1.x * KM * k, P1[1] + U1.y * KM * k) for k in (1, 2)]               # 1 km and 2 km from strike 1
TREE_H = 2.25
NB = 220                                      # beads in a ring
HOUSE = (-3.55, -4.75, 1.7, 1.4, 1.5)        # VOCÊ's house: x, y, w, d, h (door on the front, -y)
DOOR = (HOUSE[0], HOUSE[1] - HOUSE[3] / 2)


def since(t, where):
    """Seconds since the last flash of that strike, or None."""
    best = None
    for t0, s in STRIKES:
        if s == where and t >= t0 - 0.001:
            best = t - t0
    return best


def bolt_on(dt):
    """A strike shows for 5 frames, goes dark, then flickers back for 3 (lightning often re-strikes)."""
    return 0 <= dt < BOLT_ON or 0.3 <= dt < 0.42


def flash_env(dt):
    e = math.exp(-dt / 0.1) if 0 <= dt < 0.6 else 0.0
    if 0.3 <= dt < 0.8:
        e += 0.6 * math.exp(-(dt - 0.3) / 0.08)
    return e


def ring_state(t):
    """(centre, radius, strength) for the two rings; strength 0 = hidden."""
    out = {}
    for name, t0, c, dd in (("r1", T_RE if t >= T_RE - 0.05 else T_S1, P1, D1), ("r2", T_S2, P2, D2)):
        dt = t - t0
        if dt < 0:
            out[name] = (c, 0.0, 0.0)
            continue
        s = kit.ramp(dt, 0.0, 0.25) * (1 - kit.ramp(dt, dd + 0.6, dd + 1.6))
        out[name] = (c, C_SOUND * dt, s)
    return out


def secs(t):
    """The seconds counter: from the latest flash, stopped at the thunder."""
    if t < T_S2:
        return min(max(t - T_S1, 0.0), D1)
    if t < T_RE:
        return min(t - T_S2, D2)
    return min(t - T_RE, D1)


# ------------------------------------------------------------------------------------------------- building
def area(sc, name, pos, tgt, energy, size, col=(1.0, 0.9, 0.8)):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.color, d.size = energy, col, size
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (V(tgt) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def cloud(M, c, s, rng):
    cx, cy, cz = c
    for k in range(7):
        a = (k - 3) / 3.0
        r = s * (0.55 + 0.35 * (1 - abs(a)) + rng.uniform(-0.06, 0.06))
        b = kit.ball("cloud", (cx + a * s * 1.25, cy + rng.uniform(-0.2, 0.2), cz + 0.25 * s * (1 - abs(a)) + rng.uniform(-0.1, 0.1)),
                     r, M["cloud"] if k % 2 else M["cloud2"], 24)
        b.scale = (1.0, 0.8, 0.62)
    kit.ball("cloudBase", (cx, cy - 0.1, cz - 0.22 * s), s * 0.9, M["cloud3"], 24).scale = (1.9, 0.8, 0.35)
    for sx in (-0.6, 0.6):
        box("rod", (cx + sx * s, cy + 0.2, cz + 7), (0.035, 0.035, 14), M["dark"], 0.01)


def make_bolt(name, length, seed, M, width=0.13):
    """A zig-zag lightning bolt from (0, 0, length) down to (0, 0, 0), with two little branches."""
    rng = random.Random(seed)
    n = 7
    pts = [V((0, 0, length))]
    for k in range(1, n):
        z = length * (1 - k / n) + rng.uniform(-0.04, 0.04) * length
        side = 1 if k % 2 else -1
        pts.append(V((side * rng.uniform(0.05, 0.13) * length, rng.uniform(-0.03, 0.03) * length, z)))
    pts.append(V((0, 0, 0)))
    objs = []

    def seg(a, b, w):
        d = b - a
        o = box(name, tuple((a + b) / 2), (w, w, d.length + w * 0.9), M["bolt"], w * 0.4)
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        objs.append(o)
    for a, b in zip(pts, pts[1:]):
        seg(a, b, width)
    for k in (2, 4):
        a = pts[k]
        side = -1 if pts[k].x > 0 else 1
        b = a + V((side * 0.16 * length, 0, -0.12 * length))
        c = b + V((side * 0.04 * length, 0, -0.10 * length))
        seg(a, b, width * 0.6)
        seg(b, c, width * 0.45)
    e = kit.group(name, objs)
    e.scale = (0, 0, 0)
    return e


def house(M, x, y, w, d, h, wall, roof, rot=0.0):
    objs = [box("house", (0, 0, 0.03 + h / 2), (w, d, h), wall, 0.06)]
    for s in (-1, 1):                                  # a gable roof from two slanted slabs
        r = box("roof", (0, s * d * 0.26, 0.03 + h + d * 0.2), (w + 0.18, d * 0.62, 0.14), roof, 0.05)
        r.rotation_euler.x = -s * 0.62
        objs.append(r)
    objs.append(box("gable", (0, 0, 0.03 + h + 0.02), (w - 0.06, d * 0.5, 0.28), wall, 0.04))
    objs.append(box("win", (w * 0.22, -d / 2 - 0.01, 0.03 + h * 0.58), (0.26, 0.03, 0.26), M["winlit"], 0.01))
    g = kit.group("home", objs, (x, y, 0))
    g.rotation_euler.z = rot
    return g


def tree(M, x, y, s, rng):
    box("trunk", (x, y, 0.03 + 0.4 * s), (0.18 * s, 0.18 * s, 0.8 * s), M["shelf"], 0.04)
    for dz, w in ((0.95, 0.85), (1.3, 0.62), (1.58, 0.36)):
        box("leaf", (x, y, 0.03 + dz * s), (w * s, w * s, 0.42 * s), M["leaf"], 0.09, rot=rng.uniform(0, 1))


def build():
    rng = random.Random(42)
    sc, M = kit.start("B")
    M["_key"].data.energy = 0
    M["sky"] = mat("sky", (0.085, 0.10, 0.15))
    M["cloud"] = mat("cloud", (0.36, 0.38, 0.44))
    M["cloud2"] = mat("cloud2", (0.30, 0.32, 0.38))
    M["cloud3"] = mat("cloud3", (0.22, 0.24, 0.29))
    M["bolt"] = mat("bolt", (1, 1, 1), 0.5, emit=(0.80, 0.88, 1.0), strength=14, clay=0)
    M["grass"] = mat("grass", (0.36, 0.50, 0.27))
    M["grass2"] = mat("grass2", (0.30, 0.44, 0.22))
    M["road"] = mat("road", (0.42, 0.38, 0.34))
    M["winlit"] = mat("winlit", (1.0, 0.75, 0.40), emit=(1.0, 0.66, 0.30), strength=1.2, clay=0)
    M["gold"] = mat("gold", (0.88, 0.60, 0.12))
    O = dict(M=M)

    # ---- the slab, the field, the road ----
    box("base", (0, 0, -0.36), (SW + 0.3, SD + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (0, 0, -0.07), (SW + 0.12, SD + 0.12, 0.12), M["baseB"], 0.04)
    box("top", (0, 0, 0.0), (SW, SD, 0.06), M["grass"], 0.02)
    box("road", (0, -1.2, 0.035), (SW - 0.2, 0.9, 0.03), M["road"], 0.01)
    box("road2", (3.2, 2.3, 0.035), (0.8, 6.1, 0.03), M["road"], 0.01)
    for k in range(9):
        box("dash", (-5.0 + k * 1.25, -1.2, 0.052), (0.42, 0.07, 0.01), M["white"], 0.0)
    # tufts, away from the ring's path line and VOCÊ
    for k in range(44):
        gx, gy = rng.uniform(-5.7, 5.7), rng.uniform(-7.2, 7.2)
        lx = P1[0] + (gy - P1[1]) * (U1.x / U1.y) if U1.y else P1[0]
        if abs(gx - lx) < 0.7 or abs(gy + 1.2) < 0.6 or math.dist((gx, gy), YOU) < 1.0:
            continue
        box("tuft", (gx, gy, 0.08), (rng.uniform(0.12, 0.22), rng.uniform(0.1, 0.18), rng.uniform(0.08, 0.16)),
            M["grass2"], 0.03, rot=rng.uniform(0, 1))
    # fence by the near strike
    for k in range(7):
        box("post", (2.4 + k * 0.5, -2.85, 0.3), (0.08, 0.08, 0.56), M["shelf"], 0.02)
    for z in (0.22, 0.44):
        box("rail", (3.9, -2.85, z), (3.2, 0.05, 0.06), M["shelf"], 0.02)

    # ---- the sky behind ----
    box("sky", (0, 9.2, 10), (34, 0.4, 26), M["sky"], 0.0)
    for (cx, cy, cz, s) in ((-4.5, 7.4, 9.4, 1.8), (1.0, 6.6, 10.4, 2.2), (6.0, 7.6, 9.0, 1.6), (-1.5, 8.2, 12.0, 1.9),
                            (4.0, 8.0, 12.6, 1.7)):
        cloud(M, (cx, cy, cz), s, rng)

    # ---- the town ----
    walls = [M["white"], mat("wallB", (0.86, 0.70, 0.50)), mat("wallC", (0.62, 0.70, 0.72)), mat("wallD", (0.85, 0.55, 0.42))]
    roofs = [M["red"], mat("roofB", (0.40, 0.26, 0.20)), mat("roofC", (0.30, 0.38, 0.48))]
    homes = [(4.3, -0.1, 1.5, 1.2, 1.1, 0.1), (4.5, 4.4, 1.6, 1.3, 1.3, -0.2), (1.9, 6.3, 1.4, 1.1, 1.0, 0.15),
             (-3.7, 1.4, 1.6, 1.3, 1.2, -0.1), (-4.5, 4.6, 1.3, 1.1, 1.0, 0.2), (-2.0, 6.3, 1.5, 1.1, 1.1, 0.0),
             (-4.6, -2.4, 1.3, 1.1, 0.95, 0.15), (2.0, 0.6, 1.1, 1.0, 0.85, 0.3), (-4.9, 6.6, 1.0, 0.9, 0.8, 0.0),
             (4.9, 6.6, 1.1, 0.9, 0.9, -0.1), (-2.3, 3.0, 1.0, 0.9, 0.8, -0.25)]
    for k, (hx, hy, w, d, h, r) in enumerate(homes):
        house(M, hx, hy, w, d, h, walls[k % 4], roofs[k % 3], r)
    for (x, y, s) in ((-5.2, -0.4, 0.9), (5.3, 1.9, 1.0), (-0.3, 6.9, 0.8), (3.0, 5.6, 0.7), (-5.35, -6.55, 0.8),
                      (5.2, -6.4, 1.0), (-5.3, 3.0, 0.75), (2.8, -5.9, 0.7)):
        tree(M, x, y, s, rng)
    # the lone tall tree the first bolt hits, and its scorch mark
    px, py = P1
    box("trunk1", (px, py, 0.03 + 0.55), (0.2, 0.2, 1.1), M["shelf"], 0.05)
    for dz, w in ((1.2, 0.95), (1.65, 0.68), (2.0, 0.38)):
        box("leaf1", (px, py, dz), (w, w, 0.48), M["leaf"], 0.1, rot=rng.uniform(0, 1))
    kit.cyl("scorch2", (P2[0], P2[1], 0.04), 0.32, 0.02, mat("scorch", (0.12, 0.10, 0.08), 0.95), 24).scale = (1, 0.8, 1)

    # ---- VOCÊ's house (the door opens at the end) ----
    hx, hy, hw, hd, hh = HOUSE
    box("myhouse", (hx, hy, 0.03 + hh / 2), (hw, hd, hh), M["white"], 0.06)
    for s in (-1, 1):
        r = box("myroof", (hx, hy + s * hd * 0.26, 0.03 + hh + hd * 0.2), (hw + 0.18, hd * 0.62, 0.14), M["red"], 0.05)
        r.rotation_euler.x = -s * 0.62
    box("mygable", (hx, hy, 0.03 + hh + 0.02), (hw - 0.06, hd * 0.5, 0.28), M["white"], 0.04)
    dark = mat("doorway", (0.05, 0.035, 0.03), 0.9, clay=0)
    box("doorway", (DOOR[0], DOOR[1] - 0.01, 0.03 + 0.65), (0.56, 0.04, 1.3), dark, 0.02)
    box("doorTrim", (DOOR[0], DOOR[1] - 0.02, 1.38), (0.7, 0.06, 0.08), M["trim"], 0.02)
    door_p = box("door", (0.28, 0, 0.65), (0.54, 0.05, 1.28), M["shelf"], 0.03)
    knob = kit.ball("knob", (0.47, -0.05, 0.65), 0.035, M["gold"], 12)
    O["door"] = kit.group("doorHinge", [door_p, knob], (DOOR[0] - 0.28, DOOR[1] - 0.04, 0.03))
    win_m = kit.color_mat("window", emission=2.2, clay=False)
    O["window"] = box("mywin", (hx + 0.52, DOOR[1] - 0.01, 0.95), (0.36, 0.04, 0.36), win_m, 0.02)
    box("mywinFrame", (hx + 0.52, DOOR[1], 0.95), (0.46, 0.03, 0.46), M["trim"], 0.02)
    for k, (sx, sy) in enumerate(((-1.7, -5.9), (-2.3, -6.0), (-2.9, -5.85))):
        box("stone", (sx, sy, 0.05), (0.4, 0.32, 0.06), M["floor"][k % 2], 0.03, rot=rng.uniform(-0.4, 0.4))

    # ---- VOCÊ ----
    O["you"] = kit.person(M, rng, you=True)
    O["ring_you"] = kit.cyl("youRing", (0, 0, 0), 0.5, 0.03, M["accent"], 40)

    # ---- the sound rings (bead rings on the ground) ----
    O["rings"] = {}
    for name in ("r1", "r2"):
        O["rings"][name] = [box("bead", (0, 0, -30), (1.0, 0.1, 0.05), M["accent_glow"], 0.0) for _ in range(NB)]

    # ---- the km posts for the replay ----
    O["posts"] = []
    flag_m = kit.color_mat("flag", emission=0.0)
    for k, (x, y) in enumerate(POSTS):
        pole = box("kpole", (0, 0, 0.45), (0.06, 0.06, 0.9), M["dark"], 0.02)
        flag = box("kflag", (0.2, 0, 0.78), (0.36, 0.05, 0.24), flag_m, 0.03)
        foot = kit.cyl("kfoot", (0, 0, 0.04), 0.13, 0.05, M["dark"], 16)
        O["posts"].append((kit.group("kpost", [pole, flag, foot], (x, y, 0.03)), flag))
    # dotted line from strike 1 to VOCÊ (cream dots), shown in the replay
    O["dots"] = []
    n_dots = 26
    for k in range(n_dots):
        u = (k + 0.5) / n_dots
        x, y = P1[0] + (YOU[0] - P1[0]) * u, P1[1] + (YOU[1] - P1[1]) * u
        O["dots"].append((kit.cyl("dot", (x, y, 0.055), 0.05, 0.02, M["white"], 10, smooth_shade=False), u))

    # ---- lightning ----
    O["bolts"] = {"s1": make_bolt("s1", 8.6, 3, M, width=0.22), "s2": make_bolt("s2", 9.0, 8, M, width=0.15)}
    O["bolt_at"] = {"s1": (P1[0], P1[1], TREE_H), "s2": (P2[0], P2[1], 0.05)}

    # ---- lights ----
    area(sc, "key", (-10, -14, 16), (0, -1, 0.5), 1150, 9.0)
    area(sc, "fill", (10, -15, 5), (0, -1, 0.5), 260, 8.0, (0.75, 0.82, 1.0))
    area(sc, "back", (2, 6, 9), (0, -2, 0), 180, 8.0, (0.7, 0.78, 1.0))
    O["flash"] = {s: area(sc, "flash" + s, (x, y - 5, 9), (x, y, 0.5), 0, 6.0, (0.82, 0.88, 1.0))
                  for s, (x, y, _) in O["bolt_at"].items()}
    return sc, O


# ---------------------------------------------------------------------------------------------- posing
def _step(r, t, amp):
    if amp <= 0:
        return
    cyc = math.sin(t * 2 * math.pi * 2.6 + r["jitter"] * 20)
    r["root"].location.z += 0.06 * abs(cyc) * amp * r["root"].scale[0]
    r["parts"]["legL"].location.z = 0.15 + 0.06 * amp * max(0.0, cyc)
    r["parts"]["legR"].location.z = 0.15 + 0.06 * amp * max(0.0, -cyc)


# the walk home: VOCÊ's spot -> in front of the door -> in
WALK = [YOU, (DOOR[0], YOU[1] - 0.35), (DOOR[0], DOOR[1] + 0.5)]


def walk(u):
    legs = [math.dist(a, b) for a, b in zip(WALK, WALK[1:])]
    d = u * sum(legs)
    if d < legs[0]:
        a, b, k = WALK[0], WALK[1], d / legs[0]
    else:
        a, b, k = WALK[1], WALK[2], (d - legs[0]) / legs[1]
    x, y = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
    h0 = math.atan2(WALK[1][1] - WALK[0][1], WALK[1][0] - WALK[0][0])
    h1 = math.pi / 2
    c = (d - (legs[0] - 0.35)) / 0.7                   # turn the corner smoothly
    return x, y, kit.lerp(h0, h1, kit.smooth(c))


def cam(M, tgt, height, el, dist, focus=None, fstop=None):
    kit.aim(M, tgt, az=-90, el=el, dist=dist, lens=36.0 * dist / height, focus=focus)
    if fstop is not None:
        M["_cam"].data.dof.aperture_fstop = fstop


# camera shots: (target, frame height, elevation, focus)
SHOT_A = (V((-0.4, -1.0, 1.3)), 10.0, 14.0, V((-0.7, -2.6, 0.5)))       # low: the bolt stands up in frame
SHOT_A2 = (V((-0.4, -1.4, 0.6)), 9.4, 26.0, V((-0.7, -2.8, 0.5)))
SHOT_B = (V((-0.45, -4.6, 1.45)), 6.4, 26.0, V((-0.2, -4.8, 0.6)))
SHOT_C = (V((-0.6, -2.6, 0.7)), 8.0, 26.0, V((-0.9, -3.8, 0.6)))
SHOT_D = (V((-2.3, -4.6, 1.0)), 6.8, 24.0, V((-2.2, -5.2, 0.6)))


def shot(t):
    """Chained blends: A -> B -> A' (replay) -> pushed -> D."""
    def mix(s0, s1, k):
        return (s0[0].lerp(s1[0], k), kit.lerp(s0[1], s1[1], k), kit.lerp(s0[2], s1[2], k), s0[3].lerp(s1[3], k))
    s = mix(SHOT_A, SHOT_A2, kit.ramp(t, 0.6, T_CAM1))                       # a slow rise during the hook
    s = mix(s, SHOT_B, kit.ramp(t, T_CAM1, T_CAM1B))
    s = mix(s, SHOT_A2, kit.ramp(t, T_CAM2, T_CAM2B))
    s = mix(s, SHOT_C, kit.ramp(t, T_PUSH0, T_PUSH1))
    s = mix(s, SHOT_D, kit.ramp(t, T_CAM3, T_CAM3B))
    return s


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    pts = {}

    # ---- lightning and flash light ----
    for e in O["bolts"].values():
        e.scale = (0, 0, 0)
    for t0, s in STRIKES:
        if bolt_on(t - t0):
            e = O["bolts"][s]
            e.location = O["bolt_at"][s]
            e.scale = (1, 1, 1)
    for s, L in O["flash"].items():
        e = sum(flash_env(t - t0) for t0, ss in STRIKES if ss == s)
        L.data.energy = 700 * e
        L.hide_render = e < 0.002
    pts["s1"] = (P1[0], P1[1], TREE_H + 0.4)
    pts["s2"] = (P2[0], P2[1], 0.4)
    pts["s1base"] = (P1[0], P1[1], 0.0)

    # ---- the sound rings ----
    rs = ring_state(t)
    for name, beads in O["rings"].items():
        c, r, s = rs[name]
        if s <= 0.001 or r <= 0.01:
            for b in beads:
                b.scale = (0, 0, 0)
            continue
        seg = 2 * math.pi * r / NB
        ln = min(0.2, seg * 0.62)
        for k, b in enumerate(beads):
            a = 2 * math.pi * (k + 0.5) / NB
            x, y = c[0] + r * math.cos(a), c[1] + r * math.sin(a)
            if abs(x) > SW / 2 - 0.08 or abs(y) > SD / 2 - 0.08:
                b.scale = (0, 0, 0)
                continue
            b.location = (x, y, 0.065)
            b.rotation_euler = (0, 0, a + math.pi / 2)
            b.scale = (ln * s, s, s)
        # the front of the ring on the way to VOCÊ (for the overlay's tag)
        d = V((YOU[0] - c[0], YOU[1] - c[1], 0))
        dist = d.length
        dn = d.normalized()
        rr = min(r, dist)
        pts[name + "front"] = (c[0] + dn.x * rr, c[1] + dn.y * rr, 0.25)

    # ---- the replay's km posts and dotted line ----
    show = kit.ramp(t, T_RE - 1.2, T_RE - 0.6) * (1 - kit.ramp(t, T_CAM3, T_CAM3 + 0.5))
    r_re = C_SOUND * (t - T_RE) if t >= T_RE else -1.0
    for k, (g, flag) in enumerate(O["posts"]):
        sc_ = kit.pop(t, T_RE - 1.2 + 0.15 * k, 0.3) * (1 - kit.ramp(t, T_CAM3, T_CAM3 + 0.5))
        g.scale = (sc_, sc_, sc_)
        lit = kit.ramp(r_re, KM * (k + 1) - 0.05, KM * (k + 1) + 0.25) if r_re > 0 else 0.0
        flag.color = (kit.lerp(0.92, 0.05, lit), kit.lerp(0.86, 0.72, lit), kit.lerp(0.74, 0.68, lit), 1)
        pts[f"post{k + 1}"] = (POSTS[k][0], POSTS[k][1], 1.05)
    for o, u in O["dots"]:
        s_ = show * kit.ramp(t, T_RE - 1.0 + 0.6 * u, T_RE - 0.8 + 0.6 * u)
        o.scale = (s_, s_, 1) if s_ > 0.01 else (0, 0, 0)

    # ---- VOCÊ ----
    you = O["you"]
    hop, squint = 0.0, False
    for t0 in (T_S1 + D1, T_S2 + D2, T_RE + D1):           # the thunder arrives
        dt = t - t0
        if 0 <= dt < 0.45:
            hop = max(hop, 0.22 * math.sin(math.pi * dt / 0.45))
        if 0 <= dt < 0.6:
            squint = True
    for t0, _ in STRIKES:
        if 0 <= t - t0 < 0.35:
            squint = True
    # facing: three-quarter to the camera, turned towards the strike that is counting
    look2 = kit.ramp(t, T_S2 - 0.6, T_S2 - 0.1) * (1 - kit.ramp(t, T_CAM2, T_CAM2 + 0.6))
    ang = kit.lerp(-math.pi / 2 + 0.75, -math.pi / 2 + 1.05, look2)
    x, y, amp, s = YOU[0], YOU[1], 0.0, 1.0
    if t >= T_CAM3:
        ang = kit.lerp(ang, -math.pi / 2 + 0.25, kit.ramp(t, T_CAM3, T_CAM3 + 0.8))
    if t >= T_WALK0 - 0.2:
        u = kit.ramp(t, T_WALK0, T_WALK1)
        x, y, wang = walk(u)
        ang = kit.lerp(ang, wang, kit.ramp(t, T_WALK0 - 0.2, T_WALK0 + 0.15))
        amp = kit.ramp(t, T_WALK0, T_WALK0 + 0.2) * (1 - kit.ramp(t, T_WALK1 - 0.15, T_WALK1))
        if y > DOOR[1] + 0.35:
            s = 0.0
    kit.pose_person(you, (x, y, 0.03 + hop), (math.cos(ang), math.sin(ang)), False, t, s, squint=squint)
    _step(you, t, amp)
    # counting: the right arm bobs up on each second while a count runs
    sec = secs(t)
    counting = (T_S1 <= t < T_S1 + D1) or (T_S2 <= t < T_S2 + D2) or (T_RE <= t < T_RE + D1)
    if counting and s > 0:
        ph = sec % 1.0
        lift = math.sin(math.pi * min(ph / 0.35, 1.0)) if sec >= 0.6 else 0.0
        you["parts"]["armR"].location = (0.25, 0, 0.47 + 0.22 * lift)
        you["parts"]["armR"].rotation_euler = (0, -0.5 * lift, 0)
    else:
        you["parts"]["armR"].rotation_euler = (0, 0, 0)
    rr = 0.6 * (1 - kit.ramp(t, T_WALK0, T_WALK0 + 0.4))
    O["ring_you"].location = (YOU[0], YOU[1], 0.045)
    O["ring_you"].scale = (rr, rr, 1) if rr > 0.01 else (0, 0, 0)
    pts["you"] = (x, y, 1.95 + hop)
    pts["youfeet"] = (x, y, 0.0)
    pts["youhead"] = (x + 0.35, y, 1.25 + hop)
    pts["house"] = (HOUSE[0], HOUSE[1], 2.3)
    door = kit.ramp(t, T_WALK0 + 0.7, T_WALK0 + 1.1) * (1 - kit.ramp(t, T_SHUT, T_SHUT + 0.35))
    O["door"].rotation_euler.z = -1.75 * door
    lit = kit.ramp(t, T_SHUT + 0.25, T_SHUT + 0.7)
    O["window"].color = (kit.lerp(0.10, 1.0, lit), kit.lerp(0.09, 0.70, lit), kit.lerp(0.08, 0.32, lit), 1)

    # ---- camera ----
    tgt, h, el, foc = shot(t)
    cam(M, tgt, h, el, 46.0, focus=tuple(foc), fstop=1.6)

    return {"pts": pts, "sec": round(sec, 3), "km": round(0.343 * sec, 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

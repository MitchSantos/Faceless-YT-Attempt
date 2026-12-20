"""CuboLab: "Qual o tamanho de uma estrela cadente?" (a clay night sky behind a little grassy hill on the desk).

Facts shown: most shooting stars are bits of space dust about the size of a grain of sand, or smaller, hitting the
air at about 11 to 72 km per second and burning about 80 to 100 km up. They are not stars. Many happen every night.
The streak is one example grain shown in slow motion: its altitude runs from 100 km down to 80 km, where it has
burned away (the overlay's counter is this altitude). The streak head is a big glowing clay ball with a clay tail of
beads; inside it sits the grain (enlarged). Late in the video the glow is "taken off" to show the grain, which then
burns away. In the final wide shot more streaks cross the sky in real time.
    python tools/explainer/meteoro.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N] [--labels-only]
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
END = 45.5
N = int(END * FPS)

# ---- timing (keep in step with meteoro_overlay.py) ----
T_IN0, T_IN1 = 9.0, 11.4           # camera: in to the streak's head
T_OUT0, T_OUT1 = 14.4, 16.4        # back out to VOCÊ and the sky
T_IN2, T_IN3 = 25.0, 27.4          # in again, close on the head
T_PEEL0, T_PEEL1 = 29.8, 32.0      # the glow is taken off: the grain shows
T_ANS = 34.6                       # "DO TAMANHO DE UM GRÃO DE AREIA!"
T_WIDE0, T_WIDE1 = 36.0, 38.4      # out to the wide night sky
T_SHRINK, T_BURN = 36.2, 37.4      # the grain burns away (altitude 80 km at T_BURN)
T_CARD = 40.5
ALT0, ALT1, T_A0 = 100.0, 80.0, -0.6

# ---- layout ----
YOU_P = V((1.15, -0.55, 0.0))
SKY_Y = 3.2                         # the sky wall's front face is at SKY_Y - 0.2
HY = 2.3                            # depth of the streaks (in front of the sky wall)
D = V((-1.0, 0.0, -0.42)).normalized()     # the streak moves down and to the left
H0 = V((-0.05, HY, 2.55))           # the head at 100 km
TRAV = 1.65                         # units travelled from 100 km to 80 km
R_HEAD, R_GRAIN = 0.21, 0.075
N_TAIL, TAIL_L = 34, 3.3
N_SPARK = 14
N_COL = 13
FLAME = (0.95, 0.36, 0.06, 1.0)


def _alt_raw(t):
    return ALT0 + (ALT1 - ALT0) * min(max((t - T_A0) / (T_BURN - T_A0), 0.0), 1.0)


def _alts():
    pad = 10
    out = []
    for i in range(N):
        w = [_alt_raw((i + j) / FPS) for j in range(-pad, pad + 1)]
        out.append(sum(w) / len(w))
    return out


ALT = _alts()


def head_pos(i):
    return H0 + D * (TRAV * (ALT0 - ALT[i]) / (ALT0 - ALT1))


# extra streaks for the final wide shot: (start time, object, start point, direction)
EXTRA = [(37.9, 0, (3.0, HY + 0.1, 3.15), (-1.0, 0, -0.45)), (39.2, 1, (0.6, HY + 0.05, 3.25), (-1.0, 0, -0.55)),
         (40.3, 2, (3.3, HY + 0.15, 2.85), (-1.0, 0, -0.30)), (41.7, 0, (1.6, HY + 0.1, 3.25), (-1.0, 0, -0.50)),
         (43.0, 1, (3.4, HY + 0.05, 3.05), (-1.0, 0, -0.40)), (44.2, 2, (0.9, HY + 0.15, 3.15), (-1.0, 0, -0.45))]
EX_DUR, EX_SPEED, EX_N = 1.25, 2.6, 14


def _grain(m):
    """A faceted, slightly lumpy clay pebble (the grain of sand), unit size."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0)
    o = bpy.context.object
    o.name = "grain"
    for v in o.data.vertices:
        x, y, z = v.co
        v.co *= 1.0 + 0.10 * math.sin(3.1 * x + 1.0) * math.cos(2.7 * y) + 0.07 * math.sin(4.3 * z + 2.0 * x) \
            + (0.12 if x > 0.55 and z > 0.0 else 0.0) * (x - 0.55)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    o.rotation_euler = (0.4, 0.7, 0.2)
    return o


def build():
    rng = random.Random(5900)
    sc, M = kit.start("B")
    grass = mat("grass", (0.30, 0.48, 0.30))
    grass2 = mat("grass2", (0.24, 0.40, 0.27))
    kit.slab(M, 7.0, 3.6, top=grass)
    # the night sky: a tall navy clay wall with little clay stars
    box("sky", (0, SKY_Y, 9), (60, 0.4, 32), mat("sky", (0.045, 0.07, 0.17)), 0.0)
    star = mat("star", (1.0, 0.95, 0.82), emit=(1.0, 0.93, 0.75), strength=1.8)
    for k in range(95):
        x, z = rng.uniform(-6.5, 6.5), rng.uniform(0.6, 9.0)
        s = rng.uniform(0.035, 0.085)
        o = box("star", (x, SKY_Y - 0.22, z), (s, 0.03, s), star, 0.0)
        o.rotation_euler.y = math.pi / 4
    # far hills behind the slab (they rise out of the desk)
    hill = mat("hill", (0.16, 0.27, 0.24))
    for x, r, h in ((-4.6, 2.4, 1.5), (-1.8, 2.0, 1.05), (1.3, 2.6, 1.35), (4.6, 2.2, 1.6), (7.4, 2.5, 1.3)):
        o = kit.ball("hill", (x, 2.55, -0.62), 1.0, hill, 40)
        o.scale = (r, 0.45, h + 0.62)
    # the hill top: a few clay bumps, a tree, bushes, rocks
    for x, y, w, h in ((-1.9, 0.6, 2.6, 0.30), (2.3, 0.9, 2.2, 0.22), (0.2, 1.2, 2.0, 0.16)):
        o = kit.ball("bump", (x, y, 0.0), 1.0, grass2, 40)
        o.scale = (w / 2, 0.7, h)
    trunk = mat("trunk", (0.40, 0.26, 0.16))
    leaf = mat("leafN", (0.22, 0.42, 0.26))
    box("trunk", (-2.55, 0.45, 0.45), (0.18, 0.18, 0.9), trunk, 0.05)
    for dz, s in ((0.95, 0.85), (1.32, 0.64), (1.62, 0.40)):
        box("leaf", (-2.55, 0.45, dz), (s, s, 0.38), leaf, 0.12, rot=rng.uniform(0, 1))
    for x, y, s in ((-1.4, -0.9, 0.34), (2.75, -0.3, 0.42), (-0.4, 0.9, 0.28)):
        o = kit.ball("bush", (x, y, s * 0.45), s, leaf, 24)
        o.scale = (1.2, 1.0, 0.8)
    rock = mat("rock", (0.55, 0.52, 0.48))
    for x, y, s in ((0.15, -1.25, 0.16), (2.05, -1.2, 0.12), (-2.9, -1.1, 0.14)):
        box("rock", (x, y, s * 0.35), (s * 1.4, s, s * 0.8), rock, 0.04, rot=rng.uniform(0, 1))
    # VOCÊ
    you = kit.person(M, rng, you=True)
    ring = kit.cyl("youRing", (YOU_P.x, YOU_P.y, 0.035), 0.5, 0.03, M["accent"], 40)
    # the streak: head (glow ball), the grain inside it, a tail of beads, sparks
    head = kit.ball("head", (0, 0, 0), 1.0, mat("headM", (1.0, 0.90, 0.64), emit=(1.0, 0.86, 0.56), strength=2.0, clay=0), 40)
    grain = _grain(mat("grainM", (0.84, 0.66, 0.40), emit=(1.0, 0.45, 0.12), strength=0.35))
    tail_m = kit.color_mat("tailM", emission=0.75, clay=False)
    tail = [kit.ball("tail", (0, 0, 0), 1.0, tail_m, 20) for _ in range(N_TAIL)]
    spark = [kit.ball("spark", (0, 0, 0), 1.0, tail_m, 12) for _ in range(N_SPARK)]
    collar = [kit.ball("collar", (0, 0, 0), 1.0, tail_m, 16) for _ in range(N_COL)]
    extra = [[kit.ball("ex", (0, 0, -30), 1.0, tail_m, 16) for _ in range(EX_N)] for _ in range(3)]
    # the glowing bits are not used as lights (much faster to render; the lamps light the set)
    for m in bpy.data.materials:
        if hasattr(m, "cycles") and hasattr(m.cycles, "emission_sampling"):
            m.cycles.emission_sampling = "NONE"
    # lights: the warm desk lamp from the upper left, a soft front fill, a cool rim from behind
    key = M["_key"]
    key.location = (-8, -11, 14)
    key.data.energy, key.data.size = 2400, 8.0
    key.rotation_euler = (V((0, 0, 1.5)) - key.location).to_track_quat("-Z", "Y").to_euler()
    for name, en, col, loc, tgt in (("fill", 650, (0.86, 0.90, 1.0), (6, -12, 4.0), (0, 0, 1.5)),
                                    ("front", 420, (1.0, 0.92, 0.84), (0.5, -18, 5.0), (0.5, 0, 2.2))):
        d = bpy.data.lights.new(name, "AREA")
        d.energy, d.color, d.size = en, col, 6.0
        o = bpy.data.objects.new(name, d)
        sc.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (V(tgt) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, ring=ring, head=head, grain=grain, tail=tail, spark=spark, collar=collar, extra=extra)


# ---- the streak's colours: hot cream at the head, teal along the tail, dimmer at the end ----
HOT, TEAL, DEEP = V((1.0, 0.92, 0.70)), V((0.10, 0.85, 0.80)), V((0.03, 0.30, 0.34))


def tail_col(f, b):
    c = HOT.lerp(TEAL, f / 0.08) if f < 0.08 else TEAL.lerp(DEEP, ((f - 0.08) / 0.92) ** 1.4)
    return (c.x * b, c.y * b, c.z * b, 1.0)


def look_up(you, a):
    """Tilt VOCÊ's head (with hair and eyes) back by a radians around the neck."""
    P = you["parts"]
    piv = V((0.0, 0.0, 0.68))
    rest = {"head": (0, 0, 0.86), "hair": (0, 0.02, 1.06), "eyeL": (-0.10, -0.202, 0.87), "eyeR": (0.10, -0.202, 0.87)}
    ca, sa = math.cos(-a), math.sin(-a)
    for k, p in rest.items():
        r = V(p) - piv
        P[k].location = piv + V((r.x, r.y * ca - r.z * sa, r.y * sa + r.z * ca))
        P[k].rotation_euler = (-a, 0, 0)


# ---- camera: (target, focus y, frame height); one move at a time, chained ----
def shots(i):
    h = head_pos(i)
    med = (V((0.1, 0.0, 1.72)), YOU_P.y, 6.9)
    close = (h + V((0.16, 0.0, 0.06)), HY, 2.1)
    close2 = (h + V((-0.06, 0.0, 0.0)), HY, 1.3)
    wide = (V((0.2, 0.0, 1.0)), 0.4, 8.4)
    return med, close, close2, wide


def camera(i):
    t = i / FPS
    med, close, close2, wide = shots(i)
    k = kit.ramp(t, -1.0, T_IN0)                    # a slow drift in during the hook
    tgt, fy, hf = med[0] + V((0, 0, 0.18 * (1 - k))), med[1], kit.lerp(7.5, med[2], k)
    for (t0, t1), (tg, y, h) in (((T_IN0, T_IN1), close), ((T_OUT0, T_OUT1), med), ((T_IN2, T_IN3), close2),
                                 ((T_WIDE0, T_WIDE1), wide)):
        k = kit.ramp(t, t0, t1)
        h1 = math.exp(kit.lerp(math.log(hf), math.log(h), k))
        kt = (hf - h1) / (hf - h) if abs(hf - h) > 1e-6 else k     # the target glides in step with the zoom
        tgt, fy, hf = tgt.lerp(tg, kt), kit.lerp(fy, y, kt), h1
    return tgt, fy, hf


def pose(sc, O, i):
    t = i / FPS
    M, you = O["M"], O["you"]
    h = head_pos(i)
    # the head: a glowing ball that shimmers; taken off (shrinks to nothing) to show the grain
    peel = kit.ramp(t, T_PEEL0, T_PEEL1)
    burn = kit.ramp(t, T_SHRINK, T_BURN)
    rh = R_HEAD * (1 + 0.05 * math.sin(t * 13.0) + 0.03 * math.sin(t * 29.0)) * (1 - peel)
    O["head"].location = h
    O["head"].scale = (rh, rh, rh) if rh > 1e-4 else (0, 0, 0)
    rg = R_GRAIN * (1 - burn)
    O["grain"].location = h
    O["grain"].scale = (rg * 1.08, rg * 0.86, rg * 0.94) if rg > 1e-4 else (0, 0, 0)
    O["grain"].rotation_euler = (0.4 + 0.25 * t, 0.7, 0.2 + 0.4 * t)
    # the tail: beads behind the head; dimmer after the peel, gone when the grain has burned away
    b = (1 - 0.55 * peel) * (1 - burn)
    for k, o in enumerate(O["tail"]):
        f = (k + 1) / N_TAIL
        p = h - D * (TAIL_L * f ** 1.15) + V((0, 0.02 * k, 0.014 * math.sin(k * 2.1 + t * 5.0) * (k > 1)))
        r = (0.13 * (1 - f) ** 0.85 + 0.014) * (1 + 0.10 * math.sin(t * 11.0 + k * 1.3))
        r *= (1 - 0.6 * peel) * (1 - burn) * (1 - 0.6 * peel * (f < 0.2))
        o.location = p
        o.scale = (r, r, r) if r > 1e-4 else (0, 0, 0)
        o.color = tail_col(f, b)
    # a ring of flame beads around the head (the hot front)
    for k, o in enumerate(O["collar"]):
        a = k * 2 * math.pi / N_COL + 0.3
        rr = R_HEAD * (1 - peel) * 0.98
        o.location = h + V((math.cos(a) * rr, 0.03, math.sin(a) * rr))
        r = R_HEAD * (1 - peel) * (0.30 + 0.07 * math.sin(t * 9.0 + k * 1.7)) * (0.75 if math.cos(a) > 0.3 else 1.0)
        o.scale = (r, r, r) if r > 1e-4 else (0, 0, 0)
        o.color = FLAME
    # sparks peeling off the head and drifting back
    for k, o in enumerate(O["spark"]):
        ph = ((t * 0.9 + k / N_SPARK) % 1.0)
        a = k * 2.399
        off = V((0.0, math.cos(a) * 0.05, math.sin(a))) * (0.10 + 0.22 * ph)
        p = h - D * (0.15 + 0.9 * ph) + off
        r = 0.030 * (1 - ph) * (1 - burn) * (1 - 0.4 * peel)
        o.location = p
        o.scale = (r, r, r) if r > 1e-4 else (0, 0, 0)
        o.color = tail_col(0.1 + 0.5 * ph, 1.0)
    # the other streaks (final wide shot)
    for row in O["extra"]:
        for o in row:
            o.scale = (0, 0, 0)
    for t0, j, s0, dv in EXTRA:
        u = (t - t0) / EX_DUR
        if not 0.0 <= u <= 1.0:
            continue
        dv = V(dv).normalized()
        hp = V(s0) + dv * (EX_SPEED * EX_DUR * u)
        env = math.sin(math.pi * u) ** 0.6
        L = 2.1 * min(u * 3.0, 1.0)
        for k, o in enumerate(O["extra"][j]):
            f = k / (EX_N - 1)
            r = (0.11 * (1 - f) + 0.016) * env
            o.location = hp - dv * (L * f)
            o.scale = (r, r, r)
            o.color = tail_col(f, 1.0)
    # VOCÊ: looks up at the sky the whole time; cheers at the hook, at the speed and at the many streaks
    cheer = (0.3 < t < 2.0) or (16.6 < t < 17.7) or (38.6 < t < 40.3)
    sway = 0.03 * math.sin(t * 1.7)
    kit.pose_person(you, (YOU_P.x, YOU_P.y, 0.03), (-0.86, -0.32), False, t, 1.0,
                    arms_up=cheer and math.sin(t * 8.0) > -0.4, tilt=(0.0, sway))
    look_up(you, 0.46 + 0.04 * math.sin(t * 0.9))
    # camera
    tgt, fy, hf = camera(i)
    dist = 44.0
    kit.aim(M, tgt, az=-90, el=8, dist=dist, lens=36.0 * dist / hf, focus=(tgt.x, fy, tgt.z))
    M["_cam"].data.dof.aperture_fstop = 3.2 if hf > 4 else 1.6
    ks = you["size"]
    pts = {"you": (YOU_P.x, YOU_P.y, 1.95 * ks), "head": tuple(h), "grain": tuple(h + V((0, 0, R_GRAIN * 1.4))),
           "tailEnd": tuple(h - D * TAIL_L * 0.6)}
    return {"pts": pts, "alt": round(ALT[i], 3), "hf": round(hf, 3)}


if __name__ == "__main__":
    print(f"[meteoro] N={N}; alt at 0: {ALT[0]:.2f}, at end: {ALT[-1]:.2f}")
    kit.run(build, pose, N)

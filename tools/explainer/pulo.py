"""CuboLab: "E se todo mundo pulasse ao mesmo tempo?" (a clay globe on the desk, a clay crowd, a clay magnifier).

Facts shown: about 8 billion people; shoulder to shoulder (4 per square metre) they fill about 2,000 km2,
a bit more than the city of São Paulo (1,521 km2). Together they weigh about 500 billion kg (average 60 kg).
The Earth has about 6 x 10^24 kg, around 10 trillion times more. If everybody jumps 30 cm, the Earth moves
0.3 m x 5e11 / 6e24 = about 2 x 10^-14 m: thousands of times less than the width of an atom (about 10^-10 m).
When everybody lands the Earth moves back by the same amount: net zero.
Two sets on the desk: the globe (x = 0) and a chunk of ground with the crowd (x = XC). The magnifier shows a
size ladder (grain of sand 1 mm, bacterium 1 micrometre, sugar molecule 1 nm, atom 0.1 nm) on a log zoom ZETA.
    python tools/explainer/pulo.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from mathutils import Matrix  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

bpy = kit.bpy
V = kit.Vector
END = 47.0
N = int(END * FPS)

# ---- timing (keep in step with pulo_overlay.py) ----
T_REW = 1.8                              # the hook (everybody in the air, the ground cracking) rewinds
T_G0, T_G1 = 4.4, 10.4                   # the gathering: the counter climbs to 8 billion
T_DOT0, T_DOT1 = 10.6, 12.0              # push in on the dot
T_CROWD0, T_CROWD1 = 14.2, 16.0          # camera goes to the crowd
T_SQUAT, T_C3, T_C2, T_C1, T_JUMP = 17.0, 17.6, 18.3, 19.0, 19.7
T_GLOBE0, T_GLOBE1 = 22.0, 23.6          # camera back to the globe (everybody frozen in the air)
T_LUPA0, T_LUPA1 = 23.2, 24.2            # the magnifier slides in
T_IN0, T_IN1 = 24.4, 25.5                # push in on the magnifier
T_OUT0, T_OUT1 = 35.8, 37.0              # pull out to the globe
T_BACK0, T_BACK1 = 38.4, 40.0            # camera to the crowd
T_LAND = 40.2
T_CARD = 42.0
# (time, zeta): zeta = log10 of the magnification; an object of size s metres fills the lens at zeta = -log10(s)
ZKEYS = [(0.0, 3.0), (26.6, 3.0), (27.3, 6.0), (28.5, 6.0), (29.2, 9.0), (30.3, 9.0), (30.8, 10.0), (32.0, 10.0),
         (34.0, 13.13), (END + 1, 13.13)]
SHIFT = 2e-14                            # metres the Earth moves
LEVELS = [3.0, 6.0, 9.0, 10.0]           # sand grain, bacterium, sugar molecule, atom

# ---- layout ----
R, CZ = 2.6, 5.4                         # globe radius, centre height
XC, TOP = 9.2, 0.70                     # the crowd's chunk of ground: centre x, height of the grass
BW, BD = 8.4, 4.6                        # its width and depth
NCOL, NROW, SP = 15, 8, 0.5
PS, HJ = 0.62, 0.40                      # crowd figure scale, jump height in units
YOU = (XC, -BD / 2 + 0.42)
AZ, EL, DIST = -90.0, 16.0, 40.0
LS = 0.62                                # magnifier scale (it is built 2.6 units in radius)
S_COVER = 2.27                           # an object this much bigger than the lens view fills the hole


def sph(lat, lon, r=1.0):
    """Point on the globe: lon 0 faces the camera, positive to the right."""
    a, o = math.radians(lat), math.radians(lon)
    return V((math.cos(a) * math.sin(o), -math.cos(a) * math.cos(o), math.sin(a))) * r


GC = V((0, 0, CZ))
DOT_DIR = sph(-21, -17)
DOT = GC + DOT_DIR * (R + 0.075)
_e = math.radians(EL)
VIEW = V((0, -math.cos(_e), math.sin(_e)))            # from a target towards the camera
LC = DOT + VIEW * 1.55                                 # lens centre: on the line from the camera to the dot

# (lat, lon, radius, kind): clay pads, not real borders. kind 0 green, 1 dry, 2 ice
PADS = [(8, -30, .42, 0), (3, -19, .48, 0), (-8, -13, .52, 0), (-10, -27, .45, 0), (-21, -17, .50, 0),
        (-32, -21, .40, 1), (-42, -23, .30, 1), (-52, -24, .20, 1),
        (62, -62, .50, 0), (56, -40, .50, 0), (48, -56, .55, 0), (45, -36, .42, 0), (38, -49, .50, 1),
        (30, -43, .36, 1), (22, -39, .26, 0), (16, -34, .20, 0), (74, -18, .36, 2), (68, -30, .25, 2),
        (30, 32, .45, 1), (28, 49, .45, 1), (18, 30, .50, 1), (16, 47, .50, 1), (5, 40, .50, 0), (4, 53, .36, 0),
        (-8, 46, .45, 0), (-20, 46, .40, 0), (-30, 45, .30, 1), (-18, 62, .16, 0),
        (52, 34, .38, 0), (57, 52, .45, 0), (46, 44, .30, 0), (63, 68, .50, 0), (50, 86, .60, 0), (40, 102, .60, 1),
        (30, 82, .50, 1), (56, 116, .60, 0), (24, 106, .45, 0), (-25, 136, .55, 1), (-82, 0, .8, 2), (-80, 90, .8, 2),
        (-80, -90, .8, 2), (84, 60, .5, 2), (84, -60, .5, 2)]


def _zeta(t):
    for (t0, a), (t1, b) in zip(ZKEYS, ZKEYS[1:]):
        if t <= t1:
            return kit.lerp(a, b, kit.ramp(t, t0, t1))
    return ZKEYS[-1][1]


def count(t):
    """People gathered so far (the hook starts with everybody, the rewind empties it)."""
    if t < T_G0:
        return 8e9 * (1 - kit.ramp(t, T_REW, 3.2))
    return 8e9 * kit.ramp(t, T_G0, T_G1)


def _bump(t, t0, d):
    u = (t - t0) / d
    return math.sin(math.pi * u) ** 2 if 0 < u < 1 else 0.0


def jump(t):
    """(height, squash, arms up 0..1) of a crowd member at time t."""
    t = max(t, 0.0)
    if t < 6.0:                                        # the hook: in the air, then the tape rewinds
        k = 1 - kit.ramp(t, T_REW + 0.1, T_REW + 0.9)
        return HJ * k, 1.0 + 0.04 * k, k
    c = kit.ramp(t, T_SQUAT, T_SQUAT + 0.5) * (1 - kit.ramp(t, T_JUMP, T_JUMP + 0.12))
    c += 0.22 * (_bump(t, T_C3 - 0.05, 0.4) + _bump(t, T_C2 - 0.05, 0.4) + _bump(t, T_C1 - 0.05, 0.4)) * c
    sq = 1 - 0.20 * c + 0.10 * kit.ramp(t, T_JUMP, T_JUMP + 0.15) * (1 - kit.ramp(t, T_JUMP + 0.25, T_JUMP + 0.8))
    u = min(max((t - T_JUMP - 0.12) / 0.75, 0.0), 1.0)
    h = HJ * (1 - (1 - u) ** 2)
    arms = kit.ramp(t, T_JUMP + 0.05, T_JUMP + 0.4)
    v = min(max((t - T_LAND) / 0.4, 0.0), 1.0)         # the fall: speeds up on the way down
    h *= 1 - v * v
    arms *= 1 - kit.ramp(t, T_LAND + 0.25, T_LAND + 0.7)
    sq -= 0.15 * _bump(t, T_LAND + 0.36, 0.5)
    return h, sq, arms


def _crowd():
    rng = random.Random(31)
    ppl = []
    for a in range(NCOL):
        for b in range(NROW):
            x = XC + (a - (NCOL - 1) / 2) * SP + rng.uniform(-0.07, 0.07)
            y = -BD / 2 + 0.55 + b * SP + rng.uniform(-0.07, 0.07)
            p = dict(x=x, y=y, size=PS * rng.uniform(0.92, 1.06), face=rng.uniform(-0.25, 0.25),
                     ph=rng.uniform(0, 6.28), var=rng.randrange(12), lag=rng.uniform(0.0, 0.06))
            d = math.hypot(x - YOU[0], y - YOU[1])
            if d < 0.36:
                continue                               # VOCÊ stands here
            if d < 0.62:                               # keep a little room around VOCÊ
                g = 0.62 / d
                p["x"], p["y"] = YOU[0] + (x - YOU[0]) * g, max(YOU[1] + (y - YOU[1]) * g, -BD / 2 + 0.4)
            ppl.append(p)
    # the order in which people leave in the rewind (and come back while the counter climbs): back rows first
    order = sorted(range(len(ppl)), key=lambda k: -ppl[k]["y"] + rng.uniform(-0.8, 0.8))
    for rank, k in enumerate(order):
        ppl[k]["ord"] = 1 - (rank + 1) / len(ppl)
    return ppl


PPL = _crowd()


def _crack():
    """A jagged crack on the front face of the chunk of ground: segments (x0, z0, x1, z1, distance from the start)."""
    rng = random.Random(5)
    segs = []
    x, z, d = 0.1, TOP - 0.16, 0.0
    for (nx, nz) in ((-0.12, 0.32), (0.10, 0.12)):     # down from under VOCÊ
        segs.append((x, z, nx, nz, d))
        d += math.hypot(nx - x, nz - z)
        x, z = nx, nz
    for sx in (-1, 1):
        px, pz, pd, up = x, z, d, sx
        k = 0
        while abs(px) < BW / 2 - 0.5:
            nx = px + sx * rng.uniform(0.34, 0.62)
            nz = min(max(-0.08 - 0.03 * abs(nx) + up * rng.uniform(0.14, 0.33), -0.46), 0.34)
            segs.append((px, pz, nx, nz, pd))
            pd += math.hypot(nx - px, nz - pz)
            if k % 3 == 1:                             # a branch
                bx, bz, bd = nx, nz, pd
                for _ in range(2):
                    ex, ez = bx + sx * rng.uniform(0.05, 0.25), bz - up * rng.uniform(0.16, 0.26)
                    ez = min(max(ez, -0.52), TOP - 0.2)
                    segs.append((bx, bz, ex, ez, bd))
                    bd += math.hypot(ex - bx, ez - bz)
                    bx, bz = ex, ez
            px, pz, up, k = nx, nz, -up, k + 1
    return segs, max(s[4] + math.hypot(s[2] - s[0], s[3] - s[1]) for s in segs)


CRACK, CRACK_LEN = _crack()


def _beads():
    """Little clay beads that slide over the globe to the meeting point while the counter climbs."""
    rng = random.Random(17)
    out = []
    n = 64
    for j in range(n):
        lat, lon = rng.uniform(-55, 72), rng.uniform(-110, 110)
        t1 = T_G0 + 0.9 + (T_G1 - T_G0 - 0.9) * (j + rng.uniform(0, 0.8)) / n
        dur = rng.uniform(1.5, 2.6)
        out.append(dict(a=sph(lat, lon), t0=max(t1 - dur, 3.3), t1=t1))
    return out


BEADS = _beads()
STREAKS = [(random.Random(900 + j).uniform(0, 6.283), random.Random(700 + j).random()) for j in range(44)]


# --------------------------------------------------------------------------------------------- building
def _join(parts, bevel=0.03):
    """Join boxes into one mesh with its origin at (0, 0, 0) and the bevel baked in (so it can be instanced)."""
    a = parts[0]
    with bpy.context.temp_override(active_object=a, selected_editable_objects=parts, selected_objects=parts):
        bpy.ops.object.join()
    a.data.transform(Matrix.Translation(a.location))
    a.location = (0, 0, 0)
    for poly in a.data.polygons:
        poly.use_smooth = True
    m = a.modifiers.new("bevel", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit = bevel, 2, "ANGLE", math.radians(50)
    a.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(a.evaluated_get(dg))
    a.modifiers.clear()
    old, a.data = a.data, me
    bpy.data.meshes.remove(old)
    a.hide_render = True
    return me


def figure(shirt, skin, hair, pants, eye):
    """Crowd figure as two meshes (body, arms) so the arms can go up in the jump."""
    body = _join([
        box("legL", (-0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0),
        box("legR", (0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0),
        box("torso", (0, 0, 0.48), (0.36, 0.22, 0.38), shirt, 0),
        box("head", (0, 0, 0.86), (0.44, 0.40, 0.38), skin, 0),
        box("hair", (0, 0.02, 1.06), (0.46, 0.43, 0.11), hair, 0),
        box("eyeL", (-0.10, -0.202, 0.87), (0.075, 0.03, 0.12), eye, 0),
        box("eyeR", (0.10, -0.202, 0.87), (0.075, 0.03, 0.12), eye, 0)])
    arms = _join([box("armL", (-0.235, 0, 0.47), (0.10, 0.14, 0.34), shirt, 0),
                  box("armR", (0.235, 0, 0.47), (0.10, 0.14, 0.34), shirt, 0)])
    return body, arms


def inst(name, me, parent=None):
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def torus(name, R_, r_, m, loc=(0, 0, 0), rot=(0, 0, 0), seg=64):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r_, major_segments=seg, minor_segments=16,
                                     location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def light(sc, name, energy, loc, to, size, col=(1.0, 0.82, 0.62)):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.color, d.size = energy, col, size
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (V(to) - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def build():
    rng = random.Random(12)
    sc, M = kit.start("B")
    box("backwall", (XC / 2, 8.0, 14), (120, 0.4, 44), mat("backwall", (0.25, 0.37, 0.38)), 0.0)

    # ---- set 1: the globe on its stand ----
    kit.slab(M, 6.4, 5.0, top=M["floor"][0])
    kit.cyl("foot", (0, 0, 0.17), 1.55, 0.30, M["baseA"], 48)
    kit.cyl("column", (0, 0, 1.5), 0.36, 2.6, M["baseB"], 32)
    kit.cyl("collar", (0, 0, 2.55), 0.62, 0.3, M["baseA"], 32)
    kit.cyl("cup", (0, 0, CZ - R + 0.06), 1.26, 0.56, M["baseA"], 48)
    sea = mat("sea", (0.11, 0.29, 0.45))
    kit.ball("globe", GC, R, sea, 96)
    land = [mat("land", (0.36, 0.54, 0.27)), mat("dry", (0.74, 0.62, 0.38)), mat("ice", (0.90, 0.89, 0.84))]
    for (lat, lon, a, kind) in PADS:
        o = kit.ball("pad", GC + sph(lat, lon, R - 0.045), 1.0, land[kind], 20)
        o.scale = (a, a, 0.11)
        o.rotation_euler = sph(lat, lon).to_track_quat("Z", "Y").to_euler()
    q = DOT_DIR.to_track_quat("Z", "Y").to_euler()
    dot = kit.ball("dot", DOT, 1.0, M["accent_glow"], 16)
    dot.rotation_euler = q
    ring = torus("dotRing", 1.0, 0.16, M["accent_glow"], DOT, q, 32)
    bead_me = kit.ball("bead", (0, 0, -5), 0.05, M["white"], 10)
    bead_me.hide_render = True
    beads = [inst("bead", bead_me.data) for _ in BEADS]

    # ---- the magnifier: a chunky clay ring on a stick, tilted to face the camera ----
    ob = []
    rim = mat("lupaRim", (0.34, 0.19, 0.11))
    ob.append(torus("lupaRing", 2.25, 0.36, rim, (0, -0.2, 0), (math.pi / 2, 0, 0)))
    ob.append(box("lupaStick", (0, -0.2, -2.45 - 3.5), (0.42, 0.42, 7.0), rim, 0.12))
    ob.append(box("lupaGrip", (0, -0.2, -2.45 - 0.5), (0.62, 0.62, 0.9), M["baseB"], 0.12))
    ob.append(kit.cyl("lupaGround", (0, 1.0, 0), 2.38, 0.1, land[0], 48, (math.pi / 2, 0, 0)))
    cols = [(0.66, 0.40, 0.10), (0.40, 0.20, 0.42), (0.84, 0.78, 0.64), (0.86, 0.30, 0.05)]
    things = []
    for k, c in enumerate(cols):
        o = kit.ball("thing", (0, 0.8 - 0.2 * k, 0), 1.0, mat(f"thing{k}", c), 40)
        ob.append(o)
        things.append(o)
    # small marks so each thing reads as what it is (positions on the unit sphere, facing the camera)
    marks = [[(-0.45, 0.25, 0.10, 3), (0.30, -0.30, 0.08, 3), (0.50, 0.35, 0.06, 3)],
             [(-0.50, 0.10, 0.11, 4), (0.05, -0.25, 0.13, 4), (0.50, 0.20, 0.10, 4), (-0.05, 0.42, 0.07, 4)],
             [(-0.50, 0.20, 0.24, 5), (0.42, 0.34, 0.22, 6), (0.05, -0.38, 0.26, 5), (0.58, -0.25, 0.16, 6)],
             []]
    mk = {3: mat("grainMark", (0.84, 0.60, 0.26)), 4: mat("bactMark", (0.24, 0.11, 0.26)),
          5: mat("molA", (0.66, 0.24, 0.17)), 6: mat("molB", (0.26, 0.24, 0.24))}
    for k, lst in enumerate(marks):
        for (px, pz, r_, mi) in lst:
            o = kit.ball("mark", (px, -math.sqrt(1 - px * px - pz * pz) + 0.04, pz), 1.0, mk[mi], 16)
            o.scale = (r_, r_ * 0.5, r_ * 1.25)
            o.parent = things[k]
    streaks = []
    for _ in STREAKS:
        o = box("streak", (0, -0.14, 0), (1.0, 0.03, 0.05), M["white"], 0.012)
        ob.append(o)
        streaks.append(o)
    teal = mat("shift", (0.03, 0.52, 0.50), emit=(0.03, 0.62, 0.58), strength=0.5, clay=0)
    sl = [box("shiftBar", (0, 0, 0), (0.6, 0.08, 0.12), teal, 0.03),
          box("shiftL", (-0.3, 0, 0), (0.10, 0.08, 0.34), teal, 0.03),
          box("shiftR", (0.3, 0, 0), (0.10, 0.08, 0.34), teal, 0.03)]
    sliver = kit.group("sliver", sl, (0, -0.22, 0))
    ob.append(sliver)
    lupa = kit.group("lupa", ob, LC)
    lupa.rotation_euler = (-_e, 0, 0)
    lupa.scale = (LS, LS, LS)
    lfoot = kit.cyl("lupaFoot", (0, 0, 0), 0.62, 0.2, M["baseB"], 32)

    # ---- set 2: a chunk of ground with the crowd on it ----
    soil = mat("soil", (0.29, 0.17, 0.10))
    grass = mat("grass", (0.40, 0.56, 0.28))
    box("soil", (XC, 0, (TOP - 0.14 - 0.62) / 2), (BW, BD, TOP - 0.14 + 0.62), soil, 0.08)
    box("soilBand", (XC, 0, TOP - 0.36), (BW + 0.04, BD + 0.04, 0.12), mat("soil2", (0.37, 0.23, 0.13)), 0.04)
    box("grass", (XC, 0, TOP - 0.09), (BW + 0.12, BD + 0.12, 0.18), grass, 0.07)
    for _ in range(9):                                 # a few stones in the soil
        s = rng.uniform(0.10, 0.2)
        box("stone", (XC + rng.uniform(-BW / 2 + 0.4, BW / 2 - 0.4), -BD / 2 - 0.01, rng.uniform(-0.45, 0.2)),
            (s * 1.4, 0.08, s), M["baseB"], 0.04, rot=0.0)
    crack = []
    hot = mat("crackHot", (0.85, 0.03, 0.01), emit=(1.0, 0.02, 0.0), strength=0.55, clay=0)
    gap = mat("crackGap", (0.10, 0.05, 0.04), 0.9)
    for (x0, z0, x1, z1, d0) in CRACK:
        L = math.hypot(x1 - x0, z1 - z0) + 0.05
        th0 = kit.lerp(0.15, 0.055, min(d0 / (0.6 * CRACK_LEN), 1.0))
        for (m, th, y) in ((gap, th0 + 0.11, -0.005), (hot, th0, -0.03)):
            o = box("crack", (0, 0, 0), (1.0, 0.07, th), m, 0.02)
            o.data.transform(Matrix.Translation((0.5, 0, 0)))
            o.location = (XC + x0, -BD / 2 + y, z0)
            o.rotation_euler = (0, -math.atan2(z1 - z0, x1 - x0), 0)
            crack.append((o, L, d0))
    figs = [figure(M["shirt"][rng.randrange(7)], M["skin"][rng.randrange(5)], M["hair"][rng.randrange(5)],
                   M["pants"][rng.randrange(3)], M["eye"]) for _ in range(12)]
    crowd = [dict(b=inst("body", figs[p["var"]][0]), a=inst("arms", figs[p["var"]][1])) for p in PPL]
    you = kit.person(M, rng, you=True)
    you["size"] = 0.80

    key = M["_key"]
    key.location = (-8, -11, 15)
    key.data.energy, key.data.size = 1200, 7.0
    key.rotation_euler = (GC - key.location).to_track_quat("-Z", "Y").to_euler()
    light(sc, "fill", 260, (3.0, -11, 2.0), (0, 0, CZ - 1.0), 4.0, (1.0, 0.9, 0.8))
    light(sc, "key2", 1450, (XC - 7, -9, 11), (XC, -0.5, 0.5), 6.0)
    light(sc, "fill2", 200, (XC + 4, -11, 1.5), (XC, -BD / 2, 0.3), 4.0, (1.0, 0.9, 0.8))
    return sc, dict(M=M, dot=dot, ring=ring, beads=beads, lupa=lupa, lfoot=lfoot, things=things, streaks=streaks,
                    sliver=sliver, crack=crack, crowd=crowd, you=you)


# ---------------------------------------------------------------------------------------------- posing
def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    zeta = _zeta(t)
    cnt = count(t)

    # the crowd: as many of them on the ground chunk as the counter says
    here = cnt / 8e9
    for p, o in zip(PPL, O["crowd"]):
        h, sq, arms = jump(t - p["lag"])
        air = min(h / 0.08, 1.0)
        z = TOP + h + 0.010 * math.sin(t * 2.3 + p["ph"]) * air
        s = p["size"] * kit.smooth((here - 0.95 * p["ord"]) / 0.05)
        if s <= 0:
            o["b"].scale = o["a"].scale = (0, 0, 0)
            continue
        w = s * (1 + (1 - sq) * 0.45)
        rz = p["face"] + 0.06 * math.sin(t * 0.8 + p["ph"])
        o["b"].location = (p["x"], p["y"], z)
        o["b"].rotation_euler = (0, 0, rz)
        o["b"].scale = (w, w, s * sq)
        o["a"].location = (p["x"], p["y"], z + 0.31 * arms * s * sq)
        o["a"].rotation_euler = (0, 0, rz)
        o["a"].scale = (w * (1 + 0.15 * arms), w, s * sq)
    h, sq, arms = jump(t)
    you = O["you"]
    look = 0.55 * math.sin((t - T_LAND - 0.9) * 3.4) * kit.ramp(t, T_LAND + 0.9, T_LAND + 1.2)   # "…and?"
    air = min(h / 0.08, 1.0)
    yz = TOP + h + 0.012 * math.sin(t * 2.3) * air
    kit.pose_person(you, (YOU[0], YOU[1], yz), (math.sin(look), -math.cos(look)), False, t, 1.0)
    ys = you["size"]
    you["root"].scale = (ys * (1 + (1 - sq) * 0.45), ys * (1 + (1 - sq) * 0.45), ys * sq)
    for a, sx in (("armL", -1), ("armR", 1)):
        you["parts"][a].location = (sx * kit.lerp(0.235, 0.27, arms), 0, kit.lerp(0.47, 0.78, arms))

    # the crack: there in the hook, gone with the rewind, and it never comes back
    grown = CRACK_LEN * (0.72 + 0.28 * kit.ramp(t, 0.0, 1.3)) * (1 - kit.ramp(t, T_REW, T_REW + 0.8)) if t < 4 else 0.0
    for (o, L, d0) in O["crack"]:
        k = min(max((grown - d0) / L, 0.0), 1.0)
        o.scale = (L * k, 1, 1) if k > 0 else (0, 0, 0)

    # the globe: beads slide to the meeting point, the dot grows with the count
    for b, o in zip(BEADS, O["beads"]):
        u = (t - b["t0"]) / (b["t1"] - b["t0"])
        if 0 < u < 1:
            d = b["a"].slerp(DOT_DIR, kit.smooth(u))
            o.location = GC + d * (R + 0.12)
            s = kit.pop(t, b["t0"], 0.25) * (1 - kit.ramp(u, 0.9, 1.0))
            o.scale = (s, s, s)
        else:
            o.scale = (0, 0, 0)
    g = math.sqrt(cnt / 8e9)
    ds = 0.062 * g
    O["dot"].scale = (ds, ds, ds * 0.6)
    rs = g * (0.17 + 0.03 * math.sin(t * 4.0)) * (1 - 0.45 * kit.ramp(t, T_DOT0, T_DOT1))
    O["ring"].scale = (rs, rs, rs)

    # the magnifier
    lupa = O["lupa"]
    lx = LC.x - 8.0 * (1 - kit.ease((t - T_LUPA0) / (T_LUPA1 - T_LUPA0))) - 8.0 * kit.ramp(t, T_OUT1 + 0.2, T_BACK0 + 0.4)
    lupa.location = (lx, LC.y, LC.z)
    wob = 0.10 * math.sin((t - T_LUPA1) * 7) * math.exp(-(t - T_LUPA1) * 4) if t > T_LUPA1 else 0.0    # settles
    lupa.rotation_euler = (-_e, wob, 0)
    stick_end = LC - V((0, math.sin(_e), math.cos(_e))) * ((LC.z + 0.62) / math.cos(_e))
    O["lfoot"].location = (lx, stick_end.y, -0.52)
    for k, o in enumerate(O["things"]):
        S = min(10 ** (zeta - LEVELS[k]), S_COVER)
        if S < 0.004:
            o.scale = (0, 0, 0)
        else:
            o.scale = (1.1 * S, 0.3 * (0.7 + 0.3 * min(S, 1.0)), 0.86 * S)
    # zoom streaks while the view dives past the atom
    kz = kit.ramp(zeta, 10.3, 10.8) * (1 - kit.ramp(zeta, 12.3, 13.0))
    for (ang, ph), o in zip(STREAKS, O["streaks"]):
        f = (zeta / 1.5 + ph) % 1.0
        r = 0.07 * (2.2 / 0.07) ** f
        o.location = (r * math.cos(ang), -0.14, r * math.sin(ang))
        o.rotation_euler = (0, -ang, 0)
        kk = kz * kit.smooth(f / 0.12) * (1 - kit.smooth((f - 0.85) / 0.15))
        o.scale = (0.55 * r * kk, 1, (0.35 + 0.8 * r) * kk) if kk > 0 else (0, 0, 0)
    w = 2.2 * SHIFT * 10 ** zeta / 0.6
    O["sliver"].scale = (w, w, w) if w > 0.01 else (0, 0, 0)

    # camera: crowd, globe, the dot, crowd, globe, the magnifier, globe, crowd (chained, one move at a time)
    crowd_t = V((XC, -BD / 2 + 0.75, 1.15))
    k_globe = kit.ramp(t, 2.8, 4.6) * (1 - kit.ramp(t, T_CROWD0, T_CROWD1)) + \
        kit.ramp(t, T_GLOBE0, T_GLOBE1) * (1 - kit.ramp(t, T_BACK0, T_BACK1))
    k_dot = kit.ramp(t, T_DOT0, T_DOT1) * (1 - kit.ramp(t, T_CROWD0, T_CROWD0 + 1.0))
    k_lens = kit.ramp(t, T_IN0, T_IN1) * (1 - kit.ramp(t, T_OUT0, T_OUT1))
    k_tight = kit.ramp(t, 16.4, 17.6) * (1 - kit.ramp(t, T_GLOBE0, T_GLOBE0 + 0.6))      # a little closer for the jump
    tgt, lens = crowd_t, kit.lerp(195.0, 215.0, k_tight)
    tgt, lens = tgt.lerp(V((0, 0, CZ - 0.25)), k_globe), kit.lerp(lens, 122.0, k_globe)
    tgt, lens = tgt.lerp(DOT + V((0.25, 0, 0.5)), k_dot), kit.lerp(lens, 250.0, k_dot)
    tgt, lens = tgt.lerp(LC, k_lens), kit.lerp(lens, 262.0, k_lens)
    kit.aim(M, tgt, az=AZ, el=EL, dist=DIST, lens=lens)
    return {"pts": {"you": (YOU[0], YOU[1], yz + 1.72 * ys), "dot": tuple(DOT), "globe": tuple(GC + V((0, -R, 0))),
                    "lc": (lx, LC.y, LC.z), "lr": (lx + LS, LC.y, LC.z)},
            "count": round(cnt), "h": round(30.0 * h / HJ, 2), "zeta": round(zeta, 4)}


if __name__ == "__main__":
    kit.run(build, pose, N)

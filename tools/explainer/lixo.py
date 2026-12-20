"""CuboLab #30: "Quanto lixo você produz na vida?" (a kitchen bin, a pile of trash bags that grows into a mountain).

Facts shown (all "cerca de"): a person in Brazil throws away about 1 kg of household/urban waste a day. One chain
all the way: kg = days x 1.0. A week (7 kg) is about one full trash bag; a month about 30 kg; a year about 365 kg,
roughly the weight of a piano (a grand piano is 300-500 kg); 80 years (29,220 days) about 29,220 kg, about
29 tonnes, about 5 adult African elephants (about 6 t each). The models are toys, not to scale with each other.
Everything is a pure function of the frame: days(t) drives the counter, the bin, the bags and the mountain.
    python tools/explainer/lixo.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402
import bmesh  # noqa: E402  (after bpy)
from mathutils import Euler, Matrix  # noqa: E402

END = 45.5
N = int(END * FPS)
V = kit.Vector
bpy = kit.bpy

# ---- facts ----
KG_DAY = 1.0                              # kg of trash a day (Brazil, about)
BAG_DAYS = 7                              # one full bag a week
LIFE = 80 * 365.25                        # days in 80 years (29,220)
ELEPHANT_KG = 6000.0                      # an adult African elephant, about

# ---- timing (keep in step with lixo_overlay.py) ----
T_CUT = 2.4                               # the hook (the lifetime mountain) cuts to an empty bin
DAY0, DAY1 = 3.0, 8.4                     # the first day, in "real" time
DROPS = (3.6, 4.85, 6.1, 7.35)            # the four things thrown away on day 1 (release times)
ACC = [(9.4, 12.4, 7.0), (14.6, 17.2, 30.0), (19.4, 22.6, 365.0), (26.6, 32.6, LIFE)]   # time-lapses
T_PIANO, T_PIANO_OFF = 23.0, 25.0         # the piano drops onto the scale, then slides away
T_ELE = (33.8, 34.2, 34.6, 35.0, 35.4)  # the elephants land
T_PULL, T_CARD = 36.8, 40.5

# ---- layout (x across the screen, z up, the camera looks along +y) ----
P = (-1.7, 0.95)                          # the pile / mountain
B = (-0.05, -1.1)                         # the kitchen bin
BIN_R, BIN_H = 0.30, 0.66
YOU = (0.75, -1.2)
YOU_HEAD = (-0.62, -0.78)                 # facing the bin, mostly towards the camera
SC = (2.4, -0.5)                         # the scale
PLATE = 0.30                              # top of the scale's plate
M_FULL, M_START = 5.4, 2.0                # mountain height at 80 years, and when it first appears
LAYERS = [(5, 4), (4, 3), (3, 3), (3, 2), (2, 2), (1, 1)]   # the year's 52 bags


def _sstep(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def days(t):
    """Days of trash since the start of the count (constant between the time-lapses)."""
    if t < DAY0:
        return 0.0
    if t < DAY1:
        return (t - DAY0) / (DAY1 - DAY0)
    d = 1.0
    for t0, t1, target in ACC:
        if t <= t0:
            return d
        if t < t1:
            return d + (target - d) * _sstep((t - t0) / (t1 - t0))
        d = target
    return d


def hook_days(t):
    return LIFE - 4200 * (1 - kit.ease(t / 1.7))


def slope(t):
    return (days(t + 0.01) - days(t - 0.01)) / 0.02


def fast(t):
    """0 = calm, 1 = bags leaving the bin faster than the eye can follow."""
    return kit.ramp(slope(t) / BAG_DAYS, 1.2, 3.5)


def _time_of(d):
    lo, hi = DAY0, END
    for _ in range(50):
        mid = (lo + hi) / 2
        if days(mid) < d:
            lo = mid
        else:
            hi = mid
    return hi


def _slots():
    rng = random.Random(3)
    out = []
    for li, (nx, ny) in enumerate(LAYERS):
        layer = []
        for i in range(nx):
            for j in range(ny):
                x = P[0] + (i - (nx - 1) / 2) * 0.5 + rng.uniform(-0.04, 0.04)
                y = P[1] + (j - (ny - 1) / 2) * 0.5 + rng.uniform(-0.04, 0.04)
                layer.append((x, y, 0.03 + li * 0.42, rng.uniform(0, 6.28), rng.randrange(3)))
        layer.sort(key=lambda s: (s[1] - B[1]) * 1.6 + abs(s[0] - B[0]))
        out += layer
    return out


SLOTS = _slots()
BAG_T = [_time_of(BAG_DAYS * (k + 1)) for k in range(len(SLOTS))]     # when bag k leaves the bin


def _stream():
    """Things thrown into the bin during the time-lapses (launch times)."""
    out, t = [], DAY1
    while t < ACC[-1][1]:
        if slope(t) > 0.6:
            out.append(t)
            t += 0.105
        else:
            t += 0.02
    return out


STREAM = _stream()
FLY = 0.42                                # flight time of a thrown thing
LIFE_BAGS = [t for t in (ACC[3][0] + 0.3 + 0.1 * k for k in range(60)) if t < ACC[3][1] - 0.5]


def _city():
    rng = random.Random(21)
    out = []
    rows = [(5.5, [-9.5, -6.2, 6.4, 9.6]), (9.5, [-11.5, -7.0, -2.5, 2.4, 7.2, 11.8]),
            (15.0, [-14.5, -8.8, -3.0, 3.2, 9.0, 14.8]), (22.0, [-17, -10, -3.4, 3.6, 10.5, 17.5])]
    for y, xs in rows:
        for x in xs:
            out.append((x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.8, 0.8), M_FULL * rng.uniform(0.8, 1.05),
                        rng.uniform(0, 6.28)))
    return out


CITY = _city()


# ---- geometry helpers ----
_BAG = []


def _bag_geom():
    """A tied clay trash bag (about 0.54 wide, 0.72 tall, bottom at z=0): (vertices, faces), built once."""
    if _BAG:
        return _BAG[0]
    bm = bmesh.new()
    r = bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=12, radius=1.0)
    for v in r["verts"]:
        x, y, z = v.co
        th = math.atan2(y, x)
        lump = 1 + 0.07 * math.sin(3 * th + 2.1 * z) + 0.04 * math.sin(7 * th - 3 * z)
        pinch = 1 - 0.62 * kit.smooth((z - 0.3) / 0.7)
        zz = 0.30 + 0.30 * z
        if zz < 0.05:
            zz = 0.05 + (zz - 0.05) * 0.3
        v.co = V((x * 0.27 * lump * pinch, y * 0.25 * lump * pinch, zz))
    r = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.065)
    bmesh.ops.translate(bm, vec=V((0, 0, 0.62)), verts=r["verts"])
    for sx in (-1, 1):
        r = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0)
        for v in r["verts"]:
            x, y, z = v.co
            a = sx * 0.6
            x, z = x * 0.10, z * 0.04
            v.co = V((x * math.cos(a) - z * math.sin(a) + sx * 0.075, y * 0.03, x * math.sin(a) + z * math.cos(a) + 0.69))
    bm.verts.index_update()
    _BAG.append(([v.co.copy() for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]))
    bm.free()
    return _BAG[0]


def _bag_into(bm, mtx, mi):
    """Add one bag, transformed by mtx, with material index mi."""
    vs, fs = _bag_geom()
    nv = [bm.verts.new(mtx @ c) for c in vs]
    for f in fs:
        nf = bm.faces.new([nv[k] for k in f])
        nf.material_index = mi
        nf.smooth = True


def mesh_from(bm, name, mats):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me


def obj(name, me, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    return o


def m_radius(h):
    """Radius of the unit mountain (height 1) at height h, without the lumps."""
    t = min(max(h / 0.97, 0.0), 1.0)
    return 0.44 * (1 - t) ** 0.5


def mountain_mesh(mats):
    bm = bmesh.new()
    r = bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1.0)
    for v in r["verts"]:
        x, y, z = v.co
        th = math.atan2(y, x)
        if z < 0:
            v.co = V((x * 0.44, y * 0.44, z * 0.02))
            continue
        t = math.asin(min(z, 1.0)) / (math.pi / 2)
        lump = 1 + 0.06 * math.sin(5 * th + 7 * t) + 0.05 * math.sin(11 * th - 13 * t + 1)
        R = 0.44 * (1 - t) ** 0.5 * lump
        v.co = V((math.cos(th) * R, math.sin(th) * R, t * 0.97))
    for f in bm.faces:
        f.material_index = 0
        f.smooth = True
    rng = random.Random(7)
    k = 0
    while k < 260:
        h = 0.95 * rng.random() ** 1.15
        if rng.random() > m_radius(h) / 0.44 + 0.08:
            continue
        th = rng.uniform(0, 2 * math.pi)
        rr = m_radius(h) * 0.92
        s = 0.20 * rng.uniform(0.85, 1.15)
        mtx = (Matrix.Translation((rr * math.cos(th), rr * math.sin(th), h - 0.05))
               @ Euler((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(0, 6.28))).to_matrix().to_4x4()
               @ Matrix.Scale(s, 4))
        _bag_into(bm, mtx, 1 + rng.randrange(3))
        k += 1
    _bag_into(bm, Matrix.Translation((0, 0, 0.93)) @ Matrix.Scale(0.17, 4), 2)
    return mesh_from(bm, "mountain", mats)


def bag_mesh(m):
    bm = bmesh.new()
    _bag_into(bm, Matrix(), 0)
    return mesh_from(bm, "bag", [m])


def build_piano(M):
    blk = mat("piano", (0.09, 0.08, 0.08), 0.6)
    parts = [box("pCase", (0, 0.05, 0.62), (1.25, 0.95, 0.30), blk, 0.08),
             kit.cyl("pTail", (0.30, 0.42, 0.62), 0.52, 0.30, blk, 40),
             box("pLid", (0.05, 0.38, 1.02), (1.2, 0.95, 0.05), blk, 0.02),
             box("pStick", (0.30, 0.0, 0.88), (0.04, 0.04, 0.32), M["trim"], 0.01),
             box("pKeys", (0, -0.50, 0.66), (1.15, 0.22, 0.06), M["white"], 0.02),
             box("pCheek", (-0.62, -0.48, 0.70), (0.08, 0.26, 0.16), blk, 0.03),
             box("pCheek", (0.62, -0.48, 0.70), (0.08, 0.26, 0.16), blk, 0.03),
             box("pStand", (0, -0.30, 0.86), (0.55, 0.04, 0.22), blk, 0.02)]
    parts[2].rotation_euler.x = -0.45
    parts[2].location = (0.05, 0.30, 0.92)
    for k in range(9):
        if k % 7 in (2, 6):
            continue
        parts.append(box("pBlack", (-0.50 + k * 0.125, -0.47, 0.70), (0.055, 0.12, 0.04), M["eye"], 0.01))
    for x, y in ((-0.48, -0.30), (0.48, -0.30), (0.45, 0.70)):
        parts.append(kit.cyl("pLeg", (x, y, 0.24), 0.07, 0.48, blk, 16))
    return kit.group("piano", parts)


def build_elephant(gm, M):
    parts = [box("eBody", (0, 0, 0.80), (1.05, 0.66, 0.66), gm, 0.24)]
    for x in (-0.32, 0.32):
        for y in (-0.2, 0.2):
            parts.append(box("eLeg", (x, y, 0.27), (0.22, 0.22, 0.54), gm, 0.07))
    parts.append(box("eHead", (0.58, 0, 0.98), (0.44, 0.48, 0.50), gm, 0.16))
    for sy in (-1, 1):
        parts.append(box("eEar", (0.50, sy * 0.36, 0.98), (0.08, 0.34, 0.46), gm, 0.03))
        parts.append(box("eEye", (0.80, sy * 0.12, 1.06), (0.03, 0.06, 0.09), M["eye"], 0.01))
        parts.append(box("eTusk", (0.84, sy * 0.13, 0.78), (0.16, 0.05, 0.05), M["white"], 0.02))
    parts.append(box("eTrunk1", (0.84, 0, 0.84), (0.16, 0.15, 0.30), gm, 0.06))
    parts.append(box("eTrunk2", (0.90, 0, 0.62), (0.13, 0.13, 0.24), gm, 0.05))
    parts[-1].rotation_euler.y = 0.25
    parts.append(box("eTail", (-0.55, 0, 0.75), (0.05, 0.05, 0.30), gm, 0.02))
    parts[-1].rotation_euler.y = 0.35
    return kit.group("elephant", parts)


def build_items(M):
    """The four things thrown away: banana peel, bottle, small box, plastic bag. Each is a group at its centre."""
    peel = mat("peel", (0.90, 0.72, 0.20))
    glass = mat("bottle", (0.46, 0.66, 0.62))
    card = mat("card", (0.70, 0.52, 0.32))

    def banana():
        ps = [kit.ball("peelC", (0, 0, 0.02), 0.07, peel, 16)]
        for k in range(3):
            a = k * 2.1
            b = box("peelF", (0.11 * math.cos(a), 0.11 * math.sin(a), -0.02), (0.20, 0.07, 0.03), peel, 0.012)
            b.rotation_euler = (0, 0.5, a)
            ps.append(b)
        ps.append(box("peelStem", (0, 0, 0.10), (0.03, 0.03, 0.07), M["shelf"], 0.01))
        return kit.group("itemPeel", ps)

    def bottle():
        return kit.group("itemBottle", [kit.cyl("bBody", (0, 0, 0), 0.075, 0.24, glass, 20),
                                        kit.cyl("bNeck", (0, 0, 0.16), 0.035, 0.09, glass, 14),
                                        kit.cyl("bCap", (0, 0, 0.215), 0.04, 0.03, M["red"], 14)])

    def carton():
        return kit.group("itemBox", [box("cBox", (0, 0, 0), (0.24, 0.16, 0.18), card, 0.025),
                                     box("cFlap", (0, 0.07, 0.10), (0.22, 0.03, 0.06), card, 0.01)])

    def sack():
        bm = bmesh.new()
        _bag_into(bm, Matrix.Translation((0, 0, -0.1)) @ Matrix.Scale(0.33, 4), 0)
        return kit.group("itemSack", [obj("sack", mesh_from(bm, "sack", [M["white"]]))])
    return [banana, bottle, carton, sack]


def build():
    rng = random.Random(30)
    sc, M = kit.start("B")
    # the model's base (kitchen tiles), the far wall
    W, D, cx, cy = 9.6, 5.8, 0.15, 0.8
    box("base", (cx, cy, -0.36), (W + 0.3, D + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (cx, cy, -0.07), (W + 0.12, D + 0.12, 0.12), M["baseB"], 0.04)
    nx, ny = 12, 7
    tw, td = W / nx, D / ny
    for i in range(nx):
        for j in range(ny):
            box("tile", (cx - W / 2 + tw * (i + 0.5), cy - D / 2 + td * (j + 0.5), 0.0), (tw - 0.035, td - 0.035, 0.06),
                M["floor"][(i + j) % 2], 0.02)
    box("backwall", (0, 40, 18), (260, 0.4, 60), mat("backwall", (0.25, 0.37, 0.38)), 0.0)

    bagm = [mat("bagA", (0.10, 0.10, 0.11)), mat("bagB", (0.70, 0.68, 0.62)), mat("bagC", (0.20, 0.25, 0.34))]
    bag_me = [bag_mesh(m) for m in bagm]

    # the bin: body, rim, pedal, a lid hinged at the back, and the liner bag that rises inside
    binm = mat("bin", (0.42, 0.55, 0.40))
    kit.cyl("binBody", (B[0], B[1], BIN_H / 2 + 0.03), BIN_R, BIN_H, binm, 40)
    kit.cyl("binRim", (B[0], B[1], BIN_H + 0.01), BIN_R + 0.02, 0.06, M["trim"], 40)
    box("binPedal", (B[0], B[1] - BIN_R - 0.04, 0.07), (0.18, 0.12, 0.05), M["dark"], 0.02)
    lid = kit.cyl("binLid", (0, -BIN_R, 0.0), BIN_R + 0.03, 0.05, binm, 40)
    knob = box("binKnob", (0, -BIN_R * 1.6, 0.035), (0.12, 0.05, 0.04), M["dark"], 0.015)
    hinge = kit.group("binHinge", [lid, knob], (B[0], B[1] + BIN_R, BIN_H + 0.06))
    box("binHingeBlock", (B[0], B[1] + BIN_R + 0.02, BIN_H + 0.05), (0.16, 0.08, 0.08), M["dark"], 0.02)
    liner = obj("liner", bag_me[0])

    # the scale (a platform with a dial at the front)
    box("scBase", (SC[0], SC[1], 0.14), (2.6, 2.4, 0.22), M["baseB"], 0.06)
    plate = box("scPlate", (SC[0], SC[1], PLATE - 0.04), (2.45, 2.25, 0.08), mat("steel", (0.62, 0.64, 0.62)), 0.03)
    box("scConsole", (SC[0], SC[1] - 1.27, 0.25), (0.8, 0.16, 0.44), M["baseA"], 0.06)
    kit.cyl("scDial", (SC[0], SC[1] - 1.36, 0.27), 0.18, 0.04, M["white"], 40, (math.pi / 2, 0, 0))
    kit.cyl("scDialRim", (SC[0], SC[1] - 1.35, 0.27), 0.21, 0.03, M["dark"], 40, (math.pi / 2, 0, 0))
    needle = box("scNeedle", (0, 0, 0.07), (0.03, 0.015, 0.15), M["red"], 0.005)
    hub = kit.ball("scHub", (0, -0.01, 0), 0.028, M["dark"], 12)
    dial = kit.group("scNeedle", [needle, hub], (SC[0], SC[1] - 1.39, 0.27))

    piano = build_piano(M)
    gm = mat("elephant", (0.36, 0.35, 0.37))
    eles = [build_elephant(gm, M) for _ in range(5)]

    # bags: the year's pile (each also flies out of the bin), the bags that fly into the mountain
    pile = [obj("bag", bag_me[s[4]]) for s in SLOTS]
    flyers = [obj("flyBag", bag_me[k % 3]) for k in range(8)]
    mmats = [mat("heap", (0.08, 0.075, 0.07))] + bagm
    m_me = mountain_mesh(mmats)
    mountain = obj("mountain", m_me, (P[0], P[1], 0.03))
    city = []
    for x, y, s, rz in CITY:
        o = obj("cityHeap", m_me, (x, y, 0.0))
        o.rotation_euler.z = rz
        p = kit.person(M, rng)
        city.append((o, p, s, x, y))

    makers = build_items(M)
    hero = [makers[k]() for k in range(4)]
    pool = [makers[k % 4]() for k in range(12)]

    you = kit.person(M, rng, you=True)
    you["size"] = 1.15

    key = M["_key"]
    key.location = (-10, -13, 17)
    key.data.energy, key.data.size = 3400, 9.0
    key.rotation_euler = (V((0, 0.5, 1.5)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 800, (1.0, 0.9, 0.8), 6.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (6.0, -12, 2.0)
    o.rotation_euler = (V((0.5, 0, 1.2)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, hinge=hinge, liner=liner, plate=plate, dial=dial, piano=piano, eles=eles,
                    pile=pile, flyers=flyers, mountain=mountain, city=city, hero=hero, pool=pool)


# ---- posing helpers ----
def bez(p0, p1, p2, u):
    return tuple((1 - u) ** 2 * a + 2 * (1 - u) * u * b + u * u * c for a, b, c in zip(p0, p1, p2))


def arc(p0, p2, lift, u):
    mid = ((p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2, max(p0[2], p2[2]) + lift)
    return bez(p0, mid, p2, u)


def hide(o):
    o.scale = (0, 0, 0)


def you_world(local, k):
    a = math.atan2(YOU_HEAD[1], YOU_HEAD[0]) + math.pi / 2
    x, y, z = (c * k for c in local)
    return (YOU[0] + x * math.cos(a) - y * math.sin(a), YOU[1] + x * math.sin(a) + y * math.cos(a), 0.03 + z)


def m_scale(t):
    """Height of the mountain (0 = not there)."""
    if t < T_CUT:
        return M_FULL
    if t < ACC[3][0]:
        return 0.0
    d = days(t)
    g = (d ** (1 / 3) - 365 ** (1 / 3)) / (LIFE ** (1 / 3) - 365 ** (1 / 3))
    return kit.lerp(M_START, M_FULL, g)


def drop_z(t, t_land, h=3.2, dur=0.42):
    """Height above the landing spot for something dropped from h, with a small bounce after."""
    if t >= t_land:
        u = t - t_land
        return 0.08 * abs(math.sin(u * 9.0)) * math.exp(-u * 7.0)
    u = (t - (t_land - dur)) / dur
    return h * (1 - max(u, 0.0) ** 2)


def needle_angle(t):
    """The dial on a log scale (it only has to show 'heavier'): -120 degrees empty, +120 at 30 tonnes."""
    kg = 0.0
    if T_PIANO + 0.1 <= t < T_PIANO_OFF + 0.4:
        kg = 380.0 * kit.ramp(t, T_PIANO + 0.38, T_PIANO + 0.6) * (1 - kit.ramp(t, T_PIANO_OFF, T_PIANO_OFF + 0.35))
    kg += ELEPHANT_KG * sum(kit.ramp(t, te, te + 0.25) for te in T_ELE)
    f = math.log10(1 + kg) / math.log10(30001)
    wob = 0.0
    for te in (T_PIANO + 0.38,) + T_ELE:
        if t > te:
            wob += 0.12 * math.sin((t - te) * 16) * math.exp(-(t - te) * 5)
    return math.radians(-120 + 240 * f) + wob


def pose(sc, O, i):
    t = i / FPS
    M, you = O["M"], O["you"]
    hook = t < T_CUT
    d = hook_days(t) if hook else days(t)
    w = 0.0 if hook else fast(t)
    k = you["size"]

    # the subject by the bin: throws things in, looks up at the mountain, cheers at the end of each time-lapse
    raise_l = 0.0
    for td in DROPS:
        raise_l = max(raise_l, kit.ramp(t, td - 0.75, td - 0.45) * (1 - kit.ramp(t, td + 0.05, td + 0.35)))
    streaming = 0.0 if hook else kit.ramp(slope(t), 0.4, 1.0)
    raise_l = max(raise_l, streaming * (0.55 + 0.45 * math.sin(2 * math.pi * t / 0.21)))
    look = 1.0 if hook else kit.ramp(t, 28.0, 29.2)
    hop = 0.0
    for t0, hh in ((ACC[0][1], 0.12), (ACC[1][1], 0.12), (ACC[2][1], 0.14), (T_ELE[-1], 0.16), (T_ELE[-1] + 0.5, 0.14)):
        if t0 <= t <= t0 + 0.45:
            hop += hh * math.sin(math.pi * (t - t0) / 0.45)
    head = YOU_HEAD
    if look > 0:
        ang = math.atan2(YOU_HEAD[1], YOU_HEAD[0]) - 0.35 * look
        head = (math.cos(ang), math.sin(ang))
    kit.pose_person(you, (YOU[0], YOU[1], 0.03 + hop), head, False, t, 1.0, tilt=(-0.16 * look, 0.0))
    arm = you["parts"]["armL"]
    arm.location = (kit.lerp(-0.235, -0.27, raise_l), 0, kit.lerp(0.47, 0.78, raise_l))
    ar = you["parts"]["arrow"]
    ar.scale = (0.8, 0.8, 0.8)
    ar.location.z = 1.42 + 0.04 * math.sin(t * 5.0)
    hand = you_world((-0.27, -0.06, 1.02), k)

    # the four things of day 1: held up, then thrown into the bin
    bin_in = (B[0], B[1], BIN_H - 0.02)
    item_pt = hand
    lid_open = 0.0
    for n, (g, td) in enumerate(zip(O["hero"], DROPS)):
        if hook or t < td - 0.62 or t > td + FLY:
            hide(g)
            continue
        if t < td:
            s = kit.pop(t, td - 0.62, 0.25)
            g.location, g.scale = hand, (s, s, s)
            g.rotation_euler = (0, 0, 0.3 * n)
            item_pt = hand
        else:
            u = (t - td) / FLY
            p = arc(hand, bin_in, 0.45, u)
            g.location = p
            g.rotation_euler = (2.5 * u, 1.5 * u, 0.3 * n)
            g.scale = (1, 1, 1) if p[2] > BIN_H - 0.06 or u < 0.5 else (0, 0, 0)
            item_pt = p
        lid_open = max(lid_open, kit.ramp(t, td - 0.3, td - 0.05) * (1 - kit.ramp(t, td + FLY, td + FLY + 0.3)))

    # the stream of things during the time-lapses (a pool of objects, each on its own arc)
    for g in O["pool"]:
        hide(g)
    if not hook:
        for n, ts in enumerate(STREAM):
            if ts > t:
                break
            u = (t - ts) / FLY
            if u >= 1:
                continue
            g = O["pool"][n % len(O["pool"])]
            p = arc(hand, (B[0] + 0.05 * ((n % 3) - 1), B[1], BIN_H - 0.02), 0.4, u)
            g.location = p
            g.rotation_euler = (3 * u + n, 2 * u, n * 0.7)
            g.scale = (1, 1, 1) if p[2] > BIN_H - 0.05 or u < 0.5 else (0, 0, 0)

    # the liner rises with the week's trash; at 7 days it is tied and flies to the pile
    lvl = (d / BAG_DAYS) % 1.0 if not hook else 0.35
    if not hook and d >= BAG_DAYS * len(SLOTS) and t >= ACC[3][0]:
        lvl = (d / BAG_DAYS) % 1.0
    lvl = kit.lerp(lvl, 0.62, w)
    top = 0.40 + 0.46 * lvl
    lo = O["liner"]
    if lvl < 0.04:
        hide(lo)
    else:
        lo.location = (B[0], B[1], top - 0.72)
        lo.scale = (1.0, 1.0, 1.0)
        lo.rotation_euler = (0, 0, 0.4)
    lid_open = max(lid_open, kit.ramp(top, BIN_H - 0.02, BIN_H + 0.12))
    lid_open = kit.lerp(lid_open, 0.75 + 0.25 * math.sin(t * 31.0), max(w, streaming * 0.7))
    O["hinge"].rotation_euler = (-math.radians(78) * lid_open, 0, 0)

    # the year's pile: bag k flies out of the bin when the count passes 7(k+1) days
    hm = m_scale(t)
    start = (B[0], B[1], 0.86 - 0.72)
    pile_top = 0.0
    for n, (o, s, tb) in enumerate(zip(O["pile"], SLOTS, BAG_T)):
        if hook or t < tb:
            hide(o)
            continue
        dur = 0.6 if n < 6 else 0.5
        u = (t - tb) / dur
        end = (s[0], s[1], s[2])
        if u < 1:
            p = arc(start, end, 0.9, kit.smooth(u) * 0.35 + u * 0.65)
            o.location = p
            o.rotation_euler = (0.3 * math.sin(u * 3), 0, s[3] * u)
            o.scale = (1, 1, 1)
        else:
            sq = 0.12 * math.sin(min((u - 1) * dur / 0.3, 1) * math.pi)
            o.location = end
            o.rotation_euler = (0, 0, s[3])
            o.scale = (1 + sq * 0.5, 1 + sq * 0.5, 1 - sq)
            pile_top = max(pile_top, s[2] + 0.72)
        if hm > 0:
            rr = m_radius((s[2] + 0.35) / hm) * hm
            if math.hypot(s[0] - P[0], s[1] - P[1]) + 0.18 < rr:
                hide(o)

    # the mountain
    mo = O["mountain"]
    if hm <= 0:
        hide(mo)
    else:
        mo.scale = (hm, hm, hm)
    # bags flying into the mountain during the 80-year time-lapse
    for o in O["flyers"]:
        hide(o)
    for n, tl in enumerate(LIFE_BAGS):
        u = (t - tl) / 0.6
        if 0 <= u < 1:
            th = -0.9 + 0.5 * ((n * 0.37) % 1.0)
            h1 = m_scale(tl + 0.6)
            hh = h1 * (0.45 + 0.25 * ((n * 0.61) % 1.0))
            rr = m_radius(hh / h1) * h1 * 0.9
            end = (P[0] + rr * math.cos(th), P[1] + rr * math.sin(th), hh)
            o = O["flyers"][n % len(O["flyers"])]
            o.location = arc(start, end, 1.0, u)
            o.rotation_euler = (u * 2, 0, n)
            o.scale = (1, 1, 1)

    # the scale: the piano, then five elephants
    pz = PLATE - 0.03 * min(1.0, (needle_angle(t) + math.radians(120)) / math.radians(240) * 1.3)
    O["plate"].location.z = pz - 0.04 + 0.0
    O["dial"].rotation_euler = (0, needle_angle(t), 0)
    pi_ = O["piano"]
    if hook or t < T_PIANO or t > T_PIANO_OFF + 1.2:
        hide(pi_)
    else:
        off = 4.5 * kit.ramp(t, T_PIANO_OFF, T_PIANO_OFF + 1.0) ** 1.6
        pi_.location = (SC[0] + 0.05 + off, SC[1] + 0.05, pz + drop_z(t, T_PIANO + 0.38))
        pi_.rotation_euler = (0, 0, 0.25)
        pi_.scale = (1, 1, 1)
    spots = [(-0.55, 0.55, -0.35), (0.18, 0.62, -0.55), (0.88, 0.55, -0.8), (-0.18, -0.40, -0.45), (0.6, -0.42, -0.7)]
    n_ele = 0
    for g, te, (ex, ey, rz) in zip(O["eles"], T_ELE, spots):
        if hook or t < te - 0.42:
            hide(g)
            continue
        n_ele += t >= te
        g.location = (SC[0] + ex, SC[1] + ey, pz + drop_z(t, te, 1.9, 0.36))
        g.rotation_euler = (0, 0, rz - math.pi / 2)
        s = 0.78
        sq = 0.1 * math.sin(min(max(t - te, 0) / 0.25, 1) * math.pi)
        g.scale = (s * (1 + sq * 0.4), s * (1 + sq * 0.4), s * (1 - sq))

    # the city of mountains (the pull-back at the end)
    for n, (o, p, s, x, y) in enumerate(O["city"]):
        t0 = T_PULL + 0.4 + 0.11 * n
        g = kit.pop(t, t0, 0.45)
        if g <= 0:
            hide(o)
            kit.pose_person(p, (x, y, 0), s=0)
            continue
        o.scale = (1.35 * s * g, 1.35 * s * g, 0.85 * s * g)
        kit.pose_person(p, (x + 1.5, y - 1.6, 0.0), (-0.5, -1.0), False, t, g * 1.1)

    # camera: one move at a time, chained
    tgt, fh, el = V((-0.6, 0.0, 2.7)), 11.2 - 0.4 * kit.ramp(t, 0, T_CUT), 10.0
    k1 = 0.0 if hook else 1.0
    tgt, fh, el = tgt.lerp(V((0.42, -1.05, 0.74)), k1), kit.lerp(fh, 4.1 - 0.15 * kit.ramp(t, T_CUT, 9.0), k1), kit.lerp(el, 12, k1)
    k2 = kit.ramp(t, 10.4, 12.3)
    tgt, fh = tgt.lerp(V((-0.2, -0.45, 1.05)), k2), kit.lerp(fh, 6.0, k2)
    k3 = kit.ramp(t, 17.9, 19.6)
    tgt, fh = tgt.lerp(V((0.5, 0.2, 1.85)), k3), kit.lerp(fh, 11.4, k3)
    k4 = kit.ramp(t, 26.0, 28.8)
    tgt, fh = tgt.lerp(V((-0.1, 0.3, 3.25)), k4), kit.lerp(fh, 14.0, k4)
    k45 = kit.ramp(t, 32.9, 34.1) * (1 - kit.ramp(t, T_PULL - 0.3, T_PULL + 0.6))
    tgt, fh = tgt.lerp(V((1.55, -0.6, 1.45)), k45), kit.lerp(fh, 7.6, k45)
    k5 = kit.ramp(t, T_PULL, T_PULL + 3.0)
    tgt, fh, el = tgt.lerp(V((0.0, 9.0, 3.6)), k5), kit.lerp(fh, 36.0, k5), kit.lerp(el, 24.0, k5)
    lens = 36.0 * 40.0 / fh
    kit.aim(M, tgt, az=-90, el=el, dist=40.0, lens=lens, focus=(tgt.x, min(tgt.y, -0.2) if k5 < 0.5 else tgt.y, tgt.z))
    M["_cam"].data.dof.aperture_fstop = 1.0 + 3.0 * k5

    you_top = (YOU[0], YOU[1], 0.03 + hop + 1.74 * k)
    top_m = (P[0], P[1] - 0.2, 0.03 + max(hm, pile_top))
    return {"pts": {"you": you_top, "item": item_pt, "bin": (B[0], B[1] - 0.3, 0.0),
                    "pile": top_m, "piano": (SC[0], SC[1] - 0.3, PLATE + 1.25), "scale": (SC[0], SC[1] - 1.6, 0.0),
                    "eles": (SC[0], SC[1], PLATE + 1.25)},
            "days": round(d, 4), "fast": round(w, 3), "hook": bool(hook), "ele": int(n_ele)}


if __name__ == "__main__":
    kit.run(build, pose, N)

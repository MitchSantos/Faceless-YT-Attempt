"""CuboLab: "Quantas bactérias vivem em você?" (cute clay bacteria around VOCÊ, two tubes, a tray, a cutaway
belly and a kitchen scale, side by side on the desk).

Facts shown (Sender, Fuchs & Milo, 2016, an estimate for a typical adult): about 38 trillion bacteria against about
30 trillion human cells, so about 1.3 bacteria per human cell; the old "10 bacteria per cell" claim is wrong; most of
them live in the large intestine; all of them together weigh about 0.2 kg (about 200 g); they help digest food.
The tubes are honest: one row of tokens = 2 trillion in both tubes (15 rows of cells, 19 rows of bacteria). The
tray shows 10 cells against 100 bacteria (the myth), then against 13 (the real 1.3 to 1).
Four sets sit side by side (VOCÊ and the tubes, the tray, the belly, the scale); the camera pans between them and
cuts back to VOCÊ for the close. Everything is a pure function of the frame index.
    python tools/explainer/bacterias.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 45.0
N = int(END * FPS)
V = kit.Vector
bpy = kit.bpy
from mathutils import Matrix  # noqa: E402

# ---- facts ----
B_TRI, C_TRI = 38.0, 30.0                 # trillions: bacteria, human cells
PER_ROW = 2.0                             # trillions per row of tokens in the tubes
B_ROWS, C_ROWS = 19, 15
GRAMS = 200

# ---- timing (keep in step with bacterias_overlay.py) ----
T_Q, T_Q1 = 2.2, 4.2                      # camera pulls back from the hook to show the tubes
T_R0, T_R1 = 3.0, 12.0                    # the race (bacteria land at T_R1; cells stop at 30 on the way)
T_PAN1, T_PAN1B = 15.0, 16.8              # pan to the tray
T_STACK0, T_STACK1 = 16.4, 18.4           # the myth: 10 bacteria per cell pile up
T_FALSE = 20.0                            # FALSO: the stacks melt away
T_MELT1 = 21.2                            # the last of them gone: 13 left
T_PAN2, T_PAN2B = 25.0, 26.8              # pan to the belly
T_SPECK0, T_SPECK1 = 26.2, 28.4
T_PAN3, T_PAN3B = 31.5, 33.2              # pan to the scale
T_PILE0, T_PILE1 = 32.6, 35.4
T_BACK = 37.6                             # cut back to VOCÊ, who eats an apple
T_BITE = (38.6, 39.6)
T_CARD = 40.0

# ---- layout ----
YOU_P, YOU_S = (0.0, -0.25), 1.3
TUBE_X, TUBE_Y = 1.62, 0.55               # cells tube at -TUBE_X, bacteria tube at +TUBE_X
TW, TD, TH, TWALL = 1.12, 0.62, 3.25, 0.07
T_Z0 = 0.03                               # tube floor (top of the slab)
ROW_DZ = 0.15
B_S, C_R = 0.13, (0.115, 0.09, 0.074)     # bacterium scale in the tubes, cell radii
SX = 7.2                                 # tray set
TRAY_P, TRAY_X0 = 0.30, SX - 1.35         # token pitch, x of the first column
KEEP2 = (2, 5, 8)                         # the columns that keep a second bacterium (10 cells, 13 bacteria)
SX_CELL_Y, SX_BAC_Y = -0.42, 0.22
ST_DZ, ST_S = 0.135, 0.14
GX = 13.4                                 # belly set
GIANT = 3.4
SCX = 19.2                                # scale set
PLATE_Z = 0.98
PILE_R, PILE_H = 0.62, 0.48
DIAL = (SCX, -0.665, 0.40)
DIAL_MAX, DIAL_SPAN = 500.0, math.radians(320)

COLS = [(0.85, 0.62, 0.20), (0.52, 0.66, 0.44), (0.90, 0.55, 0.46), (0.66, 0.52, 0.74)]


def v_race(t):
    """Trillions counted so far (the same pace for both; cells stop at 30)."""
    u = min(max((t - T_R0) / (T_R1 - T_R0), 0.0), 1.0)
    return B_TRI * (1 - (1 - u) ** 2)


def t_of(v):
    return T_R0 + (T_R1 - T_R0) * (1 - math.sqrt(max(0.0, 1 - v / B_TRI)))


T_CELLS_DONE = t_of(C_TRI)


# ---- mesh helpers ----
def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    o.data.transform(o.matrix_basis)
    o.matrix_basis = Matrix.Identity(4)
    return o


def blob(name, loc, radii, m, seg=24):
    o = kit.ball(name, loc, 1.0, m, seg)
    o.scale = radii
    return o


def bact_mesh(body_m, M, rod=True):
    """A friendly clay bacterium about 1.6 long (rod) or 1.1 wide (round), face toward -y, centre at the origin."""
    body = kit.ball("bact", (0, 0, 0), 0.5, body_m, 28)
    if rod:
        for v in body.data.vertices:
            if abs(v.co.x) > 1e-5:
                v.co.x += math.copysign(0.32, v.co.x)
    else:
        body.scale = (1.1, 1.05, 1.05)
    parts = [body]
    ey = -0.44 if rod else -0.47
    for sx in (-1, 1):
        parts.append(blob("bEye", (sx * 0.2, ey, 0.08), (0.10, 0.08, 0.13), M["eye"], 16))
        parts.append(blob("bShine", (sx * 0.2 + 0.035, ey - 0.075, 0.13), (0.03, 0.02, 0.03), M["white"], 10))
        parts.append(blob("bCheek", (sx * 0.38, ey + 0.05, -0.09), (0.075, 0.03, 0.05), M["cheek"], 12))
    parts.append(blob("bMouth", (0, ey - 0.03, -0.13), (0.075, 0.03, 0.035), M["eye"], 12))
    if rod:                                                       # a little curly tail
        for k in range(5):
            a = k / 4
            parts.append(blob("bTail", (0.86 + 0.18 * a, 0.0, 0.05 * math.sin(a * 5.5)), (0.045, 0.045, 0.045),
                              body_m, 10))
    o = join(parts, "bactSrc")
    me = o.data
    bpy.data.objects.remove(o)
    return me


def cell_mesh(cm, nm):
    body = blob("cell", (0, 0, 0), (1.0, 1.0, 1.0), cm, 28)
    nuc = blob("nucleus", (0.12, -0.66, 0.14), (0.44, 0.4, 0.44), nm, 20)
    o = join([body, nuc], "cellSrc")
    me = o.data
    bpy.data.objects.remove(o)
    return me


def inst(me, name="b"):
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.scale = (0, 0, 0)
    return o


def torus(name, loc, R, r, m, rot=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=12,
                                     location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def tube_curve(name, pts, r, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = r, 5, 14
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def bezier_sample(pts, n):
    """Points along a Catmull-Rom path through pts (close to Blender's auto handles), evenly in parameter."""
    P = [V(p) for p in pts]
    out = []
    segs = len(P) - 1
    for k in range(n):
        u = k / (n - 1) * segs
        i = min(int(u), segs - 1)
        f = u - i
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, segs)]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f +
                          (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3))
    return out


def fib_dome(n, zmin=0.1, seed=0.0):
    out, g = [], math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - (i + 0.5) / n * (1 - zmin)
        r = math.sqrt(max(0.0, 1 - z * z))
        a = i * g + seed
        out.append(V((r * math.cos(a), r * math.sin(a), z)))
    return out


def arm_to(part, sx, a):
    """Swing a person's arm from the shoulder: a < 0 swings it forward (toward -y)."""
    sh = V((sx * 0.235, 0, 0.64))
    d = V((0, math.sin(a), -math.cos(a)))
    part.rotation_euler = (a, 0, 0)
    part.location = sh + d * 0.17


# ---- colon / small intestine paths (giant person's local coords) ----
COLON = [(-0.025, -0.15, 0.315), (-0.105, -0.15, 0.345), (-0.112, -0.15, 0.45), (-0.10, -0.15, 0.565),
         (0.0, -0.15, 0.585), (0.10, -0.15, 0.565), (0.112, -0.15, 0.45), (0.105, -0.15, 0.36),
         (0.04, -0.15, 0.315)]
SMALL = [(-0.055, -0.14, 0.52), (0.055, -0.14, 0.505), (0.06, -0.14, 0.47), (-0.06, -0.14, 0.455),
         (-0.06, -0.14, 0.415), (0.06, -0.14, 0.405), (0.055, -0.14, 0.37), (-0.04, -0.14, 0.36)]
COLON_R, SMALL_R = 0.03, 0.016


def _specks():
    rng = random.Random(41)
    pts = bezier_sample(COLON, 260)
    out = []
    for k in range(0, 260, 2):
        p = pts[k]
        a = rng.uniform(0, 2 * math.pi)
        r = COLON_R * 0.55 * math.sqrt(rng.random())
        out.append((p + V((r * math.cos(a), -COLON_R * 0.92, r * math.sin(a))), k / 260 * 0.85, rng.randrange(8),
                    rng.uniform(-0.6, 0.6)))
    sp = bezier_sample(SMALL, 40)
    for k in range(0, 40, 4):
        p = sp[k]
        out.append((p + V((0, -SMALL_R * 0.95, 0)), 0.88 + 0.1 * k / 40, rng.randrange(8), rng.uniform(-0.6, 0.6)))
    return out


SPECKS = _specks()


def tangent_quat(n, heading):
    """Rotation whose -y (the bacterium's face) points along n, its x along a tangent at angle `heading`."""
    n = n.normalized()
    t1 = (V((0, 0, 1)).cross(n) if abs(n.z) < 0.95 else V((1, 0, 0)).cross(n)).normalized()
    t2 = n.cross(t1)
    x = t1 * math.cos(heading) + t2 * math.sin(heading)
    y = -n
    z = x.cross(y)
    return Matrix((x, y, z)).transposed().to_quaternion()


def build():
    rng = random.Random(32)
    sc, M = kit.start("B")
    M["cheek"] = mat("cheek", (0.95, 0.52, 0.52))
    bmats = [mat(f"bact{k}", c) for k, c in enumerate(COLS)]
    BM = [bact_mesh(m, M, rod) for rod in (True, False) for m in bmats]       # 8 variants
    cell_m = mat("cellM", (0.94, 0.72, 0.62))
    nuc_m = mat("nucM", (0.40, 0.24, 0.46))
    CM = cell_mesh(cell_m, nuc_m)
    box("backdrop", (14, 10.5, 9), (110, 0.4, 30), mat("backdrop", (0.25, 0.37, 0.38)), 0.0)
    O = dict(M=M)

    # ======== set 1: VOCÊ and the two tubes ========
    box("base", (0, 0.0, -0.36), (5.6, 3.9, 0.5), M["baseA"], 0.08)
    box("rim", (0, 0.0, -0.07), (5.42, 3.72, 0.12), M["baseB"], 0.04)
    box("top", (0, 0.0, 0.0), (5.3, 3.6, 0.06), M["floor"][0], 0.02)
    band = {-1: mat("bandC", (0.80, 0.48, 0.44)), 1: mat("bandB", (0.85, 0.62, 0.20))}
    for side in (-1, 1):
        x0 = side * TUBE_X
        box("tBottom", (x0, TUBE_Y, T_Z0 + 0.04), (TW, TD, 0.08), M["trim"], 0.03)
        box("tBack", (x0, TUBE_Y + TD / 2 - TWALL / 2, T_Z0 + TH / 2), (TW, TWALL, TH), M["trim"], 0.03)
        for sx in (-1, 1):
            box("tSide", (x0 + sx * (TW / 2 - TWALL / 2), TUBE_Y, T_Z0 + TH / 2), (TWALL, TD, TH), M["trim"], 0.03)
        box("tBand", (x0, TUBE_Y - TD / 2 + 0.03, T_Z0 + 0.12), (TW + 0.04, 0.08, 0.16), band[side], 0.03)
        for k in range(1, 8):                                  # ruler ticks every 5 trillion on the back wall
            z = T_Z0 + 0.08 + ROW_DZ * (5 * k / PER_ROW)
            box("tick", (x0 - TW / 2 + 0.14, TUBE_Y + TD / 2 - TWALL - 0.005, z), (0.14 if k % 2 == 0 else 0.08, 0.02, 0.025),
                M["dark"], 0.008)
    trng = random.Random(5)
    tb, tc = [], []
    for k in range(B_ROWS):
        for j in range(4):
            o = inst(BM[trng.randrange(4)] if trng.random() < 0.75 else BM[4 + trng.randrange(4)])
            off = 0.05 if k % 2 else -0.03
            tb.append((o, k, j, V((TUBE_X - 0.375 + 0.25 * j + off * (1 if j < 3 else 0), TUBE_Y - 0.08,
                                   T_Z0 + 0.08 + 0.075 + ROW_DZ * k)),
                       (trng.uniform(-0.12, 0.12), trng.uniform(-0.25, 0.25))))
    for k in range(C_ROWS):
        for j in range(4):
            o = inst(CM, "cell")
            off = 0.04 if k % 2 else -0.03
            tc.append((o, k, j, V((-TUBE_X - 0.375 + 0.25 * j + off * (1 if j < 3 else 0), TUBE_Y - 0.08,
                                   T_Z0 + 0.08 + 0.075 + ROW_DZ * k)),
                       (trng.uniform(-0.1, 0.1), trng.uniform(-0.6, 0.6))))
    O["tb"], O["tc"] = tb, tc

    you = kit.person(M, rng, you=True)
    you["size"] = YOU_S
    p = you["parts"]
    brass = mat("brass", (0.80, 0.60, 0.22))
    for side, a in (("armR", 0), ("armL", 0)):
        h = box("hand", (0, 0, -0.19), (0.11, 0.12, 0.09), M["skin"][1], 0.03)
        h.parent = p[side]
        p["hand" + side[-1]] = h
    mg = [kit.cyl("mgHandle", (0, 0, -0.30), 0.03, 0.18, M["shelf"], 16),
          kit.cyl("mgCollar", (0, 0, -0.40), 0.042, 0.04, brass, 16),
          torus("mgRing", (0, 0, -0.545), 0.13, 0.026, brass)]
    mg[2].rotation_euler = (math.pi / 2, 0, 0)
    for o in mg:
        o.parent = p["armR"]
    O["mag"] = mg
    apple = [kit.ball("apple", (0, 0, 0), 0.11, mat("apple", (0.78, 0.16, 0.12)), 28),
             kit.cyl("stem", (0, 0, 0.11), 0.012, 0.06, M["shelf"], 8),
             blob("leafA", (0.035, 0, 0.13), (0.04, 0.015, 0.02), M["leaf"], 10)]
    bite = blob("bite", (0.0, -0.10, 0.03), (0.055, 0.03, 0.05), mat("appleIn", (0.96, 0.90, 0.72)), 14)
    O["bite"] = bite
    O["apple"] = kit.group("appleRoot", apple + [bite])
    O["apple"].parent = p["armL"]
    O["apple"].location = (0, -0.07, -0.27)
    O["apple"].scale = (0, 0, 0)
    O["you"] = you
    # bacteria riding on VOCÊ (in the person's local space)
    rider = []
    for loc, var, rz in (((0.07, 0.0, 1.17), 1, 0.2), ((-0.25, 0.0, 0.70), 6, -0.2), ((0.11, -0.02, 0.715), 3, 0.35)):
        o = inst(BM[var])
        o.parent = you["root"]
        rider.append((o, V(loc), rz))
    O["rider"] = rider
    # bacteria hopping on the floor
    frng = random.Random(9)
    floor = []
    while len(floor) < 30:
        x, y = frng.uniform(-2.45, 2.45), frng.uniform(-1.6, 0.05)
        if math.dist((x, y), YOU_P) < 0.55 or any(math.dist((x, y), (q[1], q[2])) < 0.3 for q in floor):
            continue
        floor.append((inst(BM[frng.randrange(8)]), x, y, frng.uniform(0, 6.28), frng.uniform(-0.5, 0.5),
                      frng.uniform(0.15, 0.2)))
    O["floor"] = floor

    # ======== set 2: the tray (10 cells, 100 then 13 bacteria) ========
    box("base", (SX, 0.0, -0.36), (4.8, 2.6, 0.5), M["baseA"], 0.08)
    box("rim", (SX, 0.0, -0.07), (4.62, 2.42, 0.12), M["baseB"], 0.04)
    box("top", (SX, 0.0, 0.0), (4.5, 2.3, 0.06), M["floor"][1], 0.02)
    box("tray", (SX, -0.1, 0.06), (3.5, 1.5, 0.07), M["white"], 0.03)
    srng = random.Random(14)
    cells2 = []
    for k in range(10):
        o = inst(CM, "cell")
        cells2.append((o, V((TRAY_X0 + k * TRAY_P, SX_CELL_Y, 0.1 + 0.105)), srng.uniform(-0.5, 0.5)))
    stacks = []
    for c in range(10):
        for lv in range(10):
            o = inst(BM[srng.randrange(8)])
            stacks.append((o, c, lv, srng.uniform(-0.2, 0.2), srng.uniform(-0.03, 0.03)))
    O["cells2"], O["stacks"] = cells2, stacks

    # ======== set 3: the giant VOCÊ with a cutaway belly ========
    box("base", (GX, 0.2, -0.36), (4.4, 2.8, 0.5), M["baseA"], 0.08)
    box("rim", (GX, 0.2, -0.07), (4.22, 2.62, 0.12), M["baseB"], 0.04)
    box("top", (GX, 0.2, 0.0), (4.1, 2.5, 0.06), M["floor"][0], 0.02)
    g = kit.person(M, rng, you=True, marker=False)
    g["size"] = GIANT
    gp = g["parts"]
    inside = mat("inside", (0.50, 0.22, 0.24))
    win = [box("winFrame", (0, -0.113, 0.465), (0.32, 0.012, 0.34), M["white"], 0.012),
           box("winIn", (0, -0.12, 0.465), (0.29, 0.012, 0.31), inside, 0.01)]
    colon = tube_curve("colon", COLON, COLON_R, mat("colonM", (0.86, 0.58, 0.46)))
    small = tube_curve("smallInt", SMALL, SMALL_R, mat("smallM", (0.93, 0.74, 0.62)))
    for o in win + [colon, small]:
        o.parent = g["root"]
    specks = []
    for pnt, delay, var, rz in SPECKS:
        o = inst(BM[var])
        o.parent = g["root"]
        specks.append((o, pnt, delay, rz))
    O["giant"], O["specks"] = g, specks

    # ======== set 4: the kitchen scale ========
    box("base", (SCX, 0.1, -0.36), (3.6, 2.6, 0.5), M["baseA"], 0.08)
    box("rim", (SCX, 0.1, -0.07), (3.42, 2.42, 0.12), M["baseB"], 0.04)
    box("top", (SCX, 0.1, 0.0), (3.3, 2.3, 0.06), M["floor"][1], 0.02)
    box("scaleBody", (SCX, 0.0, 0.42), (1.7, 1.3, 0.78), M["wall"], 0.14)
    kit.cyl("scalePost", (SCX, 0.0, 0.86), 0.14, 0.16, M["dark"], 24)
    kit.cyl("plate", (SCX, 0.0, PLATE_Z - 0.03), 0.8, 0.07, M["white"], 48)
    kit.cyl("dialRim", (DIAL[0], DIAL[1] + 0.03, DIAL[2]), 0.31, 0.05, M["trim"], 40, (math.pi / 2, 0, 0))
    kit.cyl("dialFace", (DIAL[0], DIAL[1] - 0.0, DIAL[2]), 0.27, 0.03, M["white"], 40, (math.pi / 2, 0, 0))
    for k in range(11):
        a = DIAL_SPAN * k / 10 - DIAL_SPAN / 2
        rr = 0.215
        tk = box("dTick", (DIAL[0] + rr * math.sin(a), DIAL[1] - 0.02, DIAL[2] + rr * math.cos(a)),
                 (0.018, 0.012, 0.06 if k % 2 == 0 else 0.035), M["dark"], 0.004)
        tk.rotation_euler = (0, a, 0)
    piv = bpy.data.objects.new("needlePivot", None)
    bpy.context.collection.objects.link(piv)
    piv.location = (DIAL[0], DIAL[1] - 0.035, DIAL[2])
    nd = box("needle", (0, 0, 0.09), (0.022, 0.012, 0.2), M["red"], 0.006)
    nd.parent = piv
    hub = kit.cyl("needleHub", (DIAL[0], DIAL[1] - 0.04, DIAL[2]), 0.035, 0.02, M["dark"], 16, (math.pi / 2, 0, 0))
    O["needle"] = piv
    O["pile"] = blob("pile", (SCX, 0.0, PLATE_Z), (PILE_R, PILE_R, PILE_H), mat("pileM", (0.62, 0.56, 0.42)), 40)
    prng = random.Random(21)
    O["pile_b"] = [(inst(BM[prng.randrange(8)]), d, prng.uniform(-0.6, 0.6)) for d in fib_dome(150, 0.08, 0.4)]

    # ---- light (follows the camera, see pose) ----
    key = M["_key"]
    key.data.energy, key.data.size = 2300, 7.5
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 600, (1.0, 0.9, 0.8), 6.0
    fill = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(fill)
    O["fill"] = fill
    return sc, O


def hop_in(t, t0, d=0.28, h=0.35):
    """(scale, dz) for a token that drops in at t0."""
    if t < t0:
        return 0.0, 0.0
    u = min((t - t0) / d, 1.0)
    return kit.pop(t, t0, d * 0.8), h * (1 - u) ** 2


def puff_s(t, t0, d=0.22):
    """Scale for a token that swells a little and vanishes at t0."""
    if t < t0:
        return 1.0
    u = (t - t0) / d
    if u >= 1:
        return 0.0
    return (1 + 0.25 * math.sin(u * math.pi * 0.6)) * (1 - u ** 2)


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    back = t >= T_BACK
    vr = v_race(t)

    # ---- the tubes ----
    for o, k, j, p, (rz, ry) in O["tb"]:
        t0 = t_of(PER_ROW * k + 1.0) + 0.05 * j
        s, dz = hop_in(t, t0)
        if s <= 0:
            o.scale = (0, 0, 0)
            continue
        wob = 0.05 * math.sin(t * 3.1 + k * 1.3 + j)
        o.location = (p.x, p.y, p.z + dz)
        o.rotation_euler = (0, ry + wob, rz)
        o.scale = (B_S * s,) * 3
    for o, k, j, p, (rz, ry) in O["tc"]:
        t0 = t_of(PER_ROW * k + 1.0) + 0.05 * j
        s, dz = hop_in(t, t0)
        if s <= 0:
            o.scale = (0, 0, 0)
            continue
        o.location = (p.x, p.y, p.z + dz)
        o.rotation_euler = (0, ry * 0.3, rz)
        o.scale = (C_R[0] * s, C_R[1] * s, C_R[2] * s)

    # ---- VOCÊ ----
    you = O["you"]
    p = you["parts"]
    look = 0.0
    if not back:
        lt = kit.ramp(t, T_R0 + 0.5, T_R0 + 1.2) * (1 - kit.ramp(t, T_CELLS_DONE, T_CELLS_DONE + 0.6))
        rt = kit.ramp(t, T_CELLS_DONE + 0.2, T_CELLS_DONE + 0.9)
        look = -0.55 * lt + 0.55 * rt * (1 - kit.ramp(t, T_R1 + 1.2, T_R1 + 2.0))
    wow = kit.ramp(t, T_R1, T_R1 + 0.25) * (1 - kit.ramp(t, T_R1 + 1.3, T_R1 + 1.7))
    cheer = kit.ramp(t, T_BITE[1] + 0.3, T_BITE[1] + 0.6) if back else 0.0
    hop = 0.07 * (wow + cheer) * abs(math.sin((t - T_R1) * 7.0))
    ang = -math.pi / 2 + look + 0.05 * math.sin(t * 1.3)
    kit.pose_person(you, (YOU_P[0], YOU_P[1], 0.03 + hop), (math.cos(ang), math.sin(ang)), False, t, 1.0)
    if wow > 0.5 or cheer > 0.5:
        for e in ("eyeL", "eyeR"):
            p[e].scale.z = 1.3
    p["arrow"].location.z = 1.55 + 0.04 * math.sin(t * 5.0)
    ar = 0.0 if back else 0.8 * kit.ramp(t, T_Q + 0.6, T_Q1)          # no arrow in the close-ups (title band)
    p["arrow"].scale = (ar, ar, ar)
    mag_on = not back
    for o in O["mag"]:
        o.scale = (1, 1, 1) if mag_on else (0, 0, 0)
    if not back:
        # right arm (+x) holds the magnifier out in front, peering at the floor; a small search sway
        a = math.radians(-52 + 6 * math.sin(t * 1.7)) - 0.6 * wow
        arm_to(p["armR"], 1, a)
        arm_to(p["armL"], -1, math.radians(-8) - 2.2 * wow)
        p["armR"].rotation_euler.y = 0.15 * math.sin(t * 1.1)
        O["apple"].scale = (0, 0, 0)
    else:
        # left arm (-x) brings an apple to the mouth twice; the right arm hangs
        bite = 0.0
        for b0 in T_BITE:
            bite = max(bite, kit.ramp(t, b0 - 0.35, b0) * (1 - kit.ramp(t, b0 + 0.15, b0 + 0.5)))
        a = math.radians(-40) - math.radians(70) * bite - 2.0 * cheer
        arm_to(p["armL"], -1, a)
        arm_to(p["armR"], 1, math.radians(-6) - 2.2 * cheer)
        O["apple"].rotation_euler = (-a, 0, 0.6)
        O["apple"].scale = (1.0,) * 3
        O["bite"].scale = (0.055, 0.03, 0.05) if t > T_BITE[0] else (0, 0, 0)
    for o, loc, rz in O["rider"]:
        o.location = loc + V((0, 0, 0.015 * abs(math.sin(t * 5 + rz * 9))))
        o.rotation_euler = (0, 0, rz + 0.1 * math.sin(t * 2 + rz * 5))
        o.scale = (0.085,) * 3
    for o, x, y, ph, rz, s in O["floor"]:
        sp = 6.5 + 2.0 * (wow + cheer)
        w = abs(math.sin(t * sp * 0.5 + ph))
        xx = x + 0.07 * math.sin(t * 0.7 + ph)
        o.location = (xx, y, 0.03 + s * 0.52 + (0.06 + 0.08 * (wow + cheer)) * w)
        o.rotation_euler = (0, 0.12 * math.sin(t * 2.0 + ph), rz + 0.15 * math.sin(t * 1.3 + ph))
        sq = 1 - 0.12 * (1 - w) ** 4
        o.scale = (s / sq ** 0.5, s / sq ** 0.5, s * sq)

    # ---- the tray ----
    for o, pnt, rz in O["cells2"]:
        o.location = pnt
        o.rotation_euler = (0, 0, rz * 0.3)
        o.scale = (0.125, 0.115, 0.095)
    for o, c, lv, rz, dx in O["stacks"]:
        t_in = T_STACK0 + (T_STACK1 - T_STACK0) * (lv * 10 + c) / 100.0
        s, dz = hop_in(t, t_in, 0.25, 0.3)
        base = V((TRAY_X0 + c * TRAY_P + dx, SX_BAC_Y, 0.1 + 0.095 + ST_DZ * lv))
        if not (lv == 0 or (lv == 1 and c in KEEP2)):
            t_out = T_FALSE + (T_MELT1 - 0.25 - T_FALSE) * (9 - lv) / 8 + 0.015 * c
            s *= puff_s(t, t_out)
        loc = base + V((0, 0, dz))
        if s <= 0:
            o.scale = (0, 0, 0)
            continue
        o.location = loc
        o.rotation_euler = (0, 0.06 * math.sin(t * 2.5 + c + lv), rz)
        o.scale = (ST_S * s,) * 3
    per_cell = 10.0 - 8.7 * kit.ramp(t, T_FALSE + 0.05, T_MELT1)

    # ---- the giant and the specks ----
    g = O["giant"]
    kit.pose_person(g, (GX, 0.35, 0.03), (0.0, -1.0), False, t, 1.0)
    g["root"].rotation_euler.z += 0.03 * math.sin(t * 0.9)
    for e in ("eyeL", "eyeR"):
        g["parts"][e].scale.z = 0.25 if (t % 3.7) < 0.12 else 1.0
    n_sp = 0
    for o, pnt, delay, rz in O["specks"]:
        t0 = T_SPECK0 + (T_SPECK1 - T_SPECK0) * delay
        s = kit.pop(t, t0, 0.25)
        if s <= 0:
            o.scale = (0, 0, 0)
            continue
        n_sp += 1
        o.location = pnt + V((0, 0, 0.002 * math.sin(t * 6 + rz * 10)))
        o.rotation_euler = (0, 0, rz + 0.15 * math.sin(t * 2.2 + rz * 7))
        o.scale = (0.019 * s,) * 3

    # ---- the scale ----
    gk = kit.ease((t - T_PILE0) / (T_PILE1 - T_PILE0)) if t > T_PILE0 else 0.0
    grams = GRAMS * gk
    gm = 0.1 + 0.9 * gk if gk > 0 else 0.0
    O["pile"].scale = (PILE_R * gm, PILE_R * gm, PILE_H * gm) if gm > 0 else (0, 0, 0)
    c = V((SCX, 0.0, PLATE_Z))
    nb = len(O["pile_b"])
    for j, (o, d, hd) in enumerate(O["pile_b"]):
        appear = 1 - (j + 0.5) / nb                              # the fib dome starts at the top: fill bottom-up
        sh = kit.ramp(gk, appear * 0.85, appear * 0.85 + 0.1) if gm > 0 else 0.0
        if sh <= 0:
            o.scale = (0, 0, 0)
            continue
        nrm = V((d.x / PILE_R, d.y / PILE_R, d.z / PILE_H))
        pos = c + V((d.x * PILE_R * gm, d.y * PILE_R * gm, d.z * PILE_H * gm)) + nrm.normalized() * 0.035
        q = tangent_quat(nrm, hd + 0.2 * math.sin(t * 2 + j))
        o.matrix_basis = Matrix.LocRotScale(pos, q, V((0.085 * sh,) * 3))
    wig = 0.02 * math.sin(t * 9) * kit.ramp(t, T_PILE0, T_PILE0 + 0.3) * (1 - kit.ramp(t, T_PILE1, T_PILE1 + 0.5))
    O["needle"].rotation_euler = (0, -DIAL_SPAN / 2 + DIAL_SPAN * grams / DIAL_MAX + wig, 0)

    # ---- camera ----
    P_HOOK = (V((0.25, -0.55, 0.78)), 3.3, 20.0)
    P_WIDE = (V((0.0, 0.1, 1.72)), 7.9, 11.0)
    P_TRAY = (V((SX, -0.1, 0.6)), 5.6, 34.0)
    P_BELLY = (V((GX, 0.2, 2.05)), 5.0, 6.0)
    P_SCALE = (V((SCX, 0.0, 0.95)), 4.0, 16.0)
    P_END = (V((0.1, -0.5, 0.85)), 3.4, 16.0)
    if not back:
        tg, fh, el = P_HOOK
        fh *= 1 - 0.05 * kit.ramp(t, 0, T_Q)
        for (pt, f, e), (a, b) in ((P_WIDE, (T_Q, T_Q1)), (P_TRAY, (T_PAN1, T_PAN1B)),
                                   (P_BELLY, (T_PAN2, T_PAN2B)), (P_SCALE, (T_PAN3, T_PAN3B))):
            k = kit.ramp(t, a, b)
            tg, fh, el = tg.lerp(pt, k), kit.lerp(fh, f, k), kit.lerp(el, e, k)
    else:
        tg, fh, el = P_END
        fh *= 1 + 0.04 * kit.ramp(t, T_BACK, T_CARD)
        k = kit.ramp(t, T_CARD - 0.6, T_CARD + 1.2)                  # room for the recap card
        tg = tg.lerp(V((0.1, -0.5, 0.2)), k)
        fh = kit.lerp(fh, 4.6, k)
    dist = 40.0
    kit.aim(M, tg, az=-90, el=el, dist=dist, lens=36.0 * dist / fh, focus=tg)
    M["_cam"].data.dof.aperture_fstop = 2.4 if fh > 5 else 1.6
    key = M["_key"]
    key.location = tg + V((-8.5, -11.0, 13.0))
    key.rotation_euler = (tg + V((0, 0.3, 0)) - key.location).to_track_quat("-Z", "Y").to_euler()
    fl = O["fill"]
    fl.location = tg + V((7.0, -12.0, 5.0))
    fl.rotation_euler = (tg - fl.location).to_track_quat("-Z", "Y").to_euler()

    # ---- labels ----
    def gw(v):                                                   # the giant's local -> world (before the depsgraph update)
        return V((GX, 0.35, 0.03)) + v * GIANT
    return {"pts": {"you": (YOU_P[0], YOU_P[1], 1.85 * YOU_S + hop),
                    "tubeC": (-TUBE_X, TUBE_Y - TD / 2, T_Z0 + TH + 0.25),
                    "tubeB": (TUBE_X, TUBE_Y - TD / 2, T_Z0 + TH + 0.25),
                    "cells": (TRAY_X0 + 4.5 * TRAY_P, SX_CELL_Y - 0.25, 0.02),
                    "bacs": (TRAY_X0 + 4.5 * TRAY_P, SX_BAC_Y, 0.2 + ST_DZ * kit.lerp(10, 2, kit.ramp(t, T_FALSE, T_MELT1)) + 0.25),
                    "colon": tuple(gw(V((0.112, -0.15, 0.45)))),
                    "belly": tuple(gw(V((0.0, -0.15, 0.30)))),
                    "giant": tuple(gw(V((0.0, -0.2, 1.15)))),
                    "pile": (SCX, 0.0, PLATE_Z + PILE_H * max(gm, 0.4) + 0.3),
                    "dial": (DIAL[0], DIAL[1], DIAL[2] - 0.45)},
            "race": round(vr, 4), "per_cell": round(per_cell, 3), "specks": n_sp, "grams": round(grams, 2),
            "back": int(back)}


if __name__ == "__main__":
    kit.run(build, pose, N)

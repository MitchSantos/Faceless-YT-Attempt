"""CuboLab: "Quantas moléculas tem num copo d'água?" (VOCÊ on a clay beach, a cut-open cup in hand, the sea behind).

Facts shown: a 250 ml glass of water holds about 8 x 10^24 molecules (8 followed by 24 zeros). All the oceans hold
about 1.3 billion km3 of water, about 5 x 10^21 glasses. So one glass holds more molecules than there are glasses of
water in all the oceans: about 1,600 times more (8 / 5 x 1,000).
No glass or transparency: the cup is a matte clay half-cup cut open at the front plane, its water a matte blue
half-cylinder flush with the cut; the molecules (red oxygen, white hydrogens) sit on that cut face and only grow in
when the camera is close enough to read them.
Beats: hook (VOCÊ with the cup, the sea behind, a row of full cups growing on the sand), a long zoom into the cup's
water (molecules), the count pulls back over the whole cup, the camera flies out over the sea and the sea fills
with cups (the count of glasses), both in one shot, and the answer (1,600x), VOCÊ raises the cup.
Everything is a pure function of the frame index.
    python tools/explainer/copo.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N] [--labels-only]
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

# ---- timing (keep in step with copo_overlay.py) ----
T_Z0, T_Z1 = 6.0, 9.4                 # zoom into the cup's water
T_C0, T_C1 = 13.5, 19.0               # the molecule count (the camera pulls back over the cup)
T_P0, T_P1 = 21.0, 23.8               # out of the cup, over the sea
T_O0, T_O1 = 24.5, 30.0               # the sea fills with cups (the count of glasses)
T_W0, T_W1 = 31.6, 33.6               # back to both: VOCÊ's cup and the sea
T_ANS = 37.8                          # the answer: about 1,600 times
T_E0, T_E1 = 37.6, 39.6               # push in on VOCÊ raising the cup
T_CARD = 40.0

# ---- layout ----
TOP = 0.03
SAND = TOP + 0.22                     # top of the beach
WL = TOP + 0.15                       # sea level
SX0, SX1, SY0, SY1 = -2.7, 2.7, -0.70, 4.3    # the sea
BY0 = -2.05                           # front of the beach
YOU = (-0.95, -1.42)
YK = 1.45                             # VOCÊ's size
# the cup (bottom centre at its group's origin; cut open at local y = 0, facing the camera)
CR, CH, CWALL, CFLOOR = 0.17, 0.38, 0.03, 0.045
CRI = CR - CWALL
CWL = CFLOOR + 0.80 * (CH - CFLOOR)   # water level in the cup
CUP0 = V((YOU[0] + YK * 0.30 + CR - 0.03, YOU[1] - 0.16, SAND + YK * 0.30))
# molecules on the cut face of the cup's water (local x, z)
MR_O, MR_H, MD_OH = 0.0084, 0.0054, 0.0095
MSP = 0.0215
FACE_X0, FACE_X1 = -CRI + 0.013, CRI - 0.013
FACE_Z0, FACE_Z1 = CFLOOR + 0.013, CWL - 0.012
MOL_Y = -0.0105
ZC = V((0.0, 0.0, (FACE_Z0 + FACE_Z1) / 2 + 0.015))     # the zoom point on the face (local)
# shore cups (hook) and sea cups (the count)
SHORE = [(0.08 + 0.205 * j, -1.12) for j in range(11)]
SHORE_S = 1.35
SHORE_T = [-0.75 + 0.30 * j for j in range(11)]
SEA_S = 1.25
ISLE = (1.75, 3.25)


def _sea_cups():
    rng = random.Random(45)
    out = []
    ys = [-0.38 + 0.40 * r for r in range(12)]
    for r, y in enumerate(ys):
        for c in range(13):
            x = -2.40 + 0.40 * c + (0.20 if r % 2 else 0.0)
            if x > 2.45:
                continue
            if math.hypot(x - ISLE[0], (y - ISLE[1]) * 1.2) < 0.85:
                continue
            out.append((x + rng.uniform(-0.04, 0.04), y + rng.uniform(-0.04, 0.04), rng.uniform(0, 6.28)))
    n = len(out)
    times = [T_O0 + 0.25 + 4.9 * (k / (n - 1)) ** 1.15 + rng.uniform(-0.05, 0.05) for k in range(n)]
    return out, times


SEA_CUPS, SEA_T = _sea_cups()


def _liquid():
    """A deterministic jumble of molecules filling the cut face: a jittered grid, shaken and relaxed."""
    rng = random.Random(8)
    pts = []
    nx = int((FACE_X1 - FACE_X0) / MSP)
    nz = int((FACE_Z1 - FACE_Z0) / (MSP * 0.87))
    for j in range(nz + 1):
        for i in range(nx + 1):
            x = FACE_X0 + (i + 0.5 * (j % 2)) * MSP
            z = FACE_Z0 + j * MSP * 0.87
            if x <= FACE_X1 + 1e-6:
                pts.append([x + rng.uniform(-0.006, 0.006), z + rng.uniform(-0.006, 0.006)])
    lim = MSP * 0.92
    for _ in range(40):
        for a in range(len(pts)):
            for b in range(a + 1, len(pts)):
                dx, dz = pts[b][0] - pts[a][0], pts[b][1] - pts[a][1]
                d = math.hypot(dx, dz)
                if 1e-9 < d < lim:
                    push = (lim - d) / 2
                    pts[a][0] -= dx / d * push
                    pts[a][1] -= dz / d * push
                    pts[b][0] += dx / d * push
                    pts[b][1] += dz / d * push
        for p in pts:
            p[0] = min(max(p[0], FACE_X0), FACE_X1)
            p[1] = min(max(p[1], FACE_Z0), FACE_Z1)
    ph = [(rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(-1.4, 1.4))
          for _ in pts]
    return [tuple(p) for p in pts], ph


MOL, MOL_PH = _liquid()
NMOL = len(MOL)
HERO = min(range(NMOL), key=lambda j: (MOL[j][0] + 0.012) ** 2 + (MOL[j][1] - ZC.z - 0.020) ** 2)


# ---------------- helpers ----------------

def span_box(name, x0, x1, y0, y1, z0, z1, m, bevel=None):
    return box(name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m, bevel)


def blob(name, loc, radii, m, seg=20):
    o = kit.ball(name, loc, 1.0, m, seg)
    o.scale = radii
    return o


def cone(name, loc, r1, r2, h, m, verts=16, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def _finish(o, mats, bevel):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    for m in mats:
        o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    bv = o.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = bevel, 3, "ANGLE", math.radians(40)
    o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    return o


def half_tube(name, r_out, r_in, z0, z1, m, m_cut, seg=28):
    """The back half (y >= 0) of a tube, cut open at y = 0; the two cut faces get m_cut."""
    verts, faces, cut = [], [], []
    for k in range(seg + 1):
        a = math.pi * k / seg
        c, s = math.cos(a), math.sin(a)
        verts += [(r_out * c, r_out * s, z0), (r_out * c, r_out * s, z1), (r_in * c, r_in * s, z1),
                  (r_in * c, r_in * s, z0)]
    for k in range(seg):
        a, b = 4 * k, 4 * (k + 1)
        faces += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3),
                  (a + 3, b + 3, b, a)]
    cut.append(len(faces))
    faces.append((0, 1, 2, 3)[::-1])
    e = 4 * seg
    cut.append(len(faces))
    faces.append((e, e + 1, e + 2, e + 3))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    for i in cut:
        o.data.polygons[i].material_index = 1
    return _finish(o, [m, m_cut], 0.008)


def half_disc(name, r, z0, z1, m, m_cut=None, seg=28, y=0.0):
    """A solid half-cylinder (y >= y0), its flat face at y = y0 facing -y."""
    verts = [(0, y, z0), (0, y, z1)]
    for k in range(seg + 1):
        a = math.pi * k / seg
        verts += [(r * math.cos(a), y + r * math.sin(a), z0), (r * math.cos(a), y + r * math.sin(a), z1)]
    faces, cut = [], []
    for k in range(seg):
        a, b = 2 + 2 * k, 2 + 2 * (k + 1)
        faces += [(a, b, b + 1, a + 1), (0, b, a), (1, a + 1, b + 1)]
    cut.append(len(faces))
    faces.append((0, 1, 3, 2))
    cut.append(len(faces))
    e = 2 + 2 * seg
    faces.append((0, e, e + 1, 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if m_cut is not None:
        for i in cut:
            o.data.polygons[i].material_index = 1
    return _finish(o, [m] + ([m_cut] if m_cut is not None else []), 0.006)


def small_cup(cupm, water, rim):
    body = kit.cyl("scBody", (0, 0, 0.08), 0.085, 0.16, cupm, 20)
    lip = kit.cyl("scRim", (0, 0, 0.158), 0.083, 0.016, rim, 20)
    top = kit.cyl("scWater", (0, 0, 0.163), 0.064, 0.012, water, 20)
    return kit.group("smallCup", [body, lip, top])


def build():
    rng = random.Random(45)
    sc, M = kit.start("B")
    box("backdrop", (0, 7.5, 9), (90, 0.4, 30), mat("backdrop", (0.40, 0.31, 0.27)), 0.0)
    water = mat("water", (0.13, 0.38, 0.58))
    sea = mat("sea", (0.11, 0.34, 0.54))
    foam = mat("foam", (0.50, 0.70, 0.80))
    sandm = mat("sand", (0.86, 0.72, 0.50))
    wet = mat("wetSand", (0.70, 0.56, 0.38))
    cupm = mat("cup", (0.72, 0.44, 0.30))
    cutm = mat("cupCut", (0.88, 0.70, 0.52))
    O = dict(M=M)

    # ---- the base, the beach and the sea ----
    W, D = SX1 - SX0 + 0.3, SY1 - BY0 + 0.25
    yc = (BY0 + SY1 + 0.25) / 2
    box("base", (0, yc, TOP - 0.39), (W + 0.3, D + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (0, yc, TOP - 0.10), (W + 0.12, D + 0.12, 0.12), M["baseB"], 0.04)
    span_box("beach", SX0 - 0.15, SX1 + 0.15, BY0, -0.55, TOP - 0.06, SAND, sandm, 0.05)
    span_box("wet", SX0 - 0.15, SX1 + 0.15, -0.80, -0.42, TOP - 0.06, SAND - 0.07, wet, 0.04)
    span_box("sea", SX0, SX1, SY0, SY1, TOP - 0.06, WL, sea, 0.03)
    tank = M["baseB"]
    span_box("tankL", SX0 - 0.17, SX0, -0.55, SY1 + 0.17, TOP - 0.06, WL + 0.12, tank, 0.05)
    span_box("tankR", SX1, SX1 + 0.17, -0.55, SY1 + 0.17, TOP - 0.06, WL + 0.12, tank, 0.05)
    span_box("tankB", SX0 - 0.17, SX1 + 0.17, SY1, SY1 + 0.17, TOP - 0.06, WL + 0.12, tank, 0.05)
    waves = []
    for k in range(26):
        x, y = rng.uniform(SX0 + 0.3, SX1 - 0.3), rng.uniform(SY0 + 0.35, SY1 - 0.3)
        if math.hypot(x - ISLE[0], y - ISLE[1]) < 0.8:
            continue
        o = blob("wave", (x, y, WL), (rng.uniform(0.22, 0.38), 0.05, 0.035), foam, 16)
        o["p"] = (x, y, rng.uniform(0, 6.28))
        waves.append(o)
    for k in range(9):                                                 # foam along the shore
        o = blob("shoreFoam", (SX0 + 0.4 + 0.62 * k, -0.62, WL), (0.34, 0.07, 0.03), foam, 16)
        o["p"] = (SX0 + 0.4 + 0.62 * k, -0.62, 1.3 * k)
        waves.append(o)
    O["waves"] = waves
    # a little island with a palm
    blob("isle", (ISLE[0], ISLE[1], WL - 0.02), (0.55, 0.42, 0.20), sandm, 24)
    trunk = M["shelf"]
    for k in range(5):
        kit.ball("palmTrunk", (ISLE[0] - 0.03 * k, ISLE[1], WL + 0.12 + 0.13 * k), 0.06 - 0.004 * k, trunk, 12)
    leaf = M["leaf"]
    for k in range(6):
        a = 2 * math.pi * k / 6
        o = blob("palmLeaf", (ISLE[0] - 0.15 + 0.22 * math.cos(a), ISLE[1] + 0.22 * math.sin(a), WL + 0.72),
                 (0.24, 0.07, 0.03), leaf, 14)
        o.rotation_euler = (0, 0.35, a)
    # ---- VOCÊ and the cup ----
    O["you"] = kit.person(M, rng, you=True)
    O["you"]["size"] = YK
    parts = [half_tube("cupWall", CR, CRI, CFLOOR - 0.005, CH, cupm, cutm),
             half_disc("cupFloor", CR, 0.0, CFLOOR, cupm, cutm),
             half_disc("cupWater", CRI + 0.002, CFLOOR - 0.003, CWL, water, y=-0.0015)]
    om = mat("oxy", (0.76, 0.24, 0.18))
    hm = mat("hyd", (0.95, 0.93, 0.89))
    mols = []
    for j in range(NMOL):
        mp = [kit.ball("O", (0, 0, 0), MR_O, om, 16)]
        for s in (-1, 1):
            a = math.radians(52.25) * s
            mp.append(kit.ball("H", (MD_OH * math.cos(a), 0, -MD_OH * math.sin(a)), MR_H, hm, 12))
        g = kit.group("mol", mp)
        mols.append(g)
    O["mols"] = mols
    O["cup"] = kit.group("cup", parts + mols, CUP0)
    # ---- the cups: on the sand (hook) and on the sea (the count) ----
    O["shore"] = [small_cup(cupm, water, cutm) for _ in SHORE]
    O["seacups"] = [small_cup(cupm, water, cutm) for _ in SEA_CUPS]

    # ---- light (follows the camera, see pose) ----
    key = M["_key"]
    key.data.energy, key.data.size = 2300, 7.5
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 640, (1.0, 0.92, 0.84), 6.0
    fl = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(fl)
    O["fill"] = fl
    return sc, O


# ---------------- per-frame state (pure functions of t) ----------------

def cheer_k(t):
    return kit.ramp(t, T_ANS - 0.1, T_ANS + 0.5)


def cup_loc(t):
    c = cheer_k(t)
    return CUP0 + V((0.03 * c, 0.0, YK * 0.46 * c))


def mol_state(j, t):
    x, z = MOL[j]
    p1, p2, p3, spin = MOL_PH[j]
    return (x + 0.0022 * math.sin(t * 3.3 + p1), z + 0.0022 * math.sin(t * 2.9 + p2), p3 + spin * t)


def _blend(a, b, k):
    """Camera a -> b, each (target, frame height, elevation): the frame height moves in log space and the
    target follows it, so a zoom reads as one push on a fixed point."""
    (ta, fa, ea), (tb, fb, eb) = a, b
    if k <= 0:
        return a
    if k >= 1:
        return b
    fh = math.exp(kit.lerp(math.log(fa), math.log(fb), k))
    kk = k if abs(fa - fb) < 1e-6 else (fh - fa) / (fb - fa)
    return ta.lerp(tb, kk), fh, kit.lerp(ea, eb, k)


def camera(t):
    face = CUP0 + ZC
    wide = (V((-0.1, 0.0, 1.0)), 5.7, 24.0)
    zoom = (face + V((0.006, -0.01, 0.0)), 0.21, 8.0)
    cupv = (CUP0 + V((0.0, 0.0, CH * 0.56)), 0.66, 12.0)
    seav = (V((0.22, 1.30, 0.85)), 6.6, 34.0)
    both = (V((-0.15, 0.70, 0.95)), 6.4, 28.0)
    endv = (V((YOU[0] + 0.35, YOU[1], 0.85)), 4.6, 17.0)
    cam = wide
    cam = (cam[0], cam[1] * (1 - 0.05 * kit.ramp(t, 0.0, T_Z0)), cam[2])       # a slow creep in the hook
    for target, (a, b) in ((zoom, (T_Z0, T_Z1)), (cupv, (T_C0, T_C1)), (seav, (T_P0, T_P1)),
                           (both, (T_W0, T_W1)), (endv, (T_E0, T_E1))):
        cam = _blend(cam, target, kit.ramp(t, a, b))
    return cam


def mol_scale(fh):
    """Molecules grow in as the camera gets close, and go away again when it is far."""
    return kit.smooth((1.6 - fh) / 0.9)


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    # ---- the sea ----
    for o in O["waves"]:
        x, y, ph = o["p"]
        o.location = (x + 0.04 * math.sin(t * 0.9 + ph), y, WL + 0.012 * math.sin(t * 2.1 + ph))
    # ---- VOCÊ and the cup ----
    c = cheer_k(t)
    hop = 0.05 * abs(math.sin(t * 7.0)) * kit.ramp(t, T_ANS + 0.3, T_ANS + 0.6) * (1 - kit.ramp(t, T_CARD, T_CARD + 0.6))
    kit.pose_person(O["you"], (YOU[0], YOU[1], SAND + hop), (0.22, -1.0), False, t, 1.0)
    arm = O["you"]["parts"]["armR"]
    arm.location = (0.25 + 0.02 * c, -0.06, 0.55 + 0.30 * c)
    arm.rotation_euler = (0.0, -0.15 * (1 - c), 0.0)
    O["you"]["parts"]["armL"].location = (-0.235, 0, 0.47 + 0.26 * c * (0.5 + 0.5 * math.sin(t * 6.0)))
    O["you"]["parts"]["arrow"].scale = (1 - kit.ramp(t, T_ANS - 0.4, T_ANS),) * 3
    cl = cup_loc(t) + V((0, 0, hop))
    O["cup"].location = cl
    tg, fh, el = camera(t)
    ms = mol_scale(fh)
    s = ms if ms > 0.002 else 0.0
    for j, g in enumerate(O["mols"]):
        x, z, a = mol_state(j, t)
        g.location = (x, MOL_Y, z)
        g.rotation_euler = (0, -a, 0)
        g.scale = (s, s, s)
    for (x, y), t0, g in zip(SHORE, SHORE_T, O["shore"]):
        k = kit.pop(t, t0, 0.3) * SHORE_S
        g.location = (x, y, SAND)
        g.scale = (k, k, k)
    for (x, y, ph), t0, g in zip(SEA_CUPS, SEA_T, O["seacups"]):
        k = kit.pop(t, t0, 0.3) * SEA_S
        drop = 0.25 * (1 - kit.smooth((t - t0) / 0.3)) if t > t0 else 0.0
        g.location = (x, y, WL - 0.09 + drop + 0.012 * math.sin(t * 2.0 + ph))
        g.rotation_euler = (0.05 * math.sin(t * 1.6 + ph), 0.05 * math.cos(t * 1.3 + ph), 0)
        g.scale = (k, k, k)

    # ---- camera and lights ----
    dist = 40.0
    kit.aim(M, tg, az=-90, el=el, dist=dist, lens=36.0 * dist / fh, focus=tg)
    M["_cam"].data.dof.aperture_fstop = 2.4 * (6.3 / fh) ** 0.85
    key = M["_key"]
    key.location = tg + V((-8.5, -11.0, 13.0))
    key.rotation_euler = (tg + V((0, 0.3, 0)) - key.location).to_track_quat("-Z", "Y").to_euler()
    fl = O["fill"]
    fl.location = tg + V((7.0, -12.0, 5.0))
    fl.rotation_euler = (tg - fl.location).to_track_quat("-Z", "Y").to_euler()

    # ---- molecules on screen (for the counter) ----
    vis = 0
    if s > 0.5:
        bpy.context.view_layer.update()
        cam = sc.camera
        for j in range(NMOL):
            x, z, _ = mol_state(j, t)
            p = kit.world_to_camera_view(sc, cam, cl + V((x, MOL_Y, z)))
            if 0.02 < p.x < 0.98 and 0.21 < p.y < 0.79:          # between the title and counter bands
                vis += 1
    hx, hz, ha = mol_state(HERO, t)
    hero = cl + V((hx, MOL_Y, hz))
    hh = cl + V((hx + MD_OH * math.cos(ha + math.radians(52.25)), MOL_Y,
                 hz - MD_OH * math.sin(ha + math.radians(52.25))))
    shore_n = sum(1 for t0 in SHORE_T if t >= t0 + 0.1)
    sea_n = sum(1 for t0 in SEA_T if t >= t0 + 0.1)
    return {"pts": {"you": (YOU[0], YOU[1], SAND + hop + YK * 1.95), "cup": tuple(cl + V((0, 0, CH + 0.12))),
                    "cupface": tuple(cl + V((0, -0.02, CFLOOR + 0.12))),
                    "sea": (0.6, 2.2, WL + 0.3), "hero": tuple(hero), "heroH": tuple(hh),
                    "seafar": (0.2, 3.4, WL + 0.3)},
            "fh": round(fh, 4), "vis": vis, "shore": shore_n, "sea_n": sea_n, "mol_s": round(s, 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

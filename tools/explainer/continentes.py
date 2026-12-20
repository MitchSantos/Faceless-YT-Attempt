"""CuboLab: "Os continentes estão se mexendo?" (South America and Africa as thick clay puzzle pieces on a sea slab).

Facts shown: the continents move about 2 to 5 cm per year; the Atlantic is widening about 2,5 cm per year, about as
fast as your fingernails grow; South America and Africa started to split about 130 milhões de anos atrás; in an
80-year life that is about 2 m (80 x 2,5 cm = 200 cm).
Two sets on one desk:
  A (x = 0): a blue clay sea slab with the two continents as thick puzzle pieces (approximate coastlines, plotted
     from longitude/latitude). VOCÊ stands behind the table like someone doing the puzzle. Hook: Africa floats
     above the sea and is put back where it fitted, 130 milhões de anos ago; then it drifts back to today's map
     while the timeline counts down. End: VOCÊ grows old (grey hair) beside a pole that rises to 2 m.
  B (x = HX): a magnified ruler (1 cm = 0,78 units): Africa's coast slides 2,5 cm along it in one year, and a clay
     fingertip's nail grows the same 2,5 cm beside it.
Africa's joined pose is a rigid least-squares fit of four matching coast points (Gulf of Guinea / Natal, Cape /
Rio de la Plata, Guinea / Guianas, Angola / south-east Brazil): a turn of about 40 degrees, as in the usual pictures.
    python tools/explainer/continentes.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402
import bmesh  # noqa: E402  (needs bpy first)

V = kit.Vector
bpy = kit.bpy
END = 46.0
N = int(END * FPS)

# ---- timing (keep in step with continentes_overlay.py) ----
T_RW0, T_RW1 = 0.3, 3.0      # hook: Africa (floating) is carried back to where it fitted...
T_LAND = 3.5                 # ...and set down against South America: 130 milhões de anos atrás
T_SPLIT = 5.4                # a little shake: they start to split
T_DR0, T_DR1 = 6.6, 18.6     # Africa drifts to today's place; the timeline counts down to HOJE
T_CUT1 = 21.0                # cut to the ruler
T_B0, T_B1 = 22.0, 27.0      # one year: 0 to 12 months, the coast and the nail move 2,5 cm
T_CUT2 = 30.6                # cut back to VOCÊ
T_L0, T_L1 = 31.6, 36.0      # a life: 0 to 80 years, the pole rises to 2 m
T_CARD = 41.0
AGO = 130.0                  # milhões de anos
RATE_CM = 2.5                # cm per year
LIFE = 80

# ---- set A layout: map units, x = (lon + 15) / 20, y = (lat + 8) / 20 ----
SEA_W, SEA_D = 7.8, 5.5
TOPZ = 0.03                  # top of the sea
THICK = 0.30                 # puzzle pieces
LIFT = 1.7                   # how high Africa floats in the hook
YOU = V((0.2, 3.55, -0.62))
YOU_S = 2.4
POLE = V((1.75, 3.45, -0.62))
POLE_H = YOU_S * 1.115 * 2.0 / 1.7    # 2 m if VOCÊ is 1,70 m tall
HX = 40.0                    # set B
CM = 0.78                    # set B: units per cm
EDGE_Y, RULER_Y, FING_Y = 1.75, 0.0, -1.75

SA = [(-77, 8), (-72, 12), (-62, 10.5), (-52, 5), (-50, 0), (-44, -2.5), (-35, -5.5), (-35, -9), (-39, -15), (-41, -22),
      (-48, -26), (-53, -34), (-57, -38), (-62, -39), (-65, -45), (-68, -50), (-69, -55), (-72, -53), (-74, -46),
      (-73, -37), (-71, -30), (-70, -18), (-76, -14), (-81, -6), (-80, -1), (-77, 4)]
AF = [(-17, 15), (-16, 21), (-13, 27), (-9, 32), (-6, 36), (10, 37), (11, 33), (20, 31), (32, 31), (34, 28), (43, 12),
      (50, 11.5), (41, -2), (40, -10), (40, -16), (35, -24), (32, -29), (27, -34), (20, -35), (18, -32),
      (14, -22), (12, -17), (13, -11), (9, -1), (9, 4), (5, 5), (-2, 5), (-8, 4.5), (-13, 8), (-15, 11)]


def m2(p):
    return ((p[0] + 15) / 20.0, (p[1] + 8) / 20.0)


def _fit():
    """Rigid 2D least-squares fit (Kabsch) of Africa's coast points onto South America's."""
    P = [(9, 4), (18, -33), (-13, 9), (12, -15)]
    Q = [(-35, -5.5), (-56, -37), (-51, 4), (-41, -22)]
    pc = [sum(p[k] for p in P) / 4 for k in (0, 1)]
    qc = [sum(q[k] for q in Q) / 4 for k in (0, 1)]
    sxx = sum((p[0] - pc[0]) * (q[0] - qc[0]) + (p[1] - pc[1]) * (q[1] - qc[1]) for p, q in zip(P, Q))
    sxy = sum((p[0] - pc[0]) * (q[1] - qc[1]) - (p[1] - pc[1]) * (q[0] - qc[0]) for p, q in zip(P, Q))
    a = math.atan2(sxy, sxx)
    c, s = math.cos(a), math.sin(a)
    t = (qc[0] - (c * pc[0] - s * pc[1]), qc[1] - (s * pc[0] + c * pc[1]))
    return a, t


FIT_A, FIT_T = _fit()          # about -40 degrees
FIT_DX = 2.6                    # degrees of extra room so the pieces just touch (approximate coasts)


def _smooth_loop(pts, sub=4):
    """Closed Catmull-Rom through the coast points: a soft hand-made outline."""
    out, n = [], len(pts)
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for k in range(sub):
            u = k / sub
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
    return out


def _centroid(poly):
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        w = x0 * y1 - x1 * y0
        a += w
        cx += (x0 + x1) * w
        cy += (y0 + y1) * w
    return (cx / (3 * a), cy / (3 * a))


AF_C = _centroid([m2(p) for p in AF])                       # Africa's origin (map units), today
_cd = (AF_C[0] * 20 - 15, AF_C[1] * 20 - 8)
_c, _s = math.cos(FIT_A), math.sin(FIT_A)
AF_J = m2((_c * _cd[0] - _s * _cd[1] + FIT_T[0] + FIT_DX, _s * _cd[0] + _c * _cd[1] + FIT_T[1]))   # joined origin
SA_C = _centroid([m2(p) for p in SA])


def piece(name, poly, origin, m_top, m_side, thick=THICK):
    """A thick clay puzzle piece: the outline extruded, edges softly rounded. Local origin at `origin` (map units)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    loop = [(x - origin[0], y - origin[1]) for x, y in _smooth_loop([m2(p) for p in poly])]
    a2 = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(loop, loop[1:] + loop[:1]))
    if a2 < 0:
        loop = loop[::-1]
    bot = [bm.verts.new((x, y, 0.0)) for x, y in loop]
    top = [bm.verts.new((x, y, thick)) for x, y in loop]
    f_top = bm.faces.new(top)
    f_bot = bm.faces.new(bot[::-1])
    sides = []
    for k in range(len(loop)):
        sides.append(bm.faces.new((bot[k], bot[(k + 1) % len(loop)], top[(k + 1) % len(loop)], top[k])))
    f_top.material_index = 0
    f_bot.material_index = 1
    for f in sides:
        f.material_index = 1
        f.smooth = True
    bmesh.ops.triangulate(bm, faces=[f_top, f_bot], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(m_top)
    me.materials.append(m_side)
    bv = o.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = 0.06, 3, "ANGLE", math.radians(60)
    bv.use_clamp_overlap = True
    for p in me.polygons:
        p.use_smooth = True
    o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    return o


def blob(name, loc, size, m, parent, rot=0.0):
    o = kit.ball(name, (0, 0, 0), 1.0, m, 20)
    o.scale = size
    o.location = loc
    o.rotation_euler.z = rot
    o.parent = parent
    return o


def build():
    rng = random.Random(56)
    sc, M = kit.start("B")
    sea = mat("sea", (0.16, 0.34, 0.46))
    sea2 = mat("seaDeep", (0.12, 0.27, 0.38))
    kit.slab(M, SEA_W, SEA_D, top=sea)
    box("backwall", (0, 7.5, 25), (400, 0.4, 60), mat("backwall", (0.26, 0.33, 0.30)), 0.0)
    # a few soft ripples on the sea, away from the pieces' paths
    for x, y in ((-3.3, -2.45), (3.2, -2.3), (-3.55, 2.25), (1.0, -2.55), (-1.6, 2.45), (3.4, 0.9)):
        box("ripple", (x, y, TOPZ + 0.004), (0.36, 0.07, 0.03), sea2, 0.03, rot=rng.uniform(-0.2, 0.2))
    green = mat("land", (0.42, 0.52, 0.30))
    ochre = mat("sand", (0.78, 0.60, 0.34))
    soil = mat("soil", (0.48, 0.32, 0.20))
    forest = mat("forest", (0.26, 0.42, 0.22))
    rock = mat("rock", (0.56, 0.47, 0.38))
    snow = mat("snow", (0.93, 0.90, 0.84))
    sa = piece("southAmerica", SA, SA_C, green, soil)
    sa.location = (SA_C[0], SA_C[1], TOPZ)
    af = piece("africa", AF, AF_C, ochre, soil)
    # Andes: a low ridge of soft, overlapping lumps near the west coast
    ridge = ((-75.5, 6), (-77, 0), (-76.5, -6), (-74, -11), (-70.5, -16), (-68.5, -21), (-68.5, -26), (-69.5, -31),
             (-70, -36), (-70.5, -41), (-71.5, -46), (-72.5, -50))
    for k, (lo, la) in enumerate(ridge):
        x, y = m2((lo + 2.0, la))
        blob("andes", (x - SA_C[0], y - SA_C[1], THICK - 0.01), (0.10, 0.17, 0.065 + 0.015 * (k % 2)), rock, sa,
             -0.2 + 0.1 * math.sin(k))
        if k in (3, 5, 7):
            blob("snow", (x - SA_C[0], y - SA_C[1], THICK + 0.04), (0.05, 0.08, 0.03), snow, sa, -0.15)
    for lo, la, r in ((-62, -4, 0.30), (-55, -7, 0.24), (-66, 2, 0.2)):           # Amazon forest
        x, y = m2((lo, la))
        blob("forest", (x - SA_C[0], y - SA_C[1], THICK - 0.03), (r, r * 0.8, 0.07), forest, sa, rng.uniform(0, 3))
    # Africa: a green band in the middle, the rest is sand
    for lo, la, r in ((20, 0, 0.32), (13, 3, 0.22), (26, -6, 0.26), (16, -9, 0.2), (30, 2, 0.18)):
        x, y = m2((lo, la))
        blob("forestAf", (x - AF_C[0], y - AF_C[1], THICK - 0.03), (r, r * 0.8, 0.07), forest, af, rng.uniform(0, 3))
    for lo, la in ((5, 25), (18, 22), (28, 24)):                                    # Sahara dunes
        x, y = m2((lo, la))
        blob("dune", (x - AF_C[0], y - AF_C[1], THICK - 0.02), (0.22, 0.10, 0.05), mat("dune", (0.86, 0.68, 0.40)), af, 0.4)
    shadow = kit.cyl("afShadow", (0, 0, TOPZ + 0.002), 1.0, 0.004, mat("shade", (0.10, 0.22, 0.30)), 32, smooth_shade=False)
    # VOCÊ, behind the table
    you = kit.person(M, rng, you=True)
    you["size"] = YOU_S
    you["parts"]["hair"].data.materials[0] = kit.color_mat("hairAge")
    # the 2 m pole: four 50 cm segments, teal and cream
    cream = mat("poleCream", (0.93, 0.88, 0.76))
    pole = [kit.cyl("pole", (0, 0, 0), 0.10, 1.0, M["accent"] if k % 2 == 0 else cream, 20) for k in range(4)]
    foot = kit.cyl("poleFoot", (POLE.x, POLE.y, POLE.z + 0.04), 0.26, 0.08, M["trim"], 28)
    # ---------------- set B: the magnified ruler ----------------
    box("baseB", (HX + 1.2, 0.0, -0.36), (10.5, 5.6, 0.5), M["baseA"], 0.08)
    box("rimB", (HX + 1.2, 0.0, -0.07), (10.3, 5.4, 0.12), mat("felt", (0.20, 0.22, 0.24)), 0.04)
    box("seaB", (HX + 1.2, EDGE_Y, 0.03), (10.1, 1.8, 0.06), sea, 0.02)
    for x in (-2.8, -1.2, 0.4):
        box("rippleB", (HX + x, EDGE_Y + 0.25 * math.sin(x), 0.065), (0.5, 0.08, 0.03), sea2, 0.03)
    coastB = box("coastB", (0, 0, 0), (6.0, 1.6, 0.42), ochre, 0.12)
    for k, (dx, dy, r) in enumerate(((0.75, 0.15, 0.30), (1.7, -0.2, 0.36), (2.8, 0.2, 0.32))):
        blob("forestB", (dx - 3.0, dy, 0.21), (r, r * 0.8, 0.10), forest, coastB, k)
    ruler = mat("ruler", (0.92, 0.84, 0.62))
    ink = mat("rulerInk", (0.20, 0.13, 0.09), 0.7)
    box("ruler", (HX + 1.9, RULER_Y, 0.07), (8.6, 1.1, 0.14), ruler, 0.04)
    for k in range(-3, 13):
        x = HX + k * CM / 2
        if not (-2.4 < k * CM / 2 < 6.1):
            continue
        big = k % 2 == 0
        box("tick", (x, RULER_Y + 0.54 - (0.17 if big else 0.10), 0.145), (0.05, 0.34 if big else 0.2, 0.02), ink, 0.008)
        if big and k >= 0:
            kit.text(str(k // 2), (x, RULER_Y - 0.08, 0.14), 0.34, ink, rot=(0, 0, 0), extrude=0.012)
    kit.text("cm", (HX + 5.75, RULER_Y - 0.12, 0.14), 0.22, ink, rot=(0, 0, 0), extrude=0.012)
    zero = mat("zeroLine", (0.70, 0.18, 0.12))
    box("zeroMark", (HX, (EDGE_Y + RULER_Y) / 2 + 0.05, 0.1), (0.045, EDGE_Y + 0.15, 0.03), zero, 0.01)
    # the fingertip: a soft clay finger lying along x, its nail growing past the tip
    skin = M["skin"][1]
    FR = 0.5
    fz = FR + 0.01
    finger = kit.cyl("finger", (HX - 3.2, FING_Y, fz), FR, 5.6, skin, 40, rot=(0, math.pi / 2, 0))
    tip = kit.ball("fingertip", (HX - 0.4, FING_Y, fz), FR, skin, 40)
    tip.scale = (0.9, 1.0, 1.0)
    crease = mat("crease", (0.55, 0.36, 0.24))
    for x in (-2.0, -1.86):
        box("crease", (HX + x, FING_Y, fz + FR - 0.005), (0.035, 0.62, 0.03), crease, 0.012)
    bed = kit.ball("nailBed", (HX - 0.85, FING_Y, fz + FR - 0.06), 1.0, mat("nailBed", (0.93, 0.60, 0.58)), 32)
    bed.scale = (0.68, 0.34, 0.09)
    box("lunula", (HX - 1.38, FING_Y, fz + FR + 0.012), (0.12, 0.40, 0.03), mat("lunula", (0.97, 0.86, 0.80)), 0.012)
    nail = box("nailFree", (0, 0, 0), (1.0, 0.58, 0.06), mat("nailFree", (0.98, 0.95, 0.88)), 0.025)
    # ---------------- light ----------------
    key = M["_key"]
    key.location = (-8, -10, 13)
    key.data.energy, key.data.size = 1500, 7.0
    key.rotation_euler = (V((0, 0.5, 0.5)) - key.location).to_track_quat("-Z", "Y").to_euler()
    for name, en, loc, tgt, size in (("fillA", 360, (7, -10, 4.0), (0, 0, 0.5), 5.0),
                                     ("keyB", 1500, (HX - 8, -10, 13), (HX + 1, 0, 0.3), 7.0),
                                     ("fillB", 360, (HX + 7, -10, 4.0), (HX + 1, 0, 0.3), 5.0)):
        d = bpy.data.lights.new(name, "AREA")
        d.energy, d.color, d.size = en, (1.0, 0.86, 0.70) if "key" in name else (1.0, 0.92, 0.84), size
        o = bpy.data.objects.new(name, d)
        sc.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (V(tgt) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, sa=sa, af=af, shadow=shadow, you=you, pole=pole, foot=foot, coastB=coastB, nail=nail)


# ---- state ----
def drift(t):
    """0 = joined (130 milhões de anos atrás), 1 = today. Also the lift and tilt of the floating piece in the hook."""
    if t < T_LAND:
        u = kit.smooth((t - T_RW0) / (T_RW1 - T_RW0))
        lift = LIFT * (1 - kit.ramp(t, T_RW1 - 0.6, T_LAND))
        return 1 - u, lift
    return kit.ramp(t, T_DR0, T_DR1), 0.0


def ago(t):
    """Milhões de anos atrás shown on the timeline (it follows Africa's place exactly)."""
    s, _ = drift(t)
    return AGO * (1 - s)


def months(t):
    return 12.0 * kit.smooth((t - T_B0) / (T_B1 - T_B0)) if t < T_B1 else 12.0


def years(t):
    k = min(max((t - T_L0) / (T_L1 - T_L0), 0.0), 1.0)
    return LIFE * (k * k * (3 - 2 * k) * 0.35 + k * 0.65)


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    pts = {}
    # ---- Africa ----
    s, lift = drift(t)
    af = O["af"]
    x = kit.lerp(AF_J[0], AF_C[0], s)
    y = kit.lerp(AF_J[1], AF_C[1], s)
    shake = 0.0
    if T_SPLIT <= t < T_SPLIT + 0.7:
        shake = 0.012 * math.sin((t - T_SPLIT) * 60) * (1 - (t - T_SPLIT) / 0.7)
    bob = 0.05 * math.sin(t * 3.1) * (lift / LIFT)
    af.location = (x + shake, y, TOPZ + lift + bob)
    kl = lift / LIFT
    af.rotation_euler = (0.24 * kl + 0.03 * math.sin(t * 2.3) * kl, -0.26 * kl, FIT_A * (1 - s))
    sh = O["shadow"]
    k_sh = lift / LIFT
    sh.location = (x + 0.45 * k_sh, y + 0.35 * k_sh, TOPZ + 0.002)
    sh.scale = (1.15 * k_sh, 1.25 * k_sh, 1.0) if k_sh > 0.02 else (0, 0, 0)
    pts["africa"] = (x + 0.35, y + 0.25, TOPZ + THICK + lift + 0.05)
    pts["sa"] = (SA_C[0] - 0.05, SA_C[1] + 0.35, TOPZ + THICK + 0.05)
    # the middle of the gap, between Natal and the Gulf of Guinea (for the ATLÂNTICO tag)
    nat = m2((-35, -5.5))
    pts["gap"] = ((nat[0] + x - AF_C[0] + m2((9, 1))[0]) / 2 + 0.05, -0.75, TOPZ + 0.02)
    pts["seam"] = (nat[0] + 0.15, nat[1] + 0.05, TOPZ + THICK)
    # ---- VOCÊ ----
    you = O["you"]
    old = kit.ramp(t, T_L0, T_L1)
    if t < T_CUT2:
        look = (kit.lerp(-0.25, 0.1, s), -1.0)
        arms_up = t < T_LAND - 0.2
    else:
        look = (kit.lerp(0.0, 0.55, kit.ramp(t, T_L0 - 0.6, T_L0 + 0.2) * (1 - kit.ramp(t, T_L1 + 0.6, T_L1 + 1.4))), -1.0)
        arms_up = t >= T_L1 + 2.6
    hop = 0.0
    if T_LAND <= t < T_LAND + 0.6:
        hop = 0.10 * math.sin((t - T_LAND) / 0.6 * math.pi)
    stoop = 0.06 * old * (1 - kit.ramp(t, T_L1 + 2.4, T_L1 + 2.8))
    kit.pose_person(you, (YOU.x, YOU.y, YOU.z + hop), look, False, t, 1.0, arms_up=arms_up, tilt=(stoop, 0.0))
    g = kit.lerp(0.08, 0.74, old)
    you["parts"]["hair"].color = (g, kit.lerp(0.06, 0.74, old), kit.lerp(0.05, 0.76, old), 1)
    pts["you"] = (YOU.x, YOU.y, YOU.z + YOU_S * 1.78 + hop)
    pts["arrowTop"] = (YOU.x, YOU.y, YOU.z + YOU_S * 1.80 + 0.2)
    pts["front"] = (0.0, -SEA_D / 2 - 0.2, -0.62)
    pts["youSide"] = (YOU.x - 1.15, YOU.y, YOU.z + YOU_S * 1.25 + hop)
    # ---- the pole (0 to 2 m with the years) ----
    k_pole = years(t) / LIFE if t >= T_CUT2 else 0.0
    h = POLE_H * k_pole
    f = 1.0 if t >= T_CUT2 else 0.0
    O["foot"].scale = (f, f, f)
    for k, seg in enumerate(O["pole"]):
        part = min(max(h / (POLE_H / 4) - k, 0.0), 1.0)
        L = POLE_H / 4 * part
        if L < 0.01:
            seg.scale = (0, 0, 0)
            continue
        seg.scale = (1, 1, L)
        seg.location = (POLE.x, POLE.y, POLE.z + 0.08 + k * POLE_H / 4 + L / 2)
    pts["poleTop"] = (POLE.x, POLE.y, POLE.z + 0.08 + h)
    pts["poleMid"] = (POLE.x, POLE.y, POLE.z + 0.08 + POLE_H * 0.5)
    # ---- set B ----
    mo = months(t)
    cm = RATE_CM * mo / 12.0
    O["coastB"].location = (HX + cm * CM + 3.0, EDGE_Y + 0.05, 0.27)
    nl = 0.42 + cm * CM
    nail = O["nail"]
    nail.scale = (nl, 1, 1)
    FR = 0.5
    nail.location = (HX - 0.4 + nl / 2, FING_Y, FR + 0.01 + FR - 0.10)
    nail.rotation_euler.y = 0.0
    pts["coastEdge"] = (HX + cm * CM, (EDGE_Y + RULER_Y) / 2 + 0.05, 0.12)
    pts["coastTag"] = (HX + cm * CM + 1.6, EDGE_Y + 0.15, 0.55)
    pts["nailTip"] = (HX - 0.4 + nl, FING_Y, FR * 2)
    pts["finger"] = (HX - 1.6, FING_Y - 0.1, FR * 2 + 0.05)
    pts["seaB"] = (HX - 1.4, EDGE_Y + 0.1, 0.07)
    # ---- camera ----
    if t < T_CUT1:
        k_hook = kit.ramp(t, T_RW0, T_LAND + 0.3)
        k_wide = kit.ramp(t, T_DR0 - 0.4, T_DR1 - 2.0)
        tgt, lens, el = V((-0.1, 1.5, 1.25)), 100.0, 50.0
        tgt, lens, el = tgt.lerp(V((-0.85, 1.2, 0.7)), k_hook), kit.lerp(lens, 86.0, k_hook), kit.lerp(el, 54.0, k_hook)
        tgt, lens, el = tgt.lerp(V((0.05, 1.2, 0.55)), k_wide), kit.lerp(lens, 70.0, k_wide), kit.lerp(el, 56.0, k_wide)
        kit.aim(M, tgt, az=-90, el=el, dist=34.0, lens=lens, focus=(tgt.x, 0.3, 0.25))
    elif t < T_CUT2:
        k = kit.ramp(t, T_CUT1, T_B1 + 1.0)
        tgt = V((HX + kit.lerp(0.15, 0.4, k), 0.05, 0.4))
        kit.aim(M, tgt, az=-90, el=kit.lerp(70.0, 66.0, k), dist=34.0, lens=kit.lerp(136.0, 128.0, k),
                focus=(tgt.x, RULER_Y, 0.3))
    else:
        k = kit.ramp(t, T_L1 + 1.0, T_L1 + 3.0)
        tgt = V((0.9, 2.9, 1.35)).lerp(V((0.75, 2.6, 1.15)), k)
        kit.aim(M, tgt, az=-90, el=kit.lerp(30.0, 33.0, k), dist=34.0, lens=kit.lerp(104.0, 96.0, k),
                focus=(YOU.x, YOU.y, 0.8))
    return {"pts": pts, "ago": round(ago(t), 3), "months": round(mo, 3), "years": round(years(t), 3),
            "pole": round(k_pole, 4)}


if __name__ == "__main__":
    kit.run(build, pose, N)

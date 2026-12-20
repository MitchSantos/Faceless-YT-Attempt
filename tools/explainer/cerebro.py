"""CuboLab: "Você só usa 10% do cérebro?" (a giant clay head of VOCÊ with its lid open, a clay brain inside, and
little VOCÊ on the desk in front of it; then two clay pies on a second set).

Facts shown: the "you only use 10% of your brain" idea is a myth: brain scans show all regions are used, just not
all at once. Different areas work for seeing (at the back), moving and talking. The brain is about 2% of the body's
weight (about 1.4 kg) but uses about 20% of the body's energy at rest.
The brain is a school-style model made of clay pieces (regions). A piece glows teal while it works ("now") and turns
pale mint once it has worked ("used"; the mint fades back to pink after 100%, the counter stays at 100%). The counter is the share of the model's surface that has worked so
far (each piece's real surface share, computed at import), so it reaches 100% only when every piece has lit once,
while "now" never covers everything at the same time. The pies are honest: 2% and 20% wedges.
Everything is a pure function of the frame index.
    python tools/explainer/cerebro.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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

# ---- facts ----
W_PCT, E_PCT = 2.0, 20.0                  # brain: % of body weight, % of the body's energy at rest

# ---- timing (keep in step with cerebro_overlay.py) ----
T_Q, T_Q1 = 2.4, 4.4                      # camera pulls back from the hook to show VOCÊ
T_TEST = 3.6                              # the "10%" myth patch fades out: the test starts from 0
T_TURN = 5.0                              # VOCÊ turns to the flower
T_SEE = 5.8                               # seeing lights the back of the brain
T_WALK0, T_WALK1 = 10.6, 13.8             # VOCÊ walks to the flower
T_TALK = 16.2                             # VOCÊ turns to us and says "OI!"
T_MONT = 21.8                             # the other pieces light one after another
MONT_DT = 0.65
T_ALL = T_MONT + 7 * MONT_DT + 0.45       # 26.8 s: every piece has worked at least once
T_PAN, T_PANB = 29.2, 30.8                # pan to the pies
T_W0, T_W1 = 31.2, 32.6                   # the 2% wedge grows
T_E0, T_E1 = 33.6, 35.4                   # the 20% wedge grows
T_BACK = 36.6                             # cut back to the head
T_CARD = 40.0

# ---- layout ----
HY = 0.35                                 # head centre (y)
HW, HD = 3.7, 3.3                         # head outer width / depth
Z0, ZCUT = 0.55, 2.1                      # head lower part: bottom of the cavity box / the cut
WT = 0.28                                 # wall thickness
BC = V((0.0, HY, 2.42))                   # brain centre
BA, BB, BCZ, BX = 1.22, 0.70, 0.92, 0.575  # hemisphere semi-axes (y, x, z) and centre offset in x
PIV = V((0.0, HY + HD / 2 - 0.05, ZCUT))  # lid hinge (back top edge)
LID_OPEN = math.radians(-104)
ZSIDE = 1.5                               # height of the cut-away left side wall
YOU_S = 1.3
SX = 7.0                                 # pies set
PIE_DY, PIE_R, PIE_H, PIE_Z = 1.08, 0.95, 0.34, 0.13      # weight pie at +y (back), energy pie at -y
SEGS = 64

# ---- the brain model: pieces on a parametric surface ----
A0, A1 = -math.pi, math.pi
MINT = (0.80, 0.93, 0.89)                 # a piece that has already worked
LOBE_COL = {"pre": (0.90, 0.64, 0.60), "front": (0.88, 0.60, 0.58), "motor": (0.80, 0.50, 0.54), "pariet": (0.90, 0.68, 0.60),
            "occip": (0.80, 0.54, 0.60), "temp": (0.86, 0.62, 0.50), "speech": (0.84, 0.56, 0.48)}


def region(s, f, al):
    """Piece of the surface at front-back fraction f (0 front, 1 back, linear in length) and angle al (0 lateral,
    pi/2 top, pi medial, below 0 underneath) on hemisphere s (+1 = VOCÊ's left, at +x)."""
    if f > 0.80:
        return "occip"
    if s > 0 and (0.17 < f < 0.40 and -0.35 < al < 0.6 or 0.58 < f < 0.80 and 0.2 < al < 0.75):
        return "speech"
    if f < 0.22:
        return "pre"
    if f < 0.40:
        return "front"
    if f < 0.52 and al > 0.35:
        return "motor"
    if al > 0.75:
        return "pariet"
    return "temp"


def gyri(u, al, s):
    """Clay folds: rounded ridges with narrow grooves (two winding fields mixed)."""
    p1 = 12.5 * u + 2.4 * math.sin(5.5 * al + 1.3 * s) + 1.6 * math.sin(4.2 * u + 3.1 * al)
    p2 = 9.5 * al + 2.0 * math.sin(6.0 * u + s) + 1.2 * math.sin(3.3 * al - 2.0 * u)
    r1, r2 = abs(math.sin(p1)) ** 0.45, abs(math.sin(p2)) ** 0.45
    return min(r1, r2) - 0.65


def edge_d(s, f, al):
    """0 on the border between two pieces, 1 from about 0.05 (in f) / 0.2 (in al) away."""
    r0 = region(s, f, al)
    for k in range(1, 9):
        df, da = 0.0055 * k, 0.026 * k
        for ff, aa in ((f - df, al), (f + df, al), (f, al - da), (f, al + da)):
            if 0 <= ff <= 1 and A0 <= aa <= A1 and region(s, ff, aa) != r0:
                return (k - 1) / 8
    return 1.0


def spow(x, e):
    return math.copysign(abs(x) ** e, x)


def surf(s, u, al):
    """A point of hemisphere s at polar angle u (from the front) and angle al around the front-back axis."""
    su = math.sin(u)
    ex, ey, ez = spow(su, 0.8) * spow(math.cos(al), 0.8), -spow(math.cos(u), 0.8), spow(su, 0.8) * spow(math.sin(al), 0.8)
    p = V((ex * BB * (1 + 0.10 * ey), ey * BA, ez * BCZ * (1 + 0.06 * ey)))
    edge = min(1.0, su * 3.0)
    g = 0.05 * gyri(u, al, s) - 0.07 * (1 - kit.smooth(edge_d(s, (1 - math.cos(u)) / 2, al)))
    p *= 1 + g * edge
    lim = -0.80 * BB                                           # flatten the medial side (the hemispheres touch)
    if p.x < lim + 0.12:
        x = p.x - (lim + 0.12)
        p.x = lim + 0.12 - 0.12 * math.tanh(-x / 0.12)
    p.x *= s
    p.x += s * BX
    return BC + p


NU, NA = 150, 110


def _pieces():
    """{(side, lobe): (verts, faces, area)} and the total area, computed once."""
    out, total = {}, 0.0
    us = [0.015 + (math.pi - 0.03) * k / NU for k in range(NU + 1)]
    als = [A0 + (A1 - A0) * k / NA for k in range(NA + 1)]
    for s in (-1, 1):
        grid = [[surf(s, u, a) for a in als] for u in us]
        for i in range(NU):
            for j in range(NA):
                f = (1 - math.cos((us[i] + us[i + 1]) / 2)) / 2
                al = (als[j] + als[j + 1]) / 2
                key = (s, region(s, f, al))
                vs, fs, area, idx = out.setdefault(key, ([], [], [0.0], {}))
                ij = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                q = [grid[a][b] for a, b in ij]
                a = 0.5 * ((q[1] - q[0]).cross(q[2] - q[0]).length + (q[2] - q[0]).cross(q[3] - q[0]).length)
                area[0] += a
                total += a
                ids = []
                for c, v in zip(ij, q):
                    if c not in idx:
                        idx[c] = len(vs)
                        vs.append(v)
                    ids.append(idx[c])
                fs.append((ids[0], ids[3], ids[2], ids[1]) if s > 0 else tuple(ids))
    return {k: (v, f, a[0]) for k, (v, f, a, _) in out.items()}, total


PIECES, AREA = _pieces()
SHARE = {k: v[2] / AREA for k, v in PIECES.items()}

# when each piece works: (piece, on, off)
L, R = 1, -1
SCHED = [((L, "occip"), T_SEE, T_WALK0 + 0.2), ((R, "occip"), T_SEE, T_WALK0 + 0.2),
         ((L, "motor"), T_WALK0 + 0.2, T_TALK - 0.6), ((R, "motor"), T_WALK0 + 0.2, T_TALK - 0.6),
         ((L, "speech"), T_TALK + 0.6, T_MONT + 0.2)]
for k, key in enumerate([(R, "pre"), (L, "pre"), (R, "front"), (L, "front"), (R, "pariet"), (L, "pariet"),
                          (R, "temp"), (L, "temp")]):
    SCHED.append((key, T_MONT + MONT_DT * k, T_MONT + MONT_DT * k + 1.5))
MYTH = (L, "pre")                       # the patch lit in the hook


def ramp(t, a, b):
    return kit.ramp(t, a, b)


def now_k(t, key):
    k = 0.0
    for kk, on, off in SCHED:
        if kk == key:
            k = max(k, ramp(t, on, on + 0.45) * (1 - ramp(t, off, off + 0.6)))
    if key == MYTH:
        k = max(k, (0.85 + 0.15 * math.sin(t * 6.0)) * (1 - ramp(t, T_TEST, T_TEST + 0.6)))
    if t >= T_BACK:                           # the end: activity moves around the brain, never all at once
        ph = {"pre": -1.0, "front": 0.0, "motor": 1.0, "pariet": 2.0, "occip": 3.0, "temp": 4.0, "speech": 5.0}[key[1]] + (key[0] > 0) * 2.5
        w = 0.5 + 0.5 * math.sin((t - T_BACK) * 2.4 - ph * 1.05)
        k = max(k, ramp(t, T_BACK + 0.3, T_BACK + 1.0) * kit.smooth((w - 0.45) / 0.55))
    return k


def used_k(t, key):
    on = min(o for kk, o, _ in SCHED if kk == key)
    return ramp(t, on, on + 0.45)


def used_pct(t):
    return 100.0 * sum(SHARE[k] * used_k(t, k) for k in SHARE)


def now_pct(t):
    if t < T_TEST + 0.6:
        return 0.0
    return 100.0 * sum(SHARE[k] * min(1.0, now_k(t, k)) for k in SHARE)


# ---- mesh helpers ----
def mesh_obj(name, verts, faces, m, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(m)
    return o


def lobe_mat(name, col, teal):
    """Clay whose colour goes from `col` to teal (and glows) with the object's colour red channel (0..1)."""
    m = mat(name, col)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(oi.outputs["Color"], sep.inputs["Color"])
    mu = nt.nodes.new("ShaderNodeMix")
    mu.data_type = "RGBA"
    mu.inputs["A"].default_value = (*col, 1)
    mu.inputs["B"].default_value = (*MINT, 1)
    nt.links.new(sep.outputs["Blue"], mu.inputs["Factor"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(mu.outputs["Result"], mx.inputs["A"])
    mx.inputs["B"].default_value = (*teal, 1)
    nt.links.new(sep.outputs["Red"], mx.inputs["Factor"])
    mul = next(n for n in nt.nodes if n.type == "MIX" and n not in (mx, mu))
    nt.links.new(mx.outputs["Result"], mul.inputs["A"])
    b.inputs["Emission Color"].default_value = (*teal, 1)
    em = nt.nodes.new("ShaderNodeMath")
    em.operation = "MULTIPLY"
    em.inputs[1].default_value = 1.0
    nt.links.new(sep.outputs["Green"], em.inputs[0])
    nt.links.new(em.outputs["Value"], b.inputs["Emission Strength"])
    return m


def wedge_mesh(name, m):
    """A pie wedge with a fixed topology (SEGS arc steps); its shape is set every frame by set_wedge."""
    n = SEGS + 1
    verts = [(0, 0, 0)] * (2 + 4 * n)
    faces = []
    ct, cb = 0, 1
    lip, ot, ob, bt = (lambda k: 2 + k), (lambda k: 2 + n + k), (lambda k: 2 + 2 * n + k), (lambda k: 2 + 3 * n + k)
    for k in range(SEGS):
        faces.append((ct, lip(k), lip(k + 1)))
        faces.append((lip(k), ot(k), ot(k + 1), lip(k + 1)))
        faces.append((ot(k), ob(k), ob(k + 1), ot(k + 1)))
        faces.append((ob(k), bt(k), bt(k + 1), ob(k + 1)))
        faces.append((cb, bt(k + 1), bt(k)))
    faces.append((ct, cb, bt(0), ob(0), ot(0), lip(0)))
    faces.append((ct, lip(SEGS), ot(SEGS), ob(SEGS), bt(SEGS), cb))
    o = mesh_obj(name, verts, faces, m)
    for k, p in enumerate(o.data.polygons):
        p.use_smooth = (k % 5) in (1, 2, 3) and k < 5 * SEGS
    return o


def set_wedge(o, cx, cy, a0, a1, r=PIE_R, h=PIE_H, z=PIE_Z, out=0.0):
    if a1 - a0 < math.radians(0.3):
        o.scale = (0, 0, 0)
        return
    o.scale = (1, 1, 1)
    am = (a0 + a1) / 2
    cx, cy = cx + out * math.cos(am), cy + out * math.sin(am)
    n, e = SEGS + 1, 0.05
    co = [(cx, cy, z + h), (cx, cy, z)]
    arc = [a0 + (a1 - a0) * k / SEGS for k in range(n)]
    for rr, zz in ((r - e, z + h), (r, z + h - e), (r, z + e), (r - e, z)):
        co += [(cx + rr * math.cos(a), cy + rr * math.sin(a), zz) for a in arc]
    o.data.vertices.foreach_set("co", [c for v in co for c in v])
    o.data.update()


def build():
    rng = random.Random(41)
    sc, M = kit.start("B")
    teal = kit.sf.S["accent"]
    O = dict(M=M)
    box("backdrop", (5, 12.5, 9), (110, 0.4, 30), mat("backdrop", (0.25, 0.37, 0.38)), 0.0)

    # ======== set 1: the cutaway head, VOCÊ and a butterfly ========
    kit.slab(M, 7.4, 7.0, top=M["floor"][0])
    skin = M["skin"][1]
    inside = mat("inside", (0.62, 0.36, 0.34))
    rim = M["trim"]
    box("collar", (0, HY, 0.27), (3.2, 2.9, 0.46), mat("collar", tuple(c * 0.8 for c in teal)), 0.16)
    box("neck", (0, HY, 0.55), (2.2, 2.0, 0.3), skin, 0.1)
    fy, by = HY - HD / 2, HY + HD / 2
    hz, hh = (Z0 + ZCUT) / 2, ZCUT - Z0
    box("faceWall", (0, fy + WT / 2, hz), (HW, WT, hh), skin, 0.12)
    box("backWall", (0, by - WT / 2, hz), (HW, WT, hh), skin, 0.12)
    box("sideWallR", (-(HW / 2 - WT / 2), HY, hz), (WT, HD - 2 * WT + 0.04, hh), skin, 0.12)
    zs = (Z0 + ZSIDE) / 2                                          # VOCÊ's left side is cut low: we see in
    box("sideWallL", (HW / 2 - WT / 2, HY, zs), (WT, HD - 2 * WT + 0.04, ZSIDE - Z0), skin, 0.1)
    kit.cyl("ear", (-(HW / 2 + 0.06), HY + 0.2, 1.35), 0.36, 0.2, skin, 32, (0, math.pi / 2, 0))
    kit.cyl("earL", (HW / 2 + 0.06, HY + 0.2, 1.05), 0.32, 0.2, skin, 32, (0, math.pi / 2, 0))
    for sx in (-1, 1):
        box("eye", (sx * 0.72, fy - 0.01, 1.42), (0.34, 0.06, 0.56), M["eye"], 0.05)
        box("cheek", (sx * 1.18, fy - 0.005, 1.0), (0.36, 0.04, 0.16), mat("cheek%d" % sx, (0.90, 0.50, 0.42)), 0.04)
    box("chin", (0, HY, Z0 + 0.05), (HW, HD, 0.2), skin, 0.08)
    box("cavity", (0, HY, ZSIDE + 0.12), (HW - 2 * WT, HD - 2 * WT, 0.38), inside, 0.04)
    box("lineS", (-(HW / 2 - WT - 0.02), HY, (ZSIDE + ZCUT) / 2), (0.04, HD - 2 * WT, ZCUT - ZSIDE), inside, 0.01)
    box("lineF", (0, fy + WT + 0.02, (ZSIDE + ZCUT) / 2), (HW - 2 * WT, 0.04, ZCUT - ZSIDE), inside, 0.01)
    box("lineB", (0, by - WT - 0.02, (ZSIDE + ZCUT) / 2), (HW - 2 * WT, 0.04, ZCUT - ZSIDE), inside, 0.01)
    box("rimS", (-(HW / 2 - WT / 2), HY, ZCUT - 0.006), (WT + 0.02, HD - 2 * WT - 0.02, 0.07), rim, 0.03)
    box("rimSL", (HW / 2 - WT / 2, HY, ZSIDE - 0.006), (WT + 0.02, HD - 2 * WT - 0.02, 0.07), rim, 0.03)
    box("rimF", (0, fy + WT / 2, ZCUT), (HW + 0.02, WT + 0.02, 0.07), rim, 0.03)
    box("rimB", (0, by - WT / 2, ZCUT), (HW + 0.02, WT + 0.02, 0.07), rim, 0.03)
    for yy in (fy + WT / 2, by - WT / 2):                          # the cut faces of the front and back walls
        box("cutEdge", (HW / 2 + 0.005, yy, (ZSIDE + ZCUT) / 2), (0.05, WT + 0.02, ZCUT - ZSIDE + 0.05), rim, 0.02)
    # the lid (top of the head with the hair), hinged at the back
    lid = [box("lidSkull", (0, -HD / 2 + 0.05, 0.36), (HW, HD, 0.7), skin, 0.18),
           box("lidHair", (0, -HD / 2 + 0.07, 0.78), (HW + 0.08, HD + 0.08, 0.36), M["hair"][0], 0.14),
           box("lidFringe", (0, -HD + 0.12, 0.52), (HW + 0.08, 0.22, 0.5), M["hair"][0], 0.08),
           box("lidIn", (0, -HD / 2 + 0.05, -0.01), (HW - 2 * WT, HD - 2 * WT, 0.05), inside, 0.01),
           box("lidRimF", (0, -HD + 0.05 + WT / 2, -0.012), (HW + 0.02, WT + 0.02, 0.05), rim, 0.02),
           box("lidRimB", (0, 0.05 - WT / 2, -0.012), (HW + 0.02, WT + 0.02, 0.05), rim, 0.02)]
    for sx in (-1, 1):
        lid.append(box("lidRimS", (sx * (HW / 2 - WT / 2), -HD / 2 + 0.05, -0.016), (WT + 0.02, HD - 2 * WT - 0.02, 0.05),
                       rim, 0.02))
    O["lid"] = kit.group("lid", lid, PIV)
    # the brain pieces
    O["pieces"] = {}
    for key, (vs, fs, _) in PIECES.items():
        m = lobe_mat("lobe_%d_%s" % key, LOBE_COL[key[1]], teal)
        o = mesh_obj("brain_%d_%s" % key, vs, fs, m)
        O["pieces"][key] = o
    # a butterfly
    wing = mat("wing", (0.92, 0.66, 0.20))
    body = kit.ball("bfBody", (0, 0, 0), 1.0, M["dark"], 16)
    body.scale = (0.025, 0.09, 0.025)
    wings = []
    for sx in (-1, 1):
        w = kit.ball("bfWing", (0, 0, 0), 1.0, wing, 20)
        w.scale = (0.11, 0.08, 0.012)
        w.location = (sx * 0.1, -0.015, 0)
        w2 = kit.ball("bfWing2", (0, 0, 0), 1.0, wing, 16)
        w2.scale = (0.07, 0.05, 0.011)
        w2.location = (sx * 0.075, 0.075, 0)
        hinge = kit.group("bfHinge", [w, w2])
        wings.append((hinge, sx))
    O["bf"] = kit.group("butterfly", [body] + [h for h, _ in wings])
    O["bf_w"] = wings
    you = kit.person(M, rng, you=True)
    you["size"] = YOU_S
    O["you"] = you

    # ======== set 2: two pies (body weight, body energy) ========
    box("base", (SX, 0.0, -0.36), (3.6, 5.0, 0.5), M["baseA"], 0.08)
    box("rim", (SX, 0.0, -0.07), (3.42, 4.82, 0.12), M["baseB"], 0.04)
    box("top", (SX, 0.0, 0.0), (3.3, 4.7, 0.06), M["floor"][1], 0.02)
    crust = mat("crust", (0.80, 0.58, 0.32))
    O["pies"] = []
    for k in (-1, 1):
        cy = -k * PIE_DY
        kit.cyl("plate", (SX, cy, 0.08), PIE_R + 0.15, 0.07, M["white"], 48)
        rest = wedge_mesh("pieRest", crust)
        part = wedge_mesh("pieBrain", M["accent"])
        O["pies"].append((cy, rest, part))

    # ---- light (follows the camera, see pose) ----
    key = M["_key"]
    key.data.energy, key.data.size = 2300, 7.5
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 600, (1.0, 0.9, 0.8), 6.0
    fill = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(fill)
    O["fill"] = fill
    return sc, O


def arm_to(part, sx, a, side=0.0):
    """Swing a person's arm from the shoulder: a < 0 swings it forward (toward -y)."""
    sh = V((sx * 0.235, 0, 0.64))
    d = V((0, math.sin(a), -math.cos(a)))
    part.rotation_euler = (a, side * sx, 0)
    part.location = sh + d * 0.17


CAM_AZ = -16.0
YOU_P0, YOU_P1 = (2.3, -2.2), (3.0, -0.9)
BF_S = 3.0
T_BF0 = T_TURN - 0.9                      # the butterfly flies in
T_LAND0, T_LAND1 = T_TALK - 1.4, T_TALK - 0.3


def you_xy(t):
    k = kit.smooth((t - T_WALK0) / (T_WALK1 - T_WALK0))
    return kit.lerp(YOU_P0[0], YOU_P1[0], k), kit.lerp(YOU_P0[1], YOU_P1[1], k)


def bf_sitting(t):
    return ramp(t, T_LAND1 - 0.15, T_LAND1)


def bf_pos(t):
    """The butterfly: flies in, circles in front of VOCÊ, follows the walk, lands on VOCÊ's head."""
    x, y = you_xy(t)
    c = V((x + 0.2, y + 0.75, 2.0))
    a = (t - T_TURN) * 2.2
    circ = c + V((0.28 * math.cos(a), 0.18 * math.sin(a), 0.12 * math.sin(a * 1.7)))
    k = ramp(t, T_BF0, T_TURN + 0.2)
    start = V((x + 1.2, y + 2.6, 2.7))
    pos = start.lerp(circ, k)
    head = V((x, y, 0.03 + 1.12 * YOU_S + 0.04))
    kl = kit.smooth((t - T_LAND0) / (T_LAND1 - T_LAND0))
    arc = V((0, 0, 0.35 * math.sin(kl * math.pi)))
    pos = pos.lerp(head, kl) + arc
    return tuple(pos)


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    back = t >= T_BACK

    # ---- the brain ----
    for key, o in O["pieces"].items():
        nk = now_k(t, key)
        uk = used_k(t, key)
        o.color = (nk, nk, uk * (1 - ramp(t, T_ALL + 1.4, T_ALL + 2.4)), 1)
    O["lid"].rotation_euler = (LID_OPEN + 0.025 * math.sin(t * 1.3), 0, 0)

    # ---- VOCÊ and the butterfly ----
    you = O["you"]
    p = you["parts"]
    x, y = you_xy(t)
    walking = T_WALK0 < t < T_WALK1 - 0.1
    bx, by_, bz = bf_pos(t)
    to_bf = math.atan2(by_ - y, bx - x)
    front = math.radians(CAM_AZ) + 0.15
    k1 = ramp(t, T_TURN, T_TURN + 0.6) * (1 - ramp(t, T_TALK - 1.0, T_TALK - 0.3))
    d = (to_bf - front + math.pi) % (2 * math.pi) - math.pi
    ang = front + d * k1
    wd = math.atan2(YOU_P1[1] - YOU_P0[1], YOU_P1[0] - YOU_P0[0])
    wk = ramp(t, T_WALK0 - 0.3, T_WALK0 + 0.15) * (1 - ramp(t, T_WALK1 - 0.3, T_WALK1 + 0.2))
    ang += ((wd - ang + math.pi) % (2 * math.pi) - math.pi) * wk
    hop = 0.0
    if T_MONT - 0.2 < t < T_ALL + 1.6:                       # each new piece: a little hop
        for k in range(8):
            u = (t - (T_MONT + MONT_DT * k)) / 0.42
            if 0 < u < 1:
                hop = max(hop, 0.12 * math.sin(u * math.pi))
        u = (t - T_ALL) / 0.5
        if 0 < u < 1:
            hop = max(hop, 0.3 * math.sin(u * math.pi))
    if back:
        ang = front
    ang += 0.04 * math.sin(t * 1.3)
    kit.pose_person(you, (x, y, 0.03 + hop), (math.cos(ang), math.sin(ang)), walking, t, 1.0)
    cheer = ramp(t, T_ALL - 0.1, T_ALL + 0.3) * (1 - ramp(t, T_ALL + 1.4, T_ALL + 1.9))
    cheer = max(cheer, ramp(t, T_BACK + 1.2, T_BACK + 1.6))
    talk = ramp(t, T_TALK, T_TALK + 0.3) * (1 - ramp(t, T_MONT - 0.6, T_MONT - 0.2))
    if walking:
        sw = 0.45 * math.sin((t - T_WALK0) * 2 * math.pi * 1.3)
        sw *= ramp(t, T_WALK0, T_WALK0 + 0.3) * (1 - ramp(t, T_WALK1 - 0.5, T_WALK1 - 0.1))
        arm_to(p["armL"], -1, sw)
        arm_to(p["armR"], 1, -sw)
    else:
        wave = talk * (math.radians(-150) + 0.25 * math.sin(t * 9.0))
        arm_to(p["armR"], 1, wave - 2.6 * cheer * (1 - talk))
        arm_to(p["armL"], -1, -2.6 * cheer + math.radians(-6))
    look = max(0.3 * k1 * (1 - ramp(t, T_WALK0 - 0.4, T_WALK0)), 0.0)
    p["head"].rotation_euler = (-look, 0, 0)
    p["hair"].rotation_euler = (-look, 0, 0)
    for e in ("eyeL", "eyeR"):
        p[e].scale.z = 0.25 if (t % 4.1) < 0.1 else (1.25 if cheer > 0.5 else 1.0)
    ar = 0.0 if back else 0.75 * ramp(t, T_Q + 0.4, T_Q1)
    p["arrow"].scale = (ar, ar, ar)
    bf = O["bf"]
    bs = BF_S * ramp(t, T_BF0, T_BF0 + 0.3)
    if bs <= 0:
        bf.scale = (0, 0, 0)
    else:
        bf.scale = (bs, bs, bs)
        n0, n1 = V(bf_pos(t - 0.05)), V(bf_pos(t + 0.05))
        v = n1 - n0
        sit = bf_sitting(t)
        yaw = math.atan2(v.y, v.x) - math.pi / 2 if v.xy.length > 0.02 else ang + math.pi / 2 - math.pi / 2
        if sit > 0.5:
            yaw = ang - math.pi / 2 + math.pi
        if back:
            yaw = front - math.pi / 2 + math.pi
        bf.location = (bx, by_, bz + (hop if sit > 0.5 else 0.0))
        bf.rotation_euler = (0.25 * (1 - sit), 0, yaw)
        fl = (1 - sit) * (0.15 + 1.0 * abs(math.sin(t * 19.0))) + sit * (0.5 + 0.35 * math.sin(t * 3.0))
        for h, sx in O["bf_w"]:
            h.rotation_euler = (0, sx * fl, 0)

    # ---- the pies ----
    for k, (cy, rest, part) in enumerate(O["pies"]):
        if k == 0:
            pct = W_PCT * kit.ease((t - T_W0) / (T_W1 - T_W0)) if t > T_W0 else 0.0
            out = 0.14 * ramp(t, T_W1, T_W1 + 0.4)
        else:
            pct = E_PCT * kit.ease((t - T_E0) / (T_E1 - T_E0)) if t > T_E0 else 0.0
            out = 0.16 * ramp(t, T_E1, T_E1 + 0.4)
        th = 2 * math.pi * pct / 100
        a_mid = -math.pi / 2
        set_wedge(part, SX, cy, a_mid - th / 2, a_mid + th / 2, z=PIE_Z + 0.005, out=out)
        set_wedge(rest, SX, cy, a_mid + th / 2, a_mid - th / 2 + 2 * math.pi)

    # ---- camera ----
    P_HOOK = (V((0.3, 0.1, 2.3)), 4.6, 28.0, CAM_AZ - 16)
    P_WIDE = (V((1.3, -0.2, 1.3)), 8.8, 20.0, CAM_AZ)
    P_PIE = (V((SX - 0.2, -0.1, 0.3)), 6.6, 56.0, -90.0)
    P_END = P_WIDE
    if not back:
        tg, fh, el, az = P_HOOK
        fh *= 1 - 0.04 * ramp(t, 0, T_Q)
        for (pt, f, e, a), (t0, t1) in ((P_WIDE, (T_Q, T_Q1)), (P_PIE, (T_PAN, T_PANB))):
            k = ramp(t, t0, t1)
            tg, fh, el, az = tg.lerp(pt, k), kit.lerp(fh, f, k), kit.lerp(el, e, k), kit.lerp(az, a, k)
        fh *= 1 - 0.03 * ramp(t, T_Q1, T_PAN)                # a slow creep in while the brain lights
    else:
        tg, fh, el, az = P_END
        k = ramp(t, T_CARD - 0.6, T_CARD + 1.2)              # room for the recap card
        tg = tg.lerp(V((1.3, -0.2, 0.5)), k)
        fh = kit.lerp(fh, 11.0, k)
    dist = 40.0
    kit.aim(M, tg, az=az, el=el, dist=dist, lens=36.0 * dist / fh, focus=tg)
    M["_cam"].data.dof.aperture_fstop = 2.6 if fh > 5 else 1.8
    key = M["_key"]
    key.location = tg + V((-8.5, -11.0, 13.0))
    key.rotation_euler = (tg + V((0, 0.3, 0)) - key.location).to_track_quat("-Z", "Y").to_euler()
    fl = O["fill"]
    fl.location = tg + V((7.0, -12.0, 5.0))
    fl.rotation_euler = (tg - fl.location).to_track_quat("-Z", "Y").to_euler()

    # ---- labels ----
    def bp(s, f, al):
        return tuple(surf(s, math.acos(1 - 2 * f), al) + V((0, 0, 0.12)))
    return {"pts": {"you": (x, y, 1.85 * YOU_S + hop),
                    "mouth": (x, y, 1.5 * YOU_S),
                    "bf": (bx, by_, bz),
                    "occip": bp(L, 0.9, 0.9),
                    "motor": bp(L, 0.46, 1.2),
                    "speech": bp(L, 0.3, 0.2),
                    "myth": bp(L, 0.1, 0.9),
                    "head": (0.0, HY - HD / 2, 0.75),
                    "pieW": (SX - PIE_R - 0.55, PIE_DY, PIE_Z + PIE_H),
                    "pieE": (SX - PIE_R - 0.55, -PIE_DY, PIE_Z + PIE_H),
                    "sliceW": (SX, PIE_DY - PIE_R - 0.3, PIE_Z + PIE_H),
                    "sliceE": (SX, -PIE_DY - 0.55 * PIE_R, PIE_Z + PIE_H + 0.05)},
            "used": round(used_pct(t), 3), "now": round(now_pct(t), 3), "back": int(back)}


if __name__ == "__main__":
    print({"%d_%s" % k: round(100 * v, 1) for k, v in SHARE.items()})
    kit.run(build, pose, N)

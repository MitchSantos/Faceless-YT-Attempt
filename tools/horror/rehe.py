"""EP55: an Estonian farm in deep winter, and the kratt: a servant made of farm tools who must never run out of work.
Head: a cracked black pot with live coals in it. Hair: a birch broom. Body: a barrel full of straw. Arms: flails, one with a rake at its end, one with a hay fork.
The house looks to -Y; its gable is the plane y = 0. The bedroom is under the roof (y > 0), and its window sees the whole yard (y < 0)."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import barbe as BR
import birch as BI
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import hag as H
import hunan as HU
import hollow as HO
import khlong as KH
import qilou as QL
import soot as SO
import station as Q
import umi as U
import village as V
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, -400, 0))
bx, lathe, ease, fam, show = Q.bx, BR.lathe, KH.ease, KH.fam, KH.show
LF, RZ, EX, EZ = 2.50, 6.30, 3.90, 2.10                         # the floor of the bedroom, the ridge, the eaves (x, z)
KX, KY = 0.0, 0.92                                              # where it stands at my bed
AIR = 0.012


def mats():
    m = CN.mats()
    n = D.mat
    coal, m["coalk"] = V.emit("r_coal", (1.0, 0.19, 0.030), 2.4)
    nt = coal.node_tree                                         # a live coal is not one colour: skin of ash, cracks of fire
    no, rp, tc = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB"), nt.nodes.new("ShaderNodeTexCoord")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 34, 5
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.36, 0.60
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.10, 0.008, 0.002, 1), (1.0, 0.24, 0.036, 1)
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(no.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Color"])
    fire = U._fire()
    fire.name = "r_fire"
    q = next(k for k in fire.node_tree.nodes if k.type == "VALTORGB").color_ramp.elements
    for e, c in zip(q, ((0.55, 0.05, 0.005, 1), (1.0, 0.55, 0.14, 1), (1.0, 0.22, 0.030, 1), (0.60, 0.04, 0.004, 1))):
        e.color = c
    m.update(
        pot=Q.gloss(n("r_pot", (0.050, 0.044, 0.040), 0.42, (0.026, 0.022, 0.020), 16, 0.5), 0.36, 0.55), poti=n("r_poti", (0.190, 0.105, 0.066), 0.95, (0.115, 0.062, 0.040), 20, 0.6), coal=coal, fire=fire,
        haft=n("r_haft", (0.400, 0.330, 0.245), 0.72, (0.250, 0.198, 0.142), 7.0, 0.55), greyw=n("r_greyw", (0.300, 0.275, 0.240), 0.90, (0.165, 0.150, 0.132), 6.0, 0.8), stave=n("r_stave", (0.270, 0.205, 0.140), 0.85, (0.150, 0.110, 0.074), 5.0, 0.7),
        hoop=n("r_hoop", (0.090, 0.082, 0.078), 0.60, (0.130, 0.072, 0.044), 22, 0.5), straw=n("r_straw", (0.560, 0.430, 0.200), 0.85, (0.400, 0.290, 0.120), 40, 0.2), twig=n("r_twig", (0.115, 0.062, 0.044), 0.85, (0.062, 0.034, 0.026), 30, 0.4),
        rope_=n("r_rope", (0.390, 0.320, 0.215), 0.95, (0.240, 0.190, 0.120), 90, 0.8), leather=n("r_leather", (0.110, 0.066, 0.040), 0.75, (0.066, 0.040, 0.026), 26, 0.5),
        charw=n("r_charw", (0.024, 0.021, 0.020), 0.92, (0.060, 0.056, 0.054), 18, 0.9), charp=n("r_charp", (0.070, 0.066, 0.064), 0.85, (0.024, 0.021, 0.020), 12, 0.6),
        logh=BI.air(n("r_logh", (0.175, 0.140, 0.110), 0.92, (0.092, 0.072, 0.056), 3.0, 1.0), AIR), boardg=n("r_boardg", (0.200, 0.158, 0.122), 0.90, (0.105, 0.081, 0.062), 4.0, 0.8), boardi=n("r_boardi", (0.235, 0.178, 0.128), 0.88, (0.130, 0.096, 0.068), 4.0, 0.7),
        thatch=BI.air(n("r_thatch", (0.250, 0.215, 0.165), 1.0, (0.130, 0.110, 0.084), 30, 0.8), AIR), thatchi=n("r_thatchi", (0.080, 0.064, 0.048), 1.0), snowg=BI.air(n("r_snowg", (0.740, 0.790, 0.880), 0.88, (0.660, 0.715, 0.825), 0.8, 0.25), 0.007, 0.9),
        snowc=n("r_snowc", (0.760, 0.810, 0.900), 0.85, (0.680, 0.735, 0.850), 6, 0.35), earth=n("r_earth", (0.135, 0.112, 0.096), 1.0, (0.074, 0.062, 0.055), 1.6, 0.9), rime=n("r_rime", (0.330, 0.340, 0.380), 0.95),
        firew=BI.air(n("r_firew", (0.300, 0.225, 0.155), 0.95, (0.160, 0.115, 0.078), 5, 0.8), AIR), firee=BI.air(n("r_firee", (0.680, 0.520, 0.330), 0.9, (0.540, 0.390, 0.230), 22, 0.3), AIR),
        sack=n("r_sack", (0.470, 0.400, 0.290), 1.0, (0.350, 0.290, 0.205), 180, 0.35), ink_=n("r_ink", (0.020, 0.018, 0.020), 0.95), barnd=n("r_barnd", (0.024, 0.020, 0.018), 1.0),
        sheet_=n("r_sheet", (0.660, 0.640, 0.600), 0.95, (0.580, 0.560, 0.525), 40, 0.15), tinm=Q.gloss(n("r_tin", (0.300, 0.300, 0.300), 0.40, (0.200, 0.196, 0.190), 14, 0.3), 0.38, 0.6), icec=ice("r_icec"),
        breadc=n("r_breadc", (0.440, 0.285, 0.160), 0.95, (0.300, 0.180, 0.095), 62, 0.9), breadr=n("r_breadr", (0.185, 0.086, 0.036), 0.60, (0.098, 0.044, 0.020), 12, 0.6), toastc=n("r_toastc", (0.330, 0.150, 0.046), 0.92, (0.070, 0.030, 0.014), 13, 0.8), toastr=n("r_toastr", (0.030, 0.019, 0.013), 0.75, (0.060, 0.030, 0.016), 9, 0.7),
        blade=Q.gloss(n("r_blade", (0.200, 0.200, 0.205), 0.42, (0.100, 0.090, 0.084), 18, 0.4), 0.38, 0.6), meskin=n("r_skin", (0.500, 0.300, 0.215), 0.55, (0.440, 0.230, 0.160), 40, 0.08), nail=n("r_nail", (0.560, 0.360, 0.290), 0.4), frost=frostmat("r_frost"),
        drop_=Q.gloss(n("r_drop", (0.300, 0.006, 0.008), 0.25), 0.18, 0.6), wool_=n("r_wool", (0.090, 0.115, 0.155), 1.0, (0.058, 0.076, 0.106), 120, 0.8))
    m["burnt"] = {m[a].name: m[b] for a, b in (("pot", "charp"), ("haft", "charw"), ("greyw", "charw"), ("stave", "charw"), ("straw", "charw"), ("twig", "charw"), ("rope_", "charw"), ("leather", "charw"), ("hoop", "hoop"))}
    m["blanket"] = stripes("r_blanket")
    return m


def frostmat(name):
    """Ice flowers on a pane: attribute "rim" 0 at the frame .. 1 in the middle; what is thin is not there."""
    m = D.mat(name, (0.74, 0.84, 0.96), 0.55)
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    at, no, fe, a1, a2, mr = N("Attribute"), N("TexNoise"), N("TexVoronoi"), N("Math"), N("Math"), N("MapRange")
    at.attribute_name = "rim"
    tc = N("TexCoord")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Distortion"].default_value = 7.0, 8, 2.6
    fe.inputs["Scale"].default_value, fe.feature = 26, "DISTANCE_TO_EDGE"
    ln(tc.outputs["Object"], no.inputs["Vector"]), ln(no.outputs["Color"], fe.inputs["Vector"])
    a1.operation, a2.operation = "MULTIPLY_ADD", "MULTIPLY_ADD"
    ln(no.outputs["Fac"], a1.inputs[0]), ln(at.outputs["Fac"], a1.inputs[2])
    a1.inputs[1].default_value = 0.95
    ln(fe.outputs["Distance"], a2.inputs[0]), ln(a1.outputs[0], a2.inputs[2])
    a2.inputs[1].default_value = 0.9
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.62, 1.18, 0.92, 0.0
    ln(a2.outputs[0], mr.inputs["Value"]), ln(mr.outputs[0], p.inputs["Alpha"])
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (0.30, 0.50, 0.85, 1), 0.06
    return m


def ice(name):
    m = D.mat(name, (0.62, 0.76, 0.88), 0.12, (0.40, 0.56, 0.72), 9, 0.25)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = 0.6
    return m


def stripes(name):
    """A woven blanket: bands of indigo, ochre, moss, cream and black along its length (attribute "band", metres)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 1.0, 0.08
    at, sx, fr, rp, no, bp, mx = N("Attribute"), N("SeparateXYZ"), N("Math"), N("ValToRGB"), N("TexNoise"), N("Bump"), N("MixRGB")
    at.attribute_name, fr.operation = "band", "FRACT"
    ln(at.outputs["Vector"], sx.inputs[0]), ln(sx.outputs["X"], fr.inputs[0]), ln(fr.outputs[0], rp.inputs[0])
    rp.color_ramp.interpolation = "CONSTANT"
    e = rp.color_ramp.elements
    cols = ((0.0, (0.030, 0.050, 0.110)), (0.20, (0.420, 0.390, 0.310)), (0.23, (0.030, 0.050, 0.110)), (0.27, (0.330, 0.210, 0.060)), (0.38, (0.022, 0.022, 0.026)), (0.42, (0.420, 0.390, 0.310)), (0.50, (0.022, 0.022, 0.026)),
            (0.54, (0.085, 0.115, 0.060)), (0.66, (0.330, 0.210, 0.060)), (0.70, (0.085, 0.115, 0.060)), (0.80, (0.420, 0.390, 0.310)), (0.84, (0.022, 0.022, 0.026)), (0.93, (0.330, 0.210, 0.060)))
    for k, (q, c) in enumerate(cols):
        el = e[k] if k < 2 else e.new(q)
        el.position, el.color = q, (*c, 1)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 170, 3
    mx.blend_type, mx.inputs[0].default_value = "MULTIPLY", 0.45
    ln(rp.outputs[0], mx.inputs[1]), ln(no.outputs["Fac"], mx.inputs[2]), ln(mx.outputs[0], p.inputs["Base Color"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.5, 0.004
    ln(no.outputs["Fac"], bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    return m


# ---------------------------------------------------------------- small helpers
def along(a, b, up=(0, 0, 1)):
    """+Z runs from a to b."""
    a, b = V3(a), V3(b)
    return tr(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()


def blades(name, spots, m, par, w=0.0016, seed=1):
    """Straws: spots are (place, direction, length, bend)."""
    r, bm = random.Random(seed), bmesh.new()
    for p, d, L, b in spots:
        p, d = V3(p), V3(d).normalized()
        s = d.cross(V3((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized()
        q = d.cross(s)
        c1, c2 = p + d * L * 0.5 + q * b * 0.35, p + d * L + q * b
        ww = w * r.uniform(0.7, 1.3)
        v = [bm.verts.new(x) for x in (p - s * ww, p + s * ww, c1 - s * ww, c1 + s * ww, c2 - s * ww * 0.5, c2 + s * ww * 0.5)]
        bm.faces.new((v[0], v[1], v[3], v[2])), bm.faces.new((v[2], v[3], v[5], v[4]))
    return D.obj(name, bm, m, par, shade=False)


def stick_(name, pts, r, m, par, seed=0.0, n=12):
    """A worn pole through these points; r: one radius or one per point."""
    P = [V3(p) for p in pts]
    R = [r] * len(P) if isinstance(r, (int, float)) else list(r)
    rows = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        a = d.cross(V3((0.31, 0.9, 0.2))).normalized()
        b = d.cross(a)
        rows.append([tuple(p + (a * C(2 * PI * k / n) + b * S(2 * PI * k / n)) * R[i] * (1 + 0.07 * noise.noise((k * 0.9, i * 1.3, seed)))) for k in range(n)])
    return D.loft(name, rows, m, par, cap=True)


def bind(name, at, axis, r, m, par, turns=5, w=0.006):
    """Rope wound round a joint."""
    q = V3(axis).normalized()
    a = q.cross(V3((0.3, 0.7, 0.2))).normalized()
    b = q.cross(a)
    P = [V3(at) + q * w * 1.75 * (t / 20 - turns / 2) + (a * C(2 * PI * t / 20) + b * S(2 * PI * t / 20)) * (r + w * 0.7) for t in range(20 * turns + 1)]
    return _wire(name, P, w, m, par)


def _wire(name, P, w, m, par):
    """A round line through exactly these points."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", w, 2, True
    s = cu.splines.new("POLY")
    s.points.add(len(P) - 1)
    for q, p in zip(s.points, P):
        q.co = (*p, 1)
    s.use_smooth = True
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu)
    o.parent = par
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- the head
PROF = ((-0.150, 0.066), (-0.142, 0.082), (-0.110, 0.118), (-0.060, 0.152), (-0.010, 0.166), (0.040, 0.161), (0.080, 0.139), (0.108, 0.113), (0.124, 0.103), (0.140, 0.106), (0.156, 0.121), (0.164, 0.124))
CRACK = -0.044


def rad(z):
    z0, r0 = zip(*PROF)
    zz = np.linspace(z0[0], z0[-1], 400)
    r = np.interp(zz, z0, r0)
    r = np.convolve(np.pad(r, 14, "edge"), np.ones(29) / 29, "valid")
    return np.interp(z, zz, r)


def crack(a):
    """The line where the pot broke in two, as a height for every angle (0 = front). In front the shards look like teeth."""
    k = np.exp(-(a / 0.95) ** 4)
    tri = lambda x: 2 * np.abs(x - np.floor(x + 0.5)) * 2 - 1    # noqa: E731
    return CRACK + 0.012 * k * (a / 0.9) ** 2 + k * (0.0135 * tri(a * 3.1 + 0.18) + 0.0060 * tri(a * 7.3 + 0.4)) + (1 - k) * 0.007 * np.sin(5 * a + 1)


def eyes_(a, z):
    """Where the pot has two holes: slanted chips, not circles."""
    out = np.zeros(a.shape, bool)
    for s, dz, w, h, sl in ((-1, 0.000, 0.034, 0.021, 0.36), (1, 0.004, 0.030, 0.025, -0.26)):
        x, y = a * 0.158 - s * 0.060, z - 0.034 - dz
        y = y - x * sl
        q = np.abs(x / w) ** 1.6 + np.abs(y / (h * (1 + 0.35 * np.sin(x * 160 + s)))) ** 1.5
        out |= q < 1
    return out


def shard(name, lo, hi, m, par, rows=96, n=560, holes=False, th=0.011):
    """A part of the pot between two heights (functions of the angle), with thickness."""
    a = np.linspace(-PI, PI, n, endpoint=False)
    v = np.linspace(0, 1, rows)[:, None]
    z = lo(a)[None] * (1 - v) + hi(a)[None] * v
    r = rad(z) * (1 + 0.012 * np.sin(2 * a + 1)[None] + 0.006 * np.sin(5 * a + z * 30))
    P = np.stack([r * np.sin(a)[None], -r * np.cos(a)[None], z], -1)
    r2 = r - th
    P2 = np.stack([r2 * np.sin(a)[None], -r2 * np.cos(a)[None], z], -1)
    N_ = rows * n
    i = np.arange(N_).reshape(rows, n)
    f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1)
    keep = np.ones(f.shape[:2], bool)
    if holes:
        am = a[None] + PI / n
        zm = (z[:-1] + z[1:]) / 2
        keep = ~eyes_(np.broadcast_to(am, zm.shape), zm)
    f1 = f[keep]
    f2 = f1[:, ::-1] + N_
    cnt = {}
    for q in f1.tolist():                                       # the broken edge itself
        for x, y in zip(q, q[1:] + q[:1]):
            cnt[(x, y)] = 1
    rim = [(y, x, x + N_, y + N_) for x, y in cnt if (y, x) not in cnt]
    o = E.solid(name, np.concatenate([P.reshape(-1, 3), P2.reshape(-1, 3)]), f1.tolist() + f2.tolist() + rim, m["pot"], par)
    o.data.materials.append(m["poti"])
    mi = np.zeros(len(o.data.polygons), int)
    mi[len(f1):] = 1
    o.data.polygons.foreach_set("material_index", mi.tolist())
    sm = np.ones(len(o.data.polygons), bool)
    sm[2 * len(f1):] = False
    o.data.polygons.foreach_set("use_smooth", sm.tolist())
    return o


# ---------------------------------------------------------------- the kratt
def two(a, c, l1, l2, hint):
    """The joint between a and c."""
    a, c = V3(a), V3(c)
    d = c - a
    L = min(d.length, (l1 + l2) * 0.9995)
    e = d.normalized()
    x = (L * L + l1 * l1 - l2 * l2) / (2 * L)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    p = V3(hint) - e * V3(hint).dot(e)
    return a + e * x + p.normalized() * h, a + e * L


class Kratt:
    """Faces -Y in its own frame; its own right hand (the rake) is at -X. pose(M, ...); hands: None or ((x, y, z), forward, palm) in the world; feet the same way, places only."""
    HZ, SH, SX, L1, L2, G1, G2 = 0.90, 0.565, 0.270, 0.455, 0.430, 0.455, 0.440

    def __init__(self, m, name="kr"):
        self.m, r = m, H.empty(name)
        self.root, self.burnt = r, False
        rng = random.Random(8)
        t = self.t = H.empty(name + "_t", r)
        # the barrel
        prof = lambda z: 0.150 + 0.052 * (1 - ((z - 0.285) / 0.285) ** 2)    # noqa: E731
        for k in range(15):
            a0, a1 = 2 * PI * k / 15 + 0.010, 2 * PI * (k + 1) / 15 - 0.010
            zz = np.linspace(0.0, 0.57 + rng.uniform(-0.012, 0.012), 14)
            sk = 0.0 if k not in (3, 9) else 0.012
            rows = [[((prof(z) + sk + 0.004 * noise.noise((k * 3.0, z * 6, q))) * C(a), (prof(z) + sk) * S(a) * 0.92, z) for q, (a, dr) in enumerate([(a0 + (a1 - a0) * w, 0) for w in (0, 0.25, 0.5, 0.75, 1)])] + [((prof(z) - 0.018) * C(a), (prof(z) - 0.018) * S(a) * 0.92, z) for a in (a1, a0)] for z in zz]
            D.loft(name + "_st", rows, m["stave"], t, cap=True)
        for z in (0.075, 0.150, 0.430, 0.505):
            D.loft(name + "_ho", [[((prof(z + dz) + d) * C(a), (prof(z + dz) + d) * S(a) * 0.92, z + dz) for a in [2 * PI * i / 60 for i in range(60)]] for dz, d in ((-0.013, 0.001), (-0.012, 0.007), (0.012, 0.007), (0.013, 0.001))], m["hoop"], t, cap=False)
        bx(name + "_hip", (0, 0, 0.004), (0.33, 0.075, 0.070), m["greyw"], t, 0.012)
        # the yoke for the milk pails is its shoulders
        Y = [((x, 0.012 + 0.030 * (x / 0.33) ** 2, 0.612 + 0.022 * C(x * 5) - 0.045 * (abs(x) / 0.33) ** 2), 0.030 - 0.010 * (abs(x) / 0.33) ** 2) for x in np.linspace(-0.33, 0.33, 15)]
        stick_(name + "_yo", [p for p, _ in Y], [q for _, q in Y], m["haft"], t, 2.0, 14)
        stick_(name + "_ne", [(0, 0.006, 0.45), (0.003, 0.004, 0.62), (0.0, 0.0, 0.80)], 0.021, m["haft"], t, 4.0)
        bind(name + "_ro", (0, 0.010, 0.632), (1, 0, 0.0), 0.036, m["rope_"], t, 5), bind(name + "_ro", (0.001, 0.005, 0.690), (0, 0, 1), 0.024, m["rope_"], t, 4)
        # what it is stuffed with
        sp = []
        for _ in range(620):                                    # out of the top
            a, q = rng.uniform(0, 2 * PI), 0.150 * math.sqrt(rng.random())
            sp.append(((q * C(a), q * S(a) * 0.9, 0.52), (C(a) * rng.uniform(0.1, 1.2) + rng.gauss(0, 0.3), S(a) * rng.uniform(0.1, 1.2) + rng.gauss(0, 0.3), rng.uniform(0.25, 1.1)), rng.uniform(0.10, 0.23), rng.uniform(-0.06, 0.06)))
        for a, z in ((2 * PI * 3.0 / 15, 0.33), (2 * PI * 9.6 / 15, 0.24), (2 * PI * 11.0 / 15, 0.40)):     # and between the staves
            for _ in range(46):
                zz = z + rng.uniform(-0.09, 0.09)
                q = prof(zz) - 0.008
                sp.append(((q * C(a), q * S(a) * 0.92, zz), (C(a) + rng.gauss(0, 0.4), S(a) + rng.gauss(0, 0.4), rng.gauss(-0.35, 0.4)), rng.uniform(0.04, 0.13), rng.uniform(-0.05, 0.05)))
        for _ in range(200):                                    # a skirt of straw under the hoops
            a = rng.uniform(0, 2 * PI)
            sp.append(((0.140 * C(a), 0.128 * S(a), 0.03), (C(a) * 0.35 + rng.gauss(0, 0.15), S(a) * 0.35 + rng.gauss(0, 0.15), -1), rng.uniform(0.06, 0.20), rng.uniform(-0.04, 0.04)))
        blades(name + "_sw", sp, m["straw"], t, 0.0021, 5)
        # the head: the lower half of the pot stays on the neck, the upper half opens like a lid
        h = self.h = H.empty(name + "_h", r)
        self.low = shard(name + "_lo", lambda a: np.full_like(a, PROF[0][0]), crack, m, h)
        lathe(name + "_bt", [(0.0001, -0.150), (0.066, -0.150), (0.064, -0.139), (0.0001, -0.139)], m["pot"], h, n=48)
        e = self.lid = H.empty(name + "_li", h, (0, 0.150, CRACK))
        o = H.empty(name + "_lo2", e, (0, -0.150, -CRACK))
        shard(name + "_up", crack, lambda a: np.full_like(a, PROF[-1][0]), m, o, 150, 720, True)
        for s in (-1, 1):                                       # its handles are its ears
            _wire(name + "_ea", [V3((s * (0.126 + 0.052 * S(q * PI) + 0.026 * (1 - q)), 0.004, 0.036 + 0.078 * q)) for q in np.linspace(-0.05, 1.05, 24)], 0.0125, m["pot"], o)
        # the broom that is its hair
        hr = []
        for _ in range(820):
            a, q = rng.uniform(0, 2 * PI), 0.086 * math.sqrt(rng.random())
            hr.append(((q * C(a) * 0.9, 0.012 + q * S(a) * 0.9, 0.125), (C(a) * q / 0.086 * 0.62 + rng.gauss(0, 0.07), S(a) * q / 0.086 * 0.62 + rng.gauss(0, 0.07) + 0.10, 1.0), rng.uniform(0.20, 0.43), rng.uniform(-0.05, 0.05)))
        self.br = H.empty(name + "_br", o)
        self.hair = blades(name + "_ha", hr, m["twig"], self.br, 0.0024, 6)
        bind(name + "_hb", (0, 0.014, 0.178), (0, 0.06, 1), 0.066, m["rope_"], self.br, 3, 0.0075)
        # the coals
        bm = bmesh.new()
        for k in range(15):
            a, q = k * 2.4, 0.088 * math.sqrt((k + 0.5) / 15)
            c = V3((q * C(a), q * S(a) - 0.010, -0.092 + 0.060 * (1 - q / 0.1) + rng.uniform(-0.008, 0.008)))
            me = D.rock_mesh(rng, m["coal"], 0.7)
            bm2 = bmesh.new()
            bm2.from_mesh(me)
            big = max(v.co.length for v in bm2.verts)
            bmesh.ops.transform(bm2, matrix=tr(c) @ rot(k * 1.3, 4, "Z") @ Matrix.Scale(rng.uniform(0.026, 0.036) / big, 4), verts=bm2.verts)
            t2 = bpy.data.meshes.new("t")
            bm2.to_mesh(t2)
            bm.from_mesh(t2)
        self.coals = D.obj(name + "_co", bm, m["coal"], h, shade=True)
        self.li = BZ.lamp(name + "_l", "POINT", (1.0, 0.26, 0.055), 0.0, 0.03)
        self.gl = [HU.halo(f"{name}_g{k}", (1.0, 0.20, 0.035)) for k in range(3)]
        # arms and legs: flails, tied with leather
        self.a, self.l = [], []
        for i, s in enumerate((-1, 1)):
            u, f, w = (H.empty(f"{name}_{q}{i}", r) for q in "ufw")
            stick_(name + "_a1", [(0, 0, -0.02), (0.004, 0, 0.23), (0, 0, self.L1 + 0.02)], (0.0215, 0.0190, 0.0225), m["haft"], u, 9.0 + i)
            stick_(name + "_a2", [(0, 0, -0.01), (0.003, 0.002, 0.2), (0, 0, self.L2 + 0.05)], (0.0225, 0.0185, 0.0165), m["haft"], f, 11.0 + i)
            for par, z in ((u, 0.035), (u, self.L1 - 0.035), (f, 0.035)):
                bind(name + "_jo", (0, 0, z), (0, 0, 1), 0.0225, m["leather"], par, 4, 0.0055)
            D.tube(name + "_jl", [V3((0.022, 0, self.L1 - 0.03)), V3((0.026, 0, self.L1 + 0.012)), V3((0.010, 0, self.L1 + 0.030)), V3((-0.022, 0, self.L1 + 0.008)), V3((-0.022, 0, self.L1 - 0.03))], 0.0065, m["leather"], u)
            if s < 0:                                           # its right arm ends in whatever the work asks for
                self.tools = dict(rake=H.empty(name + "_rk", w), axe=H.empty(name + "_ax", w), spade=H.empty(name + "_sp", w))
                q_ = self.tools["axe"]
                stick_(name + "_x1", [(0, 0, -0.05), (0, 0.004, 0.25), (0, 0, 0.56)], 0.0165, m["haft"], q_, 21.0)
                D.loft(name + "_x2", [[(x * (0.017 - 0.0165 * u), -0.030 - 0.165 * u, 0.500 + z * (0.034 + 0.052 * u * u) - 0.020 * u) for x, z in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for u in (0, 0.25, 0.5, 0.8, 1.0)], m["blade"], q_, cap=True)
                bx(name + "_x3", (0, 0.006, 0.500), (0.040, 0.078, 0.066), m["blade"], q_, 0.006)
                q_ = self.tools["spade"]
                stick_(name + "_s1", [(0, 0, -0.05), (0, 0.004, 0.22), (0, 0, 0.44)], 0.0165, m["haft"], q_, 23.0)
                D.loft(name + "_s2", [[(x * 0.155 * (0.86 + 0.14 * min(1, u * 5)), d_ + 0.030 * (abs(x) ** 2) * -1 - 0.05 * u * u, 0.36 + 0.40 * u) for x, d_ in ((-1, 0), (-0.6, 0), (0, 0), (0.6, 0), (1, 0), (1, 0.016), (0.6, 0.016), (0, 0.016), (-0.6, 0.016), (-1, 0.016))] for u in np.linspace(0, 1, 9)], m["stave"], q_, cap=True)
                for q_ in ("axe", "spade"):
                    bind(name + "_tb", (0, 0, 0.0), (0, 0, 1), 0.0215, m["rope_"], self.tools[q_], 5)
                w_, w = w, self.tools["rake"]
                stick_(name + "_k1", [(0, 0, 0), (0, 0, 0.20)], 0.0165, m["haft"], w, 3.0)
                for q in (-1, 1):
                    stick_(name + "_k3", [(q * 0.006, 0, 0.06), (q * 0.075, 0, 0.19)], 0.0070, m["haft"], w, 5.0, 8)
                bx(name + "_k2", (0, 0, 0.205), (0.345, 0.026, 0.034), m["haft"], w, 0.007)
                for q in range(8):
                    x = -0.150 + 0.0429 * q
                    stick_(name + "_kt", [(x, 0.004, 0.205), (x + 0.002, -0.050, 0.207), (x, -0.098 + 0.012 * (q == 5), 0.213)], (0.0085, 0.0072, 0.0030), m["haft"], w, q, 8)
                w = w_
            else:                                               # the hay fork: one forked branch, peeled
                for x, y in ((-0.066, 0.0), (0.0, 0.0), (0.066, 0.0)):
                    stick_(name + "_ft", [(x * 0.05, 0, 0.00), (x * 0.50, -0.004, 0.070), (x * 0.98, -0.010, 0.140), (x * 1.05, -0.026, 0.235), (x * 0.96, -0.056, 0.325)], (0.0165, 0.0135, 0.0115, 0.0092, 0.0036), m["haft"], w, x * 30)
                bind(name + "_fb", (0, 0, 0.012), (0, 0, 1), 0.0215, m["rope_"], w, 4)
            self.a.append((u, f, w))
            u, f, w = (H.empty(f"{name}_l{q}{i}", r) for q in "ufw")
            stick_(name + "_l1", [(0, 0, -0.02), (0.003, 0.003, 0.22), (0, 0, self.G1 + 0.02)], (0.0285, 0.0250, 0.0265), m["greyw"], u, 13.0 + i)
            stick_(name + "_l2", [(0, 0, -0.01), (-0.003, 0, 0.2), (0, 0, self.G2 + 0.02)], (0.0265, 0.0235, 0.0225), m["greyw"], f, 15.0 + i)
            for par, z in ((u, 0.03), (u, self.G1 - 0.035), (f, 0.035)):
                bind(name + "_jo", (0, 0, z), (0, 0, 1), 0.0280, m["leather"], par, 4, 0.0060)
            # a wooden shoe; the origin is the ankle, 0.085 above the ground
            rows = []
            for y, hw, z0, z1 in ((0.090, 0.020, -0.060, -0.020), (0.080, 0.040, -0.078, 0.000), (0.040, 0.050, -0.083, 0.012), (-0.010, 0.050, -0.080, 0.006), (-0.070, 0.055, -0.083, -0.010), (-0.120, 0.054, -0.084, -0.022), (-0.160, 0.044, -0.078, -0.026), (-0.188, 0.026, -0.062, -0.022), (-0.206, 0.007, -0.034, -0.014)):
                cz, hh = (z0 + z1) / 2, (z1 - z0) / 2
                rows.append([(hw * math.copysign(abs(C(q)) ** 0.75, C(q)), y, cz + hh * math.copysign(abs(S(q)) ** 0.75, S(q))) for q in [2 * PI * j / 20 for j in range(20)]])
            D.loft(name + "_sh", rows, m["stave"], w, cap=True)
            self.l.append((u, f, w))
        self.fires = QL.Fire(m, 14, bpy.context.scene, 9)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.kit = {k: [o for o in fam(q) if o.type != "EMPTY"] for k, q in self.tools.items()}
        self.own = {o: [q for q in o.data.materials] for o in self.obs}
        self.eye = V3((0, 0, 1.8))
        self.hide()

    def objs(self):
        return self.obs

    def hide(self):
        show(self.obs, False)
        self.li.data.energy = 0.0
        for g in self.gl:
            g((0, 0, -400), (0, 0, 0), 1, 0)
        self.fires.set([], 0.0, (0, 0, 0))

    def char(self, on):
        if on != self.burnt:
            self.burnt = on
            for o, q in self.own.items():
                for k, mt in enumerate(q):
                    o.data.materials[k] = self.m["burnt"].get(mt.name, mt) if on else mt

    def sh(self, i):
        return self.T @ V3(((-1, 1)[i] * self.SX, 0.02, self.SH))

    def pose(self, M, cam=(0, 0, 0), crouch=0.0, lean=0.0, side=0.0, twist=0.0, head=(0.0, 0.0, 0.0), jaw=0.0, hands=(None, None), hint=None, feet=None, step=None, stride=0.26, lift=0.13, coal=1.0, glow=1.0, sway=0.0, light=1.0, tool="rake", pot=0.0, broom=0.0, rake=0.0):
        """head: yaw (+ to its left), nod (+ down), tilt. step: phase of the walk in turns, None when it stands. coal: how bright; glow: the air round it.
        pot, broom, rake: how far they still are above their places while it is being built."""
        show(self.obs, True)
        for k, q in self.kit.items():
            show(q, k == tool)
        M = M.copy()
        bob = 0.0 if step is None else 0.030 * abs(S(2 * PI * step))
        T = self.T = M @ tr((sway, 0, self.HZ - crouch - 0.02 + bob)) @ rot(twist, 4, "Z") @ rot(side, 4, "Y") @ rot(lean, 4, "X")
        self.root.matrix_world = Matrix()
        self.t.matrix_local = T
        hm = T @ tr((0, 0.0, 0.800)) @ rot(-lean * 0.75, 4, "X") @ rot(head[0], 4, "Z") @ rot(head[1], 4, "X") @ rot(head[2], 4, "Y") @ tr((0, -0.010, 0.145 + pot))
        self.head = hm
        self.h.matrix_local = hm
        self.br.matrix_local = tr((0, 0, broom))
        self.tools["rake"].matrix_local = tr((0, 0, rake))
        self.lid.matrix_local = tr((0, 0.150, CRACK)) @ rot(-0.42 * jaw, 4, "X")
        self.eye = hm @ V3((0, -0.155, 0.036))
        Mr = M.to_3x3()
        for i, s in enumerate((-1, 1)):
            u, f, w = self.a[i]
            a = self.sh(i)
            if hands[i] is None:
                sw = 0.0 if step is None else 0.30 * S(2 * PI * step + (PI if i else 0))
                c = a + Mr @ V3((s * 0.075, -0.10 - sw, -0.84 + 0.10 * abs(sw)))
                F, N_ = Mr @ V3((0, -0.18 - 0.6 * sw, -1)), Mr @ V3((0, -1, 0.18))
            else:
                c, F, N_ = (V3(q) for q in hands[i])
            hi = V3(hint[i]) if hint else Mr @ V3((s * 0.75, 0.75, -0.2))
            k, c = two(a, c, self.L1, self.L2, hi)
            u.matrix_local, f.matrix_local = along(a, k), along(k, c)
            F = F.normalized()
            y = -(N_ - F * N_.dot(F)).normalized()
            x = y.cross(F)
            w.matrix_local = Matrix((x, y, F)).transposed().to_4x4()
            w.matrix_local = tr(c) @ Matrix((x, y, F)).transposed().to_4x4()
            u, f, w = self.l[i]
            a = T @ V3((s * 0.105, 0, 0.0))
            tip = 0.0
            if feet:
                g = V3(feet[i])
                p = V3((g.x, g.y, g.z + 0.085))
            else:
                q = 0.0 if step is None else 2 * PI * step + (0 if i else PI)
                dy, dz = (0.0, 0.0) if step is None else (-stride * C(q), lift * max(0.0, S(q)))
                tip = 0.0 if step is None else 0.45 * max(0.0, S(q)) * (1 if C(q) < 0 else -0.6)
                p = M @ V3((s * 0.125, dy + (0.03 if i else -0.02) * (step is None), 0.085 + dz))
            k, p = two(a, p, self.G1, self.G2, Mr @ V3((s * 0.25, -1, 0)))
            u.matrix_local, f.matrix_local = along(a, k), along(k, p)
            w.matrix_local = tr(p) @ Mr.to_4x4() @ rot(tip, 4, "X") @ rot(s * 0.16, 4, "Z")
        co = hm @ V3((0, -0.030, -0.010))
        self.li.location, self.li.data.energy = co, 1.5 * coal * light
        self.m["coalk"].inputs["Emission Strength"].default_value = 2.6 * coal
        cam = V3(cam)
        for g, p, r, k in ((self.gl[0], (-0.060, -0.185, 0.034), 0.070, 0.10), (self.gl[1], (0.060, -0.185, 0.038), 0.070, 0.10), (self.gl[2], (0, -0.200, CRACK + 0.02 * jaw), 0.140, 0.03 + 0.20 * jaw)):
            p = hm @ V3(p)
            fr = max(0.0, (hm.to_3x3() @ V3((0, -1, 0))).normalized().dot((cam - p).normalized()))
            g(tuple(p), tuple(cam), r, k * coal * glow * ease(fr, 0.10, 0.65))

    def burn(self, t, cam, k, trail=None, body=True, power=60.0):
        """k 0..1: how much of it is on fire. trail: places behind it where the flames hang."""
        if k <= 0:
            return self.fires.set([], t, cam)
        T, hm = self.T, self.head
        P = [(hm @ V3((0.0, 0.03, 0.16)), 1.7), (T @ V3((0.05, 0.02, 0.50)), 1.8), (T @ V3((-0.10, 0.0, 0.42)), 1.5), (T @ V3((0.0, 0.05, 0.12)), 1.6), (self.sh(0), 1.0), (self.sh(1), 1.0)]
        P = [(V3(q), 1.75 * 0.86 ** j) for j, q in enumerate(trail or [])] + (P if body else [])
        self.fires.set([(*tuple(p), s * (0.45 + 0.55 * k), 1.0) for p, s in P[:14]], t, cam, power * k, 0.34 * k)


# ---------------------------------------------------------------- my room under the roof
WX, W0, W1 = 0.44, 0.74, 1.70                                   # the window: half its width, its lower and upper edge above the floor
KNEE = 3.30


def roofz(x):
    return RZ - (RZ - EZ) * abs(x) / EX


class Loft:
    """The room sees -Y. The gable wall is y = 0..0.07; the bed stands with its foot towards the window."""

    def __init__(self, m):
        self.m, r = m, H.empty("lf")
        self.root = r
        rng = random.Random(3)
        it = []
        for k in range(27):                                     # floor boards, towards the window
            x = -3.38 + 0.26 * k
            it.append((tr((x, 2.42, LF - 0.025)), (0.252, 5.4, 0.05)))
        BI.slabs("lf_fl", it, m["boardi"], r, 0.004, 1)
        for y, nm in ((0.035, "g"), (5.0, "b")):                # the gable and the back wall: upright boards with a strip over each gap
            pl, st = [], []
            for k in range(28):
                x = -3.51 + 0.26 * k
                top = roofz(abs(x) - 0.13) - LF
                for a, b in (((0, W0), (W1, top)) if nm == "g" and abs(x) < WX + 0.13 else ((0, top),)):
                    pl.append((tr((x, y, LF + (a + b) / 2)), (0.256, 0.06, b - a)))
                    if abs(x + 0.13) > WX or b - a < 3 or nm == "b":
                        st.append((tr((x + 0.13, y + (0.040 if nm == "g" else -0.040), LF + (a + b) / 2)), (0.052, 0.022, b - a)))
            BI.slabs("lf_" + nm, pl, m["boardi"], r, 0.003, 2), BI.slabs("lf_s" + nm, st, m["boardg"], r, 0.002, 3)
        fr = [((-WX - 0.045, 0.045, (W0 + W1) / 2), (0.10, 0.13, W1 - W0 + 0.19)), ((WX + 0.045, 0.045, (W0 + W1) / 2), (0.10, 0.13, W1 - W0 + 0.19)), ((0, 0.045, W1 + 0.05), (2 * WX + 0.19, 0.13, 0.10)), ((0, 0.075, W0 - 0.035), (2 * WX + 0.30, 0.24, 0.07))]
        for c, s in fr:
            bx("lf_wf", (c[0], c[1], LF + c[2]), s, m["greyw"], r, 0.010)
        it, rf = [], []
        for s in (-1, 1):                                       # rafters and the boards on them
            a = math.atan2(RZ - EZ, EX)
            L = math.hypot(EX, RZ - EZ)
            q = tr((s * EX / 2, 0, (RZ + EZ) / 2)) @ rot(s * a, 4, "Y")
            for y in (0.42, 1.52, 2.62, 3.72, 4.82):
                rf.append((q @ tr((0, y, -0.075)), (L, 0.12, 0.15)))
            for k in range(19):
                it.append((q @ tr((-L / 2 + 0.15 + 0.30 * k, 2.4, 0.015)), (0.296, 5.6, 0.03)))
        BI.slabs("lf_rb", it, m["boardg"], r, 0.004, 4), BI.slabs("lf_ra", rf, m["logh"], r, 0.006, 5)
        for y in (1.52, 3.72):                                  # tie beams, above its head
            z = LF + 2.62
            x = (RZ - z) * EX / (RZ - EZ)
            bx("lf_tb", (0, y, z), (2 * x, 0.12, 0.14), m["logh"], r, 0.015)
        # two leaves; each turns on its own hinge into the room
        self.leaf = []
        for s in (-1, 1):
            q = H.empty(f"lf_h{s}", r, (s * WX, 0.045, LF))
            h, w = W1 - W0, WX + 0.001
            for c, z in (((-s * 0.020, 0, (W0 + W1) / 2), (0.040, 0.036, h)), ((-s * (w - 0.020), 0, (W0 + W1) / 2), (0.040, 0.036, h)), ((-s * w / 2, 0, W0 + 0.022), (w, 0.034, 0.044)), ((-s * w / 2, 0, W1 - 0.022), (w, 0.034, 0.044)), ((-s * w / 2, 0, W0 + 0.52), (w, 0.028, 0.026))):
                bx("lf_le", c, z, m["greyw"], q, 0.004)
            for a, b in ((W0 + 0.040, W0 + 0.510), (W0 + 0.530, W1 - 0.040)):
                nx, ny = 26, 34
                o = V.grid("lf_fr", nx, ny, lambda u, v: (-s * (0.036 + (w - 0.072) * u), 0 * u + 0.004, a + (b - a) * v), m["frost"])
                o.parent = q
                at = o.data.attributes.new("rim", "FLOAT", "POINT")
                u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
                e = np.minimum(np.minimum(u, 1 - u) * w, np.minimum(v * 1.25, 1 - v) * (b - a)) / 0.16
                at.data.foreach_set("value", np.clip(e, 0, 1).ravel().astype(np.float32))
            self.leaf.append(q)
        keep = set(bpy.data.objects)
        HO.logwall("lf_xl", (-3.45, -0.02), (3.45, -0.02), 10, m["logh"], m["snowt"], over=0.22, z0=0.0, seed=4)
        for o in set(bpy.data.objects) - keep:
            o.parent = r
        BI.slabs("lf_xb", [(tr((0, -0.03, LF - 0.03)), (7.1, 0.22, 0.17))], m["logh"], r, 0.006, 9)
        for s in (-1, 1):
            a = math.atan2(RZ - EZ, EX)
            L = math.hypot(EX, RZ - EZ)
            q = tr((s * EX / 2, 0, (RZ + EZ) / 2)) @ rot(s * a, 4, "Y")
            BI.slabs("lf_xt", [(q @ tr((s * 0.10, 2.3, 0.17)), (L + 0.5, 5.9, 0.26))], m["thatch"], r, 0.012, 7)
            BI.slabs("lf_xs", [(q @ tr((s * 0.08, 2.3, 0.36)), (L + 0.40, 5.8, 0.15))], m["snowt"], r, 0.012, 8)
        # the bed
        for x in (-0.60, 0.60):
            bx("lf_bp", (x, 1.42, LF + 0.33), (0.075, 0.075, 0.66), m["greyw"], r, 0.010)
            bx("lf_bs", (x, 2.60, LF + 0.30), (0.045, 2.35, 0.18), m["greyw"], r, 0.008)
        for z in (0.24, 0.42, 0.585):
            bx("lf_bf", (0, 1.42, LF + z), (1.18, 0.034, 0.150), m["greyw"], r, 0.008)
        bump = lambda x, y, x0, y0, h, a, b: h * np.exp(-(((x - x0) / a) ** 2 + ((y - y0) / b) ** 2))    # noqa: E731

        def quilt(u, v):
            x, y = -0.66 + 1.32 * u, 1.50 + 2.4 * v
            z = 0.500 + 0.055 * (1 - np.abs(x / 0.60) ** 4).clip(-0.2, 1)
            z = z + bump(x, y, -0.105, 1.66, 0.150, 0.095, 0.10) + bump(x, y, 0.120, 1.69, 0.140, 0.095, 0.11)
            for s in (-1, 1):
                z = z + 0.085 * np.exp(-((x - s * 0.115) / 0.105) ** 2) * (1 / (1 + np.exp(-(y - 1.70) / 0.05)))
            z = z + 0.010 * V.nz(x, y, 6.0, 3.0) + 0.006 * V.nz(x, y, 17.0, 8.0) - 0.30 * np.clip((np.abs(x) - 0.56) / 0.10, 0, 1) ** 1.3 - 0.16 * np.clip((1.56 - y) / 0.06, 0, 1)
            return x, y, LF + z
        o = V.grid("lf_q", 110, 190, quilt, m["blanket"])
        o.parent = r
        at = o.data.attributes.new("band", "FLOAT_VECTOR", "POINT")
        u, v = np.meshgrid(np.linspace(0, 1, 110), np.linspace(0, 1, 190))
        at.data.foreach_set("vector", np.stack([v * 2.4 / 0.62, u, 0 * u], -1).reshape(-1).astype(np.float32))
        bx("lf_ms", (0, 2.62, LF + 0.38), (1.14, 2.36, 0.18), m["sheet_"], r, 0.03)
        # the stool by the bed
        lathe("lf_st", [(0.0001, 0.452), (0.165, 0.452), (0.172, 0.444), (0.172, 0.424), (0.0001, 0.420)], m["greyw"], r, (0.93, 2.55, LF), n=40)
        for k in range(3):
            a = 2 * PI * k / 3 + 0.4
            stick_("lf_sl", [(0.93 + 0.10 * C(a), 2.55 + 0.10 * S(a), LF + 0.43), (0.93 + 0.17 * C(a), 2.55 + 0.17 * S(a), LF)], 0.017, m["greyw"], r, k)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.set()

    def set(self, left=0.0, right=0.0, on=True):
        """How far the two leaves are open (radians); left is the one at -X."""
        show(self.obs, on)
        self.leaf[0].rotation_euler = (0, 0, left)
        self.leaf[1].rotation_euler = (0, 0, -right)


class Cup:
    """A tin cup; the water in it is ice. Origin: under its bottom."""

    def __init__(self, m):
        r = self.root = H.empty("cu")
        lathe("cu_b", [(0.0001, 0.0), (0.036, 0.0), (0.040, 0.004), (0.043, 0.080), (0.0445, 0.082), (0.0445, 0.085), (0.0415, 0.085), (0.0405, 0.080), (0.0375, 0.006), (0.0001, 0.004)], m["tinm"], r, n=56)
        _wire("cu_h", [V3((0.041 + 0.030 * S(q * PI), 0, 0.018 + 0.050 * q)) for q in np.linspace(0, 1, 20)], 0.0032, m["tinm"], r)
        n = 48
        rows = [[((q * 0.0395) * C(a), (q * 0.0395) * S(a), 0.066 + 0.010 * math.exp(-(q / 0.55) ** 2) + 0.0016 * noise.noise((q * C(a) * 4, q * S(a) * 4, 1))) for a in [2 * PI * i / n for i in range(n)]] for q in (1.0, 0.85, 0.65, 0.45, 0.25, 0.10, 0.01)]
        D.loft("cu_i", rows, m["icec"], r, cap=False)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None):
        show(self.obs, M is not None)
        self.root.matrix_world = M if M is not None else FAR


# ---------------------------------------------------------------- the yard and what stands round it
SZ = 0.30                                                       # how deep the snow lies
YX, YA, YB = 3.3, -2.4, -13.0                                   # the yard that gets shovelled: half width, near and far edge
BX, BY, BW, BH = 1.35, -14.2, 5.4, 2.45                         # the barn: left corner, its front, width, height of the walls


def swell(x, y):
    """The snow outside the yard."""
    far = np.clip((np.hypot(x, y + 7) - 9) / 30, 0, 1)
    return SZ + 0.05 * np.sin(0.7 * x + 1) * np.cos(0.55 * y) + far * (0.9 * np.sin(0.11 * x + 2) * np.cos(0.09 * y) + 0.5 * np.sin(0.23 * x) + 0.3)


class Yard:
    """set(snow: True as it fell | False shovelled to the ground, forest, pile ("small"|"big"|None), full: barn stuffed, doors)."""

    def __init__(self, m, rng):
        self.m = m
        self.g = {}
        now = lambda: set(bpy.data.objects)    # noqa: E731

        def grp(name, fn):
            a = now()
            fn()
            self.g[name] = [o for o in now() - a if o.type != "EMPTY"]
        # ---- snow and earth
        def snow_(name, hole):
            xs = np.concatenate([np.linspace(-190, -26, 40), np.linspace(-25, 25, 150), np.linspace(26, 190, 40)])
            ys = np.concatenate([np.linspace(-0.02, -30, 110), np.linspace(-31, -330, 60)])
            if hole:                                            # the edges of the cut fall exactly on grid lines
                xs = np.sort(np.concatenate([xs, [-YX - 0.004, -YX, YX, YX + 0.004]]))
                ys = np.sort(np.concatenate([ys, [YB - 0.004, YB, YA, YA + 0.004]]))[::-1]
            X, Y = np.meshgrid(xs, ys)
            Z = swell(X, Y) + 0.020 * V.nz(X.ravel(), Y.ravel(), 1.3, 2.0).reshape(X.shape) + 0.010 * V.nz(X.ravel(), Y.ravel(), 4.0, 5.0).reshape(X.shape)
            if hole:
                Z = np.where((np.abs(X) <= YX) & (Y <= YA) & (Y >= YB), 0.0 + 0.010 * V.nz(X.ravel(), Y.ravel(), 6.0, 9.0).reshape(X.shape), Z)
            ny, nx = X.shape
            i = np.arange(nx * ny).reshape(ny, nx)
            f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
            o = E.solid(name, np.stack([X, Y, Z], -1).reshape(-1, 3), f.tolist(), m["snowg"], None, True)
            if hole:
                o.data.materials.append(m["earth"])
                q = np.stack([X, Y], -1).reshape(-1, 2)[f].mean(1)
                o.data.polygons.foreach_set("material_index", ((np.abs(q[:, 0]) < YX) & (q[:, 1] < YA) & (q[:, 1] > YB)).astype(int).tolist())
        grp("snow", lambda: snow_("ya_s", False))

        def cleared():
            snow_("ya_c", True)
            it, r = [], random.Random(4)                        # and the snow itself, stacked like bricks
            for s in (-1, 1):
                for j in range(3):
                    n = 21 - (j % 2)
                    for k in range(n):
                        y = YA - 0.30 - 0.52 * k - 0.26 * (j % 2)
                        it.append((tr((s * (YX + 0.42), y, SZ + 0.25 + 0.50 * j)) @ rot(r.uniform(-0.015, 0.015), 4, "Z"), (0.50, 0.505, 0.49)))
            BI.slabs("ya_b", it, m["snowc"], None, 0.010, 4)
            it = []                                             # combed with the rake: straight lines
            for k in range(int(2 * YX / 0.165) - 1):
                x = -YX + 0.17 + 0.165 * k
                it.append((tr((x, (YA + YB) / 2, 0.006)), (0.016, YA - YB - 0.4, 0.010)))
            BI.slabs("ya_k", it, m["rime"], None, 0.004, 6)
        grp("cleared", cleared)
        # ---- the forest, and what it leaves of it
        spots = []
        for _ in range(4000):
            y = -rng.uniform(21, 78)
            x = rng.uniform(-1, 1) * (10 + 0.62 * abs(y))
            if all((x - a) ** 2 + (y - b) ** 2 > 2.5 ** 2 for a, b, *_ in spots) and not (BX - 1.5 < x < BX + BW + 1.5 and y > -23):
                spots.append((x, y, float(swell(np.array(x), np.array(y))) - 0.12, rng.uniform(0.72, 1.25), rng.uniform(0, 6)))
            if len(spots) > 420:
                break
        self.spots = spots

        def forest():
            for k in range(3):
                W.scatter(f"ya_t{k}", CN.spruce(rng, m, 11.0 + k, 2.3 + 0.2 * k), spots[k::3])
        grp("forest", forest)

        def stumps():
            for k in range(2):
                r = random.Random(30 + k)
                nn, R0 = 14, 0.27
                ring = lambda z, q: [(q * C(2 * PI * i / nn) * (1 + 0.08 * noise.noise((i, k, 2))), q * S(2 * PI * i / nn), z + (0.05 if z > 0.3 else 0) * S(i * 0.45 + k)) for i in range(nn)]    # noqa: E731, B023
                a = D.loft("ya_su", [ring(-0.1, R0 * 1.5), ring(0.05, R0 * 1.2), ring(0.22, R0), ring(0.46, R0 * 0.97)], m["firew"], None, cap=False)
                b = D.loft("ya_sv", [ring(0.461, R0 * 0.97), ring(0.470, 0.01)], m["firee"], None, cap=False)
                for q, nm in ((a, "u"), (b, "v")):
                    W.scatter(f"ya_s{nm}{k}", q.data, [(x, y, z + 0.05, s, t) for x, y, z, s, t in spots[k::2]])
                    bpy.data.objects.remove(q)
        grp("stumps", stumps)

        def far_():                                             # the far edge of the world: a thin dark line, only while there is a forest
            W.scatter("ya_f", CN.spruce(rng, m, 12.0, 2.6), [(rng.uniform(-150, 150), -rng.uniform(95, 130), 0.2, rng.uniform(0.8, 1.3), rng.uniform(0, 6)) for _ in range(330)])
        grp("far", far_)
        # ---- trees that fall while it works: (root, which way)
        self.fall = []

        def fallers():
            for k, (x, y) in enumerate(((-0.75, -12.95), (-1.9, -16.6), (-5.4, -15.6), (-0.6, -20.2), (-4.0, -19.4), (-8.6, -18.6), (-7.4, -22.5))):
                o = bpy.data.objects.new(f"ya_w{k}", CN.spruce(rng, m, 9.5 + (k * 1.7) % 3, 1.75 if k == 0 else 2.0))
                bpy.context.scene.collection.objects.link(o)
                up = 2.45 if k == 0 else 1.5                     # a bare trunk, so there is something to chop at
                for v in o.data.vertices:
                    v.co.z += up
                nn = 12
                q = D.loft("ya_wt", [[(rr * C(2 * PI * i / nn) * (1 + 0.07 * S(3 * i + k)), rr * S(2 * PI * i / nn), z) for i in range(nn)] for z, rr in ((-0.2, 0.30), (0.10, 0.235), (0.5, 0.20), (up + 1.2, 0.17))], m["bark"] if "bark" in m else m["logh"], o, cap=False)
                q.data.shade_smooth()
                self.fall.append((o, x, y, (PI + 0.35, PI + 0.16, PI + 0.05, PI + 0.10, PI - 0.06, PI + 0.12, PI + 0.02)[k]))
        grp("fallers", fallers)
        # ---- firewood
        def wood(name, rows):
            r = random.Random(5)
            for w_, mat in (("b", "firew"), ("e", "firee")):
                bm = bmesh.new()
                pr = [(0.100, -0.045), (0.060, 0.060), (-0.045, 0.085), (-0.095, 0.000), (-0.030, -0.085)]
                if w_ == "b":
                    q = [[bm.verts.new((x, y, z)) for x, z in pr] for y in (-0.24, 0.24)]
                    for i in range(5):
                        bm.faces.new((q[0][i], q[0][(i + 1) % 5], q[1][(i + 1) % 5], q[1][i]))
                else:
                    for y in (-0.241, 0.241):
                        bm.faces.new([bm.verts.new((x, y, z)) for x, z in pr])
                me = bpy.data.meshes.new(name + w_)
                bm.to_mesh(me)
                me.materials.append(m[mat])
                r.seed(5)
                sp = []
                for x0, x1, y, h in rows:
                    for j in range(int(h / 0.155)):
                        n = int((x1 - x0) / 0.200)
                        for i in range(n):
                            sp.append((x0 + 0.20 * (i + 0.5 * (j % 2)) + r.uniform(-0.02, 0.02), y + r.uniform(-0.03, 0.03), SZ + 0.05 + 0.155 * j + r.uniform(-0.012, 0.012), r.uniform(0.92, 1.12), r.choice((0, PI)) + r.uniform(-0.07, 0.07)))
                W.scatter(name + w_, me, sp)
        grp("small", lambda: wood("ya_p", [(-4.6, -2.6, -12.0, 1.0)]))

        def big():
            wood("ya_q", [(-34, -3.3, -15.2, 4.8), (-40, -5.4, -20.5, 7.6), (7.8, 34, -18.0, 5.0)])
        grp("big", big)
        # ---- the barn
        def barn():
            r = H.empty("bn", None, (0, 0, 0))
            keep = now()
            HO.logwall("bn_f", (BX, BY), (BX + BW, BY), 9, m["logh"], m["snowt"], holes=((1.45, 3.95, 0.0, 2.02),), over=0.25, z0=SZ - 0.05, seed=2)
            HO.logwall("bn_l", (BX, BY - 5), (BX, BY), 9, m["logh"], m["snowt"], over=0.25, z0=SZ - 0.05, seed=9)
            for o in now() - keep:
                o.parent = r
            cx, zr = BX + BW / 2, SZ + BH + 2.1
            pl = []
            for k in range(26):                                 # the gable above the logs
                x = BX - 0.05 + (BW + 0.1) / 26 * (k + 0.5)
                h = 2.1 * (1 - abs(x - cx) / (BW / 2 + 0.35))
                pl.append((tr((x, BY - 0.02, SZ + 1.95 + (h + BH - 2.0) / 2)), ((BW + 0.1) / 26 - 0.004, 0.05, h + BH - 1.9)))
            BI.slabs("bn_g", pl, m["logh"], r, 0.004, 3)
            for s in (-1, 1):
                a, b = (cx, BY + 0.55), (cx + s * (BW / 2 + 0.65), 0)
                KH.thatch("bn_t", (cx, BY + 0.55, zr + 0.10), (cx, BY - 5.5, zr + 0.10), (b[0], BY - 5.5, SZ + BH - 0.45), (b[0], BY + 0.55, SZ + BH - 0.45), m, r, 9, 3 + s, 500)

                def lid(u, v, s=s, b=b):                        # snow on it
                    x = cx + (b[0] - cx) * v * 0.985
                    y = BY + 0.50 - 6.0 * u
                    ed = np.minimum(np.minimum(u, 1 - u) * 14, (1 - v) * 9).clip(0, 1)
                    return x, y, zr + 0.13 + (SZ + BH - 0.45 - zr - 0.10) * v * 0.985 + (0.26 + 0.05 * V.nz(x, y, 1.1, 4.0)) * np.sqrt(ed)
                o = V.grid("bn_s", 60, 40, lid, m["snowt"])
                o.parent = r
            bx("bn_d", (BX + 2.7, BY - 0.75, SZ + 1.0), (3.4, 0.04, 2.3), m["barnd"], r, 0.0)
            for x in (1.40, 4.00):
                bx("bn_p", (BX + x, BY + 0.02, SZ + 1.0), (0.13, 0.30, 2.1), m["logh"], r, 0.012)
            bx("bn_h", (BX + 2.7, BY + 0.02, SZ + 2.10), (2.9, 0.30, 0.18), m["logh"], r, 0.012)
            self.doors = []
            for s in (-1, 1):
                q = H.empty(f"bn_o{s}", r, (BX + 2.7 + s * 1.24, BY + 0.14, SZ))
                BI.slabs("bn_dl", [(tr((-s * (0.125 + 0.247 * k), 0, 1.0)), (0.243, 0.045, 1.96)) for k in range(5)] + [(tr((-s * 0.62, 0.035, z)), (1.20, 0.03, 0.14)) for z in (0.35, 1.60)], m["logh"], q, 0.004, 8)
                self.doors.append(q)
        grp("barn", barn)

        def full():
            r = random.Random(6)
            me = sack_mesh(m)
            sp = []
            for j in range(6):
                for k in range(6):
                    sp.append((BX + 1.66 + 0.415 * k + (0.2 if j % 2 else 0) * (k < 5), BY - 0.10 - 0.09 * j + r.uniform(-0.04, 0.04), SZ + 0.02 + 0.345 * j, 0.62 * r.uniform(0.95, 1.05), r.uniform(-0.3, 0.3)))
            for k in range(17):                                 # and a heap that no longer fits
                a = r.uniform(0, 2 * PI)
                sp.append((BX + 2.7 + 1.55 * C(a), BY + 0.75 + 0.50 * S(a), SZ, 0.62 * r.uniform(0.95, 1.08), r.uniform(-1.2, 1.2)))
            for k in range(6):
                sp.append((BX + 1.75 + 0.40 * k, BY + 0.62 + r.uniform(-0.1, 0.1), SZ + 0.36, 0.62, r.uniform(-1, 1)))
            W.scatter("bn_k", me, sp)
        grp("full", full)
        self.names = list(self.g)
        self.set()

    def set(self, snow=True, forest=True, pile=None, full=False, doors=0.0, falls=None, on=True):
        """falls: None (no loose trees) or a list of 0..1: how far each of the seven has fallen."""
        want = dict(snow=snow, cleared=not snow, forest=forest, stumps=not forest, far=forest, fallers=falls is not None, small=pile == "small", big=pile == "big", barn=True, full=full)
        for k, q in self.g.items():
            show(q, on and want[k])
        self.doors[0].rotation_euler, self.doors[1].rotation_euler = (0, 0, doors), (0, 0, -doors)
        if falls is not None:
            for (o, x, y, d), u in zip(self.fall, falls):
                o.matrix_world = tr((x, y, SZ - 0.1)) @ rot(d, 4, "Z") @ rot(1.50 * u * u, 4, "Y")


def sack_mesh(m, name="r_sackm"):
    """A full sack, about 0.62 wide and 1 high, tied at the top."""
    n = 36
    rows = []
    for z, w, d in ((0.0, 0.20, 0.13), (0.015, 0.27, 0.19), (0.08, 0.315, 0.225), (0.25, 0.325, 0.24), (0.45, 0.305, 0.225), (0.62, 0.255, 0.185), (0.72, 0.170, 0.125), (0.775, 0.075, 0.060), (0.80, 0.055, 0.048), (0.83, 0.080, 0.065), (0.90, 0.135, 0.090), (0.935, 0.150, 0.095)):
        rows.append([(w * C(a) * (1 + (0.05 + 0.10 * (z > 0.65)) * S(7 * a + z * 9)), d * S(a) * (1 + (0.05 + 0.10 * (z > 0.65)) * S(7 * a + z * 9)), z + 0.012 * S(3 * a)) for a in [2 * PI * i / n for i in range(n)]])
    o = D.loft(name, rows, m["sack"], None, cap=True)
    me = o.data
    bpy.data.objects.remove(o)
    return me


def stencil(name, word, m, par, size=0.165):
    """The name of a farm, painted on a sack: the letters follow the round belly."""
    K.text(name, word, size, m["ink_"], (0, 0, 0), (0, 0, 0), None)
    o = next(q for q in bpy.data.objects if q.name.startswith(name) and q.type == "FONT" and q.parent is None)
    o.data.extrude = 0
    dg = bpy.context.evaluated_depsgraph_get()
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    bm = bmesh.new()
    bm.from_mesh(me)
    for _ in range(3):
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.035], cuts=1)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for v in bm.verts:
        x, z = v.co.x, v.co.y + 0.34
        a = x / 0.30                                            # along the belly, then a hair in front of it
        n = 1 + 0.05 * S(7 * (a - PI / 2) + z * 9)
        v.co = V3((0.327 * S(a) * n, -0.2415 * C(a) * n - 0.006, z + 0.012 * S(3 * (a - PI / 2))))
    q = D.obj(name, bm, m["ink_"], par, shade=False)
    q.visible_shadow = False
    return q


class Sacks:
    """The four in front, close enough to read whose they were."""

    def __init__(self, m, at=((-0.63, 0.0, 0.0, "M\u00c4E"), (0.02, -0.07, 0.0, "ORU"), (0.66, 0.03, 0.0, "NIIDU"), (-0.33, 0.50, 0.0, ""), (0.37, 0.52, 0.0, ""), (-0.33, 0.50, 0.66, "SOO"), (0.37, 0.52, 0.66, "KASE"))):
        r = self.root = H.empty("sk")
        me = sack_mesh(m, "r_sackn")
        rng = random.Random(9)
        for k, (x, y, z, w) in enumerate(at):
            q = H.empty(f"sk_{k}", r, (x, y, z))
            q.rotation_euler = (0, 0, rng.uniform(-0.22, 0.22))
            o = bpy.data.objects.new("sk_s", me)
            o.parent = q
            bpy.context.scene.collection.objects.link(o)
            bind("sk_r", (0, 0, 0.80), (0, 0, 1), 0.056, m["rope_"], q, 4, 0.008)
            if w:
                stencil("sk_t", w, m, q)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None):
        show(self.obs, M is not None)
        self.root.matrix_world = M if M is not None else FAR


# ---------------------------------------------------------------- the work it is given
class Ladder:
    """Rails of long loaves, steps of sliced bread. Local frame: it lies along +Z, its steps along X, its front (where one climbs) is -Y."""
    N, STEP, WD = 12, 0.31, 0.27

    def __init__(self, m):
        self.m, r = m, H.empty("ld")
        self.root = r
        rng = random.Random(12)
        self.L = self.N * self.STEP + 0.24
        for s in (-1, 1):                                       # long rye loaves, end to end, scored across
            nl, x = 5, s * self.WD
            Lk = self.L / nl
            for k in range(nl):
                z0 = k * Lk
                rows = []
                for j in range(33):
                    u = j / 32
                    q = (1 - abs(2 * u - 1) ** 5.0) ** 0.5
                    sc = 1 - 0.07 * math.exp(-((((u * 7) % 1) - 0.5) / 0.13) ** 2) * (0.1 < u < 0.9)
                    rows.append([(x + 0.058 * (0.35 + 0.65 * q) * q ** 0.3 * C(a) * sc * (1 + 0.05 * noise.noise((C(a) * 2, u * 9, k + s))), 0.050 * (0.35 + 0.65 * q) * q ** 0.3 * S(a) * sc, z0 + (Lk + 0.02) * u) for a in [2 * PI * i / 20 for i in range(20)]] if q > 0 else [(x + 0.004 * C(2 * PI * i / 20), 0.004 * S(2 * PI * i / 20), z0 + (Lk + 0.02) * u) for i in range(20)])
                D.loft("ld_r", rows, m["breadr"], r, cap=True)
        self.st = []
        for k in range(self.N):                                 # each step is two halves that meet at a ragged line
            hv = []
            for s in (-1, 1):
                q = H.empty(f"ld_{k}_{s}", r)
                bm = bmesh.new()
                out, brk = [], []
                nn = 14
                for i in range(nn + 1):                         # the outline: a slice of a long loaf, from the broken edge outwards
                    a = -PI / 2 + PI * i / nn
                    out.append((s * (0.165 + 0.085 * C(a) ** 0.6 if C(a) > 1e-6 else 0.165), 0.082 * S(a) * (1.08 if S(a) > 0 else 1.0)))
                for i in range(9):
                    v = 0.086 - 0.168 * i / 8
                    brk.append((s * 0.0006 + 0.011 * noise.noise((i * 1.7, k * 3.1, 0.5)), v))
                P = out + brk
                th = 0.019
                a_, b_ = [bm.verts.new((x, y, th)) for x, y in P], [bm.verts.new((x, y, -th)) for x, y in P]
                fa, fb = bm.faces.new(a_ if s > 0 else a_[::-1]), bm.faces.new(b_[::-1] if s > 0 else b_)
                n = len(P)
                for i in range(n):
                    f = bm.faces.new((a_[i], b_[i], b_[(i + 1) % n], a_[(i + 1) % n]))
                    f.material_index = 1 if i < nn else 0
                bmesh.ops.triangulate(bm, faces=[fa, fb])
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                o = D.obj("ld_s", bm, m["breadc"], q, shade=False)
                o.data.materials.append(m["breadr"])
                hv.append((q, o))
            self.st.append(hv)
        self.cr = E.Specks("ld_c", 260, m["breadc"], 0.010, 3, 0.8)
        self.r = np.random.default_rng(4).normal(size=(260, 3))
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.own = {o: [q for q in o.data.materials] for o in self.obs}
        self.done = False
        self.M = FAR
        self.set()

    def toast(self, on):
        if on != self.done:
            self.done = on
            sw = {self.m["breadc"].name: self.m["toastc"], self.m["breadr"].name: self.m["toastr"]}
            for o, q in self.own.items():
                for k, mt in enumerate(q):
                    o.data.materials[k] = sw[mt.name] if on else mt

    def step(self, k):
        """Where step k is, in the world."""
        return self.M @ V3((0, 0, 0.22 + self.STEP * k))

    def set(self, M=None, broken=None, toasted=False):
        """broken: {step: seconds since it broke}."""
        show(self.obs, M is not None)
        self.root.matrix_world = self.M = M if M is not None else FAR
        self.toast(toasted)
        P = np.zeros((260, 3)) + (0, 0, -300)
        n0 = 0
        flat = (self.M.to_3x3().inverted() @ V3((0, 0, 1))) if M is not None else V3((0, 0, 1))    # the steps lie level, whatever the slope
        lv = V3((0, 0, 1)).rotation_difference(flat).to_matrix().to_4x4()
        dn = -flat
        for k, hv in enumerate(self.st):
            u = (broken or {}).get(k)
            for s, (q, o) in zip((-1, 1), hv):
                c = V3((0, -0.02, 0.22 + self.STEP * k))
                if u is None or u <= 0:
                    q.matrix_local = tr(c) @ lv
                    continue
                q.matrix_local = tr(c + dn * (4.9 * u * u) + V3((s * 0.25 * u, -0.5 * u, 0))) @ lv @ rot(s * min(4.0 * u, 2.6), 4, "Y") @ rot(-3.0 * u, 4, "X")
                if u > 1.1:
                    q.matrix_local = tr((0, 0, -200))
            if u and 0 < u < 1.0 and n0 < 200:
                g = self.r[n0:n0 + 60]
                w = np.array(self.step(k))
                P[n0:n0 + 60] = w + g * (0.045 + 0.30 * u) * np.array((1.0, 0.6, 0.5)) + np.array((0, 0, 0.35 * u - 4.9 * u * u))
                n0 += 60
        self.cr.set(P if M is not None else None, 1.0)


class Sieve:
    """A wooden hoop with a wire bottom, and the water that froze in it. Origin: middle of the bottom."""

    def __init__(self, m):
        r = self.root = H.empty("sv")
        R0 = 0.175
        D.loft("sv_h", [[(q * C(a), q * S(a), z) for a in [2 * PI * i / 64 for i in range(64)]] for z, q in ((-0.006, R0 - 0.005), (-0.006, R0 + 0.004), (0.085, R0 + 0.004), (0.085, R0 - 0.005), (-0.006, R0 - 0.005))], m["haft"], r, cap=False)
        for k in range(-11, 12):
            x = 0.0147 * k
            h = math.sqrt(max(0, (R0 - 0.004) ** 2 - x * x))
            _wire("sv_w", [V3((x, -h, 0)), V3((x, h, 0))], 0.0011, m["hoop"], r), _wire("sv_w", [V3((-h, x, 0.0015)), V3((h, x, 0.0015))], 0.0011, m["hoop"], r)
        self.ice = [D.loft("sv_i", [[(q * R0 * C(a), q * R0 * S(a), 0.040 + 0.004 * noise.noise((q * C(a) * 3, q * S(a) * 3, 2)) + 0.010 * (q > 0.9)) for a in [2 * PI * i / 48 for i in range(48)]] for q in (0.965, 0.9, 0.7, 0.5, 0.3, 0.1, 0.01)], m["icec"], r, cap=False)]
        rng = random.Random(3)
        for _ in range(34):
            a, q, h = rng.uniform(0, 2 * PI), R0 * 0.93 * math.sqrt(rng.random()), rng.uniform(0.03, 0.17)
            self.ice.append(stick_("sv_ic", [(q * C(a), q * S(a), 0.002), (q * C(a), q * S(a), -h * 0.5), (q * C(a) + 0.002, q * S(a), -h)], (0.0075, 0.0042, 0.0006), m["icec"], r, h * 50, 8))
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None, frozen=True):
        show(self.obs, M is not None)
        show(self.ice, M is not None and frozen)
        self.root.matrix_world = M if M is not None else FAR


class Well:
    """A box of logs with a long sweep over it."""

    def __init__(self, m, at=(-4.6, -7.4)):
        r = self.root = H.empty("wl", None, (*at, SZ - 0.05))
        for j in range(5):
            for s in (-1, 1):
                a, b = ((-0.62, s * 0.46), (0.62, s * 0.46)) if j % 2 == 0 else ((s * 0.46, -0.62), (s * 0.46, 0.62))
                HO.log("wl_l", (*a, 0.09 + 0.155 * j), (*b, 0.09 + 0.155 * j), 0.085, m["logh"], j + s, parent=r)
        for s in (-1, 1):
            CN.heap("wl_s", m["snowt"], r, (0, s * 0.46, 0.80), (0.66, 0.11, 0.09), s)
        stick_("wl_p", [(-2.1, 0, 0), (-2.1, 0, 2.6)], 0.10, m["logh"], r, 3.0)
        stick_("wl_q", [(-4.6, 0, 1.55), (0.0, 0, 3.75)], (0.085, 0.040), m["logh"], r, 5.0)
        stick_("wl_v", [(0.0, 0, 3.72), (0.0, 0, 1.12)], 0.022, m["haft"], r, 6.0)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True):
        show(self.obs, on)


# ---------------------------------------------------------------- the crossroads
QX = 200.0


class Cross:
    """Where two sledge tracks meet, far from any house."""

    def __init__(self, m, rng):
        a0 = set(bpy.data.objects)

        def f(u, v):
            x, y = -45 + 90 * (u ** 1.0), -14 + 80 * v
            return x, y, 0 * u
        xs = np.concatenate([np.linspace(-60, -5, 40), np.linspace(-4.9, 4.9, 220), np.linspace(5, 60, 40)])
        ys = np.concatenate([np.linspace(-9, -4.9, 20), np.linspace(-4.8, 4.8, 220), np.linspace(5, 90, 60)])
        X, Y = np.meshgrid(xs, ys)
        Z = 0.03 * V.nz(X.ravel(), Y.ravel(), 1.4, 1.0).reshape(X.shape) + 0.010 * V.nz(X.ravel(), Y.ravel(), 5.0, 2.0).reshape(X.shape)
        for d in (X - 0.18 * np.sin(Y * 0.3), Y - 0.20 * np.sin(X * 0.25)):
            q = np.abs(np.abs(d) - 0.36)
            Z = Z - 0.055 * np.exp(-(q / 0.07) ** 4) - 0.030 * np.exp(-(d / 0.9) ** 4)
        ny, nx = X.shape
        i = np.arange(nx * ny).reshape(ny, nx)
        E.solid("cr_g", np.stack([X + QX, Y, Z], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(), m["snowg"], None, True)
        r = H.empty("cr", None, (QX - 1.75, 2.1, 0))
        stick_("cr_p", [(0, 0, -0.1), (0.02, 0, 1.2), (0.0, 0, 2.35)], 0.055, m["logh"], r, 1.0)
        for z, a in ((2.12, 0.25), (1.86, 1.75)):
            q = H.empty("cr_a", r, (0, 0, z))
            q.rotation_euler = (0, 0, a)
            BI.slabs("cr_b", [(tr((0.42, -0.06, 0)), (0.86, 0.035, 0.17))], m["logh"], q, 0.006, 4)
        CN.heap("cr_h", m["snowt"], r, (0, 0, 2.33), (0.085, 0.085, 0.10), 2.0)
        for k in range(2):
            W.scatter(f"cr_t{k}", CN.spruce(rng, m, 11.0 + 2 * k, 2.5), [(QX + rng.choice((-1, 1)) * rng.uniform(5, 42), rng.uniform(12, 60), -0.1, rng.uniform(0.7, 1.25), rng.uniform(0, 6)) for _ in range(75)])
        self.obs = [o for o in set(bpy.data.objects) - a0 if o.type != "EMPTY"]
        dr = [(QX + x, y) for x, y in ((0.62, -0.98), (0.70, -0.88), (0.585, -0.85))]
        self.dr, self.sp = [], []
        for x, y in dr:
            q = lathe("cr_d", [(0.0002, 0.0105), (0.0030, 0.0040), (0.0058, -0.0020), (0.0052, -0.0060), (0.0001, -0.0078)], m["drop_"], None, n=20)
            s = lathe("cr_s", [(0.0001, 0.0015), (0.012, 0.0018), (0.019, 0.0010), (0.021, -0.003)], m["drop_"], None, n=28)
            for v in s.data.vertices:
                k = 1 + 0.32 * noise.noise((v.co.x * 130, v.co.y * 130, x * 40))
                v.co.x, v.co.y = v.co.x * k, v.co.y * k
            self.dr.append((q, x, y)), self.sp.append((s, x, y))
        self.set()

    def set(self, t=None, falls=()):
        """t: seconds; falls: when each of the three drops lands."""
        show(self.obs, t is not None)
        for (q, x, y), (s, _, _), a in zip(self.dr, self.sp, list(falls) + [1e9] * 3):
            z = 4.9 * (a - t) ** 2 if t is not None else 9
            show([q], t is not None and 0 < a - t < 0.45)
            q.matrix_world = tr((x, y, z + 0.004)) @ Matrix.Scale(1.5, 4)
            show([s], t is not None and t >= a)
            s.matrix_world = tr((x, y, self.z(x, y))) @ Matrix.Scale(0.6 + 0.6 * min(1, max(0.0, (t or 0) - a) / 0.12), 4)

    def z(self, x, y):
        return -0.026


class Flakes:
    """Snow that falls in the yard and nowhere else (never indoors). set(t, k): k 0..1 how much of it."""

    def __init__(self, seed=3):
        m, _ = V.emit("r_flake", (0.72, 0.84, 1.0), 0.50)
        self.p = [(E.Specks("r_fa", 900, m, 0.011, seed, 0.9), (6.0, 6.0, 7.0), (0, -3.25, 3.6)), (E.Specks("r_fb", 1500, m, 0.034, seed + 1, 0.9), (22.0, 22.0, 13.0), (0, -17.5, 6.0))]
        for f, *_ in self.p:
            f.o.visible_shadow = False
        self.r = [np.random.default_rng(seed + 9 + i).random((f.n, 3)) for i, (f, *_) in enumerate(self.p)]
        self.set(0)

    def set(self, t, k=0.0, wind=0.25, drop=()):
        for (f, box, c), r in zip(self.p, self.r):
            if k <= 0:
                f.set(None)
                continue
            B_ = np.array(box)
            q = (r * B_ + np.array((wind, 0.06, -0.95)) * t * (0.75 + 0.5 * r[:, :1]) + 0.10 * np.sin(1.7 * t + 9 * r[:, [1, 2, 0]]) * (1, 1, 0)) % B_ - B_ / 2 + np.array(c)
            q[np.arange(f.n) > k * f.n] = (0, 0, -300)
            if f is self.p[0][0]:
                q[list(drop)] = (0, 0, -300)                   # one that would drift right past the lens
            f.set(q, 0.0)


class Ring:
    """What is left in the morning: a black ring melted into the snow. The hoops of the barrel lie in it."""

    def __init__(self, m, at=(0.0, -7.4), R0=1.75):
        a0 = set(bpy.data.objects)
        self.at, self.R0 = at, R0
        n, k = 150, 26
        P, A_ = [], []
        for j in range(k):
            u = j / (k - 1)
            for i in range(n):
                a = 2 * PI * i / n
                q = R0 + (u - 0.5) * 1.5 + 0.10 * noise.noise((C(a) * 2, S(a) * 2, 1))
                P.append((at[0] + q * C(a), at[1] + q * S(a), 0))
                A_.append(1 - abs(2 * u - 1) ** 1.6 + 0.35 * noise.noise((C(a) * 9, S(a) * 9, u * 5)) * (0 < j < k - 1))
        P = np.array(P)
        P[:, 2] = swell(P[:, 0], P[:, 1]) + 0.045
        i = np.arange(n * k).reshape(k, n)
        f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
        o = E.solid("rg_b", P, f.tolist(), ash(m), None, True)
        at_ = o.data.attributes.new("thin", "FLOAT", "POINT")
        at_.data.foreach_set("value", np.clip(np.array(A_), 0, 1).astype(np.float32))
        rng = random.Random(2)
        for x, y, s, t in ((0.5, -0.2, 1.0, 0.10), (0.7, 0.05, 0.92, -0.16), (-0.6, -0.5, 1.0, 0.22)):
            z = float(swell(np.array(at[0] + x), np.array(at[1] + y))) + 0.05
            q = H.empty("rg_q", None, (at[0] + x, at[1] + y, z + 0.02))
            q.rotation_euler = (t, t * 0.6, rng.uniform(0, 6))
            D.loft("rg_h", [[(w * s * C(a), w * s * S(a), h) for a in [2 * PI * i / 60 for i in range(60)]] for h, w in ((-0.013, 0.196), (-0.013, 0.203), (0.013, 0.203), (0.013, 0.196), (-0.013, 0.196))], m["hoop"], q, cap=False)
        self.obs = [o for o in set(bpy.data.objects) - a0 if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True):
        show(self.obs, on)


def ash(m):
    q = D.mat("r_ash", (0.016, 0.015, 0.016), 0.95, (0.050, 0.046, 0.044), 14, 0.6)
    nt = q.node_tree
    p = nt.nodes["Principled BSDF"]
    at, no, mt, mr = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    at.attribute_name, no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = "thin", 9, 6
    mt.operation = "SUBTRACT"
    nt.links.new(at.outputs["Fac"], mt.inputs[0]), nt.links.new(no.outputs["Fac"], mt.inputs[1])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.28, 0.16
    nt.links.new(mt.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs[0], p.inputs["Alpha"])
    return q

"""EP76: a fire lookout's tower above a sea of fog, and a ridge with people on it. The tower stands at the origin and looks along +Y, into the sunset;
the ridge runs along x at y = RY. The sun goes down behind the ridge. Slopes, dry grass, low dark brush; everything lower than -13 is fog."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import basso as BS
import belle as BL
import birch as BI
import breizh as BZ
import detail as D
import eire as E
import gogae as GO
import gott as GT
import hunan as HU
import marche as MC
import ruban as RU
import station as Q
import strand as ST
import timber as TI
import umi as U
import varde as VD
import village as V
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
RY, RZ = 150.0, 6.30                                            # the ridge: where it is and how high
FL, HALF = 4.55, 2.15                                           # the floor of the cab, half its width
FOG = -13.0
ROW = [(-6.10 + 1.13 * k, 2.92 + 0.13 * ((k * 5) % 4) - 0.10 * (k % 2), "tall") for k in range(9)] + [(4.02, 1.80, "ten"), (5.10, 1.76, "eleven"), (6.20, 1.80, "me")]
SHELF = 13.0                                                    # the flat ground in front of the row


def _sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- the land
def gz(x, y):
    """Height of the ground: a knoll for the tower, a saddle, the ridge with its flat shelf, and slopes down into the fog."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n1, n2, n3 = V.nz(x, y, 0.018, 3), V.nz(x, y, 0.07, 8), V.nz(x, y, 0.30, 5)
    rough = 7.0 * n1 + 1.7 * n2 + 0.34 * n3
    r = np.hypot(x * 1.0, y * 0.86)
    knoll = 0.0 - 34.0 * _sm((r - 4.4) / 74.0) + rough * _sm((r - 5.0) / 16.0)
    d = y - RY                                                  # the ridge: steep behind, a shelf in front, then the slope towards me
    front = -0.020 * np.clip(-d, 0, SHELF) - 0.62 * np.clip(-d - SHELF, 0, 200) + 0.30 * np.clip(-d - SHELF - 34, 0, 200)
    back = -0.02 * np.clip(d, 0, 4.0) - 0.80 * np.clip(d - 4.0, 0, 200)
    along = -0.12 * np.clip(np.abs(x) - 11, 0, 400) ** 1.12
    flat = np.minimum(_sm((np.abs(x) - 10.5) / 14.0) + 0.0, 1.0)
    edge = np.maximum(_sm((-d - SHELF) / 6.0), _sm((d - 3.0) / 6.0))
    ridge = RZ + front + back + along + rough * np.maximum(flat * 0.42, edge * 0.55) + 0.050 * n3
    k = np.logaddexp(knoll / 2.2, ridge / 2.2) * 2.2            # both hills in one piece
    k = np.where(r < 4.4, np.minimum(k, 0.0) * 0, k)
    k = np.where((np.abs(x) < 10.5) & (d < 3.0) & (d > -SHELF), ridge, k)
    return np.maximum(k, -48.0)


def gz1(x, y):
    return float(gz([float(x)], [float(y)])[0])


# ---------------------------------------------------------------- materials
def earth76(name="mi_earth"):
    """Pale dust and dry grass; "dust" on the points: bare ground."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, at = N("TexCoord"), N("Attribute")
    at.attribute_name = "dust"

    def noise(scale, det, a, b_):
        q, r = N("TexNoise"), N("ValToRGB")
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = scale, det
        ln(tc.outputs["Object"], q.inputs["Vector"]), ln(q.outputs["Fac"], r.inputs[0])
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.32, 0.68
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*a, 1), (*b_, 1)
        return r.outputs[0], q.outputs["Fac"]
    g, gf = noise(1.9, 8, (0.300, 0.205, 0.090), (0.520, 0.385, 0.185))
    e, ef = noise(3.4, 9, (0.420, 0.300, 0.190), (0.560, 0.425, 0.290))
    mx = N("MixRGB")
    ln(at.outputs["Fac"], mx.inputs[0]), ln(g, mx.inputs[1]), ln(e, mx.inputs[2]), ln(mx.outputs[0], b.inputs["Base Color"])
    f1, f2, ad, bp = N("TexNoise"), N("TexNoise"), N("Math"), N("Bump")
    f1.inputs["Scale"].default_value, f1.inputs["Detail"].default_value = 26, 6
    f2.inputs["Scale"].default_value, f2.inputs["Detail"].default_value = 5.0, 4
    ad.operation = "ADD"
    ln(tc.outputs["Object"], f1.inputs["Vector"]), ln(tc.outputs["Object"], f2.inputs["Vector"])
    ln(f1.outputs["Fac"], ad.inputs[0]), ln(f2.outputs["Fac"], ad.inputs[1]), ln(ad.outputs[0], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.30, 0.016
    ln(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.95, 0.12
    return m


def dusksky(name="mi_dusk"):
    """The evening behind the ridge, painted on a card: x and z of the card in metres. Returns (material, strength, night 0..1, clouds)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, sx, mr, r1, r2 = N("TexCoord"), N("SeparateXYZ"), N("MapRange"), N("ValToRGB"), N("ValToRGB")
    ln(tc.outputs["Object"], sx.inputs[0]), ln(sx.outputs["Z"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -60, 900

    def ramp(r, keys):
        e = r.color_ramp.elements
        e[0].position, e[0].color = keys[0][0], (*keys[0][1], 1)
        e[1].position, e[1].color = keys[-1][0], (*keys[-1][1], 1)
        for p, c in keys[1:-1]:
            e.new(p).color = (*c, 1)
        ln(mr.outputs["Result"], r.inputs[0])
    ramp(r1, [(0.0, (0.780, 0.150, 0.035)), (0.060, (0.920, 0.250, 0.045)), (0.115, (0.940, 0.380, 0.095)), (0.200, (0.700, 0.270, 0.170)), (0.340, (0.300, 0.175, 0.285)), (0.60, (0.095, 0.095, 0.230)), (1.0, (0.045, 0.060, 0.170))])
    ramp(r2, [(0.0, (0.130, 0.105, 0.170)), (0.08, (0.105, 0.105, 0.185)), (0.24, (0.036, 0.052, 0.110)), (1.0, (0.010, 0.017, 0.046))])
    r3, my, ma = N("ValToRGB"), N("MapRange"), N("MixRGB")       # the other half of the sky, away from the sun: a rose band over blue
    ramp(r3, [(0.0, (0.170, 0.130, 0.235)), (0.070, (0.250, 0.165, 0.270)), (0.150, (0.420, 0.215, 0.255)), (0.290, (0.230, 0.175, 0.300)), (0.60, (0.080, 0.090, 0.215)), (1.0, (0.045, 0.060, 0.170))])
    ln(sx.outputs["Y"], my.inputs["Value"])
    my.inputs["From Min"].default_value, my.inputs["From Max"].default_value = -760, 420
    ln(my.outputs["Result"], ma.inputs[0]), ln(r3.outputs[0], ma.inputs[1]), ln(r1.outputs[0], ma.inputs[2])
    mp, no, cr, nx, mc, em, ou = N("Mapping"), N("TexNoise"), N("ValToRGB"), N("MixRGB"), N("MixRGB"), N("Emission"), N("OutputMaterial")
    mp.inputs["Scale"].default_value = (0.0046, 0.0, 0.044)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Roughness"].default_value = 1.0, 6.0, 0.55
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = 0.50, 0.72
    ln(tc.outputs["Object"], mp.inputs[0]), ln(mp.outputs[0], no.inputs["Vector"]), ln(no.outputs["Fac"], cr.inputs[0])
    mu, va, vn = N("Math"), N("Value"), N("Value")
    mu.operation = "MULTIPLY"
    ln(cr.outputs[0], mu.inputs[0]), ln(va.outputs[0], mu.inputs[1])
    mc.blend_type = "MIX"
    ln(mu.outputs[0], mc.inputs[0]), ln(ma.outputs[0], mc.inputs[1])
    mc.inputs[2].default_value = (0.430, 0.090, 0.085, 1)
    ln(vn.outputs[0], nx.inputs[0]), ln(mc.outputs[0], nx.inputs[1]), ln(r2.outputs[0], nx.inputs[2])
    ln(nx.outputs[0], em.inputs["Color"]), ln(em.outputs[0], ou.inputs[0])
    va.outputs[0].default_value, vn.outputs[0].default_value = 0.65, 0.0
    return m, em.inputs["Strength"], vn.outputs[0], va.outputs[0]


def sundisc(name="mi_sun"):
    """A low red sun: pale on top, deep orange below. Returns (material, strength)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, sx, mr, rp, em, ou = N("TexCoord"), N("SeparateXYZ"), N("MapRange"), N("ValToRGB"), N("Emission"), N("OutputMaterial")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -1, 1
    ln(tc.outputs["Object"], sx.inputs[0]), ln(sx.outputs["Z"], mr.inputs["Value"]), ln(mr.outputs["Result"], rp.inputs[0]), ln(rp.outputs[0], em.inputs["Color"]), ln(em.outputs[0], ou.inputs[0])
    e = rp.color_ramp.elements
    e[0].color, e[1].color = (0.92, 0.150, 0.020, 1), (1.0, 0.560, 0.150, 1)
    e.new(0.45).color = (1.0, 0.340, 0.050, 1)
    return m, em.inputs["Strength"]


def fading(name, col, rough=0.9):
    """The people on the ridge: almost black, no face; socket 1 there, 0 gone."""
    m = D.mat(name, col, rough, tuple(0.7 * c for c in col), 14, 0.35)
    p = m.node_tree.nodes["Principled BSDF"]
    va = m.node_tree.nodes.new("ShaderNodeValue")
    va.outputs[0].default_value = 1.0
    m.node_tree.links.new(va.outputs[0], p.inputs["Alpha"])
    p.inputs["Specular IOR Level"].default_value = 0.05
    N, ln = (lambda q: m.node_tree.nodes.new("ShaderNode" + q)), m.node_tree.links.new
    lw, ge, sx, a, b, rim = N("LayerWeight"), N("NewGeometry"), N("SeparateXYZ"), N("Math"), N("Math"), N("Value")
    pw = N("Math")                                              # a thin line of evening on the side of the sunset (+Y)
    pw.operation, a.operation, b.operation, a.use_clamp = "POWER", "MULTIPLY", "MULTIPLY", True
    pw.inputs[1].default_value = 3.0
    ln(lw.outputs["Facing"], pw.inputs[0]), ln(ge.outputs["Normal"], sx.inputs[0]), ln(pw.outputs[0], a.inputs[0]), ln(sx.outputs["Y"], a.inputs[1])
    ln(a.outputs[0], b.inputs[0]), ln(rim.outputs[0], b.inputs[1]), ln(b.outputs[0], p.inputs["Emission Strength"])
    p.inputs["Emission Color"].default_value, rim.outputs[0].default_value, rim.name = (1.0, 0.36, 0.14, 1), 0.0, "rim"
    return m, va.outputs[0]


def pageink(name, a, b):
    """Paper on which a line is being written: picture a, and picture b up to the socket (u, 0..1). Returns (material, socket)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, sx, lt, va, mx = N("TexCoord"), N("SeparateXYZ"), N("Math"), N("Value"), N("MixRGB")
    lt.operation = "LESS_THAN"
    ims = []
    for f in (a, b):
        q = N("TexImage")
        q.image = bpy.data.images.load(str(BS.HOR / f), check_existing=True)
        ln(tc.outputs["UV"], q.inputs[0])
        ims.append(q)
    ln(tc.outputs["UV"], sx.inputs[0]), ln(sx.outputs["X"], lt.inputs[0]), ln(va.outputs[0], lt.inputs[1])
    ln(lt.outputs[0], mx.inputs[0]), ln(ims[0].outputs[0], mx.inputs[1]), ln(ims[1].outputs[0], mx.inputs[2]), ln(mx.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.85, 0.2
    return m, va.outputs[0]


def mats():
    m = ST.mats()
    n, g = D.mat, Q.gloss
    m.update(
        earth=earth76(), dry=n("mi_dry", (0.560, 0.400, 0.165), 0.85, (0.420, 0.285, 0.105), 4, 0.1), dry2=n("mi_dry2", (0.640, 0.480, 0.240), 0.85, (0.500, 0.350, 0.150), 4, 0.1),
        brush=n("mi_brush", (0.060, 0.082, 0.040), 0.85, (0.095, 0.105, 0.050), 3, 0.2), brusht=n("mi_brusht", (0.085, 0.055, 0.036), 0.9, (0.055, 0.036, 0.025), 9, 0.4),
        oakleaf=n("mi_oak", (0.050, 0.070, 0.030), 0.8, (0.080, 0.092, 0.038), 3, 0.15), yucca=n("mi_yucca", (0.330, 0.350, 0.230), 0.7, (0.240, 0.265, 0.160), 5, 0.1), stalk=n("mi_stalk", (0.330, 0.225, 0.120), 0.85, (0.230, 0.150, 0.080), 12, 0.3),
        post=U._wood("mi_post", (0.235, 0.165, 0.112), (0.150, 0.102, 0.068), "z", 1.3, 0.6), beam=U._wood("mi_beam", (0.250, 0.175, 0.118), (0.160, 0.110, 0.072), "x", 1.3, 0.6),
        white6=U._wood("mi_white", (0.660, 0.640, 0.580), (0.540, 0.515, 0.455), "x", 1.2, 0.30), white6z=U._wood("mi_whitez", (0.660, 0.640, 0.580), (0.540, 0.515, 0.455), "z", 1.2, 0.30),
        green6=n("mi_green", (0.060, 0.150, 0.105), 0.55, (0.045, 0.118, 0.082), 6, 0.10), roof6=n("mi_roof", (0.215, 0.075, 0.050), 0.75, (0.150, 0.052, 0.036), 2.2, 0.35),
        floor6=U._wood("mi_floor", (0.330, 0.205, 0.115), (0.245, 0.148, 0.080), "y", 3.2, 0.12), desk6=U._wood("mi_desk", (0.400, 0.245, 0.130), (0.335, 0.200, 0.104), "x", 4.2, 0.06),
        brass6=BI._metal(n("mi_brass", (0.72, 0.50, 0.20), 0.28, (0.60, 0.40, 0.15), 8, 0.05), 0.92), iron6=g(n("mi_iron", (0.040, 0.042, 0.046), 0.5, (0.028, 0.030, 0.034), 8, 0.15), 0.45, 0.5),
        cloth10=n("mi_cloth10", (0.050, 0.130, 0.105), 0.8, (0.040, 0.105, 0.085), 160, 0.4), cloth9=n("mi_cloth9", (0.290, 0.130, 0.070), 0.8, (0.225, 0.098, 0.052), 160, 0.4), cloth11=n("mi_cloth11", (0.130, 0.175, 0.300), 0.8, (0.105, 0.145, 0.250), 160, 0.4),
        leaf6=n("mi_leaf", (0.760, 0.700, 0.570), 0.9, (0.690, 0.625, 0.495), 40, 0.1), edge6=VD.stripes("mi_edge", [(0.740, 0.680, 0.550), (0.560, 0.500, 0.390)], 0.0022, "Z"),
        blanket=VD.stripes("mi_blanket", [(0.560, 0.075, 0.050), (0.560, 0.075, 0.050), (0.040, 0.042, 0.050), (0.660, 0.560, 0.380)], 0.42, "X"), canvas=n("mi_canvas", (0.330, 0.290, 0.170), 0.9, (0.265, 0.230, 0.130), 180, 0.5),
        tan6=n("mi_tan", (0.440, 0.290, 0.130), 0.95, (0.360, 0.232, 0.100), 210, 0.45), tan6b=n("mi_tanb", (0.290, 0.120, 0.055), 0.9, (0.235, 0.095, 0.042), 210, 0.4),
        bootl=g(n("mi_boot", (0.205, 0.098, 0.040), 0.55, (0.140, 0.064, 0.026), 14, 0.30), 0.5, 0.35), solel=n("mi_sole", (0.030, 0.025, 0.022), 0.85), lacel=n("mi_lace", (0.720, 0.640, 0.470), 0.9, (0.600, 0.520, 0.370), 200, 0.3),
        denim6=n("mi_denim", (0.070, 0.115, 0.205), 0.95, (0.052, 0.088, 0.165), 240, 0.4), print6=n("mi_print", (0.215, 0.140, 0.085), 1.0, (0.165, 0.105, 0.062), 20, 0.3), pencil=g(n("mi_pencil", (0.560, 0.060, 0.050), 0.35), 0.3, 0.4), lead6=n("mi_lead", (0.05, 0.05, 0.055), 0.4),
        mask6=n("mi_mask", (0.0, 0.0, 0.0), 1.0), bird6=n("mi_bird", (0.030, 0.026, 0.030), 0.8),
    )
    m["skin6"] = RU.skin("mi_skin", (0.500, 0.305, 0.205), (0.430, 0.250, 0.165), (0.560, 0.190, 0.140), (0.240, 0.120, 0.080), 0.05)
    m["nail6"] = n("mi_nail", (0.620, 0.400, 0.310), 0.4)
    m["mask6"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
    m["dusk"], m["duskk"], m["duskn"], m["duskc"] = dusksky()
    m["sun6"], m["sunk"] = sundisc()
    m["they"], m["theyk"] = fading("mi_they", (0.014, 0.011, 0.014))
    m["theyr"] = m["they"].node_tree.nodes["rim"].outputs[0]
    m["win6"], m["win6k"] = V.emit("mi_win", (1.0, 0.60, 0.22), 0.0)
    m["bulb6"], m["bulb6k"] = V.emit("mi_bulb", (1.0, 0.80, 0.50), 0.0)
    m["star6"], m["star6k"] = V.emit("mi_star", (0.86, 0.90, 1.0), 0.0)
    m["fog6"] = fogmat()
    for f in ("nine", "ten", "mid", "hello", "mine"):
        m["pg_" + f] = BS.image("mi_pg_" + f, f"log76_{f}.jpg", 1.0, 0.85, 0.0, 0.0)
    m["pg_her"], m["pg_herk"] = pageink("mi_pg_her", "log76_blank.jpg", "log76_her.jpg")
    return m


def fogmat(name="mi_fog"):
    """The top of the fog: white, soft, light comes through the crests; its colour can be set (nodes "low", "high")."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    at, rp, em, ad, ou = N("Attribute"), N("ValToRGB"), N("Emission"), N("AddShader"), nt.nodes["Material Output"]
    at.attribute_name = "crest"
    rp.name, em.name = "tint", "glow"
    e = rp.color_ramp.elements
    e[0].color, e[1].color = (0.30, 0.20, 0.30, 1), (0.95, 0.62, 0.42, 1)
    ln(at.outputs["Fac"], rp.inputs[0]), ln(rp.outputs[0], em.inputs["Color"])
    em.inputs["Strength"].default_value = 0.35
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = (0.80, 0.78, 0.80, 1), 1.0, 0.0
    ln(b.outputs[0], ad.inputs[0]), ln(em.outputs[0], ad.inputs[1]), ln(ad.outputs[0], ou.inputs[0])
    return m


# ---------------------------------------------------------------- plants
def drytuft(rng, m, n=16, h=0.42):
    return D.tuft(rng, m, n, h, 0.55)


def shrub(rng, m, n=420, r=0.75):
    """Low hard brush: a dome of small leaves on a few twigs."""
    vs, fs, mi = [], [], []
    for _ in range(n):
        a, u = rng.uniform(0, 2 * PI), rng.random() ** 0.5
        h = (1 - u * u) ** 0.5
        k = rng.uniform(0.72, 1.04)
        p = V3((C(a) * u * r * k, S(a) * u * r * k, 0.10 + 0.72 * r * h * k))
        d = V3((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 1))).normalized()
        q = d.cross(V3((rng.uniform(-1, 1), rng.uniform(-1, 1), 0.3))).normalized()
        L, w = rng.uniform(0.045, 0.085), rng.uniform(0.016, 0.030)
        b = len(vs)
        vs += [tuple(p), tuple(p + d * L * 0.5 + q * w), tuple(p + d * L), tuple(p + d * L * 0.5 - q * w)]
        fs.append((b, b + 1, b + 2, b + 3)), mi.append(0)
    for _ in range(26):
        a, t = rng.uniform(0, 2 * PI), rng.uniform(0.3, 0.9)
        d = V3((C(a) * r * t, S(a) * r * t, 0.72 * r * (1 - t * t) ** 0.5 + 0.08))
        s = V3((-S(a), C(a), 0)) * 0.007
        b = len(vs)
        vs += [tuple(-s), tuple(s), tuple(d + s * 0.3), tuple(d - s * 0.3)]
        fs.append((b, b + 1, b + 2, b + 3)), mi.append(1)
    me = bpy.data.meshes.new("mi_shrub")
    me.from_pydata(vs, [], fs)
    me.materials.append(m["brush"]), me.materials.append(m["brusht"])
    me.polygons.foreach_set("material_index", mi)
    return me


def yucca(rng, m, h=2.6):
    """A rosette of stiff blades and one tall dry stalk with a feathered head."""
    vs, fs, mi = [], [], []
    for k in range(46):
        a, up = rng.uniform(0, 2 * PI), rng.uniform(0.15, 1.35)
        d, sd = V3((C(a) * C(up), S(a) * C(up), S(up))), V3((-S(a), C(a), 0))
        L = rng.uniform(0.36, 0.52)
        b = len(vs)
        vs += [tuple(d * 0.03 + sd * 0.012), tuple(d * 0.03 - sd * 0.012), tuple(d * L * 0.6 - sd * 0.010), tuple(d * L + V3((0, 0, -0.03))), tuple(d * L * 0.6 + sd * 0.010)]
        fs.append((b, b + 1, b + 2, b + 3, b + 4)), mi.append(0)
    n = 9
    lean = rng.uniform(-0.10, 0.10)
    P = [V3((lean * h * u * u, 0.02 * S(7 * u), h * u)) for u in np.linspace(0, 1, n)]
    for j, p in enumerate(P):
        r = 0.022 - 0.014 * j / (n - 1)
        vs += [tuple(p + V3((r * C(2 * PI * i / 7), r * S(2 * PI * i / 7), 0))) for i in range(7)]
    b = len(vs) - 7 * n
    fs += [(b + 7 * j + i, b + 7 * j + (i + 1) % 7, b + 7 * (j + 1) + (i + 1) % 7, b + 7 * (j + 1) + i) for j in range(n - 1) for i in range(7)]
    mi += [1] * (7 * (n - 1))
    for _ in range(150):
        u = rng.uniform(0.58, 1.0)
        a, L = rng.uniform(0, 2 * PI), (0.30 * (1 - (abs(u - 0.74) / 0.27) ** 2) + 0.03) * rng.uniform(0.5, 1.0)
        p = V3((lean * h * u * u, 0.02 * S(7 * u), h * u))
        d, sd = V3((C(a), S(a), 0.45)).normalized(), V3((-S(a), C(a), 0)) * 0.010
        b = len(vs)
        vs += [tuple(p), tuple(p + d * L * 0.7 + sd), tuple(p + d * L), tuple(p + d * L * 0.7 - sd)]
        fs.append((b, b + 1, b + 2, b + 3)), mi.append(1)
    me = bpy.data.meshes.new("mi_yucca")
    me.from_pydata(vs, [], fs)
    me.materials.append(m["yucca"]), me.materials.append(m["stalk"])
    me.polygons.foreach_set("material_index", mi)
    return me


# ---------------------------------------------------------------- the hills
def trail(t):
    """The path up to the ridge: x, y for t 0 (below) .. 1 (on the shelf)."""
    y = RY - 58 + t * (58 - 6.0)
    return 4.6 + 2.6 * S(0.115 * (y - RY) + 0.4) * (1 - _sm((y - RY + 22) / 16)), y


class Hills:
    """set(on, near): the land; near: also the grass and dust close to the ridge's edge."""

    def __init__(self, m, rng):
        self.far, self.near = [], []
        a = lambda o, q: q.append(o)    # noqa: E731

        def land(name, x0, x1, y0, y1, nx, ny, up=0.0, sink=0.0, bare=None, bump=0.0, hole=()):
            u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
            x, y = (x0 + (x1 - x0) * u).ravel(), (y0 + (y1 - y0) * v).ravel()
            z = gz(x, y) + up
            for a0, a1, b0, b1 in hole:                         # out of the way of a finer piece lying here
                z = z - 0.7 * ((x > a0 + 3.2) & (x < a1 - 3.2) & (y > b0 + 3.2) & (y < b1 - 3.2))
            if sink:                                            # the rim of a finer piece goes under the coarse one
                e = np.minimum(np.minimum(u, 1 - u) * (x1 - x0), np.minimum(v, 1 - v) * (y1 - y0)).ravel()
                z = z - sink * (1 - _sm(e / 1.2))
            du = np.zeros_like(x) if bare is None else bare(x, y)
            if bump:
                z = z + bump * V.nz(x, y, 1.7, 4) * 0.8 + bump * 0.5 * V.nz(x, y, 5.1, 9)
            i = np.arange(nx * ny).reshape(ny, nx)
            q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
            me = bpy.data.meshes.new(name)
            me.from_pydata(np.stack([x, y, z], 1).tolist(), [], q.tolist())
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            at = me.attributes.new("dust", "FLOAT", "POINT")
            at.data.foreach_set("value", du.astype(np.float32))
            me.materials.append(m["earth"])
            o = bpy.data.objects.new(name, me)
            bpy.context.scene.collection.objects.link(o)
            return o
        path_t = np.linspace(-0.15, 1.05, 160)
        px, py = np.array([trail(t) for t in path_t]).T

        def bare(x, y):
            d = np.min(np.hypot(x[:, None] - px[None], y[:, None] - py[None]), 1) + 0.35 * V.nz(x, y, 0.9, 12)
            way = 1 - _sm((d - 0.45) / 0.55)
            crest = (1 - _sm((np.abs(y - RY + 0.2) - 1.35 - 0.5 * V.nz(x, y, 0.5, 2)) / 0.7)) * (1 - _sm((np.abs(x) - 10) / 2.5))
            top = 1 - _sm((np.hypot(x, y) - 3.6 - 0.8 * V.nz(x, y, 0.5, 6)) / 1.2)
            return np.maximum(np.maximum(way, crest), top)
        self.bare = bare
        a(land("mi_land", -230, 230, -70, 250, 190, 140, hole=((-15, 15, RY - 17, RY + 7), (-4, 13, RY - 62, RY - 16), (-9, 9, -9, 9))), self.far)
        a(land("mi_shelf", -15, 15, RY - 17, RY + 7, 300, 240, 0.03, 0.40, bare, 0.012), self.near)
        a(land("mi_path", -4, 13, RY - 62, RY - 16, 150, 360, 0.05, 0.60, bare, 0.02), self.near)
        a(land("mi_knoll", -9, 9, -9, 9, 130, 130, 0.03, 0.40, bare, 0.015), self.far)
        g = [drytuft(rng, m["dry"], 15, 0.40), drytuft(rng, m["dry2"], 13, 0.52), drytuft(rng, m["dry"], 9, 0.70)]

        def spread(name, me, many, box, size, keep, rad=0.0):
            x, y = np.array([(rng.uniform(box[0], box[1]), rng.uniform(box[2], box[3])) for _ in range(many)]).T
            k = keep(x, y)
            z = gz(x, y)
            sp = [(float(p), float(q), float(r) - 0.01, rng.uniform(*size), rng.uniform(0, 2 * PI)) for p, q, r, ok in zip(x, y, z, k) if ok and r > FOG - 4]
            return W.scatter(name, me, sp)
        grass = lambda x, y: bare(x, y) + 0.5 * V.nz(x, y, 0.35, 15) < 0.22    # noqa: E731
        for j, me in enumerate(g):
            a(spread(f"mi_gs{j}", me, (5200, 4200, 700)[j], (-15, 15, RY - 17, RY + 6.5), (0.6, 1.15), grass), self.near)
            a(spread(f"mi_gp{j}", me, (5200, 4200, 500)[j], (-5, 14, RY - 60, RY - 16), (0.7, 1.3), grass), self.near)
            a(spread(f"mi_gk{j}", me, (2600, 1800, 300)[j], (-10, 10, -10, 10), (0.7, 1.2), lambda x, y: grass(x, y) & (np.maximum(np.abs(x), np.abs(y)) > 2.3)), self.far)
            a(spread(f"mi_gc{j}", me, (2600, 1800, 500)[j], (-46, 46, RY - 3.0, RY + 3.4), (0.7, 1.4), lambda x, y: (np.abs(x) > 14) | (np.abs(y - RY - 0.2) > 1.7) & (rng.random() > -1)), self.far)
            a(spread(f"mi_gt{j}", me, (9000, 7000, 1600)[j], (-24, 24, RY - 62, RY - 13), (1.0, 2.1), lambda x, y: grass(x, y) & (V.nz(x, y, 0.09, 31) > -0.32) & ((np.abs(x) > 14.5) | (y < RY - 15.5))), self.far)
        self.sway = [o for o in self.far + self.near if o.name.startswith("mi_g")]
        off = lambda x, y: (np.hypot(x, y) > 11) & ~((np.abs(x) < 14) & (y > RY - 17) & (y < RY + 6)) & (np.min(np.hypot(x[:, None] - px[None], y[:, None] - py[None]), 1) > 2.2) & (V.nz(x, y, 0.05, 44) > -0.12)    # noqa: E731
        for j in range(3):
            a(spread(f"mi_sh{j}", shrub(rng, m, 420, 0.85), 900, (-120, 120, -45, RY + 20), (0.8, 2.3), off), self.far)
        for j in range(2):
            yu = yucca(rng, m, 2.3 + 0.7 * j)
            a(W.scatter(f"mi_yu{j}", yu, [(x, y, gz1(x, y) - 0.02, s, r) for x, y, s, r in (((-13.4, RY - 2.0, 1.0, 0.3), (12.6, RY - 9, 1.1, 2.0), (-6, RY - 27, 1.0, 1.0), (8.6, -4.0, 1.0, 0.7)) if j == 0 else ((14.8, RY + 0.4, 0.95, 1.3), (-9.2, RY - 21, 1.1, 0.2), (11.5, RY - 33, 1.0, 2.6), (-7.0, 5.6, 0.9, 1.9)))]), self.far)
        self.all = self.far + self.near

    def set(self, on, near=True, wind=1.0, t=0.0):
        show(self.far, on), show(self.near, on and near)
        if on:
            for i, o in enumerate(self.sway):
                q = bpy.data.objects.get(o.name + "_one")
                if q:
                    q.rotation_euler = (0.055 * wind * S(1.7 * t + i) + 0.02 * wind * S(4.3 * t + 2 * i), 0.045 * wind * S(1.3 * t + 0.7 * i), 0)


class Ranges:
    """Far ridges standing in the fog, one behind the other, each paler than the one before. set(on)."""

    def __init__(self, m, rng):
        self.ob = []
        for j, (y, h, k) in enumerate(((330, 7.5, 0.0), (440, 13, 0.25), (580, 19, 0.5), (760, 26, 0.75))):
            q = D.mat(f"mi_range{j}", tuple(a + (b - a) * k for a, b in zip((0.070, 0.050, 0.075), (0.420, 0.230, 0.230))), 1.0)
            q.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
            for s in (1, -1):                                   # the same hills again on the other side, turned
                xs = np.linspace(-900, 900, 260)
                z = np.array([FOG + h * (0.9 + 1.5 * V.noise.noise((x * 0.0055 * (1 + 0.2 * j) + 9 * j + 3 * s, j, 1.3)) + 0.45 * V.noise.noise((x * 0.022 + 3 * j, 5, s)) + 0.12 * V.noise.noise((x * 0.09, 2 * j, s))) for x in xs])
                vs = [(float(x), 0, float(a)) for x, a in zip(xs, z)] + [(float(x), 0, FOG - 30) for x in xs]
                n = len(xs)
                o = E.solid(f"mi_rg{j}{'a' if s > 0 else 'b'}", vs, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], q, None, False)
                o.matrix_world = tr((0, y if s > 0 else -y * 0.8, 0)) @ rot(0 if s > 0 else PI, 4, "Z")
                o["mix"] = k
                self.ob.append((o, q, k))

    def set(self, on, near=(0.070, 0.050, 0.075), far=(0.420, 0.230, 0.230), front=False):
        """front: also the ones behind the ridge; without them the ocean is there."""
        for o, q, k in self.ob:
            o.hide_render = o.hide_viewport = not on or (o.name.endswith("a") and not front)
            if on:
                e = q.node_tree.nodes["Principled BSDF"].inputs
                for l_ in list(e["Base Color"].links):
                    q.node_tree.links.remove(l_)
                e["Base Color"].default_value = (*(a + (b - a) * k for a, b in zip(near, far)), 1)


class Fog:
    """The sea of fog: slow swells that never stand still. set(t, low, high, glow)."""

    def __init__(self, m):
        self.m = m["fog6"]
        n, k = 330, 300
        a = np.linspace(0, 2 * PI, k, endpoint=False)
        r = 16 * (1.0162 ** np.arange(n)) ** 1.0
        r = r / r[-1] * 1150
        R, A_ = np.meshgrid(r, a, indexing="ij")
        self.x, self.y = (R * np.cos(A_)).ravel(), (R * np.sin(A_)).ravel() + 60
        self.r = R.ravel()
        i = np.arange(n * k).reshape(n, k)
        j = np.roll(i, -1, 1)
        q = np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)
        me = bpy.data.meshes.new("mi_fogsea")
        me.from_pydata(np.stack([self.x, self.y, 0 * self.x + FOG], 1).tolist(), [], q.tolist())
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.attributes.new("crest", "FLOAT", "POINT")
        me.materials.append(self.m)
        self.o = bpy.data.objects.new("mi_fogsea", me)
        bpy.context.scene.collection.objects.link(self.o)

    def set(self, t=None, low=(0.30, 0.20, 0.30), high=(0.95, 0.62, 0.42), glow=0.35, lift=0.0, sea=True):
        self.o.hide_render = self.o.hide_viewport = t is None
        if t is None:
            return
        x, y, s = self.x + 1.1 * t, self.y + 0.5 * t, 0.02 * t
        w = lambda a, b, c, d: np.sin(a * x + b * y + c + d * t)    # noqa: E731
        warp = 14 * w(0.021, 0.013, 1.0, 0.05) + 9 * w(-0.017, 0.031, 2.0, 0.04)
        x2, y2 = x + warp, y + 0.8 * warp
        z = 0.0
        for f, g, h, p in ((0.030, 0.012, 2.3, 0.1), (-0.018, 0.041, 1.8, 1.9), (0.067, -0.048, 1.05, 3.3), (0.052, 0.094, 0.80, 0.7), (-0.128, 0.071, 0.46, 5.0), (0.170, 0.145, 0.34, 2.2)):
            z = z + h * (1 - 2 * np.abs(np.sin(f * x2 + g * y2 + p + s * 1.7)) ** 1.25)
        z = z * np.interp(self.r, (0, 300, 1150), (1.0, 1.0, 1.6))
        if sea:                                                 # it ends at the coast
            z = z - 60 * _sm((y - 330 - 26 * np.sin(0.011 * x + 1.0) - 12 * np.sin(0.031 * x)) / 90)
        me = self.o.data
        me.vertices.foreach_set("co", np.stack([self.x, self.y, FOG + lift + z], 1).astype(np.float32).ravel())
        me.attributes["crest"].data.foreach_set("value", np.clip((z + 4.0) / 8.5, 0, 1).astype(np.float32))
        me.update()
        nt = self.m.node_tree
        e = nt.nodes["tint"].color_ramp.elements
        e[0].color, e[1].color = (*low, 1), (*high, 1)
        nt.nodes["glow"].inputs["Strength"].default_value = glow


class Ocean:
    """The open water behind the ridge, with the road of light under the sun. set(on, x of the sun, k strength, night)."""

    def __init__(self, m):
        q = bpy.data.materials.new("mi_ocean")
        q.use_nodes = True
        nt = q.node_tree
        nt.nodes.clear()
        N, ln = (lambda n: nt.nodes.new("ShaderNode" + n)), nt.links.new

        def ma(op, a, b=None):
            n = N("Math")
            n.operation = op
            for i, v in enumerate((a, b)):
                if v is not None:
                    n.inputs[i].default_value = v if isinstance(v, (int, float)) else 0
                    if not isinstance(v, (int, float)):
                        ln(v, n.inputs[i])
            return n.outputs[0]
        tc, sx, mr, rp, em, ou = N("TexCoord"), N("SeparateXYZ"), N("MapRange"), N("ValToRGB"), N("Emission"), N("OutputMaterial")
        ln(tc.outputs["Object"], sx.inputs[0]), ln(sx.outputs["Y"], mr.inputs["Value"]), ln(mr.outputs["Result"], rp.inputs[0])
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 330, 1000
        e = rp.color_ramp.elements
        e[0].color, e[1].color = (0.060, 0.050, 0.115, 1), (0.560, 0.200, 0.095, 1)
        e.new(0.35).color = (0.170, 0.085, 0.130, 1)
        self.x, self.b, self.k, self.n = N("Value"), N("Value"), N("Value"), N("Value")
        mp, no = N("Mapping"), N("TexNoise")
        mp.inputs["Scale"].default_value = (0.045, 0.30, 1.0)
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.0, 4.0
        ln(tc.outputs["Object"], mp.inputs[0]), ln(mp.outputs[0], no.inputs["Vector"])
        d = ma("ABSOLUTE", ma("DIVIDE", ma("SUBTRACT", sx.outputs["X"], ma("ADD", self.x.outputs[0], ma("MULTIPLY", sx.outputs["Y"], self.b.outputs[0]))), ma("ADD", ma("MULTIPLY", sx.outputs["Y"], 0.045), 4.0)))
        near = ma("SUBTRACT", 1.0, ma("MINIMUM", d, 1.0))
        g = N("MapRange")
        g.inputs["From Min"].default_value, g.inputs["From Max"].default_value = 0.0, 0.10
        ln(ma("SUBTRACT", ma("ADD", no.outputs["Fac"], ma("MULTIPLY", near, 0.36)), 0.74), g.inputs["Value"])
        mx, nx = N("MixRGB"), N("MixRGB")
        mx.inputs[2].default_value, nx.inputs[2].default_value = (1.35, 0.62, 0.20, 1), (0.016, 0.024, 0.050, 1)
        ln(g.outputs["Result"], mx.inputs[0]), ln(rp.outputs[0], mx.inputs[1]), ln(self.n.outputs[0], nx.inputs[0]), ln(mx.outputs[0], nx.inputs[1])
        ln(nx.outputs[0], em.inputs["Color"]), ln(self.k.outputs[0], em.inputs["Strength"]), ln(em.outputs[0], ou.inputs[0])
        self.o = E.solid("mi_ocean", [(-1300, 300, FOG - 4), (1300, 300, FOG - 4), (1300, 1036, FOG - 4), (-1300, 1036, FOG - 4)], [(0, 1, 2, 3)], q, None, False)
        self.o.visible_shadow = self.o.visible_diffuse = False

    def set(self, on, sun=(0.0, 900.0), cam=(0, 0, 0), k=1.0, night=0.0):
        self.o.hide_render = self.o.hide_viewport = not on
        b = (sun[0] - cam[0]) / (sun[1] - cam[1])
        self.x.outputs[0].default_value, self.b.outputs[0].default_value, self.k.outputs[0].default_value, self.n.outputs[0].default_value = cam[0] - b * cam[1], b, k, night


class Evening:
    """The painted sky, the sun and the stars. set(k strength, night, sun height above the ridge in degrees or None, cam)."""

    def __init__(self, m):
        self.m = m
        xs = np.linspace(-PI, PI, 121)
        vs = [(float(1300 * S(a)), float(1240 * C(a) - 200), z) for a in xs for z in (-160.0, 2000.0)]
        self.card = E.solid("mi_duskcard", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(120)], m["dusk"], None, False)
        n = 72
        self.sun = E.solid("mi_sundisc", [(0, 0, 0)] + [(C(2 * PI * i / n), 0, S(2 * PI * i / n)) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], m["sun6"], None, False)
        r = random.Random(8)
        vs, fs = [], []
        for _ in range(1100):
            a, h, s = r.uniform(-PI, PI), r.uniform(0.02, 1.0) ** 0.8, r.uniform(0.5, 1.5) ** 2 * 0.62
            c = V3((1150 * S(a), 1150 * C(a) - 200, 24 + 560 * h))
            d = V3((C(a), -S(a), 0))
            b = len(vs)
            vs += [tuple(c + d * s), tuple(c + V3((0, 0, s))), tuple(c - d * s), tuple(c - V3((0, 0, s)))]
            fs.append((b, b + 1, b + 2, b + 3))
        self.stars = E.solid("mi_stars", vs, fs, m["star6"], None, False)
        for o in (self.card, self.sun, self.stars):
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        self.halo = HU.halo("mi_sunhalo", (1.0, 0.46, 0.14))

    def set(self, k=None, night=0.0, sun=None, cam=(0, 0, 6), at=(0.0, 900.0), r=24.0, clouds=0.65, glow=0.30, stars=None):
        on = k is not None
        self.card.hide_render = self.card.hide_viewport = not on
        self.sun.hide_render = self.sun.hide_viewport = not on or sun is None
        s = night if stars is None else stars
        self.stars.hide_render = self.stars.hide_viewport = not on or s < 0.02
        if not on or sun is None:
            self.halo((0, 0, -300), (0, 0, 0), 1.0, 0.0)
        if not on:
            return
        self.m["duskk"].default_value, self.m["duskn"].default_value, self.m["duskc"].default_value = k, night, clouds
        self.m["star6k"].inputs["Emission Strength"].default_value = 1.2 * s
        if sun is not None:
            c = V3((at[0], at[1], cam[2] + math.tan(math.radians(sun)) * at[1]))
            self.sun.matrix_world = tr(c) @ Matrix.Diagonal((r, 1, r * 0.965, 1))
            self.m["sunk"].default_value = 1.05 * k
            self.halo(c + V3((0, 6, 0)), cam, r * 4.6, glow * k)


# ---------------------------------------------------------------- the people on the ridge
class Watchers:
    """Twelve of them, side by side, looking at the tower (-Y). The tall ones wear a wide hat, a long cape, most hold a staff; the last three are my size.
    set(how many, k there 0..1, t, wind, skip)."""

    def __init__(self, m):
        self.m, self.who = m, []
        for k, (x, h, kind) in enumerate(ROW):
            z = gz1(x, RY) + 0.03
            r = H_empty(f"mi_w{k}")
            r.matrix_world = tr((x, RY, z - 0.02)) @ rot(0.10 * S(2.3 * k + 0.4), 4, "Z")
            if kind == "tall":
                self._tall(m, r, k, h)
            else:
                self._small(m, r, k, h, kind)
            self.who.append(r)
        self.ob = [[o for o in fam(r) if o.type in ("MESH", "CURVE")] for r in self.who]

    def _tall(self, m, r, k, h):
        g = random.Random(40 + k)
        q, w = m["they"], g.uniform(0.94, 1.10)
        s = h / 3.0
        tab = [(0.02, 0.36, 0.26, 0.0), (0.30, 0.355, 0.25, 0.0), (0.90, 0.335, 0.235, 0.0), (1.55, 0.315, 0.215, 0.0), (2.05, 0.310, 0.190, 0.0), (2.30, 0.290, 0.165, 0.0), (2.43, 0.210, 0.135, 0.0), (2.50, 0.110, 0.100, 0.0), (2.56, 0.080, 0.080, 0.0)]
        TI._loft(f"mi_w{k}_cape", [(z * s, a * w * (1.05 if j == 0 else 1), b * w, y) for j, (z, a, b, y) in enumerate(TI.fine(tab, 5))], q, r, 90, 0.90, 0.13, 3 + k)
        lathe(f"mi_w{k}_head", [(0.0, 2.46 * s), (0.085, 2.50 * s), (0.112, 2.60 * s), (0.112, 2.72 * s), (0.08, 2.82 * s), (0.0, 2.86 * s)], q, r, (0, -0.02, 0), 32)
        b, c = g.uniform(0.30, 0.40), g.uniform(0.17, 0.27)
        hat = lathe(f"mi_w{k}_hat", [(0.118, -0.012), (0.20, -0.020), (b, -0.045 + 0.02 * (k % 3)), (b + 0.004, -0.036 + 0.02 * (k % 3)), (0.20, 0.004), (0.124, 0.014), (0.116, c * 0.7), (0.098, c), (0.0, c + 0.008)], q, r, (0, 0, 0), 48, False)
        hat.location, hat.rotation_euler = (0, -0.02, 2.735 * s), (g.uniform(-0.05, 0.08), g.uniform(-0.06, 0.06), 0)
        if k % 3 != 2:                                          # a staff, a little taller than the hat or not
            sd = 1 if k % 2 else -1
            L = g.uniform(2.3, 3.3) * s
            D.tube(f"mi_w{k}_staff", [V3((sd * 0.47, -0.16, 0.0)), V3((sd * 0.46, -0.15, L * 0.5)), V3((sd * 0.475 + 0.02, -0.16, L))], 0.019, q, r)
            D.tube(f"mi_w{k}_arm", [V3((sd * 0.24, -0.02, 2.05 * s)), V3((sd * 0.38, -0.09, 1.72 * s)), V3((sd * 0.46, -0.15, 1.70 * s))], 0.055, q, r)
            lathe(f"mi_w{k}_fist", [(0.0, -0.055), (0.036, -0.040), (0.048, 0.0), (0.036, 0.040), (0.0, 0.055)], q, r, (sd * 0.462, -0.15, 1.70 * s), 24)

    def _small(self, m, r, k, h, kind):
        q, s = m["they"], h / 1.80
        lathe = lambda name, prof, *a: LATHE(name, round6(prof), *a)    # noqa: E731
        for i in (-1, 1):
            TI._loft(f"mi_w{k}_leg", [(z * s, a, b, y) for z, a, b, y in TI.fine([(0.0, 0.050, 0.115, -0.045), (0.07, 0.052, 0.105, -0.035), (0.12, 0.055, 0.062, 0.0), (0.40, 0.066, 0.070, 0.0), (0.72, 0.086, 0.092, 0.0), (0.88, 0.094, 0.110, 0.0)], 4)], q, r, 28, 0.95, 0.06, k).location = (i * 0.105, 0, 0)
        TI._loft(f"mi_w{k}_coat", [(z * s, a, b, y) for z, a, b, y in TI.fine([(0.70, 0.205, 0.145, 0.0), (0.95, 0.190, 0.132, 0.0), (1.20, 0.205, 0.135, 0.0), (1.38, 0.215, 0.120, 0.0), (1.455, 0.165, 0.095, 0.0), (1.50, 0.070, 0.070, 0.0), (1.56, 0.058, 0.058, 0.0)], 4)], q, r, 60, 0.92, 0.08, k)
        for i in (-1, 1):
            D.tube(f"mi_w{k}_arm", [V3((i * 0.205, 0, 1.40 * s)), V3((i * 0.262, 0.01, 1.14 * s)), V3((i * 0.262, -0.03, 0.86 * s))], 0.050, q, r)
            lathe(f"mi_w{k}_hand", [(0.0, -0.085), (0.034, -0.05), (0.038, 0.0), (0.0, 0.03)], q, r, (i * 0.262, -0.035, 0.81 * s), 20)
        lathe(f"mi_w{k}_head", [(0.0, 1.545 * s), (0.055, 1.56 * s), (0.086, 1.62 * s), (0.092, 1.70 * s), (0.072, 1.775 * s), (0.0, 1.80 * s)], q, r, (0, -0.012, 0), 32)
        if kind == "ten":                                       # the flat stiff brim of the first lookout, and his lantern
            hat = lathe(f"mi_w{k}_hat", [(0.098, 0.0), (0.215, 0.004), (0.215, 0.012), (0.100, 0.014), (0.094, 0.095), (0.040, 0.150), (0.0, 0.156)], q, r, (0, 0, 0), 48, False)
            hat.location = (0, -0.012, 1.735 * s)
            lathe(f"mi_w{k}_lamp", [(0.0, 0.0), (0.070, 0.0), (0.072, 0.045), (0.048, 0.060), (0.058, 0.120), (0.046, 0.180), (0.030, 0.205), (0.0, 0.215)], q, r, (-0.275, -0.045, 0.44 * s), 24)
            D.tube(f"mi_w{k}_bail", [V3((-0.335, -0.045, 0.60 * s)), V3((-0.300, -0.045, 0.745 * s)), V3((-0.245, -0.045, 0.745 * s)), V3((-0.215, -0.045, 0.60 * s))], 0.006, q, r)
        elif kind == "eleven":                                  # a cap, and one arm still half up: he had come to say hello
            hat = lathe(f"mi_w{k}_hat", [(0.098, 0.0), (0.100, 0.045), (0.080, 0.095), (0.0, 0.112)], q, r, (0, 0, 0), 40, False)
            hat.location = (0, -0.010, 1.715 * s)
            n, vs, fs = 24, [], []
            for zz in (0.0, 0.007):                             # the peak: a thin half moon, a little bent down
                for u in (0.0, 0.5, 1.0):
                    vs += [(C(a) * (0.088 + 0.004 * u), -0.045 - S(a) * (0.040 + 0.130 * u), 1.722 * s + zz - 0.030 * u * S(a) - 0.010 * C(a) ** 2) for a in (PI * i / n for i in range(n + 1))]
            for b in (0, 3 * (n + 1)):
                fs += [(b + g * (n + 1) + i, b + g * (n + 1) + i + 1, b + (g + 1) * (n + 1) + i + 1, b + (g + 1) * (n + 1) + i) for g in (0, 1) for i in range(n)]
            b = 2 * (n + 1)
            fs += [(b + i, b + i + 1, b + 3 * (n + 1) + i + 1, b + 3 * (n + 1) + i) for i in range(n)]
            E.solid(f"mi_w{k}_peak", vs, fs, q, r, True)
        else:                                                   # me: a pack with a bedroll across the top
            TI._loft(f"mi_w{k}_pack", [(z * s, a, b, y) for z, a, b, y in TI.fine([(0.92, 0.165, 0.085, 0.20), (1.05, 0.180, 0.105, 0.21), (1.34, 0.175, 0.100, 0.21), (1.44, 0.140, 0.080, 0.20)], 4)], q, r, 48, 0.75, 0.05, 2)
            o = lathe(f"mi_w{k}_roll", [(0.0, -0.34), (0.080, -0.335), (0.092, -0.30), (0.090, 0.0), (0.092, 0.30), (0.080, 0.335), (0.0, 0.34)], q, r, (0, 0, 0), 32)
            o.location, o.rotation_euler = (0, 0.20, 1.475 * s), (0, PI / 2, 0)

    def set(self, n=0, k=1.0, only=None, shadow=True):
        self.m["theyk"].default_value = k
        for i, obs in enumerate(self.ob):
            on = k > 0.002 and (i < n if only is None else i in only)
            for o in obs:
                o.hide_render = o.hide_viewport = not on
                o.visible_shadow = shadow

    def objs(self):
        return [o for q in self.ob for o in q]


LATHE = lathe


def round6(prof, k=6):
    """A turned outline without corners: a curve through the same points (r never below nothing)."""
    p = np.array([prof[0], *prof, prof[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        for j in range(k):
            t = j / k
            q = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            out.append((max(0.0, float(q[0])), float(q[1])))
    out.append((float(p[-1][0]), float(p[-1][1])))
    out[0] = (float(p[0][0]), float(p[0][1]))
    return out


def H_empty(name, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.location = parent, loc
    return o


# ---------------------------------------------------------------- prints
def soles(name, items, m, lift=0.0):
    """Boot prints pressed into the dust: a heel, a sole with its bars, a pale rim where the dust was pushed up. items: (x, y, turn, left -1 / right 1, length)."""
    vs, fs, mi = [], [], []

    def plate(M, pts, z, k):
        b = len(vs)
        for px, py in pts:
            p = M @ V3((px, py, 0))
            vs.append((p.x, p.y, gz1(p.x, p.y) + 0.030 + z + lift))
        fs.append(tuple(range(b, b + len(pts)))), mi.append(k)
    for x, y, a, s, L in items:
        M = tr((x, y, 0)) @ rot(a, 4, "Z")
        n = 26
        out = lambda y0, y1, wd, toe, e=0.0: [((wd + e) * math.copysign(abs(C(q)) ** 0.75, C(q)) + s * 0.010 * S(q), (y0 + y1) / 2 + ((y1 - y0) / 2 + e) * math.copysign(abs(S(q)) ** toe, S(q))) for q in (2 * PI * i / n for i in range(n))]    # noqa: E731
        w = L * 0.175
        for e, z, k in ((0.014, 0.0010, 0), (0.0, 0.0030, 1)):  # -Y is forward: the toe
            plate(M, out(-L * 0.52, L * 0.10, w, 0.85, e), z, k), plate(M, out(L * 0.20, L * 0.48, w * 0.80, 0.80, e), z + 0.0003, k)
        for j in range(6):                                      # bars of dust left standing
            yb = -L * 0.44 + j * L * 0.092
            ww = w * (0.55 if j == 0 else 0.80)
            plate(M, [(-ww, yb), (ww, yb), (ww, yb + L * 0.028), (-ww, yb + L * 0.028)], 0.0050, 0)
        for j in range(2):
            yb = L * 0.27 + j * L * 0.10
            plate(M, [(-w * 0.58, yb), (w * 0.58, yb), (w * 0.58, yb + L * 0.03), (-w * 0.58, yb + L * 0.03)], 0.0050, 0)
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(m["earth_"]), me.materials.append(m["print6"])
    me.polygons.foreach_set("material_index", mi)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


class Prints:
    """Where they stand: eleven worn pairs and one fresh one. set(old, new)."""

    def __init__(self, m):
        m["earth_"] = D.mat("mi_rim", (0.600, 0.465, 0.330), 0.97, (0.520, 0.395, 0.270), 30, 0.3)
        self.old, self.new = [], []
        for k, (x, h, kind) in enumerate(ROW):
            L = 0.435 if kind == "tall" else 0.305
            d = 0.150 if kind == "tall" else 0.115
            it = [(x + s * d, RY + 0.02 * S(3 * k + s), PI * 0 + 0.09 * s + 0.10 * S(2.3 * k + 0.4), s, L) for s in (-1, 1)]
            (self.new if kind == "me" else self.old).append(soles(f"mi_sole{k}", it, m, 0.0075 if kind == "me" else 0.0))    # the new one has no dust in it yet

    def set(self, old=False, new=False):
        show(self.old, old), show(self.new, new)


# ---------------------------------------------------------------- the tower
class Tower:
    """Four legs, a stair, a walk round the cab, windows on all four sides under a flat hipped roof. set(on, light 0..1, inside)."""

    def __init__(self, m):
        self.m = m
        R = self.root = H_empty("mi_tower")
        I4, h, f = Matrix.Identity(4), HALF, FL
        b = lambda x, y, z, a, c, d: (tr((x, y, z)), (a, c, d))    # noqa: E731
        T = tr
        ob = self.out = []
        add = lambda name, items, k: ob.append(BZ.boxes("mi_" + name, items, m[k], R))    # noqa: E731

        def brace(p, q, w):                                     # a board from p to q
            p, q = V3(p), V3(q)
            d = q - p
            return T((p + q) / 2) @ d.to_track_quat("X", "Z").to_matrix().to_4x4(), (d.length, w * 0.35, w)
        legs, br = [], []
        for sx in (-1, 1):
            for sy in (-1, 1):
                a, c = V3((sx * 2.45, sy * 2.45, -0.5)), V3((sx * 1.95, sy * 1.95, f - 0.30))
                d = c - a
                legs.append((T((a + c) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(), (0.24, 0.24, d.length)))
        at = lambda z: 2.45 - 0.50 * (z + 0.5) / (f + 0.2)    # noqa: E731
        for sy in (-1, 1):
            for z0, z1 in ((0.25, 2.15), (2.25, f - 0.45)):
                br += [brace((-at(z0), sy * (at(z0) + 0.15), z0), (at(z1), sy * (at(z1) + 0.15), z1), 0.16), brace((at(z0), sy * (at(z0) + 0.20), z0), (-at(z1), sy * (at(z1) + 0.20), z1), 0.16)]
                br += [brace((sy * (at(z0) + 0.15), -at(z0), z0), (sy * (at(z1) + 0.15), at(z1), z1), 0.16), brace((sy * (at(z0) + 0.20), at(z0), z0), (sy * (at(z1) + 0.20), -at(z1), z1), 0.16)]
            br += [b(0, sy * (at(2.2) + 0.15), 2.2, 2 * at(2.2) + 0.3, 0.06, 0.18), b(sy * (at(2.2) + 0.15), 0, 2.2, 0.06, 2 * at(2.2) + 0.3, 0.18)]
        add("legs", legs, "post"), add("brace", br, "beam")
        w_ = h + 1.05                                           # the walk
        add("joist", [b(0, y, f - 0.22, 2 * w_, 0.10, 0.20) for y in np.linspace(-w_ + 0.1, w_ - 0.1, 9)] + [b(x, 0, f - 0.41, 0.14, 2 * w_ - 0.2, 0.18) for x in (-1.95, 1.95)], "beam")
        dk = []
        for k in range(46):
            x = -w_ + 0.07 + k * (2 * w_ - 0.14) / 45
            if abs(x) > h - 0.04:
                dk.append(b(x, 0, f - 0.095, 0.128, 2 * w_, 0.045))
            else:
                dk += [b(x, s * (h + (w_ - h) / 2 + 0.03), f - 0.095, 0.128, w_ - h + 0.06, 0.045) for s in (-1, 1)]
        self.gap = (-1.55, -w_ + 0.45)                          # where the stair comes up
        add("walk", dk, "beam")
        rail = []
        for s in (-1, 1):
            for z, q in ((f + 0.98, 0.10), (f + 0.50, 0.07)):
                rail += [b(0, s * w_, z, 2 * w_ + 0.08, 0.05, q), b(s * w_, 0, z, 0.05, 2 * w_ - 0.06, q)]
            for v in np.linspace(-w_, w_, 6):
                rail += [b(v, s * w_, f + 0.42, 0.085, 0.085, 1.10), b(s * w_, v, f + 0.42, 0.085, 0.085, 1.10)]
        add("rail", rail, "white6z")
        # the cab: low walls, posts between the windows, plates, the roof
        SILL, HEAD = f + 0.92, f + 2.18
        self.sill, self.headz = SILL, HEAD
        lo = [b(0, h, f + 0.46, 2 * h, 0.09, 0.92), b(h, 0, f + 0.46, 0.09, 2 * h - 0.09, 0.92), b(-h, 0, f + 0.46, 0.09, 2 * h - 0.09, 0.92)]
        lo += [b(-1.33, -h, f + 0.46, 1.64, 0.09, 0.92), b(1.33, -h, f + 0.46, 1.64, 0.09, 0.92)]     # the door is in the back wall
        add("low", lo, "white6")
        ps, bars = [], []
        for s in (-1, 1):
            for v in np.linspace(-h, h, 5):
                ps += [b(s * h, v, (SILL + HEAD) / 2, 0.105, 0.105, HEAD - SILL + 0.02)] + ([b(v, s * h, (SILL + HEAD) / 2, 0.100, 0.100, HEAD - SILL + 0.02)] if abs(v) < h else [])
            for v in (np.linspace(-h, h, 5)[:-1] + h / 4):
                bars += [b(s * h, v, (SILL + HEAD) / 2, 0.030, 0.026, HEAD - SILL)] + ([] if s < 0 and abs(v) < 0.6 else [b(v, s * h, (SILL + HEAD) / 2, 0.026, 0.030, HEAD - SILL)])
                bars += [b(s * h, v, SILL + 0.72, 0.032, h / 2 - 0.1, 0.026)] + ([] if s < 0 and abs(v) < 0.6 else [b(v, s * h, SILL + 0.72, h / 2 - 0.1, 0.032, 0.026)])
        ps += [b(s * 0.51, -h, f + 1.09, 0.103, 0.103, 2.18) for s in (-1, 1)]
        add("posts", ps, "white6z"), add("bars", bars, "green6")
        add("sills", [b(0, h + 0.01, SILL - 0.015, 2 * h + 0.16, 0.17, 0.05), b(h + 0.01, 0, SILL - 0.018, 0.17, 2 * h + 0.12, 0.05), b(-h - 0.01, 0, SILL - 0.018, 0.17, 2 * h + 0.12, 0.05)] + [b(s * 1.33, -h - 0.01, SILL - 0.015, 1.68, 0.17, 0.05) for s in (-1, 1)], "green6")
        add("head", [b(0, s * h, HEAD + 0.09, 2 * h + 0.12, 0.13, 0.20) for s in (-1, 1)] + [b(s * h, 0, HEAD + 0.093, 0.13, 2 * h - 0.12, 0.20) for s in (-1, 1)], "white6")
        ov, z0 = h + 0.95, HEAD + 0.17
        top = z0 + 0.98
        vs = [(-ov, -ov, z0), (ov, -ov, z0), (ov, ov, z0), (-ov, ov, z0), (0, 0, top), (-ov, -ov, z0 + 0.10), (ov, -ov, z0 + 0.10), (ov, ov, z0 + 0.10), (-ov, ov, z0 + 0.10)]
        ob.append(E.solid("mi_roofs", vs, [(5, 6, 4), (6, 7, 4), (7, 8, 4), (8, 5, 4), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 0, 5, 8)], m["roof6"], R, False))
        ob.append(E.solid("mi_soffit", [(-ov + 0.01, -ov + 0.01, z0 + 0.005), (ov - 0.01, -ov + 0.01, z0 + 0.005), (ov - 0.01, ov - 0.01, z0 + 0.005), (-ov + 0.01, ov - 0.01, z0 + 0.005)], [(0, 1, 2, 3)], m["white6"], R, False))
        ob.append(lathe("mi_rod", [(0.0, 0.0), (0.016, 0.0), (0.012, 1.3), (0.0, 1.36)], m["iron6"], R, (0, 0, top - 0.04), 12))
        st_ = []                                                # one long stair, up to the back side
        for k in range(19):
            u = k / 18
            st_.append(b(-1.55 - 0.0, -w_ - 0.42 - 3.4 * (1 - u), 0.10 + (f - 0.22) * u, 0.86, 0.27, 0.045))
        for s in (-1, 1):
            st_.append(brace((-1.55 + s * 0.45, -w_ - 3.95, -0.05), (-1.55 + s * 0.45, -w_ - 0.20, f - 0.12), 0.24))
            st_.append(brace((-1.55 + s * 0.45, -w_ - 3.95, 0.98), (-1.55 + s * 0.45, -w_ - 0.05, f + 0.95), 0.09))
        add("stair", st_, "post")
        # the light in the windows, seen from far away
        self.glow = [E.solid("mi_glow", [(-h + 0.1, s * (h - 0.12), SILL), (h - 0.1, s * (h - 0.12), SILL), (h - 0.1, s * (h - 0.12), HEAD), (-h + 0.1, s * (h - 0.12), HEAD)], [(0, 1, 2, 3)], m["win6"], R, False) for s in (-1, 1)]
        self.glow += [E.solid("mi_glow", [(s * (h - 0.12), -h + 0.13, SILL), (s * (h - 0.12), h - 0.13, SILL), (s * (h - 0.12), h - 0.13, HEAD), (s * (h - 0.12), -h + 0.13, HEAD)], [(0, 1, 2, 3)], m["win6"], R, False) for s in (-1, 1)]
        for o in self.glow:
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        self.halo = HU.halo("mi_towerhalo", (1.0, 0.62, 0.26))
        self._inside(m, R)

    def _inside(self, m, R):
        h, f, ob = HALF, FL, []
        self.inn = ob
        b = lambda x, y, z, a, c, d: (tr((x, y, z)), (a, c, d))    # noqa: E731
        ob.append(BZ.boxes("mi_floorb", [b(-h + 0.085 + 0.1655 * k, 0, f - 0.015, 0.160, 2 * h - 0.06, 0.035) for k in range(26)], m["floor6"], R))
        ob.append(BZ.boxes("mi_under", [b(0, 0, f - 0.045, 2 * h, 2 * h, 0.012)], m["iron6"], R))
        ob.append(BZ.boxes("mi_ceil", [b(-h + 0.12 + 0.2445 * k, 0, self.headz + 0.155, 0.238, 2 * h - 0.14, 0.02) for k in range(18)], m["white6z"], R))
        z = self.top = f + 0.86                                 # the long desk under the window towards the ridge
        ob.append(BZ.boxes("mi_desk", [b(0, h - 0.05 - 0.29, z - 0.018, 2 * h - 0.10, 0.58, 0.036)], m["desk6"], R))
        ob.append(BZ.boxes("mi_deskf", [b(0, h - 0.62, z - 0.075, 2 * h - 0.12, 0.022, 0.075)] + [b(x, h - 0.58, f + 0.40, 0.06, 0.06, 0.80) for x in (-1.98, -0.70, 0.70, 1.98)], m["desk6"], R))
        # the fire finder: a brass ring with a map on an iron foot, in the middle of the room
        e = self.finder = H_empty("mi_finder", R, (0.0, -0.10, f))
        ob += [lathe("mi_ff0", [(0.0, 0.0), (0.24, 0.0), (0.24, 0.03), (0.07, 0.06), (0.05, 0.12), (0.05, 0.86), (0.12, 0.92), (0.34, 0.94), (0.34, 0.965), (0.0, 0.966)], m["iron6"], e, (0, 0, 0), 48)]
        ob += [lathe("mi_ff1", [(0.268, 0.968), (0.335, 0.968), (0.335, 0.992), (0.268, 0.992), (0.268, 0.968)], m["brass6"], e, (0, 0, 0), 96, False), lathe("mi_ff2", [(0.0, 0.971), (0.267, 0.971)], m["leaf6"], e, (0, 0, 0), 60, False)]
        ob += [BZ.boxes("mi_ff3", [b(0, 0.30, 1.085, 0.045, 0.012, 0.19), b(0, -0.30, 1.085, 0.060, 0.012, 0.19), b(0, 0, 0.999, 0.020, 0.60, 0.010)], m["brass6"], e)]
        # a narrow bed with a striped blanket, along the left wall
        ob.append(BZ.boxes("mi_bedf", [b(-h + 0.50, -0.95, f + 0.27, 0.86, 1.95, 0.07)] + [b(-h + 0.50 + s * 0.38, -0.95 + r * 0.92, f + 0.18, 0.06, 0.06, 0.36) for s in (-1, 1) for r in (-1, 1)], m["desk6"], R))
        ob.append(TI._loft("mi_bedb", [(q, a, c, 0.0) for q, a, c in ((0.0, 0.40, 0.94), (0.03, 0.43, 0.965), (0.12, 0.43, 0.965), (0.165, 0.40, 0.94), (0.172, 0.0, 0.0))], m["blanket"], R, 80, 0.35, 0.02, 4))
        ob[-1].location = (-h + 0.50, -0.95, f + 0.305)
        # a small stove, a map between the windows, a stool
        ob += [lathe("mi_stove", [(0.0, 0.0), (0.20, 0.0), (0.21, 0.10), (0.215, 0.52), (0.19, 0.60), (0.0, 0.62)], m["iron6"], R, (1.62, -1.35, f + 0.10), 40), lathe("mi_pipe", [(0.055, 0.0), (0.055, 1.75)], m["iron6"], R, (1.62, -1.35, f + 0.70), 24, False)]
        ob += [lathe("mi_stool", [(0.0, 0.44), (0.17, 0.44), (0.175, 0.455), (0.17, 0.475), (0.0, 0.478)], m["desk6"], R, (0.62, 0.86, f), 40)]
        for k in range(4):
            a = PI / 4 + k * PI / 2
            ob.append(D.tube("mi_stoolg", [V3((0.62 + 0.13 * C(a), 0.86 + 0.13 * S(a), f + 0.45)), V3((0.62 + 0.17 * C(a), 0.86 + 0.17 * S(a), f))], 0.014, m["desk6"], R))
        # things on the desk
        ob += [lathe("mi_mug", [(0.0, 0.0), (0.038, 0.0), (0.041, 0.004), (0.041, 0.088), (0.037, 0.088), (0.037, 0.010), (0.0, 0.009)], m["roof6"], R, (-0.78, h - 0.30, z), 36, False)]
        ob.append(D.tube("mi_mugh", D.bez([V3((-0.738, h - 0.30, z + 0.070)), V3((-0.700, h - 0.30, z + 0.076)), V3((-0.700, h - 0.30, z + 0.018)), V3((-0.739, h - 0.30, z + 0.020))], 14), 0.005, m["roof6"], R))
        self.bulbat = V3((0.0, 0.35, self.headz - 0.16))
        ob.append(D.tube("mi_cord", [self.bulbat + V3((0, 0, 0.30)), self.bulbat + V3((0, 0, 0.07))], 0.004, m["iron6"], R))
        ob.append(lathe("mi_shadel", [(0.028, 0.085), (0.034, 0.080), (0.150, 0.010), (0.155, 0.0), (0.148, 0.004), (0.030, 0.072)], m["green6"], R, tuple(self.bulbat), 48, False))
        self.bulb = lathe("mi_bulbg", [(0.0, -0.045), (0.022, -0.036), (0.030, -0.010), (0.022, 0.020), (0.012, 0.045), (0.0, 0.05)], m["bulb6"], R, tuple(self.bulbat), 24)
        self.bulb.visible_shadow = False
        ob.append(self.bulb)
        # my pack by the door: a bedroll across the top
        e = self.pack = H_empty("mi_mypack", R, (0.86, -h + 0.34, f + 0.02))
        ob += [TI._loft("mi_pk", TI.fine([(0.0, 0.165, 0.085, 0.0), (0.12, 0.180, 0.105, 0.0), (0.42, 0.175, 0.100, 0.0), (0.52, 0.140, 0.080, 0.0), (0.535, 0.02, 0.02, 0.0)], 4), m["canvas"], e, 60, 0.75, 0.06, 2)]
        o = lathe("mi_pkroll", [(0.0, -0.34), (0.030, -0.338), (0.080, -0.333), (0.092, -0.31), (0.090, -0.15), (0.094, 0.0), (0.090, 0.15), (0.092, 0.31), (0.080, 0.333), (0.030, 0.338), (0.0, 0.34)], m["blanket"], e, (0, 0, 0), 40)
        o.location, o.rotation_euler = (0, 0, 0.615), (0, PI / 2, 0)
        ob.append(o)
        ob.append(D.tube("mi_pkloop", D.bez([V3((-0.075, 0.0, 0.700)), V3((-0.070, 0.0, 0.790)), V3((0.070, 0.0, 0.790)), V3((0.075, 0.0, 0.700))], 20), 0.0075, m["bootl"], e))
        for s in (-1, 1):
            q = lathe("mi_pkband", [(0.0935, -0.014), (0.0985, -0.012), (0.0985, 0.012), (0.0935, 0.014)], m["bootl"], e, (0, 0, 0), 40, False)
            q.location, q.rotation_euler = (s * 0.19, 0, 0.615), (0, PI / 2, 0)
            ob.append(q)

    def set(self, on, light=0.0, inside=False, cam=None, pack=True):
        show(self.out, on), show(self.inn, on and inside), show(self.glow, on and not inside)
        if on and inside:
            show(fam(self.pack)[1:], pack)
        self.m["win6k"].inputs["Emission Strength"].default_value = 1.15 * light + 0.006
        self.m["bulb6k"].inputs["Emission Strength"].default_value = 9.0 * light
        if on and cam is not None and light > 0.01 and not inside:
            c = V3((0, 0, FL + 1.55))
            d = (V3(cam) - c).normalized()
            self.halo(c + d * 3.6, cam, 6.0, 0.30 * light)
        else:
            self.halo((0, 0, -300), (0, 0, 0), 1.0, 0.0)


# ---------------------------------------------------------------- the logbooks
class Book:
    """A logbook lying open or shut. set(M, open 0..1, leaf 0..1 (a page on its way over), pic of the right page, pic under the leaf). Origin: middle of the spine, on the table; the reader sits at -Y."""
    PW, PH, TH = 0.205, 0.287, 0.018

    def __init__(self, m, name, cloth):
        self.m, self.n = m, name
        R = self.root = H_empty(name)
        w, h, t = self.PW, self.PH, self.TH
        self.cov = []
        for s in (1, -1):
            e = H_empty(f"{name}_c{s}", R)
            self.cov.append((e, BZ.boxes(f"{name}_cov{s}", [(tr((s * (w + 0.006) / 2, 0, 0.0015)), (w + 0.006, h + 0.012, 0.003))], m[cloth], e)))
        self.blk = {}
        for s in (1, -1):                                       # the two stacks of pages, rounded towards the spine
            e = H_empty(f"{name}_b{s}", R)
            n = 22
            P = lambda u: (s * (0.002 + (w - 0.002) * u), 0.0035 + t * (1 - 0.92 * math.exp(-u * 11)) * (1 - 0.10 * u))    # noqa: E731
            rows = [[V3((P(i / n)[0], y, P(i / n)[1])) for i in range(n + 1)] for y in np.linspace(-h / 2, h / 2, 5)]
            uv = [[(((i / n) if s > 0 else 1 - i / n), j / 4) for i in range(n + 1)] for j in range(5)]
            if s < 0:
                rows, uv = [r[::-1] for r in rows], [r[::-1] for r in uv]
            top = BL.sheet(f"{name}_p{s}", rows, uv, m["leaf6"], e)
            ed = []
            for y in (-h / 2, h / 2):
                ed.append([(P(i / n)[0], y, P(i / n)[1]) for i in range(n + 1)])
            vs = [q for r in ed for q in r] + [(a, y, 0.003) for r, y in zip(ed, (-h / 2, h / 2)) for a, _, _ in r]
            k = n + 1
            fs = [(i, i + 1, 2 * k + i + 1, 2 * k + i) for i in range(n)] + [(k + i, k + i + 1, 3 * k + i + 1, 3 * k + i) for i in range(n)] + [(n, k + n, 3 * k + n, 2 * k + n)]
            self.blk[s] = (e, top, E.solid(f"{name}_e{s}", vs, fs, m["edge6"], e, False))
        self.lf = BL.sheet(f"{name}_leaf", [[V3((0, 0, 0))] * 17 for _ in range(5)], [[(i / 16, j / 4) for i in range(17)] for j in range(5)], m["leaf6"], R)
        self.ob = [o for o in fam(R) if o.type in ("MESH", "CURVE")]

    def set(self, M=None, open_=1.0, right="leaf6", left="leaf6", leaf=None, leafpic="leaf6"):
        show(self.ob, M is not None)
        if M is None:
            return
        self.root.matrix_world = M
        a = PI * (1 - open_)                                    # the left half lies on the right one when shut
        self.cov[1][0].matrix_local = tr((0, 0, 0.0015 + (0.036 * (1 - open_)))) @ rot(a, 4, "Y")
        self.blk[-1][0].matrix_local = tr((0, 0, 0.0)) @ rot(a, 4, "Y")
        show([self.blk[-1][1], self.blk[-1][2]], open_ > 0.35)
        self.blk[1][1].data.materials[0], self.blk[-1][1].data.materials[0] = self.m[right], self.m[left]
        show([self.lf], leaf is not None)
        if leaf is not None:
            w, h, t = self.PW, self.PH, self.TH
            b = PI * leaf
            P = []
            for y in np.linspace(-h / 2, h / 2, 5):
                x, z, row = 0.003, 0.006 + t * 0.6, [V3((0.003, y, 0.006 + t * 0.6))]
                for i in range(16):                             # bent like paper pulled by its edge
                    u = i / 15
                    c = b + 0.9 * S(b) * (u - 0.45) * (-1 if leaf < 0.5 else -1)
                    x, z = x + C(c) * w / 16, z + S(c) * w / 16
                    row.append(V3((x, y, max(z, 0.0045 + t * 0.92 + 0.001))))
                P.append(row)
            self.lf.data.vertices.foreach_set("co", np.array([tuple(p) for r in P for p in r], np.float32).ravel())
            self.lf.data.materials[0] = self.m[leafpic]
            self.lf.data.update()

    def at(self, u, v):
        """A place on the right-hand page: u across, v up (0..1), in the world."""
        return self.root.matrix_world @ V3((0.002 + (self.PW - 0.002) * u, (v - 0.5) * self.PH, 0.0035 + self.TH * (1 - 0.92 * math.exp(-u * 11)) * (1 - 0.10 * u)))


class Glasses:
    """What I see through the binoculars: a black card with a round hole. set(cam matrix, k)."""

    def __init__(self, m):
        n = 96
        vs, fs = [], []
        for r in (0.118, 0.122, 0.60):
            vs += [(r * C(2 * PI * i / n), r * S(2 * PI * i / n), 0) for i in range(n)]
        for j in range(2):
            fs += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
        self.o = E.solid("mi_glasses", vs, fs, m["mask6"], None, False)
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False

    def set(self, M=None, lens=170.0, k=0.90, dx=0.0):
        self.o.hide_render = self.o.hide_viewport = M is None
        if M is not None:                                       # the hole is k of the picture's width wide
            half = 20.25 / 2 / lens
            self.o.matrix_world = M @ tr((dx * half, 0, -1.0)) @ Matrix.Scale(k * half / 0.118, 4)


class Binocs:
    """Binoculars. They look along +Y; the eyepieces are at y = 0. set(M)."""

    def __init__(self, m):
        R = self.root = H_empty("mi_binocs")
        for s in (-1, 1):
            o = lathe("mi_bn", [(0.0, 0.004), (0.012, 0.004), (0.014, 0.0), (0.021, 0.0), (0.0215, 0.022), (0.017, 0.026), (0.018, 0.050), (0.027, 0.062), (0.028, 0.100), (0.0255, 0.106), (0.0255, 0.138), (0.0285, 0.142), (0.0285, 0.160), (0.025, 0.162), (0.024, 0.152), (0.0, 0.150)], m["iron6"], R, (0, 0, 0), 48)
            o.location, o.rotation_euler = (s * 0.034, 0, 0), (-PI / 2, 0, 0)
            q = lathe("mi_bnr", [(0.0287, 0.146), (0.0293, 0.146), (0.0293, 0.154), (0.0287, 0.154)], m["brass6"], R, (0, 0, 0), 48, False)
            q.location, q.rotation_euler = (s * 0.034, 0, 0), (-PI / 2, 0, 0)
        BZ.boxes("mi_bnb", [(tr((0, 0.082, 0.006)), (0.036, 0.060, 0.012)), (tr((0, 0.124, 0.002)), (0.030, 0.014, 0.014))], m["iron6"], R)
        o = lathe("mi_bnw", [(0.0, 0.0), (0.0085, 0.0), (0.0085, 0.022), (0.0, 0.022)], m["brass6"], R, (0, 0, 0), 24)
        o.location, o.rotation_euler = (0, 0.058, 0.012), (-PI / 2, 0, 0)
        self.ob = [o for o in fam(R) if o.type in ("MESH", "CURVE")]

    def set(self, M=None):
        show(self.ob, M is not None)
        if M is not None:
            self.root.matrix_world = M


class Raven:
    """A black bird that comes and sits down. set(M, flap 0..1, t)."""

    def __init__(self, m):
        R = self.root = H_empty("mi_raven")
        q = m["bird6"]
        TI._loft("mi_rv", [(z, a, a * 0.9, y) for z, a, y in ((-0.22, 0.012, 0.0), (-0.14, 0.045, 0.0), (0.0, 0.072, 0.0), (0.10, 0.060, 0.0), (0.16, 0.044, 0.0), (0.21, 0.040, 0.0), (0.245, 0.020, 0.0), (0.255, 0.0, 0.0))], q, R, 28, 1.0, 0.03, 2)
        o = lathe("mi_rvb", [(0.0, 0.0), (0.016, 0.0), (0.010, 0.035), (0.0, 0.065)], m["iron6"], R, (0, 0, 0.245), 14)
        E.solid("mi_rvt", [(-0.03, 0, -0.18), (0.03, 0, -0.18), (0.055, 0.0, -0.40), (-0.055, 0.0, -0.40)], [(0, 1, 2, 3)], q, R, False)
        self.w = []
        for s in (-1, 1):
            e = H_empty("mi_rvw", R, (s * 0.05, 0, 0.06))
            E.solid("mi_rvwm", [(0, 0, 0.08), (s * 0.20, 0, 0.13), (s * 0.44, 0, 0.02), (s * 0.40, 0, -0.10), (s * 0.30, 0, -0.14), (s * 0.18, 0, -0.17), (0, 0, -0.12)], [(0, 1, 2, 3, 4, 5, 6)], q, e, False)
            self.w.append((s, e))
        self.ob = [o for o in fam(R) if o.type in ("MESH", "CURVE")]

    def set(self, M=None, fly=0.0, t=0.0):
        show(self.ob, M is not None)
        if M is None:
            return
        self.root.matrix_world = M
        for s, e in self.w:                                     # shut: along the body
            e.matrix_local = tr((s * 0.05, 0, 0.06)) @ rot(s * (1 - fly) * 1.35, 4, "Y") @ rot(s * fly * 0.75 * S(15 * t), 4, "Z") @ Matrix.Diagonal((0.55 + 0.45 * fly, 1, 1, 1))


# ---------------------------------------------------------------- me, and the one after me
class MySleeve(ST.Sleeve):
    """My arm: a tan canvas jacket with a rust-red cuff."""

    def __init__(self, name, m, s):
        super().__init__(name, dict(m, gskin=m["skin6"], gnail=m["nail6"], gcoat=m["tan6"], gcape=m["tan6b"], gshirt=m["leaf6"]), s)
        self.cf[0].scale = (1.14, 1.14, 1.0)                    # the sleeve stays inside its cuff


class Boots:
    """My two boots and trouser legs, seen from above. set(M left, M right) (sole on the ground, toe to -Y); objs()."""

    def __init__(self, m, k=1.0):
        self.r, self.leg = [], []
        for s in (-1, 1):
            R = H_empty(f"mi_bt{s}")
            tab = [(-0.150, 0.020, 0.030), (-0.140, 0.036, 0.046), (-0.110, 0.047, 0.060), (-0.070, 0.050, 0.074), (-0.030, 0.046, 0.092), (0.010, 0.041, 0.112), (0.045, 0.041, 0.135)]
            rows = []
            for y, w, h in TI_fine3(tab, 5):                    # across the foot, from the toe to the ankle
                rows.append([V3((w * math.copysign(abs(C(a)) ** 0.80, C(a)) + s * 0.006 * (1 - (y + 0.15) / 0.2), y, 0.024 + (h - 0.012) * max(0.0, S(a)) ** 0.72)) for a in np.linspace(-0.12, PI + 0.12, 26)])
            D.loft(f"mi_bt{s}_vamp", rows, m["bootl"], R, cap=False, closed=False)
            TI._loft(f"mi_bt{s}_heel", TI.fine([(0.022, 0.040, 0.050, 0.075), (0.060, 0.041, 0.056, 0.070), (0.110, 0.043, 0.060, 0.060), (0.160, 0.047, 0.058, 0.055), (0.235, 0.053, 0.060, 0.055), (0.240, 0.050, 0.057, 0.055)], 4), m["bootl"], R, 44, 0.95, 0.03, 3)
            n = 40
            sole = [((0.050 if S(a) < 0 else 0.041) * math.copysign(abs(C(a)) ** 0.8, C(a)) + s * 0.004, (0.146 if S(a) < 0 else 0.136) * math.copysign(abs(S(a)) ** 0.85, S(a)) - 0.008) for a in (2 * PI * i / n for i in range(n))]
            E.solid(f"mi_bt{s}_sole", [(x * 1.06, y * 1.03, 0.0) for x, y in sole] + [(x * 1.06, y * 1.03, 0.026) for x, y in sole], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m["solel"], R, False)
            for j in range(5):
                y, h = -0.060 + 0.027 * j, 0.090 + 0.0158 * j
                D.tube(f"mi_bt{s}_lace", D.bez([V3((-0.027, y + 0.004, h - 0.008)), V3((-0.010, y, h + 0.006)), V3((0.010, y, h + 0.006)), V3((0.027, y + 0.004, h - 0.008))], 8), 0.0030, m["lacel"], R)
            for q in (-1, 1):
                D.tube(f"mi_bt{s}_bow", D.bez([V3((0, 0.055, 0.158)), V3((q * 0.030, 0.030, 0.176)), V3((q * 0.050, 0.020, 0.150)), V3((q * 0.012, 0.050, 0.150))], 12), 0.0028, m["lacel"], R)
            leg = TI._loft(f"mi_bt{s}_leg", TI.fine([(0.170, 0.080, 0.088, 0.060), (0.180, 0.084, 0.092, 0.060), (0.32, 0.080, 0.088, 0.055), (0.55, 0.088, 0.094, 0.040), (0.90, 0.100, 0.108, 0.030)], 6), m["denim6"], R, 60, 0.95, 0.12, 5 + s, cap=False)
            leg.parent = None
            me = leg.data
            q = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", q)
            q = q.reshape(-1, 3)
            self.leg.append((leg, q, np.interp(q[:, 2], (0.170, 0.55, 0.90), (0.060, 0.040, 0.030))))
            self.r.append(R)
        self.ct = H_empty("mi_btcoat")                          # the hem of my jacket: without it the legs would end in the air
        TI._loft("mi_btcoat_", TI.fine([(0.0, 0.205, 0.150, 0.0), (0.02, 0.215, 0.160, 0.0), (0.16, 0.212, 0.158, 0.0), (0.42, 0.205, 0.150, 0.03), (0.60, 0.200, 0.145, 0.06)], 6), m["tan6"], self.ct, 80, 0.88, 0.10, 6)
        lathe("mi_btbtn", [(0.0, 0.006), (0.010, 0.005), (0.013, 0.0), (0.0, -0.002)], m["bootl"], self.ct, (0, 0, 0), 24).matrix_local = tr((0.012, -0.165, 0.16)) @ rot(PI / 2, 4, "X")
        self.ob = [o for R in self.r + [self.ct] for o in fam(R) if o.type in ("MESH", "CURVE")] + [q[0] for q in self.leg]

    def set(self, a=None, b=None, coat=None):
        show(fam(self.ct)[1:], coat is not None)
        if coat is not None:
            self.ct.matrix_world = coat
        for R, M in zip(self.r, (a, b)):
            show([o for o in fam(R) if o.type in ("MESH", "CURVE")], M is not None)
            if M is not None:
                R.matrix_world = M
        for (o, q, yc), M, s in zip(self.leg, (a, b), (-1, 1)):   # the trouser leg runs from the ankle to the hip under my jacket; a lifted foot bends the knee forward
            show([o], M is not None)
            if M is None:
                continue
            A = np.array(M @ V3((0, 0.060, 0.170)))
            Hp = np.array((coat or M @ tr((0, 0.06, 0.78))) @ V3((s * 0.098, 0.010, 0.150)))
            d = float(np.linalg.norm(Hp - A))
            K_ = (A + Hp) / 2 + np.array((0.0, -1.0, 0.0)) * (0.030 + math.sqrt(max(0.0, 0.395 ** 2 - (d / 2) ** 2)) * 0.9)
            c = 2 * K_ - (A + Hp) / 2
            u = np.clip((q[:, 2] - 0.170) / 0.73, 0, 1)[:, None]
            P = (1 - u) ** 2 * A + 2 * u * (1 - u) * c + u ** 2 * Hp
            T_ = 2 * (1 - u) * (c - A) + 2 * u * (Hp - c)
            T_ /= np.linalg.norm(T_, axis=1)[:, None]
            X = np.array((1.0, 0.0, 0.0)) - T_ * T_[:, :1]
            X /= np.linalg.norm(X, axis=1)[:, None]
            v = P + X * q[:, :1] + np.cross(T_, X) * (q[:, 1] - yc)[:, None]
            o.data.vertices.foreach_set("co", v.ravel())
            o.data.update()

    def objs(self):
        return self.ob


def TI_fine3(tab, k):
    t = np.linspace(0, len(tab) - 1, (len(tab) - 1) * k + 1)
    return [tuple(float(np.interp(u, range(len(tab)), [q[c] for q in tab])) for c in range(3)) for u in t]


class Walker:
    """Me as my own shadow sees me: a man with a pack and a bedroll. Only the light meets him. set(M, s metres walked)."""

    def __init__(self, m):
        self.g = BL.Gent(m, "mi_me", 1.08, "tan6", "denim6", "hairm", 0.0, 7, False)
        e = self.pk = H_empty("mi_wpack")
        TI._loft("mi_wpk", TI.fine([(0.0, 0.165, 0.085, 0.0), (0.12, 0.180, 0.105, 0.0), (0.42, 0.175, 0.100, 0.0), (0.52, 0.140, 0.080, 0.0)], 4), m["canvas"], e, 40, 0.75, 0.05, 2)
        o = lathe("mi_wroll", [(0.0, -0.34), (0.080, -0.335), (0.092, -0.30), (0.092, 0.30), (0.080, 0.335), (0.0, 0.34)], m["blanket"], e, (0, 0, 0), 32)
        o.location, o.rotation_euler = (0, 0, 0.615), (0, PI / 2, 0)

    def obs(self):
        q = [o for o in self.g.parts() if o.type in ("MESH", "CURVE")] + [o for o in fam(self.pk) if o.type in ("MESH", "CURVE")]
        return list(dict.fromkeys(q))

    def set(self, M=None, s=0.0, seen=False):
        if M is None:
            self.g.hide(), show(fam(self.pk)[1:], False)
            return
        self.g.walk(M, s)
        show(fam(self.pk)[1:], True)
        self.pk.matrix_world = M @ tr((0, 0.215, 0.96))
        for o in self.obs():
            o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = seen


def pencil(m):
    """A red pencil; the point at the origin, the rest along +Z."""
    R = H_empty("mi_pencil")
    lathe("mi_pc", [(0.0, 0.0), (0.0008, 0.002), (0.0036, 0.018), (0.0038, 0.160), (0.0036, 0.168), (0.0, 0.168)], m["pencil"], R, (0, 0, 0), 12)
    lathe("mi_pcl", [(0.0, -0.0002), (0.0010, 0.0022), (0.0020, 0.0085), (0.0, 0.0085)], m["lead6"], R, (0, 0, 0), 10)
    return R


def herarm(m, name="he", s=1):
    """The next lookout's hand: a dark green wool sleeve."""
    q = dict(m, gskin=m["wskin"], gnail=m["wnail"], gcoat=m["cloth10"], gcape=m["cloth10"], gshirt=m["leaf6"])
    return ST.Sleeve(name, q, s)

"""EP84: the top of a Scottish mountain above a sea of fog, a hiker in a red hat, a village under it, and somebody forty yards tall who looks at all of it.
The rock on the top is the origin. She looks down -Y, into the fog, with the low sun at her back (+Y); he stands down there, his head as high as the rock.
Metres everywhere; he himself is built like a man of 1.75 and enlarged by K. x = 1000 the path, 2000 the glen, 3000 the village, 5000 her kitchen."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import barbe as A
import basso as BS
import bengal as B
import birch as BI
import boskop as BK
import boto as BT
import breizh as BZ
import detail as D
import eire as E
import fuente as FU
import gott as GT
import hag as H
import heath as HE
import hunan as HU
import khlong as KH
import mirador as MI
import murmur as MU
import ruban as RU
import salar as SA
import station as Q
import timber as TI
import umi as U
import varde as VD
import village as V
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
K = 20.6                                                        # how much bigger than a man he is
FOG = MI.FOG                                                    # -13: the top of the fog
PATHX, GLENX, TOWNX, ROOMX = 1000.0, 2000.0, 3000.0, 5000.0


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- materials
def _keys(ramp, keys):
    e = ramp.color_ramp.elements
    while len(e) > 2:
        e.remove(e[1])
    e[0].position, e[0].color = keys[0][0], (*keys[0][1], 1)
    e[1].position, e[1].color = keys[-1][0], (*keys[-1][1], 1)
    for p, c in keys[1:-1]:
        e.new(p).color = (*c, 1)


def dawnsky(m):
    """The painted evening of the lookout, repainted: a pale gold morning over blue."""
    nt = m["dusk"].node_tree
    r = [q for q in nt.nodes if q.type == "VALTORGB"]
    sun = [q for q in r if q.color_ramp.elements[0].color[0] > 0.7][0]
    dark = [q for q in r if abs(q.color_ramp.elements[0].color[0] - 0.130) < 0.005][0]
    away = [q for q in r if abs(q.color_ramp.elements[0].color[0] - 0.170) < 0.005][0]
    _keys(sun, [(0.0, (0.700, 0.330, 0.170)), (0.060, (0.820, 0.440, 0.215)), (0.115, (0.740, 0.475, 0.310)), (0.200, (0.520, 0.450, 0.440)), (0.340, (0.290, 0.390, 0.520)), (0.60, (0.120, 0.225, 0.400)), (1.0, (0.050, 0.115, 0.280))])
    _keys(away, [(0.0, (0.330, 0.380, 0.480)), (0.070, (0.440, 0.450, 0.530)), (0.150, (0.560, 0.480, 0.540)), (0.290, (0.350, 0.410, 0.550)), (0.60, (0.150, 0.250, 0.430)), (1.0, (0.060, 0.140, 0.310))])
    _keys(dark, [(0.0, (0.070, 0.105, 0.150)), (0.08, (0.060, 0.090, 0.140)), (0.24, (0.024, 0.042, 0.085)), (1.0, (0.008, 0.016, 0.042))])
    for q in nt.nodes:
        if q.type == "MIX_RGB" and not q.inputs[2].is_linked:
            q.inputs[2].default_value = (0.900, 0.520, 0.330, 1)
    for q in m["sun6"].node_tree.nodes:
        if q.type == "VALTORGB":
            _keys(q, [(0.0, (1.30, 0.86, 0.38)), (0.45, (1.40, 1.05, 0.58)), (1.0, (1.45, 1.22, 0.86))])


def heather(name="mn_earth"):
    """Straw, heather and moss; "rock" on the points: grey granite; "path" on them: trodden gravel."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc = N("TexCoord")

    def noise_(scale, det, keys):
        q, r = N("TexNoise"), N("ValToRGB")
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = scale, det
        ln(tc.outputs["Object"], q.inputs["Vector"]), ln(q.outputs["Fac"], r.inputs[0])
        _keys(r, keys)
        return r.outputs[0]
    g = noise_(0.55, 9, [(0.30, (0.150, 0.145, 0.060)), (0.46, (0.300, 0.250, 0.110)), (0.56, (0.215, 0.115, 0.150)), (0.72, (0.150, 0.075, 0.115))])
    e = noise_(1.5, 9, [(0.30, (0.190, 0.185, 0.190)), (0.52, (0.330, 0.320, 0.315)), (0.72, (0.430, 0.400, 0.380))])
    p = noise_(7.0, 7, [(0.30, (0.300, 0.265, 0.225)), (0.70, (0.460, 0.415, 0.360))])
    for nm, col in (("rock", e), ("path", p)):
        at, mx = N("Attribute"), N("MixRGB")
        at.attribute_name = nm
        ln(at.outputs["Fac"], mx.inputs[0]), ln(g, mx.inputs[1]), ln(col, mx.inputs[2])
        g = mx.outputs[0]
    ln(g, b.inputs["Base Color"])
    f1, bp = N("TexNoise"), N("Bump")
    f1.inputs["Scale"].default_value, f1.inputs["Detail"].default_value = 7.0, 9
    ln(tc.outputs["Object"], f1.inputs["Vector"]), ln(f1.outputs["Fac"], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.6, 0.07
    ln(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.95, 0.10
    return m


def veil(m, lst):
    """The fog between him and the eye: mixes a flat colour over a material. Sockets (strength, colour) are appended to lst."""
    nt = m.node_tree
    ou = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL")
    was = ou.inputs["Surface"].links[0].from_socket
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    mx, em, ge, sx, mr, ad = N("MixShader"), N("Emission"), N("NewGeometry"), N("SeparateXYZ"), N("MapRange"), N("Math")
    ad.operation, ad.use_clamp = "ADD", True                    # more of it low down, where the fog is thicker
    ln(ge.outputs["Position"], sx.inputs[0]), ln(sx.outputs["Z"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = -14.0, 0.0, 0.0, 0.0
    ln(mr.outputs["Result"], ad.inputs[0])
    ln(ad.outputs[0], mx.inputs[0]), ln(was, mx.inputs[1]), ln(em.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
    ad.inputs[1].default_value = 0.0
    lst.append((ad.inputs[1], em.inputs["Color"], mr.inputs["To Min"]))
    return m


def stoneskin(m, name="mn_skin"):
    """His skin: grey granite, cracked like old mud, pale lichen spots; snow on what looks up (m["skinsnow"]). Object space, a man's size."""
    md = m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, vo, cr, n1, r1, n2, r2, mx, mc, bp, b2, ds = N("TexCoord"), N("TexVoronoi"), N("ValToRGB"), N("TexNoise"), N("ValToRGB"), N("TexNoise"), N("ValToRGB"), N("MixRGB"), N("MixRGB"), N("Bump"), N("Bump"), N("TexNoise")
    ad = N("VectorMath")
    ad.operation = "ADD"
    ds.inputs["Scale"].default_value = 60.0
    ln(tc.outputs["Object"], ds.inputs["Vector"])
    sc_ = N("VectorMath")
    sc_.operation = "SCALE"
    sc_.inputs["Scale"].default_value = 0.012
    ln(ds.outputs["Color"], sc_.inputs[0]), ln(tc.outputs["Object"], ad.inputs[0]), ln(sc_.outputs[0], ad.inputs[1])
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 92.0
    ln(ad.outputs[0], vo.inputs["Vector"]), ln(vo.outputs["Distance"], cr.inputs[0])
    _keys(cr, [(0.0, (0, 0, 0)), (0.040, (1, 1, 1))])
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 42.0, 9
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 26.0, 5
    ln(tc.outputs["Object"], n1.inputs["Vector"]), ln(tc.outputs["Object"], n2.inputs["Vector"]), ln(n1.outputs["Fac"], r1.inputs[0]), ln(n2.outputs["Fac"], r2.inputs[0])
    _keys(r1, [(0.32, (0.130, 0.135, 0.145)), (0.52, (0.215, 0.215, 0.220)), (0.70, (0.300, 0.290, 0.280))])
    _keys(r2, [(0.62, (0, 0, 0)), (0.65, (1, 1, 1))])
    ln(r2.outputs[0], mx.inputs[0]), ln(r1.outputs[0], mx.inputs[1])
    mx.inputs[2].default_value = (0.380, 0.400, 0.310, 1)
    ln(cr.outputs[0], mc.inputs[0]), ln(mx.outputs[0], mc.inputs[2])
    mc.inputs[1].default_value = (0.115, 0.118, 0.115, 1)
    ge, sx, nz, ad2, rs, ms, mm = N("NewGeometry"), N("SeparateXYZ"), N("TexNoise"), N("Math"), N("MapRange"), N("Math"), N("MixRGB")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 34.0, 6
    ln(tc.outputs["Object"], nz.inputs["Vector"]), ln(ge.outputs["True Normal"], sx.inputs[0])
    ad2.operation, ad2.inputs[2].default_value = "MULTIPLY_ADD", 0.0
    ad2.inputs[1].default_value = 0.9
    ln(nz.outputs["Fac"], ad2.inputs[0]), ln(sx.outputs["Z"], ad2.inputs[2])
    rs.inputs["From Min"].default_value, rs.inputs["From Max"].default_value = 1.16, 1.26
    ln(ad2.outputs[0], rs.inputs["Value"])
    ms.operation = "MULTIPLY"
    ln(rs.outputs["Result"], ms.inputs[0]), ln(ms.outputs[0], mm.inputs[0]), ln(mc.outputs[0], mm.inputs[1])
    md["skinsnow"], mm.inputs[2].default_value = ms.inputs[1], (0.80, 0.83, 0.88, 1)
    ms.inputs[1].default_value = 0.0
    ln(mm.outputs[0], b.inputs["Base Color"])
    ln(cr.outputs[0], bp.inputs["Height"]), ln(n1.outputs["Fac"], b2.inputs["Height"]), ln(b2.outputs[0], bp.inputs["Normal"]), ln(bp.outputs[0], b.inputs["Normal"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value, b2.inputs["Strength"].default_value, b2.inputs["Distance"].default_value = 0.6, 0.04, 0.8, 0.09
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.95, 0.12
    return m


def rings(name="mn_glory"):
    """The ring of colours round a head on the fog. Returns (material, strength); the disc has radius 1."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, le, rp, em, tp, ad, ou = N("TexCoord"), N("VectorMath"), N("ValToRGB"), N("Emission"), N("BsdfTransparent"), N("AddShader"), N("OutputMaterial")
    le.operation = "LENGTH"
    ln(tc.outputs["Object"], le.inputs[0]), ln(le.outputs["Value"], rp.inputs[0])
    _keys(rp, [(0.0, (0.10, 0.09, 0.07)), (0.18, (0.15, 0.13, 0.09)), (0.30, (0.62, 0.36, 0.10)), (0.37, (0.60, 0.12, 0.08)), (0.44, (0.16, 0.10, 0.34)), (0.51, (0.05, 0.26, 0.42)), (0.58, (0.12, 0.36, 0.16)), (0.65, (0.46, 0.34, 0.08)), (0.72, (0.40, 0.10, 0.08)),
               (0.80, (0.08, 0.07, 0.16)), (0.88, (0.03, 0.08, 0.06)), (1.0, (0.0, 0.0, 0.0))])
    ln(rp.outputs[0], em.inputs["Color"]), ln(tp.outputs[0], ad.inputs[0]), ln(em.outputs[0], ad.inputs[1]), ln(ad.outputs[0], ou.inputs["Surface"])
    return m, em.inputs["Strength"]


def mats():
    m = FU.mats()
    dawnsky(m)
    n, g, met = D.mat, Q.gloss, BI._metal
    m["mn_earth"] = heather()
    m["mn_stone"] = n("mn_stone", (0.330, 0.320, 0.315), 0.95, (0.200, 0.195, 0.200), 1.6, 0.7)
    m["mn_stone2"] = n("mn_stone2", (0.400, 0.360, 0.330), 0.95, (0.270, 0.245, 0.235), 1.9, 0.7)
    m["mn_grass"], m["mn_grass2"], m["mn_bell"] = n("mn_grass", (0.420, 0.340, 0.150), 0.9, (0.320, 0.250, 0.100), 4, 0.1), n("mn_grass2", (0.230, 0.220, 0.095), 0.9, (0.160, 0.160, 0.070), 4, 0.1), n("mn_bell", (0.330, 0.130, 0.250), 0.9, (0.230, 0.085, 0.170), 5, 0.1)
    m["mn_snow"] = n("mn_snow", (0.780, 0.800, 0.840), 0.9, (0.700, 0.730, 0.790), 6, 0.15)
    # her
    m["mn_red"], m["mn_redp"] = n("mn_red", (0.640, 0.030, 0.026), 0.95, (0.480, 0.018, 0.018), 260, 0.30), n("mn_redp", (0.700, 0.040, 0.034), 0.95, (0.540, 0.022, 0.022), 40, 0.1)
    m["mn_jack"], m["mn_jack2"] = g(n("mn_jack", (0.050, 0.170, 0.190), 0.55, (0.038, 0.140, 0.160), 5, 0.05), 0.5, 0.35), g(n("mn_jack2", (0.560, 0.400, 0.120), 0.6, (0.480, 0.340, 0.100), 5, 0.05), 0.5, 0.3)
    m["mn_trou"], m["mn_pack"] = n("mn_trou", (0.105, 0.100, 0.110), 0.9, (0.075, 0.072, 0.082), 240, 0.3), n("mn_pack", (0.330, 0.340, 0.250), 0.85, (0.270, 0.280, 0.200), 180, 0.35)
    m["mn_boot"], m["mn_hair"] = g(n("mn_boot", (0.200, 0.100, 0.045), 0.6, (0.140, 0.066, 0.028), 14, 0.3), 0.55, 0.3), n("mn_hair", (0.300, 0.120, 0.040), 0.45, (0.200, 0.072, 0.022), 300, 0.1)
    m["mn_strap"], m["mn_buck"] = n("mn_strap", (0.060, 0.062, 0.060), 0.9), met(n("mn_buck", (0.56, 0.56, 0.54), 0.3), 0.9)
    m["mn_cup"] = g(n("mn_cup", (0.340, 0.620, 0.500), 0.3, (0.310, 0.580, 0.465), 6, 0.0), 0.25, 0.5)
    m["mn_tea"] = g(n("mn_tea", (0.150, 0.058, 0.018), 0.12), 0.1, 0.5)
    m["mn_blank"] = VD.stripes("mn_blank", [(0.620, 0.480, 0.250), (0.200, 0.300, 0.300), (0.620, 0.480, 0.250), (0.420, 0.190, 0.120)], 0.24, "Z", 0.06)
    # bread, paper
    m["mn_bread"], m["mn_crust"] = n("mn_bread", (0.700, 0.520, 0.300), 0.95, (0.600, 0.420, 0.220), 60, 0.6), n("mn_crust", (0.330, 0.160, 0.060), 0.8, (0.250, 0.115, 0.040), 20, 0.4)
    m["mn_chee"], m["mn_sal"] = g(n("mn_chee", (0.820, 0.560, 0.140), 0.5), 0.4, 0.4), n("mn_sal", (0.170, 0.340, 0.070), 0.6, (0.260, 0.440, 0.120), 12, 0.3)
    m["mn_wax"] = g(n("mn_wax", (0.760, 0.730, 0.640), 0.55, (0.700, 0.665, 0.570), 14, 0.35), 0.45, 0.3)
    # the sign, wood
    m["mn_sign"] = BS.image("mn_signm", "munro_sign.jpg", 1.0, 0.80, 0.10, 0.10)
    m["mn_post"], m["mn_wood"] = U._wood("mn_postm", (0.300, 0.230, 0.165), (0.200, 0.150, 0.105), "z", 1.3, 0.6), U._wood("mn_woodm", (0.420, 0.270, 0.150), (0.330, 0.205, 0.110), "x", 1.6, 0.2)
    # him: lichen, stone, moss
    m["fogs"] = []
    for k, a, b, sc_, bu in (("mn_lich", (0.370, 0.390, 0.360), (0.220, 0.240, 0.230), 3.0, 0.2), ("mn_lich2", (0.300, 0.350, 0.170), (0.190, 0.230, 0.110), 3.0, 0.2), ("mn_hide", (0.270, 0.285, 0.240), (0.180, 0.195, 0.165), 5.0, 0.6),
                               ("mn_nail", (0.420, 0.410, 0.400), (0.300, 0.295, 0.290), 60.0, 0.4), ("mn_moss", (0.105, 0.135, 0.040), (0.065, 0.090, 0.028), 160.0, 0.9)):
        m[k] = veil(n(k, a, 0.95, b, sc_, bu), m["fogs"])
    m["mn_skin"] = veil(stoneskin(m), m["fogs"])
    m["mn_pine"] = veil(n("mn_pine", (0.050, 0.105, 0.045), 0.9, (0.030, 0.070, 0.032), 9, 0.4), m["fogs"])
    m["mn_frin"] = n("mn_frin", (0.330, 0.350, 0.330), 0.95, (0.170, 0.190, 0.190), 3.0, 0.2)
    m["mn_glory"], m["gloryk"] = rings()
    # the village
    for k, c in (("mn_white", (0.700, 0.690, 0.660)), ("mn_yell", (0.860, 0.560, 0.085)), ("mn_grey", (0.420, 0.420, 0.410)), ("mn_blue", (0.330, 0.450, 0.520)), ("mn_pink", (0.660, 0.440, 0.400)), ("mn_kirk", (0.340, 0.320, 0.300))):
        m[k] = n(k, c, 0.92, tuple(0.84 * q for q in c), 1.3, 0.20)
    m["mn_slate"], m["mn_slate2"] = g(n("mn_slate", (0.085, 0.092, 0.108), 0.55, (0.055, 0.060, 0.074), 1.1, 0.3), 0.5, 0.3), g(n("mn_slate2", (0.070, 0.076, 0.092), 0.55, (0.046, 0.050, 0.064), 1.3, 0.3), 0.5, 0.3)
    m["mn_frame"], m["mn_pot"], m["mn_road"] = n("mn_frame", (0.760, 0.750, 0.720), 0.6), n("mn_pot", (0.420, 0.200, 0.110), 0.9), g(n("mn_road", (0.075, 0.078, 0.085), 0.42, (0.050, 0.052, 0.058), 1.7, 0.15), 0.35, 0.4)
    m["mn_door"], m["mn_door2"] = g(n("mn_door", (0.040, 0.150, 0.180), 0.5), 0.4, 0.4), g(n("mn_door2", (0.110, 0.130, 0.120), 0.5), 0.4, 0.4)
    m["mn_gold"] = BS._lit(met(n("mn_gold", (1.0, 0.62, 0.16), 0.3), 0.9), (1.0, 0.55, 0.12), 0.10)
    m["mn_iron"] = n("mn_iron", (0.030, 0.034, 0.038), 0.6)
    m["mn_lawn"] = n("mn_lawn", (0.085, 0.125, 0.050), 0.95, (0.140, 0.150, 0.070), 0.7, 0.5)
    lastmats(m)
    return m


# ---------------------------------------------------------------- the top
def tz(x, y):
    """Height of the ground: a flat slab for her, a cliff towards the fog (-Y), the long back of the mountain behind (+Y)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n1, n2, n3 = HU.nz(x.ravel(), y.ravel(), 0.045, 61.0).reshape(x.shape), HU.nz(x.ravel(), y.ravel(), 0.16, 62.0).reshape(x.shape), HU.nz(x.ravel(), y.ravel(), 0.55, 63.0).reshape(x.shape)
    r = np.hypot(x, y * 0.92)
    front = -26.0 * sm((-y - 2.6 - 0.9 * n2) / 13.0) - 0.9 * np.clip(-y - 15, 0, 99)
    side = -13.0 * sm((np.abs(x) - 5.2 - 1.6 * n1) / 22.0) - 0.42 * np.clip(np.abs(x) - 24, 0, 200)
    back = -0.17 * np.clip(y - 3.0, 0, 26) - 0.46 * np.clip(y - 29, 0, 200)
    z = front + side + back
    z = z + (2.2 * n1 + 0.9 * n2 + 0.22 * n3) * sm((r - 2.6) / 6.0)
    z = z + (0.55 * np.sin(z * 2.3) / 2.3) * sm((-y - 2.0) / 3.0)       # ledges in the cliff
    return np.maximum(z, -46.0)


def tz1(x, y):
    return float(tz(np.array([float(x)]), np.array([float(y)]))[0])


SEAT = V3((0.0, 0.46, 0.0))                                     # the stone she sits on, its middle


def boulder(rng, name, at, size, m, turn=0.0, flat=0.7, par=None, tilt=0.0):
    o = D.put(D.rock_mesh(rng, m, flat), at[0], at[1], at[2], size, turn, tilt)
    o.name = name
    if par is not None:
        o.parent = par
    return o


class Top:
    """The summit: rock, heather, the cairn, her stone, the sign. set(on); snow(k) 0..1 lets the snow lie."""

    def __init__(self, m, rng):
        r = self.root = H.empty("mn_top")

        def land(name, x0, x1, y0, y1, nx, ny, up=0.0, sink=0.0, hole=None, mat="mn_earth"):
            u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
            x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
            z = tz(x, y) + up
            if hole:
                a0, a1, b0, b1 = hole
                z = z - 0.9 * ((x > a0 + 2) & (x < a1 - 2) & (y > b0 + 2) & (y < b1 - 2))
            if sink:
                e = np.minimum(np.minimum(u, 1 - u) * (x1 - x0), np.minimum(v, 1 - v) * (y1 - y0))
                z = z - sink * (1 - sm(e / 1.4))
            gx, gy = np.gradient(tz(x, y), y[:, 0], axis=0), np.gradient(tz(x, y), x[0], axis=1)
            st = np.hypot(gx, gy)
            rk = np.clip(sm((st - 0.42) / 0.35) * np.where(y > -3.0, 1.0, sm((HU.nz(x.ravel(), y.ravel(), 0.42, 74.0).reshape(x.shape) + 0.02) / 0.16)) + sm((2.5 - np.hypot(x, y)) / 0.8) + sm((HU.nz(x.ravel(), y.ravel(), 0.23, 71.0).reshape(x.shape) - 0.34) / 0.12), 0, 1)
            pth = sm((0.60 - np.abs(x - trackx(y)) + 0.16 * HU.nz(x.ravel(), y.ravel(), 1.1, 72.0).reshape(x.shape)) / 0.30) * (y > 2.2)
            o = SA.gridfast(name, x, y, z, m[mat], dict(rock=rk, path=pth))
            o.parent = r
            return o
        land("mn_land", -190, 190, -60, 190, 210, 150, hole=(-16, 16, -18, 40))
        land("mn_near", -16, 16, -18, 40, 260, 440, 0.03, 0.8)
        self.white = land("mn_white_", -16, 16, -17, 34, 230, 370, 0.0, 0.7, None, "mn_snow")
        q = random.Random(5)
        rocks = [D.rock_mesh(random.Random(60 + k), m[("mn_stone", "mn_stone2")[k % 2]], 0.75) for k in range(7)]
        lots = [[] for _ in rocks]
        for _ in range(620):
            x, y = q.uniform(-26, 26), q.uniform(-16, 60)
            s = q.uniform(0.10, 0.62) ** 1.5 * 1.6
            if math.hypot(x, y) < 2.0 + s or abs(x - trackx(y)) < 0.7 + s and y > 0:
                continue
            lots[q.randrange(7)].append((x, y, tz1(x, y) + 0.05 * s, s, q.uniform(0, 6.3), q.uniform(-0.3, 0.3)))
        for k, (me, sp) in enumerate(zip(rocks, lots)):
            D.merged(f"mn_rk{k}", me, sp).parent = r
        big = [((-2.5, -1.2, -0.25), (1.1, 0.9, 0.75)), ((2.7, -1.0, -0.30), (1.2, 1.0, 0.80)), ((-3.9, 1.3, -0.1), (1.0, 1.2, 0.7)), ((0.2, -2.2, -0.75), (2.1, 1.0, 0.75)), ((-1.6, -2.5, -1.3), (1.4, 1.0, 1.1)), ((1.9, -2.7, -1.5), (1.5, 1.1, 1.2)),
               ((-0.3, -3.6, -3.0), (2.0, 1.2, 1.8)), ((3.6, -3.4, -3.6), (1.8, 1.4, 2.0)), ((-3.6, -3.2, -3.2), (1.7, 1.4, 1.9)), ((1.2, -5.0, -6.2), (2.4, 1.6, 2.6)), ((-2.4, -5.2, -6.8), (2.3, 1.7, 2.6))]
        for k, (p, s) in enumerate(big):
            boulder(random.Random(80 + k), f"mn_bg{k}", p, s, m[("mn_stone", "mn_stone2")[k % 2]], 0.7 * k, 0.8, r)
        # what she stands on, what she sits on
        bed = [[(C(a) * w * 1.25, S(a) * w * 0.95 - 0.1, z + 0.02 * S(3 * a + z * 9)) for a in [2 * PI * i / 40 for i in range(40)]] for w, z in ((0.0001, 0.0), (0.9, 0.0), (1.25, -0.012), (1.42, -0.09), (1.50, -0.30), (1.44, -0.70))]
        D.loft("mn_slab", bed, m["mn_stone"], r)
        self.seat = lathe("mn_seat", MI.round6([(0.0001, 0.42), (0.26, 0.42), (0.335, 0.385), (0.37, 0.28), (0.385, 0.10), (0.36, -0.06)], 4), m["mn_stone2"], r, (0, 0, 0), 44, False)
        for v in self.seat.data.vertices:
            k = 1 + 0.10 * noise.noise(v.co * 3.1) + 0.03 * noise.noise(v.co * 11)
            v.co.x, v.co.y = v.co.x * k * 1.18, v.co.y * k * 0.92
            v.co.z += 0.018 * noise.noise(v.co * 5 + V3((4, 0, 0))) * (v.co.z > 0.3)
        self.seat.matrix_local = tr(SEAT)
        # the cairn: stones on stones
        z, w = 0.0, 0.62
        cq = random.Random(31)
        for j in range(9):
            n_ = max(1, int(round(6.2 * w / 0.40)))
            for i in range(n_):
                a = 2 * PI * (i + 0.5 * (j % 2)) / n_ + cq.uniform(-0.2, 0.2)
                d = 0.0 if n_ == 1 else w * 0.62
                boulder(random.Random(200 + 13 * j + i), "mn_cn", (3.55 + C(a) * d, 0.70 + S(a) * d, z - 0.06), (0.25 * cq.uniform(0.85, 1.1), 0.21 * cq.uniform(0.9, 1.1), 0.115), m[("mn_stone", "mn_stone2")[cq.randrange(2)]], a + PI / 2, 0.85, r, cq.uniform(-0.12, 0.12))
            z, w = z + 0.135, w * 0.87
        # heather and grass
        g = [D.tuft(random.Random(3), m["mn_grass"], 26, 0.30, 0.5), D.tuft(random.Random(4), m["mn_grass2"], 22, 0.22, 0.6), D.tuft(random.Random(6), m["mn_bell"], 40, 0.17, 0.4)]
        self.sway = []
        for j, me in enumerate(g):
            sp = []
            for _ in range((5200, 3600, 4200)[j]):
                x, y = q.gauss(0, 8.5), q.uniform(-3.2, 38) if q.random() < 0.55 else q.uniform(-3.2, 12)
                if math.hypot(x, y) < 1.65 or abs(x - trackx(y)) < 0.62 and y > 1.5 or math.hypot(x - 3.55, y - 0.70) < 0.8 or math.hypot(x + 2.3, y - 0.5) < 0.45 and y < 0.7 or (noise.noise(V3((x * 0.35, y * 0.35, j * 5.0))) < (-0.02, 0.02, 0.04)[j]):
                    continue
                sp.append((x, y, tz1(x, y) + 0.02, q.uniform(0.6, 1.3), q.uniform(0, 6.3)))
            for _ in range((2600, 1700, 2600)[j]):              # and down the slope, on his side
                x, y = q.gauss(0, 7.0), q.uniform(-15.5, -3.0)
                if noise.noise(V3((x * 0.35, y * 0.35, j * 5.0))) > (-0.04, 0.0, 0.0)[j]:
                    sp.append((x, y, tz1(x, y) + 0.04, q.uniform(0.6, 1.3), q.uniform(0, 6.3)))
            o = W.scatter(f"mn_gr{j}", me, sp)
            o.parent = r
            self.sway.append(o)
        self.sign = sign(m, r)
        self.all = fam(r)
        self.set(True)
        self.snow(0.0)

    def set(self, on, t=0.0, wind=1.0):
        show(self.all, on)
        if on:
            for i, o in enumerate(self.sway):
                q = bpy.data.objects.get(o.name + "_one")
                if q:
                    q.hide_render = q.hide_viewport = False
                    q.rotation_euler = (0.07 * wind * S(2.1 * t + i) + 0.03 * wind * S(5.3 * t + 2 * i), 0.06 * wind * S(1.6 * t + 0.7 * i), 0)

    def snow(self, k):
        self.white.location.z = -0.30 + 0.36 * k
        self.white.hide_render = self.white.hide_viewport = k < 0.01


def trackx(y):
    return 0.25 + 1.5 * np.sin(np.asarray(y, float) * 0.21 - 0.5) + 0.72


SIGN = V3((-2.30, 0.70, -0.06))                                   # where the sign stands


def sign(m, par):
    """Two posts and a board, a little crooked; the writing faces -Y."""
    e = H.empty("mn_signr", par)
    e.matrix_local = tr(SIGN) @ rot(0.10, 4, "Z") @ rot(0.025, 4, "Y")
    for s in (-1, 1):
        bx("mn_sp", (s * 0.36, 0.030, 0.55), (0.075, 0.060, 1.62), m["mn_post"], e, 0.008)
    bx("mn_sb", (0, 0.0, 1.02), (0.92, 0.036, 0.66), m["mn_post"], e, 0.006)
    VD.leaflet("mn_sf", [(-0.445, -0.0192, 0.705), (0.445, -0.0192, 0.705), (0.445, -0.0192, 1.335), (-0.445, -0.0192, 1.335)], [(0, 0), (1, 0), (1, 1), (0, 1)], m["mn_sign"], e)
    for s in (-1, 1):
        for z in (0.78, 1.26):
            lathe("mn_sn", [(0.0001, 0.004), (0.010, 0.003), (0.012, 0.0)], m["mn_buck"], e, (0, 0, 0), 12, False).matrix_local = tr((s * 0.36, -0.0196, z)) @ rot(PI / 2, 4, "X")
    return e


class Peaks:
    """Other mountains standing in the fog, one behind the other, each paler. set(on, near, far)."""

    def __init__(self, m):
        self.ob = []
        for j, (y, h, k) in enumerate(((300, 17, 0.0), (430, 34, 0.28), (600, 52, 0.55), (800, 78, 0.80))):
            q = D.mat(f"mn_peak{j}", (0.2, 0.25, 0.32), 1.0)
            q.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
            for s in (1, -1):
                xs = np.linspace(-1000, 1000, 340)
                z = []
                for x in xs:
                    f = lambda w, o: 1 - 2 * abs(noise.noise(V3((x * w + o, 3.1 * j + s, 1.7))))    # noqa: E731
                    z.append(FOG + h * (0.62 * f(0.0042, 9 * j) + 0.30 * f(0.0105, 4) + 0.10 * f(0.028, 7) + 0.035 * f(0.09, 2) - 0.18) * (1.0 if s < 0 else 0.10 + 0.90 * float(sm((abs(x / y + 0.012) - 0.035) / 0.11))) - (0.0 if s < 0 else 1.5))
                vs = [(float(x), 0, float(a)) for x, a in zip(xs, z)] + [(float(x), 0, FOG - 40) for x in xs]
                n = len(xs)
                o = E.solid(f"mn_pk{j}{'a' if s > 0 else 'b'}", vs, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], q, None, False)
                o.matrix_world = tr((0, y if s > 0 else -y * 0.8, 0)) @ rot(0 if s > 0 else PI, 4, "Z")
                o.visible_shadow = False
                self.ob.append((o, q, k))

    def set(self, on, near=(0.170, 0.210, 0.270), far=(0.720, 0.590, 0.470), only=None):
        for o, q, k in self.ob:
            o.hide_render = o.hide_viewport = not on or (only is not None and not o.name.endswith(only))
            if on:
                e = q.node_tree.nodes["Principled BSDF"].inputs
                for l_ in list(e["Base Color"].links):
                    q.node_tree.links.remove(l_)
                e["Base Color"].default_value = (*(a + (b - a) * k for a, b in zip(near, far)), 1)


# ---------------------------------------------------------------- her
class UnaHead(FU.MomHead):
    """Copper hair in a tail, freckles, thirty."""

    def _hair(self, r, m, grey):
        super()._hair(r, m, 0.0)


def _full(v):
    for a, b_, r in (((0.046, -0.050, -0.056), (0.0095, -0.0055, 0.0), 0.032), ((0.040, -0.040, -0.088), (0.0040, -0.0020, 0.004), 0.028), ((0.0, -0.078, -0.098), (0.0, 0.002, 0.004), 0.024)):
        v = RU_bump(v, a, b_, r)
    return v


def RU_bump(v, a, b_, r):
    import soot as SO
    return SO.bump(v, a, b_, r)


class Una(VD.Mor):
    """The hiker: a red hat with a bobble, a teal jacket, a backpack. pose(M, face, hat=True, pack=True, **Gent.pose)."""

    def __init__(self, m):
        import soot as SO
        was, VD.HeadM = VD.HeadM, lambda *a, **k: SO.warped(_full, UnaHead, *a, **k)
        try:
            super().__init__(dict(m, boyskin=m["fu_skin"], nnail=m["fu_nail"], sweat=m["mn_jack"], jeans=m["mn_trou"], hairm=m["mn_hair"], iris=m["fu_iris"], sock=m["mn_boot"], work=m["mn_boot"]), 0.96)
        finally:
            VD.HeadM = was
        g = self.g
        for o in list(fam(g.root)):
            if o.name.startswith(("l_coat", "mom_sh", "mom_roll", "l_collar", "l_seat")):
                bpy.data.objects.remove(o)
        tab = [(0.735, 0.158, 0.120, 0), (0.740, 0.186, 0.148, 0), (0.86, 0.186, 0.150, 0), (1.00, 0.176, 0.140, 0), (1.14, 0.188, 0.142, 0), (1.21, 0.192, 0.134, 0.002), (1.250, 0.176, 0.118, 0.005), (1.280, 0.132, 0.098, 0.006), (1.304, 0.086, 0.084, 0.006)]
        f = lambda z, c: float(np.interp(z, [q[0] for q in tab], [q[c] for q in tab]))    # noqa: E731
        rows = []
        for z in np.linspace(0.740, 1.300, 90):
            q = 1 + 0.045 * (abs(S(PI * (z - 0.74) / 0.082)) ** 0.5 - 0.6)
            rows.append((z, f(z, 1) * q, f(z, 2) * q, f(z, 3)))
        TI._loft("una_puff", rows, m["mn_jack"], g.root, 90, 0.9, 0.018, 5)
        for s in (-1, 1):
            D.loft("una_shp", [[(s * 0.146 + 0.062 * S(PI * j / 12) * C(a), 0.004 + 0.070 * S(PI * j / 12) * S(a), g.zs - 0.068 - 0.062 * C(PI * j / 12)) for a in [2 * PI * i / 32 for i in range(32)]] for j in range(1, 12)], m["mn_jack"], g.root)
        D.loft("una_col", [[(C(a) * q, 0.008 + S(a) * q * 0.98, z) for a in [2 * PI * i / 48 for i in range(48)]] for q, z in ((0.076, 1.262), (0.095, 1.284), (0.098, 1.300), (0.092, 1.313), (0.096, 1.328), (0.092, 1.342), (0.083, 1.347), (0.075, 1.336), (0.072, 1.290))], m["mn_jack2"], g.root, cap=False)
        D.tube("una_zip", [V3((0, f(z, 3) - f(z, 2) - 0.007, z)) for z in np.linspace(0.77, 1.27, 14)], 0.0036, m["mn_buck"], g.root)
        self.bag = [TI._loft("una_bag", TI.fine([(0.790, 0.090, 0.050, 0.215), (0.796, 0.135, 0.080, 0.215), (0.90, 0.148, 0.096, 0.222), (1.05, 0.146, 0.092, 0.220), (1.22, 0.134, 0.076, 0.206), (1.290, 0.108, 0.056, 0.192), (1.298, 0.060, 0.028, 0.190)]), m["mn_pack"], g.root, 70, 0.6, 0.03, 2),
                    TI._loft("una_lid", TI.fine([(1.262, 0.120, 0.070, 0.198), (1.270, 0.142, 0.090, 0.198), (1.310, 0.140, 0.088, 0.196), (1.345, 0.110, 0.066, 0.192), (1.352, 0.060, 0.030, 0.190)]), m["mn_jack2"], g.root, 60, 0.7, 0.02, 4)]
        p = lathe("una_mat", MI.round6([(0.0001, -0.20), (0.050, -0.20), (0.056, -0.19), (0.056, 0.19), (0.050, 0.20), (0.0001, 0.20)], 3), m["mn_strap"], g.root, (0, 0, 0), 32, False)
        p.matrix_local = tr((0, 0.250, 0.760)) @ rot(PI / 2, 4, "Y")
        self.bag.append(p)
        for s in (-1, 1):                                       # straps over the shoulders
            P = [V3((s * 0.100, 0.130, 1.250)), V3((s * 0.112, 0.070, 1.302)), V3((s * 0.116, 0.000, 1.303)), V3((s * 0.114, -0.070, 1.272)), V3((s * 0.112, -0.118, 1.205)), V3((s * 0.118, -0.142, 1.10)), V3((s * 0.150, -0.118, 0.98)), V3((s * 0.182, -0.04, 0.92)), V3((s * 0.170, 0.08, 0.90)), V3((s * 0.125, 0.150, 0.90))]
            P = D.bez(P, 40) if False else P
            q = [P[0]]
            for a, b in zip(P, P[1:]):
                q += [a.lerp(b, w) for w in (0.25, 0.5, 0.75, 1.0)]
            self.bag.append(VDstrap("una_strap", q, 0.017, m["mn_strap"], g.root))
        self.bob = self.hat(m, self.h.head, "una")
        self.tt = [o for o in fam(self.h.root) if "_teeth" in o.name]

    def hat(self, m, par, nm, free=False):
        """The red hat, on a head or on its own (same shape, its own empty)."""
        hd = self.h
        on = lambda a, e_, q: tuple(hd.on((S(a) * C(e_), -C(a) * C(e_), S(e_)), q))    # noqa: E731
        low = lambda a: np.interp(abs(a), (0, 0.9, 1.5, 2.3, 3.15), (0.50, 0.40, 0.06, -0.24, -0.34))    # noqa: E731
        rows = []
        for j in range(36):
            u = j / 35
            row = []
            for i in range(120):
                a = 2 * PI * i / 120 - PI
                e_ = low(a) + (PI / 2 - 0.02 - low(a)) * u
                row.append(on(a, e_, 0.0225 + (0.0075 if u < 0.24 else 0.0) + 0.012 * u ** 3 + 0.0018 * S(60 * a) * (1 - u) + (-0.016 if j == 0 else 0)))
            rows.append(row)
        out = [D.loft(nm + "_hat", rows, m["mn_red"], par, cap=False)]
        p = V3(hd.on((0, 0.10, 1), 0.052))
        r = np.random.default_rng(6)
        d = r.normal(size=(2200, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        out.append(E.ribbons(nm + "_pom", np.array(p)[None, None] + d[:, None] * (0.044 * np.linspace(0.1, 1, 4))[None, :, None] * r.uniform(0.85, 1.05, (2200, 1, 1)), 0.0013 * np.ones(4), m["mn_redp"], par))
        return out

    def pose(self, M, face=None, hat=True, pack=True, **kw):
        super().pose(M, face, **kw)
        self.h.root.matrix_world = self.g.T @ tr(self.at) @ Matrix.Diagonal((1.08, 1.03, 0.965, 1))
        bpy.context.view_layer.update()
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))
        for o in self.bob:
            o.hide_render = o.hide_viewport = not hat
        for o in self.bag:
            o.hide_render = o.hide_viewport = not pack
        for o in self.tt:
            o.hide_render = (face or {}).get("jaw", 0.0) < 0.18


def VDstrap(name, P, w, m, par):
    """A flat strap along P, lying on a body whose axis is z."""
    a, b = [], []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        out = V3((p.x * 0.25, p.y, 0.35 * max(0.0, p.z - 1.2) * 8)).normalized()
        s = t.cross(out).normalized()
        a.append(tuple(p - s * w + out * 0.004)), b.append(tuple(p + s * w + out * 0.004))
    n = len(P)
    o = E.solid(name, a + b, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m, par)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
    return o


def lonehat(m, una):
    """The hat without her: origin in the middle of its rim, standing on it."""
    e = H.empty("mn_lone")
    q = H.empty("mn_lonei", e)
    q.matrix_local = tr((0, -0.012, -0.030)) @ rot(-0.28, 4, "X")
    una.hat(m, q, "lone")
    return e


def cup(m, par=None, nm="mn_cupr"):
    """An enamel cup with tea in it: 8.4 cm high, the handle to +X; origin under it."""
    e = H.empty(nm, par)
    P = [(0.0001, 0.003), (0.036, 0.003), (0.040, 0.008), (0.042, 0.080), (0.0435, 0.084), (0.0425, 0.0855), (0.0395, 0.080), (0.0378, 0.010), (0.0001, 0.008)]
    lathe(nm + "b", MI.round6(P, 3), m["mn_cup"], e, (0, 0, 0), 48, False)
    lathe(nm + "t", [(0.0001, 0.066), (0.0386, 0.066)], m["mn_tea"], e, (0, 0, 0), 48, False)
    D.tube(nm + "h", D.bez([V3((0.040, 0, 0.068)), V3((0.074, 0, 0.074)), V3((0.074, 0, 0.022)), V3((0.041, 0, 0.022))], 18), 0.0042, m["mn_cup"], e)
    return e


def sandwich(m, par=None, nm="mn_sw", bite=0.0):
    """A cheese sandwich cut across: a triangle 11 cm wide lying flat, 4 cm high; the cut side faces -Y."""
    e = H.empty(nm, par)
    r = random.Random(3)

    def slab(key, z0, z1, k, mat, wav=0.0, seed=1):
        pts = [(-0.058, -0.030), (0.058, -0.030), (0.054, -0.016), (0.008, 0.046), (-0.008, 0.046), (-0.054, -0.016)]
        P = []
        for i in range(6):
            a, b = V3((*pts[i], 0)), V3((*pts[(i + 1) % 6], 0))
            P += [a.lerp(b, w / 10) for w in range(10)]
        rows = []
        for u, v in ((0.94, 0.0), (1.0, 0.18), (1.0, 0.82), (0.94, 1.0)):
            row = []
            for i, p in enumerate(P):
                q = p * k * u
                d = wav * S(i * 1.9 + seed) + 0.0012 * noise.noise(q * 90 + V3((seed, 0, 0)))
                row.append((q.x * (1 + 0.6 * wav * S(i * 2.3) * 10), q.y - (0.0 if i > 9 else 0.0), z0 + (z1 - z0) * v + d))
            rows.append(row)
        return D.loft(nm + key, rows, mat, e)
    slab("a", 0.000, 0.0125, 1.0, m["mn_bread"], 0, 1), slab("b", 0.0128, 0.0180, 1.03, m["mn_chee"], 0.0006, 2), slab("c", 0.0184, 0.0215, 1.08, m["mn_sal"], 0.0022, 3), slab("d", 0.0232, 0.0365, 1.0, m["mn_bread"], 0, 4)
    for z in (0.0062, 0.0300):                                  # the crust runs round the two short sides
        P = [V3(p) for p in ((0.058, -0.028, z), (0.055, -0.015, z), (0.009, 0.047, z), (-0.009, 0.047, z), (-0.055, -0.015, z), (-0.058, -0.028, z))]
        q = [P[0]]
        for a, b in zip(P, P[1:]):
            q += [a.lerp(b, w / 5) for w in range(1, 6)]
        D.tube(nm + "k", q, 0.0066, m["mn_crust"], e)
    del r
    return e


# ---------------------------------------------------------------- him
def strands(name, roots, n, long, w, m, par, seed=1, out=0.35, wav=0.10):
    """Lichen hanging from him: roots = f(r, n) -> (points, normals). Every strand leaves along the normal and falls."""
    r = np.random.default_rng(seed)
    P, N_ = roots(r, n)
    u = np.linspace(0, 1, 7)
    ln = long * r.uniform(0.55, 1.15, n)
    d = N_ * out + r.normal(size=(n, 3)) * 0.10
    L = P[:, None] + d[:, None] * (ln[:, None] * (1 - np.exp(-2.6 * u))[None] * 0.55)[..., None]
    L[..., 2] -= ln[:, None] * (u ** 1.35)[None] * 0.92
    ph = r.uniform(0, 6.3, (n, 2))
    L[..., 0] += wav * ln[:, None] * np.sin(5 * u[None] + ph[:, :1]) * u[None] * 0.5
    L[..., 1] += wav * ln[:, None] * np.sin(4 * u[None] + ph[:, 1:]) * u[None] * 0.5
    return E.ribbons(name, L, np.interp(u, (0, 0.2, 0.8, 1), (0.6, 1.0, 0.8, 0.15)) * w, m, par)


def _onloft(tab):
    """Random points on a loft table (z, half width, half depth, y)."""
    T = np.array(tab, float)

    def f(r, n):
        z = r.uniform(T[0, 0], T[-1, 0], n)
        a = r.uniform(0, 2 * PI, n)
        w, d, y = (np.interp(z, T[:, 0], T[:, j]) for j in (1, 2, 3))
        N_ = np.stack([np.cos(a), np.sin(a), 0.25 + 0 * a], 1)
        return np.stack([np.cos(a) * w * 0.97, y + np.sin(a) * d * 0.97, z], 1), N_ / np.linalg.norm(N_, axis=1)[:, None]
    return f


class Hang:
    """Strands that always hang straight down, however the limb is held. set(R): the limb's rotation in the world."""

    def __init__(self, name, roots, n, long, w, m, par, seed=1, out=0.35, down=0.92):
        r = np.random.default_rng(seed)
        self.P, self.N = roots(r, n)
        u = self.u = np.linspace(0, 1, 7)
        self.ln = long * r.uniform(0.55, 1.15, n)
        self.N = self.N * out + r.normal(size=(n, 3)) * 0.10
        self.ph, self.down = r.uniform(0, 6.3, (n, 2)), down
        self.w = np.interp(u, (0, 0.2, 0.8, 1), (0.6, 1.0, 0.8, 0.15)) * w
        L = self._lines(np.array((0, 0, -1.0)))
        self.o = E.ribbons(name, L, self.w, m, par)
        sd = np.cross(np.gradient(L, axis=1), np.random.default_rng(3).normal(size=(n, 1, 3)))
        self.sd = sd / (np.linalg.norm(sd, axis=2)[..., None] + 1e-9)
        self.r = r.normal(size=(n, 1, 3))

    def _lines(self, g):
        u, ln = self.u, self.ln
        L = self.P[:, None] + self.N[:, None] * (ln[:, None] * (1 - np.exp(-2.6 * u))[None] * 0.55)[..., None]
        L = L + g[None, None] * (ln[:, None] * (u ** 1.35)[None] * self.down)[..., None]
        L[..., 0] += 0.05 * ln[:, None] * np.sin(5 * u[None] + self.ph[:, :1]) * u[None]
        L[..., 1] += 0.05 * ln[:, None] * np.sin(4 * u[None] + self.ph[:, 1:]) * u[None]
        return L

    def set(self, R, sway=(0.0, 0.0)):
        g = np.array(R.inverted() @ V3((sway[0], sway[1], -1.0)).normalized())
        L = self._lines(g)
        sd = np.cross(np.gradient(L, axis=1), self.r)
        sd /= np.linalg.norm(sd, axis=2)[..., None] + 1e-9
        v = np.concatenate([L - sd * self.w[None, :, None], L + sd * self.w[None, :, None]], 1).reshape(-1, 3)
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.o.data.update()


class Paw:
    """His hand: grey stone, moss on its back, lichen round the wrist. place(M): M = grip in metres, already enlarged by K."""

    def __init__(self, m, name, s, arm=0.42):
        self.s, self.k = s, m["skinsnow"]
        self.h = B.Hand(name, m["mn_skin"], m["mn_nail"], s, 1.12, 1.24, 1.04, 0.12, 0.0, 0.0027)
        self.root = self.h.root
        r = np.random.default_rng(5 + s)
        tab = [(-arm, 0.074, 0.070, 0.0), (-0.20, 0.062, 0.056, 0.0), (-0.06, 0.046, 0.040, 0.0), (0.004, 0.043, 0.030, 0.0), (0.030, 0.038, 0.020, 0.0)]
        TI._loft(name + "_fa", TI.fine(tab, 4), m["mn_hide"], self.root, 40, 0.95, 0.04, 3)

        def roots(rr, n):                                       # they hang towards the hand
            P, N_ = _onloft(tab[:3] + [(-0.020, 0.0445, 0.034, 0.0)])(rr, n)
            return P * np.array((1, 1, -1)), N_
        for k, (key, n, ln, w) in enumerate((("mn_lich", 5200, 0.092, 0.0011), ("mn_lich2", 2600, 0.078, 0.0010))):
            o = strands(name + f"_st{k}", roots, n, ln, w, m[key], self.root, 11 + k + s)
            o.data.transform(rot(PI, 4, "X")), o.data.update()
        spots, q = [], random.Random(4)                         # cushions of moss on the back of the hand and the first joints
        for _ in range(1500):
            x, z = q.uniform(-0.037, 0.037), q.uniform(-0.004, 0.092)
            if noise.noise(V3((x * 40, z * 30, 2.0))) > 0.02:
                spots.append((x, 0.0150 + 0.002 * q.random() - 3.0 * x * x, z, q.uniform(0.0012, 0.0024)))
        vs, fs = [], []
        for x, y, z, rr_ in spots:
            b = len(vs)
            for i in range(5):
                for j in range(9):
                    a, e_ = 2 * PI * j / 9, PI * (i + 0.02) / 4.04
                    vs.append((x + rr_ * S(e_) * C(a), y + 0.55 * rr_ * C(e_), z + rr_ * S(e_) * S(a)))
            fs += [(b + i * 9 + j, b + i * 9 + (j + 1) % 9, b + (i + 1) * 9 + (j + 1) % 9, b + (i + 1) * 9 + j) for i in range(4) for j in range(9)]
        E.solid(name + "_ms", vs, fs, m["mn_moss"], self.root)
        self.obs = [o for o in fam(self.root) if o.type in ("MESH", "CURVE")]
        del r
        self.place()

    def set(self, *a):
        self.h.set(*a)

    def reach(self, tip, F, n, k=K):
        """Where the wrist must be so that the farthest finger (set first) touches `tip`."""
        me = self.h.ob.data
        c = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", c)
        c = c.reshape(-1, 3)
        v = c[c[:, 2] > c[:, 2].max() - 0.004].mean(0)
        return V3(tip) - B.grip(V3((0, 0, 0)), V3(F), V3(n)).to_3x3() @ V3([float(q) for q in v]) * k

    def place(self, M=None, snow=False):
        show(self.obs, M is not None)
        self.k.default_value = 1.0 if snow else 0.0
        self.root.matrix_world = M if M is not None else FAR


def big(at, F, n, k=K):
    """A grip for his hand: wrist, where the fingers point, where the palm looks."""
    return B.grip(V3(at), V3(F), V3(n)) @ Matrix.Scale(k, 4)


class Giant:
    """All of him, 1.75 high in his own frame, looking down -Y. pose(M, wave, ...); M already holds K."""
    BODY = [(0.46, 0.155, 0.140, 0.005), (0.54, 0.255, 0.215, 0.000), (0.68, 0.310, 0.250, -0.010), (0.86, 0.320, 0.255, -0.014), (1.04, 0.312, 0.232, -0.004), (1.20, 0.296, 0.202, 0.012), (1.32, 0.250, 0.172, 0.020), (1.42, 0.180, 0.145, 0.016), (1.50, 0.120, 0.120, 0.005)]
    HEAD = [(-0.150, 0.060, 0.070, 0.0), (-0.115, 0.108, 0.106, -0.004), (-0.050, 0.142, 0.135, -0.006), (0.030, 0.150, 0.146, 0.0), (0.095, 0.128, 0.130, 0.008), (0.138, 0.082, 0.088, 0.012), (0.156, 0.030, 0.034, 0.012)]

    def __init__(self, m):
        r = self.root = H.empty("gi_root")
        TI._loft("gi_body", TI.fine(self.BODY, 5), m["mn_hide"], r, 60, 0.95, 0.03, 2)
        strands("gi_b1", _onloft(self.BODY), 7600, 0.190, 0.0056, m["mn_lich"], r, 21, 0.30), strands("gi_b2", _onloft(self.BODY), 4200, 0.165, 0.0054, m["mn_lich2"], r, 22, 0.32)
        h = self.head = H.empty("gi_head", r)
        TI._loft("gi_skull", TI.fine(self.HEAD, 5), m["mn_hide"], h, 48, 0.98, 0.03, 4)
        f0 = _onloft(self.HEAD[3:])

        def crown(rr, n):
            P, N_ = f0(rr, n)
            return P, N_ * np.array((1, 1, 0.4)) + np.array((0, 0, 0.35))
        strands("gi_h1", crown, 4200, 0.300, 0.0048, m["mn_lich"], h, 23, 0.52), strands("gi_h2", crown, 1900, 0.250, 0.0046, m["mn_lich2"], h, 24, 0.54)

        def tip(rr, n):                                         # the very top, or his head would look mown
            a, u = rr.uniform(0, 2 * PI, n), np.sqrt(rr.random(n))
            return np.stack([np.cos(a) * u * 0.055, 0.012 + np.sin(a) * u * 0.055, 0.156 - 0.030 * u * u], 1), np.stack([np.cos(a) * u, np.sin(a) * u, 1.25 - 0.4 * u], 1)
        strands("gi_h3", tip, 420, 0.230, 0.0046, m["mn_lich"], h, 25, 0.60)
        for x, y, z, s_, k in ((-0.262, 0.000, 1.350, 0.150, 1), (-0.215, 0.060, 1.395, 0.235, 2), (-0.170, -0.020, 1.415, 0.130, 3), (-0.300, 0.060, 1.310, 0.110, 4), (-0.140, 0.075, 1.430, 0.160, 5), (0.245, 0.030, 1.360, 0.090, 6)):     # small pines grow on him
            f = D.put(GT.fir_mesh(m["mn_pine"], k, 9.0), x, y, z - 0.015, s_ / 9 * 1.25, 0.7 * k, 0.05)
            f.name, f.parent = "gi_fir", r
        o = lathe("gi_nose", [(0.034 * S(a), -0.042 * C(a)) for a in np.linspace(0.01, PI - 0.01, 16)], m["mn_skin"], h, (0, 0, 0), 20, False)
        for v in o.data.vertices:
            v.co *= 1 + 0.12 * noise.noise(v.co * 30)
        o.matrix_local = tr((0, -0.158, -0.030))
        self.eyes = []
        for s in (-1, 1):                                       # two dark pools under the fringe
            q = lathe("gi_eye", [(0.0145 * S(a), -0.0145 * C(a)) for a in np.linspace(0.01, PI - 0.01, 12)], m["mask6"] if "mask6" in m else m["mn_hide"], h, (0, 0, 0), 18, False)
            q.matrix_local = tr((s * 0.052, -0.140, 0.020))
        self.arm, self.leg, self.hand, self.hang = [], [], [], []
        for s in (-1, 1):
            up, lo = H.empty("gi_up", r), H.empty("gi_lo", None)
            lo.parent = up
            for e, tab, k in ((up, [(-0.36, 0.072, 0.070, 0), (-0.20, 0.088, 0.084, 0), (-0.05, 0.104, 0.098, 0), (0.03, 0.090, 0.086, 0), (0.07, 0.040, 0.040, 0)], 31), (lo, [(-0.36, 0.050, 0.046, 0), (-0.20, 0.070, 0.064, 0), (-0.04, 0.078, 0.074, 0), (0.03, 0.060, 0.058, 0)], 35)):
                TI._loft("gi_am", TI.fine(tab, 4), m["mn_hide"], e, 36, 0.98, 0.03, 3)
                self.hang += [(e, Hang("gi_a1", _onloft(tab), 1700, 0.170, 0.0054, m["mn_lich"], e, k + s)), (e, Hang("gi_a2", _onloft(tab), 900, 0.145, 0.0052, m["mn_lich2"], e, k + 2 + s))]
            self.arm.append((s, up, lo))
            self.hand.append(B.Hand("gi_hand" + "rl"[s > 0], m["mn_skin"], m["mn_nail"], -s, 1.42, 0.92, 1.34, 0.10, 0.0, 0.0045))
            th, sh = H.empty("gi_th", r), H.empty("gi_sh", None)
            sh.parent = th
            for e, tab, k in ((th, [(-0.29, 0.088, 0.088, 0), (-0.12, 0.112, 0.114, 0), (0.05, 0.110, 0.112, 0)], 41), (sh, [(-0.27, 0.078, 0.080, 0), (-0.12, 0.090, 0.092, 0), (0.03, 0.082, 0.084, 0)], 45)):
                TI._loft("gi_lg", TI.fine(tab, 4), m["mn_hide"], e, 36, 0.98, 0.03, 3)
                strands("gi_l1", _onloft(tab), 1500, 0.140, 0.0054, m["mn_lich"], e, k + s), strands("gi_l2", _onloft(tab), 900, 0.120, 0.0052, m["mn_lich2"], e, k + 2 + s)
            ft = H.empty("gi_ft", sh, (0, 0, -0.27))
            foot(m, ft)
            self.leg.append((s, th, sh, ft))
        self.obs = [o for o in fam(r) if o.type in ("MESH", "CURVE")] + [o for h_ in self.hand for o in fam(h_.root) if o.type == "MESH"]
        self.on, self.fogs = False, m["fogs"]
        self.hide()

    def hide(self):
        show(self.obs, False)
        self.root.matrix_world = FAR
        for h_ in self.hand:
            h_.place()

    def fog(self, k=0.0, col=(0.5, 0.5, 0.5), low=0.0):
        """k: how much fog lies between; low: how much more of it at his feet."""
        for a, c, z in self.fogs:
            a.default_value, c.default_value, z.default_value = k, (*col, 1), low

    def pose(self, M, arms=((0.10, 0.12, 0.25), (0.10, 0.12, 0.25)), legs=((0.0, 0.0), (0.0, 0.0)), nod=0.0, turn=0.0, tilt=0.0, curl=(0.30, 0.34, 0.38, 0.42), hands=(0.0, 0.0), only=None):
        """arms: right (image left when he faces us) and left: (forward, out, elbow); legs: (forward, knee); hands: twist of the palm."""
        show(self.obs, True)
        self.root.matrix_world = M
        self.head.matrix_local = tr((0, -0.030, 1.575)) @ rot(turn, 4, "Z") @ rot(nod, 4, "X") @ rot(tilt, 4, "Y")
        for (s, up, lo), (f, o, e), h_, tw in zip(self.arm, arms, self.hand, hands):
            mu_, ml_ = tr((s * 0.262, 0.012, 1.300)) @ rot(-f, 4, "X") @ rot(-s * o, 4, "Y"), tr((0, 0, -0.345)) @ rot(-e, 4, "X")
            up.matrix_local, lo.matrix_local = mu_, ml_
            Ru, Rl = M.to_3x3().normalized() @ rot(-f, 3, "X") @ rot(-s * o, 3, "Y"), rot(-e, 3, "X")
            for q_, g_ in self.hang:
                if q_ is up or q_ is lo:
                    g_.set(Ru if q_ is up else Ru @ Rl)
            W_ = M @ mu_ @ ml_ @ tr((0, 0, -0.335)) @ rot(PI, 4, "X") @ rot(tw + s * 0.9, 4, "Z")
            h_.set(curl, 0.25)
            h_.place(W_)
        for (s, th, sh, ft), (f, k) in zip(self.leg, legs):
            th.matrix_local = tr((s * 0.135, 0.0, 0.600)) @ rot(-f, 4, "X")
            sh.matrix_local = tr((0, 0, -0.275)) @ rot(k, 4, "X")
            ft.matrix_local = tr((0, 0, -0.27)) @ rot(f - k, 4, "X")


def foot(m, e):
    """A foot of his: a long stone with four toes; its sole at z -0.055."""
    tab = [(-0.055, 0.078, 0.150, -0.050), (-0.030, 0.090, 0.166, -0.052), (0.000, 0.084, 0.150, -0.040), (0.035, 0.066, 0.100, -0.012), (0.060, 0.050, 0.060, 0.0)]
    TI._loft("gi_foot", TI.fine(tab, 4), m["mn_skin"], e, 40, 0.9, 0.06, 3)
    for i, (x, r_) in enumerate(((-0.060, 0.030), (-0.020, 0.033), (0.022, 0.033), (0.060, 0.030))):
        o = lathe("gi_toe", [(r_ * S(a), -r_ * C(a)) for a in np.linspace(0.01, PI - 0.01, 14)], m["mn_skin"], e, (0, 0, 0), 18, False)
        o.matrix_local = tr((x, -0.206 + 0.010 * abs(i - 1.5), -0.028)) @ Matrix.Diagonal((1.0, 1.25, 0.86, 1))
        q = lathe("gi_toen", [(r_ * 0.62 * S(a), -r_ * 0.62 * C(a)) for a in np.linspace(0.01, PI - 0.01, 10)], m["mn_nail"], e, (0, 0, 0), 14, False)
        q.matrix_local = tr((x, -0.235 + 0.010 * abs(i - 1.5), -0.016)) @ Matrix.Diagonal((1.0, 0.6, 0.6, 1))

    def top(rr, n):
        a, u = rr.uniform(0, 2 * PI, n), np.sqrt(rr.random(n))
        return np.stack([np.cos(a) * u * 0.070, -0.005 + np.sin(a) * u * 0.060, 0.050 - 0.0 * u], 1), np.stack([np.cos(a), np.sin(a), 0.3 + 0 * a], 1)
    strands("gi_f1", top, 420, 0.085, 0.0044, m["mn_lich"], e, 61), strands("gi_f2", top, 220, 0.075, 0.0042, m["mn_lich2"], e, 62)


class Fringe:
    """What hangs in his eyes: strands of grey lichen along the top of his view, a twig and a feather in them. set(cam matrix, lens, t, down 0..1)."""

    def __init__(self, m):
        r = random.Random(12)
        self.root = H.empty("mn_frr")
        self.s = []
        for k in range(26):
            e = H.empty(f"mn_fre{k}", self.root)
            n = 34
            rr = np.random.default_rng(100 + k)
            u = np.linspace(0, 1, 14)
            ln = rr.uniform(0.7, 1.0, n)
            P = np.stack([rr.normal(0, 0.012, (n, 1)) * (1 - 0.75 * u[None]) + 0.010 * np.sin(5 * u[None] + rr.uniform(0, 6, (n, 1))), rr.normal(0, 0.008, (n, 1)) + 0 * u[None], -ln[:, None] * u[None]], 2)
            E.ribbons(f"mn_fr{k}", P, np.interp(u, (0, 0.5, 1), (0.0024, 0.0019, 0.0004)), m[("mn_lich", "mn_lich2", "mn_lich")[k % 3]] if False else m["mn_frin"], e)
            self.s.append((e, -0.5 + (k + r.uniform(-0.3, 0.3)) / 25, r.uniform(0.55, 1.0), r.uniform(0, 6.3), r.uniform(-0.05, 0.05)))
        t = self.twig = H.empty("mn_twig", self.root)
        D.tube("mn_twg", [V3((-0.10, 0, 0.0)), V3((-0.02, 0, 0.012)), V3((0.06, 0, 0.004)), V3((0.13, 0, 0.022))], 0.0032, m["fu_bark"], t), D.tube("mn_twg", [V3((0.02, 0, 0.008)), V3((0.05, 0, 0.034)), V3((0.09, 0, 0.044))], 0.0020, m["fu_bark"], t)
        self.obs = [o for o in fam(self.root) if o.type in ("MESH", "CURVE")]
        for o in self.obs:
            o.visible_shadow = False
        self.set()

    def set(self, M=None, lens=30.0, t=0.0, down=0.30, wind=1.0, dist=1.0):
        """down: how far they reach into the picture, 1 = to its bottom edge."""
        show(self.obs, M is not None and down > 0.0)
        if M is None:
            return
        h, w = 36.0 / lens * dist, 20.25 / lens * dist
        self.root.matrix_world = M
        for e, x, k, p, tl in self.s:
            d = down * h * (0.45 + 0.55 * k) * (1 - 0.35 * C(3.1 * x)) + 0.05 * h
            e.matrix_local = tr((x * w * 1.16, 0.55 * h, -dist - 0.12 * k)) @ rot(tl + 0.06 * wind * S(1.1 * t + p) + 0.025 * wind * S(2.7 * t + 2 * p), 4, "Z") @ Matrix.Diagonal((2.2 * h, 2.2 * h, d, 1)) @ Matrix.Identity(4)
            e.matrix_local = tr((x * w * 1.16, 0.55 * h, -dist - 0.12 * k)) @ rot(tl + 0.06 * wind * S(1.1 * t + p) + 0.025 * wind * S(2.7 * t + 2 * p), 4, "Z") @ rot(-PI / 2, 4, "X") @ Matrix.Diagonal((1.7 * h, 1.7 * h, d, 1))
        self.twig.matrix_local = tr((0.17 * w, 0.5 * h - down * h * 0.36, -dist - 0.02)) @ rot(0.5 + 0.05 * wind * S(1.1 * t), 4, "Z") @ Matrix.Scale(1.5 * h, 4)


class Wall:
    """The bright bank of fog behind him, the sheet a shadow falls on. set(on, y, strength)."""

    def __init__(self, m):
        q = bpy.data.materials.new("mn_wall")
        q.use_nodes = True
        nt = q.node_tree
        nt.nodes.clear()
        N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
        tc, mp, no, sx, up, sd, m1, m2, ad, em, tp, mx, ou, ab = N("TexCoord"), N("Mapping"), N("TexNoise"), N("SeparateXYZ"), N("MapRange"), N("MapRange"), N("Math"), N("Math"), N("Math"), N("Emission"), N("BsdfTransparent"), N("MixShader"), N("OutputMaterial"), N("Math")
        ln(tc.outputs["Object"], sx.inputs[0]), ln(tc.outputs["Object"], mp.inputs[0]), ln(mp.outputs[0], no.inputs["Vector"])
        mp.inputs["Scale"].default_value = (0.020, 0.0, 0.045)
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.0, 5.0
        ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 34.0
        ln(no.outputs["Fac"], ad.inputs[0]), ln(sx.outputs["Z"], ad.inputs[2])
        up.inputs["From Min"].default_value, up.inputs["From Max"].default_value, up.inputs["To Min"].default_value, up.inputs["To Max"].default_value, up.interpolation_type = 20.0, 52.0, 1.0, 0.0, "SMOOTHERSTEP"
        ab.operation = "ABSOLUTE"
        ln(ad.outputs[0], up.inputs["Value"]), ln(sx.outputs["X"], ab.inputs[0]), ln(ab.outputs[0], sd.inputs["Value"])
        sd.inputs["From Min"].default_value, sd.inputs["From Max"].default_value, sd.inputs["To Min"].default_value, sd.inputs["To Max"].default_value, sd.interpolation_type = 40.0, 130.0, 1.0, 0.25, "SMOOTHSTEP"
        m1.operation, m2.operation = "MULTIPLY", "MULTIPLY"
        ln(up.outputs["Result"], m1.inputs[0]), ln(sd.outputs["Result"], m1.inputs[1]), ln(m1.outputs[0], m2.inputs[0])
        self.k, self.e, self.c = m2.inputs[1], em.inputs["Strength"], em.inputs["Color"]
        ln(m2.outputs[0], mx.inputs[0]), ln(tp.outputs[0], mx.inputs[1]), ln(em.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
        self.o = E.solid("mn_wallc", [(-190, 0, -40), (190, 0, -40), (190, 0, 60), (-190, 0, 60)], [(0, 1, 2, 3)], q, None, False)
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False
        self.set()

    def set(self, at=None, k=0.95, e=0.9, col=(1.0, 0.86, 0.68), turn=0.0):
        self.o.hide_render = self.o.hide_viewport = at is None
        if at is not None:
            self.o.matrix_world = tr(at) @ rot(turn, 4, "Z")
            self.k.default_value, self.e.default_value, self.c.default_value = k, e, (*col, 1)


class Glory:
    """Rings of colour on the fog, always facing the eye. set(at, cam, radius, strength)."""

    def __init__(self, m):
        n = 96
        self.o = E.solid("mn_ring", [(0, 0, 0)] + [(C(2 * PI * i / n), S(2 * PI * i / n), 0) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], m["mn_glory"], None, False)
        self.k = m["gloryk"]
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False
        self.set()

    def set(self, at=None, cam=(0, 0, 0), r=10.0, k=0.4):
        self.o.hide_render = self.o.hide_viewport = at is None
        if at is not None:
            self.o.matrix_world = tr(at) @ (V3(cam) - V3(at)).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(r, 4)
            self.k.default_value = k


# ---------------------------------------------------------------- the path down
def pz(x, y):
    """The path set: she runs down it towards -Y; the mountain rises behind (+Y)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    f = lambda k, s: HU.nz(x.ravel(), y.ravel(), k, s).reshape(x.shape)    # noqa: E731
    w = np.abs(x - 0.5 * np.sin(y * 0.16))
    return 0.13 * y + 0.0009 * np.clip(y, 0, 99) ** 2 + (0.9 * f(0.06, 81.0) + 0.30 * f(0.22, 82.0) + 0.07 * f(0.9, 83.0)) * sm((w - 0.7) / 2.5) + 0.12 * sm((w - 0.45) / 0.5) + 0.05 * np.abs(x) + 0.02 * f(2.1, 84.0)


def pz1(x, y):
    return float(pz(np.array([float(x)]), np.array([float(y)]))[0])


class Path:
    """A stony path through heather. Origin of the set at x = PATHX. set(on, t, dent): dent 0..1 the hole his foot leaves."""
    DENT = (2.2, 17.0)

    def __init__(self, m):
        r = self.root = H.empty("mp_path")
        r.location = (PATHX, 0, 0)
        u, v = np.meshgrid(np.linspace(-1, 1, 330), np.linspace(0, 1, 420))
        y = -9 + 85 * v ** 1.7
        x = u * (6 + 0.9 * (y + 9)) * (0.35 + 0.65 * np.abs(u))
        z = pz(x, y)
        w = np.abs(x - 0.5 * np.sin(y * 0.16))
        f = HU.nz(x.ravel(), y.ravel(), 0.30, 85.0).reshape(x.shape)
        o = SA.gridfast("mp_land", x, y, z, m["mn_earth"], dict(path=sm((0.72 + 0.10 * f - w) / 0.25), rock=sm((f - 0.36) / 0.12) * (w > 1.2)))
        o.parent = r
        q = random.Random(9)
        rocks = [D.rock_mesh(random.Random(160 + k), m[("mn_stone", "mn_stone2")[k % 2]], 0.75) for k in range(6)]
        lots = [[] for _ in rocks]
        for _ in range(900):
            a, b = q.gauss(0, 6), -8 + 60 * q.random() ** 1.6
            s = q.uniform(0.05, 0.5) ** 1.6 * 1.3
            if abs(a - 0.5 * S(b * 0.16)) < 0.55 + s and s > 0.05:
                continue
            lots[q.randrange(6)].append((a, b, pz1(a, b) + 0.05 * s, s, q.uniform(0, 6.3), q.uniform(-0.3, 0.3)))
        for k, (me, sp) in enumerate(zip(rocks, lots)):
            D.merged(f"mp_rk{k}", me, sp).parent = r
        g = [D.tuft(random.Random(3), m["mn_grass"], 26, 0.34, 0.5), D.tuft(random.Random(4), m["mn_grass2"], 22, 0.26, 0.6), D.tuft(random.Random(6), m["mn_bell"], 44, 0.24, 0.4)]
        self.sway = []
        for j, me in enumerate(g):
            sp = []
            for _ in range((5200, 4200, 8200)[j]):
                a, b = q.gauss(0, 5.5), -8.5 + 50 * q.random() ** 1.7
                if abs(a - 0.5 * S(b * 0.16)) < 0.70 or noise.noise(V3((a * 0.35, b * 0.35, j * 5.0))) < (0.02, 0.0, -0.12)[j]:
                    continue
                sp.append((a, b, pz1(a, b) + 0.02, q.uniform(0.6, 1.3), q.uniform(0, 6.3)))
            o = W.scatter(f"mp_gr{j}", me, sp)
            o.parent = r
            self.sway.append(o)
        self.all = fam(r)
        self.set(False)

    def set(self, on, t=0.0, wind=1.0):
        show(self.all, on)
        if on:
            for i, o in enumerate(self.sway):
                q = bpy.data.objects.get(o.name + "_one")
                if q:
                    q.hide_render = q.hide_viewport = False
                    q.rotation_euler = (0.07 * wind * S(2.1 * t + i) + 0.03 * wind * S(5.3 * t + 2 * i), 0.06 * wind * S(1.6 * t + 0.7 * i), 0)


# ---------------------------------------------------------------- the glen, straight down
def footline(n=120):
    """The outline of a footprint of his, toes to +Y, 5.4 m long: big shape and toes, as (x, y) in metres about its middle."""
    a = np.linspace(0, 2 * PI, n, endpoint=False)
    y = -np.cos(a) * 2.35 - 0.35
    k = np.interp(y, (-2.7, -2.2, -1.2, 0.0, 1.2, 2.0), (0.8, 1.05, 1.0, 1.02, 1.38, 1.1))
    return np.stack([np.sin(a) * k * 1.12 + 0.10 * np.sin(y), y], 1)


TOES = ((-1.05, 2.42, 0.44), (-0.32, 2.72, 0.50), (0.45, 2.70, 0.47), (1.10, 2.36, 0.40))


def printsd(x, y):
    """Signed distance to one print (negative inside), roughly."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    k = np.interp(y, (-1.75, -0.4, 0.9), (1.0, 0.92, 1.30))
    d = np.maximum(np.abs(x) - k, np.maximum(-1.75 - y, y - 0.95))
    d = np.minimum(d, np.minimum(np.hypot(x, y + 1.70) - 1.02, (np.hypot(x / 1.42, (y - 0.95) / 1.10) - 1) * 1.10))
    for a, b, r in TOES:
        d = np.minimum(d, np.hypot(x - a, y - b) - r)
    return d


PRINTS = ((-3.1, 0.6, 0.10), (3.0, 7.4, -0.07))                 # two of them, a stride apart
SHEEP = ((-5.6, 1.0, 1.9), (0.0, 0.4, -1.3), (0.7, 2.6, 2.6), (5.6, 9.2, 2.2), (-6.8, 4.6, 0.6), (6.8, 3.6, 0.3), (-0.9, -5.4, 1.2), (4.8, -3.8, -0.6), (-7.2, -4.2, 2.9))


class Glen:
    """Boggy ground at his feet: two pools in it, and sheep. set(on, t)."""

    def __init__(self, m):
        r = self.root = H.empty("gl_root")
        r.location = (GLENX, 0, 0)
        u, v = np.meshgrid(np.linspace(-1, 1, 360), np.linspace(-1, 1, 360))
        x, y = np.sign(u) * np.abs(u) ** 1.5 * 34, np.sign(v) * np.abs(v) ** 1.5 * 34 + 3
        d = np.full(x.shape, 99.0)
        for a, b, t in PRINTS:
            c, s = math.cos(-t), math.sin(-t)
            d = np.minimum(d, printsd((x - a) * c - (y - b) * s, (x - a) * s + (y - b) * c))
        n = HU.nz(x.ravel(), y.ravel(), 0.9, 91.0).reshape(x.shape)
        z = 0.35 * HU.nz(x.ravel(), y.ravel(), 0.12, 92.0).reshape(x.shape) + 0.06 * n + 0.30 * np.exp(-((d - 0.42) / 0.36) ** 2) - 0.95 * sm((0.12 - d) / 0.36)
        o = SA.gridfast("gl_land", x, y, z, m["mn_earth"], dict(rock=0 * x, path=0.75 * np.exp(-((d - 0.12) / 0.20) ** 2)))
        o.parent = r
        w = Q.plane("gl_water", -34, 34, -31, 37, -0.34, m["fu_water"], 2, 2, r, 1)
        w.name = "gl_water"
        q = random.Random(19)
        g = [D.tuft(random.Random(3), m["mn_grass"], 26, 0.42, 0.5), D.tuft(random.Random(4), m["mn_grass2"], 22, 0.36, 0.6), D.tuft(random.Random(6), m["mn_bell"], 44, 0.34, 0.4)]
        for j, me in enumerate(g):
            sp = []
            for _ in range(5200):
                a, b = q.uniform(-14, 14), q.uniform(-14, 20)
                if noise.noise(V3((a * 0.25, b * 0.25, j * 5.0))) < 0.02:
                    continue
                e = min(float(printsd((a - p) * math.cos(-t) - (b - s) * math.sin(-t), (a - p) * math.sin(-t) + (b - s) * math.cos(-t))) for p, s, t in PRINTS)
                if e > 0.30:
                    sp.append((a, b, 0.35 * float(HU.nz(np.array([a]), np.array([b]), 0.12, 92.0)[0]) + 0.05, q.uniform(0.7, 1.4), q.uniform(0, 6.3)))
            W.scatter(f"gl_gr{j}", me, sp).parent = r
        self.sheep = []
        for k, (a, b, t) in enumerate(SHEEP):
            e = sheep(m, r, k)
            e.location = (a, b, 0.35 * float(HU.nz(np.array([a]), np.array([b]), 0.12, 92.0)[0]) + 0.10)
            self.sheep.append((e, a, b, t))
        self.all = fam(r)
        self.set(False)

    def set(self, on, t=0.0):
        show(self.all, on)
        if on:
            for o in self.all:
                if o.name.endswith("_one"):
                    o.hide_render = o.hide_viewport = False
            for k, (e, a, b, g) in enumerate(self.sheep):
                e.rotation_euler = (0, 0, g + 0.12 * S(0.9 * t + k))


def sheep(m, par, k):
    """A small white sheep with a dark face, looking down -Y."""
    e = H.empty("gl_sheep", par)
    r = random.Random(40 + k)
    o = lathe("gl_wool", [(0.0001, -0.42), (0.16, -0.39), (0.255, -0.26), (0.285, 0.0), (0.27, 0.22), (0.19, 0.36), (0.0001, 0.41)], m["mn_wool"], e, (0, 0, 0), 26, False)
    for v in o.data.vertices:
        v.co *= 1 + 0.10 * noise.noise(v.co * 9 + V3((k, 0, 0)))
    o.matrix_local = tr((0, 0, 0.56)) @ rot(PI / 2, 4, "X")
    h = lathe("gl_face", [(0.0001, -0.02), (0.075, 0.0), (0.085, 0.10), (0.060, 0.22), (0.0001, 0.27)], m["mn_face"], e, (0, 0, 0), 16, False)
    h.matrix_local = tr((0, -0.40, 0.70)) @ rot(PI / 2 + r.choice((-0.10, 0.45)), 4, "X") @ Matrix.Scale(1.35, 4)
    for s in (-1, 1):
        lathe("gl_ear", [(0.0001, 0.0), (0.022, 0.03), (0.0001, 0.11)], m["mn_face"], e, (0, 0, 0), 8, False).matrix_local = tr((s * 0.06, -0.42, 0.72)) @ rot(s * 1.7, 4, "Y")
        for y in (-0.22, 0.22):
            D.tube("gl_leg", [V3((s * 0.12, y, 0.42)), V3((s * 0.12, y, 0.0))], 0.030, m["mn_face"], e)
    return e


# ---------------------------------------------------------------- the village
HOUSES = (                                                      # x, y, turn, wall, width, depth, height to the eaves, seed, lit windows' group
    (7.6, 2.0, -PI / 2, "mn_white", 9.0, 6.0, 4.6, 1, 1), (8.0, 13.6, -PI / 2, "mn_yell", 8.4, 6.2, 4.7, 2, 0), (7.6, 25.0, -PI / 2, "mn_blue", 8.6, 6.0, 4.6, 3, 2), (7.9, 36.4, -PI / 2, "mn_white", 8.8, 6.0, 4.5, 4, 3),
    (-7.6, -1.0, PI / 2, "mn_grey", 8.8, 6.0, 4.7, 5, 4), (-7.9, 10.6, PI / 2, "mn_white", 9.0, 6.0, 4.5, 6, 5), (-7.5, 22.0, PI / 2, "mn_pink", 8.2, 6.0, 4.6, 7, 6), (-7.8, 33.0, PI / 2, "mn_white", 8.6, 6.0, 4.7, 8, 7))
KIRK = V3((-1.0, 50.0, 0.0))                                    # the foot of the steeple
TIP = 20.6                                                      # the top of the spire: that is where the hat goes
YEL = HOUSES[1]


def house(m, par, x, y, turn, wall, w, d, h, seed, lit):
    """A slated house, its door in the long side that looks along its own -Y; two dormers, a chimney on each gable. lit: material of its windows."""
    e = H.empty("vl_house", par)
    e.matrix_local = tr((x, y, 0)) @ rot(turn, 4, "Z")
    r = random.Random(seed)
    g = d * 0.42                                                # height of the gable
    f = -d / 2
    P = [(-w / 2, f, -0.4), (-w / 2, -f, -0.4), (-w / 2, -f, h), (-w / 2, 0, h + g), (-w / 2, f, h)]
    P += [(-a, b, c) for a, b, c in P]
    E.solid("vl_walls", P, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 4, 9, 5), (1, 6, 7, 2)], m[wall], e, False)
    a = math.atan2(g, d / 2)
    ln = (d / 2 + 0.30) / C(a)
    n = int(ln / 0.27)
    for s in (-1, 1):                                           # courses of slate, each lying on the one below
        it = []
        for j in range(n):
            u = (j + 0.5) * ln / n                              # from the ridge down
            it.append((tr((0, s * u * C(a), h + g - u * S(a) + 0.075)) @ rot(-s * a, 4, "X") @ rot(s * 0.055, 4, "X"), (w + 0.24, ln / n + 0.07, 0.030)))
        BZ.boxes("vl_slate", it[::2], m["mn_slate"], e), BZ.boxes("vl_slate", it[1::2], m["mn_slate2"], e)
    bx("vl_ridge", (0, 0, h + g + 0.105), (w + 0.26, 0.26, 0.09), m["mn_slate2"], e, 0.02)
    for s in (-1, 1):
        bx("vl_chim", (s * (w / 2 - 0.42), 0, h + g + 0.35), (0.80, 1.10, 1.30), m[wall], e, 0.0), bx("vl_chcap", (s * (w / 2 - 0.42), 0, h + g + 1.02), (0.94, 1.24, 0.12), m["mn_kirk"], e, 0.01)
        for q in (-0.30, 0.30):
            lathe("vl_pot", [(0.13, 0.0), (0.11, 0.34), (0.14, 0.36), (0.13, 0.42), (0.09, 0.42), (0.08, 0.1)], m["mn_pot"], e, (s * (w / 2 - 0.42), q, h + g + 1.08), 16, False)

    def window(cx, z, ww=0.92, hh=1.32, y0=f, par_=e):
        bx("vl_glass", (cx, y0 - 0.012, z), (ww - 0.06, 0.03, hh - 0.06), lit, par_, 0.0)
        for s in (-1, 1):
            bx("vl_jamb", (cx + s * ww / 2, y0 - 0.030, z), (0.09, 0.07, hh + 0.10), m["mn_frame"], par_, 0.0)
        for q in (-hh / 2, 0.0, hh / 2):
            bx("vl_rail", (cx, y0 - 0.034, z + q), (ww + 0.08, 0.075, 0.075), m["mn_frame"], par_, 0.0)
        bx("vl_bar", (cx, y0 - 0.030, z), (0.035, 0.05, hh), m["mn_frame"], par_, 0.0)
        bx("vl_sill", (cx, y0 - 0.075, z - hh / 2 - 0.08), (ww + 0.24, 0.20, 0.08), m["mn_kirk"], par_, 0.0)
    for s in (-1, 1):
        window(s * w * 0.29, 1.62), window(s * w * 0.29, 3.62, 0.90, 1.05)
    window(0.0, 3.62, 0.80, 1.05)
    dk = m["mn_door" if wall == "mn_yell" else "mn_door2"]
    bx("vl_door", (0, f - 0.02, 1.08), (0.98, 0.07, 2.10), dk, e, 0.004), bx("vl_step", (0, f - 0.32, 0.05), (1.5, 0.64, 0.20), m["mn_kirk"], e, 0.01)
    for s in (-1, 1):
        bx("vl_djamb", (s * 0.55, f - 0.035, 1.12), (0.14, 0.09, 2.30), m["mn_frame"], e, 0.0)
        for z in (0.62, 1.52):
            bx("vl_panel", (s * 0.22, f - 0.058, z), (0.30, 0.012, 0.66 if z < 1 else 0.80), dk, e, 0.004)
    bx("vl_dhead", (0, f - 0.040, 2.24), (1.26, 0.11, 0.16), m["mn_frame"], e, 0.0)
    lathe("vl_knob", [(0.0001, 0.05), (0.030, 0.042), (0.034, 0.026), (0.016, 0.0)], m["mn_gold"], e, (0, 0, 0), 14, False).matrix_local = tr((0.36, f - 0.055, 1.05)) @ rot(PI / 2, 4, "X")
    for s in (-1, 1):                                           # low walls in front with a gap for the door
        bx("vl_dyke", (s * (w / 4 + 0.45), f - 1.55, 0.36), (w / 2 - 0.9, 0.30, 0.80), m["mn_kirk"], e, 0.03)
        for q in range(5):
            o = D.put(D.tuft(random.Random(seed * 7 + q), m[("mn_bell", "mn_grass2")[q % 2]], 30, 0.55, 0.45), s * (0.9 + 0.62 * q) + r.uniform(-.1, .1), f - 1.12 + r.uniform(-.1, .1), 0.0, 1.0, r.uniform(0, 6))
            o.name, o.parent = "vl_bed", e
    return e


class Town:
    """One street along +Y, eight houses, a church across its end. set(on, lamps, wins): wins = eight window strengths."""

    def __init__(self, m):
        r = self.root = H.empty("vl_root")
        r.location = (TOWNX, 0, 0)
        u, v = np.meshgrid(np.linspace(-1, 1, 200), np.linspace(0, 1, 200))
        x, y = np.sign(u) * np.abs(u) ** 1.7 * 90, -40 + 170 * v
        z = 0.10 * HU.nz(x.ravel(), y.ravel(), 0.12, 93.0).reshape(x.shape) + 0.16 * np.clip(np.abs(x) - 16, 0, 90) + 0.20 * np.clip(y - 66, 0, 90) - 0.10
        SA.gridfast("vl_lawn", x, y, z, m["mn_lawn"]).parent = r
        Q.plane("vl_road", -3.0, 3.0, -40, 43, 0.03, m["mn_road"], 8, 60, r, 1), Q.plane("vl_sq", -9.0, 9.0, 43, 48, 0.028, m["mn_road"], 8, 8, r, 1)
        for s in (-1, 1):
            bx("vl_kerb", (s * 3.12, 1.5, 0.045), (0.24, 83.0, 0.16), m["mn_kirk"], r, 0.0)
        self.win, self.house = [], []
        for k, (a, b, t, wall, w, d, h, seed, grp) in enumerate(HOUSES):
            q, kk = V.emit(f"mn_win{k}", (1.0, 0.62, 0.24), 0.0)
            kk.inputs["Base Color"].default_value = (0.03, 0.035, 0.045, 1)
            kk.inputs["Roughness"].default_value = 0.2
            self.win.append(kk)
            self.house.append(house(m, r, a, b, t, wall, w, d, h, seed, q))
        self.yel0 = tr((YEL[0], YEL[1], 0)) @ rot(YEL[2], 4, "Z")
        self._kirk(m, r)
        q, self.lk = V.emit("mn_lamp", (1.0, 0.72, 0.38), 0.0)
        self.lamps = []
        for a, b in ((3.7, -5.0), (-3.7, 5.0), (3.7, 19.4), (-3.7, 28.0), (3.7, 41.0)):
            e = H.empty("vl_lamp", r, (a, b, 0))
            lathe("vl_post", [(0.10, 0.0), (0.10, 0.5), (0.055, 0.62), (0.045, 3.9), (0.0001, 3.9)], m["mn_iron"], e, (0, 0, 0), 14, False)
            lathe("vl_glob", [(0.0001, 3.88), (0.13, 3.95), (0.19, 4.28), (0.0001, 4.29)], q, e, (0, 0, 0), 6, False)
            lathe("vl_hood", [(0.25, 4.27), (0.12, 4.46), (0.03, 4.50), (0.0001, 4.60)], m["mn_iron"], e, (0, 0, 0), 6, False)
            self.lamps.append(V3((TOWNX + a, b, 4.10)))
        self.halo = [HU.halo(f"vl_ha{k}", (1.0, 0.66, 0.32)) for k in range(5)]
        self.pt = [BZ.lamp(f"vl_pt{k}", "POINT", (1.0, 0.66, 0.32), 0, 0.16) for k in range(5)]
        for p, o in zip(self.lamps, self.pt):
            o.location = p + V3((0, 0, -0.30))
            o.data.energy = 0
        # a small car on the left-hand side, its orange lights go when something frightens it
        self.car, self.ck = car(m, r)
        self.car.matrix_local = tr((-1.7, 14.6, 0.03))
        self.chal = [HU.halo(f"vl_ch{k}", (1.0, 0.46, 0.08)) for k in range(4)]
        self.all = fam(r)
        self.set(False)

    def _kirk(self, m, r):
        e = H.empty("vl_kirk", r, tuple(KIRK))
        bx("kk_tower", (0, 0, 6.5), (4.4, 4.4, 14.0), m["mn_kirk"], e, 0.0)
        for z in (0.4, 6.6, 13.4):
            bx("kk_band", (0, 0, z), (4.7, 4.7, 0.30), m["mn_grey"], e, 0.0)
        E.solid("kk_spire", [(-2.1, -2.1, 13.5), (2.1, -2.1, 13.5), (2.1, 2.1, 13.5), (-2.1, 2.1, 13.5), (0, 0, 20.6)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m["mn_slate"], e, False)
        for sx in (-1, 1):
            for sy in (-1, 1):
                E.solid("kk_pin", [(sx * 2.0 + a * 0.32, sy * 2.0 + b * 0.32, 13.4) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(sx * 2.0, sy * 2.0, 15.2)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m["mn_grey"], e, False)
        lathe("kk_clock", [(0.0001, 0.05), (1.0, 0.05), (1.06, 0.03), (1.06, -0.02)], m["mn_frame"], e, (0, 0, 0), 48, False).matrix_local = tr((0, -2.21, 10.4)) @ rot(PI / 2, 4, "X")
        for a, l_, w in ((-0.6, 0.55, 0.10), (2.5, 0.82, 0.07)):
            o = bx("kk_hand", (0, 0, l_ / 2), (w, 0.03, l_), m["mn_iron"], None, 0.0)
            o.parent = e
            o.matrix_local = tr((0, -2.285, 10.4)) @ rot(a, 4, "Y") @ tr((0, 0, l_ / 2))
        for x in (-0.55, 0.55):
            bx("kk_louv", (x, -2.22, 7.9), (0.75, 0.06, 1.9), m["mn_iron"], e, 0.0)
        bx("kk_door", (0, -2.23, 1.35), (1.7, 0.08, 2.7), m["mn_door"], e, 0.0)
        P = [(-3.6, 2.2, -0.4), (3.6, 2.2, -0.4), (3.6, 2.2, 6.0), (0, 2.2, 9.4), (-3.6, 2.2, 6.0)]
        E.solid("kk_nave", P + [(a, 18.0, c) for a, _, c in P], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 4, 9, 5), (1, 6, 7, 2)], m["mn_kirk"], e, False)
        for s in (-1, 1):
            a = math.atan2(3.4, 3.6)
            bx("kk_roof", (0, 0, 0), (5.3, 16.4, 0.12), m["mn_slate2"], e, 0.0).matrix_local = tr((s * 1.95, 10.1, 7.65)) @ rot(s * a, 4, "Y")

    def set(self, on, lamps=0.0, wins=(0.0,) * 8, cam=(0, 0, 0), glow=0.30, car=0.0, jump=0.0, roll=0.0):
        """jump: how high the yellow house is thrown; car 0..1: its alarm lights."""
        show(self.all, on)
        self.lk.inputs["Emission Strength"].default_value = 5.0 * lamps
        for o in self.pt:
            o.data.energy = 210.0 * lamps if on else 0.0
        for p, h in zip(self.lamps, self.halo):
            h(p + V3((0, 0, 0.1)) if on else V3((0, 0, -300)), cam, 2.6, glow * lamps if on else 0.0)
        for k, w in zip(self.win, wins):
            k.inputs["Emission Strength"].default_value = 1.5 * w
        self.house[1].matrix_local = tr((0, 0, jump)) @ self.yel0 @ rot(roll, 4, "Y")
        self.ck.inputs["Emission Strength"].default_value = 9.0 * car
        for k, h in enumerate(self.chal):
            p = V3((TOWNX - 1.7 + (-0.62, 0.62)[k % 2], 14.6 + (-1.86, 1.86)[k // 2], 0.75))
            h(p if on else V3((0, 0, -300)), cam, 1.15, 0.85 * car if on else 0.0)


def car(m, par):
    """A small round car, 3.7 m long, its nose to -Y. Returns (empty, the node of its indicator lights)."""
    e = H.empty("vl_car", par)
    q, k = V.emit("mn_blink", (1.0, 0.42, 0.05), 0.0)
    rows = []
    for y in np.linspace(-1.85, 1.85, 40):
        u = y / 1.85
        w = 0.80 * (1 - 0.16 * abs(u) ** 4) * (1 if abs(u) < 0.985 else 0.93)
        t = 0.86 - 0.16 * max(0, -u - 0.45) - 0.05 * max(0, u - 0.7)
        rows.append([(C(a) * w * (abs(C(a)) ** -0.45 if abs(C(a)) > 0.05 else 1.0) * 0.86, y, 0.24 + (t - 0.24) * (0.5 + 0.5 * math.copysign(abs(S(a)) ** 0.45, S(a)))) for a in [2 * PI * i / 40 for i in range(40)]])
    D.loft("vc_body", rows, m["mn_carp"], e)
    rows = []
    for z, y0, y1, w in ((0.80, -1.02, 1.66, 0.745), (1.10, -0.66, 1.50, 0.690), (1.34, -0.32, 1.22, 0.600), (1.40, -0.18, 1.06, 0.520)):
        rows.append([(C(a) * w * (0.93 if abs(S(a)) > 0.9 else 1.0), (y0 + y1) / 2 + math.copysign(abs(S(a)) ** 0.55, S(a)) * (y1 - y0) / 2, z) for a in [2 * PI * i / 44 for i in range(44)]])
    D.loft("vc_glass", rows, m["mn_carg"], e)
    D.loft("vc_top", [[(x * k_, 0.44 + (y - 0.44) * k_, z) for x, y, _ in rows[-1]] for k_, z in ((1.03, 1.375), (1.0, 1.410), (0.80, 1.432), (0.0001, 1.440))], m["mn_carp"], e)
    for s in (-1, 1):
        for y in (-1.16, 1.16):
            lathe("vc_wheel", [(0.0001, 0.09), (0.19, 0.09), (0.21, 0.07), (0.30, 0.08), (0.315, 0.03), (0.315, -0.08), (0.0001, -0.08)], m["mn_iron"], e, (0, 0, 0), 28, False).matrix_local = tr((s * 0.72, y, 0.315)) @ rot(s * PI / 2, 4, "Y")
        for y in (-1.80, 1.80):
            bx("vc_ind", (s * 0.60, y, 0.66), (0.16, 0.14, 0.10), q, e, 0.01)
        bx("vc_head", (s * 0.42, -1.815, 0.62), (0.20, 0.10, 0.13), m["mn_frame"], e, 0.03)
    return e, k


# ---------------------------------------------------------------- her kitchen
class Kitchen:
    """Night in the yellow house: a table under a lamp, a window, a shelf with plates. set(on, t, hop): hop = height everything jumps."""

    def __init__(self, m):
        r = self.root = H.empty("rk_root")
        r.location = (ROOMX, 0, 0)
        Q.plane("rk_floor", -2.6, 2.6, -3.2, 1.6, 0.0, m["mn_wood"], 2, 2, r, 1)
        E.wall("rk_back", -2.6, 2.6, 2.5, [(-0.55, 0.62, 1.02, 2.06)], m["mn_kwall"], r, 0.004, 3).matrix_local = tr((0, 1.35, 0))
        bx("rk_dado", (0, 1.335, 0.42), (5.2, 0.03, 0.84), m["mn_kdado"], r, 0.0), bx("rk_rail", (0, 1.318, 0.86), (5.2, 0.06, 0.05), m["mn_frame"], r, 0.0)
        for s in (-1, 1):
            bx("rk_side", (s * 2.6, -0.8, 1.25), (0.06, 4.4, 2.5), m["mn_kwall"], r, 0.0)
        bx("rk_ceil", (0, -0.8, 2.53), (5.3, 4.5, 0.06), m["mn_kwall"], r, 0.0)
        for x in (-0.55, 0.035, 0.62):
            bx("rk_mul", (x, 1.36, 1.54), (0.06, 0.07, 1.08), m["mn_frame"], r, 0.0)
        for z in (1.02, 1.54, 2.06):
            bx("rk_mur", (0.035, 1.355, z), (1.23, 0.075, 0.05), m["mn_frame"], r, 0.0)
        bx("rk_sill", (0.035, 1.27, 0.985), (1.36, 0.22, 0.04), m["mn_frame"], r, 0.0)
        self.night = Q.plane("rk_out", -9.0, 9.0, -2.0, 12.0, 0.0, m["mn_night"], 2, 2, r, 1)
        self.night.matrix_local = tr((0, 12.0, 0)) @ rot(PI / 2, 4, "X")
        # what jumps
        T = self.tab = H.empty("rk_tab", r)
        lathe("rk_top", MI.round6([(0.0001, 0.745), (0.560, 0.745), (0.570, 0.735), (0.565, 0.712), (0.0001, 0.712)], 3), m["mn_wood"], T, (0, 0, 0), 64, False)
        lathe("rk_leg", [(0.050, 0.71), (0.038, 0.45), (0.060, 0.20), (0.24, 0.05), (0.24, 0.0), (0.0001, 0.0)], m["mn_wood"], T, (0, 0, 0), 32, False)
        self.cup = cup(m, r, "rk_cup")
        self.plate = BS.plate(m, r, (0, 0, 0), 0.105)
        self.lamp = H.empty("rk_lamp", r, (0.02, -0.02, 2.48))
        D.tube("rk_cord", [V3((0, 0, 0)), V3((0, 0, -0.62))], 0.005, m["mn_iron"], self.lamp)
        lathe("rk_shade", [(0.045, -0.60), (0.060, -0.64), (0.215, -0.80), (0.222, -0.815), (0.205, -0.800), (0.050, -0.645)], m["mn_yellsh"], self.lamp, (0, 0, 0), 48, False)
        q, self.bk = V.emit("rk_bulb", (1.0, 0.78, 0.46), 0.0)
        lathe("rk_bulb", [(0.042 * S(a), -0.76 - 0.042 * C(a)) for a in np.linspace(0.01, PI - 0.01, 14)], q, self.lamp, (0, 0, 0), 20, False)
        bx("rk_shelf", (-1.42, 1.22, 1.52), (1.05, 0.22, 0.035), m["mn_wood"], r, 0.004)
        self.row = []
        for k in range(5):
            e = H.empty("rk_pl", r)
            o = lathe("rk_dish", [(0.0001, 0.0), (0.060, 0.0), (0.105, 0.014), (0.107, 0.018), (0.060, 0.008), (0.0001, 0.007)], m[("mn_cup", "mn_yellsh", "mn_frame")[k % 3]], e, (0, 0, 0), 32, False)
            o.matrix_local = tr((0, 0, 0.107)) @ rot(PI / 2 - 0.16, 4, "X")
            self.row.append((e, -1.84 + 0.21 * k))
        self.pt = BZ.lamp("rk_pt", "POINT", (1.0, 0.72, 0.40), 0, 0.09)
        self.all = fam(r)
        self.set(False)

    def set(self, on, t=0.0, hop=0.0, late=0.0, on_=1.0, swing=0.0):
        """hop: metres in the air; late: seconds since the blow (what is loose keeps rattling)."""
        show(self.all, on)
        self.bk.inputs["Emission Strength"].default_value = 6.0 * on_
        self.pt.data.energy = 58.0 * on_ if on else 0.0
        self.tab.location = (0, 0, 0.35 * hop)
        self.cup.matrix_local = tr((-0.20, -0.16, 0.746 + hop * 1.5)) @ rot(1.2 * hop, 4, "Y")
        self.plate.location = (0.16, -0.10, 0.747 + hop * 1.1)
        self.plate.rotation_euler = (0.5 * hop, -0.7 * hop, 0)
        self.lamp.rotation_euler = (swing, 0.7 * swing, 0)
        L = tr((ROOMX + 0.02, -0.02, 2.48)) @ rot(0.7 * swing, 4, "Y") @ rot(swing, 4, "X")
        self.pt.location = L @ V3((0, 0, -0.80))
        for k, (e, x) in enumerate(self.row):
            e.matrix_local = tr((x, 1.24, 1.538 + hop * (0.7 + 0.12 * (k % 3)))) @ rot(0.9 * hop * (-1) ** k, 4, "Y")


def lastmats(m):
    n, g = D.mat, Q.gloss
    m["mn_wool"], m["mn_face"] = n("mn_wool", (0.720, 0.700, 0.640), 1.0, (0.600, 0.580, 0.520), 14, 0.9), n("mn_face", (0.028, 0.026, 0.026), 0.9)
    m["mn_carp"], m["mn_carg"] = g(n("mn_carp", (0.330, 0.480, 0.470), 0.25), 0.2, 0.6), g(n("mn_carg", (0.020, 0.024, 0.030), 0.08), 0.05, 0.6)
    m["mn_kwall"], m["mn_kdado"] = n("mn_kwall", (0.640, 0.520, 0.300), 0.92, (0.560, 0.450, 0.255), 2.2, 0.08), n("mn_kdado", (0.190, 0.330, 0.330), 0.8, (0.160, 0.285, 0.285), 3.0, 0.08)
    m["mn_yellsh"] = g(n("mn_yellsh", (0.800, 0.500, 0.090), 0.4), 0.3, 0.45)
    m["mn_night"], m["mn_nightk"] = V.emit("mn_nightm", (0.110, 0.155, 0.235), 0.5)
    return m


def waxpaper(m):
    """A square of waxed paper, unfolded, its corners standing up a little; a pebble on it."""
    e = H.empty("mn_waxr")
    u, v = np.meshgrid(np.linspace(-1, 1, 40), np.linspace(-1, 1, 40))
    r = np.maximum(np.abs(u), np.abs(v))
    z = 0.002 + 0.030 * np.clip(np.abs(u) * np.abs(v) - 0.35, 0, 1) ** 1.3 + 0.0016 * np.abs(np.sin(9 * u + 5 * v)) * (r > 0.2) + 0.002 * (np.abs(u) < 0.03) + 0.002 * (np.abs(v) < 0.03)
    o = SA.gridfast("mn_waxp", 0.155 * u, 0.155 * v, z, m["mn_wax"])
    o.parent = e
    boulder(random.Random(7), "mn_waxs", (0.112, -0.100, 0.016), (0.030, 0.024, 0.018), m["mn_stone"], 0.4, 0.85, e)
    return e


class Folk:
    """Three neighbours who look up. set(at, t, up): they stand in front of the church, their backs to us."""

    def __init__(self, m):
        n = D.mat
        m["mn_tweed"], m["mn_navy"], m["mn_ghair"] = n("mn_tweed", (0.260, 0.200, 0.120), 0.95, (0.190, 0.145, 0.085), 240, 0.5), n("mn_navy", (0.055, 0.075, 0.120), 0.9, (0.040, 0.056, 0.095), 220, 0.4), n("mn_ghair", (0.420, 0.410, 0.390), 0.6, (0.300, 0.290, 0.275), 420, 0.1)
        self.a = BT.Homem(m, "nba", 1.06, (0.560, 0.380, 0.290), "mn_tweed", "mn_navy", "mn_ghair", seed=31, key="mn_navy")
        self.b = BT.Homem(m, "nbb", 1.12, (0.330, 0.200, 0.130), "mn_navy", "mn_trou", "mn_iron", seed=33, key="mn_navy")
        self.c = FU.Mama(dict(m, fu_wool=m["mn_jack2"]))
        self.hide()

    def hide(self):
        for q in (self.a, self.b, self.c):
            q.hide()

    def objs(self):
        return [o for q in (self.a, self.b, self.c) for o in q.objs()]

    def set(self, at, t=0.0, up=1.0):
        for k, (q, x, y, a) in enumerate(((self.a, -1.15, 41.4, 0.15), (self.b, 1.45, 42.0, -0.16), (self.c, -0.42, 42.6, 0.04))):
            M_ = tr(at) @ tr((x, y, 0.03)) @ rot(PI + a, 4, "Z")
            nd = -0.08 - 0.46 * float(ease(up, 0.10 * k, 0.70 + 0.10 * k))
            kw = dict(nod=nd, turn=0.05 * S(0.9 * t + k))
            if k == 1:                                          # he scratches the back of his head
                w = M_ @ B.grip(V3((-0.215, 0.090, 1.560)), V3((0.62, 0.20, 0.72)), V3((0.55, -0.82, -0.10)))
                q.pose(M_, dict(lids=1.0), None, hands=(w, None), hint=(0.95, 0.20, 0.10), **kw)
            elif k == 0:
                q.pose(M_, dict(lids=1.0), None, **kw)
            else:
                q.pose(M_, dict(lids=1.0), **kw)


class Grouse:
    """A round brown mountain bird sitting still, 30 cm. set(M, look): look = which way its head is turned."""

    def __init__(self, m):
        q = m["mn_gro"] = D.mat("mn_gro", (0.330, 0.235, 0.150), 0.95, (0.130, 0.095, 0.065), 95, 0.5)
        w = m["mn_grow"] = D.mat("mn_grow", (0.700, 0.670, 0.610), 0.95, (0.560, 0.520, 0.450), 70, 0.4)
        e = self.root = H.empty("gb_root")
        o = lathe("gb_body", [(0.0001, -0.150), (0.060, -0.135), (0.092, -0.080), (0.100, -0.010), (0.086, 0.060), (0.052, 0.110), (0.0001, 0.128)], q, e, (0, 0, 0), 36, False)
        o.matrix_local = tr((0, 0, 0.100)) @ rot(PI / 2 - 0.42, 4, "X")
        o = lathe("gb_belly", [(0.0001, -0.105), (0.055, -0.090), (0.080, -0.030), (0.076, 0.030), (0.040, 0.078), (0.0001, 0.088)], w, e, (0, 0, 0), 32, False)
        o.matrix_local = tr((0, -0.018, 0.080)) @ rot(PI / 2 - 0.42, 4, "X")
        E.solid("gb_tail", [(-0.030, 0.105, 0.075), (0.030, 0.105, 0.075), (0.050, 0.215, 0.050), (-0.050, 0.215, 0.050), (-0.030, 0.105, 0.060), (0.030, 0.105, 0.060), (0.050, 0.215, 0.042), (-0.050, 0.215, 0.042)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], q, e, False)
        for s in (-1, 1):
            o = lathe("gb_wing", [(0.0001, -0.120), (0.030, -0.085), (0.048, -0.010), (0.040, 0.060), (0.0001, 0.095)], q, e, (0, 0, 0), 24, False)
            o.matrix_local = tr((s * 0.078, 0.020, 0.105)) @ rot(PI / 2 - 0.30, 4, "X") @ rot(s * 0.10, 4, "Y") @ Matrix.Diagonal((0.50, 1, 1, 1))
        h = self.head = H.empty("gb_head", e, (0, -0.100, 0.190))
        lathe("gb_skull", [(0.052 * S(a), -0.052 * C(a)) for a in np.linspace(0.01, PI - 0.01, 14)], q, h, (0, 0, 0), 26, False)
        lathe("gb_neck", [(0.060, -0.075), (0.052, -0.040), (0.046, 0.0)], q, h, (0, 0.016, 0), 24, False)
        lathe("gb_beak", [(0.013, 0.0), (0.010, 0.012), (0.0001, 0.026)], m["mn_iron"], h, (0, 0, 0), 12, False).matrix_local = tr((0, -0.046, -0.004)) @ rot(PI / 2 + 0.25, 4, "X")
        for s in (-1, 1):
            lathe("gb_eye", [(0.0075 * S(a), -0.0075 * C(a)) for a in np.linspace(0.01, PI - 0.01, 8)], Q.gloss(D.mat("mn_groe", (0.006, 0.005, 0.005), 0.1), 0.08, 0.6), h, (0, 0, 0), 12, False).matrix_local = tr((s * 0.043, -0.026, 0.010))
        self.ob = [o for o in fam(e) if o.type in ("MESH", "CURVE")]
        self.set()

    def set(self, M=None, look=0.0, bob=0.0):
        show(self.ob, M is not None)
        if M is not None:
            self.root.matrix_world = M
            self.head.rotation_euler = (bob, 0, look)

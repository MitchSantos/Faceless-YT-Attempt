"""EP77: a small croft on an island without trees to speak of, a room with two windows, and ten thousand birds.
West is +X (blue curtains, sea, the sun goes down there), east is -X (red curtains). The floor of the croft is z = 0, the sea lies at SEA.
Every flock is a closed function of the time, so any frame can be drawn on any machine."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import basso as BS
import belle as BL
import bengal as B
import birch as BI
import breizh as BZ
import car as K
import detail as D
import eire as E
import gogae as GO
import gott as GT
import hag as H
import hunan as HU
import mirador as MI
import ruban as RU
import soot as SO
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
SEA = -7.0
LX, LY, HH, TH = 2.10, 2.30, 2.04, 0.55                         # half the room, its height, the thickness of the walls
WY, WW, WZ0, WZ1 = 0.62, 0.45, 0.80, 1.74                       # both windows: middle (y), half the width, sill, lintel
MX, MY, MZ = -16.0, -26.0, -1.6                                 # my own house on the same island


def _sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- the island
def gz(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    a, r = np.arctan2(y, x), np.hypot(x, y)
    shore = 58 + 9 * np.sin(2 * a + 0.6) + 5 * np.sin(5 * a + 1.2) + 5 * V.nz(x, y, 0.035, 4)
    d = shore - r
    n = 1.5 * V.nz(x, y, 0.045, 3) + 0.42 * V.nz(x, y, 0.16, 8) + 0.07 * V.nz(x, y, 0.8, 5)
    h = SEA - 2.6 + 3.3 * _sm((d + 3) / 7.0) + 6.6 * _sm((d - 1.5) / 34.0) + n * _sm(d / 14.0)
    h = h + 7.5 * np.exp(-((x + 34) ** 2 + (y - 34) ** 2) / 520.0)
    h = h - 4.6 * _sm((x - 7.0) / 24.0) * _sm((d - 1.0) / 8.0) - 3.4 * _sm((-x - 8.0) / 26.0) * _sm((d - 1.0) / 8.0) * np.exp(-((y - 1) / 14.0) ** 2)    # both windows look out over the sea
    for cx, cy, cz, r0, r1 in ((0.0, 0.0, -0.10, 6.5, 13.0), (MX, MY, MZ - 0.10, 6.5, 13.0)):
        k = _sm((np.hypot(x - cx, y - cy) - r0) / (r1 - r0))
        h = h * k + (cz + 0.05 * V.nz(x, y, 0.8, 5)) * (1 - k)
    return h


def gz1(x, y):
    return float(gz([float(x)], [float(y)])[0])


# ---------------------------------------------------------------- materials
def turf(name="mu_turf"):
    """Short wet grass, paler where it is dry; bare rock where it is steep or near the sea."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, at = N("TexCoord"), N("Attribute")
    at.attribute_name = "rock"

    def noise(scale, det, a, b_):
        q, r = N("TexNoise"), N("ValToRGB")
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = scale, det
        ln(tc.outputs["Object"], q.inputs["Vector"]), ln(q.outputs["Fac"], r.inputs[0])
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.34, 0.66
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*a, 1), (*b_, 1)
        return r.outputs[0], q.outputs["Fac"]
    g, gf = noise(0.9, 9, (0.080, 0.115, 0.045), (0.215, 0.225, 0.100))
    e, ef = noise(1.7, 9, (0.120, 0.122, 0.122), (0.250, 0.250, 0.240))
    mx = N("MixRGB")
    ln(at.outputs["Fac"], mx.inputs[0]), ln(g, mx.inputs[1]), ln(e, mx.inputs[2]), ln(mx.outputs[0], b.inputs["Base Color"])
    f1, bp = N("TexNoise"), N("Bump")
    f1.inputs["Scale"].default_value, f1.inputs["Detail"].default_value = 9.0, 9
    ln(tc.outputs["Object"], f1.inputs["Vector"]), ln(f1.outputs["Fac"], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.55, 0.06
    ln(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.9, 0.15
    return m


def feather(name="mu_feather"):
    """A starling in winter: nearly black, a green and violet sheen, small pale tips."""
    m = D.mat(name, (0.020, 0.024, 0.026), 0.34, (0.011, 0.011, 0.017), 60, 0.2)
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    at, vo, r, mx = N("Attribute"), N("TexVoronoi"), N("ValToRGB"), N("MixRGB")
    at.attribute_name = "own"
    vo.inputs["Scale"].default_value = 95
    ln(at.outputs["Vector"], vo.inputs["Vector"]), ln(vo.outputs["Distance"], r.inputs[0])
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.16, 0.26
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (1, 1, 1, 1), (0, 0, 0, 1)
    old = b.inputs["Base Color"].links[0].from_socket
    ln(r.outputs[0], mx.inputs[0]), ln(old, mx.inputs[1]), ln(mx.outputs[0], b.inputs["Base Color"])
    mx.inputs[2].default_value = (0.330, 0.290, 0.210, 1)
    lw, cr = N("LayerWeight"), N("ValToRGB")
    ln(lw.outputs["Facing"], cr.inputs[0])
    cr.color_ramp.elements[0].color, cr.color_ramp.elements[1].color = (0.05, 0.42, 0.30, 1), (0.34, 0.12, 0.52, 1)
    ln(cr.outputs[0], b.inputs["Specular Tint"])
    b.inputs["Specular IOR Level"].default_value = 0.75
    return m


def himmel(name="mu_himmel"):
    """The sky on a ball: a gradient, streaks of cloud, light round the place where the sun is. Returns (material, dict of sockets)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new

    def ma(op, a, b=None, clamp=False):
        n = N("Math")
        n.operation, n.use_clamp = op, clamp
        for i, v in enumerate((a, b)):
            if v is not None:
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    ln(v, n.inputs[i])
        return n.outputs[0]
    tc, nm, sx = N("TexCoord"), N("VectorMath"), N("SeparateXYZ")
    nm.operation = "NORMALIZE"
    ln(tc.outputs["Object"], nm.inputs[0]), ln(nm.outputs[0], sx.inputs[0])
    x, y, z = (sx.outputs[k] for k in "XYZ")
    up = N("MapRange")
    up.interpolation_type = "SMOOTHERSTEP"
    up.inputs["From Min"].default_value, up.inputs["From Max"].default_value = -0.02, 0.62
    ln(z, up.inputs["Value"])
    mx, cl, no, mp, cm = N("MixRGB"), N("MixRGB"), N("TexNoise"), N("CombineXYZ"), N("MapRange")
    ln(up.outputs["Result"], mx.inputs[0])
    dv = ma("ADD", ma("MAXIMUM", z, 0.0), 0.16)
    w = N("Value")
    ln(ma("ADD", ma("DIVIDE", x, dv), w.outputs[0]), mp.inputs[0]), ln(ma("MULTIPLY", ma("DIVIDE", y, dv), 0.55), mp.inputs[1])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Distortion"].default_value = 0.85, 7, 0.5
    ln(mp.outputs[0], no.inputs["Vector"]), ln(no.outputs["Fac"], cm.inputs["Value"])
    cm.interpolation_type = "SMOOTHSTEP"
    cm.inputs["From Min"].default_value, cm.inputs["From Max"].default_value = 0.42, 0.70
    ck = N("Value")
    ln(ma("MULTIPLY", cm.outputs["Result"], ck.outputs[0]), cl.inputs[0]), ln(mx.outputs[0], cl.inputs[1])
    vd, vs, dt = N("Value"), N("Value"), N("Value")             # the direction of the sun
    s = ma("ADD", ma("ADD", ma("MULTIPLY", x, vd.outputs[0]), ma("MULTIPLY", y, vs.outputs[0])), ma("MULTIPLY", z, dt.outputs[0]))
    sp = ma("MAXIMUM", s, 0.0)
    band = ma("MULTIPLY", ma("EXPONENT", ma("MULTIPLY", ma("POWER", ma("DIVIDE", z, 0.085), 2.0), -1.0)), ma("POWER", sp, 5.0))
    g = ma("ADD", ma("MULTIPLY", band, 0.70), ma("ADD", ma("MULTIPLY", ma("POWER", sp, 60.0), 0.55), ma("MULTIPLY", ma("POWER", sp, 9.0), 0.20)))
    gk, gc, vm, ad, em, ou, k = N("Value"), N("RGB"), N("VectorMath"), N("VectorMath"), N("Emission"), N("OutputMaterial"), N("Value")
    vm.operation, ad.operation = "SCALE", "ADD"
    ln(gc.outputs[0], vm.inputs[0]), ln(ma("MULTIPLY", ma("MULTIPLY", g, gk.outputs[0]), ma("SUBTRACT", 1.15, ma("MULTIPLY", cm.outputs["Result"], 0.45))), vm.inputs["Scale"])
    ln(cl.outputs[0], ad.inputs[0]), ln(vm.outputs[0], ad.inputs[1]), ln(ad.outputs[0], em.inputs["Color"]), ln(k.outputs[0], em.inputs["Strength"]), ln(em.outputs[0], ou.inputs[0])
    return m, dict(lo=mx.inputs[1], hi=mx.inputs[2], cloud=cl.inputs[2], ck=ck.outputs[0], gold=gc.outputs[0], gk=gk.outputs[0], k=k.outputs[0], w=w.outputs[0], sx=vd.outputs[0], sy=vs.outputs[0], sz=dt.outputs[0])


def seawater(name="mu_sea"):
    m = D.mat(name, (0.014, 0.026, 0.032), 0.13)
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, w, ad = N("TexCoord"), N("Value"), []
    for (sx, sy), sc, k in (((0.22, 0.10), 1.0, 1.0), ((1.1, 0.6), 1.0, 0.30), ((4.0, 2.6), 1.0, 0.07)):
        mp, no, mu, cb = N("Mapping"), N("TexNoise"), N("Math"), N("CombineXYZ")
        mp.inputs["Scale"].default_value = (sx, sy, 1.0)
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = sc, 3
        mu.operation, mu.inputs[1].default_value = "MULTIPLY", k
        ln(tc.outputs["Object"], mp.inputs[0]), ln(w.outputs[0], cb.inputs[2]), ln(cb.outputs[0], mp.inputs["Location"]), ln(mp.outputs[0], no.inputs["Vector"]), ln(no.outputs["Fac"], mu.inputs[0])
        ad.append(mu.outputs[0])
    a1, a2, bp = N("Math"), N("Math"), N("Bump")
    ln(ad[0], a1.inputs[0]), ln(ad[1], a1.inputs[1]), ln(a1.outputs[0], a2.inputs[0]), ln(ad[2], a2.inputs[1]), ln(a2.outputs[0], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.55, 0.80
    ln(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.6
    return m, w.outputs[0]


def mats():
    m = MI.mats()
    n, g = D.mat, Q.gloss
    m.update(
        mu_turf=turf(), mu_feather=feather(), mu_wing=n("mu_wing", (0.030, 0.026, 0.024), 0.5, (0.018, 0.016, 0.018), 40, 0.2), mu_beak=n("mu_beak", (0.560, 0.360, 0.060), 0.45), mu_leg=n("mu_leg", (0.300, 0.120, 0.070), 0.6),
        mu_far=n("mu_far", (0.012, 0.012, 0.015), 0.9),
        mu_lime=n("mu_lime", (0.640, 0.635, 0.600), 0.9, (0.520, 0.520, 0.495), 3.0, 0.25), mu_in=n("mu_in", (0.500, 0.520, 0.500), 0.9, (0.430, 0.450, 0.435), 2.4, 0.18),
        mu_cut=n("mu_cut", (0.145, 0.140, 0.135), 0.95, (0.085, 0.083, 0.082), 6, 0.6),
        mu_thatch=n("mu_thatch", (0.300, 0.265, 0.190), 0.95, (0.175, 0.150, 0.105), 14, 0.8), mu_rope=n("mu_rope", (0.400, 0.335, 0.215), 0.95, (0.300, 0.245, 0.150), 160, 0.6),
        mu_stone=n("mu_stone", (0.235, 0.232, 0.225), 0.9, (0.145, 0.145, 0.142), 5, 0.6), mu_stone2=n("mu_stone2", (0.300, 0.290, 0.265), 0.9, (0.190, 0.185, 0.172), 5, 0.6),
        mu_slate=n("mu_slate", (0.070, 0.076, 0.088), 0.6, (0.045, 0.050, 0.060), 3, 0.3), mu_ceil=U._wood("mu_ceil", (0.230, 0.200, 0.160), (0.150, 0.128, 0.102), "y", 1.4, 0.35),
        mu_beam=U._wood("mu_beam", (0.150, 0.110, 0.078), (0.092, 0.066, 0.047), "x", 1.3, 0.6), mu_sash=n("mu_sash", (0.600, 0.590, 0.550), 0.5, (0.520, 0.510, 0.470), 9, 0.15),
        mu_shut=U._wood("mu_shut", (0.330, 0.340, 0.290), (0.235, 0.245, 0.205), "z", 1.5, 0.35), mu_bar=U._wood("mu_bar", (0.190, 0.120, 0.070), (0.125, 0.078, 0.046), "x", 1.6, 0.45),
        mu_blue=n("mu_blue", (0.050, 0.135, 0.330), 0.95, (0.040, 0.108, 0.270), 260, 0.4), mu_red=n("mu_red", (0.430, 0.045, 0.035), 0.95, (0.350, 0.034, 0.027), 260, 0.4),
        mu_iron=g(n("mu_iron", (0.030, 0.030, 0.032), 0.5, (0.045, 0.036, 0.030), 12, 0.3), 0.45, 0.5), mu_brass=BI._metal(n("mu_brass", (0.70, 0.50, 0.22), 0.3, (0.58, 0.40, 0.17), 8, 0.05), 0.92),
        mu_heath=n("mu_heath", (0.085, 0.105, 0.045), 0.85, (0.150, 0.150, 0.070), 3, 0.2), mu_trunk=n("mu_trunk", (0.115, 0.100, 0.085), 0.9, (0.065, 0.056, 0.048), 9, 0.6), mu_hedge=n("mu_hedge", (0.060, 0.082, 0.038), 0.85, (0.095, 0.115, 0.050), 3, 0.2),
        mu_bed=U._wood("mu_bed", (0.250, 0.150, 0.085), (0.165, 0.096, 0.054), "x", 1.6, 0.25), mu_sheet=n("mu_sheet", (0.680, 0.670, 0.640), 0.95, (0.600, 0.592, 0.565), 220, 0.25),
        mu_night=VD.stripes("mu_night", [(0.560, 0.585, 0.610), (0.560, 0.585, 0.610), (0.560, 0.585, 0.610), (0.250, 0.330, 0.450)], 0.044, "X", 0.05),
        mu_navy=n("mu_navy", (0.026, 0.040, 0.085), 0.95, (0.018, 0.029, 0.064), 300, 0.7), mu_navyr=n("mu_navyr", (0.022, 0.034, 0.072), 0.95, (0.015, 0.024, 0.052), 300, 0.7), mu_uni=n("mu_uni", (0.360, 0.500, 0.600), 0.9),
        mu_hair=n("mu_hair", (0.780, 0.775, 0.755), 0.6, (0.680, 0.675, 0.660), 420, 0.05), mu_iris=n("mu_iris", (0.110, 0.200, 0.300), 0.2, (0.060, 0.120, 0.190), 160),
        mu_soot=n("mu_soot", (0.012, 0.011, 0.011), 1.0, (0.022, 0.020, 0.019), 8, 0.5), mu_peat=n("mu_peat", (0.050, 0.030, 0.020), 1.0, (0.030, 0.018, 0.012), 18, 0.8), mu_pine=U._wood("mu_pine", (0.360, 0.235, 0.130), (0.270, 0.170, 0.092), "x", 2.0, 0.2),
        mu_skin2=n("mu_skin2", (0.540, 0.335, 0.250), 0.5, (0.470, 0.270, 0.200), 60, 0.12), mu_nail2=n("mu_nail2", (0.640, 0.470, 0.390), 0.4),
    )
    m["mu_skin"] = RU.skin("mu_skin", (0.590, 0.385, 0.300), (0.520, 0.320, 0.240), (0.600, 0.240, 0.190), (0.300, 0.170, 0.130), 0.06)
    m["mu_mine"] = RU.skin("mu_mine", (0.610, 0.400, 0.295), (0.540, 0.330, 0.235), (0.600, 0.230, 0.175), (0.300, 0.165, 0.120), 0.05)
    m["mu_nail"] = n("mu_nail", (0.690, 0.470, 0.385), 0.35)
    m["mu_him"], m["mu_hk"] = himmel()
    m["mu_sea"], m["mu_seaw"] = seawater()
    m["mu_win"], m["mu_wink"] = V.emit("mu_win", (1.0, 0.52, 0.13), 0.0)
    m["mu_ember"], m["mu_emberk"] = V.emit("mu_ember", (1.0, 0.26, 0.04), 0.0)
    m["mu_shade"], m["mu_shadek"] = V.emit("mu_shade", (1.0, 0.62, 0.24), 0.0)
    m["mu_disc"], m["mu_disck"] = V.emit("mu_disc", (1.0, 0.70, 0.34), 0.0)
    m["mu_pale"], m["mu_palek"] = V.emit("mu_pale", (1.0, 0.90, 0.70), 0.22)
    m["mu_palek"].inputs["Base Color"].default_value = (0.760, 0.720, 0.620, 1)
    return m


# ---------------------------------------------------------------- birds
def tpl_far():
    """Eight points: enough for a bird that is a few pixels wide. (points, wing weight, faces, material index)"""
    v = [(0, 0.44, 0), (0, -0.42, 0), (0.075, 0.02, 0), (-0.075, 0.02, 0), (0.02, 0.20, 0), (0.02, -0.12, 0), (0.56, -0.10, 0), (-0.56, -0.10, 0)]
    return np.array(v, float), np.array([0, 0, 0, 0, 0, 0, 1, 1.0]), [(0, 3, 1, 2), (4, 5, 6), (4, 7, 5)], [0, 0, 0]


def tpl_near(folded=False):
    """A starling of 21 cm: body, short tail, pointed beak; wings spread or folded. Nose to +Y."""
    prof = [(0.118, 0.0006), (0.108, 0.0030), (0.093, 0.0052), (0.0915, 0.0095), (0.082, 0.0150), (0.070, 0.0172), (0.056, 0.0170), (0.038, 0.0215), (0.012, 0.0285), (-0.018, 0.0275), (-0.046, 0.0190), (-0.064, 0.0105), (-0.072, 0.0040)]
    lift = lambda y: 0.013 * float(np.interp(y, (0.0, 0.05, 0.075, 0.12), (0, 0.5, 1.0, 0.72)))    # noqa: E731
    n, v, w, f, mi = 10, [], [], [], []
    for y, r in prof:
        for i in range(n):
            a = 2 * PI * i / n
            v.append((r * C(a) * 0.96, y, r * S(a) + lift(y))), w.append(0.0)
    for j in range(len(prof) - 1):
        for i in range(n):
            f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)), mi.append(1 if j < 2 else 0)
    b = len(v)                                                  # the tail
    for x, y, z in ((0.008, -0.058, 0.004), (-0.008, -0.058, 0.004), (0.019, -0.120, 0.0), (0.0, -0.112, 0.001), (-0.019, -0.120, 0.0)):
        v.append((x, y, z)), w.append(0.0)
    f += [(b, b + 2, b + 3), (b, b + 3, b + 1), (b + 1, b + 3, b + 4)]
    mi += [2, 2, 2]
    if folded:
        for s in (-1, 1):
            b = len(v)
            for x, y, z in ((0.017, 0.046, 0.014), (0.0275, 0.020, 0.014), (0.0285, -0.012, 0.012), (0.018, -0.052, 0.008), (0.006, -0.088, 0.006),
                            (0.018, 0.044, -0.004), (0.0285, 0.016, -0.010), (0.0290, -0.014, -0.008), (0.0195, -0.050, 0.000), (0.007, -0.090, 0.003)):
                v.append((s * x, y, z)), w.append(0.0)
            for i in range(4):
                f.append((b + i, b + i + 1, b + 6 + i, b + 5 + i) if s > 0 else (b + i, b + 5 + i, b + 6 + i, b + i + 1)), mi.append(2)
        for s in (-1, 1):                                       # two thin legs
            b = len(v)
            for x, y, z in ((0.0008, 0.0, -0.022), (-0.0008, 0.0, -0.022), (-0.0010, 0.004, -0.052), (0.0010, 0.004, -0.052), (0.0055, 0.022, -0.053), (-0.0055, 0.022, -0.053)):
                v.append((s * 0.011 + x, y, z)), w.append(0.0)
            f += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 5, b + 4)]
            mi += [3, 3]
        return np.array(v, float), np.array(w), f, mi
    for s in (-1, 1):
        b = len(v)
        for u, le, te in ((0.0, 0.040, -0.030), (0.22, 0.056, -0.034), (0.45, 0.058, -0.030), (0.66, 0.042, -0.030), (0.84, 0.014, -0.036), (1.0, -0.024, -0.030)):
            for y in (le, te):
                v.append((s * (0.012 + 0.180 * u), y, 0.012)), w.append(u)
        for i in range(5):
            q = (b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2)
            f.append(q if s < 0 else q[::-1]), mi.append(2)
    return np.array(v, float), np.array(w), f, mi


class Birds:
    """n birds in one mesh. set(P, V, phase, amp, size, bank): places, where they fly to, the beat of the wings. set() hides them."""

    def __init__(self, name, n, mats_, tpl, own=False):
        v, w, f, mi = tpl
        self.n, self.v, self.w, self.k = n, v, w, len(v)
        me = self.me = bpy.data.meshes.new(name)
        F = np.array([list(q) + [-1] * (4 - len(q)) for q in f])
        A_ = (F[None] + np.where(F >= 0, 1, 0)[None] * (np.arange(n) * self.k)[:, None, None]).reshape(-1, 4)
        cnt = np.tile((F >= 0).sum(1), n)
        idx = A_[A_ >= 0]
        me.vertices.add(n * self.k), me.loops.add(len(idx)), me.polygons.add(len(cnt))
        me.loops.foreach_set("vertex_index", idx.astype(np.int32))
        me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(cnt)[:-1]]).astype(np.int32))
        me.polygons.foreach_set("material_index", np.tile(np.array(mi, np.int32), n))
        for q in mats_:
            me.materials.append(q)
        me.update(calc_edges=True)
        if own:                                                 # every bird has its own speckles
            r = np.random.default_rng(3)
            me.attributes.new("own", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", (v[None] + r.uniform(-4, 4, (n, 1, 3))).astype(np.float32).ravel())
        self.o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(self.o)
        self.set()

    def set(self, P=None, vel=None, ph=0.0, amp=0.75, size=1.0, bank=0.0, up=(0.011, 0.017, 1.0), lift=0.10):
        off = P is None or len(P) == 0
        self.o.hide_render = self.o.hide_viewport = off
        if off:
            return
        P, n = np.asarray(P, float), self.n
        d = np.asarray(vel, float) + 1e-9
        d = d / np.linalg.norm(d, axis=1, keepdims=True)
        up = np.broadcast_to(np.asarray(up, float), d.shape)
        s = np.cross(d, up)
        s = s / np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-6)
        u = np.cross(s, d)
        bank = np.broadcast_to(np.asarray(bank, float), (n,))[:, None]
        s, u = s * np.cos(bank) - u * np.sin(bank), u * np.cos(bank) + s * np.sin(bank)
        a = lift + np.broadcast_to(np.asarray(amp, float), (n,)) * np.sin(np.broadcast_to(np.asarray(ph, float), (n,)))
        a = a[:, None] * (0.75 + 0.35 * self.w[None])
        x0 = np.sign(self.v[:, 0]) * np.minimum(np.abs(self.v[:, 0]), 0.012)
        on = (self.w > 0)[None]
        dx = (self.v[:, 0] - x0)[None]
        X = np.where(on, x0[None] + dx * np.cos(a), self.v[:, 0][None])
        Z = np.where(on, self.v[:, 2][None] + np.abs(dx) * np.sin(a), self.v[:, 2][None])
        Y = np.broadcast_to(self.v[:, 1][None], X.shape)
        size = np.broadcast_to(np.asarray(size, float), (n,))[:, None, None]
        co = P[:, None] + size * (X[..., None] * s[:, None] + Y[..., None] * d[:, None] + Z[..., None] * u[:, None])
        self.me.vertices.foreach_set("co", co.astype(np.float32).ravel())
        self.me.update()


class Murmur:
    """Ten thousand of them, far away. fly(f, t): f(time) gives the places. cloud(), hand(), mixed() make such functions."""

    def __init__(self, m, n=10000):
        r = self.r = np.random.default_rng(7)
        self.b = Birds("mu_flock", n, [m["mu_far"]], tpl_far())
        self.b.o.visible_diffuse = False
        self.n = n
        self.th, self.q, self.w = r.uniform(0, 2 * PI, n), r.uniform(0, 1, n) ** 0.5, r.normal(0, 1, n).clip(-2.2, 2.2)
        self.u, self.ph, self.om = r.uniform(0, 1, n), r.uniform(0, 2 * PI, (n, 4)), r.uniform(0.75, 1.3, n)
        self.sz = r.uniform(0.85, 1.15, n)
        self.H = self._hands()

    def _hands(self):
        """The same points on the skin of a hand in four positions: spread, half closed, closed, one finger stretched out."""
        q = bpy.data.materials.new("mu_tmp")
        h = B.Hand("mu_tmp", q, q, 1)
        r, out, tri = np.random.default_rng(11), [], None
        for c, th in (((-0.06, -0.02, -0.04, -0.08), 0.02), ((0.42, 0.46, 0.44, 0.40), 0.25), ((0.86, 0.92, 0.90, 0.86), 0.55), ((0.04, 0.80, 0.90, 0.95), 0.50)):
            h.set(c, th)
            co = np.empty(len(h.me.vertices) * 3, np.float32)
            h.me.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3).astype(float)
            if tri is None:
                T = np.array([(p.vertices[0], p.vertices[j], p.vertices[j + 1]) for p in h.me.polygons for j in range(1, len(p.vertices) - 1)])
                ar = np.linalg.norm(np.cross(co[T[:, 1]] - co[T[:, 0]], co[T[:, 2]] - co[T[:, 0]]), axis=1)
                T, ar = T[co[T].mean(1)[:, 2] > -0.03], ar[co[T].mean(1)[:, 2] > -0.03]
                pick = r.choice(len(T), self.n, p=ar / ar.sum())
                a, b = r.random(self.n), r.random(self.n)
                a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
                tri = (T[pick], np.stack([1 - a - b, a, b], 1))
            out.append((co[tri[0]] * tri[1][:, :, None]).sum(1))
        for nm in {o.name for o in fam(h.root) + [h.ob]}:
            bpy.data.objects.remove(bpy.data.objects[nm])
        return out

    def boil(self, t, r, w=6.0):
        """Everyone flies small loops about his place: a shape that is alive."""
        a, b, c, d = self.ph.T
        o = w * self.om * t
        return r * np.stack([np.sin(o + a) * np.cos(b), np.cos(o + a) * np.cos(c) * 0.8 + 0.3 * np.sin(1.7 * o + d), np.sin(o + a) * np.sin(b) + 0.5 * np.cos(1.3 * o + c)], 1)

    def cloud(self, at, size, yaw=0.0, speed=1.0, seed=0.0):
        """at(t) -> its middle; size (long, wide, thick)."""
        a, b, c = size

        def f(t):
            s = t * speed + seed
            th = self.th + 0.55 * s * self.om
            x, y = self.q * np.cos(th), self.q * np.sin(th)
            z = self.w * 0.42 * np.sqrt(np.maximum(0.02, 1 - self.q ** 2))
            k = 0.26 + 0.74 * (0.5 + 0.5 * np.cos(2.9 * x - 1.25 * s + 0.6)) ** 1.3
            y, z = y * k * b, z * k * c
            g = 1.7 * x + 0.55 * s
            y, z = y * np.cos(g) - z * np.sin(g), y * np.sin(g) + z * np.cos(g)
            y, z = y + 0.42 * b * np.cos(1.5 * x - 0.62 * s), z + 0.50 * b * np.sin(2.0 * x + 0.80 * s + 0.4)
            P = np.stack([a * x, y, z], 1) + self.boil(t, 0.035 * a, 3.0)
            cy, sy = math.cos(yaw), math.sin(yaw)
            return P @ np.array([[cy, sy, 0], [-sy, cy, 0], [0, 0, 1.0]]) + np.asarray(at(t) if callable(at) else at, float)
        return f

    def hand(self, M, curl, r=0.55, arm=0.0, way=(0.0, 0.0, 1.0)):
        """M(t): matrix of the wrist (metres per metre of hand); curl(t): 0 spread, 1 half, 2 closed, 3 pointing. arm: part of the birds that trails off as an arm along way."""
        def f(t):
            c = max(0.0, min(2.999, curl(t)))
            i = int(c)
            P = self.H[i] * (1 - (c - i)) + self.H[min(3, i + 1)] * (c - i)
            m = np.array(M(t))
            P = P @ m[:3, :3].T + m[:3, 3]
            if arm:
                k = self.u < arm
                u = self.u / arm
                L = np.asarray(way, float)
                q = m[:3, 3] + u[:, None] ** 0.8 * L + np.stack([np.sin(3.1 * u + 0.7 * t), np.cos(2.3 * u - 0.5 * t), 0 * u], 1) * (0.10 * np.linalg.norm(L)) * u[:, None]
                wid = 0.030 * np.linalg.norm(m[:3, 0]) * (1 + 1.6 * u)
                q = q + np.stack([np.cos(self.th) * wid, np.sin(self.th) * wid, self.w * wid * 0.5], 1) * self.q[:, None]
                P = np.where(k[:, None], q, P)
            return P + self.boil(t, r)
        return f

    def mixed(self, f, g, t0, t1, late=0.45, order=None):
        """From shape f to shape g between t0 and t1; everybody leaves at another moment."""
        def h(t):
            o = self.u if order is None else order
            k = _sm(((t - t0) / (t1 - t0) - o * late) / (1 - late))[:, None]
            if k.max() <= 0:
                return f(t)
            if k.min() >= 1:
                return g(t)
            return f(t) * (1 - k) + g(t) * k
        return h

    def fly(self, f=None, t=0.0, size=0.6, bank=0.0):
        if f is None:
            return self.b.set()
        P, N_ = f(t), f(t + 0.03)
        self.b.set(P, (N_ - P) / 0.03, self.ph[:, 0] * 3 + 2 * PI * 8.3 * t, 0.70, size * self.sz, bank)


class Swarm:
    """Birds close by, with feathers. set(P, vel, t, size)."""

    def __init__(self, m, n=700, name="mu_swarm", pale=False):
        k = [m["mu_pale"]] * 3 + [m["mu_leg"]] if pale else [m["mu_feather"], m["mu_beak"], m["mu_wing"], m["mu_leg"]]
        if pale:
            k[1] = m["mu_beak"]
        self.b = Birds(name, n, k, tpl_near(), not pale)
        self.b.me.polygons.foreach_set("use_smooth", np.ones(len(self.b.me.polygons), bool))
        r = np.random.default_rng(5)
        self.n, self.ph, self.r = n, r.uniform(0, 2 * PI, n), r
        self.o = self.b.o

    def set(self, P=None, vel=None, t=0.0, size=1.0, amp=0.85, bank=0.0, beat=7.3, up=(0.011, 0.017, 1.0)):
        if P is None:
            return self.b.set()
        self.b.set(P, vel, self.ph + 2 * PI * beat * t, amp, size, bank, up)


class Perched:
    """Starlings that sit: on the roof, on the wall, on the grass, and all of them look the same way. set(spots (x, y, z), target)."""

    def __init__(self, m, spots, at, seed=2, k=1.0):
        P = np.array(spots, float)
        r = np.random.default_rng(seed)
        n = len(P)
        self.b = Birds("mu_perch", n, [m["mu_feather"], m["mu_beak"], m["mu_wing"], m["mu_leg"]], tpl_near(True), True)
        self.b.me.polygons.foreach_set("use_smooth", np.ones(len(self.b.me.polygons), bool))
        self.P, self.n, self.at, self.r, self.k = P, n, np.array(at, float), r, k * r.uniform(0.92, 1.12, n)
        self.jit, self.late = r.normal(0, 0.16, (n, 2)), r.uniform(0, 1, n)
        self.o = self.b.o

    def set(self, on=True, t=0.0, k=1.0, stir=0.0):
        """k: how many of them have already landed and folded their wings (0..1). stir: how restless they are."""
        if not on:
            return self.b.set()
        d = self.at[None] - self.P
        d[:, 2] = 0.30 * np.linalg.norm(d[:, :2], axis=1) + 0.25 * d[:, 2]
        d = d / np.linalg.norm(d, axis=1, keepdims=True)
        j = t * 1.7 + self.late * 7.0                           # now and then each one turns a little, quickly
        a, b = np.floor(j), _sm((j - np.floor(j)) / 0.13)
        ha = lambda q: (np.sin(q * 12.9898 + self.late * 78.233) * 43758.5453) % 1.0 - 0.5    # noqa: E731
        w = self.jit[:, 0] + stir * 1.5 * (ha(a - 1) * (1 - b) + ha(a) * b)
        c, s = np.cos(w), np.sin(w)
        d = np.stack([d[:, 0] * c - d[:, 1] * s, d[:, 0] * s + d[:, 1] * c, d[:, 2]], 1)
        z = np.where(self.late < k, 0.0, -400.0)
        self.b.set(self.P + np.stack([0 * z, 0 * z, z + 0.050 * self.k + stir * 0.012 * np.sin(PI * b) * (np.abs(ha(a) * 2) > 0.5)], 1), d, 0.0, 0.0, self.k)


# ---------------------------------------------------------------- sky, sea, land
class Sky:
    """set(k, lo, hi, cloud, ck, gold, gk, sun direction, cam, disc radius): the painted ball, and the sun itself."""

    def __init__(self, m):
        self.m = m
        vs, fs = [], []
        n, k = 64, 26
        for j in range(k + 1):
            e = -0.10 + (PI / 2 + 0.10) * j / k
            vs += [(1900 * C(e) * C(2 * PI * i / n), 1900 * C(e) * S(2 * PI * i / n), 1900 * S(e)) for i in range(n)]
        for j in range(k):
            fs += [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for i in range(n)]
        self.o = E.solid("mu_dome", vs, fs, m["mu_him"], None, True)
        n = 60
        self.d = E.solid("mu_sun", [(0, 0, 0)] + [(C(2 * PI * i / n), S(2 * PI * i / n), 0) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], m["mu_disc"], None, False)
        for o in (self.o, self.d):
            o.visible_shadow = o.visible_diffuse = False
        self.halo = HU.halo("mu_sunh", (1.0, 0.60, 0.24))

    def set(self, k=None, lo=(0.42, 0.44, 0.46), hi=(0.15, 0.18, 0.22), cloud=(0.30, 0.31, 0.34), ck=0.6, gold=(1.0, 0.52, 0.18), gk=0.0, sun=(1.0, 0.0, 0.0), cam=(0, 0, 0), r=None, disc=1.6, glow=0.35, drift=0.0):
        self.o.hide_render = self.o.hide_viewport = k is None
        on = k is not None and r is not None
        self.d.hide_render = self.d.hide_viewport = not on
        if not on:
            self.halo((0, 0, -300), (0, 0, 0), 1.0, 0.0)
        if k is None:
            return
        h = self.m["mu_hk"]
        h["lo"].default_value, h["hi"].default_value, h["cloud"].default_value, h["gold"].default_value = (*lo, 1), (*hi, 1), (*cloud, 1), (*gold, 1)
        h["ck"].default_value, h["gk"].default_value, h["k"].default_value, h["w"].default_value = ck, gk, k, drift
        s = V3(sun).normalized()
        h["sx"].default_value, h["sy"].default_value, h["sz"].default_value = s
        if on:
            c = V3(cam) + s * 1500
            self.d.matrix_world = tr(c) @ (-s).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((r, r, 1, 1))
            self.m["mu_disck"].inputs["Emission Strength"].default_value = disc
            self.halo(c * 0.98 + V3(cam) * 0.02, cam, r * 5.0, glow)


def tree(m, at, lean=-1.0, h=2.6, seed=3):
    """A hawthorn that has had the wind from one side all its life: the whole crown has blown over to the other side."""
    r, root = random.Random(seed), H.empty("mu_tree", None, at)
    q = lambda u: V3((lean * (0.15 * u + 0.95 * u ** 2.2), 0.06 * S(5 * u), h * 0.72 * u ** 0.80))    # noqa: E731
    P = [q(i / 12) for i in range(13)]
    rows = []
    for i, p in enumerate(P):
        w = 0.105 * (1 - 0.72 * i / 12) * (1.5 if i == 0 else 1)
        rows.append([tuple(p + V3((C(a) * w * (1 + 0.22 * S(3 * a + i)), S(a) * w, 0))) for a in [2 * PI * j / 14 for j in range(14)]])
    D.loft("mu_trunk", rows, m["mu_trunk"], root)
    tips = []
    for k in range(34):
        u = r.uniform(0.42, 1.0)
        a = q(u)
        L = r.uniform(0.45, 1.25) * (0.6 + 0.6 * u)
        b = a + V3((lean * L, r.uniform(-0.55, 0.55) * L, r.uniform(0.02, 0.55) * L))
        c = a.lerp(b, 0.5) + V3((0, r.uniform(-0.08, 0.08), 0.10 * L))
        D.tube("mu_twig", [a, c, b], 0.013 * (1.3 - u * 0.5), m["mu_trunk"], root)
        tips += [(a.lerp(b, v), L) for v in (0.45, 0.65, 0.85, 1.0)]
    vs, fs = [], []
    for p, L in tips:
        for _ in range(34):
            c = p + V3((r.gauss(0, 0.13) + lean * 0.05, r.gauss(0, 0.13), r.gauss(0.02, 0.075)))
            d = V3((lean, r.gauss(0, 0.6), r.gauss(0, 0.5))).normalized() * r.uniform(0.025, 0.055)
            s = d.cross(V3((r.gauss(0, 1), r.gauss(0, 1), 1))).normalized() * r.uniform(0.010, 0.018)
            b = len(vs)
            vs += [tuple(c - d), tuple(c + s), tuple(c + d), tuple(c - s)]
            fs.append((b, b + 1, b + 2, b + 3))
    E.solid("mu_leaves", vs, fs, m["mu_hedge"], root, False)
    return root


class Isle:
    """Land, sea, grass, the wall round the croft, the tree. set(on, t)."""

    def __init__(self, m, rng):
        self.m = m
        n = 330
        s = lambda u: 78 * np.sign(2 * u - 1) * np.abs(2 * u - 1) ** 1.55    # noqa: E731
        self.land = V.grid("mu_land", n, n, lambda u, v: (s(u), s(v), gz(s(u), s(v))), m["mu_turf"])
        me = self.land.data
        co = np.empty(len(me.vertices) * 3, np.float32)
        no = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co), me.vertex_normals.foreach_get("vector", no)
        z, up = co.reshape(-1, 3)[:, 2], no.reshape(-1, 3)[:, 2]
        k = np.maximum(_sm((0.86 - up) / 0.16), _sm((SEA + 1.5 - z) / 0.9))
        me.attributes.new("rock", "FLOAT", "POINT").data.foreach_set("value", k.astype(np.float32))
        q = 2600
        self.sea = E.solid("mu_water", [(-q, -q, SEA), (q, -q, SEA), (q, q, SEA), (-q, q, SEA)], [(0, 1, 2, 3)], m["mu_sea"], None, False)
        rr, sp = random.Random(5), []
        for _ in range(15000):                                  # tufts: thick near the two houses, thin elsewhere
            cx, cy, w = rr.choice(((0, 0, 9), (0, 0, 9), (0, 0, 16), (MX, MY, 13), (0, 0, 34)))
            x, y = cx + rr.gauss(0, w), cy + rr.gauss(0, w)
            if (abs(x) < 3.0 and abs(y) < 3.2) or (abs(x - MX) < 4.8 and abs(y - MY) < 3.8) or math.hypot(x, y) > 56:
                continue
            sp.append((x, y, rr.uniform(0.6, 1.35), rr.uniform(0, 6.28)))
        zz = gz([p[0] for p in sp], [p[1] for p in sp])
        sp = [(x, y, float(h) - 0.02, k_, a) for (x, y, k_, a), h in zip(sp, zz) if h > SEA + 1.6]
        self.gr = []
        for j in range(3):
            o = W.scatter(f"mu_gr{j}", D.tuft(random.Random(20 + j), m["mu_heath"], 26, 0.20 + 0.05 * j, 0.5), sp[j::3])
            self.gr.append(o)
        st = []
        for k_ in range(4):                                     # a low wall of field stones, open towards the sea
            pass
        rocks = [D.rock_mesh(random.Random(70 + k_), m["mu_stone" if k_ % 2 else "mu_stone2"], 0.8) for k_ in range(6)]
        P = [(-7.6, -5.6), (-7.9, 5.8), (-2.0, 7.4), (4.6, 6.9), (7.2, 4.6)]
        sp = [[] for _ in rocks]
        for a, b in zip(P, P[1:]):
            L = math.dist(a, b)
            for lay, zc in ((0, 0.10), (1, 0.29), (2, 0.47), (3, 0.62)):
                x = rr.uniform(0, 0.2)
                while x < L:
                    w = rr.uniform(0.26, 0.44) * (1 - 0.10 * lay)
                    px, py = a[0] + (b[0] - a[0]) * x / L + rr.gauss(0, 0.03), a[1] + (b[1] - a[1]) * x / L + rr.gauss(0, 0.03)
                    if not (lay == 3 and rr.random() < 0.35):
                        st.append((px, py, gz1(px, py) + zc))
                        sp[rr.randrange(6)].append((px, py, gz1(px, py) + zc, w * 0.62, rr.uniform(0, 6.28)))
                    x += w * 0.95
        for _ in range(260):                                    # and loose stones along the shore
            a, d = rr.uniform(0, 6.28), rr.uniform(44, 66)
            x, y = d * C(a), d * S(a)
            z = gz1(x, y)
            if SEA - 0.5 < z < SEA + 2.4:
                sp[rr.randrange(6)].append((x, y, z + 0.1, rr.uniform(0.4, 1.9), rr.uniform(0, 6.28)))
        self.stones = st
        self.wall = [W.scatter(f"mu_st{k_}", q_, sp[k_]) for k_, q_ in enumerate(rocks)]
        self.tree = tree(m, (1.9, 4.5, gz1(1.9, 4.5) - 0.05), -1.0, 2.7)
        self.all = [self.land, self.sea] + self.gr + [c for g_ in self.gr + self.wall for c in g_.children] + self.wall + fam(self.tree)
        self.one = [c for g_ in self.gr for c in g_.children]

    def set(self, on=True, t=0.0, wind=0.10):
        show([o for o in self.all if o.type != "EMPTY"], on)
        self.m["mu_seaw"].default_value = 0.35 * t
        for k, o in enumerate(self.one):
            o.rotation_euler = (0.03 * S(2.1 * t + k), -wind - 0.05 * S(2.7 * t + 2 * k), 0)


# ---------------------------------------------------------------- the croft
def roofline(x):
    """Height of the thatch over x (its under side)."""
    return HH + 0.02 + 1.62 * (1 - min(1.0, abs(x) / (LX + TH + 0.20)) ** 1.18)


class Curtains:
    """Two short drapes on a rod in front of one window. side: +1 west, -1 east. set(t, wind 0..1, gather)."""
    N, K = 44, 26

    def __init__(self, m, par, side, key):
        self.s, self.o = side, []
        x = side * (LX - 0.085)
        D.tube("mu_rod", [V3((x, WY - 0.86, 1.915)), V3((x, WY + 0.86, 1.915))], 0.0085, m["mu_iron"], par)
        for e in (-1, 1):
            bx("mu_rodk", (side * (LX - 0.045), WY + e * 0.84, 1.915), (0.09, 0.018, 0.030), m["mu_iron"], par, 0.003)
            n, k = self.N, self.K
            o = E.solid(f"mu_cu{side}{e}", np.zeros((n * k, 3)), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)], m[key], par)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
            self.o.append((e, o))
        self.set()

    def set(self, t=0.0, wind=0.15, part=1.0):
        """part: 1 pulled back beside the window, 0 half across it. The hem lifts into the room when the wind comes in."""
        n, k = self.N, self.K
        for e, o in self.o:
            u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k))
            w = 0.26 + 0.22 * (1 - part)                        # how wide it hangs
            y0 = 0.80
            y = WY + e * (y0 - w * u * (1 - 0.10 * v))
            f = 0.021 * np.sin(2 * PI * 5.0 * u + 0.7 * np.sin(3 * v + e)) * (0.65 + 0.5 * v) + 0.010 * np.sin(2 * PI * 2.0 * u + 1.3 + e)
            blow = wind * v ** 1.6 * (0.20 + 0.10 * np.sin(2.3 * t + 3.0 * u + e) + 0.06 * np.sin(5.1 * t + 7 * u - 2 * v)) * (0.35 + 0.65 * u)
            y = y - e * 0.30 * blow * u + 0.02 * wind * np.sin(3.1 * t + 5 * v)
            x = self.s * (LX - 0.085 - f - blow)
            z = 1.905 - 1.245 * v * (1 - 0.35 * blow ** 2) + 0.32 * blow * v
            o.data.vertices.foreach_set("co", np.stack([x, y, z], 2).astype(np.float32).ravel())
            o.data.update()


class Shutters:
    """Two boards that live in the depth of the window. shut 0 open .. 1 closed; bar 0 leaning beside it .. 1 across. shake: how hard something hits them."""

    def __init__(self, m, par, side):
        self.s, self.leaf = side, []
        w, h = WW - 0.004, WZ1 - WZ0 - 0.030
        for e in (-1, 1):
            g = H.empty(f"mu_lf{side}{e}", par)
            for k in range(3):
                a = -w / 2 + w * (k + 0.5) / 3
                bx("mu_lfb", (a - e * 0 + 0, 0, 0), (w / 3 - 0.004, 0.022, h), m["mu_shut"], g, 0.003)
            for z in (-0.30, 0.30):
                bx("mu_lfk", (0, -0.020, z), (w - 0.05, 0.020, 0.062), m["mu_shut"], g, 0.004)
                bx("mu_hing", (-w / 2 + 0.075, -0.032, z), (0.13, 0.005, 0.022), m["mu_iron"], g, 0.002)
            lathe("mu_knob", [(0.0, 0.034), (0.010, 0.033), (0.015, 0.026), (0.013, 0.018), (0.006, 0.012), (0.006, 0.0)], m["mu_iron"], g, (0, 0, 0), 20, False).matrix_local = tr((w / 2 - 0.045, -0.010, 0.02)) @ rot(PI / 2, 4, "X")
            self.leaf.append((e, g))
        self.w = w
        self.bar = H.empty(f"mu_br{side}", par)
        bx("mu_bar", (0, 0, 0), (2 * WW + 0.20, 0.034, 0.070), m["mu_bar"], self.bar, 0.006)
        for e in (-1, 1):
            q = H.empty("mu_hk", par)
            q.matrix_local = self.face(0, 0) @ tr((e * (WW + 0.060), 0, 1.27))
            bx("mu_hk1", (0, -0.034, -0.046), (0.030, 0.070, 0.012), m["mu_iron"], q, 0.002)
            bx("mu_hk2", (0, -0.066, -0.020), (0.030, 0.008, 0.060), m["mu_iron"], q, 0.002)
        self.set()

    def face(self, along, z):
        """A matrix in the plane of the inner wall: x along the wall (to the right for whoever looks at the window), -y into the room."""
        return tr((self.s * LX, WY - self.s * along, z)) @ rot(-self.s * PI / 2, 4, "Z")

    def set(self, shut=0.0, bar=0.0, shake=0.0, t=0.0, gap=0.0):
        """gap: the two leaves stand a little apart (metres)."""
        shut = shut if isinstance(shut, tuple) else (shut, shut)
        for (e, g), k in zip(self.leaf, shut):
            j = shake * (0.5 + 0.5 * S(37 * t + e)) * 0.030
            a = (1 - k) * 1.50 + j
            M = self.face(e * (WW + 0.0), (WZ0 + WZ1) / 2) @ tr((0, 0.012, 0))
            g.matrix_local = M @ rot(0 if e < 0 else PI, 4, "Z") @ Matrix.Diagonal((1, e * -1.0, 1, 1)) @ rot(a, 4, "Z") @ tr((self.w / 2 - gap / 2, 0, 0))
        zb = 1.27 + 0.004 * shake * S(41 * t)
        A_, B_ = self.face(0, zb) @ tr((0, -0.044, 0)), self.face(WW + 0.30, 0.52) @ tr((0, -0.060, 0)) @ rot(PI / 2 - 0.10, 4, "Y")
        self.bar.matrix_local = B_.lerp(A_, bar) if isinstance(bar, (int, float)) else bar

    def crack(self, z):
        return self.face(0, z).translation


class Croft:
    """Outside walls, thatch, chimney; inside the room. set(roof=bool): without it we look down into it like into a doll's house."""

    def __init__(self, m, sc):
        r = self.root = H.empty("mu_croft")
        self.m = m
        ox, oy = LX + TH, LY + TH
        hole = lambda c: (c - WW, c + WW, WZ0, WZ1)    # noqa: E731
        zr = lambda x: roofline(x) - 0.02    # noqa: E731
        o_ = []
        for nm, M, a, h, top, holes, rv, key in (
                ("mu_ow", tr((ox, 0, 0)) @ rot(PI / 2, 4, "Z"), oy, HH, None, [hole(WY)], 0, "mu_lime"), ("mu_oe", tr((-ox, 0, 0)) @ rot(-PI / 2, 4, "Z"), oy, HH, None, [hole(-WY)], 0, "mu_lime"),
                ("mu_on", tr((0, oy, 0)) @ rot(PI, 4, "Z"), ox, HH, None, [], 0, "mu_lime"), ("mu_os", tr((0, -oy, 0)), ox, HH, None, [(1.02, 1.86, 0.0, 1.86)], 0, "mu_lime"),
                ("mu_iw", tr((LX, 0, 0)) @ rot(-PI / 2, 4, "Z"), LY, HH, None, [hole(-WY)], TH, "mu_in"), ("mu_ie", tr((-LX, 0, 0)) @ rot(PI / 2, 4, "Z"), LY, HH, None, [hole(WY)], TH, "mu_in"),
                ("mu_in", tr((0, LY, 0)), LX, HH, None, [], 0, "mu_in"), ("mu_is", tr((0, -LY, 0)) @ rot(PI, 4, "Z"), LX, HH, None, [(-0.46, 0.46, 0.0, 0.94), (-1.86, -1.02, 0.0, 1.86)], TH - 0.12, "mu_in")):
            o = E.wall(nm, -a, a, h, holes, m[key], r, 0.012 if key == "mu_in" else 0.022, 1.0 + len(o_), 0.075, rv, top)
            o.matrix_local = M
            o_.append(o)
        self.gab = []                                           # the triangles over the two short walls
        for s in (-1, 1):
            xs = np.linspace(-ox, ox, 41)
            vs = [(float(x), s * oy, HH - 0.02) for x in xs] + [(float(x), s * (oy - 0.01), max(HH - 0.02, zr(float(x)))) for x in xs]
            self.gab.append(E.solid("mu_gab", vs, [(i, i + 1, 42 + i, 41 + i) for i in range(40)], m["mu_lime"], r, False))
        cut = [(-ox + 0.005, ox - 0.005, LY, oy - 0.005), (-ox + 0.005, ox - 0.005, -oy + 0.005, -LY), (-ox + 0.005, -LX, -LY, LY), (LX, ox - 0.005, -LY, LY)]
        self.cut = [bx("mu_cutw", ((a + b) / 2, (c + d) / 2, HH - 0.012), (b - a, d - c, 0.03), m["mu_cut"], r, 0.0) for a, b, c, d in cut]
        ends = [bx("mu_core", (0, s * (LY + TH / 2), HH / 2 - 0.03), (2 * LX, TH - 0.16, HH - 0.08), m["mu_soot"], r, 0.0) for s in (1,)]
        self.floor = Q.plane("mu_floor", -LX - 0.05, LX + 0.05, -LY - 0.45, LY + 0.05, 0.0, BZ.blocks("mu_flags", (0.215, 0.208, 0.198), (0.150, 0.146, 0.140), (0.075, 0.072, 0.068), 0.62, 0.46, 0.5, True, 0.014, 0.7), 2, 2, r)
        self.ceil = Q.plane("mu_ceil", -LX - 0.02, LX + 0.02, -LY - 0.02, LY + 0.02, HH - 0.02, m["mu_ceil"], 2, 2, r, -1)
        self.beams = [bx("mu_beam", (0, y, HH - 0.085), (2 * LX + 0.1, 0.13, 0.13), m["mu_beam"], r, 0.012) for y in (-1.45, -0.10, 1.25)]
        # the thatch: one thick rounded coat, ropes over it, a stone on the end of every rope
        lx, ly = ox + 0.20, oy + 0.16

        def f(u, v):
            q = 2 * v - 1
            x = lx * np.sign(q) * np.abs(q) ** 0.94
            y = -ly + 2 * ly * u
            z = np.array([roofline(float(a)) for a in x]) + 0.24
            e = np.clip((np.abs(q) - 0.93) / 0.07, 0, 1)
            ey = np.clip((np.abs(2 * u - 1) - 0.965) / 0.035, 0, 1)
            z = z - 0.16 * e ** 2 - 0.10 * ey ** 2 + 0.020 * V.nz(x * 3, y * 3, 1.0, 2) + 0.012 * V.nz(x * 9, y * 9, 1.0, 5) - 0.022 * np.exp(-((((y + ly) % 0.62) - 0.31) / 0.030) ** 2)
            return x, y, z
        self.roof = [V.grid("mu_thatch", 150, 130, f, m["mu_thatch"])]
        rim = []
        for s in (-1, 1):
            rim.append(E.solid("mu_eave", [p for y in np.linspace(-ly, ly, 60) for p in ((s * lx, y, roofline(lx) + 0.085), (s * (lx - 0.10), y, roofline(lx) - 0.03), (s * (ox - 0.10), y, HH + 0.03))],
                               [q_ for j in range(59) for q_ in ((3 * j, 3 * j + 1, 3 * j + 4, 3 * j + 3), (3 * j + 1, 3 * j + 2, 3 * j + 5, 3 * j + 4))], m["mu_thatch"], r))
            xs = np.linspace(-lx, lx, 60)
            rim.append(E.solid("mu_verge", [p for x in xs for p in ((float(x), s * ly, roofline(float(x)) + 0.15), (float(x), s * (oy - 0.02), roofline(float(x)) - 0.03))], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(59)], m["mu_thatch"], r))
        self.roof += rim
        rock = D.rock_mesh(random.Random(9), m["mu_stone"], 0.8)
        hang = []
        for k in range(9):
            y = -ly + 0.31 + 0.62 * k
            if y > ly:
                break
            P = [V3((x, y, roofline(x) + 0.243)) for x in np.linspace(-lx * 0.985, lx * 0.985, 40)]
            low = HH - (0.02 if abs(y - WY) < 0.62 else 0.36)    # over the windows the stones hang short
            P = [V3((-lx - 0.02, y, low))] + P + [V3((lx + 0.02, y, low))]
            self.roof.append(D.tube("mu_rope", P, 0.012, m["mu_rope"], r))
            hang += [(s * (lx + 0.02), y, low - 0.05, 0.13, 1.7 * k + s) for s in (-1, 1)]
        q = W.scatter("mu_hang", rock, hang)
        self.roof += [q] + list(q.children)
        for o in self.roof:
            o.parent = r if o.parent is None else o.parent
        self.stack = [bx("mu_stack", (0, -oy + 0.30, 3.45), (0.72, 0.52, 1.70), m["mu_lime"], r, 0.03), bx("mu_cap", (0, -oy + 0.30, 4.31), (0.84, 0.64, 0.08), m["mu_stone"], r, 0.015),
                      lathe("mu_pot", [(0.115, 0.0), (0.105, 0.05), (0.095, 0.22), (0.112, 0.25), (0.112, 0.27), (0.090, 0.27), (0.085, 0.05)], m["mu_red"], r, (0, -oy + 0.30, 4.34), 28, False)]
        self._door(m, r, ox, oy), self._hearth(m, r)
        for s in (-1, 1):
            self._sash(m, r, s)
        self.blue, self.red = Curtains(m, r, 1, "mu_blue"), Curtains(m, r, -1, "mu_red")
        self.west, self.east = Shutters(m, r, 1), Shutters(m, r, -1)
        self.seen = [o for o in fam(r) if o.type in ("MESH", "CURVE")]
        self.up = [o for q in (self.roof, self.gab, self.stack, self.beams, [self.ceil]) for o in q]

    def _door(self, m, r, ox, oy):
        g = self.door = H.empty("mu_door", r, (1.44, -LY - 0.20, 0))
        for k in range(5):
            bx("mu_dr", (-0.336 + 0.168 * k, 0, 0.93), (0.164, 0.045, 1.85), m["mu_shut"], g, 0.005)
        for z in (0.35, 1.45):
            bx("mu_drk", (0, 0.034, z), (0.80, 0.026, 0.11), m["mu_shut"], g, 0.005)
        bx("mu_drl", (0.30, 0.045, 0.98), (0.12, 0.030, 0.045), m["mu_iron"], g, 0.004)
        bx("mu_step", (1.44, -oy - 0.22, -0.05), (1.10, 0.46, 0.10), m["mu_stone"], r, 0.02)

    def _hearth(self, m, r):
        y = -LY
        bx("mu_hback", (0, y - TH + 0.10, 0.70), (1.3, 0.05, 1.7), m["mu_soot"], r, 0.0)
        for s in (-1, 1):
            bx("mu_hside", (s * 0.475, y - 0.20, 0.47), (0.030, 0.44, 0.95), m["mu_soot"], r, 0.0)
            bx("mu_hpost", (s * 0.560, y + 0.035, 0.47), (0.20, 0.11, 0.94), m["mu_stone2"], r, 0.02)
        bx("mu_hlin", (0, y + 0.045, 1.030), (1.42, 0.13, 0.19), m["mu_stone2"], r, 0.025)
        bx("mu_mant", (0, y + 0.085, 1.150), (1.56, 0.23, 0.045), m["mu_beam"], r, 0.008)
        bx("mu_hslab", (0, y + 0.22, 0.012), (1.35, 0.52, 0.036), m["mu_stone"], r, 0.012)
        rr = random.Random(3)
        me = D.rock_mesh(rr, m["mu_peat"], 0.7)
        W.scatter("mu_peats", me, [(rr.gauss(0, 0.12), y - 0.20 + rr.gauss(0, 0.05), 0.07 + 0.045 * (k // 6), rr.uniform(0.10, 0.16), rr.uniform(0, 6)) for k in range(16)]).parent = r
        me = D.rock_mesh(rr, m["mu_ember"], 0.7)
        W.scatter("mu_embers", me, [(rr.gauss(0, 0.11), y - 0.19 + rr.gauss(0, 0.05), 0.08 + 0.03 * (k // 7), rr.uniform(0.05, 0.09), rr.uniform(0, 6)) for k in range(18)]).parent = r
        self.fire = V3((0, y - 0.20, 0.17))

    def _sash(self, m, r, s):
        """A sash window in the outer half of the wall; its lower half stands open."""
        x = s * (LX + 0.40)
        P, w, t = m["mu_sash"], WW, 0.036
        zm = (WZ0 + WZ1) / 2 + 0.02
        for a, b, c, d, dx in ((-w, w, WZ1 - t, WZ1, 0), (-w, w, WZ0, WZ0 + t, 0), (-w, -w + t, WZ0, WZ1, 0.002), (w - t, w, WZ0, WZ1, 0.002), (-w, w, zm - 0.022, zm + 0.022, 0.006), (-0.011, 0.011, zm, WZ1, 0.004)):
            bx("mu_sash", (x + s * dx, WY + (a + b) / 2, (c + d) / 2), (0.040, b - a, d - c), P, r, 0.003)
        for o in (E.solid("mu_glass", [(x, WY - w, zm), (x, WY + w, zm), (x, WY + w, WZ1), (x, WY - w, WZ1)], [(0, 1, 2, 3)], m["pane6"] if "pane6" in m else Q.pane("mu_pane", 0.08)[0], r, False),):
            o.visible_shadow = False
        bx("mu_sill", (s * (LX + TH + 0.03), WY, WZ0 - 0.03), (0.16, 2 * w + 0.20, 0.06), m["mu_stone2"], r, 0.01)

    def set(self, on=True, roof=True, t=0.0, wind=(0.15, 0.15), ember=0.5):
        """wind: (west, east) how far the curtains blow in."""
        show(self.seen, on)
        if not on:
            return
        show(self.up, roof), show(self.cut, not roof)
        self.blue.set(t, wind[0]), self.red.set(t + 5, wind[1])
        self.m["mu_emberk"].inputs["Emission Strength"].default_value = ember * (1 + 0.25 * S(3.1 * t) * S(1.7 * t))


class Mine:
    """My own house: white, a slate roof, a yellow window, a lamp by the door. It stands at (MX, MY). set(on, light)."""

    def __init__(self, m):
        r = self.root = H.empty("mu_mine", None, (MX, MY, MZ))
        self.m = m
        a, b, h = 3.9, 2.7, 2.7
        wins = [(-2.6, -1.5, 0.95, 2.05), (1.5, 2.6, 0.95, 2.05)]
        o = E.wall("mm_f", -a, a, h, wins + [(-0.45, 0.45, 0.0, 2.05)], m["mu_lime"], r, 0.01, 3.0, 0.2, 0.18)
        o.matrix_local = tr((0, -b, 0))
        bx("mm_b", (0, 0.10, h / 2), (2 * a - 0.02, 2 * b - 0.42, h - 0.01), m["mu_lime"], r, 0.0)
        for s in (-1, 1):
            E.solid("mm_g", [(s * a, -b, 0), (s * a, b, 0), (s * a, b, h), (s * a, 0, h + 2.1), (s * a, -b, h)], [(0, 1, 2, 3, 4)], m["mu_lime"], r, False)
            bx("mm_ch", (s * (a - 0.35), 0, h + 2.35), (0.55, 0.75, 1.3), m["mu_lime"], r, 0.02), lathe("mm_pt", [(0.11, 0), (0.10, 0.3), (0.0, 0.3)], m["mu_red"], r, (s * (a - 0.35), 0, h + 3.0), 20, False)
            E.solid("mm_r", [(-a - 0.15, s * (b + 0.30), h - 0.22), (a + 0.15, s * (b + 0.30), h - 0.22), (a + 0.15, 0, h + 2.16), (-a - 0.15, 0, h + 2.16)], [(0, 1, 2, 3)], m["mu_slate"], r, False)
        for x0, x1, z0, z1 in wins:
            w = E.solid("mm_w", [(x0, -b + 0.10, z0), (x1, -b + 0.10, z0), (x1, -b + 0.10, z1), (x0, -b + 0.10, z1)], [(0, 1, 2, 3)], m["mu_win"], r, False)
            w.visible_diffuse = False
            for p in ((x0 + x1) / 2,):
                bx("mm_wb", (p, -b + 0.08, (z0 + z1) / 2), (0.05, 0.03, z1 - z0), m["mu_sash"], r, 0.0), bx("mm_wb", (p, -b + 0.075, (z0 + z1) / 2), (x1 - x0, 0.03, 0.05), m["mu_sash"], r, 0.0)
        bx("mm_d", (0, -b + 0.12, 1.02), (0.9, 0.06, 2.04), m["mu_red"], r, 0.0)
        bx("mm_s", (0, -b - 0.35, -0.03), (1.4, 0.7, 0.14), m["mu_stone"], r, 0.02)
        self.halo = HU.halo("mm_h", (1.0, 0.62, 0.26))
        self.li = BZ.lamp("mm_l", "AREA", (1.0, 0.66, 0.30), 0.0, 1.0)
        self.li.matrix_world = tr((MX + 0.4, MY - b - 0.1, MZ + 1.6)) @ rot(PI / 2 + 0.5, 4, "X")
        self.all = [o for o in fam(r) if o.type in ("MESH", "CURVE")]

    def set(self, on=True, light=1.0, cam=(0, 0, 0), glow=0.5):
        show(self.all, on)
        self.m["mu_wink"].inputs["Emission Strength"].default_value = 1.25 * light
        self.li.data.energy = 24 * light * on
        self.halo((MX + 2.05, MY - 2.95, MZ + 1.5) if on else (0, 0, -300), cam, 3.0, 0.7 * glow * light * on)


# ---------------------------------------------------------------- in the room
def bedcloth(x, y, full=1.0):
    """Height of the quilt over the mattress. x across (0 the middle), y world; full 0: nobody in it."""
    prof = np.interp(y, (0.18, 0.24, 0.32, 0.48, 0.76, 1.04, 1.18, 1.29, 1.38, 1.54), (0.590, 0.700, 0.715, 0.655, 0.676, 0.690, 0.745, 0.828, 0.902, 0.965))
    legs = 0.018 * np.cos(np.clip(x, -0.24, 0.24) / 0.24 * 2 * PI) * _sm((1.10 - y) / 0.3)
    w = np.interp(y, (0.2, 0.5, 1.1, 1.40), (0.17, 0.20, 0.235, 0.255))
    side = _sm(1.35 - (np.abs(x) - w * 0.55) / 0.16)
    flat = 0.575 + 0.006 * np.sin(9 * x + 4 * y)
    return flat + full * np.maximum(0.0, (prof - 0.575 - legs)) * side


class Bed:
    """An iron bed with its head at the back wall, a patchwork quilt, two pillows. set(on, full)."""
    N, K = 96, 84

    def __init__(self, m):
        r = self.root = H.empty("mu_bed")
        for y, h in ((2.225, 1.18), (0.150, 0.86)):
            P = [V3((-0.50, y, 0.0)), V3((-0.50, y, h * 0.86)), V3((-0.44, y, h * 0.965)), V3((-0.30, y, h)), V3((0.30, y, h)), V3((0.44, y, h * 0.965)), V3((0.50, y, h * 0.86)), V3((0.50, y, 0.0))]
            D.tube("mu_iron", P, 0.015, m["mu_iron"], r)
            for k in range(7):
                x = -0.36 + 0.12 * k
                D.tube("mu_iron", [V3((x, y, 0.40)), V3((x, y, h * (0.985 if abs(x) < 0.30 else 0.975)))], 0.0065, m["mu_iron"], r)
            D.tube("mu_iron", [V3((-0.50, y, 0.40)), V3((0.50, y, 0.40))], 0.010, m["mu_iron"], r)
            for s in (-1, 1):
                lathe("mu_bknob", [(0.0, 0.030), (0.016, 0.026), (0.022, 0.012), (0.018, 0.0), (0.0, -0.004)], m["mu_brass"], r, (s * 0.50, y, h * 0.86 + 0.02), 24)
        for s in (-1, 1):
            bx("mu_brail", (s * 0.49, 1.19, 0.38), (0.022, 2.05, 0.045), m["mu_iron"], r, 0.003)
        bx("mu_matt", (0, 1.19, 0.475), (0.96, 2.02, 0.17), m["mu_sheet"], r, 0.05)
        self.pil = []
        for k, (y, z, a, w) in enumerate(((2.035, 0.86, -1.12, 0.37), (1.905, 0.93, -1.02, 0.34))):
            o = E.solid(f"mu_pil{k}", *self._pillow(k), m["mu_sheet"], r)
            o.matrix_local = tr((0.01 * k, y, z)) @ rot(-a, 4, "X") @ Matrix.Diagonal((w, 0.25, 0.085, 1))
            self.pil.append(o)
        n, k = self.N, self.K
        F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]
        self.q = E.solid("mu_quilt", np.zeros((n * k, 3)), F, BZ.quilt(), r)
        self.q.modifiers.new("t", "SOLIDIFY").thickness = 0.012
        u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, k))
        self.u, self.v = u, v
        self.q.data.attributes.new("sq", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.stack([u * 6.2 + 0.5, v * 8.0 + 0.5, 0 * u], 2).astype(np.float32).ravel())
        F2 = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(11) for i in range(n - 1)]
        self.f = E.solid("mu_fold", np.zeros((n * 12, 3)), F2, m["mu_sheet"], r)         # the sheet turned down over it
        self.f.modifiers.new("t", "SOLIDIFY").thickness = 0.006
        self.all = [o for o in fam(r) if o.type in ("MESH", "CURVE")]
        self.set()

    def _pillow(self, s):
        n, vs, fs = 34, [], []
        for z in (1, -1):
            for j in range(n):
                for i in range(n):
                    x, y = -1 + 2 * i / (n - 1), -1 + 2 * j / (n - 1)
                    h = (max(0, 1 - x ** 4) * max(0, 1 - y ** 4)) ** 0.42
                    k = 1 - 0.10 * (1 - abs(y) ** 3) * abs(x) ** 6
                    vs.append((x * k, y * (1 - 0.08 * (1 - abs(x) ** 3) * abs(y) ** 6), z * h * (1 + 0.10 * S(5 * x + s) * S(4 * y + 2 * s)) - 0.30 * z * math.exp(-(x * x + y * y) * 3) * (z > 0)))
        for q in (0, 1):
            b = q * n * n
            for j in range(n - 1):
                for i in range(n - 1):
                    a = (b + j * n + i, b + j * n + i + 1, b + (j + 1) * n + i + 1, b + (j + 1) * n + i)
                    fs.append(a if q == 0 else a[::-1])
        return vs, fs

    def set(self, on=True, full=1.0, top=1.36, breath=0.0):
        """top: how far up it is pulled (y)."""
        show(self.all, on)
        if not on:
            return
        s, y = self.u * 0.78, 0.17 + (top - 0.17) * self.v

        def surf(s, y, up):
            x = np.where(np.abs(s) < 0.49, s, np.sign(s) * (0.49 + 0.045 * np.sin(np.clip((np.abs(s) - 0.49) / 0.29, 0, 1) * PI / 2) + 0.012 * np.sin(11 * y + 3 * s)))
            z = bedcloth(np.clip(s, -0.49, 0.49), y, full) - np.maximum(0, np.abs(s) - 0.485) * 0.96
            z = z + 0.004 * V.nz((x * 6).ravel(), (y * 6).ravel(), 1.0, 3).reshape(x.shape) + up + breath * 0.008 * np.exp(-((y - 1.28) / 0.2) ** 2 - (x / 0.2) ** 2)
            return np.stack([x, y, z], 2)
        self.q.data.vertices.foreach_set("co", surf(s, y, 0.0).astype(np.float32).ravel()), self.q.data.update()
        u, v = np.meshgrid(np.linspace(-1, 1, self.N), np.linspace(0, 1, 12))
        yy = top + 0.012 - 0.15 * v
        P = surf(u * 0.775, yy, 0.017 * np.minimum(1, v * 8) + 0.004)
        self.f.data.vertices.foreach_set("co", P.astype(np.float32).ravel()), self.f.data.update()


def spectacles(m, par=None):
    e = H.empty("mu_spec", par)
    for s in (-1, 1):
        D.tube("mu_sp", [V3((s * 0.034 + C(a) * 0.022, 0, 0.019 + S(a) * 0.019)) for a in [2 * PI * i / 30 for i in range(31)]], 0.0013, m["mu_brass"], e)
        D.tube("mu_sp", [V3((s * 0.056, 0, 0.022)), V3((s * 0.058, 0.030, 0.020)), V3((s * 0.040, 0.075, 0.004)), V3((-s * 0.020, 0.085, 0.004))], 0.0011, m["mu_brass"], e)
    D.tube("mu_sp", [V3((-0.012, 0, 0.022)), V3((0, -0.002, 0.027)), V3((0.012, 0, 0.022))], 0.0012, m["mu_brass"], e)
    return e


class Things:
    """The small table with the lamp, the clock with its pendulum, the photograph, a rug, an oilskin on a hook, a chair."""
    TX, TY, TZ = -0.88, 1.92, 0.62

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("mu_things")
        x, y, z = self.TX, self.TY, self.TZ
        lathe("mu_table", [(0.0, z), (0.235, z), (0.243, z - 0.010), (0.235, z - 0.024), (0.05, z - 0.030), (0.028, z - 0.08), (0.040, z - 0.20), (0.026, z - 0.34), (0.034, 0.10), (0.05, 0.06), (0.17, 0.02), (0.18, 0.0), (0.0, 0.0)], m["mu_pine"], r, (x, y, 0), 60)
        bz = z
        lathe("mu_lbase", [(0.0, 0.0), (0.075, 0.0), (0.078, 0.010), (0.050, 0.022), (0.022, 0.045), (0.030, 0.090), (0.040, 0.125), (0.026, 0.165), (0.010, 0.185), (0.010, 0.235)], m["mu_blue"], r, (x - 0.03, y + 0.05, bz), 40)
        q = lathe("mu_lshade", [(0.150, 0.190), (0.152, 0.193), (0.092, 0.375), (0.090, 0.375), (0.148, 0.192)], m["mu_shade"], r, (x - 0.03, y + 0.05, bz), 48, False)
        q.visible_shadow = q.visible_diffuse = False
        self.lamp = V3((x - 0.03, y + 0.05, bz + 0.275))
        self.li = BZ.lamp("mu_lamp", "POINT", (1.0, 0.62, 0.28), 0.0, 0.055)
        self.li.location = self.lamp
        self.halo = HU.halo("mu_lh", (1.0, 0.60, 0.24))
        self.sp = spectacles(m, r)
        self.sp.matrix_local = tr((x + 0.075, y - 0.135, bz + 0.002)) @ rot(0.35, 4, "Z")
        # the clock
        c = self.clock = H.empty("mu_clock", r, (1.02, LY - 0.075, 1.50))
        self.CK = V3((1.02, LY - 0.075, 1.50))
        P = m["mu_beam"]
        bx("mu_ckb", (0, 0.045, -0.10), (0.30, 0.012, 0.66), P, c, 0.002)
        for s in (-1, 1):
            bx("mu_cks", (s * 0.145, 0, -0.10), (0.020, 0.10, 0.66), P, c, 0.003)
        for zz, h in ((0.235, 0.030), (-0.435, 0.030), (-0.115, 0.020)):
            bx("mu_ckt", (0, 0, zz), (0.32, 0.112, h), P, c, 0.004)
        E.solid("mu_ckg", [(-0.17, -0.055, 0.25), (0.17, -0.055, 0.25), (0.0, -0.055, 0.36), (-0.17, 0.05, 0.25), (0.17, 0.05, 0.25), (0.0, 0.05, 0.36)], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], P, c, False)
        f = H.empty("mu_ckf", c, (0, -0.005, 0.065))
        f.rotation_euler = (0, 0, PI)
        self.go = clockface(m, f, 0.112)
        self.pen = H.empty("mu_pen", c, (0, -0.012, -0.02))
        bx("mu_pr", (0, 0, -0.145), (0.006, 0.003, 0.29), m["mu_brass"], self.pen, 0.0)
        lathe("mu_pb", [(0.0, 0.006), (0.030, 0.004), (0.036, 0.0), (0.030, -0.004), (0.0, -0.006)], BS._lit(D.mat("mu_bob", (0.50, 0.33, 0.11), 0.30), (1.0, 0.62, 0.20), 0.045), self.pen, (0, 0, 0), 40).matrix_local = tr((0, 0, -0.300)) @ rot(PI / 2, 4, "X")
        # the photograph in its frame
        g = self.pic = H.empty("mu_pic", r)
        w, h = 0.155, 0.115
        try:
            pm = BS.image("mu_photo", "photo77.jpg", 1.0, 0.5, 0.0, 0.0)
        except Exception:                                       # not taken yet
            pm = m["mu_sheet"]
        BL.sheet("mu_pp", [[V3((-w / 2, 0, -h / 2)), V3((w / 2, 0, -h / 2))], [V3((-w / 2, 0, h / 2)), V3((w / 2, 0, h / 2))]], [[(0, 0), (1, 0)], [(0, 1), (1, 1)]], pm, g)
        for a, b, c_, d in ((0, h / 2 + 0.008, w + 0.032, 0.016), (0, -h / 2 - 0.008, w + 0.032, 0.016)):
            bx("mu_pf", (a, -0.003, b), (c_, 0.016, d), m["mu_pine"], g, 0.002)
        for s in (-1, 1):
            bx("mu_pf", (s * (w / 2 + 0.008), -0.0015, 0), (0.016, 0.016, h - 0.0005), m["mu_pine"], g, 0.002)
        bx("mu_pfb", (0, 0.007, 0), (w + 0.02, 0.006, h + 0.02), m["mu_soot"], g, 0.0)
        self.put(None)
        # a rug, a chair, an oilskin
        cols = [D.mat(f"mu_rag{k}", c, 1.0, tuple(0.6 * q for q in c), 120, 0.9) for k, c in enumerate(((0.560, 0.500, 0.390), (0.200, 0.290, 0.350), (0.640, 0.590, 0.480), (0.420, 0.190, 0.105), (0.470, 0.380, 0.235)))]
        for k in range(14):
            o = K.disc("mu_rug", 1.0, cols[(2, 2, 1, 0, 3, 2, 4, 1, 0, 2, 3, 4, 2, 0)[k]], r, 0.003, 0.009 + 0.0012 * (7 - k) * 0 + 0.0012 * k, 60)
            o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
            o.matrix_local = tr((0.92, 0.72, 0)) @ Matrix.Diagonal((0.40 - 0.027 * k, 0.62 - 0.042 * k, 1, 1))
        bx("mu_peg", (-1.10, -LY + 0.02, 1.62), (0.46, 0.022, 0.07), m["mu_beam"], r, 0.004)
        TI._loft("mu_oil", TI.fine([(-0.78, 0.23, 0.085, 0.0), (-0.40, 0.205, 0.080, 0.0), (-0.12, 0.185, 0.075, 0.0), (-0.03, 0.10, 0.05, 0.0), (0.02, 0.035, 0.03, 0.0)], 6), m["tb_yel"] if "tb_yel" in m else m["mu_beak"], r, 80, 0.86, 0.16, 4).location = (-1.10, -LY + 0.12, 1.60)
        self.all = [o for o in fam(r) if o.type in ("MESH", "CURVE")]

    def put(self, M):
        """The photograph: a matrix (it looks to -Y), or None: on the table beside the lamp."""
        self.pic.matrix_world = tr((self.TX + 0.115, self.TY + 0.03, self.TZ + 0.074)) @ rot(-0.42, 4, "Z") @ rot(-0.16, 4, "X") if M is None else M

    def set(self, on=True, lamp=1.0, hour=8.6, swing=1.0, t=0.0, cam=(0, 0, 0), power=16.0, glow=0.20):
        show(self.all, on)
        self.li.data.energy = power * lamp if on else 0.0
        self.m["mu_shadek"].inputs["Emission Strength"].default_value = 1.05 * lamp
        self.halo(tuple(self.lamp) if on else (0, 0, -300), cam, 0.42, glow * lamp if on else 0.0)
        self.go(hour)
        self.pen.rotation_euler = (0, 0.16 * swing * S(2 * PI * t / 1.5), 0)

    def bob(self):
        return self.CK + V3((0, -0.012, -0.32))


def clockface(m, par, r):
    import school as SL
    return SL.clockface(m, par, (0, 0, 0), r)


# ---------------------------------------------------------------- people
class Arm(VD.Arm):
    """A grown-up's arm in a sleeve. who "me": a navy cardigan with the sleeves pushed up to the elbow; "him": a striped nightshirt and an old hand."""

    def __init__(self, m, name, s, who="me"):
        self.who, self.cb = who, None
        me = who == "me"
        old = VD.X.myhand

        def hand(nm, mm, s_):
            return B.Hand(nm, m["mu_mine"] if me else m["mu_skin2"], m["mu_nail"] if me else m["mu_nail2"], s=s_, arm=0.07, size=0.94 if me else 1.0, thin=0.95 if me else 0.92, knob=0.05 if me else 0.22)
        VD.X.myhand = hand
        try:
            super().__init__(name, dict(m, boyskin=m["mu_mine"], nnail=m["mu_nail"], pyj=m["mu_navy"] if me else m["mu_night"], pyja=m["mu_navy"] if me else m["mu_night"]), s)
        finally:
            VD.X.myhand = old
        n, k = 9, self.K_
        F = [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(n - 1) for i in range(k)]
        self.cb = E.solid(name + "_cb", np.zeros((n * (k + 1), 3)), F, m["mu_navyr"] if me else m["mu_night"], None)
        self.cb.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        if me:                                                  # from the elbow on it is skin
            self.o.data.materials.append(m["mu_mine"])
            a = np.repeat(np.arange(self.N_ - 1), k) >= int(0.60 * (self.N_ - 1))
            self.o.data.polygons.foreach_set("material_index", a.astype(np.int32))
        self.place()

    def place(self, M=None, sh=None, hint=(0.4, 0.3, -0.8), L=0.30):
        super().place(M, sh, hint, L)
        if self.cb is None:
            return
        self.cb.hide_render = self.cb.hide_viewport = M is None
        if M is None:
            return
        n, k = self.N_, self.K_ + 1
        v = np.empty(n * k * 3, np.float32)
        self.o.data.vertices.foreach_get("co", v)
        v = v.reshape(n, k, 3)
        c = v[:, :-1].mean(1)[:, None]
        u = np.linspace(0, 1, n)
        w = 1.10 + 0.10 * np.exp(-((u - 0.86) / 0.05) ** 2)       # a little wider than a child's
        if self.who == "me":
            w = np.interp(u, (0, 0.50, 0.585, 0.60, 0.70, 0.84, 0.94, 1.0), (1.12, 1.10, 1.16, 0.90, 0.88, 0.76, 0.74, 0.90))
        v = c + (v - c) * w[:, None, None]
        c_ = c[:, 0]                                            # inside the bend the rings of cloth may not cross
        T_ = np.gradient(c_, axis=0)
        ds = np.linalg.norm(T_, axis=1)[:, None] + 1e-9
        K = np.gradient(T_ / ds, axis=0) / ds
        for _ in range(3):
            K[1:-1] = 0.25 * K[:-2] + 0.5 * K[1:-1] + 0.25 * K[2:]
        kk = np.linalg.norm(K, axis=1)[:, None] + 1e-9
        x = np.einsum("nki,ni->nk", v - c, K / kk)
        most = 0.80 / kk
        x2 = np.where(x > 0.6 * most, 0.6 * most + 0.4 * most * np.tanh((x - 0.6 * most) / (0.4 * most)), x)
        v = v + (x2 - x)[..., None] * (K / kk)[:, None]
        g = np.clip((kk[:, 0] - 5.0) / 8.0, 0, 1)
        for _ in range(4):
            g[1:-1] = np.maximum(g[1:-1], 0.8 * np.maximum(g[:-2], g[2:]))
        g = (0.5 * g)[1:-1, None, None]
        for _ in range(14):
            v[1:-1] = v[1:-1] * (1 - g) + 0.5 * (v[:-2] + v[2:]) * g
        if self.who == "me":                                    # and it runs into the wrist without a step
            Mi = np.array(M.inverted())
            p = (v @ Mi[:3, :3].T + Mi[:3, 3]).reshape(n, k, 3)
            f = np.arctan2(p[..., 1], p[..., 0])
            z_ = p[..., 2] + 0.034 * _sm((u - 0.90) / 0.10)[:, None]    # over the cut edge of the hand, then slowly under its skin
            re_ = 1 / np.sqrt((np.cos(f) / np.interp(z_, (-0.06, -0.03), (0.0221, 0.0212))) ** 2 + (np.sin(f) / np.interp(z_, (-0.06, -0.03), (0.0166, 0.0150))) ** 2)
            re_ = re_ * np.interp(z_, (-0.090, -0.064, -0.030, -0.022), (1.10, 1.06, 0.95, 0.85))
            q = np.stack([np.cos(f) * re_, np.sin(f) * re_, z_], -1)
            g = _sm((u - 0.78) / 0.15)[:, None, None]
            p = p * (1 - g) + q * g
            Mn = np.array(M)
            v = p @ Mn[:3, :3].T + Mn[:3, 3]
        self.o.data.vertices.foreach_set("co", v.ravel()), self.o.data.update()
        U_ = np.linspace(0.535, 0.612, 9) if self.who == "me" else np.linspace(0.90, 1.0, 9)
        j = U_ * (n - 1)
        j0 = np.minimum(j.astype(int), n - 2)
        q = v[j0] * (1 - (j - j0))[:, None, None] + v[j0 + 1] * (j - j0)[:, None, None]
        cc = q[:, :-1].mean(1)[:, None]
        a = 2 * PI * np.arange(k) / self.K_
        rib = 1.10 + (0.022 * np.cos(16 * a) if self.who == "me" else 0 * a)
        q = cc + (q - cc) * (rib[None] * np.array((0.96, 1.04, 1.05, 1.05, 1.05, 1.05, 1.05, 1.04, 0.95))[:, None])[..., None]
        self.cb.data.vertices.foreach_set("co", q.astype(np.float32).ravel()), self.cb.data.update()

    def objs(self):
        return super().objs() + [self.cb]


class OldHead(RU.Head):
    """Fine white hair that has slept on a pillow: thin on top, longer over the ears."""

    def _hair(self, r, m, grey):
        self.bun = V3((0, 0.09, 0.02))
        c = V3(RU.SKULL)
        line = lambda a: np.interp(abs(a), (0, 0.45, 0.80, 1.10, 1.34, 1.62, 1.86, 2.2, 3.15), (0.98, 0.86, 0.62, 0.26, 0.08, 0.24, -0.06, -0.38, -0.50))    # noqa: E731
        d3 = lambda a, e: np.array((S(a) * C(e), -C(a) * C(e), S(e)))    # noqa: E731
        L, Wd = [], []
        cl, ce = r.uniform(-PI, PI, 260), r.random(260)
        for i in range(7600):
            q = int(r.integers(260))
            a = (cl[q] + r.normal() * 0.055 + PI) % (2 * PI) - PI
            lo = line(a)
            e = lo + (1.54 - lo) * min(1.0, max(0.0, ce[q] + 0.10 * r.normal())) ** 1.05
            if e > 1.0 and r.random() < 0.45:                   # thin on top
                continue
            p = V3(self.on(d3(a, e), 0.0010))
            n_ = (p - c).normalized()
            ln = (0.030 + 0.026 * ce[(q * 7) % 260]) * r.uniform(0.75, 1.15) * (1.15 if abs(a) > 1.2 else 1.0)
            sd = 1.0 if a > -0.35 else -1.0                     # a parting on the one side
            way = V3((0.62 * sd, 0.72, -0.10 if e > 0.7 else -0.55))
            tw = V3((S(q * 1.3), S(q * 1.9), C(q * 2.7))) * 0.34
            pts, x = [], p.copy()
            for j in range(9):
                u = j / 8
                pts.append(tuple(x))
                d = (n_ * 0.42 * (1 - u) + way * (0.5 + u) + tw * u).normalized()
                y = x + d * (ln / 8)
                v = y - c
                s_ = V3(self.on(tuple(v.normalized()), 0.0020))
                x = y if v.length > (s_ - c).length else s_
            L.append(pts), Wd.append(r.uniform(0.00050, 0.00085))
        self.hair = [RU.strands(self.name + "_white", np.array(L), np.array(Wd), m, self.head)]


def oldface(v):
    """Thinner than the sculpt, and kinder: ninety-one."""
    SO.bump(v, (0.022, -0.086, -0.060), (0.0012, 0.0, 0.0040), 0.011), SO.bump(v, (0.014, -0.090, 0.030), (0.0, 0.0008, 0.0030), 0.012), SO.bump(v, (0.040, -0.074, 0.026), (0.0, 0.0, -0.0014), 0.014)
    SO.bump(v, (0.056, -0.052, -0.046), (-0.0055, 0.003, 0.0), 0.026), SO.bump(v, (0.066, -0.040, 0.030), (-0.0030, 0.001, 0.0), 0.018), SO.bump(v, (0.0, -0.100, -0.012), (0.0, -0.0030, -0.002), 0.012)
    return v


class Murdo:
    """The old man, from the hips up: he half sits against his pillows, or he stands (then only his upper half may be in the picture).
    pose(M, face, hands=(right, left) world matrices or None): the origin of M is the place between his ears."""

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("md")
        self.h = SO.warped(oldface, OldHead, "md_h", "gramps", m, m["mu_skin"], r, m["mu_iris"], m["mu_hair"], 9, True, True)
        SO.neckless(self.h, -0.196)
        tab = [(-0.66, 0.158, 0.108, 0.036), (-0.56, 0.162, 0.112, 0.034), (-0.44, 0.170, 0.112, 0.034), (-0.350, 0.177, 0.104, 0.036), (-0.295, 0.170, 0.092, 0.038), (-0.255, 0.140, 0.080, 0.038), (-0.225, 0.098, 0.070, 0.034), (-0.200, 0.076, 0.065, 0.028)]
        TI._loft("md_shirt", TI.fine(tab, 6), m["mu_night"], r, 96, 0.92, 0.05, 5)
        D.loft("md_collar", [[(C(a) * q * 1.04, 0.026 + S(a) * q * 0.98, z + 0.010 * C(a + PI / 2)) for a in [2 * PI * i / 60 for i in range(60)]] for q, z in ((0.0735, -0.212), (0.0760, -0.190), (0.0735, -0.168), (0.0700, -0.168), (0.0700, -0.205))], m["mu_night"], r, cap=False)
        for k in range(3):
            z = -0.225 - 0.055 * k
            y = 0.036 - float(np.interp(z, [q[0] for q in tab], [q[2] for q in tab])) - 0.004
            lathe("md_btn", [(0.0, 0.003), (0.0055, 0.0024), (0.0065, 0.0), (0.0, -0.001)], m["mu_sheet"], r, (0, 0, 0), 18).matrix_local = tr((0, y, z)) @ rot(PI / 2, 4, "X")
        for s in (-1, 1):                                       # the round of the shoulder, where a sleeve begins
            D.loft("md_sh", [[(s * 0.122 + 0.0685 * S(PI * j / 12) * C(a), 0.036 + 0.066 * S(PI * j / 12) * S(a), -0.306 - 0.066 * C(PI * j / 12)) for a in [2 * PI * i / 32 for i in range(32)]] for j in range(13)], m["mu_night"], r)
        wo = D.mat("mu_scarf", (0.400, 0.345, 0.255), 1.0, (0.250, 0.210, 0.150), 260, 0.55)
        self.sc = []                                            # a thick scarf, for when he is out of his bed
        for k, (z0, rr, tl, ph) in enumerate(((-0.212, 0.094, 0.10, 0.3), (-0.166, 0.082, -0.13, 1.9), (-0.190, 0.099, 0.02, 3.3))):
            N, K = 90, 16
            v = [(C(a) * (rr + q * C(b)) * 1.05, 0.026 + S(a) * (rr + q * C(b)), z0 + 1.12 * q * S(b) + tl * rr * S(a + ph) + 0.006 * S(3 * a + ph)) for i in range(N) for a in [2 * PI * i / N] for j in range(K) for b in [2 * PI * j / K] for q in [0.0285 + 0.0022 * S(5 * b + 3 * S(2 * a)) + 0.0025 * S(4 * a + ph)]]
            self.sc.append(E.solid("md_scarf", v, [(i * K + j, ((i + 1) % N) * K + j, ((i + 1) % N) * K + (j + 1) % K, i * K + (j + 1) % K) for i in range(N) for j in range(K)], wo, r, True))
        from mathutils.bvhtree import BVHTree                   # and the wool cap that goes with it, cut to his own skull
        me = self.h.o.data
        bv = BVHTree.FromPolygons([V3(q) for q in self.h.v0], [tuple(p.vertices) for p in me.polygons])
        N, K, c0 = 160, 36, V3((0, 0.020, 0.030))
        R_ = np.zeros((N, K))
        dirs = np.zeros((N, K, 3))
        for i in range(N):
            a = 2 * PI * i / N
            low = 1.62 + 0.16 * S(a) - 0.10 * C(a) ** 2         # deep in the neck, over the ears, above the brows
            for j in range(K):
                p = low * (0.02 + 0.98 * j / (K - 1))
                d = V3((S(p) * C(a), S(p) * S(a), C(p)))
                hit = bv.ray_cast(c0 + d * 0.30, -d)
                R_[i, j] = min(0.128, 0.30 - hit[3]) if hit[0] is not None else 0.095
                dirs[i, j] = d
        for _ in range(5):
            R_ = (R_ + np.roll(R_, 1, 0) + np.roll(R_, -1, 0) + np.pad(R_, ((0, 0), (1, 0)), "edge")[:, :-1] + np.pad(R_, ((0, 0), (0, 1)), "edge")[:, 1:]) / 5
        A_, B_ = np.meshgrid(2 * PI * np.arange(N) / N, np.linspace(0, 1, K), indexing="ij")
        R_ = R_ + 0.0085 + 0.0014 * np.sin(40 * A_) * np.clip(B_ * 3, 0, 1) + 0.0070 * _sm((B_ - 0.74) / 0.05) - 0.010 * _sm((B_ - 0.95) / 0.05)
        v = (np.array(c0) + dirs * R_[..., None]).reshape(-1, 3)
        q = E.solid("md_cap", [tuple(p) for p in v], [(i * K + j, i * K + j + 1, ((i + 1) % N) * K + j + 1, ((i + 1) % N) * K + j) for i in range(N) for j in range(K - 1)], wo, self.h.head, True)
        self.cap = q
        self.arms = [Arm(m, "md_a" + "rl"[k], s, "him") for k, s in enumerate((1, -1))]
        self.M, self.eye, self.lip = FAR, V3((0, 0, 1)), V3((0, 0, 1))
        self.hide()

    def hide(self):
        self.root.matrix_world = FAR
        for a in self.arms:
            a.place()

    def objs(self):
        return [o for o in fam(self.root) if o.type in ("MESH", "CURVE")] + [o for a in self.arms for o in a.objs()]

    def shoulder(self, i):
        """i 0: his right (-X in his own frame)."""
        return self.M @ V3(((-1, 1)[i] * 0.124, 0.036, -0.308))

    def pose(self, M, face=None, hands=(None, None), hint=((-0.8, -0.1, -0.5), (0.8, -0.1, -0.5)), L=0.285, scarf=False):
        self.M = M
        show(self.sc + [self.cap], scarf), show([o for h_ in self.h.hair for o in fam(h_)], not scarf)
        self.root.matrix_world = M
        self.h.set(**dict(dict(yaw=0.0, nod=0.0, tilt=0.0, lids=0.80, smile=0.0, jaw=0.0), **(face or {})))
        bpy.context.view_layer.update()
        for i, a in enumerate(self.arms):
            if hands[i] is None:
                a.place()
            else:
                a.place(hands[i], self.shoulder(i), M.to_3x3() @ V3(hint[i]), L)
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))
        self.lip = self.h.head.matrix_world @ V3((0, -0.100, -0.062))


SIT = tr((0, 1.690, 1.105)) @ rot(-0.72, 4, "X")                # Murdo against his pillows


def mates(m):
    """Fifty years ago: two young men in their jerseys. For the photograph only."""
    m["mu_swa"], m["mu_swb"] = D.mat("mu_swa", (0.560, 0.510, 0.400), 0.95, (0.440, 0.395, 0.300), 260, 0.7), D.mat("mu_swb", (0.050, 0.085, 0.160), 0.95, (0.036, 0.062, 0.120), 260, 0.7)
    m["mu_trs"], m["mu_hda"], m["mu_hdb"] = D.mat("mu_trs", (0.085, 0.080, 0.075), 0.95), D.mat("mu_hda", (0.060, 0.036, 0.022), 0.6, (0.040, 0.024, 0.015), 300, 0.2), D.mat("mu_hdb", (0.330, 0.150, 0.060), 0.6, (0.240, 0.105, 0.040), 300, 0.2)
    return (GT.Man(m, "ya", 1.05, (0.560, 0.360, 0.270), "mu_swa", "mu_trs", "mu_hda", "deacon", (((0.055, -0.050, -0.050), (-0.002, 0.0, 0.0), 0.030),), 21),
            GT.Man(m, "yb", 1.09, (0.590, 0.390, 0.300), "mu_swb", "mu_trs", "mu_hdb", "deacon", (((0.050, -0.055, -0.045), (0.006, -0.002, 0.0), 0.028), ((0.0, -0.105, -0.020), (0, 0.004, 0.002), 0.018)), 33))


def roost(croft_only=False, seed=6):
    """Where ten thousand of them sit down round the west window: roof, ropes, wall, sill, step, grass. (x, y, z)"""
    r, P = random.Random(seed), []
    ox, oy = LX + TH, LY + TH
    lx, ly = ox + 0.20, oy + 0.16
    for _ in range(1500):                                       # on the thatch, mostly along the ropes and the ridge
        y = r.uniform(-ly + 0.05, ly - 0.05)
        if r.random() < 0.55:
            y = -ly + 0.31 + 0.62 * r.randrange(9) + r.gauss(0, 0.02)
        x = lx * (0.97 * r.random() ** 0.8)
        if abs(y) < ly - 0.03:
            P.append((x, y, roofline(x) + 0.245))
    for _ in range(170):
        P.append((r.gauss(0, 0.03), r.uniform(-ly, ly), roofline(0) + 0.245))
    for _ in range(26):
        P.append((LX + TH + 0.03 + r.uniform(-0.05, 0.06), WY + r.uniform(-0.52, 0.52), WZ0))
    for _ in range(2600):
        x, y = ox + 0.35 + abs(r.gauss(0, 2.6)), WY + r.gauss(0, 3.2)
        P.append((x, y, gz1(x, y) + 0.02))
    out, grid = [], {}
    for p in P:                                                 # nobody sits on anybody
        c = (int(p[0] / 0.10), int(p[1] / 0.10), int(p[2] / 0.3))
        if all(math.dist(p, q) > 0.115 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for q in grid.get((c[0] + dx, c[1] + dy, c[2] + dz), ())):
            grid.setdefault(c, []).append(p)
            out.append(p)
    return out


# ---------------------------------------------------------------- small things
class Pane:
    """My own window from inside (set(at, on)), and the line of light between two closed boards (crack(on, k))."""

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("mu_pane")
        P = m["mu_sash"]
        for a, b, c, d, y in ((-0.60, 0.60, 0.56, 0.64, 0.0), (-0.60, 0.60, -0.66, -0.58, 0.0), (-0.60, -0.54, -0.6, 0.6, 0.002), (0.54, 0.60, -0.6, 0.6, 0.002), (-0.016, 0.016, -0.6, 0.6, 0.004), (-0.56, 0.56, -0.016, 0.016, 0.006)):
            bx("mu_pw", ((a + b) / 2, y, (c + d) / 2), (b - a, 0.05, d - c), P, r, 0.003)
        for a, b, c, d in ((-2.4, -0.58, -1.7, 1.6), (0.58, 2.4, -1.7, 1.6), (-0.6, 0.6, 0.62, 1.6), (-0.6, 0.6, -1.7, -0.64)):
            bx("mu_pwall", ((a + b) / 2, 0.02, (c + d) / 2), (b - a, 0.06, d - c), m["mu_in"], r, 0.0)
        bx("mu_psill", (0, 0.10, -0.665), (1.36, 0.20, 0.03), P, r, 0.004)
        self.all = [o for o in fam(r) if o.type == "MESH"]
        self.ck, self.ckk = V.emit("mu_crack", (1.0, 0.60, 0.24), 0.0)
        self.line = E.solid("mu_crackl", [(LX + 0.030, WY - 0.006, WZ0 + 0.03), (LX + 0.030, WY + 0.006, WZ0 + 0.03), (LX + 0.030, WY + 0.006, WZ1 - 0.03), (LX + 0.030, WY - 0.006, WZ1 - 0.03)], [(0, 1, 2, 3)], self.ck, None, False)
        self.line.visible_diffuse = self.line.visible_shadow = False
        self.halo = HU.halo("mu_crh", (1.0, 0.58, 0.22))
        self.set()

    def set(self, at=None, on=0.0):
        self.root.matrix_world = FAR if at is None else tr(at)
        show(self.all, at is not None), show([self.line], False)
        self.halo((0, 0, -300), (0, 0, 0), 1.0, 0.0)

    def crack(self, on=True, k=1.0, cam=None):
        show([self.line], on)
        self.ckk.inputs["Emission Strength"].default_value = 1.5 * k
        if cam is not None:
            self.halo((LX + 0.06, WY, 1.27), cam, 0.62, 0.42 * k)


class Dust:
    """Dust or soot that something shakes loose. set(t, places, times, how much)."""

    def __init__(self, m, n=190):
        self.n = n
        r = np.random.default_rng(12)
        self.a, self.b, self.c, self.u = r.uniform(-1, 1, n), r.normal(0, 1, n), r.random(n), r.random(n)
        self.k = r.integers(0, 1000, n)
        self.pale, self.dark = D.mat("mu_dustp", (0.33, 0.29, 0.23), 0.9), D.mat("mu_dustd", (0.012, 0.011, 0.011), 1.0)
        self.s = [E.Specks("mu_dust" + k, n, q, s, 3 + i, 0.6) for i, (k, q, s) in enumerate((("p", self.pale, 0.0022), ("d", self.dark, 0.0062)))]
        self.set()

    def set(self, t=0.0, at=None, hits=(), wide=0.4, soot=False):
        for q in self.s:
            q.set(None)
        if not at:
            return
        h = np.array(hits)[self.k % len(hits)] + 0.05 * self.u
        x = t - h
        c = np.array(at)[self.k % len(at)]
        P = np.stack([c[:, 0] + 0.012 * self.b + (self.a * wide * 0.36 if soot else -0.10 * x * self.c), c[:, 1] + (self.b * 0.05 if soot else self.a * wide), c[:, 2] - np.where(soot, 2.6, 0.55) * np.maximum(x, 0) ** 1.6 * (0.6 + 0.6 * self.c) + 0.02 * self.b], 1)
        P = np.where(((x < 0) | (P[:, 2] < 0.02) | (x > 1.6))[:, None], np.array((0, 0, -300.0)), P)
        self.s[1 if soot else 0].set(P, 0.0)


def hearthfire(m, sc):
    import banya as BN
    return BN.stovefire(m, sc)

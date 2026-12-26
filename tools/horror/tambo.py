"""EP75: a farm road between flooded rice fields, in the rain. Poles with warm lamps, a vending machine, a village far away.
And somebody who stands across the road: as wide as the night, only ever seen where the rain runs down (class Wall).
The road runs along +Y; we come from -Y. Its front of water is the plane y = 0 (plus an offset), its heels are on our side."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import bengal as B
import birch as BI
import boskop as BK
import breizh as BZ
import car as K
import detail as D
import eire as E
import gogae as GO
import gott as GT
import hag as H
import hunan as HU
import khlong as KH
import marche as MC
import punso as PU
import ruban as RU
import school as SL
import soot as SO
import station as Q
import umi as U
import varde as VD
import village as V
import wadi as WD
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
RW = 1.70                                                       # half the road
PADDY, PUD = -0.30, -0.016                                      # the water in the fields, on the road
POLES = (-26.0, -8.0, 11.0, 29.0, 47.0, 65.0, 83.0)             # y; all at x = PX
PX, LX, LZ = 2.45, 1.35, 4.25                                   # the pole; where its lamp hangs
VEND = (-2.75, 19.0)
FX_ = 0.76                                                      # its feet stand at x = +-FX_
STONE = V3((-1.42, -0.55, 0.05))                                # where the rice ball goes
HX = 160.0                                                      # the practice hall
FOOT = ((0.0, 0.06, 0.215, 0.220, 0.20), (0.03, 0.50, 0.195, 0.44, 0.17), (0.0, 0.92, 0.300, 0.250, 0.145),
        (-0.205, 1.265, 0.112, 0.135, 0.105), (-0.030, 1.300, 0.082, 0.105, 0.080), (0.090, 1.262, 0.075, 0.095, 0.074), (0.190, 1.185, 0.068, 0.086, 0.068), (0.275, 1.085, 0.062, 0.078, 0.062))


# ---------------------------------------------------------------- materials
def film(name="tb_film"):
    """Water that runs down something. Point attributes: flow (across, down in metres, seed), wet (0 dry .. 1).
    Returns (material, W: how far it has run, k: how bright, dim: how much it darkens what is behind it)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new

    def M(op, a, b=0.0, c=None, clamp=False):
        q = N("Math")
        q.operation, q.use_clamp = op, clamp
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                ln(v, q.inputs[i])
        return q.outputs[0]
    fl, we, sp, w_, k_, d_ = N("Attribute"), N("Attribute"), N("SeparateXYZ"), N("Value"), N("Value"), N("Value")
    fl.attribute_name, we.attribute_name = "flow", "wet"
    ln(fl.outputs["Vector"], sp.inputs[0])
    u, v, sd, wet, run = sp.outputs[0], sp.outputs[1], sp.outputs[2], we.outputs["Fac"], w_.outputs[0]

    def noise(x, y, z, det=2.0):
        c, n = N("CombineXYZ"), N("TexNoise")
        for i, q in enumerate((x, y, z)):
            if isinstance(q, (int, float)):
                c.inputs[i].default_value = q
            else:
                ln(q, c.inputs[i])
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 1.0, det
        ln(c.outputs[0], n.inputs["Vector"])
        return n.outputs["Fac"]

    def step(x, a, b):
        q = N("MapRange")
        q.interpolation_type = "SMOOTHSTEP"
        q.inputs["From Min"].default_value, q.inputs["From Max"].default_value = a, b
        ln(x, q.inputs["Value"])
        return q.outputs["Result"]
    wob = M("ADD", u, M("MULTIPLY", noise(M("MULTIPLY", u, 2.2), M("MULTIPLY", v, 2.4), sd), 0.16))
    n1 = noise(M("MULTIPLY", wob, 15.0), M("MULTIPLY_ADD", v, 0.75, M("MULTIPLY", run, -0.85)), sd)
    n2 = noise(M("MULTIPLY", wob, 34.0), M("MULTIPLY_ADD", v, 5.2, M("MULTIPLY", run, -5.0)), M("ADD", sd, 5.0), 1.0)
    n3 = noise(M("MULTIPLY", u, 1.3), M("MULTIPLY_ADD", v, 0.9, M("MULTIPLY", run, -0.5)), M("ADD", sd, 9.0), 1.0)
    s1, s2, big = step(n1, 0.545, 0.635), step(n2, 0.625, 0.700), step(n3, 0.30, 0.62)
    run_ = M("MAXIMUM", M("MULTIPLY", s1, M("MULTIPLY_ADD", big, 0.75, 0.25)), M("MULTIPLY", s2, 0.85))
    lw = N("LayerWeight")
    lw.inputs["Blend"].default_value = 0.30
    rim = M("POWER", lw.outputs["Facing"], 2.6)
    more = M("SUBTRACT", wet, 1.0, None, True)                  # above 1: a closed sheet of water
    fac = M("MULTIPLY", M("ADD", M("ADD", M("MULTIPLY", run_, 0.88), M("MULTIPLY", rim, M("MULTIPLY_ADD", more, 0.9, 0.55))), M("MULTIPLY", more, 0.50), None, True), wet, None, True)
    tb, em, gl, a1, mx, tc, ou, bp = N("BsdfTransparent"), N("Emission"), N("BsdfPrincipled"), N("AddShader"), N("MixShader"), N("MixRGB"), N("OutputMaterial"), N("Bump")
    tc.inputs["Color1"].default_value, tc.inputs["Color2"].default_value = (1, 1, 1, 1), (0.56, 0.68, 0.74, 1)
    ln(M("MULTIPLY", wet, d_.outputs[0], None, True), tc.inputs["Fac"]), ln(tc.outputs[0], tb.inputs[0])
    em.inputs["Color"].default_value = (0.52, 0.80, 0.86, 1)
    ln(M("MULTIPLY", k_.outputs[0], M("MULTIPLY_ADD", run_, 0.7, 0.3)), em.inputs["Strength"])
    gl.inputs["Base Color"].default_value, gl.inputs["Roughness"].default_value, gl.inputs["Specular IOR Level"].default_value = (0.20, 0.30, 0.33, 1), 0.10, 1.0
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.8, 0.012
    ln(run_, bp.inputs["Height"]), ln(bp.outputs[0], gl.inputs["Normal"])
    ln(em.outputs[0], a1.inputs[0]), ln(gl.outputs[0], a1.inputs[1])
    ln(fac, mx.inputs[0]), ln(tb.outputs[0], mx.inputs[1]), ln(a1.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
    k_.outputs[0].default_value, d_.outputs[0].default_value = 0.30, 0.55
    return m, w_.outputs[0], k_.outputs[0], d_.outputs[0]


def rainwater(name, col, rough=0.03, sc=3.2):
    """Still water with rings where drops fall. Returns (material, W seconds, ring strength)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = (*col, 1), rough, 0.9
    ge, w_, bp, out = N("NewGeometry"), N("Value"), N("Bump"), None

    def M(op, a, b=0.0, c=None):
        q = N("Math")
        q.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                ln(v, q.inputs[i])
        return q.outputs[0]
    for k, (s_, rate) in enumerate(((sc, 1.15), (sc * 1.7, 1.55), (sc * 0.62, 0.9))):
        mp, vo, sp = N("Mapping"), N("TexVoronoi"), N("SeparateColor")
        mp.inputs["Location"].default_value, mp.inputs["Rotation"].default_value = (3.1 * k, 1.7 * k, 0), (0, 0, 0.7 * k)
        vo.voronoi_dimensions, vo.inputs["Scale"].default_value = "2D", s_
        ln(ge.outputs["Position"], mp.inputs["Vector"]), ln(mp.outputs[0], vo.inputs["Vector"]), ln(vo.outputs["Color"], sp.inputs[0])
        ph = M("FRACT", M("MULTIPLY_ADD", w_.outputs[0], rate, M("MULTIPLY", sp.outputs[0], 7.13)))
        off = M("ABSOLUTE", M("SUBTRACT", vo.outputs["Distance"], M("MULTIPLY", ph, 0.46)))
        ring = M("MULTIPLY", M("MAXIMUM", M("MULTIPLY_ADD", off, -13.0, 1.0), 0.0), M("SUBTRACT", 1.0, ph))
        out = ring if out is None else M("ADD", out, ring)
    ln(out, bp.inputs["Height"])
    bp.inputs["Distance"].default_value, bp.inputs["Strength"].default_value = 0.012, 0.6
    ln(bp.outputs[0], p.inputs["Normal"])
    return m, w_.outputs[0], bp.inputs["Strength"]


def sheer(name, col, col2, part=0.45):
    """Thin wet cloth that light comes through."""
    m = D.mat(name, col, 0.34, col2, 9.0, 0.05)
    nt = m.node_tree
    p, ou = nt.nodes["Principled BSDF"], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    t, mx = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader")
    t.inputs["Color"].default_value, mx.inputs[0].default_value = (*[min(1, c * 1.5) for c in col], 1), part
    nt.links.new(p.outputs[0], mx.inputs[1]), nt.links.new(t.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], ou.inputs["Surface"])
    return m


def mats():
    m = SL.mats()
    n, g = D.mat, Q.gloss
    m.update(
        tbskin=RU.skin("tb_skin", (0.560, 0.372, 0.262), (0.490, 0.306, 0.206), (0.470, 0.150, 0.110), (0.10, 0.05, 0.035), 0.05),
        tbhand=n("tb_hand", (0.530, 0.345, 0.240), 0.46, (0.455, 0.280, 0.188), 30, 0.08), tbnail=n("tb_nail", (0.620, 0.430, 0.350), 0.3, (0.580, 0.390, 0.310), 8),
        tbiris=n("tb_iris", (0.070, 0.034, 0.018), 0.2, (0.030, 0.014, 0.008), 160), tbhair=n("tb_hair", (0.012, 0.011, 0.013), 0.34, (0.024, 0.021, 0.024), 180, 0.2), tbgrey=n("tb_grey", (0.225, 0.222, 0.225), 0.55, (0.120, 0.118, 0.122), 420, 0.2),
        tb_yel=g(n("tb_yel", (0.720, 0.430, 0.018), 0.4, (0.640, 0.370, 0.014), 7, 0.10), 0.30, 0.45), tb_yelr=n("tb_yelr", (0.560, 0.320, 0.012), 0.6),
        tb_navy=g(n("tb_navy", (0.030, 0.085, 0.165), 0.4, (0.022, 0.066, 0.132), 7, 0.10), 0.30, 0.45), tb_navyr=n("tb_navyr", (0.018, 0.050, 0.100), 0.6),
        tb_red=g(n("tb_red", (0.560, 0.030, 0.018), 0.3, (0.470, 0.022, 0.014), 5, 0.06), 0.24, 0.5), tb_grn=g(n("tb_grn", (0.060, 0.190, 0.080), 0.3, (0.045, 0.150, 0.062), 5, 0.06), 0.26, 0.5),
        tb_jean=n("tb_jean", (0.052, 0.064, 0.105), 0.9, (0.034, 0.043, 0.075), 170, 0.3),
        tb_can=sheer("tb_can", (0.560, 0.022, 0.016), (0.470, 0.016, 0.012)), tb_steel=BI._metal(n("tb_steel", (0.42, 0.44, 0.46), 0.35), 0.8), tb_shaft=n("tb_shaft", (0.560, 0.470, 0.330), 0.5, (0.480, 0.390, 0.260), 40),
        tb_bachi=n("tb_bachi", (0.640, 0.470, 0.270), 0.55, (0.540, 0.375, 0.200), 26, 0.15),
        tb_pole=n("tb_pole", (0.215, 0.212, 0.205), 0.85, (0.150, 0.148, 0.146), 5, 0.3), tb_iron=BI._metal(n("tb_iron", (0.085, 0.088, 0.092), 0.6, (0.12, 0.07, 0.045), 9, 0.3), 0.5), tb_wire=n("tb_wire", (0.012, 0.013, 0.015), 0.7),
        tb_enam=g(n("tb_enam", (0.080, 0.190, 0.150), 0.4, (0.060, 0.150, 0.118), 9), 0.3, 0.5), tb_ins=g(n("tb_ins", (0.62, 0.60, 0.55), 0.2), 0.2, 0.6),
        tb_grass=n("tb_grass", (0.105, 0.190, 0.040), 0.75, (0.060, 0.125, 0.026), 3), tb_rice=n("tb_rice", (0.150, 0.330, 0.050), 0.65, (0.090, 0.230, 0.036), 3),
        tb_hill=n("tb_hill", (0.026, 0.046, 0.040), 1.0, (0.016, 0.031, 0.030), 0.12), tb_house=n("tb_house", (0.070, 0.066, 0.064), 0.9, (0.05, 0.048, 0.046), 2), tb_tile=n("tb_tile", (0.042, 0.050, 0.060), 0.6, (0.030, 0.036, 0.044), 6),
        tb_vend=g(n("tb_vend", (0.480, 0.500, 0.500), 0.35, (0.43, 0.45, 0.45), 6), 0.3, 0.5), tb_vred=g(n("tb_vred", (0.460, 0.028, 0.022), 0.35), 0.3, 0.5), tb_conc=n("tb_conc", (0.20, 0.198, 0.19), 0.95, (0.14, 0.138, 0.134), 6, 0.4),
        tb_stone=n("tb_stone", (0.215, 0.210, 0.200), 0.8, (0.130, 0.130, 0.126), 7, 0.5), tb_moss=n("tb_moss", (0.080, 0.130, 0.035), 1.0, (0.05, 0.085, 0.024), 40, 0.6),
        tb_gohan=n("tb_gohan", (0.780, 0.765, 0.720), 0.42, (0.720, 0.705, 0.650), 90, 0.25), tb_nori=n("tb_nori", (0.014, 0.024, 0.016), 0.55, (0.024, 0.036, 0.022), 160, 0.6), tb_leaf=g(n("tb_leaf", (0.090, 0.210, 0.050), 0.5, (0.060, 0.155, 0.036), 14, 0.2), 0.42, 0.4),
        tb_drum=g(n("tb_drum", (0.235, 0.082, 0.030), 0.4, (0.150, 0.045, 0.016), 5, 0.12), 0.28, 0.5), tb_hide=n("tb_hide", (0.620, 0.540, 0.410), 0.6, (0.540, 0.450, 0.320), 3.2, 0.1), tb_stud=BI._metal(n("tb_stud", (0.040, 0.040, 0.044), 0.4), 0.7),
        tb_floor=g(U._wood("tb_floor", (0.290, 0.165, 0.080), (0.190, 0.100, 0.046), "y", 3.0, 0.12), 0.30, 0.4),
        tb_plank=n("tb_plank", (0.200, 0.115, 0.058), 0.7, (0.130, 0.070, 0.034), 5, 0.25), tb_beam=n("tb_beam", (0.075, 0.042, 0.022), 0.7, (0.050, 0.028, 0.015), 6, 0.25),
        tb_indigo=n("tb_indigo", (0.030, 0.052, 0.140), 0.95, (0.021, 0.038, 0.105), 300, 0.3), tb_white=n("tb_white", (0.640, 0.625, 0.580), 0.95, (0.56, 0.545, 0.50), 300, 0.3), tb_black=n("tb_black", (0.022, 0.022, 0.026), 0.95, (0.014, 0.014, 0.018), 300, 0.3),
        tb_other=n("tb_other", (0.018, 0.022, 0.026), 0.55, (0.009, 0.011, 0.014), 7, 0.5), tb_palm=n("tb_palm", (0.330, 0.375, 0.380), 0.40, (0.230, 0.275, 0.290), 16, 0.35), tb_pnail=n("tb_pnail", (0.100, 0.105, 0.110), 0.4))
    m["tb_soil"] = PU.soil("tb_soil", (0.150, 0.116, 0.082), (0.112, 0.085, 0.060), (0.040, 0.052, 0.020), (0.074, 0.084, 0.034), 1.0, 9.0)
    m["tb_soil"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.34
    for q in m["tb_soil"].node_tree.nodes:
        if q.type == "BUMP":
            q.inputs["Strength"].default_value *= 0.5
        if q.type == "VALTORGB" and q.color_ramp.elements[1].color[0] > 1.0:
            q.color_ramp.elements[0].color, q.color_ramp.elements[1].color = (0.80, 0.79, 0.78, 1), (1.12, 1.10, 1.08, 1)
    m["tb_pud"], m["tb_pudw"], m["tb_pudk"] = rainwater("tb_pud", (0.020, 0.020, 0.017), 0.03, 4.0)
    m["tb_fld"], m["tb_fldw"], m["tb_fldk"] = rainwater("tb_fld", (0.012, 0.018, 0.016), 0.04, 1.6)
    p = m["tb_pud"].node_tree.nodes["Principled BSDF"]           # shallow water that shows the sky
    p.inputs["Metallic"].default_value, p.inputs["Base Color"].default_value = 0.62, (0.42, 0.44, 0.44, 1)
    m["tb_film"], m["tb_w"], m["tb_k"], m["tb_dim"] = film()
    m["tb_warm"], m["tb_warmk"] = V.emit("tb_warm", (1.0, 0.56, 0.20), 4.0)
    m["tb_warmk"].inputs["Base Color"].default_value = (0.030, 0.026, 0.022, 1)
    m["tb_vlit"], m["tb_vk"] = V.emit("tb_vlit", (0.72, 0.92, 1.0), 2.4)
    m["tb_shoji"], m["tb_shojik"] = V.emit("tb_shoji", (1.0, 0.74, 0.42), 0.55)
    dr = m["tb_drop"] = bpy.data.materials.new("tb_drop")
    dr.use_nodes = True
    nt = dr.node_tree
    nt.nodes.clear()
    at, em, tb, ad, mu, o = (nt.nodes.new("ShaderNode" + q) for q in ("Attribute", "Emission", "BsdfTransparent", "AddShader", "Math", "OutputMaterial"))
    at.attribute_name, mu.operation, em.inputs["Color"].default_value = "lit", "MULTIPLY", (0.66, 0.88, 0.95, 1)
    ln = nt.links.new
    ln(at.outputs["Fac"], mu.inputs[0]), ln(mu.outputs[0], em.inputs["Strength"]), ln(tb.outputs[0], ad.inputs[0]), ln(em.outputs[0], ad.inputs[1]), ln(ad.outputs[0], o.inputs["Surface"])
    mu.inputs[1].default_value = 1.0
    return m


# ---------------------------------------------------------------- the ground
def sole(x, y, y0=0.0):
    """How far inside one of its two footprints a point lies (1 in the middle, 0 at the edge, negative outside)."""
    x, y = np.asarray(x, float), np.asarray(y, float) - y0
    best = np.full(np.broadcast(x, y).shape, -9.0)
    for s in (-1, 1):
        for fx, fy, rx, ry, _ in FOOT:
            r = np.hypot((x - s * FX_ - s * fx) / rx, (y - fy) / ry)
            best = np.maximum(best, (1 - r) * min(rx, ry) / 0.12)
    return best


def ground(x, y, prints=0.0):
    x, y = np.asarray(x, float), np.asarray(y, float)
    x, y = np.broadcast_arrays(x, y)
    a = np.abs(x)
    nz = lambda f, s: V.nz(x.ravel(), y.ravel(), f, s).reshape(x.shape)    # noqa: E731
    flat = np.exp(-(np.clip(np.abs(y - 0.7) - 1.9, 0, None) / 0.7) ** 2) * 1.0
    z = 0.030 * (1 - (a / RW) ** 2) + 0.016 * nz(0.8, 1) + 0.006 * nz(4.0, 2)
    z -= (1 - flat) * 0.105 * np.exp(-((a - 0.78) / 0.20) ** 2) * np.clip(0.50 + 1.1 * nz(0.23, 5), 0.0, 1.1)
    z -= (1 - flat) * 0.120 * np.clip(nz(0.55, 9) + 0.02, 0, 1) * np.clip(1.5 - a, 0, 1)
    z += 0.05 * np.exp(-((a - 1.62) / 0.16) ** 2)
    z -= 0.62 * np.clip((a - 1.78) / 0.62, 0, 1) ** 1.2
    if prints:
        k = sole(x, y)
        z -= prints * (0.105 * np.clip(k + 0.05, 0, 1) ** 0.55) * (a < 1.7)
        z += prints * 0.034 * np.exp(-((k + 0.28) / 0.22) ** 2)
    return z


def g1(x, y):
    return float(ground(np.array([x]), np.array([y]))[0])


class Road:
    """Everything that stands still out there. set(on, t, cam, lamps, vend, prints, rain, e)."""

    def __init__(self, m, rng):
        self.m, r = m, H.empty("tb_road")
        self.root = r
        sc = bpy.context.scene
        xs = np.unique(np.concatenate([np.arange(-3.0, -1.72, 0.09), np.arange(-1.72, 1.7201, 0.030), np.arange(1.72, 3.0, 0.09)]).round(4))
        ys = np.unique(np.concatenate([np.arange(-44, -12, 0.5), np.arange(-12, -2.6, 0.10), np.arange(-2.6, 3.4, 0.028), np.arange(3.4, 24, 0.12), np.arange(24, 190, 1.0)]).round(4))
        self.X, self.Y = np.meshgrid(xs, ys)
        Z = ground(self.X, self.Y)
        ny, nx = Z.shape
        me = bpy.data.meshes.new("tb_ground")
        idx = (np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1]).ravel()
        me.from_pydata(np.stack([self.X, self.Y, Z], 2).reshape(-1, 3).tolist(), [], np.stack([idx, idx + 1, idx + nx + 1, idx + nx], 1).tolist())
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        o = self.g = bpy.data.objects.new("tb_ground", me)
        o.parent = r
        sc.collection.objects.link(o)
        me.materials.append(m["tb_soil"])
        at = me.attributes.new("road", "FLOAT", "POINT")
        a = np.abs(self.X)
        edge = 1.52 + 0.12 * V.nz(self.X.ravel(), self.Y.ravel(), 1.3, 4).reshape(a.shape)
        mid = np.clip((0.26 + 0.10 * V.nz(self.X.ravel(), self.Y.ravel(), 1.1, 6).reshape(a.shape) - a) / 0.10, 0, 1) * np.clip((np.abs(self.Y - 0.6) - 2.2) / 0.8, 0, 1)
        at.data.foreach_set("value", (np.clip((edge - a) / 0.12, 0, 1) * (1 - 0.85 * mid)).astype(np.float32).ravel())
        self.dent = 0.0
        self.pud = Q.plane("tb_puds", -1.74, 1.74, -44, 190, PUD, m["tb_pud"], 1, 1, r)
        self.fld = [Q.plane("tb_field", *q, -44, 230, PADDY, m["tb_fld"], 1, 1, r) for q in ((-130, -2.0), (2.0, 130))]
        # grass: along both edges, a strip in the middle
        tf = D.tuft(rng, m["tb_grass"], 16, 0.13, 0.55)
        sp = []
        for _ in range(5200):
            y = rng.uniform(-14, 40) if rng.random() < 0.8 else rng.uniform(40, 110)
            if rng.random() < 0.80:
                x = rng.choice((-1, 1)) * rng.uniform(1.52, 2.32)
            else:
                x = rng.gauss(0, 0.12)
                if -1.9 < y < 3.0:
                    continue
            if x < 0 and math.hypot(x - STONE.x, y - STONE.y) < 0.26:
                continue
            sp.append((x, y, g1(x, y) - 0.01, rng.uniform(0.6, 1.5) * (1 if abs(x) > 1 else 0.7), rng.uniform(0, 2 * PI)))
        W.scatter("tb_tufts", tf, sp)
        # the young rice, in rows
        rc = D.tuft(rng, m["tb_rice"], 9, 0.30, 0.42)
        near, far = [], []
        for s in (-1, 1):
            for i in range(40):
                for j in range(int(66 / 0.30)):
                    near.append((s * (2.62 + 0.30 * i) + rng.uniform(-0.03, 0.03), -14 + 0.30 * j + rng.uniform(-0.03, 0.03), PADDY - 0.015, rng.uniform(0.75, 1.2), rng.uniform(0, 6.28)))
            for i in range(70):
                for j in range(130):
                    x, y = 14.8 + 0.62 * i, -14 + 1.0 * j
                    far.append((s * x + rng.uniform(-0.1, 0.1), y + rng.uniform(-0.2, 0.2), PADDY - 0.01, rng.uniform(0.9, 1.4), rng.uniform(0, 6.28)))
            for i in range(20):
                for j in range(150):
                    far.append((s * (2.7 + 0.6 * i), 52.2 + 0.7 * j, PADDY - 0.01, rng.uniform(0.9, 1.3), rng.uniform(0, 6.28)))
        W.scatter("tb_ricen", rc, near), W.scatter("tb_ricef", rc, far)
        # banks between the fields
        for y in (-22, 24, 60, 100, 150):
            for s in (-1, 1):
                D.loft("tb_bank", [[(x, y + dy, z) for dy, z in ((-0.55, PADDY - 0.1), (-0.30, -0.10), (0.30, -0.10), (0.55, PADDY - 0.1))] for x in (s * 2.2, s * 130)], m["tb_grass"], r, cap=False, closed=False)
        self._poles(m, r, sc)
        self._vending(m, r, sc)
        self._far(m, r, rng)
        stone = D.merged("tb_flat", D.rock_mesh(rng, m["tb_stone"], 0.35), [(STONE.x, STONE.y, 0.01, 0.17, 0.4, 0.0)])
        n_ = [v.co.copy() for v in stone.data.vertices]
        self.rest = max(v.z for v in n_ if math.hypot(v.x - STONE.x, v.y - STONE.y) < 0.07) - 0.012
        for v in stone.data.vertices:                            # a flat top
            v.co.z = min(v.co.z, self.rest)
        stone.parent = r
        self.stone = stone
        q = V.grid("tb_dish", 20, 5, lambda u, v: (STONE.x - 0.13 + 0.26 * u + 0 * v, STONE.y + (v - 0.5) * 0.115 * np.sin(PI * np.clip(u * 0.94 + 0.03, 0, 1)) ** 0.6, self.rest + 0.004 + 0.014 * np.abs(u - 0.5) ** 2 * 4 + 0.008 * np.abs(v - 0.5) ** 2 * 4), m["tb_leaf"])
        q.modifiers.new("t", "SOLIDIFY").thickness = 0.0015
        q.parent = r
        self.leaf = q

    def _poles(self, m, r, sc):
        self.lamps, tops = [], []
        for y in POLES:
            z = -0.45
            lathe("tb_polec", [(0.150, z), (0.128, 3.0), (0.098, 7.4), (0.0, 7.42)], m["tb_pole"], r, (PX, y, 0), 26)
            top = []
            for h, w in ((7.05, 1.60), (6.50, 1.30)):
                bx("tb_arm", (PX - 0.05, y + 0.12, h), (w, 0.07, 0.08), m["tb_iron"], r, 0.006)
                for u in (-0.44, 0.0, 0.44) if h > 7 else (-0.44, 0.44):
                    p = V3((PX - 0.05 + u * w, y + 0.12, h + 0.10))
                    lathe("tb_insul", [(0.028, -0.055), (0.044, -0.02), (0.028, 0.0), (0.042, 0.02), (0.016, 0.05)], m["tb_ins"], r, p, 12)
                    top.append(p + V3((0, 0, 0.055)))
            tops.append(top)
            D.tube("tb_larm", [V3((PX - 0.10, y, LZ - 0.32)), V3((PX - 0.40, y, LZ + 0.06)), V3((LX + 0.28, y, LZ + 0.20)), V3((LX, y, LZ + 0.15))], 0.021, m["tb_iron"], r)
            lathe("tb_shade", [(0.235, -0.012), (0.240, 0.0), (0.205, 0.040), (0.110, 0.095), (0.058, 0.115), (0.048, 0.175), (0.0, 0.180)], m["tb_enam"], r, (LX, y, LZ), 36, False)
            mt, em = V.emit("tb_bulb%d" % len(self.lamps), (1.0, 0.55, 0.20), 10.0)
            lathe("tb_bulb", [(0.072 * S(PI * j / 14), -0.02 - 0.072 * C(PI * j / 14)) for j in range(15)], mt, r, (LX, y, LZ), 20, False)
            li = bpy.data.lights.new("tb_lampl", "SPOT")
            li.spot_size, li.spot_blend, li.shadow_soft_size, li.color = math.radians(150), 0.6, 0.07, (1.0, 0.56, 0.22)
            lo = bpy.data.objects.new("tb_lampl", li)
            lo.location, lo.parent = (LX, y, LZ - 0.10), r
            sc.collection.objects.link(lo)
            self.lamps.append((em, li, HU.halo("tb_lh%d" % len(self.lamps), (1.0, 0.55, 0.20)), V3((LX, y, LZ - 0.04))))
        for a, b in zip(tops, tops[1:]):
            for p, q in zip(a, b):
                D.tube("tb_wires", [p.lerp(q, k / 12) - V3((0, 0, 0.55 * 4 * (k / 12) * (1 - k / 12))) for k in range(13)], 0.009, m["tb_wire"], r)

    def _vending(self, m, r, sc):
        x, y = VEND
        e = H.empty("tb_vendr", r, (x, y, 0.02))
        e.rotation_euler.z = 0.42                                # it looks at us and at the road
        bx("tb_vpad", (0, 0.05, -0.22), (1.35, 1.05, 0.46), m["tb_conc"], e, 0.01)
        bx("tb_vbody", (0, 0, 0.94), (0.96, 0.66, 1.80), m["tb_vend"], e, 0.03)
        bx("tb_vglass", (0, -0.330, 1.34), (0.82, 0.010, 0.78), m["tb_vlit"], e, 0.004)
        cols = [Q.gloss(D.mat("tb_c%d" % i, c, 0.3), 0.25, 0.6) for i, c in enumerate(((0.52, 0.03, 0.02), (0.05, 0.22, 0.42), (0.10, 0.34, 0.08), (0.62, 0.40, 0.04), (0.45, 0.44, 0.42)))]
        for i in range(3):
            for j in range(6):
                cx, cz = -0.32 + 0.128 * j, 1.57 - 0.245 * i
                lathe("tb_can_", [(0.024, -0.070), (0.033, -0.062), (0.033, 0.056), (0.026, 0.066)], cols[(i * 2 + j * 3 + i * j) % 5], e, (cx, -0.352, cz), 18)
                bx("tb_vbtn", (cx, -0.342, cz - 0.105), (0.052, 0.014, 0.018), m["tb_vend"], e, 0.003)
        bx("tb_vlow", (0, -0.334, 0.58), (0.84, 0.010, 0.44), m["tb_vred"], e, 0.006), bx("tb_vtake", (-0.12, -0.342, 0.30), (0.46, 0.012, 0.14), m["tb_wire"], e, 0.006), bx("tb_vcoin", (0.32, -0.342, 0.66), (0.08, 0.012, 0.16), m["tb_iron"], e, 0.004)
        li = self.vl = bpy.data.lights.new("tb_vl", "AREA")
        li.shape, li.size, li.size_y, li.color = "RECTANGLE", 0.8, 0.75, (0.72, 0.92, 1.0)
        o = bpy.data.objects.new("tb_vl", li)
        o.parent, o.visible_camera = e, False
        o.location, o.rotation_euler = (0, -0.42, 1.34), (PI / 2, 0, 0)
        sc.collection.objects.link(o)
        self.vh = HU.halo("tb_vh", (0.62, 0.88, 1.0))
        self.vat = V3((x + 0.16, y - 0.36, 1.35))

    def _far(self, m, r, rng):
        for k, (y, h, sd) in enumerate(((330, 34, 1), (420, 62, 2), (520, 96, 3))):
            pts = []
            for i in range(161):
                x = -460 + 920 * i / 160
                z = h * (0.55 + 0.45 * float(V.nz(np.array([x * 0.011]), np.array([sd * 9.0]), 1.0, sd)[0]) + 0.10 * float(V.nz(np.array([x * 0.05]), np.array([sd * 5.0]), 1.0, sd + 4)[0]))
                pts.append((x, z))
            D.loft("tb_hills", [[(x, y, -8) for x, z in pts], [(x, y + 14, z * 0.72) for x, z in pts], [(x, y + 26, z) for x, z in pts]], m["tb_hill"], r, cap=False, closed=False)
        D.loft("tb_hillb", [[(-300 + 600 * i / 80, y, z if z < 0 else z * (14 + 9 * S(i * 0.21) + 5 * S(i * 0.53 + 1))) for i in range(81)] for y, z in ((-200, -8), (-212, 0.7), (-225, 1.0))], m["tb_hill"], r, cap=False, closed=False)
        self.homes = []
        for x, y, w, a in ((-30, 118, 9, 0.2), (-46, 128, 11, -0.1), (-19, 136, 8, 0.1), (24, 126, 10, -0.2), (41, 121, 9, 0.15), (58, 140, 12, 0.0), (-70, 145, 11, 0.1), (9, 158, 9, 0.0)):
            e = H.empty("tb_home", r, (x, y, -0.2))
            e.rotation_euler.z = a
            bx("tb_hwall", (0, 0, 1.4), (w, 6, 2.8), m["tb_house"], e, 0.0)
            D.loft("tb_hroof", [[(-w * 0.62, -4, 2.7), (w * 0.62, -4, 2.7), (w * 0.62, 4, 2.7), (-w * 0.62, 4, 2.7)], [(-w * 0.34, -0.2, 5.0), (w * 0.34, -0.2, 5.0), (w * 0.34, 0.2, 5.0), (-w * 0.34, 0.2, 5.0)]], m["tb_tile"], e)
            for u in (-0.26, 0.08, 0.30)[: 2 + (int(abs(x)) % 2)]:
                bx("tb_hwin", (u * w, -3.02, 1.35), (1.3, 0.06, 1.0), m["tb_warm"], e, 0.0)
        mt = D.mat("tb_trees", (0.022, 0.040, 0.026), 1.0, (0.012, 0.024, 0.018), 0.8, 0.6)
        self.trees = D.merged("tb_grove", D.rock_mesh(rng, mt, 0.1), [(x, y, 2.0 + 1.5 * k, 3.2 + 1.6 * k, 1.7 * x, 0.1) for k, (x, y) in enumerate(((-37, 123), (-25, 124)))] + [(rng.uniform(-90, 90), rng.uniform(142, 175), 2.2, rng.uniform(2.6, 5.2), rng.uniform(0, 6), 0.1) for _ in range(46)])
        self.trees.parent = r

    def set(self, on, t=0.0, cam=None, lamps=(1,) * 7, vend=1.0, prints=0.0, rings=1.0, e=260.0, glow=0.5, homes=1.0, leaf=False):
        self.root.location.z = 0 if on else -900
        for o in bpy.data.objects:
            if o.name.startswith(("tb_tufts", "tb_rice")) and not o.name.endswith("_one"):
                o.location.z = 0 if on else -900
        for (em, li, halo, at), k in zip(self.lamps, lamps):
            k = k if on else 0.0
            em.inputs["Emission Strength"].default_value, li.energy = 0.02 + 14 * k, e * k
            halo(at if on else V3((0, 0, -300)), cam or V3((0, -5, 1)), 1.0, glow * k)
        k = vend if on else 0.0
        self.m["tb_vk"].inputs["Emission Strength"].default_value, self.vl.energy = 0.02 + 1.7 * k, 26 * k
        self.vh(self.vat if on else V3((0, 0, -300)), cam or V3((0, -5, 1)), 1.5, 0.30 * k)
        self.m["tb_warmk"].inputs["Emission Strength"].default_value = 0.01 + 3.0 * homes
        self.m["tb_pudw"].default_value = self.m["tb_fldw"].default_value = t
        self.m["tb_pudk"].default_value, self.m["tb_fldk"].default_value = 0.6 * rings, 0.8 * rings
        if on and prints != self.dent:
            self.dent = prints
            co = np.stack([self.X, self.Y, ground(self.X, self.Y, prints)], 2)
            self.g.data.vertices.foreach_set("co", co.astype(np.float32).ravel())
            self.g.data.update()
        self.leaf.hide_render = self.leaf.hide_viewport = not leaf


# ---------------------------------------------------------------- the one who stands there
class Bits:
    """Small lights that always face the camera: drops. set(P (k <= n), lit, size, cam)."""

    def __init__(self, name, n, m):
        self.n = n
        self.o = E.solid(name, np.zeros((4 * n, 3)) + (0, 0, -300), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], m, None, False)
        self.at = self.o.data.attributes.new("lit", "FLOAT", "POINT")
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False
        self.o.hide_render = True

    def set(self, P=None, lit=None, size=0.006, cam=None, long=1.0):
        self.o.hide_render = self.o.hide_viewport = P is None or not len(P)
        if self.o.hide_render:
            return
        P = np.asarray(P, float)[: self.n]
        k = len(P)
        v = P - np.array(cam)
        r = np.linalg.norm(v, axis=1)[:, None]
        a = np.cross(v / r, (0, 0, 1.0))
        a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9
        b = np.cross(a, v / r)
        s = np.clip(np.broadcast_to(np.asarray(size, float), (k,))[:, None], 0.0010 * r, 0.0034 * r)     # never big near the lens
        co = np.zeros((self.n, 4, 3)) + (0, 0, -300)
        co[:k] = np.stack([P - a * s, P - b * s * long, P + a * s, P + b * s * long], 1)
        self.o.data.vertices.foreach_set("co", co.reshape(-1, 3).astype(np.float32).ravel())
        L = np.zeros(self.n)
        L[:k] = (np.ones(k) if lit is None else np.broadcast_to(lit, (k,))) * np.clip((r[:, 0] - 0.12) / 0.25, 0, 1)
        self.at.data.foreach_set("value", np.repeat(L, 4).astype(np.float32))
        self.o.data.update()


def hop(t, a, high=0.34, long=0.42):
    """It jumps at the time a: how high it is now."""
    u = (t - a) / long
    return high * 4 * u * (1 - u) if 0 < u < 1 else 0.0


class Wall:
    """set(t, cam, y=its front, k=how wet (visible) it is, up=, feet=((y, z) left, right), lean=radians it bends back over us, eyes=0..1, shake=metres,
    knocks=[(x, z, seconds since)], fall=seconds since it went, x=(from, to) that is wet)."""

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("tb_wall")
        xs = np.unique(np.concatenate([np.linspace(-60, -8, 40), np.linspace(-8, -2.4, 40), np.linspace(-2.4, 2.4, 110), np.linspace(2.4, 8, 40), np.linspace(8, 60, 40)]).round(4))
        prof = np.array([(0.16, 0.50), (0.05, 0.62), (-0.02, 0.85), (-0.035, 1.25), (-0.01, 1.80), (0.05, 2.35), (0.15, 2.80), (0.32, 3.12), (0.55, 3.28), (0.80, 3.24), (1.02, 3.02), (1.14, 2.65), (1.18, 2.20), (1.17, 1.70)])
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(prof, axis=0).T))])
        s = np.linspace(0, d[-1], 78)
        py, pz = np.interp(s, d, prof[:, 0]), np.interp(s, d, prof[:, 1])
        for _ in range(3):
            py[1:-1], pz[1:-1] = (py[:-2] + 2 * py[1:-1] + py[2:]) / 4, (pz[:-2] + 2 * pz[1:-1] + pz[2:]) / 4
        X, Y_ = np.meshgrid(xs, py)
        _, Z_ = np.meshgrid(xs, pz)
        one = lambda f, sd: V.nz(xs * f, np.full(len(xs), sd * 7.0), 1.0, sd)    # noqa: E731
        high = 1 + 0.050 * one(0.55, 1) + 0.030 * one(1.7, 2) - 0.05 * np.clip((np.abs(xs) - 3) / 12, 0, 1)
        deep = 0.045 * one(0.9, 3) * np.clip((np.abs(xs) - 0.9) / 1.2, 0, 1)
        k = np.clip((Z_ - 0.9) / 2.4, 0, 1)
        Z = Z_ * (1 + (high[None] - 1) * k)
        off = ease_(np.abs(xs), 1.40, 1.95)[None]               # beside the road it goes down into the water
        Z = np.where(s[:, None] < 0.8, Z - off * (0.95 * np.clip(1 - s[:, None] / 0.8, 0, 1)), Z)
        Z += 0.05 * np.cos(X * 4.1) * np.clip(1 - s[:, None] / 0.35, 0, 1) * (1 - off)
        self.P = np.stack([X, Y_ + deep[None] * np.sin(PI * np.clip(Z / 3.3, 0, 1)), Z], 2)
        ny, nx = X.shape
        self.S_ = np.broadcast_to(s[:, None], X.shape)
        self.tr_ = int(np.argmax(pz))
        top = float(s[self.tr_])
        self.eye_s = top + 0.72                                 # on the far side of its top: how far along the skin its eyes are
        idx = (np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1]).ravel()
        self.o = E.solid("tb_body", self.P.reshape(-1, 3), np.stack([idx, idx + 1, idx + nx + 1, idx + nx], 1).tolist(), m["tb_film"], r, True)
        fl = self.o.data.attributes.new("flow", "FLOAT_VECTOR", "POINT")
        fl.data.foreach_set("vector", np.stack([X, np.abs(self.S_ - top), np.where(self.S_ > top, 4.0, 1.0)], 2).astype(np.float32).ravel())
        self.wa = self.o.data.attributes.new("wet", "FLOAT", "POINT")
        # it is seen best near the road and gets lost over the fields
        self.w0 = np.clip(1 - (np.abs(X) - 9) / 46, 0.16, 1) * np.clip(self.S_ / 0.10, 0, 1) * np.where(self.S_ > top, np.clip(1 - (self.S_ - top) / 1.5, 0, 1) * 0.6, 1)
        self.top, self.s_top = self.P[self.tr_], top
        self.legs = []
        for i, sg in enumerate((-1, 1)):
            e = H.empty("tb_leg%d" % i, r)
            o = self._foot(sg)
            o.parent = e
            self.legs.append((e, o))
        self.spray, self.kn = Bits("tb_spray", 900, m["tb_drop"]), Bits("tb_knock", 420, m["tb_drop"])
        q = np.random.default_rng(3)
        self.r = q.random((900, 6))
        self.r2 = q.random((420, 5))
        for o in self.objs():
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        self.set()

    def _foot(self, sg):
        import bmesh
        bm = bmesh.new()

        def ball(at, rad, seg=20):
            q = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1.0)
            bmesh.ops.transform(bm, matrix=tr(at) @ Matrix.Diagonal((*rad, 1)), verts=q["verts"])
        for fx, fy, rx, ry, rz in FOOT:
            ball((sg * fx, fy, rz * 0.86), (rx, ry, rz))
        for z, w, d, y in ((0.30, 0.185, 0.225, 0.08), (0.44, 0.185, 0.215, 0.10), (0.58, 0.225, 0.240, 0.14), (0.74, 0.262, 0.275, 0.20), (0.92, 0.275, 0.300, 0.26), (0.24, 0.21, 0.26, 0.10)):
            ball((0, y, z), (w, d, 0.16))
        for s_ in (-1, 1):                                       # the ankle bones
            ball((s_ * 0.165, 0.10, 0.300), (0.062, 0.070, 0.066), 14)
        ball((0, 0.40, 0.25), (0.165, 0.32, 0.115))              # the back of the foot
        me = bpy.data.meshes.new("tb_foot")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new("tb_footb", me)
        bpy.context.scene.collection.objects.link(o)
        a, b = o.modifiers.new("r", "REMESH"), o.modifiers.new("s", "SMOOTH")
        a.mode, a.voxel_size, b.factor, b.iterations = "VOXEL", 0.020, 0.5, 6
        bpy.context.view_layer.update()
        me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        o = bpy.data.objects.new("tb_foot", me2)
        bpy.context.scene.collection.objects.link(o)
        me2.materials.clear(), me2.materials.append(self.m["tb_film"])
        me2.polygons.foreach_set("use_smooth", np.ones(len(me2.polygons), bool))
        n = len(me2.vertices)
        P = np.empty(n * 3, np.float32)
        me2.vertices.foreach_get("co", P)
        P = P.reshape(-1, 3)
        P[:, 2] = np.maximum(P[:, 2], 0.004)
        me2.vertices.foreach_set("co", P.ravel())
        ang = np.arctan2(P[:, 0], -(P[:, 1] - 0.12))
        k = np.clip((P[:, 1] - 0.25) / 0.2, 0, 1)
        u, v = ang * 0.24 * (1 - k) + P[:, 0] * k, (1.0 - P[:, 2]) + k * P[:, 1] * 0.5
        at = me2.attributes.new("flow", "FLOAT_VECTOR", "POINT")
        at.data.foreach_set("vector", np.stack([u + 3.3 * sg, v, np.full(n, 11.0 + sg)], 1).astype(np.float32).ravel())
        w = me2.attributes.new("wet", "FLOAT", "POINT")
        w.data.foreach_set("value", (np.clip((0.98 - P[:, 2]) / 0.30, 0, 1)).astype(np.float32))
        self.fw = (np.clip((0.98 - P[:, 2]) / 0.30, 0, 1)).astype(np.float32)
        return o

    def objs(self):
        return [self.o, self.spray.o, self.kn.o] + [o for _, o in self.legs]

    def hide(self):
        self.set()

    def set(self, t=0.0, cam=None, y=0.0, k=0.0, up=0.0, feet=((0, 0), (0, 0)), lean=0.0, eyes=0.0, shake=0.0, knocks=(), fall=None, bright=0.30, dim=0.55, rain=1.0, hold=None):
        on = cam is not None and k > 0
        for o in self.objs():
            o.hide_render = o.hide_viewport = not on
        if not on:
            return
        m = self.m
        cam = np.array(cam)
        m["tb_w"].default_value, m["tb_k"].default_value, m["tb_dim"].default_value = t * 1.0, bright, dim
        P = self.P.copy()
        X, Z0 = P[..., 0].copy(), P[..., 2].copy()
        wet = self.w0 * k
        if lean:                                                # then the far side of it is what we look at
            wet = np.maximum(wet, k * min(1.0, abs(lean)) * np.clip((self.S_ - self.s_top + 0.6) / 0.4, 0, 1) * np.clip(1 - (self.S_ - self.s_top - 1.1) / 0.5, 0, 1) * np.exp(-(X / 1.5) ** 4))
        if shake:
            P[..., 1] += shake * np.sin(61 * t + 5.0 * Z0 + 3.0 * X) * np.clip(1 - np.abs(X) / 12, 0.2, 1)
            P[..., 0] += 0.6 * shake * np.sin(53 * t + 7.0 * Z0)
        if lean:                                                # it bends over backwards like a wave, until its face hangs before ours, upside down
            z1, n_ = 1.45, 28
            side = np.exp(-(np.abs(X) / 1.35) ** 3)
            q = np.clip((Z0 - z1) / 1.85, 0, 1.05)
            cy, cz, th = np.zeros_like(X), np.zeros_like(X), np.zeros_like(X)
            for i in range(n_):                                 # along its back, step by step
                h = (i + 0.5) / n_
                a = lean * side * min(1.0, h * 1.25) ** 0.9
                d = np.clip(q - i / n_, 0, 1 / n_) * 1.85
                cy, cz = cy - np.sin(a) * d, cz + np.cos(a) * d
                th = np.where(q > i / n_, a, th)
            bent = np.clip((Z0 - z1) / 0.25, 0, 1)
            thin = 1 - 0.62 * side * min(1.0, lean / 1.5) * bent
            dy = (P[..., 1] - 0.02) * thin
            by, bz = 0.02 + cy + dy * np.cos(th), z1 + cz + dy * np.sin(th)
            P[..., 1], P[..., 2] = np.where(Z0 > z1, by, P[..., 1]), np.where(Z0 > z1, bz, P[..., 2])
        if eyes:
            for s in (-1, 1):
                r = np.hypot((X - s * 0.29) / 0.150, (self.S_ - self.eye_s) / 0.150)
                if s < 0:                                       # the water closes over its face, but not over its eyes
                    wet = np.maximum(wet, eyes * 1.0 + eyes * 0.9 * np.exp(-(np.hypot(X / 0.95, (self.S_ - self.eye_s) / 0.75)) ** 4) * (self.S_ > self.s_top - 0.05))
                wet = wet * (1 - eyes * np.clip((1.04 - r) / 0.10, 0, 1)) + eyes * 0.6 * np.exp(-((r - 1.14) / 0.09) ** 2)
        for kx, kz, dt in knocks:
            if 0 <= dt < 0.9:
                r = np.hypot(X - kx, Z0 - kz)
                R = 0.06 + 1.5 * dt
                f = math.exp(-3.2 * dt)
                front = self.S_ < self.s_top
                wet = wet * (1 - front * f * np.clip((R - r) / 0.05 + 0.5, 0, 1) * 0.9) + front * 1.3 * f * np.exp(-((r - R) / (0.030 + 0.05 * dt)) ** 2)
                P[..., 1] -= front * 0.050 * f * np.exp(-((r - R) / 0.07) ** 2)
        P[..., 2] += up
        P[..., 1] += y
        if fall is not None and fall > 0:
            P[..., 2] = np.maximum(P[..., 2] - 5.6 * fall * fall, 0.01)
            wet = wet * np.clip(P[..., 2] / 0.10, 0, 1) * max(0.0, 1 - fall / 0.95)
        self.o.data.vertices.foreach_set("co", P.reshape(-1, 3).astype(np.float32).ravel())
        self.wa.data.foreach_set("value", wet.astype(np.float32).ravel())
        self.o.data.update()
        for (e, o), sg, (fy, fz) in zip(self.legs, (-1, 1), feet):
            drop = 5.6 * fall * fall if fall else 0.0
            e.location = (sg * FX_ + (0.3 * shake * S(57 * t + sg)), y + fy, up + fz - min(drop, 1.1))
            o.data.attributes["wet"].data.foreach_set("value", self.fw * k * 1.55 * (max(0.0, 1 - fall / 0.4) if fall else 1.0))
            o.data.update()
        # drops that burst on its top edge and fall from its hem
        n, r = 900, self.r
        life = 0.30 + 0.22 * r[:, 0]
        c = t / life + r[:, 1] * 7
        cyc, tau = np.floor(c), (c - np.floor(c)) * life
        h = lambda j: np.modf(np.abs(np.sin(cyc * 12.9898 + r[:, j] * 78.233) * 43758.5453))[0]    # noqa: E731
        T_ = self.top
        px = np.where(r[:, 5] < 0.72, (h(2) - 0.5) * 9.0, (h(2) - 0.5) * 40.0)
        ti = np.clip(np.searchsorted(T_[:, 0], px), 0, len(T_) - 1)
        j = np.clip((h(3) * 18).astype(int) + self.tr_ - 11, 0, P.shape[0] - 1)
        base = P[j, ti]
        a, v = 2 * PI * h(4), 0.55 + 0.9 * h(5)
        Q_ = np.stack([base[:, 0] + v * 0.5 * np.cos(a) * tau, base[:, 1] + v * 0.5 * np.sin(a) * tau, base[:, 2] + v * 1.5 * tau - 4.9 * tau * tau], 1)
        lit = rain * k * 0.75 * (1 - tau / life) * np.clip(1 - np.abs(px) / 24, 0.15, 1)
        if fall:
            lit = lit * max(0.0, 1 - fall / 0.15)
        self.spray.set(Q_, lit, 0.0050 + 0.0035 * r[:, 2], cam)
        # the ones a knock throws off
        K_, L_ = [], []
        for i, (kx, kz, dt) in enumerate(list(knocks)[:5]):
            if 0 < dt < 0.65:
                r2 = self.r2[i * 84: i * 84 + 84]
                a, v = 2 * PI * r2[:, 0], 0.7 + 1.5 * r2[:, 1]
                R0 = 0.05 + 0.20 * r2[:, 2]
                K_.append(np.stack([kx + np.cos(a) * (R0 + v * 0.55 * dt), y - 0.05 - (0.9 + 1.1 * r2[:, 3]) * dt, kz + up + np.sin(a) * (R0 + v * 0.55 * dt) + 0.5 * dt - 4.9 * dt * dt], 1))
                L_.append(np.full(84, k * 1.1 * (1 - dt / 0.65)))
        self.kn.set(np.concatenate(K_) if K_ else None, np.concatenate(L_) if L_ else None, 0.0060, cam)



def ease_(x, a, b):
    u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


class Other:
    """What came down the road behind the lamps: taller than a door, thin, bent like a wet rope; no face. Two long pale palms."""

    def __init__(self, m):
        r = self.root = H.empty("tb_oth")
        rows = []
        for u in np.concatenate([np.linspace(0, 0.90, 56)[:-1], 0.90 + 0.10 * np.sin(np.linspace(0, 1, 26) * PI / 2)]):
            u = float(u)
            z = 3.05 * u
            w = float(np.interp(u, (0, 0.10, 0.45, 0.70, 0.80, 0.855, 0.885, 0.915, 0.945, 0.970, 0.986, 0.995, 1.0), (0.24, 0.19, 0.135, 0.205, 0.215, 0.066, 0.082, 0.102, 0.112, 0.101, 0.076, 0.046, 0.004)))
            d = w * 0.72
            y0 = -0.42 * u ** 3 + 0.10 * S(PI * u)
            rows.append([(C(a) * w * (1 + 0.16 * S(5 * a + 4 * u) * (1 - u)), y0 + S(a) * d * (1 + 0.16 * C(6 * a) * (1 - u)), z - (0.30 * max(0, u - 0.86) if u > 0.86 else 0)) for a in [2 * PI * i / 44 for i in range(44)]])
        self.o = D.loft("tb_otho", rows, m["tb_other"], r)
        self.arms = []
        for s in (-1, 1):
            q = D.tube("tb_otha", [V3((s * 0.18, -0.12, 2.38)), V3((s * 0.30, -0.16, 1.9)), V3((s * 0.27, -0.22, 1.35)), V3((s * 0.24, -0.34, 0.86))], 0.040, m["tb_other"], r)
            self.arms.append(q)
        self.hands = [B.Hand("tb_oh%d" % s, m["tb_palm"], m["tb_pnail"], s, 1.95, 1.50, 0.80, 1.06, 0.0) for s in (1, -1)]
        for h in self.hands:
            h.set((0.10, 0.06, 0.08, 0.12), 0.10)
            h.place()
        self.fore = [lathe("tb_ofa%d" % i, [(0.0, 0.030), (0.034, 0.020), (0.042, -0.05), (0.036, -0.35), (0.034, -0.80), (0.040, -1.0), (0.0, -1.01)], m["tb_palm"], None, (0, 0, 0), 24, False) for i in range(2)]
        self.hide()

    def objs(self):
        return [o for q in [self.root] + [h.root for h in self.hands] + self.fore for o in fam(q) if o.type != "EMPTY"]

    def hide(self):
        self.root.matrix_world = FAR
        for h in self.hands:
            h.place()
        for o in self.fore:
            o.matrix_world = FAR

    def pose(self, M=None, arms=True):
        self.root.matrix_world = M if M is not None else FAR
        show(self.arms, arms)

    def palm(self, i, at, turn=0.0, lift=0.0, to=None):
        """A palm flat against the far side of the wall at the point `at`; turn: fingers lean; lift 0..1: only the fingertips touch."""
        h = self.hands[i]
        F = V3((S(turn), 0.10 + 0.55 * lift, C(turn))).normalized()
        n = V3((0, -1, 0))
        n = (n - F * n.dot(F)).normalized()
        h.set((0.05 + 0.35 * lift, 0.03 + 0.30 * lift, 0.04 + 0.32 * lift, 0.08 + 0.36 * lift), 0.10)
        w = V3(at) - F * 0.20 - n * 0.050
        h.place(B.grip(w, F, n))
        o = self.fore[i]
        d = (V3(to if to is not None else (at[0] + (0.16 if i else -0.16), at[1] + 0.95, at[2] - 0.45)) - w).normalized()
        o.matrix_world = tr(w - d * 0.02) @ (-d).to_track_quat("Z", "Y").to_matrix().to_4x4()


# ---------------------------------------------------------------- us
class Brolly:
    """A child's red umbrella, eight ribs. set(M: +Z along the shaft, origin where the cloth meets it; wall: y it cannot pass)."""

    def __init__(self, m, name="tb_br", r=0.50):
        self.ob, self.base = [], []
        n, k = 96, 16
        P = []
        for j in range(k + 1):
            v = j / k
            for i in range(n):
                a = 2 * PI * i / n
                sag = abs(S(4 * a)) ** 0.8
                rr = r * v * (1 - 0.085 * sag * v ** 2)
                P.append((rr * C(a), rr * S(a), 0.004 - 0.215 * (v ** 2.1) * (r / 0.5) + 0.022 * sag * v))
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)]
        self._add(E.solid(name + "_cloth", np.array(P), F, m["tb_can"], None, True))
        for q in range(8):
            a = 2 * PI * q / 8
            pt = lambda v, dz=0.0: V3((r * v * C(a), r * v * S(a), 0.004 - 0.215 * v ** 2.1 * (r / 0.5) - 0.006 - dz))    # noqa: E731
            self._add(D.tube(name + "_rib", [pt(v / 9 * 1.02) for v in range(10)], 0.0021, m["tb_steel"], None))
            self._add(D.tube(name + "_str", [pt(0.52), V3((0.012 * C(a), 0.012 * S(a), -0.235))], 0.0019, m["tb_steel"], None))
        self._add(lathe(name + "_shaft", [(0.0, 0.075), (0.005, 0.070), (0.006, 0.012), (0.0065, -0.68)], m["tb_steel"], None, (0, 0, 0), 14))
        self._add(lathe(name + "_run", [(0.006, -0.215), (0.013, -0.220), (0.013, -0.250), (0.006, -0.255)], m["tb_wire"], None, (0, 0, 0), 16, False))
        self._add(D.tube(name + "_grip", [V3((0, 0, -0.66)), V3((0, 0, -0.76)), V3((0, 0.010, -0.800)), V3((0, 0.042, -0.822)), V3((0, 0.074, -0.800)), V3((0, 0.078, -0.770))], 0.0115, m["tb_red"], None))
        self.tips = np.array([(r * 1.02 * C(2 * PI * q / 8), r * 1.02 * S(2 * PI * q / 8), -0.225 * (r / 0.5)) for q in range(8)])
        self.dr = Bits(name + "_drip", 64, m["tb_drop"])
        self.set()

    def _add(self, o):
        if o.type == "CURVE":
            bpy.context.view_layer.update()
            me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            q = bpy.data.objects.new(o.name, me)
            if not me.materials:
                me.materials.append(o.data.materials[0])
            bpy.data.objects.remove(o)
            bpy.context.scene.collection.objects.link(q)
            o = q
        v = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.vertices.foreach_get("co", v)
        self.ob.append(o), self.base.append(v.reshape(-1, 3).astype(float))

    def objs(self):
        return self.ob

    def hide(self):
        self.set()

    def set(self, M=None, wall=None, t=0.0, cam=None, drip=1.0):
        show(self.ob, M is not None)
        if M is None:
            self.dr.set()
            return
        R, T_ = np.array(M.to_3x3()), np.array(M.translation)

        def bend(P):
            P = P @ R.T + T_
            if wall is not None:
                e = np.maximum(P[:, 1] - wall, 0)
                P[:, 1] -= e
                P[:, 2] += 0.55 * e * np.tanh((P[:, 2] - T_[2] + 0.12) / 0.09)
                P[:, 0] += 0.25 * e * np.tanh((P[:, 0] - T_[0]) / 0.10)
            return P
        for o, b in zip(self.ob, self.base):
            o.data.vertices.foreach_set("co", bend(b).astype(np.float32).ravel())
            o.data.update()
        if cam is not None and drip:
            tp = bend(self.tips)
            i = np.arange(26)
            life = 0.60
            u = np.modf(t / 1.15 * (0.7 + 0.6 * np.modf(i * 0.618)[0]) + np.modf(i * 0.7549 + (i // 8) * 0.4142)[0])[0] * 1.6 - 1.0    # it hangs, then it falls
            j = np.modf(np.stack([i * 0.5698, i * 0.3247], 1))[0] - 0.5
            P = tp[i % 8] + np.stack([0.030 * j[:, 0], 0.030 * j[:, 1], -4.9 * np.maximum(u, 0) ** 2 - 0.006], 1)
            self.dr.set(P, drip * 0.8 * (P[:, 2] > 0.01) * (u > -0.25), 0.0036, cam, 1.4 + 4.0 * np.maximum(u, 0)[:, None])
        else:
            self.dr.set()


class Bachi:
    """A drum stick, 38 cm; origin 9 cm from its lower end, along +Z."""

    def __init__(self, m, name):
        e = self.root = H.empty(name)
        lathe(name + "_b", [(0.0, -0.090), (0.0095, -0.088), (0.0112, -0.080), (0.0112, 0.270), (0.0100, 0.284), (0.0, 0.290)], m["tb_bachi"], e, (0, 0, 0), 24)
        self.set()

    def set(self, M=None):
        self.root.matrix_world = M if M is not None else FAR


def _kid(m, name, k, coat, rim, boot, style):
    """A child in a shiny raincoat with the hood up, rubber boots, black hair with a fringe."""
    real, mit = MC.VA.Head, MC.mitten
    mm = dict(m, olcoat=m[coat], olrim=m[rim], olboot=m[boot], juhand=m["tbhand"], junail=m["tbnail"], jujean=m["tb_jean"], juskin=m["tbskin"], juiris=m["tbiris"], curly=m["tbhair"])

    class He(real):
        def __init__(self, nm, q, par, hair, st, iris, curls=False):
            super().__init__(nm, q, par, hair, style, iris, False)
    MC.VA.Head, MC.mitten = He, (lambda *a, **q: None)
    try:
        p = MC.Hooded(mm, name, True, k)
    finally:
        MC.VA.Head, MC.mitten = real, mit
    for o in fam(p.mask):
        o.hide_render = True
    p.mask = None
    for o in list(fam(p.h.root)):                                # what would come through the hood behind
        if "_plait" in o.name or "_tie" in o.name:
            if o.type == "CURVE":
                o.data.splines.clear()
            elif o.type == "MESH":
                o.data = bpy.data.meshes.new("tb_none")
        elif o in p.h.hair and o.type == "MESH":
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[q for q in bm.faces if q.calc_center_median().y > 0.012], context="FACES")
            bm.to_mesh(o.data)
            bm.free()
    return p


def mio(m):
    return _kid(m, "mio", 0.60, "tb_yel", "tb_yelr", "tb_red", "girl")


class Ich:
    """Me: the same in dark blue, a head taller; two sticks look out of the bag on my back."""

    def __init__(self, m):
        p = self.p = _kid(m, "ich", 0.78, "tb_navy", "tb_navyr", "tb_grn", "boy")
        r = p.g.root
        q = D.loft("ich_bag", [[(0.02 + C(a) * w, 0.208 + S(a) * w * 0.62, z) for a in [2 * PI * i / 24 for i in range(24)]] for z, w in ((0.80, 0.02), (0.81, 0.095), (0.95, 0.118), (1.12, 0.112), (1.20, 0.080), (1.22, 0.074))], m["tb_plank"], r)
        for i, x in enumerate((-0.022, 0.050)):
            o = lathe("ich_stk", [(0.0113, -0.10), (0.0113, 0.20), (0.010, 0.213), (0.0, 0.218)], m["tb_bachi"], r, (0, 0, 0), 18)
            o.matrix_local = tr((x, 0.208, 1.22)) @ rot(0.10 if i else -0.16, 4, "Y") @ rot(-0.10, 4, "X")
        self.bag = q
        self.k = p.k

    def __getattr__(self, n):
        return getattr(self.__dict__["p"], n)


def myarm(m, name="my_", s=1, key="tb_navy", band="tb_navyr"):
    return WD.Sleeve(name, dict(m, boyskin=m["tbhand"], nnail=m["tbnail"], pyj=m[key], pyja=m[key], band_=m[band]), s)


class Splash:
    """Where the rain hits the road and the water: small crowns that come and go. set(t, cam, box=((x0, x1), (y0, y1)), k)."""

    def __init__(self, m, n=700):
        self.n, self.b = n, Bits("tb_spl", n * 3, m["tb_drop"])
        self.r = np.random.default_rng(11).random((n, 5))

    def set(self, t=0.0, cam=None, box=((-1.7, 1.7), (-3, 9)), k=0.5):
        if cam is None:
            self.b.set()
            return
        r, life = self.r, 0.16 + 0.10 * self.r[:, 0]
        c = t / life * 0.8 + 9 * r[:, 1]
        cyc, u = np.floor(c), c - np.floor(c)
        h = lambda j: np.modf(np.abs(np.sin(cyc * 12.9898 + r[:, j] * 78.233 + j) * 43758.5453))[0]    # noqa: E731
        x, y = box[0][0] + (box[0][1] - box[0][0]) * h(2), box[1][0] + (box[1][1] - box[1][0]) * h(3) ** 1.3
        z = np.where(np.abs(x) < 1.75, np.maximum(ground(x, y), PUD), PADDY)
        a0 = 2 * PI * h(4)
        P, Lt = [], []
        for q in range(3):
            a = a0 + 2 * PI * q / 3
            P.append(np.stack([x + np.cos(a) * 0.030 * u, y + np.sin(a) * 0.030 * u, z + 0.004 + 0.055 * 4 * u * (1 - u) * (0.6 + 0.5 * r[:, q])], 1))
            Lt.append(k * (1 - u) * np.ones(self.n))
        self.b.set(np.concatenate(P), np.concatenate(Lt), 0.0032, cam)


class Burst:
    """Water thrown up all round when something heavy comes down. set(t, cam, [(x, y, z, seconds since, size)])."""

    def __init__(self, m, n=1200):
        self.b, self.r = Bits("tb_burst", n, m["tb_drop"]), np.random.default_rng(5).random((n, 5))

    def set(self, cam=None, places=()):
        P, Lt, i = [], [], 0
        for x, y, z, dt, big in places:
            if not 0 < dt < 0.8:
                continue
            r = self.r[i: i + 300]
            i += 300
            a, v = 2 * PI * r[:, 0], (1.2 + 2.0 * r[:, 1]) * big
            q = 0.62 + 0.62 * r[:, 2]
            rx, ry = 0.27 * q, np.where(np.sin(a) > 0, 1.15, 0.30) * q
            vz = (1.0 + 2.6 * r[:, 3] ** 1.5) * big
            P.append(np.stack([x + np.cos(a) * (rx + v * 0.7 * dt), y + 0.05 + np.sin(a) * (ry + v * 0.7 * dt), np.maximum(z + vz * dt - 4.9 * dt * dt, -0.4)], 1))
            Lt.append(1.0 * (1 - dt / 0.8) * (P[-1][:, 2] > z - 0.02))
        if cam is None or not P:
            self.b.set()
            return
        k = sum(len(q) for q in P)
        self.b.set(np.concatenate(P), np.concatenate(Lt), 0.0030 + 0.0060 * np.resize(self.r[:, 4], k) ** 2, cam, 1.7)


def mioarm(m, name="mi_", s=1):
    return WD.Sleeve(name, dict(m, boyskin=m["tbhand"], nnail=m["tbnail"], pyj=m["tb_yel"], pyja=m["tb_yel"], band_=m["tb_yelr"]), s)


class Onigiri:
    """A rice ball with a strip of seaweed. set(M, soggy)."""

    def __init__(self, m):
        e = self.root = H.empty("tb_oni")
        r = random.Random(4)
        n = 90

        def tri(a):                                             # a soft triangle
            return 0.043 * (1 + 0.20 * C(3 * (a - PI / 2)) + 0.03 * C(6 * (a - PI / 2)))
        rows = []
        for j in range(15):
            u = j / 14
            w = (1 - abs(2 * u - 1) ** 3.2) ** 0.42 if 0 < j < 14 else 0.05
            rows.append([(C(a) * tri(a) * (0.20 + 0.80 * w if w > 0.06 else 0.12), -0.0165 + 0.033 * u, 0.036 + S(a) * tri(a) * (0.20 + 0.80 * w if w > 0.06 else 0.12)) for a in [2 * PI * i / n for i in range(n)]])
        self.o = D.loft("tb_oni_", rows, m["tb_gohan"], e)
        gr = lathe("tb_grain", [(0.0, -0.0036), (0.0011, -0.0030), (0.0016, 0.0), (0.0011, 0.0030), (0.0, 0.0036)], m["tb_gohan"], None, (0, 0, 0), 8)
        sp = []
        for _ in range(900):
            j, i = r.randrange(1, 14), r.randrange(n)
            p = rows[j][i]
            sp.append((p, r.uniform(0, 6.3), r.uniform(-1.4, 1.4)))
        vs, fs = [], []
        g = np.array([v.co for v in gr.data.vertices])
        fc = [tuple(q.vertices) for q in gr.data.polygons]
        for p, a, b in sp:
            R = np.array((rot(a, 3, "Y") @ rot(b, 3, "X")))
            k = len(vs)
            vs += (g @ R.T + p).tolist()
            fs += [tuple(v + k for v in q) for q in fc]
        bpy.data.objects.remove(gr)
        E.solid("tb_grains", np.array(vs), fs, m["tb_gohan"], e, True)
        w = 0.0135
        P = [(x, y, z) for x in (-w, w) for y, z in ((-0.0178, 0.034), (-0.0182, 0.016), (-0.0172, 0.0035), (-0.010, -0.0008), (0.010, -0.0008), (0.0172, 0.0035), (0.0182, 0.016), (0.0178, 0.034))]
        q = E.solid("tb_norip", np.array(P), [(i, i + 1, i + 9, i + 8) for i in range(7)], m["tb_nori"], e, True)
        q.modifiers.new("t", "SOLIDIFY").thickness = 0.0012
        self.set()

    def set(self, M=None):
        self.root.matrix_world = M if M is not None else FAR


# ---------------------------------------------------------------- the practice hall
class Hall:
    """Boards, paper windows with the evening behind them, one big drum on its stand."""

    def __init__(self, m, sc):
        r = self.root = H.empty("tb_hall", None, (HX, 0, 0))
        for i in range(20):
            bx("tb_fl", (-3.8 + 0.4 * i, 0, -0.02), (0.396, 9.0, 0.04), m["tb_floor"], r, 0.002)
        bx("tb_under", (0, 0, -0.07), (9, 9.4, 0.04), m["tb_wire"], r, 0.0)
        for i in range(22):
            bx("tb_bw", (-3.99 + 0.38 * i, 2.62, 0.55), (0.376, 0.05, 1.10), m["tb_plank"], r, 0.003)
        bx("tb_sill", (0, 2.58, 1.13), (8.4, 0.14, 0.09), m["tb_beam"], r, 0.006), bx("tb_head", (0, 2.58, 2.55), (8.4, 0.16, 0.14), m["tb_beam"], r, 0.006)
        bx("tb_upw", (0, 2.64, 3.2), (8.4, 0.05, 1.2), m["tb_white"], r, 0.0)
        for i in range(5):
            bx("tb_post", (-3.8 + 1.9 * i, 2.55, 1.85), (0.13, 0.20, 3.8), m["tb_beam"], r, 0.006)
        bx("tb_paper", (0, 2.66, 1.84), (8.3, 0.01, 1.36), m["tb_shoji"], r, 0.0)
        it = [(tr((-3.8 + 0.317 * i, 2.635, 1.84)), (0.018, 0.022, 1.34)) for i in range(25)] + [(tr((0, 2.632, 1.32 + 0.26 * i)), (8.2, 0.020, 0.018)) for i in range(5)]
        BZ.boxes("tb_lat", it, m["tb_beam"], r)
        for s in (-1, 1):
            bx("tb_sidew", (s * 4.0, 0, 1.9), (0.06, 9.0, 3.8), m["tb_plank"], r, 0.0)
        bx("tb_ceil", (0, 0, 3.75), (8.4, 9.0, 0.06), m["tb_beam"], r, 0.0)
        # the drum: its skin looks at us
        d = self.drum = H.empty("tb_dr", r, (0, 0.95, 1.12))
        R0, L0 = 0.50, 0.50
        prof = [(R0 + 0.125 * (1 - (z / L0) ** 2), z) for z in np.linspace(-L0, L0, 29)]
        q = lathe("tb_drb", prof, m["tb_drum"], d, (0, 0, 0), 96, False)
        q.matrix_local = rot(PI / 2, 4, "X")
        self.skin = []
        for s in (-1, 1):
            q = lathe("tb_drs", [(R0 + 0.010, L0 - 0.075), (R0 + 0.006, L0 - 0.004), (R0 - 0.010, L0 + 0.004), (R0 * 0.5, L0 + 0.004), (0.0, L0 + 0.004)], m["tb_hide"], d, (0, 0, 0), 96, False)
            q.matrix_local = rot(s * PI / 2, 4, "X")
            self.skin.append(q)
        it = []
        for row, (z, rr) in enumerate(((L0 - 0.022, R0 + 0.012), (L0 - 0.060, R0 + 0.018))):
            for i in range(56):
                a = 2 * PI * (i + 0.5 * row) / 56
                for s in (-1, 1):
                    it.append((s * z, rr, a))
        st = lathe("tb_studt", [(0.0135, 0.0), (0.011, 0.006), (0.0, 0.0095)], m["tb_stud"], None, (0, 0, 0), 10, False)
        vs, fs = [], []
        g = np.array([v.co for v in st.data.vertices])
        fc = [tuple(q.vertices) for q in st.data.polygons]
        for y, rr, a in it:
            R = np.array(V3((C(a), 0, S(a))).to_track_quat("Z", "Y").to_matrix())
            k = len(vs)
            vs += (g @ R.T + (C(a) * rr, y, S(a) * rr)).tolist()
            fs += [tuple(v + k for v in q) for q in fc]
        bpy.data.objects.remove(st)
        E.solid("tb_studs", np.array(vs), fs, m["tb_stud"], d, True)
        for s in (-1, 1):
            q = B.torus("tb_drr", 0.062, 0.009, 0, m["tb_stud"], d)
            q.matrix_local = tr((s * (R0 + 0.150), 0, -0.03)) @ rot(PI / 2, 4, "X")
        for y in (-0.36, 0.36):
            for s in (-1, 1):
                bx("tb_st1", (s * 0.44, 0.95 + y, 0.32), (0.11, 0.10, 0.66), m["tb_beam"], r, 0.008)
                q = bx("tb_st2", (s * 0.33, 0.95 + y, 0.60), (0.10, 0.10, 0.30), m["tb_beam"], r, 0.008)
            bx("tb_st3", (0, 0.95 + y, 0.12), (1.30, 0.11, 0.12), m["tb_beam"], r, 0.008), bx("tb_st4", (0, 0.95 + y, 0.44), (0.98, 0.11, 0.10), m["tb_beam"], r, 0.008)
        self.li = BZ.lamp("tb_hl", "AREA", (1.0, 0.72, 0.42), 0.0, 1.4)
        self.li.parent = r
        self.li.location, self.li.rotation_euler = (0.6, -1.2, 3.4), (0.35, 0.1, 0)
        self.on = None

    def set(self, on, hit=0.0, glow=1.0):
        self.root.location.z = 0 if on else -700
        self.li.data.energy = 70 * glow if on else 0.0
        self.m_ = on
        q = 1 - 0.018 * hit
        self.skin[0].scale = self.skin[1].scale = (1, 1, q)


class Sensei(VD.Mor):
    """Our teacher: sixty, grey hair cut short, a dark blue festival jacket with a white collar band, a white cloth twisted round her head."""

    def __init__(self, m):
        was = VD.HeadM

        class He(BK.HeadA):
            pass
        VD.HeadM = lambda *a: KH.warped(KH.nakface, He, *a)
        try:
            super().__init__(dict(m, boyskin=m["tbskin"], nnail=m["tbnail"], sweat=m["tb_indigo"], jeans=m["tb_black"], hairm=m["tbgrey"], sock=m["tb_white"], work=m["tb_white"], iris=m["tbiris"]), 0.97)
        finally:
            VD.HeadM = was
        g = self.g
        self.at = self.at + V3((0, 0, -0.018))
        for o in list(fam(g.root)):
            if o.name.startswith("mom_roll"):
                bpy.data.objects.remove(o)
            elif o.name.startswith("l_coat"):
                for v in o.data.vertices:
                    v.co.z = min(v.co.z, 1.272 + 0.02 * max(0.0, v.co.z - 1.272))
        lathe("ss_nk", [(0.066, 1.225), (0.058, 1.262), (0.050, 1.30), (0.047, 1.40)], m["tbskin"], g.root, (0, 0.010, 0), 44, False)
        from mathutils.bvhtree import BVHTree
        co = next(o for o in fam(g.root) if o.name.startswith("l_coat"))
        bvh = BVHTree.FromPolygons([v.co for v in co.data.vertices], [tuple(q.vertices) for q in co.data.polygons])

        def on(p, y0=0.010):                                     # laid on the jacket
            h = bvh.ray_cast(V3((p.x, -0.6, min(p.z, 1.262))), V3((0, 1, 0)))
            return V3((p.x, min(p.y, h[0].y - y0), p.z)) if h[0] else p
        for s in (-1, 1):                                        # the collar band, left over right
            P = [V3((s * 0.020, 0.085, 1.318)), V3((s * 0.072, 0.040, 1.312)), V3((s * 0.086, -0.030, 1.292))] + [on(V3((x, 0.0, z)), 0.009 if s > 0 else 0.014) for x, z in ((s * 0.074, 1.245), (s * 0.056, 1.180), (s * 0.034, 1.110), (s * 0.010, 1.030), (-s * 0.006, 0.960))]
            Wd = [V3((s * 0.010, 0.012, 0.030)), V3((s * 0.022, 0.012, 0.022)), V3((s * 0.025, -0.006, 0.014)), V3((s * 0.026, 0.006, 0.012)), V3((s * 0.026, 0.006, 0.010)), V3((s * 0.026, 0.004, 0.009)), V3((s * 0.026, 0.004, 0.009)), V3((s * 0.026, 0.004, 0.009))]
            GO._strip("ss_col%d" % (s > 0), P, Wd, m["tb_white"], g.root, 0.007)
        rows = []
        for z in np.linspace(0.62, 0.92, 24):                    # the jacket goes on below the belt
            w, d = np.interp(z, (0.62, 0.80, 0.92), (0.232, 0.205, 0.176)), np.interp(z, (0.62, 0.80, 0.92), (0.186, 0.158, 0.138))
            rows.append([(C(a) * (w + 0.004 * S(9 * a)), 0.004 + S(a) * (d + 0.004 * S(9 * a)), z) for a in [2 * PI * i / 96 for i in range(96)]])
        D.loft("ss_skirt", rows, m["tb_indigo"], g.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        lathe("ss_belt", [(0.168, 0.895), (0.190, 0.897), (0.190, 0.945), (0.168, 0.947)], m["tb_white"], g.root, (0, 0, 0), 80, False).scale = (1.0, 0.84, 1.0)
        hd = self.h.head                                          # the cloth round her head
        n = 120
        rows = []
        for i in range(n + 1):
            a = 2 * PI * i / n
            c = V3((0.090 * S(a), 0.022 - 0.112 * C(a), 0.072 + 0.010 * C(a)))
            out = V3((S(a), -C(a), 0.1)).normalized()
            rows.append([tuple(c + (out * C(b) + V3((0, 0, 1)) * S(b)) * (0.0125 + 0.0030 * S(3 * b + 22 * a))) for b in [2 * PI * j / 18 for j in range(18)]])
        self.cloth = D.loft("ss_hachi", rows, m["tb_white"], hd, cap=False)
        self.hide()

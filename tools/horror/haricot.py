"""EP97: a garden behind a brick house, a hole as wide as a cartwheel in the flower bed, and a beanstalk that comes out of the soil beside it, bends over the edge and goes down.
The hole is at the origin; the back of the house stands in the plane y = YH and looks down -Y; the porch is on the left (-X), the hen house on the right. Metres.
Green belongs to them down there, gold is what they want; nothing in our world is green or gold: the lawn is straw, the house plum and blue. They are frightened people, not goblins."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import barbe as A
import bazyl as BA
import bengal as B
import birch as BI
import biscuit as BC
import breizh as BZ
import car as K
import detail as D
import eire as E
import gott as GT
import gumnut as GN
import hag as H
import marche as MC
import ruban as RU
import salar as SA
import savon as SV
import skogs as SK
import station as Q
import tackle as TK
import tangren as TG
import umi as U
import varde as VD
import village as V
import vitrine as VI

fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
tr, rot = Matrix.Translation, Matrix.Rotation
PI, S, C = math.pi, math.sin, math.cos
FAR = tr((0, 0, -900))
YH = 5.0                                                        # the back wall of the house
RH = 0.72                                                       # the hole
ZC = -14.0                                                      # where the shaft comes out of their sky
PZ, PX0, PX1, PY = 0.36, -4.1, -0.1, 3.35                       # the porch: height, from, to, front edge
BENCH = V3((-0.95, 4.62, PZ + 0.40))                            # the top of the bench with Grandma's radio
ROOT = V3((0.86, 0.34, 0.0))                                    # where the bean was planted
VX = 420.0                                                      # their village


def rim(a):
    """How wide the hole is in the direction a."""
    return RH * (1 + 0.075 * noise.noise((1.3 * C(a), 1.3 * S(a), 4.0)) + 0.030 * noise.noise((5 * C(a), 5 * S(a), 9.0)))


# ---------------------------------------------------------------- materials
def mats():
    m = BC.mats()
    n, g = D.mat, Q.gloss
    air = lambda q, k=0.010, most=0.92: BI.air(q, k, most)    # noqa: E731
    m["hc_land"] = land_mat()
    m["hc_soil"] = n("hc_soil", (0.070, 0.044, 0.032), 1.0, (0.030, 0.019, 0.015), 9.0, 0.9)
    m["hc_wall"] = shaft_mat()
    m["hc_rootm"] = n("hc_rootm", (0.185, 0.130, 0.090), 0.95, (0.100, 0.068, 0.046), 20, 0.4)
    m["hc_rock"] = n("hc_rock", (0.150, 0.140, 0.145), 0.85, (0.085, 0.080, 0.088), 7, 0.5)
    m["hc_blade"] = GN.tonemat("hc_blade", 0.9, 0.1, 0.25)
    br = lambda k, a, b_: BZ.blocks(k, a, b_, (0.150, 0.130, 0.128), 0.225, 0.076, 0.5, gap=0.010)    # noqa: E731
    m["hc_brick"] = air(br("hc_brick", (0.205, 0.088, 0.088), (0.130, 0.056, 0.062)))
    m["hc_brick2"] = air(br("hc_brick2", (0.170, 0.095, 0.105), (0.110, 0.060, 0.072)))
    m["hc_stone"] = air(n("hc_stone", (0.330, 0.320, 0.330), 0.85, (0.260, 0.252, 0.262), 8, 0.2))
    m["hc_white"] = air(n("hc_white", (0.560, 0.555, 0.560), 0.6, (0.500, 0.495, 0.505), 6, 0.05))
    m["hc_door"] = n("hc_door", (0.034, 0.080, 0.190), 0.42, (0.026, 0.064, 0.155), 7, 0.08)
    m["hc_plankf"] = U._wood("hc_plankf", (0.330, 0.290, 0.280), (0.205, 0.176, 0.172), "y", 3.0, 0.25)
    m["hc_ceil"] = n("hc_ceil", (0.250, 0.300, 0.370), 0.8, (0.215, 0.262, 0.330), 9, 0.1)
    m["hc_plank"] = air(U._wood("hc_plank", (0.215, 0.180, 0.170), (0.120, 0.098, 0.095), "z", 3.0, 0.3))
    m["hc_plum"] = air(U._wood("hc_plum", (0.200, 0.060, 0.090), (0.140, 0.040, 0.064), "z", 3.0, 0.2))
    m["hc_slate"] = air(n("hc_slate", (0.070, 0.076, 0.098), 0.75, (0.045, 0.050, 0.068), 5, 0.4))
    m["hc_iron"] = BI._metal(n("hc_iron", (0.060, 0.062, 0.070), 0.5, (0.035, 0.036, 0.042), 30, 0.2), 0.5)
    m["hc_pane"] = g(n("hc_pane", (0.024, 0.032, 0.050), 0.12), 0.10, 0.6)
    m["hc_lit"], q = V.emit("hc_lit", (1.0, 0.62, 0.34), 1.0)
    m["_lit"] = q.inputs["Emission Strength"]
    m["hc_lamp"], q = V.emit("hc_lamp", (1.0, 0.70, 0.42), 1.0)
    m["_lamp"] = q.inputs["Emission Strength"]
    m["hc_tree"] = BI.air(n("hc_tree", (0.055, 0.050, 0.075), 1.0, (0.028, 0.026, 0.044), 1.4, 0.9), 0.012, 0.9)
    # theirs
    m["hc_stalk"] = GN.tonemat("hc_stalk", 0.55, 0.35)
    m["hc_leaf"] = GN.tonemat("hc_leaf", 0.45, 0.35, 0.40)
    m["hc_bean"] = g(n("hc_bean", (0.150, 0.430, 0.060), 0.35, (0.330, 0.560, 0.110), 60, 0.05), 0.28, 0.5)
    # what they want
    m["hc_gold"] = BI._metal(n("hc_gold", (1.0, 0.62, 0.18), 0.22, (0.90, 0.52, 0.13), 30, 0.03), 1.0)
    m["hc_face"], q = V.emit("hc_face", (1.0, 0.70, 0.26), 0.0)
    q.inputs["Base Color"].default_value, q.inputs["Roughness"].default_value = (0.86, 0.72, 0.46, 1), 0.35
    m["_face"] = q.inputs["Emission Strength"]
    m["hc_ink"] = n("hc_ink", (0.030, 0.018, 0.014), 0.5)
    m["hc_walnut"] = g(U._wood("hc_walnut", (0.235, 0.098, 0.052), (0.105, 0.040, 0.024), "z", 2.4, 0.15), 0.28, 0.5)
    m["hc_walnutx"] = g(n("hc_walnutx", (0.095, 0.038, 0.024), 0.3, (0.060, 0.024, 0.016), 30, 0.1), 0.26, 0.5)
    m["hc_cloth"] = n("hc_cloth", (0.300, 0.215, 0.150), 1.0, (0.200, 0.140, 0.096), 420, 0.5)
    m["hc_dial"], q = V.emit("hc_dial", (1.0, 0.56, 0.12), 1.0)
    q.inputs["Base Color"].default_value = (0.60, 0.36, 0.10, 1)
    m["_dial"] = q.inputs["Emission Strength"]
    m["hc_knob"] = g(n("hc_knob", (0.520, 0.430, 0.300), 0.25, (0.450, 0.360, 0.240), 40), 0.2, 0.5)
    m["hc_plate"], m["hc_core"] = feather(), n("hc_core", (0.420, 0.250, 0.090), 0.9)
    m["hc_beak"], m["hc_leg"] = n("hc_beak", (0.420, 0.270, 0.130), 0.4), n("hc_leg", (0.430, 0.290, 0.150), 0.6, (0.330, 0.210, 0.100), 60, 0.3)
    m["hc_comb"] = n("hc_comb", (0.420, 0.045, 0.035), 0.55, (0.340, 0.030, 0.026), 60, 0.2)
    m["hc_heye"] = g(n("hc_heye", (0.560, 0.230, 0.050), 0.1), 0.08, 0.6)
    # the people of the hole
    sk = lambda k, a: RU.skin(k, a, tuple(q * 0.86 for q in a), (a[0], a[1] * 0.80, a[2] * 0.70), tuple(q * 0.42 for q in a), 0.03)    # noqa: E731
    m["hc_gsk"], m["hc_ghd"], m["hc_gnl"] = sk("hc_gsk", (0.330, 0.520, 0.225)), sk("hc_ghd", (0.320, 0.510, 0.215)), n("hc_gnl", (0.480, 0.640, 0.340), 0.35)
    m["hc_ghair"] = g(n("hc_ghair", (0.030, 0.062, 0.022), 0.5, (0.050, 0.095, 0.034), 240, 0.05), 0.45, 0.3)
    m["hc_gcoat"], m["hc_gcoatd"] = n("hc_gcoat", (0.060, 0.200, 0.050), 0.85, (0.040, 0.140, 0.034), 26, 0.35), n("hc_gcoatd", (0.130, 0.300, 0.070), 0.85)
    m["hc_gjean"], m["hc_gshoe"] = n("hc_gjean", (0.040, 0.090, 0.040), 0.95, (0.028, 0.066, 0.028), 200, 0.3), n("hc_gshoe", (0.090, 0.130, 0.045), 0.8, (0.060, 0.090, 0.030), 30, 0.2)
    m["hc_podm"], m["hc_podi"] = g(n("hc_podm", (0.140, 0.340, 0.070), 0.4, (0.095, 0.250, 0.048), 12, 0.15), 0.35, 0.4), n("hc_podi", (0.420, 0.560, 0.250), 0.7)
    m["hc_iris"] = n("hc_iris", (0.090, 0.050, 0.020), 0.2, (0.050, 0.028, 0.012), 160)
    # us
    m["hc_sk"], m["hc_hd"], m["hc_nl"] = sk("hc_sk", (0.440, 0.275, 0.180)), sk("hc_hd", (0.440, 0.272, 0.178)), n("hc_nl", (0.560, 0.380, 0.300), 0.35)
    m["hc_hair"] = g(n("hc_hair", (0.026, 0.017, 0.013), 0.45, (0.050, 0.033, 0.024), 240, 0.05), 0.42, 0.4)
    m["hc_pyj"], m["hc_pyjd"] = VD.stripes("hc_pyj", ((0.300, 0.072, 0.070), (0.500, 0.450, 0.430)), 0.032, "X", 0.4, 0.002), n("hc_pyjd", (0.240, 0.052, 0.052), 0.95)
    m["hc_boot"] = g(n("hc_boot", (0.024, 0.090, 0.330), 0.25, (0.018, 0.070, 0.270), 6, 0.05), 0.22, 0.5)
    m["hc_dpyj"], m["hc_dpyjl"] = VD.stripes("hc_dpyj", ((0.070, 0.090, 0.230), (0.470, 0.480, 0.540)), 0.040, "X", 0.4, 0.002), VD.stripes("hc_dpyjl", ((0.070, 0.090, 0.230), (0.470, 0.480, 0.540)), 0.040, "X", 0.4, 0.002)
    m["hc_dboot"] = n("hc_dboot", (0.095, 0.050, 0.034), 0.6, (0.060, 0.032, 0.022), 24, 0.3)
    m["hc_lace"] = n("hc_lace", (0.420, 0.330, 0.250), 0.9)
    m["hc_page"] = VD.printed("hc_page", "fivebeans_book.jpg")[0]
    m["hc_cover"], m["hc_leafs"] = n("hc_cover", (0.150, 0.034, 0.044), 0.6, (0.105, 0.024, 0.032), 40, 0.25), n("hc_leafs", (0.560, 0.480, 0.350), 0.9, (0.430, 0.360, 0.250), 300, 0.4)
    m["hc_blanket"] = n("hc_blanket", (0.110, 0.130, 0.270), 0.98, (0.085, 0.100, 0.215), 200, 0.4)
    m["hc_steel"], m["hc_ash"] = BI._metal(n("hc_steel", (0.330, 0.340, 0.360), 0.35, (0.200, 0.200, 0.215), 20, 0.15), 0.8), U._wood("hc_ash", (0.400, 0.300, 0.215), (0.280, 0.200, 0.140), "z", 3.0, 0.2)
    m["hc_bindm"] = n("hc_bindm", (0.120, 0.300, 0.060), 0.7, (0.080, 0.200, 0.040), 60, 0.3)
    return m


def _mixat(name, attr, A_, B_):
    """Two colours of ground (a, b, scale), mixed where the attribute says so, torn at the edge."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    b, tc = nt.nodes["Principled BSDF"], N("TexCoord")
    out = []
    for a, c, s in (A_, B_):
        q, x = N("TexNoise"), N("MixRGB")
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = s, 7
        ln(tc.outputs["Object"], q.inputs["Vector"]), ln(q.outputs["Fac"], x.inputs[0])
        x.inputs[1].default_value, x.inputs[2].default_value = (*a, 1), (*c, 1)
        out.append((q, x))
    at, x, ov, mr = N("Attribute"), N("MixRGB"), N("Math"), N("MapRange")
    at.attribute_name = attr
    ov.operation = "MULTIPLY_ADD"
    ln(out[1][0].outputs["Fac"], ov.inputs[0])
    ov.inputs[1].default_value = 0.9
    ln(at.outputs["Fac"], ov.inputs[2])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.85, 1.05
    ln(ov.outputs[0], mr.inputs["Value"]), ln(mr.outputs[0], x.inputs[0])
    ln(out[0][1].outputs[0], x.inputs[1]), ln(out[1][1].outputs[0], x.inputs[2]), ln(x.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.98
    bp = N("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.55, 0.03
    ln(out[1][0].outputs["Fac"], bp.inputs["Height"]), ln(bp.outputs[0], b.inputs["Normal"])
    return m


def land_mat():
    m = _mixat("hc_land", "bed", ((0.185, 0.160, 0.120), (0.105, 0.090, 0.074), 5.0), ((0.040, 0.026, 0.021), (0.085, 0.055, 0.041), 14.0))
    return BI.air(m, 0.010, 0.92)


def shaft_mat():
    """Layers: black earth, clay, stones, blue clay."""
    m = D.mat("hc_wall", (0.135, 0.096, 0.076), 0.98, (0.062, 0.043, 0.036), 6.0, 0.9)
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    b = nt.nodes["Principled BSDF"]
    tc, sp, no, ad, wv, rp, mx = N("TexCoord"), N("SeparateXYZ"), N("TexNoise"), N("Math"), N("Math"), N("ValToRGB"), N("MixRGB")
    ln(tc.outputs["Object"], sp.inputs[0]), ln(tc.outputs["Object"], no.inputs["Vector"])
    no.inputs["Scale"].default_value = 1.4
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.7
    ln(no.outputs["Fac"], ad.inputs[0]), ln(sp.outputs["Z"], ad.inputs[2])
    wv.operation, wv.inputs[1].default_value = "MULTIPLY", -1 / 14.0
    ln(ad.outputs[0], wv.inputs[0]), ln(wv.outputs[0], rp.inputs[0])
    el = rp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (0.30, 0.24, 0.24, 1)
    el[1].position, el[1].color = 1.0, (0.62, 0.74, 1.05, 1)
    for p, c in ((0.07, (1.05, 0.92, 0.86, 1)), (0.20, (1.05, 0.92, 0.86, 1)), (0.30, (1.35, 1.28, 1.22, 1)), (0.42, (0.85, 0.80, 0.86, 1)), (0.60, (1.10, 1.10, 1.25, 1))):
        e = el.new(p)
        e.color = c
    src = b.inputs["Base Color"].links[0].from_socket
    mx.blend_type, mx.inputs[0].default_value = "MULTIPLY", 1.0
    ln(src, mx.inputs[1]), ln(rp.outputs[0], mx.inputs[2]), ln(mx.outputs[0], b.inputs["Base Color"])
    return m


def feather():
    """Buff feathers: light in the middle, brown towards the edge (uv across, along)."""
    m = bpy.data.materials.new("hc_plate")
    m.use_nodes = True
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    b, uv, sp, rp, at, mx = nt.nodes["Principled BSDF"], N("UVMap"), N("SeparateXYZ"), N("ValToRGB"), N("Attribute"), N("MixRGB")
    ln(uv.outputs[0], sp.inputs[0]), ln(sp.outputs["Y"], rp.inputs[0])
    el = rp.color_ramp.elements
    el[0].position, el[0].color, el[1].position, el[1].color = 0.0, (0.400, 0.205, 0.050, 1), 1.0, (0.720, 0.420, 0.120, 1)
    at.attribute_name = "tint"
    mx.blend_type, mx.inputs[0].default_value = "MULTIPLY", 0.45
    ln(rp.outputs[0], mx.inputs[1]), ln(at.outputs["Fac"], mx.inputs[2]), ln(mx.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Sheen Weight"].default_value = 0.65, 0.25
    return m


# ---------------------------------------------------------------- the garden
def gz(x, y):
    """How high the ground is."""
    r = math.hypot(x, y)
    return 0.030 * noise.noise((0.6 * x, 0.6 * y, 2.0)) * min(1, r / 2.5) + 0.050 * math.exp(-((r - 1.02) / 0.17) ** 2) * (0.75 + 0.5 * noise.noise((3 * x, 3 * y, 7.0)))


def pebble(seed, m, sub=2):
    """A small stone or a crumb of earth, few points."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        v.co *= 1 + 0.32 * noise.noise(v.co * 1.1 + V3((seed, 0, 0))) + 0.10 * noise.noise(v.co * 3.1 + V3((0, seed, 0)))
        v.co.z *= 0.74
    me = bpy.data.meshes.new("hc_pebble")
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(m)
    return me


def land(m, par):
    """Rings round the hole, out to where the haze is."""
    rr = np.concatenate([np.linspace(0, 1, 16), 1 + np.cumsum(0.075 * 1.105 ** np.arange(46))])
    na = 180
    P, bed = [], []
    for j, q in enumerate(rr):
        for i in range(na):
            a = 2 * PI * i / na
            r0 = rim(a)
            r = r0 + (1.30 - RH) * q if q <= 1 else r0 + (1.30 - RH) + (q - 1)
            x, y = r * C(a), r * S(a)
            z = gz(x, y) - 0.050 * max(0, 1 - q * 6) ** 1.5 + (0.012 * noise.noise((11 * x, 11 * y, 3)) if r < 2 else 0)
            P.append((x, y, z))
            e = math.hypot((x - 0.35) / 1.75, (y - 0.05) / 1.35)
            bed.append(float(np.clip(1.28 - 0.95 * max(0, e - 0.72) / 0.28, 0, 1)) if e < 1.3 else 0.0)
    F = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(len(rr) - 1) for i in range(na)]
    o = E.solid("hc_land", P, F, m["hc_land"], par)
    o.data.attributes.new("bed", "FLOAT", "POINT").data.foreach_set("value", np.array(bed, np.float32))
    r = np.random.default_rng(97)
    # crumbs of earth
    it = []
    me = pebble(4, m["hc_soil"])
    for _ in range(620):
        a, q = r.uniform(0, 2 * PI), r.gamma(1.3, 0.12)
        x, y = (rim(a) + 0.03 + q) * C(a), (rim(a) + 0.03 + q) * S(a)
        it.append((x, y, gz(x, y), float(0.006 + 0.034 * r.random() ** 3.5), float(r.uniform(0, 6.3)), 0.4))
    D.merged("hc_crumb", me, it).parent = par
    grass(m, par, r)
    # a border of bricks set on edge round the bed
    it = []
    for i in range(74):
        a = 2 * PI * i / 74
        x, y = 0.35 + 1.82 * C(a), 0.05 + 1.42 * S(a)
        t = math.atan2(1.42 * C(a), -1.82 * S(a))
        it.append((tr((x, y, gz(x, y) + 0.025)) @ rot(t + r.normal(0, 0.05), 4, "Z") @ rot(0.45 + r.normal(0, 0.05), 4, "Y"), (0.105, 0.060, 0.170)))
    BZ.boxes("hc_edge", it, m["hc_brick2"], par)


def grass(m, par, r):
    """Straw: a dry summer."""
    n = 15000
    a, q = r.uniform(0, 2 * PI, n), 1.35 + 8.0 * r.random(n) ** 1.35
    x, y = 0.2 + q * np.cos(a) * 1.08, q * np.sin(a)
    ok = (np.hypot((x - 0.35) / 1.96, (y - 0.05) / 1.56) > 1) & (y < YH - 0.05) & ~((x > PX0 - 0.1) & (x < PX1 + 0.1) & (y > PY - 0.65)) & (np.abs(x) < 6.1) & (y > -8.2)
    x, y = x[ok], y[ok]
    n, k = len(x), 7
    X = np.repeat(np.stack([x, y], 1), k, 0) + r.normal(0, 0.028, (n * k, 2))
    N_ = len(X)
    h, az, le, w = r.uniform(0.035, 0.095, N_), r.uniform(0, 2 * PI, N_), r.uniform(0.2, 1.1, N_), r.uniform(0.0022, 0.0042, N_)
    z = np.array([gz(p[0], p[1]) for p in X]) - 0.006
    d = np.stack([np.cos(az), np.sin(az)], 1)
    s = np.stack([-d[:, 1], d[:, 0]], 1)
    P = []
    for u, t in ((0.0, 1.0), (0.55, 0.8), (1.0, 0.12)):
        c = X + d * (h * le * u ** 1.7)[:, None]
        zz = z + h * (u - 0.22 * le * u ** 2)
        for sg in (-1, 1):
            P.append(np.column_stack([c + sg * s * (w * t)[:, None], zz]))
    P = np.stack(P, 1).reshape(-1, 3)
    b = np.arange(N_)[:, None] * 6
    F = np.concatenate([b + np.array((0, 1, 3, 2)), b + np.array((2, 3, 5, 4))])
    c = np.array((0.300, 0.262, 0.200)) * r.uniform(0.55, 1.15, (N_, 1)) * (1 + r.normal(0, 0.05, (N_, 3)))
    cc = c[:, None] * np.array((0.42, 0.42, 0.85, 0.85, 1.15, 1.15))[None, :, None]
    o = bpy.data.objects.new("hc_grass", GN.tonemesh("hc_grass", P, F, cc.reshape(-1, 3), m["hc_blade"]))
    bpy.context.scene.collection.objects.link(o)
    o.parent = par


def _window(m, par, x, z0, z1, w, y, lit=False, curtain=True):
    """A sash window in a wall that looks to -Y."""
    bx("hc_wp", (x, y + 0.07, (z0 + z1) / 2), (w, 0.02, z1 - z0), m["hc_lit" if lit else "hc_pane"], par, 0.0)
    for a, b, c, d in ((x - w / 2, (z0 + z1) / 2, 0.07, z1 - z0 + 0.07), (x + w / 2, (z0 + z1) / 2, 0.07, z1 - z0 + 0.07), (x, z1, w, 0.07), (x, (z0 + z1) / 2, w, 0.045), (x, (z0 + z1) / 2 + 0.001, 0.035, z1 - z0)):
        bx("hc_wf", (a, y + 0.045 + 0.004 * (c < 0.05), b), (c, 0.05, d), m["hc_white"], par, 0.004)
    bx("hc_wsill", (x, y - 0.02, z0 - 0.05), (w + 0.26, 0.20, 0.09), m["hc_stone"], par, 0.008)
    bx("hc_wlin", (x, y + 0.012, z1 + 0.13), (w + 0.30, 0.10, 0.20), m["hc_stone"], par, 0.006)


class House:
    """The back of the house. .hinge the door (0 shut, + opens inwards); .lamp where the porch light is."""
    DX = -2.05

    def __init__(self, m, par):
        e = self.root = H.empty("hc_house", par)
        self.m = m
        x = self.DX
        E.wall("hc_hw", -6.2, 4.8, 5.6, [(x - 0.47, x + 0.47, 0.0, PZ + 2.05), (1.55, 2.85, 1.05, 2.25), (-3.9, -2.8, 3.55, 4.65), (-0.9, 0.2, 3.55, 4.65), (1.70, 2.80, 3.55, 4.65)], m["hc_brick"], e, 0.0, 3, 0.10, 0.12).location.y = YH
        _window(m, e, 2.20, 1.05, 2.25, 1.30, YH, True)
        for q in (-3.35, -0.35, 2.25):
            _window(m, e, q, 3.55, 4.65, 1.10, YH)
        for s in (-1, 1):
            bx("hc_dj", (x + s * 0.50, YH - 0.012, PZ + 1.02), (0.10, 0.10, 2.06), m["hc_white"], e, 0.006)
        bx("hc_dj", (x, YH - 0.014, PZ + 2.09), (1.12, 0.10, 0.12), m["hc_white"], e, 0.006)
        self.hinge = H.empty("hc_hinge", e, (x - 0.445, YH + 0.055, PZ + 0.01))
        BC.door_(self.hinge, m, "hc_door", 0.89, 2.03, "hc_dr")
        # the hall behind it: a warm box
        k = self.hall = H.empty("hc_hall", e)
        for c, s in (((x, YH + 2.6, PZ + 1.3), (2.4, 0.06, 2.7)), ((x - 1.15, YH + 1.40, PZ + 1.3), (0.06, 2.4, 2.7)), ((x + 1.15, YH + 1.40, PZ + 1.3), (0.06, 2.4, 2.7)), ((x, YH + 1.40, PZ + 2.66), (2.4, 2.4, 0.06))):
            bx("hc_hl", c, s, m["hc_ceil"], k, 0.0)
        bx("hc_hlf", (x, YH + 1.36, PZ - 0.03), (2.4, 2.5, 0.06), m["hc_plankf"], k, 0.0)
        # roof
        o = bx("hc_roof", (0, 0, 0), (11.4, 3.6, 0.12), m["hc_slate"], e, 0.0)
        o.matrix_local = tr((-0.7, YH + 1.15, 6.55)) @ rot(0.66, 4, "X")
        bx("hc_soff", (-0.7, YH - 0.14, 5.56), (11.3, 0.40, 0.10), m["hc_white"], e, 0.004)
        D.tube("hc_gut", [V3((-6.35, YH - 0.36, 5.60)), V3((4.95, YH - 0.36, 5.58))], 0.055, m["hc_iron"], e)
        D.tube("hc_gutp", [V3((4.45, YH - 0.34, 5.55)), V3((4.45, YH - 0.10, 5.25)), V3((4.45, YH - 0.09, 4.8)), V3((4.45, YH - 0.09, 0.0))], 0.042, m["hc_iron"], e)
        self._porch(m, e)

    def _porch(self, m, e):
        xm, w = (PX0 + PX1) / 2, PX1 - PX0
        g = random.Random(2)
        nb = 34
        BZ.boxes("hc_deck", [(tr((PX0 + (i + 0.5) * w / nb, (PY + YH) / 2, PZ - 0.020 + g.uniform(-0.0015, 0.0015))), (w / nb - 0.007, YH - PY, 0.04)) for i in range(nb)], m["hc_plankf"], e)
        bx("hc_deckb", (xm, (PY + YH) / 2, PZ - 0.05), (w, YH - PY, 0.03), m["hc_iron"], e, 0.0)
        bx("hc_deckf", (xm, PY + 0.03, PZ / 2 - 0.03), (w - 0.06, 0.05, PZ - 0.02), m["hc_white"], e, 0.0)
        for s in (0, 1):
            bx("hc_decks", ((PX0 + 0.03, PX1 - 0.03)[s], (PY + YH) / 2, PZ / 2 - 0.03), (0.05, YH - PY - 0.02, PZ - 0.02), m["hc_white"], e, 0.0)
        for i in range(2):
            bx("hc_step", (self.DX, PY - 0.13 - 0.27 * i, PZ - 0.145 - 0.12 * i), (1.45, 0.30, 0.05), m["hc_plankf"], e, 0.006)
            bx("hc_stepf", (self.DX, PY - 0.02 - 0.27 * i, (PZ - 0.17 - 0.12 * i) / 2 - 0.01), (1.40, 0.03, PZ - 0.17 - 0.12 * i), m["hc_white"], e, 0.0)
        for x in (PX0 + 0.09, PX1 - 0.09, self.DX - 0.80, self.DX + 0.80):
            bx("hc_post", (x, PY + 0.09, PZ + 1.24), (0.10, 0.10, 2.48), m["hc_white"], e, 0.010)
        for a, b in ((PX0 + 0.09, self.DX - 0.80), (self.DX + 0.80, PX1 - 0.09)):
            for z, d in ((0.80, 0.07), (0.12, 0.05)):
                bx("hc_rail", ((a + b) / 2, PY + 0.09, PZ + z), (b - a, d, 0.05), m["hc_white"], e, 0.008)
            for x in np.arange(a + 0.15, b - 0.06, 0.135):
                bx("hc_bal", (float(x), PY + 0.09, PZ + 0.46), (0.030, 0.030, 0.66), m["hc_white"], e, 0.0)
        o = bx("hc_proof", (0, 0, 0), (w + 0.36, YH - PY + 0.34, 0.08), m["hc_slate"], e, 0.006)
        o.matrix_local = tr((xm, (PY + YH) / 2 - 0.13, PZ + 2.68)) @ rot(0.13, 4, "X")
        bx("hc_pceil", (xm, (PY + YH) / 2, PZ + 2.50), (w, YH - PY, 0.03), m["hc_ceil"], e, 0.0)
        bx("hc_pfas", (xm, PY + 0.02, PZ + 2.50), (w + 0.10, 0.06, 0.17), m["hc_white"], e, 0.006)
        # the lamp beside the door
        c = V3((self.DX + 0.76, YH - 0.03, PZ + 1.92))
        bx("hc_lb", tuple(c + V3((0, 0.012, 0.0))), (0.08, 0.03, 0.18), m["hc_iron"], e, 0.004)
        D.tube("hc_la", [c + V3((0, 0, 0.05)), c + V3((0, -0.09, 0.10)), c + V3((0, -0.15, 0.04))], 0.008, m["hc_iron"], e)
        self.lampo = lathe("hc_lg", [(0.0001, -0.115), (0.034, -0.110), (0.052, -0.070), (0.050, -0.020), (0.030, 0.0), (0.0001, 0.001)], m["hc_lamp"], e, (0, 0, 0), 28)
        self.lampo.location = c + V3((0, -0.15, 0.03))
        self.lampo.visible_shadow = False
        lathe("hc_lc", [(0.0001, 0.030), (0.030, 0.026), (0.062, -0.002), (0.058, -0.006), (0.0001, 0.004)], m["hc_iron"], e, (0, 0, 0), 28).location = c + V3((0, -0.15, 0.032))
        self.lamp = c + V3((0, -0.15, -0.04))
        # the bench with the radio
        bx("hc_bench", (BENCH.x, BENCH.y, BENCH.z - 0.018), (0.86, 0.34, 0.036), m["hc_ash"], e, 0.006)
        for x in (-0.36, 0.36):
            bx("hc_bl", (BENCH.x + x, BENCH.y, PZ + 0.18), (0.035, 0.28, 0.366), m["hc_ash"], e, 0.004)
        bx("hc_bl", (BENCH.x, BENCH.y, PZ + 0.13), (0.70, 0.03, 0.06), m["hc_ash"], e, 0.003)
        # a mat, a watering can
        bx("hc_mat", (self.DX, PY + 0.95, PZ + 0.008), (0.78, 0.46, 0.016), m["hc_blanket"], e, 0.006)

    def set(self, door=0.0, lit=0.0, lamp=0.0):
        self.hinge.rotation_euler.z = door
        self.m["_lit"].default_value, self.m["_lamp"].default_value = lit, lamp


def fence(m, par):
    """Grey planks round three sides, trees and the neighbours' roofs behind them."""
    r = random.Random(12)
    it = []
    for i in range(94):
        it.append((tr((-6.25 + 0.135 * i, -8.35 + r.uniform(-0.006, 0.006), 0.82 + r.uniform(-0.02, 0.02))) @ rot(r.uniform(-0.012, 0.012), 4, "Y"), (0.122, 0.022, 1.66)))
    for s in (-1, 1):
        for i in range(99):
            y = -8.3 + 0.135 * i
            if y < YH + 0.2:
                it.append((tr((s * 6.32, y, 0.82 + r.uniform(-0.02, 0.02))) @ rot(r.uniform(-0.012, 0.012), 4, "X"), (0.022, 0.122, 1.66)))
    BZ.boxes("hc_fence", it, m["hc_plank"], par)
    it = [(tr((0, -8.31, z)), (12.6, 0.04, 0.08)) for z in (0.42, 1.28)] + [(tr((s * 6.285, -1.6, z)), (0.04, 13.4, 0.08)) for z in (0.42, 1.28) for s in (-1, 1)]
    BZ.boxes("hc_frail", it, m["hc_plank"], par)
    me = []
    for i in range(3):
        g = random.Random(30 + i)
        bm = MC.bare_tree(dict(mbark=m["hc_tree"]), 6.0, 40 + i)
        me.append(bm)
        o = D.merged("hc_trees", bm, [(-10 + 5.5 * k + g.uniform(-1.5, 1.5) + 1.8 * i, -11.5 - g.uniform(0, 6), -0.2, g.uniform(0.75, 1.25), g.uniform(0, 6.3), 0) for k in range(5)] + [(s * g.uniform(8.5, 11), g.uniform(-7, 6), -0.2, g.uniform(0.7, 1.1), g.uniform(0, 6.3), 0) for s in (-1, 1)])
        o.parent = par
    for x, y, w, h, t in ((-9.5, -26, 7, 4.4, 0.1), (0.5, -30, 8, 4.8, -0.06), (10.5, -25, 7, 4.2, 0.16)):
        q = H.empty("hc_nb", par)
        q.matrix_world = tr((x, y, 0)) @ rot(t, 4, "Z")
        bx("hc_nbw", (0, 0, h / 2), (w, 6, h), m["hc_brick2"], q, 0.0)
        E.solid("hc_nbr", [(-w / 2 - 0.3, 3.4, h - 0.1), (w / 2 + 0.3, 3.4, h - 0.1), (w / 2 + 0.3, 0, h + 2.4), (-w / 2 - 0.3, 0, h + 2.4), (-w / 2 - 0.3, -3.4, h - 0.1), (w / 2 + 0.3, -3.4, h - 0.1)], [(0, 1, 2, 3), (3, 2, 5, 4)], m["hc_slate"], q, False)
        for sx in (-1, 1):
            E.solid("hc_nbg", [(sx * w / 2, 3, h - 0.02), (sx * w / 2, -3, h - 0.02), (sx * w / 2, 0, h + 2.2)], [(0, 1, 2)], m["hc_brick2"], q, False)
            bx("hc_nbl", (sx * w * 0.24, 3.012, h * 0.62), (0.9, 0.02, 1.1), m["hc_pane"], q, 0.0)
        bx("hc_nbc", (w * 0.3, 0.4, h + 2.6), (0.7, 0.5, 1.4), m["hc_brick2"], q, 0.0)


COOP = V3((3.55, 1.65, 0.0))


def coop(m, par):
    """The hen house: a plum box on legs with a round hole and a ladder. It looks to the hole."""
    e = H.empty("hc_coop", par)
    e.matrix_world = tr(COOP) @ rot(math.atan2(COOP.x, COOP.y) + PI + PI, 4, "Z")
    p = [(-0.55, 0.42), (0.55, 0.42), (0.55, 1.16), (0, 1.52), (-0.55, 1.16)]
    A.flat("hc_cf", p, [[(0.16 * C(a), 0.76 + 0.19 * S(a)) for a in [2 * PI * i / 30 for i in range(30)]]], 0.03, m["hc_plum"], e, -0.42, 0.002)
    A.flat("hc_cb", p, [], 0.03, m["hc_plum"], e, 0.42, 0.002)
    for s in (-1, 1):
        bx("hc_cs", (s * 0.55, 0, 0.79), (0.03, 0.84, 0.76), m["hc_plum"], e, 0.0)
        o = bx("hc_cr", (0, 0, 0), (0.78, 1.10, 0.04), m["hc_slate"], e, 0.004)
        o.matrix_local = tr((s * 0.32, 0, 1.345)) @ rot(s * 0.585, 4, "Y")
        for y in (-0.36, 0.36):
            bx("hc_cl", (s * 0.50, y, 0.22), (0.06, 0.06, 0.46), m["hc_white"], e, 0.004)
    bx("hc_cfl", (0, 0, 0.43), (1.1, 0.84, 0.03), m["hc_plum"], e, 0.0)
    o = bx("hc_lad", (0, 0, 0), (0.24, 0.92, 0.022), m["hc_plank"], e, 0.003)
    o.matrix_local = tr((0, -0.80, 0.235)) @ rot(0.50, 4, "X")
    for i in range(7):
        q = bx("hc_ladr", (0, 0, 0), (0.24, 0.022, 0.018), m["hc_white"], e, 0.0)
        q.matrix_local = tr((0, -0.80, 0.235)) @ rot(0.50, 4, "X") @ tr((0, -0.38 + 0.125 * i, 0.018))
    K.text("hc_name", "HENRIETTA", 0.115, m["hc_white"], (0, -0.439, 1.08), (PI / 2, 0, 0), e, 0.002)
    return e


# ---------------------------------------------------------------- the shaft
def wide(z):
    """How wide the shaft is at the depth z (< 0), against the hole."""
    return 1 + 0.34 * sm(-z / 2.6) + 0.10 * S(1.1 * z) * min(1, -z / 2)


def shaft(m, par):
    na, nz = 110, 190
    P = []
    zs = -14.0 * np.linspace(0, 1, nz) ** 1.25
    for z in zs:
        for i in range(na):
            a = 2 * PI * i / na
            q = 0.13 * noise.noise((2.1 * C(a), 2.1 * S(a), 1.1 * z)) + 0.055 * noise.noise((6 * C(a), 6 * S(a), 4.5 * z)) + 0.020 * noise.noise((17 * C(a), 17 * S(a), 14 * z))
            r = rim(a) * wide(z) + q * min(1, -z * 3) + 0.014 * max(0, 1 + z * 9)
            P.append((r * C(a), r * S(a), float(z) - 0.036))
    F = [(j * na + i, (j + 1) * na + i, (j + 1) * na + (i + 1) % na, j * na + (i + 1) % na) for j in range(nz - 1) for i in range(na)]
    o = E.solid("hc_shaft", P, F, m["hc_wall"], par)
    r = np.random.default_rng(6)
    L = []
    for _ in range(64):                                         # roots that hang into it
        a, z = r.uniform(0, 2 * PI), -0.10 - 3.4 * r.random() ** 1.6
        R0 = rim(a) * wide(z)
        p, d = np.array((R0 * 1.06 * C(a), R0 * 1.06 * S(a), z)), np.array((-C(a), -S(a), -0.4))
        W, Ln = [p.copy()], r.uniform(0.10, 0.42)
        for _k in range(12):
            d = d + np.array((r.normal(0, 0.28), r.normal(0, 0.28), -0.30 + r.normal(0, 0.18)))
            d /= np.linalg.norm(d)
            p = p + d * Ln / 12
            rr = math.hypot(p[0], p[1])
            if rr < R0 * 0.72:
                p[:2] *= R0 * 0.72 / rr
            W.append(p.copy())
        L.append(W)
    for i, (a, b) in enumerate(((0, 22), (22, 46), (46, 64))):
        E.tubes(f"hc_roots{i}", L[a:b], (0.0075, 0.0045, 0.0026)[i], m["hc_rootm"], par, 6)
    me = pebble(8, m["hc_rock"])
    it = []
    for _ in range(170):
        a, z = r.uniform(0, 2 * PI), -0.35 - 13.2 * r.random()
        R0 = rim(a) * wide(z) + 0.02
        it.append((R0 * C(a), R0 * S(a), z, float(r.uniform(0.03, 0.12)), float(r.uniform(0, 6.3)), float(r.uniform(0, 3))))
    D.merged("hc_stones", me, it).parent = par
    return o


# ---------------------------------------------------------------- the beanstalk
def _uni(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


class Vine:
    """Three strands twisted round one line, with leaves, pods and curly tendrils. The line is given anew for every picture, so it can grow, shake and be pulled through the hole.
    set(P, s, side, ...): P (n, 3) the line, s (n,) metres along the plant (0 = root), side = a direction that is never along the line."""

    def __init__(self, m, name, n=320, R=0.052, r=0.047, L=16.0, leaves=70, size=0.27, pods=12, tend=14, seed=1, first=0.25, turn=1.15, spread=(0, 1)):
        self.n, self.R, self.r, self.turn = n, R, r, turn
        q = np.random.default_rng(seed)
        kk = self.k = 14
        F = []
        for st in range(3):
            b = st * n * kk
            i, j = np.meshgrid(np.arange(kk), np.arange(n - 1))
            F.append(np.stack([b + j * kk + i, b + j * kk + (i + 1) % kk, b + (j + 1) * kk + (i + 1) % kk, b + (j + 1) * kk + i], -1).reshape(-1, 4))
        a = 2 * PI * np.arange(kk) / kk
        self.ca, self.sa = np.cos(a) * (1 + 0.10 * np.cos(5 * a)), np.sin(a) * (1 + 0.10 * np.cos(5 * a))
        self.ph = q.uniform(0, 6.3, (3, 4))
        rib = 0.80 + 0.28 * np.cos(5 * a)
        base = np.array((0.085, 0.215, 0.048))
        col = base * (rib[None, None, :, None] * (1 + 0.22 * np.sin(np.linspace(0, 90, n))[None, :, None, None] * q.uniform(0.3, 1, (3, 1, 1, 1))) * np.ones((3, n, kk, 1))) * (1 + q.normal(0, 0.06, (3, n, kk, 1)))
        self.o = self._new(name + "_st", np.zeros((3 * n * kk, 3)), np.concatenate(F), col.reshape(-1, 3), m["hc_stalk"])
        self.col0 = col.reshape(-1, 3)
        # one leaf: a heart with a point, folded along the middle; lies in x (across) and y (along), root at 0
        nu, nv = 17, 11
        u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing="ij")
        w = 0.44 * np.sin(PI * np.clip(u, 0, 1) ** 0.62) ** 0.85 * (1 - 0.10 * u) + 0.004
        X, Y = v * w, u * 1.0 - 0.16 * np.abs(v) ** 2.2 * (1 - u) ** 3 * 1.6
        Z = 0.13 * np.abs(v) ** 1.4 * w * 2 - 0.30 * u ** 2.2 + 0.018 * np.sin(9 * u - 5 * np.abs(v)) * np.abs(v)
        vein = np.exp(-(v * w / 0.012) ** 2) + 0.55 * np.exp(-((np.sin(PI * (6.5 * (u - 0.42 * np.abs(v) * w * 1.2)))) / 0.16) ** 2) * (np.abs(v) < 0.93)
        tone = np.array((0.070, 0.215, 0.040)) + np.clip(vein, 0, 1)[..., None] * np.array((0.090, 0.150, 0.045))
        i, j = np.meshgrid(np.arange(nv - 1), np.arange(nu - 1))
        lf = np.stack([j * nv + i, j * nv + i + 1, (j + 1) * nv + i + 1, (j + 1) * nv + i], -1).reshape(-1, 4)
        st = 0.30                                               # its stem
        self.leafT = np.stack([X, Y + st, Z + 0.10 * st], -1).reshape(-1, 3)
        T, Fl, Cl = [self.leafT], [lf], [tone.reshape(-1, 3)]
        P = np.array([(0, st * q_, 0.10 * st * q_ ** 0.6) for q_ in np.linspace(0, 1.06, 7)])
        b = len(self.leafT)
        for q_ in P:
            T.append(np.array([(0.020 * C(t), q_[1], q_[2] + 0.020 * S(t)) for t in 2 * PI * np.arange(6) / 6]))
        i, j = np.meshgrid(np.arange(6), np.arange(6))
        Fl.append(np.stack([b + j * 6 + i, b + j * 6 + (i + 1) % 6, b + (j + 1) * 6 + (i + 1) % 6, b + (j + 1) * 6 + i], -1).reshape(-1, 4)), Cl.append(np.tile((0.110, 0.260, 0.060), (42, 1)))
        self.leaf = self._many(name + "_lf", np.concatenate(T), np.concatenate(Fl), np.concatenate(Cl), leaves, m["hc_leaf"], q)
        # a pod: hangs down -z from 0
        nu, nv = 30, 12
        u = np.linspace(0, 1, nu)
        rad = 0.060 * np.sin(PI * np.clip(u, 0, 1) ** 0.8) ** 0.5 * (1 + 0.16 * np.sin(2 * PI * 5 * u - 1.2) * np.sin(PI * u)) + 0.004
        t = 2 * PI * np.arange(nv) / nv
        X = np.stack([rad[:, None] * np.cos(t), 0.62 * rad[:, None] * np.sin(t) - 0.10 * (u ** 2)[:, None], -(0.10 + u)[:, None] * np.ones(nv)], -1).reshape(-1, 3)
        i, j = np.meshgrid(np.arange(nv), np.arange(nu - 1))
        pf = np.stack([j * nv + i, (j + 1) * nv + i, (j + 1) * nv + (i + 1) % nv, j * nv + (i + 1) % nv], -1).reshape(-1, 4)
        self.pod = self._many(name + "_pd", X, pf, np.tile((0.170, 0.360, 0.075), (len(X), 1)), pods, m["hc_stalk"], q)
        # a tendril: a spring that gets narrower
        u = np.linspace(0, 1, 60)
        Pc = np.stack([0.10 * (1 - 0.6 * u) * np.sin(16 * u) * np.minimum(1, 5 * u), 0.55 * u + 0.05 * np.sin(5 * u), 0.10 * (1 - 0.6 * u) * np.cos(16 * u) * np.minimum(1, 5 * u) - 0.25 * u ** 2], -1)
        T, d = [], _uni(np.gradient(Pc, axis=0))
        a_ = _uni(np.cross(d, (0.3, 0.2, 1.0)))
        b_ = np.cross(d, a_)
        for c in 2 * PI * np.arange(5) / 5:
            T.append(Pc + (a_ * C(c) + b_ * S(c)) * (0.016 * (1 - 0.7 * u))[:, None])
        X = np.stack(T, 1).reshape(-1, 3)
        i, j = np.meshgrid(np.arange(5), np.arange(59))
        tf = np.stack([j * 5 + i, j * 5 + (i + 1) % 5, (j + 1) * 5 + (i + 1) % 5, (j + 1) * 5 + i], -1).reshape(-1, 4)
        self.tdr = self._many(name + "_td", X, tf, np.tile((0.140, 0.320, 0.070), (len(X), 1)), tend, m["hc_stalk"], q)
        self.sl = [np.sort(first + (L - first) * (np.arange(k) + q.uniform(0.1, 0.9, k)) / max(1, k)) for k in (leaves, pods, tend)]
        self.al = [q.uniform(0, 0.8, k) + 2.4 * np.arange(k) for k in (leaves, pods, tend)]
        self.kl = [size * q.uniform(0.70, 1.25, leaves), size * q.uniform(0.75, 1.15, pods), size * q.uniform(0.7, 1.2, tend)]
        self.L = L
        self.hide()

    def _new(self, nm, V_, F, C_, mt):
        o = bpy.data.objects.new(nm, GN.tonemesh(nm, V_, F, C_, mt))
        bpy.context.scene.collection.objects.link(o)
        return o

    def _many(self, nm, T, F, C_, k, mt, q):
        nT = len(T)
        FF = (F[None] + (np.arange(k) * nT)[:, None, None]).reshape(-1, 4)
        CC = (C_[None] * q.uniform(0.75, 1.25, (k, 1, 1))).reshape(-1, 3)
        return self._new(nm, np.zeros((k * nT, 3)), FF, CC, mt), T

    def objs(self):
        return [self.o, self.leaf[0], self.pod[0], self.tdr[0]]

    def hide(self):
        show(self.objs(), False)

    def set(self, P, s, side, grow=99.0, t=0.0, wind=0.03, thick=1.0, up=(0, 0, 1), keep=None):
        """grow: how long the plant is now. keep(s, d) -> 0..1 size of the leaves there; d = the way each of them points."""
        show(self.objs(), True)
        P, s = np.asarray(P, float), np.asarray(s, float)
        n = self.n
        assert len(P) == n
        T = _uni(np.gradient(P, axis=0))
        N_ = _uni(np.cross(T, np.asarray(side, float)))
        B_ = np.cross(T, N_)
        rk = np.clip((grow - s) / 0.9, 0.0, 1.0) ** 0.55 * thick
        rk = np.maximum(rk, 0.02)
        k = self.k
        X = np.zeros((3, n, k, 3))
        for i in range(3):
            f = 2 * PI * (i / 3 + self.turn * s) + 0.35 * np.sin(1.7 * s + self.ph[i, 0])
            off = self.R * rk * (1 + 0.18 * np.sin(2.6 * s + self.ph[i, 1]))
            c = P + N_ * (off * np.cos(f))[:, None] + B_ * (off * np.sin(f))[:, None]
            r = self.r * rk * (1 + 0.15 * np.sin(3.4 * s + self.ph[i, 2]))
            X[i] = c[:, None] + r[:, None, None] * (N_[:, None] * self.ca[None, :, None] + B_[:, None] * self.sa[None, :, None])
        self._co(self.o, X)
        for (o, T_), sl, al, kl, kind in zip((self.leaf, self.pod, self.tdr), self.sl, self.al, self.kl, (0, 1, 2)):
            if not len(sl):
                continue
            p = np.stack([np.interp(sl, s, P[:, j]) for j in range(3)], 1)
            nn = _uni(np.stack([np.interp(sl, s, N_[:, j]) for j in range(3)], 1))
            bb = _uni(np.stack([np.interp(sl, s, B_[:, j]) for j in range(3)], 1))
            tt = np.cross(nn, bb)
            d = nn * np.cos(al)[:, None] + bb * np.sin(al)[:, None]
            g = np.clip((grow - sl) / 0.75, 0, 1)
            size = kl * (g * g * (3 - 2 * g)) * ((sl >= s[0]) & (sl <= s[-1]))
            if keep is not None:
                size = size * keep(sl, d)
            U_ = np.asarray(up, float)
            if kind == 1:                                       # hangs
                z = _uni(U_ + 0.10 * d + wind * np.stack([np.sin(1.3 * t + al), np.cos(1.1 * t + 2 * al), 0 * al], 1))
                x = _uni(np.cross(d, z))
                y = np.cross(z, x)
            else:
                y = _uni(d + tt * 0.25 + U_ * (0.10 + wind * np.sin(1.9 * t + 3 * al))[:, None])
                x = _uni(np.cross(y, U_ + 0.25 * d))
                z = np.cross(x, y)
            root = p + d * (self.R * 0.9 * np.interp(sl, s, rk))[:, None]
            Fm = np.stack([x, y, z], 1)                         # rows = axes
            self._co(o, root[:, None] + size[:, None, None] * np.einsum("ij,kjl->kil", T_, Fm))

    @staticmethod
    def _co(o, X):
        o.data.vertices.foreach_set("co", np.asarray(X, np.float32).ravel())
        o.data.update()


def _spline(K_, n=400):
    K_ = np.asarray(K_, float)
    return SA.catmull(K_, n)


_ARCH = _spline([(ROOT.x + 0.02, ROOT.y + 0.03, -0.55), (ROOT.x, ROOT.y, -0.05), (ROOT.x + 0.05, ROOT.y + 0.02, 0.38), (ROOT.x - 0.10, ROOT.y - 0.04, 0.80), (0.42, 0.17, 1.00), (0.10, 0.05, 0.78), (0.0, 0.0, 0.25), (0.01, -0.01, -0.45), (0.0, 0.0, -1.2)], 500)
_AS = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_ARCH, axis=0), axis=1))])
SIDE = _uni(np.array((-ROOT.y, ROOT.x, 0.0)))
S_SOIL = float(np.interp(-0.02, _ARCH[:150, 2], _AS[:150]))     # metres along the line where it leaves the soil
S_RIM = float(_AS[np.argmin(np.abs(_ARCH[250:, 2])) + 250])     # where it passes the edge of the hole


def line(s):
    """Where the stalk is, s metres along: out of the soil, over the edge, down."""
    s = np.asarray(s, float)
    P = np.stack([np.interp(s, _AS, _ARCH[:, j]) for j in range(3)], -1)
    dn = np.maximum(0.0, s - _AS[-1])
    z = P[..., 2] - dn
    k = np.clip((-z - 0.6) / 2.5, 0, 1)
    P[..., 2] = z
    P[..., 0] += k * 0.10 * np.sin(0.75 * z + 0.4)
    P[..., 1] += k * 0.10 * np.sin(0.58 * z + 1.9)
    return P


def _clear(what, z):
    """For Vine.set: which leaves are left out."""
    def keep(s, d):
        h, k = z(np.asarray(s, float)), np.ones(len(s))
        for a, b, way, much in what:
            w = np.array((way[0], way[1], 0.0)) / math.hypot(*way)
            k[(h > a) & (h < b) & (d @ w > much)] = 0.0
        return k
    return keep


class Stalk(Vine):
    """Ours. put(t, grow, shake, pull, deep): shake 0..1 how hard somebody chops, pull: metres of it that have already gone down the hole."""

    def __init__(self, m):
        super().__init__(m, "hc_v", 420, 0.050, 0.046, 17.5, 78, 0.27, 13, 18, 4, 0.62)
        q = np.random.default_rng(3)                            # the roots, for when it comes out
        L = []
        for _ in range(26):
            a, p, d = q.uniform(0, 6.3), np.zeros(3), np.array((q.normal(0, 0.8), q.normal(0, 0.8), -1.0))
            W = [p.copy()]
            for _k in range(9):
                d = _uni(d + np.array((q.normal(0, 0.45), q.normal(0, 0.45), -0.15 + q.normal(0, 0.25))))
                p = p + d * q.uniform(0.02, 0.05)
                W.append(p.copy())
            L.append(W)
        self.rt = E.tubes("hc_vroot", L, 0.0065, m["hc_rootm"], None, 6)
        self.rt.matrix_world = FAR

    def objs(self):
        return super().objs() + ([self.rt] if hasattr(self, "rt") else [])

    def put(self, t=0.0, grow=99.0, shake=0.0, pull=0.0, wind=0.03, end=17.0, slack=0.0, clear=()):
        """clear: ((z from, z to, (x, y), how much), ...): no leaves between these heights that point that way (somebody hangs there, or we look through)."""
        s = np.linspace(0.0, min(end, grow + 0.05), self.n)
        P = line(s + pull)
        if shake:
            w = np.exp(-((s + pull - S_RIM + 0.5) / 1.6) ** 2)
            P = P + np.stack([0.030 * np.sin(37 * t + 2 * s), 0.030 * np.sin(31 * t + 2.4 * s + 1), 0.022 * np.sin(43 * t + s)], 1) * (shake * (0.35 + 0.65 * w))[:, None]
        if slack:
            w = np.exp(-((s + pull - S_RIM + 1.0) / 0.8) ** 2)
            P[:, 2] -= slack * 0.35 * w
        self.set(P, s, SIDE, grow, t, wind, 1.0, keep=_clear(clear, lambda q: line(q + pull)[:, 2]) if clear else None)
        if pull > 0.02:
            M_ = V3(P[0])
            d = V3(P[0] - P[3]).normalized()
            self.rt.matrix_world = tr(M_) @ (-d).to_track_quat("Z", "Y").to_matrix().to_4x4()
            self.rt.hide_render = False
        else:
            self.rt.matrix_world = FAR
        return P


# ---------------------------------------------------------------- the things they want
class Watch:
    """Dad's gold watch with its chain. It lies in x, y, the face up, the crown to +Y. set(M, chain=[points in the world] or None, hour)."""
    R = 0.029

    def __init__(self, m):
        e = self.root = H.empty("hc_watch")
        R = self.R
        lathe("hc_wcase", [(0.0001, -0.0065), (R * 0.72, -0.0062), (R * 0.98, -0.0035), (R * 1.06, 0.0), (R * 1.04, 0.0030), (R * 0.96, 0.0048), (R * 0.90, 0.0040), (R * 0.89, 0.0020), (0.0001, 0.0020)], m["hc_gold"], e, (0, 0, 0), 72)
        q = K.disc("hc_wface", R * 0.885, m["hc_face"], e, 0.0, 0.0006, 64)
        q.location.z = 0.0022
        for i in range(12):
            a = PI / 2 - 2 * PI * (i + 1) / 12
            K.text("hc_wnum", ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII")[i], 0.0070, m["hc_ink"], (R * 0.70 * C(a), R * 0.70 * S(a), 0.0030), (0, 0, a - PI / 2), e, 0.0001)
        BZ.boxes("hc_wtick", [(rot(2 * PI * i / 60, 4, "Z") @ tr((0, R * 0.845, 0.0030)), (0.0004, 0.0014, 0.0002)) for i in range(60)], m["hc_ink"], e)
        self.hd = []
        for L, w, z in ((0.50, 0.0016, 0.0036), (0.78, 0.0011, 0.0040)):
            h = H.empty("hc_whand", e, (0, 0, z))
            bx("hc_whm", (0, R * L * 0.42, 0), (w, R * L * 1.12, 0.0003), m["hc_ink"], h, 0.0)
            self.hd.append(h)
        lathe("hc_wcrown", [(0.0001, 0.0), (0.0030, 0.0002), (0.0044, 0.0020), (0.0044, 0.0058), (0.0026, 0.0074), (0.0001, 0.0076)], m["hc_gold"], e, (0, 0, 0), 24).matrix_local = tr((0, R * 1.05, 0)) @ rot(-PI / 2, 4, "X")
        self.ring = A_ring("hc_wring", 0.0068, 0.0010, m["hc_gold"], e)
        self.ring.location = (0, R * 1.05 + 0.0115, 0)
        self.top = V3((0, R * 1.05 + 0.018, 0))
        self.ch = SA.Line(dict(m, sa_rope=m["hc_gold"]), "hc_chain", 90, 0.0011)
        self.set()

    def objs(self):
        return [o for o in fam(self.root) if o.type != "EMPTY"]

    def set(self, M=None, chain=None, hour=7.2):
        self.root.matrix_world = FAR if M is None else M
        self.hd[0].rotation_euler.z, self.hd[1].rotation_euler.z = -2 * PI * hour / 12, -2 * PI * (hour % 1)
        self.ch.set() if chain is None else self.ch.set(chain)


def A_ring(name, R, r, m, par, n=40, k=10):
    """A ring that lies flat."""
    P = [((R + r * C(b)) * C(a), (R + r * C(b)) * S(a), r * S(b)) for a in [2 * PI * i / n for i in range(n)] for b in [2 * PI * j / k for j in range(k)]]
    return E.solid(name, P, [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)], m, par)


def radio(m, name="hc_rad"):
    """Grandma's wooden radio, rounded at the top like a church window. Stands on z = 0, looks to -Y, 0.30 wide, 0.36 high. Returns its empty."""
    e = H.empty(name)
    w, h, d = 0.150, 0.360, 0.090
    out = [(-w, 0.0), (w, 0.0), (w, 0.14)] + [(w * C(a) ** 0.82 if C(a) > 0 else -w * abs(C(a)) ** 0.82, 0.14 + (h - 0.14) * S(a) ** 0.90) for a in np.linspace(0.02, PI - 0.02, 40)] + [(-w, 0.14)]
    sh = lambda k, dz=0.0: [(x * k, 0.18 + (z - 0.18) * k + dz) for x, z in out]    # noqa: E731
    D.loft(name + "_box", [[(x, y, z) for x, z in sh(k)] for y, k in ((-d + 0.004, 0.985), (-d + 0.010, 1.0), (d - 0.010, 1.0), (d, 0.97))], m["hc_walnut"], e)
    hole = [(0.108 * C(a), 0.222 + 0.092 * S(a)) for a in np.linspace(0, 2 * PI, 44, endpoint=False)]
    win = [(0.074 * x, 0.082 + 0.024 * z) for x, z in ((-1, -1), (1, -1), (1, 0.4), (0.8, 1), (-0.8, 1), (-1, 0.4))]
    A.flat(name + "_front", sh(0.93), [hole, win], 0.010, m["hc_walnutx"], e, -d - 0.002, 0.002)
    q = K.disc(name + "_cl", 0.114, m["hc_cloth"], e, 0.0, 0.001, 48)
    q.matrix_local = tr((0, -d - 0.0005, 0.222)) @ rot(PI / 2, 4, "X")
    bx(name + "_dial", (0, -d - 0.0005, 0.082), (0.150, 0.002, 0.050), m["hc_dial"], e, 0.0)
    for i in range(9):
        bx(name + "_tk", (-0.060 + 0.015 * i, -d - 0.0022, 0.074 + 0.004 * (i % 2)), (0.0012, 0.0008, 0.014 + 0.008 * (i % 2)), m["hc_ink"], e, 0.0)
    bx(name + "_nd", (0.016, -d - 0.0030, 0.083), (0.0016, 0.0008, 0.040), m["hc_comb"], e, 0.0)
    L = []                                                      # the fretwork: a sunrise
    for a in np.linspace(0.10, PI - 0.10, 9):
        L.append([(0.020 * C(a), -d - 0.006, 0.150 + 0.020 * S(a)), (0.130 * C(a), -d - 0.006, 0.150 + 0.170 * S(a))])
    L = [[p for p in ln] for ln in L]
    for ln in L:
        a, b = V3(ln[0]), V3(ln[1])
        while (b.x / 0.112) ** 2 + ((b.z - 0.222) / 0.096) ** 2 > 1:
            b = a.lerp(b, 0.97)
        ln[1] = tuple(b)
    E.tubes(name + "_fret", L, 0.0042, m["hc_walnutx"], e, 8)
    D.loft(name + "_sun", [[(r * C(a), -d + y, 0.150 + r * S(a)) for a in np.linspace(0, PI, 20)] for y, r in ((-0.001, 0.028), (-0.008, 0.027), (-0.010, 0.020))], m["hc_walnutx"], e)
    for x in (-0.108, 0.108):
        q = lathe(name + "_kn", [(0.0001, 0.020), (0.012, 0.0195), (0.0155, 0.016), (0.0165, 0.004), (0.0165, 0.0)], m["hc_knob"], e, (0, 0, 0), 30, True)
        q.matrix_local = tr((x, -d - 0.006, 0.082)) @ rot(PI / 2, 4, "X")
    bx(name + "_ft", (0, 0, 0.008), (0.325, 0.205, 0.016), m["hc_walnutx"], e, 0.004)
    e.matrix_world = FAR
    return e


class Hen:
    """Henrietta: buff feathers, a red comb, very little patience. set(M, ...) like salar.Bird but in her own size (0.45 high)."""
    K_ = 0.40

    def __init__(self, m, name="hen"):
        class Knob:
            default_value = 0.0
        mm = dict(m, sa_plate=m["hc_plate"], sa_core=m["hc_core"], sa_corek=Knob(), sa_platek=Knob(), sa_eye=m["hc_heye"], sa_eyek=Knob(), sa_beak=m["hc_beak"], sa_leg=m["hc_leg"], sa_claw=m["hc_leg"], sa_pup=m["bi_eye"], sa_lid=m["hc_comb"], sa_nug=m["hc_gold"], sa_tongue=m["hc_comb"])
        self.b = SA.Bird(mm, name, 11)
        h = self.b.head
        for o in list(fam(h)):                                  # a hen has a comb, not a crown
            if o.name.startswith((name + "_cr", name + "_nug", name + "_wire", name + "_coin")) and o.type != "EMPTY":
                bpy.data.objects.remove(o)
        self.b.nug = H.empty(name + "_nugg", h)
        for o in list(h.children_recursive):                    # a short beak
            if o.type == "MESH" and o.name.startswith((name + "_up", name + "_lo")):
                lo = o.name.startswith(name + "_lo")
                y0 = max(v.co.y for v in o.data.vertices)
                for v in o.data.vertices:
                    v.co = (v.co.x * 0.80, y0 + (v.co.y - y0) * (0.50 if lo else 0.46), v.co.z * (0.72 if lo else 0.74))
        u, v = np.meshgrid(np.linspace(0, 1, 70), np.linspace(0, 1, 12), indexing="ij")
        hh = 0.016 + 0.052 * np.sin(PI * np.clip(u, 0, 1)) ** 0.7 * (0.55 + 0.45 * np.abs(np.sin(PI * u * 4.5)) ** 0.6)
        c = SA.gridfast(name + "_comb", 0.004 * np.sin(8 * u) * v, -0.066 + 0.120 * u + 0.022 * u * v, 0.046 + hh * v - 0.010, m["hc_comb"], None)
        c.parent = h
        q = c.modifiers.new("t", "SOLIDIFY")
        q.thickness, q.offset = 0.011, 0.0
        for s in (-1, 1):
            rows = []
            for q in np.linspace(0, 1, 16):
                k = float(np.interp(q, (0, 0.15, 0.62, 0.88, 1.0), (0.005, 0.010, 0.020, 0.015, 0.002)))
                rows.append([(s * (0.016 + 0.004 * q) + C(a) * k * 0.42, -0.060 + S(a) * k, -0.022 - 0.060 * q) for a in [2 * PI * i / 18 for i in range(18)]])
            D.loft(name + "_wat", rows, m["hc_comb"], h)
        self.hide()

    def objs(self):
        return self.b.objs()

    def hide(self):
        self.b.hide()

    def set(self, M, **kw):
        kw = dict(dict(full=0.95, glow=0.0, eyes=0.0, power=0.0, head=(0, -0.36, 0.98)), **kw)
        self.b.set(M @ Matrix.Scale(self.K_, 4), **kw)
        self.b.lamp.data.energy = self.b.lamp2.data.energy = 0


class Book:
    """The old book, open: the fold along Y at x = 0, lies on z = 0. Pages 0.20 x 0.27 each."""
    W, HT = 0.200, 0.275

    def __init__(self, m):
        e = self.root = H.empty("hc_book")
        W, h = self.W, self.HT
        n, z = 24, lambda u: 0.012 + 0.020 * (1 - (1 - u) ** 2.4) * (1 - 0.55 * u) - 0.010 * (1 - u) ** 8
        for s in (-1, 1):
            P, UV = [], []
            for i in range(n + 1):
                u = i / n
                P.append([(s * W * u, -h / 2, z(u)), (s * W * u, h / 2, z(u))])
                UV.append([(0.5 + s * 0.5 * u, 0.0), (0.5 + s * 0.5 * u, 1.0)])
            BLsheet("hc_bpage", P, UV, m["hc_page"], e)
            rows = [[(s * W * u, y, 0.004), (s * (W + 0.002) * u, y, z(u) - 0.0006)] for u in np.linspace(0, 1, n + 1) for y in (0,)]
            for y in (-h / 2, h / 2):                           # the edge of the block
                v = [p for a, b in rows for p in ((a[0], y, a[2]), (b[0], y, b[2]))]
                E.solid("hc_bedge", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], m["hc_leafs"], e, False)
            E.solid("hc_bside", [(s * W, -h / 2, 0.004), (s * W, h / 2, 0.004), (s * W, h / 2, z(1) - 0.0006), (s * W, -h / 2, z(1) - 0.0006)], [(0, 1, 2, 3)], m["hc_leafs"], e, False)
            bx("hc_bcov", (s * (W / 2 + 0.004), 0, 0.0015), (W + 0.012, h + 0.016, 0.004), m["hc_cover"], e, 0.001)
        e.matrix_world = FAR

    def objs(self):
        return [o for o in fam(self.root) if o.type != "EMPTY"]


def BLsheet(name, P, UV, m, par):
    import belle as BL
    return BL.sheet(name, P, UV, m, par)


def bean(m, name="hc_bn"):
    """One bean, 17 mm long, along x."""
    rows = []
    for j in range(15):
        b = PI * j / 14
        rows.append([(-0.0088 * C(b), 0.0052 * S(b) * C(a) + 0.0026 * (C(b) ** 2) * 0.9, 0.0040 * S(b) * S(a)) for a in [2 * PI * i / 18 for i in range(18)]])
    return D.loft(name, rows, m["hc_bean"], None)


def spade(m):
    """A garden spade: the blade's edge at z = 0, the handle's top at z = 1.04; the blade looks to -Y."""
    e = H.empty("hc_spade")
    rows = []
    for z, w in ((0.0, 0.050), (0.012, 0.072), (0.05, 0.088), (0.24, 0.092), (0.265, 0.086)):
        rows.append([(x * w, -0.004 + 0.018 * (x * x), z) for x in np.linspace(-1, 1, 12)] + [(x * w, 0.002 + 0.018 * (x * x), z) for x in np.linspace(1, -1, 12)])
    D.loft("hc_spb", rows, m["hc_steel"], e)
    D.tube("hc_spn", [V3((0, 0.002, 0.20)), V3((0, 0.004, 0.28)), V3((0, 0.006, 0.40))], 0.017, m["hc_steel"], e)
    D.tube("hc_sph", [V3((0, 0.006, 0.36)), V3((0, 0.006, 0.65)), V3((0, 0.004, 0.94))], 0.0155, m["hc_ash"], e)
    E.tubes("hc_spg", [[(0, 0.004, 0.92), (-0.050, 0.004, 1.00), (-0.050, 0.004, 1.035)], [(0, 0.004, 0.92), (0.050, 0.004, 1.00), (0.050, 0.004, 1.035)]], 0.0095, m["hc_steel"], e, 10)
    D.tube("hc_spt", [V3((-0.058, 0.004, 1.035)), V3((0, 0.004, 1.035)), V3((0.058, 0.004, 1.035))], 0.0135, m["hc_ash"], e)
    e.matrix_world = FAR
    return e


# ---------------------------------------------------------------- us
def boots(p, m, key, high=0.27, k=1.0):
    MC.boots(p, m, key, high)


def roundstripes(name, cols, n, bump=0.4, wob=0.05):
    """n pairs of stripes that run down a sleeve, a leg or a jacket, counted round its own axis: no broad patch at the side. The way each point looks from that axis is in the attribute "round"."""
    m = D.mat(name, cols[0], 0.95, tuple(q * 0.8 for q in cols[0]), 160, bump)
    nt = m.node_tree
    N, ln, p = nt.nodes.new, nt.links.new, nt.nodes["Principled BSDF"]
    ab, tc, sp, no = N("ShaderNodeAttribute"), N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeTexNoise")
    ab.attribute_name = "round"
    at, mu, ad, fr, rp = N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeValToRGB")
    at.operation, mu.operation, ad.operation, fr.operation = "ARCTAN2", "MULTIPLY", "MULTIPLY_ADD", "FRACT"
    ln(ab.outputs["Vector"], sp.inputs[0]), ln(tc.outputs["Object"], no.inputs["Vector"])
    no.inputs["Scale"].default_value = 14.0
    ln(sp.outputs["X"], at.inputs[0]), ln(sp.outputs["Y"], at.inputs[1])
    ln(at.outputs[0], mu.inputs[0])
    mu.inputs[1].default_value = n / (2 * PI)
    ln(no.outputs["Fac"], ad.inputs[0]), ln(mu.outputs[0], ad.inputs[2])
    ad.inputs[1].default_value = wob
    ln(ad.outputs[0], fr.inputs[0]), ln(fr.outputs[0], rp.inputs[0])
    rp.color_ramp.interpolation = "CONSTANT"
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (*cols[0], 1), 0.5, (*cols[1], 1)
    ln(rp.outputs[0], p.inputs["Base Color"])
    return m


def wrapped(objs, keys, cols, period, tubes=(), tube=0.044):
    """Every sleeve, leg and jacket among objs whose cloth is one of keys (material names) gets stripes round its own axis. tubes: sleeves that are laid anew for every picture (vitrine.Tube), about that thick."""
    got = {}
    laid = {q.o.name: q for q in tubes}
    for o in objs:
        if o.type != "MESH" or not o.data.materials or o.data.materials[0] is None or o.data.materials[0].name not in keys:
            continue
        if o.name in laid:
            q = laid[o.name]
            a, rr = 2 * PI * np.tile(np.arange(q.k), q.n) / q.k, tube
            W = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        else:
            P = np.empty(3 * len(o.data.vertices), np.float32)
            o.data.vertices.foreach_get("co", P)
            P = P.reshape(-1, 3)
            lo, hi = P.min(0), P.max(0)
            c, r = (lo + hi) / 2, (hi - lo) / 2
            rr = (r[0] + r[1]) / 2
            if r[2] < 0.8 * rr:
                continue                                        # a collar, a cuff: left as it is
            W = P - c
            W[:, 2] = 0
        o.data.attributes.new("round", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", _uni(W).astype(np.float32).ravel())
        n = max(5, round(2 * PI * rr / period))
        nm = keys[0] + "_r%d" % n
        if nm not in got:
            got[nm] = roundstripes(nm, cols, n)
        o.data.materials[0] = got[nm]


def me_(m):
    """The one who planted the beans: seven, dusty red striped pyjamas, blue rubber boots."""
    real = VI.VA.Head
    VI.VA.Head = lambda nm, mm, par, hr, st, iris, cu: real(nm, mm, par, hr, "boy", iris, False)
    try:
        p = VI._kid(m, "pip", 0.86, "hc_sk", "hc_hd", "hc_nl", "bz_iris", "hc_hair", "hc_pyj", "hc_boot", "hc_pyj", False)
    finally:
        VI.VA.Head = real
    VI._dress(p, m, "hc_pyj", BC.PYJ, "hc_pyjd", 0.0, 0.0, 1.05)
    lathe("pip_nb", [(0.060, 1.298), (0.070, 1.302), (0.072, 1.318), (0.062, 1.324)], m["hc_pyjd"], p.g.root, (0, 0.002, 0), 48, False)
    for i in range(4):
        SA.BY_ball("pip_bt", 0.0085, m["hc_white"], p.g.root, 16, 12).location = (0, -0.146 + 0.012 * (i == 0), 1.215 - 0.105 * i)
    MC.boots(p, m, "hc_boot", 0.30)
    wrapped(p.objs(), ("hc_pyj",), ((0.300, 0.072, 0.070), (0.500, 0.450, 0.430)), 0.036, p.sl)
    return p


def dad_(m):
    """Dad: big, a beard like the man in the book, striped pyjamas, boots he has not laced."""
    p = BA.man(dict(m, bz_nl=m["hc_nl"], bz_grn=m["bz_iris"], bz_boot=m["hc_dboot"]), "dad97", 1.16, (0.420, 0.262, 0.172), "hc_dpyj", "hc_dpyjl", "hc_hair", "deacon", (((0.046, -0.056, -0.034), (0.0060, -0.0030, 0.0010), 0.032), ((-0.046, -0.056, -0.034), (-0.0060, -0.0030, 0.0010), 0.032), ((0.0, -0.085, 0.036), (0, -0.0035, 0.0), 0.026)), 9)
    BA.nohat(p)
    TG.manhair(p, m, "hc_hair", 4, 1, low=0.20)
    TK.fullbeard(p, m, "hc_hair", 5, 6400, low=-0.160)
    wrapped(p.objs(), ("hc_dpyj", "hc_dpyjl"), ((0.070, 0.090, 0.230), (0.470, 0.480, 0.540)), 0.040)
    return p


def sleeve(m, name, s):
    """My arm from my side."""
    import wadi as WD
    return WD.Sleeve(name, dict(m, boyskin=m["hc_hd"], nnail=m["hc_nl"], pyj=m["hc_pyj"], pyja=m["hc_pyj"], band_=m["hc_pyjd"]), s)


# ---------------------------------------------------------------- the people of the hole
def podcap(m, name, par, at, k=1.0, turn=0.0):
    """Half a bean pod, worn like a boat upside down; the stem in front."""
    e = H.empty(name, par, at)
    e.rotation_euler = (0.06, 0, turn)
    n, kk = 46, 26
    out, inn = [], []
    for j in range(n):
        u = j / (n - 1)
        y = -0.165 + 0.345 * u
        w = 0.104 * S(PI * min(1, max(0, u)) ** 0.92) ** 0.62 + 0.003
        h = (0.088 + 0.016 * S(2 * PI * 4 * u - 1.0) * S(PI * u)) * S(PI * u ** 0.92) ** 0.75 + 0.003
        z0 = 0.045 * (2 * u - 1) ** 2 + 0.018 * u
        out.append([(w * C(a), y, z0 + h * S(a) ** 0.85 if S(a) > 0 else z0) for a in np.linspace(0, PI, kk)])
        inn.append([(w * 0.93 * C(a), y, z0 - 0.002 + h * 0.90 * S(a) ** 0.85 if S(a) > 0 else z0 - 0.002) for a in np.linspace(0, PI, kk)])
    D.loft(name + "_o", out, m["hc_podm"], e, cap=False, closed=False)
    D.loft(name + "_i", inn, m["hc_podi"], e, cap=False, closed=False)
    P = D.bez([V3((0, -0.158, 0.050)), V3((0, -0.200, 0.070)), V3((0.010, -0.215, 0.120)), V3((0.035, -0.180, 0.140))], 14)
    D.tube(name + "_s", P, 0.0075, m["hc_podm"], e)
    e.scale = (k, k, k)
    return e


GCOAT = ((1.300, 0.066, 0.060), (1.288, 0.100, 0.084), (1.262, 0.138, 0.106), (1.215, 0.165, 0.126), (1.130, 0.172, 0.138), (1.000, 0.172, 0.142), (0.880, 0.196, 0.162), (0.760, 0.238, 0.200), (0.660, 0.262, 0.222))


def little(m, name, v=0):
    """One of them: a hand and a half high, leaf green, a coat of leaves, half a pod on the head. Ordinary round ears, large eyes."""
    style, curls = (("boy", False), ("girl", False), ("boy", True), ("parted", False))[v % 4]
    real = VI.VA.Head
    VI.VA.Head = lambda nm, mm, par, hr, st, iris, cu: real(nm, mm, par, hr, style, iris, curls)
    try:
        p = VI._kid(m, name, 0.178, "hc_gsk", "hc_ghd", "hc_gnl", "hc_iris", "hc_ghair", "hc_gcoat", "hc_gshoe", "hc_gjean", False)
    finally:
        VI.VA.Head = real
    VI._dress(p, m, "hc_gcoat", GCOAT, "hc_gcoatd", 0.10, 0.0, 1.05)
    for i in range(11):                                         # the hem and the collar are leaves
        a = 2 * PI * (i + 0.5) / 11
        for z0, L, w, out, q in ((0.700, 0.150, 0.080, 0.50, 0.245), (1.292, 0.105, 0.052, 1.15, 0.070)):
            c = V3((S(a) * q, -C(a) * q * 0.85, z0))
            u = V3((S(a), -C(a), 0))
            t = V3((C(a), S(a), 0))
            P = []
            for s_ in np.linspace(0, 1, 7):
                b = w * S(PI * max(0.02, min(0.995, 0.25 + 0.75 * s_))) ** 0.8
                x = c + u * (L * out * 0.45 * s_) - V3((0, 0, L * s_ * (1.0 if out < 1 else 0.42 + 0.5 * s_)))
                P += [tuple(x - t * b), tuple(x + u * 0.012), tuple(x + t * b)]
            F = [(3 * j + i_, 3 * j + i_ + 1, 3 * j + i_ + 4, 3 * j + i_ + 3) for j in range(6) for i_ in (0, 1)]
            E.solid(name + "_hem", P, F, m["hc_gcoatd"], p.g.root)
    podcap(m, name + "_pod", p.h.head, (0, 0.010, 0.060), 1.0)
    p.h.root.matrix_basis = p.h.root.matrix_basis @ Matrix.Scale(1.24, 4)      # large heads, once and for all
    return p


def axe(m, name="hc_axe"):
    """Their axe: a chip of flint on a twig, 0.13 long. Grip at the origin, handle along +Z."""
    e = H.empty(name)
    D.tube(name + "_h", [V3((0, 0, -0.05)), V3((0.001, 0, 0.02)), V3((0, 0, 0.085))], 0.0040, m["hc_rootm"], e)
    E.solid(name + "_b", [(0.004, -0.004, 0.064), (0.004, 0.004, 0.064), (-0.040, 0, 0.052), (-0.044, 0, 0.074), (-0.036, 0, 0.096), (0.004, -0.004, 0.086), (0.004, 0.004, 0.086)], [(0, 2, 3), (0, 3, 5), (5, 3, 4), (1, 3, 2), (1, 6, 3), (6, 4, 3), (0, 1, 2), (5, 4, 6), (0, 5, 6, 1)], m["hc_rock"], e, False)
    E.tubes(name + "_l", [[(0.0075 * C(t), 0.0075 * S(t), 0.066 + 0.018 * t / 25) for t in np.linspace(0, 25, 90)]], 0.0011, m["hc_bindm"], e, 5)
    e.matrix_world = FAR
    return e


def _hold(M, k, p, f, n):
    """A hand of a figure whose matrix M carries its size: place and directions in the figure's own frame."""
    R = M.to_3x3().normalized()
    return B.grip(M @ V3(p), R @ V3(f), R @ V3(n))


MOBF = str(Path(__file__).resolve().parents[2] / "assets" / "horror" / "haricot_mob.npz")


class MobBake:
    """Offline: bakes the crowd's poses into assets/horror/haricot_mob.npz (python3 haricot.py)."""
    POSES = ("stand", "run", "run2", "pull", "cheer", "cheer2", "peek", "sit", "push")

    def __init__(self, m):
        out, names = {}, []
        for v in range(3):
            p = little(m, f"mob{v}", v)
            ax = axe(m, f"mob{v}_axe")
            for o in p.objs():
                q = [r_ for k_, r_ in (("f_skin", 0.035), ("f_hair", 0.018), ("f_fringe", 0.022), ("f_plait", 0.3), ("_coat", 0.35), ("f_cap", 0.2), ("f_lsh", 0.2), ("f_brow", 0.2), ("_pod_", 0.35), ("_skin", 0.35), ("f_eye", 0.35)) if k_ in o.name]
                if q and o.type == "MESH":
                    o.modifiers.new("dec", "DECIMATE").ratio = q[0]
            for nm in self.POSES:
                ax.matrix_world = FAR
                self._pose(p, nm, v, ax)
                bpy.context.view_layer.update()
                ob = [o for o in p.objs() if o.type != "EMPTY" and not o.hide_render and o.matrix_world.translation.z > -100]
                if ax.matrix_world.translation.z > -100:
                    ob += [o for o in fam(ax) if o.type != "EMPTY"]
                me = MC.bake(f"hc_mob_{nm}{v}", ob)
                a = np.empty(len(me.vertices) * 3, np.float32)
                me.vertices.foreach_get("co", a)
                lp, lt, mi, s_ = np.empty(len(me.loops), np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), bool)
                me.loops.foreach_get("vertex_index", lp), me.polygons.foreach_get("loop_total", lt), me.polygons.foreach_get("material_index", mi), me.polygons.foreach_get("use_smooth", s_)
                ms = [q.name.split(".")[0] for q in me.materials]
                for q in ms:
                    if q not in names:
                        names.append(q)
                used = np.unique(lp)                            # decimated hair leaves points behind that nothing uses
                a, new = a.reshape(-1, 3)[used], np.zeros(len(me.vertices), np.int32)
                new[used] = np.arange(len(used))
                lp = new[lp]
                assert abs(a).max() < 0.65, abs(a).max()
                k = f"{nm}{v}_"
                out[k + "v"], out[k + "l"], out[k + "n"], out[k + "s"] = np.round(a * 5e4).astype(np.int16).reshape(-1, 3), lp.astype(np.uint32 if len(used) > 65535 else np.uint16), lt.astype(np.uint8), s_
                out[k + "m"] = np.array([names.index(q) for q in ms], np.uint8)[mi]
                print(k, len(used), len(me.polygons))
        out["names"] = np.array(names)
        np.savez_compressed(MOBF, **out)
        print("materials", names)

    def _pose(self, p, nm, v, ax):
        k = p.k
        kw = dict(face=dict(lids=1.0, smile=0.2))
        G = lambda M, i, q, f, n: _hold(M, k, q, f, n)    # noqa: E731
        M = Matrix.Scale(k, 4)
        if nm == "stand":
            p.stand(0, 0, 0, **kw)
        elif nm in ("run", "run2"):
            s = 1 if nm == "run" else -1
            H_ = [G(M, 0, (-0.225, -0.12 - 0.17 * s, 1.00 + 0.10 * s), (0.05, -0.75, 0.6), (0.9, 0, 0)), G(M, 1, (0.225, -0.12 + 0.17 * s, 1.00 - 0.10 * s), (-0.05, -0.75, 0.6), (-0.9, 0, 0))]
            p.stand(0, 0, 0, hands=H_, hint=(0.18, 0.80, -0.55), step=0.16 * s, lean=0.16, face=dict(lids=1.1, smile=-0.1, jaw=0.4))
        elif nm == "pull":                                      # leaning back into a rope that runs forward
            L = rot(-0.38, 4, "X")
            H_ = [G(L @ M, 0, (-0.02, -0.30, 1.02), (0.25, -0.90, 0.1), (0.5, 0.2, 0.8)), G(L @ M, 1, (0.03, -0.22, 0.98), (-0.25, -0.90, 0.1), (-0.5, 0.2, 0.8))]
            p.stand(0, 0, 0, lean=-0.38, hands=H_, hint=(0.6, 0.5, -0.5), step=0.10, face=dict(lids=0.6, smile=-0.4, jaw=0.2))
            for h in p.g.hands:
                h.sign("fist")
        elif nm in ("cheer", "cheer2"):
            s = -1 if nm == "cheer" else 1
            H_ = [G(M, 0, (-0.30, -0.10, 1.56 + 0.02 * s), (-0.12, -0.05, 1), (0.1, -1, 0)), G(M, 1, (0.29, -0.08, 1.55 - 0.02 * s), (0.12, -0.05, 1), (-0.1, -1, 0))]
            p.stand(0, 0, 0, hands=H_, hint=(0.75, 0.25, -0.3), nod=-0.22, head=0.12 * s, face=dict(lids=1.0, smile=0.75, jaw=0.75))
            if nm == "cheer":
                p.g.hands[0].sign("fist")
                ax.matrix_world = tr(H_[0] @ V3((0, -0.012 * k * 4, 0.066 * k * 1.06))) @ rot(0.35, 4, "Y")
            else:
                p.g.hands[0].sign("open"), p.g.hands[1].sign("open")
        elif nm == "peek":                                      # chin at the edge, hands on it: z = 0 is the ground
            z = -1.31 * k
            M2 = tr((0, 0, z)) @ M
            H_ = [G(M2, 0, (-0.19, -0.16, 1.325), (0.1, -0.98, 0.05), (0, 0.02, -1)), G(M2, 1, (0.19, -0.16, 1.325), (-0.1, -0.98, 0.05), (0, 0.02, -1))]
            p.stand(0, 0, 0, z=z, hands=H_, hint=(0.6, 0.35, -0.6), face=dict(lids=1.15, smile=0.0, jaw=0.1))
        elif nm == "sit":
            p.stand(0, 0, 0, z=-0.60 * k, face=dict(lids=0.9, smile=0.55))
            for lg in p.g.legs:
                lg.rotation_euler.x = -1.42
        elif nm == "push":
            H_ = [G(M, 0, (-0.10, -0.42, 1.12), (0, -0.25, 0.97), (0, -1, -0.2)), G(M, 1, (0.10, -0.42, 1.12), (0, -0.25, 0.97), (0, -1, -0.2))]
            p.stand(0, 0, 0, hands=H_, lean=0.20, step=0.12, face=dict(lids=0.8, smile=0.2))
        if nm in ("stand", "run", "run2", "sit"):
            for h in p.g.hands:
                h.sign("hang")
        if nm in ("peek", "push"):
            for h in p.g.hands:
                h.sign("open")


class Mob:
    """Many of them at once: baked poses, up to n copies. set([(pose, matrix[, who])...]); the poses are in MobBake.POSES."""

    def __init__(self, m, n=64):
        z = np.load(MOBF)
        look_ = {q.name.split(".")[0]: q for q in m.values() if isinstance(q, bpy.types.Material)}
        ms = [look_[str(q)] for q in z["names"]]
        self.me = {}
        for nm in MobBake.POSES:
            for v in range(3):
                k = f"{nm}{v}_"
                P, lp, lt, mi, s_ = z[k + "v"].astype(np.float32) / 5e4, z[k + "l"].astype(np.int32), z[k + "n"].astype(np.int32), z[k + "m"].astype(np.int32), z[k + "s"]
                me = bpy.data.meshes.new("hc_mob_" + k)
                me.vertices.add(len(P)), me.loops.add(len(lp)), me.polygons.add(len(lt))
                me.vertices.foreach_set("co", P.ravel()), me.loops.foreach_set("vertex_index", lp)
                me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(lt)[:-1]]).astype(np.int32))
                for q in ms:
                    me.materials.append(q)
                me.update()
                me.polygons.foreach_set("material_index", mi), me.polygons.foreach_set("use_smooth", s_)
                me.update(), me.validate()
                self.me[nm, v] = me
        self.ob = []
        for i in range(n):
            o = bpy.data.objects.new(f"hc_mb{i}", self.me["stand", i % 3])
            bpy.context.scene.collection.objects.link(o)
            self.ob.append(o)
        self.set()

    def objs(self):
        return list(self.ob)

    def set(self, items=()):
        for i, o in enumerate(self.ob):
            if i < len(items):
                nm, M = items[i][:2]
                d = self.me[nm, (items[i][2] if len(items[i]) > 2 else i) % 3]
                if o.data is not d:
                    o.data = d
                o.matrix_world = M
            else:
                o.matrix_world = FAR
            o.hide_render = i >= len(items)


def place(x, y, z=0.0, turn=0.0, k=1.0, lean=0.0):
    return tr((x, y, z)) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(k, 4)


def bind(m, name="hc_bind"):
    """The strings over somebody who lies on his back, in his own frame (z along the body, -y up) times his size; with pegs. Returns its empty."""
    e = H.empty(name)
    L, pg = [], []
    q = random.Random(5)
    for h, w, d in ((0.22, 0.135, 0.075), (0.36, 0.150, 0.085), (0.52, 0.160, 0.090), (0.70, 0.195, 0.160), (0.82, 0.255, 0.170), (0.93, 0.275, 0.165), (1.04, 0.285, 0.160), (1.15, 0.275, 0.150), (1.235, 0.250, 0.125)):
        a, b = q.uniform(-0.06, 0.06), q.uniform(-0.06, 0.06)
        P = [(-w - 0.26, 0.155, h + a * 1.6), (-w - 0.05, -0.01, h + a), (-w * 0.80, -d * 0.86, h + a * 0.7), (-w * 0.35, -d - 0.008, h + a * 0.3), (w * 0.35, -d - 0.008, h + b * 0.3), (w * 0.80, -d * 0.86, h + b * 0.7), (w + 0.05, -0.01, h + b), (w + 0.26, 0.155, h + b * 1.6)]
        L.append(SA.catmull(P, 60))
        for s, c in ((-1, a), (1, b)):
            pg.append([(s * (w + 0.255), 0.175, h + c * 1.6), (s * (w + 0.285), 0.085, h + c * 1.6 + 0.01)])
    E.tubes(name + "_s", L, 0.0052, m["hc_bindm"], e, 7)
    E.tubes(name + "_p", pg, 0.0090, m["hc_rootm"], e, 7)
    e.matrix_world = FAR
    return e


# ---------------------------------------------------------------- under the garden
class Below:
    """Their sky is our ground: earth and roots with one hole in it; far down a town. set(cam, sun): sun 0..1 how much gold there is in the middle of it."""
    ZT = -92.0

    def __init__(self, m):
        n = D.mat
        e = self.root = H.empty("hc_below")
        self.m = m
        mt = BI.air(n("hc_under", (0.110, 0.095, 0.130), 1.0, (0.052, 0.045, 0.070), 0.16, 0.8), 0.010, 0.94)
        mt2 = BI.air(n("hc_townm", (0.050, 0.075, 0.075), 1.0, (0.024, 0.040, 0.044), 0.3, 0.5), 0.0085, 0.90)
        hut, roof = BI.air(n("hc_hutf", (0.150, 0.220, 0.120), 0.9), 0.0085, 0.90), BI.air(n("hc_roff", (0.060, 0.150, 0.050), 0.9), 0.0085, 0.90)
        self.win, q = V.emit("hc_twin", (0.55, 1.0, 0.50), 6.0)
        self.wine = q.inputs["Emission Strength"]
        self.sunm, q = V.emit("hc_tsun", (1.0, 0.60, 0.16), 30.0)
        self.sune = q.inputs["Emission Strength"]
        # the ceiling
        rr = np.concatenate([[1.0, 1.04, 1.12], 1.12 * 1.16 ** np.arange(1, 36)])
        na, P = 120, []
        for q in rr:
            for i in range(na):
                a = 2 * PI * i / na
                r = rim(a) * wide(-14) * q
                x, y = r * C(a), r * S(a)
                z = ZC + 0.02 - 0.16 * (q < 1.05) + min(1, (q - 1) * 0.5) * (0.7 * noise.noise((0.35 * x, 0.35 * y, 1)) + 2.4 * noise.noise((0.06 * x, 0.06 * y, 5)) - 0.10 * min(r, 30) * 0.0)
                P.append((x, y, z))
        E.solid("hc_ceilg", P, [(j * na + i, (j + 1) * na + i, (j + 1) * na + (i + 1) % na, j * na + (i + 1) % na) for j in range(len(rr) - 1) for i in range(na)], mt, e)
        g, L = np.random.default_rng(17), []
        for _ in range(210):
            a, r = g.uniform(0, 2 * PI), 1.3 + 26 * g.random() ** 1.7
            p, d, W = np.array((r * C(a), r * S(a), ZC + 0.4)), np.array((g.normal(0, 0.25), g.normal(0, 0.25), -1.0)), []
            Ln = g.uniform(0.5, 2.6) * (1 + r / 18)
            for _k in range(14):
                W.append(p.copy())
                d = _uni(d + np.array((g.normal(0, 0.22), g.normal(0, 0.22), -0.12)))
                p = p + d * Ln / 13
            L.append(W)
        E.tubes("hc_croot", L, 0.030, BI.air(n("hc_crm", (0.150, 0.120, 0.115), 1.0), 0.010, 0.94), e, 6)
        # the land and the town
        V.grid("hc_tland", 60, 60, lambda u, v: ((u - 0.5) * 420, (v - 0.5) * 420, self.ZT + 9 * (np.hypot(u - 0.5, v - 0.5) * 2) ** 2 * (1 + 0.6 * np.sin(23 * u) * np.cos(19 * v))), mt2).parent = e
        hs, rf, wn = [], [], []
        g = np.random.default_rng(23)
        for i in range(520):
            r = 2.6 + 25 * (i / 520) ** 0.62 + g.normal(0, 0.5)
            a = 2.399963 * i + g.normal(0, 0.10)
            x, y, s = r * C(a), r * S(a), g.uniform(0.75, 1.35)
            M = tr((x, y, self.ZT)) @ rot(a + g.normal(0, 0.3), 4, "Z")
            hs.append((M @ tr((0, 0, 0.42 * s)), (0.80 * s, 0.80 * s, 0.84 * s)))
            rf.append((M @ tr((0, 0, 1.02 * s)) @ rot(PI / 4, 4, "Y"), (0.72 * s, 0.94 * s, 0.72 * s)))
            for sx in (-1, 1):
                if g.random() < 0.8:
                    wn.append((M @ tr((sx * 0.41 * s, 0, 0.46 * s)), (0.03, 0.30 * s, 0.34 * s)))
            if g.random() < 0.5:
                wn.append((M @ tr((0, 0.1 * s, 1.56 * s)), (0.20, 0.20, 0.20)))
        BZ.boxes("hc_thut", hs, hut, e), BZ.boxes("hc_trf", rf, roof, e), BZ.boxes("hc_twn", wn, self.win, e)
        self.sun = SA.BY_ball("hc_tsunb", 0.95, self.sunm, e, 20, 14)
        self.sun.location = (0, 0, self.ZT + 3.0)
        self.sun.visible_shadow = False
        self.puffs = E.Puffs("hc_clouds", 34, 1.0)
        g = np.random.default_rng(31)
        self.pf = [(2 * PI * i / 34 * 3.1 + g.uniform(-0.3, 0.3), 5.5 + 26 * g.random(), g.uniform(-60, -40), g.uniform(6, 13), g.uniform(0.25, 0.60)) for i in range(34)]
        self.lamp = BZ.lamp("hc_tl", "POINT", (1.0, 0.62, 0.22), 0.0, 1.5)
        self.lamp.location = (0, 0, self.ZT + 5.0)
        self.halo = None
        self.away()

    def away(self):
        self.root.matrix_world = FAR
        self.puffs.hide()
        self.lamp.data.energy = 0

    def set(self, cam, t=0.0, sun=1.0, win=1.0, cloud=1.0, col=(0.22, 0.27, 0.34)):
        self.root.matrix_world = Matrix.Identity(4)
        self.sune.default_value, self.wine.default_value, self.lamp.data.energy = 26.0 * sun, 5.0 * win, 9000 * sun
        for k, (a, r, z, R, al) in enumerate(self.pf):
            self.puffs.set(k, (r * C(a + 0.012 * t), r * S(a + 0.012 * t), z), cam, R, al * cloud, col, 1.0)


class Deep(Vine):
    """The rest of the stalk, from their sky down to their town. put(t, z0, z1)."""

    def __init__(self, m):
        super().__init__(m, "hc_w", 900, 0.070, 0.066, 82.0, 230, 0.55, 40, 40, 8, 0.45)

    def put(self, t=0.0, z1=-91.5, shake=0.0, clear=()):
        z = np.linspace(-8.0, z1, self.n)
        k = np.clip((-z - 0.6) / 2.5, 0, 1) + np.clip((-z - 16) / 30, 0, 1) * 6
        a = np.clip((-z - 16) / 30, 0, 1)
        x = (1 - a) * 0.10 * np.sin(0.75 * z + 0.4) + a * (0.9 * np.sin(0.115 * z + 0.6) + 0.25 * np.sin(0.31 * z)) + shake * 0.05 * np.sin(33 * t + 0.6 * z)
        y = (1 - a) * 0.10 * np.sin(0.58 * z + 1.9) + a * (0.9 * np.sin(0.097 * z + 2.2) + 0.25 * np.sin(0.27 * z + 1)) + shake * 0.05 * np.sin(29 * t + 0.7 * z)
        self.P = np.stack([x, y, z], 1)
        self.set(self.P, -8.0 - z, (0.0, 1.0, 0.0), 999.0, t, 0.02, 1.0, up=(0, 0, 1), keep=_clear(clear, lambda q: -8.0 - q) if clear else None)


# ---------------------------------------------------------------- their square
class Square:
    """The square of the town with our things in it, at x = VX, made for people of a quarter of a metre. .watch the place of the gold watch, .hen of the hen, .radio of the radio."""

    def __init__(self, m):
        n = D.mat
        e = self.root = H.empty("hc_square")
        self.m = m
        rnd = random.Random(8)
        moss, path = n("hc_moss", (0.070, 0.120, 0.052), 1.0, (0.036, 0.066, 0.034), 5, 0.6), n("hc_path", (0.200, 0.170, 0.145), 0.95, (0.130, 0.108, 0.092), 9, 0.5)
        V.grid("hc_sgr", 90, 90, lambda u, v: ((u - 0.5) * 14, (v - 0.5) * 14, -0.012 + 0.05 * np.maximum(0, np.hypot((u - 0.5) * 14, (v - 0.5) * 14) - 1.9) ** 1.2 * 0.5 + 0.012 * np.sin(9 * u * 5) * np.cos(8 * v * 5)), moss).parent = e
        it = []                                                 # paving of flat pebbles
        for i in range(900):
            r, a = 1.75 * math.sqrt((i + 0.5) / 900), 2.399963 * i
            it.append((r * C(a), r * S(a), -0.006, rnd.uniform(0.030, 0.042), rnd.uniform(0, 6.3), 0.0))
        o = D.merged("hc_pave", pebble(3, path, 3), it)
        o.parent, o.scale = e, (1, 1, 0.5)
        wall, dark = n("hc_hutw", (0.300, 0.400, 0.230), 0.9, (0.230, 0.320, 0.170), 12, 0.3), n("hc_hutd", (0.060, 0.090, 0.040), 0.9)
        self.lit, q = V.emit("hc_hutl", (1.0, 0.72, 0.36), 3.0)
        self.lite = q.inputs["Emission Strength"]
        for ring, cnt in ((2.25, 13), (3.05, 17), (3.95, 21), (5.0, 25)):
            for i in range(cnt):
                a = 2 * PI * (i + 0.5 * (cnt % 2) + rnd.uniform(-0.12, 0.12)) / cnt
                if ring < 2.5 and (C(a - 1.10) > 0.88 or C(a - 2.05) > 0.88 or S(a) < -0.45):
                    continue
                self._hut(m, e, V3(((ring + rnd.uniform(-0.12, 0.12)) * C(a), (ring + rnd.uniform(-0.12, 0.12)) * S(a), 0.0 + 0.030 * max(0, ring - 1.9) ** 1.2)), a, rnd.uniform(0.85, 1.35), wall, dark, rnd)
        # two poles with a vine between them, for the sun
        self.watch = V3((0.0, 0.55, 0.98))
        for s in (-1, 1):
            D.tube("hc_pole", [V3((s * 0.92, 0.55, -0.05)), V3((s * 0.95, 0.56, 0.6)), V3((s * 0.90, 0.55, 1.26))], 0.018, m["hc_rootm"], e)
        self.rope = SA.catmull([(-0.90, 0.55, 1.24), (-0.45, 0.55, 1.135), (0.0, 0.55, 1.095), (0.45, 0.55, 1.135), (0.90, 0.55, 1.24)], 40)
        E.tubes("hc_rope", [self.rope], 0.0075, m["hc_bindm"], e, 8)
        fl, r2 = [], np.random.default_rng(4)
        for i in range(3, 37):                                  # bunting of leaves
            p = self.rope[i]
            if abs(p[0]) < 0.07:
                continue
            w, h = 0.020, 0.052 + 0.01 * r2.random()
            fl.append((p, w, h, r2.normal(0, 0.25)))
        P, F = [], []
        for p, w, h, t in fl:
            b = len(P)
            P += [(p[0] - w, p[1], p[2]), (p[0] + w, p[1], p[2]), (p[0] + w * 0.6 + 0.01 * t, p[1] - 0.02 * t, p[2] - h * 0.6), (p[0] + 0.02 * t, p[1] - 0.035 * t, p[2] - h), (p[0] - w * 0.6 + 0.01 * t, p[1] - 0.02 * t, p[2] - h * 0.6)]
            F.append((b, b + 1, b + 2, b + 3, b + 4))
        E.solid("hc_bunt", P, F, m["hc_gcoatd"], e, False)
        self.hen, self.radio = V3((0.95, 1.55, 0.0)), V3((-0.88, 1.60, 0.03))
        # the nest
        L = []
        for i in range(260):
            a, r = rnd.uniform(0, 2 * PI), rnd.gauss(0.27, 0.030)
            z = 0.03 + abs(rnd.gauss(0, 0.035))
            w = rnd.uniform(0.08, 0.18)
            t = a + PI / 2 + rnd.gauss(0, 0.35)
            c = V3((self.hen.x + r * C(a), self.hen.y + r * S(a), z))
            L.append([tuple(c - V3((C(t), S(t), 0.15)) * w), tuple(c + V3((C(a), S(a), 0)) * 0.012), tuple(c + V3((C(t), S(t), 0.15 + rnd.gauss(0, 0.2))) * w)])
        E.tubes("hc_nest", L, 0.0032, n("hc_nestm", (0.360, 0.330, 0.200), 0.95), e, 5)
        # a stage for the radio, benches of twigs
        lathe("hc_stage", [(0.0001, 0.030), (0.30, 0.030), (0.315, 0.024), (0.32, -0.02)], m["hc_ash"], e, (self.radio.x, self.radio.y, 0), 48, False)
        # their bell: a snail shell? no: the stalk that fell lies behind the houses like a hill
        e.matrix_world = FAR

    def _hut(self, m, e, at, a, k, wall, dark, rnd):
        h = H.empty("hc_hut", e)
        h.matrix_local = tr(at) @ rot(a - PI / 2 + rnd.uniform(-0.3, 0.3), 4, "Z") @ Matrix.Scale(k, 4)
        lathe("hc_hb", [(0.0001, 0.0), (0.175, 0.0), (0.190, 0.10), (0.182, 0.22), (0.150, 0.30), (0.0001, 0.31)], wall, h, (0, 0, 0), 36, False)
        rows = []                                               # the roof: half a pod, a leaf on some
        for u in np.linspace(0, 1, 26):
            w = 0.215 * S(PI * u ** 0.9) ** 0.55 + 0.004
            rows.append([(w * C(t), -0.30 + 0.60 * u, 0.255 + 0.07 * (2 * u - 1) ** 2 + (0.165 + 0.020 * S(2 * PI * 4 * u)) * S(PI * u ** 0.9) ** 0.7 * S(t) ** 0.85 if S(t) > 0 else 0.255 + 0.07 * (2 * u - 1) ** 2) for t in np.linspace(0, PI, 20)])
        D.loft("hc_hr", rows, m["hc_podm"], h, cap=False, closed=False)
        D.tube("hc_hs", [V3((0, 0.29, 0.32)), V3((0, 0.34, 0.36)), V3((0.02, 0.35, 0.43))], 0.011, m["hc_podm"], h)
        out = [(0.050 * C(t), 0.105 + 0.030 * S(t)) for t in np.linspace(0, PI, 12)]
        E.solid("hc_hd", [(x, -0.188 - 0.004, z) for x, z in [(0.050, 0.0), *out, (-0.050, 0.0)]], [tuple(range(14))], dark, h, False)
        for s in (-1, 1):
            q = K.disc("hc_hw", 0.030, self.lit, h, 0.0, 0.002, 18)
            q.matrix_local = rot(s * 0.75, 4, "Z") @ tr((0, -0.1905, 0.165)) @ rot(PI / 2, 4, "X")

    def set(self, on=True, lit=3.0):
        self.root.matrix_world = tr((VX, 0, 0)) if on else FAR
        self.lite.default_value = lit


# ---------------------------------------------------------------- what is above us
def BS_lit(mt, col, e):
    import basso as BS
    return BS._lit(mt, col, e)


ZS, KS = 46.0, 11.8                                             # how high our own sky is, how much larger they are up there
MS = tr((0.4, 0.3, ZS)) @ Matrix.Scale(KS, 4)


class Above:
    """The clouds with a round hole in them, roots that hang out of the clouds, and light behind. .stalk the one from up there; .them the two who look down."""

    def __init__(self, m, stalk, them):
        e = self.root = H.empty("hc_above")
        n = D.mat
        cl = BS_lit(n("hc_deck", (0.260, 0.285, 0.350), 1.0, (0.150, 0.168, 0.225), 0.075, 0.5), (0.24, 0.30, 0.45), 0.10)
        rr = np.concatenate([[1.0, 1.02, 1.06, 1.12], 1.12 * 1.11 ** np.arange(1, 36)])
        na, P = 200, []
        for q in rr:
            for i in range(na):
                a = 2 * PI * i / na
                r = rim(a) * KS * q
                x, y = r * C(a), r * S(a)
                f = min(1, (q - 1) * 4)
                b = abs(noise.noise((0.12 * x, 0.12 * y, 3))) * 5.0 + abs(noise.noise((0.31 * x, 0.31 * y, 8))) * 2.0 + abs(noise.noise((0.8 * x, 0.8 * y, 1))) * 0.7
                P.append((x, y, ZS - 1.2 * f - b * (0.25 + 0.75 * f) + 0.0))
        E.solid("hc_deck", P, [(j * na + i, (j + 1) * na + i, (j + 1) * na + (i + 1) % na, j * na + (i + 1) % na) for j in range(len(rr) - 1) for i in range(na)], cl, e).location = (MS.translation.x, MS.translation.y, 0)
        P = []                                                  # the side of the hole: earth, seen from inside
        for z in np.linspace(0, 7.0, 12):
            for i in range(na):
                a = 2 * PI * i / na
                r = rim(a) * KS * (1.0 - 0.012 * z) + 0.35 * noise.noise((2 * C(a) * 2, 2 * S(a) * 2, 0.5 * z))
                P.append((r * C(a), r * S(a), ZS - 0.6 + z))
        E.solid("hc_deckh", P, [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(11) for i in range(na)], n("hc_deckm", (0.115, 0.080, 0.066), 1.0, (0.060, 0.042, 0.036), 0.5, 0.8), e).location = (MS.translation.x, MS.translation.y, 0)
        g, L = np.random.default_rng(12), []
        for _ in range(60):
            a = g.uniform(0, 2 * PI)
            r = rim(a) * KS * (1.0 + 0.55 * g.random() ** 2)
            p, d, W = np.array((r * C(a) + MS.translation.x, r * S(a) + MS.translation.y, ZS - 0.5)), np.array((g.normal(0, 0.3) - 0.3 * C(a), g.normal(0, 0.3) - 0.3 * S(a), -1.0)), []
            Ln = g.uniform(2.0, 8.0)
            for _k in range(14):
                W.append(p.copy())
                d = _uni(d + np.array((g.normal(0, 0.24), g.normal(0, 0.24), -0.15)))
                p = p + d * Ln / 13
            L.append(W)
        E.tubes("hc_aroot", L, 0.075, n("hc_arm", (0.120, 0.092, 0.080), 1.0), e, 7)
        self.disc, q = V.emit("hc_day", (1.0, 0.86, 0.68), 1.0)
        self.day = q.inputs["Emission Strength"]
        o = E.solid("hc_dayd", [(-70, -70, ZS + 60), (70, -70, ZS + 60), (70, 70, ZS + 60), (-70, 70, ZS + 60)], [(0, 1, 2, 3)], self.disc, e, False)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        self.stalk, self.them = stalk, them
        for o in stalk.objs():
            o.matrix_world = FAR
        self.away()

    def away(self):
        self.root.matrix_world = self.them.matrix_world = FAR
        self.stalk.hide()

    def set(self, t, grow, day=1.0):
        self.root.matrix_world = Matrix.Identity(4)
        self.them.matrix_world = MS
        self.day.default_value = day
        self.stalk.put(t, grow, end=min(S_RIM + 5.0, grow + 0.1), wind=0.015)
        for o in self.stalk.objs():
            o.matrix_world = MS
        self.stalk.rt.matrix_world = FAR


# ---------------------------------------------------------------- small things for the end
def kneel(p, m, jean, boot):
    """Legs that kneel: adds p.kneel(x, y, turn, z=floor, **stand keywords); p.stand gives the standing legs back."""
    R, k = p.g.root, p.k
    own = []
    for s in (-1, 1):
        P = [V3((s * 0.076, 0.020, 0.690)), V3((s * 0.082, -0.030, 0.560)), V3((s * 0.088, -0.075, 0.390)), V3((s * 0.090, -0.050, 0.312)), V3((s * 0.090, 0.080, 0.308)), V3((s * 0.088, 0.300, 0.312))]
        c = D.bez(P, 60)
        rows = []
        for j, q in enumerate(c):
            d = (c[min(j + 1, 60)] - c[max(j - 1, 0)]).normalized()
            n_, u = V3((1, 0, 0)).cross(d).normalized(), j / 60
            r = float(np.interp(u, (0, 0.30, 0.52, 0.66, 1), (0.078, 0.070, 0.064, 0.060, 0.054)))
            rows.append([tuple(q + V3((1, 0, 0)) * (C(a) * r * (1 + 0.03 * S(3 * a + 20 * u))) + n_ * (S(a) * r)) for a in [2 * PI * i / 36 for i in range(36)]])
        own.append(D.loft(p.nm + "_kn", rows, m[jean], R))
        rows = [[(s * 0.088 + C(a) * w, y, 0.312 + dz + S(a) * h) for a in [2 * PI * i / 32 for i in range(32)]] for y, w, h, dz in
                ((0.090, 0.0001, 0.0001, 0), (0.090, 0.066, 0.066, 0), (0.200, 0.062, 0.062, 0), (0.330, 0.058, 0.060, 0.002), (0.400, 0.060, 0.080, -0.006), (0.440, 0.060, 0.096, -0.020), (0.462, 0.048, 0.080, -0.026), (0.468, 0.0001, 0.0001, -0.03))]
        own.append(D.loft(p.nm + "_knb", rows, m[boot], R))
    legs = [o for lg in p.g.legs for o in fam(lg) if o.type in ("MESH", "CURVE")]
    stand, old = p.stand, p.hide

    def up_(*a, **kw):
        M = stand(*a, **kw)
        show(own, False), show(legs, True)
        return M

    def kn(x=0, y=0, turn=0.0, z=0.0, **kw):
        M = stand(x, y, turn, z=z - 0.248 * k, **kw)
        show(own, True), show(legs, False)
        return M

    def gone():
        old()
        show(own, False), show(legs, True)
    p.stand, p.kneel, p.hide = up_, kn, gone
    show(own, False)
    return p


def plug(m):
    """The hole, filled in: a low heap of dark earth. Lies on the origin."""
    na, P = 140, []
    rr = np.concatenate([np.linspace(0.0, 1.0, 34), [1.06, 1.12]])
    for q in rr:
        for i in range(na):
            a = 2 * PI * i / na
            r = rim(a) * 1.20 * q + 1e-4
            x, y = r * C(a), r * S(a)
            h = 0.170 * max(0.0, 1 - q * q) ** 0.8 * (1 + 0.35 * noise.noise((2.6 * x, 2.6 * y, 5.0)))
            P.append((x, y, gz(x, y) - 0.05 * max(0, q - 0.98) / 0.14 + h + (0.030 * noise.noise((9 * x, 9 * y, 1.0)) + 0.016 * noise.noise((23 * x, 23 * y, 4.0))) * min(1, (1.12 - q) * 6)))
    o = E.solid("hc_plug", P, [(j * na + i, (j + 1) * na + i, (j + 1) * na + (i + 1) % na, j * na + (i + 1) % na) for j in range(len(rr) - 1) for i in range(na)], m["hc_soil"], None)
    g, it = random.Random(9), []
    for _ in range(420):                                        # clods
        a, q = g.uniform(0, 2 * PI), math.sqrt(g.random()) * 1.12
        r = rim(a) * 1.20 * q
        x, y = r * C(a), r * S(a)
        h = 0.170 * max(0.0, 1 - q * q) ** 0.8 * (1 + 0.35 * noise.noise((2.6 * x, 2.6 * y, 5.0)))
        it.append((x, y, gz(x, y) + h + 0.004, g.uniform(0.008, 0.030), g.uniform(0, 6.3), g.uniform(0, 1.0)))
    q = D.merged("hc_clod", pebble(8, m["hc_soil"], 2), it)
    q.parent = o
    e = H.empty("hc_plug_e")
    o.parent = e
    e.matrix_world = FAR
    return e


def packet(m):
    """The packet the beans came in: 0.085 wide, 0.125 high, the picture to -Y, its middle at the origin."""
    e = H.empty("hc_packet")
    n = D.mat
    w, h = 0.0425, 0.0625
    rows = [[(x * k, y * t, z) for x, y in ((-w, -1), (0, -1.25), (w, -1), (w, 1), (0, 1.25), (-w, 1))] for z, t, k in ((-h, 0.0007, 1.0), (-h * 0.90, 0.0045, 1.0), (0.0, 0.0085, 0.985), (h * 0.70, 0.0040, 1.0), (h * 0.84, 0.0010, 1.0), (h, 0.0007, 1.0))]
    D.loft("hc_pk", rows, n("hc_pkm", (0.560, 0.520, 0.440), 0.8, (0.500, 0.460, 0.385), 30, 0.10), e)
    bx("hc_pkb", (0, -0.0100, 0.028), (0.074, 0.0006, 0.030), n("hc_pkr", (0.300, 0.050, 0.050), 0.7), e, 0.0)
    K.text("hc_pkt", "MAGIC", 0.0170, m["hc_white"], (0, -0.0108, 0.0345), (PI / 2, 0, 0), e, 0.0003)
    K.text("hc_pkt", "BEANS", 0.0170, m["hc_white"], (0, -0.0108, 0.0200), (PI / 2, 0, 0), e, 0.0003)
    for i, (x, z, a) in enumerate(((-0.020, -0.012, 0.5), (0.004, -0.006, -0.4), (0.022, -0.020, 1.1), (-0.008, -0.028, 0.0))):
        b = bean(m, "hc_pkbn")
        b.parent, b.matrix_local = e, tr((x, -0.0108, z)) @ rot(a, 4, "Y") @ Matrix.Scale(1.35, 4)
    e.matrix_world = FAR
    return e


if __name__ == "__main__":
    import sys
    sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "explainer")]
    MobBake(mats())

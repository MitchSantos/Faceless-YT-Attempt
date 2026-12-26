"""EP79: a spring in a horseshoe of pale rock above a valley, on midsummer night. A girl sits there and combs hair that runs down the stone
and into it. What looks like nine waterfalls round the pool are nine more of them. Below: the valley and its fires; the field with the chairs.
The pool lies round (PX, PY), water z = 0; the viewer comes from -Y. Hair is always drawn as hair: parted, the face free."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import banya as BY
import barbe as A
import basso as BS
import belle as BL
import bengal as B
import birch as BI
import boskop as BK
import boto as BT
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import gogae as GO
import gott as GT
import hag as H
import hunan as HU
import khlong as KH
import mere as ME
import murmur as MU
import ruban as RU
import school as SL
import soot as SO
import station as Q
import strand as ST
import timber as TI
import umi as U
import vanity as VAN
import varde as VD
import village as V
import wheat as W

S, C, PI = math.sin, math.cos, math.pi
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
PX, PY, RX, RY = -0.15, 1.55, 1.55, 0.95                        # the pool
WX, WY, WC = 2.95, 3.05, 1.60                                   # the rock behind it: half width, depth, where its middle is
SEAT = V3((0.42, 3.15, 0.52))                                   # where she sits
MINE = V3((1.06, 3.15, 0.52))                                   # where I would
CRACK = V3((-0.60, 2.93, 0.17))                                 # where her hair goes into the rock
# the nine: angle on the rock (0 = straight behind the pool, + = image right), height of the ledge, width of the fall
NINE = ((-80, 1.10, 0.30), (-62, 2.75, 0.24), (-44, 1.55, 0.30), (-27, 3.55, 0.22), (-9, 2.35, 0.25), (15, 3.85, 0.21), (33, 2.55, 0.25), (54, 3.45, 0.23), (74, 1.75, 0.29))
MOON = V3((0.42, 0.62, -0.66)).normalized()                     # the way the light goes


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def gz(x, y):
    """The ground round the pool, the block she sits on with it."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    f = V.nz(x.ravel(), y.ravel(), 1.1, 7.0).reshape(x.shape)
    g = V.nz(x.ravel(), y.ravel(), 4.2, 8.0).reshape(x.shape)
    e = np.sqrt(((x - PX) / RX) ** 2 + ((y - PY) / RY) ** 2) + 0.10 * f
    z = -0.36 + 0.47 * sm((e - 0.84) / 0.26) + (0.035 * f + 0.018 * g) * sm((e - 0.9) / 0.3) + 0.10 * sm((e - 1.6) / 1.6)
    z = z - 0.055 * np.clip(-0.9 - y, 0, 40) * sm((-0.9 - y) / 3.0)      # the way down
    x0, x1, y0 = SEAT.x - 0.46 + 0.05 * g, SEAT.x + 1.10 + 0.05 * f, SEAT.y - 0.30 + 0.035 * g
    k = sm((x - x0) / 0.13 + 0.5) * sm((x1 - x) / 0.13 + 0.5) * sm((y - y0) / 0.10 + 0.5)
    return z + (SEAT.z - 0.012 + 0.012 * g - z) * k


def g1(x, y):
    return float(gz(np.array([float(x)]), np.array([float(y)]))[0])


def wallr(a, z):
    """How far the rock stands back (1 = the plain ellipse), by angle (radians) and height."""
    a, z = np.asarray(a, float), np.asarray(z, float)
    s = a * 3.0
    n1 = V.nz(s.ravel(), z.ravel(), 0.75, 21.0).reshape(s.shape)
    n2 = V.nz(s.ravel(), (z * 1.6).ravel(), 2.3, 22.0).reshape(s.shape)
    n3 = V.nz((s * 1.0).ravel(), (z * 2.4).ravel(), 7.0, 23.0).reshape(s.shape)
    lay = (z * 1.35 + 0.35 * n1 + 0.10 * n2) % 1.0               # beds of stone, each a little further out than the next
    r = 1.0 + 0.030 * z + 0.085 * n1 + 0.040 * n2 + 0.012 * n3 - 0.045 * lay ** 2
    for q, h, _ in NINE:
        q = math.radians(q)
        d = (a - q) * 3.0
        r = r + 0.250 * np.exp(-(((d + 0.10 * n2) / 0.42) ** 2 + ((z - h - 0.44 + 0.12 * n1 - 0.08 * n2) / (0.50 + 0.10 * n1)) ** 2) ** 3) - 0.045 * np.exp(-((d / 0.50) ** 2 + ((z - h + 0.14) / 0.15) ** 2))
    return r


def wallp(a, z):
    a, z = np.asarray(a, float), np.asarray(z, float)
    r = wallr(a, z)
    return np.stack([WX * r * np.sin(a), WC + WY * r * np.cos(a), z], -1)


# ---------------------------------------------------------------- stuff
def _nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"], (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new


def stone(name="fu_rock"):
    """Pale limestone: beds, grey rain streaks, dark and wet towards the water, moss in between."""
    m, nt, b, N, ln = _nodes(name)
    geo, sp = N("NewGeometry"), N("SeparateXYZ")
    ln(geo.outputs["Position"], sp.inputs[0])

    def noise(scale, detail=4, sc=None):
        q = N("TexNoise")
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = scale, detail
        if sc:
            mp = N("Mapping")
            mp.inputs["Scale"].default_value = sc
            ln(geo.outputs["Position"], mp.inputs[0]), ln(mp.outputs[0], q.inputs["Vector"])
        else:
            ln(geo.outputs["Position"], q.inputs["Vector"])
        return q.outputs["Fac"]

    def ramp(f, lo, hi):
        q = N("MapRange")
        q.interpolation_type = "SMOOTHSTEP"
        q.inputs["From Min"].default_value, q.inputs["From Max"].default_value = lo, hi
        ln(f, q.inputs["Value"])
        return q.outputs["Result"]

    def mix(f, a, c, mul=False):
        q = N("MixRGB")
        q.blend_type = "MULTIPLY" if mul else "MIX"
        if hasattr(f, "links"):
            ln(f, q.inputs[0])
        else:
            q.inputs[0].default_value = f
        for i, k in ((1, a), (2, c)):
            if hasattr(k, "links"):
                ln(k, q.inputs[i])
            else:
                q.inputs[i].default_value = (*k, 1)
        return q.outputs[0]
    c = mix(ramp(noise(2.2, 6), 0.34, 0.66), (0.330, 0.315, 0.275), (0.215, 0.212, 0.198))
    c = mix(ramp(noise(3.2, 5, (1.6, 1.6, 0.16)), 0.50, 0.68), c, (0.105, 0.110, 0.108))
    c = mix(ramp(noise(26.0, 3), 0.36, 0.70), c, mix(0.5, c, (0.130, 0.128, 0.118)))
    c = mix(ramp(noise(2.6, 7), 0.57, 0.70), c, (0.070, 0.088, 0.046))
    wet = N("MapRange")
    wet.interpolation_type = "SMOOTHSTEP"
    wet.inputs["From Min"].default_value, wet.inputs["From Max"].default_value = 0.30, 0.03
    ln(sp.outputs["Z"], wet.inputs["Value"])
    c = mix(wet.outputs["Result"], c, mix(1.0, c, (0.34, 0.37, 0.36), True))
    ln(c, b.inputs["Base Color"])
    ro = N("MapRange")
    ro.inputs["To Min"].default_value, ro.inputs["To Max"].default_value = 0.88, 0.30
    ln(wet.outputs["Result"], ro.inputs["Value"]), ln(ro.outputs["Result"], b.inputs["Roughness"])
    bp = N("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.75, 0.03
    ad = N("Math")
    ad.operation = "ADD"
    ln(noise(9.0, 8), ad.inputs[0]), ln(noise(4.0, 6, (1, 1, 3.5)), ad.inputs[1]), ln(ad.outputs[0], bp.inputs["Height"]), ln(bp.outputs[0], b.inputs["Normal"])
    BI.air(m, 0.010, 0.75)
    return m


def silver(name="fu_silver", col=(0.42, 0.50, 0.55), dark=(0.20, 0.26, 0.31)):
    """Hair as pale as falling water. Attribute way: metres from the parting; glints run down it. Returns material, time, strength of the glints."""
    m, nt, b, N, ln = _nodes(name)
    at, ad, no, rp, mx, mu = N("Attribute"), N("Math"), N("TexNoise"), N("MapRange"), N("MixRGB"), N("Math")
    at.attribute_name = "way"
    sp, cb = N("SeparateXYZ"), N("CombineXYZ")
    ln(at.outputs["Vector"], sp.inputs[0])
    ad.operation, ad.inputs[1].default_value = "SUBTRACT", 0.0
    ln(sp.outputs["X"], ad.inputs[0]), ln(ad.outputs[0], cb.inputs["X"]), ln(sp.outputs["Y"], cb.inputs["Y"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 3.4, 3
    ln(cb.outputs[0], no.inputs["Vector"])
    rp.inputs["From Min"].default_value, rp.inputs["From Max"].default_value = 0.50, 0.72
    ln(no.outputs["Fac"], rp.inputs["Value"])
    mx.inputs[1].default_value, mx.inputs[2].default_value = (*dark, 1), (*col, 1)
    ln(sp.outputs["Z"], mx.inputs[0]), ln(mx.outputs[0], b.inputs["Base Color"])
    mu.operation, mu.inputs[1].default_value = "MULTIPLY", 0.10
    ln(rp.outputs["Result"], mu.inputs[0]), ln(mu.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (0.62, 0.78, 0.92, 1)
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.42, 0.55
    return m, ad.inputs[1], mu.inputs[1]


def turf(name="fu_grass"):
    """Meadow at night with a trodden path. Attribute pth: 1 on the path."""
    m, nt, b, N, ln = _nodes(name)
    at, geo = N("Attribute"), N("NewGeometry")
    at.attribute_name = "pth"
    out = []
    for sc_, a, c in ((0.9, (0.040, 0.054, 0.020), (0.075, 0.082, 0.034)), (9.0, (0.230, 0.200, 0.150), (0.150, 0.128, 0.094))):
        q, x = N("TexNoise"), N("MixRGB")
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = sc_, 6
        ln(geo.outputs["Position"], q.inputs["Vector"]), ln(q.outputs["Fac"], x.inputs[0])
        x.inputs[1].default_value, x.inputs[2].default_value = (*a, 1), (*c, 1)
        out.append(x.outputs[0])
    x = N("MixRGB")
    ln(at.outputs["Fac"], x.inputs[0]), ln(out[0], x.inputs[1]), ln(out[1], x.inputs[2]), ln(x.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    BI.air(m, 0.006, 0.80)
    return m


def mats():
    m = MU.mats()
    n, g, met = D.mat, Q.gloss, BI._metal
    m["fu_rock"] = stone()
    m["fu_silver"], m["fu_run"], m["fu_glint"] = silver()
    m["fu_water"], m["fu_ww"], m["fu_ripple"] = KH.water("fu_water", 0.045)
    m["fu_gold"] = BS._lit(met(n("fu_gold", (1.00, 0.56, 0.12), 0.30, (0.86, 0.42, 0.08), 60, 0.10), 0.9), (1.0, 0.50, 0.09), 0.150)
    m["fu_hair"] = g(n("fu_hair", (0.052, 0.024, 0.013), 0.40, (0.100, 0.050, 0.026), 240, 0.05), 0.36, 0.45)
    m["fu_skin"] = n("fu_skin", (0.600, 0.375, 0.270), 0.5, (0.545, 0.320, 0.225), 26, 0.04)
    m["fu_hand"] = RU.skin("fu_hand", (0.560, 0.345, 0.245), (0.500, 0.290, 0.200), (0.560, 0.250, 0.190), (0.300, 0.170, 0.125), 0.04)
    m["fu_pale"] = RU.skin("fu_pale", (0.420, 0.430, 0.430), (0.340, 0.355, 0.365), (0.400, 0.350, 0.350), (0.200, 0.205, 0.215), 0.06)
    m["fu_nail"], m["fu_iris"] = n("fu_nail", (0.640, 0.420, 0.340), 0.35), n("fu_iris", (0.085, 0.105, 0.050), 0.2, (0.050, 0.060, 0.026), 160)
    m["fu_tee"] = VD.stripes("fu_tee", [(0.640, 0.625, 0.590), (0.640, 0.625, 0.590), (0.640, 0.625, 0.590), (0.110, 0.260, 0.420)], 0.075, "Z", 0.05)
    m["fu_jean"], m["fu_jeand"] = n("fu_jean", (0.120, 0.190, 0.300), 0.95, (0.085, 0.140, 0.235), 240, 0.35), n("fu_jeand", (0.050, 0.075, 0.120), 0.95, (0.036, 0.054, 0.090), 240, 0.35)
    m["fu_shoe"], m["fu_shoep"] = n("fu_shoe", (0.660, 0.650, 0.640), 0.5, (0.580, 0.570, 0.560), 40, 0.05), n("fu_shoep", (0.560, 0.130, 0.260), 0.5)
    m["fu_ledp"], m["fu_ledpk"] = V.emit("fu_ledp", (1.0, 0.10, 0.42), 0.0)
    m["fu_ledb"], m["fu_ledbk"] = V.emit("fu_ledb", (0.10, 0.36, 1.0), 0.0)
    m["fu_moss"] = n("fu_moss", (0.040, 0.062, 0.026), 0.95, (0.070, 0.095, 0.036), 30, 0.7)
    m["fu_fern"] = n("fu_fern", (0.036, 0.074, 0.030), 0.7, (0.060, 0.110, 0.040), 6, 0.2)
    m["fu_cloth"] = n("fu_cloth", (0.330, 0.050, 0.045), 0.95, (0.270, 0.038, 0.036), 320, 0.35)
    m["fu_hairm"] = g(n("fu_hairm", (0.030, 0.021, 0.016), 0.42, (0.058, 0.040, 0.030), 240, 0.05), 0.38, 0.45)
    m["fu_teem"] = n("fu_teem", (0.560, 0.330, 0.050), 0.95, (0.490, 0.280, 0.040), 300, 0.2)
    m["fu_wool"] = n("fu_wool", (0.300, 0.085, 0.045), 0.95, (0.235, 0.064, 0.036), 330, 0.14)
    m["fu_enam"] = g(n("fu_enam", (0.560, 0.600, 0.610), 0.22, (0.500, 0.540, 0.550), 30, 0.03), 0.20, 0.55)
    m["fu_rim"] = g(n("fu_rim", (0.030, 0.070, 0.160), 0.25), 0.22, 0.5)
    m["fu_grass"], m["fu_blade"] = turf(), n("fu_blade", (0.050, 0.072, 0.024), 0.85, (0.085, 0.100, 0.036), 5, 0.1)
    m["fu_leaf"], m["fu_far"] = n("fu_leaf", (0.022, 0.034, 0.016), 0.95, (0.034, 0.048, 0.020), 7, 0.5), n("fu_far", (0.018, 0.034, 0.048), 1.0)
    m["fu_house"], m["fu_win"] = n("fu_house", (0.330, 0.315, 0.285), 0.95), V.emit("fu_win", (1.0, 0.62, 0.24), 3.2)[0]
    m["fu_roof"] = n("fu_roof", (0.120, 0.062, 0.044), 0.95)
    m["fu_ember"] = V.emit("fu_ember", (1.0, 0.36, 0.06), 9.0)[0]
    m["fu_bark"], m["fu_char"] = n("fu_bark", (0.120, 0.082, 0.052), 0.95, (0.070, 0.048, 0.032), 22, 0.7), n("fu_char", (0.020, 0.015, 0.012), 0.95, (0.050, 0.026, 0.014), 14, 0.7)
    for k, (c, d) in enumerate((((0.420, 0.070, 0.050), (0.350, 0.055, 0.042)), ((0.080, 0.200, 0.330), (0.060, 0.160, 0.280)), ((0.460, 0.330, 0.080), (0.400, 0.280, 0.060)), ((0.110, 0.260, 0.170), (0.085, 0.215, 0.140)))):
        m[f"fu_chair{k}"] = n(f"fu_chair{k}", c, 0.95, d, 260, 0.2)
    m["fu_coata"], m["fu_coatb"], m["fu_trou"] = n("fu_coata", (0.070, 0.090, 0.120), 0.95, (0.055, 0.072, 0.098), 210, 0.2), n("fu_coatb", (0.200, 0.150, 0.090), 0.95, (0.165, 0.122, 0.072), 210, 0.2), n("fu_trou", (0.070, 0.066, 0.064), 0.95, (0.055, 0.052, 0.050), 230, 0.2)
    m["fu_old"] = RU.skin("fu_old", (0.560, 0.450, 0.390), (0.480, 0.370, 0.320), (0.560, 0.330, 0.290), (0.230, 0.170, 0.160), 0.06)
    m["fu_dress"] = n("fu_dress", (0.260, 0.130, 0.110), 0.9, (0.190, 0.095, 0.085), 380, 0.25)
    m["fu_linen"] = n("fu_linen", (0.620, 0.600, 0.540), 0.85, (0.520, 0.500, 0.450), 420, 0.2)
    m["fu_thread"] = n("fu_thread", (0.085, 0.030, 0.090), 0.9, (0.060, 0.022, 0.065), 400, 0.3)
    m["fu_wood"] = U._wood("fu_wood", (0.300, 0.170, 0.085), (0.200, 0.105, 0.050), "x", 5.0, 0.12)
    for k, c in enumerate(((0.560, 0.110, 0.070), (0.050, 0.060, 0.070), (0.080, 0.250, 0.420), (0.090, 0.300, 0.180))):
        m[f"fu_grip{k}"] = n(f"fu_grip{k}", c, 0.4)
    m["fu_steel"] = met(n("fu_steel", (0.62, 0.64, 0.66), 0.26, (0.50, 0.52, 0.55), 40, 0.05), 1.0)
    BS._lit(m["fu_steel"], (0.70, 0.76, 0.84), 0.07)
    m["fu_deep"] = n("fu_deep", (0.030, 0.040, 0.050), 0.95)
    m["fu_glass"] = Q.gloss(met(n("fu_glass", (0.70, 0.74, 0.76), 0.05), 1.0), 0.04, 0.6)
    return m


# ---------------------------------------------------------------- hair that lies on things
def flow(P, k=48, smooth=3):
    """P (n, controls, 3) -> n smooth lines of k points, evenly spaced by the mean way."""
    P = np.asarray(P, float)
    n, c, _ = P.shape
    d = np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0)
    s = np.concatenate([[0], np.cumsum(d)])
    u = np.linspace(0, s[-1], k)
    j = np.clip(np.searchsorted(s, u, "right") - 1, 0, c - 2)
    f = ((u - s[j]) / (s[j + 1] - s[j]))[None, :, None]
    p0, p1, p2, p3 = P[:, np.maximum(j - 1, 0)], P[:, j], P[:, j + 1], P[:, np.minimum(j + 2, c - 1)]
    h = (s[j + 1] - s[j])[None, :, None]
    h0, h2 = (s[j] - s[np.maximum(j - 1, 0)])[None, :, None], (s[np.minimum(j + 2, c - 1)] - s[j + 1])[None, :, None]
    t1 = np.where(h0 > 1e-9, (p2 - p0) / np.maximum(h0 + h, 1e-9), (p2 - p1) / h)
    t2 = np.where(h2 > 1e-9, (p3 - p1) / np.maximum(h2 + h, 1e-9), (p2 - p1) / h)
    X = (2 * f ** 3 - 3 * f ** 2 + 1) * p1 + (f ** 3 - 2 * f ** 2 + f) * h * t1 + (3 * f ** 2 - 2 * f ** 3) * p2 + (f ** 3 - f ** 2) * h * t2
    for _ in range(smooth):
        X[:, 1:-1] = (X[:, :-2] + 2 * X[:, 1:-1] + X[:, 2:]) / 4
    return X


class Mane:
    """Many fine hairs as one object of curves. put(P): new lines of the same shape. way: metres from the root, for the glints that run down."""

    def __init__(self, name, P, w, m, seed=1):
        n, k = P.shape[:2]
        self.n, self.k = n, k
        r = np.random.default_rng(seed)
        cu = bpy.data.hair_curves.new(name)
        cu.add_curves([k] * n)
        w = (np.asarray(w, float) if np.ndim(w) else np.full(k, float(w)))[None] * r.uniform(0.65, 1.25, (n, 1))
        s = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1)
        a = np.stack([s, np.repeat(r.uniform(0, 9, (n, 1)), k, 1), np.repeat(np.clip(r.normal(0.5, 0.3, (n, 1)), 0, 1), k, 1)], -1)
        for nm, kind, key, v in (("radius", "FLOAT", "value", w), ("way", "FLOAT_VECTOR", "vector", a)):
            q = cu.attributes.get(nm) or cu.attributes.new(nm, kind, "POINT")
            q.data.foreach_set(key, v.astype(np.float32).ravel())
        cu.materials.append(m)
        self.cu = cu
        self.o = bpy.data.objects.new(name, cu)
        bpy.context.scene.collection.objects.link(self.o)
        self.put(P)

    def put(self, P):
        self.cu.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel())
        self.cu.update_tag()


def comb(m, par=None, k=1.0, key="fu_gold"):
    """A gold comb: a curved back with leaves on it, long teeth down (-Z). The origin sits in the middle of the back; it lies in the plane XZ."""
    e = H.empty("fu_comb", par)
    n, w = 41, 0.066
    top = lambda u: 0.020 + 0.022 * max(0.0, C(PI * u / 2)) ** 0.8 + 0.0035 * abs(S(4 * PI * u))    # noqa: E731
    for d, y0, y1, in ((0.0, -0.0032, 0.0032), (0.0042, -0.0045, 0.0045)):
        vs, fs = [], []
        for i in range(n):
            u = -1 + 2 * i / (n - 1)
            for y in (y0, y1):
                vs += [(w * u * (1 - d * 3), y, -0.004 + d), (w * u * (1 - d * 3), y, top(u) - d)]
        for i in range(n - 1):
            a, b = 4 * i, 4 * i + 4
            fs += [(a, b, b + 1, a + 1), (a + 3, b + 3, b + 2, a + 2), (a + 1, b + 1, b + 3, a + 3), (a + 2, b + 2, b, a)]
        fs += [(0, 1, 3, 2), (4 * n - 4, 4 * n - 2, 4 * n - 1, 4 * n - 3)]
        E.solid("fu_combb", vs, fs, m[key], e, False)
    it = []
    for i in range(19):
        x = -w + 0.0036 + (2 * w - 0.0072) * i / 18
        L = 0.066 if 0 < i < 18 else 0.074
        it.append((tr((x, 0, -0.004 - L / 2)), (0.0046 if i in (0, 18) else 0.0026, 0.0040, L)))
    BZ.boxes("fu_teeth", it, m[key], e)
    for i in range(5):                                          # beads along the back
        u = -0.72 + 0.36 * i
        o = lathe("fu_bead", [(0.0001, -0.0045), (0.0036, -0.0028), (0.0046, 0.0), (0.0036, 0.0028), (0.0001, 0.0045)], m[key], e, n=16)
        o.location = (w * u, -0.0052, 0.013 + 0.010 * C(PI * u / 2))
    e.scale = (k, k, k)
    return e


# ---------------------------------------------------------------- the nine
_ZZ = np.linspace(-0.3, 5.0, 214)


def hang(a, z):
    """Where something lies that falls down the rock from height z0: it leaves the stone at every ledge and comes back to it slowly."""
    aa = np.linspace(-2.0, 2.0, 321)
    if not hasattr(hang, "t"):
        r = wallr(*np.meshgrid(aa, _ZZ)) - 0.024
        for i in range(len(_ZZ) - 2, -1, -1):                   # from the top down
            r[i] = np.minimum(r[i], r[i + 1] + 0.0045)
        hang.t = r
    a, z = np.asarray(a, float), np.asarray(z, float)
    u, v = np.clip((a - aa[0]) / (aa[1] - aa[0]), 0, 319.99), np.clip((z - _ZZ[0]) / (_ZZ[1] - _ZZ[0]), 0, 212.99)
    i, j = v.astype(int), u.astype(int)
    f, g = v - i, u - j
    r = (hang.t[i, j] * (1 - g) + hang.t[i, j + 1] * g) * (1 - f) + (hang.t[i + 1, j] * (1 - g) + hang.t[i + 1, j + 1] * g) * f
    return np.stack([WX * r * np.sin(a), WC + WY * r * np.cos(a), z], -1)


class Still(RU.Head):
    """A calm pale face. Her hair is made elsewhere."""

    def _hair(self, r, m, grey):
        self.bun = V3((0, 0.09, 0.03))
        c = V3(RU.SKULL)
        rows = []
        for i in range(65):
            a = -PI + 2 * PI * i / 64
            lo = float(np.interp(abs(a), (0, 0.7, 1.15, 1.45, 1.8, 2.4, 3.15), (0.80, 0.66, 0.34, 0.02, -0.16, -0.40, -0.44)))
            rows.append([tuple(self.on((S(a) * C(b_), -C(a) * C(b_), S(b_)), 0.0030)) for b_ in np.linspace(lo, PI / 2, 18)])
        self.hair = [D.loft(self.name + "_cap", rows, m, self.head, cap=False, closed=False)]


class Nine:
    """Nine figures in hollows of the rock, silver hair that pours over the ledge and down to the pool. Each has a hand and a gold comb.
    set(on, t, k): k = where the stroke is (None: by the clock)."""

    def __init__(self, m, near=(2,), count=2300):
        self.m, self.q, self.face = m, [], None
        r = np.random.default_rng(12)
        for i, (a, h, wd) in enumerate(NINE):
            a = math.radians(a)
            lip = V3(wallp(a, h).tolist())
            f = V3((-math.sin(a) * 0.86, -math.cos(a), 0)).normalized()              # the way it faces
            f = (f + V3((0, -0.30, 0))).normalized()
            x = V3((-f.y, f.x, 0))
            at = lip - f * 0.30 + V3((0, 0, 0.03))
            P = self._lines(r, int(count * (1.5 if i in near else 1.0)), a, h, wd, at, f, x, i in near)
            hr = Mane(f"fu_nine{i}", P, np.interp(np.linspace(0, 1, P.shape[1]), (0, 0.15, 1), (0.0007, 0.0010, 0.0014)) * (0.85 if i in near else 1.25), m["fu_silver"], 30 + i)
            core = self._core(i, at, f, x, i in near)
            hd = B.Hand(f"fu_nh{i}", m["fu_pale"], m["fu_nail"], s=1, size=0.92, long=1.06, thin=0.86, knob=0.12, arm=0.13)
            self.q.append(dict(hair=hr.o, core=core, h=hd, comb=comb(m), at=at, f=f, x=x))
        for i in near[:1]:                                      # one of them has a face
            q = self.q[i]
            h = self.face = Still("fu_still", "lady", m, m["fu_old"], None, m["fu_iris"], m["fu_silver"], 3, True, False)
            SO.neckless(h, -0.150)
            M = Matrix((q["x"], -q["f"], V3((0, 0, 1)))).transposed().to_4x4()
            M.translation = q["at"]
            self.fm = M @ tr((0, -0.004, 0.625))
            q["core"] = [*q["core"], *[o for o in fam(h.root) if o.type != "EMPTY"]]
        self.obs = [q["hair"] for q in self.q] + [o for q in self.q for o in (*q["core"], q["h"].ob, q["h"].nob, *[o for o in fam(q["comb"]) if o.type == "MESH"])]
        self.set(False)

    def _core(self, i, at, f, x, face):
        """What the hair lies on: a small seated shape, as dark as the hollow it sits in."""
        out = []
        M = Matrix((x, -f, V3((0, 0, 1)))).transposed().to_4x4()
        M.translation = at
        for prof, p, sc in (([(0.0001, 0.150), (0.055, 0.138), (0.090, 0.090), (0.098, 0.030), (0.086, -0.045), (0.055, -0.100), (0.0001, -0.125)], (0, 0.0, 0.62), (0.88, 1.02, 0.98)),
                            ([(0.0001, 0.480), (0.060, 0.470), (0.130, 0.420), (0.155, 0.330), (0.165, 0.100), (0.170, -0.020), (0.0001, -0.03)], (0, 0.02, 0.0), (1.02, 0.66, 1.0))):
            if face and p[2] > 0.3:
                continue
            o = lathe(f"fu_core{i}", MU.MI.round6(prof, 5), self.m["fu_dress" if face else "fu_deep"], None, n=60)
            o.matrix_world = M @ tr(p) @ Matrix.Diagonal((*sc, 1))
            out.append(o)
        if face:                                                # an old dress with a white collar and buttons
            for k, (r_, z_) in enumerate(((0.050, 0.474), (0.058, 0.464))):
                o = B.torus("fu_ncol", r_, 0.0070, 0, self.m["fu_linen"], None, 1.0)
                o.matrix_world = M @ tr((0, 0.016 - 0.004 * k, z_)) @ rot(0.16, 4, "X") @ Matrix.Diagonal((1.0, 0.92, 1, 1))
                out.append(o)
            for k in range(5):
                z_ = 0.425 - 0.050 * k
                o = lathe("fu_nbut", [(0.0001, 0.0), (0.0070, 0.0), (0.0070, 0.0025), (0.0001, 0.0040)], self.m["fu_linen"], None, n=20)
                o.matrix_world = M @ tr((0, 0.02 - 0.66 * float(np.interp(z_, (0.100, 0.330, 0.420, 0.470), (0.166, 0.156, 0.131, 0.062))) - 0.001, z_)) @ rot(PI / 2, 4, "X")
                out.append(o)
        return out

    def _lines(self, r, n, a, h, wd, at, f, x, near):
        s = r.choice((-1, 1), n)[:, None]
        u = r.random((n, 1)) ** 0.8                             # 0 at the parting, 1 at the ear
        b = r.random((n, 1))                                    # how far forward on the head
        F, X, Z = np.array(f)[None], np.array(x)[None], np.array((0, 0, 1.0))[None]
        O = np.array(at)[None]
        th = r.uniform(0, 1, (n, 1))
        g = 0.12 + 0.88 * u if near else u
        if near:                                                # the near one keeps her face free
            hc = O + Z * 0.62
            v = 2 * b - 1                                       # close to the skull, the forehead free, behind the ears and over the shoulders
            pts = [hc + X * s * (0.002 + 0.006 * u) + F * (-0.012 + 0.084 * v) + Z * (0.127 - 0.028 * v ** 2),
                   hc + X * s * (0.058 + 0.010 * g) + F * (-0.018 + 0.082 * v) + Z * (0.110 - 0.012 * u - 0.014 * v ** 2),
                   hc + X * s * (0.092 + 0.006 * g) + F * (-0.030 + 0.056 * v) + Z * (0.040 - 0.02 * u),
                   hc + X * s * (0.085 + 0.020 * g) + F * (-0.032 + 0.040 * v) - Z * 0.056,
                   hc + X * s * (0.074 + 0.052 * g) + F * (0.022 + 0.030 * v) - Z * 0.160]
        else:                                                   # the others have let their heads sink; one looks down on the parting
            hc = O + Z * 0.52 + F * 0.07
            fr = 0.35 + 0.65 * b
            pts = [hc + X * s * 0.004 + F * (-0.05 + 0.11 * b) + Z * (0.118 - 0.030 * b),
                   hc + X * s * (0.058 * (0.25 + 0.75 * u)) + F * (-0.03 + 0.135 * b) + Z * (0.108 - 0.045 * b - 0.012 * u),
                   hc + X * s * (0.104 * (0.12 + 0.88 * u)) + F * (0.035 + 0.090 * fr) + Z * (0.010 - 0.03 * u),
                   hc + X * s * (0.112 * (0.10 + 0.90 * u)) + F * (0.055 + 0.070 * fr) - Z * 0.110]
        pts += [
               O + X * s * ((0.076 + 0.088 * g) if near else (0.030 + 0.135 * g)) + F * (0.130 + 0.040 * th) + Z * 0.340,
               O + X * s * ((0.056 + 0.114 * g) if near else (0.010 + 0.160 * g)) + F * (0.200 + 0.050 * th) + Z * 0.130,
               O + X * s * (0.005 + (wd * 0.74) * u) + F * (0.300 + 0.030 * th) + Z * (0.030 + 0.030 * th)]
        w0 = s * (0.015 + 0.985 * u)
        bot = 0.03
        zs = [v for v in np.arange(h - 0.13, bot, -0.20)] + [bot, -0.10]
        for j, z in enumerate(zs):
            q = min(1.0, (h - z) / max(0.6, h))
            wide = wd * (0.80 + 0.34 * q + 0.12 * math.sin(4.3 * z + a * 7))
            an = a + w0[:, 0] * wide / 3.0 + 0.016 * np.sin(7 * w0[:, 0] + 3.1 * z)
            p = hang(an, np.full(n, z)) + F * (0.012 + 0.060 * th + 0.030 * math.exp(-(h - z) / 0.2))
            pts.append(p)
        P = np.stack(pts, 1)
        k = int(24 + 8 * h)
        X_ = flow(P, k, 2)
        c = np.round(w0[:, 0] * 13 + 0.25 * r.normal(size=n)) / 13                    # locks
        pull = np.linspace(0, 1, k) ** 1.3
        X_ += (X * ((c[:, None] - w0) * wd * 0.42))[:, None] * pull[None, :, None]
        ph = 6.28 * (np.sin(c * 91.7) % 1)
        X_ += X[:, None] * (0.009 * np.sin(np.linspace(0, 8 * h, k)[None] + ph[:, None]) * pull)[..., None]
        return X_ + r.normal(size=(n, 1, 3)) * 0.004

    def stroke(self, t):
        """0 at the top of the stroke, 1 at the bottom; down slowly, up quickly. All nine in time."""
        u = (t / 3.2) % 1.0
        return sm(u / 0.72) if u < 0.72 else 1 - sm((u - 0.72) / 0.28)

    def set(self, on=True, t=0.0, k=None, lids=0.0, nod=0.22, yaw=0.0, gaze=(0, 0)):
        show(self.obs, on)
        if not on:
            return
        if self.face:
            self.face.root.matrix_world = self.fm
            self.face.set(yaw=yaw, nod=nod, tilt=0.0, gaze=gaze, lids=lids, jaw=0.0, smile=0.0)
        self.m["fu_run"].default_value = 0.55 * t
        up = (t / 3.2) % 1.0 > 0.72 and k is None
        k = float(self.stroke(t)) if k is None else k
        for q in self.q:
            f, x, Z = q["f"], q["x"], V3((0, 0, 1))
            p = q["at"] + f * (0.200 + 0.105 * k + (0.05 * S(PI * k) if up else 0.0)) + Z * (0.44 - 0.34 * k) - x * 0.080
            q["comb"].matrix_world = tr(p) @ Matrix((x, -f, Z)).transposed().to_4x4() @ rot(-0.35 - 0.3 * k, 4, "X")
            F_, n_ = (f * 0.62 + x * 0.34 - Z * 0.42).normalized(), (-Z * 0.80 - f * 0.40 + x * 0.10).normalized()
            q["h"].set((0.50, 0.55, 0.60, 0.66), 0.62)
            q["h"].place(B.grip(p - F_ * 0.086 - n_ * 0.030 + Z * 0.022, F_, n_))


# ---------------------------------------------------------------- the basin
def cracked(m, par, at=(-0.82, 3.20, 0.03), to=(0.70, -0.72), size=(0.37, 0.40, 0.45)):
    """A stone at the foot of her block with a black crack in it, wide enough at the bottom for a rope of hair."""
    from mathutils import noise
    nu, nv = 380, 190
    a0 = math.atan2(to[1], to[0])
    P, dark = [], []
    for j in range(nv):
        e = -0.5 * PI + PI * j / (nv - 1)
        for i in range(nu):
            a = a0 + PI + 2 * PI * i / nu
            d = V3((C(a) * C(e), S(a) * C(e), S(e)))
            k = 1 / math.sqrt((d.x / size[0]) ** 2 + (d.y / size[1]) ** 2 + (d.z / size[2]) ** 2)
            f = 0.10 * noise.noise(d * 1.7 + V3((3, 1, 7))) + 0.050 * noise.noise(d * 4.1) + 0.016 * noise.noise(d * 11.0) + 0.006 * noise.noise(d * 27.0)
            q = noise.noise(d * 2.6 + V3((9, 2, 4)))            # a few flat faces
            k *= 1 + f - 0.05 * max(0.0, q - 0.1)
            z = at[2] + k * d.z
            y = (a - a0 - 2 * PI) * k * C(e) - 0.020 * S(17 * z + 0.6) - 0.012 * S(41 * z)
            w = float(np.interp(z, (0.0, 0.08, 0.17, 0.24, 0.31, 0.40, 0.49, 0.53), (0.030, 0.050, 0.060, 0.046, 0.022, 0.013, 0.007, 0.0)))
            x = max(0.0, min(1.0, (w - abs(y)) / 0.014)) if abs(a - a0 - 2 * PI) < 1.2 else 0.0
            x = x * x * (3 - 2 * x)
            k -= 0.20 * x * min(1.0, w / 0.02) * min(1, k / 0.3)
            P.append((at[0] + k * d.x, at[1] + k * d.y, z if x < 0.5 else at[2] + k * d.z))
            dark.append(x > 0.55)
    F = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu)]
    o = E.solid("fu_crack", P, F, m["fu_rock"], par, True)
    o.data.materials.append(m["fu_deep"])
    o.data.polygons.foreach_set("material_index", np.array([int(dark[f[0]] and dark[f[2]]) for f in F], np.int32))
    return o


class Basin:
    """Rock, ground, water, ferns. set(on, t)."""

    def __init__(self, m, rng):
        self.m = m
        r = self.root = H.empty("fu_basin")
        nz, na = 170, 420
        zz = -0.35 + 7.6 * np.linspace(0, 1, nz) ** 1.12

        def wall(u, v):
            return tuple(np.moveaxis(wallp((u - 0.5) * 2 * math.radians(112), np.interp(v, np.linspace(0, 1, nz), zz)), -1, 0))
        V.grid("fu_wall", na, nz, wall, m["fu_rock"]).parent = r
        V.grid("fu_ground", 330, 330, lambda u, v: (-5.2 + 10.4 * u, -6.0 + 11.4 * v, gz(-5.2 + 10.4 * u, -6.0 + 11.4 * v)), m["fu_rock"]).parent = r
        x0, x1, y0, y1 = SEAT.x - 0.80, SEAT.x + 1.45, SEAT.y - 0.75, SEAT.y + 0.7
        V.grid("fu_block", 230, 150, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, gz(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v) + 0.004 - 0.05 * sm((np.maximum(np.abs(2 * u - 1), np.abs(2 * v - 1)) - 0.90) / 0.1)), m["fu_rock"]).parent = r
        self.w = Q.plane("fu_pool", PX - RX * 1.25, PX + RX * 1.25, PY - RY * 1.3, PY + RY * 1.35, 0.0, m["fu_water"], 2, 2, r)
        # loose stones, most of them at the foot of the rock
        me = [D.rock_mesh(random.Random(40 + k), m["fu_rock"], 0.72) for k in range(4)]
        for i in range(46):
            a = rng.uniform(-1.9, 1.9)
            p = wallp(a, 0.1)
            f = rng.uniform(0.80, 0.97) if i < 34 else rng.uniform(0.60, 0.8)
            x, y = float(p[0]) * f, WC + (float(p[1]) - WC) * f
            if ((x - PX) / RX) ** 2 + ((y - PY) / RY) ** 2 < 1.35 or (-1.35 < x - SEAT.x < 1.9 and y > 2.2):
                continue
            s = rng.uniform(0.08, 0.26)
            D.put(me[i % 4], x, y, g1(x, y) + s * 0.15, s, rng.uniform(0, 6), rng.uniform(-0.3, 0.3)).parent = r
        cracked(m, r)
        fe = D.fern(random.Random(3), m["fu_fern"])
        for i in range(30):
            a, z = rng.uniform(-1.75, 1.75), rng.choice((0.25, 0.5, 1.4, 2.6, 3.4, 4.4)) + rng.uniform(-0.2, 0.2)
            if min((abs(a - math.radians(q[0])) * 3.0 - 0.30) for q in NINE) < 0 and z < 4.0:
                continue
            p = wallp(a, z)
            o = D.put(fe, float(p[0]) * 0.985, float(p[1]) - 0.04, float(p[2]), rng.uniform(0.20, 0.42), rng.uniform(0, 6), 0.4)
            o.parent = r
        self.all = [o for o in fam(r) if o.type == "MESH"]
        self.set(False)

    def set(self, on=True, t=0.0):
        show(self.all, on)
        self.m["fu_ww"].default_value = 0.35 * t


# ---------------------------------------------------------------- the girl
def trainers(m, p, name, up, down):
    """New shoes, legs and shorts for a pupil. up: they sit (knees bent, sole at height up) or None: they stand."""
    for o in list(fam(p.h.root)):
        if "f_tie" in o.name:
            bpy.data.objects.remove(o)
    for o in list(p.objs()):
        if o.name.startswith(("h_jean", name + "_shin", name + "_sock", name + "_skirt") if up is not None else ("zzz",)) or "plait" in o.name:
            if o.type == "CURVE":
                o.data.splines.clear()
            else:
                o.data = o.data.copy()
                o.modifiers.clear(), o.data.clear_geometry()
    if up is None:
        return
    R, KN = p.g.root, down
    for s in (-1, 1):
        P = [V3((s * 0.074, 0.05, 0.704)), V3((s * 0.082, -0.18, 0.708)), V3((s * 0.088, KN + 0.085, 0.708)), V3((s * 0.090, KN + 0.014, 0.690)), V3((s * 0.090, KN - 0.006, 0.640)),
             V3((s * 0.088, KN + 0.002, 0.560)), V3((s * 0.086, KN + 0.012, up + 0.08))]
        pts, rows, jn, side = D.bez(P, 60), [], [], V3((1, 0, 0))
        for j, c in enumerate(pts):
            d = (pts[min(j + 1, 60)] - pts[max(j - 1, 0)]).normalized()
            q, u = side.cross(d).normalized(), j / 60
            r = float(np.interp(u, (0, 0.28, 0.44, 0.52, 0.66, 0.80, 1), (0.066, 0.058, 0.051, 0.048, 0.049, 0.044, 0.033)))
            rows.append([tuple(c + side * (C(a) * r) + q * (S(a) * r)) for a in [2 * PI * i / 36 for i in range(36)]])
            if u < 0.27:
                w = r + 0.012 + 0.010 * u / 0.27
                jn.append([tuple(c + side * (C(a) * w * (1 + 0.02 * S(5 * a))) + q * (S(a) * w)) for a in [2 * PI * i / 36 for i in range(36)]])
        D.loft(name + "_leg", rows, m["fu_hand"], R)
        D.loft(name + "_cut", jn, m["fu_jean"], R, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
        lathe(name + "_sockl", [(0.034, 0.050), (0.045, 0.060), (0.045, 0.125), (0.051, 0.130), (0.051, 0.160), (0.040, 0.162)], m["sockw"], R, (s * 0.086, KN + 0.014, up), 32, False)
    lathe(name + "_hip", [(0.0001, 0.628), (0.090, 0.630), (0.136, 0.650), (0.146, 0.700), (0.140, 0.780), (0.128, 0.800), (0.0001, 0.802)], m["fu_jean"], R, (0, 0.012, 0), 48, False).scale = (1.05, 0.86, 1.0)
    stand = p.stand

    def sit(*a, **kw):
        M = stand(*a, **kw)
        for lg in p.g.legs:                                     # only the shoes hang here now
            lg.rotation_euler, lg.location = (0, 0, 0), (0, KN + 0.012, 0.70 + up)
        return M
    p.stand = sit


def cutoff(L, way, g):
    """Hairs of length g (n,): everything past it falls back on the point where it ends."""
    n, k, _ = L.shape
    g = np.broadcast_to(np.asarray(g, float), (n,))[:, None]
    j = np.clip((way < g).sum(1) - 1, 0, k - 2)
    i = np.arange(n)
    f = np.clip((g[:, 0] - way[i, j]) / np.maximum(way[i, j + 1] - way[i, j], 1e-6), 0, 1)
    tip = L[i, j] + (L[i, j + 1] - L[i, j]) * f[:, None]
    return np.where((way <= g)[..., None], L, tip[:, None])


class Vera:
    """Twelve: a striped T-shirt, cut-off jeans, trainers with lights in the heels, and hair that runs over the stone into a crack and into the pool.
    sit(...) poses her on the block; aside: 0 her hair lies over her feet, 1 she has drawn it away; k: 0..1 where the comb is.
    who="me": the one who tells it, on the same block, whose hair is only starting (grown: metres)."""
    K = 0.86

    def __init__(self, m, n=5200, who="vera"):
        self.m, self.me = m, who == "me"
        v = not self.me
        p = self.p = SL.pupil(m, who, self.K, "fu_skin", "fu_hand", "fu_nail", "fu_hair" if v else "fu_hairm", "girl" if v else "boy", "fu_tee" if v else "fu_teem", "fu_jean", "fu_shoe", iris="fu_iris", short=True)
        self.UP, self.KN = 0.180, -0.44
        trainers(m, p, who, self.UP, self.KN)
        self.led, self.li = heels(m, p, who, v)
        self.seat = SEAT if v else MINE
        self.at = V3((self.seat.x, self.seat.y, self.seat.z - 0.640 * self.K + 0.006))
        self.comb = comb(m)
        self.n = n
        p.stand(self.at.x, self.at.y, 0.0, self.at.z, hands=(None, None))
        bpy.context.view_layer.update()
        self.H0 = p.h.head.matrix_world.copy()
        self._mane()
        self.hide()

    def b(self, x, y, z):
        """A place on her, in her own measure."""
        return np.stack(np.broadcast_arrays(self.at.x + self.K * np.asarray(x, float), self.at.y + self.K * np.asarray(y, float), self.at.z + self.K * np.asarray(z, float)), -1)

    def _mane(self):
        r = np.random.default_rng(5)
        h, n = self.p.h, self.n
        Hm = np.array(self.H0)
        kind = np.where(r.random(n) < 0.42, 0, np.where(r.random(n) < 0.55, 1, 2))   # back and into the rock; front, image left; front, image right
        s = np.where(kind == 1, -1, np.where(kind == 2, 1, r.choice((-1, 1), n)))
        a, th, e = r.uniform(-1, 1, n), r.random(n), r.normal(size=n)
        top = []
        for i in range(n):                                      # over the head: from the parting to behind the ear
            back = kind[i] == 0
            f = r.uniform(1.35, 2.75) if back else r.uniform(0.95, 1.95)             # where on the parting
            d0 = np.array((s[i] * 0.02, -C(f), S(f)))
            az = s[i] * (r.uniform(1.9, PI) if back else r.uniform(1.42, 1.95))
            d1 = np.array((S(az) * C(-0.42), -C(az) * C(-0.42), S(-0.42)))
            d0 /= np.linalg.norm(d0)
            om = math.acos(float(np.clip(d0 @ d1, -1, 1)))
            q = [h.on((d0 * S((1 - w) * om) + d1 * S(w * om)) / S(om), 0.004 + 0.012 * min(1, 2.2 * w + 0.15) * (0.35 + th[i])) for w in (0, 0.2, 0.42, 0.66, 0.88)]
            top.append(q)
        top = np.asarray(top)
        top = top @ Hm[:3, :3].T + Hm[:3, 3]
        self.nt = top.shape[1]
        b = self.b
        X, Y = self.at.x, self.at.y
        lift = 0.010 + 0.050 * th
        on = lambda x, y, k=1.0: np.stack([x, y, np.maximum(gz(x, y), 0.004) + lift * k], -1)    # noqa: E731
        # 0: down her back, off the block at the left, along its foot, into the crack
        fl = 1.0 if self.me else -1.0                           # hers goes off to the left, mine to the right
        CX = X + fl * (SEAT.x - CRACK.x)
        w0 = [b(0.17 * a, 0.115 + 0.05 * th, 1.235), b(-0.02 * fl + 0.19 * a, 0.185 + 0.05 * th, 1.06), b(0.05 * fl + 0.18 * a, 0.215 + 0.05 * th, 0.84),
              on(X + fl * 0.20 + 0.10 * a, Y + 0.17 + 0.07 * a), on(X + fl * 0.37 + 0.03 * a, Y + 0.10 + 0.13 * a, 1.3), np.stack([X + fl * (0.535 + 0.05 * th), Y + 0.02 + 0.15 * a, 0.36 + 0.02 * e], -1),
              on(X + fl * (0.62 + 0.04 * th), Y - 0.08 + 0.13 * a), on(X + fl * 0.80 + 0.02 * a, Y - 0.13 + 0.085 * a), np.stack([CX - fl * 0.06 + 0 * a, CRACK.y + 0.028 * a, CRACK.z + 0.012 + 0.030 * th], -1),
              np.stack([CX + fl * 0.13 + 0 * a, CRACK.y + 0.15 + 0.012 * a, CRACK.z - 0.02 + 0.01 * th], -1)]

        def front(sd, k, side):
            """Over a shoulder into the lap, over the knee, past the shoe, into the pool. side: how far to the side the lower part lies."""
            lap = sd * (0.125 + 0.060 * a)
            x1 = X + self.K * sd * (0.115 + 0.105 * a) + side
            y1 = Y + self.K * self.KN
            q = np.clip(side * sd * 3.0, 0, 1)
            return [b(sd * (0.118 + 0.040 * a), -0.030 - 0.05 * th, 1.262), b(sd * (0.120 + 0.055 * a), -0.160 - 0.035 * th, 1.10), b(sd * (0.126 + 0.060 * a), -0.185 - 0.05 * th, 0.92),
                    b(lap, -0.265 - 0.02 * th, 0.800 + 0.045 * th), b(sd * (0.120 + 0.075 * a) + side * 0.55, self.KN + 0.05, 0.778 + 0.035 * th),
                    np.stack([x1 - side * 0.25, y1 - 0.062 - 0.03 * th, 0 * a + self.at.z + self.K * 0.600], -1), np.stack([x1, y1 - 0.085 - 0.03 * th - 0.03 * q, 0 * a + self.at.z + self.K * 0.40 - 0.03 * q], -1),
                    np.stack([x1 + 0.03 * a, y1 - 0.150 - 0.05 * th, 0 * a + 0.225 + 0.03 * th - 0.05 * q], -1),
                    on(x1 + 0.05 * a, y1 - 0.300 - 0.05 * th, 1.2), on(x1 + sd * 0.05 + 0.09 * a, y1 - 0.48 - 0.08 * th, 0.7),
                    np.stack([x1 + sd * 0.08 + 0.15 * a, y1 - 0.78 - 0.25 * th, 0 * a + 0.004], -1), np.stack([x1 + sd * 0.16 + 0.24 * a, y1 - 1.05 - 0.55 * th, 0 * a + 0.003], -1)]
        k = 58
        self.k = k

        def lines(side):
            G = [w0, front(-1, 1, -side), front(1, 2, side)]
            out = np.zeros((n, k, 3))
            for g in range(3):
                i = kind == g
                out[i] = flow(np.concatenate([top[i], np.stack([q[i] for q in G[g]], 1)], 1), k, 2)
            return out
        L0, L1 = lines(0.0), lines(0.30)
        c = np.round(a * 6 + 0.3 * e) / 6                       # locks
        ph, u = 6.28 * (np.sin(c * 77.1 + kind) % 1), np.linspace(0, 1, k)
        wob = 0.007 * np.sin(17 * u[None] + ph[:, None]) * np.clip(u[None] * 4 - 0.6, 0, 1)
        for L in (L0, L1):
            L[..., 0] += wob + ((c - a) * 0.022)[:, None] * np.clip(u[None] * 3 - 0.5, 0, 1)
            L += r.normal(size=(n, 1, 3)) * 0.0028
        L1[..., 0] += 0.0
        self.L0, self.L1, self.kind = L0, L1, kind
        d = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(L0, axis=1), axis=2), 1)], 1)
        self.wh = 1 - sm((d - 0.20) / 0.22)                     # how far each point follows the head
        self.way = d
        self.rag = 0.75 + 0.25 * np.sin(ph * 3) * 0.6 + 0.25 * r.uniform(-1, 1, n)
        self.mane = Mane("me_mane" if self.me else "vera_mane", L0, np.interp(u, (0, 0.2, 1), (0.0007, 0.0011, 0.0013)), self.m["fu_hairm" if self.me else "fu_hair"], 4)

    def objs(self):
        return [*self.p.objs(), self.mane.o, *[o for o in fam(self.comb) if o.type == "MESH"]]

    def hide(self):
        self.p.hide()
        self.mane.o.hide_render = True
        self.comb.matrix_world = FAR
        for li in self.li:
            li.data.energy = 0.0

    def handat(self, k):
        """World place of the comb and the hand that holds it. k: 0 up at the collar bone, 1 down in the lap."""
        q = V3(self.b(-0.128 - 0.02 * k, -0.232 - 0.085 * k, 1.075 - 0.235 * k).tolist())
        M = tr(q) @ rot(0.10, 4, "Y") @ rot(-0.10 - 0.55 * k, 4, "X")
        F_, n_ = V3((0.62, -0.10, -0.42)).normalized(), V3((0.30, 0.86, -0.30)).normalized()
        return M, B.grip(q + V3((0, -0.012, 0.020)) - F_ * 0.080 - n_ * 0.026, F_, n_)

    def sit(self, t=0.0, k=0.0, aside=0.0, nod=0.10, head=0.0, tilt=0.0, face=None, left=None, right=None, held=None, blinkers=None, curl=None, lcurl=None, pull=None, grown=None):
        """k: the comb on its way down; left/right: other places for her hands (matrices); held: where the comb is instead (matrix or FAR)."""
        p = self.p
        M, Hd = self.handat(k)
        rest = B.grip(V3(self.b(0.170, -0.235, 0.840).tolist()), V3((-0.42, -0.72, -0.30)), V3((-0.10, 0.30, -0.95)))
        for h, q in zip(p.g.hands, ((0.62, 0.66, 0.70, 0.74), (0.34, 0.38, 0.42, 0.46))):
            h.set(q, 0.60 if h is p.g.hands[0] else 0.35)
        if curl:
            p.g.hands[0].set(*curl)
        if lcurl:
            p.g.hands[1].set(*lcurl)
        p.stand(self.at.x, self.at.y, 0.0, self.at.z, nod=nod, head=head, tilt=tilt, hands=(right or Hd, left or rest), hint=(0.75, 0.35, -0.55), face=face)
        self.comb.matrix_world = held if held is not None else M
        self.mane.o.hide_render = False
        bpy.context.view_layer.update()
        d = np.array(p.h.head.matrix_world @ self.H0.inverted())
        L = self.L0 + (self.L1 - self.L0) * float(sm(aside)) if aside > 0 else self.L0
        if aside > 0:
            L = L + np.array((0, -0.05, 0.10)) * (S(PI * float(sm(aside))) * (np.clip((np.linspace(0, 1, self.k) - 0.42) * 6, 0, 1) * np.clip((0.86 - np.linspace(0, 1, self.k)) * 6, 0, 1)))[None, :, None] * (self.kind > 0)[:, None, None]
        if pull is not None:
            L = pull(L.copy(), self)
        if np.abs(d - np.eye(4)).max() > 1e-4:
            L = L + (L @ d[:3, :3].T + d[:3, 3] - L) * self.wh[..., None]
        if grown is not None:
            L = cutoff(L, self.way, grown * self.rag)
        self.mane.put(L)
        self.eye = p.eye
        blink(self, blinkers)


def sneaker(m, s, par, name="fu_sn"):
    """A child's trainer from the nineties: thick white sole with a pink line, a round toe, a padded collar, laces, a pink flash on the side.
    Toe to -Y, sole on z = 0, the ankle over (0, 0.02)."""
    e = H.empty(name, par)

    def ring(y, w, z0, z1, k=1.0, sq=0.72, n=40):
        """One cross-section: flat below, round above."""
        out = []
        for i in range(n):
            a = 2 * PI * i / n
            c_, s_ = C(a), S(a)
            x = math.copysign(abs(c_) ** sq, c_) * w * k
            z = z0 + (z1 - z0) * (0.5 + 0.5 * math.copysign(abs(s_) ** (sq if s_ < 0 else 0.95), s_))
            out.append((x + s * 0.004 * S(PI * np.clip((0.06 - y) / 0.24, 0, 1)), y, z))
        return out
    Y = np.array((0.078, 0.074, 0.060, 0.030, -0.010, -0.055, -0.100, -0.135, -0.158, -0.170, -0.175))
    wd = np.array((0.012, 0.024, 0.034, 0.0375, 0.0375, 0.0400, 0.0430, 0.0400, 0.0310, 0.0180, 0.0060))
    y = np.interp(np.linspace(0, 1, 46), np.linspace(0, 1, len(Y)), Y)
    w = np.interp(np.linspace(0, 1, 46), np.linspace(0, 1, len(Y)), wd)
    for _ in range(3):
        w[1:-1] = (w[:-2] + 2 * w[1:-1] + w[2:]) / 4
    toe = lambda q: 0.010 * max(0.0, (-0.120 - q) / 0.055) ** 2    # noqa: E731
    heel = lambda q: 0.008 * sm((q + 0.02) / 0.08)    # noqa: E731
    D.loft(name + "_sole", [ring(a, b, toe(a), 0.026 + heel(a) + toe(a) * 0.8, 1.07, 0.55) for a, b in zip(y, w)], m["fu_shoe"], e)
    D.loft(name + "_line", [ring(a * 1.004, b, 0.0155 + toe(a), 0.0205 + heel(a) * 0.7 + toe(a), 1.085, 0.55) for a, b in zip(y, w)], m["fu_shoep"], e)
    top = lambda q: float(np.interp(q, (-0.175, -0.165, -0.140, -0.100, -0.060, -0.030, 0.0, 0.05, 0.078), (0.038, 0.050, 0.060, 0.066, 0.080, 0.096, 0.104, 0.104, 0.098)))    # noqa: E731
    D.loft(name + "_up", [ring(a, b, 0.018 + toe(a), top(a), 0.97, 0.86) for a, b in zip(y, w)], m["fu_shoe"], e)
    B.torus(name + "_col", 0.0310, 0.0085, 0.0, m["fu_shoep"], e, 1.18).matrix_local = tr((0, 0.026, 0.102)) @ rot(0.10, 4, "X")
    D.loft(name + "_ton", [[(x, -0.030 - 0.052 * u + 0.004 * S(PI * (x / 0.018 * 0.5 + 0.5)), 0.116 - 0.044 * u + 0.006 * C(x / 0.018 * 1.2)) for x in np.linspace(-0.018, 0.018, 9)] for u in np.linspace(0, 1, 10)], m["fu_shoep"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
    for j in range(4):                                          # laces
        u = j / 3
        yy, zz = -0.040 - 0.040 * u, 0.110 - 0.036 * u
        D.tube(name + "_lace", [V3((-0.021, yy + 0.002, zz - 0.006)), V3((-0.010, yy - 0.001, zz + 0.0035)), V3((0.010, yy - 0.001, zz + 0.0035)), V3((0.021, yy + 0.002, zz - 0.006))], 0.0024, m["sockw"], e)
    for q in (-1, 1):                                           # a bow, and the flash on both sides
        D.tube(name + "_lace", D.bez([V3((0, -0.040, 0.116)), V3((q * 0.012, -0.044, 0.128)), V3((q * 0.030, -0.046, 0.120)), V3((q * 0.024, -0.044, 0.108)), V3((0, -0.040, 0.115))], 16), 0.0020, m["sockw"], e)
        F_ = []
        for u in np.linspace(0, 1, 9):
            yy = -0.085 + 0.115 * u
            b_ = float(np.interp(-yy, -y, w)) * 0.97
            F_.append([(q * (b_ * math.sqrt(max(0.05, 1 - ((zz - 0.056) / 0.050) ** 2)) ** 0.8 + 0.0016) + s * 0.004 * S(PI * np.clip((0.06 - yy) / 0.24, 0, 1)), yy, zz) for zz in np.linspace(0.040 + 0.016 * u, 0.052 + 0.030 * u, 4)])
        D.loft(name + "_fl", F_, m["fu_shoep"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.002
    out = []
    for x, yy, r_, key in ((s * 0.0385, 0.022, 0.0, "fu_ledp"), (s * 0.0385, 0.044, 0.0, "fu_ledb"), (-s * 0.0370, 0.030, 0.0, "fu_ledp"), (0.0, 0.0800, PI / 2, "fu_ledb")):
        o = bx(name + "_led", (0, 0, 0), (0.0060, 0.0170, 0.0110), m[key], e, 0.0020)
        o.location, o.rotation_euler = (x, yy, 0.0185), (0, 0, r_)
        out.append(o)
    return e, out


def heels(m, p, name, lit=True):
    """Trainers for one of us, little windows in the heels, and the light they throw. Returns (windows, lamps)."""
    out = []
    for s, lg in zip((-1, 1), p.g.legs):
        for o in list(fam(lg)):
            if o.name.startswith("h_snk"):
                bpy.data.objects.remove(o)
        e, q = sneaker(m if lit else dict(m, fu_shoep=m["fu_jeand"], fu_ledp=m["fu_shoe"], fu_ledb=m["fu_shoe"]), s, lg, name + "_sn")
        e.matrix_local = tr((s * 0.084, 0.0, -0.70)) @ rot(s * 0.10, 4, "Z") @ Matrix.Scale(1.10, 4)
        out += q
    li = [BZ.lamp(f"{name}_li{k}", "POINT", c, 0.0, 0.03) for k, c in enumerate(((1.0, 0.10, 0.42), (0.10, 0.36, 1.0)))]
    return out, li


def blink(w, k):
    """k: (pink, blue) strengths 0..1, or None. Lamps sit just behind and above her heels."""
    m = w.m
    if getattr(w, "me", False):
        return
    a, b = k or (0.0, 0.0)
    m["fu_ledpk"].inputs["Emission Strength"].default_value, m["fu_ledbk"].inputs["Emission Strength"].default_value = 26.0 * a + 0.12, 30.0 * b + 0.12
    bpy.context.view_layer.update()
    c = [lg.matrix_world @ V3((s * 0.082, -0.02, -0.62)) for s, lg in zip((-1, 1), w.p.g.legs)]
    for li, q, e, d in zip(w.li, c, (a, b), (-1, 1)):
        li.location, li.data.energy = q + V3((d * 0.06, -0.16, 0.10)), 0.9 * e


def beat(t, t0=0.0):
    """The lights in the heels: pink, blue, pink, then a rest. Soft edges, no strobing."""
    u = (t - t0) % 1.5
    f = lambda c: float(sm(1 - abs(u - c) / 0.17))    # noqa: E731
    return min(1.0, f(0.18) + f(0.82)), f(0.50)


def put_attr(o, name, v):
    o.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, np.float32).ravel())


class Runner:
    """Vera, free: on her feet, her hair hacked off at the jaw. stand(...) as for any pupil."""

    def __init__(self, m, sat=None, n=3600):
        self.m = m
        p = self.p = SL.pupil(m, "ran", Vera.K, "fu_skin", "fu_hand", "fu_nail", "fu_hair", "girl", "fu_tee", "fu_jean", "fu_shoe", iris="fu_iris", short=True)
        trainers(m, p, "ran", None, None)
        self.led, self.li = heels(m, p, "ran")
        for o in list(p.objs()):                                # the meshes of the children have socks inside the old shoes: lift them clear of the new collar
            if o.name.startswith("ran_sock"):
                o.scale = (1.06, 1.06, 1.0)
        r = np.random.default_rng(8)
        h = p.h
        P = []
        lock = r.uniform(0, 1, 40)
        for i in range(n):
            s, q = (-1 if i % 2 else 1), int(r.integers(40))
            f = r.uniform(0.95, 2.80)
            d0 = np.array((s * 0.02, -C(f), S(f)))
            d0 /= np.linalg.norm(d0)
            az = s * float(np.interp(f, (0.95, 1.6, 2.8), (1.30, 1.75, 3.05)) + r.normal() * 0.05)
            d1 = np.array((S(az) * C(-0.42), -C(az) * C(-0.42), S(-0.42)))
            om = math.acos(float(np.clip(d0 @ d1, -1, 1)))
            lift = r.random()
            L = [h.on((d0 * S((1 - w) * om) + d1 * S(w * om)) / S(om), 0.005 + 0.015 * min(1, 2.2 * w + 0.15) * (0.4 + lift)) for w in (0, 0.2, 0.42, 0.66, 0.88)]
            e = np.array(L[-1])
            long = 0.030 + 0.085 * lock[q] + 0.018 * r.random()  # no two locks the same length
            out = np.array((S(az), -C(az), 0)) * (0.010 + 0.022 * lock[(q * 7) % 40])
            L += [e + out * 0.4 + (0, 0, -0.5 * long), e + out + (0.010 * r.normal(), 0.010 * r.normal(), -long)]
            P.append(L)
        X = flow(np.array(P), 26, 2)
        self.mane = Mane("ran_mane", X, np.interp(np.linspace(0, 1, 26), (0, 0.3, 1), (0.0007, 0.0012, 0.0009)), m["fu_hair"], 6)
        self.mane.o.parent = h.head
        self.hide()

    def objs(self):
        return [*self.p.objs(), self.mane.o]

    def hide(self):
        self.p.hide()
        self.mane.o.hide_render = True
        for li in self.li:
            li.data.energy = 0.0

    def stand(self, *a, blinkers=None, **kw):
        M = self.p.stand(*a, **kw)
        self.mane.o.hide_render = False
        bpy.context.view_layer.update()
        self.eye = self.p.eye
        blink(self, blinkers)
        return M


# ---------------------------------------------------------------- Mom
class MomHead(BK.HeadA):
    """The same chestnut hair, parted in the middle and tied at the neck; a few grey threads at the temples."""

    def _hair(self, r, m, grey):
        super()._hair(r, m, grey)
        for o in self.hair:
            for v in o.data.vertices:                           # what hung to the collar is gathered at the back
                z = v.co.z
                k = float(sm((-0.012 - z) / 0.085))
                if k > 0:
                    v.co.x *= 1 - 0.80 * k
                    v.co.y = v.co.y + (0.108 - v.co.y) * 0.92 * k
                    v.co.z = z + 0.030 * k
        n, u = 900, np.linspace(0, 1, 24)
        a, w = r.uniform(0, 2 * PI, n), np.sqrt(r.random(n))
        g = np.interp(u, (0, 0.05, 0.10, 0.4, 0.85, 1), (0.026, 0.017, 0.016, 0.026, 0.018, 0.004))
        c = np.stack([np.interp(u, (0, 0.5, 1), (0, 0.006, -0.004)), np.interp(u, (0, 0.10, 0.3, 0.6, 1), (0.112, 0.126, 0.138, 0.150, 0.156)), np.interp(u, (0, 0.1, 0.3, 0.6, 1), (-0.072, -0.084, -0.130, -0.215, -0.330))], 1)
        for _ in range(4):
            c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
        L = c[None] + np.stack([(w * np.cos(a))[:, None] * g, (w * np.sin(a))[:, None] * g * 0.8, 0 * a[:, None] * g], 2)
        self.tail = E.ribbons(self.name + "_tail", L, np.interp(u, (0, 1), (0.0019, 0.0012)), m, self.head)
        self.hair = [*self.hair, self.tail]


class Mama(VD.Mor):
    """My mother, Vera's little sister: forty-one, a rust coloured jumper."""

    def __init__(self, m):
        was, VD.HeadM = VD.HeadM, MomHead
        try:
            super().__init__(dict(m, boyskin=m["fu_skin"], nnail=m["fu_nail"], sweat=m["fu_wool"], jeans=m["fu_jeand"], hairm=m["fu_hair"], iris=m["fu_iris"], sock=m["fu_bark"], work=m["fu_bark"]), 1.0)
        finally:
            VD.HeadM = was
        g = self.g
        for o in fam(g.root):                                   # the shoulders slope
            if o.name.startswith("mom_sh"):
                for v in o.data.vertices:
                    s_ = 1 if v.co.x > 0 else -1
                    c_ = V3((s_ * 0.172, 0.004, g.zs - 0.050))
                    v.co = c_ + (v.co - c_) * 0.94 + V3((-s_ * 0.004, 0, -0.006))

    def pose(self, M, face=None, **kw):
        super().pose(M, face, **kw)
        self.h.root.matrix_world = self.g.T @ tr(self.at) @ Matrix.Diagonal((1.10, 1.03, 0.950, 1))
        bpy.context.view_layer.update()
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))


def jug(m, par=None):
    """A white enamel jug with a blue rim. The handle points to +X; origin under its foot."""
    e = H.empty("fu_jug", par)
    P = [(0.0001, 0.004), (0.060, 0.004), (0.066, 0.010), (0.082, 0.060), (0.084, 0.100), (0.070, 0.160), (0.056, 0.200), (0.055, 0.225), (0.064, 0.250), (0.061, 0.250), (0.052, 0.225), (0.053, 0.198), (0.066, 0.158), (0.079, 0.100), (0.077, 0.060), (0.060, 0.014), (0.0001, 0.012)]
    o = lathe("fu_jugb", MU.MI.round6(P, 3), m["fu_enam"], e, n=64, cap=False)
    for v in o.data.vertices:                                   # the lip
        if v.co.z > 0.222:
            k = sm((v.co.z - 0.222) / 0.028) * max(0.0, -v.co.x / 0.064) ** 6
            v.co.x -= 0.022 * float(k)
    B.torus("fu_jugr", 0.0625, 0.0032, 0.250, m["fu_rim"], e)
    D.tube("fu_jugh", D.bez([V3((0.056, 0, 0.222)), V3((0.100, 0, 0.226)), V3((0.128, 0, 0.180)), V3((0.120, 0, 0.115)), V3((0.080, 0, 0.082))], 24), 0.0068, m["fu_rim"], e)
    return e


# ---------------------------------------------------------------- the valley, from up here
def vz(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    n1 = V.nz(x.ravel(), y.ravel(), 0.020, 31.0).reshape(x.shape)
    n2 = V.nz(x.ravel(), y.ravel(), 0.0045, 32.0).reshape(x.shape)
    n3 = V.nz(x.ravel(), y.ravel(), 0.35, 33.0).reshape(x.shape)
    down = -0.20 * np.clip(y, -60, 30) - 0.34 * np.clip(y - 30, 0, 170) - 0.02 * np.clip(y - 200, 0, 300)
    k = np.clip(y / 90, 0, 1)
    up = 190 * sm((y - 620) / 620) * (0.62 + 0.75 * n2) + 120 * sm((np.abs(x) - 210 - 0.1 * y) / 420) * k
    return down + 3.2 * n1 * k + 0.05 * n3 * (1 - 0.7 * k) + up


def pathx(y):
    return 0.55 * np.sin(np.asarray(y, float) * 0.20) + 0.9 * np.sin(np.asarray(y, float) * 0.071 + 0.4) - 0.36


FIRES = ((-26, 238), (34, 262), (-74, 300), (8, 318), (78, 330), (-38, 372), (52, 402), (-112, 420), (-6, 446), (108, 470), (-66, 512), (30, 548), (138, 392))     # the first is ours


class Valley:
    """The path down, the valley, houses with a light on, the midsummer fires. set(on, t, cam, lit): lit = 13 strengths."""

    def __init__(self, m, rng):
        self.m = m
        r = self.root = H.empty("fu_valley")

        def f(u, v):
            y = -14 + 1500 * v ** 2.7
            x = (u - 0.5) * (26 + 1.25 * np.clip(y + 14, 0, 9999))
            return x, y, vz(x, y)
        g = V.grid("fu_hill", 330, 520, f, m["fu_grass"])
        g.parent = r
        co = np.empty(len(g.data.vertices) * 3)
        g.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        d = np.abs(co[:, 0] - pathx(co[:, 1]))
        put_attr(g, "pth", sm((0.62 + 0.12 * V.nz(co[:, 0], co[:, 1], 1.7, 3.0) - d) / 0.35) * (co[:, 1] < 75))
        z = lambda x, y: float(vz(np.array([float(x)]), np.array([float(y)]))[0])    # noqa: E731
        self.z = z
        tf = D.tuft(rng, m["fu_blade"], 15, 0.24, 0.45)
        sp = []
        while len(sp) < 3600:
            y = 26 * rng.random() ** 1.3 - 3
            x = float(pathx(y)) + rng.choice((-1, 1)) * (0.62 + 6.5 * rng.random() ** 1.6)
            sp.append((x, y, z(x, y) - 0.02, rng.uniform(0.4, 1.2), rng.uniform(0, 6.3)))
        W.scatter("fu_tufts", tf, sp).parent = r
        bu = [MA_bush(rng, m, n, q) for n, q in ((420, 0.75), (520, 1.0))]
        for i, me in enumerate(bu):
            sp = []
            while len(sp) < 330:
                y = 7 + 560 * rng.random() ** 1.7
                x = rng.uniform(-1, 1) * (14 + 0.62 * y)
                if abs(x - float(pathx(y))) < 2.4 + (3.0 if y < 25 else 0) or (abs(x) < 5 + 0.075 * y and y < 220):
                    continue
                s = rng.uniform(1.1, 2.0) if y < 60 else rng.uniform(2.6, 5.2)
                sp.append((x, y, z(x, y) + 0.45 * s, s, rng.uniform(0, 6.3)))
            W.scatter(f"fu_bush{i}", me, sp).parent = r
        it, wi, ro = [], [], []
        for i in range(46):                                     # the village and a few farms
            c = rng.choice(((-14, 285), (18, 300), (-52, 340), (60, 372), (-20, 420), (92, 440), (-92, 380)))
            x, y, a = c[0] + rng.gauss(0, 13), c[1] + rng.gauss(0, 12), rng.uniform(-0.5, 0.5)
            w, h = rng.uniform(5, 9), rng.uniform(3.4, 6.5)
            M = tr((x, y, z(x, y) + h / 2 - 0.5)) @ rot(a, 4, "Z")
            it.append((M, (w, 7.6, h)))
            ro.append((M, w * 0.56, 4.3, h / 2, w * 0.30))
            for k in range(rng.choice((0, 1, 1, 2))):
                wi.append((M @ tr((rng.uniform(-w * 0.35, w * 0.35), -4.05, rng.uniform(-h * 0.2, h * 0.3))), (0.95, 0.10, 1.15)))
        vs, fs = [], []
        for M, w, d_, h, k in ro:                               # gable roofs
            n = len(vs)
            vs += [tuple(M @ V3(q)) for q in ((-w, -d_, h), (w, -d_, h), (w, d_, h), (-w, d_, h), (0, -d_, h + k), (0, d_, h + k))]
            fs += [(n, n + 1, n + 4), (n + 2, n + 3, n + 5), (n + 1, n + 2, n + 5, n + 4), (n + 3, n, n + 4, n + 5)]
        E.solid("fu_roofs", vs, fs, m["fu_roof"], r, False)
        BZ.boxes("fu_houses", it, m["fu_house"], r), BZ.boxes("fu_windows", wi, m["fu_win"], r)
        self.all = [o for o in fam(r) if o.type == "MESH"]
        self.gl = [(HU.halo(f"fu_fa{k}", (1.0, 0.36, 0.08)), HU.halo(f"fu_fb{k}", (1.0, 0.74, 0.34))) for k in range(len(FIRES))]
        self.at = [V3((x, y, z(x, y) + 1.6)) for x, y in FIRES]
        self.set(False)

    def set(self, on=True, t=0.0, cam=(0, 0, 0), lit=None, big=1.0):
        show(self.all, on)
        for k, ((a, b), p) in enumerate(zip(self.gl, self.at)):
            e = (lit[k] if lit is not None else 1.0) if on else 0.0
            if e < 0.004:
                a((0, 0, -400), cam, 1, 0), b((0, 0, -400), cam, 1, 0)
                continue
            fl = 1 + 0.10 * S(7.3 * t + 2.1 * k) * S(3.1 * t + k) + 0.05 * S(11.7 * t + 5 * k)
            a(tuple(p + V3((0, 0, 2.0))), cam, 17.0 * big * (0.5 + 0.5 * e), 0.55 * e * fl)
            b(tuple(p + V3((0, 0, 0.7 * e))), cam, 3.6 * big * (0.6 + 0.4 * e), 1.6 * e * fl)


def MA_bush(rng, m, n, r):
    import machi as MA
    return MA.bush(rng, dict(m, leaf=m["fu_leaf"]), n, r)


# ---------------------------------------------------------------- the field with the fire
class Field:
    """Grass, the big fire at (0, 0), folding chairs round it, a table; hills. set(on, t, cam, k): k = how high the fire burns."""
    CH = [(2.55 * C(a), 2.55 * S(a), a) for a in (0.25, 0.85, 1.45, 2.05, 2.65, 3.30)]
    EMPTY = (1.02, -2.42)                                       # the one too many

    def __init__(self, m, rng, sc):
        self.m = m
        r = self.root = H.empty("fu_field")
        gz_ = lambda x, y: 0.030 * V.nz(np.ravel(x), np.ravel(y), 0.5, 41.0).reshape(np.shape(x)) + 0.9 * sm((np.hypot(x, y) - 9) / 40) * V.nz(np.ravel(x), np.ravel(y), 0.05, 42.0).reshape(np.shape(x))    # noqa: E731
        g = V.grid("fu_mead", 260, 260, lambda u, v: ((2 * u - 1) * np.abs(2 * u - 1) ** 0.9 * 60, (2 * v - 1) * np.abs(2 * v - 1) ** 0.9 * 60, gz_((2 * u - 1) * np.abs(2 * u - 1) ** 0.9 * 60, (2 * v - 1) * np.abs(2 * v - 1) ** 0.9 * 60)), m["fu_grass"])
        g.parent = r
        co = np.empty(len(g.data.vertices) * 3)
        g.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        put_attr(g, "pth", 0.8 * sm((1.45 + 0.25 * V.nz(co[:, 0], co[:, 1], 1.3, 5.0) - np.hypot(co[:, 0], co[:, 1])) / 0.5))
        self.z = z = lambda x, y: float(gz_(np.array([float(x)]), np.array([float(y)]))[0])
        tf = D.tuft(rng, m["fu_blade"], 14, 0.13, 0.45)
        sp = []
        while len(sp) < 5200:
            q, a = 1.35 + 9.5 * rng.random() ** 1.25, rng.uniform(0, 2 * PI)
            sp.append((q * C(a), q * S(a), z(q * C(a), q * S(a)) - 0.012, rng.uniform(0.35, 1.1), rng.uniform(0, 6.3)))
        W.scatter("fu_mtufts", tf, sp).parent = r
        # the wood: logs that lean together, and what has burnt already
        it = []
        for i in range(17):
            a, L = i * 2.399, rng.uniform(1.05, 1.45)
            foot, head = V3((0.50 * C(a), 0.50 * S(a), 0.02)), V3((0.07 * C(a + 0.5), 0.07 * S(a + 0.5), L * 0.86))
            d = (head - foot).normalized()
            o = lathe("fu_log", [(0.0001, 0), (0.050, 0.004), (0.054, 0.3 * L), (0.047, 0.7 * L), (0.042, L), (0.0001, L + 0.003)], m["fu_char" if i % 3 else "fu_bark"], r, n=14)
            o.matrix_world = tr(foot) @ d.to_track_quat("Z", "X").to_matrix().to_4x4() @ Matrix.Scale(rng.uniform(0.8, 1.25), 4)
        me = [D.rock_mesh(random.Random(60 + k), m["fu_rock"], 0.72) for k in range(3)]
        for i in range(15):
            a = 2 * PI * i / 15 + rng.uniform(-0.1, 0.1)
            D.put(me[i % 3], 0.98 * C(a), 0.98 * S(a), 0.05, rng.uniform(0.11, 0.17), rng.uniform(0, 6)).parent = r
        self.ch = []
        for i, (x, y, a) in enumerate([*self.CH, (*self.EMPTY, math.atan2(self.EMPTY[1], self.EMPTY[0]))]):
            e = ST.deckchair(m, r, (x, y, z(x, y) - 0.01), a - PI / 2, f"fu_chair{i % 4}" if i < 6 else "fu_chair2")
            self.ch.append(e)
        x, y = self.EMPTY                                       # her name, in thread, on the outside of the back
        a = math.atan2(y, x) - PI / 2
        Mc = tr((x, y, z(x, y) - 0.01)) @ rot(a, 4, "Z")
        d = V3((0, 0.20, 0.42)).normalized()                    # up along the cloth
        n_ = V3((0, 0.42, -0.20)).normalized()                  # away from whoever sits there
        o = K.text("fu_name", "VERA", 0.115, m["fu_thread"], (0, 0, 0), (0, 0, 0), None, 0.0012)
        X_ = d.cross(n_).normalized()
        o.matrix_world = Mc @ tr(V3((0, 0.262, 0.575)) + n_ * 0.0085) @ Matrix((X_, d, n_)).transposed().to_4x4()
        self.name = o
        n = 220
        for k, (R, h0, seed) in enumerate(((160, 16, 12), (250, 34, 16))):
            a = np.linspace(0, 2 * PI, n + 1)
            h = h0 * (0.55 + 0.8 * np.abs(V.nz(np.cos(a) * 3, np.sin(a) * 3, 1.0, seed)) + 0.22 * V.nz(np.cos(a) * 9, np.sin(a) * 9, 1.0, seed + 1))
            vs = [(R * C(q), R * S(q), zz) for q, hh in zip(a, h) for zz in (-6, float(hh))]
            E.solid("fu_hills", vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], m["fu_far"], r)
        self.all = [o for o in fam(r) if o.type == "MESH"] + [self.name]
        self.fire = BY.stovefire(m, sc)                         # sets up the colours
        import qilou as QL
        self.fl = QL.Fire(m, 26, sc, 11)
        self.sp = E.Specks("fu_sparks", 130, m["fu_ember"], 0.0062, 9)
        self.r = np.random.default_rng(5).random((130, 5))
        q = np.random.default_rng(6)
        self.fs = [(0.34 * w * C(a), 0.34 * w * S(a), 0.10 + 0.85 * u * (1 - 0.6 * w), 1.7 + 1.9 * (1 - w) * q.random() + 0.5 * q.random()) for a, w, u in zip(q.uniform(0, 2 * PI, 26), np.sqrt(q.random(26)), q.random(26))]
        self.li = [BZ.lamp(f"fu_fli{k}", "POINT", (1.0, 0.46, 0.14), 0.0, 0.42) for k in range(2)]
        self.set(False)

    def set(self, on=True, t=0.0, cam=(0, 0, 0), k=1.0):
        show(self.all, on)
        if not on or k <= 0:
            self.fire(None, t, cam)
            self.fl.set([], t, tuple(cam), 0.0, 0.0)
            self.sp.set(None)
            for li in self.li:
                li.data.energy = 0.0
            return
        self.fire(None, t, cam)
        self.fl.set([(x, y, z * (0.4 + 0.6 * k), s * k, 1.0) for x, y, z, s in self.fs], t, tuple(cam), 0.0, 0.10)
        a = self.r
        u = (a[:, 0] + t * (0.16 + 0.12 * a[:, 1])) % 1.0
        P = np.stack([0.30 * (a[:, 2] - 0.5) + (0.55 * np.sin(2.2 * u * 6 + 6 * a[:, 3]) + 0.5) * u * 0.6, 0.30 * (a[:, 4] - 0.5) + 0.35 * np.cos(1.7 * u * 6 + 9 * a[:, 1]) * u, 0.6 + 4.2 * u ** 0.85 * (0.5 + 0.5 * k)], -1)
        P[u > 0.45 + 0.5 * a[:, 3]] = (0, 0, -300)
        self.sp.set(P, 0.0)
        for j, li in enumerate(self.li):
            li.location = (0.10 * S(3.1 * t + j), 0.10 * S(2.3 * t + 2 * j), 0.75 + 0.55 * j)
            li.data.energy = k * (210.0 if j == 0 else 150.0) * (1 + 0.09 * S(5.3 * t + j) * S(2.9 * t) + 0.05 * S(9.7 * t + 2 * j))


def neighbours(m):
    """Two men from the valley, mostly seen against the fire."""
    m = dict(m, leather=m["fu_bark"], inkk=m["fu_char"], nnail=m["fu_nail"])
    a = GT.Man(m, "nba", 1.08, (0.480, 0.300, 0.215), "fu_coata", "fu_trou", "fu_hairm", "deacon", (((0.050, -0.055, -0.045), (0.005, -0.003, 0.0), 0.026),), 21)
    b = GT.Man(m, "nbb", 1.00, (0.500, 0.315, 0.225), "fu_coatb", "fu_trou", "fu_hair", "deacon", (((0.055, -0.045, -0.055), (-0.004, 0.0, 0.0), 0.026), ((0.0, -0.105, -0.020), (0, -0.004, 0.0), 0.020)), 27)
    return a, b


# ---------------------------------------------------------------- what lies on the red cloth; the pairs on our table
KIT = V3((1.10, 2.50, 0.0))


def shears(m, key="fu_gold", grip=None):
    q = RU.Shears(dict(m, steel=m[key]))
    if grip:
        for o in fam(q.root):
            if o.type != "EMPTY" and o.name.startswith(("u_shr", "u_shank")):
                o.data.materials.clear(), o.data.materials.append(m[grip])
    return q


class Kit:
    """A red cloth on the stone with a mirror and a pair of scissors, all gold. set(on, scissors: None = lying there, or a matrix)."""

    def __init__(self, m):
        x, y = KIT.x, KIT.y
        r = self.root = H.empty("fu_kit")

        def f(u, v):
            a, b = (u - 0.5) * 0.46, (v - 0.5) * 0.38
            X_, Y_ = x + a * C(0.3) - b * S(0.3), y + a * S(0.3) + b * C(0.3)
            w = 0.006 * V.nz(np.ravel(X_), np.ravel(Y_), 9.0, 51.0).reshape(np.shape(X_)) + 0.004 * V.nz(np.ravel(X_), np.ravel(Y_), 24.0, 52.0).reshape(np.shape(X_))
            return X_ + 0.012 * np.sin(18 * v) * (np.abs(u - 0.5) * 2) ** 6, Y_ + 0.010 * np.sin(22 * u) * (np.abs(v - 0.5) * 2) ** 6, self.top(X_, Y_) + np.abs(w)
        g = V.grid("fu_clothg", 70, 60, f, m["fu_cloth"])
        g.parent = r
        g.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        mi = self.mi = H.empty("fu_mirror", r)
        B.torus("fu_mir", 0.052, 0.0062, 0.0, m["fu_gold"], mi, 1.0)
        K.disc("fu_mig", 0.050, m["fu_glass"], mi, -0.001, 0.0012, 48)
        lathe("fu_mih", [(0.0001, 0.0), (0.0052, 0.002), (0.0048, 0.040), (0.0072, 0.070), (0.0085, 0.092), (0.0001, 0.100)], m["fu_gold"], mi, n=20).matrix_local = tr((0, -0.054, 0)) @ rot(PI / 2, 4, "X")
        mi.matrix_world = tr((x - 0.095, y + 0.030, self.at(x - 0.095, y + 0.03) + 0.018)) @ rot(0.55, 4, "Z") @ rot(0.05, 4, "X")
        self.sh = shears(m)
        self.lie = tr((x + 0.085, y - 0.005, self.at(x + 0.085, y) + 0.016)) @ rot(-0.35, 4, "Z") @ Matrix.Scale(1.25, 4)
        self.all = [o for o in fam(r) if o.type != "EMPTY"]
        self.set(False)

    def top(self, x, y):
        return gz(x, y) + 0.004

    def at(self, x, y):
        return g1(x, y) + 0.010

    def set(self, on=True, sh=None, open_=0.10):
        show(self.all, on)
        self.sh.set((sh if sh is not None else self.lie) if on or sh is not None else None, open_)


class Table:
    """Next year: a kitchen table from above, nine pairs of scissors in a row of three by three. set(on, last): last = matrix of the ninth."""

    def __init__(self, m):
        self.root = H.empty("fu_table")
        for i in range(6):
            bx("fu_plank", (-0.50 + 0.2 * i, 0.0, -0.02), (0.196, 1.24, 0.04), m["fu_wood"], self.root, 0.004)
        r = random.Random(11)
        self.p, self.q = [], []
        for i in range(9):
            q = shears(m, "fu_steel", f"fu_grip{(i * 3 + i // 3) % 4}")
            self.p.append(q)
            self.q.append((tr(((i % 3 - 1) * 0.165 + r.uniform(-0.012, 0.012), (1 - i // 3) * 0.268 + 0.02, 0.0062)) @ rot(r.uniform(-0.22, 0.22), 4, "Z") @ Matrix.Scale(1.35, 4), r.uniform(0.10, 0.34)))
        self.all = [o for o in fam(self.root) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True, last=None):
        show(self.all, on)
        for i, (p, (M, a)) in enumerate(zip(self.p, self.q)):
            p.set((last if i == 8 and last is not None else M) if on else None, a)


def myarm(m, name, s):
    """My own arm: eleven, a mustard T-shirt."""
    return MU.Arm(dict(m, mu_navy=m["fu_teem"], mu_navyr=m["fu_teem"], mu_mine=m["fu_hand"], mu_nail=m["fu_nail"]), name, s, "me")


class Loops:
    """Hair that has wound itself round my wrists. set([(matrix of the hand, how far 0..1)])."""

    def __init__(self, m, n=90, k=60):
        r = np.random.default_rng(77)
        self.z = r.uniform(-0.085, -0.025, (n, 1)) + np.linspace(-0.5, 0.5, k)[None] * r.uniform(-0.03, 0.03, (n, 1))
        self.a = r.uniform(0, 2 * PI, (n, 1)) + np.linspace(0, 1, k)[None] * 2 * PI * r.uniform(1.0, 1.7, (n, 1))
        self.r = 0.0235 + 0.0045 * r.random((n, 1))
        self.k, self.n = k, n
        self.q = [Mane(f"fu_loop{j}", self._p(Matrix.Identity(4), 1.0), 0.0010, m["fu_hair"], 80 + j) for j in range(2)]
        self.set()

    def _p(self, M, u):
        a = self.a
        P = np.stack([self.r * np.cos(a) * 1.06, self.r * np.sin(a) * 0.86, self.z], -1)
        g = np.clip(np.linspace(0, 1, self.k), 0, max(0.02, u))     # they come round
        i = np.clip((g * (self.k - 1)).astype(int), 0, self.k - 1)
        P = P[:, i]
        X_ = np.array(M)
        return P @ X_[:3, :3].T + X_[:3, 3]

    def set(self, L=()):
        for j, q in enumerate(self.q):
            on = j < len(L) and L[j][1] > 0.02
            q.o.hide_render = not on
            if on:
                q.put(self._p(*L[j]))


def standing(m, who):
    """who "ran": Vera with her hair hacked off; "me2": me."""
    if who == "ran":
        return Runner(m)
    p = SL.pupil(m, "mee", 0.84, "fu_skin", "fu_hand", "fu_nail", "fu_hairm", "boy", "fu_teem", "fu_jeand", "fu_shoe", iris="fu_iris", short=True)
    trainers(m, p, "mee", None, None)
    heels(m, p, "mee", False)
    for o in p.objs():
        if o.name.startswith("mee_sock"):
            o.scale = (1.06, 1.06, 1.0)
    return p


def runarms(M0, s, k):
    """Two fists that swing while somebody runs. M0: the body's own frame; s: -1..1."""
    out = []
    for sd in (-1, 1):
        q = s * sd
        w = V3((sd * 0.215, -0.06 - 0.17 * q, 1.02 + 0.06 * q))
        out.append(M0 @ B.grip(w, V3((-sd * 0.25, -0.80, 0.45 + 0.30 * q)), V3((-sd * 0.95, 0.05, -0.20))))
    return tuple(out)

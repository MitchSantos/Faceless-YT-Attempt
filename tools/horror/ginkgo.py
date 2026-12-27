"""EP99: a small Japanese town on a November night. An avenue of ginkgo trees along y, everything gold with leaves; at its end (y = 34) a round square with one tree that is older than the town.
Nobody who walks here is ever shown: there are prints (wet dark road where the leaves have been trodden away), shoes nobody is in, and leaves that lie on somebody. Metres, road z 0.
Violet belongs to the straps of the wooden shoes. Gold is leaves, blue is night."""
import math
import random
import types

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import bazyl as BA
import birch as BI
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import gott as GT
import gumnut as GN
import hag as H
import hunan as HU
import machi as MA
import marche as MC
import skogs as SK
import station as Q
import tangren as TG
import varde as VD
import village as V
import vitrine as VI
import wheat as W
import belfry as BF
import salar as SA

fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
tr, rot = Matrix.Translation, Matrix.Rotation
PI, S, C = math.pi, math.sin, math.cos
FAR = tr((0, 0, -300))
SQ, RS = V3((0, 34.0, 0)), 13.0                                 # the round square
RT, RUN = 2.45, 4.3                                             # the stone ring round the great tree; where one runs round it
TREES = [(s * 3.35, -44.0 + 7.0 * i + (3.2 if s > 0 else 0), s) for i in range(9) for s in (-1, 1)]
LAMPS = ((2.95, -37.5), (-2.95, -24.0), (2.95, -10.5), (-2.95, 3.0), (2.95, 16.0))
RING = [(9.6, 0.62), (9.6, 2.15), (9.6, 3.75), (9.6, 5.40)]     # the lamps of the square: radius, angle
HX = 300.0                                                      # where our hall stands
ZL = 0.030                                                      # how thick the leaves lie


# ---------------------------------------------------------------- materials
def fanmat(name, cols, glow=0.0, thin=0.38):
    """A ginkgo leaf: every leaf has its own gold, light comes through it."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    bs, out = nt.nodes["Principled BSDF"], nt.nodes["Material Output"]
    g, rp, tl, mx = N("NewGeometry"), N("ValToRGB"), N("BsdfTranslucent"), N("MixShader")
    e = rp.color_ramp.elements
    for i, c in enumerate(cols):
        q = e[i] if i < 2 else e.new(0.5)
        q.position = i / (len(cols) - 1)
        q.color = (*c, 1)
    oi, ad, fr = N("ObjectInfo"), N("Math"), N("Math")
    ad.operation, fr.operation = "ADD", "FRACT"
    L(g.outputs["Random Per Island"], ad.inputs[0]), L(oi.outputs["Random"], ad.inputs[1]), L(ad.outputs[0], fr.inputs[0]), L(fr.outputs[0], rp.inputs[0])
    L(rp.outputs[0], bs.inputs["Base Color"]), L(rp.outputs[0], tl.inputs[0])
    bs.inputs["Roughness"].default_value = 0.62
    bs.inputs["Specular IOR Level"].default_value = 0.25
    if glow:
        L(rp.outputs[0], bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value = glow
    mx.inputs[0].default_value = thin
    L(bs.outputs[0], mx.inputs[1]), L(tl.outputs[0], mx.inputs[2]), L(mx.outputs[0], out.inputs[0])
    return m


GOLD = ((0.780, 0.480, 0.028), (0.860, 0.600, 0.060), (0.640, 0.350, 0.022), (0.820, 0.540, 0.040), (0.480, 0.250, 0.020))


def mats():
    m = SK.mats() if hasattr(SK, "mats") else TG.mats()
    for k, v in TG.mats().items():
        m.setdefault(k, v)
    BI.mist((0.030, 0.046, 0.100))
    for k, v in MA.streetmats().items():
        m.setdefault("y_" + k, v)
    n, g = D.mat, Q.gloss
    m["gk_leaf"] = fanmat("gk_leaf", GOLD)
    m["gk_leafn"] = fanmat("gk_leafn", GOLD, 0.13)                # those that stick to somebody
    m["gk_crown"] = fanmat("gk_crown", GOLD, 0.0, 0.46)
    m["gk_ground"] = leafground("gk_ground")
    m["gk_print"] = g(n("gk_print", (0.034, 0.044, 0.072), 0.22, (0.050, 0.050, 0.060), 26, 0.30), 0.20, 0.6)
    p_ = m["gk_print"].node_tree.nodes["Principled BSDF"].inputs    # the wet road shows the sky
    p_["Emission Color"].default_value, p_["Emission Strength"].default_value = (0.05, 0.20, 0.78, 1), 0.20
    m["gk_bark"] = n("gk_bark", (0.155, 0.120, 0.090), 0.95, (0.085, 0.066, 0.052), 9, 0.8)
    m["gk_stone"] = n("gk_stone", (0.250, 0.250, 0.262), 0.92, (0.180, 0.182, 0.195), 5, 0.4)
    m["gk_iron"] = n("gk_iron", (0.040, 0.046, 0.056), 0.5, (0.028, 0.032, 0.040), 14, 0.15)
    m["gk_bulb"], q = V.emit("gk_bulb", (1.0, 0.68, 0.34), 9.0)
    m["_bulb"] = q.inputs["Emission Strength"]
    # what one wears
    m["gk_cream"], m["gk_creamd"] = n("gk_cream", (0.560, 0.500, 0.400), 0.95, (0.490, 0.435, 0.345), 210, 0.25), n("gk_creamd", (0.400, 0.345, 0.265), 0.95, (0.345, 0.295, 0.225), 210, 0.25)
    m["gk_teal"], m["gk_teald"] = n("gk_teal", (0.020, 0.190, 0.200), 0.95, (0.015, 0.150, 0.160), 190, 0.3), n("gk_teald", (0.012, 0.105, 0.115), 0.9, (0.010, 0.085, 0.093), 190, 0.3)
    m["gk_navy"] = n("gk_navy", (0.024, 0.034, 0.064), 0.95, (0.018, 0.026, 0.050), 230, 0.3)
    m["gk_lens"] = g(n("gk_lens", (0.020, 0.140, 0.170), 0.12), 0.08, 0.6)
    m["gk_rub"] = n("gk_rub", (0.016, 0.018, 0.022), 0.6)
    m["gk_sock"] = VD.stripes("gk_sock", ((0.560, 0.540, 0.500), (0.080, 0.190, 0.230)), 0.036, "Z", 0.3, 0.0)
    m["gk_sock2"] = n("gk_sock2", (0.460, 0.455, 0.450), 0.95, (0.400, 0.395, 0.390), 260, 0.3)
    m["gk_sock3"] = VD.stripes("gk_sock3", ((0.460, 0.110, 0.080), (0.520, 0.480, 0.420)), 0.030, "Z", 0.3, 0.0)
    m["gk_trou"], m["gk_tight"] = n("gk_trou", (0.105, 0.112, 0.125), 0.95, (0.080, 0.086, 0.096), 240, 0.3), n("gk_tight", (0.030, 0.026, 0.032), 0.85, (0.022, 0.019, 0.024), 300, 0.2)
    m["gk_coat"], m["gk_coat2"] = n("gk_coat", (0.150, 0.165, 0.190), 0.95, (0.120, 0.132, 0.152), 200, 0.3), n("gk_coat2", (0.250, 0.100, 0.075), 0.95, (0.200, 0.078, 0.058), 200, 0.3)
    m["gk_skin"], m["gk_nail"] = n("gk_skin", (0.560, 0.360, 0.235), 0.5, (0.460, 0.295, 0.190), 26, 0.06), n("gk_nail", (0.620, 0.420, 0.330), 0.35)
    m["ti_sk"], m["ti_hd"], m["ti_nl"] = m["gk_skin"], n("gk_hand", (0.545, 0.345, 0.230), 0.5, (0.480, 0.285, 0.185), 40, 0.08), m["gk_nail"]
    # shoes
    m["gk_wood"] = n("gk_wood", (0.400, 0.245, 0.115), 0.6, (0.300, 0.175, 0.078), 17, 0.25)
    m["gk_violet"] = n("gk_violet", (0.300, 0.045, 0.520), 0.7, (0.235, 0.032, 0.420), 160, 0.35)
    BI_ = [q for q in m["gk_violet"].node_tree.nodes if q.type == "BSDF_PRINCIPLED"][0]
    BI_.inputs["Emission Color"].default_value, BI_.inputs["Emission Strength"].default_value = (0.36, 0.05, 0.62, 1), 0.16
    for k, c, r_ in (("boot", (0.060, 0.240, 0.360), 0.22), ("snk", (0.560, 0.160, 0.110), 0.8), ("snkw", (0.600, 0.590, 0.560), 0.6), ("loaf", (0.075, 0.038, 0.022), 0.28), ("pump", (0.030, 0.180, 0.130), 0.24), ("slip", (0.420, 0.330, 0.300), 0.95),
                     ("fin", (0.040, 0.330, 0.340), 0.42), ("skate", (0.560, 0.540, 0.500), 0.4), ("wheel", (0.500, 0.130, 0.090), 0.35), ("sandal", (0.140, 0.085, 0.050), 0.7), ("sole", (0.040, 0.036, 0.034), 0.8), ("dark", (0.010, 0.009, 0.010), 0.9), ("lace", (0.620, 0.600, 0.560), 0.9)):
        m["gk_" + k] = n("gk_" + k, c, r_, tuple(0.82 * q for q in c), 18, 0.12)
        if r_ < 0.45:
            g(m["gk_" + k], r_, 0.5)
    m["ti_oat"] = m["gk_lace"]
    # the hall
    m["gk_tile"] = BZ.blocks("gk_tile", (0.150, 0.158, 0.170), (0.120, 0.127, 0.138), (0.050, 0.053, 0.060), 0.30, 0.30, 0.25, True, 0.008, 0.45)
    m["gk_hall"] = n("gk_hall", (0.430, 0.385, 0.300), 0.9, (0.385, 0.342, 0.265), 2.0, 0.08)
    m["gk_plank"] = n("gk_plank", (0.330, 0.190, 0.085), 0.45, (0.260, 0.145, 0.062), 3.0, 0.1)
    m["gk_frame"] = n("gk_frame", (0.120, 0.072, 0.040), 0.55, (0.090, 0.053, 0.029), 8, 0.2)
    m["gk_frost"], q = V.emit("gk_frost", (0.130, 0.200, 0.420), 0.42)
    m["_frost"] = q.inputs["Emission Strength"]
    return m


def leafground(name):
    """The leaves underneath: a mosaic of small gold pieces with dark gaps."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    bs = nt.nodes["Principled BSDF"]
    tc, vo, rp, v2, mr, mx, bp = N("TexCoord"), N("TexVoronoi"), N("ValToRGB"), N("TexVoronoi"), N("MapRange"), N("Mix"), N("Bump")
    vo.inputs["Scale"].default_value = v2.inputs["Scale"].default_value = 26.0
    v2.feature = "DISTANCE_TO_EDGE"
    L(tc.outputs["Object"], vo.inputs["Vector"]), L(tc.outputs["Object"], v2.inputs["Vector"])
    sp = N("SeparateColor")
    L(vo.outputs["Color"], sp.inputs[0]), L(sp.outputs[0], rp.inputs[0])
    e = rp.color_ramp.elements
    for i, c in enumerate(GOLD):
        q = e[i] if i < 2 else e.new(0.5)
        q.position, q.color = i / (len(GOLD) - 1), (*(0.42 * w for w in c), 1)
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.09
    L(v2.outputs["Distance"], mr.inputs["Value"])
    mx.data_type = "RGBA"
    ca, cb = [i for i in mx.inputs if i.type == "RGBA"]
    ca.default_value = (0.070, 0.036, 0.010, 1)
    L(mr.outputs[0], mx.inputs["Factor"]), L(rp.outputs[0], cb), L([o for o in mx.outputs if o.type == "RGBA"][0], bs.inputs["Base Color"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.6, 0.02
    L(sp.outputs[1], bp.inputs["Height"]), L(bp.outputs[0], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 0.75
    return m


# ---------------------------------------------------------------- leaves
def _fan():
    """One leaf, 1 wide, in the plane z ~ 0; the stem points to -y. Points, triangles."""
    a = np.linspace(math.radians(18), math.radians(162), 11)
    r = 0.52 * (1 + 0.10 * np.cos(3 * (a - PI / 2)) - 0.30 * np.exp(-((a - PI / 2) / 0.10) ** 2))
    P = [(0, -0.10, 0.02), (-0.018, -0.52, 0.0), (0.018, -0.52, 0.0)] + [(float(q * C(w)), float(q * S(w) - 0.02), float(0.10 * abs(C(w)) ** 2 + 0.035 * S(5 * w))) for q, w in zip(r, a)]
    F = [(0, 1, 2)] + [(0, 3 + i, 4 + i) for i in range(10)]
    return np.array(P), np.array(F)


FAN_P, FAN_F = _fan()


class Fans:
    """n leaves in one mesh. set(P, N, turn, size=None): where, which way up, how turned. None hides all of them; a leaf at z < -100 is away."""

    def __init__(self, name, n, m, size=(0.060, 0.086), seed=1):
        g = np.random.default_rng(seed)
        self.n, self.s, k = n, g.uniform(*size, n), len(FAN_P)
        self.o = E.solid(name, np.zeros((n * k, 3)) - 400, (FAN_F[None] + k * np.arange(n)[:, None, None]).reshape(-1, 3).tolist(), m, None, False)
        self.on = None
        self.set()

    def set(self, P=None, N=None, turn=None, size=None):
        on = P is not None and len(P) > 0
        if on != self.on:
            self.o.hide_render = self.o.hide_viewport = not on
            self.on = on
        if not on:
            return
        P = np.asarray(P, float)
        k = len(P)
        Z = np.asarray(N, float)
        Z = Z / np.maximum(1e-9, np.linalg.norm(Z, axis=1))[:, None]
        X0 = np.cross(np.where(np.abs(Z[:, 1:2]) < 0.9, np.array([[0, 1.0, 0]]), np.array([[1.0, 0, 0]])), Z)
        X0 /= np.linalg.norm(X0, axis=1)[:, None]
        Y0 = np.cross(Z, X0)
        c, s = np.cos(turn)[:, None], np.sin(turn)[:, None]
        X, Y = X0 * c + Y0 * s, Y0 * c - X0 * s
        r = (self.s[:k] if size is None else np.asarray(size, float))[:, None, None]
        W_ = np.full((self.n, len(FAN_P), 3), -400.0)
        W_[:k] = P[:, None] + r * (FAN_P[None, :, 0:1] * X[:, None] + FAN_P[None, :, 1:2] * Y[:, None] + FAN_P[None, :, 2:3] * Z[:, None])
        self.o.data.vertices.foreach_set("co", W_.astype(np.float32).ravel()), self.o.data.update()


def _heap(name, n, w, m, seed, up=(0.004, ZL), lean=0.30, size=(0.060, 0.086)):
    """A piece of carpet: n leaves on w x w metres, one mesh."""
    g = np.random.default_rng(seed)
    P = np.stack([g.uniform(-w / 2, w / 2, n), g.uniform(-w / 2, w / 2, n), g.uniform(*up, n)], 1)
    N_ = np.stack([g.normal(0, lean, n), g.normal(0, lean, n), np.ones(n)], 1)
    f = Fans(name, n, m, size, seed)
    f.set(P, N_, g.uniform(0, 2 * PI, n))
    me = f.o.data
    me.use_fake_user = True
    bpy.data.objects.remove(f.o)
    return me


def _tuft(name, n, r, m, seed, size=(0.075, 0.105)):
    """A handful of leaves on a twig."""
    g = np.random.default_rng(seed)
    d = g.normal(size=(n, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    P = d * (r * g.uniform(0.25, 1.0, n) ** 0.6)[:, None] * np.array((1, 1, 0.72))
    f = Fans(name, n, m, size, seed)
    f.set(P, d * 0.7 + g.normal(size=(n, 3)) * 0.6 + np.array((0, 0, 0.4)), g.uniform(0, 2 * PI, n))
    me = f.o.data
    me.use_fake_user = True
    bpy.data.objects.remove(f.o)
    return me


def flutter(P0, U, t, h, seed=3, fall=0.75, floor=ZL):
    """Leaves thrown up from P0 along U (metres sideways) as high as h, t seconds ago; then they rock down. -> P, N, turn. t may be an array."""
    n = len(P0)
    g = np.random.default_rng(seed)
    a, b, w, v = g.uniform(0, 2 * PI, n), g.uniform(0, 2 * PI, n), g.uniform(3.0, 5.2, n), g.uniform(0.75, 1.25, n)
    t = np.broadcast_to(np.asarray(t, float), (n,))
    T0 = 0.16 + 0.30 * np.sqrt(np.maximum(0.0, h))
    q = np.clip(t / T0, 0, 1)
    up = h * (1 - (1 - q) ** 2)
    dn = np.maximum(0.0, t - T0)
    drop = fall * v * (dn - 0.18 * (1 - np.exp(-dn / 0.18)))
    z = np.maximum(P0[:, 2] + up - drop, floor)
    air = np.clip((z - floor) / 0.10, 0, 1)
    out = 1 - np.exp(-2.4 * t)
    tl = np.where(z > floor, t, T0 + (P0[:, 2] + h - floor) / (fall * v) + 0.18)     # it stops rocking when it lies
    sw = 0.10 * np.sin(w * tl + a) * np.clip(tl / 0.5, 0, 1) * np.clip(h / 0.25, 0, 1)
    P = np.stack([P0[:, 0] + U[:, 0] * out + sw * np.cos(b), P0[:, 1] + U[:, 1] * out + sw * np.sin(b), z], 1)
    N_ = np.stack([air * 0.9 * np.sin(w * tl + a) + 0.12 * np.cos(a), air * 0.9 * np.cos(1.3 * w * tl + b) + 0.12 * np.sin(b), 0.35 + 0.65 * (1 - air) + 0.4 * np.cos(w * tl) * air], 1)
    return P, N_, a + 2.6 * np.sin(b) * np.minimum(tl, 2.2)


class Kicks:
    """What flies up under every step. set([(place, seconds since, strength 0..1.5, number)...])."""

    def __init__(self, m, steps=26, per=40):
        self.k, self.per = steps, per
        self.f = Fans("gk_kick", steps * per, m["gk_leaf"], (0.058, 0.084), 5)
        self.o = self.f.o

    def set(self, L=()):
        P_, N_, A_ = [], [], []
        for p, dt, s, i in list(L)[-self.k:]:
            if dt < 0 or dt > 5.5:
                continue
            g = np.random.default_rng(1000 + int(i))
            a, r = g.uniform(0, 2 * PI, self.per), g.uniform(0.02, 0.16, self.per)
            P0 = np.stack([p[0] + r * np.cos(a), p[1] + r * np.sin(a), np.full(self.per, p[2] + ZL)], 1)
            u = g.uniform(0.10, 0.42, self.per) * s
            P, N, T = flutter(P0, np.stack([u * np.cos(a), u * np.sin(a)], 1), dt, g.uniform(0.02, 0.62, self.per) ** 1.4 * s, 2000 + int(i), 0.70, p[2] + ZL)
            P_.append(P), N_.append(N), A_.append(T)
        if P_:
            self.f.set(np.concatenate(P_), np.concatenate(N_), np.concatenate(A_))
        else:
            self.f.set()


class Rain:
    """Leaves coming down from the trees round a place. set(middle, t, how many 0..1, box)."""

    def __init__(self, m, n=900, seed=8):
        g = np.random.default_rng(seed)
        self.n, self.b, self.w, self.v = n, g.random((n, 3)), g.uniform(0, 2 * PI, (n, 3)), g.uniform(0.42, 0.78, n)
        self.f = Fans("gk_rain", n, m["gk_leaf"], (0.060, 0.088), seed)
        self.o = self.f.o

    def set(self, c=None, t=0.0, k=1.0, box=(7.0, 12.0, 6.0), keep=None):
        """keep: a function P -> bool, False where no leaf may be (in front of the lens)."""
        if c is None or k <= 0:
            self.f.set()
            return
        L, i = np.array(box), int(self.n * min(1.0, k))
        P = self.b[:i] * L + np.array((0, 0, -1.0)) * (self.v[:i] * t)[:, None]
        lo = np.array((c[0], c[1], 0.0)) - np.array((L[0] / 2, L[1] / 2, 0))
        P[:, :2] = (P[:, :2] - lo[:2]) % L[:2] + lo[:2]
        P[:, 2] = P[:, 2] % L[2] + 0.04
        a, b, w = self.w[:i].T
        q = 2.0 + 1.6 * self.b[:i, 0]
        P[:, 0] += 0.22 * np.sin(q * t + a)
        P[:, 1] += 0.18 * np.cos(q * t + b)
        N_ = np.stack([0.9 * np.sin(q * t + a), 0.9 * np.cos(1.2 * q * t + b), 0.4 + 0.3 * np.cos(q * t)], 1)
        if keep is not None:
            P[~keep(P)] = (0, 0, -400)
        self.f.set(P, N_, w + 1.2 * np.sin(q * t * 0.7 + b))


# ---------------------------------------------------------------- prints
def _oval(cx, cy, a, b, n=18, sq=0.8, taper=0.0):
    return [(cx + a * (1 + taper * S(q)) * math.copysign(abs(C(q)) ** sq, C(q)), cy + b * math.copysign(abs(S(q)) ** sq, S(q))) for q in np.linspace(0, 2 * PI, n, endpoint=False)]


SOLES = dict(                                                   # toe toward +y; a left shoe is mirrored
    clog=[_oval(0, 0.058, 0.060, 0.021, 14, 0.4), _oval(0, -0.062, 0.060, 0.021, 14, 0.4)],
    tabi=[_oval(0.012, 0.010, 0.036, 0.062, 18, 0.9, 0.15), _oval(-0.030, 0.062, 0.013, 0.024, 12, 1.0)],
    snk=[_oval(0.0, 0.045, 0.043, 0.082, 20, 0.85, 0.12), _oval(-0.002, -0.078, 0.034, 0.042, 16, 0.85)],
    boot=[_oval(0.0, 0.060, 0.058, 0.110, 20, 0.75, 0.10), _oval(0.0, -0.110, 0.048, 0.048, 16, 0.6)],
    loaf=[_oval(0.0, 0.070, 0.052, 0.110, 20, 0.95, 0.02), _oval(0.0, -0.105, 0.040, 0.042, 16, 0.6)],
    pump=[_oval(0.0, 0.050, 0.044, 0.078, 18, 1.0, -0.25), _oval(0.0, -0.092, 0.013, 0.013, 10, 0.7)],
    slip=[_oval(0.0, 0.0, 0.052, 0.135, 22, 0.80, 0.08)],
    fin=[[(-0.050, -0.110), (0.050, -0.110), (0.058, 0.060), (0.118, 0.330), (0.070, 0.350), (0.040, 0.325), (0.0, 0.350), (-0.040, 0.325), (-0.070, 0.350), (-0.118, 0.330), (-0.058, 0.060)]],
    skate=[_oval(s * 0.032, y, 0.015, 0.026, 10, 0.6) for y in (-0.080, 0.080) for s in (-1, 1)],
    sandal=[_oval(0.0, 0.055, 0.052, 0.090, 20, 0.80, 0.10), _oval(0.0, -0.085, 0.042, 0.055, 16, 0.70)],
)
KINDS = ("boot", "slip", "fin", "loaf", "skate", "snk", "pump", "sandal")          # what it wears, from the front to the back


class Marks:
    """Prints: the road where the leaves are gone, and a rim of leaves standing up round it. set([(kind, matrix with the toe toward +y, size)...])."""

    def __init__(self, m, n=130):
        self.n, self.o, self.d = n, [], {}
        g = np.random.default_rng(4)
        for k, L in SOLES.items():
            V_, F_ = [], []
            for p in L:
                b = len(V_)
                V_ += [(x, y, 0.0) for x, y in p]
                F_.append(tuple(range(b, b + len(p))))
            v = np.array(V_)
            F = [tuple(i + j * len(v) for i in f) for j in range(n) for f in F_]
            o = E.solid("gk_pr_" + k, np.zeros((n * len(v), 3)) - 400, F, m["gk_print"], None, False)
            # the rim: leaves pushed out and up
            w, h = np.abs(v[:, 0]).max(), (v[:, 1].min(), v[:, 1].max())
            q = 11
            a = np.linspace(0, 2 * PI, q, endpoint=False) + g.uniform(-0.2, 0.2, q)
            c = np.stack([(w + 0.022) * np.cos(a), (h[0] + h[1]) / 2 + ((h[1] - h[0]) / 2 + 0.024) * np.sin(a), np.full(q, 0.010)], 1)
            nn = np.stack([-0.75 * np.cos(a), -0.75 * np.sin(a), np.full(q, 0.62)], 1) + g.normal(0, 0.22, (q, 3))
            f = Fans("gk_tmp", q, m["gk_leaf"], (0.044, 0.062), 7)
            f.set(c, nn, g.uniform(0, 2 * PI, q))
            r = np.empty(len(f.o.data.vertices) * 3, np.float32)
            f.o.data.vertices.foreach_get("co", r)
            r = r.reshape(-1, 3)
            bpy.data.objects.remove(f.o)
            fr = (FAN_F[None] + len(FAN_P) * np.arange(q)[:, None, None]).reshape(-1, 3)
            e = E.solid("gk_ri_" + k, np.zeros((n * len(r), 3)) - 400, (fr[None] + len(r) * np.arange(n)[:, None, None]).reshape(-1, 3).tolist(), m["gk_leaf"], None, False)
            self.d[k] = (o, v, e, r)
            self.o += [o, e]
        self.was = {}
        self.set()

    def set(self, L=()):
        by = {k: [] for k in SOLES}
        for k, M, s in L:
            by[k].append((M, s))
        for k, (o, v, e, r) in self.d.items():
            it = by[k][-self.n:]
            on = bool(it)
            if self.was.get(k) != on:
                o.hide_render = o.hide_viewport = e.hide_render = e.hide_viewport = not on
                self.was[k] = on
            if not on:
                continue
            for ob, p, dz in ((o, v, ZL + 0.026), (e, r, ZL + 0.022)):
                W_ = np.full((self.n, len(p), 3), -400.0)
                for i, (M, s) in enumerate(it):
                    q = np.array(M)
                    W_[i] = (p * s) @ q[:3, :3].T + q[:3, 3] + np.array((0, 0, dz + 0.0004 * (i % 7)))
                ob.data.vertices.foreach_set("co", W_.astype(np.float32).ravel()), ob.data.update()


def mark(kind, x, y, a, side=1, size=1.0, z=0.0):
    """A print at x, y pointing along (sin a, cos a); side -1 is a left foot."""
    return kind, tr((x, y, z)) @ rot(-a, 4, "Z") @ Matrix.Diagonal((side, 1, 1, 1)), size


def line(P, n=600):
    """A smooth way through points: (s, x, y, heading) as arrays."""
    Q_ = np.array([tuple(q)[:3] for q in SA.catmull([V3((p[0], p[1], 0)) for p in P], n)])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q_[:, :2], axis=0), axis=1))])
    d = np.gradient(Q_[:, :2], axis=0)
    return s, Q_[:, 0], Q_[:, 1], np.unwrap(np.arctan2(d[:, 0], d[:, 1]))


def on_line(c, s):
    return tuple(float(np.interp(s, c[0], c[i])) for i in (1, 2, 3))


def two_feet(c, s, stride, kinds, wide=0.075, size=1.0, first=0.0, start=0):
    """Prints of somebody with two feet who has come s metres along c. -> [(print, metres, number)]"""
    out = []
    for i in range(int(max(0, s - first) / stride) + 1 if s >= first else 0):
        q = first + stride * i
        x, y, a = on_line(c, q)
        k = -1 if i % 2 else 1
        out.append((mark(kinds[i % len(kinds)], x + k * wide * C(a), y - k * wide * S(a), a, k, size), q, start + i))
    return out


GAP = 0.40                                                      # from one row of its feet to the next
LONG = GAP * len(KINDS)                                         # how long it is


def many_feet(c, s, wide=0.30, size=1.15, first=0.0, start=0):
    """The other one: a row of prints on the left, a row on the right, every one from somebody else's shoe."""
    out = []
    for i in range(int(max(0, s - first) / (GAP / 2)) + 1 if s >= first else 0):
        q = first + GAP / 2 * i
        x, y, a = on_line(c, q)
        k = -1 if i % 2 else 1
        out.append((mark(KINDS[(i * 3 + (i // 8)) % len(KINDS)], x + k * wide * C(a), y - k * wide * S(a), a + k * 0.10, k, size), q, start + i))
    return out


# ---------------------------------------------------------------- shoes
def _last(rows, m, par, name, n=30, sq=0.62, cap=True):
    """A shoe body from the heel to the toe: rows (y, half width, z low, z high)."""
    R = []
    for y, w, a, b in rows:
        R.append([(w * math.copysign(abs(C(q)) ** sq, C(q)), y, (a + b) / 2 + (b - a) / 2 * math.copysign(abs(S(q)) ** sq, S(q))) for q in np.linspace(0, 2 * PI, n, endpoint=False)])
    return D.loft(name, R, m, par, cap=cap, closed=True)


def _tube(name, rows, m, par, n=30, cap=False):
    """A shaft: rows (z, rx, ry, y offset)."""
    return D.loft(name, [[(a * C(q), y + b * S(q), z) for q in np.linspace(0, 2 * PI, n, endpoint=False)] for z, a, b, y in rows], m, par, cap=cap, closed=True)


def shoe(m, kind, name=None):
    """A single shoe: toe toward -y, the ankle over the origin, on the ground z 0. An empty with everything under it."""
    nm = name or "gk_sh_" + kind
    r = H.empty(nm)
    dark = m["gk_dark"]

    def low(body, sole, k=1.0, h=1.0, point=0.0, open_=True, th=0.022):
        _last([(0.080 * k, 0.018, 0.012, 0.050 * h + 0.02), (0.074 * k, 0.034, th * 0.6, 0.078 * h), (0.040 * k, 0.040, th * 0.6, 0.086 * h), (0.0, 0.041, th * 0.6, 0.084 * h), (-0.050 * k, 0.044, th * 0.6, 0.076 * h), (-0.105 * k, 0.049 - 0.006 * point, th * 0.6, 0.058 * h),
               (-0.150 * k, 0.044 - 0.016 * point, th * 0.6, 0.046 * h), (-0.180 * k, 0.026 - 0.012 * point, th * 0.6, 0.036 * h), (-0.190 * k, 0.008, th * 0.8, 0.026 * h)], body, r, nm + "_b")
        _last([(0.085 * k, 0.020, 0.0, th), (0.078 * k, 0.037, 0.0, th), (0.0, 0.043, 0.0, th), (-0.100 * k, 0.052 - 0.006 * point, 0.0, th), (-0.155 * k, 0.047 - 0.016 * point, 0.0, th), (-0.186 * k, 0.029 - 0.012 * point, 0.0, th), (-0.197 * k, 0.008, 0.0, th)], sole, r, nm + "_s", 26, 0.5)
        if open_:
            _tube(nm + "_o", [(0.066 * h, 0.030, 0.050, 0.022 * k), (0.092 * h, 0.034, 0.055, 0.022 * k), (0.098 * h, 0.031, 0.051, 0.022 * k), (0.090 * h, 0.028, 0.047, 0.022 * k)], body, r)
            lathe(nm + "_i", [(0.0001, 0.0), (0.030, 0.0)], dark, r, (0, 0, 0), 26, False).matrix_local = tr((0, 0.022 * k, 0.0905 * h)) @ Matrix.Diagonal((0.98, 1.60, 1, 1))
    if kind == "clog":
        P = _oval(0, 0, 0.054, 0.124, 40, 0.42)
        D.loft(nm + "_b", [[(x * u, y * u - 0.040, z) for x, y in P] for z, u in ((0.048, 0.97), (0.051, 1.0), (0.065, 1.0), (0.068, 0.97))], m["gk_wood"], r, cap=True, closed=True)
        for y in (0.022, -0.098):
            bx(nm + "_t", (0, y, 0.0245), (0.104, 0.024, 0.049), m["gk_wood"], r, 0.004)
        for s in (-1, 1):
            D.tube(nm + "_h", D.bez([V3((0, -0.116, 0.066)), V3((s * 0.006, -0.112, 0.100)), V3((s * 0.040, -0.060, 0.106)), V3((s * 0.047, 0.012, 0.064))], 18), 0.0088, m["gk_violet"], r)
        D.tube(nm + "_h", [V3((0, -0.116, 0.060)), V3((0, -0.114, 0.082)), V3((0, -0.108, 0.098))], 0.0070, m["gk_violet"], r)
    elif kind == "boot":
        low(m["gk_boot"], m["gk_sole"], 1.10, 1.15, open_=False)
        _tube(nm + "_u", [(0.050, 0.040, 0.062, 0.018), (0.095, 0.046, 0.060, 0.022), (0.150, 0.050, 0.058, 0.026), (0.225, 0.056, 0.062, 0.026), (0.290, 0.060, 0.066, 0.026), (0.296, 0.061, 0.067, 0.026), (0.296, 0.056, 0.062, 0.026), (0.200, 0.050, 0.056, 0.026)], m["gk_boot"], r)
        _tube(nm + "_r", [(0.276, 0.0600, 0.0660, 0.026), (0.278, 0.0635, 0.0695, 0.026), (0.296, 0.0635, 0.0695, 0.026), (0.298, 0.0600, 0.0660, 0.026)], m["gk_snkw"], r)
        lathe(nm + "_i", [(0.0001, 0.0), (0.050, 0.0)], dark, r, (0, 0.026, 0.215), 26, False)
    elif kind == "snk":
        low(m["gk_snk"], m["gk_snkw"], 1.0, 1.02, th=0.028)
        _last([(-0.150, 0.047, 0.014, 0.036), (-0.182, 0.029, 0.014, 0.038), (-0.194, 0.010, 0.016, 0.030)], m["gk_snkw"], r, nm + "_c")
        for i in range(4):
            y, z = -0.042 - 0.022 * i, 0.0845 - 0.0062 * i
            D.tube(nm + "_l", [V3((-0.021, y, z - 0.002)), V3((0, y - 0.003, z + 0.0045)), V3((0.021, y, z - 0.002))], 0.0030, m["gk_lace"], r)
    elif kind == "loaf":
        low(m["gk_loaf"], m["gk_sole"], 1.14, 0.92, 0.3)
        D.tube(nm + "_l", [V3((-0.046, -0.080, 0.050)), V3((-0.020, -0.086, 0.074)), V3((0.020, -0.086, 0.074)), V3((0.046, -0.080, 0.050))], 0.0055, m["gk_loaf"], r)
    elif kind == "pump":
        q = H.empty(nm + "_q", r)
        _last([(0.070, 0.024, 0.060, 0.112), (0.060, 0.032, 0.056, 0.118), (0.010, 0.032, 0.050, 0.092), (-0.050, 0.035, 0.028, 0.062), (-0.105, 0.043, 0.004, 0.050), (-0.150, 0.034, 0.003, 0.040), (-0.182, 0.014, 0.004, 0.024), (-0.190, 0.004, 0.006, 0.016)], m["gk_pump"], q, nm + "_b")
        lathe(nm + "_e", [(0.0001, 0.0), (0.011, 0.0), (0.011, 0.012), (0.014, 0.045), (0.024, 0.068), (0.0001, 0.070)], m["gk_pump"], q, (0, 0.050, 0.0), 20)
        lathe(nm + "_i", [(0.0001, 0.0), (0.028, 0.0)], dark, q, (0, 0, 0), 26, False).matrix_local = tr((0, 0.012, 0.106)) @ rot(0.28, 4, "X") @ Matrix.Diagonal((0.95, 2.05, 1, 1))
    elif kind == "slip":
        _last([(0.095, 0.020, 0.0, 0.018), (0.085, 0.042, 0.0, 0.020), (0.0, 0.046, 0.0, 0.020), (-0.100, 0.053, 0.0, 0.020), (-0.160, 0.045, 0.0, 0.020), (-0.188, 0.020, 0.0, 0.018)], m["gk_sole"], r, nm + "_s", 26, 0.5)
        _last([(0.080, 0.036, 0.018, 0.026), (0.0, 0.040, 0.018, 0.026), (-0.060, 0.044, 0.018, 0.026)], m["gk_slip"], r, nm + "_f", 26, 0.5)
        _last([(-0.020, 0.050, 0.014, 0.088), (-0.028, 0.053, 0.012, 0.090), (-0.080, 0.056, 0.012, 0.080), (-0.130, 0.053, 0.012, 0.062), (-0.168, 0.038, 0.012, 0.044), (-0.186, 0.014, 0.014, 0.030)], m["gk_slip"], r, nm + "_b")
        lathe(nm + "_i", [(0.0001, 0.0), (0.036, 0.0)], dark, r, (0, 0, 0), 26, False).matrix_local = tr((0, -0.0185, 0.054)) @ rot(PI / 2, 4, "X") @ Matrix.Diagonal((1.20, 0.72, 1, 1))
        lathe(nm + "_p", [(0.0001, 0.016), (0.010, 0.013), (0.016, 0.0), (0.010, -0.012), (0.0001, -0.014)], m["gk_lace"], r, (0, -0.070, 0.090), 18)
    elif kind == "fin":
        low(m["gk_fin"], m["gk_fin"], 0.92, 0.86, th=0.018)
        P = np.array(SOLES["fin"][0]) * np.array((1.05, -1.0))
        D.loft(nm + "_w", [[(x, y, 0.010 + 0.05 * max(0, -y - 0.10) + z) for x, y in P] for z in (0.0, 0.009)], m["gk_fin"], r, cap=True, closed=True)
        for x0, x1 in ((-0.052, -0.106), (0.052, 0.106), (0.0, 0.0)):
            D.tube(nm + "_k", [V3((x0, -0.070, 0.024)), V3(((x0 + x1) / 2, -0.200, 0.026)), V3((x1, -0.330, 0.031))], 0.0060, m["gk_rub"], r)
    elif kind == "skate":
        e = H.empty(nm + "_q", r, (0, 0, 0.066))
        r, keep = e, r
        low(m["gk_skate"], m["gk_sole"], 1.0, 1.10, open_=False)
        _tube(nm + "_u", [(0.050, 0.037, 0.058, 0.016), (0.095, 0.042, 0.054, 0.020), (0.145, 0.043, 0.050, 0.024), (0.188, 0.046, 0.052, 0.026), (0.194, 0.044, 0.050, 0.026), (0.150, 0.040, 0.046, 0.026)], m["gk_skate"], e)
        lathe(nm + "_i", [(0.0001, 0.0), (0.042, 0.0)], dark, e, (0, 0.026, 0.160), 26, False)
        for i in range(5):
            y, z = -0.040 + 0.012 * (4 - i) - 0.012 * i, 0.190 - 0.026 * i
            D.tube(nm + "_l", [V3((-0.022, y + 0.008, z - 0.004)), V3((0, y - 0.006, z - 0.002)), V3((0.022, y + 0.008, z - 0.004))], 0.0032, m["gk_snk"], e)
        bx(nm + "_a", (0, -0.045, -0.012), (0.030, 0.200, 0.016), m["gk_iron"], e, 0.003)
        for y in (0.045, -0.125):
            for s in (-1, 1):
                lathe(nm + "_w", [(0.0001, -0.013), (0.022, -0.013), (0.027, -0.007), (0.027, 0.007), (0.022, 0.013), (0.0001, 0.013)], m["gk_wheel"], e, (0, 0, 0), 24).matrix_local = tr((s * 0.036, y, -0.039)) @ rot(PI / 2, 4, "Y")
        lathe(nm + "_n", [(0.0001, -0.010), (0.016, -0.010), (0.018, 0.012), (0.0001, 0.014)], m["gk_wheel"], e, (0, -0.178, -0.014), 18)
        r = keep
    elif kind == "sandal":
        _last([(0.095, 0.020, 0.0, 0.030), (0.085, 0.040, 0.0, 0.032), (0.0, 0.042, 0.0, 0.030), (-0.100, 0.051, 0.0, 0.028), (-0.160, 0.044, 0.0, 0.026), (-0.186, 0.018, 0.0, 0.024)], m["gk_sandal"], r, nm + "_s", 26, 0.5)
        for y0, z in ((-0.115, 0.066), (-0.055, 0.080)):
            P = [V3((-0.050, y0, 0.022)), V3((-0.036, y0 - 0.004, z)), V3((0.036, y0 - 0.004, z)), V3((0.050, y0, 0.022))]
            q = D.bez(P, 16)
            D.loft(nm + "_b", [[(p.x * u, p.y + dy, p.z * u) for p in q] for u, dy in ((1.0, -0.017), (1.04, 0.0), (1.0, 0.017))], m["gk_loaf"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
    return r


class Shoes:
    """One of every kind (and more if asked). put(kind, matrix or None); a shoe can be seen only while nobody is in it."""

    def __init__(self, m, kinds=("clog",) + KINDS):
        self.e = {k: shoe(m, k) for k in kinds}
        self.all = {k: [o for o in fam(v) if o.type != "EMPTY"] for k, v in self.e.items()}
        self.on = {k: True for k in self.e}
        for k in self.e:
            self.put(k)

    def put(self, k, M=None):
        if (M is not None) != self.on[k]:
            show(self.all[k], M is not None)
            self.on[k] = M is not None
        self.e[k].matrix_world = M if M is not None else FAR

    def away(self):
        for k in self.e:
            self.put(k)


# ---------------------------------------------------------------- somebody the leaves lie on
class Nobody:
    """Somebody who cannot be seen, by the leaves that stick to them. kind 'small': a metre high, a round head and narrow shoulders; 'tall': very long, it bends down, and its arms hang to the ground.
    set(M, fill 0..1, off, shake): fill: how many have landed, the top ones first; off: they are all falling to the ground."""

    def __init__(self, m, kind):
        g = np.random.default_rng(12 if kind == "small" else 31)
        if kind == "small":                                     # (a, b, radius at a, radius at b) or (middle, radii)
            B_ = [((0, 0, 0.875), (0.125, 0.130, 0.135)), ((-0.115, 0, 0.665), (0.115, 0, 0.665), 0.072, 0.072), ((0, 0, 0.64), (0, 0, 0.36), 0.125, 0.150)] + [((q * 0.175, 0, 0.655), (q * 0.215, -0.03, 0.40), 0.050, 0.040) for q in (-1, 1)]
            gap, low = 0.036, -0.75
        else:                                                   # it looks along -y; the head hangs forward, the back is long
            B_ = [((0, -0.74, 2.08), (0.215, 0.27, 0.25)), ((0, -0.62, 2.12), (0, 0.02, 2.14), 0.125, 0.20), ((0, 0.12, 2.06), (0.60, 0.42, 0.33)), ((0, 0.70, 1.90), (0.45, 0.95, 0.33)), ((0, 2.00, 1.60), (0.38, 1.05, 0.29)), ((0, 3.15, 1.24), (0.27, 0.85, 0.22))]
            for q in (-1, 1):
                B_ += [((q * 0.58, 0.02, 2.02), (q * 0.80, -0.20, 1.18), 0.150, 0.100), ((q * 0.80, -0.20, 1.18), (q * 0.62, -0.62, 0.42), 0.098, 0.066), ((q * 0.60, -0.70, 0.30), (0.095, 0.125, 0.120))]
            gap, low = 0.060, -0.55

        def inside(p, b, k=0.97):
            if len(b) == 2:
                return (((p - np.array(b[0])) / np.array(b[1])) ** 2).sum(1) < k * k
            a_, d_ = np.array(b[0], float), np.array(b[1], float) - np.array(b[0], float)
            u = np.clip((p - a_) @ d_ / (d_ @ d_), 0, 1)
            return np.linalg.norm(p - a_ - u[:, None] * d_, axis=1) < k * (b[2] + (b[3] - b[2]) * u)
        P, N_ = [], []
        for i, b in enumerate(B_):
            if len(b) == 2:
                c, r = np.array(b[0], float), np.array(b[1], float)
                n = int(9 * 4 * PI * np.mean([(r[0] * r[1]) ** 1.6, (r[0] * r[2]) ** 1.6, (r[1] * r[2]) ** 1.6]) ** (1 / 1.6) / gap ** 2)
                d = g.normal(size=(n, 3))
                d /= np.linalg.norm(d, axis=1)[:, None]
                q, nn = c + d * r, d / r
            else:
                a_, e_ = np.array(b[0], float), np.array(b[1], float)
                ln = np.linalg.norm(e_ - a_)
                x = (e_ - a_) / ln
                v = np.cross(x, (0.3, 1.0, 0.1))
                v /= np.linalg.norm(v)
                w = np.cross(x, v)
                n = int(9 * 2 * PI * (b[2] + b[3]) / 2 * ln / gap ** 2)
                u, h = g.random(n), g.uniform(0, 2 * PI, n)
                nn = np.cos(h)[:, None] * v + np.sin(h)[:, None] * w
                q = a_ + u[:, None] * (e_ - a_) + nn * (b[2] + (b[3] - b[2]) * u)[:, None]
            nn = nn / np.linalg.norm(nn, axis=1)[:, None]
            ok = nn[:, 2] > low
            for k, b2 in enumerate(B_):                         # not inside the next part
                if k != i:
                    ok &= ~inside(q, b2)
            P.append(q[ok]), N_.append(nn[ok])
        P, N_ = np.concatenate(P), np.concatenate(N_)
        o = g.permutation(len(P))
        P, N_ = P[o], N_[o]
        keep = np.empty((0, 3))                                 # like tiles: never two in one place
        ix = []
        for i, q in enumerate(P):
            if not len(ix) or ((keep - q) ** 2).sum(1).min() > gap * gap:
                keep = np.vstack([keep, q])
                ix.append(i)
        self.P, self.N = P[ix], N_[ix]
        n = self.n = len(self.P)
        z = self.P[:, 2]
        self.a, self.w = g.uniform(0, 2 * PI, n), 0.45 * g.random(n) + 0.55 * (z.max() - z) / (z.max() - z.min())
        self.dip = g.normal(0, 0.22, (n, 3))
        self.f = Fans("gk_nob_" + kind, n, m["gk_leafn"], (0.080, 0.118) if kind == "tall" else (0.050, 0.070), 41)
        self.o, self.t = self.f.o, None

    def set(self, M=None, fill=1.0, off=None, shake=0.0, t=0.0, bend=None, still=False):
        """off: seconds since they let go (None: they lie still). bend: a function (P, N) -> (P, N) in its own frame. still: fill stays as it is, none is on its way down."""
        if M is None or fill <= 0:
            self.f.set()
            return
        P, N_ = (self.P, self.N) if bend is None else bend(self.P.copy(), self.N.copy())
        P = P + shake * np.stack([np.sin(41 * t + self.a), np.cos(37 * t + self.a), np.sin(29 * t + 2 * self.a)], 1) * 0.012
        q = np.array(M)
        W_, NW = P @ q[:3, :3].T + q[:3, 3], (N_ + self.dip) @ q[:3, :3].T
        # still on the way down: each one stops where it touches somebody
        k = np.clip((fill * 1.25 - self.w) / 0.25, 0, 1) if not still else (self.w < fill) * 1.0
        late = k < 1
        W_[late, 2] += (1 - k[late]) * 1.7
        W_[late, 0] += 0.16 * np.sin(5 * (1 - k[late]) * 2 + self.a[late])
        NW[late] += np.stack([np.sin(9 * k[late] + self.a[late]), np.cos(8 * k[late]), 0 * k[late]], 1) * 0.8
        W_[k <= 0] = (0, 0, -400)
        T_ = self.a.copy()
        if off is not None and off > 0:
            U = np.stack([0.25 * np.cos(self.a), 0.25 * np.sin(self.a)], 1)
            P2, N2, T2 = flutter(W_, U, np.maximum(0, off - 0.25 * self.w), np.full(self.n, 0.02), 77, 0.95)
            W_, NW, T_ = P2, NW * np.clip(1 - 3 * off, 0, 1) + N2 * np.clip(3 * off, 0, 1), T2
            W_[k <= 0] = (0, 0, -400)
        self.f.set(W_, NW, T_)


# ---------------------------------------------------------------- the trees
def _trunk(name, m, h, r0, seed, lean=0.0):
    g = random.Random(seed)
    v, f, n = [], [], 18
    rows = 26
    for i in range(rows):
        u = i / (rows - 1)
        r = r0 * (1 - 0.86 * u) * (1 + 0.55 * math.exp(-u * 22))
        cx, cy = 0.10 * r0 * S(5 * u + seed) + lean * u * h, 0.10 * r0 * C(4 * u + 2 * seed)
        for j in range(n):
            a = 2 * PI * j / n
            k = 1 + 0.13 * S(5 * a + 3 * u + seed) + 0.07 * S(9 * a - 4 * u)
            v.append((cx + r * k * C(a), cy + r * k * S(a), h * u))
        if i:
            b = (i - 1) * n
            f += [(b + j, b + (j + 1) % n, b + n + (j + 1) % n, b + n + j) for j in range(n)]
    for q in range(26):                                          # boughs that all want to go up
        u = 0.20 + 0.70 * q / 25
        a, L, r = g.uniform(0, 2 * PI), h * (0.34 - 0.24 * u) * g.uniform(0.8, 1.15), r0 * (0.36 - 0.26 * u)
        p, d = V3((lean * u * h, 0, h * u)), V3((C(a), S(a), 0.42 + 0.3 * u)).normalized()
        b = len(v)
        for i in range(6):
            e = d.orthogonal().normalized()
            w = d.cross(e)
            v += [tuple(p + (e * C(2 * PI * j / 7) + w * S(2 * PI * j / 7)) * r * (1 - 0.15 * i)) for j in range(7)]
            if i:
                k = b + 7 * (i - 1)
                f += [(k + j, k + (j + 1) % 7, k + 7 + (j + 1) % 7, k + 7 + j) for j in range(7)]
            p, d = p + d * L / 5, (d + V3((0, 0, 0.16))).normalized()
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    return me


def _crown(h, lo, r, n, seed, s=(0.8, 1.25)):
    """Where the twigs of a crown sit: a flame, full at the bottom."""
    g = np.random.default_rng(seed)
    u = g.random(n) ** 0.80
    a = g.uniform(0, 2 * PI, n)
    prof = np.interp(u, (0, 0.10, 0.34, 0.65, 0.88, 1.0), (0.62, 0.95, 1.0, 0.72, 0.36, 0.06))
    q = r * prof * (0.86 + 0.18 * np.sin(3 * a + 9 * u + seed)) * g.uniform(0.40, 1.0, n) ** 0.42
    return [(float(q[i] * C(a[i])), float(q[i] * S(a[i])), float(lo + (h * 1.07 - lo) * u[i] + g.normal(0, 0.12)), float(g.uniform(*s)), float(g.uniform(0, 6.3))) for i in range(n)]


class Town:
    """The avenue, the square, the houses. set(on, lamps, day)."""

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("gk_town")
        q = random.Random(5)
        # the carpet
        X, Y = np.meshgrid(np.linspace(-16, 16, 90), np.linspace(-60, 54, 240))
        o = E.solid("gk_floor", np.stack([X, Y, 0.010 * np.sin(1.3 * X + 0.7 * Y) * 0], -1).reshape(-1, 3), [(i * 90 + j, i * 90 + j + 1, i * 90 + 91 + j, i * 90 + 90 + j) for i in range(239) for j in range(89)], m["gk_ground"], r, True)
        me = [_heap(f"gk_heap{i}", 640, 1.28, m["gk_leaf"], 20 + i, (0.004, ZL), 0.26, (0.066, 0.098)) for i in range(4)]
        sp = [[] for _ in me]
        y = -52.0
        while y < 21.5:
            for x in np.arange(-5.0, 5.01, 1.02):
                sp[q.randrange(4)].append((x + q.uniform(-0.2, 0.2), y + q.uniform(-0.2, 0.2), q.uniform(0, 0.006), q.uniform(0.95, 1.08), q.uniform(0, 6.3)))
            y += 1.02
        for x in np.arange(-RS, RS + 0.1, 1.02):
            for y in np.arange(-RS, RS + 0.1, 1.02):
                if math.hypot(x, y) < RS and y + SQ.y >= 21.4:
                    sp[q.randrange(4)].append((x + q.uniform(-0.2, 0.2), SQ.y + y + q.uniform(-0.2, 0.2), q.uniform(0, 0.006), q.uniform(0.95, 1.08), q.uniform(0, 6.3)))
        for i, a in enumerate(me):
            W.scatter(f"gk_carpet{i}", a, sp[i]).parent = r
        # the trees
        tf = [_tuft(f"gk_tuft{i}", 46, 0.34, m["gk_crown"], 50 + i) for i in range(2)]
        tk = [_trunk(f"gk_trunk{i}", m["gk_bark"], 7.6, 0.185, 3 + i) for i in range(3)]
        cr = [[W.scatter(f"gk_crown{i}{j}", tf[j], _crown(7.6, 2.75, 1.95, 620, 70 + 3 * i + j)) for j in range(2)] for i in range(3)]
        for i, (x, y, s) in enumerate(TREES):
            k = 0.90 + 0.22 * q.random()
            M_ = tr((x, y, 0)) @ rot(q.uniform(0, 6.3), 4, "Z") @ Matrix.Diagonal((k, k, k * (0.95 + 0.15 * q.random()), 1))
            t = bpy.data.objects.new("gk_tr", tk[i % 3])
            bpy.context.scene.collection.objects.link(t)
            t.parent, t.matrix_local = r, M_
            for j in range(2):
                a = cr[i % 3][j]
                p = bpy.data.objects.new("gk_cr", a.data)
                p.instance_type, p.use_instance_faces_scale, p.instance_faces_scale, p.show_instancer_for_render = "FACES", True, 1.0, False
                c = bpy.data.objects.new("gk_cr_one", tf[j])
                for e in (p, c):
                    bpy.context.scene.collection.objects.link(e)
                c.parent = p
                p.parent, p.matrix_local = r, M_
            lathe("gk_grate", [(0.24, 0.032), (0.62, 0.032), (0.63, 0.020), (0.63, -0.02)], m["gk_iron"], r, (x, y, 0), 40, False)
        for i in range(3):
            for a in cr[i]:
                for e in list(a.children) + [a]:
                    bpy.data.objects.remove(e)
        # the old one
        t = bpy.data.objects.new("gk_old", _trunk("gk_oldt", m["gk_bark"], 17.0, 1.25, 9))
        bpy.context.scene.collection.objects.link(t)
        t.parent, t.location = r, SQ
        big = [_tuft(f"gk_tuftb{i}", 70, 0.62, m["gk_crown"], 60 + i, (0.090, 0.130)) for i in range(2)]
        for j in range(2):
            p = W.scatter(f"gk_oldc{j}", big[j], _crown(17.0, 4.6, 6.6, 2300, 90 + j, (0.85, 1.4)))
            p.parent, p.location = r, SQ
        lathe("gk_ring", [(RT - 0.34, 0.0), (RT - 0.34, 0.36), (RT - 0.30, 0.40), (RT - 0.04, 0.40), (RT, 0.36), (RT, -0.02)], m["gk_stone"], r, tuple(SQ), 72, False)
        lathe("gk_bed", [(0.001, 0.33), (RT - 0.33, 0.30)], m["gk_ground"], r, tuple(SQ), 48, False)
        W.scatter("gk_bedl", me[0], [(SQ.x + x, SQ.y + y, 0.30, 1.0, q.uniform(0, 6)) for x in np.arange(-1.6, 1.7, 0.95) for y in np.arange(-1.6, 1.7, 0.95) if math.hypot(x, y) < 1.75]).parent = r
        # walls and houses (the houses are the ones of EP27's lane)
        y_ = {k[2:]: v for k, v in m.items() if k.startswith("y_")}
        for s in (-1, 1):
            y, i = -58.0, 0
            while y < 20.0:
                L = (4.6, 3.4, 5.2)[i % 3]
                h = (1.46, 1.62, 1.36)[(i + (s > 0)) % 3]
                if i % 4 != 2:
                    bx("gk_wall", (s * 5.25, y + L / 2, h / 2 - 0.05), (0.14, L, h + 0.1), y_["block"], r, 0.004), bx("gk_wcap", (s * 5.25, y + L / 2, h + 0.025), (0.21, L + 0.02, 0.06), y_["lid"], r, 0.012)
                else:
                    for e in (y + 0.16, y + L - 0.16):
                        bx("gk_post", (s * 5.25, e, 0.95), (0.30, 0.30, 1.9), y_["mortar"], r, 0.012), bx("gk_postc", (s * 5.25, e, 1.93), (0.38, 0.38, 0.07), y_["lid"], r, 0.012)
                y, i = y + L, i + 1
        up, MA.up = MA.up, (lambda y: 0.0)
        kinds = (("plaster", "tileb", ("winw", None, None, "winy")), ("mortar", "tiler", (None, "winy", "winw", None)), ("tin", "tileb", (None, "winy", None, "winw")), ("plaster", "tiler", ("winy", None, None, None)))
        self.houses = []
        try:
            j = 0
            for s in (-1, 1):
                for i in range(10):
                    wl, rf, li = kinds[(i + (s > 0) * 2) % 4]
                    h = MA.House(y_, s, -52.0 + 7.4 * i + (3.0 if s > 0 else 0), 6.3, 31 + j, 6.9 + 0.5 * (i % 2), wall=wl, roof=rf, lit=li)
                    self.houses.append(h)
                    j += 1
            for i in range(9):                                   # round the square; the avenue comes in at -y
                a = -PI / 2 + 0.62 + (2 * PI - 1.24) * i / 8
                wl, rf, li = kinds[i % 4]
                h = MA.House(y_, 1, 0, 6.6, 60 + i, wall=wl, roof=rf, lit=li)
                R_ = RS + 2.0
                h.root.location, h.root.rotation_euler = (SQ.x + R_ * C(a), SQ.y + R_ * S(a), 0), (0, 0, a + PI)
                self.houses.append(h)
            for i in range(3):
                wl, rf, li = kinds[i]
                h = MA.House(y_, 1, 0, 6.6, 80 + i, wall=wl, roof=rf, lit=li)
                h.root.location, h.root.rotation_euler = (-7.4 + 7.4 * i, -61.0, 0), (0, 0, PI / 2)
                self.houses.append(h)
        finally:
            MA.up = up
        for h in self.houses:
            h.root.parent = r
        # a machine that sells drinks, the only cold light
        ns = types.SimpleNamespace(_p=lambda o: o)
        e = H.empty("gk_vend", r, (-4.72, -17.3, 0))
        e.rotation_euler.z = -PI / 2
        z = H.empty("gk_vend0", e, (-0.52, -(MA.ENDY + 0.42), 0))
        MA.Street._vending(ns, bpy.context.scene, y_, z)
        self.vl = ns.vl
        # lamps: an iron pole, a bent arm, an enamel shade
        self.l, self.at, self.halo = [], [], []
        for i, (x, y, dx, dy) in enumerate([(x, y, -x / abs(x), 0.0) for x, y in LAMPS] + [(SQ.x + R_ * C(a), SQ.y + R_ * S(a), -C(a), -S(a)) for R_, a in RING]):
            lathe("gk_pole", [(0.001, 4.75), (0.040, 4.74), (0.050, 2.6), (0.062, 0.9), (0.085, 0.84), (0.090, 0.0)], m["gk_iron"], r, (x, y, 0), 24, False)
            d = V3((dx, dy, 0))
            o_ = V3((x, y, 0))
            D.tube("gk_arm", [o_ + V3((0, 0, 4.52)), o_ + d * 0.30 + V3((0, 0, 4.86)), o_ + d * 0.72 + V3((0, 0, 4.92)), o_ + d * 0.98 + V3((0, 0, 4.74))], 0.022, m["gk_iron"], r)
            c = o_ + d * 1.0 + V3((0, 0, 4.52))
            lathe("gk_shade", [(0.255, -0.005), (0.262, 0.0), (0.215, 0.070), (0.110, 0.130), (0.045, 0.210), (0.001, 0.212)], y_["tin"], r, tuple(c), 40, False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
            b = SA.BY_ball("gk_bulb", 0.075, m["gk_bulb"], r, 24, 16)
            b.location = c + V3((0, 0, 0.015))
            b.visible_shadow = False
            q_ = BZ.lamp("gk_lam", "POINT", (1.0, 0.70, 0.36), 0.0, 0.10)   # it also shines into the trees beside it
            q_.parent, q_.location = r, c + V3((0, 0, -0.03))
            h_ = HU.halo(f"gk_ha{i}", (1.0, 0.62, 0.28))
            self.l.append(q_), self.at.append(c), self.halo.append(h_)
        self.objs = [o for o in fam(r) if o.type not in ("EMPTY", "LIGHT")]
        for h_ in self.halo:
            h_((0, 0, -300), V3((0, 0, 0)), 0.1, 0.0)
        self.on = None
        self.set()

    def set(self, on=True, lamps=1.0, cam=None, only=None, e=420.0, glow=0.55, dim=None):
        """only: which lamps really shine; dim: {number: 0..1}."""
        if on != self.on:
            show(self.objs, on)
            self.on = on
        self.m["_bulb"].default_value = 9.0 * lamps + 0.05
        self.vl.energy = 16 * (1 if on else 0) * min(1.0, lamps)
        for i, (q, c, h) in enumerate(zip(self.l, self.at, self.halo)):
            k = lamps * (dim or {}).get(i, 1.0) * (1.0 if on else 0.0)
            q.data.energy = e * k if only is None or i in only else 0.0
            if cam is not None and k > 0:
                h(c, cam, 0.70, glow * k)
            else:
                h((0, 0, -300), V3((0, 0, 0)), 0.1, 0.0)


# ---------------------------------------------------------------- our hall
class Hall:
    """The entrance at home: stone tiles by the sliding door (y = 0, the street is at -y), then a step up to the wooden floor (y > 1.45)."""

    def __init__(self, m):
        r = self.root = H.empty("gk_hallr", None, (HX, 0, 0))
        w, d, h = 1.35, 4.2, 2.45
        bx("gk_ht", (0, 0.72, -0.05), (2 * w, 1.52, 0.10), m["gk_tile"], r, 0.0)
        for i in range(10):
            bx("gk_hp", (0, 1.60 + 0.27 * i, 0.155), (2 * w, 0.262, 0.05), m["gk_plank"], r, 0.004)
        bx("gk_hs", (0, 1.475, 0.08), (2 * w, 0.03, 0.17), m["gk_frame"], r, 0.003)
        for s in (-1, 1):
            bx("gk_hw", (s * (w + 0.03), d / 2, h / 2), (0.06, d, h), m["gk_hall"], r, 0.0)
            bx("gk_hb", (s * (w - 0.008), 1.48 + (d - 1.48) / 2, 0.235), (0.018, d - 1.48, 0.11), m["gk_frame"], r, 0.003)
        bx("gk_hc", (0, d / 2, h + 0.03), (2 * w, d, 0.06), m["gk_hall"], r, 0.0)
        for i in range(5):
            bx("gk_hcb", (0, 0.45 + 0.85 * i, h - 0.02), (2 * w, 0.055, 0.045), m["gk_frame"], r, 0.003)
        # the wall with the door: two frames that slide past each other
        bx("gk_dt", (0, 0.0, 2.02), (2 * w, 0.10, 0.09), m["gk_frame"], r, 0.004), bx("gk_du", (0, 0.0, 2.25), (2 * w, 0.06, 0.38), m["gk_hall"], r, 0.0), bx("gk_db", (0, 0.0, 0.012), (2 * w, 0.12, 0.03), m["gk_frame"], r, 0.003)
        self.leaf = []
        for i, (x, y) in enumerate(((-w / 2, -0.024), (w / 2, 0.024))):
            e = H.empty("gk_leaf_", r, (x, y, 0))
            lw = w + 0.03
            for s in (-1, 1):
                bx("gk_ls", (s * (lw / 2 - 0.028), 0, 1.0), (0.056, 0.036, 1.95), m["gk_frame"], e, 0.003)
            for z, q in ((0.07, 0.10), (0.62, 0.05), (1.945, 0.065)):
                bx("gk_lr", (0, 0, z), (lw - 0.1, 0.034, q), m["gk_frame"], e, 0.003)
            bx("gk_lp", (0, 0, 0.345), (lw - 0.1, 0.012, 0.52), m["gk_plank"], e, 0.0)
            bx("gk_lg", (0, 0, 1.28), (lw - 0.1, 0.006, 1.30), m["gk_frost"], e, 0.0)
            for j in range(1, 6):
                bx("gk_lv", (-lw / 2 + lw * j / 6, 0.006, 1.28), (0.014, 0.018, 1.30), m["gk_frame"], e, 0.001)
            for j in range(1, 4):
                bx("gk_lh", (0, 0.006, 0.64 + 0.325 * j), (lw - 0.1, 0.018, 0.014), m["gk_frame"], e, 0.001)
            self.leaf.append(e)
        self.hook = bx("gk_lock", (0.0, 0.056, 1.02), (0.030, 0.020, 0.075), m["bi_brass"], r, 0.004)
        # a low cupboard with a bowl, umbrellas in a pot, a round paper lamp
        bx("gk_cu", (w - 0.18, 0.82, 0.42), (0.34, 1.10, 0.84), m["gk_frame"], r, 0.006), bx("gk_cut", (w - 0.18, 0.82, 0.855), (0.37, 1.15, 0.03), m["gk_plank"], r, 0.006)
        for j in range(2):
            bx("gk_cud", (w - 0.352, 0.55 + 0.54 * j, 0.42), (0.012, 0.50, 0.76), m["gk_plank"], r, 0.004)
        lathe("gk_pot", [(0.001, 0.01), (0.085, 0.01), (0.095, 0.05), (0.092, 0.44), (0.100, 0.46), (0.088, 0.46), (0.082, 0.05)], m["gk_teald"], r, (-w + 0.16, 0.30, 0), 30, False)
        for j, k in enumerate(("gk_navy", "gk_coat2")):
            q = lathe("gk_umb", [(0.001, 0.02), (0.018, 0.10), (0.038, 0.50), (0.020, 0.72), (0.008, 0.74), (0.008, 0.88), (0.001, 0.885)], m[k], r, (0, 0, 0), 16)
            q.matrix_local = tr((-w + 0.13 + 0.06 * j, 0.28 + 0.05 * j, 0.02)) @ rot(0.09 - 0.16 * j, 4, "Y") @ rot(0.08, 4, "X")
        g, _ = V.emit("gk_paper", (1.0, 0.72, 0.42), 2.2)
        self.glow = _.inputs["Emission Strength"]
        o = SA.BY_ball("gk_plamp", 0.17, g, r, 32, 22)
        o.location, o.scale = (0, 1.55, h - 0.26), (1, 1, 0.82)
        o.visible_shadow = False
        self.l = BZ.lamp("gk_hl", "POINT", (1.0, 0.70, 0.40), 0.0, 0.16)
        self.l.parent, self.l.location = r, (0, 1.55, h - 0.30)
        self._yard(m, r)
        self.objs = [o for o in fam(r) if o.type not in ("EMPTY", "LIGHT")]
        self.w = w
        self.on = None
        self.set(False)

    def _yard(self, m, r):
        """What one sees through the open door: leaves on the ground, a low wall with a gap, the house across the lane, a lamp over the door."""
        E.solid("gk_yg", np.array([(-7.0, -13.0, -0.012), (7.0, -13.0, -0.012), (7.0, -0.05, -0.012), (-7.0, -0.05, -0.012)]), [(0, 1, 2, 3)], m["gk_ground"], r, False)
        q = random.Random(12)
        sp = [[], []]
        for x in np.arange(-3.6, 3.7, 1.02):
            for y in np.arange(-7.4, -0.6, 1.02):
                sp[q.randrange(2)].append((x + q.uniform(-0.2, 0.2), y, q.uniform(-0.020, -0.012), q.uniform(0.95, 1.05), q.uniform(0, 0.35)))
        for i in range(2):
            W.scatter(f"gk_yc{i}", _heap(f"gk_yh{i}", 520, 1.20, m["gk_leaf"], 40 + i, (0.004, ZL), 0.26, (0.066, 0.098)), sp[i]).parent = r
        y_ = {k[2:]: v for k, v in m.items() if k.startswith("y_")}
        for x0, x1 in ((-6.0, -1.55), (0.35, 6.0)):
            bx("gk_yw", ((x0 + x1) / 2, -3.9, 0.55), (x1 - x0, 0.14, 1.10), y_["block"], r, 0.004), bx("gk_ywc", ((x0 + x1) / 2, -3.9, 1.125), (x1 - x0 + 0.02, 0.21, 0.06), y_["lid"], r, 0.006)
        up, MA.up = MA.up, (lambda y: 0.0)
        try:
            h = MA.House(y_, 1, 0, 6.6, 95, wall="plaster", roof="tileb", lit=("winy", None, "winw", None))
        finally:
            MA.up = up
        h.root.location, h.root.rotation_euler, h.root.parent = (-1.2, -9.6, 0), (0, 0, PI / 2), r
        self.yl = [BZ.lamp("gk_yl", "POINT", (1.0, 0.72, 0.42), 0.0, 0.12), BZ.lamp("gk_yl2", "POINT", (1.0, 0.72, 0.42), 0.0, 0.25)]
        for l, at in zip(self.yl, ((-0.62, -0.75, 2.45), (1.9, -6.2, 4.2))):
            l.parent, l.location = r, at

    def set(self, on=True, open_=0.0, lamp=1.0, lock=0.0):
        for l, e in zip(self.yl, (26.0, 170.0)):
            l.data.energy = e if on and open_ > 0.001 else 0.0
        if on != self.on:
            show(self.objs, on)
            self.on = on
        self.leaf[0].location.x = -self.w / 2 + (self.w - 0.08) * open_
        self.hook.matrix_local = tr((0.0, 0.056, 1.02)) @ rot(PI / 2 * lock, 4, "Y")
        self.glow.default_value, self.l.data.energy = 2.2 * lamp + 0.01, 42.0 * lamp * (1 if on else 0)


# ---------------------------------------------------------------- who one can see
def me_(m):
    """Me: eleven, on the way home from swimming: a cream parka, a teal scarf, goggles pushed up, a bag on two cords."""
    p = TG._kid(m, "gk", 0.88, "bz_hair2", "parted", "gk_cream", "gk_navy", False, "gk_teal")
    VI._dress(p, m, "gk_cream", VI.COAT, "gk_creamd", 0.0, 0.0, 1.02)
    TG.hood(p, m, "gk_cream", "gk_creamd")
    a = np.linspace(0, 2 * PI, 60, endpoint=False)
    D.loft("gk_scf", [[((0.074 + r) * C(q), (0.070 + r) * S(q) - 0.010, 1.288 + z + 0.004 * S(5 * q)) for q in a] for r, z in ((0.004, -0.020), (0.024, -0.024), (0.034, 0.004), (0.026, 0.030), (0.006, 0.034))], m["gk_teal"], p.g.root, cap=False, closed=True)
    e = H.empty("gk_gog", p.h.head)
    c = V3((0, 0.004, 0.062))
    D.loft("gk_gb", [[(c.x + (0.098 + w) * C(q), c.y + (0.104 + w) * S(q), c.z + z - 0.020 * S(q)) for q in a] for w, z in ((0.0, -0.009), (0.005, 0.0), (0.0, 0.009))], m["gk_rub"], e, cap=False, closed=True)
    for s in (-1, 1):
        M_ = tr((s * 0.034, -0.103, 0.086)) @ rot(s * 0.30, 4, "Z") @ rot(PI / 2 - 0.42, 4, "X")
        lathe("gk_gr", [(0.0225, -0.004), (0.027, 0.0), (0.027, 0.012), (0.0215, 0.016), (0.020, 0.010)], m["gk_rub"], e, (0, 0, 0), 28, False).matrix_local = M_ @ Matrix.Diagonal((1.15, 0.82, 1, 1))
        lathe("gk_gl", [(0.0001, 0.0125), (0.0215, 0.0115)], m["gk_lens"], e, (0, 0, 0), 28, False).matrix_local = M_ @ Matrix.Diagonal((1.15, 0.82, 1, 1))
    q = D.loft("gk_bag", [[(C(w) * r, 0.190 + S(w) * r * 0.55, z) for w in np.linspace(0, 2 * PI, 28, endpoint=False)] for z, r in ((0.800, 0.02), (0.805, 0.105), (0.850, 0.135), (0.980, 0.142), (1.100, 0.120), (1.150, 0.070), (1.170, 0.048), (1.195, 0.072))], m["gk_teald"], p.g.root)
    for s in (-1, 1):
        D.tube("gk_cord", D.bez([V3((s * 0.030, 0.185, 1.160)), V3((s * 0.095, 0.130, 1.330)), V3((s * 0.118, -0.110, 1.285)), V3((s * 0.150, -0.120, 1.050)), V3((s * 0.130, 0.130, 0.860))], 26), 0.0060, m["gk_navy"], p.g.root)
    p.bag = q
    lg = p.g.legs[0]                                            # my right foot can lose its shoe
    sn = [o for o in fam(lg) if o.type == "MESH" and o.name.startswith("h_snk")]
    b = H.empty("gk_mso", lg, (-0.093, -0.012, -lg.location.z))
    _last([(0.066, 0.016, 0.004, 0.050), (0.058, 0.030, 0.0, 0.072), (0.020, 0.034, 0.0, 0.090), (-0.030, 0.035, 0.0, 0.078), (-0.085, 0.041, 0.0, 0.052), (-0.130, 0.039, 0.0, 0.040), (-0.158, 0.026, 0.002, 0.032), (-0.166, 0.010, 0.006, 0.024)], m["gk_sock3"], b, "gk_msl")
    _tube("gk_msc", [(0.050, 0.034, 0.040, 0.022), (0.100, 0.044, 0.046, 0.024), (0.160, 0.048, 0.050, 0.027)], m["gk_sock3"], b)
    toes = []
    for j in range(5):
        o = SA.BY_ball("gk_mtoe", (0.0135, 0.0115, 0.0110, 0.0105, 0.0095)[j], m["gk_sock3"], b, 16, 12)
        o.scale = (0.95, 1.5, 0.95)
        o.location = (0.026 - 0.0135 * j, -0.166 + 0.0052 * j + 0.004 * (j == 0), 0.0135)
        toes.append((o, o.location.copy()))
    so = [o for o in fam(b) if o.type != "EMPTY"]

    def sock(on=False, wiggle=0.0, t=0.0):
        """One of my shoes is gone."""
        if p.bare != on:
            show(sn, not on), show(so, on)
            p.bare = on
        for k, (o, q_) in enumerate(toes):
            o.location = q_ + V3((0, 0, 0.012 * wiggle * max(0.0, S(9.0 * t + 0.9 * k))))
    p.sock, p.bare = sock, None
    sock()
    cuffs(p, m, "gk_teal")
    return p


def cuffs(p, m, key):
    """A knitted cuff between the wide sleeve and the wrist, so that nobody looks into an empty sleeve."""
    p.kn = [VI.Tube(f"{p.nm}_kc{i}", m[key], 10, 26) for i in range(2)]
    stand, gone = p.stand, p.hide

    def go(*a, **kw):
        M = stand(*a, **kw)
        k = p.k
        for i in range(2):
            Hm, el = p.g.hands[i].root.matrix_world, p.g.arms[i][1].matrix_world.translation
            wr, wb = Hm @ V3((0, 0, 0.004)), Hm @ V3((0, 0, -0.060))
            d = (wr - wb).normalized()
            p.kn[i].set([wb - d * 0.010 * k, wb + d * 0.022 * k, wb + d * 0.046 * k, wr, wr + d * 0.008 * k], [v * k for v in (0.0448, 0.0444, 0.0415, 0.0345, 0.0290)], None, None, 0.02, i)
        return M

    def away():
        gone()
        for q in p.kn:
            q.set()
    p.stand, p.hide = go, away
    old = p.objs
    p.objs = lambda: old() + [q.o for q in p.kn]


class Legs:
    """The neighbours, from the knees down: man, girl on one roller skate, boy in one rubber boot, woman, boy with one swimming fin. set(i, M, bare: the foot without a shoe or None, wiggle)."""
    WHO = (("gk_trou", "gk_sock2", "loaf", 0.052, "gk_coat"), ("gk_tight", "gk_sock3", "pump", 0.040, "gk_coat2"), ("bz_jean", "gk_sock", "boot", 0.044, None), ("gk_skin", "gk_sock3", "skate", 0.036, None), ("gk_skin", None, "fin", 0.036, None))

    def __init__(self, m):
        self.r, self.both, self.foot = [], [], []
        for i, (leg, sock, kd, w, coat) in enumerate(self.WHO):
            r = H.empty(f"gk_lg{i}")
            two, ft = [], []
            wide = 0.085 if i != 4 else 0.120
            for s in (-1, 1):
                f = H.empty("gk_ft", r, (s * wide, 0, 0))
                h = {"boot": 0.21, "skate": 0.17}.get(kd, 0.075)
                lift = 0.066 if kd == "skate" else 0.030 if kd == "pump" else 0.0
                cloth = kd in ("loaf",)
                D.loft("gk_leg", [[((w * k) * C(q), 0.022 + (w * k * 1.06) * S(q) + dy, z + lift * 0) for q in np.linspace(0, 2 * PI, 26, endpoint=False)] for z, k, dy in ((0.045 if not cloth else 0.040, 0.86 if not cloth else 1.30, 0.0), (0.11, 0.88 if not cloth else 1.26, 0.002), (0.24, 1.08 if not cloth else 1.28, 0.012), (0.38, 1.28, 0.014), (0.50, 1.22, 0.004), (0.62, 1.34, -0.004), (0.80, 1.60, 0.0), (1.05, 1.75, 0.0))], m[leg], f)
                a = shoe(m, kd, f"gk_l{i}{'lr'[s > 0]}")
                a.parent = f
                b = H.empty("gk_so", f)
                k_ = "gk_skin" if sock is None else sock
                _last([(0.066, 0.016, 0.004, 0.050), (0.058, 0.030, 0.0, 0.072), (0.020, 0.034, 0.0, 0.090), (-0.030, 0.035, 0.0, 0.078), (-0.085, 0.041, 0.0, 0.052), (-0.130, 0.039, 0.0, 0.040), (-0.158, 0.026, 0.002, 0.032), (-0.166, 0.010, 0.006, 0.024)], m[k_], b, "gk_sof")
                if sock is not None:
                    _tube("gk_soc", [(0.050, 0.034, 0.040, 0.022), (0.100, w * 0.90, w * 0.95, 0.024), (0.175, w * 1.00, w * 1.06, 0.027), (0.215, w * 1.06, w * 1.12, 0.030), (0.216, w * 1.10, w * 1.16, 0.030), (0.200, w * 1.11, w * 1.17, 0.030)], m[k_], b)
                toes = []
                for j in range(5):
                    t = SA.BY_ball("gk_toe", (0.0135, 0.0115, 0.0110, 0.0105, 0.0095)[j], m[k_], b, 16, 12)
                    t.scale = (0.95, 1.5, 0.95)
                    t.location = (-s * (0.026 - 0.0135 * j), -0.166 + 0.0052 * j + 0.004 * (j == 0), 0.0135)
                    toes.append((t, t.location.copy()))
                two.append(([o for o in fam(a) if o.type != "EMPTY"], [o for o in fam(b) if o.type != "EMPTY"], f, toes, a))
            if coat:
                D.loft("gk_co", [[((0.215 + 0.05 * (1.1 - z)) * C(q) * (1 + 0.03 * S(7 * q)), 0.02 + (0.150 + 0.04 * (1.1 - z)) * S(q) * (1 + 0.03 * S(6 * q)), z) for q in np.linspace(0, 2 * PI, 60, endpoint=False)] for z in (0.56, 0.565, 0.70, 0.90, 1.30)], m[coat], r, cap=False)
            else:
                D.loft("gk_sh", [[((0.165 + 0.03 * (1.1 - z)) * C(q), 0.02 + (0.115 + 0.03 * (1.1 - z)) * S(q), z) for q in np.linspace(0, 2 * PI, 50, endpoint=False)] for z in ((0.50, 0.505, 0.70, 0.95) if i != 4 else (0.62, 0.625, 0.75, 0.95))], m[("gk_navy", "gk_teald", "gk_trou")[i - 2]], r, cap=False)
            self.r.append(r), self.both.append(two)
        self.on = {}
        for i in range(5):
            self.set(i)

    def set(self, i, M=None, bare=None, wiggle=0.0, step=(0.0, 0.0), t=0.0):
        """bare: 0 (left in the picture) or 1: that foot is only in a sock. step: how high each foot is."""
        r = self.r[i]
        on = M is not None
        st_ = (on, bare)
        if self.on.get(i) != st_:
            show([o for o in fam(r) if o.type != "EMPTY"], on)
            if on:
                for j, (sh, so, _, _, _) in enumerate(self.both[i]):
                    show(sh, bare != j), show(so, bare == j)
            self.on[i] = st_
        r.matrix_world = M if on else FAR
        for j, (_, _, f, toes, _) in enumerate(self.both[i]):
            f.location.z = step[j]
            f.rotation_euler.x = 0.9 * step[j]
            for k, (o, p) in enumerate(toes):
                o.location = p + V3((0, 0, 0.012 * wiggle * max(0.0, S(9.0 * t + 0.9 * k)) if bare == j else 0.0))


def sleeve(m, name="gk_arm", s=1):
    """My arm as I see it."""
    a = SK.sleeve(dict(m), name, s)
    return a

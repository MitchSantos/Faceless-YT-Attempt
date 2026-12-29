"""EP114: a road over the hills in early spring, a golden goose, and a mile of people in pajamas who only wanted somebody back.
Everybody walks towards -Y: the goose has the smallest y, the line behind her goes back over the hills at +Y. Our house stands beside the road at y = 4, the girl's house at y = -122. Metres.
Gold belongs to the goose alone. The rest is mist, sage, slate, lilac and pale wood."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import bazyl as BA
import bengal as B
import bespoke as BE
import birch as BI
import biscuit as BC
import boto as BT
import breizh as BZ
import detail as D
import dresser as DR
import eire as E
import gamp as GM_
import gott as GT
import gumnut as GN
import hag as H
import marche as MC
import salar as SA
import skogs as SK
import station as Q
import tangren as TG
import tackle as TK
import varde as VD
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
G2 = PI / 2
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
FAR = tr((0, 0, -300))
FOLKF = Path(__file__).resolve().parents[2] / "assets" / "horror" / "gaggle_folk.npz"
HOME = V3((8.8, 5.0, 0.0))                                      # our house; the front looks at the road
GIRL = V3((-6.4, -122.0, 0.0))                                  # hers
WINZ = 3.55                                                     # the sill of her window
WALK = 0.72                                                     # metres a second


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def _mono(xs, ys):
    """A smooth curve through the points that never overshoots."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    h, d = np.diff(xs), np.diff(ys) / np.diff(xs)
    m = np.concatenate([[d[0]], np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / np.where(d[1:] + d[:-1] == 0, 1, d[1:] + d[:-1]), 0), [d[-1]]])

    def f(x):
        x = np.clip(np.asarray(x, float), xs[0], xs[-1])
        i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
        t = (x - xs[i]) / h[i]
        return (1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1]
    return f


RIDGE = _mono((-400, -170, -150, -100, -40, 0, 26, 60, 92, 108, 134, 160, 205, 248, 292, 345, 410, 520), (-9, -1.5, -0.6, 0.0, -0.4, 0, 0.7, 6.6, 14.6, 15.4, 10.5, 14.5, 34.0, 43.0, 37.5, 63.0, 90.0, 104.0))


def rx(y):
    """Where the road is."""
    y = np.asarray(y, float)
    k = sm((y - 24) / 60)
    k2 = sm((y - 135) / 90)
    return 0.35 * np.sin(y * 0.11) * (1 - k) + k * (9.5 + 13.0 * k2) * np.sin((y - 24) * (0.076 - 0.021 * k2)) - 6 * k2 + 1.6 * np.sin(y * 0.045) * sm((-y - 20) / 40)


def hz(x, y):
    """The ground."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = RIDGE(y + 0.10 * np.abs(x) * np.sin(x * 0.021 + 1.0) + 7 * np.sin(x * 0.035))
    far = sm((np.hypot(x, y) - 22) / 40)
    z = z + far * (1.3 * np.sin(x * 0.052 + 0.7) * np.sin(y * 0.041) + 0.5 * np.sin(x * 0.13 + y * 0.09)) + 0.035 * np.sin(0.9 * x + 0.4 * y) * np.sin(0.7 * y - 0.5 * x)
    r = np.abs(x - rx(y))
    base = RIDGE(y + 0.10 * np.abs(rx(y)) * np.sin(rx(y) * 0.021 + 1.0) + 7 * np.sin(rx(y) * 0.035))
    k = 1 - sm((r - 1.5) / 3.6)
    z = z * (1 - k) + base * k
    z = z - 0.075 * (1 - sm((r - 1.15) / 0.6)) + 0.014 * np.exp(-(r / 0.30) ** 2)
    for at, w in ((HOME, 7.0), (GIRL, 5.5)):                    # houses stand level
        q = 1 - sm((np.hypot(x - at.x, y - at.y) - w * 0.75) / (w * 0.7))
        q = q * sm((r - 1.6) / 1.8)
        z = z * (1 - q) + 0.02 * q
    return z


def hz1(x, y):
    return float(hz(x, y))


_Y = np.linspace(-240, 520, 7601)
_S = np.concatenate([[0], np.cumsum(np.hypot(np.diff(rx(_Y)), np.diff(_Y)))])
_S -= np.interp(0, _Y, _S)


def onroad(s, side=0.0):
    """Metres along the road from our house (backwards, +Y, is positive) -> x, y, turn of somebody who walks on it."""
    y = float(np.interp(s, _S, _Y))
    d = float(rx(y + 0.05) - rx(y - 0.05)) / 0.10
    n = math.hypot(1, d)
    return float(rx(y)) + side / n, y - side * d / n, math.atan2(-d, 1.0)


def place(s, side=0.0, k=1.0, lift=0.0):
    x, y, a = onroad(s, side)
    return tr((x, y, hz1(x, y) + lift)) @ rot(a, 4, "Z") @ Matrix.Scale(k, 4)


# ---------------------------------------------------------------- materials
GOLD = (0.95, 0.58, 0.15)


def _land(name):
    """Meadow in March, darker in the hollows; attribute rd: the road, attribute fd: which field it is."""
    m, nt, b, tc, L, N = BA._mat(name)
    n1, n2, n3 = N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise")
    for q, s, d in ((n1, 0.11, 6), (n2, 1.9, 6), (n3, 17.0, 5)):
        L(tc.outputs["Object"], q.inputs["Vector"])
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = s, d
    r1, r2 = N("ShaderNodeValToRGB"), N("ShaderNodeValToRGB")
    for r, a, b_, p in ((r1, (0.074, 0.112, 0.056), (0.180, 0.218, 0.112), (0.34, 0.68)), (r2, (0.185, 0.165, 0.145), (0.330, 0.300, 0.262), (0.30, 0.72))):
        e = r.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = p[0], (*a, 1), p[1], (*b_, 1)
    ad = N("ShaderNodeMath")
    ad.operation = "MULTIPLY_ADD"
    ad.inputs[1].default_value = 0.42
    L(n2.outputs[0], ad.inputs[0])
    mu = N("ShaderNodeMath")
    mu.operation, mu.inputs[1].default_value = "MULTIPLY", 0.62
    L(n1.outputs[0], mu.inputs[0]), L(mu.outputs[0], ad.inputs[2])
    L(ad.outputs[0], r1.inputs[0]), L(n3.outputs[0], r2.inputs[0])
    af = N("ShaderNodeAttribute")
    af.attribute_name = "fd"
    hs = N("ShaderNodeHueSaturation")
    L(r1.outputs[0], hs.inputs["Color"])
    mr = N("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.72, 1.32
    L(af.outputs["Fac"], mr.inputs["Value"]), L(mr.outputs[0], hs.inputs["Value"])
    ar, mx = N("ShaderNodeAttribute"), N("ShaderNodeMixRGB")
    ar.attribute_name = "rd"
    L(ar.outputs["Fac"], mx.inputs[0]), L(hs.outputs[0], mx.inputs[1]), L(r2.outputs[0], mx.inputs[2])
    L(mx.outputs[0], b.inputs["Base Color"])
    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.6, 0.02
    L(n3.outputs[0], bp.inputs["Height"]), L(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.95, 0.10
    BI.air(m, 0.0027, 0.86)
    return m


def mats():
    m = BE.mats()
    SA.birdmats(m)
    n, g = D.mat, Q.gloss
    # the goose
    m["ga_plate"], m["_plate"] = SA.plate("ga_plate", GOLD, (0.50, 0.25, 0.050))
    m["ga_fold"], m["_fold"] = SA.plate("ga_fold", GOLD, (0.50, 0.25, 0.050))    # the folded wings show only the tips of their feathers: those shine too
    m["ga_lone"], m["_lone"] = SA.plate("ga_lone", GOLD, (0.50, 0.25, 0.050))    # and the one everybody wants, all the way to its end
    for k_, v_ in (("ga_fold", 0.55), ("ga_lone", 1.0)):
        for q in m[k_].node_tree.nodes:
            if q.type == "MAP_RANGE" and abs(q.inputs["To Max"].default_value - 0.10) < 1e-4:
                q.inputs["To Max"].default_value = v_
            if q.type == "MAP_RANGE" and abs(q.inputs["To Max"].default_value - 1.25) < 1e-4:
                q.inputs["To Max"].default_value = 0.75
    m["ga_core"], q = V.emit("ga_core", (0.62, 0.27, 0.045), 0.3)
    m["_core"] = q.inputs["Emission Strength"]
    q.inputs["Base Color"].default_value = (0.62, 0.32, 0.060, 1)
    m["ga_bill"] = BI._metal(n("ga_bill", (0.80, 0.37, 0.07), 0.30, (0.62, 0.26, 0.045), 60, 0.05), 0.75)
    m["ga_foot"] = BI._metal(n("ga_foot", (0.72, 0.34, 0.07), 0.38, (0.52, 0.22, 0.040), 90, 0.25), 0.60)
    m["ga_eye"] = g(n("ga_eye", (0.006, 0.005, 0.005), 0.08), 0.06, 0.8)
    m["ga_ring"] = BI._metal(n("ga_ring", (0.95, 0.62, 0.22), 0.30), 0.8)
    m["ga_spark"] = V.emit("ga_spark", (1.0, 0.95, 0.85), 5.0)[0]
    # the land
    m["ga_land"] = _land("ga_land")
    m["ga_blade"] = GT._attr("ga_blade", 0.85, 0.08, "tone") if False else m.get("le_blade") or m["dr_blade"]
    m["ga_hedge"] = n("ga_hedge", (0.070, 0.078, 0.056), 1.0, (0.036, 0.041, 0.031), 2.5, 0.3)
    m["ga_bark"] = n("ga_bark", (0.082, 0.072, 0.066), 0.95, (0.038, 0.034, 0.033), 10, 0.5)
    m["ga_post"] = n("ga_post", (0.420, 0.410, 0.395), 0.85, (0.300, 0.292, 0.282), 9, 0.25)
    for k in ("ga_hedge", "ga_bark"):
        BI.air(m[k], 0.0027, 0.86)
    # houses
    m["ga_wall"] = n("ga_wall", (0.360, 0.385, 0.400), 0.85, (0.300, 0.322, 0.338), 3, 0.15)
    m["ga_wallg"] = n("ga_wallg", (0.235, 0.232, 0.250), 0.9, (0.180, 0.178, 0.194), 2.4, 0.3)
    m["ga_trim"] = n("ga_trim", (0.640, 0.640, 0.625), 0.75, (0.560, 0.560, 0.548), 8, 0.1)
    m["ga_roof"] = n("ga_roof", (0.090, 0.096, 0.112), 0.9, (0.055, 0.059, 0.070), 5, 0.4)
    m["ga_door"] = n("ga_door", (0.120, 0.180, 0.205), 0.6, (0.100, 0.150, 0.172), 6, 0.1)
    m["ga_dark"] = n("ga_dark", (0.010, 0.012, 0.016), 0.3)
    m["ga_glass"], m["_glass"] = V.emit("ga_glass", (0.62, 0.72, 0.86), 0.0)
    m["ga_paper"] = n("ga_paper", (0.255, 0.240, 0.275), 0.9, (0.215, 0.202, 0.232), 3.0, 0.05)
    m["ga_curt"] = n("ga_curt", (0.520, 0.510, 0.540), 0.95, (0.440, 0.430, 0.460), 14, 0.1)
    m["ga_board"] = n("ga_board", (0.180, 0.150, 0.130), 0.8, (0.120, 0.098, 0.084), 6, 0.3)
    # the people
    P = dict(ga_pbro=(0.240, 0.385, 0.520), ga_pmom=(0.430, 0.300, 0.470), ga_pdad=(0.135, 0.190, 0.300), ga_pme=(0.300, 0.470, 0.400), ga_p3=(0.560, 0.400, 0.440), ga_p4=(0.250, 0.300, 0.270), ga_p5=(0.420, 0.500, 0.560), ga_p6=(0.330, 0.130, 0.175))
    for k, c in P.items():
        m[k] = n(k, c, 0.95, tuple(0.84 * q for q in c), 170, 0.25)
    m["ga_pip"] = n("ga_pip", (0.640, 0.630, 0.620), 0.95, (0.560, 0.550, 0.540), 180, 0.2)
    m["ga_coat"], m["ga_coatd"] = n("ga_coat", (0.040, 0.105, 0.072), 0.95, (0.030, 0.080, 0.055), 220, 0.4), n("ga_coatd", (0.360, 0.340, 0.330), 0.95, (0.290, 0.272, 0.264), 240, 0.4)
    m["ga_scarf"] = n("ga_scarf", (0.480, 0.150, 0.165), 0.95, (0.390, 0.115, 0.130), 260, 0.5)
    m["ga_swim"], m["ga_swimd"] = n("ga_swim", (0.030, 0.062, 0.140), 0.5, (0.022, 0.046, 0.108), 14, 0.05), n("ga_swimd", (0.560, 0.580, 0.600), 0.6)
    m["ga_cap"] = g(n("ga_cap", (0.500, 0.070, 0.085), 0.35), 0.28, 0.5)
    m["ga_gog"], m["ga_gogr"] = g(n("ga_gog", (0.012, 0.030, 0.045), 0.08), 0.06, 0.8), g(n("ga_gogr", (0.060, 0.100, 0.130), 0.4), 0.3, 0.4)
    m["ga_grey"] = n("ga_grey", (0.250, 0.255, 0.285), 0.95, (0.210, 0.214, 0.240), 170, 0.3)
    m["ga_slip"] = n("ga_slip", (0.330, 0.310, 0.330), 0.95, (0.270, 0.252, 0.270), 120, 0.5)
    m["ga_post0"], m["ga_post1"] = n("ga_post0", (0.105, 0.155, 0.230), 0.9, (0.085, 0.128, 0.190), 190, 0.3), n("ga_post1", (0.045, 0.062, 0.095), 0.9)
    m["ga_bag"] = g(n("ga_bag", (0.130, 0.082, 0.062), 0.6, (0.088, 0.055, 0.042), 20, 0.2), 0.45, 0.35)
    m["ga_steel"] = BI._metal(n("ga_steel", (0.560, 0.580, 0.600), 0.30, (0.480, 0.500, 0.520), 60, 0.05), 0.9)
    m["ga_stick"] = n("ga_stick", (0.330, 0.270, 0.225), 0.8, (0.250, 0.202, 0.168), 12, 0.2)
    m["ga_soup"] = g(n("ga_soup", (0.430, 0.140, 0.070), 0.3), 0.2, 0.5)
    m["ga_env"] = n("ga_env", (0.700, 0.700, 0.690), 0.9)
    m["ga_bird"], m["ga_birdl"] = n("ga_bird", (0.110, 0.080, 0.066), 0.95, (0.066, 0.048, 0.040), 70, 0.4), n("ga_birdl", (0.360, 0.330, 0.310), 0.95)
    return m


# ---------------------------------------------------------------- the goose
class Goose(SA.Bird):
    """As big as a goose is when you are ten. set(M, walk, neck, aim, ...): she stands on M and looks to -Y; about 0.98 m tall. .tip: the point of the one loose feather."""
    L1, L2 = 0.155, 0.165

    def __init__(self, m, name="ga"):
        super().__init__(dict(m, sa_plate=m["ga_plate"], sa_core=m["ga_core"], sa_lid=m["ga_ring"], sa_beak=m["ga_bill"], sa_leg=m["ga_foot"]), name, 8)
        self.m = m
        self.loose = self._plates(name + "_loose", 1, 27, 9, [1.0], None)     # seen from close by: a finer mesh and a round end
        l_, w_ = np.meshgrid(np.linspace(0, 1, 27), np.linspace(-1, 1, 9), indexing="ij")
        self.oL, self.oW = l_.ravel(), w_.ravel()
        self.oS = np.where(self.oL < 0.62, 0.34 + 0.66 * np.sin(np.clip(self.oL / 0.62, 0, 1) * PI / 2), np.sqrt(np.maximum(0.0, 1 - ((self.oL - 0.62) / 0.385) ** 2)))
        r_ = np.random.default_rng(31)
        tn = np.concatenate([q[3] + r_.uniform(-0.10, 0.10, q[2]) for q in self.FOLD])
        self.fold = [self._plates(f"{name}_fold{q}", len(tn), 9, 5, tn, self.root) for q in (0, 1)]
        for q in self.fold:
            q.data.materials[0] = m["ga_fold"]
        self.loose.data.materials[0] = m["ga_lone"]
        for q in (self.lamp, self.lamp2):
            q.data.color = (1.0, 0.62, 0.24)
        self.tip = V3((0, 0, 0))
        self.hide()

    def _head(self):
        m, n = self.m, self.n
        e = self.head = H.empty(n + "_head")
        prof = lambda y: np.interp(y, (-0.066, -0.055, -0.030, 0.000, 0.030, 0.056, 0.070), (0.018, 0.0255, 0.0335, 0.0395, 0.0385, 0.0270, 0.0100))    # noqa: E731
        rows = []
        for y in np.linspace(-0.066, 0.070, 28):
            w = float(prof(y))
            rows.append([(C(a) * w * 0.90, float(y), 0.006 + S(a) * w * (1.08 if S(a) > 0 else 0.96)) for a in [2 * PI * i / 44 for i in range(44)]])
        D.loft(n + "_skull", rows, m["sa_plate"] if False else m["sa_core"], e)
        r = np.random.default_rng(12)
        P, T_ = [], []
        for j, y in enumerate(np.linspace(-0.054, 0.066, 15)):
            w = float(prof(y))
            for i in range(17):
                a = 2 * PI * (i + 0.5 * (j % 2)) / 17
                if abs(S(a) - 0.30) < 0.34 and -0.034 < y < 0.006:
                    continue
                c, nn, sd = V3((C(a) * w * 0.92, y, 0.006 + S(a) * w * 1.08)), V3((C(a), 0, S(a))), V3((-S(a), 0, C(a)))
                for l_ in np.linspace(0, 1, 4):
                    for u in (-1, 0, 1):
                        ww = 0.0090 * float(np.interp(l_, (0, 0.5, 1), (0.7, 1, 0.3)))
                        P.append(c + nn * (0.0012 + 0.0024 * l_ - 0.0010 * u * u) + V3((0, 0.021 * l_, 0)) + sd * (u * ww))
                T_.append(r.uniform(0.45, 1.0))
        o = self._plates(n + "_cap", len(T_), 4, 3, T_, e)
        o.data.vertices.foreach_set("co", np.array(P, np.float32).ravel()), o.data.update()

        def bill(nm, y0, L, up, par, nseg=22):
            rows = []
            for j in range(nseg):
                u = j / (nseg - 1)
                w = float(np.interp(u, (0, 0.25, 0.60, 0.86, 0.96, 1), (0.0215, 0.0190, 0.0165, 0.0150, 0.0105, 0.0020)))
                h = float(np.interp(u, (0, 0.30, 0.70, 0.94, 1), (0.0300, 0.0190, 0.0100, 0.0070, 0.0020) if up > 0 else (0.0100, 0.0085, 0.0060, 0.0040, 0.0015)))
                y, z = y0 - L * u, (-0.006 * u - 0.004 * u ** 4 if up > 0 else -0.0055 * u)
                rows.append([(C(a) * w, y, z + (S(a) * h if S(a) * up > 0 else S(a) * h * 0.10)) for a in [2 * PI * i / 30 for i in range(30)]])
            return D.loft(nm, rows, m["ga_bill"], par)
        bill(n + "_up", -0.052, 0.098, 1, e)
        for s in (-1, 1):
            q = SA.BY_ball(n + "_nos", 0.0042, m["ga_eye"], e, 14, 8)
            q.location, q.scale = (s * 0.0118, -0.086, 0.0125), (0.5, 1.5, 0.7)
        j_ = self.jaw = H.empty(n + "_jaw", e, (0, -0.036, -0.004))
        bill(n + "_lo", -0.016, 0.086, -1, j_)
        self.eyes, self.lids, self.pup, self.crest = [], [], [], []
        for s in (-1, 1):
            q = H.empty(n + "_eye", e, (s * 0.0318, -0.015, 0.0190))
            q.rotation_euler = (0, 0, s * 1.22)
            SA.BY_ball(n + "_eyeb", 0.0098, m["ga_eye"], q, 28, 18)
            SA.BY_ring(n + "_brow", 0.0108, 0.0019, m["ga_ring"], q, 30, 8).location = (0, -0.0035, 0)
            h_ = SA.BY_ball(n + "_gl", 0.0019, m["ga_spark"], q, 12, 8)
            h_.location = (-0.0030 * s, -0.0088, 0.0040)
            l_ = H.empty(n + "_lid", q)
            rows = [[(C(a) * 0.0106 * S(b_), -S(a) * 0.0106 * S(b_), 0.0106 * C(b_)) for a in [PI * (i / 20) for i in range(21)]] for b_ in np.linspace(0.05, PI / 2, 10)]
            D.loft(n + "_lidm", rows, m["ga_ring"], l_, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0006
            self.lids.append(l_)
            self.eyes.append(q)
        self.nug = H.empty(n + "_nug", e)

    def _legs(self):
        m, n = self.m, self.n
        self.leg = []
        for s in (-1, 1):
            th, sh, ft = H.empty(n + "_th"), H.empty(n + "_sh"), H.empty(n + "_ft")
            D.loft(n + "_thm", [[(C(a) * w, S(a) * w, self.L1 * u) for a in [2 * PI * i / 26 for i in range(26)]] for u, w in [(u, float(np.interp(u, (0, 0.2, 0.6, 1), (0.060, 0.062, 0.036, 0.0165)))) for u in np.linspace(0, 1, 12)]], m["sa_core"], th)
            D.loft(n + "_shm", [[(C(a) * w, S(a) * w * 1.1, self.L2 * u) for a in [2 * PI * i / 20 for i in range(20)]] for u, w in [(u, float(np.interp(u, (0, 0.08, 0.3, 0.9, 1), (0.0165, 0.0175, 0.0125, 0.0125, 0.0165))) * (1 + 0.04 * S(u * 60))) for u in np.linspace(0, 1, 40)]], m["ga_foot"], sh)
            toes = ((-0.46, 0.118), (0.0, 0.134), (0.46, 0.118))
            for a, L_ in toes + ((PI, 0.036),):
                d = V3((S(a), -C(a), 0))
                sd = d.cross(V3((0, 0, 1)))
                rows = []
                for u in np.linspace(0, 1, 18):
                    w = float(np.interp(u, (0, 0.10, 0.85, 1.0), (0.0110, 0.0100, 0.0070, 0.0035)))
                    rows.append([tuple(d * (L_ * u) + sd * (C(b_) * w) + V3((0, 0, 0.0085 + 0.004 * (1 - u) + S(b_) * w * 0.8))) for b_ in [2 * PI * i / 14 for i in range(14)]])
                D.loft(n + "_toe", rows, m["ga_foot"], ft)
            V_, F = [], []                                      # the skin between them
            N_, K_ = 25, 10
            for i in range(N_):
                a = -0.46 + 0.92 * i / (N_ - 1)
                e_ = abs(((i / (N_ - 1)) * 2) % 1 - 0.5) * 2     # 1 on a toe, 0 between two
                R = 0.100 + 0.022 * e_ + 0.010 * (abs(a) < 0.1)
                for j in range(K_):
                    q = R * (j + 0.4) / (K_ - 1 + 0.4)
                    V_.append((S(a) * q, -C(a) * q, 0.0085 + 0.0030 * e_ - 0.0022 * (1 - e_) + 0.003 * (1 - j / K_)))
            F = [(i * K_ + j, i * K_ + j + 1, (i + 1) * K_ + j + 1, (i + 1) * K_ + j) for i in range(N_ - 1) for j in range(K_ - 1)]
            E.solid(n + "_web", V_, F, m["ga_foot"], ft).modifiers.new("t", "SOLIDIFY").thickness = 0.003
            self.leg.append((th, sh, ft))

    def objs(self):
        return super().objs() + [self.loose]

    def hide(self):
        super().hide()
        if hasattr(self, "loose"):
            self.loose.matrix_world = FAR

    def set(self, M, walk=0.0, step=1.0, neck=0.0, aim=None, jaw=0.0, lids=1.0, wing=0.0, t=0.0, glow=1.0, power=1.0, turn=0.0, fluff=0.0, pull=None, roll=0.0):
        """walk: metres walked; step 0: she stands. neck: 0 upright .. 1 low and forward; turn: she looks over her shoulder (radians); aim as in Bird. pull: a world point the loose feather is drawn to."""
        m, f = self.m, 0.62 + 0.10 * fluff
        stride_ = 0.13
        ph = walk / (2 * stride_ * 1.15)
        feet = []
        for i in range(2):
            p, a = (ph + 0.5 * i) % 1.0, 0.6 * stride_
            if p < 0.6:
                y, z, pit = -a + 2 * a * p / 0.6, 0.0, 0.0
            else:
                q = (p - 0.6) / 0.4
                y, z, pit = a - 2 * a * (q * q * (3 - 2 * q)), 0.050 * S(PI * q), 0.70 * S(PI * q)
            feet.append((y * step, z * step, pit * step))
        sway, bob = S(2 * PI * ph + 0.35) * step, abs(C(2 * PI * ph)) * step
        zb = 0.440 + 0.010 * bob
        X_ = tr((0.022 * sway, 0, 0)) @ tr((0, 0, zb)) @ rot(0.115 * sway, 4, "Y") @ rot(-0.07 * sway, 4, "Z") @ rot(-0.10, 4, "X") @ tr((0, 0, -zb))
        push = 0.030 * S(4 * PI * ph) * step                    # her head goes forward twice a step
        q = 1.0 - neck
        hp = V3((0, -0.330 - 0.200 * neck - push, 0.925 - 0.330 * neck + 0.006 * bob))
        if turn:
            hp = V3((-S(turn) * 0.095, -0.265 - 0.06 * C(turn), hp.z))
        hp = tr((0.022 * sway, 0, 0)) @ hp
        h_ = X_.inverted() @ hp
        a_ = V3((0, -0.215, zb + 0.050))
        n1 = a_ + V3((0, -0.055, 0.105))
        n2 = V3((h_.x * 0.45, n1.y + 0.030 * q - 0.090 * neck, zb + 0.050 + (h_.z - zb - 0.05) * 0.58))
        nb = h_ + V3((0, 0.030 * (1 if not turn else C(turn)), -0.030)) + (V3((S(turn) * 0.028, 0, 0)) if turn else V3((0, 0, 0)))
        P = SA.catmull([(0, 0.360, zb + 0.070), (0, 0.22, zb + 0.026), (0, 0.0, zb), tuple(a_), tuple(n1), tuple(n2), tuple(nb)], SA.NS)
        T_ = np.gradient(P, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        sd = np.zeros((SA.NS, 3))
        v_ = np.array((-1.0, 0, 0))
        for i in range(SA.NS):                                  # carried along the line, so it never twists
            v_ = v_ - T_[i] * (v_ @ T_[i])
            v_ = v_ / np.linalg.norm(v_)
            sd[i] = v_
        nr = np.cross(sd, T_)
        nr *= np.sign(nr[SA.NS // 4, 2])
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        ic = int(np.argmin(np.linalg.norm(P - np.array(a_), axis=1)))
        u = np.where(np.arange(SA.NS) <= ic, 0.5 * L / L[ic], 0.5 + 0.5 * (L - L[ic]) / (L[-1] - L[ic]))
        br = 1 + 0.014 * S(2.0 * t) + 0.05 * fluff
        xs = (0.0, 0.06, 0.16, 0.30, 0.42, 0.50, 0.58, 0.68, 0.82, 1.0)
        mixp = lambda *v: np.interp(u, xs, v) * br              # noqa: E731
        w = mixp(0.022, 0.082, 0.150, 0.192, 0.186, 0.150, 0.086, 0.052, 0.040, 0.034)
        dn = mixp(0.018, 0.080, 0.158, 0.205, 0.200, 0.158, 0.088, 0.054, 0.041, 0.034)
        uu = mixp(0.018, 0.070, 0.118, 0.138, 0.120, 0.082, 0.060, 0.048, 0.040, 0.034)
        self.tab = (P, sd, nr, u, w, dn, uu)

        def surf(uv, a, h):
            x = np.interp(uv, u, np.arange(SA.NS))
            g_ = lambda T: np.stack([np.interp(x, np.arange(SA.NS), T[:, k]) for k in range(3)], -1)    # noqa: E731
            c_, s_, n_ = g_(P), g_(sd), g_(nr)
            w_, d_, u_ = np.interp(uv, u, w), np.interp(uv, u, dn), np.interp(uv, u, uu)
            ca, sa = np.cos(a), np.sin(a)
            v_ = np.where(ca > 0, u_, d_)
            q_ = np.clip(-uv / 0.062, 0, 1)
            c_, k = c_ - T_[0] * (0.08 * q_)[:, None], 1 - q_ ** 1.4 * 0.97
            return c_ + s_ * (sa * (w_ + h) * k)[:, None] + n_ * (ca * (v_ + h) * k)[:, None]
        a = 2 * PI * np.arange(SA.NA) / SA.NA
        u2, aa = np.repeat(u, SA.NA), np.tile(a, SA.NS)
        self._co(self.core, surf(u2, aa, -0.005 - 0.010 * np.clip((u2 - 0.92) / 0.06, 0, 1) - 0.018 * np.clip(1 - u2 / 0.05, 0, 1) ** 2))
        fe = self.f
        s_ = (fe[:, 0][:, None] - fe[:, 2][:, None] * self.L_[None] * 1.05).ravel()
        aa = (fe[:, 1][:, None] + 0.5 * fe[:, 3][:, None] * 0.88 * self.W_[None] * self.shape[None]).ravel()
        thick = np.interp(fe[:, 0], (0.0, 0.5, 0.62, 1.0), (1.0, 1.0, 0.45, 0.30))[:, None]
        hh = (thick * (0.002 + (0.008 + 0.014 * fluff) * fe[:, 5][:, None] * self.L_[None] ** 1.4 - 0.003 * self.W_[None] ** 2)).ravel()
        self._co(self.coat, surf(np.maximum(s_, -0.062), aa, hh))
        self._tail(P, zb, f, t, 0.0)
        self._wings(P, zb - 0.020, f, t, wing, w, dn, uu)
        if wing < 0.02:
            self._folded(surf)
        else:
            for o in self.fold:
                self._co(o, np.repeat(np.array([(0, 0, zb)]), len(o.data.vertices), 0))
        W_ = M @ X_
        self.root.matrix_world = W_
        # the one that is loose: it stands up from the others
        Wr = W_.to_3x3()
        p0 = V3(P[0]) + V3((0.030, -0.050, 0.020))
        base = W_ @ p0
        k_ = M.to_scale().x
        d = (Wr @ V3((0.10, 0.80, 0.62 + 0.03 * S(3 * t)))).normalized()
        L_ = 0.250 * k_
        if pull is not None:
            d = (V3(pull) - base)
            L_ = min(max(d.length, 0.20 * k_), 0.30 * k_)
            d.normalize()
        sd_ = d.cross(Wr @ V3((0, 0, 1))).normalized()
        up = sd_.cross(d)
        sd_, up = sd_ * C(roll) - up * S(roll), up * C(roll) + sd_ * S(roll)
        c = np.array(base)[None] + np.outer(self.oL * L_, d) + np.outer(0.030 * k_ * np.sin(PI * self.oL), np.array(up))
        self._co(self.loose, c + np.outer(self.oW * self.oS * 0.030 * k_, sd_) + np.outer(-0.005 * k_ * self.oW ** 2 * self.oS, up))
        self.loose.matrix_world = Matrix.Identity(4)
        self.tip, self.quill = base + d * L_, d
        for i, s in enumerate((-1, 1)):
            y, z, pit = feet[i]
            hip = X_ @ V3((s * 0.078, 0.030, zb - 0.110))
            sole = V3((s * 0.070, y + 0.022, z))
            Rf = rot(pit, 4, "X")
            an = sole + V3((0, 0.008, 0.012))
            v = an - hip
            d_ = min(v.length, self.L1 + self.L2 - 0.004)
            v.normalize()
            a1 = (self.L1 ** 2 - self.L2 ** 2 + d_ * d_) / (2 * d_)
            h2 = math.sqrt(max(1e-6, self.L1 ** 2 - a1 * a1))
            pole = V3((0, 1.0, 0.0))
            pole = (pole - v * pole.dot(v)).normalized()
            kn = hip + v * a1 + pole * h2
            th, sh, ft = self.leg[i]
            th.matrix_world, sh.matrix_world, ft.matrix_world = M @ SA.along(hip, kn), M @ SA.along(kn, an), M @ tr(sole) @ rot(-s * 0.14, 4, "Z") @ Rf
        He = M @ hp
        if aim is None:
            d = M.to_3x3() @ (rot(turn, 3, "Z") @ V3((0, -1, -0.12)))
        elif isinstance(aim, tuple) and aim[0] == "dir":
            d = M.to_3x3() @ V3(aim[1:4])
        else:
            d = V3(aim) - He
        d.normalize()
        z_ = M.to_3x3() @ V3((0, 0, 1))
        x_ = (-d).cross(z_).normalized()
        z_ = x_.cross(-d).normalized()
        self.H = Matrix(((x_.x, -d.x, z_.x, He.x), (x_.y, -d.y, z_.y, He.y), (x_.z, -d.z, z_.z, He.z), (0, 0, 0, 1))) @ Matrix.Scale(1.22 * k_, 4)
        self.head.matrix_world = self.H
        self.jaw.rotation_euler.x = -0.42 * jaw
        for q in self.lids:
            q.rotation_euler.x = 1.35 * (1 - lids) - 1.05
        self.eye = self.H @ V3((0, -0.03, 0.02))
        m["_core"].default_value, m["_plate"].default_value = 0.30 * glow, 0.50 * glow
        m["_lone"].default_value = 0.50 * glow * float(np.interp(glow, (0.9, 1.6), (0.40, 0.72)))
        m["_fold"].default_value = 0.50 * glow * float(np.interp(glow, (0.9, 1.6), (0.30, 0.80)))
        self.lamp.location, self.lamp2.location = W_ @ V3((0, 0.12, zb + 0.62)), W_ @ V3((0, -0.16, 0.085))
        self.lamp.data.energy, self.lamp2.data.energy = 26.0 * glow * power, 5.0 * glow * power
        self.mid = W_ @ V3((0, 0, zb))

    def _tail(self, P, zb, f, t, wing):
        out = []
        p0 = V3(P[0]) + V3((0, -0.075, 0.000))
        for i in range(self.nt):
            a = (i - (self.nt - 1) / 2) / ((self.nt - 1) / 2)
            yaw, pit = a * 0.50, 0.30 - 0.12 * a * a
            d = V3((S(yaw) * C(pit), C(yaw) * C(pit), S(pit)))
            sd = d.cross(V3((0, 0, 1))).normalized()
            L_ = 0.215 - 0.045 * a * a
            q = p0 + V3((a * 0.030, 0, -0.012 * abs(a) + 0.0030 * (i % 2)))
            c = np.array(q)[None] + np.outer(self.wL * L_, d) + np.outer(0.020 * self.wL ** 2, np.array((0, 0, 1.0)))
            out.append(c + np.outer(self.wW * self.wS * 0.027, sd) + np.outer(-0.005 * self.wW ** 2, sd.cross(d)))
        self._co(self.tail, np.vstack(out))


    FOLD = ((0.170, 0.004, 7, 0.36, 0.0), (0.275, 0.085, 9, 0.52, 1.0), (0.322, 0.205, 9, 0.62, 2.0), (0.362, 0.268, 8, 0.70, 3.0), (0.398, 0.318, 7, 0.78, 4.0), (0.430, 0.360, 6, 0.86, 5.0), (0.456, 0.400, 5, 0.94, 6.0))    # root, tip, how many, tint, layer

    def _folded(self, surf):
        """Both wings laid over her flanks: long feathers behind, shorter and shorter rows of them towards the shoulder, like tiles."""
        lo = lambda q: np.interp(q, (0.0, 0.08, 0.20, 0.32, 0.42, 0.46), (0.42, 0.80, 1.38, 1.66, 1.52, 1.34))     # noqa: E731
        hi = lambda q: np.interp(q, (0.0, 0.08, 0.20, 0.32, 0.42, 0.46), (0.02, 0.12, 0.26, 0.44, 0.72, 0.92))     # noqa: E731
        for o, s in zip(self.fold, (-1, 1)):
            U, A_, Hh = [], [], []
            for u0, u1, n_, _, lay in self.FOLD:
                for j in range(n_):
                    v = (j + 0.5) / n_
                    uv = u0 + (u1 + 0.018 * abs(v - 0.45) - u0) * self.wL
                    ha = (0.78 / n_) * (lo(uv) - hi(uv))
                    U.append(uv)
                    mid = lo(uv) + (hi(uv) - lo(uv)) * v
                    A_.append(s * (mid + ha * self.wW * self.wS))
                    Hh.append(0.0125 + 0.0012 * lay + 0.0014 * j / n_ + 0.0075 * self.wL ** 1.2 - 0.0022 * self.wW ** 2)
            self._co(o, surf(np.concatenate(U), np.concatenate(A_), np.concatenate(Hh)))

    def _wings(self, P, zb, f, t, k, w, dn, uu):
        """Spread, k 0.02..1; folded wings are laid by _folded."""
        if k < 0.02:
            for o in self.wing:
                self._co(o, np.repeat(np.array([(0, 0, zb)]), len(o.data.vertices), 0))
            return
        body = P[:, 1] > -0.30
        ys, ws, cz, ds, us = (q[body][::-1] for q in (P[:, 1], w, P[:, 2], dn, uu))
        for o, s in zip(self.wing, (-1, 1)):
            e_ = lambda a, b: a + (b - a) * k                    # noqa: E731
            sh = V3((s * e_(0.115, 0.080), -0.150, zb + e_(0.070, 0.085)))
            U1 = V3((s * e_(0.25, 0.86), e_(0.95, 0.10), e_(-0.02, 0.50))).normalized() * e_(0.150, 0.20)
            U2 = V3((s * e_(-0.02, 0.96), e_(-0.55, -0.10), e_(-0.10, 0.28))).normalized() * e_(0.070, 0.24)
            U3 = V3((s * e_(-0.12, 0.93), e_(1.0, 0.18), e_(0.10, 0.34))).normalized() * e_(0.190, 0.22)
            J = [sh, sh + U1, sh + U1 + U2, sh + U1 + U2 + U3]
            out = []
            for i, (b_, u, L_, wd, row) in enumerate(self.wf):
                p = J[b_].lerp(J[b_ + 1], u)
                g = (b_ + u) / 3.0
                fo = V3((-s * 0.10 * g, 1.0, -0.10 + 0.16 * g))
                op = V3((s * (0.12 + 1.50 * max(0.0, g - 0.22)), 0.22, -1.0 + 1.75 * max(0.0, g - 0.25)))
                d = fo.lerp(op, k).normalized()
                n_ = (V3((s, 0, 0.55)).lerp(V3((-s * 0.10, -1.0, 0.16)), k)).normalized()
                sd = d.cross(n_).normalized()
                n_ = sd.cross(d) * (1 if sd.cross(d).dot(n_) > 0 else -1)
                off = 0.005 + 0.0050 * row + 0.0020 * (i % 2)
                q = np.array(p + n_ * off + d * (-0.03 * (row > 0)))
                c = q[None] + np.outer(self.wL * L_ * (0.74 + 0.26 * k), d) + np.outer(-0.030 * k * self.wL ** 2, n_)
                v = c + np.outer(self.wW * self.wS * wd * 0.62 * (0.92 + 0.33 * k), sd) + np.outer((-0.005 * self.wW ** 2 + 0.004 * self.wL), n_)
                if k < 0.98:                                    # the flank pushes it out
                    x = v[:, 0] * s
                    W1, Z1 = np.interp(v[:, 1], ys, ws), np.interp(v[:, 1], ys, cz)
                    Dn, Up = np.interp(v[:, 1], ys, ds), np.interp(v[:, 1], ys, us)
                    dz = v[:, 2] - Z1
                    q_ = 1 - (dz / np.where(dz > 0, Up, Dn)) ** 2
                    lim = np.where(q_ > 0, W1 * np.sqrt(np.maximum(q_, 0)), 0) + 0.016 + off
                    lim = np.where(v[:, 1] > ys[-1] + 0.02, 0, lim)
                    v[:, 0] = s * np.maximum(x, lim * (1 - k) + (lim - 0.03) * k)
                out.append(v)
            self._co(o, np.vstack(out))


# ---------------------------------------------------------------- the land
class Land:
    """set(on, near): near "home", "girl" or "" (which stretch of the road has grass on it)."""

    def __init__(self, m):
        e = self.e = H.empty("ga_landr")
        gx = np.unique(np.concatenate([-np.geomspace(240, 11.2, 60), np.linspace(-11, 13, 170), np.geomspace(13.3, 240, 60)]))
        gy = np.unique(np.concatenate([np.linspace(-260, -140, 40), np.linspace(-139, -104, 140), np.linspace(-103, -19, 60), np.linspace(-18, 26, 190), np.linspace(26.5, 160, 260), np.linspace(161, 420, 260), np.linspace(424, 520, 14)]))
        X, Y = np.meshgrid(gx, gy, indexing="ij")
        r_ = np.abs(X - rx(Y))
        rd = (1 - sm((r_ - 1.00) / 0.42)) * (0.86 + 0.14 * np.sin(5 * Y + 3 * X)) - 0.35 * np.exp(-(r_ / 0.22) ** 2)
        path = np.exp(-(np.abs(Y - 5.0) / 0.42) ** 4) * (X > 1.0) * (X < 7.0)
        path = np.maximum(path, np.exp(-(np.abs(Y + 122.9) / 0.40) ** 4) * (X < -1.0) * (X > -4.9))
        cell = lambda a, b: np.modf(np.abs(np.sin(a * 12.9898 + b * 78.233) * 43758.5453))[0]    # noqa: E731
        U, W2 = X + 0.25 * Y + 5 * np.sin(Y * 0.03), Y - 0.15 * X + 6 * np.sin(X * 0.025)
        fd = cell(np.floor(U / 46), np.floor(W2 / 38))
        o = SA.gridfast("ga_ground", X, Y, hz(X, Y), m["ga_land"], dict(rd=np.clip(np.maximum(rd, 0.8 * path), 0, 1).astype(np.float32), fd=fd.astype(np.float32)))
        o.parent = e
        # hedges between the fields: where the next field is another one
        g = np.random.default_rng(4)
        sp = []
        for a in np.arange(-5, 6):
            for q in np.arange(-40, 420, 1.5):
                x = 46 * a - 0.25 * q - 5 * S(q * 0.03) + g.normal() * 0.3
                if abs(x - float(rx(q))) > 4.5 and math.hypot(x - HOME.x, q - HOME.y) > 12 and abs(x) < 210:
                    sp.append((x, q, hz1(x, q) + 0.25, g.uniform(0.8, 1.35), g.uniform(0, 6.28), 0))
        for b in np.arange(1, 11):
            for q in np.arange(-200, 200, 1.5):
                y = 38 * b + 0.15 * q - 6 * S(q * 0.025) + g.normal() * 0.3
                if abs(q - float(rx(y))) > 4.0:
                    sp.append((q, y, hz1(q, y) + 0.25, g.uniform(0.8, 1.35), g.uniform(0, 6.28), 0))
        D.merged("ga_hedges", D.rock_mesh(random.Random(3), m["ga_hedge"], 0.75) if False else self._bush(m), sp).parent = e
        rr = random.Random(9)
        tm = [MC.bare_tree(dict(mbark=m["ga_bark"]), 6.5 + i, 3 + i) for i in range(3)]
        for i in range(46):
            for _ in range(20):
                x, y = rr.uniform(-120, 120), rr.uniform(20, 390)
                if abs(x - float(rx(y))) > 9:
                    break
            t = bpy.data.objects.new("ga_tree", tm[i % 3])
            bpy.context.scene.collection.objects.link(t)
            t.parent, t.location, t.rotation_euler, t.scale = e, (x, y, hz1(x, y) - 0.1), (0, 0, rr.uniform(0, 6)), (rr.uniform(0.8, 1.3),) * 3
        for x, y in ((-7.5, 15.0), (16.5, 13.0), (-9.0, -9.0), (6.5, -112.0), (-12.5, -108.0), (9.5, -131.0)):
            t = bpy.data.objects.new("ga_tree", tm[int(abs(x)) % 3])
            bpy.context.scene.collection.objects.link(t)
            t.parent, t.location, t.rotation_euler = e, (x, y, hz1(x, y) - 0.1), (0, 0, x)
        for x, y, a in ((-62, 150, 0.4), (48, 196, -0.3), (-30, 262, 0.2), (88, 120, 0.8), (-96, 330, 0.1), (60, 356, -0.5)):
            DR.cottage(dict(m, dr_hwall=m["ga_wall"], dr_hroof=m["ga_roof"], dr_win=m["ga_dark"], dr_dark=m["ga_dark"]), e, x, y, hz1(x, y) - 0.4, a, 1.1)
        self.gr = {}
        r = np.random.default_rng(6)
        for k, (y0, y1, n) in dict(home=(-13, 19, 190000), girl=(-136, -110, 150000)).items():
            L = []
            yy, dd = r.uniform(y0, y1, n), 1.15 + r.exponential(2.4, n)
            P_ = np.column_stack([rx(yy) + dd * r.choice((-1, 1), n), yy])
            q = np.abs(P_[:, 0] - rx(P_[:, 1]))
            ok = (q > 1.18 + 0.35 * r.random(n)) & (P_[:, 0] > -10) & (P_[:, 0] < 14)
            ok &= ~((np.abs(P_[:, 0] - HOME.x) < 2.5) & (np.abs(P_[:, 1] - HOME.y) < 3.7)) & ~((np.abs(P_[:, 0] - GIRL.x) < 2.2) & (np.abs(P_[:, 1] - GIRL.y) < 2.2))
            ok &= ~((np.abs(P_[:, 1] - 5.0) < 0.42 + 0.15 * r.random(n)) & (P_[:, 0] > 1) & (P_[:, 0] < 7)) & ~((np.abs(P_[:, 1] + 122.9) < 0.4) & (P_[:, 0] < -1) & (P_[:, 0] > -4.9))
            P_ = P_[ok]
            for i, (lo, hi, tn, wd) in enumerate(((0.035, 0.085, (0.215, 0.275, 0.130), 1.7), (0.045, 0.120, (0.165, 0.235, 0.105), 1.6), (0.06, 0.17, (0.300, 0.300, 0.180), 1.3))):
                o = DR.blades(f"ga_gr{k}", m["ga_blade"], P_[i::3], r, lo, hi, tn, wd, hz)
                o.parent = e
                L.append(o)
            self.gr[k] = L
        # ours: a fence, a letter box
        self.home = H.empty("ga_homer", e)
        for y in np.arange(-7.0, 15.1, 1.6):
            if abs(y - 5.0) > 0.9:
                bx("ga_fp", (3.05, y, hz1(3.05, y) + 0.42), (0.09, 0.09, 0.98), m["ga_post"], self.home, 0.012)
        for z in (0.36, 0.72):
            for y0, y1 in ((-7.0, 4.2), (5.8, 15.0)):
                E.tubes("ga_fr", [[(3.05, y, hz1(3.05, y) + z) for y in np.linspace(y0, y1, 24)]], 0.028, m["ga_post"], self.home, 8)
        b = self.box = H.empty("ga_box", self.home, (2.30, 6.55, hz1(2.30, 6.55)))
        bx("ga_bp", (0, 0, 0.50), (0.085, 0.085, 1.10), m["ga_post"], b, 0.01)
        rows = [[(0.095 * C(a), y, 1.12 + (0.095 * S(a) if S(a) > 0 else max(-0.075, 0.30 * S(a)))) for a in [2 * PI * i / 40 for i in range(40)]] for y in (-0.21, -0.205, 0.205, 0.21)]
        o = D.loft("ga_bb", rows, m["ga_door"], b)
        o.rotation_euler = (0, 0, 0)
        bx("ga_bf", (0.104, 0.07, 1.27), (0.010, 0.022, 0.20), m["ga_scarf"], b, 0.002)
        House(m, self.home, HOME, "home")
        self.girl = H.empty("ga_girlr", e)
        self.tall = Tall(m, self.girl)
        self.v = {}
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.hobs, self.gobs = [o for o in fam(self.home) if o.type != "EMPTY"], [o for o in fam(self.girl) if o.type != "EMPTY"]
        sub = {o.name for o in self.hobs + self.gobs + self.gr["home"] + self.gr["girl"]}
        self.base = [o for o in self.obs if o.name not in sub]

    def _bush(self, m):
        me = D.rock_mesh(random.Random(3), m["ga_hedge"], 0.55)
        if len(me.vertices) > 700:
            import haricot as HC
            me = HC.pebble(3, m["ga_hedge"], sub=2)
            v = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            v = v / np.abs(v).max() * np.array((0.80, 0.80, 0.70))
            me.vertices.foreach_set("co", v.astype(np.float32).ravel()), me.update()
        return me

    def set(self, on=False, near="home"):
        want = dict(base=on, home=on and near == "home", girl=on and near == "girl")
        for k, L in (("base", self.base), ("home", self.hobs + self.gr["home"]), ("girl", self.gobs + self.gr["girl"])):
            if self.v.get(k) != want[k]:
                show(L, want[k])
                self.v[k] = want[k]


def House(m, par, at, nm):
    """Ours: grey-blue boards, a white porch, slate. The front looks to the road (-X)."""
    e = H.empty("ga_house", par, at)
    e.rotation_euler = (0, 0, -G2)                              # its own front is -Y
    w, d, h = 6.6, 4.4, 2.85
    for i in range(int(h / 0.17)):                              # boards, one over the other
        z = 0.12 + 0.17 * i
        bx("ga_hb", (0, 0, z), (w, d, 0.168), m["ga_wall"], e, 0.0).scale = (1.0 + 0.0022 * (i % 2), 1.0 + 0.003 * (i % 2), 1)
    E.solid("ga_hr", [(-w / 2 - 0.35, -d / 2 - 0.45, h - 0.10), (w / 2 + 0.35, -d / 2 - 0.45, h - 0.10), (w / 2 + 0.35, d / 2 + 0.45, h - 0.10), (-w / 2 - 0.35, d / 2 + 0.45, h - 0.10), (-w / 2 - 0.35, 0, h + 2.25), (w / 2 + 0.35, 0, h + 2.25)],
            [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], m["ga_roof"], e, False)
    for s in (-1, 1):
        x = s * (w / 2 + 0.355)
        E.solid("ga_hg", [(x, -d / 2 - 0.02, h - 0.1), (x, d / 2 + 0.02, h - 0.1), (x, 0, h + 1.98)], [(0, 1, 2)], m["ga_wall"], e, False)
        for q in (-1, 1):
            E.tubes("ga_hv", [[(x, q * (d / 2 + 0.45), h - 0.08), (x, 0, h + 2.27)]], 0.055, m["ga_trim"], e, 6)
    for x, ww, hh, z in ((-2.1, 1.0, 1.15, 1.55), (2.1, 1.0, 1.15, 1.55)):
        bx("ga_hw", (x, -d / 2 - 0.020, z), (ww, 0.03, hh), m["ga_glass"], e, 0.0)
        for q in ((x, z + hh / 2 + 0.05, ww + 0.22, 0.10), (x, z - hh / 2 - 0.05, ww + 0.22, 0.10), (x, z, ww, 0.045)):
            bx("ga_ht", (q[0], -d / 2 - 0.050, q[1]), (q[2], 0.07, q[3]), m["ga_trim"], e, 0.006)
        for s in (-1, 0, 1):
            bx("ga_ht", (x + s * (ww / 2 + 0.045 * abs(s)), -d / 2 - 0.047, z), (0.10 if s else 0.045, 0.066, hh + 0.05), m["ga_trim"], e, 0.006)
    bx("ga_hd", (0, -d / 2 - 0.03, 1.06), (0.98, 0.05, 2.06), m["ga_door"], e, 0.008)
    for q in ((-0.55, 1.08, 0.11, 2.16), (0.55, 1.08, 0.11, 2.16), (0, 2.17, 1.22, 0.12)):
        bx("ga_ht", (q[0], -d / 2 - 0.055, q[1]), (q[2], 0.08, q[3]), m["ga_trim"], e, 0.006)
    SA.BY_ball("ga_hk", 0.032, m["ga_steel"], e, 18, 12).location = (0.38, -d / 2 - 0.085, 1.02)
    for i in range(2):
        bx("ga_hs", (0, -d / 2 - 0.35 - 0.28 * i, 0.10 - 0.09 * i), (1.6, 0.42, 0.17), m["ga_post"], e, 0.012)
    bx("ga_hc", (2.2, 0.6, h + 2.2), (0.55, 0.55, 1.5), m["ga_wallg"], e, 0.0)
    return e


class Tall:
    """The house she lives in: narrow, grey, two floors, and one window with somebody in it. The front looks to the road (+X). Behind the glass there is a real room."""
    W, H_, WW, WH = 3.4, 6.4, 1.06, 1.34

    def __init__(self, m, par):
        e = self.e = H.empty("ga_tall", par, GIRL)
        x1, w, h, zc = 1.55, self.W, self.H_, WINZ + self.WH / 2
        y0, y1 = -self.WW / 2, self.WW / 2
        z0, z1 = WINZ, WINZ + self.WH
        for a, b, c, d in ((-w / 2, w / 2, 0, z0), (-w / 2, w / 2, z1, h), (-w / 2, y0, z0, z1), (y1, w / 2, z0, z1)):    # the front, round the window
            n = max(1, int(round((d - c) / 0.19)))
            for i in range(n):
                q = (d - c) / n
                bx("ga_tb", (x1 - 0.09 + 0.004 * (i % 2), (a + b) / 2, c + q * (i + 0.5)), (0.18, b - a, q - 0.004), m["ga_wallg"], e, 0.0)
        for y in (-w / 2 + 0.09, w / 2 - 0.09):
            bx("ga_ts", (-0.09, y, h / 2), (2.92, 0.18, h), m["ga_wallg"], e, 0.0)
        bx("ga_tk", (-1.55, 0, h / 2), (0.18, w, h), m["ga_wallg"], e, 0.0)
        E.solid("ga_tr", [(-1.95, -w / 2 - 0.35, h), (1.95, -w / 2 - 0.35, h), (1.95, w / 2 + 0.35, h), (-1.95, w / 2 + 0.35, h), (-1.95, 0, h + 2.7), (1.95, 0, h + 2.7)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 3, 2, 1), (0, 4, 3), (1, 2, 5)], m["ga_roof"], e, False)
        E.solid("ga_tg", [(1.56, -w / 2, h - 0.01), (1.56, w / 2, h - 0.01), (1.56, 0, h + 2.42)], [(0, 1, 2)], m["ga_wallg"], e, False)
        t, X = 0.10, x1 + 0.03
        for q in ((0, z1 + t / 2, self.WW + 0.36, t * 1.2), (0, z0 - t / 2, self.WW + 0.42, t)):
            bx("ga_tw", (X + 0.03 * (q[1] < zc), q[0], q[1]), (0.13 + 0.10 * (q[1] < zc), q[2], q[3]), m["ga_trim"], e, 0.006)
        for s in (-1, 1):
            bx("ga_tw", (X, s * (self.WW / 2 + t / 2), zc), (0.11, t, self.WH), m["ga_trim"], e, 0.006)
            bx("ga_sh", (x1 + 0.035, s * (self.WW / 2 + t + 0.30), zc), (0.05, 0.50, self.WH + 0.06), m["ga_door"], e, 0.008)
            for i in range(11):
                bx("ga_sl", (x1 + 0.066, s * (self.WW / 2 + t + 0.30), z0 + 0.10 + 0.115 * i), (0.022, 0.38, 0.075), m["ga_door"], e, 0.004).rotation_euler = (0, 0.45, 0)
        # downstairs: a door and a dark window
        bx("ga_td", (x1 + 0.02, -0.90, 1.05), (0.05, 0.92, 2.05), m["ga_door"], e, 0.008)
        for q in ((-1.42, 1.07, 0.10, 2.14), (-0.38, 1.07, 0.10, 2.14), (-0.90, 2.16, 1.14, 0.11)):
            bx("ga_tw", (X, q[0], q[1]), (0.10, q[2], q[3]), m["ga_trim"], e, 0.006)
        bx("ga_tn", (x1 + 0.015, 0.80, 1.50), (0.03, 0.80, 1.05), m["ga_dark"], e, 0.0)
        for q in ((0.80, 2.07, 1.0, 0.09), (0.80, 0.93, 1.0, 0.09), (0.35, 1.5, 0.09, 1.2), (1.25, 1.5, 0.09, 1.2), (0.80, 1.5, 0.80, 0.04)):
            bx("ga_tw", (X, q[0], q[1]), (0.09, q[2], q[3]), m["ga_trim"], e, 0.006)
        # her room
        r0, zf = -1.40, 2.72
        self.floor = zf
        bx("ga_rf", (0.0, 0, zf - 0.05), (2.8, w - 0.36, 0.10), m["ga_board"], e, 0.0)
        for q in (((r0, 0, zf + 1.45), (0.02, w - 0.36, 2.9)), ((0, -w / 2 + 0.19, zf + 1.45), (2.86, 0.02, 2.9)), ((0, w / 2 - 0.19, zf + 1.45), (2.86, 0.02, 2.9)), ((0, 0, zf + 2.86), (2.86, w - 0.36, 0.02))):
            bx("ga_rw", *q, m["ga_paper"], e, 0.0)
        for a, b, c, d in ((-w / 2 + 0.19, w / 2 - 0.19, zf, z0), (-w / 2 + 0.19, w / 2 - 0.19, z1, zf + 2.86), (-w / 2 + 0.19, y0, z0, z1), (y1, w / 2 - 0.19, z0, z1)):
            bx("ga_rw", (x1 - 0.19, (a + b) / 2, (c + d) / 2), (0.02, b - a, d - c), m["ga_paper"], e, 0.0)
        for s in (-1, 1):                                       # curtains
            rows = []
            for z in np.linspace(z1 + 0.16, z0 - 0.42, 20):
                pin = 0.55 + 0.45 * min(1.0, abs(z - (z0 + 0.42)) / 0.5) ** 0.8
                row = []
                for i in range(40):
                    u = i / 39
                    row.append((x1 - 0.255 + 0.020 * S(u * 26) * pin, s * (self.WW / 2 + 0.24 - 0.40 * pin * u), z))
                rows.append(row)
            D.loft("ga_cur", rows, m["ga_curt"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
        E.tubes("ga_rod", [[(x1 - 0.255, -0.95, z1 + 0.18), (x1 - 0.255, 0.95, z1 + 0.18)]], 0.011, m["ga_steel"], e, 8)
        self.at = GIRL + V3((x1 - 0.52, 0, zf))                 # where she stands


# ---------------------------------------------------------------- a sparrow
class Sparrow:
    """Somebody who wants nothing. set(M (its feet), flap or None, yaw). Built five times as big, so the down has the right size."""

    def __init__(self, m):
        e = self.e = H.empty("ga_spr")
        g = self.g = H.empty("ga_spg", e)
        g.scale = (0.2, 0.2, 0.2)
        fur = GN.furmat("ga_down", 0.15)
        BACK, NAPE, CROWN, CHEEK, BIB, BELLY, STREAK = (np.array(q) for q in ((0.170, 0.098, 0.060), (0.215, 0.098, 0.056), (0.165, 0.150, 0.142), (0.430, 0.400, 0.375), (0.022, 0.019, 0.018), (0.370, 0.340, 0.320), (0.035, 0.026, 0.022)))
        z3 = lambda x, y, z: np.array((x, y, z), float)          # noqa: E731

        def tb(P, N):
            up = sm((N[:, 2] + 0.05 + 0.6 * (P[:, 1] > 0) * 0.3) / 0.35)
            c = GN.mix(np.ones((len(P), 1)) * BELLY, np.ones((len(P), 1)) * BACK, up)
            c = GN.mix(c, np.ones((len(P), 1)) * STREAK, up * (np.sin(P[:, 0] * 115) > 0.35))
            return GN.mix(c, np.ones((len(P), 1)) * BIB, sm((0.055 - np.abs(P[:, 0])) / 0.02) * sm((-P[:, 1] - 0.10) / 0.03) * sm((P[:, 2] - 0.215) / 0.03))

        def th(P, N):
            c = np.ones((len(P), 1)) * CHEEK
            c = GN.mix(c, np.ones((len(P), 1)) * NAPE, sm((P[:, 2] - 0.012) / 0.02) * sm((np.abs(P[:, 0]) + 0.6 * P[:, 1] - 0.020) / 0.03))
            c = GN.mix(c, np.ones((len(P), 1)) * CROWN, sm((P[:, 2] - 0.052) / 0.018))
            return GN.mix(c, np.ones((len(P), 1)) * BIB, sm((0.040 - np.abs(P[:, 0])) / 0.015) * sm((-P[:, 1] - 0.040) / 0.02) * sm((-0.012 - P[:, 2]) / 0.015))
        body = [((0, -0.050, 0.205), (0.122, 0.118, 0.130)), ((0, 0.045, 0.172), (0.126, 0.160, 0.118)), ((0, 0.165, 0.150), (0.072, 0.095, 0.060))]
        MC.put("ga_sb", GN.pelt("ga_sb", body, 15000, fur, lambda P, N: 0.046, lambda P, N: z3(0, 1.0, -0.35), tb, 3, 0.22, 0.75, 0.0026), None, g)
        h = self.h = H.empty("ga_shd", g, (0, -0.112, 0.335))
        MC.put("ga_sh_", GN.pelt("ga_sh_", [((0, 0, 0), (0.088, 0.094, 0.084)), ((0, 0.050, -0.045), (0.080, 0.075, 0.075))], 8000, fur, lambda P, N: 0.026, lambda P, N: z3(0, 1.0, -0.25), th, 4, 0.20, 0.75, 0.0019), None, h)
        for up in (1, -1):
            D.loft("ga_sbk", [[(C(a) * 0.029 * (1 - u) ** 0.8, -0.072 - 0.082 * u, (S(a) * 0.030 * (1 - u) ** 0.8 if S(a) * up > 0 else 0) - 0.006 - 0.004 * u + 0.0012 * up) for a in [2 * PI * i / 20 for i in range(20)]] for u in np.linspace(0, 0.97, 10)], m["ga_dark"], h)
        for s in (-1, 1):
            q = SA.BY_ball("ga_sey", 0.0165, m["ga_eye"], h, 20, 14)
            q.location = (s * 0.0790, -0.040, 0.016)
            SA.BY_ball("ga_seg", 0.0036, m["ga_spark"], h, 10, 8).location = (s * 0.0905, -0.0485, 0.0245)
            L = [[(s * 0.050, 0.010, 0.085), (s * 0.052, 0.002, 0.045), (s * 0.054, -0.012, 0.008)]]
            L += [[(s * 0.054, -0.012, 0.008), (s * (0.054 + 0.050 * S(a)), -0.012 - 0.050 * C(a), 0.006), (s * (0.054 + 0.078 * S(a)), -0.012 - 0.078 * C(a), 0.003)] for a in (-0.45, 0.0, 0.45, PI)]
            for q_ in L:
                E.tubes("ga_sl_", [q_], 0.0055, m["ga_dark"], g, 8)
        tone = GN.tonemat("ga_quill", 0.72, 0.18)

        def vane(nm, rows, cols, par):
            """A sheet of rows of points, coloured point by point."""
            V_, C_, w = [q for r_ in rows for q in r_], [q for r_ in cols for q in r_], len(rows[0])
            F = np.array([(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(len(rows) - 1) for j in range(w - 1)])
            o = MC.put(nm, GN.tonemesh(nm, np.array(V_, float), F, np.array(C_, float), tone), None, par)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
            return o

        def ink(k, edge):
            """Feather after feather: dark in the middle, a pale edge."""
            q = (k * 7) % 1.0
            return tuple(STREAK * (1 - edge) + (BACK * 1.25 if q < 0.72 else CHEEK * 0.75) * edge) if q > 0.22 else tuple(STREAK)
        for i in range(5):                                      # the tail
            a = (i - 2) * 0.085
            rows = [[(x * (0.018 + 0.010 * u) + S(a) * 0.30 * u, 0.215 + 0.285 * u * C(a), 0.150 - 0.075 * u + 0.004 * (i % 2) - 0.002 * abs(x)) for x in np.linspace(-1, 1, 7)] for u in np.linspace(0, 1, 9)]
            vane("ga_st", rows, [[tuple(STREAK * 1.6 if abs(x) < 0.75 else BACK) for x in np.linspace(-1, 1, 7)] for u in range(9)], g)
        self.w, self.f = [], []
        for s in (-1, 1):
            q = H.empty("ga_sw", g, (s * 0.085, -0.045, 0.262))
            n_ = 43
            rows = [[(s * 0.40 * u, -0.030 - 0.045 * S(PI * u) + (0.185 - 0.115 * u) * v + 0.120 * u * u, 0.018 * S(PI * v) - 0.02 * u * u) for v in np.linspace(0, 1, n_)] for u in np.linspace(0, 1, 18)]
            vane("ga_swm", rows, [[ink(v, 1.0 if v < 0.40 else 0.6) for v in np.linspace(0, 1, n_)] for u in range(18)], q)
            self.w.append(q)
            y_ = np.linspace(0, 1, 26)
            hw = np.interp(y_, (0, 0.12, 0.35, 0.65, 0.9, 1.0), (0.030, 0.062, 0.074, 0.055, 0.026, 0.006))
            rows = []
            for u, w_ in zip(y_, hw):
                yy = -0.110 + 0.400 * u
                zc = 0.232 - 0.085 * u
                bw = float(np.interp(yy, (-0.16, -0.10, 0.0, 0.10, 0.18, 0.26, 0.30), (0.085, 0.130, 0.146, 0.138, 0.110, 0.078, 0.066)))
                rows.append([(s * (bw * math.sqrt(max(0.05, 1 - (1.5 * (v * w_ + 0.02)) ** 2 / 0.0165 * 0.22)) - 0.012 * v * v), yy, zc + v * w_) for v in np.linspace(-1, 1, n_)])
            bar = lambda u, v: tuple(CHEEK * 0.95) if abs(u - 0.30 - 0.06 * v) < 0.022 else ink((v + 1) / 2 + 0.05 * u, 1.0)    # noqa: E731
            self.f.append(vane("ga_swf", rows, [[bar(u, v) for v in np.linspace(-1, 1, n_)] for u in y_], g))
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None, flap=None, yaw=0.0):
        self.e.matrix_world = FAR if M is None else M
        self.h.rotation_euler = (0, 0, yaw)
        for s, q in zip((-1, 1), self.w):
            q.rotation_euler = (0, -s * (0.15 + 0.85 * S(flap)), 0) if flap is not None else (0, 0, 0)
            q.scale = (1, 1, 1) if flap is not None else (1e-4, 1e-4, 1e-4)
        for q in self.f:
            q.scale = (1, 1, 1) if flap is None else (1e-4, 1e-4, 1e-4)


# ---------------------------------------------------------------- the people
SKINS = dict(post96_skin=(0.470, 0.280, 0.200), gp1_skin=(0.560, 0.360, 0.265), gp2_skin=(0.200, 0.118, 0.080), gp3_skin=(0.420, 0.262, 0.180), gp5_skin=(0.540, 0.345, 0.255), gp6_skin=(0.330, 0.200, 0.135))
W0 = (((0.050, -0.055, -0.050), (0.0060, -0.0030, 0.0), 0.034), ((-0.050, -0.055, -0.050), (-0.0060, -0.0030, 0.0), 0.034), ((0.0, -0.105, -0.020), (0, 0.004, 0.001), 0.018))
W1 = (((0.050, -0.055, -0.050), (-0.0030, 0.0030, 0.0), 0.034), ((-0.050, -0.055, -0.050), (0.0030, 0.0030, 0.0), 0.034), ((0.0, -0.105, -0.020), (0, 0.004, 0.001), 0.018))
LONG = 0.96                                                     # metres for two steps: the whole line keeps time


def _slip(p, m, key="ga_slip"):
    """Slippers on a grown-up, or on a child whose boots were cut low."""
    for o in {q.name: q for q in _objs(p)}.values():
        if o.name.startswith(("l_boot",)):
            o.data.materials[0] = m[p.cloth]
        elif o.name.startswith(("l_foot", "l_sole")):
            o.data.materials[0] = m[key]


def _objs(p):
    import belfry as BF
    return BF.objs_(p)


def _shut(p, m, key):
    """Gathers the ends of the sleeves round the wrists, so that nobody looks into a dark pipe."""
    for q, (_, fore) in enumerate(p.g.arms):
        lathe(f"ga_shut{q}", [(0.0425, -0.2350), (0.0405, -0.2385), (0.0330, -0.2400), (0.0225, -0.2375), (0.0150, -0.2340)], m[key], fore, (0, 0, 0), 28, False)
    return p


def man_(m, nm, k, cloth, hair, warp, seed, low=0.0, sculpt="deacon", cut=(1, 8000, 0.05)):
    """A man in flannel pajamas and slippers."""
    p = BA.man(m, nm, k, SKINS.get(nm + "_skin", (0.560, 0.360, 0.265)), cloth, cloth, hair, sculpt, warp, seed)
    p.cloth = cloth
    BA.nohat(p), TG.manhair(p, m, hair, seed, *cut)
    for q in [o.name for o in fam(p.g.root) if o.name.startswith(("l_flap",))]:
        bpy.data.objects.remove(bpy.data.objects[q])
    for o in p.objs():
        if o.name.startswith("l_collar"):
            o.data.materials[0] = m["ga_pip"]
    _slip(p, m)
    return _shut(p, m, cloth)


def woman_(m, cloth, hair, skin=""):
    p = TG._mama(dict(m, ti_sk=m["bz_sk" + skin], ti_hd=m["bz_hd" + skin], ti_nl=m["bz_nl" + (skin if skin == "2" else "")], fu_jeand=m[cloth]), cloth, hair)
    p.cloth = cloth
    _slip(p, m)
    return _shut(p, m, cloth)


def post_(m):
    import rime as RI
    p = RI.post_(dict(m, ri_navy=m["ga_post0"], ri_navyd=m["ga_post1"], ri_brass=m["ga_steel"], ri_leath=m["ga_bag"]))
    p.cloth = "ga_post1"
    return _shut(p, m, "ga_post0")


def swim_(m, nm, k, warp, seed):
    """One of the swim team: a long parka down to the shins, a rubber cap, goggles pushed up."""
    import askew as AK
    p = BA.man(m, nm, k, SKINS[nm + "_skin"], "ga_swim", "ga_swim", "bz_hair2", "deacon", warp, seed)
    p.cloth = "ga_swim"
    BA.nohat(p)
    for q in [o.name for o in p.h.hair] if isinstance(p.h.hair, list) else []:
        if q in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[q])
    p.h.hair = []
    AK._long(p, dict(m, ak_btn=m["ga_swimd"]), "ga_swim", "ga_swimd", 1.335, 0.33)
    n = 40
    a = np.linspace(0, 2 * PI, n, endpoint=False)
    rows = []                                                   # the cap lies on the skull
    for e_ in np.linspace(-0.04, PI / 2 - 0.03, 16):
        L = []
        for q in a:
            d = V3((C(e_) * C(q), C(e_) * S(q), S(e_)))
            o = V3((0, 0.012, 0.040))
            hit = p.h.tree.ray_cast(o + d * 0.4, -d)[0]
            r = ((hit - o).length if hit is not None else 0.10) + 0.0045
            L.append(tuple(o + d * r))
        rows.append(L)
    c = D.loft("ga_cap", rows, m["ga_cap"], p.h.head, cap=True)
    c.rotation_euler = (0.0, 0, 0)
    for s in (-1, 1):
        d = V3((s * 0.036, -0.090, 0.052))
        hit = p.h.tree.ray_cast(V3((d.x, -0.4, d.z)), V3((0, 1, 0)))[0]
        y = (hit.y if hit is not None else -0.09) - 0.012
        g_ = H.empty("ga_go", p.h.head, (d.x, y, d.z))
        g_.rotation_euler = (-0.30, 0, s * 0.42)
        q = SA.BY_ball("ga_gl", 0.020, m["ga_gog"], g_, 24, 14)
        q.scale = (1.10, 0.42, 0.78)
        SA.BY_ring("ga_gr", 0.0205, 0.0042, m["ga_gogr"], g_, 30, 8).scale = (1.08, 1, 0.80)
    L = []
    for q in np.linspace(-PI / 2 + 0.62, 1.5 * PI - 0.62, 40):  # the strap
        d = V3((C(q), S(q), 0))
        o = V3((0, 0.012, 0.056))
        hit = p.h.tree.ray_cast(o + d * 0.4, -d)[0]
        L.append(tuple(o + d * (((hit - o).length if hit is not None else 0.10) + 0.0080)))
    E.tubes("ga_gs", [L], 0.0034, m["ga_gogr"], p.h.head, 8)
    for o in p.objs():
        if o.name.startswith("l_collar"):
            o.data.materials[0] = m["ga_swimd"]
        elif o.name.startswith(("l_foot", "l_sole")):
            o.data.materials[0] = m["ga_swimd"]
        elif o.name.startswith("l_boot"):
            o.data.materials[0] = m["ga_swim"]
    return _shut(p, m, "ga_swim")


# who stands in the line, and what the hand is doing that is free
WHO = ("post", "swimA", "swimB", "swimC", "lady", "old", "brush", "mug")
LAUGH1, LAUGH2, SITS, FREE, HOLDS = 8, 9, 10, 11, 12


def folk_(m, i):
    if i == 0:
        return post_(m)
    if i in (1, 2, 3):
        return swim_(m, f"gp{i}", (0, 0.98, 0.93, 1.02)[i], (None, W0, W1, W1)[i], 40 + i)
    if i == 4:
        return woman_(m, "ga_p3", "bz_hair2", "2")
    if i == 5:
        p = man_(m, "gp5", 0.97, "ga_p4", "bz_grey", W1, 5, sculpt="gramps", cut=(1, 4600, 0.30))
        rr = []                                                 # his sleeping mask, pushed up
        for q in np.linspace(0, 2 * PI, 40, endpoint=False):
            d = V3((C(q), S(q), 0.18 * -S(q)))
            hit = p.h.tree.ray_cast(V3((0, 0.01, 0.052)) + d * 0.4, -d)[0]
            rr.append((d, (hit - V3((0, 0.01, 0.052))).length if hit is not None else 0.10))
        D.loft("ga_mask", [[tuple(V3((0, 0.01, 0.052 + z)) + d * (r + 0.004 + g_)) for d, r in rr] for z, g_ in ((-0.014, 0.0), (-0.012, 0.006), (0.012, 0.006), (0.014, 0.0))], m["ga_p6"], p.h.head, cap=False)
        return p
    if i == 6:
        return man_(m, "gp6", 1.02, "ga_p5", "bz_hair2", W0, 9)
    return woman_(m, "ga_p6", "bz_hair")


def pose_(p, i, q, M=None, ph=0.0, hands=None, curls=None, more=None, **face):
    """Somebody of the line in attitude q (0-7 walking, or q None with ph metres walked), standing at M, looking to -Y. Also for Mom and Dad (i = "both" / "one")."""
    k, M = p.k, M or Matrix.Identity(4)
    R = M.to_3x3()
    G = lambda w, f, n: B.grip(M @ (V3(w) * k), R @ V3(f).normalized(), R @ V3(n).normalized())     # noqa: E731
    f = dict(lids=0.92, smile=0.10, jaw=0.0, gaze=(0.0, -0.1), nod=0.10, yaw=0.0)
    kw = dict(hands=(None, None), hint=(0.75, 0.30, -0.55), lean=0.05, drop=0.0)
    kw["feet"] = ((-0.090, 0.01, 0, 0), (0.090, -0.02, 0, 0))
    rest = ((0.16, 0.18, 0.22, 0.30), 0.30)
    cu = [rest, rest]
    fwd = lambda s: G((s * 0.150, -0.455, 1.335), (-s * 0.06, -0.90, -0.42), (-s * 0.10, 0.42, -0.90))    # noqa: E731
    P = M
    both = i in (1, 2, 3, 4, "both")
    side = 0 if i in (0, 5, 7, "one") else 1                    # the hand that holds on
    if q is None or q < 8:
        w = BT.stride(LONG * q / 8 if q is not None else ph, k, LONG)
        kw.update(drop=w["drop"], lean=0.08, twist=w["twist"] * 0.5, feet=w["feet"])
        h = [fwd(-1) if both or side == 0 else w["hands"][0], fwd(1) if both or side == 1 else w["hands"][1]]
        if i in (0, 7):                                         # letters, a mug
            h[1] = G((0.190, -0.300, 1.060), (-0.35, -0.90, 0.10), (-0.92, 0.30, 0.05))
            cu[1] = ((0.95, 1.0, 1.05, 1.1), 0.7)
        if i == 6:                                              # a toothbrush
            h[0] = G((-0.200, -0.265, 1.345), (0.62, -0.28, 0.52), (0.40, 0.90, -0.05))
            cu[0] = ((1.25, 1.30, 1.35, 1.40), 0.8)
        kw["hands"] = tuple(h)
    elif q == LAUGH1:
        kw["lean"], kw["drop"], f["nod"], f["lids"], f["smile"], f["jaw"] = 0.42, 0.05, 0.10, 0.18, 0.85, 0.75
        kw["hands"] = tuple(G((s * 0.165, -0.205, 1.000 + 0.035 * s), (-s * 0.93, -0.15, -0.05), (0.0, 0.98, 0.10)) for s in (-1, 1))
        kw["hint"] = (0.90, 0.20, -0.35)
    elif q == LAUGH2:
        kw["lean"], f["nod"], f["lids"], f["smile"], f["jaw"] = -0.14, -0.38, 0.12, 0.85, 0.90
        kw["hands"] = tuple(G((s * 0.400, -0.190, 1.080), (s * 0.70, -0.60, 0.25), (s * 0.05, 0.30, 0.95)) for s in (-1, 1))
        kw["hint"] = (0.80, 0.40, -0.45)
        kw["feet"] = ((-0.120, 0.06, 0, 0), (0.120, -0.05, 0, 0))
    elif q == SITS:
        fl = 0.780
        P = M @ tr((0, 0, -fl * k))
        kw["lean"], f["nod"], f["lids"], f["smile"], f["jaw"] = -0.16, -0.12, 0.20, 0.85, 0.62
        kw["feet"] = ((-0.140, -0.680, fl + 0.020, 0.25), (0.150, -0.600, fl + 0.020, 0.25))
        kw["hands"] = tuple(G((s * 0.300, 0.240, 0.120), (s * 0.35, 0.80, -0.42), (0.0, -0.42, -0.90)) for s in (-1, 1))
        kw["hint"] = (0.70, 0.65, 0.10)
        cu = [((0.12, 0.12, 0.15, 0.20), 0.1)] * 2
    elif q == HOLDS:                                            # laughs, and still holds on
        kw["lean"], f["nod"], f["lids"], f["smile"], f["jaw"] = -0.05, -0.26, 0.15, 0.85, 0.85
        h = [fwd(-1) if both or side == 0 else None, fwd(1) if both or side == 1 else None]
        if h[0] is None or h[1] is None:
            j = 0 if h[0] is None else 1
            h[j] = G(((-1, 1)[j] * 0.120, -0.215, 1.020), ((1, -1)[j] * 0.93, -0.15, -0.05), (0.0, 0.98, 0.10))
        kw["hands"] = tuple(h)
        kw["feet"] = ((-0.120, 0.04, 0, 0), (0.120, -0.03, 0, 0))
    elif q == FREE:
        f["nod"], f["smile"], f["lids"], f["gaze"] = 0.30, 0.45, 1.0, (0.0, -0.3)
        kw["hands"] = tuple(G((s * 0.180, -0.340, 1.060), (-s * 0.10, -0.92, 0.30), (-s * 0.05, 0.25, 0.96)) for s in (-1, 1))
    f.update({a: b for a, b in face.items() if a in ("lids", "smile", "jaw", "gaze", "nod", "yaw", "tilt")})
    if hands:
        kw["hands"] = tuple(a if b is None else b for a, b in zip(kw["hands"], hands))
    kw.update(more or {})
    for h, (a, b) in zip(p.g.hands, curls or cu):
        h.set(a, b)
    if hasattr(p, "hat"):
        p.pose(P, dict({a: b for a, b in f.items() if a not in ("yaw", "nod", "tilt")}, yaw=f["yaw"], nod=f["nod"]), True if i == 0 else None, **kw)
    else:
        p.pose(P, f, **kw)
    if hasattr(p.g, "_tail") and i in (1, 2, 3):
        BL_tail(p.g)
    return P


def BL_tail(g):
    import belle as BL
    BL.Gent.tail(g)


def _extra(m, i, p):
    """What they still hold: letters, a toothbrush, a mug. Returns (objects, which hand, offset)."""
    if i == 0:
        e = H.empty("ga_let")
        for j in range(5):
            o = bx("ga_l", (0.0, -0.006 + 0.0032 * j, 0.004 * j), (0.200, 0.0022, 0.112), m["ga_env"], e, 0.0)
            o.rotation_euler = (0, 0.05 * (j - 2), 0)
        return e, 1, tr((0.0, -0.040, 0.105)) @ rot(G2, 4, "Z")
    if i == 6:
        e = H.empty("ga_tb")
        E.tubes("ga_tbs", [[(0, 0, z) for z in np.linspace(-0.075, 0.075, 6)]], 0.0042, m["ga_pme"], e, 10)
        bx("ga_tbb", (0, -0.0085, 0.062), (0.0095, 0.012, 0.026), m["ga_env"], e, 0.001)
        return e, 0, tr((0.012, -0.036, 0.078)) @ rot(G2, 4, "Y")
    if i == 7:
        e = H.empty("ga_mu")
        lathe("ga_muo", [(0.0001, 0.0), (0.036, 0.0), (0.040, 0.004), (0.041, 0.086), (0.0395, 0.090), (0.0365, 0.086), (0.035, 0.006), (0.0001, 0.005)], m["ga_pip"], e, (0, 0, 0), 40, False)
        D.tube("ga_muh", D.bez([V3((0.038, 0, 0.074)), V3((0.075, 0, 0.082)), V3((0.080, 0, 0.022)), V3((0.038, 0, 0.018))], 18), 0.0055, m["ga_pip"], e)
        return e, 1, tr((-0.052, -0.052, 0.062)) @ rot(-G2, 4, "X") @ rot(-G2, 4, "Z") @ tr((0, 0, -0.045))
    return None


class Face:
    """A thinned face that still laughs: every point follows the three points of the full face it was nearest to."""

    def __init__(self, h, to=9000):
        from mathutils.kdtree import KDTree
        self.h, o = h, h.o
        A0 = self._read(h.me)
        kd = KDTree(len(A0))
        for i, q in enumerate(A0):
            kd.insert(q, i)
        kd.balance()
        o.modifiers.clear()
        o.data = h.me.copy()
        o.modifiers.new("d", "DECIMATE").ratio = min(1.0, to / len(A0))
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o.modifiers.clear()
        o.data = self.me = me
        T_ = self._read(me)
        self.i, w = np.zeros((len(T_), 3), int), np.zeros((len(T_), 3))
        for k, q in enumerate(T_):
            for j, (_, n_, d) in enumerate(kd.find_n(q, 3)):
                self.i[k, j], w[k, j] = n_, 1 / (d + 1e-5)
        self.w = (w / w.sum(1)[:, None])[:, :, None]
        self.off = T_ - (A0[self.i] * self.w).sum(1)

    @staticmethod
    def _read(me):
        a = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", a)
        return a.reshape(-1, 3)

    def follow(self):
        A = self._read(self.h.me)
        self.me.vertices.foreach_set("co", ((A[self.i] * self.w).sum(1) + self.off).astype(np.float32).ravel())
        self.me.update()


def crowdbake(m, who=range(8), to=FOLKF):
    """Offline (python3 gaggle.py, or gaggle.py 0,3,6 part.npz for some of them, then gaggle.py + part.npz ...): eight people in thirteen attitudes, into assets/horror/gaggle_folk.npz."""
    import fold as FO
    import belfry as BF
    out, names = {}, []
    for i in who:
        p, st = folk_(m, i), {}
        L = lambda: list({o.name: o for o in BF.objs_(p) if o.type in ("MESH", "CURVE")}.values())     # noqa: E731
        if i in (1, 2, 3):
            p.g._tail.name = "ga_handcoat"                      # so that nobody thins it out
        keep = p.h.o.name
        p.h.o.name = "ga_hd_face"                               # this one is thinned with care
        FO._light(p, BF)
        p.h.o.name = keep
        fc = Face(p.h)
        print("face", len(p.h.me.vertices), "->", len(fc.me.vertices), flush=True)
        if i in (1, 2, 3):
            v = np.empty(len(p.g._tail.data.vertices) * 3, np.float32)
            p.g._tail.data.vertices.foreach_get("co", v)
            assert len(v) == p.g._base.size, (len(v), p.g._base.size)
        ex = _extra(m, i, p)
        xo = [o for o in fam(ex[0]) if o.type != "EMPTY"] if ex else []
        for q in range(13):
            pose_(p, i, q)
            fc.follow()
            bpy.context.view_layer.update()
            if ex:
                ex[0].matrix_world = p.g.hands[ex[1]].root.matrix_world @ ex[2]
                bpy.context.view_layer.update()
            me = MC.bake(f"ga_f{i}{q}", L() + xo)
            a = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", a)
            lp, lt, mi, s_ = np.empty(len(me.loops), np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), bool)
            me.loops.foreach_get("vertex_index", lp), me.polygons.foreach_get("loop_total", lt), me.polygons.foreach_get("material_index", mi), me.polygons.foreach_get("use_smooth", s_)
            if q == 0:
                ms = [x.name.split(".")[0] for x in me.materials]
                names.extend(x for x in ms if x not in names)
                st["used"], st["lp"] = np.unique(lp), lp
                new = np.zeros(len(me.vertices), np.int32)
                new[st["used"]] = np.arange(len(st["used"]))
                out[f"{i}_l"], out[f"{i}_n"], out[f"{i}_s"] = new[lp].astype(np.uint16 if len(st["used"]) < 65536 else np.uint32), lt.astype(np.uint8), s_
                out[f"{i}_m"] = np.array([names.index(x) for x in ms], np.uint8)[mi]
            assert len(lp) == len(st["lp"]) and (lp == st["lp"]).all()
            a = np.round(a.reshape(-1, 3)[st["used"]] * 3000).astype(np.int16)
            out[f"{i}{q}_v"] = a if q == 0 else (a - st["first"]).astype(np.int16)
            if q == 0:
                st["first"] = a
            bpy.data.meshes.remove(me)
        print(i, WHO[i], len(st["used"]), flush=True)
        for nm in [o.name for o in L() + xo]:
            bpy.data.objects.remove(bpy.data.objects[nm])
    out["names"] = np.array(names)
    np.savez_compressed(to, **out)
    print("materials", names)


def merge_(parts):
    out, names = {}, []
    for f in parts:
        z = np.load(f)
        nm = [str(q) for q in z["names"]]
        names.extend(x for x in nm if x not in names)
        k_ = np.array([names.index(x) for x in nm], np.uint8)
        for k in z.files:
            if k != "names":
                out[k] = k_[z[k]] if k.endswith("_m") else z[k]
    out["names"] = np.array(names)
    np.savez_compressed(FOLKF, **out)
    print("materials", names)


class Folk:
    """The line behind Dad. set(metres walked, [(who, matrix, attitude or None (walks), how much of it 0..1[, what he comes from]), ...]). Everybody keeps time, so one mesh walks for all who look alike."""

    def __init__(self, m, n=1100, own=3):
        z = np.load(FOLKF)
        look_ = {q.name.split(".")[0]: q for q in bpy.data.materials}
        look_.update({q.name.split(".")[0]: q for q in m.values() if isinstance(q, bpy.types.Material)})
        if any(str(q) not in look_ and str(q) not in SKINS for q in z["names"]):
            import fuente as FU
            for q in FU.mats().values():
                if isinstance(q, bpy.types.Material):
                    look_.setdefault(q.name.split(".")[0], q)
        for q in z["names"]:
            if str(q) not in look_:
                look_[str(q)] = D.mat(str(q), SKINS[str(q)], 0.6)
        ms = [look_[str(q)] for q in z["names"]]
        self.V, self.me, self.walk, self.own = [], [], [], []
        for i in range(8):
            lp, lt, mi, s_ = z[f"{i}_l"].astype(np.int32), z[f"{i}_n"].astype(np.int32), z[f"{i}_m"].astype(np.int32), z[f"{i}_s"]
            V_ = [((z[f"{i}{q}_v"].astype(np.int32) + (z[f"{i}0_v"] if q else 0)) / 3000.0).astype(np.float32) for q in range(13)]

            def new(nm, P):
                me = bpy.data.meshes.new(nm)
                me.vertices.add(len(P)), me.loops.add(len(lp)), me.polygons.add(len(lt))
                me.vertices.foreach_set("co", P.ravel()), me.loops.foreach_set("vertex_index", lp)
                me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(lt)[:-1]]).astype(np.int32))
                for x in ms:
                    me.materials.append(x)
                me.update()
                me.polygons.foreach_set("material_index", mi), me.polygons.foreach_set("use_smooth", s_)
                me.update()
                return me
            self.V.append(V_)
            self.walk.append(new(f"ga_wk{i}", V_[0]))
            self.me.append({q: new(f"ga_at{i}{q}", V_[q]) for q in range(8, 13)})
            self.own.append([new(f"ga_ow{i}{j}", V_[0]) for j in range(own)])
        self.o = [MC.put(f"ga_wn{i}", self.walk[i % 8]) for i in range(n)]
        self.last, self.far = None, [False] * n
        self.set(0, [])

    def objs(self):
        return self.o

    def _at(self, i, s):
        u = (s / LONG * 8) % 8
        a, k = int(u) % 8, u - int(u)
        return self.V[i][a] * (1 - k) + self.V[i][(a + 1) % 8] * k

    def set(self, s, rows):
        self.fresh = True
        if rows and self.last != s:
            for i in range(8):
                self.walk[i].vertices.foreach_set("co", self._at(i, s).astype(np.float32).ravel()), self.walk[i].update()
            self.last = s
        used = [0] * 8
        for j, o in enumerate(self.o):
            if j >= len(rows):
                if not self.far[j]:
                    o.matrix_world, self.far[j] = FAR, True
                    o.hide_render = True
                continue
            i, M, q, k, *q0 = rows[j]
            if q is None or k <= 0.0:
                me = self.me[i][q0[0]] if q0 and q0[0] is not None else self.walk[i]
            elif k >= 1.0:
                me = self.me[i][q]
            elif used[i] < len(self.own[i]):
                me = self.own[i][used[i]]
                used[i] += 1
                me.vertices.foreach_set("co", ((self.V[i][q0[0]] if q0 and q0[0] is not None else self._at(i, s)) * (1 - k) + self.V[i][q] * k).astype(np.float32).ravel()), me.update()
            else:
                me = self.me[i][q] if k > 0.5 else self.me[i][q0[0]] if q0 and q0[0] is not None else self.walk[i]
            if o.data != me:
                o.data = me
            if self.far[j]:
                o.hide_render = False
            o.matrix_world, self.far[j] = M, False


ROW = [0, 1, 2, 3, 1, 3, 2] + [int(q) for q in np.random.default_rng(12).permutation(np.repeat((4, 5, 6, 7), 300))]
for _j in range(8, len(ROW)):                                   # nobody stands behind somebody who looks the same
    if ROW[_j] == ROW[_j - 1]:
        ROW[_j] = 4 + (ROW[_j] - 4 + 1) % 4


# ---------------------------------------------------------------- the family
def kid_(m, name, k, cloth, trim, hair, style, skin="", coat=False):
    import ginkgo as GK
    if coat:
        p = VI._kid(m, name, k, "bz_sk" + skin, "bz_hd" + skin, "bz_nl", "bz_grn", hair, "ga_coat", "bz_boot", "bz_jean", False)
        MC.boots(p, m, "ga_bag", 0.235), VI._dress(p, m, "ga_coat", VI.COAT, "ga_coatd", 0.0, 0.0, 1.0)
        for i in range(4):                                      # toggles
            z = 1.180 - 0.115 * i
            w = float(np.interp(z, [q[0] for q in VI.COAT[::-1]], [q[2] for q in VI.COAT[::-1]]))
            q = lathe(name + "_tg", [(0.0001, -0.020), (0.0055, -0.017), (0.0070, 0.0), (0.0055, 0.017), (0.0001, 0.020)], m["ga_stick"], p.g.root, (0, 0, 0), 16, False)
            q.matrix_local = tr((0, -w - 0.012, z)) @ rot(G2, 4, "Y")
        B.torus(name + "_sc", 0.080, 0.026, 1.318, m["ga_scarf"], p.g.root)
        bx(name + "_se", (0.060, -0.158, 1.175), (0.062, 0.020, 0.230), m["ga_scarf"], p.g.root, 0.009).rotation_euler = (0.10, 0.06, 0)
        import haricot as HC
        GK.cuffs(p, m, "ga_pip")
        SK.benchlegs(p, m, "bz_jean")
        HC.kneel(p, m, "bz_jean", "ga_bag")
        return p
    p = SK._kid(m, name, k, skin, hair, style, cloth, jean=cloth)
    VI._dress(p, m, cloth, BC.PYJ, trim, 0.0, 0.0, 1.05)
    lathe(name + "_nb", [(0.060, 1.298), (0.070, 1.302), (0.072, 1.318), (0.062, 1.324)], m[trim], p.g.root, (0, 0.002, 0), 48, False)
    for i in range(4):
        SA.BY_ball(name + "_bt", 0.0085, m["ga_pip"], p.g.root, 16, 12).location = (0, -0.146 + 0.012 * (i == 0), 1.215 - 0.105 * i)
    for o in p.objs():
        if o.name.startswith(name + "_boot"):
            for j in range(len(o.data.materials)):
                o.data.materials[j] = m["ga_slip"]
    GK.cuffs(p, m, trim)
    SK.benchlegs(p, m, cloth)
    return p


def me_(m, coat=True):
    return kid_(m, "me114" if coat else "mp114", 0.84, "ga_pme", "ga_pip", "bz_hair", "boy", coat=coat)


def bro_(m):
    return kid_(m, "br114", 0.92, "ga_pbro", "ga_pip", "bz_hair", "parted")


def girl_(m):
    import lea as LE
    p = SK._kid(m, "gi114", 0.92, "2", "bz_hair2", "girl", "ga_grey", jean="ga_grey")
    VI._dress(p, m, "ga_grey", LE.SMOCK, "ga_pip", 0.0, 0.0, 1.05)
    _over(p, "gi114_coat")
    return p


def _over(p, coat):
    """Long plaits: forward over the shoulders and down on the smock, never in it."""
    import soiree as SR
    from mathutils.bvhtree import BVHTree
    SR._plaits(p)
    bpy.context.view_layer.update()
    R = p.g.root.matrix_world.inverted()
    dg = bpy.context.evaluated_depsgraph_get()
    vs, fs = [], []
    for o in [o for o in fam(p.g.root) if o.name.startswith(coat)]:
        q = o.evaluated_get(dg)
        me = q.to_mesh()
        X, n = R @ o.matrix_world, len(vs)
        vs += [X @ v.co for v in me.vertices]
        fs += [[n + i for i in f.vertices] for f in me.polygons]
        q.to_mesh_clear()
    tree = BVHTree.FromPolygons(vs, fs)
    Z, dx, yy = np.linspace(0.86, 1.36, 26), [], []
    for z in Z:                                                 # a hand's breadth closer to the middle than the arms, and on the cloth
        x = 0.080 + 0.010 * max(0.0, min(1.0, (z - 1.10) / 0.16))
        h = tree.ray_cast(V3((x, -0.5, z)), V3((0, 1, 0)))[0]
        dx.append(x), yy.append(h.y - 0.021 if h else 0.0)
    C1 = np.array(((0.900, 0.085, -0.126), (1.000, 0.086, -0.128), (1.100, 0.088, -0.131), (1.200, 0.095, -0.126), (1.260, 0.106, -0.106), (1.300, 0.120, -0.070), (1.335, 0.132, -0.006), (1.370, 0.106, 0.038)))
    M = R @ p.h.head.matrix_world
    for o in [o for o in p.h.head.children if "_plait" in o.name or "_tie" in o.name]:
        X = M @ o.matrix_basis
        Y = X.inverted()
        for q in [q for sp in o.data.splines for q in sp.points] if o.type == "CURVE" else o.data.vertices:
            a = X @ V3(q.co[:3])
            s, k = (1 if a.x > 0 else -1), max(0.0, min(1.0, (1.300 - a.z) / 0.07))
            k = k * k * (3 - 2 * k)
            b = Y @ V3((a.x + s * k * float(np.interp(a.z, Z, dx) - np.interp(a.z, C1[:, 0], C1[:, 1])), a.y + k * min(0.0, float(np.interp(a.z, Z, yy) - np.interp(a.z, C1[:, 0], C1[:, 2]))), a.z))
            q.co = (*b, 1.0) if len(q.co) == 4 else b
    L = [(o, o.matrix_basis.copy(), 1 if sum((v[0] for v in o.bound_box)) > 0 else -1) for o in p.h.head.children if "_plait" in o.name or "_tie" in o.name]
    M0, I0 = M.copy(), M.inverted()

    def hang():
        """They hang from behind her ears and stay on the cloth, however she holds her head. After every pose."""
        bpy.context.view_layer.update()
        W_ = p.g.root.matrix_world.copy()
        N = W_.inverted() @ p.h.head.matrix_world
        for o, B0, s in L:
            a = V3((s * 0.106, 0.038, 1.370))
            d = N @ (I0 @ a) - a
            o.matrix_world = W_ @ tr((d.x, min(0.004, d.y), min(0.0, d.z))) @ M0 @ B0
    p.hang = hang


def mom_(m):
    return woman_(m, "ga_pmom", "bz_hair")


def dad_(m):
    p = man_(m, "dad114", 1.04, "ga_pdad", "bz_hair2", W0, 21, cut=(1, 6500, 0.10))
    TK.fullbeard(p, m, "bz_hair2", 6, 5200, 0.0)
    return p


# ---------------------------------------------------------------- things
def flask_(m):
    """My thermos of soup."""
    e = H.empty("ga_fl")
    lathe("ga_flb", [(0.0001, 0.0), (0.040, 0.0), (0.043, 0.005), (0.043, 0.205), (0.036, 0.222), (0.030, 0.226), (0.0001, 0.226)], m["ga_post0"], e, (0, 0, 0), 44, False)
    lathe("ga_flc", [(0.0001, 0.292), (0.030, 0.292), (0.034, 0.288), (0.036, 0.226), (0.0001, 0.226)], m["ga_steel"], e, (0, 0, 0), 44, False)
    lathe("ga_flr", [(0.0438, 0.052), (0.0445, 0.054), (0.0445, 0.066), (0.0438, 0.068)], m["ga_steel"], e, (0, 0, 0), 44, False)
    e.matrix_world = FAR
    return e


def pole_(m, L_=2.05):
    """A soup spoon tied to a long stick. Origin at my end, the spoon at -Y."""
    e = H.empty("ga_po")
    E.tubes("ga_pos", [[(0.004 * S(3 * u), -L_ * u, 0.006 * S(5 * u)) for u in np.linspace(-0.12, 0.93, 30)]], 0.0105, m["ga_stick"], e, 12)
    for i in range(7):
        SA.BY_ring("ga_pot", 0.0125, 0.0022, m["ga_scarf"], e, 20, 6).location = (0, -L_ * (0.86 + 0.0055 * i), 0.002)
    E.tubes("ga_pon", [[(0, -L_ * 0.84, 0.013), (0, -L_ * 0.93, 0.014), (0, -L_ - 0.020, 0.012), (0, -L_ - 0.045, 0.004)]], 0.0045, m["ga_steel"], e, 10)
    b = lathe("ga_pob", [(0.0001, -0.0150), (0.012, -0.0135), (0.022, -0.007), (0.0265, 0.0010), (0.0250, 0.0015), (0.020, -0.005), (0.011, -0.0110), (0.0001, -0.0122)], m["ga_steel"], e, (0, 0, 0), 36, False)
    b.location, b.scale = (0, -L_ - 0.075, 0.004), (0.95, 1.35, 1)
    s = lathe("ga_pop", [(0.0001, -0.0015), (0.0235, -0.0015)], m["ga_soup"], e, (0, 0, 0), 30, False)
    s.location, s.scale = (0, -L_ - 0.075, 0.004), (0.95, 1.35, 1)
    e["tip"] = L_ + 0.075
    e.matrix_world = FAR
    return e


class Letters:
    """Post that falls out of a hand. set(t0 seconds since, M of the hand, ground)."""

    def __init__(self, m, n=11):
        self.o = []
        for i in range(n):
            o = bx("ga_pl", (0, 0, 0), (0.200, 0.112, 0.0022), m["ga_env"], None, 0.0)
            self.o.append(o)
        r = np.random.default_rng(8)
        self.r = r.uniform(-1, 1, (n, 7))
        self.set()

    def set(self, t=None, at=None, gz=0.0):
        for i, o in enumerate(self.o):
            if t is None:
                o.matrix_world = FAR
                continue
            a, b, c, d, e, f, g = self.r[i]
            u = max(0.0, t - 0.10 * i * 0.5)
            fall = 0.75 + 0.18 * f                              # metres a second, it sails
            h0 = at[2] - gz
            T_ = h0 / fall
            k = min(u, T_)
            z = at[2] - fall * k
            sw = min(1.0, k * 1.6)
            end = 1 - sm((k - T_ + 0.30) / 0.30)
            o.matrix_world = tr((at[0] + 0.42 * a * sw + 0.10 * S(4.5 * k + 3 * c), at[1] + 0.42 * b * sw + 0.08 * C(4 * k + 2 * d), z + 0.006 + 0.003 * i)) @ rot(1.6 * c + 2.0 * k * d, 4, "Z") @ rot((0.9 * S(5 * k + c * 3)) * float(end), 4, "X") @ rot((0.7 * C(4.4 * k + d * 3)) * float(end), 4, "Y")


def slipper_(m):
    """One that somebody left behind."""
    e = H.empty("ga_sli")
    rows = []
    for z, k in ((0.0, 0.96), (0.012, 1.0), (0.022, 0.97)):
        rows.append([(0.048 * k * (S(a)) * (1.08 if C(a) > 0 else 0.86), -0.125 * k * C(a), z) for a in np.linspace(0, 2 * PI, 48, endpoint=False)])
    D.loft("ga_sl0", rows, m["ga_slip"], e)
    rows = []
    for u in np.linspace(0, 1, 16):                             # the upper, open at the heel
        y = 0.010 - 0.126 * u
        w = 0.052 * math.sqrt(max(0.0, 1 - (max(0, u - 0.35) / 0.66) ** 2.2)) + 0.001
        h = 0.052 * (1 - u ** 2.5) + 0.016
        rows.append([(w * C(a), y, 0.018 + h * S(a)) for a in np.linspace(0, PI, 24)])
    D.loft("ga_sl1", rows, m["ga_slip"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
    e.matrix_world = FAR
    return e


def prints_(m, y0=-112.0, y1=-134.0):
    """What is left on the road: webbed feet, going away. One mesh lying on the road."""
    V_, F = [], []
    y, i = y0, 0
    s0, s1 = float(np.interp(y0, _Y, _S)), float(np.interp(y1, _Y, _S))
    s = s0
    while s > s1:
        x, y, a = onroad(s)
        sd = (-1) ** i
        M = tr((x, y, 0)) @ rot(a - sd * 0.14, 4, "Z") @ tr((sd * 0.075, 0, 0))
        n = len(V_)
        P = [(0.0, 0.030)]
        for q in np.linspace(-0.52, 0.52, 25):
            e_ = abs((((q + 0.52) / 1.04) * 2) % 1 - 0.5) * 2
            R = 0.100 + 0.034 * e_ ** 1.5
            P.append((S(q) * R, -C(q) * R))
        for p_ in P:
            w = M @ V3((p_[0], p_[1], 0))
            V_.append((w.x, w.y, hz1(w.x, w.y) + 0.0055))
        F += [(n, n + j, n + j + 1) for j in range(1, len(P) - 1)]
        i += 1
        s -= 0.165
    o = E.solid("ga_prt", V_, F, m["ga_prt"] if "ga_prt" in m else D.mat("ga_prt", (0.105, 0.092, 0.080), 0.95), None, False)
    o.visible_shadow = False
    return o


if __name__ == "__main__":
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if len(sys.argv) > 2 and sys.argv[1] == "+":
        merge_(sys.argv[2:])
    elif len(sys.argv) > 2:
        crowdbake(mats(), [int(q) for q in sys.argv[1].split(",")], sys.argv[2])
    else:
        crowdbake(mats())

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


RIDGE = _mono((-400, -170, -150, -100, -40, 0, 26, 60, 92, 108, 134, 160, 205, 248, 292, 345, 410, 520), (-9, -1.5, -0.6, 0.0, -0.4, 0, 0.5, 4.6, 10.4, 11.0, 7.2, 10.0, 25.5, 33.0, 28.0, 49.0, 72.0, 84.0))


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
    for r, a, b_, p in ((r1, (0.066, 0.092, 0.058), (0.155, 0.178, 0.112), (0.34, 0.68)), (r2, (0.185, 0.165, 0.145), (0.330, 0.300, 0.262), (0.30, 0.72))):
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
    BI.air(m, 0.0040, 0.90)
    return m


def mats():
    m = BE.mats()
    SA.birdmats(m)
    n, g = D.mat, Q.gloss
    # the goose
    m["ga_plate"], m["_plate"] = SA.plate("ga_plate", GOLD, (0.50, 0.25, 0.050))
    m["ga_core"], q = V.emit("ga_core", (1.0, 0.44, 0.08), 0.8)
    m["_core"] = q.inputs["Emission Strength"]
    q.inputs["Base Color"].default_value = (0.42, 0.20, 0.03, 1)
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
        BI.air(m[k], 0.0040, 0.90)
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
        self.loose = self._plates(name + "_loose", 1, 9, 5, [1.0], None)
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

    def set(self, M, walk=0.0, step=1.0, neck=0.0, aim=None, jaw=0.0, lids=1.0, wing=0.0, t=0.0, glow=1.0, power=1.0, turn=0.0, fluff=0.0, pull=None):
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
        sd = np.cross(T_, np.stack([np.zeros(SA.NS), np.zeros(SA.NS), np.ones(SA.NS)], 1))
        sd = np.where(np.linalg.norm(sd, axis=1)[:, None] < 0.25, np.array((-1.0, 0, 0)), sd)
        sd /= np.linalg.norm(sd, axis=1)[:, None]
        for i in range(1, SA.NS):
            if sd[i] @ sd[i - 1] < 0:
                sd[i] = -sd[i]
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
        c = np.array(base)[None] + np.outer(self.wL * L_, d) + np.outer(0.030 * k_ * np.sin(PI * self.wL), np.array(up))
        self._co(self.loose, c + np.outer(self.wW * self.wS * 0.030 * k_, sd_) + np.outer(-0.005 * k_ * self.wW ** 2, up))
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
        m["_core"].default_value, m["_plate"].default_value = 1.5 * glow, 0.62 * glow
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
        for k, (y0, y1, n) in dict(home=(-13, 19, 150000), girl=(-136, -110, 120000)).items():
            L = []
            P_ = np.column_stack([r.uniform(-9.5, 14.0 if k == "home" else 9.5, n), r.uniform(y0, y1, n)])
            q = np.abs(P_[:, 0] - rx(P_[:, 1]))
            ok = (q > 1.18 + 0.35 * r.random(n)) & (r.random(n) < np.clip(1.25 - (q - 1.2) / 11.0, 0.12, 1))
            ok &= ~((np.abs(P_[:, 0] - HOME.x) < 2.5) & (np.abs(P_[:, 1] - HOME.y) < 3.7)) & ~((np.abs(P_[:, 0] - GIRL.x) < 2.2) & (np.abs(P_[:, 1] - GIRL.y) < 2.2))
            ok &= ~((np.abs(P_[:, 1] - 5.0) < 0.42 + 0.15 * r.random(n)) & (P_[:, 0] > 1) & (P_[:, 0] < 7)) & ~((np.abs(P_[:, 1] + 122.9) < 0.4) & (P_[:, 0] < -1) & (P_[:, 0] > -4.9))
            P_ = P_[ok]
            for i, (lo, hi, tn, wd) in enumerate(((0.035, 0.085, (0.120, 0.150, 0.086), 2.2), (0.045, 0.120, (0.090, 0.128, 0.074), 2.2), (0.06, 0.17, (0.165, 0.165, 0.105), 1.9))):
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
    """Somebody who wants nothing. set(M (its feet), flap or None, yaw)."""

    def __init__(self, m):
        e = self.e = H.empty("ga_spr")
        b = SA.BY_ball("ga_sb", 0.030, m["ga_bird"], e, 24, 16)
        b.scale, b.location, b.rotation_euler = (0.86, 1.32, 0.90), (0, 0.004, 0.036), (-0.42, 0, 0)
        c = SA.BY_ball("ga_sc", 0.024, m["ga_birdl"], e, 20, 14)
        c.scale, c.location = (0.90, 0.95, 1.05), (0, -0.014, 0.032)
        h = self.h = H.empty("ga_shd", e, (0, -0.026, 0.068))
        SA.BY_ball("ga_sh_", 0.0205, m["ga_bird"], h, 20, 14)
        D.loft("ga_sbk", [[(C(a) * 0.0058 * (1 - u), -0.017 - 0.017 * u, 0.0052 * S(a) * (1 - u) - 0.001) for a in [2 * PI * i / 12 for i in range(12)]] for u in np.linspace(0, 0.96, 6)], m["ga_dark"], h)
        for s in (-1, 1):
            SA.BY_ball("ga_sey", 0.0036, m["ga_eye"], h, 12, 8).location = (s * 0.0158, -0.0115, 0.004)
            E.tubes("ga_sl_", [[(s * 0.010, 0.002, 0.018), (s * 0.011, -0.002, 0.001), (s * 0.011, -0.014, 0.001)]], 0.0013, m["ga_dark"], e, 6)
        D.loft("ga_st", [[(x * (0.007 + 0.006 * u), 0.036 + 0.052 * u, 0.030 - 0.012 * u + z) for x, z in ((-1, 0), (1, 0), (1, 0.002), (-1, 0.002))] for u in (0, 0.5, 1)], m["ga_bird"], e)
        self.w = []
        for s in (-1, 1):
            q = H.empty("ga_sw", e, (s * 0.019, -0.008, 0.048))
            D.loft("ga_swm", [[(s * 0.066 * u, -0.006 + (0.030 - 0.016 * u) * v + 0.016 * u, 0.0012 * (1 if i < 6 else -1)) for i, v in enumerate(list(np.linspace(0, 1, 6)) + list(np.linspace(1, 0, 6)))] for u in np.linspace(0, 1, 8)], m["ga_bird"], q)
            self.w.append(q)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None, flap=None, yaw=0.0):
        self.e.matrix_world = FAR if M is None else M
        self.h.rotation_euler = (0, 0, yaw)
        for s, q in zip((-1, 1), self.w):
            q.rotation_euler = (0, -s * (0.9 * S(flap)), 0) if flap is not None else (0.1, s * 1.35, -s * 1.25)

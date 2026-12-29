"""EP112: a bed that goes down. A bedroom for two (the floor under my sister's bed is a lift), a house cut open like a cake, a black lake under silver trees where beds float, and a round dance hall on an island.
The room is at the origin (heads of the beds at the back wall, +Y), the cut house at x = 40, the lake at x = 200 with the hall 34 m further on. Metres.
Raspberry belongs to what is being worn out: her dancing shoes and the wheels of my skates. Upstairs is cream, moss and wood, below is silver, ink and candle light."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import askew as AK
import barbe as A
import bazyl as BA
import belle as BL
import bengal as B
import bespoke as BE
import birch as BI
import biscuit as BC
import breizh as BZ
import car as K
import detail as D
import dresser as DR
import eire as E
import gamp as GM_
import gott as GT
import gumnut as GN
import hag as H
import khlong as KH
import lea as LE
import marche as MC
import naale as NA
import rails as RA
import salar as SA
import skein as SN
import skogs as SK
import souris as RI
import station as Q
import tangren as TG
import varde as VD
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
G2 = PI / 2
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, BE.sm
FAR = tr((0, 0, -300))
X0, X1, Y0, Y1, HH = -2.05, 2.05, -2.45, 2.42, 2.60             # our room
SIS, MY = -1.02, 1.04                                           # where the beds stand
HOLE = (SIS - 0.68, SIS + 0.68, 0.02, 2.36)                     # the piece of floor that goes down with her
WIN = (-0.40, 0.42, 1.12, 2.06)                                 # between the beds: x, z
SX = 40.0                                                       # the house, cut open
KZ, CZ, EZ = -2.86, -5.46, -8.60                                # floors of the kitchen and the cellar, and where the earth ends
WX = 200.0
HC, FL, RH = V3((WX, 34.0, 0.0)), 0.90, 7.0                     # the hall: middle, height of its floor, radius of its columns
HEM = 0.30                                                      # so high above the floor everything of a dancer ends
FOLKF = str(Path(__file__).resolve().parents[2] / "assets" / "horror" / "soiree_folk.npz")
SKINS = dict(da0_skin=(0.560, 0.360, 0.270), da2_skin=(0.240, 0.135, 0.088), da4_skin=(0.460, 0.285, 0.200))


def crisp(o, a=0.6):
    o.data.set_sharp_from_angle(angle=a)
    return o


def inlay(name, a, b, c):
    """A round dance floor: light and dark stones in rings, seen from its middle."""
    m, nt, p, tc, link, new = BA._mat(name)
    x = new("ShaderNodeSeparateXYZ")
    link(tc.outputs["Object"], x.inputs[0])

    def math_(op, *q):
        n = new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate(q):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                link(v, n.inputs[i])
        return n.outputs[0]
    r = math_("SQRT", math_("ADD", math_("MULTIPLY", x.outputs[0], x.outputs[0]), math_("MULTIPLY", x.outputs[1], x.outputs[1])))
    an = math_("DIVIDE", math_("ADD", math_("ARCTAN2", x.outputs[1], x.outputs[0]), PI), 2 * PI)
    ring = math_("FLOOR", math_("DIVIDE", r, 0.82))
    sect = math_("FLOOR", math_("MULTIPLY", an, 24.0))
    chk = math_("MODULO", math_("ADD", ring, sect), 2.0)
    line = math_("LESS_THAN", math_("MODULO", math_("ADD", r, 0.012), 0.82), 0.030)
    nz = new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Distortion"].default_value = 1.6, 6.0, 1.5
    link(tc.outputs["Object"], nz.inputs["Vector"])
    vein = math_("MULTIPLY", math_("SUBTRACT", nz.outputs["Fac"], 0.5), 0.9)
    m1, m2, m3 = (new("ShaderNodeMix") for _ in range(3))
    for q in (m1, m2, m3):
        q.data_type = "RGBA"
    m1.inputs[6].default_value, m1.inputs[7].default_value = (*a, 1), (*b, 1)
    link(chk, m1.inputs[0])
    link(line, m2.inputs[0]), link(m1.outputs[2], m2.inputs[6])
    m2.inputs[7].default_value = (*c, 1)
    link(math_("MAXIMUM", vein, 0.0), m3.inputs[0]), link(m2.outputs[2], m3.inputs[6])
    m3.inputs[7].default_value = (*[0.5 * (u + v) for u, v in zip(a, b)], 1)
    link(m3.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.16, 0.6
    return m


def mats():
    m = BE.mats()
    n, g = D.mat, Q.gloss
    RASP = (0.600, 0.018, 0.130)
    m["wo_rasp"], m["wo_raspd"] = g(n("wo_rasp", RASP, 0.45, tuple(0.78 * q for q in RASP), 160, 0.12), 0.38, 0.5), g(n("wo_raspd", tuple(0.45 * q for q in RASP), 0.5), 0.4, 0.4)
    m["wo_wheel"] = g(n("wo_wheel", RASP, 0.35, tuple(0.85 * q for q in RASP), 60, 0.05), 0.28, 0.5)
    m["wo_sole"], m["wo_soled"], m["wo_in"] = n("wo_sole", (0.330, 0.200, 0.110), 0.7, (0.210, 0.120, 0.062), 26, 0.25), n("wo_soled", (0.085, 0.048, 0.028), 0.9, (0.050, 0.030, 0.018), 40, 0.4), n("wo_in", (0.560, 0.470, 0.380), 0.9)
    m["wo_boot"], m["wo_lace"], m["wo_plate"] = g(n("wo_boot", (0.620, 0.580, 0.500), 0.5, (0.540, 0.500, 0.430), 30, 0.10), 0.45, 0.4), n("wo_lace", (0.700, 0.660, 0.580), 0.9), BI._metal(n("wo_plate", (0.420, 0.420, 0.430), 0.35), 0.9)
    # our room
    W = [(0.430, 0.430, 0.280), (0.500, 0.490, 0.340), (0.430, 0.430, 0.280), (0.250, 0.270, 0.130)]
    for a in "xy":
        m["wo_w" + a] = VD.stripes("wo_w" + a, W, 0.300, a.upper(), 0.05, 0.0)
    m["wo_floor"] = BC.boards("wo_floor", (0.330, 0.200, 0.110), (0.200, 0.115, 0.058))
    m["wo_cut"], m["wo_ceil"], m["wo_trim"] = n("wo_cut", (0.360, 0.240, 0.140), 0.9, (0.270, 0.170, 0.095), 9, 0.3), n("wo_ceil", (0.560, 0.540, 0.460), 0.95), n("wo_trim", (0.620, 0.590, 0.490), 0.6, (0.560, 0.530, 0.440), 30, 0.08)
    q = V.emit("wo_win", (0.20, 0.27, 0.40), 0.5)
    m["wo_win"], m["_wwin"] = q[0], q[1]
    m["wo_moon"] = V.emit("wo_moon", (0.92, 0.90, 0.78), 1.6)[0]
    m["wo_cur"] = n("wo_cur", (0.210, 0.250, 0.120), 0.95, (0.170, 0.205, 0.098), 200, 0.35)
    m["wo_q0"] = BC.patch("wo_q0", [(0.600, 0.560, 0.440), (0.200, 0.240, 0.110), (0.420, 0.420, 0.300), (0.330, 0.210, 0.120), (0.520, 0.480, 0.360)])
    m["wo_q1"] = BC.patch("wo_q1", [(0.160, 0.190, 0.085), (0.300, 0.300, 0.170), (0.110, 0.130, 0.062), (0.520, 0.470, 0.330), (0.220, 0.150, 0.085)])
    m["wo_rug"] = BC.rings("wo_rug", [(0.560, 0.520, 0.400), (0.210, 0.240, 0.115), (0.420, 0.300, 0.170), (0.620, 0.580, 0.470)])
    m["wo_shade"] = V.emit("wo_shade", (1.0, 0.78, 0.50), 0.9)
    m["wo_shade"], m["_wsh"] = m["wo_shade"][0], m["wo_shade"][1].inputs["Emission Strength"]
    m["wo_night"], m["wo_nightd"] = n("wo_night", (0.640, 0.600, 0.500), 0.95, (0.570, 0.530, 0.440), 180, 0.3), n("wo_nightd", (0.420, 0.440, 0.300), 0.95)
    m["wo_pyj"], m["wo_pyjd"] = n("wo_pyj", (0.200, 0.240, 0.110), 0.95, (0.160, 0.195, 0.088), 190, 0.35), n("wo_pyjd", (0.600, 0.560, 0.440), 0.95)
    m["wo_fluff"], m["wo_band"] = n("wo_fluff", (0.660, 0.620, 0.520), 0.95, (0.560, 0.520, 0.430), 60, 0.4), n("wo_band", (0.200, 0.120, 0.065), 0.5)
    m["wo_stock"], m["wo_tyre"] = n("wo_stock", (0.330, 0.340, 0.200), 0.95, (0.280, 0.290, 0.165), 200, 0.4), n("wo_tyre", (0.030, 0.029, 0.028), 0.8)
    m["wo_snk"], m["wo_snkd"] = n("wo_snk", (0.330, 0.330, 0.230), 0.9, (0.270, 0.270, 0.180), 60, 0.25), n("wo_snkd", (0.600, 0.560, 0.450), 0.8)
    m["wo_rub"], m["wo_rub2"], m["wo_rubd"] = g(n("wo_rub", (0.560, 0.190, 0.030), 0.4), 0.35, 0.4), g(n("wo_rub2", (0.520, 0.340, 0.080), 0.3), 0.25, 0.5), n("wo_rubd", (0.060, 0.072, 0.036), 0.5)
    m["ak_pic12"], m["ak_pic22"] = n("wo_pi1", (0.360, 0.250, 0.130), 0.9), n("wo_pi2", (0.140, 0.180, 0.075), 0.9)
    m["wo_plast"] = n("wo_plast", (0.680, 0.670, 0.630), 0.95, (0.610, 0.600, 0.560), 26, 0.25)
    for k, c in enumerate(((0.110, 0.170, 0.320), (0.170, 0.260, 0.085), (0.420, 0.220, 0.060), (0.050, 0.050, 0.055))):
        m[f"wo_pen{k}"] = n(f"wo_pen{k}", c, 0.7)
    # the house, cut open
    m["wo_kw"], m["wo_kt"] = n("wo_kw", (0.520, 0.440, 0.260), 0.9, (0.480, 0.400, 0.235), 5, 0.06), Q.tiles("wo_kt", (0.560, 0.530, 0.440), (0.200, 0.230, 0.120), 0.20) if False else n("wo_kt", (0.300, 0.330, 0.190), 0.5, (0.260, 0.290, 0.165), 3, 0.05)
    m["wo_kf"], m["wo_cab"], m["wo_top"] = n("wo_kf", (0.400, 0.330, 0.220), 0.6, (0.340, 0.275, 0.180), 6, 0.08), n("wo_cab", (0.560, 0.530, 0.430), 0.5, (0.510, 0.480, 0.390), 30, 0.06), n("wo_top", (0.240, 0.140, 0.075), 0.4, (0.180, 0.100, 0.052), 9, 0.15)
    m["wo_enam"] = g(n("wo_enam", (0.640, 0.620, 0.540), 0.3), 0.2, 0.5)
    m["wo_stone"] = BZ.blocks("wo_stone", (0.200, 0.190, 0.170), (0.140, 0.132, 0.118), (0.085, 0.078, 0.068), 0.46, 0.22, 0.5, 0.5, 0.012, 0.95)
    m["wo_glass"] = BI._metal(n("wo_glass", (0.150, 0.190, 0.130), 0.15, (0.230, 0.140, 0.060), 3), 0.0)
    m["wo_soil"], m["wo_soil2"] = n("wo_soil", (0.120, 0.078, 0.050), 0.95, (0.070, 0.045, 0.030), 3.5, 0.9), n("wo_soil2", (0.085, 0.055, 0.036), 0.95, (0.050, 0.032, 0.022), 2.0, 0.9)
    m["wo_peb"], m["wo_root"] = n("wo_peb", (0.260, 0.240, 0.215), 0.9, (0.170, 0.155, 0.140), 7, 0.4), n("wo_root", (0.200, 0.140, 0.092), 0.95, (0.130, 0.088, 0.058), 14, 0.5)
    m["wo_fire"] = V.emit("wo_fire", (1.0, 0.46, 0.12), 3.5)[0]
    # below
    m["wo_leaf"] = BI._metal(n("wo_leaf", (0.700, 0.740, 0.800), 0.34, (0.480, 0.520, 0.590), 1.5), 0.75)
    m["wo_bark"] = n("wo_bark", (0.300, 0.315, 0.345), 0.8, (0.150, 0.160, 0.185), 6, 0.6)
    m["wo_silv"] = BI._metal(n("wo_silv", (0.680, 0.700, 0.740), 0.28, (0.500, 0.520, 0.560), 20, 0.05), 0.95)
    m["wo_marb"] = g(n("wo_marb", (0.600, 0.610, 0.630), 0.4, (0.420, 0.435, 0.470), 1.8, 0.03), 0.3, 0.5)
    m["wo_step"] = g(n("wo_step", (0.330, 0.345, 0.380), 0.4, (0.230, 0.245, 0.280), 1.5, 0.05), 0.3, 0.5)
    m["wo_inlay"] = inlay("wo_inlay", (0.500, 0.515, 0.550), (0.020, 0.026, 0.050), (0.560, 0.575, 0.610))
    m["wo_dome"] = n("wo_dome", (0.018, 0.024, 0.052), 0.8, (0.012, 0.016, 0.036), 2, 0.05)
    m["wo_wax"] = n("wo_wax", (0.700, 0.660, 0.560), 0.5)
    q = V.emit("wo_flame", (1.0, 0.72, 0.36), 6.0)
    m["wo_flame"], m["_wfl"] = q[0], q[1].inputs["Emission Strength"]
    q = V.emit("wo_lant", (1.0, 0.74, 0.42), 2.6)
    m["wo_lant"], m["_wla"] = q[0], q[1].inputs["Emission Strength"]
    m["wo_wood"] = n("wo_wood", (0.090, 0.055, 0.038), 0.4, (0.055, 0.032, 0.022), 7, 0.12)
    m["wo_face"], m["wo_ink"] = n("wo_face", (0.660, 0.650, 0.600), 0.5), n("wo_ink", (0.010, 0.012, 0.020), 0.9)
    # who dances there
    for k, c in dict(gray=(0.340, 0.360, 0.405), ink=(0.022, 0.030, 0.066), pearl=(0.560, 0.565, 0.570), slate=(0.115, 0.140, 0.195), mist=(0.240, 0.270, 0.320)).items():
        m["wo_" + k] = n("wo_" + k, c, 0.75, tuple(0.80 * q for q in c), 170, 0.22)
    m["wo_glove"], m["wo_vest"] = n("wo_glove", (0.680, 0.685, 0.690), 0.9, (0.620, 0.625, 0.630), 200, 0.15), n("wo_vest", (0.500, 0.515, 0.545), 0.6, (0.440, 0.455, 0.485), 120, 0.1)
    m["wo_void"] = n("wo_void", (0.006, 0.007, 0.012), 1.0)
    for k, c in enumerate(((0.420, 0.370, 0.240), (0.200, 0.235, 0.300), (0.300, 0.190, 0.110), (0.180, 0.215, 0.110))):
        m[f"wo_k{k}"], m[f"wo_kd{k}"] = n(f"wo_k{k}", c, 0.95, tuple(0.82 * q for q in c), 190, 0.3), n(f"wo_kd{k}", tuple(min(0.66, 0.24 + q) for q in c), 0.95)
    for k, c in enumerate((((0.420, 0.240, 0.110), (0.560, 0.500, 0.380), (0.250, 0.160, 0.090), (0.480, 0.400, 0.240), (0.330, 0.200, 0.100)), ((0.150, 0.190, 0.270), (0.440, 0.450, 0.440), (0.100, 0.130, 0.195), (0.260, 0.300, 0.350), (0.190, 0.230, 0.310)),
                           ((0.230, 0.270, 0.130), (0.520, 0.500, 0.360), (0.150, 0.185, 0.080), (0.340, 0.250, 0.140), (0.280, 0.320, 0.170)))):
        m[f"wo_qk{k}"] = BC.patch(f"wo_qk{k}", list(c))
    return m


# ---------------------------------------------------------------- what is worn
def outline(k=72, w=1.0):
    """The sole of a small dancing shoe: heel at +Y, toe at -Y, 0.235 long."""
    P = [(0.0, 0.070), (0.022, 0.064), (0.0300, 0.045), (0.0285, 0.010), (0.0275, -0.030), (0.0360, -0.085), (0.0380, -0.115), (0.0310, -0.145), (0.0140, -0.163), (-0.0060, -0.165), (-0.0230, -0.152), (-0.0330, -0.120), (-0.0335, -0.085), (-0.0245, -0.030), (-0.0270, 0.010), (-0.0290, 0.045), (-0.0210, 0.064)]
    n = len(P)
    out = []
    for i in range(k):                                          # a smooth closed line through them
        u = i / k * n
        j, f = int(u), u - int(u)
        p = [np.array(P[(j + q) % n]) for q in (-1, 0, 1, 2)]
        out.append(0.5 * (2 * p[1] + (p[2] - p[0]) * f + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * f * f + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * f ** 3))
    return np.array(out) * np.array((w, 1.0))


def torn(cx, cy, rx, ry, seed, n=60, k=0.16):
    """The edge of a hole that was danced, not cut."""
    r = np.random.default_rng(seed)
    a = np.linspace(0, 2 * PI, n, endpoint=False)
    q = 1 + k * (np.interp(np.linspace(0, 14, n), np.arange(15), np.append(r.uniform(-1, 1, 14), 0)) + 0.5 * r.uniform(-1, 1, n))
    return [(cx + rx * q[i] * C(a[i]), cy + ry * q[i] * S(a[i])) for i in range(n)]


class Shoe:
    """One raspberry dancing shoe; the sole lies on z = 0, the toe looks to -Y, s = -1 the left one. worn 0: new, 1: a hole one can look through. It hangs under .e."""

    def __init__(self, m, name="wo_sh", s=1, worn=1, key="wo_rasp", dark="wo_raspd"):
        m = dict(m, wo_rasp=m[key], wo_raspd=m[dark])
        e = self.e = H.empty(name)
        O = outline()
        O[:, 0] *= s
        n = len(O)
        a = np.arctan2(O[:, 1] + 0.045, O[:, 0])
        toe = sm((-0.055 - O[:, 1]) / 0.055)
        # the upper: from the edge of the sole up and over to the opening
        top = np.stack([O[:, 0] * 0.80, np.where(O[:, 1] < -0.02, -0.02 + (O[:, 1] + 0.02) * 0.42, O[:, 1] * 0.90)], 1)
        zt = 0.050 + 0.016 * sm((O[:, 1] - 0.0) / 0.07) - 0.004 * toe
        rows = []
        for u in np.linspace(0, 1, 16):
            v = sm(u) * 0.35 + 0.65 * u
            q = O * (1 + 0.035 * S(PI * min(1, u * 1.3)))
            p = q * (1 - v ** 1.7) + top * v ** 1.7
            z = 0.008 + (zt - 0.008) * np.sin(np.minimum(1.0, u * 1.02) * G2) ** 0.85
            z = z + toe * 0.004 * S(PI * u)
            rows.append([(float(p[i, 0]), float(p[i, 1]), float(z[i])) for i in range(n)])
        self.up = D.loft(name + "_up", rows, m["wo_rasp"], e, cap=False)
        q = self.up.modifiers.new("t", "SOLIDIFY")
        q.thickness, q.offset = 0.0028, 0.0
        E.tubes(name + "_pi", [rows[-1] + rows[-1][:1]], 0.0020, m["wo_raspd"], e, 8)
        hole = [torn(0.004 * s, -0.100, 0.0200, 0.0285, 5)] if worn else []
        P = [tuple(q) for q in O * 1.03]
        o = RI.plate(name + "_so", P, 0.0060, m["wo_sole"], hole, 0.0010)
        o.data.transform(rot(-G2, 4, "X"))
        o.parent, o.location = e, (0, 0, 0.0065)
        P2 = [tuple(q) for q in O * 0.96]
        o = RI.plate(name + "_in", P2, 0.0022, m["wo_in"], [torn(0.004 * s, -0.100, 0.0185, 0.0265, 6)] if worn else [], 0.0004)
        o.data.transform(rot(-G2, 4, "X"))
        o.parent, o.location = e, (0, 0, 0.0115)
        if worn:                                                # rubbed dark round the hole, and threads
            R = random.Random(8)
            q = torn(0.004 * s, -0.100, 0.0200, 0.0285, 5)
            L = []
            for i in range(0, len(q), 2):
                x, y = q[i]
                d = V3((0.004 * s - x, -0.100 - y, 0)).normalized()
                l_ = R.uniform(0.003, 0.010)
                L.append([(x, y, 0.004), (x + d.x * l_ * 0.6, y + d.y * l_ * 0.6, 0.002 + R.uniform(-0.002, 0.003)), (x + d.x * l_, y + d.y * l_, R.uniform(-0.004, 0.004))])
            E.tubes(name + "_th", L, 0.00045, m["wo_soled"], e, 5)
        h = bx(name + "_he", (0, 0.047, -0.0085), (0.044, 0.044, 0.022), m["wo_sole"], e, 0.006)
        h.location.z = 0.0 - 0.0075
        for q in (-1, 1):                                       # a bow
            b = SA.BY_ball(name + "_bw", 0.0125, m["wo_raspd"], e, 18, 12)
            b.scale, b.location, b.rotation_euler = (1.0, 0.42, 0.62), (q * 0.0125, -0.088, 0.0500), (0.35, 0, -q * 0.25)
        SA.BY_ball(name + "_bk", 0.0052, m["wo_raspd"], e, 14, 10).location = (0, -0.0905, 0.0500)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.e.matrix_world = FAR

    def set(self, M=None):
        self.e.matrix_world = M if M is not None else FAR


class Skate:
    """One roller skate. The frame is that of the foot in it: sole of the foot at z = 0, toe to -Y; the wheels stand LIFT below. set(M, spin, keep=(front own right, front left, back right, back left))."""
    LIFT = 0.082

    def __init__(self, m, name="wo_sk"):
        e = self.e = H.empty(name)
        O = outline(60) * np.array((1.42, 1.16))
        rows = []
        for z, k, back, w in ((-0.004, 1.00, 0.0, 1), (0.010, 1.05, 0.0, 1), (0.035, 1.03, 0.0, 1), (0.060, 0.97, 0.12, 0.97), (0.082, 0.90, 0.42, 0.95), (0.105, 0.86, 0.72, 0.96), (0.135, 0.84, 0.86, 1.00), (0.170, 0.86, 0.88, 1.04), (0.195, 0.88, 0.88, 1.08)):
            p = O * k
            y = p[:, 1].copy()
            fr = np.minimum(y, 0.0)
            y = np.maximum(y, 0.0) + fr * (1 - back * 0.66)     # the shaft stands over the heel
            rows.append([(float(p[i, 0] * w), float(y[i]), z) for i in range(len(p))])
        fine = []
        for u in np.linspace(0, len(rows) - 1, 33):
            j = min(int(u), len(rows) - 2)
            f = u - j
            fine.append([tuple(np.array(a) * (1 - f) + np.array(b) * f) for a, b in zip(rows[j], rows[j + 1])])
        o = D.loft(name + "_b", fine, m["wo_boot"], e, cap=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.005
        o.modifiers.new("s", "SMOOTH").iterations = 6
        self.boot = o
        E.tubes(name + "_r", [fine[-1] + fine[-1][:1]], 0.0052, m["wo_lace"], e, 8)
        q = RI.plate(name + "_so", [tuple(p) for p in O * 1.05], 0.014, m["wo_wood"], (), 0.003)
        q.data.transform(rot(-G2, 4, "X"))
        q.parent, q.location = e, (0, 0, -0.004)
        from mathutils.bvhtree import BVHTree                    # laces: they lie on the leather
        bpy.context.view_layer.update()
        q = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = q.to_mesh()
        T = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(f.vertices) for f in me.polygons])
        q.to_mesh_clear()

        def lie(x, u, lift):
            a = 0.25 + 0.95 * (1 - u)                           # from the shin round to the instep
            d = V3((0, C(a), -S(a)))
            c = V3((x, -0.030 - 0.085 * (1 - u) ** 1.3, 0.180 - 0.085 * (1 - u) ** 0.8))
            h = T.ray_cast(c - d * 0.25, d)[0]
            return tuple((h if h is not None else c) - d * lift)
        for s in (-1, 1):
            E.solid(name + "_ls", [lie(s * (0.010 + 0.014 * j), u, 0.0015 + 0.0015 * (j == 0)) for u in np.linspace(0, 1, 20) for j in (0, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(19)], m["wo_band"], e).modifiers.new("t", "SOLIDIFY").thickness = 0.002
        for i in range(6):
            u = 0.04 + 0.90 * i / 5
            for s in (-1, 1):
                E.tubes(name + "_l", [[lie(s * x, u + 0.13 * v * (i < 5), 0.0050) for x, v in zip(np.linspace(0.021, -0.021, 9), np.linspace(0, 1, 9))]], 0.0024, m["wo_rasp"], e, 7)
        for s in (-1, 1):                                       # and a bow
            c = V3(lie(0, 0.97, 0.008))
            E.tubes(name + "_l", [[tuple(c + V3((s * 0.036 * S(q) ** 1.0 * (0.4 + 0.6 * S(q / 2)), -0.004 * S(q), 0.016 * S(2 * q)))) for q in np.linspace(0, PI, 26)], [tuple(c), tuple(c + V3((s * 0.012, -0.007, -0.016))), tuple(c + V3((s * 0.020, -0.006, -0.036)))]], 0.0022, m["wo_rasp"], e, 7)
        bx(name + "_p", (0, -0.055, -0.024), (0.040, 0.225, 0.012), m["wo_plate"], e, 0.003)
        self.wh = []
        for y in (-0.140, 0.040):
            bx(name + "_t", (0, y, -0.038), (0.026, 0.030, 0.026), m["wo_plate"], e, 0.004)
            q = lathe(name + "_x", [(0.0001, -0.050), (0.0042, -0.050), (0.0042, 0.050), (0.0001, 0.050)], m["wo_plate"], e, (0, 0, 0), 14)
            q.matrix_local = tr((0, y, -0.0515)) @ rot(G2, 4, "Y")
            for s in (-1, 1):
                h = H.empty(name + "_wh", e, (s * 0.046, y, -0.0515))
                h.rotation_euler.z = 0
                o = lathe(name + "_w", [(0.0085, -0.0165), (0.0240, -0.0165), (0.0295, -0.0120), (0.0305, -0.004), (0.0305, 0.004), (0.0295, 0.0120), (0.0240, 0.0165), (0.0085, 0.0165)], m["wo_wheel"], h, (0, 0, 0), 40, False)
                o.matrix_local = rot(G2, 4, "Y")
                q = lathe(name + "_hb", [(0.0001, -0.0175), (0.0088, -0.0175), (0.0088, 0.0175), (0.0001, 0.0175)], m["wo_plate"], h, (0, 0, 0), 18)
                q.matrix_local = rot(G2, 4, "Y")
                for a in range(5):                              # so that one sees it turn
                    d = SA.BY_ball(name + "_dt", 0.0036, m["wo_lace"], h, 10, 7)
                    d.location = (s * 0.0165, 0.0175 * C(a * 2 * PI / 5), 0.0175 * S(a * 2 * PI / 5))
                self.wh.append((h, [q_ for q_ in fam(h) if q_.type != "EMPTY"]))
        q = lathe(name + "_ts", [(0.0001, -0.018), (0.014, -0.018), (0.017, -0.010), (0.012, 0.004), (0.0001, 0.004)], m["wo_boot"], e, (0, 0, 0), 24)
        q.matrix_local = tr((0, -0.186, -0.034)) @ rot(-0.55, 4, "X")
        self.keep = (1, 1, 1, 1)
        self.set()

    def set(self, M=None, spin=0.0, keep=(1, 1, 1, 1)):
        self.e.matrix_world = M if M is not None else FAR
        for h, _ in self.wh:
            h.rotation_euler.x = spin
        if keep != self.keep:
            for (h, L), k in zip(self.wh, keep):
                show(L, bool(k))
            self.keep = keep


def earmuffs(m, head, name="wo_ear"):
    """Two sheep on a spring."""
    e = H.empty(name, head)
    P = [V3((0.118 * C(a), 0.020, 0.010 + 0.131 * S(a))) for a in np.linspace(0.0, PI, 40)]
    D.tube(name + "_b", P, 0.0062, m["wo_band"], e)
    r = np.random.default_rng(4)
    for s in (-1, 1):
        c = np.array((s * 0.126, 0.020, 0.002))
        R = np.array((0.026, 0.044, 0.046))
        o = SA.BY_ball(name + "_c", 1.0, m["wo_fluff"], e, 40, 28)
        o.location, o.scale = tuple(c), tuple(R)
        d = r.normal(size=(5200, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        p0 = c + d * R * 0.97
        nn = d / R
        nn /= np.linalg.norm(nn, axis=1)[:, None]
        cr = np.cross(nn, r.normal(size=(5200, 3)))
        cr /= np.linalg.norm(cr, axis=1)[:, None] + 1e-6
        ln = r.uniform(0.008, 0.017, (5200, 1))
        H_ = np.stack([p0, p0 + nn * ln * 0.45 + cr * ln * 0.18, p0 + nn * ln * 0.75 + cr * ln * 0.55, p0 + nn * ln * 0.80 + cr * ln * 0.95], 1)
        E.ribbons(name + "_f", H_, np.array((0.0016, 0.0016, 0.0013, 0.0004)), m["wo_fluff"], e)
    return e


# ---------------------------------------------------------------- beds
def cover(who):
    """How high a quilt lies: over my sister ("sis"), over me ("me"), over her when she sits and I hide at her feet ("two"), over nobody ("")."""
    base = lambda x, y: 0.575 + 0.010 * np.sin(9 * x + 4 * y) + 0.004 * np.sin(23 * x - 11 * y)    # noqa: E731

    def body(x, y, Y, Z, w=0.130, dx=0.0):
        k = np.clip(1.40 - (np.abs(x - dx) - w) / 0.16, 0, 1)
        return np.interp(y, Y, Z) * k * k * (3 - 2 * k)
    LS = ((0.18, 0.26, 0.35, 0.46, 0.76, 1.04, 1.18, 1.29, 1.40, 1.60), (0.0, 0.050, 0.140, 0.120, 0.125, 0.160, 0.215, 0.258, 0.312, 0.390))
    LM = ((0.18, 0.36, 0.46, 0.56, 0.80, 1.05, 1.20, 1.30, 1.40, 1.60), (0.0, 0.0, 0.110, 0.140, 0.125, 0.160, 0.215, 0.255, 0.305, 0.390))

    def lump(x, y, k=1.0):                                      # me, on my knees, with my bottom in the air
        a = np.exp(-(((x - 0.06) / 0.265) ** 2 + ((y - 0.52) / 0.290) ** 2) ** 1.6)
        b = np.exp(-(((x - 0.05) / 0.150) ** 2 + ((y - 0.80) / 0.200) ** 2) ** 1.3)
        return k * np.maximum(0.350 * a, 0.250 * b)

    def peek(x, y):                                             # me on my tummy, my head out at the foot end
        k = np.clip(1.40 - (np.abs(x) - 0.130) / 0.16, 0, 1)
        return np.interp(y, (0.0, 0.17, 0.30, 0.86, 1.08), (0.205, 0.215, 0.250, 0.215, 0.0)) * k * k * (3 - 2 * k)
    return {"peek": lambda x, y: base(x, y) + np.maximum(body(x, y, *LS), peek(x, y)), "sis": lambda x, y: base(x, y) + body(x, y, *LS), "me": lambda x, y: base(x, y) + body(x, y, *LM), "": base,
            "two": lambda x, y: base(x, y) + np.maximum(body(x, y, *LS), lump(x, y)), "off": lambda x, y: base(x, y) + 0.030 * np.sin(5 * x) * np.sin(4 * y) ** 2}[who]


class Bed(BE.Bed):
    """put(M, who, how far up): as in bespoke, with my own heights."""

    def put(self, M=None, who="me", top=1.40, quilt=None):
        old = BE.quilted
        BE.quilted = cover
        try:
            super().put(M, who, top, False, quilt)
        finally:
            BE.quilted = old


# ---------------------------------------------------------------- our room
class Room:
    """set(on, down (how deep her piece of floor has gone), win, lamp (its light), glow (what shines up through the hole or the cracks), lift (how far the boards are pushed up))"""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("wo_room")
        M = dict(m, yn_trim=m["wo_trim"])
        hx0, hx1, hy0, hy1 = HOLE
        SN.wallx("wo_wl", X0, X1, Y1, 0, HH, m["wo_wx"], e, [WIN]), SN.wallx("wo_wl", X0, X1, Y0, 0, HH, m["wo_wx"], e)
        SN.wally("wo_wm", Y0, Y1, X0, 0, HH, m["wo_wy"], e), SN.wally("wo_wm", Y0, Y1, X1, 0, HH, m["wo_wy"], e)
        SN.flat_("wo_cl", X0, X1, Y0, Y1, HH, m["wo_ceil"], e)
        for a in ((X0, hx0, Y0, Y1), (hx1, X1, Y0, Y1), (hx0, hx1, Y0, hy0), (hx0, hx1, hy1, Y1)):
            SN.flat_("wo_fl", *a, 0.0, m["wo_floor"], e)
        SN.skirting(M, e, ((X0, Y1 - 0.012), (X1, Y1 - 0.012)), ((X0 + 0.012, Y0), (X0 + 0.012, Y1)), ((X1 - 0.012, Y0), (X1 - 0.012, Y1)))
        # under the floor: what is sawn through, and the dark
        for a in (("x", hx0, hx1, hy0), ("x", hx0, hx1, hy1), ("y", hy0, hy1, hx0), ("y", hy0, hy1, hx1)):
            f = SN.wallx if a[0] == "x" else SN.wally
            f("wo_ct", a[1], a[2], a[3], -0.030, 0.0, m["wo_floor"], e), f("wo_ct", a[1], a[2], a[3], -0.300, -0.030, m["wo_cut"], e), f("wo_ck", a[1], a[2], a[3], -3.2, -0.300, m["wo_ink"], e)
        for i in range(5):                                      # the ends of the beams
            y = hy0 + 0.24 + 0.47 * i
            for x in (hx0 - 0.0, hx1 + 0.0):
                bx("wo_bm", (x, y, -0.165), (0.050, 0.075, 0.170), m["wo_wood"], e, 0.004)
        p = self.pl = H.empty("wo_plat", e)
        g = 0.0035
        SN.flat_("wo_pf", hx0 + g, hx1 - g, hy0 + g, hy1 - g, 0.0, m["wo_floor"], p)
        bx("wo_pu", ((hx0 + hx1) / 2, (hy0 + hy1) / 2, -0.016), (hx1 - hx0 - 2 * g, hy1 - hy0 - 2 * g, 0.026), m["wo_cut"], p, 0.0)
        # the window
        q = {o.name for o in e.children}
        SN.window(dict(M, yn_win=m["wo_win"]), e, *WIN, Y1)
        for o in [o for o in e.children if o.name not in q and o.name.startswith("yn_gl")]:
            o.location.y += 0.9
            o.scale, o.visible_shadow = (1.0, 1, 1.0), False
        o = SA.BY_ball("wo_mn", 0.105, m["wo_moon"], e, 40, 28)
        o.location, o.scale, o.visible_shadow = (0.10, Y1 + 0.60, 1.86), (1, 0.05, 1), False
        self.moon = o
        for s in (-1, 1):
            r = []
            for z in np.linspace(0.98, 2.20, 12):
                r.append([((WIN[0] if s < 0 else WIN[1]) + s * (0.20 * u - 0.07), Y1 - 0.075 - 0.022 * S(u * 34), z) for u in np.linspace(0, 1, 60)])
            D.loft("wo_cu", r, m["wo_cur"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        D.tube("wo_cr", [V3((WIN[0] - 0.30, Y1 - 0.075, 2.215)), V3((WIN[1] + 0.30, Y1 - 0.075, 2.215))], 0.011, m["be_brass"], e)
        # between the beds: a chest of drawers with the lamp, a rug
        t = H.empty("wo_nt", e, (0.01, Y1 - 0.215, 0))
        bx("wo_nt1", (0, 0, 0.30), (0.46, 0.36, 0.56), m["be_wood"], t, 0.008), bx("wo_nt2", (0, 0, 0.592), (0.50, 0.40, 0.026), m["be_wood"], t, 0.006)
        for z in (0.17, 0.42):
            bx("wo_nt3", (0, -0.186, z), (0.40, 0.014, 0.20), m["be_wood"], t, 0.004)
            SA.BY_ball("wo_nt4", 0.013, m["be_brass"], t, 18, 12).location = (0, -0.203, z)
        L = self.lamp = H.empty("wo_lp", t, (-0.05, 0.02, 0.605))
        lathe("wo_lpb", [(0.0001, 0.0), (0.062, 0.0), (0.064, 0.010), (0.030, 0.024), (0.036, 0.060), (0.044, 0.100), (0.030, 0.150), (0.011, 0.172), (0.009, 0.215), (0.0001, 0.215)], m["wo_enam"], L, (0, 0, 0), 44)
        o = lathe("wo_lps", [(0.062, 0.335), (0.112, 0.185)], m["wo_shade"], L, (0, 0, 0), 60, False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.002
        o.visible_shadow = False
        self.li = BZ.lamp("wo_lpl", "POINT", (1.0, 0.76, 0.48), 0, 0.07)
        self.li.parent, self.li.location = L, (0, 0, 0.255)
        self.bk = bx("wo_bk", (0.15, -0.02, 0.622), (0.15, 0.21, 0.030), m["wo_cur"], t, 0.003)
        o = lathe("wo_rg", [(0.0001, 0.010), (0.78, 0.010), (0.84, 0.007), (0.86, 0.0)], m["wo_rug"], e, (0.62, 0.30, 0.0), 90)
        o.location, o.scale = (0.30, -0.85, 0.002), (0.92, 0.86, 1)
        self.rug = o
        # her wall: photographs of nobody dancing; my wall: a shelf
        for i, (x, z, w, h) in enumerate(((-1.42, 1.62, 0.26, 0.34), (-1.02, 1.74, 0.34, 0.26), (-0.72, 1.50, 0.22, 0.28))):
            q = AK._hung(m, i, w, h)
            q.parent, q.matrix_local = e, tr((x, Y1 - 0.008, z + h / 2))
        bx("wo_sf", (1.10, Y1 - 0.105, 1.52), (0.96, 0.19, 0.026), m["be_wood"], e, 0.004)
        r, x = random.Random(5), 0.68
        while x < 1.16:
            a_, b_ = r.uniform(0.018, 0.042), r.uniform(0.15, 0.235)
            bx("wo_bo", (x + a_ / 2, Y1 - 0.105, 1.533 + b_ / 2), (a_ - 0.002, 0.14, b_), m[r.choice(("wo_cur", "be_cord", "wo_nightd", "be_wood", "wo_enam"))], e, 0.002)
            x += a_
        o = SA.BY_ball("wo_gl", 0.080, m["wo_cur"], e, 36, 24)     # a globe
        o.location = (1.40, Y1 - 0.105, 1.533 + 0.125)
        lathe("wo_gf", [(0.0001, 0.0), (0.050, 0.0), (0.046, 0.012), (0.010, 0.020), (0.008, 0.050), (0.0001, 0.050)], m["be_brass"], e, (1.40, Y1 - 0.105, 1.533), 32)
        # what shines through from below
        self.up = BZ.lamp("wo_up", "AREA", (0.72, 0.84, 1.0), 0, 1.0)
        self.up.data.shape, self.up.data.size, self.up.data.size_y = "RECTANGLE", 1.25, 2.2
        self.up.matrix_world = tr(((hx0 + hx1) / 2, (hy0 + hy1) / 2, -3.0)) @ rot(PI, 4, "X")
        self.up.parent = e
        q = V.emit("wo_glow", (0.62, 0.76, 1.0), 0.0)
        q[1].inputs["Base Color"].default_value = (0.004, 0.005, 0.008, 1)
        self.gs = q[1].inputs["Emission Strength"]
        SN.flat_("wo_gw", hx0 - 0.02, hx1 + 0.02, hy0 - 0.02, hy1 + 0.02, -3.18, q[0], e)
        w = 0.0045                                              # and through the cracks when the floor is shut
        self.crk = []
        for c, s_ in ((((hx0 + hx1) / 2, hy0, 0.0006), (hx1 - hx0, w)), (((hx0 + hx1) / 2, hy1, 0.0006), (hx1 - hx0, w)), ((hx0, (hy0 + hy1) / 2, 0.0006), (w, hy1 - hy0)), ((hx1, (hy0 + hy1) / 2, 0.0006), (w, hy1 - hy0))):
            self.crk.append(SN.flat_("wo_ckl", c[0] - s_[0] / 2, c[0] + s_[0] / 2, c[1] - s_[1] / 2, c[1] + s_[1] / 2, 0.0008, None or q[0], e))
        self.crk = [o for o in fam(e) if o.name.startswith("wo_ckl")]
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True, down=0.0, win=((0.20, 0.27, 0.40), 0.5), lamp=0.0, glow=0.0, lift=0.0, moon=True):
        self.e.location = (0, 0, 0) if on else (0, 0, -300)
        self.pl.location.z = -down + lift
        self.li.data.energy = lamp if on else 0.0
        self.m["_wsh"].default_value = 0.10 + min(1.3, lamp * 0.10)
        self.up.data.energy = (170.0 * glow) if on else 0.0
        self.gs.default_value = 1.6 * glow
        w = self.m["_wwin"]
        w.inputs["Emission Color"].default_value, w.inputs["Emission Strength"].default_value = (*win[0], 1), win[1]
        w.inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1)
        self.moon.location.z = 1.86 if moon else -40


# ---------------------------------------------------------------- the house, cut open like a cake
def _hole(name, x0, x1, y0, y1, z, m, par):
    """A floor (or ceiling) with the piece missing that my sister's bed goes through."""
    a, b, c, d = SX - 1.30, SX + 1.30, 0.42, 1.98
    for q in ((x0, a, y0, y1), (b, x1, y0, y1), (a, b, y0, c), (a, b, d, y1)):
        SN.flat_(name, *q, z, m, par)


class Cut:
    """Bedroom, kitchen, cellar, earth: open towards us at y = 0, the bed goes down through the middle, head to the right. bed(z): the frame of the bed when its floor is at z."""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("wo_cuth")
        x0, x1, yb = SX - 3.10, SX + 3.10, 3.00
        M = dict(m, yn_trim=m["wo_trim"], yn_win=m["wo_win"])
        # walls behind and beside each floor
        for z0, z1, w, f in ((0.0, 2.60, "wo_wx", "wo_floor"), (KZ, -0.30, "wo_kw", "wo_kf"), (CZ, KZ - 0.28, "wo_stone", "wo_stone")):
            hole = [(SX + 1.45, SX + 2.45, KZ + 1.10, KZ + 2.00)] if w == "wo_kw" else []
            SN.wallx("wo_hw", x0, x1, yb, z0, z1, m[w], e, hole)
            for x in (x0, x1):
                SN.wally("wo_hs", 0.0, yb, x, z0, z1, m["wo_wy" if w == "wo_wx" else w], e)
            _hole("wo_hf", x0, x1, 0.0, yb, z0, m[f], e)
        _hole("wo_hc", x0, x1, 0.0, yb, -0.30, m["wo_ceil"], e), _hole("wo_hc", x0, x1, 0.0, yb, KZ - 0.28, m["wo_cut"], e), SN.flat_("wo_hc", x0, x1, 0.0, yb, 2.60, m["wo_ceil"], e)
        # what the knife went through: floors, walls
        for z0, z1 in ((-0.30, 0.0), (KZ - 0.28, KZ)):
            for a, b in ((x0 - 0.22, SX - 1.30), (SX + 1.30, x1 + 0.22)):
                bx("wo_hk", ((a + b) / 2, 0.02, (z0 + z1) / 2), (b - a, 0.05, z1 - z0 - 0.004), m["wo_cut"], e, 0.003)
                for i in range(int((b - a) / 0.42)):
                    bx("wo_hj", (a + 0.24 + 0.42 * i, -0.012, (z0 + z1) / 2 - 0.02), (0.060, 0.030, 0.170), m["wo_wood"], e, 0.003)
            for q in (0.42, 1.98):                              # the edges of the hole
                SN.wallx("wo_he", SX - 1.30, SX + 1.30, q, z0, z1, m["wo_cut"], e)
            for q in (SX - 1.30, SX + 1.30):
                SN.wally("wo_he", 0.42, 1.98, q, z0, z1, m["wo_cut"], e)
        for x in (x0 - 0.11, x1 + 0.11):
            bx("wo_hk", (x, 0.02, -1.45), (0.22, 0.05, 8.10), m["wo_stone"], e, 0.003)
        # upstairs: my bed's end, a picture
        q = AK._hung(m, 1, 0.40, 0.30)
        q.parent, q.matrix_local = e, tr((SX - 2.2, yb - 0.008, 1.95))
        # the kitchen
        k = self.k = H.empty("wo_ki", e, (0, 0, KZ))
        bx("wo_c1", (SX - 1.95, yb - 0.31, 0.43), (2.20, 0.60, 0.86), m["wo_cab"], k, 0.006), bx("wo_c2", (SX - 1.95, yb - 0.32, 0.88), (2.26, 0.66, 0.045), m["wo_top"], k, 0.006)
        for i in range(4):
            x = SX - 2.78 + 0.55 * i
            bx("wo_c3", (x, yb - 0.622, 0.44), (0.50, 0.018, 0.72), m["wo_cab"], k, 0.006)
            SA.BY_ball("wo_c4", 0.016, m["be_brass"], k, 16, 10).location = (x + 0.19, yb - 0.645, 0.70)
        bx("wo_c5", (SX - 2.10, yb - 0.18, 1.86), (1.70, 0.34, 0.62), m["wo_cab"], k, 0.006)
        for i in range(3):
            bx("wo_c6", (SX - 2.66 + 0.56 * i, yb - 0.356, 1.86), (0.52, 0.016, 0.56), m["wo_cab"], k, 0.006)
        q = {o.name for o in e.children}
        SN.window(M, e, SX + 1.45, SX + 2.45, KZ + 1.10, KZ + 2.00, yb)
        f = H.empty("wo_fr", k, (SX + 2.62, yb - 0.36, 0))      # the fridge
        bx("wo_f1", (0, 0, 0.86), (0.66, 0.62, 1.66), m["wo_enam"], f, 0.05)
        bx("wo_f2", (0, -0.312, 1.14), (0.62, 0.010, 0.012), m["wo_wood"], f, 0.0)
        D.tube("wo_f3", [V3((-0.24, -0.350, 0.80)), V3((-0.24, -0.350, 1.06))], 0.012, m["wo_silv"], f), D.tube("wo_f3", [V3((-0.24, -0.350, 1.22)), V3((-0.24, -0.350, 1.42))], 0.012, m["wo_silv"], f)
        q = AK._hung(m, 0, 0.14, 0.18)
        q.parent, q.matrix_local = f, tr((0.10, -0.316, 1.52))
        t = H.empty("wo_tb", k, (SX + 2.08, 1.20, 0))           # a table in front
        lathe("wo_t1", [(0.0001, 0.70), (0.44, 0.70), (0.46, 0.715), (0.45, 0.735), (0.0001, 0.735)], m["wo_top"], t, (0, 0, 0), 64), lathe("wo_t2", [(0.20, 0.0), (0.20, 0.02), (0.05, 0.05), (0.04, 0.35), (0.06, 0.66), (0.10, 0.70)], m["wo_top"], t, (0, 0, 0), 32)
        lathe("wo_t3", [(0.0001, 0.750), (0.05, 0.750), (0.155, 0.80), (0.150, 0.80), (0.05, 0.756), (0.0001, 0.756)], m["wo_enam"], t, (0.02, -0.02, 0.0), 44)
        for i, (x, y, c) in enumerate(((0.05, 0.0, "wo_cur"), (-0.045, 0.03, "be_ocher"), (0.0, -0.06, "be_moss"))):
            o = SA.BY_ball("wo_t4", 0.042, m[c], t, 24, 16)
            o.location = (0.02 + x, -0.02 + y, 0.802 + 0.012 * (i == 2))
        self.lam = BE.Lamp(m, "wo_kl")
        self.lam.set((SX + 2.08, 1.20, -0.30), KZ + 1.62, 0.0)
        self.clk = Dial(m, k, (SX - 0.98, yb - 0.02, 1.98), 0.15)
        # the cellar
        c = H.empty("wo_ce", e, (0, 0, CZ))
        for z in (0.55, 1.10, 1.62):
            bx("wo_s1", (SX + 2.12, yb - 0.17, z), (1.62, 0.30, 0.030), m["wo_wood"], c, 0.003)
        for x in (SX + 1.34, SX + 2.90):
            bx("wo_s2", (x, yb - 0.17, 0.92), (0.045, 0.30, 1.84), m["wo_wood"], c, 0.003)
        r = random.Random(3)
        for z in (0.565, 1.115, 1.635):
            x = SX + 1.44
            while x < SX + 2.80:
                w, h = r.uniform(0.042, 0.064), r.uniform(0.12, 0.20)
                k_ = r.choice(("wo_glass", "wo_pen2", "be_ocher", "wo_glass", "wo_cur"))
                lathe("wo_s3", [(0.0001, 0.0), (w, 0.004), (w, h * 0.78), (w * 0.72, h * 0.90), (w * 0.74, h), (0.0001, h)], m[k_], c, (x + w, yb - 0.17 + r.uniform(-0.05, 0.05), z), 22)
                x += 2 * w + r.uniform(0.01, 0.05)
        b = H.empty("wo_bo_", c, (SX - 2.30, yb - 0.62, 0))     # the boiler
        lathe("wo_b1", [(0.0001, 0.10), (0.40, 0.10), (0.43, 0.14), (0.43, 1.30), (0.36, 1.46), (0.12, 1.54), (0.0001, 1.54)], m["wo_plate"], b, (0, 0, 0), 60)
        for z in (0.42, 1.12):
            SA.BY_ring("wo_b2", 0.434, 0.016, m["wo_wood"], b, 60, 10).matrix_local = tr((0, 0, z)) @ rot(G2, 4, "X")
        bx("wo_b3", (0, -0.425, 0.66), (0.34, 0.05, 0.30), m["wo_wood"], b, 0.02)
        for i in range(4):
            bx("wo_b4", (0, -0.4535, 0.58 + 0.055 * i), (0.24, 0.006, 0.026), m["wo_fire"], b, 0.0)
        D.tube("wo_b5", D.bez([V3((0, 0, 1.5)), V3((0.0, 0.05, 1.86)), V3((0.18, 0.20, 2.02)), V3((0.70, 0.30, 2.06)), V3((1.02, 0.34, 2.08))], 30), 0.075, m["wo_plate"], b)
        for q in ((-0.28, -0.24), (0.28, -0.24), (0, 0.32)):
            bx("wo_b6", (q[0], q[1], 0.05), (0.07, 0.07, 0.10), m["wo_wood"], b, 0.005)
        for i, (x, y, w, h) in enumerate(((SX - 1.56, 2.55, 0.42, 0.34), (SX - 1.60, 2.52, 0.34, 0.26))):
            bx("wo_x", (x, y, 0.17 + 0.31 * i), (w, w * 0.8, h - 0.004), m["be_wood"], c, 0.004).rotation_euler.z = 0.2 - 0.35 * i
        # the earth under it, with what got lost there
        SN.wallx("wo_ew", x0 - 0.22, x1 + 0.22, 2.60, EZ - 1.2, CZ - 0.001, m["wo_soil"], e)
        for s, a, b_ in ((-1, x0 - 0.22, SX - 1.36), (1, SX + 1.36, x1 + 0.22)):
            K.sheet("wo_ef", lambda u, v, a=a, b_=b_, s=s: (a + (b_ - a) * u + (0.10 * np.sin(9 * v + s) + 0.06 * np.sin(23 * v)) * (u if s < 0 else 1 - u), 0.03 + 0.05 * np.sin(7 * u + 11 * v) + 0.0 * u, CZ - 0.02 + (EZ - 1.2 - CZ) * v), 60, 90, m["wo_soil"], e, 0.004)
            K.sheet("wo_es", lambda u, v, s=s: (SX + s * (1.36 + 0.10 * np.sin(9 * v + s) * s + 0.06 * np.sin(23 * v) * s), 0.03 + 2.6 * u, CZ - 0.02 + (EZ - 1.2 - CZ) * v), 20, 90, m["wo_soil2"], e, 0.004)
        g = np.random.default_rng(12)
        peb = [D.rock_mesh(random.Random(i), m["wo_peb"], False) for i in range(5)]
        for i in range(46):
            s = -1 if i % 2 else 1
            x, z = SX + s * g.uniform(1.62, 3.20), g.uniform(EZ - 1.0, CZ - 0.16)
            o = MC.put("wo_pe", peb[i % 5], tr((x, -0.005, z)) @ rot(g.uniform(0, 6), 4, "Y") @ Matrix.Diagonal((*(g.uniform(0.05, 0.15) * g.uniform(0.7, 1.2, 3)), 1)), e)
        L = []
        for i in range(26):                                     # roots that come down to have a look
            s = -1 if i % 2 else 1
            x, y, z = SX + s * g.uniform(1.42, 3.0), -0.02, CZ - 0.03 - g.uniform(0, 1.6)
            P = [(x, y, z)]
            for j in range(9):
                x, y, z = x + g.normal(0, 0.05) - s * 0.03, y - 0.004 + g.normal(0, 0.006), z - g.uniform(0.05, 0.13)
                P.append((x, y, z))
            L.append(P)
        E.tubes("wo_rt", L, 0.012, m["wo_root"], e, 7)
        P = [((0.012 + 0.022 * a / (2 * PI)) * C(a), 0, (0.012 + 0.022 * a / (2 * PI)) * S(a)) for a in np.linspace(0, 6.6 * PI, 130)]
        rows = []                                               # an old snail
        for i, q in enumerate(P):
            c_ = V3(q)
            d = V3((c_.x, 0, c_.z)).normalized()
            w = 0.0088 + 0.0105 * i / 130 * 1.25
            rows.append([tuple(c_ + d * (C(b2) * w) + V3((0, 1, 0)) * (S(b2) * w * 1.3)) for b2 in [2 * PI * j / 16 for j in range(16)]])
        o = D.loft("wo_am", rows, m["wo_face"], e, cap=True)
        o.scale, o.location = (2.3,) * 3, (SX + 2.05, -0.02, EZ + 1.55)
        o = SA.BY_ball("wo_mb", 0.05, m["wo_cur"], e, 24, 16)   # and a marble somebody missed for years
        o.location = (SX - 1.86, -0.04, EZ + 1.9)
        self.li = [BZ.lamp(f"wo_cl{i}", "POINT", c_, 0, 0.12) for i, c_ in enumerate(((1.0, 0.72, 0.42), (1.0, 0.42, 0.12), (1.0, 0.80, 0.55)))]
        self.li[0].location, self.li[1].location, self.li[2].location = (SX + 2.08, 0.9, KZ + 1.35), (SX - 2.2, 1.35, CZ + 0.66), (SX, -2.2, 1.3)
        self.cat = AK.cat_(dict(m, ak_plum=m["wo_cur"]))
        p = self.pl = H.empty("wo_cp")                          # the piece of our floor under her bed
        bx("wo_cp1", (0, 0, -0.015), (2.34, 1.36, 0.028), m["wo_floor"], p, 0.0), bx("wo_cp2", (0, 0, -0.105), (2.30, 1.32, 0.150), m["wo_cut"], p, 0.004)
        for i in range(5):
            bx("wo_cp3", (-0.94 + 0.47 * i, -0.672, -0.115), (0.07, 0.02, 0.15), m["wo_wood"], p, 0.003)
        self.pobs = [o for o in fam(p) if o.type != "EMPTY"]
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    @staticmethod
    def bed(z):
        """Its head to the right; its own frame has the head at y = 2.225 and its middle at 1.19."""
        return tr((SX - 1.19 + 0.0, 1.20, z)) @ rot(-G2, 4, "Z")

    def set(self, on=True, t=0.0, z=None):
        """z: how deep the piece of floor with her bed is."""
        self.e.location = (0, 0, 0) if on else (0, 0, -600)
        self.pl.matrix_world = tr((SX, 1.20, z)) if on and z is not None else FAR
        self.lam.set((SX + 2.08, 1.20, -0.30) if on else None, KZ + 1.62, 26.0)
        for li, w in zip(self.li, (16.0, 14.0 * (1 + 0.18 * S(13 * t) + 0.10 * S(31 * t)), 22.0)):
            li.data.energy = w if on else 0.0
        if on:
            self.clk.set(12.12)


class Dial:
    """A clock face that looks to -Y; set(hour)."""

    def __init__(self, m, par, at, r=0.15, n=0):
        e = H.empty("wo_di", par, at)
        o = lathe("wo_d1", [(0.0001, 0.0), (r, 0.0), (r, 0.012), (r * 1.10, 0.020), (r * 1.14, 0.0), (r * 1.10, -0.02)], m["wo_wood"], e, (0, 0, 0), 64)
        o.matrix_local = rot(G2, 4, "X")
        o = lathe("wo_d2", [(0.0001, 0.0045), (r * 0.985, 0.0045), (r * 0.985, 0.001)], m["wo_face"], e, (0, 0, 0), 64)
        o.matrix_local = rot(G2, 4, "X")
        for i in range(12):
            a = 2 * PI * i / 12
            q = bx("wo_d3", (0, 0, 0), (r * (0.050 if i % 3 else 0.085), 0.004, r * (0.13 if i % 3 else 0.20)), m["wo_ink"], e, 0.0)
            q.matrix_local = rot(a, 4, "Y") @ tr((0, -0.0075, r * (0.86 if i % 3 else 0.82)))
        self.h = []
        for w, l_, y in ((0.090, 0.56, -0.0115), (0.055, 0.82, -0.0150)):
            q = H.empty("wo_d4", e, (0, y, 0))
            bx("wo_d5", (0, 0, r * (l_ / 2 - 0.06)), (r * w, 0.003, r * (l_ + 0.12)), m["wo_ink"], q, 0.0)
            self.h.append(q)
        q = lathe("wo_d6", [(0.0001, 0.020), (r * 0.07, 0.019), (r * 0.07, 0.004)], m["wo_ink"], e, (0, 0, 0), 24)
        q.matrix_local = rot(G2, 4, "X")
        self.set(3.0)

    def set(self, h):
        self.h[0].rotation_euler.y, self.h[1].rotation_euler.y = h / 12 * 2 * PI, (h % 1) * 2 * PI


# ---------------------------------------------------------------- what is under all of it
class Lantern:
    """A little lantern on a hook at the foot of a bed. at(M)."""

    def __init__(self, m, name="wo_la"):
        e = self.e = H.empty(name)
        lathe(name + "1", [(0.0001, 0.0), (0.042, 0.0), (0.046, 0.010), (0.034, 0.018), (0.0001, 0.018)], m["be_brass"], e, (0, 0, 0), 28)
        lathe(name + "2", [(0.0001, 0.150), (0.034, 0.128), (0.044, 0.120), (0.040, 0.116), (0.0001, 0.116)], m["be_brass"], e, (0, 0, 0), 28)
        o = lathe(name + "3", [(0.0001, 0.024), (0.026, 0.026), (0.033, 0.060), (0.028, 0.100), (0.0001, 0.112)], m["wo_lant"], e, (0, 0, 0), 28)
        o.visible_shadow = False
        for a in range(4):
            q = a * G2 + 0.78
            E.tubes(name + "4", [[(0.038 * C(q), 0.038 * S(q), 0.012), (0.038 * C(q), 0.038 * S(q), 0.122)]], 0.0022, m["be_brass"], e, 6)
        q = SA.BY_ring(name + "5", 0.026, 0.0024, m["be_brass"], e, 28, 8)
        q.location = (0, 0, 0.172)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.e.matrix_world = FAR


class Lake:
    """Black water, silver trees standing in it, beds on it. set(on, t, bow=[(frame of a bed, which)], rings=[(x, y, r, a)])."""

    def __init__(self, m, many=16):
        self.m = m
        e = self.e = H.empty("wo_lake")
        wm, self.w, self.rip = KH.water("wo_water", 0.030)
        V.grid("wo_wat", 2, 2, lambda u, v: (WX - 90 + 180 * u, -60 + 190 * v, 0.0 * u), wm).parent = e
        r = random.Random(11)
        tm = dict(m, bark=m["wo_bark"], leafx=m["wo_leaf"])
        self.tm = [RA.oak(random.Random(s), tm, h, w, 15000) for s, h, w in ((3, 8.6, 4.2), (8, 10.5, 4.0), (21, 9.4, 5.0))]
        self.trees = []
        n = 0
        for side in (-1, 1):
            for row, (a, b) in enumerate(((8.5, 12.5), (15.5, 21.0), (25.0, 34.0))):
                y = -16.0 + 3.0 * row
                while y < 66:
                    x = side * r.uniform(a, b)
                    if math.hypot(x, y - 34.0) > 13.5:
                        k = r.uniform(0.85, 1.30)
                        o = MC.put("wo_tree", self.tm[n % 3], tr((WX + x, y, -0.25)) @ rot(r.uniform(0, 6.28), 4, "Z") @ Matrix.Scale(k, 4), e)
                        self.trees.append((WX + x, y, k))
                    n += 1
                    y += r.uniform(5.2, 8.5)
        for i in range(9):                                      # behind the hall
            x, y = -26 + 6.5 * i + r.uniform(-1.5, 1.5), r.uniform(50, 60)
            MC.put("wo_tree", self.tm[i % 3], tr((WX + x, y, -0.25)) @ rot(r.uniform(0, 6.28), 4, "Z") @ Matrix.Scale(r.uniform(1.0, 1.5), 4), e)
        g = np.random.default_rng(3)
        self.lp, self.lv = np.stack([g.uniform(-9, 9, 260), g.uniform(-14, 26, 260), g.uniform(0, 12, 260)], 1), g.uniform(0.35, 0.75, 260)
        self.lf = BA.Flocks("wo_fall", 260, m["wo_leaf"], 0.030, 7)
        self.rg = []
        for i in range(8):
            o = lathe("wo_rgs", [(0.985, 0.0), (0.993, 0.010), (1.0, 0.013), (1.007, 0.010), (1.015, 0.0)], wm, e, (0, 0, 0), 90, False)
            self.rg.append(o)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True, t=0.0, rings=(), leaves=True, off=(0.0, 0.0)):
        self.e.location = (0, 0, 0) if on else (0, 0, -600)
        self.w.default_value = 0.30 * t
        for i, o in enumerate(self.rg):
            q = rings[i] if on and i < len(rings) else None
            o.matrix_world = tr((q[0], q[1], 0.0)) @ Matrix.Diagonal((q[2], q[2], q[3], 1)) if q else FAR
        if not (on and leaves):
            self.lf.set(None)
            return
        P = self.lp.copy()
        P[:, 2] = (P[:, 2] - self.lv * t) % 12.0
        P[:, 0] += 0.5 * np.sin(1.1 * t + P[:, 1]) + WX + off[0]
        P[:, 1] += 0.4 * np.sin(0.9 * t + 3 * P[:, 0]) + off[1]
        self.lf.set(P)


class Hall:
    """The dance hall on its island: open all round, twelve columns, a dome, candles, a clock. set(on, t, hour, e)."""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("wo_hall", None, tuple(HC))
        lathe("wo_fl0", [(0.0001, FL), (8.10, FL), (8.16, FL - 0.03), (8.16, FL - 0.14), (8.02, FL - 0.18), (8.02, -0.4)], m["wo_step"], e, (0, 0, -0.004), 160)
        lathe("wo_fl1", [(0.0001, FL), (6.45, FL)], m["wo_inlay"], e, (0, 0, 0), 128, False)
        for i in range(5):                                      # steps out of the water
            z = FL - 0.18 * (i + 1)
            r = 8.02 + 0.34 * (i + 1)
            a = np.linspace(-G2 - 0.42, -G2 + 0.42, 40)
            P = [(r * C(q), r * S(q)) for q in a] + [(7.7 * C(q), 7.7 * S(q)) for q in a[::-1]]
            o = RI.plate("wo_stp", P, 0.18, m["wo_step"], (), 0.012)
            o.data.transform(rot(-G2, 4, "X"))
            o.parent, o.location = e, (0, 0, z - 0.0)
        prof = [(0.36, 0.0), (0.36, 0.10), (0.33, 0.13), (0.33, 0.20), (0.27, 0.25), (0.255, 0.30), (0.262, 1.4), (0.235, 3.2), (0.215, 4.02), (0.235, 4.06), (0.235, 4.12), (0.215, 4.15), (0.30, 4.34), (0.36, 4.40), (0.36, 4.52)]
        n, rows = 96, []
        fine = []
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            k = max(1, int((z1 - z0) / 0.16))
            fine += [(r0 + (r1 - r0) * j / k, z0 + (z1 - z0) * j / k) for j in range(k)]
        fine.append(prof[-1])
        for r_, z in fine:
            fl = 0.018 * sm((z - 0.32) / 0.1) * sm((4.00 - z) / 0.1)
            rows.append([((r_ - fl * abs(S(8 * q)) ** 0.7) * C(q), (r_ - fl * abs(S(8 * q)) ** 0.7) * S(q), z) for q in [2 * PI * j / n for j in range(n)]])
        col = D.loft("wo_col", rows, m["wo_marb"], None, cap=True)
        self.col = [math.radians(-90 + 15 + 30 * i) for i in range(12)]
        for i, a in enumerate(self.col):
            o = col if i == 0 else MC.put("wo_col", col.data)
            o.parent, o.matrix_local = e, tr((RH * C(a), RH * S(a), FL))
        lathe("wo_beam", [(6.60, FL + 4.52), (7.42, FL + 4.52), (7.42, FL + 4.72), (7.50, FL + 4.76), (7.50, FL + 5.06), (7.62, FL + 5.14), (7.62, FL + 5.20), (6.60, FL + 5.20), (6.60, FL + 4.52)], m["wo_marb"], e, (0, 0, 0), 160, False)
        dm = [(7.20 * C(q), FL + 5.18 + 4.10 * S(q)) for q in np.linspace(0, G2, 40)]
        o = lathe("wo_dom", [(max(r, 0.001), z) for r, z in dm], m["wo_dome"], e, (0, 0, 0), 128, False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.06
        o.visible_shadow = False
        for i in range(24):                                     # its ribs
            a = 2 * PI * i / 24
            E.tubes("wo_rib", [[(0.992 * r * C(a), 0.992 * r * S(a), FL + 5.18 + (z - FL - 5.18) * 0.992 - 0.02) for r, z in dm]], 0.030, m["wo_silv"], e, 8)
        g = np.random.default_rng(6)
        L = []                                                  # silver leaves instead of stars
        for i in range(420):
            a, q = g.uniform(0, 2 * PI), math.asin(g.uniform(0.02, 0.97))
            p = V3((7.12 * C(q) * C(a), 7.12 * C(q) * S(a), FL + 5.18 + 4.04 * S(q)))
            nn = -V3((p.x / 7.1 ** 2, p.y / 7.1 ** 2, (p.z - FL - 5.18) / 4.04 ** 2)).normalized()
            L.append(tr(p + nn * 0.05) @ nn.to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(g.uniform(0, 6), 4, "Z") @ Matrix.Scale(g.uniform(0.07, 0.16), 4))
        vs, fs = [], []
        for M in L:
            b = len(vs)
            vs += [tuple(M @ V3(q)) for q in ((0, -1.0, 0), (0.42, -0.2, 0.06), (0.30, 0.55, 0.05), (0, 1.0, 0), (-0.30, 0.55, 0.05), (-0.42, -0.2, 0.06))]
            fs += [(b, b + 1, b + 2, b + 3), (b, b + 3, b + 4, b + 5)]
        E.solid("wo_dlv", vs, fs, m["wo_silv"], e, smooth=False)
        # candles: a great ring on a chain, a small one under it, two on every column
        self.fl = []

        def candle(par, p, h=0.16):
            lathe("wo_ca", [(0.0001, 0.0), (0.034, 0.002), (0.040, 0.012), (0.016, 0.018), (0.016, 0.018 + h), (0.0001, 0.018 + h)], m["wo_wax"], par, (0, 0, 0), 16).location = p
            o = SA.BY_ball("wo_cf", 1.0, m["wo_flame"], par, 12, 10)
            o.location, o.scale, o.visible_shadow = (p[0], p[1], p[2] + 0.018 + h + 0.040), (0.0115, 0.0115, 0.038), False
            self.fl.append(o)
        c = H.empty("wo_chd", e, (0, 0, FL + 3.55))
        for R_, z, k in ((1.30, 0.0, 20), (0.72, 0.42, 12)):
            SA.BY_ring("wo_cr1", R_, 0.028, m["wo_silv"], c, 90, 12).matrix_local = tr((0, 0, z)) @ rot(G2, 4, "X")
            for i in range(k):
                a = 2 * PI * (i + 0.5) / k
                candle(c, (R_ * C(a), R_ * S(a), z + 0.028))
            for i in range(6):
                a = 2 * PI * i / 6
                E.tubes("wo_cr2", [[(R_ * C(a), R_ * S(a), z), (0.5 * R_ * C(a), 0.5 * R_ * S(a), z + 0.55 * (1.55 - z)), (0.03 * C(a), 0.03 * S(a), 1.55)]], 0.010, m["wo_silv"], c, 7)
        E.tubes("wo_cr3", [[(0, 0, 1.5), (0, 0, 5.6)]], 0.018, m["wo_silv"], c, 8)
        for a in self.col:
            q = H.empty("wo_sc", e, ((RH - 0.36) * C(a), (RH - 0.36) * S(a), FL + 2.05))
            q.rotation_euler.z = a
            E.tubes("wo_sc1", [[(0.14, 0, 0.0), (0.0, 0, -0.10), (-0.10, 0, 0.0)], [(0.14, 0, 0.0), (0.0, 0.14, -0.06), (-0.04, 0.20, 0.0)], [(0.14, 0, 0.0), (0.0, -0.14, -0.06), (-0.04, -0.20, 0.0)]], 0.011, m["wo_silv"], q, 8)
            for p in ((-0.10, 0, 0), (-0.04, 0.20, 0), (-0.04, -0.20, 0)):
                candle(q, p, 0.13)
        # the clock at the far end
        k = self.k = H.empty("wo_gc", e, (0.0, 6.62, FL))
        bx("wo_g1", (0, 0, 0.30), (0.92, 0.46, 0.60), m["wo_wood"], k, 0.02), bx("wo_g2", (0, 0.02, 1.30), (0.66, 0.36, 1.50), m["wo_wood"], k, 0.015), bx("wo_g3", (0, 0, 2.52), (1.02, 0.46, 1.02), m["wo_wood"], k, 0.02)
        bx("wo_g4", (0, -0.165, 1.30), (0.44, 0.012, 1.20), m["wo_ink"], k, 0.0)
        for z, w in ((0.62, 0.98), (2.02, 1.08), (3.05, 1.10)):
            bx("wo_g5", (0, 0, z), (w, 0.52, 0.060), m["wo_silv"], k, 0.012)
        o = RI.plate("wo_g6", [(0.50 * C(q), 0.30 * S(q)) for q in np.linspace(0, PI, 40)], 0.40, m["wo_wood"], (), 0.01)
        o.parent, o.location = k, (0, 0.0, 3.08)
        self.pen = H.empty("wo_pn", k, (0, -0.185, 1.86))
        E.tubes("wo_pn1", [[(0, 0, 0), (0, 0, -0.86)]], 0.009, m["wo_silv"], self.pen, 8)
        q = lathe("wo_pn2", [(0.0001, -0.012), (0.105, -0.008), (0.105, 0.008), (0.0001, 0.012)], m["wo_silv"], self.pen, (0, 0, 0), 48)
        q.matrix_local = tr((0, 0, -0.90)) @ rot(G2, 4, "X")
        self.dial = Dial(m, k, (0, -0.235, 2.53), 0.41)
        self.li = [BZ.lamp("wo_hl0", "POINT", (1.0, 0.80, 0.55), 0, 0.55), BZ.lamp("wo_hl1", "AREA", (0.70, 0.80, 1.0), 0, 9.0)]
        self.li[0].location = tuple(HC + V3((0, 0, FL + 3.35)))
        self.li[1].matrix_world = tr(HC + V3((0, 0, FL + 4.9)))
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True, t=0.0, hour=0.2, e=1.0):
        self.e.location = tuple(HC) if on else (WX, 34, -600)
        self.li[0].data.energy, self.li[1].data.energy = (900.0 * e, 420.0 * e) if on else (0, 0)
        if on:
            self.dial.set(hour)
            self.pen.rotation_euler.y = 0.13 * S(PI * t)
            for i, o in enumerate(self.fl):
                o.scale.z = 0.038 * (1 + 0.16 * S(11 * t + 1.7 * i) + 0.10 * S(23 * t + i))


# ---------------------------------------------------------------- who dances there
def _body(p, names=("l_coat", "l_seat", "l_collar")):
    """on(x, z, lift, side): the point of the front (side -1) or back of somebody's clothes, in his own frame."""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    vs, fs = [], []
    for o in p.g.root.children:
        if o.type == "MESH" and o.name.startswith(names):
            n = len(vs)
            q = o.evaluated_get(dg)
            me = q.to_mesh()
            vs += [o.matrix_basis @ v.co for v in me.vertices]
            fs += [tuple(n + i for i in f.vertices) for f in me.polygons]
            q.to_mesh_clear()
    T = BVHTree.FromPolygons(vs, fs)

    def on(x, z, lift=0.004, side=-1):
        h = T.ray_cast(V3((x, side * 0.6, z)), V3((0, -side, 0)))[0]
        return (x, (h.y if h is not None else side * 0.10) + side * lift, z)

    def about(a, z, lift=0.004):
        d = V3((C(a), S(a), 0))
        h = T.ray_cast(V3((0, 0, z)) + d * 0.6, -d)[0]
        h = h if h is not None else V3((0, 0, z)) + d * 0.15
        return tuple(h + d * lift)
    on.about = about
    return on


def _paint(L, a, m):
    for o in L:
        if o.type in ("MESH", "CURVE"):
            for i, q in enumerate(o.data.materials):
                if q is not None and q.name.split(".")[0] in a:
                    o.data.materials[i] = m


def _gloves(p, m):
    for h in p.g.hands:
        _paint([h.ob, h.nob], [q.name.split(".")[0] for o in (h.ob, h.nob) for q in o.data.materials], m["wo_glove"])
        lathe("wo_gc", [(0.0330, -0.052), (0.0345, -0.050), (0.0335, -0.020), (0.0315, 0.004)], m["wo_glove"], h.root, (0, 0.002, 0), 30, False).modifiers.new("t", "SOLIDIFY").thickness = 0.003


def gent_(m, nm, k, skin, coat, hair, sculpt, warp, seed, comb=(1, 6000, 0.05)):
    """Somebody who has danced for three hundred years: a tailcoat, white gloves, and trousers that end where his feet used to begin."""
    p = BA.man(m, nm, k, skin, coat, coat, hair, sculpt, warp, seed)
    BA.nohat(p), TG.manhair(p, m, hair, seed, *comb)
    for q in [o.name for o in fam(p.g.root) if o.name.startswith(("l_pocket", "l_flap", "l_button"))]:
        bpy.data.objects.remove(bpy.data.objects[q])
    g = p.g.root
    on = _body(p)
    _paint([o for o in g.children if o.name.startswith("l_collar")], [coat], m["wo_glove"])

    def sheet(name, zz, x0, x1, lift, mat, n=16):
        R = [[on(x0(z) + (x1(z) - x0(z)) * u, z, lift) for u in np.linspace(0, 1, n)] for z in zz]
        o = E.solid(name, [q for r in R for q in r], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(zz) - 1) for i in range(n - 1)], mat, g)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        return o
    w1 = lambda z: float(np.interp(z, (1.00, 1.12, 1.24, 1.31), (0.004, 0.044, 0.064, 0.050)))     # noqa: E731
    sheet("wo_fr", np.linspace(1.312, 1.00, 24), lambda z: -w1(z), w1, 0.0030, m["wo_glove"])
    w2 = lambda z: float(np.interp(z, (0.850, 0.900, 1.00, 1.08, 1.13), (0.020, 0.066, 0.074, 0.066, 0.056)))     # noqa: E731
    v2 = lambda z: float(np.interp(z, (0.85, 1.02, 1.13), (0.0008, 0.0008, 0.044)))     # noqa: E731
    for s in (-1, 1):
        sheet("wo_vs", np.linspace(1.13, 0.850, 24), lambda z: s * v2(z), lambda z: s * w2(z), 0.0052, m["wo_vest"], 10)
        lo = lambda z: float(np.interp(z, (0.90, 1.06, 1.20, 1.30), (0.066, 0.068, 0.062, 0.050)))     # noqa: E731
        hi = lambda z: float(np.interp(z, (0.90, 1.06, 1.17, 1.19, 1.30), (0.070, 0.094, 0.118, 0.098, 0.072)))     # noqa: E731
        sheet("wo_lp", np.linspace(1.300, 0.90, 30), lambda z: s * lo(z), lambda z: s * hi(z), 0.0085, m["wo_slate" if coat != "wo_slate" else "wo_mist"], 8)
        q = SA.BY_ball("wo_bt", 0.019, m["wo_glove"], g, 18, 12)
        q.location, q.scale, q.rotation_euler = (s * 0.021, on(0, 1.300, 0.010)[1] - 0.004, 1.308), (1.0, 0.45, 0.62), (0, s * 0.15, 0)
    SA.BY_ball("wo_bk", 0.0085, m["wo_glove"], g, 14, 10).location = (0, on(0, 1.300, 0.016)[1] - 0.004, 1.308)
    for z in (0.905, 0.955, 1.005):
        SA.BY_ball("wo_bb", 0.0068, m["wo_silv"], g, 14, 10).location = on(0.009, z, 0.007)
    # the tails
    n = 96
    zz = np.linspace(1.030, 0.480, 30)
    rows = []
    for z in zz:
        d = float(np.interp(z, (0.48, 0.80, 0.875, 0.92, 0.96, 1.03), (2.25, 2.02, 1.72, 1.05, 0.62, 0.52)))
        a = np.linspace(d, 2 * PI - d, n)
        wx, wy = float(np.interp(z, (0.48, 0.70, 0.90, 1.03), (0.205, 0.200, 0.188, 0.184))), float(np.interp(z, (0.48, 0.70, 0.90, 1.03), (0.186, 0.180, 0.162, 0.152)))
        cut = 0.10 * np.clip(1 - np.abs(a - PI) / 0.16, 0, 1) * np.clip((0.62 - z) / 0.14, 0, 1)
        rows.append([(wx * S(q), -wy * C(q) + 0.004, z + float(c)) for q, c in zip(a, cut)])
    o = D.loft("ak_ct", rows, m[coat], g, cap=False, closed=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
    v = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", v)
    p.tails, p.tails0 = o, v.reshape(-1, 3).copy()
    # his trousers end here
    for th, sh, ft in p.g.leg:
        for e in (sh, ft):
            for q in [o.name for o in e.children if o.name.startswith(("l_boot", "l_foot", "l_sole"))]:
                bpy.data.objects.remove(bpy.data.objects[q])
        r = random.Random(seed)
        A_ = [2 * PI * i / 48 for i in range(48)]
        jag = [r.uniform(-0.010, 0.012) + 0.008 * S(5 * a) for a in A_]
        D.loft(nm + "_hem", [[((0.0640 + 0.004 * u) * C(a), (0.0670 + 0.004 * u) * S(a) + 0.006, -0.135 - 0.050 * u + jag[i] * u) for i, a in enumerate(A_)] for u in np.linspace(0, 1, 6)], m[coat], sh, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003
        E.solid(nm + "_nil", [(0, 0.006, -0.158)] + [(0.0630 * C(a), 0.0660 * S(a) + 0.006, -0.158) for a in A_], [(0, 1 + (i + 1) % 48, 1 + i) for i in range(48)], m["wo_void"], sh, smooth=False)
        L = []
        for i in range(0, 48, 3):
            a = A_[i] + r.uniform(-0.05, 0.05)
            l_ = r.uniform(0.012, 0.034)
            L.append([(0.0675 * C(a), 0.0705 * S(a) + 0.006, -0.178), (0.0680 * C(a) + r.uniform(-0.004, 0.004), 0.0710 * S(a) + 0.006, -0.178 - l_ * 0.6), (0.0680 * C(a) + r.uniform(-0.010, 0.010), 0.0710 * S(a) + 0.006 + r.uniform(-0.008, 0.008), -0.178 - l_)])
        E.tubes(nm + "_thr", L, 0.0011, m[coat], sh, 5)
    _gloves(p, m)
    p.man = True
    return p


def tails(p, floor=None):
    """What hangs behind gives way: to the legs, and to the floor when he sits (floor: its height in his own frame)."""
    v = p.tails0.copy()
    if floor is not None:
        d = np.maximum(0, floor + 0.012 - v[:, 2])
        v[:, 1] += d * 0.96
        v[:, 2] = np.maximum(v[:, 2], floor + 0.012 + 0.0 * d)
    p.tails.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
    p.tails.data.update()


GOWN = ((0.985, 0.150, 0.118, 0), (0.93, 0.176, 0.142, 0), (0.85, 0.202, 0.170, 0.3), (0.70, 0.246, 0.222, 0.9), (0.52, 0.302, 0.286, 1.6), (0.38, 0.344, 0.332, 2.1), (HEM, 0.362, 0.350, 2.3))


def dame_(m, nm, gown, hair, sk, sash="wo_slate"):
    """A lady in a ball gown. It ends a hand above the floor, and there is nothing under it but dark."""
    f = dict(m, ti_sk=m["bz_sk" + sk], ti_hd=m["bz_hd" + sk], ti_nl=m["bz_nl" + ("2" if sk == "2" else "")])
    p = TG._mama(f, gown, hair)
    for L in p.g.leg:
        for e in L:
            for q in [o.name for o in e.children]:
                bpy.data.objects.remove(bpy.data.objects[q])
    _paint([o for o in p.g.root.children], ["fu_jeand"], m[gown])
    a = np.linspace(0, 2 * PI, 96, endpoint=False)
    zz = np.linspace(0.985, HEM, 26)
    G = np.array(GOWN)[::-1]
    rows = []
    for z in zz:
        w, d, u = (float(np.interp(z, G[:, 0], G[:, i])) for i in (1, 2, 3))
        rows.append([((w + 0.011 * u * C(11 * q)) * C(q), (d + 0.011 * u * C(11 * q)) * S(q) + 0.004, float(z) + 0.008 * u * S(4 * q) * float(z < 0.5) * (0.5 - float(z)) / 0.2) for q in a])
    g = p.g.root
    o = D.loft(nm + "_skirt", rows, m[gown], g, cap=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.005
    e_ = [V3(q) for q in rows[-2]]
    nil = E.solid(nm + "_nil", [(0, 0.004, HEM + 0.030)] + [(q.x * 0.965, q.y * 0.965, HEM + 0.030) for q in e_], [(0, 1 + (i + 1) % 96, 1 + i) for i in range(96)], m["wo_void"], g, smooth=False)
    E.tubes(nm + "_trim", [[tuple(q) for q in rows[-1]] + [rows[-1][0]]], 0.0065, m[sash], g, 7)
    # the same gown on the floor
    rw = []
    for i, u in enumerate(np.linspace(0, 1, 26)):
        w, h = 0.150 + 0.44 * u ** 1.15, 0.985 - 0.165 * sm(u * 1.35) ** 0.8 + 0.0
        row = []
        for q in a:
            fr = max(0.0, -S(q))                                # more of it in front, where her knees are
            lift = 0.10 * fr ** 2 * S(PI * min(1.0, u * 1.1))
            x, y = (w + 0.020 * u * C(11 * q)) * C(q), (w * (0.86 + 0.40 * fr) + 0.020 * u * C(11 * q)) * S(q) + 0.004
            row.append((x, y, h + lift - 0.012 * u))
        rw.append(row)
    pud = D.loft(nm + "_pud", rw, m[gown], g, cap=False)
    pud.modifiers.new("t", "SOLIDIFY").thickness = 0.005
    on = _body(p, ("l_coat",))
    R = []
    for j, (z, e_) in enumerate(((0.945, 0.004), (0.955, 0.010), (0.990, 0.012), (1.020, 0.010), (1.030, 0.004))):     # a sash
        R.append([on.about(q, z, e_) for q in a])
    D.loft(nm + "_sash", R, m[sash], g, cap=False)
    for i in range(15):                                         # and pearls
        q = 2 * PI * i / 15
        SA.BY_ball(nm + "_prl", 0.0105, m["wo_silv"], g, 12, 8).location = (0.098 * S(q), -0.090 * C(q) + 0.004, 1.284 - 0.020 * C(q))
    for z in (0.500, 0.415):                                    # two ribbons round the skirt
        w, d, u = (float(np.interp(z, G[:, 0], G[:, i])) for i in (1, 2, 3))
        P = [((w + 0.007 + 0.011 * u * C(11 * q)) * C(q), (d + 0.007 + 0.011 * u * C(11 * q)) * S(q) + 0.004, z) for q in a]
        E.tubes(nm + "_trim", [P + P[:1]], 0.0055, m[sash], g, 7)
    for s in (-1, 1):
        q = SA.BY_ball(nm + "_bow", 0.050, m[sash], g, 22, 14)
        q.location, q.scale, q.rotation_euler = (s * 0.052, 0.166, 0.985), (1.0, 0.36, 0.62), (0, s * 0.3, 0)
    # her hair is up, with a silver leaf in it
    b = SA.BY_ball(nm + "_bun", 0.052, m[hair], p.h.head, 26, 18)
    b.location = (0, 0.066, 0.128)
    for i in range(3):
        q = SA.BY_ball(nm + "_lf", 0.020, m["wo_silv"], p.h.head, 14, 8)
        q.location, q.scale, q.rotation_euler = (-0.030 + 0.024 * i, 0.020 - 0.006 * abs(i - 1), 0.150 + 0.010 * (i == 1)), (0.42, 0.16, 1.0), (0.5, 0.5 * (i - 1), 0)
    _gloves(p, m)
    p.gown, p.puddle, p.man = [o, nil] + [q for q in g.children if q.name.startswith(nm + "_trim")], pud, False
    p.k = getattr(p, "k", 1.0)
    return p


WAITS, LEAD, FOLLOW, HANG, WAVE, DIZZY, SITS, LOOKS, BOWS = range(9)


def attitude(p, q, i=0, M=None, **face):
    """Puts somebody into one of the nine attitudes, standing at M (looking to -Y); for the crowd and for the two who are really there."""
    k, M = p.k, M or Matrix.Identity(4)
    R = M.to_3x3()
    G = lambda w, f, n: B.grip(M @ (V3(w) * k), R @ V3(f).normalized(), R @ V3(n).normalized())     # noqa: E731
    f = dict(lids=0.92, smile=0.45, jaw=0.0, gaze=(0.0, 0.0), nod=0.0, yaw=0.0)
    kw = dict(hands=(None, None), hint=(0.75, 0.35, -0.55), lean=0.02, drop=0.0)
    ft = ((-0.095, 0.01, 0, 0), (0.095, -0.02, 0, 0))
    cu = [((0.26, 0.30, 0.34, 0.40), 0.25)] * 2
    P, floor = M, None
    if q == WAITS:
        kw["hands"] = (G((-0.170, -0.440, 1.050), (0.04, -0.98, 0.14), (0.10, 0.12, 0.98)), G((0.110, 0.165, 0.930), (-0.86, 0.10, -0.40), (0.05, 0.95, 0.15)) if p.man else None)
        kw["hint"], kw["lean"], f["nod"] = (0.75, 0.45, -0.55), 0.06, 0.06
        cu = [((0.10, 0.12, 0.16, 0.22), 0.2), ((0.5, 0.55, 0.6, 0.65), 0.4)]
    elif q in (LEAD, FOLLOW):
        up = q == LEAD
        kw["hands"] = tuple(G((s * 0.270, -0.430, 1.115 + (0.0 if up else 0.032)), (s * 0.10, -0.99, 0.04), (0.0, 0.05, 1.0 if up else -1.0)) for s in (-1, 1))
        kw["hint"], f["smile"], f["yaw"] = (0.85, 0.25, -0.45), 0.5, 0.18 * (-1) ** i
        ft = ((-0.090, 0.10, 0.02, 0.2), (0.090, -0.10, 0.0, 0)) if i % 2 else ((-0.090, -0.10, 0.0, 0), (0.090, 0.10, 0.02, 0.2))
        cu = [((0.55, 0.60, 0.65, 0.70), 0.5)] * 2
    elif q == HANG:
        kw["hands"] = tuple(G((s * 0.150, -0.440, 1.070), (-s * 0.16, -0.97, -0.10), (-s * 0.92, 0.05, -0.30)) for s in (-1, 1))
        kw["lean"], f["jaw"], f["lids"], f["smile"], f["yaw"] = 0.16, 0.50, 1.08, 0.55, 0.22 * (-1) ** i
        ft = ((-0.095, 0.14, 0.03, 0.35), (0.095, 0.20, 0.06, 0.5)) if i % 2 else ((-0.095, 0.20, 0.06, 0.5), (0.095, 0.12, 0.02, 0.3))
        cu = [((0.70, 0.75, 0.80, 0.85), 0.5)] * 2
    elif q == WAVE:
        kw["hands"] = (G((-0.300, -0.140, 1.560), (-0.10, -0.12, 0.98), (0.10, -0.98, -0.12)), G((0.150, -0.440, 1.070), (-0.16, -0.97, -0.10), (-0.92, 0.05, -0.30)))
        kw["lean"], f["jaw"], f["lids"], f["smile"], f["yaw"] = 0.10, 0.70, 1.0, 0.70, -0.30
        ft = ((-0.095, 0.20, 0.06, 0.5), (0.095, 0.12, 0.02, 0.3))
        cu = [((0.05, 0.05, 0.08, 0.12), 0.1), ((0.70, 0.75, 0.80, 0.85), 0.5)]
    elif q == DIZZY:
        kw["hands"] = (G((-0.245, -0.075, 1.350), (0.36, 0.10, 0.93), (0.86, 0.10, -0.34)), G((0.340, -0.200, 1.050), (0.55, -0.55, 0.35), (0.10, -0.35, -0.95)))
        kw["hint"], f["lids"], f["jaw"], f["smile"], f["nod"], f["yaw"], f["gaze"] = (0.85, 0.10, -0.50), 0.38, 0.22, 0.10, 0.10, 0.25 * (-1) ** i, (0.4, 0.5)
        P = M @ rot(0.09 * (-1) ** i, 4, "Y")
        cu = [((0.20, 0.22, 0.26, 0.32), 0.25), ((0.10, 0.12, 0.16, 0.22), 0.1)]
    elif q == SITS:
        floor = 0.760
        P = M @ tr((0, 0, -floor * k))
        kw["drop"], kw["lean"], f["nod"], f["lids"], f["smile"] = 0.0, -0.20, -0.10, 0.62, 0.62
        ft = ((-0.130, -0.700, floor + 0.015, 0.25), (0.140, -0.640, floor + 0.015, 0.25))
        kw["hands"] = tuple(G((s * 0.300, 0.250, 0.110), (s * 0.35, 0.80, -0.42), (0.0, -0.42, -0.90)) for s in (-1, 1))
        kw["hint"] = (0.70, 0.65, 0.10)
        cu = [((0.12, 0.12, 0.15, 0.20), 0.1)] * 2
        f["yaw"] = 0.25 * (-1) ** i
    elif q == LOOKS:
        kw["hands"] = tuple(G((s * 0.215, -0.270, 1.100), (s * 0.20, -0.45, 0.85), (-s * 0.15, -0.90, -0.42)) for s in (-1, 1))
        f["nod"], f["lids"], f["jaw"], f["smile"], f["gaze"], f["yaw"], kw["lean"] = 0.42, 1.05, 0.32, 0.05, (0.0, -0.5), 0.15 * (-1) ** i, 0.12
        cu = [((0.12, 0.14, 0.18, 0.24), 0.1)] * 2
    elif q == BOWS:
        kw["hands"] = (G((-0.060, -0.420, 0.980), (0.86, -0.05, 0.30), (0.10, 0.90, 0.35)), G((0.330, 0.120, 0.930), (0.60, 0.45, -0.50), (0.10, 0.40, -0.90)))
        kw["lean"], f["nod"], f["lids"], f["smile"] = 0.62, 0.12, 0.45, 0.35
        kw["hint"] = (0.80, 0.30, -0.45)
        cu = [((0.12, 0.12, 0.15, 0.20), 0.1)] * 2
    f.update(face)
    p.pose(P, f, None, feet=ft, **kw) if p.man else p.pose(P, f, feet=ft, **kw)
    for h, c in zip(p.g.hands, cu):
        h.set(*c)
    if p.man:
        tails(p, floor)
    else:
        for o in p.gown:
            o.scale = (1, 1, 1) if q != SITS else (1e-4,) * 3
        p.puddle.scale = (1, 1, 1) if q == SITS else (1e-4,) * 3
    p.att = P


W0 = (((0.050, -0.055, -0.050), (-0.0040, 0.0030, 0.0), 0.034), ((-0.050, -0.055, -0.050), (0.0040, 0.0030, 0.0), 0.034), ((0.0, -0.105, -0.020), (0, 0.004, 0.0), 0.020))
W1 = (((0.050, -0.055, -0.050), (0.0070, -0.0030, 0.0), 0.034), ((-0.050, -0.055, -0.050), (-0.0070, -0.0030, 0.0), 0.034), ((0.0, -0.105, -0.020), (0, 0.003, 0.0), 0.020))


def tall_(m):
    """The tall one."""
    p = gent_(m, "tal", 1.24, (0.560, 0.365, 0.275), "wo_ink", "bz_grey", "deacon", W0, 41, (1, 7600, 0.05))
    p.hide()
    return p


def lady0_(m):
    """The one who is always nearest."""
    p = dame_(m, "ldy", "wo_pearl", "bz_hair2", "2")
    return p


def child_(m, i):
    """Other people's brothers and sisters."""
    s, h, st, c = (("2", "bz_hair2", "girl", False), ("3", "bz_hair", "boy", True), ("", "bz_hair2", "boy", False))[i]
    p = SK._kid(m, f"wk{i}", (0.80, 0.72, 0.84)[i], s, h, st, f"wo_k{i}", c, jean=f"wo_k{i}")
    VI._dress(p, m, f"wo_k{i}", BC.PYJ, f"wo_kd{i}", 0.0, 0.0, 1.05)
    return p


def crowdbake(m):
    """Offline (python3 soiree.py): six dancers in nine attitudes, and three children who sit in their beds, into assets/horror/soiree_folk.npz."""
    import belfry as BF
    import fold as FO
    mk = [lambda: gent_(m, "da0", 1.05, SKINS["da0_skin"], "wo_gray", "bz_hair", "deacon", W0, 31), lambda: dame_(m, "da1", "wo_pearl", "bz_hair2", "2"),
          lambda: gent_(m, "da2", 1.10, SKINS["da2_skin"], "wo_ink", "bz_hair2", "deacon", W1, 33), lambda: dame_(m, "da3", "wo_mist", "bz_hair", "3"),
          lambda: gent_(m, "da4", 1.00, SKINS["da4_skin"], "wo_slate", "bz_grey", "deacon", W1, 37), lambda: dame_(m, "da5", "wo_slate", "bz_grey", "", "wo_vest")]
    out, names = {}, []

    def keep(i, q, me, st):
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

    for i, f in enumerate(mk):
        p, st = f(), {}
        L = lambda: list({o.name: o for o in BF.objs_(p) if o.type in ("MESH", "CURVE")}.values())     # noqa: E731
        FO._light(p, BF)
        if p.man:                                               # its points are fewer now
            v = np.empty(len(p.tails.data.vertices) * 3, np.float32)
            p.tails.data.vertices.foreach_get("co", v)
            p.tails0 = v.reshape(-1, 3).copy()
        for q in range(9):
            attitude(p, q, i // 2)
            bpy.context.view_layer.update()
            keep(i, q, MC.bake(f"wo_f{i}{q}", L()), st)
        print(i, len(st["used"]), flush=True)
        for nm in [o.name for o in L()]:
            bpy.data.objects.remove(bpy.data.objects[nm])
    bd = Bed(m, "wo_qk0")
    for i in range(3):
        p, st = child_(m, i), {}
        FO._light(p, BF)
        bd.put(Matrix.Identity(4), "me", 1.16, f"wo_qk{i}")
        la = Lantern(m)
        for q in range(2):
            Q = BE.propped(0.0, 1.285 * p.k, 0.80, 0.0, 1.46, 1.03).translation
            M = tr(Q) @ rot(-0.35, 4, "X")
            R = M.to_3x3()
            G = lambda w, f_, n: B.grip(M @ (V3(w) * p.k), R @ V3(f_).normalized(), R @ V3(n).normalized())     # noqa: E731
            hs = (G((-0.150, -0.300, 0.900), (0.10, -0.95, -0.25), (0.05, 0.25, -0.95)), G((0.150, -0.300, 0.900), (-0.10, -0.95, -0.25), (-0.05, 0.25, -0.95)) if q == 0 else G((0.300, -0.200, 1.400), (0.10, -0.14, 0.98), (-0.05, -0.99, -0.12)))
            p.stand(Q.x, Q.y, 0, Q.z, lean=-0.35, nod=-0.05 - 0.10 * q, head=0.35 * (-1) ** i * (1 - q), hands=hs, hint=(0.80, 0.20, -0.45), face=dict(lids=0.95, smile=0.4 + 0.3 * q, jaw=0.15 * q))
            for j, h in enumerate(p.g.hands):
                h.sign("open" if q and j else "rest")
            for lg in p.g.legs:
                lg.scale = (1e-4,) * 3
            la.e.matrix_world = tr((0.50, 0.150, 0.70))
            bpy.context.view_layer.update()
            keep(6 + i, q, MC.bake(f"wo_f{6 + i}{q}", [o for o in L_(p, BF) + bd.all + la.obs if o.type in ("MESH", "CURVE")]), st)
        print(6 + i, len(st["used"]), flush=True)
        for nm in [o.name for o in L_(p, BF) + la.obs]:
            if nm in bpy.data.objects:
                bpy.data.objects.remove(bpy.data.objects[nm])
    out["names"] = np.array(names)
    np.savez_compressed(FOLKF, **out)
    print("materials", names)


def L_(p, BF):
    return list({o.name: o for o in BF.objs_(p)}.values())


class Folk:
    """Everybody else down there. set([(who, attitude, matrix), ...]): 0, 2, 4 gentlemen, 1, 3, 5 ladies in nine attitudes; 6, 7, 8 children in their beds (0 look, 1 wave)."""

    def __init__(self, m, n=44):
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
        self.me = []
        for i in range(9):
            L = []
            lp, lt, mi, s_ = z[f"{i}_l"].astype(np.int32), z[f"{i}_n"].astype(np.int32), z[f"{i}_m"].astype(np.int32), z[f"{i}_s"]
            for q in range(9 if i < 6 else 2):
                P = ((z[f"{i}{q}_v"].astype(np.int32) + (z[f"{i}0_v"] if q else 0)) / 3000.0).astype(np.float32)
                me = bpy.data.meshes.new(f"wo_folk{i}{q}")
                me.vertices.add(len(P)), me.loops.add(len(lp)), me.polygons.add(len(lt))
                me.vertices.foreach_set("co", P.ravel()), me.loops.foreach_set("vertex_index", lp)
                me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(lt)[:-1]]).astype(np.int32))
                for x in ms:
                    me.materials.append(x)
                me.update()
                me.polygons.foreach_set("material_index", mi), me.polygons.foreach_set("use_smooth", s_)
                me.update(), me.validate()
                L.append(me)
            self.me.append(L)
        self.o = [MC.put(f"wo_wn{i}", self.me[0][0]) for i in range(n)]
        self.set()

    def objs(self):
        return self.o

    def set(self, L=()):
        for o, q in zip(self.o, list(L) + [None] * (len(self.o) - len(L))):
            o.hide_render = o.hide_viewport = q is None
            if q is None:
                o.matrix_world = FAR
            else:
                o.data, o.matrix_world = self.me[q[0]][q[1]], q[2]


# ---------------------------------------------------------------- my sister and me
NIGHTY = ((1.312, 0.052, 0.050), (1.292, 0.078, 0.068), (1.270, 0.128, 0.092), (1.235, 0.156, 0.104), (1.180, 0.162, 0.112), (1.080, 0.152, 0.114), (0.980, 0.140, 0.110), (0.860, 0.134, 0.108), (0.760, 0.146, 0.122), (0.600, 0.166, 0.148), (0.450, 0.182, 0.168), (0.330, 0.192, 0.180))


def _barelegs(p):
    """Takes trousers and boots away and gives back the two empties the legs hang from."""
    for lg in p.g.legs:
        for n in [o.name for o in fam(lg) if o.type != "EMPTY"]:
            bpy.data.objects.remove(bpy.data.objects[n])
    return p.g.legs


def _band(p, m, name, key):
    lathe(name + "_nb", [(0.060, 1.298), (0.070, 1.302), (0.072, 1.318), (0.062, 1.324)], m[key], p.g.root, (0, 0.002, 0), 48, False)
    for i in range(3 if name == "ssr" else 4):
        SA.BY_ball(name + "_bt", 0.0085, m["wo_wood"], p.g.root, 16, 12).location = (0, -0.146 + 0.012 * (i == 0), 1.215 - 0.105 * i)


def _plaits(p):
    """Her plaits come forward over the shoulders and lie on the night shirt, not in it. Where they were, and where they go: (z, x, y) in her own frame."""
    bpy.context.view_layer.update()
    M = p.g.root.matrix_world.inverted() @ p.h.head.matrix_world
    C0 = np.array(((0.909, 0.116, -0.110), (0.984, 0.115, -0.110), (1.093, 0.119, -0.105), (1.229, 0.137, -0.046), (1.324, 0.137, 0.024), (1.370, 0.106, 0.038)))
    C1 = np.array(((0.900, 0.085, -0.126), (1.000, 0.086, -0.128), (1.100, 0.088, -0.131), (1.200, 0.095, -0.126), (1.260, 0.106, -0.106), (1.300, 0.120, -0.070), (1.335, 0.132, -0.006), (1.370, 0.106, 0.038)))
    for o in [o for o in p.h.head.children if "_plait" in o.name or "_tie" in o.name]:
        X = M @ o.matrix_basis
        Y = X.inverted()
        for q in [q for sp in o.data.splines for q in sp.points] if o.type == "CURVE" else o.data.vertices:
            a = X @ V3(q.co[:3])
            s = 1 if a.x > 0 else -1
            d = [float(np.interp(a.z, C1[:, 0], C1[:, h]) - np.interp(a.z, C0[:, 0], C0[:, h])) for h in (1, 2)]
            b = Y @ V3((a.x + s * d[0], a.y + d[1], a.z))
            q.co = (*b, 1.0) if len(q.co) == 4 else b


def sis_(m):
    """My sister: long fair hair, a night shirt down to her shins, and the shoes. .shoe(None | "worn" | "new")"""
    p = SK._kid(m, "ssr", 0.95, "3", "bz_hair3", "girl", "wo_night", jean="wo_stock")
    legs = _barelegs(p)
    VI._dress(p, m, "wo_night", NIGHTY, "wo_nightd", 0.5, 0.0, 1.05)
    _band(p, m, "ssr", "wo_nightd")
    _plaits(p)
    inn = lathe("ssr_in", [(0.0001, 0.372), (0.155, 0.372)], m["wo_void"], p.g.root, (0, 0, 0), 48, False)
    skirt = [o for o in fam(p.g.root) if o.name.startswith("ssr_coat") and o.type == "MESH"]
    Q0 = [np.array([v.co for v in o.data.vertices]) for o in skirt]
    Q1 = []
    for q in Q0:                                                # in bed the skirt lies flat at the hips, under the quilt
        q, k = q.copy(), np.clip((0.70 - q[:, 2]) / 0.08, 0, 1)
        q[:, 2] = np.maximum(q[:, 2], 0.66 + 0.04 * (1 - k))
        q[:, :2] *= (1 - 0.75 * k)[:, None]
        Q1.append(q)
    p.sh = {}
    p.lg = []
    for s, lg in zip((-1, 1), legs):
        rows = [[(s * 0.082 + r * C(a), y + r * 1.06 * S(a), z - 0.70) for a in [2 * PI * i / 32 for i in range(32)]] for z, r, y in ((0.020, 0.030, 0.012), (0.055, 0.032, 0.016), (0.110, 0.035, 0.018), (0.200, 0.045, 0.022), (0.270, 0.049, 0.024), (0.380, 0.045, 0.012), (0.450, 0.052, 0.008), (0.560, 0.046, 0.006), (0.640, 0.036, 0.004))]
        p.lg.append(D.loft("ssr_leg", rows, m["wo_stock"], lg, cap=True))
        for k, w in (("worn", 1), ("new", 0)):
            q = Shoe(m, f"ssr_{k}{'lr'[s < 0]}", -s, w)
            q.e.parent, q.e.matrix_local = lg, tr((s * 0.082, 0.006, -0.700)) @ Matrix.Scale(1.10, 4)
            p.sh.setdefault(k, []).extend(o for o in fam(q.e) if o.type != "EMPTY")

    def shoe(which=None):
        for k, L in p.sh.items():
            show(L, k == which)

    def lying(on):
        show(p.lg, on), show([inn], on)
        if p.__dict__.get("bed") != (not on):
            p.bed = not on
            for o, q in zip(skirt, Q0 if on else Q1):
                o.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
                o.data.update()
        if not on:
            shoe(None)
    p.shoe, p.legs = shoe, lying
    p.shoe("worn")
    return p


def me_(m):
    """Me, eight: her hair, moss green pyjamas, socks; skates and earmuffs when they are needed. .wear(skates, muffs)"""
    p = SK._kid(m, "mee", 0.80, "3", "bz_hair3", "boy", "wo_pyj", jean="wo_pyj")
    VI._dress(p, m, "wo_pyj", BC.PYJ, "wo_pyjd", 0.0, 0.0, 1.05)
    _band(p, m, "mee", "wo_pyjd")
    p.sk, p.boot, p.snk = [], [], []
    for s, lg in zip((-1, 1), p.g.legs):
        for o in fam(lg):
            if o.name.startswith("mee_boot"):
                o.data.materials[0] = m["wo_lace"]
                p.boot.append(o)
        q = Skate(m, f"mee_sk{'lr'[s < 0]}")
        q.e.parent, q.e.matrix_local = lg, tr((s * 0.082, 0.004, -0.700)) @ Matrix.Scale(1.10, 4)
        p.sk.append(q)
        q = Shoe(m, f"mee_sn{'lr'[s < 0]}", -s, 0, "wo_snk", "wo_snkd")
        q.e.parent, q.e.matrix_local = lg, tr((s * 0.082, 0.006, -0.700)) @ Matrix.Scale(1.16, 4)
        p.snk.append(q)
    p.sko = [[o for o in fam(q.e) if o.type != "EMPTY"] for q in p.sk]
    p.sno = [o for q in p.snk for o in fam(q.e) if o.type != "EMPTY"]
    SK.benchlegs(p, m, "wo_pyj")
    p.muf = [o for o in fam(earmuffs(m, p.h.head, "mee_ear")) if o.type != "EMPTY"]

    def wear(feet="socks", muffs=False, spin=0.0, keep=((1,) * 4, (1,) * 4)):
        for q, L, k in zip(p.sk, p.sko, keep):
            show(L, feet == "skates")
            for (h, W), on in zip(q.wh, k):
                h.rotation_euler.x = spin
                show(W, bool(on) and feet == "skates")
        show(p.boot, feet == "socks"), show(p.sno, feet == "sneakers"), show(p.muf, muffs)
    p.wear = wear
    p.wear()
    return p


HUNG = (tr((0.455, 0.070, 0.225)) @ rot(-0.35, 4, "Z") @ rot(0.42, 4, "X") @ Matrix.Scale(0.88, 4), tr((0.625, 0.060, 0.180)) @ rot(0.30, 4, "Z") @ rot(0.36, 4, "X") @ Matrix.Scale(0.88, 4))


def laces_(m):
    """My skates hang on my bed from the start: by their laces, over the knob at the foot end. The skates stand at HUNG."""
    e = H.empty("wo_hg")
    kn = V3((MY - 0.50, 0.150, 0.500))
    L = []
    for M in HUNG:
        a = M @ V3((0, -0.030, 0.185))
        for s in (-1, 1):
            q = a + V3((s * 0.012, 0, 0))
            L.append([tuple(q.lerp(kn + V3((s * 0.018, -0.012, 0.0)), u) + V3((0, -0.018 * S(PI * u), 0.0))) for u in np.linspace(0, 1, 14)])
    L.append([tuple(kn + V3((0.026 * C(q), 0.026 * S(q), 0.004 * S(3 * q)))) for q in np.linspace(0, 2 * PI, 40)])
    E.tubes("wo_hg1", L, 0.0022, m["wo_rasp"], e, 7)
    e.matrix_world = FAR
    return e


def arms_(m):
    """My own two arms, in the same pyjamas: [left, right]."""
    import wadi as WD
    sk = D.mat("wo_hd0", (0.600, 0.385, 0.285), 0.55, (0.540, 0.340, 0.250), 30, 0.06)
    return [WD.Sleeve(f"wo_my{i}", dict(m, boyskin=sk, nnail=m["bz_nl"], pyj=m["wo_pyj"], pyja=m["wo_pyj"], band_=m["wo_pyjd"]), s) for i, s in enumerate((-1, 1))]


# ---------------------------------------------------------------- what is lying about up there
class Cast:
    """My sister's leg after the bicycle: plaster with everybody's drawings, on a pillow, and the wheel that did it. Frame: that of her bed. set(M), wheel(M)"""

    def __init__(self, m):
        e = self.e = H.empty("wo_cast")
        A_, B_ = V3((0.110, 1.235, 0.835)), V3((0.135, 0.560, 0.955))
        d = (B_ - A_).normalized()
        x_ = V3((1, 0, 0)) - d * d.x
        x_.normalize()
        up = d.cross(x_).normalized()
        L = (B_ - A_).length
        prof = ((0.0, 0.086), (0.10, 0.088), (0.22, 0.080), (0.34, 0.084), (0.50, 0.070), (0.62, 0.058), (0.70, 0.058))
        r_ = lambda s: float(np.interp(s, [q[0] for q in prof], [q[1] for q in prof]))    # noqa: E731

        def at(s, a, lift=0.0):
            """s metres down the leg, a from the top round to her outer side"""
            r = r_(s) + lift
            return A_ + d * s + (up * C(a) + x_ * S(a)) * r
        rows = [[tuple(at(s, a, 0.0022 * S(7 * a + 40 * s))) for a in np.linspace(0, 2 * PI, 48, endpoint=False)] for s in np.linspace(0, L, 60)]
        D.loft("wo_ca1", rows, m["wo_plast"], e, cap=True)
        # the foot, up; five toes look out
        rows = []
        for u in np.linspace(0, 1, 26):
            c = B_ - d * 0.040 + (up * 0.90 + d * 0.32).normalized() * (0.150 * u - 0.045) + d * 0.012
            w, h = 0.047 + 0.008 * S(PI * u), 0.052 - 0.014 * u
            n = (d * 0.94 - up * 0.32).normalized()
            rows.append([tuple(c + x_ * (w * C(a)) + n * (h * S(a))) for a in np.linspace(0, 2 * PI, 40, endpoint=False)])
        D.loft("wo_ca2", rows, m["wo_plast"], e, cap=True)
        top = B_ - d * 0.040 + (up * 0.90 + d * 0.32).normalized() * 0.105 + d * 0.012
        for i, (w, q) in enumerate(((-0.031, 0.0150), (-0.009, 0.0115), (0.009, 0.0108), (0.025, 0.0100), (0.039, 0.0092))):
            o = SA.BY_ball("wo_ca3", 1.0, m["bz_sk3"], e, 20, 16)
            o.matrix_local = tr(top + x_ * w + (up * 0.90 + d * 0.32).normalized() * (0.016 - 0.0045 * i)) @ (up * 0.90 + d * 0.32).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((q, q * 0.95, q * 1.75, 1))
        # what everybody drew
        P = lambda L_: [tuple(at(s, a, 0.0030)) for s, a in L_]    # noqa: E731
        ci = lambda s, a, r, n=26, a0=0.0, a1=2 * PI: [(s + r * S(q), a + r / 0.080 * C(q)) for q in np.linspace(a0, a1, n)]    # noqa: E731
        flo = lambda s, a, r: [(s + r * (0.62 + 0.38 * C(5 * q)) * S(q), a + r / 0.080 * (0.62 + 0.38 * C(5 * q)) * C(q)) for q in np.linspace(0, 2 * PI, 80)]    # noqa: E731
        star = lambda s, a, r: [(s - r * C(q * 4 * PI / 5), a + r / 0.080 * S(q * 4 * PI / 5)) for q in range(6)]    # noqa: E731
        J = [(0, [ci(0.16, 0.55, 0.036), ci(0.160, 0.55, 0.021, 14, -1.1, 1.1) if False else [(0.168 + 0.012 * C(q), 0.55 + 0.26 * S(q)) for q in np.linspace(-1.2, 1.2, 14)], ci(0.148, 0.42, 0.003, 9), ci(0.148, 0.68, 0.003, 9)]),
             (1, [flo(0.300, 0.15, 0.034), ci(0.300, 0.15, 0.009, 14), [(0.336, 0.15), (0.375, 0.20), (0.405, 0.16)], [(0.372, 0.20), (0.352, 0.36), (0.380, 0.34)]]), (2, [star(0.265, 0.92, 0.034)]), (3, [star(0.420, 0.62, 0.024), star(0.505, 0.18, 0.018)]),
             (0, [[(0.470, 0.80), (0.440, 0.95), (0.470, 1.10), (0.500, 0.95), (0.470, 0.80)], [(0.500, 0.95), (0.520, 0.86), (0.535, 1.02), (0.552, 0.92)]]), (2, [[(0.10, -0.30 + 0.09 * i), (0.075 + 0.02 * (i % 2), -0.26 + 0.09 * i)] for i in range(5)]),
             (3, [[(0.190 + 0.010 * S(9 * u), -0.55 + 0.75 * u) for u in np.linspace(0, 0.55, 40)]])]
        for k, L_ in J:
            E.tubes("wo_ca4", [P(q) for q in L_], 0.0026, m[f"wo_pen{k}"], e, 6)
        # her night shirt over the upper end, a pillow under the foot
        rows = []
        for u in np.linspace(0, 1, 30):
            s = -0.16 + 0.30 * u
            r = (0.125 if u < 0.5 else 0.118) + 0.012 * u
            rows.append([tuple(A_ + d * s + (up * C(a) * 0.98 + x_ * S(a)) * (r + 0.005 * S(6 * a + 1.0) * u)) for a in np.linspace(0, 2 * PI, 56, endpoint=False)])
        D.loft("wo_ca5", rows, m["wo_night"], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004

        def pill(u, v):
            a, b = 2 * u - 1, 2 * v - 1
            t = (1 - abs(a) ** 3.0) * (1 - abs(b) ** 3.0)
            return a, b, np.maximum(0.0, t) ** 0.45
        for s_ in (-1, 1):
            rows = []
            for i in range(30):
                r = []
                for j in range(30):
                    a, b, h = pill(i / 29, j / 29)
                    r.append((0.130 + 0.235 * a * (1 - 0.06 * b * b), 0.640 + 0.170 * b * (1 - 0.06 * a * a), 0.800 + s_ * 0.085 * float(h) - 0.050 * (s_ > 0) * math.exp(-((a - 0.0) / 0.40) ** 2)))
                rows.append(r)
            D.loft("wo_ca6", rows, m["bi_sheet"], e, cap=False, closed=False)
        w = self.w = H.empty("wo_bw")
        q = np.linspace(0, 2 * PI, 121)
        bend = lambda a: 0.075 * np.sin(2 * a) + 0.030 * np.sin(a + 0.6)    # noqa: E731
        R_ = 0.255
        ring = lambda r: [(r * C(a), float(bend(a)) * r / R_, r * S(a)) for a in q]    # noqa: E731
        E.tubes("wo_bw1", [ring(R_)], 0.0170, m["wo_tyre"], w, 14), E.tubes("wo_bw2", [ring(R_ - 0.020)], 0.0095, m["wo_silv"], w, 10)
        E.tubes("wo_bw3", [[(0.012 * C(a), (-1) ** i * 0.022, 0.012 * S(a)), ((R_ - 0.022) * C(a + 0.25 * (-1) ** (i // 2)), float(bend(a + 0.25 * (-1) ** (i // 2))) * 0.9, (R_ - 0.022) * S(a + 0.25 * (-1) ** (i // 2)))] for i, a in enumerate(np.linspace(0, 2 * PI, 24, endpoint=False))], 0.0013, m["wo_silv"], w, 5)
        E.tubes("wo_bw4", [[(0, -0.030, 0), (0, 0.030, 0)]], 0.013, m["wo_silv"], w, 14)
        self.obs = [o for x in (e, w) for o in fam(x) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None, wheel=None):
        self.e.matrix_world, self.w.matrix_world = M or FAR, wheel or FAR


class Flipper:
    """A swimming flipper, foot frame as a shoe: heel at +Y, sole on z = 0."""

    def __init__(self, m, name="wo_flip"):
        e = self.e = H.empty(name)
        rows = []
        for u in np.linspace(0, 1, 40):                         # the pocket for the foot
            y = 0.085 - 0.235 * u
            w = float(np.interp(u, (0, 0.12, 0.5, 0.85, 1), (0.030, 0.043, 0.048, 0.056, 0.060)))
            h = float(np.interp(u, (0, 0.12, 0.30, 0.55, 0.85, 1), (0.022, 0.036, 0.074, 0.070, 0.040, 0.018)))
            rows.append([(w * C(a), y, max(0.0, h * 0.5 + h * 0.5 * S(a))) for a in np.linspace(0, 2 * PI, 40, endpoint=False)])
        D.loft(name + "1", rows, m["wo_rub"], e, cap=True)
        X = np.linspace(-1, 1, 41)                              # the blade
        for s_ in (0, 1):
            rows = []
            for u in np.linspace(0, 1, 40):
                w = 0.052 + 0.068 * u ** 0.8
                rows.append([(x * w, -0.140 - 0.290 * u - 0.016 * u * (1 - x * x) + 0.020 * u * u * C(3 * PI * x) * 0.6, 0.010 + 0.0035 * s_ + 0.050 * u * u + 0.0035 * abs(S(4 * PI * x)) * (1 if s_ else 0)) for x in X])
            D.loft(name + "2", rows, m["wo_rub"], e, cap=False, closed=False)
        E.tubes(name + "3", [[(s * (0.053 + 0.068 * u ** 0.8), -0.140 - 0.290 * u + 0.004, 0.013 + 0.050 * u * u) for u in np.linspace(0, 1, 30)] for s in (-1, 1)], 0.0075, m["wo_rubd"], e, 10)
        E.tubes(name + "4", [[(0.046 * C(a), 0.050 + 0.050 * S(a), 0.052 + 0.022 * S(a)) for a in np.linspace(0, PI, 30)]], 0.0075, m["wo_rubd"], e, 10)
        self.e.matrix_world = FAR

    def set(self, M=None):
        self.e.matrix_world = M or FAR


class Welly:
    """One rubber boot."""

    def __init__(self, m, name="wo_well"):
        e = self.e = H.empty(name)
        rows = []
        for z, w, d, y in ((0.012, 0.0001, 0.0001, -0.045), (0.012, 0.050, 0.128, -0.045), (0.020, 0.054, 0.134, -0.046), (0.045, 0.055, 0.132, -0.045), (0.075, 0.053, 0.112, -0.028), (0.105, 0.050, 0.082, -0.002), (0.140, 0.049, 0.064, 0.016), (0.200, 0.053, 0.062, 0.020), (0.290, 0.060, 0.066, 0.022), (0.300, 0.063, 0.069, 0.022), (0.312, 0.063, 0.069, 0.022), (0.312, 0.056, 0.062, 0.022), (0.220, 0.048, 0.056, 0.020), (0.140, 0.042, 0.054, 0.014)):
            rows.append([(w * C(a), y + d * S(a), z) for a in np.linspace(0, 2 * PI, 48, endpoint=False)])
        fine = []
        for a, b in zip(rows, rows[1:]):
            fine += [[tuple(V3(p).lerp(V3(q), t)) for p, q in zip(a, b)] for t in (0.0, 0.33, 0.66)]
        D.loft(name + "1", fine + [rows[-1]], m["wo_rub2"], e, cap=False)
        lathe(name + "2", [(0.0001, 0.0), (0.0560, 0.0), (0.0570, 0.006), (0.0560, 0.016), (0.0001, 0.016)], m["wo_rubd"], e, (0, 0, 0), 48).matrix_local = tr((0, -0.045, 0)) @ Matrix.Diagonal((1, 2.42, 1, 1))
        self.e.matrix_world = FAR

    def set(self, M=None):
        self.e.matrix_world = M or FAR


if __name__ == "__main__":
    bpy.context.scene.render.engine = "CYCLES"
    crowdbake(mats())

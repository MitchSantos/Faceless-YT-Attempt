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

    def __init__(self, m, name="wo_sh", s=1, worn=1):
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
        for i in range(5):                                      # laces
            u = i / 4
            y, z = -0.112 + 0.072 * u, 0.075 + 0.105 * u ** 1.25
            w = 0.026 - 0.004 * u
            E.tubes(name + "_l", [[(-w, y + 0.004, z - 0.004), (0, y - 0.004, z + 0.003), (w, y + 0.004, z - 0.004)]], 0.0028, m["wo_lace"], e, 7)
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
    P = [V3((0.118 * C(a), 0.020, 0.010 + 0.142 * S(a))) for a in np.linspace(0.0, PI, 40)]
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
    return {"sis": lambda x, y: base(x, y) + body(x, y, *LS), "me": lambda x, y: base(x, y) + body(x, y, *LM), "": base,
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

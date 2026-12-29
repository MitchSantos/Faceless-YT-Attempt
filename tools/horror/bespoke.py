"""EP111: a tailor who is taller than the lamplight, and the coats he makes; my room when I am nine, twenty, forty-five and ninety-three; the parlour of my piano teacher, where the bed can be turned round; a road in the snow.
My room is at the origin (the head of the bed at the back wall, +Y), the parlour at x = 40, the road at x = 90. Metres.
Periwinkle blue belongs to the coats, and to nothing else. In every room the lamp hangs low: what is higher than the lamp stays in the dark, and his face is higher than the lamp."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3
from mathutils.bvhtree import BVHTree

import aframe as AF_
import askew as AK
import barbe as A
import bazyl as BA
import belle as BL
import bengal as B
import birch as BI
import biscuit as BC
import breizh as BZ
import detail as D
import dresser as DR
import eire as E
import ginkgo as GK
import gott as GT
import gumnut as GN
import hag as H
import lea as LE
import marche as MC
import murmur as MU
import salar as SA
import skein as SN
import skogs as SK
import soot as SO
import souris as RI
import station as Q
import tackle as TK
import tangren as TG
import varde as VD
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
G2 = PI / 2
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
FAR = tr((0, 0, -300))
X0, X1, Y0, Y1, HH = -1.75, 1.95, -2.05, 2.42, 2.62             # my room
DOOR = (-1.42, -0.56, 2.02)                                     # in the wall behind the camera
WIN = (0.10, 1.26, 1.02, 2.06)                                  # in the wall at X1: y, z
PX, PW, P0, P1, PH = 40.0, 2.25, -2.6, 2.45, 2.75               # the parlour: its middle, half its width, front, back
BEDC = V3((PX + 0.30, 0.45, 0.0))                               # the middle of her bed: there it turns
RX = 90.0
KX = 0.06                                                       # where I lie in my bed
SEAT = 0.315                                                    # my little chair
CHAIR = (1.02, 0.95, -1.80)                                     # where he sits (x, y, turn)
PERI, PERID = (0.150, 0.200, 0.880), (0.070, 0.095, 0.480)


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def mats():
    m = AK.mats()
    n, g = D.mat, Q.gloss
    m["be_coat"], m["be_coatd"] = n("be_coat", PERI, 0.92, tuple(0.80 * q for q in PERI), 210, 0.4), n("be_coatd", PERID, 0.95, tuple(0.8 * q for q in PERID), 260, 0.2)
    m["be_lin"] = n("be_lin", tuple(0.55 * q for q in PERID), 0.6)
    m["be_horn"] = g(n("be_horn", (0.620, 0.500, 0.330), 0.3, (0.400, 0.290, 0.170), 40, 0.05), 0.2, 0.5)
    # the tailor
    m["be_shirt"] = VD.stripes("be_shirt", [(0.700, 0.650, 0.540), (0.700, 0.650, 0.540), (0.560, 0.470, 0.340)], 0.034, "X", 0.1, 0.0)
    m["be_tweed"] = TK.plaid("be_tweed", (0.120, 0.082, 0.050), (0.075, 0.052, 0.033), (0.260, 0.150, 0.060))
    m["be_trou"] = n("be_trou", (0.052, 0.040, 0.032), 0.95, (0.036, 0.028, 0.022), 230, 0.4)
    m["be_back"] = g(n("be_back", (0.150, 0.080, 0.040), 0.4, (0.120, 0.062, 0.032), 90, 0.05), 0.35, 0.4)
    m["be_gart"] = n("be_gart", (0.300, 0.090, 0.030), 0.8, (0.230, 0.070, 0.024), 300, 0.4)
    m["be_tape"] = VD.stripes("be_tape", [(0.720, 0.520, 0.120), (0.720, 0.520, 0.120), (0.720, 0.520, 0.120), (0.060, 0.045, 0.030)], 0.026, "Z", 0.0, 0.0)
    m["be_gold"] = BI._metal(n("be_gold", (0.780, 0.520, 0.180), 0.25), 1.0)
    m["be_steel"] = BI._metal(n("be_steel", (0.700, 0.690, 0.660), 0.2), 1.0)
    m["be_face"], m["be_ink"] = n("be_face", (0.780, 0.730, 0.620), 0.4), n("be_ink", (0.030, 0.024, 0.020), 0.5)
    for i, c in enumerate(((0.560, 0.060, 0.030), (0.700, 0.440, 0.060), (0.700, 0.660, 0.560), (0.160, 0.240, 0.070), (0.560, 0.060, 0.030))):
        m[f"be_pin{i}"] = g(n(f"be_pin{i}", c, 0.3), 0.15, 0.5)
    # my room: four wallpapers for my life, and two for the neighbours'
    W = {0: [(0.620, 0.480, 0.270), (0.560, 0.420, 0.225), (0.620, 0.480, 0.270), (0.420, 0.190, 0.070)], 1: [(0.250, 0.250, 0.120), (0.215, 0.215, 0.100)], 2: [(0.440, 0.190, 0.105), (0.390, 0.165, 0.090), (0.440, 0.190, 0.105), (0.540, 0.330, 0.190)],
         3: [(0.560, 0.450, 0.340), (0.500, 0.390, 0.285)], 4: [(0.330, 0.240, 0.115), (0.440, 0.330, 0.165)], 5: [(0.320, 0.205, 0.150), (0.320, 0.205, 0.150), (0.420, 0.290, 0.205)]}
    P_ = {0: 0.340, 1: 0.90, 2: 0.420, 3: 0.150, 4: 0.500, 5: 0.300}
    for k, c in W.items():
        for a in "XY":
            m[f"be_w{k}{a.lower()}"] = VD.stripes(f"be_w{k}{a.lower()}", c, P_[k], a, 0.05, 0.0)
    m["be_trim"] = m["yn_trim"] = n("be_trim", (0.660, 0.590, 0.460), 0.6, (0.590, 0.520, 0.400), 30, 0.08)
    m["be_ceil"], m["be_floor"] = n("be_ceil", (0.540, 0.480, 0.380), 0.95, (0.490, 0.430, 0.335), 5, 0.05), BC.boards("be_floor", (0.250, 0.140, 0.066), (0.140, 0.074, 0.034))
    m["be_door"] = n("be_door", (0.300, 0.150, 0.060), 0.5, (0.250, 0.120, 0.048), 24, 0.1)
    m["be_dark"], m["be_hall"] = n("be_dark", (0.012, 0.009, 0.008), 0.9), n("be_hall", (0.160, 0.105, 0.070), 0.9)
    q = V.emit("be_win", (0.40, 0.30, 0.18), 0.5)
    m["be_win"], m["_wind"] = q[0], q[1]
    m["be_enam"], m["be_sheet"] = g(n("be_enam", (0.640, 0.590, 0.480), 0.35, (0.560, 0.510, 0.410), 30, 0.05), 0.25, 0.5), n("be_sheet", (0.680, 0.630, 0.540), 0.95, (0.620, 0.570, 0.480), 160, 0.2)
    m["be_q0"] = BC.patch("be_q0", [(0.560, 0.270, 0.050), (0.360, 0.080, 0.028), (0.640, 0.560, 0.420), (0.190, 0.190, 0.060), (0.260, 0.130, 0.060)])
    m["be_q1"] = BC.patch("be_q1", [(0.090, 0.075, 0.055), (0.160, 0.130, 0.090), (0.340, 0.100, 0.035), (0.120, 0.100, 0.070), (0.200, 0.165, 0.110)])
    m["be_q2"] = BC.patch("be_q2", [(0.620, 0.520, 0.360), (0.540, 0.440, 0.290), (0.660, 0.580, 0.430), (0.420, 0.260, 0.120), (0.580, 0.480, 0.330)])
    m["be_q3"] = BC.patch("be_q3", [(0.420, 0.110, 0.050), (0.560, 0.360, 0.120), (0.300, 0.240, 0.090), (0.500, 0.190, 0.090), (0.640, 0.520, 0.350)])
    m["be_q4"] = BC.patch("be_q4", [(0.300, 0.085, 0.040), (0.340, 0.110, 0.055), (0.250, 0.070, 0.034), (0.390, 0.240, 0.110), (0.300, 0.085, 0.040)])
    m["be_rug"] = BC.rings("be_rug", [(0.420, 0.150, 0.060), (0.560, 0.420, 0.220), (0.150, 0.130, 0.060), (0.600, 0.520, 0.380)])
    m["be_chair"] = n("be_chair", (0.560, 0.360, 0.060), 0.5, (0.450, 0.270, 0.040), 26, 0.15)
    m["be_brass"] = BI._metal(n("be_brass", (0.640, 0.420, 0.160), 0.35, (0.460, 0.280, 0.100), 60, 0.1), 0.9)
    m["be_shade"], m["be_shin"] = g(n("be_shade", (0.250, 0.060, 0.026), 0.35, (0.210, 0.050, 0.022), 40, 0.03), 0.25, 0.5), n("be_shin", (0.780, 0.700, 0.540), 0.6)
    q = V.emit("be_bulb", (1.0, 0.74, 0.42), 1.0)
    m["be_bulb"], m["_bulb"] = q[0], q[1].inputs["Emission Strength"]
    m["be_wood"] = SN.U._wood("be_wood", (0.250, 0.125, 0.055), (0.140, 0.066, 0.028), "x", 4.0, 0.2) if hasattr(SN, "U") else n("be_wood", (0.250, 0.125, 0.055), 0.5, (0.140, 0.066, 0.028), 9, 0.2)
    # the parlour
    m["be_pax"], m["be_pay"] = (VD.stripes("be_pa" + a.lower(), [(0.165, 0.155, 0.070), (0.135, 0.128, 0.056), (0.165, 0.155, 0.070), (0.340, 0.230, 0.085)], 0.360, a, 0.05, 0.0) for a in "XY")
    m["be_pian"], m["be_ivo"], m["be_ebo"] = g(n("be_pian", (0.090, 0.036, 0.018), 0.3, (0.056, 0.022, 0.012), 7, 0.05), 0.14, 0.6), g(n("be_ivo", (0.720, 0.660, 0.530), 0.3), 0.2, 0.5), g(n("be_ebo", (0.014, 0.011, 0.010), 0.3), 0.15, 0.5)
    m["be_felt"], m["be_paper"] = n("be_felt", (0.260, 0.030, 0.020), 0.95), n("be_paper", (0.700, 0.650, 0.540), 0.8)
    m["be_soup"], m["be_bowl"] = g(n("be_soup", (0.560, 0.260, 0.040), 0.3, (0.480, 0.210, 0.030), 30, 0.2), 0.15, 0.5), g(n("be_bowl", (0.680, 0.610, 0.470), 0.3), 0.15, 0.5)
    # people
    m["be_pyj"], m["be_pyjd"] = n("be_pyj", (0.420, 0.110, 0.042), 0.95, (0.350, 0.088, 0.034), 190, 0.35), n("be_pyjd", (0.640, 0.540, 0.390), 0.95, (0.560, 0.460, 0.320), 190, 0.3)     # flannel, with a light edge
    m["be_wool"], m["be_cord"] = n("be_wool", (0.340, 0.075, 0.032), 0.95, (0.280, 0.060, 0.026), 210, 0.5), n("be_cord", (0.110, 0.070, 0.038), 0.95, (0.080, 0.050, 0.028), 240, 0.4)
    m["be_moss"], m["be_ocher"] = n("be_moss", (0.190, 0.185, 0.066), 0.95, (0.150, 0.146, 0.052), 200, 0.4), n("be_ocher", (0.520, 0.310, 0.070), 0.95, (0.430, 0.250, 0.052), 200, 0.4)
    m["be_night"] = n("be_night", (0.660, 0.580, 0.450), 0.95, (0.600, 0.520, 0.400), 180, 0.3)
    m["be_white"] = n("be_white", (0.620, 0.590, 0.530), 0.6, (0.520, 0.490, 0.430), 60, 0.2)
    # the birthday
    m["be_ice"], m["be_jam"] = n("be_ice", (0.740, 0.660, 0.520), 0.6, (0.680, 0.600, 0.460), 30, 0.2), n("be_jam", (0.420, 0.060, 0.026), 0.5)
    m["be_wax"] = n("be_wax", (0.700, 0.520, 0.200), 0.5)
    q = V.emit("be_flame", (1.0, 0.60, 0.20), 3.0)
    m["be_flame"], m["_flame"] = q[0], q[1].inputs["Emission Strength"]
    m["be_hat"] = VD.stripes("be_hat", [(0.560, 0.330, 0.060), (0.680, 0.600, 0.450)], 0.050, "Z", 0.0, 0.0)
    m["be_ball"], m["be_ball2"] = g(n("be_ball", (0.460, 0.075, 0.030), 0.3), 0.12, 0.6), g(n("be_ball2", (0.600, 0.360, 0.060), 0.3), 0.12, 0.6)
    # the road
    m["be_snow"] = n("be_snow", (0.560, 0.500, 0.430), 0.95, (0.500, 0.445, 0.380), 3, 0.25)
    m["be_track"] = n("be_track", (0.330, 0.285, 0.240), 0.95, (0.260, 0.220, 0.185), 5, 0.5)
    m["be_bark"] = n("be_bark", (0.060, 0.044, 0.034), 0.95, (0.036, 0.027, 0.021), 14, 0.6)
    m["be_flk"] = V.emit("be_flk", (0.700, 0.620, 0.520), 0.62)[0]
    m["af_print"] = n("be_print", (0.300, 0.255, 0.215), 0.95, (0.250, 0.212, 0.178), 5, 0.4)
    m["dr_hwall"], m["dr_hroof"] = n("be_hwall", (0.190, 0.130, 0.090), 0.9), n("be_hroof", (0.520, 0.465, 0.400), 0.95)
    q = V.emit("be_hwin", (1.0, 0.62, 0.26), 1.6)
    m["dr_win"], m["dr_dark"] = q[0], n("be_hdark", (0.030, 0.024, 0.022), 0.6)
    for k, c in enumerate(((0.700, 0.640, 0.540), (0.640, 0.380, 0.330), (0.170, 0.190, 0.050), (0.520, 0.190, 0.030))):
        m[f"be_sea{k}"] = n(f"be_sea{k}", c, 0.8, tuple(0.75 * q for q in c), 9, 0.1)     # snow, blossom, green, red leaves
    return m


# ---------------------------------------------------------------- cloth
def limb(name, P, R, m, par, k=26, flat=1.0, cap=False, folds=0.0):
    """A sleeve (or anything round) along points, with a radius at each of them."""
    n = 30
    c = [V3(q) for q in D.bez([V3(q) for q in P], n)]
    rows, side = [], None
    for j, q in enumerate(c):
        t = (c[min(j + 1, n)] - c[max(j - 1, 0)]).normalized()
        side = (side - t * side.dot(t)).normalized() if side else (V3((0, 1, 0)) - t * t.y).normalized()
        b_ = t.cross(side)
        r = float(np.interp(j / n, np.linspace(0, 1, len(R)), R))
        rows.append([tuple(q + side * (C(a) * r * flat * (1 + folds * S(3 * a + 13 * j / n))) + b_ * (S(a) * r * (1 + folds * S(2 * a - 9 * j / n)))) for a in [2 * PI * i / k for i in range(k)]])
    return D.loft(name, rows, m, par, cap=cap)


BODY = ((0.004, 0.066, 0.046), (-0.010, 0.096, 0.050), (-0.030, 0.138, 0.054), (-0.062, 0.170, 0.060), (-0.130, 0.176, 0.070), (-0.240, 0.172, 0.074), (-0.360, 0.182, 0.082), (-0.500, 0.205, 0.096), (-0.660, 0.236, 0.114))


class Coat:
    """A child's coat, double-breasted, with a velvet collar. Its origin is the nape, it hangs down and looks to -Y. s: how much bigger; bands: how often the hem was let down.
    set(M, hang=True: on its hanger, whose hook goes up from the nape). None hides."""

    def __init__(self, m, name="be_c", s=1.0, bands=0, hanger=True):
        e = self.e = H.empty(name)
        r = H.empty(name + "s", e)
        r.scale = (s,) * 3
        z = np.array([q[0] for q in BODY][::-1])
        W, D_ = np.array([q[1] for q in BODY][::-1]), np.array([q[2] for q in BODY][::-1])

        def pt(a, zz, lift=0.0):
            t = np.clip((-zz - 0.10) / 0.56, 0, 1)
            f = 1 + t ** 1.3 * (0.050 * S(7 * a + 0.6) + 0.030 * S(12 * a + 2.0))
            w, d = float(np.interp(zz, z, W)) * f + lift, float(np.interp(zz, z, D_)) * f + lift
            return V3((math.copysign(abs(S(a)) ** 0.86, S(a)) * w, -math.copysign(abs(C(a)) ** 0.86, C(a)) * d, zz))
        self.pt = pt
        D.loft(name + "_b", [[tuple(pt(2 * PI * i / 110, zz)) for i in range(110)] for zz in np.linspace(-0.66, 0.004, 60)], m["be_coat"], r, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.010
        # one front lies over the other: an edge, and two rows of buttons
        E.tubes(name + "_ed", [[tuple(pt(0.40, q, 0.004)) for q in np.linspace(-0.045, -0.655, 40)]], 0.0036, m["be_coatd"], r, 8)
        for i in range(3):
            for a in (-0.30, 0.20):
                q = lathe(name + "_bt", [(0.0001, 0.0075), (0.012, 0.0070), (0.0165, 0.0035), (0.0160, -0.004)], m["be_horn"], r, (0, 0, 0), 24, False)
                q.matrix_local = tr(pt(a * (1 - 0.1 * i), -0.150 - 0.115 * i, 0.007)) @ rot(G2, 4, "X")
        for s_ in (-1, 1):                                      # pocket flaps
            rows = [[tuple(pt(s_ * (0.62 + 0.50 * u), -0.405 - 0.045 * v - 0.006 * S(PI * u) * v, 0.0065)) for u in np.linspace(0, 1, 14)] for v in np.linspace(0, 1, 6)]
            D.loft(name + "_pk", rows, m["be_coatd"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
            limb(name + "_sl", [(s_ * 0.070, 0.0, -0.034), (s_ * 0.128, 0.0, -0.046), (s_ * 0.176, 0.0, -0.092), (s_ * 0.206, -0.006, -0.200), (s_ * 0.219, -0.022, -0.330), (s_ * 0.214, -0.040, -0.440)], (0.020, 0.042, 0.056, 0.054, 0.050, 0.051), m["be_coat"], r, folds=0.030)
            limb(name + "_cu", [(s_ * 0.2155, -0.035, -0.412), (s_ * 0.2145, -0.038, -0.426), (s_ * 0.2140, -0.0405, -0.444)], (0.0545, 0.0555, 0.0535), m["be_coatd"], r)
        rows = [[(S(a) * w, 0.004 - C(a) * d - 0.004 * C(a), zz + 0.010 * (1 - C(a)) * 0.5) for a in np.linspace(0.26, 2 * PI - 0.26, 60)] for w, d, zz in ((0.064, 0.044, -0.004), (0.066, 0.046, 0.024), (0.074, 0.054, 0.040), (0.088, 0.068, 0.030), (0.106, 0.082, 0.004), (0.116, 0.088, -0.018))]
        D.loft(name + "_co", rows, m["be_coatd"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.007
        for i in range(bands):                                  # a line for every time it was too short
            zz = -0.545 - 0.036 * i
            E.tubes(name + "_hm", [[tuple(pt(2 * PI * j / 120, zz, 0.0055)) for j in range(121)]], 0.0040, m["be_coatd"], r, 6)
        self.hg = H.empty(name + "_hg", e)
        if hanger:
            q = D.bez([V3((-0.150 * s, 0, -0.040 * s)), V3((-0.060 * s, 0, -0.004 * s)), V3((0, 0, 0.008 * s)), V3((0.060 * s, 0, -0.004 * s)), V3((0.150 * s, 0, -0.040 * s))], 30)
            D.tube(name + "_hw", q, 0.0075, m["be_wood"], self.hg)
            D.tube(name + "_hk", [V3((0, 0, 0.006 * s))] + [V3((0, 0, 0.006 * s + 0.055))] + [V3((0.020 - 0.020 * C(a), 0, 0.006 * s + 0.075 + 0.022 * S(a))) for a in np.linspace(0, 3.7, 20)], 0.0022, m["be_steel"], self.hg)
        self.s, self.hook = s, 0.006 * s + 0.097                # as high above the nape is the top of the hook
        self.h_ = [o for o in fam(self.hg) if o.type != "EMPTY"]
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None, hang=True):
        self.e.matrix_world = M if M is not None else FAR
        show(self.h_, hang)

    def hung(self, at, turn=0.0, sway=0.0, nod=0.0):
        """On its hanger, the hook at this point."""
        self.set(tr(at) @ rot(turn, 4, "Z") @ rot(sway, 4, "Y") @ rot(nod, 4, "X") @ tr((0, 0, -self.hook)))


class Worn:
    """A coat somebody has on: a woman's, long. set(p: a Mama body, posed) follows root and arms."""

    def __init__(self, m, name="be_w"):
        T = ((1.334, 0.070, 0.070, 0.006), (1.318, 0.118, 0.098, 0.005), (1.288, 0.178, 0.120, 0.004), (1.235, 0.212, 0.142, 0.002), (1.150, 0.218, 0.158, 0.0), (1.020, 0.210, 0.160, 0.0), (0.880, 0.212, 0.162, 0.0), (0.600, 0.252, 0.216, 0.0), (0.300, 0.292, 0.262, 0.0))
        zz = np.array([q[0] for q in T][::-1])
        F = [np.array([q[i] for q in T][::-1]) for i in (1, 2, 3)]

        def pt(a, z, lift=0.0):
            t = np.clip((0.95 - z) / 0.65, 0, 1)
            f = 1 + t * (0.045 * S(8 * a + 0.4) + 0.020 * S(13 * a))
            w, d, y = (float(np.interp(z, zz, q)) for q in F)
            return V3((S(a) * (w * f + lift), y - C(a) * (d * f + lift), z))
        e = self.e = H.empty(name)
        D.loft(name + "_b", [[tuple(pt(2 * PI * i / 120, z)) for i in range(120)] for z in np.linspace(0.30, 1.334, 64)], m["be_coat"], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.010
        E.tubes(name + "_ed", [[tuple(pt(0.42, z, 0.005)) for z in np.linspace(1.24, 0.30, 50)]], 0.0040, m["be_coatd"], e, 8)
        for i in range(4):
            for a in (-0.30, 0.22):
                q = lathe(name + "_bt", [(0.0001, 0.0085), (0.014, 0.0080), (0.0190, 0.0040), (0.0185, -0.004)], m["be_horn"], e, (0, 0, 0), 24, False)
                q.matrix_local = tr(pt(a, 1.130 - 0.130 * i, 0.007)) @ rot(G2, 4, "X")
        rows = [[(S(a) * w, 0.012 - C(a) * d, z + 0.012 * (1 - C(a)) * 0.5) for a in np.linspace(0.30, 2 * PI - 0.30, 64)] for w, d, z in ((0.072, 0.070, 1.305), (0.074, 0.074, 1.340), (0.086, 0.086, 1.358), (0.104, 0.104, 1.344), (0.124, 0.122, 1.312), (0.136, 0.130, 1.288))]
        D.loft(name + "_co", rows, m["be_coatd"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.008
        [setattr(o, "location", (0, 0, 0.012)) for o in e.children if o.name.startswith(name + "_co")]
        self.sl = [VI.Tube(f"{name}_sl{i}", m["be_coat"], 34, 30) for i in range(2)]
        self.cu = [VI.Tube(f"{name}_cu{i}", m["be_coatd"], 8, 30) for i in range(2)]
        self.pt = pt
        self.set()

    def set(self, p=None):
        if p is None:
            self.e.matrix_world = FAR
            for q in (*self.sl, *self.cu):
                q.set()
            return
        g = p.g
        bpy.context.view_layer.update()
        M = g.root.matrix_world.copy()
        self.e.matrix_world = M
        k = g.k
        for i, s in enumerate((-1, 1)):
            u, f = g.arms[i]
            sh, el, wr = u.matrix_world.translation.copy(), f.matrix_world.translation.copy(), g.hands[i].root.matrix_world.translation.copy()
            wb = el.lerp(wr, 0.86)
            P = [M @ V3((s * 0.120, 0.004, 1.252)), M @ V3((s * 0.176, 0.004, 1.236)), sh.lerp(el, 0.40), el, el.lerp(wr, 0.5), wb]
            R = [v * k for v in (0.050, 0.070, 0.074, 0.068, 0.063, 0.060)]
            self.sl[i].set(P, R, None, None, 0.03, i)
            c = D.bez([V3(q) for q in P], 33)
            self.cu[i].set([c[28], c[30], c[32], c[33]], [v * k for v in (0.0645, 0.0650, 0.0640, 0.0620)], None, None, 0.0)

    def objs(self):
        return [o for o in fam(self.e) if o.type != "EMPTY"] + [q.o for q in (*self.sl, *self.cu)]


class Lap:
    """A coat in work, over his knees when he sits on my little chair (his own frame of the chair: he looks to -Y). s: how big it has become; n: how many seams have been let out. set(M)."""

    def __init__(self, m, name, s=1.0, n=1):
        e = self.e = H.empty(name)
        wx, dn = 0.36 + 0.10 * s, 0.24 + 0.16 * s

        def top(x, y):                                          # two knees with a valley between them
            k = np.exp(-((np.abs(x) - 0.150) / 0.115) ** 2)
            up = np.interp(y, (-0.62, -0.50, -0.34, -0.10, 0.05), (0.60, 0.705, 0.690, 0.585, 0.560))
            return up * (0.86 + 0.14 * k)

        def f(u, v):
            a, b_ = 2 * u - 1, v
            x = a * wx
            y = 0.02 - 0.58 * np.minimum(b_ / 0.62, 1.0)
            z = top(np.clip(x, -0.30, 0.30), y) + 0.030
            over = np.maximum(b_ - 0.62, 0) / 0.38                 # hangs down in front of the shins
            z = z - over * dn * (1.0 + 0.10 * np.sin(5 * x + 1))
            y = y - 0.055 * np.minimum(over * 5, 1) ** 0.5 - 0.03 * over * np.sin(17 * x)
            side = np.maximum(np.abs(x) - 0.285, 0)                 # and at both sides
            z = z - np.minimum(side * 2.6, 0.55) * (0.5 + 0.5 * s)
            x = np.sign(x) * np.minimum(np.abs(x), 0.285 + side * 0.42) + 0.012 * np.sin(13 * z)
            return x, y, np.maximum(z, 0.018 + 0.006 * np.sin(9 * x + 7 * y))
        import car as K
        K.sheet(name + "_c", f, 90, 80, m["be_coat"], e, 0.012)
        for i in range(n):
            q = 0.93 - 0.075 * i
            U = np.linspace(0.06, 0.94, 60)
            x, y, z = f(U, np.full_like(U, q))
            E.tubes(name + "_l", [[(float(a), float(b_) - 0.012, float(c) + 0.004) for a, b_, c in zip(x, y, z)]], 0.0044, m["be_coatd"], e, 6)
        r = random.Random(4)
        for s_ in (-1, 1):                                      # its sleeves lie over it
            limb(name + "_s", [(s_ * 0.10, -0.12, 0.655), (s_ * 0.20, -0.30, 0.755), (s_ * 0.235, -0.52, 0.735), (s_ * (0.250 + 0.02 * s), -0.660, 0.560 - 0.10 * s)], (0.044, 0.050, 0.047, 0.046), m["be_coat"], e, flat=0.62, folds=0.05)
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        V_, F_ = [], []                                         # how high the wool lies, for his hands
        dg = bpy.context.evaluated_depsgraph_get()
        for o in self.all:
            q = o.evaluated_get(dg)
            me = q.to_mesh()
            n0 = len(V_)
            V_ += [o.matrix_basis @ v.co for v in me.vertices]
            F_ += [[n0 + k for k in p.vertices] for p in me.polygons]
            q.to_mesh_clear()
        from mathutils.bvhtree import BVHTree
        self.tree = BVHTree.FromPolygons(V_, F_)
        self.set()

    def high(self, x, y):
        """How high the wool lies at one place, in the frame of the chair."""
        from mathutils import Vector as V3
        p = self.tree.ray_cast(V3((x, y, 2.0)), V3((0, 0, -1)))[0]
        return p.z if p else 0.60

    def set(self, M=None):
        self.e.matrix_world = M if M is not None else FAR


# ---------------------------------------------------------------- the tailor
def vest(p, m, key, back):
    """A waistcoat cut to the shirt: measured from outside, like a tailor would."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    def shell(names):
        vs, fs = [], []
        for o in fam(p.g.root):
            if o.type in ("MESH", "CURVE") and (o.name.startswith(names) or "_sh" in o.name and "l_" not in o.name):
                n = len(vs)
                e_ = o.evaluated_get(dg)
                me = e_.to_mesh()
                vs += [o.matrix_local @ v.co for v in me.vertices]
                fs += [tuple(n + i for i in q.vertices) for q in me.polygons]
                e_.to_mesh_clear()
        return BVHTree.FromPolygons(vs, fs)
    body, dressed = shell(("l_coat", "l_seat")), shell(("l_coat", "l_seat", "l_collar"))

    def on(c, d, lift, tree=None):
        d = V3(d).normalized()
        q = (tree or body).ray_cast(V3(c) + d * 0.45, -d)[0]
        return (q if q is not None else V3(c) + d * 0.14) + d * lift
    g = p.g.root

    def grid(name, P, mat, thick=0.006):
        a, b = len(P), len(P[0])
        o = E.solid(name, [tuple(q) for r in P for q in r], [(j * b + i, j * b + i + 1, (j + 1) * b + i + 1, (j + 1) * b + i) for j in range(a - 1) for i in range(b - 1)], mat, g)
        o.modifiers.new("t", "SOLIDIFY").thickness = thick
        return o
    AN = np.linspace(0.035, 2 * PI - 0.035, 100)
    low = lambda a: 0.808 - 0.052 * math.exp(-((min(a, 2 * PI - a) - 0.24) / 0.17) ** 2)     # noqa: E731
    L = [[on((0, 0.002, low(a) + (1.105 - low(a)) * v), (S(a), -C(a), 0), 0.0095) for a in AN] for v in np.linspace(0, 1, 26)]
    i0, i1 = 29, 70
    grid("tl_vf", [r[:i0 + 1] for r in L], m[key]), grid("tl_vf", [r[i1:] for r in L], m[key]), grid("tl_vb", [r[i0:i1 + 1] for r in L], m[back])
    TH = np.linspace(-0.10, PI + 0.10, 60)
    xi = np.interp(TH, (-0.1, 0.0, 0.35, 0.80, 1.25, 1.70, 1.95, 2.25, 3.3), (0.0055, 0.0055, 0.022, 0.054, 0.078, 0.082, 0.050, 0.0, 0.0))
    xo = np.interp(TH, (-0.1, 0.05, 0.35, 0.75, 1.20, 1.60, 2.10, 2.70, 3.05, 3.3), (0.168, 0.158, 0.130, 0.116, 0.120, 0.124, 0.122, 0.132, 0.158, 0.168))
    for s in (-1, 1):
        P = [[on((s * (a + (b - a) * u), 0.0, 1.090), (0, -C(th), S(th)), 0.0112) for u in np.linspace(0, 1, 16)] for th, a, b in zip(TH, xi, xo)]
        grid("tl_uf", P[:33], m[key]), grid("tl_ub", P[32:], m[back])
    for i in range(5):
        q = SA.BY_ball("tl_bt", 0.0085, m["be_horn"], g, 18, 12)
        q.location, q.scale = on((0.0, 0, 0.835 + 0.062 * i), (0, -1, 0), 0.0175), (1, 0.5, 1)
    P = [on((x, 0, 0.945 - 0.030 * S(PI * (x / 0.115))), (x * 1.5, -1, 0), 0.020) for x in np.linspace(0.004, 0.115, 26)]
    E.tubes("tl_ch", [[tuple(q) for q in P]], 0.0024, m["be_gold"], g, 8)
    q = on((0.112, 0, 0.945), (0.17, -1, 0), 0.0165)
    bx("tl_pk", tuple(q + V3((-0.004, 0.0, 0.004))), (0.074, 0.010, 0.016), m[key], g, 0.003).rotation_euler.z = 0.42
    for i in range(5):                                          # five pins where other people wear a flower
        a, b = on((-0.070 - 0.011 * i, 0, 1.135 + 0.006 * (i % 2)), (-0.25, -1, 0.1), 0.014), on((-0.080 - 0.011 * i, 0, 1.105 + 0.006 * (i % 2)), (-0.25, -1, 0.1), 0.017)
        D.tube("tl_pin", [a, b], 0.0009, m["be_steel"], g)
        SA.BY_ball("tl_pinh", 0.0042, m[f"be_pin{i}"], g, 14, 10).location = a + V3((0.002, -0.002, 0.005))
    # his tape measure
    side = lambda s, lo: [on((s * 0.080, 0, z), (s * 0.12, -1, 0), 0.0165) for z in np.linspace(lo, 1.06, 7)] + [on((s * (0.082 + 0.010 * S(PI * th / 1.25)), 0, 1.090), (0, -C(th), S(th)), 0.0170, dressed) for th in np.linspace(0.10, 1.25, 9)]     # noqa: E731
    nape = [V3((-0.080 * C(a), 0.014 + 0.074 * S(a), 1.352 + 0.022 * S(a))) for a in np.linspace(0.10, PI - 0.10, 11)]
    P = D.bez(side(-1, 0.825) + nape + side(1, 0.915)[::-1], 110)
    rows = []
    for i, c in enumerate(P):
        t = (P[min(110, i + 1)] - P[max(0, i - 1)]).normalized()
        n_ = V3((c.x * 0.3, c.y - 0.02, 0.35 if c.z > 1.3 else 0.0)).normalized()
        w = t.cross(n_).normalized() * 0.0100
        rows.append([tuple(c + n_ * 0.007 - w), tuple(c + n_ * 0.007 + w)])
    D.loft("tl_tape", rows, m["be_tape"], g, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0015


class Tailor:
    """My godfather. pose(M, face, hands=…, …) as every man; M without scale. sit(x, y, turn): on my little chair."""

    def __init__(self, m, k=1.42):
        p = self.p = BA.man(m, "tlr", k, (0.500, 0.325, 0.240), "be_shirt", "be_trou", "bz_grey", "deacon", (((0.050, -0.055, -0.050), (-0.0040, 0.0030, 0.0), 0.034), ((-0.050, -0.055, -0.050), (0.0040, 0.0030, 0.0), 0.034), ((0.0, -0.100, -0.030), (0, -0.0060, -0.004), 0.018), ((0.0, -0.080, -0.095), (0.0, -0.004, -0.010), 0.026)), 111)
        BA.nohat(p), TG.manhair(p, m, "bz_grey", 12, 1, 8200, 0.18)
        for nm in [o.name for o in fam(p.g.root) if o.name.startswith(("l_pocket", "l_flap", "l_button"))]:
            bpy.data.objects.remove(bpy.data.objects[nm])
        vest(p, m, "be_tweed", "be_back")
        for a in p.g.arms:                                      # bands that keep his cuffs out of the work
            for w in (-0.004, 0.004):
                q = SA.BY_ring("tl_ga", 0.0530, 0.0055, m["be_gart"], a[0], 48, 10)
                q.matrix_local = tr((0, 0, -0.155 + w)) @ rot(G2, 4, "X")
        for o in p.objs():                                      # his trousers go over his shoes
            if o.name.startswith("l_boot"):
                o.data.materials[0] = m["be_trou"]
        h = p.h.head                                            # half-moons, low on the nose
        for s in (-1, 1):
            q = SA.BY_ring("tl_gl", 0.0215, 0.0015, m["be_gold"], h, 44, 10)
            q.location, q.rotation_euler, q.scale = (s * 0.0315, -0.1095, -0.0085), (-0.15, 0, s * 0.16), (1.10, 1, 0.66)
            D.tube("tl_glarm", [V3((s * 0.054, -0.106, -0.002)), V3((s * 0.0740, -0.060, 0.006)), V3((s * 0.0790, 0.004, 0.012))], 0.0013, m["be_gold"], h)
        D.tube("tl_glbr", D.bez([V3((-0.0090, -0.113, -0.006)), V3((0, -0.1175, -0.002)), V3((0.0090, -0.113, -0.006))], 8), 0.0013, m["be_gold"], h)
        self.k, self.g, self.h = p.k, p.g, p.h
        self.hide()

    def pose(self, M, face=None, **kw):
        f = dict(lids=0.86, smile=0.15, jaw=0.0, gaze=(0.0, 0.0))
        f.update(face or {})
        self.M = M @ Matrix.Scale(self.k, 4)
        self.p.pose(M, f, None, **kw)
        for i, h in enumerate(self.g.hands):
            if not (kw.get("hands") or (None, None))[i]:
                h.set((0.26, 0.30, 0.34, 0.40), 0.25)
        self.eye = self.p.eye

    def own(self, i, q):
        """A hand in his own frame: (wrist, fingers, palm) -> world, i: 0 his right, 1 his left."""
        R = self.M.to_3x3()
        return B.grip(self.M @ V3(q[0]), R @ V3(q[1]), R @ V3(q[2]))

    def seat(self, x, y, turn):
        """The frame of somebody who sits on my little chair there."""
        return tr((x, y, 0)) @ rot(turn, 4, "Z")

    def sit(self, x, y, turn, face=None, lean=0.10, feet=None, **kw):
        k = self.k
        M = self.seat(x, y, turn) @ tr((0, 0.04, 0))
        ft = feet or ((-0.115, -0.350, 0, 0), (0.115, -0.365, 0, 0))
        self.pose(M, face, drop=0.86 - (SEAT + 0.085) / k, lean=lean, feet=ft, knees=(0.10, 0.10), **kw)
        return M

    def hide(self):
        self.p.hide()
        self.M = FAR

    def face(self):
        return [o for o in fam(self.p.h.root) if o.type != "EMPTY"]

    def objs(self):
        return self.p.objs()


# ---------------------------------------------------------------- the people
def me_(m, name="me1", k=0.84):
    """Me at nine: auburn hair, and pyjamas I will wear for the rest of my life."""
    p = SK._kid(m, name, k, "", "bz_hair", "boy", "be_pyj", jean="be_pyj")
    VI._dress(p, m, "be_pyj", BC.PYJ, "be_pyjd", 0.0, 0.0, 1.05)
    lathe(name + "_nb", [(0.060, 1.298), (0.070, 1.302), (0.072, 1.318), (0.062, 1.324)], m["be_pyjd"], p.g.root, (0, 0.002, 0), 48, False)
    for i in range(4):
        SA.BY_ball(name + "_bt", 0.0085, m["be_horn"], p.g.root, 16, 12).location = (0, -0.146 + 0.012 * (i == 0), 1.215 - 0.105 * i)
    SK.benchlegs(p, m, "be_pyj")
    return p


def girl_(m, k=0.74):
    p = SK._kid(m, "gi1", k, "2", "bz_hair2", "girl", "be_ocher", jean="be_ocher")
    VI._dress(p, m, "be_ocher", LE.SMOCK, "be_ice", 0.0, 0.0, 1.05)
    return p


def man_(m, age):
    """Me at 1: twenty, 2: forty-five, 3: ninety-three. The same pyjamas."""
    d = (((0.050, -0.055, -0.050), (-0.0030, 0.0030, 0.0), 0.034), ((-0.050, -0.055, -0.050), (0.0030, 0.0030, 0.0), 0.034), ((0.0, -0.105, -0.020), (0, 0.004, 0.001), 0.018))
    f = (((0.052, -0.050, -0.055), (0.0070, -0.002, 0.0), 0.034), ((-0.052, -0.050, -0.055), (-0.0070, -0.002, 0.0), 0.034), ((0.0, -0.105, -0.020), (0, 0.003, 0.001), 0.018))
    if age == 3:
        p = BA.man(m, "m93", 0.98, (0.520, 0.330, 0.245), "be_pyj", "be_pyj", "bz_grey", "gramps", (((0.0, -0.105, -0.020), (0, 0.004, 0.0), 0.020), ((0.052, -0.055, -0.045), (-0.002, 0.003, 0.0), 0.026), ((-0.052, -0.055, -0.045), (0.002, 0.003, 0.0), 0.026)), 93)
        BA.nohat(p), TG.manhair(p, m, "bz_grey", 5, 1, 4200, 0.34)
    else:
        p = BA.man(m, f"m{(0, 20, 45)[age]}", (0, 1.00, 1.03)[age], (0.560, 0.360, 0.265), "be_pyj", "be_pyj", "bz_hair", "deacon", (0, d, f)[age], 20 + age)
        BA.nohat(p), TG.manhair(p, m, "bz_hair", 3 + 5 * age, 1, 9000 - 2600 * (age == 2), 0.10 * (age == 2))
        if age == 2:
            TK.fullbeard(p, m, "bz_hair", 6, 5200, 0.0)
    for o in p.objs():
        if o.name.startswith(("l_collar", "l_boot")):
            o.data.materials[0] = m["be_pyjd" if "coll" in o.name else "be_pyj"]
    p.lg = [o for a in p.g.leg for e in a for o in fam(e) if o.type != "EMPTY"]
    return p


def teacher_(m):
    """My piano teacher: grey hair, glasses, a bed jacket in the colour of a good soup."""
    p = TG._mama(dict(m, ti_sk=m["bz_sk"], ti_hd=m["bz_hd"], ti_nl=m["bz_nl"]), "be_ocher", "bz_grey")
    GN._glasses(m, p.h.head)
    p.lg = [o for a in p.g.leg for e in a for o in fam(e) if o.type != "EMPTY"]
    return p


def mom_(m):
    return TG._mama(dict(m, ti_sk=m["bz_sk"], ti_hd=m["bz_hd"], ti_nl=m["bz_nl"]), "be_moss", "bz_hair")


def lady_(m):
    """The old lady from the end of our street."""
    import school as SC
    n = D.mat
    return SC.Miss(dict(m, skold=n("be_skold", (0.520, 0.335, 0.250), 0.55, (0.430, 0.265, 0.195), 26, 0.08), nnail=m["bz_nl"], misscard=m["be_moss"], missskirt=m["be_cord"], h_grey=m["bz_grey"], leather=m["be_trou"], sbrass=m["be_brass"], **{k: v for k, v in SC.mats72().items() if k not in m} if hasattr(SC, "mats72") else {}))


def arms_(m):
    """My own two arms, in the same pyjamas."""
    import wadi as WD
    sk = D.mat("be_hd0", (0.330, 0.190, 0.130), 0.55, (0.290, 0.165, 0.112), 30, 0.06)
    return [WD.Sleeve(f"be_my{i}", dict(m, boyskin=sk, nnail=m["bz_nl"], pyj=m["be_pyj"], pyja=m["be_pyj"], band_=m["be_pyjd"]), s) for i, s in enumerate((-1, 1))]


# ---------------------------------------------------------------- beds
def propped(x, L, up=0.0, turn=0.0, y=1.60, z=0.83):
    """The place matrix (without scale) of somebody who lies on the pillows of a bed whose own frame is the world's. L: how long from the soles to the shoulders."""
    a = 1.15 - up
    if turn:
        return tr((0, 2.375, 0)) @ rot(PI, 4, "Z") @ propped(-x, L, up, 0.0, y, z)
    return tr((x, y - L * S(a), z - L * C(a))) @ rot(-a, 4, "X")


def quilted(who):
    """How high the quilt lies: over me ("kid"), somebody grown ("man") or nobody ("")."""
    def kid(x, y):
        prof = np.interp(y, (0.18, 0.36, 0.46, 0.56, 0.80, 1.05, 1.20, 1.30, 1.40, 1.60), (0.0, 0.0, 0.110, 0.140, 0.125, 0.160, 0.215, 0.255, 0.305, 0.390))
        k = np.clip(1.40 - (np.abs(x - KX) - 0.125) / 0.15, 0, 1)
        return 0.575 + 0.006 * np.sin(9 * x + 4 * y) + prof * k * k * (3 - 2 * k)

    def man(x, y):
        prof = np.interp(y, (0.16, 0.22, 0.30, 0.46, 0.76, 1.04, 1.18, 1.29, 1.40, 1.60), (0.020, 0.130, 0.165, 0.105, 0.130, 0.165, 0.215, 0.265, 0.325, 0.400))
        k = np.clip(1.40 - (np.abs(x) - 0.165) / 0.16, 0, 1)
        legs = 0.022 * np.cos(np.clip(x, -0.24, 0.24) / 0.24 * 2 * PI) * sm((1.10 - y) / 0.3)
        return 0.575 + 0.006 * np.sin(9 * x + 4 * y) + np.maximum(prof - legs, 0) * k * k * (3 - 2 * k)
    return {"kid": kid, "man": man, "": lambda x, y: 0.575 + 0.010 * np.sin(9 * x + 4 * y) + 0.004 * np.sin(23 * x - 11 * y)}[who]


class Bed(BC.Bed):
    """put(M (its own frame), who under the quilt, how far up (y), other=True: the head is at the foot end)."""

    def __init__(self, m, quilt="be_q0", iron="be_enam"):
        super().__init__(dict(m, bi_enam=m[iron], bi_quilt=m[quilt], bi_sheet=m["be_sheet"], bi_brass=m["be_brass"]))
        self.m, self.rest = m, [q.matrix_basis.copy() for q in self.pil]
        self.quilt = quilt
        self.vis = True
        self.off()

    def put(self, M=None, who="kid", top=1.40, other=False, quilt=None):
        if not self.vis:
            show(self.all, True)
            self.vis = True
        self.root.matrix_world = M if M is not None else Matrix.Identity(4)
        if quilt and quilt != self.quilt:
            self.q.data.materials[0], self.quilt = self.m[quilt], quilt
        key = (who, round(top, 3), other)
        if key == self.key:
            return
        self.key = key
        h = quilted(who)

        def lay(s, y, up):
            x = np.where(np.abs(s) < 0.49, s, np.sign(s) * (0.49 + 0.045 * np.sin(np.clip((np.abs(s) - 0.49) / 0.29, 0, 1) * PI / 2) + 0.012 * np.sin(11 * y + 3 * s)))
            z = h(np.clip(s, -0.49, 0.49), y) - np.maximum(0, np.abs(s) - 0.485) * 0.96
            z = z + 0.004 * V.nz((x * 6).ravel(), (y * 6).ravel(), 1.0, 3).reshape(x.shape) + up
            return np.stack([-x if other else x, 2.375 - y if other else y, z], 2)
        self.q.data.vertices.foreach_set("co", lay(self.u * 0.78, 0.17 + (top - 0.17) * self.v, 0.0).astype(np.float32).ravel()), self.q.data.update()
        u, v = np.meshgrid(np.linspace(-1, 1, self.N), np.linspace(0, 1, 12))
        self.f.data.vertices.foreach_set("co", lay(u * 0.775, top + 0.012 - 0.15 * v, 0.017 * np.minimum(1, v * 8) + 0.004).astype(np.float32).ravel()), self.f.data.update()
        for q, r in zip(self.pil, self.rest):
            q.matrix_local = tr((0, 2.375, 0)) @ rot(PI, 4, "Z") @ r if other else r

    def off(self):
        if self.vis:
            show(self.all, False)
        self.vis = False


# ---------------------------------------------------------------- what stands in the rooms
class Lamp:
    """A tin shade on a cord, open below: set(hook (x, y, ceiling), rim (height of its edge), e). Above the rim it is dark."""

    def __init__(self, m, name="be_l"):
        self.m = m
        e = self.e = H.empty(name)                              # the origin: the middle of the rim
        r = 0.215
        o = lathe(name + "s", [(0.030, 0.158), (0.036, 0.148), (0.070, 0.128), (0.150, 0.070), (r, 0.0), (r - 0.004, -0.002), (0.146, 0.064), (0.066, 0.120), (0.0001, 0.128)], m["be_shade"], e, (0, 0, 0), 72, False)
        o.visible_shadow = False
        q = lathe(name + "i", [(r - 0.0065, 0.0), (0.1435, 0.0625), (0.064, 0.1175), (0.0001, 0.1255)], m["be_shin"], e, (0, 0, 0), 72, False)
        q.visible_shadow = False
        lathe(name + "k", [(0.0001, 0.205), (0.014, 0.200), (0.018, 0.170), (0.030, 0.156), (0.0001, 0.150)], m["be_brass"], e, (0, 0, 0), 28, False).visible_shadow = False
        self.cord = E.tubes(name + "c", [[(0, 0, 0.19), (0, 0, 1.19)]], 0.0042, m["be_ink"], e, 8)
        self.bulb = SA.BY_ball(name + "b", 0.036, m["be_bulb"], e, 24, 16)
        self.bulb.location, self.bulb.visible_shadow = (0, 0, 0.050), False
        self.li = BZ.lamp(name + "l", "SPOT", (1.0, 0.70, 0.42), 0, 0.06)
        self.li.data.spot_size, self.li.data.spot_blend = math.radians(150), 0.16
        self.li.parent, self.li.location = e, (0, 0, 0.052)
        self.b_, self.on = [o for o in fam(e) if o.type in ("MESH", "CURVE")], True
        self.set()

    def set(self, hook=None, rim=1.72, e=0.0, sway=0.0, body=True):
        self.li.data.energy = e if hook else 0.0
        if body != self.on:
            show(self.b_, body)
            self.on = body
        if hook is None:
            self.e.matrix_world = FAR
            return
        L = hook[2] - rim
        self.e.matrix_world = tr(hook) @ rot(sway, 4, "Y") @ tr((0, 0, -L))
        self.cord.scale.z = max(0.01, L - 0.19)
        self.cord.location.z = 0.19 * (1 - self.cord.scale.z)


def chair_(m, par=None):
    """My little chair: mustard yellow, with a heart nobody cut out straight. Looks to -Y."""
    e = H.empty("be_chr", par)
    w = 0.150
    for s in (-1, 1):
        for y, h in ((-0.130, SEAT - 0.012), (0.135, 0.60)):
            o = lathe("be_chl", [(0.0001, 0.0), (0.0135, 0.0), (0.0175, 0.10), (0.0185, h * 0.7), (0.0160, h - 0.01), (0.0001, h)], m["be_chair"], e, (0, 0, 0), 24, False)
            o.matrix_local = tr((s * w * 0.94, y, 0)) @ rot(-0.10 if y > 0 else 0.03, 4, "X") @ rot(-s * 0.05, 4, "Y")
        D.tube("be_chr1", [V3((s * w * 0.95, -0.128, 0.125)), V3((s * w * 0.95, 0.140, 0.125))], 0.0095, m["be_chair"], e)
    D.tube("be_chr1", [V3((-w * 0.95, -0.128, 0.165)), V3((w * 0.95, -0.128, 0.165))], 0.0095, m["be_chair"], e)
    bx("be_chs", (0, 0.0, SEAT - 0.004), (0.335, 0.325, 0.024), m["be_chair"], e, 0.010)
    a = [(0.0, 0.030)]
    heart = [(0.020 * 1.15 * 16 * S(q) ** 3 / 16, 0.0014 * (13 * C(q) - 5 * C(2 * q) - 2 * C(3 * q) - C(4 * q)) + 0.075) for q in np.linspace(0, 2 * PI, 44, endpoint=False)]
    P = [(-0.148, 0.0), (0.148, 0.0), (0.150, 0.115)] + [(0.150 * C(q), 0.115 + 0.040 * S(q)) for q in np.linspace(0.1, PI - 0.1, 24)] + [(-0.150, 0.115)]
    o = RI.plate("be_chb", P, 0.020, m["be_chair"], [heart], 0.004)
    o.parent, o.matrix_local = e, tr((0, 0.172, 0.445)) @ rot(-0.12, 4, "X")
    bx("be_chb2", (0, 0.158, 0.395), (0.290, 0.016, 0.030), m["be_chair"], e, 0.005).rotation_euler.x = -0.10
    return e


def branch(m, par, at, seed=5):
    """What one sees of a tree from a window: set by k: snow, blossom, leaves, red leaves."""
    r = random.Random(seed)
    e = H.empty("be_br", par, at)
    L, tips = [], []

    def grow(p, d, l, k):
        q = p + d * l
        L.append(([tuple(p), tuple(p.lerp(q, 0.5) + V3((0, r.uniform(-1, 1) * 0.03, r.uniform(-1, 1) * 0.03))), tuple(q)], 0.012 * 0.62 ** k + 0.002))
        tips.append((p.lerp(q, 0.55), k)), tips.append((q, k))
        if k < 3:
            for _ in range(3):
                grow(p.lerp(q, r.uniform(0.35, 1.0)), (d + V3((r.uniform(-0.1, 0.1), r.uniform(-0.9, 0.9), r.uniform(-0.5, 0.8)))).normalized(), l * r.uniform(0.55, 0.8), k + 1)
    grow(V3((0, 0, 0)), V3((0.0, 0.86, 0.50)).normalized(), 0.62, 0)
    grow(V3((0.05, 0.1, -0.35)), V3((0.05, 0.90, 0.30)).normalized(), 0.50, 0)
    for P, w in L:
        E.tubes("be_brb", [P], w, m["be_bark"], e, 8)
    me = SA.BY_ball("be_lf", 1.0, m["be_sea0"], None, 12, 8)
    M = me.data
    bpy.data.objects.remove(me)
    sets = []
    for k, (n, a, b) in enumerate(((1, 0.030, 0.014), (3, 0.024, 0.022), (3, 0.034, 0.012), (2, 0.032, 0.012))):
        mm = M.copy()
        mm.materials.clear(), mm.materials.append(m[f"be_sea{k}"])
        X = []
        for q, lv in tips:
            if lv < 1 and k:
                continue
            for _ in range(n):
                w = 0.0 if k == 0 else 0.045
                X.append(tr(q + V3((r.uniform(-w, w), r.uniform(-w, w), r.uniform(-w, w) + (0.014 if k == 0 else 0)))) @ (rot(0, 4, "X") if k == 0 else Matrix.Rotation(r.uniform(0, 6), 4, (r.random(), r.random(), r.random() + 0.1))) @ Matrix.Diagonal((a * (1 if k else 0.7), a * (1 if k else 1.5), b, 1)))
        vs, fs = [], []
        V0, F0 = np.array([v.co for v in mm.vertices]), [tuple(p.vertices) for p in mm.polygons]
        for Z in X:
            z = np.array(Z)
            o = len(vs) * len(V0)
            vs.append(V0 @ z[:3, :3].T + z[:3, 3])
            fs += [tuple(o + i for i in f) for f in F0]
        sets.append(E.solid(f"be_lv{k}", np.concatenate(vs), fs, m[f"be_sea{k}"], e))
        bpy.data.meshes.remove(mm)
    return e, sets


class Room:
    """My room, all my life long. set(on, age 0..3 (or 4, 5: a neighbour's), win=(colour, strength), door=0..1 open, hall=light in the hall)"""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("be_room")
        M = dict(m)
        self.wx, self.wy = [], []
        n0 = lambda: {o.name for o in e.children}       # noqa: E731
        a = n0()
        SN.wallx("be_wl", X0, X1, Y1, 0, HH, m["be_w0x"], e), SN.wallx("be_wl", X0, X1, Y0, 0, HH, m["be_w0x"], e, [(DOOR[0], DOOR[1], 0, DOOR[2])])
        self.wx = [bpy.data.objects[q] for q in n0() - a]
        a = n0()
        SN.wally("be_wm", Y0, Y1, X0, 0, HH, m["be_w0y"], e), SN.wally("be_wm", Y0, Y1, X1, 0, HH, m["be_w0y"], e, [WIN])
        self.wy = [bpy.data.objects[q] for q in n0() - a]
        SN.flat_("be_fl", X0, X1, Y0, Y1, 0.0, m["be_floor"], e), SN.flat_("be_cl", X0, X1, Y0, Y1, HH, m["be_ceil"], e)
        SN.skirting(M, e, ((X0, Y1 - 0.012), (X1, Y1 - 0.012)), ((X0 + 0.012, Y0), (X0 + 0.012, Y1)), ((X1 - 0.012, Y0), (X1 - 0.012, Y1)), ((X0, Y0 + 0.012), (DOOR[0] - 0.09, Y0 + 0.012)), ((DOOR[1] + 0.09, Y0 + 0.012), (X1, Y0 + 0.012)))
        # the hall behind the door, dark
        SN.flat_("be_hf", X0 - 0.4, 0.9, Y0 - 2.3, Y0, 0.0, m["be_floor"], e), SN.wallx("be_hw", X0 - 0.4, 0.9, Y0 - 2.3, 0, 3.0, m["be_hall"], e), SN.wally("be_hw", Y0 - 2.3, Y0, X0 - 0.4, 0, 3.0, m["be_hall"], e), SN.wally("be_hw", Y0 - 2.3, Y0, 0.9, 0, 3.0, m["be_hall"], e), SN.flat_("be_hc", X0 - 0.4, 0.9, Y0 - 2.3, Y0, 3.0, m["be_hall"], e)
        for x in (DOOR[0], DOOR[1]):
            bx("be_jb", (x, Y0 - 0.060, DOOR[2] / 2), (0.030, 0.135, DOOR[2]), m["be_trim"], e, 0.0)
        bx("be_jb", ((DOOR[0] + DOOR[1]) / 2, Y0 - 0.060, DOOR[2]), (DOOR[1] - DOOR[0], 0.135, 0.030), m["be_trim"], e, 0.0)
        for s in (1, -1):
            SN.frame(M, e, DOOR[0], DOOR[1], DOOR[2], Y0 if s > 0 else Y0 - 0.125, s)
        h = self.door = H.empty("be_dr", e, (DOOR[0] + 0.022, Y0 - 0.020, 0.006))
        BC.door_(h, dict(m, bi_brass=m["be_brass"]), "be_door", DOOR[1] - DOOR[0] - 0.044, DOOR[2] - 0.03, "be_drl", 0.038)
        # the window
        q = H.empty("be_wd", e)
        q.matrix_local = tr((X1, (WIN[0] + WIN[1]) / 2, 0)) @ rot(-G2, 4, "Z")
        a = (WIN[1] - WIN[0]) / 2
        n1 = {o.name for o in q.children}
        SN.window(dict(M, yn_win=m["be_win"]), q, -a, a, WIN[2], WIN[3], 0.0)
        for o in [o for o in q.children if o.name.startswith("yn_gl")]:
            o.location.y += 0.95                                # the sky is further away than the branch
            o.scale = (2.6, 1, 2.4)
            o.visible_shadow = False
        for o in q.children:                                    # it was made for a wall that looks the other way
            pass
        self.br, self.lv = branch(m, e, (X1 + 0.42, WIN[0] - 0.18, 1.28))
        for s in (-1, 1):                                       # curtains
            r = []
            for z in np.linspace(0.92, 2.20, 12):
                r.append([(X1 - 0.075 - 0.022 * S(u * 34), (WIN[0] if s < 0 else WIN[1]) + s * (0.19 * u - 0.06) , z) for u in np.linspace(0, 1, 60)])
            D.loft("be_cu", r, m["be_ocher"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        D.tube("be_cr", [V3((X1 - 0.075, WIN[0] - 0.30, 2.215)), V3((X1 - 0.075, WIN[1] + 0.30, 2.215))], 0.011, m["be_brass"], e)
        o = lathe("be_rg", [(0.0001, 0.010), (0.80, 0.010), (0.86, 0.007), (0.88, 0.0)], m["be_rug"], e, (0.62, 0.30, 0.0), 90)
        o.location, o.scale = (0.12, -0.35, 0.002), (1.0, 0.92, 1)
        # what belongs to every age. 0: drawings and a shelf with toys
        g = self.age = [H.empty(f"be_a{k}", e) for k in range(4)]

        def pic(par, x, z, w, h, file, frame=None, a=0.0, y=Y1):
            p = H.empty("be_pic", par)
            p.matrix_local = tr((x, y - 0.006, z)) @ rot(a, 4, "Y")
            VD.leaflet("be_pc", [(-w / 2, -0.006, -h / 2), (w / 2, -0.006, -h / 2), (w / 2, -0.006, h / 2), (-w / 2, -0.006, h / 2)], [(0, 0), (1, 0), (1, 1), (0, 1)], file, p)
            if frame:
                k = 0.024
                for c, s_ in (((0, -0.006, h / 2 + k / 2), (w + 2 * k, 0.026, k)), ((0, -0.006, -h / 2 - k / 2), (w + 2 * k, 0.026, k)), ((w / 2 + k / 2, -0.0055, 0), (k, 0.026, h)), ((-w / 2 - k / 2, -0.0055, 0), (k, 0.026, h))):
                    bx("be_pf", c, s_, frame, p, 0.004)
            return p
        self.pic = pic
        P = {k: VD.printed(f"be_p_{k}", f"atyourfeet/{k}.png")[0] for k in ("tall", "piano", "sun", "band", "tree", "pair", "kids", "old")}
        pic(g[0], -0.72, 1.62, 0.30, 0.42, P["tall"], None, 0.05), pic(g[0], -1.16, 1.40, 0.34, 0.25, P["piano"], None, -0.07), pic(g[0], 0.98, 1.58, 0.34, 0.27, P["sun"], None, 0.04)
        for dx, z in ((-0.72, 1.822), (-1.16, 1.517), (0.98, 1.706)):
            SA.BY_ball("be_tk", 0.008, m["be_pin0"], g[0], 14, 10).location = (dx, Y1 - 0.018, z)
        sh = H.empty("be_sh", e)
        bx("be_sh1", (1.36, Y1 - 0.115, 1.22), (0.90, 0.21, 0.026), m["be_wood"], sh, 0.004)
        for x in (1.02, 1.70):
            bx("be_sh2", (x, Y1 - 0.09, 1.155), (0.026, 0.16, 0.11), m["be_wood"], sh, 0.004)
        r, top = random.Random(9), 1.233
        for i in range(3):                                      # 0: blocks, a wooden horse's place: a tin drum, a ball
            bx("be_bl", (1.03 + 0.064 * (i % 2) + 0.03 * (i // 2), Y1 - 0.11, top + 0.028 + 0.057 * (i // 2)), (0.055, 0.055, 0.055), m[("be_jam", "be_ocher", "be_moss")[i]], g[0], 0.005).rotation_euler.z = 0.2 * i
        lathe("be_dm", [(0.0001, 0.105), (0.062, 0.105), (0.066, 0.100), (0.066, 0.005), (0.062, 0.0), (0.0001, 0.0)], m["be_jam"], g[0], (1.28, Y1 - 0.115, top), 40, False)
        for z in (0.010, 0.095):
            B.torus("be_dr1", 0.0665, 0.0050, z + top, m["be_brass"], g[0]).location = (1.28, Y1 - 0.115, 0)
        SA.BY_ball("be_bl2", 0.062, m["be_ocher"], g[0], 30, 20).location = (1.52, Y1 - 0.115, top + 0.062)

        def books(par, x0, x1, cols, seed):
            r_, x = random.Random(seed), x0
            while x < x1:
                a_, b_ = r_.uniform(0.018, 0.042), r_.uniform(0.15, 0.235)
                bx("be_bk", (x + a_ / 2, Y1 - 0.115, top + b_ / 2), (a_ - 0.002, 0.15, b_), m[r_.choice(cols)], par, 0.002)
                x += a_
        # 1: a band I liked for one summer, a guitar, books
        pic(g[1], -0.92, 1.56, 0.52, 0.72, P["band"], None, 0.0), books(g[1], 0.97, 1.72, ("be_jam", "be_ink", "be_ocher", "be_paper", "be_cord"), 2)
        gt = H.empty("be_gt", g[1])
        gt.matrix_local = tr((-1.42, Y1 - 0.17, 0.0)) @ rot(0.16, 4, "X") @ rot(-0.06, 4, "Y")
        prof = [(0.0, 0.02), (0.13, 0.05), (0.180, 0.14), (0.165, 0.25), (0.118, 0.33), (0.128, 0.42), (0.120, 0.49), (0.05, 0.535), (0.0, 0.54)]
        o = RI.plate("be_gtb", [*[(x, z) for x, z in MU.MI.round6(prof, 3)], *[(-x, z) for x, z in MU.MI.round6(prof, 3)[::-1][1:-1]]], 0.090, m["be_wood"], (), 0.008)
        o.parent = gt
        K_ = lathe("be_gth", [(0.0001, 0), (0.043, 0), (0.043, 0.002), (0.0001, 0.002)], m["be_ink"], gt, (0, 0, 0), 40, False)
        K_.matrix_local = tr((0, -0.0462, 0.36)) @ rot(G2, 4, "X")
        bx("be_gtn", (0, -0.030, 0.79), (0.050, 0.030, 0.56), m["be_cord"], gt, 0.006), bx("be_gtk", (0, -0.026, 1.12), (0.072, 0.022, 0.13), m["be_cord"], gt, 0.006)
        E.tubes("be_gts", [[(-0.018 + 0.0072 * i, -0.0500, 0.22), (-0.015 + 0.006 * i, -0.0480, 1.08)] for i in range(6)], 0.0009, m["be_steel"], gt, 6)
        # 2: a wedding, two children, a wireless, a plant
        pic(g[2], -0.80, 1.60, 0.30, 0.40, P["pair"], m["be_gold"]), pic(g[2], 0.78, 1.66, 0.36, 0.27, P["kids"], m["be_wood"]), pic(g[2], -1.28, 1.52, 0.32, 0.24, P["tree"], m["be_wood"])
        bx("be_wr", (1.17, Y1 - 0.115, top + 0.080), (0.27, 0.13, 0.16), m["be_wood"], g[2], 0.018), bx("be_wr2", (1.12, Y1 - 0.182, top + 0.082), (0.13, 0.006, 0.10), m["be_ocher"], g[2], 0.004)
        for z in (0.055, 0.108):
            lathe("be_wrk", [(0.0001, 0.012), (0.014, 0.012), (0.016, 0.0)], m["be_ivo"], g[2], (0, 0, 0), 22, False).matrix_local = tr((1.245, Y1 - 0.180, top + z)) @ rot(G2, 4, "X")
        books(g[2], 1.38, 1.60, ("be_jam", "be_paper", "be_cord", "be_ocher"), 7)
        # 3: everybody
        for x, z, w, h_, k, f in ((-0.66, 1.70, 0.24, 0.32, "pair", "be_gold"), (-1.02, 1.58, 0.30, 0.23, "kids", "be_wood"), (-1.42, 1.64, 0.24, 0.32, "old", "be_wood"), (-1.00, 1.96, 0.30, 0.22, "tree", "be_gold"), (0.76, 1.70, 0.30, 0.22, "kids", "be_gold"), (1.14, 1.72, 0.24, 0.32, "tall", "be_wood"), (1.52, 1.68, 0.28, 0.21, "piano", "be_gold")):
            pic(g[3], x, z, w, h_, P[k], m[f])
        books(g[3], 0.97, 1.30, ("be_paper", "be_jam", "be_ocher", "be_cord", "be_moss"), 12)
        lathe("be_vs", [(0.0001, 0.0), (0.034, 0.0), (0.050, 0.045), (0.036, 0.095), (0.024, 0.112), (0.028, 0.124)], m["be_bowl"], g[3], (1.52, Y1 - 0.115, top), 40, False)
        for i in range(7):
            a_ = 0.9 * i
            q_ = V3((1.52 + 0.060 * C(a_), Y1 - 0.115 + 0.040 * S(a_), top + 0.22 + 0.02 * (i % 3)))
            D.tube("be_vt", [V3((1.52, Y1 - 0.115, top + 0.10)), q_], 0.0022, m["be_moss"], g[3])
            o = SA.BY_ball("be_vb", 0.020, m["be_ball2" if i % 2 else "be_ball"], g[3], 18, 12)
            o.location, o.scale = q_, (1, 1, 0.7)
        self.dec = [[o for o in fam(q) if o.type != "EMPTY"] for q in g]
        self.shf = [o for o in fam(sh) if o.type != "EMPTY"]
        # pencil lines on the door frame: how tall I was
        for i, (z, w) in enumerate(((0.80, 0.030), (0.865, 0.034), (0.93, 0.030), (0.985, 0.036), (1.045, 0.031), (1.098, 0.034))):
            bx("be_mk", (DOOR[1] + 0.036, Y0 + 0.0345, z), (w, 0.0016, 0.0032), m["be_ink"], e, 0.0)
        # a little cupboard beside the bed
        t = self.nt = H.empty("be_nt", e, (-0.86, 2.13, 0))
        bx("be_nt1", (0, 0, 0.29), (0.38, 0.36, 0.54), m["be_wood"], t, 0.008), bx("be_nt2", (0, 0, 0.570), (0.42, 0.40, 0.024), m["be_wood"], t, 0.006), bx("be_nt3", (0, -0.186, 0.44), (0.31, 0.014, 0.17), m["be_wood"], t, 0.004)
        SA.BY_ball("be_nt4", 0.014, m["be_brass"], t, 18, 12).location = (0, -0.203, 0.44)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.st = (True, None)
        for k in range(4):
            show(self.dec[k], True)
        self.set(False)

    def set(self, on=True, age=0, win=((0.40, 0.30, 0.18), 0.5), door=0.0):
        self.e.location = (0, 0, 0) if on else (0, 0, -300)
        if self.st[1] != age:
            for k in range(4):
                show(self.dec[k], k == age)
            show(self.shf, age < 4)
            for k in range(4):
                show([self.lv[k]], k == {0: 0, 1: 1, 2: 2, 3: 3}.get(age, 0))
            for q, a in ((self.wx, "x"), (self.wy, "y")):
                for o in q:
                    o.data.materials[0] = self.m[f"be_w{age}{a}"]
            self.st = (on, age)
        self.door.rotation_euler.z = 1.62 * door
        w = self.m["_wind"]
        w.inputs["Emission Color"].default_value, w.inputs["Emission Strength"].default_value = (*win[0], 1), win[1]
        w.inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1)


class Piano:
    """An upright piano. Its front looks to -Y; the origin on the floor in the middle of its back edge. lid: how far the top stands open; keys: which of them are down."""

    def __init__(self, m, par):
        e = self.e = H.empty("be_pi", par)
        k = m["be_pian"]
        W = 1.42
        bx("be_pi1", (0, -0.300, 0.075), (W, 0.50, 0.15), k, e, 0.006)
        bx("be_pi1", (0, -0.150, 0.42), (W - 0.04, 0.26, 0.56), k, e, 0.004)
        for s in (-1, 1):
            bx("be_pis", (s * (W / 2 - 0.0225), -0.160, 0.610), (0.045, 0.312, 1.215), k, e, 0.006)
            bx("be_pia", (s * (W / 2 - 0.045), -0.430, 0.720), (0.090, 0.260, 0.150), k, e, 0.014)
            lathe("be_pil", [(0.0001, 0.15), (0.040, 0.15), (0.044, 0.19), (0.030, 0.24), (0.026, 0.40), (0.036, 0.58), (0.042, 0.63), (0.0001, 0.645)], k, e, (s * (W / 2 - 0.055), -0.500, 0), 32, False)
        bx("be_pib", (0, -0.420, 0.668), (W - 0.10, 0.280, 0.045), k, e, 0.004)
        bx("be_pif", (0, -0.290, 0.965), (W - 0.09, 0.020, 0.50), k, e, 0.003)                             # the front board
        bx("be_pin", (0, -0.012, 0.80), (W - 0.09, 0.022, 0.80), k, e, 0.0)                                # the back
        for s in (-1, 1):                                       # two panels with a frame
            for (cx, cz, sx, sz) in ((s * 0.34, 1.150, 0.56, 0.016), (s * 0.34, 0.850, 0.56, 0.016), (s * 0.34 - 0.272, 1.0, 0.016, 0.30), (s * 0.34 + 0.272, 1.0, 0.016, 0.30)):
                bx("be_pip", (cx, -0.3035, cz), (sx, 0.010, sz), k, e, 0.003)
        n = 40
        wk = (W - 0.19) / n
        self.kw, self.kb = [], []
        for i in range(n):
            o = bx("be_key", ((i - (n - 1) / 2) * wk, -0.470, 0.7000), (wk - 0.0016, 0.170, 0.020), m["be_ivo"], e, 0.0018)
            self.kw.append(o)
            if i % 7 not in (2, 6) and i < n - 1:
                self.kb.append(bx("be_keb", ((i - (n - 1) / 2 + 0.5) * wk, -0.430, 0.7140), (wk * 0.52, 0.098, 0.024), m["be_ebo"], e, 0.003))
        bx("be_fel", (0, -0.374, 0.714), (W - 0.18, 0.012, 0.010), m["be_felt"], e, 0.0)
        bx("be_dsk", (0, -0.318, 0.902), (0.62, 0.030, 0.014), k, e, 0.003)
        for s in (-1, 1):
            q = bx("be_shm", (s * 0.108, -0.327, 1.035), (0.206, 0.004, 0.255), m["be_paper"], e, 0.0)
            q.rotation_euler = (-0.14, 0, s * 0.10)
            for j in range(4):
                for l in range(3):
                    b_ = bx("be_shl", (0, -0.0032, 0.090 - 0.056 * j - 0.008 * l), (0.170, 0.0008, 0.0012), m["be_ink"], q, 0.0)
                for l in range(5):
                    bx("be_shn", (-0.066 + 0.033 * l, -0.0034, 0.090 - 0.056 * j - 0.008 * ((l * 7 + j * 3) % 3) + 0.004), (0.0070, 0.0010, 0.0052), m["be_ink"], q, 0.0)
        for s in (-1, 1):
            bx("be_ped", (s * 0.055, -0.560, 0.055), (0.045, 0.11, 0.012), m["be_brass"], e, 0.005)
        h = self.lid = H.empty("be_lid", e, (0, 0.004, 1.222))
        bx("be_lidb", (0, -0.166, 0.012), (W + 0.02, 0.345, 0.024), k, h, 0.007)
        self.slv = limb("be_out", [(-0.30, -0.150, 1.185), (-0.315, -0.300, 1.212), (-0.325, -0.362, 1.165), (-0.330, -0.372, 1.030), (-0.322, -0.366, 0.930)], (0.040, 0.026, 0.044, 0.050, 0.050), m["be_coat"], e, flat=1.0, folds=0.05)
        self.slc = limb("be_out", [(-0.3235, -0.367, 0.952), (-0.3225, -0.3665, 0.938), (-0.3215, -0.366, 0.922)], (0.0535, 0.0550, 0.0525), m["be_coatd"], e)
        self.set()

    def set(self, lid=0.0, down=(), out=False):
        self.lid.rotation_euler.x = -1.25 * lid
        for i, o in enumerate(self.kw):
            o.rotation_euler.x = 0.045 if i in down else 0.0
        show([self.slv, self.slc], out)


class Parlour:
    """My teacher's front room, in winter. set(on, win). .pi the piano."""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("be_parl", None, (PX, 0, 0))
        a, w = m, PW
        M = dict(m)
        hx = [(0.62, 1.66, 1.02, 2.10)]
        SN.wallx("be_pw", -w, w, P1, 0, PH, m["be_pax"], e, hx), SN.wallx("be_pw", -w, w, P0, 0, PH, m["be_pax"], e), SN.wally("be_pv", P0, P1, -w, 0, PH, m["be_pay"], e), SN.wally("be_pv", P0, P1, w, 0, PH, m["be_pay"], e)
        SN.flat_("be_pf", -w, w, P0, P1, 0.0, m["be_floor"], e), SN.flat_("be_pc", -w, w, P0, P1, PH, m["be_ceil"], e)
        SN.skirting(M, e, ((-w, P1 - 0.012), (w, P1 - 0.012)), ((-w + 0.012, P0), (-w + 0.012, P1)), ((w - 0.012, P0), (w - 0.012, P1)), ((-w, P0 + 0.012), (w, P0 + 0.012)))
        q = self.wd = H.empty("be_pwd", e, (0, P1, 0))
        SN.window(dict(M, yn_win=m["be_win"]), q, 0.62, 1.66, 1.02, 2.10, 0.0)
        for o in [o for o in q.children if o.name.startswith("yn_gl")]:
            o.location.y += 0.95
            o.scale, o.visible_shadow = (2.6, 1, 2.4), False
        f = self.fl = BZ.boxes("be_pfl", [(tr((0.45 + 1.4 * random.Random(i).random(), P1 + 0.28 + 0.5 * random.Random(i + 900).random(), 0.98 + 1.2 * random.Random(i + 77).random())), (0.011,) * 3) for i in range(90)], m["be_flk"], e)
        bx("be_psn", (1.14, P1 + 0.035, 1.012), (1.10, 0.05, 0.035), m["be_flk"], e, 0.010)
        for s in (-1, 1):
            r = [[((0.62 if s < 0 else 1.66) + s * (0.24 * u - 0.08), P1 - 0.080 - 0.024 * S(u * 36), z) for u in np.linspace(0, 1, 64)] for z in np.linspace(0.10, 2.26, 14)]
            D.loft("be_pcu", r, m["be_wool"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        D.tube("be_pcr", [V3((0.20, P1 - 0.080, 2.275)), V3((2.08, P1 - 0.080, 2.275))], 0.012, m["be_brass"], e)
        o = lathe("be_prg", [(0.0001, 0.010), (1.30, 0.010), (1.36, 0.007), (1.38, 0.0)], m["be_rug"], e, (0, 0, 0), 110)
        v = o.data.vertices
        for q_ in v:                                            # its rings lie round the place where the bed turns
            q_.co.x, q_.co.y = q_.co.x + 0.62, q_.co.y + 0.30
        o.location = (BEDC.x - PX - 0.62, BEDC.y - 0.30, 0.002)
        g = H.empty("be_pip0", e)
        g.matrix_local = tr((-PW + 0.012, 0.55, 0)) @ rot(G2, 4, "Z")
        self.pi = Piano(m, g)
        self.piM = tr((PX - PW + 0.012, 0.55, 0)) @ rot(G2, 4, "Z")
        s_ = self.stool = H.empty("be_sto", e)
        lathe("be_st1", [(0.0001, 0.485), (0.150, 0.485), (0.166, 0.470), (0.166, 0.440), (0.150, 0.428), (0.0001, 0.428)], m["be_felt"], s_, (0, 0, 0), 48, False)
        lathe("be_st2", [(0.0001, 0.428), (0.055, 0.428), (0.030, 0.36), (0.034, 0.20), (0.050, 0.13), (0.0001, 0.12)], m["be_pian"], s_, (0, 0, 0), 32, False)
        for i in range(3):
            a_ = 2.1 * i + 0.4
            D.tube("be_st3", D.bez([V3((0.03 * C(a_), 0.03 * S(a_), 0.15)), V3((0.12 * C(a_), 0.12 * S(a_), 0.13)), V3((0.17 * C(a_), 0.17 * S(a_), 0.02))], 12), 0.016, m["be_pian"], s_)
        P = {k: bpy.data.materials.get(f"be_p_{k}") or VD.printed(f"be_p_{k}", f"atyourfeet/{k}.png")[0] for k in ("tree", "old")}
        for x, z, w_, h_, k, f_ in ((-0.55, 1.62, 0.44, 0.33, "tree", "be_gold"), (-1.30, 1.72, 0.30, 0.40, "old", "be_wood")):
            p = H.empty("be_ppic", e, (x, P1 - 0.006, z))
            VD.leaflet("be_pc", [(-w_ / 2, -0.006, -h_ / 2), (w_ / 2, -0.006, -h_ / 2), (w_ / 2, -0.006, h_ / 2), (-w_ / 2, -0.006, h_ / 2)], [(0, 0), (1, 0), (1, 1), (0, 1)], P[k], p)
            t = 0.030
            for c, s2 in (((0, -0.006, h_ / 2 + t / 2), (w_ + 2 * t, 0.028, t)), ((0, -0.006, -h_ / 2 - t / 2), (w_ + 2 * t, 0.028, t)), ((w_ / 2 + t / 2, -0.0055, 0), (t, 0.028, h_)), ((-w_ / 2 - t / 2, -0.0055, 0), (t, 0.028, h_))):
                bx("be_pf", c, s2, m[f_], p, 0.004)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True, win=((0.40, 0.30, 0.18), 0.5), stool=(-1.12, 0.55), snow=0.0):
        self.e.location = (PX, 0, 0) if on else (PX, 0, -300)
        self.stool.location = (*stool, 0)
        self.fl.location.z = -0.18 * (snow % 1.0)
        if on:
            w = self.m["_wind"]
            w.inputs["Emission Color"].default_value, w.inputs["Emission Strength"].default_value = (*win[0], 1), win[1]
            w.inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1)


def bedat(turn=0.0):
    """The frame of her bed: turned round its middle. At 0 its foot looks at the camera's wall (-Y); at pi at the window."""
    return tr(BEDC) @ rot(turn, 4, "Z") @ tr((0, -1.1875, 0))


# ---------------------------------------------------------------- the road
class Road:
    """Evening, snow, a road between hedges, the houses behind it. set(on). People walk along +Y at x = RX."""

    def __init__(self, m):
        e = self.e = H.empty("be_road")
        x, y = np.meshgrid(np.concatenate([np.linspace(-40, -4.2, 40), np.linspace(-4, 4, 150), np.linspace(4.2, 40, 40)]), np.concatenate([np.linspace(-6, 12, 260), np.linspace(12.3, 80, 120)]))
        self.z = z = 0.10 * np.exp(-((np.abs(x) - 2.0) / 0.55) ** 2) + 0.05 * V.nz((x * 0.8).ravel(), (y * 0.5).ravel(), 1.0, 5).reshape(x.shape) * np.clip((np.abs(x) - 1.2) / 1.5, 0, 1) + 1.8 * sm((np.abs(x) - 5) / 30) + 0.0
        z = z + 0.012 * V.nz((x * 7).ravel(), (y * 3).ravel(), 1.0, 8).reshape(x.shape) * (np.abs(x) < 1.5)
        for c in (-0.72, 0.72):
            z = z - 0.030 * np.exp(-((x - c) / 0.10) ** 4)
        SA.gridfast("be_sno", x, y, z, m["be_snow"], {}).parent = e
        self.g_ = (x[0], y[:, 0], z)
        r = random.Random(3)
        for i, (px, py) in enumerate(((-2.35, 3.4), (2.35, 9.5), (-2.35, 16.0), (2.35, 23.0), (-2.35, 31.0))):
            SO.lamppost(e, m, (px, py, 0.05))
        self.li = []
        for i, (px, py) in enumerate(((-2.35, 3.4), (2.35, 9.5), (-2.35, 16.0))):
            li = BZ.lamp(f"be_rl{i}", "POINT", (1.0, 0.66, 0.34), 0, 0.10)
            li.location = (RX + px * 0.93, py, 2.55)
            self.li.append(li)
        for i, (px, py, a, s) in enumerate(((-9.5, 14, -0.5, 0.9), (9.8, 20, 0.6, 0.9), (-10.5, 30, -0.4, 1.0), (11, 36, 0.4, 1.0), (-3.5, 52, 0.05, 1.0))):
            DR.cottage(m, e, px, py, 0.5, a + (PI if False else 0), s, ((1, 0, 1), (0, 1, 1), (1, 1, 0), (0, 0, 1), (1, 0, 0))[i])
        t = MC.bare_tree(dict(mbark=m["be_bark"]), 5.2, 4)
        t2 = MC.bare_tree(dict(mbark=m["be_bark"]), 6.4, 9)
        for i, (px, py, s, a) in enumerate(((-3.9, 7.5, 1.0, 0.3), (4.1, 14.2, 0.9, 2.0), (-4.3, 22, 1.1, 4.0), (4.6, 28, 1.0, 1.0), (-5.0, 38, 1.2, 5.0), (5.2, 45, 1.2, 2.6), (3.7, 4.6, 0.8, 3.3))):
            o = D.put(t if i % 2 else t2, px, py, 0.02, s, a, 0.0)
            o.parent = e
        self.flk = BZ.boxes("be_rfl", [(tr((r.uniform(-4, 4), r.uniform(-1.6, 14), r.uniform(0, 5.0))), (0.018,) * 3) for _ in range(900)], m["be_flk"], e)
        self.flk2 = BZ.boxes("be_rfl", [(tr((r.uniform(-4, 4), r.uniform(-1.6, 14), r.uniform(5.0, 10.0))), (0.018,) * 3) for _ in range(900)], m["be_flk"], e)
        self.tk = {}
        for k, (dx, w, l, st) in enumerate(((-0.34, 0.062, 0.165, 0.46), (0.42, 0.040, 0.115, 0.30))):
            self.tk[k] = [(-5.6 + st * i, tr((RX + dx + (1 if i % 2 else -1) * 0.085 * (1.4 if k == 0 else 0.9), -5.6 + st * i, 0.0)) @ rot(-(1 if i % 2 else -1) * 0.10, 4, "Z"), l / 0.150) for i in range(int(12 / st))]
        self.pr = AF_.Tracks(m, 80)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def high(self, x, y):
        X, Y, Z = self.g_
        i, j = int(np.clip(np.searchsorted(X, x), 1, len(X) - 1)), int(np.clip(np.searchsorted(Y, y), 1, len(Y) - 1))
        return float(max(Z[j - 1:j + 1, i - 1:i + 1].ravel()))

    def set(self, on=True, e=60.0, t=0.0, upto=(None, None)):
        self.e.location = (RX, 0, 0) if on else (RX, 0, -300)
        for li in self.li:
            li.data.energy = e if on else 0.0
        q = (0.75 * t) % 5.0
        self.flk.location, self.flk2.location = (0.25 * S(0.7 * t), 0, -q), (0.25 * S(0.7 * t), 0, -q)
        L = [(M, s) for k in (0, 1) for y, M, s in self.tk[k] if upto[k] is not None and y < upto[k] - 0.12] if on else []
        self.pr.set([(tr((0, 0, self.high(M.translation.x - RX, M.translation.y) + 0.004)) @ M, s) for M, s in L])


# ---------------------------------------------------------------- small things
class Cake:
    """The origin on the table, in the middle under the plate. set(M, t, lit)."""

    def __init__(self, m, n=9):
        e = self.e = H.empty("be_ck")
        lathe("be_ckp", [(0.0001, 0.0), (0.100, 0.0), (0.165, 0.014), (0.168, 0.018), (0.100, 0.008), (0.0001, 0.007)], m["be_bowl"], e, (0, 0, 0), 64, False)
        lathe("be_ckb", MU.MI.round6([(0.0001, 0.008), (0.118, 0.008), (0.122, 0.030), (0.122, 0.092), (0.114, 0.102), (0.0001, 0.104)], 3), m["be_ice"], e, (0, 0, 0), 80, False)
        for z in (0.045, 0.071):
            B.torus("be_ckj", 0.1212, 0.0042, z, m["be_jam"], e)
        r = np.random.default_rng(3)
        self.fl = []
        for i in range(n):
            a = 2 * PI * i / n + 0.2
            x, y = 0.078 * C(a), 0.078 * S(a)
            lathe("be_cc", [(0.0001, 0.066), (0.0052, 0.066), (0.0056, 0.0)], m["be_wax"], e, (x, y, 0.102), 14, False)
            D.tube("be_cw", [V3((x, y, 0.167)), V3((x, y, 0.175))], 0.0009, m["be_ink"], e)
            o = lathe("be_cf", [(0.0001, 0.0), (0.0046, 0.006), (0.0050, 0.011), (0.0026, 0.020), (0.0001, 0.030)], m["be_flame"], e, (0, 0, 0), 14, False)
            o.location, o.visible_shadow = (x, y, 0.171), False
            self.fl.append(o)
        self.li = BZ.lamp("be_cl", "POINT", (1.0, 0.62, 0.30), 0, 0.05)
        self.set()

    def set(self, M=None, t=0.0, lit=True, e=1.2):
        self.e.matrix_world = M if M is not None else FAR
        for i, o in enumerate(self.fl):
            o.scale = (1, 1, (0.92 + 0.13 * S(9 * t + 2.1 * i)) if lit else 0.001)
        self.li.location = (M @ V3((0, 0, 0.26))) if M is not None else (0, 0, -300)
        self.li.data.energy = e * (0.94 + 0.06 * S(11 * t) * S(5 * t)) if lit and M is not None else 0.0


def table_(m):
    """A small round table with a cloth. Top at z 0.60."""
    e = H.empty("be_tb")
    lathe("be_tbt", [(0.0001, 0.585), (0.40, 0.585), (0.41, 0.575), (0.0001, 0.560)], m["be_wood"], e, (0, 0, 0), 64, False)
    lathe("be_tbl", [(0.0001, 0.56), (0.045, 0.56), (0.032, 0.40), (0.040, 0.16), (0.20, 0.03), (0.21, 0.0), (0.0001, 0.0)], m["be_wood"], e, (0, 0, 0), 40, False)
    rows = []
    for r_, z in ((0.0001, 0.600), (0.20, 0.600), (0.39, 0.600), (0.412, 0.594), (0.425, 0.570), (0.432, 0.50), (0.440, 0.42), (0.448, 0.36)):
        k = max(0, (r_ - 0.41) / 0.038)
        rows.append([(C(a) * r_ * (1 + 0.045 * k * S(9 * a)), S(a) * r_ * (1 + 0.045 * k * S(9 * a)), z - 0.02 * k * S(4 * a)) for a in [2 * PI * i / 120 for i in range(120)]])
    D.loft("be_tbc", rows, m["be_sheet"], e, cap=False)
    return e


def partyhat(m, name="be_ph", par=None):
    e = H.empty(name, par)
    lathe(name + "c", [(0.058, 0.0), (0.0600, 0.0), (0.0030, 0.150), (0.0001, 0.151)], m["be_hat"], e, (0, 0, 0), 48, False)
    r = np.random.default_rng(3)
    d = r.normal(size=(380, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    E.tubes(name + "b", np.array((0, 0, 0.152))[None, None] + d[:, None] * (0.004 + 0.016 * np.linspace(0, 1, 4)[None, :, None]), 0.0011, m["be_jam"], e, 4)
    return e


def balloon(m, key="be_ball", L=0.75):
    """The origin is the knot of its string, down below."""
    e = H.empty("be_bn")
    lathe("be_bnb", MU.MI.round6([(0.0001, L - 0.012), (0.010, L - 0.010), (0.012, L), (0.060, L + 0.050), (0.112, L + 0.130), (0.118, L + 0.190), (0.088, L + 0.255), (0.0001, L + 0.285)], 4), m[key], e, (0, 0, 0), 56, False)
    E.tubes("be_bns", [[tuple(q) for q in D.bez([V3((0, 0, 0)), V3((0.018, 0.0, L * 0.35)), V3((-0.012, 0.004, L * 0.7)), V3((0, 0, L))], 24)]], 0.0011, m["be_ink"], e, 6)
    return e


def card_(m, file="card", w=0.150, h=0.075):
    """A folded card that stands on a table; looks to -Y."""
    e = H.empty("be_cd")
    p = VD.printed(f"be_p_{file}", f"atyourfeet/{file}.png")[0]
    VD.leaflet("be_cd1", [(-w / 2, -0.020, 0.0), (w / 2, -0.020, 0.0), (w / 2, 0.0, h), (-w / 2, 0.0, h)], [(0, 0), (1, 0), (1, 1), (0, 1)], p, e)
    E.solid("be_cd2", [(-w / 2, 0.022, 0.0), (w / 2, 0.022, 0.0), (w / 2, 0.0006, h), (-w / 2, 0.0006, h)], [(0, 1, 2, 3)], m["be_paper"], e)
    return e


class Watch:
    """A pocket watch, face to -Y, its middle at the origin, the crown up. set(M, hour)."""

    def __init__(self, m):
        e = self.e = H.empty("be_wt")
        b = H.empty("be_wtb", e)
        b.matrix_local = rot(G2, 4, "X")                        # a lathe's axis z -> -Y
        lathe("be_wt1", MU.MI.round6([(0.0001, -0.0075), (0.026, -0.0070), (0.0320, 0.0), (0.0315, 0.0055), (0.0285, 0.0070), (0.0280, 0.0045), (0.0001, 0.0045)], 3), m["be_gold"], b, (0, 0, 0), 64, False)
        lathe("be_wt2", [(0.0001, 0.0050), (0.0278, 0.0050)], m["be_face"], b, (0, 0, 0), 64, False)
        for i in range(12):
            a = PI / 6 * i
            q = bx("be_wt3", (0, 0, 0), (0.0016 if i % 3 else 0.0024, 0.0045 if i % 3 else 0.0065, 0.0005), m["be_ink"], b, 0.0)
            q.matrix_local = rot(-a, 4, "Z") @ tr((0, 0.0235, 0.0054))
        self.h = [H.empty("be_wth", b) for _ in range(2)]
        bx("be_wt4", (0, 0.0062, 0.0062), (0.0021, 0.0165, 0.0005), m["be_ink"], self.h[0], 0.0), bx("be_wt5", (0, 0.0092, 0.0070), (0.0014, 0.0235, 0.0005), m["be_ink"], self.h[1], 0.0)
        B.torus("be_wt6", 0.0075, 0.0013, 0.0, m["be_gold"], None).matrix_world = tr((0, 0, 0))
        o = [q for q in bpy.data.objects if q.name.startswith("be_wt6")][-1]
        o.parent, o.matrix_local = e, tr((0, 0, 0.0430)) @ rot(G2, 4, "X")
        lathe("be_wt7", [(0.0001, 0.031), (0.0040, 0.031), (0.0044, 0.0365), (0.0001, 0.0375)], m["be_gold"], e, (0, 0, 0), 20, False)
        self.set()

    def set(self, M=None, hour=0.0):
        self.e.matrix_world = M if M is not None else FAR
        self.h[0].rotation_euler.z, self.h[1].rotation_euler.z = -2 * PI * hour / 12, -2 * PI * (hour % 1)


def needle_(m):
    """A needle along Z, the eye above, its thread hangs from the eye. E.tubes line in .t"""
    e = H.empty("be_nd")
    D.tube("be_nd1", [V3((0, 0, -0.030)), V3((0, 0, 0.026))], 0.00115, m["be_steel"], e)
    return e


def soup_(m):
    e = H.empty("be_so")
    lathe("be_so1", MU.MI.round6([(0.0001, 0.0), (0.034, 0.0), (0.036, 0.008), (0.072, 0.040), (0.082, 0.062), (0.079, 0.062), (0.068, 0.040), (0.032, 0.012), (0.0001, 0.010)], 3), m["be_bowl"], e, (0, 0, 0), 60, False)
    lathe("be_so2", [(0.0001, 0.0478), (0.0725, 0.0478)], m["be_soup"], e, (0, 0, 0), 48, False)
    return e


def spoon_(m):
    e = H.empty("be_sp")
    o = SA.BY_ball("be_sp1", 1.0, m["be_steel"], e, 26, 16)
    o.scale, o.location = (0.016, 0.022, 0.0050), (0, 0, 0)
    D.tube("be_sp2", D.bez([V3((0, 0.020, 0.001)), V3((0, 0.045, 0.010)), V3((0, 0.125, 0.016))], 12), 0.0026, m["be_steel"], e)
    return e


def thermo_(m):
    """A thermometer: the end in the mouth is the origin, it points to -Y."""
    e = H.empty("be_th")
    D.tube("be_th1", [V3((0, 0.004, 0)), V3((0, -0.105, 0.0))], 0.0040, m["be_face"], e)
    D.tube("be_th2", [V3((0, 0.004, 0.0034)), V3((0, -0.070, 0.0034))], 0.0013, m["be_jam"], e)
    SA.BY_ball("be_th3", 0.0044, m["be_steel"], e, 16, 10).location = (0, 0.006, 0)
    return e

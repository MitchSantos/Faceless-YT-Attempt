"""EP107: a narrow wooden house, its hall and its dining room, which can lean and fall over; the family that lives in it; and the crooked man with his cat and his mouse, who are all as straight as a candle, only at another angle.
Outside is the origin (the front of the house looks towards -Y), the hall lies at x = 60, the dining room at x = 90. A lean of a > 0 goes to the right (+X) when one looks along +Y. Metres.
Plum belongs to him. Lamps on cords, smoke, water in glasses and everybody's bodies know where down really is."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import basso as BS_
import bazyl as BA
import bengal as B
import birch as BI
import belle as BL
import biscuit as BC
import breizh as BZ
import canot as CN
import detail as D
import dresser as DR
import eire as E
import ginkgo as GK
import gloam as GM
import ruban as RU
import gogae as GO
import gott as GT
import gumnut as GN
import hag as H
import lea as LE
import machi as MA
import marche as MC
import naale as NA
import salar as SA
import savon as SV
import skogs as SK
import souris as RI
import station as Q
import tangren as TG
import varde as VD
import village as V
import vitrine as VI
import umi as U
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
G2 = PI / 2
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
FAR = tr((0, 0, -300))
HIS = math.radians(30)                                          # his angle
PIV = V3((1.8, 0.0, 0.0))                                       # the corner the house leans over
HX, HW, HD, HH = 60.0, 1.0, 6.4, 2.6                            # the hall: half its width, depth, height
DX, DW, DD, DH = 90.0, 1.75, 3.5, 2.6                           # the dining room
FENCE = -4.2
COIN = V3((-1.30 + 0.0602, FENCE, 1.0055))              # on top of the last post before the gap


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def mats():
    m = LE.mats()
    for k, v in NA.mats().items():
        m.setdefault(k, v)
    n, g = D.mat, Q.gloss
    m["ak_plum"], m["ak_plumd"] = n("ak_plum", (0.105, 0.020, 0.074), 0.92, (0.080, 0.015, 0.056), 260, 0.25), n("ak_plumd", (0.050, 0.010, 0.036), 0.9, (0.038, 0.008, 0.028), 260, 0.2)
    m["ak_straw"] = n("ak_straw", (0.560, 0.430, 0.210), 0.8, (0.440, 0.320, 0.140), 220, 0.6)
    m["ak_btn"] = g(n("ak_btn", (0.500, 0.430, 0.300), 0.4), 0.3, 0.5)
    m["ak_moust"] = n("ak_moust", (0.030, 0.020, 0.016), 0.6)
    # the house
    m["ak_clap"] = VD.stripes("ak_clap", [(0.660, 0.590, 0.440), (0.560, 0.490, 0.350)], 0.150, "Z", 0.9, 0.001)
    m["ak_clapy"] = VD.stripes("ak_clapy", [(0.600, 0.530, 0.390), (0.500, 0.435, 0.305)], 0.150, "Z", 0.9, 0.001)
    m["ak_trim"], m["ak_trimd"] = n("ak_trim", (0.700, 0.660, 0.560), 0.6, (0.620, 0.580, 0.480), 30, 0.08), n("ak_trimd", (0.300, 0.270, 0.210), 0.7, (0.240, 0.215, 0.165), 30, 0.1)
    m["ak_door"], m["ak_doord"] = n("ak_door", (0.026, 0.170, 0.170), 0.5, (0.020, 0.140, 0.142), 30, 0.08), n("ak_doord", (0.014, 0.095, 0.098), 0.6)
    m["ak_roof"] = BZ.blocks("ak_roof", (0.070, 0.085, 0.100), (0.105, 0.120, 0.132), (0.030, 0.036, 0.044), 0.26, 0.17, 0.5, True, 0.010, 0.85)
    m["ak_brick"] = BZ.blocks("ak_brick", (0.300, 0.100, 0.060), (0.380, 0.150, 0.095), (0.300, 0.270, 0.235), 0.22, 0.075, 0.5, False, 0.012, 0.9)
    m["ak_stone"] = n("ak_stone", (0.190, 0.180, 0.170), 0.95, (0.120, 0.115, 0.110), 9, 0.7)
    m["ak_soil"] = n("ak_soil", (0.090, 0.056, 0.034), 0.98, (0.050, 0.030, 0.018), 14, 0.8)
    m["ak_fence"] = U._wood("ak_fence", (0.300, 0.265, 0.215), (0.170, 0.148, 0.118), "x", 5.0, 0.5)
    m["ak_post"] = U._wood("ak_post", (0.290, 0.255, 0.205), (0.150, 0.130, 0.104), "z", 5.0, 0.6)
    m["ak_copper"] = BI._metal(n("ak_copper", (0.780, 0.360, 0.170), 0.28, (0.600, 0.250, 0.110), 90, 0.25), 1.0)
    m["ak_mat"] = n("ak_mat", (0.240, 0.150, 0.070), 1.0, (0.140, 0.085, 0.040), 300, 1.2)
    m["_win"] = []
    m["ak_win"] = []
    for i, c in enumerate(((1.0, 0.70, 0.34), (1.0, 0.62, 0.28))):
        q = V.emit(f"ak_win{i}", c, 1.0)
        m["ak_win"].append(q[0]), m["_win"].append(q[1].inputs["Emission Strength"])
    # indoors
    m["ak_papx"], m["ak_papy"] = (VD.stripes("ak_pap" + ax.lower(), [(0.580, 0.500, 0.350), (0.440, 0.400, 0.270), (0.580, 0.500, 0.350), (0.180, 0.320, 0.290)], 0.300, ax, 0.05, 0.0) for ax in "XY")
    m["ak_ceil"] = n("ak_ceil", (0.560, 0.530, 0.460), 0.95, (0.500, 0.470, 0.405), 5, 0.05)
    m["ak_floor"] = BC.boards("ak_floor", (0.230, 0.118, 0.052), (0.130, 0.062, 0.026))
    m["ak_wood"], m["ak_woodz"] = U._wood("ak_wood", (0.270, 0.140, 0.062), (0.150, 0.072, 0.030), "x", 4.0, 0.2), U._wood("ak_woodz", (0.270, 0.140, 0.062), (0.150, 0.072, 0.030), "z", 4.0, 0.2)
    m["ak_rug"] = VD.stripes("ak_rug", [(0.040, 0.190, 0.190), (0.520, 0.330, 0.075), (0.040, 0.190, 0.190), (0.500, 0.450, 0.340)], 0.62, "Y", 0.5, 0.004)
    m["ak_plate"], m["ak_plater"] = g(n("ak_plate", (0.700, 0.680, 0.620), 0.2), 0.10, 0.6), g(n("ak_plater", (0.040, 0.190, 0.200), 0.2), 0.10, 0.6)
    m["ak_pea"] = g(n("ak_pea", (0.150, 0.400, 0.035), 0.4, (0.110, 0.310, 0.025), 60, 0.05), 0.28, 0.5)
    m["ak_mash"] = n("ak_mash", (0.700, 0.580, 0.300), 0.7, (0.620, 0.500, 0.240), 40, 0.5)
    m["ak_shade"] = n("ak_shade", (0.700, 0.600, 0.400), 0.9)
    m["ak_bulb"], m["_bulb"] = (lambda q: (q[0], q[1].inputs["Emission Strength"]))(V.emit("ak_bulb", (1.0, 0.74, 0.42), 1.0))
    m["ak_level"], m["ak_levele"] = g(n("ak_level", (0.560, 0.330, 0.030), 0.4), 0.3, 0.4), g(n("ak_levele", (0.060, 0.058, 0.056), 0.5), 0.4, 0.3)
    m["ak_vial"], m["ak_bub"] = g(n("ak_vial", (0.340, 0.640, 0.060), 0.1), 0.05, 0.7), g(n("ak_bub", (0.800, 0.880, 0.500), 0.1), 0.05, 0.7)
    m["ak_water"] = g(n("ak_water", (0.320, 0.460, 0.480), 0.1), 0.04, 0.7)
    for i, (a, b, c) in enumerate((((0.300, 0.440, 0.480), (0.060, 0.200, 0.230), (0.700, 0.640, 0.500)), ((0.560, 0.470, 0.280), (0.120, 0.200, 0.075), (0.420, 0.110, 0.050)), ((0.420, 0.500, 0.500), (0.330, 0.270, 0.120), (0.100, 0.080, 0.070)))):
        for j, q in enumerate((a, b, c)):
            m[f"ak_pic{i}{j}"] = n(f"ak_pic{i}{j}", q, 0.8, tuple(0.85 * w for w in q), 26, 0.2)
    # people
    m["ak_must"], m["ak_mustd"] = n("ak_must", (0.560, 0.330, 0.045), 0.95, (0.460, 0.260, 0.030), 200, 0.5), n("ak_mustd", (0.400, 0.220, 0.028), 0.95, (0.320, 0.175, 0.020), 200, 0.5)
    m["ak_teal"] = n("ak_teal", (0.040, 0.220, 0.215), 0.95, (0.030, 0.170, 0.170), 200, 0.5)
    m["ak_flan"] = VD.stripes("ak_flan", [(0.380, 0.110, 0.045), (0.280, 0.075, 0.032), (0.420, 0.290, 0.130)], 0.12, "Z", 0.3, 0.002)
    m["ak_navy"], m["ak_cord"] = n("ak_navy", (0.036, 0.052, 0.090), 0.95, (0.026, 0.038, 0.068), 200, 0.3), n("ak_cord", (0.190, 0.115, 0.060), 0.95, (0.140, 0.084, 0.044), 240, 0.5)
    # outside
    m["ak_turf"], m["ak_blade"] = DR.turf("ak_turf"), GN.tonemat("ak_blade", 0.62, 0.22, 0.25)
    r1 = next(q for q in m["ak_turf"].node_tree.nodes if q.type == "VALTORGB").color_ramp.elements
    r1[0].color, r1[1].color = (0.070, 0.082, 0.024, 1), (0.150, 0.140, 0.044, 1)
    m["ak_leaf"], m["ak_leaf2"] = n("ak_leaf", (0.340, 0.200, 0.036), 0.8, (0.230, 0.120, 0.022), 5, 0.1), n("ak_leaf2", (0.150, 0.160, 0.040), 0.8, (0.095, 0.110, 0.028), 5, 0.1)
    m["ak_hw0"], m["ak_hw1"] = n("ak_hw0", (0.500, 0.440, 0.350), 0.9), n("ak_hw1", (0.330, 0.190, 0.120), 0.9)
    m["ak_hr"], m["ak_dark"] = n("ak_hr", (0.110, 0.075, 0.062), 0.9, (0.080, 0.054, 0.045), 4, 0.3), n("ak_dark", (0.018, 0.018, 0.022), 0.6)
    return m


# ---------------------------------------------------------------- outside
def wayx(y):
    return 0.93 - 0.030 * (y + 2.0) - 0.004 * (y + 2.0) ** 2 * (y < -2)


def gz(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = 0.030 * np.sin(0.7 * x + 0.4 * y) * np.sin(0.5 * y - 0.6 * x + 1.0) * sm((np.hypot(x, y - 1.5) - 4.0) / 3.0)
    return z + 1.6 * sm((y - 11.0) / 26.0) + 0.05 * sm((np.abs(x) - 10) / 8) * np.abs(x)


def gz1(x, y):
    return float(gz(x, y))


def _frame(par, m, x0, x1, z0, z1, y, k=0.095, key="ak_trim", t=0.05):
    for z in (z0 - k / 2, z1 + k / 2):
        bx("ak_fr", ((x0 + x1) / 2, y, z), (x1 - x0 + 2 * k, t, k), m[key], par, 0.004)
    for x in (x0 - k / 2, x1 + k / 2):
        bx("ak_fr", (x, y + 0.001, (z0 + z1) / 2), (k, t, z1 - z0), m[key], par, 0.004)


def _window(par, m, x0, x1, z0, z1, y, g=0):
    """In the front (it looks to -Y)."""
    _frame(par, m, x0, x1, z0, z1, y - 0.03)
    bx("ak_gl", ((x0 + x1) / 2, y - 0.006, (z0 + z1) / 2), (x1 - x0, 0.01, z1 - z0), m["ak_win"][g], par, 0.0)
    bx("ak_mu", ((x0 + x1) / 2, y - 0.026, (z0 + z1) / 2), (0.034, 0.03, z1 - z0), m["ak_trim"], par, 0.0), bx("ak_mu", ((x0 + x1) / 2, y - 0.0265, (z0 + z1) / 2), (x1 - x0, 0.03, 0.034), m["ak_trim"], par, 0.0)
    bx("ak_sil", ((x0 + x1) / 2, y - 0.075, z0 - 0.115), (x1 - x0 + 0.30, 0.15, 0.05), m["ak_trim"], par, 0.006)


class House:
    """Our house from outside: 3.6 wide, 4.8 deep, 5.3 to the ridge. set(on, a (how far it leans, to the right), door (radians), lit 0..1)."""

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("ak_house")
        e = self.e = H.empty("ak_hs", r)                       # its origin is the corner it leans over; x from -3.6 to 0
        w, d, ea, ri = 3.6, 4.8, 3.35, 5.25
        dx0, dx1, dh = -1.42, -0.50, 2.05                       # the door, close to the right corner
        o = RI.plate("ak_front", [(-w, 0), (0, 0), (0, ea), (-w / 2, ri), (-w, ea)], 0.10, m["ak_clap"], [[(dx0, 0.02), (dx0, dh), (dx1, dh), (dx1, 0.02)]])
        o.parent, o.matrix_local = e, tr((0, 0.05, 0))
        o = RI.plate("ak_back", [(-w, 0), (0, 0), (0, ea), (-w / 2, ri), (-w, ea)], 0.10, m["ak_clap"])
        o.parent, o.matrix_local = e, tr((0, d - 0.05, 0))
        for x in (-w + 0.05, -0.05):
            bx("ak_sidew", (x, d / 2, ea / 2), (0.10, d - 0.20, ea), m["ak_clapy"], e, 0.0)
        for x in (-w - 0.012, 0.012):                           # corner boards
            for y in (0.06, d - 0.06):
                bx("ak_cb", (x, y, ea / 2), (0.06, 0.15, ea), m["ak_trim"], e, 0.004)
        for x in (-w + 0.06, -0.06):
            bx("ak_cb", (x, -0.012, ea / 2), (0.13, 0.05, ea), m["ak_trim"], e, 0.004)
        bx("ak_flr", (-w / 2, d / 2, 0.03), (w - 0.2, d - 0.2, 0.10), m["ak_floor"], e, 0.0)
        bx("ak_fnd", (-w / 2, d / 2, -0.19), (w - 0.10, d - 0.10, 0.36), m["ak_stone"], e, 0.02)
        # the roof
        sl, L = math.atan2(ri - ea, w / 2), math.hypot(ri - ea, w / 2) + 0.36
        for s in (-1, 1):
            q = H.empty("ak_rf", e, (-w / 2, d / 2, ri + 0.075))
            q.matrix_local = tr((-w / 2, d / 2, ri + 0.080)) @ rot(s * sl, 4, "Y")
            o = bx("ak_rfp", (0, 0, 0), (L, d + 0.70, 0.10), m["ak_roof"], None, 0.0)
            o.parent, o.matrix_local = q, tr((s * L / 2, 0.003 * s, -0.03 + 0.002 * s))
            for y in (-d / 2 - 0.355, d / 2 + 0.355):
                p = bx("ak_brg", (0, 0, 0), (L, 0.04, 0.17), m["ak_trim"], None, 0.004)
                p.parent, p.matrix_local = q, tr((s * L / 2, y + 0.004 * s, -0.045))
        bx("ak_rdg", (-w / 2, d / 2, ri + 0.105), (0.17, d + 0.80, 0.055), m["ak_doord"], e, 0.01)
        c = self.ch = V3((-2.75, 2.6, 5.45))                    # the chimney, on the left slope
        bx("ak_chm", (c.x, c.y, 4.75), (0.46, 0.46, 1.50), m["ak_brick"], e, 0.0), bx("ak_chc", (c.x, c.y, 5.52), (0.56, 0.56, 0.09), m["ak_stone"], e, 0.01)
        lathe("ak_pot", [(0.09, 5.55), (0.10, 5.57), (0.085, 5.76), (0.095, 5.80), (0.070, 5.80), (0.066, 5.57)], m["ak_brick"], e, (c.x, c.y, 0), 28, False)
        # windows
        _window(e, m, -3.05, -2.05, 0.95, 2.05, 0.0), _window(e, m, -2.30, -1.30, 3.15, 4.05, 0.0, 1)
        for x, s in ((0.0, 1), (-w, -1)):                       # and one in each side
            q = H.empty("ak_sw", e)
            q.matrix_local = tr((x, 2.6, 0)) @ rot(s * G2, 4, "Z")
            _window(q, m, -0.55, 0.55, 1.0, 2.05, 0.0, 1)
        # the door, a lamp over it, the number
        _frame(e, m, dx0, dx1, 0.10, dh, -0.02, 0.10)
        self.dor = H.empty("ak_dor", e, (dx1 - 0.005, 0.02, 0.09))
        lf = H.empty("ak_dorl", self.dor)
        lf.rotation_euler.z = PI
        BC.door_(lf, m, "ak_door", dx1 - dx0 - 0.02, dh - 0.10, "ak_dleaf", 0.044), BC.knob_(dict(m, bi_brass=m["bi_brass"]), lf, dx1 - dx0 - 0.09, 0.98, 0.044)
        bx("ak_in", (-w / 2, 1.2, 1.7), (w - 0.25, 0.02, 3.2), m["ak_win"][0], e, 0.0)   # light behind the open door
        lathe("ak_lp", [(0.0001, 2.52), (0.03, 2.52), (0.13, 2.40), (0.12, 2.40), (0.028, 2.505), (0.0001, 2.505)], m["ak_doord"], e, (-0.96, -0.24, 0), 32, False)
        SA.BY_ball("ak_lpb", 0.045, m["ak_bulb"], e, 20, 14).location = (-0.96, -0.24, 2.405)
        D.tube("ak_lpa", [V3((-0.96, 0.0, 2.60)), V3((-0.96, -0.12, 2.66)), V3((-0.96, -0.24, 2.60)), V3((-0.96, -0.24, 2.51))], 0.012, m["ak_doord"], e)
        self.lamp = BZ.lamp("ak_porch", "POINT", (1.0, 0.70, 0.38), 0, 0.08)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.door_at = V3(((dx0 + dx1) / 2, 0, 0))
        self.a = 0.0
        self.set(False)

    def M(self, a):
        return tr(PIV) @ rot(a, 4, "Y")

    def at(self, p):
        """A point of the house (x from -3.6 to 0) in the world."""
        return self.M(self.a) @ V3(p)

    def set(self, on=True, a=0.0, door=0.0, lit=1.0, lamp=0.0):
        self.a = a
        self.root.matrix_world = self.M(a) if on else FAR
        self.dor.rotation_euler.z = -door
        for q in self.m["_win"]:
            q.default_value = 1.9 * lit + 0.03
        self.lamp.data.energy = lamp if on else 0.0
        self.lamp.location = self.at((-0.96, -0.30, 2.33)) if on else (0, 0, -300)


class Garden:
    """What stays where it is: grass, the path, the hole the house leaves, an old fence, poles and poplars and other people's houses, all dead straight. set(on, coin)."""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("ak_gard")
        r = np.random.default_rng(107)
        gx = np.concatenate([-np.geomspace(90, 7.2, 34), np.linspace(-7, 7, 110), np.geomspace(7.2, 90, 34)])
        gy = np.concatenate([-np.geomspace(34, 9.2, 24), np.linspace(-9, 9, 130), np.geomspace(9.2, 120, 44)])
        X, Y = np.meshgrid(gx, gy, indexing="ij")
        p = 0.9 * np.exp(-((X - np.vectorize(wayx)(Y)) / 0.52) ** 4) * (Y < 0.2) * (Y > FENCE - 1.0)
        p = np.maximum(p, 0.95 * np.exp(-((Y - (FENCE - 1.75)) / 0.95) ** 6))   # the lane beyond the fence
        SA.gridfast("ak_land", X, Y, gz(X, Y), m["ak_turf"], dict(pth=p.astype(np.float32))).parent = e
        n = 120000
        P = np.column_stack([r.uniform(-9, 11, n), r.uniform(FENCE - 6.5, 9.5, n)])
        lane = np.abs(P[:, 1] - (FENCE - 1.75)) < 0.92 + 0.18 * r.random(n)
        way = (np.abs(P[:, 0] - np.vectorize(wayx)(P[:, 1])) < 0.50 + 0.14 * r.random(n)) & (P[:, 1] < 0.1) & (P[:, 1] > FENCE - 1.2)
        hole = (P[:, 0] > PIV.x - 3.72) & (P[:, 0] < PIV.x + 0.06) & (P[:, 1] > -0.08) & (P[:, 1] < 4.9)
        P = P[~(lane | way | hole)]
        hi = 0.5 + 0.5 * np.sin(0.9 * P[:, 0] + 0.7) * np.sin(0.7 * P[:, 1] + 0.3)
        for i, (lo, up, tone) in enumerate(((0.035, 0.08, (0.130, 0.140, 0.040)), (0.04, 0.10, (0.175, 0.160, 0.050)), (0.05, 0.14, (0.215, 0.170, 0.062)))):
            DR.blades("ak_gr", m["ak_blade"], P[(hi * 2.999).astype(int) == i], r, lo, up, tone, 2.2, gz).parent = e
        bx("ak_hole", (PIV.x - 1.8, 2.4, 0.004), (3.62, 4.82, 0.016), m["ak_soil"], e, 0.0)
        me = [D.rock_mesh(random.Random(5 + i), m["ak_soil"] if i else m["ak_stone"], 0.7) for i in range(2)]
        for i in range(46):
            a = r.random()
            x, y = (PIV.x - 3.62 * r.random(), (0.02, 4.80)[i % 2] + r.uniform(-0.05, 0.05)) if a < 0.45 else (PIV.x - 3.62 + r.uniform(-0.05, 0.05), 4.8 * r.random()) if a < 0.75 else (PIV.x - 3.3 * r.random(), 4.7 * r.random())
            D.put(me[i % 2 if i % 5 == 0 else 0], x, y, 0.01, r.uniform(0.04, 0.11), r.uniform(0, 6), 0.1).parent = e
        for k, (y, z, w, d_) in enumerate(((-0.36, 0.075, 1.30, 0.60), (-0.86, 0.030, 1.42, 0.46))):    # the steps stay
            bx("ak_step", (PIV.x - 0.96, y, z), (w, d_, 0.15), m["ak_stone"], e, 0.012)
        bx("ak_dmat", (PIV.x - 0.96, -0.36, 0.160), (0.78, 0.42, 0.022), m["ak_mat"], e, 0.006)
        # the fence: posts that have given up, two rails
        self.posts = []
        rr = random.Random(12)
        xs = [-7.6 + 1.26 * i for i in range(6)] + [2.05 + 1.26 * i for i in range(7)]
        for i, x in enumerate(xs):
            t = (0.05, -0.09, 0.07, 0.12, -0.05, 0.16)[i % 6]
            q = H.empty("ak_pst", e, (x, FENCE, gz1(x, FENCE)))
            q.rotation_euler = (rr.uniform(-0.06, 0.06), t, rr.uniform(-0.2, 0.2)) if i != 5 else (0, 0.06, 0)
            lathe("ak_pstb", [(0.0001, -0.2), (0.062, -0.2), (0.060, 0.40), (0.056, 0.92), (0.050, 0.985), (0.034, 1.000), (0.0001, 1.002)], m["ak_post"], q, (0, 0, 0), 14, False)
        for grp in (xs[:6], xs[6:]):
            for n_, (a, b) in enumerate(zip(grp, grp[1:])):
                for z in (0.40, 0.76):
                    q = H.empty("ak_rl", e, ((a + b) / 2, FENCE - 0.062 - 0.034 * (n_ % 2), gz1((a + b) / 2, FENCE) + z))
                    q.rotation_euler = (0, rr.uniform(-0.055, 0.055), 0)
                    bx("ak_rail", (0, 0, 0), (b - a + 0.16, 0.030, 0.095), m["ak_fence"], q, 0.006)
        # the straight world behind: poles, poplars, houses
        for i in range(5):
            x, y = -15.0 + 8.2 * i, 13.5 + 0.8 * i
            z = gz1(x, y)
            lathe("ak_pole", [(0.0001, -0.2), (0.11, -0.2), (0.085, 6.6), (0.0001, 6.62)], m["ak_post"], e, (x, y, z), 16, False), bx("ak_arm", (x, y - 0.09, z + 6.15), (1.3, 0.09, 0.10), m["ak_post"], e, 0.0)
        rng = random.Random(8)
        pop = [MA.bush(rng, dict(leaf=m[k]), 5200, (0.62, 0.62, 3.1)) for k in ("ak_leaf", "ak_leaf2")]
        for i, (x, y, s) in enumerate(((-9.5, 10.5, 1.0), (-7.6, 11.2, 1.15), (-11.6, 11.5, 0.92), (7.4, 12.0, 1.1), (9.4, 11.0, 0.95), (11.6, 12.4, 1.2), (-20, 24, 1.5), (4.4, 25, 1.4), (17, 24, 1.5))):
            o = D.put(pop[i % 2], x, y, gz1(x, y) + 3.2 * s, s, rng.uniform(0, 6), 0.0)
            o.parent = e
            lathe("ak_trk", [(0.0001, -0.2), (0.10, -0.2), (0.07, 1.8), (0.0001, 1.8)], m["ak_post"], e, (x, y, gz1(x, y)), 12, False)
        for i, (x, y, a, s, lit) in enumerate(((-13.5, 18.0, 0.10, 1.0, (1, 0, 1)), (-2.5, 27.0, 0.0, 1.05, (0, 1, 0)), (11.5, 19.0, -0.12, 1.0, (1, 1, 0)), (20.5, 26.0, -0.1, 1.1, (0, 0, 1)), (-24.0, 27.0, 0.1, 1.1, (1, 0, 0)))):
            DR.cottage(dict(m, dr_hwall=m["ak_hw%d" % (i % 2)], dr_hroof=m["ak_hr"], dr_win=m["ak_win"][1], dr_dark=m["ak_dark"]), e, x, y, gz1(x, y) - 0.05, a, s, lit)
        self.coin = coin(m)
        self.coin.parent = e
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True, coin=False):
        self.e.location = (0, 0, 0) if on else (0, 0, -300)
        self.coin.matrix_basis = (tr(COIN + V3((0, 0, gz1(-1.30, FENCE)))) @ rot(0.06, 4, "Y") @ rot(0.5, 4, "Z") if on else tr((0, 0, -300))) if coin else tr((0, 0, -600))


def coin(m, r=0.0165):
    """A copper coin somebody has bent: nothing on it but a rim and a small house."""
    e = H.empty("ak_coin")
    rows = []
    for z, q in ((-0.0011, 0.0), (-0.0011, 0.80), (-0.0016, 0.88), (-0.0016, 0.985), (0.0, 1.0), (0.0016, 0.985), (0.0016, 0.88), (0.0011, 0.80), (0.0011, 0.0)):
        L = []
        for j in range(72):
            a = 2 * PI * j / 72
            x, y = r * max(q, 1e-4) * C(a), r * max(q, 1e-4) * S(a)
            L.append((x, y, z + 0.0062 * (abs(x + 0.2 * y) / r) ** 1.6))
        rows.append(L)
    D.loft("ak_coinb", rows, m["ak_copper"], e, cap=False)
    return e


# ---------------------------------------------------------------- indoors
def _hung(m, i, w, h):
    """A picture on a nail: the nail is the origin, the picture hangs below it and looks to -Y. Sea, hill, or a street: things with a level line in them."""
    e = H.empty("ak_hung")
    z = -0.09 - h / 2
    for s in (-1, 1):
        bx("ak_pf", (s * (w / 2 - 0.016), -0.012, z), (0.032, 0.024, h), m["ak_woodz"], e, 0.003), bx("ak_pf", (0, -0.0122, z + s * (h / 2 - 0.016)), (w - 0.05, 0.0238, 0.032), m["ak_wood"], e, 0.003)
    x0, z0 = w / 2 - 0.03, h / 2 - 0.03
    bx("ak_pc", (0, -0.006, z + z0 / 2), (2 * x0, 0.006, z0), m[f"ak_pic{i}0"], e, 0.0), bx("ak_pc", (0, -0.0061, z - z0 / 2), (2 * x0, 0.006, z0), m[f"ak_pic{i}1"], e, 0.0)
    if i == 0:                                                  # a boat
        D.loft("ak_pb", [[(-0.045, -0.0095, z + 0.012), (0.045, -0.0095, z + 0.012), (0.030, -0.0095, z - 0.008), (-0.032, -0.0095, z - 0.008)], [(-0.045, -0.011, z + 0.012), (0.045, -0.011, z + 0.012), (0.030, -0.011, z - 0.008), (-0.032, -0.011, z - 0.008)]], m["ak_pic12"], e, cap=True)
        D.loft("ak_pb", [[(0.004, -0.0095, z + 0.014), (0.004, -0.0095, z + 0.085), (0.044, -0.0095, z + 0.018)], [(0.004, -0.011, z + 0.014), (0.004, -0.011, z + 0.085), (0.044, -0.011, z + 0.018)]], m["ak_pic02"], e, cap=True)
    else:                                                       # a house and a tree
        bx("ak_pb", (-0.03, -0.0095, z + 0.022), (0.060, 0.003, 0.046), m[f"ak_pic{i}2"], e, 0.0), bx("ak_pb", (0.045, -0.0095, z + 0.030), (0.010, 0.003, 0.060), m["ak_pic22"], e, 0.0)
    D.tube("ak_pw", [V3((-w * 0.30, -0.010, z + h / 2)), V3((0, -0.010, 0.0)), V3((w * 0.30, -0.010, z + h / 2))], 0.0012, m["bz_iron"], e)
    SA.BY_ball("ak_nail", 0.006, m["bi_brass"], e, 12, 8).location = (0, -0.012, 0)
    return e


class Pendant:
    """A lamp on a cord. at(hook, down): it hangs wherever down is."""

    def __init__(self, m, L=0.95, r=0.19):
        self.L, self.m = L, m
        e = self.e = H.empty("ak_pend")
        D.tube("ak_cord", [V3((0, 0, 0)), V3((0, 0, -L))], 0.0045, m["ak_levele"], e)
        lathe("ak_shd", [(0.030, -L + 0.02), (0.034, -L), (r * 0.62, -L - 0.055), (r, -L - 0.155), (r - 0.006, -L - 0.156), (r * 0.60, -L - 0.062), (0.026, -L - 0.010)], m["ak_door"], e, (0, 0, 0), 48, False)
        o = SA.BY_ball("ak_blb", 0.042, m["ak_bulb"], e, 24, 16)
        o.location, o.visible_shadow = (0, 0, -L - 0.10), False
        self.lamp = BZ.lamp("ak_pl", "POINT", (1.0, 0.70, 0.40), 0, 0.09)
        self.set()

    def set(self, hook=None, sway=0.0, e=0.0):
        if hook is None:
            self.e.matrix_world, self.lamp.data.energy, self.lamp.location = FAR, 0.0, (0, 0, -300)
            return
        M = tr(hook) @ rot(sway, 4, "Y")
        self.e.matrix_world = M
        self.lamp.location, self.lamp.data.energy = M @ V3((0, 0, -self.L - 0.17)), e


class _Tips:
    """A room that can lean over its lower right corner. M(a): the room's own frame (x from -w to w, y into the depth, z up) in the world."""

    def M(self, a):
        return tr((self.X + self.w, 0, 0)) @ rot(a, 4, "Y") @ tr((-self.w, 0, 0))

    def at(self, p):
        return self.M(self.a) @ V3(p)

    def shell(self, m, d, h, y0=-0.4):
        e, w = self.e, self.w
        Q.plane("ak_fl", -w, w, y0, d, 0.0, m["ak_floor"], 2, 2, e)
        o = Q.plane("ak_ce", -w, w, y0, d, 0.0, m["ak_ceil"], 2, 2, e)
        o.location.z = h
        for s in (-1, 1):                                       # side walls: their stripes stand up
            o = K_sheet("ak_wl", lambda u, v, s=s: (np.full_like(u, s * w), y0 + (d - y0) * u, h * v), 4, 4, m["ak_papy"], e)
            bx("ak_sk", (s * (w - 0.011), (y0 + d) / 2, 0.070), (0.022, d - y0, 0.14), m["ak_trim"], e, 0.004), bx("ak_dr", (s * (w - 0.009), (y0 + d) / 2, 0.94), (0.018, d - y0, 0.05), m["ak_trim"], e, 0.004)
            bx("ak_cr", (s * (w - 0.025), (y0 + d) / 2, h - 0.03), (0.05, d - y0, 0.06), m["ak_trim"], e, 0.006)


def K_sheet(name, f, nx, ny, m, par):
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny), indexing="ij")
    X, Y, Z = f(u, v)
    o = SA.gridfast(name, X, Y, Z, m, {})
    o.parent = par
    return o


class Hall(_Tips):
    """Our hall. set(on, a, door (radians), lamp, sway)"""

    def __init__(self, m):
        self.m, self.X, self.w, self.a = m, HX, HW, 0.0
        e = self.e = H.empty("ak_hall")
        w, d, h = HW, HD, HH
        self.shell(m, d, h, -1.2)
        x0, x1, dh = -0.10, 0.82, 2.05                          # the front door, seen from inside
        for a, b, c_, q in ((-w, x0, 0, h), (x1, w, 0, h), (x0, x1, dh, h)):
            K_sheet("ak_wb", lambda u, v, a=a, b=b, c_=c_, q=q: (a + (b - a) * u, np.full_like(u, d), c_ + (q - c_) * v), 4, 4, m["ak_papx"], e)
        _frame(e, m, x0, x1, 0.0, dh, d - 0.012, 0.09)
        bx("ak_sk", ((-w + x0 - 0.09) / 2, d - 0.011, 0.070), (x0 - 0.09 + w, 0.022, 0.14), m["ak_trim"], e, 0.004)
        self.dor = H.empty("ak_hdor", e, (x1 - 0.004, d + 0.03, 0.006))
        lf = H.empty("ak_hdorl", self.dor)
        lf.rotation_euler.z = PI
        BC.door_(lf, m, "ak_door", x1 - x0 - 0.01, dh - 0.012, "ak_hleaf", 0.044), BC.knob_(m, lf, x1 - x0 - 0.09, 0.98, 0.044)
        o = K_sheet("ak_wback", lambda u, v: (w - 2 * w * u, np.full_like(u, -1.2), h * v), 4, 4, m["ak_papx"], e)      # the wall behind us
        bx("ak_sk", (0, -1.189, 0.070), (2 * w, 0.022, 0.14), m["ak_trim"], e, 0.004), bx("ak_dr", (0, -1.191, 0.94), (2 * w, 0.018, 0.05), m["ak_trim"], e, 0.004)
        for k, x, pw, ph in ((1, -0.42, 0.36, 0.44), (0, 0.38, 0.44, 0.34)):
            q = _hung(m, k, pw, ph)
            q.parent, q.matrix_local = e, tr((x, -1.196, 1.95)) @ rot(PI, 4, "Z")
        # a rug, pictures along both walls, a small table, the coat rack
        self.rug = bx("ak_run", (0.02, 2.9, 0.006), (0.86, 4.9, 0.012), m["ak_rug"], e, 0.004)
        self.pics = []
        for i, (s, y, z, k, pw, ph) in enumerate(((-1, 1.55, 1.92, 0, 0.44, 0.34), (-1, 2.75, 1.98, 1, 0.36, 0.44), (-1, 3.95, 1.92, 2, 0.44, 0.34), (1, 1.85, 1.94, 2, 0.36, 0.44), (1, 3.10, 1.94, 0, 0.44, 0.34), (1, 4.45, 1.96, 1, 0.36, 0.36))):
            q = _hung(m, k, pw, ph)
            q.parent = e
            self.pics.append((q, tr((s * (w - 0.004), y, z)) @ rot(s * G2, 4, "Z")))
        t = H.empty("ak_tb", e, (-0.80, 4.30, 0))
        bx("ak_tt", (0, 0, 0.74), (0.34, 0.66, 0.035), m["ak_wood"], t, 0.006)
        for x in (-0.13, 0.13):
            for y in (-0.28, 0.28):
                bx("ak_tl", (x, y, 0.36), (0.040, 0.040, 0.73), m["ak_woodz"], t, 0.004)
        r = self.rack = H.empty("ak_rack", e, (-0.52, 5.70, 0))
        lathe("ak_rk", [(0.0001, 1.92), (0.022, 1.90), (0.026, 1.86), (0.018, 1.82), (0.018, 0.10), (0.030, 0.06), (0.0001, 0.06)], m["ak_woodz"], r, (0, 0, 0), 24, False)
        for i in range(4):
            a = G2 * i + 0.5
            D.tube("ak_rkf", [V3((0.012 * C(a), 0.012 * S(a), 0.14)), V3((0.14 * C(a), 0.14 * S(a), 0.10)), V3((0.23 * C(a), 0.23 * S(a), 0.012))], 0.014, m["ak_woodz"], r)
            D.tube("ak_rkh", [V3((0.012 * C(a), 0.012 * S(a), 1.72)), V3((0.09 * C(a), 0.09 * S(a), 1.70)), V3((0.14 * C(a), 0.14 * S(a), 1.79))], 0.009, m["ak_woodz"], r)
        for a, k, L, wd in ((0.5 + PI, "ak_must", 0.62, 0.15), (0.5 + 1.5 * PI, "ak_teal", 0.86, 0.17)):      # two of our coats
            c = V3((0.13 * C(a), 0.13 * S(a), 0))
            rows = []
            for i in range(22):
                u = i / 21
                q = 0.030 + wd * min(1.0, 2.6 * u) * (0.75 + 0.25 * u)
                rows.append([(c.x * (1 + 0.5 * u) + q * C(b) * (1 + 0.10 * S(5 * b + 2 * u)), c.y * (1 + 0.5 * u) + 0.62 * q * S(b) * (1 + 0.10 * S(5 * b)), 1.74 - L * u) for b in [2 * PI * j / 40 for j in range(40)]])
            D.loft("ak_coat", rows, m[k], r, cap=True)
        self.lampo = Pendant(m)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True, a=0.0, door=0.0, lamp=30.0, sway=0.0, pics=0.0, hook=(0.0, 2.35, HH)):
        """pics: how crooked the pictures hang, on top of what gravity does to them."""
        self.a = a
        self.e.matrix_world = self.M(a) if on else FAR
        self.dor.rotation_euler.z = -door
        for i, (q, M) in enumerate(self.pics):
            q.matrix_basis = M @ rot(pics * (1, -0.7, 0.8, -0.9, 0.6, -1)[i], 4, "Y")
        self.lampo.set(self.at(hook) if on else None, sway, lamp)


class Dining(_Tips):
    """Where we eat. set(on, a, lamp, sway, pics, up: the furniture stands on the wall that is the floor now)"""

    def __init__(self, m):
        self.m, self.X, self.w, self.a = m, DX, DW, 0.0
        e = self.e = H.empty("ak_din")
        w, d, h = DW, DD, DH
        self.shell(m, d, h, -1.6)
        wx0, wx1, wz0, wz1 = -1.38, -0.42, 0.98, 2.02
        for a, b, c_, q in ((-w, wx0, 0, h), (wx1, w, 0, h), (wx0, wx1, 0, wz0), (wx0, wx1, wz1, h)):
            K_sheet("ak_wb", lambda u, v, a=a, b=b, c_=c_, q=q: (a + (b - a) * u, np.full_like(u, d), c_ + (q - c_) * v), 4, 4, m["ak_papx"], e)
        _frame(e, m, wx0, wx1, wz0, wz1, d - 0.012, 0.075)
        bx("ak_mu", ((wx0 + wx1) / 2, d + 0.01, (wz0 + wz1) / 2), (0.03, 0.03, wz1 - wz0), m["ak_trim"], e, 0.0), bx("ak_mu", ((wx0 + wx1) / 2, d + 0.0105, (wz0 + wz1) / 2), (wx1 - wx0, 0.03, 0.03), m["ak_trim"], e, 0.0)
        bx("ak_dr", (0.0 + (wx1 + w) / 2, d - 0.009, 0.94), (w - wx1 - 0.075, 0.018, 0.05), m["ak_trim"], e, 0.004), bx("ak_dr", ((wx0 - 0.075 - w) / 2, d - 0.009, 0.94), (wx0 - 0.075 + w, 0.018, 0.05), m["ak_trim"], e, 0.004)
        bx("ak_sk", (0, d - 0.011, 0.070), (2 * w, 0.022, 0.14), m["ak_trim"], e, 0.004)
        self.sky = bx("ak_dsky", ((wx0 + wx1) / 2, d + 0.35, 1.5), (2.2, 0.02, 2.0), V.emit("ak_dsk", (0.72, 0.82, 0.86), 1.0)[0], e, 0.0)
        self.sky.visible_shadow = False
        self.pics = []
        for i, (x, z, k, pw, ph) in enumerate(((0.06, 1.98, 0, 0.44, 0.34), (0.66, 2.04, 1, 0.36, 0.44), (1.26, 1.98, 2, 0.44, 0.34))):
            q = _hung(m, k, pw, ph)
            q.parent = e
            self.pics.append((q, tr((x, d - 0.004, z))))
        # the table and everything on it: one piece, so that it can stand elsewhere
        f = self.f = H.empty("ak_furn", e)
        bx("ak_top", (0, 0, 0.735), (1.60, 0.84, 0.040), m["ak_wood"], f, 0.008)
        for x in (-0.70, 0.70):
            for y in (-0.34, 0.34):
                bx("ak_leg", (x, y, 0.355), (0.062, 0.062, 0.71), m["ak_woodz"], f, 0.006)
        for x in (-0.70, 0.70):
            bx("ak_apr", (x, 0, 0.665), (0.030, 0.64, 0.09), m["ak_wood"], f, 0.0)
        for y in (-0.34, 0.34):
            bx("ak_apr", (0, y, 0.6655), (1.36, 0.030, 0.09), m["ak_wood"], f, 0.0)
        self.wat = []
        for i, (x, y) in enumerate(((-0.52, 0.0), (0.05, 0.14), (0.52, 0.0))):
            lathe("ak_plt", [(0.0001, 0.0), (0.070, 0.0), (0.085, 0.006), (0.122, 0.016), (0.124, 0.019), (0.086, 0.011), (0.0001, 0.006)], m["ak_plate"], f, (x, y, 0.756), 56, False), lathe("ak_plr", [(0.1045, 0.01335), (0.1120, 0.0155), (0.1121, 0.0161), (0.1044, 0.0140)], m["ak_plater"], f, (x, y, 0.756), 56, False)
        self.chairs = []
        for x, y, a in ((-0.98, 0.0, G2), (0.05, 0.60, 0.0), (0.98, 0.0, -G2)):
            n0 = {o.name for o in bpy.data.objects}
            BS_.chair(dict(m), f, (x, y, 0), a, 0.98)
            self.chairs.append([o for o in bpy.data.objects if o.name not in n0])
        self.lampo = Pendant(m, 0.72)
        self.peas = RI.Swarm("ak_peas", _pea(m), 40)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True, a=0.0, lamp=30.0, sway=0.0, pics=0.0, up=False, at=(-0.05, 1.75), hook=(0.0, 1.75, DH)):
        self.a = a
        self.e.matrix_world = self.M(a) if on else FAR
        for i, (q, M) in enumerate(self.pics):
            q.matrix_basis = M @ rot(pics * (1, -0.75, 0.85)[i], 4, "Y")
        self.F = tr((self.X + self.w + 1.30, at[1], 0)) if up else self.M(a) @ tr((at[0], at[1], 0))
        self.f.matrix_basis = self.M(a).inverted() @ self.F
        self.lampo.set(self.at(hook) if on else None, sway, lamp)

    def peaset(self, L=()):
        self.peas.set([tr(p) for p in L])


def _pea(m):
    me = bpy.data.meshes.new("ak_pea")
    import bmesh
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=3, radius=0.0062)
    b.to_mesh(me)
    b.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(m["ak_pea"])
    return me


def level(m, L=0.42):
    """Dad's level: it lies along X, its top is z 0.03. Returns it and its bubble (move that along x)."""
    e = H.empty("ak_lev")
    o = RI.plate("ak_levb", [(-L / 2, -0.030), (L / 2, -0.030), (L / 2, 0.030), (0.040, 0.030), (0.034, 0.006), (-0.034, 0.006), (-0.040, 0.030), (-L / 2, 0.030)], 0.026, m["ak_level"], [], 0.0015)
    o.parent = e
    for s in (-1, 1):
        bx("ak_leve", (s * (L / 2 + 0.004), 0, 0), (0.010, 0.029, 0.062), m["ak_levele"], e, 0.002)
        bx("ak_levh", (s * 0.120, 0, 0.0), (0.095, 0.0268, 0.026), m["ak_levele"], e, 0.008)
    o = lathe("ak_via", [(0.0001, -0.0335), (0.0100, -0.0330), (0.0105, -0.020), (0.0112, 0.0), (0.0105, 0.020), (0.0100, 0.0330), (0.0001, 0.0335)], m["ak_vial"], e, (0, 0, 0), 32, False)
    o.matrix_local = tr((0, 0, 0.0175)) @ rot(G2, 4, "Y")
    for x in (-0.0095, 0.0095):
        o = lathe("ak_vil", [(0.01125, -0.0005), (0.0116, -0.0005), (0.0116, 0.0005), (0.01125, 0.0005)], m["ak_levele"], e, (0, 0, 0), 32, False)
        o.matrix_local = tr((x, 0, 0.0175)) @ rot(G2, 4, "Y")
    q = SA.BY_ball("ak_bub", 0.0070, m["ak_bub"], e, 24, 16)
    q.scale, q.location = (1.05, 0.72, 0.62), (0, -0.0055, 0.0240)
    return e, q


# ---------------------------------------------------------------- people
def _long(p, m, key, dark, z1=1.335, z0=0.17):
    """A long narrow overcoat, buttoned all the way up: it stands round him like a tube."""
    a = np.linspace(-G2 + 0.02, 1.5 * PI - 0.02, 96)
    prof = ((z0, 0.197, 0.184), (0.40, 0.194, 0.182), (0.60, 0.192, 0.180), (0.74, 0.186, 0.168), (0.95, 0.178, 0.150), (1.05, 0.178, 0.148), (1.16, 0.186, 0.146))
    zz = np.linspace(z0, 1.16, 30)
    wd, dp = np.interp(zz, [q[0] for q in prof], [q[1] for q in prof]), np.interp(zz, [q[0] for q in prof], [q[2] for q in prof])
    rows = [[(w * C(q), d * S(q) + 0.002, z) for q in a] for z, w, d in zip(zz, wd, dp)]
    o = D.loft("ak_ct", rows, m[key], p.g.root, cap=False, closed=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.008
    v = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", v)
    p.g._tail, p.g._base = o, v.reshape(-1, 96, 3).astype(float)    # belle.Gent.tail() lets it give way to his legs
    p.btn = []
    for i in range(2, 7):
        q = lathe("ak_ctb", [(0.0001, 0.006), (0.008, 0.005), (0.0105, 0.0), (0.0001, 0.0)], m["ak_btn"], p.g.root, (0, 0, 0), 20, False)
        z = 1.22 - 0.125 * i
        q.matrix_local = tr((0.0, -float(np.interp(z, zz, dp)) - 0.006 - 0.010 * max(0, (z - 1.0) / 0.2), z)) @ rot(G2, 4, "X")
        p.btn.append((q, z, int(np.argmin(np.abs(zz - z)))))
    lathe("ak_col", [(0.062, 1.300), (0.082, 1.302), (0.086, 1.330), (0.080, 1.372), (0.072, 1.374), (0.066, 1.330)], m[dark], p.g.root, (0, 0.004, 0), 48, False)


class Him:
    """The crooked man. set(x, y, turn, a (his angle in the world), z, hat (True, or a matrix), hands (functions of his frame), **face)."""

    def __init__(self, m):
        p = self.p = BA.man(m, "crk", 1.13, (0.560, 0.380, 0.290), "ak_plum", "ak_plumd", "bz_hair", "deacon", (((0.044, -0.056, -0.034), (-0.0030, 0.0020, 0.0), 0.030), ((-0.044, -0.056, -0.034), (0.0030, 0.0020, 0.0), 0.030), ((0.0, -0.090, -0.085), (0.0, -0.004, -0.010), 0.026)), 107)
        BA.nohat(p), TG.manhair(p, m, "bz_hair", 9, 1)
        _long(p, m, "ak_plum", "ak_plumd")
        for s in (-1, 1):                                       # a thin moustache with waxed ends
            L = []
            for k in range(26):
                d0, P = 0.0010 * k - 0.012, []
                for u in np.linspace(0, 1, 12):
                    x = 0.004 + 0.046 * u
                    z = -0.0405 + d0 * 0.32 * (1 - u) ** 1.2 - 0.009 * S(PI * u * 0.8) + 0.024 * max(0, u - 0.62) ** 1.2 / 0.38
                    hit = p.h.tree.ray_cast(V3((s * min(x, 0.036), -0.4, z if x < 0.036 else -0.050)), V3((0, 1, 0)))[0]
                    P.append((s * x, (hit.y if hit is not None else -0.095) - 0.0030 - 0.010 * max(0, u - 0.6), z))
                L.append(P)
            RU.strands("ak_mst", np.array(L), np.full(len(L), 0.0009), m["ak_moust"], p.h.head, 0.35)
        # a flat straw hat: two circles and a ribbon
        h = p.hat
        lathe("ak_brim", [(0.080, 0.050), (0.158, 0.049), (0.161, 0.052), (0.158, 0.056), (0.080, 0.057)], m["ak_straw"], h, (0, 0.012, 0), 72, False)
        lathe("ak_crown", [(0.1010, 0.052), (0.1015, 0.134), (0.0985, 0.140), (0.0001, 0.141)], m["ak_straw"], h, (0, 0.012, 0), 72, False)
        lathe("ak_band", [(0.1022, 0.0565), (0.1034, 0.0580), (0.1036, 0.0950), (0.1022, 0.0965)], m["ak_plumd"], h, (0, 0.012, 0), 72, False)
        self.k, self.g, self.h = p.k, p.g, p.h
        self.hide()

    def frame(self, x, y, turn, a, z=0.0):
        """He stands on the outer edge of one shoe, and it does not bother him."""
        s = 0.135 * self.k if a >= 0 else -0.135 * self.k
        return tr((x, y, z)) @ rot(a, 4, "Y") @ tr((-s, 0, 0)) @ rot(turn, 4, "Z")

    def set(self, x, y, turn=0.0, a=HIS, z=0.0, hat=True, hands=None, step=None, hint=(0.75, 0.35, -0.55), M=None, lean=0.0, **face):
        M = self.frame(x, y, turn, a, z) if M is None else M
        self.M = M @ Matrix.Scale(self.k, 4)
        f = dict(lids=1.0, smile=0.25, jaw=0.0, gaze=(0.0, 0.0))
        f.update(face)
        ft = ((-0.070, 0.01, 0, 0), (0.070, -0.02, 0, 0))
        if step is not None:
            ph = step / 0.42 * PI
            ft = tuple((s * 0.066, -0.115 * C(ph + (s > 0) * PI), 0.035 * max(0.0, S(ph + (s > 0) * PI)), 0.0) for s in (-1, 1))
        hs = hands(self.M) if hands else (None, None)
        self.p.pose(M, f, None if hat is False else hat, hands=hs, hint=hint, feet=ft, lean=lean)
        BL.Gent.tail(self.g)
        v = np.empty(len(self.g._tail.data.vertices) * 3, np.float32)
        self.g._tail.data.vertices.foreach_get("co", v)
        v = v.reshape(-1, 96, 3)
        for q, z, i in self.p.btn:                              # the buttons go along
            q.location.y = min(v[i, 0, 1], v[i, 95, 1]) - 0.006
        for i, h in enumerate(self.g.hands):
            if hs[i] is None:
                h.set((0.25, 0.28, 0.32, 0.38), 0.25)

    def hide(self):
        self.p.hide()

    def objs(self):
        return self.p.objs()


def me_(m, k=0.84):
    """Me: nine, short curls, a mustard jumper, and glasses that never sit straight."""
    p = SK._kid(m, "akm", k, "2", "bz_hair2", "boy", "ak_must", curls=True, jean="ak_navy")
    VI._dress(p, m, "ak_must", SK.JUMP, "ak_mustd", 0.0, 0.0, 1.03)
    n0 = {o.name for o in bpy.data.objects}
    GN._glasses(m, p.h.head)
    for nm in [o.name for o in bpy.data.objects if o.name not in n0 and o.name.startswith("gn_glarm")]:
        bpy.data.objects.remove(bpy.data.objects[nm])           # his head is narrow: shorter temples, close to the skin, up to the ears
    for s in (-1, 1):
        D.tube("gn_glarm", [V3((s * 0.057, -0.100, 0.007)), V3((s * 0.082, -0.074, 0.009)), V3((s * 0.0825, -0.012, 0.008))], 0.0014, m["bz_iron"], p.h.head)
    e = p.gl = H.empty("akm_gl", p.h.head)
    for nm in [o.name for o in bpy.data.objects if o.name not in n0 and o.name != e.name]:
        o = bpy.data.objects[nm]
        M = o.matrix_basis.copy()
        o.parent, o.matrix_basis = e, M
    GK.cuffs(p, m, "ak_mustd")
    SK.benchlegs(p, m, "ak_navy")
    return p


def dad_(m):
    """Dad: flannel shirt, short beard; he owns a level."""
    p = BA.man(m, "akd", 1.02, (0.235, 0.130, 0.082), "ak_flan", "ak_cord", "bz_hair2", "deacon", (((0.044, -0.056, -0.034), (0.0050, -0.0030, 0.0010), 0.030), ((-0.044, -0.056, -0.034), (-0.0050, -0.0030, 0.0010), 0.030), ((0.0, -0.105, -0.020), (0.0, -0.004, 0.0), 0.022)), 33)
    BA.nohat(p), TG.manhair(p, m, "bz_hair2", 5, 1)
    return p


def mom_(m):
    p = TG._mama(dict(m, ti_sk=m["bz_sk2"], ti_hd=m["bz_hd2"], ti_nl=m["bz_nl2"]), "ak_teal", "bz_hair2")
    return p


def cat_(m):
    """His cat: grey, with a ribbon."""
    old = NA.GING, NA.STRI
    NA.GING, NA.STRI = np.array((0.230, 0.235, 0.250)), np.array((0.090, 0.094, 0.108))
    c = NA.Cat(m, "akc")
    NA.GING, NA.STRI = old
    c.bow = H.empty("akc_bow")
    lathe("akc_rb", [(0.0345, -0.006), (0.0365, -0.005), (0.0365, 0.005), (0.0345, 0.006)], m["ak_plum"], c.bow, (0, 0, 0), 40, False)
    for s in (-1, 1):
        o = SA.BY_ball("akc_bw", 0.016, m["ak_plum"], c.bow, 20, 14)
        o.scale, o.location = (1.0, 0.38, 0.62), (s * 0.015, -0.041, 0)
    return c


def mouse_(m):
    """His mouse. Stand it anywhere, it leans as he does."""
    n, g = D.mat, Q.gloss
    q = dict(m)
    q["ra_fur"], q["ra_skin"] = GN.furmat("ra_fur", 0.35), g(n("ra_skin", (0.560, 0.260, 0.215), 0.45, (0.480, 0.205, 0.165), 60, 0.06), 0.42, 0.4)
    q["ra_eye"], q["ra_mouth"] = g(n("ra_eye", (0.006, 0.005, 0.006), 0.05), 0.04, 0.8), n("ra_mouth", (0.120, 0.030, 0.030), 0.6)
    q["ra_t2"] = g(n("ra_t2", (0.800, 0.745, 0.620), 0.30), 0.26, 0.5)
    q["ra_paper"], q["ra_brass"], q["ra_v0"] = n("ra_paper", (0.760, 0.730, 0.660), 0.7), m["ak_btn"], m["ak_plum"]      # a waistcoat like his coat
    return RI.Mouse(q, "akmo", 0)


def jacket(m):
    """My yellow jacket, hanging from its loop: the loop is the origin."""
    e = H.empty("ak_jack")
    rows = []
    for i in range(30):
        u = i / 29
        w = 0.012 + 0.150 * min(1.0, 3.2 * u) ** 0.7 * (0.80 + 0.20 * u)
        rows.append([(w * C(b) * (1 + 0.07 * S(5 * b + 2 * u)), 0.42 * w * S(b) * (1 + 0.12 * S(5 * b)), -0.012 - 0.56 * u) for b in [2 * PI * j / 56 for j in range(56)]])
    D.loft("ak_jk", rows, m["ak_must"], e, cap=True)
    for s in (-1, 1):                                           # the sleeves hang beside it
        P = [V3((s * 0.095, 0.0, -0.075)), V3((s * 0.165, -0.010, -0.160)), V3((s * 0.182, -0.020, -0.300)), V3((s * 0.176, -0.028, -0.440))]
        D.tube("ak_jks", P, 0.043, m["ak_must"], e)
        lathe("ak_jkc", [(0.030, -0.030), (0.047, -0.028), (0.048, 0.010), (0.030, 0.012)], m["ak_mustd"], e, tuple(P[-1]), 28, False)
    D.tube("ak_jkl", [V3((-0.018, 0, -0.016)), V3((0, 0, 0.012)), V3((0.018, 0, -0.016))], 0.0022, m["ak_mustd"], e)
    for i in range(4):
        o = SA.BY_ball("ak_jkb", 0.0095, m["ak_btn"], e, 16, 10)
        o.location, o.scale = (0.0, -0.068, -0.15 - 0.11 * i), (1, 0.45, 1)
    return e


def sleeve(m, name, s, him=False):
    """My arm from my side; him: his."""
    import wadi as WD
    k = "ak_plum" if him else "ak_must"
    if not him and "ak_hd" not in m:                            # so near, and in the sun, the hand of a brown boy has to be darker than his face to look the same
        a = (0.205, 0.108, 0.064)
        m["ak_hd"], m["ak_nl"] = RU.skin("ak_hd", a, tuple(q * 0.86 for q in a), (a[0], a[1] * 0.62, a[2] * 0.60), tuple(q * 0.42 for q in a), 0.03), D.mat("ak_nl", (0.310, 0.180, 0.130), 0.35)
    return WD.Sleeve(name, dict(m, boyskin=m["bz_hd" if him else "ak_hd"], nnail=m["bz_nl" if him else "ak_nl"], pyj=m[k], pyja=m[k], band_=m[k + "d"]), s)

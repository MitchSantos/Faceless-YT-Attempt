"""EP94: an A-frame cabin in the snow, some time in the seventies. One room up to the ridge, a loft with two beds over the back half of it, a telephone on the post under the loft.
The house stands at x = 0: the big front window and the door are at y = FY, the loft lies over y < LY, the closet behind the loft's back wall. Metres.
Yellow belongs to the real children: the two telephones, the cord, their pyjamas. Grey belongs to the two in their beds."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import bazyl as BA
import belle as BL
import bengal as B
import birch as BI
import biscuit as BC
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import gott as GT
import gumnut as GN
import hag as H
import marche as MC
import ruban as RU
import salar as SA
import skogs as SK
import station as Q
import umi as U
import varde as VD
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
W, AP, FY, BY = 4.0, 7.0, 4.6, -4.6                             # half the width at the floor, the ridge, the front, the back
LZ, LY, PY = 2.60, -0.90, -3.75                                 # the loft: its floor, its edge, the wall with the closet behind it
SLOPE = math.hypot(W, AP)
SKY, SKZ = (-3.15, -2.20), (3.20, 4.25)                         # the window in the left roof (x < 0), over the first bed
DOORX, DOORH = (1.42, 2.36), 2.06                               # the front door
STX, STY, STN = 1.12, 2.35, 13                                  # the stairs: middle, foot, how many rises
RUN, RISE = (STY - LY) / STN, LZ / STN
BEDX, FOOT, BL_ = (-1.45, -0.25), -1.72, 1.96                   # the two beds: middle, foot end (heads against the back wall)
CLOX, CLOH = (0.74, 1.46), 1.72                                 # the closet door
POST = V3((-0.86, LY - 0.02, 1.42))                             # the telephone on its board, middle
GZ = -0.10                                                      # the snow outside


def roofx(z):
    return W * (1 - z / AP)


def up_(s, z, y=0.0, out=0.0):
    """A point on the inside of the roof at height z (out: metres outward through the roof), s = -1 the left side."""
    n = V3((s * AP / SLOPE, 0, W / SLOPE))
    return V3((s * roofx(z), y, z)) + n * out


# ---------------------------------------------------------------- materials
def mats():
    m = BC.mats()
    n, g = D.mat, Q.gloss
    for i, (a, b) in enumerate((((0.430, 0.225, 0.092), (0.230, 0.105, 0.038)), ((0.370, 0.185, 0.074), (0.190, 0.085, 0.031)), ((0.490, 0.270, 0.118), (0.275, 0.130, 0.050)))):
        m[f"af_p{i}"] = g(U._wood(f"af_p{i}", a, b, "y", 2.6, 0.16), 0.46, 0.35)
        m[f"af_q{i}"] = g(U._wood(f"af_q{i}", a, b, "x", 2.6, 0.16), 0.46, 0.35)
    m["af_beam"], m["af_beamz"] = U._wood("af_beam", (0.090, 0.040, 0.016), (0.036, 0.015, 0.006), "y", 3.0, 0.3), U._wood("af_beamz", (0.090, 0.040, 0.016), (0.036, 0.015, 0.006), "z", 3.0, 0.3)
    m["af_floor"] = BC.boards("af_floor", (0.270, 0.130, 0.052), (0.125, 0.056, 0.021), 0.150)
    m["af_loft"] = BC.boards("af_loft", (0.330, 0.165, 0.066), (0.165, 0.074, 0.027), 0.150)
    m["af_snow"] = BI.air(n("af_snow", (0.560, 0.620, 0.720), 0.8, (0.470, 0.530, 0.640), 0.9, 0.35), 0.0050, 0.9)
    m["af_sill"] = n("af_sill", (0.580, 0.640, 0.740), 0.8, (0.500, 0.560, 0.670), 6.0, 0.25)
    m["af_print"] = n("af_print", (0.130, 0.185, 0.300), 0.95)
    m["af_fir"] = BI.air(GT.snowy(D.mat("af_fir", (0.014, 0.034, 0.030), 1.0, (0.008, 0.020, 0.018), 5, 0.8), 0.20, 0.56, (0.400, 0.460, 0.570)), 0.0100, 0.94)
    y = (0.740, 0.385, 0.010)
    m["af_yel"], m["af_yeld"] = g(n("af_yel", y, 0.22), 0.20, 0.5), g(n("af_yeld", (0.560, 0.300, 0.012), 0.35), 0.3, 0.4)
    m["af_dial"], m["af_dark"], m["af_paper"] = g(n("af_dial", (0.620, 0.600, 0.540), 0.3), 0.3, 0.4), g(n("af_dark", (0.022, 0.018, 0.016), 0.3), 0.3, 0.4), n("af_paper", (0.700, 0.660, 0.560), 0.9)
    m["af_pyj"], m["af_pyjd"] = n("af_pyj", (0.720, 0.420, 0.040), 0.95, (0.600, 0.340, 0.030), 260, 0.25), n("af_pyjd", (0.500, 0.270, 0.020), 0.95)
    m["af_knit"] = VD.stripes("af_knit", ((0.380, 0.075, 0.030), (0.560, 0.470, 0.330), (0.380, 0.075, 0.030), (0.055, 0.085, 0.120)), 0.185, "Z", 0.45, 0.003)
    m["af_knitd"] = n("af_knitd", (0.330, 0.062, 0.026), 0.95, (0.260, 0.048, 0.020), 300, 0.4)
    m["af_couch"], m["af_couchd"] = n("af_couch", (0.030, 0.150, 0.150), 0.95, (0.018, 0.100, 0.105), 220, 0.35), n("af_couchd", (0.020, 0.100, 0.105), 0.95)
    m["af_quilt"] = VD.stripes("af_quilt", ((0.060, 0.175, 0.200), (0.330, 0.330, 0.300), (0.045, 0.120, 0.155), (0.110, 0.035, 0.045)), 0.46, "Y", 0.35, 0.010)
    m["af_quilt2"] = VD.stripes("af_quilt2", ((0.120, 0.060, 0.095), (0.330, 0.320, 0.295), (0.070, 0.050, 0.095), (0.030, 0.110, 0.120)), 0.52, "Y", 0.35, 0.010)
    m["af_sheet"], m["af_pillow"] = n("af_sheet", (0.560, 0.545, 0.500), 0.95, (0.480, 0.465, 0.430), 7, 0.25), n("af_pillow", (0.590, 0.575, 0.530), 0.95, (0.510, 0.495, 0.455), 9, 0.3)
    # the two: everything about them is the grey of a wet stone
    m["af_gcoat"], m["af_gcoatd"] = n("af_gcoat", (0.112, 0.122, 0.134), 0.96, (0.078, 0.086, 0.097), 210, 0.45), n("af_gcoatd", (0.072, 0.079, 0.088), 0.96, (0.050, 0.056, 0.064), 210, 0.45)
    m["af_gwool"], m["af_gpom"] = VD.stripes("af_gwool", ((0.255, 0.265, 0.275), (0.190, 0.200, 0.212)), 0.020, "Z", 0.7, 0.001), n("af_gpom", (0.330, 0.340, 0.345), 1.0)
    m["af_gtrou"], m["af_gboot"] = n("af_gtrou", (0.050, 0.055, 0.062), 0.95), GT.D.mat("af_gboot", (0.034, 0.036, 0.040), 0.5, (0.024, 0.026, 0.030), 30, 0.3)
    m["af_glove"] = n("af_glove", (0.205, 0.215, 0.226), 1.0, (0.150, 0.160, 0.172), 320, 0.6)
    m["af_enam"], m["af_enamd"] = g(n("af_enam", (0.016, 0.110, 0.112), 0.22), 0.2, 0.5), g(n("af_enamd", (0.010, 0.010, 0.012), 0.5), 0.5, 0.3)
    m["af_tealc"], m["af_steel"] = n("af_tealc", (0.026, 0.115, 0.118), 0.5), BI._metal(n("af_steel", (0.560, 0.560, 0.570), 0.3), 1.0)
    m["af_rug"] = n("af_rug", (0.350, 0.110, 0.045), 1.0, (0.200, 0.055, 0.026), 60, 0.9)
    m["af_corn"], m["af_bowl"] = n("af_corn", (0.700, 0.630, 0.460), 0.9, (0.620, 0.480, 0.230), 60, 0.4), g(n("af_bowl", (0.330, 0.060, 0.026), 0.3), 0.3, 0.5)
    m["af_mug"], m["af_cocoa"] = g(n("af_mug", (0.560, 0.520, 0.440), 0.3), 0.3, 0.5), g(n("af_cocoa", (0.090, 0.034, 0.014), 0.2), 0.2, 0.5)
    m["af_globe"], q = K.V.emit("af_globe", (1.0, 0.66, 0.34), 1.6)
    m["_globe"] = q.inputs["Emission Strength"]
    m["af_ember"], q = K.V.emit("af_ember", (1.0, 0.27, 0.04), 5.0)
    m["_ember"] = q.inputs["Emission Strength"]
    m["af_torch"], q = K.V.emit("af_torch", (1.0, 0.86, 0.60), 0.0)
    m["_torch"] = q.inputs["Emission Strength"]
    m["af_flake"] = n("af_flake", (0.800, 0.840, 0.900), 0.9)
    m["iron_"] = m.get("iron_") or m["af_steel"]
    m["srail"], m["sface"], m["sink"], m["sred"] = m["af_yeld"] if False else m["af_beam"], m["af_dial"], m["af_dark"], m["af_enam"]
    m["af_wet"] = g(n("af_wet", (0.030, 0.014, 0.006), 0.05), 0.05, 0.6)
    m["af_dress"] = [n(f"af_dr{i}", c, 0.95, tuple(q * 0.7 for q in c), 90, 0.4) for i, c in enumerate(((0.200, 0.050, 0.045), (0.045, 0.080, 0.130), (0.230, 0.180, 0.110), (0.060, 0.095, 0.050)))]
    return m


def snowth(s, y, v):
    """How thick the snow lies on the roof (v: 0 at the ground, 1 at the ridge)."""
    return 0.36 + 0.030 * np.sin(y * 1.7 + 3 * s) * np.sin(v * 9) + 0.022 * np.sin(y * 4.1 + v * 13)


# ---------------------------------------------------------------- the house
class House:
    """The whole cabin, inside and outside. set(...) once a frame."""

    def __init__(self, m, sc):
        self.m = m
        e = self.e = H.empty("af_house")
        r = random.Random(7)
        # ---- the two roofs from inside: planks along the house, three tones, one hole for the window
        L = {0: [], 1: [], 2: []}
        nb = int(SLOPE / 0.166)
        for s in (-1, 1):
            u = V3((-s * W, 0, AP)).normalized()
            n = V3((s * AP, 0, W)).normalized()
            R = Matrix((V3((0, 1, 0)), u, n)).transposed().to_4x4()
            for i in range(nb):
                v = (i + 0.5) * SLOPE / nb
                z = v * AP / SLOPE
                cuts, y = [BY], BY + r.uniform(0.8, 3.4)
                while y < FY - 0.6:
                    cuts.append(y)
                    y += r.uniform(2.0, 3.8)
                cuts.append(FY)
                for a, b in zip(cuts, cuts[1:]):
                    parts = [(a, b)]
                    if s < 0 and SKZ[0] < z < SKZ[1]:
                        parts = [(p, q) for p, q in ((a, min(b, SKY[0])), (max(a, SKY[1]), b)) if q - p > 0.02]
                    t = r.choice((0, 0, 1, 1, 2))
                    for p, q in parts:
                        c = V3((s * roofx(z), (p + q) / 2, z)) + n * 0.013
                        L[t].append((tr(c) @ R, (q - p - 0.004, SLOPE / nb - 0.004, 0.022)))
        for t in L:
            BZ.boxes("af_roof", L[t], m[f"af_p{t}"], e)
        # ---- rafters
        R_ = []
        for y in (BY + 0.10, -2.72 - 1.0, -1.66, 0.62, 2.62, FY - 0.10):
            for s in (-1, 1):
                u, n = V3((-s * W, 0, AP)).normalized(), V3((s * AP, 0, W)).normalized()
                c = V3((s * W / 2, y, AP / 2)) - n * 0.075
                R_.append((tr(c) @ Matrix((V3((0, 1, 0)), u, n)).transposed().to_4x4(), (0.110, SLOPE - 0.10, 0.150)))
        BZ.boxes("af_raft", R_, m["af_beamz"], e)
        bx("af_ridge", (0, 0, AP - 0.24), (0.16, FY - BY, 0.26), m["af_beam"], e, 0.004)
        for y in (0.62, 2.62):                                  # collar beams high up
            z = 5.15
            bx("af_coll", (0, y, z), (2 * roofx(z) - 0.02, 0.09, 0.16), m["af_q1"], e, 0.004)
        self.window(m, e)
        self.front(m, e)
        # ---- the back wall
        nz = int(AP / 0.17)
        L = {0: [], 1: [], 2: []}
        for i in range(nz):
            z = (i + 0.5) * AP / nz
            L[r.choice((0, 1, 1, 2))].append((tr((0, BY, z)), (2 * roofx(max(0, z - 0.08)), 0.03, AP / nz - 0.004)))
        for t in L:
            BZ.boxes("af_back", L[t], m[f"af_q{t}"], e)
        # ---- floors
        Q.plane("af_floor", -W, W, BY, FY, 0.0, m["af_floor"], 2, 2, e, 1)
        lw = roofx(LZ - 0.2) - 0.02
        Q.plane("af_lofl", -lw, lw, BY, LY, LZ, m["af_loft"], 2, 2, e, 1)
        L = {0: [], 1: [], 2: []}
        for i in range(24):
            y = BY + (i + 0.5) * (LY - BY) / 24
            L[r.choice((0, 1, 1, 2))].append((tr((0, y, LZ - 0.075)), (2 * lw, (LY - BY) / 24 - 0.004, 0.024)))
        for t in L:
            BZ.boxes("af_lund", L[t], m[f"af_q{t}"], e)
        for y in (LY + 0.0, -2.35, -3.75):
            bx("af_lbeam", (0, y + 0.03 * (y == LY), LZ - 0.135 + 0.045 * (y == LY)), (2 * lw, 0.13, 0.25 if y == LY else 0.14), m["af_q1"], e, 0.006)
        for x in (POST.x, 0.62):
            bx("af_post", (x, LY - 0.10, (LZ - 0.18) / 2), (0.15, 0.15, LZ - 0.20), m["af_beamz"], e, 0.008)
        self.stairs(m, e), self.rail(m, e), self.closet(m, e), self.kitchen(m, e), self.living(m, e), wire(m, e), self.outside(m)
        # ---- lamps
        self.globe = SA.BY_ball("af_globe", 0.170, m["af_globe"], e, 48, 32)
        self.globe.scale = (1, 1, 0.86)
        self.globe.location, self.globe.visible_shadow = (-0.85, 1.75, 3.90), False
        D.tube("af_cord", [V3((-0.85, 1.75, 4.04)), V3((-0.85, 1.75, 6.6))], 0.006, m["af_dark"], e)
        self.L = {}
        for k, at, col, size in (("globe", (-0.85, 1.75, 3.90), (1.0, 0.66, 0.36), 0.20), ("fire", (-2.52, 2.05, 0.86), (1.0, 0.36, 0.10), 0.16), ("kit", (-1.65, -3.3, 1.95), (1.0, 0.70, 0.42), 0.12),
                                 ("night", (0.35, -3.55, LZ + 0.42), (1.0, 0.55, 0.26), 0.07), ("clo", (1.08, -4.18, LZ + 0.52), (1.0, 0.80, 0.52), 0.03)):
            q = BZ.lamp("af_l_" + k, "POINT", col, 0.0, size)
            q.location, q.parent = at, e
            self.L[k] = q
        self.moon = BZ.lamp("af_l_moon", "AREA", (0.46, 0.64, 1.0), 0.0, 0.9)      # what comes in through the window in the roof
        self.moon.matrix_world = tr(up_(-1, 3.85, -2.68, 0.55)) @ (V3((0.6, -0.1, -1.0))).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    # ---------------- pieces
    def window(self, m, e):
        """The window in the roof: a lined hole, a sash that swings up and outward."""
        zc, yc = sum(SKZ) / 2, sum(SKY) / 2
        n, u = V3((-AP, 0, W)).normalized(), V3((W, 0, AP)).normalized()
        R = Matrix((V3((0, 1, 0)), u, n)).transposed().to_4x4()
        hv, hy = (SKZ[1] - SKZ[0]) * SLOPE / AP / 2, (SKY[1] - SKY[0]) / 2
        M0 = tr(up_(-1, zc, yc)) @ R                            # x along the house, y up the slope, z out
        self.MW, self.hv, self.hy = M0, hv, hy
        IT = [(M0 @ tr((s * (hy - 0.012), 0, 0.14)), (0.045, 2 * hv, 0.34)) for s in (-1, 1)] + [(M0 @ tr((0, s * (hv - 0.012), 0.14)), (2 * hy, 0.045, 0.34)) for s in (-1, 1)]
        IT += [(M0 @ tr((s * (hy + 0.030), 0, -0.012)), (0.085, 2 * hv + 0.14, 0.030)) for s in (-1, 1)] + [(M0 @ tr((0, s * (hv + 0.030), -0.014)), (2 * hy + 0.145, 0.085, 0.030)) for s in (-1, 1)]
        BZ.boxes("af_sklin", IT, m["af_q2"], e)
        h = self.sash = H.empty("af_sash", e)
        self.Mh = M0 @ tr((0, hv - 0.03, 0.30))
        h.matrix_local = self.Mh
        k = 2 * hv - 0.08
        F_ = [(tr((s * (hy - 0.065), -k / 2, 0)), (0.07, k, 0.045)) for s in (-1, 1)] + [(tr((0, q, 0)), (2 * hy - 0.06, 0.07, 0.044)) for q in (-0.035, -k + 0.035)] + [(tr((0, -k / 2, 0)), (0.03, k - 0.1, 0.03))]
        BZ.boxes("af_sashf", F_, m["af_q1"], h)
        self.pane = Q.plane("af_pane", -hy + 0.09, hy - 0.09, -k + 0.06, -0.06, 0.0, m["glass_"] if "glass_" in m else m["bi_glass"], 2, 2, h, 1)

    def front(self, m, e):
        """The big window under the ridge, posts and bars, a door on the right (from outside: on the left)."""
        P = []
        for x in (-3.10, -2.10, -1.05, 0.0, DOORX[0] - 0.06, DOORX[1] + 0.06):
            top = AP * (1 - abs(x) / W) - 0.02
            P.append((tr((x, FY - 0.05, top / 2)), (0.11, 0.12, top)))
        BZ.boxes("af_fpost", P, m["af_beamz"], e)
        P = [(tr((0, FY - 0.05, 2.22)), (2 * roofx(2.22), 0.13, 0.15)), (tr((-1.30, FY - 0.05, 0.42)), (2 * roofx(0.42) - 2.65, 0.14, 0.09)), (tr((0, FY - 0.05, 4.10)), (2 * roofx(4.10), 0.11, 0.09))]
        BZ.boxes("af_fbar", P, m["af_q1"], e)
        P = [(tr((-1.27, FY - 0.03, 0.045 + 0.085 * i)), (2 * roofx(0) - 2.72, 0.05, 0.081)) for i in range(5)] + [(tr((3.0, FY - 0.03, 0.085 + 0.17 * i)), (1.20, 0.05, 0.166)) for i in range(13)]
        BZ.boxes("af_fpan", P, m["af_q1"], e)
        d = self.door = H.empty("af_doorh", e)                  # hinge on the right edge, swings into the room
        d.location = (DOORX[1], FY - 0.02, 0.012)
        w, h = DOORX[1] - DOORX[0] - 0.012, DOORH - 0.02
        P = [(tr((-w * (i + 0.5) / 5 - 0.006, 0, h / 2)), (w / 5 - 0.004, 0.044, h)) for i in range(5)]
        BZ.boxes("af_door", P, m["af_enam"], d)
        P = [(tr((-w / 2, -0.030, z)), (w - 0.03, 0.018, 0.11)) for z in (0.30, 1.72)] + [(tr((-w / 2, 0.030, z)), (w - 0.03, 0.018, 0.11)) for z in (0.30, 1.72)]
        BZ.boxes("af_doorb", P, m["af_tealc"], d)
        for y in (-0.052, 0.052):
            SA.BY_ball("af_knob", 0.030, m["bi_brass"], d, 32, 22).location = (-w + 0.07, y, 0.98)
        BZ.boxes("af_step", [(tr(((DOORX[0] + DOORX[1]) / 2, FY + 0.45, -0.045)), (1.5, 0.95, 0.09))], m["af_q1"], e)
        self.mat_ = bx("af_mat", ((DOORX[0] + DOORX[1]) / 2, FY - 0.62, 0.008), (0.78, 0.50, 0.016), m["af_dark"], e, 0.004)

    def stairs(self, m, e):
        P = []
        for i in range(1, STN):
            P.append((tr((STX, STY - (i - 0.5) * RUN, RISE * i - 0.022)), (0.74, RUN + 0.045, 0.044)))
        BZ.boxes("af_tread", P, m["af_q2"], e)
        a, b = V3((0, STY + 0.12, -0.06)), V3((0, LY - 0.02, LZ - 0.10))
        u = (b - a).normalized()
        R = Matrix((V3((1, 0, 0)), u, V3((1, 0, 0)).cross(u))).transposed().to_4x4()
        P = [(tr(V3((STX + s * 0.40, 0, 0)) + (a + b) / 2) @ R, (0.055, (b - a).length + 0.05, 0.24)) for s in (-1, 1)]
        BZ.boxes("af_string", P, m["af_beam"], e)
        o = V3((STX + 0.40, 0, 0))                              # the rail on the far side
        c, d = o + V3((0, STY + 0.02, 0.92)), o + V3((0, LY, LZ + 0.90))
        D.tube("af_hand", [c, (c + d) / 2, d], 0.026, m["af_q2"], e)
        P = [(tr(o + V3((0, y, z / 2 + z0))), (0.05, 0.05, z)) for y, z0, z in ((STY + 0.02, 0.0, 0.94), ((STY + LY) / 2, LZ / 2 - 0.02, 0.94))]
        BZ.boxes("af_bal", P, m["af_beamz"], e)

    def rail(self, m, e):
        P = [(tr((-0.93, LY - 0.02, LZ + z)), (3.10, 0.045, 0.075)) for z in (0.60, 0.94)] + [(tr((x, LY - 0.02, LZ + 0.49)), (0.07, 0.07, 0.98)) for x in (-2.30, -1.28, -0.25, 0.60)]
        P += [(tr((2.10, LY - 0.02, LZ + z)), (0.95, 0.045, 0.075)) for z in (0.60, 0.94)]
        BZ.boxes("af_rail", P, m["af_q2"], e)

    def closet(self, m, e):
        r = random.Random(3)
        L = {0: [], 1: [], 2: []}
        n = 20
        for i in range(n):                                      # the back wall of the loft
            z = LZ + (i + 0.5) * 0.17
            w = roofx(max(LZ, z - 0.08))
            parts = [(-w, w)] if z > LZ + CLOH else [(-w, CLOX[0]), (CLOX[1], w)]
            for a, b in parts:
                if b > a:
                    L[r.choice((0, 1, 2, 2))].append((tr(((a + b) / 2, PY, z)), (b - a, 0.03, 0.166)))
        for t in L:
            BZ.boxes("af_part", L[t], m[f"af_q{t}"], e)
        x0, x1 = CLOX
        P = [(tr((x, PY + 0.022, LZ + CLOH / 2)), (0.08, 0.03, CLOH)) for x in (x0 - 0.04, x1 + 0.04)] + [(tr(((x0 + x1) / 2, PY + 0.023, LZ + CLOH + 0.04)), (x1 - x0 + 0.17, 0.034, 0.08))]
        BZ.boxes("af_cfr", P, m["af_q0"], e)
        d = self.clo = H.empty("af_cloh", e)                    # hinge on the outer side (x1), opens into the loft
        d.location = (x1 - 0.004, PY + 0.012, LZ + 0.030)
        w, h = x1 - x0 - 0.008, CLOH - 0.036
        P = [(tr((-w + 0.040, 0, h / 2)), (0.08, 0.034, h)), (tr((-0.040, 0, h / 2)), (0.08, 0.034, h))] + [(tr((-w / 2, 0, z)), (w - 0.16, 0.034, 0.09)) for z in (0.045, h * 0.5, h - 0.045)]
        for k in range(38):                                     # slats: one can look out, and not in
            z = 0.115 + k * (h - 0.23) / 37
            if abs(z - h * 0.5) > 0.058:
                P.append((tr((-w / 2, 0, z)) @ rot(-0.62, 4, "X"), (w - 0.155, 0.042, 0.007)))
        BZ.boxes("af_clod", P, m["af_tealc"], d)
        SA.BY_ball("af_cknob", 0.022, m["bi_brass"], d, 28, 18).location = (-w + 0.040, 0.038, h * 0.5)
        # inside: a rail with coats, boxes, dark boards
        w = roofx(LZ + 0.1)
        P = [(tr((x, (PY + BY) / 2, LZ + 0.95)), (0.03, PY - BY, 1.9)) for x in (0.36, 1.84)]
        BZ.boxes("af_cin", P, m["af_q0"], e)
        D.tube("af_crail", [V3((0.36, -4.36, LZ + 1.46)), V3((1.84, -4.36, LZ + 1.46))], 0.014, m["af_steel"], e)
        self.coats = []
        for i, x in enumerate((0.50, 0.64, 0.80, 1.36, 1.50, 1.66)):
            q = np.random.default_rng(20 + i)
            f = lambda u, v, x=x, q=q, h=0.70 + 0.35 * r.random(): ((x + 0.040 * np.sin(2 * PI * u) * (0.5 + 0.7 * v) + 0.010 * np.sin(9 * u + 5 * v)), -4.36 + 0.155 * np.cos(2 * PI * u) * (0.42 + 0.58 * np.minimum(1, v * 5)), LZ + 1.42 - h * v)    # noqa: E731
            self.coats.append(K.V.grid("af_coat", 40, 26, f, m["af_dress"][i % 4]))
            self.coats[-1].parent = e

    def kitchen(self, m, e):
        P, H_ = [], []
        for i in range(6):
            x = -2.55 + 0.62 * i + 0.31
            P.append((tr((x, BY + 0.62, 0.47)), (0.605, 0.024, 0.74)))
            H_.append((tr((x + 0.20, BY + 0.645, 0.70)), (0.020, 0.022, 0.12)))
        BZ.boxes("af_kdoor", P, m["af_tealc"], e), BZ.boxes("af_khan", H_, m["bi_brass"], e)
        BZ.boxes("af_kbody", [(tr((-0.69, BY + 0.31, 0.46)), (3.72, 0.60, 0.80))], m["af_beam"], e), bx("af_ktop", (-0.69, BY + 0.33, 0.885), (3.78, 0.68, 0.05), m["af_q2"], e, 0.006)
        for z in (1.42, 1.80):
            bx("af_kshelf", (-0.9, BY + 0.16, z), (2.6, 0.24, 0.028), m["af_q2"], e, 0.004)
        r = random.Random(12)
        for z in (1.434, 1.814):
            for i in range(11):
                x = -2.05 + 0.225 * i + r.uniform(-0.03, 0.03)
                k, h, q = r.choice((("af_mug", 0.10, 0.042), ("af_enam", 0.13, 0.05), ("af_bowl", 0.09, 0.055), ("af_couch", 0.17, 0.045), ("af_steel", 0.12, 0.05)))
                lathe("af_jar", [(0.0001, 0.0), (q * 0.92, 0.0), (q, 0.01), (q, h - 0.01), (q * 0.9, h), (0.0001, h)], m[k], e, (x, BY + 0.16, z), 24)
        pan = lathe("af_pan", [(0.0001, 0.0), (0.090, 0.0), (0.098, 0.010), (0.100, 0.110), (0.104, 0.112), (0.094, 0.110), (0.092, 0.012), (0.0001, 0.010)], m["af_steel"], e, (-1.35, BY + 0.36, 0.912), 40, False)
        pan.name = "af_pan"
        lathe("af_klamp", [(0.020, 0.16), (0.060, 0.15), (0.150, 0.02), (0.155, 0.0), (0.146, 0.018), (0.050, 0.14)], m["af_enam"], e, (-1.65, -3.3, 2.00), 48, False)
        SA.BY_ball("af_kbulb", 0.038, m["af_globe"], e, 24, 16).location = (-1.65, -3.3, 2.02)
        D.tube("af_kcord", [V3((-1.65, -3.3, 2.15)), V3((-1.65, -3.3, LZ - 0.09))], 0.005, m["af_dark"], e)

    def living(self, m, e):
        c = self.couch = H.empty("af_couch", e)                 # it faces the big window (+Y); seat .365 + .05
        c.location = (-0.85, 1.05, 0)
        bx("af_cb", (0, -0.02, 0.17), (2.20, 0.86, 0.20), m["af_couchd"], c, 0.05)
        for i in range(3):
            bx("af_cs", (-0.70 + 0.70 * i, 0.06, 0.300), (0.690, 0.74, 0.150), m["af_couch"], c, 0.055)
            q = bx("af_ck", (-0.70 + 0.70 * i, -0.335, 0.565), (0.690, 0.20, 0.46), m["af_couch"], c, 0.075)
            q.rotation_euler.x = 0.16
        bx("af_cbk", (0, -0.42, 0.42), (2.24, 0.12, 0.66), m["af_couchd"], c, 0.05)
        for s in (-1, 1):
            bx("af_ca", (s * 1.16, 0.0, 0.32), (0.20, 0.88, 0.50), m["af_couchd"], c, 0.075)
        for x in (-1.0, 1.0):
            for y in (-0.34, 0.34):
                lathe("af_cl", [(0.0001, 0.0), (0.020, 0.0), (0.030, 0.10), (0.0001, 0.10)], m["af_beamz"], c, (x, y, 0.0), 16)
        # a low table: popcorn
        t = self.tab = H.empty("af_table", e)
        t.location = (-0.85, 2.30, 0)
        lathe("af_tt", [(0.0001, 0.400), (0.455, 0.400), (0.470, 0.390), (0.455, 0.366), (0.0001, 0.366)], m["af_q2"], t, (0, 0, 0), 64)
        for i in range(3):
            a = 2 * PI * i / 3 + 0.5
            D.tube("af_tl", [V3((0.22 * C(a), 0.22 * S(a), 0.37)), V3((0.36 * C(a), 0.36 * S(a), 0.0))], 0.019, m["af_beamz"], t)
        self.bowl = H.empty("af_bowlh", e)
        lathe("af_bowlo", [(0.0001, 0.0), (0.060, 0.0), (0.070, 0.006), (0.128, 0.070), (0.142, 0.110), (0.136, 0.110), (0.120, 0.072), (0.060, 0.012), (0.0001, 0.010)], m["af_bowl"], self.bowl, (0, 0, 0), 56, False)
        r = np.random.default_rng(5)
        P = []
        for _ in range(150):
            a, q = r.uniform(0, 2 * PI), 0.118 * math.sqrt(r.random())
            P.append((q * C(a), q * S(a), 0.098 + 0.050 * (1 - (q / 0.12) ** 2) + r.uniform(-0.008, 0.008), r.uniform(0.7, 1.2), r.uniform(0, 6), r.uniform(0, 1.0)))
        self.corn = D.merged("af_corn", D.rock_mesh(random.Random(4), m["af_corn"], False), [(x, y, z, s * 0.0135, w, t_) for x, y, z, s, w, t_ in P])
        self.corn.parent = self.bowl
        self.bowl.location = (-0.62, 2.24, 0.402)
        lathe("af_rug", [(0.0001, 0.014), (1.18, 0.014), (1.22, 0.008), (1.22, 0.0), (0.0001, 0.0)], m["af_rug"], e, (-0.85, 2.15, 0.0), 80)
        # the stove: a cone on three legs with a mouth, and its pipe
        q = self.stove = H.empty("af_stove", e)
        q.location = (-2.62, 1.95, 0)
        lathe("af_base", [(0.0001, 0.0), (0.62, 0.0), (0.64, 0.02), (0.64, 0.07), (0.62, 0.09), (0.0001, 0.09)], m["af_steel"], q, (0, 0, 0), 48)
        n, k = 72, 40
        V_, F = [], []
        for j in range(k + 1):
            u = j / k
            z = 0.42 + 1.18 * u
            R = float(np.interp(u, (0, 0.10, 0.20, 0.55, 0.90, 1.0), (0.24, 0.405, 0.430, 0.265, 0.110, 0.085)))
            for i in range(n):
                a = 2 * PI * i / n
                V_.append((R * C(a), R * S(a), z))
        for j in range(k):
            for i in range(n):
                a, u = 2 * PI * (i + 0.5) / n, (j + 0.5) / k
                a = (a - 0.10 + PI) % (2 * PI) - PI             # the mouth looks at the couch (+x)
                if (a / 0.80) ** 2 + ((u - 0.27) / 0.165) ** 2 > 1:
                    F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
        o = E.solid("af_cone", V_, F, m["af_enam"], q, True)
        o.modifiers.new("t", "SOLIDIFY").thickness = -0.012
        lathe("af_hearth", [(0.0001, 0.44), (0.24, 0.44), (0.40, 0.50), (0.40, 0.505), (0.0001, 0.52)], m["af_enamd"], q, (0, 0, 0), 40)
        lathe("af_neck", [(0.0001, 0.10), (0.16, 0.10), (0.12, 0.16), (0.12, 0.40), (0.24, 0.43), (0.0001, 0.43)], m["af_enam"], q, (0, 0, 0), 40)
        D.tube("af_pipe", [V3((0, 0, 1.56)), V3((0, 0, AP * (1 - 2.62 / W) + 1.45))], 0.075, m["af_enamd"], q)
        L = [(tr((x, y, z)) @ rot(a, 4, "Z") @ rot(b, 4, "Y"), (0.34, 0.075, 0.070)) for x, y, z, a, b in ((0.02, -0.10, 0.555, 0.2, 0.0), (0.02, 0.11, 0.555, -0.3, 0.05), (0.04, 0.0, 0.625, 1.1, -0.1))]
        BZ.boxes("af_log", L, m["af_beam"], q)
        P = []
        for _ in range(60):
            a, w = r.uniform(0, 2 * PI), 0.22 * math.sqrt(r.random())
            P.append((w * C(a), w * S(a), 0.525 + r.uniform(0, 0.03), r.uniform(0.015, 0.030), r.uniform(0, 6), r.uniform(0, 1)))
        o = D.merged("af_embers", D.rock_mesh(random.Random(9), m["af_ember"], True), P)
        o.parent = q

    def outside(self, m):
        """Snow, firs, the white roof; the tracks are Tracks()."""
        e = self.o = H.empty("af_out")
        r = np.random.default_rng(8)
        n = 150
        a = np.linspace(-1, 1, n)
        ax = np.sign(a) * (np.abs(a) ** 2.0) * 90
        X, Y = np.meshgrid(ax, ax)
        Z = GZ + 0.0 * X
        d = np.maximum(np.abs(X) - W, np.abs(Y) - FY)           # drifts begin a little way off
        for _ in range(9):
            kx, ky, p = r.uniform(-0.35, 0.35), r.uniform(-0.35, 0.35), r.uniform(0, 6)
            Z = Z + 0.075 * np.sin(kx * X + ky * Y + p) * np.clip((d - 3.6) / 6, 0, 1)
        Z += 1.6 * np.clip((np.hypot(X, Y) - 24) / 40, 0, 1) ** 1.3
        P = np.stack([X, Y, Z], 2).reshape(-1, 3)
        F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
        self.ground = E.solid("af_gr", P, F, m["af_snow"], e, True)
        # the roofs outside: thick snow with a hole over the window
        for s in (-1, 1):
            ny, nv = 100, 90
            Y_, V_ = np.meshgrid(np.linspace(BY - 0.40, FY + 0.70, ny), np.linspace(-0.02, 1.0, nv))
            z_ = V_ * AP
            nn = np.array((s * AP / SLOPE, 0, W / SLOPE))
            th = snowth(s, Y_, V_)
            edge = np.minimum(1, np.minimum(Y_ - (BY - 0.42), FY + 0.72 - Y_) / 0.16)
            th = th - 0.16 * (1 - np.sqrt(np.clip(1 - (1 - edge) ** 2, 0, 1)))
            hole = (z_ > SKZ[0] - 0.05) & (z_ < SKZ[1] + 0.05) & (Y_ > SKY[0] - 0.04) & (Y_ < SKY[1] + 0.04) & (s < 0)
            P = np.stack([s * W * (1 - V_), Y_, z_], 2) + nn * th[..., None]
            ok = lambda j, i: not (hole[j, i] and hole[j + 1, i] and hole[j, i + 1] and hole[j + 1, i + 1])    # noqa: E731
            F = [(j * ny + i, j * ny + i + 1, (j + 1) * ny + i + 1, (j + 1) * ny + i) for j in range(nv - 1) for i in range(ny - 1) if ok(j, i)]
            o = E.solid("af_rsnow", P.reshape(-1, 3), F, m["af_sill"], e, True)
            o.modifiers.new("t", "SOLIDIFY").thickness = -0.12 * (1 if s < 0 else -1)
            u, n_ = V3((-s * W, 0, AP)).normalized(), V3(nn)
            R = Matrix((V3((0, 1, 0)), u, n_)).transposed().to_4x4()
            BZ.boxes("af_barge", [(tr(V3((s * W / 2, y, AP / 2)) + n_ * 0.12) @ R, (0.07, SLOPE + 0.16, 0.26)) for y in (FY + 0.62, BY - 0.36)], m["af_enam"], e)
            BZ.boxes("af_soffit", [(tr(V3((s * W / 2, (a_ + b_) / 2, AP / 2)) + n_ * 0.045) @ R, (b_ - a_, SLOPE, 0.03)) for a_, b_ in ((FY - 0.01, FY + 0.60), (BY - 0.34, BY + 0.01))], m["af_p1"], e)
        q = random.Random(14)
        spots = []
        while len(spots) < 170:
            a_, d_ = q.uniform(0, 2 * PI), 11.5 + 46 * q.random() ** 1.25
            x, y = d_ * C(a_), d_ * S(a_) * 1.05
            if y > 0 and abs(x - 1.9) < 2.4 + 0.02 * y and y < 40:     # the way that leads to the door
                continue
            if x < 3 and y > -6 and math.hypot(x, y) < 24:     # room for the camera that follows the tracks
                continue
            if any((x - u) ** 2 + (y - w) ** 2 < 5.5 for u, w, *_ in spots):
                continue
            z = GZ - 0.05 + 1.6 * max(0, (math.hypot(x, y) - 24) / 40) ** 1.3
            spots.append((x, y, z, q.uniform(6.0, 13.0)))
        m["hk_fir"] = m["af_fir"]
        import tackle as TK
        TK.firs("af_firs", m, e, spots, 5)
        GT.snow(1.0)
        self.oall = [o for o in fam(e) if o.type != "EMPTY"]

    # ---------------- once a frame
    def set(self, on=True, globe=0.0, fire=0.0, kit=0.0, night=0.0, clo=0.0, moon=0.0, sash=0.0, door=0.0, closet=0.0, t=0.0, out=True):
        show(self.all, on), show(self.oall, out)
        fl = 1 + 0.10 * S(t * 9.1) * S(t * 5.3 + 1) + 0.07 * S(t * 17.7 + 2)
        for k, v in (("globe", globe), ("fire", fire * fl), ("kit", kit), ("night", night), ("clo", clo)):
            self.L[k].data.energy = v
        self.moon.data.energy = moon
        self.m["_globe"].default_value = 0.10 + 1.5 * min(1, globe / 300)
        self.m["_ember"].default_value = 0.2 + 5.0 * fl * min(1, fire / 60)
        self.sash.matrix_local = self.Mh @ rot(-sash, 4, "X")
        self.door.rotation_euler.z = door
        self.clo.rotation_euler.z = -closet


# ---------------------------------------------------------------- a child's bed and what lies in it
class Cot:
    """A pine bed; the quilt is a height field. set(occ 0..1, breath, top, sit, heap)."""
    N, M_ = 46, 76
    MT, HW = 0.56, 0.44                                         # the top of the mattress, half its width

    def __init__(self, m, i):
        x = BEDX[i]
        self.at, self.i = V3((x, FOOT, LZ)), i
        e = self.e = H.empty(f"af_cot{i}")
        e.location = self.at
        P = [(tr((s * (self.HW + 0.02), -y, h / 2)), (0.06, 0.06, h)) for s in (-1, 1) for y, h in ((0.0, 0.56), (BL_, 0.92))]
        P += [(tr((0, 0.0, z)), (2 * self.HW, 0.028, 0.10)) for z in (0.30, 0.48)] + [(tr((0, -BL_, z)), (2 * self.HW, 0.028, 0.12)) for z in (0.44, 0.62, 0.80)]
        P += [(tr((s * (self.HW + 0.02), -BL_ / 2, 0.34)), (0.03, BL_ - 0.05, 0.13)) for s in (-1, 1)] + [(tr((0, -BL_ / 2, 0.36)), (2 * self.HW, BL_ - 0.04, 0.03))]
        BZ.boxes(f"af_cotw{i}", P, m["af_q2"], e)
        bx(f"af_matt{i}", (0, -BL_ / 2, 0.47), (2 * self.HW - 0.01, BL_ - 0.06, 0.18), m["af_sheet"], e, 0.045)
        self.pil = SA.BY_ball(f"af_pil{i}", 1.0, m["af_pillow"], e, 48, 32)
        nv = len(self.pil.data.vertices)
        v = np.empty(nv * 3, np.float32)
        self.pil.data.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        q = np.abs(v) ** 0.72 * np.sign(v)                      # a sphere with corners
        self.pil.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
        self.pil.matrix_local = tr((0, -BL_ + 0.24, self.MT + 0.075)) @ rot(-0.24, 4, "X") @ Matrix.Diagonal((0.33, 0.20, 0.075, 1))
        n, k = self.N, self.M_
        F = [(j * n + a, j * n + a + 1, (j + 1) * n + a + 1, (j + 1) * n + a) for j in range(k - 1) for a in range(n - 1)]
        self.q = E.solid(f"af_quilt{i}", np.zeros((n * k, 3)), F, m["af_quilt" if i == 0 else "af_quilt2"], e, True)
        s_ = self.q.modifiers.new("t", "SOLIDIFY")
        s_.thickness, s_.offset = 0.022, 1.0
        # when somebody has got up: the quilt lies in a heap over the foot end
        u, w = np.meshgrid(np.linspace(-1, 1, 60), np.linspace(0, 1, 50))
        r = np.random.default_rng(3 + i)
        X = u * (self.HW + 0.05) * (1 - 0.10 * np.sin(w * PI)) + 0.012 * np.sin(9 * w + 4 * u)
        Y = -0.02 - 0.66 * w - 0.10 * np.sin(2.2 * u + 1 + i) * w
        Z_ = self.MT + 0.030 + 0.36 * np.sin(PI * np.clip(w * 0.94 + 0.05, 0, 1)) ** 0.8 * (1 - 0.35 * u ** 2)
        for _ in range(7):
            a, b, p = r.uniform(3, 11), r.uniform(5, 16), r.uniform(0, 6)
            Z_ += 0.013 * np.abs(np.sin(a * u + b * w + p)) * np.sin(PI * w)
        Z_ -= 0.30 * np.clip((np.abs(u) - 0.90) / 0.10, 0, 1) ** 1.4
        F = [(j * 60 + a, j * 60 + a + 1, (j + 1) * 60 + a + 1, (j + 1) * 60 + a) for j in range(49) for a in range(59)]
        self.hp = E.solid(f"af_heap{i}", np.stack([X, Y, Z_], 2).reshape(-1, 3), F, m["af_quilt" if i == 0 else "af_quilt2"], e, True)
        s_ = self.hp.modifiers.new("t", "SOLIDIFY")
        s_.thickness, s_.offset = 0.022, 1.0
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    @staticmethod
    def body(x, y, k, br):
        """How high the quilt lies over somebody on their back, feet at y = 0.10, head at y = 1.72 (metres from the foot end)."""
        z = 0 * x
        for cx, cy, rx, ry, h in ((0.0, 1.46, 0.170, 0.20, 0.250 + 0.012 * br), (0.0, 0.90, 0.225, 0.47, 0.275 + 0.024 * br), (-0.085, 0.52, 0.105, 0.36, 0.200), (0.085, 0.52, 0.105, 0.36, 0.200),
                                  (-0.080, 0.165, 0.095, 0.150, 0.335), (0.080, 0.165, 0.095, 0.150, 0.325)):
            e = 3.4 if rx > 0.2 else 2.0
            q = np.clip(1 - np.abs((x - cx) / (rx * 1.35)) ** e - np.abs((y - cy) / (ry * 1.35)) ** e, 0, None)
            z = np.maximum(z, h * np.sqrt(q))
        return z * k

    def set(self, on=True, occ=1.0, br=0.0, top=1.46, sit=0.0, heap=False, foot=0.02):
        """occ: how solid the sleeper is; br: -1..1; top: how far up the quilt reaches; sit: the sleeper sits up under it (0..1); heap: they are gone."""
        show(self.all, on)
        self.q.hide_render = self.q.hide_viewport = heap or not on
        self.hp.hide_render = self.hp.hide_viewport = not heap or not on
        if heap or not on:
            return
        u, w = np.meshgrid(np.linspace(-1, 1, self.N), np.linspace(0, 1, self.M_))
        y = foot + (top - foot) * w
        x = u * (self.HW + 0.235)                               # the cloth, laid out flat
        ed = self.HW + 0.012
        over = np.clip(np.abs(x) - ed, 0, None)
        X = np.where(over > 0, np.sign(x) * (ed + 0.050 * (1 - np.exp(-over / 0.03))), x)
        b = self.body(np.clip(x, -ed, ed), y, occ, br)
        if foot < 0.1:
            b = b * np.clip((y - foot) / 0.045, 0, 1) ** 0.6 # at the foot end it hangs down
        for _ in range(2):                                      # cloth does not follow every hollow
            b = np.maximum(b, 0.25 * (np.roll(b, 1, 0) + np.roll(b, -1, 0) + np.roll(b, 1, 1) + np.roll(b, -1, 1)) * 0.97)
        if sit > 0:                                             # a hump that rises where the shoulders were
            c = 0.62 * sit * np.exp(-((x / 0.27) ** 2) ** 1.4 - ((y - (1.30 - 0.18 * sit)) / 0.235) ** 2)
            b = np.maximum(b * (1 - 0.35 * sit), c + b * 0.4)
        Z = self.MT + 0.020 + b
        fold = 0.007 * np.sin(23 * y + 3 * np.sin(5 * x + self.i)) + 0.005 * np.sin(17 * x + 9 * y + 2 * self.i)
        Z = Z + fold * (0.4 + b * 3)
        Z = Z - over * 0.98
        X = X + np.where(over > 0, np.sign(x) * 0.012 * np.sin(15 * y + self.i) * np.minimum(1, over / 0.1), 0)
        P = np.stack([X, -y, Z], 2).reshape(-1, 3).astype(np.float32)
        self.q.data.vertices.foreach_set("co", P.ravel()), self.q.data.update()

    def lie(self, k=1.0, side=0.0):
        """Where somebody of size k stands who lies in it on their back (a matrix for Grey.set): the hat is always at the same place."""
        return tr(self.at + V3((side, -(1.800 - 1.665 * k), self.MT + 0.072))) @ rot(PI, 4, "Z") @ rot(-PI / 2, 4, "X")


# ---------------------------------------------------------------- the telephones
class Phone:
    """An old telephone. wall=True hangs on the post, wall=False stands on its feet. set(M, hand=matrix of the handset or None: on its hook, dial angle)."""

    def __init__(self, m, name, wall=True):
        self.nm, self.wall = name, wall
        r = self.root = H.empty(name)
        y = m["af_yel"]
        if wall:                                                # faces -Y in its own frame
            rows = [[(sx * w, -d, z) for sx, z in RND(0.105, 0.135, 0.030, 10)] for w, d in ((1.0, 0.0), (1.0, 0.060), (0.985, 0.075), (0.93, 0.086), (0.0, 0.088))]
            self.MD = tr((0, -0.088, -0.022))
            self.HK = tr((0, -0.070, 0.150))                    # the handset lies across the top
            for s in (-1, 1):
                bx(name + "_hk", (s * 0.052, -0.066, 0.132), (0.030, 0.052, 0.030), y, r, 0.008)
            bx(name + "_bd", (0, 0.012, 0.0), (0.275, 0.022, 0.40), m["af_q1"], r, 0.006)
        else:                                                   # a wedge with a sloping face
            rows = None
            V_, F = [], []
            n = 18
            for j in range(n + 1):
                u = j / n
                yy = -0.115 + 0.23 * u
                z = 0.030 + 0.075 * ease(u, 0.05, 0.75) + 0.010 * S(PI * u)
                w = 0.105 + 0.004 * S(PI * u)
                V_ += [(-w, yy, 0.012), (-w, yy, z - 0.012), (-w + 0.014, yy, z), (w - 0.014, yy, z), (w, yy, z - 0.012), (w, yy, 0.012)]
            for j in range(n):
                F += [(6 * j + a, 6 * j + (a + 1) % 6, 6 * j + 6 + (a + 1) % 6, 6 * j + 6 + a) for a in range(6)]
            F += [tuple(range(5, -1, -1)), tuple(6 * n + a for a in range(6))]
            E.solid(name + "_b", V_, F, y, r, False)
            self.MD = tr((0, -0.034, 0.086)) @ rot(-PI / 2 + 0.40, 4, "X")
            self.HK = tr((0, 0.068, 0.146)) @ rot(PI / 2, 4, "X")
            for s in (-1, 1):
                bx(name + "_hk", (s * 0.052, 0.068, 0.118), (0.030, 0.052, 0.026), y, r, 0.008)
        if rows:
            D.loft(name + "_b", rows, y, r, cap=False)
        # the dial: a pale plate, a ring with ten holes that turns, a stop
        d = H.empty(name + "_d", r)
        d.matrix_local = self.MD
        flat = lambda o: (setattr(o, "matrix_local", rot(PI / 2, 4, "X")), o)[1]    # noqa: E731
        flat(lathe(name + "_dp", [(0.0001, 0.004), (0.070, 0.004), (0.074, 0.001), (0.074, -0.004), (0.0001, -0.004)], m["af_dial"], d, (0, 0, 0), 64))
        w = self.wheel = H.empty(name + "_w", d)
        holes = []
        for i in range(10):
            a = math.radians(62 + 28.5 * i)
            holes.append([(0.051 * C(a) + 0.0098 * C(b), 0.051 * S(a) + 0.0098 * S(b)) for b in [2 * PI * k / 20 for k in range(20)]])
            for q in VD_digits(name, m, d, a, i):
                pass
        out = [(0.066 * C(b), 0.066 * S(b)) for b in [2 * PI * k / 96 for k in range(96)]]
        A.flat(name + "_wh", out, holes, 0.0024, m["af_yeld"], w, -0.0085, 0.0004)
        flat(lathe(name + "_hub", [(0.0001, 0.0125), (0.026, 0.0122), (0.029, 0.0100), (0.029, 0.006), (0.0001, 0.006)], m["af_paper"], w, (0, 0, 0), 48))
        a = math.radians(28)
        o = bx(name + "_stop", (0, 0, 0), (0.026, 0.004, 0.0045), m["af_steel"], d, 0.001)
        o.matrix_local = tr((0.058 * C(a), -0.0130, 0.058 * S(a))) @ rot(-a, 4, "Y")
        # the handset: a bar and two cups. Own frame: along X, the cups open toward -Z ... ear at -X, mouth at +X
        h = self.h = H.empty(name + "_h")
        P = D.bez([V3((-0.078, 0, 0.0)), V3((-0.060, 0, 0.034)), V3((0.0, 0, 0.040)), V3((0.060, 0, 0.034)), V3((0.078, 0, 0.0))], 30)
        rows = []
        for i, c in enumerate(P):
            t_ = (P[min(i + 1, 30)] - P[max(i - 1, 0)]).normalized()
            n_ = V3((0, 1, 0)).cross(t_)
            u = abs(i / 15 - 1)
            a_, b_ = 0.0165 + 0.004 * u, 0.0125 + 0.003 * u
            rows.append([tuple(c + V3((0, 1, 0)) * (a_ * C(b)) + n_ * (b_ * S(b))) for b in [2 * PI * k / 28 for k in range(28)]])
        D.loft(name + "_bar", rows, y, h, cap=True)
        for s in (-1, 1):
            q = lathe(name + "_cup", [(0.0001, 0.018), (0.016, 0.018), (0.026, 0.006), (0.0315, -0.010), (0.0320, -0.022), (0.0290, -0.026), (0.0001, -0.0235)], y, h, (0, 0, 0), 44)
            q.matrix_local = tr((s * 0.080, 0, -0.004)) @ rot(s * 0.22, 4, "Y")
            P = [(0.0, 0.0)] + [(0.011 * C(a), 0.011 * S(a)) for a in [2 * PI * k / 6 for k in range(6)]] + [(0.020 * C(a), 0.020 * S(a)) for a in [2 * PI * k / 12 for k in range(12)]]
            o = BZ.boxes(name + "_hol", [(tr((s * 0.080, 0, -0.004)) @ rot(s * 0.22, 4, "Y") @ tr((x, yy, -0.0252)), (0.0036, 0.0036, 0.0016)) for x, yy in P], m["af_dark"], h)
        self.cord = Coil(m, name + "_c")
        self.all = [o for o in fam(r) + fam(h) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None, hand=None, dial=0.0, sag=0.30, ring=0.0, coil=True):
        """ring: the whole thing trembles."""
        if M is None:
            self.root.matrix_world = self.h.matrix_world = FAR
            self.cord.set()
            return
        M = M @ tr((0.0012 * S(ring * 61), 0, 0.0010 * S(ring * 83)))
        self.root.matrix_world = M
        X = M @ self.HK @ tr((0, 0, 0.0016 * abs(S(ring * 47)))) if hand is None else hand
        self.h.matrix_world = X
        self.wheel.rotation_euler.y = dial
        if coil:
            a = M @ (V3((-0.060, -0.050, -0.135)) if self.wall else V3((-0.106, 0.05, 0.030)))
            b = X @ V3((0.100, 0, 0.012))
            self.cord.set(a, b, sag, (M.to_3x3() @ V3((-0.1, -0.10 if self.wall else 0, -1 if self.wall else 0))).normalized(), (X.to_3x3() @ V3((1.0, 0, 0.2))).normalized())
        else:
            self.cord.set()


def RND(w, h, r, k):
    """A rectangle with round corners, half sizes w and h."""
    out = []
    for cx, cz, a0 in ((w - r, h - r, 0), (-w + r, h - r, PI / 2), (-w + r, -h + r, PI), (w - r, -h + r, 1.5 * PI)):
        out += [(cx + r * C(a0 + PI / 2 * i / k), cz + r * S(a0 + PI / 2 * i / k)) for i in range(k + 1)]
    return out


def VD_digits(name, m, d, a, i):
    """The digit seen through a hole of the dial."""
    o = K.text(name + "_n", str((i + 1) % 10), 0.0135, m["af_dark"], (0.051 * C(a), -0.0046, 0.051 * S(a)), (PI / 2, 0, 0), d, 0.0002)
    return [o]


class Coil:
    """A curly cord between two points."""
    T, K_, R = 46, 9, 5                                         # turns, points in a turn, sides

    def __init__(self, m, name, key="af_yeld"):
        self.n = self.T * self.K_
        n, r = self.n, self.R
        F = [(j * r + a, j * r + (a + 1) % r, (j + 1) * r + (a + 1) % r, (j + 1) * r + a) for j in range(n - 1) for a in range(r)]
        self.o = E.solid(name, np.zeros((n * r, 3)), F, m[key], None, True)
        self.set()

    def set(self, a=None, b=None, sag=0.3, da=None, db=None):
        self.o.hide_render = self.o.hide_viewport = a is None
        if a is None:
            return
        a, b = np.array(a, float), np.array(b, float)
        da, db = np.array(da if da is not None else (0, 0, -1), float), np.array(db if db is not None else (0, 0, -1), float)
        g = np.array((0, 0, -1.0))
        P = [a, a + da * 0.10 + g * sag * 0.55, (a + b) / 2 + g * sag * 1.35, b + db * 0.10 + g * sag * 0.55, b]
        n = self.n
        u = np.linspace(0, 1, n)[:, None]
        c = (1 - u) ** 4 * P[0] + 4 * u * (1 - u) ** 3 * P[1] + 6 * u ** 2 * (1 - u) ** 2 * P[2] + 4 * u ** 3 * (1 - u) * P[3] + u ** 4 * P[4]
        t = np.gradient(c, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
        e1 = np.cross(t, np.array((0.31, 0.95, 0.05)))
        e1 /= np.linalg.norm(e1, axis=1)[:, None] + 1e-9
        e2 = np.cross(t, e1)
        w = 2 * PI * self.T * u
        k = 0.0085 * np.clip(np.minimum(u, 1 - u) * 22, 0, 1)
        h = c + (e1 * np.cos(w) + e2 * np.sin(w)) * k
        q = np.gradient(h, axis=0)
        q /= np.linalg.norm(q, axis=1)[:, None] + 1e-9
        f1 = e1 * np.cos(w) + e2 * np.sin(w)
        f1 -= q * (f1 * q).sum(1)[:, None]
        f1 /= np.linalg.norm(f1, axis=1)[:, None] + 1e-9
        f2 = np.cross(q, f1)
        v = np.arange(self.R) * 2 * PI / self.R
        V_ = h[:, None] + 0.0022 * (f1[:, None] * np.cos(v)[None, :, None] + f2[:, None] * np.sin(v)[None, :, None])
        self.o.data.vertices.foreach_set("co", V_.astype(np.float32).ravel()), self.o.data.update()


def wire(m, e):
    """The yellow telephone cord in the loft: from its socket by the railing, between the beds and along the wall, under the closet door."""
    z = LZ + 0.006
    P = [V3(q) for q in ((0.52, LY - 0.055, LZ + 0.16), (0.52, LY - 0.075, LZ + 0.03), (0.53, LY - 0.16, z), (0.50, -1.45, z), (0.64, -1.95, z), (0.40, -2.45, z), (0.60, -2.95, z), (0.98, -3.25, z), (1.10, -3.60, z), (1.08, -3.95, z), (1.05, -4.10, z))]
    Q_, n = [], 14
    for i in range(len(P) - 1):                                 # Catmull-Rom: through every point
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for j in range(n):
            t = j / n
            Q_.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    Q_.append(P[-1])
    o = E.tubes("af_wire", [[tuple(q) for q in Q_]], 0.0050, m["af_yel"], e, 10)
    bx("af_sock", (0.52, LY - 0.058, LZ + 0.18), (0.060, 0.022, 0.060), m["af_yel"], e, 0.006)
    return o, Q_


# ---------------------------------------------------------------- the two
class Grey:
    """Somebody in a long coat, a knitted hat down to the scarf and a scarf up to the hat. There is no face to see, and no gap to look into."""

    def __init__(self, m, name, k, wide=1.0, pom=1.0, skirt=True):
        self.nm, self.k = name, k
        g = self.g = BL.Gent(m, name, k, "af_gcoat", "af_gtrou", "bz_grey", 0, 7, skirt)
        for o in fam(g.head):                                   # nothing of the gentleman's own head
            if o.type != "EMPTY" and o.name in bpy.data.objects:
                bpy.data.objects.remove(o)
        for o in fam(g.root):
            if o.type == "MESH" and o.name.startswith(("l_collar", "l_button")):
                o.data.materials[0] = m["af_gcoatd"]
        hc = V3(g.hc)
        r = np.random.default_rng(11)
        # scarf: three loose turns round the neck and the face, then two ends
        W_ = []
        for j, (z, q, tilt) in enumerate(((-0.170, 0.108, 0.10), (-0.112, 0.122, -0.08), (-0.052, 0.124, 0.06), (0.004, 0.121, -0.04))):
            n = 64
            rows = []
            for i in range(n):
                a = 2 * PI * i / n
                c = V3((q * 1.00 * C(a), -0.004 + q * 1.10 * S(a), z + 0.012 * S(a + j) + 0.10 * q * tilt * C(a)))
                o_ = V3((C(a), S(a), 0))
                w = 0.021 + 0.0025 * S(5 * a + j)
                rows.append([tuple(c + o_ * (w * C(b)) + V3((0, 0, 1)) * (0.036 * S(b))) for b in [2 * PI * p / 18 for p in range(18)]])
            W_.append(D.loft(name + "_scf", rows, m["af_gwool"], g.head, cap=False, closed=True))
        self.fill = SA.BY_ball(name + "_in", 1.0, m["af_gcoatd"], g.head, 40, 28)
        self.fill.matrix_local = tr(V3((0, 0.0, -0.05))) @ Matrix.Diagonal((0.108, 0.118, 0.175, 1))
        for o in W_:                                            # (matrix_local is stale right after building)
            o.matrix_basis = tr(hc)
        self.fill.matrix_local = tr(hc + V3((0, 0.0, -0.05))) @ Matrix.Diagonal((0.108, 0.118, 0.175, 1))
        for i, (x, L) in enumerate(((-0.050, 0.46), (0.052, 0.36))):
            f = lambda u, v, x=x, L=L, i=i: (x + 0.075 * (u - 0.5) + 0.010 * np.sin(3 * v + i), -0.150 - 0.018 * np.sin(PI * np.minimum(1, v * 2.2)) - 0.006 * np.sin(6 * u + 4 * v), 1.330 - L * v)    # noqa: E731
            self.ends = getattr(self, "ends", []) + [K.sheet(name + "_end", f, 12, 30, m["af_gwool"], g.root, 0.016)]
        # the hat, right down on the scarf
        q = type("P", (), {})()
        q.h = type("P", (), {})()
        e = self.cap = H.empty(name + "_cap", g.head)
        q.h.head = e
        BA.cap(m, q, "af_gwool", "af_gpom", name + "_hat")
        e.matrix_local = tr(hc + V3((0, -0.006, -0.012))) @ Matrix.Diagonal((1.20, 1.10, 1.12, 1))
        for o in fam(e):                                        # a pompom one can see from across the room
            if o.name.startswith(name + "_hatp"):
                o.matrix_local = tr((0, 0.034, 0.158)) @ Matrix.Scale(1.45 * pom, 4) @ tr((0, -0.034, -0.158)) @ o.matrix_local
        for r_, key in [(q, None) for lg in g.leg for q in lg] + [(h.root, "af_glove") for h in g.hands]:
            for o in fam(r_):                                   # grey gloves, dark boots
                if o.type == "MESH":
                    for i_ in range(len(o.data.materials)):
                        nm = o.data.materials[i_].name
                        o.data.materials[i_] = m[key] if key else m["af_gtrou"] if nm.startswith("af_gtrou") else m["af_gboot"]
        self.objs_ = None
        self.hide()

    def objs(self):
        g = self.g
        if self.objs_ is None:
            L = []
            for r in [g.root, g.head] + [q for lg in g.leg for q in lg] + list(getattr(g, "arms", [])) + [h.root for h in getattr(g, "hands", [])]:
                if hasattr(r, "name"):
                    L += [o for o in fam(r) if o.type != "EMPTY"]
            self.objs_ = list(dict.fromkeys(L))
        return self.objs_

    def set(self, M, ends=True, **kw):
        show(self.ends, ends)
        kw.setdefault("hands", tuple(M @ V3HANG(s, self.k) for s in (-1, 1)))
        self.g.pose(M, **kw)
        self.g.tail()

    def hide(self):
        self.g.pose(FAR, hands=(FAR, FAR))


def V3HANG(s, k):
    """A hanging hand in the figure's frame, without the scale."""
    q = B.grip(V3((s * 0.262, -0.03, 0.80)), V3((0.05 * -s, -0.12, -0.99)), V3((-s * 0.98, 0.05, -0.05)))
    return tr(q.translation * k) @ q.to_3x3().to_4x4()


# ---------------------------------------------------------------- the children and me
def _curls94(p, m, at, r, many, seed, name):
    """A cap of tight curls that keeps clear of the ears and the forehead."""
    q = np.random.default_rng(seed)
    L, W_ = [], []
    while len(L) < many:
        d = q.normal(size=3)
        d /= np.linalg.norm(d)
        c = np.array(at) + d * r * 0.94
        if c[2] < 0.066 + 0.030 * float(np.clip((0.062 - c[1]) / 0.05, 0, 1)):
            continue
        u = np.cross(d, (0.3, 0.2, 0.9))
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        ph, q0, tall, sg = q.uniform(0, 2 * PI), q.uniform(0.005, 0.009), q.uniform(0.003, 0.010), q.choice((-1, 1))
        L.append([tuple(c + u * q0 * C(ph + sg * 0.95 * k) + v * q0 * S(ph + sg * 0.95 * k) + d * tall * k / 8) for k in range(9)]), W_.append(q.uniform(0.0007, 0.0012))
    keep = RU.SKULL
    RU.SKULL = np.array(at)
    try:
        p.hair.append(RU.strands(name, L, W_, m, p.head))
    finally:
        RU.SKULL = keep
    o = lathe(name + "_core", [(r * 0.95 * S(PI * i / 14), -r * 0.95 * C(PI * i / 14)) for i in range(5, 15)], m, p.head, (0, 0, 0), 28, False)
    o.location = at


def me_(m):
    """Me: the babysitter, sixteen, tight dark curls, a striped jumper."""
    p = SK._kid(m, "sit", 1.00, "2", "bz_hair2", "boy", "af_knit", False)
    VI._dress(p, m, "af_knit", SK.JUMP, "af_knitd", 0.0, 0.0, 1.0)
    lathe("sit_nb", [(0.060, 1.296), (0.070, 1.300), (0.074, 1.322), (0.070, 1.336), (0.062, 1.338)], m["af_knitd"], p.g.root, (0, 0.002, 0), 48, False)
    _curls94(p.h, m["bz_hair2"], (0, 0.030, 0.056), 0.098, 1700, 5, "sit_curl")
    SK.benchlegs(p, m, "bz_jean")
    return p


def _pyj(m, name, k, style, hair, fat, curls=False):
    real = VI.VA.Head
    VI.VA.Head = lambda nm, mm, par, hr, st, iris, cu: real(nm, mm, par, hr, style, iris, curls)
    try:
        p = VI._kid(m, name, k, "bz_sk3", "bz_hd3", "bz_nl", "bz_grn", hair, "af_pyj", "af_pyjd", "af_pyj", False)
    finally:
        VI.VA.Head = real
    VI._dress(p, m, "af_pyj", BC.PYJ, "af_pyjd", 0.0, 0.0, fat)
    lathe(name + "_nb", [(0.060, 1.298), (0.070, 1.302), (0.072, 1.318), (0.062, 1.324)], m["af_pyjd"], p.g.root, (0, 0.002, 0), 48, False)
    for i in range(4):
        SA.BY_ball(name + "_bt", 0.0085, m["af_dial"], p.g.root, 16, 12).location = (0, -0.146 + 0.012 * (i == 0), 1.215 - 0.105 * i)
    SK.benchlegs(p, m, "af_pyj")
    return p


def sis_(m):
    return _pyj(m, "june", 0.80, "girl", "bz_hair", 1.04, False)


def bro_(m):
    return _pyj(m, "otis", 0.70, "boy", "bz_hair", 1.10, False)


def mug_(m, name):
    e = H.empty(name)
    lathe(name + "_o", [(0.0001, 0.0), (0.036, 0.0), (0.040, 0.004), (0.041, 0.086), (0.0395, 0.090), (0.0365, 0.086), (0.035, 0.006), (0.0001, 0.005)], m["af_mug"], e, (0, 0, 0), 40, False)
    lathe(name + "_c", [(0.0001, 0.0740), (0.0362, 0.0740)], m["af_cocoa"], e, (0, 0, 0), 32, False)
    D.tube(name + "_h", D.bez([V3((0.038, 0, 0.074)), V3((0.075, 0, 0.082)), V3((0.080, 0, 0.022)), V3((0.038, 0, 0.018))], 20), 0.0055, m["af_mug"], e)
    e.matrix_world = FAR
    return e


class Clock:
    """The clock on the post over the telephone. set(hour)."""

    def __init__(self, m):
        import school as SC
        r = self.root = H.empty("af_clk")
        n0 = set(bpy.data.objects.keys())
        self.go = SC.clockface(m, r, (0, 0, 0), 0.118)
        self.root.location = (POST.x, LY - 0.022, 2.195)
        del n0
        self.set(8.2)

    def set(self, hour=8.2):
        self.go(float(hour))


class Stand:
    """A small round table in the loft with an empty place on it, where the other telephone belongs."""

    def __init__(self, m):
        e = self.e = H.empty("af_std")
        e.location = (0.27, -1.21, LZ)
        lathe("af_stdt", [(0.0001, 0.470), (0.148, 0.470), (0.155, 0.462), (0.148, 0.446), (0.0001, 0.446)], m["af_q2"], e, (0, 0, 0), 56)
        lathe("af_stdl", [(0.0001, 0.446), (0.020, 0.446), (0.026, 0.30), (0.018, 0.10), (0.095, 0.012), (0.095, 0.0), (0.0001, 0.0)], m["af_beamz"], e, (0, 0, 0), 32)
        n = 60
        P = [(0.0, 0.0)] + [((0.104 + 0.007 * abs(S(9 * PI * i / n))) * C(2 * PI * i / n), (0.104 + 0.007 * abs(S(9 * PI * i / n))) * S(2 * PI * i / n)) for i in range(n)]
        E.solid("af_doily", [(x, y, 0.4722) for x, y in P], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], m["af_pillow"], e, False)
        bx("af_pad", (-0.060, 0.045, 0.4785), (0.075, 0.100, 0.010), m["af_paper"], e, 0.001)
        o = lathe("af_pen", [(0.0001, 0.0), (0.0030, 0.012), (0.0032, 0.105), (0.0001, 0.106)], m["af_yel"], e, (0, 0, 0), 10)
        o.rotation_euler, o.location = (PI / 2, 0, 0.5), (-0.070, 0.085, 0.4870)
        self.all = [o for o in fam(e) if o.type != "EMPTY"]

    def set(self, on=True):
        show(self.all, True)


class Puddle:
    """Melted snow under a boot."""

    def __init__(self, m):
        e = self.e = H.empty("af_puddle")
        r = np.random.default_rng(4)
        for j, (cx, cy, R) in enumerate(((0.0, 0.0, 0.115), (0.16, 0.05, 0.045), (-0.13, 0.07, 0.032), (0.05, 0.13, 0.020))):
            n = 56
            a = 2 * PI * np.arange(n) / n
            q = R * (1 + 0.13 * np.sin(2 * a + r.uniform(0, 6)) + 0.09 * np.sin(3 * a + r.uniform(0, 6)))
            P = np.stack([cx + q * np.cos(a), cy + 0.72 * q * np.sin(a), 0 * a], 1)
            E.solid("af_puddle_", np.concatenate([[[cx, cy, 0.0]], P]), [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], m["af_wet"], e, False)
        self.set()

    def set(self, M=None):
        self.e.matrix_world = FAR if M is None else M


# ---------------------------------------------------------------- tracks in the snow
class Tracks:
    """Prints of boots. set([(matrix, size)...]): each one lies in the plane of its matrix (z out of the snow), the toe toward +Y."""

    def __init__(self, m, n=90):
        self.n = n
        k = 26
        P = []
        for i in range(k):
            a = 2 * PI * i / k
            y = 0.150 * S(a)
            w = 0.052 * (1 + 0.16 * S(a) - 0.22 * math.exp(-((y + 0.030) / 0.040) ** 2))
            P.append((w * C(a), y, 0.0))
        self.p = np.array(P)
        self.k = k
        self.o = E.solid("af_tracks", np.zeros((n * k, 3)), [tuple(range(j * k, j * k + k)) for j in range(n)], m["af_print"], None, False)
        self.set()

    def set(self, items=()):
        self.o.hide_render = self.o.hide_viewport = not items
        if not items:
            return
        V_ = np.full((self.n, self.k, 3), -400.0)
        for i, (M, s) in enumerate(items[:self.n]):
            q = np.array(M)
            V_[i] = (self.p * s) @ q[:3, :3].T + q[:3, 3]
        self.o.data.vertices.foreach_set("co", V_.astype(np.float32).ravel()), self.o.data.update()


def trail():
    """Both tracks: out of the window in the roof, straight down it, round the corner and to the front door. A list of (metres, matrix)."""
    out = []
    for who, (dy, st, sz) in enumerate(((-0.20, 0.52, 1.06), (0.22, 0.46, 0.94))):
        y0 = sum(SKY) / 2 + dy
        n, u = V3((-AP, 0, W)).normalized(), V3((W, 0, AP)).normalized()
        P = [(up_(-1, z, y0 + 0.02 * S(3 * z), 0.40), n) for z in np.linspace(SKZ[0] - 0.10, 0.35, 14)]
        s, i = 0.0, 0
        L = (P[0][0] - P[-1][0]).length
        while s < L:
            c = P[0][0] - u * s
            side = V3((0, (-1) ** i * 0.095, 0))
            c = c + n * (float(snowth(-1, c.y + side.y, c.z / AP)) - 0.40 + 0.030)
            f = -u
            x = f.cross(n)
            out.append((s, tr(c + side) @ Matrix((x, f, n)).transposed().to_4x4(), sz))
            s, i = s + st, i + 1
        # on the ground: a curve from the eaves round the corner to the step
        G_ = [V3(q) for q in ((-W - 0.55, y0, 0), (-W - 0.95 - 0.35 * who, y0 + 1.4, 0), (-W - 1.05 - 0.4 * who, 1.2, 0), (-W - 0.85 - 0.45 * who, 4.2, 0), (-2.9, 6.9 + 0.55 * who, 0), (0.2, 7.5 + 0.6 * who, 0),
                              (1.75 + 0.34 * who, 6.9, 0), (1.72 + 0.36 * who, 5.55, 0))]
        c = []
        for i_ in range(len(G_) - 1):
            a, b, q, d = G_[max(0, i_ - 1)], G_[i_], G_[i_ + 1], G_[min(len(G_) - 1, i_ + 2)]
            c += [0.5 * ((2 * b) + (q - a) * t + (2 * a - 5 * b + 4 * q - d) * t * t + (3 * b - a - 3 * q + d) * t ** 3) for t in np.linspace(0, 1, 40, endpoint=False)]
        l = np.concatenate([[0], np.cumsum([(c[i_ + 1] - c[i_]).length for i_ in range(len(c) - 1)])])
        g = 0.15
        while g < l[-1]:
            j = min(len(c) - 2, int(np.searchsorted(l, g)))
            f = (c[j + 1] - c[j]).normalized()
            x = f.cross(V3((0, 0, 1)))
            p = c[j] + x * ((-1) ** i * 0.095)
            out.append((L + g, tr((p.x, p.y, GZ + 0.012)) @ Matrix((x, f, V3((0, 0, 1)))).transposed().to_4x4(), sz))
            g, i = g + st * 1.25, i + 1
    return out

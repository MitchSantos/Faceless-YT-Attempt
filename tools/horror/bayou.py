"""EP47, the rougarou: a cabin on stilts over black water, one window with a sill, thirteen small things, and what has to count them.
World: the window wall is the plane y = 0; the kitchen lies at y < 0, the porch at 0.1 < y < 2.0 (floor z = 0), the water beyond at z = WZ. x = 0 is the window's middle."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import bengal as B
import birch as BI
import breizh as BZ
import detail as D
import eier as X
import eire as E
import gloam as Z
import hag as H
import marsh as MS
import loch as LO
import ruban as RU
import timber as TI
import umi as U
import village as V
import wheat as W
import wolf as WF
from barbe import fam, show

PI, S, C, V3 = math.pi, math.sin, math.cos, Vector
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, 0, -90))
WZ = -1.62                                                      # the water
SZ, SY = 0.955, 0.150                                           # the outer sill: top, middle
WX, W0, W1 = 0.47, 0.97, 1.80                                   # window: half width, bottom, top
DX, DW, DH = -1.20, 0.40, 2.02                                  # door: middle, half width, height
TX, TY, TZ = 0.62, -1.75, 0.76                                  # the table
CLK = (0.86, -0.045, 1.62)                                      # the clock
STEP = 0.062                                                    # from one penny to the next


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def bx(name, c, s, m, par=None, bevel=0.004, r=(0, 0, 0)):
    o = V.box(name, c, s, m, bevel, r)
    o.parent = par
    return o


def lathe(name, prof, m, par=None, at=(0, 0, 0), n=40, cap=True):
    return D.loft(name, [[(at[0] + C(a) * q, at[1] + S(a) * q, at[2] + z) for a in [2 * PI * i / n for i in range(n)]] for q, z in prof], m, par, cap=cap)


def penny_x(k):
    """Where the k-th thing lies on the sill, 0 .. 12."""
    return (k - 6) * STEP


def mats():
    m = TI.mats()
    M = D.mat
    m.update(
        board=U._wood("j_board", (0.135, 0.150, 0.125), (0.075, 0.085, 0.072), "x", 3.4, 0.5), lap=U._wood("j_lap", (0.170, 0.165, 0.150), (0.085, 0.082, 0.076), "x", 3.0, 0.8), deck=U._wood("j_deck", (0.150, 0.132, 0.110), (0.070, 0.060, 0.050), "y", 3.2, 0.8),
        trim=U._wood("j_trim", (0.360, 0.375, 0.330), (0.190, 0.195, 0.170), "x", 4.0, 0.5), trimv=U._wood("j_trimv", (0.360, 0.375, 0.330), (0.190, 0.195, 0.170), "z", 4.0, 0.5), door=U._wood("j_door", (0.105, 0.150, 0.150), (0.055, 0.078, 0.080), "z", 3.4, 0.6),
        floor=U._wood("j_floor", (0.170, 0.115, 0.070), (0.085, 0.056, 0.036), "y", 3.0, 0.4), table=U._wood("j_table", (0.250, 0.150, 0.080), (0.120, 0.068, 0.036), "x", 3.6, 0.35), pile=U._wood("j_pile", (0.110, 0.098, 0.080), (0.045, 0.040, 0.034), "z", 3.0, 1.0),
        tin=M("j_tin", (0.150, 0.140, 0.128), 0.45, (0.170, 0.095, 0.055), 2.4, 0.5), iron=M("j_iron", (0.022, 0.022, 0.023), 0.45, (0.050, 0.030, 0.020), 30, 0.2), cream=M("j_cream", (0.560, 0.520, 0.420), 0.4, (0.470, 0.430, 0.330), 6), ink=M("j_ink", (0.015, 0.014, 0.013), 0.6),
        copper=M("j_copper", (0.620, 0.245, 0.105), 0.30, (0.340, 0.130, 0.062), 55, 0.25), copperd=M("j_copperd", (0.330, 0.145, 0.075), 0.42, (0.150, 0.078, 0.048), 70, 0.3), pearl=M("j_pearl", (0.800, 0.770, 0.700), 0.18, (0.640, 0.660, 0.640), 40), hole=M("j_hole", (0.02, 0.02, 0.02), 0.9),
        egg=M("j_egg", (0.520, 0.310, 0.190), 0.55, (0.430, 0.235, 0.135), 60, 0.08), egg2=M("j_egg2", (0.620, 0.440, 0.310), 0.55, (0.520, 0.340, 0.225), 60, 0.08), pulp=M("j_pulp", (0.250, 0.255, 0.245), 1.0, (0.175, 0.180, 0.172), 60, 0.6),
        mud=M("j_mud", (0.060, 0.048, 0.034), 0.32, (0.030, 0.025, 0.019), 5, 0.9), cyp=TI._bark("j_cyp", (0.125, 0.112, 0.092), (0.045, 0.040, 0.034), 12, 1.0), knee=M("j_knee", (0.105, 0.085, 0.064), 0.8, (0.045, 0.038, 0.030), 12, 0.8),
        spmoss=W._translucent(M("j_moss", (0.225, 0.245, 0.200), 0.95, (0.140, 0.160, 0.130), 9)), leafc=W._translucent(M("j_leaf", (0.060, 0.100, 0.040), 0.6, (0.040, 0.070, 0.030), 5)), duck=M("j_duck", (0.110, 0.170, 0.055), 0.7, (0.070, 0.115, 0.040), 60, 0.2),
        hide_=M("j_skin", (0.060, 0.050, 0.044), 0.48, (0.026, 0.022, 0.020), 70, 0.8), talon=M("j_talon", (0.030, 0.024, 0.020), 0.22, (0.110, 0.085, 0.060), 30), pelt=M("j_pelt", (0.030, 0.027, 0.021), 0.75, (0.075, 0.067, 0.048), 90), jar=X.eggform and D.mat("j_jar", (0.12, 0.17, 0.14), 0.15),
        bean=M("j_bean", (0.230, 0.040, 0.028), 0.35, (0.140, 0.024, 0.018), 50), cuff=M("j_cuff", (0.200, 0.260, 0.270), 0.95, (0.140, 0.185, 0.195), 160, 0.4), thread=M("j_thread", (0.60, 0.62, 0.58), 0.9), young=D.mat("j_young", (0.560, 0.330, 0.230), 0.5, (0.470, 0.250, 0.170), 26, 0.1),
        shirtp=TI.plaid("j_plaid", (0.185, 0.060, 0.040), (0.040, 0.050, 0.052), 0.070), jeans=M("j_jeans", (0.060, 0.072, 0.090), 0.95, (0.040, 0.048, 0.062), 120, 0.3), hatf=M("j_hat", (0.170, 0.140, 0.100), 0.95, (0.105, 0.086, 0.062), 40, 0.4), greyb=M("j_grey", (0.250, 0.225, 0.195), 0.7, (0.130, 0.110, 0.092), 90),
    )
    BI._metal(m["tin"], 0.5), BI._metal(m["copper"], 0.85), BI._metal(m["copperd"], 0.7), BI._metal(m["iron"], 0.6)
    m["bulb"], m["bulbh"] = V.emit("j_bulb", (1.0, 0.66, 0.34), 7.0)
    m["pane"], m["paneh"] = TI.Q.pane("j_pane", 0.05) if hasattr(TI, "Q") else __import__("station").pane("j_pane", 0.05)
    m["lit"], m["lith"] = V.emit("j_lit", (1.0, 0.60, 0.26), 2.2)
    m["water"] = None
    m["egg3"] = M("j_egg3", (0.250, 0.100, 0.042), 0.35, (0.150, 0.055, 0.024), 60, 0.25)
    m["ringm"] = M("j_ring", (0.420, 0.440, 0.390), 0.8)
    m["bootm"] = M("j_bootm", (0.030, 0.023, 0.016), 0.42, (0.115, 0.080, 0.050), 5, 1.4)
    m["glassp"], m["phoneb"] = V.emit("j_scr", (0.05, 0.11, 0.12), 1.0)[0], M("j_phone", (0.020, 0.020, 0.022), 0.25)
    m["phonet"] = V.emit("j_scrt", (0.85, 0.95, 0.90), 1.3)[0]
    return m


# ---------------------------------------------------------------- the cabin
class Cabin:
    """Kitchen, window wall, porch, roof and piles in one place."""

    def __init__(self, m, rng, sc):
        e = self.root = H.empty("j_cabin")
        X0, X1, Y0, HH = -2.15, 2.15, -3.7, 2.55
        self.m = m
        holes = [(-WX, WX, W0, W1), (DX - DW, DX + DW, 0.0, DH)]

        def rows(z0, dz, y, th, mt, nm, lean, gap):
            k = 0
            while z0 + k * dz < HH - 0.01:
                a, b = z0 + k * dz, min(HH, z0 + (k + 1) * dz)
                cuts, x = [], X0
                for h0, h1, g0, g1 in sorted(holes):
                    if b > g0 + 0.005 and a < g1 - 0.005:
                        cuts.append((x, h0)), (x := h1)
                cuts.append((x, X1))
                for p, q in cuts:
                    if q - p > 0.02:
                        bx(nm, ((p + q) / 2, y, (a + b) / 2), (q - p, th, dz - gap), mt, e, 0.004, (lean, 0, 0))
                k += 1
        rows(0.0, 0.118, 0.0, 0.030, m["board"], "j_in", 0.0, 0.004)
        rows(-0.12, 0.150, 0.062, 0.030, m["lap"], "j_out", 0.10, -0.012)
        bx("j_core", ((X0 - WX) / 2 - 0.0, 0.03, -0.06), (0.02, 0.02, 0.02), m["dark"], e)
        # the window: trim inside and outside, two sashes, sill
        for y, t in ((-0.030, 0.030), (0.092, 0.030)):
            for s in (-1, 1):
                bx("j_wt", (s * (WX + 0.055), y, (W0 + W1) / 2), (0.110, t, W1 - W0 + 0.02), m["trimv"], e)
            bx("j_wt", (0, y - 0.004 * (1 if y < 0 else -1), W1 + 0.060), (2 * WX + 0.30, t + 0.006, 0.120), m["trim"], e)
        for s in (-1, 1):
            bx("j_jamb", (s * (WX + 0.008), 0.032, (W0 + W1) / 2), (0.016, 0.120, W1 - W0), m["trimv"], e, 0.002)
        bx("j_head", (0, 0.032, W1 + 0.008), (2 * WX, 0.120, 0.016), m["trim"], e, 0.002)
        bx("j_sill", (0, 0.145, SZ - 0.022), (2 * WX + 0.26, 0.230, 0.044), m["trim"], e, 0.006, (0.0, 0, 0))
        bx("j_sillin", (0, -0.060, SZ - 0.012), (2 * WX + 0.26, 0.130, 0.036), m["trim"], e, 0.006)
        bx("j_apron", (0, -0.030, SZ - 0.080), (2 * WX + 0.14, 0.026, 0.100), m["trim"], e, 0.004)
        mid = (W0 + W1) / 2
        self.sash = H.empty("j_sash", e)
        for par, z0, z1, y in ((e, mid - 0.015, W1, 0.058), (self.sash, W0, mid + 0.020, 0.018)):
            for s in (-1, 1):
                bx("j_stile", (s * (WX - 0.024), y, (z0 + z1) / 2), (0.046, 0.032, z1 - z0), m["trimv"], par, 0.004)
            for z in (z0 + 0.024, z1 - 0.018):
                bx("j_rail", (0, y, z), (2 * WX - 0.09, 0.032, 0.046 if z < z0 + 0.03 else 0.034), m["trim"], par, 0.004)
            bx("j_munt", (0, y, (z0 + z1) / 2), (0.018, 0.022, z1 - z0 - 0.08), m["trimv"], par, 0.003)
            g = D.obj("j_glass", _quad(-WX + 0.04, WX - 0.04, z0 + 0.04, z1 - 0.03, y), m["pane"], par, False)
            g.visible_shadow = False
        # the door, hinged on the side away from the window
        for s in (-1, 1):
            bx("j_dt", (DX + s * (DW + 0.05), -0.030, DH / 2), (0.100, 0.030, DH), m["trimv"], e)
        bx("j_dt", (DX, -0.034, DH + 0.055), (2 * DW + 0.24, 0.036, 0.110), m["trim"], e)
        self.hinge = H.empty("j_hinge", e, (DX - DW, 0.03, 0))
        for k in range(5):
            bx("j_dl", (0.078 + 0.160 * k, 0, DH / 2), (0.157, 0.036, DH - 0.02), m["door"], self.hinge, 0.005)
        for z in (0.28, 1.02, 1.72):
            bx("j_db", (DW, -0.028, z), (2 * DW - 0.06, 0.022, 0.110), m["door"], self.hinge, 0.005)
        lathe("j_knob", [(0.004, 0), (0.026, 0.004), (0.028, 0.018), (0.012, 0.030), (0.010, 0.045)], m["brass"] if "brass" in m else m["copperd"], self.hinge, (0, 0, 0)).matrix_local = tr((2 * DW - 0.07, -0.062, 1.0)) @ rot(-PI / 2, 4, "X")
        # room: floor, side walls, back wall, ceiling
        for k in range(28):
            bx("j_fl", (X0 + 0.077 + 0.154 * k, Y0 / 2, -0.020), (0.151, -Y0 + 0.05, 0.040), m["floor"], e, 0.004)
        for s, x in ((-1, X0), (1, X1)):
            for k in range(22):
                bx("j_side", (x, Y0 / 2, 0.059 + 0.118 * k), (0.030, -Y0, 0.114), m["board"], e, 0.004)
            bx("j_sideo", (x + s * 0.045, Y0 / 2, HH / 2), (0.040, -Y0 + 0.1, HH + 0.1), m["lap"], e)
        for k in range(22):
            bx("j_back", (0, Y0, 0.059 + 0.118 * k), (X1 - X0, 0.030, 0.114), m["board"], e, 0.004)
        bx("j_ceil", (0, Y0 / 2, HH + 0.02), (X1 - X0 + 0.1, -Y0 + 0.1, 0.04), m["board"], e)
        # porch: boards with gaps you can see the water through, posts, rail
        self.gapx = 0.0
        for k in range(29):
            y = 0.155 + 0.0690 * k
            bx("j_deck", (rng.uniform(-0.01, 0.01), y, -0.022 + rng.uniform(-0.002, 0.002)), (4.9, 0.058, 0.040), m["deck"], e, 0.005, (0, 0, rng.uniform(-0.002, 0.002)))
        for x in (-2.35, -0.62, 1.05, 2.35):
            bx("j_joist", (x, 1.05, -0.090), (0.075, 2.0, 0.095), m["pile"], e, 0.006)
        for x in (-2.35, -1.95 + 0.0, 1.55, 2.35):
            bx("j_post", (x, 2.02, 1.10), (0.095, 0.095, 2.35), m["pile"], e, 0.010)
        for a, b in ((-2.35, 2.35),):
            for z in (0.42, 0.80):
                bx("j_rails", ((a + b) / 2, 2.05, z), (b - a, 0.045, 0.085), m["deck"], e, 0.008)
        for x in (-2.3, -0.65, 1.05, 2.3):                      # piles down into the water
            for y in (2.0, 0.05, -1.8, -3.6):
                W_ = [(0.105, -3.2), (0.105, -1.7), (0.098, -1.0), (0.095, -0.10)]
                lathe("j_pile", [(q * rng.uniform(0.92, 1.08), z) for q, z in W_], m["pile"], e, (x + rng.uniform(-0.03, 0.03), y, 0), 18)
        for y in (0.05, -1.8, -3.6):
            bx("j_beam", (0, y, -0.115), (4.7, 0.13, 0.15), m["pile"], e, 0.008)
        # roof: tin, over the house and lower over the porch
        for a, b, z0, z1 in ((2.55, 0.05, 2.12, 2.62), (0.10, -1.9, 2.62, 3.45), (-1.9, -4.0, 3.45, 2.60)):
            def f(u, v, a=a, b=b, z0=z0, z1=z1):
                return -2.65 + 5.3 * u, a + (b - a) * v, z0 + (z1 - z0) * v + 0.016 * np.abs(np.sin(u * 5.3 * 24)) ** 0.5
            V.grid("j_roof", 520, 8, f, m["tin"]).parent = e
        for s in (-1, 1):                                       # gables
            D.loft("j_gable", [[(s * 2.19 + q, 0.05, 2.5), (s * 2.19 + q, -1.9, 3.42), (s * 2.19 + q, -3.8, 2.5)] for q in (-0.02, 0.02)], m["lap"], e)
        bx("j_pbeam", (0, 2.02, 2.30), (4.9, 0.10, 0.13), m["pile"], e)
        # the kitchen: table, two chairs, a shelf, a stove in the corner, the lamp over the table
        t = self.table = H.empty("j_tab", e, (TX, TY, 0))
        for k in range(5):
            bx("j_tt", (0, -0.30 + 0.150 * k, TZ - 0.016), (1.24, 0.147, 0.032), m["table"], t, 0.004)
        for x in (-0.54, 0.54):
            for y in (-0.30, 0.30):
                bx("j_tl", (x, y, 0.365), (0.062, 0.062, 0.73), m["table"], t, 0.006)
        bx("j_ta", (0, -0.31, 0.685), (1.05, 0.024, 0.09), m["table"], t), bx("j_ta", (0, 0.31, 0.685), (1.05, 0.024, 0.09), m["table"], t)
        for sh, y in ((1.52, -3.60),):
            bx("j_shelf", (-0.3, y, sh), (1.9, 0.20, 0.030), m["table"], e)
            for k in range(8):
                x = -1.15 + 0.235 * k
                lathe("j_jars", [(0.004, 0), (0.046, 0.002), (0.050, 0.012), (0.050, 0.110), (0.040, 0.128), (0.042, 0.150), (0.004, 0.152)], (m["bean"], m["cream"], m["egg"], m["leafc"])[k % 4], e, (x, y + 0.01, sh + 0.015), 26)
        bx("j_stove", (-1.45, -3.25, 0.42), (0.75, 0.62, 0.84), m["iron"], e, 0.02), bx("j_stovet", (-1.45, -3.25, 0.855), (0.80, 0.66, 0.03), m["iron"], e, 0.008)
        lathe("j_kettle", [(0.004, 0), (0.090, 0.004), (0.100, 0.05), (0.080, 0.120), (0.034, 0.150), (0.004, 0.155)], m["tin"], e, (-1.55, -3.2, 0.87))
        D.tube("j_cord", [V3((TX, TY, HH)), V3((TX, TY, 1.94))], 0.0035, m["ink"], e)
        lathe("j_shade", [(0.020, 1.94), (0.034, 1.93), (0.150, 1.80), (0.154, 1.795), (0.146, 1.798), (0.030, 1.915)], m["tin"], e, (TX, TY, 0), 48, cap=False)
        lathe("j_globe", [(0.004, 1.795), (0.026, 1.805), (0.034, 1.835), (0.024, 1.870), (0.014, 1.895), (0.004, 1.897)], m["bulb"], e, (TX, TY, 0), 24)
        self.lamp = BZ.lamp("j_lamp", "POINT", (1.0, 0.70, 0.42), 0.0, 0.05)
        self.lamp.matrix_world = tr((TX, TY, 1.74))
        # the clock beside the window
        c = self.clock = H.empty("j_clock", e, CLK)
        c.rotation_euler = (PI / 2, 0, 0)                       # its face looks to -Y
        lathe("j_ck", [(0.004, 0.0), (0.128, 0.0), (0.134, 0.010), (0.130, 0.030), (0.120, 0.034), (0.118, 0.024)], m["iron"], c, n=72, cap=False)
        lathe("j_cf", [(0.121, 0.020), (0.004, 0.0205)], m["cream"], c, n=72)
        for k in range(12):
            a = PI / 2 - 2 * PI * (k + 1) / 12
            import car as K
            K.text("j_num", str(k + 1), 0.030, m["ink"], (0.094 * C(a), 0.094 * S(a) - 0.0105, 0.0215), (0, 0, 0), c)
        for k in range(60):
            a = 2 * PI * k / 60
            bx("j_tick", (0.114 * C(a), 0.114 * S(a), 0.0212), (0.006 if k % 5 else 0.009, 0.0012 if k % 5 else 0.0026, 0.0008), m["ink"], c, 0.0).rotation_euler = (0, 0, a)
        self.hh, self.mh = H.empty("j_hh", c, (0, 0, 0.026)), H.empty("j_mh", c, (0, 0, 0.029))
        bx("j_hand", (0, 0.030, 0), (0.0062, 0.070, 0.0014), m["ink"], self.hh, 0.0005), bx("j_hand", (0, 0.042, 0), (0.0040, 0.100, 0.0014), m["ink"], self.mh, 0.0005)
        lathe("j_hub", [(0.006, 0.024), (0.006, 0.032), (0.001, 0.033)], m["ink"], c, n=20)

    def set(self, hours=0.0, door=0.0, sash=0.0, lamp=20.0):
        """hours after midnight on the clock; door 0..1; sash 0..1 raised."""
        self.hh.rotation_euler, self.mh.rotation_euler = (0, 0, -2 * PI * hours / 12), (0, 0, -2 * PI * hours)
        self.hinge.rotation_euler = (0, 0, -1.75 * door)
        self.sash.location = (0, 0, 0.385 * sash)
        self.lamp.data.energy = lamp
        self.m["bulbh"].inputs["Emission Strength"].default_value = 0.05 + 7.0 * min(1.0, lamp / 12.0)


def _quad(x0, x1, z0, z1, y):
    import bmesh
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))])
    return bm


# ---------------------------------------------------------------- the swamp
def cypress(rng, m, x, y, h, r, moss, sc, k):
    """A bald cypress: a trunk that swells into a skirt of roots at the water, a flat crown, grey beards of moss."""
    ph, n, rows = rng.uniform(0, 6), 40, []
    lean = V3((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), 0))
    for j in range(34):
        u = j / 33
        z = -0.6 + (h + 0.6) * u ** 1.5
        q = r * (1 - 0.62 * u) + r * 1.5 * math.exp(-max(0, z) / 0.62)
        f = 0.34 * math.exp(-max(0, z) / 0.9)
        rows.append([(C(a) * q * (1 + f * S(7 * a + ph) + 0.05 * S(13 * a + 2 * ph)) + lean.x * z, S(a) * q * (1 + f * S(7 * a + ph) + 0.05 * S(13 * a + 2 * ph)) + lean.y * z, z) for a in [2 * PI * i / n for i in range(n)]])
    e = H.empty("j_tree", None, (x, y, WZ))
    D.loft("j_trunk", rows, m["cyp"], e)
    limbs, tufts = [], []
    for i in range(k):
        z = h * rng.uniform(0.42, 0.97)
        a, ln = rng.uniform(0, 2 * PI), h * rng.uniform(0.18, 0.34) * (1.15 - 0.4 * z / h)
        p0 = V3((lean.x * z, lean.y * z, z))
        p1 = p0 + V3((C(a) * ln * 0.5, S(a) * ln * 0.5, 0.06 * h * rng.uniform(0.2, 1.0)))
        p2 = p0 + V3((C(a) * ln, S(a) * ln, 0.05 * h * rng.uniform(-0.3, 1.0)))
        limbs.append((p0, p1, p2))
        for q in range(4):
            u = rng.uniform(0.35, 1.0)
            tufts.append(D.bez([p0, p1, p2], 12)[int(12 * u)])
    for a, b, c in limbs:
        D.tube("j_limb", D.bez([a, b, c], 10), r * 0.16, m["cyp"], e)
    W.scatter("j_mossd", rng.choice(moss), [(p.x, p.y, p.z - 0.02, rng.uniform(0.7, 1.7) * h / 7, rng.uniform(0, 6.28)) for p in tufts if rng.random() < 0.62]).parent = e
    return e, [e.matrix_basis @ p for p in tufts]


class Swamp:
    def __init__(self, m, rng, sc):
        self.root = H.empty("j_swamp")
        w = LO.water()
        w.location.z, w.parent = WZ, self.root
        self.water = w
        mb = w.data.materials[0]
        mb.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.010, 0.016, 0.010, 1)
        mossm = [MS.moss_mesh(rng, m["spmoss"], 210, q) for q in (0.9, 1.4)]
        spots = [(-3.4, 5.2, 7.5, 0.24), (3.3, 6.4, 8.5, 0.28), (-1.4, 11.5, 9.0, 0.30), (5.8, 11.0, 9.5, 0.33), (-6.6, 9.5, 8.6, 0.30), (1.9, 16.5, 9.4, 0.34), (-4.6, 18.0, 10.0, 0.36), (8.5, 19.0, 9.6, 0.34), (-10.5, 17.0, 10, 0.36),
                 (4.6, 24.0, 10.5, 0.36), (-1.2, 27.0, 11, 0.38), (-8.0, 28.0, 10.5, 0.38), (12.5, 28.0, 11, 0.38), (-15, 27, 11, 0.4), (-4.4, 1.4, 8.0, 0.26), (4.9, 0.8, 8.4, 0.28), (-5.6, -4.5, 9, 0.30), (6.4, -5.5, 9.5, 0.32), (0.5, -9.5, 10, 0.34), (-9.5, -10, 10, 0.34), (10, -11, 10, 0.34), (4.5, -15, 11, 0.36), (-4.5, -16, 11, 0.36)]
        tops = []
        for x, y, h, r in spots:
            _, t = cypress(rng, m, x, y, h, r, mossm, sc, 11)
            tops += t
        sprig = MA_bush(rng, m)
        W.scatter("j_crown", sprig, [(p.x, p.y, p.z, rng.uniform(1.0, 1.9), rng.uniform(0, 6.28)) for p in tops]).parent = self.root
        knees = []
        for x, y, h, r in spots:
            for _ in range(7):
                a, d = rng.uniform(0, 6.28), rng.uniform(0.7, 1.7)
                knees.append((x + C(a) * d, y + S(a) * d, WZ - 0.10, rng.uniform(0.6, 1.5), rng.uniform(0, 6.28)))
        k_ = lathe("j_knee_one", [(0.115, 0.0), (0.085, 0.10), (0.060, 0.22), (0.045, 0.30), (0.022, 0.345), (0.003, 0.352)], m["knee"], None, n=16)
        me = k_.data
        bpy.data.objects.remove(k_)
        W.scatter("j_knees", me, [q for q in knees if not (abs(q[0]) < 2.6 and -4 < q[1] < 2.6)]).parent = self.root
        # duckweed in rafts, and the far wall of trees
        dk = []
        for _ in range(16):
            cx, cy, R_ = rng.uniform(-8, 8), rng.uniform(2.8, 16), rng.uniform(0.6, 2.2)
            for _ in range(int(240 * R_)):
                a, q = rng.uniform(0, 6.28), R_ * rng.random() ** 0.7
                dk.append((cx + C(a) * q * 1.6, cy + S(a) * q * 0.6, WZ + 0.004, rng.uniform(0.6, 1.4), rng.uniform(0, 6.28)))
        o = lathe("j_dk_one", [(0.001, 0.0), (0.021, 0.001), (0.021, 0.003), (0.001, 0.004)], m["duck"], None, n=8)
        me = o.data
        bpy.data.objects.remove(o)
        W.scatter("j_duckw", me, dk).parent = self.root
        for i in range(70):
            a = 2 * PI * i / 70 + rng.uniform(-0.03, 0.03)
            R_ = rng.uniform(36, 48)
            h = rng.uniform(8, 14)
            V.grid("j_far", 14, 10, lambda u, v, a=a, R_=R_, h=h: (C(a) * R_ - S(a) * (u - 0.5) * 7 * (1 - 0.55 * v), S(a) * R_ + C(a) * (u - 0.5) * 7 * (1 - 0.55 * v), WZ - 0.2 + h * v * (0.75 + 0.25 * np.sin(u * 9 + i))), m["cyp"]).parent = self.root
        # the bank under the porch, and the penny in it
        V.grid("j_bank", 120, 120, lambda u, v: (-2.6 + 5.2 * u, -3.4 + 6.6 * v, WZ - 0.22 + 0.46 * np.exp(-(((u - 0.55) / 0.30) ** 2 + ((v - 0.52) / 0.26) ** 2) ** 1.4) + 0.030 * V.nz(u * 5.2, v * 6.6, 2.2, 3) + 0.012 * V.nz(u * 5.2, v * 6.6, 9.0, 5)), m["mud"]).parent = self.root
        self.flies = E.Specks("j_fly", 60, V.emit("j_flym", (0.75, 1.0, 0.30), 4.0)[0], 0.012, 5, 1.0)
        r = np.random.default_rng(8)
        self.fp, self.fq = np.stack([r.uniform(-7, 7, 60), r.uniform(3.5, 16, 60), r.uniform(WZ + 0.3, 1.8, 60)], 1), r.uniform(0, 6.28, (60, 4))

    def set(self, t, fly=1.0):
        q = self.fq
        P = self.fp + np.stack([0.5 * np.sin(0.41 * t + q[:, 0]), 0.4 * np.sin(0.33 * t + q[:, 1]), 0.25 * np.sin(0.52 * t + q[:, 2])], 1)
        on = (np.sin(1.1 * t + 3 * q[:, 3]) > 0.45) & (np.arange(60) < 60 * fly)
        P[~on, 2] = -300
        self.flies.set(P, 0.0)


def bank(x, y):
    """Height of the mud under the porch."""
    u, v = (x + 2.6) / 5.2, (y + 3.4) / 6.6
    a = np.array([0.0])
    return float(WZ - 0.22 + 0.46 * math.exp(-(((u - 0.55) / 0.30) ** 2 + ((v - 0.52) / 0.26) ** 2) ** 1.4) + 0.030 * V.nz(a + u * 5.2, a + v * 6.6, 2.2, 3)[0] + 0.012 * V.nz(a + u * 5.2, a + v * 6.6, 9.0, 5)[0])


def MA_bush(rng, m):
    """A spray of feathery cypress needles."""
    import bmesh
    bm = bmesh.new()
    for _ in range(150):
        a, z = rng.uniform(0, 6.28), rng.uniform(-0.10, 0.24)
        d = V3((C(a), S(a), rng.uniform(-0.25, 0.35))).normalized()
        p = V3((C(a) * rng.uniform(0, 0.16), S(a) * rng.uniform(0, 0.16), z))
        q, s = p + d * rng.uniform(0.14, 0.34), d.cross(V3((0, 0, 1))).normalized() * rng.uniform(0.010, 0.022)
        bm.faces.new([bm.verts.new(v) for v in (p - s * 0.4, p + s * 0.4, (p + q) / 2 + s, q, (p + q) / 2 - s)])
    me = bpy.data.meshes.new("j_sprig")
    bm.to_mesh(me), bm.free()
    me.materials.append(m["leafc"])
    return me


# ---------------------------------------------------------------- what lies on the sill
def penny(name, m, par=None):
    """An old cent, a little larger than life (the lens is close): rim, a wreath of dots, a worn face."""
    e = H.empty(name, par)
    R_ = 0.0215
    lathe(name + "_c", [(0.001, 0.0), (R_ - 0.001, 0.0), (R_, 0.0008), (R_, 0.0032), (R_ - 0.0008, 0.0040), (R_ - 0.0024, 0.0040), (R_ - 0.0030, 0.0031), (0.001, 0.0031)], m["copper"], e, n=48)
    dots = [((R_ - 0.0056) * C(2 * PI * i / 26), (R_ - 0.0056) * S(2 * PI * i / 26)) for i in range(26)]
    V_, F_ = [], []
    for x, y in dots:
        b = len(V_)
        V_ += [(x - 0.0009, y - 0.0009, 0.0031), (x + 0.0009, y - 0.0009, 0.0031), (x + 0.0009, y + 0.0009, 0.0031), (x - 0.0009, y + 0.0009, 0.0031), (x, y, 0.0038)]
        F_ += [(b + i, b + (i + 1) % 4, b + 4) for i in range(4)]
    for k, (w, h, x, y) in enumerate(((0.0060, 0.0080, 0, 0.0020), (0.0085, 0.0040, 0, -0.0066))):    # a head, worn to a bump
        b, n = len(V_), 16
        V_ += [(x + C(2 * PI * i / n) * w, y + S(2 * PI * i / n) * h, 0.0031) for i in range(n)] + [(x + C(2 * PI * i / n) * w * 0.7, y + S(2 * PI * i / n) * h * 0.7, 0.0039) for i in range(n)]
        F_ += [(b + i, b + (i + 1) % n, b + n + (i + 1) % n, b + n + i) for i in range(n)] + [tuple(b + n + i for i in range(n))]
    E.solid(name + "_d", V_, F_, m["copperd"], e, False)
    return e


def button(name, m, par=None):
    """A pearl button with four holes and an end of thread."""
    e = H.empty(name, par)
    lathe(name + "_b", [(0.001, 0.0), (0.0150, 0.0), (0.0172, 0.0010), (0.0172, 0.0034), (0.0150, 0.0044), (0.0118, 0.0036), (0.001, 0.0032)], m["pearl"], e, n=44)
    for x in (-1, 1):
        for y in (-1, 1):
            lathe(name + "_h", [(0.0017, 0.0033), (0.0001, 0.00335)], m["hole"], e, (x * 0.0036, y * 0.0036, 0), 12)
    D.tube(name + "_t", D.bez([V3((-0.0036, -0.0036, 0.0036)), V3((0, 0, 0.0052)), V3((0.0036, 0.0036, 0.0036)), V3((0.012, 0.010, 0.0062)), V3((0.021, 0.006, 0.0015))], 16), 0.00045, m["thread"], e)
    return e


class Row:
    """Thirteen things on the sill. set(k, slid 0..1, lift): each slides 26 mm towards the water when it has been counted."""

    def __init__(self, m):
        r = random.Random(4)
        self.p = [penny(f"n_p{k}", m) for k in range(13)]
        self.b = button("n_b", m)
        self.ring = lathe("n_ring", [(0.0195, 0.0), (0.0195, 0.0004), (0.0225, 0.0004), (0.0225, 0.0)], m["ringm"])      # the clean edge of a penny that is gone
        self.r = [(r.uniform(0, 6.28), r.uniform(-0.004, 0.004), r.uniform(-0.006, 0.006)) for _ in range(13)]

    def at(self, k, slid=0.0, neat=0.0):
        a, dx, dy = self.r[k]
        return V3((penny_x(k) + dx * (1 - neat), SY - 0.028 + 0.040 * slid + dy * (1 - neat), SZ + 0.0003))

    def set(self, count, slid=None, last=None, neat=0.0):
        """count: how many pennies lie there; slid: list; last: "button" puts the button on the thirteenth place."""
        for k, e in enumerate(self.p):
            e.matrix_world = tr(self.at(k, slid[k] if slid else 0, neat)) @ rot(self.r[k][0], 4, "Z") if k < count else FAR
        self.b.matrix_world = tr(self.at(12, slid[12] if slid else 0, neat)) @ rot(0.5, 4, "Z") if last else FAR

    def mark(self, on):
        self.ring.matrix_world = tr(self.at(12) + V3((0, 0, 0.0002))) if on else FAR

    def hide(self):
        self.mark(False)
        for e in (*self.p, self.b):
            e.matrix_world = FAR


# ---------------------------------------------------------------- the one who counts
class Paw(B.Hand):
    """A man's hand gone wrong: long, black, hairy to the knuckles, with claws. Wrist at the origin, fingers +Z, palm -Y; half a metre of arm behind it."""

    def __init__(self, name, m, s):
        self.claws = None
        super().__init__(name, m["hide_"], m["talon"], s=s, size=1.42, long=1.20, thin=1.06, knob=0.34, arm=0.36)
        n, rows = 10, 9
        self.cn, self.cr = n, rows
        F_ = []
        for q in range(5):
            b = q * n * rows
            F_ += [(b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i) for j in range(rows - 1) for i in range(n)]
        self.claws = E.solid(name + "_claw", np.zeros((5 * n * rows, 3)), F_, m["talon"], self.root)
        self.last = None
        self.set((0.2, 0.2, 0.2, 0.2), 0.2)
        # fur: thick on the arm, thin on the back of the hand
        r = np.random.default_rng(6 if s > 0 else 7)
        N = 15000
        z = np.where(r.random(N) < 0.86, r.uniform(-0.50, -0.02, N), r.uniform(-0.02, 0.075, N))
        a = r.uniform(0, 2 * PI, N)
        up = np.sin(a)
        keep = (z < -0.055) | (up > 0.35)
        z, a = z[keep], a[keep]
        N = len(z)
        rx, ry = np.interp(z, (-0.50, -0.30, -0.10, -0.04, 0.03, 0.08), (0.066, 0.058, 0.040, 0.034, 0.044, 0.050)), np.interp(z, (-0.50, -0.30, -0.10, -0.04, 0.03, 0.08), (0.060, 0.050, 0.032, 0.024, 0.021, 0.018))
        nr = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        P = np.stack([np.cos(a) * rx, np.sin(a) * ry, z], 1)
        L = np.interp(z, (-0.50, -0.10, -0.03, 0.08), (0.075, 0.062, 0.030, 0.012)) * r.uniform(0.6, 1.2, N)
        cl = np.stack([WF._noise(P, 34, k) for k in (1, 2, 3)], 1) * 0.5
        d = np.array((0, 0, 0.80)) + nr * 0.42 + cl + r.normal(size=(N, 3)) * 0.12
        d /= np.linalg.norm(d, axis=1)[:, None]
        sd = np.cross(d, nr)
        sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9
        w = (0.0010 + 0.010 * L)[:, None] * sd
        mid, tip = P + d * (0.5 * L)[:, None] + nr * (0.08 * L)[:, None], P + d * L[:, None] - nr * (0.10 * L)[:, None]
        vs = np.concatenate([P - w, P + w, mid - 0.7 * w, mid + 0.7 * w, tip])
        i = np.arange(N)
        fs = np.concatenate([np.stack([i, i + N, i + 3 * N, i + 2 * N], 1)]).tolist() + np.stack([i + 2 * N, i + 3 * N, i + 4 * N], 1).tolist()
        self.fur = E.solid(name + "_fur", vs, fs, m["pelt"], self.root, False)
        lathe(name + "_armc", [(0.030, -0.06), (0.040, -0.12), (0.054, -0.30), (0.062, -0.50), (0.020, -0.53)], m["pelt"], self.root, n=24)

    def set(self, curl, thumb=0.0):
        super().set(curl, thumb)
        if self.claws is None:
            return
        n, NA = len(self.me.vertices), self.NA
        v = np.empty(n * 3, np.float32)
        self.me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3).astype(float)
        out, self.tips = [], []
        for q in range(5):
            if q < 4:
                b, k = q * self.NS * NA, self.NS
            else:
                k, b = 30, n - 30 * NA
            ring = lambda j: v[b + j * NA:b + (j + 1) * NA].mean(0)    # noqa: E731, B023
            p, d = ring(k - 5), ring(k - 5) - ring(k - 9)
            d /= np.linalg.norm(d)
            pal = np.array((0, -1.0, 0)) if q < 4 else np.array((-self.s * 0.5, -0.8, 0))
            dn = pal - d * (pal @ d)
            c4 = ring(k - 9) - ring(k - 13)
            bend = np.cross(np.cross(c4, d), d)
            dn = -bend / np.linalg.norm(bend) if np.linalg.norm(bend) > 1e-7 else dn / np.linalg.norm(dn)
            sd = np.cross(d, dn)
            self.tips.append(V3(p + d * 0.0337 + dn * 0.017))
            for j in range(self.cr):
                u = j / (self.cr - 1)
                c = p - d * 0.004 + d * 0.046 * u * (1 - 0.18 * u) + dn * 0.017 * u ** 2
                rr = 0.0076 * (1 - u) ** 0.75 + 0.0003
                aa = 2 * PI * np.arange(self.cn) / self.cn
                out.append(c[None] + rr * (np.cos(aa)[:, None] * sd[None] * 0.75 + np.sin(aa)[:, None] * dn[None] * 1.15))
        self.claws.data.vertices.foreach_set("co", np.concatenate(out).astype(np.float32).ravel())
        self.claws.data.update()


def point(h, at, F, n, q=0):
    """The hand (its curl already set) with the claw of finger q on a place."""
    R = B.grip(V3((0, 0, 0)), V3(F), V3(n))
    h.place(tr(V3(at) - R.to_3x3() @ h.tips[q]) @ R)


class Beast(WF.Wolf):
    """The rougarou: a wolf that stands up. Black, wet, moss in its coat."""

    def __init__(self, sc, m):
        super().__init__(sc, 72000, 11, ((0.012, 0.011, 0.009), (0.040, 0.037, 0.027), (0.105, 0.098, 0.066)), 1.30)
        self.hand = {k: Paw("jpaw_" + k, m, s) for k, s in (("l", -1), ("r", 1))}
        for k in (3, 4):                                        # upright pupils, looking straight ahead
            o, c, _ = self.bits[k]
            self.bits[k] = (o, np.array((0.6982, math.copysign(0.0470, c[1]), 0.9630)), (0.42, 0.95, 1.30))
        for k in (0, 1):
            o, c, _ = self.bits[k]
            self.bits[k] = (o, c, (0.92, 0.92, 0.72))
        ix = [WF.NAMES.index(f"F{q}{j}") for q in "LR" for j in (1, 2, 3)]
        self.fore = self.w[:, ix].sum(1) > 0.45                 # upright it has arms, not front legs

    def stand(self, x, y, heading, t, up=62.0, look=(0.0, 0.0), jaw=0.0, eyes=1.0, s=1.42, z=0.0, eye=(1.0, 0.42, 0.05)):
        """Upright on its hind legs. look: (yaw, pitch) of the face from level, in degrees."""
        self.eye_b.inputs["Emission Color"].default_value = (*eye, 1)
        self.pose(x, y, heading, gait="stand", pitch=math.radians(up), look=(look[0], look[1] - up), jaw=jaw, eyes=eyes, s=s, t=t, z=z)
        n = len(self.me.vertices)
        v = np.empty(n * 3, np.float32)
        self.me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        v[self.fore] = v[~self.fore & (self.rest[:, 2] > 0.5)].mean(0)
        self.me.vertices.foreach_set("co", v.ravel())
        self.me.update()

    def gone(self):
        self.pose(0, 0, 0, z=-90, gait="stand")
        for h in self.hand.values():
            h.place()


# ---------------------------------------------------------------- uncle Remy, his eggs, my hands
def remy(m):
    g = TI.Logger(dict(m, wool1=m["shirtp"], pants=m["jeans"], band=m["pearl"]), "remy", 1.10, "wool1", "pants", "felt", "hatf", "greyb", 0.95, 31, 9000)
    e = H.empty("remy_moss", g.head)                            # what he has caught on his hat, walking home
    r = random.Random(3)
    L = []
    for _ in range(46):
        a = r.uniform(-0.2, 1.3)
        p = V3((0.150 * C(a), 0.004 + 0.165 * S(a), 0.055)) + V3(tuple(g.hc))
        ln = r.uniform(0.05, 0.17)
        L.append([p + V3((r.uniform(-0.006, 0.006) + 0.012 * S(5 * u + a * 7) * u, 0.010 * S(4 * u + a * 5) * u, 0.010 * S(PI * min(1, u * 2)) - ln * u)) for u in [j / 9 for j in range(10)]])
    for q in L:
        D.tube("remy_mo", q, 0.0011, m["spmoss"], e)
    g.moss = e
    return g


def egg(name, m, k=0, par=None):
    n = 36
    rows = []
    for j in range(26):
        q, z = X.eggform(0.004 + 0.992 * j / 25)
        rows.append([(C(2 * PI * i / n) * q, S(2 * PI * i / n) * q, z) for i in range(n)])
    e = H.empty(name, par)
    D.loft(name + "_s", rows, m["egg3" if k == 12 else "egg" if k % 3 else "egg2"], e)
    return e


class Carton:
    """A grey pulp box for a dozen, open. Origin: middle of its floor; the long side along X. seat(k) is where egg k stands."""
    P_ = 0.0545

    def __init__(self, m):
        r = self.root = H.empty("n_carton")
        L, W_ = 6 * self.P_ + 0.026, 2 * self.P_ + 0.026

        def f(u, v):
            x, y = (u - 0.5) * L, (v - 0.5) * W_
            cx, cy = np.clip(np.round(x / self.P_ - 0.5), -3, 2) + 0.5, np.clip(np.round(y / self.P_ - 0.5), -1, 0) + 0.5
            d = np.hypot(x - cx * self.P_, y - cy * self.P_) / (self.P_ / 2)
            z = 0.006 + 0.036 * np.clip((d - 0.42) / 0.62, 0, 1) ** 1.4
            edge = np.minimum(L / 2 - np.abs(x), W_ / 2 - np.abs(y))
            return x, y, np.where(edge < 0.006, 0.040, z)
        V.grid("n_cart", 210, 84, f, m["pulp"]).parent = r
        for s in (-1, 1):
            bx("n_cw", (0, s * W_ / 2, 0.020), (L, 0.004, 0.042), m["pulp"], r, 0.001), bx("n_cw", (s * L / 2, 0, 0.020), (0.004, W_, 0.042), m["pulp"], r, 0.001)
        li = H.empty("n_lid", r, (0, W_ / 2 + 0.001, 0.042))
        li.rotation_euler = (1.95, 0, 0)
        bx("n_lt", (0, -W_ / 2, 0.036), (L - 0.01, W_ - 0.012, 0.004), m["pulp"], li, 0.002)
        for s in (-1, 1):
            bx("n_ls", (s * (L / 2 - 0.003), -W_ / 2, 0.018), (0.004, W_, 0.036), m["pulp"], li, 0.001), bx("n_ls", (0, -W_ / 2 + s * (W_ / 2 - 0.002), 0.018), (L, 0.004, 0.036), m["pulp"], li, 0.001)
        self.lid = li
        self.eggs = [egg(f"n_egg{k}", m, k) for k in range(13)]
        self.r = [(random.Random(k).uniform(-0.12, 0.12), random.Random(k + 40).uniform(-0.12, 0.12), k * 1.3) for k in range(13)]

    def seat(self, k):
        return tr(((k % 6 - 2.5) * self.P_, (0.5 - k // 6) * self.P_, 0.0085)) @ rot(self.r[k][0], 4, "X") @ rot(self.r[k][1], 4, "Y")

    def set(self, M, n, hand=None, shut=False):
        """n eggs in the box; hand: {k: matrix} for the ones that are elsewhere."""
        self.root.matrix_world = M or FAR
        self.lid.rotation_euler = (0.02 if shut else 1.95, 0, 0)
        for k, e in enumerate(self.eggs):
            e.matrix_world = hand[k] if hand and k in hand else M @ self.seat(k) if M and k < min(n, 12) else FAR


class Cuff:
    """My sleeve: a blue-grey flannel cuff, open at the side, with one pearl button that hangs by a thread."""

    def __init__(self, name, m, s, more=0.0):
        h = self.h = B.Hand(name, m["young"], m["nail"], s=s, arm=0.14, size=0.92, thin=1.0, knob=0.04)
        rows = []
        for j in range(56):
            u = j / 55
            r = 0.0335 + 0.012 * min(1, u * 6) ** 0.7 + 0.012 * u
            q = 0.0026 * S(u * 25 + 1.3 * S(u * 8)) * min(1, u * 5)
            rows.append([(C(a) * (r + q * (0.6 + 0.4 * C(2 * a + u * 6))), S(a) * (r + q) * 0.90, -0.062 - (0.46 + more) * u) for a in [2 * PI * i / 64 for i in range(64)]])
        D.loft(name + "_sleeve", rows, m["cuff"], h.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
        D.loft(name + "_cf", [[(C(a) * r, S(a) * r * 0.90, z) for a in [2 * PI * i / 48 for i in range(48)]] for r, z in ((0.0360, -0.112), (0.0378, -0.110), (0.0372, -0.050), (0.0350, -0.046), (0.0330, -0.050), (0.0322, -0.108))], m["cuff"], h.root, cap=False)
        self.btn = button(name + "_btn", m, h.root)
        self.btn.matrix_local = tr((s * -0.012, 0.0345, -0.080)) @ rot(-PI / 2 - 0.05, 4, "X")

    def place(self, M=None, button_=True):
        self.h.place(M)
        show(fam(self.btn), button_ and M is not None)

    def set(self, *a):
        self.h.set(*a)


def phone(m):
    """Maw-Maw is on speaker. Lies on its side, screen up, top edge to the left. Origin: its middle, underneath."""
    import car as K
    e = H.empty("n_phone")
    bx("n_ph", (0, 0, 0.0045), (0.152, 0.074, 0.009), m["phoneb"], e, 0.0035)
    bx("n_phs", (0, 0, 0.0091), (0.144, 0.067, 0.0006), m["glassp"], e, 0.0002)
    K.text("n_pht", "Maw-Maw", 0.0210, m["phonet"], (0, 0.006, 0.0098), (0, 0, 0), e)
    K.text("n_pht", "speaker  04:12", 0.0095, m["phonet"], (0, -0.018, 0.0098), (0, 0, 0), e)
    return e


def prints(m, seed=7):
    """Mud on the porch in the morning: big feet with claws, from the water to the window and back."""
    r, items = random.Random(seed), []
    for k, (x, y, a) in enumerate(((0.10, 0.52, 3.2), (-0.18, 0.60, 3.0), (0.34, 0.72, 0.5), (0.02, 0.95, 0.3), (0.42, 1.12, 0.4), (0.10, 1.42, 0.2), (0.52, 1.58, 0.35), (0.22, 1.86, 0.25), (-0.40, 1.10, 3.1), (-0.62, 1.55, 3.0))):
        for dx, dy, q in ((0, 0, 0.056), (0.012, -0.050, 0.040), (-0.052, 0.074, 0.024), (-0.018, 0.092, 0.026), (0.020, 0.092, 0.026), (0.054, 0.072, 0.023)):
            items.append((x + C(a) * dx - S(a) * dy, y + S(a) * dx + C(a) * dy, q * r.uniform(0.9, 1.1), a))
        for _ in range(9):
            items.append((x + r.uniform(-0.16, 0.16), y + r.uniform(-0.16, 0.16), r.uniform(0.003, 0.012), 0))
    V_, F_ = [], []
    for x, y, q, a in items:
        b, n = len(V_), 14
        V_ += [(x + C(2 * PI * i / n) * q * r.uniform(0.86, 1.1), y + S(2 * PI * i / n) * q * r.uniform(0.9, 1.15), 0.0004) for i in range(n)] + [(x + C(2 * PI * i / n) * q * 0.7, y + S(2 * PI * i / n) * q * 0.75, 0.0045) for i in range(n)]
        F_ += [(b + i, b + (i + 1) % n, b + n + (i + 1) % n, b + n + i) for i in range(n)] + [tuple(b + n + i for i in range(n))]
    return E.solid("j_prints", V_, F_, m["mud"], None, True)


def lying(x, y, z, turn=0.0):
    """Matrix for an egg on its side."""
    return tr((x, y, z + 0.0225)) @ rot(turn, 4, "Z") @ rot(PI / 2, 4, "X") @ tr((0, 0, -0.027))

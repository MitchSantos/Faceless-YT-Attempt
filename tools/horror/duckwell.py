"""EP108: a small mint house and its garden, my room, a lake, a church that is put over the house, a well under my room, an egg with a light in it, and what was in the last parcel.
Outside is the origin (the front of the house looks towards -Y), my room lies at x = 60 with the well below it. The place seen from far above has its own set, at the origin too. Metres.
Coral red belongs to the light in the egg and to what he ties round his parcels. Yellow comes only with the last parcel."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import askew as AK
import barbe as A
import basso as BS_
import bazyl as BA
import belle as BL
import bengal as B
import birch as BI
import biscuit as BC
import breizh as BZ
import canot as CN
import car as K
import detail as D
import dresser as DR
import eire as E
import gamp as GM_
import ginkgo as GK
import gott as GT
import gumnut as GN
import gloam as GM
import hag as H
import haricot as HC
import khlong as KH
import lea as LE
import marche as MC
import ruban as RU
import salar as SA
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
HW, HD, HE, HR = 5.0, 4.2, 2.55, 4.75                           # the house: width, depth, eaves, ridge
DX0, DX1, DH = -0.52, 0.52, 2.06                                # its door
RX, RW, RD, RH = 60.0, 1.85, 3.5, 2.5                           # my room: half its width, depth, height; y from 0
WC, WR, WZ = V3((60.0, 1.72, 0.0)), 1.46, -7.0                  # the well: centre, radius, the water
POST = V3((-2.30, -3.10, 0.0))                                  # the post box
CHY = 21.0                                                      # the far wall of the church


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def _egg(name):
    """A shell with a light somewhere inside: brightest where one looks straight in, a little darker heart in the middle of it."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p, N, ln = GM_.nd(m)
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (0.430, 0.520, 0.500, 1), 0.38
    lw, pw, mu, tc, no, mx, rp, m2 = N("LayerWeight"), N("Math"), N("Math"), N("TexCoord"), N("TexNoise"), N("Mix"), N("ValToRGB"), N("Math")
    lw.inputs["Blend"].default_value = 0.5
    pw.operation, mu.operation, m2.operation = "POWER", "MULTIPLY", "MULTIPLY_ADD"
    sb = N("Math")
    sb.operation, sb.inputs[0].default_value = "SUBTRACT", 1.0
    ln(lw.outputs["Facing"], sb.inputs[1]), ln(sb.outputs[0], pw.inputs[0])
    pw.inputs[1].default_value = 1.55
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 46.0, 4
    ln(tc.outputs["Object"], no.inputs["Vector"])
    m2.inputs[1].default_value, m2.inputs[2].default_value = 0.50, 0.72
    ln(no.outputs["Fac"], m2.inputs[0])
    m3 = N("Math")
    m3.operation = "MULTIPLY"
    ln(pw.outputs[0], m3.inputs[0]), ln(m2.outputs[0], m3.inputs[1]), ln(m3.outputs[0], mu.inputs[0])
    mu.inputs[1].default_value = 0.0
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.80, 0.020, 0.012, 1), (1.0, 0.150, 0.070, 1)
    ln(pw.outputs[0], rp.inputs[0]), ln(rp.outputs[0], p.inputs["Emission Color"]), ln(mu.outputs[0], p.inputs["Emission Strength"])
    return m, mu.inputs[1]


def _water(name, ripple, col, k, most):
    """khlong's water, in another colour, and the haze over it only as thick as it should be."""
    real = KH.BI.air
    KH.BI.air = lambda m, *a: real(m, k, most)
    try:
        q = KH.water(name, ripple)
    finally:
        KH.BI.air = real
    q[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
    return q


def mats():
    m = AK.mats()
    n, g = D.mat, Q.gloss
    # the house
    m["dw_wall"] = VD.stripes("dw_wall", [(0.330, 0.520, 0.470), (0.270, 0.440, 0.400)], 0.170, "Z", 0.8, 0.001)
    m["dw_wally"] = VD.stripes("dw_wally", [(0.300, 0.475, 0.430), (0.245, 0.405, 0.366)], 0.170, "Z", 0.8, 0.001)
    m["dw_trim"], m["dw_door"], m["dw_doord"] = n("dw_trim", (0.700, 0.720, 0.720), 0.6, (0.630, 0.650, 0.655), 30, 0.08), n("dw_door", (0.105, 0.080, 0.210), 0.5, (0.085, 0.064, 0.175), 30, 0.08), n("dw_doord", (0.060, 0.046, 0.120), 0.6)
    m["dw_roof"] = BZ.blocks("dw_roof", (0.115, 0.115, 0.170), (0.160, 0.160, 0.220), (0.050, 0.050, 0.080), 0.26, 0.17, 0.5, True, 0.010, 0.85)
    m["dw_snow"], m["dw_snow2"] = n("dw_snow", (0.640, 0.700, 0.760), 0.92, (0.580, 0.640, 0.715), 3.0, 0.25), n("dw_snow2", (0.600, 0.660, 0.740), 0.92, (0.520, 0.590, 0.690), 1.2, 0.35)
    m["dw_stone"] = n("dw_stone", (0.250, 0.265, 0.290), 0.9, (0.170, 0.182, 0.205), 7, 0.6)
    m["dw_post"], m["dw_tin"] = U._wood("dw_post", (0.250, 0.225, 0.200), (0.140, 0.125, 0.112), "z", 5.0, 0.6), g(n("dw_tin", (0.105, 0.080, 0.210), 0.35), 0.32, 0.5)
    m["dw_water"], m["_wave"], m["_rip"] = _water("dw_water", 0.05, (0.012, 0.040, 0.052), 0.016, 0.85)
    m["dw_wat2"], m["_wave2"], m["_rip2"] = _water("dw_wat2", 0.06, (0.010, 0.044, 0.056), 0.002, 0.2)
    for i, c in enumerate(((0.80, 0.84, 1.0), (1.0, 0.80, 0.60))):
        q = V.emit(f"dw_win{i}", c, 1.0)
        m[f"dw_win{i}"], m[f"_win{i}"] = q[0], q[1].inputs["Emission Strength"]
    # my room
    m["dw_papx"], m["dw_papy"] = (VD.stripes("dw_pap" + ax.lower(), [(0.430, 0.560, 0.560), (0.500, 0.620, 0.620), (0.430, 0.560, 0.560), (0.380, 0.360, 0.560)], 0.360, ax, 0.05, 0.0) for ax in "XY")
    m["dw_ceil"], m["dw_floor"] = n("dw_ceil", (0.560, 0.600, 0.610), 0.95, (0.510, 0.550, 0.560), 5, 0.05), BC.boards("dw_floor", (0.270, 0.200, 0.155), (0.160, 0.112, 0.084))
    m["dw_wood"], m["dw_woodz"] = U._wood("dw_wood", (0.400, 0.300, 0.220), (0.260, 0.185, 0.130), "x", 4.0, 0.2), U._wood("dw_woodz", (0.400, 0.300, 0.220), (0.260, 0.185, 0.130), "z", 4.0, 0.2)
    m["dw_lamp"], m["dw_lampi"] = g(n("dw_lamp", (0.060, 0.230, 0.240), 0.35), 0.3, 0.5), n("dw_lampi", (0.720, 0.740, 0.720), 0.6)
    m["dw_bulb"], m["_bulbw"] = (lambda q: (q[0], q[1].inputs["Emission Strength"]))(V.emit("dw_bulb", (1.0, 0.84, 0.66), 1.0))
    m["dw_curt"] = VD.stripes("dw_curt", [(0.330, 0.300, 0.520), (0.400, 0.370, 0.590)], 0.10, "Y", 0.2, 0.0)
    m["dw_day"], m["_day"] = (lambda q: (q[0], q[1].inputs["Emission Strength"]))(V.emit("dw_day", (0.72, 0.84, 1.0), 1.0))
    m["_dayc"] = m["dw_day"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
    m["dw_tim"], m["dw_scr"] = g(n("dw_tim", (0.620, 0.660, 0.660), 0.4), 0.3, 0.4), g(n("dw_scr", (0.020, 0.040, 0.044), 0.2), 0.12, 0.5)
    m["dw_seg"], m["_seg"] = (lambda q: (q[0], q[1].inputs["Emission Strength"]))(V.emit("dw_seg", (0.40, 1.0, 0.86), 1.0))
    m["dw_quilt"] = BC.patch("dw_quilt", [(0.300, 0.270, 0.500), (0.360, 0.520, 0.520), (0.560, 0.620, 0.660), (0.120, 0.270, 0.310), (0.420, 0.400, 0.600)])
    m["dw_sheet"] = n("dw_sheet", (0.640, 0.680, 0.700), 0.9, (0.580, 0.620, 0.645), 30, 0.2)
    # stone, glass
    m["dw_block"] = GN.tonemat("dw_block", 0.86, 0.25)
    m["dw_nave"] = BZ.blocks("dw_nave", (0.380, 0.400, 0.440), (0.460, 0.480, 0.520), (0.250, 0.265, 0.300), 0.95, 0.42, 0.4, False, 0.014, 0.9)
    m["dw_pill"] = n("dw_pill", (0.420, 0.440, 0.480), 0.9, (0.350, 0.370, 0.415), 2.0, 0.35)
    m["dw_flag"] = BZ.blocks("dw_flag", (0.220, 0.235, 0.265), (0.290, 0.305, 0.340), (0.110, 0.120, 0.140), 1.10, 0.80, 0.35, True, 0.016, 0.45)
    m["dw_vault"] = n("dw_vault", (0.300, 0.320, 0.370), 0.95, (0.240, 0.260, 0.310), 1.2, 0.2)
    for k in ("dw_nave", "dw_pill", "dw_flag", "dw_vault"):
        BI.air(m[k], 0.011, 0.75)
    m["dw_glass"], m["_glass"], _ = VD.printed("dw_glass", "onlyone_glass.jpg", 1.0)
    m["dw_side"], m["_side"], _ = VD.printed("dw_side", "onlyone_side.jpg", 1.0)
    # his things
    m["dw_egg"], m["_egg"] = _egg("dw_egg")
    m["dw_box"], m["dw_boxi"] = n("dw_box", (0.360, 0.300, 0.235), 0.9, (0.305, 0.250, 0.192), 18, 0.15), n("dw_boxi", (0.270, 0.222, 0.172), 0.95, (0.220, 0.180, 0.140), 18, 0.15)
    m["dw_ribb"] = g(n("dw_ribb", (0.560, 0.062, 0.042), 0.5, (0.480, 0.048, 0.034), 90, 0.10), 0.42, 0.4)
    m["dw_hay"] = GN.tonemat("dw_hay", 0.75, 0.2, 0.2)
    m["dw_back"] = n("dw_back", (0.560, 0.570, 0.560), 0.9, (0.500, 0.512, 0.505), 40, 0.1)
    for k in range(4):
        m[f"dw_card{k}"] = VD.printed(f"dw_card{k}", f"onlyone_card{k}.jpg")[0]
    m["dw_mine"], m["dw_l1"], m["dw_l5"], m["dw_poster"] = (VD.printed(a, b)[0] for a, b in (("dw_mine", "onlyone_back.jpg"), ("dw_l1", "onlyone_label1.jpg"), ("dw_l5", "onlyone_label5.jpg"), ("dw_poster", "onlyone_poster.jpg")))
    import savon as SV
    m["dw_chalk"] = SV.picture("dw_chalk", "onlyone_chalk.png", "uv", 1.0, 0.95, True)
    m["dw_eye"] = SV.picture("dw_eye", "onlyone_eye.jpg", "uv", 1.0, 0.10, False, 0.8)
    m["dw_lid"] = n("dw_lid", (0.330, 0.250, 0.250), 0.75, (0.270, 0.195, 0.200), 3.0, 0.9)
    m["dw_lash"] = n("dw_lash", (0.030, 0.026, 0.030), 0.7)
    # the last parcel
    m["dw_fluff"] = GN.tonemat("dw_fluff", 0.80, 0.18, 0.35)
    m["dw_yel"], m["dw_yeld"] = n("dw_yel", (0.720, 0.430, 0.030), 0.98, (0.600, 0.340, 0.020), 160, 0.5), n("dw_yeld", (0.560, 0.310, 0.018), 0.98, (0.450, 0.240, 0.014), 160, 0.5)
    m["dw_bill"] = g(n("dw_bill", (0.720, 0.215, 0.012), 0.6, (0.620, 0.175, 0.010), 60, 0.15), 0.45, 0.4)
    m["dw_bead"], m["dw_beadw"] = g(n("dw_bead", (0.008, 0.008, 0.010), 0.05), 0.04, 0.8), n("dw_beadw", (0.760, 0.760, 0.740), 0.5)
    # people
    m["dw_lav"], m["dw_lavd"] = n("dw_lav", (0.300, 0.235, 0.520), 0.95, (0.240, 0.185, 0.430), 200, 0.5), n("dw_lavd", (0.200, 0.155, 0.370), 0.95, (0.160, 0.122, 0.300), 200, 0.5)
    m["dw_pant"], m["dw_teal"] = n("dw_pant", (0.080, 0.150, 0.180), 0.95, (0.060, 0.118, 0.145), 200, 0.4), n("dw_teal", (0.060, 0.260, 0.265), 0.95, (0.045, 0.205, 0.212), 200, 0.5)
    m["dw_tinb"], m["dw_rope"] = BI._metal(n("dw_tinb", (0.500, 0.520, 0.540), 0.35, (0.420, 0.440, 0.460), 30, 0.1), 0.9), n("dw_rope", (0.420, 0.360, 0.270), 0.95, (0.300, 0.250, 0.180), 160, 0.9)
    m["dw_bread"], m["dw_lett"], m["dw_apple"] = n("dw_bread", (0.520, 0.360, 0.190), 0.9, (0.600, 0.450, 0.260), 30, 0.3), n("dw_lett", (0.150, 0.360, 0.080), 0.7), g(n("dw_apple", (0.230, 0.420, 0.080), 0.3, (0.300, 0.470, 0.120), 6, 0.0), 0.25, 0.5)
    # seen from far above
    m["dw_land"], m["dw_china"] = GN.tonemat("dw_land", 0.95, 0.10), g(n("dw_china", (0.720, 0.745, 0.760), 0.4), 0.30, 0.5)
    BI.air(m["dw_land"], 0.0010, 0.90)
    m["dw_firf"], m["dw_firn"] = n("dw_firf", (0.050, 0.095, 0.105), 0.9, (0.034, 0.068, 0.078), 1.5, 0.3), n("dw_firn", (0.055, 0.100, 0.110), 0.9, (0.036, 0.070, 0.080), 5, 0.4)
    BI.air(m["dw_firf"], 0.0010, 0.90), BI.air(m["dw_firn"], 0.020, 0.94)
    m["dw_lakef"], m["_wavef"], m["_ripf"] = _water("dw_lakef", 0.02, (0.012, 0.070, 0.105), 0.0010, 0.85)
    return m


# ---------------------------------------------------------------- the egg, the parcels, the cards
class Egg:
    """set(M (stands on its blunt end at the origin), glow 0..), its lamp goes with it."""

    def __init__(self, m, name="dw_egg", r=0.031):
        self.m, self.r = m, r
        z = np.linspace(0, 1, 40)
        prof = [(max(0.0001, r * S(PI * u) ** 0.94 * (1.05 - 0.20 * u) * 1.03), 2.62 * r * (0.5 - 0.5 * C(PI * u))) for u in z]
        self.o = lathe(name, prof, m["dw_egg"], None, (0, 0, 0), 56)
        self.o.visible_shadow = True
        self.li = BZ.lamp(name + "_l", "POINT", (1.0, 0.20, 0.10), 0, r * 1.2)
        self.set()

    def set(self, M=None, glow=0.0, e=1.0, at=None):
        self.o.matrix_world = M if M else FAR
        self.li.data.energy = 0.9 * glow * e if M else 0.0
        self.li.location = V3(at) if at is not None else (M @ V3((0, 0, 1.3 * self.r)) if M else V3((0, 0, -300)))
        if M:
            self.m["_egg"].default_value = 0.05 + 1.35 * glow


def _straws(name, n, r0, m, seed, z=0.0, h=0.05):
    """A nest of paper wool."""
    r = np.random.default_rng(seed)
    a, q = r.uniform(0, 2 * PI, n), r0 * np.sqrt(r.uniform(0.02, 1, n))
    c = np.stack([q * np.cos(a), q * np.sin(a), z + h * (q / r0) ** 2 + r.uniform(-0.012, 0.012, n)], 1)
    d = np.stack([np.cos(a + G2 + r.normal(0, 0.8, n)), np.sin(a + G2 + r.normal(0, 0.8, n)), r.normal(0, 0.35, n)], 1)
    b = r.normal(size=(n, 3))
    b -= d * (b * d).sum(1)[:, None] / (d * d).sum(1)[:, None]
    b /= np.linalg.norm(b, axis=1)[:, None]
    u = np.linspace(-1, 1, 6)
    L = r.uniform(0.025, 0.055, n)
    P = c[:, None] + d[:, None] * (u[None, :, None] * L[:, None, None]) + b[:, None] * ((1 - u ** 2)[None, :, None] * r.uniform(0, 0.022, n)[:, None, None])
    w = np.cross(d, b) * 0.0022
    X = np.stack([P - w[:, None], P + w[:, None]], 2).reshape(-1, 3)
    i = (np.arange(n)[:, None] * 12 + np.arange(5)[None] * 2).ravel()
    F = np.stack([i, i + 1, i + 3, i + 2], 1)
    tone = np.array((0.420, 0.440, 0.420)) * r.uniform(0.75, 1.15, n)[:, None]
    return MC.put(name, GN.tonemesh(name, X, F, np.repeat(tone, 12, 0), m))


class Box:
    """A parcel, its bottom at the origin, its label towards -Y. set(M, open 0..1, ribbon True: tied | False: hanging down)."""

    def __init__(self, m, name, s, h, label):
        r = self.root = H.empty(name)
        self.s, self.h = s, h
        k = 0.010
        bx(name + "_b", (0, 0, k / 2), (s, s, k), m["dw_box"], r, 0.0)
        for i in range(4):
            q = H.empty(name + "_e", r)
            q.matrix_local = rot(i * G2, 4, "Z")
            bx(name + "_w", (0, -s / 2 + k / 2, h / 2 + 0.001), (s - (2 * k + 0.001 if i % 2 else 0.0), k, h - 0.002), m["dw_box"], q, 0.0)
            bx(name + "_i", (0, -s / 2 + k + 0.0015, h / 2 + 0.001), (s - 2 * k - 0.002, 0.002, h - 0.016), m["dw_boxi"], q, 0.0)
        self.fl = []
        for i in range(4):
            q = H.empty(name + "_f", r)
            q.matrix_local = rot(i * G2, 4, "Z") @ tr((0, -s / 2 + 0.004, h + 0.004 + 0.0045 * (i % 2 == 0)))
            f = H.empty(name + "_g", q)
            bx(name + "_p", (0, s * 0.249, 0), (s - 0.008, s * 0.492, 0.004), m["dw_box"], f, 0.0)
            self.fl.append(f)
        VD.leaflet(name + "_l", [(-0.36 * s, -s / 2 - 0.0016, 0.26 * h), (0.36 * s, -s / 2 - 0.0016, 0.26 * h), (0.36 * s, -s / 2 - 0.0016, 0.26 * h + 0.45 * s), (-0.36 * s, -s / 2 - 0.0016, 0.26 * h + 0.45 * s)], [(0, 0), (1, 0), (1, 1), (0, 1)], m[label], r)
        self.tied, self.loose = H.empty(name + "_t", r), H.empty(name + "_u", r)
        w, t = 0.10 * s, 0.0024
        for a in (0.0, G2):                                     # round the box, a bow on top
            q = H.empty(name + "_rq", self.tied)
            q.matrix_local = rot(a, 4, "Z") @ tr((0.40 * s, 0, 0.0004 * (a > 0)))
            for y in (-s / 2 - 0.004, s / 2 + 0.004):
                bx(name + "_r", (0, y, h / 2), (w, t, h + 0.026), m["dw_ribb"], q, 0.0)
            bx(name + "_r", (0, 0, h + 0.0135), (w, s + 0.010, t), m["dw_ribb"], q, 0.0)
        for i, a in enumerate((0.5, 2.4, 3.7, 5.6)):
            P = [V3((0, 0, 0)), V3((0.55, 0.10, 0.34)), V3((1.0, 0.0, 0.26)), V3((0.62, -0.10, 0.03)), V3((0.02, 0, 0.0))] if i in (0, 2) else [V3((0, 0, 0.02)), V3((0.45, 0.05, 0.10)), V3((0.85, 0.0, 0.03)), V3((1.15, 0.05, 0.06))]
            c = D.bez([rot(a, 3, "Z") @ (p * 0.26 * s) + V3((-0.40 * s * 0, 0, h + 0.017)) for p in P], 24)
            n_ = rot(a, 3, "Z") @ V3((0, 1, 0))
            E.solid(name + "_bw", [tuple(p + n_ * (j * w * 0.5)) for p in c for j in (-1, 1)], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(len(c) - 1)], m["dw_ribb"], self.tied)
        r_ = random.Random(len(name) + label.count("5"))
        for i in range(3):                                      # untied: it lies round the box
            P = [V3((-0.52 * s, 0.45 * s, 0.006))] + [V3(((0.80 + 0.12 * S(3 * j + i)) * s * C(2.6 + 0.62 * j + 0.2 * i), (0.80 + 0.10 * C(2 * j + i)) * s * S(2.6 + 0.62 * j + 0.2 * i), 0.004 + 0.012 * abs(S(1.7 * j)))) for j in range(4 + i)]
            if i == 1:
                continue
            c = D.bez(P, 60)
            E.solid(name + "_ls", [tuple(p + V3((0, 0, 0.0) if j < 0 else (0.35 * w * S(9 * u + i), 0.35 * w * C(9 * u), 0.8 * w * abs(C(4 * u + i)) + 0.002))) for u, p in ((q / 60, c[q]) for q in range(len(c))) for j in (-1, 1)], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(len(c) - 1)], m["dw_ribb"], self.loose)
        self.seal = lathe(name + "_s", [(0.0001, 0.010), (0.032, 0.010), (0.044, 0.007), (0.047, 0.001), (0.046, 0.0)], m["dw_ribb"], None, (0, 0, 0), 40)
        self.seal.parent, self.seal.matrix_local = self.tied, tr((0, 0, h + 0.016)) @ Matrix.Scale(s / 0.34, 4)
        self.set()

    def set(self, M=None, open_=0.0, tied=None):
        self.root.matrix_world = M if M else FAR
        for i, f in enumerate(self.fl):
            q = max(0.0, min(1.0, 1.35 * open_ - (0.25 if i % 2 else 0.0)))
            f.rotation_euler.x = (2.35 + 0.18 * S(2.1 * i)) * q
        t = open_ <= 0.0 if tied is None else tied
        for a, on in ((self.tied, t), (self.loose, not t)):
            a.matrix_basis = tr((0, 0, 0)) if on else FAR


def card(m, key, name, w=0.24, back="dw_back"):
    """A big card: the origin is its centre, the writing looks to -Y."""
    h = 1.4 * w
    e = H.empty(name)
    bx(name + "_b", (0, 0, 0), (w, 0.003, h), m["dw_back"], e, 0.0)
    P = [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)]
    VD.leaflet(name + "_f", [(x, -0.0021, z) for x, _, z in P], [(0, 0), (1, 0), (1, 1), (0, 1)], m[key], e)
    if back != "dw_back":
        VD.leaflet(name + "_r", [(-x, 0.0021, z) for x, _, z in P], [(0, 0), (1, 0), (1, 1), (0, 1)], m[back], e)
    e.matrix_world = FAR
    return e


# ---------------------------------------------------------------- the house, its garden
class House:
    """Our house from outside. set(on, door (radians), win: light in the windows, warm 0..1, snow on the roof 0|1)."""

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("dw_house")
        w, d = HW / 2, HD
        o = RI.plate("dw_front", [(-w, 0), (w, 0), (w, HE), (0, HR), (-w, HE)], 0.12, m["dw_wall"], [[(DX0, 0.02), (DX0, DH), (DX1, DH), (DX1, 0.02)]])
        o.parent, o.matrix_local = r, tr((0, 0.06, 0))
        o = RI.plate("dw_back", [(-w, 0), (w, 0), (w, HE), (0, HR), (-w, HE)], 0.12, m["dw_wall"])
        o.parent, o.matrix_local = r, tr((0, d - 0.06, 0))
        mm = dict(m, ak_trim=m["dw_trim"], ak_win=[m["dw_win1"], m["dw_win1"]])
        for s in (-1, 1):
            bx("dw_sidew", (s * (w - 0.06), d / 2, HE / 2), (0.12, d - 0.24, HE), m["dw_wally"], r, 0.0)
            for y in (0.07, d - 0.07):
                bx("dw_cb", (s * (w + 0.010), y, HE / 2), (0.05, 0.17, HE), m["dw_trim"], r, 0.004)
            bx("dw_cb", (s * (w - 0.07), -0.012, HE / 2), (0.15, 0.05, HE), m["dw_trim"], r, 0.004)
            AK._window(r, mm, *sorted((s * 0.98, s * 1.98)), 0.92, 1.98, 0.0)
            q = H.empty("dw_sw", r)
            q.matrix_local = tr((s * w, 2.1, 0)) @ rot(s * G2, 4, "Z")
            AK._window(q, mm, -0.55, 0.55, 0.95, 1.98, 0.0, 1)
        AK._window(r, mm, -0.42, 0.42, 2.95, 3.72, 0.0, 1)
        bx("dw_flr", (0, d / 2, 0.03), (2 * w - 0.24, d - 0.24, 0.10), m["dw_floor"], r, 0.0)
        bx("dw_fnd", (0, d / 2, -0.24), (2 * w - 0.10, d - 0.10, 0.44), m["dw_stone"], r, 0.02)
        for i, (a, b, z) in enumerate(((1.60, 0.62, 0.0), (1.90, 1.02, -0.15))):
            bx("dw_step", (0, -b / 2, z - 0.075 + 0.055), (a, b, 0.15), m["dw_stone"], r, 0.018)
        sl, L = math.atan2(HR - HE, w), math.hypot(HR - HE, w) + 0.42
        self.sn = []
        for s in (-1, 1):
            q = H.empty("dw_rf", r)
            q.matrix_local = tr((0, d / 2, HR + 0.080)) @ rot(s * sl, 4, "Y")
            o = bx("dw_rfp", (0, 0, 0), (L, d + 0.80, 0.10), m["dw_roof"], None, 0.0)
            o.parent, o.matrix_local = q, tr((s * L / 2, 0.003 * s, -0.03 + 0.002 * s))
            for y in (-d / 2 - 0.405, d / 2 + 0.405):
                p = bx("dw_brg", (0, 0, 0), (L, 0.05, 0.19), m["dw_trim"], None, 0.004)
                p.parent, p.matrix_local = q, tr((s * L / 2, y + 0.004 * s, -0.045))

            def drift(u, v, s=s):
                x = 0.02 + (L - 0.02) * u
                y = -d / 2 - 0.39 + (d + 0.78) * v
                e_ = np.clip(np.minimum(np.minimum(v, 1 - v) * (d + 0.78) / 0.16, (1 - u) * L / 0.20), 0, 1) ** 0.5
                return s * x, y, 0.022 + e_ * (0.115 + 0.022 * np.sin(2.1 * x + 1.7 * y) + 0.016 * np.sin(4.3 * y + s))

            self.sn.append(K.sheet("dw_rsn", drift, 60, 80, m["dw_snow"], q, 0.02))
        bx("dw_rdg", (0, d / 2, HR + 0.150), (0.22, d + 0.76, 0.10), m["dw_snow"], r, 0.04)
        bx("dw_chm", (1.35, 2.9, 4.55), (0.50, 0.50, 1.70), m["ak_brick"], r, 0.0), bx("dw_chc", (1.35, 2.9, 5.43), (0.60, 0.60, 0.09), m["dw_stone"], r, 0.01), bx("dw_chs", (1.35, 2.9, 5.52), (0.58, 0.58, 0.10), m["dw_snow"], r, 0.045)
        self.ch = V3((1.35, 2.9, 5.6))
        AK._frame(r, mm, DX0, DX1, 0.10, DH, -0.02, 0.11)
        self.dor = H.empty("dw_dor", r, (DX1 - 0.005, 0.03, 0.09))
        lf = H.empty("dw_dorl", self.dor)
        lf.rotation_euler.z = PI
        BC.door_(lf, dict(m, bi_brass=m["bi_brass"]), "dw_door", DX1 - DX0 - 0.02, DH - 0.10, "dw_dleaf", 0.046)
        # a bit of hall behind it
        for q in (((0, 1.9, 1.24), (2.0, 0.06, 2.4), "dw_papx"), ((-0.98, 0.98, 1.24), (0.06, 1.8, 2.4), "dw_papy"), ((0.98, 0.98, 1.24), (0.06, 1.8, 2.4), "dw_papy"), ((0, 0.98, 2.47), (2.0, 1.8, 0.06), "dw_ceil")):
            bx("dw_hal", q[0], q[1], m[q[2]], r, 0.0)
        self.li = BZ.lamp("dw_hall", "POINT", (1.0, 0.84, 0.68), 0, 0.12)
        lathe("dw_lp", [(0.0001, 2.56), (0.03, 2.56), (0.13, 2.44), (0.12, 2.44), (0.028, 2.545), (0.0001, 2.545)], m["dw_doord"], r, (0.0, -0.27, 0), 32, False)
        D.tube("dw_lpa", [V3((0, 0.0, 2.62)), V3((0, -0.14, 2.70)), V3((0, -0.27, 2.64)), V3((0, -0.27, 2.55))], 0.012, m["dw_doord"], r)
        SA.BY_ball("dw_lpb", 0.045, m["dw_win1"], r, 20, 14).location = (0, -0.27, 2.445)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True, door=0.0, win=1.0, hall=0.0, snow=True):
        self.root.matrix_world = tr((0, 0, 0)) if on else FAR
        self.dor.rotation_euler.z = -door
        self.m["_win1"].default_value = 1.7 * win + 0.02
        self.li.data.energy, self.li.location = (hall if on else 0.0), ((0, 0.95, 2.05) if on else (0, 0, -300))


def gz(x, y):
    """The snow in the garden: a path to the door, a hedge line; lower towards the edges."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = 0.05 * np.sin(0.7 * x + 0.4 * y) * np.sin(0.5 * y - 0.6 * x + 1.0) + 0.02 * np.sin(1.9 * x) * np.sin(1.6 * y + 0.4)
    p = sm(1.25 - np.abs(x - 0.10 * np.sin(0.8 * y)) / 0.62) * (y < 0)
    z = z * (1 - 0.7 * p) - 0.10 * p - 0.02
    in_ = (np.abs(x) < HW / 2 - 0.05) & (y > 0.05) & (y < HD - 0.05)
    return np.where(in_, -0.40, z) - 0.07 * sm(1 - np.hypot(x / 1.4, (y + 0.6) / 0.9) ** 4)


def gz1(x, y):
    return float(gz(x, y))


class Garden:
    """set("snow" | "lake" | "nave" | None): what lies round the house."""

    def __init__(self, m):
        self.m = m
        r = self.sn = H.empty("dw_gsn")
        g = np.linspace(-1, 1, 260)
        X, Y = np.meshgrid(26 * np.sign(g) * np.abs(g) ** 1.35, 2 + 30 * np.sign(g) * np.abs(g) ** 1.35)
        o = SA.gridfast("dw_ground", X, Y, gz(X, Y) + 2.4 * sm((np.hypot(X, Y - 2) - 13) / 16), m["dw_snow2"])
        o.parent = r
        rng = random.Random(4)
        f = GT.fir_mesh(m["dw_firn"], 3, 9.0)
        sp = [(rng.uniform(-24, 24), rng.uniform(10, 30), 0, rng.uniform(0.35, 0.75), rng.uniform(0, 6)) for _ in range(46)] + [(s * rng.uniform(8.5, 24), rng.uniform(-22, 10), 0, rng.uniform(0.35, 0.7), rng.uniform(0, 6)) for s in (-1, 1) for _ in range(22)]
        sp = [(x, y, gz1(x, y) + 2.4 * float(sm((math.hypot(x, y - 2) - 13) / 16)) - 0.1, s, a) for x, y, _, s, a in sp]
        W.scatter("dw_firs", f, sp).parent = r
        for s in (-1, 1):                                       # a low fence along the front, with snow on it
            for i in range(9):
                x = s * (1.05 + 0.62 * i)
                bx("dw_fp", (x, -4.9, 0.36), (0.075, 0.03, 0.80), m["dw_trim"], r, 0.004), bx("dw_fps", (x, -4.9, 0.78), (0.085, 0.045, 0.045), m["dw_snow"], r, 0.018)
            for z in (0.24, 0.58):
                bx("dw_fr", (s * 3.55, -4.878, z), (5.3, 0.03, 0.06), m["dw_trim"], r, 0.004)
        # the lake: the house keeps a little of its garden
        r = self.lk = H.empty("dw_glk")
        a, q = np.meshgrid(np.linspace(0, 2 * PI, 220), np.linspace(0, 1, 60))
        R_ = 1 + 0.07 * np.sin(3 * a + 1) + 0.05 * np.sin(5 * a)
        X, Y = 4.7 * R_ * q * np.cos(a) * 0.93, 1.75 + 4.6 * R_ * q * np.sin(a)
        Z = np.maximum(gz(X, Y) + 0.06, -0.30 * (np.abs(X) < 2.4) * (Y > 0.1) * (Y < 4.1)) * (1 - sm((q - 0.72) / 0.28)) - 0.75 * sm((q - 0.70) / 0.30)
        o = SA.gridfast("dw_isle", X, Y, Z, m["dw_snow2"])
        o.parent = r
        w = self.w = Q.plane("dw_lake", -140, 140, -120, 200, -0.32, m["dw_water"], 2, 2, r)
        far = [(rng.uniform(-90, 90), rng.uniform(60, 130), -1.0, rng.uniform(0.8, 1.7), rng.uniform(0, 6)) for _ in range(150)]
        W.scatter("dw_firl", f, far).parent = r
        # the post box, wherever it stands
        r = self.pb = H.empty("dw_pbx")
        bx("dw_pp", (0, 0, 0.42), (0.085, 0.085, 1.30), m["dw_post"], r, 0.006)
        P = [(0.13 * C(a_), 0.10 + 0.13 * S(a_)) for a_ in np.linspace(0, PI, 24)] + [(-0.13, -0.08), (0.13, -0.08)]
        o = RI.plate("dw_pb", P, 0.46, m["dw_tin"])
        o.parent, o.matrix_local = r, tr((0, 0, 1.16))
        o = RI.plate("dw_pbd", [(x * 1.04, z * 1.03) for x, z in P], 0.014, m["dw_doord"])
        o.parent, o.matrix_local = r, tr((0, -0.240, 1.16))
        bx("dw_pbs", (0, 0, 1.405), (0.20, 0.44, 0.05), m["dw_snow"], r, 0.024)
        self.set(None)

    def set(self, how=None, t=0.0):
        self.sn.matrix_world = tr((0, 0, 0)) if how == "snow" else FAR
        self.lk.matrix_world = tr((0, 0, 0)) if how == "lake" else FAR
        self.pb.matrix_world = tr(POST + V3((0, 0, 0 if how == "snow" else -0.45))) if how in ("snow", "lake") else FAR
        self.m["_wave"].default_value = 0.22 * t


# ---------------------------------------------------------------- the church that somebody put over it
class Nave:
    """Columns, a vault, one great window behind the house. set(on, light)."""

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("dw_nav")

        bx("dw_nfl", (0, 0, -0.32), (24, 46, 0.30), m["dw_flag"], r, 0.0)
        pr = [(0.62, -0.2), (0.62, 0.25), (0.56, 0.32), (0.58, 0.45), (0.46, 0.55), (0.42, 0.62), (0.42, 10.6), (0.47, 10.66), (0.45, 10.76), (0.60, 11.2), (0.74, 11.35), (0.74, 11.6)]
        ys = [-14.0, -7.0, 0.0, 7.0, 14.0]
        for s in (-1, 1):
            for y in ys:
                lathe("dw_col", pr, m["dw_pill"], r, (s * 6.0, y, 0), 48, False)
                for a in range(4):
                    b = PI / 4 + a * G2
                    lathe("dw_shaft", [(0.12, 0.3), (0.12, 11.0)], m["dw_pill"], r, (s * 6.0 + 0.44 * C(b), y + 0.44 * S(b), 0), 20, False)
        arch = lambda u, w, h: (w * (2 * u - 1), h * (1 - abs(2 * u - 1) ** 1.75) ** 0.62)    # noqa: E731
        lines = []
        for y in ys:                                            # ribs across, along and over the corners
            lines.append([(6.0 * (2 * u - 1), y, 11.6 + arch(u, 1, 6.2)[1]) for u in np.linspace(0, 1, 41)])
        for y0, y1 in zip(ys, ys[1:]):
            for s in (-1, 1):
                lines.append([(s * 6.0, y0 + 7 * u, 11.6 + arch(u, 1, 4.4)[1]) for u in np.linspace(0, 1, 31)])
            for s in (0, 1):
                lines.append([(6.0 * (2 * u - 1), (y0 + 7 * u if s else y1 - 7 * u), 11.6 + 6.35 * (1 - abs(2 * u - 1) ** 2.1) ** 0.60) for u in np.linspace(0, 1, 41)])
        E.tubes("dw_rib", lines, 0.17, m["dw_pill"], r, 12)
        K.sheet("dw_vlt", lambda u, v: (6.05 * (2 * u - 1), -20.0 + 41 * v, 11.75 + 6.45 * (1 - np.abs(2 * u - 1) ** 1.9) ** 0.60), 60, 30, m["dw_vault"], r, 0.05)
        for s in (-1, 1):
            o = bx("dw_nwl", (s * 10.6, 0.5, 6.5), (0.6, 43, 14.0), m["dw_nave"], r, 0.0)
            K.sheet("dw_ais", lambda u, v, s=s: (s * (6.0 + 4.4 * u), -20.0 + 41 * v, 11.55 + 1.6 * np.sin(PI * u) - 1.0 * u), 14, 10, m["dw_vault"], r, 0.05)
            for y in (-10.5, -3.5, 3.5, 10.5, 17.0):
                self._window(r, m, (s * 10.28, y), s, 1.5, 6.5, 2.2)
        o = RI.plate("dw_end", [(-10.9, -0.3), (10.9, -0.3), (10.9, 13.4), (6.0, 13.4), (4.6, 16.2), (2.4, 18.0), (0, 18.6), (-2.4, 18.0), (-4.6, 16.2), (-6.0, 13.4), (-10.9, 13.4)], 0.6, m["dw_nave"],
                     [[(-3.6, 4.6)] + [(x, z) for x, z in self.ar(3.6, 11.0, 4.6)] + [(3.6, 4.6)]])
        o.parent, o.matrix_local = r, tr((0, CHY + 0.3, 0))
        P = [(-3.75, 0, 4.5), (3.75, 0, 4.5), (3.75, 0, 17.0), (-3.75, 0, 17.0)]
        o = VD.leaflet("dw_ngl", P, [(0, 0), (1, 0), (1, 1), (0, 1)], m["dw_glass"], r)
        o.location.y = CHY + 0.25
        for x in (-1.2, 1.2):
            bx("dw_mul", (x, CHY + 0.16, 9.5), (0.14, 0.18, 10.5), m["dw_pill"], r, 0.02)
        E.tubes("dw_ngr", [[(x, CHY - 0.02, z) for x, z in [(-3.65, 4.5)] + self.ar(3.65, 11.0, 4.6) + [(3.65, 4.5)]]], 0.16, m["dw_pill"], r, 12)
        # what is left of the garden
        a, q = np.meshgrid(np.linspace(0, 2 * PI, 200), np.linspace(0, 1, 40))
        R_ = 1 + 0.05 * np.sin(3 * a + 1) + 0.04 * np.sin(7 * a)
        X, Y = 3.95 * R_ * q * np.cos(a), 1.85 + 3.7 * R_ * q * np.sin(a)
        Z = np.maximum(gz(X, Y) + 0.02, -0.12 - 0.3 * (np.abs(X) < 2.4) * (Y > 0.1) * (Y < 4.1)) * (1 - sm((q - 0.85) / 0.15)) - 0.20 * sm((q - 0.80) / 0.20)
        SA.gridfast("dw_nsn", X, Y, Z, m["dw_snow2"]).parent = r
        self.beam = []
        self.set(False)

    @staticmethod
    def ar(w, z, h):
        return [(w * (2 * u - 1), z + h * (1 - abs(2 * u - 1) ** 1.75) ** 0.62) for u in np.linspace(0.0, 1, 33)][1:-1]

    def _window(self, r, m, at, s, w, z0, h):
        x, y = at
        P = [(-w / 2, z0 - 4.6), (w / 2, z0 - 4.6), (w / 2, z0 + 3.0)] + [(w / 2 * C(a), z0 + 3.0 + 1.1 * S(a) ** 0.8) for a in np.linspace(0.1, PI - 0.1, 14)] + [(-w / 2, z0 + 3.0)]
        v, uv = [], []
        for a, z in P:
            v.append((x, y + s * a, z)), uv.append(((a + w / 2) / w, (z - z0 + 4.6) / 8.8))
        o = E.solid("dw_sgl", v, [tuple(range(len(v)))], m["dw_side"], r, False)
        L = o.data.uv_layers.new(name="uv")
        for lp in o.data.loops:
            L.data[lp.index].uv = uv[lp.vertex_index]
        E.tubes("dw_sgr", [[(x - s * 0.02, b, c) for _, b, c in v] + [(x - s * 0.02, v[0][1], v[0][2])]], 0.11, m["dw_pill"], r, 10)

    def set(self, on=True, light=1.0):
        self.root.matrix_world = tr((0, 0, 0)) if on else FAR
        self.m["_glass"].default_value, self.m["_side"].default_value = 1.35 * light, 1.05 * light


# ---------------------------------------------------------------- my room and what is under it
def stones(name, c, r_, z0, z1, m, seed, w=0.33, h=0.21, tone=(0.300, 0.330, 0.360), wet=None):
    """The inside of a round wall, stone by stone. wet: the height where it begins to be dark and green."""
    rng = np.random.default_rng(seed)
    n, rows = int(round(2 * PI * r_ / w)), int(round((z1 - z0) / h))
    ku, kv = 7, 6
    u, v = np.meshgrid(np.linspace(0, 1, ku), np.linspace(0, 1, kv))
    e = np.minimum(np.minimum(u, 1 - u) * w / 0.040, np.minimum(v, 1 - v) * h / 0.040)
    dome = np.sqrt(np.clip(1 - (1 - np.clip(e, 0, 1)) ** 2, 0, 1))
    X, F, T_ = [], [], []
    base = np.array([[j * ku + i, (j + 1) * ku + i, (j + 1) * ku + i + 1, j * ku + i + 1] for j in range(kv - 1) for i in range(ku - 1)])
    for k in range(rows):
        cuts = np.sort((np.arange(n) + rng.uniform(-0.16, 0.16, n) + 0.5 * (k % 2)) / n) * 2 * PI
        for i in range(n):
            a0, a1 = cuts[i], cuts[(i + 1) % n] + (2 * PI if i == n - 1 else 0)
            a = a0 + (a1 - a0) * u
            q = rng.uniform(-0.012, 0.014)
            tilt = rng.uniform(-0.010, 0.010, 2)
            r = r_ + 0.055 - dome * (0.055 + q) - tilt[0] * (u - 0.5) - tilt[1] * (v - 0.5) + 0.006 * np.sin(9 * a + 3 * k) * dome
            z = z0 + (k + v) * (z1 - z0) / rows
            F.append(base + len(X) * ku * kv)
            X.append(np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a), z], -1).reshape(-1, 3))
            t = np.array(tone) * rng.uniform(0.70, 1.22) * (1 + rng.normal(0, 0.03, 3))
            if wet is not None:
                g_ = float(np.clip((wet - z.mean() + rng.uniform(-0.35, 0.35)) / 1.0, 0, 1))
                t = t * (1 - 0.45 * g_) * np.array((1 - 0.25 * g_, 1.0, 1 - 0.12 * g_))
            T_.append(np.repeat((t[None] * (0.42 + 0.58 * dome.reshape(-1, 1))), 1, 0))
    a, z = np.meshgrid(2 * PI * np.arange(73) / 72, (z0, z1))   # and mortar behind them
    j = np.arange(72)
    F.append(np.stack([j, j + 73, j + 74, j + 1], 1) + len(X) * ku * kv)
    X.append(np.stack([c[0] + (r_ + 0.052) * np.cos(a), c[1] + (r_ + 0.052) * np.sin(a), z], -1).reshape(-1, 3)), T_.append(np.tile(np.array(tone) * 0.16, (146, 1)))
    return MC.put(name, GN.tonemesh(name, np.concatenate(X), np.concatenate(F), np.concatenate(T_), m))


class Room:
    """set(on, floor True|False, door, day (light behind the window), lamp, ceil: how far the ceiling is away 0..1)."""

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("dw_room")
        X = lambda *p: (RX + p[0], p[1], p[2])                  # noqa: E731
        t = 0.10
        # the walls: a window on the left, the door in the back wall
        self.wy, self.wz = (0.95, 1.95), (0.95, 2.0)
        for a, b, c, d in ((0, self.wy[0], 0, RH), (self.wy[1], RD, 0, RH), (self.wy[0], self.wy[1], 0, self.wz[0]), (self.wy[0], self.wy[1], self.wz[1], RH)):
            bx("dw_rw", X(-RW - t / 2, (a + b) / 2, (c + d) / 2), (t, b - a, d - c), m["dw_papy"], r, 0.0)
        bx("dw_rw", X(RW + t / 2, RD / 2, RH / 2), (t, RD, RH), m["dw_papy"], r, 0.0)
        bx("dw_rw", X(0, -t / 2, RH / 2), (2 * RW + 2 * t, t, RH), m["dw_papx"], r, 0.0)
        self.dx = (0.42, 1.24)
        for a, b, c, d in ((-RW - t, self.dx[0], 0, RH), (self.dx[1], RW + t, 0, RH), (self.dx[0], self.dx[1], 2.02, RH)):
            bx("dw_rw", X((a + b) / 2, RD + t / 2, (c + d) / 2), (b - a, t, d - c), m["dw_papx"], r, 0.0)
        for a, b, y, dx_ in ((-RW, RW, 0.008, 0), (-RW, self.dx[0] - 0.09, RD - 0.008, 0), (self.dx[1] + 0.09, RW, RD - 0.008, 0)):
            bx("dw_sk", X((a + b) / 2, y, 0.055), (b - a, 0.016, 0.11), m["dw_trim"], r, 0.002)
        for s in (-1, 1):
            bx("dw_sk", X(s * (RW - 0.0085), RD / 2, 0.055), (0.016, RD - 0.035, 0.11), m["dw_trim"], r, 0.002)
        e = H.empty("dw_rf", r, X(0, RD, 0))
        AK._frame(e, dict(m, ak_trim=m["dw_trim"]), self.dx[0], self.dx[1], 0.0, 2.02, -0.012, 0.085)
        self.dor = H.empty("dw_rdor", r, X(self.dx[1] - 0.004, RD + 0.05, 0.012))
        q = H.empty("dw_rdl", self.dor)
        q.rotation_euler.z = PI
        BC.door_(q, m, "dw_trim", self.dx[1] - self.dx[0] - 0.012, 2.0, "dw_rleaf", 0.040)
        bx("dw_beh", X(0.83, RD + 1.15, 1.2), (1.7, 0.05, 2.5), m["dw_papx"], r, 0.0)      # the hall behind it
        for x in (0.0, 1.66):
            bx("dw_beh", X(x, RD + 0.65, 1.2), (0.05, 1.0, 2.5), m["dw_papy"], r, 0.0)
        bx("dw_bfl", X(0.83, RD + 0.64, -0.03), (1.7, 1.08, 0.06), m["dw_floor"], r, 0.0), bx("dw_bcl", X(0.83, RD + 0.64, 2.46), (1.7, 1.08, 0.06), m["dw_ceil"], r, 0.0)
        e = H.empty("dw_rwn", r, X(-RW, 0, 0))
        e.rotation_euler.z = G2
        AK._frame(e, dict(m, ak_trim=m["dw_trim"]), self.wy[0], self.wy[1], self.wz[0], self.wz[1], -0.012, 0.075)
        bx("dw_day", X(-RW - 0.09, 1.45, 1.475), (0.006, 1.0, 1.05), m["dw_day"], r, 0.0)
        bx("dw_mun", X(-RW - 0.05, 1.45, 1.475), (0.03, 0.035, 1.05), m["dw_trim"], r, 0.0), bx("dw_mun", X(-RW - 0.0505, 1.45, 1.475), (0.03, 1.0, 0.035), m["dw_trim"], r, 0.0)
        bx("dw_sill", X(-RW + 0.045, 1.45, 0.86), (0.15, 1.22, 0.03), m["dw_trim"], r, 0.004)

        for y0, y1 in ((0.72, 1.02), (1.88, 2.18)):
            K.sheet("dw_cur", lambda u, v, y0=y0, y1=y1: (RX - RW + 0.075 + 0.022 * np.sin(u * 2 * PI * 3.5) * (0.5 + 0.5 * v), y0 + (y1 - y0) * u, 2.16 - 1.42 * v), 60, 14, m["dw_curt"], r, 0.004)
        lathe("dw_rod", [(0.0001, -0.80), (0.009, -0.80), (0.009, 0.80), (0.0001, 0.80)], m["bi_brass"], None, (0, 0, 0), 14).matrix_local = tr(X(-RW + 0.075, 1.45, 2.17)) @ rot(G2, 4, "X")
        bpy.data.objects["dw_rod"].parent = r
        # the floor, and what is left of it
        self.fl = bx("dw_rfl", X(0, RD / 2, -0.03), (2 * RW, RD, 0.06), m["dw_floor"], r, 0.0)
        self.rug = K.disc("dw_rug", 0.80, m["dw_quiltr"] if "dw_quiltr" in m else m["dw_curt"], r, 0.001, 0.012, 64)
        self.rug.location = X(0.10, 1.35, 0)
        cu = bpy.data.curves.new("dw_rim", "CURVE")
        cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", 0.03
        for P in ([(RX - RW, 0), (RX + RW, 0), (RX + RW, RD), (RX - RW, RD)], [(WC.x + (WR + 0.02 + 0.018 * S(13 * a) + 0.014 * S(29 * a + 1)) * C(a), WC.y + (WR + 0.02 + 0.018 * S(13 * a) + 0.014 * S(29 * a + 1)) * S(a)) for a in np.linspace(0, 2 * PI, 160, False)]):
            s = cu.splines.new("POLY")
            s.points.add(len(P) - 1)
            for q, p in zip(s.points, P):
                q.co = (p[0], p[1], 0, 1)
            s.use_cyclic_u = True
        cu.materials.append(m["dw_floor"])
        o = bpy.data.objects.new("dw_rimc", cu)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        self.rim = MC.put("dw_rim", me, None, r)
        self.rim.location.z = -0.03
        # the ceiling, a lamp on it
        c = self.cl = H.empty("dw_cl", r)
        bx("dw_cei", X(0, RD / 2, RH + 0.04), (2 * RW + 0.2, RD + 0.2, 0.08), m["dw_ceil"], c, 0.0)
        lathe("dw_cla", [(0.0001, 2.50), (0.06, 2.50), (0.06, 2.475), (0.17, 2.46), (0.185, 2.42), (0.14, 2.385), (0.0001, 2.375)], m["dw_lampi"], c, X(0, 1.72, 0), 48, False)
        # the desk in the left corner, the lamp, the poster
        d = self.dk = H.empty("dw_desk", r, X(-1.33, RD - 0.33, 0))
        bx("dw_dt", (0, 0, 0.625), (0.98, 0.56, 0.030), m["dw_wood"], d, 0.005)
        for x in (-0.45, 0.45):
            for y in (-0.24, 0.24):
                bx("dw_dl", (x, y, 0.305), (0.045, 0.045, 0.61), m["dw_woodz"], d, 0.004)
        bx("dw_da", (0, -0.235, 0.565), (0.86, 0.018, 0.09), m["dw_wood"], d, 0.002), bx("dw_da", (0, 0.235, 0.565), (0.86, 0.018, 0.09), m["dw_wood"], d, 0.002)
        self.top = 0.640
        lm = self.lm = H.empty("dw_lm", d, (-0.36, 0.13, self.top))
        lathe("dw_lb", [(0.0001, 0.0), (0.075, 0.0), (0.075, 0.012), (0.014, 0.024), (0.0001, 0.024)], m["dw_lamp"], lm, (0, 0, 0), 40)
        D.tube("dw_la", [V3((0, 0, 0.02)), V3((-0.03, 0.0, 0.20)), V3((0.02, -0.01, 0.40)), V3((0.13, -0.05, 0.47)), V3((0.20, -0.08, 0.43))], 0.0075, m["dw_lamp"], lm)
        sh = self.sh = H.empty("dw_ls", lm)
        sh.matrix_local = tr((0.205, -0.082, 0.425)) @ rot(0.35, 4, "Y") @ rot(0.12, 4, "X")
        lathe("dw_lsh", [(0.020, 0.035), (0.034, 0.030), (0.052, 0.0), (0.094, -0.085), (0.097, -0.088), (0.094, -0.090), (0.049, -0.004), (0.030, 0.022), (0.018, 0.026)], m["dw_lamp"], sh, (0, 0, 0), 48, False)
        lathe("dw_lsi", [(0.0475, -0.006), (0.0915, -0.0885)], m["dw_lampi"], sh, (0, 0, 0), 48, False)
        b = SA.BY_ball("dw_lbu", 0.028, m["dw_bulb"], sh, 20, 14)
        b.location, b.visible_shadow = (0, 0, -0.035), False
        self.sp = BZ.lamp("dw_dsk", "SPOT", (1.0, 0.86, 0.70), 0, 0.04)
        self.sp.data.spot_size, self.sp.data.spot_blend = 1.9, 0.6
        w, h = 0.50, 0.75
        o = VD.leaflet("dw_pos", [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 0), (1, 0), (1, 1), (0, 1)], m["dw_poster"], r)
        self.pos = V3(X(-1.04, RD - 0.005, 1.52))
        o.location = self.pos
        for x in (-0.23, 0.23):
            o = SA.BY_ball("dw_pin", 0.009, m["dw_lamp"], r, 14, 10)
            o.location = self.pos + V3((x, -0.003, 0.352))
        # nothing below but stones and water
        self.st = [stones("dw_well", WC, WR, WZ - 0.6, -0.055, m["dw_block"], 5, wet=WZ + 1.7)]
        self.wa = Q.plane("dw_wat", WC.x - 1.7, WC.x + 1.7, WC.y - 1.7, WC.y + 1.7, WZ, m["dw_wat2"], 2, 2)
        self.st.append(self.wa)
        a0, a1, z0, h = 0.12, 1.42, WZ + 0.62, 0.0              # what I drew on the wall
        hh = (a1 - a0) * (WR - 0.03) * 2.0
        n, k = 60, 60
        P = [[(WC.x + (WR - 0.022) * S(a0 + (a1 - a0) * i / (k - 1)), WC.y + (WR - 0.022) * C(a0 + (a1 - a0) * i / (k - 1)), z0 + hh * j / (n - 1)) for i in range(k)] for j in range(n)]
        o = BL.sheet("dw_chk", P, [[(i / (k - 1), j / (n - 1)) for i in range(k)] for j in range(n)], m["dw_chalk"], None)
        o.visible_shadow = False
        self.chk = (0.5 * (a0 + a1), z0, hh)
        self.st.append(o)
        self.sf = [False, None]
        self.set(False)

    def set(self, on=True, floor=True, door=0.0, day=1.0, col=(0.72, 0.84, 1.0), lamp=0.0, away=0.0):
        self.root.matrix_world = tr((0, 0, 0)) if on else FAR
        self.fl.matrix_basis = tr((RX, RD / 2, -0.03)) if floor else FAR
        self.rug.matrix_basis = tr((RX + 0.10, 1.35, 0)) if floor else FAR
        self.rim.matrix_basis = tr((0, 0, -0.03)) if not floor else FAR
        for o in self.st:
            o.matrix_world = tr(o.name.startswith("dw_wat") and (0, 0, 0) or (0, 0, 0)) if on and not floor else FAR
        self.dor.rotation_euler.z = door
        self.cl.matrix_basis = tr((0, 0, 0)) if away <= 0 else (tr((1.9 * away, 0.4 * away, 9.0 * away)) @ tr((RX, 0, RH)) @ rot(0.45 * away, 4, "Y") @ tr((-RX, 0, -RH)) if away < 0.999 else FAR)
        self.m["_day"].default_value, self.m["_dayc"].default_value = 1.7 * day, (*col, 1)
        self.m["_bulbw"].default_value = 0.2 + 5.0 * lamp
        self.sp.data.energy = 13.0 * lamp if on else 0.0
        self.sp.matrix_world = (tr((RX - 1.33 - 0.36 + 0.215, RD - 0.33 + 0.13 - 0.085, self.top + 0.385)) @ rot(0.35, 4, "Y") @ rot(0.12, 4, "X")) if on else FAR
        self.m["_wave2"].default_value = 0.0

    def on_desk(self, x, y, z=0.0):
        return V3((RX - 1.33 + x, RD - 0.33 + y, self.top + z))


class Timer:
    """A kitchen timer with big digits; stands at the origin, looks to -Y. set(M, seconds left)."""
    ON = ("abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgedc", "abc", "abcdefg", "abcdfg")

    def __init__(self, m):
        r = self.root = H.empty("dw_tmr")
        bx("dw_tb", (0, 0, 0.052), (0.170, 0.046, 0.104), m["dw_tim"], r, 0.012), bx("dw_ts", (0, -0.0225, 0.058), (0.146, 0.005, 0.068), m["dw_scr"], r, 0.002)
        o = lathe("dw_tk", [(0.0001, 0.016), (0.016, 0.016), (0.018, 0.013), (0.018, 0.0)], m["dw_lamp"], r, (0, 0, 0), 28)
        self.kn = o
        self.seg = []
        w, h, k = 0.0255, 0.046, 0.0062
        for x0 in (-0.050, 0.004, 0.044):
            q = {}
            for a, (x, z, hor) in dict(a=(0, h, 1), g=(0, h / 2, 1), d=(0, 0, 1), f=(-w / 2, 0.75 * h, 0), b=(w / 2, 0.75 * h, 0), e=(-w / 2, 0.25 * h, 0), c=(w / 2, 0.25 * h, 0)).items():
                q[a] = bx("dw_sg", (x0 + x, -0.0262, 0.035 + z), ((w - k, 0.0016, k) if hor else (k, 0.0016, h / 2 - k)), m["dw_seg"], r, 0.0)
            self.seg.append(q)
        for z in (0.35, 0.68):
            bx("dw_sc", (-0.0225, -0.0262, 0.035 + h * z), (0.0062, 0.0016, 0.0062), m["dw_seg"], r, 0.0)
        self.set()

    def set(self, M=None, left=60.0, lit=1.0, press=0.0):
        self.root.matrix_world = M if M else FAR
        self.kn.location = (0.045, 0, 0.103 - 0.007 * press)
        n = int(math.ceil(max(0.0, left) - 1e-6))
        for q, k in zip(self.seg, (n // 60, n % 60 // 10, n % 60 % 10)):
            for a, o in q.items():
                o.hide_render = o.hide_viewport = a not in self.ON[k]
        self.root["lit"] = lit


class Bucket:
    """set(at (where the rope is tied to the handle), sw, lunch) with a rope to z = top."""

    def __init__(self, m):
        r = self.root = H.empty("dw_bkt")
        lathe("dw_bk", [(0.0001, -0.40), (0.098, -0.40), (0.104, -0.396), (0.140, -0.150), (0.147, -0.148), (0.147, -0.142), (0.137, -0.142), (0.099, -0.388), (0.0001, -0.388)], m["dw_tinb"], r, (0, 0, 0), 56)
        D.tube("dw_bh", [V3((0.142, 0, -0.165)), V3((0.128, 0, -0.06)), V3((0.05, 0, -0.004)), V3((0, 0, 0.0)), V3((-0.05, 0, -0.004)), V3((-0.128, 0, -0.06)), V3((-0.142, 0, -0.165))], 0.0045, m["dw_tinb"], r)
        l_ = self.lu = H.empty("dw_lun", r)
        for i, (z, k, h) in enumerate(((0.0, "dw_bread", 0.022), (0.022, "dw_lett", 0.010), (0.032, "dw_bread", 0.022))):
            o = RI.plate("dw_sw", [(-0.066 - 0.004 * (i == 1), 0), (0.066 + 0.004 * (i == 1), 0), (0, 0.105)], h, m[k])
            o.parent, o.matrix_local = l_, tr((0.012, 0.030, -0.215)) @ rot(0.25, 4, "Z") @ tr((0, -z, 0))
        o = SA.BY_ball("dw_ap", 0.040, m["dw_apple"], l_, 24, 18)
        o.location = (-0.060, -0.040, -0.150)
        lathe("dw_fl", [(0.0001, -0.38), (0.036, -0.38), (0.036, -0.13), (0.030, -0.115), (0.030, -0.075), (0.0001, -0.072)], m["dw_teal"], l_, (0.055, -0.052, 0), 32)
        self.rp = lathe("dw_rop", [(0.0065, 0.0), (0.0065, 1.0)], m["dw_rope"], None, (0, 0, 0), 12, False)
        self.set()

    def set(self, at=None, sw=0.0, turn=0.0, top=0.6, lunch=True, pail=True):
        if at is None:
            self.root.matrix_world = self.rp.matrix_world = FAR
            return
        at = V3(at)
        self.root.matrix_world = (tr(at) @ rot(sw, 4, "Y") @ rot(turn, 4, "Z")) if pail else FAR
        self.lu.matrix_basis = tr((0, 0, 0)) if lunch else FAR
        q = (V3(top) if isinstance(top, (tuple, V3)) else V3((at.x, at.y, top))) - at
        self.rp.matrix_world = tr(at) @ q.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, max(0.01, q.length), 1))


class Eye:
    """Over the well: an eye like a pond, and its lids. set(on, at, look (x, y), lids 1 open .. 0 shut)."""

    def __init__(self, m, R_=2.5):
        r = self.root = H.empty("dw_eyr")
        b = self.b = H.empty("dw_eyb", r)
        n, k = 72, 96                                           # the ball looks down: uv is the picture seen from below
        P, Q_ = [], []
        for j in range(n):
            q = 1.45 * j / (n - 1)
            bul = 0.13 * max(0.0, 1 - (q / 0.46) ** 2)
            P.append([((R_ + bul) * S(q) * C(2 * PI * i / k), (R_ + bul) * S(q) * S(2 * PI * i / k), -(R_ + bul) * C(q)) for i in range(k + 1)])
            Q_.append([(0.5 + 0.5 * min(0.995, S(q)) * C(2 * PI * i / k), 0.5 + 0.5 * min(0.995, S(q)) * S(2 * PI * i / k)) for i in range(k + 1)])
        BL.sheet("dw_eye", P, Q_, m["dw_eye"], b)
        self.li = []
        for s in (-1, 1):                                       # the lids turn about X
            e = H.empty("dw_li", r)
            L = []
            for j in range(40):
                a = 1.75 * j / 39                               # 0 = the edge
                rr = R_ + 0.16 + 0.13 * math.exp(-a / 0.10) - 0.05 * math.exp(-((a - 0.32) / 0.05) ** 2) + 0.03 * S(9 * a)
                L.append([(rr * S(q), s * rr * S(a) * C(q) * 1.0, -rr * C(a) * C(q)) for q in np.linspace(-1.5, 1.5, 70)])
            o = D.loft("dw_lidl", [[V3(p) for p in q] for q in L], m["dw_lid"], e, cap=False, closed=False) if False else E.solid("dw_lidl", [p for q in L for p in q], [(j * 70 + i, j * 70 + i + 1, (j + 1) * 70 + i + 1, (j + 1) * 70 + i) for j in range(39) for i in range(69)], m["dw_lid"], e)
            ls = []
            rng = random.Random(3 + s)
            for q in np.linspace(-1.05, 1.05, 54):
                q += rng.uniform(-0.012, 0.012)
                p, d = V3(((R_ + 0.24) * S(q), 0, -(R_ + 0.24) * C(q))), V3((S(q) * 0.8, 0, -C(q)))
                ln_ = rng.uniform(0.34, 0.52) * (1.0 if s > 0 else 0.6)
                ls.append([tuple(p + d * (ln_ * u) + V3((0, -s * ln_ * 0.42 * u + s * ln_ * 1.0 * u * u, 0))) for u in np.linspace(0, 1, 7)])
            E.tubes("dw_lsh", ls, 0.011, m["dw_lash"], e, 6)
            self.li.append(e)
        R2, A2 = np.linspace(0, 1, 26) ** 1.6 * 11.0 + 2.44, np.linspace(0, 2 * PI, 97)[:-1]    # and the face around it, as far as one can see
        P = [(a_ * C(b_), a_ * S(b_) * (1 + 0.02 * S(3 * b_)), -0.62 + 0.030 * (a_ - 2.44) ** 2 + 0.05 * S(2.3 * a_ + 0.8 * S(2 * b_)) * min(1.0, a_ - 2.44)) for a_ in R2 for b_ in A2]
        o = E.solid("dw_face", P, [(j * 96 + i, j * 96 + (i + 1) % 96, (j + 1) * 96 + (i + 1) % 96, (j + 1) * 96 + i) for j in range(25) for i in range(96)], m["dw_lid"], r)
        o.visible_shadow = False
        self.set(False)

    def set(self, on=True, at=(0, 0, 0), look=(0.0, 0.0), lids=1.0, k=1.0):
        self.root.matrix_world = tr(at) @ Matrix.Scale(k, 4) if on else FAR
        self.b.rotation_euler = (look[1], look[0], 0)
        for s, e in zip((-1, 1), self.li):
            e.rotation_euler.x = -s * 0.0 + s * (0.02 + 0.60 * lids)


def raft(m):
    """My bed. It floats."""
    b = BC.Bed(dict(m, bi_quilt=m["dw_quilt"], bi_sheet=m["dw_sheet"], bi_enam=m["dw_trim"]))
    b.put(0.0, 0.0, 1.22)
    return b


# ---------------------------------------------------------------- people
def me_(m, k=0.84):
    """Me: nine, short brown hair, a lavender jumper."""
    p = SK._kid(m, "dwm", k, "", "bz_hair2", "parted", "dw_lav", jean="dw_pant")
    VI._dress(p, m, "dw_lav", SK.JUMP, "dw_lavd", 0.0, 0.0, 1.03)
    lathe("dwm_nb", [(0.060, 1.292), (0.078, 1.296), (0.084, 1.312), (0.078, 1.330), (0.066, 1.334)], m["dw_lavd"], p.g.root, (0, 0.002, 0), 48, False)
    GK.cuffs(p, m, "dw_lavd")
    SK.benchlegs(p, m, "dw_pant")
    HC.kneel(p, m, "dw_pant", "bz_boot")
    return p


DUCK = ((1.305, 0.070, 0.066), (1.288, 0.120, 0.104), (1.245, 0.176, 0.146), (1.150, 0.232, 0.200), (1.030, 0.282, 0.262), (0.900, 0.312, 0.306), (0.780, 0.316, 0.316), (0.660, 0.284, 0.286), (0.580, 0.205, 0.208))
YEL, YELD = np.array((0.780, 0.470, 0.035)), np.array((0.560, 0.300, 0.018))


class Fuzz:
    """Down on a limb that bends: rooted on the quads of a vitrine.Tube, laid out again for every picture."""

    def __init__(self, name, tube, n, m, ln=0.026, wd=0.0032, seed=1):
        r = np.random.default_rng(seed)
        self.t, self.n = tube, n
        self.j, self.i = r.integers(1, tube.n - 2, n), r.integers(0, tube.k, n)
        self.a, self.b = r.random((n, 1)), r.random((n, 1))
        self.j2 = r.normal(size=(n, 3)) * 0.28
        self.l_, self.w = ln * r.uniform(0.65, 1.2, (n, 1)), wd * r.uniform(0.7, 1.3, (n, 1))
        i = 6 * np.arange(n)
        F = np.concatenate([np.stack([i, i + 1, i + 3, i + 2], 1), np.stack([i + 2, i + 3, i + 5, i + 4], 1)])
        k = r.uniform(0.80, 1.20, (n, 1))
        col = np.repeat((YEL[None] * k)[:, None], 6, 1) * np.array((0.66, 0.66, 0.95, 0.95, 1.20, 1.20))[None, :, None]
        self.o = MC.put(name, GN.tonemesh(name, np.zeros((6 * n, 3)), F, np.clip(col, 0, 1).reshape(-1, 3), m))
        self.o.hide_render = True

    def lay(self, on=True):
        on = on and not self.t.o.hide_render
        self.o.hide_render = self.o.hide_viewport = not on
        if not on:
            return
        T_ = self.t
        v = np.empty(T_.n * T_.k * 3, np.float32)
        T_.o.data.vertices.foreach_get("co", v)
        v = v.reshape(T_.n, T_.k, 3).astype(float)
        i1 = (self.i + 1) % T_.k
        p00, p01, p10, p11 = v[self.j, self.i], v[self.j, i1], v[self.j + 1, self.i], v[self.j + 1, i1]
        P = (p00 * (1 - self.a) + p01 * self.a) * (1 - self.b) + (p10 * (1 - self.a) + p11 * self.a) * self.b
        c = v[self.j].mean(1)
        N = P - c
        N /= np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]
        al = v[self.j + 1].mean(1) - c
        al /= np.maximum(1e-9, np.linalg.norm(al, axis=1))[:, None]
        L = al * 0.8 + self.j2 + np.array((0, 0, -0.35))
        d0 = N * 0.75 + (L - N * (L * N).sum(1)[:, None])
        d0 /= np.linalg.norm(d0, axis=1)[:, None]
        d1 = d0 - N * 0.45
        A_ = P - N * 0.002
        B_ = A_ + d0 * self.l_ * 0.5
        C_ = B_ + d1 * self.l_ * 0.55
        sd = np.cross(N, d0)
        sd /= np.maximum(1e-6, np.linalg.norm(sd, axis=1))[:, None]
        w = self.w
        X = np.stack([A_ - sd * w, A_ + sd * w, B_ - sd * w * 0.8, B_ + sd * w * 0.8, C_ - sd * w * 0.12, C_ + sd * w * 0.12], 1)
        self.o.data.vertices.foreach_set("co", X.astype(np.float32).ravel()), self.o.data.update()


def _down(name, o, n, seed, m, par, ln=0.032, wd=0.0036, lie=(0.0, 0.25, -0.8), keep=None, M=None, lift=0.8):
    """Down all over a mesh."""
    P, N = RI.points(o.data, n, seed)[:2]
    if M is not None:
        R = np.array(M.to_3x3())
        P, N = P @ R.T + np.array(M.translation), N @ R.T
    if keep is not None:
        k = keep(P, N)
        P, N = P[k], N[k]
    r = np.random.default_rng(seed + 1)
    T_ = YEL[None] * (0.86 + 0.24 * np.sin(23 * P[:, :1] + 17 * P[:, 2:3]) * 0.4) * r.uniform(0.9, 1.1, (len(P), 1))
    return RI.fleece(name, P, N, T_, m["dw_fluff"], par, ln, wd, lie, seed, lift)


def duck_(m, k=0.84):
    """Me in what was in the last parcel."""
    p = SK._kid(m, "dwd", k, "", "bz_hair2", "parted", "dw_yel", jean="dw_pant")
    VI._dress(p, m, "dw_yel", DUCK, "dw_yeld", 0.0, 0.0, 1.22)
    g, h = p.g.root, p.h.head
    coat = bpy.data.objects["dwd_coat"]
    flip = lambda P, N: P[:, 2] > 0.59                          # noqa: E731
    V_ = [v.co.copy() for v in coat.data.vertices]
    c = sum(V_, V3()) / len(V_)
    P, N = RI.points(coat.data, 15000, 3)[:2]
    if ((P - np.array(c)) * N * np.array((1, 1, 0))).sum() < 0:
        N = -N
    ok = flip(P, N)
    r = np.random.default_rng(8)
    T_ = np.clip(YEL[None] * (0.92 + 0.10 * np.sin(19 * P[:, :1] + 11 * P[:, 2:3])) * r.uniform(0.9, 1.1, (len(P), 1)), 0, 1)
    RI.fleece("dwd_flb", P[ok], N[ok], T_[ok], m["dw_fluff"], g, 0.040, 0.0042, (0.0, 0.10, -0.85), 5, 0.75)
    # a tail
    rows = []
    for i in range(16):
        u = i / 15
        q = 0.105 * (1 - u) ** 0.75 + 0.002
        rows.append([(1.25 * q * C(a), 0.250 + 0.20 * u + 0.35 * q * S(a), 0.800 + 0.17 * u ** 1.4 + 0.8 * q * S(a)) for a in [2 * PI * j / 28 for j in range(28)]])
    tl = D.loft("dwd_tail", rows, m["dw_yel"], g, cap=True)
    P, N = RI.points(tl.data, 1500, 6)[:2]
    q = P - np.array((0, 0.32, 0.86))
    N = N * np.sign((q * N).sum(1).mean() or 1)
    RI.fleece("dwd_flt", P, N, np.clip(YEL[None] * r.uniform(0.85, 1.1, (len(P), 1)), 0, 1), m["dw_fluff"], g, 0.040, 0.0042, (0.0, 0.8, 0.35), 7, 0.6)
    # the hood
    R_, O = np.array((0.134, 0.146, 0.150)), np.array((0.0, 0.020, 0.020))

    def hood(u, v, d=0.0):
        a = 2 * PI * u
        a0 = 0.92 - 0.27 * np.clip(np.cos(a), 0, 1) ** 1.5 + 0.16 * np.clip(-np.cos(a), 0, 1) ** 2      # a = 0: above the forehead
        q = a0 + (PI - a0) * v
        s = np.sin(q) * (1 + d)
        return O[0] + (R_[0] + d) * s * np.sin(a), O[1] - (R_[1] + d) * np.cos(q), O[2] + (R_[2] + d) * s * np.cos(a) * np.where(np.cos(a) < 0, 0.92, 1.0)

    hd = K.sheet("dwd_hood", lambda u, v: hood(u, v * 0.985), 84, 40, m["dw_yel"], h, 0.006)
    uu, vv = r.random(5200), r.random(5200) ** 0.85
    P = np.stack(hood(uu, vv), 1)
    N = np.stack([(P[:, i] - O[i]) / R_[i] ** 2 for i in range(3)], 1)
    N /= np.linalg.norm(N, axis=1)[:, None]
    RI.fleece("dwd_flh", P, N, np.clip(YEL[None] * r.uniform(0.86, 1.12, (len(P), 1)), 0, 1), m["dw_fluff"], h, 0.030, 0.0034, (0.0, 0.9, -0.15), 9, 0.8)
    E.tubes("dwd_hr", [[tuple(float(q) for q in hood(np.array(i / 60), np.array(0.0))) for i in range(61)]], 0.0085, m["dw_yeld"], h, 12)
    # a tuft, two eyes, the bill like the peak of a cap
    n = 90
    d = r.normal(size=(n, 3)) * np.array((0.45, 0.35, 0.25)) + np.array((0, 0.25, 1.0))
    d /= np.linalg.norm(d, axis=1)[:, None]
    L = np.linspace(0, 1, 5)
    TP = np.array((0, 0.030, 0.166))[None, None] + d[:, None] * (0.060 * r.uniform(0.7, 1.1, (n, 1, 1)) * L[None, :, None]) + np.array((0, 0.022, -0.012))[None, None] * (L ** 2)[None, :, None]
    E.tubes("dwd_tuft", TP, 0.0016, m["dw_yel"], h, 5)
    for s in (-1, 1):
        q = np.array((s * 0.072, -0.052, 0.128))
        o = SA.BY_ball("dwd_ew", 0.0245, m["dw_beadw"], h, 24, 18)
        o.location = q
        o = SA.BY_ball("dwd_eb", 0.0165, m["dw_bead"], h, 24, 18)
        o.location = q + np.array((s * 0.002, -0.0125, 0.002))
        o = SA.BY_ball("dwd_es", 0.0040, m["dw_beadw"], h, 12, 10)
        o.location = q + np.array((s * 0.002 - 0.006, -0.0275, 0.0085))
    for i, (z, dz, w, ln_) in enumerate(((0.112, 0.010, 0.064, 0.112), (0.101, -0.008, 0.056, 0.082))):
        def bill(u, v, z=z, dz=dz, w=w, ln_=ln_, i=i):
            b = G2 * v                                          # rounded in front like a spoon
            x = (2 * u - 1) * w * np.cos(b) ** 0.55 * (1 + 0.10 * np.sin(2 * b))
            return x, -0.082 - ln_ * np.sin(b), z + dz * np.sin(b) * 2 - 0.020 * (x / w) ** 2 + 0.012 * np.sin(PI * np.sin(b)) * (1 if i == 0 else -1)
        K.sheet("dwd_bill", bill, 40, 40, m["dw_bill"], h, 0.007)
    GK.cuffs(p, m, "dw_yeld")
    p.fz = [Fuzz(f"dwd_fz{i}", p.sl[i], 2600, m["dw_fluff"], 0.034, 0.0040, 11 + i) for i in range(2)]
    st_, hi = p.stand, p.hide

    def stand(*a, **kw):
        M = st_(*a, **kw)
        for q in p.fz:
            q.lay()
        return M

    def hide():
        hi()
        for q in p.fz:
            q.lay(False)
    p.stand, p.hide = stand, hide
    ob = p.objs
    p.objs = lambda: list(ob()) + [q.o for q in p.fz]
    p.hide()
    return p


def mom_(m):
    return TG._mama(dict(m, ti_sk=m["bz_sk"], ti_hd=m["bz_hd"], ti_nl=m["bz_nl"]), "dw_teal", "bz_hair2")


def sleeve(m, name, s):
    """My arm from my side."""
    import wadi as WD
    if "dw_hd" not in m:
        a = (0.400, 0.245, 0.175)
        m["dw_hd"], m["dw_nl"] = RU.skin("dw_hd", a, tuple(q * 0.88 for q in a), (a[0], a[1] * 0.66, a[2] * 0.62), tuple(q * 0.45 for q in a), 0.03), D.mat("dw_nl", (0.500, 0.320, 0.250), 0.35)
    return WD.Sleeve(name, dict(m, boyskin=m["dw_hd"], nnail=m["dw_nl"], pyj=m["dw_lav"], pyja=m["dw_lav"], band_=m["dw_lavd"]), s)


def fluffball(m):
    """What looks out of the last parcel: something yellow, and a bill."""
    e = H.empty("dw_fb")
    o = SA.BY_ball("dw_fbb", 0.17, m["dw_yel"], e, 40, 30)
    o.scale = (1.15, 1.0, 0.62)
    r = np.random.default_rng(3)
    d = r.normal(size=(4200, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    d[:, 2] = np.abs(d[:, 2])
    k = np.array((0.17 * 1.15, 0.17, 0.17 * 0.62))
    N = d / k
    N /= np.linalg.norm(N, axis=1)[:, None]
    RI.fleece("dw_fbf", d * k, N, np.clip(YEL[None] * r.uniform(0.86, 1.12, (len(d), 1)), 0, 1), m["dw_fluff"], e, 0.045, 0.0044, (0.3, 0.2, -0.5), 4, 0.8)

    K.sheet("dw_fbl", lambda u, v: ((2 * u - 1) * 0.075 * np.cos(G2 * v) ** 0.55, -0.12 - 0.13 * np.sin(G2 * v), 0.055 + 0.025 * v - 0.02 * ((2 * u - 1) * np.cos(G2 * v) ** 0.55) ** 2), 30, 30, m["dw_bill"], e, 0.008)
    e.matrix_world = FAR
    return e


def hay(m, r=0.112, n=1300, seed=2, name="dw_hy"):
    o = _straws(name, n, r, m["dw_hay"], seed, 0.0, 0.05)
    o.matrix_world = FAR
    return o


def shade(m):
    """Something very large that is only ever seen by the sun."""
    e = H.empty("dw_big")
    for at, r in (((0, 0, 0), (2.3, 2.3, 2.9)), ((0, 0.3, -5.4), (6.2, 2.2, 3.0)), ((0, 0.2, -2.6), (1.2, 1.2, 1.6))):
        o = SA.BY_ball("dw_bigb", 1.0, m["dw_stone"], e, 40, 28)
        o.location, o.scale = at, r
        for k in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission"):
            setattr(o, k, False)
    e.matrix_world = FAR
    return e


def pen(m):
    """A thick marker: the tip at the origin, it points down."""
    e = H.empty("dw_pen")
    lathe("dw_pn", [(0.0001, 0.0), (0.0022, 0.001), (0.0045, 0.010), (0.0085, 0.020), (0.0095, 0.028), (0.0095, 0.115), (0.0085, 0.122), (0.0001, 0.123)], m["dw_lamp"], e, (0, 0, 0), 28)
    e.matrix_world = FAR
    return e


def covers(m):
    """Two strips of the same paper: what I have not written yet. 0.57 of the card wide, 0.17 of it high."""
    L = []
    for i in range(2):
        w, h = 0.24 * 0.57, 0.336 * 0.165
        o = VD.leaflet(f"dw_cvr{i}", [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0.2, 0.012 + 0.0 * i), (0.8, 0.012), (0.8, 0.088), (0.2, 0.088)], m["dw_mine"], None)
        o.matrix_world, o.visible_shadow = FAR, False
        L.append(o)
    return L


# ---------------------------------------------------------------- all of it, from far above
ISL = V3((0.0, 0.0, 0.0))                                       # the island; the church stands on it, the well is inside
CH_, CW, CL, CE, CR = 1.0, 6.0, 9.0, 8.0, 14.0                  # the church: floor, half width, half length, eaves, ridge
SWZ = -3.6                                                      # the water in the well


def foot(x, y):
    """How far inside a footprint (0 at its edge, 1 well inside), left foot, toes to +Y, 118 long."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    f = lambda cx, cy, a, b, r=0.0: 1 - np.hypot(((x - cx) * math.cos(r) + (y - cy) * math.sin(r)) / a, ((y - cy) * math.cos(r) - (x - cx) * math.sin(r)) / b)    # noqa: E731
    d = np.stack([f(0, 2, 26, 27) * 26, f(-4.5, -22, 17.5, 40) * 17.5, f(-3, -52, 17.5, 21) * 17.5, f(-6, -30, 15, 34) * 15, f(16.5, 38.5, 9.2, 12.0, -0.10) * 9.2, f(1.0, 41.0, 6.2, 8.0, 0.0) * 6.2, f(-11.0, 37.0, 5.4, 7.0, 0.12) * 5.4, f(-20.0, 30.5, 4.7, 6.0, 0.25) * 4.7, f(-27.0, 22.0, 4.0, 5.0, 0.4) * 4.0])
    return d.max(0)


STEPS = [(0.0, 0.0, 1, 0.0), (92.0, 178.0, -1, -0.10), (18.0, 372.0, 1, -0.05), (120.0, 560.0, -1, -0.12), (56.0, 760.0, 1, -0.06), (170.0, 960.0, -1, -0.14)]


def land(x, y):
    """Height of the land and how far one is inside a print."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = 3.2 * np.sin(0.0135 * x + 0.6) * np.sin(0.0115 * y + 0.4) + 1.6 * np.sin(0.031 * x + 0.017 * y) + 0.5 * np.sin(0.083 * x - 0.061 * y)
    z = z * sm((np.hypot(x / 60, (y + 6) / 86) - 0.72) / 0.7) + 2.6
    hills = 60 * sm((y - 900) / 700) * (1 + 0.35 * np.sin(0.0062 * x + 1.0) + 0.18 * np.sin(0.017 * x))
    z = z + hills + 9 * sm((np.abs(x) - 330) / 300)
    ins = np.full(x.shape, -1e9)
    for a, b, s, r in STEPS:
        u, v = (x - a) * math.cos(r) + (y - b) * math.sin(r), (y - b) * math.cos(r) - (x - a) * math.sin(r)
        ins = np.maximum(ins, foot(s * u, v))
    k = sm(ins / 4.5 + 0.35)
    rim = 1.5 * np.exp(-((ins + 3.4) / 2.2) ** 2)
    return z * (1 - k) - 3.2 * k + rim, ins


class Story:
    """The egg, the duck, the well, the church, the island, the lake. set(on, t, wings, lid, roof (0 open .. 1 shut))."""

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("dw_sto")
        # the land: fine in the middle, coarse far out
        g = np.linspace(-1, 1, 700)
        X = 640 * np.sign(g) * np.abs(g) ** 1.45
        h_ = np.linspace(0, 1, 900)
        Y = -130 + 1500 * h_ ** 1.45
        X, Y = np.meshgrid(X, Y)
        Z, ins = land(X, Y)
        d0 = np.hypot(X / 13.0, (Y - 1) / 15.0)                 # the island in the middle of the lake
        Z = np.where(d0 < 1.6, np.maximum(Z, 1.0 * (1 - sm((d0 - 0.80) / 0.45)) - 3.2 * sm((d0 - 0.80) / 0.45)), Z)
        in_ = (np.abs(X) < CW - 0.2) & (np.abs(Y) < CL - 0.2)
        Z = np.where(in_, -9.0, Z)
        i = np.arange(X.size).reshape(X.shape)
        F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        sn, sh, gr = np.array((0.560, 0.625, 0.700)), np.array((0.130, 0.165, 0.180)), np.array((0.400, 0.520, 0.520))
        k = np.exp(-((ins - 0.2) / 1.6) ** 2)[..., None]
        f = (0.5 + 0.5 * np.sin(0.052 * X + 1.7 * np.sin(0.021 * Y)) * np.sin(0.044 * Y + 1.3 * np.sin(0.017 * X)))[..., None]
        T_ = sn * (0.80 + 0.20 * f) * (1 - 0.35 * sm((f - 0.6) / 0.3)) + gr * 0.35 * sm((f - 0.6) / 0.3)
        T_ = T_ * (1 - k) + sh * k
        o = MC.put("dw_landm", GN.tonemesh("dw_landm", np.stack([X, Y, Z], -1).reshape(-1, 3), F, T_.reshape(-1, 3), m["dw_land"]), None, r)
        for q, (a, b, s, rr) in enumerate(STEPS):
            if q:
                Q.plane("dw_lkf", a - 60, a + 60, b - 95, b + 70, 0.0, m["dw_lakef"], 2, 2, r)
            else:                                               # not through the church
                for x0, x1, y0, y1 in ((-60, -5, -95, 70), (5, 60, -95, 70), (-5, 5, -95, -8), (-5, 5, 8, 70)):
                    Q.plane("dw_lkf", x0, x1, y0, y1, 0.0, m["dw_lakef"], 2, 2, r)
        # trees, a village, a road
        rng = random.Random(12)
        fir = GT.fir_mesh(m["dw_firf"], 2, 9.0)
        sp = []
        nr = np.random.default_rng(6)
        px, py = nr.uniform(-520, 520, 60000), -110 + 1260 * nr.random(60000) ** 1.2
        pz, pi_ = land(px, py)
        den = 0.5 + 0.5 * np.sin(0.019 * px + 2.0 * np.sin(0.012 * py)) * np.sin(0.016 * py + 1.6 * np.sin(0.011 * px))
        ok = (pi_ < -5.5) & (den > 0.62) & (np.hypot(px, py) > 70)
        for a, b, c in list(zip(px[ok], py[ok], pz[ok]))[:9000]:
            sp.append((float(a), float(b), float(c) - 0.4, rng.uniform(0.7, 1.4), rng.uniform(0, 6)))
        W.scatter("dw_firff", fir, sp).parent = r
        L, R_, Wn = [], [], []
        for i in range(40):
            a, b = -88 + 11.5 * (i % 6) - 9 * S(1.7 * i), 62 + 12.5 * (i // 6) + 5 * S(2.3 * i)
            z, q = (float(v) for v in land(a, b))
            if q > -6:
                continue
            M = tr((a, b, z)) @ rot(rng.uniform(-0.5, 0.5) + G2 * (i % 2), 4, "Z")
            L.append((M @ tr((0, 0, 1.4)), (6.0, 5.0, 3.6)))
            for s in (-1, 1):
                R_.append((M @ tr((0, s * 1.36, 4.35)) @ rot(-s * 0.80, 4, "X"), (6.6, 3.9, 0.35)))
            for x in (-1.6, 1.4):
                for s in (-1, 1):
                    Wn.append((M @ tr((x, s * 2.52, 1.6)), (1.0, 0.12, 1.2)))
        BZ.boxes("dw_vil", L, m["dw_trim"], r), BZ.boxes("dw_vir", R_, m["dw_snow"], r), BZ.boxes("dw_viw", Wn, m["dw_win1"], r)
        # the church: walls, tower, roof in two halves
        w, l_ = CW, CL
        for s in (-1, 1):
            bx("dw_cw", (s * (w - 0.3), 0, (CH_ + CE) / 2 - 0.5), (0.6, 2 * l_ - 1.26, CE - CH_ + 1.0), m["dw_china"], r, 0.0)
            for y in np.linspace(-l_ + 1.6, l_ - 1.6, 6):
                bx("dw_cb_", (s * (w + 0.35), y, 3.2), (0.8, 0.7, 6.4), m["dw_china"], r, 0.05), bx("dw_cbs", (s * (w + 0.35), y, 6.5), (0.9, 0.8, 0.25), m["dw_snow"], r, 0.08)
            for y in np.linspace(-l_ + 2.95, l_ - 2.95, 5):
                bx("dw_cwn", (s * (w - 0.01), y, 4.6), (0.08, 0.9, 3.4), m["dw_win0"], r, 0.0)
        for s in (-1, 1):
            o = RI.plate("dw_cg", [(-w, 0), (w, 0), (w, CE), (0, CR - 0.2), (-w, CE)], 0.6, m["dw_china"])
            o.parent, o.matrix_local = r, tr((0, s * (l_ - 0.3), 0))
        self.hole = 1.25
        o = RI.plate("dw_cf", [(-w + 0.6, -l_ + 0.6), (w - 0.6, -l_ + 0.6), (w - 0.6, l_ - 0.6), (-w + 0.6, l_ - 0.6)], 0.3, m["dw_flag"], [[((self.hole + 0.1) * C(a), (self.hole + 0.1) * S(a)) for a in np.linspace(0, 2 * PI, 72, False)]])
        me = o.data
        me.transform(rot(-G2, 4, "X")), me.transform(tr((0, 0, CH_ - 0.15)))
        o.parent = r
        for s in (-1, 1):                                       # benches
            for y in (-6.6, -5.2, -3.8, 3.8, 5.2, 6.6):
                bx("dw_pew", (s * 2.9, y, CH_ + 0.25), (3.4, 0.45, 0.5), m["dw_wood"], r, 0.02), bx("dw_pwb", (s * 2.9, y + 0.24 * (1 if y > 0 else -1), CH_ + 0.55), (3.4, 0.09, 1.1), m["dw_wood"], r, 0.02)
        self.rf = []
        sl, L_ = math.atan2(CR - CE, w), math.hypot(CR - CE, w) + 0.7
        for s in (-1, 1):
            e = H.empty("dw_crf", r, (s * w, 0, CE))
            q = H.empty("dw_crq", e)
            o = bx("dw_crp", (0, 0, 0), (L_, 2 * l_ + 0.9, 0.30), m["dw_roof"], None, 0.0)
            o.parent, o.matrix_local = q, rot(s * sl, 4, "Y") @ tr((-s * (L_ / 2 - 0.7), 0, 0.10))
            o = bx("dw_crs", (0, 0, 0), (L_ - 0.1, 2 * l_ + 0.8, 0.22), m["dw_snow"], None, 0.09)
            o.parent, o.matrix_local = q, rot(s * sl, 4, "Y") @ tr((-s * (L_ / 2 - 0.7), 0, 0.33))
            if s > 0:
                o = bx("dw_crr", (0, 0, 0), (0.9, 2 * l_ + 0.84, 0.30), m["dw_snow"], None, 0.12)
                o.parent, o.matrix_local = q, tr((-w, 0, CR - CE + 0.48))
            self.rf.append((e, s))
        t = H.empty("dw_tow", r, (0, -l_ - 1.6, 0))
        bx("dw_tw", (0, 0, 8.5), (4.6, 4.6, 17.0), m["dw_china"], t, 0.0), bx("dw_tc", (0, 0, 17.1), (5.2, 5.2, 0.5), m["dw_china"], t, 0.05)
        for i in range(4):
            q = H.empty("dw_tq", t)
            q.rotation_euler.z = i * G2
            bx("dw_tn", (0, -2.32, 13.8), (1.3, 0.1, 3.0), m["dw_win1"], q, 0.0)
        o = lathe("dw_spi", [(3.35, 17.3), (2.2, 20.5), (0.12, 31.0), (0.0001, 31.2)], m["dw_roof"], t, (0, 0, 0), 4, False)
        o.rotation_euler.z = PI / 4
        for q in o.data.polygons:
            q.use_smooth = False
        bx("dw_cr1", (0, 0, 32.3), (0.16, 0.16, 2.4), m["bi_brass"], t, 0.0), bx("dw_cr2", (0, 0, 32.6), (1.3, 0.161, 0.161), m["bi_brass"], t, 0.0)
        # the well inside it
        self.st = stones("dw_swl", (0, 0, 0), self.hole, SWZ - 0.4, CH_ + 0.72, m["dw_block"], 9, 0.30, 0.20, (0.360, 0.390, 0.420), SWZ + 1.2)
        self.st.parent = r
        lathe("dw_swo", [(self.hole + 0.02, CH_ + 0.70), (self.hole + 0.06, CH_ + 0.78), (self.hole + 0.32, CH_ + 0.78), (self.hole + 0.38, CH_ + 0.70), (self.hole + 0.38, CH_ - 0.02)], m["dw_pill"], r, (0, 0, 0), 96, False)
        Q.plane("dw_swa", -1.5, 1.5, -1.5, 1.5, SWZ, m["dw_wat2"], 2, 2, r)
        # the duck: white, the egg between her wings
        d = self.dk = H.empty("dw_dck", r)
        rows = []
        for y, x_, z_, c in ((-0.30, 0.0, 0.0, 0.10), (-0.285, 0.055, 0.060, 0.085), (-0.22, 0.125, 0.105, 0.055), (-0.10, 0.175, 0.128, 0.030), (0.03, 0.182, 0.125, 0.030), (0.15, 0.150, 0.100, 0.050), (0.25, 0.095, 0.060, 0.090), (0.33, 0.050, 0.026, 0.140), (0.385, 0.012, 0.008, 0.175)):
            rows.append([(x_ * S(a), y, c + z_ * C(a) * (0.72 if C(a) > 0 else 0.8)) for a in [2 * PI * i / 48 for i in range(48)]])
        R2 = np.array(rows)
        u = np.linspace(0, len(R2) - 1, 60)
        R3 = np.stack([SA.catmull([tuple(p) for p in R2[:, i]], 60) if False else np.stack([np.interp(u, np.arange(len(R2)), R2[:, i, q]) for q in range(3)], 1) for i in range(48)], 1)
        for _ in range(6):
            R3[1:-1] = 0.25 * R3[:-2] + 0.5 * R3[1:-1] + 0.25 * R3[2:]
        D.loft("dw_dbd", [[tuple(p) for p in q] for q in R3], m["dw_china"], d, cap=True)
        D.tube("dw_dnk", [V3((0, -0.20, 0.08)), V3((0, -0.285, 0.17)), V3((0, -0.300, 0.27)), V3((0, -0.300, 0.34))], 0.052, m["dw_china"], d)
        o = SA.BY_ball("dw_dhd", 0.078, m["dw_china"], d, 32, 24)
        o.location, o.scale = (0, -0.315, 0.365), (0.92, 1.12, 0.96)
        for s in (-1, 1):
            o = SA.BY_ball("dw_dey", 0.0115, m["dw_bead"], d, 16, 12)
            o.location = (s * 0.060, -0.352, 0.390)

        K.sheet("dw_dbl", lambda u, v: ((2 * u - 1) * 0.040 * (1 - 0.25 * v), -0.375 - 0.095 * v, 0.352 - 0.012 * v - 0.012 * (2 * u - 1) ** 2), 14, 12, m["dw_lamp"], d, 0.010)
        self.wg = []
        for s in (-1, 1):
            e = H.empty("dw_dwe", d, (s * 0.145, -0.02, 0.100))
            K.sheet("dw_dwg", lambda u, v, s=s: (s * (-0.158 * u + 0.018 * np.sin(PI * u)), -0.155 + 0.415 * v + 0.05 * u * v, 0.075 * np.sin(G2 * u) * np.sin(PI * np.clip(v * 1.02 + 0.03, 0, 1)) ** 0.7 + 0.012 * np.sin(PI * u)), 30, 40, m["dw_china"], e, 0.008)
            self.wg.append((e, s))
        self.lid = []
        for s in (-1, 1):                                       # the lid of the well, in two halves
            e = H.empty("dw_lde", r, (s * (self.hole + 0.10), 0, CH_ + 0.80))
            P = [(0, -1.3)] + [(-s * (self.hole + 0.10) + s * (self.hole + 0.10) * C(a), (self.hole + 0.08) * S(a)) for a in np.linspace(-G2, G2, 30)]
            P = [(-s * (self.hole + 0.095), -(self.hole + 0.08))] + [(-s * (self.hole + 0.10) + s * (self.hole + 0.08) * C(a), (self.hole + 0.08) * S(a)) for a in np.linspace(-G2, G2, 40)] + [(-s * (self.hole + 0.095), self.hole + 0.08)]
            q = RI.plate("dw_ldp", P, 0.07, m["dw_wood"])
            q.parent, q.matrix_local = e, tr((0, 0, 0.035)) @ rot(-G2, 4, "X")
            self.lid.append((e, s))
        self.set(False)

    def set(self, on=True, t=0.0, wings=1.0, lid=1.0, roof=1.0):
        self.root.matrix_world = tr((0, 0, 0)) if on else FAR
        self.dk.matrix_basis = tr((0.0, 0.02, SWZ + 0.012 * S(1.9 * t))) @ rot(0.10 * S(0.9 * t), 4, "Z") @ rot(0.02 * S(1.9 * t + 1), 4, "X")
        for e, s in self.wg:
            e.rotation_euler.y = s * 1.55 * (1 - wings)
        for e, s in self.lid:
            e.rotation_euler.y = s * 2.7 * (1 - lid)
        for e, s in self.rf:
            e.rotation_euler.y = s * 1.95 * (1 - roof)
        self.m["_wavef"].default_value = 0.10 * t

    def nest(self):
        """Where the egg lies."""
        return self.dk.matrix_basis @ tr((0, 0.045, 0.118)) @ rot(-1.35, 4, "X") @ tr((0, 0, -0.040))

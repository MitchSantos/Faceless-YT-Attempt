"""EP110: two houses that look at each other over a fence. Ours on the left (x < 0), brick and apricot; the empty one on the right.
Both have one real room with a real window in the wall that faces the other house, so whoever stands inside can be seen from the other side.
Then: his jar (amphora.py paints it anew for every picture), Dad's cup, the lamp, the party, his mailbox, a trumpet, a suitcase, a postcard.
Floors are at z = 0, the ground outside lies at GZ. Fronts look to -Y (y = 0). Metres.
SEA GREEN belongs to whoever is Nobody."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import amphora as AM
import askew as AK
import barbe as A
import basso as BS_
import bazyl as BA
import bengal as B
import birch as BI
import belle as BL
import biscuit as BC
import boto as BT
import breizh as BZ
import detail as D
import dresser as DR
import eire as E
import ginkgo as GK
import gott as GT
import gumnut as GN
import hag as H
import lea as LE
import machi as MA
import marche as MC
import ruban as RU
import salar as SA
import skein as SN
import skogs as SK
import soot as SO
import souris as RI
import station as Q
import tackle as TK
import tangren as TG
import umi as U
import varde as VD
import village as V
import vitrine as VI
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
G2 = PI / 2
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
FAR = tr((0, 0, -300))
GZ = -0.36
CX, HW, HD, HE, HR = 5.1, 2.5, 6.2, 2.72, 4.75                  # the middle of a house, half its width, its depth, eaves, ridge
RB, RH = 4.87, 2.50                                             # the back wall of the room, its ceiling
WY0, WY1, WZ0, WZ1 = 1.72, 2.98, 0.98, 2.04                     # the window that looks at the neighbours
DW, DH = 0.45, 2.06                                             # half a door, its height
SEA, SEAL = (0.020, 0.330, 0.250), (0.10, 1.0, 0.70)
RED = (0.600, 0.085, 0.022)


def sm(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- materials
def turns(name, a, b, axis=None, rough=0.95):
    """Cloth that can change from a (0) to b (1). axis: it changes from below, the value is the height in the world."""
    m, nt, p, tc, L, N = BA._mat(name)
    p.inputs["Roughness"].default_value = rough
    no = N("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 210.0
    L(tc.outputs["Object"], no.inputs["Vector"])
    mx = N("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value, mx.inputs[7].default_value = (*a, 1), (*b, 1)
    if axis:
        g, s, n2, ad, mr = N("ShaderNodeNewGeometry"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeTexNoise"), N("ShaderNodeMath"), N("ShaderNodeMath")
        n2.inputs["Scale"].default_value = 26.0
        L(g.outputs["Position"], s.inputs[0]), L(g.outputs["Position"], n2.inputs["Vector"])
        ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.10
        L(n2.outputs[0], ad.inputs[0]), L(s.outputs[2], ad.inputs[2])
        mr.operation = "LESS_THAN"
        L(ad.outputs[0], mr.inputs[0]), L(mr.outputs[0], mx.inputs[0])
        v = mr.inputs[1]
        v.default_value = -50.0
    else:
        v = mx.inputs[0]
        v.default_value = 0.0
    dk = N("ShaderNodeMix")
    dk.data_type, dk.blend_type = "RGBA", "MULTIPLY"
    dk.inputs[0].default_value = 1.0
    rp = N("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.62, 0.62, 0.62, 1), (1.18, 1.18, 1.18, 1)
    L(no.outputs[0], rp.inputs[0]), L(mx.outputs[2], dk.inputs[6]), L(rp.outputs[0], dk.inputs[7]), L(dk.outputs[2], p.inputs["Base Color"])
    bm = N("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.5
    bm.inputs["Distance"].default_value = 0.004
    L(no.outputs[0], bm.inputs["Height"]), L(bm.outputs[0], p.inputs["Normal"])
    return m, v


def mats():
    m = AK.mats()
    n, g = D.mat, Q.gloss
    for k, (a, b) in dict(o=((0.290, 0.118, 0.074), (0.225, 0.086, 0.052)), h=((0.330, 0.290, 0.225), (0.250, 0.215, 0.160))).items():
        m[f"it_wall{k}"], m[f"it_wally{k}"] = (VD.stripes(f"it_wall{i}{k}", [a, b], 0.170, "Z", 0.8, 0.001) for i in "xy")
    m["it_trimo"], m["it_trimh"] = n("it_trimo", (0.660, 0.560, 0.410), 0.6, (0.590, 0.495, 0.355), 30, 0.08), n("it_trimh", (0.420, 0.370, 0.295), 0.8, (0.250, 0.205, 0.150), 9, 0.4)
    m["it_dooro"], m["it_doorh"] = n("it_dooro", (0.560, 0.255, 0.080), 0.5, (0.490, 0.215, 0.064), 30, 0.08), n("it_doorh", (0.125, 0.085, 0.056), 0.7, (0.080, 0.052, 0.034), 12, 0.3)
    m["it_roofo"] = BZ.blocks("it_roofo", (0.120, 0.060, 0.045), (0.165, 0.085, 0.060), (0.045, 0.026, 0.020), 0.26, 0.17, 0.5, True, 0.010, 0.85)
    m["it_roofh"] = BZ.blocks("it_roofh", (0.105, 0.086, 0.070), (0.150, 0.122, 0.096), (0.040, 0.032, 0.026), 0.26, 0.17, 0.5, True, 0.010, 0.85)
    m["it_shut"] = n("it_shut", (0.170, 0.105, 0.064), 0.8, (0.100, 0.062, 0.038), 14, 0.4)
    m["it_stone"] = n("it_stone", (0.230, 0.205, 0.180), 0.95, (0.150, 0.132, 0.114), 9, 0.7)
    m["it_deck"] = U._wood("it_deck", (0.300, 0.225, 0.155), (0.170, 0.122, 0.080), "x", 5.0, 0.6)
    m["it_fence"] = n("it_fence", (0.600, 0.510, 0.380), 0.8, (0.450, 0.370, 0.265), 7, 0.4)
    m["it_road"], m["it_walk"] = n("it_road", (0.070, 0.062, 0.058), 0.95, (0.048, 0.042, 0.040), 30, 0.4), n("it_walk", (0.300, 0.265, 0.225), 0.95, (0.240, 0.210, 0.175), 6, 0.4)
    for i in range(2):
        q = V.emit(f"it_att{i}", ((1.0, 0.72, 0.40), SEAL)[i], 1.0)
        m[f"it_att{i}"], m[f"_att{i}"] = q[0], q[1].inputs["Emission Strength"]
        q[1].inputs["Base Color"].default_value = (0.020, 0.018, 0.018, 1)
    # our room
    m["it_papx"], m["it_papy"] = (VD.stripes("it_pap" + ax.lower(), [(0.560, 0.390, 0.240), (0.620, 0.450, 0.290), (0.560, 0.390, 0.240), (0.440, 0.215, 0.120)], 0.340, ax, 0.05, 0.0) for ax in "XY")
    m["it_ceil"] = n("it_ceil", (0.560, 0.500, 0.410), 0.95, (0.505, 0.450, 0.365), 5, 0.05)
    m["it_floor"] = BC.boards("it_floor", (0.230, 0.120, 0.058), (0.130, 0.064, 0.030))
    m["it_wood"], m["it_woodz"] = U._wood("it_wood", (0.300, 0.150, 0.066), (0.170, 0.080, 0.034), "x", 4.0, 0.2), U._wood("it_woodz", (0.300, 0.150, 0.066), (0.170, 0.080, 0.034), "z", 4.0, 0.2)
    m["it_cab"], m["it_top"] = n("it_cab", (0.440, 0.250, 0.120), 0.6, (0.385, 0.212, 0.098), 20, 0.06), g(n("it_top", (0.520, 0.440, 0.330), 0.5, (0.430, 0.355, 0.260), 40, 0.05), 0.35, 0.4)
    m["it_cloth"] = VD.stripes("it_cloth", [(0.640, 0.540, 0.395), (0.640, 0.540, 0.395), (0.500, 0.165, 0.085), (0.640, 0.540, 0.395)], 0.34, "X", 0.2, 0.0)
    m["it_china"], m["it_chinar"] = g(n("it_china", (0.720, 0.660, 0.540), 0.2), 0.12, 0.6), g(n("it_chinar", (0.480, 0.130, 0.060), 0.2), 0.12, 0.6)
    m["it_pasta"], m["it_sauce"] = g(n("it_pasta", (0.700, 0.500, 0.200), 0.5), 0.4, 0.4), g(n("it_sauce", (0.420, 0.055, 0.018), 0.5, (0.330, 0.040, 0.014), 60, 0.3), 0.3, 0.5)
    m["it_shade"], m["_shade"] = (lambda q: (q[0], q[1].inputs["Emission Strength"]))(V.emit("it_shade", (1.0, 0.66, 0.34), 1.0))
    m["it_rug"] = VD.stripes("it_rug", [(0.330, 0.085, 0.045), (0.560, 0.380, 0.180), (0.330, 0.085, 0.045), (0.150, 0.080, 0.050)], 0.62, "Y", 0.5, 0.004)
    m["it_curt"] = VD.stripes("it_curt", [(0.600, 0.360, 0.170), (0.660, 0.440, 0.240)], 0.10, "Y", 0.2, 0.0)
    # his room
    m["it_hpapx"], m["it_hpapy"] = (VD.stripes("it_hpap" + ax.lower(), [(0.330, 0.290, 0.225), (0.375, 0.330, 0.255), (0.330, 0.290, 0.225), (0.270, 0.225, 0.165)], 0.300, ax, 0.3, 0.004) for ax in "XY")
    m["it_ghost"] = n("it_ghost", (0.480, 0.430, 0.335), 0.95, (0.440, 0.390, 0.300), 12, 0.1)
    m["it_hceil"], m["it_hfloor"] = n("it_hceil", (0.360, 0.320, 0.260), 0.95, (0.270, 0.230, 0.180), 2.2, 0.2), BC.boards("it_hfloor", (0.185, 0.128, 0.084), (0.105, 0.070, 0.044))
    m["it_matt"], m["it_blank"] = VD.stripes("it_matt", [(0.520, 0.460, 0.360), (0.520, 0.460, 0.360), (0.300, 0.220, 0.160)], 0.13, "X", 0.4, 0.002), n("it_blank", SEA, 0.95, tuple(0.72 * q for q in SEA), 160, 0.6)
    m["it_bulb"], m["_bulb110"] = (lambda q: (q[0], q[1].inputs["Emission Strength"]))(V.emit("it_bulb", SEAL, 1.0))
    # his jar
    m["it_glaze"] = VD.printed("it_glaze", "nobody_jar.jpg")[0]
    g(m["it_glaze"], 0.30, 0.55)
    # people
    m["it_mine"], m["_lev0"] = turns("it_mine", RED, SEA, True)
    m["it_mined"], m["_lev1"] = turns("it_mined", tuple(0.62 * q for q in RED), tuple(0.62 * q for q in SEA), True)
    m["it_his"], m["_his0"] = turns("it_his", SEA, (0.340, 0.250, 0.165))
    m["it_hisd"], m["_his1"] = turns("it_hisd", tuple(0.62 * q for q in SEA), (0.215, 0.155, 0.100))
    m["it_canv"], m["it_jean"] = n("it_canv", (0.180, 0.135, 0.090), 0.95, (0.130, 0.095, 0.062), 200, 0.5), n("it_jean", (0.110, 0.074, 0.050), 0.95, (0.080, 0.052, 0.034), 200, 0.4)
    m["it_apr"], m["it_aprd"] = n("it_apr", (0.660, 0.370, 0.150), 0.95, (0.560, 0.300, 0.115), 200, 0.5), n("it_aprd", (0.460, 0.235, 0.085), 0.95, (0.370, 0.185, 0.064), 200, 0.5)
    m["it_cream"] = n("it_cream", (0.560, 0.450, 0.310), 0.95, (0.475, 0.375, 0.250), 200, 0.5)
    m["it_check"] = TK.plaid("it_check", (0.250, 0.150, 0.080), (0.420, 0.270, 0.140), (0.560, 0.420, 0.260))
    m["it_cord"] = n("it_cord", (0.105, 0.070, 0.046), 0.95, (0.075, 0.050, 0.032), 240, 0.5)
    # things
    m["it_brass"] = BI._metal(g(n("it_brass", (0.780, 0.480, 0.150), 0.25, (0.680, 0.400, 0.110), 30, 0.05), 0.22, 0.6), 1.0)
    m["it_mug"] = VD.printed("it_mug", "nobody_mug.jpg")[0]
    g(m["it_mug"], 0.18, 0.55)
    m["it_mugi"], m["it_raw"] = g(n("it_mugi", (0.560, 0.480, 0.360), 0.2), 0.15, 0.55), n("it_raw", (0.620, 0.500, 0.360), 0.95)
    m["it_lampc"] = g(n("it_lampc", (0.560, 0.200, 0.070), 0.3, (0.480, 0.165, 0.055), 12, 0.05), 0.18, 0.55)
    m["it_box"], m["it_rent"], m["it_card"] = (VD.printed("it_" + a, f"nobody_{a}.jpg")[0] for a in ("box", "rent", "card"))
    m["it_tin"] = n("it_tin", (0.300, 0.205, 0.135), 0.5, (0.210, 0.140, 0.090), 8, 0.2)
    m["it_case"], m["it_cased"] = n("it_case", (0.300, 0.155, 0.070), 0.6, (0.235, 0.115, 0.050), 14, 0.2), n("it_cased", (0.130, 0.066, 0.032), 0.6)
    m["it_choc"], m["it_icing"] = n("it_choc", (0.115, 0.048, 0.022), 0.7, (0.090, 0.036, 0.016), 60, 0.4), n("it_icing", (0.720, 0.460, 0.220), 0.6)
    for i, c in enumerate(((0.560, 0.120, 0.045), (0.720, 0.430, 0.160), (0.660, 0.560, 0.400), (0.300, 0.110, 0.060))):
        m[f"it_bal{i}"] = g(n(f"it_bal{i}", c, 0.25), 0.16, 0.5)
        m[f"it_can{i}"] = n(f"it_can{i}", c, 0.5)
    m["it_hat"] = VD.stripes("it_hat", [(0.560, 0.120, 0.045), (0.720, 0.430, 0.160), (0.660, 0.560, 0.400)], 0.085, "Z", 0.0, 0.0)
    m["it_flame"], m["_flame"] = (lambda q: (q[0], q[1].inputs["Emission Strength"]))(V.emit("it_flame", (1.0, 0.62, 0.22), 1.0))
    m["bars"], m["glass_"] = m["bz_iron"], m.get("glass_")
    m["chair_"], m["seat_"] = m["it_woodz"], m["ak_straw"]
    r1 = next(q for q in m["ak_turf"].node_tree.nodes if q.type == "VALTORGB").color_ramp.elements
    r1[0].color, r1[1].color = (0.120, 0.092, 0.026, 1), (0.215, 0.155, 0.046, 1)
    return m


# ---------------------------------------------------------------- outside
def gz(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = 0.030 * np.sin(0.7 * x + 0.4 * y) * np.sin(0.5 * y - 0.6 * x + 1.0) * sm((np.abs(x) - 0.0) / 1.0) * sm((y + 6.0) / 1.5) * sm((np.maximum(-y, y - HD)) / 1.0 + (np.abs(np.abs(x) - CX) > HW + 0.3))
    return GZ - 0.10 * sm((-7.88 - y) / 0.12) + z + 1.7 * sm((y - 13.0) / 30.0) + 0.05 * sm((np.abs(x) - 13) / 8) * (np.abs(x) - 13)


def gz1(x, y):
    return float(gz(x, y))


DOORX = lambda s: s * (CX + 1.38)                               # noqa: E731  the doors stand on the outer sides


class House:
    """s = -1 ours, +1 the empty one. set(on, door (radians), attic, lamp (watts), col)"""

    def __init__(self, m, s):
        self.m, self.s = m, s
        k = self.k = "o" if s < 0 else "h"
        e = self.e = H.empty("it_house" + k)
        cx, w, q = s * CX, HW, -s                               # q: the side that looks at the neighbours
        wall, wally, trim = m["it_wall" + k], m["it_wally" + k], m["it_trim" + k]
        dx = s * 1.38                                           # the door, in the house's own x
        f0, f1 = sorted((q * 0.30, q * 1.75))                   # the front window
        self.fw = (cx + f0, cx + f1)
        fz0, fz1 = 0.82, 2.02
        gable = [(-w, GZ + 0.05), (w, GZ + 0.05), (w, HE), (0, HR), (-w, HE)]
        o = RI.plate("it_fr", gable, 0.12, wall, [[(dx - DW, 0.0), (dx - DW, DH), (dx + DW, DH), (dx + DW, 0.0)], [(f0, fz0), (f0, fz1), (f1, fz1), (f1, fz0)]])
        o.parent, o.matrix_local = e, tr((cx, 0.06, 0))
        o = RI.plate("it_bk", gable, 0.12, wall)
        o.parent, o.matrix_local = e, tr((cx, HD - 0.06, 0))
        for sd in (-1, 1):
            hole = [[(WY0, WZ0), (WY0, WZ1), (WY1, WZ1), (WY1, WZ0)]] if sd == q else []
            o = RI.plate("it_sd", [(0.12, GZ + 0.05), (HD - 0.12, GZ + 0.05), (HD - 0.12, HE), (0.12, HE)], 0.12, wally, hole)
            o.parent, o.matrix_local = e, tr((cx + sd * (w - 0.06), 0, 0)) @ rot(G2, 4, "Z")
            for y in (0.07, HD - 0.07):
                bx("it_cb", (cx + sd * (w + 0.010), y, (HE + GZ) / 2), (0.05, 0.17, HE - GZ), trim, e, 0.004)
            bx("it_cb", (cx + sd * (w - 0.07), -0.012, (HE + GZ) / 2), (0.15, 0.05, HE - GZ), trim, e, 0.004)
        bx("it_fnd", (cx, HD / 2, GZ + 0.02), (2 * w + 0.03, HD + 0.03, 0.18), m["it_stone"], e, 0.02)
        # windows: frame outside, cross, frame inside, sill
        self.window(e, trim, "x", cx + f0, cx + f1, fz0, fz1, 0.06, -1)
        self.window(e, trim, "y", WY0, WY1, WZ0, WZ1, cx + q * (w - 0.06), q)
        mm = dict(m, ak_trim=trim, ak_win=[m["it_att0" if s < 0 else "it_att1"]] * 2)
        r = H.empty("it_at", e, (cx, 0, 0))
        AK._window(r, mm, -0.40, 0.40, 3.05, 3.78, 0.0, 0)
        for sd in (-1, 1):                                      # shutters; one of his hangs on a single nail
            for y in ((f0, f1) if False else ()):
                pass
            x = cx + (f0 - 0.30 if sd < 0 else f1 + 0.30)
            t = 0.0 if s < 0 or sd * s < 0 else 0.16
            u = H.empty("it_shu", e, (x, -0.035, fz1 + 0.05))
            u.rotation_euler = (0, t, 0)
            bx("it_sh", (0, 0, -0.60), (0.40, 0.035, 1.26), m["it_shut"] if s > 0 else m["it_dooro"], u, 0.006)
            BZ.boxes("it_sl", [(tr((0, -0.021, -0.06 - 0.105 * i)) @ rot(0.5, 4, "X"), (0.32, 0.012, 0.075)) for i in range(11)], m["it_shut"] if s > 0 else m["it_dooro"], u)
        # the roof
        sl, L = math.atan2(HR - HE, w), math.hypot(HR - HE, w) + 0.42
        for sd in (-1, 1):
            u = H.empty("it_rf", e)
            u.matrix_local = tr((cx, HD / 2, HR + 0.080)) @ rot(sd * sl, 4, "Y")
            o = bx("it_rfp", (0, 0, 0), (L, HD + 0.80, 0.10), m["it_roof" + k], None, 0.0)
            o.parent, o.matrix_local = u, tr((sd * L / 2, 0.003 * sd, -0.03 + 0.002 * sd))
            for y in (-HD / 2 - 0.405, HD / 2 + 0.405):
                p = bx("it_brg", (0, 0, 0), (L, 0.05, 0.19), trim, None, 0.004)
                p.parent, p.matrix_local = u, tr((sd * L / 2, y + 0.004 * sd, -0.045))
        bx("it_rdg", (cx, HD / 2, HR + 0.125), (0.20, HD + 0.76, 0.07), m["it_roof" + k], e, 0.03)
        x = cx + s * 1.2
        bx("it_chm", (x, 4.0, 4.45), (0.50, 0.50, 1.70), m["ak_brick"], e, 0.0), bx("it_chc", (x, 4.0, 5.33), (0.60, 0.60, 0.09), m["it_stone"], e, 0.01)
        # the front door
        dx += cx
        self.dx = dx
        AK._frame(e, dict(m, ak_trim=trim), dx - DW, dx + DW, 0.04, DH, -0.02, 0.10)
        SN.frame(dict(m, yn_trim=trim), e, dx - DW, dx + DW, DH, 0.125, 1)
        self.dor = H.empty("it_dor", e, (dx + s * (DW - 0.005), 0.05, 0.012))
        lf = H.empty("it_dorl", self.dor)
        lf.rotation_euler.z = PI if s > 0 else 0.0
        BC.door_(lf, dict(m), "it_door" + k, 2 * DW - 0.02, DH - 0.03, "it_dleaf" + k, 0.046)
        bx("it_thr", (dx, 0.02, -0.012), (2 * DW + 0.1, 0.30, 0.03), m["it_stone"] if s < 0 else m["it_deck"], e, 0.004)
        if s < 0:                                               # two steps and a mat
            for a, b, z in ((1.50, 0.62, -0.06), (1.80, 1.02, -0.24)):
                bx("it_step", (dx, -b / 2, z), (a, b, 0.17), m["it_stone"], e, 0.014)
            bx("it_mat", (dx, -0.33, 0.034), (0.76, 0.44, 0.020), m["it_rug"], e, 0.006)
        else:                                                   # a porch as high as a bench
            for i in range(11):
                bx("it_dk", (dx - 0.35, -0.075 - 0.14 * i, -0.036 + 0.001 * (i % 2)), (3.2, 0.132, 0.034), m["it_deck"], e, 0.004)
            bx("it_dkf", (dx - 0.35, -1.50, -0.115), (3.18, 0.030, 0.13), m["it_deck"], e, 0.0)
            for x in (dx - 1.85, dx - 0.35, dx + 1.15):
                for y in (-0.2, -1.42):
                    bx("it_dkp", (x, y, -0.2), (0.09, 0.09, 0.34), m["it_deck"], e, 0.004)
        # the lamp at the door
        lathe("it_lp", [(0.0001, 2.56), (0.03, 2.56), (0.13, 2.44), (0.12, 2.44), (0.028, 2.545), (0.0001, 2.545)], m["bz_iron"], e, (dx, -0.27, 0), 32, False)
        D.tube("it_lpa", [V3((dx, 0.0, 2.62)), V3((dx, -0.14, 2.70)), V3((dx, -0.27, 2.64)), V3((dx, -0.27, 2.55))], 0.012, m["bz_iron"], e)
        self.room(e, cx, q, f0, f1, fz0, fz1)
        self.li = BZ.lamp("it_lamp" + k, "POINT", (1.0, 0.80, 0.58) if s < 0 else SEAL, 0, 0.12)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def window(self, e, trim, ax, a0, a1, z0, z1, at, out):
        """A real opening. ax: the axis it runs along; at: the middle of the wall; out: which way is outside."""
        P = (lambda a, d, z: (a, at + out * d, z)) if ax == "x" else (lambda a, d, z: (at + out * d, a, z))    # noqa: E731
        Z = (lambda a, d, z: (a, d, z)) if ax == "x" else (lambda a, d, z: (d, a, z))    # noqa: E731
        k = 0.085
        for d, j in ((0.075, 0), (-0.085, 1)):
            for z in (z0 - k / 2, z1 + k / 2):
                bx("it_wf", P((a0 + a1) / 2, d, z), Z(a1 - a0 + 2 * k, 0.046, k), trim, e, 0.004)
            for a in (a0 - k / 2, a1 + k / 2):
                bx("it_wf", P(a, d - 0.0012, (z0 + z1) / 2), Z(k, 0.046, z1 - z0), trim, e, 0.004)
        for z in (z0 + 0.006, z1 - 0.006):
            bx("it_wj", P((a0 + a1) / 2, 0, z), Z(a1 - a0, 0.14, 0.012), trim, e, 0.0)
        for a in (a0 + 0.006, a1 - 0.006):
            bx("it_wj", P(a, 0.001, (z0 + z1) / 2), Z(0.012, 0.139, z1 - z0), trim, e, 0.0)
        bx("it_mu", P((a0 + a1) / 2, 0.012, (z0 + z1) / 2), Z(0.034, 0.03, z1 - z0), trim, e, 0.0), bx("it_mu", P((a0 + a1) / 2, 0.0125, z0 + (z1 - z0) * 0.62), Z(a1 - a0, 0.03, 0.034), trim, e, 0.0)
        bx("it_sil", P((a0 + a1) / 2, 0.12, z0 - 0.105), Z(a1 - a0 + 0.30, 0.15, 0.05), trim, e, 0.006), bx("it_sil", P((a0 + a1) / 2, -0.115, z0 - 0.100), Z(a1 - a0 + 0.24, 0.12, 0.035), trim, e, 0.006)

    def room(self, e, cx, q, f0, f1, fz0, fz1):
        """What is inside: walls with paper, an inner door, a dark hall behind it."""
        m, s = self.m, self.s
        w = HW - 0.13
        px, py, ce, fl = (m[k] for k in (("it_papx", "it_papy", "it_ceil", "it_floor") if s < 0 else ("it_hpapx", "it_hpapy", "it_hceil", "it_hfloor")))
        trim = m["it_trim" + self.k]
        dx = s * 1.38
        x0, x1 = cx - w, cx + w
        SN.flat_("it_flr", x0, x1, 0.0, HD - 0.13, 0.0, fl, e), SN.flat_("it_cei", x0, x1, 0.13, HD - 0.13, RH, ce, e)
        SN.wallx("it_iw", x0, x1, 0.13, 0, RH, px, e, [(cx + dx - DW, cx + dx + DW, 0, DH), (cx + f0, cx + f1, fz0, fz1)])
        self.idx = cx + s * 1.30                                # the inner door
        SN.wallx("it_iw", x0, x1, RB, 0, RH, px, e, [(self.idx - 0.44, self.idx + 0.44, 0, 2.02)])
        for sd in (-1, 1):
            SN.wally("it_iw", 0.13, HD - 0.13, cx + sd * w, 0, RH, py, e, [(WY0, WY1, WZ0, WZ1)] if sd == q else [])
        SN.wallx("it_iw", x0, x1, HD - 0.14, 0, RH, px, e)
        mm = dict(m, yn_trim=trim)
        SN.frame(mm, e, self.idx - 0.44, self.idx + 0.44, 2.02, RB, -1)
        bx("it_wt", (self.idx - 0.47, RB + 0.055, 1.01), (0.06, 0.11, 2.02), trim, e, 0.0), bx("it_wt", (self.idx + 0.47, RB + 0.055, 1.01), (0.06, 0.11, 2.02), trim, e, 0.0)
        for a, b in (((x0, RB - 0.012), (self.idx - 0.53, RB - 0.012)), ((self.idx + 0.53, RB - 0.012), (x1, RB - 0.012)), ((x0 + 0.012, 0.13), (x0 + 0.012, RB)), ((x1 - 0.012, 0.13), (x1 - 0.012, RB))):
            if abs(a[0] - b[0]) + abs(a[1] - b[1]) > 0.1:
                SN.skirting(mm, e, (a, b))

    def lid(self, on=True):
        """The ceiling, seen by the camera or not (for a look from above)."""
        for o in fam(self.e):
            if o.name.startswith("it_cei"):
                o.visible_camera = on

    def set(self, on=True, door=0.0, attic=0.0, lamp=0.0, at=None, col=None):
        self.e.matrix_world = Matrix.Identity(4) if on else FAR
        self.dor.rotation_euler.z = door * self.s * -1
        self.m["_att0" if self.s < 0 else "_att1"].default_value = attic
        self.li.data.energy, self.li.location = (lamp if on else 0.0), (at or (self.s * CX, 2.4, 2.18)) if on else (0, 0, -300)
        self.li.data.color = col or ((1.0, 0.80, 0.58) if self.s < 0 else SEAL)


class Street:
    """Grass, paths, the fence between us, mailboxes, a lamppost, trees and other people's roofs. set(on, near: the grass by the fence)"""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("it_street")
        r = np.random.default_rng(110)
        gx = np.concatenate([-np.geomspace(100, 9.2, 34), np.linspace(-9, 9, 130), np.geomspace(9.2, 100, 34)])
        gy = np.concatenate([-np.geomspace(60, 9.2, 26), np.linspace(-9, 9, 130), np.geomspace(9.2, 130, 44)])
        X, Y = np.meshgrid(gx, gy, indexing="ij")
        path = lambda x, y: np.exp(-((np.abs(x) - DOORX(1)) / 0.56) ** 6) * (y < 0.3)    # noqa: E731
        SA.gridfast("it_land", X, Y, gz(X, Y), m["ak_turf"], dict(pth=(0.9 * path(X, Y)).astype(np.float32))).parent = e
        for i in range(9):                                      # flagstones to both doors
            for s in (-1, 1):
                y = -1.75 - 0.52 * i
                o = bx("it_flag", (DOORX(s) + 0.05 * S(2.3 * i + s), y, gz1(DOORX(s), y) + 0.008), (0.84 + 0.08 * S(3.1 * i), 0.45, 0.030), m["it_stone"], e, 0.012)
                o.rotation_euler.z = 0.05 * S(5 * i + s)
        bx("it_walk", (0, -7.15, GZ + 0.004), (80, 1.5, 0.06), m["it_walk"], e, 0.0), bx("it_road", (0, -11.4, GZ - 0.105), (80, 6.9, 0.05), m["it_road"], e, 0.0)
        self.grass = []
        for s, n, lo, hi, tone in ((-1, 60000, 0.035, 0.085, (0.200, 0.160, 0.046)), (1, 46000, 0.05, 0.13, (0.235, 0.180, 0.062)), (1, 15000, 0.13, 0.34, (0.300, 0.225, 0.090))):
            P = np.column_stack([s * r.uniform(0.04, 8.4, n), r.uniform(-6.38, 5.5, n)])
            inside = (np.abs(np.abs(P[:, 0]) - CX) < HW + 0.06) & (P[:, 1] > -0.05)
            way = np.abs(np.abs(P[:, 0]) - DOORX(1)) < 0.44 + 0.12 * r.random(n)
            deck = (s > 0) & (np.abs(P[:, 0] - DOORX(1) + 0.35) < 1.66) & (P[:, 1] > -1.62)
            far = P[:, 1] > 3.6
            P = P[~(inside | (way & (P[:, 1] < 0)) | deck | (far & (r.random(n) < 0.5)))]
            o = DR.blades("it_gr", m["ak_blade"], P, r, lo, hi, tone, 2.4 if hi < 0.2 else 1.8, gz)
            o.parent = e
            self.grass.append(o)
        # the fence: pickets with round heads
        L = []
        for i in range(74):
            y = -6.30 + 0.17 * i
            q = rot(0.02 * S(7.1 * i), 4, "X") @ rot(0.02 * S(3.3 * i), 4, "Y")
            L += [(tr((0, y, gz1(0, y) + 0.44)) @ q, (0.022, 0.092, 0.86))]
        BZ.boxes("it_pick", L, m["it_fence"], e)
        W.scatter("it_ptop", SA.BY_ball("it_pt0", 0.046, m["it_fence"], None, 14, 10).data, [(0, -6.30 + 0.17 * i, gz1(0, -6.30 + 0.17 * i) + 0.87, 1.0, 0.0) for i in range(74)]).parent = e
        bpy.data.objects.remove(bpy.data.objects["it_pt0"])
        for z in (0.24, 0.66):
            bx("it_frl", (0.028, -0.10, GZ + z), (0.030, 12.5, 0.075), m["it_fence"], e, 0.0)
        for y in (-6.36, -2.0, 2.3, 6.2):
            bx("it_fps", (0.0, y, GZ + 0.5), (0.10, 0.10, 1.06), m["it_fence"], e, 0.008)
        # mailboxes at the walk
        for s in (-1, 1):
            q = H.empty("it_mb", e, (s * (CX + 0.42), -6.05, GZ))
            bx("it_mbp", (0, 0, 0.50), (0.075, 0.075, 1.02), m["ak_post"], q, 0.006)
            P = [(-0.105, 0.0)] + [(-0.105 * C(PI * u), 0.12 + 0.105 * S(PI * u)) for u in np.linspace(0, 1, 22)] + [(0.105, 0.0)]
            o = RI.plate("it_mbb", P, 0.44, m["it_tin"] if s > 0 else m["it_dooro"], (), 0.0)
            o.parent, o.matrix_local = q, tr((0, 0.02, 1.01))
            o = RI.plate("it_mbd", [(x * 1.05, z * 1.03) for x, z in P], 0.022, m["it_shut"], (), 0.0)
            o.parent, o.matrix_local = q, tr((0, -0.212, 1.006))
            bx("it_mbf", (-0.115, -0.06, 1.24), (0.012, 0.030, 0.16), m["it_chinar"], q, 0.002), bx("it_mbf", (-0.115, -0.075, 1.30), (0.012, 0.06, 0.055), m["it_chinar"], q, 0.002)
            if s > 0:                                           # his name hangs under it on two hooks
                q0 = q
                q = self.plate = H.empty("it_plate", q0)
                VD.leaflet("it_mbn", [(-0.30, -0.052, 0.63), (0.30, -0.052, 0.63), (0.30, -0.052, 0.91), (-0.30, -0.052, 0.91)], [(0, 0), (1, 0), (1, 1), (0, 1)], m["it_box"], q)
                bx("it_mbn", (0, -0.044, 0.77), (0.61, 0.014, 0.29), m["it_shut"], q, 0.003)
                q = q0
                K0 = lathe("it_zero", [(0.030, -0.010), (0.052, -0.010), (0.052, 0.010), (0.030, 0.010), (0.030, -0.010)], m["it_china"], q, (0, 0, 0), 40, False)
                K0.matrix_local = tr((0, -0.235, 1.115)) @ Matrix.Diagonal((0.86, 1, 1.18, 1)) @ rot(G2, 4, "X")
        self.mb = V3((CX + 0.42, -6.05, GZ))
        # the lamppost
        self.lamp = SO.lamppost(e, dict(m), (0.0, -6.75, GZ), 3.05)
        self.ball = SA.BY_ball("it_lglow", 0.085, m["it_shade"], e, 20, 14)
        self.ball.location, self.ball.visible_shadow = (0.0, -6.75, GZ + 3.24), False
        self.li = BZ.lamp("it_post", "POINT", (1.0, 0.74, 0.46), 0, 0.10)
        # trees, roofs
        rng = random.Random(8)
        m["it_leafa"], m["it_leafb"] = D.mat("it_leafa", (0.420, 0.185, 0.040), 0.8, (0.300, 0.115, 0.026), 5, 0.1), D.mat("it_leafb", (0.330, 0.215, 0.060), 0.8, (0.225, 0.135, 0.036), 5, 0.1)
        pop = [MA.bush(rng, dict(leaf=m[k]), 6400, (1.5, 1.5, 1.7)) for k in ("it_leafa", "it_leafb")]
        for i, (x, y, k) in enumerate(((-10.5, 8.5, 1.15), (-2.2, 11.5, 1.0), (1.9, 10.2, 1.2), (10.8, 7.8, 1.1), (15.5, 13, 1.4), (-16, 14, 1.4), (6.5, 14.5, 1.3), (-7.5, 15.5, 1.3), (-11.5, -1.5, 1.0), (12.2, -1.0, 1.05))):
            D.put(pop[i % 2], x, y, gz1(x, y) + 3.3 * k, k, rng.uniform(0, 6), 0.0).parent = e
            lathe("it_trk", [(0.0001, -0.2), (0.15 * k, -0.2), (0.10 * k, 2.4 * k), (0.0001, 2.4 * k)], m["ak_post"], e, (x, y, gz1(x, y)), 12, False)
        for i, (x, y, a, s, lit) in enumerate(((-14.5, 24.0, 0.10, 1.0, (1, 0, 1)), (0.5, 27.0, 0.0, 1.05, (0, 1, 0)), (14.5, 25.0, -0.12, 1.0, (1, 1, 0)), (26.0, 24.0, -0.1, 1.1, (0, 0, 1)), (-27.0, 27.0, 0.1, 1.1, (1, 0, 0)))):
            DR.cottage(dict(m, dr_hwall=m["ak_hw%d" % (i % 2)], dr_hroof=m["ak_hr"], dr_win=m["ak_win"][1], dr_dark=m["ak_dark"]), e, x, y, gz1(x, y) - 0.05, a, s, lit)
        for i, x in enumerate((-13.0, -4.5, 4.0, 13.5)):        # and across the road, where we never look for long
            DR.cottage(dict(m, dr_hwall=m["ak_hw%d" % (i % 2)], dr_hroof=m["ak_hr"], dr_win=m["ak_win"][1], dr_dark=m["ak_dark"]), e, x, -19.5, GZ, PI, 1.0, (1, 0, 1))
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True, lamp=0.0, tall=True, name=True):
        self.plate.location.z = 0.0 if name else -300.0
        self.e.location = (0, 0, 0) if on else (0, 0, -300)
        self.li.data.energy, self.li.location = (lamp if on else 0.0), (0.0, -6.75, GZ + 3.24) if on else (0, 0, -300)
        self.ball.location.z = GZ + 3.24 if lamp > 0 else -500
        self.grass[2].hide_render = self.grass[2].hide_viewport = not tall


# ---------------------------------------------------------------- our room
TAB = V3((-5.35, 2.55, 0))                                      # the middle of the table


class Kitchen:
    """What stands in our room: the counter under the window, table, chairs, plates, the lamp over it, a side table. set(on, plates, food, chairs)"""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("it_kit")
        x1 = -CX + HW - 0.13                                    # the wall with the window (it looks to -X inside)
        # counter, sink, drawers
        bx("it_cb0", (x1 - 0.30, 2.35, 0.45), (0.58, 3.30, 0.80), m["it_cab"], e, 0.004), bx("it_cbk", (x1 - 0.28, 2.35, 0.03), (0.50, 3.28, 0.06), m["it_shut"], e, 0.0)
        for a, b, c_, d in ((x1 - 0.64, x1 - 0.46, 0.68, 4.02), (x1 - 0.12, x1, 0.68, 4.02), (x1 - 0.46, x1 - 0.12, 0.68, 2.02), (x1 - 0.46, x1 - 0.12, 2.68, 4.02)):
            bx("it_ct", ((a + b) / 2, (c_ + d) / 2, 0.875), (b - a, d - c_, 0.045), m["it_top"], e, 0.0)
        for q in (((x1 - 0.29, 2.35, 0.70), (0.34, 0.66, 0.012)), ((x1 - 0.46, 2.35, 0.79), (0.012, 0.66, 0.17)), ((x1 - 0.12, 2.35, 0.79), (0.012, 0.66, 0.17)), ((x1 - 0.29, 2.02, 0.79), (0.34, 0.012, 0.17)), ((x1 - 0.29, 2.68, 0.79), (0.34, 0.012, 0.17))):
            bx("it_snk", *q, m["it_mugi"], e, 0.0)
        D.tube("it_tap", [V3((x1 - 0.07, 2.60, 0.89)), V3((x1 - 0.07, 2.60, 0.99)), V3((x1 - 0.12, 2.57, 1.035)), V3((x1 - 0.20, 2.50, 1.025)), V3((x1 - 0.215, 2.48, 0.985))], 0.012, m["it_brass"], e)
        for i in range(6):
            y = 0.70 + 3.30 * (i + 0.5) / 6
            bx("it_cd", (x1 - 0.60, y, 0.45), (0.020, 0.53, 0.77), m["it_cab"], e, 0.006), bx("it_ch", (x1 - 0.622, y + 0.19 * (-1) ** i, 0.74), (0.022, 0.014, 0.12), m["it_brass"], e, 0.004)
        for y, r, h, k in ((3.42, 0.055, 0.17, "it_lampc"), (3.58, 0.046, 0.13, "it_china"), (3.71, 0.040, 0.11, "it_chinar"), (1.02, 0.050, 0.20, "it_china")):
            lathe("it_jr", [(0.0001, 0.90), (r * 0.9, 0.90), (r, 0.915), (r, 0.90 + h), (r * 0.8, 0.90 + h + 0.012), (r * 0.8, 0.90 + h + 0.03), (0.0001, 0.90 + h + 0.034)], m[k], e, (x1 - 0.16, y, 0), 36, False)
        for y, s in ((WY0 - 0.10, 1), (WY1 + 0.10, -1)):        # curtains beside the window, made for a wall that looks to -Y and turned
            q = H.empty("it_cu", e)
            q.matrix_local = tr((x1, 0, 0)) @ rot(-G2, 4, "Z")
            BL.curtain("it_cur", -y, -y - s * 0.26, -0.075, 0.96, 2.20, m["it_curt"], q)
        E.tubes("it_crod", [[(x1 - 0.075, WY0 - 0.22, 2.21), (x1 - 0.075, WY1 + 0.22, 2.21)]], 0.009, m["it_brass"], e, 10)
        # the table with its cloth
        t = self.t = H.empty("it_tab", e, tuple(TAB))
        bx("it_tt", (0, 0, 0.722), (1.46, 0.90, 0.040), m["it_wood"], t, 0.008)
        for x in (-0.64, 0.64):
            for y in (-0.36, 0.36):
                bx("it_tl", (x, y, 0.35), (0.062, 0.062, 0.70), m["it_woodz"], t, 0.006)
        for x, y, a, b in ((-0.64, 0, 0.03, 0.68), (0.64, 0, 0.03, 0.68), (0, -0.36, 1.24, 0.03), (0, 0.36, 1.24, 0.03)):
            bx("it_ta", (x, y, 0.655), (a, b, 0.09), m["it_wood"], t, 0.0)

        def cloth(u, v):
            x, y = -0.80 + 1.60 * u, -0.52 + 1.04 * v
            ox, oy = np.maximum(np.abs(x) - 0.735, 0), np.maximum(np.abs(y) - 0.455, 0)
            o = np.hypot(ox, oy)
            return np.sign(x) * np.minimum(np.abs(x), 0.742 + 0.1 * ox), np.sign(y) * np.minimum(np.abs(y), 0.462 + 0.1 * oy), 0.7455 - 1.9 * o + 0.0015 * np.sin(9 * x)
        import car as K
        K.sheet("it_tc", cloth, 90, 60, m["it_cloth"], t, 0.003)
        # chairs: mine, Mom's, Dad's, my sister's
        self.seats = dict(me=(V3((0.0, -0.76, 0)), PI), mom=(V3((0.0, 0.74, 0)), 0.0), dad=(V3((-1.06, 0.0, 0)), G2), sis=(V3((1.04, 0.0, 0)), -G2))
        self.ch = {k: BS_.chair(m, None, (0, 0, 0), a, 1.0) for k, (p, a) in self.seats.items()}
        # plates with dinner, glasses
        self.pl = {}
        for k, (x, y) in dict(me=(0.0, -0.26), mom=(0.0, 0.26), dad=(-0.48, 0.0), sis=(0.48, 0.0)).items():
            q = self.pl[k] = H.empty("it_pl", t, (x, y, 0.749))
            lathe("it_plt", [(0.0001, 0.0), (0.070, 0.0), (0.085, 0.006), (0.122, 0.016), (0.124, 0.019), (0.086, 0.011), (0.0001, 0.006)], m["it_china"], q, (0, 0, 0), 56, False)
            lathe("it_plr", [(0.1045, 0.0142), (0.1165, 0.0182)], m["it_chinar"], q, (0, 0, 0), 56, False)
            r = np.random.default_rng(5 + len(self.pl))
            L = []
            for i in range(46):
                a, R, z = r.uniform(0, 6.28), 0.030 + 0.034 * r.random(), 0.012 + 0.024 * r.random()
                L.append([((R + 0.006 * S(3 * u + i)) * C(a + u), (R + 0.006 * S(3 * u + i)) * S(a + u), z + 0.004 * S(5 * u + 2 * i)) for u in np.linspace(0, 4.2, 26)])
            E.tubes("it_spg", L, 0.0032, m["it_pasta"], q, 6)
            o = D.put(D.rock_mesh(random.Random(4 + len(self.pl)), m["it_sauce"], 0.5), 0, 0, 0.034, 0.036, 0.4, 0.0)
            o.parent, o.scale = q, (0.040, 0.038, 0.016)
            bx("it_fk", (-0.155, 0.0, 0.003), (0.018, 0.15, 0.004), m["it_brass"], q, 0.002)
        self.gl = {}
        for k, (x, y) in dict(me=(0.19, -0.24), mom=(-0.19, 0.24), dad=(-0.44, -0.20), sis=(0.44, 0.20)).items():
            q = self.gl[k] = lathe("it_gls", [(0.0001, 0.0), (0.030, 0.0), (0.034, 0.10), (0.032, 0.10), (0.0285, 0.066), (0.0001, 0.066)], m["it_lampc"], t, (0, 0, 0), 36, False)
            q.location = (x, y, 0.749)
        bw = H.empty("it_bw", t, (0, 0.0, 0.749))
        lathe("it_bwl", [(0.0001, 0.0), (0.05, 0.0), (0.075, 0.02), (0.105, 0.062), (0.108, 0.062), (0.080, 0.018), (0.0001, 0.012)], m["it_chinar"], bw, (0, 0, 0), 56, False)
        self.bowl = bw
        o = D.put(D.rock_mesh(random.Random(9), m["it_sauce"], 0.5), 0, 0, 0.05, 0.08, 0.4, 0.0)
        o.parent, o.scale = bw, (0.090, 0.090, 0.030)
        # the lamp over the table
        self.cord = E.tubes("it_cord", [[(0, 0, 1.86), (0, 0, RH)]], 0.005, m["bz_iron"], t, 8)
        self.dome = lathe("it_dome", [(0.20, 1.62), (0.185, 1.70), (0.115, 1.80), (0.035, 1.86), (0.0001, 1.865)], m["it_lampc"], t, (0, 0, 0), 48, False)
        self.globe = SA.BY_ball("it_glo", 0.050, m["it_shade"], t, 24, 16)
        self.globe.location, self.globe.visible_shadow, self.dome.visible_shadow = (0, 0, 1.69), False, False
        # a small table by the front window with THE lamp; pictures; a rug
        self.side = V3((-CX + 0.98, 0.52, 0))
        q = H.empty("it_sdt", e, tuple(self.side))
        lathe("it_sdp", [(0.0001, 0.60), (0.24, 0.60), (0.245, 0.612), (0.24, 0.625), (0.0001, 0.625)], m["it_wood"], q, (0, 0, 0), 48, False)
        for i in range(3):
            a = 2 * PI * i / 3 + 0.4
            D.tube("it_sdl", [V3((0.10 * C(a), 0.10 * S(a), 0.60)), V3((0.18 * C(a), 0.18 * S(a), 0.0))], 0.015, m["it_woodz"], q)
        self.pics = []
        for i, (y, z, pw, ph) in enumerate(((1.35, 1.98, 0.44, 0.34), (2.55, 2.04, 0.36, 0.44), (3.70, 1.98, 0.44, 0.34))):
            o = AK._hung(m, i, pw, ph)
            o.parent, o.matrix_local = e, tr((-CX - HW + 0.134, y, z)) @ rot(G2, 4, "Z")
        bx("it_rugo", (TAB.x, TAB.y, 0.005), (2.7, 2.2, 0.010), m["it_rug"], e, 0.004)
        o = AK._hung(m, 1, 0.40, 0.48)
        o.parent, o.matrix_local = e, tr((-4.15, RB - 0.004, 2.02))
        self.obs = [o for o in fam(e) if o.type != "EMPTY"] + [o for q in self.ch.values() for o in fam(q) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True, plates=("me", "mom", "dad", "sis"), chairs=("me", "mom", "dad", "sis"), pull={}, bowl=True, table=True):
        self.e.location = (0, 0, 0) if on else (0, 0, -300)
        self.t.location = tuple(TAB) if table else (0, 0, -300)
        for k, q in self.pl.items():
            z = 0.749 if k in plates else -300.0
            q.location.z = self.gl[k].location.z = z
        self.bowl.location.z = 0.749 if bowl else -300
        for k, q in self.ch.items():
            p, a = self.seats[k]
            d = V3((S(a), -C(a), 0))                            # it looks this way; pulled = away from the table
            q.location = TAB + p - d * pull.get(k, 0.0) if on and k in chairs else V3((0, 0, -300))


class Bare:
    """What he has: a mattress with a blanket, a crate, a bulb with no shade, pale places where pictures hung. set(on, bulb)"""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("it_bare")
        q = self.mt = H.empty("it_mt", e, (6.35, 3.55, 0))

        def soft(u, v):
            a, b = 2 * u - 1, 2 * v - 1
            r = np.maximum(np.abs(a), np.abs(b))
            return 0.52 * np.sign(a) * np.abs(a) ** 0.9, 0.98 * np.sign(b) * np.abs(b) ** 0.9, 0.200 * np.clip(1 - np.maximum(r - 0.86, 0) ** 2 * 51, 0, 1) ** 0.5 + 0.004 * np.sin(9 * a) * np.sin(13 * b)
        import car as K
        K.sheet("it_mtt", soft, 60, 90, m["it_matt"], q, 0.0), bx("it_mtb", (0, 0, 0.050), (1.02, 1.94, 0.10), m["it_matt"], q, 0.03)

        def rug(u, v):
            a, b = 2 * u - 1, v
            x, y = 0.60 * a, -0.97 + 1.15 * b
            return x, y, np.where(np.abs(x) < 0.50, 0.212 + 0.010 * np.sin(7 * x + 9 * y) * np.sin(6 * y), 0.212 - (np.abs(x) - 0.50) * 1.7)
        self.rug = K.sheet("it_blk", rug, 50, 60, m["it_blank"], q, 0.006)
        # the crate under the window
        self.cr = V3((3.32, 3.62, 0))
        c = H.empty("it_crt", e, tuple(self.cr))
        for z in (0.06, 0.20, 0.34, 0.48):
            for y in (-0.24, 0.24):
                bx("it_crb", (0, y, z), (0.50, 0.020, 0.105), m["it_deck"], c, 0.003)
            for x in (-0.24, 0.24):
                bx("it_crb", (x, 0, z), (0.020, 0.46, 0.105), m["it_deck"], c, 0.003)
        for i in range(4):
            bx("it_crb", (-0.19 + 0.126 * i, 0, 0.546), (0.118, 0.50, 0.022), m["it_deck"], c, 0.003)
        self.top = 0.557
        for x, z, a, b in ((4.35, 1.60, 0.50, 0.62), (5.15, 1.72, 0.38, 0.38)):
            bx("it_gho", (x, RB - 0.002, z), (a, 0.004, b), m["it_ghost"], e, 0.0)
        for y, z, a, b in ((1.2, 1.62, 0.55, 0.42), (2.9, 1.66, 0.42, 0.56)):
            bx("it_gho", (CX + HW - 0.132, y, z), (0.004, a, b), m["it_ghost"], e, 0.0)
        E.tubes("it_wire", [[(CX, 2.4, 2.24), (CX, 2.4, RH)]], 0.0035, m["bz_iron"], e, 8)
        lathe("it_sock", [(0.0001, 2.26), (0.016, 2.26), (0.018, 2.215), (0.0001, 2.215)], m["bz_iron"], e, (CX, 2.4, 0), 20, False)
        self.bulb = SA.BY_ball("it_blb", 0.036, m["it_bulb"], e, 24, 16)
        self.bulb.location, self.bulb.visible_shadow = (CX, 2.4, 2.18), False
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True, bulb=0.0, bed=True):
        self.e.location = (0, 0, 0) if on else (0, 0, -300)
        self.mt.location.z = 0.0 if bed else -300.0
        self.m["_bulb110"].default_value = 0.02 + bulb


# ---------------------------------------------------------------- the jar
class Jar:
    """0.62 m high, foot at the origin, the painted panel looks to -Y. set(M, scene, u, t)"""
    PROF = ((0.078, 0.000), (0.082, 0.012), (0.076, 0.026), (0.056, 0.036), (0.056, 0.046), (0.078, 0.066), (0.112, 0.104), (0.142, 0.150), (0.160, 0.200), (0.168, 0.260), (0.170, 0.320), (0.166, 0.375), (0.152, 0.425), (0.126, 0.462), (0.094, 0.486), (0.076, 0.506),
            (0.069, 0.530), (0.068, 0.560), (0.076, 0.582), (0.100, 0.594), (0.108, 0.604), (0.106, 0.618), (0.090, 0.620), (0.062, 0.600), (0.056, 0.560))

    def __init__(self, m):
        self.root = H.empty("it_jar")
        P = SA.catmull([V3((r, 0, z)) for r, z in self.PROF], 150)
        self.R, self.Z = P[:, 0], P[:, 2]
        n = 120
        s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(self.R), np.diff(self.Z)))])
        top = int(np.argmax(self.Z))
        v = np.minimum(s / s[top], 0.999)
        rows = [[(r * S(2 * PI * (i / n - 0.5)), -r * C(2 * PI * (i / n - 0.5)), z) for i in range(n + 1)] for r, z in zip(self.R, self.Z)]
        BL.sheet("it_jarb", rows, [[(i / n, float(q)) for i in range(n + 1)] for q in v], m["it_glaze"], self.root)
        K0 = lathe("it_jarf", [(0.0001, 0.001), (0.077, 0.001)], m["it_glaze"], self.root, (0, 0, 0), 40, False)
        K0.visible_shadow = False
        for sd in (-1, 1):                                      # two handles from the neck to the shoulder
            c = D.bez([V3((sd * 0.066, 0, 0.545)), V3((sd * 0.112, 0, 0.566)), V3((sd * 0.150, 0, 0.530)), V3((sd * 0.152, 0, 0.472)), V3((sd * 0.140, 0, 0.432))], 24)
            D.loft("it_jarh", [[tuple(p + V3((0.008 * C(a) * sd, 0.017 * S(a), 0.008 * C(a)))) for a in np.linspace(0, 2 * PI, 18, endpoint=False)] for p in c], m["it_clayh"] if "it_clayh" in m else m["it_jarh"], self.root)
        # the panel
        self.arc, z0, z1 = math.radians(92), 0.108, 0.418
        up = [i for i in range(top) if z0 <= self.Z[i] <= z1 and self.Z[i] > 0.06]
        zz = np.linspace(z0, z1, 60)
        rr = np.interp(zz, self.Z[:top], self.R[:top]) + 0.0009
        q = np.concatenate([[0], np.cumsum(np.hypot(np.diff(rr), np.diff(zz)))])
        q /= q[-1]
        k = 64
        BL.sheet("it_jarp", [[(r * S(self.arc * (i / k - 0.5)), -r * C(self.arc * (i / k - 0.5)), z) for i in range(k + 1)] for r, z in zip(rr, zz)], [[(i / k, float(a)) for i in range(k + 1)] for a in q], m["it_panel"], self.root)
        (self.imgs, self.node), self.last, self.i = m["_panel"], None, 0
        self.set()

    def set(self, M=None, scene="cave", u=0.0, t=0.0):
        self.root.matrix_world = M if M is not None else FAR
        key = (scene, round(float(u), 4), round(float(t), 4))
        if M is None or key == self.last:
            return
        self.last = key
        a = AM.draw(scene, u, t)[::-1]
        b = np.ones((AM.H, AM.W, 4), np.float32)
        b[..., :3] = a
        self.i ^= 1                                             # two pictures take turns: the renderer keeps its copy of a picture it already knows
        im = self.imgs[self.i]
        im.pixels.foreach_set(b.ravel())
        im.update()
        self.node.image = im


def jarmats(m):
    m["it_jarh"] = Q.gloss(D.mat("it_jarh", (0.010, 0.0075, 0.007), 0.3, (0.020, 0.012, 0.009), 20, 0.1), 0.28, 0.55)
    im = [bpy.data.images.new(f"it_panel{i}", AM.W, AM.H, alpha=False) for i in (0, 1)]
    mt = bpy.data.materials.new("it_panel")
    mt.use_nodes = True
    nt, p = mt.node_tree, mt.node_tree.nodes["Principled BSDF"]
    q = nt.nodes.new("ShaderNodeTexImage")
    q.image = im[0]
    q.extension = "EXTEND"
    nt.links.new(q.outputs[0], p.inputs["Base Color"])
    Q.gloss(mt, 0.36, 0.42)
    m["it_panel"], m["_panel"] = mt, (im, q)
    return m


# ---------------------------------------------------------------- things that break
class Crock:
    """Something round that is whole until it isn't: prof (r, z) outside and inside in one line, cut into pieces. Every piece has its own middle.
    set(M) = whole; set(None); lay([matrices]) = the pieces, each about its own middle; home[i] = where piece i sits in the whole."""

    def __init__(self, name, prof, m_out, m_in, seed, cols=4, rows=2, z=(0.0, 1.0), inner=0, uv=False):
        r = np.random.default_rng(seed)
        self.home, self.ob = [], []
        P = np.array(prof, float)
        n = len(P)
        N = 96
        cut = np.sort((np.arange(cols) + r.uniform(-0.22, 0.22, cols)) / cols)
        wav = [(r.uniform(-0.035, 0.035, 5)) for _ in range(cols)]
        zs = np.linspace(*z, rows + 1)[1:-1]
        zw = [(r.uniform(-1, 1, 4)) for _ in zs]
        a = (np.arange(N) + 0.5) / N
        zc = 0.5 * (P[1:, 1] + P[:-1, 1])
        own = np.zeros((n - 1, N), int)
        for j in range(n - 1):
            q = np.array([np.interp((zc[j] - z[0]) / (z[1] - z[0]), np.linspace(0, 1, 5), w_) for w_ in wav])
            c = np.sort((cut + q) % 1.0)
            col = np.searchsorted(c, a) % cols
            row = np.zeros(N, int)
            for i, b in enumerate(zs):
                row += zc[j] > b + 0.10 * (z[1] - z[0]) * (zw[i][0] * np.sin(2 * PI * a + zw[i][1] * 3) + 0.6 * zw[i][2] * np.sin(6 * PI * a + zw[i][3] * 3))
            own[j] = col * rows + row
        ang = 2 * PI * np.arange(N) / N
        X = np.stack([P[:, 0][:, None] * np.sin(ang), -P[:, 0][:, None] * np.cos(ang), np.repeat(P[:, 1][:, None], N, 1)], -1)
        for k in range(cols * rows):
            js, is_ = np.nonzero(own == k)
            if not len(js):
                continue
            F = np.stack([js * N + is_, js * N + (is_ + 1) % N, (js + 1) * N + (is_ + 1) % N, (js + 1) * N + is_], 1)
            use = np.unique(F)
            back = np.full(n * N, -1)
            back[use] = np.arange(len(use))
            Vv = X.reshape(-1, 3)[use]
            c = Vv.mean(0)
            o = E.solid(f"{name}{k}", Vv - c, back[F].tolist(), m_out, None, True)
            o.data.materials.append(m_in)
            o.data.polygons.foreach_set("material_index", (js >= inner if inner else np.zeros(len(js), int)).astype(np.int32))
            if uv:
                L = o.data.uv_layers.new(name="uv")
                co = []
                for j, i in zip(js, is_):
                    for dj, di in ((0, 0), (0, 1), (1, 1), (1, 0)):
                        co.append((((i + di) / N + 0.5) % 1.0 if (i + di) != N // 2 else (1.0 if di else 0.0), (P[j + dj, 1] - z[0]) / (z[1] - z[0])))
                L.data.foreach_set("uv", np.array(co, np.float32).ravel())
            self.home.append(tr(V3(c)))
            self.ob.append(o)
        self.n = len(self.ob)
        self.set()

    def set(self, M=None):
        for o, h in zip(self.ob, self.home):
            o.matrix_world = M @ h if M is not None else FAR

    def lay(self, L):
        for i, o in enumerate(self.ob):
            o.matrix_world = L[i] if i < len(L) and L[i] is not None else FAR


def cup(m):
    """Dad's: NO. 1 DAD. The handle is a piece of its own, at the end of the list; its writing looks to -Y."""
    q = Crock("it_cup", ((0.0001, 0.0), (0.030, 0.0), (0.036, 0.003), (0.0385, 0.012), (0.0400, 0.030), (0.0410, 0.050), (0.0415, 0.070), (0.0420, 0.090), (0.0422, 0.096), (0.0395, 0.0972), (0.0378, 0.094), (0.0370, 0.070), (0.0362, 0.050), (0.0350, 0.030), (0.0330, 0.012), (0.0260, 0.007), (0.0001, 0.007)),
              m["it_mug"], m["it_mugi"], 5, 4, 2, (0.0, 0.0972), 9, True)
    c = D.bez([V3((0.040, 0, 0.078)), V3((0.062, 0, 0.082)), V3((0.074, 0, 0.056)), V3((0.063, 0, 0.026)), V3((0.0395, 0, 0.022))], 22)
    mid = V3((0.060, 0, 0.052))
    o = D.loft("it_cuph", [[tuple(p - mid + V3((0.0055 * C(a), 0.0075 * S(a), 0.0055 * C(a) * 0.4))) for a in np.linspace(0, 2 * PI, 16, endpoint=False)] for p in c], m["it_chinar"], None)
    q.ob.append(o), q.home.append(tr(mid))
    q.n += 1
    q.set()
    return q


def lamp_(m):
    """The lamp my sister broke: a round apricot foot in pieces, a shade, a cord. (crock, shade); the shade's own middle is the middle of its lower rim."""
    q = Crock("it_lmp", ((0.0001, 0.0), (0.070, 0.0), (0.076, 0.010), (0.060, 0.024), (0.064, 0.040), (0.096, 0.080), (0.110, 0.130), (0.100, 0.180), (0.062, 0.220), (0.028, 0.240), (0.022, 0.262), (0.018, 0.262), (0.022, 0.236), (0.056, 0.214), (0.092, 0.178), (0.102, 0.130), (0.088, 0.082), (0.052, 0.040), (0.0001, 0.030)),
              m["it_lampc"], m["it_raw"], 12, 4, 2, (0.0, 0.262), 11)
    e = H.empty("it_lsh")
    lathe("it_lsd", [(0.165, 0.0), (0.095, 0.200), (0.092, 0.200), (0.162, 0.002), (0.165, 0.0)], m["it_curt"] if False else m["it_cream"], e, (0, 0, 0), 56, False)
    for z, r in ((0.004, 0.166), (0.197, 0.0965)):
        lathe("it_lsr", [(r - 0.002, z - 0.006), (r + 0.002, z - 0.006), (r + 0.002, z + 0.006), (r - 0.002, z + 0.006), (r - 0.002, z - 0.006)], m["it_chinar"], e, (0, 0, 0), 56, False)
    e.matrix_world = FAR
    return q, e


# ---------------------------------------------------------------- the party
class Party:
    """A long table in our front garden, six chairs with a balloon each, a cake with nine candles. set(on, cake=share that is left, flames)"""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("it_party")
        self.at = V3((-3.9, -3.35, 0))
        t = self.t = H.empty("it_pt", e, (self.at.x, self.at.y, GZ + 0.02))
        bx("it_ptt", (0, 0, 0.70), (2.60, 0.80, 0.036), m["it_wood"], t, 0.006)
        for x in (-1.2, 1.2):
            for y in (-0.32, 0.32):
                bx("it_ptl", (x, y, 0.34), (0.055, 0.055, 0.68), m["it_woodz"], t, 0.004)
        import car as K

        def cloth(u, v):
            x, y = -1.42 + 2.84 * u, -0.56 + 1.12 * v
            ox, oy = np.maximum(np.abs(x) - 1.305, 0), np.maximum(np.abs(y) - 0.405, 0)
            return np.sign(x) * np.minimum(np.abs(x), 1.312 + 0.1 * ox), np.sign(y) * np.minimum(np.abs(y), 0.412 + 0.12 * oy + 0.010 * np.sin(14 * x) * (oy > 0.02)), 0.7215 - 1.7 * np.hypot(ox, oy)
        K.sheet("it_ptc", cloth, 130, 60, m["it_cream"], t, 0.003)
        self.ch = []
        for i, (x, y, a) in enumerate(((-0.85, 0.68, 0.0), (0.0, 0.70, 0.05), (0.85, 0.68, -0.04), (-0.85, -0.68, PI), (0.85, -0.68, PI))):
            c = BS_.chair(m, t, (x, y, 0), a, 0.98)
            self.ch.append(c)
            z = 1.62 + 0.10 * S(2.2 * i)
            bx_, by_ = x + 0.05 * S(3 * i), y + 0.05
            SA.BY_ball("it_bln", 0.145, m[f"it_bal{i % 4}"], t, 32, 24).__setattr__("location", (bx_, by_, z))
            t.children[-1].scale = (1, 1, 1.16)
            lathe("it_blk", [(0.0001, 0.0), (0.017, 0.0), (0.004, 0.020), (0.0001, 0.020)], m[f"it_bal{i % 4}"], t, (bx_, by_, z - 0.186), 14, False)
            E.tubes("it_bls", [[(x + (bx_ - x) * u + 0.02 * S(5 * u), y + 0.21 * (1 if abs(a) < 1 else -1) * (1 - u) + (by_ - y) * u, 0.86 + (z - 0.186 - 0.86) * u) for u in np.linspace(0, 1, 16)]], 0.0016, m["it_canv"], t, 5)
        # a plate and a paper cup for everybody
        for i, (x, y) in enumerate(((-0.85, 0.24), (0.0, 0.25), (0.85, 0.24), (-0.85, -0.24), (0.85, -0.24), (-0.10, -0.25))):
            lathe("it_ppl", [(0.0001, 0.0), (0.075, 0.0), (0.105, 0.012), (0.106, 0.014), (0.074, 0.004), (0.0001, 0.004)], m[f"it_can{(0, 1, 3)[i % 3]}"], t, (x, y, 0.725), 40, False)
            lathe("it_pcp", [(0.0001, 0.0), (0.025, 0.0), (0.034, 0.085), (0.032, 0.085), (0.024, 0.004), (0.0001, 0.004)], m[f"it_can{(1, 0, 3)[i % 3]}"], t, (x + 0.16, y + 0.03, 0.725), 32, False)
        # the cake: twelve slices that can go
        self.cake = H.empty("it_ck", t, (0.38, 0.0, 0.725))
        lathe("it_ckp", [(0.0001, 0.0), (0.185, 0.0), (0.190, 0.010), (0.0001, 0.010)], m["it_china"], self.cake, (0, 0, 0), 60, False)
        self.sl = [self.slice(f"it_sl{i}", 2 * PI * i / 12, self.cake) for i in range(12)]
        self.cand = []
        for i in range(9):
            a = 2 * PI * i / 9 + 0.2
            c = H.empty("it_cn", self.cake, (0.105 * C(a), 0.105 * S(a), 0.128))
            lathe("it_cnd", [(0.0001, 0.0), (0.0042, 0.0), (0.0042, 0.060), (0.0001, 0.060)], m[f"it_can{i % 3}"], c, (0, 0, 0), 12, False)
            o = SA.BY_ball("it_cnf", 0.0062, m["it_flame"], c, 12, 10)
            o.location, o.scale, o.visible_shadow = (0, 0, 0.074), (1, 1, 1.9), False
            self.cand.append((c, o))
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def slice(self, name, a0, par):
        """One twelfth of the cake, its tip at the origin."""
        m, da, R_, h = self.m, 2 * PI / 12, 0.160, 0.110
        e = H.empty(name, par)
        for z0, z1, k, r in ((0.010, 0.056, "it_choc", R_), (0.056, 0.066, "it_icing", R_ - 0.0005), (0.066, h, "it_choc", R_), (h, h + 0.016, "it_icing", R_ + 0.0015)):
            P = [(0.0, 0.0)] + [(r * C(a0 + da * u), r * S(a0 + da * u)) for u in np.linspace(0, 1, 9)]
            n = len(P)
            vs = [(x, y, z) for z in (z0, z1) for x, y in P]
            E.solid(name + k[3:], vs, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m[k], e, False)
        o = SA.BY_ball(name + "d", 0.013, m["it_can0"], e, 16, 12)
        o.location = (0.138 * C(a0 + da / 2), 0.138 * S(a0 + da / 2), h + 0.024)
        return e

    def set(self, on=True, cut=0, flames=0.0, t=0.0):
        """cut: how many slices are gone (from the side that looks to the guest)."""
        self.e.location = (0, 0, 0) if on else (0, 0, -300)
        for i, q in enumerate(self.sl):
            q.location.z = 0.0 if i >= cut else -300.0
        for i, (c, o) in enumerate(self.cand):
            c.location.z = 0.126 if cut == 0 else -300.0
            o.scale = (1, 1, 1.9 * (0.9 + 0.14 * S(9 * t + 2 * i)))
        self.m["_flame"].default_value = 2.2 * flames


def partyhat(m, p, name, lift=0.0, k=1.0):
    """A paper cone on somebody's hair, a bobble at the top."""
    e = H.empty(name, p)
    e.matrix_local = tr((0, 0.030, 0.112 + lift)) @ rot(-0.16, 4, "X") @ Matrix.Scale(k, 4)
    lathe(name + "_c", [(0.060, 0.0), (0.0615, 0.0), (0.0025, 0.150), (0.0001, 0.150)], m["it_hat"], e, (0, 0, 0), 48, False)
    r = np.random.default_rng(3)
    d = r.normal(size=(420, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    E.tubes(name + "_b", np.array((0, 0, 0.152))[None, None] + d[:, None] * (0.004 + 0.017 * np.linspace(0, 1, 4)[None, :, None]), 0.0011, m["it_can1"], e, 4)
    return e


# ---------------------------------------------------------------- small things
def trumpet(m):
    """The mouthpiece is the origin, the bell looks to -Y."""
    e = H.empty("it_trp")
    k = m["it_brass"]
    q = H.empty("it_trq", e)
    q.rotation_euler.x = G2                                     # z of the lathe -> -Y
    lathe("it_trb", [(0.0062, 0.22), (0.0066, 0.34), (0.0085, 0.40), (0.0140, 0.445), (0.0270, 0.480), (0.0480, 0.500), (0.0610, 0.506), (0.0600, 0.5075), (0.0460, 0.503), (0.0250, 0.484), (0.0120, 0.448), (0.0060, 0.40)], k, q, (0, 0, 0), 56, False)
    lathe("it_trm", [(0.0100, 0.0), (0.0135, 0.002), (0.0135, 0.006), (0.0085, 0.016), (0.0048, 0.030), (0.0048, 0.075), (0.0062, 0.075), (0.0062, 0.225)], k, q, (0, 0, 0), 32, False)
    R = 0.040
    P = [(0, -0.40, 0)] + [(0, -0.40 - 0.0 - R * S(a), -R + R * C(a)) for a in np.linspace(0.2, PI, 12)] + [(0, -0.12, -2 * R)] + [(0, -0.12 + R * 0.9 * S(a), -R - R * C(a)) for a in np.linspace(0.2, PI * 0.80, 10)]
    E.tubes("it_trt", [[(p[0] + 0.012, p[1], p[2]) for p in P]], 0.0060, k, e, 14)
    for i in range(3):
        y = -0.215 - 0.034 * i
        lathe("it_trv", [(0.0001, -0.105), (0.011, -0.105), (0.0125, -0.095), (0.0125, 0.020), (0.0090, 0.028), (0.0040, 0.030), (0.0040, 0.046), (0.0085, 0.047), (0.0085, 0.052), (0.0001, 0.052)], k, e, (0.0, y, 0), 24, False)
    e.matrix_world = FAR
    return e


def suitcase(m):
    """The handle is the origin."""
    e = H.empty("it_suit")
    bx("it_scb", (0, 0, -0.205), (0.46, 0.15, 0.32), m["it_case"], e, 0.022)
    bx("it_scs", (0, 0, -0.205), (0.466, 0.012, 0.326), m["it_cased"], e, 0.004)
    for s in (-1, 1):
        bx("it_sct", (s * 0.13, 0, -0.205), (0.030, 0.156, 0.326), m["it_cased"], e, 0.003), bx("it_scl", (s * 0.13, -0.080, -0.075), (0.036, 0.010, 0.030), m["it_brass"], e, 0.002)
        for z in (-0.06, -0.35):
            bx("it_scc", (s * 0.213, 0, z), (0.042, 0.158, 0.042), m["it_cased"], e, 0.010)
    E.tubes("it_sch", [[(0.055 * C(a) * (1 if abs(C(a)) < 0.9 else 1.0), 0, -0.040 + 0.040 * S(a) ** 0.6) for a in np.linspace(0.001, PI - 0.001, 22)]], 0.0085, m["it_cased"], e, 12)
    e.matrix_world = FAR
    return e


def card_(m):
    """A postcard, 0.20 x 0.14, its writing looks up (+Z), its lower edge to -Y."""
    e = H.empty("it_pc")
    a, b = 0.10, 0.07
    VD.leaflet("it_pcf", [(-a, -b, 0.0008), (a, -b, 0.0008), (a, b, 0.0008), (-a, b, 0.0008)], [(0, 0), (1, 0), (1, 1), (0, 1)], m["it_card"], e)
    bx("it_pcb", (0, 0, 0), (2 * a, 2 * b, 0.0010), m["it_cream"], e, 0.0)
    e.matrix_world = FAR
    return e


def eaten(m):
    """What is left when somebody has had three pieces: three paper plates in a pile, crumbs, the last bite; and a china plate to wash. dict of empties."""
    out = {}
    e = out["pile"] = H.empty("it_pil")
    r = np.random.default_rng(3)
    for i in range(3):
        o = lathe("it_ppl", [(0.0001, 0.0), (0.075, 0.0), (0.105, 0.012), (0.106, 0.014), (0.074, 0.004), (0.0001, 0.004)], m[f"it_can{(0, 1, 3)[i]}"], e, (0, 0, 0), 40, False)
        o.location = (0.006 * S(2 * i), 0.005 * C(3 * i), 0.006 * i)
    L = [(tr((0.055 * r.normal(), 0.045 * r.normal(), 0.020)) @ rot(r.uniform(0, 3), 4, "Z"), (0.007, 0.006, 0.005)) for _ in range(16)]
    BZ.boxes("it_crm", L, m["it_choc"], e)
    e = out["bite"] = H.empty("it_bit")
    bx("it_bt0", (0, 0, 0), (0.026, 0.024, 0.018), m["it_choc"], e, 0.003), bx("it_bt1", (0, 0, 0.0115), (0.026, 0.024, 0.005), m["it_icing"], e, 0.002)
    e = out["dish"] = H.empty("it_dsh")
    lathe("it_dsh0", [(0.0001, 0.0), (0.070, 0.0), (0.085, 0.006), (0.122, 0.016), (0.124, 0.019), (0.086, 0.011), (0.0001, 0.006)], m["it_china"], e, (0, 0, 0), 56, False)
    for q in out.values():
        q.matrix_world = FAR
    return out


def fork(m, name="it_frk"):
    """Handle along +Y, tines to -Y, the grip is the origin."""
    e = H.empty(name)
    bx(name + "h", (0, 0.020, 0), (0.009, 0.110, 0.003), m["it_brass"], e, 0.001)
    bx(name + "n", (0, -0.060, 0.001), (0.020, 0.030, 0.003), m["it_brass"], e, 0.001)
    BZ.boxes(name + "t", [(tr((x, -0.090, 0.003)) @ rot(-0.08, 4, "X"), (0.0024, 0.036, 0.0022)) for x in (-0.0085, -0.0028, 0.0028, 0.0085)], m["it_brass"], e)
    e.matrix_world = FAR
    return e


def rent(m):
    """FOR RENT on a post, looks to -Y."""
    e = H.empty("it_rnt")
    bx("it_rnp", (0, 0.02, 0.62), (0.07, 0.05, 1.30), m["ak_post"], e, 0.004)
    bx("it_rnb", (0, -0.018, 1.02), (0.86, 0.022, 0.605), m["it_trimo"], e, 0.003)
    VD.leaflet("it_rnf", [(-0.42, -0.0305, 0.725), (0.42, -0.0305, 0.725), (0.42, -0.0305, 1.313), (-0.42, -0.0305, 1.313)], [(0, 0), (1, 0), (1, 1), (0, 1)], m["it_rent"], e)
    e.matrix_world = FAR
    return e


# ---------------------------------------------------------------- people
def mine(m, z=-50.0):
    """How high the green has risen in my sweater (height in the world)."""
    m["_lev0"].default_value = m["_lev1"].default_value = z


def his(m, k=0.0):
    m["_his0"].default_value = m["_his1"].default_value = k


def me_(m, k=0.84):
    """Me: nine, black hair, a red sweater, a trumpet nobody asked for."""
    p = SK._kid(m, "itm", k, "2", "bz_hair2", "boy", "it_mine", jean="it_jean")
    VI._dress(p, m, "it_mine", SK.JUMP, "it_mined", 0.0, 0.0, 1.03)
    lathe("itm_nb", [(0.060, 1.292), (0.078, 1.296), (0.084, 1.312), (0.078, 1.330), (0.066, 1.334)], m["it_mined"], p.g.root, (0, 0.002, 0), 48, False)
    GK.cuffs(p, m, "it_mined")
    SK.benchlegs(p, m, "it_jean")
    p.party = partyhat(m, p.h.head, "itm_ph")
    return p


def sis_(m, k=0.64):
    """My little sister: four, an apricot smock."""
    p = LE.SKID(m, "its", k, "2", "bz_hair2", "girl", False, "it_apr", "it_cord", False)
    VI._dress(p, m, "it_apr", LE.SMOCK, "it_aprd", 0.0, 0.0, 1.02)
    lathe("its_nb", [(0.060, 1.290), (0.082, 1.292), (0.092, 1.304), (0.078, 1.322), (0.064, 1.324)], m["it_aprd"], p.g.root, (0, 0.002, 0), 48, False)
    GK.cuffs(p, m, "it_aprd")
    SK.benchlegs(p, m, "it_cord")
    return p


WARP = (((0.044, -0.056, -0.034), (0.0050, -0.0030, 0.0010), 0.030), ((-0.044, -0.056, -0.034), (-0.0050, -0.0030, 0.0010), 0.030), ((0.0, -0.105, -0.020), (0.0, -0.004, 0.0), 0.020))


def dad_(m):
    p = BA.man(dict(m, bz_nl=m["bz_nl2"]), "itd", 1.02, (0.235, 0.130, 0.082), "it_check", "it_cord", "bz_hair2", "deacon", WARP[:2], 7)
    BA.nohat(p), TG.manhair(p, m, "bz_hair2", 5, 1)
    return p


def mom_(m):
    return TG._mama(dict(m, ti_sk=m["bz_sk2"], ti_hd=m["bz_hd2"], ti_nl=m["bz_nl2"]), "it_apr", "bz_hair2")


def nob_(m):
    """Nobody: sixty, broad, a grey beard, a thick sweater and a round cap, both as green as the sea he lost his name on."""
    p = BA.man(dict(m, bz_nl=m["bz_nl"]), "itn", 1.05, (0.455, 0.275, 0.185), "it_his", "it_canv", "bz_grey", "deacon",
               (((0.0, -0.105, -0.020), (0.0, -0.006, -0.001), 0.022), ((0.050, -0.055, -0.045), (0.0075, -0.0030, 0.0), 0.030), ((-0.050, -0.055, -0.045), (-0.0075, -0.0030, 0.0), 0.030)), 110)
    BA.nohat(p)
    for nm in [o.name for o in fam(p.g.root) if o.name.startswith(("l_collar", "l_button", "l_pocket", "l_flap"))]:
        bpy.data.objects.remove(bpy.data.objects[nm])
    zs = p.g.zs
    for i, (r, z) in enumerate(((0.092, zs + 0.012), (0.080, zs + 0.036), (0.077, zs + 0.058))):    # the rolled collar
        B.torus("itn_rc", r, 0.021 - 0.002 * i, z, m["it_his"], p.g.root, 0.92)
    TK.fullbeard(p, m, "bz_grey", 110, 5200, None)
    e = H.empty("itn_cap", p.hat)                               # the cap: round, knitted, with a rolled rim and a small nub
    P = [(0.0965 * C(a) ** 0.66, 0.004 + 0.094 * S(a)) for a in np.linspace(0.0, PI / 2 - 0.02, 22)]
    D.loft("itn_cp", GN._ringrows(P, 90, 1.13), m["it_his"], e, cap=False)
    D.loft("itn_cr", GN._ringrows([(0.0945, -0.012), (0.1010, -0.013), (0.1042, 0.002), (0.1030, 0.022), (0.0970, 0.025)], 90, 1.13), m["it_hisd"], e, cap=False)
    p.party = partyhat(m, p.hat, "itn_ph", 0.012, 1.0)
    p.party.matrix_local = tr((0, 0.0, 0.086)) @ rot(-0.10, 4, "X")
    return p


def sleeve(m, name, s):
    """My arm from my side."""
    import wadi as WD
    if "it_hd0" not in m:
        a = (0.190, 0.098, 0.058)
        m["it_hd0"], m["it_nl0"] = RU.skin("it_hd0", a, tuple(q * 0.88 for q in a), (a[0], a[1] * 0.66, a[2] * 0.62), tuple(q * 0.45 for q in a), 0.03), D.mat("it_nl0", (0.330, 0.190, 0.130), 0.35)
    return WD.Sleeve(name, dict(m, boyskin=m["it_hd0"], nnail=m["it_nl0"], pyj=m["it_mine"], pyja=m["it_mine"], band_=m["it_mined"]), s)

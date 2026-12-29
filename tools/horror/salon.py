"""EP118: a small hairdresser's shop in which everybody looks into the mirror. The mirrors are real ones.
The room: x -2.6 .. 2.6, y -2.4 .. 2.3, 2.9 high. The mirrors and the counter are at +Y, the shop window and the door at +X, the window with the pigeon at -X, one more mirror at -Y.
Yellow belongs to what lives in her curlers (and to her eyes), and to nothing else."""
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
import breizh as BZ
import car as K_
import detail as D
import dresser as DR
import drizzle as DZ
import eire as E
import fuente as FU
import ginkgo as GK
import gott as GT
import gumnut as GN
import hag as H
import haricot as HC
import khlong as KH
import marche as MC
import murmur as MU
import ruban as RU
import salar as SA
import skein as SN
import skogs as SK
import souris as RI
import station as Q
import tangren as TG
import umi as U
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
G2 = PI / 2
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
FAR = tr((0, 0, -300))
RX, RY0, RY1, RH = 2.6, -2.4, 2.3, 2.9
MEX, BRX, CY = 0.56, -0.56, 1.02                                # my chair, my brother's, how far from the wall
SEAT = 0.235                                                    # how much the chairs are pumped up
MZ0, MZ1, MW = 1.02, 2.22, 0.41                                 # the mirrors: from, to, half their width
WIN = (-0.95, 1.35, 0.42, 2.62)                                 # the shop window (y, y, z, z)
DOOR = (-2.05, -1.15, 2.12)
SILL = (-1.15, -0.05, 1.02, 2.12)                               # the window at -X
YEL = (0.780, 0.520, 0.020)


def _mirror(name):
    """Glass with silver behind it; the socket lets it steam up."""
    m, nt, p, tc, ln, N = BA._mat(name)
    p.inputs["Metallic"].default_value, p.inputs["Roughness"].default_value, p.inputs["Base Color"].default_value = 1.0, 0.012, (0.90, 0.93, 0.92, 1)
    d, mx, no, rp, mu = N("ShaderNodeBsdfPrincipled"), N("ShaderNodeMixShader"), N("ShaderNodeTexNoise"), N("ShaderNodeMapRange"), N("ShaderNodeMath")
    d.inputs["Base Color"].default_value, d.inputs["Roughness"].default_value = (0.700, 0.700, 0.690, 1), 0.9
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 2.6, 4
    ln(tc.outputs["Object"], no.inputs["Vector"])
    rp.inputs["From Min"].default_value, rp.inputs["From Max"].default_value, rp.inputs["To Min"].default_value, rp.inputs["To Max"].default_value = 0.30, 0.70, 0.25, 1.35
    ln(no.outputs["Fac"], rp.inputs["Value"])
    mu.operation, mu.use_clamp, mu.inputs[1].default_value = "MULTIPLY", True, 0.0
    ln(rp.outputs[0], mu.inputs[0]), ln(mu.outputs[0], mx.inputs[0]), ln(p.outputs[0], mx.inputs[1]), ln(d.outputs[0], mx.inputs[2])
    ln(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m, mu.inputs[1]


def _lens(name):
    """A dark sunglass that can be fogged up from the middle to the edge."""
    m, nt, p, tc, ln, N = BA._mat(name)
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (0.010, 0.009, 0.012, 1), 0.06
    d, mx = N("ShaderNodeBsdfPrincipled"), N("ShaderNodeMixShader")
    d.inputs["Base Color"].default_value, d.inputs["Roughness"].default_value = (0.620, 0.630, 0.630, 1), 0.85
    d.inputs["Emission Color"].default_value, d.inputs["Emission Strength"].default_value = (0.8, 0.82, 0.82, 1), 0.10
    ln(p.outputs[0], mx.inputs[1]), ln(d.outputs[0], mx.inputs[2]), ln(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    mx.inputs[0].default_value = 0.0
    return m, mx.inputs[0]


def _snake(name):
    """Yellow, with a row of darker saddles along it."""
    m, nt, p, tc, ln, N = BA._mat(name)
    w, no, cr, bu = N("ShaderNodeTexWave"), N("ShaderNodeTexNoise"), N("ShaderNodeValToRGB"), N("ShaderNodeBump")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 170, 2
    ln(tc.outputs["Object"], no.inputs["Vector"])
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.38, (0.420, 0.215, 0.006, 1)
    cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 0.50, (*YEL, 1)
    ln(no.outputs["Fac"], cr.inputs[0]), ln(cr.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.34
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.25, 0.001
    ln(no.outputs["Fac"], bu.inputs["Height"]), ln(bu.outputs[0], p.inputs["Normal"])
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (*YEL, 1), 0.07
    nt.nodes.remove(w)
    return m


def _hair(name, col):
    """My hair: the socket makes it wet (0 .. 1)."""
    m, nt, p, tc, ln, N = BA._mat(name)
    mx, r = N("ShaderNodeMix"), N("ShaderNodeMapRange")
    mx.data_type = "RGBA"
    a, b = [i for i in mx.inputs if i.type == "RGBA"][:2]
    a.default_value, b.default_value = (*col, 1), (*(0.34 * q for q in col), 1)
    v = N("ShaderNodeValue")
    v.outputs[0].default_value = 0.0
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 0.55, 0.16
    ln(v.outputs[0], mx.inputs[0]), ln(v.outputs[0], r.inputs["Value"])
    ln([o for o in mx.outputs if o.type == "RGBA"][0], p.inputs["Base Color"]), ln(r.outputs[0], p.inputs["Roughness"])
    return m, v.outputs[0]


def mats():
    m = DZ.mats()
    n, g = D.mat, Q.gloss
    m["sl_mir"], m["_fog"] = _mirror("sl_mir")
    m["sl_mir2"], m["_fog2"] = _mirror("sl_mir2")
    m["sl_lens"], m["_lens"] = _lens("sl_lens")
    m["sl_snake"] = _snake("sl_snake")
    m["sl_belly"] = g(n("sl_belly", (0.700, 0.560, 0.230), 0.4, (0.640, 0.500, 0.180), 60, 0.05), 0.35, 0.5)
    m["sl_mouth"] = g(n("sl_mouth", (0.430, 0.130, 0.120), 0.3), 0.25, 0.5)
    m["sl_iris"], q = V.emit("sl_iris", (0.90, 0.58, 0.03), 0.5)
    m["_iris"] = q.inputs["Emission Strength"]
    q.inputs["Base Color"].default_value = (*YEL, 1)
    m["sl_pink"] = g(n("sl_pink", (0.610, 0.215, 0.225), 0.45, (0.560, 0.190, 0.200), 40, 0.05), 0.45, 0.4)
    m["sl_pinkl"] = n("sl_pinkl", (0.600, 0.400, 0.375), 0.8, (0.560, 0.365, 0.340), 14, 0.06)
    m["sl_seat"] = g(n("sl_seat", (0.470, 0.130, 0.140), 0.35, (0.420, 0.112, 0.122), 30, 0.12), 0.30, 0.5)
    m["sl_foam"] = n("sl_foam", (0.660, 0.300, 0.315), 0.9, (0.590, 0.250, 0.265), 260, 0.6)
    m["sl_wall"], m["sl_tilew"] = n("sl_wall", (0.620, 0.560, 0.500), 0.95, (0.585, 0.525, 0.465), 2.0, 0.05), BZ.blocks("sl_tilew", (0.600, 0.395, 0.375), (0.560, 0.360, 0.340), (0.660, 0.610, 0.570), 0.150, 0.150, 0.25)
    m["sl_floor"] = _checks("sl_floor", (0.560, 0.500, 0.450), (0.300, 0.145, 0.145), 0.38)
    m["sl_chrome"] = BI._metal(n("sl_chrome", (0.720, 0.720, 0.730), 0.14, (0.680, 0.680, 0.690), 8, 0.0), 1.0)
    m["sl_white"], m["sl_black"] = g(n("sl_white", (0.720, 0.690, 0.650), 0.3, (0.690, 0.660, 0.620), 6, 0.02), 0.22, 0.6), g(n("sl_black", (0.022, 0.020, 0.024), 0.4), 0.3, 0.5)
    m["sl_bulb"], q = V.emit("sl_bulb", (1.0, 0.86, 0.72), 3.0)
    m["_bulb"] = q.inputs["Emission Strength"]
    m["sl_dress"], m["sl_dressd"] = n("sl_dress", (0.060, 0.052, 0.082), 0.95, (0.046, 0.040, 0.064), 120, 0.2), n("sl_dressd", (0.036, 0.031, 0.050), 0.95)
    m["sl_apron"] = n("sl_apron", (0.560, 0.500, 0.470), 0.95, (0.510, 0.455, 0.425), 90, 0.2)
    m["sl_skin"], m["sl_skinh"] = RU.skin("sl_skin", (0.530, 0.340, 0.232), (0.495, 0.308, 0.205), (0.380, 0.034, 0.050), (0.110, 0.050, 0.030), 0.05), n("sl_skinh", (0.500, 0.315, 0.210), 0.5, (0.455, 0.280, 0.185), 60, 0.10)
    for k, a, b in (("sl_cape", (0.330, 0.390, 0.440), (0.300, 0.355, 0.400)), ("sl_cape2", (0.430, 0.360, 0.330), (0.395, 0.330, 0.300))):
        m[k] = g(n(k, a, 0.55, b, 9, 0.05), 0.50, 0.3)
    # stone
    m["sl_stone"] = n("sl_stone", (0.300, 0.295, 0.285), 0.95, (0.200, 0.198, 0.192), 26, 0.55)
    m["sl_stoned"] = n("sl_stoned", (0.225, 0.221, 0.214), 0.95, (0.150, 0.148, 0.144), 30, 0.5)
    m["sl_hairk"], m["_wet"] = _hair("sl_hairk", (0.215, 0.080, 0.030))
    m["sl_hairb"] = n("sl_hairb", (0.250, 0.095, 0.036), 0.55, (0.200, 0.072, 0.026), 90, 0.1)
    m["sl_jean"], m["sl_jump"], m["sl_jumpd"] = n("sl_jean", (0.085, 0.110, 0.165), 0.95, (0.066, 0.086, 0.130), 150, 0.3), n("sl_jump", (0.120, 0.215, 0.215), 0.95, (0.095, 0.175, 0.175), 90, 0.35), n("sl_jumpd", (0.075, 0.140, 0.140), 0.95)
    m["sl_rust"], m["sl_rustd"] = n("sl_rust", (0.360, 0.115, 0.055), 0.95, (0.290, 0.090, 0.042), 90, 0.35), n("sl_rustd", (0.230, 0.070, 0.034), 0.95)
    m["sl_ink"], m["sl_card"] = n("sl_ink", (0.045, 0.030, 0.034), 0.7), n("sl_card", (0.680, 0.620, 0.540), 0.95, (0.640, 0.580, 0.500), 8, 0.05)
    m["sl_wood"], m["sl_woody"], m["sl_woodz"] = (U._wood("sl_wood" + ax, (0.350, 0.205, 0.125), (0.220, 0.120, 0.068), ax, 5.0, 0.15) for ax in "xyz")
    m["sl_shop"] = n("sl_shop", (0.250, 0.085, 0.090), 0.55, (0.225, 0.075, 0.080), 5, 0.05)
    m["sl_brick"] = BZ.blocks("sl_brick", (0.290, 0.190, 0.150), (0.240, 0.150, 0.115), (0.330, 0.290, 0.250), 0.24, 0.075, 0.35)
    for i, c in enumerate(((0.110, 0.200, 0.230), (0.340, 0.150, 0.110), (0.430, 0.350, 0.290), (0.120, 0.150, 0.110), (0.200, 0.090, 0.130))):
        m[f"sl_bt{i}"] = g(n(f"sl_bt{i}", c, 0.3), 0.20, 0.5)
    m["sl_towel"] = n("sl_towel", (0.600, 0.520, 0.480), 1.0, (0.540, 0.460, 0.420), 220, 0.7)
    m["sl_water"] = g(n("sl_water", (0.460, 0.520, 0.540), 0.05), 0.05, 0.9)
    p = m["sl_water"].node_tree.nodes["Principled BSDF"]
    p.inputs["Alpha"].default_value, p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = 0.55, (0.8, 0.88, 0.9, 1), 0.10
    m["sl_road"], m["sl_pave"] = n("sl_road", (0.120, 0.115, 0.112), 0.95, (0.095, 0.092, 0.090), 6, 0.3), BZ.blocks("sl_pave", (0.330, 0.305, 0.280), (0.290, 0.268, 0.245), (0.190, 0.175, 0.160), 0.60, 0.60, 0.25)
    m["sl_glass"] = Q.pane("sl_glass", 0.03)[0]
    m["sl_shirt"] = n("sl_shirt", (0.480, 0.470, 0.430), 0.95)
    return m


def _checks(name, a, b, k):
    """A floor of square tiles, two colours, thin joints, worn."""
    m, nt, p, tc, ln, N = BA._mat(name)
    ck, no, mx, bu = N("ShaderNodeTexChecker"), N("ShaderNodeTexNoise"), N("ShaderNodeMix"), N("ShaderNodeBump")
    ck.inputs["Scale"].default_value, ck.inputs["Color1"].default_value, ck.inputs["Color2"].default_value = 1 / k, (*a, 1), (*b, 1)
    of = N("ShaderNodeVectorMath")
    of.operation, of.inputs[1].default_value = "ADD", (0.013, 0.017, 0.11)
    ln(tc.outputs["Object"], of.inputs[0]), ln(of.outputs[0], ck.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 3.0, 5
    ln(tc.outputs["Object"], no.inputs["Vector"])
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    c = [i for i in mx.inputs if i.type == "RGBA"]
    mx.inputs[0].default_value = 0.35
    ln(ck.outputs["Color"], c[0]), ln(no.outputs["Color"], c[1]), ln([o for o in mx.outputs if o.type == "RGBA"][0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.32
    return m


# ---------------------------------------------------------------- the shop
class Shop:
    """The room, everything that is screwed to it, and the street. set(on, street)"""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("sl_shop")
        SN.flat_("sl_fl", -RX, RX, RY0, RY1, 0.0, m["sl_floor"], e), SN.flat_("sl_ce", -RX, RX, RY0, RY1, RH, m["sl_wall"], e)
        T = 1.02                                                # tiles up to here
        for a, b, k in ((0, T, "sl_tilew"), (T, RH, "sl_wall")):
            SN.wallx("sl_w", -RX, RX, RY1, a, b, m[k], e), SN.wallx("sl_w", -RX, RX, RY0, a, b, m[k], e)
            hl = [(SILL[0], SILL[1], SILL[2], SILL[3])] if a else []
            hr = [(WIN[0], WIN[1], WIN[2], WIN[3]), (DOOR[0], DOOR[1], 0.0, DOOR[2])]
            SN.wally("sl_w", RY0, RY1, -RX, a, b, m[k], e, hl)
            SN.wally("sl_w", RY0, RY1, RX, a, b, m[k], e, [(p, q, max(a, u), min(b, v)) for p, q, u, v in hr if min(b, v) > max(a, u)])
        BZ.boxes("sl_ra", [(tr((0, y, T)), (2 * RX, 0.03, 0.045)) for y in (RY0 + 0.012, RY1 - 0.012)] + [(tr((-RX + 0.012, (RY0 + SILL[0]) / 2, T)), (0.03, SILL[0] - RY0, 0.045)), (tr((-RX + 0.012, (SILL[1] + RY1) / 2, T)), (0.03, RY1 - SILL[1], 0.045))], m["sl_white"], e)
        BZ.boxes("sl_sk", [(tr((0, y, 0.045)), (2 * RX, 0.03, 0.09)) for y in (RY0 + 0.014, RY1 - 0.014)] + [(tr((-RX + 0.014, 0, 0.045)), (0.03, RY1 - RY0, 0.09))], m["sl_white"], e)
        # the counter and the two mirrors
        bx("sl_ct", (0, RY1 - 0.19, 0.845), (2 * RX - 1.7, 0.38, 0.045), m["sl_white"], e, 0.008), bx("sl_cb", (0, RY1 - 0.17, 0.62), (2 * RX - 1.8, 0.32, 0.40), m["sl_woody"], e, 0.006)
        for x in (-1.52, -1.10, 1.10, 1.52):
            lathe("sl_kn", [(0.0001, 0), (0.014, 0.002), (0.016, 0.012), (0.0001, 0.018)], m["sl_chrome"], e, (0, 0, 0), 20).matrix_local = tr((x, RY1 - 0.332, 0.70)) @ rot(G2, 4, "X")
        self.mir, B_ = [], []
        for x in (MEX, BRX):
            z = (MZ0 + MZ1) / 2
            P = rounded(MW, (MZ1 - MZ0) / 2, 0.09)
            o = RI.plate("sl_mirr", P, 0.004, m["sl_mir" if x > 0 else "sl_mir2"])
            o.parent, o.location = e, (x, RY1 - 0.030, z)
            self.mir.append(o)
            f = RI.plate("sl_mfr", rounded(MW + 0.075, (MZ1 - MZ0) / 2 + 0.075, 0.15), 0.030, m["sl_pinkl"], [rounded(MW - 0.004, (MZ1 - MZ0) / 2 - 0.004, 0.088)], 0.004)
            f.parent, f.location = e, (x, RY1 - 0.028, z)
            L = rounded(MW + 0.036, (MZ1 - MZ0) / 2 + 0.036, 0.12)
            seg = [math.dist(L[i], L[(i + 1) % len(L)]) for i in range(len(L))]
            c = np.concatenate([[0], np.cumsum(seg)])
            for j in range(18):
                q = c[-1] * j / 18
                i = int(np.searchsorted(c, q, "right") - 1)
                a, b = L[i], L[(i + 1) % len(L)]
                u = (q - c[i]) / max(1e-9, seg[i])
                B_.append((x + a[0] + (b[0] - a[0]) * u, RY1 - 0.062, z + a[1] + (b[1] - a[1]) * u))
        bl = SA.BY_ball("sl_blb0", 0.0195, m["sl_bulb"], e, 18, 12)
        bl.location, bl.visible_shadow = B_[0], False
        for q in B_[1:]:
            o = MC.put("sl_blb", bl.data, None, e)
            o.location, o.visible_shadow = q, False
        me = lathe("sl_sck0", [(0.0125, 0), (0.0125, 0.020), (0.0001, 0.020)], m["sl_chrome"], e, (0, 0, 0), 16, False)
        me.matrix_local = tr((B_[0][0], RY1 - 0.040, B_[0][2])) @ rot(G2, 4, "X")
        for q in B_[1:]:
            MC.put("sl_sck", me.data, None, e).matrix_local = tr((q[0], RY1 - 0.040, q[2])) @ rot(G2, 4, "X")
        # the mirror behind us
        o = RI.plate("sl_mirb", rounded(0.62, 0.60, 0.10), 0.004, m["sl_mir2"])
        o.parent, o.matrix_local = e, tr((MEX, RY0 + 0.028, 1.62)) @ rot(PI, 4, "Z")
        f = RI.plate("sl_mbf", rounded(0.68, 0.66, 0.15), 0.030, m["sl_wood"], [rounded(0.612, 0.592, 0.098)], 0.004)
        f.parent, f.matrix_local = e, tr((MEX, RY0 + 0.026, 1.62)) @ rot(PI, 4, "Z")
        # a basin in front of each chair, a tap, a hose
        for x in (MEX, BRX):
            R_ = [(0.0001, 0.720), (0.10, 0.722), (0.170, 0.745), (0.215, 0.800), (0.232, 0.858), (0.246, 0.874), (0.262, 0.872), (0.266, 0.856), (0.250, 0.800), (0.20, 0.720), (0.10, 0.680), (0.0001, 0.676)]
            lathe("sl_bas", MU.MI.round6(R_, 3), m["sl_white"], e, (x, RY1 - 0.40, 0), 64, False)
            lathe("sl_dr", [(0.0001, 0.7235), (0.020, 0.7235), (0.022, 0.722)], m["sl_chrome"], e, (x, RY1 - 0.40, 0), 24, False)
            E.tubes("sl_tap", [[(x - 0.17, RY1 - 0.10, 0.86), (x - 0.17, RY1 - 0.10, 0.99), (x - 0.165, RY1 - 0.12, 1.015), (x - 0.15, RY1 - 0.20, 1.018), (x - 0.142, RY1 - 0.235, 0.990)]], 0.011, m["sl_chrome"], e, 14)
        # bottles, a jar with combs, towels
        r = random.Random(3)
        for i in range(17):
            x = (-1.62, -1.50, -1.38, -1.26, -1.14, -0.05, 0.06, -0.12, 1.14, 1.26, 1.38, 1.50, -1.44, -1.20, 1.44, 1.32, 1.20)[i]
            y = RY1 - (0.085 if i < 12 else 0.175)
            h, w = r.uniform(0.11, 0.22), r.uniform(0.021, 0.032)
            q = lathe("sl_bo", MU.MI.round6([(0.0001, 0), (w, 0.0), (w, 0.72 * h), (0.36 * w, 0.82 * h), (0.36 * w, 0.90 * h)], 3), m[f"sl_bt{i % 5}"], e, (x, y, 0.868), 28, False)
            lathe("sl_bc", [(0.42 * w, 0.88 * h), (0.42 * w, 1.0 * h), (0.0001, 1.0 * h)], m[("sl_white", "sl_black", "sl_chrome")[i % 3]], e, (x, y, 0.868), 20, False)
        # shelves with towels at the back, a hood on a stand
        for z in (1.30, 1.72):
            bx("sl_sh", (-1.62, RY0 + 0.15, z), (1.25, 0.28, 0.03), m["sl_wood"], e, 0.004)
            for i in range(5):
                x = -2.10 + 0.24 * i
                for j in range(2 + (i * 3 + int(10 * z)) % 3):
                    q = bx("sl_tw", (x, RY0 + 0.155, z + 0.042 + 0.052 * j), (0.205, 0.235, 0.050), m[("sl_towel", "sl_apron", "sl_pinkl")[(i + j) % 3]], e, 0.020)
        d = self.hood = H.empty("sl_hood", e, (1.90, -1.35, 0))
        lathe("sl_hd", MU.MI.round6([(0.0001, 0.30), (0.12, 0.285), (0.20, 0.21), (0.228, 0.10), (0.232, 0.0), (0.222, 0.0), (0.215, 0.10), (0.188, 0.20), (0.11, 0.270), (0.0001, 0.284)], 3), m["sl_pink"], d, (0, 0, 1.42), 56, False)
        E.tubes("sl_hs", [[(0, 0.10, 0.05), (0, 0.24, 0.10), (0, 0.27, 0.9), (0, 0.27, 1.62), (0, 0.22, 1.72), (0, 0.10, 1.71)]], 0.016, m["sl_chrome"], d, 14)
        for i in range(5):
            a = 2 * PI * i / 5
            E.tubes("sl_hf", [[(0, 0.10, 0.07), (0.24 * C(a), 0.10 + 0.24 * S(a), 0.045)]], 0.012, m["sl_chrome"], d, 10)
            SA.BY_ball("sl_hw", 0.024, m["sl_black"], d, 14, 10).location = (0.24 * C(a), 0.10 + 0.24 * S(a), 0.024)
        # the left window, with its sill outside, and a strip of sky and wall behind it
        y0, y1, z0, z1 = SILL
        BZ.boxes("sl_lw", [(tr((-RX - 0.05, y, (z0 + z1) / 2)), (0.12, 0.055, z1 - z0 + 0.05)) for y in (y0, y1)] + [(tr((-RX - 0.05, (y0 + y1) / 2, z)), (0.12, y1 - y0, 0.055)) for z in (z0, z1)] + [(tr((-RX - 0.05, (y0 + y1) / 2, z0 + 0.72)), (0.05, y1 - y0, 0.035))], m["sl_white"], e)
        bx("sl_si", (-RX - 0.22, (y0 + y1) / 2, z0 + 0.0005), (0.40, y1 - y0 + 0.24, 0.05), m["sl_white"], e, 0.008)
        bx("sl_bw", (-RX - 3.2, 0, 2.0), (0.2, 9, 6.0), m["sl_brick"], e, 0.0)
        # the shop window, the door
        y0, y1, z0, z1 = WIN
        BZ.boxes("sl_rw", [(tr((RX + 0.04, y, (z0 + z1) / 2)), (0.12, 0.07, z1 - z0 + 0.07)) for y in (y0, y1)] + [(tr((RX + 0.04, (y0 + y1) / 2, z)), (0.12, y1 - y0, 0.07)) for z in (z0, z1)], m["sl_shop"], e)
        self.stage = bx("sl_st", (RX - 0.36, (y0 + y1) / 2, 0.125), (0.70, y1 - y0 + 0.10, 0.25), m["sl_pinkl"], e, 0.006)      # the floor of the display
        self.door = H.empty("sl_door", e, (RX + 0.02, DOOR[0] + 0.03, 0))
        w, h = DOOR[1] - DOOR[0] - 0.06, DOOR[2] - 0.03
        q = RI.plate("sl_dl", [(0, 0), (w, 0), (w, h), (0, h)], 0.045, m["sl_shop"], [[(0.10, 0.62), (w - 0.10, 0.62), (w - 0.10, h - 0.11), (0.10, h - 0.11)]], 0.003)
        q.parent, q.matrix_local = self.door, rot(G2, 4, "Z")
        BZ.boxes("sl_df", [(tr((RX + 0.02, y, DOOR[2] / 2)), (0.14, 0.05, DOOR[2])) for y in (DOOR[0] - 0.02, DOOR[1] + 0.02)] + [(tr((RX + 0.02, (DOOR[0] + DOOR[1]) / 2, DOOR[2] + 0.02)), (0.14, DOOR[1] - DOOR[0] + 0.10, 0.06))], m["sl_shop"], e)
        SA.BY_ball("sl_dk", 0.026, m["dz_brass"], self.door, 24, 16).location = (0.055, w - 0.06, 1.02)
        s = self.sign = H.empty("sl_sign", self.door, (0.040, w / 2, 1.44))
        bx("sl_sg", (0, 0, 0), (0.010, 0.50, 0.36), m["sl_card"], s, 0.003)
        BZ.boxes("sl_sgr", [(tr((0.0058, 0, z)), (0.0012, 0.46, 0.006)) for z in (-0.158, 0.158)] + [(tr((0.0058, y, 0)), (0.0012, 0.006, 0.32)) for y in (-0.227, 0.227)], m["sl_ink"], s)
        for i, (w_, z) in enumerate((("PLEASE", 0.098), ("FACE THE", 0.0), ("MIRROR", -0.098))):
            K_.text("sl_tx", w_, 0.092, m["sl_ink"], (0.0065, 0, z), (G2, 0, G2), s)
        E.tubes("sl_sgs", [[(0, -0.17, 0.18), (0, 0, 0.36), (0, 0.17, 0.18)]], 0.0022, m["sl_ink"], s, 6)
        # ---- outside
        o = self.out = H.empty("sl_out", e)
        SN.wally("sl_fc", -5.2, 5.0, RX + 0.10, 0, 3.55, m["sl_shop"], o, [(y0, y1, z0, z1), (DOOR[0], DOOR[1], 0, DOOR[2])])
        SN.wally("sl_fb", -9.2, 9.0, RX + 0.08, 3.55, 8.0, m["sl_brick"], o, [(y - 0.5, y + 0.5, 4.2, 5.7) for y in (-3.4, -0.6, 2.2)])
        BZ.boxes("sl_fw", [(tr((RX + 0.05, y, 4.95)), (0.05, 1.02, 1.52)) for y in (-3.4, -0.6, 2.2)], m["dz_pane"], o)
        BZ.boxes("sl_ff", [(tr((RX + 0.13, y + s_ * 0.53, 4.95)), (0.09, 0.07, 1.62)) for y in (-3.4, -0.6, 2.2) for s_ in (-1, 1)] + [(tr((RX + 0.13, y, z)), (0.09, 1.10, 0.07)) for y in (-3.4, -0.6, 2.2) for z in (4.18, 5.72, 4.95)], m["sl_white"], o)
        bx("sl_fs", (RX + 0.17, 0.0, 3.28), (0.12, 4.9, 0.42), m["sl_card"], o, 0.01)
        K_.text("sl_nm", "MIRROR, MIRROR", 0.330, m["sl_ink"], (RX + 0.232, 0.0, 3.275), (G2, 0, G2), o)
        n = 15                                                  # an awning in stripes
        for i in range(n):
            ya, yb = -2.45 + 4.9 * i / n, -2.45 + 4.9 * (i + 1) / n
            K_.sheet("sl_aw", lambda u, v, ya=ya, yb=yb: (RX + 0.16 + 0.95 * v, ya + (yb - ya) * u, 3.04 - 0.42 * v ** 1.15), 4, 12, m[("sl_pink", "sl_card")[i % 2]], o, 0.004)
            K_.sheet("sl_av", lambda u, v, ya=ya, yb=yb: (RX + 1.11, ya + (yb - ya) * u, 2.62 - 0.17 * v * np.sin(PI * np.clip(u, 0.06, 0.94)) ** 0.4), 12, 6, m[("sl_pink", "sl_card")[i % 2]], o, 0.004)
        SN.flat_("sl_pv", RX + 0.10, RX + 2.7, -30, 30, 0.0, m["sl_pave"], o), SN.flat_("sl_rd", RX + 2.7, RX + 9.0, -40, 40, -0.12, m["sl_road"], o), SN.flat_("sl_pv", RX + 9.0, RX + 40, -40, 40, 0.0, m["sl_pave"], o)
        bx("sl_kb", (RX + 2.76, 0, -0.055), (0.14, 60, 0.13), m["sl_card"], o, 0.0), bx("sl_kb", (RX + 8.95, 0, -0.055), (0.14, 60, 0.13), m["sl_card"], o, 0.0)
        for i, (y, w_) in enumerate(((-15.5, 2), (-7.7, 1), (0.2, 3), (8.0, 0), (15.9, 2))):
            DZ.house_(m, o, (RX + 14.2, y, 0), -G2, f"dz_h{w_}", ("dz_roof", "dz_roof1")[i % 2], seed=i + 3, porch=False)
        tm = dict(m, bark=m["dz_bark"], leafx=m["dz_tleaf"])
        for x, y, k, j in ((RX + 10.2, -3.8, 0.62, 4), (RX + 10.2, 4.3, 0.70, 5)):
            MC.put("sl_tr", DZ.RA.oak(random.Random(j), tm, 7.4, 4.6, 9000), tr((x, y, 0)) @ Matrix.Scale(k, 4), o)
        self.on, self.o = True, True

    def set(self, on=True, street=True):
        if on != self.on:
            self.on = on
            self.e.location.z = 0 if on else -500
        if street != self.o:
            self.o = street
            show([q for q in fam(self.out) if q.type != "EMPTY"], street)


def rounded(w, h, r, n=10):
    """The outline of a plate with round corners, (x, z)."""
    P = []
    for cx, cz, a in ((w - r, h - r, 0), (-w + r, h - r, G2), (-w + r, -h + r, PI), (w - r, -h + r, 1.5 * PI)):
        P += [(cx + r * C(a + G2 * i / n), cz + r * S(a + G2 * i / n)) for i in range(n + 1)]
    return P


class Chair:
    """A hairdresser's chair. set(M): its foot in M; spin turns everything above the foot. It looks to -Y."""

    def __init__(self, m, key="sl_seat"):
        e = self.e = H.empty("sl_ch")
        lathe("sl_c0", MU.MI.round6([(0.0001, 0.055), (0.10, 0.052), (0.255, 0.028), (0.262, 0.0)], 3), m["sl_chrome"], e, (0, 0, 0), 56, False)
        lathe("sl_c1", [(0.040, 0.04), (0.040, 0.30), (0.052, 0.30), (0.052, 0.46)], m["sl_chrome"], e, (0, 0, 0), 32, False)
        t = self.t = H.empty("sl_ct", e)
        bx("sl_cs", (0, 0.02, 0.535), (0.50, 0.50, 0.120), m[key], t, 0.045), bx("sl_cu", (0, 0.02, 0.465), (0.44, 0.44, 0.03), m["sl_chrome"], t, 0.008)
        rows = []
        for j in range(15):
            u = j / 14
            z = 0.60 + 0.46 * u
            w, y, d = 0.220 + 0.018 * S(PI * u) - 0.05 * max(0, u - 0.85) / 0.15, 0.245 + 0.050 * u, 0.030 + 0.014 * S(PI * u)
            rows.append([(w * (abs(C(a)) ** 0.5) * (1 if C(a) >= 0 else -1), y + d * (abs(S(a)) ** 0.8) * (1 if S(a) >= 0 else -1), z) for a in [2 * PI * i / 40 for i in range(40)]])
        D.loft("sl_cbk", rows, m[key], t, cap=True)
        E.tubes("sl_cbf", [[(s * 0.17, 0.24, 0.46), (s * 0.17, 0.315, 0.52), (s * 0.17, 0.335, 0.72)] for s in (-1, 1)], 0.012, m["sl_chrome"], t, 12)
        for s in (-1, 1):
            E.tubes("sl_car", [[(s * 0.235, 0.20, 0.47), (s * 0.292, 0.20, 0.52), (s * 0.292, 0.20, 0.735), (s * 0.292, 0.17, 0.765), (s * 0.292, -0.13, 0.765), (s * 0.292, -0.16, 0.735), (s * 0.292, -0.16, 0.53), (s * 0.235, -0.16, 0.47)]], 0.011, m["sl_chrome"], t, 12)
            bx("sl_cap", (s * 0.292, 0.02, 0.785), (0.062, 0.30, 0.030), m[key], t, 0.013)
        E.tubes("sl_cfr", [[(s * 0.10, -0.16, 0.45), (s * 0.12, -0.30, 0.36), (s * 0.12, -0.42, 0.228), (s * 0.12, -0.52, 0.220)] for s in (-1, 1)] + [[(-0.17, -0.44, 0.222), (0.17, -0.44, 0.222)], [(-0.17, -0.51, 0.222), (0.17, -0.51, 0.222)]], 0.0105, m["sl_chrome"], t, 12)
        self.e.matrix_world = FAR

    def set(self, M=None, spin=0.0):
        self.e.matrix_world = M if M is not None else FAR
        self.t.rotation_euler.z = spin


class Cape:
    """The cape of somebody who sits: from the neck over arms and lap. In the frame of the body (it hangs on g.root). set(bumps=((x, z, how far), ...))"""
    N, M_ = 96, 44

    def __init__(self, p, m, key):
        self.p = p
        i = np.arange(self.N * self.M_).reshape(self.M_, self.N)
        F = [(i[a, b], i[a, (b + 1) % self.N], i[a + 1, (b + 1) % self.N], i[a + 1, b]) for a in range(self.M_ - 1) for b in range(self.N)]
        self.o = E.solid(p.nm + "_cape", self._pts().reshape(-1, 3), F, m[key], p.g.root)
        self.o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        lathe(p.nm + "_capec", [(0.0600, 1.292), (0.0680, 1.292), (0.0690, 1.318), (0.0620, 1.322)], m[key], p.g.root, (0, 0.002, 0), 48, False)

    def _pts(self, bumps=(), sway=0.0, leg=None):
        a = 2 * np.pi * np.arange(self.N) / self.N              # 0 = own left (+X), 3/2 pi = the front (-Y)
        u = np.linspace(0, 1, self.M_)[:, None]
        #        u     z(front) z(back)  rx     front   back
        K = np.array(((0.00, 1.305, 1.305, 0.066, 0.064, 0.064), (0.06, 1.280, 1.282, 0.105, 0.088, 0.084), (0.14, 1.248, 1.250, 0.172, 0.122, 0.112), (0.24, 1.170, 1.170, 0.226, 0.176, 0.136), (0.36, 1.020, 1.030, 0.258, 0.232, 0.150),
                      (0.48, 0.865, 0.900, 0.280, 0.300, 0.150), (0.58, 0.780, 0.800, 0.292, 0.380, 0.148), (0.68, 0.732, 0.735, 0.296, 0.452, 0.148), (0.78, 0.660, 0.700, 0.292, 0.500, 0.148), (0.90, 0.540, 0.670, 0.288, 0.512, 0.148), (1.00, 0.440, 0.655, 0.290, 0.520, 0.148)))
        g = lambda j: np.interp(u[:, 0], K[:, 0], K[:, j])[:, None]    # noqa: E731
        zf, zb, rx, yf, yb = (g(j) for j in range(1, 6))
        for w in (zf, zb, rx, yf, yb):                          # round the corners of the table
            for _ in range(3):
                w[1:-1] = 0.25 * w[:-2] + 0.5 * w[1:-1] + 0.25 * w[2:]
        s, c = np.sin(a)[None], np.cos(a)[None]
        fr = np.clip(-s, 0, 1) ** 0.8
        e = np.abs(c) ** 0.86 * np.sign(c)
        x = rx * e
        y = np.where(s < 0, -yf * np.abs(s) ** 0.86, yb * np.abs(s) ** 0.86)
        z = zb + (zf - zb) * fr
        d = np.clip((u - 0.16) / 0.84, 0, 1)                    # folds, deeper towards the hem
        w = 0.004 + 0.016 * d ** 1.4
        f = w * (np.sin(13 * a[None] + 1.3 * u) + 0.55 * np.sin(23 * a[None] - 2.0 * u + 1.0)) * np.clip(u / 0.2, 0, 1)
        n_ = np.sqrt((e / 0.3) ** 2 + (s / 0.4) ** 2) + 1e-6
        x, y = x + f * (e / 0.3) / n_, y + f * (s / 0.4) / n_
        lap = np.exp(-((u - 0.66) / 0.10) ** 2) * fr            # a hollow between the two knees
        z = z + lap * (0.020 * np.cos(np.clip(x / 0.088, -PI, PI) * 1.0 - PI) - 0.006)
        P = np.stack([x + 0 * z, y + 0 * z, z + 0 * x], -1)
        for bx_, bz, k in bumps:                                # a hand that would like to get out
            r2 = ((P[..., 0] - bx_) / 0.052) ** 2 + ((P[..., 2] - bz) / 0.060) ** 2
            h = k * np.exp(-r2) * (P[..., 1] < 0)
            P[..., 1] -= h
            P[..., 2] += 0.45 * h
        if leg:                                                 # a leg that is lifted takes the cloth with it: (side -1/1, kick, out, height of its hinge)
            s_, k_, o_, top = leg
            for _ in range(2):
                q = np.clip((top - P[..., 2]) / math.cos(k_), 0.10, 0.62) * math.sin(k_)
                xc, yf_ = s_ * 0.084 * math.cos(o_) + q * math.sin(o_), -0.345 - q * math.cos(o_) - 0.082
                w = np.exp(-(np.maximum(np.abs(P[..., 0] - xc) - 0.060, 0) / 0.075) ** 2) * np.clip((0.84 - P[..., 2]) / 0.12, 0, 1) * (P[..., 1] < -0.10)
                P[..., 1] += w * np.minimum(0.0, yf_ - P[..., 1])
            P[..., 2] += 0.10 * math.sin(k_) * w * np.clip((0.74 - P[..., 2]) / 0.25, 0, 1)
        return P

    def set(self, bumps=(), leg=None):
        P = self._pts(bumps, 0.0, leg)
        self.o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()), self.o.data.update()


def kid_(m, name, k, style, hair, coat, dark, skin="", curls=False):
    """Somebody in a cape: no arms, one never sees them."""
    p = SK._kid(m, name, k, skin, hair, style, coat, curls=curls, jean="sl_jean")
    VI._dress(p, m, coat, SK.JUMP, dark, 0.0, 0.0, 1.0)
    SK.benchlegs(p, m, "sl_jean")
    p.arms_ = [o for o in p.objs() if any(q in o.name for q in ("_sl0", "_sl1", "_cu0", "_cu1", "sleeve"))] + [q for h in p.g.hands for q in (h.ob, h.nob)] + [o for a in p.g.arms for q in a for o in fam(q) if o.type != "EMPTY"]
    return p


class Boy:
    """me and my brother, in cape and chair. sit(x, y, spin (0 = he looks into the mirror at +Y), chair, lean, bumps, legs, **face)"""

    def __init__(self, m, name, k, coat, dark, cape, hair, seat="sl_seat", skin="3"):
        self.p = kid_(m, name, k, "boy", hair, coat, dark, skin, True)
        self.k = k
        self.c = Cape(self.p, m, cape)
        self.ch = Chair(m, seat)
        self._arms(False)
        self.up = (0.84 - k) * 0.55                             # a cushion for the small one
        if self.up > 0.02:
            bx(name + "_cu", (0, -0.01, 0.600 + self.up / 2), (0.42, 0.42, self.up), m["sl_towel"], self.ch.t, 0.03)
        self.lap = [o for o in fam(self.p.g.root) if o.name.startswith(name + "_lap")]      # own right, own left
        for o in fam(self.p.g.root):
            if o.name.startswith(name + "_seat"):
                o.scale.y = 0.80                                # it looked out under the cape behind
        self.shin = [lathe(name + "_shin", [(0.0001, -0.300), (0.034, -0.310), (0.050, -0.345), (0.053, -0.420), (0.050, -0.520), (0.046, -0.610), (0.0001, -0.612)], m["sl_jean"], lg, (s * 0.084, -0.012, 0), 40, False)
                     for s, lg in zip((-1, 1), self.p.g.legs)]                              # the trouser leg of a foot that goes for a walk
        show(self.shin, False)

    def hide(self):
        self.p.hide()
        show(self.shin, False)
        self.ch.set(None)
        self._arms(False)

    def _arms(self, on):
        """In a cape nobody has arms; without it he has."""
        if self.__dict__.get("bare") == on:
            return
        self.bare = on
        for o in self.p.arms_:
            o.hide_render = o.hide_viewport = not on
        for o in self.p.objs():
            if "_cape" in o.name:
                o.hide_render = o.hide_viewport = on

    def stand(self, *a, **kw):
        """Without a cape, in his coat."""
        self._arms(True)
        show(self.shin, False)
        return self.p.stand(*a, **kw)

    def sit(self, x, y, spin=0.0, lean=0.0, bumps=(), kick=0.0, out=0.0, side=1, chair=True, z=0.0, **kw):
        p = self.p
        a = PI + spin
        if chair:
            self.ch.set(tr((x, y, 0)), a)
        c = V3((x, y, 0)) + rot(a, 3, "Z") @ V3((0, 0.055, 0))
        self._arms(False)
        p.sit(c.x, c.y, a, z=SEAT + self.up + z, lean=lean, **kw)
        for i, lg in enumerate(p.g.legs):
            lg.location.z += (SEAT + self.up + z) / self.k
            lg.rotation_euler = (-kick, 0.0, out) if i == side else (0.0, 0.0, 0.0)
        for q in list(p.sl) + list(p.cu):
            q.set()
        on = abs(kick) + abs(out) > 0.004
        for i in (0, 1):
            show([self.shin[i]], on and i == side), show([self.lap[i]], not (on and i == side))
        self.c.set(bumps, (2 * side - 1, kick, out, p.g.legs[side].location.z) if on else None)


# ---------------------------------------------------------------- she
def _curlers():
    """Where they sit: (direction from the middle of the skull, the axis of the curler)."""
    L = []
    for f in (38, 70, 102, 134, 166):
        f = math.radians(f)
        L.append((V3((0, -C(f), S(f))), V3((1, 0, 0))))
    for s in (-1, 1):
        for f, w in ((50, 36), (84, 40), (118, 40), (150, 38), (178, 36)):
            f, w = math.radians(f), math.radians(w)
            d = V3((s * S(w), -C(f) * C(w), S(f) * C(w)))
            L.append((d, V3((C(w), s * C(f) * S(w), -s * S(f) * S(w)))))
        for f, w in ((92, 76), (132, 74), (170, 68)):
            f, w = math.radians(f), math.radians(w)
            d = V3((s * S(w), -C(f) * C(w), S(f) * C(w)))
            L.append((d, V3((C(w), s * C(f) * S(w), -s * S(f) * S(w)))))
    return [(d.normalized(), a.normalized()) for d, a in L]


class Snek:
    """One small head on a neck. set(M (x along, z up), out 0..1, jaw, lids, tongue)"""

    def __init__(self, m, name="sl_sn"):
        self.nk = VI.Tube(name + "k", m["sl_snake"], 26, 14)
        e = self.e = H.empty(name)
        XH = -0.0050                                            # where the two halves of the head meet
        self.up, self.jw = H.empty(name + "u", e, (XH, 0, 0)), H.empty(name + "j", e, (XH, 0, -0.0005))

        def half(par, up, key, x0, wide, high, inset=0.0):
            rows = []
            for i in range(25):
                u = i / 24
                x = x0 + (0.0150 - inset - x0) * u
                w = 0.0044 + 0.0024 * sm(u / 0.40) - 0.0012 * sm((u - 0.40) / 0.35)
                h = high * (0.72 + 0.28 * sm(u / 0.35) - 0.36 * sm((u - 0.38) / 0.40))
                q = math.sqrt(max(0.0, 1 - max(0.0, (u - 0.70) / 0.30) ** 2)) if i < 24 else 0.06      # a round nose
                w, h = max(0.0006, (w * wide - inset) * q), h * (0.30 + 0.70 * q)
                rows.append([(x - XH, w * C(a), up * h * max(0.0, S(a)) - up * 0.0001 * max(0.0, -S(a))) for a in [2 * PI * j / 28 for j in range(28)]])
            return D.loft(name + ("t" if up > 0 else "b"), rows, m[key], par, cap=True)
        half(self.up, 1, "sl_snake", -0.0085, 1.0, 0.0050), half(self.jw, -1, "sl_belly", XH, 0.95, 0.0026)
        for par, up in ((self.up, -1), (self.jw, 1)):           # pink inside
            half(par, up, "sl_mouth", XH + 0.0002, 0.95, 0.0005, 0.0008)
        self.ey, self.li = [], []
        for s in (-1, 1):
            at = (0.0052 - XH, s * 0.0046, 0.0030)
            o = SA.BY_ball(name + "e", 0.00185, m["sl_black"], self.up, 16, 12)
            o.location = at
            g = SA.BY_ball(name + "g", 0.00050, m["gn_spark"], self.up, 8, 6)
            g.location = (at[0] + 0.0010, at[1] + s * 0.0011, at[2] + 0.0011)
            l = SA.BY_ball(name + "l", 0.00205, m["sl_snake"], self.up, 16, 12)
            l.location = at
            c = E.tubes(name + "c", [[(at[0] + 0.0016 * C(q), at[1] + s * 0.00205 * C(0.35), at[2] - 0.0009 * S(q) + 0.0001) for q in np.linspace(0, PI, 9)]], 0.00030, m["sl_black"], self.up, 6)
            self.ey += [o, g]
            self.li += [l, c]
        self.fa = E.tubes(name + "f", [[(0.0125 - XH, s * 0.0026, -0.0002), (0.0123 - XH, s * 0.0026, -0.0030)] for s in (-1, 1)], 0.00042, m["sl_white"], self.up, 6)
        self.tg = H.empty(name + "to", self.jw, (0.0085 - XH, 0, 0.0009))
        E.tubes(name + "to", [[(0, 0, 0), (0.0045, 0, 0.0012), (0.0085, 0, 0.0032)], [(0.0085, 0, 0.0032), (0.0112, 0.0018, 0.0058)], [(0.0085, 0, 0.0032), (0.0112, -0.0018, 0.0058)]], 0.00042, m["sl_black"], self.tg, 6)
        self.set()

    def set(self, P=None, M=None, jaw=0.0, lids=1.0, tongue=0.0, r=0.0054):
        """P: the line of its neck (world), M: the head at the end of it."""
        self.nk.set(P, (r, r, 0.9 * r, 0.82 * r)) if P is not None else self.nk.set()
        self.e.matrix_world = M if M is not None else FAR
        self.jw.rotation_euler.y, self.up.rotation_euler.y = 0.62 * jaw, -0.42 * jaw
        for o in self.li:
            o.scale = (1, 1, 1) if lids < 0.5 else (0, 0, 0)
        self.fa.scale = (1, 1, 1) if jaw > 0.12 else (0, 0, 0)
        self.tg.scale = (max(0.001, tongue),) * 3


class HerHead(KH.NakHead):
    """Dark red lips and calm brows; no hair at all: what she has instead is wound on curlers."""

    def _hair(self, r, m, grey):
        self.bun, self.hair = V3((0, 0.09, 0.03)), []


class Her:
    """Our hairdresser. pose(M, face, tails=0..1, t, **kw) like every lady; glasses("on" | matrix | None, fog)."""

    def __init__(self, m):
        self.m = m
        f = dict(m, bz_sk3=m["sl_skin"], bz_hd3=m["sl_skinh"], bz_iris=m["sl_iris"])
        was, FU.MomHead = FU.MomHead, lambda *a: KH.warped(KH.nakface, HerHead, *a)
        try:
            p = self.p = DR.lady_(f, "sl_her", "sl_dress", "bz_hair2", "sl_dress", "3")
        finally:
            FU.MomHead = was
        self.g, self.h = p.g, p.h
        for o in list(p.h.hair if isinstance(p.h.hair, (list, tuple)) else [p.h.hair]):
            if o is not None and o.name in bpy.data.objects:
                bpy.data.objects.remove(o)
        p.h.hair = []
        # an apron with a pocket
        a = np.linspace(-1.10, 1.10, 30)
        rows = [((0.985, 0.152, 0.122, 0), (0.93, 0.180, 0.148, 0), (0.85, 0.206, 0.175, 0.3), (0.65, 0.242, 0.220, 0.8), (0.42, 0.284, 0.268, 1.2))]
        P = [[((w + 0.012 * u * C(9 * q)) * S(q), -(d + 0.012 * u * C(9 * q)) * C(q) + 0.002, z) for q in a] for z, w, d, u in rows[0]]
        V_ = [q for r in P for q in r]
        o = E.solid("sl_apr", V_, [(i * 30 + j, i * 30 + j + 1, (i + 1) * 30 + j + 1, (i + 1) * 30 + j) for i in range(4) for j in range(29)], m["sl_apron"], p.g.root)
        o.modifiers.new("s", "SUBSURF").render_levels = 1
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        for s in (-1, 1):                                       # pearls in her ears
            q = SA.BY_ball("sl_prl", 0.0072, m["sl_white"], p.h.head, 20, 14)
            q.location = (s * 0.0745, 0.004, -0.034)
        # the scalp: narrow yellow bodies combed flat from the brow to the nape
        h = p.h
        r = np.random.default_rng(4)
        L = []
        for i in range(58):
            w = PI * (0.03 + 0.94 * i / 57)                     # the great circles run over the head from front to back
            Pn = []
            f0, f1 = 0.30 + 0.25 * S(w), PI + 0.42
            for v in np.linspace(f0, f1, 26):
                d = V3((C(w), -C(v) * S(w), S(v) * S(w) + 0.02 * S(5 * v + i)))
                Pn.append(tuple(self._on(d, 0.0035 + 0.0015 * S(3 * v + 2 * i))))
            L.append(Pn)
        self.scalp = E.tubes("sl_scalp", L, 0.0052, m["sl_snake"], h.head, 8)
        # the curlers and what is wound on them
        self.at, foam, coil, self.Hd = [], [], [], None
        for j, (d, ax) in enumerate(_curlers()):
            c = self._on(d, 0.0225)
            up = (d - ax * d.dot(ax)).normalized()
            fw = up.cross(ax)
            X = Matrix((ax, fw, up)).transposed().to_4x4()
            X.translation = c
            self.at.append(X)
            q = lathe("sl_cur", [(0.0065, -0.031), (0.0150, -0.031), (0.0165, -0.029), (0.0165, 0.029), (0.0150, 0.031), (0.0065, 0.031)], m["sl_foam"], None, (0, 0, 0), 28, False)
            q.matrix_world = X @ rot(G2, 4, "Y")
            foam.append(q)
            ph = r.uniform(0, 6)
            coil.append([tuple(X @ V3((-0.0235 + 0.047 * u, 0.0212 * C(2 * PI * 4.2 * u + ph), 0.0212 * S(2 * PI * 4.2 * u + ph)))) for u in np.linspace(0, 1, 90)])
        me = MC.bake("sl_foamm", foam)
        for q in foam:
            bpy.data.objects.remove(q)
        o = MC.put("sl_foamo", me)
        o.parent = h.head
        self.coil = E.tubes("sl_coil", coil, 0.0058, m["sl_snake"], h.head, 10)
        self.tl = [VI.Tube(f"sl_tl{j}", m["sl_snake"], 16, 9) for j in range(len(self.at))]
        self.sn = [Snek(m, f"sl_s{i}") for i in range(3)]
        # her sunglasses: two cat's eyes
        e = self.gl = H.empty("sl_glasses")
        for s in (-1, 1):
            Pn = [(0.0255 * C(a) * (1.0 + 0.10 * S(a)), 0.0185 * S(a) + 0.0085 * max(0.0, C(a) * s) ** 2 * (1 if S(a) > -0.2 else 0.3)) for a in [2 * PI * i / 44 for i in range(44)]]
            q = RI.plate("sl_ln", Pn, 0.0016, m["sl_lens"])
            q.parent, q.matrix_local = e, tr((s * 0.0310, 0, 0)) @ rot(s * 0.13, 4, "Z")
            f_ = E.tubes("sl_fr", [[(x, 0, z) for x, z in Pn + Pn[:1]]], 0.0022, m["sl_white"], None, 10)
            f_.parent, f_.matrix_local = e, tr((s * 0.0310, 0, 0)) @ rot(s * 0.13, 4, "Z")
            E.tubes("sl_ar", [[(s * 0.0560, 0.002, 0.0085), (s * 0.0800, 0.040, 0.0090), (s * 0.0880, 0.095, 0.0060), (s * 0.0880, 0.118, -0.006)]], 0.0017, m["sl_white"], e, 8)
        E.tubes("sl_br", [[(-0.0068, -0.001, 0.002), (0, -0.004, 0.005), (0.0068, -0.001, 0.002)]], 0.0019, m["sl_white"], e, 8)
        self.fam_ = [o for o in fam(p.g.root) + fam(p.h.root) if o.type != "EMPTY"]

    def _on(self, d, lift):
        """A point on her skull, seen from its middle."""
        o = V3(RU.SKULL)
        p = V3(self.h.on(tuple(d.normalized()), 0.0))
        v = p - o
        return o + v.normalized() * (min(v.length, 0.112) + lift)

    def hide(self):
        self.p.pose(FAR, dict())
        self.glasses(None)
        for q in self.tl:
            q.set()
        for q in self.sn:
            q.set()

    def pose(self, M, face=None, tails=0.0, t=0.0, **kw):
        self.p.pose(M, face or {}, **kw)
        Hd = self.Hd = self.p.h.head.matrix_world.copy()
        for j in range(len(self.tl)):
            self.tail(j, tails, t)

    def tail(self, j, k=1.0, t=0.0):
        """The end of the one in curler j stands up and waves."""
        q = self.tl[j]
        if k <= 0.01:
            q.set()
            return
        Y = self.Hd @ self.at[j]
        w = S(7.0 * t + 1.7 * j)
        L = 0.078 * k
        P = [Y @ V3((0.0200, 0.010, 0.0150)), Y @ V3((0.0245, 0.006, 0.0212 + 0.25 * L)), Y @ V3((0.026 + 0.006 * w, 0.006 * w, 0.0212 + 0.60 * L)), Y @ V3((0.024 + 0.022 * w, 0.014 * w, 0.0212 + L))]
        q.set(P, (0.0064, 0.0058, 0.0044, 0.0010))

    def snek(self, i, j, up=1.0, yaw=0.0, nod=0.0, t=0.0, k=1.65, **kw):
        """Head i comes out of curler j. up 0: asleep on it, 1: awake."""
        Y = self.Hd @ self.at[j]
        a = Y @ V3((-0.0235, 0.0, 0.0212))
        z = 0.0270 + 0.030 * up
        c = Y @ V3((-0.030 - 0.004 * up + 0.004 * S(1.4 * t) * up, -0.012 - 0.012 * up, z))
        P = [a, Y @ V3((-0.034, 0.003, 0.0260 + 0.006 * up)), Y @ V3((-0.036, 0.002 - 0.004 * up, 0.0265 + 0.019 * up)), c]
        X = Y.to_3x3() @ (rot(-G2 + yaw, 3, "Z") @ rot(nod, 3, "Y"))
        X = X.to_4x4()
        X.translation = c
        self.sn[i].set(P, X @ tr((0.0040, 0, 0)) @ Matrix.Scale(k, 4), r=0.0066, **kw)

    def glasses(self, how="on", fog=0.0, down=0.0):
        self.m["_lens"].default_value = fog
        if how is None:
            self.gl.matrix_world = FAR
        elif isinstance(how, str):
            self.gl.matrix_world = self.p.h.head.matrix_world @ tr((0, -0.1085 - 0.010 * down, 0.0070 - 0.022 * down))
        else:
            self.gl.matrix_world = how


# ---------------------------------------------------------------- the ones who turned around
def stone_(m, name, objs, key="sl_stone"):
    """Everything in objs as it stands now, turned to stone."""
    me = MC.bake(name, objs)
    me.materials.clear()
    me.materials.append(m[key])
    me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))
    o = MC.put(name, me)
    return o


def coats_(m):
    """A customer. He holds out both arms, and people hang their coats on them."""
    W0 = (((0.046, -0.056, -0.040), (0.0050, -0.0030, 0.0010), 0.032), ((-0.046, -0.056, -0.040), (-0.0050, -0.0030, 0.0010), 0.032))
    p = BA.man(m, "slc", 1.02, (0.5, 0.35, 0.25), "sl_shirt", "sl_jean", "bz_hair2", "deacon", W0, 44)
    BA.nohat(p), TG.manhair(p, m, "bz_hair2", 4, 1, 2600)
    h = [B.grip(V3((s * 0.560, -0.100, 1.215)), V3((s * 0.985, -0.12, 0.10)), V3((0.10 * s, -0.20, -0.97))) for s in (-1, 1)]
    for q in p.g.hands:
        q.set((0.35, 0.40, 0.45, 0.55), 0.3)
    p.pose(Matrix.Identity(4) @ Matrix.Scale(1.02, 4), dict(lids=1.05, jaw=0.55, smile=-0.10, nod=-0.02), None, hands=tuple(h), hint=(0.35, 0.50, -0.80), twist=0.10)
    bpy.context.view_layer.update()
    o = stone_(m, "sl_man", [q for q in p.objs() if q.type != "EMPTY" and not q.hide_render])
    p.hide()
    e = H.empty("sl_coats")
    o.parent = e
    # what hangs on him: a jacket (mine), a scarf, a hat, an umbrella
    for s, key, dk, x, k in ((-1, "sl_jump", "sl_jumpd", 0.500, 0.92), (1, "sl_rust", "sl_rustd", 0.470, 0.74)):
        jacket_(m, key, dk, e, tr((s * x, -0.125, 1.262)) @ rot(s * 0.10, 4, "Z") @ Matrix.Scale(k, 4))
    q = lathe("sl_hat", MU.MI.round6([(0.0001, 0.115), (0.055, 0.112), (0.092, 0.085), (0.100, 0.020), (0.150, 0.004), (0.160, -0.004), (0.150, -0.008), (0.096, 0.004)], 3), m["sl_wood"], e, (0, 0, 0), 48, False)
    q.matrix_local = tr((0.0, 0.004, 1.612)) @ rot(-0.10, 4, "X")
    e.matrix_world = FAR
    return e


def jacket_(m, key, dark, par, M):
    """A child's coat that hangs by its loop: the loop at the origin, the front to -Y."""
    e = H.empty("sl_jk", par)
    e.matrix_local = M
    n = 72
    a = 2 * np.pi * np.arange(n) / n
    rows = []
    for z, w, d, y, f in ((-0.030, 0.050, 0.030, 0.0, 0), (-0.050, 0.072, 0.040, 0.0, 0), (-0.075, 0.120, 0.046, 0.002, 0), (-0.110, 0.150, 0.050, 0.004, 0.2), (-0.200, 0.148, 0.056, 0.004, 0.6), (-0.340, 0.156, 0.062, 0.002, 1.0), (-0.480, 0.170, 0.068, 0.0, 1.3), (-0.560, 0.178, 0.072, 0.0, 1.5)):
        c, s_ = np.cos(a), np.sin(a)
        g = 1 + f * 0.050 * np.sin(7 * a + 6 * z) + f * 0.030 * np.sin(12 * a + 1.0 - 9 * z)
        rows.append([(float(w * abs(p) ** 0.8 * np.sign(p) * k), float(y + d * q * k), z) for p, q, k in zip(c, s_, g)])
    D.loft("sl_jkb", rows, m[key], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
    for s in (-1, 1):                                           # the sleeves
        t = VI.Tube("sl_jks", m[key], 26, 20)
        t.set([V3((s * 0.128, 0.0, -0.092)), V3((s * 0.170, -0.004, -0.170)), V3((s * 0.186, -0.016, -0.300)), V3((s * 0.180, -0.030, -0.430))], (0.036, 0.046, 0.044, 0.040), wob=0.05, seed=2.0 * s)
        t.o.parent = e
        u = VI.Tube("sl_jkc", m[dark], 8, 20)
        u.set([V3((s * 0.1805, -0.0285, -0.415)), V3((s * 0.180, -0.030, -0.432)), V3((s * 0.179, -0.032, -0.448))], (0.0435, 0.0435, 0.0420))
        u.o.parent = e
    lathe("sl_jkk", MU.MI.round6([(0.048, -0.055), (0.062, -0.050), (0.066, -0.020), (0.058, -0.012), (0.050, -0.022)], 3), m[dark], e, (0, 0, 0), 40, False)
    for i in range(5):
        SA.BY_ball("sl_jkn", 0.0095, m["sl_white"], e, 16, 10).location = (0.0, -0.0555 - 0.0030 * i, -0.130 - 0.085 * i)
    E.tubes("sl_jkl", [[(-0.012, 0.040, -0.030), (0, 0.030, 0.006), (0.012, 0.040, -0.030)]], 0.0022, m[dark], e, 6)
    return e


class Hero:
    """The only customer who ever complained: a sword, a shield with a mirror in it, and a haircut. All of stone, but for the mirror. .e: his place"""

    def __init__(self, m):
        W0 = (((0.050, -0.054, -0.045), (0.0060, -0.0040, 0.0010), 0.032), ((-0.050, -0.054, -0.045), (-0.0060, -0.0040, 0.0010), 0.032), ((0.0, -0.100, -0.075), (0, -0.0050, -0.004), 0.024))
        p = BA.man(m, "slh", 1.06, (0.5, 0.35, 0.25), "sl_shirt", "sl_jean", "bz_hair2", "deacon", W0, 47)
        BA.nohat(p)
        for o in list(p.h.hair if isinstance(p.h.hair, (list, tuple)) else [p.h.hair]):
            if o is not None and o.name in bpy.data.objects:
                bpy.data.objects.remove(o)
        p.h.hair = []
        for o in [q for q in p.objs() if q.name.startswith(("l_button", "l_collar", "l_pocket", "l_flap"))]:
            o.hide_render = True
        G = p.g.root
        ex = []
        a = np.linspace(0, 2 * PI, 73)[:-1]
        rows = [[((w + 0.010 * u * C(18 * q)) * C(q), (d + 0.010 * u * C(18 * q)) * S(q) + 0.004, z + (0.012 * u * C(18 * q) if z < 0.6 else 0)) for q in a] for z, w, d, u in ((0.985, 0.170, 0.140, 0), (0.93, 0.190, 0.158, 0.3), (0.80, 0.215, 0.190, 1.0), (0.62, 0.245, 0.225, 1.6))]
        ex.append(D.loft("slh_tu", rows, m["sl_stone"], G, cap=False))
        ex.append(E.tubes("slh_be", [[(0.176 * C(q), 0.146 * S(q) + 0.004, 0.985) for q in np.linspace(0, 2 * PI, 60)]], 0.014, m["sl_stone"], G, 10))
        for th, sh, ft in p.g.leg:                              # greaves
            ex.append(lathe("slh_gr", MU.MI.round6([(0.066, -0.30), (0.070, -0.28), (0.082, -0.12), (0.076, 0.00), (0.080, 0.05), (0.070, 0.055)], 3), m["sl_stone"], sh, (0, 0, 0), 28, False))
        # a bowl cut, by somebody in a hurry
        h = p.h
        nA, nE = 520, 34

        def hem(q):
            q = (q + PI) % (2 * PI) - PI
            z = 0.36 + 0.16 * S(3 * q + 0.6) + 0.10 * (1 if S(17 * q) > 0.2 else -1) * (0.5 + 0.5 * C(q))
            z -= 0.55 * ease(abs(q), 0.9, 1.5)
            return min(1.0, z + (0.34 if 0.25 < q < 0.62 else 0.0))       # one snip too many
        V_, F_ = [], []
        for j in range(nE):
            for i in range(nA):
                q = 2 * PI * i / nA
                e0 = hem(q)
                e_ = e0 + (PI / 2 - 0.004 - e0) * (j / (nE - 1)) ** 0.8
                d = V3((S(q) * C(e_), -C(q) * C(e_), S(e_)))
                o_ = V3(RU.SKULL)
                pt = V3(h.on(tuple(d), 0.0)) - o_
                r = min(pt.length, 0.112) + 0.021 + 0.0042 * S(34 * q + 2 * S(3 * e_)) * C(e_) + 0.006 * C(e_) * (1 - j / nE)
                r -= 0.022 * sm((0.20 - abs((q + PI) % (2 * PI) - PI + 0.62)) / 0.05) * sm((1.25 - e_) / 0.12)                       # and a stripe that is simply gone
                V_.append(tuple(o_ + pt.normalized() * r))
        i_ = np.arange(nA * nE).reshape(nE, nA)
        F_ = [(int(i_[j, i]), int(i_[j, (i + 1) % nA]), int(i_[j + 1, (i + 1) % nA]), int(i_[j + 1, i])) for j in range(nE - 1) for i in range(nA)]
        o = E.solid("slh_ha", V_, F_, m["sl_stone"], h.head)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.012
        ex.append(o)
        # he has just raised the sword, and looks over the edge of his shield
        hr = B.grip(V3((-0.330, -0.060, 1.640)), V3((-0.35, -0.86, 0.36)), V3((0.86, -0.42, -0.10)))
        hl = B.grip(V3((0.330, -0.300, 1.020)), V3((-0.94, -0.05, 0.10)), V3((0.02, 0.98, 0.06)))
        p.g.hands[0].set((1.02, 1.05, 1.08, 1.12), 0.85), p.g.hands[1].set((1.02, 1.05, 1.08, 1.12), 0.85)
        X = Matrix.Scale(1.06, 4)
        p.pose(Matrix.Identity(4), dict(lids=1.10, jaw=0.30, smile=-0.05, nod=0.0), None, hands=(X @ hr, X @ hl), hint=(0.75, 0.45, -0.45), feet=((-0.150, 0.14, 0, 0.25), (0.120, -0.20, 0, 0)), drop=0.045, twist=0.12)
        bpy.context.view_layer.update()
        e = self.e = H.empty("sl_hero")
        g = X @ hr
        ax = (g.to_3x3() @ V3((1, 0, 0))).normalized()          # along the fist, towards the thumb
        gp = (g @ V3((0, -0.026, 0.066)))
        up = ax if ax.z > 0 else -ax
        q = up.to_track_quat("Z", "X").to_matrix().to_4x4()
        q.translation = gp
        bl = RI.plate("slh_bl", [(-0.026, 0.07), (0.026, 0.07), (0.021, 0.52), (0.0, 0.62), (-0.021, 0.52)], 0.010, m["sl_stone"], (), 0.003)
        gr = E.tubes("slh_gd", [[(0, 0, -0.075), (0, 0, 0.07)], [(-0.080, 0, 0.070), (0.080, 0, 0.070)]], 0.0125, m["sl_stone"], None, 10)
        po = SA.BY_ball("slh_po", 0.020, m["sl_stone"], None, 16, 12)
        po.location = (0, 0, -0.085)
        bpy.context.view_layer.update()
        for w in (bl, gr, po):
            w.matrix_world = q @ w.matrix_world
        self.sh = tr((0.235, -0.385, 0.960)) @ rot(0.06, 4, "X")
        R = 1.05                                                # the shield is a piece of a ball
        rim = 0.262
        pf = [(rim * u, math.sqrt(R * R - (rim * u) ** 2) - R) for u in np.linspace(0.0003, 1, 22)]
        self.mirror = lathe("sl_shm", pf, m["sl_mir2"], None, (0, 0, 0), 96, False)
        bk = lathe("slh_sb", [(r, z - 0.012) for r, z in pf], m["sl_stone"], None, (0, 0, 0), 64, False)
        ri = E.tubes("slh_sr", [[(rim * C(w), rim * S(w), pf[-1][1] - 0.004) for w in np.linspace(0, 2 * PI, 90)]], 0.019, m["sl_stone"], None, 12)
        for w in (self.mirror, bk, ri):
            w.matrix_world = self.sh @ rot(G2, 4, "X")
        bpy.context.view_layer.update()
        o = stone_(m, "sl_heroo", [w for w in p.objs() + [q for q in ex] if w.type != "EMPTY" and not w.hide_render] + [bl, gr, po, bk, ri])
        for w in (bl, gr, po, bk, ri):
            bpy.data.objects.remove(w)
        p.hide()
        o.parent = e
        X_ = self.mirror.matrix_world.copy()
        self.mirror.parent = e
        self.mirror.matrix_local = X_
        bx("sl_plinth", (0, -0.02, -0.03), (0.62, 0.62, 0.06), m["sl_stoned"], e, 0.010)
        e.matrix_world = FAR


def pigeon_(m):
    """It looked in through the window on Tuesday. It looks to -Y; its feet at z = 0."""
    e = H.empty("sl_pig")
    parts = []                                                  # balls that melt into one bird
    for at, r, tilt in (((0, 0.020, 0.118), (0.060, 0.098, 0.058), 0.16), ((0, -0.036, 0.138), (0.055, 0.056, 0.060), 0.6), ((0, -0.052, 0.172), (0.040, 0.040, 0.046), 0.2), ((0, -0.062, 0.204), (0.030, 0.029, 0.040), 0.1),
                        ((0, -0.069, 0.240), (0.0265, 0.031, 0.0270), 0.0), ((0, 0.094, 0.106), (0.034, 0.066, 0.022), 0.14)):
        q = SA.BY_ball("sl_pq", 1.0, m["sl_stone"], None, 36, 24)
        q.matrix_world = tr(at) @ rot(tilt, 4, "X") @ Matrix.Diagonal((*r, 1))
        parts.append(q)
    me = MC.bake("sl_pbm", parts)
    for q in parts:
        bpy.data.objects.remove(q)
    q = MC.put("sl_pb", me)
    q.parent = e
    x = q.modifiers.new("r", "REMESH")
    x.mode, x.voxel_size, x.use_smooth_shade = "VOXEL", 0.0034, True
    x = q.modifiers.new("s", "SMOOTH")
    x.factor, x.iterations = 0.5, 9
    b = lathe("sl_pk", [(0.0001, 0.026), (0.0028, 0.020), (0.0062, 0.006), (0.0075, 0.0)], m["sl_stoned"], e, (0, 0, 0), 14, False)
    bpy.context.view_layer.update()
    from mathutils.bvhtree import BVHTree
    skin = BVHTree.FromObject(q, bpy.context.evaluated_depsgraph_get())      # the melted bird is smaller than its balls were
    at = skin.ray_cast(V3((0, -0.3, 0.243)), V3((0, 1, 0)))[0]
    b.matrix_local = tr((0, at.y + 0.0045, 0.243)) @ rot(G2 + 0.25, 4, "X")
    for s in (-1, 1):
        w = SA.BY_ball("sl_pe", 0.0046, m["sl_stoned"], e, 14, 10)
        at, n = skin.ray_cast(V3((s * 0.2, -0.082, 0.2475)), V3((-s, 0, 0)))[:2]
        n = n if n.x * s > 0 else -n
        w.location = at - n * 0.0016
        r = SA.BY_ring("sl_pr", 0.0054, 0.0011, m["sl_stone"], e, 24, 8)
        r.matrix_local = tr(at + n * 0.0002) @ V3((0, -1, 0)).rotation_difference(n).to_matrix().to_4x4()
        # a wing: rows of feathers cut in stone
        for j in range(4):
            for i in range(6 - j):
                y = -0.030 + 0.026 * i + 0.013 * j
                f = RI.plate("sl_pf", [(-0.013, -0.006), (0.0, 0.004), (0.013, -0.006), (0.012, -0.030), (0.0, -0.044), (-0.012, -0.030)], 0.004, m["sl_stone" if (i + j) % 2 else "sl_stoned"], (), 0.001)
                f.parent = e
                f.matrix_local = tr((s * (0.0665 - 0.0045 * j - 0.10 * max(0.0, y - 0.03)), y, 0.158 - 0.020 * j - 0.18 * max(0, y))) @ rot(s * -0.20, 4, "Y") @ rot(G2, 4, "Z") @ rot(-0.95, 4, "Y")
        E.tubes("sl_pl", [[(s * 0.024, 0.004, 0.070), (s * 0.026, -0.004, 0.012)]] + [[(s * 0.026, -0.004, 0.008), (s * 0.026 + x, -0.004 + y, 0.0035)] for x, y in ((0, -0.032), (s * 0.018, -0.024), (-s * 0.016, -0.024), (0, 0.020))], 0.0036, m["sl_stoned"], e, 8)
        for x, y in ((0, -0.032), (s * 0.018, -0.024), (-s * 0.016, -0.024), (0, 0.020)):      # round tips, not open pipes
            SA.BY_ball("sl_pn", 0.0036, m["sl_stoned"], e, 12, 8).location = (s * 0.026 + x, -0.004 + y, 0.0035)
    for i in range(5):                                          # the tail
        f = RI.plate("sl_pt", [(-0.011, 0), (0.011, 0), (0.013, -0.075), (0, -0.082), (-0.013, -0.075)], 0.004, m["sl_stoned"], (), 0.001)
        f.parent, f.matrix_local = e, tr((0.010 * (i - 2), 0.122, 0.096 - 0.001 * i)) @ rot(0.10 * (i - 2), 4, "Z") @ rot(G2 - 0.12, 4, "X")
    e.matrix_world = FAR
    return e


def fly_(m):
    """And a fly."""
    e = H.empty("sl_flyo")
    for c, r in (((0, 0, 0.0040), (0.0030, 0.0036, 0.0028)), ((0, 0.0060, 0.0040), (0.0034, 0.0056, 0.0030)), ((0, -0.0048, 0.0040), (0.0028, 0.0022, 0.0024))):
        q = SA.BY_ball("sl_fb", 1.0, m["sl_stoned"], e, 18, 12)
        q.location, q.scale = c, r
    for s in (-1, 1):
        q = RI.plate("sl_fwg", [(0, 0), (0.0030, 0.0030), (0.0034, 0.0100), (0.0010, 0.0128), (-0.0012, 0.0080)], 0.0004, m["sl_stone"])
        q.parent, q.matrix_local = e, tr((s * 0.0016, 0.0005, 0.0068)) @ rot(-s * 0.42, 4, "Z") @ rot(-G2 + 0.10, 4, "X") @ Matrix.Diagonal((s, 1, 1, 1))
        E.tubes("sl_flg", [[(s * 0.0020, y, 0.0030), (s * 0.0048, y + d, 0.0044), (s * 0.0066, y + 2 * d, 0.0002)] for y, d in ((-0.002, -0.0014), (0.0005, 0.0), (0.003, 0.0014))], 0.00034, m["sl_stoned"], e, 5)
    e.matrix_world = FAR
    return e


# ---------------------------------------------------------------- what she holds
def handmirror_(m):
    """Its middle at the origin, it looks to -Y, the handle hangs down."""
    e = H.empty("sl_hm")
    q = lathe("sl_hmg", [(0.0001, 0.0), (0.098, 0.0)], m["sl_mir2"], e, (0, 0, 0), 64, False)
    q.matrix_local = tr((0, -0.0065, 0)) @ rot(G2, 4, "X")
    q = lathe("sl_hmb", MU.MI.round6([(0.0001, -0.008), (0.100, -0.008), (0.110, 0.0), (0.108, 0.008), (0.099, 0.005), (0.0001, 0.005)], 3), m["sl_pink"], e, (0, 0, 0), 64, False)
    q.matrix_local = rot(G2, 4, "X")
    E.tubes("sl_hmh", [[(0, 0, -0.105), (0, 0, -0.150), (0, 0, -0.235)]], 0.0125, m["sl_pink"], e, 14)
    e.matrix_world = FAR
    return e


def comb_(m):
    e = H.empty("sl_cmb")
    bx("sl_cbb", (0, 0, 0), (0.165, 0.0035, 0.013), m["sl_black"], e, 0.0012)
    BZ.boxes("sl_cbt", [(tr((-0.079 + 0.0036 * i, 0, -0.0160)), (0.0014 if i % 44 else 0.004, 0.0028, 0.022)) for i in range(45)], m["sl_black"], e)
    e.matrix_world = FAR
    return e


class Shears:
    """Scissors: the pivot at the origin, the blades along +Z. set(M, open)"""

    def __init__(self, m):
        e = self.e = H.empty("sl_scs")
        self.b = []
        for s in (-1, 1):
            q = H.empty("sl_scb", e)
            o = RI.plate("sl_scp", [(-0.0045, -0.02), (0.0045, -0.02), (0.0050, 0.01), (0.0008 * s, 0.095), (-0.0050, 0.01)], 0.0018, m["sl_chrome"], (), 0.0003)
            o.parent, o.location = q, (0, 0.0010 * s, 0)
            r = SA.BY_ring("sl_scr", 0.0125, 0.0023, m["sl_chrome"], q, 30, 10)
            r.location = (s * 0.012, 0.0010 * s, -0.062)
            E.tubes("sl_sch", [[(0, 0.0010 * s, -0.015), (s * 0.004, 0.0010 * s, -0.050)]], 0.0028, m["sl_chrome"], q, 8)
            self.b.append(q)
        e.matrix_world = FAR

    def set(self, M=None, op=0.0):
        self.e.matrix_world = M if M is not None else FAR
        for q, s in zip(self.b, (-1, 1)):
            q.rotation_euler.y = s * 0.24 * op


class Hose:
    """The hose of my basin and the water. set(nozzle matrix (water runs along -Z), t, on)"""

    def __init__(self, m):
        self.tb = VI.Tube("sl_hos", m["sl_chrome"], 50, 14)
        self.nz = lathe("sl_nz", MU.MI.round6([(0.0001, 0.052), (0.010, 0.050), (0.012, 0.020), (0.026, 0.004), (0.027, 0.0), (0.0001, 0.001)], 3), m["sl_chrome"], None, (0, 0, 0), 32, False)
        self.w = [VI.Tube(f"sl_wt{i}", m["sl_water"], 24, 8) for i in range(9)]
        self.set()

    def set(self, M=None, t=0.0, on=False, fall=0.22, root=(MEX + 0.17, RY1 - 0.10, 0.88)):
        if M is None:
            self.tb.set()
            self.nz.matrix_world = FAR
        else:
            self.nz.matrix_world = M
            a = M @ V3((0, 0, 0.050))
            r = V3(root)
            self.tb.set([r, r + V3((0, -0.04, 0.10)), (r + a) / 2 + V3((0.10, 0.02, -0.05)), a + (M.to_3x3() @ V3((0, 0, 1))) * 0.06, a], (0.0085, 0.0085))
        for i, w in enumerate(self.w):
            if M is None or not on:
                w.set()
                continue
            q = 2 * PI * i / 8 if i else 0.0
            p = M @ V3((0.016 * C(q) * (i > 0), 0.016 * S(q) * (i > 0), 0))
            d = (M.to_3x3() @ V3((0, 0, -1)))
            P = [p + d * fall * u + V3((0.0015 * S(31 * t + 9 * u + i), 0.0015 * C(27 * t + 8 * u + 2 * i), -0.05 * fall * u * u)) for u in np.linspace(0, 1, 7)]
            w.set(P, (0.0022, 0.0026, 0.0020, 0.0026, 0.0018))


def broom_(m):
    e = H.empty("sl_brm")
    E.tubes("sl_brs", [[(0, 0, 0.10), (0, 0, 1.30)]], 0.012, m["sl_wood"], e, 12), bx("sl_brh", (0, 0, 0.085), (0.30, 0.045, 0.035), m["sl_wood"], e, 0.008)
    r = random.Random(8)
    E.tubes("sl_brb", [[(x, y, 0.07), (x * 1.06, y * 1.3 - 0.004, 0.0)] for x, y in ((r.uniform(-0.145, 0.145), r.uniform(-0.018, 0.018)) for _ in range(420))], 0.0012, m["sl_black"], e, 4)
    e.matrix_world = FAR
    return e


def locks_(m, n=70, seed=2):
    """My hair, on the floor."""
    r = random.Random(seed)
    L = []
    for _ in range(n):
        x, y, a, q = r.gauss(0, 0.17), r.gauss(0, 0.13), r.uniform(0, 6.28), r.uniform(0.010, 0.022)
        L.append([(x + q * C(a + 4.4 * u) * (0.5 + u), y + q * S(a + 4.4 * u) * (0.5 + u), 0.004 + 0.006 * S(PI * u)) for u in np.linspace(0, 1, 9)])
    o = E.tubes("sl_lck", L, 0.0022, m["sl_hairb"], None, 5)
    o.matrix_world = FAR
    return o

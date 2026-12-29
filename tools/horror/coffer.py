"""EP117: a town in a wooden chest. The sun is its keyhole, the sky is its lid, the stars are nails, and DO NOT OPEN is cut through it.
The chest is modelled as large as one stands on a table (0.9 m) and is used twice: as it is, in the room outside, and a hundred times larger around the town.
In its own frame the floor inside is z = 0, the keyhole is in the front (+Y), the hinges are at the back (-Y). The town is at the origin, the room outside at x = 300.
Emerald belongs to whoever looks in (her eye, her sleeve) and to what is painted on the outside of the chest, and to nothing else."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import bazyl as BA
import belle as BL
import bengal as B
import bespoke as BE
import birch as BI
import biscuit as BC
import breizh as BZ
import car as K_
import detail as D
import dresser as DR
import eire as E
import ginkgo as GK
import gott as GT
import gumnut as GN
import hag as H
import haricot as HC
import machi as MA
import marche as MC
import murmur as MU
import salar as SA
import skein as SN
import skogs as SK
import souris as RI
import station as Q
import tangren as TG
import umi as U
import varde as VD
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
G2 = PI / 2
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
FAR = tr((0, 0, -300))
EMER = (0.004, 0.270, 0.100)
K = 100.0                                                       # how much larger the chest is around the town
IN = Matrix.Scale(K, 4)                                         # its place there
CW, CD, CH = 0.45, 0.35, 0.42                                   # half its width inside, half its depth, its height
WALL = 0.020
KEY = V3((0.0, CD, 0.270))                                      # the middle of the round part of the keyhole
KR = 0.024
EYE = V3((0.0, CD + 0.060, 0.262))                              # the middle of her eye when she looks in
ER = 0.039
OUT = V3((300.0, 0.0, 0.0))                                     # the room outside
TOPZ = 0.62                                                     # the table there
FIELD = (0.0, 21.0)                                             # the middle of the football field
FW, FD = 24.0, 27.0
TOWER = (-15.0, -2.0)
DECK = 40.50                                                    # the floor of its gallery, just under the lid
MINE = (9.4, -9.0)                                              # our house; its roof is flat
ROOF = 6.56
WORDS = ("DO", "NOT", "OPEN")


def keyhole(k=1.0, n=40):
    """Its outline (x, z) round the middle of the round part."""
    a0 = 0.36
    P = [(KR * k * S(a), -KR * k * C(a)) for a in np.linspace(a0, 2 * PI - a0, n)]
    return P + [(-0.0170 * k, -0.066 * k), (0.0170 * k, -0.066 * k)]


# ---------------------------------------------------------------- materials
def _iris(name):
    """An eye that looks along -Y: pupil, emerald threads, a dark rim, the white with a few veins. Returns (material, the socket of how much it glows, the socket of how wide the pupil is)."""
    m, nt, p, tc, ln, new = BA._mat(name)
    sp = new("ShaderNodeSeparateXYZ")
    ln(tc.outputs["Object"], sp.inputs[0])

    def math_(op, a, b=None, c=None):
        q = new("ShaderNodeMath")
        q.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                ln(v, q.inputs[i])
        return q.outputs[0]
    x, z = sp.outputs[0], sp.outputs[2]
    r = math_("DIVIDE", math_("SQRT", math_("ADD", math_("MULTIPLY", x, x), math_("MULTIPLY", z, z))), ER)
    an = math_("ARCTAN2", z, x)
    cb = new("ShaderNodeCombineXYZ")
    ln(math_("MULTIPLY", math_("COSINE", an), 5.0), cb.inputs[0]), ln(math_("MULTIPLY", math_("SINE", an), 5.0), cb.inputs[1]), ln(math_("MULTIPLY", r, 3.0), cb.inputs[2])
    n1 = new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 5.0, 5.0
    ln(cb.outputs[0], n1.inputs["Vector"])
    f = n1.outputs["Fac" if "Fac" in n1.outputs else 0]
    wide = new("ShaderNodeValue")
    wide.outputs[0].default_value = 0.155
    # the threads
    rp = new("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = 0.36, 0.66, (0.001, 0.085, 0.034, 1), (0.030, 0.420, 0.170, 1)
    ln(f, rp.inputs[0])
    # from the pupil outward
    mr = new("ShaderNodeMapRange")
    ln(r, mr.inputs["Value"]), ln(wide.outputs[0], mr.inputs["From Min"])
    mr.inputs["From Max"].default_value = 0.52
    sh = new("ShaderNodeValToRGB")
    e = sh.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = 0.0, 0.10, (0.0, 0.0, 0.0, 1), (1.15, 1.15, 1.15, 1)
    for q, c in ((0.45, 0.80), (0.80, 0.62), (0.97, 0.10)):
        w = e.new(q)
        w.color = (c, c, c, 1)
    ln(mr.outputs[0], sh.inputs[0])
    mu = new("ShaderNodeMixRGB")
    mu.blend_type, mu.inputs[0].default_value = "MULTIPLY", 1.0
    ln(rp.outputs[0], mu.inputs[1]), ln(sh.outputs[0], mu.inputs[2])
    out = new("ShaderNodeMapRange")                             # the white begins
    out.inputs["From Min"].default_value, out.inputs["From Max"].default_value = 0.505, 0.555
    ln(r, out.inputs["Value"])
    mx = new("ShaderNodeMixRGB")
    ln(out.outputs[0], mx.inputs[0]), ln(mu.outputs[0], mx.inputs[1])
    mx.inputs[2].default_value = (0.640, 0.600, 0.545, 1)
    ln(mx.outputs[0], p.inputs["Base Color"]), ln(mu.outputs[0], p.inputs["Emission Color"])
    glow = new("ShaderNodeMath")
    glow.operation = "MULTIPLY"
    glow.inputs[1].default_value = 1.0
    ln(math_("SUBTRACT", 1.0, out.outputs[0]), glow.inputs[0]), ln(glow.outputs[0], p.inputs["Emission Strength"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.05, 0.6
    return m, glow.inputs[1], wide.outputs[0]


def _shaft(name, col):
    """Light that hangs in the dust. Returns (material, how much)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree
    n.nodes.clear()
    N, L = n.nodes.new, n.links.new
    lw, em, ts, ad, ou, mu, at, m2 = N("ShaderNodeLayerWeight"), N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeAddShader"), N("ShaderNodeOutputMaterial"), N("ShaderNodeMath"), N("ShaderNodeAttribute"), N("ShaderNodeMath")
    lw.inputs[0].default_value = 0.45
    at.attribute_name = "fade"
    s1 = N("ShaderNodeMath")
    s1.operation, s1.inputs[0].default_value = "SUBTRACT", 1.0
    L(lw.outputs["Facing"], s1.inputs[1])
    pw = N("ShaderNodeMath")
    pw.operation, pw.inputs[1].default_value = "POWER", 1.6
    L(s1.outputs[0], pw.inputs[0])
    mu.operation = m2.operation = "MULTIPLY"
    L(pw.outputs[0], m2.inputs[0]), L(at.outputs["Fac"], m2.inputs[1]), L(m2.outputs[0], mu.inputs[0])
    mu.inputs[1].default_value = 0.1
    em.inputs["Color"].default_value = (*col, 1)
    L(mu.outputs[0], em.inputs["Strength"]), L(em.outputs[0], ad.inputs[0]), L(ts.outputs[0], ad.inputs[1]), L(ad.outputs[0], ou.inputs["Surface"])
    return m, mu.inputs[1]


def mats():
    m = BE.mats()
    n, g = D.mat, Q.gloss
    # the chest
    m["cf_side"] = U._wood("cf_side", (0.300, 0.185, 0.100), (0.170, 0.095, 0.048), "x", 3.0, 0.5)
    m["cf_sidey"] = U._wood("cf_sidey", (0.300, 0.185, 0.100), (0.170, 0.095, 0.048), "y", 3.0, 0.5)
    m["cf_lid"] = U._wood("cf_lid", (0.340, 0.215, 0.120), (0.190, 0.110, 0.058), "x", 2.4, 0.5)
    m["cf_deck"] = BC.boards("cf_deck", (0.470, 0.350, 0.225), (0.340, 0.240, 0.145), 0.070)
    m["cf_iron"] = BI._metal(n("cf_iron", (0.060, 0.056, 0.054), 0.55, (0.034, 0.031, 0.030), 40, 0.3), 0.6)
    m["cf_nail"], w = V.emit("cf_nail", (1.0, 0.86, 0.62), 0.10)
    m["_nail"] = w.inputs["Emission Strength"]
    m["cf_word"], w = V.emit("cf_word", (1.0, 0.90, 0.70), 1.6)
    m["_word"] = w.inputs["Emission Strength"]
    m["cf_sun"], w = V.emit("cf_sun", (1.0, 0.88, 0.62), 3.0)
    m["_sun"] = w.inputs["Emission Strength"]
    m["cf_cut"] = n("cf_cut", (0.018, 0.014, 0.012), 0.9)
    m["cf_paint"] = n("cf_paint", EMER, 0.55, tuple(0.75 * q for q in EMER), 60, 0.25)
    q = m["cf_paint"].node_tree.nodes["Principled BSDF"]
    q.inputs["Emission Color"].default_value = (*EMER, 1)
    m["_paint"] = q.inputs["Emission Strength"]
    m["_paint"].default_value = 0.10
    m["cf_shaft"], m["_shaft"] = _shaft("cf_shaft", (1.0, 0.86, 0.60))
    m["cf_mask"] = V.emit("cf_mask", (0, 0, 0), 0.0)[0]
    # the town: paper, card, matchwood, ink
    for k, a, b in (("cf_p0", (0.640, 0.600, 0.520), (0.580, 0.540, 0.462)), ("cf_p1", (0.560, 0.500, 0.400), (0.500, 0.440, 0.345)), ("cf_p2", (0.470, 0.395, 0.300), (0.410, 0.340, 0.252)), ("cf_p3", (0.360, 0.330, 0.300), (0.310, 0.284, 0.258)),
                    ("cf_r0", (0.150, 0.130, 0.125), (0.105, 0.090, 0.086)), ("cf_r1", (0.250, 0.170, 0.115), (0.190, 0.125, 0.082)), ("cf_r2", (0.300, 0.265, 0.225), (0.240, 0.210, 0.176))):
        m[k] = n(k, a, 0.95, b, 1.3, 0.12)
    m["cf_ink"] = n("cf_ink", (0.030, 0.029, 0.036), 0.7)
    m["cf_match"] = U._wood("cf_match", (0.560, 0.430, 0.280), (0.440, 0.320, 0.195), "z", 2.4, 0.3)
    m["cf_matchx"] = U._wood("cf_matchx", (0.560, 0.430, 0.280), (0.440, 0.320, 0.195), "x", 2.4, 0.3)
    m["cf_win"], w = V.emit("cf_win", (1.0, 0.64, 0.26), 0.05)
    w.inputs["Base Color"].default_value = (0.060, 0.050, 0.044, 1)
    m["_win"] = w.inputs["Emission Strength"]
    m["cf_lane"], m["cf_line"] = n("cf_lane", (0.260, 0.225, 0.190), 0.95, (0.205, 0.175, 0.148), 1.6, 0.25), n("cf_line", (0.660, 0.630, 0.560), 0.95)
    m["cf_turf"] = n("cf_turf", (0.330, 0.265, 0.160), 0.97, (0.262, 0.205, 0.118), 2.2, 0.4)
    m["cf_tree"], m["cf_tree1"] = n("cf_tree", (0.600, 0.560, 0.480), 0.95, (0.500, 0.460, 0.385), 1.6, 0.2), n("cf_tree1", (0.400, 0.330, 0.240), 0.95, (0.330, 0.268, 0.190), 1.6, 0.2)
    m["cf_lamp"], w = V.emit("cf_lamp", (1.0, 0.70, 0.32), 2.2)
    m["_lamp"] = w.inputs["Emission Strength"]
    m["cf_dead"] = n("cf_dead", (0.560, 0.470, 0.340), 0.95, (0.480, 0.395, 0.280), 12, 0.1)
    m["cf_glass"] = BI._metal(n("cf_glass", (0.900, 0.905, 0.900), 0.02), 1.0)
    m["cf_glass"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.015
    m["cf_tape"], w = V.emit("cf_tape", (0.420, 0.260, 0.120), 0.06)
    w.inputs["Base Color"].default_value = (0.330, 0.215, 0.110, 1)
    # she
    m["cf_eye"], m["_iris"], m["_wide"] = _iris("cf_eye")
    m["cf_skin"] = n("cf_skin", (0.460, 0.270, 0.180), 0.55, (0.405, 0.228, 0.148), 55, 0.18)
    m["cf_rim"] = g(n("cf_rim", (0.420, 0.180, 0.135), 0.25), 0.18, 0.6)
    m["cf_lash"] = n("cf_lash", (0.012, 0.009, 0.008), 0.5)
    m["cf_naili"] = g(n("cf_naili", (0.520, 0.330, 0.260), 0.3), 0.28, 0.5)
    m["cf_silk"] = n("cf_silk", EMER, 0.60, tuple(0.62 * q for q in EMER), 26, 0.2)
    q = m["cf_silk"].node_tree.nodes["Principled BSDF"]
    q.inputs["Emission Color"].default_value = (*EMER, 1)
    m["_silk"] = q.inputs["Emission Strength"]
    m["_silk"].default_value = 0.06
    m["cf_spark"] = V.emit("cf_spark", (1.0, 0.97, 0.90), 5.0)[0]
    # water that is not from here
    m["cf_tear"] = g(n("cf_tear", (0.560, 0.600, 0.600), 0.05), 0.04, 0.9)
    q = m["cf_tear"].node_tree.nodes["Principled BSDF"]
    q.inputs["Transmission Weight"].default_value, q.inputs["IOR"].default_value = 0.0, 1.33
    q.inputs["Emission Color"].default_value, q.inputs["Emission Strength"].default_value = (0.80, 0.90, 0.92, 1), 0.10
    m["cf_weep"] = g(n("cf_weep", (0.500, 0.560, 0.560), 0.03), 0.03, 1.0)
    q = m["cf_weep"].node_tree.nodes["Principled BSDF"]
    q.inputs["Alpha"].default_value = 0.46
    q.inputs["Emission Color"].default_value, q.inputs["Emission Strength"].default_value = (0.80, 0.90, 0.92, 1), 0.05
    for i, c in enumerate(((0.470, 0.265, 0.095), (0.360, 0.190, 0.062), (0.560, 0.335, 0.135))):
        m[f"cf_tape{i}"] = n(f"cf_tape{i}", c, 0.45, tuple(0.86 * q for q in c), 60, 0.15)
    m["cf_taped"] = n("cf_taped", (0.170, 0.085, 0.028), 0.6)
    m["cf_puddle"] = g(n("cf_puddle", (0.100, 0.100, 0.100), 0.08), 0.06, 0.7)
    # the room outside
    m["cf_plaster"], m["cf_tile"] = n("cf_plaster", (0.340, 0.300, 0.255), 0.95, (0.285, 0.250, 0.210), 1.5, 0.3), BZ.blocks("cf_tile", (0.230, 0.170, 0.125), (0.180, 0.130, 0.096), (0.070, 0.056, 0.046), 0.42, 0.42, 0.4, True)
    m["cf_table"] = U._wood("cf_table", (0.150, 0.095, 0.058), (0.085, 0.050, 0.030), "x", 3.0, 0.35)
    m["cf_sill"], w = V.emit("cf_sill", (1.0, 0.90, 0.74), 2.6)
    m["_sill"] = w.inputs["Emission Strength"]
    m["cf_moth"] = n("cf_moth", (0.026, 0.023, 0.028), 0.85)
    # people
    P = dict(cf_navy=(0.052, 0.062, 0.098), cf_navyd=(0.036, 0.043, 0.070), cf_cream=(0.560, 0.500, 0.400), cf_creamd=(0.470, 0.410, 0.320), cf_tan=(0.330, 0.225, 0.130), cf_tand=(0.250, 0.165, 0.092), cf_grey=(0.170, 0.165, 0.170), cf_greyd=(0.120, 0.116, 0.122),
             cf_jean=(0.100, 0.092, 0.088), cf_plum=(0.150, 0.105, 0.110))
    for k, c in P.items():
        m[k] = n(k, c, 0.95, tuple(0.82 * q for q in c), 170, 0.25)
    m["cf_boot"] = n("cf_boot", (0.085, 0.056, 0.038), 0.6, (0.060, 0.038, 0.026), 40, 0.2)
    return m


# ---------------------------------------------------------------- the chest
GLYPH = dict(D=0.060, O=0.064, N=0.062, T=0.056, P=0.056, E=0.054)


def _letters():
    """Where each letter of the lid stands, seen from above by somebody in front of it: (letter, x, y)."""
    out = []
    for i, w in enumerate(WORDS):
        L = [GLYPH[c] for c in w]
        x = -sum(L) / 2
        for c, a in zip(w, L):
            out.append((c, -(x + a / 2), -0.075 + 0.090 * i))
            x += a
    return out


class Chest:
    """set(M, lid=0 (radians it stands open), inside=False): in the room M is where its floor is; around the town M = IN and inside=True."""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("cf_chest")
        o = self.wall = []
        out = [(-CW - WALL, -0.030), (CW + WALL, -0.030), (CW + WALL, CH), (-CW - WALL, CH)]
        q = RI.plate("cf_front", out, WALL, m["cf_side"], [[(x, KEY.z + z) for x, z in keyhole()]], 0.0)
        q.parent, q.location = e, (0, CD + WALL / 2, 0)
        o.append(q)
        o.append(bx("cf_back", (0, -CD - WALL / 2, (CH - 0.030) / 2), (2 * CW + 2 * WALL, WALL, CH + 0.030), m["cf_side"], e, 0.0))
        for s in (-1, 1):
            o.append(bx("cf_end", (s * (CW + WALL / 2), 0, (CH - 0.030) / 2), (WALL, 2 * CD, CH + 0.030), m["cf_sidey"], e, 0.0))
        self.floor = bx("cf_floor", (0, 0, -0.0151), (2 * CW, 2 * CD, 0.030), m["cf_deck"], e, 0.0)
        o.append(self.floor)
        # joints between the boards of the walls
        J = [(tr((0, y, z)), (2 * CW, 0.0006, 0.0012)) for z in (0.105, 0.212, 0.318) for y in (-CD + 0.0002,)] + [(tr((s * (CW - 0.0002), 0, z)), (0.0006, 2 * CD, 0.0012)) for s in (-1, 1) for z in (0.105, 0.212, 0.318)]
        J += [(tr((x, CD - 0.0002, z)), (w, 0.0006, 0.0012)) for z in (0.105, 0.212, 0.318) for x, w in (((-CW - 0.028) / 2, CW - 0.028), ((CW + 0.028) / 2, CW - 0.028))]
        o.append(BZ.boxes("cf_joint", J, m["cf_cut"], e))
        # the lid: hinged at the back
        h = self.h = H.empty("cf_hinge", e, (0, -CD - WALL, CH))
        l_ = self.lid = []
        by = 2 * (CD + WALL)
        l_.append(bx("cf_top", (0, by / 2, 0.0111), (2 * (CW + WALL), by, 0.022), m["cf_lid"], h, 0.0))
        l_.append(BZ.boxes("cf_topj", [(tr((0, by / 2 + y, -0.0001)), (2 * CW, 0.0014, 0.0006)) for y in (-0.262, -0.175, -0.0875, 0.0, 0.0875, 0.175, 0.262)], m["cf_cut"], h))
        l_.append(BZ.boxes("cf_batten", [(tr((s * 0.315, by / 2, -0.007)), (0.045, 0.66, 0.0138)) for s in (-1, 1)], m["cf_side"], h))
        r = random.Random(5)
        nl = SA.BY_ball("cf_nl", 0.0021, m["cf_nail"], None, 14, 8)
        self.stars = RI.Swarm("cf_star", nl.data, 90, h)
        bpy.data.objects.remove(nl)
        L = [tr((s * 0.315 + dx, by / 2 + y, -0.0142)) for s in (-1, 1) for dx in (-0.012, 0.012) for y in np.linspace(-0.30, 0.30, 8)]
        while len(L) < 84:
            x, y = r.uniform(-0.43, 0.43), r.choice((-0.262, -0.175, -0.0875, 0.0, 0.0875, 0.175, 0.262)) + r.choice((-0.013, 0.013)) + r.uniform(-0.004, 0.004)
            if abs(abs(x) - 0.315) > 0.03 and not (abs(x) < 0.15 and -0.14 < y < 0.16):
                L.append(tr((x, by / 2 + y, 0.0)) @ Matrix.Scale(r.uniform(0.6, 1.15), 4))
        self.stars.set(L)
        self.words, self.outer = [], []
        for c, x, y in _letters():                              # cut through: light from below, a dark cut from above
            self.words.append(K_.text("cf_w", c, 0.102, m["cf_word"], (x, by / 2 + y, -0.0009), (0, 0, PI), h, 0.0002, str(FONT)))
            self.outer.append(K_.text("cf_wo", c, 0.102, m["cf_cut"], (x, by / 2 + y, 0.0225), (0, 0, PI), h, 0.0002, str(FONT)))
            if c in "DOP":                                      # a stencil needs its bridges
                l_.append(bx("cf_br", (x, by / 2 + y, -0.0013), (0.0050, 0.092, 0.0010), m["cf_lid"], h, 0.0)), l_.append(bx("cf_br", (x, by / 2 + y, 0.0228), (0.0050, 0.092, 0.0010), m["cf_lid"], h, 0.0))
        # outside: iron, a painted border, and its name
        fe = self.fe = []
        for s in (-1, 1):
            fe.append(bx("cf_band", (s * 0.315, CD + WALL + 0.0015, CH / 2 - 0.015), (0.040, 0.003, CH + 0.030), m["cf_iron"], e, 0.0)), fe.append(bx("cf_band", (s * 0.315, by / 2, 0.0235), (0.040, by, 0.003), m["cf_iron"], h, 0.0))
            fe.append(bx("cf_band", (s * 0.315, -CD - WALL - 0.0015, CH / 2 - 0.015), (0.040, 0.003, CH + 0.030), m["cf_iron"], e, 0.0))
            fe.append(E.tubes("cf_hg", [[(s * 0.315 - 0.03, 0, 0.0), (s * 0.315 + 0.03, 0, 0.0)]], 0.008, m["cf_iron"], h, 14))
        kp = [(x * 1.0, z) for x, z in ((-0.043, -0.088), (0.043, -0.088), (0.043, 0.030), (0.026, 0.047), (-0.026, 0.047), (-0.043, 0.030))]
        q = RI.plate("cf_plate", kp, 0.003, m["cf_iron"], [[(x, z) for x, z in keyhole(1.04)]], 0.0)
        q.parent, q.location = e, (0, CD + WALL + 0.0016, KEY.z)
        fe.append(q)
        y = CD + WALL + 0.0006
        bd = []
        for z in (0.012, 0.394):
            bd += [(tr((x, y, z)), (w, 0.0012, 0.0055)) for x, w in ((-0.392, 0.105), (0.0, 0.570), (0.392, 0.105))]
        for x in (-0.445, -0.342, -0.285, 0.285, 0.342, 0.445):
            bd.append((tr((x, y, 0.203)), (0.0055, 0.0012, 0.3875)))
        self.paint = [BZ.boxes("cf_bord", bd, m["cf_paint"], e)]
        dots = [[(0.265 * s - s * 0.030 * j, y, 0.340 - 0.024 * abs(j - 2) * 0.0) for q in (0,)] for s in (-1, 1) for j in range(3)]
        for d in dots:
            q = SA.BY_ball("cf_dot", 0.0066, m["cf_paint"], e, 18, 10)
            q.location, q.scale = d[0], (1, 0.15, 1)
            self.paint.append(q)
        self.name = [K_.text("cf_name", "HOPE", 0.150, m["cf_paint"], (0, CD + WALL + 0.0004, 0.098), (G2, 0, PI), e, 0.0006, str(FONT))]
        # behind the keyhole, for the town: the day itself
        self.day = bx("cf_day", (0, 0.90, 0.75), (3.0, 0.001, 2.6), m["cf_sun"], e, 0.0)
        self.inn = bx("cf_inn", (0, CD - 0.050, KEY.z - 0.02), (0.15, 0.001, 0.17), m["cf_sun"], e, 0.0)       # and for whoever stands outside: light in it
        for q in (self.day, self.inn):
            q.visible_shadow = q.visible_diffuse = q.visible_glossy = False
        # what throws the shadow round the pool of light: seen by nobody
        big = [(-3, -1), (3, -1), (3, 3.2), (-3, 3.2)]
        q = self.block = RI.plate("cf_block", big, 0.001, m["cf_cut"], [[(x, KEY.z + z) for x, z in keyhole()]], 0.0)
        q.parent, q.location = e, (0, CD + 0.001, 0)
        q.visible_camera = q.visible_diffuse = q.visible_glossy = q.visible_transmission = False
        self.mode = self.nm = None
        self.set()

    def set(self, M=None, lid=0.0, inside=False, name=True, day=True, glow=False):
        self.e.matrix_world = M if M is not None else FAR
        self.h.rotation_euler.x = lid
        if self.mode != inside:
            self.mode = inside
            for o in self.wall + self.lid + self.outer:        # the town gets its daylight through the wood, so that it has any
                o.visible_shadow = o.visible_diffuse = not inside
            show([self.block], inside), show(self.fe + self.paint, not inside), show(self.words + [self.stars.o, self.stars.one], inside)
        if self.nm != (name, day, inside, glow):
            self.nm = (name, day, inside, glow)
            show(self.name, name and not inside), show([self.day], day and inside), show([self.inn], glow and not inside)


FONT = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "Inter-Black.otf"


# ---------------------------------------------------------------- she
class Eye:
    """Her eye behind the keyhole, in the frame of the chest. set(M, lids 1 open, gaze=(to her left, up), wet 0..1, wide 0..1, back: how far away)"""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("cf_eye")
        self.ball = H.empty("cf_ball", e)
        q = SA.BY_ball("cf_white", ER, m["cf_eye"], self.ball, 72, 48)
        q.visible_shadow = False
        f = SA.BY_ball("cf_face", 0.150, m["cf_skin"], e, 56, 36)     # her face behind it
        f.location, f.scale, f.visible_shadow = (0.0, 0.150 - 0.004, -0.012), (1.25, 1.0, 1.35), False
        # two lights in it, so that it is alive
        self.sp = [SA.BY_ball("cf_gl", 0.0042, m["cf_spark"], e, 16, 10), SA.BY_ball("cf_gl", 0.0018, m["cf_spark"], e, 12, 8)]
        self.sp[0].location, self.sp[1].location = (0.0098, -ER * 0.955, 0.0112), (-0.0085, -ER * 0.975, -0.0070)
        for o in self.sp:
            o.scale = (1, 0.18, 1)
            o.visible_shadow = False
        self.lid = []
        for s in (1, -1):
            p = H.empty("cf_lid", e)
            R = ER * 1.045
            rows = []                                           # a quarter of a ball that turns about the corners of the eye
            for i in range(26):
                a = (i / 25) * (PI * 0.72)
                rows.append([(R * C(b), -R * S(b) * C(a), s * R * S(b) * S(a)) for b in np.linspace(0.0, PI, 41)])
            vs = [q for r in rows for q in r]
            fs = [(i * 41 + j, i * 41 + j + 1, (i + 1) * 41 + j + 1, (i + 1) * 41 + j) for i in range(25) for j in range(40)]
            o = E.solid("cf_lidm", vs, fs, m["cf_skin"], p)
            t_ = o.modifiers.new("t", "SOLIDIFY")
            t_.thickness, t_.offset = 0.0022, 1.0
            E.tubes("cf_lrim", [[(R * 1.012 * C(b), -R * 1.012 * S(b), 0.0) for b in np.linspace(0.05, PI - 0.05, 60)]], 0.0016, m["cf_rim"], p, 10)
            g = np.random.default_rng(6 + s)
            L = []
            for b in np.linspace(0.42, PI - 0.42, 40 if s > 0 else 34):
                b += g.normal(0, 0.012)
                q0 = V3((R * 1.03 * C(b), -R * 1.03 * S(b), 0.0005 * s))
                d = V3((0.55 * C(b), -0.9, 0.15 * s)).normalized()
                n_ = (0.0135 if s > 0 else 0.0042) * g.uniform(0.8, 1.15)
                L.append([tuple(q0 + d * n_ * u + V3((0, 0, s * n_ * 0.75 * u ** 1.8))) for u in (0, 0.3, 0.6, 0.85, 1.0)])
            E.tubes("cf_lsh", L, 0.00042 if s > 0 else 0.00026, m["cf_lash"], p, 6)
            self.lid.append(p)
        me = drop_mesh()
        me.materials.append(m["cf_weep"])
        self.tear = bpy.data.objects.new("cf_tr", me)
        bpy.context.scene.collection.objects.link(self.tear)
        self.tear.parent, self.tear.visible_shadow = e, False
        self.trs = SA.BY_ball("cf_trs", 0.0011, m["cf_spark"], e, 12, 8)
        self.trs.visible_shadow = False
        w = self.wet = E.tubes("cf_wet", [[(ER * 1.035 * C(b), -ER * 1.035 * S(b), 0.0) for b in np.linspace(0.45, PI - 0.45, 50)]], 0.0021, m["cf_tear"], e, 10)
        w.visible_shadow = False
        self.set()

    def set(self, M=None, lids=1.0, gaze=(0.0, 0.0), wet=0.0, wide=0.0, back=0.0, glow=0.55, tear=None, sad=0.0):
        self.e.matrix_world = M @ tr(EYE + V3((0, back, 0))) if M is not None else FAR
        if M is None:
            return
        self.ball.rotation_euler = (0.42 * gaze[1], 0, 0.42 * gaze[0])
        up, dn = 0.64 * lids - 0.03 - 0.16 * sad, 0.42 * min(1.0, 0.35 + 0.65 * lids) - 0.05 + 0.02 * wide
        up += 0.13 * wide
        self.lid[0].rotation_euler.x, self.lid[1].rotation_euler.x = -up, dn
        self.m["_wide"].default_value = 0.150 + 0.050 * wide
        self.m["_iris"].default_value = glow
        for o in self.sp:
            o.scale = (1, 0.18, 1) if lids > 0.45 else (0, 0, 0)
        self.wet.rotation_euler.x, self.wet.scale = dn - 0.03, (1, 1, 1) if wet > 0 else (0, 0, 0)
        if tear is None:
            self.tear.scale = self.trs.scale = (0, 0, 0)
        else:                                                   # it gathers in the middle of the lower lid
            a = dn + 0.05
            L_ = 0.0165 * tear
            self.tear.location = (0.004, -ER * 1.07 * C(a) - 0.18 * L_, -ER * 1.05 * S(a) - 0.40 * L_)
            self.tear.scale = (L_, L_, L_)
            self.trs.location = (0.004 + 0.10 * L_, -ER * 1.07 * C(a) - 0.44 * L_, -ER * 1.05 * S(a) - 0.52 * L_)
            self.trs.scale = (min(1.0, tear),) * 3


class Giant:
    """One of her hands with an emerald sleeve, life-size in its own frame. set(M, curls, thumb)"""

    def __init__(self, m, name, s):
        self.h = B.Hand(name, m["cf_skin"], m["cf_naili"], s=s, long=1.06, thin=0.90, arm=0.10)
        rows = []
        n = 72
        for j in range(120):
            u = j / 119 * 6.0
            r = 0.040 + 0.040 * min(u, 1.5) ** 0.8 + 0.010 * math.exp(-u * 30)
            f = 0.0022 + 0.009 * min(u, 2.6)
            rows.append([((r + f * S(7 * a + 1.3 * u) + 0.5 * f * S(12 * a - 2.1 * u + 1)) * C(a), 0.84 * (r + f * S(7 * a + 1.3 * u) + 0.5 * f * S(12 * a - 2.1 * u + 1)) * S(a), 0.010 - 0.46 * u) for a in [2 * PI * i / n for i in range(n)]])
        self.h.nob.hide_render = self.h.nob.hide_viewport = True
        e = self.sl = H.empty(name + "_sl")
        o = D.loft(name + "_silk", rows, m["cf_silk"], e, cap=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.0016
        E.tubes(name + "_hem", [rows[0] + rows[0][:1]], 0.0021, m["cf_paint"], e, 8)
        self.set()

    def set(self, M=None, curls=(0.12, 0.14, 0.18, 0.24), thumb=0.12, sleeve=None):
        if M is None:
            self.h.place(None)
            self.sl.matrix_world = FAR
            return
        self.h.set(curls, thumb)
        self.h.place(M)
        self.sl.matrix_world = sleeve or M


# ---------------------------------------------------------------- the town
def house_(m, par, at, turn, w, d, h, ridge, wall, roof, seed=1, flat=False):
    """A house folded from card: ink windows, a roof of paper strips. It looks to -Y."""
    e = H.empty("cf_hs", par)
    e.matrix_local = tr((*at, 0)) @ rot(turn, 4, "Z")
    r = random.Random(seed)
    y0 = -d / 2
    if flat:
        bx("cf_hw", (0, 0, h / 2), (w, d, h), m[wall], e, 0.0)
        P = [(tr((0, s * (d / 2 - 0.10), h + 0.22)), (w, 0.20, 0.44)) for s in (-1, 1)] + [(tr((s * (w / 2 - 0.10), 0, h + 0.221)), (0.20, d - 0.40, 0.44)) for s in (-1, 1)]
        BZ.boxes("cf_hp", P, m[wall], e)
    else:
        V_ = [(x, y, z) for y in (-d / 2, d / 2) for x, z in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (0, ridge), (-w / 2, h))]
        E.solid("cf_hw", V_, [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9), (0, 1, 6, 5), (1, 2, 7, 6), (4, 0, 5, 9)], m[wall], e, False)
        a = math.atan2(ridge - h, w / 2)
        L = math.hypot(w / 2, ridge - h) + 0.35
        n = 7
        T_ = []
        for s in (-1, 1):                                       # strips, each over the one below it
            for i in range(n):
                q = (i + 0.5) / n * L
                c = V3((s * q * C(a), 0, ridge + 0.07 - q * S(a)))
                T_.append((tr(c) @ rot(s * (a - 0.045), 4, "Y"), (L / n * 1.32, d + 0.55 + 0.03 * (i % 2), 0.035)))
        T_.append((tr((0, 0, ridge + 0.10)), (0.30, d + 0.62, 0.07)))
        BZ.boxes("cf_hr", T_, m[roof], e)
        if seed % 3:
            cx = (0.24 if seed % 2 else -0.24) * w
            bx("cf_hc", (cx, 0.18 * d, ridge + 0.1), (0.62, 0.62, 1.7), m[wall], e, 0.0), bx("cf_hc", (cx, 0.18 * d, ridge + 0.98), (0.78, 0.78, 0.14), m["cf_ink"], e, 0.0)
    # windows: ink round light
    W_, L_, F_ = [], [], []
    rows = 2 if h > 4.4 else 1
    for side, (M, wide) in enumerate(((tr((0, y0, 0)), w), (rot(PI, 4, "Z") @ tr((0, y0, 0)), w), (rot(-G2, 4, "Z") @ tr((0, -w / 2, 0)), d), (rot(G2, 4, "Z") @ tr((0, -w / 2, 0)), d))):
        k = max(1, int((wide - 0.8) / 1.9))
        for z in ([1.45, 4.15] if rows == 2 else [1.55]):
            for i in range(k):
                x = (i - (k - 1) / 2) * (wide - 0.6) / k
                if side == 0 and z < 2 and abs(x) < 0.85:
                    continue
                c = M @ tr((x, -0.012, z))
                W_.append((c, (1.02, 0.03, 1.32)))
                (L_ if r.random() < 0.75 else F_).append((c @ tr((0, -0.012, 0)), (0.86, 0.03, 1.16)))
                W_ += [(c @ tr((0, -0.022, 0)), (0.05, 0.03, 1.16)), (c @ tr((0, -0.0225, 0.1)), (0.86, 0.03, 0.05))]
    W_ += [(tr((0, y0 - 0.012, 1.10)), (1.20, 0.03, 2.20)), (tr((0.34, y0 - 0.045, 1.05)), (0.08, 0.05, 0.08))]
    F_.append((tr((0, y0 - 0.024, 1.06)), (1.02, 0.03, 2.10)))
    BZ.boxes("cf_wi", W_, m["cf_ink"], e), BZ.boxes("cf_wl", L_, m["cf_win"], e) if L_ else None
    BZ.boxes("cf_wd", F_, m["cf_r1" if wall != "cf_p2" else "cf_p0"], e)
    return e


def tree_mesh(seed=1, h=4.6):
    """A tree of folded paper on a match: three pleated cones."""
    r = random.Random(seed)
    vs, fs, mi = [], [], []
    n = 22
    for j, (z0, z1, w) in enumerate(((0.24, 0.62, 0.27), (0.44, 0.82, 0.215), (0.63, 1.0, 0.155))):
        b = len(vs)
        o = r.uniform(0, 1)
        vs.append((0, 0, z1 * h))
        for i in range(2 * n):
            a = PI * i / n + o
            q = w * h * (1.0 if i % 2 else 0.80)
            vs.append((q * C(a), q * S(a), z0 * h + (0.0 if i % 2 else 0.02 * h)))
        fs += [(b, b + 1 + i, b + 1 + (i + 1) % (2 * n)) for i in range(2 * n)]
        mi += [0] * (2 * n)
    b = len(vs)
    t = 0.017 * h
    vs += [(x, y, z) for z in (0, 0.6 * h) for x, y in ((-t, -t), (t, -t), (t, t), (-t, t))]
    fs += [(b + i, b + (i + 1) % 4, b + 4 + (i + 1) % 4, b + 4 + i) for i in range(4)]
    mi += [1] * 4
    me = bpy.data.meshes.new("cf_tree")
    me.from_pydata(vs, [], fs)
    return me, mi


HOUSES = (  # x, y, turn, w, d, h, ridge, wall, roof
    (-9.2, -18.5, G2, 7.0, 6.2, 5.6, 8.6, 0, 0), (-9.0, -27.5, G2, 6.6, 6.0, 3.6, 6.4, 1, 1), (-9.4, 7.0, G2, 7.2, 6.4, 5.4, 8.4, 1, 0), (9.6, -19.0, -G2, 7.4, 6.4, 5.4, 8.2, 1, 1), (9.2, -28.0, -G2, 6.6, 6.0, 5.6, 8.8, 0, 2),
    (9.8, 1.2, -G2, 6.8, 6.4, 5.6, 8.7, 0, 0), (-20.5, -12.5, 0.10, 7.0, 6.0, 5.4, 8.2, 2, 0), (-20.0, -23.5, -0.06, 6.4, 6.0, 3.8, 6.6, 0, 1), (-30.5, -18.0, 0.2, 7.2, 6.2, 5.6, 8.8, 1, 0), (20.8, -14.0, 0.05, 7.0, 6.2, 5.6, 8.6, 2, 0),
    (21.2, -25.0, -0.1, 6.8, 6.0, 3.6, 6.4, 1, 2), (31.5, -19.0, -0.15, 7.2, 6.2, 5.4, 8.4, 0, 0), (-24.0, 3.0, G2 + 0.1, 7.0, 6.2, 5.4, 8.3, 0, 1), (-34.5, -4.0, G2, 7.0, 6.2, 5.6, 8.6, 2, 0), (22.5, -1.0, -G2, 7.0, 6.2, 5.4, 8.2, 0, 1),
    (33.0, -5.0, -G2 + 0.1, 7.2, 6.4, 5.6, 8.8, 1, 0), (-22.0, 14.5, G2, 6.8, 6.0, 5.4, 8.4, 1, 2), (-21.5, 26.0, G2 - 0.05, 6.8, 6.0, 3.8, 6.6, 0, 0), (22.0, 11.0, -G2, 7.0, 6.2, 5.6, 8.6, 2, 0), (21.8, 22.5, -G2, 6.8, 6.0, 5.4, 8.2, 1, 1),
    (-33.5, 9.5, G2, 7.2, 6.2, 5.4, 8.4, 0, 0), (-34.0, 21.5, G2, 7.0, 6.2, 5.6, 8.7, 2, 1), (34.0, 7.5, -G2, 7.2, 6.2, 5.4, 8.4, 1, 0), (33.5, 19.5, -G2, 7.0, 6.2, 5.6, 8.6, 0, 2), (-31.0, -29.0, 0.0, 7.0, 6.0, 5.4, 8.3, 1, 0), (32.0, -30.0, 0.0, 7.0, 6.0, 5.6, 8.5, 2, 1),
)


class Town:
    """set(on)"""

    def __init__(self, m):
        e = self.e = H.empty("cf_town")
        r = random.Random(4)
        # the lane, the crossing, the field
        q = SN.flat_("cf_ln", -3.6, 3.6, -34.9, 6.9, 0.030, m["cf_lane"], e)
        SN.flat_("cf_ln", -40, -3.6, -8.4 + 0.0, -4.6, 0.028, m["cf_lane"], e), SN.flat_("cf_ln", 3.6, 40, -6.9 + 0.6, -4.2, 0.028, m["cf_lane"], e)
        BZ.boxes("cf_kb", [(tr((s * 3.75, y, 0.05)), (0.30, L, 0.13)) for s, y, L in ((-1, -21.8, 26.0), (-1, 1.3, 11.4), (1, -20.6, 28.4), (1, 1.4, 11.0))], m["cf_p2"], e)
        BZ.boxes("cf_dash", [(tr((0, y, 0.034)), (0.16, 1.3, 0.006)) for y in np.arange(-33, 6, 3.0)], m["cf_line"], e)
        x0, y0 = FIELD
        SN.flat_("cf_fd", x0 - FW / 2, x0 + FW / 2, y0 - FD / 2, y0 + FD / 2, 0.026, m["cf_turf"], e)
        w = 0.14
        L = [(tr((x0, y0 + s * FD / 2, 0.031)), (FW, w, 0.006)) for s in (-1, 1)] + [(tr((x0 + s * FW / 2, y0, 0.031)), (w, FD, 0.006)) for s in (-1, 1)]
        self.yard = BZ.boxes("cf_yd", L, m["cf_line"], e)
        self.lines = BZ.boxes("cf_yl", [(tr((x0, y0 + y, 0.0305)), (FW - 0.3, w * 0.8, 0.005)) for y in np.linspace(-FD / 2 + 3, FD / 2 - 3, 8)], m["cf_line"], e)
        for s in (-1, 1):                                       # goal posts of matches
            y = y0 + s * (FD / 2 + 0.25)
            BZ.boxes("cf_gp", [(tr((x0, y, 1.0)), (0.22, 0.22, 2.0)), (tr((x0 - 1.9, y, 3.6)), (0.18, 0.18, 3.4)), (tr((x0 + 1.9, y, 3.6)), (0.18, 0.18, 3.4))], m["cf_match"], e), bx("cf_gq", (x0, y, 2.0), (3.98, 0.20, 0.20), m["cf_matchx"], e, 0.0)
            for q in (-1.9, 1.9):                               # red heads they are not: burnt ones
                SA.BY_ball("cf_gh", 0.17, m["cf_ink"], e, 14, 10).location = (x0 + q, y, 5.36)
        # houses
        self.hs = [house_(m, e, (x, y), a, w_, d, h, rd, f"cf_p{p}", f"cf_r{q}", seed=i + 2) for i, (x, y, a, w_, d, h, rd, p, q) in enumerate(HOUSES)]
        self.mine = house_(m, e, MINE, -G2, 7.0, 6.4, ROOF - 0.44 + 0.44, 0, "cf_p0", "cf_r0", seed=3, flat=True)
        M = tr((MINE[0] - 3.55, MINE[1] - 1.9, 0))              # the ladder
        L = [[(0.02 - 0.5 * (1 - u), s * 0.24, 7.3 * u) for u in (0, 1)] for s in (-1, 1)] + [[(0.02 - 0.5 * (1 - z / 7.3), -0.24, z), (0.02 - 0.5 * (1 - z / 7.3), 0.24, z)] for z in np.arange(0.35, 7.2, 0.36)]
        q = E.tubes("cf_ld", L, 0.032, m["cf_matchx"], e, 8)
        q.matrix_local = M
        # trees
        self.tr = []
        ms = []
        for s in (1, 2, 3):
            me, mi = tree_mesh(s)
            me.materials.append(m["cf_tree" if s != 2 else "cf_tree1"]), me.materials.append(m["cf_match"])
            me.polygons.foreach_set("material_index", mi)
            ms.append(me)
        spots = [(-5.2, -23.2, 1.0), (5.3, -23.6, 0.92), (-5.4, -13.0, 1.05), (5.2, 4.8, 0.95), (-5.3, 1.6, 0.9), (-14.6, 8.4, 1.25), (-15.2, 14.0, 1.05), (-14.4, 20.0, 1.2), (-15.0, 26.4, 1.1), (-14.6, 32.0, 1.2), (14.8, 9.4, 1.2), (14.4, 15.6, 1.05), (15.2, 21.4, 1.25), (14.6, 27.4, 1.1), (15.0, 32.4, 1.0),
                 (-14.8, -21.0, 1.2), (15.0, -20.0, 1.15), (15.4, -31.0, 1.2), (-15.4, -31.2, 1.2), (-27.0, -9.0, 1.3), (27.0, -11.0, 1.2), (28, 2, 1.3), (-28.5, 8, 1.2), (-28, 18, 1.3), (28, 15, 1.2), (-39, -14, 1.3), (39.5, -12, 1.3), (40, 14, 1.3), (-40, 16, 1.25), (-40, 28, 1.3), (40, 28, 1.3), (27.5, 30, 1.25), (-28, 31, 1.25)]
        for i, (x, y, k) in enumerate(spots):
            self.tr.append(MC.put("cf_tr", ms[i % 3], tr((x, y, 0)) @ rot(r.uniform(0, 6), 4, "Z") @ Matrix.Scale(k, 4), e))
        # the clock tower: it goes all the way up
        t = self.tw = H.empty("cf_tower", e)
        t.matrix_local = tr((*TOWER, 0))
        bx("cf_t0", (0, 0, 17.5), (4.6, 4.6, 35.0), m["cf_p1"], t, 0.0)
        BZ.boxes("cf_t1", [(tr((sx * 2.3, sy * 2.3, 17.5)), (0.34, 0.34, 35.0)) for sx in (-1, 1) for sy in (-1, 1)], m["cf_match"], t)
        BZ.boxes("cf_t2", [(tr((0, 0, z)), (4.98, 4.98, 0.30)) for z in (0.15, 9.0, 18.0, 27.0, 35.0)], m["cf_p2"], t)
        BZ.boxes("cf_t3", [(tr((0, 0, 35.9)), (3.6, 3.6, 1.8)), (tr((0, 0, 38.4)), (2.6, 2.6, 3.4))], m["cf_p0"], t)
        bx("cf_dk", (0, 0, DECK - 0.09), (3.7, 3.7, 0.18), m["cf_matchx"], t, 0.0)
        R = [[(-1.75, -1.75, z), (1.75, -1.75, z), (1.75, 1.75, z), (-1.75, 1.75, z), (-1.75, -1.75, z)] for z in (DECK + 0.34, DECK + 0.62)] + [[(x, y, DECK), (x, y, DECK + 0.64)] for x in (-1.75, 0, 1.75) for y in (-1.75, 0, 1.75) if x or y]
        E.tubes("cf_rl", R, 0.034, m["cf_match"], t, 8)
        for a in (0, G2, PI, -G2):
            f = H.empty("cf_cl", t)
            f.matrix_local = rot(a, 4, "Z") @ tr((0, -2.32, 31.2)) @ rot(G2, 4, "X")
            K_.disc("cf_cf", 1.75, m["cf_p0"], f, 0.0, 0.06, 56), BZ.boxes("cf_ch", [(rot(2 * PI * i / 12, 4, "Z") @ tr((0, 1.48, 0.075)), (0.10, 0.30, 0.02)) for i in range(12)] + [(rot(-0.6, 4, "Z") @ tr((0, 0.45, 0.080)), (0.15, 1.0, 0.02)), (rot(2.1, 4, "Z") @ tr((0, 0.62, 0.090)), (0.11, 1.40, 0.02))], m["cf_ink"], f)
            for z in (13.5, 22.5):
                BZ.boxes("cf_tw", [(rot(a, 4, "Z") @ tr((0, -2.312, z)), (0.9, 0.04, 2.0))], m["cf_ink"], t), BZ.boxes("cf_tl", [(rot(a, 4, "Z") @ tr((0, -2.33, z)), (0.72, 0.04, 1.8))], m["cf_win"], t)
        # street lamps: matches with a paper shade
        self.lp = []
        for x, y in ((-4.3, -20.0), (4.3, -13.5), (-4.3, -1.8), (4.3, -27.0)):
            BZ.boxes("cf_sl", [(tr((x, y, 1.75)), (0.11, 0.11, 3.5))], m["cf_match"], e)
            lathe("cf_sh", [(0.05, 3.72), (0.34, 3.42), (0.33, 3.40), (0.04, 3.68)], m["cf_p0"], e, (x, y, 0), 28, False)
            q = SA.BY_ball("cf_sb", 0.11, m["cf_lamp"], e, 16, 12)
            q.location, q.visible_shadow = (x, y, 3.42), False
            self.lp.append((x, y, 3.3))
        self.on = True
        self.set(False)

    def set(self, on=True):
        if on != self.on:
            self.on = on
            self.e.location.z = 0 if on else -400


# ---------------------------------------------------------------- lanterns
DOT = {"A": "01110 10001 10001 11111 10001 10001 10001", "E": "11111 10000 10000 11110 10000 10000 11111", "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
       "O": "01110 10001 10001 10001 10001 10001 01110", "R": "11110 10001 10001 11110 10100 10010 10001", "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
       "U": "10001 10001 10001 10001 10001 10001 01110", "Y": "10001 10001 01010 00100 00100 00100 00100"}


def spots(words, dx=0.98, dy=1.02):
    """Where the lanterns stand for these words, for somebody who looks down from the keyhole, in the order in which they are put down."""
    out = []
    for i, w in enumerate(words):
        n = len(w) * 6 - 1
        for j, c in enumerate(w):
            for a, row in enumerate(DOT[c].split()):
                for b_, q in enumerate(row):
                    if q == "1":
                        u, v = j * 6 + b_ - (n - 1) / 2, i * 8.4 + a - (len(words) * 8.4 - 2.4) / 2
                        out.append((j * 100 + b_ + i * 1000, (FIELD[0] - u * dx, FIELD[1] + v * dy)))
    out.sort(key=lambda q: q[0])
    return [p for _, p in out]


def lantern_mesh(m):
    """A paper lantern, 0.5 m high: light in an ink frame."""
    vs, fs, mi = [], [], []

    def box(c, s, k):
        b = len(vs)
        vs.extend([(c[0] + i * s[0] / 2, c[1] + j * s[1] / 2, c[2] + l_ * s[2] / 2) for i in (-1, 1) for j in (-1, 1) for l_ in (-1, 1)])
        fs.extend([tuple(b + q for q in f) for f in ((0, 1, 3, 2), (2, 3, 7, 6), (6, 7, 5, 4), (4, 5, 1, 0), (2, 6, 4, 0), (7, 3, 1, 5))])
        mi.extend([k] * 6)
    box((0, 0, 0.25), (0.36, 0.36, 0.40), 0)
    for x in (-1, 1):
        for y in (-1, 1):
            box((x * 0.19, y * 0.19, 0.25), (0.035, 0.035, 0.50), 1)
    for z in (0.03, 0.47):
        for s in (-1, 1):
            box((0, s * 0.19, z), (0.38, 0.034, 0.034), 1), box((s * 0.19, 0, z), (0.034, 0.38, 0.034), 1)
    me = bpy.data.meshes.new("cf_lnt")
    me.from_pydata(vs, [], fs)
    me.materials.append(m["cf_lamp"]), me.materials.append(m["cf_ink"])
    me.polygons.foreach_set("material_index", mi)
    return me


class Lamps:
    """set(words, k=1): the lanterns on the field, the first k of them (0..1). put(matrices): anywhere."""

    def __init__(self, m):
        self.sw = RI.Swarm("cf_lan", lantern_mesh(m), 220)
        self.sw.one.visible_shadow = False
        self.set()

    def set(self, words=None, k=1.0, extra=()):
        P = spots(words) if words else []
        P = P[:int(round(len(P) * k))]
        self.sw.set([tr((x, y, 0.03)) @ rot(0.7 * S(5 * x + 3 * y), 4, "Z") for x, y in P] + list(extra))
        return P


def mirror_(m, name="cf_mi"):
    """An oval mirror in a wooden frame, 0.96 x 1.36, lying: its face looks along +Z, its foot is at -Y."""
    e = H.empty(name)
    n = 72
    P = lambda k, z: [(0.48 * k * C(a), 0.68 * k * S(a), z) for a in [2 * PI * i / n for i in range(n)]]    # noqa: E731
    E.solid(name + "g", P(0.93, 0.012), [tuple(range(n))], m["cf_glass"], e, False)
    D.loft(name + "f", [P(0.92, 0.010), P(0.925, 0.026), P(0.96, 0.034), P(1.0, 0.026), P(1.0, -0.010), P(0.92, -0.012)], m["cf_matchx"], e, cap=False)
    E.solid(name + "b", P(0.99, -0.011), [tuple(range(n))[::-1]], m["cf_p2"], e, False)
    e.matrix_world = FAR
    return e


class Tape:
    """Three strips of paper tape over the keyhole, from outside, in the frame of the chest. set(M, k 0..3)"""

    def __init__(self, m):
        self.s = []
        for i, (z, a) in enumerate(((0.016, 0.17), (-0.024, -0.13), (-0.062, 0.08))):
            r = random.Random(40 + i)
            n = 34                                              # torn off at both ends, a little creased
            up = [(-0.13 + 0.26 * j / n, 0.029 + r.uniform(-0.0008, 0.0008)) for j in range(n + 1)]
            en = lambda s: [(s * (0.13 + r.uniform(-0.004, 0.006)), (0.029 - 0.058 * j / 9)) for j in range(1, 9)]    # noqa: E731
            P = up + en(1) + [(x, -y) for x, y in reversed(up)] + [(x, y) for x, y in reversed(en(-1))]
            o = RI.plate("cf_tp", P, 0.0006, m[f"cf_tape{i}"])
            q = [bx("cf_tpe", (0, -0.0007, s * 0.0283), (0.256, 0.0004, 0.0018), m["cf_taped"], o, 0.0) for s in (-1, 1)]
            for x in (-0.034, 0.012, 0.047):
                q.append(bx("cf_tpe", (x + 0.004 * i, -0.0007, 0.0), (0.0011, 0.0004, 0.050), m["cf_taped"], o, 0.0, (0, 0.10 * (i - 1), 0)))
            self.s.append((o, z, a))
        self.set()

    def set(self, M=None, k=3.0):
        for i, (o, z, a) in enumerate(self.s):
            q = max(0.0, min(1.0, k - i))
            o.matrix_world = M @ tr((0.30 * (1 - ease(q, 0, 1)), CD + WALL + 0.006 + 0.0008 * i, KEY.z + z)) @ rot(a, 4, "Y") if M is not None and q > 0 else FAR


# ---------------------------------------------------------------- her tears, down here
def drop_mesh():
    """A tear, 1 long, point up."""
    pr = [(0.0001, 0.5), (0.05, 0.34), (0.13, 0.12), (0.21, -0.10), (0.24, -0.26), (0.19, -0.41), (0.10, -0.48), (0.0001, -0.5)]
    n, vs, fs = 18, [], []
    P = MU.MI.round6(pr, 3)
    for r_, z in P:
        vs += [(r_ * C(2 * PI * i / n), r_ * S(2 * PI * i / n), z) for i in range(n)]
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n)]
    me = bpy.data.meshes.new("cf_drop")
    me.from_pydata(vs, [], fs)
    me.polygons.foreach_set("use_smooth", np.ones(len(fs), bool))
    return me


class Tears:
    """Rain that somebody weeps: few, large, slow. set(t, k, box=(x0, x1, y0, y1), z1)"""

    def __init__(self, m, n=150):
        me = drop_mesh()
        me.materials.append(m["cf_tear"])
        self.n, self.f = n, RI.Swarm("cf_td", me, n)
        self.f.one.visible_shadow = False
        ri = K_.disc("cf_ri", 1.0, m["cf_puddle"], None, 0.0, 0.01, 40)
        self.p = RI.Swarm("cf_tp", ri.data, n)
        c = SA.BY_ball("cf_cr", 0.12, m["cf_tear"], None, 10, 8)
        self.c = RI.Swarm("cf_tc", c.data, 6 * n)
        for o in (ri, c):
            bpy.data.objects.remove(o)
        for o in (self.p.one, self.c.one):
            o.visible_shadow = False
        self.u = np.random.default_rng(8).random((n, 5))

    def set(self, t=0.0, k=0.0, box=(-10, 10, -10, 10), z1=26.0, v=15.0, size=0.55, keep=None):
        if k <= 0:
            self.f.set(), self.p.set(), self.c.set()
            return
        A_, B_, C_ = [], [], []
        T_ = z1 / v + 0.55
        for i in range(self.n):
            a, b, c, d, w = self.u[i]
            if w > k:
                continue
            q = (t / T_ + c) % 1.0 * T_
            rn = random.Random(i * 997 + int(t / T_ + c))
            x, y = box[0] + (box[1] - box[0]) * rn.random(), box[2] + (box[3] - box[2]) * rn.random()
            if keep and not keep(x, y):
                continue
            s = size * (0.7 + 0.6 * d)
            z = z1 - v * q
            if z > 0:
                A_.append(tr((x, y, z + s * 0.5)) @ Matrix.Scale(s, 4))
            else:                                               # it has arrived
                h = (q - z1 / v) / 0.55
                B_.append(tr((x, y, 0.040)) @ Matrix.Scale(s * (0.35 + 1.0 * h ** 0.6) * (1 - max(0, h - 0.7) / 0.3), 4))
                for j in range(6):
                    g_ = 2 * PI * j / 6 + 5 * a
                    C_.append(tr((x + C(g_) * s * 1.5 * h, y + S(g_) * s * 1.5 * h, max(0.04, s * (4.4 * h - 5.2 * h * h)))) @ Matrix.Scale(s * 0.8 * (1 - h), 4))
        self.f.set(A_), self.p.set(B_), self.c.set(C_)


# ---------------------------------------------------------------- outside
class Outside:
    """The room in which the chest stands on a table: a window to the left (-X), a wall behind (-Y) and one in front. set(on, day 0..1)"""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("cf_outside", None, tuple(OUT))
        SN.flat_("cf_of", -3.0, 3.0, -2.2, 3.2, 0.0, m["cf_tile"], e)
        SN.wallx("cf_ow", -3.0, 3.0, -2.2, 0, 3.0, m["cf_plaster"], e), SN.wallx("cf_ow", -3.0, 3.0, 3.2, 0, 3.0, m["cf_plaster"], e), SN.wally("cf_ow", -2.2, 3.2, 3.0, 0, 3.0, m["cf_plaster"], e)
        SN.wally("cf_ow", -2.2, 3.2, -3.0, 0, 3.0, m["cf_plaster"], e, ((-0.75, 0.75, 0.95, 2.45),))
        SN.flat_("cf_oc", -3.0, 3.0, -2.2, 3.2, 3.0, m["cf_plaster"], e)
        BZ.boxes("cf_ob", [(tr((x, 0.5, 2.90)), (0.20, 5.4, 0.20)) for x in (-2.0, -0.7, 0.7, 2.0)], m["cf_table"], e)
        self.pane = bx("cf_sky", (-3.35, 0, 1.70), (0.02, 1.9, 1.9), m["cf_sill"], e, 0.0)
        BZ.boxes("cf_wf", [(tr((-3.02, y, 1.70)), (0.10, 0.07, 1.60)) for y in (-0.785, 0.785)] + [(tr((-3.02, 0, z)), (0.10, 1.64, 0.07)) for z in (0.915, 2.485)] + [(tr((-3.02, 0, 1.70)), (0.05, 0.035, 1.50)), (tr((-3.02, 0, 1.95)), (0.05, 1.50, 0.035))], m["cf_table"], e)
        BZ.boxes("cf_wsh", [(tr((-2.76, s * 1.18, 1.70)) @ rot(s * 0.12, 4, "Z"), (0.04, 0.74, 1.52)) for s in (-1, 1)], m["cf_table"], e)
        # the table
        bx("cf_tt", (0, 0.0, TOPZ - 0.0305 - 0.030), (1.50, 1.02, 0.060), m["cf_table"], e, 0.004)
        BZ.boxes("cf_tl", [(tr((sx * 0.66, sy * 0.42, (TOPZ - 0.09) / 2)), (0.075, 0.075, TOPZ - 0.09)) for sx in (-1, 1) for sy in (-1, 1)] + [(tr((0, s * 0.42, 0.14)), (1.26, 0.05, 0.05)) for s in (-1, 1)], m["cf_table"], e)
        # a candle, and the roll of tape
        self.cd = lathe("cf_cn", [(0.0001, 0.0), (0.052, 0.0), (0.055, 0.010), (0.020, 0.014), (0.0185, 0.090), (0.012, 0.094), (0.0001, 0.092)], m["cf_cream"], e, (0, 0, 0), 32, False)
        self.cd.location = (0.62, 0.36, TOPZ - 0.030)
        self.fl = SA.BY_ball("cf_fl", 0.009, m["cf_lamp"], e, 16, 14)
        self.fl.location, self.fl.scale, self.fl.visible_shadow = (0.62, 0.36, TOPZ + 0.088), (0.8, 0.8, 2.2), False
        self.on = True
        self.set(False)

    AT = tr(OUT + V3((0, 0, TOPZ)))                             # where the chest stands

    def set(self, on=True, day=1.0, candle=False):
        if on != self.on:
            self.on = on
            self.e.location.z = 0 if on else -500
        self.m["_sill"].default_value = 0.02 + 2.6 * day
        s = 1.0 if candle else 0.0
        self.cd.scale, self.fl.scale = (s, s, s), (0.8 * s, 0.8 * s, 2.2 * s)


class Moths:
    """Everything bad: moths of black paper. set(list of (place, size, turn, beat)) or stream(t, a, b, k): out of the chest and through the window."""

    def __init__(self, m, n=900):
        self.sw = []
        for j in range(4):                                      # four beats of the wings
            a = (-0.55, 0.05, 0.65, 1.15)[j]
            out = [(0.0, 0.30), (0.42, 0.62), (0.78, 0.50), (0.72, 0.12), (0.46, -0.06), (0.52, -0.40), (0.24, -0.52), (0.0, -0.24)]
            vs, fs = [], []
            for s in (-1, 1):
                b = len(vs)
                vs += [(s * x * C(a), y, x * S(a)) for x, y in out]
                fs.append(tuple(range(b, b + len(out))))
            b = len(vs)
            vs += [(0.045 * C(q), y, 0.045 * S(q)) for y in (-0.42, 0.36) for q in (0, 2.1, 4.2)]
            fs += [(b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4), (b + 2, b, b + 3, b + 5)]
            me = bpy.data.meshes.new("cf_moth")
            me.from_pydata(vs, [], fs)
            me.materials.append(m["cf_moth"])
            self.sw.append(RI.Swarm(f"cf_mo{j}", me, n // 4))
        g = np.random.default_rng(12)
        self.u, self.w, self.n = g.random((n, 6)), g.normal(size=(n, 3)), n
        self.set()

    def set(self, L=()):
        q = [[], [], [], []]
        for i, (M, beat) in enumerate(L):
            q[int(beat) % 4].append(M)
        for s, a in zip(self.sw, q):
            s.set(a)

    def stream(self, t, path, k=1.0, every=1.5, wide=0.12, size=0.045, end=1.0):
        """t: seconds since the first one; path(u) -> place; k: how many of them."""
        L = []
        for i in range(int(self.n * k)):
            a, b, c, d, e_, f = self.u[i]
            q = t - 1.9 * a
            if q < 0:
                continue
            u = q / (every * (0.7 + 0.6 * b))
            if u >= end:
                continue
            p, p2 = V3(path(u)), V3(path(min(1.0, u + 0.02)))
            r = wide * (0.25 + 1.0 * min(1.0, 2.2 * u))
            o = V3(tuple(self.w[i])) * r * 0.6 + V3((S(9 * u + 7 * c), S(8 * u + 5 * d), S(11 * u + 3 * e_))) * r * 0.35
            d_ = p2 - p
            L.append((RI.place(p + o, (0.5 * S(13 * t + 9 * c), 0.4 * S(11 * t + 9 * d), 1.0), V3((d_.y, -d_.x, 0.001)), size * (0.55 + 0.8 * f)), t * 26 + 4 * c))
        self.set(L)


# ---------------------------------------------------------------- people
COAT = [q for q in VI.PUFF[:-1]] + [(0.735, 0.190, 0.162), (0.600, 0.204, 0.176), (0.520, 0.208, 0.180), (0.508, 0.196, 0.168)]


def kid_(m, name, k, style, hair, coat, dark, skin="", curls=False, puffs=False):
    p = SK._kid(m, name, k, skin, hair, style, coat, curls=curls, puffs=puffs, jean="cf_jean")
    VI._dress(p, m, coat, COAT, dark, 0.0, 0.0, 1.0)
    for i in range(4):                                          # toggles
        z = 1.205 - 0.150 * i
        SA.BY_ball(name + "_bt", 0.0105, m["cf_match"], p.g.root, 14, 10).location = (0, -(0.151, 0.170, 0.172, 0.182)[i], z)
    GK.cuffs(p, m, dark)
    SK.benchlegs(p, m, "cf_jean")
    return p


def scarf_(p, m, key):
    """A thick scarf, one end down the front."""
    n = 40
    P = [(0.088 * C(a), 0.082 * S(a) + 0.004, 1.292 + 0.014 * S(a - 0.6)) for a in np.linspace(0, 2 * PI, n)]
    E.tubes(p.nm + "_sc" if hasattr(p, "nm") else "cf_sc", [P], 0.030, m[key], p.g.root, 14)
    D.loft("cf_sce", [[(0.040 + 0.034 * C(a) + 0.006 * S(3 * u), -0.118 - 0.052 * min(1, 2.2 * u) + 0.012 * S(a), 1.290 - 0.30 * u) for a in [2 * PI * i / 20 for i in range(20)]] for u in np.linspace(0, 1, 12)], m[key], p.g.root)


def me_(m):
    p = kid_(m, "me117", 0.84, "parted", "bz_hair2", "cf_navy", "cf_navyd", "2")
    scarf_(p, m, "cf_cream")
    HC.kneel(p, m, "cf_jean", "cf_boot")
    return p


def folk_(m):
    """The neighbours: a man, a woman, an old man, two children."""
    W0 = (((0.046, -0.056, -0.040), (0.0050, -0.0030, 0.0010), 0.032), ((-0.046, -0.056, -0.040), (-0.0050, -0.0030, 0.0010), 0.032))
    a = BA.man(m, "cfa", 1.04, (0.300, 0.165, 0.100), "cf_tan", "cf_greyd", "bz_hair2", "deacon", W0, 41)
    BA.nohat(a), TG.manhair(a, m, "bz_hair2", 5, 1)
    b = TG._mama(dict(m, ti_sk=m["bz_sk"], ti_hd=m["bz_hd"], ti_nl=m["bz_nl"], fu_jeand=m["cf_greyd"]), "cf_cream", "bz_hair")
    c = BA.man(m, "cfc", 0.98, (0.520, 0.340, 0.255), "cf_grey", "cf_tand", "bz_grey", "deacon", W0, 43)
    BA.nohat(c), TG.manhair(c, m, "bz_grey", 9, 1)
    return dict(man=a, mum=b, old=c, k0=kid_(m, "k0117", 0.74, "girl", "bz_hair3", "cf_creamd", "cf_tand", "3"), k1=kid_(m, "k1117", 0.80, "boy", "bz_hair2", "cf_grey", "cf_greyd", "2", curls=True))


def her_(m):
    """From behind, and never from anywhere else: a woman in a long emerald dress."""
    p = DR.lady_(dict(m, bz_sk2=m["cf_skin"], bz_hd2=m["cf_skin"]), "cfher", "cf_silk", "bz_hair2", "cf_silk", "2")
    return p


def bigtable_(m):
    """What the chest stands on, for somebody as small as I am: a table like a plain, and the wall of the room far behind it."""
    e = H.empty("cf_plain")
    SN.flat_("cf_pl", -260, 260, -120, 190, 0.0, m["cf_table"], e), SN.wallx("cf_plw", -700, 700, -320, -200, 620, m["cf_plaster"], e)
    e.matrix_world = FAR
    return e


def slot_(m, k=13.0):
    """What one sees when one looks in through a keyhole: everything black but for a hole. It hangs in front of the camera, 1 m away."""
    o = RI.plate("cf_slot", [(-3, -3), (3, -3), (3, 3), (-3, 3)], 0.001, m["cf_mask"], [[(x * k, 0.28 + z * k) for x, z in keyhole(1.0, 80)]], 0.0)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    o.matrix_world = FAR
    return o


def shaft_(m, d=(0.0, -1.0, -0.62)):
    """The light that comes in through the keyhole, as one sees it in the dust: along d to the ground. At the scale of the town."""
    d = V3(d)
    P = [(x * K, z * K) for x, z in keyhole(0.98, 60)]
    n = len(P)
    vs, fs, fd = [], [], []
    rows = 24
    for j in range(rows):
        u = j / (rows - 1)
        for x, z in P:
            p = V3((x, CD * K, KEY.z * K + z))
            s = u * (p.z / -d.z)
            vs.append(tuple(p + d * s)), fd.append((1 - 0.75 * u))
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows - 1) for i in range(n)]
    o = E.solid("cf_shaft", vs, fs, m["cf_shaft"], None)
    at = o.data.attributes.new("fade", "FLOAT", "POINT")
    at.data.foreach_set("value", np.array(fd, np.float32))
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o

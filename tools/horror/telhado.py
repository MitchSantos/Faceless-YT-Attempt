"""EP78: a small town house under old clay tiles. The inner walls stop at head height, so one roof runs over all three rooms:
my room (x -6.2..-2.9), my sister's (-2.9..0.2), the kitchen (0.2..4.6). Floor z = 0, ridge along x at y = 0.
Moonlight comes in through the gaps between the tiles; whoever walks on the ridge puts it out. All of it is a function of where she stands."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import banya as BY
import barbe as A
import basso as BS
import belle as BL
import bengal as B
import birch as BI
import boto as BT
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import gogae as GO
import gott as GT
import hag as H
import hunan as HU
import machi as MA
import murmur as MU
import pampa as PA
import ruban as RU
import school as SL
import soot as SO
import station as Q
import strand as ST
import timber as TI
import umi as U
import vanity as VAN
import varde as VD
import village as V
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
X0, X1, X2, X3 = -6.2, -2.9, 0.2, 4.6                           # gable, my wall, her wall, gable
YB, HW, EV, RG = 1.90, 2.30, 2.35, 3.55                         # half the depth, inner walls, eaves, ridge
SLO = (RG - EV) / YB
NRM = math.hypot(1, SLO)
PX, PS = 0.205, 0.38                                            # tiles: pitch across, pitch down the slope
MOON = V3((0.10, 0.55, -0.83)).normalized()                     # the way the light goes
TX, TY, TZ = 2.30, 0.05, 0.76                                   # the kitchen table
LOOSE = (2.36, 0.42)                                            # the tile that will move
BED = ((-3.87, 1.36), (-0.57, 1.36))                            # mine, hers (foot end x, middle y); heads at -x


def _sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def under(y):
    """Height of the tiles seen from inside."""
    return RG - SLO * abs(y)


# ---------------------------------------------------------------- materials
def _nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"], m.node_tree.links.new


def telha(name="te_telha"):
    """Old hand-made tiles: every one another red, soot and lichen on them."""
    m, nt, b, ln = _nodes(name)
    at, n1, n2 = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeTexNoise")
    at.attribute_name = "tone"
    n1.inputs["Scale"].default_value, n2.inputs["Scale"].default_value = 3.2, 46.0
    n1.inputs["Detail"].default_value = 6
    r = nt.nodes.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (0.185, 0.070, 0.036, 1), 1.0, (0.420, 0.205, 0.110, 1)
    q = e.new(0.5)
    q.color = (0.310, 0.130, 0.066, 1)
    r2 = nt.nodes.new("ShaderNodeValToRGB")
    r2.color_ramp.elements[0].position, r2.color_ramp.elements[1].position = 0.56, 0.70
    mx, bu = nt.nodes.new("ShaderNodeMixRGB"), nt.nodes.new("ShaderNodeBump")
    mx.inputs[2].default_value = (0.105, 0.098, 0.076, 1)
    ln(at.outputs["Fac"], r.inputs[0]), ln(n1.outputs[0], r2.inputs[0]), ln(r2.outputs[0], mx.inputs[0]), ln(r.outputs[0], mx.inputs[1]), ln(mx.outputs[0], b.inputs["Base Color"])
    bu.inputs["Strength"].default_value = 0.35
    ln(n2.outputs[0], bu.inputs["Height"]), ln(bu.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.9
    return m


def paint(name="te_wall"):
    """Whitewash above, oil paint up to the chest: blue in my room, rose in hers, yellow in the kitchen."""
    m, nt, b, ln = _nodes(name)
    g, sp, n = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeTexNoise")
    ln(g.outputs["Position"], sp.inputs[0])
    n.inputs["Scale"].default_value = 2.6

    def gt(sock, v):
        q = nt.nodes.new("ShaderNodeMath")
        q.operation = "GREATER_THAN"
        q.inputs[1].default_value = v
        ln(sock, q.inputs[0])
        return q.outputs[0]

    def mix(f, a, c):
        q = nt.nodes.new("ShaderNodeMixRGB")
        ln(f, q.inputs[0])
        for i, v in ((1, a), (2, c)):
            if isinstance(v, tuple):
                q.inputs[i].default_value = (*v, 1)
            else:
                ln(v, q.inputs[i])
        return q.outputs[0]
    low = mix(gt(sp.outputs[0], X1), (0.105, 0.225, 0.300), mix(gt(sp.outputs[0], X2), (0.480, 0.225, 0.215), (0.560, 0.365, 0.090)))
    line = mix(gt(sp.outputs[0], X1), (0.040, 0.090, 0.130), mix(gt(sp.outputs[0], X2), (0.240, 0.080, 0.080), (0.250, 0.130, 0.035)))
    old = mix(n.outputs[0], (0.560, 0.545, 0.495), (0.460, 0.440, 0.390))
    col = mix(gt(sp.outputs[2], 1.20), mix(gt(sp.outputs[2], 1.172), low, line), old)
    ln(col, b.inputs["Base Color"])
    ro = nt.nodes.new("ShaderNodeMath")
    ro.operation = "MULTIPLY_ADD"
    ln(gt(sp.outputs[2], 1.2), ro.inputs[0])
    ro.inputs[1].default_value, ro.inputs[2].default_value = 0.52, 0.38
    ln(ro.outputs[0], b.inputs["Roughness"])
    bu, n2 = nt.nodes.new("ShaderNodeBump"), nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 9
    bu.inputs["Strength"].default_value = 0.16
    ln(n2.outputs[0], bu.inputs["Height"]), ln(bu.outputs[0], b.inputs["Normal"])
    return m


def gingham(name, a, b_, size, src="Object", thin=0.0, weave=700.0):
    """Checked cloth. src: "Object" (x, y) or the name of a vector attribute. thin > 0: a second, narrow line."""
    m, nt, b, ln = _nodes(name)
    if src == "Object":
        o = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    else:
        q = nt.nodes.new("ShaderNodeAttribute")
        q.attribute_name = src
        o = q.outputs["Vector"]
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    ln(o, sp.inputs[0])

    def op(k, *v):
        q = nt.nodes.new("ShaderNodeMath")
        q.operation = k
        for i, x in enumerate(v):
            if isinstance(x, (int, float)):
                q.inputs[i].default_value = x
            else:
                ln(x, q.inputs[i])
        return q.outputs[0]
    f = []
    for i in (0, 1):
        u = op("FRACT", op("DIVIDE", op("ADD", sp.outputs[i], 50.0 * size), size))
        w = op("GREATER_THAN", u, 0.5)
        if thin:
            w = op("MAXIMUM", w, op("LESS_THAN", op("ABSOLUTE", op("SUBTRACT", u, 0.25)), thin))
        f.append(w)
    k = op("MULTIPLY", op("ADD", f[0], f[1]), 0.5)
    mx = nt.nodes.new("ShaderNodeMixRGB")
    ln(k, mx.inputs[0])
    mx.inputs[1].default_value, mx.inputs[2].default_value = (*a, 1), (*b_, 1)
    ln(mx.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    n, bu = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
    n.inputs["Scale"].default_value, bu.inputs["Strength"].default_value = weave, 0.12
    ln(n.outputs[0], bu.inputs["Height"]), ln(bu.outputs[0], b.inputs["Normal"])
    return m


def dots(name, a, b_, size, r=0.22, src="Object"):
    """Cloth with small round dots, laid out like bricks (x and z)."""
    m, nt, b, ln = _nodes(name)
    o = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    ln(o, sp.inputs[0])

    def op(k, *v):
        q = nt.nodes.new("ShaderNodeMath")
        q.operation = k
        for i, x in enumerate(v):
            if isinstance(x, (int, float)):
                q.inputs[i].default_value = x
            else:
                ln(x, q.inputs[i])
        return q.outputs[0]
    v = op("DIVIDE", op("ADD", sp.outputs[2], 40 * size), size)
    row = op("MULTIPLY", op("FLOORED_MODULO", op("FLOOR", v), 2.0), 0.5)
    u = op("ADD", op("DIVIDE", op("ADD", sp.outputs[0], 40 * size), size), row)
    du, dv = op("SUBTRACT", op("FRACT", u), 0.5), op("SUBTRACT", op("FRACT", v), 0.5)
    k = op("LESS_THAN", op("SQRT", op("ADD", op("MULTIPLY", du, du), op("MULTIPLY", dv, dv))), r)
    mx = nt.nodes.new("ShaderNodeMixRGB")
    ln(k, mx.inputs[0])
    mx.inputs[1].default_value, mx.inputs[2].default_value = (*a, 1), (*b_, 1)
    ln(mx.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    return m


def glowing(name, clear=False):
    """Light whose strength is written on the points ("lit"). Returns material, strength, colour (a mix: 0 moon, 1 sun)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    at, em, mu, mx, o = (nt.nodes.new("ShaderNode" + q) for q in ("Attribute", "Emission", "Math", "MixRGB", "OutputMaterial"))
    at.attribute_name, mu.operation = "lit", "MULTIPLY"
    mx.inputs[0].default_value, mx.inputs[1].default_value, mx.inputs[2].default_value = 0.0, (0.46, 0.70, 1.0, 1), (1.0, 0.62, 0.22, 1)
    ln = nt.links.new
    ln(at.outputs["Fac"], mu.inputs[0]), ln(mu.outputs[0], em.inputs["Strength"]), ln(mx.outputs[0], em.inputs["Color"])
    if clear:
        tb, ad = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeAddShader")
        ln(tb.outputs[0], ad.inputs[0]), ln(em.outputs[0], ad.inputs[1]), ln(ad.outputs[0], o.inputs["Surface"])
    else:
        ln(em.outputs[0], o.inputs["Surface"])
    return m, mu.inputs[1], mx.inputs[0]


def mats():
    m = MU.mats()
    n, g, met = D.mat, Q.gloss, BI._metal
    m.update(
        te_telha=telha(), te_wall=paint(),
        te_beam=U._wood("te_beam", (0.165, 0.098, 0.058), (0.092, 0.052, 0.031), "x", 1.3, 0.5), te_raft=U._wood("te_raft", (0.185, 0.112, 0.066), (0.105, 0.061, 0.036), "y", 1.3, 0.5),
        te_floor=g(n("te_floor", (0.215, 0.052, 0.036), 0.42, (0.160, 0.040, 0.030), 1.6, 0.06), 0.34, 0.45), te_out=n("te_out", (0.600, 0.585, 0.530), 0.9, (0.500, 0.480, 0.425), 2.2, 0.2),
        te_door=U._wood("te_door", (0.120, 0.235, 0.225), (0.080, 0.165, 0.160), "z", 1.5, 0.35), te_frame=U._wood("te_frame", (0.120, 0.205, 0.195), (0.085, 0.150, 0.145), "z", 1.5, 0.3),
        te_table=U._wood("te_table", (0.330, 0.195, 0.105), (0.230, 0.130, 0.068), "x", 1.6, 0.3), te_cloth=gingham("te_cloth", (0.780, 0.735, 0.600), (0.720, 0.420, 0.060), 0.074),
        te_enam=g(n("te_enam", (0.720, 0.720, 0.690), 0.25), 0.22, 0.5), te_mint=g(n("te_mint", (0.360, 0.560, 0.500), 0.28), 0.25, 0.5), te_steel=met(n("te_steel", (0.58, 0.58, 0.57), 0.32, (0.48, 0.48, 0.47), 40, 0.05), 0.95),
        te_alu=met(n("te_alu", (0.66, 0.65, 0.62), 0.38, (0.52, 0.51, 0.49), 30, 0.08), 0.92), te_black=n("te_black", (0.022, 0.021, 0.020), 0.5), te_stone=g(n("te_stone", (0.180, 0.175, 0.170), 0.4, (0.090, 0.088, 0.086), 26, 0.0), 0.3, 0.5),
        te_clay=n("te_clay", (0.500, 0.215, 0.115), 0.85, (0.420, 0.170, 0.090), 6, 0.2), te_plate=g(n("te_plate", (0.740, 0.735, 0.700), 0.22), 0.2, 0.5), te_blue=g(n("te_blue", (0.055, 0.130, 0.320), 0.25), 0.2, 0.5),
        te_choc=n("te_choc", (0.105, 0.044, 0.022), 0.75, (0.064, 0.026, 0.013), 70, 0.9), te_ice=g(n("te_ice", (0.088, 0.034, 0.016), 0.32, (0.070, 0.026, 0.012), 12, 0.12), 0.30, 0.5), te_fill=n("te_fill", (0.300, 0.165, 0.080), 0.5, (0.240, 0.130, 0.060), 40, 0.3),
        te_spr=n("te_spr", (0.034, 0.012, 0.006), 0.4), te_rice=n("te_rice", (0.760, 0.735, 0.650), 0.55), te_bean=g(n("te_bean", (0.085, 0.030, 0.018), 0.3, (0.060, 0.020, 0.012), 30, 0.0), 0.25, 0.5), te_broth=g(n("te_broth", (0.060, 0.022, 0.013), 0.12), 0.12, 0.6),
        te_crust=n("te_crust", (0.480, 0.235, 0.080), 0.6, (0.380, 0.165, 0.050), 9, 0.25), te_soft=n("te_soft", (0.760, 0.690, 0.520), 0.95, (0.640, 0.560, 0.400), 90, 0.9), te_ban=n("te_ban", (0.720, 0.500, 0.065), 0.5, (0.560, 0.360, 0.050), 7, 0.1),
        te_cheese=n("te_cheese", (0.740, 0.620, 0.330), 0.5), te_jam=g(n("te_jam", (0.330, 0.022, 0.020), 0.15), 0.12, 0.6), te_milk=n("te_milk", (0.780, 0.770, 0.730), 0.3), te_org=n("te_org", (0.720, 0.270, 0.030), 0.5, (0.640, 0.220, 0.025), 90, 0.25),
        te_plaid=gingham("te_plaid", (0.105, 0.190, 0.270), (0.040, 0.070, 0.115), 1.0, "sq", 0.035), te_pinkq=gingham("te_pinkq", (0.700, 0.470, 0.400), (0.620, 0.250, 0.225), 0.70, "sq", 0.0), te_sheet=n("te_sheet", (0.640, 0.625, 0.580), 0.95, (0.560, 0.545, 0.500), 220, 0.2),
        te_pj=VD.stripes("te_pj", [(0.105, 0.265, 0.285), (0.105, 0.265, 0.285), (0.360, 0.480, 0.450)], 0.040, "X", 0.05), te_pjr=n("te_pjr", (0.070, 0.190, 0.205), 0.95, (0.055, 0.150, 0.165), 300, 0.4),
        te_wax=n("te_wax", (0.760, 0.560, 0.560), 0.5), te_party=VD.stripes("te_party", [(0.700, 0.120, 0.110), (0.720, 0.700, 0.640), (0.080, 0.330, 0.420), (0.720, 0.700, 0.640)], 0.070, "Z", 0.02), te_pom=n("te_pom", (0.700, 0.420, 0.050), 0.95),
        te_bp=dots("te_bp", (0.660, 0.420, 0.080), (0.740, 0.690, 0.560), 0.050, 0.20), te_bpr=n("te_bpr", (0.560, 0.160, 0.095), 0.95, (0.480, 0.130, 0.080), 300, 0.4), te_grass=n("te_grass", (0.036, 0.050, 0.022), 0.95, (0.050, 0.040, 0.024), 1.2, 0.8),
        te_leaf=n("te_leaf", (0.052, 0.110, 0.036), 0.6, (0.080, 0.150, 0.050), 5, 0.3), te_hill=n("te_hill", (0.020, 0.030, 0.036), 1.0),
        el_dress=n("el_dress", (0.150, 0.150, 0.142), 0.98, (0.085, 0.086, 0.084), 14, 0.5), el_nail=g(n("el_nail", (0.420, 0.330, 0.190), 0.35, (0.230, 0.160, 0.085), 60, 0.35), 0.3, 0.5), el_hair=n("el_hair", (0.034, 0.032, 0.033), 0.55, (0.090, 0.088, 0.088), 420, 0.05),
    )
    m["te_me"] = RU.skin("te_me", (0.470, 0.265, 0.168), (0.400, 0.210, 0.128), (0.470, 0.165, 0.115), (0.240, 0.115, 0.075), 0.05)
    m["te_nail"] = n("te_nail", (0.620, 0.385, 0.290), 0.35)
    m["te_bia"] = n("te_bia", (0.500, 0.285, 0.185), 0.55, (0.455, 0.250, 0.158), 30, 0.03)
    m["te_bhair"], m["te_biris"] = n("te_bhair", (0.040, 0.021, 0.013), 0.5, (0.070, 0.036, 0.020), 300, 0.05), n("te_biris", (0.075, 0.035, 0.016), 0.2, (0.045, 0.020, 0.010), 160)
    m["el_skin"] = RU.skin("el_skin", (0.330, 0.315, 0.285), (0.225, 0.212, 0.196), (0.300, 0.225, 0.205), (0.120, 0.108, 0.100), 0.10)
    m["te_chink"], m["te_chinkk"], m["te_chinkc"] = glowing("te_chink")
    m["te_shaft"], m["te_shaftk"], m["te_shaftc"] = glowing("te_shaft", True)
    m["te_bulb"], m["te_bulbk"] = V.emit("te_bulb", (1.0, 0.66, 0.28), 0.0)
    m["te_win"], m["te_wink"] = V.emit("te_win", (1.0, 0.58, 0.18), 0.0)
    return m


# ---------------------------------------------------------------- the roof
def _tile(up, n=9, k=3):
    """One tile, along +s (down the slope), 0.46 long. up: 1 a cover, -1 a channel. (x, s, height)"""
    P = []
    for j in range(k):
        u = j / (k - 1)
        r = (0.086 - 0.014 * u) if up < 0 else (0.070 + 0.014 * u)
        for i in range(n):
            a = PI * i / (n - 1)
            P.append((r * C(a), 0.46 * u, up * r * 0.72 * S(a)))
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]
    return np.array(P), np.array(F)


class Roof:
    """Tiles, laths, rafters, beams, and the places where the moon gets through.
    set(on, front, inside): front = the slope towards us is there; inside = the light only comes through the gaps."""
    ROWS = 7

    def __init__(self, m, rng=None):
        r, self.m = np.random.default_rng(11), m
        self.part = {1: [], -1: []}
        nx = int((X3 - X0 + 0.56) / PX)
        self.cells = []
        for sg in (1, -1):
            vs, fs, tone, base = [], [], [], 0
            for up, lift in ((-1, 0.062), (1, 0.092)):
                P, F = _tile(up)
                for c in range(nx + (up > 0)):
                    x = X0 - 0.28 + PX * (c + (0.5 if up < 0 else 0.0))
                    for q in range(self.ROWS):
                        s = 0.02 + PS * q + r.normal() * 0.010
                        if sg == 1 and q == 1 and abs(x - LOOSE[0]) < (0.12 if up < 0 else 0.20):
                            continue                            # the loose one is an object of its own
                        a, b = r.normal() * 0.022, lift + 0.018 + r.normal() * 0.004
                        p = np.stack([x + r.normal() * 0.006 + P[:, 0] + a * (P[:, 1] - 0.2), s + P[:, 1], P[:, 2] + b - 0.050 * P[:, 1] + 0.05 * (0.46 - P[:, 1]) * 0], 1)
                        vs.append(self._lay(p, sg)), fs.append(F + base), tone.append(np.full(len(P), r.random()))
                        base += len(P)
            o = E.solid(f"te_tiles{'b' if sg > 0 else 'f'}", np.concatenate(vs), np.concatenate(fs).tolist(), m["te_telha"], None, True)
            o.data.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", np.concatenate(tone).astype(np.float32))
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.011
            self.part[sg].append(o)
            it = []                                             # laths under the tiles, rafters under the laths
            Rx = rot(-sg * math.atan(SLO), 4, "X")
            for q in range(self.ROWS + 1):
                p = self._lay(np.array([((X0 + X3) / 2, 0.06 + PS * q, -0.004)]), sg)[0]
                it.append((tr(p) @ Rx, (X3 - X0 + 0.40, 0.040, 0.016)))
            self.part[sg].append(BZ.boxes("te_lath", it, m["te_beam"], None))
            it, L = [], 2.34 * NRM
            for k in range(20):
                p = self._lay(np.array([(X0 + 0.12 + 0.556 * k, L / 2, -0.046)]), sg)[0]
                it.append((tr(p) @ Rx, (0.052, L, 0.068)))
            self.part[sg].append(BZ.boxes("te_rafter", it, m["te_raft"], None))
        vs, fs, tone, base = [], [], [], 0                      # the row along the ridge
        P, F = _tile(1, 11)
        for c in range(int((X3 - X0 + 0.6) / 0.40)):
            p = np.stack([X0 - 0.30 + 0.40 * c + P[:, 1], P[:, 0] * 1.45, RG + 0.075 + P[:, 2] * 1.35 - 0.03 * P[:, 1] + r.normal() * 0.004], 1)
            vs.append(p), fs.append(F + base), tone.append(np.full(len(P), 0.2 + 0.8 * r.random()))
            base += len(P)
        o = E.solid("te_ridge", np.concatenate(vs), np.concatenate(fs).tolist(), m["te_telha"], None, True)
        o.data.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", np.concatenate(tone).astype(np.float32))
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.012
        self.beams = [o, bx("te_rbeam", ((X0 + X3) / 2, 0, RG - 0.150), (X3 - X0 + 0.3, 0.09, 0.15), m["te_beam"], None, 0.008)]
        for sg in (1, -1):
            self.part[sg].append(bx("te_purlin", ((X0 + X3) / 2, sg * 1.02, under(1.02) - 0.175), (X3 - X0 + 0.3, 0.085, 0.13), m["te_beam"], None, 0.008))
        for x in (X1, X2):                                      # king posts over the two walls
            self.beams.append(bx("te_post", (x, 0, (HW + RG - 0.22) / 2), (0.09, 0.09, RG - 0.22 - HW), m["te_beam"], None, 0.006))
        P, F = _tile(-1)
        self.loose = []                                         # the loose tile: one channel and the cover beside it
        for up, dx, lift in ((-1, 0.0, 0.062), (1, -0.10, 0.092), (1, 0.105, 0.092)):
            P, F = _tile(up)
            p = np.stack([P[:, 0], P[:, 1] - 0.23, P[:, 2] + lift + 0.018 - 0.05 * P[:, 1]], 1)
            o = E.solid("te_loose", p, F.tolist(), m["te_telha"], None, True)
            o.data.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", np.full(len(P), 0.55 + 0.3 * dx, np.float32))
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.011
            self.loose.append((o, dx))
        self._gaps(r, nx)
        self.set()

    def _lay(self, p, sg):
        """(x, s down the slope, height over it) -> world."""
        y = p[:, 1] / NRM + p[:, 2] * SLO / NRM
        z = RG - p[:, 1] * SLO / NRM + p[:, 2] / NRM
        return np.stack([p[:, 0], sg * y, z], 1)

    def _gaps(self, r, nx):
        """Where the light comes in: chips and slits at the joints. Their light is mixed from where she stands."""
        G = []
        for sg in (1, -1):
            for c in range(nx):
                for q in [q for q in range(self.ROWS - 1) for _ in range(2 if sg > 0 else 1)]:
                    x, s = X0 - 0.28 + PX * (c + 1.0) + r.normal() * 0.018, 0.045 + PS * (q + 1) + r.uniform(0.035, 0.16)
                    if not X0 + 0.1 < x < X3 - 0.1 or s / NRM > YB - 0.12 or r.random() > (0.62 if sg > 0 else 0.50):
                        continue
                    if min(abs(x - (X0 + 0.12 + 0.556 * k)) for k in range(20)) < 0.045 or abs(s / NRM - 1.02) < 0.07:
                        continue                                # a rafter is in front of it
                    if sg > 0 and abs(x - LOOSE[0]) < 0.30 and q in (0, 1):
                        continue
                    big = r.random() ** 2.2
                    G.append((x, s, sg, 0.0105 + 0.0200 * big, 0.0062 + 0.0110 * r.random() * (0.5 + big), r.uniform(-0.6, 0.6), 0.55 + 0.45 * r.random()))
        G = self.G = np.array(G)
        n, k = len(G), 9
        a = 2 * PI * np.arange(k) / k
        bump = 1 + 0.28 * np.sin(2 * a[None] + G[:, :1] * 40) + 0.16 * np.sin(3 * a[None] + G[:, 1:2] * 70)
        u, v = np.cos(a)[None] * G[:, 3:4] * bump, np.sin(a)[None] * G[:, 4:5] * bump
        ca, sa = np.cos(G[:, 5:6]), np.sin(G[:, 5:6])
        p = np.stack([G[:, :1] + u * ca - v * sa, G[:, 1:2] + u * sa + v * ca, np.full((n, k), -0.010)], 2)
        w = np.concatenate([self._lay(p[i], G[i, 2]) for i in range(n)])
        self.mid = np.stack([self._lay(np.array([(g[0], g[1], 0.0)]), g[2])[0] for g in G])
        self.gap = E.solid("te_chinks", w, [tuple(range(i * k, i * k + k)) for i in range(n)], self.m["te_chink"], None, False)
        self.gat = self.gap.data.attributes.new("lit", "FLOAT", "POINT")
        self.shaft = E.solid("te_shafts", np.zeros((6 * n, 3)), [f for i in range(n) for f in ((6 * i, 6 * i + 1, 6 * i + 4, 6 * i + 3), (6 * i + 1, 6 * i + 2, 6 * i + 5, 6 * i + 4))], self.m["te_shaft"], None, False)
        self.sat = self.shaft.data.attributes.new("lit", "FLOAT", "POINT")
        for o in (self.gap, self.shaft):
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        self.k_ = k
        # a sheet over the tiles that only the light sees, with a hole wherever the light has to pass on its way to a gap
        for sg in (1, -1):
            nu, nv = 560, 134
            xs, ss = np.linspace(X0 - 0.3, X3 + 0.3, nu + 1), np.linspace(-0.40, 2.36 * NRM, nv + 1)
            xx, yy = np.meshgrid(xs, ss)
            up = 0.235
            vs = self._lay(np.stack([xx.ravel(), yy.ravel(), np.full(xx.size, up)], 1), sg)
            dn, ds = MOON.y * sg * SLO / NRM + MOON.z / NRM, MOON.y * sg / NRM - MOON.z * SLO / NRM
            bk = up / -dn
            cx, cy = (xs[1:] + xs[:-1]) / 2, (ss[1:] + ss[:-1]) / 2
            hole = np.zeros((nv, nu), bool)
            for g in G[G[:, 2] == sg]:
                i, j = int(np.argmin(abs(cx - g[0] + MOON.x * bk))), int(np.argmin(abs(cy - g[1] + ds * bk)))
                hole[j, i] = True
                if g[3] > 0.0200:
                    hole[j, min(nu - 1, i + 1)] = True
            f = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu) if not hole[j, i]]
            o = E.solid("te_mask", vs, f, self.m["te_black"], None, False)
            o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
            self.part[sg].append(o)
        self.masks = [q[-1] for q in self.part.values()]

    def slide(self, k=0.0):
        """The loose tile: 0 where it belongs, 1 pushed up under the ridge."""
        s0 = LOOSE[1] * NRM
        for o, dx in self.loose:
            p = self._lay(np.array([(LOOSE[0] + dx + 0.03 * k * dx * 8, s0 - 0.02 - 0.300 * k, 0.030 * min(1, 4 * k))]), 1)[0]
            o.matrix_world = tr(p) @ rot(-math.atan(SLO), 4, "X") @ rot(0.10 * k, 4, "Z")

    def set(self, on=True, front=True, inside=True):
        show(self.part[1] + self.beams + [o for o, _ in self.loose], on)
        show(self.part[-1], on and front)
        show(self.masks, False)
        if on and inside:
            show([q for sg, q in zip((1, -1), self.masks) if front or sg > 0], True)
        for o in self.part[1][:1] + self.part[-1][:1] + [o for o, _ in self.loose] + self.beams[:1]:
            o.visible_shadow = not inside
        self.slide(0.0)
        show([self.gap, self.shaft], False)
        self.front = front

    def light(self, cam=None, t=0.0, her=None, k=5.0, shaft=0.050, sun=0.0, w=0.40, foot=None, only=None, dust=1.0):
        """her: x on the ridge (or None); w: half her width there. foot: (x, y) of whatever stands on the back slope itself.
        sun: 0 moonlight .. 1 the morning. only: (x0, x1) the rest is dark."""
        show([self.gap, self.shaft], cam is not None)
        if cam is None:
            return
        P, n = self.mid, len(self.mid)
        lit = self.G[:, 6].copy()
        if not self.front:
            lit = np.where(self.G[:, 2] > 0, lit, 0.0)
        if her is not None:                                     # the way back to the moon from each gap: does it hit her?
            q = P[:, 1] / MOON.y
            x, h = P[:, 0] - MOON.x * q, P[:, 2] - MOON.z * q - (RG + 0.13)
            wd = w * np.interp(h, (-0.1, 0.0, 0.25, 1.5, 1.75), (0.6, 0.7, 1.0, 0.85, 0.0))
            hit = _sm((wd - np.abs(x - her)) / 0.07 + 0.5) * (P[:, 1] > 0) * (h < 1.75)
            hit = np.maximum(hit, _sm((0.30 - np.abs(P[:, 0] - her)) / 0.08 + 0.5) * (np.abs(P[:, 1]) < 0.20))
            lit = lit * (1 - hit)
        if foot is not None:
            d = np.hypot((P[:, 0] - foot[0]) / 0.62, (P[:, 1] - foot[1]) / 0.80)
            lit = lit * _sm((d - 0.75) / 0.35)
        if only:
            lit = lit * (P[:, 0] > only[0]) * (P[:, 0] < only[1])
        self.lit = lit
        tw = 1 + 0.06 * np.sin(1.7 * t + 9 * P[:, 0] + 5 * P[:, 1])
        self.gat.data.foreach_set("value", np.repeat(lit * tw, self.k_).astype(np.float32))
        self.gap.data.update()
        cam = np.array(cam, float)                              # thin bands of lit dust, turned to the lens
        d = np.array(MOON)
        L = (P[:, 2] - 0.02) / -d[2]
        e = P + d[None] * L[:, None]
        v = (P + e) / 2 - cam
        sd = np.cross(d[None], v)
        sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9
        wa, wb = self.G[:, 3:4] * 0.8, self.G[:, 3:4] * 0.8 + 0.006
        co = np.stack([P - sd * wa, P, P + sd * wa, e - sd * wb, e, e + sd * wb], 1).reshape(-1, 3)
        self.shaft.data.vertices.foreach_set("co", co.astype(np.float32).ravel())
        nr = _sm((np.linalg.norm(np.cross(v, d[None]), axis=1) - 0.30) / 0.45)      # none right in front of the lens
        q = lit * nr * dust * (self.G[:, 6] > 0.72) * (0.75 + 0.25 * np.sin(0.8 * t + 31 * P[:, 0]))
        z = np.zeros(n)
        self.sat.data.foreach_set("value", np.stack([z, q, z, z, q * 0.45, z], 1).astype(np.float32).ravel())
        self.shaft.data.update()
        m = self.m
        m["te_chinkk"].default_value, m["te_shaftk"].default_value = k * (1 + 1.2 * sun), shaft * (1 + 0.8 * sun)
        m["te_chinkc"].default_value = m["te_shaftc"].default_value = sun


# ---------------------------------------------------------------- the house
DOOR = (-1.36, -0.50, 2.02)                                     # y0, y1, height of both inner doorways
WIN = (1.62, 2.58, 1.16, 1.92)                                  # over the sink


class House:
    """set(on, front): front: the long wall towards us is there."""

    def __init__(self, m):
        r = self.root = H.empty("te_house")
        w = m["te_wall"]
        t = 0.20

        def wall(name, x0, x1, holes, y, turn, mt, top=None, amp=0.006):
            o = E.wall(name, x0, x1, EV, holes, mt, r, amp=amp, seed=3, step=0.10, reveal=0.0)
            o.matrix_local = tr((0, y, 0)) @ rot(turn, 4, "Z")
            return o
        self.back = [bx("te_bwall", ((X0 + WIN[0]) / 2, YB + t / 2, EV / 2), (WIN[0] - X0, t, EV), w, r, 0.0), bx("te_bwall", ((X3 + WIN[1]) / 2, YB + t / 2, EV / 2), (X3 - WIN[1], t, EV), w, r, 0.0),
                     bx("te_bwall", ((WIN[0] + WIN[1]) / 2, YB + t / 2, WIN[2] / 2), (WIN[1] - WIN[0], t, WIN[2]), w, r, 0.0), bx("te_bwall", ((WIN[0] + WIN[1]) / 2, YB + t / 2, (EV + WIN[3]) / 2), (WIN[1] - WIN[0], t, EV - WIN[3]), w, r, 0.0)]
        self.front = [bx("te_fwall", ((X0 + X3) / 2, -YB - t / 2, EV / 2), (X3 - X0, t, EV), w, r, 0.0)]
        for x, s in ((X0, -1), (X3, 1)):                        # gables
            P = [(-YB - t, 0), (YB + t, 0), (YB + t, under(YB + t) + 0.02), (0, RG + 0.02), (-YB - t, under(YB + t) + 0.02)]
            vs = [(x + s * q * t, y, z) for q in (0, 1) for y, z in P]
            E.solid("te_gable", vs, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5) for i in range(5)], w, r, False)
        y0, y1, dh = DOOR
        for x in (X1, X2):
            for a, b, z0, z1 in ((-YB, y0, 0, HW), (y1, YB, 0, HW), (y0, y1, dh, HW)):
                bx("te_iwall", (x, (a + b) / 2, (z0 + z1) / 2), (0.13, b - a, z1 - z0), w, r, 0.0)
            bx("te_cap", (x, 0, HW + 0.012), (0.150, 2 * YB, 0.024), m["te_beam"], r, 0.004)
            for y in (y0, y1):
                bx("te_jamb", (x, y, dh / 2), (0.170, 0.050, dh), m["te_frame"], r, 0.006)
            bx("te_jamb", (x, (y0 + y1) / 2, dh + 0.020), (0.176, y1 - y0 + 0.05, 0.050), m["te_frame"], r, 0.006)
        bx("te_floorb", ((X0 + X3) / 2, 0, -0.06), (X3 - X0 + 0.40, 2 * YB + 0.4, 0.12), m["te_floor"], r, 0.0)
        for x0, x1, y, s in ((X0, X3, YB, 1), (X0, X3, -YB, -1)):       # skirting
            o = bx("te_skirt", ((x0 + x1) / 2, y - s * 0.008, 0.05), (x1 - x0, 0.016, 0.10), m["te_beam"], r, 0.003)
            (self.back if s > 0 else self.front).append(o)
        a, b, z0, z1 = WIN
        for q in (bx("te_wfr", ((a + b) / 2, YB + 0.03, z0 + 0.02), (b - a, 0.07, 0.04), m["te_frame"], r, 0.004), bx("te_wfr", ((a + b) / 2, YB + 0.03, z1 - 0.02), (b - a, 0.07, 0.04), m["te_frame"], r, 0.004),
                  bx("te_wfr", (a + 0.02, YB + 0.034, (z0 + z1) / 2), (0.04, 0.062, z1 - z0), m["te_frame"], r, 0.004), bx("te_wfr", (b - 0.02, YB + 0.034, (z0 + z1) / 2), (0.04, 0.062, z1 - z0), m["te_frame"], r, 0.004),
                  bx("te_wfr", ((a + b) / 2, YB + 0.036, (z0 + z1) / 2), (0.034, 0.050, z1 - z0), m["te_frame"], r, 0.004)):
            self.back.append(q)
        for s, x in ((-1, a), (1, b)):                          # its shutters stand open outside
            self.back.append(bx("te_shutt", (x + s * 0.26, YB + 0.225, (z0 + z1) / 2), (0.48, 0.030, z1 - z0), m["te_door"], r, 0.004))
        o_, a, b = m["te_out"], WIN[0], WIN[1]                  # plaster outside, a dark red foot, shuttered windows
        yo, xa, xb = YB + t + 0.012, X0 - t - 0.02, X3 + t + 0.02
        for p, s_ in (((xa, a, 0, EV), 1), ((b, xb, 0, EV), 1), ((a, b, 0, WIN[2]), 1), ((a, b, WIN[3], EV), 1)):
            self.back.append(bx("te_outb", ((p[0] + p[1]) / 2, yo, (p[2] + p[3]) / 2 - 0.05), (p[1] - p[0], 0.024, p[3] - p[2] + 0.10), o_, r, 0.0))
        self.front.append(bx("te_outb", ((X0 + X3) / 2, -yo, EV / 2 - 0.05), (xb - xa, 0.024, EV + 0.10), o_, r, 0.0))
        for y, q in ((yo + 0.014, self.back), (-yo - 0.014, self.front)):
            q.append(bx("te_foot", ((X0 + X3) / 2, y, 0.16), (xb - xa, 0.016, 0.56), m["te_floor"], r, 0.0))
            for x in ((-4.6, -1.3) if y > 0 else (-4.6, -1.3, 3.4)):
                q.append(bx("te_oshut", (x, y + (0.012 if y > 0 else -0.012), 1.52), (0.86, 0.030, 0.90), m["te_door"], r, 0.004))
                for dx in (-0.46, 0.46):
                    q.append(bx("te_ofr", (x + dx, y + (0.010 if y > 0 else -0.010), 1.52), (0.07, 0.044, 1.04), m["te_frame"], r, 0.004))
                q.append(bx("te_ofr", (x, y + (0.012 if y > 0 else -0.012), 2.02), (0.99, 0.050, 0.07), m["te_frame"], r, 0.004)), q.append(bx("te_ofr", (x, y + (0.012 if y > 0 else -0.012), 1.03), (0.99, 0.060, 0.07), m["te_frame"], r, 0.004))
        for x, s in ((xa, -1), (xb, 1)):
            P = [(-yo, -0.1), (yo, -0.1), (yo, under(YB + t) + 0.02), (0, RG + 0.02), (-yo, under(YB + t) + 0.02)]
            E.solid("te_gout", [(x + s * 0.012 * q, y, z) for q in (0, 1) for y, z in P], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5) for i in range(5)], o_, r, False)
        self.all = [o for o in fam(r) if o.type == "MESH"]
        self.set()

    def set(self, on=True, front=True):
        show(self.all, on)
        if on and not front:
            show(self.front, False)


class Kitchen:
    """Table with its checked oilcloth, sink, stove, fridge, the clay water filter, the lamp. set(on, light, cam, sway)."""

    def __init__(self, m):
        r, self.m = H.empty("te_kitchen"), m
        # table
        bx("te_top", (TX, TY, TZ - 0.022), (1.30, 0.86, 0.036), m["te_table"], r, 0.006)
        for sx in (-1, 1):
            for sy in (-1, 1):
                bx("te_leg", (TX + sx * 0.58, TY + sy * 0.36, (TZ - 0.04) / 2), (0.055, 0.055, TZ - 0.04), m["te_table"], r, 0.005)
            bx("te_apr", (TX + sx * 0.58, TY, TZ - 0.085), (0.024, 0.68, 0.09), m["te_table"], r, 0.003)
        n, k = 150, 110
        u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, k))
        U_, V_ = u * 0.80, v * 0.58                             # the oilcloth hangs over the edges
        ox, oy = np.maximum(0, np.abs(U_) - 0.655), np.maximum(0, np.abs(V_) - 0.435)
        x, y = np.sign(U_) * (np.minimum(np.abs(U_), 0.655) + 0.10 * ox + 0.010 * np.sin(17 * V_) * np.minimum(1, ox * 9)), np.sign(V_) * (np.minimum(np.abs(V_), 0.435) + 0.10 * oy + 0.010 * np.sin(17 * U_) * np.minimum(1, oy * 9))
        z = 0.002 - 0.95 * np.maximum(ox, oy) + 0.0008 * np.sin(7 * U_ + 3 * V_)
        F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]
        o = E.solid("te_oilc", np.stack([x, y, z], 2).reshape(-1, 3), F, m["te_cloth"], r)
        o.location = (TX, TY, TZ)
        for x, y, a in ((TX - 0.36, TY + 0.66, PI + 0.06), (TX + 0.42, TY + 0.70, PI - 0.10), (TX + 0.98, TY - 0.05, -PI / 2 + 0.1)):
            BS.chair(dict(m, chair_=m["te_frame"]), r, (x, y, 0), a)
        # sink and counter under the window
        bx("te_cup", (2.12, YB - 0.29, 0.41), (1.72, 0.54, 0.82), m["te_door"], r, 0.006)
        for i in range(4):
            bx("te_cupd", (1.475 + 0.43 * i, YB - 0.565, 0.44), (0.400, 0.018, 0.66), m["te_frame"], r, 0.006)
            lathe("te_knob", [(0, 0.022), (0.010, 0.020), (0.012, 0.010), (0.006, 0.0)], m["te_steel"], r, (0, 0, 0), 16).matrix_local = tr((1.475 + 0.43 * i + (0.15 if i % 2 == 0 else -0.15), YB - 0.574, 0.62)) @ rot(PI / 2, 4, "X")
        bx("te_slab", (2.12, YB - 0.30, 0.845), (1.80, 0.60, 0.045), m["te_stone"], r, 0.006)
        lathe("te_basin", [(0.0, 0.006), (0.16, 0.006), (0.185, 0.030), (0.200, 0.034), (0.200, 0.026)], m["te_steel"], r, (2.10, YB - 0.30, 0.866), 48, False)
        D.tube("te_tap", [V3((2.10, YB - 0.03, 1.02)), V3((2.10, YB - 0.10, 1.05)), V3((2.10, YB - 0.22, 1.05)), V3((2.10, YB - 0.25, 1.01))], 0.011, m["te_steel"], r)
        # the clay filter
        q = H.empty("te_filt", r, (2.86, YB - 0.27, 0.868))
        lathe("te_f1", [(0.10, 0), (0.125, 0.006), (0.150, 0.05), (0.156, 0.14), (0.146, 0.22), (0.150, 0.232), (0.138, 0.236), (0.0, 0.236)], m["te_clay"], q, (0, 0, 0), 60)
        lathe("te_f2", [(0.0, 0.236), (0.150, 0.238), (0.158, 0.30), (0.154, 0.40), (0.144, 0.445), (0.150, 0.452), (0.146, 0.462), (0.08, 0.485), (0.0, 0.490)], m["te_clay"], q, (0, 0, 0), 60)
        lathe("te_f3", [(0.0, 0.525), (0.016, 0.520), (0.020, 0.505), (0.010, 0.488)], m["te_clay"], q, (0, 0, 0), 24)
        D.tube("te_f4", [V3((0, -0.150, 0.055)), V3((0, -0.185, 0.055)), V3((0, -0.192, 0.035))], 0.010, m["te_blue"], q)
        BS.glass_(m, r, (2.66, YB - 0.42, 0.868))
        # stove at the gable, fridge by her wall
        q = H.empty("te_stove", r, (X3 - 0.30, 0.75, 0))
        q.rotation_euler = (0, 0, -PI / 2)
        bx("te_sb", (0, 0, 0.42), (0.52, 0.56, 0.84), m["te_enam"], q, 0.014), bx("te_so", (0, -0.283, 0.40), (0.42, 0.012, 0.40), m["te_enam"], q, 0.010), bx("te_sg", (0, -0.291, 0.42), (0.30, 0.006, 0.20), m["te_black"], q, 0.010)
        bx("te_sh", (0, 0.27, 0.98), (0.52, 0.03, 0.26), m["te_enam"], q, 0.01)
        D.tube("te_sr", [V3((-0.17, -0.315, 0.59)), V3((0.17, -0.315, 0.59))], 0.008, m["te_steel"], q)
        for i in range(5):
            lathe("te_kn", [(0, 0.020), (0.015, 0.018), (0.017, 0.0)], m["te_black"], q, (0, 0, 0), 20).matrix_local = tr((-0.18 + 0.09 * i, -0.28, 0.76)) @ rot(PI / 2, 4, "X")
        for sx in (-1, 1):
            for y in (-0.13, 0.13):
                lathe("te_bu", [(0.0, 0.016), (0.035, 0.014), (0.042, 0.0)], m["te_black"], q, (sx * 0.13, y, 0.842), 24)
                for a in range(4):
                    bx("te_gr", (sx * 0.13 + 0.055 * C(a * PI / 2), y + 0.055 * S(a * PI / 2), 0.866), (0.075 if a % 2 == 0 else 0.007, 0.007 if a % 2 == 0 else 0.075, 0.007), m["te_black"], q, 0.001)
        self.kettle = pot(m, q, (0.13, 0.13, 0.870), 0.085, 0.10, lid=True)
        q = H.empty("te_fridge", r, (X2 + 0.43, YB - 0.36, 0))
        bx("te_fb", (0, 0, 0.80), (0.60, 0.60, 1.50), m["te_mint"], q, 0.060), bx("te_fd", (0, -0.312, 0.62), (0.585, 0.045, 1.02), m["te_mint"], q, 0.020), bx("te_fd", (0, -0.312, 1.345), (0.585, 0.045, 0.40), m["te_mint"], q, 0.020)
        for z0, z1 in ((0.86, 1.08), (1.20, 1.36)):
            D.tube("te_fh", [V3((0.235, -0.335, z0)), V3((0.235, -0.372, z0 + 0.02)), V3((0.235, -0.372, z1 - 0.02)), V3((0.235, -0.335, z1))], 0.009, m["te_steel"], q)
        for i, (x, z, c) in enumerate(((-0.12, 1.42, "te_party"), (-0.17, 0.98, "te_bpr"), (-0.03, 0.92, "te_blue"))):
            bx("te_mag", (x, -0.337, z), (0.045, 0.006, 0.045), m[c], q, 0.004)
        for i in range(4):
            lathe("te_ffoot", [(0.0, 0.0), (0.02, 0.0), (0.02, 0.06), (0.0, 0.06)], m["te_black"], q, ((-1 if i % 2 else 1) * 0.24, (-1 if i // 2 else 1) * 0.24, 0), 16)
        # a shelf with plates and jars, high on the back wall
        bx("te_shelf", (3.62, YB - 0.115, 1.52), (1.10, 0.23, 0.028), m["te_table"], r, 0.004)
        for x in (3.20, 4.04):
            bx("te_brk", (x, YB - 0.09, 1.45), (0.024, 0.16, 0.11), m["te_table"], r, 0.003)
        for i, (x, rr, h, c) in enumerate(((3.18, 0.050, 0.150, "te_blue"), (3.32, 0.058, 0.120, "te_enam"), (3.47, 0.046, 0.170, "te_clay"), (3.88, 0.055, 0.140, "te_mint"), (4.03, 0.045, 0.110, "te_bpr"))):
            lathe("te_jar", [(0.0, 0.0), (rr, 0.0), (rr * 1.03, h * 0.5), (rr, h * 0.86), (rr * 0.80, h * 0.92), (rr * 0.82, h), (0.0, h + 0.012)], m[c], r, (x, YB - 0.115, 1.534), 32)
        for i in range(3):
            o = lathe("te_dish", [(0.0, 0.006), (0.07, 0.006), (0.115, 0.024), (0.118, 0.022), (0.07, 0.0), (0.0, 0.0)], m["te_plate"], r, (0, 0, 0), 48)
            o.matrix_local = tr((3.67 + 0.035 * i, YB - 0.045 - 0.030 * i, 1.655)) @ rot(PI / 2 - 0.13, 4, "X")
        # things on hooks over the stove side
        bx("te_rail", (X3 - 0.03, -0.55, 1.62), (0.02, 0.86, 0.03), m["te_table"], r, 0.003)
        for i, (y, rr) in enumerate(((-0.86, 0.10), (-0.60, 0.085), (-0.34, 0.12))):
            q = H.empty("te_pan", r)
            q.matrix_local = tr((X3 - 0.075, y, 1.42 - rr)) @ rot(-PI / 2, 4, "Y")
            lathe("te_panb", [(0.0, 0.0), (rr * 0.92, 0.0), (rr, 0.035), (rr * 1.01, 0.034), (rr * 0.93, 0.004), (0, 0.004)], m["te_alu"], q, (0, 0, 0), 44)
            D.tube("te_panh", [V3((rr, 0, 0.03)), V3((rr + 0.10, 0, 0.036)), V3((rr + 0.17, 0, 0.034))], 0.007, m["te_black"], q)
        # the lamp over the table
        self.arm = H.empty("te_lamp", r, (TX, TY, under(TY) - 0.23))
        L = self.arm.location.z - 1.90
        self.zl = 1.835
        D.tube("te_cord", [V3((0, 0, 0.02)), V3((0, 0, -L * 0.5)), V3((0, 0, -L))], 0.004, m["te_black"], self.arm)
        lathe("te_shade", [(0.020, 0.075), (0.026, 0.050), (0.060, 0.030), (0.150, -0.040), (0.190, -0.066), (0.193, -0.070), (0.186, -0.068), (0.146, -0.044), (0.055, 0.024), (0.018, 0.040)], m["te_blue"], self.arm, (0, 0, -L), 72, False)
        lathe("te_shin", [(0.186, -0.0685), (0.146, -0.0450), (0.055, 0.0230)], m["te_enam"], self.arm, (0, 0, -L), 72, False)
        self.bulb = lathe("te_bulbo", [(0.0, -0.078), (0.020, -0.072), (0.029, -0.052), (0.024, -0.026), (0.013, -0.004), (0.013, 0.02)], m["te_bulb"], self.arm, (0, 0, -L), 28)
        self.bulb.visible_shadow = self.bulb.visible_diffuse = False
        self.halo = HU.halo("te_lhalo", (1.0, 0.70, 0.34))
        self.li = BZ.lamp("te_li", "POINT", (1.0, 0.72, 0.40), 0.0, 0.045)
        self.li2 = BZ.lamp("te_li2", "AREA", (1.0, 0.74, 0.42), 0.0, 0.7)
        self.li2.visible_glossy = self.li.visible_glossy = False
        # a drawing and a calendar
        o = bx("te_cal", (X3 - 0.012, 0.16, 1.50), (0.004, 0.22, 0.30), m["te_plate"], r, 0.0)
        for i in range(5):
            for j in range(4):
                bx("te_cald", (X3 - 0.0155, 0.16 - 0.08 + 0.040 * i, 1.47 - 0.034 * j), (0.002, 0.018, 0.018), m["te_bpr" if i == 0 else "te_black"], r, 0.0)
        bx("te_calt", (X3 - 0.0155, 0.16, 1.585), (0.002, 0.20, 0.085), m["te_blue"], r, 0.0)
        self.all = [o for o in fam(r) if o.type in ("MESH", "CURVE")]
        self.root = r
        self.set()

    def set(self, on=True, light=0.0, cam=(0, 0, 0), sway=0.0, table=0.35):
        show(self.all, on)
        self.arm.rotation_euler = (0.35 * sway, sway, 0)
        self.m["te_bulbk"].inputs["Emission Strength"].default_value = 9.0 * light
        p = V3((TX - S(sway) * 1.45, TY, self.zl))
        self.halo(tuple(p + V3((0, 0, -0.04))) if on and light > 0 else (0, 0, -300), cam, 0.42, 0.34 * light)
        self.li.location, self.li.data.energy = p + V3((0, 0, -0.075)), (46.0 * light if on else 0.0)
        self.li2.matrix_world, self.li2.data.energy = tr(p + V3((0, 0, 0.32))) @ rot(PI, 4, "X"), (22.0 * table * light if on else 0.0)


# ---------------------------------------------------------------- food
def pot(m, par, at, r=0.12, h=0.12, lid=False, key="te_alu"):
    e = H.empty("te_pot", par, at)
    lathe("te_potb", [(0.0, 0.0), (r * 0.95, 0.0), (r, 0.008), (r, h), (r * 1.03, h + 0.002), (r * 1.02, h + 0.005), (r * 0.975, h), (r * 0.965, 0.010), (0.0, 0.006)], m[key], e, (0, 0, 0), 64)
    for s in (-1, 1):
        D.tube("te_poth", [V3((s * r, -0.030, h * 0.78)), V3((s * (r + 0.030), -0.024, h * 0.80)), V3((s * (r + 0.030), 0.024, h * 0.80)), V3((s * r, 0.030, h * 0.78))], 0.006, m["te_black"], e)
    if lid:
        lathe("te_potl", [(0.0, 0.026), (r * 0.5, 0.020), (r * 1.02, 0.004), (r * 1.02, 0.0), (0.0, 0.0)], m[key], e, (0, 0, h + 0.006), 64)
        lathe("te_potk", [(0.0, 0.052), (0.014, 0.048), (0.016, 0.036), (0.008, 0.024)], m["te_black"], e, (0, 0, h + 0.006), 20)
    return e


def grains(name, m, par, r, z, n, size, long, seed, dome=0.012, fill=None):
    """Rice or beans in a pot: many small spindles on a low heap."""
    g = np.random.default_rng(seed)
    a, q = g.uniform(0, 2 * PI, n), r * np.sqrt(g.random(n))
    P = np.stack([q * np.cos(a), q * np.sin(a), z + dome * (1 - (q / r) ** 2) + 0.004 * np.sin(31 * q * np.cos(a)) * np.sin(27 * q * np.sin(a)) + g.uniform(-0.002, 0.003, n)], 1)
    f, t = g.uniform(0, 2 * PI, n), g.uniform(-0.5, 0.5, n)
    d = np.stack([np.cos(f) * np.cos(t), np.sin(f) * np.cos(t), np.sin(t)], 1)
    s_ = np.cross(d, (0.1, 0.2, 1.0))
    s_ /= np.linalg.norm(s_, axis=1)[:, None]
    u = np.cross(s_, d)
    sz = size * g.uniform(0.85, 1.15, n)
    prof, K_ = ((-1, 0.0), (-0.72, 0.62), (-0.2, 1.0), (0.3, 1.0), (0.78, 0.58), (1, 0.0)), 8
    vs = []
    for x, w in prof:
        for i in range(K_):
            c, s = C(2 * PI * i / K_), S(2 * PI * i / K_)
            vs.append(P + d * (x * sz * long)[:, None] + (s_ * c + u * s) * (w * sz)[:, None] - u * (0.35 * sz * (1 - x * x) * (long < 2))[:, None])
    k = len(vs)
    vs = np.stack(vs, 1).reshape(-1, 3)
    F0 = [(j * K_ + i, j * K_ + (i + 1) % K_, (j + 1) * K_ + (i + 1) % K_, (j + 1) * K_ + i) for j in range(len(prof) - 1) for i in range(K_)]
    F = (np.array(F0)[None] + np.arange(n)[:, None, None] * k).reshape(-1, 4)
    o = E.solid(name, vs, F.tolist(), m, par, True)
    lathe(name + "_u", [(0.0, z + dome * 0.75), (r * 0.6, z + dome * 0.45), (r, z - 0.003), (r, z - 0.03), (0.0, z - 0.03)], fill or m, par, (0, 0, 0), 48)
    return o


def wedge(m, par, at, turn=0.0, ang=0.74, R=0.150, h=0.094, bite=0.0):
    """One slice of chocolate cake: two layers, a line of filling, icing over the top and the round back, sprinkles. The tip is the origin, it widens to +Y.
    bite: how much of it is gone, from the tip (0..1)."""
    e = H.empty("te_slice", par, at)
    e.rotation_euler = (0, 0, turn)
    n = 22
    A_ = [PI / 2 - ang / 2 + ang * i / (n - 1) for i in range(n)]

    def body(z0, z1, mt, r1, k0=0.0, nm="te_cake"):
        inn = [(R * bite * C(a), R * bite * S(a)) for a in A_[::-1]] if bite else [(0.0, 0.0)]
        P = lambda z, q: [(q * C(a), q * S(a), z) for a in A_] + [(*c, z) for c in inn]    # noqa: E731
        vs = P(z0, r1) + P(z1, r1)
        k = n + len(inn)
        fs = [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
        return E.solid(nm, vs, fs, mt, e, False)
    # crumbly sides: a grid for each cut face
    r = np.random.default_rng(4)
    body(0.002, 0.042, m["te_choc"], R * 0.985), body(0.042, 0.050, m["te_fill"], R * 0.988), body(0.050, h - 0.006, m["te_choc"], R * 0.985)
    for s in (0, -1):
        a = A_[s]
        d, nn = V3((C(a), S(a), 0)), V3((S(a), -C(a), 0)) * (1 if s == 0 else -1)
        nu, nv = 60, 34
        u, v = np.meshgrid(np.linspace(R * bite, R * 0.985, nu), np.linspace(0.002, h - 0.005, nv))
        off = 0.0010 + 0.0022 * np.abs(V.nz((u * 260).ravel(), (v * 260).ravel(), 1.0, 5 + s).reshape(u.shape)) + 0.0012 * V.nz((u * 90).ravel(), (v * 90).ravel(), 1.0, 2).reshape(u.shape)
        cream = (v > 0.0425) & (v < 0.0495)
        off = np.where(cream, 0.0030 + 0.0010 * np.sin(u * 330), off)
        P = np.stack([d.x * u + nn.x * off, d.y * u + nn.y * off, v], 2).reshape(-1, 3)
        F = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]
        o = E.solid("te_cut", P, F, m["te_choc"], e, True)
        o.data.materials.append(m["te_fill"])
        cc = cream[:-1, :-1] & cream[1:, 1:]
        o.data.polygons.foreach_set("material_index", cc.ravel().astype(np.int32))
    rows = []                                                   # icing: over the tip, the top, down the round back
    for q, z in ((0.0, h - 0.006), (0.0, h + 0.004), (0.10, h + 0.006), (0.5, h + 0.0065), (0.90, h + 0.006), (0.985, h + 0.001), (1.02, h - 0.010), (1.03, h * 0.5), (1.03, 0.004), (0.98, 0.002)):
        if q < bite:
            q = bite + 0.012 + 0.010 * S(90 * z)
        w = 1 + 0.030 * min(1, q * 3)
        rows.append([(R * q * C(PI / 2 + (a - PI / 2) * w), R * q * S(PI / 2 + (a - PI / 2) * w) + (0.0 if q else -0.002), z + 0.0010 * S(40 * a + 30 * q)) for a in A_])
    D.loft("te_icing", rows, m["te_ice"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
    e2 = sprinkles(m, e, lambda: (lambda q, a: (R * q * C(a), R * q * S(a), h + 0.0085))(math.sqrt(bite ** 2 + (1 - bite ** 2) * r.random()) * 0.95 + 0.025, r.uniform(A_[0] + 0.05, A_[-1] - 0.05)), 120, 7)
    return e


def sprinkles(m, par, where, n, seed, key="te_spr"):
    r = np.random.default_rng(seed)
    vs, fs, b = [], [], 0
    for _ in range(n):
        p, f, t = np.array(where()), r.uniform(0, 2 * PI), r.uniform(-0.3, 0.3)
        d = np.array((C(f) * C(t), S(f) * C(t), S(t)))
        s_ = np.array((-S(f), C(f), 0.0))
        u = np.cross(s_, d)
        for x in (-0.0042, 0.0042):
            for i in range(6):
                vs.append(p + d * x + (s_ * C(PI * i / 3) + u * S(PI * i / 3)) * 0.0011)
        fs += [(b + i, b + (i + 1) % 6, b + 6 + (i + 1) % 6, b + 6 + i) for i in range(6)] + [tuple(b + i for i in range(6))[::-1], tuple(b + 6 + i for i in range(6))]
        b += 12
    return E.solid("te_sprk", vs, fs, m[key], par, True)


def plate(m, par, at, r=0.125):
    e = H.empty("te_plate", par, at)
    lathe("te_plateo", [(0.0, 0.006), (r * 0.55, 0.006), (r * 0.66, 0.011), (r * 0.98, 0.024), (r, 0.0245), (r * 0.985, 0.021), (r * 0.66, 0.006), (r * 0.5, 0.0), (0.0, 0.0)], m["te_plate"], e, (0, 0, 0), 96)
    lathe("te_plater", [(r * 0.90, 0.0214), (r * 0.945, 0.0232), (r * 0.945, 0.0240), (r * 0.90, 0.0222)], m["te_blue"], e, (0, 0, 0), 96, False)
    return e


def crumbs(m, par, spots, seed=3, key="te_choc"):
    """Crumbs of cake: (x, y, z, size) each a small rough lump."""
    r = random.Random(seed)
    me = [D.rock_mesh(r, m[key], 0.5) for _ in range(3)]
    o = D.merged("te_crumb", me[0], [(x, y, z + 0.4 * s, s, r.uniform(0, 6.3), r.uniform(-0.6, 0.6)) for x, y, z, s in spots])
    o.parent = par
    return o


def cutlery(m, kind="spoon", par=None):
    """Lies along +Y, the bowl at the far end, 0.19 long. Origin in the middle of the handle."""
    e = H.empty("te_cut_" + kind, par)
    rows = []
    for u in np.linspace(0, 1, 40):
        y = -0.075 + 0.125 * u
        w, z = float(np.interp(u, (0, 0.05, 0.3, 0.8, 1), (0.004, 0.0085, 0.0062, 0.0032, 0.0040))), 0.0085 * S(PI * u) ** 2 + 0.002
        rows.append([(w * C(a), y, z + 0.0014 * S(a)) for a in [2 * PI * i / 16 for i in range(16)]])
    D.loft("te_cuth", rows, m["te_steel"], e)
    if kind == "spoon":
        rows = []
        for u in np.linspace(0.02, 0.98, 26):
            y, w = 0.046 + 0.064 * u, 0.0205 * (S(PI * u ** 0.86) ** 0.62)
            rows.append([(w * k, y, 0.0030 - 0.0085 * (1 - k * k) * S(PI * u) ** 0.8 + 0.001) for k in np.linspace(-1, 1, 15)])
        D.loft("te_cutb", rows, m["te_steel"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0016
    else:
        rows = [[(w * C(a), y, 0.0026 + 0.0014 * S(a)) for a in [2 * PI * i / 16 for i in range(16)]] for y, w in ((0.046, 0.004), (0.056, 0.0085), (0.068, 0.0118), (0.074, 0.0120))]
        D.loft("te_cutb", rows, m["te_steel"], e)
        for k in range(4):
            x = -0.0099 + 0.0066 * k
            D.tube("te_cutt", [V3((x, 0.072, 0.0026)), V3((x, 0.095, 0.0012)), V3((x * 0.97, 0.116, 0.0050))], 0.0017, m["te_steel"], e)
    return e


def bread(m, par=None, bites=0, seed=1):
    """A roll, 16 cm, slit along the top. bites: how many are gone from the end at +Y."""
    e = H.empty("te_bread", par)
    n, k = 72, 40
    vs = []
    for j in range(n):
        u = j / (n - 1)
        y = -0.080 + 0.160 * u
        w = 0.038 * max(0.0, 1 - abs(2 * u - 1) ** 2.6) ** 0.55
        for i in range(k):
            a = 2 * PI * i / k
            z = w * (0.78 if S(a) > 0 else 0.55) * S(a)
            slit = math.exp(-((a - PI / 2) / 0.16) ** 2) * S(PI * u) ** 0.5
            vs.append((w * C(a) * 1.02, y, z + 0.021 - 0.008 * slit + 0.0010 * S(9 * a + 14 * u)))
    P = np.array(vs)
    F = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(n - 1) for i in range(k)]
    o = E.solid("te_breado", P, F, m["te_crust"], e)
    o.data.materials.append(m["te_soft"])
    if bites:
        y1 = 0.080 - 0.040 * bites                              # a scalloped end, crumb showing
        lim = y1 + 0.010 * np.cos(P[:, 0] / 0.038 * 5.0) + 0.004 * np.sin(P[:, 2] * 210)
        cut = P[:, 1] > lim
        mid = np.array((0.0, 0.0, 0.021))
        Q_ = P.copy()
        Q_[cut, 1] = lim[cut] - 0.010 * np.clip((P[cut, 1] - lim[cut]) / 0.02, 0, 1)
        f = np.clip((P[cut, 1] - lim[cut]) / 0.05, 0, 1)[:, None]
        base = mid[None] + (P[cut] - mid[None]) * 1.0
        Q_[cut, 0], Q_[cut, 2] = (base[:, 0:1] * (1 - f * 0.999)).ravel(), (mid[2] + (base[:, 2:3] - mid[2]) * (1 - f * 0.999)).ravel()
        o.data.vertices.foreach_set("co", Q_.astype(np.float32).ravel())
        fc = np.array(F)
        o.data.polygons.foreach_set("material_index", (cut[fc].sum(1) >= 2).astype(np.int32))
    return e


def bananas(m, par, at, n=5, turn=0.0):
    e = H.empty("te_bans", par, at)
    e.rotation_euler = (0, 0, turn)
    for i in range(n):
        f = -0.55 + 1.1 * i / max(1, n - 1)
        q = H.empty("te_ban1", e, (0, 0, 0.0))
        q.rotation_euler = (0.0, 0.12 * f, f)
        P = [V3((0, 0.0, 0.070)), V3((0, 0.025, 0.064)), V3((0, 0.075, 0.036)), V3((0, 0.125, 0.026)), V3((0, 0.165, 0.040)), V3((0, 0.180, 0.052))]
        pts, rows = D.bez(P, 30), []
        for j, c in enumerate(pts):
            u = j / 30
            r = float(np.interp(u, (0, 0.10, 0.22, 0.6, 0.90, 1.0), (0.0050, 0.0055, 0.0150, 0.0170, 0.0100, 0.0040)))
            d = (pts[min(j + 1, 30)] - pts[max(j - 1, 0)]).normalized()
            up = V3((1, 0, 0)).cross(d)
            rows.append([tuple(c + V3((1, 0, 0)) * r * C(a) * (1 + 0.05 * C(5 * a)) + up * r * S(a) * (1 + 0.05 * C(5 * a))) for a in [2 * PI * k / 25 for k in range(25)]])
        D.loft("te_bano", rows, m["te_ban"], q)
    lathe("te_bstem", [(0.0, 0.0), (0.012, 0.0), (0.011, 0.022), (0.0, 0.024)], m["te_crust"], e, (0, 0, 0.060), 16)
    return e


def birthday(m, par, at):
    """The whole cake with six candles. Returns the root and the places of the wicks."""
    e = H.empty("te_bcake", par, at)
    R, h = 0.125, 0.092
    prof = [(0.0, 0.0), (R, 0.0), (R * 1.012, 0.010), (R, h * 0.6), (R * 0.995, h - 0.010), (R * 0.965, h), (R * 0.5, h + 0.001), (0.0, h + 0.001)]
    lathe("te_bcb", prof, m["te_ice"], e, (0, 0, 0.008), 96)
    lathe("te_bcp", [(0.0, 0.010), (0.155, 0.012), (0.168, 0.020), (0.170, 0.018), (0.155, 0.006), (0.0, 0.004)], m["te_plate"], e, (0, 0, -0.004), 96)
    r = np.random.default_rng(8)
    sprinkles(m, e, lambda: (lambda q, a: (q * C(a), q * S(a), h + 0.0105))(R * 0.92 * math.sqrt(r.random()), r.uniform(0, 2 * PI)), 420, 9)
    side = lambda: (lambda a, z: (R * 1.012 * C(a), R * 1.012 * S(a), z))(r.uniform(0, 2 * PI), 0.012 + 0.028 * r.random() ** 1.8)    # noqa: E731
    sprinkles(m, e, side, 420, 10)
    for i in range(14):                                         # little balls round the rim
        a = 2 * PI * i / 14
        lathe("te_bcr", [(0.0, 0.0), (0.012, 0.004), (0.0145, 0.012), (0.010, 0.022), (0.0, 0.026)], m["te_choc"], e, (R * 0.86 * C(a), R * 0.86 * S(a), h + 0.008), 20)
    w = []
    for i in range(6):
        a = 2 * PI * i / 6 + 0.3
        x, y = 0.058 * C(a), 0.058 * S(a)
        lathe("te_bca", [(0.0, 0.0), (0.0040, 0.0), (0.0040, 0.056), (0.0, 0.058)], m["te_wax" if i % 2 else "te_mint"], e, (x, y, h + 0.008), 14)
        D.tube("te_bcw", [V3((x, y, h + 0.064)), V3((x, y, h + 0.071))], 0.0007, m["te_black"], e)
        w.append(V3((x, y, h + 0.071)))
    return e, w


class Flames:
    """Six small flames. set(places, t, cam, on)"""

    def __init__(self, m, n=6):
        fm, self.k = V.emit("te_fl", (1.0, 0.60, 0.18), 6.0)
        self.o = [lathe("te_flm", [(0.0004, -0.003), (0.0034, 0.002), (0.0046, 0.008), (0.0038, 0.016), (0.0018, 0.025), (0.0001, 0.032)], fm, None, (0, 0, 0), 16) for _ in range(n)]
        for o in self.o:
            o.visible_shadow = o.visible_diffuse = False
        self.h = HU.halo("te_flh", (1.0, 0.56, 0.22))
        self.li = BZ.lamp("te_fli", "POINT", (1.0, 0.62, 0.30), 0.0, 0.05)
        self.set()

    def set(self, at=None, t=0.0, cam=(0, 0, 0), on=1.0, e=2.6, lean=0.0):
        for i, o in enumerate(self.o):
            o.matrix_world = FAR if at is None else tr(at[i]) @ rot(lean + 0.07 * S(7 * t + 2 * i), 4, "X") @ rot(0.06 * S(5.3 * t + i), 4, "Y") @ Matrix.Diagonal((1, 1, 1 + 0.12 * S(9.7 * t + 3 * i), 1))
        if at is None:
            self.li.data.energy = 0.0
            return self.h((0, 0, -300), cam, 1, 0)
        c = sum(at, V3()) / len(at) + V3((0, 0, 0.03))
        self.li.location, self.li.data.energy = c, e * on * (1 + 0.05 * S(9 * t))
        self.h(tuple(c), cam, 0.24, 0.30 * on)


# ---------------------------------------------------------------- beds
class Cot(MU.Bed):
    """An iron bed along x, the head at -x, a child in it or not. which 0 mine, 1 hers."""

    def __init__(self, m, which):
        super().__init__(dict(m, mu_iron=m["te_steel" if which else "mu_iron"], mu_sheet=m["te_sheet"]))
        self.which = which
        x, y = BED[which]
        self.X = tr((x, y, 0)) @ rot(PI / 2, 4, "Z")
        n, q = 46, 13                                           # one flat pillow, with a dent where the head lies
        u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n))
        R = (1 - np.abs(u) ** 6) ** 0.5 * (1 - np.abs(v) ** 6) ** 0.5
        px, py = 0.345 * u * (1 - 0.06 * (1 - v ** 2)), 1.955 + 0.225 * v * (1 - 0.06 * (1 - u ** 2))
        wr = 0.0035 * V.nz((u * 3.1).ravel(), (v * 3.1).ravel(), 1.0, 5 + which).reshape(u.shape)
        zt = 0.628 + 0.068 * R + wr - 0.058 * np.exp(-((px / 0.105) ** 2 + ((py - 1.955) / 0.105) ** 2) ** 1.4)
        zb = 0.628 - 0.066 * R
        F_ = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
        self.kis = E.solid("te_kis", np.concatenate([np.stack([px, py, zt], 2).reshape(-1, 3), np.stack([px, py, zb], 2).reshape(-1, 3)]), F_ + [tuple(n * n + i for i in reversed(f)) for f in F_], m["te_sheet"], self.root)
        self.all.append(self.kis)
        self.root.matrix_world = self.X
        self.q.data.materials[0] = m["te_pinkq" if which else "te_plaid"]
        self.q.data.attributes["sq"].data.foreach_set("vector", np.stack([self.u * 6.2 + 0.5, self.v * 9.0 + 0.5, 0 * self.u], 2).astype(np.float32).ravel())

    def set(self, on=True, full=1.0, top=1.36, breath=0.0, feet=(), belly=0.0, k=0.74):
        """feet: places (x across, y along, how deep) that press into it. belly: how full I am. k: how long the sleeper is."""
        show(self.all, on)
        if not on:
            return
        s, y = self.u * 0.78, 0.17 + (top - 0.17) * self.v

        def surf(s, y, up):
            q = np.where(np.abs(s) < 0.49, s, np.sign(s) * (0.49 + 0.045 * np.sin(np.clip((np.abs(s) - 0.49) / 0.29, 0, 1) * PI / 2) + 0.012 * np.sin(11 * y + 3 * s)))
            yy = np.minimum(1.54 - (1.54 - y) / k, 1.17)        # a child is shorter: the feet lie further up; and it lies flat
            flat = 0.575 + 0.006 * np.sin(9 * np.clip(s, -0.49, 0.49) + 4 * y)
            z = flat + 0.80 * full * (MU.bedcloth(np.clip(s, -0.49, 0.49) / 0.86, yy, 1.0) - MU.bedcloth(np.clip(s, -0.49, 0.49) / 0.86, yy, 0.0)) * _sm((yy - 0.17) / 0.12)
            z = z + belly * 0.115 * np.exp(-((y - 1.17) / 0.155) ** 2 - (s / 0.165) ** 2)
            z = z - np.maximum(0, np.abs(s) - 0.485) * 0.96
            for fx, fy, dp in feet:
                d = np.hypot((s - fx) / 0.060, (y - fy) / 0.125)
                z = z - dp * np.exp(-np.maximum(0, d - 0.75) ** 2 / 0.55) + 0.10 * dp * np.exp(-((d - 2.0) / 0.45) ** 2)
            z = z + 0.004 * V.nz((q * 6).ravel(), (y * 6).ravel(), 1.0, 3).reshape(q.shape) + up + breath * 0.008 * np.exp(-((y - 1.28) / 0.2) ** 2 - (q / 0.2) ** 2)
            return np.stack([q, y, z], 2)
        for o in self.pil:
            o.hide_render = o.hide_viewport = True
        if hasattr(self, "kis"):
            self.kis.hide_render = self.kis.hide_viewport = False
        self.surf = lambda a, b, up=0.0: surf(np.array([[float(a)]]), np.array([[float(b)]]), up)[0, 0]
        self.q.data.vertices.foreach_set("co", surf(s, y, 0.0).astype(np.float32).ravel()), self.q.data.update()
        u, v = np.meshgrid(np.linspace(-1, 1, self.N), np.linspace(0, 1, 12))
        yy = top + 0.012 - 0.15 * v
        self.f.data.vertices.foreach_set("co", surf(u * 0.775, yy, 0.017 * np.minimum(1, v * 8) + 0.004).astype(np.float32).ravel()), self.f.data.update()


# ---------------------------------------------------------------- she
def clawfoot(par, s, m, name="el_ft"):
    """A long bare foot to -Y, five nails that have never been cut. The nails touch the ground first."""
    e = H.empty(name, par)
    B.foot(e, s, m["el_skin"], m["el_nail"], toes=0.013)
    for o in list(e.children):
        if o.name.startswith("w_toenail"):
            bpy.data.objects.remove(o)
    tips = []
    for k in range(5):
        i = k if s > 0 else 4 - k
        x, L, r = s * 0.006 + (k - 2) * 0.0145, (0.040, 0.041, 0.037, 0.032, 0.026)[i] + 0.013, (0.0112, 0.0084, 0.0080, 0.0076, 0.0072)[i]
        y0 = -0.118 + 0.0045 * i
        ln = (0.074, 0.070, 0.064, 0.058, 0.050)[i]
        x1, w0 = x * 1.09, r * 0.80
        side = 0.006 * (k - 2) + 0.004 * s * (1 if i % 2 else -1)
        P = D.bez([V3((x1, y0 - L * 0.72, 0.0190)), V3((x1, y0 - L - 0.004, 0.0215)), V3((x1 + side * 0.4, y0 - L - ln * 0.45, 0.0210)), V3((x1 + side, y0 - L - ln * 0.88, 0.0100)), V3((x1 + side * 1.3, y0 - L - ln, -0.0010))], 22)
        rows = []
        for j, c in enumerate(P):
            u = j / 22
            w, t_ = w0 * float(np.interp(u, (0, 0.2, 0.7, 1.0), (0.92, 1.0, 0.74, 0.16))), 0.0022 * float(np.interp(u, (0, 0.8, 1), (1, 0.95, 0.4)))
            d = (P[min(j + 1, 22)] - P[max(j - 1, 0)]).normalized()
            up = V3((1, 0, 0)).cross(d).normalized() * -1
            if up.z < 0:
                up = -up
            rows.append([tuple(c + V3((1, 0, 0)) * w * C(a) + up * (t_ * S(a) - 0.0034 * (C(a) ** 2) * (w / w0))) for a in [2 * PI * q / 20 for q in range(20)]])
        D.loft(name + "_claw", rows, m["el_nail"], e)
        tips.append(V3(P[-1]))
    return e, tips


class Ela:
    """Tall and thin, in a torn grey dress, her hair down to the hips on every side: nobody has seen a face.
    pose(M, feet=((x, y, z, pitch), …) in her own frame, bow, sway, wind). She looks to -Y."""

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("el_root")
        self.ft = [clawfoot(None, s, m)[0] for s in (-1, 1)]
        self.K, self.n = 90, 96
        k, n = self.K, self.n
        self.F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)]
        self.o = E.solid("el_dressm", np.zeros((k * n, 3)), self.F, m["el_dress"], r)
        g = np.random.default_rng(5)
        self.rag = np.convolve(np.tile(g.uniform(0, 1, n), 3), (0.25, 0.5, 0.25), "same")[n:2 * n]
        self.shin = [E.solid("el_shin", np.zeros((24 * 20, 3)), [(j * 20 + i, j * 20 + (i + 1) % 20, (j + 1) * 20 + (i + 1) % 20, (j + 1) * 20 + i) for j in range(23) for i in range(20)], m["el_skin"], None) for _ in range(2)]
        self.arm = [E.solid("el_armo", np.zeros((30 * 20, 3)), [(j * 20 + i, j * 20 + (i + 1) % 20, (j + 1) * 20 + (i + 1) % 20, (j + 1) * 20 + i) for j in range(29) for i in range(20)], m["el_skin"], None) for _ in range(2)]
        self.hand = [B.Hand(f"el_h{i}", m["el_skin"], m["el_nail"], s, 1.02, 1.30, 0.80, 0.16, arm=0.06) for i, s in enumerate((-1, 1))]
        nh = 2600                                               # hair: from the crown over the head and down
        a = g.uniform(0, 2 * PI, nh)
        self.ha, self.hl, self.hr, self.hp = a, g.uniform(0.60, 0.95, nh), g.uniform(0.86, 1.10, nh), g.uniform(0, 2 * PI, nh)
        self.nh = nh
        self.hair = None
        self.hw = np.interp(np.linspace(0, 1, 22), (0, 0.7, 1), (0.0022, 0.0021, 0.0008))
        self._hair(np.zeros((nh, 22, 3)))
        self.hide()

    def _hair(self, P):
        if self.hair is None:
            self.hair = E.ribbons("el_hairo", np.random.default_rng(1).normal(size=P.shape), self.hw, self.m["el_hair"], self.root)
            self.hv = len(self.hair.data.vertices)
            return
        d = np.gradient(P, axis=1)
        out = P - np.array((0, 0, 0))[None, None]
        out[:, :, 2] = 0
        s_ = np.cross(d, out)
        s_ /= np.linalg.norm(s_, axis=2)[:, :, None] + 1e-9
        w = self.hw[None, :, None]
        self.hair.data.vertices.foreach_set("co", np.stack([P - s_ * w, P + s_ * w], 2).astype(np.float32).ravel())
        self.hair.data.update()

    def objs(self):
        return [self.o, self.hair] + self.shin + self.arm + [q for e in self.ft for q in fam(e) if q.type != "EMPTY"] + [q for h in self.hand for q in fam(h.root) if q.type != "EMPTY"]

    def hide(self):
        show(self.objs(), False)

    def pose(self, M, feet=((-0.085, 0, 0, 0), (0.085, 0, 0, 0)), bow=0.30, sway=0.0, wind=(0.0, 0.0), t=0.0, reach=None, hem=0.40, hair=True, top=1.60):
        show(self.objs(), True)
        self.root.matrix_world = M
        k, n = self.K, self.n
        a = 2 * PI * np.arange(n) / n
        fx = [V3(f[:3]) for f in feet]
        mid = (fx[0] + fx[1]) / 2
        u = np.linspace(0, 1, k)[:, None]                       # 0 the hem, 1 the neck
        zz = hem + (top - 0.18 - hem) * u + (0.085 * (self.rag[None] - 0.5) + 0.03 * np.sin(5 * a)[None]) * (1 - u) ** 6
        w = np.interp(u, (0, 0.30, 0.52, 0.70, 0.90, 1.0), (0.255, 0.205, 0.150, 0.165, 0.150, 0.060))
        d = np.interp(u, (0, 0.30, 0.52, 0.70, 0.90, 1.0), (0.205, 0.165, 0.112, 0.118, 0.105, 0.058))
        fold = 1 + (0.085 * np.sin(9 * a[None] + 2.5 * u + 0.5 * np.sin(1.1 * t)) + 0.05 * np.sin(17 * a[None] + 3 * u)) * (1 - u) ** 0.8
        lx = np.interp(u, (0, 0.45, 1), (mid.x, 0.35 * mid.x, 0)) + sway * u
        bk = lambda q: -bow * 0.95 * np.maximum(0, q - 0.42) ** 1.5 * 1.35    # noqa: E731  bent forward from the hips
        ly = np.interp(u, (0, 0.45, 1), (mid.y, 0.30 * mid.y, 0)) + bk(u)
        gust = (1 - u) ** 1.6
        x = lx + w * np.cos(a)[None] * fold + gust * (wind[0] * 0.20 + 0.03 * np.sin(2.3 * t + 3 * a[None]))
        y = ly + d * np.sin(a)[None] * fold + gust * (wind[1] * 0.20 + 0.03 * np.sin(1.9 * t + 2 * a[None] + 1))
        for i, f in enumerate(fx):                              # a knee pushes the cloth
            fr = np.exp(-((a[None] - (-PI / 2 + (0.45 if i else -0.45)) % (2 * PI) + PI) % (2 * PI) - PI) ** 2 / 0.35) * np.exp(-((u - 0.18) / 0.20) ** 2)
            y = y + fr * np.minimum(0.0, f.y - mid.y) * 0.55
        zz = zz - 0.10 * bow * np.maximum(0, u - 0.45) ** 1.3 * 1.2
        self.o.data.vertices.foreach_set("co", np.stack([x, y, zz], 2).astype(np.float32).ravel()), self.o.data.update()
        bend = lambda q: V3((float(np.interp(q, (0, 1), (0, 1))) * sway, float(bk(np.array(q))), hem + (top - 0.18 - hem) * q - 0.12 * bow * max(0, q - 0.45) ** 1.3))    # noqa: E731
        for i, (e, f) in enumerate(zip(self.ft, feet)):         # feet and shins up into the dress
            Mf = M @ tr(f[:3]) @ (rot(f[4], 4, "Z") if len(f) > 4 else Matrix()) @ tr((0, -0.15, 0)) @ rot(f[3], 4, "X") @ tr((0, 0.15, 0))
            e.matrix_world = Mf
            an = Mf @ V3((0, 0.031, 0.20))
            kn = M @ V3((0.075 * (1 if i else -1) + mid.x * 0.5, min(0, f[1]) * 0.45 - 0.02, 0.50))
            hp = M @ V3((0.075 * (1 if i else -1), 0.0, 0.88))
            pts = D.bez([an, an.lerp(kn, 0.5), kn, kn.lerp(hp, 0.6), hp], 23)
            self._tube(self.shin[i], pts, 20, np.interp(np.linspace(0, 1, 24), (0, 0.25, 0.5, 1), (0.0255, 0.0330, 0.0370, 0.045)))
        nk = bend(1.0)
        hc = nk + V3((0, -0.085 * bow / 0.3, 0.095))            # the head hangs
        self.hc = M @ hc
        for i, h in enumerate(self.hand):
            s = 1 if i else -1
            sh = bend(0.93) + V3((s * 0.150, 0.010, -0.020))
            if reach and reach[i] is not None:
                G = reach[i]
            else:
                G = M @ B.grip(sh + V3((s * 0.045 + 0.015 * S(1.3 * t + i), -0.10 - 0.05 * S(1.0 * t + 2 * i), -0.62)), V3((s * 0.05, -0.16, -0.98)), V3((-s * 0.95, -0.20, 0.0)))
            h.set((0.42, 0.50, 0.55, 0.62), 0.35), h.place(G)
            wr, sw = G.translation, M @ sh
            el = (sw + wr) / 2 + (M.to_3x3() @ V3((s * 0.10, 0.09, 0.0))) * (0.6 if not (reach and reach[i]) else 1.0)
            pts = D.bez([sw, sw.lerp(el, 0.7), el, el.lerp(wr, 0.6), G @ V3((0, 0, -0.05)), G @ V3((0, 0, -0.012))], 29)
            self._tube(self.arm[i], pts, 20, np.interp(np.linspace(0, 1, 30), (0, 0.3, 0.5, 0.75, 1), (0.036, 0.031, 0.029, 0.024, 0.0205)))
        show([self.hair], hair)
        if hair:
            v = np.linspace(0, 1, 22)[None]
            ca, sa = np.cos(self.ha)[:, None], np.sin(self.ha)[:, None]
            over = np.minimum(1, v / 0.22)
            R = 0.098 * np.sin(over * PI / 2) * self.hr[:, None]
            f = np.maximum(0, v - 0.22) / 0.78
            R = R + (0.030 + 0.035 * np.sin(3 * self.ha[:, None] + self.hp[:, None] * 0.2)) * f
            zc = hc.z + 0.118 * np.cos(over * PI / 2) - f * self.hl[:, None]
            bx_ = float(hc.y) + 0.10 * f * (sa > 0) - 0.02 * f * (sa < 0)
            P = np.stack([hc.x + R * ca * 0.95 + (0.10 * wind[0] + 0.02 * np.sin(1.7 * t + self.hp[:, None])) * f ** 1.5, bx_ + R * sa * 1.08 + (0.10 * wind[1] + 0.02 * np.sin(1.3 * t + self.hp[:, None] * 2)) * f ** 1.5,
                          zc + 0 * ca], 2)
            self._hair(P)
        return self

    def _tube(self, o, pts, n, r):
        q, side, k = [], None, len(pts)
        a = 2 * PI * np.arange(n) / n
        for j, c in enumerate(pts):
            d = (pts[min(j + 1, k - 1)] - pts[max(j - 1, 0)]).normalized()
            side = (side - d * side.dot(d)).normalized() if side else (V3((1, 0.02, 0)) - d * d.x).normalized()
            b = d.cross(side)
            q.append(np.array(c)[None] + float(r[j]) * (np.cos(a)[:, None] * np.array(side)[None] + np.sin(a)[:, None] * np.array(b)[None]))
        o.data.vertices.foreach_set("co", np.concatenate(q).astype(np.float32).ravel()), o.data.update()


# ---------------------------------------------------------------- the children
def myarm(m, name="my_", s=1):
    return BY.Aermel(name, dict(m, boyskin=m["te_me"], nnail=m["te_nail"], pyj=m["te_pj"], pyja=m["te_pjr"], band_=m["te_pjr"]), s)


def bia(m, name="bia"):
    """She is six: two plaits, a fringe, yellow pyjamas with dots."""
    return SL.pupil(dict(m, te_hand=m["te_bia"]), name, 0.66, "te_bia", "te_hand", "te_nail", "te_bhair", "girl", "te_bp", "te_bp", "shoe_w", iris="te_biris")


def partyhat(m, head):
    e = H.empty("te_hat", head, (0.012, 0.018, 0.092))
    e.rotation_euler = (-0.10, 0.12, 0)
    lathe("te_hatc", [(0.062, 0.0), (0.0015, 0.165)], m["te_party"], e, (0, 0, 0), 48, False).modifiers.new("t", "SOLIDIFY").thickness = 0.002
    r, L = np.random.default_rng(3), []
    for _ in range(420):
        d = r.normal(size=3)
        d /= np.linalg.norm(d)
        L.append([tuple(np.array((0, 0, 0.170)) + d * 0.026 * u) for u in (0, 0.5, 1)])
    E.ribbons("te_hatp", np.array(L), np.array((0.0012, 0.0012, 0.0008)), m["te_pom"], e)
    return e


def smears(m, h):
    """Chocolate all round her mouth, on the skin itself. h: her head."""
    o = next(q for q in fam(h.root) if q.name.endswith("_skin"))
    me = o.data
    P = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", P)
    P = P.reshape(-1, 3)
    x, y, z = P.T
    ring = 0 * x                                                # smudges: both corners of the mouth, the chin, a cheek, the tip of the nose
    for bx_, bz, rx, rz, tn in ((0.029, -0.063, 0.016, 0.0105, 0.5), (-0.030, -0.066, 0.016, 0.0115, -0.4), (0.010, -0.088, 0.013, 0.0065, 0.1), (0.055, -0.045, 0.018, 0.0055, 0.7), (0.059, -0.058, 0.015, 0.0045, 0.7), (-0.003, -0.018, 0.008, 0.0065, 0.0), (-0.053, -0.049, 0.007, 0.005, 0.0)):
        u, v = (x - bx_) * C(tn) + (z - bz) * S(tn), -(x - bx_) * S(tn) + (z - bz) * C(tn)
        ring = np.maximum(ring, 1.10 - 0.5 * np.hypot(u / rx, v / rz))
    at = me.attributes.get("choc") or me.attributes.new("choc", "FLOAT", "POINT")
    at.data.foreach_set("value", (np.clip(ring, 0, 1) * (y < 0)).astype(np.float32))
    mt = me.materials[0].copy()
    nt = mt.node_tree
    N, K_ = nt.nodes, nt.links
    p = next(q for q in N if q.type == "BSDF_PRINCIPLED")
    A_, C_, N_, M1, R_, X_ = (N.new("ShaderNode" + q) for q in ("Attribute", "TexCoord", "TexNoise", "Math", "MapRange", "Mix"))
    A_.attribute_name, N_.inputs["Scale"].default_value, N_.inputs["Detail"].default_value = "choc", 62.0, 3.0
    M1.operation = "MULTIPLY_ADD"                               # soft map plus noise, then a hard edge
    M1.inputs[1].default_value, X_.data_type = 0.95, "RGBA"
    K_.new(C_.outputs["Object"], N_.inputs["Vector"]), K_.new(N_.outputs["Fac"], M1.inputs[0]), K_.new(A_.outputs["Fac"], M1.inputs[2]), K_.new(M1.outputs[0], R_.inputs["Value"])
    R_.inputs["From Min"].default_value, R_.inputs["From Max"].default_value = 0.98, 1.10
    base = p.inputs["Base Color"]
    a_, b_, out = [q for q in X_.inputs if q.type == "RGBA"][0], [q for q in X_.inputs if q.type == "RGBA"][1], [q for q in X_.outputs if q.type == "RGBA"][0]
    if base.links:
        K_.new(base.links[0].from_socket, a_)
    else:
        a_.default_value = base.default_value
    b_.default_value = (0.210, 0.088, 0.040, 1)
    K_.new(R_.outputs[0], X_.inputs[0]), K_.new(out, base)
    me.materials[0] = mt
    return o


SHL = [(0.050, -0.128), (0.058, -0.134), (0.066, -0.146), (0.094, -0.160), (0.128, -0.178), (0.146, -0.205), (0.146, -0.240), (0.130, -0.290), (0.100, -0.330)]     # neckline and shoulders of a child


class Sleeper:
    """Bia asleep: head, loose plaits on the pillow, one arm over the blanket with the fork still in it."""

    def __init__(self, m):
        r = self.root = H.empty("te_sleep")
        self.neck = H.empty("te_sln", r)
        self.neck.scale = (0.95,) * 3
        self.h = VAN.Head("slb", dict(m, sky=m["te_bia"], te_bhair=m["te_bhair"]), self.neck, "te_bhair", "plait", "te_biris", False)
        self.sm = smears(m, self.h)
        lathe("te_slnk", [(0.046, -0.24), (0.042, -0.18), (0.040, -0.12), (0.042, -0.07)], m["te_bia"], self.neck, (0, 0.022, 0), 36, False)
        lathe("te_slco", SHL, m["te_bp"], self.neck, (0, 0, 0), 56, False).scale = (1.0, 0.62, 1.0)
        for s in (-1, 1):                                       # plaits that lie down
            P = D.bez([V3((s * 0.078, 0.030, -0.045)), V3((s * 0.112, -0.005, -0.095)), V3((s * 0.108, -0.066, -0.155)), V3((s * 0.092, -0.106, -0.215)), V3((s * 0.080, -0.104, -0.300))], 60)
            for k in range(3):
                q = [p + V3((0.0088 * (1 - 0.35 * i / 60) * C(2 * PI * (i / 60 * 5.5 + k / 3)), 0.0080 * S(2 * PI * (i / 60 * 5.5 + k / 3)), 0.0030 * S(4 * PI * (i / 60 * 5.5 + k / 3)))) for i, p in enumerate(P)]
                D.tube("te_slp", q, 0.0098, m["te_bhair"], self.neck)
            lathe("te_slt", [(0.007, -0.008), (0.0175, -0.005), (0.0175, 0.005), (0.007, 0.008)], m["te_bpr"], self.neck, (s * 0.081, -0.104, -0.292), 24, False)
            for q in (-1, 1):                                   # a small bow
                o = lathe("te_slb", [(0.0, -0.019), (0.008, -0.015), (0.0125, -0.004), (0.009, 0.010), (0.0, 0.019)], m["te_bpr"], self.neck, (0, 0, 0), 20)
                o.matrix_local = tr((s * 0.081 + q * 0.019, -0.119, -0.292)) @ rot(q * 1.35, 4, "Y") @ Matrix.Diagonal((1, 0.45, 1, 1))
        self.arm = BY.Aermel("sla_", dict(m, boyskin=m["te_bia"], nnail=m["te_nail"], pyj=m["te_bp"], pyja=m["te_bp"], band_=m["te_bpr"]), 1)
        self.fork = cutlery(m, "fork")
        self.hide()

    def lie(self, turn=0.30, smile=0.5, lids=0.0, jaw=0.0, fork=True, drop=0.0):
        """On her back in her bed, her face turned to the room."""
        show(self.objs(), True)
        x, y = BED[1]
        M = tr((x - 1.945, y, 0.758 - drop)) @ rot(PI / 2, 4, "Z") @ rot(-1.34, 4, "X")
        self.root.matrix_world = M
        self.h.set(-turn, 0.05, 0.10, (0, 0), lids, jaw, smile)
        self.neck.rotation_euler = (0, 0, 0)
        G = B.grip((x - 1.60, y - 0.330, 0.655), (-0.93, 0.30, 0.10), (0.05, 0.16, 0.98))     # the hand sleeps beside her face, the fork in it
        self.arm.set((0.95, 1.0, 1.04, 1.08), 0.80)
        self.arm.place(G, (x - 1.70, y - 0.125, 0.720), (0.95, -0.55, -0.05), 0.200)
        show([o for o in fam(self.fork) if o.type != "EMPTY"], fork)
        c = G @ V3((0, -0.034, 0.068))
        self.fork.matrix_world = tr(c) @ V3((-0.42, -0.86, 0.28)).to_track_quat("Y", "Z").to_matrix().to_4x4() @ tr((0, 0.018, 0))

    def objs(self):
        return [o for q in (self.root, self.h.root, self.fork) for o in fam(q) if o.type != "EMPTY"] + self.arm.objs()

    def hide(self):
        show(self.objs(), False)
        self.arm.place()


class Boy:
    """Me from outside, asleep or awake in my bed: a dark mop, the collar of my pyjamas. lie(on, lids)"""

    def __init__(self, m):
        r = self.root = H.empty("te_boy")
        self.neck = H.empty("te_boyn", r)
        self.neck.scale = (1.00,) * 3
        self.h = VAN.Head("byh", dict(m, sky=m["te_me"], te_bhair=m["te_bhair"]), self.neck, "te_bhair", "boy", "te_biris", False)
        lathe("te_bynk", [(0.050, -0.24), (0.046, -0.18), (0.044, -0.12), (0.046, -0.07)], m["te_me"], self.neck, (0, 0.022, 0), 36, False)
        lathe("te_bysh", SHL, m["te_pj"], self.neck, (0, 0, 0), 56, False).scale = (1.06, 0.62, 1.06)
        lathe("te_bycol", [(0.080, -0.27), (0.066, -0.215), (0.062, -0.185), (0.055, -0.190)], m["te_pjr"], self.neck, (0, 0.022, 0), 40, False)
        self.lie(False)

    def objs(self):
        return [o for q in (self.root, self.h.root) for o in fam(q) if o.type != "EMPTY"]

    def lie(self, on=True, lids=0.0, turn=0.25, gaze=(0, 0)):
        show(self.objs(), on)
        if on:
            x, y = BED[0]
            self.root.matrix_world = tr((x - 1.945, y, 0.765)) @ rot(PI / 2, 4, "Z") @ rot(-1.30, 4, "X")
            self.h.set(-turn, 0.04, 0.0, gaze, lids, 0.0, 0.0)


class Belly:
    """Looking down at myself at the table: striped pyjamas, buttons that hold on for dear life. set(M, k)"""

    def __init__(self, m):
        r = self.root = H.empty("te_belly")
        self.n, self.k_ = 96, 60
        n, k = self.n, self.k_
        self.o = E.solid("te_bel", np.zeros((n * k, 3)), [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)], m["te_pj"], r)
        self.b = []
        for z in (0.03, 0.115, 0.200):
            q = lathe("te_belb", [(0.0, 0.0035), (0.004, 0.0030), (0.0085, 0.0045), (0.0095, 0.0025), (0.0085, 0.0), (0.0, 0.0)], m["te_plate"], r, (0, 0, 0), 24)
            self.b.append((q, z))
        self.gap = E.solid("te_belg", np.zeros((24, 3)), [tuple(range(24))], m["te_me"], r, False)
        self.set()

    def _p(self, a, z, k):
        """Surface of the shirt: a round the body (0 = straight ahead, +Y), z over the lap."""
        u = np.clip((np.asarray(z) + 0.02) / 0.42, 0, 1)
        w = np.interp(u, (0, 0.15, 0.45, 0.75, 1.0), (0.120, 0.160, 0.168, 0.148, 0.130)) * (0.92 + 0.10 * k)
        d = np.interp(u, (0, 0.10, 0.30, 0.48, 0.75, 1.0), (0.075, 0.120 + 0.040 * k, 0.130 + 0.085 * k, 0.122 + 0.070 * k, 0.100 + 0.015 * k, 0.085))
        f = 0.004 * np.sin(7 * a + 14 * u) * (1 - 0.8 * k)
        v = np.clip((u - 0.42) / 0.58, 0, 1)                    # the chest goes back, under my chin
        return np.stack([(w + f) * np.sin(a), (d + f) * np.cos(a) - 0.33 * v ** 1.35, np.broadcast_to(np.asarray(z, float), np.shape(a)) + 0 * a + 0.05 * v], -1)

    def set(self, M=None, k=1.0):
        show([o for o in fam(self.root) if o.type == "MESH"], M is not None)
        if M is None:
            return
        self.root.matrix_world = M
        a, z = np.meshgrid(2 * PI * np.arange(self.n) / self.n, np.linspace(-0.02, 0.40, self.k_))
        self.o.data.vertices.foreach_set("co", self._p(a, z, k).astype(np.float32).ravel()), self.o.data.update()
        at = lambda a, z: V3(self._p(np.array(float(a)), float(z), k).tolist())    # noqa: E731
        for q, z0 in self.b:
            p, pz = at(0.0, z0), at(0.0, z0 + 0.01)
            nn = V3((1, 0, 0)).cross(pz - p).normalized()
            nn = nn if nn.y > 0 else -nn
            q.matrix_local = tr(p + nn * 0.001) @ nn.to_track_quat("Z", "Y").to_matrix().to_4x4()
        P = []                                                  # between two buttons the cloth gapes
        for i in range(24):
            f = 2 * PI * i / 24
            p = at(0.055 * k * S(f) * abs(S(f)) ** 0.3, 0.157 + 0.030 * C(f))
            P.append(tuple(p + V3((0, 0.0012, 0.0004))))
        self.gap.data.vertices.foreach_set("co", np.array(P, np.float32).ravel()), self.gap.data.update()


def melt(m, keys=("el_dress", "el_skin", "el_nail", "el_hair")):
    """Lets her go thin: returns a function of 0 (there) .. 1 (gone)."""
    S_ = []
    for k in keys:
        nt = m[k].node_tree
        out = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL")
        src = out.inputs["Surface"].links[0].from_socket
        mx, tb = nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeBsdfTransparent")
        nt.links.new(src, mx.inputs[1]), nt.links.new(tb.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], out.inputs["Surface"])
        mx.inputs[0].default_value = 0.0
        S_.append(mx.inputs[0])

    def go(k):
        for q in S_:
            q.default_value = k
    return go


def bunting(m, y=YB - 0.05):
    """Paper flags over the sink for her birthday."""
    r = H.empty("te_bunt")
    P = lambda u: V3((1.10 + 2.5 * u, y, 2.16 - 0.17 * S(PI * ((2 * u) % 1.0))))    # noqa: E731
    D.tube("te_buntl", [P(i / 60) for i in range(61)], 0.0022, m["te_sheet"], r)
    for i in range(18):
        p, q = P((i + 0.16) / 18), P((i + 0.84) / 18)
        c = (p + q) / 2 + V3((0, -0.004 - 0.006 * (i % 2), -0.135))
        E.solid("te_flag", [tuple(p + V3((0, -0.003, 0))), tuple(q + V3((0, -0.003, 0))), tuple(c)], [(0, 1, 2)], m[("te_bpr", "te_ban", "te_mint", "te_blue")[i % 4]], r, False)
    return r


# ---------------------------------------------------------------- the blanket with ten holes
class Holes:
    """Her blanket, held up. Ten small holes in two bows of five. set(M, t, k): origin at the middle of the top edge, hangs down -z, faces -Y."""
    SPOT = [(sg * (0.082 + 0.0) + (i - 2) * 0.036 * 1.0, -0.335 - 0.020 * (1 - ((i - 2 + 0.6 * sg) / 2.6) ** 2)) for sg in (-1, 1) for i in range(5)]

    def __init__(self, m):
        n, k = 330, 300
        W_, L_ = 1.10, 1.00
        x, z = np.meshgrid(np.linspace(-W_ / 2, W_ / 2, n), np.linspace(0, -L_, k))
        self.x, self.z = x, z
        g = np.random.default_rng(2)
        keep = np.ones(x.shape, bool)
        self.sp = []
        for i, (cx, cz) in enumerate(self.SPOT):
            cx = cx * 1.0 + (0.030 if cx > 0 else -0.030)
            a = np.arctan2(z - cz, x - cx)
            r = np.hypot((x - cx) / 0.0082, (z - cz) / 0.0125) / (1 + 0.14 * np.sin(3 * a + i) + 0.10 * np.sin(5 * a + 2 * i))
            keep &= r > 1.0
            self.sp.append((cx, cz))
        idx = np.arange(n * k).reshape(k, n)
        ok = keep[:-1, :-1] & keep[1:, :-1] & keep[:-1, 1:] & keep[1:, 1:]
        F = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], 2)[ok]
        self.r = H.empty("te_holes")
        self.o = E.solid("te_holed", np.stack([x, 0 * x, z], 2).reshape(-1, 3), F.tolist(), m["te_pinkq"], self.r)
        self.o.data.attributes.new("sq", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.stack([x / 0.125 + 0.5, z / 0.125 + 0.5, 0 * x], 2).astype(np.float32).ravel())
        self.o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        L = []
        for cx, cz in self.sp:                                  # frayed threads
            for _ in range(26):
                a = g.uniform(0, 2 * PI)
                p = np.array((cx + 0.0088 * C(a), -0.004, cz + 0.0132 * S(a)))
                q = np.array((-C(a) * 0.0050 + g.normal() * 0.003, -0.002 + g.normal() * 0.002, -S(a) * 0.0060 + g.normal() * 0.003 - 0.002))
                L.append([tuple(p + q * u) for u in (0, 0.5, 1.0)])
        self.fr = E.ribbons("te_fray", np.array(L), np.array((0.00045, 0.00040, 0.00025)), m["te_bpr"], self.r)
        self.fr.modifiers.new("n", "NODES") if False else None
        self.L = np.array(L)
        self.set()

    def wave(self, x, z, t):
        k = np.clip(-z / 0.4, 0, 1)
        return 0.012 * np.sin(9 * x + 0.9 * t) * (0.4 + 0.6 * k) + 0.020 * np.sin(5 * x - 3 * z + 1.3 + 0.6 * t) * k + 0.05 * (np.abs(x) / 0.5) ** 2 * (1 - 0.6 * k)

    def set(self, M=None, t=0.0):
        show([self.o, self.fr], M is not None)
        if M is None:
            return
        self.r.matrix_world = M
        self.o.data.vertices.foreach_set("co", np.stack([self.x, self.wave(self.x, self.z, t), self.z], 2).astype(np.float32).ravel()), self.o.data.update()
        self.fr.location = (0, float(self.wave(np.array(0.0), np.array(-0.33), t)), 0)

    def at(self, i, t=0.0):
        """Where hole i is, in the world."""
        cx, cz = self.sp[i]
        return self.r.matrix_world @ V3((cx, float(self.wave(np.array(cx), np.array(cz), t)), cz))


# ---------------------------------------------------------------- outside
def gz(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = np.maximum(0, np.hypot(np.maximum(0, np.abs(x + 0.8) - 6.4), np.maximum(0, np.abs(y) - 3.0)))
    return -0.12 + 0.30 * V.nz(x, y, 0.16, 3) * _sm(d / 5) + 0.02 * V.nz(x, y, 1.3, 2)


class Out:
    """The yard behind the house, banana plants, hills. set(on)"""

    def __init__(self, m, rng):
        r = self.root = H.empty("te_out")
        V.grid("te_ground", 150, 150, lambda u, v: ((u - 0.5) * 120 - 0.8, (v - 0.5) * 120, gz((u - 0.5) * 120 - 0.8, (v - 0.5) * 120)), m["te_grass"]).parent = r
        tf = D.tuft(rng, m["te_leaf"], 16, 0.30, 0.45)
        sp = []
        while len(sp) < 900:
            x, y = rng.uniform(-14, 12), rng.uniform(-13, 13)
            if abs(x + 0.8) < 6.0 and abs(y) < 2.7:
                continue
            sp.append((x, y, float(gz([x], [y])[0]) - 0.02, rng.uniform(0.5, 1.3), rng.uniform(0, 6.3)))
        W.scatter("te_tufts", tf, sp).parent = r
        ba = [B.banana_mesh(rng, (m["te_leaf"], m["te_leaf"]), h) for h in (2.3, 2.9)]
        for i, (x, y, s) in enumerate(((5.9, 2.6, 1.0), (6.7, 1.2, 1.15), (6.3, 4.2, 0.9), (-8.2, 2.4, 1.1), (-7.7, 4.0, 0.95), (7.6, -1.6, 1.1), (-8.0, -2.0, 1.0))):
            o = bpy.data.objects.new("te_banana", ba[i % 2])
            bpy.context.scene.collection.objects.link(o)
            o.parent, o.location, o.rotation_euler, o.scale = r, (x, y, -0.12), (0, 0, 2.4 * i), (s,) * 3
        for k, (R, h0, seed) in enumerate(((150, 15, 2), (235, 30, 6))):
            n = 200
            a = np.linspace(0, 2 * PI, n + 1)
            h = h0 * (0.55 + 0.8 * np.abs(V.nz(np.cos(a) * 3, np.sin(a) * 3, 1.0, seed)) + 0.25 * V.nz(np.cos(a) * 9, np.sin(a) * 9, 1.0, seed + 1))
            vs = [(R * C(q), R * S(q), z) for q, hh in zip(a, h) for z in (-6, float(hh))]
            E.solid("te_hills", vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], m["te_hill"], r)
        self.all = [o for o in fam(r) if o.type == "MESH"]
        self.set(False)

    def set(self, on=True):
        show(self.all, on)


def handprint(m, par=None, seed=1):
    """A small chocolate hand, flat in the plane y = 0, seen from -Y."""
    e = H.empty("te_hprint", par)
    r = np.random.default_rng(seed)

    def blob(x, z, a, b, turn):
        n = 26
        vs = [(x, -0.0014, z)]
        for i in range(n):
            f = 2 * PI * i / n
            q = 1 + 0.10 * S(3 * f + seed) + 0.05 * r.normal()
            u, v = a * C(f) * q, b * S(f) * q
            vs.append((x + u * C(turn) - v * S(turn), -0.0008, z + u * S(turn) + v * C(turn)))
        E.solid("te_hpb", vs, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], m["te_ice"], e, True)
    blob(0, 0, 0.021, 0.018, 0.0), blob(-0.004, -0.020, 0.015, 0.009, 0.2)
    for x, z, tn in ((-0.022, 0.028, 0.22), (-0.008, 0.036, 0.06), (0.007, 0.035, -0.08), (0.020, 0.026, -0.24), (0.033, -0.001, -0.95)):
        blob(x, z, 0.0052, 0.0125, tn)
    return e

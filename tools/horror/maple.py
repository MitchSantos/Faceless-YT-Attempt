"""EP113: a covered bridge over a creek in the autumn hills, the troll who lives under it, and Somebody Bigger, who is exactly as big as people say.
The bridge runs along Y from -LY to LY, its floor is z = 0, the creek flows along X underneath. I walk towards +Y: what comes behind me comes from -Y. Metres.
Turquoise belongs to whoever our words have called: eyes, breath, bell. The rest is maple red, ochre, old timber, wet stone and moss."""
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
import birch as BI
import biscuit as BC
import breizh as BZ
import detail as D
import dresser as DR
import duckwell as DW
import eire as E
import ginkgo as GK
import gott as GT
import gumnut as GN
import hag as H
import haricot as HC
import lea as LE
import marche as MC
import rails as RA
import salar as SA
import savon as SV
import skein as SN
import skogs as SK
import souris as RI
import station as Q
import tackle as TK
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
G2 = PI / 2
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
FAR = tr((0, 0, -300))
LY, HW = 9.0, 2.05                                              # half the length of the bridge, half its width inside
EAVE, RIDGE = 3.55, 5.35
ABUT = 6.30                                                     # where the stone under the ends begins
GRAV, WATER = -2.90, -3.02                                      # the gravel under the bridge, the creek
WIN = (4.10, 5.70, 0.72, 2.25)                                  # the opening in the wall at +X: y0, y1, z0, z1
TROLL = V3((0.25, 4.95, GRAV))                                  # where he sits
PRINTS = ((-0.90, -12.6), (0.95, -12.2))                        # where he put his feet before he stepped onto the bridge
TURQ = (0.030, 0.640, 0.600)


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def _glowtone(name, rough, k):
    """An eye: takes its colour from its points and gives some of it back as light. Returns (material, strength socket)."""
    m = GT._attr(name, rough, 0.65)
    nt = m.node_tree
    p, a = nt.nodes["Principled BSDF"], [n for n in nt.nodes if n.type == "VERTEX_COLOR"][0]
    nt.links.new(a.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = k
    return m, p.inputs["Emission Strength"]


def _ground(name):
    """Fallen leaves; attribute rd: how much of it is a trodden road, gr: how much is gravel."""
    keep = GK.GOLD
    GK.GOLD = ((0.620, 0.150, 0.022), (0.760, 0.330, 0.040), (0.400, 0.070, 0.020), (0.720, 0.450, 0.070), (0.260, 0.110, 0.035))
    try:
        m = GK.leafground(name)
    finally:
        GK.GOLD = keep
    nt = m.node_tree
    N, L = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    was = p.inputs["Base Color"].links[0].from_socket
    tc, no, vo, r1, r2 = N("TexCoord"), N("TexNoise"), N("TexVoronoi"), N("ValToRGB"), N("ValToRGB")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, vo.inputs["Scale"].default_value = 7.0, 8, 21.0
    L(tc.outputs["Object"], no.inputs["Vector"]), L(tc.outputs["Object"], vo.inputs["Vector"])
    for r, cs in ((r1, ((0.055, 0.036, 0.022), (0.170, 0.115, 0.070))), (r2, ((0.105, 0.094, 0.080), (0.205, 0.182, 0.150)))):
        for e, c, q in zip(r.color_ramp.elements, cs, (0.32, 0.72)):
            e.color, e.position = (*c, 1), q
    sp = N("SeparateColor")
    L(vo.outputs["Color"], sp.inputs[0]), L(no.outputs["Fac"], r1.inputs[0]), L(sp.outputs[0], r2.inputs[0])

    def mix(a, b, key):
        x, at = N("Mix"), N("Attribute")
        x.data_type, at.attribute_name = "RGBA", key
        ca, cb = [i for i in x.inputs if i.type == "RGBA"]
        L(a, ca), L(b, cb), L(at.outputs["Fac"], x.inputs["Factor"])
        return [o for o in x.outputs if o.type == "RGBA"][0]
    # pebbles: dark between them, each one round
    ve, em, mu, bp, ga, bm_ = N("TexVoronoi"), N("MapRange"), N("Mix"), N("Bump"), N("Attribute"), N("Math")
    ve.feature, ve.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 21.0
    em.interpolation_type, em.inputs["From Max"].default_value, em.inputs["To Min"].default_value = "SMOOTHSTEP", 0.16, 0.22
    mu.data_type, mu.blend_type, mu.inputs["Factor"].default_value = "RGBA", "MULTIPLY", 1.0
    L(tc.outputs["Object"], ve.inputs["Vector"]), L(ve.outputs["Distance"], em.inputs["Value"])
    ca, cb = [i for i in mu.inputs if i.type == "RGBA"]
    L(r2.outputs[0], ca), L(em.outputs["Result"], cb)
    L(mix(mix(was, r1.outputs[0], "rd"), [o for o in mu.outputs if o.type == "RGBA"][0], "gr"), p.inputs["Base Color"])
    ga.attribute_name, bm_.operation = "gr", "MULTIPLY"
    L(em.outputs["Result"], bm_.inputs[0]), L(ga.outputs["Fac"], bm_.inputs[1]), L(bm_.outputs[0], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.8, 0.03
    old = p.inputs["Normal"].links
    if old:
        L(old[0].from_socket, bp.inputs["Normal"])
    L(bp.outputs[0], p.inputs["Normal"])
    return m


def _mossy(name, a, b, moss, k=1.0, scale=7.0, bump=0.35, rough=0.85):
    """Wet stone that has kept still for two hundred years: green wherever rain could lie."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, L = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, n1, n2, ge, sx, ad, mr, r, mx, bp = N("TexCoord"), N("TexNoise"), N("TexNoise"), N("NewGeometry"), N("SeparateXYZ"), N("Math"), N("MapRange"), N("ValToRGB"), N("Mix"), N("Bump")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = scale, 7
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = scale * 5, 5
    L(tc.outputs["Object"], n1.inputs["Vector"]), L(tc.outputs["Object"], n2.inputs["Vector"]), L(ge.outputs["Normal"], sx.inputs[0])
    L(sx.outputs[2], ad.inputs[0]), L(n1.outputs["Fac"], ad.inputs[1])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 1.05 - 0.55 * k, 1.35 - 0.55 * k
    L(ad.outputs[0], mr.inputs["Value"]), L(n2.outputs["Fac"], r.inputs[0])
    for e, c, q in zip(r.color_ramp.elements, (a, b), (0.30, 0.70)):
        e.color, e.position = (*c, 1), q
    mx.data_type = "RGBA"
    ca, cb = [i for i in mx.inputs if i.type == "RGBA"]
    cb.default_value = (*moss, 1)
    L(r.outputs[0], ca), L(mr.outputs[0], mx.inputs["Factor"]), L([o for o in mx.outputs if o.type == "RGBA"][0], p.inputs["Base Color"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = bump, 0.03
    L(n2.outputs["Fac"], bp.inputs["Height"]), L(bp.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = rough, 0.3
    return m


def mats():
    m = GT.mats()
    for k, v in SN.mats().items():
        m.setdefault(k, v)
    n, g = D.mat, Q.gloss
    # the bridge
    m["mp_red"] = n("mp_red", (0.300, 0.050, 0.032), 0.85, (0.185, 0.034, 0.024), 5.0, 0.25)
    m["mp_trim"] = n("mp_trim", (0.560, 0.520, 0.440), 0.8, (0.430, 0.395, 0.330), 9.0, 0.2)
    m["mp_wood"] = n("mp_wood", (0.180, 0.120, 0.075), 0.85, (0.100, 0.064, 0.040), 8.0, 0.4)
    m["mp_beam"] = n("mp_beam", (0.140, 0.092, 0.058), 0.85, (0.078, 0.050, 0.032), 7.0, 0.4)
    m["mp_pb0"], m["mp_pb1"], m["mp_pb2"] = n("mp_pb0", (0.200, 0.182, 0.155), 0.85), n("mp_pb1", (0.140, 0.128, 0.112), 0.85), n("mp_pb2", (0.260, 0.225, 0.175), 0.85)
    m["mp_floor"] = n("mp_floor", (0.215, 0.150, 0.098), 0.8, (0.120, 0.082, 0.054), 6.0, 0.45)
    m["mp_roof"] = n("mp_roof", (0.082, 0.070, 0.064), 0.9, (0.046, 0.039, 0.037), 5.0, 0.4)
    m["mp_stone"] = BZ.blocks("mp_stone", (0.165, 0.150, 0.130), (0.090, 0.082, 0.074), (0.030, 0.027, 0.024), 0.62, 0.34, 0.7)
    m["mp_year"], m["mp_dont"] = SV.picture("mp_year", "bigger/year.png", rough=0.8), SV.picture("mp_dont", "bigger/dont.png", rough=0.85)
    m["mp_tally"] = SV.picture("mp_tally", "bigger/tally.png", rough=0.95, alpha=True)
    # the land
    m["mp_ground"] = _ground("mp_ground")
    m["mp_rock"] = _mossy("mp_rock", (0.080, 0.076, 0.070), (0.210, 0.195, 0.172), (0.090, 0.105, 0.030), 0.8, 3.0)
    m["mp_bark"] = n("mp_bark", (0.082, 0.062, 0.048), 0.95, (0.038, 0.029, 0.024), 10, 0.5)
    lv = (((0.720, 0.180, 0.020), (0.820, 0.330, 0.030), (0.560, 0.090, 0.018), (0.780, 0.250, 0.024)), ((0.520, 0.045, 0.018), (0.640, 0.095, 0.020), (0.380, 0.030, 0.018), (0.700, 0.160, 0.022)),
          ((0.800, 0.470, 0.050), (0.860, 0.560, 0.080), (0.700, 0.330, 0.030), (0.760, 0.420, 0.040)))
    for i, c in enumerate(lv):
        m[f"mp_leaf{i}"] = GK.fanmat(f"mp_leaf{i}", c, 0.0, 0.42)
    m["mp_far"] = n("mp_far", (0.330, 0.105, 0.024), 1.0, (0.105, 0.052, 0.022), 0.9, 0.0)
    # the troll
    m["tr_stone"] = _mossy("tr_stone", (0.085, 0.080, 0.068), (0.190, 0.176, 0.142), (0.110, 0.130, 0.034), 0.75, 6.0, 0.5)
    m["tr_hand"] = _mossy("tr_hand", (0.105, 0.098, 0.080), (0.220, 0.200, 0.158), (0.120, 0.135, 0.040), 0.30, 9.0, 0.4)
    m["tr_moss"] = GN.furmat("tr_moss", 0.35)
    m["tr_mouth"], m["tr_tongue"] = n("tr_mouth", (0.035, 0.018, 0.014), 0.7), g(n("tr_tongue", (0.340, 0.120, 0.085), 0.4), 0.3, 0.5)
    m["tr_tooth"], m["tr_nail"] = g(n("tr_tooth", (0.420, 0.385, 0.320), 0.5, (0.300, 0.270, 0.215), 30, 0.2), 0.35, 0.4), n("tr_nail", (0.300, 0.270, 0.215), 0.6, (0.200, 0.180, 0.145), 40, 0.2)
    m["tr_shelf"] = VD_shelf()
    m["tr_eye"], m["_treye"] = _glowtone("tr_eye", 0.08, 0.05)
    # Somebody Bigger
    m["bg_eye"], m["_bgeye"] = _glowtone("bg_eye", 0.08, 1.0)
    m["bg_bell"] = BI._metal(n("bg_bell", (0.060, 0.460, 0.430), 0.34, (0.030, 0.300, 0.290), 26, 0.12), 0.80)
    # us
    m["mp_coat"], m["mp_coatd"] = n("mp_coat", (0.760, 0.440, 0.030), 0.55, (0.680, 0.380, 0.024), 14, 0.05), n("mp_coatd", (0.560, 0.300, 0.018), 0.7)
    m["mp_bro"], m["mp_brod"] = n("mp_bro", (0.480, 0.110, 0.030), 0.95, (0.400, 0.085, 0.024), 200, 0.4), n("mp_brod", (0.640, 0.520, 0.360), 0.95, (0.540, 0.430, 0.290), 220, 0.4)
    m["mp_hat"] = n("mp_hat", (0.170, 0.190, 0.060), 0.95, (0.125, 0.140, 0.044), 200, 0.5)
    m["mp_mom"], m["mp_momd"] = n("mp_mom", (0.420, 0.060, 0.190), 0.45, (0.360, 0.048, 0.160), 12, 0.05), n("mp_momd", (0.560, 0.360, 0.120), 0.6)
    m["mp_gpa"], m["mp_gpad"] = TK.plaid("mp_gpa", (0.380, 0.045, 0.028), (0.040, 0.028, 0.026), (0.300, 0.200, 0.100)), n("mp_gpad", (0.070, 0.048, 0.036), 0.95, (0.050, 0.034, 0.026), 200, 0.4)
    m["mp_old"], m["mp_oldd"] = n("mp_old", (0.230, 0.200, 0.250), 0.95, (0.190, 0.165, 0.210), 150, 0.3), n("mp_oldd", (0.640, 0.590, 0.490), 0.95, (0.560, 0.510, 0.420), 160, 0.3)
    m["mp_lin"], m["mp_straw"] = n("mp_lin", (0.480, 0.420, 0.310), 0.95, (0.400, 0.345, 0.250), 150, 0.4), n("mp_straw", (0.620, 0.440, 0.180), 0.9, (0.470, 0.320, 0.120), 60, 0.4)
    m["mp_trou"] = n("mp_trou", (0.090, 0.070, 0.060), 0.95, (0.064, 0.050, 0.044), 200, 0.3)
    # what we carry
    m["mp_iron"] = g(n("mp_iron", (0.060, 0.052, 0.046), 0.5, (0.036, 0.031, 0.028), 40, 0.2), 0.4, 0.4)
    q = V.emit("mp_flame", (1.0, 0.56, 0.20), 6.0)
    m["mp_flame"], m["_flame"] = q[0], q[1].inputs["Emission Strength"]
    m["mp_bread"], m["mp_crust"] = n("mp_bread", (0.640, 0.500, 0.300), 0.9, (0.560, 0.420, 0.235), 60, 0.3), n("mp_crust", (0.330, 0.160, 0.055), 0.7, (0.250, 0.115, 0.038), 30, 0.2)
    m["mp_sal"], m["mp_ham"], m["mp_chee"] = n("mp_sal", (0.190, 0.330, 0.050), 0.6, (0.130, 0.250, 0.035), 40, 0.4), n("mp_ham", (0.600, 0.250, 0.180), 0.5), n("mp_chee", (0.780, 0.470, 0.060), 0.5)
    m["mp_web"] = n("mp_web", (0.500, 0.480, 0.440), 0.8)
    return m


def VD_shelf():
    """Bracket fungus: rings of brown, ochre and cream."""
    return D.mat("tr_shelf", (0.420, 0.250, 0.100), 0.8, (0.180, 0.090, 0.040), 9.0, 0.2)


# ---------------------------------------------------------------- the land
def hills(x, y):
    """Height of the ground before anybody built anything."""
    a, b = np.abs(np.asarray(y, float)), np.abs(np.asarray(x, float))
    w = 0.55 * np.sin(0.42 * x + 1.3) * sm((b - 3) / 5)          # the creek is not straight
    bank = GRAV + (0.0 - GRAV) * sm((a + w - 3.5) / 5.6)
    under = GRAV + 0.10 * sm((a - 4.0) / 2.0)
    k = sm((b - 2.55) / 1.3)
    z = np.where(a < ABUT + 0.10, under * (1 - k) + bank * k, np.where(b < 2.62, np.where(a < LY - 0.35, -0.75, 0.0), bank))
    z = np.where(a + w * k < 3.55, np.minimum(z, GRAV - 0.55 * sm((3.65 - a - w * k) / 1.1)), z)
    road = sm((1.0 - (b - 1.7) / 1.2))
    out = sm((a - 9.3) / 3)
    rise = 0.36 * np.sin(0.31 * x + 0.2 * y) + 0.24 * np.sin(0.7 * x - 0.45 * y + 2) + 0.055 * np.maximum(0, b - 6) ** 1.25 + 0.0025 * np.maximum(0, a - 26) ** 1.8
    z = z + out * (1 - road) * rise * sm((b - 1.7) / 3.5) + 0.035 * np.sin(2.1 * x) * np.sin(1.7 * y + 1) * (1 - road) * sm((b - 2.6) / 1.0)
    return z + np.where((a > LY) & (b < 3.2), -0.05 * road * np.cos(np.clip(b / 1.6, 0, 1.6) * PI) * 0.6 * sm((a - LY - 0.2) / 1.2), 0)


def dent(x, y):
    """How deep Somebody Bigger pressed the road where he stood: two toes, pointed in front."""
    d = np.zeros_like(x, float)
    for px, py in PRINTS:
        for s in (-1, 1):
            u, v = (x - px - s * 0.235) / 0.215, (y - py) / 0.50
            u = u / (1.0 - 0.42 * np.clip(v, 0, 1.3) ** 2) + s * 0.16 * np.clip(v, 0, 1.3)
            q = np.sqrt(np.abs(u) ** 2.6 + np.abs(v) ** 2.6)
            d += 0.215 * sm((1.05 - q) / 0.20) - 0.060 * np.exp(-((q - 1.20) / 0.15) ** 2)
    return d


class Land:
    """Everything that is not the bridge."""

    def __init__(self, m):
        e = self.root = H.empty("mp_land")
        self.m = m
        # ground: one sheet, finer where we go
        xs = np.unique(np.concatenate([np.linspace(-70, -9, 60), np.linspace(-9, 9, 181), np.linspace(9, 70, 60)]).round(4))
        ys = np.unique(np.concatenate([np.linspace(-80, -16, 60), np.linspace(-16, 16, 321), np.linspace(16, 80, 60)]).round(4))
        X, Y = np.meshgrid(xs, ys)
        self.box = (-2.5, 2.5, -14.2, -10.4)
        x0, x1, y0, y1 = self.box
        Z = hills(X, Y)
        hole = (X > x0 + 0.05) & (X < x1 - 0.05) & (Y > y0 + 0.05) & (Y < y1 - 0.05)
        at = self._at(X, Y)
        self.g = SA.gridfast("mp_gnd", X, Y, np.where(hole, Z - 0.45, Z), m["mp_ground"], at)
        X2, Y2 = np.meshgrid(np.linspace(x0, x1, 420), np.linspace(y0, y1, 320))
        Z2 = hills(X2, Y2)
        edge = np.minimum(np.minimum(X2 - x0, x1 - X2), np.minimum(Y2 - y0, y1 - Y2))
        dd = dent(X2, Y2) * sm(edge / 0.25)
        self.flat = SA.gridfast("mp_gflat", X2, Y2, Z2 + 0.003 * sm(edge / 0.1), m["mp_ground"], self._at(X2, Y2))
        self.dent = SA.gridfast("mp_gdent", X2, Y2, Z2 - dd + 0.003 * sm(edge / 0.1) + 0.012 * np.sin(17 * X2 + 5 * np.sin(9 * Y2)) * np.sin(13 * Y2) * sm(dd / 0.1), m["mp_ground"], self._at(X2, Y2, dd))
        for o in (self.g, self.flat, self.dent):
            o.parent = e
        # the creek
        w, self.ww, self.wr = DW._water("mp_water", 0.16, (0.016, 0.020, 0.018), 0.0062, 0.70)
        self.water = V.grid("mp_wat", 2, 2, lambda u, v: (-70 + 140 * u, -4.6 + 9.2 * v, 0 * u + WATER), w)
        self.water.parent = e
        # stones in it and along it
        r = random.Random(5)
        meshes = [D.rock_mesh(random.Random(40 + i), m["mp_rock"], 0.55) for i in range(4)]
        for i, me in enumerate(meshes):
            sp = []
            for k in range(46):
                x = r.uniform(-13, 13)
                y = r.choice((-1, 1)) * r.uniform(2.7, 4.3)
                if abs(x) < 2.6 and y > 3.6:
                    continue
                s = r.uniform(0.09, 0.30) * (1.7 if abs(x) > 3.2 and r.random() < 0.3 else 1.0)
                sp.append((x, y, float(hills(x, y)) + 0.02, s, r.uniform(0, 6.3), r.uniform(-0.3, 0.3)))
            o = D.merged(f"mp_rk{i}", me, sp)
            o.parent = e
        # trees
        self.trees = []
        for i in range(3):
            me = RA.oak(random.Random(11 + i), dict(bark=m["mp_bark"], leafx=m[f"mp_leaf{i}"]), 7.5, 4.0, 46000)
            sp = []
            T = {0: ((-6.4, 12.0, 1.35), (7.6, -13.2, 1.30), (13.5, 9.0, 1.5), (-15, -9.5, 1.45), (-9, 26, 1.6), (10, 31, 1.7), (24, -14, 1.8), (-27, 14, 1.8), (19, 24, 1.7), (-20, -24, 1.7)),
                 1: ((6.2, 13.8, 1.30), (-7.4, -12.4, 1.35), (15.5, -10.5, 1.45), (-14, 11.5, 1.5), (-6.5, 34, 1.6), (17, 38, 1.8), (-25, -13, 1.8), (28, 12, 1.8), (9, -28, 1.7), (-11, -33, 1.7)),
                 2: ((9.6, 18.0, 1.45), (-11.2, 18.5, 1.5), (12, -19, 1.5), (-12.5, -18.5, 1.5), (5.6, 24, 1.3), (-17, 32, 1.8), (22, 32, 1.8), (-32, 1, 1.8), (34, -4, 1.8), (5.8, -23, 1.4), (-5.8, -25, 1.4))}[i]
            for x, y, s in T:
                sp.append((x, y, float(hills(x, y)) - 0.1, s, r.uniform(0, 6.3)))
            for k in range(150):                                # the forest further off
                a, d = r.uniform(0, 2 * PI), r.uniform(37, 72)
                x, y = d * C(a), d * S(a)
                if abs(x) < 5 or abs(y) < 7:
                    continue
                sp.append((x, y, float(hills(np.clip(x, -69, 69), np.clip(y, -79, 79))) - 0.3 + max(0.0, d - 56) * 0.30, r.uniform(1.3, 2.0), r.uniform(0, 6.3)))
            for x, y, s in ((-6.5, -46, 1.6), (-1.0, -48, 1.7), (4.5, -45, 1.6), (9.0, -49, 1.7), (-3.5, 47, 1.7), (2.5, 49, 1.7), (7.5, 46, 1.6))[i::3]:
                sp.append((x, y, -5.2, s, r.uniform(0, 6.3)))   # the wood closes the road at both ends
            o = W_scatter(f"mp_tree{i}", me, sp)
            o.parent = e
            self.trees.append(o)
        # far slopes
        for k, (d, h, c) in enumerate(((58, 15, 0.0), (74, 25, 2.0))):
            def far(u, v, d=d, h=h, c=c):
                a = u * 2 * PI
                rr = d + 9 * np.sin(3 * a + c)
                return rr * np.cos(a) * (1 + 0.25 * v), rr * np.sin(a) * (1 + 0.25 * v), -6 + v ** 0.8 * (h + 4) * (0.75 + 0.25 * np.sin(5 * a + 3 * c) + 0.12 * np.sin(23 * a + c) + 0.05 * np.sin(71 * a))
            o = V.grid(f"mp_far{k}", 420, 8, far, m["mp_far"])
            o.parent, o.visible_shadow = e, False
        # leaves that lie about, one by one
        g = np.random.default_rng(3)
        P = np.stack([g.normal(0, 1.7, 5200).clip(-6, 6), g.choice((-1, 1), 5200) * g.uniform(LY + 0.5, LY + 9, 5200)], 1)
        inb = (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1)
        Q_ = np.concatenate([P[inb], np.stack([g.uniform(x0, x1, 900), g.uniform(y0, y1, 900)], 1)])
        P = P[~inb]
        z = hills(P[:, 0], P[:, 1]) + 0.012
        self.lv = lay_leaves("mp_lie", np.column_stack([P, z]), m, 5, e)
        zq, dq = hills(Q_[:, 0], Q_[:, 1]) + 0.012, dent(Q_[:, 0], Q_[:, 1])
        self.lf = lay_leaves("mp_lief", np.column_stack([Q_, zq]), m, 6, e)
        ok = (np.abs(dq) < 0.01) | (dq > 0.19)
        self.ld = lay_leaves("mp_lied", np.column_stack([Q_, zq - dq])[ok], m, 6, e)
        # pebbles on the gravel, some of them as big as a fist
        sp = [[], [], []]
        for k in range(1500):
            x, y = r.uniform(-4.5, 5.0), r.uniform(3.35, 6.15)
            z = float(hills(x, y))
            if z > GRAV + 0.35:
                continue
            s = r.uniform(0.014, 0.034) * (1.9 if r.random() < 0.07 else 1.0)
            sp[k % 3].append((x, y, z + 0.2 * s, s, r.uniform(0, 6.3)))
        for i, q in enumerate(sp):
            o = W_scatter(f"mp_peb{i}", HC.pebble(3 + 4 * i, m[f"mp_pb{i}"]), q)
            o.parent = e
        self.on = None

    def _at(self, X, Y, dd=None):
        a, b = np.abs(Y), np.abs(X)
        n = 0.5 + 0.5 * np.sin(1.9 * X + 2.3 * np.sin(1.1 * Y)) * np.sin(2.3 * Y + 1)
        rd = sm((1.75 - b + 0.35 * n) / 0.7) * sm((a - LY + 0.4) / 0.4)
        rd = rd * (0.62 + 0.38 * sm((0.75 - np.abs(b - 0.85)) / 0.55))
        gr = np.where(a < 9, sm((4.9 + 1.6 * (b < 2.6) - a + 0.6 * n) / 0.7), 0)
        if dd is not None:
            rd = np.maximum(rd, sm(np.abs(dd) / 0.05))
        return dict(rd=np.clip(rd, 0, 1), gr=np.clip(gr, 0, 1))

    def set(self, on=True, dented=False):
        k = (on, dented)
        if k == self.on:
            return
        self.on = k
        show(fam(self.root), on)
        if on:
            show([self.flat, self.lf], not dented), show([self.dent, self.ld], dented)


def W_scatter(name, me, spots):
    import wheat as W
    return W.scatter(name, me, spots)


def _mapleleaf():
    """Five points: the outline of a maple leaf, 1 wide, lying in x, y."""
    P = [(0, -0.42), (0.05, -0.12), (0.30, -0.22), (0.27, -0.06), (0.52, 0.10), (0.36, 0.16), (0.38, 0.34), (0.16, 0.24), (0.12, 0.36), (0, 0.62)]
    return P + [(-x, y) for x, y in P[-2:0:-1]]


def lay_leaves(name, P, m, seed, par=None, size=(0.055, 0.095)):
    """Maple leaves that lie at the points P (n, 3)."""
    g = np.random.default_rng(seed)
    L = np.array(_mapleleaf())
    k, n = len(L), len(P)
    a, s = g.uniform(0, 2 * PI, n), g.uniform(*size, n)
    tx, ty = g.normal(0, 0.16, n), g.normal(0, 0.16, n)
    V_ = np.empty((n, k + 1, 3))
    q = np.concatenate([[(0, 0.05)], L])
    x = (q[None, :, 0] * np.cos(a)[:, None] - q[None, :, 1] * np.sin(a)[:, None]) * s[:, None]
    y = (q[None, :, 0] * np.sin(a)[:, None] + q[None, :, 1] * np.cos(a)[:, None]) * s[:, None]
    V_[..., 0], V_[..., 1] = P[:, None, 0] + x, P[:, None, 1] + y
    V_[..., 2] = P[:, None, 2] + x * tx[:, None] + y * ty[:, None] + 0.22 * (q[None, :, 0] ** 2 + q[None, :, 1] ** 2) * s[:, None]
    F = np.concatenate([np.stack([np.zeros(k, int), 1 + np.arange(k), 1 + (np.arange(k) + 1) % k], 1)[None] + (k + 1) * i for i in range(n)]).reshape(-1, 3)
    o = E.solid(name, V_.reshape(-1, 3), F.tolist(), m["mp_leaf0"], par, False)
    o.data.materials.append(m["mp_leaf1"]), o.data.materials.append(m["mp_leaf2"])
    o.data.polygons.foreach_set("material_index", np.repeat(g.integers(0, 3, n), k).astype(np.int32))
    return o


class Falling:
    """Leaves in the air: they come down in half circles. set(t, centre, wind, gust 0..1); set() hides."""

    def __init__(self, m, n=120, seed=8, box=(7.0, 7.0, 5.0)):
        g = np.random.default_rng(seed)
        self.box, self.n = np.array(box), n
        self.p, self.v, self.a, self.s, self.f = g.random((n, 3)), g.uniform(0.35, 0.75, n), g.uniform(0, 2 * PI, (n, 3)), g.uniform(0.055, 0.095, n), g.uniform(1.2, 2.4, n)
        self.L = np.concatenate([[(0, 0.05)], np.array(_mapleleaf())])
        k = len(self.L) - 1
        F = np.concatenate([np.stack([np.zeros(k, int), 1 + np.arange(k), 1 + (np.arange(k) + 1) % k], 1)[None] + (k + 1) * i for i in range(n)]).reshape(-1, 3)
        self.o = E.solid("mp_fall", [(0, 0, -300)] * (n * (k + 1)), F.tolist(), m["mp_leaf0"], None, False)
        self.o.data.materials.append(m["mp_leaf1"]), self.o.data.materials.append(m["mp_leaf2"])
        self.o.data.polygons.foreach_set("material_index", np.repeat(g.integers(0, 3, n), k).astype(np.int32))

    def set(self, t=None, c=(0, 0, 0), wind=(0.25, 0.1), low=None):
        show([self.o], t is not None)
        if t is None:
            return
        q = self.p * self.box
        q[:, 2] -= self.v * t
        q[:, 0] += wind[0] * t + 0.22 * np.sin(self.f * t + self.a[:, 0])
        q[:, 1] += wind[1] * t + 0.16 * np.cos(self.f * t + self.a[:, 1])
        q = np.mod(q, self.box) - self.box * np.array((0.5, 0.5, 0.0)) + np.array(c)
        a, b = self.a[:, 0] + 0.9 * t * np.sign(self.a[:, 2] - PI), 0.9 * np.sin(self.f * t + self.a[:, 0])
        X = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        Y = np.stack([-np.sin(a) * np.cos(b), np.cos(a) * np.cos(b), np.sin(b)], 1)
        P = q[:, None] + self.s[:, None, None] * (self.L[None, :, 0, None] * X[:, None] + self.L[None, :, 1, None] * Y[:, None])
        if low is not None:
            P[q[:, 2] < low] = (0, 0, -300)
        self.o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.o.data.update()


class Burst:
    """Leaves that jump when something heavy comes down. set(seconds since, where, how wide); set() hides."""

    def __init__(self, m, n=260, seed=12):
        g = np.random.default_rng(seed)
        self.n = n
        self.a, self.r, self.v, self.h, self.s, self.f = g.uniform(0, 2 * PI, n), g.uniform(0.25, 1.0, n), g.uniform(0.5, 1.6, n), g.uniform(0.8, 3.2, n), g.uniform(0.05, 0.09, n), g.uniform(0, 2 * PI, (n, 2))
        self.L = np.concatenate([[(0, 0.05)], np.array(_mapleleaf())])
        k = len(self.L) - 1
        F = np.concatenate([np.stack([np.zeros(k, int), 1 + np.arange(k), 1 + (np.arange(k) + 1) % k], 1)[None] + (k + 1) * i for i in range(n)]).reshape(-1, 3)
        self.o = E.solid("mp_puff", [(0, 0, -300)] * (n * (k + 1)), F.tolist(), m["mp_leaf0"], None, False)
        self.o.data.materials.append(m["mp_leaf1"]), self.o.data.materials.append(m["mp_leaf2"])
        self.o.data.polygons.foreach_set("material_index", np.repeat(g.integers(0, 3, n), k).astype(np.int32))

    def set(self, t=None, c=(0, 0, 0), w=1.0):
        show([self.o], t is not None)
        if t is None:
            return
        k = 1 - math.exp(-2.6 * t)                              # the air stops them soon
        d = self.r * 0.55 * w + self.v * w * 0.62 * k
        z = 0.02 + np.maximum(0.0, self.h * 0.42 * math.sqrt(w) * k - 0.42 * t * (0.6 + 0.4 * self.r) * (t > 0.05))
        P = np.stack([c[0] + d * np.cos(self.a), c[1] + d * np.sin(self.a), c[2] + z], 1)
        a, b = self.f[:, 0] + 4.0 * k, (1.3 * np.sin(self.f[:, 1] + 6.0 * k + 2 * t)) * np.clip(z * 8, 0.05, 1)
        X = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        Y = np.stack([-np.sin(a) * np.cos(b), np.cos(a) * np.cos(b), np.sin(b)], 1)
        V_ = P[:, None] + self.s[:, None, None] * (self.L[None, :, 0, None] * X[:, None] + self.L[None, :, 1, None] * Y[:, None])
        self.o.data.vertices.foreach_set("co", V_.astype(np.float32).ravel())
        self.o.data.update()


def leafburst(m):
    return Burst(m)


# ---------------------------------------------------------------- the bridge
class Bridge:
    """set(on). sag(y, depth): the floor gives way under a weight that stands at y. .planks: the middle of every plank."""

    def __init__(self, m):
        e = self.root = H.empty("mp_br")
        self.m = m
        r = random.Random(2)
        # floor: planks across, with daylight between them
        it, y = [], -LY - 0.30
        self.gaps = []
        while y < LY + 0.30:
            w = r.uniform(0.225, 0.262)
            it.append((tr((r.uniform(-0.02, 0.02), y + w / 2, -0.040 + r.uniform(-0.004, 0.004))) @ rot(r.uniform(-0.004, 0.004), 4, "Z"), (2 * HW + 0.46, w, 0.080)))
            y += w + 0.026
            self.gaps.append(y - 0.013)
        self.floor = BZ.boxes("mp_floor", it, m["mp_floor"], e)
        me = self.floor.data
        a = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", a)
        self.fl = a.reshape(-1, 3).astype(float)
        mid = np.array([M.translation.y for M, _ in it])
        self.fm = np.repeat(mid, 8)
        self.sg = None
        # underneath: four long beams on the stone
        BZ.boxes("mp_string", [(tr((x, 0, -0.285)), (0.26, 2 * LY + 0.3, 0.40 + 0.01 * i)) for i, x in enumerate((-1.95, -0.66, 0.66, 1.95))], m["mp_beam"], e)
        BZ.boxes("mp_cross", [(tr((0, y_, -0.56)), (2 * HW + 0.7, 0.20, 0.15)) for y_ in np.arange(-5.4, 5.5, 1.8)], m["mp_beam"], e)
        # the walls: a lattice of crossed planks inside, boards outside, light between the boards and the roof
        it, tw = [], []
        for s in (-1, 1):
            for lay, d in ((0, 1), (1, -1)):
                for c in np.arange(-LY - 3.6, LY + 3.6, 0.95):
                    P0, P1 = np.array((c - 1.7 * d, 0.10)), np.array((c + 1.7 * d, EAVE - 0.10))
                    u = np.linspace(0, 1, 171)
                    q = P0 + (P1 - P0) * u[:, None]
                    ok = np.abs(q[:, 0]) < LY - 0.10
                    if s > 0:
                        ok &= ~((q[:, 0] > WIN[0] - 0.12) & (q[:, 0] < WIN[1] + 0.12) & (q[:, 1] > WIN[2] - 0.12) & (q[:, 1] < WIN[3] + 0.12))
                    i = 0
                    while i < len(u):
                        if not ok[i]:
                            i += 1
                            continue
                        j = i
                        while j + 1 < len(u) and ok[j + 1]:
                            j += 1
                        if j - i > 6:
                            a_, b_ = q[i], q[j]
                            L = float(np.linalg.norm(b_ - a_))
                            it.append((tr((s * (HW + 0.045 + 0.055 * lay), (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)) @ rot(math.atan2(b_[1] - a_[1], b_[0] - a_[0]), 4, "X"), (0.048, L, 0.205)))
                        i = j + 1
            for z, h in ((0.11, 0.22), (EAVE - 0.12, 0.24), (1.80, 0.16)):
                if z == 1.80 and s > 0:
                    tw += [(tr((s * (HW + 0.02), (-LY + WIN[0]) / 2, z)), (0.07, LY + WIN[0] - 0.1, h)), (tr((s * (HW + 0.02), (LY + WIN[1]) / 2, z)), (0.07, LY - WIN[1] - 0.1, h))]
                else:
                    tw.append((tr((s * (HW + 0.02), 0, z)), (0.075, 2 * LY - 0.02, h)))
        BZ.boxes("mp_latt", it, m["mp_wood"], e), BZ.boxes("mp_chord", tw, m["mp_beam"], e)
        fr = [((0, 0, 0), 0)]
        y0, y1, z0, z1 = WIN
        fr = [(tr((HW + 0.10, (y0 + y1) / 2, z)), (0.26, y1 - y0 + 0.24, 0.11)) for z in (z0 - 0.055, z1 + 0.055)] + [(tr((HW + 0.10, y, (z0 + z1) / 2)), (0.255, 0.11, z1 - z0)) for y in (y0 - 0.055, y1 + 0.055)]
        BZ.boxes("mp_winf", fr, m["mp_beam"], e)
        it = []
        for s in (-1, 1):
            y = -LY
            while y < LY - 0.05:
                w = min(r.uniform(0.19, 0.25), LY - y)
                top, bot = 2.62 + r.uniform(-0.01, 0.01), -0.46 - r.uniform(0, 0.05)
                parts = [(bot, top)]
                if s > 0 and y + w > y0 and y < y1:
                    parts = [(bot, z0), (z1, top)]
                for a_, b_ in parts:
                    it.append((tr((s * (HW + 0.205 + r.uniform(-0.006, 0.006)), y + w / 2, (a_ + b_) / 2)), (0.028, w - 0.007, b_ - a_)))
                y += w
        BZ.boxes("mp_side", it, m["mp_red"], e)
        # roof
        it = []
        ang = math.atan2(RIDGE - EAVE, HW + 0.75)
        L = math.hypot(RIDGE - EAVE, HW + 0.75)
        for y in np.arange(-LY + 0.2, LY, 1.10):
            for s in (-1, 1):
                it.append((tr((s * (HW + 0.75) / 2, y + 0.012 * s, (EAVE + RIDGE) / 2 - 0.07)) @ rot(s * ang, 4, "Y"), (L, 0.10, 0.15)))
        for y in np.arange(-LY + 0.75, LY, 2.20):
            it.append((tr((0, y, EAVE - 0.03)), (2 * HW + 0.30, 0.17, 0.21)))
            for s in (-1, 1):
                it.append((tr((s * (HW - 0.30), y, EAVE - 0.42)) @ rot(s * 0.80, 4, "Y"), (0.95, 0.10, 0.11)))
        BZ.boxes("mp_raft", it, m["mp_beam"], e)
        sh = []
        for s in (-1, 1):
            for k in range(12):
                u = (k + 0.5) / 12
                sh.append((tr((s * (HW + 0.80) * u, 0, RIDGE + 0.04 - (RIDGE - EAVE + 0.03) * u + 0.010 * (k % 2))) @ rot(s * (ang + 0.05), 4, "Y"), (L / 12 + 0.05, 2 * LY + 1.1, 0.030)))
        self.roof = BZ.boxes("mp_shing", sh, m["mp_roof"], e)
        # the two faces
        self.faces = []
        for s in (-1, 1):
            f = H.empty("mp_face", e)
            f.matrix_local = tr((0, s * (LY + 0.02), 0)) @ (rot(PI, 4, "Z") if s > 0 else Matrix.Identity(4))
            w, o = HW + 0.42, 1.72
            P = [(-w, -0.45), (-o, -0.45), (-o, 2.55), (-o + 0.62, 3.20), (o - 0.62, 3.20), (o, 2.55), (o, -0.45), (w, -0.45), (w, EAVE), (HW + 0.80, EAVE - 0.05), (0, RIDGE + 0.06), (-HW - 0.80, EAVE - 0.05), (-w, EAVE)]
            q = RI.plate("mp_gable", P, 0.05, m["mp_red"])
            q.parent = f
            it = []
            T = [(-o, -0.45), (-o, 2.55), (-o + 0.62, 3.20), (o - 0.62, 3.20), (o, 2.55), (o, -0.45)]
            for a_, b_ in zip(T, T[1:]):
                d = V3((b_[0] - a_[0], 0, b_[1] - a_[1]))
                it.append((tr(((a_[0] + b_[0]) / 2, -0.060, (a_[1] + b_[1]) / 2)) @ rot(-math.atan2(d.z, d.x), 4, "Y") @ tr((0, 0.002 * len(it), 0.065)), (d.length + 0.13, 0.050, 0.17)))
            for sx in (-1, 1):
                it.append((tr((sx * (HW + 0.80) / 2, -0.10, (EAVE + RIDGE) / 2 - 0.09)) @ rot(sx * ang, 4, "Y"), (L + 0.10, 0.060 + 0.004 * sx, 0.20)))
                it.append((tr((sx * (w - 0.08), -0.052, 1.55)), (0.16, 0.040, 4.0)))
            BZ.boxes("mp_trims", it, m["mp_trim"], f)
            y_ = BL.sheet("mp_yr", [[V3((-0.80, -0.082, 3.72)), V3((0.80, -0.082, 3.72))], [V3((-0.80, -0.082, 4.173)), V3((0.80, -0.082, 4.173))]], [[(0, 0), (1, 0)], [(0, 1), (1, 1)]], m["mp_year"], f)
            bx("mp_yrb", (0, -0.062, 3.946), (1.66, 0.034, 0.50), m["mp_trim"], f, 0.004)
            self.faces.append(f)
            del y_
        # what somebody burnt into the last beam: you read it on the way out
        self.dont = H.empty("mp_dn", e)
        bx("mp_dnb", (0, 0, 0), (2.80, 0.09, 0.44), m["mp_beam"], self.dont, 0.008)
        BL.sheet("mp_dns", [[V3((-1.26, -0.050, -0.21)), V3((1.26, -0.050, -0.21))], [V3((-1.26, -0.050, 0.21)), V3((1.26, -0.050, 0.21))]], [[(0, 0), (1, 0)], [(0, 1), (1, 1)]], m["mp_dont"], self.dont)
        self.dont.matrix_local = tr((0, LY - 0.62, 2.92))
        # the stone it stands on
        for s in (-1, 1):
            bx("mp_abut", (0, s * (ABUT + 1.35), -2.05), (2 * HW + 0.95, 2.7, 3.10), m["mp_stone"], e, 0.03)
            bx("mp_abutc", (0, s * (ABUT + 0.10), -0.575), (2 * HW + 1.05, 0.62, 0.16), m["mp_stone"], e, 0.02)
        self.tally = BL.sheet("mp_tal", [[V3((x, ABUT - 0.006, z)) for x in (-2.30, 2.30)] for z in (-2.86, -0.70)], [[(0, 0), (1, 0)], [(0, 0.70), (1, 0.70)]], m["mp_tally"], e)
        self.tally.visible_shadow = False
        # leaves that blew in
        g = np.random.default_rng(9)
        n = 620
        x = np.where(g.random(n) < 0.6, g.choice((-1, 1), n) * (HW - np.abs(g.normal(0, 0.28, n))), g.uniform(-HW, HW, n)).clip(-HW + 0.05, HW - 0.05)
        y = np.where(g.random(n) < 0.55, g.choice((-1, 1), n) * (LY - np.abs(g.normal(0, 1.7, n))), g.uniform(-LY, LY, n))
        self.blown = lay_leaves("mp_blown", np.column_stack([x, y, 0 * x + 0.010]), m, 6, e)
        self.on = None

    def sag(self, y=None, d=0.0, w=1.3):
        k = (None if y is None else round(y, 4), round(d, 5))
        if k == self.sg:
            return
        self.sg = k
        v = self.fl.copy()
        if y is not None and d:
            v[:, 2] -= d * np.exp(-((self.fm - y) / w) ** 2)
        self.floor.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.floor.data.update()

    def set(self, on=True):
        if on != self.on:
            self.on = on
            show(fam(self.root), on)


# ---------------------------------------------------------------- the troll
class Troll:
    """He sits; origin on the ground under him, he looks along -Y. pose(M, yaw, nod, tilt, jaw, lids, gaze, brow, lean, breath, hands=(own right, own left) matrices in his own frame or None, duck 0..1).
    .eye: between his eyes. A boulder with moss on it, river pebbles for teeth, a small pebble for a nose, roots for arms."""

    def __init__(self, m):
        self.m = m
        R = self.root = H.empty("tr_root")
        self.body = H.empty("tr_body", R)
        self.hd = H.empty("tr_head")
        g = np.random.default_rng(4)
        blob = [((0, -0.06, 0.56), (0.66, 0.58, 0.58)), ((0, 0.12, 1.06), (0.60, 0.48, 0.48)), ((-0.46, 0.06, 1.12), (0.27, 0.28, 0.27)), ((0.46, 0.06, 1.12), (0.27, 0.28, 0.27))]
        green = lambda P, N, k=1.0: moss_tone(P, N, g, k)    # noqa: E731
        lng = lambda P, N: 0.050 + 0.085 * np.clip(N[:, 2], 0, 1) + 0.03 * np.clip(-N[:, 2], 0, 1)    # noqa: E731
        lie = lambda P, N: np.stack([0.5 * N[:, 0], 0.4 * N[:, 1], -1.0 + 0 * P[:, 0]], 1)    # noqa: E731
        self._p("tr_bod", blob, 30000, lng, lie, green, 11, self.body)
        for s in (-1, 1):                                       # knees and feet
            self._p("tr_kn", [((s * 0.43, -0.52, 0.50), (0.235, 0.260, 0.335))], 8000, lng, lie, green, 20 + s, R)
            self._stone("tr_ft", (s * 0.45, -0.76, 0.125), (0.215, 0.340, 0.135), 30 + s, m["tr_stone"], R, 0.05)
            for k in range(4):
                self._stone("tr_toe", (s * 0.45 + (k - 1.5) * 0.105, -1.075 + 0.030 * abs(k - 1.5), 0.075), (0.056, 0.080, 0.070), 40 + k, m["tr_nail"], R, 0.04)
        # an old plank of the bridge that grew onto his shoulder
        q = bx("tr_plank", (0.38, 0.16, 1.36), (0.66, 0.20, 0.045), m["mp_floor"], self.body, 0.008)
        q.rotation_euler = (0.25, 0.30, -0.25)
        # ---- head: the upper half with the eyes, the jaw underneath
        up = lambda d: 1.0 + 0.05 * np.sin(5 * d[:, 0] + 2) * np.cos(4 * d[:, 2]) + 0.05 * np.exp(-((d[:, 2] - 0.30) / 0.16) ** 2) * (d[:, 1] < 0)    # noqa: E731
        self._stone("tr_skull", (0, 0.02, 0.10), (0.440, 0.375, 0.300), 51, m["tr_stone"], self.hd, 0.03, up, cut=-0.10)
        self.jw = H.empty("tr_jaw", self.hd, (0, 0.17, 0.02))
        self._stone("tr_chin", (0, -0.17, -0.085), (0.405, 0.345, 0.185), 52, m["tr_stone"], self.jw, 0.035, None, top=0.02)
        o = SA.BY_ball("tr_in", 1.0, m["tr_mouth"], self.hd, 40, 24)
        o.location, o.scale = (0, 0.035, 0.035), (0.395, 0.330, 0.120)
        o = SA.BY_ball("tr_ton", 1.0, m["tr_tongue"], self.jw, 36, 20)
        o.location, o.scale = (0, -0.225, -0.052), (0.225, 0.200, 0.052)
        r = random.Random(5)
        for k in range(9):                                      # pebbles for teeth, some are missing
            a = -1.12 + 2.24 * k / 8
            if k not in (2, 6):
                self._stone("tr_th", (0.350 * S(a), -0.170 - 0.292 * C(a), -0.030 + r.uniform(-0.006, 0.006)), (0.036, 0.026, 0.044 + r.uniform(-0.008, 0.012)), 60 + k, m["tr_tooth"], self.jw, 0.02)
        for k in (1, 3, 4, 7):
            a = -1.05 + 2.10 * k / 8
            self._stone("tr_th", (0.362 * S(a), 0.012 - 0.318 * C(a), 0.010), (0.034, 0.026, 0.040), 70 + k, m["tr_tooth"], self.hd, 0.02)
        self._stone("tr_nose", (0, -0.385, 0.120), (0.072, 0.062, 0.056), 80, m["tr_hand"], self.hd, 0.02)
        # eyes as big as saucers
        self.eyes, self.lid = [], []
        k, q = 60, 90
        a, b = np.meshgrid(np.linspace(0, PI, k), np.linspace(0, 2 * PI, q, endpoint=False), indexing="ij")
        e = np.stack([np.sin(a) * np.cos(b), -np.cos(a), np.sin(a) * np.sin(b)], -1).reshape(-1, 3)
        i = (np.arange(k - 1)[:, None] * q + np.arange(q)[None]).ravel()
        j = (np.arange(k - 1)[:, None] * q + (np.arange(q)[None] + 1) % q).ravel()
        F = np.stack([i, j, j + q, i + q], 1)
        ring = np.sqrt(e[:, 0] ** 2 + e[:, 2] ** 2)
        fr = e[:, 1] < 0
        self.er, self.ring, self.fr, self.ev = 0.132, ring, fr, e
        an = np.arctan2(e[:, 2], e[:, 0])
        iris = np.array((0.560, 0.300, 0.050))[None] * (0.75 + 0.30 * np.abs(np.sin(15 * an)))[:, None] * np.interp(ring, (0.2, 0.55, 0.66), (1.15, 1.0, 0.40))[:, None]
        white = np.array((0.560, 0.510, 0.400))[None] * (1 - 0.35 * sm((ring - 0.75) / 0.25))[:, None]
        cc = np.where((fr & (ring < 0.30))[:, None], 0.004, np.where((fr & (ring < 0.66))[:, None], iris, white))
        for s in (-1, 1):
            h = H.empty("tr_eh", self.hd, (s * 0.178, -0.262, 0.262))
            o = GT._grid(f"tr_eyeb{s}", e * self.er, F, m["tr_eye"], cc, h)
            L = H.empty("tr_lid", self.hd, (s * 0.178, -0.262, 0.262))
            A_, B_ = np.meshgrid(np.linspace(0, PI, 30), np.linspace(0, PI, 30), indexing="ij")
            R_ = self.er * 1.075
            v = np.stack([R_ * np.cos(A_), R_ * np.sin(A_) * np.cos(B_), R_ * np.sin(A_) * np.sin(B_)], -1).reshape(-1, 3)
            i2 = (np.arange(29)[:, None] * 30 + np.arange(29)[None]).ravel()
            l_ = E.solid("tr_lidm", v, np.stack([i2, i2 + 1, i2 + 31, i2 + 30], 1).tolist(), m["tr_stone"], L)
            l_.modifiers.new("t", "SOLIDIFY").thickness = 0.012
            self.eyes.append(h), self.lid.append(L)
            del o
        # brows: two tufts; hair: moss, two ferns, a few mushrooms at the side of his head for ears
        self.brow = []
        for s in (-1, 1):
            b_ = H.empty("tr_br", self.hd, (s * 0.178, -0.275, 0.420))
            self._p("tr_brw", [((0, 0, 0), (0.120, 0.040, 0.026))], 1500, lambda P, N: 0.045 + 0 * P[:, 0], lambda P, N, s=s: np.stack([s * 1.0 + 0 * P[:, 0], 0 * P[:, 0], 0.35 + 0 * P[:, 0]], 1), green, 90 + s, b_)
            self.brow.append(b_)
        self._p("tr_hair", [((0, 0.12, 0.245), (0.395, 0.290, 0.205)), ((0, 0.24, 0.06), (0.365, 0.220, 0.260))], 13000, lambda P, N: 0.075 + 0.05 * np.clip(N[:, 2], 0, 1),
                lambda P, N: np.stack([0.7 * N[:, 0], 0.8 + 0 * P[:, 0], -0.55 + 0 * P[:, 0]], 1), green, 95, self.hd)
        rr = random.Random(8)
        for x, y, k_ in ((-0.12, 0.10, 0.62), (0.16, 0.20, 0.50)):
            o = D.put(D.fern(rr, D.mat("tr_fern", (0.110, 0.160, 0.030), 0.8, (0.080, 0.120, 0.024), 20, 0.0)), x, y, 0.40, k_, rr.uniform(0, 6), 0)
            o.parent = self.hd
        for s in (-1, 1):
            for z, w in ((0.115, 0.135), (0.020, 0.100)):
                q = lathe("tr_ear", [(0.0001, 0.020), (w * 0.6, 0.018), (w, 0.0), (w * 0.93, -0.012), (0.0001, -0.024)], m["tr_shelf"], self.hd, (0, 0, 0), 40)
                q.matrix_local = tr((s * 0.425, 0.05, z)) @ rot(s * -0.25, 4, "Y") @ rot(0.55, 4, "X") @ Matrix.Diagonal((1.0, 0.8, 1, 1))
        # ---- arms of root, hands of stone
        self.arm = [VI.Tube(f"tr_arm{i}", m["tr_stone"], 44, 26) for i in range(2)]
        self.hand = [B.Hand(f"tr_h{i}", m["tr_hand"], m["tr_nail"], (1, -1)[i], size=2.35, long=1.12, thin=1.32, knob=0.16) for i in range(2)]
        self.all = [*fam(R), *fam(self.hd)]
        self.hide()

    def _p(self, name, balls, n, ln, lie, tone, seed, par):
        me = GN.pelt(name, balls, n, self.m["tr_moss"], ln, lie, tone, seed, 0.60, 0.75, 0.0042)
        o = MC.put(name, me) if isinstance(me, bpy.types.Mesh) else me
        o.parent = par
        return o

    def _stone(self, name, at, r, seed, m, par, k=0.04, fn=None, cut=None, top=None):
        """An uneven ball. cut: nothing below this height (own units); top: flat above it."""
        nu, nv = 72, 44
        a, b = np.meshgrid(np.linspace(0, PI, nv), np.linspace(0, 2 * PI, nu, endpoint=False), indexing="ij")
        d = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1).reshape(-1, 3)
        q = 1 + k * np.sin(3.1 * d[:, 0] + seed) * np.sin(2.7 * d[:, 1] + 2 * seed) + k * 0.7 * np.sin(5 * d[:, 2] + 3 * d[:, 0] + seed)
        if fn:
            q = q * fn(d)
        v = d * q[:, None] * np.array(r)
        if cut is not None:
            v[:, 2] = np.maximum(v[:, 2], cut + 0.02 * np.abs(d[:, 0]))
        if top is not None:
            v[:, 2] = np.minimum(v[:, 2], top)
        i = (np.arange(nv - 1)[:, None] * nu + np.arange(nu)[None]).ravel()
        j = (np.arange(nv - 1)[:, None] * nu + (np.arange(nu)[None] + 1) % nu).ravel()
        o = E.solid(name, v, np.stack([i, i + nu, j + nu, j], 1).tolist(), m, par)
        o.location = at
        return o

    def hide(self):
        self.root.matrix_world = self.hd.matrix_world = FAR
        for a, h in zip(self.arm, self.hand):
            a.set(), h.place(None)

    def pose(self, M, yaw=0.0, nod=0.0, tilt=0.0, jaw=0.0, lids=1.0, gaze=(0.0, 0.0), brow=0.0, lean=0.0, breath=0.0, hands=(None, None), curls=(((0.35, 0.40, 0.45, 0.50), 0.4),) * 2, duck=0.0, shake=0.0,
             elbow=((-0.55, -0.10, -0.55), (0.55, -0.10, -0.55))):
        M = Matrix(M)
        self.root.matrix_world = M
        Bm = tr((0, 0, -0.10 * duck)) @ rot(lean, 4, "X") @ Matrix.Diagonal((1 + 0.012 * breath, 1 + 0.018 * breath, 1 + 0.010 * breath, 1))
        self.body.matrix_basis = Bm
        Hm = M @ Bm @ tr((shake, -0.330 - 0.06 * duck, 1.470 - 0.13 * duck)) @ rot(yaw, 4, "Z") @ rot(nod, 4, "X") @ rot(tilt, 4, "Y")
        self.H = Hm
        self.hd.matrix_world = Hm
        self.jw.matrix_basis = tr((0, 0.17, 0.02)) @ rot(0.42 * jaw, 4, "X")
        for s, e, l_, b_ in zip((-1, 1), self.eyes, self.lid, self.brow):
            p = V3((s * 0.178, -0.262, 0.262))
            e.matrix_basis = tr(p) @ rot(gaze[0] * 0.62, 4, "Z") @ rot(-gaze[1] * 0.55, 4, "X")
            l_.matrix_basis = tr(p) @ rot(1.36 - 1.52 * min(1.25, max(0.0, lids)), 4, "X")
            b_.matrix_basis = tr((s * 0.178, -0.275 - 0.012 * abs(brow), 0.430 + 0.030 * max(brow, 0) + 0.012 * lids)) @ rot(-s * 0.42 * brow, 4, "Y")
        self.eye = Hm @ V3((0, -0.37, 0.26))
        self.mouth = Hm @ V3((0, -0.38, 0.00))
        rest = (((-0.62, -0.62, 0.78), (0.10, -0.90, -0.42), (0.10, -0.40, 0.90)), ((0.62, -0.62, 0.78), (-0.10, -0.90, -0.42), (-0.10, -0.40, 0.90)))
        for i, (a, h) in enumerate(zip(self.arm, self.hand)):
            X = hands[i] if hands[i] is not None else B.grip(V3(rest[i][0]), V3(rest[i][1]), -V3(rest[i][2]))
            h.set(*curls[i]), h.place(M @ X)
            s = (-1, 1)[i]
            p0 = M @ Bm @ V3((s * 0.52, 0.02, 1.14))
            W_ = M @ X
            p3 = W_.translation
            back = (W_.to_3x3() @ V3((0, 0, -1))).normalized()
            k_ = M.to_scale().x
            mid = (p0 + p3) / 2 + M.to_3x3() @ (V3(elbow[i]) * 0.42)
            a.set([p0, p0.lerp(mid, 0.62), mid, p3 + back * 0.17 * k_, p3 + back * 0.02 * k_, p3 - back * 0.035 * k_], [q * k_ for q in (0.165, 0.128, 0.112, 0.096, 0.084, 0.076)], wob=0.05, seed=3.0 + i)
        return Hm


def moss_tone(P, N, g, k=1.0):
    n = 0.5 + 0.5 * np.sin(9 * P[:, 0] + 3 * np.sin(7 * P[:, 1])) * np.sin(8 * P[:, 2] + 2 * np.sin(6 * P[:, 0]))
    a, b, c = np.array((0.105, 0.145, 0.028)), np.array((0.190, 0.200, 0.045)), np.array((0.120, 0.085, 0.040))
    col = a + (b - a) * n[:, None]
    q = np.clip(0.55 - 0.9 * N[:, 2], 0, 0.8)[:, None]
    col = col * (1 - q) + c * q
    return col * (1 + 0.28 * g.normal(size=len(P))).clip(0.45, 1.7)[:, None] * k


# ---------------------------------------------------------------- Somebody Bigger
class Goat(GT.Goat):
    """The one we called. M may carry any scale: 0.45 is his own size, 12 is what we made of him. walk(phase): the legs go; only(Hm): nothing but the head."""

    def __init__(self, m, fur=1.0, seed=3):
        super().__init__(dict(m, geye=m["bg_eye"], gbell=m["bg_bell"]), fur, seed, True)
        for o in self.objs():
            at = o.data.color_attributes.get("tone") if hasattr(o.data, "color_attributes") else None
            if at is None:
                continue
            c = np.empty(len(at.data) * 4, np.float32)
            at.data.foreach_get("color", c)
            c = c.reshape(-1, 4)
            if "eye" in o.name:
                am = c[:, 0] > 0.15
                c[am, :3] = np.array(TURQ)[None] * (c[am, 0:1] / 0.56)
                c[~am & (c[:, 0] > 0.01), :3] = (0.030, 0.022, 0.018)
            else:
                lum = c[:, :3].mean(1, keepdims=True)
                w = np.clip((lum - 0.05) / 0.10, 0, 1)
                c[:, :3] = c[:, :3] * ((1 - w) * np.array((5.4, 4.2, 3.2)) + w * np.array((0.92, 0.80, 0.62)))
            at.data.foreach_set("color", c.ravel())
            o.data.update()

    def walk(self, M, ph, amp=0.085, up=0.055, **kw):
        """ph: turns; each foot in its own time."""
        H_ = self.pose(M, **kw)
        F_ = ((0, 0.0), (1, 0.5), (2, 0.5), (3, 0.0))
        for o, v0 in zip(self.obs, self.rest):
            n = len(o.data.vertices)
            c = np.empty(n * 3, np.float32)
            o.data.vertices.foreach_get("co", c)
            c = c.reshape(-1, 3)
            w = np.clip((0.44 - v0[:, 2]) / 0.36, 0, 1)
            for i, d in F_:
                k = (v0[:, 0] < 0 if i % 2 == 0 else v0[:, 0] >= 0) & (v0[:, 1] < 0 if i < 2 else v0[:, 1] >= 0)
                a = 2 * PI * (ph + d)
                c[k, 1] += (w[k] * amp * S(a)).astype(np.float32)
                c[k, 2] += (w[k] ** 2 * up * max(0.0, C(a))).astype(np.float32)
            o.data.vertices.foreach_set("co", c.ravel())
            o.data.update()
        for i, d in F_:
            a = 2 * PI * (ph + d)
            at = V3((-0.076 if i % 2 == 0 else 0.076, -0.206, 0)) if i < 2 else V3((-0.078 if i % 2 == 0 else 0.078, 0.316, 0))
            self.feet[i].matrix_world = Matrix(M) @ tr(at + V3((0, amp * S(a), up * max(0.0, C(a)))))
        return H_

    def only(self, Hm, **kw):
        """A head without the rest: Hm is where it is, scale included."""
        old = self.pose(Matrix.Identity(4), **kw)
        d = Matrix(Hm) @ old.inverted()
        self.root.matrix_world = FAR
        for e in (self.hd, *self.ears, *self.eyes):
            e.matrix_world = d @ e.matrix_world
        self.strap.matrix_world = self.bell.matrix_world = FAR
        for e in self.feet:
            e.matrix_world = FAR
        self.H, self.eye, self.nose = Matrix(Hm), d @ self.eye, d @ self.nose
        return self.H

    def hide(self):
        super().hide()
        for e in (*self.eyes, *self.ears, *self.feet, *([self.strap, self.bell] if getattr(self, "bell", None) else ())):
            e.matrix_world = FAR


# ---------------------------------------------------------------- us
def _buttons(p, m, key, n=4, dz=0.120):
    for i in range(n):
        SA.BY_ball(p.nm + "_bt", 0.0120, m[key], p.g.root, 18, 14).location = (0.0, -0.152 - 0.0135 * min(i, 2) + 0.004 * (i == 3), 1.215 - dz * i)


def _neck(p, m, key, r=0.084):
    lathe(p.nm + "_nb", [(0.062, 1.292), (r, 1.296), (r + 0.010, 1.318), (r + 0.003, 1.345), (0.074, 1.348)], m[key], p.g.root, (0, 0.002, 0), 48, False)


def me_(m, k=0.86):
    """Me: ten, dark curls, a coat as yellow as the last leaf."""
    p = SK._kid(m, "mpme", k, "2", "bz_hair2", "boy", "mp_coat", curls=True, jean="mp_trou")
    VI._dress(p, m, "mp_coat", VI.PUFF, "mp_coatd", 0.0, 0.0, 1.10)
    _neck(p, m, "mp_coatd"), _buttons(p, m, "mp_trou"), GK.cuffs(p, m, "mp_coatd")
    SK.benchlegs(p, m, "mp_trou"), HC.kneel(p, m, "mp_trou", "bz_boot")
    return p


def bro_(m, k=0.64):
    """My brother: five, and very pleased."""
    p = SK._kid(m, "mpbr", k, "2", "bz_hair2", "boy", "mp_bro", curls=True, jean="mp_trou")
    VI._dress(p, m, "mp_bro", SK.JUMP, "mp_brod", 0.0, 0.0, 1.05)
    _neck(p, m, "mp_brod", 0.076), GK.cuffs(p, m, "mp_brod")
    BA.cap(m, p, "mp_hat", "mp_brod", "mpbr_cap")
    return p


def mom_(m, k=0.84):
    """Mom, 1985: a puffer jacket."""
    p = SK._kid(m, "mpmo", k, "2", "bz_hair2", "boy", "mp_mom", puffs=True, jean="bz_jean")
    VI._dress(p, m, "mp_mom", VI.PUFF, "mp_momd", 0.0, 0.0, 1.16)
    _neck(p, m, "mp_momd"), GK.cuffs(p, m, "mp_momd")
    return p


def gpa_(m, k=0.88):
    """Grandpa, 1950: a wool jacket and a cap."""
    p = SK._kid(m, "mpgp", k, "2", "bz_hair2", "boy", "mp_gpa", jean="mp_trou")
    VI._dress(p, m, "mp_gpa", VI.PUFF, "mp_gpad", 0.0, 0.0, 1.05)
    _neck(p, m, "mp_gpad"), _buttons(p, m, "bz_ivory" if "bz_ivory" in m else "mp_straw"), GK.cuffs(p, m, "mp_gpad")
    BA.cap(m, p, "mp_gpad", None, "mpgp_cap")
    return p


def old1_(m, k=0.82):
    """A girl, 1880."""
    p = SK._kid(m, "mpo1", k, "3", "bz_hair", "girl", "mp_old", jean="mp_old")
    VI._dress(p, m, "mp_old", LE.SMOCK, "mp_oldd", 0.0, 0.0, 1.05)
    _neck(p, m, "mp_oldd", 0.080), GK.cuffs(p, m, "mp_oldd")
    return p


def old2_(m, k=0.80):
    """A boy, 1825: the bridge is new."""
    p = SK._kid(m, "mpo2", k, "", "bz_hair3" if "bz_hair3" in m else "bz_hair", "parted", "mp_lin", jean="mp_trou")
    VI._dress(p, m, "mp_lin", LE.SMOCK, "mp_lin", 0.0, 0.0, 1.0)
    _neck(p, m, "mp_lin", 0.080)
    h = H.empty("mpo2_hat", p.h.head)
    GN.sunhat(h, m, "mp_straw", 1.22, "mpo2_sh")
    h.matrix_local = tr((0, 0.022, 0.058)) @ rot(-0.16, 4, "X")
    return p


KIDS = dict(me=me_, bro=bro_, mom=mom_, gpa=gpa_, old1=old1_, old2=old2_)


# ---------------------------------------------------------------- things
class Lantern:
    """set(M of the ring, e): hangs under the hand and lights things."""

    def __init__(self, m, name="mp_lan"):
        e = self.root = H.empty(name)
        self.m = m
        SA.BY_ring(name + "r", 0.034, 0.0034, m["mp_iron"], e, 28, 8).location = (0, 0, -0.030)
        lathe(name + "t", [(0.0005, -0.062), (0.020, -0.064), (0.024, -0.084), (0.058, -0.104), (0.062, -0.112), (0.0005, -0.112)], m["mp_iron"], e, (0, 0, 0), 36)
        lathe(name + "b", [(0.0005, -0.236), (0.056, -0.236), (0.062, -0.246), (0.062, -0.268), (0.0005, -0.270)], m["mp_iron"], e, (0, 0, 0), 36)
        for k in range(4):
            a = PI / 4 + k * G2
            D.tube(name + "w", [V3((0.054 * C(a), 0.054 * S(a), -0.108)), V3((0.060 * C(a), 0.060 * S(a), -0.172)), V3((0.054 * C(a), 0.054 * S(a), -0.240))], 0.0028, m["mp_iron"], e)
        self.fl = lathe(name + "f", [(0.0005, -0.232), (0.016, -0.226), (0.021, -0.206), (0.012, -0.172), (0.0005, -0.140)], m["mp_flame"], e, (0, 0, 0), 24)
        self.fl.visible_shadow = False
        self.li = BZ.lamp(name + "l", "POINT", (1.0, 0.60, 0.26), 0.0, 0.05)
        self.set()

    def set(self, M=None, e=0.0, to=None):
        self.root.matrix_world = FAR if M is None else Matrix(M)
        self.li.data.energy = 0.0 if M is None else e
        p = (0, 0, -300) if M is None else (Matrix(M) @ V3((0, 0, -0.19)) if to is None else V3(to))
        self.li.location = p


def sandwich(m, name="mp_sw", k=1.0):
    """Cut across: two triangles of bread with everything in between. Lies in x, y, its point towards -Y."""
    e = H.empty(name)
    P = [(-0.075 * k, 0.045 * k), (0.075 * k, 0.045 * k), (0.0, -0.075 * k)]

    def slab(nm, z0, z1, key, grow=1.0, wav=0.0):
        n = 60
        pts = []
        for i in range(n):
            u = i / n * 3
            a, b = P[int(u) % 3], P[(int(u) + 1) % 3]
            f = u % 1
            x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            q = 1.0 - 0.10 * (1 - abs(2 * f - 1)) ** 0 * (abs(2 * f - 1) ** 6)
            pts.append((x * grow * q, y * grow * q, wav * k * S(i * 1.9)))
        rows = [[(x * s, y * s, z * k + w) for x, y, w in pts] for z, s in ((z0, 0.02), (z0, 0.96), (z0 + 0.15 * (z1 - z0), 1.0), (z1 - 0.15 * (z1 - z0), 1.0), (z1, 0.96), (z1, 0.02))]
        o = D.loft(nm, rows, m[key], e)
        for p in o.data.polygons:
            p.use_smooth = False
        return o
    slab(name + "a", -0.034, -0.012, "mp_bread"), slab(name + "b", 0.012, 0.034, "mp_bread")
    slab(name + "c", -0.010, -0.003, "mp_ham", 1.03), slab(name + "d", -0.002, 0.004, "mp_chee", 1.05), slab(name + "e", 0.005, 0.010, "mp_sal", 1.12, 0.005)
    slab(name + "f", 0.034, 0.0365, "mp_crust", 0.985), slab(name + "g", -0.0365, -0.034, "mp_crust", 0.985)
    return e


def bowl(m):
    """His bowl: a hollow stone. In it a spoon, and a web that a spider had time to finish."""
    e = H.empty("mp_bowl")
    lathe("mp_bwl", [(0.0005, 0.0), (0.110, 0.0), (0.185, 0.060), (0.215, 0.135), (0.205, 0.140), (0.170, 0.075), (0.090, 0.030), (0.0005, 0.026)], m["mp_rock"], e, (0, 0, 0), 60)
    L = []
    r = random.Random(3)
    sp = [2 * PI * i / 11 + r.uniform(-0.1, 0.1) for i in range(11)]
    for a in sp:
        L.append([(0.205 * C(a) * u, 0.205 * S(a) * u, 0.126 + 0.012 * u) for u in np.linspace(0, 1, 6)])
    for k in range(1, 9):
        q = 0.022 * k
        ring = []
        for a, b in zip(sp, sp[1:] + [sp[0] + 2 * PI]):
            for f in (0.0, 0.25, 0.5, 0.75):
                w = a + (b - a) * f
                rr = q * (1 - 0.13 * 4 * f * (1 - f))
                ring.append((rr * C(w), rr * S(w), 0.126 + 0.012 * q / 0.205 - 0.004 * 4 * f * (1 - f)))
        ring.append(ring[0])
        L.append(ring)
    E.tubes("mp_webb", L, 0.0011, m["mp_web"], e, 5)
    sp_ = H.empty("mp_spn", e)
    lathe("mp_spb", [(0.0005, 0.0), (0.030, 0.004), (0.046, 0.016), (0.044, 0.018), (0.028, 0.009), (0.0005, 0.006)], m["mp_wood"], sp_, (0, 0, 0), 30)
    D.tube("mp_sph", [V3((0.040, 0, 0.014)), V3((0.18, 0, 0.060)), V3((0.34, 0, 0.130))], 0.011, m["mp_wood"], sp_)
    sp_.matrix_local = tr((0.05, 0.02, 0.155)) @ rot(0.6, 4, "Z") @ rot(-0.1, 4, "Y")
    return e


class Dust:
    """What falls out of the cracks when somebody stands on the floor above. set(t, t0, y, amount)."""

    def __init__(self, m, n=700, seed=4):
        g = np.random.default_rng(seed)
        self.n = n
        self.x, self.d, self.v, self.s, self.k = g.uniform(-HW, HW, n), g.random(n), g.uniform(0.6, 1.5, n), g.normal(0, 0.9, n), g.uniform(-1, 1, (n, 2))
        import bazyl as BZL
        self.f = BZL.Flocks("mp_dust", n, D.mat("mp_dustm", (0.420, 0.330, 0.230), 1.0), 0.0050, seed)
        for o in (getattr(self.f, "o", None), getattr(self.f, "ob", None)):
            if o is not None:
                o.visible_shadow = False

    def set(self, t=None, t0=0.0, y=0.0, z0=-0.08, w=1.0):
        if t is None or t < t0:
            self.f.set(None)
            return
        a = t - t0 - 0.9 * self.d
        z = z0 - self.v * np.maximum(a, 0) * 0.55 - 1.3 * np.maximum(a, 0) ** 2 * 0.35
        P = np.stack([self.x + 0.10 * self.k[:, 0] * np.maximum(a, 0), np.round((y + self.s * w) / 0.27) * 0.27 + 0.13 + 0.07 * self.k[:, 1] * np.maximum(a, 0), z], 1)
        P[(a < 0) | (z < WATER)] = (0, 0, -300)
        self.f.set(P)


class Dragon:
    """What a five-year-old can call: an eye that opens in the dark of the bridge, a line of teeth, smoke. set(M, open 0..1); it looks along its -Y."""

    def __init__(self, m):
        self.m = m
        e = self.root = H.empty("mp_dra")
        k, q = 60, 120
        a, b = np.meshgrid(np.linspace(0, PI, k), np.linspace(0, 2 * PI, q, endpoint=False), indexing="ij")
        v = np.stack([np.sin(a) * np.cos(b), -np.cos(a), np.sin(a) * np.sin(b)], -1).reshape(-1, 3)
        i = (np.arange(k - 1)[:, None] * q + np.arange(q)[None]).ravel()
        j = (np.arange(k - 1)[:, None] * q + (np.arange(q)[None] + 1) % q).ravel()
        x, z = v[:, 0], v[:, 2]
        ring = np.sqrt(x * x + z * z)
        slit = np.abs(x) < 0.15 * np.sqrt(np.clip(1 - (z / 0.74) ** 2, 0, 1))
        an = np.arctan2(z, x)
        c = np.array(TURQ)[None] * (0.80 + 0.40 * np.abs(np.sin(21 * an + 3 * np.sin(5 * an))))[:, None] * np.interp(ring, (0.1, 0.5, 0.9, 1.0), (1.5, 1.1, 0.55, 0.2))[:, None]
        c = np.where((slit & (v[:, 1] < 0))[:, None], 0.0015, c)
        self.eyes, self.lids = [], []
        sk = _mossy("mp_scale", (0.028, 0.030, 0.034), (0.085, 0.080, 0.082), (0.040, 0.050, 0.050), 0.2, 7.0, 0.7, 0.55)
        for s in (-1, 1):
            h = H.empty("mp_dre", e, (s * 0.92, 0, 0))
            GT._grid(f"mp_dreye{s}", v * 0.36, np.stack([i, j, j + q, i + q], 1), m["bg_eye"], c, h)
            L = []
            for up in (1, -1):
                l_ = H.empty("mp_drl", h)
                A_, B_ = np.meshgrid(np.linspace(0, PI, 40), np.linspace(0, PI, 30), indexing="ij")
                R_ = 0.385
                w = np.stack([R_ * 1.25 * np.cos(A_), R_ * np.sin(A_) * np.cos(B_), up * R_ * np.sin(A_) * np.sin(B_)], -1).reshape(-1, 3)
                n_ = (np.arange(39)[:, None] * 30 + np.arange(29)[None]).ravel()
                o = E.solid("mp_drlm", w, np.stack([n_, n_ + 1, n_ + 31, n_ + 30], 1).tolist(), sk, l_)
                o.modifiers.new("t", "SOLIDIFY").thickness = 0.03
                L.append(l_)
            self.eyes.append(h), self.lids.append(L)
        self.set()

    def set(self, M=None, on=0.0, gaze=0.0):
        self.root.matrix_world = FAR if M is None else Matrix(M)
        for s, h, L in zip((-1, 1), self.eyes, self.lids):
            h.matrix_basis = tr((s * 0.92, 0, 0)) @ rot(-s * 0.30, 4, "Y") @ rot(gaze, 4, "Z")
            for up, l_ in zip((1, -1), L):
                l_.matrix_basis = rot(up * (1.42 - 1.18 * on * (0.86 if up > 0 else 1.0)), 4, "X")

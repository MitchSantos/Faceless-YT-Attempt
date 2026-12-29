"""EP116: a trail of breadcrumbs through a spruce wood; birds as tall as a garden shed; a cardboard box as big as a house; and the garden where our grandpa counts birds.
The wood is at the origin (the trail runs toward +Y and turns two corners), the birds' clearing at x = 60, the garden at x = 120. Metres.
Scarlet belongs to the rings, and to nothing else."""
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
import detail as D
import dresser as DR
import eire as E
import ginkgo as GK
import gott as GT
import gumnut as GN
import hag as H
import haricot as HC
import marche as MC
import murmur as MU
import salar as SA
import skogs as SK
import souris as RI
import station as Q
import tangren as TG
import umi as U
import varde as VD
import village as V
import vitrine as VI
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
G2 = PI / 2
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
FAR = tr((0, 0, -300))
HOR = Path(__file__).resolve().parents[2] / "assets" / "horror"
SCAR = (0.640, 0.020, 0.010)
HOP = 0.90                                                      # one hop
BIG = 6.6                                                       # how much bigger than life-size they are built for the wood
ST = V3((60.0, 0.0, 0.0))                                       # the clearing where they work
GX = V3((120.0, 0.0, 0.0))                                      # Grandpa's garden
BOX = V3((7.0, 27.0, 0.0))                                      # the middle of the box on the ground
BW, BD, BH = 4.8, 4.4, 3.3                                      # how big it is
POST = V3((7.0, 24.62, 0.0))                                    # where the stick stands
ROW = V3((-4.6, 20.2, 0.0))                                     # the middle of the row that holds the string
PATH = ((0.0, -7.0), (0.0, 8.2), (7.0, 8.2), (7.0, 27.4))       # the trail: two corners


def trail(s):
    """The point s metres along the trail, and the direction there."""
    for (x0, y0), (x1, y1) in zip(PATH, PATH[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        d = ((x1 - x0) / L, (y1 - y0) / L)
        if s <= L or (x1, y1) == PATH[-1]:
            return V3((x0 + d[0] * s, y0 + d[1] * s, 0)), V3((d[0], d[1], 0))
        s -= L


LONG = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(PATH, PATH[1:]))


def off_trail(x, y):
    """How far from the trail."""
    r = np.full(np.broadcast(np.asarray(x), np.asarray(y)).shape, 1e9)
    for (x0, y0), (x1, y1) in zip(PATH, PATH[1:]):
        dx, dy = x1 - x0, y1 - y0
        u = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        r = np.minimum(r, np.hypot(x - x0 - u * dx, y - y0 - u * dy))
    return r


def flat(x, y):
    """1 where the ground must be level: the trail, the box, the row, the clearing."""
    k = 1 - sm((off_trail(x, y) - 0.9) / 2.2)
    for cx, cy, r in ((BOX.x, BOX.y, 4.4), (ROW.x + 4.5, ROW.y + 1.5, 6.6), (ST.x, ST.y, 6.0)):
        k = np.maximum(k, 1 - sm((np.hypot(x - cx, y - cy) - r) / 3.0))
    return k


def hz(x, y):
    """The floor of the wood."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h = 0.30 * np.sin(0.31 * x + 0.8) * np.sin(0.27 * y) + 0.16 * np.sin(0.83 * x + 0.5 * y) + 0.05 * np.sin(2.3 * x - 1.7 * y) + 0.22
    return h * (1 - flat(x, y)) + 0.010 * np.sin(5.1 * x + 1.3) * np.sin(4.3 * y)


# ---------------------------------------------------------------- materials
def _floor(name, moss, needles, dark):
    """Moss with brown needles showing through (attribute "ndl"), lumpy."""
    m, nt, p, tc, ln, new = BA._mat(name)
    n1, n2, at, mx, rp, bp = new("ShaderNodeTexNoise"), new("ShaderNodeTexNoise"), new("ShaderNodeAttribute"), new("ShaderNodeMix"), new("ShaderNodeValToRGB"), new("ShaderNodeBump")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 3.2, 9.0
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 26.0, 7.0
    ln(tc.outputs["Object"], n1.inputs["Vector"]), ln(tc.outputs["Object"], n2.inputs["Vector"])
    at.attribute_name = "ndl"
    a1, a2 = new("ShaderNodeMath"), new("ShaderNodeMath")
    a1.operation, a2.operation = "ADD", "MULTIPLY_ADD"
    f1, f2 = (q.outputs["Fac" if "Fac" in q.outputs else 0] for q in (n1, n2))
    ln(f1, a2.inputs[0])
    a2.inputs[1].default_value, a2.inputs[2].default_value = 1.6, -0.80
    ln(a2.outputs[0], a1.inputs[0]), ln(at.outputs["Fac"], a1.inputs[1])
    ln(a1.outputs[0], rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = 0.36, 0.60, (*moss, 1), (*needles, 1)
    mx.data_type = "RGBA"
    ln(f2, mx.inputs[0]), ln(rp.outputs[0], mx.inputs[7])
    mx.inputs[6].default_value = (*dark, 1)
    ln(mx.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.96
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.8, 0.05
    ln(f2, bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    return m


FEATH = dict(                                                   # back, crown, cheek, bib, belly, flank, wing, edge
    tit=((0.150, 0.150, 0.140), (0.020, 0.020, 0.024), (0.640, 0.610, 0.560), (0.022, 0.021, 0.024), (0.560, 0.510, 0.430), (0.420, 0.320, 0.210), (0.070, 0.072, 0.080), (0.420, 0.410, 0.390)),
    white=((0.700, 0.700, 0.690), (0.740, 0.740, 0.730), (0.780, 0.780, 0.770), (0.740, 0.740, 0.730), (0.760, 0.755, 0.740), (0.720, 0.710, 0.690), (0.600, 0.605, 0.610), (0.780, 0.780, 0.780)),
    wren=((0.200, 0.120, 0.070), (0.170, 0.100, 0.060), (0.420, 0.320, 0.220), (0.450, 0.360, 0.260), (0.420, 0.320, 0.215), (0.260, 0.160, 0.095), (0.120, 0.072, 0.044), (0.330, 0.220, 0.130)),
    nut=((0.150, 0.200, 0.250), (0.130, 0.180, 0.230), (0.600, 0.570, 0.520), (0.560, 0.520, 0.460), (0.500, 0.420, 0.320), (0.360, 0.240, 0.150), (0.080, 0.105, 0.135), (0.340, 0.390, 0.430)),
)


def mats():
    m = BE.mats()
    n, g = D.mat, Q.gloss
    m["th_floor"] = _floor("th_floor", (0.052, 0.084, 0.040), (0.118, 0.076, 0.046), (0.016, 0.018, 0.014))
    m["th_lawn"] = _floor("th_lawn", (0.110, 0.170, 0.055), (0.150, 0.170, 0.070), (0.050, 0.075, 0.028))
    m["th_bark"] = SK.barkmat("th_bark", (0.128, 0.106, 0.092), (0.034, 0.028, 0.026), (0.050, 0.075, 0.034))
    m["th_mosst"] = n("th_mosst", (0.062, 0.092, 0.036), 0.96, (0.034, 0.048, 0.022), 14, 1.0)
    m["th_fern"], m["th_fir"] = n("th_fern", (0.062, 0.130, 0.056), 0.75, (0.040, 0.084, 0.036), 3, 0.2), n("th_fir", (0.026, 0.056, 0.036), 0.85, (0.014, 0.032, 0.022), 2, 0.3)
    m["th_rock"] = n("th_rock", (0.130, 0.140, 0.140), 0.95, (0.054, 0.076, 0.044), 2.2, 0.8)
    m["th_twig"], m["th_twigl"] = n("th_twig", (0.150, 0.105, 0.070), 0.9, (0.080, 0.055, 0.038), 22, 0.7), n("th_twigl", (0.520, 0.380, 0.225), 0.8, (0.430, 0.300, 0.170), 30, 0.3)
    m["th_crumb"] = n("th_crumb", (0.720, 0.520, 0.285), 0.95, (0.560, 0.350, 0.160), 46, 1.0)
    m["th_crust"] = n("th_crust", (0.420, 0.215, 0.080), 0.7, (0.300, 0.140, 0.052), 30, 0.4)
    m["th_card"], m["th_cardi"] = n("th_card", (0.440, 0.290, 0.165), 0.92, (0.390, 0.250, 0.140), 1.2, 0.12), n("th_cardi", (0.400, 0.258, 0.145), 0.95, (0.340, 0.214, 0.116), 0.9, 0.12)
    m["th_flute"] = n("th_flute", (0.520, 0.355, 0.210), 0.95, (0.440, 0.290, 0.165), 6, 0.2)
    m["th_tape"] = g(n("th_tape", (0.360, 0.215, 0.090), 0.35, (0.300, 0.175, 0.070), 3, 0.15), 0.28, 0.5)
    m["th_print"] = VD.printed("th_print", "crumbs/carton.png")[0]
    m["th_twine"] = n("th_twine", (0.620, 0.520, 0.360), 0.95, (0.400, 0.315, 0.200), 60, 0.8)
    for k in ("r412", "r367", "r7", "ruler", "book_birds", "book_kids", "dial"):
        m["th_" + k] = VD.printed("th_" + k, f"crumbs/{k}.png")[0]
    for k in ("r412", "r367", "r7"):
        p = m["th_" + k].node_tree.nodes["Principled BSDF"]
        p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.32, 0.5
    m["th_ring"] = g(n("th_ring", SCAR, 0.3), 0.30, 0.5)
    m["th_ring"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*SCAR, 1)
    m["th_ring"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.22
    m["th_ringi"] = BI._metal(n("th_ringi", (0.330, 0.012, 0.008), 0.4), 0.3)
    # birds
    m["th_beak"], m["th_beakd"] = g(n("th_beak", (0.050, 0.046, 0.048), 0.4, (0.030, 0.028, 0.030), 60, 0.12), 0.36, 0.45), n("th_beakd", (0.110, 0.036, 0.030), 0.6)
    m["th_leg"] = g(VD.stripes("th_leg", [(0.115, 0.096, 0.086), (0.150, 0.128, 0.114), (0.072, 0.058, 0.052)], 0.0125, "Z", 0.6, 0.0, on="Object"), 0.55, 0.35)
    m["th_eye"] = g(n("th_eye", (0.006, 0.005, 0.005), 0.05), 0.04, 0.8)
    m["th_spark"] = V.emit("th_spark", (1.0, 0.97, 0.90), 5.0)[0]
    m["th_down"], m["th_quill"] = GN.furmat("th_down", 0.10), GN.tonemat("th_quill", 0.72, 0.18)
    # Grandpa's table
    m["th_enam"], m["th_tin"] = g(n("th_enam", (0.500, 0.560, 0.480), 0.35, (0.460, 0.520, 0.440), 6, 0.05), 0.30, 0.5), BI._metal(n("th_tin", (0.520, 0.515, 0.500), 0.35, (0.420, 0.415, 0.400), 30, 0.08), 0.75)
    m["th_ink"], m["th_cover"] = n("th_ink", (0.024, 0.022, 0.028), 0.6), n("th_cover", (0.070, 0.115, 0.095), 0.8, (0.052, 0.088, 0.072), 40, 0.2)
    m["th_page"] = n("th_page", (0.700, 0.640, 0.500), 0.95, (0.640, 0.580, 0.450), 30, 0.1)
    m["th_table"], m["th_plank"] = U._wood("th_table", (0.330, 0.235, 0.150), (0.200, 0.135, 0.082), "x", 5.0, 0.4), U._wood("th_plank", (0.260, 0.225, 0.185), (0.150, 0.125, 0.100), "x", 4.0, 0.6)
    m["th_plankz"] = U._wood("th_plankz", (0.260, 0.225, 0.185), (0.150, 0.125, 0.100), "z", 4.0, 0.6)
    m["th_wall"], m["th_roof"], m["th_trim"] = VD.stripes("th_wall", [(0.340, 0.390, 0.350), (0.290, 0.335, 0.300)], 0.22, "Z", 0.5, 0.0, on="Object"), n("th_roof", (0.115, 0.105, 0.105), 0.9, (0.070, 0.064, 0.066), 8, 0.6), n("th_trim", (0.620, 0.600, 0.540), 0.7)
    m["th_pane"], m["th_door"] = g(n("th_pane", (0.030, 0.040, 0.044), 0.1), 0.08, 0.7), n("th_door", (0.105, 0.150, 0.170), 0.6, (0.085, 0.122, 0.140), 8, 0.1)
    m["th_blade"] = GN.tonemat("th_blade", 0.7, 0.2, 0.3)
    m["th_hedge"] = GK.fanmat("th_hedge", ((0.050, 0.092, 0.032), (0.036, 0.070, 0.026), (0.072, 0.115, 0.040)), 0.0, 0.0) if False else n("th_hedge", (0.050, 0.092, 0.032), 0.9, (0.026, 0.050, 0.018), 9, 1.0)
    m["th_far"] = n("th_far", (0.060, 0.095, 0.085), 1.0, (0.040, 0.066, 0.060), 0.2, 0.2)
    # people
    P = dict(th_och=(0.400, 0.300, 0.105), th_ochd=(0.300, 0.220, 0.075), th_sky=(0.200, 0.290, 0.390), th_skyd=(0.150, 0.220, 0.300), th_jean=(0.070, 0.090, 0.130), th_corc=(0.180, 0.135, 0.090), th_gold=(0.190, 0.205, 0.130), th_gtr=(0.150, 0.140, 0.130), th_sock=(0.420, 0.410, 0.380), th_sockd=(0.200, 0.215, 0.240))
    for k, c in P.items():
        m[k] = n(k, c, 0.95, tuple(0.82 * q for q in c), 170, 0.25)
    m["th_sockk"] = VD.stripes("th_sockk", [(0.420, 0.410, 0.380), (0.330, 0.322, 0.300)], 0.0056, "X", 0.9, 0.0, on="Object")
    m["th_shoe"], m["th_well"] = n("th_shoe", (0.105, 0.070, 0.048), 0.7, (0.070, 0.046, 0.032), 40, 0.2), g(n("th_well", (0.105, 0.160, 0.150), 0.4), 0.30, 0.45)
    m["th_bag"] = n("th_bag", (0.420, 0.315, 0.205), 0.95, (0.340, 0.250, 0.158), 16, 0.4)
    for k, a, b in (("th_floor", 0.018, 0.86), ("th_bark", 0.022, 0.90), ("th_mosst", 0.022, 0.90), ("th_fern", 0.022, 0.86), ("th_fir", 0.022, 0.92), ("th_rock", 0.022, 0.86), ("th_twig", 0.020, 0.86), ("th_down", 0.010, 0.60), ("th_quill", 0.010, 0.60), ("th_far", 0.010, 0.94),
                    ("th_hedge", 0.004, 0.70), ("th_lawn", 0.004, 0.70)):
        BI.air(m[k], a, b)
    return m


# ---------------------------------------------------------------- the birds
_MESH = {}


def _down(m, pal, lite):
    """The two pelts of one sort of bird, built once."""
    if (pal, lite) in _MESH:
        return _MESH[pal, lite]
    BACK, CROWN, CHEEK, BIB, BELLY, FLANK, WING, EDGE = (np.array(q) for q in FEATH[pal])
    one = lambda P: np.ones((len(P), 1))                        # noqa: E731
    z3 = lambda x, y, z: np.array((x, y, z), float)             # noqa: E731

    def tb(P, N):
        up = sm((N[:, 2] + 0.02 + 0.22 * (P[:, 1] > 0)) / 0.34)
        c = GN.mix(one(P) * BELLY, one(P) * FLANK, sm((np.abs(P[:, 0]) - 0.060) / 0.05) * sm((0.24 - P[:, 2]) / 0.08))
        c = GN.mix(c, one(P) * BACK, up)
        return GN.mix(c, one(P) * BIB, sm((0.070 - np.abs(P[:, 0])) / 0.02) * sm((-P[:, 1] - 0.10) / 0.03) * sm((P[:, 2] - 0.232) / 0.03))

    def th(P, N):
        c = one(P) * CHEEK
        c = GN.mix(c, one(P) * CROWN, sm((P[:, 2] - 0.030 - 0.10 * np.maximum(0.0, P[:, 1])) / 0.014))
        return GN.mix(c, one(P) * BIB, sm((0.052 - np.abs(P[:, 0]) - 0.25 * (P[:, 2] + 0.03)) / 0.015) * sm((-P[:, 1] - 0.010) / 0.02) * sm((-0.020 - P[:, 2]) / 0.014))
    n1, n2, k = (9000, 5200, 1.9) if lite else (44000, 26000, 1.0)
    body = [((0, -0.045, 0.215), (0.140, 0.132, 0.142)), ((0, 0.050, 0.182), (0.140, 0.165, 0.128)), ((0, 0.170, 0.158), (0.076, 0.098, 0.062))]
    head = [((0, 0, 0), (0.104, 0.106, 0.098)), ((0, 0.052, -0.052), (0.098, 0.088, 0.088))]
    a = GN.pelt("th_dn", body, n1, m["th_down"], lambda P, N: 0.044, lambda P, N: z3(0, 1.0, -0.40), tb, 3, 0.20, 0.75, 0.0017 * k)
    b = GN.pelt("th_dn", head, n2, m["th_down"], lambda P, N: np.where(P[:, 1] < -0.074, 0.013, 0.026), lambda P, N: z3(0, 1.0, -0.22), th, 4, 0.18, 0.75, 0.0012 * k)
    _MESH[pal, lite] = (a, b)
    return a, b


def _vanes(m, pal):
    """The feathers of a wing (own left; the other one is its mirror) and of the tail, built once."""
    if ("v", pal) in _MESH:
        return _MESH["v", pal]
    BACK, CROWN, CHEEK, BIB, BELLY, FLANK, WING, EDGE = (np.array(q) for q in FEATH[pal])

    def one(pts, w, tip=0.5, n=9, k=7, up=(0, 0, 1), base=0.55, bow=0.25):
        """One feather along a line of points: rows across, dark along the shaft, a pale edge."""
        P = SA.catmull(np.array(pts, float), n)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        X = np.cross(T, np.array(up, float))
        X /= np.linalg.norm(X, axis=1)[:, None]
        N = np.cross(X, T)
        V_, C_ = [], []
        for i, u in enumerate(np.linspace(0, 1, n)):
            r = w * (base + (1 - base) * min(1.0, u / 0.35)) * math.sqrt(max(0.0, 1 - max(0.0, (u - (1 - tip)) / tip) ** 2.2)) + 0.0006
            for v in np.linspace(-1, 1, k):
                V_.append(P[i] + X[i] * v * r + N[i] * (-bow * r * v * v)), C_.append(WING * (0.75 + 0.5 * abs(v)) if abs(v) < 0.70 else EDGE * (0.9 if v > 0 else 0.7))
        return np.array(V_), [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)], np.array(C_)

    def put(nm, L):
        V_, F, C_, b = [], [], [], 0
        for v, f, c in L:
            V_.append(v), F.extend(tuple(q + b for q in t) for t in f), C_.append(c)
            b += len(v)
        return GN.tonemesh(nm, np.concatenate(V_), np.array(F), np.concatenate(C_), m["th_quill"])
    # the folded wing: lying on the side of the body, its root at the shoulder (0.128, -0.080, 0.262)
    side = lambda y, z: 0.146 * math.sqrt(max(0.04, 1 - ((y - 0.02) / 0.235) ** 2)) * math.sqrt(max(0.10, 1 - ((z - 0.200) / 0.150) ** 2)) + 0.016    # noqa: E731
    L = []
    for i in range(7):                                          # the long ones, one over the other
        q = i / 6
        z0, z1 = 0.170 + 0.075 * q, 0.150 + 0.035 * q
        L.append(one([(side(y, z) + 0.0022 * (6 - i), y, z) for y, z in ((-0.045 + 0.05 * q, z0), (0.05, 0.5 * (z0 + z1) + 0.008), (0.155, z1 + 0.004), (0.275 - 0.075 * q, z1 - 0.004))], 0.021, 0.45, 12, 7, (1, 0, 0.25)))
    for r_, (y0, ln, nn, w, z_lo, z_hi) in enumerate(((-0.030, 0.115, 6, 0.0185, 0.168, 0.262), (-0.078, 0.095, 6, 0.0185, 0.172, 0.282))):
        for i in range(nn):
            z = z_lo + (z_hi - z_lo) * i / (nn - 1)
            L.append(one([(side(y, z_) + 0.0170 + 0.0040 * r_ + 0.0010 * (i % 2), y, z_) for y, z_ in ((y0, z), (y0 + 0.5 * ln, z - 0.004), (y0 + ln, z - 0.012))], w, 0.55, 8, 7, (1, 0, 0.25)))
    fold = put("th_wf", L)
    # the open wing: the shoulder at the origin, out along +X
    L = []
    for i in range(15):
        q = i / 14
        a = -0.10 + 1.45 * q ** 1.4
        r0 = V3((0.02 + 0.30 * min(1.0, q * 1.35), 0.012 - 0.05 * S(PI * q), 0.0))
        ln = 0.170 + 0.085 * S(PI * min(1.0, q * 0.9))
        d = V3((S(a), C(a), 0))
        L.append(one([tuple(r0 + d * ln * u + V3((0, 0, 0.0015 * i - 0.018 * u * u))) for u in (0, 0.35, 0.7, 1.0)], 0.0235, 0.4, 10, 7, (0, 0, 1)))
    for r_, (ln, w) in enumerate(((0.095, 0.022), (0.060, 0.022))):
        for i in range(13):
            q = i / 12
            a = -0.10 + 1.2 * q ** 1.5
            r0 = V3((0.01 + 0.33 * q, -0.004 - 0.05 * S(PI * q) - 0.012 * r_, 0.022 + 0.008 * r_))
            L.append(one([tuple(r0 + V3((S(a), C(a), 0)) * ln * u + V3((0, 0, 0.001 * i - 0.010 * u))) for u in (0, 0.5, 1.0)], w, 0.6, 7, 7, (0, 0, 1)))
    wide = put("th_ww", L)
    L = []
    for i in (0, 5, 1, 4, 2, 3):                                # the tail
        a = (i - 2.5) * 0.095
        L.append(one([(S(a) * u * 0.30 + 0.004 * (i - 2.5), 0.205 + 0.285 * u * C(a), 0.160 - 0.070 * u + 0.0022 * (3 - abs(i - 2.5))) for u in (0, 0.33, 0.66, 1.0)], 0.0235, 0.22, 11, 7, (0, 0, 1), 0.6))
    tail = put("th_tl", L)
    _MESH["v", pal] = (fold, wide, tail)
    return fold, wide, tail


class Bird:
    """A small bird of any size; it looks to -Y and stands at the origin (built 0.43 tall, five times life).
    set(M (with its scale), yaw, nod, tilt of the head, lean of the body, jaw, lids 1 open, wing 0 folded..1 open, lift of the wings, squat)."""
    HIP = V3((0, 0.012, 0.105))
    NECK = V3((0, -0.108, 0.338))

    def __init__(self, m, pal="tit", name="th_b", lite=False, ring=True):
        self.m = m
        e = self.e = H.empty(name)
        b = self.b = H.empty(name + "_y", e, self.HIP)
        o_ = tr(-self.HIP)
        bod, hd = _down(m, pal, lite)
        fold, wide, tail = _vanes(m, pal)
        q = MC.put(name + "_dn", bod, None, b)
        q.matrix_local = o_
        q = MC.put(name + "_tl", tail, None, b)
        q.matrix_local = o_
        self.f, self.w = [], []
        for s in (1, -1):
            q = MC.put(name + "_wf", fold, None, b)
            q.matrix_local = o_ @ Matrix.Diagonal((s, 1, 1, 1))
            self.f.append(q)
            r = H.empty(name + "_wr", b, V3((s * 0.098, -0.052, 0.272)) - self.HIP)
            q = MC.put(name + "_ww", wide, None, r)
            q.matrix_local = Matrix.Diagonal((s, 1, 1, 1))
            self.w.append((r, q))
        h = self.h = H.empty(name + "_h", b, self.NECK - self.HIP)
        MC.put(name + "_dh", hd, None, h)
        self.j = []
        for up in (1, -1):                                      # the beak
            r = H.empty(name + "_bk", h, (0, -0.078, -0.012))
            D.loft(name + "_bk_", [[(C(a) * 0.027 * (1 - u) ** 0.75 + 0.0008 * C(a), 0.012 - 0.108 * u, (S(a) * (0.026 if up > 0 else 0.020) * (1 - u) ** 0.8 if S(a) * up > 0 else 0) - 0.010 * u * u) for a in [2 * PI * i / 28 for i in range(28)]] for u in np.linspace(0, 1, 13)],
                   m["th_beak"], r)
            self.j.append(r)
        q = SA.BY_ball(name + "_mo", 0.016, m["th_beakd"], h, 14, 10)
        q.location, q.scale = (0, -0.078, -0.012), (1.1, 1.2, 0.5)
        for s in (-1, 1):
            q = SA.BY_ball(name + "_ns", 0.0032, m["th_ink"], self.j[0], 10, 8)
            q.location, q.scale = (s * 0.0165, -0.018, 0.0125), (0.7, 1.7, 0.8)
        self.ld = []
        for s in (-1, 1):
            r = H.empty(name + "_ey", h, (s * 0.0830, -0.050, 0.020))
            r.rotation_euler = (0, 0, s * 0.52)                 # +X out of the head
            SA.BY_ball(name + "_ey_", 0.0215, m["th_eye"], r, 28, 20)
            SA.BY_ball(name + "_eg", 0.0046, m["th_spark"], r, 12, 10).location = (s * 0.0165, -0.0085, 0.0100)
            SA.BY_ball(name + "_eg", 0.0021, m["th_spark"], r, 10, 8).location = (s * 0.0190, 0.0050, -0.0060)
            q = SA.BY_ball(name + "_lr", 1.0, m["th_leg"], r, 24, 12)                # the bare rim round it
            q.scale, q.location = (0.0080, 0.0262, 0.0262), (s * 0.0035, 0, 0)
            ld = H.empty(name + "_ld", r)
            pr = [(0.0001 + 0.0232 * S(a), 0.0232 * C(a)) for a in np.linspace(0.02, G2, 12)]
            lathe(name + "_ld_", pr, m["th_leg"], ld, (0, 0, 0), 26, False).data.shade_smooth()
            self.ld.append((ld, s))
        self.leg = []
        for s in (-1, 1):
            r = H.empty(name + "_lg", e, (s * 0.052, 0.012, 0.0))
            E.tubes(name + "_lgt", [[(0, 0.012, 0.125), (0, 0.004, 0.070), (0, -0.002, 0.006)]], 0.0078, m["th_leg"], r, 14)
            for a in (-0.42, 0.0, 0.42, PI):
                L_ = 0.082 if a != PI else 0.060
                p = [(S(a) * L_ * u, -0.002 - C(a) * L_ * u, 0.0072 + 0.0050 * S(PI * u)) for u in (0, 0.25, 0.5, 0.75, 1.0)]
                E.tubes(name + "_lgt", [p], 0.0064, m["th_leg"], r, 12)
                c = [(S(a) * (L_ + 0.022 * u), -0.002 - C(a) * (L_ + 0.022 * u), 0.0072 - 0.0060 * u * u + 0.005 * S(PI * u)) for u in (0, 0.35, 0.7, 1.0)]
                D.loft(name + "_cl", [[(q[0] + C(t) * 0.0048 * (1 - 0.9 * i / 3), q[1], q[2] + S(t) * 0.0048 * (1 - 0.9 * i / 3)) for t in [2 * PI * j / 10 for j in range(10)]] if abs(S(a)) < 0.99 else [] for i, q in enumerate(c)], m["th_beak"], r)
            self.leg.append(r)
        if ring:
            lathe(name + "_rg", [(0.0092, -0.0110), (0.0104, -0.0116), (0.0112, -0.0100), (0.0112, 0.0100), (0.0104, 0.0116), (0.0092, 0.0110)], m["th_ring"], self.leg[1], (0, 0.001, 0.045), 30, False)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.wo = None
        self.set()

    def set(self, M=None, yaw=0.0, nod=0.0, tilt=0.0, lean=0.0, jaw=0.0, lids=1.0, wing=0.0, lift=0.0, squat=0.0, leg=0.0):
        self.e.matrix_world = FAR if M is None else M
        if M is None:
            return
        self.b.matrix_basis = tr(self.HIP - V3((0, 0, 0.055 * squat))) @ rot(lean, 4, "X")
        self.h.matrix_basis = tr(self.NECK - self.HIP + V3((0, 0, -0.020 * squat))) @ rot(yaw, 4, "Z") @ rot(nod - 0.75 * lean, 4, "X") @ rot(tilt, 4, "Y")
        self.j[0].rotation_euler.x, self.j[1].rotation_euler.x = -0.16 * jaw, 0.34 * jaw
        a = -0.35 + 2.25 * (1 - max(0.0, min(1.0, lids)))       # the lid comes over from above and behind
        for ld, s in self.ld:
            ld.rotation_euler = (0, s * (G2 * min(1.0, a / 1.9) if a > 0 else 0.5 * a), 0)
            ld.scale = (1.0, 1.0, 1.0) if lids < 0.985 else (0.90, 0.90, 0.60)
        w = wing > 0.02
        if w != self.wo:
            self.wo = w
            show(self.f, not w), show([o for _, o in self.w], w)
        for (r, o), s in zip(self.w, (1, -1)):
            r.rotation_euler = (0, -s * lift, -s * (1.25 * (1 - wing)))
            r.scale = (0.55 + 0.45 * wing, 1.0, 1.0)
        self.leg[1].location.z, self.leg[1].rotation_euler.x = 0.055 * leg, 0.0


# ---------------------------------------------------------------- a box, a stick, a string
class Carton:
    """A cardboard box standing on its head. set(M (middle of its footprint), a: how far its front edge (-Y) is lifted, radians). k: how thick the board is."""

    def __init__(self, m, w, d, h, k=0.055, name="th_ct", waves=54, tape=True):
        e = self.e = H.empty(name)
        r = self.r = H.empty(name + "_r", e, (0, d / 2, 0))     # it turns about its back edge
        self.d = d
        t = 0.16 * k
        o = lambda x, y, z: (x, y - d / 2, z)                   # noqa: E731
        for s in (-1, 1):                                       # two skins for every wall
            for q, key in ((0, "th_card"), (k - t, "th_cardi")):
                bx(name + "_w", o(s * (w / 2 - q - t / 2), 0, h / 2), (t, d - 2 * q, h - 2 * q if q else h), m[key], r, 0.0)
                bx(name + "_w", o(0, s * (d / 2 - q - t / 2), h / 2), (w - 2 * q - 2 * t, t, h - 2 * q if q else h), m[key], r, 0.0)
        for q, key in ((0, "th_card"), (k - t, "th_cardi")):
            bx(name + "_t", o(0, 0, h - q - t / 2), (w - 2 * q, d - 2 * q, t), m[key], r, 0.0)
        L = []                                                  # the wave between them, all round the open edge
        for s in (-1, 1):
            for a in (0, 1):
                ln = d if a else w
                n = int(waves * ln / w)
                p = []
                for i in range(n * 10 + 1):
                    u = -ln / 2 + t + (ln - 2 * t) * i / (n * 10)
                    v = (k / 2 - 1.05 * t) * S(2 * PI * i / 10)
                    c = s * ((w if a else d) / 2 - k / 2) + v
                    p.append(o(c, u, 0.0) if a else o(u, c, 0.0))
                L.append(p)
        V_, F, b = [], [], 0
        for p in L:                                             # each of them a band, as deep as a hand
            for z in (0.0, 0.10 * k / 0.055):
                V_ += [(x, y, zz + z) for x, y, zz in p]
            n = len(p)
            F += [(b + i, b + i + 1, b + n + i + 1, b + n + i) for i in range(n - 1)]
            b += 2 * n
        E.solid(name + "_wv", V_, F, m["th_flute"], r, True).modifiers.new("t", "SOLIDIFY").thickness = 0.35 * t
        ph = 0.62 * h                                           # what is printed on the front
        pw = ph * 1500 / 1050
        VD.leaflet(name + "_pr", [o(-pw / 2, -d / 2 - 0.002, 0.16 * h), o(pw / 2, -d / 2 - 0.002, 0.16 * h), o(pw / 2, -d / 2 - 0.002, 0.16 * h + ph), o(-pw / 2, -d / 2 - 0.002, 0.16 * h + ph)], [(0, 0), (1, 0), (1, 1), (0, 1)], m["th_print"], r)
        if tape:                                                # the seam and its tape, seen from inside
            bx(name + "_sm", o(0, 0, h - k - 0.002), (0.016 * w / 4.8, d - 2 * k, 0.004), m["th_ink"], r, 0.0)
            for y, l in ((-0.36 * d, 0.20 * d), (0.36 * d, 0.20 * d)):
                bx(name + "_tp", o(0, y, h - k - 0.006), (0.34 * w / 4.8, l, 0.004), m["th_tape"], r, 0.0)
            bx(name + "_to", o(0, -d / 2 - 0.004, 0.90 * h), (0.34 * w / 4.8, 0.004, 0.20 * h), m["th_tape"], r, 0.0), bx(name + "_to", o(0, 0, h + 0.003), (0.34 * w / 4.8, d, 0.004), m["th_tape"], r, 0.0)
        self.obs = [q for q in fam(e) if q.type != "EMPTY"]
        self.set()

    def set(self, M=None, a=0.0):
        self.e.matrix_world = FAR if M is None else M
        self.r.rotation_euler.x = -a

    def front(self, a):
        """How high the front edge is, and how far it has gone back."""
        return self.d * S(a), self.d * (1 - C(a))


def stick_(m, L, r, name="th_sk", seed=2):
    """A stick with a fork at its top end; stands on the origin."""
    e = H.empty(name)
    q = random.Random(seed)
    c = [(0.035 * L * S(2.4 * u + seed) * u * (1 - u) * 2, 0.03 * L * S(3.1 * u + 1.0) * u * (1 - u) * 2, L * u) for u in np.linspace(0, 1, 10)]
    a = np.linspace(0, 2 * PI, 18, endpoint=False)
    P = SA.catmull(np.array(c), 44)
    D.loft(name + "_", [[(p[0] + C(b) * r * (1.08 - 0.22 * u) * (1 + 0.10 * S(3 * b + 7 * u) + 0.05 * S(5 * b - 21 * u)), p[1] + S(b) * r * (1.08 - 0.22 * u) * (1 + 0.10 * S(3 * b + 7 * u)), p[2]) for b in a] for p, u in zip(P, np.linspace(0, 1, 44))], m["th_twig"], e)
    for u, d_, l in ((0.44, 0.7, 0.10), (0.68, 3.4, 0.16), (0.24, 5.0, 0.06)):
        p = V3(P[int(u * 43)])
        d = V3((C(d_), S(d_), 0.9)).normalized()
        D.loft(name + "_", [[tuple(p + d * l * L * v + V3((C(b), S(b), 0)) * r * 0.40 * (1 - 0.45 * v)) for b in a] for v in np.linspace(0, 1, 6)], m["th_twig"], e)
        lathe(name + "e", [(0.0001, 0.0), (r * 0.22, 0.0)], m["th_twigl"], e, tuple(p + d * l * L * 1.002), 12, False)
    for z, k in ((-0.002, 1.02), (L + 0.0005, 0.84)):
        lathe(name + "e", [(0.0001, 0.0), (r * k, 0.0)], m["th_twigl"], e, (c[-1][0] if z > 0 else 0, c[-1][1] if z > 0 else 0, z), 18, False)
    e.matrix_world = FAR
    return e


class String:
    """A string along points, with a knot round the stick. set(points, r, knot (point, how thick the stick is) or None)."""

    def __init__(self, m, name="th_st", n=90, k=8):
        self.t = VI.Tube(name, m["th_twine"], n, k)
        self.kn = H.empty(name + "_k")
        for i in range(4):
            q = SA.BY_ring(name + "_kr", 1.0, 0.16, m["th_twine"], self.kn, 28, 8)
            q.matrix_local = tr((0, 0, 0.30 * (i - 1.5))) @ rot(G2 + 0.06 * (i % 2), 4, "X")
        self.set()

    def set(self, P=None, r=0.012, knot=None):
        self.t.set(P, [r, r] if P is not None else None)
        self.kn.matrix_world = FAR if knot is None or P is None else tr(knot[0]) @ Matrix.Scale(knot[1], 4)


# ---------------------------------------------------------------- what one needs for counting
def band_(m, key, R, h, name="th_bd", par=None):
    """A ring with a number that can be read from -Y. Its axis is z."""
    e = H.empty(name, par)
    n = 64
    ar = 2.0                                                    # how far round the number goes
    row = lambda z, a0, a1, k: [(R * S(a), -R * C(a), z) for a in np.linspace(a0, a1, k)]    # noqa: E731
    P = [row(z, -ar / 2, ar / 2, 25) for z in (-h / 2, h / 2)]
    BL.sheet(name + "_n", P, [[(u, v) for u in np.linspace(0, 1, 25)] for v in (0, 1)], m["th_" + key], e)
    t = 0.10 * h
    ring = [[((R - t + (t - 0.0002) * k) * S(a), -(R - t + (t - 0.0002) * k) * C(a), z) for k, z in ((1, -h / 2), (1, h / 2), (0.7, h / 2 + 0.25 * t), (0, h / 2), (0, -h / 2), (0.7, -h / 2 - 0.25 * t), (1, -h / 2))] for a in np.linspace(0, 2 * PI, n + 1)]
    V_ = [p for q in ring for p in q]
    E.solid(name + "_b", V_, [(7 * i + j, 7 * i + j + 1, 7 * i + j + 8, 7 * i + j + 7) for i in range(n) for j in range(6)], m["th_ring"], e, True)
    e.matrix_world = FAR if par is None else e.matrix_world
    return e


class Scale:
    """A kitchen scale, 0.24 tall with a pan 0.19 wide (k times as big). set(M, kg 0..1 of a turn, down: how far the pan sinks)."""

    def __init__(self, m, name="th_sc"):
        e = self.e = H.empty(name)
        a = [2 * PI * i / 64 for i in range(64)]
        sq = lambda t, p=5.0: (abs(C(t)) ** p + abs(S(t)) ** p) ** (-1 / p)    # noqa: E731
        D.loft(name + "_bd", [[(C(t) * w * sq(t), S(t) * d * sq(t), z) for t in a] for z, w, d in ((0.0, 0.082, 0.062), (0.006, 0.086, 0.066), (0.016, 0.086, 0.066), (0.022, 0.080, 0.060), (0.120, 0.070, 0.050), (0.150, 0.060, 0.042), (0.160, 0.044, 0.032), (0.162, 0.0004, 0.0003))], m["th_enam"], e)
        f = self.f = H.empty(name + "_f", e, (0, -0.0625, 0.082))
        f.rotation_euler.x = -0.095
        n = 48
        E_ = [(0, 0, 0)] + [(0.056 * S(2 * PI * i / n), 0, 0.056 * C(2 * PI * i / n)) for i in range(n)]
        o = E.solid(name + "_dl", E_, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], m["th_dial"], f, False)
        uv = o.data.uv_layers.new(name="uv")
        for lp in o.data.loops:
            x, _, z = E_[lp.vertex_index]
            uv.data[lp.index].uv = (0.5 + x / 0.1125, 0.5 + z / 0.1125)
        SA.BY_ring(name + "_rm", 0.0575, 0.0032, m["th_tin"], f, 60, 10)
        self.nd = H.empty(name + "_nd", f, (0, -0.0030, 0))
        E.solid(name + "_n", [(-0.0021, 0, -0.012), (0.0021, 0, -0.012), (0.0006, 0, 0.044), (-0.0006, 0, 0.044)], [(0, 1, 2, 3)], m["th_ink"], self.nd, False)
        SA.BY_ball(name + "_nb", 0.0042, m["th_ink"], self.nd, 14, 10).scale = (1, 0.4, 1)
        self.pn = H.empty(name + "_pn", e)
        lathe(name + "_ps", [(0.012, 0.150), (0.012, 0.196)], m["th_tin"], self.pn, (0, 0, 0), 24, False)
        lathe(name + "_pp", MU.MI.round6([(0.0001, 0.196), (0.080, 0.198), (0.098, 0.216), (0.100, 0.214), (0.082, 0.193), (0.0001, 0.191)], 3), m["th_tin"], self.pn, (0, 0, 0), 64, False)
        for x in (-0.066, 0.066):
            for y in (-0.046, 0.046):
                lathe(name + "_ft", [(0.0001, -0.008), (0.010, -0.008), (0.011, 0.002)], m["th_ink"], e, (x, y, 0), 16, False)
        self.PAN = 0.197
        self.set()

    def set(self, M=None, kg=0.0, down=0.0):
        self.e.matrix_world = FAR if M is None else M @ tr((0, 0, 0.008))
        self.nd.rotation_euler.y, self.pn.location.z = 2 * PI * kg, -0.014 * down


def ruler_(m, name="th_rl"):
    """A wooden ruler 0.30 long, 0.0375 wide, standing on the origin, its figures toward -Y."""
    e = H.empty(name)
    bx(name + "_b", (0, 0.0018, 0.150), (0.0375, 0.0030, 0.300), m["th_twigl"], e, 0.0)
    VD.leaflet(name + "_p", [(-0.0187, -0.0001, 0.0002), (0.0187, -0.0001, 0.0002), (0.0187, -0.0001, 0.2998), (-0.0187, -0.0001, 0.2998)], [(0, 0), (1, 0), (1, 1), (0, 1)], m["th_ruler"], e)
    e.matrix_world = FAR
    return e


class Book:
    """The notebook, open, 0.30 x 0.21; its spine along Y, pages up. set(M, turn: 0..1 a leaf that goes over from right to left)."""

    def __init__(self, m, key, name="th_nb"):
        e = self.e = H.empty(name)
        w, h = 0.150, 0.210
        up = lambda x: 0.0055 + 0.0085 * math.exp(-((abs(x) - 0.030) / 0.040) ** 2) + 0.0010 - 0.0070 * math.exp(-(x / 0.010) ** 2)    # noqa: E731
        X_ = np.linspace(-w, w, 61)
        BL.sheet(name + "_pg", [[(x, y, up(x)) for x in X_] for y in (-h / 2, h / 2)], [[((x + w) / (2 * w), v) for x in X_] for v in (0, 1)], m["th_" + key], e)
        for s in (-1, 1):
            bx(name + "_cv", (s * (w / 2 + 0.002), 0, 0.0012), (w + 0.006, h + 0.010, 0.0024), m["th_cover"], e, 0.0008)
            bx(name + "_bl", (s * (w / 2 + 0.001), 0, 0.0040), (w - 0.004, h - 0.002, 0.0032), m["th_page"], e, 0.0)
        self.lf = E.solid(name + "_lf", np.zeros((26, 3)), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(12)], m["th_page"], e, True)
        self.w, self.h_ = w, h
        self.set()

    def set(self, M=None, turn=0.0):
        self.e.matrix_world = FAR if M is None else M
        on = 0.01 < turn < 0.99 and M is not None
        self.lf.hide_render = self.lf.hide_viewport = not on
        if on:
            P = []
            x, z = 0.0, 0.012
            for i in range(13):
                a = PI * turn + 0.9 * S(PI * turn) * (i / 12 - 0.5)
                P += [(x, -self.h_ / 2 + 0.002, z), (x, self.h_ / 2 - 0.002, z)]
                x, z = x + C(a) * (self.w - 0.004) / 12, z + S(a) * (self.w - 0.004) / 12
            self.lf.data.vertices.foreach_set("co", np.array(P, np.float32).ravel()), self.lf.data.update()


def pencil_(m, name="th_pc"):
    """Its point at the origin, along +Z, 0.15 long."""
    e = H.empty(name)
    lathe(name + "a", [(0.0001, 0.0), (0.0010, 0.004)], m["th_ink"], e, (0, 0, 0), 12, False), lathe(name + "b", [(0.0010, 0.004), (0.0038, 0.019)], m["th_twigl"], e, (0, 0, 0), 14, False)
    lathe(name + "c", [(0.0038, 0.019), (0.0039, 0.150), (0.0001, 0.150)], m["th_cover"], e, (0, 0, 0), 6, False)
    e.matrix_world = FAR
    return e


# ---------------------------------------------------------------- bread
def crumb_mesh(m, seed=1):
    me = HC.pebble(seed, m["th_crumb"], sub=3)
    r = np.random.default_rng(seed)
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    k = 1 + 0.16 * np.sin(5.1 * v[:, 0] + seed) * np.sin(6.3 * v[:, 1]) + 0.12 * np.sin(11 * v[:, 2] + 2 * seed) * np.sin(9 * v[:, 0]) + 0.05 * r.normal(size=len(v))
    me.vertices.foreach_set("co", (v * k[:, None]).ravel())
    return me


class Crumbs:
    """The trail: one crumb, one hop, one crumb. set(on, eaten: a function that says which are gone)."""

    def __init__(self, m):
        self.root = H.empty("th_crr")
        self.me = [crumb_mesh(m, i + 2) for i in range(3)]
        self.o, n = [], int(LONG / HOP) + 1
        r = random.Random(4)
        for i in range(n):
            p, d = trail(i * HOP)
            o = bpy.data.objects.new("th_crumb", self.me[i % 3])
            bpy.context.scene.collection.objects.link(o)
            o.parent = self.root
            o.location, o.rotation_euler, o.scale = (p.x, p.y, 0.026 + float(hz(p.x, p.y))), (r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6)), (0.040, 0.036, 0.032)
            self.o.append(o)
        self.set(False)

    def set(self, on):
        show(self.o, on)


# ---------------------------------------------------------------- the wood
class Wood:
    """Old spruces, moss, ferns. set(on)."""

    def __init__(self, m):
        n0 = set(bpy.data.objects)
        e = self.e = H.empty("th_woodr")
        gx = np.unique(np.concatenate([-np.geomspace(70, 14.2, 30), np.linspace(-14, 20, 210), np.linspace(20.4, 46, 50), np.linspace(46.3, 74, 150), np.geomspace(74.5, 130, 30)]))
        gy = np.unique(np.concatenate([-np.geomspace(70, 14.2, 30), np.linspace(-14, 40, 330), np.geomspace(40.5, 120, 40)]))
        X, Y = np.meshgrid(gx, gy, indexing="ij")
        k = np.clip(0.30 * (1 - sm((off_trail(X, Y) - 0.35) / 0.9)) + 0.25 * np.sin(0.7 * X) * np.sin(0.6 * Y), -0.3, 0.6)
        SA.gridfast("th_ground", X, Y, hz(X, Y), m["th_floor"], dict(ndl=k.astype(np.float32))).parent = e
        r, sp = random.Random(11), []
        clear = ((BOX.x, BOX.y, 4.6), (7.0, 21.5, 3.0), (3.2, 23.0, 2.6), (0.4, 21.6, 2.8), (-2.6, 21.2, 3.4), (ROW.x, ROW.y + 3.4, 3.0), (ROW.x, ROW.y - 3.4, 3.0), (ST.x, ST.y, 6.4), (ST.x, ST.y - 6, 4.6))
        fixed = [(1.05, 7.05, 1.5, 0.3), (6.0, 9.40, 1.65, 1.9), (-1.9, 3.4, 1.4, 0.8), (1.9, 0.6, 1.25, 2.2), (-1.7, -2.6, 1.5, 4.0), (9.0, 13.6, 1.6, 1.0), (4.9, 17.2, 1.45, 3.0), (-2.2, 10.6, 1.7, 5.0)]
        sp += fixed
        tries = 0
        while len(sp) < 235 and tries < 60000:
            tries += 1
            x, y = (r.uniform(-24, 34), r.uniform(-16, 60)) if len(sp) < 165 else (r.uniform(40, 82), r.uniform(-16, 30))
            if float(off_trail(x, y)) < 1.25 or any(math.hypot(x - a, y - b) < c for a, b, c in clear) or any((x - q[0]) ** 2 + (y - q[1]) ** 2 < 3.2 for q in sp):
                continue
            sp.append((x, y, r.uniform(1.15, 1.95), r.uniform(0, 6.28)))
        rr = random.Random(5)
        tm = [D.tree_mesh(rr, m["th_bark"], m["th_mosst"]) for _ in range(6)]
        for i, (x, y, s, a) in enumerate(sp):
            t = bpy.data.objects.new("th_tree", tm[i % 6])
            bpy.context.scene.collection.objects.link(t)
            t.parent, t.location, t.rotation_euler, t.scale = e, (x, y, float(hz(x, y)) - 0.06), (0, 0, a), (s, s, s * 1.15)
        self.trees = sp
        fm = [GT.fir_mesh(m["th_fir"], 31 + i, 9.0) for i in range(3)]
        g = random.Random(17)
        for i in range(3):                                      # their crowns, far up, and small ones that have no light
            up = [(x, y, 7.5 * s + g.uniform(0, 2), g.uniform(1.0, 1.5), g.uniform(0, 6.28), 0.0) for x, y, s, a in sp[i::3]]
            low_ = []
            while len(low_) < 22:
                x, y = (g.uniform(-24, 34), g.uniform(-16, 60)) if len(low_) < 15 else (g.uniform(42, 80), g.uniform(-14, 28))
                if float(off_trail(x, y)) > 3.2 and all(math.hypot(x - a, y - b) > c + 0.8 for a, b, c in clear):
                    low_.append((x, y, float(hz(x, y)) - 0.1, g.uniform(0.16, 0.42), g.uniform(0, 6.28), 0.0))
            D.merged("th_firs", fm[i], up + low_).parent = e
        fr = [D.fern(random.Random(40 + i), m["th_fern"]) for i in range(3)]
        q = random.Random(23)
        for i in range(3):
            L = []
            while len(L) < 260:
                x, y = (q.uniform(-16, 22), q.uniform(-14, 44)) if len(L) < 180 else (q.uniform(46, 76), q.uniform(-14, 22))
                f_ = float(off_trail(x, y))
                if f_ > 0.95 and all(math.hypot(x - a, y - b) > c - 0.6 for a, b, c in clear) and q.random() < 0.25 + 0.75 * (S(0.6 * x + 1.7) * S(0.5 * y) > -0.1):
                    L.append((x, y, float(hz(x, y)) - 0.02, q.uniform(0.55, 1.15), q.uniform(0, 6.28), 0.0))
            D.merged("th_ferns", fr[i], L).parent = e
        L = []
        while len(L) < 90:
            x, y = (q.uniform(-16, 22), q.uniform(-14, 44)) if len(L) < 60 else (q.uniform(46, 76), q.uniform(-14, 22))
            if float(off_trail(x, y)) > 0.8 and all(math.hypot(x - a, y - b) > c - 0.4 for a, b, c in clear):
                L.append((x, y, float(hz(x, y)) - 0.03, q.uniform(0.08, 0.34), q.uniform(0, 6.28), 0.0))
        D.merged("th_rocks", D.rock_mesh(random.Random(6), m["th_rock"], 0.6), L).parent = e
        T_ = []                                                 # twigs that have come down
        for _ in range(420):
            x, y = (q.uniform(-10, 14), q.uniform(-12, 34)) if q.random() < 0.7 else (q.uniform(52, 68), q.uniform(-12, 8))
            a, l = q.uniform(0, 6.28), q.uniform(0.08, 0.34)
            z = float(hz(x, y)) + 0.012
            T_.append([(x, y, z), (x + 0.5 * l * C(a) + 0.02, y + 0.5 * l * S(a), z + 0.010), (x + l * C(a), y + l * S(a), z)])
        E.tubes("th_twigs", T_, 0.0055, m["th_twig"], e, 6)
        # what lies down for a row of birds to stand on
        D.loft("th_log", [[(ROW.x + C(a) * 0.34 * (1 + 0.06 * S(3 * a + 5 * u)), ROW.y - 6.4 + 12.8 * u, 0.24 + S(a) * 0.34 * (1 + 0.06 * S(4 * a - 3 * u))) for a in [2 * PI * i / 30 for i in range(30)]] for u in np.linspace(0, 1, 40)], m["th_bark"], e)
        self.LOG = 0.575
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]
        self.on = None
        self.set(True)

    def set(self, on=True):
        if on != self.on:
            self.on = on
            show(self.obs, on)

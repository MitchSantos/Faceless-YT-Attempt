"""EP93: an old market square under a cathedral with one tower, and a very polite gentleman who is exactly as tall as you look.
x = 0 the square (it runs along +Y; our house is the first on the left, the cathedral closes it at y = CY), x = RX my room under the roof. Metres.
Orange belongs to him: his socks, his bow tie, the band of his hat. Nobody else wears any."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import antigua as Y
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
import fuente as FU
import gott as GT
import gumnut as GN
import hag as H
import marche as MC
import ruban as RU
import salar as SA
import skogs as SK
import soot as SO
import station as Q
import tangren as TG
import varde as VD
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
RX = 1000.0
CY = 38.0                                                       # the cathedral's front
ROW = 9.0                                                       # the house fronts stand at x = -ROW and +ROW
W5 = 5.4                                                        # the width of a house
TOWER, STUMP = -5.8, 5.8                                        # the middle of the finished tower and of the one that was never finished


def P_(tab, z):
    """Smooth columns out of a table whose first column is the height."""
    t = np.array(tab, float)
    t = t[np.argsort(t[:, 0])]
    return [np.interp(z, t[:, 0], t[:, j]) if len(t) < 3 else np.array([VI.K_PCHIP(t[:, 0], float(q), t[:, j]) for q in np.ravel(z)]) for j in range(1, t.shape[1])]


def tub(name, tab, m, par=None, n=48, e=0.92, rows=40, cap=False, fold=0.0, seed=1):
    """A limb or a coat: rows of (z, half width, half depth, how far back)."""
    zs = np.linspace(min(q[0] for q in tab), max(q[0] for q in tab), rows)
    w, d, y = P_(tab, zs)
    a = np.linspace(0, 2 * PI, n, endpoint=False)
    r = np.random.default_rng(seed)
    ph = r.uniform(0, 2 * PI, 6)
    R = []
    for i, z in enumerate(zs):
        f = 1 + fold * (np.sin(3 * a + ph[0] + 19 * z) * 0.4 + np.sin(5 * a + ph[1] - 11 * z) * 0.35 + np.sin(2 * a + ph[2] + 31 * z) * 0.4)
        x = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** e * w[i] * f
        yy = y[i] - np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e * d[i] * f
        R.append([(float(p), float(q), float(z)) for p, q in zip(x, yy)])
    return D.loft(name, R, m, par, cap=cap)


# ---------------------------------------------------------------- what things are made of
def jarglass(name, col=(0.75, 0.90, 0.92)):
    """A jam jar: nothing in the middle, bright at the edges."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N = lambda q: nt.nodes.new("ShaderNode" + q)    # noqa: E731
    b, t, x, lw, mr = nt.nodes["Principled BSDF"], N("BsdfTransparent"), N("MixShader"), N("LayerWeight"), N("MapRange")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = (*col, 1), 0.04, 0.9
    t.inputs[0].default_value = (0.975, 0.995, 0.990, 1)
    lw.inputs["Blend"].default_value = 0.22
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.006, 0.42
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], x.inputs[0])
    nt.links.new(t.outputs[0], x.inputs[1]), nt.links.new(b.outputs[0], x.inputs[2]), nt.links.new(x.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def mats():
    m = BC.mats()
    n, g = D.mat, Q.gloss
    for k, v in MC.city_mats({}).items():
        m.setdefault(k, v)
    # him
    m["be_coat"], m["be_lapel"] = n("be_coat", (0.034, 0.040, 0.062), 0.75, (0.026, 0.031, 0.050), 210, 0.25), g(n("be_lapel", (0.020, 0.023, 0.034), 0.3), 0.30, 0.5)
    m["be_stripe"] = VD.stripes("be_stripe", ((0.150, 0.150, 0.160), (0.052, 0.053, 0.060), (0.052, 0.053, 0.060)), 0.034, "X", 0.04)
    m["be_orange"], m["be_oranged"] = n("be_orange", (0.880, 0.230, 0.012), 0.8, (0.760, 0.175, 0.008), 300, 0.3), g(n("be_oranged", (0.850, 0.215, 0.012), 0.4, (0.720, 0.165, 0.008), 9, 0.05), 0.35, 0.5)
    m["be_shoe"] = g(n("be_shoe", (0.012, 0.011, 0.012), 0.1), 0.09, 0.7)
    m["be_white"] = n("be_white", (0.720, 0.700, 0.650), 0.7, (0.660, 0.640, 0.590), 160, 0.1)
    m["be_skin"] = n("be_skin", (0.600, 0.425, 0.330), 0.48, (0.520, 0.340, 0.255), 24, 0.05)
    m["be_nail"] = n("be_nail", (0.660, 0.480, 0.400), 0.35)
    m["be_hair"] = n("be_hair", (0.110, 0.095, 0.085), 0.5, (0.060, 0.050, 0.045), 90)
    m["be_btn"], m["_btn"] = V.emit("be_btn", (1.0, 0.62, 0.22), 0.0)
    m["_btn"].inputs["Base Color"].default_value, m["_btn"].inputs["Metallic"].default_value, m["_btn"].inputs["Roughness"].default_value = (0.700, 0.460, 0.140, 1), 1.0, 0.28
    m["be_slate"] = n("be_slate", (0.070, 0.080, 0.100), 0.55, (0.040, 0.046, 0.060), 7.0, 0.35)
    m["be_hat"] = n("be_hat", (0.060, 0.068, 0.088), 0.6, (0.036, 0.042, 0.056), 40, 0.35)
    m["be_gold"] = BI._metal(n("be_gold", (0.820, 0.560, 0.160), 0.30), 1.0)
    # the town
    m["be_lime"] = BZ.blocks("be_lime", (0.400, 0.370, 0.310), (0.310, 0.285, 0.240), (0.200, 0.180, 0.150), 0.95, 0.44, 0.5)
    m["be_limes"] = n("be_limes", (0.450, 0.415, 0.350), 0.9, (0.340, 0.310, 0.260), 2.2, 0.35)
    for i, (a, b) in enumerate((((0.230, 0.090, 0.058), (0.160, 0.060, 0.040)), ((0.300, 0.130, 0.075), (0.215, 0.090, 0.052)), ((0.130, 0.066, 0.052), (0.088, 0.044, 0.036)))):
        m[f"be_brick{i}"] = BZ.blocks(f"be_brick{i}", a, b, (0.300, 0.275, 0.240), 0.23, 0.075, 0.5, False, 0.009)
    for i, (a, b) in enumerate((((0.560, 0.530, 0.460), (0.480, 0.450, 0.390)), ((0.500, 0.390, 0.200), (0.430, 0.330, 0.165)), ((0.170, 0.255, 0.290), (0.140, 0.215, 0.250)))):
        m[f"be_plast{i}"] = n(f"be_plast{i}", a, 0.92, b, 2.4, 0.15)
    m["be_tile"] = n("be_tile", (0.150, 0.062, 0.042), 0.8, (0.085, 0.040, 0.030), 3.0, 0.5)
    m["be_blue"] = n("be_blue", (0.215, 0.245, 0.265), 0.70, (0.130, 0.150, 0.168), 7.0, 0.30)
    m["be_dim"] = n("be_dim", (0.085, 0.075, 0.070), 0.95, (0.060, 0.055, 0.054), 0.4)
    m["be_frame"], m["be_dark"] = n("be_frame", (0.560, 0.540, 0.480), 0.6), g(n("be_dark", (0.020, 0.028, 0.038), 0.08), 0.06, 0.7)
    for i, a in enumerate(((0.030, 0.090, 0.075), (0.120, 0.026, 0.024), (0.030, 0.050, 0.110))):
        m[f"be_door{i}"] = g(n(f"be_door{i}", a, 0.4, tuple(0.75 * q for q in a), 9, 0.08), 0.36, 0.5)
    m["_lit"] = []
    for i, c in enumerate(((1.0, 0.63, 0.27), (1.0, 0.70, 0.36), (1.0, 0.58, 0.24), (1.0, 0.66, 0.30))):    # group 0 is always on, the others when people come to look
        m[f"be_lit{i}"], q = V.emit(f"be_lit{i}", c, 0.0)
        q.inputs["Base Color"].default_value, q.inputs["Roughness"].default_value = (0.030, 0.034, 0.040, 1), 0.12
        m["_lit"].append(q)
    m["be_rose"], m["_rose"] = V.emit("be_rose", (1.0, 0.60, 0.26), 0.0)
    m["_rose"].inputs["Base Color"].default_value = (0.030, 0.034, 0.040, 1)
    m["be_cob"] = Y.stones("be_cob", (0.215, 0.200, 0.185), (0.140, 0.134, 0.130), (0.050, 0.046, 0.042), 6.4)[0]
    K.wet(m["be_cob"], 0.10, 0.62, 0.55)
    m["bars"], m["gas"] = BI._metal(n("be_iron", (0.036, 0.034, 0.034), 0.45, (0.022, 0.020, 0.020), 30, 0.2), 0.4), V.emit("be_gas", (1.0, 0.70, 0.36), 14.0)[0]
    # us
    m["be_cream"], m["be_creamd"] = n("be_cream", (0.600, 0.540, 0.420), 0.95, (0.500, 0.445, 0.335), 230, 0.5), n("be_creamd", (0.520, 0.465, 0.355), 0.95, (0.430, 0.380, 0.285), 260, 0.6)
    m["be_green"], m["be_greenp"] = n("be_green", (0.040, 0.150, 0.100), 0.95, (0.030, 0.115, 0.078), 230, 0.5), n("be_greenp", (0.120, 0.260, 0.190), 0.95, (0.090, 0.200, 0.145), 260, 0.5)
    m["be_lilac"], m["be_lilacd"] = n("be_lilac", (0.400, 0.330, 0.520), 0.95, (0.340, 0.275, 0.450), 240, 0.35), n("be_lilacd", (0.560, 0.520, 0.600), 0.95, (0.480, 0.440, 0.520), 240, 0.35)
    m["be_old"], m["be_silver"], m["be_skirt"] = n("be_old", (0.545, 0.375, 0.285), 0.55, (0.480, 0.310, 0.230), 26, 0.06), n("be_silver", (0.520, 0.510, 0.490), 0.5, (0.360, 0.350, 0.335), 420), n("be_skirt", (0.130, 0.075, 0.085), 0.95, (0.098, 0.055, 0.064), 240, 0.35)
    m["be_card"], m["be_shawl"], m["be_apron"] = n("be_card", (0.105, 0.120, 0.215), 0.95, (0.080, 0.092, 0.170), 230, 0.5), n("be_shawl", (0.300, 0.270, 0.300), 0.95, (0.225, 0.200, 0.225), 180, 0.6), n("be_apron", (0.420, 0.420, 0.430), 0.95, (0.360, 0.360, 0.370), 260, 0.3)
    for k, a in dict(must=(0.400, 0.290, 0.080), plum=(0.180, 0.060, 0.120), sage=(0.160, 0.235, 0.160), slate=(0.110, 0.150, 0.200), oat=(0.440, 0.395, 0.310), navy=(0.030, 0.045, 0.090), wine=(0.250, 0.030, 0.042), choc=(0.090, 0.055, 0.036), teal=(0.030, 0.170, 0.175)).items():
        m["be_" + k] = n("be_" + k, a, 0.93, tuple(0.8 * q for q in a), 230, 0.4)
    # my room
    m["be_floor"] = BC.boards("be_floor", (0.300, 0.165, 0.080), (0.200, 0.105, 0.050), 0.110)
    m["be_plank"], m["be_plankd"] = BC.boards("be_plank", (0.330, 0.215, 0.120), (0.245, 0.155, 0.085), 0.130), n("be_plankd", (0.120, 0.075, 0.042), 0.85, (0.080, 0.050, 0.028), 14, 0.3)
    m["be_shelf"] = n("be_shelf", (0.360, 0.230, 0.125), 0.7, (0.290, 0.180, 0.095), 18, 0.12)
    m["be_room"] = n("be_room", (0.150, 0.225, 0.240), 0.93, (0.130, 0.198, 0.212), 5, 0.06)
    m["be_jar"], m["be_lid"] = jarglass("be_jar"), BI._metal(n("be_lid", (0.560, 0.545, 0.500), 0.32, (0.460, 0.445, 0.405), 60, 0.05), 0.9)
    m["be_jam"], m["be_jam2"], m["be_pick"] = g(n("be_jam", (0.330, 0.020, 0.030), 0.12), 0.10, 0.6), g(n("be_jam2", (0.300, 0.150, 0.030), 0.12), 0.10, 0.6), g(n("be_pick", (0.110, 0.140, 0.030), 0.12), 0.10, 0.6)
    m["be_label"] = n("be_label", (0.640, 0.610, 0.520), 0.9)
    m["be_black"] = n("be_black", (0.010, 0.010, 0.012), 0.9)
    m["be_moon"], m["_moon"] = V.emit("be_moon", (0.94, 0.95, 1.0), 0.0)
    m["be_note"] = n("be_note", (0.330, 0.440, 0.330), 0.8, (0.255, 0.350, 0.260), 40, 0.1)
    m["be_noted"] = n("be_noted", (0.090, 0.170, 0.100), 0.8)
    for k in ("be_dim", "be_tile"):                             # the far roofs go into the blue of the evening
        BI.air(m[k], 0.0065, 0.92)
    return m


# ---------------------------------------------------------------- a steeple: the cathedral has one, and so has his hat
def steeple(name, m, par, r0, h, key="be_slate", n=8, rows=22, flare=0.0):
    """Eight sides, laid in courses of slates; a ball and a weathercock on top. Its foot at z = 0. Returns the objects."""
    O, R = [], []
    ang = [2 * PI * i / n + PI / n for i in range(n)]
    for j in range(rows):
        u0, u1 = j / rows, (j + 1) / rows
        f = lambda u: r0 * ((1 - u) ** 1.06 * (1 + flare * (1 - u) ** 6) + 0.030)    # noqa: E731
        for u, o in ((u0, 1.045 if j else 1.0), (u1, 0.992)):    # every course hangs a little over the one below
            q = f(u) * o
            ring = []
            for a, b in zip(ang, ang[1:] + ang[:1]):
                b = b if b > a else b + 2 * PI
                for k in range(4):
                    s = k / 4
                    ring.append((q * (C(a) * (1 - s) + C(b) * s), q * (S(a) * (1 - s) + S(b) * s), h * u))
            R.append(ring)
    v, F = [], []
    N_ = len(R[0])
    for i, ring in enumerate(R):
        v += ring
        if i:
            F += [((i - 1) * N_ + k, (i - 1) * N_ + (k + 1) % N_, i * N_ + (k + 1) % N_, i * N_ + k) for k in range(N_)]
    F.append(tuple(range((len(R) - 1) * N_, len(R) * N_)))
    O.append(E.solid(name + "_sp", v, F, m[key], par, False))
    q = r0 * 0.30                                               # ball, rod, cock
    O.append(lathe(name + "_rod", [(q * 0.10, h * 0.99), (q * 0.10, h + q * 1.5), (q * 0.0001, h + q * 1.5)], m["be_gold"], par, (0, 0, 0), 12, False))
    O.append(lathe(name + "_ball", [(q * 0.30 * S(a) + 1e-5, h + q * 0.42 - q * 0.30 * C(a)) for a in np.linspace(0, PI, 14)], m["be_gold"], par, (0, 0, 0), 20, False))
    COCK = [(-0.95, 0.10), (-0.72, 0.42), (-0.98, 0.62), (-0.70, 0.86), (-0.40, 0.72), (-0.22, 0.42), (0.10, 0.36), (0.30, 0.62), (0.28, 0.84), (0.40, 0.98), (0.52, 0.90), (0.60, 0.72), (0.80, 0.62), (0.60, 0.56), (0.50, 0.20), (0.22, -0.05), (-0.10, -0.12), (-0.50, -0.06)]
    c = A.flat(name + "_cock", [(x * q * 0.9, z * q * 0.9) for x, z in COCK], [], q * 0.07, m["be_gold"], par, 0.0, 0.0)
    c.location = (0, 0, h + q * 1.55)
    c.rotation_euler = (PI / 2, 0, 0.5)
    O.append(c)
    return O


# ---------------------------------------------------------------- the gentleman
HIP, L1, L2, ANK = 1.180, 0.568, 0.534, 0.085
TORSO = [(-0.080, 0.128, 0.096, 0.004), (0.000, 0.136, 0.100, 0.002), (0.110, 0.121, 0.088, 0.000), (0.210, 0.121, 0.087, -0.002), (0.350, 0.150, 0.102, -0.006), (0.470, 0.172, 0.108, -0.003), (0.545, 0.172, 0.098, 0.004), (0.590, 0.128, 0.076, 0.010), (0.625, 0.074, 0.060, 0.012), (0.660, 0.058, 0.054, 0.012)]
SHO = V3((0.170, 0.004, 0.532))
U1, U2 = 0.370, 0.355


def _tor(a, z, out=0.0):
    w, d, y = P_(TORSO, np.array([z]))
    e = 0.92
    return V3((math.copysign(abs(S(a)) ** e, S(a)) * (w[0] + out), y[0] - math.copysign(abs(C(a)) ** e, C(a)) * (d[0] + out), z))


def _limb(a, b, front):
    """-Z runs from a to b, -Y looks to the front."""
    z = (a - b).normalized()
    y = -(V3(front) - z * V3(front).dot(z)).normalized()
    x = y.cross(z)
    return tr(a) @ Matrix((x, y, z)).transposed().to_4x4()


def shoe(m, name):
    """A long, narrow, very shiny shoe. The ankle at the origin, the sole ANK below it, the toe points to -Y."""
    O = []
    y0, y1 = 0.075, -0.235                                      # heel, toe

    def ring(z, k, a0=y0, a1=y1, lift=0.0):
        R = []
        for i in range(56):
            a = 2 * PI * i / 56
            u = 0.5 - 0.5 * S(a)                                 # 0 heel .. 1 toe
            yy = a0 + (a1 - a0) * u
            w = 0.040 * (1 - 0.18 * S(PI * min(1, u * 1.6)) + 0.10 * S(PI * max(0, min(1, (u - 0.35) / 0.55)))) * (1 - 0.62 * max(0, (u - 0.72) / 0.28) ** 2)
            R.append((C(a) ** 1.0 * w * k if abs(C(a)) > 1e-9 else 0.0, yy, z + lift * max(0, (u - 0.6) / 0.4) ** 2))
        return R
    O.append(D.loft(name + "_sole", [ring(0.0, 1.0, y0, y1, 0.014), ring(0.010, 1.04, y0 + 0.002, y1 - 0.004, 0.014), ring(0.014, 1.02, y0 + 0.001, y1 - 0.002, 0.014)], m["be_black"], None))
    O.append(D.loft(name + "_heel", [[(x, y, z - 0.0) for x, y, z in ring(q, 0.96, y0, y0 - 0.075)] for q in (-0.002, 0.012)], m["be_black"], None))
    rows = []
    for i in range(16):
        u = i / 15
        fr = y1 + 0.002 + (0.190 * u ** 0.55 if u < 0.7 else 0.190 * 0.7 ** 0.55 + 0.020 * (u - 0.7))
        rows.append(ring(0.012 + 0.075 * u, 0.99 - 0.10 * u, y0 - 0.010 * u, fr, 0.014 * (1 - u) ** 2))
    O.append(D.loft(name + "_up", rows, m["be_shoe"], None, cap=False))
    for i in range(3):
        y, z = -0.100 + 0.022 * i, 0.063 + 0.010 * i
        O.append(D.tube(name + "_lc", [V3((-0.017, y + 0.004, z - 0.003)), V3((0, y, z + 0.003)), V3((0.017, y + 0.004, z - 0.003))], 0.0024, m["be_lapel"], None))
    for o in O:
        if o.type == "CURVE":
            for sp in o.data.splines:
                for p in (sp.points if sp.type != "BEZIER" else sp.bezier_points):
                    p.co.z -= ANK
        else:
            for v in o.data.vertices:
                v.co.z -= ANK
    return O


def _face(v):
    """A long chin, a long nose, thin cheeks."""
    v = SO.bump(v, (0.0, -0.105, -0.022), (0, -0.0150, -0.0070), 0.020)
    v = SO.bump(v, (0.0, -0.092, -0.088), (0, -0.0120, -0.0200), 0.032)
    v = SO.bump(v, (0.050, -0.058, -0.050), (-0.0080, 0.0040, 0.0), 0.028)
    return SO.bump(v, (0.046, -0.066, -0.012), (0.0030, -0.0040, 0.0030), 0.020)


class Wapper:
    """One figure for every size: M holds where he stands and how big he is (his soles at z = 0, looking down -Y; 2.15 m to the crown at size 1, 3.0 m to the weathercock).
    set(M, lean, twist, side, drop, feet, look, face, hands (own-frame matrices or None), curls, hint, hat (True, None or an own-frame matrix), glow)."""
    TALL = 2.150

    def __init__(self, m):
        self.m = m
        E_ = lambda n: H.empty(n)    # noqa: E731
        t = self.t = E_("wa_torso")
        tub("wa_body", TORSO, m["be_coat"], t, 72, 0.92, 60)
        # shirt, lapels, collar, bow tie
        zs = np.linspace(0.285, 0.612, 22)
        hw = lambda z: 0.004 + 0.052 * sm((z - 0.285) / 0.30) if z < 0.9 else 0    # noqa: E731
        rows = [[tuple(_tor(float(a), float(z), 0.0050)) for a in np.linspace(-1, 1, 13) * float(math.asin(min(0.9, float(hw(z)) / 0.118)))] for z in zs]
        D.loft("wa_shirt", rows, m["be_white"], t, cap=False, closed=False)
        for s in (-1, 1):
            L = []
            for z in np.linspace(0.262, 0.630, 26):
                i_ = float(hw(max(0.285, z)))
                w_ = 0.030 * S(PI * min(1, max(0, (z - 0.262) / 0.368)) ** 0.8) + 0.004
                a0, a1 = math.asin(min(0.9, i_ / 0.120)), math.asin(min(0.93, (i_ + w_) / 0.124))
                L.append([tuple(_tor(s * (a0 + (a1 - a0) * u), float(z), 0.0075 + 0.003 * S(PI * u))) for u in np.linspace(0, 1, 6)])
            D.loft("wa_lapel", L, m["be_lapel"], t, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0025
            for q in np.linspace(0.030, 0.235, 5):              # two rows of buttons, like windows
                p = _tor(s * 0.52, float(q), 0.004)
                o = lathe("wa_btn", [(0.0001, 0.006), (0.007, 0.0055), (0.0105, 0.003), (0.0110, 0.0), (0.0110, -0.003)], m["be_btn"], t, (0, 0, 0), 20, False)
                n_ = V3((S(s * 0.52) * 0.9, -C(s * 0.52), 0))
                o.matrix_local = tr(p) @ n_.to_track_quat("Z", "Y").to_matrix().to_4x4()
        for z0, z1, o_, key in ((0.408, 0.424, 0.0070, "be_lapel"), (0.418, 0.446, 0.0045, "be_oranged")):
            L = []
            for u in np.linspace(0, 1, 9):
                a_ = 0.66 + 0.34 * u
                zt = z1 + (0.010 * S(u * PI * 3.1 + 0.4) if key == "be_oranged" else 0)
                L.append([tuple(_tor(a_, z0 + (zt - z0) * v, o_)) for v in np.linspace(0, 1, 5)])
            D.loft("wa_pkt", L, m[key], t, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003
        lathe("wa_coll", [(0.057, 0.600), (0.061, 0.602), (0.0625, 0.640), (0.0600, 0.690), (0.0580, 0.6915), (0.0565, 0.688)], m["be_white"], t, (0, 0.012, 0), 48, False)
        for s in (-1, 1):                                       # the bow
            o = tub("wa_bow", [(-0.005, 0.007, 0.007, 0), (0.012, 0.014, 0.009, 0), (0.040, 0.026, 0.012, 0), (0.054, 0.027, 0.010, 0), (0.060, 0.020, 0.006, 0)], m["be_oranged"], t, 28, 0.8, 18, True)
            o.matrix_local = tr((0, -0.058, 0.628)) @ rot(s * PI / 2, 4, "Y") @ rot(PI / 2, 4, "Z")
        o = lathe("wa_knot", [(0.0115 * S(a) + 1e-5, -0.0115 * C(a)) for a in np.linspace(0, PI, 12)], m["be_oranged"], t, (0, 0, 0), 20, False)
        o.matrix_local = tr((0, -0.063, 0.628)) @ Matrix.Diagonal((1.0, 0.8, 1.2, 1))
        for s in (-1, 1):                                       # rounded shoulders
            o = lathe("wa_sh", [(0.060 * S(a) + 1e-5, -0.060 * C(a)) for a in np.linspace(0, PI, 20)], m["be_coat"], t, (0, 0, 0), 32, False)
            o.matrix_local = tr((s * 0.146, 0.004, 0.520)) @ rot(s * 0.5, 4, "Y") @ Matrix.Diagonal((1.05, 0.98, 0.92, 1))
        # the tails of his coat
        q = self.tail = E_("wa_tail")
        for s in (-1, 1):
            nz, na = 26, 14
            v, F = [], []
            for i in range(nz):
                u = i / (nz - 1)
                a0 = 0.40 * PI + 0.42 * PI * u ** 1.4            # it narrows towards the back
                for j in range(na):
                    a = s * (a0 + (0.985 * PI - a0) * j / (na - 1))
                    p = _tor(a, 0.02 - 0.07 * min(1, u * 4), 0.005 + 0.016 * u)
                    z = 0.050 - 0.640 * u - 0.03 * S(PI * j / (na - 1)) * u ** 3
                    v.append((p.x * (1 + 0.05 * u), p.y + 0.035 * u, z))
            for i in range(nz - 1):
                for j in range(na - 1):
                    F.append((i * na + j, i * na + j + 1, (i + 1) * na + j + 1, (i + 1) * na + j))
            o = E.solid("wa_tl", v, F, m["be_coat"], q)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
        # legs
        self.leg = []
        for s in (-1, 1):
            a, b, f = E_("wa_th"), E_("wa_sh_"), E_("wa_ft")
            tub("wa_thm", [(-L1 - 0.010, 0.052, 0.056, 0), (-0.41, 0.058, 0.062, 0), (-0.18, 0.070, 0.076, 0), (0.0, 0.076, 0.084, 0), (0.060, 0.062, 0.070, 0)], m["be_stripe"], a, 44, 1.0, 40, True, 0.012, 3 + s)
            tub("wa_shm", [(-0.395, 0.0475, 0.0520, 0), (-0.375, 0.0470, 0.0515, 0), (-0.25, 0.0500, 0.0560, 0.002), (-0.10, 0.0525, 0.0590, 0.002), (0.0, 0.0515, 0.0560, 0), (0.035, 0.040, 0.044, 0)], m["be_stripe"], b, 44, 1.0, 40, False, 0.014, 7 + s)
            lathe("wa_sock", [(0.0315, -L2 - 0.035), (0.0320, -0.520), (0.0325, -0.480), (0.0360, -0.420), (0.0400, -0.350), (0.0410, -0.320)], m["be_orange"], b, (0, 0.002, 0), 40, False)
            for o in shoe(m, "wa_shoe"):
                o.parent = f
            lathe("wa_ank", [(0.0320, 0.050), (0.0335, 0.010), (0.0345, -0.020), (0.030, -0.045)], m["be_orange"], f, (0, 0.004, 0), 40, False)
            self.leg.append((s, a, b, f))
        # arms
        self.arm, self.hand = [], []
        for s in (-1, 1):
            a, b = E_("wa_up"), E_("wa_lo")
            tub("wa_upm", [(-U1 - 0.008, 0.041, 0.043, 0), (-0.20, 0.045, 0.048, 0), (-0.06, 0.051, 0.056, 0), (-0.010, 0.048, 0.054, 0), (0.020, 0.036, 0.042, 0), (0.034, 0.018, 0.022, 0), (0.038, 0.004, 0.005, 0)], m["be_coat"], a, 40, 1.0, 30, True, 0.030, 11 + s)
            tub("wa_lom", [(-U2 + 0.012, 0.0365, 0.0385, 0), (-0.24, 0.0375, 0.0400, 0), (-0.08, 0.0420, 0.0445, 0), (0.0, 0.0410, 0.0435, 0), (0.032, 0.030, 0.032, 0)], m["be_coat"], b, 40, 1.0, 30, False, 0.028, 15 + s)
            lathe("wa_cuff", [(0.0290, -U2 - 0.014), (0.0320, -U2 - 0.014), (0.0325, -U2 + 0.004), (0.0325, -U2 + 0.030)], m["be_white"], b, (0, 0, 0), 40, False)
            self.arm.append((s, a, b))
            self.hand.append(B.Hand("wa_hand" + "rl"[s > 0], m["be_skin"], m["be_nail"], -s, 1.06, 1.20, 0.88, 0.06, 0.075))
        # head and hat
        mm = dict(m, teeth=m["ivory"])
        self.h = SO.warped(_face, RU.Head, "wa_h", "deacon", mm, m["be_skin"], None, m["bz_iris"], m["be_hair"], 5, False, True)
        SO.neckless(self.h, -0.178)
        p = type("P", (), {})()
        p.h = self.h
        TG.manhair(p, m, "be_hair", 4, 1)
        for s in (-1, 1):                                       # a thin moustache with waxed ends
            L = []
            for k in range(26):
                d0 = 0.0010 * k - 0.012
                P = []
                for u in np.linspace(0, 1, 12):
                    x = 0.004 + 0.052 * u
                    z = -0.0405 + d0 * 0.32 * (1 - u) ** 1.2 - 0.010 * S(PI * u * 0.8) + 0.030 * max(0, u - 0.62) ** 1.2 / 0.38
                    hit = self.h.tree.ray_cast(V3((s * min(x, 0.036), -0.4, z if x < 0.036 else -0.050)), V3((0, 1, 0)))[0]
                    y = (hit.y if hit is not None else -0.095) - 0.0030 - 0.010 * max(0, u - 0.6)
                    P.append((s * x, y, z))
                L.append(P)
            RU.strands("wa_mou", np.array(L), np.full(len(L), 0.0009), m["be_hair"], self.h.head, 0.35)
        e = self.hat = E_("wa_hat")
        lathe("wa_brim", [(0.086, 0.000), (0.120, -0.002), (0.158, 0.004), (0.176, 0.014), (0.178, 0.020), (0.174, 0.022), (0.156, 0.012), (0.120, 0.008), (0.100, 0.010)], m["be_hat"], e, (0, 0, 0), 72, False).scale = (1.0, 1.10, 1.0)
        lathe("wa_band", [(0.1015, 0.006), (0.1130, 0.008), (0.1125, 0.052), (0.1020, 0.055)], m["be_oranged"], e, (0, 0, 0), 64, False).scale = (1.0, 1.08, 1.0)
        q = H.empty("wa_hsp", e)
        q.matrix_local = tr((0, 0, 0.040)) @ Matrix.Diagonal((1.0, 1.08, 1.0, 1))
        steeple("wa_hs", m, q, 0.101, 0.720, "be_hat", 8, 24, 0.0)
        lathe("wa_hin", [(0.0001, 0.086), (0.030, 0.085), (0.070, 0.074), (0.090, 0.050), (0.094, 0.004), (0.110, -0.0045)], m["be_oranged"], e, (0, 0, 0), 64, False).scale = (1.0, 1.08, 1.0)
        self.tops = [t, self.tail, e, self.h.root] + [q for w in self.leg for q in w[1:]] + [q for w in self.arm for q in w[1:]]
        self.ob = [o for q in self.tops for o in fam(q) if o.type != "EMPTY"]
        self.eye = V3((0, 0, 0))
        self.hide()

    def objs(self):
        return self.ob + [o for h in self.hand for o in fam(h.root) if o.type == "MESH"]

    def hide(self):
        for q in self.tops:
            q.matrix_world = FAR
        for h in self.hand:
            h.place()
        self.eye = V3((0, 0, -300))
        self.m["_btn"].inputs["Emission Strength"].default_value = 0.0

    def rest(self, s):
        """An arm that hangs."""
        return B.grip(V3((s * 0.262, -0.030, 1.020)), V3((s * 0.05, -0.10, -0.99)), V3((-s * 0.98, 0.10, 0.0)))

    def set(self, M, lean=0.0, twist=0.0, side=0.0, drop=0.0, feet=((-0.085, 0.0, 0.0, 0.0), (0.085, -0.02, 0.0, 0.0)), look=(0.0, 0.0, 0.0), face=None, hands=(None, None), curls=None, hint=(0.85, 0.35, -0.40),
            hat=True, crane=0.45, glow=0.0, tail=0.0, splay=0.16, at=(0, 0)):
        T = tr((at[0], at[1], HIP - drop)) @ rot(twist, 4, "Z") @ rot(side, 4, "Y") @ rot(lean, 4, "X")
        self.T, self.M = T, M
        self.t.matrix_world = M @ T
        self.tail.matrix_world = M @ T @ tr((0, 0.03, 0.04)) @ rot(-0.80 * lean + tail, 4, "X") @ tr((0, -0.03, -0.04))
        for (s, a, b, f), (fx, fy, fz, fp) in zip(self.leg, feet):
            h = T @ V3((s * 0.072, 0.0, 0.0))
            an = V3((fx, fy, fz + ANK))
            kn, an = GN.Drop._bend(h, an, L1, L2, V3((s * 0.14, -1.0, 0.0)))
            a.matrix_world = M @ _limb(h, kn, (s * 0.1, -1, 0))
            b.matrix_world = M @ _limb(kn, an, (s * 0.1, -1, 0))
            f.matrix_world = M @ tr(an) @ rot(s * splay, 4, "Z") @ rot(fp, 4, "X")
        R3 = T.to_3x3()
        for i, ((s, a, b), h) in enumerate(zip(self.arm, self.hand)):
            sh = T @ V3((s * SHO.x, SHO.y, SHO.z))
            G = hands[i] if hands[i] is not None else self.rest(s)
            w = G.translation
            hn = hint[i] if isinstance(hint[0], (tuple, list, V3)) else hint
            el, w2 = GN.Drop._bend(sh, w, U1, U2, R3 @ V3((s * hn[0], hn[1], hn[2])))
            a.matrix_world = M @ _limb(sh, el, R3 @ V3((s * 0.2, -1, 0)))
            b.matrix_world = M @ _limb(el, w2, R3 @ V3((s * 0.2, -1, 0.05)))
            c = (curls or (None, None))[i]
            h.set(*(c or ((0.30, 0.36, 0.42, 0.50), 0.25)))
            h.place(M @ tr(w2 - w) @ G)
        self.h.root.matrix_world = M @ T @ tr((0, 0.0, 0.640)) @ rot(-crane * lean, 4, "X") @ tr((0, -0.012, 0.0)) @ Matrix.Diagonal((0.98, 1.02, 1.12, 1)) @ tr((0, 0, 0.170))
        self.h.set(**dict(dict(yaw=look[0], nod=look[1], tilt=look[2], lids=0.95, smile=0.55), **(face or {})))
        bpy.context.view_layer.update()
        hm = self.h.head.matrix_world
        self.eye = hm @ V3((0, -0.085, 0.007))
        self.hat.matrix_world = FAR if hat is None else hm @ self.WORN if hat is True else M @ hat
        self.m["_btn"].inputs["Emission Strength"].default_value = glow
        return M

    WORN = tr((0, 0.014, 0.066)) @ rot(-0.05, 4, "X")


# ---------------------------------------------------------------- the town
def _arch(w, h, z0=0.0, n=14, pt=0.75):
    """A pointed window: half width w, from z0 to z0 + h."""
    s = h - w * 1.45
    L = [(-w, z0), (w, z0), (w, z0 + s)]
    R = w * 2.0
    for i in range(1, n + 1):                                   # two circles that meet
        a = math.acos(1 - 1 / 2.0) * i / n
        L.append((w - R * (1 - C(a)), z0 + s + R * S(a) * (w * 1.45) / (R * S(math.acos(0.5)))))
    for x, z in L[-2:2:-1]:
        L.append((-x, z))
    L.append((-w, z0 + s))
    return L


def rail(name, pts, r, m, par, sides=8):
    """A round moulding along a line of points, corners and all."""
    return E.tubes(name, np.array([[tuple(p) for p in pts]], float), r, m, par, sides)


def plate(name, pts, m, par, M, y=0.0):
    """A flat shape (x, z) looking down -Y."""
    v = [tuple(M @ V3((x, y, z))) for x, z in pts]
    return E.solid(name, v, [tuple(range(len(v)))], m, par, False)


def house(par, m, M, w=W5, floors=3, seed=1, wall="be_brick0", kind="step", door=1, lit=()):
    """A narrow old house, front in the plane y = 0 of M looking down -Y. lit: {(floor, column): group}."""
    r = random.Random(seed)
    e = H.empty("ho", par)
    e.matrix_world = M
    fh, z0, nx = 2.75, 0.32, 3
    top = z0 + 0.35 + floors * fh
    dp, th = 9.0, 0.32
    xs = [-w / 2 + w * (i + 0.5) / nx for i in range(nx)]
    ww, wh = 0.98, 1.62
    B_, S_, F_, G_, D_, K_ = [], [], [], {}, [], []
    X0 = -w / 2
    edges = [X0] + [q for x in xs for q in (x - ww / 2, x + ww / 2)] + [w / 2]
    for i in range(0, len(edges), 2):                           # the piers
        a, b = edges[i], edges[i + 1]
        B_.append((tr(((a + b) / 2, th / 2, top / 2)), (b - a, th, top)))
    for c, x in enumerate(xs):
        z = 0.0
        for f in range(floors):
            isd = f == 0 and c == door
            lo, hi = (z0, z0 + 2.30) if isd else (z0 + f * fh + 0.95, z0 + f * fh + 0.95 + wh)
            if lo > z:
                B_.append((tr((x, th / 2, (z + lo) / 2)), (ww, th, lo - z)))
            z = hi
            S_.append((tr((x, -0.015, hi + 0.10)), (ww + 0.26, 0.10, 0.20)))
            if isd:
                D_.append((tr((x, 0.16, (lo + hi) / 2)), (ww - 0.10, 0.06, hi - lo - 0.06)))
                F_ += [(tr((x + s * (ww / 2 - 0.035), 0.12, (lo + hi) / 2)), (0.07, 0.14, hi - lo)) for s in (-1, 1)] + [(tr((x, 0.12, hi - 0.035)), (ww, 0.14, 0.07))]
                S_.append((tr((x, -0.30, z0 / 2)), (ww + 0.40, 0.62, z0))), S_.append((tr((x, -0.72, z0 / 4)), (ww + 0.40, 0.26, z0 / 2)))
                K_.append((x + ww / 2 - 0.17, 0.115, lo + 1.02))
                continue
            S_.append((tr((x, -0.03, lo - 0.05)), (ww + 0.20, 0.16, 0.10)))
            F_ += [(tr((x + s * (ww / 2 - 0.035), 0.13, (lo + hi) / 2)), (0.07, 0.07, hi - lo)) for s in (-1, 1)] + [(tr((x, 0.13, q)), (ww, 0.07, 0.07)) for q in (lo + 0.035, hi - 0.035)]
            F_ += [(tr((x, 0.128, (lo + hi) / 2)), (0.045, 0.05, hi - lo)), (tr((x, 0.128, lo + wh * 0.62)), (ww, 0.05, 0.045)), (tr((x, 0.131, lo + wh * 0.31)), (ww, 0.034, 0.026))]
            G_.setdefault(lit.get((f, c), None) if lit else None, []).append((tr((x, 0.17, (lo + hi) / 2)), (ww, 0.02, hi - lo)))
        B_.append((tr((x, th / 2, (z + top) / 2)), (ww, th, top - z)))
    gh = 3.3 + 0.5 * r.random()                                 # the gable
    if kind == "step":
        n = 5
        for i in range(n):
            hw = w / 2 * (1 - i / n) - 0.02
            za, zb = top + gh * i / n, top + gh * (i + 1) / n
            B_.append((tr((0, th / 2, (za + zb) / 2)), (2 * hw, th, zb - za)))
            wn = w / 2 * (1 - (i + 1) / n) - 0.02 if i < n - 1 else 0.0
            for s in (-1, 1) if i < n - 1 else (0,):
                S_.append((tr((s * (hw + wn) / 2, th / 2, zb + 0.045)), ((hw - wn + 0.08) if s else 2 * hw + 0.10, th + 0.10, 0.09)))
        S_.append((tr((0, th / 2, top + gh + 0.30)), (0.20, 0.20, 0.45)))
    else:                                                       # a bell
        L = [(-w / 2, top)]
        for i in range(25):
            u = i / 24
            x = w / 2 * (1 - 0.62 * sm(u / 0.55) - 0.10 * sm((u - 0.55) / 0.45)) - (0.10 if 0.10 < u < 0.9 else 0)
            L.append((-x, top + gh * u * 0.92))
        for i in range(1, 12):
            a = PI - PI * i / 12
            L.append((L[25][0] * -C(a) if False else abs(L[25][0]) * C(a), top + gh * 0.92 + 0.34 * S(a)))
        L += [(-x, z) for x, z in L[25:0:-1]] + [(w / 2, top)]
        q = A.flat("ho_bell", L, [], th, m[wall], e, th / 2, 0.0)
        rail("ho_cop", [(x, 0.0, z) for x, z in L], 0.075, m["be_limes"], e)
        del q
    zg = top + 0.75                                             # the little window up there
    S_ += [(tr((0, -0.02, zg - 0.05)), (0.95, 0.12, 0.09)), (tr((0, -0.02, zg + 1.16)), (0.98, 0.10, 0.14))]
    F_ += [(tr((s * 0.34, -0.012, zg + 0.55)), (0.07, 0.05, 1.10)) for s in (-1, 0, 1)] + [(tr((0, -0.012, zg + q)), (0.75, 0.05, 0.06)) for q in (0.03, 0.70, 1.07)]
    G_.setdefault(lit.get("top", None) if lit else None, []).append((tr((0, -0.004, zg + 0.55)), (0.72, 0.012, 1.08)))
    S_.append((tr((0, -0.05, top - 0.04)), (w - 0.02, 0.12, 0.13)))
    S_.append((tr((0, -0.03, z0 + 0.30)), (0.001, 0.001, 0.001)))
    BZ.boxes("ho_w", B_, m[wall], e), BZ.boxes("ho_s", S_, m["be_limes"], e), BZ.boxes("ho_f", F_, m["be_frame"], e)
    for g, L in G_.items():
        BZ.boxes("ho_g", L, m["be_dark" if g is None else f"be_lit{g}"], e)
    BZ.boxes("ho_d", D_, m[f"be_door{seed % 3}"], e)
    for p in K_:
        lathe("ho_kn", [(0.0001, 0.05), (0.026, 0.045), (0.034, 0.028), (0.024, 0.010), (0.014, 0.0)], m["be_gold"], e, (0, 0, 0), 18, False).matrix_local = tr(p) @ rot(PI / 2, 4, "X")
    side = [(tr((s * (w / 2 - 0.05), dp / 2 + th / 2, top / 2)), (0.10, dp - th, top)) for s in (-1, 1)] + [(tr((0, dp, top / 2)), (w, 0.1, top)), (tr((0, 0.60, top / 2)), (w - 0.2, 0.04, top))]
    BZ.boxes("ho_b", side, m[wall], e)
    a = math.atan2(gh - 0.25, w / 2)
    ln = math.hypot(gh - 0.25, w / 2)
    BZ.boxes("ho_r", [(tr((s * w / 4, dp / 2 + 0.20, top + (gh - 0.25) / 2)) @ rot(s * a, 4, "Y"), (ln + 0.05, dp - 0.25, 0.10)) for s in (-1, 1)], m["be_tile"], e)
    if r.random() < 0.7:                                        # a chimney
        bx("ho_ch", (r.choice((-1, 1)) * w * 0.26, 4.0 + 2 * r.random(), top + gh * 0.72), (0.62, 0.62, 1.7), m[wall], e, 0.0)
    e["top"], e["gh"] = top, gh
    return e


class Cathedral:
    """Its front in the plane y = CY. One tower finished (at x = TOWER, 44 m to the cock), one that stopped at 17 m (at x = STUMP)."""

    def __init__(self, m, par):
        r = self.root = H.empty("ca", par, (0, CY, 0))
        L_, T_ = [], []
        for x, h in ((TOWER, 24.0), (STUMP, 17.0)):
            L_.append((tr((x, 2.75, h / 2)), (5.2, 5.5, h)))
            for sx in (-1, 1):                                  # buttresses, thinner with every storey
                for i, (za, zb, q) in enumerate(((0, 7.0, 1.10), (7.0, 13.0, 0.85), (13.0, h - 0.8, 0.60))):
                    L_.append((tr((x + sx * 2.45, -q / 2 + 0.2, (za + zb) / 2)), (0.95 - 0.12 * i, q + 0.4, zb - za)))
                    T_.append((tr((x + sx * 2.45, -q / 2 + 0.16, zb + 0.06)) @ rot(0.45, 4, "X"), (1.02 - 0.12 * i, q + 0.55, 0.16)))
            for z in (6.9, 12.9, 16.9) + ((23.9,) if h > 20 else ()):
                T_.append((tr((x, 2.75, z)), (5.62, 5.92, 0.30)))
        L_.append((tr((0, 3.0, 7.5)), (6.6, 5.0, 15.0)))
        T_.append((tr((0, 0.42, 6.9)), (6.4, 0.5, 0.30)))
        BZ.boxes("ca_w", L_, m["be_lime"], r), BZ.boxes("ca_t", T_, m["be_limes"], r)
        A.flat("ca_gab", [(-3.3, 14.9), (3.3, 14.9), (0, 20.6)], [], 0.9, m["be_lime"], r, 0.95, 0.0)
        rail("ca_gc", [V3((-3.4, 0.5, 14.9)), V3((-1.7, 0.5, 17.85)), V3((0, 0.5, 20.8)), V3((1.7, 0.5, 17.85)), V3((3.4, 0.5, 14.9))], 0.17, m["be_limes"], r)
        I = Matrix()
        # the great door, the rose
        for i in range(4):
            q = 1.70 + 0.26 * i
            rail("ca_po", [V3((x, 0.48 - 0.10 * i, z)) for x, z in _arch(q, 5.4 + 0.42 * i, 0.0, 14)[2:]] + [V3((-q, 0.48 - 0.10 * i, 0.0))], 0.13, m["be_limes"], r)
        plate("ca_dr", _arch(1.62, 5.3), m["be_door1"], r, I, 0.44)
        bx("ca_dm", (0, 0.40, 2.3), (0.10, 0.06, 4.6), m["bars"], r, 0.0)
        A.flat("ca_ro", [(2.05 * C(a), 10.6 + 2.05 * S(a)) for a in np.linspace(0, 2 * PI, 48, endpoint=False)], [], 0.06, m["be_rose"], r, 0.47, 0.0)
        rail("ca_rr", [V3((2.12 * C(a), 0.42, 10.6 + 2.12 * S(a))) for a in np.linspace(0, 2 * PI, 49)], 0.17, m["be_limes"], r)
        rail("ca_rr", [V3((0.55 * C(a), 0.42, 10.6 + 0.55 * S(a))) for a in np.linspace(0, 2 * PI, 25)], 0.07, m["be_limes"], r)
        P = [[(0.55 * C(a), 0.42, 10.6 + 0.55 * S(a)), (2.10 * C(a), 0.42, 10.6 + 2.10 * S(a))] for a in [2 * PI * i / 12 for i in range(12)]]
        E.tubes("ca_rs", P, 0.060, m["be_limes"], r, 6)
        for i in range(12):
            a = 2 * PI * (i + 0.5) / 12
            rail("ca_rp", [V3((1.62 * C(a) + 0.40 * C(b), 0.42, 10.6 + 1.62 * S(a) + 0.40 * S(b))) for b in np.linspace(0, 2 * PI, 17)], 0.045, m["be_limes"], r)
        # tall windows on the towers
        for x, z, w, h, k in ((TOWER, 7.7, 0.72, 4.5, 1), (STUMP, 7.7, 0.72, 4.5, 1), (TOWER, 1.2, 0.80, 4.8, 0), (STUMP, 1.2, 0.80, 4.8, 0), (TOWER - 1.05, 17.6, 0.62, 5.6, 0), (TOWER + 1.05, 17.6, 0.62, 5.6, 0), (TOWER, 13.4, 0.55, 3.0, 0), (STUMP, 13.4, 0.55, 3.0, 0)):
            q = [(x + a, b) for a, b in _arch(w, h, z)]
            plate("ca_wi", q, m["be_dark"], r, I, -0.012)
            rail("ca_wf", [V3((a, -0.02, b)) for a, b in q + q[:1]], 0.10, m["be_limes"], r)
            rail("ca_wm", [V3((x, -0.03, z)), V3((x, -0.03, z + h * 0.94))], 0.055, m["be_limes"], r)
            for j in range(1, 5):
                rail("ca_wb", [V3((x - w, -0.025, z + h * 0.16 * j)), V3((x + w, -0.025, z + h * 0.16 * j))], 0.030, m["be_limes"], r)
        # the lantern and the steeple
        self.oct = 24.0
        o8 = lambda q, a0=PI / 8: [(TOWER + q * C(a0 + PI / 4 * i), 2.75 + q * S(a0 + PI / 4 * i)) for i in range(8)]    # noqa: E731
        D.loft("ca_oc", [[(x, y, z) for x, y in o8(q)] for q, z in ((2.05, 24.0), (2.05, 30.0), (2.25, 30.1), (2.25, 30.5), (2.0, 30.6))], m["be_limes"], r).data.polygons.foreach_set("use_smooth", np.zeros(42, bool)[:0]) if False else None
        v, F = [], []
        for q, z in ((2.05, 24.0), (2.05, 30.0), (2.28, 30.1), (2.28, 30.5), (1.9, 30.6)):
            v += [(x, y, z) for x, y in o8(q)]
        for i in range(4):
            F += [(i * 8 + k, i * 8 + (k + 1) % 8, (i + 1) * 8 + (k + 1) % 8, (i + 1) * 8 + k) for k in range(8)]
        E.solid("ca_oct", v, F, m["be_limes"], r, False)
        for i in range(8):                                      # openings, and a pinnacle on every corner
            a = PI / 4 * i
            M_ = tr((TOWER + 1.905 * C(a), 2.75 + 1.905 * S(a), 0)) @ rot(a + PI / 2, 4, "Z")
            plate("ca_ow", _arch(0.46, 4.4, 24.8), m["be_dark"], r, M_, -0.012)
            rail("ca_of", [M_ @ V3((x, -0.02, z)) for x, z in _arch(0.46, 4.4, 24.8)], 0.075, m["be_limes"], r)
            x, y = o8(2.45)[i]
            E.solid("ca_pi", [(x + 0.17 * sx, y + 0.17 * sy, z) for z in (24.0, 30.8) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x, y, 32.6)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8)], m["be_limes"], r, False)
        for sx in (-1, 1):
            for sy in (0.2, 5.3):
                x, y = TOWER + sx * 2.4, sy
                E.solid("ca_pj", [(x + 0.34 * a, y + 0.34 * b, z) for z in (23.8, 26.4) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x, y, 29.6)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8)], m["be_limes"], r, False)
        q = H.empty("ca_spe", r, (TOWER, 2.75, 30.5))
        steeple("ca_sp", m, q, 1.95, 12.6, "be_slate", 8, 30, 0.12)
        # where the other one stopped: a low parapet, a little tent roof
        BZ.boxes("ca_pa", [(tr((STUMP + sx * 2.3, 2.75, 17.45)), (0.35, 5.0, 0.8)) for sx in (-1, 1)] + [(tr((STUMP, y, 17.45)), (4.9, 0.35, 0.8)) for y in (0.45, 5.05)], m["be_limes"], r)
        # the long roof behind
        E.solid("ca_na", [(-5.0, 4.5, 0), (5.0, 4.5, 0), (5.0, 4.5, 14.0), (0, 4.5, 19.6), (-5.0, 4.5, 14.0)] + [(-5.0, 34.0, 0), (5.0, 34.0, 0), (5.0, 34.0, 14.0), (0, 34.0, 19.6), (-5.0, 34.0, 14.0)],
                [(0, 1, 2, 3, 4), (5, 9, 8, 7, 6), (1, 6, 7, 2), (0, 4, 9, 5), (2, 7, 8, 3), (3, 8, 9, 4)], m["be_slate"], r, False)


KINDS = [("be_brick0", "step"), ("be_plast0", "bell"), ("be_brick1", "step"), ("be_plast1", "bell"), ("be_brick2", "step"), ("be_plast2", "step"), ("be_brick1", "bell")]
HOME = dict(y=2.7, floors=3)                                    # our house, the first on the left


def roofs(m, par):
    """The rest of the old town, for whoever looks down on it: some hundreds of steep roofs, a light here and there."""
    r = random.Random(17)
    v, F, W_ = [], [], []
    B_ = []
    for i in range(-15, 16):
        for j in range(-14, 22):
            x, y = 7.6 * i + r.uniform(-1.0, 1.0), 8.2 * j + r.uniform(-1.0, 1.0)
            if abs(x) < 20.5 and -14 < y < CY + 40 or r.random() < 0.13:
                continue
            w, d, h, q = r.uniform(5.4, 7.0), r.uniform(6.4, 8.0), r.uniform(5.0, 9.5), r.uniform(2.6, 4.0)
            a = r.choice((0, PI / 2)) + r.uniform(-0.12, 0.12)
            M_ = tr((x, y, 0)) @ rot(a, 4, "Z")
            B_.append((M_ @ tr((0, 0, h / 2)), (w - 0.4, d - 0.4, h)))
            b = len(v)
            v += [tuple(M_ @ V3(p)) for p in ((-w / 2, -d / 2, h - 0.2), (w / 2, -d / 2, h - 0.2), (0, -d / 2, h + q), (-w / 2, d / 2, h - 0.2), (w / 2, d / 2, h - 0.2), (0, d / 2, h + q))]
            F += [(b, b + 1, b + 2), (b + 3, b + 5, b + 4), (b, b + 2, b + 5, b + 3), (b + 1, b + 4, b + 5, b + 2), (b, b + 3, b + 4, b + 1)]
            for s in (-1, 1):
                for k in range(3):
                    if r.random() < 0.20:
                        W_.append((M_ @ tr(((k - 1) * w * 0.27, s * (d / 2 - 0.17), h * r.choice((0.35, 0.7)))), (0.8, 0.06, 1.2)))
    return [E.solid("rf_t", v, F, m["be_tile"], par, False), BZ.boxes("rf_w", B_, m["be_dim"], par), BZ.boxes("rf_l", W_, m["be_lit0"], par)]


class Square:
    LAMPS = [(-6.2, 6.2), (6.2, 8.6), (-6.2, 22.0), (6.2, 24.5)]

    def __init__(self, m, sc):
        r = self.root = H.empty("sq", None)
        Q.plane("sq_fl", -40, 40, -30, 90, 0, m["be_cob"], 2, 2, r, 1)
        Q.plane("sq_fz", -700, 700, -700, 700, -0.05, m["be_dim"], 2, 2, r, 1)
        rng = random.Random(8)
        self.house = {}

        def lights(k):
            L = {}
            for f in range(4):
                for c in range(3):
                    q = rng.random()
                    if q < 0.20:
                        L[(f, c)] = 0
                    elif q < 0.88:
                        L[(f, c)] = 1 + rng.randrange(3)
            if rng.random() < 0.6:
                L["top"] = 1 + rng.randrange(3)
            return L
        for s in (-1, 1):
            for i in range(6):
                w, kd = KINDS[(i * 2 + (3 if s > 0 else 0)) % 7]
                fl = (3, 3, 2, 3, 3, 2)[(i + (2 if s > 0 else 0)) % 6]
                y = 2.7 + W5 * i
                L = lights(i)
                if s < 0 and i == 0:                            # ours: green door, a light in the kitchen, my window under the roof
                    w, kd, fl, L = "be_brick0", "step", 3, {(0, 0): 0, (2, 1): 1, (1, 2): 2, "top": 0}
                self.house[(s, i)] = house(r, m, tr((s * ROW, y, 0)) @ rot(-s * PI / 2, 4, "Z"), W5, fl, (12 if s < 0 and i == 0 else 21 + 7 * i + (3 if s > 0 else 0)), w, kd, i % 3, L)
        for i in range(-2, 3):                                  # and behind us
            w, kd = KINDS[(i + 4) % 7]
            self.house[(0, i)] = house(r, m, tr((i * W5, -9.0, 0)) @ rot(PI, 4, "Z"), W5, 3 if i % 2 else 2, 90 + i, w, kd, 1, lights(i))
        for s in (-1, 1):                                       # beside the cathedral
            for i in range(2):
                w, kd = KINDS[(i + 2 * s) % 7]
                house(r, m, tr((s * (ROW + 4.2 + W5 * i), CY + 1.5 + 2 * i, 0)), W5, 3 - i, 60 + i + s, w, kd, 1, lights(i))
        self.church = Cathedral(m, r)
        self.gl = [SO.lamppost(r, m, (x, y, 0), 3.15) for x, y in self.LAMPS]
        # the stone post beside our door
        self.POST = V3((-7.55, 1.30, 0.86))
        o = lathe("sq_post", [(0.200, 0.0), (0.200, 0.10), (0.172, 0.13), (0.150, 0.66), (0.150, 0.70), (0.182, 0.715), (0.185, 0.800), (0.165, 0.845), (0.120, 0.860), (0.0001, 0.860)], m["be_blue"], H.empty("sq_po", r, (self.POST.x, self.POST.y, 0)), (0, 0, 0), 8, False)
        o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
        o.rotation_euler.z = PI / 8
        o.modifiers.new("b", "BEVEL").width = 0.006
        rail("sq_posr", [(self.POST.x + 0.158 * C(a), self.POST.y + 0.158 * S(a), 0.655) for a in np.linspace(0, 2 * PI, 33)], 0.011, m["bars"], r)
        for x, y in ((-7.55, 5.0), (-7.55, 7.4), (-7.55, 9.8), (7.55, 2.6), (7.55, 5.0), (7.55, 7.4), (7.55, 9.8)):
            lathe("sq_post", [(0.17, 0.0), (0.175, 0.05), (0.150, 0.09), (0.142, 0.62), (0.158, 0.70), (0.170, 0.76), (0.165, 0.82), (0.140, 0.856), (0.0001, 0.860)], m["be_limes"], r, (x, y, 0), 32, False)
        self.WALL = V3((-8.70, 1.72, 2.22))                      # the lamp beside our door
        bx("sq_wa", (-8.94, 1.72, 2.36), (0.12, 0.16, 0.26), m["bars"], r, 0.01)
        D.tube("sq_wb", [V3((-8.94, 1.72, 2.44)), V3((-8.84, 1.72, 2.52)), V3((-8.70, 1.72, 2.46)), V3((-8.70, 1.72, 2.40))], 0.014, m["bars"], r)
        lathe("sq_wc", [(0.0001, 0.42), (0.03, 0.38), (0.13, 0.30), (0.135, 0.285), (0.10, 0.285)], m["bars"], r, (-8.70, 1.72, 2.02), 4, False).rotation_euler.z = PI / 4
        lathe("sq_wd", [(0.0001, 0.02), (0.075, 0.02), (0.108, 0.285)], m["gas"], r, (-8.70, 1.72, 2.02), 4, False).rotation_euler.z = PI / 4
        lathe("sq_we", [(0.0001, 0.0), (0.082, 0.0), (0.082, 0.02), (0.0001, 0.02)], m["bars"], r, (-8.70, 1.72, 2.02), 4, False).rotation_euler.z = PI / 4
        self.far = roofs(m, r)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.glow = SO.Glow([self.WALL] + [V3((x, y, 3.15 + 0.18)) for x, y in self.LAMPS], (1.0, 0.66, 0.32))
        self.m = m
        # a big soft lamp in front of the church, as every town has
        self.flood = [BZ.lamp("sq_fl%d" % i, "SPOT", c, 0.0, 0.8) for i, c in enumerate(((1.0, 0.76, 0.48), (1.0, 0.76, 0.48), (1.0, 0.80, 0.55)))]
        for li, x, q in zip(self.flood, (TOWER, STUMP, 0.0), (30.0, 33.0, 12.0)):
            li.data.spot_size, li.data.spot_blend = 0.62 if x else 0.75, 0.7
            p = V3((x * 0.95, CY - 13.0, 0.8))
            li.matrix_world = tr(p) @ (V3((x, CY + 4.0 if x > 0 else CY, q)) - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        self.set(False)

    def set(self, on=True, cam=(0, 0, 0), t=0.0, lit=(1.0, 0.0, 0.0, 0.0), flood=1.0, lamps=1.0, second=1.0, glow=1.0):
        """lit: how bright each group of windows is; flood: the church; second: the lamp that points where the other tower is not."""
        show(self.obs, on)
        k = 1.0 if on else 0.0
        for q, a in zip(self.m["_lit"], tuple(lit) + (0,) * (4 - len(lit))):
            q.inputs["Emission Strength"].default_value = 3.2 * a * k
        self.m["_rose"].inputs["Emission Strength"].default_value = 1.5 * k * flood
        for li, e in zip(self.flood, (15000, 26000 * second, 5200)):
            li.data.energy = e * flood * k
        self.glow.set(cam, (0.55 * glow * lamps) if on else 0.0, 120 * lamps * k, t, 90.0)


# ---------------------------------------------------------------- my room, right under the roof
class Attic:
    """x from -1.8 to 1.8, y from 0 (behind the camera) to 3.0 (the wall with the shelves), planks overhead at z = 2.62. set(on, lamp, burst 0..1)."""
    TOP = V3((0.18, 2.80, 2.045))                                # the jar's place on the top shelf

    def __init__(self, m, sc):
        r = self.root = H.empty("at", None, (RX, 0, 0))
        Q.plane("at_fl", -1.8, 1.8, -1.2, 3.0, 0, m["be_floor"], 2, 2, r, 1)
        BZ.boxes("at_w", [(tr((0, 3.05, 1.31)), (3.8, 0.10, 2.62)), (tr((1.85, 0.9, 1.31)), (0.10, 4.3, 2.62)), (tr((-1.85, 2.45, 1.31)), (0.10, 1.2, 2.62)), (tr((-1.85, -0.1, 1.31)), (0.10, 2.3, 2.62)), (tr((-1.85, 1.45, 0.45)), (0.10, 0.8, 0.9)), (tr((-1.85, 1.45, 2.41)), (0.10, 0.8, 0.42)), (tr((0, -1.25, 1.31)), (3.8, 0.10, 2.62))], m["be_room"], r)
        BZ.boxes("at_sk", [(tr((0, 2.99, 0.07)), (3.6, 0.022, 0.14)), (tr((1.789, 0.9, 0.07)), (0.022, 4.2, 0.14)), (tr((-1.789, 0.9, 0.07)), (0.022, 4.2, 0.14))], m["be_plankd"], r)
        BZ.boxes("at_wf", [(tr((-1.83, y, 1.55)), (0.12, 0.06, 1.36)) for y in (1.05, 1.85)] + [(tr((-1.83, 1.45, z)), (0.12, 0.86, 0.06)) for z in (0.90, 2.20)] + [(tr((-1.85, 1.45, 1.55)), (0.04, 0.035, 1.30)), (tr((-1.85, 1.45, 1.62)), (0.04, 0.80, 0.035))], m["be_frame"], r)
        # the ceiling: loose planks on beams (0..15)
        self.pl = []
        for i in range(16):
            x = -1.8 + 0.225 * (i + 0.5)
            o = BZ.boxes("at_pl", [(tr((0, 0, 0)), (0.2247, 4.3, 0.028))], m["be_plank"], r)
            o.location = (x, 0.9, 2.634)
            self.pl.append((o, x))
        self.beam = [bx("at_be", (0, y, 2.555), (3.7, 0.13, 0.15), m["be_plankd"], r, 0.006) for y in (-0.5, 0.75)]
        # three shelves on the back wall
        self.shelf = []
        for z in (1.02, 1.52, 2.02):
            bx("at_sh", (0, 2.86, z), (2.60, 0.28, 0.030), m["be_shelf"], r, 0.003)
            for x in (-1.05, 1.05):
                bx("at_br", (x, 2.90, z - 0.075), (0.028, 0.18, 0.12), m["be_shelf"], r, 0.003)
        q = random.Random(6)
        cols = ("must", "sage", "slate", "wine", "oat", "navy", "plum", "teal")
        for z, spans in ((1.035, ((-1.22, -0.30), (0.62, 1.20))), (1.535, ((-0.25, 0.48),)), (2.035, ((-1.22, -0.62),))):
            for a, b in spans:
                x = a
                while x < b:                                    # books
                    w, h = q.uniform(0.018, 0.042), q.uniform(0.17, 0.25)
                    bx("at_bk", (x + w / 2, 2.89, z + h / 2), (w - 0.002, 0.15, h), m["be_" + q.choice(cols)], r, 0.002)
                    x += w
        for x, z, k in ((-1.02, 1.535, "be_jam"), (-0.82, 1.535, "be_jam2"), (-0.62, 1.535, "be_pick"), (0.72, 1.535, "be_jam"), (0.92, 1.535, "be_pick"), (1.12, 1.535, "be_jam2"), (0.92, 2.035, "be_jam"), (1.12, 2.035, "be_jam2")):
            lathe("at_ja", [(0.0001, 0.0), (0.050, 0.0), (0.055, 0.012), (0.055, 0.095), (0.047, 0.110), (0.0001, 0.111)], m[k], r, (x, 2.86, z), 32, False)
            lathe("at_jl", [(0.0001, 0.134), (0.047, 0.134), (0.050, 0.130), (0.050, 0.108)], m["be_lid"], r, (x, 2.86, z), 32, False)
            bx("at_la", (x, 2.8035, z + 0.055), (0.050, 0.003, 0.040), m["be_label"], r, 0.0)
        SA.BY_ball("at_ba", 0.085, m["be_teal"], r, 32, 20).location = (0.12, 2.85, 1.122)
        for i, (x, z) in enumerate(((0.38, 1.035), (0.47, 1.035), (0.425, 1.120))):    # wooden bricks
            bx("at_bl", (x, 2.82, z + 0.042), (0.080, 0.080, 0.082), m["be_" + ("must", "sage", "wine")[i]], r, 0.006)
        # a bed along the right wall, a rug, a lamp on a stool
        bx("at_bd", (1.28, 1.05, 0.20), (0.92, 1.95, 0.24), m["be_shelf"], r, 0.010), bx("at_bm", (1.28, 1.05, 0.38), (0.88, 1.90, 0.16), m["be_white"], r, 0.05)
        K.sheet("at_qu", lambda u, v: (1.28 + 0.96 * (u - 0.5), 0.10 + 1.45 * v, 0.470 + 0.010 * np.sin(8 * u + 3 * v) * np.sin(9 * v + 1) - 0.24 * np.clip((0.07 - u) / 0.07, 0, 1) ** 1.6), 70, 60, m["be_slate_q"] if "be_slate_q" in m else m["be_teal"], r, 0.024)
        p = SA.BY_ball("at_pi", 0.20, m["be_white"], r, 36, 24)
        p.location, p.scale = (1.30, 1.78, 0.52), (1.55, 0.9, 0.42)
        lathe("at_rug", [(0.0001, 0.012), (0.76, 0.012), (0.80, 0.008), (0.80, 0.0)], m["be_wine"], r, (-0.35, 1.45, 0), 60, False), lathe("at_rug2", [(0.0001, 0.0145), (0.52, 0.0145), (0.54, 0.012)], m["be_oat"], r, (-0.35, 1.45, 0), 60, False)
        self.stool = H.empty("at_st", r, (0.10, 2.10, 0))
        lathe("at_stt", [(0.0001, 0.56), (0.190, 0.56), (0.195, 0.552), (0.190, 0.530), (0.0001, 0.530)], m["be_shelf"], self.stool, (0, 0, 0), 40, False)
        for i in range(3):
            a = 2 * PI * i / 3 + 0.5
            D.tube("at_stl", [V3((0.120 * C(a), 0.120 * S(a), 0.532)), V3((0.200 * C(a), 0.200 * S(a), 0.0))], 0.016, m["be_shelf"], self.stool)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.lamp, self.win = BZ.lamp("at_lamp", "POINT", (1.0, 0.70, 0.40), 0.0, 0.14), BZ.lamp("at_win", "AREA", (0.36, 0.50, 1.0), 0.0, 0.9)
        self.lamp.location = (RX + 0.75, 0.55, 2.05)
        self.win.matrix_world = tr((RX - 2.3, 1.45, 1.75)) @ V3((1, 0.1, -0.25)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        self.set(False)

    def set(self, on=True, lamp=1.0, burst=0.0, hx=0.18, win=1.0, stool=(0.10, 2.10)):
        """burst: the hat has come through at x = hx; the planks fly up and out."""
        show(self.obs, on)
        self.stool.location = (stool[0], stool[1], 0)
        for i, (o, x) in enumerate(self.pl):
            near = math.exp(-((x - hx) / 0.42) ** 2)
            b = max(0.0, burst - 0.35 * abs(x - hx)) if near > 0.02 else 0.0
            sg = 1 if x >= hx else -1
            o.location = (x + sg * 1.1 * b * near, 0.9 + 0.10 * b * S(5 * i), 2.634 + 2.6 * b * near - 1.2 * b * b * near)
            o.rotation_euler = (0.50 * b * S(3 * i + 1) * near, sg * 2.6 * b * near, 0.55 * b * S(7 * i) * near)
        self.lamp.data.energy, self.win.data.energy = (120 * lamp, 26 * win) if on else (0.0, 0.0)


# ---------------------------------------------------------------- things
class Jar:
    """A jam jar, 25 cm. set(M, lid): lid None = off, a matrix, or True (screwed on)."""
    R, H_ = 0.082, 0.225

    def __init__(self, m):
        r = self.root = H.empty("jr")
        R, h = self.R, self.H_
        lathe("jr_g", [(0.0001, 0.004), (R * 0.90, 0.004), (R * 0.985, 0.014), (R, 0.030), (R, h * 0.80), (R * 0.97, h * 0.87), (R * 0.86, h * 0.93), (R * 0.84, h)], m["be_jar"], r, (0, 0, 0), 64, False)
        lathe("jr_b", [(0.0001, 0.0015), (R * 0.86, 0.0015), (R * 0.94, 0.008)], m["be_jar"], r, (0, 0, 0), 64, False)
        lathe("jr_ri", [(R * 0.855, h - 0.004), (R * 0.885, h - 0.002), (R * 0.885, h + 0.003), (R * 0.835, h + 0.003)], m["be_jar"], r, (0, 0, 0), 64, False)
        e = self.lid = H.empty("jl")
        lathe("jl_t", [(0.0001, 0.026), (R * 0.88, 0.026), (R * 0.93, 0.022), (R * 0.94, 0.0), (R * 0.905, 0.0), (R * 0.90, 0.021), (0.0001, 0.0235)], m["be_lid"], e, (0, 0, 0), 64, False)
        for i in range(7):                                      # holes, made with a nail
            a, q = 2 * PI * i / 6, 0.036 if i < 6 else 0.0
            lathe("jl_h", [(0.0001, 0.0266), (0.0052, 0.0266), (0.0068, 0.0262)], m["be_black"], e, (q * C(a), q * S(a), 0), 14, False)
        self.ob = [o for q in (r, e) for o in fam(q) if o.type != "EMPTY"]
        self.set()

    def objs(self):
        return self.ob

    def set(self, M=None, lid=True):
        self.root.matrix_world = FAR if M is None else M
        self.lid.matrix_world = FAR if lid is None or M is None and lid is True else M @ tr((0, 0, self.H_ - 0.017)) if lid is True else lid


class Splinters:
    """What is left of a ceiling: laths and tiles that fly up and come down again. set(u seconds, from where); set() puts them away."""

    def __init__(self, m):
        r = random.Random(12)
        self.o = []
        for i in range(34):
            t = i % 3 == 0
            o = bx("bi_t" if t else "bi_l", (0, 0, 0), (0.17, 0.012, 0.22) if t else (r.uniform(0.02, 0.05), r.uniform(0.012, 0.03), r.uniform(0.10, 0.42)), m["be_tile"] if t else m["be_plank"], None, 0.002)
            a = r.uniform(0, 2 * PI)
            w = r.uniform(0.6, 1.9)
            self.o.append((o, V3((C(a) * w, S(a) * w * 0.7, r.uniform(0.6, 3.6))), V3((r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(-9, 9))), r.uniform(0, 0.10), 0.10 + 0.22 * r.random()))
        self.set()

    def objs(self):
        return [q[0] for q in self.o]

    def set(self, u=-1.0, at=(0, 0, 0)):
        for o, v, w, t0, d in self.o:
            x = u - t0
            o.hide_render = o.hide_viewport = x < 0
            if x < 0:
                o.matrix_world = FAR
                continue
            p = V3(at) + V3((v.x, v.y, 0)).normalized() * d + v * x + V3((0, 0, -4.9 * x * x))
            o.matrix_world = tr(p) @ rot(w.x * x, 4, "X") @ rot(w.y * x, 4, "Y") @ rot(w.z * x, 4, "Z")


class Coin:
    """The money: a big silver coin. set(M)."""

    def __init__(self, m, r=0.020):
        self.o = lathe("co_in", [(0.0001, 0.0013), (r * 0.80, 0.0013), (r * 0.86, 0.0020), (r, 0.0018), (r, -0.0018), (r * 0.86, -0.0020), (r * 0.80, -0.0013), (0.0001, -0.0013)], m["be_gold"], None, (0, 0, 0), 48, False)
        self.set()

    def set(self, M=None):
        self.o.matrix_world = FAR if M is None else M


class Note:
    """A banknote of no country, 14 cm. set(M): it lies in the plane y = 0 of M, the picture looks down -Y."""

    def __init__(self, m):
        r = self.root = H.empty("nt")
        f = lambda u, v: (0.150 * (u - 0.5), 0.006 * np.sin(5.5 * u + 0.6), 0.074 * (v - 0.5))    # noqa: E731
        K.sheet("nt_p", f, 30, 8, m["be_note"], r, 0.0008)
        for x, z, w, h in ((0, 0.030, 0.138, 0.003), (0, -0.030, 0.138, 0.003), (-0.0675, 0, 0.003, 0.062), (0.0675, 0, 0.003, 0.062)):
            y = lambda x: 0.006 * S(5.5 * (x / 0.150 + 0.5) + 0.6)    # noqa: E731
            K.sheet("nt_l", lambda u, v, x=x, z=z, w=w, h=h: (x + w * (u - 0.5), 0.006 * np.sin(5.5 * ((x + w * (u - 0.5)) / 0.150 + 0.5) + 0.6) - 0.0010, z + h * (v - 0.5)), 24, 3, m["be_noted"], r, 0.0003)
        for s, k in ((-0.046, "10"), (0.046, "10")):
            o = K.text("nt_t", k, 0.022, m["be_noted"], (s, 0.006 * S(5.5 * (s / 0.150 + 0.5) + 0.6) - 0.0012, 0.014), (PI / 2, 0, 0), r, 0.0002)
            del o
        q = [(0.019 * C(a), 0.022 * S(a)) for a in np.linspace(0, 2 * PI, 40, endpoint=False)]
        v = [(x, 0.006 * S(5.5 * (x / 0.150 + 0.5) + 0.6) - 0.0011, z) for x, z in q]
        E.solid("nt_o", v, [tuple(range(40))], m["be_noted"], r, False)
        self.ob = [o for o in fam(r) if o.type != "EMPTY"]
        self.set()

    def objs(self):
        return self.ob

    def set(self, M=None):
        self.root.matrix_world = FAR if M is None else M


class Moon93:
    """A moon that can be taken down and put in a pocket. set(at, r, e): a ball of radius r."""

    def __init__(self, m):
        self.m = m
        self.o = SA.BY_ball("mo_on", 1.0, m["be_moon"], None, 64, 40)
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False
        nt = m["be_moon"].node_tree
        p = nt.nodes["Principled BSDF"]
        tc, no, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB")
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 2.1, 5
        e = rp.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = 0.40, (0.46, 0.50, 0.58, 1), 0.60, (0.96, 0.96, 0.98, 1)
        nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(no.outputs["Fac"], rp.inputs[0]), nt.links.new(rp.outputs[0], p.inputs["Emission Color"])
        p.inputs["Base Color"].default_value = (0, 0, 0, 1)
        self.li = BZ.lamp("mo_li", "POINT", (0.80, 0.88, 1.0), 0.0, 0.5)
        self.h = [H_ for H_ in (__import__("hunan").halo("mo_h", (0.62, 0.74, 1.0)),)]
        self.set()

    def set(self, at=None, r=1.0, e=1.3, cam=(0, 0, 0), glow=0.30, light=0.0):
        if at is None:
            self.o.matrix_world = FAR
            self.li.data.energy = 0.0
            self.h[0]((0, 0, -300), cam, 1, 0)
            return
        self.o.matrix_world = tr(at) @ rot(0.6, 4, "Z") @ Matrix.Scale(r, 4)
        self.m["_moon"].inputs["Emission Strength"].default_value = e
        self.li.location, self.li.data.energy, self.li.data.shadow_soft_size = at, light, r
        self.h[0](tuple(at), cam, r * 4.6, glow)


# ---------------------------------------------------------------- people
def me_(m):
    """Me: Robin's age, a cream jumper, a bottle-green knitted hat."""
    p = SK._kid(m, "rie", 0.80, "", "bz_hair", "parted", "be_cream", False)
    VI._dress(p, m, "be_cream", BC.PYJ, "be_creamd", 0.0, 0.0, 1.05)
    lathe("rie_nb", [(0.060, 1.298), (0.072, 1.302), (0.076, 1.322), (0.070, 1.342), (0.060, 1.344)], m["be_creamd"], p.g.root, (0, 0.002, 0), 48, False)
    e = p.cap = H.empty("rie_cap", p.h.head)
    q = type("P", (), {})()
    q.h = type("P", (), {})()
    q.h.head = e
    BA.cap(m, q, "be_green", "be_greenp", "rie_hat")
    SK.benchlegs(p, m, "bz_jean")

    def pull(k=0.0):
        """1: Grandma has pulled it down over my eyes."""
        e.matrix_local = tr((0, -0.004 * k, -0.062 * k)) @ rot(0.10 * k, 4, "X") @ Matrix.Diagonal((1 + 0.03 * k, 1 + 0.02 * k, 1 + 0.10 * k, 1))
    p.pull = pull
    pull()
    return p


def sis_(m):
    """My baby sister: two, lilac pyjamas with feet, two fair pigtails. Her head is as big as mine."""
    p = VI._kid(m, "sis", 0.50, "bz_sk3", "bz_hd3", "bz_nl", "bz_iris", "bz_hair3", "be_lilac", "be_lilacd", "be_lilac", True)
    VI._dress(p, m, "be_lilac", BC.PYJ, "be_lilacd", 0.0, 0.0, 1.16)
    lathe("sis_nb", [(0.060, 1.298), (0.070, 1.302), (0.072, 1.322), (0.062, 1.328)], m["be_lilacd"], p.g.root, (0, 0.002, 0), 48, False)
    stand, base = p.stand, p.h.root.matrix_basis.copy()

    def big(*a_, **k_):
        p.h.root.matrix_basis = base                            # or her head grows with every picture
        M = stand(*a_, **k_)
        p.h.root.matrix_basis = p.h.root.matrix_basis @ tr((0, 0, -0.022)) @ Matrix.Scale(1.27, 4)
        return M
    p.stand = big
    return p


def gran93(m):
    """My grandma, who does not look up: a blue cardigan, a long skirt, her white hair in a bun, glasses."""
    import school as SC
    p = SC.Miss(dict(m, skold=m["be_old"], nnail=m["bz_nl"], misscard=m["be_card"], missskirt=m["be_skirt"], h_grey=m["be_silver"], leather=m["be_choc"], sbrass=m["be_white"], iris=m["bz_iris"]))
    for o in list(p.h.hair):
        bpy.data.objects.remove(o)
    SK.HeadT._hair(p.h, np.random.default_rng(15), m["be_silver"], 1)
    r = np.random.default_rng(4)
    L = []                                                      # the bun
    for i in range(420):
        a, b = r.uniform(0, 2 * PI), r.uniform(0.2, 2.6)
        q = [V3((0.036 * S(b) * C(a + 1.4 * u), 0.030 * C(b) + 0.004, 0.036 * S(b) * S(a + 1.4 * u))) * (1 + 0.05 * r.normal() * u) for u in np.linspace(0, 1, 7)]
        L.append([tuple(V3((0, 0.124, 0.066)) + w) for w in q])
    p.h.hair.append(E.tubes("omi_bun", np.array(L), 0.0014, m["be_silver"], p.h.head, 4))
    o = SA.BY_ball("omi_bu", 0.033, m["be_silver"], p.h.head, 24, 16)
    o.location = (0, 0.124, 0.066)
    p.h.hair.append(o)
    GN._glasses(m, p.h.head, "be_gold")
    return p


def objs_(p):
    """Everything a figure is made of."""
    if hasattr(p, "objs"):
        return p.objs()
    L = p.g.parts() + [o for o in fam(p.h.root) if o.type != "EMPTY"]
    return L + [o for h in p.g.hands for o in fam(h.root) if o.type == "MESH" and o not in L]


def thin_(p, keep=0.22, fat=1.9):
    """Combs out most of somebody's hair (fewer and thicker strands) for people who only stand in a crowd."""
    for o in objs_(p):
        if o.type != "MESH" or len(o.data.vertices) < 24000:
            continue
        me = o.data
        n = len(me.vertices)
        co = np.empty(n * 3, np.float32)
        me.vertices.foreach_get("co", co)
        md = o.modifiers.new("thin", "DECIMATE")
        md.ratio = max(0.06, 9000 / n)
        md.use_collapse_triangulate = False


class Town:
    """Everybody who lives here. Six people in five attitudes, as often as needed: 0 looking up, 1 up and pointing, 2 looking at their shoes, 3 bending down to search, 4 looking straight ahead.
    set([(who, attitude, matrix), ...])."""

    def __init__(self, m, n=46):
        mm = dict(m, ti_sk=m["bz_sk3"], ti_hd=m["bz_hd3"], ti_nl=m["bz_nl"])
        mb = dict(m, ti_sk=m["bz_sk2"], ti_hd=m["bz_hd2"], ti_nl=m["bz_nl2"])

        def capped(p, key, kind):
            BA.nohat(p)
            (GN.beanie if kind else GN.felt)(p.hat, m, key)
            return p
        mk = (lambda: capped(BA.man(m, "toa", 1.04, (0.520, 0.330, 0.250), "be_navy", "be_choc", "bz_grey", "deacon", (((0.050, -0.055, -0.050), (0.010, -0.004, 0.0), 0.034),), 31), "be_choc", 0),
              lambda: TG._mama(mm, "be_wine", "bz_hair"),
              lambda: capped(BA.man(m, "tob", 1.08, (0.230, 0.130, 0.085), "be_must", "be_navy", "bz_hair2", "deacon", (((0.0, -0.105, -0.020), (0, 0.004, 0.0), 0.020),), 33), "be_teal", 1),
              lambda: TG._mama(mb, "be_teal", "bz_hair2"),
              lambda: SK._kid(m, "toc", 0.78, "3", "bz_hair3", "girl", "be_plum"),
              lambda: SK._kid(m, "tod", 0.66, "2", "bz_hair2", "boy", "be_sage", True))
        self.me = []
        I = Matrix()
        for i, f in enumerate(mk):
            p, kid, L = f(), i > 3, []
            k = p.k if kid else 1.0
            thin_(p)
            for q in range(5):
                if q == 1 and i in (0, 2, 5):                   # only three of them point
                    L.append(L[0])
                    continue
                h = [None, None]
                nod, lean = {0: (-0.40, -0.03), 1: (-0.44, -0.04), 2: (0.50, 0.10), 3: (0.42, 0.78), 4: (0.0, 0.0)}[q]
                face = dict(lids=1.0, smile=0.05, jaw=0.75) if q < 2 else dict(lids=0.55, smile=0.15) if q in (2, 3) else dict(lids=0.95, smile=0.3)
                if q == 1:
                    s = 1 if i % 2 else -1
                    w = B.grip(V3((s * 0.30 * k, -0.30 * k, 1.78 * k * (0.80 if kid else 1.0) / (0.80 if kid else 1.0))), V3((s * 0.12, -0.34, 0.93)), V3((-s * 0.35, -0.90, -0.25)))
                    h[0 if s < 0 else 1] = w
                elif q == 3:                                    # hands towards the ground
                    zz = 0.42 * k if kid else 0.55
                    h = [B.grip(V3((s * 0.17 * k, -0.52 * k, zz + 0.10 * (s > 0) * k)), V3((-s * 0.10, -0.35, -0.93)), V3((-s * 0.30, 0.90, -0.30))) for s in (-1, 1)]
                kw = dict(nod=nod, hands=tuple(h), hint=(0.75, 0.25, -0.55))
                if kid:
                    p.stand(0, 0, 0, 0, lean=lean * 0.7, face=face, **kw)
                elif i in (1, 3):
                    p.pose(I, dict(face, nod=nod), lean=lean, hands=tuple(h), hint=(0.75, 0.25, -0.55))
                else:
                    p.pose(I, dict(face, nod=nod), True, lean=lean, hands=tuple(h), hint=(0.75, 0.25, -0.55))
                for w, hd in enumerate(p.g.hands):
                    if kid:
                        hd.sign("point" if q == 1 and h[w] is not None else "rest")
                    else:
                        hd.set(*(((0.04, 1.15, 1.25, 1.30), 0.7) if q == 1 and h[w] is not None else ((0.35, 0.40, 0.46, 0.52), 0.25)))
                L.append(MC.bake(f"to_{i}{q}", objs_(p)))
            self.me.append(L)
            for nm in [o.name for o in objs_(p)]:
                if nm in bpy.data.objects:
                    bpy.data.objects.remove(bpy.data.objects[nm])
        self.o = []
        for i in range(n):
            o = bpy.data.objects.new(f"to_wn{i}", self.me[i % 6][0])
            bpy.context.scene.collection.objects.link(o)
            self.o.append(o)
        self.set()

    def objs(self):
        return self.o

    def set(self, L=()):
        for o, q in zip(self.o, list(L) + [None] * (len(self.o) - len(L))):
            o.hide_render = o.hide_viewport = q is None
            if q is not None:
                o.data, o.matrix_world = self.me[q[0]][q[1]], q[2]
            else:
                o.matrix_world = FAR

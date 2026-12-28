"""EP105: a small field with stone walls all round, one red gate, a kitchen light on the hill; the deep path; one piece of grass; and the kitchen.
Field at the origin (the gate in the wall towards -Y, the house beyond the wall towards +Y); the patch of grass at SX, the deep path at PX, the kitchen at KX, the many fields at QX. Metres.
Red is the way out: the gate, the kitchen door, my sister's shoes. Nothing else is red."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import bazyl as BZL
import bengal as B
import birch as BI
import biscuit as BC
import breizh as BZ
import canot as CN
import car as K
import detail as D
import dresser as DR
import eire as E
import gott as GT
import gumnut as GN
import hag as H
import marche as MC
import salar as SA
import school as SC
import skogs as SK
import souris as RI
import station as Q
import tangren as TG
import varde as VD
import village as V
import vitrine as VI
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
G2 = PI / 2
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, place = GT.fam, GT.show, A.bx, A.lathe, A.ease, RI.place
FAR = tr((0, 0, -300))
AX, AY, RC = 6.6, 10.5, 2.2                                     # half the field, the radius of its corners (the middle of the wall)
WH = 1.10                                                       # the wall
GX, GW = 1.2, 1.18                                              # the gate: its middle in the wall y = -AY, half its width
HOUSE = V3((-2.6, 35.0, 0.0))
TREE = V3((-3.9, 4.6, 0.0))
SX, PX, KX, QX = 800.0, 400.0, 1200.0, 2400.0


# ---------------------------------------------------------------- the ground
def _len():
    return 2 * (2 * AX - 2 * RC) + 2 * (2 * AY - 2 * RC) + 2 * PI * RC


def along(s):
    """A place on the wall: s metres from the gate, clockwise seen from above. Returns x, y and the way inside (nx, ny)."""
    a, b = AX - RC, AY - RC
    s = (s + (GX + a)) % _len()
    for k in range(4):                                          # south, east, north, west: a straight piece, a corner
        ln = 2 * a if k % 2 == 0 else 2 * b
        if s < ln:
            t = s - ln / 2
            return ((t, -AY, 0, 1), (AX, t, -1, 0), (-t, AY, 0, -1), (-AX, -t, 1, 0))[k]
        s -= ln
        if s < RC * G2:
            q = s / RC - G2 + k * G2
            cx, cy = ((a, -b), (a, b), (-a, b), (-a, -b))[k]
            return cx + RC * C(q), cy + RC * S(q), -C(q), -S(q)
        s -= RC * G2
    return along(0)


def inner(x, y):
    """How far inside the wall's middle a place is (metres; negative outside)."""
    x, y = np.abs(np.asarray(x, float)) - (AX - RC), np.abs(np.asarray(y, float)) - (AY - RC)
    return RC - np.where((x > 0) & (y > 0), np.hypot(np.maximum(x, 0), np.maximum(y, 0)), np.maximum(x, y))


def gz(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = inner(x, y)
    z = 0.035 * np.sin(0.9 * x + 0.5 * y) * np.sin(0.6 * y - 0.7 * x + 1.0) + 0.010 * np.sin(3.1 * x + 1.3 * y)
    z = z - 0.045 * np.exp(-((d - 1.05) / 0.26) ** 2)                                                           # where we went, along the wall
    out = np.clip((-d - 0.6) / 6.0, 0, 1)
    hill = 3.4 * np.clip((y - 13.0) / 24.0, 0, 1) ** 1.3 - 0.8 * np.clip((-y - 13.0) / 30.0, 0, 1) + 0.5 * np.sin(0.09 * x + 1.0) * np.sin(0.07 * y)
    return z + out * hill


def gz1(x, y):
    return float(gz(x, y))


# ---------------------------------------------------------------- materials
def mats():
    m = TG.moremats(BC.mats())
    n, g, met = D.mat, Q.gloss, BI._metal
    m["le_turf"] = DR.turf("le_turf")
    m["le_blade"], m["le_hump"] = GN.tonemat("le_blade", 0.62, 0.22, 0.25), GN.tonemat("le_hump", 0.70, 0.16, 0.0)
    m["le_stone"], m["le_core"] = GN.tonemat("le_stone", 0.86, 0.22), n("le_core", (0.020, 0.022, 0.026), 0.95)
    m["le_red"] = g(n("le_red", (0.560, 0.020, 0.014), 0.42, (0.430, 0.013, 0.010), 12, 0.10), 0.34, 0.45)
    m["le_iron"] = met(n("le_iron", (0.060, 0.062, 0.068), 0.45, (0.045, 0.045, 0.050), 60, 0.1), 0.8)
    m["le_post"] = n("le_post", (0.150, 0.125, 0.105), 0.9, (0.085, 0.070, 0.060), 14, 0.5)
    m["le_bark"], m["le_far"] = n("le_bark", (0.050, 0.044, 0.046), 0.95, (0.026, 0.022, 0.024), 14, 0.8), n("le_far", (0.018, 0.034, 0.030), 0.95, (0.012, 0.024, 0.022), 0.6, 0.0)
    m["dr_hwall"], m["dr_hroof"], m["dr_dark"] = n("le_hwall", (0.260, 0.250, 0.270), 0.9, (0.200, 0.195, 0.215), 1.6, 0.1), n("le_hroof", (0.040, 0.044, 0.058), 0.9, (0.028, 0.031, 0.042), 3, 0.2), n("le_hdark", (0.012, 0.014, 0.022), 0.4)
    m["dr_win"], q = V.emit("le_win", (1.0, 0.60, 0.22), 7.0)
    m["_win"] = q.inputs["Emission Strength"]
    m["le_earth"], m["le_mud"] = n("le_earth", (0.082, 0.052, 0.036), 0.95, (0.046, 0.028, 0.020), 11, 0.7), g(n("le_mud", (0.060, 0.038, 0.026), 0.6, (0.036, 0.022, 0.016), 20, 0.5), 0.48, 0.35)
    # clothes
    m["le_knit"], m["le_knitd"] = n("le_knit", (0.560, 0.500, 0.390), 0.92, (0.450, 0.395, 0.300), 130, 0.45), n("le_knitd", (0.400, 0.345, 0.255), 0.92, (0.320, 0.270, 0.195), 90, 0.6)
    m["le_jean"] = n("le_jean", (0.036, 0.066, 0.125), 0.9, (0.024, 0.046, 0.092), 110, 0.35)
    m["le_yel"], m["le_yeld"] = n("le_yel", (0.720, 0.470, 0.105), 0.85, (0.620, 0.390, 0.075), 60, 0.35), n("le_yeld", (0.560, 0.330, 0.055), 0.88, (0.470, 0.270, 0.040), 80, 0.4)
    m["le_tight"], m["le_sock"] = n("le_tight", (0.310, 0.300, 0.340), 0.9, (0.260, 0.250, 0.290), 100, 0.3), n("le_sock", (0.300, 0.320, 0.360), 0.95, (0.240, 0.255, 0.290), 80, 0.6)
    m["le_shoe"], m["le_sole"] = g(n("le_shoe", (0.150, 0.082, 0.040), 0.55, (0.090, 0.048, 0.024), 13, 0.25), 0.50, 0.35), n("le_sole", (0.050, 0.036, 0.028), 0.85, (0.028, 0.020, 0.016), 24, 0.5)
    m["le_lace"], m["le_in"] = n("le_lace", (0.420, 0.350, 0.240), 0.9), n("le_in", (0.052, 0.034, 0.024), 0.95)
    m["le_old"] = n("le_old", (0.074, 0.070, 0.052), 0.95, (0.040, 0.046, 0.028), 18, 0.6)
    m["le_new"], m["le_newsole"] = g(n("le_new", (0.620, 0.012, 0.012), 0.16, (0.560, 0.010, 0.010), 8, 0.0), 0.11, 0.75), n("le_newsole", (0.740, 0.690, 0.590), 0.7, (0.710, 0.655, 0.550), 30, 0.05)
    m["le_buck"] = met(n("le_buck", (0.700, 0.620, 0.440), 0.22), 0.95)
    m["le_tag"], m["le_ink"] = n("le_tag", (0.780, 0.760, 0.700), 0.6), n("le_ink", (0.030, 0.034, 0.060), 0.8)
    # the kitchen
    m["le_kwall"], m["le_kpan"] = n("le_kwall", (0.520, 0.420, 0.250), 0.9, (0.470, 0.375, 0.215), 5, 0.08), g(n("le_kpan", (0.075, 0.130, 0.130), 0.55, (0.060, 0.108, 0.108), 18, 0.08), 0.42, 0.35)
    m["le_kfl"], m["le_kceil"] = BC.boards("le_kfl", (0.230, 0.130, 0.066), (0.150, 0.080, 0.040)), n("le_kceil", (0.420, 0.380, 0.300), 0.95)
    m["le_oak"] = n("le_oak", (0.210, 0.116, 0.054), 0.55, (0.140, 0.074, 0.034), 16, 0.18)
    m["le_enam"], m["le_blue"] = g(n("le_enam", (0.560, 0.570, 0.560), 0.25), 0.18, 0.5), g(n("le_blue", (0.040, 0.090, 0.200), 0.25), 0.16, 0.5)
    m["le_shade"], q = V.emit("le_shade", (1.0, 0.66, 0.32), 2.2)
    m["_shade"] = q.inputs["Emission Strength"]
    q.inputs["Base Color"].default_value = (0.62, 0.50, 0.32, 1)
    m["le_fire"], q = V.emit("le_fire", (1.0, 0.36, 0.06), 3.0)
    m["_fire"] = q.inputs["Emission Strength"]
    m["le_soup"] = g(n("le_soup", (0.460, 0.230, 0.050), 0.3, (0.380, 0.180, 0.040), 30, 0.2), 0.2, 0.5)
    m["le_night"], q = V.emit("le_night", (0.012, 0.015, 0.042), 1.0)
    m["le_curt"] = VD.stripes("le_curt", ((0.480, 0.470, 0.440), (0.480, 0.470, 0.440), (0.100, 0.170, 0.190)), 0.060, "X", 0.3)
    m["le_dress"], m["le_dressd"] = n("le_dress", (0.120, 0.170, 0.210), 0.9, (0.095, 0.140, 0.175), 50, 0.3), n("le_dressd", (0.070, 0.105, 0.135), 0.9)
    m["le_mist"] = None
    for k, a in (("le_turf", 0.0085), ("le_blade", 0.0085), ("le_stone", 0.0085), ("le_hump", 0.0085), ("le_far", 0.0100), ("dr_hwall", 0.0085), ("dr_hroof", 0.0085), ("le_bark", 0.0085)):
        BI.air(m[k], a, 0.80)
    return m


# ---------------------------------------------------------------- the wall
def _pebble(r, n=5):
    """A field stone in a cube of side 1: points and faces (all quads)."""
    V_, F, at = [], [], {}
    fr = [(0, 1, 2), (1, 2, 0), (2, 0, 1)]
    for ax, u, v in fr:
        for sg in (-1, 1):
            idx = {}
            for i in range(n):
                for j in range(n):
                    p = [0, 0, 0]
                    p[ax], p[u], p[v] = sg, -1 + 2 * i / (n - 1), -1 + 2 * j / (n - 1)
                    k = tuple(round(q, 4) for q in p)
                    if k not in at:
                        at[k] = len(V_)
                        V_.append(k)
                    idx[i, j] = at[k]
            for i in range(n - 1):
                for j in range(n - 1):
                    q = (idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1])
                    F.append(q if sg > 0 else q[::-1])
    P = np.array(V_, float)
    P = P * (1 - 0.30 * (P ** 2).sum(1)[:, None] / 3)                                                           # the corners go
    for _ in range(4):
        a, w_, h = r.normal(size=3), r.normal(size=3), r.uniform(0, 6)
        P += 0.055 * np.sin(P @ (a * 1.6) + h)[:, None] * (w_ / np.linalg.norm(w_))
    for _ in range(3):                                          # and a few flat places
        d = r.normal(size=3)
        d /= np.linalg.norm(d)
        q = P @ d
        P -= np.maximum(0, q - 0.70)[:, None] * d
    return P * 0.5 / 0.80, np.array(F)


class Heap:
    """Collects stones, then makes one mesh of them."""

    def __init__(self, seed):
        self.r = np.random.default_rng(seed)
        self.kinds = [_pebble(self.r) for _ in range(9)]
        self.V, self.F, self.C, self.n = [], [], [], 0

    def add(self, M, size, moss=0.0):
        P, F = self.kinds[self.r.integers(9)]
        P = P * np.array(size)
        R = np.array(M)
        X = P @ R[:3, :3].T + R[:3, 3]
        t = self.r.uniform(0.75, 1.20)
        c = np.array((0.200, 0.196, 0.210)) * t * (1 + self.r.normal(0, 0.05, 3))
        N = (P / np.array(size)) @ R[:3, :3].T
        up = np.clip((N[:, 2] - 0.18) * 3, 0, 1)
        lich = np.clip(np.sin(X[:, 0] * 23 + X[:, 2] * 17) * np.sin(X[:, 1] * 21 - X[:, 2] * 13) * 1.6 - 0.75, 0, 1)
        k = np.clip(moss * up * (0.6 + 0.6 * np.sin(7 * X[:, 0] + 5 * X[:, 1])), 0, 0.85)[:, None]
        col = c * (0.62 + 0.38 * np.clip(N[:, 2] + 0.55, 0, 1))[:, None]
        col = col * (1 - 0.6 * lich[:, None]) + 0.6 * lich[:, None] * np.array((0.330, 0.340, 0.250))
        col = col * (1 - k) + k * np.array((0.060, 0.098, 0.030))
        self.V.append(X), self.F.append(F + self.n), self.C.append(col)
        self.n += len(P)

    def mesh(self, name, m):
        return GN.tonemesh(name, np.concatenate(self.V), np.concatenate(self.F), np.clip(np.concatenate(self.C), 0, 1), m)


def _course(h, s0, s1, r, where, zf, top=True, thick=0.36):
    """Stones without mortar between s0 and s1. where(s) -> x, y, nx, ny; zf(x, y): the ground."""
    z, k = -0.05, 0
    while z < WH - 0.20:
        hh = r.uniform(0.105, 0.165) * (1.15 if z < 0.2 else 1.0)
        s = s0 + (r.uniform(0.0, 0.16) if k % 2 else 0.0)
        while s < s1 - 0.05:
            w = min(r.uniform(0.17, 0.44), s1 - s)
            if s1 - s - w < 0.09:
                w = s1 - s
            x, y, nx, ny = where(s + w / 2)
            a = math.atan2(ny, nx) - G2
            t = thick * (1.12 - 0.16 * z / WH)
            M = tr((x + r.normal(0, 0.012), y + r.normal(0, 0.012), zf(x, y) + z + hh / 2 + r.normal(0, 0.006))) @ rot(a + r.normal(0, 0.05), 4, "Z") @ rot(r.normal(0, 0.035), 4, "Y")
            h.add(M, (w * 1.06, t * r.uniform(0.92, 1.08), hh * 1.13), 0.55 if z > 0.6 else 0.35)
            s += w
        z += hh
        k += 1
    if top:                                                     # the last row stands on edge
        s = s0
        while s < s1 - 0.03:
            w = min(r.uniform(0.09, 0.17), s1 - s)
            x, y, nx, ny = where(s + w / 2)
            hh = r.uniform(0.20, 0.30)
            M = tr((x, y, zf(x, y) + z + hh / 2 - 0.02)) @ rot(math.atan2(ny, nx) - G2, 4, "Z") @ rot(0.14 + r.normal(0, 0.07), 4, "Y") @ rot(r.normal(0, 0.05), 4, "X")
            h.add(M, (w * 1.04, 0.34 * r.uniform(0.85, 1.05), hh), 0.9)
            s += w


def gate_(m, par, name="le_gate"):
    """Five red bars, two uprights and a slanting one; hinged at x = 0, 2.3 m long, z from the ground."""
    e = H.empty(name, par)
    L = 2 * GW - 0.10
    for z, h in ((0.20, 0.075), (0.40, 0.075), (0.60, 0.075), (0.82, 0.075), (1.08, 0.095)):
        bx(name + "_b", (L / 2, 0, z), (L, 0.034, h), m["le_red"], e, 0.006)
    for x in (0.045, L / 2, L - 0.045):
        bx(name + "_b", (x, -0.030, 0.64), (0.088, 0.030, 1.02), m["le_red"], e, 0.006)
    ln = math.hypot(L / 2 - 0.10, 0.80)
    for s in (0, 1):
        o = bx(name + "_b", (0, 0, 0), (ln, 0.026, 0.066), m["le_red"], e, 0.005)
        o.matrix_basis = tr((L * (0.25 + 0.5 * s), 0.030, 0.64)) @ rot(-math.atan2(0.80, L / 2 - 0.10) * (1 if s == 0 else -1), 4, "Y")
    for z in (0.22, 1.06):
        bx(name + "_i", (0.02, 0.0, z), (0.18, 0.052, 0.040), m["le_iron"], e, 0.004)
    bx(name + "_i", (L - 0.03, -0.055, 0.86), (0.16, 0.022, 0.026), m["le_iron"], e, 0.004)
    return e


# ---------------------------------------------------------------- those who stayed
def tone_(seed, k=1.0):
    def f(P, N):
        q = 0.5 + 0.5 * np.sin(9 * P[:, 0] + 5 * P[:, 2] + seed) * np.sin(7 * P[:, 1] - 4 * P[:, 2])
        return (np.array((0.105, 0.178, 0.044)) * (0.70 + 0.7 * q[:, None]) + np.array((0.030, 0.016, 0.004)) * q[:, None]) * k
    return f


HUMP = dict(                                                    # sitting, knees up, looking to -Y: (middle, radii)
    body=(((0, 0.10, 0.17), (0.235, 0.20, 0.19)), ((0, 0.13, 0.36), (0.195, 0.150, 0.215)), ((-0.095, -0.13, 0.24), (0.080, 0.105, 0.200)), ((0.095, -0.13, 0.24), (0.080, 0.105, 0.200)),
          ((-0.10, -0.26, 0.055), (0.060, 0.120, 0.050)), ((0.10, -0.26, 0.055), (0.060, 0.120, 0.050)), ((-0.19, 0.0, 0.34), (0.060, 0.15, 0.065)), ((0.19, 0.0, 0.34), (0.060, 0.15, 0.065)), ((0, -0.15, 0.375), (0.170, 0.060, 0.050))),
    head=(((0, 0.0, 0.10), (0.108, 0.112, 0.122)),),
)


class Humps:
    """Seven who sat down along the wall. set(on, moved): the third one makes room."""
    SP = ((8.6, 1.00, 0.05), (11.0, 0.86, -0.10), (17.4, 1.02, 0.08), (18.45, 0.92, -0.06), (27.2, 0.80, 0.02), (38.0, 1.05, -0.04), (47.6, 0.90, 0.06))

    def __init__(self, m):
        r = self
        ln = lambda P, N: 0.055 + 0.060 * np.clip(N[:, 2], 0, 1)                                                # noqa: E731
        lie = lambda P, N: np.stack([0.25 * np.sin(8 * P[:, 1]), 0.2 * np.sin(9 * P[:, 0]), -0.9 + 0 * P[:, 0]], 1)    # noqa: E731
        bodies = [GN.pelt(f"le_hb{i}", HUMP["body"], 5200, m["le_hump"], ln, lie, tone_(i), i + 3, 0.62, 0.55, 0.0052, 3) for i in range(2)]
        heads = [GN.pelt(f"le_hh{i}", HUMP["head"], 1700, m["le_hump"], lambda P, N: 0.060 + 0.075 * np.clip(0.4 - N[:, 1] * 0.3, 0, 1), lie, tone_(i + 5, 0.95), i + 9, 0.50, 0.55, 0.0050, 3) for i in range(2)]
        r.ob = []
        for i, (s, k, a) in enumerate(self.SP):
            e = H.empty(f"le_hm{i}")
            b, h = bpy.data.objects.new(f"le_hm{i}_b", bodies[i % 2]), bpy.data.objects.new(f"le_hm{i}_h", heads[i % 2])
            for o in (b, h):
                bpy.context.scene.collection.objects.link(o)
                o.parent = e
            r.ob.append((e, b, h, s, k, a))
        old = dict(m, le_shoe=m["le_old"], le_sole=m["le_core"], le_lace=m["le_old"])
        self.sh = []
        for j in range(2):                                      # what sticks out of the grass at the bottom: shoes. Some of them on the wrong feet
            P = [Shoe(old, f"le_os{i}", (1, -1)[(i + j) % 2]) for i in range(2)]
            for i, q in enumerate(P):
                q.e.matrix_world = tr(((-0.105, 0.105)[i], -0.245, 0.012)) @ rot((-0.22, 0.26)[i], 4, "Z") @ rot(-0.62, 4, "X") @ tr((0, -0.078, 0)) @ Matrix.Scale(0.94, 4)
            bpy.context.view_layer.update()
            self.sh.append(MC.bake(f"le_osm{j}", [o for q in P for o in q.obs]))
            for nm in [o.name for q in P for o in fam(q.e)]:
                if nm in bpy.data.objects:
                    bpy.data.objects.remove(bpy.data.objects[nm])
        for i, (e, *_) in enumerate(r.ob):
            o = bpy.data.objects.new(f"le_hm{i}_s", self.sh[i % 2])
            bpy.context.scene.collection.objects.link(o)
            o.parent = e
        A_ = (((0, 0, 0), (0.062, 0.062, 0.062)), ((0.050, -0.045, -0.105), (0.054, 0.054, 0.070)), ((0.105, -0.080, -0.195), (0.046, 0.046, 0.066)), ((0.150, -0.095, -0.270), (0.056, 0.066, 0.040)))
        self.pat = bpy.data.objects.new("le_pat", GN.pelt("le_pat", A_, 1500, m["le_hump"], lambda P, N: 0.040 + 0.030 * np.clip(N[:, 2], 0, 1), lie, tone_(7), 5, 0.5, 0.55, 0.0048, 3))
        bpy.context.scene.collection.objects.link(self.pat)
        self.pat.parent = r.ob[3][0]
        self.on = None
        self.set()

    def at(self, i, moved=0.0):
        """Where one sits: the matrix of its place, before its own size."""
        e, b, h, s, k, a = self.ob[i]
        x, y, nx, ny = along(s + moved)
        x, y = x + nx * 0.40, y + ny * 0.40
        return tr((x, y, gz1(x, y) - 0.02)) @ rot(math.atan2(nx, -ny) + a, 4, "Z")

    def set(self, on=False, looks=(), moved=0.0, t=0.0, who=3, only=None, pat=None):
        """looks: (number, yaw, nod) of heads that are not bowed; moved: how far number `who` has shuffled along (metres)."""
        lk = {q[0]: q[1:] for q in looks}
        for i, (e, b, h, s, k, a) in enumerate(self.ob):
            if not on or (only is not None and i not in only):
                e.matrix_basis = FAR
                continue
            mv = moved if i == who else 0.0
            w = S(2 * PI * mv / 0.22) if i == who else 0.0
            yaw, nod = lk.get(i, (0.0, 1.0))
            e.matrix_basis = self.at(i, mv) @ rot(0.09 * w, 4, "Y") @ tr((0, 0, 0.022 * abs(w))) @ Matrix.Scale(k, 4)
            br = 0.012 * S(1.1 * t + 1.9 * i)
            h.matrix_basis = tr((0, 0.045 - 0.065 * nod, 0.585 - 0.055 * nod + 0.5 * br)) @ rot(yaw, 4, "Z") @ rot(0.62 * nod + br, 4, "X")
        self.pat.matrix_basis = (tr((0.205, 0.0, 0.355)) @ rot(0.75 * pat, 4, "Y") @ rot(-0.35 * pat, 4, "X")) if on and pat is not None else tr((0, 0, -300))
        self.on = on


# ---------------------------------------------------------------- the field
class Field:
    """set(on, gate, close, house): gate None (there is none) or how far it is open (0..1.6 rad); close 0..1: it goes down and the wall comes up."""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("le_field")
        r = np.random.default_rng(11)
        # the land: fine inside, coarse outside
        gx = np.concatenate([-np.geomspace(70, 8.2, 26), np.linspace(-7.8, 7.8, 112), np.geomspace(8.2, 70, 26)])
        gy = np.concatenate([-np.geomspace(60, 12.0, 22), np.linspace(-11.6, 11.6, 164), np.geomspace(12.0, 90, 40)])
        X, Y = np.meshgrid(gx, gy, indexing="ij")
        d = inner(X, Y)
        o = SA.gridfast("le_land", X, Y, gz(X, Y), m["le_turf"], dict(pth=(0.75 * np.exp(-((d - 1.05) / 0.22) ** 2)).astype(np.float32)))
        o.parent = e
        # grass
        P = np.column_stack([r.uniform(-AX, AX, 150000), r.uniform(-AY, AY, 150000)])
        d = inner(P[:, 0], P[:, 1])
        keep = (d > 0.16) & (r.random(len(P)) > 0.80 * np.exp(-((d - 1.05) / 0.24) ** 2))
        P = P[keep][:120000]
        hi = np.clip(0.6 + 0.4 * np.sin(1.1 * P[:, 0] + 0.7) * np.sin(0.8 * P[:, 1]) + 0.9 * np.exp(-(inner(P[:, 0], P[:, 1]) - 0.2) / 0.16), 0.35, 1.5)
        n1 = r.random(len(P)) < 0.5
        DR.blades("le_gr", m["le_blade"], P[n1 & (hi < 0.8)], r, 0.06, 0.13, (0.086, 0.160, 0.040), 2.3, gz).parent = e
        DR.blades("le_gr", m["le_blade"], P[~n1 & (hi < 0.8)], r, 0.06, 0.14, (0.112, 0.172, 0.054), 2.3, gz).parent = e
        DR.blades("le_gr", m["le_blade"], P[hi >= 0.8], r, 0.08, 0.20, (0.080, 0.150, 0.042), 2.4, gz).parent = e
        q = np.column_stack([r.uniform(-4.5, 6.5, 42000), r.uniform(-19.0, -AY - 0.32, 42000)])
        q = q[np.abs(q[:, 0] - GX) > 0.34 * r.random(len(q))]
        DR.blades("le_go", m["le_blade"], q[::2], r, 0.06, 0.13, (0.086, 0.160, 0.040), 2.3, gz).parent = e
        DR.blades("le_go", m["le_blade"], q[1::2], r, 0.06, 0.14, (0.112, 0.172, 0.054), 2.3, gz).parent = e
        # the wall, all round, and the piece that fills the gate
        h = Heap(5)
        _course(h, GW + 0.10, _len() - GW - 0.10, r, along, gz1)
        w = bpy.data.objects.new("le_wall", h.mesh("le_wall", m["le_stone"]))
        h2 = Heap(6)
        _course(h2, -GW - 0.12, GW + 0.12, r, along, gz1)
        q = self.plug = bpy.data.objects.new("le_plug", h2.mesh("le_plug", m["le_stone"]))
        for o in (w, q):
            bpy.context.scene.collection.objects.link(o)
            o.parent = e
        rows = []
        for s in np.linspace(GW + 0.15, _len() - GW - 0.15, 260):                                                # nothing shines through between the stones
            x, y, nx, ny = along(s)
            z = gz1(x, y)
            rows.append([(x + nx * a, y + ny * a, z + b) for a, b in ((0.07, -0.1), (0.05, 0.92), (-0.05, 0.92), (-0.07, -0.1))])
        D.loft("le_corew", rows, m["le_core"], e, cap=True)
        # the gate
        g = self.g = H.empty("le_gfr", e, (GX, -AY, gz1(GX, -AY)))
        for s in (-1, 1):
            bx("le_gpost", (s * (GW + 0.02), 0, 0.58), (0.17, 0.17, 1.36), m["le_post"], g, 0.014)
        self.leaf = gate_(m, g)
        self.leaf.location = (-GW + 0.05, 0.0, 0.0)
        self.gobs = [o for o in fam(g) if o.type != "EMPTY"]
        # a thorn that the wind has combed
        rd = random.Random(7)
        t = bpy.data.objects.new("le_thorn", E.thorn(rd, m["le_bark"], (0.9, -0.35)))
        bpy.context.scene.collection.objects.link(t)
        t.parent, t.location = e, TREE + V3((0, 0, gz1(TREE.x, TREE.y)))
        t.scale = (1.0,) * 3
        # what lies outside: more walls, hedges, the house
        L = []
        for i in range(-3, 4):
            for j in range(-2, 5):
                x0, y0 = i * 15.5, j * 23.0
                if i == 0 and j == 0:
                    continue
                L += [((x0 - 7.7, y0 - 11.5), (x0 + 7.7, y0 - 11.5)), ((x0 - 7.7, y0 - 11.5), (x0 - 7.7, y0 + 11.5))]
        Vv, Ff = [], []
        for (xa, ya), (xb, yb) in L:
            if inner((xa + xb) / 2, (ya + yb) / 2) > -2.0:
                continue
            nn = V3((yb - ya, xa - xb, 0)).normalized() * 0.20
            b0 = len(Vv)
            for k in range(13):
                x, y = xa + (xb - xa) * k / 12, ya + (yb - ya) * k / 12
                z, hh = gz1(x, y), 0.95 + 0.10 * S(3.3 * k + xa)
                Vv += [(x + nn.x, y + nn.y, z - 0.2), (x + nn.x * 0.8, y + nn.y * 0.8, z + hh), (x - nn.x * 0.8, y - nn.y * 0.8, z + hh), (x - nn.x, y - nn.y, z - 0.2)]
            Ff += [(b0 + 4 * k + a, b0 + 4 * k + a + 1, b0 + 4 * k + a + 5, b0 + 4 * k + a + 4) for k in range(12) for a in range(3)]
        E.solid("le_fw", Vv, Ff, m["dr_hroof"], e, False)
        sp = []
        for i in range(90):                                     # trees far off, only their shapes
            a = rd.uniform(0, 2 * PI)
            q_ = rd.uniform(48, 68)
            x, y = q_ * S(a), q_ * C(a) + 8
            for _ in range(3):
                sp.append((x + rd.uniform(-1.6, 1.6), y + rd.uniform(-1.6, 1.6), gz1(x, y) + rd.uniform(0.9, 3.2), rd.uniform(1.7, 3.0), 0, 0))
        D.merged("le_trees", MC_ball(0.5, m["le_far"]), sp).parent = e
        self.hz = gz1(HOUSE.x, HOUSE.y)
        DR.cottage(m, e, HOUSE.x, HOUSE.y, self.hz, 0.10, 1.0, (0, 1, 0))
        self.win = V3((HOUSE.x + 0.21, HOUSE.y - 2.10, self.hz + 1.45))
        self.lamp = BZ.lamp("le_wl", "POINT", (1.0, 0.60, 0.24), 0.0, 0.5)
        self.lamp.parent, self.lamp.location = e, self.win + V3((0, -1.2, 0))
        self.thorn = t
        self.obs = [o for o in fam(e) if o.type in ("MESH", "CURVE") and o not in self.gobs and o is not self.plug]
        self.v = None
        self.set()

    def set(self, on=False, gate=None, close=0.0, glow=1.0, tree=None):
        x, y = tree or (TREE.x, TREE.y)
        self.thorn.location = (x, y, gz1(x, y))
        if on != self.v:
            show(self.obs, on)
            self.v = on
        up = gate is not None and close < 0.999
        show(self.gobs, on and up)
        show([self.plug], on and (gate is None or close > 0.001))
        k = 0.0 if gate is None else 1 - close
        self.plug.location = (0, 0, -1.50 * k)
        self.g.location.z = gz1(GX, -AY) - 1.45 * (1 - k)
        self.leaf.rotation_euler = (0, 0, gate or 0.0)
        self.lamp.data.energy = 220.0 * glow if on else 0.0
        self.m["_win"].default_value = 7.0 * glow


def MC_ball(r, m):
    o = SA.BY_ball("le_tmp", r, m, None, 14, 10)
    me = o.data
    bpy.data.objects.remove(o)
    return me


class Quilt:
    """Fields to the end of the world, and in every one of them the same tree. pairs: a mesh of us, climbing (made later)."""

    def __init__(self, m, field):
        e = self.e = H.empty("le_quilt", None, (QX, 0, 0))
        px, py = 2 * AX + 0.36, 2 * AY + 0.36
        self.p = (px, py)
        w = bpy.data.objects["le_wall"].data
        pl = bpy.data.objects["le_plug"].data
        gr = [o.data for o in fam(field.e) if o.name.startswith("le_gr")][:1]
        th = bpy.data.objects["le_thorn"]
        n = 80
        X, Y = np.meshgrid(np.linspace(-px * 5.5, px * 5.5, n), np.linspace(-py * 3.5, py * 6.5, n), indexing="ij")
        SA.gridfast("le_qland", X, Y, 0 * X + 0.0, m["le_turf"], dict(pth=np.zeros_like(X, np.float32))).parent = e
        self.cells = [(i, j) for i in range(-5, 6) for j in range(-3, 7)]
        self.us = []
        for i, j in self.cells:
            for nm, me in (("le_qw", w), ("le_qw", pl), *([("le_qg", gr[0])] if abs(i) < 2 and -2 < j < 3 else [])):
                o = bpy.data.objects.new(nm, me)
                bpy.context.scene.collection.objects.link(o)
                o.parent, o.location = e, (i * px, j * py, 0)
            o = bpy.data.objects.new("le_qt", th.data)
            bpy.context.scene.collection.objects.link(o)
            o.parent, o.location = e, V3((i * px, j * py, 0)) + th.location
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = None
        self.set()

    def people(self, mesh, M):
        """The two of us, in every field at the same place."""
        px, py = self.p
        for i, j in self.cells:
            o = MC.put("le_us", mesh, Matrix.Identity(4), self.e)
            o.matrix_basis = tr((i * px, j * py, 0)) @ M
            self.us.append((o, i, j))
        self.obs += [o for o, _, _ in self.us]
        show([o for o, _, _ in self.us], bool(self.v))

    def move(self, f):
        for o, i, j in self.us:
            o.matrix_basis = tr((i * self.p[0], j * self.p[1], 0)) @ f(i, j)

    def set(self, on=False):
        if on != self.v:
            show(self.obs, on)
            self.v = on


# ---------------------------------------------------------------- one piece of grass
class Blades:
    """A tuft whose blades can turn. set(M, to, k, curl): they lean towards the direction to (own frame), k how much; curl: the tips close over what is in the middle."""

    def __init__(self, name, m, n, r, seed=1, h=(0.06, 0.13), w=0.0032, tone=(0.150, 0.215, 0.090), ring=0.0, seg=6, pts=None):
        rd = np.random.default_rng(seed)
        self.n, self.seg = n, seg
        a, q = rd.uniform(0, 2 * PI, n), r * (ring + (1 - ring) * np.sqrt(rd.random(n)))
        self.b = np.stack([q * np.cos(a), q * np.sin(a), 0 * a], 1) if pts is None else np.array(pts, float)
        self.h, self.w = rd.uniform(*h, n), w * rd.uniform(0.7, 1.3, n)
        az = rd.uniform(0, 2 * PI, n)
        self.own = np.stack([np.cos(az), np.sin(az)], 1) * rd.uniform(0.15, 0.75, n)[:, None]
        self.ph, self.late = rd.uniform(0, 6.28, n), rd.uniform(0, 1, n)
        s1 = seg + 1
        F = [(i * 2 * s1 + 2 * j, i * 2 * s1 + 2 * j + 1, i * 2 * s1 + 2 * j + 3, i * 2 * s1 + 2 * j + 2) for i in range(n) for j in range(seg)]
        c = np.array(tone) * rd.uniform(0.7, 1.25, (n, 1))
        u = np.repeat(np.linspace(0.45, 1.25, s1), 2)
        col = (c[:, None] * u[None, :, None]).reshape(-1, 3)
        me = GN.tonemesh(name, np.zeros((n * 2 * s1, 3)), F, np.clip(col, 0, 1), m)
        self.o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(self.o)
        self.set()

    def set(self, M=None, to=(0.0, 0.0), k=0.0, curl=0.0, t=0.0, grow=1.0):
        if M is None:
            self.o.matrix_world = FAR
            return
        u = np.linspace(0, 1, self.seg + 1)
        kk = np.clip(k * 1.35 - 0.35 * self.late, 0, 1)[:, None]
        d = self.own * (1 - kk) + np.array(to)[None, :2] * kk
        d = d + 0.05 * np.stack([np.sin(1.7 * t + self.ph), np.cos(1.3 * t + self.ph)], 1)
        inw = -self.b[:, :2] / (np.linalg.norm(self.b[:, :2], axis=1)[:, None] + 1e-6)
        cu = np.clip(curl * 1.3 - 0.3 * self.late, 0, 1)[:, None]
        d = d * (1 - cu) + inw * cu
        ln = np.linalg.norm(d, axis=1)
        dd = d / (ln[:, None] + 1e-6)
        th = np.clip(ln, 0, 1.1)[:, None] * u[None] * (1.05 + 1.25 * cu)                                       # how far it has bent, along the blade
        ds = 1.0 / self.seg
        x = np.concatenate([np.zeros((self.n, 1)), np.cumsum(np.sin(th[:, 1:]), 1) * ds], 1)
        z = np.concatenate([np.zeros((self.n, 1)), np.cumsum(np.cos(th[:, 1:]), 1) * ds], 1)
        L = (self.h * grow)[:, None]
        X = self.b[:, None, :] + np.stack([x * L * dd[:, :1], x * L * dd[:, 1:2], z * L], 2)
        sd = np.stack([-dd[:, 1], dd[:, 0], 0 * ln], 1)[:, None, :]
        w = (self.w[:, None] * (1 - 0.88 * u[None] ** 2.2))[:, :, None] * min(1.0, 0.3 + grow)
        P = np.stack([X - sd * w, X + sd * w], 2).reshape(-1, 3)
        self.o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.o.data.update()
        self.o.matrix_world = M


class Patch:
    """A square metre and a half of our field, very near."""

    def __init__(self, m):
        e = self.e = H.empty("le_patch", None, (SX, 0, 0))
        r = np.random.default_rng(4)
        X, Y = np.meshgrid(np.linspace(-2.4, 2.4, 60), np.linspace(-2.4, 3.4, 70), indexing="ij")
        f = lambda x, y: 0.010 * np.sin(5 * np.asarray(x) + 1) * np.sin(4 * np.asarray(y))                       # noqa: E731
        SA.gridfast("le_pland", X, Y, f(X, Y), m["le_turf"], dict(pth=np.zeros_like(X, np.float32))).parent = e
        n = 30000
        P = np.column_stack([r.normal(0, 0.62, n), r.normal(0.15, 0.80, n)])
        P = P[np.hypot(P[:, 0], P[:, 1]) > 0.105]
        DR.blades("le_pg", m["le_blade"], P[::2], r, 0.045, 0.105, (0.066, 0.128, 0.032), 1.15, f).parent = e
        DR.blades("le_pg", m["le_blade"], P[1::2], r, 0.040, 0.095, (0.086, 0.140, 0.042), 1.15, f).parent = e
        self.sod = Blades("le_sod", m["le_blade"], 520, 0.130, 3, (0.075, 0.150), 0.0040, (0.420, 0.480, 0.330))
        self.ring = Blades("le_sodr", m["le_blade"], 190, 0.165, 8, (0.140, 0.240), 0.0036, (0.420, 0.480, 0.330), 0.80)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = None
        self.set()

    def set(self, on=False, to=(0, 0), k=0.0, curl=0.0, t=0.0, press=0.0, grow=0.25):
        if on != self.v:
            show(self.obs, on)
            self.v = on
        if on:
            self.sod.set(tr((SX, 0, -0.006)) @ Matrix.Diagonal((1 + 0.3 * press, 1 + 0.3 * press, 1 - 0.80 * press, 1)), to, k, 0.0, t)
            self.ring.set(tr((SX, 0, -0.006)), to, k * (1 - curl), curl, t, grow)
        else:
            self.sod.set(), self.ring.set()


# ---------------------------------------------------------------- shoes
def _outline(a, s, w, l0, l1, wide=1.0):
    """The sole of a foot seen from above; a = 0 is the heel's middle, the toe to -Y; s: +1 if the inner side is at +X."""
    y = (l1 - l0) / 2 * C(a) + (l1 + l0) / 2
    u = (l1 - y) / (l1 - l0)                                    # 0 heel, 1 toe
    b = float(np.interp(u, (0, 0.10, 0.30, 0.50, 0.70, 0.86, 1.0), (0.80, 0.84, 0.78, 0.80, 1.02, 1.00, 0.85)))
    x = w * wide * b * math.copysign(abs(S(a)) ** (0.62 if C(a) < 0 else 0.78), S(a))
    x += s * (0.019 * ease(u, 0.40, 1.0) - 0.006 * math.exp(-((u - 0.42) / 0.16) ** 2) * (1 if x * s < 0 else -0.6))
    return x, y


def _tread(s, ys, d, h):
    """Bars across a sole, none wider than the sole is there."""
    P = np.array([_outline(a, s, 0.0445, -0.198, 0.078) for a in np.linspace(0, 2 * PI, 400)])
    out = []
    for y in ys:
        q = P[np.abs(P[:, 1] - y) < 0.0035][:, 0]
        a, b = q.min() + 0.007, q.max() - 0.007
        out.append((tr(((a + b) / 2, y, 0.0)), (b - a, d, h)))
    return out


class Shoe:
    """A shoe for a foot whose ankle stands at x 0: toe to -Y, sole at z 0, about 27 cm (figures of size 1). s = +1: the inner side is at +X (it belongs on the own right foot). kind lace | strap."""

    def __init__(self, m, name, s, kind="lace"):
        e = self.e = H.empty(name)
        up, so = (m["le_shoe"], m["le_sole"]) if kind == "lace" else (m["le_new"], m["le_newsole"])
        N = 56
        an = np.linspace(0, 2 * PI, N, endpoint=False)
        L0, L1 = -0.198, 0.078
        rows = []
        for z, w in ((0.0, 0.0), (0.0, 0.0445), (0.004, 0.0480), (0.018, 0.0490), (0.022, 0.0480)):
            rows.append([(*(_outline(a, s, max(w, 1e-4), L0 if w else -0.06, L1 if w else -0.059)), z) for a in an])
        o = D.loft(name + "_so", rows, so, e, cap=False)
        rows = []
        low = kind == "strap"
        tab = ((0.018, 0.0455, -0.192, 0.075), (0.036, 0.0465, -0.193, 0.077), (0.052, 0.0445, -0.187, 0.077), (0.063, 0.0410, -0.170, 0.076), (0.071, 0.0385, -0.140, 0.075), (0.081, 0.0375, -0.106, 0.073), (0.092, 0.0370, -0.074, 0.072), (0.108, 0.0375, -0.054, 0.072), (0.122, 0.0390, -0.047, 0.073), (0.124, 0.0365, -0.043, 0.069), (0.108, 0.0335, -0.048, 0.066), (0.060, 0.032, -0.060, 0.064))
        if low:
            tab = ((0.018, 0.0455, -0.192, 0.075), (0.036, 0.0465, -0.193, 0.077), (0.050, 0.0435, -0.185, 0.076), (0.059, 0.0395, -0.164, 0.075), (0.065, 0.0380, -0.130, 0.073), (0.066, 0.0370, -0.108, 0.071), (0.060, 0.0345, -0.102, 0.067), (0.034, 0.033, -0.100, 0.065))
        for z, w, l0, l1 in tab:
            rows.append([(*_outline(a, s, w, l0, l1), z + (0.016 * max(0.0, C(a)) ** 2 if low and z > 0.05 else 0.0)) for a in an])
        D.loft(name + "_up", rows, up, e, cap=False)
        D.loft(name + "_in", [[(*_outline(a, s, w, -0.112 if low else -0.06, 0.066), 0.030) for a in an] for w in (1e-4, 0.034)], m["le_in"], e, cap=False)
        if kind == "lace":
            for i, (y, z) in enumerate(((-0.124, 0.078), (-0.104, 0.086), (-0.086, 0.096), (-0.071, 0.108))):
                E.tubes(name + "_la", [[(0.026 * u, y + 0.004 * (i % 2) * (u + 1), z - 0.013 * u * u) for u in np.linspace(-1, 1, 9)]], 0.0030, m["le_lace"], e, 8)
            for q in (-1, 1):
                E.tubes(name + "_la", [[(q * (0.004 + 0.022 * S(PI * u)), -0.074 - 0.026 * u + 0.030 * u * u, 0.114 + 0.012 * S(PI * u) - 0.020 * u) for u in np.linspace(0, 1, 14)], [(q * 0.004, -0.074, 0.114), (q * 0.016, -0.094, 0.102), (q * 0.030, -0.106, 0.080)]], 0.0026, m["le_lace"], e, 8)
            BZ.boxes(name + "_tr", _tread(s, [0.060 - 0.029 * k for k in range(9)], 0.012, 0.007), so, e)
        else:
            P = [(0.0400 * C(q), -0.040 + 0.004 * S(2 * q), 0.058 + 0.036 * S(q)) for q in np.linspace(0, PI, 24)]
            rows = [[(x + 0.0022 * a_ * (x / 0.04), y + 0.0075 * b_, z + 0.0022 * a_) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, y, z in P]
            D.loft(name + "_st", rows, up, e, cap=True)
            SA.BY_ring(name + "_bu", 0.0085, 0.0018, m["le_buck"], e, 24, 8).matrix_local = tr((-s * 0.034, -0.040, 0.078)) @ rot(-s * 1.0, 4, "Y") @ rot(G2, 4, "X")
            BZ.boxes(name + "_tr", _tread(s, [0.052 - 0.019 * k for k in range(12)], 0.004, 0.003), so, e)
        self.obs = [q for q in fam(e) if q.type != "EMPTY"]
        self.s = s
        del o

    def on(self, leg, i, k=1.0):
        """On the foot at the end of a leg (i 0: the own right one)."""
        self.e.parent, self.e.matrix_parent_inverse = leg, Matrix.Identity(4)
        self.e.matrix_basis = tr(((-1, 1)[i] * 0.090, 0.0, -0.70)) @ Matrix.Scale(k, 4)

    def set(self, M=None):
        self.e.parent = None
        self.e.matrix_world = FAR if M is None else M


def sticker(m, sh):
    """The price is still on the sole."""
    e = H.empty("le_stk", sh.e, (0.004 * sh.s, -0.125, -0.0032))
    e.rotation_euler = (PI, 0, 0.25)
    K.disc("le_stk1", 0.0185, m["le_tag"], e, 0.0, 0.0006, 40)
    q = K.text("le_stk2", "NEW", 0.0125, m["le_ink"], (0, 0, 0.0008), (0, 0, 0), e, 0.0002)
    sh.obs += [o for o in fam(e) if o.type != "EMPTY"]
    del q


# ---------------------------------------------------------------- the two of us
JUMP = SK.JUMP
SMOCK = ((1.296, 0.062, 0.056), (1.284, 0.096, 0.080), (1.256, 0.130, 0.100), (1.205, 0.152, 0.116), (1.120, 0.160, 0.130), (1.000, 0.172, 0.146), (0.880, 0.190, 0.168), (0.780, 0.206, 0.186), (0.690, 0.216, 0.196))


def _trim(p, m):
    """No trainers: what is on the foot comes later. Socks instead."""
    p.sock = []
    for i, lg in enumerate(p.g.legs):
        for o in list(fam(lg)):
            if o.name.startswith(("h_snk", "h_snksole")):
                bpy.data.objects.remove(o)
        s = (1, -1)[i]
        an = np.linspace(0, 2 * PI, 40, endpoint=False)
        rows = []
        for z, w, l0, l1 in ((0.0, 0.0, -0.06, -0.059), (0.0, 0.028, -0.165, 0.055), (0.012, 0.035, -0.178, 0.062), (0.030, 0.034, -0.172, 0.062), (0.046, 0.030, -0.140, 0.058), (0.062, 0.029, -0.090, 0.055), (0.080, 0.030, -0.052, 0.054), (0.150, 0.031, -0.036, 0.050), (0.210, 0.032, -0.034, 0.050)):
            rows.append([(*_outline(a, s, max(w, 1e-4), l0, l1), z) for a in an])
        o = D.loft(p.nm + "_sock", rows, m["le_sock"], lg, cap=False)
        o.location = ((-1, 1)[i] * 0.090, 0, -0.70)
        p.sock.append(o)


def me_(m, name="lad", k=0.86):
    """Me: nine, black curls, a jumper somebody knitted, muddy shoes."""
    p = SKID(m, name, k, "2", "bz_hair2", "boy", True, "le_knit", "le_jean", False)
    VI._dress(p, m, "le_knit", JUMP, "le_knitd", 0.0, 0.0, 0.94)
    lathe(name + "_nb", [(0.058, 1.294), (0.070, 1.300), (0.073, 1.318), (0.066, 1.332), (0.058, 1.328)], m["le_knitd"], p.g.root, (0, 0.002, 0), 48, False)
    lathe(name + "_hem", [(0.166, 0.735), (0.176, 0.740), (0.180, 0.765), (0.176, 0.792), (0.168, 0.795)], m["le_knitd"], p.g.root, (0, 0, 0), 60, False).scale = (1.0, 0.83, 1.0)
    import ginkgo as GK
    GK.cuffs(p, m, "le_knitd")
    _trim(p, m)
    SK.benchlegs(p, m, "le_jean")
    p.shoe = [Shoe(m, f"{name}_sh{i}", (1, -1)[i]) for i in range(2)]
    p.wear = lambda how="right": _wear(p, how)
    p.wear()
    return p


def SKID(m, name, k, skin, hair, style, curls, cloth, jean, puffs):
    real = VI.VA.Head
    VI.VA.Head = lambda nm, mm, par, hr, st, iris, cu: real(nm, mm, par, hr, style, iris, curls)
    try:
        return VI._kid(m, name, k, "bz_sk" + skin, "bz_hd" + skin, "bz_nl" + skin, "bz_iris", hair, cloth, "le_shoe", jean, puffs)
    finally:
        VI.VA.Head = real


def _wear(p, how):
    """right | swapped | none | a tuple of the two feet (which shoe, None = only a sock)."""
    f = dict(right=(0, 1), swapped=(1, 0), none=(None, None)).get(how, how)
    p.worn = f
    for i, w in enumerate(f):
        if w is not None:
            p.shoe[w].on(p.g.legs[i], i)
            if w != i:                                          # on the wrong foot: the toes look outwards
                p.shoe[w].e.matrix_basis = p.shoe[w].e.matrix_basis @ rot((-1, 1)[i] * 0.26, 4, "Z")
    for w in (0, 1):
        if w not in f:
            p.shoe[w].set()
    for i in (0, 1):
        show([p.sock[i]], f[i] is None)


def sis_(m, name="wee", k=0.60):
    """My sister: three, two puffs, a yellow coat, and shoes as red as a gate."""
    p = SKID(m, name, k, "2", "bz_hair2", "boy", True, "le_yel", "le_tight", True)
    VI._dress(p, m, "le_yel", SMOCK, "le_yeld", 0.0, 0.0, 1.02)
    lathe(name + "_nb", [(0.060, 1.290), (0.082, 1.292), (0.092, 1.304), (0.078, 1.322), (0.064, 1.324)], m["le_yeld"], p.g.root, (0, 0.002, 0), 48, False)
    for i in range(3):
        SA.BY_ball(name + "_bt", 0.0125, m["le_newsole"], p.g.root, 18, 14).location = (0, -0.152 - 0.012 * i, 1.190 - 0.130 * i)
    import ginkgo as GK
    GK.cuffs(p, m, "le_yeld")
    _trim(p, m)
    for q in p.sock:
        q.data.materials.clear(), q.data.materials.append(m["le_tight"])
    SK.benchlegs(p, m, "le_tight")
    p.shoe = [Shoe(m, f"{name}_sh{i}", (1, -1)[i], "strap") for i in range(2)]
    for q in p.shoe:
        sticker(m, q)
    p.wear = lambda how="right": _wear(p, how)
    p.wear()
    # the legs she has when she is carried: they go round me. Built in MY frame (figure of size 1)
    r = p.ride = H.empty(name + "_ride")
    p.knee, p.thigh = [], {-1: [], 1: []}
    for i, s, sd in ((0, -1, -1), (1, 1, -1), (0, -1, 1), (1, 1, 1)):
        P = [V3((sd * 0.165 + s * 0.050, 0.250, 1.130)), V3((sd * 0.165 + s * 0.055, 0.235, 1.020)), V3((s * (0.225 if s == sd else 0.105), 0.190, 0.965)), V3((s * 0.250, 0.075, 0.935)), V3((s * 0.246, -0.085, 0.905)), V3((s * 0.246, -0.118, 0.880))]
        rows = []
        c = D.bez(P, 30)
        for j, q in enumerate(c):
            d = (c[min(j + 1, 30)] - c[max(j - 1, 0)]).normalized()
            n1 = d.cross(V3((0, 0, 1))).normalized()
            n2 = d.cross(n1)
            w = float(np.interp(j / 30, (0, 0.5, 1), (0.062, 0.054, 0.043)))
            rows.append([tuple(q + n1 * C(a) * w + n2 * S(a) * w) for a in np.linspace(0, 2 * PI, 30, endpoint=False)])
        p.thigh[sd].append(D.loft(name + "_th", rows, m["le_tight"], r))
        if sd > 0:
            continue
        kn = H.empty(name + "_kne", r, (s * 0.246, -0.108, 0.892))
        rows = [[(w * C(a), y + w * S(a), z) for a in np.linspace(0, 2 * PI, 30, endpoint=False)] for z, w, y in ((0.030, 0.020, 0.002), (0.022, 0.036, 0.0), (0.0, 0.045, 0.0), (-0.060, 0.041, 0.006), (-0.120, 0.036, 0.010), (-0.185, 0.028, 0.012), (-0.215, 0.026, 0.012))]
        D.loft(name + "_shn", rows, m["le_tight"], kn)
        ft = H.empty(name + "_fot", kn, (0, 0.004, -0.262))
        ft.rotation_euler.x = 0.30
        p.knee.append((kn, ft))
    p.robs = [o for o in fam(r) if o.type != "EMPTY"]
    p.kk = k
    return p


class Pair:
    """The two of us, she on my back. set(x, y, turn, z, ...): everything about me as in stand(); about her: face_, yaw, nod, tilt, point (a world direction or None), hold (her other hand: 'neck' | 'ears')."""

    def __init__(self, me, sis):
        self.me, self.sis = me, sis
        self.on = False

    def set(self, x, y, turn=0.0, z=0.0, step=None, lean=0.10, nod=0.0, head=0.0, tilt=0.0, face=None, hands=None, face_=None, yaw=0.0, nod_=0.0, tilt_=0.0, point=None, hold="neck", sway=0.0, side=1, kick=(0.0, 0.0), ph=None):
        me, si = self.me, self.sis
        k = me.k
        R = rot(turn, 3, "Z") @ rot(lean, 3, "X")
        M0 = tr((x, y, z)) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(k, 4)
        own = lambda p, f, n: B.grip(M0 @ V3(p), R @ V3(f), R @ V3(n))                                          # noqa: E731
        if hands is None:
            hands = tuple(own((s * 0.232, -0.100, 0.812), (-s * 0.62, -0.72, 0.30), (-s * 0.25, 0.18, 0.95)) for s in (-1, 1))
            for h in me.g.hands:
                h.sign("hang")
        M = me.stand(x, y, turn, z=z, lean=lean, step=step, nod=nod, head=head, tilt=tilt + 0.10 * side, hands=hands, hint=(0.80, 0.62, -0.20), face=face)
        # she sits as high as she can
        off = V3((side * 0.165, 0.222, 0.0))
        lz = lean * 0.6 + 0.10
        hip = M @ V3((off.x, off.y, 1.075 + 0.010 * sway))
        ks = si.kk
        root = hip - (rot(turn, 3, "Z") @ rot(lz, 3, "X")) @ V3((0, 0, 0.72 * ks))
        Rs = rot(turn, 3, "Z") @ rot(lz, 3, "X")
        sh = [root + Rs @ (V3((s * 0.146, 0.004, si.g.zs - 0.034)) * ks) for s in (-1, 1)]
        hs = []
        for i, s in enumerate((-1, 1)):
            q = si.g.hands[i]
            if point is not None and i == ((1 if side > 0 else 0) if ph is None else ph):
                d = V3(point).normalized()
                n = V3((0, 0, -1)) - d * d.dot(V3((0, 0, -1)))
                hs.append(B.grip(sh[i] + d * (0.150 * 1.0 + 0.085), d, n)), q.sign("point")
            elif hold == "ears":
                c = M @ V3((s * 0.100, 0.012, 1.432))
                hs.append(B.grip(c + R @ V3((s * 0.012, 0.050, -0.010)), R @ V3((-s * 0.05, -0.70, 0.55)), R @ V3((-s, 0.0, 0.05)))), q.sign("hang")
            else:
                hs.append(B.grip(M @ V3((s * 0.105 + off.x * 0.3, -0.060, 1.300)), R @ V3((-s * 0.55, -0.62, -0.50)), R @ V3((-s * 0.10, 0.70, -0.72)))), q.sign("hang")
        mi = Rs.inverted()
        pol = []
        for i, s in enumerate((-1, 1)):
            pol.append((0.80, 0.35, -0.55))
        si.stand(root.x, root.y, turn, z=root.z, lean=lz, nod=nod_, head=yaw, tilt=tilt_, hands=tuple(hs), hint=pol[0], face=face_)
        del mi
        si.g.head.scale = (1.13,) * 3
        for lg in si.g.legs:                                    # her standing legs are not needed
            show([o for o in fam(lg) if o.type != "EMPTY"], False)
        si.ride.matrix_world = M
        show(si.robs, True), show(si.thigh[1 if side < 0 else -1], False)
        for i, (kn, ft) in enumerate(si.knee):
            kn.rotation_euler.x = 0.10 + 0.16 * sway * (1, -1)[i] - lean * 0.5 - kick[i]
            q = si.shoe[i]
            q.e.parent, q.e.matrix_parent_inverse = ft, Matrix.Identity(4)
            q.e.matrix_basis = tr((0, 0.0, 0.0)) @ Matrix.Scale(ks / k * 1.06, 4)
            show(q.obs, True)
        self.on = True
        bpy.context.view_layer.update()
        return M

    def alone(self):
        """She is somewhere else: gives her own legs back."""
        si = self.sis
        show(si.robs, False)
        si.ride.matrix_world = FAR
        for lg in si.g.legs:
            show([o for o in fam(lg) if o.type != "EMPTY"], True)
        si.wear()
        show([o for q in si.shoe for o in q.obs], True)
        self.on = False


# ---------------------------------------------------------------- the deep path
def _way(y):
    return 0.34 * np.sin(0.75 * np.asarray(y, float) + 0.4)


class Rut:
    """A path so deep that I must have walked it for years. It runs along Y; its floor is at -DEEP; one print waits at (px, 0)."""
    DEEP = 0.62

    def __init__(self, m):
        e = self.e = H.empty("le_rut", None, (PX, 0, 0))
        r = np.random.default_rng(8)

        def f(x, y):
            x, y = np.asarray(x, float), np.asarray(y, float)
            d = np.abs(x - _way(y)) + 0.030 * np.sin(5 * y + 2 * x) + 0.016 * np.sin(13 * y)
            k = np.clip((d - 0.20) / 0.17, 0, 1)
            k = k * k * (3 - 2 * k)
            return -self.DEEP * (1 - k) + 0.05 * np.exp(-((d - 0.52) / 0.16) ** 2) + 0.03 * np.sin(1.1 * x + 0.6 * y) * k
        self.f = f
        gx = np.concatenate([np.linspace(-6, -1.0, 22), np.linspace(-0.96, -0.29, 40), np.linspace(-0.28, 0.28, 113), np.linspace(0.29, 0.96, 40), np.linspace(1.0, 6, 22)])
        gy = np.concatenate([np.linspace(-3.2, -1.32, 60), np.linspace(-1.30, 0.70, 380), np.linspace(0.73, 9.5, 280)])
        X, Y = np.meshgrid(gx, gy, indexing="ij")
        X = X + _way(Y)
        Z = f(X, Y)
        pr = 0 * Z
        self.steps = []
        y, i = -2.9, 0
        while y < 9.4:                                          # one print after the other, always the same shoe
            s = (1, -1)[i % 2]
            cx = float(_way(y)) - s * 0.085
            self.steps.append((cx, y, s))
            a = np.arctan2(X - cx, (Y - y) + 0.05)
            del a
            u, v = X - cx, Y - y
            inn = np.clip(1.15 - np.hypot(u / 0.046, (v + 0.052) / 0.120) ** 3, 0, 1)
            bar = 0.5 + 0.5 * np.tanh(3 * np.sin(v * 2 * PI / 0.029))
            Z = Z - inn * (0.018 + 0.008 * bar)
            pr = np.maximum(pr, inn * (0.45 + 0.55 * bar))
            Z = Z + 0.006 * np.exp(-((np.hypot(u / 0.055, (v + 0.052) / 0.132) - 1.05) / 0.10) ** 2)
            y, i = y + 0.262, i + 1
        dd = np.abs(X - _way(Y))
        o = SA.gridfast("le_rutg", X, Y, Z, _blend(m), dict(ea=np.clip((0.44 - dd) / 0.10, 0, 1).astype(np.float32), pr=np.clip(pr, 0, 1).astype(np.float32)))
        o.parent = e
        self.Z = (X, Y, Z)
        P = np.column_stack([r.uniform(-4.5, 4.5, 90000), r.uniform(-3.2, 9.4, 90000)])
        q = np.abs(P[:, 0] - _way(P[:, 1]))
        P = P[(q > 0.36) & (r.random(len(P)) < np.clip(1.15 - q / 4.2, 0.12, 1))]
        q = np.abs(P[:, 0] - _way(P[:, 1]))
        DR.blades("le_rg", m["le_blade"], P[q >= 0.52], r, 0.05, 0.12, (0.074, 0.138, 0.036), 1.6, f).parent = e
        DR.blades("le_rg", m["le_blade"], P[q < 0.52], r, 0.10, 0.22, (0.086, 0.144, 0.042), 1.6, f).parent = e
        # roots that hang out of the sides
        rd, L = random.Random(3), []
        for i in range(60):
            y, s = rd.uniform(-2.8, 9), rd.choice((-1, 1))
            x = float(_way(y)) + s * 0.33
            z = -rd.uniform(0.08, 0.30)
            L.append([(x - s * 0.10 * u + 0.02 * S(7 * u + i), y + 0.05 * S(3 * u + 2 * i) * u, z - rd.uniform(0.10, 0.16) * u ** 1.6) for u in np.linspace(0, 1, 9)])
        E.tubes("le_root", L, 0.0032, m["le_sock"] if False else m["le_earth"], e, 6)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = None
        self.set()

    def set(self, on=False):
        if on != self.v:
            show(self.obs, on)
            self.v = on


def _blend(m):
    """Turf where the attribute ea is 0, trodden earth where it is 1."""
    q = m.get("le_blend")
    if q:
        return q
    q = D.mat("le_blend", (0.092, 0.058, 0.040), 0.9, (0.050, 0.030, 0.021), 12, 0.7)
    nt = q.node_tree
    b = nt.nodes["Principled BSDF"]
    old = b.inputs["Base Color"].links[0].from_socket
    at, n1, rp, mx = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB"), nt.nodes.new("ShaderNodeMixRGB")
    at.attribute_name = "ea"
    n1.inputs["Scale"].default_value = 5.0
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.34, (0.026, 0.062, 0.013, 1), 0.68, (0.085, 0.145, 0.030, 1)
    L = nt.links.new
    L(n1.outputs[0], rp.inputs[0]), L(at.outputs["Fac"], mx.inputs[0]), L(rp.outputs[0], mx.inputs[1]), L(old, mx.inputs[2])
    a2, m2, mu = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMixRGB"), nt.nodes.new("ShaderNodeMath")       # where a shoe has been it is darker and wet
    a2.attribute_name, m2.inputs[2].default_value, mu.operation, mu.inputs[1].default_value = "pr", (0.012, 0.007, 0.006, 1), "MULTIPLY", 0.80
    L(a2.outputs["Fac"], mu.inputs[0]), L(mu.outputs[0], m2.inputs[0]), L(mx.outputs[0], m2.inputs[1]), L(m2.outputs[0], b.inputs["Base Color"])
    BI.air(q, 0.0085, 0.8)
    m["le_blend"] = q
    return q


# ---------------------------------------------------------------- the kitchen
RX, RY, RH = 1.95, 2.15, 2.45                                   # half the room, its height
DOOR = (0.55, 0.92, 2.02)                                       # in the wall y = -RY: its middle, width, height
TBL = V3((-0.10, 0.25, 0.70))


class Kitchen:
    """One door (towards -Y), one window (towards +Y), a stove (towards +X), a table, a lamp. set(on, door): door None = there is only wall."""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("le_kit", None, (KX, 0, 0))
        w, pn, ok = m["le_kwall"], m["le_kpan"], m["le_oak"]
        bx("ki_f", (0, 0, -0.03), (2 * RX + 0.2, 2 * RY + 0.2, 0.06), m["le_kfl"], e, 0.0), bx("ki_c", (0, 0, RH + 0.04), (2 * RX + 0.3, 2 * RY + 0.3, 0.08), m["le_kceil"], e, 0.0)
        for y in (-1.35, 0.0, 1.35):
            bx("ki_bm", (0, y, RH - 0.06), (2 * RX, 0.13, 0.13), ok, e, 0.010)
        wx, wz0, wz1, ww = 0.0, 1.02, 1.86, 0.50                # the window
        dx, dw, dh = DOOR
        for c, s in (((-(RX + wx + ww) / 2 + wx, RY + 0.05, RH / 2), (RX - ww + 0.0, 0.10, RH)), (((RX + ww) / 2, RY + 0.05, RH / 2), (RX - ww, 0.10, RH)), ((0, RY + 0.05, wz0 / 2), (2 * ww, 0.10, wz0)), ((0, RY + 0.05, (wz1 + RH) / 2), (2 * ww, 0.10, RH - wz1)),
                     ((-RX - 0.05, 0, RH / 2), (0.10, 2 * RY + 0.2, RH)), ((RX + 0.05, 0, RH / 2), (0.10, 2 * RY + 0.2, RH)),
                     (((-RX + dx - dw / 2) / 2, -RY - 0.05, RH / 2), (RX + dx - dw / 2, 0.10, RH)), (((RX + dx + dw / 2) / 2, -RY - 0.05, RH / 2), (RX - dx - dw / 2, 0.10, RH)), ((dx, -RY - 0.05, (dh + RH) / 2), (dw, 0.10, RH - dh))):
            bx("ki_w", c, s, w, e, 0.0)
        # panelling, waist high, with a rail
        def pans(name, axis, at, a, b, side, L):
            n_ = max(1, round((b - a) / 0.145))
            st = (b - a) / n_
            for i in range(n_):
                c = a + st * (i + 0.5)
                L.append(bx(name, (c, at + side * 0.011, 0.45) if axis == "x" else (at + side * 0.011, c, 0.45), (st - 0.006, 0.022, 0.90) if axis == "x" else (0.022, st - 0.006, 0.90), pn, e, 0.004))
            c = (a + b) / 2
            L.append(bx(name, (c, at + side * 0.018, 0.918) if axis == "x" else (at + side * 0.018, c, 0.918), (b - a, 0.040, 0.036) if axis == "x" else (0.040, b - a, 0.036), pn, e, 0.006))
        L = []
        pans("ki_p", "x", RY, -RX, RX, -1, L), pans("ki_p", "y", -RX, -RY, RY, 1, L), pans("ki_p", "y", RX, -RY, RY, -1, L)
        pans("ki_p", "x", -RY, -RX, dx - dw / 2 - 0.05, 1, L), pans("ki_p", "x", -RY, dx + dw / 2 + 0.05, RX, 1, L)
        # the window
        bx("ki_n", (0, RY + 0.12, 1.45), (1.2, 0.01, 1.0), m["le_night"], e, 0.0)
        for x in (-ww + 0.02, 0, ww - 0.02):
            bx("ki_wf", (x, RY + 0.05, (wz0 + wz1) / 2), (0.040, 0.050, wz1 - wz0), ok, e, 0.004)
        for z in (wz0 + 0.02, (wz0 + wz1) / 2, wz1 - 0.02):
            bx("ki_wf", (0, RY + 0.05, z), (2 * ww, 0.050, 0.040), ok, e, 0.004)
        bx("ki_ws", (0, RY - 0.03, wz0 - 0.015), (2 * ww + 0.16, 0.16, 0.030), ok, e, 0.006)
        import belle as BL
        for a, b in ((-0.78, -0.42), (0.42, 0.78)):
            BL.curtain("ki_cu", a, b, RY - 0.05, 0.96, 1.98, m["le_curt"], e)
        # the stove, a pot on it, a pipe
        sx, sy = RX - 0.36, 0.55
        bx("ki_s", (sx, sy, 0.45), (0.62, 0.86, 0.74), m["le_blue"], e, 0.030), bx("ki_st", (sx - 0.01, sy, 0.845), (0.68, 0.92, 0.050), m["le_iron"], e, 0.012)
        for a in (-1, 1):
            for b in (-1, 1):
                bx("ki_sl", (sx + a * 0.25, sy + b * 0.36, 0.04), (0.05, 0.05, 0.08), m["le_iron"], e, 0.008)
        bx("ki_sd", (sx - 0.316, sy + 0.20, 0.52), (0.016, 0.34, 0.36), m["le_enam"], e, 0.012), bx("ki_sf", (sx - 0.314, sy - 0.22, 0.58), (0.012, 0.26, 0.11), m["le_fire"], e, 0.004)
        for i in range(4):
            bx("ki_sg", (sx - 0.324, sy - 0.31 + 0.06 * i, 0.58), (0.010, 0.012, 0.13), m["le_iron"], e, 0.002)
        bx("ki_sh", (sx - 0.345, sy, 0.80), (0.018, 0.80, 0.018), m["le_buck"], e, 0.006)
        lathe("ki_pp", [(0.062, 0.86), (0.062, RH)], m["le_iron"], e, (sx + 0.20, sy + 0.30, 0), 30, False)
        self.pot = V3((sx - 0.06, sy - 0.16, 0.870))
        lathe("ki_po", [(0.0001, 0.004), (0.130, 0.004), (0.146, 0.020), (0.148, 0.190), (0.156, 0.196), (0.156, 0.202), (0.142, 0.202), (0.140, 0.024), (0.0001, 0.014)], m["le_enam"], e, self.pot, 60)
        lathe("ki_so", [(0.0001, 0.158), (0.1405, 0.158)], m["le_soup"], e, self.pot, 48, False)
        for a in (-1, 1):
            E.tubes("ki_ph", [[tuple(self.pot + V3((0.030 * a_, a * (0.148 + 0.026 * (1 - a_ * a_)), 0.150))) for a_ in np.linspace(-1, 1, 9)]], 0.0065, m["le_enam"], e, 10)
        # the table, two bowls, two stools; a lamp over it
        x, y, h = TBL
        bx("ki_tt", (x, y, h - 0.02), (1.20, 0.74, 0.040), ok, e, 0.008)
        for a in (-1, 1):
            for b in (-1, 1):
                bx("ki_tl", (x + a * 0.52, y + b * 0.29, (h - 0.04) / 2), (0.060, 0.060, h - 0.04), ok, e, 0.008)
        for bx_ in (-0.28, 0.28):
            lathe("ki_bo", [(0.0001, 0.006), (0.040, 0.006), (0.060, 0.020), (0.084, 0.052), (0.088, 0.054), (0.090, 0.050), (0.066, 0.014), (0.044, 0.0), (0.0001, 0.0)], m["le_blue"], e, (x + bx_, y - 0.18, h), 56)
            lathe("ki_bs", [(0.0001, 0.040), (0.0755, 0.040)], m["le_soup"], e, (x + bx_, y - 0.18, h), 40, False)
        BZL.loaf(dict(m, bz_loaf1=m["le_soup"]) if False else m, 1, e, (x, y + 0.12, h), 0.3, 0.8)
        self.shd = V3((x, y, 1.72))
        lathe("ki_ls", [(0.050, 0.175), (0.075, 0.170), (0.215, 0.020), (0.222, 0.0), (0.212, 0.004), (0.072, 0.160), (0.050, 0.166)], m["le_shade"], e, self.shd, 60, False)
        E.tubes("ki_lc", [[tuple(self.shd + V3((0, 0, 0.17))), (x, y, RH)]], 0.004, m["le_iron"], e, 8)
        o = SA.BY_ball("ki_lb", 0.036, m["le_shade"], e, 20, 14)
        o.location = self.shd + V3((0, 0, 0.070))
        o.visible_shadow = False
        self.lamp = BZ.lamp("ki_l", "POINT", (1.0, 0.66, 0.34), 0.0, 0.07)
        self.lamp.parent, self.lamp.location = e, self.shd + V3((0, 0, 0.030))
        self.fire = BZ.lamp("ki_l2", "POINT", (1.0, 0.42, 0.10), 0.0, 0.08)
        self.fire.parent, self.fire.location = e, (sx - 0.46, sy - 0.22, 0.56)
        # a dresser with plates against the wall at -X, a bench by the door, hooks
        q = -RX + 0.17
        bx("ki_d", (q, 0.55, 0.43), (0.34, 1.20, 0.86), ok, e, 0.008), bx("ki_d", (q - 0.09, 0.55, 1.86), (0.18, 1.20, 0.030), ok, e, 0.006)
        for z in (1.14, 1.50):
            bx("ki_d", (q - 0.09, 0.55, z), (0.18, 1.20, 0.024), ok, e, 0.005)
        for s in (-0.60, 0.60):
            bx("ki_d", (q - 0.09, 0.55 + s, 1.37), (0.18, 0.026, 1.00), ok, e, 0.005)
        for i in range(2):
            bx("ki_dd", (q + 0.176, 0.27 + 0.56 * i, 0.40), (0.014, 0.50, 0.66), ok, e, 0.010)
            SA.BY_ball("ki_dk", 0.014, m["le_buck"], e, 16, 12).location = (q + 0.192, 0.48 + 0.14 * i, 0.52)
        for z, n_, key in ((1.152, 4, "le_blue"), (1.512, 4, "le_enam")):
            for i in range(n_):
                o = lathe("ki_dp", [(0.0001, 0.004), (0.070, 0.006), (0.112, 0.018), (0.116, 0.021), (0.112, 0.022), (0.068, 0.012), (0.0001, 0.010)], m[key], e, (0, 0, 0), 44)
                o.matrix_basis = tr((-RX + 0.045, 0.55 - 0.42 + 0.28 * i, z + 0.118)) @ rot(G2 - 0.16, 4, "Y")
        bx("ki_be", (-0.92, -RY + 0.19, 0.350), (1.10, 0.30, 0.034), ok, e, 0.008)
        for s in (-0.46, 0.46):
            bx("ki_bl", (-0.92 + s, -RY + 0.19, 0.166), (0.045, 0.26, 0.332), ok, e, 0.006)
        bx("ki_hk", (-0.92, -RY + 0.012, 1.52), (1.10, 0.024, 0.080), ok, e, 0.006)
        for i in range(4):
            E.tubes("ki_hh", [[(-1.32 + 0.27 * i, -RY + 0.02, 1.535), (-1.32 + 0.27 * i, -RY + 0.075, 1.515), (-1.32 + 0.27 * i, -RY + 0.085, 1.550)]], 0.006, m["le_iron"], e, 8)
        self.top = [o for o in fam(e) if o.name.startswith(("ki_c.", "ki_bm", "ki_lc")) or o.name == "ki_c"]
        self.clock = SC.clockface(dict(m, srail=m["le_oak"], sface=m["le_enam"], sink=m["le_ink"], sred=m["le_buck"]), e, V3((-0.30, -RY, 1.94)), 0.15, 7, 10)
        self.obs = [o for o in fam(e) if o.type in ("MESH", "CURVE", "FONT")]
        # the door, or what is there when there is no door
        d = self.d = H.empty("ki_door", e, (dx, -RY, 0))
        for a in (-1, 1):
            bx("ki_df", (a * (dw / 2 + 0.040), 0.010, dh / 2 + 0.02), (0.085, 0.060, dh + 0.04), ok, d, 0.006)
        bx("ki_df", (0, 0.010, dh + 0.040), (dw + 0.17, 0.060, 0.085), ok, d, 0.006)
        lf = self.leaf = H.empty("ki_leaf", d, (-dw / 2, -0.045, 0))
        for i in range(6):
            bx("ki_do", (dw * (i + 0.5) / 6, 0, dh / 2), (dw / 6 - 0.004, 0.036, dh - 0.02), m["le_red"], lf, 0.004)
        for z in (0.28, 1.00, 1.74):
            bx("ki_do", (dw / 2, 0.028, z), (dw - 0.06, 0.022, 0.115), m["le_red"], lf, 0.005)
        bx("ki_dl", (dw - 0.08, 0.050, 1.00), (0.10, 0.020, 0.022), m["le_iron"], lf, 0.005)
        bx("ki_hall", (0, -0.95, 1.1), (1.5, 0.02, 2.6), m["le_night"], d, 0.0)
        self.dobs = [o for o in fam(d) if o.type != "EMPTY"]
        W2 = []
        W2.append(bx("ki_nw", (dx, -RY - 0.05, dh / 2), (dw + 0.002, 0.10, dh), w, e, 0.0))
        pans("ki_np", "x", -RY, dx - dw / 2 - 0.05, dx + dw / 2 + 0.05, 1, W2)
        self.wobs = W2
        self.v = None
        self.set()

    def set(self, on=False, door=None, lamp=1.0, fire=1.0, lid=True):
        if on != self.v:
            show(self.obs, on)
            self.v = on
        show(self.top, on and lid)
        show(self.dobs, on and door is not None), show(self.wobs, on and door is None)
        self.leaf.rotation_euler = (0, 0, -(door or 0.0))
        self.lamp.data.energy = 60.0 * lamp if on else 0.0
        self.fire.data.energy = 2.6 * fire if on else 0.0
        self.m["_shade"].default_value = 2.2 * lamp
        self.m["_fire"].default_value = 3.0 * fire


class Steam:
    """Over the pot. set(at, t, k)."""

    def __init__(self, n=9):
        self.p, self.n = E.Puffs("le_steam", n, 1.2), n

    def set(self, at=None, t=0.0, cam=None, k=1.0, col=(0.95, 0.80, 0.60), a=0.050):
        if at is None:
            self.p.hide()
            return
        for i in range(self.n):
            u = (t * 0.32 + i / self.n) % 1.0
            self.p.set(i, V3(at) + V3((0.05 * S(3 * u + 2.1 * i + 0.7 * t), 0.04 * C(2.6 * u + 1.3 * i), 0.62 * u)), cam, 0.055 + 0.15 * u, a * k * S(PI * min(1, u * 1.05)) ** 1.2, col, 0.4 * i)


def mom_(m):
    p = TG._mama(m, "le_dress", "bz_hair2")
    p.k = 1.0
    return p


def sleeve(m, name, s):
    """My arm from my side."""
    import wadi as WD
    return WD.Sleeve(name, dict(m, boyskin=m["bz_hd2"], nnail=m["bz_nl2"], pyj=m["le_knit"], pyja=m["le_knit"], band_=m["le_knitd"]), s)


def tuft(m):
    """What stayed on my shoe."""
    return Blades("le_tuft", m["le_blade"], 34, 0.016, 12, (0.060, 0.125), 0.0036, (0.450, 0.510, 0.360))


def on_shoe(sh):
    """Where it sticks: under the outer edge, before the ball of the foot."""
    return sh.e.matrix_world @ tr((-0.036 * sh.s, -0.118, 0.004)) @ rot(-sh.s * 1.18, 4, "Y") @ rot(0.25, 4, "X")


def sprout(m):
    """Grass between the floorboards of the kitchen."""
    r = np.random.default_rng(21)
    P = []
    for i in range(230):
        k = r.integers(-14, 15)
        P.append((0.135 * (k + 0.5) + r.normal(0, 0.003), r.uniform(-RY + 0.03, RY - 0.05), 0.0))
    P = np.array(P)
    q = np.abs(P[:, 0]) < RX - 0.06
    return Blades("le_spr", m["le_blade"], int(q.sum()), 1.0, 22, (0.040, 0.105), 0.0034, (0.420, 0.480, 0.330), pts=P[q])


def seat(m):
    """A stone to sit on, or to stand by."""
    h = Heap(31)
    h.add(Matrix.Identity(4), (0.62, 0.46, 0.38), 0.6)
    o = bpy.data.objects.new("le_seat", h.mesh("le_seat", m["le_stone"]))
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = FAR
    return o


def ladle(m):
    e = H.empty("le_ladle")
    E.tubes("le_ld", [[(0, 0, z) for z in np.linspace(0.0, 0.27, 8)] + [(0, 0.02, 0.285), (0, 0.035, 0.275)]], 0.0050, m["le_iron"], e, 10)
    lathe("le_lb", [(0.0001, -0.036), (0.022, -0.030), (0.036, -0.010), (0.038, 0.004), (0.035, 0.004), (0.032, -0.010), (0.018, -0.026), (0.0001, -0.031)], m["le_iron"], e, (0, -0.036, 0), 40)
    return e


def bake_pair(pair, name, **kw):
    """The two of us as one piece, posed at the origin."""
    pair.set(0.0, 0.0, **kw)
    bpy.context.view_layer.update()
    L = [o for p in (pair.me, pair.sis) for o in p.objs() if o.type in ("MESH", "CURVE")] + pair.sis.robs + [o for p in (pair.me, pair.sis) for q in p.shoe for o in q.obs]
    seen, out = set(), []
    for o in L:
        if o.name not in seen and not o.hide_render and o.matrix_world.translation.z > -50:
            seen.add(o.name)
            out.append(o)
    return MC.bake(name, out)

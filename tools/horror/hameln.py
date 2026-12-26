"""Hamelin, seventy years ago and tonight (Nightmare Minutes EP46): half-timbered gables, the gate, rats, a man in red and yellow, a hundred and thirty children, a hill.
Nothing in this town is red or yellow. Only he is."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import antigua as Y
import belle as BL
import bengal as B
import birch as BI
import breizh as BZ
import detail as D
import eier as X
import eire as E
import hag as H
import ruban as RU
import timber as TI
import village as V
import wheat as W

S, C, PI = math.sin, math.cos, math.pi
tr, rot, bx, lathe, fam, show, FAR = Y.tr, Y.rot, Y.bx, Y.lathe, Y.fam, Y.show, Y.FAR
SX, GY = 2.75, 23.0                                             # half the width of the street; where the gate stands
IX, QX, HX = 200.0, 300.0, 500.0                                # the bread table, the river, the hill
STEP = Vector((-2.35, 0.0, 0.16))                               # where I sat


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- materials
def tinted(name, rough=0.95, scale=60, bump=0.3):
    """Cloth in the colour of the object that wears it (o.color)."""
    m = D.mat(name, (1.0, 1.0, 1.0), rough, (0.66, 0.66, 0.66), scale, bump)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    oi, mx = nt.nodes.new("ShaderNodeObjectInfo"), nt.nodes.new("ShaderNodeMixRGB")
    mx.blend_type, mx.inputs["Fac"].default_value = "MULTIPLY", 1.0
    nt.links.new(src, mx.inputs["Color1"]), nt.links.new(oi.outputs["Color"], mx.inputs["Color2"]), nt.links.new(mx.outputs[0], p.inputs["Base Color"])
    return m


def mats():
    m = X.mats()
    n = D.mat
    m.update(street=Y.stones("s_street", (0.235, 0.215, 0.190), (0.150, 0.142, 0.132), (0.070, 0.062, 0.050), 7.0)[0],
             pl0=n("s_pl0", (0.470, 0.440, 0.375), 0.95, (0.360, 0.330, 0.270), 2.2, 0.25), pl1=n("s_pl1", (0.400, 0.400, 0.375), 0.95, (0.300, 0.300, 0.275), 2.0, 0.25), pl2=n("s_pl2", (0.300, 0.335, 0.340), 0.95, (0.215, 0.245, 0.250), 2.4, 0.25),
             pl3=n("s_pl3", (0.345, 0.350, 0.270), 0.95, (0.245, 0.255, 0.190), 2.1, 0.25), pl4=n("s_pl4", (0.520, 0.500, 0.450), 0.95, (0.410, 0.385, 0.330), 2.6, 0.25),
             tb0=n("s_tb0", (0.070, 0.050, 0.036), 0.85, (0.036, 0.027, 0.021), 16, 0.6), tb1=n("s_tb1", (0.120, 0.105, 0.088), 0.9, (0.064, 0.056, 0.048), 16, 0.6),
             plinth=BZ.blocks("s_plinth", (0.215, 0.205, 0.185), (0.140, 0.134, 0.122), (0.090, 0.085, 0.075), 0.44, 0.22, 0.6), wallst=BZ.blocks("s_wallst", (0.255, 0.240, 0.210), (0.165, 0.155, 0.138), (0.110, 0.102, 0.088), 0.52, 0.27, 0.6),
             tile=n("s_tile", (0.120, 0.098, 0.082), 0.9, (0.066, 0.062, 0.052), 5, 0.4), door=E._straw("s_door", (0.105, 0.080, 0.056), (0.054, 0.042, 0.031), (22.0, 22.0, 1.2)), shut=n("s_shut", (0.120, 0.150, 0.145), 0.85, (0.075, 0.098, 0.095), 14, 0.5),
             glass=n("s_glass", (0.030, 0.038, 0.040), 0.12, (0.045, 0.055, 0.055), 30), lead=n("s_lead", (0.055, 0.055, 0.052), 0.6), sill=n("s_sill", (0.200, 0.185, 0.160), 0.9, (0.130, 0.120, 0.104), 6, 0.4),
             grass=n("s_grass", (0.105, 0.155, 0.050), 1.0, (0.060, 0.098, 0.032), 3.0, 0.5), blade=n("s_blade", (0.130, 0.195, 0.060), 0.9, (0.080, 0.130, 0.040), 9), path=n("s_path", (0.200, 0.172, 0.120), 1.0, (0.135, 0.116, 0.080), 5, 0.5),
             rock=n("s_rock", (0.260, 0.250, 0.225), 0.95, (0.140, 0.136, 0.122), 3.5, 0.8), inside=n("s_inside", (0.004, 0.004, 0.005), 1.0), leaf=n("s_leaf", (0.070, 0.115, 0.040), 0.9, (0.040, 0.070, 0.026), 2.0, 0.6), bark=n("s_bark", (0.085, 0.066, 0.050), 1.0, (0.045, 0.036, 0.028), 9, 0.7),
             mead=n("s_mead", (0.075, 0.120, 0.050), 1.0, (0.055, 0.092, 0.038), 0.35), crown=n("s_crown", (0.034, 0.062, 0.030), 1.0, (0.022, 0.042, 0.020), 1.2), lane=n("s_lane", (0.300, 0.250, 0.180), 1.0, (0.230, 0.190, 0.135), 0.8), fara=n("s_fara", (0.115, 0.160, 0.130), 1.0, (0.090, 0.130, 0.105), 0.10), farb=n("s_farb", (0.170, 0.215, 0.205), 1.0, (0.145, 0.190, 0.180), 0.06), daisy=n("s_daisy", (0.720, 0.720, 0.690), 0.9), corn=n("s_corn", (0.110, 0.170, 0.480), 0.9),
             pred=n("s_pred", (0.560, 0.022, 0.014), 0.85, (0.420, 0.014, 0.010), 120, 0.35), pyel=n("s_pyel", (0.800, 0.430, 0.020), 0.85, (0.660, 0.330, 0.012), 120, 0.35), pipe=E._straw("s_pipe", (0.260, 0.140, 0.062), (0.150, 0.076, 0.034), (30.0, 30.0, 2.0)),
             feather=n("s_feather", (0.560, 0.022, 0.014), 0.7, (0.400, 0.012, 0.010), 200, 0.3), rat=n("s_rat", (0.105, 0.088, 0.072), 0.75, (0.052, 0.044, 0.038), 90, 0.5), rattail=n("s_rattail", (0.260, 0.165, 0.140), 0.6, (0.190, 0.115, 0.098), 60), bead=n("s_bead", (0.006, 0.005, 0.005), 0.05),
             kid=tinted("s_kid"), hose=tinted("s_hose", 0.9, 120, 0.2),
             shoe=n("s_shoe", (0.060, 0.042, 0.030), 0.6, (0.038, 0.027, 0.020), 20), belt=n("s_belt", (0.050, 0.034, 0.024), 0.5), fur=n("s_fur", (0.150, 0.120, 0.095), 1.0, (0.080, 0.064, 0.052), 60, 0.8), robe=n("s_robe", (0.055, 0.070, 0.105), 0.8, (0.036, 0.047, 0.074), 90, 0.3), gold=BI._metal(n("s_gold", (0.560, 0.420, 0.200), 0.32, (0.420, 0.300, 0.130), 40), 1.0),
             silver=BI._metal(n("s_silver", (0.520, 0.510, 0.490), 0.34, (0.360, 0.350, 0.335), 60), 1.0), purse=n("s_purse", (0.150, 0.090, 0.050), 0.6, (0.095, 0.055, 0.030), 30, 0.5), skinp=RU.skin("s_skinp", (0.560, 0.375, 0.275), (0.480, 0.300, 0.215), (0.420, 0.150, 0.115), (0.120, 0.055, 0.040), 0.12),
             fair=n("s_fair", (0.480, 0.330, 0.150), 0.45, (0.330, 0.215, 0.090), 90), dk=n("s_dk", (0.075, 0.045, 0.026), 0.45, (0.040, 0.024, 0.014), 90), mid=n("s_mid", (0.190, 0.115, 0.058), 0.45, (0.120, 0.070, 0.034), 90), auburn=n("s_auburn", (0.170, 0.066, 0.026), 0.42, (0.095, 0.034, 0.014), 90),
             pgreen=n("s_pgreen", (0.110, 0.200, 0.085), 0.10, (0.055, 0.110, 0.045), 900), blueg=n("s_blueg", (0.150, 0.215, 0.265), 0.95, (0.105, 0.155, 0.195), 70, 0.3), river=n("s_river", (0.030, 0.045, 0.042), 0.06, (0.020, 0.032, 0.030), 2.0), hide=n("s_hide", (0.520, 0.460, 0.360), 0.8, (0.420, 0.360, 0.270), 9, 0.1))
    m["pane"], m["paneh"] = V.emit("s_pane", (1.0, 0.62, 0.26), 0.0)
    return m


# ---------------------------------------------------------------- the town
def beam(a, b, w, d, y0):
    """A timber in a wall that faces -Y, from a to b (x, z), w wide, standing d out of the plaster at y0."""
    a, b = Vector((a[0], y0, a[1])), Vector((b[0], y0, b[1]))
    q = b - a
    return tr((a + b) / 2) @ rot(-math.atan2(q.z, q.x), 4, "Y"), (q.length, d, w)


def gable(par, m, M, wd=4.6, floors=2, plas="pl0", tim="tb0", seed=1, door=0, lit=(), deep=6.5):
    """A half-timbered house with its gable to the street; front in the plane y = 0 facing -Y, x from 0 to wd. Returns the places of its windows."""
    q = random.Random(seed)
    r = H.empty("s_house", par)
    r.matrix_local = M
    h0, hf, jt = 2.55, 2.25, 0.24
    T, P, G, L, SH, DR, SL = [], [], [], [], [], [], []
    nb = 4 if wd > 4.2 else 3
    xs = [0.09 + (wd - 0.18) * i / nb for i in range(nb + 1)]
    bx("s_plinth", (wd / 2, deep / 2 - 0.02, 0.24), (wd + 0.06, deep, 0.48), m["plinth"], r, 0.02)
    wins = []

    def window(x, z, w, h, y0, on, shutters):
        G.append((tr((x, y0 + 0.010, z)), (w, 0.05, h))) if not on else L.append((tr((x, y0 + 0.010, z)), (w, 0.05, h)))
        for s in (-1, 1):
            T.append((tr((x + s * (w / 2 + 0.035), y0 - 0.02, z)), (0.075, 0.10, h + 0.14)))
            T.append((tr((x, y0 - 0.02, z + s * (h / 2 + 0.035))), (w + 0.14, 0.10, 0.075)))
        for k in range(1, 4):
            SL.append((tr((x - w / 2 + w * k / 4, y0 - 0.020, z)), (0.012, 0.012, h)))
        for k in range(1, 6):
            SL.append((tr((x, y0 - 0.020, z - h / 2 + h * k / 6)), (w, 0.012, 0.012)))
        if shutters:
            for s in (-1, 1):
                for k in range(3):
                    SH.append((tr((x + s * (w / 2 + 0.09 + w * 0.5 * (k + 0.5) / 3), y0 - 0.055, z)), (w * 0.5 / 3 - 0.006, 0.025, h + 0.06)))
        wins.append((x, z))
    for k in range(floors + 1):
        z0 = 0.46 if k == 0 else h0 + (k - 1) * hf
        z1 = h0 + k * hf
        y0 = -jt * k
        P.append((tr((wd / 2, y0 + deep / 2 + 0.03, (z0 + z1) / 2)), (wd - 0.02, deep, z1 - z0)))
        d = 0.10
        T.append(beam((0, z0 + 0.10), (wd, z0 + 0.10), 0.20, 0.12, y0)), T.append(beam((0, z1 - 0.08), (wd, z1 - 0.08), 0.17, d, y0))
        for i, x in enumerate(xs):
            T.append(beam((x + q.uniform(-.015, .015), z0 + 0.18), (x + q.uniform(-.015, .015), z1 - 0.14), 0.17, d, y0))
        if k:                                                   # joist heads carry the storey above
            for i in range(int(wd / 0.52) + 1):
                T.append((tr((0.12 + (wd - 0.24) * i / int(wd / 0.52), y0 + 0.10, z0 - 0.075)), (0.13, 0.42, 0.15)))
        zm = z0 + 0.95
        for i in range(nb):
            a, b = xs[i] + 0.08, xs[i + 1] - 0.08
            c = (a + b) / 2
            if k == 0 and i == door:
                continue
            T.append(beam((a, zm), (b, zm), 0.12, d, y0))
            if (k == 0 and i in (door + 2, door - 2)) or (k and (i in (1, nb - 2))):
                window(c, zm + 0.52, min(0.62, b - a - 0.20), 0.74, y0, (k, i) in lit, k == 0 or q.random() < 0.4)
            elif q.random() < 0.8:
                z2 = z1 - 0.18
                if i % 2:
                    T.append(beam((a, zm + 0.05), (b, z2), 0.12, d - 0.01, y0))
                else:
                    T.append(beam((b, zm + 0.05), (a, z2), 0.12, d - 0.01, y0))
            if k and q.random() < 0.7:                          # under the rail: a cross, or a foot brace
                T.append(beam((a, z0 + 0.2), (b, zm - 0.06), 0.10, d - 0.015, y0))
                if q.random() < 0.6:
                    T.append(beam((b, z0 + 0.2), (a, zm - 0.06), 0.10, d - 0.02, y0))
    if door >= 0:
        a, b = xs[door] + 0.09, xs[door + 1] - 0.09                 # the door
        for k in range(5):
            DR.append((tr((a + (b - a) * (k + 0.5) / 5, 0.03, 1.28)), ((b - a) / 5 - 0.006, 0.05, 1.86)))
        T.append(beam((a - 0.06, 2.26), (b + 0.06, 2.26), 0.13, 0.12, 0))
        for zz in (0.75, 1.75):
            SL.append((tr((c0 := (a + b) / 2, -0.002, zz)), (b - a - 0.06, 0.012, 0.045)))
        bx("s_step", (c0, -0.30, 0.075), (b - a + 0.34, 0.56, 0.17), m["sill"], r, 0.025), bx("s_step", (c0, -0.10, 0.24), (b - a + 0.10, 0.36, 0.18), m["sill"], r, 0.025)
        r["doorx"] = c0
    else:                                                       # a side without a door: a sliver of wood inside the wall
        DR.append((tr((wd / 2, 0.30, 1.28)), (0.01, 0.01, 0.01))), SL.append((tr((wd / 2, 0.30, 1.0)), (0.01, 0.01, 0.01)))
    zt, y0, rise = h0 + floors * hf, -jt * floors, wd * 0.72     # the gable
    ap = zt + rise
    E.solid("s_gab", [(0.02, y0 + 0.02, zt), (wd - 0.02, y0 + 0.02, zt), (wd / 2, y0 + 0.02, ap - 0.03)], [(0, 1, 2)], m[plas], r, False)
    sl = rise / (wd / 2)
    for u in (0.0, 0.30, 0.60):
        z = zt + 0.09 + rise * u
        hw = (ap - z) / sl
        T.append(beam((wd / 2 - hw, z), (wd / 2 + hw, z), 0.15, 0.10, y0))
        zz = min(ap, z + rise * 0.30)
        for x in np.linspace(wd / 2 - hw * 0.62, wd / 2 + hw * 0.62, 4 if u < 0.5 else 2):
            zz_ = min(zz, ap - abs(x - wd / 2) * sl - 0.05)
            T.append(beam((x, z), (x, zz_), 0.13, 0.09, y0))
    window(wd / 2, zt + rise * 0.17 + 0.05, 0.42, 0.50, y0, (9, 9) in lit, False)
    over = 0.34
    for s in (-1, 1):
        p0, p1 = (wd / 2 + s * (wd / 2 + 0.20), zt - 0.20 * sl), (wd / 2, ap)
        T.append(beam(p0, (p1[0], p1[1] + 0.06), 0.17, 0.06, y0 - over + 0.02))
        rows = []                                               # courses of tiles, each a little lifted
        nr = int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 0.19)
        nx, nz = s * rise, wd / 2
        ln = math.hypot(nx, nz)
        nx, nz = nx / ln, nz / ln
        ys = np.arange(y0 - over, y0 + deep, 0.17)
        vs, fs = [], []
        for j in range(nr + 1):
            for lift, dj in ((0.055, 0.0), (0.012, 1.08)):
                u = min(1.0, (j + dj) / nr)
                for i, yy in enumerate(ys):
                    k_ = lift + 0.010 * math.sin(i * 2.4 + j * 5.1 + seed) + 0.02 * math.sin(yy * 0.8 + j * 0.2)
                    vs.append((p0[0] + (p1[0] - p0[0]) * u + nx * k_, yy, p0[1] + (p1[1] - p0[1]) * u + nz * k_))
        w_ = len(ys)
        for j in range(2 * (nr + 1) - 1):
            fs += [(j * w_ + i, j * w_ + i + 1, (j + 1) * w_ + i + 1, (j + 1) * w_ + i) for i in range(w_ - 1)]
        E.solid("s_roof", vs, fs, m["tile"], r, False)
    BZ.boxes("s_plaster", P, m[plas], r)
    BI.slabs("s_timber", T, m[tim], r, 0.007, seed)
    BZ.boxes("s_doorb", DR, m["door"], r), BZ.boxes("s_lead", SL, m["lead"], r)
    if G:
        BZ.boxes("s_glassb", G, m["glass"], r)
    if L:
        BZ.boxes("s_litb", L, m["pane"], r)
    if SH:
        BZ.boxes("s_shutb", SH, m["shut"], r)
    return r


def arch(name, x0, x1, hh, w, hs, m, par, deep, y=0.0):
    """A wall with a round-topped gate in the middle of it."""
    n = 28
    X_ = [x0] + [w * 0.5 * -C(PI * i / n) for i in range(n + 1)] + [x1]
    vs, fs = [], []
    for i, x in enumerate(X_):
        z = 0.0 if i in (0, n + 2) else hs + math.sqrt(max(0.0, (w / 2) ** 2 - x * x))
        vs += [(x, y, z), (x, y, hh), (x, y + deep, z), (x, y + deep, hh)]
    vs += [(-w / 2, y, 0), (-w / 2, y, hh), (-w / 2, y + deep, 0), (-w / 2, y + deep, hh), (w / 2, y, 0), (w / 2, y, hh), (w / 2, y + deep, 0), (w / 2, y + deep, hh)]
    k = 4 * (n + 3)
    q = lambda a, b: [(a, b, b + 1, a + 1), (b + 2, a + 2, a + 3, b + 3)]    # noqa: E731
    fs += q(0, k) + q(k + 4, 4 * (n + 2)) + [(k + 2, k, 4, 6), (k + 4, k + 6, 4 * (n + 1) + 2, 4 * (n + 1))]
    for i in range(1, n + 1):
        a, b = 4 * i, 4 * (i + 1)
        fs += q(a, b) + [(a, a + 2, b + 2, b)]
    return E.solid(name, vs, fs, m, par, False)


def _tree(m):
    """A round lime tree far away: five lumps of leaves on a stem."""
    r, V_, F_ = random.Random(5), [], []
    for cx, cy, cz, q in ((0, 0, 1.5, 1.0), (0.6, 0.2, 1.2, 0.7), (-0.6, -0.1, 1.25, 0.75), (0.1, -0.5, 1.9, 0.7), (-0.1, 0.4, 2.1, 0.6)):
        b, n, k = len(V_), 14, 9
        for j in range(k):
            for i in range(n):
                a, e = 2 * PI * i / n, -PI / 2 + PI * j / (k - 1)
                w = q * r.uniform(0.90, 1.10)
                V_.append((cx + C(a) * C(e) * w, cy + S(a) * C(e) * w, cz + S(e) * w * 0.95))
        F_ += [(b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i) for j in range(k - 1) for i in range(n)]
    b = len(V_)
    V_ += [(C(2 * PI * i / 6) * 0.12, S(2 * PI * i / 6) * 0.12, z) for z in (-0.6, 1.0) for i in range(6)]
    F_ += [(b + i, b + (i + 1) % 6, b + 6 + (i + 1) % 6, b + 6 + i) for i in range(6)]
    me = bpy.data.meshes.new("s_tree")
    me.from_pydata(V_, [], F_)
    me.materials.append(m["crown"])
    return me


class Town:
    """One street, from the square (behind the camera) down to the gate. Houses left and right, my step at the origin's left."""

    def __init__(self, m, rng, sc):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("s_town")
        g = V.grid("s_ground", 90, 420, lambda u, v: (-4.4 + 8.8 * u, -26 + 76 * v, 0.020 * V.nz((-4.4 + 8.8 * u) * 0.7, (-26 + 76 * v) * 0.7, 1.0) - 0.055 * np.exp(-(((-4.4 + 8.8 * u) / 0.32) ** 2)) + 0.03 * ((-4.4 + 8.8 * u) / 2.7) ** 2), m["street"])
        g.parent = r
        q = random.Random(5)
        self.doors = {}
        pls, tbs = ("pl0", "pl2", "pl4", "pl1", "pl3"), ("tb0", "tb1", "tb0")
        for s in (-1, 1):
            y, k = (-1.15 if s < 0 else -2.4), 0
            y0 = y
            while y < GY - 2.6:
                wd = 4.6 if k == 0 and s < 0 else q.choice((3.9, 4.4, 4.7, 5.0))
                wd = min(wd, GY - 0.3 - y)
                set_ = q.uniform(-0.10, 0.12)
                M = tr((-SX - set_, y, 0)) @ rot(PI / 2, 4, "Z") if s < 0 else tr((SX + set_, y + wd, 0)) @ rot(-PI / 2, 4, "Z")
                h = gable(r, m, M, wd, 2 if k % 3 != 1 else 1, pls[(k * 2 + (s > 0)) % 5], tbs[(k + (s > 0)) % 3], 11 + k * 7 + (s > 0) * 3, 0 if k == 0 or k % 2 else 2, ((1, 1),) if k % 3 == 0 else (((2, 2),) if k % 3 == 1 else ()))
                self.doors[(s, k)] = h
                y += wd + 0.12
                k += 1
            y, k = y0, 0
            while y > -24:                                      # and behind me, towards the square
                wd = q.choice((3.9, 4.4, 4.8))
                y -= wd + 0.12
                M = tr((-SX, y, 0)) @ rot(PI / 2, 4, "Z") if s < 0 else tr((SX, y + wd, 0)) @ rot(-PI / 2, 4, "Z")
                gable(r, m, M, wd, 1 + (k + (s > 0)) % 2, pls[(k * 2 + 1 + (s > 0)) % 5], tbs[(k + 1) % 3], 71 + k * 5 + (s > 0) * 3, k % 2, ((1, 2),) if k % 2 else ())
                k += 1
        for x, wd, k in ((-7.2, 4.8, 0), (-2.3, 4.6, 1), (2.4, 4.8, 2)):  # the houses of the square, behind me
            gable(r, m, tr((x + wd, -26.5, 0)) @ rot(PI, 4, "Z"), wd, 2 - k % 2, pls[(k + 2) % 5], tbs[k % 3], 201 + k, k, ((1, 1),))
        t = H.empty("s_tower", r)                               # the gate
        t.matrix_local = tr((0, GY, 0))
        arch("s_gate", -2.9, 2.9, 8.6, 2.9, 2.35, m["wallst"], t, 2.6)
        for s in (-1, 1):
            bx("s_gatew", (s * 7.8, 1.2, 2.6), (9.8, 1.2, 5.2), m["wallst"], t, 0.03)
            bx("s_gatet", (s * 7.8, 1.2, 5.35), (9.9, 1.5, 0.30), m["sill"], t, 0.03)
            bx("s_leafd", (s * 1.55, 2.0, 1.9), (0.10, 1.3, 3.5), m["door"], t, 0.02)
        for k in range(9):
            a = PI * k / 8
            o = bx("s_vou", (1.60 * C(a), -0.04, 2.35 + 1.60 * S(a)), (0.32, 0.16, 0.44), m["sill"], t, 0.02)
            o.rotation_euler.y = PI / 2 - a
        for x in (-1.3, 0, 1.3):
            bx("s_slit", (x, -0.01, 6.4), (0.22, 0.05, 0.80), m["inside"], t, 0)
        bx("s_corn", (0, 1.3, 8.7), (6.2, 3.0, 0.24), m["sill"], t, 0.03)
        E.solid("s_troof", [(-3.2, -0.3, 8.8), (3.2, -0.3, 8.8), (3.2, 2.9, 8.8), (-3.2, 2.9, 8.8), (-0.9, 1.3, 13.6), (0.9, 1.3, 13.6)], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], m["tile"], t, False)
        # what you see through it: meadows, the path up, a low green hill with trees along the top
        def hill(x, d):
            """Height of the land, d metres behind the gate."""
            q = np.clip((d - 14) / 74, 0, 1)
            return -0.02 + 8.6 * q * q * (3 - 2 * q) * np.exp(-((x - 5.0) / 34.0) ** 2) + 5.0 * q * q * np.exp(-((x + 40.0) / 22.0) ** 2) + 0.35 * np.clip((d - 8) / 20, 0, 1) * V.nz(x * 0.10, d * 0.10, 1.0)
        V.grid("s_far", 90, 90, lambda u, v: (-75 + 150 * u, GY + 2.6 + 118 * v, hill(-75 + 150 * u, 2.6 + 118 * v)), m["mead"]).parent = r
        way = lambda d: 3.4 * np.sin(d * 0.085) * np.clip((d - 5) / 30, 0, 1) + 0.045 * d    # noqa: E731
        V.grid("s_road", 8, 160, lambda u, v: (way(2.7 + 92 * v) + (u - 0.5) * 2.5, GY + 2.7 + 92 * v, hill(way(2.7 + 92 * v), 2.7 + 92 * v) + 0.10 + 0.05 * np.sin(PI * u)), m["lane"]).parent = r
        r2, tr_ = random.Random(31), []
        while len(tr_) < 120:
            d = r2.uniform(16, 96)
            x = r2.uniform(-46, 46)
            if abs(x - float(way(np.array([d]))[0])) < 3.2 or (d < 62 and r2.random() < 0.80):
                continue
            tr_.append((x, GY + d, float(hill(np.array([x]), np.array([d]))[0]) + 0.5, r2.uniform(1.2, 2.6), r2.uniform(0, 6.28)))
        W.scatter("s_trees", _tree(m), tr_).parent = r
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type != "EMPTY"]
        self.lamp = [BZ.lamp(f"s_lamp{k}", "POINT", (1.0, 0.62, 0.30), 0.0, 0.10) for k in range(3)]
        for li, p in zip(self.lamp, ((-SX + 0.9, 0.3, 2.3), (SX - 0.6, 7.5, 3.6), (-0.9, GY - 0.9, 3.0))):
            li.location = p

    def set(self, on, night=0.0, lamps=(0, 0, 0)):
        show(self.obs, on)
        for li, e in zip(self.lamp, lamps):
            li.data.energy = e


# ---------------------------------------------------------------- children
def fuse(root, name):
    """Everything that hangs from root becomes one mesh in the coordinates of the world."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    obs = [o for o in fam(root) if o.type in ("MESH", "CURVE")]
    new = []
    for o in obs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        me.transform(o.matrix_world)
        q = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(q)
        new.append(q)
    bpy.ops.object.select_all(action="DESELECT")
    big = max(new, key=lambda q: len(q.data.vertices))
    for q in new:
        q.select_set(True)
    bpy.context.view_layer.objects.active = big
    if len(new) > 1:
        bpy.ops.object.join()
    me = big.data
    me.name = name
    bpy.data.objects.remove(big)
    for o in fam(root):
        bpy.data.objects.remove(o)
    return me


class KidHead(X.Kid):
    """The face of a child. style: "boy", "girl" (parted, two plaits), "coif" (a linen cap over it)."""

    def __init__(self, name, m, par, hair, style="boy", iris="biris"):
        self.style, self.m_ = style, m
        super().__init__(name, dict(m, brown=m[hair], biris=m[iris]), par)
        if style == "coif":
            X.bonnet(self, m["capw"], name, m["capw"])
        elif style == "cap":
            X.boycap(self, m["blueg"], name)

    def _hair(self, r, m, grey):
        L, W_ = [], []
        if self.style in ("boy", "cap"):                        # cut round a bowl once, weeks ago
            line = lambda a: float(np.interp(abs(a), (0, 0.7, 1.15, 1.45, 1.8, 2.4, 3.15), (0.50, 0.44, 0.10, -0.16, -0.30, -0.46, -0.50)))    # noqa: E731
            C0 = np.array((0.10, 0.42, 0.90))
            C0 /= np.linalg.norm(C0)
            K_ = r.normal(size=(170, 3))
            K_ /= np.linalg.norm(K_, axis=1)[:, None]
            jit = r.normal(size=170)
            for _ in range(12000):
                d = r.normal(size=3)
                d /= np.linalg.norm(d)
                if d[2] < -0.45:
                    continue
                c = int(np.argmax(K_ @ d))
                away = d - C0 * float(d @ C0)
                n_ = np.linalg.norm(away)
                if n_ < 0.03:
                    continue
                away = away / n_ + 0.30 * (K_[c] - d) + 0.16 * jit[c] * np.cross(d, C0)
                ln, q = r.uniform(0.35, 0.75), []
                end = 0.085 * jit[c] + 0.03 * r.normal()
                for k in range(9):
                    e = d + away * ln * k / 8
                    e /= np.linalg.norm(e)
                    a, el = math.atan2(e[0], -e[1]), math.asin(e[2])
                    lo = line(a) + end
                    if el < lo:
                        el = lo + 0.02 * r.random()
                        e = np.array((S(a) * C(el), -C(a) * C(el), S(el)))
                    q.append(tuple(self.on(e, 0.0014 + (0.0060 + 0.0022 * jit[c]) * S(PI * 0.62 * k / 8))))
                a, el = math.atan2(d[0], -d[1]), math.asin(d[2])
                if el > line(a) + end:
                    L.append(q), W_.append(r.uniform(0.0004, 0.0008))
            self.hair = [RU.strands(self.name + "_hair", L, W_, m, self.head)]
            rows = []
            for i in range(97):
                a = -PI + 2 * PI * i / 96
                rows.append([tuple(self.on((S(a) * C(b), -C(a) * C(b), S(b)), 0.0016 if j else 0.0)) for j, b in enumerate(np.linspace(line(a) + 0.12, PI / 2, 22))])
            self.hair.append(D.loft(self.name + "_cap", rows, m, self.head, cap=False, closed=False))
            return
        for _ in range(9500):                                   # combed from the parting to two bunches behind the ears
            a, el = r.uniform(-PI, PI), math.asin(r.uniform(-0.35, 1.0))
            low = float(np.interp(abs(a), (0, 0.7, 1.15, 1.45, 1.8, 2.4, 3.15), (0.62, 0.56, 0.30, 0.02, -0.16, -0.40, -0.44)))
            if el < low:
                continue
            d = np.array((S(a) * C(el), -C(a) * C(el), S(el)))
            s = 1 if d[0] >= 0 else -1
            e = np.array((s * 0.80, 0.46, -0.52))
            e /= np.linalg.norm(e)
            w = math.acos(max(-1, min(1, float(d @ e))))
            if w < 0.05:
                continue
            u1 = min(1.0, r.uniform(0.6, 1.3) / w)
            q = []
            for k in range(9):
                u = u1 * k / 8
                v = (S((1 - u) * w) * d + S(u * w) * e) / S(w)
                q.append(tuple(self.on(v, 0.0012 + 0.0062 * S(PI * min(1, 0.15 + 0.7 * u)) + 0.0010 * r.normal())))
            L.append(q), W_.append(r.uniform(0.0004, 0.0008))
        self.hair = [RU.strands(self.name + "_hair", L, W_, m, self.head)]
        rows = []                                               # what lies under it
        for i in range(97):
            a = -PI + 2 * PI * i / 96
            lo = float(np.interp(abs(a), (0, 0.7, 1.15, 1.45, 1.8, 2.4, 3.15), (0.62, 0.56, 0.30, 0.02, -0.16, -0.40, -0.44))) + 0.05
            rows.append([tuple(self.on((S(a) * C(b), -C(a) * C(b), S(b)), 0.0020 if j else 0.0)) for j, b in enumerate(np.linspace(lo, PI / 2, 22))])
        self.hair.append(D.loft(self.name + "_cap", rows, m, self.head, cap=False, closed=False))
        if self.style == "girl":
            for s in (-1, 1):
                P = D.bez([Vector((s * 0.076, 0.040, -0.046)), Vector((s * 0.098, 0.030, -0.080)), Vector((s * 0.098, -0.020, -0.150)), Vector((s * 0.085, -0.062, -0.250)), Vector((s * 0.082, -0.066, -0.330))], 60)
                for k in range(3):
                    q = []
                    for i, p in enumerate(P):
                        f = 2 * PI * (i / 60 * 5.5 + k / 3)
                        g = (0.0075 - 0.0030 * i / 60)
                        q.append(p + Vector((g * C(f), 0.45 * g * S(2 * f) - 0.001, 0.35 * g * S(f))))
                    self.hair.append(D.tube(self.name + "_plait", q, 0.0082, m, self.head))
                self.hair.append(D.tube(self.name + "_plait", [Vector((s * 0.082, -0.066, -0.325)), Vector((s * 0.084, -0.067, -0.360)), Vector((s * 0.083, -0.066, -0.385))], 0.0075, m, self.head))
                D.loft(self.name + "_tie", [[(s * 0.082 + C(a) * r_, -0.066 + S(a) * r_, z) for a in [2 * PI * i / 20 for i in range(20)]] for z, r_ in ((-0.334, 0.0090), (-0.333, 0.0130), (-0.320, 0.0130), (-0.319, 0.0090))], self.m_["capw"], self.head)


def cloth(nm, tab, mt, par, wr=0.004, n=60, k=40, fold=5):
    """A sleeve or a skirt of rings (z, half width, half depth, x, y)."""
    zz = np.linspace(tab[0][0], tab[-1][0], k)
    f = [[float(np.interp(z, [q[0] for q in tab], [q[j] for q in tab])) for j in (1, 2, 3, 4)] for z in zz]
    return D.loft(nm, [[(x + C(a) * (w + wr * S(fold * a + z * 40)), y + S(a) * (d + wr * S(fold * a + z * 40)), z) for a in [2 * PI * i / n for i in range(n)]] for z, (w, d, x, y) in zip(zz, f)], mt, par)


HZ, HIP = 1.300, 0.660                                          # of a child 1.42 m tall; the crowd is scaled


def body(m, girl, name="k"):
    r = H.empty(name + "_bd")
    if girl:
        cloth(name + "_dress", [(0.115, 0.215, 0.195, 0, 0), (0.13, 0.218, 0.198, 0, 0), (0.50, 0.170, 0.145, 0, 0), (0.80, 0.132, 0.096, 0, 0), (0.88, 0.126, 0.088, 0, 0), (1.00, 0.146, 0.094, 0, 0), (1.08, 0.142, 0.086, 0, 0), (1.13, 0.095, 0.072, 0, 0.004), (1.165, 0.058, 0.058, 0, 0.006)], m["kid"], r, 0.0075, 90, 60, 9)
    else:
        cloth(name + "_tunic", [(0.470, 0.176, 0.140, 0, 0), (0.48, 0.178, 0.142, 0, 0), (0.70, 0.150, 0.110, 0, 0), (0.83, 0.134, 0.094, 0, 0), (0.88, 0.136, 0.092, 0, 0), (1.00, 0.152, 0.098, 0, 0), (1.08, 0.146, 0.088, 0, 0), (1.13, 0.095, 0.072, 0, 0.004), (1.165, 0.058, 0.058, 0, 0.006)], m["kid"], r, 0.005, 80, 50, 7)
    w, d = (0.133, 0.095) if girl else (0.139, 0.099)
    D.loft(name + "_belt", [[(C(a) * (w + q), S(a) * (d + q), z) for a in [2 * PI * i / 60 for i in range(60)]] for z, q in ((0.845, 0.002), (0.846, 0.009), (0.872, 0.009), (0.873, 0.002))], m["belt"], r, cap=False)
    cloth(name + "_neck", [(1.120, 0.060, 0.058, 0, 0), (1.140, 0.080, 0.075, 0, 0), (1.170, 0.066, 0.063, 0, 0), (1.182, 0.055, 0.055, 0, 0)], m["linen"], r, 0.002, 40, 12)
    return fuse(r, name + "_body")


def arm(m, s, bend, name="k"):
    """From the shoulder (the origin) down; the elbow bent forward."""
    r = H.empty(name + "_ar")
    el = Vector((s * 0.030, 0.012, -0.215))
    wr = el + Vector((-s * 0.010, -0.200 * S(bend), -0.200 * C(bend)))
    D.tube(name + "_sl", D.bez([Vector((-s * 0.03, 0, 0.012)), el * 0.6, el, el.lerp(wr, 0.4), wr], 20), 0.044, m["kid"], r)
    h = B.Hand(name + "_h", m["sky"], m["nail"], s=s, size=0.80, thin=1.0, knob=0.02)
    h.set((0.30, 0.35, 0.40, 0.45), 0.25)
    f = (wr - el).normalized()
    h.root.parent = r
    h.root.matrix_local = B.grip(wr + f * -0.006, f, Vector((-s, 0.1, 0)))
    return fuse(r, name + "_arm")


def leg(m, s, name="k", bare=False):
    """Thigh and shin with the shoe (or without it); their origins are the hip and the knee."""
    a, b = H.empty(name + "_t"), H.empty(name + "_s")
    cloth(name + "_th", [(-0.33, 0.050, 0.054, 0, 0), (-0.30, 0.058, 0.062, 0, 0), (0.0, 0.076, 0.082, 0, 0), (0.03, 0.05, 0.05, 0, 0)], m["hose"], a, 0.002, 36, 14)
    cloth(name + "_sh", [(-0.285, 0.036, 0.040, 0, 0), (-0.15, 0.050, 0.056, 0, 0.006), (-0.02, 0.055, 0.059, 0, 0), (0.03, 0.044, 0.048, 0, 0)], m["hose"], b, 0.002, 36, 14)
    if bare:
        e = H.empty(name + "_f", b, (0, 0.004, -0.33))
        e.scale = (0.80, 0.80, 0.80)
        B.foot(e, s, m["sky"], m["nail"], 5)
        return fuse(a, name + "_thigh"), fuse(b, name + "_shin")
    D.loft(name + "_shoe", [[(C(t) * w * (1 - 0.12 * max(0, -S(t))), yc + S(t) * d, z - 0.33) for t in [2 * PI * i / 36 for i in range(36)]] for z, w, d, yc in ((0.0, 0.038, 0.100, -0.042), (0.014, 0.042, 0.106, -0.044), (0.040, 0.040, 0.094, -0.036), (0.066, 0.041, 0.060, -0.008), (0.092, 0.043, 0.050, 0.0), (0.095, 0.038, 0.045, 0.0))], m["shoe"], b)
    return fuse(a, name + "_thigh"), fuse(b, name + "_shin")


class Kids:
    """The children of Hamelin: a few faces, two bodies, everything shared. pose() one by one; dance 0..1."""
    TUNIC = [(0.300, 0.285, 0.245), (0.135, 0.175, 0.195), (0.215, 0.190, 0.145), (0.150, 0.180, 0.125), (0.360, 0.345, 0.305), (0.100, 0.120, 0.150), (0.185, 0.150, 0.125), (0.240, 0.250, 0.250)]
    HOSE = [(0.230, 0.215, 0.185), (0.095, 0.100, 0.110), (0.140, 0.120, 0.095), (0.290, 0.275, 0.240)]
    STY = [("mid", "boy"), ("dk", "girl"), ("fair", "boy"), ("mid", "coif"), ("dk", "cap"), ("fair", "girl"), ("auburn", "boy")]

    def __init__(self, m, n, seed=3):
        r = random.Random(seed)
        self.heads = []
        for k, (hair, sty) in enumerate(self.STY):
            e = H.empty("k_e")
            e.scale = (0.94, 0.94, 1.02)
            h = KidHead(f"k_h{k}", m, e, hair, sty, "blue" if k % 3 == 0 else "biris")
            h.set(smile=(0.75, 0.55, 0.9, 0.65, 0.7, 0.8, 0.6)[k], lids=(0.86, 0.80, 0.90, 0.78, 0.84, 0.82, 0.88)[k], jaw=(0.0, 0.10, 0.16, 0, 0.08, 0.0, 0.12)[k])
            self.heads.append(fuse(e, f"k_head{k}"))
        self.bodies = [body(m, False, "kb"), body(m, True, "kg")]
        self.armm = [[arm(m, s, b, f"ka{i}") for s in (-1, 1)] for i, b in enumerate((0.35, 1.25))]
        self.legm = [leg(m, s, "kl") for s in (-1, 1)]
        self.f = []
        for i in range(n):
            k = i % len(self.STY)
            girl = self.STY[k][1] in ("girl", "coif")
            e = H.empty("k_root")
            tc, hc = r.choice(self.TUNIC), r.choice(self.HOSE)

            def mk(nm, me, par, c, at=(0, 0, 0)):
                o = bpy.data.objects.new(nm, me)
                bpy.context.scene.collection.objects.link(o)
                o.parent, o.color, o.location = par, (*c, 1), at
                return o
            b = mk("k_body", self.bodies[girl], e, tc)
            hd = mk("k_head", self.heads[k], e, tc, (0, -0.012, HZ))
            am = [mk("k_arm", self.armm[1][j], e, tc, (s * 0.128, 0.004, 1.075)) for j, s in enumerate((-1, 1))]
            lg = []
            for j, s in enumerate((-1, 1)):
                t = mk("k_thigh", self.legm[j][0], e, hc, (s * 0.072, 0, HIP))
                lg.append((t, mk("k_shin", self.legm[j][1], t, hc, (0, 0, -0.33))))
            self.f.append(dict(e=e, b=b, h=hd, a=am, l=lg, s=r.uniform(0.76, 0.98), ph=r.random(), w=r.uniform(0.8, 1.2), q=r.random(), girl=girl, obs=[b, hd, *am, *[x for y in lg for x in y]]))
        self.n = n
        self.hide()

    def hide(self, a=0, b=None):
        for f in self.f[a:b]:
            f["e"].matrix_world = FAR
            show(f["obs"], False)

    def pose(self, i, x, y, heading, t, dance=1.0, walk=0.0, z=0.0, look=(0.0, 0.0), s=None, arms=None, sit=False):
        """heading as for the horses: 0 looks to -Y, 180 to +Y. walk: metres walked; without it he hops on the spot when he dances."""
        f = self.f[i]
        show(f["obs"], True)
        s = s or f["s"]
        p = 2 * PI * (walk / (0.92 * s) + f["ph"]) if walk else 2 * PI * (1.55 * t + f["ph"])
        g = dance
        up = 0.055 * g * abs(S(p)) ** 1.3 + (0.012 * abs(S(p)) if walk else 0)
        e = f["e"]
        e.matrix_world = tr((x, y, z + up * s)) @ rot(math.radians(heading) + g * 0.30 * S(p * 0.5 + 6 * f["q"]), 4, "Z") @ rot(g * 0.07 * S(p), 4, "Y") @ rot(0.05 * bool(walk), 4, "X") @ Matrix.Scale(s, 4)
        f["h"].rotation_euler = (look[1] - 0.10 * g * f["q"], g * 0.16 * S(p + 1.0), look[0] + g * 0.18 * S(p * 0.5 + 9 * f["q"]))
        for j, sd in enumerate((-1, 1)):
            q = p + PI * j
            hi = g * (0.35 + 1.25 * ((f["q"] * 7 + j * 0.45) % 1.0))
            sw = 0.45 * S(q) * (0.4 + 0.6 * bool(walk) + 0.5 * g)
            r_ = (-hi * (0.8 + 0.2 * S(q)) + sw * (1 - 0.5 * g), -sd * (0.10 + 0.55 * g * (0.5 + 0.5 * S(p + j))), 0.0) if arms is None else arms[j]
            f["a"][j].rotation_euler = r_
            amp = 0.42 if walk else 0.30 * g
            a = amp * S(q + PI)
            k = (0.10 + 0.95 * max(0, C(q + PI)) ** 1.2) * (1.0 if walk else g)
            lift = max(0.0, up)
            if f["girl"]:                                       # small steps: the long dress stays shut
                a, k, lift = 0.52 * a, 0.28 * k, 0.4 * lift
            if sit:
                a, k = -1.35, 1.45
            f["l"][j][0].rotation_euler = (-a - 0.35 * k * 0.5 - lift, 0, 0)
            f["l"][j][1].rotation_euler = (k * 0.75, 0, 0)

    def one(self, i):
        return self.f[i]["obs"]


class Sister:
    """Nine years old, fair plaits, a blue dress, one shoe short later on. A live face."""
    S = 0.95

    def __init__(self, m):
        r = self.root = H.empty("si_root")
        self.neck = H.empty("si_n", r, (0, -0.012, HZ))
        self.neck.scale = (0.94, 0.94, 1.02)
        self.h = KidHead("si", m, self.neck, "fair", "girl", "blue")
        mk = lambda nm, me, par, at=(0, 0, 0), c=(0.185, 0.265, 0.325): self._mk(nm, me, par, at, c)    # noqa: E731
        self.body = mk("si_body", body(m, True, "sig"), r)
        self.arms = [mk("si_arm", arm(m, s, b, "sia"), r, (s * 0.128, 0.004, 1.075)) for s, b in ((-1, 0.9), (1, 0.35))]
        self.legs = []
        for s in (-1, 1):
            a, b = leg(m, s, "sil")
            t = mk("si_thigh", a, r, (s * 0.072, 0, HIP), (0.290, 0.275, 0.240))
            self.legs.append((t, mk("si_shin", b, t, (0, 0, -0.33), (0.290, 0.275, 0.240))))
        self.shod = [q[1].data for q in self.legs]
        self.bare = leg(m, 1, "sib", True)[1]
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.hide()

    @staticmethod
    def _mk(nm, me, par, at, c):
        o = bpy.data.objects.new(nm, me)
        bpy.context.scene.collection.objects.link(o)
        o.parent, o.location, o.color = par, at, (*c, 1)
        return o

    def hide(self):
        self.root.matrix_world = FAR
        show(self.obs, False)

    def pose(self, x, y, heading, t, dance=1.0, walk=0.0, z=0.0, arms=None, s=None, face=None, lost=False):
        show(self.obs, True)
        self.legs[1][1].data = self.bare if lost else self.shod[1]
        s, g = s or self.S, dance
        p = 2 * PI * (walk / (0.92 * s)) if walk else 2 * PI * 1.55 * t
        up = 0.05 * g * abs(S(p)) ** 1.3
        self.M = self.root.matrix_world = tr((x, y, z + up * s)) @ rot(math.radians(heading) + g * 0.16 * S(p * 0.5), 4, "Z") @ rot(g * 0.05 * S(p), 4, "Y") @ rot(0.05 * bool(walk), 4, "X") @ Matrix.Scale(s, 4)
        for j, sd in enumerate((-1, 1)):
            q = p + PI * j
            self.arms[j].rotation_euler = arms[j] if arms else (-g * (1.0 - 0.6 * j) + 0.35 * S(q), -sd * (0.10 + 0.40 * g), 0)
            a, k = (0.22 if walk else 0.13 * g) * S(q + PI), 0.28 * (0.10 + 0.9 * max(0, C(q + PI)) ** 1.2) * (1.0 if walk else g)
            self.legs[j][0].rotation_euler, self.legs[j][1].rotation_euler = (-a - 0.17 * k, 0, 0), (0.75 * k, 0, 0)
        self.h.set(**(face or dict(smile=0.8, lids=0.85)))

    def wrist(self, j):
        bpy.context.view_layer.update()
        return self.arms[j].matrix_world


# ---------------------------------------------------------------- the piper
def halve(o, a, b, flip=False):
    """Left half in one cloth, right half in the other."""
    me = o.data
    me.materials.clear()
    me.materials.append(a), me.materials.append(b)
    c = np.empty(len(me.polygons) * 3, np.float32)
    me.polygons.foreach_get("center", c)
    me.polygons.foreach_set("material_index", ((c[0::3] > 0) != flip).astype(np.int32))
    me.update()


class Piper:
    """A tall thin man, one side red and the other side yellow, crosswise. He never looks angry."""
    K = 1.17

    def __init__(self, m):
        import myrka as MY
        self.m = m
        mm = dict(m, shirtw=m["pred"], brass=m["pyel"])
        g = self.g = BL.Gent(mm, "s_pip", self.K, "pred", "pyel", "auburn", 0.0, 4)
        for o in [o for o in fam(g.head) if o != g.head]:
            bpy.data.objects.remove(o)
        for o in [o for o in fam(g.root) if o.name.startswith(("l_pocket", "l_button", "l_collar"))]:
            bpy.data.objects.remove(o)
        R_, Y_ = m["pred"], m["pyel"]
        for o in fam(g.root):
            if o.name.startswith("l_coat"):
                halve(o, R_, Y_)
            if o.name.startswith("l_skirt"):
                halve(o, R_, Y_, True)
        bm = bmesh.new()                                        # the coat ends under the belt, the skirt begins there
        cm = [o for o in fam(g.root) if o.name.startswith("l_coat")][0].data
        bm.from_mesh(cm)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < 0.875], context="FACES")
        bm.to_mesh(cm), bm.free()
        D.loft("s_belt", [[(C(a) * w, S(a) * d, z) for a in [2 * PI * i / 80 for i in range(80)]] for z, w, d in ((0.868, 0.184, 0.139), (0.870, 0.196, 0.151), (0.902, 0.196, 0.150), (0.904, 0.182, 0.137))], m["belt"], g.root, cap=False)
        bx("s_buckle", (0, -0.154, 0.886), (0.050, 0.010, 0.044), m["silver"], g.root, 0.004)
        own = dict(auburn=m["auburn"])
        for i, (u, f) in enumerate(g.arms):
            for o in fam(u) + fam(f):
                if o.type != "EMPTY":
                    for k in range(len(o.data.materials)):
                        o.data.materials[k] = (Y_, R_)[i]
        for i, lg in enumerate(g.leg):
            for q in lg:
                for o in fam(q):
                    if o.type != "EMPTY":
                        o.data.materials.clear()
                        o.data.materials.append(m["shoe"] if o.name.startswith(("l_boot", "l_foot", "l_sole")) else (Y_, R_)[i])
        for h in g.hands:
            for o in fam(h.root):
                if o.type == "MESH" and "sleeve" not in o.name:
                    for k, q in enumerate(o.data.materials):
                        o.data.materials[k] = m["nail"] if "nail" in q.name else m["skinp"]
        self.at = Vector((0, -0.014, g.zs + 0.185))
        fm = dict(m, warm=m["skinp"], blue=m["pgreen"], dry=own["auburn"])
        self.f = MY.Face("s_pf", fm, None, False)
        r = g.root
        nk = self.at.z - 0.160                                  # a short hood cape with a cut edge
        for nm, z0, k_, mt in (("s_cape", 0.0, 1.0, Y_), ("s_cape2", 0.012, 0.82, R_)):
            rows = []
            for u in np.linspace(0, 1, 26):
                row = []
                for i in range(120):
                    a = 2 * PI * i / 120
                    cut = 0.030 * abs(((i / 120 * 15) % 1) * 2 - 1) * max(0, u - 0.72) / 0.28
                    w = 0.062 + (0.172 * k_) * u ** 0.62
                    d = 0.060 + (0.098 * k_) * u ** 0.62
                    z = nk + 0.030 + z0 - (0.150 * k_) * u ** 1.75 - cut + 0.004 * S(7 * a + 4 * u)
                    row.append((C(a) * (w + 0.004 * S(9 * a) * u), S(a) * (d + 0.004 * S(9 * a) * u) + 0.004, z))
                rows.append(row)
            D.loft(nm, rows, mt, r, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        rows = []                                               # the hood, thrown back
        for j in range(20):
            u = j / 19
            rr = 0.030 + 0.062 * S(PI * min(1, 0.18 + 0.75 * u))
            rows.append([(C(a) * rr * 1.25, 0.074 + 0.070 * S(PI * u) + S(a) * rr * 0.55, nk + 0.055 - 0.130 * u + 0.012 * S(3 * a)) for a in [2 * PI * i / 40 for i in range(40)]])
        D.loft("s_hood", rows, Y_, r)
        h = self.hat = H.empty("s_hat", self.f.head)
        h.matrix_local = tr((0, 0.018, 0.058)) @ rot(-0.10, 4, "X")
        ring = lambda a, b, z, oy=0.0, f=0.0: [(C(t) * a, oy + S(t) * b, z + f * S(t)) for t in [2 * PI * i / 72 for i in range(72)]]    # noqa: E731
        D.loft("s_hatc", [ring(0.086, 0.104, 0.0), ring(0.089, 0.107, 0.006), ring(0.083, 0.099, 0.040, 0.004), ring(0.067, 0.080, 0.086, 0.014), ring(0.048, 0.057, 0.128, 0.032, 0.008), ring(0.029, 0.035, 0.162, 0.060, 0.012), ring(0.014, 0.017, 0.184, 0.092, 0.010), ring(0.002, 0.002, 0.190, 0.112)], Y_, h)
        rows = []                                               # the brim: a beak in front, turned up behind
        for q, up in ((0.0, 0.0), (0.5, 0.006), (1.0, 0.0), (1.02, -0.004), (0.5, 0.0), (0.0, -0.006)):
            row = []
            for i in range(90):
                a = 2 * PI * i / 90
                fr, bk = max(0, -S(a)) ** 2.2, max(0, S(a)) ** 0.8
                row.append((C(a) * (0.088 + q * (0.032 * (1 - 0.5 * fr))), S(a) * (0.106 + q * (0.022 + 0.105 * fr)), 0.006 + up + q * (0.052 * bk + 0.022 * abs(C(a)) - 0.014 * fr)))
            rows.append(row)
        D.loft("s_brim", rows, R_, h, cap=False)
        P = D.bez([Vector((0.092, 0.020, 0.020)), Vector((0.112, 0.060, 0.090)), Vector((0.118, 0.150, 0.170)), Vector((0.108, 0.260, 0.150)), Vector((0.100, 0.330, 0.080))], 60)
        L = []
        for i in range(4, 60):                                  # one long feather
            u = i / 60
            t = (P[min(60, i + 1)] - P[i - 1]).normalized()
            n_ = t.cross(Vector((1, 0, 0))).normalized()
            ln = 0.036 * S(PI * min(1, 0.10 + 0.88 * u)) ** 0.7
            for s in (-1, 1):
                for k in range(8):
                    p0 = P[i - 1].lerp(P[i], k / 8)
                    L.append([tuple(p0 + (n_ * s + t * 1.15) * ln * v + Vector((0.004 * S(i * 1.7 + k) * v, 0, 0))) for v in np.linspace(0, 1, 6)])
        E.ribbons("s_feather", np.array(L), 0.0024 * (1 - 0.7 * np.linspace(0, 1, 6)), m["feather"], h)
        D.tube("s_quill", P, 0.0016, m["linen"], h)
        p = self.pipe = H.empty("s_pipe")                       # origin at the lips, it runs down -Z
        lathe("s_pipeb", [(0.002, 0.004), (0.0065, 0.002), (0.0085, -0.018), (0.0105, -0.045), (0.0118, -0.050), (0.0118, -0.060), (0.0100, -0.066), (0.0112, -0.180), (0.0125, -0.300), (0.0150, -0.306), (0.0150, -0.318), (0.0130, -0.324), (0.0150, -0.385), (0.0230, -0.425), (0.0240, -0.430), (0.0200, -0.430), (0.0120, -0.395)], m["pipe"], p, (0, 0, 0), 32)
        for i in range(7):
            z = -0.118 - 0.026 * i - 0.014 * (i > 2)
            o = K_disc("s_hole", 0.0034, m["inside"], p)
            o.matrix_local = tr((0, -0.0113 - 0.0010 * i / 6 - 0.0002, z)) @ rot(PI / 2, 4, "X")
        self.obs = [o for o in g.parts() + fam(self.f.root) + fam(p) if o.type != "EMPTY"]
        self.hide()

    def hide(self):
        self.g.hide()
        for e in (self.f.root, self.pipe):
            e.matrix_world = FAR
        show([o for o in fam(self.f.root) + fam(self.pipe) if o.type != "EMPTY"], False)

    def parts(self):
        return [o for o in self.g.parts() + fam(self.f.root) + fam(self.pipe) if o.type != "EMPTY"]

    def frames(self, F, k=1.0):
        """Where the pipe is when he plays, and his two hands on it. F: the matrix of the head without its turn."""
        R = F.to_3x3().normalized()
        lip = self.f.head.matrix_world @ Vector((0, -0.1035, -0.0560))
        A, U, X_ = R @ Vector((0, -0.74, -0.67)), R @ Vector((0, -0.67, 0.74)), R @ Vector((1, 0, 0))
        P = Matrix((X_, -U, -A)).transposed().to_4x4()
        P.translation = lip
        out = []
        for s, d in ((-1, 0.262), (1, 0.158)):                  # his right hand is the lower one
            c = lip + A * d * 1.0
            Fg, n = (X_ * (-s * 0.86) + U * 0.36 + A * 0.18).normalized(), (X_ * (-s * 0.34) - U * 0.90)
            out.append(B.grip(c - Fg * 0.092 * self.K + U * 0.034 + A * 0.004, Fg, n))
        return P, out

    def pose(self, M, t, play=1.0, walk=None, hands=None, lean=0.0, drop=0.0, feet=((-0.095, 0.02, 0, 0), (0.095, -0.03, 0, 0)), twist=0.0, knees=(0.0, 0.0), notes=None, pipe=None, hint=(0.75, 0.35, -0.70), **face):
        g = self.g

        def go(h):
            if walk is not None:
                g.walk(M, walk, nod=0.0, arms=h)
            else:
                g.pose(M, drop, lean, feet, 0, 0, 0, h, hint, twist, knees)
        go((None, None) if walk is None else None)
        show([o for o in fam(self.f.root) + fam(self.pipe) if o.type != "EMPTY"], True)
        F = self.f.root.matrix_world = g.T @ tr(self.at)
        a = dict(yaw=0.0, nod=0.10, tilt=0.0, gaze=(0, 0), lids=0.80, jaw=0.0, smile=0.25)
        a.update(face)
        self.f.set(**a)
        bpy.context.view_layer.update()
        P, hh = self.frames(F)
        on = lambda k: 0.13 + 0.30 * (0.5 + 0.5 * S(k))         # noqa: E731
        q = t if notes is None else notes
        for i in (0, 1):
            c = [on(q * (5.1 + 1.3 * j + 0.7 * i) + 1.9 * j + 2.6 * i + 1.7 * S(1.9 * q + j)) for j in range(4)]
            g.hands[i].set(tuple(0.30 + 0.42 * x for x in c), 0.42)
        if hands is not None:
            hh = [hh[i] if hands[i] == "pipe" else hands[i] for i in (0, 1)]
        go(tuple(hh))
        g.tail()
        self.f.root.matrix_world = g.T @ tr(self.at)
        self.pipe.matrix_world = P if pipe is None else pipe
        self.F = self.f.root.matrix_world
        self.eye = self.f.root.matrix_world @ Vector((0, -0.10, 0.01))


def K_disc(name, r, m, par):
    return D.loft(name, [[(C(a) * q, S(a) * q, 0.0) for a in [2 * PI * i / 16 for i in range(16)]] for q in (r, r * 0.5, 0.0001)], m, par, cap=False)


# ---------------------------------------------------------------- rats
class Rats:
    """n rats that share four meshes, one for every quarter of a leap."""

    def __init__(self, m, n):
        self.me = []
        for k in range(4):
            f = 2 * PI * k / 4
            e = H.empty("r_e")
            st = 1 + 0.10 * S(f)
            rows = []
            for u, w, h, z in ((0.0, 0.004, 0.004, 0.028), (0.03, 0.009, 0.009, 0.031), (0.10, 0.017, 0.017, 0.037), (0.19, 0.021, 0.022, 0.042), (0.28, 0.021, 0.022, 0.042), (0.42, 0.027, 0.028, 0.043), (0.62, 0.034, 0.036, 0.046), (0.80, 0.034, 0.037, 0.045), (0.93, 0.020, 0.024, 0.040), (1.0, 0.005, 0.006, 0.038)):
                arch_ = 0.012 * S(f) * S(PI * u)
                rows.append([(C(a) * w, (-0.110 + 0.215 * u) * st, z + arch_ + S(a) * h) for a in [2 * PI * i / 20 for i in range(20)]])
            D.loft("r_b", rows, m["rat"], e)
            for s in (-1, 1):
                D.loft("r_ear", [[(s * (0.015 + 0.010 * C(a) * q), -0.072 * st + 0.004 * (1 - q), 0.062 + 0.011 * S(a) * q) for a in [2 * PI * i / 16 for i in range(16)]] for q in (1.0, 0.5, 0.01)], m["rattail"], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0015
                lathe("r_eye", [(0.0001, 0.0032), (0.0024, 0.0020), (0.0032, 0), (0.0024, -0.0020), (0.0001, -0.0032)], m["bead"], e, (s * 0.0150, -0.0845 * st, 0.046), 10)
                for y0, ph, ln in ((-0.050, 0.0, 0.030), (0.060, PI, 0.040)):
                    a = 0.75 * S(f + ph + 0.4 * s)
                    p0 = Vector((s * 0.022, y0 * st, 0.032))
                    p1 = p0 + Vector((s * 0.004, -S(a) * ln, -0.024))
                    D.tube("r_leg", [p0, p0.lerp(p1, 0.6) + Vector((s * 0.003, 0.004, 0)), p1, p1 + Vector((0, -0.016, -0.003))], 0.0052, m["rat"], e)
            P = [Vector((0.016 * S(f + 3.2 * u) * u, 0.100 * st + 0.190 * u, 0.036 - 0.024 * min(1, u * 1.6) + 0.004 * S(f + 5 * u) * u)) for u in np.linspace(0, 1, 14)]
            D.tube("r_tail", P, 0.0038, m["rattail"], e)
            self.me.append(fuse(e, f"r_mesh{k}"))
        self.o = []
        for i in range(n):
            o = bpy.data.objects.new("r_rat", self.me[i % 4])
            bpy.context.scene.collection.objects.link(o)
            self.o.append(o)
        q = np.random.default_rng(6)
        self.r = q.random((n, 6))
        self.n = n
        self.hide()

    def hide(self, a=0):
        for o in self.o[a:]:
            o.matrix_world, o.hide_render, o.hide_viewport = FAR, True, True

    def put(self, i, p, heading, t, run=1.0, s=1.0, pitch=0.0):
        o = self.o[i]
        o.hide_render = o.hide_viewport = False
        k = 3.6 * t + self.r[i, 5]
        o.data = self.me[int(k * 4) % 4] if run else self.me[0]
        s *= 0.85 + 0.45 * self.r[i, 4]
        o.matrix_world = tr(Vector(p) + Vector((0, 0, 0.020 * run * max(0, S(2 * PI * k)) * s))) @ rot(math.radians(heading), 4, "Z") @ rot(pitch, 4, "X") @ Matrix.Scale(s, 4)


# ---------------------------------------------------------------- the river, and the hill
def wood(rng, m, n=7):
    """A round tree: a trunk and clumps of leaves. One mesh."""
    e = H.empty("w_e")
    D.tube("w_t", [Vector((0, 0, -0.2)), Vector((0.05, 0, 1.4)), Vector((0.0, 0.05, 3.2))], 0.20, m["bark"], e)
    for _ in range(n):
        o = bpy.data.objects.new("w_c", D.rock_mesh(rng, m["leaf"], 0.9))
        bpy.context.scene.collection.objects.link(o)
        o.parent, o.location = e, (rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2), rng.uniform(3.0, 5.0))
        o.scale = [rng.uniform(1.0, 1.7)] * 3
    return fuse(e, "w_tree")


class River:
    """A bank and brown-green water, seen mostly from above. The bank slopes to the water at y = 0; the river lies beyond."""

    def __init__(self, m, rng):
        n0 = set(bpy.data.objects)
        self.edge = lambda x: 0.35 * np.sin(x * 0.55) + 0.16 * np.sin(x * 1.7 + 1)
        self.h = lambda x, y: np.where(y < self.edge(x), 0.05 * V.nz(x * 0.9, y * 0.9, 1.0) + 0.42 * np.clip((self.edge(x) - y) / 1.6, 0, 1) ** 0.7 - 0.10, -0.10 - 0.5 * np.clip(y - self.edge(x), 0, 2))

        def f(u, v):
            x, y = -14 + 28 * u, -16 + 19 * v
            return QX + x, y, self.h(x, y)
        g = V.grid("v_bank", 220, 170, f, m["grass"])
        w = V.grid("v_water", 200, 200, lambda u, v: (QX - 16 + 32 * u, -1.6 + 30 * v, -0.085 + 0.010 * V.nz(u * 40, v * 60, 1.0) + 0.006 * np.sin(v * 160 + 6 * np.sin(u * 20))), m["river"])
        tf = D.tuft(rng, m["blade"], 16, 0.30, 0.5)
        sp = []
        for _ in range(1500):
            x, y = rng.uniform(-9, 9), rng.uniform(-9, 0.15)
            if abs(x - 0.2) < 1.15 or y > float(self.edge(np.array([x]))[0]):
                continue
            sp.append((QX + x, y, float(self.h(np.array([x]), np.array([y]))[0]) - 0.01, rng.uniform(0.5, 1.15), rng.uniform(0, 360)))
        W.scatter("v_tuft", tf, sp)
        V.grid("v_path", 14, 90, lambda u, v: (QX + 0.2 + 1.10 * (2 * u - 1) * (1 + 0.12 * np.sin(v * 21)), -15.8 + 16.0 * v, self.h(0.2 + 1.10 * (2 * u - 1) * (1 + 0.12 * np.sin(v * 21)), -15.8 + 16.0 * v) + 0.012 - 0.05 * (2 * u - 1) ** 6), m["path"])
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type != "EMPTY"]
        self.g = (g, w)
        rr = []
        for k in range(26):                                     # rings where something went under
            o = D.loft("v_ring", [[(C(a) * q, S(a) * q, z) for a in [2 * PI * i / 40 for i in range(40)]] for q, z in ((0.92, 0.0), (0.97, 0.010), (1.0, 0.012), (1.04, 0.009), (1.10, 0.0))], m["river"], None, cap=False)
            rr.append((o, rng.uniform(-1.1, 1.3), rng.uniform(0.45, 1.5), rng.random()))
        self.rings = rr
        self.show(False)

    def show(self, on, t=0.0):
        show(self.obs, on), show([q[0] for q in self.rings], on)
        if on:
            for o, x, y, ph in self.rings:
                u = (t * 0.9 + ph) % 1.0
                o.matrix_world = tr((QX + x, y + 0.25, -0.080)) @ Matrix.Diagonal((0.04 + 0.42 * u, 0.04 + 0.42 * u, 1.0 - 0.9 * u, 1))


class Hill:
    """Koppen: a green hill in two halves. open: how far they have moved apart (metres, each)."""
    Y0 = 9.0                                                    # where its foot is on the path

    def __init__(self, m, rng):
        n0 = set(bpy.data.objects)

        def H_(x, y):
            r2 = (x / 15.0) ** 2 + ((y - 24) / 15.5) ** 2
            top = 9.5 * np.clip(1 - r2, 0, 1) ** 0.75
            return top + 0.35 * V.nz(x * 0.35, y * 0.35, 1.0) * np.clip(top, 0, 1) - 0.12
        self.H = H_
        V.grid("i_field", 160, 200, lambda u, v: (HX - 40 + 80 * u, -34 + 110 * v, 0.10 * V.nz(u * 26, v * 34, 1.0) - 0.02), m["grass"])
        V.grid("i_path", 10, 160, lambda u, v: (HX + self.px(-33 + 42.5 * v) + 1.35 * (2 * u - 1) * (1 + 0.1 * np.sin(v * 40)), -33 + 42.5 * v, 0.10 * V.nz(((HX + self.px(-33 + 42.5 * v) + 1.35 * (2 * u - 1)) - HX + 40) / 80 * 26, 42.5 * v / 110 * 34 + 0.31, 1.0) * 0 + 0.105 - 0.09 * (2 * u - 1) ** 6), m["path"])
        self.half = []
        r = random.Random(3)
        for s in (-1, 1):
            e = H.empty("i_half")
            g = V.grid("i_hill", 90, 150, lambda u, v: (s * 16.0 * u ** 1.25, 8.0 + 32 * v, H_(s * 16.0 * u ** 1.25, 8.0 + 32 * v)), m["grass"])
            g.parent = e
            rows = []                                           # the face where it is torn
            for k in range(150):
                y = 8.0 + 32 * k / 149
                top = float(H_(np.array([0.0]), np.array([y]))[0])
                rows.append([(s * (0.10 * V.nz(np.array([y * 1.6]), np.array([z_ * top * 1.6 + 5]), 1.0)[0] * (1 - z_ ** 8) + 0.0), y, -0.3 + (top + 0.3) * z_) for z_ in np.linspace(0, 1, 26)])
            D.loft("i_cut", rows, m["rock"], e, cap=False, closed=False)
            sp = []
            tf = D.tuft(rng, m["blade"], 14, 0.34, 0.5)
            for _ in range(1100):
                x, y = s * rng.uniform(0.1, 9), rng.uniform(8.6, 22)
                z = float(H_(np.array([x]), np.array([y]))[0])
                if z > 0.05:
                    sp.append((x, y, z - 0.02, rng.uniform(0.7, 1.5), rng.uniform(0, 360)))
            q = W.scatter("i_tuft", tf, sp)
            q.parent = e
            self.half.append(e)
        bx("i_dark", (HX, 26, 3.4), (9.0, 0.1, 10.6), m["inside"], None, 0)
        bx("i_darkf", (HX, 19.5, 0.13), (7.0, 13.4, 0.02), m["inside"], None, 0)
        sp = []
        tf = D.tuft(rng, m["blade"], 16, 0.26, 0.5)
        for _ in range(3800):
            x, y = rng.uniform(-13, 13), rng.uniform(-26, 9.5)
            if abs(x - self.px(y)) < 1.45:
                continue
            sp.append((HX + x, y, 0.0, rng.uniform(0.6, 1.4), rng.uniform(0, 360)))
        W.scatter("i_tuftf", tf, sp)
        for nm, mt in (("daisy", "daisy"), ("corn", "corn")):
            o = D.rock_mesh(rng, m[mt], 0.5)
            W.scatter("i_" + nm, o, [(HX + (q := rng.uniform(-7, 7)) + (1.6 if q > 0 else -1.6), rng.uniform(-24, 8), rng.uniform(0.18, 0.32), rng.uniform(0.018, 0.034), 0) for _ in range(500)])
        t = wood(rng, m)
        W.scatter("i_tree", t, [(HX + s * rng.uniform(9, 26), rng.uniform(4, 34), 0.0, rng.uniform(0.8, 1.5), rng.uniform(0, 360)) for s in (-1, 1) for _ in range(16)])
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type != "EMPTY"]
        self.show(False)

    @staticmethod
    def px(y):
        return 1.5 * np.sin((np.asarray(y) - 9.0) * 0.16) * np.clip((9.0 - np.asarray(y)) / 8, 0, 1)

    def show(self, on, gap=0.0):
        show(self.obs, on)
        for s, e in zip((-1, 1), self.half):
            e.location = (HX + s * gap, 0, 0)


# ---------------------------------------------------------------- who sat on the step, and who sits there now
class Sitter:
    """A child or an old man, sitting. The origin lies on the seat under him; he looks towards -Y. knee: how high his knees are."""

    def __init__(self, m, name, old=False, hair="mid", tunic=(0.215, 0.190, 0.145), k=0.86, foot=0.17, style="boy"):
        self.old, self.k, self.name = old, k, name
        r = self.root = H.empty(name)
        cl = m["shawl"] if old else m["kid"]
        n0 = set(bpy.data.objects)
        kz = 0.33 - foot / k                                    # height of the knees above the seat
        ky = -math.sqrt(max(0.01, 0.33 ** 2 - (kz - 0.07) ** 2)) - 0.02
        w = 1.12 if old else 1.0
        cloth(name + "_top", [(-0.005, 0.150 * w, 0.120, 0, 0.005), (0.06, 0.154 * w, 0.126, 0, 0.0), (0.20, 0.140 * w, 0.106, 0, -0.010), (0.36, 0.152 * w, 0.102, 0, -0.018), (0.44, 0.146 * w, 0.090, 0, -0.016), (0.49, 0.097 * w, 0.074, 0, -0.010), (0.527, 0.060, 0.060, 0, -0.008)], cl, r, 0.005, 80, 44, 7)
        cloth(name + "_neck", [(0.480, 0.062, 0.060, 0, -0.008), (0.500, 0.084, 0.080, 0, -0.010), (0.530, 0.070, 0.068, 0, -0.008), (0.542, 0.056, 0.056, 0, -0.008)], m["shawl"] if old else m["linen"], r, 0.003, 40, 12)
        rows = []                                               # what lies over his lap
        for u in np.linspace(0, 1, 26):
            y, z = -0.03 + (ky - 0.035 + 0.03) * u, 0.085 + (kz - 0.02 - 0.085) * u
            hw, hh = 0.158 * w + 0.004 * u, 0.082 - 0.006 * u - 0.05 * max(0, u - 0.93) / 0.07
            rows.append([(C(a) * hw * (1 + 0.02 * S(9 * a + 5 * u)), y, z + S(a) * hh * (1 + 0.10 * abs(C(a)) * (S(a) > 0)) - 0.022 * (S(a) > 0) * S(a) * max(0, 1 - (C(a) / 0.35) ** 2)) for a in [2 * PI * i / 70 for i in range(70)]])
        D.loft(name + "_lap", rows, cl, r)
        if old:                                                 # his coat reaches to his ankles
            cloth(name + "_skirt", [(kz - 0.30, 0.185, 0.095, 0, ky - 0.045), (kz - 0.28, 0.187, 0.097, 0, ky - 0.045), (kz - 0.10, 0.178, 0.080, 0, ky - 0.018), (kz + 0.03, 0.172, 0.058, 0, ky + 0.008), (kz + 0.045, 0.150, 0.030, 0, ky + 0.012)], cl, r, 0.006, 90, 30, 8)
        a, b = zip(*[leg(m, s, name + "l") for s in (-1, 1)])
        for i, s in enumerate((-1, 1)):
            o = bpy.data.objects.new(name + "_shin", b[i])
            bpy.context.scene.collection.objects.link(o)
            o.parent, o.location, o.color = r, (s * 0.082, ky, kz), (0.095, 0.100, 0.110, 1)
        self.neck = H.empty(name + "_n", r, (0, -0.022, 0.640))
        if old:
            self.neck.scale = (0.90, 0.90, 0.96)
            self.neck.location.z = 0.662
            self.h = RU.Head(name + "h", "gramps", m, m["skold"], self.neck, m["blue"], m["white"], 9, True, True)
            beard(self.h, m["white"])
        else:
            self.neck.scale = (0.94, 0.94, 1.02)
            self.h = KidHead(name + "h", m, self.neck, hair, style, "blue")
        for o in fam(r):
            if not old and o.type != "EMPTY" and o.name.startswith((name + "_top", name + "_lap")):
                o.color = (*tunic, 1)
        self.A = 0.232 if old else 0.212
        self.sl = [Z_Sleeve(f"{name}_sl{q}", cl, [(0, 0.012), (0.03, 0.036 * w), (0.08, 0.050 * w), (0.45, 0.046 * w), (0.90, 0.042 * w), (1, 0.046 * w)], 40, 34, 0.09) for q in range(2)]
        if not old:
            for q in self.sl:
                q.o.color = (*tunic, 1)
        self.hands = [B.Hand(f"{name}_hd{s}", m["skold"] if old else m["sky"], m["nail"], s=s, size=0.98 if old else 0.80, thin=0.92 if old else 1.0, knob=0.16 if old else 0.02) for s in (-1, 1)]
        self.kn = [Vector((s * 0.095, ky + 0.050, kz + 0.075)) for s in (-1, 1)]
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type != "EMPTY"]
        self.hide()

    def hide(self):
        self.root.matrix_world = FAR
        show(self.obs, False)
        for h in self.hands:
            h.place()

    def pose(self, M, hands=(None, None), curl=((0.42, 0.45, 0.5, 0.55), 0.3), lean=0.0, breath=0.0, **face):
        """hands: matrices of the wrists in the world, None = on his knee."""
        show(self.obs, True)
        k = self.k
        self.root.matrix_world = G = M @ rot(lean, 4, "X") @ Matrix.Diagonal((k * (1 + breath), k * (1 + breath), k, 1))
        self.h.set(**face)
        R = M.to_3x3().normalized()
        for i, s in enumerate((-1, 1)):
            sh = G @ Vector((s * 0.130, -0.010, 0.432))
            h = hands[i]
            if h is None:
                h = B.grip(G @ (self.kn[i] + Vector((s * 0.004, 0.070, 0.030))), R @ Vector((-s * 0.10, -0.90, -0.30)), R @ Vector((0, 0.25, -1)))
            q, back = h.translation.copy(), (h.to_3x3() @ Vector((0, 0, 1))).normalized()
            v = q - sh
            if v.length > 2 * self.A * k * 0.985:
                q = sh + v.normalized() * 2 * self.A * k * 0.985
                h = h.copy()
                h.translation = q
            self.sl[i].set(sh, Z_elbow(sh, q, self.A * k, R @ Vector((s * 0.65, 0.35, -0.65))), q + back * 0.004, R @ Vector((0, -1, 0)))
            c = curl[i] if isinstance(curl[0][0], (tuple, list)) else curl
            self.hands[i].set(*c)
            self.hands[i].place(h)


def beard(h, m, seed=4):
    """A short white beard along the jaw and over the lip."""
    q = np.random.default_rng(seed)
    L, W_ = [], []
    for i in range(5200):
        lip = False                                             # old men here keep the lip bare
        a = q.uniform(-1.45, 1.45)
        if lip:
            x, z = q.uniform(-0.025, 0.025), -0.0475 + q.normal() * 0.0022
            z -= 60 * x * x * 0.10
        else:
            x = 0.066 * S(a)
            z = -0.118 + 0.085 * (1 - C(a)) + q.uniform(-0.012, 0.030 - 0.012 * C(a))
            if abs(x) < 0.030 and z > -0.080:
                continue
        p, n_, _, _ = h.tree.ray_cast(Vector((x * 1.0, -0.3, z)), Vector((0, 1, 0)))
        if p is None or p.y > 0.03:
            continue
        ln = (0.011 if lip else 0.026) * q.uniform(0.7, 1.25)
        dx = (0.62 * (1 if x > 0 else -1) if lip else 0.10 * S(a)) + 0.18 * q.normal()
        g = [tuple(p + Vector((dx * ln * u, -0.0015 - 0.0060 * S(PI * 0.6 * u) * (0.5 if lip else 1.0), -ln * u * (0.75 if lip else 1.0)))) for u in np.linspace(0, 1, 9)]
        L.append(g), W_.append(q.uniform(0.0004, 0.0008))
    h.hair.append(RU.strands(h.name + "_beard", L, W_, m, h.head))


def Z_Sleeve(*a, **k):
    import gloam as Z
    return Z.Sleeve(*a, **k)


def Z_elbow(*a):
    import gloam as Z
    return Z.elbow(*a)


def small_shoe(m):
    """Her shoe. It looks towards -Y, the sole at z = 0."""
    e = H.empty("s_shoe1")
    rows = [[(C(t) * w * (1 - 0.12 * max(0, -S(t))), yc + S(t) * d, z) for t in [2 * PI * i / 60 for i in range(60)]] for z, w, d, yc in ((0.0, 0.038, 0.100, -0.042), (0.014, 0.042, 0.106, -0.044), (0.040, 0.040, 0.094, -0.036), (0.056, 0.0405, 0.076, -0.021), (0.070, 0.041, 0.058, -0.007), (0.071, 0.036, 0.053, -0.007), (0.050, 0.034, 0.066, -0.018), (0.020, 0.032, 0.080, -0.030))]
    D.loft("s_shoe1b", rows, m["shoe"], e)
    D.tube("s_shoe1t", [Vector((-0.040, -0.028, 0.052)), Vector((-0.024, -0.048, 0.068)), Vector((0.0, -0.054, 0.073)), Vector((0.024, -0.048, 0.068)), Vector((0.040, -0.028, 0.052))], 0.0055, m["shoe"], e)
    return e


def whistle(m):
    """A child's whistle of elder wood. The origin at the lips, it runs down -Z."""
    e = H.empty("s_whis")
    lathe("s_whisb", [(0.002, 0.003), (0.0070, 0.001), (0.0085, -0.012), (0.0088, -0.060), (0.0092, -0.128), (0.0070, -0.130), (0.0060, -0.100)], m["pipe"], e, (0, 0, 0), 28)
    for z in (-0.050, -0.068, -0.086, -0.104):
        K_disc("s_whish", 0.0030, m["inside"], e).matrix_local = tr((0, -0.0092, z)) @ rot(PI / 2, 4, "X")
    return e


class Mayor:
    """A dark blue robe with fur, a chain, a purse. Never his face."""
    K = 1.12

    def __init__(self, m):
        n0 = set(bpy.data.objects)
        g = self.g = BL.Gent(dict(m, shirtw=m["fur"], brass=m["gold"]), "s_may", self.K, "robe", "robe", "dk", 0.0, 9)
        for o in [o for o in fam(g.head) if o != g.head] + [o for o in fam(g.root) if o.name.startswith(("l_pocket", "l_button", "l_collar"))]:
            bpy.data.objects.remove(o)
        r = g.root
        front = lambda x, z: -0.138 * math.sqrt(max(0.05, 1 - (x / 0.196) ** 2)) - 0.10 * max(0, 0.86 - z)    # noqa: E731
        bx("s_inner", (0, -0.08, 0.66), (0.20, 0.06, 0.46), m["robe"], r, 0.02)
        for s in (-1, 1):                                       # fur down the front, and a wide collar of it
            rows = []
            for z in np.linspace(0.46, 1.17, 60):
                rows.append([(s * (0.022 + 0.058 * u), front(s * (0.022 + 0.058 * u), z) - 0.006 - 0.024 * S(PI * u) ** 0.7 + 0.004 * noise.noise((u * 3, z * 30, s)), z) for u in np.linspace(0, 1, 12)])
            D.loft("s_furf", rows, m["fur"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.01
        rows = []
        for u in np.linspace(0, 1, 24):
            rows.append([(C(a) * (0.060 + 0.150 * u ** 0.7) * (1 + 0.02 * S(17 * a) * u), S(a) * (0.058 + 0.105 * u ** 0.62) * (1 + 0.02 * S(17 * a) * u) + 0.004, 1.352 - 0.175 * u ** 1.9 + 0.020 * S(PI * min(1, u * 1.15)) - 0.02 * u * max(0, -S(a))) for a in [2 * PI * i / 100 for i in range(100)]])
        D.loft("s_furc", rows, m["fur"], r, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.018
        P = [Vector((0.150 * C(a), 0, 1.190 - 0.165 * S(a) ** 0.9)) for a in np.linspace(0.05, PI - 0.05, 40)]
        for i, q in enumerate(P):
            o = lathe("s_chain", [(0.0050, 0.0028), (0.0100, 0.0), (0.0050, -0.0028)], m["gold"], r, (q.x, front(q.x, 1.1) - 0.034 - 0.012 * (abs(q.x) > 0.10), q.z), 14)
            o.rotation_euler = (PI / 2, 0.5 * (i % 2), 0)
        lathe("s_medal", [(0.001, 0.004), (0.026, 0.004), (0.030, 0.0), (0.026, -0.004), (0.001, -0.004)], m["gold"], r, (0, -0.180, 1.005), 30).rotation_euler.x = PI / 2
        for i, h in enumerate(g.hands):
            for o in fam(h.root):
                if o.type == "MESH" and "sleeve" not in o.name:
                    for k, q in enumerate(o.data.materials):
                        o.data.materials[k] = m["nail"] if "nail" in q.name else m["skinp"]
            D.loft("s_fcuff", [[(C(a) * q * (1 + 0.03 * S(11 * a)), S(a) * q * 0.94, z) for a in [2 * PI * j / 50 for j in range(50)]] for z, q in ((-0.045, 0.040), (-0.040, 0.058), (-0.065, 0.066), (-0.105, 0.064), (-0.115, 0.046))], m["fur"], h.root)
        self.ring = B.torus("s_ring", 0.0105, 0.0026, 0.020, m["gold"], g.hands[0].root) if False else None
        p = self.purse = H.empty("s_purse")
        rows = []
        for u in np.linspace(0, 1, 40):
            z = -0.150 + 0.190 * u
            q = float(np.interp(u, (0, 0.05, 0.25, 0.50, 0.72, 0.78, 0.84, 1.0), (0.004, 0.040, 0.064, 0.058, 0.030, 0.021, 0.026, 0.044)))
            rows.append([(C(a) * q * (1 + (0.05 + 0.16 * max(0, u - 0.55)) * S(11 * a + 1.5 * S(5 * u))), S(a) * q * 0.82 * (1 + (0.05 + 0.16 * max(0, u - 0.55)) * S(11 * a + 1.5 * S(5 * u))), z) for a in [2 * PI * i / 90 for i in range(90)]])
        D.loft("s_purseb", rows, m["purse"], p)
        for k in range(3):
            B.torus("s_cord", 0.0225, 0.0024, -0.003 + 0.005 * k, m["belt"], p)
        for s in (-1, 1):
            D.tube("s_cord", [Vector((s * 0.022, -0.010, 0.0)), Vector((s * 0.034, -0.030, -0.020)), Vector((s * 0.036, -0.040, -0.070))], 0.0022, m["belt"], p)
        self.hide()

    def hide(self):
        self.g.hide()
        self.purse.matrix_world = FAR

    def pose(self, M, hands=(None, None), purse=None, curl=None, **kw):
        self.g.pose(M, hands=hands, **kw)
        for i, c in enumerate(curl or ()):
            if c:
                self.g.hands[i].set(*c)
        self.purse.matrix_world = purse if purse is not None else FAR


# ---------------------------------------------------------------- the bell, and the bread
class Bell:
    """The church bell in its arch, seen from below. set(angle)."""
    X = 400.0

    def __init__(self, m):
        n0 = set(bpy.data.objects)
        r = H.empty("b_root", None, (self.X, 0, 0))
        for y in (0.0, 2.4):
            arch("b_wall", -3.4, 3.4, 6.0, 2.7, 1.7, m["wallst"], r, 0.55, y)
        for k in range(11):
            a = PI * k / 10
            o = bx("b_vou", (1.49 * C(a), -0.03, 1.7 + 1.49 * S(a)), (0.30, 0.12, 0.40), m["sill"], r, 0.02)
            o.rotation_euler.y = PI / 2 - a
        bx("b_sill", (0, 0.1, -0.12), (3.6, 1.2, 0.26), m["sill"], r, 0.03)
        bx("b_beam", (0, 1.35, 2.42), (6.0, 0.20, 0.22), m["tb0"], r, 0.02)
        e = self.e = H.empty("b_sw", r, (0, 1.35, 2.25))
        met = BI._metal(D.mat("s_bronze", (0.200, 0.165, 0.110), 0.42, (0.085, 0.100, 0.080), 9, 0.15), 0.95)
        lathe("b_bell", [(0.02, -0.16), (0.13, -0.17), (0.215, -0.23), (0.245, -0.36), (0.275, -0.60), (0.330, -0.80), (0.430, -0.96), (0.475, -1.03), (0.470, -1.06), (0.430, -1.06), (0.395, -1.00), (0.300, -0.82), (0.245, -0.60), (0.21, -0.36), (0.02, -0.30)], met, e, (0, 0, 0), 72)
        for z, q in ((-0.40, 0.254), (-0.44, 0.260), (-0.88, 0.385)):
            B.torus("b_rim", q, 0.008, z, met, e, 1.0)
        bx("b_head", (0, 0, 0.0), (1.05, 0.22, 0.26), m["tb1"], e, 0.03)
        for x in (-0.12, 0.12):
            D.tube("b_strap", [Vector((x, 0, 0.14)), Vector((x, -0.115, 0.0)), Vector((x * 0.6, -0.05, -0.19))], 0.018, m["iron"], e)
        c = self.c = H.empty("b_cl", e, (0, 0, -0.30))
        D.tube("b_clap", [Vector((0, 0, 0)), Vector((0, 0, -0.62))], 0.020, m["iron"], c)
        lathe("b_clapb", [(0.002, 0.075), (0.05, 0.05), (0.068, 0.0), (0.05, -0.05), (0.02, -0.10), (0.002, -0.12)], m["iron"], c, (0, 0, -0.66), 24)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type != "EMPTY"]
        show(self.obs, False)

    def set(self, on, t=0.0, k=1.0):
        show(self.obs, on)
        a = 0.80 * k * S(2 * PI * t / 1.9)
        self.e.rotation_euler.y = a
        self.c.rotation_euler.y = -0.55 * k * S(2 * PI * t / 1.9 - 0.7)


class Table:
    """A kitchen in the morning: a table, a loaf that is moving."""

    def __init__(self, m, rng):
        n0 = set(bpy.data.objects)
        r = H.empty("t_root", None, (IX, 0, 0))
        T = self.top = 0.78
        BI.slabs("t_top", [(tr((0, -0.36 + 0.182 * k, T - 0.025)), (2.6, 0.178, 0.05)) for k in range(5)], m["tabx"], r, 0.003, 3)
        for x in (-1.1, 1.1):
            for y in (-0.32, 0.32):
                bx("t_leg", (x, y, 0.36), (0.09, 0.09, 0.73), m["timz"], r, 0.01)
        bx("t_apr", (0, -0.36, T - 0.10), (2.3, 0.04, 0.10), m["timx"], r, 0.006)
        bx("t_wall", (0, 1.85, 1.6), (7, 0.1, 3.4), m["pl0"], r, 0)
        BI.slabs("t_tim", [(tr((x, 1.79, 1.6)), (0.17, 0.10, 3.4)) for x in (-1.5, 0.15, 1.7)] + [(tr((0, 1.785, 1.05)), (7, 0.09, 0.15)), (tr((-0.68, 1.79, 2.0)) @ rot(0.9, 4, "Y"), (2.2, 0.08, 0.13))], m["tb0"], r, 0.006, 5)
        bx("t_shelf", (-0.4, 1.62, 1.42), (2.4, 0.26, 0.035), m["tabx"], r, 0.004)
        bx("t_floor", (0, 0, -0.03), (8, 5, 0.06), m["flag"], r, 0)
        for x, h, q in ((-1.15, 0.24, 0.085), (-0.80, 0.18, 0.10), (-0.35, 0.28, 0.08), (0.05, 0.16, 0.095), (0.42, 0.22, 0.08)):
            lathe("t_crock", [(q * 0.62, 0.0), (q * 0.95, h * 0.25), (q, h * 0.5), (q * 0.7, h * 0.82), (q * 0.55, h * 0.92), (q * 0.62, h), (q * 0.5, h)], m["crock"], r, (x, 1.60, 1.438), 40)
        def loaf(u, v):                                          # noqa: E301
            a, b = 2 * PI * u, PI * v
            x, y, z = 0.215 * np.cos(a) * np.sin(b), 0.150 * np.sin(a) * np.sin(b), np.cos(b)
            z = np.where(z > 0, 0.105 * z, 0.030 * z)
            k = 1 + 0.05 * V.nz(np.cos(a) * np.sin(b) * 2 + 9, np.sin(a) * np.sin(b) * 2, 1.3, 2)
            cut = 0.010 * np.exp(-(((x * 0.8 + y * 0.5) % 0.085 - 0.042) / 0.007) ** 2) * (z > 0.055)
            return x * k, y * k, z * k - cut + 0.030
        o = self.loaf = V.grid("t_loaf", 160, 70, loaf, m["crust"])
        o.parent, o.location = r, (0.0, -0.05, T)
        self.at = Vector((IX - 0.03, -0.05 - 0.140, T + 0.055))  # the hole in its side
        rows = []
        for j, (q, y) in enumerate(((0.052, 0.012), (0.047, -0.010), (0.038, -0.012), (0.034, 0.02), (0.030, 0.06), (0.002, 0.08))):
            rows.append([(C(a) * q * (1 + 0.10 * S(5 * a + j) + 0.05 * S(11 * a)), y + 0.003 * S(7 * a), S(a) * q * 0.86 * (1 + 0.08 * S(6 * a + 2 * j))) for a in [2 * PI * i / 50 for i in range(50)]])
        q = D.loft("t_hole", rows[:4], m["crumb"], r, cap=False)
        q.location = self.at - Vector((IX, 0, 0))
        q = D.loft("t_holed", rows[3:], m["inside"], r, cap=False)
        q.location = self.at - Vector((IX, 0, 0))
        lathe("t_cheese", [(0.002, 0.0), (0.125, 0.0), (0.135, 0.02), (0.135, 0.075), (0.125, 0.092), (0.002, 0.094)], m["hide"], r, (0.42, 0.10, T), 60)
        lathe("t_bowl", [(0.045, 0.0), (0.085, 0.02), (0.115, 0.065), (0.110, 0.066), (0.080, 0.028), (0.002, 0.014)], m["crock"], r, (-0.43, 0.06, T), 50)
        r_ = random.Random(4)
        for k in range(70):                                     # crumbs
            a, d = r_.uniform(0, 2 * PI), r_.uniform(0.15, 0.33)
            q = bpy.data.objects.new("t_crumb", D.rock_mesh(r_, m["crumb"], 0.6)) if k < 6 else bpy.data.objects.new("t_crumb", bpy.data.objects[f"t_crumb.{k % 6:03d}" if k % 6 else "t_crumb"].data)
            bpy.context.scene.collection.objects.link(q)
            q.parent, q.location, q.scale = r, (C(a) * d * 1.2 - 0.03, -0.12 + S(a) * d * 0.6, T + 0.003), [r_.uniform(0.003, 0.008)] * 3
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type != "EMPTY"]
        show(self.obs, False)

    def set(self, on, shake=0.0):
        show(self.obs, on)
        self.loaf.rotation_euler = (0.02 * shake, 0.03 * shake, 0.02 * shake)

"""EP100: the hill that lends. x = 0 the hill: a stone on a little terrace (z = 0), the valley lies towards -y. x = HX our house. x = WX the wedding table. Metres.
Blue, the thin cobalt line on white, belongs to the hill. Nothing of ours is blue."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import bazyl as BZL
import belle as BL
import bengal as B
import birch as BI
import biscuit as BC
import breizh as BZ
import car as K
import detail as D
import eire as E
import ginkgo as GK
import gott as GT
import gumnut as GN
import hag as H
import haricot as HC
import marche as MC
import ruban as RU
import salar as SA
import savon as SV
import skogs as SK
import station as Q
import tangren as TG
import umi as U
import varde as VD
import village as V
import vitrine as VI
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
FAR = tr((0, 0, -300))
HX, WX = 400.0, 800.0
DOOR = V3((2.05, 3.55, 0.0))                                    # where a door stands in the hillside when the hill has borrowed one
KNOCK = V3((0.03, -0.222, 0.985))                               # the hollow that knuckles have worn into the stone
RP = 0.130                                                      # a plate: its radius


# ---------------------------------------------------------------- materials
def china(name, col=(0.800, 0.815, 0.830), rough=0.10, bump=0.0):
    """Glazed white: a hard shine over something soft."""
    m = D.mat(name, col, 0.45, tuple(0.96 * c for c in col), 14, bump)
    p = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs
    p["Coat Weight"].default_value, p["Coat Roughness"].default_value, p["Subsurface Weight"].default_value = 1.0, rough * 0.4, 0.0
    p["Specular IOR Level"].default_value = 0.6
    return m


def mats():
    m = BC.mats()
    n, g, met = D.mat, Q.gloss, BI._metal
    p = lambda q: next(x for x in q.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs    # noqa: E731
    # what belongs to the hill
    m["dr_hill"], m["dr_ours"] = SV.picture("dr_hill", "plates_hill.jpg", "object", 0.270, 0.16, False, 1.0), SV.picture("dr_ours", "plates_ours.jpg", "object", 0.270, 0.30, False, 0.6)
    m["dr_china"], m["dr_cob"] = china("dr_china"), china("dr_cob", (0.012, 0.055, 0.430))
    m["dr_bisque"] = n("dr_bisque", (0.700, 0.640, 0.560), 0.9, (0.620, 0.560, 0.480), 90, 0.25)
    m["dr_glue"] = g(n("dr_glue", (0.520, 0.250, 0.030), 0.18, (0.420, 0.190, 0.020), 60, 0.2), 0.12, 0.6)
    m["dr_cskin"], m["dr_cheek"] = china("dr_cskin", (0.830, 0.810, 0.800)), china("dr_cheek", (0.780, 0.420, 0.400))
    m["dr_chair"] = china("dr_chair", (0.014, 0.060, 0.420), 0.14)
    m["dr_cknit"] = VD.stripes("dr_cknit", ((0.800, 0.810, 0.825), (0.800, 0.810, 0.825), (0.018, 0.075, 0.450)), 0.105, "Z", 0.10, 0.003, "Object")
    p(m["dr_cknit"])["Coat Weight"].default_value, p(m["dr_cknit"])["Coat Roughness"].default_value, p(m["dr_cknit"])["Roughness"].default_value = 1.0, 0.05, 0.4
    m["dr_ciris"] = g(n("dr_ciris", (0.014, 0.070, 0.480), 0.1), 0.05, 0.6)
    # the hill
    m["dr_turf"] = turf("dr_turf")
    m["dr_blade"], m["dr_blade2"] = GN.tonemat("dr_blade", 0.7, 0.2, 0.40), n("dr_blade2", (0.070, 0.140, 0.026), 0.8, (0.045, 0.100, 0.018), 4, 0.1)
    m["dr_stone"] = SA.rockmat("dr_stone", (0.185, 0.175, 0.150), (0.330, 0.315, 0.275), (0.470, 0.430, 0.330), 2.2)
    _worn(m["dr_stone"])
    m["dr_worn"] = g(n("dr_worn", (0.300, 0.285, 0.250), 0.35, (0.240, 0.225, 0.195), 22, 0.08), 0.30, 0.5)
    m["dr_far"], m["dr_hedge"] = n("dr_far", (0.045, 0.080, 0.030), 0.95, (0.070, 0.105, 0.036), 0.10, 0.0), n("dr_hedge", (0.020, 0.042, 0.016), 0.95, (0.012, 0.028, 0.010), 1.2, 0.5)
    m["dr_hwall"], m["dr_hroof"] = n("dr_hwall", (0.460, 0.410, 0.330), 0.95), n("dr_hroof", (0.120, 0.060, 0.036), 0.9, (0.085, 0.044, 0.028), 3, 0.2)
    m["dr_win"], q = V.emit("dr_win", (1.0, 0.62, 0.24), 2.6)
    m["_win"] = q.inputs["Emission Strength"]
    m["dr_dark"] = n("dr_dark", (0.006, 0.006, 0.010), 1.0)
    m["dr_glow"], q = V.emit("dr_glow", (1.0, 0.70, 0.34), 1.6)
    m["_glow"] = q.inputs["Emission Strength"]
    d = m["dr_dew"] = g(n("dr_dew", (0.700, 0.780, 0.820), 0.02), 0.02, 0.9)
    p(d)["Emission Color"].default_value, p(d)["Emission Strength"].default_value = (0.75, 0.88, 1.0, 1), 0.25
    # our house
    m["dr_door"], m["dr_doord"] = g(n("dr_door", (0.620, 0.330, 0.036), 0.45, (0.560, 0.290, 0.030), 6, 0.10), 0.36, 0.45), n("dr_doord", (0.360, 0.180, 0.022), 0.6)
    m["dr_wall"], m["dr_out"] = n("dr_wall", (0.560, 0.470, 0.330), 0.92, (0.510, 0.420, 0.290), 2.5, 0.08), n("dr_out", (0.420, 0.380, 0.310), 0.95, (0.340, 0.310, 0.250), 4, 0.3)
    m["dr_floor"] = BC.boards("dr_floor", (0.270, 0.140, 0.062), (0.180, 0.088, 0.038), 0.14)
    m["dr_wood"], m["dr_woodz"], m["dr_woody"] = (U._wood("dr_wood" + a, (0.330, 0.175, 0.080), (0.215, 0.105, 0.044), a, 2.4, 0.14) for a in "xzy")
    m["dr_trim"] = g(n("dr_trim", (0.560, 0.500, 0.390), 0.5, (0.520, 0.460, 0.350), 9, 0.05), 0.4, 0.4)
    m["dr_slot"], q = V.emit("dr_slot", (0.02, 0.16, 1.0), 0.0)
    m["_slot"] = q.inputs["Emission Strength"]
    q.inputs["Base Color"].default_value = (0.004, 0.005, 0.012, 1)
    m["dr_brass"], m["dr_steel"] = met(n("dr_brass", (0.700, 0.420, 0.120), 0.26), 1.0), met(n("dr_steel", (0.600, 0.560, 0.500), 0.20), 1.0)
    m["dr_seat"] = n("dr_seat", (0.480, 0.330, 0.120), 0.95, (0.380, 0.250, 0.085), 120, 0.5)
    m["chair_"], m["seat_"] = m["dr_woodz"], m["dr_seat"]
    m["dr_rug"] = VD.stripes("dr_rug", ((0.360, 0.120, 0.040), (0.560, 0.420, 0.220), (0.160, 0.150, 0.070)), 0.240, "X", 0.5, 0.004, "Object")
    m["dr_mat"] = n("dr_mat", (0.240, 0.160, 0.080), 0.98, (0.170, 0.110, 0.055), 220, 0.8)
    m["dr_shade"], q = V.emit("dr_shade", (1.0, 0.66, 0.30), 1.6)
    m["_shade"] = q.inputs["Emission Strength"]
    m["dr_glass"], m["dr_glassk"] = Q.pane("dr_glass", 0.12)
    m["dr_mug"] = g(n("dr_mug", (0.110, 0.230, 0.090), 0.3, (0.090, 0.190, 0.075), 9), 0.24, 0.5)
    # the wedding
    m["dr_cloth"] = n("dr_cloth", (0.800, 0.770, 0.700), 0.9, (0.760, 0.730, 0.660), 260, 0.12)
    m["dr_icing"], m["dr_cream"] = g(n("dr_icing", (0.820, 0.760, 0.640), 0.45, (0.790, 0.720, 0.600), 30, 0.10), 0.40, 0.5), g(n("dr_cream", (0.840, 0.740, 0.560), 0.35, (0.800, 0.690, 0.500), 60, 0.25), 0.3, 0.5)
    m["dr_sponge"], m["dr_jam"] = n("dr_sponge", (0.560, 0.330, 0.110), 0.95, (0.440, 0.240, 0.075), 130, 0.6), g(n("dr_jam", (0.420, 0.020, 0.030), 0.15), 0.1, 0.6)
    m["dr_roof"], m["dr_potc"] = n("dr_roof", (0.150, 0.092, 0.070), 0.85, (0.105, 0.064, 0.050), 12, 0.3), n("dr_potc", (0.420, 0.190, 0.105), 0.8, (0.340, 0.150, 0.085), 14, 0.2)
    m["dr_black"], m["dr_rose"] = n("dr_black", (0.030, 0.026, 0.028), 0.6), n("dr_rose", (0.640, 0.200, 0.170), 0.8, (0.520, 0.140, 0.120), 40, 0.3)
    m["dr_bulb"], q = V.emit("dr_bulb", (1.0, 0.70, 0.32), 9.0)
    m["dr_suit"] = n("dr_suit", (0.045, 0.042, 0.040), 0.85, (0.032, 0.030, 0.030), 240, 0.2)
    m["dr_leafc"], m["dr_rosec"] = n("dr_leafc", (0.095, 0.150, 0.055), 0.9, (0.075, 0.120, 0.045), 240, 0.2), n("dr_rosec", (0.480, 0.150, 0.110), 0.9, (0.400, 0.120, 0.090), 240, 0.2)
    m["dr_pea"], m["dr_pot"] = g(n("dr_pea", (0.150, 0.330, 0.045), 0.4), 0.35, 0.5), n("dr_pot", (0.700, 0.500, 0.200), 0.6, (0.620, 0.420, 0.150), 30, 0.2)
    m["dr_leaf"] = n("dr_leaf", (0.050, 0.110, 0.030), 0.8, (0.030, 0.075, 0.020), 9, 0.4)
    # who we are
    m["dr_must"], m["dr_mustd"] = n("dr_must", (0.560, 0.300, 0.030), 0.95, (0.450, 0.230, 0.024), 250, 0.30), n("dr_mustd", (0.330, 0.165, 0.020), 0.95, (0.270, 0.130, 0.016), 260, 0.3)
    m["dr_finn"], m["dr_finnd"] = VD.stripes("dr_finn", ((0.620, 0.540, 0.380), (0.620, 0.540, 0.380), (0.060, 0.200, 0.060)), 0.105, "Z", 0.5, 0.003, "Object"), n("dr_finnd", (0.050, 0.160, 0.050), 0.95, (0.040, 0.130, 0.040), 260, 0.3)
    m["dr_mumw"] = n("dr_mumw", (0.420, 0.115, 0.050), 0.95, (0.340, 0.090, 0.040), 240, 0.3)
    m["dr_cord"], m["dr_frk"] = n("dr_cord", (0.215, 0.120, 0.060), 0.95, (0.165, 0.090, 0.044), 200, 0.4), n("dr_frk", (0.300, 0.120, 0.050), 0.75)
    return m


def turf(name):
    """Short grass, paler where people walk (attribute pth)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    b = nt.nodes["Principled BSDF"]
    tc, n1, n2, r1, at, mx, bp, bn = N("TexCoord"), N("TexNoise"), N("TexNoise"), N("ValToRGB"), N("Attribute"), N("MixRGB"), N("Bump"), N("Math")
    for q, s, d in ((n1, 0.45, 8), (n2, 26.0, 6)):
        L(tc.outputs["Object"], q.inputs["Vector"])
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = s, d
    e = r1.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.34, (0.026, 0.062, 0.013, 1), 0.68, (0.085, 0.145, 0.030, 1)
    bn.operation = "MULTIPLY_ADD"
    L(n2.outputs[0], bn.inputs[0]), L(n1.outputs[0], bn.inputs[2])
    bn.inputs[1].default_value = 0.18
    at.attribute_name = "pth"
    L(bn.outputs[0], r1.inputs[0]), L(at.outputs["Fac"], mx.inputs[0]), L(r1.outputs[0], mx.inputs[1])
    mx.inputs[2].default_value = (0.200, 0.150, 0.075, 1)
    L(mx.outputs[0], b.inputs["Base Color"]), L(n2.outputs[0], bp.inputs["Height"]), L(bp.outputs[0], b.inputs["Normal"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.8, 0.03
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.92, 0.12
    return m


# ---------------------------------------------------------------- plates
def _prof(r):
    """The height of a plate's upper side at radius r."""
    return np.interp(r, (0, 0.066, 0.074, 0.086, 0.100, 0.128, RP), (0.0052, 0.0052, 0.0060, 0.0110, 0.0145, 0.0205, 0.0200))


def platemesh(name, m, k=1.0, chip=False):
    nr, na = 26, 96
    r = np.concatenate([np.linspace(0.0005, 0.07, 8), np.linspace(0.076, RP, nr - 8)])
    a = np.linspace(0, 2 * PI, na, endpoint=False)
    V_, F_ = [], []
    for up in (1, 0):
        for q in r:
            z = _prof(q) - (0 if up else (0.0040 if q > 0.072 else 0.0052 - 0.0))
            for b in a:
                qq = q
                if chip and q > 0.108:                          # a bite out of the rim
                    d = abs((b - 1.1 + PI) % (2 * PI) - PI)
                    qq = min(q, RP - 0.017 * max(0.0, 1 - (d / 0.13) ** 2) ** 0.5 - 0.004 * max(0.0, 1 - abs(d - 0.10) / 0.05))
                V_.append((qq * C(b), qq * S(b), max(0.0, z)))
    n = nr * na
    for j in range(nr - 1):
        for i in range(na):
            q = (j * na + i, (j + 1) * na + i, (j + 1) * na + (i + 1) % na, j * na + (i + 1) % na)
            F_.append(q), F_.append(tuple(n + v for v in q[::-1]))
    for i in range(na):
        p, q = (nr - 1) * na + i, (nr - 1) * na + (i + 1) % na
        F_.append((p, p + n, q + n, q))
    o = E.solid(name, np.array(V_) * k, F_, m, None, True)
    o.matrix_world = FAR
    return o


class Plates:
    """n of the hill's plates. set([matrix, ...]): the middle of the foot; they may lie on each other (0.0088 apart)."""
    STEP = 0.0088

    def __init__(self, m, n=40):
        o = platemesh("dr_pl", m["dr_hill"])
        self.o = [o]
        for i in range(n - 1):
            q = bpy.data.objects.new("dr_pl", o.data)
            bpy.context.scene.collection.objects.link(q)
            self.o.append(q)
        g = np.random.default_rng(3)
        self.a = g.uniform(0, 2 * PI, n)
        self.off = g.normal(0, 0.0016, (n, 2))
        self.set()

    def set(self, L=()):
        for i, o in enumerate(self.o):
            on = i < len(L) and L[i] is not None
            o.hide_render = o.hide_viewport = not on
            o.matrix_world = L[i] if on else FAR

    def pile(self, M, n, at=0, turn=0.0):
        """n plates on top of each other."""
        return [M @ tr((self.off[(i + at) % 40, 0], self.off[(i + at) % 40, 1], self.STEP * i)) @ rot(self.a[(i + at) % 40] + turn, 4, "Z") for i in range(n)]


class Pieces:
    """One plate in forty-one pieces. set(M: where the plate is, f(i) -> matrix in the plate's own frame or None: a piece in its place, glue 0..1)."""
    N = 41

    def __init__(self, m):
        g = np.random.default_rng(11)
        s = [np.array((0.012, -0.010))]
        while len(s) < self.N:                                  # many small ones where it hit the floor
            r, a = RP * math.sqrt(g.random()) * 0.98, g.uniform(0, 2 * PI)
            p = np.array((r * C(a), r * S(a)))
            hit = np.linalg.norm(p - np.array((0.085, -0.055)))
            if min(np.linalg.norm(p - q) for q in s) > 0.0125 + 0.10 * hit * 0.62:
                s.append(p)
            elif g.random() < 0.004 and min(np.linalg.norm(p - q) for q in s) > 0.012:
                s.append(p)
        self.s = np.array(s)
        nr, na = 52, 240
        r, a = np.linspace(0.0, RP, nr + 1), np.linspace(0, 2 * PI, na, endpoint=False)
        R_, A_ = np.meshgrid(r, a, indexing="ij")
        j = 0.0010                                              # not quite along the grid
        X = np.stack([R_ * np.cos(A_), R_ * np.sin(A_)], -1) + g.normal(0, j, (nr + 1, na, 2)) * (R_ > 0)[..., None] * (R_ < RP - 1e-6)[..., None] * 0.6
        rr = np.linalg.norm(X, axis=-1)
        top = _prof(rr)
        bot = np.maximum(0.0, top - np.where(rr > 0.072, 0.0040, 0.0052))
        mid = (X[:-1] + X[1:] + np.roll(X, -1, 1)[:-1] + np.roll(X, -1, 1)[1:]) / 4
        own = np.linalg.norm(mid[:, :, None] - self.s[None, None], axis=-1).argmin(-1)      # which piece a face belongs to
        for i in range(1, nr):                                  # straight breaks: the points between two pieces go onto the line between them
            for k in range(na):
                q = {int(own[a_, b_ % na]) for a_ in (i - 1, i) for b_ in (k - 1, k)}
                if len(q) > 1:
                    p, L = X[i, k].copy(), sorted(q)
                    for _ in range(6):
                        for u, v in zip(L, L[1:] + L[:1]):
                            if u != v:
                                d = self.s[v] - self.s[u]
                                e_ = (p @ p - 2 * p @ self.s[u] + self.s[u] @ self.s[u]) - (p @ p - 2 * p @ self.s[v] + self.s[v] @ self.s[v])
                                p = p - d * e_ / (2 * d @ d) * (1.0 if len(L) == 2 else 0.5)
                    st_ = p - X[i, k]
                    X[i, k] += st_ * min(1.0, 0.0034 / (np.linalg.norm(st_) + 1e-9))
        rr = np.minimum(np.linalg.norm(X, axis=-1), RP)
        top = _prof(rr)
        bot = np.maximum(0.0, top - np.where(rr > 0.072, 0.0040, 0.0052))
        self.o, self.c, glue = [], [], []
        ix = lambda i, k, up: (i * na + k % na) * 2 + up    # noqa: E731
        P = np.empty(((nr + 1) * na * 2, 3))
        P[0::2, :2], P[1::2, :2] = X.reshape(-1, 2), X.reshape(-1, 2)
        P[0::2, 2], P[1::2, 2] = bot.ravel(), top.ravel()
        for q in range(self.N):
            F_, G = [], []
            for i, k in np.argwhere(own == q):
                i, k = int(i), int(k)
                c = [(i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)]
                F_.append(([ix(*v, 1) for v in c], 0)), F_.append(([ix(*v, 0) for v in c[::-1]], 0))
                for (u, v), nb in (((c[0], c[1]), own[i, (k - 1) % na]), ((c[1], c[2]), own[i + 1, k] if i + 1 < nr else -1), ((c[2], c[3]), own[i, (k + 1) % na]), ((c[3], c[0]), own[i - 1, k] if i > 0 else q)):
                    if nb != q:
                        F_.append(([ix(*u, 0), ix(*v, 0), ix(*v, 1), ix(*u, 1)], 1 if nb >= 0 else 0))
                        if nb > q:
                            glue.append((P[ix(*u, 1)], P[ix(*v, 1)], q, int(nb)))
            use = sorted({v for f, _ in F_ for v in f})
            nw = {v: i for i, v in enumerate(use)}
            ce = np.array((*self.s[q], 0.0))
            fs = [[nw[v] for v in dict.fromkeys(f)] for f, _ in F_]
            me = bpy.data.meshes.new("dr_pc")
            keep = [i for i, f in enumerate(fs) if len(f) > 2]
            me.from_pydata([tuple(v) for v in P[use]], [], [fs[i] for i in keep])
            me.materials.append(m["dr_hill"]), me.materials.append(m["dr_bisque"])
            me.polygons.foreach_set("material_index", [F_[i][1] for i in keep])
            me.update()
            o = bpy.data.objects.new("dr_pc", me)               # the picture is laid over the whole plate: the origin stays its middle
            bpy.context.scene.collection.objects.link(o)
            self.o.append(o), self.c.append(V3(ce))
        self.glue = []
        for q in range(self.N):                                 # one bead of glue for each piece, on the seams towards those that are there already
            L = [(a_, b_) for a_, b_, i, k in glue if max(i, k) == q]
            V_, F_ = [], []
            for a_, b_ in L:
                d = (b_ - a_) / (np.linalg.norm(b_ - a_) + 1e-9)
                w = np.array((-d[1], d[0], 0)) * 0.00085
                b = len(V_)
                V_ += [a_ - w, a_ + (0, 0, 0.0011), a_ + w, b_ - w, b_ + (0, 0, 0.0011), b_ + w]
                F_ += [(b, b + 3, b + 4, b + 1), (b + 1, b + 4, b + 5, b + 2)]
            self.glue.append(E.solid("dr_gl", np.array(V_) if V_ else np.zeros((3, 3)), F_ or [(0, 1, 2)], m["dr_glue"], None, True))
        self.order = sorted(range(self.N), key=lambda i: self.s[i][0] * 0.6 - self.s[i][1] + 0.02 * S(9 * i))
        self.hide()

    def hide(self):
        for o in self.o + self.glue:
            o.hide_render = o.hide_viewport = True
            o.matrix_world = FAR

    def set(self, M, f=lambda i: None, glue=1.0):
        there = []
        for i, o in enumerate(self.o):
            q = f(i)
            o.hide_render = o.hide_viewport = False
            o.matrix_world = M if q is None else q
            there.append(q is None)
        for i, o in enumerate(self.glue):
            on = glue > 0 and there[i]
            o.hide_render = o.hide_viewport = not on
            o.matrix_world = M if on else FAR

    def loose(self, i, x, y, z, turn, tip=0.0):
        """Piece i lying at a place of its own: a world matrix for its middle."""
        return tr((x, y, z)) @ rot(turn, 4, "Z") @ rot(tip, 4, "X") @ tr(-self.c[i])


# ---------------------------------------------------------------- the hill
def gz(x, y):
    """The ground: a round hill, a level place in front of the stone, a mound with room for a door."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = np.hypot(x, y - 13.0)
    h = 9.2 * np.exp(-(r / 15.0) ** 2)
    h0 = 9.2 * math.exp(-(13.0 / 15.0) ** 2)
    k = np.clip((np.hypot(x / 1.25, (y + 0.4)) - 2.3) / 2.6, 0, 1)
    k = k * k * (3 - 2 * k)
    z = (h - h0) * k
    z += 0.05 * np.sin(1.3 * x + 0.7 * y) * np.sin(0.9 * y - 0.4) * k
    d = np.hypot((x - DOOR.x) / 1.75, (y - DOOR.y - 1.15) / 1.20)
    return np.maximum(z, 2.75 * np.exp(-d ** 4) - 0.25 * (d > 1.6))


def gz1(x, y):
    return float(gz(np.array([x]), np.array([y]))[0])


def wayx(y):
    return 0.35 * np.sin(0.55 * np.asarray(y, float)) * np.clip(-np.asarray(y, float) / 4, 0, 1)


def blades(name, m, X, r, lo=0.035, hi=0.095, tone=(0.105, 0.170, 0.032), wide=1.0, zf=gz):
    """Grass, blade by blade, at the points X (n, 2)."""
    n = len(X)
    h, az, le, w = r.uniform(lo, hi, n), r.uniform(0, 2 * PI, n), r.uniform(0.2, 1.0, n), r.uniform(0.0020, 0.0040, n) * wide
    z = zf(X[:, 0], X[:, 1]) - 0.006
    d = np.stack([np.cos(az), np.sin(az)], 1)
    s = np.stack([-d[:, 1], d[:, 0]], 1)
    P = []
    for u, t in ((0.0, 1.0), (0.55, 0.8), (1.0, 0.10)):
        c = X + d * (h * le * u ** 1.7)[:, None]
        zz = z + h * (u - 0.22 * le * u ** 2)
        for sg in (-1, 1):
            P.append(np.column_stack([c + sg * s * (w * t)[:, None], zz]))
    P = np.stack(P, 1).reshape(-1, 3)
    b = np.arange(n)[:, None] * 6
    F = np.concatenate([b + np.array((0, 1, 3, 2)), b + np.array((2, 3, 5, 4))])
    c = np.array(tone) * r.uniform(0.55, 1.25, (n, 1)) * (1 + r.normal(0, 0.08, (n, 3)))
    cc = c[:, None] * np.array((0.40, 0.40, 0.85, 0.85, 1.25, 1.25))[None, :, None]
    o = bpy.data.objects.new(name, GN.tonemesh(name, P, F, np.clip(cc, 0, 1).reshape(-1, 3), m))
    bpy.context.scene.collection.objects.link(o)
    return o


def _worn(m_):
    """The stone where hands have been: smoother and darker, by the vertex attribute "worn"."""
    nt = m_.node_tree
    b = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED")
    N = lambda q: nt.nodes.new("ShaderNode" + q)    # noqa: E731
    at, mx, k, bp = N("Attribute"), N("MixRGB"), N("Math"), next(q for q in nt.nodes if q.type == "BUMP" and q.outputs[0].is_linked)
    at.attribute_name = "worn"
    src = b.inputs["Base Color"].links[0].from_socket
    nt.links.new(at.outputs["Fac"], mx.inputs[0]), nt.links.new(src, mx.inputs[1]), nt.links.new(mx.outputs[0], b.inputs["Base Color"])
    mx.inputs[2].default_value = (0.215, 0.200, 0.172, 1)
    k.operation, k.inputs[1].default_value, k.inputs[2].default_value = "MULTIPLY_ADD", -bp.inputs["Strength"].default_value * 0.93, bp.inputs["Strength"].default_value
    nt.links.new(at.outputs["Fac"], k.inputs[0]), nt.links.new(k.outputs[0], bp.inputs["Strength"])


def stone(m, par, k=1.0, name="dr_menhir"):
    """The stone: a man high, broad at the shoulders, a smooth hollow at the height of a child's fist."""
    nz_, na = 200, 264
    g = np.random.default_rng(21)
    ph = g.uniform(0, 2 * PI, (7, 3))
    V_, wn = [], []
    for j in range(nz_ + 1):
        u = j / nz_
        z = -0.25 + 2.10 * u
        w = float(np.interp(u, (0, 0.12, 0.45, 0.72, 0.88, 0.96, 1), (0.40, 0.385, 0.370, 0.400, 0.330, 0.200, 0.02)))
        t = float(np.interp(u, (0, 0.12, 0.45, 0.72, 0.88, 0.96, 1), (0.300, 0.280, 0.245, 0.235, 0.190, 0.110, 0.015)))
        for i in range(na):
            a = 2 * PI * i / na
            q = 0.72
            c_, s_ = C(a), S(a)
            x, y = w * abs(c_) ** q * (1 if c_ > 0 else -1), t * abs(s_) ** q * (1 if s_ > 0 else -1)
            f = sum((0.030 / (e + 1)) * S((e + 1.5) * 2.3 * z + (e + 1) * a + ph[e, 0]) * C((e + 1) * 1.1 * a - 1.7 * z + ph[e, 1]) for e in range(7))
            x, y = x * (1 + f * 1.6) + 0.05 * u * u, y * (1 + f * 1.8) + 0.03 * S(1.6 * z)
            d = math.hypot((x - KNOCK.x) / 0.062, (z - KNOCK.z) / 0.050)
            wn.append(1 - min(1.0, max(0.0, (d - 0.55) / 0.75)) if s_ < 0 else 0.0)
            if s_ < 0 and d < 1.6:                              # flat round the hollow, and the hollow
                y0 = KNOCK.y
                y = y + (y0 - y) * max(0.0, 1 - max(0.0, d - 1.0) / 0.6) + 0.024 * max(0.0, 1 - d * d) ** 1.2
            V_.append((x * k, y * k, z * k))
    F_ = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nz_) for i in range(na)]
    F_.append(tuple(nz_ * na + i for i in range(na)))
    o = E.solid(name, np.array(V_), F_, m["dr_stone"], par, True)
    o.data.attributes.new("worn", "FLOAT", "POINT").data.foreach_set("value", np.array(wn, np.float32) ** 1.0)
    return o


def cottage(m, par, x, y, z, a, s=1.0, lit=(1, 0, 1)):
    e = H.empty("dr_cot", par, (x, y, z))
    e.rotation_euler, e.scale = (0, 0, a), (s,) * 3
    bx("dr_cw", (0, 0, 1.2), (6.4, 4.2, 2.8), m["dr_hwall"], e, 0.0)
    E.solid("dr_cr", [(-3.5, -2.5, 2.5), (3.5, -2.5, 2.5), (3.5, 2.5, 2.5), (-3.5, 2.5, 2.5), (-3.4, 0, 4.7), (3.4, 0, 4.7)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], m["dr_hroof"], e, False)
    bx("dr_cc", (2.3, 0, 4.7), (0.6, 0.6, 1.3), m["dr_hwall"], e, 0.0)
    for i, q in enumerate(lit):
        bx("dr_cwi", (-2.1 + 2.1 * i, -2.115, 1.45), (0.85, 0.03, 0.95), m["dr_win" if q else "dr_dark"], e, 0.0)
    return e


class Hill:
    """The hill, its stone, the valley with our lights. The door in the hillside: set(door 0..1 open or None)."""

    def __init__(self, m):
        r = self.root = H.empty("dr_hillr")
        x, y = np.meshgrid(np.concatenate([np.linspace(-60, -8.2, 46), np.linspace(-8, 8, 200), np.linspace(8.2, 60, 46)]), np.concatenate([np.linspace(-42, -9.2, 50), np.linspace(-9, 9, 220), np.linspace(9.2, 60, 60)]))
        z = gz(x, y)
        p = np.exp(-((x - wayx(y)) / 0.30) ** 4) * (y < -0.30) * 0.75
        p = np.maximum(p, 0.85 * np.exp(-(np.hypot(x / 0.55, (y + 0.62) / 0.36)) ** 4))
        SA.gridfast("dr_ground", x, y, z, m["dr_turf"], dict(pth=p)).parent = r
        g = np.random.default_rng(6)
        for i, (n, R_, lo, hi, wd) in enumerate(((52000, 3.4, 0.030, 0.085, 1.0), (60000, 9.5, 0.05, 0.13, 2.1), (26000, 26.0, 0.10, 0.24, 5.0))):
            a, q = g.uniform(0, 2 * PI, n), R_ * np.sqrt(g.random(n))
            X = np.stack([q * np.cos(a), q * np.sin(a) - (0.2 if i < 2 else -2)], 1)
            ok = (np.abs(X[:, 0] - wayx(X[:, 1])) > 0.20 + 0.10 * g.random(n)) | (X[:, 1] > -0.30)
            ok &= np.hypot(X[:, 0] / 0.60, (X[:, 1] + 0.62) / 0.40) > 0.8 + 0.4 * g.random(n)
            ok &= np.hypot(X[:, 0] / 0.42, X[:, 1] / 0.29) > 1
            ok &= ~((np.abs(X[:, 0] - DOOR.x) < 0.62) & (X[:, 1] > DOOR.y - 0.75) & (X[:, 1] < DOOR.y + 0.85))
            if i:
                ok &= q > (3.2, 9.0)[i - 1]
            blades(f"dr_gr{i}", m["dr_blade"], X[ok], g, lo, hi, (0.105, 0.170, 0.032), wd).parent = r
        self.st = stone(m, r)
        # the valley
        for i in range(16):
            a, q = g.uniform(-1.05, 1.05), g.uniform(38, 100)
            X = (q * S(a), -q * C(a))
            cottage(m, r, *X, -4.6, g.uniform(-0.6, 0.6) + PI, g.uniform(0.9, 1.2), tuple(g.integers(0, 2, 3)))
        cottage(m, r, -5.4, -31.0, -4.5, PI + 0.25, 1.0, (1, 1, 1))     # ours
        o = bx("dr_plain", (0, -160, -5.15), (700, 300, 1.0), m["dr_far"], r, 0.0)
        me = D.rock_mesh(random.Random(3), m["dr_hedge"], 0.55)
        L = []
        for i in range(150):
            a, q = g.uniform(-1.2, 1.2), g.uniform(30, 170)
            s = g.uniform(1.0, 2.4)
            L.append((q * S(a), -q * C(a), -4.4, s, g.uniform(0, 6.28)))
        W.scatter("dr_bush", me, L).parent = r
        for i, (q, h, k) in enumerate(((150, 16, 1.0), (240, 34, 1.7))):       # hills on the other side
            a = np.linspace(-1.35, 1.35, 90)
            top = h * (0.55 + 0.30 * np.sin(3.1 * a + i) + 0.22 * np.sin(7.3 * a + 2 * i) + 0.06 * np.sin(17 * a))
            P = np.array([(q * S(b), -q * C(b), z_) for b, z_ in zip(a, top)] + [(q * S(b), -q * C(b), -8) for b in a])
            E.solid(f"dr_ridge{i}", P, [(j, j + 1, 91 + j, 90 + j) for j in range(89)], m["dr_far"], r, True)
        # dew
        n = 420
        a, q = g.uniform(0, 2 * PI, n), 0.35 + 2.4 * g.random(n) ** 0.7
        X = np.stack([q * np.cos(a), -0.6 + q * np.sin(a) * 0.8], 1)
        X = X[np.hypot(X[:, 0] / 0.42, X[:, 1] / 0.29) > 1.05]
        d = SA.BY_ball("dr_dewd", 0.0042, m["dr_dew"], None, 10, 7)
        me = d.data
        bpy.data.objects.remove(d)
        self.dew = W.scatter("dr_dew", me, [(p_[0], p_[1], gz1(*p_) + g.uniform(0.02, 0.065), g.uniform(0.5, 1.5), 0.0) for p_ in X])
        self.dew.parent = r
        # a door in the hillside: ours
        e = self.de = H.empty("dr_hd", r, DOOR)
        self.leaf = doorleaf(m, e, "dr_hdl")
        for s in (-1, 1):
            bx("dr_hdj", (s * 0.485, 0.02, 1.01), (0.075, 0.16, 2.04), m["dr_trim"], e, 0.006)
        bx("dr_hdj", (0, 0.02, 2.045), (1.045, 0.16, 0.08), m["dr_trim"], e, 0.006), bx("dr_hdj", (0, -0.02, 0.012), (0.92, 0.30, 0.04), m["dr_trim"], e, 0.004)
        q = [bx("dr_hdg", (0, 0.72, 1.0), (0.90, 0.02, 2.0), m["dr_glow"], e, 0.0)] + [bx("dr_hds", (s * 0.455, 0.40, 1.0), (0.012, 0.66, 2.0), m["dr_wall"], e, 0.0) for s in (-1, 1)]
        q += [bx("dr_hds", (0, 0.40, 0.015), (0.90, 0.66, 0.012), m["dr_floor"], e, 0.0), bx("dr_hds", (0, 0.40, 2.0), (0.90, 0.66, 0.012), m["dr_wall"], e, 0.0)]
        self.dl = BZ.lamp("dr_hdll", "AREA", (1.0, 0.68, 0.34), 0.0, 0.8)
        self.dl.parent = e
        self.dl.matrix_local = tr((0, 0.30, 1.5)) @ rot(PI / 2 - 0.35, 4, "X")
        self.door = [o for o in fam(e) if o.type in ("MESH", "CURVE")]
        self.objs = [o for o in fam(r) if o.type in ("MESH", "CURVE") and o not in self.door]
        self.on = self.was = None
        self.set(False)

    def set(self, on=True, door=None, dew=0.0):
        if on != self.on:
            show(self.objs, on)
            self.on = on
        self.dew.hide_render = self.dew.hide_viewport = not (on and dew > 0)
        k = on and door is not None
        if k != self.was:
            show(self.door, k)
            self.was = k
        self.leaf.rotation_euler = (0, 0, -1.75 * (door or 0.0))
        self.dl.data.energy = 60.0 * min(1.0, 3 * (door or 0.0)) if k else 0.0


# ---------------------------------------------------------------- our house
def doorleaf(m, par, nm):
    """Our yellow door: four panels, a letterbox with a flap, a brass knob. Hinged at x = -0.445 (it swings to +y); front to -y. The flap is .flap of the empty."""
    e = H.empty(nm, par, (-0.445, 0.0, 0.0))
    f = lambda q: tr((0.445, 0, 0)) @ q    # noqa: E731
    bx(nm + "b", (0.445, 0, 1.005), (0.885, 0.030, 1.985), m["dr_doord"], e, 0.003)
    for y in (-1, 1):
        for x, w in ((0.055, 0.110), (0.445, 0.100), (0.835, 0.110)):
            bx(nm + "s", (x, y * 0.020, 1.005), (w, 0.012, 1.985), m["dr_door"], e, 0.003)
        for z, h in ((0.10, 0.18), (0.985, 0.16), (1.905, 0.18)):
            bx(nm + "r", (0.445, y * 0.0195, z), (0.885, 0.012, h), m["dr_door"], e, 0.003)
        for x in (0.2525, 0.6375):
            for z, h in ((0.5475, 0.60), (1.44, 0.63)):
                bx(nm + "p", (x, y * 0.0165, z), (0.225, 0.010, h), m["dr_door"], e, 0.006)
        bx(nm + "lb", (0.445, y * 0.029, 0.985), (0.300, 0.008, 0.086), m["dr_brass"], e, 0.003)
        o = lathe(nm + "k", [(0.001, 0.0), (0.030, 0.0), (0.030, 0.006), (0.010, 0.010), (0.010, 0.030), (0.024, 0.038), (0.029, 0.052), (0.020, 0.066), (0.001, 0.070)], m["dr_brass"], e, (0, 0, 0), 32)
        o.matrix_local = tr((0.815, y * 0.024, 0.985)) @ rot(PI / 2 * (1 if y < 0 else -1), 4, "X")
    bx(nm + "lh", (0.445, 0, 0.985), (0.236, 0.074, 0.040), m["dr_slot"], e, 0.0)
    q = H.empty(nm + "f", e, (0.445, 0.036, 1.008))             # the flap on the inside, hinged at its top
    bx(nm + "fl", (0, 0.001, -0.023), (0.250, 0.004, 0.048), m["dr_brass"], q, 0.0015)
    e["flap"] = q.name
    return e


STX, STY, STN, STR, STH = -2.175, 0.95, 11, 0.265, 0.190        # the stairs: middle x, where they start, steps, depth, height
DX = 0.62                                                       # the middle of the front door
TB = V3((0.10, 2.35, 0.0))                                      # the table
TH = 0.745


class House:
    """One room: the front wall is y = 0 with the door (x = DX) and a window, stairs along x = -2.6, a dresser along x = +2.6. set(open 0..1, flap 0..1, what is gone)."""

    def __init__(self, m):
        r = self.root = H.empty("dr_house", None, (HX, 0, 0))
        w, d, h = 2.60, 4.70, 2.55
        self.w, self.d = w, d
        bx("dr_fl", (0, d / 2, -0.03), (2 * w, d, 0.06), m["dr_floor"], r, 0.0)
        bx("dr_ce", (0, d / 2, h + 0.03), (2 * w, d, 0.06), m["dr_wall"], r, 0.0)
        for i in range(4):
            bx("dr_be", (0, 0.65 + 1.15 * i, h - 0.06), (2 * w, 0.13, 0.14), m["dr_wood"], r, 0.008)
        for s in (-1, 1):
            bx("dr_sw", (s * (w + 0.05), d / 2, h / 2), (0.10, d, h), m["dr_wall"], r, 0.0)
        self.back = [bx("dr_bw", (0, d + 0.05, h / 2), (2 * w, 0.10, h), m["dr_wall"], r, 0.0), bx("dr_bb", (0, d - 0.012, 0.06), (2 * w, 0.022, 0.12), m["dr_trim"], r, 0.003)]
        # the front wall round the door and the window
        x0, x1, zt = DX - 0.52, DX + 0.52, 2.085
        wx0, wx1, wz0, wz1 = -1.35, -0.35, 0.95, 1.95
        for a, b, z0, z1 in ((-w, wx0, 0, h), (wx0, wx1, 0, wz0), (wx0, wx1, wz1, h), (wx1, x0, 0, h), (x0, x1, zt, h), (x1, w, 0, h)):
            bx("dr_fw", ((a + b) / 2, -0.10, (z0 + z1) / 2), (b - a, 0.20, z1 - z0), m["dr_wall"], r, 0.0)
            bx("dr_ow", ((a + b) / 2, -0.215, (z0 + z1) / 2), (b - a, 0.03, z1 - z0), m["dr_out"], r, 0.0)
        for a, b in ((-w, x0), (x1, w)):
            bx("dr_bb", ((a + b) / 2, 0.012, 0.06), (b - a, 0.022, 0.12), m["dr_trim"], r, 0.003)
        for s in (-1, 1):
            bx("dr_dj", (DX + s * 0.485, -0.104, 1.02), (0.075, 0.238, 2.04), m["dr_trim"], r, 0.006), bx("dr_dk", (DX + s * 0.545, 0.010, 1.06), (0.085, 0.020, 2.12), m["dr_trim"], r, 0.006)
        bx("dr_dj", (DX, -0.107, 2.045), (1.037, 0.224, 0.08), m["dr_trim"], r, 0.006), bx("dr_dk", (DX, 0.013, 2.150), (1.185, 0.022, 0.10), m["dr_trim"], r, 0.006), bx("dr_dt", (DX, -0.10, 0.006), (0.90, 0.26, 0.022), m["dr_wood"], r, 0.003)
        for x in (wx0 + 0.025, (wx0 + wx1) / 2, wx1 - 0.025):
            bx("dr_wf", (x, -0.09, (wz0 + wz1) / 2), (0.05 if x != (wx0 + wx1) / 2 else 0.034, 0.05, wz1 - wz0), m["dr_trim"], r, 0.004)
        for z in (wz0 + 0.025, (wz0 + wz1) / 2, wz1 - 0.025):
            bx("dr_wf", ((wx0 + wx1) / 2, -0.089, z), (wx1 - wx0, 0.046, 0.05 if z != (wz0 + wz1) / 2 else 0.032), m["dr_trim"], r, 0.004)
        bx("dr_ws", ((wx0 + wx1) / 2, 0.045, wz0 - 0.012), (wx1 - wx0 + 0.16, 0.13, 0.03), m["dr_trim"], r, 0.005)
        bx("dr_wg", ((wx0 + wx1) / 2, -0.095, (wz0 + wz1) / 2), (wx1 - wx0, 0.004, wz1 - wz0), m["dr_glass"], r, 0.0)
        # the stairs
        L = []
        for i in range(STN):
            y, z = STY + STR * i, STH * (i + 1)
            L += [(tr((STX, y + STR / 2 - 0.012, z - 0.018)), (0.80, STR + 0.024, 0.036)), (tr((STX, y + 0.012, z - STH / 2 - 0.018)), (0.80, 0.022, STH - 0.036))]
        BZ.boxes("dr_st", L, m["dr_wood"], r)
        a = math.atan2(STH, STR)
        for i in range(STN):                                    # the closed side, a board to every step
            z = STH * (i + 1)
            bx("dr_stw", (STX + 0.41, STY + STR * (i + 0.5), (z - 0.04) / 2), (0.022, STR, z - 0.036), m["dr_trim"], r, 0.0)
        for i in range(STN):
            y, z = STY + STR * (i + 0.5), STH * (i + 1)
            lathe("dr_ba", [(0.013, 0), (0.013, 0.12), (0.019, 0.16), (0.012, 0.22), (0.017, 0.42), (0.011, 0.62), (0.014, 0.80)], m["dr_trim"], r, (STX + 0.395, y, z), 14, False)
        ln = math.hypot(STR, STH) * (STN + 0.2)
        o = bx("dr_ra", (0, 0, 0), (0.055, ln, 0.045), m["dr_woody"], r, 0.012)
        o.matrix_local = tr((STX + 0.395, STY + STR * STN / 2, STH * (STN + 1) / 2 + 0.83)) @ rot(a, 4, "X")
        lathe("dr_np", [(0.045, 0), (0.045, 0.80), (0.036, 0.83), (0.050, 0.88), (0.052, 0.93), (0.030, 0.99), (0.001, 1.0)], m["dr_woodz"], r, (STX + 0.395, STY - 0.06, 0), 26)
        # the dresser: a cupboard, and shelves with our plates standing in them
        X = w - 0.23
        bx("dr_db", (X, 2.55, 0.43), (0.44, 1.70, 0.82), m["dr_woodz"], r, 0.006), bx("dr_dt2", (X - 0.01, 2.55, 0.86), (0.48, 1.76, 0.036), m["dr_woody"], r, 0.006)
        for j in range(3):
            bx("dr_dd", (X - 0.226, 2.55 + 0.56 * (j - 1), 0.36), (0.014, 0.52, 0.60), m["dr_woodz"], r, 0.005), bx("dr_dd", (X - 0.226, 2.55 + 0.56 * (j - 1), 0.755), (0.014, 0.52, 0.12), m["dr_woody"], r, 0.005)
            for z in (0.60, 0.755):
                o = SA.BY_ball("dr_dn", 0.014, m["dr_brass"], r, 14, 10)
                o.location = (X - 0.244, 2.55 + 0.56 * (j - 1), z)
        for z in (1.24, 1.60, 1.96):
            bx("dr_ds", (X + 0.09, 2.55, z), (0.24, 1.70, 0.024), m["dr_woody"], r, 0.003)
        for y in (1.71, 3.39):
            bx("dr_ds", (X + 0.09, y, 1.42), (0.24, 0.026, 1.10), m["dr_woodz"], r, 0.003)
        ou = platemesh("dr_op", m["dr_ours"])
        self.mug = ou
        g = np.random.default_rng(9)
        for z in (1.252, 1.612):
            for i in range(6):
                q = bpy.data.objects.new("dr_opd", ou.data)
                bpy.context.scene.collection.objects.link(q)
                q.parent = r
                q.matrix_local = tr((X + 0.135, 1.86 + 0.277 * i, z + 0.130)) @ rot(-PI / 2 + 0.16, 4, "Y") @ rot(g.uniform(0, 6), 4, "Z")
        for i in range(5):
            lathe("dr_mg", [(0.001, 0.004), (0.034, 0.004), (0.036, 0.0), (0.041, 0.02), (0.041, 0.088), (0.037, 0.088), (0.036, 0.012), (0.001, 0.010)], m[("dr_mug", "dr_ours", "dr_rose")[i % 3]], r, (X + 0.07, 1.88 + 0.33 * i, 1.972), 28, False)
        # lamp
        g_ = lathe("dr_ls", [(0.040, 0.16), (0.075, 0.150), (0.150, 0.075), (0.190, 0.0), (0.184, 0.0), (0.145, 0.070), (0.072, 0.143)], m["dr_shade"], r, (TB.x, TB.y, 1.66), 44, False)
        g_.visible_shadow = False
        D.tube("dr_lc", [V3((TB.x, TB.y, 1.82)), V3((TB.x, TB.y, h))], 0.004, m["dr_dark"], r)
        self.l = BZ.lamp("dr_ll", "POINT", (1.0, 0.72, 0.42), 0.0, 0.10)
        self.l.parent, self.l.location = r, (TB.x, TB.y, 1.70)
        bx("dr_rugo", (TB.x, TB.y, 0.006), (1.9, 1.5, 0.012), m["dr_rug"], r, 0.004)
        bx("dr_mato", (DX, 0.42, 0.008), (0.78, 0.46, 0.016), m["dr_mat"], r, 0.004)
        # out there: a step, grass, the hill with its stone
        bx("dr_os", (DX, -0.62, -0.055), (1.5, 0.80, 0.10), m["dr_out"], r, 0.02)
        x, y = np.meshgrid(np.linspace(-70, 70, 160), np.linspace(-120, -0.23, 160))
        zz = 15.5 * np.exp(-(np.hypot(x - 1.5, y + 52) / 17.0) ** 2) - 0.12
        SA.gridfast("dr_og", x, y, zz, m["dr_turf"], dict(pth=np.exp(-((x - DX - 0.02 * (y + 1) * 0.9) / 0.5) ** 4) * 0.6)).parent = r
        next(o for o in fam(r) if o.name.startswith("dr_og") and not o.name.startswith("dr_ogb")).visible_shadow = False       # or the hill keeps the evening sun out of the room
        q = bx("dr_roof", (0, 0, 0), (2 * w + 0.9, 3.4, 0.09), m["dr_roof"], r, 0.012)                       # the edge of the roof
        q.matrix_local = tr((0, 0.90, h + 0.92)) @ rot(0.62, 4, "X")
        bx("dr_fas", (0, -0.52, h - 0.075), (2 * w + 0.9, 0.035, 0.17), m["dr_trim"], r, 0.005), bx("dr_sof", (0, -0.37, h - 0.02), (2 * w + 0.86, 0.30, 0.03), m["dr_trim"], r, 0.0)
        gg = np.random.default_rng(31)
        X = np.stack([gg.uniform(-3.4, 5.4, 15000), -0.27 - 5.2 * gg.uniform(0, 1, 15000) ** 1.25], 1)
        X = X[~((np.abs(X[:, 0] - DX) < 0.80) & (X[:, 1] > -1.06)) & (np.abs(X[:, 0] - DX) > 0.18 + 0.42 * gg.uniform(0, 1, len(X)))]
        blades("dr_ogb", m["dr_blade"], X, gg, 0.03, 0.10, (0.100, 0.165, 0.032), 1.3, lambda a, b: 0 * a - 0.115).parent = r
        for x_, y_, k_ in ((-0.02, -0.72, 1.0), (1.28, -0.66, 0.85)):                                      # two pots by the door
            lathe("dr_pot", [(0.001, 0.0), (0.095, 0.0), (0.128, 0.20), (0.142, 0.20), (0.142, 0.235), (0.120, 0.235), (0.112, 0.20), (0.001, 0.19)], m["dr_potc"], r, (x_, y_, -0.006), 40).scale = (1, 1, 1)
            for i in range(46):
                a_, rr = gg.uniform(0, 2 * PI), 0.115 * gg.uniform(0, 1) ** 0.6
                o = SA.BY_ball("dr_rose", 0.021 * gg.uniform(0.7, 1.15), m["dr_rose" if i % 3 else "dr_leafc"], r, 10, 7)
                o.location = (x_ + rr * C(a_) * k_ * 1.35, y_ + rr * S(a_) * k_ * 1.35, 0.255 + 0.10 * (1 - (rr / 0.115) ** 2) + gg.uniform(-0.015, 0.02))
        o = stone(m, r, 1.75, "dr_ostone")
        o.location, o.visible_shadow = (1.5, -51.0, 15.1), False
        # what they borrow
        self.t = {}
        e = H.empty("dr_tab", r, TB)
        bx("dr_tt", (0, 0, TH - 0.018), (1.55, 0.84, 0.036), m["dr_wood"], e, 0.008)
        for sx in (-1, 1):
            for sy in (-1, 1):
                bx("dr_tl", (sx * 0.70, sy * 0.35, (TH - 0.036) / 2), (0.062, 0.062, TH - 0.036), m["dr_woodz"], e, 0.006)
            bx("dr_ta", (sx * 0.70, 0, TH - 0.085), (0.026, 0.64, 0.09), m["dr_woody"], e, 0.003)
        for sy in (-1, 1):
            bx("dr_ta", (0, sy * 0.35, TH - 0.085), (1.34, 0.026, 0.09), m["dr_wood"], e, 0.003)
        self.t["table"] = e
        e = H.empty("dr_fk", r, TB)
        lathe("dr_fj", [(0.001, 0.006), (0.040, 0.006), (0.046, 0.0), (0.050, 0.03), (0.048, 0.118), (0.043, 0.118), (0.042, 0.014), (0.001, 0.012)], m["dr_ours"], e, (0.0, 0.0, TH), 34, False)
        for i in range(8):
            q = fork(m, e, f"dr_f{i}")
            a_ = 2 * PI * i / 8 + 0.2
            q.matrix_local = tr((0.018 * C(a_), 0.018 * S(a_), TH + 0.012)) @ rot(a_, 4, "Z") @ rot(0.20, 4, "Y") @ rot(0.6 * i, 4, "Z")
        self.t["forks"] = e
        self.ch = [BL_chair(m, r, (TB.x - 0.42, TB.y + 0.78, 0), 0.0), BL_chair(m, r, (TB.x + 0.42, TB.y + 0.78, 0), 0.0), BL_chair(m, r, (TB.x - 0.42, TB.y - 0.78, 0), PI), BL_chair(m, r, (TB.x + 0.42, TB.y - 0.78, 0), PI)]
        for i, q in enumerate(self.ch):
            self.t[f"chair{i}"] = q
        bpy.context.view_layer.update()
        self.rest = [q.matrix_local.copy() for q in self.ch]
        e = self.de = H.empty("dr_hde", r, (DX, -0.10, 0.0))
        self.leaf = doorleaf(m, e, "dr_dl")
        self.flap = bpy.data.objects[self.leaf["flap"]]
        self.t["door"] = e
        self.parts = {k: [o for o in fam(q) if o.type in ("MESH", "CURVE")] for k, q in self.t.items()}
        mov = {o for L in self.parts.values() for o in L}
        self.objs = [o for o in fam(r) if o.type in ("MESH", "CURVE") and o not in mov and o not in self.back]
        self.is_ = {}
        self.set(False)

    def _show(self, k, L, on):
        if self.is_.get(k) != on:
            show(L, on)
            self.is_[k] = on

    def set(self, on=True, open_=0.0, flap=0.0, gone=(), lamp=1.0, back=True):
        self._show("all", self.objs, on), self._show("back", self.back, on and back)
        for k, L in self.parts.items():
            self._show(k, L, on and not any(k.startswith(g) for g in gone))
        for q, M in zip(self.ch, self.rest):
            q.matrix_local = M
        self.leaf.rotation_euler = (0, 0, 1.60 * open_)
        self.flap.rotation_euler = (1.15 * flap, 0, 0)
        self.l.data.energy = 34.0 * lamp if on else 0.0


def BL_chair(m, par, at, turn):
    import basso as BS
    n0 = {o.name for o in bpy.data.objects if o.name.startswith("n_ch")}
    BS.chair(m, par, at, turn)
    return next(o for o in bpy.data.objects if o.name.startswith("n_ch") and o.name not in n0 and o.type == "EMPTY")


def fork(m, par, nm="dr_fork", k=1.0):
    """A fork standing on the end of its handle, 0.19 long, its flat side to -y."""
    e = H.empty(nm, par)
    L = [(0.0, 0.0085, 0.0016), (0.004, 0.0100, 0.0018), (0.050, 0.0058, 0.0020), (0.105, 0.0040, 0.0022), (0.122, 0.0062, 0.0017), (0.136, 0.0122, 0.0013), (0.146, 0.0128, 0.0012)]
    D.loft(nm + "h", [[(w * C(a), t * S(a) - 0.006 * max(0, (z - 0.10) / 0.09), z) for a in np.linspace(0, 2 * PI, 16, endpoint=False)] for z, w, t in L], m["dr_steel"], e, cap=True, closed=True)
    for i in range(4):
        x = -0.0102 + 0.0068 * i
        E.tubes(nm + "t", [[V3((x, -0.0036, 0.143)), V3((x, -0.0068, 0.165)), V3((x, -0.0060, 0.190))]], 0.0015, m["dr_steel"], e, 8)
    e.scale = (k,) * 3
    return e


def spoon(m, par=None, nm="dr_spoon"):
    """A spoon: bowl at +z, the handle's end at z = -0.13."""
    e = H.empty(nm, par)
    a = np.linspace(0, 2 * PI, 28, endpoint=False)
    D.loft(nm + "h", [[(w * C(q), t * S(q), z) for q in a] for z, w, t in ((-0.130, 0.0075, 0.0016), (-0.125, 0.0092, 0.0018), (-0.08, 0.0058, 0.0020), (-0.01, 0.0040, 0.0022), (0.004, 0.0060, 0.0016))], m["dr_steel"], e, cap=True, closed=True)
    rows = []
    for r in np.linspace(0.02, 1.0, 12):
        rows.append([(0.0165 * r * C(q), 0.0085 * (1 - r * r), 0.028 + 0.0255 * r * S(q)) for q in a])
    o = D.loft(nm + "b", rows, m["dr_steel"], e, cap=False, closed=True)
    q = o.modifiers.new("s", "SOLIDIFY")
    q.thickness = 0.0012
    return e


# ---------------------------------------------------------------- things the hill has lent
class Lent:
    """A ladder, a boat, a kettle: white, with the blue line. set(which or None, matrix)."""

    def __init__(self, m):
        self.e = {}
        e = H.empty("dr_lad")
        for s in (-1, 1):
            bx("dr_ladr", (s * 0.21, 0, 1.30), (0.045, 0.075, 2.60), m["dr_china"], e, 0.008)
            for z in (0.16, 2.44):
                bx("dr_ladb", (s * 0.21, 0, z), (0.048, 0.078, 0.035), m["dr_cob"], e, 0.004)
        E.tubes("dr_ladt", [[V3((-0.20, 0, 0.32 + 0.30 * i)), V3((0.20, 0, 0.32 + 0.30 * i))] for i in range(8)], 0.017, m["dr_china"], e, 14)
        self.e["ladder"] = e
        e = H.empty("dr_ket")
        lathe("dr_keb", [(0.001, 0.10), (0.16, 0.105), (0.26, 0.17), (0.315, 0.30), (0.300, 0.43), (0.255, 0.505), (0.290, 0.545), (0.282, 0.552), (0.240, 0.510), (0.285, 0.43), (0.298, 0.30), (0.245, 0.185), (0.001, 0.125)], m["dr_china"], e, (0, 0, 0), 64, False)
        for z, R_ in ((0.548, 0.288), (0.375, 0.3130)):
            SA.BY_ring("dr_ker", R_, 0.0075, m["dr_cob"], e, 72, 10).matrix_local = tr((0, 0, z)) @ rot(PI / 2, 4, "X")
        for i in range(3):
            a = 2 * PI * i / 3 + 0.5
            E.tubes("dr_kel", [[V3((0.20 * C(a), 0.20 * S(a), 0.16)), V3((0.235 * C(a), 0.235 * S(a), 0.06)), V3((0.245 * C(a), 0.245 * S(a), 0.0))]], 0.026, m["dr_china"], e, 14)
        E.tubes("dr_keh", [[V3((0.29 * C(q), 0, 0.52 + 0.33 * S(q))) for q in np.linspace(0.05, PI - 0.05, 48)]], 0.010, m["dr_cob"], e, 14)
        self.e["kettle"] = e
        e = H.empty("dr_boat")
        L_, n = 1.45, 48
        rows, rim = [], []
        for j in range(n + 1):
            u = -1 + 2 * j / n
            w = 0.52 * max(0.0, 1 - abs(u) ** 2.6) ** 0.75 + 0.012
            kz, tz = 0.03 + 0.20 * abs(u) ** 3.2, 0.46 + 0.17 * abs(u) ** 2.2
            rows.append([(w * S(v) ** 0.55 * q if v > 0 else 0.0, L_ * u, tz - (tz - kz) * C(v) ** 1.0) for q, v in [(-1, PI / 2 - PI / 2 * i / 14) for i in range(15)] + [(1, PI / 2 * i / 14) for i in range(1, 15)]])
            rim.append((w, L_ * u, tz))
        P = np.array(rows)
        k_ = P.shape[1]
        o = E.solid("dr_boh", P.reshape(-1, 3), [(j * k_ + i, j * k_ + i + 1, (j + 1) * k_ + i + 1, (j + 1) * k_ + i) for j in range(n) for i in range(k_ - 1)], m["dr_china"], e, True)
        q = o.modifiers.new("s", "SOLIDIFY")
        q.thickness = 0.022
        E.tubes("dr_bor", [[V3((s * (w + 0.008), y, z)) for w, y, z in rim] for s in (-1, 1)], 0.020, m["dr_cob"], e, 12)
        for y in (-0.62, 0.05, 0.70):
            w = 0.52 * (1 - abs(y / L_) ** 2.6) ** 0.75
            bx("dr_bos", (0, y, 0.33), (2 * w - 0.06, 0.20, 0.028), m["dr_china"], e, 0.006)
        self.e["boat"] = e
        self.p = {k: [o for o in fam(q) if o.type in ("MESH", "CURVE")] for k, q in self.e.items()}
        self.set()

    def set(self, which=None, M=None):
        for k, L in self.p.items():
            show(L, k == which)
            self.e[k].matrix_world = M if k == which else FAR


# ---------------------------------------------------------------- the wedding
def cake(m, par, at):
    """Three tiers, roses, two figures on top."""
    e = H.empty("dr_cake", par, at)
    z = 0.0
    lathe("dr_cs", [(0.001, 0.0), (0.12, 0.0), (0.06, 0.03), (0.05, 0.07), (0.235, 0.10), (0.24, 0.11), (0.001, 0.112)], m["dr_ours"], e, (0, 0, 0), 60)
    z = 0.112
    for R_, h in ((0.200, 0.110), (0.145, 0.100), (0.092, 0.090)):
        lathe("dr_ct", [(0.001, 0), (R_, 0), (R_ + 0.002, 0.01), (R_, h - 0.014), (R_ - 0.012, h), (0.001, h)], m["dr_icing"], e, (0, 0, z), 72)
        n = int(2 * PI * R_ / 0.024)
        me = SA.BY_ball("dr_cb", 0.0115, m["dr_cream"], None, 14, 10)
        d = me.data
        bpy.data.objects.remove(me)
        W.scatter("dr_cbs", d, [((R_ + 0.002) * C(2 * PI * i / n), (R_ + 0.002) * S(2 * PI * i / n), z + 0.010, 1.0, 0.0) for i in range(n)]).parent = e
        for i in range(5):
            a = 2 * PI * i / 5 + 7 * R_
            q = SA.BY_ball("dr_crs", 0.019, m["dr_rose"], e, 16, 12)
            q.location = ((R_ - 0.022) * C(a), (R_ - 0.022) * S(a), z + h + 0.010)
            q.scale = (1, 1, 0.75)
        z += h
    for s, k in ((-1, "dr_black"), (1, "dr_icing")):
        lathe("dr_fb", [(0.001, 0), (0.012 if s < 0 else 0.026, 0), (0.011 if s < 0 else 0.016, 0.03), (0.010, 0.050), (0.012, 0.062), (0.005, 0.070), (0.001, 0.070)], m[k], e, (s * 0.019, 0, z), 26)
        q = SA.BY_ball("dr_fh", 0.0098, m["bz_sk" if s < 0 else "bz_sk3"], e, 18, 14)
        q.location = (s * 0.019, 0, z + 0.079)
        q = SA.BY_ball("dr_fr", 0.0106, m["dr_black" if s < 0 else "bz_hair"], e, 18, 14)
        q.location = (s * 0.019, 0.0022, z + 0.0815)
    return e


class Feast:
    """The table in the garden: x = WX, along y; the cloth hangs down on both sides. The plates are set from outside: .spots."""

    def __init__(self, m):
        r = self.root = H.empty("dr_feast", None, (WX, 0, 0))
        L_, wd, h = 3.55, 0.62, 0.76
        self.h = h
        g = np.random.default_rng(14)

        def cl(u, v):                                           # u along, v across: down, over, down
            y = -L_ + 2 * L_ * u
            q = (v - 0.5) * 2 * (wd + 0.46)
            a = np.abs(q)
            x = np.where(a < wd, q, np.sign(q) * (wd + 0.012 + 0.05 * (a - wd) / 0.46 * (1 + 0.9 * np.sin(17 * y + 2 * np.sin(3 * y)))))
            z = np.where(a < wd, h, h - (a - wd))
            return x, y, z
        K.sheet("dr_cl", cl, 420, 160, m["dr_cloth"], r, 0.003)
        for y in (-3.0, -1.0, 1.0, 3.0):
            for s in (-1, 1):
                bx("dr_fl2", (s * 0.52, y, h / 2 - 0.01), (0.06, 0.06, h - 0.03), m["dr_woodz"], r, 0.0)
        bx("dr_ft", (0, 0, h - 0.022), (2 * wd - 0.02, 2 * L_ - 0.02, 0.030), m["dr_wood"], r, 0.0)
        self.spots = [tr((WX + s * 0.42, -3.28 + 0.345 * i, h + 0.004)) for i in range(20) for s in (-1, 1)]
        cake(m, r, (0, -0.62, h + 0.003))
        for i in range(20):
            y = -3.1 + 0.345 * i
            if abs(y + 0.62) > 0.45:
                for s in (-1, 1):
                    lathe("dr_gl", [(0.001, 0.0), (0.026, 0.001), (0.006, 0.006), (0.0045, 0.07), (0.020, 0.095), (0.032, 0.13), (0.029, 0.165), (0.0282, 0.165), (0.030, 0.13), (0.018, 0.098), (0.001, 0.09)], m["dr_glass"], r, (s * 0.205, y + 0.05, h + 0.003), 26, False)
        for y in (-2.45, -1.55, 0.75, 1.85, 2.9):               # flowers in our mugs, candles
            lathe("dr_vs", [(0.001, 0.004), (0.036, 0.004), (0.043, 0.03), (0.041, 0.095), (0.036, 0.095), (0.001, 0.02)], m["dr_mug"], r, (0.0, y, h + 0.003), 26, False)
            for i in range(11):
                a, q = g.uniform(0, 2 * PI), g.uniform(0.0, 0.075)
                o = SA.BY_ball("dr_fw2", g.uniform(0.014, 0.024), m[("dr_rose", "dr_cream", "dr_must")[i % 3]], r, 12, 9)
                o.location, o.scale = (q * C(a), y + q * S(a), h + 0.13 + g.uniform(-0.02, 0.05) - 0.3 * q), (1, 1, 0.7)
            for i in range(9):
                a, q = g.uniform(0, 2 * PI), g.uniform(0.05, 0.10)
                o = SA.BY_ball("dr_lv2", 0.022, m["dr_leaf"], r, 10, 7)
                o.location, o.scale, o.rotation_euler = (q * C(a), y + q * S(a), h + 0.105), (1.3, 0.55, 0.25), (0.3, 0.2, a)
        # the garden
        x, y = np.meshgrid(np.linspace(-22, 22, 90), np.linspace(-22, 26, 90))
        SA.gridfast("dr_lawn", x, y, 0 * x, m["dr_turf"], dict(pth=0 * x)).parent = r
        n = 34000
        X = np.stack([g.uniform(-6, 6, n), g.uniform(-8, 9, n)], 1)
        blades("dr_grw", m["dr_blade"], X, g, 0.03, 0.08, (0.085, 0.150, 0.030), 1.8, lambda a, b: 0 * a).parent = r
        me = D.rock_mesh(random.Random(5), m["dr_hedge"], 0.75)
        W.scatter("dr_wb", me, [(11.5 * C(a) + g.uniform(-1, 1), 2 + 13.0 * S(a) + g.uniform(-1, 1), 0.8, g.uniform(1.5, 2.8), g.uniform(0, 6)) for a in np.linspace(0, 2 * PI, 44)]).parent = r
        # strings of lamps from pole to pole
        me = SA.BY_ball("dr_bl", 0.030, m["dr_bulb"], None, 14, 10)
        d = me.data
        bpy.data.objects.remove(me)
        LL, P_ = [], []
        PO = [(-2.6, -5.0), (2.6, -3.0), (-2.6, -0.4), (2.6, 2.2), (-2.6, 4.8), (2.6, 7.2)]
        for (xa, ya), (xb, yb) in zip(PO, PO[1:]):
            c = [V3((xa + (xb - xa) * u, ya + (yb - ya) * u, 2.85 - 0.42 * 4 * u * (1 - u))) for u in np.linspace(0, 1, 25)]
            P_.append(c)
            LL += [(q.x, q.y, q.z - 0.045, 1.0, 0.0) for q in c[1::2]]
        E.tubes("dr_wr", P_, 0.0045, m["dr_dark"], r, 6)
        o = W.scatter("dr_bls", d, LL)
        o.parent, o.visible_shadow = r, False
        for xa, ya in PO:
            lathe("dr_po", [(0.030, 0), (0.026, 2.9), (0.001, 2.92)], m["dr_woodz"], r, (xa, ya, 0), 14)
        self.l = []
        for i, (xa, ya) in enumerate(((0.0, -2.2), (0.0, 1.0), (0.0, 4.0))):
            q = BZ.lamp(f"dr_wl{i}", "POINT", (1.0, 0.70, 0.38), 0.0, 0.30)
            q.parent, q.location = r, (xa, ya, 2.5)
            self.l.append(q)
        self.objs = [o for o in fam(r) if o.type in ("MESH", "CURVE")]
        self.on = None
        self.set(False)

    def set(self, on=True, k=1.0):
        if on != self.on:
            show(self.objs, on)
            self.on = on
        for q in self.l:
            q.data.energy = 60.0 * k if on else 0.0


# ---------------------------------------------------------------- who one can see
def me_(m):
    """Me: ten, two braids, a mustard jumper."""
    p = SK._kid(m, "dme", 0.86, "3", "bz_hair", "girl", "dr_must", jean="dr_cord")
    VI._dress(p, m, "dr_must", SK.JUMP, "dr_mustd", 0.0, 0.0, 1.02)
    SK.benchlegs(p, m, "dr_cord")
    HC.kneel(p, m, "dr_cord", "bz_boot")
    return p


def finn_(m):
    """My brother: six, green stripes. .crumbs: cream round his mouth."""
    p = SK._kid(m, "dfi", 0.68, "3", "bz_hair", "boy", "dr_finn", jean="dr_cord")
    VI._dress(p, m, "dr_finn", SK.JUMP, "dr_finnd", 0.0, 0.0, 1.03)
    SK.benchlegs(p, m, "dr_cord")
    g = np.random.default_rng(8)
    p.crumbs = []
    for i in range(20):
        a, r = g.uniform(0, 2 * PI), g.uniform(0.6, 1.25)
        x, z = 0.034 * r * C(a) + 0.008, -0.060 + 0.022 * r * S(a)
        if abs(x) < 0.020 and abs(z + 0.057) < 0.009:
            continue
        q = SA.BY_ball("dfi_cr", g.uniform(0.0035, 0.0085), m["dr_cream" if i % 4 else "dr_sponge"], p.h.head, 10, 8)
        q.location, q.scale = (x, -0.088 + 2.2 * x * x + 0.10 * abs(z + 0.055), z), (1.2, 0.55, 1.0)
        p.crumbs.append(q)
    return p


def feet(p, m, skin):
    """Bare feet for a figure that has its shoes off."""
    p.toes = []
    for i, lg in enumerate(p.g.legs):
        s = -1 if i == 0 else 1
        show([o for o in fam(lg) if o.type == "MESH" and (o.name.startswith("h_snk"))], False)
        b = H.empty("dr_foot", lg, (s * 0.093, -0.012, -lg.location.z))
        GK._last([(0.066, 0.016, 0.004, 0.050), (0.058, 0.030, 0.0, 0.066), (0.020, 0.034, 0.0, 0.082), (-0.030, 0.034, 0.0, 0.070), (-0.085, 0.040, 0.0, 0.048), (-0.130, 0.039, 0.0, 0.034), (-0.150, 0.030, 0.002, 0.028), (-0.156, 0.010, 0.006, 0.020)], m[skin], b, "dr_ft")
        GK._tube("dr_an", [(0.050, 0.030, 0.036, 0.022), (0.100, 0.034, 0.038, 0.024), (0.170, 0.040, 0.044, 0.027)], m[skin], b)
        for j in range(5):
            o = SA.BY_ball("dr_toe", (0.0145, 0.0118, 0.0112, 0.0105, 0.0095)[j], m[skin], b, 16, 12)
            o.scale, o.location = (0.95, 1.45, 0.92), (s * (-0.026 + 0.0136 * j), -0.160 + 0.0056 * j + 0.004 * (j == 0), 0.0130)
            p.toes.append(o)


def chinaboy(m):
    """What they gave us instead: white, a blue line round his neck and his wrists, painted hair."""
    q = dict(m, bz_sk3=m["dr_cskin"], bz_hd3=m["dr_cskin"], bz_nl=m["dr_cskin"], bz_iris=m["dr_ciris"], bz_hair=m["dr_chair"], bz_boot=m["dr_china"], bz_jean=m["dr_china"])
    p = SK._kid(q, "dch", 0.68, "3", "bz_hair", "boy", "dr_cknit", jean="bz_jean")
    VI._dress(p, m, "dr_cknit", SK.JUMP, "dr_cob", 0.0, 0.0, 1.03)
    b = [o for lg in p.g.legs for o in fam(lg) if o.type == "MESH" and "boot" in o.name.lower()] + [o for o in fam(p.g.root) if o.type == "MESH" and "_bt" in o.name]
    show(b, False)
    p.boots = b
    feet(p, m, "dr_cskin")
    for lg in p.g.legs:
        s = -1 if lg == p.g.legs[0] else 1
        SA.BY_ring("dch_an", 0.0475, 0.0032, m["dr_cob"], lg, 48, 8).matrix_local = tr((s * 0.093, -0.004, 0.155 - lg.location.z)) @ rot(PI / 2, 4, "X")
    for s in (-1, 1):                                           # painted cheeks: a small round flower
        for j in range(6):
            a = 2 * PI * j / 6
            o = SA.BY_ball("dch_fl", 0.0052, m["dr_cheek"], p.h.head, 10, 8)
            q, n = skin_at(p, s * 0.040 + 0.0085 * C(a), -0.027 + 0.0085 * S(a))
            o.location, o.scale, o.rotation_euler = q, (1, 0.30, 1), n.to_track_quat("-Y", "Z").to_euler()
    p.temple = skin_at(p, -0.050, 0.050)
    return p


def skin_at(p, x, z):
    """The point of the face at x, z in the frame of the head, and which way it looks there."""
    inv = p.h.head.matrix_world.inverted()
    best = None
    bpy.context.view_layer.update()
    for o in fam(p.h.head):
        if o.type != "MESH" or len(o.data.vertices) < 3000 or not any(q and q.name.startswith("dr_cskin") for q in o.data.materials):
            continue
        L = o.matrix_world.inverted() @ p.h.head.matrix_world
        ok, q, n, _ = o.ray_cast(L @ V3((x, -0.30, z)), (L.to_3x3() @ V3((0, 1, 0))).normalized())
        if ok:
            q, n = inv @ o.matrix_world @ q, (inv @ o.matrix_world).to_3x3() @ n
            if best is None or q.y < best[0].y:
                best = (q, n.normalized() if n.y < 0 else -n.normalized())
    return best or (V3((x, -0.085, z)), V3((0, -1, 0)))


def mom_(m):
    f = dict(m, ti_sk=m["bz_sk3"], ti_hd=m["bz_hd3"], ti_nl=m["bz_nl"])
    return TG._mama(f, "dr_mumw", "bz_hair")


def sleeve(m, name, s):
    """My arm from my side."""
    import wadi as WD
    return WD.Sleeve(name, dict(m, boyskin=m["bz_hd3"], nnail=m["bz_nl"], pyj=m["dr_must"], pyja=m["dr_must"], band_=m["dr_mustd"]), s)


class Ours:
    """Our own plates, yellow and chipped, with or without dinner. set([matrix, ...], dinner)"""

    def __init__(self, m, n=4):
        a = platemesh("dr_ou", m["dr_ours"], 1.0, True)
        self.o, self.f = [a], []
        for i in range(n - 1):
            q = bpy.data.objects.new("dr_ou", a.data)
            bpy.context.scene.collection.objects.link(q)
            self.o.append(q)
        g = np.random.default_rng(12)
        for i in range(n):
            e = H.empty(f"dr_din{i}")
            for j in range(26):                                 # peas
                r, w = 0.045 * math.sqrt(g.random()), g.uniform(0, 2 * PI)
                o = SA.BY_ball("dr_pea", 0.0068, m["dr_pea"], e, 10, 8)
                o.location = (0.028 + 0.7 * r * C(w), 0.006 + r * S(w), 0.0125 + (0.009 if r < 0.016 else 0.0))
            for j in range(3):
                o = SA.BY_ball("dr_pot", 0.026, m["dr_pot"], e, 18, 12)
                o.location, o.scale = (-0.032 + 0.012 * (j % 2), -0.036 + 0.036 * j, 0.026), (1.0, 0.85, 0.78)
            self.f.append(e)
        self.p = [[o for o in fam(e) if o.type == "MESH"] for e in self.f]
        self.set()

    def set(self, L=(), dinner=False):
        for i, o in enumerate(self.o):
            on = i < len(L) and L[i] is not None
            o.hide_render = o.hide_viewport = not on
            o.matrix_world = L[i] if on else FAR
            show(self.p[i], on and dinner)
            self.f[i].matrix_world = L[i] if on else FAR


class Slice:
    """A piece of the wedding cake on one of our plates."""

    def __init__(self, m):
        e = self.e = H.empty("dr_slice")
        for z, h, k in ((0.0, 0.026, "dr_sponge"), (0.026, 0.005, "dr_jam"), (0.031, 0.026, "dr_sponge"), (0.057, 0.009, "dr_icing")):
            P = [(-0.052, -0.012), (0.045, -0.040), (0.048, 0.0), (0.045, 0.040), (-0.052, 0.012)]
            E.solid("dr_sl", [(x, y, 0.0065 + z) for x, y in P] + [(x, y, 0.0065 + z + h) for x, y in P], [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)], m[k], e, False)
        for i in range(4):
            o = SA.BY_ball("dr_slc", 0.0115, m["dr_cream"], e, 14, 10)
            o.location = (0.040, -0.033 + 0.022 * i, 0.076)
        o = SA.BY_ball("dr_slr", 0.016, m["dr_rose"], e, 14, 10)
        o.location = (0.010, 0.0, 0.080)
        self.o = [o for o in fam(e) if o.type == "MESH"]
        self.set()

    def set(self, M=None):
        show(self.o, M is not None)
        self.e.matrix_world = FAR if M is None else M


class They:
    """Nobody ever sees them. What falls through the door is their shadow: long, thin, with round flat heads like plates."""

    def __init__(self, m):
        self.o = []
        for i, (h, w) in enumerate(((2.75, 0.105), (2.35, 0.120), (2.95, 0.095))):
            e = H.empty(f"dr_they{i}")
            lathe("dr_tb", [(0.001, 0), (w * 1.3, 0.0), (w * 1.1, 0.4), (w * 0.8, h * 0.45), (w * 1.15, h * 0.66), (w * 0.9, h * 0.78), (0.030, h * 0.83), (0.026, h * 0.90), (0.001, h * 0.90)], m["dr_dark"], e, (0, 0, 0), 26)
            q = SA.BY_ball("dr_th", 0.165, m["dr_dark"], e, 28, 18)
            q.location, q.scale = (0, 0, h * 0.90 + 0.150), (1.0, 0.16, 1.0)
            arms = [[V3((s * w * 0.9, 0, h * 0.74)), V3((s * (w + 0.13), 0, h * 0.56)), V3((s * (w + 0.10), 0, h * 0.33))] for s in (-1, 1)]
            E.tubes("dr_ta2", [SA.catmull([tuple(p) for p in a], 14) for a in arms], 0.019, m["dr_dark"], e, 10)
            for s in (-1, 1):                                   # hands with four tines
                E.tubes("dr_tn", [[V3((s * (w + 0.10) + 0.017 * j, 0, h * 0.33)), V3((s * (w + 0.10) + 0.022 * j, 0, h * 0.33 - 0.17))] for j in (-1.5, -0.5, 0.5, 1.5)], 0.0065, m["dr_dark"], e, 8)
            L = [o for o in fam(e) if o.type in ("MESH", "CURVE")]
            for o in L:
                o.visible_camera = o.visible_glossy = o.visible_diffuse = o.visible_transmission = False
            self.o.append((e, L))
        self.set()

    def set(self, L=()):
        for i, (e, P) in enumerate(self.o):
            on = i < len(L) and L[i] is not None
            show(P, on)
            e.matrix_world = L[i] if on else FAR


def lady_(m, nm, wool, hair, skirt, sk="3"):
    """A woman in a long dress."""
    f = dict(m, ti_sk=m["bz_sk" + sk], ti_hd=m["bz_hd" + sk], ti_nl=m["bz_nl" + ("2" if sk == "2" else "")])
    p = TG._mama(f, wool, hair)
    a = np.linspace(0, 2 * PI, 72, endpoint=False)
    rows = [[((w + 0.012 * u * C(9 * q)) * C(q), (d + 0.012 * u * C(9 * q)) * S(q) + 0.004, z) for q in a] for z, w, d, u in
            ((0.985, 0.150, 0.118, 0), (0.93, 0.176, 0.142, 0), (0.85, 0.200, 0.168, 0.3), (0.65, 0.235, 0.212, 0.8), (0.35, 0.290, 0.275, 1.3), (0.10, 0.335, 0.320, 1.8), (0.02, 0.345, 0.330, 1.9))]
    D.loft(nm + "_skirt", rows, m[skirt], p.g.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
    return p


def couple_(m):
    """My sister and her husband."""
    b = lady_(m, "dbr", "dr_icing", "bz_hair", "dr_icing")
    g = np.random.default_rng(5)
    for i in range(16):                                         # flowers in her hair
        w = PI * (0.08 + 0.84 * i / 15)
        q = SA.BY_ball("dbr_fl", g.uniform(0.010, 0.016), m[("dr_rose", "dr_cream", "dr_icing")[i % 3]], b.h.head, 12, 9)
        q.location = V3(b.h.on(V3((C(w), 0.10, S(w))).normalized(), 0.0)) * 1.10
    a = BZL.man(m, "dgr", 1.04, (0.400, 0.235, 0.155), "dr_suit", "dr_suit", "bz_hair2", "deacon", (((0.046, -0.056, -0.040), (0.0060, -0.0030, 0.0010), 0.032), ((-0.046, -0.056, -0.040), (-0.0060, -0.0030, 0.0010), 0.032)), 61)
    BZL.nohat(a), TG.manhair(a, m, "bz_hair2", 7, 1)
    return a, b


class Party:
    """The people round the table: four of them, baked, each clapping and with a glass in the air. set([(who, matrix)])"""

    def __init__(self, m, n=14):
        W_ = (((0.046, -0.056, -0.040), (0.0050, -0.0030, 0.0010), 0.032), ((-0.046, -0.056, -0.040), (-0.0050, -0.0030, 0.0010), 0.032))
        mk = (lambda: BZL.man(m, "dga", 1.02, (0.300, 0.165, 0.100), "dr_leafc", "dr_suit", "bz_hair2", "deacon", W_, 62), lambda: lady_(m, "dgb", "dr_rosec", "bz_hair2", "dr_rosec", "2"),
              lambda: BZL.man(m, "dgc", 0.98, (0.520, 0.330, 0.240), "dr_mumw", "dr_cord", "bz_grey", "deacon", W_, 63), lambda: lady_(m, "dgd", "dr_must", "bz_grey", "dr_cord"))
        self.me = []
        for i, f in enumerate(mk):
            p = f()
            man = i in (0, 2)
            if man:
                BZL.nohat(p), TG.manhair(p, m, "bz_hair2" if i == 0 else "bz_grey", 8 + i, 1)
            for q in range(2):
                if q == 0:                                      # clapping
                    h = [B.grip(V3((s * 0.030, -0.330, 1.200)), V3((s * 0.10, -0.42, 0.90)), V3((-s, -0.05, 0.05))) for s in (-1, 1)]
                else:                                           # a glass in the air
                    h = [B.grip(V3((-0.235, -0.300, 1.560)), V3((0.25, -0.30, 0.92)), V3((0.55, -0.80, 0.0))), None]
                face = dict(lids=0.9, smile=0.75, jaw=0.45 if q else 0.2)
                kw = dict(hands=tuple(h), hint=(0.62, 0.45, -0.62), nod=-0.05)
                p.pose(Matrix.Identity(4), face, None, **kw) if man else p.pose(Matrix.Identity(4), face, **kw)
                for hd in p.g.hands:
                    hd.set((0.10, 0.10, 0.14, 0.20), 0.2) if q == 0 else hd.set((0.9, 0.95, 1.0, 1.05), 0.6)
                bpy.context.view_layer.update()
                import belfry as BF
                L = [o for o in BF.objs_(p) if o.type in ("MESH", "CURVE")]
                gl = []
                if q:
                    o = lathe("dga_gl", [(0.026, 0.001), (0.006, 0.006), (0.0045, 0.07), (0.020, 0.095), (0.032, 0.13), (0.029, 0.165), (0.027, 0.165), (0.018, 0.098), (0.001, 0.09)], m["dr_glass"], None, (0, 0, 0), 20, False)
                    o.matrix_world = tr((-0.205, -0.355, 1.600)) @ rot(0.12, 4, "Y")
                    gl = [o]
                    bpy.context.view_layer.update()
                self.me.append(MC.bake(f"dr_guest{i}{q}", L + gl))
                for o in gl:
                    bpy.data.objects.remove(o)
            for nm in [o.name for o in L]:
                if nm in bpy.data.objects:
                    bpy.data.objects.remove(bpy.data.objects[nm])
        self.o = [MC.put(f"dr_gu{i}", self.me[i % 8], FAR, None) for i in range(n)]
        self.set()

    def set(self, L=()):
        for i, o in enumerate(self.o):
            on = i < len(L)
            o.hide_render = o.hide_viewport = not on
            if on:
                o.data = self.me[L[i][0]]
            o.matrix_world = L[i][1] if on else FAR


class Drops:
    """Water that falls off something that has just been washed. set([(x, y, z0, z1)], t)."""

    def __init__(self, m, n=60):
        self.n = n
        self.f = BZL.Flocks("dr_drops", n, m["dr_dew"], 0.0042, 5)
        g = np.random.default_rng(2)
        self.p, self.v = g.random(n), g.uniform(0.7, 1.5, n)
        self.f.set(None)

    def set(self, L=(), t=0.0):
        if not L:
            self.f.set(None)
            return
        P = np.full((self.n, 3), -400.0)
        for i in range(self.n):
            x, y, a, b = L[i % len(L)]
            u = (t * self.v[i] + self.p[i]) % 1.0
            h = 4.9 * (max(0.0, u - 0.35) / self.v[i]) ** 2
            if a - h > b:
                P[i] = (x, y, a - h)
        self.f.set(P)

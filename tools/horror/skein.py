"""EP109: wool. A sweater that comes undone, the thread that leaves the house through the mail slot, the family's one big room, my room upstairs,
a waterfall made of knitting for the old story, the hedge outside, and what is at the other end: one sweater with eight sleeves.
Everything knitted is a net of quads whose uv counts stitches, so it can be laid out anew for every picture and still keep its rows.
The big room is the origin (front wall at y = 5.6, looks to -Y; stairs on the left), my room x = 40, outside x = 80, the story x = 120. Metres.
MUSTARD YELLOW belongs to the wool of my sweater, wherever it goes."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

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
import duckwell as DW
import eire as E
import gamp as GM_
import ginkgo as GK
import gott as GT
import gumnut as GN
import hag as H
import haricot as HC
import machi as MA
import marche as MC
import ruban as RU
import salar as SA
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
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
FAR = tr((0, 0, -300))
WX, FY, KY, HH, UP = 2.7, 5.6, -2.2, 2.7, 2.8                   # the big room: half its width, front wall, back wall, height, the floor above
SLOT = V3((0.0, FY, 0.90))                                      # the mail slot, seen from inside
RX, RW, R0, R1 = 40.0, 1.7, -1.6, 3.2                           # my room
RDOOR = 0.95                                                    # its door (x), in the far wall
OX, SX = 80.0, 120.0
SG, SR = 0.25, 0.20                                             # a stair: how deep, how high
MUST, MUSTD = (0.640, 0.355, 0.026), (0.440, 0.225, 0.014)


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- materials
def knit(name, cols, band=9.0, depth=0.0032, dark=0.36):
    """Knitting: u counts the stitches side by side, v the rows. cols: stripes, band rows each."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p, N, L = nt.nodes["Principled BSDF"], (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new

    def M(op, a, b=None):
        q = N("Math")
        q.operation = op
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                q.inputs[i].default_value = x
            else:
                L(x, q.inputs[i])
        return q.outputs[0]
    sp = N("SeparateXYZ")
    L(N("TexCoord").outputs["UV"], sp.inputs[0])
    u, v = sp.outputs[0], sp.outputs[1]
    fu = M("FRACT", u)
    d = M("ABSOLUTE", M("SUBTRACT", fu, 0.5))
    ph = M("FRACT", M("SUBTRACT", v, M("MULTIPLY", d, 1.25)))   # every stitch is a V
    a = M("POWER", M("SINE", M("MULTIPLY", ph, PI)), 0.65)
    b = M("POWER", M("SINE", M("MULTIPLY", M("FRACT", M("MULTIPLY", fu, 2.0)), PI)), 0.55)
    h = M("MULTIPLY", a, b)
    rp = N("ValToRGB")
    e = rp.color_ramp
    e.interpolation = "CONSTANT"
    n = len(cols)
    e.elements[0].color = (*cols[0], 1)
    if n > 1:
        e.elements[1].position, e.elements[1].color = 1 / n, (*cols[1], 1)
        for i in range(2, n):
            e.elements.new(i / n).color = (*cols[i], 1)
    else:
        e.elements[1].color = (*cols[0], 1)
    L(M("FRACT", M("DIVIDE", M("SUBTRACT", v, M("MULTIPLY", d, 1.25)), band * n)), rp.inputs[0])
    no = N("TexNoise")
    L(N("TexCoord").outputs["UV"], no.inputs["Vector"])
    no.inputs["Scale"].default_value = 3.1
    mx = N("Mix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs[0].default_value = 1.0
    k = M("MULTIPLY", M("ADD", M("MULTIPLY", h, 1 - dark), dark), M("ADD", M("MULTIPLY", no.outputs[0], 0.34), 0.83))
    g = N("CombineColor")
    for i in range(3):
        L(k, g.inputs[i])
    L(rp.outputs[0], mx.inputs[6]), L(g.outputs[0], mx.inputs[7]), L(mx.outputs[2], p.inputs["Base Color"])
    bu = N("Bump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 1.0, depth
    L(h, bu.inputs["Height"]), L(bu.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.92, 0.18
    p.inputs["Sheen Weight"].default_value, p.inputs["Sheen Roughness"].default_value = 0.30, 0.45
    p.inputs["Sheen Tint"].default_value = (*[0.5 + 0.5 * c for c in cols[0]], 1)
    return m


def yarn(name, col, dark=0.40):
    """Two plies twisted round each other: u goes round the thread once, v along it."""
    m = knit(name, [col], depth=0.0010)
    nt = m.node_tree
    p, N, L = nt.nodes["Principled BSDF"], (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    sp, a, b, c, d, e, f = N("SeparateXYZ"), N("Math"), N("Math"), N("Math"), N("Math"), N("Math"), N("CombineColor")
    L(N("TexCoord").outputs["UV"], sp.inputs[0])
    a.operation, b.operation, c.operation, d.operation, e.operation = "MULTIPLY_ADD", "FRACT", "MULTIPLY", "SINE", "MULTIPLY_ADD"
    a.inputs[1].default_value = 2.0
    L(sp.outputs[0], a.inputs[0]), L(sp.outputs[1], a.inputs[2]), L(a.outputs[0], b.inputs[0]), L(b.outputs[0], c.inputs[0])
    c.inputs[1].default_value = PI
    L(c.outputs[0], d.inputs[0]), L(d.outputs[0], e.inputs[0])
    e.inputs[1].default_value, e.inputs[2].default_value = 1 - dark, dark
    mx = N("Mix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs[0].default_value, mx.inputs[6].default_value = 1.0, (*col, 1)
    for i in range(3):
        L(e.outputs[0], f.inputs[i])
    L(f.outputs[0], mx.inputs[7]), L(mx.outputs[2], p.inputs["Base Color"])
    bu = N("Bump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.8, 0.0012
    L(d.outputs[0], bu.inputs["Height"]), L(bu.outputs[0], p.inputs["Normal"])
    return m


COUCH, CREAM, ICE, SAGE, LILAC, SLATE, DEEP = (0.030, 0.150, 0.200), (0.560, 0.540, 0.500), (0.300, 0.440, 0.520), (0.100, 0.230, 0.200), (0.330, 0.310, 0.440), (0.090, 0.115, 0.150), (0.018, 0.050, 0.085)


def mats():
    m = AK.mats()
    n, g = D.mat, Q.gloss
    m["yn_knit"], m["yn_rib"], m["yn_yarn"] = knit("yn_knit", [MUST]), knit("yn_rib", [MUST, MUSTD], 0.5), yarn("yn_yarn", (0.760, 0.430, 0.034))
    m["yn_white"] = yarn("yn_white", (0.700, 0.720, 0.740))
    m["yn_nap"] = GN.tonemat("yn_nap", 0.7, 0.15, 0.35)
    # the house: dusty teal, grey blue, pale wood
    m["yn_walx"], m["yn_waly"] = (VD.stripes("yn_wal" + a.lower(), [(0.150, 0.290, 0.320), (0.175, 0.325, 0.355)], 0.110, a, 0.05, 0.0) for a in "XY")
    m["yn_rox"], m["yn_roy"] = (VD.stripes("yn_ro" + a.lower(), [(0.250, 0.330, 0.440), (0.290, 0.375, 0.480), (0.250, 0.330, 0.440), (0.400, 0.470, 0.540)], 0.300, a, 0.05, 0.0) for a in "XY")
    m["yn_ceil"] = n("yn_ceil", (0.470, 0.510, 0.520), 0.95, (0.430, 0.470, 0.480), 5, 0.05)
    m["yn_trim"], m["yn_floor"] = n("yn_trim", (0.560, 0.600, 0.610), 0.6, (0.510, 0.545, 0.555), 30, 0.08), BC.boards("yn_floor", (0.215, 0.180, 0.160), (0.120, 0.096, 0.084))
    m["yn_step"], m["yn_rail"] = n("yn_step", (0.150, 0.125, 0.112), 0.55, (0.105, 0.086, 0.076), 14, 0.15), n("yn_rail", (0.120, 0.098, 0.090), 0.45, (0.085, 0.068, 0.062), 20, 0.10)
    m["yn_door"], m["yn_doord"] = n("yn_door", (0.085, 0.175, 0.330), 0.45, (0.070, 0.150, 0.290), 30, 0.08), n("yn_doord", (0.030, 0.062, 0.125), 0.5)
    m["yn_nick"] = BI._metal(n("yn_nick", (0.560, 0.580, 0.600), 0.30, (0.480, 0.500, 0.520), 60, 0.08), 0.45)
    m["yn_void"] = n("yn_void", (0.003, 0.004, 0.006), 1.0)
    q = V.emit("yn_win", (0.200, 0.330, 0.620), 0.55)
    m["yn_win"], m["_wind"] = q[0], q[1]
    m["yn_rug"] = VD.stripes("yn_rug", [(0.060, 0.120, 0.220), (0.400, 0.470, 0.520), (0.060, 0.120, 0.220), (0.110, 0.260, 0.300)], 0.42, "Y", 0.6, 0.004)
    m["yn_couch"], m["yn_couchd"] = n("yn_couch", COUCH, 0.95, tuple(0.72 * q for q in COUCH), 210, 0.5), n("yn_couchd", tuple(0.55 * q for q in COUCH), 0.95)
    m["yn_pil"] = VD.stripes("yn_pil", [ICE, CREAM], 0.11, "X", 0.5, 0.002)
    q = V.emit("yn_shade", (1.0, 0.86, 0.72), 1.0)
    m["yn_shade"], m["_shade"] = q[0], q[1].inputs["Emission Strength"]
    m["yn_fridge"], m["yn_seal"] = g(n("yn_fridge", (0.420, 0.500, 0.520), 0.3), 0.25, 0.5), n("yn_seal", (0.040, 0.050, 0.056), 0.7)
    q = V.emit("yn_cold", (0.86, 0.94, 1.0), 0.0)
    m["yn_cold"], m["_cold"] = q[0], q[1].inputs["Emission Strength"]
    m["yn_cab"], m["yn_top"] = n("yn_cab", (0.105, 0.190, 0.240), 0.5, (0.090, 0.165, 0.210), 20, 0.06), g(n("yn_top", (0.330, 0.340, 0.345), 0.4, (0.240, 0.250, 0.258), 60, 0.05), 0.3, 0.4)
    m["yn_paper"], m["yn_ink"] = n("yn_paper", (0.620, 0.640, 0.640), 0.8), n("yn_ink", (0.045, 0.070, 0.120), 0.8)
    m["yn_steel"], m["yn_grip"] = BI._metal(n("yn_steel", (0.600, 0.620, 0.640), 0.22), 1.0), g(n("yn_grip", (0.030, 0.130, 0.170), 0.4), 0.35, 0.4)
    m["yn_bowl"], m["yn_milk"] = g(n("yn_bowl", (0.300, 0.420, 0.500), 0.3), 0.18, 0.5), g(n("yn_milk", (0.720, 0.710, 0.680), 0.3), 0.2, 0.4)
    # people
    m["yn_tee"], m["yn_teed"] = n("yn_tee", (0.470, 0.540, 0.590), 0.95, (0.430, 0.500, 0.550), 240, 0.15), n("yn_teed", (0.180, 0.260, 0.330), 0.95)
    m["yn_jean"] = n("yn_jean", (0.050, 0.078, 0.130), 0.95, (0.038, 0.060, 0.102), 260, 0.35)
    m["yn_bro"], m["yn_brod"] = n("yn_bro", SAGE, 0.95, tuple(0.8 * q for q in SAGE), 200, 0.4), n("yn_brod", tuple(0.62 * q for q in SAGE), 0.95)
    m["yn_mom"], m["yn_dad"] = n("yn_mom", LILAC, 0.95, tuple(0.8 * q for q in LILAC), 220, 0.4), VD.stripes("yn_dad", [(0.150, 0.190, 0.250), (0.120, 0.155, 0.210), (0.330, 0.390, 0.430)], 0.13, "Z", 0.3, 0.002)
    m["yn_cup"], m["yn_foam"] = g(n("yn_cup", (0.024, 0.028, 0.036), 0.4), 0.3, 0.5), n("yn_foam", (0.070, 0.076, 0.090), 0.95)
    # what comes from outside: our things, knitted
    for k, c, b in (("yn_g0", [COUCH, tuple(1.7 * q for q in COUCH)], 7), ("yn_g1", [CREAM, ICE], 6), ("yn_g2", [MUST], 9), ("yn_g3", [SAGE, tuple(1.8 * q for q in SAGE), SLATE], 5), ("yn_g4", [LILAC, SLATE], 8), ("yn_g5", [MUST], 9), ("yn_g6", [ICE], 9), ("yn_g7", [SLATE, CREAM, COUCH], 6), ("yn_gb", [DEEP, SLATE], 10)):
        m[k] = knit(k, c, b, 0.0050)
    # the story, knitted from beginning to end
    m["yn_wat"], m["yn_fall"] = knit("yn_wat", [(0.030, 0.130, 0.260), (0.045, 0.185, 0.330)], 4, 0.006), knit("yn_fall", [(0.300, 0.460, 0.580), (0.430, 0.570, 0.660), (0.250, 0.410, 0.540)], 3, 0.008)
    m["yn_moss"], m["yn_hill"], m["yn_sky"] = knit("yn_moss", [(0.060, 0.140, 0.110)], 9, 0.008), knit("yn_hill", [(0.055, 0.110, 0.150)], 9, 0.012), knit("yn_sky", [(0.170, 0.260, 0.370)], 9, 0.012)
    m["yn_stone"], m["yn_stone2"] = knit("yn_stone", [(0.180, 0.200, 0.225)], 9, 0.006), knit("yn_stone2", [(0.120, 0.138, 0.165)], 9, 0.006)
    m["yn_puff"] = n("yn_puff", (0.620, 0.700, 0.740), 0.95, (0.470, 0.570, 0.630), 24, 1.0)
    m["yn_bark"], m["yn_wood"] = knit("yn_bark", [(0.120, 0.075, 0.055), (0.095, 0.058, 0.043)], 3, 0.006), knit("yn_wood", [(0.330, 0.230, 0.170), (0.240, 0.160, 0.115)], 1.5, 0.004)
    m["yn_pine"] = knit("yn_pine", [(0.030, 0.100, 0.085), (0.040, 0.125, 0.100)], 5, 0.008)
    m["yn_flesh"], m["yn_work"], m["yn_trou"], m["yn_cap"] = knit("yn_flesh", [(0.500, 0.320, 0.225)], 9, 0.0016, 0.62), knit("yn_work", [(0.075, 0.110, 0.190)], 9, 0.003), knit("yn_trou", [(0.190, 0.205, 0.215)], 9, 0.003), knit("yn_cap", [(0.022, 0.018, 0.018)], 9, 0.003)
    m["yn_spid"], m["yn_eye"] = n("yn_spid", (0.085, 0.110, 0.300), 0.95, (0.055, 0.072, 0.220), 90, 0.5), g(n("yn_eye", (0.80, 0.82, 0.84), 0.3), 0.2, 0.5)
    # outside
    m["yn_clap"] = VD.stripes("yn_clap", [(0.260, 0.340, 0.390), (0.220, 0.295, 0.345)], 0.150, "Z", 0.9, 0.001)
    m["yn_path"] = n("yn_path", (0.170, 0.180, 0.195), 0.95, (0.110, 0.118, 0.130), 8, 0.6)
    m["yn_leaf"] = GN.tonemat("yn_leaf", 0.5, 0.25, 0.2)
    m["yn_hedge"], m["yn_twig"] = n("yn_hedge", (0.026, 0.070, 0.052), 0.55, (0.014, 0.042, 0.034), 6, 0.2), n("yn_twig", (0.060, 0.045, 0.036), 0.9)
    return m


# ---------------------------------------------------------------- nets
class Net:
    """n rings of k points, laid again whenever somebody asks. put(P (n, k, 3), row of every ring, stitches round)."""

    def __init__(self, name, n, k, m, par=None, closed=True):
        self.n, self.k, self.closed = n, k, closed
        kk = k if closed else k - 1
        j, i = np.meshgrid(np.arange(n - 1), np.arange(kk), indexing="ij")
        F = np.stack([j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i], -1).reshape(-1, 4)
        self.o = E.solid(name, np.zeros((n * k, 3)), F.tolist(), m, par)
        self.o.data.uv_layers.new(name="UVMap")
        self.J, self.I = np.stack([j, j, j + 1, j + 1], -1).reshape(-1), np.stack([i, i + 1, i + 1, i], -1).reshape(-1)
        self.w = k if closed else k - 1
        self.set()

    def set(self):
        self.o.hide_render = self.o.hide_viewport = True

    def put(self, P, rows=None, W=20, u0=0.0):
        me = self.o.data
        me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel())
        if rows is not None:
            uv = np.stack([self.I * (W / self.w) + u0, np.asarray(rows, float)[self.J]], -1)
            me.uv_layers[0].data.foreach_set("uv", uv.astype(np.float32).ravel())
        me.update()
        self.o.hide_render = self.o.hide_viewport = False
        return self


def along(P, n, u0=0.0, u1=1.0, fine=140):
    """A smooth line through the points P; n places at even distances between u0 and u1 of it: points, sides, ups, metres from the start, u."""
    P = [V3(p) for p in P]
    X = np.array([tuple(p) for p in D.bez(P, max(fine, 8 * len(P)))]) if len(P) > 2 else np.linspace(P[0], P[1], fine)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
    keep = np.concatenate([[True], np.diff(s) > 1e-7])
    X, s = X[keep], s[keep]
    u = np.linspace(u0, u1, n)
    w = u * s[-1]
    Y = np.stack([np.interp(w, s, X[:, i]) for i in range(3)], 1)
    t = np.gradient(Y, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12
    a = np.array((1.0, 0, 0)) if abs(t[0, 0]) < 0.8 else np.array((0, 0, 1.0))
    A_ = np.empty_like(Y)
    for i in range(n):
        a = a - t[i] * a.dot(t[i])
        a /= math.sqrt(a.dot(a)) + 1e-12
        A_[i] = a
    return Y, A_, np.cross(t, A_), w, u


class Limb(Net):
    """A knitted tube along any line. lay(points, radii along the whole line, u0, u1: the piece of it that is still there)."""

    def __init__(self, name, m, n=44, k=26, par=None, W=26, row=0.0105):
        super().__init__(name, n, k, m, par)
        self.W, self.row = W, row

    def lay(self, P=None, R=None, u0=0.0, u1=1.0, wob=0.0, seed=0.0, fray=0.0):
        if P is None or u1 - u0 < 0.004:
            return self.set()
        Y, a, b, w, u = along(P, self.n, u0, u1)
        r = np.interp(u, np.linspace(0, 1, len(R)), R)
        g = 2 * PI * np.arange(self.k) / self.k
        q = r[:, None] * (1 + wob * (np.sin(2 * g + 5 * u[:, None] + seed) + 0.6 * np.sin(3 * g - 9 * u[:, None] + 2 * seed)))
        X = Y[:, None] + q[..., None] * (np.cos(g)[None, :, None] * a[:, None] + np.sin(g)[None, :, None] * b[:, None])
        if fray:                                                # the open edge: loops that hold on to nothing
            t = np.cross(a, b)
            X[-1] += t[-1] * (fray * np.sin(self.k / 2 * g + 0.4))[:, None]
        return self.put(X, w / self.row, self.W)


class Thread(Net):
    """One thread. lay(points, r)"""

    def __init__(self, name, m, n=260, k=7):
        super().__init__(name, n, k, m)

    def lay(self, P=None, r=0.0034, run=0.0, u0=0.0, u1=1.0, fine=0):
        """run: how far the wool has slipped along itself."""
        if P is None:
            return self.set()
        Y, a, b, w, u = along(P, self.n, u0, u1, fine or 260)
        g = 2 * PI * np.arange(self.k) / self.k
        X = Y[:, None] + r * (np.cos(g)[None, :, None] * a[:, None] + np.sin(g)[None, :, None] * b[:, None])
        return self.put(X, (w + run) / (4.6 * r), 1)


def bow(m, name, s=1.0, key="yn_yarn"):
    """A small, very neat bow. It looks to -Y; the knot is the origin."""
    e = H.empty(name)
    L = []
    for q in (-1, 1):
        L.append([(q * (0.004 + 0.052 * S(PI * u) ** 0.8 * (0.55 + 0.45 * u) * 1.05), -0.004 - 0.010 * S(PI * u), 0.030 * S(2 * PI * u) * (1 if u < 0.5 else 0.75) + 0.006 * S(PI * u)) for u in np.linspace(0, 1, 26)])
        L.append([(q * (0.004 + 0.026 * u + 0.006 * S(3 * u)), -0.006 - 0.006 * S(2.4 * u), -0.004 - 0.062 * u) for u in np.linspace(0, 1, 14)])
    E.tubes(name + "_l", [[tuple(s * c for c in p) for p in q] for q in L], 0.0036 * s, m[key], e, 9)
    o = SA.BY_ball(name + "_k", 0.0078 * s, m[key], e, 20, 14)
    o.scale, o.location = (1.0, 0.8, 1.15), (0, -0.006 * s, 0)
    return e


def knot(m, name, s=1.0):
    """Two ends that have become one: a trefoil, pulled tight."""
    e = H.empty(name)
    T_ = np.linspace(0, 2 * PI, 90)
    E.tubes(name + "_k", [[(s * 0.0075 * (S(a) + 2 * S(2 * a)) * 0.62, s * 0.0052 * -S(3 * a), s * 0.0075 * (C(a) - 2 * C(2 * a)) * 0.62) for a in T_]], 0.0038 * s, m["yn_yarn"], e, 9)
    for q in (-1, 1):
        E.tubes(name + "_t", [[(q * 0.008 * s, -0.004 * s, 0.004 * s), (q * 0.016 * s, -0.010 * s, 0.014 * s), (q * 0.020 * s, -0.012 * s, 0.028 * s)]], 0.0032 * s, m["yn_yarn"], e, 9)
    return e


# ---------------------------------------------------------------- the front door
class Door:
    """The front door: hinge at the origin, the leaf goes to -X (0.92), inside is -Y. The slot sits in its middle. set(open, flap)"""
    W, Z, HW, HT = 0.92, SLOT.z, 0.150, 0.038

    def __init__(self, m, par, at):
        w, h, z, a, b = self.W, 2.04, self.Z, self.HW, self.HT
        e = self.e = H.empty("yn_dh", par, at)
        o = RI.plate("yn_leaf", [(-w, 0.008), (0, 0.008), (0, h), (-w, h)], 0.044, m["yn_door"], [[(-w / 2 - a, z - b), (-w / 2 - a, z + b), (-w / 2 + a, z + b), (-w / 2 + a, z - b)]])
        o.parent = e
        for z0, z1 in ((0.16, z - 0.15), (z + 0.15, 1.90)):     # panels: raised frames on both sides
            x0, x1 = -w + 0.12, -0.12
            for s in (-1, 1):
                for i, (px, pz, sx, sz) in enumerate((((x0 + x1) / 2, z0, x1 - x0, 0.026), ((x0 + x1) / 2, z1, x1 - x0, 0.026), (x0, (z0 + z1) / 2, 0.026, z1 - z0), (x1, (z0 + z1) / 2, 0.026, z1 - z0))):
                    bx("yn_pan", (px, s * (0.0250 + 0.0012 * (i > 1)), pz), (sx + 0.02, 0.012, sz), m["yn_door"], e, 0.004)
        for s in (-1, 1):                                       # the slot's plate, inside and outside
            q = RI.plate("yn_sp", [(-a - 0.028, -b - 0.026), (a + 0.028, -b - 0.026), (a + 0.028, b + 0.026), (-a - 0.028, b + 0.026)], 0.006, m["yn_nick"], [[(-a, -b), (-a, b), (a, b), (a, -b)]])
            q.parent, q.matrix_local = e, tr((-w / 2, s * 0.0252, z))
            k = lathe("yn_kn", [(0.0001, 0.062), (0.018, 0.060), (0.027, 0.048), (0.027, 0.038), (0.016, 0.026), (0.010, 0.018), (0.010, 0.006), (0.026, 0.004), (0.028, 0.0)], m["yn_nick"], e, (0, 0, 0), 32, False)
            k.matrix_local = tr((-w + 0.070, s * 0.022, 1.02)) @ rot(-s * -PI / 2, 4, "X")
        f = self.fl = H.empty("yn_fl", e, (-w / 2, -0.0305, z + b + 0.004))
        bx("yn_flap", (0, 0, -b - 0.004), (2 * a + 0.016, 0.004, 2 * b + 0.014), m["yn_nick"], f, 0.0015)
        E.tubes("yn_flh", [[(-a - 0.012, 0.0, 0.0), (a + 0.012, 0.0, 0.0)]], 0.0036, m["yn_nick"], f, 10)
        self.void = bx("yn_dark", (-w / 2, 0.13, z), (0.50, 0.004, 0.30), m["yn_void"], e, 0.0)
        self.obs = [o for o in fam(e) if o.type != "EMPTY" and o is not self.void]

    def set(self, open_=0.0, flap=0.0, void=True):
        self.e.rotation_euler.z = open_
        self.fl.rotation_euler.x = -flap
        show([self.void], void and open_ < 0.01)


def rects(x0, x1, z0, z1, holes):
    """A wall with holes (a0, a1, b0, b1) as rectangles."""
    xs = sorted({x0, x1, *[h[0] for h in holes], *[h[1] for h in holes]})
    for a, b in zip(xs, xs[1:]):
        cuts = sorted((h[2], h[3]) for h in holes if h[0] <= a + 1e-6 and h[1] >= b - 1e-6)
        z = z0
        for c, d in cuts:
            if c > z + 1e-6:
                yield a, b, z, c
            z = d
        if z1 > z + 1e-6:
            yield a, b, z, z1


def wallx(name, x0, x1, y, z0, z1, m, par, holes=()):
    for a, b, c, d in rects(x0, x1, z0, z1, holes):
        AK.K_sheet(name, lambda u, v, a=a, b=b, c=c, d=d: (a + (b - a) * u, np.full_like(u, y), c + (d - c) * v), 3, 3, m, par)


def wally(name, y0, y1, x, z0, z1, m, par, holes=()):
    for a, b, c, d in rects(y0, y1, z0, z1, holes):
        AK.K_sheet(name, lambda u, v, a=a, b=b, c=c, d=d: (np.full_like(u, x), a + (b - a) * u, c + (d - c) * v), 3, 3, m, par)


def flat_(name, x0, x1, y0, y1, z, m, par):
    return AK.K_sheet(name, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, np.full_like(u, z)), 3, 3, m, par)


def skirting(m, par, *runs):
    for a, b in runs:
        a, b = V3((*a, 0.065)), V3((*b, 0.065))
        d = b - a
        sx, sy = (abs(d.x), 0.022) if abs(d.x) > abs(d.y) else (0.022, abs(d.y))
        bx("yn_sk", tuple((a + b) / 2), (sx, sy, 0.13), m["yn_trim"], par, 0.004)


def window(m, par, x0, x1, z0, z1, y, s=-1):
    """In a wall that looks to s*Y: a pane of evening, a cross, a frame, a sill."""
    k = 0.075
    bx("yn_gl", ((x0 + x1) / 2, y - s * 0.05, (z0 + z1) / 2), (x1 - x0, 0.006, z1 - z0), m["yn_win"], par, 0.0)
    for z in (z0 - k / 2, z1 + k / 2):
        bx("yn_fr", ((x0 + x1) / 2, y + s * 0.012, z), (x1 - x0 + 2 * k, 0.05, k), m["yn_trim"], par, 0.004)
    for x in (x0 - k / 2, x1 + k / 2):
        bx("yn_fr", (x, y + s * 0.0112, (z0 + z1) / 2), (k, 0.05, z1 - z0), m["yn_trim"], par, 0.004)
    bx("yn_mu", ((x0 + x1) / 2, y - s * 0.030, (z0 + z1) / 2), (0.032, 0.03, z1 - z0), m["yn_trim"], par, 0.0), bx("yn_mu", ((x0 + x1) / 2, y - s * 0.0305, (z0 + z1) / 2), (x1 - x0, 0.03, 0.032), m["yn_trim"], par, 0.0)
    bx("yn_sil", ((x0 + x1) / 2, y + s * 0.060, z0 - k - 0.012), (x1 - x0 + 0.26, 0.12, 0.030), m["yn_trim"], par, 0.006)


def frame(m, par, x0, x1, z1, y, s=-1, k=0.085):
    for x in (x0 - k / 2, x1 + k / 2):
        bx("yn_df", (x, y + s * 0.010, z1 / 2), (k, 0.046, z1), m["yn_trim"], par, 0.004)
    bx("yn_df", ((x0 + x1) / 2, y + s * 0.011, z1 + k / 2), (x1 - x0 + 2 * k, 0.046, k), m["yn_trim"], par, 0.004)


# ---------------------------------------------------------------- the big room
def step(i):
    """Stair i (0 = the lowest): where its tread begins (y) and how high it is."""
    return 4.50 - SG * i, SR * (i + 1)


STX = -2.22                                                     # the middle of the stairs


class Living:
    """Kitchen at the back, couch in the middle, front door ahead, stairs on the left. set(on, open_, flap)"""

    def __init__(self, m):
        e = self.e = H.empty("yn_liv")
        self.m = m
        w, dx = WX, 0.46
        flat_("yn_flr", -w, w, KY, FY, 0.0, m["yn_floor"], e)
        wallx("yn_w", -w, w, FY, 0, UP + 2.6, m["yn_walx"], e, [(-dx, dx, 0, 2.05), (-1.50, -0.86, 1.05, 2.05), (1.05, 2.15, 0.95, 2.05)])
        wallx("yn_w", -w, w, KY, 0, HH, m["yn_walx"], e, [])
        wally("yn_w", KY, FY, w, 0, HH, m["yn_waly"], e), wally("yn_w", -2.4, FY, -w, 0, UP + 2.6, m["yn_waly"], e)
        # the ceiling leaves out the stairs
        flat_("yn_c", -1.72, w, KY, FY, HH, m["yn_ceil"], e), flat_("yn_c", -w, -1.72, KY, 0.95, HH, m["yn_ceil"], e)
        wally("yn_w", 0.95, FY, -1.72, HH, UP + 2.6, m["yn_waly"], e), flat_("yn_c", -w, -1.72, -2.4, FY, UP + 2.6, m["yn_ceil"], e)
        bx("yn_edge", (-1.72, (0.95 + FY) / 2, HH + 0.05), (0.03, FY - 0.95, 0.12), m["yn_trim"], e, 0.0)
        flat_("yn_up", -w, -1.72, -2.4, 0.98, UP, m["yn_floor"], e), wallx("yn_w", -w, -1.72, -2.4, UP, UP + 2.6, m["yn_walx"], e)
        wally("yn_w", -2.4, 0.95, -1.72, UP, UP + 2.6, m["yn_waly"], e)
        # stairs, stringer, banister
        for i in range(14):
            y, z = step(i)
            bx("yn_tr", (STX, y - SG / 2 + 0.012, z - 0.016), (0.94, SG + 0.024, 0.032), m["yn_step"], e, 0.006)
            bx("yn_ri", (STX, y - 0.008, z - SR / 2 - 0.016), (0.92, 0.016, SR - 0.03), m["yn_trim"], e, 0.0)
        P = [(4.51, 0.0), (4.51, SR - 0.03)] + [q for i in range(14) for q in ((step(i)[0] + 0.0, step(i)[1] - 0.033), (step(i)[0] - SG, step(i)[1] - 0.033))] + [(0.99, 0.0)]
        o = RI.plate("yn_str", P, 0.03, m["yn_waly"])
        o.parent, o.matrix_local = e, tr((-1.755, 0, 0)) @ rot(G2, 4, "Z")
        L = []
        for i in range(13):
            for d in (0.06, 0.185):
                y, z = step(i)
                L.append([(-1.755, y - d, z - 0.01), (-1.755, y - d, z + 0.80 + SR * (d / SG))])
        E.tubes("yn_spin", L, 0.0105, m["yn_trim"], e, 10)
        a, b = V3((-1.755, 4.52, 0.99)), V3((-1.755, 1.10, 0.99 + SR / SG * 3.42))
        q = bx("yn_hr", (0, 0, 0), (0.052, (b - a).length, 0.052), m["yn_rail"], None, 0.016)
        q.parent, q.matrix_local = e, tr((a + b) / 2) @ rot(-math.atan2(b.z - a.z, a.y - b.y), 4, "X")
        self.post = V3((-1.755, 4.60, 0))
        bx("yn_np", (-1.755, 4.60, 0.54), (0.090, 0.090, 1.08), m["yn_rail"], e, 0.008), SA.BY_ball("yn_npb", 0.056, m["yn_rail"], e, 28, 20).__setattr__("location", (-1.755, 4.60, 1.125))
        # the front: door, windows, mat, hooks and coats, shoes
        frame(m, e, -dx, dx, 2.05, FY)
        self.door = Door(m, e, (dx, FY + 0.012, 0))
        window(m, e, -1.50, -0.86, 1.05, 2.05, FY), window(m, e, 1.05, 2.15, 0.95, 2.05, FY)
        flat_("yn_porch", -1.6, 1.6, FY + 0.03, FY + 3.2, -0.02, m["yn_path"], e)
        bx("yn_mat", (0, 5.22, 0.007), (0.74, 0.44, 0.014), m["yn_rug"], e, 0.004)
        for x, s in ((0.86, 1), (2.34, -1)):
            BL.curtain("yn_cur", x, x + s * 0.30, FY - 0.10, 0.30, 2.22, m["yn_g6"] if False else m["yn_teed"], e)
        E.tubes("yn_crod", [[(0.80, FY - 0.10, 2.24), (2.42, FY - 0.10, 2.24)]], 0.010, m["yn_nick"], e, 10)
        skirting(m, e, ((-1.72, FY - 0.012), (-0.55, FY - 0.012)), ((0.55, FY - 0.012), (w, FY - 0.012)), ((w - 0.012, KY), (w - 0.012, FY)))
        # rug, pictures
        self.rug = bx("yn_rugo", (0.30, 2.75, 0.006), (1.90, 2.70, 0.012), m["yn_rug"], e, 0.004)
        for y, z, k, pw, ph in ((3.55, 1.95, 0, 0.44, 0.34), (2.45, 2.02, 1, 0.36, 0.44), (1.45, 1.95, 2, 0.44, 0.34)):
            q = AK._hung(m, k, pw, ph)
            q.parent, q.matrix_local = e, tr((w - 0.004, y, z)) @ rot(-G2, 4, "Z")
        # the kitchen
        self.kitchen(e, m)
        self.dome = lathe("yn_dome", [(0.0001, 2.555), (0.10, 2.56), (0.165, 2.60), (0.180, 2.66), (0.175, HH)], m["yn_shade"], e, (0.35, 2.55, 0), 44, False)
        self.dome.visible_shadow = False
        self.top = BZ.lamp("yn_topl", "POINT", (1.0, 0.90, 0.80), 0, 0.14)
        self.tops = BZ.lamp("yn_topk", "POINT", (1.0, 0.92, 0.84), 0, 0.10)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def kitchen(self, e, m):
        y = KY + 0.31
        for x0, x1 in ((-2.68, 1.20),):
            bx("yn_kb", ((x0 + x1) / 2, y, 0.45), (x1 - x0, 0.60, 0.80), m["yn_cab"], e, 0.004), bx("yn_kf", ((x0 + x1) / 2, y - 0.02, 0.03), (x1 - x0, 0.52, 0.06), m["yn_seal"], e, 0.0)
            bx("yn_kt", ((x0 + x1) / 2, y + 0.012, 0.875), (x1 - x0 + 0.02, 0.645, 0.045), m["yn_top"], e, 0.006)
            bx("yn_ku", ((x0 + x1) / 2 - 0.0, KY + 0.17, 1.95), (x1 - x0, 0.33, 0.70), m["yn_cab"], e, 0.004)
            n = 6
            for i in range(n):
                x = x0 + (x1 - x0) * (i + 0.5) / n
                d = (x1 - x0) / n - 0.018
                bx("yn_kd", (x, y + 0.309, 0.45), (d, 0.020, 0.77), m["yn_cab"], e, 0.006), bx("yn_kd", (x, KY + 0.344, 1.95), (d, 0.020, 0.68), m["yn_cab"], e, 0.006)
                bx("yn_kh", (x + (d / 2 - 0.05) * (-1) ** i, y + 0.336, 0.74), (0.014, 0.022, 0.12), m["yn_nick"], e, 0.004), bx("yn_kh", (x + (d / 2 - 0.05) * (-1) ** i, KY + 0.371, 1.70), (0.014, 0.022, 0.12), m["yn_nick"], e, 0.004)
        for x, r, h, k in ((-0.55, 0.055, 0.17, "yn_bowl"), (-0.40, 0.046, 0.13, "yn_paper"), (-0.27, 0.040, 0.11, "yn_couch")):
            lathe("yn_jar", [(0.0001, 0.90), (r * 0.9, 0.90), (r, 0.915), (r, 0.90 + h), (r * 0.8, 0.90 + h + 0.012), (r * 0.8, 0.90 + h + 0.03), (0.0001, 0.90 + h + 0.034)], m[k], e, (x, KY + 0.20, 0), 32, False)

    def set(self, on=True, open_=0.0, flap=0.0, lamp=1.0, kit=1.0, dusk=0.55):
        self.e.matrix_world = Matrix.Identity(4) if on else FAR
        self.door.set(open_, flap)
        self.m["_shade"].default_value = 1.7 * lamp
        self.m["_wind"].inputs["Emission Strength"].default_value = dusk
        self.top.location, self.top.data.energy = (0.35, 2.55, 2.46), 62 * lamp if on else 0.0
        self.tops.location, self.tops.data.energy = (0.55, -1.0, 2.50), 34 * kit if on else 0.0


# ---------------------------------------------------------------- soft things
def cush(c, size, r, k=12, puff=0.0):
    """A box with round edges and enough points to be squeezed through anything: points, quads."""
    P, F = [], []
    h = np.array(size) / 2
    for ax in range(3):
        for s in (-1, 1):
            u, v = np.meshgrid(np.linspace(-1, 1, k), np.linspace(-1, 1, k), indexing="ij")
            q = np.empty((k, k, 3))
            a, b = (ax + 1) % 3, (ax + 2) % 3
            q[..., ax], q[..., a], q[..., b] = s, u, v
            p = q * h
            n_ = np.clip(p, -(h - r), h - r)
            d = p - n_
            d /= np.linalg.norm(d, axis=-1)[..., None] + 1e-9
            p = n_ + d * r
            p[..., ax] += s * puff * (1 - u ** 2) * (1 - v ** 2)
            o = sum(len(x) for x in P)
            P.append((p + np.array(c)).reshape(-1, 3))
            j, i = np.meshgrid(np.arange(k - 1), np.arange(k - 1), indexing="ij")
            f = o + np.stack([j * k + i, (j + 1) * k + i, (j + 1) * k + i + 1, j * k + i + 1], -1).reshape(-1, 4)
            F.append(f if s > 0 else f[:, ::-1])
    return np.concatenate(P), np.concatenate(F)


def squeeze(P, M, pull):
    """Points of the couch (its own frame) when `pull` metres of it have been drawn towards the slot: what comes near the slot gets as narrow as the slot."""
    R, t = np.array(M.to_3x3()), np.array(M.translation)
    X = P @ R.T + t
    a = SLOT.y - 0.02 - X[:, 1] - pull                          # metres before the door
    f = sm(a / 1.15)
    q = X.copy()
    q[:, 0] = SLOT.x + (X[:, 0] - SLOT.x) * (0.22 + 0.78 * f)
    q[:, 2] = SLOT.z + (X[:, 2] - 0.42) * (0.050 + 0.95 * f) - (SLOT.z - 0.42) * f
    q[:, 1] = np.minimum(SLOT.y - 0.02 - a, SLOT.y + 0.10)
    return (q - t) @ R


class Couch:
    """It looks to -Y, 1.95 wide, its middle on the floor is the origin. set(M, pull): pull metres of it have gone towards the slot (straight along +Y of the world)."""

    def __init__(self, m):
        P, F, K = [], [], []

        def add(q, k):
            P.append(q[0]), F.append(q[1] + sum(len(x) for x in P[:-1])), K.append(np.full(len(q[1]), k))
        add(cush((0, 0.02, 0.20), (1.90, 0.82, 0.18), 0.04, 14), 1)
        for x in (-0.43, 0.43):
            add(cush((x, -0.06, 0.355), (0.85, 0.72, 0.17), 0.055, 14, 0.018), 0)
            add(cush((x, 0.275, 0.62), (0.84, 0.20, 0.46), 0.075, 14, 0.030), 0)
        add(cush((0, 0.40, 0.46), (1.94, 0.12, 0.66), 0.05, 14), 1)
        for x in (-0.96, 0.96):
            add(cush((x, 0.0, 0.36), (0.20, 0.86, 0.50), 0.075, 14), 0)
        add(cush((0.55, 0.02, 0.60), (0.40, 0.13, 0.36), 0.060, 10, 0.02), 2)
        for x in (-0.86, 0.86):
            for y in (-0.32, 0.34):
                add(cush((x, y, 0.055), (0.05, 0.05, 0.11), 0.012, 5), 3)
        self.P, F, K = np.concatenate(P), np.concatenate(F), np.concatenate(K)
        self.o = E.solid("yn_cou", self.P, F.tolist(), m["yn_couch"])
        for k in ("yn_couchd", "yn_pil", "yn_rail"):
            self.o.data.materials.append(m[k])
        self.o.data.polygons.foreach_set("material_index", K.astype(np.int32))
        self.flat = True
        self.set()

    def set(self, M=None, pull=0.0):
        o = self.o
        o.hide_render = o.hide_viewport = M is None
        M = FAR if M is None else M
        o.matrix_world = M
        if pull <= 0.0 and self.flat:
            return
        P = squeeze(self.P, M, pull) if pull > 0.0 else self.P
        self.flat = pull <= 0.0
        o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()), o.data.update()


class Lamp:
    """The floor lamp. set(M, e, lean): lean = rotation matrix at its foot."""

    def __init__(self, m):
        e = self.e = H.empty("yn_lamp")
        lathe("yn_lf", [(0.0001, 0.030), (0.030, 0.030), (0.13, 0.020), (0.145, 0.010), (0.145, 0.0), (0.0001, 0.0)], m["yn_cup"], e, (0, 0, 0), 44, False)
        E.tubes("yn_lp", [[(0, 0, 0.02), (0, 0, 1.45)]], 0.011, m["yn_cup"], e, 14)
        self.sh = lathe("yn_ls", [(0.21, 1.27), (0.135, 1.60), (0.133, 1.60), (0.208, 1.272)], m["yn_shade"], e, (0, 0, 0), 48, False)
        self.sh.visible_shadow = False
        self.bow = bow(m, "yn_lb", 1.25)
        self.bow.parent, self.bow.location = e, (0, -0.012, 1.05)
        self.ring = B.torus("yn_lr", 0.0145, 0.0036, 0.0, m["yn_yarn"], e, 1.0)
        self.ring.location = (0, 0, 1.05)
        self.li = BZ.lamp("yn_lli", "POINT", (1.0, 0.84, 0.66), 0, 0.09)
        self.set()

    def set(self, M=None, e=0.0, tied=False):
        self.e.matrix_world = M or FAR
        self.li.data.energy = e if M else 0.0
        self.li.location = (M or FAR) @ V3((0, 0, 1.42))
        for o in (*fam(self.bow), self.ring):
            if o.type != "EMPTY":
                o.hide_render = o.hide_viewport = not tied

    def tie(self):
        return self.e.matrix_world @ V3((0, -0.012, 1.05))


class Fridge:
    """It looks to +Y; the middle of its back foot line is the origin. set(on, open_, tied)"""

    def __init__(self, m):
        e = self.e = H.empty("yn_fre", None, (1.72, KY, 0))
        self.m = m
        w, d, h, t = 0.74, 0.62, 1.80, 0.045
        for c_, s_ in (((-w / 2 + t / 2, d / 2, h / 2), (t, d, h)), ((w / 2 - t / 2, d / 2, h / 2), (t, d, h)), ((0, d / 2, h - t / 2), (w - 0.002, d, t)), ((0, d / 2, t / 2 + 0.03), (w - 0.002, d, t)), ((0, t / 2, h / 2), (w - 0.004, t, h - 0.004))):
            bx("yn_frb", c_, s_, m["yn_fridge"], e, 0.006)
        bx("yn_frc", (0, t + 0.006, h / 2), (w - 2 * t, 0.006, h - 2 * t), m["yn_cold"], e, 0.0)
        for z in (0.45, 0.80, 1.15, 1.48):
            bx("yn_frs", (0, d / 2 - 0.02, z), (w - 2 * t, d - 0.10, 0.012), m["yn_nick"], e, 0.0)
        r = random.Random(4)
        for z in (0.456, 0.806, 1.156):
            for x in (-0.22, -0.08, 0.07, 0.21):
                k, q = r.choice((("yn_bowl", 0.05), ("yn_milk", 0.042), ("yn_couch", 0.046), ("yn_paper", 0.045))), r.uniform(0.10, 0.22)
                lathe("yn_frj", [(0.0001, z), (k[1], z), (k[1], z + q), (k[1] * 0.7, z + q + 0.02), (0.0001, z + q + 0.022)], m[k[0]], e, (x, 0.34 + r.uniform(-0.05, 0.08), 0), 24, False)
        self.h = H.empty("yn_frh", e, (w / 2 - 0.005, d + 0.004, 0))   # the hinge on the right side as it looks at us from +Y: at +X
        bx("yn_frd", (-w / 2 + 0.005, 0.035, h / 2 + 0.012), (w - 0.004, 0.060, h - 0.035), m["yn_fridge"], self.h, 0.012)
        bx("yn_frg", (-w / 2 + 0.005, 0.0025, h / 2 + 0.012), (w - 0.06, 0.005, h - 0.10), m["yn_seal"], self.h, 0.0)
        E.tubes("yn_frhn", [[(-w + 0.075, 0.066, 0.90), (-w + 0.075, 0.105, 0.92), (-w + 0.075, 0.105, 1.38), (-w + 0.075, 0.066, 1.40)]], 0.011, m["yn_nick"], self.h, 12)
        for x, z, a, b, k in ((-0.24, 1.42, 0.17, 0.22, 0), (-0.42, 1.20, 0.15, 0.12, 1), (-0.20, 1.08, 0.13, 0.17, 2)):    # drawings
            q = bx("yn_frp", (x, 0.0675, z), (a, 0.002, b), m["yn_paper"], self.h, 0.0)
            q.rotation_euler.y = (-0.06, 0.09, 0.04)[k]
            E.tubes("yn_frl", [[(x + 0.045 * C(t_) * (1 + 0.3 * S(3 * t_ + k)), 0.0695, z + 0.045 * S(t_)) for t_ in np.linspace(0, 6.1, 24)]], 0.0022, m["yn_ink"], self.h, 5)
            SA.BY_ball("yn_frm", 0.010, m["yn_couch"], self.h, 14, 10).location = (x, 0.069, z + b / 2 - 0.015)
        self.bow = bow(m, "yn_frbw", 1.3)
        self.bow.parent, self.bow.matrix_local = self.h, tr((-w + 0.075, 0.118, 1.16)) @ rot(PI, 4, "Z")
        self.ring = B.torus("yn_frr", 0.0150, 0.0036, 0.0, m["yn_yarn"], self.h, 1.0)
        self.ring.location = (-w + 0.075, 0.105, 1.16)
        self.li = BZ.lamp("yn_frli", "POINT", (0.84, 0.93, 1.0), 0, 0.10)
        self.set(False)

    def set(self, on=True, open_=0.0, tied=False):
        self.e.location = (1.72, KY, 0) if on else (0, 0, -300)
        self.h.rotation_euler.z = -open_
        self.m["_cold"].default_value = 0.9 if open_ > 0.01 else 0.0
        self.li.location, self.li.data.energy = (1.72, KY + 0.42, 1.62), 16 * min(1.0, 3 * open_) if on else 0.0
        for o in (*fam(self.bow), self.ring):
            if o.type != "EMPTY":
                o.hide_render = o.hide_viewport = not tied

    def tie(self):
        M = tr(self.e.location) @ tr(self.h.location) @ rot(self.h.rotation_euler.z, 4, "Z")
        return M @ V3((-0.665, 0.118, 1.16))


# ---------------------------------------------------------------- my room
class Room:
    """Upstairs. The door is in the far wall on the right and stands open. set(on)"""

    def __init__(self, m):
        e = self.e = H.empty("yn_room")
        w = RW
        flat_("yn_rf", -w, w, R0, R1 + 0.1, 0.0, m["yn_floor"], e), flat_("yn_rf", -w - 1, w + 1, R1 + 0.1, R1 + 1.6, 0.0, m["yn_floor"], e)
        wallx("yn_rw", -w, w, R1, 0, HH, m["yn_rox"], e, [(RDOOR - 0.42, RDOOR + 0.42, 0, 2.03)]), wallx("yn_rw", -w, w, R0, 0, HH, m["yn_rox"], e)
        wally("yn_rw", R0, R1, w, 0, HH, m["yn_roy"], e), wally("yn_rw", R0, R1, -w, 0, HH, m["yn_roy"], e, [(0.35, 1.35, 1.0, 2.05)])
        flat_("yn_rc", -w, w, R0, R1, HH, m["yn_ceil"], e)
        wallx("yn_lw", -w - 1, w + 1, R1 + 1.55, 0, HH, m["yn_waly"], e), flat_("yn_lc", -w - 1, w + 1, R1 + 0.06, R1 + 1.6, HH, m["yn_ceil"], e)      # the landing, dark
        for x in (RDOOR - 0.42, RDOOR + 0.42):
            bx("yn_jb", (x, R1 + 0.045, 1.015), (0.03, 0.10, 2.03), m["yn_trim"], e, 0.0)
        frame(m, e, RDOOR - 0.42, RDOOR + 0.42, 2.03, R1)
        h = H.empty("yn_rd", e, (RDOOR + 0.40, R1 - 0.02, 0))
        h.rotation_euler.z = 1.75
        lf = H.empty("yn_rdl", h)
        lf.rotation_euler.z = PI
        BC.door_(lf, dict(m, bi_brass=m["yn_nick"]), "yn_trim", 0.80, 2.0, "yn_rleaf", 0.040)
        q = H.empty("yn_wd", e)
        q.matrix_local = tr((-w, 0.85, 0)) @ rot(G2, 4, "Z")
        window(m, q, -0.5, 0.5, 1.0, 2.05, 0.0)
        skirting(m, e, ((-w, R1 - 0.012), (RDOOR - 0.51, R1 - 0.012)), ((-w + 0.012, R0), (-w + 0.012, R1)), ((w - 0.012, R0), (w - 0.012, R1)))
        bx("yn_rr", (0.15, 1.30, 0.006), (1.50, 2.0, 0.012), m["yn_rug"], e, 0.004)
        # a shelf with books, a poster, a chest
        bx("yn_sh", (-0.62, R1 - 0.12, 1.45), (0.94, 0.22, 0.026), m["yn_step"], e, 0.004)
        r, x = random.Random(8), -1.05
        while x < -0.25:
            a, b = r.uniform(0.018, 0.042), r.uniform(0.16, 0.24)
            bx("yn_bk", (x + a / 2, R1 - 0.12, 1.463 + b / 2), (a - 0.002, 0.15, b), m[r.choice(("yn_couch", "yn_bro", "yn_teed", "yn_paper", "yn_jean", "yn_door"))], e, 0.002)
            x += a
        bx("yn_ch", (-0.62, R1 - 0.24, 0.36), (1.04, 0.44, 0.66), m["yn_cab"], e, 0.008)
        for z in (0.20, 0.42, 0.62):
            bx("yn_chd", (-0.62, R1 - 0.466, z), (0.98, 0.018, 0.19), m["yn_cab"], e, 0.006)
            for x in (-0.86, -0.38):
                SA.BY_ball("yn_chk", 0.014, m["yn_nick"], e, 16, 12).location = (x, R1 - 0.486, z)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.li = BZ.lamp("yn_rli", "POINT", (1.0, 0.90, 0.80), 0, 0.14)
        self.set(False)

    def set(self, on=True, e=46.0):
        self.e.matrix_world = tr((RX, 0, 0)) if on else FAR
        self.li.location, self.li.data.energy = (RX - 0.3, 0.6, 2.35), e if on else 0.0


# ---------------------------------------------------------------- outside
class Out:
    """The front of the house at the edge of the evening, and the hedge. set(on, open_, flap)"""

    def __init__(self, m):
        e = self.e = H.empty("yn_out")
        wallx("yn_ow", -4.2, 2.6, 0.0, 0, 5.4, m["yn_clap"], e, [(-0.46, 0.46, 0, 2.05)])
        frame(m, e, -0.46, 0.46, 2.05, 0.0, -1, 0.11)
        h = H.empty("yn_oh", e)
        h.matrix_local = tr((-0.46, -0.012, 0)) @ rot(PI, 4, "Z")  # its inside looks to +Y
        self.door = Door(m, h, (0, 0, 0))
        window(m, e, -2.35, -1.25, 0.95, 2.05, 0.0), window(m, e, 1.30, 2.1, 0.95, 2.05, 0.0)
        bx("yn_por", (0, -0.62, -0.06), (1.70, 1.20, 0.12), m["yn_path"], e, 0.02), bx("yn_por", (0, -1.42, -0.12), (1.30, 0.40, 0.12), m["yn_path"], e, 0.02)
        r = np.random.default_rng(6)
        for i in range(9):
            q = lathe("yn_flag", [(0.0001, 0.022), (0.30, 0.020), (0.33, 0.0), (0.33, -0.05)], m["yn_path"], e, (0, 0, 0), 9, False)
            q.location, q.scale, q.rotation_euler.z = (0.10 * S(1.3 * i), -2.05 - 0.72 * i, -0.17), (r.uniform(0.9, 1.15), r.uniform(0.85, 1.0), 1), r.uniform(0, 6)
        gz_ = lambda x, y: np.full_like(np.asarray(x, float), -0.18)    # noqa: E731
        flat_("yn_law", -16, 16, -26, 0, -0.18, m["ak_turf"], e)
        X = np.stack([r.uniform(-5.0, 5.0, 24000), r.uniform(-7.5, -0.02, 24000)], 1)
        X = X[(np.abs(X[:, 0]) > 0.40) | (X[:, 1] < -9.0)]
        X = X[~((np.abs(X[:, 0]) < 0.90) & (X[:, 1] > -1.66))]
        o = DR.blades("yn_gr", m["ak_blade"], X, r, 0.03, 0.09, (0.045, 0.105, 0.060), 1.0, zf=gz_)
        o.parent = e
        # the hedge beside the door
        self.hedge = H.empty("yn_heh", e, (1.95, -2.05, -0.18))
        rr = random.Random(12)
        for i, (x, y, z, a, b, c) in enumerate(((0, 0, 0.62, 0.74, 0.60, 0.64), (0.95, 0.10, 0.58, 0.74, 0.62, 0.60), (1.9, 0.0, 0.62, 0.80, 0.62, 0.66), (-0.55, 0.12, 0.42, 0.46, 0.48, 0.44), (0.5, -0.12, 0.92, 0.62, 0.46, 0.36))):
            q = MC.put("yn_hed", MA.bush(rr, dict(leaf=m["yn_hedge"]), 3600, (a, b, c)), None, self.hedge)
            q.location = (x, y, z)
            k = SA.BY_ball("yn_hec", 1.0, m["yn_void"], self.hedge, 24, 18)
            k.scale, k.location = (a * 0.66, b * 0.66, c * 0.72), (x, y, z)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        lathe("yn_ol", [(0.0001, 2.52), (0.05, 2.52), (0.085, 2.44), (0.080, 2.30), (0.0001, 2.29)], m["yn_shade"], e, (-0.78, -0.14, 0), 28, False).visible_shadow = False
        bx("yn_olb", (-0.78, -0.05, 2.45), (0.10, 0.10, 0.20), m["yn_cup"], e, 0.01)
        self.li = BZ.lamp("yn_oli", "POINT", (1.0, 0.82, 0.62), 0, 0.09)
        self.set(False)

    def set(self, on=True, open_=0.0, flap=0.0, lamp=1.0, shake=0.0):
        self.e.matrix_world = tr((OX, 0, 0)) if on else FAR
        self.door.set(open_, -flap, False)
        self.hedge.rotation_euler = (0.03 * shake, 0.02 * shake, 0)
        self.li.location, self.li.data.energy = (OX - 0.78, -0.22, 2.40), 38 * lamp if on else 0.0


# ---------------------------------------------------------------- the old story, all of it in wool
def pool(x, y):
    """Where the water is: 1 in the pool."""
    return sm((1.0 - np.hypot((x - 0.10) / 1.55, (y - 0.08) / 1.20)) / 0.10)


def ground(x, y):
    """How high the moss is in the story."""
    p = float(pool(np.float64(x), np.float64(y)))
    return 0.10 - 0.42 * p + 0.10 * S(1.3 * x + 0.5) * S(0.9 * y) * (1 - p) + 0.9 * float(sm(np.float64((y - 1.5) / 1.6)))


class Tale:
    """A pool, a waterfall, stones, a stump, a few firs. The man sits left of the water and looks to the right. set(on, t, stump (0..1 how far it has gone), ring)"""
    SIT = V3((-1.02, -0.28, 0.42))
    STUMP = V3((-1.25, -1.15, 0.165))

    def __init__(self, m):
        e = self.e = H.empty("yn_tale")
        n, k = 170, 190
        u, v = np.meshgrid(np.linspace(-4.6, 4.6, k), np.linspace(-5.2, 3.2, n), indexing="xy")
        z = 0.10 - 0.42 * pool(u, v) + 0.10 * np.sin(1.3 * u + 0.5) * np.sin(0.9 * v) * (1 - pool(u, v)) + 0.9 * sm((v - 1.5) / 1.6)
        self.land = Net("yn_tl", n, k, m["yn_moss"], e, False)
        self.land.put(np.stack([u, v, z], -1), np.linspace(0, 8.4 / 0.040, n), 9.2 / 0.045)
        self.wat = Net("yn_tw", 72, 90, m["yn_wat"], e, False)
        self.u, self.v = np.meshgrid(np.linspace(-1.75, 1.95, 90), np.linspace(-1.35, 1.45, 72), indexing="xy")
        self.fall = Net("yn_tf", 52, 90, m["yn_fall"], e, False)
        # hills and sky as curtains
        for nm, y, h, a, key in (("yn_ts0", 3.1, 2.1, 0.5, "yn_hill"), ("yn_ts1", 5.6, 3.4, 1.7, "yn_hill")):
            b, w = np.meshgrid(np.linspace(-1.9, 1.9, 150), np.linspace(0, 1, 40), indexing="xy")
            q, x, r_ = Net(nm, 40, 150, m[key], e, False), b * (y + 2.0), y + 2.0 + 0.10 * np.sin(4.0 * b)
            q.put(np.stack([r_ * np.sin(b), r_ * np.cos(b) - 2.0, w * (h + 0.55 * np.sin(0.9 * x + a) + 0.25 * np.sin(2.3 * x + 2 * a))], -1), np.linspace(0, h / 0.06, 40), round(3.8 * (y + 2.0) / 0.066))
        b, w = np.meshgrid(np.linspace(-2.2, 2.2, 120), np.linspace(-0.5, 11, 50), indexing="xy")
        q = Net("yn_tsk", 50, 120, m["yn_sky"], e, False)
        q.put(np.stack([9.6 * np.sin(b), 9.6 * np.cos(b) - 2.0, w], -1), np.linspace(0, 115, 50), 400)
        q.o.visible_shadow = False                              # the sun has to get in
        # the rock the water falls from, stones, firs, stump
        self.ball((0.10, 2.10, 0.95), (1.05, 0.72, 1.30), m["yn_stone2"], e), self.ball((-1.05, 1.75, 0.55), (0.62, 0.55, 0.75), m["yn_stone"], e), self.ball((1.25, 1.80, 0.60), (0.70, 0.55, 0.85), m["yn_stone"], e)
        for p, r, k_ in (((-1.12, -0.24, 0.20), (0.34, 0.30, 0.225), "yn_stone"), ((-1.35, 0.55, 0.12), (0.26, 0.24, 0.20), "yn_stone2"), ((1.72, 0.30, 0.10), (0.30, 0.26, 0.24), "yn_stone"), ((1.62, -0.55, 0.08), (0.22, 0.20, 0.16), "yn_stone2"),
                          ((-0.55, 1.10, 0.02), (0.20, 0.18, 0.17), "yn_stone"), ((0.95, 1.05, 0.02), (0.24, 0.20, 0.18), "yn_stone2"), ((0.55, -1.22, 0.02), (0.18, 0.15, 0.13), "yn_stone"), ((-0.70, -0.36, 0.02), (0.22, 0.20, 0.125), "yn_stone2")):
            self.ball(p, r, m[k_], e)
        for x_, y_, h_, z_ in ((-2.25, 1.15, 1.45, 0.05), (-2.85, 0.35, 1.10, 0.05), (2.35, 1.25, 1.60, 0.05), (2.85, 0.25, 1.15, 0.05), (-1.65, 2.35, 1.35, 0.40), (1.95, 2.55, 1.55, 0.45)):
            for i in range(3):
                q = Limb("yn_fir", m["yn_pine"], 16, 30, e, 34, 0.030)
                b, c = z_ + h_ * (0.16 + 0.25 * i), z_ + h_ * (0.62 + 0.19 * i)
                q.lay([(x_, y_, b), (x_, y_, (b + c) / 2), (x_, y_, c)], (h_ * (0.27 - 0.055 * i), h_ * (0.15 - 0.03 * i), 0.004))
            q = Limb("yn_firt", m["yn_bark"], 8, 16, e, 16, 0.03)
            q.lay([(x_, y_, z_ - 0.1), (x_, y_, z_ + 0.1), (x_, y_, z_ + h_ * 0.2)], (0.05 * h_, 0.045 * h_, 0.04 * h_))
        s = self.st = H.empty("yn_stu", e)
        q = Limb("yn_stt", m["yn_bark"], 26, 40, s, 34, 0.018)
        q.lay([(0, 0, -0.16), (0, 0, 0.05), (0, 0, 0.36)], (0.235, 0.185, 0.165, 0.160, 0.162))
        q = Net("yn_str", 14, 40, m["yn_wood"], s)
        g, a = np.meshgrid(2 * PI * np.arange(40) / 40, np.linspace(0.163, 0.002, 14), indexing="xy")
        q.put(np.stack([a * np.cos(g), a * np.sin(g), 0.362 + 0.004 * np.cos(a * 60)], -1), np.linspace(0, 9, 14), 34)
        for i in range(6):
            b = 2 * PI * i / 6 + 0.3
            q = Limb("yn_sto", m["yn_bark"], 12, 14, s, 14, 0.018)
            q.lay([(0.10 * C(b), 0.10 * S(b), 0.06), (0.24 * C(b), 0.24 * S(b), -0.02), (0.36 * C(b + 0.2), 0.36 * S(b + 0.2), -0.12)], (0.075, 0.055, 0.018))
        self.foam = [SA.BY_ball(f"yn_fo{i}", 1.0, m["yn_puff"], e, 20, 14) for i in range(13)]
        self.drops = [SA.BY_ball(f"yn_dr{i}", 1.0, m["yn_puff"], e, 16, 12) for i in range(16)]
        self.hole = self.ball((self.STUMP.x, self.STUMP.y, self.STUMP.z - 0.030), (0.30, 0.28, 0.040), m["yn_bark"], e)
        self.set(False)

    def ball(self, p, r, m, par, n=26, k=38):
        q = Net("yn_ston", n, k, m, par)
        a, g = np.meshgrid(np.linspace(-1.5, 1.5, n), 2 * PI * np.arange(k) / k, indexing="ij")
        f = 1 + 0.05 * np.sin(3 * g + 2 * a) + 0.04 * np.sin(2 * a + g)
        q.put(np.stack([p[0] + r[0] * f * np.cos(a) * np.cos(g), p[1] + r[1] * f * np.cos(a) * np.sin(g), p[2] + r[2] * f * np.sin(a)], -1), np.linspace(0, 3 * r[2] / 0.022, n), round(6.2 * r[0] / 0.026))
        return q

    def level(self, x, y, t):
        """The water: waves away from the fall."""
        d = np.hypot(x - 0.10, y - 1.15)
        return -0.055 + 0.016 * np.sin(9.0 * d - 4.2 * t) * np.exp(-0.7 * d) + 0.006 * np.sin(5 * x + 2.2 * t)

    def set(self, on=True, t=0.0, stump=None, ring=0.0, at=(0.0, 0.0), splash=0.0):
        """stump: None = where it always was, or a matrix in the story's frame; ring: 0..1 a wave that runs out from at."""
        self.e.matrix_world = tr((SX, 0, 0)) if on else FAR
        if not on:
            return
        x, y = self.u, self.v
        z = self.level(x, y, t)
        if ring > 0:
            d = np.hypot(x - at[0], y - at[1])
            z = z + 0.055 * np.sin(16 * (d - 1.5 * ring)) * np.exp(-((d - 1.5 * ring) / 0.20) ** 2) * (1 - ring)
        self.wat.put(np.stack([x, y, z], -1), np.linspace(0, 2.8 / 0.034, 72), 3.7 / 0.036)
        q, w = np.meshgrid(np.linspace(0, 1, 90), np.linspace(-1, 1, 52), indexing="xy")
        top = sm(q / 0.16)
        yy = 1.95 - 0.78 * top - 0.10 * q + 0.03 * np.sin(6 * w + 1.3 * t)
        zz = 2.02 - 0.06 * w ** 2 - 2.12 * np.clip(q - 0.06, 0, 1) ** 1.25
        self.fall.put(np.stack([0.10 + w * (0.38 + 0.16 * q) + 0.014 * np.sin(13 * q - 8 * t + 3 * w), yy + 0.030 * np.sin(11 * w) - 0.022 * np.sin(22 * q - 9 * t + 2 * w), zz], -1), np.linspace(0, 1.0 / 0.028, 52), 72, -30.0 * t)
        for i, o in enumerate(self.foam):                       # white wool where it lands
            a = 2.4 * i + 0.7 * math.floor(i / 5)
            j = (t * 0.9 + 0.618 * i) % 1.0
            o.location = (0.10 + (0.50 + 0.10 * S(a)) * (2 * ((i * 0.618) % 1) - 1), 1.02 - 0.16 * j + 0.04 * S(a), -0.05 + 0.10 * S(PI * j))
            o.scale = (0.045 + 0.050 * S(PI * j),) * 3
        self.st.matrix_local = tr(self.STUMP) if stump is None else stump
        for i, o in enumerate(self.drops):                      # splash: seconds since something big went in
            b, v = 2.4 * i, 0.55 + 0.45 * ((i * 0.618) % 1)
            h = 2.3 * v * splash - 4.2 * splash ** 2
            on_ = 0 < splash < 1.2 and h > -0.10
            o.location = (at[0] + C(b) * (0.10 + 0.75 * v * splash), at[1] + S(b) * (0.10 + 0.55 * v * splash), h) if on_ else (0, 0, -300)
            o.scale = (0.022 + 0.026 * ((i * 0.38) % 1),) * 3


class Man:
    """The man from the story: a doll as long as a forearm. Origin: where he sits; he looks to +X. set(M, foot (own frame), head=(yaw, nod), hands)"""

    def __init__(self, m):
        e = self.e = H.empty("yn_man")
        q = Limb("ym_body", m["yn_work"], 30, 36, e, 30, 0.0095)
        q.lay([(0, 0, -0.005), (0.004, 0, 0.12), (0.002, 0, 0.245), (0, 0, 0.300)], (0.092, 0.108, 0.106, 0.098, 0.088, 0.074, 0.044, 0.030))
        for s in (-1, 1):                                       # the two sides of his jacket
            E.tubes("ym_lap", [[(0.082 + 0.012 * u, s * (0.030 - 0.045 * u), 0.262 - 0.10 * u) for u in np.linspace(0, 1, 8)]], 0.0055, m["yn_trou"], e, 8)
        q = Limb("ym_belt", m["yn_trou"], 5, 36, e, 30, 0.0095)
        q.lay([(0.003, 0, 0.060), (0.003, 0, 0.075), (0.003, 0, 0.090)], (0.110, 0.113, 0.111))
        h = self.h = H.empty("ym_head", e, (0.004, 0, 0.300))
        q = Net("ym_hd", 26, 34, m["yn_flesh"], h)
        a, g = np.meshgrid(np.linspace(-1.5, 1.5, 26), 2 * PI * np.arange(34) / 34, indexing="ij")
        q.put(np.stack([0.077 * np.cos(a) * np.cos(g), 0.074 * np.cos(a) * np.sin(g), 0.078 + 0.082 * np.sin(a)], -1), np.linspace(0, 26, 26), 40)
        q = Net("ym_hair", 16, 34, m["yn_cap"], h)
        a, g = np.meshgrid(np.linspace(0.0, 1.0, 16), 2 * PI * np.arange(34) / 34, indexing="ij")
        lo = 0.55 * np.cos(g) + 0.10                            # a hairline over the forehead, low in the neck
        b = lo + (1.55 - lo) * a
        q.put(np.stack([0.0815 * np.cos(b) * np.cos(g), 0.0790 * np.cos(b) * np.sin(g), 0.078 + 0.087 * np.sin(b)], -1), np.linspace(0, 14, 16), 36)
        for s in (-1, 1):
            SA.BY_ball("ym_ear", 0.014, m["yn_flesh"], h, 16, 12).location = (0.0, s * 0.076, 0.074)
            E.tubes("ym_ey", [[(0.0765 * C(0.36 * s + d) * C(0.05), 0.0765 * S(0.36 * s + d) * 0.96, 0.086 + 0.008 * S(PI * (d + 0.10) / 0.20)) for d in np.linspace(-0.10, 0.10, 8)]], 0.0032, m["yn_cap"], h, 8)
        SA.BY_ball("ym_no", 0.0085, m["yn_flesh"], h, 16, 12).location = (0.079, 0, 0.068)
        self.mo = [E.tubes("ym_mo", [[(0.0745 * C(d) * (1 - 0.0), 0.0745 * S(d), 0.047 + k * 0.012 * (abs(d) / 0.34) ** 2 - k * 0.004) for d in np.linspace(-0.34, 0.34, 12)]], 0.0028, m["yn_cap"], h, 8) for k in (1.0, -0.4)]
        self.arm = [Limb(f"ym_arm{i}", m["yn_work"], 20, 18, e, 14, 0.0095) for i in range(2)]
        self.hand = [SA.BY_ball(f"ym_ha{i}", 0.0235, m["yn_flesh"], e, 20, 16) for i in range(2)]
        self.leg = [Limb(f"ym_leg{i}", m["yn_trou"], 26, 20, e, 16, 0.0095) for i in range(2)]
        self.foot = [H.empty(f"ym_ft{i}", e) for i in range(2)]
        for f in self.foot:
            q = Limb("ym_fo", m["yn_flesh"], 16, 18, f, 14, 0.008)
            q.lay([(-0.018, 0, -0.002), (0.020, 0, -0.012), (0.060, 0, -0.014), (0.082, 0, -0.013)], (0.012, 0.0215, 0.022, 0.021, 0.017, 0.004))
            q = Limb("ym_an", m["yn_flesh"], 8, 16, f, 12, 0.008)
            q.lay([(0, 0, -0.012), (0, 0, 0.02), (0, 0, 0.055)], (0.020, 0.0195, 0.020))
        self.wrap = [B.torus(f"ym_wr{i}", 0.0225 + 0.0006 * (i % 3), 0.0026, 0.0, m["yn_white"], self.foot[0], 1.0) for i in range(9)]
        for i, o in enumerate(self.wrap):
            o.location, o.rotation_euler = (0, 0, 0.012 + 0.0050 * i), (0.10 * S(2.3 * i), 0.10 * C(1.9 * i), 0)
        self.set()

    def set(self, M=None, foot=((0.215, -0.045, -0.165, 0.0), (0.200, 0.055, -0.150, 0.0)), head=(0.0, 0.0), hands=((0.095, -0.085, 0.035), (0.095, 0.085, 0.035)), smile=True, turns=0, lean=0.0):
        """foot: x, y, z of the two ankles in his own frame and how far the toes point down. turns: rounds of thread on his right foot."""
        self.e.matrix_world = (M @ rot(lean, 4, "Y")) if M is not None else FAR
        if M is None:
            return
        self.h.rotation_euler = (0, head[1], head[0])
        for o, k in zip(self.mo, (smile, not smile)):
            o.hide_render = o.hide_viewport = not k
        for i, s in enumerate((-1, 1)):
            a, b = V3((0.004, s * 0.080, 0.232)), V3(hands[i])
            d = b - a
            c = (a + b) / 2 + V3((-0.030, s * 0.055, -0.020)) * max(0.2, 1 - d.length / 0.24)
            self.arm[i].lay([a - V3((0, s * 0.03, -0.01)), a, c, b], (0.022, 0.034, 0.032, 0.029, 0.026, 0.0245), 0.02, 1.0)
            self.hand[i].location = b + d.normalized() * 0.012
            f = V3(foot[i][:3])
            kn = V3((0.165, s * 0.058, 0.030))
            kn = kn + V3((0, 0, max(0.0, f.z + 0.10) * 0.8))
            self.leg[i].lay([(0.02, s * 0.045, 0.030), (0.10, s * 0.055, 0.036 + 0.3 * (kn.z - 0.03)), kn, kn.lerp(f, 0.55) + V3((0.012, 0, 0)), f + V3((0, 0, 0.040))], (0.046, 0.045, 0.041, 0.037, 0.034, 0.032), 0.05, 1.0)
            self.foot[i].matrix_local = tr(f) @ rot(foot[i][3], 4, "Y")
        for i, o in enumerate(self.wrap):
            o.hide_render = o.hide_viewport = i >= turns


class Spider:
    """A little spider of dark blue wool; walks towards its own +X. set(M (its feet on z = 0), t of its legs, wave)"""

    def __init__(self, m):
        e = self.e = H.empty("yn_spi")
        self.b = H.empty("ys_b", e, (0, 0, 0.040))
        for r, x, z, sd in ((0.040, -0.040, 0.014, 1), (0.029, 0.012, 0.006, 2)):
            q = np.random.default_rng(sd)
            a = q.normal(size=(9000, 3))
            a /= np.linalg.norm(a, axis=1)[:, None]
            u = np.linspace(0, 1, 4)[None, :, None]
            P = a[:, None] * (r * 0.84 + r * 0.26 * u * q.uniform(0.7, 1.1, (9000, 1, 1))) + np.array((x, 0, z)) + q.normal(size=(9000, 1, 3)) * 0.0022 * u
            E.ribbons("ys_f", P, np.array((0.0013, 0.0014, 0.0013, 0.0008)), m["yn_spid"], self.b)
            SA.BY_ball("ys_c", r * 0.86, m["yn_spid"], self.b, 20, 14).location = (x, 0, z)
        for s in (-1, 1):
            SA.BY_ball("ys_e", 0.0112, m["yn_eye"], self.b, 22, 16).location = (0.0375, s * 0.0128, 0.017)
            SA.BY_ball("ys_p", 0.0058, m["yn_cap"], self.b, 16, 12).location = (0.0455, s * 0.0118, 0.0185)
        self.legs = GM_.Wires("ys_l", 8, 12, 0.0036, m["yn_spid"], e, 8)
        self.set()

    def set(self, M=None, step=0.0, wave=0.0, up=0.0):
        self.e.matrix_world = FAR if M is None else M
        if M is None:
            return
        self.b.location = (0, 0, 0.040 + 0.003 * S(4 * PI * step) + up)
        P = []
        for i in range(8):
            s, j = (-1, 1)[i % 2], i // 2
            ph = 2 * PI * (step + 0.25 * j + 0.5 * (i % 2))
            a = 0.95 - 0.62 * j
            f = V3((0.010 + 0.082 * S(a) + 0.014 * C(ph), s * 0.082 * C(a * 0.8), 0.016 * max(0.0, S(ph))))
            r = V3((0.010 - 0.007 * j, s * 0.014, 0.040 + up))
            if wave > 0 and i == 1:                             # one of them waves
                f = f.lerp(V3((0.060, 0.062, 0.125 + 0.016 * S(14 * step))), wave)
            k = (r + f) / 2 + V3((0, s * 0.006, 0.034 + 0.4 * max(0.0, f.z - 0.05)))
            c = D.bez([r, r.lerp(k, 0.6) + V3((0, 0, 0.012)), k, k.lerp(f, 0.55) + V3((0, s * 0.006, 0.004)), f], 11)
            P.append([tuple(q) for q in c])
        self.legs.set(np.array(P), np.tile((0.3, 0.1, 1.0), (8, 1)))


# ---------------------------------------------------------------- what is at the other end
class Guest:
    """One sweater with eight sleeves, knitted from our things. set(M, reach): reach = for every sleeve a list of points in the world (None: hangs)."""
    KEYS = ("yn_g2", "yn_g0", "yn_g1", "yn_g3", "yn_g5", "yn_g4", "yn_g6", "yn_g7")

    def __init__(self, m):
        self.body = Limb("yg_body", m["yn_gb"], 60, 72, None, 74, 0.020)
        self.coll = Limb("yg_coll", m["yn_gb"], 14, 60, None, 60, 0.018)
        self.neck = SA.BY_ball("yg_neck", 1.0, m["yn_void"], None, 32, 24)
        self.sl = [Limb(f"yg_sl{i}", m[k], 60, 28, None, 26, 0.0125) for i, k in enumerate(self.KEYS)]
        self.cu = [Limb(f"yg_cu{i}", m["yn_rib"] if k in ("yn_g2", "yn_g5") else m[k], 10, 28, None, 26, 0.0125) for i, k in enumerate(self.KEYS)]
        self.end = [SA.BY_ball(f"yg_end{i}", 1.0, m["yn_void"], None, 20, 14) for i in range(8)]
        self.set()

    def objs(self):
        return [self.body.o, self.coll.o, self.neck, *[q.o for q in self.sl], *[q.o for q in self.cu], *self.end]

    def sleeve(self, i, P=None, r=1.0, u1=1.0, thin=1.0, R=None):
        """One sleeve along the points P; r: how wide, or R: its radii from the shoulder to the cuff."""
        if P is None:
            self.sl[i].set(), self.cu[i].set()
            self.end[i].hide_render = self.end[i].hide_viewport = True
            return
        R = [q * r for q in (R or (0.085 * thin, 0.082 * thin, 0.076 * thin, 0.068 * thin, 0.062, 0.057, 0.053, 0.050))]
        self.sl[i].lay(P, R, 0.0, 0.93 * min(1.0, u1), 0.035, 1.7 * i, 0.007 if u1 < 0.98 else 0.0)
        self.cu[i].lay(P, [q * r for q in (0.050,) * 24 + (0.0465, 0.0450, 0.0455, 0.0475)], 0.90, 1.0)
        self.cu[i].o.hide_render = self.cu[i].o.hide_viewport = u1 < 0.98
        Y, a, b, w, u = along(P, 24, 0.0, 1.0 if u1 >= 0.98 else 0.93 * u1)
        self.tip = getattr(self, "tip", [None] * 8)
        self.tip[i] = V3(Y[-1])
        t = Y[-1] - Y[-2]
        t /= np.linalg.norm(t)
        e = self.end[i]
        e.hide_render = e.hide_viewport = False
        e.matrix_world = tr(V3(Y[-1] - t * 0.016 * r)) @ V3(t).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((0.0435 * r, 0.0435 * r, 0.010 * r, 1))

    def set(self, M=None, reach=None, breath=0.0):
        """M: the middle of its shoulders' floor point; it looks to -Y, stoops, and has no head."""
        for i in range(8):
            self.sleeve(i, reach[i] if reach else None)
        self.neck.hide_render = self.neck.hide_viewport = M is None
        if M is None:
            self.body.set(), self.coll.set()
            return
        q = lambda *p: tuple(M @ V3(p))    # noqa: E731
        self.body.lay([q(0, 0.30, 0.20), q(0, 0.28, 0.80), q(0, 0.22, 1.35), q(0, 0.05, 1.78), q(0, -0.12, 1.92)], [v * (1 + 0.02 * breath) for v in (0.36, 0.40, 0.43, 0.45, 0.45, 0.42, 0.34, 0.20)], 0, 1, 0.02, 0.4)
        self.coll.lay([q(0, -0.06, 1.88), q(0, -0.15, 1.955), q(0, -0.20, 1.985)], (0.215, 0.185, 0.180, 0.185))
        self.neck.matrix_world = M @ tr((0, -0.135, 1.935)) @ rot(1.02, 4, "X") @ Matrix.Diagonal((0.178, 0.178, 0.030, 1))

    def shoulder(self, M, i):
        """Where sleeve i begins: four on each side, one under the other."""
        s, j = (-1, 1)[i % 2], i // 2
        return M @ V3((s * (0.20 + 0.10 * min(j, 1)), 0.02 + 0.07 * j, 1.72 - 0.20 * j)), M @ V3((s * (0.40 + 0.05 * j), -0.02 + 0.04 * j, 1.72 - 0.21 * j))


class Tie:
    """My thread round the arm of the couch, with a bow on it. set(the couch's matrix, pull): it goes where the couch goes."""

    def __init__(self, m):
        e = H.empty("yn_tie0")
        L = []
        q = lambda v, p: math.copysign(abs(v) ** p, v)    # noqa: E731
        for i in range(4):
            y, d = -0.345 + 0.013 * i, 0.007 * S(2.1 * i)
            L.append(E.tubes(f"yn_tw_{i}", [[(-0.96 + 0.107 * q(C(b), 0.42), y + d * S(b), 0.36 + 0.257 * q(S(b), 0.42)) for b in 2 * PI * np.arange(41) / 40]], 0.0048, m["yn_yarn"], e, 8))
        b = bow(m, "yn_tb", 2.1)
        b.parent, b.matrix_local = e, tr((-0.96, -0.352, 0.640)) @ rot(-0.25, 4, "X")
        bpy.context.view_layer.update()
        L += [o for o in fam(b) if o.type != "EMPTY"]
        me = MC.bake("yn_tie", L)
        for n in [o.name for o in (*L, b, e)]:
            bpy.data.objects.remove(bpy.data.objects[n])
        self.o = MC.put("yn_tie", me, Matrix.Identity(4), None)
        self.P = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", self.P)
        self.P = self.P.reshape(-1, 3).astype(float)
        self.set()

    def set(self, M=None, pull=0.0):
        o = self.o
        o.hide_render = o.hide_viewport = M is None
        self.M = o.matrix_world = FAR if M is None else M
        if M is not None:
            o.data.vertices.foreach_set("co", (squeeze(self.P, M, pull) if pull > 0 else self.P).astype(np.float32).ravel()), o.data.update()
            self.at = self.M @ V3(squeeze(np.array(((-0.985, -0.340, 0.625),)), M, pull)[0] if pull > 0 else (-0.985, -0.340, 0.625))

    def end(self):
        return self.at


class StumpTie:
    """His thread round the stump. set(the stump's matrix in the world, k)"""

    def __init__(self, m):
        e = self.e = H.empty("yn_stie")
        self.w = [SA.BY_ring(f"yn_sw{i}", 0.1665 + 0.0010 * (i % 2), 0.0044, m["yn_white"], e, 40, 8) for i in range(6)]
        for i, o in enumerate(self.w):
            o.location, o.rotation_euler = (0, 0, 0.215 + 0.0085 * i), (G2 + 0.045 * S(2.1 * i), 0.045 * C(1.7 * i), 0)
        self.b = bow(m, "yn_sb", 1.7, "yn_white")
        self.b.parent, self.b.location = e, (0, -0.176, 0.238)
        self.set()

    def set(self, M=None, k=1.0):
        self.e.matrix_world = FAR if M is None else M
        for i, o in enumerate(self.w):
            o.hide_render = o.hide_viewport = i >= 6 * k
        show([o for o in fam(self.b) if o.type != "EMPTY"], k >= 1.0)


# ---------------------------------------------------------------- people
def undo(p, m, knit_="yn_knit", rib="yn_rib", tee="yn_tee", skin="bz_hd3"):
    """Takes the hoodie off a child and gives it a T-shirt and a knitted sweater that can come undone. p.wear(body, own right, own left): 1 = all of it, 0 = gone."""
    g, nm = p.g, p.nm
    for o in {q for a in g.arms for e in a for q in fam(e)} | set(fam(g.root)):
        if o.name.startswith(("h_sleeve", "h_arm", "h_hoodie", "h_hoodneck", "h_hoodshell", "h_hoodrim")):
            bpy.data.objects.remove(o)
    J = SK.JUMP
    T_ = tuple((z, 0.945 * a, 0.945 * b) for z, a, b in J)
    D.loft(nm + "_tee", [[tuple(VI._round(T_, a, z)) for a in [2 * PI * i / 60 for i in range(60)]] for z in np.linspace(1.300, 0.755, 40)], m[tee], g.root, cap=False)
    lathe(nm + "_teen", [(0.058, 1.292), (0.068, 1.296), (0.070, 1.306), (0.062, 1.312)], m["yn_teed"], g.root, (0, 0.002, 0), 48, False)
    K = 84
    Z = np.linspace(1.300, 0.735, 100)
    G = np.array([[tuple(VI._round(J, 2 * PI * i / K, z, 0.0, 0.0)) for i in range(K)] for z in Z])
    G[..., :2] *= 1.03
    body = p.body = Net(nm + "_knit", 60, K, m[knit_], g.root)
    p.neckb = lathe(nm + "_nb", [(0.060, 1.290), (0.082, 1.292), (0.090, 1.306), (0.082, 1.324), (0.066, 1.328)], m[rib], g.root, (0, 0.002, 0), 48, False)
    r = [VI._round(J, 2 * PI * i / K, 0.735) for i in range(K)]
    hem = p.hem = Net(nm + "_hem", 8, K, m[rib], g.root)
    hem.put([[(q.x * f * 1.03, q.y * f * 1.03, z) for q in r] for z, f in ((0.775, 1.045), (0.765, 1.035), (0.752, 1.02), (0.740, 1.01), (0.728, 1.005), (0.716, 1.00), (0.706, 0.99), (0.702, 0.96))], np.linspace(0, 6, 8), 100)
    p.sl = [Limb(f"{nm}_sl{i}", m[knit_], 40, 30, None, 30) for i in range(2)]
    p.cu = [Limb(f"{nm}_cu{i}", m[rib], 8, 30, None, 30) for i in range(2)]
    p.ts = [VI.Tube(f"{nm}_ts{i}", m[tee], 18, 26) for i in range(2)]
    p.ar = [VI.Tube(f"{nm}_ar{i}", m[skin], 40, 26) for i in range(2)]
    p.left_, stand, old = [1.0, 1.0, 1.0], p.stand, p.hide

    def wear(b=1.0, r_=1.0, l_=1.0):
        p.left_[:] = [b, r_, l_]
    p.wear = wear

    def hem_at(b):
        return 1.285 - (1.285 - 0.735) * b

    p.hem_at = hem_at

    def go(*a, **kw):
        M = stand(*a, **kw)
        R, k = M.to_3x3(), p.k
        b = p.left_[0]
        z = hem_at(b)
        full = b > 0.995
        hem.o.hide_render = hem.o.hide_viewport = not full
        if b < 0.02:
            body.set()
        else:
            zz = np.linspace(1.300, z, 60)
            i = np.clip((1.300 - zz) / (1.300 - 0.735) * 99, 0, 98.999)
            j = i.astype(int)
            f = (i - j)[:, None, None]
            P = G[j] * (1 - f) + G[j + 1] * f
            if not full:                                        # the open edge
                P[-1, :, 2] += 0.007 * np.sin(np.arange(K) * 2 * PI / K * 42)
                P[-1, :, :2] *= 1.012
            body.put(P, (1.300 - zz) / 0.0102, 100)
        for i, s in enumerate((-1, 1)):
            h = g.hands[i]
            sh, el, Hm = g.arms[i][0].matrix_world.translation.copy(), g.arms[i][1].matrix_world.translation.copy(), h.root.matrix_world
            wr, wb = Hm @ V3((0, 0, -0.006)), Hm @ V3((0, 0, -0.060))
            inn, top = M @ V3((s * 0.100, 0.0, 1.236)), M @ V3((s * 0.146, 0.0, 1.238))
            P = [inn, top, sh.lerp(el, 0.42) + R @ V3((s * 0.006 * k, 0, 0)), el, el.lerp(wb, 0.62), wb, wr]
            c = D.bez(P, 60)
            q = [v * k for v in (0.028, 0.044, 0.050, 0.048, 0.045, 0.042, 0.040, 0.038, 0.035, 0.032, 0.029, 0.027)]
            p.ar[i].set(P, q, h, Hm)
            u = p.left_[1 + i]
            if u > 0.44:                                        # the T-shirt's own sleeve only when it can be seen
                p.ts[i].set()
            else:
                p.ts[i].set(c[0:25:3], [v * k for v in (0.026, 0.044, 0.053, 0.054, 0.055, 0.057)], None, None, 0.02, i)
            q = [v * k for v in (0.032, 0.055, 0.066, 0.066, 0.063, 0.060, 0.058, 0.056, 0.053, 0.049, 0.045, 0.043)]
            Pl = [c[j] for j in range(0, 61, 4)]
            a = np.array([tuple(x) for x in c])
            a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))])
            q = np.interp(np.linspace(0, 1, 40), a / a[-1], np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, 12), q))
            p.sl[i].lay(Pl if u > 0.02 else None, q, 0.0, min(0.945, u * 0.96), 0.03, i, 0.006 * k if u < 0.98 else 0.0)
            p.cu[i].lay(Pl if u > 0.98 else None, [v * k for v in (0.0445,) * 8 + (0.0482, 0.0488, 0.0474, 0.0432, 0.0345)], 0.925, 0.997)
            p.cut = getattr(p, "cut", [None, None])
            Y, *_ = along(Pl, 30, 0.0, 1.0)
            p.cut[i] = V3(Y[int(min(29, 29 * min(0.945, u * 0.96)))])
        p.M = M
        return M
    p.stand = go

    def gone():
        old()
        for q in (*p.sl, *p.cu, *p.ts, *p.ar):
            q.set()
    p.hide = gone
    p.objs = lambda: [o for q in (g.root, g.head, p.neck, p.h.root, *[h.root for h in g.hands], *[e for a in g.arms for e in a], *getattr(g, "legs", [])) for o in fam(q) if o.type != "EMPTY"] + [q.o for q in (*p.sl, *p.cu, *p.ts, *p.ar)]


def me_(m, k=0.86):
    """Me: ten, red hair, a sweater from my grandmother's needles."""
    p = SK._kid(m, "ynm", k, "3", "bz_hair", "parted", "yn_knit", jean="yn_jean")
    undo(p, m)
    SK.benchlegs(p, m, "yn_jean")
    HC.kneel(p, m, "yn_jean", "bz_boot")
    return p


def bro_(m, k=0.98):
    """My brother: he has his headphones on. Always."""
    p = SK._kid(m, "ynb", k, "3", "bz_hair", "boy", "yn_bro", jean="yn_jean")
    VI._dress(p, m, "yn_bro", SK.JUMP, "yn_brod", 0.0, 0.0, 1.03)
    lathe("ynb_nb", [(0.060, 1.292), (0.078, 1.296), (0.084, 1.312), (0.078, 1.330), (0.066, 1.334)], m["yn_brod"], p.g.root, (0, 0.002, 0), 48, False)
    GK.cuffs(p, m, "yn_brod")
    SK.benchlegs(p, m, "yn_jean"), HC.kneel(p, m, "yn_jean", "bz_boot")
    e = p.phones = H.empty("ynb_ph", p.h.head)
    E.tubes("ynb_bd", [[(0.112 * S(a), 0.012, 0.022 + 0.128 * C(a)) for a in np.linspace(-1.50, 1.50, 34)]], 0.0085, m["yn_cup"], e, 12)
    for s in (-1, 1):
        for r, x0, x1, q in ((0.040, 0.086, 0.104, "yn_foam"), (0.037, 0.104, 0.122, "yn_cup")):
            o = lathe("ynb_ec", [(0.0001, x0), (r * 0.9, x0), (r, x0 + 0.005), (r, x1 - 0.005), (r * 0.88, x1), (0.0001, x1)], m[q], e, (0, 0, 0), 36, False)
            o.matrix_local = tr((0, 0.012, 0.004)) @ rot(s * G2, 4, "Y")
    p.bow = bow(m, "ynb_bow", 1.9)
    p.loops = [E.tubes(f"ynb_lo{i}", [[(0.176 * 1.03 * S(a), -0.146 * 1.045 * C(a), 0.93 + 0.011 * i + 0.006 * S(2 * a + i)) for a in np.linspace(0, 2 * PI, 60)]], 0.0040, m["yn_yarn"], p.g.root, 8) for i in range(3)]
    p.bow.parent, p.bow.matrix_local = p.g.root, tr((0, 0.158, 0.945)) @ rot(PI, 4, "Z")

    def tied(on):
        for o in (*p.loops, *[q for q in fam(p.bow) if q.type != "EMPTY"]):
            o.hide_render = o.hide_viewport = not on
    p.tied = tied
    return p


WARP = (((0.044, -0.056, -0.034), (0.0050, -0.0030, 0.0010), 0.030), ((-0.044, -0.056, -0.034), (-0.0050, -0.0030, 0.0010), 0.030))


def dad_(m):
    p = BA.man(dict(m, bz_nl=m["bz_nl"]), "ynd", 1.02, (0.545, 0.345, 0.255), "yn_dad", "yn_jean", "bz_hair", "deacon", WARP, 5)
    BA.nohat(p), TG.manhair(p, m, "bz_hair", 9, 1), GN._glasses(m, p.h.head)
    return p


def mom_(m):
    return TG._mama(dict(m, ti_sk=m["bz_sk3"], ti_hd=m["bz_hd3"], ti_nl=m["bz_nl"]), "yn_mom", "bz_hair3")


def arm_(m, name, s, knit_=False):
    """My arm from my side: bare up to the T-shirt, or in the new sweater."""
    import wadi as WD
    if "yn_hd" not in m:
        a = (0.480, 0.290, 0.210)
        m["yn_hd"], m["yn_nl"] = RU.skin("yn_hd", a, tuple(q * 0.86 for q in a), (a[0], a[1] * 0.62, a[2] * 0.60), tuple(q * 0.42 for q in a), 0.03), D.mat("yn_nl", (0.560, 0.360, 0.280), 0.35)
    q = "ak_must" if knit_ else "yn_hd"
    return WD.Sleeve(name, dict(m, boyskin=m["yn_hd"], nnail=m["yn_nl"], pyj=m[q], pyja=m[q], band_=m[q]), s)


class Scissors:
    """The points look to +Z, the rings are below; flat in the X-Z plane. set(M, open_ (radians between the blades))"""

    def __init__(self, m):
        e = self.e = H.empty("yn_sci")
        self.h = []
        for s in (-1, 1):
            q = H.empty("yn_sch", e)
            o = RI.plate("yn_scb", [(-0.0065 * s, -0.030), (0.0065 * s, -0.030), (0.0080 * s, 0.0), (0.0075 * s, 0.020), (0.0010 * s, 0.092), (-0.0015 * s, 0.092), (-0.0060 * s, 0.015)][::s], 0.0022, m["yn_steel"])
            o.parent, o.location = q, (0, 0.0013 * s, 0)
            r = SA.BY_ring("yn_scr", 0.0165, 0.0042, m["yn_grip"], q, 36, 12)
            r.location = (-0.0200 * s, 0.0013 * s, -0.052)
            E.tubes("yn_scs", [[(-0.001 * s, 0.0013 * s, -0.022), (-0.006 * s, 0.0013 * s, -0.036)]], 0.0044, m["yn_grip"], q, 10)
            self.h.append(q)
        lathe("yn_scp", [(0.0001, 0.0040), (0.0040, 0.0036), (0.0042, 0.0), (0.0001, 0.0)], m["yn_nick"], e, (0, 0, 0), 20, False).rotation_euler.x = G2
        self.set()

    def set(self, M=None, open_=0.5):
        self.e.matrix_world = M or FAR
        for s, q in zip((-1, 1), self.h):
            q.rotation_euler.y = s * open_ / 2


def cereal(m):
    """A bowl and a spoon. The middle of the bowl's foot is the origin."""
    e = H.empty("yn_cer")
    lathe("yn_cb", [(0.0001, 0.004), (0.034, 0.0), (0.036, 0.006), (0.062, 0.030), (0.074, 0.060), (0.071, 0.061), (0.058, 0.032), (0.0001, 0.012)], m["yn_bowl"], e, (0, 0, 0), 44, False)
    lathe("yn_cm", [(0.0001, 0.050), (0.067, 0.050)], m["yn_milk"], e, (0, 0, 0), 36, False)
    s = H.empty("yn_spo")
    lathe("yn_spb", [(0.0001, -0.006), (0.010, -0.004), (0.015, 0.0), (0.0145, 0.001), (0.009, -0.0025), (0.0001, -0.0045)], m["yn_steel"], s, (0, 0, 0), 28, False).scale = (1.0, 1.45, 1.0)
    E.tubes("yn_sph", [[(0, 0.018, 0.0), (0, 0.045, 0.008), (0, 0.085, 0.014), (0, 0.125, 0.012)]], 0.0028, m["yn_steel"], s, 8)
    return e, s

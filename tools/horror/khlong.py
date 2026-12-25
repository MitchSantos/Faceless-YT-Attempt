"""A canal in old Siam (Nightmare Minutes EP53, after the legend of Mae Nak of Phra Khanong): a house on stilts with one floor board too narrow,
a wife who never gets up, a boat, a water jar, a bush with sticky leaves, a temple wall on the other side.
Lamplight is amber, the night is teal. Green belongs only to the lime and to the leaves. She has no reflection."""
import math
import random
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector, noise

import barbe as A
import belle as BL
import bengal as B
import birch as BI
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import gloam as Z
import hag as H
import hunan as HU
import qilou as QL
import ruban as RU
import station as Q
import timber as TI
import umi as U
import village as V
import wheat as W

C, S, PI = math.cos, math.sin, math.pi
tr, rot = Matrix.Translation, Matrix.Rotation
V3 = Vector
FAR = tr((0, -400, 0))
ease, fam, show, bx, lathe = A.ease, A.fam, A.show, A.bx, A.lathe
FZ, WZ = 2.35, -0.38                                            # the floor of the house, the water
GAP = (0.42, 0.56, 0.95, 1.95)                                  # the hole in the floor: x0, x1, y0, y1
TY, TZ = -20.0, 1.70                                            # the hut at the temple: its middle, its floor
TGAP = (0.10, 0.24, TY - 0.55, TY + 0.45)
WAIST = 0.97


def fog(m, k=0.030, most=0.95):
    return BI.air(m, k, most)


def mats():
    m = BL.mats()
    m.update(RU.mats())
    n, g = D.mat, Q.gloss
    cloth = lambda nm, a, b, sc=520, bu=0.15: n(nm, a, 0.92, b, sc, bu)    # noqa: E731
    wd = lambda nm, a, b, al, bu=0.5: U._wood(nm, a, b, al, 1.0, bu)    # noqa: E731
    m.update(
        iron=n("k_iron", (0.045, 0.043, 0.042), 0.5, (0.095, 0.055, 0.035), 16, 0.3),
        nskin=RU.skin("k_nskin", (0.440, 0.262, 0.165), (0.385, 0.222, 0.136), (0.400, 0.092, 0.080), (0.120, 0.048, 0.034), 0.05),
        meskin=n("k_meskin", (0.360, 0.205, 0.125), 0.5, (0.300, 0.165, 0.098), 26, 0.06), menail=n("k_menail", (0.500, 0.340, 0.260), 0.32, (0.440, 0.290, 0.215), 30),
        nnail=n("k_nnail", (0.560, 0.390, 0.310), 0.26, (0.500, 0.330, 0.255), 30), oldskin=n("k_oldskin", (0.300, 0.165, 0.098), 0.55, (0.225, 0.118, 0.068), 24, 0.18),
        nhair=g(n("k_nhair", (0.014, 0.011, 0.012), 0.36, (0.007, 0.006, 0.007), 900), 0.30, 0.55), iris=n("k_iris", (0.040, 0.020, 0.012), 0.2, (0.018, 0.009, 0.006), 300), greyh=n("k_greyh", (0.330, 0.320, 0.305), 0.6, (0.200, 0.195, 0.185), 900),
        blouse=cloth("k_blouse", (0.480, 0.430, 0.345), (0.400, 0.350, 0.270)), sash=cloth("k_sash", (0.215, 0.062, 0.078), (0.150, 0.040, 0.054), 420, 0.2),
        jas=n("k_jas", (0.76, 0.72, 0.62), 0.6, (0.66, 0.60, 0.50), 60), gold=BI._metal(n("k_gold", (0.680, 0.430, 0.130), 0.26, (0.520, 0.310, 0.085), 90), 0.95),
        mohom=cloth("k_mohom", (0.052, 0.066, 0.115), (0.034, 0.043, 0.078), 420, 0.18), mohomd=cloth("k_mohomd", (0.036, 0.040, 0.058), (0.022, 0.025, 0.038), 260, 0.25), uni=cloth("k_uni", (0.100, 0.128, 0.180), (0.066, 0.086, 0.124), 620, 0.14),
        straw=n("k_straw", (0.360, 0.250, 0.125), 0.9, (0.235, 0.155, 0.072), 60, 0.4), weave=n("k_weave", (0.400, 0.275, 0.135), 0.9, (0.200, 0.128, 0.060), 130, 0.8),
        rice=n("k_rice", (0.78, 0.74, 0.64), 0.55, (0.68, 0.63, 0.53), 140, 0.6), clayb=n("k_clayb", (0.300, 0.140, 0.075), 0.8, (0.200, 0.090, 0.048), 12, 0.3), bowl=g(n("k_bowl", (0.480, 0.500, 0.500), 0.22, (0.400, 0.420, 0.425), 5, 0.1), 0.18, 0.6),
        blue=g(n("k_blue", (0.050, 0.090, 0.210), 0.22, (0.035, 0.060, 0.150), 30), 0.18, 0.6), fish=n("k_fish", (0.300, 0.150, 0.062), 0.42, (0.115, 0.050, 0.024), 40, 0.5), chili=g(n("k_chili", (0.420, 0.040, 0.016), 0.2, (0.300, 0.026, 0.010), 30), 0.15, 0.6),
        lime=lime_mat("k_lime", (0.250, 0.430, 0.040), (0.150, 0.310, 0.028)), limein=g(n("k_limein", (0.560, 0.640, 0.210), 0.25, (0.440, 0.540, 0.130), 40, 0.4), 0.2, 0.6), limew=n("k_limew", (0.74, 0.76, 0.56), 0.6),
        green=leaf_mat("k_green", (0.070, 0.250, 0.035), (0.040, 0.165, 0.022)), stem=n("k_stem", (0.060, 0.110, 0.030), 0.7, (0.050, 0.072, 0.024), 20, 0.4), plug=wd("k_plug", (0.300, 0.190, 0.095), (0.180, 0.110, 0.052), "z"),
        glazej=g(n("k_glazej", (0.130, 0.060, 0.028), 0.30, (0.055, 0.026, 0.014), 7, 0.25), 0.26, 0.6), wetd=g(n("k_wetd", (0.050, 0.034, 0.022), 0.25, (0.032, 0.022, 0.015), 9, 0.6), 0.22, 0.6),
        white_=n("k_white", (0.560, 0.555, 0.530), 0.9, (0.420, 0.415, 0.400), 1.7, 0.2), cut2=n("k_cut2", (0.010, 0.009, 0.009), 0.8),
    )
    m.update(
        teaky=fog(wd("k_teaky", (0.215, 0.115, 0.054), (0.105, 0.054, 0.026), "y"), 0.02), teakx=fog(wd("k_teakx", (0.190, 0.100, 0.048), (0.092, 0.048, 0.024), "x"), 0.02), teakz=fog(wd("k_teakz", (0.185, 0.098, 0.048), (0.088, 0.046, 0.023), "z"), 0.02),
        dteakx=fog(wd("k_dteakx", (0.085, 0.052, 0.034), (0.044, 0.028, 0.019), "x")), dteakz=fog(wd("k_dteakz", (0.090, 0.055, 0.036), (0.046, 0.029, 0.020), "z")), dteaky=fog(wd("k_dteaky", (0.085, 0.052, 0.034), (0.044, 0.028, 0.019), "y")),
        thatch=fog(n("k_thatch", (0.120, 0.090, 0.058), 1.0, (0.058, 0.043, 0.030), 26, 1.0)), thatchi=n("k_thatchi", (0.170, 0.120, 0.070), 1.0, (0.095, 0.066, 0.040), 30, 0.8),
        dirt=fog(n("k_dirt", (0.105, 0.072, 0.046), 1.0, (0.058, 0.040, 0.027), 6, 0.9)), mud=fog(g(n("k_mud", (0.050, 0.038, 0.030), 0.45, (0.030, 0.023, 0.018), 5, 0.8), 0.40, 0.4)),
        palmt=fog(n("k_palmt", (0.040, 0.040, 0.042), 0.95, (0.024, 0.025, 0.028), 14, 0.6)), palml=fog(n("k_palml", (0.020, 0.036, 0.040), 0.7, (0.012, 0.023, 0.027), 12)), reed=fog(n("k_reed", (0.045, 0.056, 0.052), 0.85, (0.027, 0.035, 0.034), 14)),
        tileo=fog(n("k_tileo", (0.200, 0.068, 0.034), 0.6, (0.120, 0.040, 0.022), 5, 0.4)), gilt=fog(BI._metal(n("k_gilt", (0.620, 0.400, 0.120), 0.32, (0.430, 0.260, 0.075), 40), 0.9)), wallw=fog(n("k_wallw", (0.480, 0.475, 0.450), 0.92, (0.330, 0.330, 0.320), 1.1, 0.25)),
        far=fog(n("k_far", (0.020, 0.030, 0.036), 0.95, (0.012, 0.019, 0.024), 0.8), 0.030, 0.97),
    )
    for k, c, e in (("lit", (1.0, 0.56, 0.20), 1.5), ("moon", (0.90, 0.95, 1.0), 1.5)):
        m[k], m[k + "k"] = V.emit("k_" + k, c, e)
    m["skirt"] = skirt_mat()
    return m


def skirt_mat():
    """A woven tube skirt: dark, fine stripes across, a broad patterned hem. The pattern runs with the height."""
    m = D.mat("k_skirt", (0.070, 0.036, 0.044), 0.9, (0.046, 0.024, 0.030), 520, 0.2)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    at, rp, mx = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeValToRGB"), nt.nodes.new("ShaderNodeMixRGB")
    at.attribute_name = "weave"
    rp.color_ramp.interpolation = "CONSTANT"
    e = rp.color_ramp.elements
    stops = [(0.0, 1), (0.020, 0), (0.035, 2), (0.060, 0), (0.080, 1), (0.120, 2), (0.135, 1), (0.175, 0), (0.195, 2), (0.215, 0), (0.40, 1), (0.408, 0), (0.60, 1), (0.608, 0), (0.80, 1), (0.808, 0)]
    cols = {0: (0, 0, 0, 1), 1: (0.330, 0.150, 0.040, 1), 2: (0.260, 0.052, 0.050, 1)}
    while len(e) < len(stops):
        e.new(1.0)
    for q, (p, c) in zip(e, stops):
        q.position, q.color = p, cols[c]
    ad = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(at.outputs["Fac"], rp.inputs[0]), nt.links.new(rp.outputs[0], ad.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation, gt.inputs[1].default_value = "GREATER_THAN", 0.05
    nt.links.new(ad.outputs[0], gt.inputs[0]), nt.links.new(gt.outputs[0], mx.inputs[0]), nt.links.new(src, mx.inputs[1]), nt.links.new(rp.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], b.inputs["Base Color"])
    return m


def weave(o, vals):
    a = o.data.attributes.new("weave", "FLOAT", "POINT")
    a.data.foreach_set("value", np.asarray(vals, np.float32))


def lime_mat(name, a, b):
    m = Q.gloss(D.mat(name, a, 0.32, b, 9, 0.0), 0.30, 0.5)
    nt = m.node_tree
    bp, vo = nt.nodes.new("ShaderNodeBump"), nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value, bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 520, 0.25, 0.0006
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"]), nt.links.new(vo.outputs["Distance"], bp.inputs["Height"]), nt.links.new(bp.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
    return m


def leaf_mat(name, a, b):
    m = D.mat(name, a, 0.42, b, 22, 0.35)
    q = m.node_tree.nodes["Principled BSDF"]
    q.inputs["Sheen Weight"].default_value, q.inputs["Sheen Roughness"].default_value = 0.35, 0.4
    q.inputs["Specular IOR Level"].default_value = 0.5
    return m


def warped(fn, cls, *a, **k):
    """A sculpted head whose clay is pushed about before the hair goes on."""
    old = BI.load

    def load(name):
        q, v, me = old(name)
        return q, fn(v.copy()), me
    BI.load = load
    try:
        return cls(*a, **k)
    finally:
        BI.load = old


# ---------------------------------------------------------------- the arm that does not end
def even(P, n):
    """The same path with n points at equal steps, and its length."""
    P = np.asarray([tuple(p) for p in P], float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    t = np.linspace(0, d[-1], n)
    return np.stack([np.interp(t, d, P[:, k]) for k in range(3)], 1), d[-1]


class Arm:
    """One arm of hers. along(points, hand): the skin runs through the points (shoulder first) and ends in the hand; every 0.27 m there is one more elbow."""

    def __init__(self, name, m, s, n=420, k=20):
        self.n, self.k, self.s = n, k, s
        f = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(n - 1) for i in range(k)]
        self.o = E.solid(name, np.zeros((n * k, 3)), f, m["nskin"])
        self.h = B.Hand(name + "_hand", m["nskin"], m["nnail"], s=s, size=0.92, long=1.10, thin=0.88, knob=0.08)
        self.b = [B.torus(f"{name}_b{i}", 0.0330, 0.0028, 0.0, m["gold"], None, 0.94) for i in range(2)]
        c = 12
        self.cn, self.ck = c, 40
        self.cap = E.solid(name + "_cap", np.zeros((c * 40, 3)), [(j * 40 + i, j * 40 + (i + 1) % 40, (j + 1) * 40 + (i + 1) % 40, (j + 1) * 40 + i) for j in range(c - 1) for i in range(40)], m["blouse"])
        self.cap.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        self.hide()

    def objs(self):
        return [self.o, self.cap, *self.b, self.h.ob, self.h.nob]

    def hide(self):
        self.o.location = self.cap.location = (0, -400, 0)
        self.h.place()
        for b in self.b:
            b.matrix_world = FAR

    def along(self, pts, hand, bones=0.27, zig=0.0, cap=True, fat=1.0, smooth=8):
        """pts: shoulder ... last point before the wrist; hand: world matrix of the hand (wrist)."""
        w = hand.translation
        back = w - hand.to_3x3() @ V3((0, 0, 0.050))
        q = D.bez([V3(p) for p in pts] + [back, w + hand.to_3x3() @ V3((0, 0, 0.012))], (len(pts) + 1) * smooth)
        P, L = even(q, self.n)
        d = L * (1 - np.linspace(0, 1, self.n))                 # metres to the wrist
        if zig:                                                 # the bones do not quite line up
            T = np.gradient(P, axis=0)
            T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
            sd = np.cross(T, (0.31, 0.22, 0.93))
            sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9
            tri = np.abs(((d / bones) % 2) - 1) * 2 - 1
            P = P + sd * (zig * tri * np.clip(d / 0.4 - 0.3, 0, 1) * np.clip((L - d) / 0.4 - 0.2, 0, 1))[:, None]
        self.P, self.L = P, L
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        r = np.interp(d, (0, 0.03, 0.10, 0.20, 0.27, 0.40, 0.52, 0.9, 40), (0.0205, 0.0215, 0.0262, 0.0308, 0.0290, 0.0318, 0.0335, 0.0300, 0.0300)) * fat
        r *= 1 + 0.10 * np.exp(-(((d / bones + 0.5) % 1 - 0.5) / 0.09) ** 2) * (d > 0.15) * (d < L - 0.15)      # a knob at every joint
        r *= 1 - 0.30 * np.clip(1 - (L - d) / 0.08, 0, 1) * (1 if cap else 0)
        side = hand.to_3x3() @ V3((1, 0, 0))
        R = np.zeros((self.n, 3, 2))
        for j in range(self.n - 1, -1, -1):
            t = V3(T[j])
            side = (side - t * side.dot(t)).normalized()
            R[j, :, 0], R[j, :, 1] = side, t.cross(side)
        a = 2 * PI * np.arange(self.k) / self.k
        ov = 1 - 0.14 * np.clip(1 - d / 0.07, 0, 1)
        X = P[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * R[:, None, :, 0] + (ov[:, None] * np.sin(a)[None])[..., None] * R[:, None, :, 1])
        self.o.location = (0, 0, 0)
        self.o.data.vertices.foreach_set("co", X.astype(np.float32).ravel())
        self.o.data.update()
        self.h.place(hand)
        for i, b in enumerate(self.b):
            j = int(np.argmin(np.abs(d - 0.058 - 0.011 * i)))
            b.matrix_world = tr(P[j]) @ Matrix((R[j, :, 0], R[j, :, 1], T[j])).transposed().to_4x4() @ rot(0.10 * (i - 0.5), 4, "X")
        self.cap.location = (0, 0, 0) if cap else (0, -400, 0)
        if cap:
            Y = []
            for i in range(self.cn):
                u = i / (self.cn - 1)
                j = int(np.argmin(np.abs((L - d) - (0.002 + 0.146 * u))))
                rr = np.interp(u, (0, 0.06, 0.20, 0.6, 1.0), (0.020, 0.044, 0.0545, 0.0545, 0.057))
                b_ = 2 * PI * np.arange(40) / 40
                rr = rr * (1 + 0.035 * np.sin(7 * b_ + 2) * u)
                Y.append(P[j][None] + rr[:, None] * (np.cos(b_)[:, None] * R[j, :, 0][None] + np.sin(b_)[:, None] * R[j, :, 1][None]))
            self.cap.data.vertices.foreach_set("co", np.concatenate(Y).astype(np.float32).ravel())
            self.cap.data.update()

    def bend(self, sh, hand, hint, L=0.262, **k):
        """The arm of a woman: one elbow."""
        w = hand.translation
        e = Z.elbow(sh, w, L, hint)
        sh = V3(sh)
        self.along([sh, sh.lerp(e, 0.50), sh.lerp(e, 0.86), e.lerp(w, 0.16), e.lerp(w, 0.5)], hand, zig=0.0, bones=99.0, smooth=10, **k)


# ---------------------------------------------------------------- Nak
HC = RU.HC - V3((0, 0, 0.060))


def _push(v, at, d, r):
    for s in ((-1, 1) if at[0] else (1,)):
        w = np.exp(-(((v - np.array((s * at[0], at[1], at[2]))) / r) ** 2).sum(1))
        v += w[:, None] * np.array((s * d[0], d[1], d[2]))


def nakface(v):
    """The same clay, younger and rounder: a short soft jaw, full cheeks and lips, a small nose."""
    z = v[:, 2]
    zz = np.where(z > -0.125, 0.007 + (z - 0.007) * 0.925, z + 0.0099)
    v[:, 2] = zz
    zq = np.clip((0.010 - v[:, 2]) / 0.085, 0, 1) * np.clip((v[:, 2] + 0.150) / 0.030, 0, 1) * np.clip((0.045 - v[:, 1]) / 0.030, 0, 1)
    v[:, 0] *= 1 - 0.115 * zq                                   # the face runs together towards the chin
    _push(v, (0.056, -0.030, -0.070), (-0.0050, 0.002, 0.002), 0.026), _push(v, (0.030, -0.074, -0.090), (-0.0010, 0.0035, 0.0030), 0.020), _push(v, (0, -0.085, -0.098), (0, 0.0035, 0.0030), 0.018)
    _push(v, (0.050, -0.058, -0.012), (0.0022, -0.0034, 0.0), 0.018), _push(v, (0.036, -0.074, -0.046), (-0.0010, 0.0024, 0.0), 0.016), _push(v, (0.060, -0.035, 0.030), (-0.0020, 0, 0), 0.026)
    _push(v, (0, -0.104, -0.022), (0, 0.0035, 0.002), 0.012), _push(v, (0.012, -0.098, -0.026), (0.0016, -0.0010, 0.001), 0.008), _push(v, (0, -0.094, 0.006), (0, 0.0030, 0), 0.014)
    _push(v, (0.010, -0.094, -0.054), (0, -0.0024, -0.0004), 0.010), _push(v, (0.010, -0.092, -0.066), (0, -0.0024, -0.0008), 0.010)
    # a short lower face: the mouth sits close under the nose, the chin follows; the hollows of the cheeks are filled
    _push(v, (0.047, -0.044, -0.048), (0.0050, -0.0046, 0), 0.023), _push(v, (0.036, -0.066, -0.062), (0.0048, -0.0046, 0), 0.018), _push(v, (0.052, -0.026, -0.070), (0.0040, -0.0020, 0), 0.022)
    _push(v, (0.021, -0.088, -0.042), (0, 0.0030, 0), 0.012), _push(v, (0, -0.096, -0.043), (0, 0.0026, 0), 0.010)
    zs = np.linspace(-0.26, 0.16, 1200)
    dz = np.interp(zs, (-0.175, -0.128, -0.100, -0.051, -0.023), (0.0, 0.0100, 0.0135, 0.0115, 0.0))
    for _ in range(3):
        dz = np.convolve(np.pad(dz, 9, mode="edge"), np.ones(19) / 19, "valid")
    v[:, 2] += np.interp(v[:, 2], zs, dz)
    nk = np.clip((-0.098 - v[:, 2]) / 0.030, 0, 1) * np.clip((v[:, 1] + 0.075) / 0.030, 0, 1)
    v[:, 0] *= 1 - 0.13 * nk
    v[:, 1] = v[:, 1] + (0.022 - v[:, 1]) * 0.10 * nk
    return v


class NakHead(RU.Head):
    """Her hair comes low over the temples; calm, thin brows; the teeth moved up with the mouth."""
    WAY = ((0.012, 0.60), (0.35, 0.47), (0.70, 0.20), (1.05, -0.06), (1.40, -0.20), (1.75, -0.18), (2.15, -0.02), (2.60, 0.26))

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        c, v = self.me.color_attributes["map"].data, self.v0        # red lips, so that the mouth is read from the boat
        q = np.empty(len(v) * 4, np.float32)
        c.foreach_get("color", q)
        q = q.reshape(-1, 4)
        w = (np.abs(v[:, 0]) < 0.034) & (v[:, 1] < -0.068) & (v[:, 2] < -0.030) & (v[:, 2] > -0.064)
        q[w, 1] = np.clip((q[w, 1] - 0.22) * 2.0, 0, 1) + np.minimum(q[w, 1], 0.22)
        q[~w, 1] *= 0.80
        c.foreach_set("color", np.clip(q, 0, 1).ravel())

    def teeth(self, m):
        o = super().teeth(m)
        o.data.transform(tr((0, 0.0025, 0.0118)))
        return o

    def _brows(self, r, m, grey):
        L = []
        hit = lambda x, z: self.tree.ray_cast(V3((x, -0.3, z)), V3((0, 1, 0)))[0]    # noqa: E731
        for s in (-1, 1):
            for _ in range(300):
                u = r.random()
                x, z = 0.0135 + 0.0325 * u, 0.0245 + 0.0050 * S(min(1, u * 1.15) * 1.9) - 0.0040 * max(0, u - 0.60) / 0.40 + r.normal() * 0.00072 * (1.15 - 0.85 * u)
                ln = 0.0062 * (1.0 - 0.30 * u)
                dx, dz = s * ln * 0.95, ln * (0.34 * (1 - u) - 0.30 * u)
                q = [hit(s * x + dx * k / 4, z + dz * k / 4) for k in range(5)]
                if all(q):
                    L.append([(p.x, p.y - 0.0004 - 0.0005 * S(PI * k / 4), p.z) for k, p in enumerate(q)])
        RU.strands(self.name + "_brow", L, 0.00026, m, self.head, 0.8)


class Nak:
    """A young wife in a cotton blouse, a sash and a woven skirt. Origin on the floor, she faces -Y. sit=True: legs folded to one side on the boards.
    Her right hand is hands[0]. A hand is a world matrix (a normal arm) or (points, matrix) for the other kind."""
    TAB = [(0.86, 0.176, 0.150, 0.000, 0.006), (0.97, 0.138, 0.112, 0.002, 0.005), (1.05, 0.128, 0.102, 0.000, 0.004), (1.12, 0.134, 0.106, 0.000, 0.004), (1.175, 0.140, 0.116, -0.007, 0.003), (1.215, 0.146, 0.112, -0.007, 0.002),
           (1.26, 0.146, 0.098, -0.002, 0.0), (1.30, 0.125, 0.086, 0.004, 0.0), (1.325, 0.096, 0.078, 0.010, 0.0)]

    FACE, HEAD = staticmethod(nakface), NakHead

    def __init__(self, m, name="nk"):
        self.name = name
        self.root = H.empty(name)
        self.tors = H.empty(name + "_t", self.root)
        hc = HC - V3((0, 0, WAIST))
        self.body = H.empty(name + "_hc", self.tors, hc)
        self.h = warped(type(self).FACE, type(self).HEAD, name, "lady", m, m["nskin"], self.body, m["iris"], m["nhair"], 3)
        self.eye = V3((0, 0, 1.5))
        self._blouse(m), self._sash(m), self._skirts(m), self._jasmine(m)
        self.arms = [Arm(name + "_a0", m, 1), Arm(name + "_a1", m, -1)]
        self.sit = None
        self.hide()

    def _ring(self, z, K_=132, off=0.0):
        w, d, yc, fo = D.interp(self.TAB, z)
        row = []
        lo = self.h.v0[:, 2].min() + HC.z + 0.004
        for i in range(K_):
            a = 2 * PI * i / K_
            top = max(0.0, (z - 1.24) / 0.082)
            zz = z - top * (0.036 * max(0, S(a)) ** 1.5 + 0.026 * max(0, -S(a)) ** 1.5)
            f = fo * (S(a * 13 + 2.2 * noise.noise((C(a), S(a), z * 1.3))) + 0.7 * noise.noise((C(a) * 3, S(a) * 3, z * 3.5))) + off
            x, y = C(a) * (w + f), yc + S(a) * (d + f)
            if zz > lo:
                o, dr = V3((0, 0.030, zz - HC.z)), V3((x, y - HC.y - 0.030, 0)).normalized()
                p, _, _, _ = self.h.tree.ray_cast(o + dr * 0.4, -dr)
                if p is not None:
                    r0, r1 = math.hypot(x, y - HC.y - 0.030), (p - o).length + 0.0050 + off + 0.003 * (1 - top)
                    if r1 > r0:
                        x, y = dr.x * r1, dr.y * r1 + HC.y + 0.030
            row.append((x, y, zz - WAIST))
        return row

    def _blouse(self, m):
        rows = [self._ring(z) for z in np.linspace(0.945, 1.322, 40)]
        o = D.loft(self.name + "_bl", rows, m["blouse"], self.tors, cap=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.0035
        E.tubes(self.name + "_neck", [[tuple(V3(p) + V3((0, 0, 0.001))) for p in rows[-1] + rows[-1][:1]]], 0.0034, m["blouse"], self.tors, 8)

    def _sash(self, m):
        """From her right hip over the left shoulder and round."""
        rows = []
        for j in range(9):
            v = j / 8 - 0.5
            row = []
            for i in range(161):
                a = 2 * PI * i / 160
                z = 1.150 + 0.128 * C(a) + v * (0.115 - 0.020 * C(a)) + 0.004 * S(a * 9 + 6 * v)
                z = min(1.318, max(0.95, z))
                w, d, yc, _ = D.interp(self.TAB, z)
                q = 0.0100 + 0.0035 * S(v * 26 + 1.6 * S(a * 2)) + 0.010 * max(0, C(a)) ** 6
                row.append((C(a) * (w + q), yc + S(a) * (d + q), z - WAIST))
            rows.append(row)
        o = D.loft(self.name + "_sash", rows, m["sash"], self.tors, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.003

    def _skirts(self, m):
        rows, val = [], []
        K_ = 150
        for z in np.linspace(0.07, 0.985, 44):
            u = (z - 0.07) / 0.915
            w = np.interp(u, (0, 0.45, 0.80, 0.93, 1.0), (0.205, 0.194, 0.190, 0.170, 0.156))
            d = np.interp(u, (0, 0.45, 0.80, 0.93, 1.0), (0.165, 0.152, 0.156, 0.142, 0.130))
            for i in range(K_):
                a = 2 * PI * i / K_
                pl = math.exp(-((a - 1.5 * PI - 0.20) / 0.16) ** 2)     # the fold in front
                f = 0.012 * (1 - 0.6 * u) * S(a * 7 + 1.5 * noise.noise((C(a), S(a), u * 2))) + 0.016 * pl
                rows.append((C(a) * (w + f), S(a) * (d + f) + 0.004, z)), val.append(u)
        f = [(j * K_ + i, j * K_ + (i + 1) % K_, (j + 1) * K_ + (i + 1) % K_, (j + 1) * K_ + i) for j in range(43) for i in range(K_)]
        self.stand = E.solid(self.name + "_sk", rows, f, m["skirt"], self.root)
        weave(self.stand, val)
        self.stand.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        self.feet = []
        for s in (-1, 1):
            e = H.empty(self.name + "_ft", self.root, (s * 0.080, 0.02, 0.0))
            B.foot(e, s, m["nskin"], m["nnail"]), self.feet.append(e)
        # sitting: hips, two thighs, the shins folded away to her left
        caps = [((-0.03, 0.050, 0.0), (0.05, 0.056, 0.0), 0.180, 0.205), ((-0.080, 0.02, 0.0), (-0.200, -0.33, 0.0), 0.115, 0.125), ((0.080, 0.0, 0.0), (0.000, -0.34, 0.0), 0.118, 0.132), ((-0.190, -0.35, 0.0), (0.330, -0.200, 0.0), 0.092, 0.096), ((0.000, -0.33, 0.0), (0.360, -0.060, 0.0), 0.094, 0.100),
                ((0.0, -0.02, 0.0), (-0.100, -0.345, 0.0), 0.140, 0.118), ((-0.170, -0.345, 0.0), (-0.020, -0.345, 0.0), 0.108, 0.085)]    # the cloth is stretched from knee to knee
        nx, ny = 190, 190
        x, y = np.meshgrid(np.linspace(-0.42, 0.62, nx), np.linspace(-0.66, 0.40, ny))
        x, y = x.ravel(), y.ravel()
        z = np.zeros_like(x)
        for (a, b, r, h) in caps:
            a, b = np.array(a[:2]), np.array(b[:2])
            ab = b - a
            t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / (ab @ ab + 1e-9), 0, 1)
            q = np.hypot(x - a[0] - t * ab[0], y - a[1] - t * ab[1]) / r
            z = (z ** 2.4 + (h * np.sqrt(np.clip(1 - np.clip(q, 0, 1.6) ** 2 * 0.62, 0, 1)) * (1 / (1 + np.exp((q - 1.10) / 0.055)))) ** 2.4) ** (1 / 2.4)
        fold = V.nz(x, y, 7.0, 3)
        z = z + 0.010 * np.sin(38 * (x * 0.55 + y) + 3 * fold) * np.clip(z / 0.12, 0, 1) * np.clip(1.4 - z / 0.16, 0, 1) + 0.005 * fold * (z > 0.03)
        z = np.where(z < 0.012, -0.03, z)
        # the hem side is the side of her feet: the pattern runs along the legs
        u = np.clip(1 - ((x + 0.10) * 0.86 - (y + 0.05) * 0.10) / 0.52, 0, 1)
        g = np.arange(nx * ny).reshape(ny, nx)
        qf = np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4)
        self.seat = E.solid(self.name + "_seat", np.stack([x, y, z], 1), qf[(z[qf] > 0).any(1)], m["skirt"], self.root)
        weave(self.seat, u)
        self.sfeet = []
        for i, (p, a) in enumerate((((0.455, -0.170, 0.040), (-0.96, -0.28, 0.02)), ((0.475, -0.030, 0.036), (-0.95, -0.30, 0.02)))):
            e = H.empty(self.name + "_sft", self.root)
            zx = V3(a).normalized()
            yx = -(V3((0.55, 0.80, -0.10)) - zx * V3((0.55, 0.80, -0.10)).dot(zx)).normalized()     # the toes point back
            e.matrix_local = tr(p) @ Matrix((yx.cross(zx), yx, zx)).transposed().to_4x4()
            B.foot(e, (-1, 1)[i], m["nskin"], m["nnail"]), self.sfeet.append(e)

    def _jasmine(self, m):
        """A string of buds round the knot of her hair."""
        r, bm = random.Random(4), bmesh.new()
        c = V3(self.h.bun)
        q = c.normalized().to_track_quat("Z", "Y").to_matrix()
        for k in range(30):
            a = 2 * PI * k / 30
            p = c + q @ V3((C(a) * 0.050, S(a) * 0.050, 0.000 + 0.002 * S(3 * a)))
            bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=7, radius=1.0, matrix=tr(p) @ q.to_4x4() @ rot(a, 4, "Z") @ rot(0.4 * r.random(), 4, "Y") @ Matrix.Diagonal((0.0062, 0.0054, 0.0080, 1)))
        D.obj(self.name + "_jas", bm, m["jas"], self.h.head)

    def hide(self):
        self.root.matrix_world = FAR
        for a in self.arms:
            a.hide()

    def sh(self, i):
        """The shoulder of arm i in the world."""
        return self.T @ V3(((-1, 1)[i] * 0.112, 0.004, 1.262 - WAIST))

    def pose(self, M, sit=True, lean=0.0, turn=0.0, hands=(None, None), hint=((-0.7, 0.35, -0.6), (0.7, 0.35, -0.6)), zig=0.012, **face):
        """lean: forward from the waist; turn: the chest to her left. face: yaw, nod, tilt, gaze, lids, jaw, smile."""
        self.root.matrix_world = M
        if sit != self.sit:
            self.sit = sit
            show([self.stand] + [o for f in self.feet for o in fam(f)], not sit), show([self.seat] + [o for f in self.sfeet for o in fam(f)], sit)
        L = tr((0, 0.045 if sit else 0, 0.205 if sit else WAIST)) @ rot(turn, 4, "Z") @ rot(lean, 4, "X")
        self.tors.matrix_local, self.T = L, M @ L
        self.h.set(**face)
        self.eye = self.T @ (V3((0, -0.10, 0)) + HC - V3((0, 0, WAIST)))
        R3 = self.T.to_3x3()
        for i, (a, h) in enumerate(zip(self.arms, hands)):
            if h is None:                                       # at rest in her lap, or beside her
                s = (-1, 1)[i]
                h = M @ (B.grip(V3((s * 0.075, -0.235, 0.232)), V3((-s * 0.75, -0.62, -0.18)), V3((-s * 0.10, 0.05, -1))) if sit else B.grip(V3((s * 0.215, -0.045, 0.80)), V3((-s * 0.06, -0.10, -1)), V3((-s, 0.1, 0))))
                a.h.set((0.22, 0.26, 0.30, 0.34), 0.25)
            if isinstance(h, tuple):
                a.along([self.sh(i)] + [V3(p) for p in h[0]], h[1], zig=zig)
            else:
                a.bend(self.sh(i), h, R3 @ V3(hint[i]))

    def objs(self):
        return [o for o in fam(self.root) if o.type != "EMPTY"] + [o for a in self.arms for o in a.objs()]

    def unmirrored(self):
        """The water does not show her."""
        for o in self.objs():
            o.visible_glossy = False


# ---------------------------------------------------------------- the house on stilts
def boards(name, x0, x1, y0, y1, z, w, m, par=None, gap=None, seed=1, thick=0.035, gd=0.006):
    """Boards along Y. gap = (x0, x1, y0, y1): there the floor is open."""
    r, L, x = random.Random(seed), [], x0
    cuts = sorted([x0, x1] + ([gap[0], gap[1]] if gap else []))
    for a, b in zip(cuts, cuts[1:]):
        n = max(1, round((b - a) / w))
        for i in range(n):
            u, v = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            op = gap and abs(u - gap[0]) < 1e-6 and b == gap[1]
            for (p, q) in (((y0, gap[2]), (gap[3], y1)) if op else ((y0, y1),)):
                yy = [p, q] if q - p < 2.2 else [p, p + (q - p) * r.uniform(0.35, 0.65), q]
                for s, t in zip(yy, yy[1:]):
                    L.append(bx(name, ((u + v) / 2, (s + t) / 2, z - thick / 2 + r.uniform(-0.0025, 0.0025)), (v - u - gd, t - s - 0.004, thick), m, par, 0.004))
    return L


def thatch(name, A_, B_, C_, D_, m, par, rows=16, seed=1, ends=1600):
    """Palm-leaf roof between two edges: A-B is the ridge, D-C the eave. Layers like shingles, ragged ends."""
    A_, B_, C_, D_ = (V3(q) for q in (A_, B_, C_, D_))
    nrm = (B_ - A_).cross(D_ - A_).normalized()
    nrm = nrm if nrm.z > 0 else -nrm
    a, ab, ad = np.array(A_), np.array(B_ - A_), np.array(D_ - A_)
    cd = np.array(C_ - D_)

    def f(u, v):
        q = v * rows
        saw = q - np.floor(q)
        h = 0.030 + 0.040 * saw + 0.012 * V.nz(u * 60, np.floor(q) * 3.1, 1.0, seed) + 0.008 * V.nz(u * 260, v * 9, 1.0, seed + 5)
        h = np.where(v > 0.999, 0.0, h)
        P = a[None] + u[:, None] * (ab * (1 - v[:, None]) + cd * v[:, None]) + v[:, None] * ad + h[:, None] * np.array(nrm)[None]
        return P[:, 0], P[:, 1], P[:, 2]
    o = V.grid(name, 170, rows * 7, f, m["thatch"])
    q = E.solid(name + "_u", [A_, B_, C_, D_], [(0, 1, 2, 3)], m["thatchi"], None, False)
    r, bm = random.Random(seed), bmesh.new()
    dn = (D_ - A_).normalized()
    for i in range(ends):
        k = r.randrange(1, rows + 1)
        u, v = r.random(), k / rows - 0.004
        p = A_ + (B_ - A_) * u * (1 - v) + (C_ - D_) * u * v + (D_ - A_) * v + nrm * r.uniform(0.02, 0.07)
        d = (dn + V3((r.gauss(0, 0.18), r.gauss(0, 0.18), r.gauss(-0.12, 0.10)))).normalized() * r.uniform(0.05, 0.16)
        s = (B_ - A_).normalized() * r.uniform(0.004, 0.009)
        bm.faces.new([bm.verts.new(p - s), bm.verts.new(p + s), bm.verts.new(p + d)])
    e = D.obj(name + "_e", bm, m["thatch"], None, shade=False)
    for x in (o, q, e):
        x.parent = par
    return [o, q, e]


def barge(name, m, par, x, ridge, eave, s):
    """The curved board on a gable with its tip turned up: what makes the outline of a Thai house."""
    R_, E_ = V3((x, *ridge)), V3((x, *eave))
    d = (E_ - R_)
    up = V3((0, -d.z * s, abs(d.y))).normalized()
    pts = [R_ + V3((0, 0, 0.26)), R_ + d * 0.06 + V3((0, 0, 0.02)), R_ + d * 0.35 - V3((0, 0, 0.06)), R_ + d * 0.72 - V3((0, 0, 0.055)), R_ + d * 0.98, E_ + V3((0, s * 0.13, 0.05)), E_ + V3((0, s * 0.19, 0.17)), E_ + V3((0, s * 0.17, 0.27))]
    P = D.bez(pts, 60)
    rows = []
    for j, p in enumerate(P):
        t = (P[min(j + 1, 60)] - P[max(j - 1, 0)]).normalized()
        n = V3((1, 0, 0)).cross(t).normalized()
        w = np.interp(j / 60, (0, 0.05, 0.5, 0.86, 1), (0.02, 0.085, 0.105, 0.085, 0.008))
        rows.append([p + n * (q * w) + V3((k * 0.022, 0, 0)) for q, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    o = D.loft(name, rows, m, par)
    for f in o.data.polygons:
        f.use_smooth = False
    return o


def oil_lamp(m, name, at, chain=0.5):
    """A brass lamp on a chain with one flame. Returns (light, flame, halo)."""
    e = H.empty(name, None, at)
    lathe(name + "_b", [(0.0001, -0.030), (0.030, -0.028), (0.070, -0.004), (0.082, 0.012), (0.078, 0.014), (0.062, 0.004), (0.0001, -0.004)], m["gold"], e, n=48)
    for k in range(3):
        a = 2 * PI * k / 3 + 0.5
        D.tube(name + "_c", [V3((C(a) * 0.076, S(a) * 0.076, 0.012)), V3((C(a) * 0.040, S(a) * 0.040, 0.150)), V3((0, 0, 0.290))], 0.0022, m["gold"], e)
    D.tube(name + "_ch", [V3((0, 0, 0.285)), V3((0, 0, chain))], 0.0040, m["iron"], e)
    fm, fk = V.emit(name + "_f", (1.0, 0.50, 0.14), 7.0)
    fl = lathe(name + "_fl", [(0.0004, 0.004), (0.0085, 0.016), (0.0110, 0.028), (0.0090, 0.044), (0.0045, 0.062), (0.0012, 0.080), (0.0001, 0.086)], fm, e, n=22)
    fl.visible_shadow = fl.visible_diffuse = False
    li = BZ.lamp(name + "_l", "POINT", (1.0, 0.60, 0.26), 0.0, 0.018)
    li.location = V3(at) + V3((0, 0, 0.050))
    return li, fl, HU.halo(name + "_h", (1.0, 0.52, 0.18))


class House:
    """Teak on stilts, porch to the water. z = FZ is the floor. set(lamp power, t, cam)."""
    LAMP = V3((-0.66, 1.02, FZ + 1.20))

    def __init__(self, m):
        r = self.root = H.empty("hs")
        self.floor = boards("hs_f", -2.60, 2.60, 0.0, 5.2, FZ, 0.185, m["teaky"], r, GAP, 3)
        for y in (0.10, 0.80, 2.10, 3.6, 5.05):                   # joists, away from the hole
            bx("hs_j", (0, y, FZ - 0.095), (5.3, 0.085, 0.115), m["teakx"], r, 0.006)
        for x in (-2.35, 0.0, 2.35):
            for y in (0.16, 2.45, 5.0):
                lathe("hs_p", [(0.125, -0.2), (0.118, 0.8), (0.110, FZ - 0.16)], m["dteakz"], r, (x + (0.0 if x else -0.25), y, 0), n=26, cap=True)
        # the back room: panels, a door with light in it, a window
        z1 = FZ + 2.15
        for a, b in ((-2.5, -0.55), (0.42, 2.5)):
            n = round((b - a) / 0.62)
            for i in range(n):
                u, v = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                bx("hs_w", ((u + v) / 2, 2.62, (FZ + z1) / 2), (v - u - 0.02, 0.030, z1 - FZ), m["teakz"], r, 0.004)
                for z in (FZ + 0.05, FZ + 0.78, FZ + 1.45, z1 - 0.05):
                    bx("hs_wr", ((u + v) / 2, 2.598, z), (v - u, 0.036, 0.055), m["teakx"], r, 0.004)
                bx("hs_ws", (u, 2.592, (FZ + z1) / 2), (0.060, 0.046, z1 - FZ), m["teakz"], r, 0.004)
        for x in (-0.55, 0.42):
            bx("hs_dp", (x, 2.60, (FZ + z1) / 2), (0.085, 0.10, z1 - FZ), m["dteakz"], r, 0.008)
        bx("hs_dl", (-0.065, 2.60, FZ + 1.86), (1.10, 0.11, 0.10), m["dteakx"], r, 0.008), bx("hs_ds", (-0.065, 2.60, FZ + 0.06), (1.10, 0.12, 0.12), m["dteakx"], r, 0.008)
        bx("hs_over", (-0.065, 2.62, FZ + 2.02), (1.0, 0.03, 0.26), m["teakx"], r, 0.004)
        bx("hs_back", (0, 5.15, (FZ + z1) / 2), (5.1, 0.03, z1 - FZ), m["teakz"], r, 0.004)
        for x in (-2.52, 2.52):
            bx("hs_side", (x, 3.9, (FZ + z1) / 2), (0.03, 2.55, z1 - FZ), m["teakz"], r, 0.004)
        # porch posts and beam, a rail on the left, low benches
        for x in (-2.45, 2.45):
            bx("hs_pp", (x, 0.12, FZ + 0.95), (0.100, 0.100, 1.90), m["teakz"], r, 0.010)
        bx("hs_pb", (0, 0.12, FZ + 1.94), (5.4, 0.09, 0.12), m["teakx"], r, 0.008)
        bx("hs_lb", (0, 1.02, FZ + 2.05), (5.0, 0.07, 0.09), m["teakx"], r, 0.008)
        for z in (0.36, 0.66):
            bx("hs_rl", (-2.45, 1.35, FZ + z), (0.05, 2.45, 0.05), m["teaky"], r, 0.008), bx("hs_rl", (2.45, 1.35, FZ + z), (0.05, 2.45, 0.05), m["teaky"], r, 0.008)
        # roof: a steep one over the room, a flat one over the porch
        L = [thatch("hs_r1", (-2.95, 3.75, FZ + 4.05), (2.95, 3.75, FZ + 4.05), (3.05, 2.05, FZ + 2.02), (-3.05, 2.05, FZ + 2.02), m, r, 17, 1), thatch("hs_r2", (-2.95, 3.75, FZ + 4.05), (2.95, 3.75, FZ + 4.05), (3.05, 5.55, FZ + 1.95), (-3.05, 5.55, FZ + 1.95), m, r, 17, 2),
             thatch("hs_r3", (-2.95, 2.35, FZ + 2.38), (2.95, 2.35, FZ + 2.38), (3.0, -0.42, FZ + 1.86), (-3.0, -0.42, FZ + 1.86), m, r, 15, 3)]
        self.roof = [o for q in L for o in q]
        for x in (-2.97, 2.97):
            barge("hs_b1", m["dteaky"], r, x, (3.75, FZ + 4.10), (2.00, FZ + 2.02), -1), barge("hs_b2", m["dteaky"], r, x, (3.75, FZ + 4.10), (5.55, FZ + 1.95), 1)
            s = 1 if x > 0 else -1
            E.solid("hs_gable", [(x - s * 0.14, 2.35, FZ + 2.15), (x - s * 0.14, 5.2, FZ + 2.15), (x - s * 0.14, 3.75, FZ + 3.95)], [(0, 1, 2)], m["dteakz"], r, False)
        # stairs down to the landing
        for s in (-1, 1):
            D.tube("hs_st", [V3((1.45 + s * 0.42, 0.02, FZ - 0.04)), V3((1.45 + s * 0.42, -1.62, 0.02))], 0.045, m["dteakz"], r)
        for k in range(8):
            u = (k + 0.6) / 8.4
            bx("hs_tr", (1.45, 0.02 - 1.64 * u, FZ - 0.04 - (FZ - 0.06) * u), (0.92, 0.20, 0.036), m["teakx"], r, 0.006)
        # what stands under a house
        for x, y, s, k in ((-1.75, 3.6, 1.0, 0), (-1.05, 4.3, 0.8, 1), (1.9, 3.9, 0.9, 0)):
            jar_body("hs_jar", m, r, (x, y, 0), s, lid=k == 0)
        for x, y, a in ((-2.0, 2.1, 0.3), (2.1, 2.4, 1.2)):
            basket(m, r, (x, y, 0), a)
        self.li, self.fl, self.hl = oil_lamp(m, "hsl", tuple(self.LAMP), FZ + 2.05 - self.LAMP.z)
        self.in_ = BZ.lamp("hs_in", "POINT", (1.0, 0.58, 0.24), 0.0, 0.10)
        self.in_.location = (-0.9, 3.9, FZ + 1.1)
        show(self.roof, True)

    def set(self, t, cam, e=26.0, inn=30.0, glow=0.42):
        fk = 1 + 0.05 * S(8.3 * t) + 0.035 * S(13.9 * t + 1)
        self.li.data.energy, self.in_.data.energy = e * fk, inn
        self.fl.scale = (1, 1, 1 + 0.12 * S(9.1 * t)) if e > 0 else (0.001,) * 3
        d = (V3(cam) - self.li.location).length
        self.hl(tuple(self.li.location), cam, 0.34 + 0.030 * d, glow * fk if e > 0 else 0.0)


def jar_body(name, m, par, at, s=1.0, lid=True, key="glazej"):
    """A big water jar."""
    e = H.empty(name, par, at)
    e.scale = (s, s, s)
    prof = [(0.0001, 0.0), (0.190, 0.0), (0.215, 0.03), (0.300, 0.20), (0.355, 0.40), (0.350, 0.56), (0.285, 0.71), (0.225, 0.755), (0.232, 0.790), (0.262, 0.800), (0.262, 0.815), (0.225, 0.822), (0.205, 0.790), (0.200, 0.740), (0.0001, 0.70)]
    pr = D.bez([V3((a, b, 0)) for a, b in prof[3:8]], 28)
    lathe(name + "_b", prof[:3] + [(q.x, q.y) for q in pr] + prof[8:], m[key], e, n=110)
    for z, r_ in ((0.60, 0.336), (0.665, 0.312)):
        D.tube(name + "_r", [V3((C(a) * r_, S(a) * r_, z + 0.004 * S(9 * a))) for a in [2 * PI * i / 110 for i in range(111)]], 0.0065, m[key], e)
    if lid:
        lathe(name + "_l", [(0.0001, 0.822), (0.272, 0.824), (0.275, 0.846), (0.262, 0.850), (0.045, 0.852), (0.036, 0.866), (0.050, 0.892), (0.040, 0.906), (0.0001, 0.910)], m["teaky"], e, n=60)
    return e


def basket(m, par, at, a):
    """A fish trap of split bamboo, lying down."""
    P = []
    for k in range(26):
        b = 2 * PI * k / 26
        P.append([(C(b) * r_, y, 0.20 + S(b) * r_) for y, r_ in ((-0.42, 0.17), (-0.2, 0.19), (0.1, 0.17), (0.34, 0.09), (0.46, 0.03))])
    for y, r_ in ((-0.42, 0.172), (-0.2, 0.193), (0.02, 0.178), (0.22, 0.133), (0.38, 0.070)):
        P.append([(C(b) * r_, y, 0.20 + S(b) * r_) for b in [2 * PI * i / 24 for i in range(25)]])
    e = H.empty("bk", par, at)
    e.rotation_euler.z = a
    for i, q in enumerate(P):
        D.tube("bk_w", [V3(p) for p in q], 0.0042, m["straw"], e)
    return e


# ---------------------------------------------------------------- the canal
def water(name="k_water", ripple=0.035):
    """Black water that mirrors. Returns (material, W of the noise, ripple strength socket)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.004, 0.011, 0.013, 1), 0.035
    b.inputs["Specular IOR Level"].default_value, b.inputs["IOR"].default_value = 1.0, 1.85
    tc, mp, n1, bp = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeBump"))
    mp.inputs["Scale"].default_value = (0.55, 1.9, 1)
    n1.noise_dimensions = "4D"
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 1.7, 3
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = ripple, 0.05
    nt.links.new(tc.outputs["Object"], mp.inputs[0]), nt.links.new(mp.outputs[0], n1.inputs["Vector"]), nt.links.new(n1.outputs["Fac"], bp.inputs["Height"]), nt.links.new(bp.outputs[0], b.inputs["Normal"])
    BI.air(m, 0.016, 0.85)
    return m, n1.inputs["W"], bp.inputs["Strength"]


def bank(x, y):
    """Height of the ground: home side, canal, temple side."""
    a = 0.12 * V.nz(x, y, 0.35, 11)
    h = 0.045 * V.nz(x, y, 1.4, 12) + 0.012 * V.nz(x, y, 9.0, 13)
    k = np.clip((y + a * 3 + 2.55) / 1.35, 0, 1)
    q = np.clip((-13.7 + a * 3 - y) / 1.3, 0, 1)
    s = lambda t: t * t * (3 - 2 * t)    # noqa: E731
    return -1.15 + 1.15 * np.maximum(s(k), s(q)) + h * np.maximum(k, q)


def ground_z(x, y):
    return float(bank(np.array([float(x)]), np.array([float(y)]))[0])


class Canal:
    """Banks, water, reeds, palms, neighbours, sky. set(t, ripple, stars, mist colour and strength)."""

    def __init__(self, m, rng):
        gx = lambda u: 60 * (2 * u - 1) * (0.25 + 0.75 * (2 * u - 1) ** 2)    # noqa: E731
        V.grid("gr_a", 420, 210, lambda u, v: (gx(u), -4.6 + 22 * v ** 1.5, bank(gx(u), -4.6 + 22 * v ** 1.5)), m["dirt"])
        V.grid("gr_b", 420, 210, lambda u, v: (gx(u), -12.9 - 26 * v ** 1.5, bank(gx(u), -12.9 - 26 * v ** 1.5)), m["dirt"])
        wm, self.W, self.rip = water()
        V.grid("water", 2, 2, lambda u, v: (-90 + 180 * u, -15.6 + 13.9 * v, WZ + 0 * u), wm)
        # reeds along the edges, left open where people walk
        me = [D.tuft(rng, m["reed"], 46, 0.85, 0.42), D.tuft(rng, m["reed"], 34, 0.55, 0.55)]
        for k, q in enumerate(me):
            L = []
            for _ in range(330 if k else 230):
                x = rng.uniform(-34, 34)
                if rng.random() < 0.55:
                    y = rng.gauss(-3.05, 0.28)
                    if -3.4 < x < 3.6:
                        continue
                else:
                    y = rng.gauss(-13.25, 0.3)
                    if -1.6 < x < 1.9:
                        continue
                L.append((x, y, min(0.0, ground_z(x, y)) - 0.05, rng.uniform(0.7, 1.25), rng.uniform(0, 6)))
            W.scatter(f"reed{k}", q, L)
        # palms and bananas, dark
        pm = [B.palm_mesh(rng, (m["palmt"], m["palml"]), h, l_) for h, l_ in ((8.4, 1.2), (7.0, -1.4), (9.6, 0.6))]
        for i, (x, y, k, s, a) in enumerate(((-5.4, 5.6, 0, 1.0, 0.3), (5.6, 6.8, 1, 1.0, 2.0), (3.6, 8.6, 2, 1.0, 4.0), (-9.6, 7.4, 2, 0.9, 1.0), (10.6, 4.6, 0, 0.95, 5.0), (-14.5, 6.0, 1, 1.0, 0.0), (16.0, 7.0, 2, 1.05, 2.2),
                                          (-6.2, -21.5, 1, 1.0, 1.0), (7.4, -23.0, 0, 1.05, 3.1), (-11.0, -17.5, 2, 0.9, 5.2), (13.5, -18.0, 0, 1.0, 0.6), (4.8, -28.0, 2, 1.05, 2.8), (-3.8, -29.5, 0, 1.1, 4.4), (-19.0, -19.0, 1, 1.0, 2.0))):
            D.put(pm[k], x, y, ground_z(x, y) - 0.1, s, a)
        bn = [B.banana_mesh(rng, (m["palmt"], m["palml"]), h) for h in (2.6, 3.2)]
        for i, (x, y, a) in enumerate(((-4.3, 3.6, 0.0), (-4.9, 2.4, 1.6), (4.4, 4.4, 2.4), (5.2, 3.2, 0.7), (-7.0, 5.0, 3.0), (7.6, 5.6, 5.0), (-4.6, -17.0, 1.0), (5.6, -17.6, 2.0), (6.4, -19.0, 4.0))):
            D.put(bn[i % 2], x, y, ground_z(x, y) - 0.05, 1.0, a)
        # a dark wall of trees far off on both sides
        for s, y0 in ((1, 19.0), (-1, -40.0)):
            for q in range(3):
                yy = y0 + s * q * 6
                V.grid("trees", 700, 2, lambda u, v, yy=yy, q=q, s=s: (-95 + 190 * u, yy + 0 * u, v * (3.6 + q * 1.7 + 1.5 * V.nz(u * 26 + q * 7 + s, 0 * u, 1.0, 21) + 0.8 * V.nz(u * 95, 0 * u + q, 1.0, 22) + 0.35 * V.nz(u * 420, 0 * u + q, 1.0, 23)) - 0.3), m["far"])
        self.mist = TI.Mist(rng, [(x, y, w, h, k) for x, y, w, h, k in ((-14, -8.0, 9, 1.0, 0.5), (12, -7.0, 9, 0.9, 0.5), (2, -11.5, 9, 0.9, 0.42), (-6, -13.4, 8, 1.1, 0.5), (22, -9.0, 10, 1.3, 0.6), (-26, -9.0, 10, 1.4, 0.6), (9, -14.5, 8, 1.1, 0.5))])
        self.stars = CN.stars(7, 420)
        self.moon = CN.Moon(m)
        self.moon.set((0, 0, 0), None)

    def set(self, t, cam, col=(0.10, 0.17, 0.20), k=0.5, rip=0.035, stars=True):
        self.W.default_value, self.rip.default_value = 0.16 * t, rip
        self.mist.set(t, cam, col, k)
        self.stars.location = V3(cam) if stars else (0, 0, -9000)


class Hut:
    """A neighbour's house on the bank: one window with two shutters. set(shut 0..1, light, who)."""

    def __init__(self, m, x, y, seed, k=0):
        r = random.Random(seed)
        e = self.e = H.empty("hu", None, (x, y, 0))
        w, h, z0 = r.uniform(2.9, 3.5), 2.0, r.uniform(1.25, 1.65)
        self.z = z0
        for a in (-1, 1):
            for b in (0.15, 2.6):
                lathe("hu_p", [(0.09, -0.6), (0.08, z0)], m["dteakz"], e, (a * w * 0.42, b, 0), n=16)
        bx("hu_f", (0, 1.4, z0), (w + 0.5, 3.3, 0.10), m["dteakx"], e, 0.01)
        x0, x1, a0, a1 = -0.46, 0.46, 0.55, 1.42                # the window
        for (cx, cz, sx, sz) in (((-w / 2 + x0) / 2, h / 2, x0 + w / 2, h), ((w / 2 + x1) / 2, h / 2, w / 2 - x1, h), (0, a0 / 2, x1 - x0, a0), (0, (a1 + h) / 2, x1 - x0, h - a1)):
            bx("hu_w", (cx, 0.30, z0 + 0.05 + cz), (sx, 0.05, sz), m["dteakz"], e, 0.0)
        for s in (-1, 1):
            bx("hu_s", (s * w / 2, 1.6, z0 + 0.05 + h / 2), (0.05, 2.6, h), m["dteakz"], e, 0.0)
            bx("hu_fr", (s * 0.49, 0.27, z0 + 0.05 + (a0 + a1) / 2), (0.06, 0.07, a1 - a0 + 0.12), m["dteakz"], e, 0.006)
        for z in (a0 - 0.03, a1 + 0.03):
            bx("hu_fr", (0, 0.27, z0 + 0.05 + z), (1.10, 0.09, 0.06), m["dteakx"], e, 0.006)
        self.room, self.rk = V.emit(f"hu_l{seed}", (1.0, 0.52, 0.18), 1.0)
        Q.plane("hu_lit", -w / 2 + 0.05, w / 2 - 0.05, z0 + 0.1, z0 + h, 1.3, self.room, 2, 2, e, "y") if False else bx("hu_lit", (0, 1.7, z0 + h / 2), (w - 0.1, 0.02, h - 0.05), self.room, e, 0.0)
        self.leaf = []
        for s in (-1, 1):
            q = H.empty("hu_sh", e, (s * 0.46, 0.255, 0))
            bx("hu_sh_", (-s * 0.225, 0, z0 + 0.05 + (a0 + a1) / 2), (0.445, 0.028, a1 - a0 - 0.02), m["teakz"], q, 0.004)
            for z in (a0 + 0.12, a1 - 0.12):
                bx("hu_sh_", (-s * 0.225, -0.022, z0 + 0.05 + z), (0.42, 0.020, 0.06), m["teakx"], q, 0.003)
            self.leaf.append((q, s))
        L = thatch("hu_r1", (-w / 2 - 0.3, 1.6, z0 + 3.5), (w / 2 + 0.3, 1.6, z0 + 3.5), (w / 2 + 0.4, -0.45, z0 + 1.75), (-w / 2 - 0.4, -0.45, z0 + 1.75), m, e, 15, seed, 900)
        L += thatch("hu_r2", (-w / 2 - 0.3, 1.6, z0 + 3.5), (w / 2 + 0.3, 1.6, z0 + 3.5), (w / 2 + 0.4, 3.5, z0 + 1.75), (-w / 2 - 0.4, 3.5, z0 + 1.75), m, e, 15, seed + 1, 200)
        for s in (-1, 1):
            xx = s * (w / 2 + 0.31)
            barge("hu_b1", m["dteaky"], e, xx, (1.6, z0 + 3.55), (-0.45, z0 + 1.76), -1), barge("hu_b2", m["dteaky"], e, xx, (1.6, z0 + 3.55), (3.5, z0 + 1.76), 1)
            E.solid("hu_g", [(s * w / 2, 0.3, z0 + 2.0), (s * w / 2, 2.95, z0 + 2.0), (s * w / 2, 1.6, z0 + 3.4)], [(0, 1, 2)], m["dteakz"], e, False)
        # somebody in the window: head and shoulders against the light
        g = self.g = H.empty("hu_who", e, (0.05, 0.95, z0))
        hd = lathe("hu_who_h", [(0.0001, -0.115), (0.045, -0.105), (0.078, -0.050), (0.088, 0.010), (0.080, 0.065), (0.050, 0.105), (0.0001, 0.118)], m["cut2"], g, (0, 0, 1.18), n=28)
        hd.scale = (0.88, 1, 1)
        lathe("hu_who_b", [(0.040, 1.10), (0.052, 1.02), (0.150, 0.985), (0.195, 0.93), (0.200, 0.70), (0.180, 0.35)], m["cut2"], g, n=36)
        self.li = BZ.lamp(f"hu_li{seed}", "AREA", (1.0, 0.58, 0.24), 0.0, 0.8)
        self.li.matrix_world = tr((x, y + 0.20, z0 + 1.05)) @ rot(PI / 2, 4, "X") @ rot(PI, 4, "Y") @ rot(PI, 4, "X")

    def set(self, shut=0.0, light=1.0, away=0.0):
        for q, s in self.leaf:
            q.rotation_euler.z = -s * 2.05 * (1 - shut)
        self.rk.inputs["Emission Strength"].default_value = 1.7 * light
        self.li.data.energy = 9.0 * light * (1 - shut)
        self.g.location.x = 0.05 + 0.55 * away
        self.g.rotation_euler.z = 1.2 * away


# ---------------------------------------------------------------- the boat, the jar, the bush
class Boat:
    """A narrow wooden boat, 4.6 m. Origin on the water line in the middle, bow to -Y."""
    L = 2.3

    @staticmethod
    def half(u):
        q = np.clip(1 - np.abs(u) ** 2.6, 0, 1)
        return 0.045 + 0.40 * q, -0.17 + 0.30 * np.abs(u) ** 3.2, 0.17 + 0.34 * np.abs(u) ** 2.6      # width, keel, rim

    def __init__(self, m):
        r = self.root = H.empty("bt")
        rows, rim = [], ([], [])
        for j in range(61):
            u = -1 + 2 * j / 60
            w, k, z = self.half(np.array(u))
            w, k, z = float(w), float(k), float(z)
            rows.append([(S(a) * w, u * self.L * (1 + 0.10 * (z - 0.17)), k + (z - k) * (1 - C(a)) ** 1.0 if abs(a) <= PI / 2 else z) for a in np.linspace(-PI / 2, PI / 2, 31)])
            rim[0].append(V3(rows[-1][0])), rim[1].append(V3(rows[-1][-1]))
        o = D.loft("bt_h", rows, m["teaky"], r, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.022
        for q in rim:
            D.tube("bt_r", q, 0.019, m["dteaky"], r)
        for y in (-1.25, 0.05, 1.25):
            w, k, z = (float(q) for q in self.half(np.array(y / self.L)))
            bx("bt_s", (0, y, z - 0.075), (2 * w - 0.03, 0.20, 0.028), m["teakx"], r, 0.006)
        for u in np.linspace(-0.8, 0.8, 9):
            w, k, z = (float(q) for q in self.half(np.array(u)))
            D.tube("bt_rib", [V3((S(a) * (w - 0.016), u * self.L, k + 0.014 + (z - k - 0.02) * (1 - C(a)))) for a in np.linspace(-PI / 2, PI / 2, 24)], 0.012, m["dteakx"], r)
        for s in (-1, 1):
            w, k, z = (float(q) for q in self.half(np.array(s * 1.0)))
            bx("bt_e", (0, s * (self.L * 1.035 + 0.01), (k + z) / 2 + 0.02), (0.10, 0.07, z - k + 0.02), m["dteakz"], r, 0.012)
        bx("bt_fl", (0, 0, -0.085), (0.42, 3.0, 0.016), m["teaky"], r, 0.004)
        self.pad = H.empty("bt_pad", r)                           # a paddle, lying in the boat
        D.tube("bt_pd", [V3((0, -0.6, 0)), V3((0, 0.42, 0.02))], 0.014, m["teaky"], self.pad)
        P = [[(C(a) * w_, y, 0.02 + S(a) * 0.010) for a in [2 * PI * i / 24 for i in range(24)]] for y, w_ in ((0.40, 0.013), (0.48, 0.050), (0.62, 0.078), (0.80, 0.072), (0.92, 0.030))]
        D.loft("bt_pb", P, m["teaky"], self.pad)
        self.pad.matrix_local = tr((0.16, 0.30, 0.10)) @ rot(0.12, 4, "Z")
        # reflections of a thing on the water come from the water itself

    def set(self, M=None):
        self.root.matrix_world = FAR if M is None else M


class Jar:
    """The water jar by the stairs with a plug near the bottom. set(plug 0 in..1 out, flow 0..1, t). It looks to -Y."""

    def __init__(self, m, at=(2.55, -0.85, 0), turn=-0.45):
        self.M = tr(at) @ rot(turn, 4, "Z")
        r = self.root = H.empty("jr")
        r.matrix_world = self.M
        jar_body("jr", m, r, (0, 0, 0), 1.10, True)
        hz, hy = 0.205, -0.338
        D.loft("jr_ring", [[(C(a) * q, hy + dy, hz + S(a) * q) for a in [2 * PI * i / 32 for i in range(32)]] for q, dy in ((0.046, 0.030), (0.044, -0.004), (0.036, -0.012), (0.026, -0.006), (0.024, 0.060))], m["glazej"], r, cap=False)
        K.disc("jr_hole", 0.0265, m["cut2"], r, 0.0, 0.001, 32).matrix_local = tr((0, hy + 0.012, hz)) @ rot(PI / 2, 4, "X")
        self.hole = self.M @ V3((0, hy - 0.010, hz))
        self.plug = H.empty("jr_plug")
        lathe("jr_pl", [(0.0001, -0.050), (0.020, -0.050), (0.0235, 0.0), (0.0300, 0.004), (0.0320, 0.050), (0.026, 0.060), (0.0001, 0.062)], m["plug"], self.plug, n=30)
        gm = bpy.data.materials.new("k_stream")
        gm.use_nodes = True
        b = gm.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Transmission Weight"].default_value, b.inputs["IOR"].default_value = (0.62, 0.74, 0.80, 1), 0.03, 0.94, 1.33
        n, k = 46, 14
        self.n, self.k = n, k
        self.st = E.solid("jr_st", np.zeros((n * k, 3)), [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(n - 1) for i in range(k)], gm)
        self.dr = [lathe("jr_dr", [(0.0001, -0.011), (0.0060, -0.007), (0.0074, 0.000), (0.0050, 0.008), (0.0018, 0.016), (0.0001, 0.020)], gm, None, n=16) for _ in range(9)]
        q, a = np.meshgrid(np.linspace(0.02, 1, 14), 2 * PI * np.arange(96) / 96, indexing="ij")    # the puddle lies on the slope, point by point
        r = q * (1 + 0.07 * np.sin(3 * a + 1) + 0.04 * np.sin(5 * a) + 0.03 * np.sin(8 * a + 2))
        self.pq = np.stack([np.cos(a) * r, np.sin(a) * r * 0.80, 0.004 * (1 - q ** 6)], -1).reshape(-1, 3)
        self.pud = E.solid("jr_pud", self.pq, [(j * 96 + i, j * 96 + (i + 1) % 96, (j + 1) * 96 + (i + 1) % 96, (j + 1) * 96 + i) for j in range(13) for i in range(96)] + [tuple(range(95, -1, -1))], m["wetd"])
        self.set()

    def land(self, q):
        """Where the water meets the ground for a flow q."""
        return self.M @ V3((0, -0.348 - 0.30 * q ** 0.5, 0.0))

    def set(self, plug=0.0, flow=0.0, t=0.0, wet=None, hold=None):
        """hold: matrix of the plug when a hand has it."""
        base = self.M @ tr((0, -0.338, 0.205)) @ rot(PI / 2, 4, "X")
        self.plug.matrix_world = hold if hold is not None else base @ tr((0, 0, 0.004 + 0.12 * plug))
        q = float(np.clip(flow, 0, 1))
        if q > 0.05:
            u = np.linspace(0, 1, self.n)
            y, z = -0.340 - 0.30 * q ** 0.5 * u, 0.200 - 0.200 * u ** 2
            r = 0.0225 * q ** 0.55 * (1 - 0.42 * u) * (1 + 0.10 * np.sin(31 * u - 26 * t) + 0.07 * np.sin(57 * u - 41 * t)) + 0.0006
            x = 0.006 * np.sin(9 * u - 11 * t) * u
            a = 2 * PI * np.arange(self.k) / self.k
            P = np.stack([x[:, None] + r[:, None] * np.cos(a), np.broadcast_to(y[:, None], (self.n, self.k)) + 0.35 * r[:, None] * np.sin(a), z[:, None] + 0.9 * r[:, None] * np.sin(a)], -1).reshape(-1, 3)
            self.st.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
            self.st.data.update()
        self.st.matrix_world = self.M if q > 0.05 else FAR
        for i, o in enumerate(self.dr):                          # the last drops fall one by one
            o.matrix_world = FAR
            if 0 < flow <= 0.30:
                ph = (t * 1.5 + i / 3) % 1.0
                if i < 2:
                    o.matrix_world = self.M @ tr((0.002 * i, -0.350, 0.178 - 0.178 * (ph * 1.4 % 1.0) ** 2))
        w = flow if wet is None else wet
        q_ = self.land(0.8)
        self.pud.matrix_world = Matrix() if w > 0.02 else FAR
        if w > 0.02:
            P = self.pq * np.array([0.40 * w, 0.40 * w, 1.0]) + np.array([q_.x, q_.y, 0.0])
            P[:, 2] += bank(P[:, 0].copy(), P[:, 1].copy()) + 0.009
            self.pud.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
            self.pud.data.update()


def leaf_mesh(m, L=0.20, w=0.036, seed=1):
    """A long leaf with teeth, a rib and a droop; the root at the origin, along +Y, upper side +Z."""
    r = random.Random(seed)
    n, k = 40, 9
    vs, fs = [], []
    dr, tw = r.uniform(0.25, 0.75), r.uniform(-0.35, 0.35)
    for j in range(n):
        u = j / (n - 1)
        hw = w * (S(PI * min(1, u ** 0.80)) ** 0.85) * (1 - 0.10 * u) + 0.0012
        hw *= 1 + (0.13 if j % 3 == 0 else -0.02) * (0.1 < u < 0.97)
        y, z = L * (u - 0.10 * dr * u * u), -L * 0.42 * dr * u ** 2.0
        for i in range(k):
            q = (i / (k - 1)) * 2 - 1
            zz = z + 0.32 * hw * abs(q) ** 1.3 + 0.0016 * S(u * 46 + 3 * q) * abs(q) - 0.0022 * math.exp(-(q / 0.10) ** 2)
            x = q * hw
            vs.append((x * C(tw * u) - (zz - z) * S(tw * u), y, z + (zz - z) * C(tw * u) + x * S(tw * u)))
    for j in range(n - 1):
        for i in range(k - 1):
            a = j * k + i
            fs.append((a, a + 1, a + k + 1, a + k))
    me = bpy.data.meshes.new("k_leaf")
    me.from_pydata(vs, [], fs)
    me.polygons.foreach_set("use_smooth", np.ones(len(fs), bool))
    me.materials.append(m)
    return me


class Bush:
    """The bush with the sticky leaves. Leaves that would stand in the way of `eye` looking to `to` are left out."""

    def __init__(self, m, at, eye=None, to=None, seed=5, stems=46):
        r = random.Random(seed)
        self.at = V3(at)
        ms = [leaf_mesh(m["green"], r.uniform(0.17, 0.24), r.uniform(0.030, 0.042), i) for i in range(6)]
        L = [[] for _ in ms]
        e = V3(eye) if eye else None
        d = (V3(to) - e).normalized() if eye else None
        self.leaves = []
        for s in range(stems):
            a, b = s * 2.399 + r.uniform(-0.3, 0.3), 0.10 + 0.62 * (s / stems) ** 0.7
            h = r.uniform(1.15, 1.62) * (1 - 0.22 * b)
            root = self.at + V3((C(a) * b * 0.55, S(a) * b * 0.55, ground_z(self.at.x, self.at.y) - 0.04))
            tip = root + V3((C(a) * (0.22 + 0.62 * b), S(a) * (0.22 + 0.62 * b), h))
            P = D.bez([root, root.lerp(tip, 0.4) + V3((r.gauss(0, 0.04), r.gauss(0, 0.04), 0.08)), tip], 40)
            if e is None or min((p - e).length for p in P) > 0.30:
                D.tube("bu_s", P, 0.0062, m["stem"], None)
            n = 15
            for k in range(n):
                u = 0.22 + 0.78 * k / (n - 1)
                p = P[min(39, int(u * 40))]
                t = (P[min(40, int(u * 40) + 1)] - p).normalized()
                q = k * 2.4 + s
                ref = t.cross(V3((0.3, 0.2, 1))).normalized()
                o = (ref * C(q) + t.cross(ref) * S(q)).normalized()
                y = (o * 0.86 + t * r.uniform(0.15, 0.75) + V3((0, 0, 0.1))).normalized()
                if e is not None:
                    c = p + y * 0.11
                    v = c - e
                    al = v.dot(d)
                    if v.length < 0.26 or (al > 0 and (v - d * al).length < 0.10 + 0.20 * al and al < 1.6):
                        continue
                z = (V3((0, 0, 1)) - y * y.z).normalized()
                M = tr(p) @ Matrix((y.cross(z), y, z)).transposed().to_4x4() @ rot(r.uniform(-0.5, 0.5), 4, "Y") @ Matrix.Scale(r.uniform(0.7, 1.15) * (1.08 - 0.35 * u ** 6), 4)
                L[r.randrange(6)].append(M)
        for i, (me, Ms) in enumerate(zip(ms, L)):
            for M in Ms:
                o = bpy.data.objects.new("bu_l", me)
                o.matrix_world = M
                bpy.context.scene.collection.objects.link(o)
                self.leaves.append(o)


def lime(m, name="lm"):
    """A lime: a green ball with a nipple at one end and a star at the other."""
    e = H.empty(name)
    o = lathe(name + "_b", [(0.0001, -0.0232), (0.0030, -0.0232), (0.0060, -0.0222), (0.0140, -0.0180), (0.0195, -0.0100), (0.0212, 0.0), (0.0195, 0.0100), (0.0140, 0.0178), (0.0070, 0.0222), (0.0034, 0.0246), (0.0001, 0.0256)], m["lime"], e, n=40)
    lathe(name + "_s", [(0.0001, -0.0246), (0.0022, -0.0244), (0.0026, -0.0232), (0.0001, -0.0230)], m["stem"], e, n=10)
    return e, o


def lime_half(m, par, at, turn, tilt=0.0):
    e = H.empty("lh", par, at)
    e.rotation_euler = (tilt, 0, turn)
    lathe("lh_b", [(0.0001, 0.0), (0.0110, 0.0030), (0.0185, 0.0120), (0.0212, 0.0220), (0.0208, 0.0224)], m["lime"], e, n=40, cap=False)
    lathe("lh_w", [(0.0208, 0.0223), (0.0190, 0.0226)], m["limew"], e, n=40, cap=False)
    lathe("lh_i", [(0.0190, 0.0224), (0.0001, 0.0228)], m["limein"], e, n=40, cap=False)
    for k in range(9):
        a = 2 * PI * k / 9
        D.tube("lh_r", [V3((C(a) * 0.002, S(a) * 0.002, 0.0230)), V3((C(a) * 0.0188, S(a) * 0.0188, 0.0227))], 0.0007, m["limew"], e)
    return e


def bowl(m, par, at, s=1.0, fill=None):
    e = H.empty("bw", par, at)
    e.scale = (s, s, s)
    lathe("bw_b", [(0.0001, 0.004), (0.030, 0.004), (0.032, 0.0), (0.036, 0.001), (0.036, 0.010), (0.058, 0.030), (0.074, 0.058), (0.079, 0.074), (0.077, 0.075), (0.071, 0.058), (0.054, 0.034), (0.030, 0.016), (0.0001, 0.014)], m["bowl"], e, n=60)
    for z, r_ in ((0.066, 0.0772), (0.026, 0.0545)):
        D.tube("bw_l", [V3((C(a) * r_, S(a) * r_, z)) for a in [2 * PI * i / 60 for i in range(61)]], 0.0014, m["blue"], e)
    if fill:
        n = 40
        V_ = [((i / n * 2 - 1) * 0.074, (j / n * 2 - 1) * 0.074) for j in range(n + 1) for i in range(n + 1)]
        q = E.solid("bw_r", [(x, y, 0.062 + 0.034 * (1 - min(1, (x * x + y * y) / 0.0055)) + 0.0035 * noise.noise((x * 160, y * 160, 1))) if x * x + y * y < 0.0053 else (x * 0.97, y * 0.97, 0.05) for x, y in V_],
                    [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n) if all(V_[k][0] ** 2 + V_[k][1] ** 2 < 0.0053 for k in (j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i))], m["rice"], e)
        r, bm = random.Random(3), bmesh.new()
        for _ in range(420):
            a, d = r.uniform(0, 6.283), 0.066 * math.sqrt(r.random())
            x, y = C(a) * d, S(a) * d
            z = 0.0635 + 0.034 * (1 - min(1, d * d / 0.0055))
            bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=1.0, matrix=tr((x, y, z)) @ rot(r.uniform(0, 3), 4, "Z") @ rot(r.uniform(-0.5, 0.5), 4, "Y") @ Matrix.Diagonal((0.0042, 0.0014, 0.0014, 1)))
        D.obj("bw_g", bm, m["rice"], e)
    return e


class Dinner:
    """A round tray on the boards: rice for two, a grilled fish, chilies, limes, a little steam."""

    def __init__(self, m, at):
        r = self.root = H.empty("dn", None, at)
        lathe("dn_t", [(0.0001, 0.055), (0.250, 0.055), (0.285, 0.060), (0.298, 0.080), (0.304, 0.080), (0.292, 0.050), (0.210, 0.040), (0.150, 0.012), (0.160, 0.0), (0.135, 0.0), (0.120, 0.030), (0.0001, 0.034)], m["gold"], r, n=90)
        self.mine = bowl(m, r, (-0.045, -0.165, 0.056), 0.92, True)
        bowl(m, r, (0.100, 0.165, 0.056), 0.92, True)
        lathe("dn_p", [(0.0001, 0.060), (0.080, 0.061), (0.108, 0.072), (0.110, 0.071), (0.082, 0.056), (0.0001, 0.056)], m["bowl"], r, (-0.120, 0.090, 0), n=60)
        rows = []
        for u in np.linspace(0, 1, 40):
            h = 0.026 * S(PI * min(1, u ** 0.7)) ** 0.8 + 0.003 if u < 0.84 else 0.008 + 0.030 * (u - 0.84) / 0.16
            w = 0.014 * S(PI * min(1, u ** 0.6)) + 0.002
            rows.append([(-0.205 + 0.180 * u, 0.090 + 0.012 * S(u * 3) + S(a) * h, 0.076 + C(a) * w) for a in [2 * PI * i / 20 for i in range(20)]])
        D.loft("dn_f", rows, m["fish"], r)
        lathe("dn_e", [(0.0001, 0.004), (0.0035, 0.0025), (0.0042, 0.0)], m["limew"], r, (-0.182, 0.098, 0.0895), n=14)
        for k, (x, y, a) in enumerate(((0.12, -0.03, 0.4), (0.135, -0.055, 1.0), (0.095, -0.06, -0.3))):
            D.tube("dn_c", [V3((x, y, 0.062)), V3((x + C(a) * 0.022, y + S(a) * 0.022, 0.064)), V3((x + C(a + 0.4) * 0.042, y + S(a + 0.4) * 0.042, 0.061))], 0.0042, m["chili"], r)
        lime_half(m, r, (0.030, 0.040, 0.0555), 0.4), lime_half(m, r, (0.060, 0.075, 0.0765), 1.4, 2.6)
        self.steam = E.Puffs("dn_s", 7, 0.9)

    def set(self, t, cam, k=1.0):
        c = self.root.location + V3((-0.045, -0.165, 0.14))
        for i in range(7):
            ph = (t * 0.22 + i / 7) % 1.0
            self.steam.set(i, tuple(c + V3((0.015 * S(4 * ph + i), 0.01 * C(3 * ph + i), 0.24 * ph))), cam, 0.035 + 0.055 * ph, float(0.05 * k * S(PI * ph)), (0.95, 0.82, 0.66), 0.3 * i + t * 0.1)


# ---------------------------------------------------------------- the other side: the temple
class Temple:
    """A white wall with a gate under three small roofs, a yard, and a hut on posts with one narrow board."""

    def __init__(self, m):
        r = self.root = H.empty("tp")
        gy = -15.9
        for a, b in ((-9.5, -1.05), (1.05, 9.5)):
            BZ_ = bx("tp_w", ((a + b) / 2, gy, 0.62), (b - a, 0.30, 1.50), m["wallw"], r, 0.02)
            bx("tp_wc", ((a + b) / 2, gy, 1.40), (b - a, 0.42, 0.10), m["wallw"], r, 0.02)
            E.solid("tp_wt", [(a, gy - 0.26, 1.45), (b, gy - 0.26, 1.45), (b, gy, 1.62), (a, gy, 1.62), (a, gy + 0.26, 1.45), (b, gy + 0.26, 1.45)], [(0, 1, 2, 3), (3, 2, 5, 4)], m["tileo"], r, False)
        for s in (-1, 1):
            bx("tp_g", (s * 1.05, gy, 1.22), (0.42, 0.52, 2.70), m["wallw"], r, 0.02)
            for z in (0.10, 2.28, 2.50):
                bx("tp_gb", (s * 1.05, gy, z), (0.54, 0.64, 0.09), m["wallw"], r, 0.015)
        bx("tp_gl", (0, gy, 2.66), (2.62, 0.56, 0.26), m["wallw"], r, 0.015)
        self.gate_y = gy
        for k, (w, z0, h) in enumerate(((3.40, 2.74, 0.62), (2.55, 3.12, 0.62), (1.75, 3.50, 0.78))):    # roofs over each other, gable to the water
            d = 0.62 - 0.10 * k
            for s in (-1, 1):
                n = 26

                def f(u, v, s=s, w=w, z0=z0, h=h, d=d):
                    q = u
                    x = s * w / 2 * q
                    z = z0 + h * (1 - q) ** 1.45 + 0.05 * q ** 8 + 0.012 * np.abs(np.sin(q * 26))
                    return x, gy - d + 2 * d * v, z
                o = V.grid("tp_r", n * 4, 24, f, m["tileo"])
                o.parent = r
                for yy in (gy - d - 0.01, gy + d + 0.01):
                    pts = [V3((s * w / 2 * q, yy, z0 + h * (1 - q) ** 1.45 + 0.05 * q ** 8 + 0.03)) for q in np.linspace(0, 1, 24)]
                    pts += [pts[-1] + V3((s * 0.05, 0, 0.03)), pts[-1] + V3((s * 0.10, 0, 0.13)), pts[-1] + V3((s * 0.08, 0, 0.22))]
                    D.tube("tp_e", pts, 0.026, m["gilt"], r)
            for yy in (gy - d - 0.01, gy + d + 0.01):
                D.tube("tp_f", [V3((0, yy, z0 + h)), V3((0, yy - 0.02 * (1 if yy < gy else -1), z0 + h + 0.20)), V3((0, yy + 0.06 * (1 if yy < gy else -1), z0 + h + 0.36)), V3((0, yy - 0.03 * (1 if yy < gy else -1), z0 + h + 0.54))], 0.022, m["gilt"], r)
            E.solid("tp_gab", [(-w / 2 * 0.86, gy - d * 0.86, z0 + 0.02)] + [(x * w / 2 * 0.86, gy - d * 0.86, z0 + 0.02 + (h - 0.04) * (1 - abs(x)) ** 1.45) for x in np.linspace(-1, 1, 21)] + [(w / 2 * 0.86, gy - d * 0.86, z0 + 0.02)], [tuple(range(23))], m["wallw"], r, False)
        # the hut
        h = self.hut = H.empty("th")
        self.floor = boards("th_f", -1.75, 1.85, TY - 1.6, TY + 1.6, TZ, 0.17, m["teaky"], h, TGAP, 9)
        for y in (TY - 1.45, TY - 0.72, TY + 0.62, TY + 1.45):
            bx("th_j", (0.05, y, TZ - 0.09), (3.7, 0.08, 0.105), m["teakx"], h, 0.006)
        for x in (-1.6, 1.7):
            for y in (TY - 1.4, TY + 1.4):
                lathe("th_p", [(0.090, -0.2), (0.085, TZ - 0.15)], m["dteakz"], h, (x, y, 0), n=20), bx("th_pp", (x, y, TZ + 0.98), (0.08, 0.08, 1.96), m["teakz"], h, 0.008)
        n = 6
        for i in range(n):                                       # a wall at the back (away from the water)
            u, v = -1.7 + 3.5 * i / n, -1.7 + 3.5 * (i + 1) / n
            bx("th_w", ((u + v) / 2, TY - 1.52, TZ + 0.98), (v - u - 0.02, 0.03, 1.96), m["teakz"], h, 0.004)
        for z in (0.36, 0.72):
            bx("th_ra", (0.05, TY + 1.42, TZ + z), (3.3, 0.045, 0.045), m["teakx"], h, 0.006)
        self.roof = thatch("th_r1", (-2.05, TY, TZ + 3.15), (2.15, TY, TZ + 3.15), (2.2, TY + 2.0, TZ + 1.86), (-2.1, TY + 2.0, TZ + 1.86), m, h, 13, 31, 900) + thatch("th_r2", (-2.05, TY, TZ + 3.15), (2.15, TY, TZ + 3.15), (2.2, TY - 2.0, TZ + 1.86), (-2.1, TY - 2.0, TZ + 1.86), m, h, 13, 32, 300)
        # a mat, a folded blanket, a cup: one man lives here
        self.mat = Q.plane("th_m", -1.35, -0.55, TY - 1.1, TY + 0.85, TZ + 0.008, m["weave"], 2, 2, h, "z") if False else bx("th_m", (-0.95, TY - 0.1, TZ + 0.006), (0.80, 1.95, 0.010), m["weave"], h, 0.002)
        bx("th_bl", (-0.95, TY - 0.88, TZ + 0.055), (0.52, 0.30, 0.09), m["uni"], h, 0.03)
        bowl(m, h, (0.75, TY - 0.55, TZ), 0.95)
        self.li, self.fl, self.hl = oil_lamp(m, "thl", (0.86, TY + 0.18, TZ + 1.18), 0.75)

    def set(self, t, cam, e=0.0, glow=0.36):
        fk = 1 + 0.05 * S(8.9 * t + 2) + 0.035 * S(12.7 * t)
        self.li.data.energy = e * fk
        self.fl.scale = (1, 1, 1 + 0.12 * S(9.7 * t)) if e > 0 else (0.001,) * 3
        d = (V3(cam) - self.li.location).length
        self.hl(tuple(self.li.location), cam, 0.30 + 0.026 * d, glow * fk if e > 0 else 0.0)


# ---------------------------------------------------------------- people
class Ferryman:
    """The old man at the oar: indigo cotton, a wide palm-leaf hat like a lampshade, white stubble."""

    def __init__(self, m):
        base = dict(m, skinm=m["oldskin"], old=m["oldskin"], band=m["mohomd"], boot=m["oldskin"], sole=m["oldskin"], shirtw=m["mohom"], brass=m["dteakz"], nail=m["menail"])
        g = self.g = BL.Gent(base, "fm", 1.06, "mohom", "mohomd", "greyh", 0.0, 41, skirt=False)
        QL.shaved(g)
        h = self.hat = H.empty("fm_hat", g.head, tuple(V3((0, 0.004, 0.066)) + g.hc))
        h.rotation_euler.x = 0.06
        n = 84
        prof = [(0.0001, 0.112), (0.060, 0.112), (0.078, 0.104), (0.084, 0.088), (0.150, 0.052), (0.215, 0.004), (0.250, -0.038), (0.252, -0.043), (0.214, -0.002), (0.148, 0.046), (0.080, 0.080), (0.0001, 0.086)]
        D.loft("fm_h", [[(C(a) * r_ * (1 + 0.006 * S(28 * a)), S(a) * r_ * (1 + 0.006 * S(28 * a)), z) for a in [2 * PI * i / n for i in range(n)]] for r_, z in prof], m["weave"], h)
        for r_, z in ((0.251, -0.040), (0.152, 0.053), (0.085, 0.089)):
            D.tube("fm_hr", [V3((C(a) * r_, S(a) * r_, z)) for a in [2 * PI * i / 60 for i in range(61)]], 0.0036, m["straw"], h)
        self.oar = H.empty("fm_oar")
        D.tube("fm_o1", [V3((0, 0, 1.55)), V3((0, 0, -0.55))], 0.0175, m["teakz"], self.oar)
        D.loft("fm_o2", [[(C(a) * w_, S(a) * 0.012, z) for a in [2 * PI * i / 24 for i in range(24)]] for z, w_ in ((-0.48, 0.016), (-0.60, 0.055), (-0.80, 0.072), (-1.05, 0.064), (-1.12, 0.020))], m["teakz"], self.oar)

    def hide(self):
        self.g.hide()
        self.oar.matrix_world = FAR


def myhand(name, m, s, key="uni"):
    """My hand in the sleeve of an old uniform."""
    h = E.myhand(name, m, m["meskin"], m["menail"], m[key], s, size=0.98)
    return h


class Stuck:
    """Leaves that stick to my sleeve; they lie round the arm. set(hand matrix, which ones are gone)."""

    def __init__(self, m):
        r = random.Random(8)
        self.L = []
        rad = lambda z: 0.0370 + 0.016 * min(1, max(0, (-z - 0.088) / 0.92) * 12) + 0.014 * max(0, (-z - 0.088) / 0.92)    # noqa: E731
        for i, (z0, a0, tw) in enumerate(((-0.165, 1.45, 0.55), (-0.245, 2.15, -0.75), (-0.275, 1.05, 0.25), (-0.365, 1.75, 1.05), (-0.420, 0.95, -0.4))):
            L_, w = r.uniform(0.105, 0.130), r.uniform(0.0165, 0.0200)
            n, k, vs, fs = 40, 9, [], []
            for q in range(n):
                u = q / (n - 1)
                hw = (w * S(PI * min(1, u ** 0.80)) ** 0.85 + 0.0010) * (1 + (0.12 if q % 3 == 0 else -0.02) * (0.1 < u < 0.97))
                for h in range(k):
                    e = h / (k - 1) * 2 - 1
                    px, py = e * hw, (u - 0.5) * L_
                    dx, dz = px * C(tw) - py * S(tw), px * S(tw) + py * C(tw)
                    z = z0 + dz
                    r_ = rad(z) + 0.0042 + 0.0045 * e * e * S(PI * u) - 0.0016 * math.exp(-(e / 0.12) ** 2) + 0.016 * max(0, u - 0.62) ** 2 / 0.14
                    a = a0 + dx / rad(z)
                    vs.append((C(a) * r_, S(a) * r_ * 0.92, z))
            for q in range(n - 1):
                for h in range(k - 1):
                    a = q * k + h
                    fs.append((a, a + 1, a + k + 1, a + k))
            me = bpy.data.meshes.new("k_stk")
            me.from_pydata(vs, [], fs)
            me.polygons.foreach_set("use_smooth", np.ones(len(fs), bool))
            me.materials.append(m["green"])
            o = bpy.data.objects.new("stk", me)
            bpy.context.scene.collection.objects.link(o)
            self.L.append(o)

    def set(self, M=None, gone=()):
        for i, o in enumerate(self.L):
            o.matrix_world = FAR if M is None or i in gone else M


# ---------------------------------------------------------------- helpers for the long arm
def blend(a, b, k):
    """Between two hand matrices."""
    qa, qb = a.to_quaternion(), b.to_quaternion()
    return tr(a.translation.lerp(b.translation, k)) @ qa.slerp(qb, k).to_matrix().to_4x4()


def keyed(t, *keys):
    """keys: (time, matrix); eased between them."""
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            return blend(p, q, ease(t, a, b))
    return keys[-1][1]


def grown(pts, L, palm, step=0.16):
    """The first L metres of a path: (points, hand) for Nak.pose. palm: which way the palm looks."""
    q = np.array([tuple(p) for p in D.bez([V3(p) for p in pts], (len(pts) - 1) * 14)])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    L = min(max(L, 0.35), d[-1] - 0.01)
    at = lambda s: V3([float(np.interp(s, d, q[:, k])) for k in range(3)])    # noqa: E731
    n = max(2, int((L - 0.12) / step))
    w = at(L)
    F = (at(min(d[-1], L + 0.02)) - at(L - 0.14)).normalized()
    return [at((L - 0.12) * (i + 1) / n) for i in range(n)], B.grip(w, F, V3(palm))


def length(pts):
    q = np.array([tuple(p) for p in D.bez([V3(p) for p in pts], (len(pts) - 1) * 14)])
    return float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())

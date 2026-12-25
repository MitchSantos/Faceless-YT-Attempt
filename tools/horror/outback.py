"""The outback of Queensland at night: a red dirt road, spinifex, ghost gums and termite mounds under a sky full of stars, an old ute with a nodding dog and a
clock on the dash, a fuel stop at sunset, and a light over the horizon that has no car under it.
The ute stands on the ground between its axles and looks along +Y; the driver sits on the right (+X), as in Australia; everything drives by moving the land."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import bengal as B
import birch as BI
import breizh as BZ
import car as K
import detail as D
import eier as X
import eire as E
import hag as H
import hunan as HU
import nightcar as N
import qilou as QI
import station as Q
import timber as TI
import village as V
import wheat as W
from barbe import fam, show

C, S, PI = math.cos, math.sin, math.pi
FAR, V3 = B.FAR, Vector
tr, rot = Matrix.Translation, Matrix.Rotation
FONT = D.__file__.replace("tools/horror/detail.py", "assets/fonts/Inter-Black.otf")
DASH = 1.140                               # the top of the dashboard
DOG, CLK = V3((-0.165, 0.735, DASH)), V3((0.035, 0.725, DASH + 0.013))
EYE = V3((-0.40, -0.10, 1.475))            # me, on the left seat
SEAT = 0.735


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- materials
def mats():
    m = dict(N.mats())
    g = Q.gloss
    red = (0.330, 0.112, 0.050)
    m.update(
        earth=D.mat("o_earth", (0.400, 0.150, 0.070), 0.95, (0.265, 0.092, 0.044), 0.9, 0.5), track=D.mat("o_track", (0.500, 0.215, 0.110), 0.95, (0.385, 0.150, 0.074), 1.6, 0.4),
        spin=D.mat("o_spin", (0.470, 0.430, 0.230), 0.8, (0.300, 0.290, 0.150), 5, 0.2), spin2=D.mat("o_spin2", (0.330, 0.340, 0.190), 0.8, (0.215, 0.235, 0.125), 5, 0.2),
        gum=D.mat("o_gum", (0.700, 0.660, 0.590), 0.75, (0.480, 0.430, 0.370), 3.0, 0.3), gleaf=D.mat("o_gleaf", (0.170, 0.215, 0.120), 0.7, (0.110, 0.150, 0.085), 6, 0.2),
        mulga=D.mat("o_mulga", (0.120, 0.085, 0.060), 0.9, (0.070, 0.050, 0.038), 6, 0.6), mleaf=D.mat("o_mleaf", (0.200, 0.215, 0.150), 0.75, (0.130, 0.145, 0.100), 6, 0.2),
        mound=D.mat("o_mound", (0.420, 0.165, 0.080), 0.95, (0.290, 0.105, 0.052), 5, 1.0), mesa=D.mat("o_mesa", (0.300, 0.120, 0.070), 0.95, (0.200, 0.080, 0.050), 0.03, 0.0),
        body=g(D.mat("o_body", (0.560, 0.500, 0.375), 0.42, (0.470, 0.390, 0.270), 2.2, 0.06, (0.42, 1.02, red)), 0.42, 0.35), bodyin=D.mat("o_bodyin", (0.360, 0.330, 0.270), 0.7, (0.290, 0.255, 0.200), 8, 0.1),
        rimw=D.mat("o_rimw", (0.440, 0.360, 0.270), 0.6, (0.300, 0.165, 0.100), 6, 0.1), dent=D.mat("o_scr", (0.100, 0.070, 0.055), 0.8, (0.170, 0.110, 0.075), 60, 0.2), bar=K._metal(D.mat("o_bar", (0.42, 0.40, 0.37), 0.35, (0.30, 0.25, 0.20), 7, 0.05), 0.9),
        dashm=D.mat("o_dashm", (0.052, 0.047, 0.044), 0.75, (0.100, 0.062, 0.044), 9, 0.10), vinyl=g(D.mat("o_vinyl", (0.205, 0.125, 0.080), 0.55, (0.145, 0.085, 0.055), 5, 0.12), 0.5, 0.3), stitch=D.mat("o_stitch", (0.42, 0.33, 0.22), 0.8),
        liningo=D.mat("o_lin", (0.240, 0.215, 0.185), 0.95, (0.180, 0.155, 0.130), 12, 0.08), deck=D.mat("o_deck", (0.200, 0.115, 0.080), 0.85, (0.110, 0.075, 0.060), 7, 0.3), canvas=D.mat("o_canvas", (0.250, 0.255, 0.180), 0.95, (0.170, 0.170, 0.120), 14, 0.3),
        strap=D.mat("o_strap", (0.140, 0.080, 0.045), 0.7), jerry=g(D.mat("o_jerry", (0.330, 0.050, 0.035), 0.5, (0.230, 0.060, 0.038), 6, 0.1), 0.5, 0.3),
        jack=D.mat("o_jack", (0.640, 0.400, 0.070), 0.90, (0.520, 0.310, 0.052), 26, 0.35), rib=D.mat("o_rib", (0.150, 0.110, 0.085), 0.92, (0.100, 0.075, 0.060), 60, 0.4), star=D.mat("o_star", (0.72, 0.70, 0.62), 0.85, (0.62, 0.60, 0.52), 40, 0.2),
        kid=D.mat("o_kid", (0.560, 0.350, 0.240), 0.55, (0.470, 0.275, 0.185), 40, 0.10), kidnail=D.mat("o_kidnail", (0.640, 0.440, 0.350), 0.35),
        dogw=g(D.mat("o_dogw", (0.720, 0.660, 0.550), 0.45, (0.640, 0.560, 0.440), 30, 0.03), 0.4, 0.5), dogb=g(D.mat("o_dogb", (0.250, 0.105, 0.045), 0.45, (0.190, 0.078, 0.034), 30, 0.03), 0.4, 0.5), dogk=g(D.mat("o_dogk", (0.010, 0.008, 0.008), 0.15), 0.12, 1.0),
        plaidd=TI.plaid("o_plaidd", (0.095, 0.130, 0.170), (0.300, 0.265, 0.210), 0.080), shirts=D.mat("o_shirts", (0.420, 0.360, 0.255), 0.92, (0.340, 0.285, 0.200), 22, 0.2), hatb=D.mat("o_hatb", (0.215, 0.135, 0.075), 0.85, (0.150, 0.090, 0.050), 12, 0.2),
        grizz=D.mat("o_grizz", (0.440, 0.420, 0.390), 0.7, (0.330, 0.310, 0.285), 30), tinw=D.mat("o_tinw", (0.430, 0.400, 0.350), 0.6, (0.330, 0.200, 0.130), 1.6, 0.2), pumpo=g(D.mat("o_pumpo", (0.480, 0.110, 0.060), 0.45, (0.360, 0.120, 0.070), 3.0, 0.1), 0.45, 0.4),
        pumpw=D.mat("o_pumpw", (0.640, 0.600, 0.510), 0.5, (0.520, 0.420, 0.320), 3.0, 0.1), wood=D.mat("o_wood", (0.260, 0.180, 0.120), 0.9, (0.170, 0.115, 0.078), 5, 0.4))
    for k, c in dict(headl=(1.0, 0.92, 0.76), taill=(1.0, 0.045, 0.020), digit=(1.0, 0.36, 0.045), dialg=(0.62, 1.0, 0.55), core=(1.0, 0.94, 0.80), bulb=(1.0, 0.72, 0.40)).items():
        m[k], m[k + "k"] = V.emit("o_" + k, c, 1.0)
    m["pane"], m["panek"] = Q.pane("o_pane", 0.05)
    m["glassd"] = dusty()
    for k in ("earth", "track", "spin", "spin2", "gum", "gleaf", "mulga", "mleaf", "mound", "tinw", "wood"):
        BI.air(m[k], 0.0055)
    BI.air(m["mesa"], 0.0022, 0.96)
    for k in ("spin", "spin2", "gleaf", "mleaf"):
        W._translucent(m[k], 0.25)
    return m


def dusty():
    """Red dust on a windscreen: thick at the edges, thin where the wipers go."""
    m = bpy.data.materials.new("o_dusty")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N_, ln = (lambda q: nt.nodes.new(q)), nt.links.new
    at, no, mu, tr_, df, mx, ou = (N_(q) for q in ("ShaderNodeAttribute", "ShaderNodeTexNoise", "ShaderNodeMath", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfDiffuse", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    at.attribute_name, no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, mu.operation = "thin", 9.0, 6, "MULTIPLY"
    df.inputs["Color"].default_value = (0.42, 0.20, 0.12, 1)
    ln(at.outputs["Fac"], mu.inputs[0]), ln(no.outputs["Fac"], mu.inputs[1]), ln(mu.outputs[0], mx.inputs["Fac"]), ln(tr_.outputs[0], mx.inputs[1]), ln(df.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
    return m


# ---------------------------------------------------------------- small makers
def prism(name, poly, x0, x1, m, par=None, bevel=0.010):
    """A flat shape seen from the side (y, z), as thick as from x0 to x1."""
    bm = bmesh.new()
    a, b = [bm.verts.new((x0, y, z)) for y, z in poly], [bm.verts.new((x1, y, z)) for y, z in poly]
    bm.faces.new(a), bm.faces.new(b[::-1])
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        bm.faces.new((a[j], a[i], b[i], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = D.obj(name, bm, m, par, shade=False)
    if bevel:
        q = o.modifiers.new("b", "BEVEL")
        q.width, q.segments, q.limit_method, q.angle_limit = bevel, 2, "ANGLE", 0.6
    return o


def ell(name, c, r, m, par, n=22, turn=None):
    """An egg shape round c with half axes r."""
    o = D.loft(name, [[(S(a) * C(b) * r[0], S(a) * S(b) * r[1], C(a) * r[2]) for b in [2 * PI * i / n for i in range(n)]] for a in [0.02 + (PI - 0.04) * j / (n - 4) for j in range(n - 3)]], m, par)
    o.matrix_local = tr(c) @ (turn or Matrix())
    return o


def arc(y, z, r, a0, a1, n=22):
    return [(y + r * C(a0 + (a1 - a0) * i / n), z + r * S(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def tube(name, pts, r, m, par):
    return D.tube(name, [V3(p) for p in pts], r, m, par)


SEG = {"6": "acdefg", "5": "acdfg", "2": "abdeg"}


def digits(m, par, s=0.034, y=0.0):
    """6:52 in glowing bars. One mesh, middle at the origin, seen from -Y."""
    bm = bmesh.new()
    w, h, t = s * 0.52, s, s * 0.105

    def bar(x0, z0, x1, z1):
        sl = 0.10
        q = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        bm.faces.new([bm.verts.new((x + sl * z, y, z)) for x, z in q])
    for ch, x in (("6", -1.42 * w), ("5", 0.42 * w), ("2", 1.92 * w)):
        g = t * 0.25
        k = dict(a=(-w / 2 + t, h / 2 - t, w / 2 - t, h / 2), d=(-w / 2 + t, -h / 2, w / 2 - t, -h / 2 + t), g=(-w / 2 + t, -t / 2, w / 2 - t, t / 2), f=(-w / 2, g, -w / 2 + t, h / 2 - g), b=(w / 2 - t, g, w / 2, h / 2 - g),
                 e=(-w / 2, -h / 2 + g, -w / 2 + t, -g), c=(w / 2 - t, -h / 2 + g, w / 2, -g))
        for q in SEG[ch]:
            a, b_, c, d = k[q]
            bar(x + a, b_, x + c, d)
    for z in (-0.20 * h, 0.20 * h):
        bar(-0.62 * w, z - t * 0.6, -0.62 * w + t * 1.2, z + t * 0.6)
    return D.obj("o_digits", bm, m, par, shade=False)


class Dog:
    """The dog on the dashboard. Its head hangs loose and nods."""

    def __init__(self, m, par):
        e = self.root = H.empty("o_dog", par, DOG)
        e.scale = (1.22,) * 3
        w, b, k = m["dogw"], m["dogb"], m["dogk"]
        N.pillow("o_dstand", [((0, 0.010, 0.0), 0.034, 0.050, "z"), ((0, 0.010, 0.006), 0.034, 0.050, "z"), ((0, 0.010, 0.009), 0.030, 0.046, "z")], k, e, 32, 0.8)
        ell("o_dbody", (0, 0.012, 0.047), (0.021, 0.038, 0.020), w, e), ell("o_dpatch", (0.004, 0.022, 0.0525), (0.0195, 0.021, 0.0165), b, e)
        ell("o_dchest", (0, -0.018, 0.053), (0.0175, 0.017, 0.022), w, e)
        for x in (-0.012, 0.012):
            for y in (-0.020, 0.040):
                tube("o_dleg", [(x, y, 0.044), (x * 1.05, y - 0.002, 0.024), (x * 1.08, y - 0.003, 0.010)], 0.0072, w, e), ell("o_dpaw", (x * 1.08, y - 0.007, 0.012), (0.0078, 0.0110, 0.0056), w, e, 14)
        tube("o_dtail", [(0, 0.046, 0.056), (0, 0.060, 0.066), (0, 0.064, 0.082)], 0.0050, b, e)
        n = tube("o_dneck", [(0, -0.020, 0.058), (0, -0.030, 0.082)], 0.0100, k, e)
        n.name = "o_dneck"
        h = self.head = H.empty("o_dhead", e, (0, -0.028, 0.088))
        ell("o_dskull", (0, -0.006, 0.010), (0.0215, 0.0235, 0.0195), b, h), ell("o_dblaze", (0, -0.0140, 0.0130), (0.0085, 0.0175, 0.0175), w, h)
        ell("o_dsnout", (0, -0.030, 0.002), (0.0125, 0.0165, 0.0100), w, h), ell("o_dnose", (0, -0.0455, 0.0060), (0.0050, 0.0040, 0.0038), k, h, 12)
        tube("o_dmouth", [(-0.0085, -0.0375, -0.0030), (0, -0.0455, -0.0008), (0.0085, -0.0375, -0.0030)], 0.0008, k, h)
        for s in (-1, 1):
            ell("o_deye", (s * 0.0100, -0.0265, 0.0145), (0.0036, 0.0030, 0.0046), k, h, 12)
            ell("o_dear", (s * 0.0215, 0.000, 0.004), (0.0050, 0.0110, 0.0190), b, h, 16, rot(s * 0.22, 4, "Y"))

    def nod(self, a=0.0, side=0.0, tilt=0.0):
        self.head.rotation_euler = (a, tilt, side)


# ---------------------------------------------------------------- the ute
def _wheel(m, par, at, s, r=0.40, w=0.23):
    """An off-road tyre with blocks on a plain steel wheel. s: which side is outside."""
    e = H.empty("o_whl", par, at)
    n = 72
    rows = []
    for x, q, b in ((-w / 2, r * 0.62, 0), (-w / 2 - 0.006, r * 0.80, 0), (-w / 2, r * 0.93, 0.3), (-w / 2 + 0.022, r * 0.985, 1), (-0.03, r, 1), (-0.028, r * 0.965, 0), (0.028, r * 0.965, 0), (0.03, r, 1), (w / 2 - 0.022, r * 0.985, 1), (w / 2, r * 0.93, 0.3), (w / 2 + 0.006, r * 0.80, 0), (w / 2, r * 0.62, 0)):
        rows.append([(x, C(a) * (q - 0.014 * b * (i % 4 == 0)), S(a) * (q - 0.014 * b * (i % 4 == 0))) for i, a in enumerate([2 * PI * i / n for i in range(n)])])
    D.loft("o_tyre", rows, m["rubber"], e)
    pr = ((w / 2 + 0.002, 0.255), (w / 2 + 0.004, 0.245), (w / 2 - 0.012, 0.232), (w / 2 - 0.050, 0.222), (w / 2 - 0.058, 0.170), (w / 2 - 0.040, 0.120), (w / 2 - 0.036, 0.075), (w / 2 + 0.004, 0.070), (w / 2 + 0.012, 0.055), (w / 2 + 0.012, 0.010))
    D.loft("o_rimd", [[(s * x, C(a) * q, S(a) * q) for a in [2 * PI * i / 48 for i in range(48)]] for x, q in pr], m["rimw"], e, cap=False)
    for k in range(8):                                          # slots, and nuts
        a = 2 * PI * k / 8
        ell("o_slot", (s * (w / 2 - 0.052), C(a) * 0.168, S(a) * 0.168), (0.004, 0.026, 0.017), m["black"], e, 14, rot(a, 4, "X"))
        if k < 6:
            a = 2 * PI * k / 6
            ell("o_nut", (s * (w / 2 - 0.030), C(a) * 0.092, S(a) * 0.092), (0.010, 0.009, 0.009), m["bar"], e, 10)
    return e


class Ute:
    HL = [V3((x, 2.085, 0.905)) for x in (-0.575, 0.575)]
    MIRL = V3((-1.075, 0.700, 1.225))      # the mirror on my door

    def __init__(self, m, sc):
        self.m, r = m, H.empty("o_ute")
        self.root, self.rolls = r, []
        p, bk, bar = m["body"], m["black"], m["bar"]

        def bx(n, c, s, mt, q=r, bv=0.012, rt=(0, 0, 0)):
            o = N.bx(n, c, s, mt, q, bv, rt)
            if mt is p:                                         # the dust on the paint goes by the height above the road
                bpy.context.view_layer.update()
                o.data.transform(o.matrix_local), setattr(o, "matrix_local", Matrix())
            return o
        # ---- nose
        D.loft("o_hood", [N.ring(y, w, h, z, 56, 0.30) for y, w, h, z in ((0.88, 0.730, 0.24, 0.900), (1.30, 0.728, 0.24, 0.895), (1.80, 0.720, 0.235, 0.882), (2.02, 0.712, 0.225, 0.872), (2.075, 0.690, 0.20, 0.865))], p, r)
        for x in (-0.34, 0.34):                                 # two long ribs on the bonnet
            tube("o_rib", [(x, 0.95, 1.139), (x, 1.4, 1.134), (x, 1.95, 1.106)], 0.014, p, r)
        for s in (-1, 1):
            wing = [(0.90, 0.56), (0.90, 1.105), (1.30, 1.098), (1.95, 1.068), (2.055, 1.040), (2.075, 1.00), (2.075, 0.60), (1.93, 0.60)] + arc(1.47, 0.44, 0.455, 0.36, PI - 0.36) + [(1.03, 0.60), (1.00, 0.56)]
            prism("o_wing", wing, s * 0.700, s * 0.885, p, r, 0.020)
            D.loft("o_archl", [[(s * x, y, z) for y, z in arc(1.47, 0.44, q, 0.30, PI - 0.30, 30)] for x, q in ((0.875, 0.450), (0.925, 0.462), (0.930, 0.478), (0.880, 0.488))], bk, r, cap=False, closed=False)
            bx("o_ind", (s * 0.800, 2.082, 1.000), (0.110, 0.020, 0.050), m["amber"], r, 0.006)
            for y in (1.47, -1.50):
                self.rolls.append(_wheel(m, r, (s * 0.790, y, 0.40), s))
        bx("o_nose", (0, 2.080, 0.845), (1.40, 0.030, 0.36), p), bx("o_grille", (0, 2.092, 0.850), (0.80, 0.030, 0.25), bk, r, 0.01)
        for k in range(5):
            bx("o_gbar", (0, 2.108, 0.755 + 0.047 * k), (0.78, 0.012, 0.013), p, r, 0.003)
        for q in self.HL:
            b_ = D.loft("o_bez", [[(C(a) * w, S(a) * w, z) for a in [2 * PI * i / 40 for i in range(40)]] for z, w in ((-0.02, 0.128), (0.018, 0.128), (0.026, 0.120), (0.026, 0.104), (0.006, 0.100))], bar, r, cap=False)
            b_.matrix_local = tr(q) @ rot(-PI / 2, 4, "X")
            N.lens("o_hl", 0.101, m["headl"], r, q + V3((0, 0.010, 0)))
        for x in (-0.30, 0.30):                                 # the bull bar
            tube("o_bull", [(x, 2.10, 0.50), (x, 2.27, 0.52), (x, 2.29, 0.80), (x, 2.25, 1.14)], 0.030, bar, r)
        tube("o_bull", [(-0.30, 2.25, 1.14), (0, 2.255, 1.15), (0.30, 2.25, 1.14)], 0.030, bar, r)
        tube("o_bull", [(-0.93, 2.02, 0.60), (-0.86, 2.20, 0.60), (-0.45, 2.285, 0.62), (0, 2.30, 0.62), (0.45, 2.285, 0.62), (0.86, 2.20, 0.60), (0.93, 2.02, 0.60)], 0.036, bar, r)
        tube("o_bull", [(-0.90, 2.06, 0.62), (-0.885, 2.14, 1.00), (-0.80, 2.19, 1.10), (-0.30, 2.255, 1.13)], 0.022, bar, r), tube("o_bull", [(0.90, 2.06, 0.62), (0.885, 2.14, 1.00), (0.80, 2.19, 1.10), (0.30, 2.255, 1.13)], 0.022, bar, r)
        tube("o_ant", [(0.30, 2.27, 1.14), (0.305, 2.24, 1.9), (0.31, 2.12, 2.75)], 0.0045, bk, r)
        bx("o_plate", (0, 2.325, 0.62), (0.36, 0.010, 0.12), m["cream"], r, 0.004)
        # ---- underneath
        bx("o_chas", (0, -0.1, 0.50), (0.90, 4.2, 0.16), bk), bx("o_axl", (0, 1.47, 0.42), (1.36, 0.12, 0.12), bk), bx("o_axl", (0, -1.50, 0.42), (1.36, 0.12, 0.12), bk)
        # ---- the cab
        for s in (-1, 1):
            bx("o_sill", (s * 0.800, 0.20, 0.520), (0.16, 1.46, 0.10), p), prism("o_corner", [(-0.52, 0.52), (-0.52, 1.75), (-0.36, 1.75), (-0.345, 1.13), (-0.345, 0.52)], s * 0.690, s * 0.862, p, r, 0.016)
            tube("o_apil", [(s * 0.800, 0.90, 1.110), (s * 0.768, 0.735, 1.42), (s * 0.728, 0.560, 1.735)], 0.032, p, r)
            tube("o_gut", [(s * 0.742, 0.565, 1.752), (s * 0.748, 0.1, 1.765), (s * 0.742, -0.53, 1.758)], 0.020, p, r)
            tube("o_step", [(s * 0.90, 0.86, 0.40), (s * 0.93, 0.70, 0.38), (s * 0.93, -0.20, 0.38), (s * 0.90, -0.36, 0.40)], 0.026, bar, r)
            tube("o_mstem", [(s * 0.840, 0.800, 1.135), (s * 0.965, 0.742, 1.215), (s * 1.010, 0.722, 1.225)], 0.010, bk, r)
        bx("o_cowl", (0, 0.905, 1.085), (1.56, 0.085, 0.080), p), bx("o_vent", (0, 0.925, 1.128), (1.10, 0.035, 0.012), bk, r, 0.004)
        for x in (-0.36, 0.30):                                 # wipers, asleep
            tube("o_wip", [(x, 0.935, 1.140), (x + 0.20, 0.922, 1.165), (x + 0.42, 0.912, 1.176)], 0.0055, bk, r)
        roof = lambda u, v: ((u * 2 - 1) * 0.752, 0.585 - 1.125 * v, 1.752 + 0.060 * (1 - np.abs(u * 2 - 1) ** 4) * (1 - np.abs(v * 2 - 1) ** 6))    # noqa: E731
        K.sheet("o_roof", roof, 26, 26, p, r, 0.022), K.sheet("o_ceil", lambda u, v: ((u * 2 - 1) * 0.735, 0.57 - 1.08 * v, 1.722 + 0.035 * (1 - np.abs(u * 2 - 1) ** 4) * (1 - np.abs(v * 2 - 1) ** 6)), 20, 20, m["liningo"], r)
        tube("o_head", [(-0.735, 0.560, 1.728), (0, 0.600, 1.742), (0.735, 0.560, 1.728)], 0.028, m["liningo"], r), tube("o_head", [(-0.735, 0.580, 1.745), (0, 0.620, 1.758), (0.735, 0.580, 1.745)], 0.024, p, r)
        # the wall behind the seat, with its window
        wall = lambda n, x0, x1, z0, z1, y=-0.505, mt=p, d=0.030: bx(n, ((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, d, z1 - z0), mt, r, 0.004)    # noqa: E731
        for y, mt in ((-0.512, p), (-0.482, m["liningo"])):
            wall("o_back", -0.80, 0.80, 0.52, 1.185, y, mt), wall("o_back", -0.80, 0.80, 1.640, 1.760, y, mt), wall("o_back", -0.80, -0.600, 1.18, 1.65, y, mt), wall("o_back", 0.600, 0.80, 1.18, 1.65, y, mt)
        rr = [(math.copysign(abs(C(a)) ** 0.34, C(a)) * 0.598, -0.497, 1.4125 + math.copysign(abs(S(a)) ** 0.34, S(a)) * 0.226) for a in [2 * PI * i / 72 for i in range(73)]]
        tube("o_rub", rr, 0.017, m["rubber"], r)
        self.rear = K.sheet("o_reargl", lambda u, v: ((u * 2 - 1) * 0.60, -0.497 + 0 * u, 1.185 + 0.455 * v), 24, 18, m["glassd"], r)
        self._thin(self.rear, lambda x, y, z: 0.22 + 0.75 * np.clip(np.maximum(np.abs(x) / 0.60, np.abs(z - 1.4125) / 0.227) - 0.62, 0, 1) ** 1.3 * 1.8)
        self.wind = K.sheet("o_windgl", lambda u, v: ((u * 2 - 1) * (0.775 - 0.065 * v), 0.895 - 0.315 * v + 0.03 * (1 - (u * 2 - 1) ** 2), 1.130 + 0.600 * v), 60, 40, m["glassd"], r)

        def wiped(x, y, z):
            d = [np.hypot(x - a, (z - 1.13) * 1.12) for a in (-0.36, 0.30)]
            w = np.minimum(np.abs(d[0] - 0.29), np.abs(d[1] - 0.29))
            return 0.10 + 0.62 * np.clip((w - 0.225) / 0.05, 0, 1)
        self._thin(self.wind, wiped)
        # ---- inside
        dm, vi, li = m["dashm"], m["vinyl"], m["liningo"]
        K.sheet("o_dtop", lambda u, v: ((u * 2 - 1) * 0.765, 0.905 - 0.335 * v, DASH + 0.004 - 0.004 * v ** 4), 6, 8, dm, r, 0.02)
        tube("o_dlip", [(-0.765, 0.562, DASH - 0.014), (0, 0.560, DASH - 0.012), (0.765, 0.562, DASH - 0.014)], 0.020, vi, r)
        bx("o_dface", (0, 0.660, 0.985), (1.53, 0.170, 0.270), dm, r, 0.014), bx("o_glove", (-0.425, 0.571, 0.965), (0.40, 0.012, 0.150), vi, r, 0.008), bx("o_glk", (-0.425, 0.562, 1.010), (0.050, 0.010, 0.020), m["chrome"], r, 0.004)
        tube("o_grab", [(-0.62, 0.572, 1.070), (-0.62, 0.522, 1.072), (-0.24, 0.522, 1.072), (-0.24, 0.572, 1.070)], 0.013, dm, r)
        bx("o_radio", (0.020, 0.570, 1.000), (0.215, 0.012, 0.062), bk, r, 0.004)
        for x in (-0.065, 0.105):
            D.loft("o_knob", [[(x + C(a) * 0.014, y, 1.000 + S(a) * 0.014) for a in [2 * PI * i / 20 for i in range(20)]] for y in (0.566, 0.546)], m["chrome"], r)
        for x, rd in ((0.300, 0.060), (0.445, 0.060), (0.560, 0.030)):                 # what the driver reads
            D.loft("o_dialr", [[(x + C(a) * q, y, 1.035 + S(a) * q) for a in [2 * PI * i / 36 for i in range(36)]] for y, q in ((0.576, rd * 1.12), (0.560, rd * 1.12), (0.560, rd), (0.572, rd * 0.98))], m["chrome"], r, cap=False)
            o = K.disc("o_dialb", rd * 0.98, bk, None, 0, 0.0006, 32)
            o.parent, o.matrix_local = r, tr((x, 0.5735, 1.035)) @ rot(PI / 2, 4, "X")
            for j in range(9 if rd > 0.05 else 5):
                a = 1.25 * PI - 1.5 * PI * j / (8 if rd > 0.05 else 4)
                bx("o_tick", (x + C(a) * rd * 0.80, 0.5715, 1.035 + S(a) * rd * 0.80), (0.0022, 0.0006, rd * 0.18), m["dialg"], r, 0.0, (0, PI / 2 - a, 0))
        self.needle = []
        for x, a in ((0.300, 0.9), (0.445, 2.2)):
            e = H.empty("o_needle", r, (x, 0.5700, 1.035))
            bx("o_ndl", (0, 0, 0.021), (0.0024, 0.0006, 0.044), m["digit"], e, 0.0)
            e.rotation_euler = (0, -a, 0)
            self.needle.append(e)
        w = self.wheel = H.empty("o_steer", r)
        ax = V3((0, -0.80, 0.60)).normalized()
        self.wm = tr((0.375, 0.375, 1.085)) @ Matrix((V3((1, 0, 0)), ax.cross(V3((1, 0, 0))), ax)).transposed().to_4x4()
        w.matrix_local = self.wm
        B.torus("o_rim", 0.205, 0.0135, 0.0, bk, w, 1.0)
        D.loft("o_hub", [[(C(a) * q, S(a) * q, z) for a in [2 * PI * i / 32 for i in range(32)]] for z, q in ((-0.07, 0.040), (-0.03, 0.052), (-0.022, 0.050), (-0.018, 0.034))], bk, w)
        for a in (0.12, PI - 0.12, 1.5 * PI):
            tube("o_spoke", [(C(a) * 0.045, S(a) * 0.045, -0.030), (C(a) * 0.205, S(a) * 0.205, -0.002)], 0.0095, bar, w)
        tube("o_colm", [(0.375, 0.420, 1.052), (0.375, 0.620, 0.910)], 0.030, dm, r)
        tube("o_gear", [(0.02, 0.36, 0.42), (0.02, 0.30, 0.72), (0.02, 0.20, 0.86)], 0.010, bar, r), ell("o_gearb", (0.02, 0.196, 0.880), (0.026, 0.026, 0.028), bk, r)
        bx("o_floor", (0, 0.16, 0.44), (1.56, 1.36, 0.04), bk), bx("o_tun", (0, 0.20, 0.50), (0.30, 1.2, 0.12), dm), bx("o_fire", (0, 0.86, 0.80), (1.52, 0.03, 0.62), bk)
        self._bench()
        for s, d in ((-1, 0.50), (1, 0.42)):                    # sun visors
            bx("o_visor", (s * 0.360, 0.500, 1.690), (0.42, 0.150, 0.018), li, r, 0.008, (d - 0.30, 0, 0))
        bx("o_mirb", (0, 0.560, 1.640), (0.200, 0.022, 0.060), bk, r, 0.010, (0.10, 0, 0)), tube("o_mira", [(0, 0.585, 1.715), (0, 0.572, 1.660)], 0.006, bk, r)
        q = K.sheet("o_mirg", lambda u, v: ((u * 2 - 1) * 0.092, 0.5480 - 0.005 * (v * 2 - 1), 1.640 + (v * 2 - 1) * 0.024), 2, 2, m["mirror"], r)
        q.name = "o_mirg"
        # ---- doors on their hinges
        self.door = []
        for s in (-1, 1):
            e = H.empty("o_door", r, (s * 0.830, 0.880, 0))
            off = V3((-s * 0.830, -0.880, 0))
            g = H.empty("o_dg", e, off)
            Y0, Y1 = -0.335, 0.880
            prism("o_dpan", [(Y0, 0.560), (Y0, 1.120), (Y1, 1.120), (Y1, 0.560)], s * 0.780, s * (0.838 if s > 0 else 0.792), p, g, 0.008 if s > 0 else 0.003)
            if s < 0:                                           # hollow behind the dent
                for ya, yb, za, zb in ((Y0, Y1, 0.560, 0.586), (Y0, Y1, 1.094, 1.120), (Y0, Y0 + 0.026, 0.560, 1.120), (Y1 - 0.026, Y1, 0.560, 1.120)):
                    prism("o_dpan", [(ya, za), (ya, zb), (yb, zb), (yb, za)], s * 0.782, s * 0.838, p, g, 0.003)

            def skin(u, v, s=s):
                y, z = Y0 + 0.012 + (Y1 - Y0 - 0.024) * u, 0.572 + 0.538 * v
                b_ = 0.030 * (1 - (v * 2 - 1) ** 2) ** 0.5 + 0.007 * np.exp(-((z - 0.955) / 0.014) ** 2)
                if s < 0:                                       # the dent, and the crease that runs out of it
                    b_ = b_ - (0.052 + 0.013 * np.sin((y - 0.40) * 34 + (z - 0.835) * 52)) * np.exp(-(((y - 0.40 + 0.35 * (z - 0.835)) / 0.135) ** 2 + ((z - 0.835 - 0.12 * (y - 0.40)) / 0.092) ** 2) ** 0.95) + 0.008 * np.exp(-((np.hypot((y - 0.40) / 1.35, z - 0.835) - 0.115) / 0.022) ** 2) - 0.012 * np.exp(-((z - 0.835 - 0.25 * (0.40 - y)) / 0.013) ** 2) * np.clip((0.50 - y) / 0.1, 0, 1) * np.clip((y - 0.02) / 0.1, 0, 1)
                return s * (0.838 + b_), y, z
            K.sheet("o_dskin", skin, 120, 60, p, g)
            if s < 0:                                           # bare metal where the paint went
                for k, (y0, z0, y1, z1) in enumerate(((0.43, 0.845, 0.14, 0.905), (0.40, 0.822, 0.20, 0.868), (0.36, 0.800, 0.27, 0.822))):
                    n = 14
                    def scr(u, v, y0=y0, z0=z0, y1=y1, z1=z1, k=k):
                        y, z = y0 + (y1 - y0) * u, z0 + (z1 - z0) * u + (v - 0.5) * (0.010 - 0.002 * k) * np.sin(np.pi * np.clip(u, 0.02, 0.98)) ** 0.5
                        x, _, _ = skin((y - Y0 - 0.012) / (Y1 - Y0 - 0.024), (z - 0.572) / 0.538)
                        return x - 0.0016, y, z
                    K.sheet("o_scr", scr, n, 4, m["dent"], g)
            K.sheet("o_dcard", lambda u, v, s=s: (s * (0.778 - 0.020 * np.exp(-((v - 0.62) / 0.10) ** 2)), Y0 + 0.01 + (Y1 - Y0 - 0.02) * u, 0.565 + 0.550 * v), 20, 20, vi, g)
            tube("o_dsill", [(s * 0.800, Y0 + 0.01, 1.124), (s * 0.802, 0.3, 1.128), (s * 0.800, Y1 - 0.02, 1.124)], 0.019, vi, g)
            tube("o_dfr", [(s * 0.822, 0.855, 1.120), (s * 0.792, 0.690, 1.42), (s * 0.755, 0.525, 1.712), (s * 0.752, 0.42, 1.728), (s * 0.752, -0.26, 1.728), (s * 0.758, -0.320, 1.700), (s * 0.815, -0.325, 1.120)], 0.017, p, g)
            tube("o_qtr", [(s * 0.812, 0.600, 1.125), (s * 0.760, 0.560, 1.690)], 0.010, bk, g)
            bx("o_dhnd", (s * 0.878, -0.215, 1.045), (0.024, 0.140, 0.026), m["chrome"], g, 0.008), bx("o_dpull", (s * 0.752, 0.12, 0.930), (0.045, 0.30, 0.040), dm, g, 0.014)
            tube("o_crank", [(s * 0.765, 0.36, 0.85), (s * 0.735, 0.36, 0.85), (s * 0.735, 0.30, 0.80), (s * 0.715, 0.30, 0.80)], 0.007, m["chrome"], g)
            if s > 0:
                bx("o_mcase", (s * 1.075, 0.722, 1.225), (0.150, 0.040, 0.230), bk, g, 0.016)
            else:                                               # its case turns with the glass
                self.mirl = H.empty("o_mirl", g)
                bx("o_mcase", (0, 0.0225, 0), (0.150, 0.040, 0.230), bk, self.mirl, 0.012)
                K.sheet("o_mirgl", lambda u, v: ((u * 2 - 1) * 0.064, 0 * u, (v * 2 - 1) * 0.103), 2, 2, m["mirror"], self.mirl)
            self.door.append(e)
        self.mirl.matrix_local = tr(self.MIRL)
        # ---- the tray and what lies on it
        bx("o_tray", (0, -1.560, 0.850), (1.84, 1.98, 0.060), m["deck"]), bx("o_traye", (0, -2.560, 0.830), (1.86, 0.040, 0.120), p)
        for s in (-1, 1):
            bx("o_side", (s * 0.915, -1.560, 0.985), (0.030, 1.98, 0.215), p), tube("o_rail", [(s * 0.915, -0.575, 1.100), (s * 0.915, -2.555, 1.100)], 0.017, bar, r)
            tube("o_hboard", [(s * 0.860, -0.585, 0.86), (s * 0.860, -0.585, 1.40), (s * 0.800, -0.585, 1.785), (s * 0.70, -0.585, 1.840), (0, -0.585, 1.850)], 0.022, bar, r)
            D.loft("o_mud", [[(s * x, y, z) for y, z in arc(-1.50, 0.42, 0.470, 0.10, PI - 0.10, 26)] for x in (0.66, 0.92)], bk, r, cap=False, closed=False)
            bx("o_tl", (s * 0.760, -2.590, 0.832), (0.230, 0.026, 0.085), m["taill"], r, 0.008)
        bx("o_tgate", (0, -2.555, 0.985), (1.80, 0.030, 0.215), p), bx("o_rplate", (0, -2.590, 0.705), (0.36, 0.012, 0.12), m["cream"], r, 0.004)
        sw = D.loft("o_swag", [[(x, C(a) * q + 0.010 * S(3 * a + x * 9), S(a) * q * 0.88) for a in [2 * PI * i / 40 for i in range(40)]] for x, q in ((-0.50, 0.050), (-0.52, 0.110), (-0.50, 0.150), (-0.44, 0.160), (-0.15, 0.158), (-0.12, 0.148), (-0.09, 0.158), (0.20, 0.158), (0.23, 0.148), (0.26, 0.158), (0.44, 0.160), (0.50, 0.150), (0.52, 0.110), (0.50, 0.050))], m["canvas"], r)
        sw.matrix_local = tr((-0.26, -1.02, 1.018)) @ rot(0.10, 4, "Z")
        for x in (-0.12, 0.23):
            o = D.loft("o_swst", [[(x + dx, C(a) * 0.153, S(a) * 0.136) for a in [2 * PI * i / 40 for i in range(40)]] for dx in (-0.017, 0.017)], m["strap"], r, cap=False)
            o.matrix_local = sw.matrix_local
        for k, x in enumerate((0.42, 0.63)):
            o = N.pillow("o_jer", [((x, -1.00, 0.885), 0.086, 0.165, "z"), ((x, -1.00, 0.900), 0.092, 0.172, "z"), ((x, -1.00, 1.250), 0.092, 0.172, "z"), ((x, -1.00, 1.280), 0.070, 0.150, "z")], m["jerry"], r)
            for q in (-0.03, 0.03):
                tube("o_jerh", [(x + q, -1.09, 1.275), (x + q, -1.08, 1.322), (x + q, -0.94, 1.322), (x + q, -0.93, 1.275)], 0.008, m["jerry"], r)
        _wheel(m, r, (0, 0, 0), 1).matrix_local = tr((0.10, -1.92, 0.995)) @ rot(-PI / 2, 4, "Y")
        # ---- the dog and the clock
        self.dog = Dog(m, r)
        c = self.clk = H.empty("o_clock", r, CLK)
        bx("o_ckb", (0, 0.016, 0.0300), (0.136, 0.040, 0.060), bk, c, 0.007), bx("o_ckf", (0, -0.0045, 0.0305), (0.122, 0.002, 0.047), m["dogk"], c, 0.002)
        digits(m["digit"], c, 0.034, -0.0064).location = (0.0, 0, 0.0305)
        # ---- light
        self.low = [N.spot(sc, "o_beam", r, q + V3((0, 0.05, 0)), q + V3((q.x * 0.02, 10, -0.62)), 84, (1.0, 0.91, 0.75), 0.07, 0.95) for q in self.HL]
        self.far_ = N.spot(sc, "o_far", r, (0, 2.4, 1.6), (0, 14, 0.75), 60, (1.0, 0.92, 0.78), 0.5, 1.0)
        self.li = {}
        for n, kind, at, to, size, col in (("dial", "AREA", (0.40, 0.545, 1.045), (0.38, -0.4, 1.40), 0.16, (0.60, 1.0, 0.58)), ("clk", "POINT", tuple(CLK + V3((0, -0.045, 0.030))), None, 0.03, (1.0, 0.40, 0.08)), ("tail", "POINT", (0, -2.95, 0.80), None, 0.35, (1.0, 0.05, 0.02))):
            l_ = bpy.data.lights.new("o_l" + n, kind)
            if kind == "AREA":
                l_.size = size
            else:
                l_.shadow_soft_size = size
            l_.color, l_.energy = col, 0
            o = bpy.data.objects.new("o_l" + n, l_)
            o.parent, o.matrix_local, o.visible_camera, o.visible_glossy = r, tr(at) @ ((V3(to) - V3(at)).to_track_quat("-Z", "Y").to_matrix().to_4x4() if to else Matrix()), False, False
            sc.collection.objects.link(o)
            self.li[n] = l_
        self.jacket = Jacket(m, r)

    def _thin(self, o, f):
        me = o.data
        n = len(me.vertices)
        co = np.empty(3 * n, np.float32)
        me.vertices.foreach_get("co", co)
        p = co.reshape(n, 3)
        a = me.attributes.new("thin", "FLOAT", "POINT")
        a.data.foreach_set("value", np.asarray(f(p[:, 0], p[:, 1], p[:, 2]), np.float32))
        o.visible_shadow = False

    def _bench(self):
        m, r = self.m, self.root
        q2 = np.array([(0.150, 0.52), (0.160, 0.640), (0.130, 0.715), (0.03, 0.742), (-0.18, 0.728), (-0.36, 0.700)])
        rib = lambda x: 0.007 * np.abs(np.sin(np.pi * x / 0.105)) ** 0.5    # noqa: E731
        K.sheet("o_cush", lambda u, v: ((u * 2 - 1) * 0.735, np.interp(v * 5, range(6), q2[:, 0]), np.interp(v * 5, range(6), q2[:, 1]) + rib((u * 2 - 1) * 0.735) * (v > 0.35)), 180, 40, m["vinyl"], r)
        q3 = np.array([(-0.300, 0.69), (-0.325, 0.85), (-0.365, 1.05), (-0.400, 1.165), (-0.430, 1.190), (-0.465, 1.170)])
        K.sheet("o_sback", lambda u, v: ((u * 2 - 1) * 0.735, np.interp(v * 5, range(6), q3[:, 0]) + rib((u * 2 - 1) * 0.735) * (v < 0.7), np.interp(v * 5, range(6), q3[:, 1])), 180, 40, m["vinyl"], r)
        for s in (-1, 1):
            E.solid("o_cside", [(s * 0.7345, y, z) for y, z in q2] + [(s * 0.7345, y, 0.52) for y in (0.149, 0.140, 0.10, 0.02, -0.18, -0.36)], [(i, i + 1, i + 7, i + 6) for i in range(5)], m["vinyl"], r, False)
            E.solid("o_bside", [(s * 0.7345, y, z) for y, z in q3] + [(s * 0.7345, -0.47, z) for z in (0.69, 0.85, 1.05, 1.16, 1.166, 1.168)], [(i, i + 1, i + 7, i + 6) for i in range(5)], m["vinyl"], r, False)
        tube("o_welt", [(-0.735, 0.158, 0.690), (0, 0.160, 0.690), (0.735, 0.158, 0.690)], 0.006, m["stitch"], r)

    def set(self, M=None, doors=(0.0, 0.0), lamp=1.0, brake=0.0, dash=1.0, steer=0.0, run=0.0, nod=(0.0, 0.0, 0.0), jacket=False, gain=1.0, tail=1.0):
        """doors: my door, his door (radians). run: metres driven (the wheels turn)."""
        self.root.matrix_world = M if M is not None else FAR
        for s, e, a in zip((-1, 1), self.door, doors):
            e.rotation_euler = (0, 0, s * a)
        self.wheel.matrix_local = self.wm @ rot(-steer, 4, "Z")
        for e in self.rolls:
            e.rotation_euler = (-run / 0.40, 0, 0)
        self.dog.nod(*nod)
        k = self.m
        on = M is not None
        k["headlk"].inputs["Emission Strength"].default_value = 0.03 + 26 * lamp
        k["taillk"].inputs["Emission Strength"].default_value = 0.03 + (1.5 + 6 * brake) * tail * (lamp > 0)
        k["digitk"].inputs["Emission Strength"].default_value, k["dialgk"].inputs["Emission Strength"].default_value = 1.9 * dash, 0.55 * dash
        for l_ in self.low:
            l_.energy = 2300 * lamp * gain * on
        self.far_.energy = 1500 * lamp * gain * on
        self.li["dial"].energy, self.li["clk"].energy = 0.34 * dash * on, 0.050 * dash * on
        self.li["tail"].energy = (7 + 30 * brake) * tail * (lamp > 0) * on
        self.jacket.on(jacket)

    def aim(self, cam, to):
        """Turns the mirror on my door so that from `cam` you see `to` in it. Returns the camera behind the glass."""
        a, b = (V3(cam) - self.MIRL).normalized(), (V3(to) - self.MIRL).normalized()
        n = (a + b).normalized()
        x = (-n).cross(V3((0, 0, 1))).normalized()
        self.mirl.matrix_local = tr(self.MIRL) @ Matrix((x, -n, x.cross(-n).normalized())).transposed().to_4x4()
        d = V3(cam) - self.MIRL
        return V3(cam) - n * 2 * d.dot(n)

    def lamps(self):
        return [self.root.matrix_world @ (q + V3((0, 0.04, 0))) for q in self.HL]


# ---------------------------------------------------------------- my jacket
def patch(m, par, M, r=0.026):
    """The star that is sewn on my sleeve."""
    v = [(C(PI / 2 + PI * k / 5) * r * (1 if k % 2 == 0 else 0.46), S(PI / 2 + PI * k / 5) * r * (1 if k % 2 == 0 else 0.46), 0) for k in range(10)]
    o = E.solid("o_star", v + [(x, y, 0.0022) for x, y, _ in v], [tuple(range(10, 20)), *[(i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10)]], m["star"], par, False)
    o.matrix_local = M
    return o


def myhand(name, m, s):
    """My own hand in the sleeve of the yellow jacket, with the star on it."""
    h = X.myhand(name, dict(m, sky=m["kid"], nail=m["kidnail"], linen=m["jack"]), s)
    for o in h.root.children:
        if o.name.startswith(name + "_cuff"):
            o.data.materials[0] = m["rib"]
    # on the back of the arm (away from the palm), a hand's length behind the cuff
    patch(m, h.root, tr((0, 0.0500, -0.150)) @ rot(-PI / 2 - 0.05, 4, "X") @ rot(PI, 4, "Z"), 0.025)
    return h


class Jacket:
    """The same jacket, empty, thrown over the seat."""

    def __init__(self, m, par):
        e = self.root = H.empty("o_jacket", par)
        j = m["jack"]

        def body(u, v):                                         # from the top of the seat back down onto the cushion, inside out of folds
            x = -0.42 + (u - 0.5) * (0.46 - 0.05 * v)
            s = v * 0.80
            y = np.interp(s, (0, 0.10, 0.22, 0.42, 0.50, 0.62, 0.80), (-0.445, -0.395, -0.345, -0.285, -0.220, -0.08, 0.10))
            z = np.interp(s, (0, 0.10, 0.22, 0.42, 0.50, 0.62, 0.80), (1.190, 1.185, 1.080, 0.850, 0.765, 0.762, 0.768))
            f = 0.018 * V.nz(u * 5 + 3, v * 4, 1.0) + 0.014 * np.sin(u * 17 + 5 * v + 2 * V.nz(u * 3, v * 3, 1.0))
            lift = 0.022 + np.maximum(f, -0.016) + 0.012 * V.nz(u * 14, v * 11, 1.0) - 0.022 * np.clip((np.abs(u - 0.5) - 0.44) / 0.06, 0, 1)
            up = np.clip((s - 0.38) / 0.16, 0, 1)
            return x, y + lift * (1 - up), z + lift * up
        V.grid("o_jbody", 80, 110, body, j).parent = e
        rows = []                                               # the collar: a ribbed band, open in front
        for k in range(40):
            b = math.radians(-62 + 304 * k / 39)
            c = V3((-0.42 + 0.088 * C(b), -0.382 + 0.036 * S(b), 1.196 - 0.050 * max(0.0, -S(b)) ** 1.5))
            o = V3((C(b), 0.55 * S(b), 0)).normalized()
            rows.append([tuple(c + o * (0.007 * C(a)) + V3((0, 0, 0.024 * S(a) + 0.018))) for a in [2 * PI * i / 14 for i in range(14)]])
        D.loft("o_jcol", rows, m["rib"], e)
        for s, P in ((1, [(-0.24, -0.34, 1.120), (-0.180, -0.290, 0.950), (-0.170, -0.17, 0.800), (-0.215, 0.02, 0.795), (-0.250, 0.150, 0.785), (-0.262, 0.215, 0.690), (-0.262, 0.222, 0.590)]),
                     (-1, [(-0.60, -0.34, 1.110), (-0.655, -0.285, 0.940), (-0.650, -0.18, 0.810), (-0.560, -0.06, 0.830), (-0.460, 0.00, 0.838), (-0.380, 0.03, 0.828)])):
            c = D.bez([V3(p) for p in P], 60)
            rows = []
            for k, q in enumerate(c):
                u = k / 60
                t = (c[min(60, k + 1)] - c[max(0, k - 1)]).normalized()
                a = t.cross(V3((0, 0, 1)) if abs(t.z) < 0.9 else V3((1, 0, 0))).normalized()
                b = t.cross(a).normalized()
                rw, rh = (0.066 - 0.012 * u) * (1 + 0.10 * S(u * 31)), (0.027 + 0.005 * S(u * 23 + 1)) * (1 - 0.15 * u)
                rows.append([tuple(q + a * C(w) * rw + b * S(w) * rh * (1 + 0.16 * S(3 * w + u * 20))) for w in [2 * PI * i / 28 for i in range(28)]])
            D.loft("o_jslv", rows, j, e, cap=False)
            D.loft("o_jcuff", [[tuple(c[60] + (V3(p) - c[60]) * k + (c[60] - c[57]).normalized() * d) for p in rows[-1]] for d, k in ((-0.004, 1.02), (0.0, 0.94), (0.040, 0.90), (0.042, 0.80), (0.0, 0.76))], m["rib"], e, cap=False)
            if s < 0:                                           # the star, on the arm that lies on top
                q, t = c[43], (c[46] - c[40]).normalized()
                n = V3((-0.35, 0.30, 1))
                n = (n - t * n.dot(t)).normalized()
                patch(m, e, tr(q + n * 0.0330) @ Matrix(((-t).cross(n), -t, n)).transposed().to_4x4(), 0.034)
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = True
        self.on(False)

    def on(self, v):
        if v != self.v:
            show(self.all, v)
            self.v = v


# ---------------------------------------------------------------- the land
def _sweep(bm, pts, r0, r1, n=7, mat=0):
    prev = None
    for k, p in enumerate(pts):
        u = k / (len(pts) - 1)
        t = (pts[min(len(pts) - 1, k + 1)] - pts[max(0, k - 1)]).normalized()
        a = t.cross(V3((0.3, 1, 0.1))).normalized()
        b = t.cross(a)
        r = r0 + (r1 - r0) * u
        cur = [bm.verts.new(p + a * C(2 * PI * i / n) * r + b * S(2 * PI * i / n) * r) for i in range(n)]
        if prev:
            for i in range(n):
                f = bm.faces.new((prev[i], prev[(i + 1) % n], cur[(i + 1) % n], cur[i]))
                f.material_index, f.smooth = mat, True
        prev = cur


def _cards(bm, rng, c, r, n, s=(0.05, 0.10), droop=0.0):
    for _ in range(n):
        d = V3((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() * rng.uniform(0.45, 1.0) ** 0.5
        p = c + V3((d.x * r[0], d.y * r[1], d.z * r[2]))
        a = V3((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.6) - droop)).normalized()
        b = a.cross(V3((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized()
        L, w = rng.uniform(*s), 0.22 * rng.uniform(*s)
        f = bm.faces.new([bm.verts.new(p + q) for q in (a * L, b * w, -a * L, -b * w)])
        f.material_index = 1


def _mesh(name, bm, ms):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for q in ms:
        me.materials.append(q)
    return me


def gumtree(rng, m, h=6.5):
    """A ghost gum: white, forked, thin on top."""
    bm = bmesh.new()

    def limb(p, d, L, r, k):
        pts, q = [p], d.normalized()
        for j in range(5):
            q = (q + V3((rng.gauss(0, 0.16), rng.gauss(0, 0.16), 0.10 + rng.gauss(0, 0.06)))).normalized()
            pts.append(pts[-1] + q * L / 5)
        _sweep(bm, pts, r, r * 0.62, 9 if k < 2 else 6)
        if k >= 3 or r < 0.022:
            _cards(bm, rng, pts[-1], (0.55, 0.55, 0.32), 70, (0.07, 0.15), 1.2)
            return
        for s in range(2 if k else 3):
            a = rng.uniform(0, 6.28)
            limb(pts[-1 - (s == 2)], q + V3((C(a), S(a), 0)) * rng.uniform(0.45, 0.85), L * rng.uniform(0.62, 0.82), r * rng.uniform(0.52, 0.66), k + 1)
    limb(V3((0, 0, -0.15)), V3((rng.gauss(0, 0.12), rng.gauss(0, 0.12), 1)), h * 0.40, 0.17 * h / 6.5, 0)
    return _mesh("o_gumt", bm, (m["gum"], m["gleaf"]))


def scrub(rng, m, h=1.6):
    bm = bmesh.new()
    for _ in range(rng.randint(4, 6)):
        a = rng.uniform(0, 6.28)
        d = V3((C(a) * 0.45, S(a) * 0.45, 1))
        p = [V3((0, 0, -0.05)) + d * h * 0.62 * u + V3((0.06 * S(5 * u + a), 0.05 * S(4 * u), 0)) for u in (0, 0.33, 0.66, 1)]
        _sweep(bm, p, 0.030, 0.010, 5)
        _cards(bm, rng, p[-1] + V3((0, 0, 0.05 * h)), (0.42 * h, 0.42 * h, 0.26 * h), 170, (0.05, 0.11))
    return _mesh("o_scrub", bm, (m["mulga"], m["mleaf"]))


def spinifex(rng, m, k="spin", n=230, r=0.30):
    """A hummock: a thousand needles that all point away from the middle."""
    bm = bmesh.new()
    for _ in range(n):
        a, e = rng.uniform(0, 6.283), math.acos(rng.uniform(0.12, 1.0))
        d = V3((S(e) * C(a), S(e) * S(a), C(e) * 0.92))
        s = d.cross(V3((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized() * rng.uniform(0.003, 0.006)
        o, L = V3((C(a), S(a), 0)) * r * 0.35 * rng.random(), r * rng.uniform(0.75, 1.35)
        f = bm.faces.new([bm.verts.new(q) for q in (o - s, o + s, o + d * L * 0.6 + s * 0.8 + V3((0, 0, -0.02 * L)), o + d * L + V3((0, 0, -0.10 * L)), o + d * L * 0.6 - s * 0.8)])
        f.smooth = True
    return _mesh("o_spx", bm, (m[k],))


class Land:
    """set(d, on): how many metres the land has gone by towards -Y. The road is the line x = shift."""
    Y0, Y1 = -240.0, 380.0
    LANE = -40.0                            # beside the road: nothing here that a car could hit

    def __init__(self, m, sc, seed=4):
        r = self.root = H.empty("o_land")
        rng = random.Random(seed)
        rise = lambda x, y: 0.10 * V.nz(x * 0.05, y * 0.05, 1.0) + 0.035 * V.nz(x * 0.31 + 5, y * 0.31, 1.0)    # noqa: E731
        self.rise = rise

        def plain(u, v):
            x = np.sign(u - 0.5) * (3.0 * np.abs(u * 2 - 1) + 247 * np.abs(u * 2 - 1) ** 3.2)
            y = self.Y0 + (self.Y1 - self.Y0) * v
            k = np.clip((np.abs(x) - 2.4) / 2.0, 0, 1)
            return x, y, rise(x, y) * k - 0.16 * (1 - k) + 0.09 * np.exp(-((np.abs(x) - 3.35) / 0.42) ** 2) * (0.7 + 0.3 * V.nz(x * 0.4, y * 0.7, 1.0))
        V.grid("o_plain", 200, 900, plain, m["earth"]).parent = r

        def way(u, v):
            x, y = (u - 0.5) * 6.0, self.Y0 + (self.Y1 - self.Y0) * v
            z = 0.012 - 0.045 * np.exp(-((np.abs(x) - 0.80) / 0.24) ** 2) + 0.012 * V.nz(x * 2.2, y * 1.1, 1.0) - 0.16 * np.clip((np.abs(x) - 2.6) / 0.4, 0, 1)
            return x + 0.10 * np.sin(y * 0.11) * np.clip(np.abs(x) - 2, 0, 1), y, z
        self.way = V.grid("o_way", 70, 2200, way, m["track"])
        self.way.parent = r
        kinds = [spinifex(rng, m, "spin"), spinifex(rng, m, "spin2"), spinifex(rng, m, "spin", 160, 0.20), spinifex(rng, m, "spin2", 300, 0.42)]
        sp = [[] for _ in kinds]
        self.free = []                                          # tufts that would stand in the way off the road

        def at(x, y):
            return float(rise(np.array([x]), np.array([y]))[0]) * min(1, max(0, (abs(x) - 2.4) / 2.0)) if abs(x) > 2.4 else 0.0
        for _ in range(9000):
            x = rng.choice((-1, 1)) * (3.7 + rng.expovariate(1 / 17))
            y = rng.uniform(self.Y0 + 4, self.Y1 - 4)
            if abs(x) < 110 and not (abs(x - self.LANE) < 3.4 and 100 < y < 124) and not (abs(x - self.LANE) < 1.0 and rng.random() < 0.6):
                sp[rng.choice((0, 0, 1, 2, 2, 3))].append((x, y, at(x, y) - 0.02, rng.uniform(0.7, 1.35), rng.uniform(0, 6.28)))
        self.sc = [W.scatter(f"o_spx{i}", k, s) for i, (k, s) in enumerate(zip(kinds, sp))]
        bush, trees = [scrub(rng, m, h) for h in (1.3, 1.9)], [gumtree(rng, m, h) for h in (5.6, 7.2, 8.4)]
        bs, ts = [[], []], [[], [], []]
        for _ in range(230):
            x, y = rng.choice((-1, 1)) * (8 + rng.expovariate(1 / 34)), rng.uniform(self.Y0 + 5, self.Y1 - 5)
            if abs(x - self.LANE) < 5.0:
                continue
            bs[rng.randint(0, 1)].append((x, y, at(x, y), rng.uniform(0.7, 1.25), rng.uniform(0, 6.28)))
        for _ in range(46):
            x, y = rng.choice((-1, 1)) * (13 + rng.expovariate(1 / 42)), rng.uniform(self.Y0 + 5, self.Y1 - 5)
            if abs(x - self.LANE) < 7.0:
                continue
            ts[rng.randint(0, 2)].append((x, y, at(x, y), rng.uniform(0.75, 1.15), rng.uniform(0, 6.28)))
        self.sc += [W.scatter(f"o_scrub{i}", k, s) for i, (k, s) in enumerate(zip(bush, bs))] + [W.scatter(f"o_gum{i}", k, s) for i, (k, s) in enumerate(zip(trees, ts))]
        md = []
        for s0 in (1, 2):                                       # what the termites build
            q = random.Random(s0)
            hh = 1.0 + 0.5 * s0

            def cone(u, v, hh=hh, s0=s0):
                a = 2 * np.pi * u
                R = 0.34 * hh * (1 - v) ** 0.62 * (1 + 0.20 * V.nz(np.cos(a) * 1.6 + s0 * 7, np.sin(a) * 1.6 + v * 2.4, 1.0) + 0.10 * np.sin(5 * a + s0) * (1 - v)) + 0.004
                return np.cos(a) * R, np.sin(a) * R * 0.86, hh * v - 0.06 + 0.05 * V.nz(np.cos(a) * 3, np.sin(a) * 3 + v * 4, 1.0) * v
            o = V.grid("o_mnd", 44, 34, cone, m["mound"])
            me = o.data
            bpy.data.objects.remove(o)
            md.append(me)
            _ = q
        ms = [[], []]
        for _ in range(60):
            x, y = rng.choice((-1, 1)) * (6.2 + rng.expovariate(1 / 26)), rng.uniform(self.Y0 + 5, self.Y1 - 5)
            if abs(x - self.LANE) < 4.0:
                continue
            ms[rng.randint(0, 1)].append((x, y, at(x, y), rng.uniform(0.6, 1.15), rng.uniform(0, 6.28)))
        self.sc += [W.scatter(f"o_mound{i}", k, s) for i, (k, s) in enumerate(zip(md, ms))]
        st = []                                                 # loose stones: at the edges and between the wheel tracks
        for _ in range(2400):
            x = rng.choice((-1, 1)) * (2.15 + rng.gauss(0, 0.45)) if rng.random() < 0.7 else rng.gauss(0, 0.22)
            st.append((x, rng.uniform(self.Y0 + 5, self.Y1 - 5), 0.010, rng.uniform(0.3, 1.0) ** 2, rng.uniform(0, 6.28)))
        rk = D.rock_mesh(random.Random(5), m["mound"], 0.7)
        q = max((V3(v.co)).length for v in rk.vertices)
        rk.transform(Matrix.Scale(0.050 / q, 4))
        self.sc.append(W.scatter("o_stones", rk, st))
        for o in self.sc:
            o.parent = r
        # far away: a line of low country and two flat-topped hills. It never comes closer.

        def rim(u, v):
            a = 2 * np.pi * u
            h = 3.2 + 1.6 * V.nz(np.cos(a) * 5, np.sin(a) * 5, 1.0) + 0.7 * V.nz(np.cos(a) * 19, np.sin(a) * 19, 1.0)
            for a0, w, H_ in ((1.86, 0.10, 17.0), (1.22, 0.055, 12.0), (4.45, 0.09, 13.0), (3.0, 0.13, 15.0), (5.3, 0.07, 12.0), (0.2, 0.08, 14.0)):
                h = h + H_ * np.clip((w - np.abs(a - a0)) / 0.018 + 0.5, 0, 1) * (1 + 0.05 * V.nz(a * 60, 0 * a, 1.0))
            return np.cos(a) * 372, np.sin(a) * 372, -2 + (h + 2) * v
        self.rim = V.grid("o_rim", 900, 4, rim, m["mesa"])
        self.disc = K.disc("o_disc", 420, m["earth"], None, -0.9, -0.8, 96)
        self.all = [self.way, *[o for o in fam(r)]]

    def set(self, d=0.0, shift=0.0, road=True, turn=0.0, at=(0, 0)):
        """turn: the land turns round the point `at` (off the road)."""
        self.root.matrix_world = tr((at[0], at[1], 0)) @ rot(turn, 4, "Z") @ tr((shift - at[0], -d - at[1], 0))
        self.way.hide_render = not road


def stars(seed=3):
    """The southern sky: a few thousand stars, a river of small ones, and the Cross."""
    rng = random.Random(seed)
    bm = bmesh.new()
    n = V3((0.62, 0.30, 0.55)).normalized()                     # the axis of the Milky Way
    a0 = n.cross(V3((0, 0, 1))).normalized()
    b0 = n.cross(a0)

    def one(d, s):
        c = d * 780
        u = d.cross(V3((0.3, 0.2, 1))).normalized() * s
        v = d.cross(u).normalized() * s
        bm.faces.new([bm.verts.new(c + u * C(q) + v * S(q)) for q in (0, 1.047, 2.094, 3.142, 4.189, 5.236)])
    for _ in range(620):
        d = V3((rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.9 + 0.03)).normalized()
        one(d, 0.95 * rng.uniform(0.62, 1) ** 2 * (1.7 if rng.random() < 0.06 else 1.0))
    for _ in range(2400):
        a = rng.uniform(0, 6.283)
        d = (a0 * C(a) + b0 * S(a) + n * rng.gauss(0, 0.105) + n * 0.05 * S(3 * a)).normalized()
        if d.z > 0.03:
            one(d, rng.uniform(0.40, 0.66))
    o = D.obj("o_stars", bm, V.emit("o_star_", (0.84, 0.90, 1.0), 1.15)[0], shade=False)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o


# ---------------------------------------------------------------- the light
class Orb:
    """The light over the horizon: two hearts that can melt into one, a tight glow, a wide glow, and what it does to the ground.
    set(place, camera, k, size, split, ground)."""

    def __init__(self, m, sc):
        self.m = m
        me = E.solid if False else None
        _ = me
        self.c = [ell(f"o_core{i}", (0, 0, -300), (1, 1, 1), m["core"], None, 20) for i in (0, 1)]
        for o in self.c:
            o.visible_shadow = o.visible_diffuse = False
        self.tight, self.wide, self.veil = [HU.halo(f"o_tight{i}", (1.0, 0.86, 0.58)) for i in (0, 1)], HU.halo("o_wide", (1.0, 0.74, 0.42)), HU.halo("o_veil", (0.46, 0.60, 0.62))
        l_ = self.l = bpy.data.lights.new("o_orbl", "POINT")
        l_.color, l_.shadow_soft_size = (1.0, 0.86, 0.60), 0.35
        self.lo = bpy.data.objects.new("o_orbl", l_)
        self.lo.visible_camera = self.lo.visible_glossy = False
        sc.collection.objects.link(self.lo)
        self.off()

    def off(self):
        for o in self.c:
            o.matrix_world = FAR
        for p in (*self.tight, self.wide, self.veil):
            p((0, 0, -300), (0, 0, 0), 1, 0)
        self.l.energy = 0

    def set(self, at, cam, k=1.0, size=1.0, split=0.0, ground=1.0, flat=1.0, across=(1, 0, 0), glow=1.0):
        at, x = V3(at), V3(across) * split / 2
        self.m["corek"].inputs["Emission Strength"].default_value = 7.0 * k
        for o, p, s in zip(self.c, self.tight, (-1, 1)):
            q = at + x * s
            r = 0.17 * size * (1.0 if split > 0.02 else 1.12)
            o.matrix_world = tr(q) @ Matrix.Diagonal((r, r, r * flat, 1)) if (split > 0.02 or s < 0) and k > 0 else FAR
            p(q - (V3(cam) - q).normalized() * 0.06 * (s > 0), cam, 1.15 * size, 0.62 * k * glow * (0.62 if split > 0.02 else 1.0) * (split > 0.02 or s < 0))
        aw = (at - V3(cam)).normalized()                        # one behind the other: glows in the same plane cut holes into each other
        self.wide(at + aw * 0.25, cam, 4.6 * size + split, 0.20 * k * glow), self.veil(at + aw * 0.50 + V3((0, 0, 0.3 * size)), cam, 13.0 * size, 0.050 * k * glow)
        self.lo.location, self.l.energy = at, 520 * k * ground * size


# ---------------------------------------------------------------- two people walked away from the car
class Patch:
    """Soft dust with prints pressed into it: the big one's and mine, side by side, going away along +Y from the origin."""

    def __init__(self, m, L=6.4, w=2.4):
        nx, ny = 440, 1180

        def sole(X_, Y_, k):
            """The depth of one boot: heel, waist, ball, with bars across. Length k."""
            y, x = Y_ / k, X_ / k
            ball = ((x / 0.170) ** 2 + ((y - 0.17) / 0.300) ** 2) ** 2
            heel = ((x / 0.128) ** 2 + ((y + 0.350) / 0.145) ** 2) ** 2
            wst = ((x / 0.100) ** 2 + ((y + 0.12) / 0.20) ** 2) ** 2
            q = np.maximum(np.maximum(np.exp(-ball * 1.6), np.exp(-heel * 1.6)), 0.55 * np.exp(-wst * 1.6))
            return q * (0.80 + 0.20 * np.sin(y * 62)), np.exp(-((np.minimum(np.minimum(ball, heel), wst * 1.4) - 1.7) / 1.0) ** 2)
        self.steps = []
        for who, x0, st, k, sd in (("big", -0.30, 0.66, 0.315, 0.105), ("small", 0.34, 0.54, 0.248, 0.080)):
            n = int((L - 1.0) / st)
            for j in range(n):
                s = -1 if j % 2 else 1
                self.steps.append((x0 + s * sd + 0.02 * S(j * 2.1), 0.55 + st * j + 0.02 * S(j * 3.3), s * -0.10 + 0.04 * S(j * 1.7), k))

        def f(u, v):
            x, y = (u - 0.5) * w, L * v
            z = 0.010 * V.nz(x * 3, y * 3, 1.0) + 0.0035 * V.nz(x * 13, y * 13, 1.0) + 0.0012 * V.nz(x * 47, y * 47, 1.0)
            for a, b, t, k in self.steps:
                i = np.where((np.abs(x - a) < 0.24) & (np.abs(y - b) < 0.30))[0]
                X_, Y_ = x[i] - a, y[i] - b
                d, rim = sole(X_ * C(t) + Y_ * S(t), -X_ * S(t) + Y_ * C(t), k)
                z[i] += -0.021 * d + 0.0055 * rim * (1 - d)
            e = np.clip(np.minimum(np.minimum(u, 1 - u) * w, np.minimum(v, 1 - v) * L) / 0.42, 0, 1)
            e = e * e * (3 - 2 * e)
            return x, y, 0.026 * e + z * e - 0.004
        pm = D.mat("o_patchm", (0.412, 0.157, 0.074), 0.95, (0.285, 0.101, 0.049), 1.2, 0.4)
        nt = pm.node_tree
        N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
        at, no, su, mr, tc = N("Attribute"), N("TexNoise"), N("Math"), N("MapRange"), N("TexCoord")
        at.attribute_name, no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, su.operation = "thin", 7.0, 6, "SUBTRACT"
        ln(tc.outputs["Object"], no.inputs["Vector"]), ln(at.outputs["Fac"], su.inputs[0]), ln(no.outputs["Fac"], su.inputs[1]), ln(su.outputs[0], mr.inputs["Value"])
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.30, 0.25
        ln(mr.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Alpha"])
        self.o = V.grid("o_patch", nx, ny, f, pm)
        P = np.array([tuple(q.co)[:2] for q in self.o.data.vertices])
        th = np.clip(np.minimum(np.minimum(P[:, 0] + w / 2, w / 2 - P[:, 0]) / 0.50, np.minimum(P[:, 1], L - P[:, 1]) / 0.60), 0, 1)
        self.o.data.attributes.new("thin", "FLOAT", "POINT").data.foreach_set("value", th.astype(np.float32))
        self.o.matrix_world = FAR

    def place(self, M=None):
        self.o.matrix_world = M if M is not None else FAR


# ---------------------------------------------------------------- the fuel stop at sunset
class Stop:
    """A pump, a tin shed with a bulb over the door, two drums. Origin: the foot of the pump; the shed stands behind it (-X)."""

    def __init__(self, m):
        r = self.root = H.empty("o_stop")
        bx = lambda n, c, s, mt, q=r, bv=0.012, rt=(0, 0, 0): N.bx(n, c, s, mt, q, bv, rt)    # noqa: E731
        bx("o_pbase", (0, 0, 0.06), (0.62, 0.52, 0.12), m["concrete"]), bx("o_pbody", (0, 0, 0.74), (0.40, 0.46, 1.24), m["pumpo"], r, 0.05), bx("o_ptop", (0, 0, 1.44), (0.42, 0.50, 0.24), m["pumpw"], r, 0.05)
        bx("o_pface", (0.205, 0, 1.06), (0.012, 0.32, 0.26), m["pumpw"], r, 0.01), bx("o_pwin", (0.213, 0, 1.10), (0.006, 0.24, 0.09), m["black"], r, 0.004)
        K.text("o_ptx", "FUEL", 0.115, m["black"], (0.213, 0, 1.44), (PI / 2, 0, PI / 2), r, 0.0010, FONT)
        tube("o_phose", [(0.02, 0.24, 1.00), (0.05, 0.36, 0.66), (0.05, 0.34, 0.28), (0.04, 0.29, 0.52), (0.03, 0.27, 0.86)], 0.016, m["rubber"], r), bx("o_pnoz", (0.03, 0.265, 0.93), (0.045, 0.06, 0.15), m["steel"], r, 0.012)
        X0 = -7.4
        rib = lambda y: 0.018 * np.sin(y * 2 * np.pi / 0.19)     # corrugated tin  # noqa: E731
        door = (0.35, 1.35)
        for a, b in ((-4.2, door[0]), (door[1], 4.2)):
            K.sheet("o_tin", lambda u, v, a=a, b=b: (X0 + rib(a + (b - a) * u), a + (b - a) * u, 2.62 * v), int((b - a) / 0.024), 3, m["tinw"], r)
        K.sheet("o_tin", lambda u, v: (X0 + rib(door[0] + u), door[0] + u, 2.05 + 0.57 * v), 42, 3, m["tinw"], r)
        bx("o_dark", (X0 - 0.35, 0.85, 1.0), (0.02, 1.3, 2.2), m["black"])
        for y in door:
            bx("o_jam", (X0 + 0.02, y, 1.03), (0.07, 0.08, 2.08), m["wood"])
        K.sheet("o_troof", lambda u, v: (X0 - 0.4 + 2.9 * v, -4.5 + 9.0 * u, 3.12 - 0.62 * v + 0.6 * rib(-4.5 + 9 * u)), 420, 3, m["tinw"], r, 0.006)
        for y in (-4.0, -1.4, 1.6, 4.0):
            tube("o_post", [(X0 + 2.30, y, 0), (X0 + 2.30, y, 2.62)], 0.045, m["wood"], r)
        bx("o_beam", (X0 + 2.30, 0, 2.60), (0.09, 8.8, 0.12), m["wood"]), bx("o_benchs", (X0 + 0.42, -1.8, 0.46), (0.36, 1.7, 0.05), m["wood"]), bx("o_benchl", (X0 + 0.42, -2.5, 0.22), (0.30, 0.06, 0.44), m["wood"]), bx("o_benchl", (X0 + 0.42, -1.1, 0.22), (0.30, 0.06, 0.44), m["wood"])
        for x, y, mt in ((-6.6, 2.6, "jerry"), (-6.55, 3.25, "tinw")):
            D.loft("o_drum", [[(x + C(a) * q, y + S(a) * q, z) for a in [2 * PI * i / 36 for i in range(36)]] for z, q in ((0, 0.28), (0.02, 0.29), (0.28, 0.285), (0.30, 0.295), (0.32, 0.285), (0.58, 0.285), (0.60, 0.295), (0.62, 0.285), (0.86, 0.29), (0.88, 0.28), (0.87, 0.26))], m[mt], r)
        self.bulb = ell("o_blb", (X0 + 0.35, 0.85, 2.36), (0.045, 0.045, 0.055), m["bulb"], r)
        tube("o_blw", [(X0 + 0.35, 0.85, 2.42), (X0 + 0.35, 0.85, 2.80)], 0.006, m["black"], r)
        self.all = [o for o in fam(r) if o.type != "EMPTY"]

    def place(self, M=None):
        self.root.matrix_world = M if M is not None else FAR


# ---------------------------------------------------------------- the two men
def dad(m):
    g = TI.Logger(dict(m, wool1=m["plaidd"], pants=m["hoodie"], band=m["button"]), "dad", 1.10, "wool1", "pants", "cap", "hatb", "brown", 0.30, 41, 6000)
    QI.shaved(g)
    g.mouth = Q.speech(g.head, g.hc)
    return g


def stockman(m):
    g = TI.Logger(dict(m, wool1=m["shirts"], pants=m["pants2"], band=m["button"], grey=m["grizz"]), "stk", 1.12, "wool1", "pants", "felt", "hatb", "grey", 1.0, 42, 8000)
    g.mouth = Q.speech(g.head, g.hc)
    return g


class Me:
    """Me, seen from outside: a boy in a yellow jacket on the left seat. Below the window there is nothing."""

    def __init__(self, m):
        import mere as MR
        mm = MR.mats()
        mm.update(hood2=m["jack"])
        self.s = MR.Sam(mm, "mee", 0.84)
        for lg in self.s.g.legs:
            for o in fam(lg):
                o.hide_render = True
        self.hide()

    def hide(self):
        self.s.hide()

    def sit(self, U, turn=0.0, nod=0.0, **face):
        p = U @ V3((-0.40, -0.175, 0.145))
        self.s.stand(p.x, p.y, U.to_euler().z + PI, p.z, nod=nod, head=turn, face=dict(dict(lids=0.95, smile=0.05), **face))


class Scope:
    """A small telescope on three legs, for the professor."""

    def __init__(self, m):
        r = self.root = H.empty("o_scope")
        for a in (0.5, 2.6, 4.7):
            tube("o_scl", [(0, 0, 1.12), (C(a) * 0.36, S(a) * 0.36, 0.0)], 0.013, m["black"], r)
        ell("o_sch", (0, 0, 1.14), (0.045, 0.045, 0.045), m["black"], r)
        D.loft("o_sct", [[(C(a) * q, y, 1.24 + S(a) * q) for a in [2 * PI * i / 32 for i in range(32)]] for y, q in ((-0.34, 0.020), (-0.33, 0.030), (-0.24, 0.030), (-0.22, 0.046), (0.16, 0.048), (0.18, 0.062), (0.40, 0.064), (0.41, 0.052))], m["pumpw"], r)
        self.all = [o for o in fam(r) if o.type != "EMPTY"]

    def place(self, M=None):
        self.root.matrix_world = M if M is not None else FAR


class Copy:
    """The same car once more, only to be looked at from a distance."""

    def __init__(self, ute):
        bpy.context.view_layer.update()
        self.root, inv = H.empty("o_copy"), ute.root.matrix_world.inverted()
        self.all = []
        for o in fam(ute.root):
            if o.type in ("MESH", "CURVE") and not o.hide_render and not o.name.startswith(("o_jac", "o_star", "o_dog")):
                c = o.copy()
                c.name, M = "o_cp", inv @ o.matrix_world
                bpy.context.scene.collection.objects.link(c)
                c.parent = self.root
                c.matrix_parent_inverse.identity()
                c.matrix_local = M
                self.all.append(c)
        self.place()

    def place(self, M=None):
        self.root.matrix_world = M if M is not None else FAR
        for o in self.all:
            o.hide_render = M is None


def at_wheel(g, U, t=0.0, nod=0.0, turn=0.0, tilt=0.0, steer=0.0, lean=0.0, sway=0.0, one=None):
    """Dad on the driver's seat, both hands on the wheel. U: the matrix of the ute. one: a world matrix for his left hand."""
    M = U @ tr((0.375 + sway, -0.170, 0.0)) @ rot(PI, 4, "Z")
    kw = dict(drop=0.020, lean=0.05 + lean, feet=((-0.12, -0.62, 0.40, 0.30), (0.10, -0.62, 0.40, 0.30)), nod=nod, turn=turn, tilt=tilt, hint=(0.60, 0.30, -0.80))
    g.pose(M, **kw)
    W_ = U @ tr((0.375, 0.375, 1.085)) @ Matrix((V3((1, 0, 0)), V3((0, -0.80, 0.60)).normalized().cross(V3((1, 0, 0))), V3((0, -0.80, 0.60)).normalized())).transposed().to_4x4() @ rot(-steer, 4, "Z")
    hs = []
    for i, a in ((0, 0.62), (1, PI - 0.62)):                    # his right hand is at +X
        at = W_ @ V3((C(a) * 0.205, S(a) * 0.205, 0))
        al = W_.to_3x3() @ V3((-S(a), C(a), 0))
        hs.append(g.clasp(g.T, i, at, al, (0, 0.6, -0.8), hint=(0.60, 0.30, -0.80)))
    if one is not None:
        hs[1] = one
    g.pose(M, hands=tuple(hs), **kw)
    for h in g.hands:
        h.set((0.92, 0.95, 0.98, 1.0), 0.45)
    if one is not None:
        g.hands[1].set((0.10, 0.90, 0.95, 1.0), 0.6)

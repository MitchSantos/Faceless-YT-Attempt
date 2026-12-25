"""gogae.py: the world of EP63, the dokkaebi who wants to wrestle (Korea). A mountain pass under the moon with silver grass and an old tree,
the last bus at the end of its road, and a room with paper doors. Red belongs to my belt alone; blue is his: his belt, his fire, his eyes.
He is a very big, very cheerful man, and everything about him that is hair is broom.
"""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import aldea as AL
import belle as BL
import bengal as B
import birch as BI
import boto as BT
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import hag as H
import khlong as KH
import mere as ME
import rails as RA
import ruban as RU
import soot as SO
import station as Q
import timber as TI
import umi as U
import varde as VD
import village as V
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, -500, -90))
bx, lathe, ease, fam, show = SO.bx, SO.lathe, KH.ease, KH.fam, KH.show
BUS, HOME = 300.0, 520.0                                        # where the bus stop and my room are (the pass is at 0)
TREE = (-3.25, 6.10)                                            # the old tree on the pass
AIRK = 0.0125


# ---------------------------------------------------------------- materials
def _a(q, k=AIRK, most=1.0):
    return BI.air(q, k, most)


def _glow(m, col, k):
    for q in m.node_tree.nodes:
        if q.type == "BSDF_PRINCIPLED":
            q.inputs["Emission Color"].default_value, q.inputs["Emission Strength"].default_value = (*col, 1), k
    return m


def grain(m, z=0.10):
    """The pattern of a material, drawn out along Z like the grain in wood."""
    nt = m.node_tree
    for q in [q for q in nt.nodes if q.type == "TEX_NOISE"]:
        if q.inputs["Vector"].links:
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (1.0, 1.0, z)
            nt.links.new(q.inputs["Vector"].links[0].from_socket, mp.inputs["Vector"]), nt.links.new(mp.outputs[0], q.inputs["Vector"])
    return m


def earth():
    """Sand where people walk, dead grass where they don't. The mesh carries `road` 0..1 at its points."""
    m = D.mat("g_earth", (0.300, 0.262, 0.205), 1.0, (0.215, 0.188, 0.148), 3.2, 0.55)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    at, mx, ns, rp = (nt.nodes.new("ShaderNode" + k) for k in ("Attribute", "MixRGB", "TexNoise", "ValToRGB"))
    at.attribute_name = "road"
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 1.6, 9
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.35, 0.68
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.058, 0.056, 0.036, 1), (0.125, 0.112, 0.070, 1)
    nt.links.new(nt.nodes["Texture Coordinate"].outputs["Object"], ns.inputs["Vector"]), nt.links.new(ns.outputs["Fac"], rp.inputs[0])
    nt.links.new(at.outputs["Fac"], mx.inputs[0]), nt.links.new(rp.outputs[0], mx.inputs[1]), nt.links.new(src, mx.inputs[2]), nt.links.new(mx.outputs[0], p.inputs["Base Color"])
    return m


def paperdoor():
    """Mulberry paper: what stands behind it with a light at its back is a shadow on it."""
    m = bpy.data.materials.new("g_hanji")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
    df, tl, mx, ou, ns, rp, tc = N("BsdfDiffuse"), N("BsdfTranslucent"), N("MixShader"), N("OutputMaterial"), N("TexNoise"), N("ValToRGB"), N("TexCoord")
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 26, 8
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.30, 0.70
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.56, 0.53, 0.45, 1), (0.70, 0.67, 0.59, 1)
    ln(tc.outputs["Object"], ns.inputs["Vector"]), ln(ns.outputs["Fac"], rp.inputs[0]), ln(rp.outputs[0], df.inputs["Color"]), ln(rp.outputs[0], tl.inputs["Color"])
    mx.inputs[0].default_value = 0.62
    ln(df.outputs[0], mx.inputs[1]), ln(tl.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
    return m


def mats():
    m = dict(BT.mats())
    n, g = D.mat, Q.gloss
    cloth = lambda nm, a, b, sc=420, bu=0.30: n(nm, a, 0.95, b, sc, bu)    # noqa: E731
    wood = lambda nm, a, b, al, sc=1.0, bu=0.45: U._wood(nm, a, b, al, sc, bu)    # noqa: E731
    skin = (0.330, 0.168, 0.092)
    m.update(
        hemp=_a(cloth("g_hemp", (0.470, 0.430, 0.345), (0.375, 0.342, 0.272))), hempt=_a(cloth("g_hempt", (0.405, 0.372, 0.300), (0.325, 0.298, 0.240))), hempd=_a(cloth("g_hempd", (0.270, 0.240, 0.185), (0.205, 0.182, 0.140))),
        dongj=_a(cloth("g_dongj", (0.620, 0.600, 0.540), (0.560, 0.540, 0.485), 300, 0.12)), sock=_a(cloth("g_sock", (0.520, 0.495, 0.430), (0.440, 0.418, 0.360))),
        brist=_a(n("g_brist", (0.235, 0.118, 0.052), 0.65, (0.135, 0.064, 0.030), 700)), bristd=_a(n("g_bristd", (0.120, 0.058, 0.028), 0.7, (0.075, 0.036, 0.018), 700)), stalk=_a(g(n("g_stalk", (0.400, 0.285, 0.130), 0.5, (0.280, 0.190, 0.085), 40, 0.2), 0.45, 0.4)),
        twine=_a(n("g_twine", (0.500, 0.410, 0.260), 1.0, (0.350, 0.280, 0.170), 260, 0.6)), strawy=_a(n("g_strawy", (0.430, 0.330, 0.165), 0.9, (0.300, 0.225, 0.110), 160, 0.8)),
        dface=_a(grain(RU.skin("g_dface", skin, (0.205, 0.098, 0.052), (0.300, 0.105, 0.062), (0.100, 0.044, 0.026), 0.16))), dskin=_a(grain(n("g_dskin", skin, 0.52, (0.215, 0.104, 0.056), 60, 0.16))), dnail=_a(g(n("g_dnail", (0.440, 0.285, 0.190), 0.4), 0.35, 0.5)),
        diris=_glow(g(n("g_diris", (0.007, 0.030, 0.085), 0.2, (0.003, 0.012, 0.040), 60), 0.15, 0.8), (0.02, 0.22, 1.0), 0.03),
        myskin=_a(n("g_myskin", (0.470, 0.310, 0.215), 0.5, (0.395, 0.258, 0.178), 26, 0.06)),
        satr=_glow(cloth("g_satr", (0.560, 0.016, 0.018), (0.440, 0.011, 0.013), 240, 0.35), (1.0, 0.02, 0.02), 0.030), satb=_glow(cloth("g_satb", (0.018, 0.100, 0.520), (0.012, 0.072, 0.400), 240, 0.35), (0.02, 0.18, 1.0), 0.035),
        puff=_a(cloth("g_puff", (0.190, 0.215, 0.200), (0.150, 0.172, 0.160), 60, 0.10)), pack=_a(cloth("g_pack", (0.075, 0.080, 0.085), (0.052, 0.056, 0.060), 420, 0.5)), jeang=_a(cloth("g_jeang", (0.070, 0.090, 0.120), (0.050, 0.066, 0.090), 380, 0.3)),
        shoe_=_a(g(n("g_shoe", (0.330, 0.325, 0.310), 0.6, (0.270, 0.265, 0.252), 60, 0.2), 0.5, 0.4)), shoes_=_a(n("g_shoes", (0.420, 0.415, 0.400), 0.8)), hairn=_a(g(n("g_hairn", (0.016, 0.013, 0.012), 0.6, (0.009, 0.008, 0.008), 900), 0.52, 0.4)), hairw=_a(n("g_hairw", (0.340, 0.335, 0.325), 0.6, (0.225, 0.220, 0.215), 420)),
        navy=_a(cloth("g_navy", (0.030, 0.042, 0.070), (0.022, 0.031, 0.053))), shirtl=_a(cloth("g_shirtl", (0.500, 0.540, 0.580), (0.440, 0.476, 0.515))), glove=_a(cloth("g_glove", (0.680, 0.680, 0.660), (0.610, 0.610, 0.590), 300, 0.12)),
        earth=_a(earth()), rock_=_a(n("g_rock", (0.270, 0.268, 0.260), 0.9, (0.150, 0.150, 0.145), 5, 0.8)), blade=_a(n("g_blade", (0.300, 0.262, 0.150), 0.85, (0.190, 0.172, 0.095), 6)), plume=_a(n("g_plume", (0.690, 0.655, 0.590), 0.9, (0.560, 0.525, 0.465), 30)),
        bark=_a(n("g_bark", (0.170, 0.146, 0.120), 0.95, (0.072, 0.061, 0.050), 7, 1.2)), leafx=_a(n("g_leafx", (0.330, 0.225, 0.070), 0.8, (0.210, 0.135, 0.045), 3)),
        asph=_a(n("g_asph", (0.082, 0.083, 0.086), 0.85, (0.056, 0.057, 0.060), 46, 0.5)), linew=_a(n("g_linew", (0.480, 0.475, 0.450), 0.9, (0.300, 0.298, 0.285), 12, 0.2)), post_=_a(BI._metal(n("g_post", (0.330, 0.340, 0.345), 0.5, (0.250, 0.258, 0.262), 60, 0.2), 0.6)),
        busw=_a(g(n("g_busw", (0.560, 0.545, 0.490), 0.35, (0.520, 0.505, 0.455), 2), 0.28, 0.5)), busg=_a(g(n("g_busg", (0.045, 0.200, 0.120), 0.35, (0.038, 0.175, 0.105), 2), 0.28, 0.5)), busk=_a(g(n("g_busk", (0.024, 0.025, 0.027), 0.5, (0.016, 0.017, 0.018), 30, 0.1), 0.40, 0.5)),
        businn=n("g_businn", (0.420, 0.425, 0.410), 0.7, (0.370, 0.375, 0.362), 3), seatb=cloth("g_seatb", (0.055, 0.105, 0.130), (0.040, 0.080, 0.100), 200, 0.4), yell=g(n("g_yell", (0.620, 0.400, 0.030), 0.35), 0.30, 0.5), busf=n("g_busf", (0.110, 0.112, 0.115), 0.8, (0.080, 0.081, 0.084), 30, 0.2),
        tyre_=_a(n("g_tyre", (0.020, 0.020, 0.021), 0.9, (0.013, 0.013, 0.014), 60, 0.4)), rim_=_a(BI._metal(n("g_rim", (0.420, 0.420, 0.415), 0.4), 0.8)),
        doorw=wood("g_doorw", (0.250, 0.150, 0.080), (0.140, 0.080, 0.042), "z"), doorx=wood("g_doorx", (0.250, 0.150, 0.080), (0.140, 0.080, 0.042), "x"), maru=g(wood("g_maru", (0.330, 0.205, 0.110), (0.205, 0.120, 0.062), "y"), 0.34, 0.4), hanji=paperdoor(),
        wallp=n("g_wallp", (0.520, 0.500, 0.440), 0.95, (0.470, 0.450, 0.395), 16, 0.2),
    )
    m["glassb"] = ME._wet("g_glassb", (0.60, 0.72, 0.74), 0.10)
    m["ceilb"], m["ceilbk"] = V.emit("g_ceilb", (0.86, 0.95, 1.0), 2.2)
    m["headl"], m["headlk"] = V.emit("g_headl", (1.0, 0.95, 0.84), 6.0)
    m["dashl"], m["dashlk"] = V.emit("g_dashl", (0.35, 0.95, 0.75), 1.1)
    m["ridge"] = [_a(n(f"g_ridge{k}", (0.050, 0.062, 0.060), 1.0, (0.026, 0.034, 0.034), 0.05 + 0.03 * k, 0.0), q) for k, q in enumerate((0.0085, 0.0060, 0.0042))]
    m["fire"] = U._fire()
    m["fire"].name = "g_fire"
    next(q for q in m["fire"].node_tree.nodes if q.type == "EMISSION").inputs["Strength"].default_value = 2.6
    return m


# ---------------------------------------------------------------- strips of cloth
def _strip(name, P, Wd, m, par, thick=0.006):
    """A band along the points P; Wd: half width vector per point."""
    P, Wd = np.asarray(P, float), np.asarray(Wd, float)
    n = len(P)
    v = np.concatenate([P - Wd, P - Wd / 3, P + Wd / 3, P + Wd])
    f = [(k * n + j, k * n + j + 1, (k + 1) * n + j + 1, (k + 1) * n + j) for k in range(3) for j in range(n - 1)]
    o = E.solid(name, v, f, m, par)
    q = o.modifiers.new("t", "SOLIDIFY")
    q.thickness, q.offset = thick, 0.0
    return o


class Sash:
    """A wrestler's belt that hangs from a fist: one long loop of folded cotton. set(G, side, down, length, t)."""
    N = 60

    def __init__(self, name, mt):
        n = self.N
        f = [(k * n + j, k * n + j + 1, (k + 1) * n + j + 1, (k + 1) * n + j) for k in range(3) for j in range(n - 1)]
        self.o = E.solid(name, np.zeros((4 * n, 3)), f, mt, None)
        q = self.o.modifiers.new("t", "SOLIDIFY")
        q.thickness, q.offset = 0.009, 0.0
        self.set()

    def set(self, G=None, side=(1, 0, 0), front=(0, -1, 0), L=0.62, t=0.0, open_=0.055, w=0.034, seed=0.0):
        self.o.hide_render = self.o.hide_viewport = G is None
        if G is None:
            return
        G, X, Y = np.array(G, float), np.array(V3(side).normalized()), np.array(V3(front).normalized())
        u = np.linspace(0, 1, self.N)[:, None]
        z = np.sin(PI * u) ** 0.42
        sw = 0.030 * math.sin(1.7 * t + seed) * z ** 2
        P = G + X * (open_ * np.cos(PI * u) * (0.35 + 0.65 * z) + sw) - np.array((0, 0, 1.0)) * L * z + Y * (0.020 * np.sin(2 * PI * u) + 0.012 * z)
        tw = 0.55 * np.cos(PI * u) + 0.10 * np.sin(9 * u + seed)
        wd = (X * np.sin(tw) + Y * np.cos(tw)) * w * (0.62 + 0.38 * z)
        self.o.data.vertices.foreach_set("co", np.concatenate([P - wd, P - wd / 3 + X * 0.004, P + wd / 3 - X * 0.004, P + wd]).astype(np.float32).ravel())
        self.o.data.update()


def flat(sash, a, b, sag=0.05, w=0.036, bow=0.0):
    """The same belt pulled out between two fists, in front of him."""
    n = sash.N
    sash.o.hide_render = sash.o.hide_viewport = False
    u = np.linspace(0, 1, n)[:, None]
    a, b = np.array(a, float), np.array(b, float)
    P = a * (1 - u) + b * u - np.array((0, bow, sag)) * 4 * u * (1 - u)
    wd = np.repeat(np.array([(0, 0.004, w)]), n, 0) * (0.55 + 0.45 * np.sin(PI * u) ** 0.4)
    y = np.array((0, 0.006, 0))
    sash.o.data.vertices.foreach_set("co", np.concatenate([P - wd, P - wd / 3 - y, P + wd / 3 - y, P + wd]).astype(np.float32).ravel())
    sash.o.data.update()


# ---------------------------------------------------------------- him
class DokHead(RU.Head):
    """A big friendly face. His brows, his beard and what stands on his head are broom straw, tied with twine."""
    JAW = V3((0, -0.004, -0.020))

    def _brows(self, r, m, grey):
        L = []
        for s in (-1, 1):
            for _ in range(260):
                u = r.random()
                x, z = 0.0085 + 0.0400 * u, 0.0275 + 0.0075 * S(min(1, u * 1.25) * 1.75) + r.normal() * 0.0020
                p, _, _, _ = self.tree.ray_cast(V3((s * x, -0.3, z)), V3((0, 1, 0)))
                if p is None:
                    continue
                d = np.array((s * (0.45 + 0.55 * u), -0.55, 0.55 - 0.35 * u)) + r.normal(size=3) * 0.16
                d /= np.linalg.norm(d)
                q = np.linspace(0, 1, 5)[:, None]
                L.append(np.array(p) + d * 0.0150 * q + np.array((s * 0.0030, 0.0020, -0.0030)) * q ** 2)
        RU.strands(self.name + "_brow", L, 0.00055, m, self.head, 0.5)

    def _hair(self, r, m, grey):
        self.bun = V3((0, 0.03, 0.17))
        d3 = lambda a, e: np.array((S(a) * C(e), -C(a) * C(e), S(e)))    # noqa: E731
        line = lambda a: np.interp(abs(a), (0, 0.55, 0.95, 1.30, 1.62, 1.90, 2.3, 3.15), (0.74, 0.70, 0.46, 0.20, 0.10, -0.12, -0.34, -0.42))    # noqa: E731
        up = np.array((0, 0.20, 0.98))
        up /= np.linalg.norm(up)
        top = np.array(self.on(up, 0.0))
        knot = top + up * 0.036
        sx, sy = np.array((1.0, 0, 0)), np.cross(up, (1.0, 0, 0))
        L, Wd = [], []
        for i in range(3000):
            a = r.uniform(-PI, PI)
            lo = line(a)
            e = lo + (1.25 - lo) * r.random() ** 1.35
            d0 = d3(a, e)
            pts = []
            for u in np.linspace(0, 0.90, 8):
                d = d0 * (1 - u) + up * u
                pts.append(np.array(self.on(d / np.linalg.norm(d), 0.0014 + 0.0075 * S(PI * u))))
            b = math.atan2(d0 @ sy, d0 @ sx)
            q = 0.0175 * math.sqrt(r.random())
            side = sx * C(b) + sy * S(b)
            pts.append(knot + side * q - up * 0.010), pts.append(knot + side * q + up * 0.010)
            h, sp = r.uniform(0.120, 0.215), r.uniform(0.25, 1.0)
            jit = r.normal(size=3) * 0.010
            for u in (0.25, 0.5, 0.75, 1.0):
                pts.append(knot + up * (0.010 + h * u * (1 - 0.10 * sp * u)) + side * (q + 0.098 * sp * u ** 1.25) + jit * u - np.array((0, 0, 0.018)) * sp * u ** 3)
            L.append(pts), Wd.append(r.uniform(0.0006, 0.0011))
        self.hair = [RU.strands(self.name + "_hair", np.array(L), Wd, m, self.head, 0.25)]
        rows = [[tuple(self.on(d3(-PI + 2 * PI * i / 96, b), 0.0016 if j else 0.0)) for j, b in enumerate(np.linspace(line(-PI + 2 * PI * i / 96) + 0.03, PI / 2, 40))] for i in range(97)]
        self.hair.append(D.loft(self.name + "_cap", rows, m, self.head, cap=False, closed=False))
        self.knot, self.up, self.sx, self.sy = knot, up, sx, sy

    def teeth(self, m):
        super().teeth(m)
        for k in (-0.6, 0.0, 0.6):                              # the twine
            c = self.knot + self.up * 0.0085 * k
            self.hair.append(D.tube(self.name + "_tw", [V3(c + (self.sx * C(a) + self.sy * S(a)) * 0.0205) for a in np.linspace(0, 2 * PI, 25)], 0.0034, m["twine"], self.head))
        r, L, Wd = np.random.default_rng(77), [], []
        self.jaw = H.empty(self.name + "_jaw", self.head)
        tie = np.array((0, -0.108, -0.136))
        for i in range(3000):                                   # the beard: gathered under the chin, and it flares again
            a, e = r.normal() * 0.42, r.uniform(-1.02, -0.56)
            if abs(a) > 0.86 or (abs(a) < 0.34 and e > -0.66):
                continue
            p = np.array(self.on((S(a) * C(e), -C(a) * C(e), S(e)), 0.0006))
            b, q = math.atan2(p[1] - tie[1], p[0] - tie[0]) + r.normal() * 0.5, 0.0130 * math.sqrt(r.random())
            t0 = tie + np.array((C(b) * q, S(b) * q, 0.0))
            mid = (p + t0) / 2 + np.array((S(a) * 0.012, -0.012, -0.004))
            pts = [p * (1 - u) ** 2 + 2 * mid * u * (1 - u) + t0 * u * u for u in np.linspace(0, 1, 8)]
            h, sp, jit = r.uniform(0.060, 0.125), r.uniform(0.2, 1.0), r.normal(size=3) * 0.006
            pts += [t0 + np.array((C(b) * 0.052 * sp * u ** 1.2, S(b) * 0.026 * sp * u - 0.034 * u, -0.008 - h * u)) + jit * u for u in (0.2, 0.45, 0.7, 1.0)]
            L.append(pts), Wd.append(r.uniform(0.0005, 0.0009))
        # the skin under it is in its shade
        self.shade = D.loft(self.name + "_bsk", [[tuple(np.array(self.on((S(a) * C(e), -C(a) * C(e), S(e)), 0.0010))) for a in np.linspace(-0.62, 0.62, 40)] for e in np.linspace(-1.10, -0.700, 14)], m["bristd"], self.jaw, cap=False, closed=False)
        self.beard = RU.strands(self.name + "_beard", np.array(L), Wd, m["brist"], self.jaw, 0.25)
        for k in (0.0, 1.0):
            D.tube(self.name + "_twb", [V3(tie + np.array((C(a) * 0.0158, S(a) * 0.0158, -0.002 - 0.006 * k))) for a in np.linspace(0, 2 * PI, 25)], 0.0030, m["twine"], self.jaw)
        L = []
        for i in range(760):                                    # and the moustache
            s = r.choice((-1, 1))
            u = r.random()
            x = 0.003 + 0.030 * u
            p, _, _, _ = self.tree.ray_cast(V3((s * x, -0.3, -0.0395 - 0.004 * u + r.normal() * 0.0018)), V3((0, 1, 0)))
            if p is None:
                continue
            d = np.array((s * (0.75 + 0.35 * u), -0.42, -0.34 + 0.42 * u)) + r.normal(size=3) * 0.14
            d /= np.linalg.norm(d)
            q = np.linspace(0, 1, 5)[:, None]
            L.append(np.array(p) + d * r.uniform(0.016, 0.026) * q + np.array((0, 0.0030, 0.0050 * u)) * q ** 2)
        RU.strands(self.name + "_mou", np.array(L), 0.00050, m["brist"], self.head, 0.5)

    def set(self, yaw=0.0, nod=0.0, tilt=0.0, gaze=(0, 0), lids=1.0, jaw=0.0, smile=0.0):
        super().set(yaw, nod, tilt, gaze, lids, jaw, smile)
        if hasattr(self, "jaw"):
            self.jaw.matrix_local = tr(self.JAW) @ rot(0.17 * jaw, 4, "X") @ tr(-self.JAW)


class Big(BL.Gent):
    """The same bones with wider shoulders."""
    WIDE = 0.062

    def shoulder(self, T, i):
        return T @ V3(((-1, 1)[i] * (TI.SW + self.WIDE), 0.004, self.zs - 0.048))


BODY = [(0.672, 0.170, 0.150, -0.016), (0.676, 0.262, 0.236, -0.024), (0.720, 0.256, 0.230, -0.028), (0.79, 0.244, 0.220, -0.034), (0.85, 0.238, 0.216, -0.036), (0.91, 0.250, 0.230, -0.038), (1.00, 0.256, 0.222, -0.030), (1.10, 0.254, 0.196, -0.014),
        (1.18, 0.252, 0.170, -0.003), (1.235, 0.246, 0.150, 0.004), (1.268, 0.222, 0.130, 0.007), (1.298, 0.174, 0.110, 0.009), (1.320, 0.116, 0.092, 0.010), (1.336, 0.080, 0.080, 0.008)]
SQ = 0.86


def skinny(z, x, off=0.0, tab=BODY):
    """The front of the body at height z, x metres from the middle (-Y side)."""
    k = [q[0] for q in tab]
    w, d, y = (float(np.interp(z, k, [q[c] for q in tab])) for c in (1, 2, 3))
    ca = min(1.0, abs(x) / w) ** (1 / SQ)
    return y - (d * max(0.0, 1 - ca * ca) ** (SQ / 2) + off)


def ring(name, z0, z1, m, par, off=0.012, tab=BODY, folds=4, n=96):
    """A folded band round the body."""
    rows = []
    k = [q[0] for q in tab]
    for j in range(9):
        z = z0 + (z1 - z0) * j / 8
        w, d, y = (float(np.interp(z, k, [q[c] for q in tab])) for c in (1, 2, 3))
        o = off * (0.55 + 0.45 * S(PI * j / 8) ** 0.5) + 0.0035 * abs(S(PI * folds * j / 8))
        rows.append([(math.copysign(abs(C(a)) ** SQ, C(a)) * (w + o), y + math.copysign(abs(S(a)) ** SQ, S(a)) * (d + o), z + 0.006 * S(2 * a + 0.6)) for a in [2 * PI * i / n for i in range(n)]])
    return D.loft(name, rows, m, par, cap=False)


class Dok:
    """The man on the pass. pose(M, face, belt, **pose keywords); hide(). His right leg (-X in his own frame) is stuffed with straw."""
    KK = 1.30

    def __init__(self, m, name="dk"):
        k = self.KK
        mm = dict(m, skinm=m["dskin"], old=m["dskin"], shirtw=m["dongj"], band=m["twine"], brass=m["twine"], nail=m["dnail"], boot=m["sock"], sole=m["strawy"], teeth=m["ivory"])
        with BT.quick():
            g = self.g = Big(mm, name, k, "hemp", "hempt", "bhair", 0.0, seed=4, skirt=False)
        for o in list(g.head.children_recursive):
            bpy.data.objects.remove(o)
        for o in fam(g.root):
            if o.name.startswith(("l_coat", "l_collar", "l_button", "l_pocket", "l_seat")):
                bpy.data.objects.remove(o)
        TI._loft(name + "_body", TI.fine(BODY, 6), m["hemp"], g.root, 110, SQ, 0.040, 3)
        # the crossed front: the upper edge runs from his left shoulder down to his right side
        line = [(0.066, 1.322), (0.052, 1.270), (0.022, 1.200), (-0.018, 1.130), (-0.062, 1.065), (-0.104, 1.010), (-0.136, 0.960)]
        x, z = (np.interp(np.linspace(0, 6, 40), range(7), [q[c] for q in line]) for c in (0, 1))
        P = np.array([(a, skinny(b, a, 0.010), b) for a, b in zip(x, z)])
        t = np.gradient(P, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        N_ = np.cross(t, np.array([(0.35 * a / 0.25, -1.0, 0.0) for a in x]))
        N_ /= np.linalg.norm(N_, axis=1)[:, None]
        _strip(name + "_git", P, N_ * 0.030, m["hempd"], g.root, 0.008)
        _strip(name + "_dong", P[:19] + np.array((0, -0.006, 0)), N_[:19] * 0.014, m["dongj"], g.root, 0.006)
        x2, z2 = np.linspace(-0.066, 0.012, 16), np.linspace(1.322, 1.196, 16)
        P2 = np.array([(a, skinny(b, a, 0.004), b) for a, b in zip(x2, z2)])
        _strip(name + "_dong", P2, np.array([(0.012, -0.004, 0.008)] * 16), m["dongj"], g.root, 0.006)
        for q, (dx, L) in enumerate(((-0.012, 0.22), (0.016, 0.26))):    # the two ribbons that close it
            u = np.linspace(0, 1, 22)
            P3 = np.array([(-0.100 + dx * (1 + 2.0 * a) + 0.006 * S(5 * a), skinny(1.030 - L * a, -0.100 + dx, 0.022 + 0.006 * S(7 * a)), 1.030 - L * a) for a in u])
            _strip(name + "_gor", P3, np.array([(0.015, 0, 0.002)] * 22), m["hempd"], g.root, 0.004)
        bx(name + "_knot", (-0.100, skinny(1.032, -0.100, 0.022), 1.034), (0.042, 0.022, 0.030), m["hempd"], g.root, 0.010)
        # wide sleeves, rolled above the wrist
        for i, (u_, f_) in enumerate(g.arms):
            for e in (u_, f_):
                for o in fam(e):
                    if o.type == "MESH" and o.name.startswith("h_sleeve"):
                        bpy.data.objects.remove(o)
            TI._loft(name + "_slu", TI.fine([(0.066, 0.012, 0.012, 0), (0.060, 0.034, 0.036, 0), (0.046, 0.054, 0.058, 0), (0.024, 0.073, 0.077, 0), (-0.010, 0.086, 0.090, 0), (-0.06, 0.092, 0.096, 0), (-0.16, 0.094, 0.098, 0), (-0.258, 0.096, 0.100, 0), (-0.290, 0.086, 0.090, 0), (-0.312, 0.050, 0.052, 0)]), m["hemp"], u_, 48, 1.0, 0.07, 5 + i)
            TI._loft(name + "_slf", TI.fine([(0.052, 0.050, 0.052, 0), (0.030, 0.086, 0.090, 0), (0.0, 0.097, 0.101, 0), (-0.06, 0.104, 0.108, 0), (-0.115, 0.104, 0.110, 0.004), (-0.128, 0.108, 0.114, 0.004), (-0.150, 0.104, 0.110, 0.004), (-0.152, 0.090, 0.096, 0.004), (-0.10, 0.080, 0.086, 0.002)]), m["hemp"], f_, 48, 1.0, 0.08, 7 + i)
            D.loft(name + "_fore", [[(C(a) * q, S(a) * q, z_) for a in [2 * PI * j / 28 for j in range(28)]] for z_, q in ((-0.02, 0.040), (-0.10, 0.046), (-0.17, 0.041), (-0.225, 0.033), (-0.258, 0.030))], m["dskin"], f_)
        # baggy trousers tied at the ankle
        TI._loft(name + "_hip", TI.fine([(0.600, 0.120, 0.110, 0.0), (0.610, 0.180, 0.160, 0.0), (0.66, 0.208, 0.182, -0.006), (0.72, 0.226, 0.196, -0.014), (0.78, 0.236, 0.206, -0.024)]), m["hempt"], g.root, 90, 0.9, 0.03, 8)
        for i, (th, sh, ft) in enumerate(g.leg):
            for e in (th, sh):
                for o in fam(e):
                    if o.type == "MESH":
                        bpy.data.objects.remove(o)
            TI._loft(name + "_th", TI.fine([(0.060, 0.070, 0.070, 0), (0.040, 0.108, 0.112, 0), (-0.05, 0.126, 0.130, 0), (-0.20, 0.124, 0.128, 0), (-0.33, 0.120, 0.124, 0), (-0.40, 0.119, 0.123, 0), (-0.455, 0.104, 0.108, 0), (-0.470, 0.070, 0.074, 0)]), m["hempt"], th, 56, 1.0, 0.085, 9 + i)
            TI._loft(name + "_shi", TI.fine([(0.070, 0.060, 0.064, 0), (0.040, 0.092, 0.097, 0), (0.0, 0.106, 0.110, 0), (-0.09, 0.117, 0.121, 0.004), (-0.19, 0.113, 0.117, 0.006), (-0.262, 0.088, 0.092, 0.006), (-0.286, 0.060, 0.065, 0.005), (-0.300, 0.056, 0.062, 0.005), (-0.318, 0.066, 0.072, 0.005), (-0.320, 0.056, 0.060, 0.005)]), m["hempt"], sh, 56, 1.0, 0.085, 11 + i)
            D.loft(name + "_tie", [[(C(a) * (0.0600 + 0.0045 * S(PI * j / 6)), 0.005 + S(a) * (0.0655 + 0.0045 * S(PI * j / 6)), -0.278 - 0.026 * j / 6) for a in [2 * PI * q / 40 for q in range(40)]] for j in range(7)], m["hempd"], sh, cap=False)
            D.loft(name + "_ank", [[(C(a) * q, 0.005 + S(a) * q * 1.08, z_) for a in [2 * PI * j / 28 for j in range(28)]] for z_, q in ((-0.300, 0.050), (-0.34, 0.046), (-0.400, 0.043))], m["sock"], sh)
            for a_ in (0.055, 0.105):                           # the straw shoe: a woven rim and two cords over the foot
                D.tube(name + "_cord", [V3((0.050 * C(q), -a_ - 0.030 * S(q) * 0.2, -TI.FT + 0.024 + (0.062 if a_ < 0.08 else 0.046) * S(q))) for q in np.linspace(0, PI, 13)], 0.0060, m["strawy"], ft)
            D.tube(name + "_rim", [V3((0.050 * C(q) * (1 - 0.18 * S(q)), -0.066 + 0.140 * S(q) * (1.0 if S(q) > 0 else 1.02), -TI.FT + 0.026)) for q in np.linspace(0, 2 * PI, 37)], 0.0080, m["strawy"], ft)
        r, P = np.random.default_rng(12), []
        for q in range(560):                                    # what sticks out of his right trouser leg
            a, L = r.uniform(0, 2 * PI), r.uniform(0.070, 0.190)
            d = np.array((C(a) * r.uniform(0.25, 0.95), S(a) * r.uniform(0.25, 0.95), -1.0))
            d /= np.linalg.norm(d)
            p0 = np.array((C(a) * 0.050, 0.005 + S(a) * 0.054, -0.296))
            u = np.linspace(0, 1, 6)[:, None]
            P.append(p0 + d * L * u + np.array((0, 0, -0.012)) * u ** 2 + r.normal(size=3) * 0.004 * u)
        self.straw = E.ribbons(name + "_straw", np.array(P), 0.00210 * (1 - 0.4 * np.linspace(0, 1, 6)), m["brist"], g.leg[0][1])
        self.straw.name = name + "_strawleg"
        # his belt: round the belly, round the thigh, and the piece between

        def warp(v):
            for at, by, rr in (((0.060, -0.050, -0.055), (0.012, -0.003, -0.003), 0.034), ((0.0, -0.105, -0.026), (0, -0.007, -0.001), 0.019), ((0.012, -0.096, -0.030), (0.005, -0.001, 0.0), 0.012), ((0.046, -0.075, -0.020), (0.004, -0.006, 0.003), 0.022)):
                v = SO.bump(v, at, by, rr)
            return v
        self.h = SO.warped(warp, DokHead, name + "_h", "gramps", dict(mm), m["dface"], None, m["diris"], m["brist"], 4, False, True)
        SO.neckless(self.h, -0.170)
        self.at = V3((0, -0.020, g.zs + 0.196))
        self.sat = [ring(name + "_sat", 0.846, 0.898, m["satb"], g.root, 0.018), ring(name + "_sat2", 0.800, 0.838, m["satb"], g.root, 0.013)]
        self.sat.append(D.loft(name + "_satt", [[(C(a) * (0.128 + 0.006 * S(PI * j / 6)), S(a) * (0.132 + 0.006 * S(PI * j / 6)), -0.060 - 0.040 * j / 6 + 0.020 * C(a)) for a in [2 * PI * q / 48 for q in range(48)]] for j in range(7)], m["satb"], g.leg[0][0], cap=False))
        self.eye = V3((0, 0, 2.1))
        self.hide()

    def hide(self):
        self.g.hide()
        self.h.root.matrix_world = FAR

    def objs(self):
        return self.g.parts() + [o for o in fam(self.h.root) if o.type != "EMPTY"]

    def pose(self, M, face=None, belt=True, **kw):
        kw.setdefault("feet", ((-0.150, 0.01, 0, 0), (0.150, -0.02, 0, 0)))
        kw.setdefault("knees", (0.16, 0.16))
        self.g.pose(M, **kw)
        self.h.root.matrix_world = self.g.T @ tr(self.at) @ Matrix.Diagonal((1.34, 1.24, 1.17, 1))
        self.h.set(**dict(dict(nod=0.0, lids=0.95, smile=0.5), **(face or {})))
        show(self.sat, belt)
        bpy.context.view_layer.update()
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))


# ---------------------------------------------------------------- me, and the man who drives the bus
class NaHead(BT.Cabeca):
    """Short black hair that grows round from the crown and falls over the forehead."""

    def _hair(self, r, m, grey):
        self.bun = V3((0, 0.1, 0))
        c = V3(RU.SKULL)
        line = lambda a: np.interp(abs(a), (0, 0.55, 0.85, 1.10, 1.34, 1.62, 1.86, 2.2, 3.15), (0.70, 0.66, 0.50, 0.16, 0.08, 0.34, 0.02, -0.36, -0.50))    # noqa: E731
        d3 = lambda a, e: np.array((S(a) * C(e), -C(a) * C(e), S(e)))    # noqa: E731
        whorl = V3(self.on((0.10, 0.46, 0.88), 0.0))
        L, Wd = [], []
        cl = r.uniform(-PI, PI, 210)
        for i in range(10500):
            q = int(r.integers(210))
            a = (cl[q] + r.normal() * 0.040 + PI) % (2 * PI) - PI
            lo = line(a)
            e = lo + (1.50 - lo) * r.random() ** 1.10
            p = V3(self.on(d3(a, e), 0.0010))
            front = max(0.0, C(a)) * ease(e, 0.45, 1.0)
            ln = (0.017 + (0.034 + 0.016 * S(q * 2.7)) * front + 0.016 * ease(e, 0.5, 1.0)) * r.uniform(0.70, 1.15)
            tw, pts, x = 0.62 * S(q * 1.9), [], p.copy()
            for j in range(9):
                u = j / 8
                gg, n_, _, _ = self.tree.find_nearest(x)
                if n_.dot(gg - c) < 0:
                    n_ = -n_
                y = gg + n_ * (0.0012 + (0.0060 + 0.0110 * front) * S(PI * min(1, u * 0.80 + 0.10)) * (0.5 + 0.5 * ((q * 7) % 10) / 10))
                pts.append(tuple(y))
                go = (gg - whorl) + V3((0.085 * front, 0, -0.030))
                go = (go - n_ * go.dot(n_)).normalized()
                go = (go + n_.cross(go) * tw).normalized()
                x = y + go * (ln / 8)
            L.append(pts), Wd.append(r.uniform(0.0005, 0.0010))
        self.hair = [RU.strands(self.name + "_hair", np.array(L), Wd, m, self.head, 0.45)]
        rows = [[tuple(self.on(d3(-PI + 2 * PI * i / 96, b), 0.0018 if j else 0.0)) for j, b in enumerate(np.linspace(line(-PI + 2 * PI * i / 96) + 0.03, PI / 2, 40))] for i in range(97)]
        self.hair.append(D.loft(self.name + "_cap", rows, m, self.head, cap=False, closed=False))


class Na(BT.Homem):
    """Me: a padded jacket, a small backpack, a red belt when it is time for that. face=None hides the head (then the camera is it)."""

    def __init__(self, m):
        was, BT.Cabeca = BT.Cabeca, NaHead
        super().__init__(dict(m, p_wh=m["puff"], leath=m["shoe_"]), "na", 1.06, (0.470, 0.310, 0.215), "puff", "jeang", "hairn", "deacon", (((0.0, -0.105, -0.030), (0, 0.004, 0.0), 0.016), ((0.050, -0.060, -0.030), (0.004, -0.001, 0.0), 0.026)), seed=5)
        BT.Cabeca = was
        g = self.g
        for o in fam(g.root):
            if o.name.startswith(("l_coat", "l_button", "l_pocket", "l_collar", "na_sh")):
                bpy.data.objects.remove(o)
        zz = np.linspace(0.760, 1.300, 90)
        tab = [(0.755, 0.150, 0.110, 0), (0.760, 0.184, 0.146, 0), (0.86, 0.200, 0.160, 0), (1.00, 0.202, 0.160, 0), (1.14, 0.214, 0.156, 0), (1.21, 0.218, 0.146, 0.002), (1.250, 0.196, 0.124, 0.005), (1.280, 0.140, 0.100, 0.006), (1.304, 0.088, 0.086, 0.006)]
        f = lambda z, c: float(np.interp(z, [q[0] for q in tab], [q[c] for q in tab]))    # noqa: E731
        rows = []
        for z in zz:
            q = 1 + 0.045 * (abs(S(PI * (z - 0.76) / 0.075)) ** 0.5 - 0.6)
            rows.append((z, f(z, 1) * q, f(z, 2) * q, f(z, 3)))
        TI._loft("na_puff", rows, m["puff"], g.root, 90, 0.9, 0.018, 5)
        for s in (-1, 1):
            D.loft("na_shp", [[(s * 0.166 + 0.070 * S(PI * j / 12) * C(a), 0.004 + 0.072 * S(PI * j / 12) * S(a), g.zs - 0.066 - 0.060 * C(PI * j / 12)) for a in [2 * PI * i / 32 for i in range(32)]] for j in range(1, 12)], m["puff"], g.root)
        D.loft("na_col", [[(C(a) * q, 0.008 + S(a) * q * 0.98, z) for a in [2 * PI * i / 48 for i in range(48)]] for q, z in ((0.078, 1.262), (0.096, 1.285), (0.092, 1.318), (0.090, 1.352), (0.086, 1.366), (0.078, 1.366), (0.074, 1.300))], m["puff"], g.root, cap=False)
        self.bag = [TI._loft("na_bag", TI.fine([(0.800, 0.090, 0.050, 0.225), (0.806, 0.130, 0.078, 0.225), (0.90, 0.142, 0.092, 0.232), (1.05, 0.140, 0.086, 0.228), (1.20, 0.128, 0.068, 0.212), (1.250, 0.100, 0.046, 0.200), (1.256, 0.060, 0.024, 0.200)]), m["pack"], g.root, 70, 0.6, 0.03, 2)]
        self.bag.append(TI._loft("na_bagp", TI.fine([(0.830, 0.080, 0.020, 0.316), (0.834, 0.098, 0.032, 0.316), (0.94, 0.100, 0.036, 0.320), (1.000, 0.092, 0.024, 0.312), (1.004, 0.060, 0.010, 0.312)]), m["pack"], g.root, 50, 0.6, 0.03, 4))
        T_ = tab
        self.sat = [ring("na_sat", 0.812, 0.858, m["satr"], g.root, 0.020, T_), ring("na_sat2", 0.774, 0.806, m["satr"], g.root, 0.015, T_)]
        self.sat.append(D.loft("na_satt", [[(C(a) * (0.092 + 0.006 * S(PI * j / 6)), S(a) * (0.102 + 0.006 * S(PI * j / 6)), -0.050 - 0.036 * j / 6 + 0.014 * C(a)) for a in [2 * PI * q / 48 for q in range(48)]] for j in range(7)], m["satr"], g.leg[0][0], cap=False))

    def pose(self, M, face=None, belt=False, bag=True, head=True, **kw):
        super().pose(M, face, None, **kw)
        if not head:
            self.h.root.matrix_world = FAR
        show(self.sat, belt), show(self.bag, bag)
        show([o for o in fam(self.g.root) if o.name.startswith("na_col")], head)


class Gisa(BT.Homem):
    """The driver of the last bus: sixty, a navy cardigan, white gloves."""

    def __init__(self, m):
        super().__init__(dict(m, p_wh=m["shirtl"], leath=m["busk"]), "gs", 1.05, (0.350, 0.212, 0.138), "navy", "navy", "hairw", "gramps", (((0.0, -0.105, -0.030), (0, 0.003, 0.0), 0.016), ((0.052, -0.055, -0.050), (0.004, 0.0, 0.0), 0.026)), seed=9)
        for h in self.g.hands:
            for o in fam(h.root):
                if o.type == "MESH":
                    for k in range(len(o.data.materials)):
                        o.data.materials[k] = m["glove"]
        for o in list(self.g.root.children_recursive):          # his shoulders slope: the caps go down into the sleeves
            if o.name.startswith("gs_sh"):
                for v in o.data.vertices:
                    s_ = 1 if v.co.x > 0 else -1
                    c_ = V3((s_ * 0.172, 0.004, self.g.zs - 0.050))
                    v.co = c_ + (v.co - c_) * 0.83 + V3((-s_ * 0.014, 0, -0.012))
        for i in (0, 1):
            f_ = self.g.arms[i][1]
            D.loft("gs_cuff", [[(C(a) * q, S(a) * q, z) for a in [2 * PI * j / 32 for j in range(32)]] for z, q in ((-0.215, 0.036), (-0.222, 0.041), (-0.262, 0.040), (-0.268, 0.034))], m["glove"], f_)

    def pose(self, M, face=None, **kw):
        super().pose(M, face, None, **kw)


# ---------------------------------------------------------------- the broom
class Broom:
    """An old sorghum broom, short handled. Origin where the twine is, handle +Z, straw -Z. One side of it is broken off: the side at -X."""

    def __init__(self, m, name="g_broom"):
        e = self.root = H.empty(name)
        r, P = np.random.default_rng(3), []
        for i in range(64):                                     # the handle: a bundle of stalks
            a, q = r.uniform(0, 2 * PI), 0.0205 * math.sqrt(r.random())
            top = 0.330 + r.uniform(-0.012, 0.012)
            u = np.linspace(0, 1, 6)
            P = [V3((C(a) * q * (1 + 0.25 * v), S(a) * q * (1 + 0.25 * v), -0.05 + (top + 0.05) * v)) for v in u]
            D.tube(name + "_st", P, 0.0040, m["stalk"], e)
        for z, w in ((0.300, 5), (0.205, 4), (0.105, 4), (0.012, 9)):
            for k in range(w):
                q = 0.0268 + (0.004 if z < 0.05 else 0.0)
                D.tube(name + "_tw", [V3((C(a) * q, S(a) * q, z - 0.0052 * k + 0.0015 * S(a))) for a in np.linspace(0, 2 * PI, 25)], 0.0030, m["twine"], e)
        n, L = 4200, []
        for i in range(n):
            x0 = r.uniform(-1, 1)
            y0 = r.normal() * 0.42
            q = np.array((x0 * 0.0215, np.clip(y0, -1, 1) * 0.0195, -0.02))
            ln = r.uniform(0.40, 0.47) * (1 - 0.05 * x0 * x0)
            if x0 < -0.18:                                      # broken, years ago
                ln *= 0.40 + 0.16 * r.random() + 0.30 * max(0.0, (x0 + 0.42) / 0.24)
            end = q + np.array((x0 * 0.185 + r.normal() * 0.010, np.clip(y0, -1.4, 1.4) * 0.034 - 0.03, -ln))
            mid = q + np.array((x0 * 0.050, np.clip(y0, -1.4, 1.4) * 0.024, -ln * 0.42))
            u = np.linspace(0, 1, 9)[:, None]
            L.append(q * (1 - u) ** 2 + 2 * mid * u * (1 - u) + end * u * u + r.normal(size=3) * 0.005 * u ** 2)
        E.ribbons(name + "_br", np.array(L), 0.00125 * (1 - 0.45 * np.linspace(0, 1, 9)), m["brist"], e)
        for k, z in enumerate((-0.085, -0.140)):                # sewn flat with two rows of thread
            w = 0.045 + 0.055 * k
            D.tube(name + "_tw", [V3((C(a) * w, S(a) * (0.0215 + 0.003 * k), z)) for a in np.linspace(0, 2 * PI, 41)], 0.0024, m["twine"], e)
        self.hide()

    def objs(self):
        return [o for o in fam(self.root) if o.type != "EMPTY"]

    def set(self, M):
        self.root.matrix_world = M

    def hide(self):
        self.root.matrix_world = FAR


# ---------------------------------------------------------------- the pass
def px(y):
    """The middle of the path."""
    return 1.35 * np.sin((np.asarray(y, float) - 1.6) * 0.125) * np.clip(np.abs(np.asarray(y, float) - 1.6) / 6.0, 0, 1)


def gz(x, y):
    """How high the ground is. The pass itself is level; it climbs from -Y and goes down again after it."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    lo = np.maximum(0, -3.0 - y)
    hi = np.maximum(0, y - 10.0)
    z = -0.17 * lo ** 2 / (lo + 2.5) - 0.12 * hi ** 2 / (hi + 4.0)
    d = np.abs(x - px(y))
    b = np.clip(d - 1.55, 0, 7)
    return z + 0.55 * (1 - np.exp(-b / 2.2)) + 0.05 * b


def ngz(x, y):
    return float(gz(x, y))


def susuki(rng, m, tall=1.0):
    """One clump of silver grass: long blades that hang over, stems with a silver plume that all lean one way."""
    v, f, mi = [], [], []

    def rib(P, w, k):
        b = len(v)
        sd = (P[-1] - P[0]).cross(V3((rng.gauss(0, 1), rng.gauss(0, 1), 0.2))).normalized()
        for j, p in enumerate(P):
            u = j / (len(P) - 1)
            q = sd * w * (1 - 0.85 * u ** 2)
            v.append(tuple(p - q)), v.append(tuple(p + q))
        for j in range(len(P) - 1):
            f.append((b + 2 * j, b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2)), mi.append(k)
    for _ in range(26):
        a, L, o = rng.uniform(0, 6.283), rng.uniform(0.75, 1.30) * tall, rng.uniform(0.30, 0.75)
        d = V3((C(a), S(a), 0))
        p0 = V3((rng.gauss(0, 0.06), rng.gauss(0, 0.06), -0.05))
        rib([p0 + d * L * o * u ** 1.7 * 0.8 + V3((0, 0, L * (u - 0.42 * o * u ** 3))) for u in [i / 7 for i in range(8)]], 0.0070, 0)
    for _ in range(5):
        a, L = rng.gauss(0.5, 0.5), rng.uniform(1.25, 1.75) * tall
        d = V3((C(a), S(a), 0)) * rng.uniform(0.10, 0.26)
        p0 = V3((rng.gauss(0, 0.05), rng.gauss(0, 0.05), -0.05))
        st = lambda u: p0 + d * L * u ** 1.8 + V3((0, 0, L * u))    # noqa: E731
        rib([st(u) for u in [i / 6 for i in range(7)]], 0.0042, 0)
        for _ in range(62):                                     # the plume
            u = rng.uniform(0.83, 1.0)
            q, s = st(u), rng.uniform(0.13, 0.26) * (1.35 - 0.6 * (u - 0.83) / 0.17)
            w = V3((0.75 + rng.gauss(0, 0.30), 0.35 + rng.gauss(0, 0.30), rng.uniform(0.35, 1.15))).normalized()
            rib([q + w * s * t + V3((0.10, 0.05, -0.16)) * s * t * t * 2 for t in (0, 0.33, 0.66, 1.0)], 0.0048, 1)
    me = bpy.data.meshes.new("g_susuki")
    me.from_pydata(v, [], f)
    me.materials.append(m["blade"]), me.materials.append(m["plume"])
    me.polygons.foreach_set("material_index", mi)
    me.update()
    return me


def hills(m, name="g_hill"):
    """Three rings of mountains round wherever this is put."""
    e = H.empty(name)
    for k, (R, h0, h1) in enumerate(((95, 9, 24), (180, 26, 56), (330, 62, 104))):
        n, rows = 220, []
        for j in range(9):
            u = j / 8
            row = []
            for i in range(n):
                a = 2 * PI * i / n
                q = noise.fractal(V3((C(a) * (1.7 + k), S(a) * (1.7 + k), 3.1 * k)), 1.0, 2.1, 4)
                q2 = noise.noise(V3((C(a) * 1.1, S(a) * 1.1, 7.7 * k + 2)))
                top = h0 + (h1 - h0) * min(1.0, max(0.0, 0.55 + 0.75 * q2 + 0.42 * q))
                rr = R * (0.72 + 0.28 * u) * (1 + 0.03 * noise.noise(V3((C(a) * 6, S(a) * 6, u * 2 + k))))
                row.append((C(a) * rr, S(a) * rr, -14 + (top + 14) * u ** 0.85 * (1 + 0.05 * noise.noise(V3((C(a) * 14, S(a) * 14, u * 3))))))
            rows.append(row)
        o = D.loft(f"{name}{k}", rows, m["ridge"][k], e, cap=False)
        o.visible_shadow = False
    return e


def trunk(z, a):
    """The radius of the old tree at height z, in direction a."""
    r = 0.50 + 0.42 * math.exp(-max(0.0, z) / 0.22) * (0.55 + 0.45 * S(5 * a + 0.8)) - 0.030 * z
    return r * (1 + 0.075 * noise.noise(V3((C(a) * 1.9, S(a) * 1.9, z * 1.3))) + 0.030 * noise.noise(V3((C(a) * 6, S(a) * 6, z * 2.6))))


class Pass:
    """The top of the mountain: path, grass, tree, a heap of stones that everybody who passes adds one to."""

    def __init__(self, m, rng, sc):
        e = self.root = H.empty("g_pass")
        far = np.concatenate([np.linspace(-30, -6, 34), np.linspace(-5.7, -1.8, 28), np.linspace(-1.70, 1.70, 205), np.linspace(1.8, 5.7, 28), np.linspace(6, 30, 34)])
        ys = np.concatenate([np.linspace(-34, -10, 60), np.linspace(-9.8, -0.6, 70), np.linspace(-0.5, 7.0, 440), np.linspace(7.1, 11, 30), np.linspace(11.4, 40, 50)])
        X, Y = np.meshgrid(far, ys)
        X = X + px(Y)
        x, y = X.ravel(), Y.ravel()
        d = np.abs(x - px(y))
        nz = V.nz(x, y, 0.55, 3)
        edge = 1.28 + 0.34 * nz + 0.10 * V.nz(x, y, 2.6, 5)
        road = np.clip((edge - d) / 0.30 + 0.5, 0, 1)
        z = gz(x, y) + 0.055 * nz * (1 - 0.75 * road) + 0.022 * V.nz(x, y, 2.4, 9) + 0.007 * V.nz(x, y, 9.0, 4) * road
        z -= 0.030 * road * np.exp(-((d - 0.45) / 0.26) ** 2)
        nx, ny = len(far), len(ys)
        i = np.arange(nx * ny).reshape(ny, nx)
        fc = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        o = self.ground = E.solid("g_ground", np.stack([x, y, z], 1), fc, m["earth"], e)
        o.data.attributes.new("road", "FLOAT", "POINT").data.foreach_set("value", road.astype(np.float32))
        self.base = z.copy()
        self.xy = np.stack([x, y], 1)
        self.grass = []
        for k in range(3):
            me = susuki(random.Random(20 + k), m, (1.0, 0.86, 1.14)[k])
            sp = []
            while len(sp) < 820:
                a, b = rng.uniform(-24, 24), rng.uniform(-33, 34)
                q = abs(a - float(px(b)))
                if q < 1.95 + 0.5 * rng.random() or rng.random() < (q - 3) / 26 or math.hypot(a - TREE[0], b - TREE[1]) < 2.5 or (abs(b - 2.0) < 4.5 and q < 2.6):
                    continue
                if 2.0 < b < 9.0 and -5.4 < a < 0 or -1.2 < b < 6.4 and 0 < a < 7.0:
                    continue
                sp.append((a, b, ngz(a, b) - 0.02, rng.uniform(0.78, 1.16), rng.gauss(0, 0.5)))
            p = W.scatter(f"g_grass{k}", me, sp)
            p.parent = e
            self.grass.append(next(o for o in p.children))
        low = D.tuft(random.Random(4), m["blade"], 34, 0.26, 0.55)
        sp = []
        while len(sp) < 900:
            b = rng.uniform(-26, 20)
            a = float(px(b)) + rng.choice((-1, 1)) * (1.35 + abs(rng.gauss(0, 0.42)))
            if math.hypot(a - TREE[0], b - TREE[1]) > 0.9:
                sp.append((a, b, ngz(a, b) - 0.01, rng.uniform(0.6, 1.25), rng.uniform(0, 6.28)))
        W.scatter("g_low", low, sp).parent = e
        t = self.tree = H.empty("g_tree", e, (TREE[0], TREE[1], ngz(*TREE) - 0.05))
        rows = [[(C(a) * trunk(z_, a), S(a) * trunk(z_, a), z_) for a in [2 * PI * q / 120 for q in range(120)]] for z_ in np.linspace(-0.3, 2.9, 70)]
        D.loft("g_trunk", rows, m["bark"], t)
        o = bpy.data.objects.new("g_crown", RA.oak(random.Random(11), m, 10.5, 6.4, 15000))
        o.parent = t
        sc.collection.objects.link(o)
        for q in range(46):                                     # one stone from everybody who has crossed
            u = rng.random()
            a, r_ = rng.uniform(0, 6.28), 0.62 * (1 - u) ** 0.8 * rng.random() ** 0.5
            s = rng.uniform(0.07, 0.15) * (1.15 - 0.4 * u)
            st = bpy.data.objects.new("g_cairn", D.rock_mesh(rng, m["rock_"], 0.7))
            sc.collection.objects.link(st)
            st.parent, st.location, st.scale, st.rotation_euler = e, (-1.75 + C(a) * r_, 7.55 + S(a) * r_, ngz(-1.75, 7.55) + 0.02 + 0.78 * u), (s, s, s * 0.72), (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), a)
        st = self.boulder = bpy.data.objects.new("g_boulder", D.rock_mesh(random.Random(9), m["rock_"], 0.7))
        sc.collection.objects.link(st)
        st.parent, st.scale = e, (0.74, 0.60, 0.62)
        st.location = (float(px(-9.4)) + 0.10, -9.4, ngz(px(-9.4), -9.4) + 0.14)
        self.marks = []
        self.objs = [o for o in fam(e) if o.type != "EMPTY"]
        self.on = True

    def set(self, on, t=0.0):
        if on != self.on:
            show(self.objs, on)
            self.on = on
        if on:
            for k, o in enumerate(self.grass):
                w = 1.1 * t + 2.1 * k
                o.rotation_euler = (0.030 * S(w) + 0.012 * S(2.7 * w), 0.045 + 0.036 * S(0.83 * w + 1) + 0.014 * S(2.3 * w), 0)

    def sweep(self, spots=(), feet=()):
        """Marks in the sand. spots: (x, y, turn, length) where a broom has gone; feet: (x, y, turn) where a foot has stood."""
        key = (tuple(spots), tuple(feet))
        if key == getattr(self, "key", None):
            return
        self.key = key
        z, P = self.base.copy(), self.xy
        for x, y, a, L in spots:
            q = P - (x, y)
            u, v = q[:, 0] * S(a) - q[:, 1] * C(a), q[:, 0] * C(a) + q[:, 1] * S(a)
            w = np.clip(1 - (v / (0.13 + 0.17 * np.clip(u / L, 0, 1))) ** 4, 0, 1) * np.clip(u / 0.06, 0, 1) * np.clip((L - u) / 0.08, 0, 1)
            z += w * (0.0125 * np.sin(v * 128 / (1 + 0.8 * np.clip(u / L, 0, 1)) + 1.1 * np.sin(9 * u)) - 0.008)
        for x, y, a in feet:
            q = P - (x, y)
            u, v = q[:, 0] * S(a) - q[:, 1] * C(a), q[:, 0] * C(a) + q[:, 1] * S(a)
            r = np.hypot(u / 0.17, v / 0.068)
            z += -0.030 * np.clip(1.15 - r, 0, 1) ** 0.5 * (r < 1.15) + 0.008 * np.exp(-((r - 1.35) / 0.18) ** 2)
        self.ground.data.vertices.foreach_set("co", np.column_stack([P, z]).astype(np.float32).ravel())
        self.ground.data.update()


class Bound:
    """What goes round the tree: a turn of blue cotton, with a knot. set(True, z)."""

    def __init__(self, m, par):
        self.e = H.empty("g_bound", par)
        self.m = m
        self.o = {}

    def set(self, z=None, hold=0.0, on=True):
        """z: how high on the trunk; hold: how far it stands off on the side of the path (something is tied in it)."""
        key = None if z is None else (round(z, 3), round(hold, 3))
        for k, o in self.o.items():
            show(o, k == key)
        if key is None or key in self.o:
            return
        rows = []
        for j in range(9):
            zz = z - 0.036 + 0.072 * j / 8
            row = []
            for i in range(140):
                a = 2 * PI * i / 140
                d = abs((a - 1.55 * PI + PI) % (2 * PI) - PI)       # the side towards the path and the camera
                r = trunk(zz, a) + 0.014 + 0.004 * abs(S(PI * 4 * j / 8)) + hold * max(0.0, 1 - (d / 0.62) ** 2) ** 0.5
                row.append((C(a) * r, S(a) * r, zz + 0.012 * S(2 * a)))
            rows.append(row)
        o = [D.loft("g_boundr", rows, self.m["satb"], self.e, cap=False)]
        a = 1.55 * PI + 0.52
        r = trunk(z, a) + 0.030 + hold * 0.5
        c = V3((C(a) * r, S(a) * r, z))
        o.append(bx("g_boundk", tuple(c), (0.085, 0.050, 0.070), self.m["satb"], self.e, 0.020, (0, 0, a + PI / 2)))
        for s in (-1, 1):
            u = np.linspace(0, 1, 24)
            P = np.array([c + V3((-S(a), C(a), 0)) * (0.045 * s * q ** 0.7) + V3((C(a), S(a), 0)) * (0.020 * S(PI * q)) - V3((0, 0, 0.34 * q)) for q in u])
            o.append(_strip("g_boundt", P, np.array([V3((-S(a), C(a), 0)) * 0.032 + V3((C(a), S(a), 0)) * 0.012 * S(5 * q) for q in u]), self.m["satb"], self.e, 0.008))
        self.o[key] = o


# ---------------------------------------------------------------- the last stop
class Bus:
    """A country bus, front +X, its door on the side at -Y. set(door 0 shut .. 1 open, on)."""
    DX0, DX1, FL = 2.62, 3.62, 0.66

    def __init__(self, m, sc):
        e = self.root = H.empty("g_bus")
        x0, x1, w, z0, z1 = -4.35, 4.30, 1.19, 0.32, 2.98
        a, b = self.DX0, self.DX1
        side = [(x0, a, z0, 1.22), (b, x1, z0, 1.22), (x0, x1, 2.46, 2.86)]
        for s in (-1, 1):
            for q in side if s < 0 else [(x0, x1, z0, 1.22), (x0, x1, 2.46, 2.86)]:
                bx("g_bside", ((q[0] + q[1]) / 2, s * w, (q[2] + q[3]) / 2), (q[1] - q[0], 0.06, q[3] - q[2]), m["busw"], e, 0.012)
            for q in ([(x0, a), (b, x1)] if s < 0 else [(x0, x1)]):
                bx("g_bstr", ((q[0] + q[1]) / 2, s * (w + 0.006), 0.62), (q[1] - q[0] - 0.01, 0.06, 0.34), m["busg"], e, 0.010)
                bx("g_bstr", ((q[0] + q[1]) / 2, s * (w + 0.006), 0.92), (q[1] - q[0] - 0.01, 0.058, 0.05), m["busg"], e, 0.006)
            for x in (x0 + 0.05, -3.0, -1.6, -0.2, 1.2, a - 0.05, b + 0.05, x1 - 0.06):
                bx("g_bpil", (x, s * w, 1.84), (0.10 if abs(x) < 4 else 0.12, 0.058, 1.26), m["busk"], e, 0.008)
            for p, q in ((x0, -3.0), (-3.0, -1.6), (-1.6, -0.2), (-0.2, 1.2), (1.2, a - 0.05)) + (((a, b), (b, x1)) if s > 0 else ((b, x1),)):
                bx("g_bglass", ((p + q) / 2, s * w, 1.84), (q - p, 0.010, 1.24), m["glassb"], e, 0.0).visible_shadow = False
        for x, wn in ((x1, True), (x0, False)):
            bx("g_bend", (x, 0, 0.78), (0.10, 2 * w, 0.94), m["busw"], e, 0.03), bx("g_bend", (x, 0, 2.70), (0.10, 2 * w, 0.36), m["busw"], e, 0.03)
            bx("g_bglass", (x, 0, 1.88), (0.012, 2 * w - 0.12, 1.30), m["glassb"], e, 0.0).visible_shadow = False
            for s in (-1, 1):
                bx("g_bpil", (x, s * (w - 0.03), 1.84), (0.10, 0.09, 1.30), m["busk"], e, 0.01)
        bx("g_broof", (0, 0, 2.93), (x1 - x0 + 0.06, 2 * w + 0.04, 0.12), m["busw"], e, 0.05)
        bx("g_bceil", (0, 0, 2.86), (x1 - x0 - 0.1, 2 * w - 0.06, 0.02), m["businn"], e, 0.0)
        bx("g_bfloor", ((x0 + a) / 2, 0, self.FL - 0.04), (a - x0, 2 * w - 0.06, 0.08), m["busf"], e, 0.0), bx("g_bfloor", ((a + x1) / 2, 0.22, self.FL - 0.04), (x1 - a, 2 * w - 0.50, 0.08), m["busf"], e, 0.0)
        bx("g_bstep", ((a + b) / 2, -0.98, 0.40), (b - a, 0.36, 0.06), m["busf"], e, 0.0), bx("g_bstepe", ((a + b) / 2, -1.165, 0.418), (b - a, 0.03, 0.036), m["yell"], e, 0.004), bx("g_bstepe", ((a + b) / 2, -0.788, self.FL - 0.010), (b - a, 0.03, 0.030), m["yell"], e, 0.004)
        for y in (-0.42, 0.42):
            bx("g_bled", (0.2, y, 2.842), (7.0, 0.10, 0.012), m["ceilb"], e, 0.0)
        for i, x in enumerate(np.arange(-3.7, 1.6, 0.86)):      # the seats, all empty
            for y in (-0.78, 0.78):
                bx("g_bseat", (x, y, 1.08), (0.44, 0.44, 0.10), m["seatb"], e, 0.03), bx("g_bseat", (x - 0.24, y, 1.42), (0.09, 0.44, 0.66), m["seatb"], e, 0.03, (0, -0.12, 0)), bx("g_bsleg", (x, y, 0.84), (0.10, 0.30, 0.40), m["busk"], e, 0.01)
                if i % 2:
                    D.tube("g_bpole", [V3((x - 0.27, y * 0.72, 0.66)), V3((x - 0.27, y * 0.72, 2.85))], 0.016, m["yell"], e)
        D.tube("g_bpole", [V3((a - 0.04, -0.62, 0.66)), V3((a - 0.04, -0.62, 2.85))], 0.017, m["yell"], e)
        # where he sits
        self.seat = V3((2.92, 0.52, 1.10))
        bx("g_dseat", (2.92, 0.52, 1.06), (0.50, 0.50, 0.12), m["seatb"], e, 0.04), bx("g_dseat", (2.62, 0.52, 1.46), (0.11, 0.50, 0.74), m["seatb"], e, 0.04, (0, -0.10, 0)), bx("g_dsleg", (2.92, 0.52, 0.83), (0.30, 0.34, 0.36), m["busk"], e, 0.02)
        bx("g_dash", (4.02, 0.20, 1.08), (0.46, 1.86, 0.52), m["busk"], e, 0.06), bx("g_dashp", (3.80, 0.52, 1.36), (0.10, 0.62, 0.20), m["busk"], e, 0.04, (0, -0.5, 0))
        for k in range(3):
            q = K.disc("g_dial", 0.060, m["dashl"], e, 0, 0.002, 32)
            q.matrix_local = tr((3.742, 0.36 + 0.16 * k, 1.392)) @ rot(-PI / 2 - 0.5 + PI, 4, "Y")
        W4 = self.wheel = tr((3.52, 0.52, 1.43)) @ rot(-0.95, 4, "Y")
        o = H.empty("g_wheel", e)
        o.matrix_local = W4
        D.tube("g_wheelr", [V3((0.235 * C(q), 0.235 * S(q), 0)) for q in np.linspace(0, 2 * PI, 49)], 0.0155, m["busk"], o)
        for q in (0.0, PI / 2 + 0.4, -PI / 2 - 0.4):
            D.tube("g_wheels", [V3((0, 0, -0.03)), V3((0.12 * C(q), 0.12 * S(q), -0.015)), V3((0.235 * C(q), 0.235 * S(q), 0))], 0.014, m["busk"], o)
        lathe("g_wheelh", ((0.0, -0.02), (0.055, -0.02), (0.060, -0.05), (0.030, -0.07), (0.030, -0.42)), m["busk"], o, n=28)
        bx("g_farebox", (3.98, -0.74, 1.06), (0.24, 0.24, 0.56), m["post_"], e, 0.03)
        for x in (-2.75, 2.02):                                 # the wheels
            for s in (-1, 1):
                for nm, r_, wd, mt in (("g_tyre", 0.47, 0.26, "tyre_"), ("g_rimw", 0.27, 0.275, "rim_")):
                    q = lathe(nm, [(0.02, -wd / 2), (r_ - 0.03, -wd / 2), (r_, -wd / 2 + 0.03), (r_, wd / 2 - 0.03), (r_ - 0.03, wd / 2), (0.02, wd / 2)], m[mt], None, n=48)
                    q.parent, q.matrix_local = e, tr((x, s * (w - 0.10), 0.47)) @ rot(PI / 2, 4, "X")
        self.heads = []
        for s in (-1, 1):
            q = K.disc("g_headl", 0.115, m["headl"], e, 0, 0.004, 32)
            q.matrix_local = tr((x1 + 0.056, s * 0.86, 0.80)) @ rot(PI / 2, 4, "Y")
            q = lathe("g_headr", [(0.115, 0.0), (0.128, 0.004), (0.142, 0.020), (0.142, 0.0)], m["rim_"], None, n=36, cap=False)
            q.parent, q.matrix_local = e, tr((x1 + 0.05, s * 0.86, 0.80)) @ rot(PI / 2, 4, "Y")
            q = BZ.lamp("g_spot", "SPOT", (1.0, 0.94, 0.82), 0.0, 0.10)
            q.data.spot_size, q.data.spot_blend = 1.05, 0.7
            q.parent, q.matrix_parent_inverse = e, Matrix.Identity(4)
            q.matrix_local = tr((x1 + 0.12, s * 0.86, 0.80)) @ V3((1, 0, -0.10)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
            self.heads.append(q)
        self.leaves = []                                        # two leaves, each of two halves
        for s in (-1, 1):
            hin = H.empty("g_leafa", e)
            mid = H.empty("g_leafb", hin)
            L = (b - a) / 4 - 0.006
            for h_, nm in ((hin, "a"), (mid, "b")):
                for x in (0.016, L - 0.016):
                    bx("g_lf" + nm, (-s * x, 0, 1.40), (0.032, 0.030, 2.06), m["busk"], h_, 0.006)
                for z in (0.40, 1.02, 2.40):
                    bx("g_lf" + nm, (-s * L / 2, 0, z), (L, 0.028, 0.07 if z != 1.02 else 0.05), m["busk"], h_, 0.006)
                bx("g_lfg" + nm, (-s * L / 2, 0, 1.40), (L - 0.04, 0.008, 2.0), m["glassb"], h_, 0.0).visible_shadow = False
                bx("g_lfp" + nm, (-s * L / 2, 0, 0.70), (L - 0.05, 0.014, 0.56), m["busg"], h_, 0.0)
            self.leaves.append((s, hin, mid, L, a + 0.004 if s < 0 else b - 0.004))
        self.objs = [o for o in fam(e) if o.type not in ("EMPTY", "LIGHT")]
        self.on = True

    def set(self, on=False, x=BUS, y=0.0, door=0.0, beam=0.0):
        if on != self.on:
            show(self.objs, on)
            self.on = on
        for q in self.heads:
            q.data.energy = beam if on else 0.0
        self.root.matrix_world = tr((x, y, 0))
        for s, hin, mid, L, xx in self.leaves:
            a = 1.45 * ease(door, 0, 1)
            hin.matrix_local = tr((xx, -1.165, 0)) @ rot(s * a if s < 0 else a, 4, "Z") if s > 0 else tr((xx, -1.165, 0)) @ rot(-a, 4, "Z")
            mid.matrix_local = tr((-s * (L + 0.004), 0, 0)) @ rot((-2 if s > 0 else 2) * a, 4, "Z")


class Halt:
    """The end of the road at the foot of the mountain: asphalt, a pole with a round sign, a bench under a small roof, grass."""

    def __init__(self, m, rng, sc):
        e = self.root = H.empty("g_halt", None, (BUS, 0, 0))
        x, y = (q.ravel() for q in np.meshgrid(np.linspace(-34, 34, 90), np.linspace(-26, 40, 90)))
        nz_ = V.nz(x, y, 0.4, 2)
        i = np.arange(8100).reshape(90, 90)
        E.solid("g_hasph", np.stack([x, y, 0.012 * nz_ + 0.30 * np.clip((y - 9) / 6, 0, 8)], 1), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["asph"], e)
        for x_ in np.arange(-16, 17, 3.2):
            bx("g_hline", (x_, 3.4, 0.022), (1.7, 0.11, 0.004), m["linew"], e, 0.0)
        for k in range(3):
            me = susuki(random.Random(40 + k), m, 1.0)
            sp = [(rng.uniform(-30, 30), 7.6 + abs(rng.gauss(0, 5)), 0, rng.uniform(0.8, 1.2), rng.gauss(0, 0.5)) for _ in range(260)]
            W.scatter(f"g_hgrass{k}", me, [(a, b, 0.30 * max(0, min(8, (b - 9) / 6)) - 0.03, s, t) for a, b, s, t in ((q[0], q[1], q[3], q[4]) for q in sp)]).parent = e
        px_ = 5.35
        D.tube("g_hpole", [V3((px_, -1.95, 0)), V3((px_, -1.95, 2.75))], 0.028, m["post_"], e)
        for q, mt, dz in ((0.250, "busw", 0.0), (0.215, "busg", -0.006)):
            o = K.disc("g_hsign", q, m[mt], e, 0, 0.012, 48)
            o.matrix_local = tr((px_, -1.99 + dz, 2.52)) @ rot(PI / 2, 4, "X")
        for c, s, mt in (((0, 0.02), (0.200, 0.150), "busw"), ((0, 0.050), (0.165, 0.060), "busg"), ((-0.055, -0.060), (0.036, 0.036), "busw"), ((0.055, -0.060), (0.036, 0.036), "busw")):
            bx("g_hicon", (px_ + c[0], -2.012 - (0.004 if mt == "busg" else 0), 2.52 + c[1]), (s[0], 0.006, s[1]), m[mt], e, 0.0)
        bx("g_htab", (px_, -1.99, 1.62), (0.34, 0.02, 0.46), m["busw"], e, 0.0)
        for r_ in range(7):
            bx("g_htabl", (px_, -2.003, 1.78 - 0.052 * r_), (0.26, 0.004, 0.012), m["busk"], e, 0.0)
        self.objs = [o for o in fam(e) if o.type != "EMPTY"]
        self.on = True

    def set(self, on):
        if on != self.on:
            show(self.objs, on)
            self.on = on


# ---------------------------------------------------------------- my room
class Room:
    """A wooden floor, a papered wall, two paper doors that slide. Whatever stands behind them with a light at its back is a shadow."""
    YW, W2, HT = 1.60, 0.98, 2.12

    def __init__(self, m):
        e = self.root = H.empty("g_room", None, (HOME, 0, 0))
        yw, w2, ht = self.YW, self.W2, self.HT
        KH.boards("g_rfl", -2.6, 2.6, -3.4, 4.6, 0.0, 0.17, m["maru"], e, None, 3, 0.04, 0.003)
        bx("g_runder", (0, 0.6, -0.06), (5.4, 8.2, 0.03), m["busk"], e, 0.0)
        for a, b, z0, z1 in ((-2.6, -w2, 0, 2.7), (w2, 2.6, 0, 2.7), (-w2, w2, ht, 2.7)):
            bx("g_rw", ((a + b) / 2, yw + 0.06, (z0 + z1) / 2), (b - a, 0.10, z1 - z0), m["wallp"], e, 0.0)
        bx("g_rskirt", (-(2.6 + w2) / 2, yw + 0.002, 0.05), (2.6 - w2, 0.03, 0.10), m["doorx"], e, 0.004), bx("g_rskirt", ((2.6 + w2) / 2, yw + 0.002, 0.05), (2.6 - w2, 0.03, 0.10), m["doorx"], e, 0.004)
        for s in (-1, 1):
            bx("g_rpost", (s * (w2 + 0.045), yw + 0.03, ht / 2 + 0.04), (0.09, 0.17, ht + 0.10), m["doorw"], e, 0.006)
            bx("g_rside", (s * 2.6, 0.0, 1.35), (0.10, 7.0, 2.7), m["wallp"], e, 0.0)
        bx("g_rlint", (0, yw + 0.03, ht + 0.045), (2 * w2 + 0.30, 0.17, 0.10), m["doorx"], e, 0.006), bx("g_rsill", (0, yw + 0.03, 0.012), (2 * w2, 0.17, 0.030), m["doorx"], e, 0.004)
        bx("g_rceil", (0, -1.55, 2.72), (5.4, 6.5, 0.04), m["wallp"], e, 0.0)
        self.d = []
        for s in (-1, 1):
            q = H.empty("g_rdoor", e)
            y = 0.022 * s
            for x in (-w2 / 2 + 0.022, w2 / 2 - 0.022):
                bx("g_rstile", (x, y, ht / 2 + 0.02), (0.044, 0.030, ht - 0.03), m["doorw"], q, 0.004)
            for z, h in ((0.075, 0.09), (0.50, 0.05), (ht - 0.03, 0.06)):
                bx("g_rrail", (0, y, z), (w2, 0.030, h), m["doorx"], q, 0.004)
            bx("g_rpan", (0, y, 0.29), (w2 - 0.08, 0.012, 0.38), m["doorx"], q, 0.0)
            for k in range(1, 9):                               # the lattice: uprights, and three bands of cross bars
                bx("g_rlat", (-w2 / 2 + 0.044 + (w2 - 0.088) * k / 9, y, 1.29), (0.011, 0.016, 1.56), m["doorw"], q, 0.0)
            for z0, n in ((0.62, 4), (1.16, 5), (1.82, 4)):
                for k in range(n):
                    bx("g_rlat", (0, y - 0.001, z0 + 0.058 * k), (w2 - 0.088, 0.016, 0.011), m["doorx"], q, 0.0)
            bx("g_rpaper", (0, y + 0.011, 1.29), (w2 - 0.07, 0.0012, 1.56), m["hanji"], q, 0.0)
            K.disc("g_rpull", 0.026, m["busk"], q, 0, 0.004, 28).matrix_local = tr((-s * (w2 / 2 - 0.022), y - 0.016, 1.02)) @ rot(PI / 2, 4, "X")
            self.d.append((s, q))
        self.objs = [o for o in fam(e) if o.type != "EMPTY"]
        self.on = True

    def set(self, on, slide=0.0):
        """slide: how far the right door is open, in metres."""
        if on != self.on:
            show(self.objs, on)
            self.on = on
        for s, q in self.d:
            q.matrix_local = tr((s * self.W2 / 2 - (slide if s > 0 else 0), self.YW + 0.03, 0))


# ---------------------------------------------------------------- small things
class Chaff:
    """Broom straw that flies when he lands, or when a leg is pulled that is only straw. set(at, seconds since, up, out, floor)."""

    def __init__(self, m, n=170, seed=4, L=(0.05, 0.16)):
        r = np.random.default_rng(seed)
        self.n = n
        self.p0, self.v = r.normal(size=(n, 3)), np.stack([r.normal(size=n), r.normal(size=n), r.uniform(0.35, 1.0, n)], 1)
        self.d, self.w = r.normal(size=(n, 3)), r.normal(size=(n, 3))
        self.d /= np.linalg.norm(self.d, axis=1)[:, None]
        self.w -= self.d * (self.w * self.d).sum(1)[:, None]
        self.w /= np.linalg.norm(self.w, axis=1)[:, None]
        self.L, self.sp = r.uniform(*L, n)[:, None] / 2, r.uniform(2, 11, n)
        self.o = E.solid("g_chaff", np.zeros((n * 4, 3)) + (0, 0, -300), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], m["brist"], None, False)
        self.set()

    def set(self, at=None, t=0.0, up=2.6, out=0.8, wide=(0.3, 0.3, 0.1), floor=0.0, drag=1.6):
        off = at is None or t <= 0
        self.o.hide_render = self.o.hide_viewport = off
        if off:
            return
        q = (1 - math.exp(-drag * t)) / drag                    # the air slows it at once; then it sinks
        P = np.array(at, float) + self.p0 * np.array(wide) + self.v * np.array((out, out, up)) * q
        P[:, 2] -= 9.8 / drag * (t - q) * 0.55
        land = np.clip((P[:, 2] - floor) / 0.05, 0, 1)
        P[:, 2] = np.maximum(P[:, 2], floor + 0.006)
        a = self.sp * min(t, 1.4)
        d = self.d * np.cos(a)[:, None] + self.w * np.sin(a)[:, None]
        d[:, 2] *= 0.10 + 0.90 * land
        d /= np.linalg.norm(d, axis=1)[:, None]
        sd = np.cross(d, (0.3, 0.9, 0.2))
        sd /= np.linalg.norm(sd, axis=1)[:, None]
        v = np.stack([P - d * self.L - sd * 0.0016, P + d * self.L - sd * 0.0009, P + d * self.L + sd * 0.0009, P - d * self.L + sd * 0.0016], 1).reshape(-1, 3)
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.o.data.update()


class Leaves:
    """Dry zelkova leaves: long ovals with a point, curled up at the edges. set(points now, points at rest): what moves, tumbles."""

    def __init__(self, name, n, m, seed=1):
        r = np.random.default_rng(seed)
        self.n, self.s = n, r.uniform(0.020, 0.034, n)
        self.turn, self.tip, self.roll = r.uniform(0, 2 * PI, n), r.normal(0, 0.22, n), r.normal(0, 0.22, n)
        self.curl, self.way = r.uniform(0.25, 0.75, n), r.choice((-1.0, 1.0), n)
        u = np.linspace(-1, 1, 9)
        w = 0.44 * np.clip(1 - u ** 2, 0, 1) ** 0.62 * (1 - 0.32 * u)
        self.u, self.w = u, w
        i = np.arange(8)
        one = np.concatenate([np.stack([i, i + 1, i + 10, i + 9], 1), np.stack([i + 1, i, i + 18, i + 19], 1)])
        F = (one[None] + 27 * np.arange(n)[:, None, None]).reshape(-1, 4)
        self.o = E.solid(name, [(0, 0, -300)] * (27 * n), F.tolist(), m, None, True)

    def set(self, P=None, rest=None):
        if P is None:
            self.o.location = (0, 0, -300)
            return
        self.o.location = (0, 0, 0)
        go = np.linalg.norm((P - rest)[:, :1], axis=1)              # how far it has been thrown: it rolls over on the way
        up = np.clip((P[:, 2] - rest[:, 2]) / 0.06, 0, 1)
        a, tip, roll = self.turn + 5.0 * go * self.way, self.tip * (1 + 2 * up), self.roll + self.way * 2 * PI * np.round(1 + self.curl) * np.clip(go / 0.55, 0, 1)
        c, s = np.cos, np.sin
        A = np.stack([c(a) * c(tip), s(a) * c(tip), s(tip)], 1)
        B0 = np.stack([-s(a), c(a), 0 * a], 1)
        W0 = np.cross(A, B0)
        B1 = c(roll)[:, None] * B0 + s(roll)[:, None] * W0
        W1 = -s(roll)[:, None] * B0 + c(roll)[:, None] * W0
        k = self.s[:, None, None]
        V = []
        for y in (0.0, 1.0, -1.0):
            z = 0.20 * (1 - self.u ** 2)[None] * 0 + 0.16 * self.u[None] ** 2 + abs(y) * self.w[None] * self.curl[:, None] * 0.9
            V.append(P[:, None] + k * (self.u[None, :, None] * A[:, None] + y * self.w[None, :, None] * B1[:, None] + z[..., None] * W1[:, None]))
        self.o.data.vertices.foreach_set("co", np.concatenate(V, 1).reshape(-1).astype(np.float32))
        self.o.data.update()


def clench(h, G, A, out, s, k=1.0, curl=(1.02, 1.05, 1.08, 1.12), thumb=0.85):
    """A fist round something that runs along A through G; its knuckles point to `out`. s: +1 for a left hand of a figure (hands[1])... as in aldea.fist."""
    A, out = V3(A).normalized(), V3(out)
    F = (out - A * out.dot(A)).normalized()
    n = A.cross(F) * s
    h.set(curl, thumb)
    return B.grip(V3(G) - F * 0.066 * k - n * 0.022 * k, F, n)


def fires(c, t, r=1.0, k=1.0, s=1.0, n=4, up=0.0):
    """Where his four flames are: they circle round c (his chest)."""
    out = []
    for q in range(n):
        a = 2 * PI * q / n + 0.55 * t + 0.35 * S(0.9 * t + 2 * q)
        out.append((c[0] + C(a) * r * 1.05, c[1] + S(a) * r * 0.80, c[2] + 0.22 * S(1.1 * t + 1.9 * q) + up, s * (0.92 + 0.16 * S(2.0 * q + 1)), k))
    return out


class Arm(VD.Arm):
    """My own arm in the sleeve of the padded jacket, from the hand back to a shoulder. set(*curl); place(M, shoulder, hint); place() takes it away."""
    N_ = 60

    def __init__(self, name, m, s):
        self.s = s
        self.h = B.Hand(name, m["myskin"], m["dnail"], s=s, arm=0.13, size=0.98, long=1.02, thin=0.98, knob=0.03)
        n, k = self.N_, self.K_
        self.o = E.solid(name + "_sl", np.zeros((n * (k + 1), 3)), [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(n - 1) for i in range(k)], m["puff"])
        self.root = self.h.root
        self.place()

    def place(self, M=None, sh=None, hint=(0.4, 0.3, -0.8), L=0.30):
        self.h.place(M) if M is not None else self.h.place()
        self.o.hide_render = self.o.hide_viewport = M is None
        if M is None:
            return
        wr, sh = M @ V3((0, 0, -0.055)), V3(sh)
        d = wr - sh
        q = V3(hint) - d * (V3(hint).dot(d) / d.length_squared)
        el = sh + d * 0.5 + q.normalized() * math.sqrt(max(0.0009, L * L - d.length_squared / 4))
        f = D.bez([sh, sh.lerp(el, 0.6), el, el.lerp(wr, 0.5), M @ V3((0, 0, -0.12)), wr], self.N_ - 1)
        a = 2 * PI * np.arange(self.K_ + 1) / self.K_
        side, P = None, []
        for j, p in enumerate(f):
            t = (f[min(j + 1, self.N_ - 1)] - f[max(j - 1, 0)]).normalized()
            side = (side - t * side.dot(t)).normalized() if side else (V3((0, 0, 1)) - t * t.z).normalized()
            b, u = t.cross(side), j / (self.N_ - 1)
            r = np.interp(u, (0, 0.5, 0.86, 0.94, 0.97, 1), (0.072, 0.064, 0.055, 0.052, 0.042, 0.037))
            r = r * (1 + 0.10 * (abs(S(PI * u * 9.0)) ** 0.5 - 0.6) * min(1, (1 - u) * 14) + 0.02 * np.sin(u * 40 + 2.0 * np.cos(a)))
            P.append(np.array(p)[None] + r[:, None] * (np.cos(a)[:, None] * np.array(side)[None] + np.sin(a)[:, None] * np.array(b)[None]))
        self.o.data.vertices.foreach_set("co", np.concatenate(P).astype(np.float32).ravel())
        self.o.data.update()


    def objs(self):
        return [o for o in fam(self.root) if o.type in ("MESH", "CURVE")] + [self.o]

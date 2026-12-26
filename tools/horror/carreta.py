"""EP81: a hill town where no street runs straight, and the new road that does. The road runs along +Y, downhill; gz(y) is its height. At its
top grass and cones, then two rows of painted houses, an alley on the right (+X) at AY, the bakery on the left opposite it, a yard at the bottom.
Vehicles and people are built looking to -Y, so turn = PI goes down the road. The town from above, the crooked lane and the highway stand apart.
The cart's pattern is our own drawing (assets/horror/ct_wheel.jpg, ct_board.jpg)."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector as V3, noise

import antigua as AN
import barbe as A
import basso as BS
import bengal as B
import birch as BI
import boskop as BK
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import fuente as FU
import gott as GT
import hag as H
import hunan as HU
import machi as MA
import punso as PU
import ruban as RU
import school as SL
import soot as SO
import station as Q
import timber as TI
import umi as U
import varde as VD
import village as V
import vitrine as VI
import wheat as W

S, C, PI = math.sin, math.cos, math.pi
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
RW, HF = 3.3, 5.2                                               # half the road, where the house fronts stand
AY0, AY1 = 94.6, 97.8                                           # the alley
AY = 0.5 * (AY0 + AY1)
YARD = 146.0                                                    # where Dad is
TX, SX, WX = 2000.0, 4000.0, -2000.0                            # the town from above, the lane, the highway
WR = 0.72                                                       # the cart's wheels

_Y = np.arange(-60, 400.0, 0.25)
_s = np.interp(_Y, (62, 72, 126, 152), (0.085, 0.045, 0.045, 0.0))
_Z = -np.concatenate([[0], np.cumsum(0.125 * (_s[1:] + _s[:-1]))])
_Z -= np.interp(0.0, _Y, _Z)


def gz(y):
    r = np.interp(y, _Y, _Z)
    return float(r) if np.ndim(y) == 0 else r


def tilt(y):
    """How steep it is there, as an angle."""
    return math.atan(float(np.interp(y, _Y, _s)))


def on(x, y, a=PI, z=0.0):
    """A thing that stands on the road at (x, y) and looks along a (PI = down the hill), tilted with the road."""
    return tr((x, y, gz(y) + z)) @ rot(-tilt(y), 4, "X") @ rot(a, 4, "Z")


# ---------------------------------------------------------------- materials
LIT = []


def litmat(m, warm=(1.0, 0.60, 0.26)):
    """The light of far street lamps is painted on: point attribute lit. LIT collects the factors (0 by day)."""
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
    a, v, mu, mx = N("Attribute"), N("Value"), N("Math"), N("MixRGB")
    a.attribute_name, mu.operation, mx.blend_type = "lit", "MULTIPLY", "MULTIPLY"
    mx.inputs[0].default_value, mx.inputs["Color2"].default_value = 1.0, (*warm, 1)
    so = p.inputs["Base Color"].links
    if so:
        ln(so[0].from_socket, mx.inputs["Color1"])
    else:
        mx.inputs["Color1"].default_value = p.inputs["Base Color"].default_value
    ln(a.outputs["Fac"], mu.inputs[0]), ln(v.outputs[0], mu.inputs[1]), ln(mx.outputs[0], p.inputs["Emission Color"]), ln(mu.outputs[0], p.inputs["Emission Strength"])
    v.outputs[0].default_value = 0.0
    LIT.append(v.outputs[0])
    return m


def lamps_on(k):
    for q in LIT:
        q.default_value = k


def bake(o, L, power=26.0, reach=17.0, off=(0, 0, 0)):
    """What the lamps at L (n, 3) give every corner of the mesh."""
    me = o.data
    n = len(me.loops)
    vi, no, co = np.empty(n, int), np.empty(len(me.polygons) * 3), np.empty(len(me.vertices) * 3)
    me.loops.foreach_get("vertex_index", vi), me.polygons.foreach_get("normal", no), me.vertices.foreach_get("co", co)
    lt = np.empty(len(me.polygons), int)
    me.polygons.foreach_get("loop_total", lt)
    N_ = np.repeat(no.reshape(-1, 3), lt, 0)
    P = co.reshape(-1, 3)[vi] + np.array(off)
    out = np.zeros(n)
    for a in range(0, n, 60000):
        d = L[None] - P[a:a + 60000, None]
        r2 = (d ** 2).sum(-1)
        c = np.clip((d * N_[a:a + 60000, None]).sum(-1) / np.sqrt(r2), 0, 1)
        out[a:a + 60000] = (power * c / (r2 + 3.0) * np.clip(1 - r2 / reach ** 2, 0, 1)).sum(-1)
    me.attributes.new("lit", "FLOAT", "CORNER").data.foreach_set("value", out.astype(np.float32))
    return o


def mats():
    LIT.clear()
    m = FU.mats()
    q_ = m["_an"] = AN.mats()
    n, g, met = D.mat, Q.gloss, BI._metal
    m["ct_wheel"], m["ct_board"] = BS.image("ct_wheelm", "ct_wheel.jpg", 1.0, 0.42, 0.10, 0.12), BS.image("ct_boardm", "ct_board.jpg", 1.0, 0.42, 0.10, 0.12)
    for k in ("ct_wheel", "ct_board"):                          # oil paint keeps a little of the light
        nt = m[k].node_tree
        p = nt.nodes["Principled BSDF"]
        nt.links.new(p.inputs["Base Color"].links[0].from_socket, p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = 0.035
    m["ct_iron"] = met(n("ct_iron", (0.100, 0.092, 0.088), 0.45, (0.170, 0.110, 0.075), 26, 0.3), 0.7)
    m["ct_old"], m["ct_oldy"] = U._wood("ct_old", (0.200, 0.135, 0.085), (0.105, 0.066, 0.040), "x", 4.0, 0.5), U._wood("ct_oldy", (0.200, 0.135, 0.085), (0.105, 0.066, 0.040), "y", 4.0, 0.5)
    m["ct_red"], m["ct_nav"], m["ct_yel"] = n("ct_red", (0.430, 0.040, 0.026), 0.5, (0.340, 0.030, 0.022), 12, 0.15), n("ct_nav", (0.030, 0.056, 0.140), 0.5), n("ct_yel", (0.620, 0.360, 0.040), 0.5)
    m["ct_strap"] = n("ct_strap", (0.090, 0.046, 0.026), 0.7, (0.062, 0.032, 0.020), 40, 0.3)
    m["ct_tar"] = g(n("ct_tar", (0.030, 0.032, 0.038), 0.62, (0.020, 0.021, 0.026), 34, 0.55), 0.55, 0.34)
    m["ct_line"] = n("ct_line", (0.700, 0.695, 0.660), 0.6, (0.620, 0.615, 0.580), 14, 0.15)
    m["ct_wet"] = g(n("ct_wet", (0.780, 0.775, 0.740), 0.25), 0.16, 0.7)
    m["ct_kerb"] = n("ct_kerb", (0.300, 0.290, 0.270), 0.9, (0.220, 0.212, 0.198), 7, 0.3)
    m["ct_dirt"] = n("ct_dirt", (0.150, 0.100, 0.062), 0.95, (0.092, 0.064, 0.040), 1.3, 0.6)
    m["ct_green"] = n("ct_green", (0.050, 0.070, 0.024), 0.95, (0.084, 0.082, 0.034), 0.6, 0.7)
    m["ct_blade"], m["ct_leaf"] = n("ct_blade", (0.075, 0.100, 0.034), 0.85, (0.120, 0.125, 0.048), 5, 0.1), n("ct_leaf", (0.036, 0.062, 0.022), 0.9, (0.056, 0.084, 0.030), 7, 0.4)
    m["ct_cone"], m["ct_cob"] = n("ct_cone", (0.760, 0.150, 0.016), 0.45, (0.660, 0.120, 0.014), 9, 0.05), n("ct_cob", (0.020, 0.020, 0.022), 0.7)
    BS._lit(m["ct_cone"], (1.0, 0.22, 0.03), 0.05)
    m["ct_band"] = BS._lit(n("ct_band", (0.720, 0.720, 0.700), 0.35), (0.95, 0.96, 1.0), 0.10)
    m["ct_amb"], m["ct_ambk"] = V.emit("ct_amb", (1.0, 0.42, 0.05), 6.0)
    m["ct_teal"], m["ct_teald"] = n("ct_teal", (0.030, 0.280, 0.290), 0.45, (0.024, 0.230, 0.240), 10, 0.12), n("ct_teald", (0.016, 0.140, 0.150), 0.5)
    m["ct_cream"], m["ct_tyre"], m["ct_steel"] = n("ct_cream", (0.700, 0.640, 0.500), 0.5, (0.620, 0.560, 0.430), 12, 0.1), n("ct_tyre", (0.026, 0.026, 0.028), 0.7), met(n("ct_steel", (0.55, 0.56, 0.58), 0.3), 1.0)
    m["ct_rope"] = U._wood("ct_rope", (0.500, 0.400, 0.240), (0.330, 0.250, 0.140), "x", 60.0, 0.6)
    m["ct_torch"], m["ct_torchk"] = V.emit("ct_torch", (1.0, 0.90, 0.68), 0.0)
    m["ct_torch2"], m["ct_torch2k"] = V.emit("ct_torch2", (1.0, 0.93, 0.78), 16.0)
    m["ct_skin2"] = n("ct_skin2", (0.470, 0.275, 0.180), 0.5, (0.420, 0.235, 0.150), 26, 0.04)
    m["ct_hand2"] = RU.skin("ct_hand2", (0.440, 0.255, 0.170), (0.380, 0.212, 0.138), (0.450, 0.200, 0.150), (0.230, 0.125, 0.090), 0.04)
    m["ct_nail2"] = n("ct_nail2", (0.520, 0.330, 0.250), 0.35)
    m["ct_tee"] = VD.stripes("ct_tee", [(0.560, 0.100, 0.060), (0.560, 0.100, 0.060), (0.700, 0.640, 0.500)], 0.085, "Z", 0.05)
    m["ct_tee2"] = n("ct_tee2", (0.580, 0.360, 0.050), 0.95, (0.500, 0.300, 0.040), 300, 0.2)
    m["ct_jeans"], m["ct_olive"] = n("ct_jeans", (0.075, 0.125, 0.220), 0.95, (0.055, 0.092, 0.165), 240, 0.3), n("ct_olive", (0.120, 0.120, 0.060), 0.95, (0.095, 0.094, 0.046), 240, 0.3)
    m["ct_shoea"], m["ct_shoeb"] = n("ct_shoea", (0.500, 0.490, 0.470), 0.6), n("ct_shoeb", (0.340, 0.060, 0.050), 0.6)
    m["ct_hel1"], m["ct_hel2"] = g(n("ct_hel1", (0.620, 0.060, 0.036), 0.25), 0.22, 0.55), g(n("ct_hel2", (0.040, 0.330, 0.340), 0.25), 0.22, 0.55)
    m["ct_vest"] = BS._lit(n("ct_vest", (0.820, 0.230, 0.020), 0.8, (0.740, 0.190, 0.016), 320, 0.15), (1.0, 0.30, 0.03), 0.06)
    m["ct_refl"] = BS._lit(n("ct_refl", (0.640, 0.650, 0.640), 0.3), (0.85, 0.92, 0.95), 0.16)
    m["ct_navy"], m["ct_trou"] = n("ct_navy", (0.050, 0.075, 0.130), 0.95, (0.038, 0.058, 0.102), 210, 0.2), n("ct_trou", (0.150, 0.120, 0.080), 0.95, (0.115, 0.092, 0.062), 210, 0.2)
    m["ct_hat"], m["ct_ear"] = g(n("ct_hat", (0.720, 0.700, 0.640), 0.3), 0.28, 0.5), g(n("ct_ear", (0.720, 0.420, 0.030), 0.35), 0.3, 0.5)
    m["ct_mach"], m["ct_machd"] = g(n("ct_mach", (0.660, 0.380, 0.030), 0.4, (0.560, 0.310, 0.026), 6, 0.12), 0.36, 0.45), n("ct_machd", (0.040, 0.040, 0.044), 0.6)
    m["ct_floury"], m["ct_dress"], m["ct_apron"] = n("ct_floury", (0.560, 0.390, 0.310), 0.7, (0.480, 0.300, 0.225), 22, 0.1), n("ct_dress", (0.100, 0.200, 0.250), 0.95, (0.076, 0.160, 0.205), 300, 0.2), n("ct_apron", (0.640, 0.615, 0.550), 0.95, (0.560, 0.530, 0.465), 9, 0.1)
    m["ct_grey"] = n("ct_grey", (0.330, 0.320, 0.310), 0.5, (0.180, 0.172, 0.165), 520)
    m["ct_bskin"] = n("ct_bskin", (0.520, 0.325, 0.230), 0.55, (0.455, 0.270, 0.185), 24, 0.10)
    m["ct_loaf"] = n("ct_loaf", (0.520, 0.250, 0.075), 0.6, (0.360, 0.145, 0.040), 10, 0.25)
    m["ct_warm"], m["ct_warmk"] = V.emit("ct_warm", (1.0, 0.66, 0.30), 1.0)
    m["ct_bak"] = AN.D.mat("ct_bak", (0.560, 0.215, 0.120), 0.95, (0.470, 0.170, 0.095), 2.5, 0.14, zfade=(0.90, 0.915, (0.500, 0.440, 0.330)))
    m["ct_tile"], m["ct_far"] = Q.gloss(BS.image("ct_tilem", "ct_tile.jpg", 1.0, 0.25, 0.05, 0.10), 0.22, 0.5), n("ct_far", (0.014, 0.026, 0.038), 1.0)
    m["ct_shut"] = U._wood("ct_shut", (0.036, 0.190, 0.200), (0.022, 0.120, 0.130), "z", 3.0, 0.3)
    m["ct_star"] = V.emit("ct_star", (1.0, 0.64, 0.28), 2.2)[0]
    # the town from above
    m["ct_cobble"] = litmat(n("ct_cobble", (0.260, 0.236, 0.205), 0.9, (0.150, 0.136, 0.120), 2.2, 0.4))
    m["ct_earth"] = litmat(n("ct_earth", (0.050, 0.064, 0.030), 0.95, (0.086, 0.070, 0.042), 0.16, 0.5))
    m["ct_bare"] = litmat(n("ct_bare", (0.150, 0.110, 0.072), 0.95, (0.108, 0.080, 0.052), 0.35, 0.4))
    m["ct_roofs"] = [litmat(n(f"ct_roof{i}", c, 0.85, tuple(0.62 * q for q in c), 1.1, 0.3)) for i, c in enumerate(((0.330, 0.115, 0.055), (0.270, 0.092, 0.048), (0.370, 0.150, 0.080)))]
    m["ct_walls"] = [litmat(n(f"ct_wall{i}", c, 0.95, tuple(0.84 * q for q in c), 0.8, 0.1)) for i, c in enumerate(((0.560, 0.330, 0.090), (0.090, 0.300, 0.310), (0.560, 0.190, 0.130), (0.600, 0.540, 0.420), (0.130, 0.190, 0.390), (0.480, 0.250, 0.210), (0.300, 0.400, 0.200)))]
    m["ct_dark"] = n("ct_dark", (0.030, 0.026, 0.024), 0.4)
    m["ct_winl"], m["ct_winlk"] = V.emit("ct_winl", (1.0, 0.62, 0.24), 2.6)
    m["ct_bulb"], m["ct_bulbk"] = V.emit("ct_bulb", (1.0, 0.72, 0.36), 9.0)
    m["ct_crown"] = litmat(n("ct_crown", (0.032, 0.056, 0.020), 0.95, (0.052, 0.080, 0.028), 0.9, 0.6))
    m["ct_dash"] = n("ct_dash", (0.660, 0.440, 0.050), 0.6, (0.560, 0.370, 0.040), 14, 0.15)
    return m


# ---------------------------------------------------------------- small tools
def uvs(o, f):
    """f(x, y, z) -> (u, v) for every corner."""
    u = o.data.uv_layers.new(name="UVMap")
    for l_ in o.data.loops:
        u.data[l_.index].uv = f(*o.data.vertices[l_.vertex_index].co)
    return o


def strip(name, xs, y0, y1, m, par, dz=0.0, step=1.0, z=gz, path=None, dx=0.0):
    """A band along the road. xs: (x, height) from left to right; path(y) shifts it sideways."""
    ys = np.linspace(y0, y1, max(2, int(round(abs(y1 - y0) / step)) + 1))
    zz = np.array([z(q) for q in ys]) if z else 0 * ys
    px = path(ys) if path else 0 * ys
    v = [(x + dx + p, y, h + q + dz) for y, q, p in zip(ys, zz, px) for x, h in xs]
    k = len(xs)
    return E.solid(name, v, [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(len(ys) - 1) for i in range(k - 1)], m, par, False)


class Glows:
    """Many small glows in the night air: discs that face the camera, in one mesh. set(places (n,3), radii, strengths, camera)."""

    def __init__(self, name, n, col):
        self.n = n
        mt = bpy.data.materials.new(name)
        mt.use_nodes = True
        nt = mt.node_tree
        nt.nodes.clear()
        N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
        at, uv, le, mr, pw, mu, em, tp, ad, ou = N("Attribute"), N("TexCoord"), N("VectorMath"), N("MapRange"), N("Math"), N("Math"), N("Emission"), N("BsdfTransparent"), N("AddShader"), N("OutputMaterial")
        at.attribute_name, le.operation, pw.operation, pw.inputs[1].default_value, mu.operation = "k", "LENGTH", "POWER", 2.6, "MULTIPLY"
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0, 1, 1, 0
        em.inputs["Color"].default_value = (*col, 1)
        ln(uv.outputs["UV"], le.inputs[0]), ln(le.outputs["Value"], mr.inputs["Value"]), ln(mr.outputs[0], pw.inputs[0]), ln(pw.outputs[0], mu.inputs[0]), ln(at.outputs["Fac"], mu.inputs[1])
        ln(mu.outputs[0], em.inputs["Strength"]), ln(tp.outputs[0], ad.inputs[0]), ln(em.outputs[0], ad.inputs[1]), ln(ad.outputs[0], ou.inputs["Surface"])
        self.o = o = E.solid(name, np.zeros((n * 4, 3)) + (0, 0, -300), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], mt, None, False)
        u = o.data.uv_layers.new(name="UVMap")
        u.data.foreach_set("uv", np.tile(np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float), (n, 1)).ravel())
        o.data.attributes.new("k", "FLOAT", "POINT")
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        self.set()

    def set(self, P=None, r=0.4, k=0.5, cam=None):
        self.o.hide_render = self.o.hide_viewport = P is None or len(P) == 0
        if self.o.hide_render:
            return
        P = np.asarray(P, float)
        n = len(P)
        r, k = np.broadcast_to(r, (n,)), np.broadcast_to(k, (n,))
        d = np.array(tuple(cam)) - P
        L = np.linalg.norm(d, axis=1)[:, None]
        d = d / np.maximum(L, 1e-6)
        a = np.cross((0, 0, 1.0), d)
        a /= np.maximum(np.linalg.norm(a, axis=1)[:, None], 1e-6)
        b = np.cross(d, a)
        P = P + d * np.minimum(r[:, None] * 0.35, L * 0.4)      # a little towards us: it never cuts through its own lamp
        a, b = a * r[:, None], b * r[:, None]
        v = np.zeros((self.n, 4, 3)) + (0, 0, -300)
        v[:n] = np.stack([P - a - b, P + a - b, P + a + b, P - a + b], 1)
        kk = np.zeros((self.n, 4))
        kk[:n] = (k * np.clip((L[:, 0] - 0.5) / 1.5, 0, 1))[:, None]
        me = self.o.data
        me.vertices.foreach_set("co", v.astype(np.float32).ravel()), me.attributes["k"].data.foreach_set("value", kk.astype(np.float32).ravel())
        me.update()


# ---------------------------------------------------------------- the cart
def wheel(m, par=None, name="ct_wh"):
    """A wheel made of boards, painted on both sides, an iron tyre round it. The axle is X, the middle at the origin."""
    e = H.empty(name, par)
    n = 96
    for s in (-1, 1):
        rows = [[(s * x, C(a) * r, S(a) * r) for a in [2 * PI * i / n for i in range(n)]] for x, r in ((0.052, 0.0004), (0.052, 0.20), (0.050, 0.42), (0.046, WR - 0.024))]
        o = D.loft(name + "_f", rows, m["ct_wheel"], e, cap=False)
        uvs(o, lambda x, y, z: (0.5 + s * y / (2 * WR), 0.5 + z / (2 * WR)))
        lathe(name + "_hub", [(0.0001, 0.0), (0.050, 0.0), (0.056, 0.004), (0.090, -0.020), (0.100, -0.060), (0.112, -0.105)], m["ct_old"], e, (0, 0, 0), 36, False).matrix_local = tr((s * 0.150, 0, 0)) @ rot(s * PI / 2, 4, "Y")
        lathe(name + "_ax", [(0.0001, 0.03), (0.026, 0.028), (0.032, 0.02), (0.032, -0.03)], m["ct_iron"], e, (0, 0, 0), 20, False).matrix_local = tr((s * 0.150, 0, 0)) @ rot(s * PI / 2, 4, "Y")
    pr = [(-0.050, WR - 0.026), (-0.050, WR - 0.004), (-0.044, WR), (0.044, WR), (0.050, WR - 0.004), (0.050, WR - 0.026)]
    D.loft(name + "_tyre", [[(x, C(a) * r, S(a) * r) for a in [2 * PI * i / n for i in range(n)]] for x, r in pr], m["ct_iron"], e, cap=False)
    return e


class Cart:
    """Nobody drives it and nothing pulls it. pose(M, metres rolled, how much it shakes, time, yoke = (dy, dz, tip)). smash(M, t): the boards come down.
    Its origin is on the ground between the wheels; it goes towards -Y. The yoke is out in front at y = -YK."""
    YK, YZ = 2.95, 1.30

    def __init__(self, m):
        r = self.root = H.empty("ct_cart")
        self.m = m
        self.p = {}

        def part(k, at):
            e = self.p[k] = H.empty("ct_p_" + k, r)
            e["at"] = at
            e.matrix_local = tr(at)
            return e
        for k, s in (("wl", -1), ("wr", 1)):
            e = part(k, (s * 0.66, 0, WR))
            wheel(m, e, "ct_wh" + k)
        e = part("axle", (0, 0, WR))
        lathe("ct_axle", [(0.0001, -0.60), (0.048, -0.60), (0.056, -0.56), (0.056, 0.56), (0.048, 0.60), (0.0001, 0.60)], m["ct_iron"], e, (0, 0, 0), 24).matrix_local = rot(PI / 2, 4, "Y")
        for s in (-1, 1):
            bx("ct_blk", (s * 0.42, 0, 0.085), (0.11, 0.24, 0.14), m["ct_old"], e, 0.01)
        for k, x in (("f0", -0.375), ("f1", -0.125), ("f2", 0.125), ("f3", 0.375)):
            e = part(k, (x, 0.02, 0.895))
            bx("ct_flo", (0, 0, 0), (0.238, 1.78, 0.036), m["ct_oldy"], e, 0.006)
        for k, s in (("sl", -1), ("sr", 1)):
            e = part(k, (s * 0.515, 0.02, 1.155))
            bx("ct_sidb", (-s * 0.004, 0, 0), (0.034, 1.80, 0.450), m["ct_old"], e, 0.006)
            for q in (-1, 1):
                o = E.solid("ct_side", [(q * 0.0185 - s * 0.004, y, z) for y, z in ((-0.89, -0.22), (0.89, -0.22), (0.89, 0.22), (-0.89, 0.22))], [(0, 1, 2, 3)], m["ct_board"], e, False)
                uvs(o, lambda x, y, z: (0.5 + q * y / 1.78, 0.5 + z / 0.44))
            bx("ct_rail", (0, 0, 0.240), (0.060, 1.88, 0.045), m["ct_nav"], e, 0.012)
            for y in (-0.80, 0.0, 0.80):                        # stakes
                bx("ct_stk", (s * 0.040, y, 0.03), (0.034, 0.060, 0.60), m["ct_yel"], e, 0.008)
        for k, y in (("bf", -0.875), ("bb", 0.915)):
            e = part(k, (0, y, 1.130))
            bx("ct_end", (0, 0, 0), (0.985, 0.034, 0.400), m["ct_old"], e, 0.006)
            for q in (-1, 1):
                o = E.solid("ct_endp", [(x, q * 0.0185, z) for x, z in ((-0.485, -0.195), (0.485, -0.195), (0.485, 0.195), (-0.485, 0.195))], [(0, 1, 2, 3)], m["ct_board"], e, False)
                uvs(o, lambda x, y, z: (0.5 - q * x / 1.55, 0.5 + z / 0.44))
        e = part("pole", (0, -1.50, 1.02))
        P = D.bez([V3((0, 2.10, -0.145)), V3((0, 0.60, -0.150)), V3((0, -0.50, 0.02)), V3((0, -1.62, 0.250))], 30)
        D.loft("ct_pole", [[(p.x + w * C(a) * 0.050, p.y, p.z + w * S(a) * 0.055) for a in [2 * PI * i / 20 for i in range(20)]] for p, w in zip(P, np.linspace(1.15, 0.80, 31))], m["ct_oldy"], e)
        e = part("yoke", (0, -self.YK, self.YZ))
        self._yoke(m, e)
        self.big = [o for o in fam(e) if o.type != "EMPTY"]
        self.y2 = H.empty("ct_y2", e)
        self._yoke(m, self.y2, 0.255, 0.178, 0.36)               # the same yoke, for smaller necks
        self.small = [o for o in fam(self.y2) if o.type != "EMPTY"]
        self.k0 = {k: V3(q["at"]) for k, q in self.p.items()}
        # where every piece comes to rest: x, y, z (its own frame: ahead is -y), turns about x, y, z
        self.end = dict(axle=(0.95, -0.4, 0.06, 0, 0, 0.7), f0=(-0.75, -1.9, 0.024, 0, 0, 0.5), f1=(0.35, -2.5, 0.024, PI, 0, -0.9), f2=(1.15, -1.5, 0.024, 0, 0, 1.3), f3=(-0.20, -0.7, 0.064, 0, 0.045, -0.3),
                        sl=(-1.35, -0.9, 0.045, 0, -PI / 2, 0.35), sr=(1.35, -2.6, 0.045, 0, PI / 2, -0.45), bf=(0.10, -3.5, 0.040, PI / 2, 0, 0.25), bb=(-0.35, 0.35, 0.040, -PI / 2, 0, -0.4),
                        pole=(-0.95, -3.1, 0.105, 0, 0.5, 0.95), yoke=(0.75, -4.4, 0.10, 0.25, 0, -0.55), wl=(-1.75, -2.6, 0.13, 0, PI / 2 - 0.10, 0.4), wr=(0, 0, 0, 0, 0, 0))

    def _yoke(self, m, e, g=0.46, R_=0.190, dz=0.345):
        """A carved beam for two necks, a bow of bent wood under each; empty."""
        rows, n = [], 28
        for x in np.linspace(-0.86, 0.86, 61):
            u = min(abs(abs(x) - g) / min(0.22, g * 0.8), 1.0)             # the hollow over each neck
            lift = 0.055 * (0.5 + 0.5 * C(PI * u))
            h_ = float(np.interp(abs(x), (0, 0.10, 0.24, 0.46, 0.70, 0.83, 0.86), (0.098, 0.088, 0.064, 0.050, 0.060, 0.046, 0.026)))
            rows.append([(x, C(a) * 0.056 * (0.75 if abs(x) > 0.84 else 1), lift + S(a) * h_) for a in [2 * PI * i / n for i in range(n)]])
        D.loft("ct_yoke", rows, m["ct_red"], e)
        for s in (-1, 1):
            for x, w, k in ((0.20, 0.020, "ct_yel"), (0.235, 0.008, "ct_cream"), (0.735, 0.020, "ct_yel"), (0.700, 0.008, "ct_cream")):
                u = min(abs(x - 0.46) / 0.22, 1.0)
                h_ = float(np.interp(x, (0, 0.10, 0.24, 0.46, 0.70, 0.83, 0.86), (0.098, 0.088, 0.064, 0.050, 0.060, 0.046, 0.026)))
                D.loft("ct_ybn", [[(s * x + q, C(a) * 0.0585, 0.055 * (0.5 + 0.5 * C(PI * u)) + S(a) * (h_ + 0.004)) for a in [2 * PI * i / n for i in range(n)]] for q in (-w, w)], m[k], e, cap=False)
            # the bow: down one side of a neck and up the other
            P = [V3((s * g - R_, 0, 0.100)), V3((s * g - R_, 0, -0.10)), V3((s * g - R_, 0, -dz + R_))] + [V3((s * g - R_ * C(a), 0, -dz + R_ - R_ * S(a))) for a in np.linspace(0, PI, 25)[1:-1]] + \
                [V3((s * g + R_, 0, -dz + R_)), V3((s * g + R_, 0, -0.10)), V3((s * g + R_, 0, 0.100))]
            D.tube("ct_bow", P, 0.0175, m["ct_old"], e)
        for y in (-0.045, 0.045):                               # the strap that ties it to the pole
            D.tube("ct_lash", [V3((0.060 * C(a), y + 0.03 * S(a), 0.02 + 0.115 * S(a))) for a in np.linspace(0, 2 * PI, 33)], 0.011, m["ct_strap"], e)
        lathe("ct_ybell", [(0.0001, 0.030), (0.012, 0.030), (0.020, 0.018), (0.024, -0.010), (0.034, -0.034), (0.030, -0.034), (0.0001, 0.010)], m["fu_gold"], e, (0, -0.075, -0.085), 24, False)

    def pose(self, M, dist=0.0, shake=0.0, t=0.0, yoke=(0, 0, 0), kids=False):
        show([o for o in fam(self.root) if o.type != "EMPTY"], True)
        show(self.big, not kids), show(self.small, kids)
        j = shake * (0.012 * S(23.1 * t) + 0.008 * S(41.0 * t + 1.0))
        rl = shake * 0.012 * S(17.3 * t + 0.6)
        M = M @ tr((0, 0, abs(j))) @ rot(rl, 4, "Y") @ rot(0.6 * j, 4, "X")
        self.root.matrix_world = M
        for k, e in self.p.items():
            L = tr(self.k0[k])
            if k in ("wl", "wr"):
                L = L @ rot(dist / WR, 4, "X") @ rot((0.010 if k == "wl" else -0.008) * shake * S(dist / WR), 4, "Z")     # they were never quite true
            elif k == "yoke":
                L = tr(self.k0[k] + V3((0.02 * shake * S(5.1 * t), yoke[0], yoke[1] + 0.022 * shake * S(8.4 * t)))) @ rot(yoke[2], 4, "X") @ rot(0.030 * shake * S(4.2 * t), 4, "Y")
            e.matrix_local = L

    def smash(self, M, dist, t, T=0.95):
        """t seconds after it met the corner. Everything falls where self.end says; the right wheel is not touched (place it yourself)."""
        self.pose(M, dist)
        r = np.random.default_rng(81)
        for k, e in self.p.items():
            j = r.random(6)
            if k == "wr":
                continue
            x, y, z, a, b, c = self.end[k]
            Ti = T * (0.80 + 0.45 * j[0])
            u = min(1.0, max(0.0, t) / Ti)
            p0, p1 = self.k0[k], V3((x, y, z))
            up = 0.35 + 0.75 * j[1]
            p = p0.lerp(p1, 1 - (1 - u) ** 1.35) + V3((0, 0, up * 4 * u * (1 - u)))
            q0, q1 = (rot(dist / WR, 4, "X") if k == "wl" else Matrix.Identity(4)).to_quaternion(), (rot(c, 4, "Z") @ rot(b, 4, "Y") @ rot(a, 4, "X")).to_quaternion()
            q = q0.slerp(q1, u ** 0.8)
            v = max(0.0, t - Ti)                                # it hops once more
            if v < 0.24 and t > Ti:
                h_ = 4 * (v / 0.24) * (1 - v / 0.24)
                p.z += 0.055 * h_ * (0.4 + j[3])
                q = q @ Quaternion((0, 1, 0), 0.05 * h_ * (j[4] - 0.5))
            e.matrix_local = tr(p) @ q.to_matrix().to_4x4()

    def hide(self):
        self.root.matrix_world = FAR
        show([o for o in fam(self.root) if o.type != "EMPTY"], False)


# ---------------------------------------------------------------- the racer
class Racer:
    """Two seats side by side, four pram wheels, a rope to steer it, a torch on its nose. pose(M, metres, steer, torch). It goes towards -Y.
    seat(k) is where a child's feet would be if it stood (world matrix part: x, y, z in the racer's own frame)."""

    def __init__(self, m):
        r = self.root = H.empty("ct_racer")
        self.m = m
        W_ = 0.50
        for i, x in enumerate(np.linspace(-0.40, 0.40, 5)):
            bx("rc_flo", (x, 0.02, 0.200), (0.192, 1.20, 0.026), m["ct_oldy"], r, 0.004)
        for s in (-1, 1):
            for j, (z, k) in enumerate(((0.290, "ct_teal"), (0.425, "ct_cream"), (0.560, "ct_teal"))):
                bx("rc_sid", (s * W_, 0.02 + 0.012 * j, z), (0.026, 1.22 - 0.03 * j, 0.128), m[k], r, 0.006)
            for y in (-0.52, 0.06, 0.60):
                bx("rc_bat", (s * (W_ - 0.026), y, 0.415), (0.026, 0.050, 0.420), m["ct_old"], r, 0.004)
            P = [(-0.36, 0.075), (0.02, 0.075), (-0.06, 0.012), (0.34, 0.012), (-0.16, -0.085), (-0.06, -0.018), (-0.30, -0.018)]     # a flash of lightning
            E.solid("rc_bolt", [(s * (W_ + 0.0145), 0.10 + s * 0 + y, 0.425 + z) for y, z in P], [tuple(range(7)) if s > 0 else tuple(range(6, -1, -1))], m["ct_red"], r, False)
        for z in (0.290, 0.425, 0.560):
            bx("rc_bak", (0, 0.632, z), (1.02, 0.026, 0.128), m["ct_teal"], r, 0.006)
        bx("rc_seat", (0, 0.46, 0.330), (0.96, 0.30, 0.030), m["ct_old"], r, 0.006), bx("rc_seatb", (0, 0.585, 0.480), (0.94, 0.030, 0.26), m["ct_old"], r, 0.006)
        rows = []                                               # the nose: a box that gets lower and narrower
        for y, w, z0, z1 in ((-0.56, 0.513, 0.188, 0.622), (-0.80, 0.440, 0.188, 0.545), (-1.02, 0.330, 0.192, 0.430), (-1.10, 0.300, 0.200, 0.395)):
            rows.append([(-w, y, z0), (-w, y, z1 - 0.03), (-w + 0.03, y, z1), (w - 0.03, y, z1), (w, y, z1 - 0.03), (w, y, z0)])
        o = D.loft("rc_nose", rows, m["ct_teal"], r)
        o.data.polygons.foreach_set("use_smooth", np.zeros(len(o.data.polygons), bool))
        bx("rc_bump", (0, -1.125, 0.290), (0.72, 0.050, 0.090), m["ct_cream"], r, 0.012)
        lathe("rc_no", [(0.0001, 0.0), (0.118, 0.0), (0.120, 0.004), (0.0001, 0.004)], m["ct_cream"], r, (0, 0, 0), 40).matrix_local = tr((0, -0.700, 0.582)) @ rot(0.31, 4, "X")
        K.text("rc_num", "2", 0.20, m["ct_red"], (0, -0.702, 0.5885), (0.31, 0, 0), r, 0.002)
        self.back, self.front = H.empty("rc_ab", r, (0, 0.50, 0.205)), H.empty("rc_af", r, (0, -0.80, 0.165))
        self.w = []
        for e, rr, xx in ((self.back, 0.205, 0.60), (self.front, 0.165, 0.60)):
            lathe("rc_axl", [(0.0001, -xx), (0.014, -xx), (0.014, xx), (0.0001, xx)], m["ct_steel"], e, (0, 0, 0), 14).matrix_local = rot(PI / 2, 4, "Y")
            for s in (-1, 1):
                w = H.empty("rc_w", e, (s * xx, 0, 0))
                B.torus("rc_ty", rr - 0.018, 0.018, 0.0, m["ct_tyre"], w).matrix_local = rot(PI / 2, 4, "Y")
                B.torus("rc_ri", rr - 0.036, 0.007, 0.0, m["ct_steel"], w).matrix_local = rot(PI / 2, 4, "Y")
                for i in range(12):
                    a = 2 * PI * i / 12
                    D.tube("rc_sp", [V3((s * 0.012, C(a) * 0.02, S(a) * 0.02)), V3((0, C(a) * (rr - 0.036), S(a) * (rr - 0.036)))], 0.0026, m["ct_steel"], w)
                lathe("rc_hb", [(0.0001, -0.028), (0.020, -0.028), (0.026, -0.018), (0.026, 0.018), (0.020, 0.028), (0.0001, 0.028)], m["ct_red"], w, (0, 0, 0), 20).matrix_local = rot(PI / 2, 4, "Y")
                self.w.append((w, rr))
        bx("rc_beam", (0, 0, 0.0), (1.12, 0.070, 0.045), m["ct_old"], self.front, 0.008), bx("rc_beamb", (0, 0, 0.0), (1.10, 0.060, 0.040), m["ct_old"], self.back, 0.008)
        self.eye = []
        for s in (-1, 1):                                       # where the rope is tied
            self.eye.append(H.empty("rc_eye", self.front, (s * 0.515, -0.030, 0.040)))
        t_ = H.empty("rc_tor", r, (0.0, -0.985, 0.475))
        t_.rotation_euler = (0.10, 0, 0)
        lathe("rc_tort", [(0.0001, -0.110), (0.020, -0.110), (0.021, 0.030), (0.032, 0.055), (0.034, 0.090), (0.031, 0.090), (0.029, 0.060)], m["ct_red"], t_, (0, 0, 0), 28, False).matrix_local = rot(PI / 2, 4, "X")
        lathe("rc_torl", [(0.0001, 0.078), (0.030, 0.078)], m["ct_torch"], t_, (0, 0, 0), 28, False).matrix_local = rot(PI / 2, 4, "X")
        for y in (0.0, 0.055):
            D.tube("rc_tape", [V3((0.036 * C(a), y, 0.029 * S(a) - 0.006)) for a in np.linspace(0, 2 * PI, 25)], 0.0045, m["ct_tyre"], t_)
        self.tor = t_
        ld = bpy.data.lights.new("rc_spot", "SPOT")
        ld.spot_size, ld.spot_blend, ld.shadow_soft_size, ld.color, ld.energy = 0.95, 0.7, 0.03, (1.0, 0.88, 0.66), 0.0
        self.li = bpy.data.objects.new("rc_spot", ld)
        bpy.context.scene.collection.objects.link(self.li)
        self.ro = [VI.Tube(f"rc_rope{i}", m["ct_rope"], 40, 10) for i in range(2)]
        self.hide()

    def pose(self, M, dist=0.0, steer=0.0, torch=0.0, hands=None, slack=0.05):
        """hands: two world points where the rope is held; None: it lies over the nose."""
        show([o for o in fam(self.root) if o.type != "EMPTY"], True)
        self.root.matrix_world = M
        self.front.rotation_euler = (0, 0, steer)
        for w, rr in self.w:
            w.rotation_euler = (dist / rr, 0, 0)
        bpy.context.view_layer.update()
        self.m["ct_torchk"].inputs["Emission Strength"].default_value = 14.0 * min(1.0, torch)
        self.li.data.energy = 420.0 * torch
        self.li.matrix_world = M @ tr((0, -1.09, 0.468)) @ rot(PI / 2 - 0.13, 4, "X")
        for i, q in enumerate(self.ro):
            a = self.eye[i].matrix_world.translation.copy()
            s = -1 if i == 0 else 1
            h_ = V3(hands[i]) if hands else M @ V3((s * 0.10, -0.60, 0.640))
            mid = M @ V3((s * 0.40, -0.72, 0.600 + 0.02))
            q.set([a, a.lerp(mid, 0.6) + (M.to_3x3() @ V3((s * 0.045, -0.02, 0))), mid, mid.lerp(h_, 0.55) + V3((0, 0, -slack)), h_], (0.0068, 0.0068))

    def hide(self):
        self.root.matrix_world = self.li.matrix_world = FAR
        self.li.data.energy = 0.0
        show([o for o in fam(self.root) if o.type != "EMPTY"], False)
        for q in self.ro:
            q.set()


# ---------------------------------------------------------------- people
def helmet(m, p, key, name):
    """A child's bicycle helmet from another decade: a round shell, a pale stripe, a strap under the chin."""
    e = H.empty(name + "_hel", p.h.head)
    e.matrix_local = tr((0, 0.020, 0.030)) @ rot(-0.06, 4, "X")
    P = [(0.0001, 0.128), (0.030, 0.1265), (0.062, 0.118), (0.092, 0.099), (0.114, 0.070), (0.125, 0.034), (0.1275, 0.002), (0.127, -0.018), (0.122, -0.022), (0.117, -0.018), (0.116, 0.02)]
    o = lathe(name + "_hsh", FU.MU.MI.round6(P, 3), m[key], e, (0, 0, 0), 64, False)
    for v in o.data.vertices:
        v.co.y *= 1.14
        if v.co.y > 0.04 and v.co.z < 0.02:                     # lower at the back
            v.co.z -= 0.030 * min(1.0, (v.co.y - 0.04) / 0.07)
    rows = []
    for w in (-0.017, 0.017):
        rows.append([(w, -C(a) * 0.1288 * 1.142, S(a) * 0.1295 + 0.001) for a in np.linspace(0.02, PI - 0.02, 40)])
    D.loft(name + "_hst", rows, m["ct_cream"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0022
    for s in (-1, 1):
        D.tube(name + "_hstr", D.bez([V3((s * 0.112, -0.030, 0.0)), V3((s * 0.104, -0.045, -0.075)), V3((s * 0.066, -0.075, -0.170)), V3((0, -0.088, -0.200))], 18), 0.0042, m["ct_tyre"], e)
    return e


def kid(m, who):
    """me: eleven, striped shirt, red helmet. ines: ten, yellow shirt, teal helmet."""
    if who == "me":
        p = SL.pupil(m, "ctm", 0.84, "fu_skin", "fu_hand", "fu_nail", "fu_hairm", "boy", "ct_tee", "ct_jeans", "ct_shoea", iris="fu_iris")
        helmet(m, p, "ct_hel1", "ctm")
    else:
        p = SL.pupil(m, "cti", 0.79, "ct_skin2", "ct_hand2", "ct_nail2", "fu_hairm", "girl", "ct_tee2", "ct_olive", "ct_shoeb", iris="fu_iris")
        helmet(m, p, "ct_hel2", "cti")
    ob = p.objs
    hl = [o for o in fam(p.h.head) if "_h" in o.name and o.name.startswith((p.nm + "_hsh", p.nm + "_hst"))]
    p.objs = lambda: list({*ob(), *hl})
    return p


def ride(p, M, x, face=None, hands=(None, None), head=0.0, nod=0.0, lean=0.0, hint=(0.55, 0.45, -0.60), y=0.40, z=0.360):
    """Sits in the racer whose matrix is M (it goes along M's -Y), at x."""
    a = math.atan2(M[1][0], M[0][0])
    f = M.to_3x3() @ V3((0, -1, 0))
    dn = math.atan2(-f.z, math.hypot(f.x, f.y))                 # the car's nose points down
    at = M @ V3((x, y, z))
    k = p.k * 0.70
    ln = dn + lean
    up = V3((S(a) * S(ln), -C(a) * S(ln), C(ln)))               # from the feet to the hips
    o = at - up * k
    p.stand(o.x, o.y, a, o.z, nod, head, 0.0, hands, hint, None, None, ln, face)
    PU.seated(p, 1.0)
    bpy.context.view_layer.update()


class Dad(GT.Man):
    """An orange vest, a white helmet, yellow cups on his ears. ears: 1 on, 0 pushed up."""

    def __init__(self, m):
        super().__init__(dict(m, leather=m["fu_bark"], inkk=m["fu_char"], nnail=m["fu_nail"]), "ctd", 1.08, (0.480, 0.290, 0.195), "ct_navy", "ct_trou", "fu_hairm", "deacon", (((0.050, -0.055, -0.045), (0.005, -0.003, 0.0), 0.026), ((0.0, -0.100, -0.030), (0, -0.003, -0.002), 0.018)), 33)
        r = self.g.root
        tab = [(0.835, 0.222, 0.156, 0.002), (0.95, 0.214, 0.152, 0.002), (1.08, 0.212, 0.152, 0.0), (1.18, 0.212, 0.152, 0.0), (1.25, 0.204, 0.143, 0.0), (1.295, 0.184, 0.124, 0.0), (1.322, 0.150, 0.107, 0.0), (1.340, 0.112, 0.094, 0.0), (1.350, 0.090, 0.084, 0.0)]
        TI._loft("ctd_vest", TI.fine(tab, 5), m["ct_vest"], r, 72, 0.90, 0.010, 3, False)
        fi = np.array(TI.fine(tab, 5))
        for z in (0.965, 1.115):
            band = [(q, *[float(np.interp(q, fi[:, 0], fi[:, j])) + e_ for j, e_ in ((1, 0.0045), (2, 0.0045), (3, 0.0))]) for q in np.linspace(z - 0.026, z + 0.026, 5)]
            TI._loft("ctd_refl", band, m["ct_refl"], r, 72, 0.90, 0.010, 3, False)
        h = self.h.head
        P = [(0.0001, 0.150), (0.040, 0.147), (0.080, 0.128), (0.104, 0.094), (0.113, 0.052), (0.114, 0.030), (0.1365, 0.022), (0.1370, 0.017), (0.1130, 0.022), (0.108, 0.05)]
        e = self.cap = H.empty("ctd_hel", h)
        e.matrix_local = tr((0, 0.014, 0.026)) @ rot(-0.10, 4, "X")
        o = lathe("ctd_helm", FU.MU.MI.round6(P, 3), m["ct_hat"], e, (0, 0, 0), 64, False)
        for v in o.data.vertices:
            v.co.y *= 1.12
            if v.co.y < -0.10 and v.co.z < 0.035:
                v.co.y -= 0.024 * max(0.0, -v.co.y - 0.10) / 0.05
        for x in (-0.022, 0.022):
            D.tube("ctd_rib", [V3((x, 0.1165 * 1.12 * C(a) * 0.985, 0.036 + 0.114 * S(a))) for a in np.linspace(0.25, PI - 0.25, 26)], 0.0060, m["ct_hat"], e)
        self.cups = H.empty("ctd_cups", h)
        for s in (-1, 1):
            lathe("ctd_cup", [(0.0001, 0.034), (0.026, 0.033), (0.036, 0.024), (0.038, 0.006), (0.040, 0.0), (0.040, -0.012), (0.030, -0.016)], m["ct_ear"], self.cups, (0, 0, 0), 32, False).matrix_local = tr((s * 0.093, 0.020, -0.014)) @ rot(s * PI / 2, 4, "Y") @ Matrix.Diagonal((1.22, 1, 1, 1))
            lathe("ctd_cupb", [(0.0385, 0.001), (0.0415, 0.0), (0.0415, -0.012), (0.030, -0.018), (0.024, -0.017)], m["ct_machd"], self.cups, (0, 0, 0), 32, False).matrix_local = tr((s * 0.093, 0.020, -0.014)) @ rot(s * PI / 2, 4, "Y") @ Matrix.Diagonal((1.22, 1, 1, 1))
        D.tube("ctd_bow", [V3((0.128 * C(a), 0.020 + 0.012 * S(a), -0.010 + 0.200 * S(a))) for a in np.linspace(0.0, PI, 40)], 0.0058, m["ct_machd"], self.cups)

    def pose(self, M, face=None, ears=1.0, **kw):
        super().pose(M, face, None, **kw)
        self.cups.matrix_local = tr((0, 0.004 * (1 - ears), 0.0)) @ rot(-0.95 * (1 - ears), 4, "X")
        bpy.context.view_layer.update()

    def objs(self):
        return super().objs()


class Baker(BK.Mama):
    """Up since three in the morning: a white cap, a white apron, flour to the elbows."""

    def __init__(self, m):
        def full(v):                                            # sixty, and she likes her own bread
            for a, b_, r in (((0.046, -0.050, -0.058), (0.0085, -0.0050, 0.0), 0.030), ((0.040, -0.040, -0.086), (0.0035, -0.0020, 0.003), 0.026), ((0.0, -0.078, -0.098), (0.0, -0.001, 0.005), 0.026), ((0.0, -0.105, -0.022), (0.0, 0.003, 0.002), 0.014)):
                v = SO.bump(v, a, b_, r)
            return v

        was, BK.HeadA = BK.HeadA, lambda *a, **k: SO.warped(full, FU.MomHead, *a, **k)
        try:
            super().__init__(dict(m, boyskin=m["ct_bskin"], nnail=m["fu_nail"], knitm=m["ct_dress"], jeans=m["ct_navy"], hairc=m["ct_grey"], iris=m["fu_iris"], sock=m["fu_bark"], work=m["fu_bark"], aprn=m["ct_apron"], steel=m["ct_steel"], ivory=m["ct_cream"]))
        finally:
            BK.HeadA = was
        h = self.h.head
        rows = []
        for q, z, w in ((0.0915, 0.078, 0.0), (0.0955, 0.084, 0.0), (0.0965, 0.100, 0.0), (0.0965, 0.112, 0.0), (0.1010, 0.120, 0.003), (0.1045, 0.134, 0.0045), (0.1000, 0.148, 0.005), (0.0850, 0.159, 0.004), (0.0600, 0.166, 0.003), (0.0350, 0.1695, 0.0015), (0.0150, 0.1710, 0.0004), (0.0003, 0.1714, 0.0)):
            rows.append([(C(a) * (q + w * C(13 * a)), 0.020 + S(a) * (q + w * C(13 * a)) * 1.10, z - 0.030 * S(a) * -0.4) for a in [2 * PI * i / 104 for i in range(104)]])
        self.hat = D.loft("ctb_cap", rows, m["ct_apron"], h, cap=False)


# ---------------------------------------------------------------- cones
def conemesh(m):
    """0.70 high, a white band, a square foot, an amber lamp on top. One mesh."""
    e = H.empty("ct_ctmp")
    bx("a", (0, 0, 0.020), (0.40, 0.40, 0.040), m["ct_cob"], e, 0.012)
    rr = lambda z: float(np.interp(z, (0.035, 0.70), (0.148, 0.030)))    # noqa: E731
    zs = [0.035, 0.12, 0.26, 0.262, 0.40, 0.402, 0.50, 0.502, 0.56, 0.562, 0.70]
    o = lathe("b", [(rr(z), z) for z in zs] + [(0.0001, 0.70)], m["ct_cone"], e, (0, 0, 0), 40, False)
    o.data.materials.append(m["ct_band"])
    for p in o.data.polygons:
        if 0.262 < p.center.z < 0.40 or 0.502 < p.center.z < 0.56:
            p.material_index = 1
    lathe("c", [(0.034, 0.690), (0.036, 0.730), (0.030, 0.735)], m["ct_cob"], e, (0, 0, 0), 24, False)
    lathe("d", [(0.031, 0.732), (0.036, 0.755), (0.036, 0.800), (0.026, 0.828), (0.0001, 0.836)], m["ct_amb"], e, (0, 0, 0), 24, False)
    obs = [q for q in fam(e) if q.type == "MESH"]
    bpy.context.view_layer.update()
    j = _join(obs)
    bpy.data.objects.remove(e)
    return j


def _join(obs):
    dg = bpy.context.evaluated_depsgraph_get()
    V_, F_, M_, S_, ms, n = [], [], [], [], [], 0
    for o in obs:
        me = o.evaluated_get(dg).to_mesh()
        for k in o.data.materials:
            if k not in ms:
                ms.append(k)
        V_ += [tuple(o.matrix_world @ v.co) for v in me.vertices]
        F_ += [tuple(n + i for i in p.vertices) for p in me.polygons]
        M_ += [ms.index(o.data.materials[p.material_index]) for p in me.polygons]
        S_ += [p.use_smooth for p in me.polygons]
        n = len(V_)
    out = bpy.data.meshes.new("ct_join")
    out.from_pydata(V_, [], F_)
    for k in ms:
        out.materials.append(k)
    out.polygons.foreach_set("material_index", M_), out.polygons.foreach_set("use_smooth", S_)
    for o in list(obs):
        bpy.data.objects.remove(o)
    return out


ROWY = [y for y in np.arange(4.0, 134.0, 5.0) if not 92.5 < y < 100.0]
ROWS = [(s * (RW - 0.32), float(y)) for y in ROWY for s in (-1, 1)]


class Cones:
    """The two rows along the road, and n loose ones. rows(on); loose([(matrix)]) ; light(t, camera, k): their lamps wink, not all together."""

    def __init__(self, m, n=12):
        self.me = conemesh(m)
        self.row = W.scatter("ct_rows", self.me, [(x, y, gz(y), 1.0, 0.13 * S(37 * i)) for i, (x, y) in enumerate(ROWS)])
        self.one = []
        for i in range(n):
            o = bpy.data.objects.new(f"ct_cone{i}", self.me)
            bpy.context.scene.collection.objects.link(o)
            self.one.append(o)
        self.gl = Glows("ct_cgl", len(ROWS) + n + 30, (1.0, 0.40, 0.05))
        self.li = [BZ.lamp(f"ct_cli{i}", "POINT", (1.0, 0.45, 0.08), 0.0, 0.03) for i in range(6)]
        self.at = []
        self.rows(False), self.loose()

    def rows(self, on_, lo=-99, hi=999):
        self.on = on_
        show([self.row, *self.row.children], on_)

    def loose(self, L=()):
        self.at = [M @ V3((0, 0, 0.78)) for M in L]
        for i, o in enumerate(self.one):
            o.matrix_world = L[i] if i < len(L) else FAR
            o.hide_render = o.hide_viewport = i >= len(L)

    def light(self, t, cam, k=1.0, power=2.2, extra=()):
        P = ([(x, y, gz(y) + 0.78) for x, y in ROWS] if self.on else []) + [tuple(p) for p in self.at] + [tuple(p) for p in extra]
        if not P or k <= 0:
            self.gl.set()
            for q in self.li:
                q.data.energy, q.matrix_world = 0.0, FAR
            return
        P = np.array(P)
        w = np.array([0.55 + 0.45 * S(3.4 * t + 1.7 * i) for i in range(len(P))])    # a soft swell, never a flash
        self.gl.set(P, 0.34, 0.34 * k * w, cam)
        d = np.linalg.norm(P - np.array(tuple(cam)), axis=1)
        for q, i in zip(self.li, list(np.argsort(d)[:6]) + [None] * 6):
            if i is None or d[i] > 40:
                q.data.energy, q.matrix_world = 0.0, FAR
            else:
                q.matrix_world, q.data.energy = tr(V3(P[i]) + V3((0, 0, 0.06))), power * k * w[i] * float(np.clip((40 - d[i]) / 10, 0, 1))


# ---------------------------------------------------------------- houses seen from above or from afar
def hut(m, w, d, h, seed):
    """One small house: (walls mesh, roof mesh). Middle at the origin, front to -Y; the walls are cut fine enough to carry painted light."""
    v, f = [], []

    def quad(a, b, n, k):
        """a..b along the ground, k rows up."""
        o = len(v)
        for j in range(k + 1):
            for i in range(n + 1):
                p = V3(a).lerp(V3(b), i / n)
                v.append((p.x, p.y, h * j / k))
        for j in range(k):
            for i in range(n):
                q = o + j * (n + 1) + i
                f.append((q, q + 1, q + n + 2, q + n + 1))
    x, y = w / 2, d / 2
    n1, n2 = max(2, int(w / 1.3)), max(2, int(d / 1.3))
    for a, b, n in (((-x, -y, 0), (x, -y, 0), n1), ((x, -y, 0), (x, y, 0), n2), ((x, y, 0), (-x, y, 0), n1), ((-x, y, 0), (-x, -y, 0), n2)):
        quad(a, b, n, 3)
    top = h + 0.36 * d / 2
    for s in (-1, 1):
        o = len(v)
        v += [(s * x, -y, h), (s * x, y, h), (s * x, 0, top)]
        f.append((o, o + 1, o + 2) if s > 0 else (o + 1, o, o + 2))
    wa = bpy.data.meshes.new("ct_hw")
    wa.from_pydata(v, [], f)
    v, f, ov = [], [], 0.42                                     # the roof: ribs of tiles running down both ways
    nx = int((w + 2 * ov) / 0.42) * 2
    for s in (-1, 1):
        o = len(v)
        for j in range(5):
            u = j / 4
            for i in range(nx + 1):
                X_ = -x - ov + (w + 2 * ov) * i / nx
                v.append((X_, s * (y + ov) * u, top + 0.10 - 0.36 * (y + ov) * u + (0.055 if i % 2 else 0.0) - 0.02 * noise.noise((X_, s * u * 4, seed))))
        for j in range(4):
            for i in range(nx):
                q = o + j * (nx + 1) + i
                f.append((q, q + nx + 1, q + nx + 2, q + 1) if s < 0 else (q, q + 1, q + nx + 2, q + nx + 1))
    ro = bpy.data.meshes.new("ct_hr")
    ro.from_pydata(v, [], f)
    return wa, ro


SIZES = ((6.4, 5.2, 3.0), (7.6, 5.6, 3.2), (5.4, 5.0, 4.6), (8.6, 5.4, 3.0))


def huts(m, spots, L, par, off=(0, 0, 0), seed=3, lit=0.42):
    """spots: (x, y, z, turn, kind, colour). L: the lamps (n, 3) in the same coordinates."""
    r = random.Random(seed)
    kinds = [hut(m, *s_, 7 * i) for i, s_ in enumerate(SIZES)]
    wn, wd = [], []
    for k, (w, d, h) in enumerate(SIZES):
        for c in range(len(m["ct_walls"])):
            sp = [(x, y, z, 1.0, a, 0.0) for x, y, z, a, kk, cc in spots if kk == k and cc == c]
            if sp:
                me = kinds[k][0].copy()
                me.materials.append(m["ct_walls"][c])
                o = D.merged("ct_hws", me, sp)
                o.parent = par
                bake(o, L)
        for c in range(3):
            sp = [(x, y, z, 1.0, a, 0.0) for i, (x, y, z, a, kk, cc) in enumerate(spots) if kk == k and i % 3 == c]
            if sp:
                me = kinds[k][1].copy()
                me.materials.append(m["ct_roofs"][c])
                o = D.merged("ct_hrs", me, sp)
                o.parent = par
                bake(o, L)
    for x, y, z, a, k, c in spots:                              # windows and doors
        w, d, h = SIZES[k]
        R = tr((x, y, z)) @ rot(a, 4, "Z")
        for side, L_ in ((0, w), (1, d), (2, w), (3, d)):
            M = R @ rot(side * PI / 2, 4, "Z")
            ed = d / 2 if side % 2 == 0 else w / 2
            for i in range(int(L_ / 2.3)):
                u = (i + 0.5) / int(L_ / 2.3) * L_ - L_ / 2
                for zz in ((1.5,) if h < 4 else (1.4, 3.3)):
                    door = side == 0 and i == 0 and zz < 2
                    q = [M @ V3(p) for p in ((u - 0.42, -ed - 0.02, zz - (1.5 if door else 0.5)), (u + 0.42, -ed - 0.02, zz - (1.5 if door else 0.5)), (u + 0.42, -ed - 0.02, zz + 0.55), (u - 0.42, -ed - 0.02, zz + 0.55))]
                    (wn if r.random() < lit and not door else wd).append(q)
    for nm, q, mt in (("ct_hwin", wn, "ct_winl"), ("ct_hwid", wd, "ct_dark")):
        if q:
            E.solid(nm, [tuple(p) for a in q for p in a], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(len(q))], m[mt], par, False)


def crowns(m, rng, spots, par, key="ct_leaf", n=420):
    """Round trees and bushes: (x, y, z, size)."""
    for k in range(3):
        me = MA.bush(rng, dict(leaf=m[key]), n, (0.9, 0.9, 0.8))
        sp = [(x, y, z + 0.55 * s, s, 6.28 * noise.noise((x, y, 1.0)), 0.0) for i, (x, y, z, s) in enumerate(spots) if i % 3 == k]
        if sp:
            o = D.merged("ct_bush", me, sp)
            o.parent = par


def backing(m, r, M, L, h, col, seed, deep=3.1):
    """What stands behind a painted front: the rest of the roof and two gables."""
    e = H.empty("ct_back", r)
    e.matrix_local = M
    q_ = m["_an"]
    zz = lambda y: h + 0.02 + 0.42 * (np.minimum(y, 2 * deep - y) + 0.58)    # noqa: E731
    V.grid("ct_brf", int(L / 0.185) * 4, 26, lambda u, v: (L * u, 1.10 + (2 * deep - 0.62) * v, zz(1.10 + (2 * deep - 0.62) * v) + 0.055 * np.abs(np.sin(PI * L * u / 0.185)) - 0.012), q_["rtile"]).parent = e
    P = [(0.0, -0.75), (0.0, h + 0.18), (deep, float(zz(deep)) - 0.07), (2 * deep, h + 0.18), (2 * deep, -0.75)]
    for x, k in ((0.004, 1), (L - 0.004, -1)):
        E.solid("ct_gab", [(x, y, z) for y, z in P], [tuple(range(5))[::k]], q_[col], e, False)
    E.solid("ct_bkw", [(0, 2 * deep, -0.75), (L, 2 * deep, -0.75), (L, 2 * deep, h + 0.2), (0, 2 * deep, h + 0.2)], [(1, 0, 3, 2)], q_[col], e, False)


# ---------------------------------------------------------------- the new road
class Road:
    """set(on, day): the hill, the road, the two rows of houses, the alley, the yard. shutters(k): 0 open, 1 shut."""

    def __init__(self, m, rng):
        r = self.root = H.empty("ct_roadset")
        self.m = m
        q_ = m["_an"]
        r2 = random.Random(9)

        def ground(u, v):
            x, y = -70 + 140 * u, -58 + 330 * v
            z = np.array([gz(q) for q in np.ravel(y)]).reshape(np.shape(y))
            a = np.maximum(0, np.abs(x) - 4.6)
            top = np.clip((66 - y) / 10, 0, 1)
            n_ = V.nz(np.ravel(x) * 0.11, np.ravel(y) * 0.11 + 4, 1.0)
            side = np.where(x < 0, 0.13, -0.055) * a * top + 0.9 * top * np.clip(a / 6, 0, 1) * np.reshape(n_, np.shape(x))
            return x, y, z - 0.045 + side - 0.03 * np.clip(a, 0, 1)
        V.grid("ct_ground", 130, 220, ground, m["ct_green"]).parent = r
        strip("ct_bank", [(-5.6, -0.10), (-4.6, 0.015), (-RW, 0.03)], -40, 192, m["ct_dirt"], r, 0.0, 1.0), strip("ct_bank", [(RW, 0.03), (4.6, 0.015), (5.6, -0.10)], -40, 192, m["ct_dirt"], r, 0.0, 1.0)
        strip("ct_road", [(-RW, 0.0), (-1.6, 0.035), (0, 0.045), (1.6, 0.035), (RW, 0.0)], -40, 200, m["ct_tar"], r, 0.02, 0.8)
        for x0, x1, a, b in ((-RW - 0.18, -RW, 62, 128), (RW, RW + 0.18, 62, AY0 - 0.2), (RW, RW + 0.18, AY1 + 0.2, 128)):
            strip("ct_kerb", [(x0 - 0.02, 0.0), (x0, 0.13), (x1, 0.13), (x1 + 0.01, 0.0)], a, b, m["ct_kerb"], r, 0.02, 1.0)
        self.line = strip("ct_line", [(-0.075, 0.0), (0.075, 0.0)], -40, YARD - 0.6, m["ct_line"], r, 0.071, 0.8)
        an = lambda s, a, b, col, seed, door=None, wins=(), lit=(), h=3.5, dcol="wood": self._front(m, r, s, a, b, col, seed, door, wins, lit, h, dcol)    # noqa: E731
        an(1, 70, 76.5, "teal", 3, 1.4, (4.4,), (0,)), an(1, 76.5, 82, "ochre1", 4, 4.0, (1.6,)), an(1, 82, 88.4, "rose", 5, 1.2, (3.3, 5.2), (1,), 3.8, "green"), an(1, 88.4, AY0, "indigo", 6, 4.8, (1.7,), (0,))
        an(1, AY1, 104, "terra", 7, 1.3, (3.2, 5.0), (0,)), an(1, 104, 110, "cream", 8, 4.3, (1.7,)), an(1, 110, 116.5, "ochre1", 9, 1.3, (4.0,), (0,)), an(1, 116.5, 123, "teal", 10, 4.9, (1.8,))
        an(-1, 69, 75, "terra", 11, 4.4, (1.8,), (0,)), an(-1, 75, 81.5, "cream", 12, 1.4, (4.3,)), an(-1, 81.5, 87.6, "indigo", 13, 4.6, (1.8,), (0,), 3.7), an(-1, 87.6, 92.2, "ochre1", 14, 1.2, (3.2,))
        an(-1, 99.8, 106, "teal", 15, 1.3, (4.1,), (0,), 3.6, "green"), an(-1, 106, 112.4, "rose", 16, 4.7, (1.9,)), an(-1, 112.4, 118, "ochre1", 17, 1.3, (3.8,), (0,)), an(-1, 118, 124, "indigo", 18, 4.5, (1.7,))
        self._bakery(m, r)
        # the alley: two walls with a roof each, a third across its end
        za = gz(AY) - 0.02
        self.za = za
        AN.house(r, q_, tr((HF + 13.6, AY0, za)) @ rot(PI, 4, "Z"), 13.6, "ochre1", 21, 5.2, (2.0, 8.4, 11.4), 3.4, (0,), False)
        AN.house(r, q_, tr((HF, AY1, za)), 13.6, "teal", 22, 9.6, (2.4, 5.6), 3.4, (1,), False, "green")
        AN.house(r, q_, tr((HF + 13.0, AY1 + 0.8, za)) @ rot(-PI / 2, 4, "Z"), 4.8, "rose", 23, 2.4, (), 3.5)
        bx("ct_alley", (HF + 6.4, AY, za - 0.03), (14.4, AY1 - AY0, 0.10), q_["street"], r, 0)
        strip("ct_apr", [(RW - 0.02, 0.035), (HF + 0.1, 0.050)], AY0 - 0.2, AY1 + 0.2, q_["street"], r, 0.02, 0.5)
        self.al = [AN.lantern(r, q_, tr((HF + 3.4, AY1, za + 2.62)), "ct_lan"), AN.lantern(r, q_, tr((HF + 9.4, AY0, za + 2.62)) @ rot(PI, 4, "Z"), "ct_lan")]
        self.al = [V3((HF + 3.4, AY1 - 0.42, za + 2.62)), V3((HF + 9.4, AY0 + 0.42, za + 2.62))]
        # street lamps down there, and the rest of the town behind the rows
        self.sl = []
        L = [(s * 20 + 5 * S(k * 2.1), 74 + 9.0 * k, gz(74 + 9.0 * k) + 4.0) for k in range(14) for s in (-1, 1)] + [(s * 38 + 6 * S(k * 1.3), 70 + 11 * k, gz(70 + 11 * k) + 4.0) for k in range(12) for s in (-1, 1)]
        L = np.array(L)
        sp = []
        for i in range(900):
            x, y = r2.choice((-1, 1)) * r2.uniform(12, 62), r2.uniform(70, 212)
            if abs(x) < 9.5 or (x > 0 and x < 24 and 88 < y < 104) or any((x - a[0]) ** 2 + (y - a[1]) ** 2 < 74 for a in sp):
                continue
            sp.append((x, y, gz(y) - 0.2, r2.choice((0, PI / 2, PI, -PI / 2)) + r2.uniform(-0.5, 0.5), r2.randrange(4), r2.randrange(7)))
        huts(m, sp, L, r, seed=5)
        lathe("ct_blb", [(0.0001, 0.16), (0.10, 0.12), (0.16, 0.0), (0.10, -0.12), (0.0001, -0.16)], m["ct_bulb"], r, (0, 0, 0), 12, False).hide_render = True
        o = [q for q in fam(r) if q.name.startswith("ct_blb")][0]
        self.bul = W.scatter("ct_blbs", o.data, [(*p, 1.0, 0.0) for p in L])
        self.bul.parent = r
        bpy.data.objects.remove(o)
        self.gl = Glows("ct_tgl", len(L), (1.0, 0.55, 0.20))
        self.L = L
        # grass, bushes, a low wall at the top
        tm = [D.tuft(rng, m["ct_blade"], 9, 0.34, 0.6) for _ in range(3)]
        for k, me in enumerate(tm):
            pts = []
            for i in range(2600):
                s = r2.choice((-1, 1))
                x, y = s * (5.0 + r2.random() ** 1.7 * 22), r2.uniform(-30, 66)
                pts.append((x, y, self.hill(x, y) - 0.02, r2.uniform(0.7, 1.7), r2.uniform(0, 6.28)))
            W.scatter(f"ct_tuft{k}", me, pts).parent = r
        crowns(m, rng, [(x, y, self.hill(x, y) - 0.1, r2.uniform(0.8, 2.3)) for x, y in [(r2.choice((-1, 1)) * r2.uniform(8.0, 34), r2.uniform(-25, 64)) for _ in range(90)]], r)
        self._yard(m, r)
        self.glow = [HU.halo(f"ct_alh{i}", (1.0, 0.58, 0.22)) for i in range(2)]
        self.li = [BZ.lamp(f"ct_all{i}", "POINT", (1.0, 0.62, 0.28), 0.0, 0.06) for i in range(2)]
        self.shutters(0.0)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.night = [self.bul, *self.bul.children]

    @staticmethod
    def hill(x, y):
        a, top = max(0.0, abs(x) - 4.6), min(1.0, max(0.0, (66 - y) / 10))
        n_ = float(V.nz(np.array([x * 0.11]), np.array([y * 0.11 + 4]), 1.0)[0])
        return gz(y) - 0.045 + (0.13 if x < 0 else -0.055) * a * top + 0.9 * top * min(1.0, a / 6) * n_

    @staticmethod
    def _front(m, r, s, a, b, col, seed, door, wins, lit, h, dcol):
        z = gz(a) + 0.02
        M = tr((HF, b, z)) @ rot(-PI / 2, 4, "Z") if s > 0 else tr((-HF, a, z)) @ rot(PI / 2, 4, "Z")
        AN.house(r, m["_an"], M, b - a, col, seed, door, wins, h, lit, True, dcol)
        backing(m, r, M, b - a, h, col, seed)
        bx("ct_plinth", (s * (HF - 0.36), (a + b) / 2, z - 0.36), (0.74, b - a, 0.72), m["ct_kerb"], r, 0), bx("ct_plinth", (s * (HF + 0.10), (a + b) / 2, z - 0.36), (0.22, b - a, 0.72), m["ct_kerb"], r, 0)

    def _bakery(self, m, r):
        """The front opposite the alley: a door, a wide window full of bread, two shutters."""
        q_ = m["_an"]
        a, b = 92.2, 99.8
        z = self.zb = gz(a) + 0.02
        M = tr((-HF, a, z)) @ rot(PI / 2, 4, "Z")
        e = self.bk = H.empty("ct_bak", r)
        e.matrix_local = M
        L, h = b - a, 3.9
        x0, x1, z0, z1 = 3.15, 5.95, 0.92, 2.42                 # the window
        self.win = (x0, x1, z0, z1)
        E.wall("ct_bwall", 0, L, h, [(1.05, 2.15, 0.0, 2.35), (x0, x1, z0, z1)], m["ct_bak"], e, 0.012, 31, 0.14, 0.26)
        for x in (1.325, 1.875):                                # the door, half glass
            bx("ct_bdo", (x, 0.205, 0.52), (0.535, 0.050, 1.02), m["ct_shut"], e, 0.006), bx("ct_bdo", (x, 0.205, 2.20), (0.535, 0.050, 0.24), m["ct_shut"], e, 0.006)
            for k in (-1, 1):
                bx("ct_bdo", (x + k * 0.236, 0.205, 1.55), (0.064, 0.050, 1.08), m["ct_shut"], e, 0.006)
            bx("ct_bdw", (x, 0.215, 1.55), (0.42, 0.010, 1.06), m["ct_warm"], e, 0)
        for x in (0.98, 2.22):
            bx("ct_bja", (x, -0.012, 1.20), (0.14, 0.055, 2.42), m["ct_cream"], e, 0.01)
        bx("ct_bja", (1.60, -0.012, 2.47), (1.38, 0.062, 0.17), m["ct_cream"], e, 0.01)
        bx("ct_bst", (1.60, -0.20, 0.10), (1.40, 0.42, 0.20), q_["walk"], e, 0.02)
        for x in (x0 - 0.05, x1 + 0.05):
            bx("ct_bja", (x, -0.012, (z0 + z1) / 2), (0.10, 0.055, z1 - z0 + 0.02), m["ct_cream"], e, 0.01)
        bx("ct_bja", ((x0 + x1) / 2, -0.012, z1 + 0.06), (x1 - x0 + 0.22, 0.062, 0.13), m["ct_cream"], e, 0.01), bx("ct_bsi", ((x0 + x1) / 2, -0.07, z0 - 0.04), (x1 - x0 + 0.26, 0.24, 0.08), m["ct_cream"], e, 0.012)
        bx("ct_bin", ((x0 + x1) / 2, 1.05, 1.65), (x1 - x0 + 0.8, 0.04, 2.0), m["ct_cream"], e, 0)       # the shop behind
        for k in (-1, 1):
            bx("ct_bin", ((x0 + x1) / 2 + k * (x1 - x0 + 0.5) / 2, 0.66, 1.65), (0.04, 0.80, 2.0), m["ct_cream"], e, 0)
        bx("ct_bin", ((x0 + x1) / 2, 0.66, 2.62), (x1 - x0 + 0.5, 0.80, 0.04), m["ct_cream"], e, 0)
        rg = random.Random(4)
        for j, zz in enumerate((z0 + 0.02, 1.52)):              # two shelves
            bx("ct_bsh", ((x0 + x1) / 2, 0.60 + 0.10 * j, zz), (x1 - x0 + 0.3, 0.52, 0.030), m["ct_old"], e, 0.004)
            for i in range(7 if j == 0 else 9):
                x = x0 + 0.22 + (x1 - x0 - 0.44) * i / (6 if j == 0 else 8)
                kk = (i + j) % 3
                if kk == 0:                                     # a round loaf with a cross
                    o = lathe("ct_lo", [(0.0001, 0.0), (0.12, 0.0), (0.150, 0.03), (0.148, 0.07), (0.11, 0.115), (0.05, 0.135), (0.0001, 0.138)], m["ct_loaf"], e, (x, 0.56 + 0.10 * j, zz + 0.016), 30, False)
                elif kk == 1:                                   # long ones, stood on end in a row
                    for q in (-1, 0, 1):
                        o = lathe("ct_lo", [(0.0001, -0.20), (0.028, -0.185), (0.042, -0.10), (0.044, 0.08), (0.030, 0.185), (0.0001, 0.20)], m["ct_loaf"], e, (0, 0, 0), 20, False)
                        o.matrix_local = tr((x + 0.085 * q, 0.62 + 0.10 * j, zz + 0.215)) @ rot(-0.18 + 0.03 * rg.random(), 4, "X") @ rot(0.05 * q, 4, "Y")
                else:
                    for q in range(5):
                        lathe("ct_lo", [(0.0001, 0.0), (0.045, 0.0), (0.060, 0.02), (0.050, 0.055), (0.0001, 0.070)], m["ct_loaf"], e, (x - 0.09 + 0.09 * (q % 3) + 0.045 * (q // 3), 0.46 + 0.10 * (q // 3) + 0.10 * j, zz + 0.016 + 0.045 * (q // 3)), 20, False)
        nx, ny = int(L / 0.185) * 8, 21
        V.grid("ct_broof", nx, ny, lambda u, v: (L * u, -0.58 + 1.75 * v, h + 0.02 + 0.42 * 1.75 * v + 0.060 * np.abs(np.sin(PI * L * u / 0.185)) - 0.030 * (v * 5 % 1)), q_["rtile"]).parent = e
        bx("ct_bsof", (0, 0, 0), (L, 1.65, 0.03), q_["woodx"], e, 0).matrix_local = tr((L / 2, 0.24, h + 0.27)) @ rot(math.atan(0.42), 4, "X")
        bx("ct_bwk", (L / 2, -0.36, 0.06), (L, 0.72, 0.14), q_["walk"], e, 0.02)
        bx("ct_plinth", (L / 2, -0.36, -0.36), (L, 0.74, 0.72), m["ct_kerb"], e, 0), bx("ct_plinth", (L / 2, 0.10, -0.36), (L, 0.22, 0.72), m["ct_kerb"], e, 0)
        backing(m, r, M, L, h, "terra", 31)
        # a painted sign: a loaf on a board
        bx("ct_sgn", ((x0 + x1) / 2, -0.030, 3.02), (2.30, 0.045, 0.62), m["ct_nav"], e, 0.02), bx("ct_sgn", ((x0 + x1) / 2, -0.036, 3.02), (2.18, 0.045, 0.50), m["ct_cream"], e, 0.015)
        cx = (x0 + x1) / 2
        E.solid("ct_sgl", [(cx + 0.40 * C(t) * (1 + 0.05 * S(3 * t)), -0.0600, 3.00 + (0.155 if S(t) > 0 else 0.10) * S(t)) for t in np.linspace(0, 2 * PI, 49)[:-1]], [tuple(range(47, -1, -1))], m["ct_loaf"], e, False)
        for k in range(4):
            E.solid("ct_sgc", [(cx - 0.24 + 0.15 * k + dx, -0.0615, 3.02 + dz) for dx, dz in ((-0.035, 0.09), (-0.010, 0.10), (0.045, -0.02), (0.020, -0.03))], [(3, 2, 1, 0)], m["ct_cream"], e, False)
        # the shutters: shut, they show a wheel with a crack through the middle
        self.sh = []
        cz, R_ = (z0 + z1) / 2, 0.66
        for s, hx in ((-1, x0 + 0.01), (1, x1 - 0.01)):
            w = (x1 - x0) / 2 - 0.02
            q = H.empty("ct_shu", e, (hx, -0.055, cz))
            for i in range(5):
                bx("ct_shb", (-s * w * (i + 0.5) / 5, 0, 0), (w / 5 - 0.006, 0.030, z1 - z0 + 0.04), m["ct_shut"], q, 0.004)
            for zz in (-0.52, 0.52):
                bx("ct_shc", (-s * w / 2, 0.026, zz), (w - 0.06, 0.022, 0.11), m["ct_shut"], q, 0.004)
            v, uv = [], []                                      # half a wheel, its inner edge a zigzag
            zg = [(-R_, 0.0), (-0.40, 0.060), (-0.16, -0.045), (0.06, 0.070), (0.30, -0.040), (R_, 0.02)]
            P = [(dx - s * 0.030, dz) for dz, dx in zg if abs(dz) < R_ * 0.995]
            arc = [(s * R_ * S(t), -R_ * C(t)) for t in np.linspace(0.03, PI - 0.03, 40)]
            out = arc + P[::-1]
            for dx, dz in out:                                  # in the shutter's own frame: the middle of the window is at -s*(w+0.01)
                dx = max(dx, 0.012) if s > 0 else min(dx, -0.012)
                v.append((-s * (w + 0.01) + dx, -0.0185, dz)), uv.append((0.5 + dx / (2 * R_), 0.5 + dz / (2 * R_)))
            o = E.solid("ct_shw", v, [tuple(range(len(v))) if s < 0 else tuple(range(len(v) - 1, -1, -1))], m["ct_wheel"], q, False)
            lay = o.data.uv_layers.new(name="UVMap")
            for l_ in o.data.loops:
                lay.data[l_.index].uv = uv[l_.vertex_index]
            for zz in (-0.52, 0.52):
                D.tube("ct_shh", [V3((0, 0.0, zz)), V3((-s * 0.30, -0.0215, zz))], 0.008, q_["forge"], q)
            self.sh.append((q, s))
        bpy.context.view_layer.update()
        show_ = lambda o: float(np.mean([(o.matrix_local @ q.co).z for q in o.data.vertices]))    # noqa: E731
        self.up = [o for o in fam(e) if o.type == "MESH" and o.name.startswith(("ct_bsh", "ct_lo")) and show_(o) > 1.45]    # the upper shelf

    def edges(self):
        """Where a cord is tied to each shutter: the inside of its free edge (world)."""
        bpy.context.view_layer.update()
        w = (self.win[1] - self.win[0]) / 2 - 0.02
        return [q.matrix_world @ V3((-s * (w - 0.06), 0.035, -0.28)) for q, s in self.sh]

    def shutters(self, k):
        for q, s in self.sh:
            q.rotation_euler = (0, 0, s * 2.75 * (1 - k))
        self.shut = k

    def _yard(self, m, r):
        """The bottom: gravel, pipes, a roller, a lamp on three legs."""
        rg = random.Random(12)
        st = D.rock_mesh(rg, m["ct_kerb"], 0.7)
        P = []
        for i in range(900):                                    # a heap of gravel
            a, q = rg.uniform(0, 2 * PI), rg.random() ** 0.6
            P.append((7.9 + 2.3 * q * C(a), 151 + 2.7 * q * S(a), gz(151) + 1.35 * (1 - q) ** 0.9 + 0.02, rg.uniform(0.07, 0.17), rg.uniform(0, 6.28), rg.uniform(0, 6.28)))
        lathe("ct_heap", [(2.5, -0.02), (1.7, 0.36), (0.9, 0.86), (0.35, 1.18), (0.0001, 1.30)], m["ct_kerb"], r, (7.9, 151, gz(151)), 40, False)
        D.merged("ct_grav", st, P).parent = r
        for i, (y, z) in enumerate(((0, 0.30), (0.62, 0.30), (1.24, 0.30), (0.31, 0.83), (0.93, 0.83))):
            o = lathe("ct_pipe", [(0.225, -1.5), (0.30, -1.5), (0.30, 1.5), (0.225, 1.5), (0.225, -1.5)], m["ct_kerb"], r, (0, 0, 0), 36, False)
            o.matrix_local = tr((-7.6, 141 + y, gz(141) + z)) @ rot(PI / 2, 4, "Y")
        e = H.empty("ct_tri", r, (-4.55, 149.0, gz(149)))       # the lamp
        for k in range(3):
            a = 2 * PI * k / 3 + 0.4
            D.tube("ct_leg", [V3((0.55 * C(a), 0.55 * S(a), 0.0)), V3((0, 0, 1.45))], 0.016, m["ct_machd"], e)
        D.tube("ct_mast", [V3((0, 0, 1.3)), V3((0, 0, 2.75))], 0.022, m["ct_machd"], e)
        bx("ct_tbar", (0, 0, 2.75), (0.74, 0.04, 0.04), m["ct_machd"], e, 0.006)
        self.wl = V3((-4.55, 149.0, gz(149) + 2.80))
        d = (V3((0.3, 143.5, gz(143.5))) - self.wl)
        for s in (-1, 1):
            q = H.empty("ct_head", e)
            q.matrix_local = tr((s * 0.24, 0, 2.86)) @ d.to_track_quat("-Y", "Z").to_matrix().to_4x4()
            bx("ct_hd", (0, 0.04, 0), (0.34, 0.12, 0.26), m["ct_mach"], q, 0.02), bx("ct_hg", (0, -0.024, 0), (0.29, 0.010, 0.21), m["ct_torch2"], q, 0)

    def set(self, on_, night=True, cam=None, t=0.0):
        show(self.obs, on_)
        show(self.night, on_ and night)
        a = on_ and night
        if a:
            self.gl.set(self.L, 1.5, 0.30, cam)
        else:
            self.gl.set()
        for i, (li, h, p) in enumerate(zip(self.li, self.glow, self.al)):
            li.location, li.data.energy = p, 85.0 if a else 0.0
            if a:
                h(tuple(p), cam, 1.0, 0.42)
            else:
                h((0, 0, -300), (0, 0, 0), 1, 0)


# ---------------------------------------------------------------- the line machine
def machine(m):
    """Dad's paint machine: a yellow box on four wheels, a tank, a bar to push it. It goes towards -Y, the bar is at (0, 0.62, 1.03)."""
    e = H.empty("ct_mach")
    bx("ma_box", (0, 0, 0.36), (0.46, 0.66, 0.24), m["ct_mach"], e, 0.03), bx("ma_low", (0, 0.02, 0.22), (0.36, 0.72, 0.05), m["ct_machd"], e, 0.01)
    lathe("ma_tank", [(0.0001, 0.0), (0.150, 0.0), (0.155, 0.01), (0.155, 0.24), (0.148, 0.255), (0.10, 0.275), (0.05, 0.28), (0.05, 0.30), (0.0001, 0.30)], m["ct_hat"], e, (0, -0.10, 0.47), 40, False)
    for y, rr in ((-0.29, 0.115), (0.29, 0.115)):
        for s in (-1, 1):
            B.torus("ma_ty", rr - 0.03, 0.03, 0.0, m["ct_tyre"], e).matrix_local = tr((s * 0.27, y, rr)) @ rot(PI / 2, 4, "Y")
            lathe("ma_hb", [(0.0001, -0.02), (0.075, -0.02), (0.075, 0.02), (0.0001, 0.02)], m["ct_steel"], e, (0, 0, 0), 24).matrix_local = tr((s * 0.27, y, rr)) @ rot(PI / 2, 4, "Y")
    for s in (-1, 1):
        D.tube("ma_bar", D.bez([V3((s * 0.20, 0.26, 0.40)), V3((s * 0.22, 0.44, 0.70)), V3((s * 0.23, 0.56, 0.94)), V3((s * 0.23, 0.62, 1.03))], 20), 0.0135, m["ct_machd"], e)
    D.tube("ma_barc", [V3((-0.31, 0.62, 1.03)), V3((0, 0.62, 1.03)), V3((0.31, 0.62, 1.03))], 0.0150, m["ct_machd"], e)
    bx("ma_noz", (0, 0.10, 0.13), (0.15, 0.10, 0.12), m["ct_steel"], e, 0.01)
    return e


# ---------------------------------------------------------------- the town from above
def wig(y):
    """The same road, one year later: fourteen bends."""
    y = np.asarray(y, float)
    return 5.0 * np.sin(PI * (y + 119) / 17.0) * np.clip((119 - np.abs(y)) / 8, 0, 1)


class Town:
    """set(on, night, bent): crooked streets, painted houses, one new road down the middle (x = TX). z = 0 everywhere."""

    def __init__(self, m, rng):
        r = self.root = H.empty("ct_town")
        r.location = (TX, 0, 0)
        self.m = m
        rg = random.Random(11)
        ways = []
        for i, b in enumerate((-88, -66, -43, -20, 20, 43, 66, 88)):
            t = np.arange(-122, 123, 1.0)
            ways.append(np.stack([b + 6.0 * np.sin(t / 10.5 + 1.9 * i) + 2.4 * np.sin(t / 4.6 + i), t], 1))
        for i, b in enumerate((-104, -76, -50, -23, 6, 33, 61, 90)):
            for s in (-1, 1):
                t = np.arange(3.0, 108, 1.0)
                ways.append(np.stack([s * t, b + (5.6 * np.sin(t / 9.4 + 2.3 * i + s) + 2.0 * np.sin(t / 4.2 + i)) * np.clip((t - 6) / 10, 0, 1)], 1))
        ST_ = np.concatenate(ways)
        L, hs, hw = [], [], 2.3
        for k, w in enumerate(ways):
            d = np.gradient(w, axis=0)
            d /= np.linalg.norm(d, axis=1)[:, None]
            n = np.stack([-d[:, 1], d[:, 0]], 1)
            for i in range(5 + k % 4, len(w) - 3, 12):
                s = 1 if (i // 12) % 2 else -1
                p = w[i] + n[i] * 1.75 * s
                if abs(p[0]) > 10 and all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 30 for q in L):
                    L.append((*p, 3.6))
        L = self.L = np.array(L)
        order = [(k, i, s) for k, w in enumerate(ways) for i in range(4, len(w) - 4, 2) for s in (-1, 1)]
        rg.shuffle(order)
        order.sort(key=lambda q: q[1] % 9)                      # rows first, then what is left over
        C_ = np.empty((0, 3))
        for k, i, s in order:
            w = ways[k]
            d = w[min(i + 2, len(w) - 1)] - w[max(i - 2, 0)]
            d = d / np.linalg.norm(d)
            n = np.array((-d[1], d[0])) * s
            kk = rg.randrange(4)
            W_, D_, h_ = SIZES[kk]
            c = w[i] + n * (hw + 0.55 + D_ / 2)
            if abs(c[0]) < 11.0 + W_ / 2 or abs(c[0]) > 112 or abs(c[1]) > 122:
                continue
            if len(C_) and (np.hypot(C_[:, 0] - c[0], C_[:, 1] - c[1]) < 0.44 * (C_[:, 2] + math.hypot(W_, D_)) + 0.2).any():
                continue
            a = math.atan2(-n[1], -n[0]) + PI / 2               # the front (-Y) looks at the street
            e1, e2 = np.array((C(a), S(a))), np.array((-S(a), C(a)))
            q = np.array([c + e1 * W_ / 2 * u + e2 * D_ / 2 * v for u in (-1, -0.33, 0.33, 1) for v in (-1, 0, 1)])
            if (np.linalg.norm(ST_[None] - q[:, None], axis=2).min() < hw + 0.25):
                continue
            hs.append((c[0], c[1], 0.0, a, kk, rg.randrange(7)))
            C_ = np.vstack([C_, (c[0], c[1], math.hypot(W_, D_))])
        self.n = len(hs)
        for w in ways:                                          # the streets
            w2 = np.stack([np.interp(np.arange(0, len(w) - 1, 0.8), range(len(w)), w[:, j]) for j in (0, 1)], 1)
            d = np.gradient(w2, axis=0)
            d /= np.linalg.norm(d, axis=1)[:, None]
            n = np.stack([-d[:, 1], d[:, 0]], 1)
            v = [(*(p + q * x), 0.012 + 0.0015 * (hash(str(w[0])) % 7)) for p, q in zip(w2, n) for x in (hw, 0.75, -0.75, -hw)]
            bake(E.solid("ct_way", v, [(j * 4 + i, (j + 1) * 4 + i, (j + 1) * 4 + i + 1, j * 4 + i + 1)[::-1] for j in range(len(w2) - 1) for i in range(3)], m["ct_cobble"], r, False), L, 40.0)
        for nm, x0, x1, nx, k, z in (("ct_ea", -150, 150, 190, "ct_earth", -0.04), ("ct_ba", -9.6, 9.6, 12, "ct_bare", -0.02)):
            o = V.grid(nm, nx, 180, lambda u, v: (x0 + (x1 - x0) * u, -150 + 300 * v, 0 * u + z), m[k])
            o.parent = r
            bake(o, L)
        huts(m, hs, L, r, seed=6, lit=0.36)
        tr_ = []
        for _ in range(5200):
            p = np.array((rg.uniform(-112, 112), rg.uniform(-122, 122)))
            if abs(p[0]) > 10.5 and np.hypot(*(ST_ - p).T).min() > 3.6 and (np.hypot(C_[:, 0] - p[0], C_[:, 1] - p[1]) > C_[:, 2] / 2 + 0.9).all() and all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 5 for q in tr_):
                tr_.append((*p, rg.uniform(-0.2, 0.3), rg.uniform(0.9, 2.3)))
        for k in range(3):
            me = MA.bush(rng, dict(leaf=m["ct_crown"]), 260, (0.95, 0.95, 0.85))
            for v in me.vertices:
                v.co *= 1.0
            sp = [(x, y, z + 0.75 * s, s, 6.28 * rg.random(), 0.0) for i, (x, y, z, s) in enumerate(tr_) if i % 3 == k]
            o = D.merged("ct_trees", me, sp)
            o.parent = r
            bake(o, L)
        bl = lathe("ct_tb", [(0.0001, 0.20), (0.13, 0.15), (0.20, 0.0), (0.13, -0.15), (0.0001, -0.20)], m["ct_bulb"], None, (0, 0, 0), 10, False)
        self.bul = D.merged("ct_tbul", bl.data, [(*p, 1.0, 0, 0) for p in L])
        self.bul.parent = r
        bpy.data.objects.remove(bl)
        self.posts = D.merged("ct_tpo", _pole(m), [(p[0], p[1], 0, 1.0, 0, 0) for p in L])
        self.posts.parent = r
        self.gl = Glows("ct_ttg", len(L), (1.0, 0.55, 0.20))
        E_ = [(-RW, 0.02), (-1.6, 0.045), (0, 0.05), (1.6, 0.045), (RW, 0.02)]
        self.st = [strip("ct_tro", E_, -150, 150, m["ct_tar"], r, 0.03, 2.0, None), strip("ct_tli", [(-0.11, 0), (0.11, 0)], -150, 46, m["ct_line"], r, 0.105, 2.0, None)]
        self.be = [strip("ct_trb", E_, -150, 150, m["ct_tar"], r, 0.03, 0.8, None, wig), strip("ct_tlb", [(-0.13, 0), (0.13, 0)], -150, 150, m["ct_line"], r, 0.105, 0.8, None, wig)]
        for s in (-1, 1):
            self.be.append(strip("ct_tle", [(s * 3.0 - 0.07, 0), (s * 3.0 + 0.07, 0)], -150, 150, m["ct_line"], r, 0.075, 0.8, None, wig))
        cm = conemesh(m)
        y = np.arange(-118, 120, 3.4)
        self.be.append(D.merged("ct_tco", cm, [(float(wig(q)) + s * 3.75, float(q), 0.0, 1.5, 0.0, 0.0) for q in y for s in (-1, 1)]))
        self.cn = np.array([(TX + float(wig(q)) + s * 3.75, float(q), 1.2) for q in y for s in (-1, 1)])
        self.be[-1].parent = r
        y = np.arange(-146, 148, 7.0)
        self.st.append(D.merged("ct_tcs", cm, [(s * 3.7, float(q), 0.0, 1.5, 0.0, 0.0) for q in y for s in (-1, 1)]))
        self.cs = np.array([(TX + s * 3.7, float(q), 1.2) for q in y for s in (-1, 1)])
        self.st[-1].parent = r
        self.cg = Glows("ct_tcg", max(len(self.cn), len(self.cs)), (1.0, 0.40, 0.05))
        self.obs = [o for o in fam(r) if o.type != "EMPTY" and o not in self.st and o not in self.be]

    def set(self, on_, night=True, cam=None, bent=False, t=0.0, amber=0.5):
        show(self.obs, on_), show(self.st, on_ and not bent), show(self.be, on_ and bent)
        if on_ and night:
            self.gl.set(self.L + (TX, 0, 0), 2.6, 0.42, cam)
        else:
            self.gl.set()
        P = self.cn if bent else self.cs
        if on_ and amber > 0:
            self.cg.set(P, 1.0, amber * (0.55 + 0.45 * np.sin(3.4 * t + 1.7 * np.arange(len(P)))), cam)
        else:
            self.cg.set()


def _pole(m):
    o = lathe("ct_pol", [(0.0001, 0.0), (0.10, 0.0), (0.06, 0.4), (0.05, 3.4), (0.0001, 3.4)], m["ct_machd"], None, (0, 0, 0), 8, False)
    me = o.data
    bpy.data.objects.remove(o)
    return me


# ---------------------------------------------------------------- an old lane, by day
LANE = ((0.0, -6.0), (0.6, 4.0), (-3.4, 11.5), (0.8, 19.0), (-3.0, 27.0), (0.0, 36.0))


class Lane:
    """It turns every ten steps. On one corner there is an old tile picture: a crooked line, and a wheel in two halves. set(on)."""

    def __init__(self, m, rng):
        r = self.root = H.empty("ct_lane")
        r.location = (SX, 0, 0)
        q_ = m["_an"]
        P = [V3((*p, 0)) for p in LANE]
        w = 2.35
        off = {}
        for s in (-1, 1):                                       # s = 1: the right-hand side
            q = []
            for i, p in enumerate(P):
                a = (P[i] - P[i - 1]).normalized() if i else (P[1] - P[0]).normalized()
                b = (P[i + 1] - P[i]).normalized() if i < len(P) - 1 else a
                na, nb = V3((a.y, -a.x, 0)), V3((b.y, -b.x, 0))
                n = (na + nb).normalized()
                q.append(p + n * (s * w / max(0.5, n.dot(na))))
            off[s] = q
        cols = {1: ("teal", "rose", "ochre1", "indigo", "terra"), -1: ("ochre1", "cream", "teal", "terra", "cream")}
        for s in (-1, 1):
            for i in range(len(P) - 1):
                a, b = off[s][i], off[s][i + 1]
                d = (b - a)
                L = d.length
                d.normalize()
                h_ = math.atan2(d.y, d.x)
                M = tr(b) @ rot(h_ + PI, 4, "Z") if s > 0 else tr(a) @ rot(h_, 4, "Z")
                k = 5 * i + (0 if s > 0 else 2)
                do = 1.4 + 0.5 * (k % 3) if i != 2 else 2.6 if s > 0 else L - 1.6
                wi = [q for q in (0.9, 3.0, 5.0, 7.2, 9.2) if abs(q - do) > 1.35 and q < L - 0.8 and not (s < 0 and i == 1 and q > L - 2.4) and not (s > 0 and i == 2 and q > L - 2.6)]
                AN.house(r, q_, M, L, cols[s][i], 40 + k, do, wi, 3.3 + 0.25 * (k % 3), (), False, ("wood", "green")[k % 2])
        V.grid("ct_lgr", 50, 120, lambda u, v: (-9 + 18 * u, -9 + 48 * v, 0.02 * np.sin(9 * u) - 0.02), q_["street"]).parent = r
        # the tiles: on the wall that faces us at the second bend
        a, b = off[1][2], off[1][3]
        d = (b - a).normalized()
        self.tn = V3((-d.y, d.x, 0))                            # out of the wall
        self.tp = a + d * 1.02 + self.tn * 0.020 + V3((0, 0, 1.55))
        e = H.empty("ct_til", r)
        e.matrix_local = tr(self.tp) @ rot(math.atan2(d.y, d.x) + PI, 4, "Z")
        bx("ct_tlf", (0, 0.012, 0), (0.70, 0.030, 0.90), m["ct_old"], e, 0.008)
        o = E.solid("ct_tlp", [(-0.31, -0.0060, -0.413), (0.31, -0.0060, -0.413), (0.31, -0.0060, 0.413), (-0.31, -0.0060, 0.413)], [(0, 1, 2, 3)], m["ct_tile"], e, False)
        uvs(o, lambda x, y, z: (0.5 + x / 0.62, 0.5 + z / 0.826))
        AN.blossom(r, q_, tuple(off[-1][2] + V3((0.35, -0.8, 3.1))), 900, 1.2, 5, 1.0, V3((0.5, 0.85, 0)).normalized())
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]

    def set(self, on_):
        show(self.obs, on_)


# ---------------------------------------------------------------- the highway
class Highway:
    """Straight for a hundred miles, along +Y at x = WX. set(on, camera)."""

    def __init__(self, m, rng):
        r = self.root = H.empty("ct_high")
        r.location = (WX, 0, 0)
        rg = random.Random(21)
        V.grid("ct_hgr", 120, 120, lambda u, v: (np.sign(u - 0.5) * 900 * np.abs(2 * u - 1) ** 2.4, -60 + 2000 * v ** 2.0, -0.10 + 0 * u), m["ct_green"]).parent = r
        ys = [-60, 0, 60, 200, 600, 1940]
        for nm, xs, z, k in (("ct_hsh", (-5.4, 5.4), -0.03, "ct_dirt"), ("ct_hro", (-4.1, 4.1), 0.0, "ct_tar"), ("ct_hle", (-3.75, -3.60), 0.008, "ct_line"), ("ct_hle", (3.60, 3.75), 0.008, "ct_line")):
            E.solid(nm, [(x, y, z) for y in ys for x in xs], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(len(ys) - 1)], m[k], r, False)
        q = np.arange(-58, 900, 9.0)
        E.solid("ct_hda", [(x, y + d, 0.009) for y in q for x, d in ((-0.08, 0), (0.08, 0), (0.08, 3.6), (-0.08, 3.6))], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(len(q))], m["ct_dash"], r, False)
        po = lathe("ct_hpo", [(0.0001, 0.0), (0.05, 0.0), (0.05, 0.86), (0.0001, 0.88)], m["ct_line"], r, (0, 0, 0), 10, False)
        rf = bx("ct_hrf", (0, -0.052, 0.72), (0.06, 0.012, 0.12), m["ct_amb"], r, 0)
        for o in (po, rf):
            W.scatter(o.name + "s", o.data, [(s * 4.9, y, 0.0, 1.0, 0.0) for y in np.arange(-45, 700, 15.0) for s in (-1, 1)]).parent = r
            bpy.data.objects.remove(o)
        tm = [D.tuft(rng, m["ct_blade"], 9, 0.36, 0.6) for _ in range(3)]
        for k, me in enumerate(tm):
            W.scatter(f"ct_htf{k}", me, [(s * (5.6 + rg.random() ** 2 * 30), rg.uniform(-40, 150), -0.10, rg.uniform(0.7, 1.7), rg.uniform(0, 6.28)) for s in (-1, 1) for _ in range(1500)]).parent = r
        V.grid("ct_hhi", 160, 6, lambda u, v: (-1500 + 3000 * u, 1500 + 0 * u, v * (70 + 44 * np.sin(9 * u + 1) + 26 * np.sin(23 * u) + 9 * np.sin(61 * u))), m["ct_far"]).parent = r
        E.solid("ct_hli", [(x + a, 1480, z + b) for x, z in [(rg.gauss(0, 260), rg.uniform(4, 34)) for _ in range(150)] for a, b in ((-1.3, -1.0), (1.3, -1.0), (1.3, 1.0), (-1.3, 1.0))], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(150)], m["ct_star"], r, False)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]

    def set(self, on_):
        show(self.obs, on_)


def barrier(m, text=("OPENS", "TOMORROW")):
    """Two trestles, a striped board, a sign. It looks to -Y; origin on the ground."""
    e = H.empty("ct_barr")
    for s in (-1, 1):
        for q in (-1, 1):
            D.tube("br_leg", [V3((s * 0.98, q * 0.26, 0.0)), V3((s * 0.98, 0.0, 1.10))], 0.020, m["ct_machd"], e)
    for z, h_ in ((0.88, 0.22), (0.44, 0.22)):
        bx("br_bo", (0, -0.035, z), (2.40, 0.030, h_), m["ct_band"], e, 0.004)
        v = []
        for i in range(-1, 8):
            x = -1.2 + 0.34 * i
            Q_ = [(x, -h_ / 2), (x + 0.17, -h_ / 2), (x + 0.17 + h_, h_ / 2), (x + h_, h_ / 2)]
            Q_ = [(min(1.195, max(-1.195, a)), b) for a, b in Q_]
            if Q_[1][0] - Q_[0][0] > 0.001 or Q_[2][0] - Q_[3][0] > 0.001:
                v += [(a, -0.0525, z + b) for a, b in Q_]
        E.solid("br_st", v, [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(len(v) // 4)], m["ct_cone"], e, False)
    bx("br_sg", (0, -0.030, 1.40), (1.42, 0.030, 0.62), m["ct_ear"], e, 0.012), bx("br_sg", (0, -0.034, 1.40), (1.34, 0.030, 0.54), m["ct_machd"], e, 0.010), bx("br_sg", (0, -0.037, 1.40), (1.31, 0.030, 0.51), m["ct_ear"], e, 0.008)
    for s in (-1, 1):
        D.tube("br_leg", [V3((s * 0.45, 0.0, 0.80)), V3((s * 0.45, 0.0, 1.62))], 0.016, m["ct_machd"], e)
    for q, z in zip(text, (1.505, 1.290)):
        K.text("br_tx", q, 0.205, m["ct_machd"], (0, -0.0545, z), (PI / 2, 0, 0), e, 0.002)
    return e


CN_stars = lambda: CN.stars(3, 560)    # noqa: E731


class Cords:
    """Two cords, each from a hand to a shutter. set([(hand, shutter), ...], slack)."""

    def __init__(self, m):
        self.t = [VI.Tube(f"ct_cord{i}", m["ct_rope"], 28, 8) for i in range(2)]

    def set(self, L=None, slack=0.0):
        for i, q in enumerate(self.t):
            if not L:
                q.set()
                continue
            a, b = V3(L[i][0]), V3(L[i][1])
            d = V3((0, 0, -0.16 * slack - 0.01))
            q.set([a, a.lerp(b, 0.33) + d, a.lerp(b, 0.67) + d, b], [0.0065, 0.0065])

    def obs(self):
        return [q.o for q in self.t]


class Wet:
    """The line he has just painted, from y0 to y1."""

    def __init__(self, m, n=24):
        self.n = n
        self.o = E.solid("ct_wetl", np.zeros((2 * n, 3)), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], m["ct_wet"], None, False)
        self.set()

    def set(self, y0=None, y1=0.0):
        self.o.hide_render = self.o.hide_viewport = y0 is None
        if y0 is None:
            return
        v = [(x, y, gz(y) + 0.0745) for y in np.linspace(y0, max(y1, y0 + 0.01), self.n) for x in (-0.075, 0.075)]
        self.o.data.vertices.foreach_set("co", np.array(v, np.float32).ravel()), self.o.data.update()


wetline = Wet


def breadtable(m):
    """The one wheel that was left, on a barrel, with the morning's bread on it. Origin on the ground."""
    e = H.empty("ct_tab")
    lathe("ct_barl", [(0.235, 0.0), (0.262, 0.10), (0.285, 0.33), (0.262, 0.56), (0.235, 0.665), (0.215, 0.665), (0.225, 0.60)], m["ct_old"], e, (0, 0, 0), 40, False)
    for z, r_ in ((0.09, 0.262), (0.22, 0.280), (0.46, 0.280), (0.575, 0.262)):
        lathe("ct_hoop", [(r_ - 0.004, z - 0.022), (r_ + 0.006, z - 0.020), (r_ + 0.006, z + 0.020), (r_ - 0.004, z + 0.022)], m["ct_iron"], e, (0, 0, 0), 40, False)
    q = wheel(m, e, "ct_tabw")
    q.matrix_local = tr((0, 0, 0.72)) @ rot(-PI / 2, 4, "Y")
    rg = random.Random(8)
    for i, (r_, a) in enumerate(((0.46, 0.2), (0.44, 1.15), (0.47, 2.1), (0.45, 3.35), (0.46, 5.35))):
        lathe("ct_lo", [(0.0001, 0.0), (0.10, 0.0), (0.128, 0.026), (0.126, 0.060), (0.094, 0.100), (0.043, 0.116), (0.0001, 0.119)], m["ct_loaf"], e, (r_ * C(a), r_ * S(a), 0.774), 30, False)
    for i in range(3):
        o = lathe("ct_lo", [(0.0001, -0.20), (0.028, -0.185), (0.042, -0.10), (0.044, 0.08), (0.030, 0.185), (0.0001, 0.20)], m["ct_loaf"], e, (0, 0, 0), 20, False)
        o.matrix_local = tr((0.42 * C(4.35) + 0.085 * (i - 1), 0.42 * S(4.35), 0.818)) @ rot(PI / 2, 4, "X") @ rot(0.10 * (i - 1) + 0.03 * rg.random(), 4, "Y")
    return e

"""basso.py: the world of EP62, the coin under the pillow (Naples). An old kitchen with a well in its wall, a bedroom with a photograph, a
stone stair, an alley full of washing, the shaft under the house, and the little one who climbs out of it. Gold belongs to the coins alone,
the well is blue green, the shoe is the only red.
"""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import belle as BL
import bengal as B
import birch as BI
import boto as BT
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eier as X
import eire as E
import hag as H
import hameln as HA
import khlong as KH
import mere as ME
import ruban as RU
import soot as SO
import station as Q
import varde as VD
import village as V
import wheat as W
import wolf as WF

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, -500, -90))
bx, lathe, ease, fam, show = SO.bx, SO.lathe, KH.ease, KH.fam, KH.show
HOR = Path(__file__).resolve().parents[2] / "assets/horror"

BX, SX, VX, WX, PX = 40.0, 80.0, 120.0, 170.0, 240.0           # bedroom, stair, alley, shaft, beach (the kitchen is at 0)
YW, XL, XR, YB, TOP = 1.80, -2.15, 2.15, -3.00, 3.05            # kitchen: the wall with the well, left, right, behind me, ceiling
WXC, WW, WZ0, WZ1 = -0.62, 0.66, 0.84, 1.62                     # the hatch of the well: middle, width, sill, top


# ---------------------------------------------------------------- materials
def image(name, file, size=1.0, rough=0.45, bump=0.0, dirt=0.35):
    """A picture laid on by uv; dirt: worn darker in big soft spots."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
    tc, mp, im, ns, rp, mx = N("TexCoord"), N("Mapping"), N("TexImage"), N("TexNoise"), N("MapRange"), N("MixRGB")
    im.image = bpy.data.images.load(str(HOR / file), check_existing=True)
    mp.inputs["Scale"].default_value = (1 / size,) * 3
    ln(tc.outputs["UV"], mp.inputs[0]), ln(mp.outputs[0], im.inputs[0]), ln(tc.outputs["Object"], ns.inputs["Vector"])
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 2.2, 6.0
    rp.inputs["From Min"].default_value, rp.inputs["From Max"].default_value = 0.35, 0.68
    rp.inputs["To Min"].default_value, rp.inputs["To Max"].default_value = 1 - dirt, 1.0
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 1.0
    ln(ns.outputs["Fac"], rp.inputs[0]), ln(im.outputs[0], mx.inputs[1]), ln(rp.outputs[0], mx.inputs[2]), ln(mx.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = rough, 0.35
    if bump:
        b = N("Bump")
        b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = bump, 0.004
        ln(im.outputs[0], b.inputs["Height"]), ln(b.outputs[0], p.inputs["Normal"])
    return m


def old_plaster(name, a, b, c, scale=1.0, z=None):
    """Limewash painted over many times: two colours in clouds, patches where the older coat shows."""
    m = D.mat(name, a, 0.95, b, 2.4 * scale, 0.22)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
    src = p.inputs["Base Color"].links[0].from_socket
    tc, ns, rp, mx = N("TexCoord"), N("TexNoise"), N("ValToRGB"), N("MixRGB")
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value, ns.inputs["Roughness"].default_value = 1.3 * scale, 9.0, 0.66
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.60, 0.635
    ln(tc.outputs["Object"], ns.inputs["Vector"]), ln(ns.outputs["Fac"], rp.inputs[0]), ln(rp.outputs[0], mx.inputs[0]), ln(src, mx.inputs[1])
    mx.inputs[2].default_value = (*c, 1)
    ln(mx.outputs[0], p.inputs["Base Color"])
    return m


def _lit(m, col, k):
    """A little light of its own, so that it is still gold in a dark room."""
    for q in m.node_tree.nodes:
        if q.type == "BSDF_PRINCIPLED":
            q.inputs["Emission Color"].default_value, q.inputs["Emission Strength"].default_value = (*col, 1), k
    return m


def mats():
    m = dict(ME.mats())
    v = VD.mats()
    m.update({k: q for k, q in v.items() if k not in m})
    n = D.mat
    skin = lambda k, c: n(k, c, 0.5, tuple(0.84 * q for q in c), 26, 0.06)    # noqa: E731
    m["vd"], m["me"], m["hoodstone"] = v, dict(m), shaftstone("n_hoodst")
    m.update(
        olive=skin("n_olive", (0.500, 0.305, 0.205)), olivek=skin("n_olivek", (0.560, 0.350, 0.250)), oldsk=skin("n_oldsk", (0.480, 0.300, 0.215)),
        nails=n("n_nail", (0.600, 0.400, 0.330), 0.35), hairk=n("n_hairk", (0.030, 0.019, 0.013), 0.85, (0.018, 0.012, 0.009), 90), hairg=n("n_hairg", (0.330, 0.320, 0.305), 0.6, (0.230, 0.222, 0.212), 420),
        blouse_=n("n_blouse", (0.180, 0.305, 0.290), 1.0, (0.135, 0.235, 0.225), 330, 0.4), skirt_=n("n_skirt", (0.090, 0.100, 0.120), 0.95, (0.062, 0.070, 0.086), 260, 0.25),
        shirt_=n("n_shirt", (0.440, 0.435, 0.415), 0.95, (0.370, 0.365, 0.350), 260, 0.3), trous=n("n_trous", (0.105, 0.098, 0.092), 0.95, (0.074, 0.069, 0.066), 260, 0.25),
        jumper=n("n_jump", (0.250, 0.330, 0.400), 1.0, (0.185, 0.250, 0.310), 330, 0.4), sailor=VD.stripes("n_sail", ((0.600, 0.590, 0.560), (0.600, 0.590, 0.560), (0.055, 0.090, 0.180)), 0.090, "Z", 0.10),
        red_=Q.gloss(n("n_red", (0.480, 0.020, 0.018), 0.35, (0.380, 0.015, 0.014), 30, 0.05), 0.25, 0.5), leather=Q.gloss(n("n_leath", (0.060, 0.040, 0.030), 0.45, (0.038, 0.026, 0.020), 60, 0.2), 0.40, 0.4),
        blueb=n("n_blueb", (0.035, 0.065, 0.150), 0.8, (0.025, 0.048, 0.110), 300, 0.2), gold=_lit(BI._metal(n("n_gold", (1.000, 0.730, 0.290), 0.24, (0.940, 0.620, 0.200), 60, 0.05), 1.0), (1.0, 0.62, 0.16), 0.085), silver=BI._metal(n("n_silver", (0.780, 0.790, 0.800), 0.20, (0.520, 0.530, 0.540), 90, 0.10), 1.0),
        wall1=old_plaster("n_wall1", (0.560, 0.500, 0.450), (0.480, 0.420, 0.375), (0.330, 0.390, 0.375)), wall2=old_plaster("n_wall2", (0.215, 0.335, 0.320), (0.165, 0.265, 0.255), (0.420, 0.420, 0.385), 1.6),
        ceil_=old_plaster("n_ceil", (0.560, 0.540, 0.500), (0.480, 0.460, 0.425), (0.400, 0.385, 0.355), 0.8), marb=Q.gloss(n("n_marb", (0.600, 0.590, 0.570), 0.35, (0.400, 0.400, 0.395), 3.4, 0.05), 0.30, 0.4),
        table_=Q.gloss(V_wood("n_table", (0.120, 0.072, 0.045), (0.066, 0.040, 0.026), "x"), 0.42, 0.35), chair_=V_wood("n_chair", (0.105, 0.062, 0.040), (0.058, 0.036, 0.024), "z"), seat_=n("n_seat", (0.330, 0.270, 0.180), 0.95, (0.200, 0.160, 0.105), 90, 0.9),
        hatch=V_wood("n_hatch", (0.120, 0.190, 0.180), (0.062, 0.105, 0.100), "z"), iron_=Q.gloss(BI._metal(n("n_iron", (0.055, 0.055, 0.058), 0.5, (0.035, 0.035, 0.038), 40, 0.35), 0.8), 0.48, 0.4),
        linen_=n("n_linen", (0.640, 0.640, 0.620), 0.95, (0.560, 0.560, 0.545), 240, 0.12), shawl_=n("n_shawl", (0.150, 0.165, 0.150), 1.0, (0.095, 0.108, 0.098), 120, 0.7), wool_=n("n_wool", (0.300, 0.330, 0.340), 1.0, (0.220, 0.245, 0.255), 130, 0.6), white_=Q.gloss(n("n_enam", (0.640, 0.640, 0.610), 0.2, (0.580, 0.580, 0.555), 5), 0.16, 0.5),
        robe=n("n_robe", (0.400, 0.385, 0.350), 1.0, (0.305, 0.292, 0.262), 260, 0.45, (0.0, 0.20, (0.055, 0.062, 0.060))), cape_=n("n_cape", (0.024, 0.027, 0.032), 1.0, (0.015, 0.017, 0.021), 260, 0.5), void=n("n_void", (0.0012, 0.0013, 0.0014), 1.0), monksk=skin("n_monk", (0.330, 0.285, 0.235)), shoe_=Q.gloss(n("n_shoe", (0.016, 0.014, 0.013), 0.3), 0.18, 0.5),
        kib=n("n_kib", (0.170, 0.090, 0.045), 0.9, (0.110, 0.056, 0.028), 60, 0.6), frame_=Q.gloss(V_wood("n_frame", (0.085, 0.052, 0.034), (0.045, 0.028, 0.020), "x"), 0.30, 0.4), alu=BI._metal(n("n_alu", (0.55, 0.56, 0.57), 0.30, (0.42, 0.43, 0.44), 60, 0.1), 1.0),
        tile_=image("n_tile", "basso_floor.jpg", 0.80, 0.28, 0.10, 0.45), wtile=image("n_wtile", "basso_wall.jpg", 0.60, 0.22, 0.08, 0.30), photos=[image(f"n_ph{k}", f"basso_{k}.jpg", 1.0, 0.30, 0.0, 0.0) for k in range(6)],
        tufa=BZ.blocks("n_tufa", (0.230, 0.195, 0.130), (0.165, 0.140, 0.095), (0.070, 0.060, 0.045), 0.42, 0.24, 0.7), tufaw=n("n_tufaw", (0.215, 0.190, 0.130), 0.85, (0.130, 0.118, 0.085), 9, 0.7), glass_=ME._wet("n_glass", (0.70, 0.80, 0.80), 0.22),
        lava=Q.gloss(n("n_lava", (0.115, 0.112, 0.110), 0.6, (0.070, 0.069, 0.069), 24, 0.45), 0.42, 0.4), pave=BZ.blocks("n_pave", (0.080, 0.082, 0.086), (0.050, 0.052, 0.056), (0.016, 0.016, 0.017), 0.62, 0.40, 0.7, True, 0.014, 0.28),
        potc=n("n_pot", (0.270, 0.140, 0.095), 0.9, (0.200, 0.105, 0.072), 30, 0.3), leafv=n("n_leafv", (0.060, 0.120, 0.070), 0.8, (0.035, 0.080, 0.045), 20, 0.1),
        wick_=n("n_dark", (0.010, 0.010, 0.011), 1.0), glassy=Q.gloss(n("n_glassy", (0.02, 0.022, 0.024), 0.05), 0.04, 0.6), bread=n("n_bread", (0.330, 0.190, 0.095), 0.9, (0.200, 0.100, 0.045), 14, 0.6),
    )
    return m


def V_wood(name, a, b, along):
    return BZ.wood(name, a, b, along) if hasattr(BZ, "wood") else __import__("umi")._wood(name, a, b, along, 3.2, 0.35)


# ---------------------------------------------------------------- the family
def child(m, name, k, top, hair, style, shoes=None):
    """Sam with another head and another jumper."""
    real = HA.KidHead
    HA.KidHead = lambda nm, mm, par, *_: real(nm, dict(mm, sky=m["olivek"]), par, hair, style, "biris")
    try:
        p = ME.Sam(dict(m, hood2=m[top], bskin=m["olivek"], sky=m["olivek"], q_nail=m["nails"], q_snk=shoes or m["leather"], q_sole=m["leather"], q_jean=m["trous"]), name, k)
    finally:
        HA.KidHead = real
    for o in fam(p.g.root):                                     # a jumper, not a hooded sweatshirt
        if o.type != "EMPTY" and False:
            o.name = "n_gone"
        if o.name.startswith(("h_string", "h_cord", "h_pocket", "h_knot")) or o.name == "n_gone":
            bpy.data.objects.remove(o)
    return p


class Moglie(RU.Lady):
    """My wife: dark hair pinned up, a sea green dress."""

    def __init__(self, m):
        super().__init__("mo", dict(m, sky=m["olive"], brown=m["hairk"], sea_=m["blouse_"]), False, "sea_")
        self.rib.none()
        X.collar(self, m["linen_"], "mo", -0.185, False)


class Io(BT.Homem):
    """Me, as the photograph has me: a white shirt, a moustache's worth of a shave."""

    def __init__(self, m):
        mm = dict(m, jean=m["trous"], p_wh=m["shirt_"], leath=m["leather"], ivory=m["white"], menail=m["nails"], straw_=m["leather"], bhair=m["hairk"])
        super().__init__(mm, "io", 1.06, (0.505, 0.312, 0.212), "p_wh", "jean", "bhair", "deacon", (((0.050, -0.055, -0.050), (0.004, 0.0, 0.0), 0.026), ((0.0, -0.105, -0.030), (0, -0.002, 0.001), 0.016)), "straw_", 21, 0)
        for o in fam(self.g.root):
            if o.name.startswith("io_sh"):
                bpy.data.objects.remove(o)


def dog(sc, fur=26000):
    """A cream coloured spitz, up to the knee."""
    w = WF.Wolf(sc, fur=fur, seed=9, coat=((0.560, 0.500, 0.410), (0.680, 0.630, 0.545), (0.760, 0.725, 0.660)), hair=0.34)
    w.eye_b.inputs["Emission Strength"].default_value = 0.0
    w.eye_b.inputs["Base Color"].default_value = (0.020, 0.011, 0.007, 1)
    return w


def ball(m, r=0.105):
    """A child's football of leather panels, brown and cream."""
    e = H.empty("n_ball")
    me = lathe("n_bl", [(r * S(a), -r * C(a)) for a in np.linspace(0.01, PI - 0.01, 40)], m["linen_"], e, n=60)
    for i in range(6):
        d = V3([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)][i])
        q = K.disc("n_bp", r * 0.52, m["leather"], e, 0, 0, 5) if False else lathe("n_bp", [(r * S(a) * 1.006, r * C(a) * 1.006) for a in np.linspace(0.0, 0.50, 8)], m["leather"], e, n=5, cap=False)
        q.matrix_local = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    return e, me


# ---------------------------------------------------------------- the coin
def coinface(r=0.0170, n=132, rings=46, seed=2):
    """Height of the relief at every point of one face: a beaded rim and a small hooded head. Returns points, faces."""
    q = np.random.default_rng(seed)
    a = np.linspace(0, 2 * PI, n, endpoint=False)
    u = np.concatenate([[0.0], np.linspace(0.03, 1.0, rings - 1)])
    U_, A_ = np.meshgrid(u, a, indexing="ij")
    x, y = U_ * np.cos(A_), U_ * np.sin(A_)
    sm = lambda d, w: 1 / (1 + np.exp(np.clip(d / w, -40, 40)))    # noqa: E731
    dome = lambda d: np.sqrt(np.clip(-d, 0, 1))                 # noqa: E731
    h = 0.060 * sm(np.abs(U_ - 0.955) - 0.030, 0.008)
    h += 0.036 * sm(np.abs(U_ - 0.850) - 0.026, 0.008) * np.clip(np.cos(34 * A_) * 1.8, 0, 1)
    # the hood in profile, looking left; shoulders below
    hood = np.hypot((x - 0.05) / 0.36, (y - 0.14) / 0.42) - 1
    tip = np.hypot((x - 0.33) / 0.17, (y - 0.34) / 0.22) - 1
    sho = np.maximum(np.abs(x - 0.08) / 0.50 + np.clip(y + 0.36, 0, 1) * 2.2 - 1, -(y + 0.70) / 0.3)
    cut = np.hypot((x + 0.20) / 0.17, (y - 0.08) / 0.26) - 1
    h += 0.150 * np.maximum.reduce([dome(hood), 0.75 * dome(tip), 0.70 * dome(sho)]) * (1 - 0.90 * sm(cut, 0.06))
    h += 0.045 * sm(np.abs(cut + 0.02) - 0.09, 0.03)
    h -= 0.020 * np.clip(1 - np.abs(np.sin(9 * x + 5 * y)) * 4, 0, 1) * sm(hood, 0.03) * (x > 0.0)
    h += 0.004 * V.nz(x.ravel() * 9, y.ravel() * 9, 1.0, seed).reshape(h.shape)
    P = np.stack([x * r, y * r, h * r], -1).reshape(-1, 3)
    i = np.arange(rings * n).reshape(rings, n)
    F = np.stack([i[:-1], np.roll(i[:-1], -1, 1), np.roll(i[1:], -1, 1), i[1:]], -1)[:, :, ::-1].reshape(-1, 4)
    return P, F, i


class Coin:
    """A gold coin. Origin in its middle, faces along +Z and -Z. place(M); place() takes it away."""
    R, T = 0.0170, 0.0011
    ME_ = None

    def __init__(self, m, name="n_coin"):
        if Coin.ME_ is None or Coin.ME_.name not in bpy.data.meshes:
            P, F, i = coinface(self.R)
            k, n = len(P), i.shape[1]
            up, dn = P + (0, 0, self.T), P * (1, 1, -1) - (0, 0, self.T)
            e0, e1 = i[-1], i[-1] + k
            side = np.stack([e0, e1, np.roll(e1, -1), np.roll(e0, -1)], -1)
            o = E.solid(name, np.concatenate([up, dn]), np.concatenate([F, (F + k)[:, ::-1], side]).tolist(), m["gold"], None, True)
            Coin.ME_ = o.data
            self.o = o
        else:
            self.o = bpy.data.objects.new(name, Coin.ME_)
            bpy.context.scene.collection.objects.link(self.o)
        self.place()

    def place(self, M=None):
        self.o.matrix_world = FAR if M is None else M
        self.o.hide_render = self.o.hide_viewport = M is None


# ---------------------------------------------------------------- the little one
def waterlight(name):
    """The water at the bottom of the well: blue green light that wanders. Returns material, strength, W."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
    tc, vo, ns, mx, rp, em, ml, o = N("TexCoord"), N("TexVoronoi"), N("TexNoise"), N("MixRGB"), N("ValToRGB"), N("Emission"), N("Math"), N("OutputMaterial")
    ns.noise_dimensions = vo.voronoi_dimensions = "4D"
    vo.feature = "SMOOTH_F1"
    mx.inputs[0].default_value = 0.30
    ln(tc.outputs["UV"], ns.inputs["Vector"]), ln(tc.outputs["UV"], mx.inputs[1]), ln(ns.outputs["Color"], mx.inputs[2]), ln(mx.outputs[0], vo.inputs["Vector"])
    ns.inputs["Scale"].default_value, vo.inputs["Scale"].default_value = 3.0, 5.0
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.10, (0.010, 0.070, 0.075, 1), 0.62, (0.200, 0.900, 0.780, 1)
    ln(vo.outputs["Distance"], rp.inputs[0]), ln(rp.outputs[0], em.inputs[0]), ln(em.outputs[0], o.inputs[0])
    nt.nodes.remove(ml)
    return m, em.inputs["Strength"], (vo.inputs["W"], ns.inputs["W"])


class Deep:
    """A shaft of small stones that narrows away from the edge of the hood; water at its end."""

    def __init__(self, m, par, name):
        n, k = 72, 26
        P, F, UV = [], [], []
        for j in range(k):
            u = j / (k - 1)
            s = 1 - 0.72 * u ** 0.62
            for i in range(n):
                a = 2 * PI * i / n
                P.append((C(a) * 0.095 * s * (1 - 0.14 * max(0, S(a)) ** 3), -0.066 + 0.190 * u, 0.099 + S(a) * 0.121 * s + 0.006 * u))
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)]
        o = E.solid(name + "_shaft", P, F, m["hoodstone"][0], par, True)
        L = o.data.uv_layers.new(name="uv")
        for q in o.data.polygons:
            for li, vi in zip(q.loop_indices, q.vertices):
                i, j = vi % n, vi // n
                i = n if i == 0 and any(w % n == n - 1 for w in q.vertices) else i
                L.data[li].uv = (i / n, j / (k - 1))
        mt, self.e, self.w = waterlight(name + "_water")
        q = V.grid(name + "_wd", 24, 24, lambda u, v: ((u - 0.5) * 0.085, 0.112 + 0 * u, 0.105 + (v - 0.5) * 0.095), mt)
        q.parent = par
        Lw = q.data.uv_layers.new(name="uv") if not q.data.uv_layers else q.data.uv_layers[0]
        for pl in q.data.polygons:
            for li, vi in zip(pl.loop_indices, pl.vertices):
                x, _, z = q.data.vertices[vi].co
                Lw.data[li].uv = (x * 14, z * 14)
        self.glow = m["hoodstone"][1]

    def set(self, k, t):
        self.e.default_value = 1.3 * k
        self.glow.default_value = 0.55 * k
        for w in self.w:
            w.default_value = 0.35 * t


def shaftstone(name, rows=13, per=16):
    """Small stones by uv (round, deep); the light of the water climbs up them. Returns material, strength."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
    tc, mp, br, ns, sx, mr, ml, mc = N("TexCoord"), N("Mapping"), N("TexBrick"), N("TexNoise"), N("SeparateXYZ"), N("MapRange"), N("Math"), N("MixRGB")
    mp.inputs["Scale"].default_value = (per, rows, 1)
    br.inputs["Scale"].default_value, br.inputs["Mortar Size"].default_value, br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = 1.0, 0.075, 1.0, 1.0
    br.inputs["Mortar Smooth"].default_value = 0.6
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (0.150, 0.140, 0.115, 1), (0.085, 0.082, 0.070, 1), (0.006, 0.007, 0.007, 1)
    ln(tc.outputs["UV"], mp.inputs[0]), ln(mp.outputs[0], br.inputs["Vector"]), ln(br.outputs["Color"], p.inputs["Base Color"]), ln(tc.outputs["UV"], sx.inputs[0])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.25, 1.0
    ml.operation = "POWER"
    ml.inputs[1].default_value = 2.2
    ln(sx.outputs["Y"], mr.inputs[0]), ln(mr.outputs[0], ml.inputs[0])
    mc.blend_type = "MULTIPLY"
    mc.inputs[0].default_value = 1.0
    ln(br.outputs["Color"], mc.inputs[1])
    mc.inputs[2].default_value = (0.9, 5.2, 4.6, 1)
    nt.nodes.remove(ns)
    mx = N("MixRGB")
    mx.inputs[1].default_value = (0, 0, 0, 1)
    ln(ml.outputs[0], mx.inputs[0]), ln(mc.outputs[0], mx.inputs[2]), ln(mx.outputs[0], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value, p.inputs["Roughness"].default_value = 0.5, 0.6
    return m, p.inputs["Emission Strength"]


class Munaciello:
    """A hood, two buckles, an open hand: 0.80 m tall, he looks towards -Y. There is no face in the hood: it goes down like a well, and there is water at the bottom.
    pose(M, step=metres walked, hands=(right, left) (his own frame: (wrist, fingers, palm) or None), nod, turn, lean, glow 0..1 of the water in the hood, lift: feet off the ground)"""

    def __init__(self, m, name="mu"):
        self.m = m
        r = self.root = H.empty(name)
        rng = np.random.default_rng(4)
        n = 120
        rows = []
        for z, w, d, y, f in ((0.018, 0.168, 0.158, 0.010, 0.020), (0.030, 0.172, 0.162, 0.010, 0.020), (0.12, 0.158, 0.146, 0.008, 0.017), (0.24, 0.140, 0.124, 0.004, 0.012), (0.33, 0.128, 0.108, 0.002, 0.007), (0.345, 0.120, 0.100, 0.002, 0.003),
                               (0.360, 0.126, 0.104, 0.002, 0.005), (0.44, 0.140, 0.104, 0.002, 0.006), (0.500, 0.142, 0.096, 0.004, 0.005), (0.535, 0.124, 0.088, 0.006, 0.003), (0.560, 0.092, 0.076, 0.008, 0.001), (0.580, 0.070, 0.066, 0.008, 0.0)):
            rows.append((z, w, d, y, f))
        zz = np.concatenate([np.linspace(a[0], b[0], 7)[:-1] for a, b in zip(rows, rows[1:])] + [[rows[-1][0]]])
        g = [np.interp(zz, [q[0] for q in rows], [q[j] for q in rows]) for j in (1, 2, 3, 4)]
        ph = rng.uniform(0, 6, 5)
        self.base = np.array([[(C(a) * (w + f * (S(9 * a + ph[0] + 1.6 * z) + 0.6 * S(17 * a + ph[1] - 3 * z))), y + S(a) * (d + f * (S(9 * a + ph[0] + 1.6 * z) + 0.6 * S(17 * a + ph[1] - 3 * z))), z) for a in [2 * PI * i / n for i in range(n)]]
                              for z, w, d, y, f in zip(zz, *g)])
        self.body = D.loft(name + "_robe", self.base.tolist(), m["robe"], r, cap=False)
        self.body.modifiers.new("t", "SOLIDIFY").thickness = 0.006
        self.low = np.clip((0.345 - self.base[..., 2]) / 0.33, 0, 1)
        D.tube(name + "_cord", [V3((C(a) * 0.1255, 0.002 + S(a) * 0.1055, 0.346 + 0.004 * S(3 * a))) for a in np.linspace(0, 2 * PI, 40)], 0.0062, m["linen_"], r)
        for s, l in ((-1, 0.15), (1, 0.19)):
            D.tube(name + "_cord", [V3((0.055 + 0.010 * s, -0.098, 0.344)), V3((0.058 + 0.012 * s, -0.118, 0.300)), V3((0.060 + 0.016 * s, -0.132, 0.344 - l))], 0.0055, m["linen_"], r)
        # the hood: rings from the front edge back
        h = self.head = H.empty(name + "_hd", r, (0, 0.004, 0.560))
        ring = []
        for y, w, zc, hh in ((-0.080, 0.084, 0.098, 0.118), (-0.092, 0.092, 0.100, 0.128), (-0.086, 0.098, 0.101, 0.134), (-0.050, 0.106, 0.102, 0.136), (0.000, 0.110, 0.100, 0.132), (0.045, 0.102, 0.092, 0.120), (0.085, 0.080, 0.078, 0.096), (0.115, 0.052, 0.058, 0.066), (0.138, 0.028, 0.034, 0.040), (0.150, 0.010, 0.012, 0.018)):
            row = []
            for i in range(96):
                a = 2 * PI * i / 96
                up = max(0.0, S(a))
                k = 1 + 0.030 * S(5 * a + 9 * y) * (0.4 + 0.6 * abs(C(a)))
                row.append((C(a) * w * k * (1 - 0.16 * up ** 3), y + 0.016 * up ** 2 - 0.020 * max(0, -S(a)) ** 2, zc + S(a) * hh * k + 0.006 * S(3 * a + 20 * y)))
            ring.append(row)
        o = D.loft(name + "_hood", ring, m["cape_"], h, cap=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.007
        # a cape over the shoulders that the hood grows out of
        cp = []
        for j in range(26):
            u = j / 25
            z = 0.612 - 0.150 * u ** 1.15
            w, d = float(np.interp(u, (0, 0.25, 0.6, 1), (0.088, 0.128, 0.172, 0.186))), float(np.interp(u, (0, 0.25, 0.6, 1), (0.084, 0.104, 0.122, 0.132)))
            cp.append([(C(a) * (w + 0.007 * u * S(11 * a + 1.3)), 0.006 + S(a) * (d + 0.007 * u * S(11 * a + 1.3)), z - 0.012 * u * S(a) + 0.004 * S(7 * a) * u) for a in [2 * PI * i / n for i in range(n)]])
        D.loft(name + "_cape", cp, m["cape_"], r, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        self.well = Deep(m, h, name)
        self.arm = []
        for s in (-1, 1):
            hd = B.Hand(f"{name}_h{s}", m["monksk"], m["nails"], s=-s, arm=0.10, size=0.56, thin=0.92, knob=0.10)
            sl = D.loft(f"{name}_sl{s}", [[(0, 0, 0.001 * j + 1e-4 * i) for i in range(48)] for j in range(22)], m["robe"], None, cap=False)
            sl.modifiers.new("t", "SOLIDIFY").thickness = 0.005
            self.arm.append((hd, sl, s))
        self.shoes = []
        for s in (-1, 1):
            e = H.empty(name + "_sh", r)
            sole = []
            for z, k, u in ((0.000, 0.96, 0), (0.007, 1.0, 0), (0.008, 0.95, 0), (0.020, 0.98, 0), (0.034, 0.90, 0.004), (0.044, 0.70, 0.016), (0.052, 0.44, 0.030)):
                q = []
                for i in range(48):
                    a = 2 * PI * i / 48
                    w = 0.0320 * k * (1 + 0.10 * C(a - PI / 2) * -1)
                    q.append((C(a) * w, -0.032 + S(a) * 0.076 * k + u, z - 0.010 * max(0, -S(a)) * (z > 0.03)))
                sole.append(q)
            D.loft(name + "_shoe", sole, m["shoe_"], e)
            lathe(name + "_ank", [(0.026, 0.040), (0.025, 0.075), (0.026, 0.110)], m["void"], e, (0, 0.012, 0), n=28, cap=False)
            b = H.empty(name + "_bk", e, (0, -0.046, 0.0475))
            b.rotation_euler = (0.42, 0, 0)
            for x in (-0.0165, 0.0165):
                bx(name + "_b", (x, 0, 0), (0.0075, 0.036, 0.0050), m["silver"], b, 0.0016)
            for y in (-0.0150, 0.0150):
                bx(name + "_b", (0, y, 0), (0.040, 0.0075, 0.0050), m["silver"], b, 0.0016)
            bx(name + "_b", (0, 0, 0.001), (0.0035, 0.032, 0.0036), m["silver"], b, 0.001)
            bx(name + "_st", (0, 0, -0.0035), (0.044, 0.022, 0.004), m["shoe_"], b, 0.001)
            self.shoes.append(e)
        self.eye = V3((0, 0, 0.66))
        self.hide()

    def objs(self):
        return [o for q in (self.root, *[a[0].root for a in self.arm]) for o in fam(q) if o.type != "EMPTY"] + [a[1] for a in self.arm]

    def hide(self):
        self.root.matrix_world = FAR
        for h, sl, _ in self.arm:
            h.place()
            sl.hide_render = sl.hide_viewport = True

    def pose(self, M, step=0.0, hands=(None, None), nod=0.0, turn=0.0, tilt=0.0, lean=0.0, glow=1.0, t=0.0, lift=0.0, curl=((0.35, 0.40, 0.45, 0.5), 0.3), sway=0.0, stride=0.13, hem=0.0):
        R = M @ rot(lean, 4, "X")
        self.root.matrix_world = M
        q = step / (2 * stride)
        ft = []
        for i, e in enumerate(self.shoes):
            p = (q + 0.5 * i) % 1.0
            if step == 0.0:
                y, z, a = (-0.018, 0.012)[i], 0.0, 0.0
            elif p < 0.5:                                       # on the ground, going back
                y, z, a = stride * (2 * p - 0.5), 0.0, 0.0
            else:
                w = (p - 0.5) * 2
                y, z, a = stride * (0.5 - w), 0.034 * S(PI * w), 0.35 * S(2 * PI * w)
            e.matrix_local = tr(((-0.060, 0.060)[i], y, z - 0.10 * lift)) @ rot(a, 4, "X") @ rot((0.12, -0.12)[i], 4, "Z")
            ft.append(y)
        # the robe leans with him and swings over the feet
        P = self.base.copy()
        sw = 0.5 * (ft[0] + ft[1])
        k = self.low[..., None] ** 1.3
        P += k * np.array((sway + 0.006 * S(2 * PI * q), 0.35 * sw, 0))
        P[..., 2] += hem * self.low ** 1.2
        a = np.arctan2(P[..., 1], P[..., 0])
        for i, y in enumerate(ft):
            d = np.exp(-((a - (-PI / 2 + (-0.36, 0.36)[i])) / 0.40) ** 2)
            P[..., 1] += np.minimum(0, y) * d * self.low ** 1.6 * 0.9
        L = np.array(rot(lean, 3, "X"))
        up = np.clip((P[..., 2] - 0.10) / 0.25, 0, 1)[..., None]
        P = P * (1 - up) + (P @ L.T) * up
        self.body.data.vertices.foreach_set("co", P.astype(np.float32).ravel()[:len(self.body.data.vertices) * 3])
        self.body.data.update()
        T = rot(lean, 4, "X")
        for o in fam(self.root):
            if o.name.startswith(("mu_cape", "mu_cord")):
                o.matrix_local = T
        HL = T @ tr((0, 0.004, 0.560)) @ rot(turn, 4, "Z") @ rot(nod, 4, "X") @ rot(tilt, 4, "Y")
        self.head.matrix_local = HL
        HM = M @ HL
        self.well.set(glow, t)
        for (h, sl, s), w in zip(self.arm, hands):
            sh = V3((s * 0.125, 0.010, 0.500))
            sh = T @ sh
            if w is None:
                w = (sh + V3((s * 0.040, -0.030, -0.215)), (s * -0.05, -0.18, -1.0), (-s * 1.0, 0.05, 0.0))
                cr = curl
            else:
                cr = w[3] if len(w) > 3 else curl
            G = B.grip(V3(w[0]), V3(w[1]), V3(w[2]))
            h.set(*cr)
            h.place(M @ G)
            sl.hide_render = sl.hide_viewport = False
            F = V3(w[1]).normalized()
            wr = V3(w[0]) + F * 0.012
            el = (sh + wr) / 2 + V3((s * 0.050, 0.050, -0.050)) * min(1.0, max(0.0, 1.25 - (wr - sh).length / 0.24))
            pts = D.bez([sh, sh.lerp(el, 0.6), el.lerp(wr, 0.35), wr], 21)
            rows, up_ = [], V3((s, 0.2, 0.3))
            for j, p in enumerate(pts):
                t_ = (pts[min(21, j + 1)] - pts[max(0, j - 1)]).normalized()
                x = up_.cross(t_).normalized()
                y = t_.cross(x)
                u = j / 21
                r = float(np.interp(u, (0, 0.2, 0.7, 1.0), (0.062, 0.054, 0.050, 0.062)))
                rows.append([M @ (p + (x * C(b) + y * S(b)) * (r + 0.0035 * S(5 * b + 7 * u)) + V3((0, 0, -0.020 * u ** 2 * max(0, -(x * C(b) + y * S(b)).z)))) for b in [2 * PI * i / 48 for i in range(48)]])
            sl.data.vertices.foreach_set("co", np.array(rows, np.float32).ravel()[:len(sl.data.vertices) * 3])
            sl.data.update()
        bpy.context.view_layer.update()
        self.eye = HM @ V3((0, -0.05, 0.108))


# ---------------------------------------------------------------- pieces
def sheetuv(name, x0, x1, y0, y1, z, m, par=None, up="Z", size=1.0):
    """A flat piece with uv in metres. up "Z": floor at z; "Y": wall in the plane y = z (x, height), front towards -Y; "X": wall in the plane x = z (y, height), front towards +X (up "x": towards -X)."""
    q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    P = [(a, b, z) if up == "Z" else (a, z, b) if up == "Y" else (z, a, b) for a, b in q]
    o = E.solid(name, P, [(0, 1, 2, 3) if up in "ZYX" else (3, 2, 1, 0)], m, par, False)
    L = o.data.uv_layers.new(name="uv")
    for pl in o.data.polygons:
        for li, vi in zip(pl.loop_indices, pl.vertices):
            L.data[li].uv = q[vi]
    return o


def planked(name, w, h, m, par, thick=0.028, n=3, back=None):
    """A small door leaf of n boards with two battens; its lower hinge corner is the origin, it reaches to +X, front towards -Y."""
    L = [(tr(((k + 0.5) * w / n, 0, h / 2)), (w / n - 0.003, thick, h)) for k in range(n)]
    BZ.boxes(name, L, m, par)
    BZ.boxes(name + "b", [(tr((w / 2, -thick / 2 - 0.009, z)), (w - 0.05, 0.018, 0.075)) for z in (0.13, h - 0.13)], m, par)


def strap(name, w, z, m, par, y=-0.036):
    """An iron strap hinge on the boards."""
    bx(name, (w * 0.40, y, z), (w * 0.80, 0.006, 0.030), m, par, 0.002)
    lathe(name, [(0.0085, -0.030), (0.0085, 0.030)], m, par, (0, y + 0.004, z), n=14)
    for k in (0.15, 0.40, 0.68):
        lathe(name, [(0.0, 0.004), (0.004, 0.0035), (0.0062, 0.0)], m, par, (0, 0, 0), n=12).matrix_local = tr((w * k, y - 0.003, z)) @ rot(PI / 2, 4, "X")


def chair(m, par, at, turn, k=1.0):
    """A kitchen chair with a seat of twisted straw. It faces -Y."""
    e = H.empty("n_ch", par, at)
    e.rotation_euler, e.scale = (0, 0, turn), (k,) * 3
    for x in (-0.175, 0.175):
        D.tube("n_chl", [V3((x, 0.175, 0.0)), V3((x, 0.180, 0.45)), V3((x * 0.97, 0.225, 0.90))], 0.0165, m["chair_"], e)
        D.tube("n_chl", [V3((x * 1.05, -0.175, 0.0)), V3((x * 1.05, -0.175, 0.455))], 0.0165, m["chair_"], e)
        for z in (0.16, 0.28):
            D.tube("n_chr", [V3((x, 0.175, z)), V3((x * 1.05, -0.175, z))], 0.0085, m["chair_"], e)
    for y, zz in ((-0.175, (0.20, 0.31)), (0.177, (0.24,))):
        for z in zz:
            D.tube("n_chr", [V3((-0.18, y, z)), V3((0.18, y, z))], 0.0085, m["chair_"], e)
    for z in (0.58, 0.70, 0.83):
        BZ.boxes("n_chs", [(tr((0, 0.186 + 0.042 * (z - 0.45) / 0.45, z)), (0.335, 0.012, 0.052))], m["chair_"], e)
    # the seat: four triangles of cord that meet in the middle
    n = 81
    g = np.linspace(-1, 1, n)
    X_, Y_ = np.meshgrid(g, g)
    r = np.maximum(np.abs(X_), np.abs(Y_))
    z = 0.462 + 0.0042 * np.abs(np.sin(r * 15 * PI)) - 0.010 * (1 - r) - 0.012 * (r > 0.985)
    P = np.stack([X_ * 0.195, Y_ * 0.192, z], -1).reshape(-1, 3)
    i = np.arange(n * n).reshape(n, n)
    E.solid("n_seat", P, np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(), m["seat_"], e, True)
    return e


def plate(m, par, at, r=0.120):
    return lathe("n_plate", [(0.0, 0.006), (r * 0.55, 0.006), (r * 0.66, 0.011), (r * 0.98, 0.024), (r, 0.0245), (r * 0.985, 0.021), (r * 0.66, 0.006), (r * 0.5, 0.0), (0.0, 0.0)], m["white_"], par, at, n=56, cap=False)


def glass_(m, par, at, r=0.031, h=0.095):
    return lathe("n_glass", [(0.0, 0.006), (r * 0.80, 0.006), (r * 0.98, h), (r, h + 0.001), (r * 1.02, h), (r * 0.86, 0.002), (r * 0.80, 0.0), (0.0, 0.0)], m["glass_"], par, at, n=36, cap=False)


def moka(m, par, at):
    e = H.empty("n_moka", par, at)
    n = 8
    ring = lambda r, z: [(C(a) * r, S(a) * r, z) for a in [2 * PI * (i + 0.5) / n for i in range(n)]]    # noqa: E731
    D.loft("n_mk", [ring(r, z) for r, z in ((0.050, 0.0), (0.052, 0.004), (0.043, 0.075), (0.044, 0.080), (0.040, 0.088), (0.052, 0.155), (0.053, 0.158))], m["alu"], e)
    D.loft("n_mkl", [ring(r, z) for r, z in ((0.054, 0.158), (0.050, 0.165), (0.012, 0.180))], m["alu"], e)
    lathe("n_mkk", [(0.007, 0.178), (0.012, 0.190), (0.012, 0.204), (0.004, 0.210)], m["wick_"], e, n=16)
    D.tube("n_mkh", [V3((0.046, 0, 0.150)), V3((0.088, 0, 0.150)), V3((0.092, 0, 0.128)), V3((0.080, 0, 0.082))], 0.0072, m["wick_"], e)
    return e


class Cuscino:
    """A pillow. Its middle is the origin, x wide, y deep, z up. shape(lift 0..1): one near corner held up. dent: where a head was."""

    def __init__(self, m, name, w=0.66, d=0.44, seed=1):
        nx, ny = 88, 62
        u, v = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny))
        self.u, self.v, self.w, self.d = u.ravel(), v.ravel(), w, d
        pin = 1 - 0.060 * (np.abs(self.u) ** 3) * (1 - self.v ** 2) ** 0.5
        pin2 = 1 - 0.080 * (np.abs(self.v) ** 3) * (1 - self.u ** 2) ** 0.5
        self.X, self.Y = self.u * w / 2 * pin2, self.v * d / 2 * pin
        e = np.clip((1 - np.abs(self.u) ** 2.6), 0, 1) ** 0.48 * np.clip((1 - np.abs(self.v) ** 2.6), 0, 1) ** 0.48
        wr = 0.10 * V.nz(self.u * 2.0, self.v * 1.4, 1.0, seed) + 0.055 * V.nz(self.u * 5, self.v * 3.2, 1.0, seed + 3)
        edge = np.maximum(np.abs(self.u), np.abs(self.v))
        pl = 0.09 * np.sin(24 * np.where(np.abs(self.u) > np.abs(self.v), self.v, self.u) + 2 * V.nz(self.u * 3, self.v * 3, 1.0, seed + 5)) * np.clip((edge - 0.62) / 0.3, 0, 1) * np.clip((1 - edge) * 9, 0, 1)
        self.e, self.r = e, 1 + wr + pl
        i = np.arange(nx * ny).reshape(ny, nx)
        F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        self.root = H.empty(name)
        self.k = nx * ny
        self.o = E.solid(name + "_c", np.zeros((2 * self.k, 3)), np.concatenate([F, (F + self.k)[:, ::-1]]).tolist(), m["linen_"], self.root, True)
        self.shape()

    def shape(self, lift=0.0, dent=0.0, side=-1):
        top = 0.082 * self.e * self.r - dent * 0.050 * np.exp(-(self.u / 0.45) ** 2 - ((self.v + 0.05) / 0.55) ** 2) * self.e
        bot = -0.040 * self.e * (0.8 + 0.2 * self.r)
        k = np.clip((side * self.u + 0.55) / 1.55, 0, 1) ** 1.6 * np.clip((0.65 - self.v) / 1.65, 0, 1) ** 0.8
        up = lift * 0.200 * k
        P = np.concatenate([np.stack([self.X - side * 0.10 * lift * k, self.Y + 0.05 * lift * k, z + up], -1) for z in (top, bot)])
        self.o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.o.data.update()


class Foto:
    """The photograph in its frame. Origin in the middle of the picture, the picture looks towards -Y. show(n): how many are left on it."""
    W_, H_ = 0.285, 0.306

    def __init__(self, m, par, at, k=1.0, name="n_foto"):
        e = self.root = H.empty(name, par, at)
        e.scale = (k,) * 3
        w, h = self.W_, self.H_
        self.p = []
        for n in range(6):
            o = sheetuv(name + f"{n}", -w / 2, w / 2, -h / 2, h / 2, 0.0, m["photos"][n], e, "Y")
            L = o.data.uv_layers[0]
            for pl in o.data.polygons:
                for li, vi in zip(pl.loop_indices, pl.vertices):
                    L.data[li].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[vi]
            self.p.append(o)
        t = 0.030
        for x, z, a, b in ((0, h / 2 + t / 2, w + 2 * t, t), (0, -h / 2 - t / 2, w + 2 * t, t), (-w / 2 - t / 2, 0, t, h), (w / 2 + t / 2, 0, t, h)):
            bx(name + "_f", (x, -0.004, z), (a, 0.026, b), m["frame_"], e, 0.005)
        for x, z, a, b in ((0, h / 2 + 0.003, w, 0.006), (0, -h / 2 - 0.003, w, 0.006), (-w / 2 - 0.003, 0, 0.006, h), (w / 2 + 0.003, 0, 0.006, h)):
            bx(name + "_f", (x, -0.012, z), (a, 0.020, b), m["silver"], e, 0.001)
        bx(name + "_b", (0, 0.010, 0), (w + 0.04, 0.012, h + 0.04), m["wick_"], e, 0)
        self.show(5)

    def show(self, n, mix=None):
        for i, o in enumerate(self.p):
            o.hide_render = o.hide_viewport = i != n


# ---------------------------------------------------------------- the kitchen
class Cucina:
    """x from XL to XR, the wall with the well at y = YW, I come in at y = YB. set(on, hatch=(left, right) 0..1, glow of the well, t, table="day|two|none|box", rope)"""

    def __init__(self, m, sc):
        r = self.root = H.empty("kc")
        self.m = m
        sheetuv("kc_floor", XL - 0.3, XR + 1.6, YB - 0.3, YW + 0.3, 0.0, m["tile_"], r)
        a, b = WXC - WW / 2, WXC + WW / 2
        o = E.wall("kc_back", XL - 0.2, XR + 0.2, TOP, ((a, b, WZ0, WZ1),), m["wall1"], r, 0.012, 2.0, 0.06, 0.34)
        o.location = (0, YW, 0)
        dado = E.wall("kc_dado", XL - 0.2, XR + 0.2, WZ0 - 0.035, (), m["wall2"], r, 0.012, 2.0, 0.06)
        dado.location = (0, YW - 0.004, 0)
        bx("kc_line", (0, YW - 0.010, WZ0 - 0.033), (XR - XL, 0.012, 0.022), m["wall2"], r, 0.004)
        for x, holes, nm in ((XL, ((-0.55, 0.45, 1.00, 2.30),), "l"), (XR, ((-1.62, -0.72, 0.0, 2.12),), "r")):
            o = E.wall("kc_" + nm, YB - 0.2, YW + 0.2, TOP, holes, m["wall1"], r, 0.012, 3.0 + len(nm), 0.06, 0.24)
            o.matrix_local = tr((x, 0, 0)) @ (rot(PI / 2, 4, "Z") if nm == "l" else rot(PI / 2, 4, "Z") @ Matrix.Scale(-1, 4, (0, 1, 0)))
            for y0, y1 in ((YB, YW),) if nm == "l" else ((YB, -1.62), (-0.72, YW)):
                bx("kc_dd", (x + (0.006 if nm == "l" else -0.006), (y0 + y1) / 2, (WZ0 - 0.035) / 2), (0.012, y1 - y0, WZ0 - 0.035), m["wall2"], r, 0.002)
        bx("kc_ceil", (0.3, -0.6, TOP + 0.03), (5.6, 5.8, 0.06), m["ceil_"], r, 0)
        for y in (-2.1, -1.0, 0.1, 1.2):
            bx("kc_beam", (0, y, TOP - 0.075), (4.5, 0.13, 0.17), m["table_"], r, 0.012)
        bx("kc_near", (0, YB - 0.12, 1.5), (5.0, 0.2, 3.2), m["wall1"], r, 0)
        # the well: marble sill, wooden frame, two leaves, the shaft behind
        bx("kc_sill", (WXC, YW - 0.035, WZ0 - 0.018), (WW + 0.20, 0.24, 0.042), m["marb"], r, 0.008)
        for x in (a - 0.030, b + 0.030):
            bx("kc_wf", (x, YW - 0.012, (WZ0 + WZ1) / 2), (0.062, 0.050, WZ1 - WZ0 + 0.02), m["hatch"], r, 0.005)
        bx("kc_wf", (WXC, YW - 0.014, WZ1 + 0.035), (WW + 0.17, 0.056, 0.070), m["hatch"], r, 0.006)
        self.leaf = []
        for s, x in ((1, a + 0.004), (-1, b - 0.004)):
            e = H.empty("kc_leaf", r, (x, YW - 0.028, WZ0 + 0.006))
            q = H.empty("kc_leafi", e)
            q.scale = (s, 1, 1)
            planked("kc_hl", WW / 2 - 0.007, WZ1 - WZ0 - 0.012, m["hatch"], q)
            for z in (0.13, WZ1 - WZ0 - 0.145):
                strap("kc_st", WW / 2 - 0.02, z, m["iron_"], q)
            self.leaf.append((e, s))
        self.bar = H.empty("kc_bar", r, (WXC - 0.10, YW - 0.082, (WZ0 + WZ1) / 2))
        bx("kc_bolt", (0.10, 0, 0), (0.26, 0.012, 0.034), m["iron_"], self.bar, 0.004)
        for x in (a - 0.02, b + 0.02):
            for z in (WZ0 + 0.2,):
                pass
        st = m["tufa"]
        for nm, c, s_ in (("a", (WXC - 0.46, 2.62, 0.2), (0.06, 1.0, 7.0)), ("a", (WXC + 0.46, 2.62, 0.2), (0.06, 1.0, 7.0)), ("a", (WXC, 3.08, 0.2), (0.98, 0.06, 7.0)), ("a", (WXC, 2.17, -1.4), (0.98, 0.06, 4.4)), ("a", (WXC, 2.17, 2.75), (0.98, 0.06, 2.2))):
            bx("kc_sh" + nm, c, s_, st, r, 0)
        self.wm, self.wE, self.wW = waterlight("n_kwater")
        w = V.grid("kc_water", 30, 30, lambda u, v: (WXC - 0.43 + 0.86 * u, 2.20 + 0.85 * v, -3.0 + 0 * u), self.wm)
        w.parent = r
        L = w.data.uv_layers.new(name="uv") if not w.data.uv_layers else w.data.uv_layers[0]
        for pl in w.data.polygons:
            for li, vi in zip(pl.loop_indices, pl.vertices):
                L.data[li].uv = (w.data.vertices[vi].co.x * 1.6, w.data.vertices[vi].co.y * 1.6)
        D.tube("kc_iron", [V3((WXC - 0.44, 2.62, 1.98)), V3((WXC + 0.44, 2.62, 1.98))], 0.014, m["iron_"], r)
        lathe("kc_pul", [(0.055, -0.014), (0.060, -0.012), (0.048, 0.0), (0.060, 0.012), (0.055, 0.014)], m["iron_"], r, (0, 0, 0), n=30).matrix_local = tr((WXC, 2.62, 1.90)) @ rot(PI / 2, 4, "Y")
        for y in (-0.050, 0.050):
            D.tube("kc_rope", [V3((WXC + 0.01 * S(z * 3), 2.62 + y, z)) for z in np.linspace(1.92, -2.9 if y < 0 else 0.4, 24)], 0.0085, m["seat_"], r)
        self.li = BZ.lamp("kc_wl", "POINT", (0.22, 0.95, 0.80), 0.0, 0.12)
        self.li.location = (WXC, 2.55, 0.62)
        self.lo = BZ.lamp("kc_wo", "AREA", (0.22, 0.95, 0.80), 0.0, 0.55)
        self.lo.data.size = 0.55
        self.lo.matrix_world = tr((WXC, 2.12, 1.20)) @ (V3((0.15, -1.2, -0.30))).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        # the hearth of tiles, two rings, a hood of plaster over it
        bx("kc_hob", (1.32, 1.50, 0.41), (1.62, 0.62, 0.82), m["wall1"], r, 0.01)
        sheetuv("kc_hobt", 0.51, 2.13, 0.02, 0.80, 1.186, m["wtile"], r, "Y")
        sheetuv("kc_hobs", 1.19, 1.81, 0.02, 0.80, 0.507, m["wtile"], r, "x")
        bx("kc_top", (1.31, 1.49, 0.845), (1.68, 0.68, 0.045), m["marb"], r, 0.008)
        sheetuv("kc_spl", 0.51, 2.15, 0.87, 1.47, YW - 0.030, m["wtile"], r, "Y")
        bx("kc_arch", (1.05, 1.172, 0.33), (0.40, 0.02, 0.44), m["wick_"], r, 0.02)
        for x in (1.05, 1.62):
            for k in range(3):
                D.tube("kc_ring", [V3((x + C(q) * (0.045 + 0.035 * k), 1.46 + S(q) * (0.045 + 0.035 * k), 0.880)) for q in np.linspace(0, 2 * PI, 40)], 0.005, m["iron_"], r)
            for k in range(4):
                D.tube("kc_ring", [V3((x + C(k * PI / 2 + 0.78) * 0.03, 1.46 + S(k * PI / 2 + 0.78) * 0.03, 0.892)), V3((x + C(k * PI / 2 + 0.78) * 0.135, 1.46 + S(k * PI / 2 + 0.78) * 0.135, 0.892))], 0.006, m["iron_"], r)
        D.loft("kc_hood", [[(1.32 + sx * w / 2, y, z) for sx, y in ((-1, YW), (-1, YW - d), (1, YW - d), (1, YW))] for z, w, d in ((1.92, 1.74, 0.66), (1.98, 1.76, 0.68), (2.02, 1.70, 0.64), (TOP, 1.20, 0.34))], m["wall1"], r, cap=False)
        bx("kc_hoodr", (1.32, YW - 0.335, 1.935), (1.80, 0.70, 0.050), m["marb"], r, 0.010)
        self.moka = moka(m, r, (1.05, 1.46, 0.898))
        lathe("kc_pot", [(0.0, 0.0), (0.112, 0.0), (0.122, 0.010), (0.125, 0.145), (0.130, 0.148), (0.118, 0.146), (0.115, 0.012), (0.0, 0.010)], m["white_"], r, (1.62, 1.46, 0.898), n=48, cap=False)
        D.tube("kc_poth", [V3((1.62 - 0.122, 1.46, 1.01)), V3((1.62 - 0.155, 1.46, 1.02)), V3((1.62 - 0.155, 1.46, 0.99)), V3((1.62 - 0.122, 1.46, 0.985))], 0.006, m["wick_"], r)
        for i, x in enumerate((0.72, 0.86, 1.00)):              # ladles on a rail
            D.tube("kc_lad", [V3((x, YW - 0.050, 1.66)), V3((x, YW - 0.046, 1.36))], 0.0045, m["alu"], r)
            lathe("kc_ladb", [(0.0, -0.020), (0.020, -0.016), (0.034, 0.0), (0.030, 0.0), (0.0, -0.014)], m["alu"], r, (x, YW - 0.062, 1.35), n=26, cap=False)
        D.tube("kc_rail", [V3((0.62, YW - 0.055, 1.665)), V3((1.40, YW - 0.055, 1.665))], 0.006, m["iron_"], r)
        # the window: frame, sash bars, folded shutters, white air behind it
        for y in (-0.55, 0.45):
            bx("kc_wn", (XL - 0.10, y, 1.65), (0.07, 0.055, 1.34), m["hatch"], r, 0.005)
        for z, h in ((1.0, 0.055), (2.30, 0.055), (1.86, 0.035), (1.43, 0.035)):
            bx("kc_wn", (XL - 0.10, -0.05, z), (0.06, 1.02, h), m["hatch"], r, 0.005)
        bx("kc_wn", (XL - 0.10, -0.05, 1.65), (0.06, 0.05, 1.34), m["hatch"], r, 0.005)
        bx("kc_ws", (XL - 0.04, -0.05, 0.985), (0.28, 1.12, 0.035), m["marb"], r, 0.006)
        air, self.air = V.emit("n_air", (0.80, 0.88, 0.95), 1.0)
        bx("kc_air", (XL - 0.60, -0.05, 1.7), (0.02, 2.6, 2.4), air, r, 0).visible_shadow = False
        for s, y in ((-1, -0.60), (1, 0.50)):                   # inner shutters, open
            for k in range(3):
                bx("kc_shu", (XL + 0.020, y + s * (0.075 + 0.13 * k), 1.65), (0.022, 0.126, 1.28), m["hatch"], r, 0.004)
        # hooks on the right wall, beside the door to the hall
        BZ.boxes("kc_peg", [(tr((XR - 0.020, 0.36, 1.66)), (0.024, 1.40, 0.085))], m["table_"], r)
        self.hooks = [-0.18 + 0.27 * k for k in range(5)]
        for y in self.hooks:
            D.tube("kc_hk", [V3((XR - 0.030, y, 1.675)), V3((XR - 0.075, y, 1.665)), V3((XR - 0.088, y, 1.690)), V3((XR - 0.088, y, 1.712))], 0.0055, m["iron_"], r)
        self.lead = self._lead(r, self.hooks[1])
        self._cap(r, self.hooks[0]), self._satchel(r, self.hooks[2]), self._shawl(r, self.hooks[3]), self._jacket(r, self.hooks[4])
        for y, w in ((-1.66, 0.09), (-0.68, 0.09)):
            bx("kc_dr", (XR - 0.012, y, 1.08), (0.05, w, 2.16), m["hatch"], r, 0.006)
        bx("kc_dr", (XR - 0.012, -1.17, 2.165), (0.05, 1.07, 0.09), m["hatch"], r, 0.006)
        for c, s_ in (((XR + 1.45, -1.0, 1.4), (0.1, 4.0, 3.0)), ((XR + 0.8, -2.9, 1.4), (1.6, 0.1, 3.0)), ((XR + 0.8, 0.9, 1.4), (1.6, 0.1, 3.0)), ((XR + 0.8, -1.0, 2.8), (1.6, 4.0, 0.1))):
            bx("kc_hall", c, s_, m["wall1"], r, 0)
        # table, five chairs, the ball, the dog's place
        t = self.table = H.empty("kc_table", r, (0.15, -0.42, 0))
        BZ.boxes("kc_tt", [(tr((0, -0.335 + 0.168 * k, 0.755)), (1.52, 0.164, 0.034)) for k in range(5)], m["table_"], t)
        BZ.boxes("kc_ta", [(tr((0, y, 0.690)), (1.36, 0.024, 0.095)) for y in (-0.36, 0.36)] + [(tr((x, 0, 0.690)), (0.024, 0.72, 0.095)) for x in (-0.68, 0.68)], m["table_"], t)
        for x in (-0.67, 0.67):
            for y in (-0.35, 0.35):
                D.loft("kc_tl", [[(x + C(q) * w, y + S(q) * w, z) for q in [2 * PI * i / 28 for i in range(28)]] for z, w in ((0.0, 0.022), (0.05, 0.027), (0.09, 0.024), (0.40, 0.033), (0.52, 0.036), (0.56, 0.028), (0.60, 0.038), (0.74, 0.038))], m["table_"], t)
        self.chairs = [chair(m, r, p, a_) for p, a_ in (((-0.28, 0.24, 0), 0.05), ((0.58, 0.25, 0), -0.08), ((1.14, -0.46, 0), -PI / 2 - 0.04), ((0.60, -1.06, 0), PI - 0.10), ((-1.00, -0.40, 0), PI / 2 + 0.05))]
        self.ball, _ = ball(m)
        self.ball.parent = r
        self.ball.matrix_local = tr((-1.02, 0.98, 0.105)) @ rot(0.6, 4, "X") @ rot(0.4, 4, "Y")
        self.bed = self._basket(r, (1.78, 0.62, 0.0))
        self.sets = {k: H.empty("kc_s" + k, t) for k in ("day", "two", "box")}
        self._day(self.sets["day"]), self._two(self.sets["two"]), self._box(self.sets["box"])
        self.set(False)

    # things that stay when their people do not
    def _lead(self, r, y):
        m = self.m
        e = H.empty("kc_lead", r, (XR - 0.088, y, 1.700))
        D.tube("kc_ld", [V3((0, 0.008 * S(q) - 0.0, 0.0)) + V3((-0.004, 0.042 * S(q), -0.110 + 0.110 * C(q))) for q in np.linspace(0, 2 * PI, 40)], 0.0050, m["leather"], e)
        D.tube("kc_ld", [V3((-0.004, 0.0, -0.220)), V3((0.004, 0.018, -0.42)), V3((0.010, -0.014, -0.66)), V3((0.008, 0.010, -0.82))], 0.0048, m["leather"], e)
        D.tube("kc_ldk", [V3((0.008, 0.010 + 0.012 * S(q), -0.840 + 0.020 * C(q))) for q in np.linspace(0, 2 * PI, 24)], 0.0026, m["silver"], e)
        q = lathe("kc_col", [(0.060, -0.011), (0.0635, -0.010), (0.0635, 0.010), (0.060, 0.011), (0.0585, 0.0)], m["leather"], e, (0, 0, 0), n=48, cap=False)
        q.matrix_local = tr((0.012, 0.012, -0.918)) @ rot(PI / 2 - 0.25, 4, "Y") @ Matrix.Diagonal((1, 1.0, 1, 1))
        lathe("kc_tag", [(0.0, -0.0015), (0.016, -0.0015), (0.016, 0.0015), (0.0, 0.0015)], m["silver"], e, (0, 0, 0), n=28).matrix_local = tr((0.0, 0.012, -0.996)) @ rot(PI / 2, 4, "Y")
        return e

    def _cap(self, r, y):
        """A boy's sailor cap."""
        m, e = self.m, H.empty("kc_cap", r, (XR - 0.128, y, 1.640))
        e.rotation_euler = (0.06, -0.42, 0)
        lathe("kc_cp", [(0.0, 0.060), (0.080, 0.058), (0.112, 0.046), (0.118, 0.036), (0.100, 0.022), (0.086, 0.016), (0.086, -0.020), (0.083, -0.021)], m["linen_"], e, n=56, cap=False)
        lathe("kc_cpb", [(0.0875, -0.020), (0.0885, -0.018), (0.0885, 0.012), (0.0875, 0.014)], m["blueb"], e, n=56, cap=False)
        for s, ln in ((-1, 0.19), (1, 0.165)):                 # its two ribbons
            a = 0.30 * s
            top = V3((-0.0885 * C(a), 0.0885 * S(a), -0.012))
            dn = e.rotation_euler.to_matrix().inverted() @ V3((0, 0, -1))
            sd = V3((0, 1, 0))
            P = [[tuple(top + dn * (ln * k / 14) + sd * (w * 0.0075 + s * 0.030 * (k / 14) ** 1.5 + 0.004 * S(k * 0.8)) + V3((-0.004, 0, 0))) for w in (-1, 1)] for k in range(15)]
            D.loft("kc_rib", P, m["blueb"], e, cap=False, closed=False)

    def _satchel(self, r, y):
        m, e = self.m, H.empty("kc_sat", r, (XR - 0.075, y, 1.30))
        bx("kc_sa", (0, 0, 0), (0.075, 0.250, 0.185), m["leather"], e, 0.014)
        bx("kc_sa", (-0.040, 0, 0.022), (0.010, 0.256, 0.125), m["leather"], e, 0.006)
        for q in (-0.065, 0.065):
            bx("kc_sab", (-0.047, q, -0.012), (0.006, 0.018, 0.105), m["leather"], e, 0.002), bx("kc_sab", (-0.052, q, -0.045), (0.005, 0.026, 0.020), m["silver"], e, 0.002)
        D.tube("kc_sas", [V3((0.0, -0.118, 0.085)), V3((-0.006, -0.062, 0.26)), V3((-0.010, 0.0, 0.392)), V3((-0.006, 0.062, 0.26)), V3((0.0, 0.118, 0.085))], 0.0062, m["leather"], e)

    def _shawl(self, r, y):
        def f(u, v):
            w = (0.030 + 0.155 * v ** 0.7)
            a = (u - 0.5) * 2
            return XR - 0.052 - 0.030 * np.cos(a * 11 + 2 * v) * (0.35 + 0.65 * v) - 0.018 * (1 - v), y + a * w, 1.705 - 0.72 * v - 0.05 * np.abs(a) * v + 0.012 * np.sin(a * 11)
        o = V.grid("kc_shawl", 120, 60, f, self.m["wool_"])
        o.parent = r
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.006

    def _jacket(self, r, y):
        def f(u, v):
            a = (u - 0.5) * 2
            w = np.interp(v, (0, 0.06, 0.16, 0.6, 1), (0.035, 0.10, 0.185, 0.175, 0.185))
            return XR - 0.040 - 0.045 * np.sqrt(np.clip(1 - np.abs(a) ** 3, 0, 1)) * np.interp(v, (0, 0.15, 1), (0.5, 1.0, 1.15)) - 0.010 * np.cos(a * 9 + 3 * v), y + a * w, 1.715 - 0.80 * v - 0.055 * np.abs(a) ** 2 * (v < 0.99)
        o = V.grid("kc_jack", 90, 60, f, self.m["trous"])
        o.parent = r
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.008
        for s in (-1, 1):
            D.tube("kc_jacks", [V3((XR - 0.075, y + s * 0.165, 1.60)), V3((XR - 0.080, y + s * 0.205, 1.36)), V3((XR - 0.075, y + s * 0.195, 1.06))], 0.042, self.m["trous"], r)

    def _basket(self, r, at):
        """Where the dog sleeps: a cushion with a hollow in it, a bowl."""
        m, e = self.m, H.empty("kc_dogbed", r, at)
        rows = []
        for q, z in ((0.02, 0.040), (0.10, 0.038), (0.17, 0.046), (0.215, 0.078), (0.250, 0.090), (0.285, 0.070), (0.292, 0.035), (0.270, 0.004), (0.02, 0.0)):
            rows.append([(C(a) * q * (1 + 0.03 * S(5 * a + 1)), S(a) * q * 0.86, z + 0.006 * S(7 * a + 2 * q * 9)) for a in [2 * PI * i / 72 for i in range(72)]])
        D.loft("kc_db", rows, m["wool_"], e)
        self.bowl0 = self._bowl(e, (-0.44, -0.10, 0.0))
        return e

    def _bowl(self, par, at):
        return lathe("kc_dbowl", [(0.0, 0.010), (0.062, 0.010), (0.078, 0.046), (0.086, 0.048), (0.089, 0.044), (0.080, 0.0), (0.0, 0.0)], self.m["white_"], par, at, n=48, cap=False)

    def _day(self, e):
        m = self.m
        for x, y in ((-0.42, 0.24), (0.42, 0.24), (-0.42, -0.24), (0.44, -0.24)):
            lathe("kc_cup", [(0.0, 0.006), (0.030, 0.006), (0.040, 0.060), (0.043, 0.061), (0.034, 0.0), (0.0, 0.0)], m["white_"], e, (x, y, 0.772), n=36, cap=False)
        plate(m, e, (0.0, 0.02, 0.772), 0.15)
        o = E.solid("kc_loaf", *_loaf(), m["bread"], e, True)
        o.location = (0.0, 0.02, 0.785)
        lathe("kc_jug", [(0.0, 0.0), (0.050, 0.0), (0.066, 0.06), (0.062, 0.11), (0.040, 0.155), (0.046, 0.185), (0.043, 0.186), (0.036, 0.155), (0.0, 0.05)], m["white_"], e, (0.25, 0.10, 0.772), n=40, cap=False)
        D.tube("kc_jugh", [V3((0.292, 0.10, 0.935)), V3((0.350, 0.10, 0.925)), V3((0.350, 0.10, 0.860)), V3((0.312, 0.10, 0.835))], 0.0065, m["white_"], e)

    def _two(self, e):
        m = self.m
        for y, a in ((-0.24, 0), (0.24, PI)):
            q = H.empty("kc_pl", e, (0.02, y, 0.772))
            q.rotation_euler = (0, 0, a)
            plate(m, q, (0, 0, 0))
            D.tube("kc_fork", [V3((-0.165, -0.085, 0.003)), V3((-0.163, 0.02, 0.006)), V3((-0.162, 0.085, 0.008))], 0.0036, m["silver"], q)
            D.tube("kc_knife", [V3((0.165, -0.085, 0.003)), V3((0.164, 0.085, 0.004))], 0.0046, m["silver"], q)
            glass_(m, q, (0.115, 0.135, 0))
        c = lathe("kc_cand", [(0.0, 0.0), (0.048, 0.0), (0.050, 0.008), (0.016, 0.014), (0.013, 0.070), (0.018, 0.076), (0.0115, 0.078), (0.0115, 0.190), (0.006, 0.195), (0.0, 0.195)], m["white_"], e, (0.30, 0.02, 0.772), n=30, cap=False)
        c.name = "kc_candle"
        lathe("kc_wick", [(0.0012, 0.0), (0.0010, 0.012)], m["wick_"], e, (0.30, 0.02, 0.966), n=8)

    def _box(self, e):
        """The landlady's crate with what was left behind."""
        m, q = self.m, H.empty("kc_crate", e, (-0.30, -0.02, 0.772))
        for s in (-1, 1):
            BZ.boxes("kc_cr", [(tr((0, s * 0.165, 0.045 + 0.075 * k)), (0.50, 0.012, 0.066)) for k in range(3)] + [(tr((s * 0.250, 0, 0.045 + 0.075 * k)), (0.012, 0.33, 0.066)) for k in range(3)], m["chair_"], q)
        bx("kc_crb", (0, 0, 0.008), (0.49, 0.32, 0.012), m["chair_"], q, 0)
        b, _ = ball(m)
        b.parent, b.matrix_local = q, tr((-0.125, 0.035, 0.165)) @ rot(1.0, 4, "X")
        s = shoe(m, q)
        s.matrix_local = tr((0.105, -0.085, 0.232)) @ rot(0.9, 4, "Z") @ rot(0.32, 4, "X")
        D.tube("kc_crl", [V3((0.02, -0.160, 0.18)), V3((0.03, -0.178, 0.226)), V3((0.045, -0.186, 0.12)), V3((0.06, -0.182, -0.02)), V3((0.075, -0.186, -0.055))], 0.0048, m["leather"], q)

        def f(u, v):
            a = (u - 0.5) * 2
            return 0.12 + a * 0.115, 0.07 + 0.09 * (v - 0.5) * 2, 0.205 + 0.030 * np.cos(a * 7 + 2 * v) * 0.5 + 0.018 * V.nz(u * 5, v * 5, 1.0) - 0.05 * np.abs(a) ** 3
        V.grid("kc_crs", 60, 40, f, m["wool_"]).parent = q

    def set(self, on=True, hatch=(0.0, 0.0), glow=0.0, t=0.0, table="day", air=1.0, bar=True, dogbowl=True):
        self.root.location = (0, 0, 0 if on else -500)
        for (e, s), k in zip(self.leaf, hatch):
            e.rotation_euler = (0, 0, -s * 1.95 * k)
        self.bar.location.z = (WZ0 + WZ1) / 2 if bar else -9
        self.wE.default_value = 1.6 * glow
        for w in self.wW:
            w.default_value = 0.35 * t
        self.li.data.energy, self.lo.data.energy = (8 * glow if on else 0), (12 * glow * min(1.0, max(hatch)) if on else 0)
        self.air.inputs["Emission Strength"].default_value = air
        for k, e in self.sets.items():
            e.location.z = 0 if k == table else -9
        self.bowl0.location.z = 0.0 if dogbowl else -9


def _loaf():
    P, n, k = [], 48, 26
    for j in range(k):
        u = j / (k - 1)
        r = 0.055 * (1 - abs(2 * u - 1) ** 2.6) ** 0.5
        for i in range(n):
            a = 2 * PI * i / n
            cut = 1 - 0.16 * max(0, S(a)) * math.exp(-((((u * 5) % 1) - 0.5) / 0.16) ** 2) * (0.12 < u < 0.88)
            P.append(((u - 0.5) * 0.27, C(a) * r * 1.12, max(-0.004, 0.030 + S(a) * r * cut)))
    return P, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)]


def shoe(m, par=None, name="n_scarpa", k=1.0):
    """A small red shoe with a strap: 15 cm, toe towards -Y, sole at z = 0."""
    e = H.empty(name, par)
    e.scale = (k,) * 3
    n = 56

    def ring(z, w, d, y, lift=0.0):
        row = []
        for i in range(n):
            a = 2 * PI * i / n
            waist = 1 - 0.16 * math.exp(-((S(a) - 0.12) / 0.34) ** 2)
            row.append((C(a) * w * waist * (1 + 0.10 * max(0, -S(a))), y + S(a) * d, z + lift * max(0, S(a)) ** 2 - 0.35 * lift * max(0, -S(a)) ** 2))
        return row
    D.loft(name + "_sole", [ring(0.0, 0.0265, 0.074, 0), ring(0.004, 0.0280, 0.0765, 0), ring(0.007, 0.0275, 0.0758, 0)], m["leather"], e)
    up = [ring(0.007, 0.0268, 0.0745, 0), ring(0.018, 0.0276, 0.0752, 0), ring(0.028, 0.0264, 0.0735, 0.0, 0.004), ring(0.036, 0.0236, 0.0680, 0.002, 0.012), ring(0.038, 0.0205, 0.0560, 0.008, 0.018), ring(0.0375, 0.0192, 0.0525, 0.010, 0.018), ring(0.030, 0.0200, 0.0540, 0.009, 0.010), ring(0.010, 0.0215, 0.0640, 0.004)]
    o = D.loft(name + "_up", up, m["red_"], e, cap=False)
    o.modifiers.new("s", "SUBSURF").render_levels = 1
    lathe(name + "_in", [(0.0, 0.0095), (0.021, 0.0095)], m["leather"], e, (0, 0.004, 0), n=30, cap=False).scale = (1, 3.0, 1)
    D.tube(name + "_strap", [V3((-0.0235, 0.012, 0.034)), V3((-0.016, 0.008, 0.050)), V3((0.0, 0.006, 0.055)), V3((0.016, 0.008, 0.050)), V3((0.0245, 0.012, 0.033))], 0.0034, m["red_"], e)
    lathe(name + "_btn", [(0.0, 0.004), (0.0045, 0.003), (0.0055, 0.0)], m["linen_"], e, (0, 0, 0), n=16).matrix_local = tr((0.0250, 0.012, 0.0355)) @ rot(PI / 2, 4, "Y")
    bx(name + "_heel", (0, 0.052, 0.001), (0.040, 0.036, 0.010), m["leather"], e, 0.004)
    return e


# ---------------------------------------------------------------- the bedroom
class Stanza:
    """An iron double bed with its head at y = 2.02 (I sleep at x = 0.40, she at x = -0.42), the photograph and the night table on my side,
    a window on the left, the door to the hall at the foot (y = -2.45). Everything at BX."""
    TOP_, PY, FX = 0.545, 1.70, 1.235

    def __init__(self, m, sc):
        r = self.root = H.empty("sz")
        self.m = m
        x0, x1, y0, y1, h = -2.05, 2.05, -2.45, 2.12, 2.95
        self.box = (x0, x1, y0, y1)
        sheetuv("sz_floor", x0 - 0.3, x1 + 0.3, y0 - 1.6, y1 + 0.3, 0.0, m["tile_"], r)
        o = E.wall("sz_back", x0 - 0.2, x1 + 0.2, h, (), m["wall1"], r, 0.012, 5.0, 0.06)
        o.location = (0, y1, 0)
        o = E.wall("sz_l", y0 - 0.2, y1 + 0.2, h, ((-0.35, 0.75, 0.86, 2.36),), m["wall1"], r, 0.012, 6.0, 0.06, 0.26)
        o.matrix_local = tr((x0, 0, 0)) @ rot(PI / 2, 4, "Z")
        o = E.wall("sz_r", y0 - 0.2, y1 + 0.2, h, (), m["wall1"], r, 0.012, 7.0, 0.06)
        o.matrix_local = tr((x1, 0, 0)) @ rot(PI / 2, 4, "Z") @ Matrix.Scale(-1, 4, (0, 1, 0))
        o = E.wall("sz_f", x0 - 0.2, x1 + 0.2, h, ((0.10, 0.98, 0.0, 2.10),), m["wall1"], r, 0.012, 8.0, 0.06, 0.20)
        o.matrix_local = tr((0, y0, 0)) @ Matrix.Scale(-1, 4, (0, 1, 0))
        for y, w in ((y1 - 0.014, 1), (y0 + 0.014, 0)):
            for a, b in ((x0, x1),) if w else ((x0, 0.05), (1.03, x1)):
                bx("sz_sk", ((a + b) / 2, y, 0.075), (b - a, 0.022, 0.15), m["wall2"], r, 0.004)
        for x in (x0 + 0.014, x1 - 0.014):
            bx("sz_sk", (x, (y0 + y1) / 2, 0.075), (0.022, y1 - y0, 0.15), m["wall2"], r, 0.004)
        bx("sz_ceil", (0, -0.2, h + 0.03), (4.6, 5.4, 0.06), m["ceil_"], r, 0)
        for y in (-1.7, -0.5, 0.7, 1.9):
            bx("sz_beam", (0, y, h - 0.07), (4.2, 0.12, 0.15), m["table_"], r, 0.012)
        # the window
        for y in (-0.35, 0.75):
            bx("sz_wn", (x0 - 0.12, y, 1.61), (0.07, 0.055, 1.54), m["hatch"], r, 0.005)
        for z, q in ((0.86, 0.055), (2.36, 0.055), (1.86, 0.032), (1.36, 0.032)):
            bx("sz_wn", (x0 - 0.12, 0.20, z), (0.06, 1.12, q), m["hatch"], r, 0.005)
        bx("sz_wn", (x0 - 0.12, 0.20, 1.61), (0.06, 0.05, 1.54), m["hatch"], r, 0.005)
        bx("sz_ws", (x0 - 0.03, 0.20, 0.845), (0.30, 1.22, 0.035), m["marb"], r, 0.006)
        air, self.air = V.emit("n_air2", (0.80, 0.88, 0.95), 1.0)
        self.airc = self.air.inputs["Emission Color"]
        bx("sz_air", (x0 - 0.62, 0.20, 1.6), (0.02, 2.8, 2.6), air, r, 0).visible_shadow = False
        BL_ = V.grid                                               # a thin curtain, drawn aside
        for s, a, b in ((1, 0.60, 1.02), (-1, -0.62, -0.20)):
            BL_("sz_cur", 120, 40, lambda u, v, a=a, b=b: (x0 + 0.075 + 0.030 * np.cos(u * 2 * PI * 5 + 1.2 * v) * (0.5 + 0.5 * v), a + (b - a) * u + 0.03 * np.sin(v * 3) * (u - 0.5), 2.46 - 2.30 * v + 0 * u), m["linen_"]).parent = r
        D.tube("sz_rod", [V3((x0 + 0.075, -0.72, 2.475)), V3((x0 + 0.075, 1.12, 2.475))], 0.010, m["iron_"], r)
        # the bed
        bw, by0, by1, t = 0.92, 0.02, 2.02, self.TOP_
        for y, hh, n in ((by1, 1.22, 9), (by0, 0.86, 9)):
            for x in (-bw, bw):
                D.tube("sz_ip", [V3((x, y, 0.0)), V3((x, y, hh))], 0.019, m["iron_"], r)
                lathe("sz_kn", [(0.0, 0.052), (0.020, 0.046), (0.029, 0.026), (0.022, 0.006), (0.014, 0.0)], m["iron_"], r, (x, y, hh), n=28, cap=False)
            for z in (hh - 0.10, 0.42):
                D.tube("sz_ir", [V3((-bw, y, z)), V3((bw, y, z))], 0.011, m["iron_"], r)
            for k in range(1, n):
                x = -bw + 2 * bw * k / n
                D.tube("sz_iv", [V3((x, y, 0.42)), V3((x, y, hh - 0.10))], 0.0070, m["iron_"], r)
            for k in range(n):                                    # small arches on top
                a, b = -bw + 2 * bw * k / n, -bw + 2 * bw * (k + 1) / n
                D.tube("sz_ia", [V3(((a + b) / 2 - C(q) * (b - a) / 2, y, hh - 0.10 + S(q) * 0.075)) for q in np.linspace(0, PI, 14)], 0.0060, m["iron_"], r)
        for x in (-bw, bw):
            bx("sz_rail", (x, (by0 + by1) / 2, 0.36), (0.030, by1 - by0, 0.055), m["iron_"], r, 0.004)
        bx("sz_mat", (0, 1.02, t - 0.105), (1.76, 1.90, 0.20), m["linen_"], r, 0.045)

        def sheet(u, v):
            x, y = -0.915 + 1.83 * u, 0.055 + 1.905 * v
            e = np.clip(np.maximum((np.abs(x) - 0.855) / 0.06, np.maximum((0.10 - y) / 0.045, (y - 1.915) / 0.045)), 0, 1)
            cr = 0.010 * V.nz(x * 3, y * 3, 1.0, 2) + 0.006 * np.sin(x * 26 + 5 * V.nz(x * 2, y * 2, 1.0, 5)) * np.exp(-((y - 1.45) / 0.22) ** 2)
            return x, y, t + cr - 0.20 * e ** 1.6
        V.grid("sz_sheet", 170, 150, sheet, m["linen_"]).parent = r
        self.cover = E.solid("sz_cover", np.zeros((190 * 130, 3)), self._faces(190, 130), m["wool_"], r, True)
        self.fold = E.solid("sz_fold", np.zeros((190 * 26, 3)), self._faces(190, 26), m["linen_"], r, True)
        self.cus = [Cuscino(m, "sz_pa", seed=3), Cuscino(m, "sz_pb", seed=11)]
        for c, x in zip(self.cus, (0.42, -0.42)):
            c.root.parent = r
            c.at = (x, self.PY, t + 0.052)
            c.root.location = c.at
        # night table, lamp, the photograph
        tx, ty = 1.235, 1.80
        self.tz = 0.62
        BZ.boxes("sz_nt", [(tr((tx, ty, 0.605)), (0.44, 0.40, 0.030)), (tr((tx, ty + 0.17, 0.33)), (0.38, 0.02, 0.52)), (tr((tx - 0.185, ty, 0.33)), (0.02, 0.34, 0.52)), (tr((tx + 0.185, ty, 0.33)), (0.02, 0.34, 0.52)), (tr((tx, ty, 0.09)), (0.38, 0.34, 0.02)), (tr((tx, ty, 0.42)), (0.38, 0.34, 0.02))], m["table_"], r)
        bx("sz_dr", (tx, ty - 0.178, 0.510), (0.345, 0.020, 0.135), m["table_"], r, 0.005)
        lathe("sz_kn2", [(0.0, 0.016), (0.010, 0.012), (0.006, 0.0)], m["iron_"], r, (0, 0, 0), n=20).matrix_local = tr((tx, ty - 0.188, 0.510)) @ rot(PI / 2, 4, "X")
        lathe("sz_lb", [(0.0, 0.0), (0.056, 0.0), (0.058, 0.010), (0.018, 0.022), (0.013, 0.050), (0.026, 0.085), (0.013, 0.120), (0.010, 0.155)], m["white_"], r, (tx + 0.10, ty + 0.07, self.tz), n=40)
        self.shm, self.sh = V.emit("n_shade", (0.52, 0.50, 0.44), 0.0)
        lathe("sz_ls", [(0.098, 0.140), (0.060, 0.275)], self.shm, r, (tx + 0.10, ty + 0.07, self.tz), n=56, cap=False)
        self.foto = Foto(m, r, (self.FX, y1 - 0.030, 1.270), 1.18, "sz_foto")
        D.tube("sz_wire", [V3((self.FX - 0.10, y1 - 0.02, 1.480)), V3((self.FX, y1 - 0.02, 1.570)), V3((self.FX + 0.10, y1 - 0.02, 1.480))], 0.0016, m["iron_"], r)
        # the door to the hall
        self.door = H.empty("sz_door", r, (0.98, y0 - 0.02, 0.0))
        bx("sz_dl", (-0.435, 0, 1.045), (0.86, 0.036, 2.08), m["hatch"], self.door, 0.004)
        for z, q in ((0.62, 0.80), (1.62, 0.66)):
            for x in (-0.635, -0.235):
                bx("sz_dp", (x, 0.020, z), (0.29, 0.016, q), m["hatch"], self.door, 0.008)
        lathe("sz_dk", [(0.0, 0.052), (0.021, 0.044), (0.024, 0.030), (0.010, 0.016), (0.022, 0.004), (0.022, 0.0)], m["iron_"], self.door, (0, 0, 0), n=26).matrix_local = tr((-0.80, 0.020, 1.02)) @ rot(-PI / 2, 4, "X")
        for x in (0.06, 1.02):
            bx("sz_df", (x, y0 + 0.016, 1.08), (0.09, 0.05, 2.16), m["hatch"], r, 0.006)
        bx("sz_df", (0.54, y0 + 0.016, 2.145), (1.05, 0.05, 0.09), m["hatch"], r, 0.006)
        for c, s_ in (((0.5, y0 - 1.55, 1.4), (3.2, 0.1, 3.0)), ((-0.9, y0 - 0.8, 1.4), (0.1, 1.6, 3.0)), ((1.9, y0 - 0.8, 1.4), (0.1, 1.6, 3.0)), ((0.5, y0 - 0.8, 2.75), (3.2, 1.7, 0.1))):
            bx("sz_hall", c, s_, m["wall1"], r, 0)
        self.crate = H.empty("sz_crate", r, (0.97, 0.78, t + 0.012))
        Cucina._box(self, self.crate)
        self.set(False)

    @staticmethod
    def _faces(nx, ny):
        i = np.arange(nx * ny).reshape(ny, nx)
        return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist()

    def _linen(self, me, her, back, bare):
        t = self.TOP_
        u, v = np.meshgrid(np.linspace(0, 1, 190), np.linspace(0, 1, 130))
        u, v = u.ravel(), v.ravel()
        x, y = -1.04 + 2.08 * u, 0.02 + (1.30 - 0.02) * v
        k = np.zeros_like(x)
        for a, c in ((me, 0.42), (her, -0.42)):
            k += a * (0.150 * np.exp(-((x - c) / 0.20) ** 2 - ((y - 1.35) / 0.42) ** 2) + 0.110 * np.exp(-((x - c - 0.10) / 0.105) ** 2 - ((y - 0.55) / 0.42) ** 2) + 0.110 * np.exp(-((x - c + 0.10) / 0.105) ** 2 - ((y - 0.58) / 0.42) ** 2) + 0.085 * np.exp(-((x - c) / 0.16) ** 2 - ((y - 0.17) / 0.09) ** 2))
        wr = 0.013 * V.nz(x * 3.2, y * 3.2, 1.0, 4) + 0.007 * V.nz(x * 11, y * 5, 1.0, 9)
        e = np.clip((np.abs(x) - 0.90) / 0.14, 0, 1)
        z = t + 0.038 + k + wr - 0.34 * e ** 1.15
        X_ = np.sign(x) * np.minimum(np.abs(x), 0.925 + 0.012 * np.sin(y * 23))
        th = back * np.clip((x + 0.05) / 0.35, 0, 1)                # my side thrown back towards the foot
        Y = y * (1 - 0.62 * th) + 0.02 * th
        z = z + th * (0.055 * np.abs(np.sin(v * 13 + 3 * u)) + 0.10 * v * (1 - v) * 4 * 0.5)
        P = np.stack([X_, Y, z], -1)
        self.cover.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        u, v = np.meshgrid(np.linspace(0, 1, 190), np.linspace(0, 1, 26))
        u, v = u.ravel(), v.ravel()
        x, a = -1.04 + 2.08 * u, 2 * PI * v
        i = np.clip((u * 189).round().astype(int), 0, 189) + 190 * 129
        n = 0.010 * V.nz(x * 5, 0 * x, 1.0)
        Q_ = P[i]
        self.fold.data.vertices.foreach_set("co", np.stack([Q_[:, 0], Q_[:, 1] + 0.085 * np.cos(a) + n, Q_[:, 2] + 0.020 + 0.026 * np.sin(a) + 0.6 * n], -1).astype(np.float32).ravel())
        for o in (self.cover, self.fold):
            o.data.update()
            o.hide_render = o.hide_viewport = bare
        self._was = (me, her, back, bare)

    def set(self, on=True, photo=5, door=0.0, lift=0.0, me=0.0, her=0.0, back=1.0, dent=0.6, dent2=0.0, bare=False, crate=False, air=1.0, tone=(0.80, 0.88, 0.95), lamp=0.0):
        self.root.location = (BX, 0, 0 if on else -500)
        self.crate.location.z = self.TOP_ + 0.012 - 0.772 if crate else -9
        if not on:
            return
        if getattr(self, "_was", None) != (me, her, back, bare):
            self._linen(me, her, back, bare)
        self.foto.show(photo)
        self.door.rotation_euler = (0, 0, -1.75 * door)
        self.cus[0].shape(lift, dent, 1), self.cus[1].shape(0.0, dent2)
        for c in self.cus:
            for o in fam(c.root):
                o.hide_render = o.hide_viewport = bare
        self.airc.default_value = (*tone, 1)
        self.air.inputs["Emission Strength"].default_value = air
        self.sh.inputs["Emission Strength"].default_value = 1.5 * lamp


# ---------------------------------------------------------------- the stair
class Scala:
    """Steps of grey lava stone going up between two old walls; daylight from a landing above. Everything at SX. The third step is 0.51 high, its edge at y = 0.62."""
    RISE, GO = 0.170, 0.310

    def __init__(self, m):
        r = self.root = H.empty("ss", None, (SX, 0, 0))
        n = 11
        rng = np.random.default_rng(5)
        for k in range(n):
            z, y = self.RISE * (k + 1), self.GO * k
            nx, P = 60, []
            prof = [(0.0, -self.RISE), (0.0, -0.045), (-0.018, -0.040), (-0.024, -0.020), (-0.016, -0.004), (0.004, 0.0), (0.05, 0.0), (self.GO + 0.02, 0.0)]
            for py, pz in prof:
                for i in range(nx):
                    x = -0.98 + 1.96 * i / (nx - 1)
                    worn = math.exp(-((x + 0.05) / 0.42) ** 2) * 0.016 * (pz > -0.03) * math.exp(-max(0, py) / 0.12)
                    P.append((x, y + py + worn * 0.6, z + pz - worn + 0.002 * noise.noise((x * 7, y * 3 + py * 8, z))))
            E.solid("ss_step", P, [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(prof) - 1) for i in range(nx - 1)], m["lava"], r, True)
        bx("ss_floor", (0, -1.6, -0.03), (2.2, 3.3, 0.06), m["lava"], r, 0)
        for s in (-1, 1):
            o = E.wall("ss_w", -2.6, 4.6, 5.6, (), m["wall1"], r, 0.014, 9.0 + s, 0.09)
            o.matrix_local = tr((s * 0.98, 0, 0)) @ rot(PI / 2, 4, "Z") @ (Matrix.Scale(-1, 4, (0, 1, 0)) if s > 0 else Matrix())
            P = [(s * 0.972, -2.6, 0), (s * 0.972, -0.05, 0), (s * 0.972, 4.4, 4.45 * self.RISE / self.GO)]
            P = P + [(x, y, z + 1.02) for x, y, z in P[::-1]]
            E.solid("ss_dado", P, [(0, 1, 4, 5), (1, 2, 3, 4)], m["wall2"], r, False)
        bx("ss_end", (0, 4.45, 3.8), (2.2, 0.1, 4.2), m["wall1"], r, 0)
        air, self.air = V.emit("n_air3", (0.82, 0.90, 0.97), 1.4)
        bx("ss_win", (0.0, 4.38, 3.35), (0.72, 0.02, 1.15), air, r, 0)
        for x in (-0.36, 0.0, 0.36):
            bx("ss_wb", (x, 4.35, 3.35), (0.04, 0.05, 1.20), m["hatch"], r, 0.004)
        for z in (2.77, 3.35, 3.93):
            bx("ss_wb", (0, 4.35, z), (0.78, 0.05, 0.04), m["hatch"], r, 0.004)
        bx("ss_ceil", (0, 1, 5.3), (2.2, 7.4, 0.1), m["ceil_"], r, 0)
        D.tube("ss_rail", [V3((0.90, -0.9, 0.96)), V3((0.90, -0.1, 0.98)), V3((0.90, 3.4, 0.98 + 3.5 * self.RISE / self.GO))], 0.018, m["iron_"], r)
        for k in range(6):
            y = -0.1 + 0.7 * k
            D.tube("ss_rh", [V3((0.90, y, 0.96 + (y + 0.1) * self.RISE / self.GO)), V3((0.975, y, 0.93 + (y + 0.1) * self.RISE / self.GO))], 0.008, m["iron_"], r)
        self.shoe = shoe(m, r)
        self.shoe.matrix_local = tr((-0.06, 2 * self.GO + 0.135, 3 * self.RISE - 0.002)) @ rot(0.55, 4, "Z")
        self.set(False)

    def set(self, on=True, shoe=True):
        self.root.location = (SX, 0, 0 if on else -500)
        for o in fam(self.shoe):
            if o.type != "EMPTY":
                o.hide_render = o.hide_viewport = not shoe


# ---------------------------------------------------------------- the alley
class Vico:
    """An alley in the old town at dusk, looking along +Y: tall houses, washing from side to side, the bay and the mountain at its end. One window is ours. Everything at VX."""

    def __init__(self, m):
        r = self.root = H.empty("vi")
        rng = random.Random(12)
        w = 1.85
        self.lit, self.lite = V.emit("n_lit", (1.0, 0.80, 0.50), 1.6)
        dark, _ = V.emit("n_unlit", (0.030, 0.045, 0.055), 0.4)
        fac = [old_plaster(f"n_fac{k}", a, b, c, 0.55) for k, (a, b, c) in enumerate((((0.400, 0.330, 0.285), (0.310, 0.255, 0.220), (0.250, 0.225, 0.200)), ((0.300, 0.335, 0.315), (0.225, 0.262, 0.248), (0.330, 0.310, 0.280)), ((0.440, 0.400, 0.350), (0.350, 0.312, 0.270), (0.260, 0.235, 0.205)), ((0.330, 0.270, 0.245), (0.250, 0.205, 0.187), (0.330, 0.310, 0.285))))]
        for s in (-1, 1):
            y, i = -3.0, 0 if s < 0 else 1
            while y < 34:
                L = rng.uniform(5.2, 7.4)
                hh = rng.uniform(13.5, 17.5)
                fl = 3.35
                holes, wins = [], []
                n = max(2, int(L // 2.3))
                for f in range(1, int((hh - 1) // fl) + 1):
                    for k in range(n):
                        c = (k + 0.5) * L / n
                        holes.append((c - 0.50, c + 0.50, f * fl + 0.25, f * fl + 2.35)), wins.append((c, f))
                dcs = [(k + 0.5) * L / n for k in range(n)]
                holes += [(c - 0.62, c + 0.62, 0.0, 2.45) for c in dcs]
                e = H.empty("vi_h", r, (s * w, y, 0))
                q = H.empty("vi_hi", e)
                q.matrix_local = rot(PI / 2, 4, "Z") @ (Matrix.Scale(-1, 4, (0, 1, 0)) if s > 0 else Matrix())
                E.wall("vi_fac", 0, L, hh, holes, fac[(i * 3 + (s > 0)) % 4], q, 0.02, 3.0 * i + s, 0.34, 0.30)
                P = lambda c, s_, mt, b=0.006: bx("vi_p", c, s_, mt, q, b)          # noqa: E731   x along the wall, y into it, z up
                for c, f in wins:
                    z = f * fl
                    ours = s < 0 and i == 1 and f == 1 and c < L / n
                    li = ours or rng.random() < 0.26
                    P((c, 0.34, z + 1.30), (1.02, 0.02, 2.12), self.lit if li else dark, 0)
                    for a, b_, g, d in ((0, 1.30, 0.05, 2.1), (-0.48, 1.30, 0.05, 2.1), (0.48, 1.30, 0.05, 2.1), (0, 1.62, 1.0, 0.05), (0, 0.80, 1.0, 0.05), (0, 2.33, 1.0, 0.05)):
                        P((c + a, 0.27, z + b_), (g, 0.05, d), m["hatch"], 0)
                    for t in (-1, 1):
                        op = rng.random() < 0.8
                        P((c + t * (0.77 if op else 0.255), -0.035 if op else 0.10, z + 1.30), (0.50, 0.035, 2.12), m["hatch"], 0.004)
                        for k in range(9):
                            P((c + t * (0.77 if op else 0.255), -0.056 if op else 0.079, z + 0.40 + 0.225 * k), (0.42, 0.014, 0.10), m["hatch"], 0)
                    P((c, -0.03, z + 0.225), (1.26, 0.14, 0.06), m["marb"])
                    if rng.random() < 0.55:                          # a balcony
                        P((c, -0.36, z + 0.16), (1.5, 0.76, 0.09), m["lava"])
                        for t in np.linspace(-0.72, 0.72, 13):
                            P((c + t, -0.72, z + 0.66), (0.014, 0.014, 0.94), m["iron_"], 0)
                        for t in (-0.72, 0.72):
                            for u in (0.2, 0.4, 0.6):
                                P((c + t, -u + 0.05, z + 0.66), (0.014, 0.014, 0.94), m["iron_"], 0)
                            P((c + t, -0.36, z + 1.13), (0.03, 0.74, 0.03), m["iron_"], 0)
                        P((c, -0.72, z + 1.13), (1.47, 0.03, 0.03), m["iron_"], 0)
                        for t in (-0.45, 0.1, 0.5):
                            if rng.random() < 0.7:
                                lathe("vi_pot", [(0.0, 0.0), (0.085, 0.0), (0.12, 0.20), (0.13, 0.20), (0.0, 0.17)], m["potc"], q, (c + t, -0.55, z + 0.205), n=18)
                                o = bpy.data.objects.new("vi_pl", self._plant(m, rng))
                                bpy.context.scene.collection.objects.link(o)
                                o.parent, o.location = q, (c + t, -0.55, z + 0.40)
                for c in dcs:                                        # doors at street level
                    P((c, 0.16, 1.22), (1.24, 0.06, 2.44), m["hatch"], 0)
                    for t in (-0.31, 0.31):
                        for zz in (0.62, 1.55):
                            P((c + t, 0.12, zz), (0.46, 0.04, 0.72), m["hatch"], 0.01)
                    P((c - 0.70, -0.02, 1.25), (0.16, 0.09, 2.5), m["lava"]), P((c + 0.70, -0.02, 1.25), (0.16, 0.09, 2.5), m["lava"]), P((c, -0.02, 2.55), (1.60, 0.11, 0.20), m["lava"])
                P((L / 2, -0.06, hh), (L, 0.30, 0.16), m["marb"])
                P((L - 0.10, -0.06, hh / 2), (0.09, 0.09, hh), m["iron_"], 0.02)
                y, i = y + L, i + 1
        # paving: big dark slabs, wet in the middle
        V.grid("vi_pave", 60, 220, lambda u, v: (-2.0 + 4.0 * u, -4 + 42 * v, 0.045 * (2 * u - 1) ** 2 - 0.02 + 0.006 * V.nz(u * 14, v * 130, 1.0)), m["pave"]).parent = r
        # the bay
        sea = Q.gloss(D.mat("n_bay", (0.110, 0.165, 0.200), 0.2, (0.085, 0.135, 0.170), 0.05, 0.2), 0.22, 0.4)
        V.grid("vi_sea", 2, 2, lambda u, v: (-2500 + 5000 * u, 42 + 4000 * v, -22 + 0 * u), sea).parent = r
        x = np.linspace(-3000, 3000, 500)
        ves = sum(h * np.exp(-np.abs((x - c) / w_) ** 1.6) for c, h, w_ in ((-160, 520, 210), (90, 440, 150), (500, 120, 420), (1100, 170, 500), (-1300, 130, 500)))
        mt = D.mat("n_ves", (0.105, 0.150, 0.190), 1.0)
        E.solid("vi_ves", [(a * 0.30, 2600, -30) for a in x] + [(a * 0.30, 2600, b * 0.36 - 12) for a, b in zip(x, ves)], [(i, i + 1, 501 + i, 500 + i) for i in range(499)], mt, r, False)
        # washing
        self.lines = []
        for y, z, k in ((3.2, 4.45, 0), (6.6, 6.7, 1), (9.4, 5.1, 2), (13.4, 7.7, 3), (17.5, 5.9, 4), (23.0, 8.4, 5)):
            self._washing(m, r, y, z, k, w)
        self.li = [BZ.lamp("vi_l", "POINT", (1.0, 0.74, 0.42), 0.0, 0.2) for _ in range(3)]
        for o, p in zip(self.li, ((-1.45, 5.2, 4.9), (1.45, 9.8, 5.3), (-1.4, 16.5, 5.0))):
            o.location = (VX + p[0], p[1], p[2])
        self.set(False)

    @staticmethod
    def _plant(m, rng):
        me = bpy.data.meshes.new("vi_plm")
        v, f = [], []
        for k in range(46):
            a, b, L = rng.uniform(0, 2 * PI), rng.uniform(0.15, 1.35), rng.uniform(0.12, 0.30)
            d, u = V3((C(a) * S(b), S(a) * S(b), C(b))), V3((-S(a), C(a), 0)) * 0.022
            i = len(v)
            v += [tuple(d * 0.02 - u * 0.3), tuple(d * 0.02 + u * 0.3), tuple(d * L * 0.6 + u), tuple(d * L + V3((0, 0, -0.03))), tuple(d * L * 0.6 - u)]
            f.append((i, i + 1, i + 2, i + 3, i + 4))
        me.from_pydata(v, [], f)
        me.materials.append(m["leafv"])
        return me

    def _washing(self, m, r, y, z, k, w):
        rng = random.Random(40 + k)
        sag = lambda x: z - 0.16 * (1 - (x / w) ** 2)               # noqa: E731
        for q in (-0.02, 0.10):
            D.tube("vi_line", [V3((x, y + q, sag(x) + (0.10 if q > 0 else 0))) for x in np.linspace(-w - 0.05, w + 0.05, 24)], 0.0045, m["iron_"], r)
        x = -w + 0.32
        kinds = (("sheet", "shirt", "sock", "sock", "sailor"), ("sheet", "towel", "sheet"), ("shirt", "dress", "towel", "sock", "sock"), ("sheet", "sheet"), ("towel", "shirt", "sheet"), ("sheet", "towel", "towel"))[k]
        for q in kinds:
            wd, ln = dict(sheet=(1.10, 1.25), towel=(0.55, 0.80), shirt=(0.62, 0.72), sock=(0.13, 0.32), sailor=(0.46, 0.44), dress=(0.56, 1.05))[q]
            mt = dict(sheet=m["linen_"], towel=m["blouse_"] if rng.random() < 0.5 else m["wool_"], shirt=m["shirt_"], sock=m["linen_"], sailor=m["sailor"], dress=m["blouse_"])[q]
            c = x + wd / 2

            def f(u, v, c=c, wd=wd, ln=ln, q=q, s=rng.uniform(0, 9)):
                a = 2 * u - 1
                ww = wd / 2 * (1 + (0.28 * v if q == "dress" else 0) - (0.22 * np.exp(-((v - 0.30) / 0.18) ** 2) if q == "dress" else 0))
                zz = z - 0.16 * (1 - ((c + a * ww) / w) ** 2) - ln * v - 0.02 * np.cos(a * PI * 1.0) * v
                return c + a * ww, y - 0.02 + (0.05 * np.sin(a * 5 + s) + 0.03 * np.sin(a * 11 + 2 * s)) * v + 0.02 * np.sin(v * 4 + s), zz
            V.grid("vi_w_" + q, 50, 36, f, mt).parent = r
            if q in ("shirt", "sailor", "dress"):                    # sleeves hang down
                for s in (-1, 1):
                    L = 0.52 if q == "shirt" else 0.32
                    D.tube("vi_ws", [V3((c + s * (wd / 2 - 0.05), y - 0.02, sag(c) - 0.05)), V3((c + s * (wd / 2 + 0.06), y - 0.03, sag(c) - 0.05 - L * 0.5)), V3((c + s * (wd / 2 + 0.045), y - 0.01, sag(c) - 0.05 - L))], 0.050 if q == "shirt" else 0.040, mt, r)
            for t in (-0.42, 0.42):
                bx("vi_peg", (c + t * wd, y - 0.02, sag(c + t * wd) + 0.005), (0.016, 0.030, 0.085), m["chair_"], r, 0.003)
            x += wd + (0.05 if q == "sock" else 0.16)

    def set(self, on=True, k=1.0):
        self.root.location = (VX, 0, 0 if on else -500)
        for o, e in zip(self.li, (70, 60, 60)):
            o.data.energy = e * k if on else 0


# ---------------------------------------------------------------- the shaft
class Pozzo:
    """Looking down the well: 0.9 x 0.9 m of tufa, footholds in two walls, water 9 m below. Top edge at z = 0. Everything at WX."""
    DEEP = 9.0

    def __init__(self, m):
        r = self.root = H.empty("pz")
        d, h = self.DEEP, 0.46
        for k, (x, y) in enumerate(((0, h), (h, 0), (0, -h), (-h, 0))):
            nx, nz = 46, 440
            u, v = np.meshgrid(np.linspace(-h - 0.03, h + 0.03, nx), np.linspace(0.35, -d - 0.4, nz))
            hole = np.zeros_like(u)
            if k in (1, 3):                                          # footholds, one above the other
                for q in range(28):
                    zc = -0.32 - 0.34 * q - (0.17 if k == 3 else 0)
                    hole += np.clip(1.25 - ((u - 0.02 * math.sin(q * 5)) / 0.085) ** 4 - ((v - zc) / 0.062) ** 4, 0, 1)
            b = 0.016 * V.nz(u.ravel() * 5 + 9 * k, v.ravel() * 5, 1.0, k).reshape(u.shape) + 0.007 * V.nz(u.ravel() * 19 + 9 * k, v.ravel() * 19, 1.0, k + 3).reshape(u.shape) + 0.075 * np.clip(hole, 0, 1)
            course = np.abs(((v / 0.42) % 1) - 0.5)
            b = b + 0.012 * np.clip((course - 0.47) / 0.02, 0, 1)
            P = np.stack([u, h + b, v] if k == 0 else [h + b, u, v] if k == 1 else [u, -h - b, v] if k == 2 else [-h - b, u, v], -1).reshape(-1, 3)
            F = np.array(Stanza._faces(nx, nz))
            E.solid("pz_w", P, (F if k in (1, 2) else F[:, ::-1]).tolist(), m["tufaw"], r, True)
        self.wm, self.wE, self.wW = waterlight("n_pwater")
        w = V.grid("pz_water", 20, 20, lambda u, v: (-0.6 + 1.2 * u, -0.6 + 1.2 * v, -d + 0 * u), self.wm)
        w.parent = r
        L = w.data.uv_layers.new(name="uv") if not w.data.uv_layers else w.data.uv_layers[0]
        for pl in w.data.polygons:
            for li, vi in zip(pl.loop_indices, pl.vertices):
                L.data[li].uv = (w.data.vertices[vi].co.x * 0.9, w.data.vertices[vi].co.y * 0.9)
        for s in (-0.05, 0.05):
            D.tube("pz_rope", [V3((-0.22 + s, 0.26 + 0.004 * S(z * 4), z)) for z in np.linspace(0.6, -d, 30)], 0.009, m["seat_"], r)
        self.li = [BZ.lamp("pz_l", "POINT", (0.20, 0.95, 0.80), 0.0, 0.25) for _ in range(3)]
        for o, z in zip(self.li, (-d + 0.7, -d + 2.4, -d + 4.6)):
            o.location = (WX, 0, z)
        self.set(False)

    def set(self, on=True, t=0.0, k=1.0):
        self.root.location = (WX, 0, 0 if on else -500)
        self.wE.default_value = 2.2 * k
        for w in self.wW:
            w.default_value = 0.35 * t
        for o, e in zip(self.li, (60, 34, 12)):
            o.data.energy = e * k if on else 0


# ---------------------------------------------------------------- me, and the landlady
class Braccio(VD.Arm):
    """My arm in a white nightshirt: a grown man's hand and a sleeve that reaches back to me. place(M, shoulder, hint, L)."""

    def __init__(self, name, m, s):
        real = X.myhand

        def mine(nm, mm, sd):
            return B.Hand(nm, mm["sky"], mm["nail"], s=sd, arm=0.13, size=0.98, long=1.02, thin=0.98, knob=0.03)
        X.myhand = mine
        try:
            super().__init__(name, dict(m, boyskin=m["olive"], nnail=m["nails"], pyj=m["shirt_"], pyja=m["shirt_"]), s)
        finally:
            X.myhand = real

    def place(self, M=None, sh=None, hint=(0.4, 0.3, -0.8), L=0.30):
        self.h.place(M) if M is not None else self.h.place()
        self.o.hide_render = self.o.hide_viewport = M is None
        if M is None:
            return
        wr, sh = M @ V3((0, 0, -0.060)), V3(sh)
        d = wr - sh
        q = V3(hint) - d * (V3(hint).dot(d) / d.length_squared)
        el = sh + d * 0.5 + q.normalized() * math.sqrt(max(0.0009, L * L - d.length_squared / 4))
        f = D.bez([sh, sh.lerp(el, 0.6), el, el.lerp(wr, 0.5), M @ V3((0, 0, -0.13)), wr], self.N_ - 1)
        a = 2 * PI * np.arange(self.K_ + 1) / self.K_
        side, P = None, []
        for j, p in enumerate(f):
            t = (f[min(j + 1, self.N_ - 1)] - f[max(j - 1, 0)]).normalized()
            side = (side - t * side.dot(t)).normalized() if side else (V3((0, 0, 1)) - t * t.z).normalized()
            b, u = t.cross(side), j / (self.N_ - 1)
            r = np.interp(u, (0, 0.5, 0.82, 0.93, 0.965, 1), (0.074, 0.062, 0.053, 0.045, 0.047, 0.045))
            r = r * (1 + 0.05 * (0.4 + math.exp(-((u - 0.5) / 0.14) ** 2)) * np.sin(u * 40 + 2.0 * np.cos(a)) * min(1, (1 - u) * 9))
            P.append(np.array(p)[None] + r[:, None] * (np.cos(a)[:, None] * np.array(side)[None] + np.sin(a)[:, None] * np.array(b)[None]))
        self.o.data.vertices.foreach_set("co", np.concatenate(P).astype(np.float32).ravel())
        self.o.data.update()


class Donna(RU.Lady):
    """The landlady: grey hair pinned up, a dark dress, a ring of keys at her waist."""

    def __init__(self, m):
        super().__init__("do", dict(m, sky=m["oldsk"], skold=m["oldsk"], brown=m["hairg"], white=m["hairg"], sea_=m["skirt_"]), True, "sea_")
        self.rib.none()
        X.collar(self, m["skirt_"], "do", -0.178, False)
        rs = []                                                 # a knitted shawl, open in front
        for j in range(44):
            u = j / 43
            row = []
            for i in range(161):
                q = -1 + 2 * i / 160
                a_ = PI / 2 + q * (PI * 0.95)
                fr = 0.5 + 0.5 * C(a_ + PI / 2)
                z = 1.352 - 0.030 * fr - (0.340 + 0.18 * (1 - fr) - 0.03 * fr) * u
                w, d, yc, _ = D.interp(RU.Lady.TAB, z)
                sd = abs(C(a_)) ** 2
                k = 0.013 + 0.020 * u + 0.008 * S(8 * q * PI + 1.6 * S(5 * u)) * u
                row.append((C(a_) * (w + k + 0.058 * sd * min(1, u * 3.0)), yc + S(a_) * (d + k + 0.005), z))
            rs.append(row)
        self.shawl = D.loft("do_shawl", rs, m["shawl_"], self.g.root, cap=False, closed=False)
        self.shawl.modifiers.new("t", "SOLIDIFY").thickness = 0.007


def chiave(m, name="n_key"):
    """An old iron key, 11 cm: the bow at the origin, the bit towards -Z."""
    e = H.empty(name)
    D.tube(name + "_a", [V3((C(a) * 0.0145, 0, 0.004 + S(a) * 0.017)) for a in np.linspace(0, 2 * PI, 40)], 0.0030, m["silver"], e)
    D.tube(name + "_a", [V3((0, 0, -0.012)), V3((0, 0, -0.095))], 0.0036, m["silver"], e)
    lathe(name + "_a", [(0.0036, -0.004), (0.0058, -0.002), (0.0058, 0.002), (0.0036, 0.004)], m["silver"], e, (0, 0, -0.016), n=20)
    for z, w in ((-0.090, 0.022), (-0.078, 0.017)):
        bx(name + "_b", (w / 2, 0, z), (w, 0.0040, 0.0075), m["silver"], e, 0.0008)
    return e


def ciotola(m, name="n_cio"):
    """The dog's bowl, full. Origin in the middle of its foot."""
    e = H.empty(name)
    lathe(name + "_b", [(0.0, 0.010), (0.062, 0.010), (0.078, 0.046), (0.086, 0.048), (0.089, 0.044), (0.080, 0.0), (0.0, 0.0)], m["white_"], e, n=56, cap=False)
    rng, it = random.Random(8), []
    for k in range(230):
        a, r = rng.uniform(0, 2 * PI), 0.074 * math.sqrt(rng.random())
        it.append((C(a) * r, S(a) * r, 0.034 + 0.022 * (1 - (r / 0.078) ** 2) + rng.uniform(-0.003, 0.004), rng.uniform(0.0062, 0.0088), rng.uniform(0, 6), rng.uniform(-0.8, 0.8)))
    q = D.merged(name + "_k", D.rock_mesh(rng, m["kib"], 0.62), it)
    q.parent = e
    return e


class Orme:
    """The wet marks of small shoes. set(list of (x, y, turn, age 0..1))"""

    def __init__(self, m, n=12):
        mt = ME._wet("n_orma", (0.05, 0.08, 0.08), 0.42)
        self.o = []
        for k in range(n):
            P = []
            for i in range(40):
                a = 2 * PI * i / 40
                P.append((C(a) * 0.030 * (1 + 0.10 * S(3 * a + k)) * (1 - 0.18 * math.exp(-((S(a) - 0.1) / 0.3) ** 2)), S(a) * 0.072 * (1 + 0.04 * S(5 * a + k)), 0.0016))
            self.o.append(E.solid(f"n_orma{k}", [(0, 0, 0.0016)] + P, [(0, 1 + i, 1 + (i + 1) % 40) for i in range(40)], mt, None, False))
        self.set()

    def set(self, spots=()):
        for o, p in zip(self.o, list(spots) + [None] * 99):
            o.hide_render = o.hide_viewport = p is None
            if p:
                o.matrix_world = tr((p[0], p[1], 0)) @ rot(p[2], 4, "Z")

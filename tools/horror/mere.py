"""EP48, the lawn that is a pond: a brick house in the north of England, a garden wall, and behind it a perfect green that nobody mows.
World: the back wall of the house is the plane y = 0 and the garden lies at y < 0; a flagged path runs from the step to a low stone wall at y = WY, the green begins behind it.
The other places stand far off in x: the bedroom (BX), the road (RX), the tower block (TWX) and the bathroom (TX)."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import bengal as B
import birch as BI
import breizh as BZ
import detail as D
import eier as X
import eire as E
import gloam as Z
import hag as H
import hameln as HA
import ruban as RU
import station as Q
import timber as TI
import umi as U
import village as V
import wheat as W
from barbe import fam, show

PI, S, C, V3 = math.pi, math.sin, math.cos, Vector
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, 0, -90))
WY, WH = -6.6, 0.78                                             # the garden wall: where, how high
PZ, PC, PA, PB = -0.10, (0.0, -12.4), 6.6, 5.1                  # the pond: surface, middle, half axes
FZ = 0.16                                                       # floor of the house
BX, RX, TWX, TX = 40.0, 80.0, 140.0, 200.0
R0 = 0.112                                                      # the ball
GAP = 0.62                                                      # half the opening in the wall
SPOT, SR = (0.15, -8.95), 1.70                                   # where the green is made of real leaves: middle, radius
TUB, TZ = (0.72, 0.285), 0.500                                  # the bath tub: half sizes inside, height of the green


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def bx(name, c, s, m, par=None, bevel=0.004, r=(0, 0, 0)):
    o = V.box(name, c, s, m, bevel, r)
    o.parent = par
    return o


def lathe(name, prof, m, par=None, at=(0, 0, 0), n=40, cap=True):
    return D.loft(name, [[(at[0] + C(a) * q, at[1] + S(a) * q, at[2] + z) for a in [2 * PI * i / n for i in range(n)]] for q, z in prof], m, par, cap=cap)


def _lawn(name):
    """The green from a few steps away: thousands of tiny leaves, packed edge to edge."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.70, 0.08
    tc, vo, rp, big, mx, hs, bp = N("TexCoord"), N("TexVoronoi"), N("ValToRGB"), N("TexNoise"), N("MixRGB"), N("ValToRGB"), N("Bump")
    vo.inputs["Scale"].default_value, big.inputs["Scale"].default_value, big.inputs["Detail"].default_value = 62.0, 0.55, 4
    ln(tc.outputs["Object"], vo.inputs["Vector"]), ln(tc.outputs["Object"], big.inputs["Vector"])
    e = rp.color_ramp.elements                                  # leaf, rim, the dark between
    e[0].position, e[0].color, e[1].position, e[1].color = 0.40, (1, 1, 1, 1), 0.78, (0.30, 0.34, 0.24, 1)
    g = hs.color_ramp.elements
    g[0].position, g[0].color, g[1].position, g[1].color = 0.36, (0.105, 0.265, 0.036, 1), 0.66, (0.165, 0.350, 0.052, 1)
    ln(vo.outputs["Distance"], rp.inputs[0]), ln(big.outputs["Fac"], hs.inputs[0])
    mx.blend_type, mx.inputs["Fac"].default_value = "MULTIPLY", 1.0
    ln(hs.outputs[0], mx.inputs["Color1"]), ln(rp.outputs[0], mx.inputs["Color2"]), ln(mx.outputs[0], p.inputs["Base Color"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value, bp.invert = 0.5, 0.004, True
    ln(vo.outputs["Distance"], bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    no, ns, last = N("TexNoise"), N("Math"), None               # up to four holes in it: see holes()
    no.inputs["Scale"].default_value, ns.operation, ns.inputs[1].default_value = 34.0, "MULTIPLY", 0.030
    ln(tc.outputs["Object"], no.inputs["Vector"]), ln(no.outputs["Fac"], ns.inputs[0])
    HOLE.clear()
    for _ in range(4):
        sb, sc_, le, ad, gt = N("VectorMath"), N("VectorMath"), N("VectorMath"), N("Math"), N("Math")
        sb.operation, sc_.operation, le.operation, ad.operation, gt.operation = "SUBTRACT", "MULTIPLY", "LENGTH", "ADD", "GREATER_THAN"
        ln(tc.outputs["Object"], sb.inputs[0]), ln(sb.outputs[0], sc_.inputs[0]), ln(sc_.outputs[0], le.inputs[0]), ln(le.outputs["Value"], ad.inputs[0]), ln(ns.outputs[0], ad.inputs[1]), ln(ad.outputs[0], gt.inputs[0])
        sb.inputs[1].default_value, sc_.inputs[1].default_value, gt.inputs[1].default_value = (0, 0, -9), (1, 1, 0), 0.0
        HOLE.append((sb.inputs[1], sc_.inputs[1], gt.inputs[1]))
        if last:
            mu = N("Math")
            mu.operation = "MULTIPLY"
            ln(last, mu.inputs[0]), ln(gt.outputs[0], mu.inputs[1])
            last = mu.outputs[0]
        else:
            last = gt.outputs[0]
    ln(last, p.inputs["Alpha"])
    return m


HOLE = []


def holes(spots=()):
    """The same holes as in the leaves, in the green below them. spots: (x, y, r[, how much wider than long])."""
    for k, (c, s, r) in enumerate(HOLE):
        if k < len(spots) and spots[k][2] > 0.02:
            x, y, q, w = (*spots[k], 1.0)[:4]
            c.default_value, s.default_value, r.default_value = (x, y, 0), (1 / w, 1, 0), q + 0.012
        else:
            r.default_value = -1.0


def _tilewall(name, a, b, size):
    """White tiles in straight rows, hardly two of them the same white."""
    m = D.mat(name, a, 0.16)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, sx, ad, cb, br, bp = N("TexCoord"), N("SeparateXYZ"), N("Math"), N("CombineXYZ"), N("TexBrick"), N("Bump")
    ln(tc.outputs["Object"], sx.inputs[0]), ln(sx.outputs["X"], ad.inputs[0]), ln(sx.outputs["Y"], ad.inputs[1]), ln(ad.outputs[0], cb.inputs["X"]), ln(sx.outputs["Z"], cb.inputs["Y"]), ln(cb.outputs[0], br.inputs["Vector"])
    br.offset = 0.0
    for k, v in (("Scale", 1.0), ("Brick Width", size), ("Row Height", size), ("Mortar Size", 0.0028), ("Mortar Smooth", 0.2), ("Bias", 0.0)):
        br.inputs[k].default_value = v
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (*a, 1), (*b, 1), (0.20, 0.21, 0.20, 1)
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value, bp.invert = 0.5, 0.002, True
    for q in list(p.inputs["Base Color"].links):
        nt.links.remove(q)
    ln(br.outputs["Color"], p.inputs["Base Color"]), ln(br.outputs["Fac"], bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    return m


def _water(name, col=(0.006, 0.011, 0.007)):
    m = D.mat(name, col, 0.03, tuple(c * 0.6 for c in col), 2)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.6
    return m


def _wet(name, col, a):
    """Water on stone or boards: what lies under it gets darker, and it shines."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Alpha"].default_value = (*col, 1), 0.12, a
    return m


def mats():
    m = HA.mats()
    q = Q.mats()
    for k in ("kid", "hood", "jean", "snk", "sole", "cut", "knit", "dress", "skin", "old", "nail", "shoe", "hair", "string", "black", "red"):
        m.setdefault(k, q[k])
        m["q_" + k] = q[k]
    M = D.mat
    m.update(TI.mats()) if "wool1" not in m else None
    m.update(
        brick=BZ.blocks("g_brick", (0.255, 0.092, 0.058), (0.150, 0.062, 0.045), (0.200, 0.178, 0.150), 0.235, 0.078, 0.6), garden=BZ.blocks("g_gard", (0.235, 0.225, 0.200), (0.150, 0.144, 0.128), (0.030, 0.030, 0.024), 0.40, 0.17, 0.9),
        flagst=BZ.blocks("g_flag", (0.300, 0.290, 0.262), (0.215, 0.208, 0.188), (0.070, 0.080, 0.050), 0.62, 0.52, 0.5, flat=True), slab=M("g_slab", (0.330, 0.315, 0.280), 0.9, (0.230, 0.222, 0.198), 7, 0.5),
        gdoor=U._wood("g_door", (0.080, 0.165, 0.150), (0.052, 0.112, 0.104), "z", 3.4, 0.4), white=M("g_white", (0.660, 0.640, 0.580), 0.6, (0.540, 0.520, 0.460), 6, 0.1), plast=M("g_plast", (0.480, 0.450, 0.370), 0.95, (0.410, 0.380, 0.305), 3, 0.15),
        crownb=M("g_crownb", (0.075, 0.110, 0.050), 1.0, (0.026, 0.044, 0.020), 5.0, 1.0), slate=BZ.blocks("g_slate", (0.095, 0.098, 0.105), (0.058, 0.060, 0.066), (0.020, 0.021, 0.023), 0.26, 0.17, 0.6), dim=M("g_dim", (0.030, 0.032, 0.034), 1.0), curt=M("g_curt", (0.420, 0.400, 0.340), 0.95, (0.340, 0.320, 0.270), 40, 0.3),
        tilek=Q.tiles("g_tilek", (0.480, 0.455, 0.390), (0.075, 0.080, 0.078), 0.30) if hasattr(Q, "tiles") else M("g_tilek", (0.4, 0.4, 0.36), 0.4), turf=M("g_turf", (0.088, 0.112, 0.046), 1.0, (0.058, 0.066, 0.034), 2.2, 0.6),
        blade2=M("g_blade", (0.150, 0.170, 0.075), 0.9, (0.095, 0.110, 0.046), 7), lawn=_lawn("g_lawn"), water=_water("g_water"), wall_=M("g_paper", (0.250, 0.300, 0.300), 0.95, (0.215, 0.262, 0.264), 5, 0.1),
        weed0=M("g_weed0", (0.150, 0.350, 0.050), 0.42, (0.115, 0.285, 0.040), 300), weed1=M("g_weed1", (0.210, 0.430, 0.070), 0.42, (0.165, 0.355, 0.054), 300), weed2=M("g_weed2", (0.095, 0.245, 0.040), 0.45, (0.070, 0.190, 0.032), 300),
        ball=M("g_ball", (0.640, 0.024, 0.018), 0.34, (0.540, 0.018, 0.014), 9, 0.05), ballw=M("g_ballw", (0.700, 0.660, 0.580), 0.40, (0.580, 0.540, 0.460), 9, 0.05), wetm=_wet("g_wet", (0.030, 0.036, 0.022), 0.42),
        tweed=TI.plaid("g_tweed", (0.200, 0.170, 0.125), (0.120, 0.112, 0.092), 0.050), cord=M("g_cord", (0.120, 0.090, 0.062), 0.95, (0.082, 0.060, 0.042), 90, 0.3), capm=M("g_capm", (0.150, 0.132, 0.105), 0.95, (0.095, 0.084, 0.068), 160, 0.4), whiteb=M("g_whiteb", (0.560, 0.545, 0.510), 0.6, (0.440, 0.425, 0.390), 60),
        hood2=M("g_hood", (0.150, 0.215, 0.290), 0.95, (0.115, 0.170, 0.235), 200, 0.15), jenny=M("g_jenny", (0.105, 0.190, 0.080), 0.30, (0.046, 0.092, 0.046), 26, 0.5), jnail=M("g_jnail", (0.085, 0.100, 0.045), 0.22, (0.035, 0.045, 0.022), 30), gum=M("g_gum", (0.012, 0.018, 0.012), 0.25), tooth=M("g_tooth", (0.310, 0.370, 0.130), 0.25, (0.105, 0.175, 0.048), 40, 0.3),
        jhair=M("g_jhair", (0.035, 0.060, 0.022), 0.30, (0.018, 0.032, 0.013), 30), sheet_=M("g_sheet", (0.560, 0.560, 0.530), 0.95, (0.480, 0.480, 0.455), 30, 0.2), quilt=M("g_quilt", (0.185, 0.225, 0.300), 0.95, (0.140, 0.175, 0.240), 22, 0.35), boards=U._wood("g_boards", (0.190, 0.135, 0.085), (0.105, 0.072, 0.046), "y", 3.0, 0.4), bedw=U._wood("g_bedw", (0.230, 0.150, 0.088), (0.130, 0.082, 0.048), "x", 3.4, 0.3), bedv=U._wood("g_bedv", (0.230, 0.150, 0.088), (0.130, 0.082, 0.048), "z", 3.4, 0.3), rug=M("g_rug", (0.280, 0.250, 0.200), 1.0, (0.200, 0.180, 0.145), 60, 0.9),
        asph=M("g_asph", (0.045, 0.047, 0.050), 0.55, (0.026, 0.027, 0.030), 9, 0.4), kerb=M("g_kerb", (0.210, 0.205, 0.190), 0.9, (0.150, 0.146, 0.135), 6, 0.4), conc=M("g_conc", (0.330, 0.330, 0.318), 0.9, (0.255, 0.255, 0.246), 0.9, 0.15), conc2=M("g_conc2", (0.215, 0.225, 0.228), 0.9, (0.170, 0.178, 0.180), 1.2, 0.15), winb=M("g_winb", (0.040, 0.052, 0.060), 0.10, (0.070, 0.085, 0.095), 0.7),
        tileb=_tilewall("g_tileb", (0.620, 0.650, 0.625), (0.560, 0.600, 0.580), 0.150), enam=M("g_enam", (0.720, 0.710, 0.670), 0.12, (0.660, 0.650, 0.610), 3), chrome=BI._metal(M("g_chrome", (0.560, 0.570, 0.570), 0.14), 1.0), lino=M("g_lino", (0.300, 0.305, 0.290), 0.45, (0.240, 0.246, 0.235), 3, 0.05), pj=M("g_pj", (0.520, 0.480, 0.360), 0.95, (0.450, 0.410, 0.300), 60, 0.2),
        onebrick=M("g_oneb", (0.300, 0.105, 0.062), 0.9, (0.180, 0.070, 0.046), 24, 0.6), grey=M("g_grey", (0.170, 0.170, 0.165), 0.95, (0.125, 0.126, 0.124), 200, 0.2), leafb=M("g_leafb", (0.360, 0.175, 0.045), 0.6, (0.230, 0.095, 0.026), 60, 0.2),
        moon_=V.emit("g_moonw", (0.42, 0.56, 0.72), 1.2)[0],
    )
    m["pane"], m["paneh2"] = Q.pane("g_pane")
    m["winl"], m["winlh"] = V.emit("g_winl", (1.0, 0.78, 0.46), 1.2)
    m["wing"], m["wingh"] = V.emit("g_wing", (0.42, 1.0, 0.40), 1.6)
    m["skyw"], m["skywh"] = V.emit("g_skyw", (0.62, 0.72, 0.78), 1.0)
    m["eyeg"] = M("g_eyeg", (0.330, 0.400, 0.070), 0.05, (0.180, 0.260, 0.040), 420)
    p = m["eyeg"].node_tree.nodes["Principled BSDF"].inputs
    p["Emission Color"].default_value, m["eyegh"] = (0.55, 0.72, 0.16, 1), p["Emission Strength"]
    m["eyegh"].default_value = 0.30
    m["drop"] = M("g_drop", (0.300, 0.360, 0.310), 0.05, (0.180, 0.240, 0.190), 60)
    m["clear"], m["clearh"] = Q.pane("g_clear", 0.05)
    m["deep"] = M("g_deep", (0.002, 0.004, 0.003), 1.0)
    return m


# ---------------------------------------------------------------- the green itself
def tree(m):
    """A round tree of an English lane: lumps of leaves on a stem."""
    V_, F_ = [], []
    for cx, cy, cz, q in ((0, 0, 1.5, 1.0), (0.6, 0.2, 1.2, 0.7), (-0.6, -0.1, 1.25, 0.75), (0.1, -0.5, 1.9, 0.7), (-0.1, 0.4, 2.1, 0.6), (0.4, 0.3, 1.9, 0.6), (-0.4, -0.3, 1.8, 0.6)):
        b, n, k = len(V_), 40, 26
        for j in range(k):
            for i in range(n):
                a, e = 2 * PI * i / n, -PI / 2 + PI * j / (k - 1)
                d = V3((C(a) * C(e), S(a) * C(e), S(e)))
                p = V3((cx, cy, cz)) + d * q
                w = 1 + 0.16 * noise.noise(p * 2.6) + 0.13 * noise.noise(p * 6.0) + 0.09 * noise.noise(p * 13.0)
                V_.append(tuple(V3((cx, cy, cz)) + d * q * w * (1, 1, 0.95)[0]))
        F_ += [(b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i) for j in range(k - 1) for i in range(n)]
    b = len(V_)
    V_ += [(C(2 * PI * i / 8) * 0.10, S(2 * PI * i / 8) * 0.10, z) for z in (-0.6, 1.0) for i in range(8)]
    F_ += [(b + i, b + (i + 1) % 8, b + 8 + (i + 1) % 8, b + 8 + i) for i in range(8)]
    me = bpy.data.meshes.new("g_tree")
    me.from_pydata(V_, [], F_)
    me.materials.append(m["crownb"])
    me.polygons.foreach_set("use_smooth", np.ones(len(F_), bool))
    return me


class Weed:
    """Duckweed that moves aside. spots: (n, 2) places; set(holes=[(x, y, r)…], wave=fn(d x n)) pushes it away as water would."""

    def __init__(self, name, P, z, r, m, seed=1, clip=None, tilt=0.12):
        g = np.random.default_rng(seed)
        self.P, self.z, self.clip, n = np.asarray(P, np.float64), z, clip, len(P)
        k = 7
        a = np.arange(k) * 2 * PI / k + g.uniform(0, 6.28, n)[:, None]
        q = r * g.uniform(0.72, 1.22, n)[:, None] * (1 + 0.10 * np.cos(2 * a + g.uniform(0, 6.28, n)[:, None]))
        x, y = q * np.cos(a), q * np.sin(a) * g.uniform(0.80, 1.0, n)[:, None]
        tx, ty = g.normal(0, tilt, n)[:, None], g.normal(0, tilt, n)[:, None]
        self.L = np.stack([x, y, x * tx + y * ty + g.uniform(0, 0.0016, n)[:, None] + r * 0.10], -1)
        V_ = np.concatenate([self.P, np.full((n, 1), z)], 1)[:, None] + self.L
        me = bpy.data.meshes.new(name)
        me.from_pydata(V_.reshape(-1, 3).tolist(), [], np.arange(n * k).reshape(n, k).tolist())
        for c in ("weed0", "weed1", "weed2"):
            me.materials.append(m[c])
        me.polygons.foreach_set("material_index", g.choice(3, n, p=(0.45, 0.35, 0.20)).astype(np.int32))
        self.me, self.o = me, bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(self.o)

    def set(self, holes=(), wave=None):
        P = self.P.copy()
        for x, y, r, *w in holes:
            if r <= 0:
                continue
            f = np.array((w[0] if w else 1.0, 1.0))
            d = (P - (x, y)) / f
            q = np.maximum(np.sqrt((d ** 2).sum(1)), 1e-5)
            P = np.array((x, y)) + d * f * (np.sqrt(q * q + r * r) / q)[:, None]
        if self.clip:
            P = self.clip(P)
        z = np.full(len(P), self.z)
        if wave:
            z = z + wave(P)
        co = np.concatenate([P, z[:, None]], 1)[:, None] + self.L
        self.me.vertices.foreach_set("co", co.astype(np.float32).ravel())
        self.me.update()


def disc(cx, cy, R, n, seed, hole=0.0):
    g = np.random.default_rng(seed)
    a, q = g.uniform(0, 2 * PI, n), np.sqrt(g.uniform(hole ** 2, R ** 2, n))
    return np.stack([cx + q * np.cos(a), cy + q * np.sin(a)], 1)


class Ball:
    """An old rubber ball: red, one white stripe. wet: with the green still on it."""

    def __init__(self, m, seed=3):
        e = self.root = H.empty("ball")
        rows = [[(C(a) * S(p) * R0, S(a) * S(p) * R0, -C(p) * R0) for a in [2 * PI * i / 64 for i in range(64)]] for p in np.linspace(0.004, PI - 0.004, 49)]
        self.o = D.loft("ball_s", rows, m["ball"], e)
        self.o.data.materials.append(m["ballw"])
        for f in self.o.data.polygons:
            if len(f.vertices) == 4 and abs(f.center.z) < 0.0165:
                f.material_index = 1
        lathe("ball_v", [(0.006, R0 - 0.0006), (0.006, R0 + 0.0006), (0.002, R0 + 0.0002)], m["ballw"], e, n=16)
        g = np.random.default_rng(seed)
        V_, F_, I_ = [], [], []
        for _ in range(170):
            d = g.normal(size=3)
            d[2] = d[2] * 0.7 - 0.5
            d /= np.linalg.norm(d)
            a = np.cross(d, (0.3, 0.5, 0.81))
            a /= np.linalg.norm(a)
            b, q, k = np.cross(d, a), g.uniform(0.0035, 0.0060), len(V_)
            V_ += [tuple(d * (R0 + 0.0009) + (a * C(f) + b * S(f)) * q) for f in [2 * PI * i / 7 for i in range(7)]]
            F_.append(tuple(range(k, k + 7))), I_.append(int(g.integers(3)))
        self.bits = E.solid("ball_bits", V_, F_, m["weed0"], e, False)
        for c in ("weed1", "weed2"):
            self.bits.data.materials.append(m[c])
        self.bits.data.polygons.foreach_set("material_index", np.array(I_, np.int32))
        self.pr = [q.node_tree.nodes["Principled BSDF"].inputs["Roughness"] for q in (m["ball"], m["ballw"])]
        self.set()

    def set(self, M=None, wet=False):
        self.root.matrix_world = M if M is not None else FAR
        show([self.o, *[c for c in self.root.children if c.name.startswith("ball_v")]], M is not None)
        self.bits.hide_render = not (wet and M is not None)


def trail(name, pts, w, m, seed=1, z=0.0):
    """Where the ball has rolled, wet: a dark line of water on the ground, broken here and there, with a few leaves left in it. pts: (x, y) or (x, y, z)."""
    r, e = random.Random(seed), H.empty(name)
    P = [V3((*p, z)) if len(p) == 2 else V3(p) for p in pts]
    L, F_ = [], []
    for a, b in zip(P, P[1:]):
        n = max(2, int((b - a).length / 0.035))
        L += [a.lerp(b, i / n) for i in range(n)]
    V_ = []
    for i, p in enumerate(L):
        if noise.noise((p.x * 1.7 + seed, p.y * 1.7, p.z)) > 0.30:
            continue
        q = w * (0.75 + 0.5 * noise.noise((p.x * 5, p.y * 5, seed)))
        k, c = len(V_), p + V3((r.uniform(-0.012, 0.012), r.uniform(-0.012, 0.012), 0.0012 + 0.0002 * (i % 5)))
        V_ += [tuple(c + V3((C(f) * q * (1 + 0.18 * S(3 * f + i)), S(f) * q * (1 + 0.18 * C(2 * f + i)), 0))) for f in [2 * PI * j / 12 for j in range(12)]]
        F_.append(tuple(range(k, k + 12)))
    E.solid(name + "_w", V_, F_, m["wetm"], e, True)
    V_, F_, I_ = [], [], []
    for p in L:
        for _ in range(3 if r.random() < 0.55 else 0):
            q, k, c = r.uniform(0.0035, 0.0062), len(V_), p + V3((r.gauss(0, w * 0.9), r.gauss(0, w * 0.9), 0.0032))
            V_ += [tuple(c + V3((C(f) * q, S(f) * q, 0.0004 * C(f)))) for f in [2 * PI * j / 7 for j in range(7)]]
            F_.append(tuple(range(k, k + 7))), I_.append(r.randrange(3))
    o = E.solid(name + "_l", V_, F_, m["weed0"], e, False)
    for c in ("weed1", "weed2"):
        o.data.materials.append(m[c])
    o.data.polygons.foreach_set("material_index", np.array(I_, np.int32))
    return e


# ---------------------------------------------------------------- garden and house
class Garden:
    def __init__(self, m, rng, sc):
        e = self.root = H.empty("g_garden")
        self.m = m
        # the back of the house
        E.wall("g_wall", -4.6, 4.6, 5.4, [(-0.46, 0.46, 0.0, FZ + 2.02), (1.25, 2.45, 1.05, 2.15), (-2.6, -1.6, 3.2, 4.3), (1.35, 2.35, 3.2, 4.3)], m["brick"], e, 0.0, 3, 0.09, 0.11)
        for x0, x1, z0, z1 in ((1.25, 2.45, 1.05, 2.15), (-2.6, -1.6, 3.2, 4.3), (1.35, 2.35, 3.2, 4.3)):
            bx("g_sill", ((x0 + x1) / 2, -0.03, z0 - 0.04), (x1 - x0 + 0.24, 0.20, 0.08), m["slab"], e, 0.008)
            bx("g_lint", ((x0 + x1) / 2, 0.02, z1 + 0.10), (x1 - x0 + 0.30, 0.12, 0.20), m["slab"], e, 0.008)
            for x in (x0 + 0.03, (x0 + x1) / 2, x1 - 0.03):
                bx("g_wf", (x, 0.09, (z0 + z1) / 2), (0.060, 0.05, z1 - z0), m["white"], e, 0.004)
            for z in (z0 + 0.03, z0 + (z1 - z0) * 0.62, z1 - 0.03):
                bx("g_wf", ((x0 + x1) / 2, 0.09, z), (x1 - x0, 0.045, 0.055), m["white"], e, 0.004)
            o = E.solid("g_glass", [(x0, 0.10, z0), (x1, 0.10, z0), (x1, 0.10, z1), (x0, 0.10, z1)], [(0, 1, 2, 3)], m["pane"], e, False)
            o.visible_shadow = False
        bx("g_lint", (0, 0.02, FZ + 2.13), (1.30, 0.13, 0.22), m["slab"], e, 0.010)
        for s in (-1, 1):
            bx("g_dj", (s * 0.435, 0.07, FZ + 1.01), (0.055, 0.10, 2.02), m["white"], e, 0.004)
        bx("g_dj", (0, 0.07, FZ + 1.995), (0.92, 0.10, 0.055), m["white"], e, 0.004)
        self.hinge = H.empty("g_hinge", e, (-0.405, 0.075, FZ))
        for k in range(6):
            bx("g_dl", (0.0675 + 0.135 * k, 0, 0.985), (0.133, 0.040, 1.96), m["gdoor"], self.hinge, 0.005)
        for z in (0.22, 1.00, 1.76):
            bx("g_db", (0.405, 0.030, z), (0.78, 0.024, 0.115), m["gdoor"], self.hinge, 0.004)
        for y in (-0.045, 0.075):
            lathe("g_knob", [(0.004, 0), (0.024, 0.004), (0.026, 0.016), (0.011, 0.028), (0.009, 0.045)], m["silver"], self.hinge).matrix_local = tr((0.75, y, 0.98)) @ rot(PI / 2 if y < 0 else -PI / 2, 4, "X") @ tr((0, 0, -0.03))
        bx("g_bolt", (0.70, 0.062, 1.40), (0.20, 0.016, 0.020), m["silver"], e, 0.004).location = (0.33, 0.137, FZ + 1.40)
        bx("g_boltk", (0.33, 0.137, FZ + 1.40), (0.035, 0.026, 0.060), m["silver"], e, 0.003), bx("g_boltk", (0.425, 0.137, FZ + 1.40), (0.030, 0.026, 0.060), m["silver"], e, 0.003)
        bx("g_step", (0, -0.24, FZ / 2 - 0.01), (1.16, 0.46, FZ - 0.02), m["slab"], e, 0.014)
        for x in (-2.1, 1.85):                                  # dark rooms upstairs, a curtain each side
            bx("g_up", (x, 0.75, 3.75), (1.5, 0.05, 1.5), m["dim"], e, 0.0)
            for s in (-1, 1):
                bx("g_up", (x + s * 0.72, 0.42, 3.75), (0.05, 0.62, 1.5), m["dim"], e, 0.0), bx("g_up", (x, 0.42, 3.75 + s * 0.72), (1.5, 0.62, 0.05), m["dim"], e, 0.0)
                V.grid("g_curt", 40, 4, lambda u, v, x=x, s=s: (x + s * (0.27 + 0.24 * u), 0.17 + 0.022 * np.sin(u * 24), 3.16 + 1.18 * v), m["curt"]).parent = e
        self.lamp = bx("g_uplit", (1.85, 0.70, 3.75), (1.4, 0.02, 1.4), m["winl"], e, 0.0)
        self.lamp.hide_render = True
        V.grid("g_roof", 3, 3, lambda u, v: (-4.8 + 9.6 * u, -0.32 + 3.3 * v, 5.34 + 2.3 * v), m["slate"]).parent = e
        bx("g_soff", (0, -0.14, 5.36), (9.5, 0.36, 0.10), m["white"], e, 0.004)
        D.tube("g_gutter", [V3((-4.8, -0.36, 5.38)), V3((0, -0.36, 5.37)), V3((4.8, -0.36, 5.36))], 0.055, m["iron"], e)
        D.tube("g_pipe", [V3((-3.7, -0.30, 5.36)), V3((-3.7, -0.10, 5.1)), V3((-3.7, -0.09, 0.0))], 0.040, m["iron"], e)
        # the kitchen behind that door
        k_ = self.kit = H.empty("g_kit", e)
        E.solid("g_kfl", [(-2.2, 0.02, FZ), (2.9, 0.02, FZ), (2.9, 3.6, FZ), (-2.2, 3.6, FZ)], [(0, 1, 2, 3)], m["tilek"], k_, False)
        E.wall("g_kwall", -2.2, 2.9, 2.75, [(-0.46, 0.46, 0.0, FZ + 2.02), (1.25, 2.45, 1.05, 2.15)], m["plast"], k_, 0.0, 5, 0.12, 0.02).location.y = 0.115
        for x in (-2.2, 2.9):
            bx("g_kside", (x, 1.92, 1.4), (0.05, 3.5, 2.8), m["plast"], k_)
        bx("g_kback", (0.3, 3.65, 1.4), (5.2, 0.05, 2.8), m["plast"], k_), bx("g_kceil", (0.3, 1.92, 2.72), (5.2, 3.5, 0.05), m["white"], k_)
        bx("g_kskirt", (-1.33, 0.150, FZ + 0.06), (1.72, 0.03, 0.12), m["white"], k_), bx("g_kskirt", (1.68, 0.150, FZ + 0.06), (2.42, 0.03, 0.12), m["white"], k_)
        for x in (1.05, 1.95):                                  # table legs, a chair: things to look past
            bx("g_ktl", (x, 1.25, FZ + 0.36), (0.055, 0.055, 0.72), m["bedv"], k_, 0.005)
        bx("g_ktt", (1.50, 1.60, FZ + 0.735), (1.10, 0.90, 0.030), m["bedw"], k_, 0.006)
        for x, y in ((-1.10, 0.75), (-0.76, 0.75), (-1.10, 1.09), (-0.76, 1.09)):
            bx("g_kcl", (x, y, FZ + 0.22 + 0.22 * (x < -1)), (0.035, 0.035, 0.44 + 0.44 * (x < -1)), m["bedv"], k_, 0.004)
        bx("g_kcs", (-0.93, 0.92, FZ + 0.455), (0.40, 0.40, 0.028), m["bedw"], k_, 0.008), bx("g_kcb", (-1.10, 0.92, FZ + 0.80), (0.022, 0.36, 0.13), m["bedw"], k_, 0.006)
        for x, h, mt in ((0.86, 0.30, "blueg"), (1.02, 0.24, "cord")):    # boots by the door
            lathe("g_boot", [(0.045, 0.0), (0.050, 0.02), (0.046, 0.10), (0.050, h), (0.044, h - 0.01)], m[mt], k_, (x, 0.26, FZ), 24)
            bx("g_bootf", (x, 0.35, FZ + 0.035), (0.085, 0.16, 0.070), m[mt], k_, 0.03)
        # ground, path, wall, bank
        V.grid("g_ground", 90, 90, lambda u, v: (-9 + 18 * u, WY + 0.02 + (-WY - 0.02) * v, 0.018 * V.nz(u * 18, v * 7, 1.3, 3) - 0.012), m["turf"]).parent = e
        E.solid("g_path", [(-0.52, WY - 0.52, 0.012), (0.52, WY - 0.52, 0.012), (0.52, -0.46, 0.012), (-0.52, -0.46, 0.012)], [(0, 1, 2, 3)], m["flagst"], e, False)
        t = D.tuft(rng, m["blade2"], 16, 0.115, 0.5)
        W.scatter("g_tufts", t, [(x, y, -0.005, rng.uniform(0.5, 1.25), rng.uniform(0, 6.28)) for x, y in [(rng.uniform(-5.5, 5.5), rng.uniform(WY + 0.25, -0.15)) for _ in range(4600)] if abs(x) > 0.56 + 0.10 * noise.noise((0, y * 2, 0)) and not (abs(x) < 0.66 and y > -0.6)]).parent = e
        items = []
        for row in range(5):
            x = -6.2 + rng.uniform(0, 0.2)
            while x < 6.2:
                w = rng.uniform(0.22, 0.52)
                if x < -GAP and x + w > -GAP - 0.10:
                    w = -GAP - x
                if -GAP - 0.001 <= x < GAP:
                    x = GAP
                    continue
                items.append((tr((x + w / 2, WY + rng.uniform(-0.025, 0.025), 0.07 + 0.138 * row)) @ rot(rng.uniform(-0.05, 0.05), 4, "Y") @ rot(rng.uniform(-0.08, 0.08), 4, "Z"), (w - 0.012, 0.34 - 0.02 * row + rng.uniform(-0.03, 0.03), 0.140 * rng.uniform(0.90, 1.04))))
                x += w
        x = -6.2
        while x < 6.2:
            w = rng.uniform(0.40, 0.75)
            if x < -GAP and x + w > -GAP - 0.15:
                w = -GAP - x
            if -GAP - 0.001 <= x < GAP:
                x = GAP
                continue
            items.append((tr((x + w / 2, WY, WH - 0.035)) @ rot(rng.uniform(-0.03, 0.03), 4, "Y"), (w - 0.015, 0.40, 0.085)))
            x += w
        BI.slabs("g_gwall", items, m["rock"], e, 0.012, 5)
        W.scatter("g_tufw", t, [(x, WY + rng.choice((0.22, -0.24)) + rng.uniform(-0.04, 0.04), -0.02, rng.uniform(0.8, 1.6), rng.uniform(0, 6.28)) for x in [rng.uniform(-6, 6) for _ in range(460)] if abs(x) > GAP + 0.08]).parent = e
        # behind it: the green
        n = 220
        ring = [(PC[0] + PA * math.copysign(abs(C(a)) ** 0.72, C(a)), PC[1] + PB * math.copysign(abs(S(a)) ** 0.72, S(a))) for a in [2 * PI * i / n for i in range(n)]]
        self.lawn = E.solid("g_lawnp", [(x, y, PZ) for x, y in ring], [tuple(range(n))], m["lawn"], e, False)
        E.solid("g_waterp", [(x, y, PZ - 0.006) for x, y in ring], [tuple(range(n))], m["water"], e, False)
        out = [(PC[0] + (x - PC[0]) * 1.0, PC[1] + (y - PC[1]) * 1.0) for x, y in ring]
        V_, F_ = [], []
        for x, y in out:
            dx, dy = x - PC[0], y - PC[1]
            q = math.hypot(dx, dy)
            for g, z in ((-0.05, PZ - 0.05), (0.02, PZ + 0.012), (0.16, PZ + 0.075), (0.7, -0.005), (5.5, 0.05), (24, 0.5)):
                V_.append((x + dx / q * g, min(y + dy / q * g, WY - 0.02), z if y + dy / q * g < WY - 0.02 else min(z, -0.012)))
        k = 6
        F_ = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)]
        E.solid("g_bank", V_, F_, m["turf"], e, True)
        sp = []
        for _ in range(5200):
            i, g = rng.randrange(n), rng.uniform(0.04, 1.0) ** 1.6 * 3.0
            dx, dy = ring[i][0] - PC[0], ring[i][1] - PC[1]
            q = math.hypot(dx, dy)
            x, y = ring[i][0] + dx / q * g + rng.uniform(-0.1, 0.1), ring[i][1] + dy / q * g
            if y < WY - 0.2 and not (abs(x) < 0.60 and y > WY - 0.60):
                sp.append((x, y, -0.03 + 0.02 * g, rng.uniform(0.8, 2.0), rng.uniform(0, 6.28)))
        W.scatter("g_tufb", t, sp).parent = e
        # a hedge, trees, a far roof; grey sky behind them
        tm = tree(m)
        W.scatter("g_trees", tm, [(rng.uniform(-22, 22), rng.uniform(-40, -21), -0.2, rng.uniform(1.3, 2.7), rng.uniform(0, 6.28)) for _ in range(46)] + [(s * rng.uniform(9.0, 16), rng.uniform(-20, -5), -0.2, rng.uniform(1.2, 2.2), rng.uniform(0, 6.28)) for s in (-1, 1) for _ in range(9)]).parent = e
        V.grid("g_hedge", 240, 26, lambda u, v: (-13 + 26 * u, -18.6 - 0.45 * np.cos(np.pi * v) * -1 + 0.22 * V.nz(u * 26, v * 3, 2.4, 3), 0.0 + 1.5 * np.sin(np.pi * np.clip(v, 0, 1)) ** 0.5 + 0.16 * V.nz(u * 26 + 9, v * 3, 3.0, 3)), m["leaf"]).parent = e

    def set(self, door=0.0):
        self.hinge.rotation_euler = (0, 0, 1.70 * door)


class Splash:
    """A brick goes in: a crown of black water and green. set(None) or set(seconds after it hit)."""

    def __init__(self, m, x, y, n=1500):
        g = np.random.default_rng(4)
        self.x, self.y = x, y
        a, up = g.uniform(0, 6.28, n), 1.0 + 3.6 * g.random(n) ** 1.6
        out = g.uniform(0.35, 1.0, n) * (1.9 - up * 0.36)
        self.v = np.stack([out * np.cos(a), out * np.sin(a), up], 1)
        self.d = g.uniform(0, 0.16, n)
        self.a = [E.Specks("g_drops", n, m["drop"], 0.0085, 3, 1.0), E.Specks("g_dropg", n // 2, m["weed1"], 0.0085, 5, 0.8)]

    def set(self, s=None):
        if s is None or s < 0 or s > 1.4:
            for q in self.a:
                q.set(None)
            return
        T = np.maximum(0, s - self.d)[:, None]
        P = np.array((self.x, self.y, PZ)) + self.v * T + np.array((0, 0, -4.9)) * T * T
        P[(P[:, 2] < PZ) | (T[:, 0] <= 0), 2] = -300
        self.a[0].set(P, 0.0), self.a[1].set(P[::2] * 1.0 + np.where(P[::2, 2:] > -200, 0.02, 0.0), 0.0)


# ---------------------------------------------------------------- people
class Sam:
    """My little brother, six: a blue hooded sweatshirt with the hood down, jeans, trainers. pull: a place his hood is being held at."""

    def __init__(self, m, name="sam", k=0.70):
        keep, Q.blacken = Q.blacken, (lambda *a, **q: None)
        mm = dict(m, **{q[2:]: m[q] for q in m if q.startswith("q_")})
        mm.update(hood=m["hood2"], kid=m["bskin"], nail=m["q_nail"])
        g = self.g = Q.Kid(mm, name, k, 1.0, True, 5)
        Q.blacken = keep
        for o in list(g.head.children_recursive):
            if o.type == "EMPTY" or not o.name.startswith("h_neck"):
                if o.type != "EMPTY":
                    bpy.data.objects.remove(o)
        g.look = lambda *a, **q: None
        self.neck = H.empty(name + "_n", g.head, g.hc + V3((0, 0.006, -0.022)))
        self.neck.scale = (1.40, 1.40, 1.36)
        self.h = HA.KidHead(name + "f", m, self.neck, "mid", "boy", "biris")
        self.big, self.k = 1.0, k
        self.hd = None
        self.m = mm
        n, j = 40, 16
        self.n, self.j = n, j
        self.hd = D.loft(name + "_hoodd", [[(0, 0, 0.001 * q + i * 1e-4) for i in range(n)] for q in range(j)], m["hood2"], g.root, cap=False)
        self.hd.modifiers.new("t", "SOLIDIFY").thickness = 0.008
        self.hide()

    def hide(self):
        self.g.hide()

    def stand(self, x, y, turn=0.0, z=0.0, nod=0.0, head=0.0, tilt=0.0, hands=(None, None), hint=(0.55, 0.45, -0.60), step=None, pull=None, lean=0.0, face=None):
        g = self.g
        g.head.scale = (1, 1, 1)
        A, g.A = g.A, g.A * self.k
        M = tr((x, y, z)) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(self.k, 4)
        g.pose(M, nod, head, tilt, hands, hint, step)
        g.A = A
        for q in (*g.hands,):
            q.root.matrix_world = q.root.matrix_world @ Matrix.Scale(self.k, 4)
        for a in g.arms:
            for e in a:
                e.matrix_world = e.matrix_world @ Matrix.Scale(self.k, 4)
        self.h.set(**(face or dict(lids=0.95, smile=0.25)))
        bpy.context.view_layer.update()
        zs = g.zs
        tip = g.root.matrix_world.inverted() @ V3(pull) if pull else V3((0, 0.150, zs - 0.120))
        rows = []
        for q in range(self.j):
            u = q / (self.j - 1)
            row = []
            for i in range(self.n):
                a = 2 * PI * i / self.n
                rim = V3((C(a) * 0.118, 0.012 + S(a) * 0.098, zs + 0.030 + 0.030 * S(a) - 0.045 * max(0, -S(a))))
                bag = V3((C(a) * 0.105, 0.060 + S(a) * 0.075 + 0.030 * u, zs + 0.005 - 0.050 * u + 0.030 * S(a)))
                end = tip + V3((C(a) * 0.020, 0.0, S(a) * 0.020)) if pull else tip + V3((C(a) * 0.060, S(a) * 0.022, 0.020 * C(2 * a)))
                b, c = min(1, u * 3), max(0, (u - 0.33) / 0.67)
                p = rim.lerp(bag, b * (0.4 if pull else 1.0)).lerp(end, c ** (0.75 if pull else 1.0))
                row.append(p + V3((0, 0, 0.006 * S(5 * a + 7 * u) * S(PI * u))))
            rows += row
        self.hd.data.vertices.foreach_set("co", np.array(rows, np.float32).ravel()[:len(self.hd.data.vertices) * 3])
        self.hd.data.update()
        return M


def ted(m):
    """The man next door: a flat cap, a tweed jacket, white whiskers."""
    return TI.Logger(dict(m, wool1=m["tweed"], pants=m["cord"], band=m["cord"]), "ted", 1.05, "wool1", "pants", "cap", "capm", "whiteb", 0.45, 13, 6000)


class Jenny:
    """What comes up at night: a forehead, weed for hair, two eyes with lids. Origin between the eyes, she looks towards -Y."""

    def __init__(self, m):
        e = self.root = H.empty("jen")
        rows = []
        for p in np.linspace(0.02, PI - 0.02, 40):
            z = C(p)
            w, d = 0.112 * S(p) ** 0.8 * (1 - 0.18 * max(0, -z)), 0.125 * S(p) ** 0.8
            rows.append([(C(a) * w * (1 + 0.04 * noise.noise((C(a) * 2, S(a) * 2, z * 3))), 0.060 + S(a) * d - 0.030 * math.exp(-((z + 0.55) / 0.3) ** 2) * max(0, -S(a)) ** 2, -0.020 + z * 0.165) for a in [2 * PI * i / 64 for i in range(64)]])
        # hollows for the eyes, cheekbones
        R = []
        for r in rows[::-1]:
            q = []
            for x, y, z in r:
                if y < 0.05:
                    for s in (-1, 1):
                        y += 0.022 * math.exp(-(((x - s * 0.040) / 0.022) ** 2 + (z / 0.018) ** 2)) - 0.012 * math.exp(-(((x - s * 0.052) / 0.020) ** 2 + ((z + 0.040) / 0.016) ** 2))
                    y -= 0.020 * math.exp(-((x / 0.012) ** 2 + ((z + 0.030) / 0.030) ** 2))
                q.append((x, y, z))
            R.append(q)
        self.head = D.loft("jen_h", R, m["jenny"], e)
        self.eyes, self.lid = [], []
        cap = lambda nm, r_, w: lathe(nm, [(r_ * S(p), r_ * C(p)) for p in np.linspace(0.01, w, 16)], m["jenny"], None, n=30, cap=False)    # noqa: E731
        for s in (-1, 1):
            q = H.empty("jen_e", e, (s * 0.040, -0.040, 0.0))
            lathe("jen_eb", [(0.0165 * S(p), -0.0165 * C(p)) for p in np.linspace(0.02, PI - 0.02, 24)], m["eyeg"], q, n=32)
            lathe("jen_ep", [(0.0046 * S(p), -0.0020 * C(p)) for p in np.linspace(0.05, PI - 0.05, 9)], m["gum"], q, n=24).matrix_local = tr((0, -0.0158, 0)) @ Matrix.Diagonal((2.0, 1, 0.62, 1)) @ rot(PI / 2, 4, "X")
            self.eyes.append(q)
            up, lo = cap("jen_l", 0.0186, math.radians(84)), cap("jen_l", 0.0183, math.radians(66))
            up.parent = lo.parent = e
            lo.matrix_local = tr((s * 0.040, -0.040, 0)) @ rot(PI, 4, "X")
            self.lid.append(up)
        r = random.Random(3)                                    # leaves that came up with her
        V_, F_ = [], []
        for _ in range(230):
            a, p = r.uniform(0, 6.28), r.uniform(0.02, 1.25) ** 0.9
            z, w, d = C(p), 0.112 * S(p) ** 0.8, 0.125 * S(p) ** 0.8
            c = V3((C(a) * w * 1.05, 0.060 + S(a) * d * 1.05, -0.016 + z * 0.172))
            if c.y < 0.0 and c.z < 0.045:
                continue
            n = V3((C(a) * S(p), S(a) * S(p), C(p))).normalized()
            u = n.cross(V3((0.2, 0.9, 0.3))).normalized()
            v, q, k = n.cross(u), r.uniform(0.0045, 0.0080), len(V_)
            V_ += [tuple(c + n * 0.004 + (u * C(f) + v * S(f)) * q) for f in [2 * PI * i / 7 for i in range(7)]]
            F_.append(tuple(range(k, k + 7)))
        E.solid("jen_w", V_, F_, m["weed0"], e, False)
        L, W_ = [], []
        g = np.random.default_rng(2)
        for _ in range(1500):
            a, el = g.uniform(-2.7, 2.7), g.uniform(0.35, 1.5)
            a = a if abs(a) > 0.55 else a + 0.9 * (1 if a > 0 else -1)
            p0 = np.array((S(a) * C(el) * 0.110, 0.060 - C(a) * C(el) * 0.122, -0.020 + S(el) * 0.168))
            ln, q, zw = g.uniform(0.08, 0.36), [], -0.034 + g.uniform(-0.002, 0.004)      # down to the water, then out over the green
            d = np.array((S(a), -C(a), 0.0))
            for k in range(16):
                u = k / 15
                f, h_ = min(1.0, u / 0.40), max(0.0, (u - 0.40) / 0.60)
                c = p0 + d * (0.012 * S(PI * f) + 0.016 * f)
                c[2] = p0[2] + (zw - p0[2]) * f ** 1.3
                q.append(tuple(c + d * ln * h_ + np.array((-d[1], d[0], 0)) * (0.050 * S(4.5 * h_ + a * 5) * h_)))
            L.append(q), W_.append(g.uniform(0.0010, 0.0022))
        self.hair = RU.strands("jen_hair", L, W_, m["jhair"], e)
        self.hand = {k: B.Hand("jhand_" + k, m["jenny"], m["jnail"], s=s, size=1.02, long=1.42, thin=0.80, knob=0.55, arm=0.40) for k, s in (("l", -1), ("r", 1))}
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None, look=(0, 0), lids=0.8):
        show(self.obs, M is not None)
        self.root.matrix_world = M if M is not None else FAR
        if M is None:
            return
        for e, l_, sg in zip(self.eyes, self.lid, (-1, 1)):
            e.rotation_euler = (math.radians(look[1]), 0, math.radians(look[0]))
            l_.matrix_local = tr((sg * 0.040, -0.040, 0)) @ rot(-0.22 + 1.70 * (1 - lids), 4, "X") @ rot(sg * 0.12, 4, "Y")


class Grin:
    """Far too many green teeth, a hand's breadth under the water. Origin in the middle of the mouth, which looks towards -Y; set(M, wide 0..1, gape)."""
    W = 0.098

    def __init__(self, m):
        e = self.root = H.empty("gri")
        r = random.Random(7)
        self.up, self.lo = [], []
        for lst, sg in ((self.up, 1), (self.lo, -1)):
            x, k = -self.W * 0.94, 0
            while x < self.W * 0.92:
                w, h = r.uniform(0.0044, 0.0074), r.uniform(0.021, 0.038)
                bend = r.uniform(-0.0035, 0.0035)
                rows = [[(bend * u * u + C(f) * w * q, S(f) * w * 0.60 * q - 0.004 * u * u, -sg * h * u) for f in [2 * PI * i / 12 for i in range(12)]] for u, q in ((-0.12, 0.8), (0, 1.0), (0.25, 1.06), (0.55, 0.92), (0.80, 0.62), (0.94, 0.32), (1.0, 0.08))]
                lst.append((D.loft("gri_t", rows, m["tooth"], e), x + w, r.uniform(-0.20, 0.20), r.uniform(-0.002, 0.002)))
                x += 2 * w + r.uniform(-0.0006, 0.0022)
                k += 1
        self.lips = [D.loft("gri_l", [[(0, 0, 0.001 * i + 0.01 * j) for i in range(16)] for j in range(60)], m["jenny"], e) for _ in (0, 1)]
        self.gums = [D.loft("gri_g", [[(0, 0, 0.001 * i + 0.01 * j) for i in range(12)] for j in range(40)], m["gum"], e) for _ in (0, 1)]
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def line(self, x, sg, wide, gape):
        """The edge of the lip above (sg 1) or below (-1): the corners turn up."""
        u = x / self.W
        c = 0.032 * wide * u * u - 0.010
        return V3((x * (0.55 + 0.45 * wide), 0.030 * u * u, c + sg * (0.004 + (0.0155 + 0.012 * gape) * max(0.0, 1 - u * u) ** 0.6)))

    def set(self, M=None, wide=1.0, gape=0.0):
        show(self.obs, M is not None)
        self.root.matrix_world = M if M is not None else FAR
        if M is None:
            return
        for lst, sg in ((self.up, 1), (self.lo, -1)):
            for o, x, tw, dy in lst:
                p = self.line(x, sg, wide, gape)
                o.location = p + V3((0, 0.006 + dy, sg * 0.0035))
                o.rotation_euler = (0, tw * (1 if sg > 0 else -1) + 0.25 * x / self.W * -sg, 0)
                k = max(0.05, 1 - 0.45 * (x / self.W) ** 2)
                o.scale = (0.55 + 0.45 * wide, 1, k)
        for o, g, sg in zip(self.lips, self.gums, (1, -1)):
            for ob, n, j, r0, off in ((o, 16, 60, 0.0100, 0.0080), (g, 12, 40, 0.0070, 0.0030)):
                v = []
                for i in range(j):
                    u = -1 + 2 * i / (j - 1)
                    p = self.line(u * self.W * 1.05, sg, wide, gape)
                    q = r0 * (0.35 + 0.65 * max(0.0, 1 - u * u) ** 0.4)
                    v += [(p.x, p.y + (0.002 if ob is o else 0.012) + S(a) * q * 0.8, p.z + sg * off + C(a) * q) for a in [2 * PI * h / n for h in range(n)]]
                ob.data.vertices.foreach_set("co", np.array(v, np.float32).ravel()[:3 * len(ob.data.vertices)])
                ob.data.update()


def leaf(m):
    """One dry leaf, lying curled. The stalk points to -Y."""
    V_, F_ = [], []
    n, k = 14, 9
    for i in range(n):
        u = i / (n - 1)
        w_ = 0.026 * S(PI * u ** 0.8) ** 0.8 * (1 + 0.10 * S(17 * u)) + 0.0008
        for j in range(k):
            v = -1 + 2 * j / (k - 1)
            V_.append((w_ * v, -0.036 + 0.082 * u, 0.0085 * v * v * (0.6 + 0.4 * u) + 0.008 * (2 * u - 1) ** 2))
    F_ = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]
    o = E.solid("a_leaf", V_, F_, m["leafb"], None, True)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.0008
    s = D.tube("a_leafs", [V3((0, -0.034, 0.008)), V3((0.002, -0.055, 0.010)), V3((0.006, -0.075, 0.004))], 0.0011, m["leafb"], o)
    return o


def girl(m):
    """My daughter, five, in yellow pyjamas. A Sister with another dress."""
    g = HA.Sister(dict(m, belt=m["kid"], linen=m["pj"]))
    for o in g.obs:
        if o.name.startswith(("si_body", "si_arm")):
            o.color = (0.620, 0.470, 0.130, 1)
    return g


def cuff(name, m, s, wool="hood2"):
    """My own hand at ten: a jumper sleeve."""
    h = X.myhand(name, dict(m, sky=m["bskin"], linen=m[wool]), s)
    return h


# ---------------------------------------------------------------- the bedroom, at x = BX
class Bedroom:
    """The foot of the bed is at y = 0, the pillow at y = 1.9. Origin on the floor under the foot board."""

    def __init__(self, m, rng):
        e = self.root = H.empty("b_room", None, (BX, 0, 0))
        for k in range(26):
            bx("b_fl", (-1.95 + 0.156 * k, 0.4, -0.015), (0.153, 5.4, 0.030), m["boards"], e, 0.003)
        bx("b_back", (0, 2.35, 1.3), (4.4, 0.06, 2.7), m["wall_"], e), bx("b_side", (-2.0, 0.4, 1.3), (0.06, 5.4, 2.7), m["wall_"], e), bx("b_side", (2.0, 0.4, 1.3), (0.06, 5.4, 2.7), m["wall_"], e)
        bx("b_skirt", (0, 2.31, 0.07), (4.0, 0.03, 0.14), m["white"], e), bx("b_skirt", (-1.965, 0.4, 0.07), (0.03, 5.4, 0.14), m["white"], e)
        # the window, over the head of the bed on the left
        bx("b_win", (-1.05, 2.315, 1.55), (0.66, 0.02, 0.86), m["moon_"], e, 0.0)
        for x in (-1.40, -1.05, -0.70):
            bx("b_wf", (x, 2.295, 1.55), (0.055, 0.045, 0.94), m["white"], e)
        for z in (1.10, 1.55, 2.00):
            bx("b_wf", (-1.05, 2.295, z), (0.75, 0.040, 0.050), m["white"], e)
        # the bed
        for x in (-0.50, 0.50):
            for y, h in ((0.0, 0.80), (1.98, 1.10)):
                bx("b_post", (x, y, h / 2), (0.062, 0.062, h), m["bedv"], e, 0.008)
                lathe("b_knob", [(0.004, 0.0), (0.030, 0.006), (0.034, 0.030), (0.020, 0.055), (0.003, 0.062)], m["bedv"], e, (x, y, h), 24)
            bx("b_rail", (x, 0.99, 0.345), (0.040, 1.92, 0.120), m["bedv"], e, 0.005)
        for y, z, h in ((0.0, 0.62, 0.17), (0.0, 0.39, 0.10), (1.98, 0.84, 0.28), (1.98, 0.50, 0.12)):
            bx("b_board", (0, y, z), (0.96, 0.034, h), m["bedw"], e, 0.006)
        bx("b_matt", (0, 0.99, 0.475), (0.92, 1.86, 0.150), m["sheet_"], e, 0.04)

        def quilt(u, v):
            x, y = (u - 0.5) * 1.30, 0.04 + 1.42 * v
            z = 0.575 + 0.012 * V.nz(u * 1.3, v * 1.4, 5.0, 3)
            z = z + 0.135 * np.exp(-((x - 0.02) / 0.17) ** 2) * (0.55 + 0.45 * np.clip(v * 1.4, 0, 1)) * np.clip((y - 0.42) / 0.12, 0, 1)
            side = np.clip((np.abs(x) - 0.475) / 0.02, 0, 1)
            return np.where(np.abs(x) > 0.485, np.sign(x) * (0.500 + 0.012 * V.nz(v * 6 + 3, u * 0 + 1, 2.0, 2)), x), y, z - side * (np.abs(x) - 0.475) * 1.35
        o = V.grid("b_quilt", 120, 110, quilt, m["quilt"])
        o.parent = e
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.018
        pl = V.grid("b_pillow", 50, 36, lambda u, v: ((u - 0.5) * 0.66, 1.52 + 0.40 * v, 0.555 + 0.105 * np.clip(np.sin(np.pi * u), 0, 1) ** 0.45 * np.clip(np.sin(np.pi * v), 0, 1) ** 0.45 - 0.028 * np.exp(-(((u - 0.5) / 0.20) ** 2 + ((v - 0.45) / 0.30) ** 2))), m["sheet_"])
        pl.parent = e
        for x0, x1, z0, z1 in ((-2.0, -1.45, 0, 2.6), (-0.65, 2.0, 0, 2.6), (-1.45, -0.65, 2.0, 2.6)):      # the wall with the door, open on the dark landing
            bx("b_front", ((x0 + x1) / 2, -2.35, (z0 + z1) / 2), (x1 - x0, 0.08, z1 - z0), m["wall_"], e, 0.0)
        for x in (-1.45, -0.65):
            bx("b_df", (x, -2.34, 1.0), (0.09, 0.13, 2.0), m["white"], e)
        bx("b_df", (-1.05, -2.34, 2.03), (0.89, 0.13, 0.09), m["white"], e)
        bx("b_land", (-1.05, -3.3, 1.2), (2.4, 0.05, 2.6), m["dim"], e, 0.0)
        lathe("b_rug", [(0.004, 0.006), (0.55, 0.008), (0.56, 0.0)], m["rug"], e, (0.10, -0.62, 0.0), 60)
        bx("b_night", (0.86, 1.86, 0.27), (0.42, 0.36, 0.54), m["bedw"], e, 0.01)
        self.head = H.empty("b_hn", e, (0.0, 1.70, 0.705))
        self.head.rotation_euler = (-PI / 2 + 0.28, 0.0, 0.0)
        self.h = HA.KidHead("bsam", m, self.head, "mid", "boy", "biris")
        self.head.scale = (0.84,) * 3

    def set(self, **kw):
        self.h.set(**dict(dict(lids=0.0, yaw=0.55, nod=0.0), **kw))


# ---------------------------------------------------------------- the road at night, at x = RX
class Road:
    """The lane runs along Y; I stand at x = RX - 2.6."""

    def __init__(self, m, rng):
        e = self.root = H.empty("r_road", None, (RX, 0, 0))
        V.grid("r_asph", 30, 120, lambda u, v: (-2.0 + 4.6 * u, -14 + 60 * v, 0.03 * (1 - (2 * u - 1) ** 2)), m["asph"]).parent = e
        for s, x in ((-1, -2.08), (1, 2.68)):
            for k in range(58):
                bx("r_kerb", (x, -13.5 + 1.0 * k, 0.045), (0.14, 0.985, 0.13), m["kerb"], e, 0.012)
        V.grid("r_verge", 12, 60, lambda u, v: (-7.5 + 5.36 * u, -14 + 60 * v, 0.09 + 0.02 * V.nz(u * 5, v * 60, 1.0, 2)), m["turf"]).parent = e
        V.grid("r_verge", 12, 60, lambda u, v: (2.74 + 9 * u, -14 + 60 * v, 0.09 + 0.02 * V.nz(u * 5 + 7, v * 60, 1.0, 2)), m["turf"]).parent = e
        t = D.tuft(rng, m["blade2"], 14, 0.15, 0.5)
        W.scatter("r_tuft", t, [(rng.choice((rng.uniform(-3.6, -2.2), rng.uniform(2.8, 4.4))), rng.uniform(-6, 30), 0.08, rng.uniform(0.7, 1.7), rng.uniform(0, 6.28)) for _ in range(1500)]).parent = e
        V.grid("r_hedge", 300, 20, lambda u, v: (4.6 + 0.4 * np.cos(np.pi * v) + 0.25 * V.nz(u * 60, v * 2, 1.7, 3), -14 + 60 * u, 1.7 * np.sin(np.pi * v) ** 0.5 + 0.2 * V.nz(u * 60 + 5, v * 2, 2.0, 3)), m["leaf"]).parent = e
        W.scatter("r_trees", tree(m), [(rng.uniform(6, 20), rng.uniform(-6, 60), -0.2, rng.uniform(1.4, 2.6), rng.uniform(0, 6.28)) for _ in range(40)]).parent = e


# ---------------------------------------------------------------- the tower block, at x = TWX
class Tower:
    """Fourteen floors, seen from the street. The front looks to -Y at y = 0."""

    def __init__(self, m, rng):
        e = self.root = H.empty("t_root", None, (TWX, 0, 0))
        FH, N, WX_ = 2.75, 14, 2.6
        a, b, dk, lt = [], [], [], []
        a.append((tr((0, 4.0, FH * N / 2)), (6 * WX_ + 0.6, 7.7, FH * N + 0.6)))
        for f in range(N + 1):
            a.append((tr((0, -0.02, FH * f)), (6 * WX_ + 0.8, 0.50, 0.34)))
        for c in range(7):
            b.append((tr((-3 * WX_ + c * WX_, -0.06, FH * N / 2)), (0.34, 0.56, FH * N)))
        for f in range(N):
            for c in range(6):
                x, z = -2.5 * WX_ + c * WX_, FH * f + FH / 2 + 0.12
                (lt if rng.random() < 0.20 and (f, c) != (8, 3) else dk).append((tr((x, 0.10, z)), (WX_ - 0.55, 0.06, 1.35))) if (f, c) != (8, 3) else None
                b.append((tr((x + 0.25, 0.04, z)), (0.07, 0.10, 1.35)))
                b.append((tr((x, -0.42, FH * f + 0.52)), (WX_ - 0.36, 0.06, 0.72))) if c in (1, 4) else None
        BI.slabs("t_a", a, m["conc"], e, 0.0, 1), BI.slabs("t_b", b, m["conc2"], e, 0.0, 2), BI.slabs("t_dk", dk, m["winb"], e, 0.0, 3), BI.slabs("t_lt", lt, m["winl"], e, 0.0, 4)
        self.win = V3((TWX + 0.5 * WX_, 0.0, FH * 8 + FH / 2 + 0.12))
        BI.slabs("t_me", [(tr((0.5 * WX_, 0.10, self.win.z)), (WX_ - 0.55, 0.06, 1.35))], m["wing"], e, 0.0, 5)
        for k in range(9):                                      # its neighbours
            x, y, h, w = rng.uniform(-60, 60), rng.uniform(30, 75), rng.uniform(16, 44), rng.uniform(10, 18)
            bx("t_far", (x, y, h / 2), (w, 10, h), m["conc2"], e, 0.0)
        bx("t_gr", (0, -10, -0.05), (90, 60, 0.1), m["asph"], e, 0.0)


# ---------------------------------------------------------------- the bathroom, at x = TX
def tubclip(P, k=(TUB[0] - 0.004, TUB[1] - 0.004)):
    """Everything that would leave the bath comes to rest against its side (a long superellipse)."""
    x, y = (P[:, 0] - TX) / k[0], P[:, 1] / k[1]
    q = (np.abs(x) ** 5 + np.abs(y) ** 5) ** 0.2
    f = np.where(q > 1, 1 / np.maximum(q, 1e-6), 1.0)
    return np.stack([TX + x * f * k[0], y * f * k[1]], 1)


class Bath:
    """The tub lies along X with its middle at (TX, 0); the long wall is behind it at y = 0.42, the tap at +x, the door at -y."""

    def __init__(self, m, rng, n=30000):
        e = self.root = H.empty("t_bath", None, (TX, 0, 0))
        n_ = 120

        def ring(a, b, z, p=5.0):
            return [(math.copysign(abs(C(q)) ** (2 / p), C(q)) * a, math.copysign(abs(S(q)) ** (2 / p), S(q)) * b, z) for q in [2 * PI * i / n_ for i in range(n_)]]
        A, B_ = TUB
        D.loft("t_tub", [ring(A - 0.16, B_ - 0.10, 0.14), ring(A - 0.06, B_ - 0.04, 0.20), ring(A - 0.01, B_ - 0.006, 0.40), ring(A, B_, 0.545), ring(A + 0.006, B_ + 0.006, 0.572), ring(A + 0.022, B_ + 0.022, 0.584), ring(A + 0.050, B_ + 0.050, 0.584), ring(A + 0.066, B_ + 0.066, 0.572), ring(A + 0.068, B_ + 0.068, 0.550),
                         ring(A + 0.045, B_ + 0.045, 0.535), ring(A + 0.02, B_ + 0.02, 0.30), ring(A - 0.08, B_ - 0.05, 0.10)], m["enam"], e, cap=False)
        for x in (-0.55, 0.55):
            for y in (-0.22, 0.22):
                lathe("t_foot", [(0.004, 0.0), (0.030, 0.004), (0.036, 0.03), (0.022, 0.07), (0.030, 0.13)], m["chrome"], e, (x, y, 0), 24)
        self.water = E.solid("t_water", [(x, y, TZ - 0.004) for x, y, _ in ring(A - 0.002, B_ - 0.002, 0)], [tuple(range(n_))], m["water"], e, False)
        self.clear = E.solid("t_waterc", [(x, y, TZ - 0.004) for x, y, _ in ring(A - 0.002, B_ - 0.002, 0)], [tuple(range(n_))], m["clear"], e, False)
        self.clear.visible_shadow = False
        self.deep = E.solid("t_deep", [(x, y, TZ - 0.150) for x, y, _ in ring(A - 0.004, B_ - 0.004, 0)], [tuple(range(n_))], m["deep"], e, False)
        g = np.random.default_rng(6)
        P = np.stack([TX + g.uniform(-A, A, n), g.uniform(-B_, B_, n)], 1)
        P = P[((np.abs((P[:, 0] - TX) / A) ** 5 + np.abs(P[:, 1] / B_) ** 5) < 0.99)]
        self.weed = Weed("t_weed", P, TZ, 0.0056, m, 9, tubclip)
        for x0, y0, x1, y1, nm in ((-1.5, 0.44, 1.5, 0.44, "t_wb"),):
            bx(nm, (0, 0.46, 1.25), (3.2, 0.05, 2.5), m["tileb"], e, 0.0)
        bx("t_wr", (1.32, -0.7, 1.25), (0.05, 2.5, 2.5), m["tileb"], e, 0.0), bx("t_wl", (-1.42, -0.7, 1.25), (0.05, 2.5, 2.5), m["tileb"], e, 0.0)
        bx("t_fl", (0, -0.9, -0.02), (3.4, 3.2, 0.04), m["lino"], e, 0.0), bx("t_ce", (0, -0.7, 2.45), (3.2, 2.6, 0.04), m["white"], e, 0.0)
        bx("t_mat", (-0.10, -0.75, 0.010), (0.75, 0.42, 0.020), m["pj"], e, 0.008)
        # tap: two crosses and a spout, dripping
        for s in (-1, 1):
            lathe("t_tapb", [(0.022, 0.584), (0.020, 0.60), (0.013, 0.61), (0.013, 0.665), (0.004, 0.668)], m["chrome"], e, (0.762, s * 0.075, 0), 24)
            for a in (0, PI / 2):
                D.tube("t_tapc", [V3((0.762 - 0.026 * C(a), s * 0.075 - 0.026 * S(a), 0.655)), V3((0.762 + 0.026 * C(a), s * 0.075 + 0.026 * S(a), 0.655))], 0.006, m["chrome"], e)
        D.tube("t_spout", D.bez([V3((0.770, 0, 0.584)), V3((0.770, 0, 0.700)), V3((0.720, 0, 0.750)), V3((0.655, 0, 0.735)), V3((0.640, 0, 0.690))], 24), 0.0125, m["chrome"], e)
        # a window: morning, and nothing but air behind it
        bx("t_win", (0.35, 0.432, 1.62), (0.60, 0.012, 0.72), m["skyw"], e, 0.0)
        for x in (0.05, 0.35, 0.65):
            bx("t_wf", (x, 0.420, 1.62), (0.045, 0.03, 0.80), m["white"], e)
        for z in (1.25, 1.99):
            bx("t_wf", (0.35, 0.420, z), (0.66, 0.03, 0.045), m["white"], e)
        bx("t_wsill", (0.35, 0.38, 1.215), (0.76, 0.11, 0.030), m["white"], e)
        # the wall with the door in it, and the passage in front of it
        self.dw = H.empty("t_dw", e)
        E.wall("t_dwall", -1.42, 1.32, 2.45, [(-0.62, 0.18, 0.0, 2.03)], m["plast"], self.dw, 0.0, 5, 0.3, 0.10).location.y = -1.97
        for s, x in ((-1, -0.66), (1, 0.22)):
            bx("t_dj", (x, -1.98, 1.02), (0.09, 0.14, 2.04), m["white"], self.dw)
        bx("t_dj", (-0.22, -1.98, 2.075), (0.97, 0.14, 0.09), m["white"], self.dw)
        self.hinge = H.empty("t_hinge", self.dw, (-0.61, -1.90, 0))
        bx("t_door", (0.395, 0, 1.01), (0.78, 0.038, 1.99), m["white"], self.hinge, 0.006)
        for z in (0.55, 1.45):
            bx("t_doorp", (0.395, -0.022, z), (0.50, 0.010, 0.62 if z < 1 else 0.70), m["white"], self.hinge, 0.012)
        lathe("t_knob", [(0.004, 0), (0.025, 0.004), (0.027, 0.018), (0.011, 0.030), (0.009, 0.048)], m["chrome"], self.hinge).matrix_local = tr((0.72, -0.068, 1.0)) @ rot(-PI / 2, 4, "X")
        bx("t_hfl", (0, -3.9, -0.021), (3.4, 3.8, 0.04), m["boards"], self.dw, 0.0)
        for x in (-1.42, 1.32):
            bx("t_hw", (x, -3.9, 1.25), (0.05, 3.8, 2.5), m["plast"], self.dw, 0.0)

    def set(self, door=0.0, clear=False):
        self.hinge.rotation_euler = (0, 0, 1.45 * door)
        self.water.hide_render, self.clear.hide_render, self.deep.hide_render = clear, not clear, not clear


def green(m, n=74000, r=0.0088, seed=3):
    """The real leaves round SPOT, thinner towards the edge, only where there is water."""
    g = np.random.default_rng(seed)
    P = disc(*SPOT, SR + 0.30, n, seed)
    d = np.sqrt(((P - SPOT) ** 2).sum(1))
    P = P[(d < SR - 0.05) | (g.random(n) > (d - SR + 0.05) / 0.35)]
    a, b = np.abs((P[:, 0] - PC[0]) / PA), np.abs((P[:, 1] - PC[1]) / PB)
    q = 1 / 0.72 * 1.0
    P = P[(a ** (2 * q / 2 * 1.39) + b ** (2 * q / 2 * 1.39)) < 1.0]
    return Weed("g_weed", P, PZ + 0.002, r, m, seed)

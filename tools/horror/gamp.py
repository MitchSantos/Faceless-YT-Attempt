"""EP102: an attic bedroom, the stairs up to it, a kitchen, and the best day of my life. Somebody comes in his socks and brings two umbrellas.
x = 0 the attic (the bed along Y, its head at +Y; the door in the gable at -Y), x = 400 the stairs, x = 800 the kitchen, x = 1200 the best day: a square under a cloth sky. Metres.
Vermilion is his: the handles, the tips of the ribs, his socks. Nothing of ours is vermilion."""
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
import detail as D
import eire as E
import gott as GT
import gumnut as GN
import hag as H
import haricot as HC
import marche as MC
import murmur as MU
import salar as SA
import savon as SV
import skogs as SK
import station as Q
import tangren as TG
import umi as U
import varde as VD
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
FAR = tr((0, 0, -300))
SX, KX, WX = 400.0, 800.0, 1200.0                               # the stairs, the kitchen, the best day
HW, YF, YB, ZW, ZR = 1.95, -2.35, 2.52, 1.16, 2.95              # the attic: half its width, the gables, where the roof starts, the ridge
DOOR = (0.42, 1.24, 1.96)                                       # the door in the gable at the foot end: x0, x1, height
WIN = (-0.46, 0.34, 1.34, 2.14)                                 # the window over the head of the bed: x0, x1, z0, z1
RS, HS, GAP = 27.0, 17.5, 0.5                                   # the cloth sky: its radius, its height
G8 = 2 * PI / 8


def nd(m):
    nt = m.node_tree
    return nt, nt.nodes["Principled BSDF"], (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new


# ---------------------------------------------------------------- materials
def cloth(name, file=None, out=(0.020, 0.026, 0.040), dark=(0.0016, 0.0017, 0.0022)):
    """Umbrella silk: slate outside, inside a picture that glows, or nothing at all. Returns (material, how much it glows)."""
    m = D.mat(name, out, 0.55, tuple(q * 0.72 for q in out), 420, 0.12)
    nt, p, N, L = nd(m)
    g, mx = N("NewGeometry"), N("MixRGB")
    src = p.inputs["Base Color"].links[0].from_socket
    p.inputs["Sheen Weight"].default_value = 0.25
    L(g.outputs["Backfacing"], mx.inputs["Fac"]), L(src, mx.inputs["Color1"]), L(mx.outputs[0], p.inputs["Base Color"])
    st = N("Math")
    st.operation = "MULTIPLY"
    st.inputs[1].default_value = 0.0
    if file:
        im = N("TexImage")
        im.image = bpy.data.images.load(str(BS_DIR / file), check_existing=True)
        dk = N("MixRGB")
        dk.blend_type, dk.inputs["Fac"].default_value, dk.inputs["Color2"].default_value = "MULTIPLY", 1.0, (0.55, 0.55, 0.55, 1)
        L(im.outputs["Color"], dk.inputs["Color1"]), L(dk.outputs[0], mx.inputs["Color2"]), L(im.outputs["Color"], p.inputs["Emission Color"])
        L(g.outputs["Backfacing"], st.inputs[0]), L(st.outputs[0], p.inputs["Emission Strength"])
    else:
        mx.inputs["Color2"].default_value = (*dark, 1)
        f, mu = N("Math"), N("Math")                            # no sheen, no gleam: a hole
        f.operation, f.inputs[0].default_value = "SUBTRACT", 1.0
        L(g.outputs["Backfacing"], f.inputs[1])
        mu.operation, mu.inputs[1].default_value = "MULTIPLY", 0.25
        L(f.outputs[0], mu.inputs[0]), L(mu.outputs[0], p.inputs["Sheen Weight"]), L(mu.outputs[0], p.inputs["Specular IOR Level"])
    return m, st.inputs[1]


def gouache(name, col, k=0.16, sc=5.0):
    """Painted with a flat brush: strokes that are a little lighter and a little darker, no shine."""
    m = D.mat(name, col, 0.96)
    nt, p, N, L = nd(m)
    tc, mp, w1, w2, mx, hs = N("TexCoord"), N("Mapping"), N("TexNoise"), N("TexNoise"), N("Math"), N("HueSaturation")
    mp.inputs["Scale"].default_value, mp.inputs["Rotation"].default_value = (1.0, 1.0, 4.6), (0.32, 0.10, 0.22)
    w1.inputs["Scale"].default_value, w1.inputs["Detail"].default_value, w2.inputs["Scale"].default_value, w2.inputs["Detail"].default_value = sc, 2.0, sc * 5.0, 1.0
    L(tc.outputs["Object"], mp.inputs[0]), L(mp.outputs[0], w1.inputs["Vector"]), L(mp.outputs[0], w2.inputs["Vector"])
    mx.operation = "ADD"
    L(w1.outputs["Fac"], mx.inputs[0]), L(w2.outputs["Fac"], mx.inputs[1])
    mr = N("MapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.66, 1.34
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1 - 1.6 * k, 1 + 1.4 * k
    L(mx.outputs[0], mr.inputs["Value"]), L(mr.outputs[0], hs.inputs["Value"])
    hs.inputs["Color"].default_value = (*col, 1)
    bu = N("Bump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.35, 0.02
    L(w2.outputs["Fac"], bu.inputs["Height"]), L(bu.outputs[0], p.inputs["Normal"]), L(hs.outputs[0], p.inputs["Base Color"])
    p.inputs["Specular IOR Level"].default_value = 0.1
    return m


BS_DIR = VI.BS.HOR if hasattr(VI, "BS") else None
WALLS = ((0.640, 0.420, 0.110), (0.640, 0.610, 0.520), (0.150, 0.330, 0.350), (0.600, 0.310, 0.260), (0.440, 0.520, 0.250), (0.640, 0.540, 0.300), (0.260, 0.215, 0.400))
ROOFS = ((0.085, 0.045, 0.085), (0.260, 0.120, 0.050), (0.045, 0.075, 0.140), (0.150, 0.080, 0.050))


def mats():
    m = TG.moremats(BC.mats())
    n, g, met = D.mat, Q.gloss, BI._metal
    m["gm_pics"], m["_pics"] = cloth("gm_pics", "umb_pics.jpg")
    m["gm_none"], _ = cloth("gm_none")
    red = (0.660, 0.075, 0.018)
    m["gm_red"] = g(n("gm_red", red, 0.30, tuple(q * 0.86 for q in red), 18, 0.03), 0.24, 0.5)
    m["gm_steel"], m["gm_dark"] = met(n("gm_steel", (0.240, 0.250, 0.270), 0.30, (0.180, 0.190, 0.205), 60, 0.05), 0.85), g(n("gm_dark", (0.016, 0.017, 0.022), 0.4), 0.35, 0.4)
    # him: slate silk, a face like the moon behind a curtain
    m["gm_coat"], m["gm_coatd"] = n("gm_coat", (0.034, 0.045, 0.070), 0.46, (0.024, 0.032, 0.052), 420, 0.12), n("gm_coatd", (0.022, 0.030, 0.048), 0.50)
    m["gm_coat"].node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.35
    m["gm_sk"] = n("gm_sk", (0.400, 0.415, 0.500), 0.55, (0.350, 0.365, 0.450), 30, 0.03)
    p = m["gm_sk"].node_tree.nodes["Principled BSDF"]
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Radius"].default_value, p.inputs["Subsurface Scale"].default_value = 0.25, (0.6, 0.6, 1.0), 0.012
    m["gm_nl"] = g(n("gm_nl", (0.300, 0.310, 0.390), 0.35), 0.30, 0.4)
    m["gm_sock"] = VD.stripes("gm_sock", (red, (0.600, 0.560, 0.470)), 0.040, "Y", 0.5, 0.001, "Object")
    m["gm_sockz"] = VD.stripes("gm_sockz", (red, (0.600, 0.560, 0.470)), 0.040, "Z", 0.5, 0.001, "Object")
    m["gm_toe"] = n("gm_toe", red, 0.95, tuple(q * 0.8 for q in red), 300, 0.5)
    # me: pyjamas like toothpaste, one white, one mint
    m["gm_pyj"] = VD.stripes("gm_pyj", ((0.560, 0.570, 0.530), (0.560, 0.570, 0.530), (0.130, 0.360, 0.330)), 0.075, "X", 0.12, 0.001, "Object")
    m["gm_pyjd"], m["gm_btn"] = n("gm_pyjd", (0.100, 0.290, 0.270), 0.95, (0.080, 0.245, 0.225), 300, 0.25), g(n("gm_btn", (0.600, 0.590, 0.540), 0.4), 0.3, 0.4)
    m["gm_mom"] = n("gm_mom", (0.420, 0.270, 0.055), 0.95, (0.350, 0.222, 0.044), 240, 0.4)
    # the attic
    m["gm_board"], m["gm_beam"] = U._wood("gm_board", (0.300, 0.330, 0.340), (0.235, 0.265, 0.280), "y", 5.0, 0.16), U._wood("gm_beam", (0.190, 0.120, 0.068), (0.110, 0.066, 0.036), "y", 4.0, 0.3)
    m["gm_wall"] = BC.moons("gm_wall", (0.150, 0.200, 0.255), (0.430, 0.400, 0.270))
    m["gm_floor"], m["gm_trim"] = BC.boards("gm_floor", (0.270, 0.170, 0.095), (0.170, 0.102, 0.055), 0.15), n("gm_trim", (0.520, 0.500, 0.440), 0.5, (0.480, 0.460, 0.404), 8, 0.06)
    m["gm_door"], m["gm_rug"] = n("gm_door", (0.320, 0.350, 0.330), 0.5, (0.285, 0.312, 0.295), 8, 0.08), BC.rings("gm_rug", ((0.090, 0.180, 0.230), (0.460, 0.410, 0.310), (0.210, 0.300, 0.270), (0.420, 0.300, 0.110)))
    m["gm_quilt"] = BC.patch("gm_quilt", ((0.105, 0.195, 0.270), (0.500, 0.470, 0.390), (0.190, 0.300, 0.250), (0.460, 0.330, 0.105), (0.060, 0.110, 0.190)))
    m["gm_treadx"], m["gm_run"] = U._wood("gm_treadx", (0.260, 0.160, 0.088), (0.160, 0.094, 0.050), "x", 4.0, 0.25), VD.stripes("gm_run", ((0.080, 0.150, 0.190), (0.080, 0.150, 0.190), (0.360, 0.320, 0.230)), 0.17, "X", 0.4, 0.002, "Object")
    m["gm_plast"] = n("gm_plast", (0.340, 0.330, 0.300), 0.95, (0.300, 0.292, 0.266), 5, 0.12)
    m["gm_kwl"], m["gm_kcp"] = n("gm_kwl", (0.560, 0.440, 0.230), 0.9, (0.520, 0.405, 0.210), 4, 0.05), n("gm_kcp", (0.170, 0.300, 0.340), 0.5, (0.150, 0.272, 0.310), 6, 0.05)
    m["gm_night"], q = V.emit("gm_night", (0.10, 0.17, 0.34), 0.5)
    m["_night"] = q.inputs["Emission Strength"]
    m["gm_moon"], q = V.emit("gm_moon", (0.94, 0.95, 0.86), 3.0)
    m["_moon"] = q.inputs["Emission Strength"]
    m["gm_shade"], q = V.emit("gm_shade", (1.0, 0.62, 0.28), 2.0)
    m["_shade"] = q.inputs["Emission Strength"]
    m["gm_blue"] = g(n("gm_blue", (0.014, 0.048, 0.185), 0.2, (0.011, 0.038, 0.150), 10, 0.03), 0.14, 0.55)
    m["gm_clay"] = n("gm_clay", (0.560, 0.520, 0.450), 0.9)
    m["gm_pea"], m["gm_plate"] = g(n("gm_pea", (0.170, 0.380, 0.050), 0.35, (0.130, 0.310, 0.040), 90, 0.05), 0.30, 0.4), g(n("gm_plate", (0.600, 0.590, 0.560), 0.2), 0.15, 0.5)
    m["gm_table"], m["gm_cal"] = U._wood("gm_table", (0.420, 0.290, 0.165), (0.320, 0.210, 0.112), "x", 4.0, 0.15), n("gm_cal", (0.640, 0.620, 0.560), 0.9)
    m["gm_ink"], m["gm_fork"] = n("gm_ink", (0.030, 0.045, 0.075), 0.8), met(g(n("gm_fork", (0.480, 0.480, 0.490), 0.2), 0.16, 0.6), 1.0)
    # the best day
    m["gm_sky"] = SV.picture("gm_sky", "umb_sky.jpg", "uv", 1.0, 1.0, False, 0.0)
    nt, p, N, L = nd(m["gm_sky"])
    im = next(q for q in nt.nodes if q.type == "TEX_IMAGE")
    L(im.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Specular IOR Level"].default_value = 0.0
    m["_sky"] = p.inputs["Emission Strength"]
    m["gm_rib"], q = V.emit("gm_rib", (0.125, 0.330, 0.450), 1.0)
    m["_rib"] = q.inputs["Emission Strength"]
    for i, c in enumerate(WALLS):
        m[f"gm_w{i}"] = gouache(f"gm_w{i}", c)
    for i, c in enumerate(ROOFS):
        m[f"gm_r{i}"] = gouache(f"gm_r{i}", c, 0.22, 7.0)
    m["gm_pane"], m["gm_white"] = gouache("gm_pane", (0.055, 0.110, 0.220), 0.2, 6.0), gouache("gm_white", (0.660, 0.630, 0.550), 0.08)
    m["gm_sand"], m["gm_leaf"], m["gm_leaf2"], m["gm_bark"] = gouache("gm_sand", (0.560, 0.450, 0.280), 0.12, 0.9), gouache("gm_leaf", (0.110, 0.270, 0.095), 0.3, 3.0), gouache("gm_leaf2", (0.230, 0.420, 0.130), 0.3, 3.0), gouache("gm_bark", (0.170, 0.095, 0.050), 0.2)
    m["gm_grass"] = gouache("gm_grass", (0.200, 0.360, 0.110), 0.25, 1.6)
    m["gm_void"] = n("gm_void", (0.012, 0.018, 0.034), 1.0)
    m["gm_yel"] = gouache("gm_yel", (0.640, 0.420, 0.060), 0.1, 9.0)
    return m


# ---------------------------------------------------------------- lines that move
class Wires:
    """k thin round lines as one mesh, moved with numpy. set(P (k, n, 3), ref (k, 3))."""

    def __init__(self, name, k, n, r, m, par=None, sides=8):
        self.k, self.n, self.r, self.s = k, n, r, sides
        F = []
        for a in range(k):
            for i in range(n - 1):
                for j in range(sides):
                    q = a * n * sides + i * sides
                    F.append((q + j, q + (j + 1) % sides, q + sides + (j + 1) % sides, q + sides + j))
        self.o = E.solid(name, [(0, 0, 0)] * (k * n * sides), F, m, par)

    def set(self, P, ref):
        t = np.gradient(P, axis=1)
        t /= np.linalg.norm(t, axis=2, keepdims=True) + 1e-9
        a = np.repeat(ref[:, None], self.n, 1)
        a = a - t * (a * t).sum(2, keepdims=True)
        a /= np.linalg.norm(a, axis=2, keepdims=True) + 1e-9
        b = np.cross(t, a)
        q = np.arange(self.s) * 2 * PI / self.s
        W = P[:, :, None] + self.r * (a[:, :, None] * np.cos(q)[None, None, :, None] + b[:, :, None] * np.sin(q)[None, None, :, None])
        self.o.data.vertices.foreach_set("co", W.astype(np.float32).ravel())
        self.o.data.update()


class Balls:
    """n small balls as one mesh. set(P)."""

    def __init__(self, name, n, r, m, par=None):
        me = bpy.data.meshes.new(name + "_t")
        import bmesh
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=3, radius=r)
        b.to_mesh(me), b.free()
        self.v = np.array([q.co[:] for q in me.vertices], np.float32)
        f = [tuple(q.vertices) for q in me.polygons]
        bpy.data.meshes.remove(me)
        k = len(self.v)
        self.o = E.solid(name, [(0, 0, 0)] * (k * n), [tuple(i * k + a for a in q) for i in range(n) for q in f], m, par)

    def set(self, P):
        self.o.data.vertices.foreach_set("co", (np.asarray(P, np.float32)[:, None] + self.v[None]).ravel())
        self.o.data.update()


# ---------------------------------------------------------------- the umbrella
class Gamp:
    """set(M, o, spin): the origin is the top of the stick, +Z along it, the crook hangs at -0.86. o: 0 rolled up .. 1 open. M None hides it."""
    NA, NR, L = 12, 18, 0.80

    def __init__(self, m, name, key):
        self.nm = name
        r = self.root = H.empty(name)
        na, nr = 8 * self.NA, self.NR
        F = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nr) for j in range(na)]
        F = [f[::-1] for f in F]                                # the outside looks up
        o = self.c = E.solid(name + "_cl", [(0, 0, 0)] * ((nr + 1) * na), F, m[key], r)
        s, a = np.meshgrid(np.linspace(0, 1, nr + 1), np.arange(na) / na * 2 * PI, indexing="ij")
        self.s, self.a = s, a
        uv = np.stack([0.5 + 0.5 * s * np.sin(a) * 0.985, 0.5 - 0.5 * s * np.cos(a) * 0.985], 2).reshape(-1, 2)
        la = o.data.uv_layers.new(name="UVMap")
        ix = np.zeros(len(o.data.loops), np.int32)
        o.data.loops.foreach_get("vertex_index", ix)
        la.data.foreach_set("uv", uv[ix].astype(np.float32).ravel())
        self.ribs = Wires(name + "_rb", 8, 20, 0.0023, m["gm_steel"], r)
        self.st = Wires(name + "_st", 8, 4, 0.0019, m["gm_steel"], r)
        self.tips = Balls(name + "_tp", 8, 0.0085, m["gm_red"], r)
        lathe(name + "_sh", [(0.0001, 0.062), (0.0030, 0.060), (0.0052, 0.030), (0.0058, 0.0), (0.0058, -0.705), (0.0001, -0.705)], m["gm_steel"], r, (0, 0, 0), 20)
        lathe(name + "_cp", [(0.0060, 0.022), (0.013, 0.018), (0.020, 0.002), (0.021, -0.004), (0.0060, -0.004)], m["gm_red"], r, (0, 0, 0), 24)
        P = [V3((0, 0, -0.690)), V3((0, 0, -0.74)), V3((0, 0, -0.800))] + [V3((0.050 - 0.050 * C(q), 0, -0.815 - 0.050 * S(q))) for q in np.linspace(0, PI * 1.05, 16)]
        E.tubes(name + "_hk", [[tuple(q) for q in SA.catmull([V3(p) for p in P], 60)]], 0.0125, m["gm_red"], r, 16)
        for p in (P[-1],):
            SA.BY_ball(name + "_he", 0.0125, m["gm_red"], r, 20, 14).location = p
        self.run = lathe(name + "_ru", [(0.0062, 0.016), (0.012, 0.014), (0.012, -0.014), (0.0062, -0.016)], m["gm_dark"], r, (0, 0, 0), 20)
        self.obs = [q for q in fam(r) if q.type != "EMPTY"]
        self.k = None
        self.set()

    def rib(self, o, s):
        """(r, z) along a rib."""
        u = np.linspace(0, 1, 61)
        th = 0.034 + (1.53 - 0.80 * u ** 1.35 - 0.034) * o
        r = 0.010 + np.concatenate([[0], np.cumsum((np.sin(th[1:]) + np.sin(th[:-1])) / 2)]) * self.L / 60
        z = -np.concatenate([[0], np.cumsum((np.cos(th[1:]) + np.cos(th[:-1])) / 2)]) * self.L / 60
        return np.interp(s, u, r), np.interp(s, u, z)

    def set(self, M=None, o=1.0, spin=0.0):
        if M is None:
            self.root.matrix_world = FAR
            return
        self.root.matrix_world = M @ rot(spin, 4, "Z")
        k = round(max(0.0, min(1.0, o)), 4)
        if k == self.k:
            return
        self.k = k
        s, a = self.s, self.a
        g = np.floor(a / G8 + 1e-6)
        f = a / G8 - g
        c = (1 - k) ** 1.6
        s_ = s * (1 - (0.075 * k + 0.035) * 4 * f * (1 - f) * s ** 3)
        r, z = self.rib(k, s_)
        a0, a1 = g * G8, (g + 1) * G8
        X, Y = r * ((1 - f) * np.cos(a0) + f * np.cos(a1)), r * ((1 - f) * np.sin(a0) + f * np.sin(a1))
        fl = c * 0.082 * np.sin(PI * f) * np.minimum(1, s * 1.5) ** 0.8 * (1 - 0.35 * s)       # rolled up, the silk goes round and round
        q = a0 + G8 * f + 2.3 * c * np.sin(PI * f) ** 1.2
        lay = 0.0011 * c * ((g * 3) % 8)
        X, Y = X * (1 - 0.5 * c * np.sin(PI * f)) + (0.42 * fl + lay) * np.cos(q), Y * (1 - 0.5 * c * np.sin(PI * f)) + (0.42 * fl + lay) * np.sin(q)
        z = z + 0.006 * k * np.sin(PI * f) * s
        self.c.data.vertices.foreach_set("co", np.stack([X, Y, z], 2).astype(np.float32).ravel())
        self.c.data.update()
        A_ = np.arange(8) * G8
        r, z = self.rib(k, np.linspace(0, 1, 20))
        r, z = np.maximum(r - 0.004, 0.006), z - 0.0045 * k
        P = np.stack([np.outer(np.cos(A_), r), np.outer(np.sin(A_), r), np.tile(z, (8, 1))], 2)
        ref = np.stack([-np.sin(A_), np.cos(A_), 0 * A_], 1)
        self.ribs.set(P, ref)
        zr = -0.66 + 0.36 * k
        self.run.location = (0, 0, zr)
        w = np.linspace(0, 1, 4)[None, :, None]
        a_ = np.stack([0.012 * np.cos(A_), 0.012 * np.sin(A_), 0 * A_ + zr], 1)[:, None]
        self.st.set(a_ * (1 - w) + P[:, 9][:, None] * w, ref)
        self.tips.set(P[:, -1] + np.array([0, 0, -0.004]))


# ---------------------------------------------------------------- he
LONG = ((1.312, 0.052, 0.050), (1.292, 0.078, 0.068), (1.270, 0.128, 0.092), (1.235, 0.156, 0.104), (1.180, 0.162, 0.112), (1.080, 0.150, 0.114), (0.980, 0.132, 0.108), (0.840, 0.112, 0.098), (0.800, 0.108, 0.095), (0.700, 0.124, 0.108), (0.500, 0.146, 0.128), (0.300, 0.162, 0.142), (0.110, 0.172, 0.152))


def him_(m):
    """He is rolled up like an umbrella. His eyes are always shut."""
    k = 0.74
    p = VI._kid(m, "umb", k, "gm_sk", "gm_sk", "gm_nl", "bz_iris", "bz_grey", "gm_coat", "gm_sock", "gm_coat", False)
    VI._dress(p, m, "gm_coat", LONG, "gm_coatd", 0.0, 0.0, 0.80)
    g = p.g.root
    for o in list(fam(g)):
        if o.name.startswith("umb_coat"):
            bpy.data.objects.remove(o)
    T = np.array(LONG)[::-1]
    rows = []
    for z in np.linspace(1.312, 0.110, 90):
        a, b = np.interp(z, T[:, 0], T[:, 1]), np.interp(z, T[:, 0], T[:, 2])
        d = min(1.0, max(0.0, (1.27 - z) / 0.10)) * (0.42 if abs(z - 0.815) < 0.022 else min(1.0, 0.42 + abs(z - 0.815) / 0.10))
        row = []
        for i in range(192):
            q = 2 * PI * i / 192
            f = (8 * q / (2 * PI) + 1.9 * (1.3 - z)) % 1.0
            w = 1 + d * (0.115 * f ** 1.7 - 0.035)
            row.append((a * w * C(q), b * w * S(q), z - 0.030 * max(0.0, (0.30 - z) / 0.19) * (f * (1 - f) * -4 + 1) * -1 * (z < 0.30)))
        rows.append(row)
    D.loft("umb_silk", rows, m["gm_coat"], g, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
    o = SA.BY_ring("umb_strap", 0.112, 0.012, m["gm_coatd"], g, 90, 12)
    o.matrix_local = tr((0, 0, 0.815)) @ Matrix.Diagonal((1.02, 0.90, 1.35, 1)) @ rot(PI / 2, 4, "X")
    o = SA.BY_ball("umb_btn", 0.021, m["gm_red"], g, 28, 20)
    o.location, o.scale = (0.030, -0.112, 0.815), (1, 0.45, 1)
    for i in range(8):
        a = G8 * (i + 0.93) - 2 * PI * 1.9 * 1.19 / 8
        SA.BY_ball("umb_tip", 0.0105, m["gm_red"], g, 16, 12).location = (0.186 * C(a), 0.165 * S(a), 0.104)
    lathe("umb_neck", [(0.050, 1.290), (0.066, 1.300), (0.070, 1.322), (0.064, 1.345), (0.056, 1.350)], m["gm_coatd"], g, (0, 0.002, 0), 60, False)
    for q in [q for h in (p.h.hair if isinstance(p.h.hair, (list, tuple)) else [p.h.hair]) for q in fam(h)]:
        if q.name in bpy.data.objects:
            bpy.data.objects.remove(q)
    p.h.hair = []
    e = p.top = H.empty("umb_top", p.h.head)                     # the silk goes on over his ears and ends the way an umbrella ends
    Z_, A_, B_, Y_ = (-0.110, -0.080, -0.030, 0.020, 0.060, 0.095, 0.125, 0.150, 0.180, 0.230, 0.300, 0.370, 0.400), (0.076, 0.088, 0.101, 0.106, 0.103, 0.090, 0.071, 0.053, 0.037, 0.0235, 0.0150, 0.0092, 0.0085), (0.086, 0.100, 0.112, 0.116, 0.113, 0.101, 0.080, 0.059, 0.041, 0.0245, 0.0152, 0.0092, 0.0085), (0.022, 0.020, 0.018, 0.017, 0.016, 0.014, 0.013, 0.012, 0.012, 0.012, 0.012, 0.012, 0.012)
    rows, n = [], 192
    for u in np.linspace(0, 1, 80):
        row = []
        for i in range(n):
            q = 2 * PI * i / n
            d = abs((q - 1.5 * PI + PI) % (2 * PI) - PI) / 1.02                       # 0 at the front
            lo = -0.105 + 0.176 * math.sqrt(max(0.0, 1 - d * d)) ** 0.9               # it leaves the face free
            z = lo + (0.400 - lo) * u
            a, b, yo = (np.interp(z, Z_, w) for w in (A_, B_, Y_))
            f = (8 * q / (2 * PI) + 2.6 * (0.4 - z)) % 1.0
            w = 1 + (0.085 * f ** 1.7 - 0.020) * min(1.0, u * 9) * min(1.0, (1 - u) * 6)
            row.append((a * w * C(q), yo + b * w * S(q), z))
        rows.append(row)
    D.loft("umb_cap", rows, m["gm_coat"], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
    E.tubes("umb_hem", [rows[0] + rows[0][:1]], 0.0036, m["gm_red"], e, 10)
    lathe("umb_fer", [(0.0001, 0.475), (0.0040, 0.472), (0.0058, 0.450), (0.0098, 0.398), (0.0110, 0.385), (0.0001, 0.384)], m["gm_steel"], e, (0, 0.012, 0), 24)
    return p


class Socks:
    """Two feet in his socks and the hem of the coat above them, for the stairs. set((at, pitch) x 2, hem at)."""

    def __init__(self, m):
        self.f = []
        for s in (-1, 1):
            e = H.empty("gm_ft")
            P = [V3((0, 0.010, 0.300)), V3((0, 0.012, 0.200)), V3((0, 0.010, 0.110)), V3((0, 0.002, 0.056)), V3((0, -0.040, 0.034)), V3((0, -0.095, 0.027)), V3((0, -0.150, 0.022)), V3((0, -0.186, 0.019))]
            R = ((0.046, 0.046), (0.040, 0.040), (0.036, 0.038), (0.040, 0.046), (0.042, 0.036), (0.044, 0.028), (0.040, 0.022), (0.018, 0.012))
            c, n = [V3(q) for q in SA.catmull(P, 70)], 70
            rows = []
            for j in range(n):
                d = (c[min(j + 1, n - 1)] - c[max(j - 1, 0)]).normalized()
                up = V3((1, 0, 0)).cross(d).normalized()
                q = j / (n - 1) * (len(R) - 1)
                i = min(int(q), len(R) - 2)
                rx, rz = (R[i][w] + (R[i + 1][w] - R[i][w]) * (q - i) for w in (0, 1))
                rows.append([tuple(c[j] + V3((1, 0, 0)) * rx * C(a) + up * rz * S(a)) for a in np.linspace(0, 2 * PI, 40, endpoint=False)])
            L = D.loft("gm_sockm", rows, m["gm_sockz"], e, cap=True)
            L.data.materials.append(m["gm_toe"])
            for q in L.data.polygons:                           # stripes round the leg, stripes across the foot, a plain toe and heel
                if q.center.y < -0.135 or (q.center.z < 0.060 and q.center.y > 0.022):
                    q.material_index = 1
            self.f.append(e)
        self.h = H.empty("gm_hem")
        rows = []
        for z in np.linspace(0.75, 0.0, 30):
            a, b, row = 0.150 + 0.030 * (1 - z / 0.75), 0.132 + 0.028 * (1 - z / 0.75), []
            for i in range(192):
                q = 2 * PI * i / 192
                f = (8 * q / (2 * PI) - 1.9 * z) % 1.0
                w = 1 + 0.115 * f ** 1.7 - 0.035
                row.append((a * w * C(q), b * w * S(q), z + 0.030 * max(0.0, 1 - z / 0.19) * (1 - 4 * f * (1 - f)) * -1))
            rows.append(row)
        D.loft("gm_hemm", rows, m["gm_coat"], self.h, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
        for i in range(8):
            a = G8 * (i + 0.95)
            SA.BY_ball("gm_hemt", 0.0115, m["gm_red"], self.h, 16, 12).location = (0.196 * C(a), 0.174 * S(a), -0.034)
        self.set()

    def set(self, feet=None, hem=None):
        for e, q in zip(self.f, feet or (None, None)):
            e.matrix_world = FAR if q is None else tr(q[0]) @ rot(PI, 4, "Z") @ rot(q[1], 4, "X")
        self.h.matrix_world = FAR if hem is None else tr(hem)


# ---------------------------------------------------------------- the attic
def rz(x):
    """The height of the sloping ceiling."""
    return ZR - (ZR - ZW) * abs(x) / HW


class Attic:
    """set(on, lamp, night, open_): the room under the roof."""

    def __init__(self, m, sc):
        self.m = m
        e = self.e = H.empty("gm_attic")
        yc, ln = (YF + YB) / 2, YB - YF
        Q.plane("gm_fl", -HW - 0.1, HW + 0.1, YF - 0.1, YB + 0.1, 0.0, m["gm_floor"], 2, 2, e)
        for s in (-1, 1):
            bx("gm_kw", (s * (HW + 0.05), yc, ZW / 2), (0.10, ln + 0.2, ZW), m["gm_wall"], e, 0.0)
            bx("gm_ks", (s * (HW - 0.010), yc, 0.065), (0.020, ln, 0.13), m["gm_trim"], e, 0.003)
            n = 13                                              # boards along the slope
            a = math.atan2(ZR - ZW, HW)
            Ls = math.hypot(ZR - ZW, HW)
            X = []
            for i in range(n):
                q = (i + 0.5) / n
                X.append((tr((s * HW * (1 - q) + s * 0.012 * S(a), yc, ZW + (ZR - ZW) * q + 0.012 * C(a))) @ rot(s * a, 4, "Y"), (Ls / n - 0.007, ln + 0.1, 0.022)))
            BZ.boxes("gm_sl", X, m["gm_board"], e)
            bx("gm_slb", (0, 0, 0), (Ls + 0.1, ln + 0.2, 0.02), m["bi_black"], e, 0.0).matrix_local = tr((s * HW / 2 + s * 0.045 * S(a), yc, (ZW + ZR) / 2 + 0.045 * C(a))) @ rot(s * a, 4, "Y")
        bx("gm_rid", (0, yc, ZR - 0.055), (0.13, ln, 0.15), m["gm_beam"], e, 0.012)
        for y in (-1.05, 0.62):                                 # two collar beams, high up
            bx("gm_col", (0, y, 2.56), (0.92, 0.10, 0.11), m["gm_beam"], e, 0.010)
        # gables: the wall is cut out of a drawing, with a hole for the door and one for the window
        T = [(-HW - 0.1, 0), (HW + 0.1, 0), (HW + 0.1, ZW), (0, ZR + 0.06), (-HW - 0.1, ZW)]
        x0, x1, h = DOOR
        for y, hole in ((YF - 0.05, [(x0, 0.002), (x1, 0.002), (x1, h), (x0, h)]), (YB + 0.05, [(WIN[0], WIN[2]), (WIN[1], WIN[2]), (WIN[1], WIN[3]), (WIN[0], WIN[3])])):
            o = A.flat("gm_gab", T, [hole], 0.10, m["gm_wall"], None, 0.0, 0.0)
            me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            me.transform(o.matrix_basis)
            me.materials.clear(), me.materials.append(m["gm_wall"])
            bpy.data.objects.remove(o)
            MC.put("gm_gable", me, tr((0, y, 0)), e)
        for c, s_ in (((x0 - 0.045, YF - 0.004, h / 2), (0.09, 0.030, h + 0.09)), ((x1 + 0.045, YF - 0.004, h / 2), (0.09, 0.030, h + 0.09)), (((x0 + x1) / 2, YF - 0.002, h + 0.045), (x1 - x0 + 0.20, 0.036, 0.09))):
            bx("gm_dfr", c, s_, m["gm_trim"], e, 0.003)
        d = self.door = H.empty("gm_dor", e)
        d.location = (x0, YF - 0.050, 0.006)
        BC.door_(d, m, "gm_door", x1 - x0 - 0.008, h - 0.012, "gm_doorl")
        bx("gm_land", ((x0 + x1) / 2, YF - 1.35, -0.02), (2.4, 2.5, 0.04), m["gm_floor"], e, 0.0)      # the landing, dark
        bx("gm_landw", ((x0 + x1) / 2, YF - 2.05, 1.3), (2.6, 0.08, 2.8), m["gm_plast"], e, 0.0)
        for s in (-1, 1):
            bx("gm_lands", ((x0 + x1) / 2 + s * 1.05, YF - 1.10, 1.3), (0.08, 1.95, 2.8), m["gm_plast"], e, 0.0)
        bx("gm_landc", ((x0 + x1) / 2, YF - 1.1, 2.62), (2.4, 2.0, 0.06), m["gm_plast"], e, 0.0)
        # the window: the moon stands in it
        a, b, c, d_ = WIN
        for q, s_ in ((((a + b) / 2, YB - 0.012, c - 0.02), (b - a + 0.18, 0.11, 0.045)), (((a + b) / 2, YB - 0.004, d_ + 0.035), (b - a + 0.16, 0.030, 0.08)), ((a - 0.035, YB - 0.003, (c + d_) / 2), (0.075, 0.028, d_ - c)), ((b + 0.035, YB - 0.003, (c + d_) / 2), (0.075, 0.028, d_ - c)),
                      (((a + b) / 2, YB + 0.045, (c + d_) / 2), (0.026, 0.030, d_ - c)), (((a + b) / 2, YB + 0.046, (c + d_) / 2 + 0.05), (b - a, 0.030, 0.026))):
            bx("gm_wfr", q, s_, m["gm_trim"], e, 0.003)
        o = Q.plane("gm_out", -3.0, 3.0, -3.0, 3.0, 0.0, m["gm_night"], 2, 2, e, None) if False else bx("gm_out", ((a + b) / 2, YB + 2.2, 1.9), (7.0, 0.02, 5.0), m["gm_night"], e, 0.0)
        o.visible_shadow = False
        self.moon = SA.BY_ball("gm_moon", 0.135, m["gm_moon"], e, 48, 32)
        self.moon.location, self.moon.scale, self.moon.visible_shadow = (0.24, YB + 2.0, 2.56), (1, 0.1, 1), False
        # what stands in it
        o = lathe("gm_rug", [(0.0001, 0.010), (0.54, 0.010), (0.60, 0.007), (0.62, 0.0)], m["gm_rug"], e, (0, 0, 0), 90)
        o.location, o.scale = (0.62, -0.55, 0.002), (1.02, 0.92, 1)
        bx("gm_nt", (-0.80, 1.98, 0.255), (0.42, 0.40, 0.51), m["gm_trim"], e, 0.008)
        bx("gm_ntd", (-0.80, 1.772, 0.36), (0.34, 0.016, 0.20), m["gm_door"], e, 0.004)
        SA.BY_ball("gm_ntk", 0.016, m["bi_brass"], e, 18, 12).location = (-0.80, 1.752, 0.36)
        lathe("gm_lb", [(0.0001, 0.51), (0.066, 0.51), (0.070, 0.520), (0.040, 0.548), (0.046, 0.600), (0.030, 0.650), (0.010, 0.668), (0.010, 0.710), (0.0001, 0.710)], m["gm_plate"], e, (-0.86, 2.02, 0), 48)
        o = lathe("gm_ls", [(0.112, 0.690), (0.106, 0.693), (0.066, 0.838), (0.070, 0.838)], m["gm_shade"], e, (-0.86, 2.02, 0), 60, False)
        o.visible_shadow = False
        self.lamp = BZ.lamp("gm_ll", "POINT", (1.0, 0.66, 0.36), 0.0, 0.05)
        self.lamp.location = (-0.86, 2.02, 0.765)
        # a shelf on the low wall, with what I have: blocks, a wooden whale, a globe, books
        bx("gm_shf", (-HW + 0.13, 0.55, 0.72), (0.24, 1.50, 0.030), m["gm_beam"], e, 0.004)
        for y in (-0.05, 1.15):
            bx("gm_shb", (-HW + 0.10, y, 0.64), (0.18, 0.030, 0.14), m["gm_beam"], e, 0.004)
        rd, y = random.Random(4), -0.12
        for i in range(9):
            w, h_ = rd.uniform(0.022, 0.044), rd.uniform(0.15, 0.22)
            bx("gm_bk", (-HW + 0.13, y + w / 2, 0.735 + h_ / 2), (0.15, w - 0.002, h_), m[("gm_pyjd", "gm_mom", "gm_blue", "gm_trim", "gm_door")[i % 5]], e, 0.003)
            y += w
        for i, (dy, z, k) in enumerate(((0.36, 0.0, 0), (0.43, 0.0, 1), (0.395, 0.058, 2))):
            bx("gm_blk", (-HW + 0.13, dy, 0.764 + z), (0.056, 0.056, 0.056), m[("gm_mom", "gm_trim", "gm_pyjd")[k]], e, 0.005).rotation_euler.z = 0.2 * i - 0.2
        w = H.empty("gm_wh", e)                                 # the whale from the picture
        w.matrix_local = tr((-HW + 0.13, 0.80, 0.735)) @ rot(PI / 2, 4, "Z")
        P = [(-0.150, 0.004, 0.006), (-0.140, 0.030, 0.040), (-0.10, 0.046, 0.062), (-0.02, 0.048, 0.066), (0.05, 0.034, 0.048), (0.10, 0.014, 0.020), (0.125, 0.008, 0.012)]
        D.loft("gm_whb", [[(x, ry * C(q), 0.066 + rz_ * S(q) + max(0, x) * 0.25) for q in np.linspace(0, 2 * PI, 32, endpoint=False)] for x, ry, rz_ in P], m["gm_blue"], w, cap=True)
        for s in (-1, 1):
            o = SA.BY_ball("gm_whf", 0.036, m["gm_blue"], w, 20, 14)
            o.matrix_local = tr((0.146, s * 0.030, 0.112)) @ rot(s * 0.7, 4, "Z") @ Matrix.Diagonal((0.55, 1.0, 0.16, 1))
            SA.BY_ball("gm_whe", 0.005, m["bi_black"], w, 12, 8).location = (-0.112, s * 0.0425, 0.076)
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = True

    def set(self, on=True, lamp=0.0, night=0.5, open_=0.0, moon=3.0):
        if on != self.v:
            show(self.all, on)
            self.v = on
        self.door.rotation_euler.z = -1.75 * open_
        self.m["_night"].default_value, self.m["_moon"].default_value = night, moon
        self.m["_shade"].default_value, self.lamp.data.energy = 0.04 + 2.2 * lamp, 9.0 * lamp * (1 if on else 0)


class Cal:
    """A calendar with one leaf for every day. set(M, which): MONDAY or FRIDAY."""

    def __init__(self, m):
        import car as K
        e = self.e = H.empty("gm_calr")
        bx("gm_calb", (0, 0.010, 0.0), (0.30, 0.012, 0.36), m["gm_beam"], e, 0.006)
        bx("gm_calp", (0, -0.006, -0.020), (0.25, 0.022, 0.26), m["gm_cal"], e, 0.002)
        bx("gm_calt", (0, -0.008, 0.125), (0.26, 0.028, 0.034), m["gm_pyjd"], e, 0.004)
        self.t = [K.text("gm_calx", w, 0.066, m["gm_ink"], (0, -0.0182, 0.030), (PI / 2, 0, 0), e, 0.0006) for w in ("MON", "TUE", "WED", "THU", "FRI")]
        self.leaf = [bx("gm_leafp", (0, 0, 0), (0.25, 0.0012, 0.26), m["gm_cal"], None, 0.0) for _ in range(4)]      # the days that went by
        self.k = [E.tubes("gm_calq", [[(x - 0.075, -0.0185, z) for x in np.linspace(0, 0.15, 6)] for z in (-0.045, -0.075, -0.105)], 0.0022, m["gm_pyjd"], e, 6)]
        self.set()

    def set(self, M=None, which=0, gone=()):
        """gone: for each leaf how long ago it was torn off (seconds, below 0: not yet)."""
        self.e.matrix_world = FAR if M is None else M
        for i, o in enumerate(self.leaf):
            s = gone[i] if i < len(gone) else -1
            if M is None or s < 0 or s > 0.9:
                o.matrix_world = FAR
            else:
                o.matrix_world = M @ tr((0.10 * s * (1, -0.7, 0.5, -1.1)[i] + 0.05 * S(9 * s + i), -0.030 - 0.42 * s, -0.020 + 0.34 * s - 1.9 * s * s)) @ rot(-3.4 * s, 4, "X") @ rot((0.9, -1.3, 1.1, -0.8)[i] * s * 1.6, 4, "Z")
        for i, o in enumerate(self.t):
            o.hide_render = o.hide_viewport = i != which


# ---------------------------------------------------------------- the stairs
STR, STH, STN = 0.250, 0.185, 9                                 # a tread, a riser, how many


def tread(i):
    return V3((SX, i * STR, (i + 1) * STH))


class Stairs:
    """The stairs go up along +Y. Tread i lies at y = i * STR, z = (i + 1) * STH."""

    def __init__(self, m):
        e = self.e = H.empty("gm_strs")
        e.location.x = SX
        for i in range(-2, STN + 1):
            y, z = i * STR, (i + 1) * STH
            bx("gm_tr", (0, y, z - 0.016), (1.02, STR + 0.030, 0.032), m["gm_treadx"], e, 0.005)
            bx("gm_ri", (0, y - STR / 2 + 0.010, z - STH / 2 - 0.016), (1.0, 0.018, STH - 0.032), m["gm_trim"], e, 0.0)
            bx("gm_rn", (0, y - 0.004, z + 0.003), (0.62, STR + 0.024, 0.007), m["gm_run"], e, 0.003)
            bx("gm_rnr", (0, y - STR / 2 - 0.006, z - STH / 2 - 0.004), (0.62, 0.008, STH), m["gm_run"], e, 0.0)
            BZ.boxes("gm_rod", [(tr((0, y - STR / 2 + STR + 0.0, z + 0.010)), (0.68, 0.008, 0.008))], m["bi_brass"], e)
        a = math.atan2(STH, STR)
        for s in (-1, 1):
            bx("gm_wst", (s * 0.56, 0.9, 1.6), (0.10, 5.4, 5.0), m["gm_wall"], e, 0.0)
            bx("gm_wsk", (0, 0, 0), (0.026, 4.0, 0.22), m["gm_trim"], e, 0.003).matrix_local = tr((s * 0.500, 0.9, 0.9 * STH / STR + 0.30)) @ rot(a, 4, "X")
        E.tubes("gm_rail", [[(0.445, y, y * STH / STR + 1.02) for y in np.linspace(-1.0, 2.6, 12)]], 0.024, m["gm_beam"], e, 14)
        bx("gm_top", (0, STN * STR + 1.0, STN * STH + 0.9), (1.1, 0.06, 3.4), m["gm_wall"], e, 0.0)
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = True

    def set(self, on=True):
        if on != self.v:
            show(self.all, on)
            self.v = on


# ---------------------------------------------------------------- the kitchen
SITY = -0.46                                                    # where one sits
TBL = (0.0, -1.15, 0.62)                                        # the table: its middle, its height


class Kitchen(BC.Kitchen):
    """Hers from another house, with other colours, a table, a chair, a plate of peas."""

    def __init__(self, m):
        super().__init__(dict(m, bi_kwall=m["gm_kwl"], bi_kcup=m["gm_kcp"], bi_ktop=m["gm_table"]))
        old = self.e
        for o in [q for q in fam(old) if q.name.startswith(("bi_sackm", "bi_label", "bi_bowl", "bi_tub"))]:
            bpy.data.objects.remove(o)
        old.location.x = KX
        e = self.t = H.empty("gm_kt")
        e.location = (KX, 0, 0)
        x, y, h = TBL
        lathe("gm_ttop", [(0.0001, h), (0.545, h), (0.556, h - 0.006), (0.556, h - 0.026), (0.545, h - 0.032), (0.0001, h - 0.032)], m["gm_table"], e, (x, y, 0), 96)
        lathe("gm_tleg", [(0.0001, h - 0.03), (0.10, h - 0.034), (0.045, h - 0.10), (0.040, 0.30), (0.052, 0.14), (0.20, 0.045), (0.23, 0.0), (0.0001, 0.0)], m["gm_table"], e, (x, y, 0), 60)
        c = self.chair = H.empty("gm_chr", e)                    # seat 0.365 high, faces -Y
        bx("gm_cs", (0, 0.02, 0.350), (0.36, 0.36, 0.030), m["gm_table"], c, 0.010)
        for a in (-1, 1):
            for b, t in ((-0.13, 0.335), (0.185, 0.80)):
                bx("gm_cl", (a * 0.155, b, t / 2), (0.030, 0.030, t), m["gm_table"], c, 0.006)
        for z in (0.52, 0.64, 0.76):
            bx("gm_cb", (0, 0.185, z), (0.30, 0.016, 0.055), m["gm_table"], c, 0.006)
        c.location = (x, SITY, 0)
        p = self.plate = H.empty("gm_plt", e)
        lathe("gm_pl", [(0.0001, 0.004), (0.070, 0.004), (0.082, 0.010), (0.118, 0.018), (0.121, 0.021), (0.118, 0.023), (0.080, 0.015), (0.070, 0.009), (0.0001, 0.009)], m["gm_plate"], p, (0, 0, 0), 72)
        p.location = (x, y + 0.330, h)
        rd = random.Random(7)
        P = []
        for i in range(64):
            for _ in range(60):
                r, a = 0.066 * math.sqrt(rd.random()), rd.uniform(0, 2 * PI)
                q = V3((r * C(a), r * S(a), 0.0165 + (0.0125 if i > 40 else 0.0)))
                if i > 40:
                    q.x, q.y = q.x * 0.6, q.y * 0.6
                if all((q - w).length > 0.0142 for w in P):
                    P.append(q)
                    break
        self.peas = Balls("gm_peas", len(P), 0.0076, m["gm_pea"], p)
        self.P, self.np = np.array([q[:] for q in P]), len(P)
        self.peas.set(self.P)
        f = self.fork = H.empty("gm_frk")                       # tip of the tines = origin, the handle goes along +Y
        E.tubes("gm_ftn", [[(x_, -0.0, 0.0), (x_, 0.020, -0.003), (x_, 0.044, 0.0), (x_ * 0.6, 0.056, 0.002)] for x_ in (-0.0084, -0.0028, 0.0028, 0.0084)], 0.0012, m["gm_fork"], f, 8)
        D.loft("gm_fhd", [[(w * C(q), y_, z_ + 0.0016 * S(q)) for q in np.linspace(0, 2 * PI, 16, endpoint=False)] for y_, w, z_ in ((0.052, 0.0102, 0.002), (0.062, 0.0085, 0.003), (0.076, 0.0036, 0.005), (0.110, 0.0034, 0.008), (0.150, 0.0062, 0.007), (0.172, 0.0068, 0.005), (0.176, 0.002, 0.005))], m["gm_fork"], f, cap=True)
        self.on3 = Balls("gm_pea3", 3, 0.0076, m["gm_pea"], f)
        self.on3.set([(-0.006, 0.030, 0.0085), (0.006, 0.027, 0.0085), (0.0, 0.040, 0.0095)])
        f.matrix_world = FAR
        self.jug = Jug(m, "gm_jk")
        self.all = [o for o in fam(old) + fam(e) if o.type != "EMPTY"]
        self.v = True

    def set(self, on=False, eaten=0.0):
        super().set(on)
        if on:
            P = self.P.copy()
            P[int(self.np * (1 - eaten)):, 2] -= 50
            self.peas.set(P)


class Jug:
    """Mom's blue jug. set(M, broken): whole, or glued to nothing."""

    def __init__(self, m, name):
        e = self.e = H.empty(name)
        lathe(name + "_o", [(0.0001, 0.0), (0.050, 0.0), (0.054, 0.004), (0.070, 0.040), (0.078, 0.080), (0.072, 0.120), (0.052, 0.158), (0.046, 0.180), (0.052, 0.204), (0.055, 0.210), (0.051, 0.210), (0.043, 0.182), (0.048, 0.156), (0.067, 0.118), (0.073, 0.080), (0.064, 0.042), (0.046, 0.008), (0.0001, 0.007)], m["gm_blue"], e, (0, 0, 0), 72)
        E.tubes(name + "_h", [[tuple(q) for q in SA.catmull([V3((0.048, 0, 0.190)), V3((0.085, 0, 0.196)), V3((0.112, 0, 0.160)), V3((0.104, 0, 0.110)), V3((0.074, 0, 0.082))], 40)]], 0.0085, m["gm_blue"], e, 12)
        o = SA.BY_ball(name + "_l", 0.018, m["gm_blue"], e, 20, 14)
        o.location, o.scale = (-0.052, 0, 0.204), (1.25, 0.9, 0.42)
        E.tubes(name + "_r", [[((0.0535 - 0.0035 * k) * C(a), (0.0535 - 0.0035 * k) * S(a), 0.190 - 0.006 * k) for a in np.linspace(0, 2 * PI, 60)] for k in (0, 1)] + [[(0.0785 * C(a), 0.0785 * S(a), 0.084) for a in np.linspace(0, 2 * PI, 60)]], 0.0013, m["gm_white"], e, 6)
        self.set()

    def set(self, M=None):
        self.e.matrix_world = FAR if M is None else M


def shard(m):
    """A piece of it, as big as a hand is wide: the lip, a bit of the neck, the painted ring. Its middle is the origin, the blue side looks to -Y."""
    rd = random.Random(12)
    O = [(-0.046, 0.036), (-0.015, 0.038), (0.018, 0.038), (0.050, 0.036), (0.043, 0.010), (0.049, -0.012), (0.024, -0.026), (0.010, -0.050), (-0.012, -0.030), (-0.036, -0.036), (-0.036, -0.004), (-0.050, 0.012)]
    P = []
    for k, (a, b) in enumerate(zip(O, O[1:] + O[:1])):           # the broken edges are not straight
        for t in np.linspace(0, 1, 7, endpoint=False):
            w = 0.0 if k < 3 else 0.0016 * (1 if 0 < t else 0)
            P.append((a[0] + (b[0] - a[0]) * t + rd.uniform(-w, w), a[1] + (b[1] - a[1]) * t + rd.uniform(-w, w)))
    e = H.empty("gm_shard")
    R, n = 0.058, len(P)
    f = lambda x, z, d: ((R + d + 0.10 * abs(z - 0.036) ** 1.2) * S(x / R), -(R + d + 0.10 * abs(z - 0.036) ** 1.2) * C(x / R) + R, z)    # noqa: E731
    ks = (1.0, 0.985, 0.90, 0.75, 0.60, 0.45, 0.30, 0.15, 0.03)
    V_ = [f(x * k, z * k, -0.0010 if k == 1.0 else 0.0) for k in ks for x, z in P]
    F = [(r * n + i, (r + 1) * n + i, (r + 1) * n + (i + 1) % n, r * n + (i + 1) % n) for r in range(len(ks) - 1) for i in range(n)] + [tuple(range((len(ks) - 1) * n, len(ks) * n))]
    E.solid("gm_sha", V_, F, m["gm_blue"], e, True)
    B_ = [f(x, z, -0.0010) for x, z in P] + [f(x * 0.98, z * 0.98, -0.0062) for x, z in P] + [f(x * 0.5, z * 0.5, -0.0062) for x, z in P] + [f(0, 0, -0.0062)]
    E.solid("gm_shb_", B_, [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(2) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)], m["gm_clay"], e, False)
    E.tubes("gm_shl", [[f(x, 0.0365, -0.0022) for x in np.linspace(-0.0455, 0.0490, 26)]], 0.0040, m["gm_blue"], e, 12)     # the lip
    E.tubes("gm_shr", [[f(x, 0.0145, 0.0003) for x in np.linspace(-0.0478, 0.0425, 26)], [f(x, 0.0085, 0.0003) for x in np.linspace(-0.0430, 0.0412, 26)]], 0.0010, m["gm_white"], e, 6)
    E.tubes("gm_shd", [[f(x + 0.0050 * C(a), -0.0085 + 0.0062 * S(a), 0.0003) for a in np.linspace(0, 2 * PI, 13)] for x in (-0.024, -0.006, 0.012, 0.030)], 0.0009, m["gm_white"], e, 6)
    e.matrix_world = FAR
    return e


# ---------------------------------------------------------------- the best day
def skyz(r):
    """The cloth sky over the square: its height at that distance from the pole."""
    return HS * math.sqrt(max(0.0, 1 - (r / RS) ** 2)) + 1.1


class Day:
    """A round square with painted houses under a cloth sky with eight ribs. The big red hook in the middle is the handle. set(on, sky)."""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("gm_day")
        e.location.x = WX
        lathe("gm_gr", [(0.0001, 0.0), (12.4, 0.0), (12.42, 0.02)], m["gm_sand"], e, (0, 0, 0), 120)
        lathe("gm_gs", [(12.3, 0.012), (RS + 0.6, 0.012), (RS + 0.7, -0.5)], m["gm_grass"], e, (0, 0, 0), 160, False)
        rd = random.Random(31)
        self.home = None
        n = 15
        for i in range(n):                                      # a ring of houses; a gap at +Y where the street goes to the edge
            a = PI / 2 + 2 * PI * (i + 0.5) / n
            if i in (0, n - 1):
                continue
            w, h, dp = rd.uniform(3.1, 4.0), rd.uniform(3.6, 5.8), 4.2
            R = 15.6
            M = tr((R * C(a), R * S(a), 0)) @ rot(a - PI / 2, 4, "Z")           # its front looks at the pole: local -Y
            if i == 5:
                self.home, w, h = M, 3.9, 4.3
            if i == 9:
                self.school, w, h = M, 5.2, 4.0
            self._house(m, e, M, w, h, dp, i, i == 5, i == 9)
        for a, r, k in ((1.95, 13.6, 1.0), (1.18, 13.4, 1.12), (3.32, 12.9, 0.9), (4.55, 13.0, 1.0), (5.75, 12.8, 1.1), (0.30, 13.0, 0.95), (1.30, 21.5, 1.3), (1.84, 22.0, 1.2)):
            q = H.empty("gm_tree", e)
            q.matrix_local = tr((r * C(a), r * S(a), 0)) @ Matrix.Scale(k, 4)
            lathe("gm_trk", [(0.17, 0.0), (0.12, 0.3), (0.10, 1.7), (0.0001, 1.8)], m["gm_bark"], q, (0, 0, 0), 20)
            SA.BY_ball("gm_cr", 1.15, m["gm_leaf"], q, 48, 32).location = (0, 0, 2.55)
            o = SA.BY_ball("gm_cr2", 0.80, m["gm_leaf2"], q, 40, 26)
            o.location = (-0.30 * C(a) + 0.2, -0.42 * S(a), 2.98)
        # the handle: a pole that nobody asks about
        E.tubes("gm_pole", [[(0, 0, z) for z in np.linspace(2.05, HS + 1.0, 30)]], 0.155, m["gm_steel"], e, 24)
        P = [V3((0, 0, 4.6)), V3((0, 0, 3.4)), V3((0, 0, 2.05))] + [V3((1.05 - 1.05 * C(q), 0, 1.45 - 1.05 * S(q))) for q in np.linspace(0.0, PI * 1.03, 18)]
        E.tubes("gm_hook", [[tuple(q) for q in SA.catmull(P, 90)]], 0.33, m["gm_red"], e, 28)
        SA.BY_ball("gm_hooke", 0.33, m["gm_red"], e, 36, 24).location = P[-1]
        # the sky: eight pieces of cloth
        na, nr = 8 * 10, 26
        V_, F, uv = [], [], []
        for i in range(nr + 1):
            s = i / nr
            for j in range(na + 1):
                a = 2 * PI * j / na
                f = (a / G8) % 1.0
                s_ = s * (1 - 0.060 * 4 * f * (1 - f) * s ** 3)
                ch = C(PI / 8) / C((f - 0.5) * G8)
                t = s_ * PI / 2 * 0.985
                r = RS * S(t) * (1 + (ch - 1) * 0.55)
                V_.append((r * C(a), r * S(a), HS * C(t) + 1.1))
                uv.append((j / na, 1 - 0.93 * s ** 0.92))
        for i in range(nr):
            for j in range(na):
                q = i * (na + 1) + j
                F.append((q, q + na + 1, q + na + 2, q + 1))
        o = self.sky = E.solid("gm_sky", V_, F, m["gm_sky"], e)
        la = o.data.uv_layers.new(name="UVMap")
        for lp in o.data.loops:
            la.data[lp.index].uv = uv[lp.vertex_index]
        o.visible_shadow = False
        R_ = [[(RS * 0.996 * S(t) * C(G8 * k), RS * 0.996 * S(t) * S(G8 * k), HS * 0.994 * C(t) + 1.1) for t in np.linspace(0.02, PI / 2 * 0.985, 40)] for k in range(8)]
        self.rb = E.tubes("gm_sr", R_, 0.070, m["gm_rib"], e, 10)
        self.rb.visible_shadow = False
        for k in range(8):
            SA.BY_ball("gm_stip", 0.36, m["gm_red"], e, 30, 20).location = V3(R_[k][-1]) + V3((0.1 * C(G8 * k), 0.1 * S(G8 * k), -0.10))
        lathe("gm_shub", [(0.0001, 0.0), (0.55, 0.0), (0.75, 0.10), (0.75, 0.30)], m["gm_red"], e, (0, 0, HS + 0.75), 48, False)
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = True

    def _house(self, m, e, M, w, h, dp, i, home, school):
        q = H.empty("gm_hs", e)
        q.matrix_local = M
        wall, roof = m[f"gm_w{(i * 3 + 1) % 7}"], m[f"gm_r{(i * 2 + 1) % 4}"]
        bx("gm_hw", (0, dp / 2, h / 2), (w, dp, h), wall, q, 0.0)
        o, t = 0.26, w * 0.72
        V_ = [(-w / 2 - o, -o, h), (w / 2 + o, -o, h), (w / 2 + o, dp + o, h), (-w / 2 - o, dp + o, h), (0, dp * 0.42, h + t), (0, dp * 0.58, h + t)]
        E.solid("gm_hr", V_, [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (3, 2, 1, 0)], roof, q, False)
        bx("gm_hc", (w * 0.26, dp * 0.45, h + t * 0.62), (0.42, 0.42, t * 0.75), m["gm_white"], q, 0.0)
        X, Y = [], []
        fl = int((h - 0.5) // 1.75) + 1
        for k in range(fl):
            for s in (-1, 1):
                if k == 0 and (home and s > 0 or school):
                    continue
                c = (s * w * 0.27, 0, 1.45 + 1.70 * k)
                if c[2] + 0.6 > h:
                    continue
                X.append((tr((c[0], -0.02, c[2])), (0.92, 0.06, 1.10)))
                for a in (-1, 1):
                    for b in (-1, 1):
                        Y.append((tr((c[0] + a * 0.19, -0.056, c[2] + b * 0.235)), (0.32, 0.02, 0.41)))
        dw, dh = (1.7, 2.35) if school else (0.96, 2.05)
        if not home:
            bx("gm_hd", (0, -0.03, dh / 2), (dw, 0.08, dh), m["gm_white"], q, 0.0)
            bx("gm_hd2", (0, -0.075, dh / 2 - 0.05), (dw - 0.22, 0.03, dh - 0.12), roof, q, 0.0)
        BZ.boxes("gm_hx", X, m["gm_white"], q), BZ.boxes("gm_hy", Y, m["gm_pane"], q)
        if school:
            import car as K
            bx("gm_sg", (0, -0.10, 2.92), (3.3, 0.08, 0.62), m["gm_white"], q, 0.0)
            K.text("gm_sgt", "SCHOOL", 0.52, m["gm_ink"], (0, -0.150, 2.92), (PI / 2, 0, 0), q, 0.004)
            g = self.sign = H.empty("gm_cl", q)
            g.location = (0, -0.16, 1.62)
            bx("gm_clb", (0, 0, -0.26), (1.06, 0.03, 0.44), m["gm_yel"], g, 0.0)
            K.text("gm_clt", "CLOSED", 0.235, m["gm_ink"], (0, -0.019, -0.26), (PI / 2, 0, 0), g, 0.004)
            E.tubes("gm_cls", [[(-0.40, 0, -0.05), (0, 0.02, 0.12), (0.40, 0, -0.05)]], 0.010, m["gm_ink"], g, 8)
            bx("gm_bell", (0, dp * 0.42, h + t + 0.30), (0.9, 0.9, 0.9), m["gm_white"], q, 0.0)
        if home:                                                # my own front door stands open, and on the sill is the jug
            d = self.hdoor = H.empty("gm_hdo", q)
            bx("gm_hol", (-w * 0.02, 0.010, 1.03), (0.98, 0.06, 2.06), m["gm_void"], q, 0.0)
            for s in (-1, 1):
                bx("gm_hfr", (-w * 0.02 + s * 0.54, -0.04, 1.06), (0.12, 0.08, 2.16), m["gm_white"], q, 0.0)
            bx("gm_hft", (-w * 0.02, -0.042, 2.16), (1.20, 0.084, 0.13), m["gm_white"], q, 0.0)
            d.matrix_local = tr((-w * 0.02 - 0.48, -0.07, 0.01)) @ rot(-1.9, 4, "Z")
            bx("gm_hdl", (0.48, 0, 1.01), (0.95, 0.05, 2.02), roof, d, 0.0)
            c = (w * 0.31, 0, 1.45)
            bx("gm_hwf", (c[0], -0.02, c[2]), (0.98, 0.06, 1.14), m["gm_white"], q, 0.0)
            for a in (-1, 1):
                for b in (-1, 1):
                    bx("gm_hwp", (c[0] + a * 0.20, -0.056, c[2] + b * 0.245), (0.34, 0.02, 0.43), m["gm_pane"], q, 0.0)
            bx("gm_hsl", (c[0], -0.17, c[2] - 0.60), (1.16, 0.34, 0.07), m["gm_white"], q, 0.0)
            self.sill = tr((WX, 0, 0)) @ M @ tr((c[0] - 0.05, -0.19, c[2] - 0.565))

    def set(self, on=False, sky=0.85, rib=0.85, sign=0.0):
        if on != self.v:
            show(self.all, on)
            self.v = on
        self.m["_sky"].default_value, self.m["_rib"].default_value = sky, rib
        self.sign.rotation_euler.y = sign


class Asleep:
    """Me, as I look from in there: enormous, in the dark, asleep. set(head at, breath)."""
    K = 95.0

    def __init__(self, m):
        p = self.p = me_(m, "gib", self.K)
        BC.legs(p, False)
        self.pil = SA.BY_ball("gm_bpl", 1.0, m["bi_sheet"], None, 64, 44)
        self.o = [o for o in p.objs()] + [self.pil]
        self.set()

    def set(self, at=None, breath=0.0):
        p, K = self.p, self.K
        if at is None:
            p.stand(0, 0, 0, -900), setattr(self.pil, "matrix_world", tr((0, 0, -900)))
            return
        a = -0.62
        z = 1.433 * K
        p.stand(at[0], at[1] + z * S(a), 0.0, at[2] - z * C(a) + 0.35 * breath, lean=a, nod=0.10, tilt=0.16, head=0.12, face=dict(lids=0.0, smile=0.22, jaw=0.02 + 0.03 * breath, gaze=(0, 0)))
        self.pil.matrix_world = tr((at[0], at[1] + 11.0, at[2] - 2.0)) @ rot(0.35, 4, "X") @ Matrix.Diagonal((23.0, 6.0, 15.0, 1))


# ---------------------------------------------------------------- the people
def me_(m, name="rib", k=0.80):
    """Me: fair curls, pyjamas like toothpaste, bare feet in soft slippers of the same stuff."""
    real = VI.VA.Head
    VI.VA.Head = lambda nm, mm, par, hr, st, iris, cu: real(nm, mm, par, hr, "boy", iris, True)
    try:
        p = VI._kid(m, name, k, "bz_sk", "bz_hd", "bz_nl", "bz_grn", "bz_hair3", "gm_pyj", "gm_pyjd", "gm_pyj", False)
    finally:
        VI.VA.Head = real
    VI._dress(p, m, "gm_pyj", BC.PYJ, "gm_pyjd", 0.0, 0.0, 1.05)
    lathe(name + "_nb", [(0.060, 1.298), (0.070, 1.302), (0.072, 1.318), (0.062, 1.324)], m["gm_pyjd"], p.g.root, (0, 0.002, 0), 48, False)
    for i in range(4):
        SA.BY_ball(name + "_bt", 0.0085, m["gm_btn"], p.g.root, 16, 12).location = (0, -0.146 + 0.012 * (i == 0), 1.215 - 0.105 * i)
    SK.benchlegs(p, m, "gm_pyj")
    HC.kneel(p, m, "gm_pyj", "gm_pyjd")
    return p


def sleeve(m, name, s):
    """His arm, close by."""
    import wadi as WD
    return WD.Sleeve(name, dict(m, boyskin=m["gm_sk"], nnail=m["gm_nl"], pyj=m["gm_coat"], pyja=m["gm_coat"], band_=m["gm_coatd"]), s)


def eater_(m):
    """Whoever sits at our table: all of me, except the socks."""
    p = me_(dict(m, gm_pyjd=m["gm_pyjd"]), "eat")
    for o in list(p.objs()):
        if o.name.startswith("h_snk"):
            o.data.materials.clear(), o.data.materials.append(m["gm_sock"])
    return p


def mom_(m):
    f = dict(m, ti_sk=m["bz_sk"], ti_hd=m["bz_hd"], ti_nl=m["bz_nl"])
    return TG._mama(f, "gm_mom", "bz_hair3")


def bed_(m):
    return BC.Bed(dict(m, bi_quilt=m["gm_quilt"]))

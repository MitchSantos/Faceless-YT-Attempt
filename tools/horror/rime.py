"""EP96: a small town by the sea after a night of snow. One line of little hoof prints goes over every roof. Only our roof has no snow on it, and it is warm.
Our house stands at the end of the street: its front in the plane y = 0 looking down -Y, x -3.8..3.8, the ridge along X at y 3.2. The street runs y -6..-70 between two rows of gables. Metres.
Terracotta red belongs to what lies on our roof (tiles, "drainpipe"); every other roof is white. The walker is frightened, nothing more: ears laid back, no horns."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import barbe as A
import bazyl as BA
import bengal as B
import birch as BI
import biscuit as BC
import breizh as BZ
import detail as D
import eire as E
import gott as GT
import gumnut as GN
import hag as H
import marche as MC
import salar as SA
import skogs as SK
import station as Q
import tangren as TG
import umi as U
import varde as VD
import village as V
import vitrine as VI

fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
tr, rot = Matrix.Translation, Matrix.Rotation
PI, S, C = math.pi, math.sin, math.cos
FAR = tr((0, 0, -300))
W, DP, EZ, RY, RZ = 3.8, 6.4, 4.6, 3.2, 7.4                     # our house: half width, depth, eaves, ridge
ROWX, PITCH, FIRST, CW, CD, CE, CR = 6.5, 6.6, -10.5, 3.0, 6.5, 4.2, 2.7   # the rows: front at x, one house every PITCH, half width, depth, eaves, rise
TX = 9.4                                                        # the line of prints over the right-hand row
PIPE, TAIL = -3.52, 3.55
FX = 400.0                                                      # the field with the haystack
WX = 460.0                                                      # the garden wall with the pipe


# ---------------------------------------------------------------- materials
def mats():
    m = BC.mats()
    n, g = D.mat, Q.gloss
    air = lambda q, k=0.0062, most=0.94: BI.air(q, k, most)    # noqa: E731
    m["ri_snow"] = air(n("ri_snow", (0.600, 0.640, 0.720), 0.8, (0.530, 0.580, 0.680), 0.8, 0.25))
    m["ri_cap"] = air(n("ri_cap", (0.620, 0.650, 0.720), 0.8, (0.550, 0.590, 0.680), 2.2, 0.20))
    m["ri_near"] = n("ri_near", (0.600, 0.640, 0.720), 0.8, (0.550, 0.595, 0.690), 9.0, 0.35)
    m["ri_dentm"] = pressed(n("ri_dentm", (0.600, 0.640, 0.720), 0.8, (0.550, 0.595, 0.690), 9.0, 0.35))
    for k, c in (("0", (0.170, 0.290, 0.360)), ("1", (0.215, 0.360, 0.300)), ("2", (0.520, 0.440, 0.290)), ("3", (0.300, 0.270, 0.390))):
        d = tuple(q * 0.80 for q in c)
        m["ri_w" + k] = air(n("ri_w" + k, c, 0.9, d, 1.6, 0.12))
        m["ri_f" + k] = air(frost(n("ri_f" + k, c, 0.9, d, 1.6, 0.12)))
    m["ri_ours"] = air(n("ri_ours", (0.560, 0.500, 0.390), 0.9, (0.480, 0.420, 0.320), 1.4, 0.16))
    m["ri_stone"] = air(n("ri_stone", (0.150, 0.145, 0.150), 0.9, (0.085, 0.085, 0.095), 3.4, 0.55))
    m["ri_white"] = air(n("ri_white", (0.560, 0.545, 0.500), 0.6, (0.500, 0.485, 0.440), 6, 0.05))
    m["ri_door"] = air(n("ri_door", (0.018, 0.090, 0.110), 0.45, (0.014, 0.070, 0.088), 7, 0.08))
    m["ri_doorb"] = air(n("ri_doorb", (0.060, 0.050, 0.120), 0.5, (0.045, 0.038, 0.095), 7, 0.08))
    m["ri_brick"] = air(n("ri_brick", (0.150, 0.118, 0.100), 0.9, (0.095, 0.076, 0.068), 8, 0.4))
    m["ri_pot"] = air(n("ri_pot", (0.200, 0.170, 0.135), 0.8, (0.150, 0.125, 0.100), 9, 0.1))
    m["ri_wood"] = U._wood("ri_wood", (0.190, 0.125, 0.075), (0.105, 0.066, 0.040), "z", 3.0, 0.3)
    m["ri_zinc"] = g(n("ri_zinc", (0.170, 0.185, 0.200), 0.5, (0.120, 0.132, 0.146), 12, 0.15), 0.45, 0.5)
    m["ri_pane"] = air(g(n("ri_pane", (0.030, 0.042, 0.060), 0.12), 0.10, 0.6))
    m["ri_lit"], q = V.emit("ri_lit", (1.0, 0.56, 0.20), 1.0)
    m["_lit"] = q.inputs["Emission Strength"]
    m["ri_glass"], m["_glass"] = Q.pane("ri_glass", 0.07)
    m["ri_dark"] = n("ri_dark", (0.006, 0.007, 0.010), 0.95)
    m["ri_sea"] = air(g(n("ri_sea", (0.050, 0.150, 0.240), 0.35, (0.030, 0.110, 0.200), 0.06, 0.25), 0.34, 0.4), 0.0014, 0.8)
    m["ri_hill"] = BI.air(n("ri_hill", (0.420, 0.480, 0.600), 0.9, (0.300, 0.360, 0.500), 0.03, 0.2), 0.0030, 0.86)
    m["ri_print"] = GN.tonemat("ri_print", 0.9, 0.1)
    BI.air(m["ri_print"], 0.0062, 0.94)
    m["ri_tile"] = GN.tonemat("ri_tile", 0.62, 0.28)            # the one on the roof
    m["ri_tile2"] = m["ri_tile"]
    m["ri_skin"] = n("ri_skin", (0.060, 0.016, 0.010), 0.7, (0.036, 0.010, 0.007), 14, 0.3)
    m["ri_eye"], m["_eye"] = eyeball()
    m["ri_hay"] = n("ri_hay", (0.420, 0.320, 0.150), 0.95, (0.240, 0.175, 0.075), 16, 0.6)
    m["ri_straw"] = n("ri_straw", (0.560, 0.450, 0.235), 0.9, (0.420, 0.320, 0.150), 40)
    m["ri_clay"] = g(n("ri_clay", (0.170, 0.150, 0.130), 0.35, (0.110, 0.098, 0.088), 16, 0.15), 0.32, 0.4)
    m["ri_fir"] = BI.air(GT.snowy(n("ri_fir", (0.014, 0.034, 0.034), 1.0, (0.008, 0.020, 0.022), 5, 0.8), 0.20, 0.56, (0.540, 0.580, 0.670)), 0.0075, 0.94)
    # the walker
    m["ri_fur"] = GN.furmat("ri_fur", 0.35)
    m["ri_hoof"] = g(n("ri_hoof", (0.016, 0.017, 0.022), 0.35, (0.030, 0.030, 0.036), 30, 0.1), 0.35, 0.45)
    m["ri_seye"] = g(n("ri_seye", (0.010, 0.008, 0.010), 0.06), 0.05, 0.7)
    # the people
    m["ri_green"], m["ri_greend"] = n("ri_green", (0.022, 0.105, 0.052), 0.95, (0.016, 0.082, 0.040), 230, 0.3), n("ri_greend", (0.014, 0.070, 0.036), 0.95)
    m["ri_viol"], m["ri_viold"] = n("ri_viol", (0.105, 0.085, 0.270), 0.95, (0.082, 0.066, 0.220), 230, 0.3), n("ri_viold", (0.066, 0.052, 0.180), 0.95)
    m["ri_cream"] = VD.stripes("ri_cream", ((0.560, 0.500, 0.380), (0.500, 0.440, 0.330)), 0.018, "Z", 0.7, 0.001)
    m["ri_wool"], m["ri_woolw"] = VD.stripes("ri_wool", ((0.125, 0.100, 0.310), (0.100, 0.080, 0.260)), 0.018, "Z", 0.7, 0.001), n("ri_woolw", (0.620, 0.600, 0.560), 1.0)
    m["ri_mitt"], m["ri_mittv"] = n("ri_mitt", (0.050, 0.175, 0.105), 1.0, (0.036, 0.135, 0.080), 300, 0.6), n("ri_mittv", (0.100, 0.080, 0.260), 1.0, (0.076, 0.060, 0.200), 300, 0.6)
    m["ri_navy"], m["ri_navyd"] = n("ri_navy", (0.020, 0.034, 0.078), 0.95, (0.014, 0.025, 0.060), 220, 0.3), n("ri_navyd", (0.010, 0.017, 0.042), 0.95)
    m["ri_brass"] = BI._metal(n("ri_brass", (0.700, 0.460, 0.160), 0.28), 1.0)
    m["ri_flake"] = n("ri_flake", (0.800, 0.840, 0.900), 0.9)
    m["ri_smoke"], m["_smoke"], m["_smokew"], m["_smokec"] = smokemat()
    return m


def pressed(m):
    """Snow that gets blue and dark where the attribute "deep" says it has been trodden down."""
    nt = m.node_tree
    p, at, mx = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMixRGB")
    at.attribute_name = "deep"
    nt.links.new(p.inputs["Base Color"].links[0].from_socket, mx.inputs["Color1"])
    mx.inputs["Color2"].default_value = (0.030, 0.050, 0.110, 1)
    nt.links.new(at.outputs["Fac"], mx.inputs["Fac"]), nt.links.new(mx.outputs[0], p.inputs["Base Color"])
    al = nt.nodes.new("ShaderNodeAttribute")
    al.attribute_name = "fade"
    nt.links.new(al.outputs["Fac"], p.inputs["Alpha"])          # its edge melts into the street
    return m


def frost(m):
    """Snow the wind has blown against a wall: thick in the middle, torn at the edges (world coordinates)."""
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    tc, no, mr, mx = N("NewGeometry"), N("TexNoise"), N("MapRange"), N("MixRGB")
    ln(tc.outputs["Position"], no.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 0.75, 6
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.36, 0.47
    ln(no.outputs["Fac"], mr.inputs["Value"]), ln(mr.outputs[0], mx.inputs["Fac"])
    b = p.inputs["Base Color"]
    if b.is_linked:
        ln(b.links[0].from_socket, mx.inputs["Color1"])
    else:
        mx.inputs["Color1"].default_value = b.default_value
    mx.inputs["Color2"].default_value = (0.600, 0.635, 0.715, 1)
    ln(mx.outputs[0], b)
    return m


def eyeball():
    """Amber, with an upright slit. The object is a unit ball; sockets: slit (half width), gx, gz (where it looks), glow."""
    m = bpy.data.materials.new("ri_eye")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new

    def math_(op, a, b=0.0, c=None):
        q = N("Math")
        q.operation = op
        for i, v in enumerate((a, b) if c is None else (a, b, c)):
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                ln(v, q.inputs[i])
        return q.outputs[0]

    def val(v):
        q = N("Value")
        q.outputs[0].default_value = v
        return q.outputs[0]

    def step(a, lo, hi):
        q = N("MapRange")
        q.interpolation_type = "SMOOTHSTEP"
        ln(a, q.inputs["Value"])
        q.inputs["From Min"].default_value, q.inputs["From Max"].default_value = lo, hi
        return q.outputs[0]

    def mix(f, a, b):
        q = N("MixRGB")
        ln(f, q.inputs["Fac"])
        for i, v in ((1, a), (2, b)):
            if isinstance(v, tuple):
                q.inputs[i].default_value = (*v, 1)
            else:
                ln(v, q.inputs[i])
        return q.outputs[0]
    slit, gx, gz, glow = val(0.10), val(0.0), val(0.0), val(0.0)
    tc, sx = N("TexCoord"), N("SeparateXYZ")
    ln(tc.outputs["Object"], sx.inputs[0])
    x, z = math_("SUBTRACT", math_("MULTIPLY", sx.outputs["X"], 1.75), gx), math_("SUBTRACT", sx.outputs["Z"], gz)
    r = math_("SQRT", math_("ADD", math_("MULTIPLY", x, x), math_("MULTIPLY", z, z)))
    an = math_("ARCTAN2", z, x)
    cb, no = N("CombineXYZ"), N("TexNoise")
    ln(math_("MULTIPLY", an, 7.0), cb.inputs["X"]), ln(math_("MULTIPLY", r, 1.3), cb.inputs["Y"])
    ln(cb.outputs[0], no.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 2.0, 4
    amber = mix(step(no.outputs["Fac"], 0.35, 0.68), (0.80, 0.32, 0.020), (0.95, 0.58, 0.070))
    amber = mix(step(r, 0.52, 0.86), amber, (0.26, 0.070, 0.008))
    ball = mix(step(r, 0.84, 0.90), amber, (0.120, 0.034, 0.012))
    wz = math_("MULTIPLY", slit, math_("SUBTRACT", 1.0, math_("POWER", math_("MINIMUM", 1.0, math_("ABSOLUTE", math_("DIVIDE", z, 0.70))), 2.0)))
    inside = step(math_("SUBTRACT", wz, math_("ABSOLUTE", x)), -0.006, 0.020)
    col = mix(inside, ball, (0.004, 0.003, 0.003))
    ln(col, p.inputs["Base Color"]), ln(col, p.inputs["Emission Color"]), ln(glow, p.inputs["Emission Strength"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.09, 0.6
    return m, dict(slit=slit, gx=gx, gz=gz, glow=glow)


def smokemat():
    """Smoke that stands straight up over a chimney: cards with u across (0..1), v up (0..1). Sockets: how much, how far it has climbed, colour."""
    m = bpy.data.materials.new("ri_smoke")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new

    def math_(op, a, b=0.0):
        q = N("Math")
        q.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                ln(v, q.inputs[i])
        return q.outputs[0]
    uv, sx, no, cb, k, w, t, e, mx, o = N("UVMap"), N("SeparateXYZ"), N("TexNoise"), N("CombineXYZ"), N("Value"), N("Value"), N("BsdfTransparent"), N("Emission"), N("MixShader"), N("OutputMaterial")
    ob = N("ObjectInfo")
    ge, sp = N("NewGeometry"), N("SeparateXYZ")
    del ob
    ln(ge.outputs["Position"], sp.inputs[0])
    ln(uv.outputs["UV"], sx.inputs[0])
    ln(math_("ADD", math_("MULTIPLY", sx.outputs["X"], 1.1), math_("MULTIPLY", sp.outputs["Y"], 3.1)), cb.inputs["X"]), ln(math_("SUBTRACT", math_("MULTIPLY", sx.outputs["Y"], 4.2), w.outputs[0]), cb.inputs["Y"])
    ln(cb.outputs[0], no.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.6, 4
    side = math_("MULTIPLY", math_("ABSOLUTE", math_("SUBTRACT", sx.outputs["X"], 0.5)), 2.0)
    edge = math_("SUBTRACT", 1.0, math_("MULTIPLY", side, side))
    up = math_("MULTIPLY", math_("MINIMUM", 1.0, math_("MULTIPLY", sx.outputs["Y"], 14.0)), math_("SUBTRACT", 1.0, sx.outputs["Y"]))
    nz = N("MapRange")
    nz.inputs["From Min"].default_value, nz.inputs["From Max"].default_value = 0.30, 0.66
    ln(no.outputs["Fac"], nz.inputs["Value"])
    a = math_("MULTIPLY", math_("MULTIPLY", math_("MULTIPLY", edge, up), nz.outputs[0]), k.outputs[0])
    k.outputs[0].default_value = 0.6
    ln(a, mx.inputs[0]), ln(t.outputs[0], mx.inputs[1]), ln(e.outputs[0], mx.inputs[2]), ln(mx.outputs[0], o.inputs["Surface"])
    return m, k.outputs[0], w.outputs[0], e.inputs["Color"]


# ---------------------------------------------------------------- prints
def hoof(k=22):
    """Outline of one little hoof (x, y), the toe toward +Y, about 7 cm by 10, a notch at the heel. Never cloven."""
    P = []
    for i in range(k):
        a = 2 * PI * i / k - PI / 2
        y = 0.050 * S(a)
        w = 0.036 * (1 + 0.10 * S(a))
        P.append((w * C(a), y + 0.020 * math.exp(-(((a + PI / 2 + PI) % (2 * PI) - PI) / 0.42) ** 2)))
    return np.array(P)


class Hoofs:
    """The line. set([(matrix, size)...], shown): each print lies in the plane of its matrix (z out of the snow, the toe toward +Y). A rim of pushed-up snow and a blue hollow."""

    def __init__(self, m, n=260, name="ri_hoofs"):
        o = hoof()
        k = self.k = len(o)
        R = [(1.42, 0.000), (1.20, 0.011), (1.02, 0.010), (0.94, 0.004), (0.80, 0.003)]
        T = [(0.600, 0.640, 0.720), (0.650, 0.690, 0.760), (0.420, 0.480, 0.620), (0.070, 0.110, 0.230), (0.050, 0.080, 0.180)]
        v = [(x * s, y * s, z) for s, z in R for x, y in o] + [(0, -0.005, 0.003)]
        c = [t for t in T for _ in range(k)] + [(0.045, 0.070, 0.165)]
        f = [(r * k + i, r * k + (i + 1) % k, (r + 1) * k + (i + 1) % k, (r + 1) * k + i) for r in range(len(R) - 1) for i in range(k)]
        e = (len(R) - 1) * k
        f += [(e + i, e + (i + 1) % k, len(v) - 1, len(v) - 1) for i in range(k)]
        self.p, self.n, q = np.array(v, float), n, len(v)
        F = (np.array(f)[None] + q * np.arange(n)[:, None, None]).reshape(-1, 4)
        vs = np.tile(self.p, (n, 1))
        me = bpy.data.meshes.new(name)
        me.from_pydata(vs.tolist(), [], [tuple(dict.fromkeys(t)) for t in F.tolist()])
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        me.materials.append(m["ri_print"])
        a = me.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate([np.tile(np.array(c), (n, 1)), np.ones((n * q, 1))], 1).astype(np.float32).ravel())
        self.o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(self.o)
        self.set()

    def set(self, items=()):
        self.o.hide_render = self.o.hide_viewport = not items
        if not items:
            return
        q = len(self.p)
        V_ = np.full((self.n, q, 3), -400.0)
        for i, (M, s) in enumerate(items[:self.n]):
            a = np.array(M)
            V_[i] = (self.p * s) @ a[:3, :3].T + a[:3, 3]
        self.o.data.vertices.foreach_set("co", V_.astype(np.float32).ravel()), self.o.data.update()


def on(p, f, n):
    """Matrix of a print at p, the toe toward f, on ground with normal n."""
    n = V3(n).normalized()
    f = (V3(f) - n * V3(f).dot(n)).normalized()
    return tr(p) @ Matrix((f.cross(n), f, n)).transposed().to_4x4()


class Dent:
    """A patch of deep snow with real hollows. set(M, [(x, y, turn, size, depth)...]): own frame, z up. Lies on the ground and thins out at its edge."""

    def __init__(self, m, name="ri_dent", hx=0.80, hy=0.95, step=0.0085, tall=0.046, seed=3, mat="ri_dentm"):
        nx, ny = int(2 * hx / step) + 1, int(2 * hy / step) + 1
        X, Y = np.meshgrid(np.linspace(-hx, hx, nx), np.linspace(-hy, hy, ny))
        g = np.random.default_rng(seed)
        Z = np.zeros_like(X)
        for _ in range(26):
            a, w, p, s = g.uniform(0, 2 * PI), g.uniform(3, 26), g.uniform(0, 6), g.uniform(0.5, 1.0)
            Z += s * 0.0085 / (1 + 0.14 * w) * np.sin(w * (X * C(a) + Y * S(a)) + p)
        r = np.maximum(np.abs(X) / hx, np.abs(Y) / hy)
        r = np.maximum(r, ((np.abs(X) / hx) ** 3 + (np.abs(Y) / hy) ** 3) ** (1 / 3))
        self.fade = 1 - sm((r - 0.42) / 0.57)
        self.X, self.Y, self.Z0, self.tall = X, Y, (Z + tall) * self.fade - 0.010 * (1 - sm((1 - r) / 0.12)), tall
        self.o = SA.gridfast(name, X, Y, self.Z0, m[mat], dict(deep=np.zeros_like(X), fade=np.clip(1 - sm((r - 0.30) / 0.60), 0, 1)))
        self.o.visible_shadow = False
        self.hide()

    def hide(self):
        self.o.matrix_world = FAR

    def set(self, M, prints=()):
        Z, K = self.Z0.copy(), np.zeros_like(self.X)
        for x, y, a, s, d in prints:
            if d <= 0.0005:
                continue
            u, v = (self.X - x) / s, (self.Y - y) / s
            u, v = u * C(a) + v * S(a), -u * S(a) + v * C(a)
            w = 0.036 * (1 + 0.10 * np.clip(v / 0.05, -1, 1))
            r = np.sqrt((u / w) ** 2 + (v / 0.050) ** 2)
            notch = np.exp(-((u / 0.011) ** 2)) * sm((-v - 0.026) / 0.012)
            deep = (1 - sm((r - 0.82) / 0.26)) * (1 - 0.75 * notch)
            tilt = 1 + 0.45 * np.clip(v / 0.05, -1, 1)           # the toe goes deeper: it walks on tiptoe
            rim = np.exp(-(((r - 1.30) / 0.17) ** 2)) * 0.22
            Z += (-deep * tilt * d + rim * d) * self.fade
            K = np.maximum(K, (1 - sm((r - 0.84) / 0.20)) * (1 - 0.85 * notch) * min(1.0, 0.30 + d / 0.036))
        Z = np.where(K > 0, np.maximum(Z, 0.007 + 0.004 * (1 - K)), Z)    # never through the street below
        c = np.stack([self.X, self.Y, np.maximum(Z, -0.02)], -1).astype(np.float32)
        self.o.data.vertices.foreach_set("co", c.ravel()), self.o.data.attributes["deep"].data.foreach_set("value", K.astype(np.float32).ravel()), self.o.data.update()
        self.o.matrix_world = M


# ---------------------------------------------------------------- snow and houses
def ground(x, y):
    """Height of the snow in and around the town (arrays or numbers)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = 0.030 * np.sin(x * 0.83 + 1.3) * np.sin(y * 0.61) + 0.022 * np.sin(x * 1.9 + y * 0.7) + 0.05 * np.sin(x * 0.21) * np.sin(y * 0.17 + 2)
    z = z * (1 - 0.6 * np.exp(-(((np.abs(x) - 3.0) / 2.5) ** 2)))
    row = (y < -5.5) & (y > -72)
    z = z + np.where(row, 0.20 * np.exp(-(((np.abs(x) - 6.35) / 0.55) ** 2)), 0)
    z = z - 14.6 * sm((y - 20) / 46) - 0.6 * sm((np.abs(x) - 45) / 40)
    return z


def land(m, par):
    g = lambda a, b, s: np.arange(a, b, s)    # noqa: E731
    xs = np.concatenate([g(-150, -40, 5), g(-40, -14, 1.3), g(-14, 14, 0.30), g(14, 40, 1.3), g(40, 151, 5)])
    ys = np.concatenate([g(-190, -80, 6), g(-80, 14, 0.42), g(14, 70, 1.6), [70.0, 74.0]])
    X, Y = np.meshgrid(xs, ys)
    q = SA.gridfast("ri_land", X, Y, ground(X, Y), m["ri_snow"])
    q.parent = par
    Q.plane("ri_seap", -900, 900, 40, 1400, -13.6, m["ri_sea"], 2, 2, par, 1)
    r = random.Random(4)                                        # hills beyond the bay, and behind the town
    for i, (x, y, a, b, h) in enumerate(((-420, 900, 300, 90, 95), (-90, 1080, 260, 80, 60), (330, 960, 340, 90, 120), (620, 700, 240, 120, 80), (-640, 620, 260, 120, 110), (-240, -420, 260, 110, 70), (260, -460, 300, 110, 90))):
        n = 60
        X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n))
        R = np.sqrt(X * X + Y * Y)
        Z = h * np.maximum(0, 1 - R) ** 1.3 * (1 + 0.35 * np.sin(5 * X + i) * np.sin(4 * Y + 2 * i)) - 18
        SA.gridfast("ri_hills", x + a * X, y + b * Y, Z, m["ri_hill"]).parent = par
    del r


def capring(L, x0, x1, th, r=0.16, nx=30, seed=1, wob=0.025):
    """A slab of snow over a line L [(y, z)] (the roof in section), from x0 to x1: rounded at all its edges. Returns vertices and faces."""
    L = [V3((0, a, b)) for a, b in L]
    d = [0.0]
    for a, b in zip(L, L[1:]):
        d.append(d[-1] + (b - a).length)
    T = d[-1]
    us = np.concatenate([r * (1 - np.cos(np.linspace(0, PI / 2, 6))), np.linspace(r, T - r, 26)[1:-1], T - r * (1 - np.cos(np.linspace(PI / 2, 0, 6)))])
    P, N = [], []
    for u in us:
        i = max(0, min(len(L) - 2, int(np.searchsorted(d, u, "right")) - 1))
        t = (u - d[i]) / (d[i + 1] - d[i])
        P.append(L[i].lerp(L[i + 1], t))
        nn = V3((0, 0, 0))                                      # the normal, turned softly over the ridge
        for j in range(len(L) - 1):
            q = (L[j + 1] - L[j]).normalized()
            w = math.exp(-(max(0.0, d[j] - u, u - d[j + 1]) / 0.22) ** 2)
            nn += V3((0, -q.z, q.y)) * w
        N.append(nn.normalized())
    xs = np.concatenate([x0 + r * (1 - np.cos(np.linspace(0, PI / 2, 5))), np.linspace(x0 + r, x1 - r, nx)[1:-1], x1 - r * (1 - np.cos(np.linspace(PI / 2, 0, 5)))])
    ed = lambda q, a, b: math.sqrt(max(0.0, 1 - (1 - min(1.0, max(0.0, min(q - a, b - q) / r))) ** 2))    # noqa: E731
    v, k = [], len(us)
    for x in xs:
        for u, p, n in zip(us, P, N):
            h = th * ed(x, x0, x1) * ed(u, 0, T) * (1 + wob * 6 * (noise.noise((x * 0.7, u * 0.7, seed * 3.1))))
            v.append(tuple(V3((x, 0, 0)) + p + n * (h + 0.004)))
    b0 = len(v)
    for x in xs:
        for p in P:
            v.append((x, p.y, p.z))
    f = []
    for a in range(len(xs) - 1):
        for b in range(k - 1):
            i = a * k + b
            f.append((i, i + k, i + k + 1, i + 1)), f.append((b0 + i, b0 + i + 1, b0 + i + k + 1, b0 + i + k))
    return v, f


def capat(L, th, u):
    """Point and normal on top of such a slab, u metres along the line L (no wobble)."""
    d = 0.0
    for a, b in zip(L, L[1:]):
        a, b = V3((0, *a)), V3((0, *b))
        q = (b - a).length
        if u <= d + q or (a, b) == (V3((0, *L[-2])), V3((0, *L[-1]))):
            t = (b - a) / q
            n = V3((0, -t.z, t.y))
            return a + t * (u - d) + n * th, n, t
        d += q


CROOF = [(-CW - 0.36, CE - 0.324), (0.0, CE + CR), (CW + 0.36, CE - 0.324)]
CTH = 0.30
KIND = ((11, "0", "a"), (12, "1", "c"), (13, "2", "ab"), (14, "3", "d"), (16, "2", ""))
RIGHT = (0, 3, 1, 2)                                            # which kind stands where in the right-hand row


def cottage(m, seed, wall, lit=()):
    """One house of the rows. Own frame: the gable end toward the street in the plane x = 0 looking down -X, y -3..3, depth to x = CD. Returns the objects."""
    r = random.Random(seed)
    e = H.empty("ct", None)
    out = []
    keep = lambda o: (out.append(o), setattr(o, "parent", e))[0]    # noqa: E731
    P = [(-CW, 0), (CW, 0), (CW, CE), (0, CE + CR), (-CW, CE)]
    v = [(x, y, z) for x in (0.0, CD) for y, z in P]
    keep(E.solid("ct_wall", v, [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)], m["ri_w" + wall], None, False))
    keep(E.solid("ct_side", v, [(0, 5, 9, 4), (1, 2, 7, 6)], m["ri_f" + wall], None, False))
    n = V3((0, -CR, CW)).normalized()
    ln = math.hypot(CW + 0.36, CR + 0.324)
    a = math.atan2(CR, CW)
    keep(BZ.boxes("ct_roof", [(tr((CD / 2, s * (CW + 0.36) / 2, CE + CR - (CR + 0.324) / 2)) @ rot(-s * a, 4, "X") @ tr((0, 0, -0.045)), (CD + 0.60, ln + 0.02, 0.09)) for s in (-1, 1)], m["ri_stone"]))
    v, f = capring(CROOF, -0.34, CD + 0.34, CTH, seed=seed)
    keep(E.solid("ct_snow", v, f, m["ri_cap"]))
    F_, G_, L_, S_, D_, K_ = [], [], [], [], [], []

    def window(y, z, w, h, on_, face=0):
        X = (lambda x, yy, zz: (x, yy, zz)) if not face else (lambda x, yy, zz: (yy, x * face, zz))
        sz = (lambda a_, b_, c_: (a_, b_, c_)) if not face else (lambda a_, b_, c_: (b_, a_, c_))
        o0 = 0.0 if not face else CW
        q = (lambda x: x) if not face else (lambda x: o0 - x)
        (L_ if on_ else G_).append((tr(X(q(-0.012), y, z)), sz(0.03, w, h)))
        for s in (-1, 0, 1):
            F_.append((tr(X(q(-0.035), y + s * (w / 2 if s else 0), z)), sz(0.07 if s else 0.05, 0.08 if s else 0.04, h + 0.08)))
        for s in (-1, 0.15, 1):
            F_.append((tr(X(q(-0.034), y, z + s * h / 2)), sz(0.068 if abs(s) == 1 else 0.045, w + 0.08, 0.08 if abs(s) == 1 else 0.04)))
        S_.append((tr(X(q(-0.085), y, z - h / 2 - 0.02)), sz(0.17, w + 0.24, 0.09)))
    dy = -1.35 if seed % 2 else 1.35
    window(-dy, 1.55, 1.25, 1.35, "a" in lit), window(-dy * 0.98, 4.05, 1.0, 1.2, "b" in lit), window(dy * 0.98, 4.05, 1.0, 1.2, "c" in lit)
    if seed % 3 != 1:
        window(0, 5.65, 0.6, 0.7, "d" in lit)
    D_.append((tr((-0.02, dy, 1.27)), (0.06, 1.0, 2.05)))
    F_ += [(tr((-0.045, dy + s * 0.55, 1.29)), (0.09, 0.10, 2.10)) for s in (-1, 1)] + [(tr((-0.045, dy, 2.36)), (0.09, 1.20, 0.10))]
    K_ += [(tr((-0.35, dy, 0.12)), (0.70, 1.30, 0.24))]
    keep(BZ.boxes("ct_f", F_, m["ri_white"])), keep(BZ.boxes("ct_g", G_, m["ri_pane"])), keep(BZ.boxes("ct_s", S_, m["ri_cap"]))
    if L_:
        keep(BZ.boxes("ct_l", L_, m["ri_lit"]))
    keep(BZ.boxes("ct_d", D_, m["ri_door" if seed % 2 else "ri_doorb"]))
    cy = 1.05 if r.random() < 0.5 else -1.05                    # the chimney, away from the line of prints
    e["chim"] = (CD - 1.35, cy, CE + CR + 1.05)
    K_ += [(tr((CD - 1.35, cy, CE + CR - 0.10)), (0.62, 0.62, 1.9)), (tr((CD - 1.35, cy, CE + CR + 0.80)), (0.74, 0.74, 0.14))]
    keep(BZ.boxes("ct_k", K_, m["ri_brick"])), keep(BZ.boxes("ct_ks", [(tr((CD - 1.35, cy, CE + CR + 0.90)), (0.70, 0.70, 0.10))], m["ri_cap"]))
    keep(lathe("ct_pot", [(0.12, 0.0), (0.105, 0.30), (0.125, 0.32), (0.125, 0.37), (0.09, 0.37), (0.085, 0.05)], m["ri_pot"], None, (CD - 1.35, cy, CE + CR + 0.90), 18, False))
    v2, f2 = capring([(-0.70, 0.245), (0.70, 0.245)], -0.72, 0.02, 0.13, 0.06, 6, seed)
    keep(E.solid("ct_step", [(x, y + dy, z) for x, y, z in v2], f2, m["ri_cap"]))
    del n
    return e, out


def town(m, par):
    """Every house of the town: four kinds, used again and again. Returns the places of the chimneys."""
    kinds = [cottage(m, *k) for k in KIND]
    chim = []

    def put(k, M):
        e, obs = kinds[k]
        for o in obs:
            c = bpy.data.objects.new(o.name, o.data)
            bpy.context.scene.collection.objects.link(c)
            c.matrix_world = M
            c["ri_town"] = 1
            chim_.append(c)
        chim.append(M @ V3(e["chim"]))
    chim_ = []
    for i in range(9):
        y = FIRST - PITCH * i
        put(RIGHT[i % 4], tr((ROWX, y, 0)))
        put((2, 1, 0, 4, 3)[i % 5], tr((-ROWX, y - 0.4, 0)) @ rot(PI, 4, "Z"))
    r = random.Random(8)
    for sd in (-1, 1):                                          # the streets behind
        for x0, n in ((19.5, 10), (33.0, 10), (48, 9)):
            for i in range(n):
                y = 6 - 8.4 * i + r.uniform(-1.2, 1.2)
                put(r.randrange(5), tr((sd * (x0 + r.uniform(-1.5, 1.5)), y, float(ground(sd * x0, y)))) @ rot((0 if sd > 0 else PI) + r.uniform(-0.12, 0.12) + (PI / 2 if r.random() < 0.3 else 0), 4, "Z"))
    for x, y, a in ((-15, 12, 0.3), (17, 13, 2.8), (-24, 16, 1.2), (28, 18, 1.5), (-9, -84, 0.1), (9, -86, 3.0), (0, -98, 1.55), (-22, -92, 0.5), (24, -94, 2.5)):
        put(r.randrange(5), tr((x, y, float(ground(x, y)))) @ rot(a, 4, "Z"))
    for e, obs in kinds:
        for o in obs:
            o.matrix_world = FAR
            o.hide_render = o.hide_viewport = True
        bpy.data.objects.remove(e)
    for c in chim_:
        c.parent = par
    return chim


def route(step=0.60):
    """The one straight line: up one wall, over the roof, down the other side, house after house, then across the snow to our gate.
    Returns [(metres, matrix, where)], where = "g" ground, "w" wall, "r" roof."""
    out = []
    P = [("g", V3((TX, -74, 0)), V3((TX, FIRST - PITCH * 8 - CW, 0)), V3((0, 0, 1)))]
    for i in range(8, -1, -1):
        y = FIRST - PITCH * i
        ln = [(y + a, b) for a, b in CROOF]
        P.append(("w", V3((TX, y - CW - 0.008, 0.05)), V3((TX, y - CW - 0.008, CE - 0.42)), V3((0, -1, 0))))
        u0 = 0.0
        for a, b in zip(ln, ln[1:]):
            a, b = V3((TX, *a)), V3((TX, *b))
            t = (b - a).normalized()
            q = V3((0, -t.z, t.y))
            P.append((("r", KIND[RIGHT[i % 4]][0], u0), a, b, q))
            u0 += (b - a).length
        P.append(("w", V3((TX, y + CW + 0.008, CE - 0.42)), V3((TX, y + CW + 0.008, 0.05)), V3((0, 1, 0))))
        if i:
            P.append(("g", V3((TX, y + CW + 0.05, 0)), V3((TX, y + PITCH - CW - 0.05, 0)), V3((0, 0, 1))))
    K = D.bez([V3(q) for q in ((TX, FIRST + CW + 0.10, 0), (TX, FIRST + CW + 1.6, 0), (6.0, -6.9, 0), (3.0, -7.2, 0), (0.7, -7.6, 0), (0.05, -6.9, 0))], 30)
    P += [("g", V3(a), V3(b), V3((0, 0, 1))) for a, b in zip(K, K[1:])]
    s0, s = 0.0, 0.25
    for w, a, b, n in P:
        L = (b - a).length
        while s <= s0 + L:
            p = a.lerp(b, (s - s0) / L)
            f = (b - a).normalized()
            if w == "g":
                p.z = float(ground(p.x, p.y)) + 0.012
            if w[0] == "r":                                     # on top of the snow, wherever that is
                u = w[2] + (s - s0)
                p = p + n * (0.012 + CTH * (1 + 0.15 * noise.noise(((TX - ROWX) * 0.7, u * 0.7, w[1] * 3.1))))
            out.append((s, on(p + f.cross(n) * (0.018 * (-1) ** len(out)), f, n), w[0]))
            s += step
        s0 += L
    return out


class Smoke:
    """Straight columns over the chimneys. set(cam, t, how much, colour)."""

    def __init__(self, m, spots, name="ri_smk", h=7.5):
        self.m, self.P, self.h, self.k = m, [V3(q) for q in spots], h, 9
        n = len(self.P)
        f, uv = [], []
        for j in range(n):
            for i in range(self.k - 1):
                a = j * self.k * 2 + 2 * i
                f.append((a, a + 1, a + 3, a + 2))
                uv += [(0, i / (self.k - 1)), (1, i / (self.k - 1)), (1, (i + 1) / (self.k - 1)), (0, (i + 1) / (self.k - 1))]
        self.o = E.solid(name, np.zeros((n * self.k * 2, 3)), f, m["ri_smoke"], None, False)
        q = self.o.data.uv_layers.new(name="UVMap")
        q.data.foreach_set("uv", np.array(uv, np.float32).ravel())
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False

    def hide(self):
        self.o.hide_render = self.o.hide_viewport = True

    def set(self, cam, t, k=0.6, col=(0.80, 0.62, 0.58)):
        self.o.hide_render = self.o.hide_viewport = k < 0.004
        self.m["_smoke"].default_value, self.m["_smokew"].default_value, self.m["_smokec"].default_value = k, 0.55 * t, (*col, 1)
        v = []
        for j, p in enumerate(self.P):
            r = V3((p.y - cam.y, -(p.x - cam.x), 0)).normalized()
            for i in range(self.k):
                u = i / (self.k - 1)
                w = 0.10 + 0.85 * u ** 0.8
                c = p + V3((0.35 * u * S(1.1 * u * 3 - 0.35 * t + j) + 0.7 * u * u, 0.25 * u * S(0.27 * t + 2 * j), self.h * u))
                v += [c - r * w, c + r * w]
        self.o.data.vertices.foreach_set("co", np.array([tuple(q) for q in v], np.float32).ravel()), self.o.data.update()


# ---------------------------------------------------------------- what lies on our roof
OH = 0.42                                                       # the eaves stand out
CY_, CZ_ = 0.7526, 0.6585                                       # up the slope: y and z per metre
LS = (RY + OH) / CY_                                            # from the eaves to the ridge
ROW, COL = 0.262, 0.305
SE = 8 * ROW                                                    # here the brow begins
YE, ZE = -OH + SE * CY_, EZ - OH * CZ_ / CY_ + SE * CZ_
EB = V3((0.0, YE + 0.42, ZE + 0.20))                            # middle of the eye
EA, EC = 1.12, 0.62                                             # its half width, half height
BROW, BW = 0.66, 1.45
X1 = W + 0.36
TILE = np.array((0.400, 0.108, 0.042))


def _leaf(w=COL, n=9, k=8, tall=0.44, edge=0.034):
    """One tile: rounded at its free end (b = 0), thick at the edge. (a, b, c) and quads."""
    v = []
    for j in range(k):
        b = tall * (j / (k - 1)) ** 1.5
        hw = 0.5 * w * 0.985 * (math.sqrt(max(0.0, 1 - ((0.15 - b) / 0.15) ** 2)) if b < 0.15 else 1.0)
        hw = max(hw, 0.05 * w)
        for i in range(n):
            u = -1 + 2 * i / (n - 1)
            v.append((hw * u, b, 0.050 * (1 - b / tall) + 0.016 * (1 - u * u) + 0.004))
    v = np.array(v)
    sk = v.copy()                                               # the same outline a little lower: the thickness
    idx = [i for i in range(n)] + [j * n + n - 1 for j in range(1, k)] + [(k - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(k - 2, 0, -1)]
    low = sk[idx] - np.array((0, 0, edge))
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]
    b0, q = len(v), len(idx)
    f += [(idx[(i + 1) % q], idx[i], b0 + i, b0 + (i + 1) % q) for i in range(q)]
    t = np.concatenate([0.62 + 0.50 * (1 - v[:, 1] / tall) ** 0.7, np.full(q, 0.42)])
    return np.concatenate([v, low]), np.array(f), t


def _arch(x):
    return np.maximum(0.0, 1 - (x / BW) ** 2) ** 1.3


class Guest:
    """It lies on our house and keeps still. set(t, breath, rise, lids, slit, gaze, glow, tail). lids (upper, lower) in radians: shut (-0.06, -0.12), wide awake (0.62, -0.55)."""

    def __init__(self, m, par):
        self.m = m
        r = np.random.default_rng(6)
        T, F, sh = _leaf()
        self.T = T
        parts, faces, tone, n0 = [], [], [], 0

        def add(count, F_, tone_):
            nonlocal n0
            k = tone_.shape[1]
            faces.append((F_[None] + k * np.arange(count)[:, None, None]).reshape(-1, 4) + n0)
            tone.append(tone_.reshape(-1, 3))
            parts.append((n0, n0 + k * count))
            n0 += k * count

        def paint(k, sh_, dark=None):
            c = TILE[None] * r.uniform(0.74, 1.22, (k, 1)) * np.stack([np.ones(k), r.uniform(0.86, 1.22, k), r.uniform(0.80, 1.25, k)], 1)
            old = r.random(k) < 0.10
            c[old] *= np.array((0.66, 0.74, 0.86))
            if dark is not None:
                c *= dark[:, None]
            return np.clip(c[:, None] * sh_[None, :, None], 0.004, 0.70)
        g = []
        for j in range(int(LS / ROW) + 1):
            n = int(2 * X1 / COL) + 1
            for i in range(n + (j % 2)):
                x = -X1 + COL * (i + (0.5 if j % 2 == 0 else 0.0))
                if abs(x) < X1 + 0.02 and j * ROW < LS - 0.10:
                    g.append((x, j * ROW))
        g = np.array(g)
        self.front, self.back = g, g + 0.0
        self.jit = r.normal(size=(2, len(g), 2)) * np.array((0.010, 0.010))
        dk = 0.80 + 0.20 * np.clip(g[:, 1] / 0.8, 0, 1)
        add(len(g), F, paint(len(g), sh, dk)), add(len(g), F, paint(len(g), sh, dk))
        s = 0.62                                                # the lids: the same, smaller
        self.Tl = T * np.array((s, s, 0.55))
        L = [(x + (COL * s / 2 if j % 2 else 0), j * ROW * s) for j in range(8) for x in np.arange(-1.42, 1.44, COL * s)]
        self.lid = np.array(L)
        add(len(L), F, paint(len(L), sh * 0.92)), add(len(L), F, paint(len(L), sh * 0.92))
        # the ridge
        n, k, v = 9, 13, []
        for j in range(n):
            for i in range(k):
                a = PI * (i / (k - 1)) * 1.10 - 0.05 * PI
                rr = 0.150 - 0.022 * j / (n - 1) + 0.045 * math.exp(-((a - PI / 2) / 0.22) ** 2) * (1 - (j / (n - 1)) ** 2)
                v.append((0.44 * j / (n - 1), rr * C(a), rr * S(a)))
        self.Tc = np.array(v)
        Fc = np.array([(j * k + i, (j + 1) * k + i, (j + 1) * k + i + 1, j * k + i + 1) for j in range(n - 1) for i in range(k - 1)])
        self.caps = np.arange(-X1 - 0.02, X1 - 0.30, 0.352)
        add(len(self.caps), Fc, paint(len(self.caps), 0.72 + 0.40 * np.repeat(1 - np.arange(n) / (n - 1), k)))
        # the rims of the lids, and the tail
        self.nr, self.kr = 46, 9
        Fr = np.array([(j * self.kr + i, j * self.kr + (i + 1) % self.kr, (j + 1) * self.kr + (i + 1) % self.kr, (j + 1) * self.kr + i) for j in range(self.nr - 1) for i in range(self.kr)])
        rim = np.tile(TILE * np.array((0.40, 0.34, 0.42)), (1, self.nr * self.kr, 1))
        add(1, Fr, rim), add(1, Fr, rim)
        self.nt, self.kt = 190, 14
        Ft = np.array([(j * self.kt + i, j * self.kt + (i + 1) % self.kt, (j + 1) * self.kt + (i + 1) % self.kt, (j + 1) * self.kt + i) for j in range(self.nt - 1) for i in range(self.kt)])
        q = np.arange(self.nt)
        band = 0.95 + 0.25 * ((q % 21) < 4) - 0.35 * ((q % 21) == 4) + 0.10 * r.normal(size=self.nt).clip(-1, 1)
        add(1, Ft, np.repeat(TILE[None, None] * band[None, :, None], self.kt, 1))
        self.parts, self.N = parts, n0
        me = GN.tonemesh("ri_guest", np.zeros((n0, 3)), np.concatenate(faces), np.concatenate(tone), m["ri_tile"])
        self.o = bpy.data.objects.new("ri_guest", me)
        bpy.context.scene.collection.objects.link(self.o)
        self.o.parent = par
        # the dark skin under the tiles, the eye
        ny = 34
        self.gx = np.linspace(-X1 + 0.03, X1 - 0.03, 44)
        self.sf = np.concatenate([np.linspace(0.05, SE + 0.12, 16), np.linspace(SE + 0.03, LS, ny - 16)])
        self.upf = np.concatenate([np.zeros(16), np.ones(ny - 16)])
        self.skin = [SA.gridfast(f"ri_skin{i}", *np.zeros((3, ny, 44)), m["ri_skin"]) for i in (0, 1)]
        self.ball = SA.BY_ball("ri_eyeball", 1.0, m["ri_eye"], None, 96, 64)
        self.hole = bx("ri_hole", (0, 0, 0), (2.5, 0.05, 0.62), m["ri_dark"], None, 0.0)
        for q in self.skin + [self.ball, self.hole]:
            q.parent = par
        self.ball.matrix_world = tr(EB) @ Matrix.Diagonal((EA, EC, EC, 1))
        self.hole.matrix_world = tr((0, YE + 0.62, ZE + 0.27))
        self.set(0.0)

    def objs(self):
        return [self.o, self.ball, self.hole] + self.skin

    def lift(self, x, v):
        """How much higher it is than a proper roof: x along the ridge, v 0 eaves .. 1 ridge."""
        t, br, rise = self.now
        b = 0.5 - 0.5 * np.cos(2 * PI * t / 5.6 - 0.45 * x)
        v = np.clip(v, 0.0, None)
        body = np.maximum(0.0, np.cos(np.clip(x / (X1 + 0.7), -1, 1) * PI / 2)) ** 0.7
        stat = (0.100 + 0.055 * np.sin(1.25 * x + 0.9)) * v ** 1.6 * body + 0.075 * np.sin(PI * np.clip(v, 0, 1)) * (0.7 + 0.3 * np.sin(1.9 * x + 2.0)) + 0.012 * np.sin(2.3 * x + 1)
        return stat + br * b * body * (0.18 + 0.82 * v ** 0.8) + rise * body * (0.10 + 0.90 * v)

    def surf(self, x, s, side=-1, up=0.0):
        v = s / LS
        z = EZ - OH * CZ_ / CY_ + s * CZ_ + self.lift(x, v)
        y = -OH + s * CY_
        if side < 0:
            z = z + up * BROW * _arch(x) * (1 - sm((s - SE) / 1.95)) + (1 - up) * 0.07 * _arch(x * 1.15) * sm((s - SE + 0.75) / 0.6)
        else:
            y = 2 * RY - y
        return np.stack([x, y, z], -1)

    @staticmethod
    def _lay(f, g, T, flip=1.0):
        X, Y = g[:, None, 0] + T[None, :, 0], g[:, None, 1] + T[None, :, 1]
        e = 0.03
        c, m1, m2 = g[:, 0], g[:, 1] + 0.12, e
        n = np.cross(f(c + m2, m1) - f(c - m2, m1), f(c, m1 + m2) - f(c, m1 - m2)) * flip
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
        return f(X, Y) + n[:, None] * T[None, :, 2, None]

    def _tube(self, P, R, k, dirs):
        """Rings round a line; dirs = a vector never parallel to it."""
        d = np.gradient(P, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
        a = np.cross(d, dirs)
        a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9
        b = np.cross(d, a)
        w = 2 * PI * np.arange(k) / k
        return (P[:, None] + R[:, None, None] * (np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * b[:, None])).reshape(-1, 3)

    def set(self, t, breath=0.045, rise=0.0, lids=(-0.06, -0.12), slit=0.10, gaze=(0.0, 0.0), glow=0.0, tail=0.0, curl=0.0):
        self.now = (t, breath, rise)
        out = np.zeros((self.N, 3))
        p = iter(self.parts)

        def put(v):
            a, b = next(p)
            out[a:b] = v.reshape(-1, 3)
        up = (self.front[:, 1] >= SE - 1e-6).astype(float)
        u2 = {len(up): up}

        def ff(x, s):
            u = u2[len(up)]
            return self.surf(x, s, -1, u[:, None] if x.ndim == 2 else u)
        put(self._lay(ff, self.front + self.jit[0], self.T, 1.0)), put(self._lay(lambda x, s: self.surf(x, s, 1), self.back + self.jit[1], self.T, -1.0))
        dz = float(self.lift(np.array(0.0), np.array(SE / LS))) - 0.09
        ce = np.array(EB) + np.array((0, 0, dz))

        def lid(edge, sg):
            def f(x, s):
                xi, ps = x / 1.02, edge + sg * s / EC
                k = 1.045
                return ce + np.stack([k * EA * np.sin(xi), -k * EC * np.cos(xi) * np.cos(ps), k * EC * np.cos(xi) * np.sin(ps)], -1)
            return f
        put(self._lay(lid(lids[0], 1), self.lid, self.Tl, 1.0)), put(self._lay(lid(lids[1], -1), self.lid, self.Tl, -1.0))
        z = 7.4 + self.lift(self.caps[:, None] + self.Tc[None, :, 0], np.array(1.0))
        put(np.stack([self.caps[:, None] + self.Tc[None, :, 0], RY + np.tile(self.Tc[None, :, 1], (len(self.caps), 1)), z + self.Tc[None, :, 2] - 0.035], -1))
        x = np.linspace(-1.48, 1.48, self.nr)
        for e, sg in ((lids[0], 1), (lids[1], -1)):
            put(self._tube(lid(e, sg)(x, 0 * x - 0.004), 0.030 * np.cos(x / 1.02) ** 0.4 + 0.004, self.kr, np.array((0.0, 1.0, 0.02))))
        put(self._tail(t, tail, curl))
        self.o.data.vertices.foreach_set("co", out.astype(np.float32).ravel()), self.o.data.update()
        X, Sx = np.meshgrid(self.gx, self.sf)
        for i, sd in enumerate((-1, 1)):
            q = self.surf(X, Sx, sd, self.upf[:, None] if sd < 0 else 0.0) - np.array((0, 0, 0.055))
            self.skin[i].data.vertices.foreach_set("co", q.astype(np.float32).ravel()), self.skin[i].data.update()
        self.ball.matrix_world = tr(ce) @ Matrix.Diagonal((EA, EC, EC, 1))
        k = self.m["_eye"]
        k["slit"].default_value, k["gx"].default_value, k["gz"].default_value, k["glow"].default_value = slit, gaze[0], gaze[1], glow

    def _tail(self, t, sway, curl):
        """The second "drainpipe": from under the eaves down the corner of the house. curl 0: a pipe with a bent shoe; 1: it has rolled its end in."""
        n = self.nt
        L = np.concatenate([np.linspace(0, 4.05, 150), np.linspace(4.05, 5.05, n - 149)[1:]])
        k = np.interp(L, (0, 0.35, 3.95, 4.10, 4.25, 5.05), (0.9, 0.0, 0.0, 1.0 + 0.5 * curl, 0.9 * (1 - curl) + 3.2 * curl, 0.35 * (1 - curl) + 6.0 * curl))
        th, P = 0.0, [np.array((TAIL, -0.36, 4.28))]
        a = 0.55
        for i in range(1, n):
            d = L[i] - L[i - 1]
            if L[i] < 0.38:                                     # from the gutter back to the wall
                a = 0.55 * (1 - L[i] / 0.38)
                v = np.array((0, S(a), -C(a)))
            else:
                th += k[i] * d * 2.0
                v = np.array((S(min(th, 7.0)) * 0.90, -S(min(th, 1.4)) * 0.42 * (1 - 0.6 * curl), -C(th)))
            w = sway * 0.16 * S(2.6 * L[i] - 2.2 * t) * sm(np.array((L[i] - 0.8) / 2.5))
            P.append(P[-1] + v / np.linalg.norm(v) * d + np.array((float(w) * d * 3.0, 0, 0)))
        P = np.array(P)
        P[:, 2] += 0.12 * curl * sm((L - 3.6) / 0.8)
        P[:, 2] = np.maximum(P[:, 2], 0.055)
        q = np.arange(n)
        R = np.interp(L, (0, 0.1, 3.9, 5.05), (0.075, 0.062, 0.058, 0.010)) + 0.011 * ((q % 21) < 4)
        self.tip = P[-1]
        return self._tube(P, R, self.kt, np.array((0.02, 1.0, 0.01)))


# ---------------------------------------------------------------- our house
MYX = 2.3                                                       # my window
WINZ = (3.22, 4.22)
RM = (0.62, 3.70, 0.24, 3.60, 2.62, 4.52)                       # my room


class Home:
    """Walls, windows, door, the honest drainpipe, garden wall and gate. The roof is Guest."""

    def __init__(self, m, par):
        self.m = m
        r = self.root = H.empty("ho", par)
        gw = 0.62
        holes = [(-0.62, 0.62, 0.24, 2.42), (-MYX - gw, -MYX + gw, 1.02, 2.30), (MYX - gw, MYX + gw, 1.02, 2.30), (-MYX - 0.52, -MYX + 0.52, *WINZ), (MYX - 0.52, MYX + 0.52, *WINZ)]
        E.wall("ho_front", -W, W, EZ + 0.05, holes, m["ri_ours"], r, 0.010, 2.0, 0.16, 0.24)
        P = [(0, 0), (DP, 0), (DP, EZ), (RY, RZ - 0.10), (0, EZ)]
        for s in (-1, 1):
            E.solid("ho_side", [(s * W, y, z) for y, z in P], [(0, 1, 2, 3, 4)] if s > 0 else [(4, 3, 2, 1, 0)], m["ri_ours"], r, False)
        E.solid("ho_back", [(-W, DP, 0), (W, DP, 0), (W, DP, EZ), (-W, DP, EZ)], [(0, 1, 2, 3)], m["ri_ours"], r, False)
        bx("ho_plinth", (-2.21, -0.035, 0.16), (3.18, 0.07, 0.32), m["ri_stone"], r, 0.01), bx("ho_plinth", (2.21, -0.035, 0.16), (3.18, 0.07, 0.32), m["ri_stone"], r, 0.01)
        F_, S_, P_ = [], [], []
        for a, b, c, d in holes[1:]:
            x, z, w, h = (a + b) / 2, (c + d) / 2, b - a, d - c
            F_ += [(tr((x + s * (w / 2 - 0.035), 0.13, z)), (0.07, 0.07, h)) for s in (-1, 1)] + [(tr((x, 0.13, z + s * (h / 2 - 0.035))), (w - 0.14, 0.069, 0.07)) for s in (-1, 1)]
            F_ += [(tr((x, 0.13, z)), (0.045, 0.05, h - 0.14)), (tr((x, 0.128, z + 0.12)), (w - 0.14, 0.045, 0.035))]
            S_.append((tr((x, -0.055, c - 0.045)), (w + 0.20, 0.17, 0.09)))
            if a < 0 or c < 2:
                P_.append((tr((x, 0.17, z)), (w, 0.012, h)))
        BZ.boxes("ho_fr", F_, m["ri_white"], r), BZ.boxes("ho_sill", S_, m["ri_stone"], r), BZ.boxes("ho_pane", P_[:1] + P_[1:2], m["ri_pane"], r)
        self.lit = BZ.boxes("ho_lit", P_[2:], m["ri_pane"], r)
        self.glass = Q.plane("ho_glass", MYX - 0.45, MYX + 0.45, WINZ[0] + 0.05, WINZ[1] - 0.05, 0, m["ri_glass"], 2, 2, None, 1)
        self.glass.parent = r
        self.glass.matrix_world = tr((0, 0.135, 0)) @ rot(PI / 2, 4, "X")
        # sheets of snow only on what is ours below the roof: the sills
        for a, b, c, d in holes[1:]:
            v, f = capring([(-0.150, c + 0.002), (0.02, c + 0.002)], a - 0.08, b + 0.08, 0.055, 0.03, 10, a)
            E.solid("ho_sn", v, f, m["ri_cap"], r)
        BZ.boxes("ho_door", [(tr((0, 0.12, 1.33)), (1.24, 0.06, 2.18))], m["ri_door"], r)
        BZ.boxes("ho_dp", [(tr((sx * 0.27, 0.075, z)), (0.40, 0.04, h)) for sx in (-1, 1) for z, h in ((0.72, 0.70), (1.70, 0.86))], m["ri_door"], r)
        BZ.boxes("ho_df", [(tr((s * 0.70, -0.02, 1.36)), (0.16, 0.10, 2.40)) for s in (-1, 1)] + [(tr((0, -0.022, 2.60)), (1.74, 0.12, 0.20))], m["ri_white"], r)
        lathe("ho_kn", [(0.0001, 0.07), (0.028, 0.064), (0.036, 0.045), (0.024, 0.02), (0.014, 0.0)], m["ri_brass"], r, (0, 0, 0), 18, False).matrix_local = tr((0.50, 0.085, 1.26)) @ rot(PI / 2, 4, "X")
        BZ.boxes("ho_st", [(tr((0, -0.42, 0.12)), (1.70, 0.84, 0.24))], m["ri_stone"], r)
        v, f = capring([(-0.86, 0.245), (-0.03, 0.245)], -0.86, 0.86, 0.09, 0.05, 12, 2)
        E.solid("ho_sn", v, f, m["ri_cap"], r)
        # gutter and the honest drainpipe
        E.tubes("ho_gut", np.array([[(-X1, -OH - 0.05, 4.135), (X1, -OH - 0.05, 4.135)]]), 0.055, m["ri_zinc"], r, 12)
        q = [(PIPE, -OH - 0.05, 4.13), (PIPE, -OH - 0.02, 4.02), (PIPE, -0.16, 3.80), (PIPE, -0.105, 3.68), (PIPE, -0.105, 0.45), (PIPE, -0.14, 0.30), (PIPE - 0.02, -0.30, 0.20)]
        E.tubes("ho_pipe", np.array([q]), 0.048, m["ri_zinc"], r, 14)
        for z in (0.9, 1.9, 2.9):
            lathe("ho_cl", [(0.049, -0.02), (0.060, -0.02), (0.062, 0.0), (0.060, 0.02), (0.049, 0.02)], m["ri_zinc"], r, (PIPE, -0.105, z), 20, False)
        # the garden wall and the gate
        g = lambda x: float(ground(x, -6.0))    # noqa: E731
        for s in (-1, 1):
            bx("ho_gw", (s * 3.42, -6.0, 0.42), (5.0, 0.34, 0.98), m["ri_stone"], r, 0.03)
            v, f = capring([(-6.24, 0.905), (-5.76, 0.905)], *sorted((s * 0.86, s * 5.98)), 0.17, 0.10, 26, s + 3)
            E.solid("ho_sn", v, f, m["ri_cap"], r)
            bx("ho_gp", (s * 0.80, -6.0, 0.62), (0.26, 0.42, 1.36), m["ri_stone"], r, 0.03)
            v, f = capring([(-6.25, 1.295), (-5.75, 1.295)], s * 0.80 - 0.17, s * 0.80 + 0.17, 0.19, 0.12, 8, s + 7)
            E.solid("ho_sn", v, f, m["ri_cap"], r)
        e = self.gate = H.empty("ho_gate", r, (-0.62, -6.0, 0))
        B_ = [(tr((0.10 + 0.17 * i, 0, 0.55 + 0.05 * S(PI * i / 6))), (0.085, 0.028, 0.86 + 0.10 * S(PI * i / 6))) for i in range(7)]
        B_ += [(tr((0.61, 0.030, z)), (1.20, 0.035, 0.09)) for z in (0.36, 0.82)]
        BZ.boxes("ho_gt", B_, m["ri_door"], e)
        v, f = capring([(-0.022, 0), (0.022, 0)], -0.045, 0.045, 0.055, 0.02, 5, 2)
        E.solid("ho_gs", [(x + 0.10 + 0.17 * i, y, z + 0.985 + 0.10 * S(PI * i / 6)) for i in range(7) for x, y, z in v], [tuple(q + i * len(v) for q in p) for i in range(7) for p in f], m["ri_cap"], e)
        del g
        self.room = None


# ---------------------------------------------------------------- the one that is afraid
GREY, PALE, DUSK, INNER = (np.array(q) for q in ((0.190, 0.200, 0.225), (0.420, 0.430, 0.450), (0.060, 0.064, 0.078), (0.300, 0.210, 0.200)))
WEYE = V3((0.066, -0.052, 0.036))


def walkermesh(m):
    f = m["ri_fur"]
    z3 = lambda *v: np.array(v, float)    # noqa: E731
    ones = lambda c: (lambda P, N: np.asarray(c) * np.ones((len(P), 1)))    # noqa: E731
    o = {}
    # the trunk: upright, along +Z from the hips (0) to the shoulders (0.78)
    body = [((0, 0.010, 0.06), (0.120, 0.130, 0.170)), ((0, 0.0, 0.30), (0.105, 0.110, 0.200)), ((0, -0.010, 0.56), (0.098, 0.100, 0.170)), ((0, -0.010, 0.72), (0.070, 0.070, 0.110))]
    tb = lambda P, N: GN.mix(GREY, PALE, sm((-N[:, 1] - 0.15) / 0.55))    # noqa: E731
    o["body"] = GN.pelt("rw_body", body, 62000, f, lambda P, N: 0.054 + 0.030 * sm((0.20 - P[:, 2]) / 0.2), lambda P, N: z3(0, 0.25, -1), tb, 11, 0.55, 0.8, 0.0014)
    o["neck"] = GN.pelt("rw_neck", [((0, 0, 0.075), (0.056, 0.058, 0.110))], 15000, f, lambda P, N: 0.046, lambda P, N: z3(0, 0.1, -1), lambda P, N: GN.mix(GREY, PALE, sm((-N[:, 1] - 0.1) / 0.5)), 13, 0.55, 0.8, 0.0013)
    head = [((0, 0, 0), (0.078, 0.098, 0.076)), ((0, -0.100, -0.026), (0.047, 0.062, 0.043)), ((0.034, -0.060, -0.030), (0.040, 0.050, 0.038)), ((-0.034, -0.060, -0.030), (0.040, 0.050, 0.038))]

    def lh(P, N):
        L = np.interp(P[:, 1], (-0.160, -0.09, 0.02), (0.006, 0.016, 0.034))
        e = np.minimum(np.linalg.norm(P - np.array(WEYE), axis=1), np.linalg.norm(P - np.array((-WEYE.x, WEYE.y, WEYE.z)), axis=1))
        return np.where(e < 0.050, np.clip((e - 0.024) * 0.45, 0.0015, 0.010), L)

    def th(P, N):
        e = np.minimum(np.linalg.norm(P - np.array(WEYE), axis=1), np.linalg.norm(P - np.array((-WEYE.x, WEYE.y, WEYE.z)), axis=1))
        c = GN.mix(GREY * 1.10, PALE, np.maximum(sm((-P[:, 2] - 0.015) / 0.04), sm((-P[:, 1] - 0.115) / 0.03)))
        return np.where(((e > 0.026) & (e < 0.048))[:, None], PALE * 1.15, c)
    o["head"] = GN.pelt("rw_head", head, 26000, f, lh, lambda P, N: np.stack([P[:, 0] * 4, 0.6 + 0 * P[:, 0], P[:, 2] * 5 - 0.10], 1), th, 21, 0.46, 0.6, 0.0014)
    # an ear, along +Z, its inside toward -Y
    o["ear"] = GN.pelt("rw_ear", [((0, 0, 0.11), (0.026, 0.010, 0.120)), ((0, 0, 0.24), (0.031, 0.009, 0.120)), ((0, 0, 0.34), (0.019, 0.008, 0.075))], 9000, f, lambda P, N: np.where(N[:, 1] < -0.3, 0.005, 0.015), lambda P, N: z3(0, 0.1, 1), lambda P, N: np.where((P[:, 2] > 0.355)[:, None], DUSK, np.where((N[:, 1] < -0.3)[:, None], INNER, GREY)), 31, 0.35, 0.8, 0.0014)
    o["thigh"] = GN.pelt("rw_thigh", [((0, 0, 0.05), (0.070, 0.088, 0.110)), ((0, 0, 0.20), (0.042, 0.050, 0.130)), ((0, 0, 0.36), (0.026, 0.028, 0.120))], 9000, f, lambda P, N: 0.050 - 0.030 * sm((P[:, 2] - 0.10) / 0.3), lambda P, N: z3(0, 0.2, 1), lambda P, N: GN.mix(GREY, DUSK, sm((P[:, 2] - 0.20) / 0.25)), 71, 0.45)
    o["shank"] = GN.pelt("rw_shank", [((0, 0, 0.02), (0.024, 0.026, 0.040)), ((0, 0, 0.30), (0.0155, 0.0170, 0.330)), ((0, 0, 0.62), (0.020, 0.022, 0.050))], 6000, f, lambda P, N: 0.009, lambda P, N: z3(0, 0.1, 1), ones(DUSK), 81, 0.4, 0.8, 0.0014)
    o["arm"] = GN.pelt("rw_arm", [((0, 0, 0.04), (0.034, 0.038, 0.070)), ((0, 0, 0.15), (0.020, 0.021, 0.090))], 4000, f, lambda P, N: 0.028 - 0.012 * sm(P[:, 2] / 0.2), lambda P, N: z3(0, 0.2, 1), ones(GREY), 51, 0.45)
    o["fore"] = GN.pelt("rw_fore", [((0, 0, 0.08), (0.0165, 0.017, 0.105)), ((0, 0, 0.19), (0.019, 0.022, 0.034))], 3500, f, lambda P, N: 0.012, lambda P, N: z3(0, 0.1, 1), lambda P, N: GN.mix(GREY, DUSK, sm((P[:, 2] - 0.05) / 0.1)), 61, 0.45)
    o["tail"] = GN.pelt("rw_tail", [((0, 0.03, 0.02), (0.046, 0.050, 0.056))], 5000, f, lambda P, N: 0.062, lambda P, N: z3(0, 0.6, 0.6), ones(PALE * 1.1), 91, 0.5)
    lid = GN.pelt("rw_lid", [((0, 0, 0), (0.0318, 0.0318, 0.0318))], 5000, f, lambda P, N: np.where(P[:, 2] > 0.001, 0.0045, 0.0001), lambda P, N: z3(0, 0.3, 1), ones(GREY * 1.05), 95, 0.35, 0.8, 0.0011)
    v = np.array([q.co for q in lid.vertices])
    low = v[:, 2] < 0
    v[low, 2] = 0
    r = np.linalg.norm(v[low], axis=1)
    v[low] *= (np.minimum(r, 0.0310) / (r + 1e-9))[:, None]
    lid.vertices.foreach_set("co", v.ravel())
    o["lid"] = lid
    return o


class Walker:
    """The one who made the prints: two metres and a bit of grey hare on two thin dark legs that end in little hooves. Its own frame: hips over the origin, looks along -Y.
    pose(M, hips, feet, ...): feet = ((x, y, z, pitch), ...) in the same frame, own right first (at -X)."""
    L1, L2 = 0.44, 0.66
    HIP = 0.98

    def __init__(self, m):
        p = walkermesh(m)

        def ob(k):
            o = bpy.data.objects.new("rw_" + k, p[k])
            bpy.context.scene.collection.objects.link(o)
            return o
        self.body, self.neck, self.head, self.tail = ob("body"), ob("neck"), ob("head"), ob("tail")
        self.ears, self.lids = [ob("ear") for _ in (0, 1)], [ob("lid") for _ in range(4)]
        self.legs, self.arms = [(ob("thigh"), ob("shank")) for _ in (0, 1)], [(ob("arm"), ob("fore")) for _ in (0, 1)]
        self.eyes_ = [SA.BY_ball("rw_eye", 0.0292, m["ri_seye"], None, 36, 24) for _ in (0, 1)]
        self.spark = [SA.BY_ball("rw_spk", 0.0056 if i % 2 == 0 else 0.0026, m["gn_spark"], None, 12, 8) for i in range(4)]
        prof = [(0.0001, 0.0), (0.030, 0.0), (0.0385, 0.006), (0.0365, 0.030), (0.029, 0.062), (0.021, 0.085), (0.012, 0.094), (0.0001, 0.096)]
        self.hoofs = [lathe("rw_hoof", prof, m["ri_hoof"], None, (0, 0, 0), 26, False) for _ in (0, 1)]
        self.nose = SA.BY_ball("rw_nose", 0.0125, m["bi_nose"], None, 18, 12)
        self.eye = V3((0, 0, 2))
        self.hide()

    def objs(self):
        return [self.body, self.neck, self.head, self.tail, self.nose] + self.ears + self.lids + self.eyes_ + self.spark + self.hoofs + [o for q in self.legs + self.arms for o in q]

    def hide(self):
        for o in self.objs():
            o.matrix_world = FAR

    def pose(self, M, hips=(0, 0, 0.98), feet=((-0.03, 0.10, 0, 0), (0.03, -0.12, 0, 0)), lean=0.10, turn=0.0, head=(0.0, 0.0, 0.0), ears=0.0, lids=1.0, look=None, shake=0.0, paws=0.0, breath=0.0, shine=1.0, crouch=0.0):
        """head = (yaw, nod, tilt); ears 0 laid back along the neck, 1 up (listening); paws 0 held at the chest, 1 thrown up in fright."""
        R = M.to_3x3().normalized()
        k = M.to_scale().x
        sh = V3((shake * 0.008 * S(61.0 * (self.t if hasattr(self, "t") else 0)), 0, 0))
        B_ = M @ tr(V3(hips) + sh) @ rot(turn, 4, "Z") @ rot(lean, 4, "X")
        self.body.matrix_world = B_ @ Matrix.Diagonal((1 + 0.03 * breath, 1 + 0.04 * breath, 1 - 0.10 * crouch, 1))
        nk = B_ @ V3((0, -0.010, 0.76 - 0.078 * crouch))
        hd = self.H = M @ tr((M.inverted() @ nk) + V3((0, -0.045 - 0.06 * lean, 0.185 - 0.05 * crouch))) @ rot(turn + head[0], 4, "Z") @ rot(head[2], 4, "Y") @ rot(head[1], 4, "X") @ Matrix.Scale(1.12, 4)
        self.head.matrix_world = hd
        self.nose.matrix_world = hd @ tr((0, -0.163, -0.010)) @ Matrix.Diagonal((1.0, 0.7, 0.8, 1))
        b = hd @ V3((0, 0.030, -0.035))
        self.neck.matrix_world = GN.frame(nk - (b - nk) * 0.25, b - nk, R @ V3((0, 1, 0.3))) @ Matrix.Diagonal((k, k, k * max(0.6, (b - nk).length / 0.13 / k), 1))
        for i, sd in enumerate((-1, 1)):
            e_ = ears if isinstance(ears, (int, float)) else ears[i]
            self.ears[i].matrix_world = hd @ tr((sd * 0.034, 0.042, 0.052)) @ rot(-(1.95 - 1.85 * e_), 4, "X") @ rot(sd * (0.16 + 0.14 * e_), 4, "Y") @ rot(-sd * 0.5, 4, "Z")
            F = hd @ tr((sd * WEYE.x, WEYE.y, WEYE.z)) @ rot(sd * 0.62, 4, "Z") @ rot(-0.06, 4, "X")
            g = (0.0, 0.0)
            if look is not None:
                v = F.inverted() @ V3(look)
                g = (max(-0.45, min(0.45, math.atan2(v.x, -v.y))), max(-0.40, min(0.55, math.atan2(v.z, math.hypot(v.x, v.y)))))
            G = F @ rot(g[0], 4, "Z") @ rot(-g[1], 4, "X")
            self.eyes_[i].matrix_world = G
            for j, (x_, z_) in enumerate(((-0.30, 0.42), (0.30, -0.30))):
                n_ = V3((x_, -math.sqrt(1 - x_ * x_ - z_ * z_), z_))
                self.spark[2 * i + j].matrix_world = F @ rot(g[0] * 0.8, 4, "Z") @ rot(-g[1] * 0.8, 4, "X") @ tr(n_ * 0.0290) @ Matrix.Scale(shine, 4) if lids > 0.45 and shine > 0.02 else FAR
            self.lids[i].matrix_world = F @ rot(-1.08 + 1.63 * (1 - lids), 4, "X")
            self.lids[i + 2].matrix_world = F @ rot(0.86 - 0.80 * (1 - lids), 4, "X") @ Matrix.Diagonal((1, 1, -1, 1))
            a = B_ @ V3((sd * 0.070, 0.010, 0.02))
            fx, fy, fz, pt = feet[i]
            hf = M @ tr((fx, fy, fz)) @ rot(turn * 0.0, 4, "Z") @ rot(pt, 4, "X")
            self.hoofs[i].matrix_world = hf @ Matrix.Diagonal((0.92, 1.22, 1.0, 1))
            w = hf @ V3((0, 0, 0.080))
            kn, w = GN.Drop._bend(a, w, self.L1 * k, self.L2 * k, R @ V3((sd * 0.12, -1, 0.1)))
            self.legs[i][0].matrix_world = GN.frame(a, kn - a, R @ V3((0, 1, 0.2))) @ Matrix.Diagonal((k, k, k, 1))
            self.legs[i][1].matrix_world = GN.frame(kn, w - kn, R @ V3((0, 1, 0.2))) @ Matrix.Diagonal((k, k, k, 1))
            a = B_ @ V3((sd * 0.076, -0.030, 0.640))
            h = B_ @ V3((sd * (0.052 + 0.10 * paws), -0.155 - 0.02 * paws, 0.585 + 0.26 * paws))
            el, h = GN.Drop._bend(a, h, 0.19 * k, 0.18 * k, B_.to_3x3() @ V3((sd * 0.55, 0.35, -1)))
            self.arms[i][0].matrix_world = GN.frame(a, el - a, R @ V3((0, 1, 0.2))) @ Matrix.Diagonal((k, k, k, 1))
            self.arms[i][1].matrix_world = GN.frame(el, h - el, R @ V3((0, 1, 0.2))) @ Matrix.Diagonal((k, k, k, 1))
        self.tail.matrix_world = B_ @ tr((0, 0.120, 0.03))
        self.eye = hd @ V3((0, -0.10, 0.03))
        return hd


# ---------------------------------------------------------------- my room, right under it
def mats2(m):
    """What only the small sets need."""
    n, g = D.mat, Q.gloss
    m["ri_paperw"] = VD.stripes("ri_paperw", ((0.115, 0.190, 0.215), (0.115, 0.190, 0.215), (0.090, 0.155, 0.180)), 0.150, "X", 0.10, 0.0, "Object")
    m["ri_papery"] = VD.stripes("ri_papery", ((0.115, 0.190, 0.215), (0.115, 0.190, 0.215), (0.090, 0.155, 0.180)), 0.150, "Y", 0.10, 0.0, "Object")
    m["ri_ceil"], m["ri_trim"] = n("ri_ceil", (0.470, 0.455, 0.400), 0.95, (0.420, 0.405, 0.355), 5, 0.10), g(n("ri_trim", (0.480, 0.460, 0.400), 0.5), 0.45, 0.3)
    m["ri_floor"] = BC.boards("ri_floor", (0.250, 0.150, 0.078), (0.150, 0.084, 0.042), 0.14)
    m["ri_globe"], q = V.emit("ri_globe", (1.0, 0.72, 0.42), 1.0)
    m["_globe"] = q.inputs["Emission Strength"]
    m["ri_cush"], m["ri_pyj"], m["ri_pyjd"] = n("ri_cush", (0.140, 0.110, 0.300), 0.95, (0.110, 0.085, 0.240), 200, 0.3), VD.stripes("ri_pyj", ((0.040, 0.155, 0.090), (0.420, 0.430, 0.380)), 0.046, "X", 0.10, 0.002), n("ri_pyjd", (0.030, 0.115, 0.068), 0.95)
    m["ri_pyjv"], m["ri_pyjvd"] = VD.stripes("ri_pyjv", ((0.160, 0.130, 0.380), (0.430, 0.420, 0.480)), 0.046, "X", 0.10, 0.002), n("ri_pyjvd", (0.110, 0.088, 0.290), 0.95)
    m["ri_jump"], m["ri_jumpd"] = n("ri_jump", (0.190, 0.200, 0.210), 0.95, (0.150, 0.160, 0.170), 260, 0.4), n("ri_jumpd", (0.130, 0.138, 0.148), 0.95)
    m["ri_mug"], m["ri_tea"] = g(n("ri_mug", (0.560, 0.540, 0.480), 0.25), 0.2, 0.5), g(n("ri_tea", (0.110, 0.045, 0.016), 0.15), 0.15, 0.5)
    m["ri_ice"], m["ri_stick"] = g(n("ri_ice", (0.150, 0.420, 0.480), 0.18, (0.120, 0.360, 0.430), 30), 0.15, 0.5), n("ri_stick", (0.520, 0.380, 0.220), 0.8)
    m["ri_news"], m["ri_board"] = VD.printed("ri_news", "tiptoe_paper.jpg")[0], VD.printed("ri_board", "tiptoe_board.jpg")[0]
    m["ri_school"], m["ri_schoolp"] = n("ri_school", (0.430, 0.420, 0.330), 0.95, (0.390, 0.380, 0.295), 3, 0.06), n("ri_schoolp", (0.120, 0.180, 0.160), 0.7, (0.100, 0.155, 0.138), 6, 0.05)
    m["ri_oak"] = U._wood("ri_oak", (0.270, 0.150, 0.070), (0.160, 0.084, 0.038), "x", 2.6, 0.2)
    m["ri_card"], m["ri_skirt"] = n("ri_card", (0.100, 0.170, 0.230), 0.95, (0.080, 0.140, 0.195), 240, 0.35), n("ri_skirt", (0.075, 0.070, 0.085), 0.95, (0.055, 0.052, 0.064), 200, 0.3)
    m["ri_leath"] = g(n("ri_leath", (0.110, 0.058, 0.028), 0.5, (0.070, 0.036, 0.018), 26, 0.3), 0.45, 0.4)
    m["ri_wallst"] = BZ.blocks("ri_wallst", (0.190, 0.182, 0.180), (0.120, 0.116, 0.122), (0.070, 0.066, 0.066), 0.30, 0.15, 0.7)
    return m


class Room:
    """Under the roof: my window, a seat below it, a lamp on a cord. set(t, breath): the ceiling is never quite still."""

    def __init__(self, m, par, sc):
        r = self.root = H.empty("rm", par)
        x0, x1, y0, y1, z0, z1 = RM
        self.y0 = y0 = 0.262
        w = [(MYX - 0.52 - x0, MYX + 0.52 - x0, WINZ[0] - z0, WINZ[1] - z0)]
        E.wall("rm_s", 0, x1 - x0, z1 - z0 + 0.05, w, m["ri_paperw"], r, 0.0, 1.0, 0.5).location = (x0, y0, z0)
        door = (0.16, 0.96, 0.0, 1.76)
        E.wall("rm_n", 0, x1 - x0, z1 - z0 + 0.05, [door], m["ri_paperw"], r, 0.0, 1.0, 0.5).location = (x0, y1, z0)
        for x in (x0, x1):
            E.solid("rm_w", [(0, y0, z0), (0, y1, z0), (0, y1, z1 + 0.05), (0, y0, z1 + 0.05)], [(0, 1, 2, 3)], m["ri_papery"], r, False).location = (x, 0, 0)
        Q.plane("rm_f", x0, x1, y0, y1 + 1.2, z0, m["ri_floor"], 2, 2, r, 1)
        gx, gy = np.meshgrid(np.linspace(x0, x1, 30), np.linspace(y0, y1, 30))
        self.gx, self.gy = gx, gy
        self.hump = (np.sin(PI * (gx - x0) / (x1 - x0)) * np.sin(PI * (gy - y0) / (y1 - y0))) ** 0.8
        self.ceil = SA.gridfast("rm_c", gx, gy, 0 * gx + z1, m["ri_ceil"])
        self.ceil.parent = r
        T_ = []
        for a, b, c, d in ((x0, x1, y0 + 0.01, y0 + 0.01), (x0, x1, y1 - 0.01, y1 - 0.01), (x0 + 0.01, x0 + 0.01, y0, y1), (x1 - 0.01, x1 - 0.01, y0, y1)):
            if c == d == y1 - 0.01:                             # the skirting stops at the door
                T_.append((tr(((x0 + door[1] + 0.07 + x1) / 2, c, z0 + 0.06)), (x1 - x0 - door[1] - 0.07, 0.022, 0.12)))
            else:
                T_.append((tr(((a + b) / 2, (c + d) / 2, z0 + 0.06)), (max(b - a, 0.022), max(d - c, 0.022), 0.12)))
        a, b, c, d = MYX - 0.52, MYX + 0.52, *WINZ
        T_ += [(tr((x, y0 + 0.012, (c + d) / 2)), (0.09, 0.030, d - c + 0.17)) for x in (a - 0.04, b + 0.04)] + [(tr((MYX, y0 + 0.012, d + 0.045)), (b - a, 0.030, 0.09)), (tr((MYX, y0 + 0.045, c - 0.02)), (b - a + 0.24, 0.15, 0.045))]
        dx = (x0 + door[0], x0 + door[1])
        T_ += [(tr((x, y1 - 0.012, z0 + 0.90)), (0.08, 0.030, 1.80)) for x in (dx[0] - 0.035, dx[1] + 0.035)] + [(tr((sum(dx) / 2, y1 - 0.012, z0 + 1.80)), (0.95, 0.030, 0.08))]
        BZ.boxes("rm_t", T_, m["ri_trim"], r)
        q = [(x0 - 0.05, y1 + 1.2, z0), (x1, y1 + 1.2, z0), (x1, y1 + 1.2, z1), (x0 - 0.05, y1 + 1.2, z1)]        # the landing behind the door
        E.solid("rm_l", q + [(x1, y1 + 0.02, z0), (x1, y1 + 0.02, z1), (x0 - 0.05, y1 + 0.02, z0), (x0 - 0.05, y1 + 0.02, z1)], [(0, 1, 2, 3), (1, 4, 5, 2), (6, 0, 3, 7), (3, 2, 5, 7)], m["ri_paperw"], r, False)
        # the seat under the window
        bx("rm_seat", (MYX, y0 + 0.22, z0 + 0.17), (1.70, 0.42, 0.34), m["ri_trim"], r, 0.01)
        v, f = capring([(y0 + 0.02, z0 + 0.345), (y0 + 0.42, z0 + 0.345)], MYX - 0.83, MYX + 0.83, 0.075, 0.05, 18, 3)
        E.solid("rm_cush", v, f, m["ri_cush"], r)
        # shelf with a few things of ours
        bx("rm_sh", (x1 - 0.11, 2.05, z0 + 1.02), (0.20, 1.10, 0.025), m["ri_oak"], r, 0.003)
        rr = random.Random(5)
        y = 1.55
        for i in range(9):
            w_, h_ = rr.uniform(0.022, 0.042), rr.uniform(0.15, 0.21)
            bx("rm_book", (x1 - 0.10, y + w_ / 2, z0 + 1.033 + h_ / 2), (0.13, w_, h_), m[("ri_viold", "ri_greend", "ri_navyd", "ri_leath", "ri_cream")[i % 5]], r, 0.002)
            y += w_ + 0.002
        A.lathe("rm_ball", [(0.075 * S(a) + 0.0001, 0.075 - 0.075 * C(a)) for a in np.linspace(0, PI, 20)], m["ri_cush"], r, (x1 - 0.10, 2.36, z0 + 1.033), 32, False)
        e = self.lamp = H.empty("rm_lamp", r)
        E.tubes("rm_cord", np.array([[(0, 0, 0.02), (0, 0, -0.26)]]), 0.004, m["ri_stone"], e, 8)
        self.ball = A.lathe("rm_globe", [(0.0001 + 0.115 * S(a), -0.36 + 0.105 * C(a)) for a in np.linspace(0.12, PI, 26)], m["ri_globe"], e, (0, 0, 0), 48, False)
        A.lathe("rm_gc", [(0.0001, -0.235), (0.030, -0.238), (0.032, -0.262), (0.0001, -0.264)], m["ri_brass"], e, (0, 0, 0), 24, False)
        self.ball.visible_shadow = False
        self.at = V3((2.05, 1.95, z1))
        self.li = BZ.lamp("rm_light", "POINT", (1.0, 0.72, 0.44), 0.0, 0.10)
        self.li.parent = None
        self.set(0.0)

    def set(self, t, breath=0.0, light=0.0):
        """breath: metres the ceiling comes down and goes up again."""
        b = breath * (0.5 - 0.5 * C(2 * PI * t / 5.6))
        z = RM[5] - self.hump * (b + 0.012)
        self.ceil.data.vertices.foreach_set("co", np.stack([self.gx, self.gy, z], -1).astype(np.float32).ravel()), self.ceil.data.update()
        w = 0.030 * S(2 * PI * t / 5.6 + 0.8) * min(1.0, breath / 0.05)
        self.lamp.matrix_world = tr(self.at + V3((0, 0, -b - 0.010))) @ rot(w, 4, "Y") @ rot(0.6 * w, 4, "X")
        self.li.matrix_world = tr(self.lamp.matrix_world @ V3((0, 0, -0.36)))
        self.li.data.energy = light


# ---------------------------------------------------------------- the field, the pipe, the paper, the board
def fieldz(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return 0.05 * np.sin(x * 0.31) * np.sin(y * 0.27 + 1) + 0.025 * np.sin(x * 0.9 + y * 0.6) + 0.6 * sm((np.abs(x - FX - 25) - 48) / 20) - 1.5 * sm((y - 34) / 30)


class Field:
    """Snow, a few firs, a haystack (at FX, 0) and a garden wall with a pipe through it (at WX, the wall along X at y = 0)."""

    def __init__(self, m, par):
        r = self.root = H.empty("fd", par)
        X, Y = np.meshgrid(np.linspace(FX - 70, FX + 130, 240), np.linspace(-40, 74, 170))
        SA.gridfast("fd_g", X, Y, fieldz(X, Y), m["ri_snow"]).parent = r
        import tackle as TK
        rr = random.Random(3)
        TK.firs("fd_f", dict(m, hk_fir=m["ri_fir"]), r, [(FX + rr.uniform(-60, 110), rr.uniform(26, 52), -1.0, rr.uniform(5, 10)) for _ in range(38)] + [(FX - 16, 14, -0.3, 6.5), (FX + 13, 19, -0.3, 8.0)], 7)
        # the haystack: a round one, combed downward, with a hat of snow
        e = self.hay = H.empty("fd_h", r, (FX, 0, float(fieldz(FX, 0)) - 0.05))
        prof = lambda u: (np.interp(u, (0, 0.12, 0.45, 0.72, 0.90, 1.0), (1.30, 1.42, 1.36, 1.02, 0.52, 0.10)), 3.05 * u)    # noqa: E731
        A.lathe("hy_b", [(0.95 * prof(u)[0], prof(u)[1]) for u in np.linspace(0, 1, 40)], m["ri_hay"], e, (0, 0, 0), 64, True)
        g = np.random.default_rng(2)
        n = 15000
        u, a, L = g.random(n) ** 0.85, g.uniform(0, 2 * PI, n), g.uniform(0.16, 0.42, n)
        P = np.empty((n, 4, 3))
        for j in range(4):
            q = np.clip(u - L * j / 3 / 3.05, 0.0, 1)
            rad = np.array(prof(q)[0]) * (0.955 + 0.02 * g.random(n)) + 0.030 * (j / 3) + 0.020 * g.random(n)
            w = a + (g.random(n) - 0.5) * 0.10 * j / 3
            P[:, j] = np.stack([rad * np.cos(w), rad * np.sin(w), 3.05 * q], 1)
        E.tubes("hy_s", P, 0.0045, m["ri_straw"], e, 3)
        rows = []
        for j, k in enumerate(np.linspace(0, 1, 26)):
            row = []
            for i in range(72):
                w = 2 * PI * i / 72
                lo = 0.66 + 0.035 * S(3 * w + 1) + 0.022 * S(7 * w)
                q = lo + (1.0 - lo) * k
                th = 0.15 * math.sqrt(max(0.0, 1 - (1 - min(1, k / 0.22)) ** 2)) + 0.03
                rr_, z = float(prof(q)[0]), 3.05 * q
                row.append(((rr_ + th * (1 - 0.45 * k)) * C(w), (rr_ + th * (1 - 0.45 * k)) * S(w), z + th * (0.25 + 0.9 * k)))
            rows.append(row)
        D.loft("hy_c", rows, m["ri_cap"], e, cap=True)
        # the wall and the pipe
        e = self.wall = H.empty("fd_w", r, (WX, 0, 0))
        c = [(0.075 * C(a_), 0.155 + 0.075 * S(a_)) for a_ in np.linspace(0, 2 * PI, 40, endpoint=False)]
        o = A.flat("fd_walc", [(-7, -0.2), (7, -0.2), (7, 1.16), (-7, 1.16)], [c], 0.36, m["ri_wallst"], None, 0.0, 0.0)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))        # stones lie in rows along the wall, not along the drawing
        me.transform(rot(PI / 2, 4, "X"))
        bpy.data.objects.remove(o)
        o = bpy.data.objects.new("fd_wall", me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = e
        v, f = capring([(-0.25, 1.165), (0.25, 1.165)], -7.1, 7.1, 0.17, 0.10, 40, 5)
        E.solid("fd_wc", v, f, m["ri_cap"], e)
        P_ = [(0.056, -0.34), (0.056, 0.34), (0.074, 0.34), (0.074, 0.26), (0.0715, 0.25), (0.0715, -0.25), (0.074, -0.26), (0.074, -0.34), (0.056, -0.34)]
        o = A.lathe("fd_pipe", P_, m["ri_clay"], e, (0, 0, 0), 48, False)
        o.matrix_local = tr((0, 0, 0.155)) @ rot(-PI / 2, 4, "X")
        # snow drifted up to the pipe on both sides, so that the prints can walk in and out
        X, Y = np.meshgrid(np.linspace(-3.0, 3.0, 90), np.linspace(-3.4, 3.4, 130))
        k = np.exp(-(X / 0.9) ** 2)
        Z = 0.098 * np.clip(1 - np.maximum(0, np.abs(Y) - 0.55) / 2.6, 0, 1) * (0.55 + 0.45 * k) + 0.010 * np.sin(5 * X) * np.sin(4 * Y)
        Z = np.where(np.abs(Y) < 0.20, -0.1, Z) - 0.05 * sm((np.maximum(np.abs(X) / 3.0, np.abs(Y) / 3.4) - 0.75) / 0.25)
        self.dr = (X, Y, Z)
        SA.gridfast("fd_dr", X + WX, Y, Z + fieldz(X + WX, Y), m["ri_near"]).parent = r

    @staticmethod
    def drift(y):
        """Height of the snow in the line of the prints beside the wall."""
        return 0.098 * max(0.0, min(1.0, 1 - max(0.0, abs(y) - 0.55) / 2.6)) + 0.010 * 0.0 + float(fieldz(WX, y))


class Paper:
    """The newspaper in two hands (mittens). set(M): its middle, looking down -Y of M."""

    def __init__(self, m):
        n, k = 26, 20
        P = [[((u - 0.5) * 0.42, 0.030 * (2 * u - 1) ** 2 - 0.030 - 0.010 * S(5 * v_ + 3 * u) * (1 - (2 * u - 1) ** 2) - 0.05 * max(0.0, v_ - 0.75) ** 1.5, (v_ - 0.5) * 0.56) for u in np.linspace(0, 1, k)] for v_ in np.linspace(0, 1, n)]
        UV = [[(u, v_) for u in np.linspace(0, 1, k)] for v_ in np.linspace(0, 1, n)]
        import belle as BL
        self.o = BL.sheet("rp_news", P, UV, m["ri_news"])
        self.hands = [B.Hand(f"rp_h{i}", m["ri_mitt"], m["ri_mitt"], s, 0.86, 0.94, 1.28) for i, s in enumerate((1, -1))]
        for h in self.hands:
            for q in h.nob if isinstance(h.nob, (list, tuple)) else [h.nob]:
                q.hide_render = q.hide_viewport = True
        self.arms = [A.lathe(f"rp_sl{i}", [(0.0001, -0.030), (0.036, -0.030), (0.043, -0.034), (0.045, -0.046), (0.044, -0.075), (0.047, -0.16), (0.053, -0.30), (0.058, -0.52), (0.0001, -0.52)], m["ri_green"], None, (0, 0, 0), 30) for i in range(2)]
        self.set()

    def objs(self):
        return [self.o] + [h.ob for h in self.hands] + self.arms

    def set(self, M=None):
        self.o.matrix_world = FAR if M is None else M
        for i, h in enumerate(self.hands):
            if M is None:
                h.place(None)
                self.arms[i].matrix_world = FAR
                continue
            s = (1, -1)[i]
            h.set((0.05, 0.04, 0.05, 0.08), 0.42)                # the fingers behind the page, the thumb in front
            R = M.to_3x3()
            F_ = (R @ V3((-s * 0.86, 0.0, 0.50))).normalized()
            n = (R @ V3((-s * 0.04, -1.0, 0.02))).normalized()
            G_ = B.grip(M @ V3((s * 0.268, 0.030, -0.075)), F_, n)
            h.place(G_)
            self.arms[i].matrix_world = G_


class School:
    """A blackboard on a wall, a ledge with chalk."""
    AT_ = V3((FX, -200.0, 0.0))

    def __init__(self, m):
        e = self.root = H.empty("sb", None, tuple(self.AT_))
        E.solid("sb_w", [(-5, 0, 0.98), (5, 0, 0.98), (5, 0, 4), (-5, 0, 4)], [(0, 1, 2, 3)], m["ri_school"], e, False), E.solid("sb_p", [(-5, -0.02, 0), (5, -0.02, 0), (5, -0.02, 0.98), (-5, -0.02, 0.98)], [(0, 1, 2, 3)], m["ri_schoolp"], e, False)
        bx("sb_r", (0, -0.025, 0.98), (10, 0.05, 0.05), m["ri_oak"], e, 0.005)
        Q.plane("sb_f", -5, 5, -6, 0, 0, m["ri_floor"], 2, 2, e, 1)
        VD.leaflet("sb_b", [(-1.30, -0.045, 1.02), (1.30, -0.045, 1.02), (1.30, -0.045, 2.45), (-1.30, -0.045, 2.45)], [(0, 0), (1, 0), (1, 1), (0, 1)], m["ri_board"], e)
        BZ.boxes("sb_fr", [(tr((x, -0.045, 1.735)), (0.07, 0.07, 1.57)) for x in (-1.335, 1.335)] + [(tr((0, -0.045, z)), (2.60, 0.069, 0.07)) for z in (0.985, 2.485)] + [(tr((0, -0.095, 0.945)), (2.40, 0.11, 0.022))], m["ri_oak"], e)
        for i, x in enumerate((-0.7, -0.62, 0.55)):
            A.lathe("sb_c", [(0.0001, 0), (0.006, 0), (0.006, 0.07), (0.0001, 0.07)], m["ri_woolw"], e, (0, 0, 0), 10, False).matrix_local = tr((x, -0.10, 0.963)) @ rot(PI / 2, 4, "Y") @ rot(0.2 * i, 4, "X")


# ---------------------------------------------------------------- people
def _coat(m, name, k, style, hair, coat, dark, mitt, wool, scarf, pom):
    real = VI.VA.Head
    VI.VA.Head = lambda nm, mm, par, hr, st, iris, cu: real(nm, mm, par, hr, style, iris, False)
    try:
        p = VI._kid(m, name, k, "bz_sk3", mitt, mitt, "bz_grn", hair, coat, "bz_boot", "bz_jean", False)
    finally:
        VI.VA.Head = real
    MC.boots(p, m, "bz_boot", 0.235), VI._dress(p, m, coat, VI.COAT, dark, 0.0, 0.0, 1.0)
    g, zs = p.g.root, p.g.zs
    q = lathe(name + "_sc", [(0.062, -0.026), (0.092, -0.030), (0.104, -0.012), (0.105, 0.010), (0.098, 0.030), (0.084, 0.042), (0.070, 0.040), (0.062, 0.026)], m[scarf], g, (0, 0.002, zs + 0.006), 64, False)
    q.scale = (1.06, 1.0, 1.0)
    D.loft(name + "_se", [[(0.050 + 0.030 * C(a) + 0.012 * u, -0.108 - 0.040 * math.sin(PI * min(1, u * 1.4)) ** 0.6 + 0.0080 * S(a) - 0.010 * u, zs - 0.010 - 0.235 * u) for a in np.linspace(0, 2 * PI, 20, endpoint=False)] for u in np.linspace(0, 1, 14)], m[scarf], g, cap=True)
    BA.cap(m, p, wool, pom, name + "_cap")
    return p


def me_(m):
    """Me: ten, a bottle-green coat, cream scarf and cap."""
    return _coat(m, "tor", 0.90, "boy", "bz_hair2", "ri_green", "ri_greend", "ri_mitt", "ri_cream", "ri_cream", None)


def sis_(m):
    """My sister: six, violet, a white pompom."""
    return _coat(m, "ida", 0.72, "parted", "bz_hair2", "ri_viol", "ri_viold", "ri_mittv", "ri_wool", "ri_cream", "ri_woolw")


def _night(m, name, k, style, key, dark):
    real = VI.VA.Head
    VI.VA.Head = lambda nm, mm, par, hr, st, iris, cu: real(nm, mm, par, hr, style, iris, False)
    try:
        p = VI._kid(m, name, k, "bz_sk3", "bz_hd3", "bz_nl", "bz_grn", "bz_hair2", key, dark, key, False)
    finally:
        VI.VA.Head = real
    VI._dress(p, m, key, BC.PYJ, dark, 0.0, 0.0, 1.0)
    lathe(name + "_nb", [(0.060, 1.298), (0.070, 1.302), (0.072, 1.318), (0.062, 1.324)], m[dark], p.g.root, (0, 0.002, 0), 48, False)
    for i in range(4):
        SA.BY_ball(name + "_bt", 0.0085, m["ri_woolw"], p.g.root, 16, 12).location = (0, -0.137 + 0.012 * (i == 0), 1.215 - 0.105 * i)
    return p


def men_(m):
    """Me at night, in striped pyjamas."""
    return _night(m, "ton", 0.90, "boy", "ri_pyj", "ri_pyjd")


def sisn_(m):
    return _night(m, "idn", 0.72, "parted", "ri_pyjv", "ri_pyjvd")


def post_(m):
    """The postman: navy, a cap with a badge, a bag."""
    p = BA.man(m, "post96", 1.00, (0.470, 0.280, 0.200), "ri_navy", "ri_navyd", "bz_hair", "deacon", (((0.044, -0.056, -0.034), (0.0060, -0.0030, 0.0010), 0.030), ((-0.044, -0.056, -0.034), (-0.0060, -0.0030, 0.0010), 0.030)), 33)
    BA.nohat(p)
    GN.ballcap(p.hat, m, "ri_navy", "ri_navyd", 1.02), GN.band(p.hat, m, "ri_navyd", 0.0975, 0.004, 0.030)
    q = lathe("po_bd", [(0.0001, 0.006), (0.010, 0.005), (0.014, 0.0), (0.0001, 0.0)], m["ri_brass"], p.hat, (0, 0, 0), 20, False)
    q.matrix_local = tr((0, -0.114, 0.040)) @ rot(PI / 2 + 0.2, 4, "X")
    g = p.g.root
    for i in range(4):
        lathe("po_bt", [(0.0001, 0.006), (0.009, 0.004), (0.011, 0.0), (0.0001, 0.0)], m["ri_brass"], g, (0, 0, 0), 18, False).matrix_local = tr((0.0, -0.1485 + 0.006 * abs(i - 1.5), 1.215 - 0.095 * i)) @ rot(PI / 2, 4, "X")
    bx("po_bag", (0.265, -0.02, 0.86), (0.115, 0.34, 0.26), m["ri_leath"], g, 0.02), bx("po_flap", (0.327, -0.02, 0.905), (0.016, 0.33, 0.17), m["ri_leath"], g, 0.006)
    D.tube("po_str", D.bez([V3(q) for q in ((0.262, -0.02, 0.985), (0.170, -0.150, 1.10), (0.000, -0.172, 1.235), (-0.110, -0.110, 1.330), (-0.125, 0.020, 1.345))], 26), 0.0105, m["ri_leath"], g)
    return p


def dad_(m):
    p = BA.man(m, "dad96", 0.98, (0.480, 0.290, 0.210), "ri_jump", "bz_jean", "bz_hair2", "deacon", (((0.044, -0.056, -0.034), (0.0050, -0.0030, 0.0010), 0.030), ((-0.044, -0.056, -0.034), (-0.0050, -0.0030, 0.0010), 0.030)), 12)
    BA.nohat(p)
    TG.manhair(p, m, "bz_hair2", 7, 1)
    return p


def miss_(m):
    import school as SC
    return SC.Miss(dict(m, skold=m["bz_sk3"], nnail=m["bz_nl"], misscard=m["ri_card"], missskirt=m["ri_skirt"], h_grey=m["bz_grey"], leather=m["ri_leath"], sbrass=m["ri_brass"], iris=m["bz_iris"]))


def mug_(m, name="rg_mug"):
    e = H.empty(name)
    lathe(name + "_o", [(0.0001, 0.0), (0.036, 0.0), (0.040, 0.004), (0.041, 0.086), (0.0395, 0.090), (0.0365, 0.086), (0.035, 0.006), (0.0001, 0.005)], m["ri_mug"], e, (0, 0, 0), 48, False)
    lathe(name + "_c", [(0.0001, 0.0740), (0.0362, 0.0740)], m["ri_tea"], e, (0, 0, 0), 32, False)
    D.tube(name + "_h", D.bez([V3((0.038, 0, 0.074)), V3((0.075, 0, 0.082)), V3((0.080, 0, 0.022)), V3((0.038, 0, 0.018))], 20), 0.0055, m["ri_mug"], e)
    e.matrix_world = FAR
    return e


def lolly(m, name="rg_lol"):
    """Ice on a stick, in the middle of winter."""
    e = H.empty(name)
    D.loft(name + "_i", [[(0.021 * w * C(a), 0.0105 * w * S(a), z) for a in np.linspace(0, 2 * PI, 28, endpoint=False)] for z, w in ((0.045, 0.70), (0.048, 0.95), (0.06, 1.0), (0.10, 0.97), (0.120, 0.86), (0.131, 0.60), (0.135, 0.20))], m["ri_ice"], e, cap=True)
    bx(name + "_s", (0, 0, 0.012), (0.010, 0.0026, 0.075), m["ri_stick"], e, 0.001)
    e.matrix_world = FAR
    return e


def dust(m, n=1600):
    """What flies up when somebody steps into fresh snow: fine, and too light for a shadow."""
    q = BA.Flocks("ri_pow", n, m["ri_flake"], 0.0052, 8)
    q.o.visible_shadow = False
    return q


def objs_(p):
    return p.objs() if hasattr(p, "objs") else [o for o in fam(p.g.root) if o.type in ("MESH", "CURVE")]


class Snowing:
    """Flakes round the camera. set(cam matrix, t, how many)."""

    def __init__(self, m, n=2600):
        self.n, g = n, np.random.default_rng(9)
        self.b, self.w = g.random((n, 3)), g.uniform(0, 6.3, (n, 2))
        self.sp = g.uniform(0.75, 1.25, n)
        self.f = BA.Flocks("ri_flk", n, m["ri_flake"], 0.017, 6)
        self.o = self.f.o
        self.f.set()

    def set(self, M=None, t=0.0, k=1.0, box=(7.0, 9.0, 8.0), near=0.9):
        if M is None or k <= 0:
            self.f.set()
            return
        c = np.array(M.translation)
        d = np.array(M.to_3x3() @ V3((0, 0, -1)))
        L = np.array(box)
        mid = c + d * L[1] * 0.5
        P = self.b * L + np.stack([0.35 * np.sin(0.9 * t + self.w[:, 0]) + 0.25 * t, 0.30 * np.sin(0.7 * t + self.w[:, 1]), -1.15 * t * self.sp], 1)
        P = (P - (mid - L / 2)) % L + (mid - L / 2)
        r = P - c
        bad = ((r * d).sum(1) < near) | (np.arange(self.n) > k * self.n)
        P[bad] = (0, 0, -500)
        self.f.set(P)

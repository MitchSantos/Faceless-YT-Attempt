"""A modern car on a straight road through dry corn at night, an old pickup that will not leave it alone, two gas stations, and what sits in the back.
Everything is in the car's space: the car stands at the origin and looks along +Y; the road moves under it and repeats every 48 metres."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import bengal as B
import birch as BI
import car as K
import detail as D
import eire as E
import hag as H
import hunan as HU
import station as Q
import timber as TI
import village as V
import wheat as W

C, S, PI = math.cos, math.sin, math.pi
FAR, V3 = B.FAR, Vector
tr, rot = Matrix.Translation, Matrix.Rotation
L = 48.0                                   # the road repeats
MIR = V3((0.0, 0.425, 1.345))              # the mirror
ICON = V3((0.020, 0.566, 1.022))           # the little red light
BACKWIN = V3((0.0, -1.68, 1.200))
HAZE = 0.021


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def fam(o):
    return [o] + [x for c in o.children for x in fam(c)]


def bx(name, c, s, m, par=None, bevel=0.006, rt=(0, 0, 0)):
    return Q.bx(name, c, s, m, par, bevel, rt)


def pillow(name, rings, m, par, n=56, sq=0.62):
    """Rings (centre, half width x, half depth, axis): soft boxes. axis "z": depth runs in y; "y": depth runs in z."""
    rows = []
    for (x, y, z), w, d, ax in rings:
        row = []
        for i in range(n):
            a = 2 * PI * i / n
            p, q = (math.copysign(abs(v) ** sq, v) for v in (C(a), S(a)))
            row.append((x + p * w, y + q * d, z) if ax == "z" else (x + p * w, y, z + q * d))
        rows.append(row)
    return D.loft(name, rows, m, par)


# ---------------------------------------------------------------- materials
def mirrormat():
    m = bpy.data.materials.new("n_mirror")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value, b["Metallic"].default_value, b["Roughness"].default_value = (0.80, 0.82, 0.84, 1), 1.0, 0.0
    return m


def skin(name, col, dark, line):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    at, sp, tc, no = (nt.nodes.new(k) for k in ("ShaderNodeAttribute", "ShaderNodeSeparateColor", "ShaderNodeTexCoord", "ShaderNodeTexNoise"))
    at.attribute_name = "c"
    nt.links.new(at.outputs["Color"], sp.inputs[0]), nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 26, 8
    src = None
    for fac, a, c in ((no.outputs["Fac"], (*col, 1), (*[q * 0.70 for q in col], 1)), (sp.outputs[0], None, (*dark, 1)), (sp.outputs[1], None, (*line, 1))):
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(fac, mx.inputs["Factor"])
        if src is None:
            mx.inputs["A"].default_value = a
        else:
            nt.links.new(src, mx.inputs["A"])
        mx.inputs["B"].default_value = c
        src = mx.outputs["Result"]
    nt.links.new(src, b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.25, 0.002
    nt.links.new(no.outputs["Fac"], bp.inputs["Height"]), nt.links.new(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.42, 0.45
    return m


def mats():
    m = dict(TI.mats())
    g = Q.gloss
    m.update(
        road=D.mat("n_road", (0.082, 0.078, 0.080), 0.86, (0.050, 0.047, 0.050), 7, 0.35), shoulder=D.mat("n_gravel", (0.200, 0.170, 0.130), 0.95, (0.105, 0.085, 0.064), 24, 1.0), soil=D.mat("n_soil", (0.105, 0.075, 0.050), 0.95, (0.055, 0.038, 0.026), 5, 1.0),
        yellow=D.mat("n_yellow", (0.62, 0.38, 0.05), 0.6, (0.42, 0.25, 0.03), 14, 0.2), white=D.mat("n_white", (0.56, 0.55, 0.50), 0.6, (0.34, 0.33, 0.30), 12, 0.2),
        leaf=D.mat("n_leaf", (0.560, 0.400, 0.175), 0.72, (0.350, 0.230, 0.090), 9, 0.3), stalk=D.mat("n_stalk", (0.400, 0.300, 0.130), 0.7, (0.230, 0.160, 0.070), 12, 0.4), husk=D.mat("n_husk", (0.640, 0.500, 0.260), 0.7, (0.440, 0.310, 0.130), 14, 0.3),
        crop=D.mat("n_crop", (0.240, 0.165, 0.070), 0.95, (0.105, 0.070, 0.030), 3.2, 1.0), pole=D.mat("n_pole", (0.090, 0.066, 0.050), 0.9, (0.045, 0.033, 0.026), 6, 0.8),
        plastic=g(D.mat("n_plastic", (0.030, 0.030, 0.034), 0.55, (0.024, 0.024, 0.027), 160, 0.05), 0.52, 0.35), soft=D.mat("n_soft", (0.046, 0.045, 0.050), 0.8, (0.036, 0.035, 0.040), 130, 0.06), fabric=D.mat("n_fabric", (0.105, 0.102, 0.112), 0.95, (0.070, 0.068, 0.076), 240, 0.12),
        piping=D.mat("n_piping", (0.170, 0.165, 0.175), 0.8), lining=D.mat("n_lining", (0.150, 0.145, 0.140), 0.95, (0.125, 0.120, 0.116), 160, 0.05), black=D.mat("n_black", (0.006, 0.006, 0.007), 0.85), piano=g(D.mat("n_piano", (0.008, 0.008, 0.010), 0.10), 0.10, 0.6),
        rubber=D.mat("n_rubber", (0.012, 0.012, 0.012), 0.8, (0.020, 0.019, 0.018), 20, 0.3), chrome=K._metal(D.mat("n_chrome", (0.60, 0.60, 0.60), 0.16, (0.50, 0.50, 0.50), 6), 1.0), steel=K._metal(D.mat("n_steel", (0.30, 0.30, 0.31), 0.36, (0.18, 0.17, 0.17), 9, 0.2), 1.0),
        belt=D.mat("n_belt", (0.028, 0.028, 0.031), 0.7, (0.018, 0.018, 0.020), 300, 0.4), buckle=D.mat("n_buckle", (0.45, 0.030, 0.022), 0.45), paint=g(D.mat("n_paint", (0.052, 0.064, 0.090), 0.24, (0.046, 0.056, 0.080), 3), 0.20, 0.6),
        glass=g(D.mat("n_glass", (0.006, 0.008, 0.012), 0.06), 0.05, 0.6), cream=g(D.mat("n_cream", (0.420, 0.370, 0.270), 0.42, (0.270, 0.205, 0.130), 2.6, 0.2), 0.36, 0.5), rust=D.mat("n_rust", (0.200, 0.095, 0.045), 0.7, (0.110, 0.052, 0.028), 8, 0.6),
        lamp0=D.mat("n_lamp0", (0.50, 0.50, 0.46), 0.15), mirror=mirrormat(), thing=skin("n_thing", (0.300, 0.305, 0.325), (0.040, 0.034, 0.042), (0.020, 0.012, 0.016)), rag=D.mat("n_rag", (0.022, 0.020, 0.025), 0.95, (0.012, 0.011, 0.014), 30, 0.9), claw=g(D.mat("n_claw", (0.150, 0.130, 0.110), 0.35), 0.3, 0.5),
        mine=D.mat("n_mine", (0.480, 0.310, 0.215), 0.55, (0.400, 0.245, 0.165), 40, 0.12), nail=D.mat("n_nail", (0.560, 0.390, 0.310), 0.35), hoodie=D.mat("n_hoodie", (0.080, 0.105, 0.150), 0.95, (0.055, 0.074, 0.108), 120, 0.4),
        concrete=D.mat("n_concrete", (0.330, 0.320, 0.300), 0.9, (0.210, 0.200, 0.185), 5, 0.4), metalw=g(D.mat("n_metalw", (0.560, 0.555, 0.540), 0.45, (0.400, 0.395, 0.380), 2.4, 0.1), 0.42, 0.4), pumpred=g(D.mat("n_pumpred", (0.380, 0.045, 0.030), 0.35, (0.260, 0.030, 0.022), 3, 0.1), 0.3, 0.5), brick=D.mat("n_brick", (0.260, 0.225, 0.190), 0.9, (0.170, 0.140, 0.115), 9, 0.5))
    m['thingh'] = m['thing'].copy()
    nt = m['thingh'].node_tree
    for n_ in [n_ for n_ in nt.nodes if n_.type == 'ATTRIBUTE']:
        nt.nodes.remove(n_)
    for n_ in nt.nodes:
        if n_.type == 'SEPARATE_COLOR':
            n_.inputs[0].default_value = (0, 0, 0, 1)
    for k, c in dict(own=(1.0, 0.95, 0.86), mytail=(1.0, 0.040, 0.020), eye=(0.86, 0.95, 0.80), stripe=(1.0, 0.30, 0.10), red=(1.0, 0.045, 0.020), tail=(1.0, 0.040, 0.020), hi=(1.0, 0.93, 0.76), amber=(1.0, 0.42, 0.06), dash=(0.62, 0.80, 1.0), panel=(1.0, 0.97, 0.90), window=(1.0, 0.80, 0.50), dome=(1.0, 0.86, 0.66), shine=(0.80, 0.95, 0.72), screen=(0.10, 0.16, 0.26), sign=(1.0, 0.90, 0.72)).items():
        m[k], m[k + "k"] = V.emit("n_" + k, c, 1.0)
    m["red"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.004, 0.004, 1)
    for k in ("road", "shoulder", "soil", "yellow", "white", "leaf", "stalk", "husk", "crop", "pole"):
        BI.air(m[k], HAZE)
    for k in ("leaf", "husk"):
        W._translucent(m[k], 0.30)
    return m


# ---------------------------------------------------------------- the corn and the road
def corn(rng, m, n=5):
    """One metre of a row: dead stalks, leaves that hang, an ear, a broken tassel."""
    v, f, k = [], [], []

    def strip(P, X, w, mi, fold=0.0):
        b = len(v)
        for p, x, ww in zip(P, X, w):
            up = V3((0, 0, 1))
            for q in (-1, 0, 1):
                v.append(tuple(p + x * ww * q + up * abs(q) * fold * ww))
        for j in range(len(P) - 1):
            for q in (0, 1):
                f.append((b + 3 * j + q, b + 3 * j + q + 1, b + 3 * j + q + 4, b + 3 * j + q + 3)), k.append(mi)

    def rod(P, r, mi, n_=5):
        b = len(v)
        for p, rr in zip(P, r):
            for i in range(n_):
                a = 2 * PI * i / n_
                v.append((p.x + C(a) * rr, p.y + S(a) * rr, p.z))
        for j in range(len(P) - 1):
            for i in range(n_):
                f.append((b + j * n_ + i, b + j * n_ + (i + 1) % n_, b + (j + 1) * n_ + (i + 1) % n_, b + (j + 1) * n_ + i)), k.append(mi)
    for i in range(n):
        o = V3((rng.gauss(0, 0.05), -0.5 + (i + rng.uniform(0.3, 0.7)) / n, 0))
        h, ln = rng.uniform(1.95, 2.45), V3((rng.gauss(0, 0.07), rng.gauss(0, 0.07), 0))
        ax = lambda z: o + ln * (max(0.0, z) / h) ** 1.6 + V3((0, 0, z))    # noqa: B023, E731
        rod([ax(z) for z in (-0.05, 0.5, 1.0, 1.5, h * 0.86, h)], (0.015, 0.014, 0.012, 0.010, 0.006, 0.003), 1)
        a0 = rng.uniform(0, 6.28)
        for j in range(10):
            z0 = 0.30 + (h - 0.55) * j / 9
            a = a0 + PI * j + rng.gauss(0, 0.45)
            d, x = V3((C(a), S(a), 0)), V3((-S(a), C(a), 0))
            ll, rise, drop = rng.uniform(0.42, 0.78) * (0.75 + 0.25 * S(PI * j / 9)), rng.uniform(0.05, 0.42), rng.uniform(0.35, 0.95)
            P = [ax(z0) + d * ll * (u ** 0.85) * (1 - 0.28 * drop * u) + V3((0, 0, ll * (rise * 2.2 * u - (rise * 1.6 + drop) * u * u))) for u in [q / 6 for q in range(7)]]
            tw = rng.gauss(0, 0.8)
            X = [x * C(tw * u) + V3((0, 0, 1)) * S(tw * u) for u in [q / 6 for q in range(7)]]
            strip(P, X, [0.030 * w for w in (0.55, 1.0, 1.05, 0.95, 0.75, 0.45, 0.06)], 0, 0.5)
        if rng.random() < 0.8:                                  # an ear in its husk
            z0, a = rng.uniform(0.95, 1.30), rng.uniform(0, 6.28)
            d = V3((C(a) * 0.55, S(a) * 0.55, rng.choice((0.85, -0.7)))).normalized()
            rod([ax(z0) + d * q for q in (0.0, 0.03, 0.09, 0.16, 0.21, 0.25)], (0.010, 0.022, 0.028, 0.024, 0.013, 0.003), 2, 7)
        for q in range(6):                                      # the tassel
            a = rng.uniform(0, 6.28)
            d = V3((C(a), S(a), 0)) * rng.uniform(0.03, 0.16)
            strip([ax(h - 0.04), ax(h) + d * 0.5 + V3((0, 0, 0.11)), ax(h) + d + V3((0, 0, 0.17 + rng.uniform(-0.06, 0.05)))], [V3((-S(a), C(a), 0))] * 3, (0.004, 0.006, 0.003), 2)
    me = bpy.data.meshes.new("n_corn")
    me.from_pydata(v, [], f)
    for q in ("leaf", "stalk", "husk"):
        me.materials.append(m[q])
    me.polygons.foreach_set("material_index", k)
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.update()
    return me


def rows(name, meshes, spots, par):
    """spots: (x, y, scale, turn) of metre pieces."""
    g = [[] for _ in meshes]
    r = random.Random(3)
    for s in spots:
        g[r.randrange(len(meshes))].append((s[0], s[1], 0.0, s[2], s[3]))
    for i, (me, sp) in enumerate(zip(meshes, g)):
        W.scatter(f"{name}{i}", me, sp).parent = par


def crown(name, x0, x1, y0, y1, m, par, z=1.92, cell=0.42):
    """The field from above, where single plants no longer count: a rough dark gold surface, period 48 in y."""
    nx, ny = max(2, int((x1 - x0) / cell)), max(2, int((y1 - y0) / cell))

    def f(u, v):
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
        a = 2 * np.pi * y / L
        n = np.array([noise.noise((xx * 1.3, C(q) * 9.0, S(q) * 9.0)) + 0.8 * noise.noise((xx * 3.1, C(q) * 23.0, S(q) * 23.0 + 5)) for xx, q in zip(x, a)])
        return x, y, z + 0.26 * n + 0.10 * np.cos(2 * np.pi * x / 0.76)
    o = V.grid(name, nx, ny, f, m)
    o.parent = par
    return o


class Road:
    """Two lanes, dry corn on both sides, poles, reflectors. set(metres driven)."""
    Y0, Y1 = -112, 176

    def __init__(self, m, meshes):
        r = self.root = H.empty("n_road")
        n = int((self.Y1 - self.Y0) / L)
        ys = [self.Y0 + L * q for q in range(n + 1)]
        crown_ = lambda x: 0.045 * (1 - (x / 3.7) ** 2)    # noqa: E731
        self.off = 1.80                                         # the car keeps to the right lane: the middle of the road is this far to its left
        for a, b, q, z in ((-3.7, 3.7, "road", 0.0), (-3.55, -3.45, "white", 0.004), (3.45, 3.55, "white", 0.004)):
            K.sheet("n_asph", lambda u, v, a=a, b=b, z=z: ((a + (b - a) * u) - self.off, ys[0] + (ys[-1] - ys[0]) * v, 0.045 * (1 - ((a + (b - a) * u) / 3.7) ** 2) + z), 9, 80, m[q], r)
        for y in np.arange(ys[0], ys[-1], 12.0):                # the broken line in the middle
            K.sheet("n_dash", lambda u, v, y=y: (-0.055 + 0.11 * u - self.off, y + 3.0 * v, crown_(0) + 0.004 + 0 * u), 2, 4, m["yellow"], r)
        self.side = {-1: H.empty("n_left", r), 1: H.empty("n_right", r)}
        for s in (-1, 1):
            def bank(u, v, s=s):
                o = 3.68 + 2.9 * u
                a = 2 * np.pi * (ys[0] + (ys[-1] - ys[0]) * v) / L
                z = -0.012 - 0.05 * K.ss((o - 3.7) / 0.5) - 0.16 * np.exp(-((o - 5.5) / 0.45) ** 2) + 0.018 * np.sin(a * 7 + o * 5) * K.ss((o - 4.2) / 0.6)
                return s * o - self.off, ys[0] + (ys[-1] - ys[0]) * v, z
            K.sheet("n_bank", bank, 14, 300, m["shoulder"], r)
            K.sheet("n_field", lambda u, v, s=s: (s * (6.5 + 7 * u) - self.off, ys[0] + (ys[-1] - ys[0]) * v, -0.05 + 0 * u), 3, 3, m["soil"], self.side[s])
            K.sheet("n_deep", lambda u, v, s=s: (s * 11.6 - self.off + 0 * u, ys[0] + (ys[-1] - ys[0]) * v, -0.1 + 1.95 * u), 2, 2, m["crop"], self.side[s])
            x0, x1 = sorted((s * 11.3 - self.off, s * 62 - self.off))
            crown("n_crown", x0, x1, ys[0], ys[-1], m["crop"], self.side[s], cell=0.9)
        for s in (-1, 1):
            sp = []
            for k in range(7):
                for q in range(int(L)):
                    rr = random.Random(q * 101 + k * 7 + (s > 0) * 5003)
                    jx, sc, a = rr.gauss(0, 0.05), rr.uniform(0.86, 1.10), rr.choice((0, PI)) + rr.gauss(0, 0.12)
                    sp += [(s * (6.75 + 0.76 * k) + jx - self.off, y + q + 0.5, sc, a) for y in ys[:-1]]
            rows(f"n_rows{s}", meshes, sp, self.side[s])
        for y in ys[:-1]:                                       # one pole and two reflector posts in every stretch
            D.tube("n_pole", [V3((8.6 - self.off, y + 20, -0.2)), V3((8.63 - self.off, y + 20, 4.4)), V3((8.6 - self.off, y + 20, 8.8))], 0.13, m["pole"], r)
            bx("n_arm", (8.6 - self.off, y + 20, 8.2), (2.3, 0.10, 0.13), m["pole"], r, 0.01)
            for xx in (-1.0, -0.45, 0.45, 1.0):
                D.tube("n_wire", [V3((8.6 + xx - self.off, y + 20 + L * q / 6, 8.35 - 1.1 * 4 * (q / 6) * (1 - q / 6))) for q in range(7)], 0.012, m["black"], r)
            for yy, s in ((8, 1), (32, 1), (20, -1), (44, -1)):
                bx("n_post", (s * 5.0 - self.off, y + yy, 0.42), (0.075, 0.045, 0.95), m["white"], r, 0.004), bx("n_glint", (s * 5.0 - self.off, y + yy - 0.026, 0.76), (0.050, 0.008, 0.090), m["amber"], r, 0.002)
        rt = set(fam(self.side[1]))
        self.right = [o for o in rt if o.type != "EMPTY"]
        self.all = [o for o in fam(r) if o.type != "EMPTY" and o not in rt]
        self.on = (True, True)

    def set(self, d, shift=0.0, on=True, right=True):
        self.root.location = (shift, -(d % L), 0)
        if (on, on and right) != self.on:
            for q, g in ((on, self.all), (on and right, self.right)):
                for o in g:
                    o.hide_render = not q
            self.on = (on, on and right)


# ---------------------------------------------------------------- the inside of the car
class Cabin:
    """dash(speed), belt(on), doors, mirror(camera, what to show), wheel."""

    def __init__(self, m, sc):
        self.m, r = m, H.empty("n_cabin")
        self.root = r
        pl, so = m["plastic"], m["soft"]
        prof = [(1.06, 0.960), (0.94, 0.985), (0.80, 1.000), (0.68, 1.004), (0.61, 0.992), (0.585, 0.965), (0.580, 0.900), (0.590, 0.840), (0.570, 0.790), (0.575, 0.740), (0.64, 0.66), (0.72, 0.60), (0.82, 0.40), (0.90, 0.20)]
        ys, zs, q = np.array([p[0] for p in prof]), np.array([p[1] for p in prof]), np.arange(len(prof))
        K.sheet("n_dashb", lambda u, v: ((u * 2 - 1) * 0.745, np.interp(v * (len(prof) - 1), q, ys) + 0.05 * (u * 2 - 1) ** 4, np.interp(v * (len(prof) - 1), q, zs)), 40, 72, so, r)
        D.tube("n_trim", [V3((x, 0.578 + 0.05 * (x / 0.745) ** 4, 0.866)) for x in np.linspace(-0.72, 0.72, 11)], 0.004, m["chrome"], r)
        for x in (-0.625, 0.17, 0.605):                         # vents
            bx("n_vent", (x, 0.583 + 0.05 * (x / 0.745) ** 4, 0.918), (0.115, 0.018, 0.058), m["black"], r, 0.012)
            for k in range(4):
                bx("n_slat", (x, 0.572 + 0.05 * (x / 0.745) ** 4, 0.898 + 0.0135 * k), (0.103, 0.010, 0.0035), pl, r, 0.001, (0.35, 0, 0))
        # what the driver reads
        g = self.clu = H.empty("n_cluster", r)
        g.matrix_local = tr((-0.36, 0.560, 0.952)) @ rot(-0.22, 4, "X")
        pillow("n_hood", [((0, 0.09, 0.012), 0.165, 0.052, "y"), ((0, 0.02, 0.014), 0.172, 0.058, "y"), ((0, -0.012, 0.016), 0.170, 0.056, "y")], so, g)
        bx("n_glassc", (0, -0.0135, 0.012), (0.300, 0.004, 0.092), m["piano"], g, 0.010)
        face = lambda name, body, size, mt, x, z, par, y=-0.0165: K.text(name, body, size, mt, (x, y, z), (PI / 2, 0, 0), par, font=FONT)    # noqa: E731
        self.speed = face("n_speed", "55", 0.058, m["dash"], 0.0, 0.016, g)
        face("n_mph", "MPH", 0.0115, m["dash"], 0.0, -0.022, g)
        for x, lab in ((-0.105, "E"), (0.105, "D")):
            face("n_lab", lab, 0.020 if lab == "D" else 0.012, m["dash"], x + (0.0 if lab == "D" else -0.030), 0.006, g)
        D.tube("n_arc", [V3((0.098 * 0 - 0.105 + 0.022 * C(a), -0.0165, 0.010 + 0.022 * S(a))) for a in np.linspace(3.6, -0.3, 7)], 0.0011, m["dash"], g)
        face("n_time", "2:47", 0.0125, m["dash"], 0.105, -0.022, g)
        self.beam = []                                          # the blue high-beam light on the panel
        # the screen in the middle: no signal
        c = H.empty("n_centre", r)
        c.matrix_local = tr((0.020, 0.560, 0.925)) @ rot(-0.16, 4, "X")
        bx("n_tab", (0, 0.006, 0), (0.232, 0.014, 0.138), m["piano"], c, 0.010), bx("n_lit", (0, -0.0015, 0), (0.216, 0.002, 0.122), m["screen"], c, 0.004)
        for k in range(5):                                      # an empty map: one road through nothing
            bx("n_grid", (-0.086 + 0.043 * k, -0.0030, 0), (0.0006, 0.0006, 0.118), m["dash"], c, 0.0)
        bx("n_way", (0.008, -0.0034, 0), (0.0050, 0.0008, 0.118), m["dash"], c, 0.0), bx("n_you", (0.008, -0.0044, -0.018), (0.0105, 0.0008, 0.0105), m["amber"], c, 0.0, (0, PI / 4, 0))
        face("n_nosig", "NO SIGNAL", 0.0105, m["dash"], -0.050, 0.047, c, -0.0036)
        # the strip above it, with the little red light
        k = H.empty("n_strip", r)
        k.matrix_local = tr(ICON) @ rot(-0.20, 4, "X")
        bx("n_stripb", (0, 0.012, 0), (0.150, 0.022, 0.040), m["piano"], k, 0.008), pillow("n_stripf", [((0, 0.10, -0.030), 0.095, 0.012, "y"), ((0, 0.030, -0.008), 0.092, 0.024, "y"), ((0, 0.006, -0.002), 0.086, 0.026, "y")], so, k)
        y = -0.0005
        self.icon = [K.disc("n_ihead", 0.0036, m["red"], None, 0, 0.0004, 24)]
        self.icon[0].parent, self.icon[0].matrix_local = k, tr((-0.020, y, 0.0092)) @ rot(PI / 2, 4, "X")
        self.icon.append(bx("n_ibody", (-0.020, y, -0.0010), (0.0110, 0.0006, 0.0128), m["red"], k, 0.0))
        self.icon.append(bx("n_iseat", (-0.0170, y, -0.0100), (0.0170, 0.0006, 0.0042), m["red"], k, 0.0))
        bx("n_ibelt", (-0.020, y - 0.0006, -0.0008), (0.0190, 0.0004, 0.0020), m["piano"], k, 0.0, (0, 0.80, 0))
        self.icon.append(face("n_irear", "REAR", 0.0125, m["red"], 0.022, 0.0005, k, y - 0.0004))
        # the wheel
        w = self.wheel = H.empty("n_wheel", r)
        ax = V3((0, -0.90, 0.436)).normalized()
        self.wm = tr((-0.36, 0.330, 0.900)) @ Matrix((V3((1, 0, 0)), ax.cross(V3((1, 0, 0))), ax)).transposed().to_4x4()
        w.matrix_local = self.wm
        B.torus("n_rim", 0.180, 0.0145, 0.0, m["rubber"], w, 0.98)
        pillow("n_hub", [((0, -0.006, -0.050), 0.050, 0.046, "z"), ((0, -0.006, -0.020), 0.066, 0.058, "z"), ((0, -0.006, -0.008), 0.060, 0.052, "z"), ((0, -0.006, -0.004), 0.040, 0.034, "z")], pl, w)
        for a in (0.10, PI - 0.10, 1.5 * PI):
            d = V3((C(a), S(a), 0))
            D.tube("n_spoke", [d * 0.050 + V3((0, 0, -0.026)), d * 0.11 + V3((0, 0, -0.018)), d * 0.178], 0.0125, pl, w)
        D.tube("n_column", [V3((0, 0, -0.04)), V3((0, 0, -0.26))], 0.034, pl, w)
        s_ = self.stalk = H.empty("n_stalk", r)                 # the lever for the high beams, left of the wheel
        s_.location = (-0.42, 0.400, 0.905)
        D.tube("n_lever", [V3((0, 0, 0)), V3((-0.055, -0.020, 0.012)), V3((-0.135, -0.040, 0.020))], 0.0068, pl, s_), D.tube("n_levere", [V3((-0.110, -0.034, 0.018)), V3((-0.140, -0.041, 0.021))], 0.0095, so, s_)
        # the shell round them
        top = [V3((x, 0.420 - 0.06 * (x / 0.62) ** 2, 1.425 - 0.018 * (x / 0.62) ** 2)) for x in np.linspace(-0.615, 0.615, 11)]
        D.tube("n_header", [p + V3((0, -0.012, 0.014)) for p in top], 0.034, m["lining"], r)
        for s in (-1, 1):
            D.tube("n_apillar", [V3((s * 0.765, 1.02, 0.945)), V3((s * 0.710, 0.74, 1.180)), V3((s * 0.625, 0.375, 1.415))], 0.036, m["lining"], r)
            D.tube("n_rail", [V3((s * 0.625, 0.375, 1.415)), V3((s * 0.612, -0.40, 1.438)), V3((s * 0.606, -1.05, 1.425)), V3((s * 0.590, -1.42, 1.392))], 0.032, m["lining"], r)
            D.tube("n_bpillar", [V3((s * 0.745, -0.44, 0.90)), V3((s * 0.700, -0.455, 1.180)), V3((s * 0.615, -0.475, 1.435))], 0.036, m["lining"], r)
            D.tube("n_cpillar", [V3((s * 0.735, -1.26, 0.93)), V3((s * 0.690, -1.36, 1.180)), V3((s * 0.595, -1.44, 1.400))], 0.052, m["lining"], r), D.tube("n_cpillar2", [V3((s * 0.690, -1.90, 0.985)), V3((s * 0.655, -1.68, 1.200)), V3((s * 0.590, -1.42, 1.398))], 0.034, m["lining"], r)
            K.sheet("n_quarter", lambda u, v, s=s: (s * (0.745 - 0.16 * v), -1.26 - (0.66 - 0.50 * v) * u, 0.92 + 0.49 * v), 6, 8, m["lining"], r)
            K.sheet("n_doorf", lambda u, v, s=s: (s * (0.735 - 0.035 * np.exp(-((v - 0.60) / 0.10) ** 2)), -0.43 + 1.35 * u, 0.20 + 0.77 * v), 4, 40, pl, r)
            D.tube("n_sillf", [V3((s * 0.748, 0.90, 0.972)), V3((s * 0.748, 0.2, 0.976)), V3((s * 0.746, -0.43, 0.976))], 0.024, so, r)
            bx("n_armrest", (s * 0.690, 0.02, 0.735), (0.075, 0.36, 0.045), so, r, 0.016)
        K.sheet("n_roof", lambda u, v: ((u * 2 - 1) * 0.63, 0.42 - 1.84 * v, 1.446 - 0.022 * np.abs(u * 2 - 1) ** 3 - 0.045 * K.ss((v - 0.72) / 0.28)), 16, 30, m["lining"], r)
        K.sheet("n_floor", lambda u, v: ((u * 2 - 1) * 0.76, 0.84 - 2.3 * v, 0.20 + 0 * u), 2, 2, m["black"], r)
        K.sheet("n_shelf", lambda u, v: ((u * 2 - 1) * 0.70, -1.345 - 0.60 * v, 0.965 + 0.020 * v), 4, 6, so, r)
        D.tube("n_wintop", [V3((x, -1.430 + 0.03 * (x / 0.6) ** 2, 1.402)) for x in np.linspace(-0.59, 0.59, 7)], 0.022, m["lining"], r), D.tube("n_winlow", [V3((x, -1.945, 0.992)) for x in (-0.68, 0, 0.68)], 0.018, m["black"], r)
        for z in np.linspace(0.10, 0.90, 9):                    # heating wires in the rear window
            D.tube("n_heat", [V3((x * (0.66 - 0.08 * z), -1.935 + 0.50 * z, 0.998 + 0.395 * z)) for x in (-1, 0, 1)], 0.0009, m["rust"], r)
        self.dome = bx("n_dome", (0, -0.52, 1.432), (0.115, 0.075, 0.012), m["dome"], r, 0.004)
        # seats
        for s in (-1, 1):
            self._seat(s * 0.365)
        self._bench()
        bx("n_console", (0, 0.10, 0.37), (0.21, 0.86, 0.34), pl, r, 0.03), bx("n_consolet", (0, -0.14, 0.555), (0.20, 0.34, 0.05), so, r, 0.02)
        D.tube("n_gear", [V3((0, 0.30, 0.52)), V3((0, 0.27, 0.64))], 0.012, m["chrome"], r), pillow("n_gearb", [((0, 0.27, 0.63), 0.020, 0.020, "z"), ((0, 0.268, 0.655), 0.028, 0.030, "z"), ((0, 0.265, 0.685), 0.020, 0.022, "z")], so, r)
        # rear doors, on their hinges
        self.door = []
        for s in (-1, 1):
            e = H.empty("n_door", r, (s * 0.745, -0.445, 0))
            K.sheet("n_doorr", lambda u, v, s=s: (s * (-0.012 - 0.035 * np.exp(-((v - 0.60) / 0.10) ** 2)), -0.80 * u, 0.24 + 0.73 * v), 4, 40, pl, e)
            K.sheet("n_doorout", lambda u, v, s=s: (s * (0.075 - 0.020 * (v * 2 - 1) ** 2), -0.80 * u, 0.24 + 0.74 * v), 4, 12, m["paint"], e)
            D.tube("n_sillr", [V3((0, 0.0, 0.976)), V3((0, -0.80, 0.980))], 0.024, so, e)
            D.tube("n_frame", [V3((0.0, -0.005, 0.98)), V3((-s * 0.052, -0.018, 1.20)), V3((-s * 0.118, -0.040, 1.405)), V3((-s * 0.128, -0.56, 1.400)), V3((-s * 0.060, -0.72, 1.20)), V3((0, -0.80, 0.985))], 0.017, pl, e)
            bx("n_edge", (s * 0.030, -0.805, 0.60), (0.085, 0.012, 0.74), m["black"], e, 0.004), bx("n_armr", (-s * 0.048, -0.36, 0.735), (0.070, 0.30, 0.042), so, e, 0.015), bx("n_handle", (-s * 0.030, -0.16, 0.835), (0.012, 0.085, 0.020), m["chrome"], e, 0.005)
            self.door.append(e)
        # the mirror: a real one
        D.tube("n_marm", [V3((0, 0.420, 1.422)), V3((0, 0.436, 1.375))], 0.009, pl, r)
        mi = self.mir = H.empty("n_mir", r)
        for nm, w_, h_, y0, y1, mt in (("n_mirb", 0.131, 0.038, 0.006, 0.030, "plastic"), ("n_mirr", 0.131, 0.038, 0.0, 0.006, "plastic"), ("n_mirg", 0.125, 0.0325, -0.0006, 0.0, "mirror")):
            D.loft(nm, [[(p * w_ * k, y, q_ * h_ * k) for p, q_ in [(math.copysign(abs(C(a)) ** 0.42, C(a)), math.copysign(abs(S(a)) ** 0.62, S(a))) for a in [2 * PI * i / 56 for i in range(56)]]] for y, k in (((y0, 1.0), (y1, 0.80)) if nm == "n_mirb" else ((y0, 1.0), (y1, 1.0)))], m[mt], mi)
        for o in mi.children:
            if o.name.startswith("n_mirg"):
                for q in o.data.polygons:                     # flat, or it bends what it shows
                    q.use_smooth = False
        # outside, in front
        K.sheet("n_hoodx", lambda u, v: ((u * 2 - 1) * (0.86 - 0.10 * v), 1.06 + 1.10 * v, 0.945 - 0.035 * v - 0.16 * v ** 6 - 0.10 * np.abs(u * 2 - 1) ** 6 + 0.012 * np.exp(-((np.abs(u * 2 - 1) - 0.62) / 0.05) ** 2)), 40, 30, m["paint"], r)
        for s in (-1, 1):
            K.sheet("n_sidex", lambda u, v, s=s: (s * (0.872 - 0.045 * (v * 2 - 1) ** 2), -1.262 - 1.05 * u, 0.26 + 0.72 * v), 10, 14, m["paint"], r), K.sheet("n_sidef", lambda u, v, s=s: (s * (0.872 - 0.045 * (v * 2 - 1) ** 2), -0.43 + 1.40 * u, 0.26 + 0.72 * v), 10, 14, m["paint"], r)
            bx("n_rocker", (s * 0.80, -0.6, 0.24), (0.15, 2.9, 0.10), m["paint"], r, 0.03), bx("n_jamb", (s * 0.80, -1.268, 0.62), (0.14, 0.012, 0.70), m["black"], r, 0.004), bx("n_jambf", (s * 0.80, -0.432, 0.62), (0.14, 0.012, 0.70), m["black"], r, 0.004)
        K.sheet("n_roofx", lambda u, v: ((u * 2 - 1) * 0.66, 0.46 - 1.95 * v, 1.478 - 0.030 * np.abs(u * 2 - 1) ** 3 - 0.045 * K.ss((v - 0.72) / 0.28)), 16, 30, m["paint"], r)
        self.deck = K.sheet("n_deck", lambda u, v: ((u * 2 - 1) * 0.80, -1.96 - 0.40 * v, 0.985 - 0.02 * v - 0.08 * np.abs(u * 2 - 1) ** 6), 20, 8, m["paint"], r)
        # light
        self.li = {}
        for n, kind, at, to, size, col in (("dash", "AREA", (-0.34, 0.50, 0.95), (-0.34, -0.4, 1.05), 0.16, (0.55, 0.72, 1.0)), ("redl", "POINT", (0.02, 0.52, 1.03), None, 0.02, (1.0, 0.05, 0.02)), ("domel", "AREA", (0, -0.52, 1.420), (0, -0.62, 0.3), 0.14, (1.0, 0.84, 0.62)), ("front", "AREA", (0.0, 1.5, 1.35), (0.0, 0.0, 1.05), 0.9, (1.0, 0.88, 0.70))):
            l_ = bpy.data.lights.new("n_" + n, kind)
            if kind == "AREA":
                l_.size = size
            else:
                l_.shadow_soft_size = size
            l_.color, l_.energy = col, 0
            o = bpy.data.objects.new("n_" + n, l_)
            o.matrix_world = tr(at) @ ((V3(to) - V3(at)).to_track_quat("-Z", "Y").to_matrix().to_4x4() if to else Matrix())
            o.visible_camera = o.visible_glossy = False
            sc.collection.objects.link(o)
            self.li[n] = l_
        self.head = []
        for x in (-0.64, 0.64):                                 # its own headlights
            l_ = bpy.data.lights.new("n_own", "SPOT")
            l_.spot_size, l_.spot_blend, l_.shadow_soft_size, l_.color = math.radians(80), 0.90, 0.06, (1.0, 0.94, 0.82)
            o = bpy.data.objects.new("n_own", l_)
            o.matrix_world = tr((x, 2.45, 0.70)) @ V3((0.0, 1, -0.030)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
            sc.collection.objects.link(o)
            self.head.append(l_)
        l_ = self.pool = bpy.data.lights.new("n_pool", "SPOT")
        l_.spot_size, l_.spot_blend, l_.shadow_soft_size, l_.color = math.radians(62), 1.0, 0.5, (1.0, 0.93, 0.80)
        o = bpy.data.objects.new("n_pool", l_)
        o.matrix_world = tr((0, 2.4, 3.2)) @ V3((0.0, 1, -0.28)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        o.visible_glossy = False
        sc.collection.objects.link(o)
        self.all = [o for o in fam(r) if o.type != "EMPTY"]
        self.on = True

    def _seat(self, x):
        m, r = self.m, self.root
        fb = m["fabric"]
        n, rows_ = 64, []
        for j in range(26):                                     # the back
            v = j / 25
            z, y = 0.44 + 0.635 * v, -0.205 - 0.175 * v
            w = 0.232 * (1 - 0.22 * K.ss((v - 0.62) / 0.38)) * (0.86 if j in (0, 25) else 1)
            row = []
            for i in range(n):
                a = 2 * PI * i / n
                p, q = (math.copysign(abs(t) ** 0.62, t) for t in (C(a), S(a)))
                row.append((x + p * w, y + q * 0.062 * (0.7 if j in (0, 25) else 1) + (0.045 * abs(p) ** 5 * (1 - v * 0.7) if q > 0 else 0.0), z))
            rows_.append(row)
        D.loft("n_sback", rows_, fb, r)
        pillow("n_shead", [((x, -0.420, 1.118), 0.105, 0.030, "z"), ((x, -0.418, 1.126), 0.128, 0.046, "z"), ((x, -0.416, 1.20), 0.134, 0.052, "z"), ((x, -0.420, 1.262), 0.124, 0.046, "z"), ((x, -0.422, 1.272), 0.100, 0.030, "z")], fb, r)
        for q in (-0.055, 0.055):
            D.tube("n_spost", [V3((x + q, -0.392, 1.06)), V3((x + q, -0.416, 1.13))], 0.0065, m["chrome"], r)
        pillow("n_scush", [((x, 0.270, 0.415), 0.215, 0.040, "y"), ((x, 0.250, 0.420), 0.232, 0.070, "y"), ((x, 0.05, 0.410), 0.236, 0.072, "y"), ((x, -0.20, 0.390), 0.232, 0.066, "y")], fb, r)
        for s in (-1, 1):                                       # seams
            D.tube("n_seam", [V3((x + s * 0.135, -0.205 - 0.175 * v + 0.0635 + 0.004, 0.50 + 0.635 * v)) for v in (0.0, 0.3, 0.6, 0.84)], 0.0022, m["piping"], r)

    def _bench(self):
        m, r = self.m, self.root
        fb = m["fabric"]
        tuck = lambda x: 0.012 * np.exp(-((np.abs(x) - 0.215) / 0.012) ** 2)    # noqa: E731
        q2 = np.array([(-0.640, 0.24), (-0.630, 0.40), (-0.660, 0.470), (-0.74, 0.492), (-0.95, 0.478), (-1.17, 0.462)])
        K.sheet("n_bench", lambda u, v: ((u * 2 - 1) * 0.700, np.interp(v * 5, range(6), q2[:, 0]), np.interp(v * 5, range(6), q2[:, 1]) - tuck((u * 2 - 1) * 0.70) * (v > 0.35)), 150, 44, fb, r)
        q3 = np.array([(-1.150, 0.45), (-1.180, 0.62), (-1.235, 0.82), (-1.280, 0.955), (-1.315, 0.990), (-1.360, 0.978), (-1.375, 0.93)])
        K.sheet("n_bback", lambda u, v: ((u * 2 - 1) * 0.700, np.interp(v * 6, range(7), q3[:, 0]) - tuck((u * 2 - 1) * 0.70) * (v < 0.6), np.interp(v * 6, range(7), q3[:, 1])), 150, 44, fb, r)
        for s in (-1, 1):                                       # the ends of the bench are closed
            v = [(s * 0.6995, y, z) for y, z in q2] + [(s * 0.6995, y, 0.24) for y in (-0.645, -0.650, -0.68, -0.76, -0.95, -1.17)]
            E.solid("n_bside", v, [(i, i + 1, i + 7, i + 6) for i in range(5)], fb, r, False)
            v = [(s * 0.6995, y, z) for y, z in q3] + [(s * 0.6995, -1.40, z) for z in (0.45, 0.62, 0.82, 0.92, 0.930, 0.928, 0.925)]
            E.solid("n_bside", v, [(i, i + 1, i + 8, i + 7) for i in range(6)], fb, r, False)
        for x in (-0.44, 0.44):
            pillow("n_rhead", [((x, -1.345, 0.985), 0.100, 0.030, "z"), ((x, -1.345, 1.000), 0.122, 0.042, "z"), ((x, -1.350, 1.060), 0.120, 0.040, "z"), ((x, -1.352, 1.082), 0.095, 0.026, "z")], fb, r)
        for s, x in ((-1, -0.16), (1, 0.16), (1, 0.215)):       # buckles in the gap of the seat
            bx("n_bstem", (x, -1.110, 0.505), (0.018, 0.020, 0.070), m["belt"], r, 0.004, (0.5, 0, 0)), bx("n_bbox", (x, -1.090, 0.548), (0.030, 0.024, 0.052), m["black"], r, 0.006, (0.5, 0, 0)), bx("n_bred", (x, -1.077, 0.565), (0.020, 0.010, 0.018), m["buckle"], r, 0.003, (0.5, 0, 0))
        for s in (-1, 1):                                       # belts hanging by the pillars, nobody in them
            P = D.bez([V3((s * 0.560, -1.345, 1.005)), V3((s * 0.600, -1.290, 0.930)), V3((s * 0.655, -1.215, 0.720)), V3((s * 0.670, -1.165, 0.500))], 26)
            D.loft("n_strap", [[tuple(p + V3((0, dy, 0)) + V3((-s * dx, 0, 0))) for dx, dy in ((0, -0.024), (0.003, -0.024), (0.003, 0.024), (0, 0.024))] for p in P], m["belt"], r)

    def show(self, on):
        if on != self.on:
            for o in self.all:
                o.hide_render = not on
            self.on = on

    def gauge(self, mph, steer=0.0, belt=1.0, dash=1.0, dome=0.0, pull=0.0):
        s = f"{int(round(mph))}"
        if self.speed.data.body != s:
            self.speed.data.body = s
        self.wheel.matrix_local = self.wm @ rot(steer, 4, "Z")
        self.stalk.rotation_euler = (0.0, 0.0, 0.16 * pull)
        M = self.m
        M["redk"].inputs["Emission Strength"].default_value = 5.5 * belt
        M["dashk"].inputs["Emission Strength"].default_value, M["screenk"].inputs["Emission Strength"].default_value = 1.25 * dash, 0.16 * dash
        M["domek"].inputs["Emission Strength"].default_value = 0.02 + 7.0 * dome
        self.li["dash"].energy, self.li["redl"].energy, self.li["domel"].energy = 0.55 * dash, 0.030 * belt, 4.6 * dome

    def lamps(self, k):
        for l_ in self.head:
            l_.energy = 1500 * k
        self.pool.energy = 620 * k

    def aim(self, cam, to=BACKWIN):
        """Turns the mirror so that from `cam` you see `to` in it. Returns where the camera stands on the other side of the glass."""
        a, b = (V3(cam) - MIR).normalized(), (V3(to) - MIR).normalized()
        n = (a + b).normalized()
        x = (-n).cross(V3((0, 0, 1))).normalized()
        z = x.cross(-n).normalized()
        self.mir.matrix_local = tr(MIR) @ Matrix((x, -n, z)).transposed().to_4x4()
        d = V3(cam) - MIR
        return V3(cam) - n * 2 * d.dot(n)


FONT = D.__file__.replace("tools/horror/detail.py", "assets/fonts/Inter-Black.otf")


# ---------------------------------------------------------------- both cars from outside
def ring(x0, w, h, z, n=44, sq=0.5):
    """A rounded box, one slice: half width w, half height h round the height z."""
    r = []
    for i in range(n):
        a = 2 * PI * i / n
        p, q = (math.copysign(abs(v) ** sq, v) for v in (C(a), S(a)))
        r.append((p * w, x0, z + q * h))
    return r


def wheel(m, par, at, r=0.33, w=0.23, rim="steel"):
    e = H.empty("n_whl", par, at)
    D.loft("n_tyre", [[(x, C(a) * q, S(a) * q) for a in [2 * PI * i / 44 for i in range(44)]] for x, q in ((-w / 2, r * 0.70), (-w / 2, r * 0.93), (-w / 2 + 0.03, r), (w / 2 - 0.03, r), (w / 2, r * 0.93), (w / 2, r * 0.70))], m["rubber"], e)
    s = 1 if at[0] > 0 else -1
    for k in range(5):
        a = 2 * PI * k / 5
        D.tube("n_rspoke", [V3((s * (w / 2 + 0.004), C(a) * r * 0.10, S(a) * r * 0.10)), V3((s * (w / 2 - 0.004), C(a) * r * 0.68, S(a) * r * 0.68))], 0.026, m[rim], e)
    D.loft("n_rimr", [[(s * (w / 2 + d), C(a) * q, S(a) * q) for a in [2 * PI * i / 44 for i in range(44)]] for d, q in ((0.0, r * 0.74), (0.012, r * 0.72), (0.012, r * 0.66), (-0.02, r * 0.64))], m[rim], e, cap=False)
    return e


def lens(name, r, mt, par, at, to=(0, 1, 0), dome=0.02):
    M = tr(at) @ V3(to).to_track_quat("Z", "Y").to_matrix().to_4x4()
    o = D.loft(name, [[(C(a) * r * q, S(a) * r * q, z) for a in [2 * PI * i / 40 for i in range(40)]] for z, q in ((-0.03, 1.0), (0.0, 1.0), (dome * 0.6, 0.80), (dome, 0.35))], mt, par)
    o.matrix_local = M
    return o


def spot(sc, name, par, at, to, deg, e_col, soft=0.06, blend=0.8, glossy=False):
    l_ = bpy.data.lights.new(name, "SPOT")
    l_.spot_size, l_.spot_blend, l_.shadow_soft_size, l_.color, l_.energy = math.radians(deg), blend, soft, e_col, 0
    o = bpy.data.objects.new(name, l_)
    sc.collection.objects.link(o)
    o.parent, o.matrix_local = par, tr(at) @ (V3(to) - V3(at)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    o.visible_glossy = glossy
    return l_


class Thingy:
    """Something that is there or is not."""
    def _done(self):
        self.all = [o for o in fam(self.root) if o.type not in ("EMPTY", "LIGHT") and "archcut" not in o.name]
        self.on = True

    def place(self, x=None, y=0.0, yaw=0.0, z=0.0):
        on = x is not None
        self.root.matrix_world = (tr((x, y, z)) @ rot(yaw, 4, "Z")) if on else FAR
        if on != self.on:
            for o in self.all:
                o.hide_render = not on
            self.on = on


class Sedan(Thingy):
    """Your car, seen from outside. Same size and place as the cabin; looks along +Y."""

    def __init__(self, m, sc):
        r = self.root = H.empty("n_sedan")
        self.m = m
        p = m["paint"]
        body = [(-2.36, 0.62, 0.20, 0.60), (-2.35, 0.76, 0.27, 0.62), (-2.28, 0.83, 0.33, 0.64), (-2.00, 0.875, 0.36, 0.645), (-1.4, 0.895, 0.375, 0.625), (0.0, 0.90, 0.375, 0.610), (1.0, 0.895, 0.365, 0.610), (1.5, 0.885, 0.340, 0.600), (1.95, 0.860, 0.300, 0.575), (2.15, 0.80, 0.250, 0.555), (2.24, 0.70, 0.19, 0.54), (2.25, 0.58, 0.14, 0.53)]
        o = D.loft("n_body", [ring(y, w, h, z, 60, 0.42) for y, w, h, z in body], p, r)
        cut = bpy.data.objects.new("n_cut", None)               # wheel arches
        for y in (-1.42, 1.42):
            c = D.loft("n_archcut", [[(x, y + C(a) * 0.385, 0.33 + S(a) * 0.385) for a in [2 * PI * i / 40 for i in range(40)]] for x in (-1.2, 1.2)], m["black"], r)
            c.hide_render = c.hide_viewport = True
            q = o.modifiers.new("b", "BOOLEAN")
            q.operation, q.object, q.solver = "DIFFERENCE", c, "EXACT"
        bpy.data.objects.remove(cut)
        for y in (-1.42, 1.42):
            for x in (-1, 1):
                wheel(m, r, (x * 0.765, y, 0.33), 0.330, 0.21)
            bx("n_axle", (0, y, 0.38), (1.30, 0.76, 0.62), m["black"], r, 0.05)
        gh = [(0.945, 0.790, -1.98, 1.04), (1.02, 0.772, -1.90, 0.92), (1.20, 0.710, -1.70, 0.70), (1.36, 0.640, -1.50, 0.48), (1.405, 0.600, -1.42, 0.38)]
        def slab(z, w, y0, y1, g=0.0, n=72):
            c, h = (y0 + y1) / 2, (y1 - y0) / 2
            return [((w + g) * math.copysign(abs(C(a)) ** 0.34, C(a)), c + (h + g) * math.copysign(abs(S(a)) ** 0.42, S(a)), z) for a in [2 * PI * i / n for i in range(n)]]
        self.gls = D.loft("n_green", [slab(*q) for q in gh], m["glass"], r)
        D.loft("n_top", [slab(1.398, 0.606, -1.43, 0.39, 0.006), slab(1.425, 0.585, -1.40, 0.34, 0.0), slab(1.452, 0.50, -1.22, 0.18), slab(1.466, 0.30, -0.95, -0.05)], p, r)
        for s in (-1, 1):                                       # pillars
            for a, b, t in (((0.775, 0.95, 0.945), (0.612, 0.36, 1.405), 0.030), ((0.792, -0.45, 0.945), (0.618, -0.48, 1.405), 0.034), ((0.785, -1.70, 0.945), (0.612, -1.24, 1.405), 0.030), ((0.735, -1.94, 0.955), (0.585, -1.42, 1.405), 0.030)):
                D.tube("n_pillar", [V3((s * (a[0] + (b[0] - a[0]) * u + 0.010 * S(PI * u)), a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)) for u in (0, 0.33, 0.66, 1)], t, p if t != 0.034 else m["black"], r)
            K.sheet("n_cpanel", lambda u, v, s=s: (s * ((0.797 - 0.045 * u) * (1 - v) + (0.630 - 0.030 * u) * v + 0.012 * np.sin(np.pi * v)), (-1.70 - 0.24 * u) * (1 - v) + (-1.24 - 0.18 * u) * v, 0.945 + 0.46 * v), 6, 10, p, r, 0.02)
            pillow("n_ear", [((s * 0.955, 0.60, 1.00), 0.070, 0.055, "y"), ((s * 0.955, 0.66, 1.00), 0.105, 0.075, "y"), ((s * 0.950, 0.74, 1.00), 0.070, 0.045, "y")], p, r), D.tube("n_earstem", [V3((s * 0.80, 0.66, 0.965)), V3((s * 0.90, 0.66, 0.985))], 0.018, m["black"], r)
            pillow("n_hl", [((s * 0.640, 2.10, 0.665), 0.190, 0.062, "y"), ((s * 0.630, 2.215, 0.660), 0.150, 0.046, "y"), ((s * 0.610, 2.236, 0.658), 0.110, 0.030, "y")], m["own"], r)
            pillow("n_tl", [((s * 0.560, -2.30, 0.735), 0.260, 0.036, "y"), ((s * 0.560, -2.362, 0.735), 0.250, 0.030, "y"), ((s * 0.560, -2.366, 0.735), 0.240, 0.022, "y")], m["mytail"], r)
            for y in (0.02, -0.72):
                bx("n_hnd", (s * 0.899, y - 0.30, 0.800), (0.020, 0.150, 0.026), m["chrome"], r, 0.008)
        bx("n_plate", (0, -2.366, 0.54), (0.32, 0.010, 0.160), m["cream"], r, 0.004), bx("n_grille", (0, 2.243, 0.42), (0.92, 0.030, 0.20), m["black"], r, 0.02)
        # the rear door on the right side: open, it shows the dark inside
        bx("n_hole", (0.894, -0.845, 0.625), (0.016, 0.70, 0.60), m["black"], r, 0.02)
        e = self.door = H.empty("n_xdoor", r, (0.905, -0.475, 0))
        bx("n_xpan", (0.004, -0.37, 0.630), (0.026, 0.735, 0.640), p, e, 0.012)
        fr = [V3((0.0, -0.01, 0.95)), V3((-0.105, -0.02, 1.20)), V3((-0.185, -0.05, 1.39)), V3((-0.200, -0.60, 1.385)), V3((-0.120, -0.74, 1.18)), V3((-0.02, -0.735, 0.95))]
        D.tube("n_xframe", fr, 0.018, p, e), D.loft("n_xglass", [[tuple(q) for q in fr], [tuple(q + V3((-0.004, 0, 0))) for q in fr]], m["glass"], e)
        bx("n_xhnd", (0.026, -0.62, 0.800), (0.020, 0.150, 0.026), m["chrome"], e, 0.008)
        self.low = [spot(sc, "n_xown", r, (x, 2.27, 0.66), (x * 1.02, 12, 0.10), 82, (1.0, 0.94, 0.82), 0.06, 0.9) for x in (-0.63, 0.63)]
        l_ = self.back = bpy.data.lights.new("n_xtail", "POINT")
        l_.shadow_soft_size, l_.color = 0.3, (1.0, 0.05, 0.02)
        o = bpy.data.objects.new("n_xtail", l_)
        o.parent, o.location, o.visible_camera, o.visible_glossy = r, (0, -2.75, 0.62), False, False
        sc.collection.objects.link(o)
        self._done()

    def lights(self, k=1.0, brake=0.0):
        self.m["ownk"].inputs["Emission Strength"].default_value, self.m["mytailk"].inputs["Emission Strength"].default_value = 14 * k + 0.02, (1.6 + 6 * brake) * (k > 0) + 0.02
        for l_ in self.low:
            l_.energy = 1300 * k
        self.back.energy = (7 + 26 * brake) * (k > 0)


class Pickup(Thingy):
    """An old half-ton truck, cream over rust, five amber lights on the roof. The front looks along +Y; origin on the ground between the axles."""
    LAMP = [V3((x, 2.52, 0.93)) for x in (-0.76, 0.76)]

    def __init__(self, m, sc):
        self.m, r = m, H.empty("n_truck")
        self.root = r
        p, ch, bk = m["cream"], m["chrome"], m["black"]
        hood = [(0.86, 0.90, 0.30, 0.985), (1.10, 0.90, 0.305, 0.985), (1.7, 0.885, 0.295, 0.975), (2.2, 0.86, 0.275, 0.955), (2.40, 0.84, 0.250, 0.945), (2.46, 0.80, 0.225, 0.940)]
        D.loft("n_thood", [ring(y, w, h, z, 56, 0.30) for y, w, h, z in hood], p, r)
        D.loft("n_tcowl", [ring(y, w, h, z, 56, 0.30) for y, w, h, z in ((-0.86, 0.95, 0.36, 0.90), (-0.80, 0.96, 0.37, 0.90), (0.86, 0.96, 0.37, 0.90), (0.92, 0.93, 0.34, 0.90))], p, r)
        for s in (-1, 1):                                       # wings
            D.loft("n_wing", [[(s * (0.80 + 0.205 * q * (1 if k else 0.96)), 1.62 + (0.90 if k else 0.94) * C(a) * 1.0, 0.70 + 0.46 * S(a) ** 0.5 * 1.0 if S(a) > 0 else 0.70) for a in [PI * i / 40 for i in range(41)]] for k, q in ((0, 0.0), (1, 0.75), (1, 1.0), (1, 0.98))], p, r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.02
            for y in (1.62, -1.72):
                wheel(m, r, (s * 0.80, y, 0.37), 0.37, 0.25, "chrome")
            D.tube("n_board", [V3((s * 0.98, 0.66, 0.42)), V3((s * 0.98, -0.90, 0.42))], 0.05, bk, r)
        bx("n_chassis", (0, 0.1, 0.50), (1.24, 4.6, 0.26), bk, r, 0.03)
        bx("n_tgrille", (0, 2.468, 0.90), (1.06, 0.040, 0.32), bk, r, 0.02)
        for k in range(5):
            D.tube("n_tbar", [V3((x, 2.492, 0.775 + 0.062 * k)) for x in (-0.52, 0, 0.52)], 0.013, ch, r)
        D.tube("n_bumper", [V3((-1.00, 2.42, 0.56)), V3((-0.90, 2.60, 0.56)), V3((0, 2.66, 0.56)), V3((0.90, 2.60, 0.56)), V3((1.00, 2.42, 0.56))], 0.075, ch, r)
        D.tube("n_rbumper", [V3((-0.94, -2.72, 0.54)), V3((0, -2.76, 0.54)), V3((0.94, -2.72, 0.54))], 0.065, ch, r)
        for q in self.LAMP:
            B_ = D.loft("n_bezel", [[(C(a) * w, S(a) * w, z) for a in [2 * PI * i / 40 for i in range(40)]] for z, w in ((-0.09, 0.150), (0.0, 0.150), (0.012, 0.142), (0.012, 0.118), (-0.004, 0.112))], ch, r, cap=False)
            B_.matrix_local = tr(q + V3((0, -0.010, 0))) @ rot(-PI / 2, 4, "X")
            lens("n_thead", 0.113, m["hi"], r, q + V3((0, -0.004, 0)))
            lens("n_tamb", 0.036, m["amber"], r, q + V3((math.copysign(0.02, q.x), 0.005, -0.215)))
        # the cab: posts, roof, glass in front and at the sides; the rear window is open to the eye
        Z0, Z1 = 1.26, 1.80
        for s in (-1, 1):
            D.tube("n_ta", [V3((s * 0.90, 0.80, Z0 - 0.02)), V3((s * 0.80, 0.42, Z1))], 0.040, p, r), D.tube("n_tc", [V3((s * 0.90, -0.76, Z0 - 0.02)), V3((s * 0.80, -0.70, Z1))], 0.075, p, r)
            D.tube("n_trail", [V3((s * 0.80, 0.42, Z1)), V3((s * 0.80, -0.70, Z1))], 0.045, p, r)
            K.sheet("n_tcorner", lambda u, v, s=s: (s * (0.90 - 0.10 * v - 0.20 * u), -0.80 + 0.06 * v, Z0 - 0.04 + (Z1 - Z0 + 0.06) * v), 3, 6, p, r, 0.02)
            D.tube("n_tmir", [V3((s * 0.95, 0.60, 1.30)), V3((s * 1.10, 0.62, 1.34)), V3((s * 1.12, 0.62, 1.44))], 0.010, ch, r)
            bx("n_tmirb", (s * 1.12, 0.60, 1.52), (0.15, 0.04, 0.22), ch, r, 0.015)
        K.sheet("n_troof", lambda u, v: ((u * 2 - 1) * 0.86, 0.46 - 1.24 * v, 1.815 + 0.075 * (1 - np.abs(u * 2 - 1) ** 4) * (1 - np.abs(v * 2 - 1) ** 5)), 24, 24, p, r, 0.035)
        D.tube("n_tdrip", [V3((-0.84, 0.46, 1.815)), V3((0, 0.52, 1.835)), V3((0.84, 0.46, 1.815))], 0.030, p, r), D.tube("n_tdrip", [V3((-0.84, -0.78, 1.812)), V3((0, -0.80, 1.825)), V3((0.84, -0.78, 1.812))], 0.034, p, r)
        K.sheet("n_tback", lambda u, v: ((u * 2 - 1) * 0.90, -0.82 + 0 * u, 0.62 + 0.66 * v), 4, 4, p, r, 0.03)
        W_ = [V3((x, -0.80, z)) for x, z in ((-0.66, 1.30), (0.66, 1.30), (0.62, 1.74), (-0.62, 1.74))]
        for a, b in zip(W_, W_[1:] + W_[:1]):
            D.tube("n_trub", [a, b], 0.018, bk, r)
        self.front = K.sheet("n_twind", lambda u, v: ((u * 2 - 1) * (0.88 - 0.08 * v), 0.80 - 0.36 * v, Z0 + (Z1 - Z0) * v), 2, 2, m["glass"], r)
        for x in (-0.70, -0.35, 0.0, 0.35, 0.70):
            lens("n_roofl", 0.034, m["amber"], r, (x, 0.40, 1.885 - 0.05 * (x / 0.7) ** 4), dome=0.016), bx("n_roofb", (x, 0.36, 1.878 - 0.05 * (x / 0.7) ** 4), (0.085, 0.09, 0.05), ch, r, 0.015)
        # inside the cab
        pillow("n_tseat", [((0, -0.38, 0.86), 0.76, 0.05, "z"), ((0, -0.38, 1.00), 0.78, 0.065, "z"), ((0, -0.41, 1.24), 0.76, 0.050, "z"), ((0, -0.415, 1.28), 0.72, 0.030, "z")], m["rust"], r)
        bx("n_tdash", (0, 0.66, 1.14), (1.70, 0.26, 0.20), bk, r, 0.04)
        w = H.empty("n_twheel", r)
        w.matrix_local = tr((-0.40, 0.34, 1.22)) @ rot(-1.05, 4, "X")
        B.torus("n_twr", 0.205, 0.013, 0, bk, w, 1.0)
        # the bed
        for s in (-1, 1):
            bx("n_bedside", (s * 0.93, -1.80, 0.93), (0.06, 1.90, 0.50), p, r, 0.02), D.tube("n_bedrail", [V3((s * 0.93, -0.88, 1.19)), V3((s * 0.93, -2.74, 1.19))], 0.038, p, r)
            lens("n_ttail", 0.072, m["tail"], r, (s * 0.82, -2.765, 0.83), (0, -1, 0))
        bx("n_gate", (0, -2.735, 0.93), (1.80, 0.05, 0.48), p, r, 0.02), bx("n_bedf", (0, -1.80, 0.72), (1.80, 1.90, 0.05), bk, r, 0.0), bx("n_tplate", (0, -2.775, 0.70), (0.32, 0.012, 0.16), m["concrete"], r, 0.004)
        bx("n_crate", (0.42, -1.25, 0.95), (0.60, 0.55, 0.40), m["pole"], r, 0.02), D.tube("n_can", [V3((-0.35, -1.18, 0.74)), V3((-0.35, -1.18, 1.16))], 0.15, m["pumpred"], r)
        self.beam = [spot(sc, "n_tbeam", r, q + V3((0, 0.05, 0)), q + V3((0, 10, -0.42)), 74, (1.0, 0.91, 0.72), 0.10, 0.95) for q in self.LAMP]
        self.hot = [spot(sc, "n_thot", r, q + V3((0, 0.05, 0)), q + V3((0, 10, -0.02)), 38, (1.0, 0.92, 0.75), 0.10, 1.0) for q in self.LAMP]
        l_ = self.dial = bpy.data.lights.new("n_tdial", "AREA")
        l_.size, l_.color = 0.25, (0.75, 1.0, 0.62)
        o = bpy.data.objects.new("n_tdial", l_)
        o.parent, o.visible_camera, o.visible_glossy = r, False, False
        o.matrix_local = tr((-0.40, 0.52, 1.27)) @ V3((0, -1, 0.35)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        sc.collection.objects.link(o)
        l_ = self.back = bpy.data.lights.new("n_trl", "POINT")
        l_.shadow_soft_size, l_.color = 0.3, (1.0, 0.06, 0.02)
        o = bpy.data.objects.new("n_trl", l_)
        o.parent, o.location, o.visible_camera, o.visible_glossy = r, (0, -3.1, 0.80), False, False
        sc.collection.objects.link(o)
        self._done()

    def lights(self, k=1.0, high=0.0, brake=0.0, tail=1.0, gain=1.0):
        """k: headlights on; high: the long beam."""
        M = self.m
        M["hik"].inputs["Emission Strength"].default_value = 0.03 + 20 * k + 60 * high
        M["amberk"].inputs["Emission Strength"].default_value = 0.05 + 5.0 * max(k, high)
        M["tailk"].inputs["Emission Strength"].default_value = 0.03 + (2.2 + 8 * brake) * tail * max(k, high, 0.0)
        for l_ in self.beam:
            l_.energy = 2600 * k * gain
        for l_ in self.hot:
            l_.energy = (700 * k + 9000 * high) * gain
        self.back.energy = (8 + 30 * brake) * tail * max(k, high)
        self.dial.energy = 0.9 * max(k, high)

    def lamps(self):
        return [self.root.matrix_world @ q for q in self.LAMP]


# ---------------------------------------------------------------- a gas station in the corn
class Stop(Thingy):
    """The pumps stand to the left of your car (which is at the origin); the shop is to the right; the road runs by on the left."""

    def __init__(self, m, meshes, sc):
        r = self.root = H.empty("n_stop")
        self.m = m
        Q.plane("n_pad", -9.4, 12.5, -17, 19, 0.012, m["concrete"], 30, 40, par=r)
        cz = 4.35
        bx("n_canopy", (0.2, 0.2, cz + 0.28), (7.4, 8.6, 0.56), m["metalw"], r, 0.03)
        for y in (-4.11, 4.51):
            bx("n_stripe", (0.2, y, cz + 0.28), (7.44, 0.03, 0.20), m["stripe"], r, 0.004)
        for x in (-3.51, 3.91):
            bx("n_stripe", (x, 0.2, cz + 0.28), (0.03, 8.64, 0.20), m["stripe"], r, 0.004)
        for x in (-1.5, 1.9):
            for y in (-1.9, 2.3):
                Q.plane("n_panel", x - 0.55, x + 0.55, y - 0.36, y + 0.36, cz - 0.006, m["panel"], par=r, up=-1)
        for y in (-3.6, 3.4):
            bx("n_col", (-2.45, y, 2.15), (0.26, 0.26, 4.35), m["metalw"], r, 0.02), bx("n_col", (2.95, y, 2.15), (0.26, 0.26, 4.35), m["metalw"], r, 0.02)
        for x, ys in ((-2.45, (0.2,)), (2.95, ())):
            for y in ys:
                bx("n_isl", (x, y, 0.08), (0.95, 4.6, 0.15), m["concrete"], r, 0.05)
                for dy in (-0.75, 1.05):
                    bx("n_pump", (x, y + dy, 0.92), (0.46, 0.62, 1.56), m["metalw"], r, 0.05), bx("n_pumpt", (x, y + dy, 1.78), (0.52, 0.68, 0.24), m["pumpred"], r, 0.04)
                    for s in (-1, 1):
                        bx("n_pface", (x + s * 0.235, y + dy, 1.30), (0.012, 0.44, 0.38), m["black"], r, 0.004), bx("n_pnum", (x + s * 0.2425, y + dy, 1.38), (0.004, 0.32, 0.10), m["shine"], r, 0.001)
                        D.tube("n_hose", D.bez([V3((x + s * 0.12, y + dy + 0.31, 1.55)), V3((x + s * 0.30, y + dy + 0.62, 1.20)), V3((x + s * 0.30, y + dy + 0.60, 0.25)), V3((x + s * 0.24, y + dy + 0.33, 0.85))], 18), 0.017, m["rubber"], r)
        # the shop: a low box with one lit window
        X = 7.0
        bx("n_shopb", (X + 2.4, 1.0, 1.65), (4.8, 9.0, 3.30), m["brick"], r, 0.02), bx("n_shoproof", (X + 2.3, 1.0, 3.38), (5.4, 9.5, 0.16), m["metalw"], r, 0.02)
        bx("n_win", (X - 0.004, 2.7, 1.55), (0.020, 3.4, 1.50), m["window"], r, 0.002), bx("n_door", (X - 0.004, -1.1, 1.12), (0.020, 1.05, 2.20), m["window"], r, 0.002)
        for y in (0.98, 1.85, 2.70, 3.55, 4.42):
            bx("n_mul", (X - 0.025, y, 1.55), (0.05, 0.06, 1.56), m["black"], r, 0.004)
        for y in (-1.66, -0.54):
            bx("n_mul", (X - 0.025, y, 1.12), (0.05, 0.07, 2.24), m["black"], r, 0.004)
        for z in (0.78, 2.33):
            bx("n_mulh", (X - 0.025, 2.7, z), (0.05, 3.5, 0.07), m["black"], r, 0.004)
        for k in range(9):                                      # what stands in the window
            bx("n_goods", (X - 0.018, 1.25 + 0.36 * k, 1.02 + 0.05 * (k % 3)), (0.012, 0.24, 0.42 + 0.10 * (k % 3)), m["black"], r, 0.002)
        self.sign = H.empty("n_signs", r)
        for y in (6.6, 7.9):
            bx("n_spole", (-7.6, y, 3.0), (0.14, 0.14, 6.2), m["metalw"], self.sign, 0.01)
        bx("n_sbox", (-7.6, 7.25, 6.3), (0.34, 2.7, 1.5), m["pumpred"], self.sign, 0.05)
        for s in (-1, 1):
            K.text("n_gas", "GAS", 1.15, m["sign"], (-7.6 + s * 0.176, 7.25, 6.28), (PI / 2, 0, s * PI / 2), self.sign, 0.004, font=FONT)
        bx("n_ice", (X - 0.42, -3.1, 0.95), (0.80, 1.15, 1.85), m["metalw"], r, 0.03), bx("n_icef", (X - 0.83, -3.1, 1.00), (0.02, 1.02, 1.55), m["black"], r, 0.004)
        sp, rr = [], random.Random(8)
        for x0, x1, y0, y1 in ((13.2, 17.5, -20, 24), (-9.2, 13, 19.6, 24.0), (-9.2, 13, -22, -17.6)):
            for i in range(int((x1 - x0) / 0.76) + 1):
                for j in range(int(y1 - y0)):
                    sp.append((x0 + 0.76 * i + rr.gauss(0, 0.05), y0 + j + 0.5, rr.uniform(0.86, 1.1), rr.choice((0, PI)) + rr.gauss(0, 0.12)))
        rows("n_srows", meshes, sp, r)
        for q in ((17.5, 60, -70, 80), (-9.2, 17.5, 24.0, 80), (-9.2, 17.5, -70, -22)):
            crown("n_scrown", *q, m["crop"], r, cell=0.9)
        for a, b in (((17.4, -22), (17.4, 24)), ((-9.2, 23.9), (17.4, 23.9)), ((-9.2, -21.9), (17.4, -21.9)), ((-9.2, 23.9), (-9.2, 80)), ((-9.2, -21.9), (-9.2, -70))):
            K.sheet("n_sdeep", lambda u, v, a=a, b=b: (a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v, -0.1 + 1.95 * u), 2, 2, m["crop"], r)
        Q.plane("n_ssoil", -9.4, 60, -70, 80, -0.02, m["soil"], par=r)
        self.li = []
        for x in (-1.5, 1.9):
            l_ = bpy.data.lights.new("n_canl", "AREA")
            l_.shape, l_.size, l_.size_y, l_.color = "RECTANGLE", 2.2, 5.6, (1.0, 0.95, 0.86)
            o = bpy.data.objects.new("n_canl", l_)
            o.location, o.parent, o.visible_camera, o.visible_glossy = (x, 0.2, cz - 0.05), r, False, False
            sc.collection.objects.link(o)
            self.li.append(l_)
        l_ = self.win = bpy.data.lights.new("n_winl", "AREA")
        l_.shape, l_.size, l_.size_y, l_.color = "RECTANGLE", 3.2, 1.4, (1.0, 0.76, 0.45)
        o = bpy.data.objects.new("n_winl", l_)
        o.parent, o.visible_camera, o.visible_glossy = r, False, False
        o.matrix_local = tr((X - 0.10, 2.7, 1.55)) @ V3((-1, 0, -0.25)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        sc.collection.objects.link(o)
        self._done()

    def lights(self, k=1.0):
        for n, e in (("panel", 9.0), ("window", 2.6), ("shine", 1.6), ("sign", 2.2)):
            self.m[n + "k"].inputs["Emission Strength"].default_value = e * k
        for l_ in self.li:
            l_.energy = 420 * k
        self.win.energy = 90 * k


# ---------------------------------------------------------------- what sits in the back
class Passenger:
    """Too tall for a car. Head, neck, a narrow back, two arms with one joint too far down. pose(...) takes world places."""

    def __init__(self, m):
        self.m = m
        self.head = H.empty("p_head")
        _, _, me = BI.load("passenger")
        q = np.load(BI.ART / "passenger.npz")["c"].astype(np.float32)
        at = me.attributes.new("c", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", np.hstack([q, np.ones((len(q), 1), np.float32)]).ravel())
        me.materials.append(m["thing"])
        o = bpy.data.objects.new("p_skull", me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = self.head
        self.skull = o
        self.eye = []
        for s in (-1, 1):
            e = D.loft("p_eye", [[(C(a) * 0.0170 * C(b), S(a) * 0.0170 * C(b), 0.0170 * S(b)) for a in [2 * PI * i / 32 for i in range(32)]] for b in np.linspace(-1.5, 1.5, 17)], m["eye"], self.head)
            e.location = (s * 0.0300, -0.0600, 0.0110)
            self.eye.append(e)
        self.body = H.empty("p_body")                           # origin between the shoulders; hangs down
        rr = [(0.055, 0.050, 0.046), (0.030, 0.105, 0.070), (0.0, 0.178, 0.088), (-0.05, 0.196, 0.100), (-0.12, 0.178, 0.112), (-0.24, 0.162, 0.112), (-0.36, 0.148, 0.100), (-0.48, 0.150, 0.098), (-0.60, 0.160, 0.105)]
        rows_ = []
        for j in range(50):
            z = 0.055 - 0.655 * j / 49
            w, d = (np.interp(-z, [-q[0] for q in rr], [q[k] for q in rr]) for k in (1, 2))
            row = []
            for i in range(120):
                a = 2 * PI * i / 120
                f = 0.012 * S(a * 9 + 2.0 * noise.noise((C(a), S(a), z * 3))) + 0.018 * noise.noise((C(a) * 3, S(a) * 3, z * 7)) if z < 0.02 else 0
                row.append((C(a) * (w + f), S(a) * (d + f), z))
            rows_.append(row)
        self.rag = D.loft("p_rag", rows_, m["rag"], self.body)
        self.arm = []
        for i, s in enumerate((-1, 1)):
            up, fo = H.empty("p_up"), H.empty("p_fo")
            seg = lambda nm, L_, rs, mt, par: D.loft(nm, [[(C(a) * r_ * (1 + 0.10 * noise.noise((C(a) * 2, S(a) * 2, u * 6 + 9 * i))), S(a) * r_ * 0.9, L_ * u) for a in [2 * PI * k / 28 for k in range(28)]] for u, r_ in rs], mt, par)    # noqa: E731, B023
            seg("p_upm", 0.40, ((-0.05, 0.020), (0.0, 0.046), (0.15, 0.048), (0.40, 0.038), (0.70, 0.034), (0.92, 0.036), (1.0, 0.033), (1.05, 0.020)), m["rag"], up)
            seg("p_fom", 0.42, ((-0.06, 0.016), (-0.02, 0.030), (0.06, 0.032), (0.20, 0.030), (0.50, 0.024), (0.80, 0.0195), (0.97, 0.0185), (1.03, 0.0170)), m["thing"], fo)
            h = B.Hand(f"p_hand{i}", m["thingh"], m["claw"], s=-s, size=1.10, long=1.62, thin=0.78, knob=0.16, arm=0.06)
            self.arm.append((up, fo, h))
        self.on = True
        self.obs = [o for e in (self.head, self.body, *[q for a in self.arm for q in (a[0], a[1], a[2].root)]) for o in fam(e) if o.type != "EMPTY"]
        self.hide()

    def hide(self):
        for e in (self.head, self.body, *[q for a in self.arm for q in (a[0], a[1], a[2].root)]):
            e.matrix_world = FAR
        self._vis(False)

    def _vis(self, on):
        if on != self.on:
            for o in self.obs:
                o.hide_render = not on
            self.on = on

    def pose(self, head, look, sh=None, lean=(0, 0, 1), face=(0, 1, 0), roll=0.0, hands=(None, None), curl=(0.35, 0.35), hint=((-0.6, -0.2, -0.8), (0.6, -0.2, -0.8)), eyes=0.0, body=True, k=1.0):
        """head: middle of the head; look: a place it looks at; sh: between the shoulders; lean: which way the back goes up; face: where the chest points; hands: world matrices from B.grip."""
        self._vis(True)
        hd = V3(head)
        d = (V3(look) - hd).normalized()
        y = -d
        up = V3((0, 0, 1)) - y * y.z
        z = (up.normalized() if up.length > 0.05 else V3((0, 1, 0)))
        x = y.cross(z).normalized()
        self.head.matrix_world = tr(hd) @ Matrix((x, y, x.cross(y))).transposed().to_4x4() @ rot(roll, 4, "Y") @ Matrix.Scale(k, 4)
        if sh is None:                                          # the back hangs straight down from the neck
            sh, lean = self.head.matrix_world @ V3((0, 0.046, -0.285)), self.head.matrix_world.to_3x3() @ V3((0, 0, 1))
        sh = V3(sh)
        self.m["eyek"].inputs["Emission Strength"].default_value = eyes
        z = V3(lean).normalized()
        f = V3(face)
        y = -(f - z * f.dot(z)).normalized()
        M = tr(sh) @ Matrix((y.cross(z), y, z)).transposed().to_4x4()
        self.body.matrix_world = M if body else FAR
        for i, (up_, fo, h) in enumerate(self.arm):
            G = hands[i]
            if G is None:
                up_.matrix_world = fo.matrix_world = h.root.matrix_world = FAR
                continue
            s = (-1, 1)[i]
            a, w = M @ V3((s * 0.165, 0.0, -0.030)), G.translation
            L1, L2 = 0.40 * k, 0.42 * k
            v = w - a
            L_ = min(max(v.length, 0.12), (L1 + L2) * 0.995)
            u = v.normalized()
            q = (L1 * L1 - L2 * L2 + L_ * L_) / (2 * L_)
            hp = V3(hint[i])
            hp = (hp - u * hp.dot(u)).normalized()
            el = a + u * q + hp * math.sqrt(max(1e-6, L1 * L1 - q * q))
            for e, p0, p1, L0 in ((up_, a, el, 0.40), (fo, el, w, 0.42)):
                e.matrix_world = tr(p0) @ (p1 - p0).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, (p1 - p0).length / L0, 1))
            c = curl[i]
            h.set([c] * 4 if not isinstance(c, (tuple, list)) else c, 0.3)
            h.place(G)


def driver(m):
    """The man in the truck: a big beard, a flat cap, a checked coat."""
    g = TI.Logger(m, "tr", 1.10, coat="wool1", pants="pants", hat="cap", hatm="felt", hair="grey" if "grey" in m else "brown", beard=1.0, seed=6)
    face = next(o for o in g.head.children if o.name.startswith("h_face"))
    if face.data.shape_keys is None:
        face.shape_key_add(name="Basis")
    g.mouth = Q.speech(g.head, g.hc)
    return g

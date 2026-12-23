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
        plastic=g(D.mat("n_plastic", (0.030, 0.030, 0.034), 0.55, (0.024, 0.024, 0.027), 90, 0.25), 0.52, 0.35), soft=D.mat("n_soft", (0.046, 0.045, 0.050), 0.8, (0.036, 0.035, 0.040), 70, 0.2), fabric=D.mat("n_fabric", (0.105, 0.102, 0.112), 0.95, (0.070, 0.068, 0.076), 180, 0.5),
        piping=D.mat("n_piping", (0.170, 0.165, 0.175), 0.8), lining=D.mat("n_lining", (0.150, 0.145, 0.140), 0.95, (0.125, 0.120, 0.116), 90, 0.3), black=D.mat("n_black", (0.006, 0.006, 0.007), 0.85), piano=g(D.mat("n_piano", (0.008, 0.008, 0.010), 0.10), 0.10, 0.6),
        rubber=D.mat("n_rubber", (0.012, 0.012, 0.012), 0.8, (0.020, 0.019, 0.018), 20, 0.3), chrome=K._metal(D.mat("n_chrome", (0.60, 0.60, 0.60), 0.16, (0.50, 0.50, 0.50), 6), 1.0), steel=K._metal(D.mat("n_steel", (0.30, 0.30, 0.31), 0.36, (0.18, 0.17, 0.17), 9, 0.2), 1.0),
        belt=D.mat("n_belt", (0.028, 0.028, 0.031), 0.7, (0.018, 0.018, 0.020), 300, 0.4), buckle=D.mat("n_buckle", (0.45, 0.030, 0.022), 0.45), paint=g(D.mat("n_paint", (0.052, 0.064, 0.090), 0.24, (0.046, 0.056, 0.080), 3), 0.20, 0.6),
        glass=g(D.mat("n_glass", (0.006, 0.008, 0.012), 0.06), 0.05, 0.6), cream=g(D.mat("n_cream", (0.420, 0.370, 0.270), 0.42, (0.270, 0.205, 0.130), 2.6, 0.2), 0.36, 0.5), rust=D.mat("n_rust", (0.200, 0.095, 0.045), 0.7, (0.110, 0.052, 0.028), 8, 0.6),
        lamp0=D.mat("n_lamp0", (0.50, 0.50, 0.46), 0.15), mirror=mirrormat(), thing=skin("n_thing", (0.360, 0.340, 0.320), (0.070, 0.052, 0.054), (0.030, 0.016, 0.018)), rag=D.mat("n_rag", (0.022, 0.020, 0.025), 0.95, (0.012, 0.011, 0.014), 30, 0.9), claw=g(D.mat("n_claw", (0.150, 0.130, 0.110), 0.35), 0.3, 0.5),
        mine=D.mat("n_mine", (0.480, 0.310, 0.215), 0.55, (0.400, 0.245, 0.165), 40, 0.12), nail=D.mat("n_nail", (0.560, 0.390, 0.310), 0.35), hoodie=D.mat("n_hoodie", (0.080, 0.105, 0.150), 0.95, (0.055, 0.074, 0.108), 120, 0.4),
        concrete=D.mat("n_concrete", (0.330, 0.320, 0.300), 0.9, (0.210, 0.200, 0.185), 5, 0.4), metalw=g(D.mat("n_metalw", (0.560, 0.555, 0.540), 0.45, (0.400, 0.395, 0.380), 2.4, 0.1), 0.42, 0.4), pumpred=g(D.mat("n_pumpred", (0.380, 0.045, 0.030), 0.35, (0.260, 0.030, 0.022), 3, 0.1), 0.3, 0.5), brick=D.mat("n_brick", (0.260, 0.225, 0.190), 0.9, (0.170, 0.140, 0.115), 9, 0.5))
    for k, c in dict(red=(1.0, 0.045, 0.020), tail=(1.0, 0.040, 0.020), hi=(1.0, 0.93, 0.76), amber=(1.0, 0.42, 0.06), dash=(0.62, 0.80, 1.0), panel=(1.0, 0.97, 0.90), window=(1.0, 0.80, 0.50), dome=(1.0, 0.86, 0.66), shine=(0.80, 0.95, 0.72), screen=(0.10, 0.16, 0.26), sign=(1.0, 0.90, 0.72)).items():
        m[k], m[k + "k"] = V.emit("n_" + k, c, 1.0)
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
        ax = lambda z: o + ln * (z / h) ** 1.6 + V3((0, 0, z))    # noqa: B023, E731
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
        for s in (-1, 1):
            def bank(u, v, s=s):
                o = 3.68 + 2.9 * u
                a = 2 * np.pi * (ys[0] + (ys[-1] - ys[0]) * v) / L
                z = -0.012 - 0.05 * K.ss((o - 3.7) / 0.5) - 0.16 * np.exp(-((o - 5.5) / 0.45) ** 2) + 0.018 * np.sin(a * 7 + o * 5) * K.ss((o - 4.2) / 0.6)
                return s * o - self.off, ys[0] + (ys[-1] - ys[0]) * v, z
            K.sheet("n_bank", bank, 14, 300, m["shoulder"], r)
            K.sheet("n_field", lambda u, v, s=s: (s * (6.5 + 7 * u) - self.off, ys[0] + (ys[-1] - ys[0]) * v, -0.05 + 0 * u), 3, 3, m["soil"], r)
            K.sheet("n_deep", lambda u, v, s=s: (s * 11.6 - self.off + 0 * u, ys[0] + (ys[-1] - ys[0]) * v, -0.1 + 1.95 * u), 2, 2, m["crop"], r)
            x0, x1 = sorted((s * 11.3 - self.off, s * 62 - self.off))
            crown("n_crown", x0, x1, ys[0], ys[-1], m["crop"], r, cell=0.9)
        sp = []
        for s in (-1, 1):
            for k in range(7):
                for q in range(int(L)):
                    rr = random.Random(q * 101 + k * 7 + (s > 0) * 5003)
                    jx, sc, a = rr.gauss(0, 0.05), rr.uniform(0.86, 1.10), rr.choice((0, PI)) + rr.gauss(0, 0.12)
                    sp += [(s * (6.75 + 0.76 * k) + jx - self.off, y + q + 0.5, sc, a) for y in ys[:-1]]
        rows("n_rows", meshes, sp, r)
        for y in ys[:-1]:                                       # one pole and two reflector posts in every stretch
            D.tube("n_pole", [V3((8.6 - self.off, y + 20, -0.2)), V3((8.63 - self.off, y + 20, 4.4)), V3((8.6 - self.off, y + 20, 8.8))], 0.13, m["pole"], r)
            bx("n_arm", (8.6 - self.off, y + 20, 8.2), (2.3, 0.10, 0.13), m["pole"], r, 0.01)
            for xx in (-1.0, -0.45, 0.45, 1.0):
                D.tube("n_wire", [V3((8.6 + xx - self.off, y + 20 + L * q / 6, 8.35 - 1.1 * 4 * (q / 6) * (1 - q / 6))) for q in range(7)], 0.012, m["black"], r)
            for yy, s in ((8, 1), (32, 1), (20, -1), (44, -1)):
                bx("n_post", (s * 5.0 - self.off, y + yy, 0.42), (0.075, 0.045, 0.95), m["white"], r, 0.004), bx("n_glint", (s * 5.0 - self.off, y + yy - 0.026, 0.76), (0.050, 0.008, 0.090), m["amber"], r, 0.002)
        self.all = [o for o in fam(r) if o.type != "EMPTY"]
        self.on = True

    def set(self, d, shift=0.0, on=True):
        self.root.location = (shift, -(d % L), 0)
        if on != self.on:
            for o in self.all:
                o.hide_render = not on
            self.on = on


# ---------------------------------------------------------------- the inside of the car
class Cabin:
    """dash(speed), belt(on), doors, mirror(camera, what to show), wheel."""

    def __init__(self, m, sc):
        self.m, r = m, H.empty("n_cabin")
        self.root = r
        pl, so = m["plastic"], m["soft"]
        prof = [(1.06, 0.960), (0.94, 0.985), (0.80, 1.000), (0.68, 1.004), (0.61, 0.992), (0.585, 0.965), (0.580, 0.900), (0.590, 0.840), (0.570, 0.790), (0.575, 0.740), (0.64, 0.66), (0.72, 0.60), (0.80, 0.40)]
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
        # outside, in front
        K.sheet("n_hoodx", lambda u, v: ((u * 2 - 1) * (0.86 - 0.10 * v), 1.06 + 1.10 * v, 0.945 - 0.035 * v - 0.16 * v ** 6 - 0.10 * np.abs(u * 2 - 1) ** 6 + 0.012 * np.exp(-((np.abs(u * 2 - 1) - 0.62) / 0.05) ** 2)), 40, 30, m["paint"], r)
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
        self.li["dash"].energy, self.li["redl"].energy, self.li["domel"].energy = 0.16 * dash, 0.030 * belt, 3.4 * dome

    def lamps(self, k):
        for l_ in self.head:
            l_.energy = 1500 * k
        self.pool.energy = 620 * k

    def aim(self, cam, to=BACKWIN):
        """Turns the mirror so that from `cam` you see `to` in it. Returns where the camera stands on the other side of the glass."""
        a, b = (V3(cam) - MIR).normalized(), (V3(to) - MIR).normalized()
        n = (a + b).normalized()
        x = V3((0, 0, 1)).cross(-n).normalized() * -1
        x = n.cross(V3((0, 0, 1))).normalized() * -1
        z = x.cross(-n).normalized()
        z = z if z.z > 0 else -z
        self.mir.matrix_local = tr(MIR) @ Matrix((x, -n, z)).transposed().to_4x4()
        d = V3(cam) - MIR
        return V3(cam) - n * 2 * d.dot(n)


FONT = D.__file__.replace("tools/horror/detail.py", "assets/fonts/Inter-Black.otf")

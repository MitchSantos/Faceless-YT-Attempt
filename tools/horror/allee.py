"""A forest road in the north of Germany on a stormy night (Nightmare Minutes EP57, the Wild Hunt): wet asphalt with one white line, an avenue of bare limes, an old
oak that stands in the middle of the road, clouds that race, a hundred dogs, a rider on a grey horse, a chain out of the sky, a boy with a red scarf.
The road runs along Y, the white line is x = 0, the oak stands at the origin; I come from -Y."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import belle as BL
import bengal as B
import birch as BI
import breizh as BZ
import car as K
import detail as D
import eier as X
import eire as E
import gloam as Z
import hag as H
import mere as ME
import station as Q
import timber as TI
import umi as U
import village as V
import wheat as W
import wolf as WF
from barbe import fam, show

C, S, PI = math.cos, math.sin, math.pi
FAR = B.FAR
tr, rot = Matrix.Translation, Matrix.Rotation
MOON = V3((-0.30, 0.86, 0.50)).normalized()                     # beyond the oak, a little to the left


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def sm(v):
    v = np.clip(v, 0, 1)
    return v * v * (3 - 2 * v)


# ---------------------------------------------------------------- materials
def asphalt():
    """Old wet asphalt: stones in tar, dark puddle patches that shine."""
    m = D.mat("al_asph", (0.075, 0.077, 0.081), 0.6, (0.026, 0.027, 0.030), 95, 0.35)
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
    tc, no, mr, mx, dk = N("TexCoord"), N("TexNoise"), N("MapRange"), N("MixRGB"), N("MapRange")
    src = b.inputs["Base Color"].links[0].from_socket
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 0.62, 5
    ln(tc.outputs["Object"], no.inputs["Vector"])
    for q, a, c, e, g in ((mr, 0.44, 0.58, 0.16, 0.62), (dk, 0.44, 0.58, 0.55, 1.0)):
        q.interpolation_type = "SMOOTHSTEP"
        for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (a, c, e, g)):
            q.inputs[k].default_value = v
        ln(no.outputs["Fac"], q.inputs["Value"])
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 1.0
    ln(src, mx.inputs[1]), ln(dk.outputs[0], mx.inputs[2]), ln(mx.outputs[0], b.inputs["Base Color"])
    ln(mr.outputs[0], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.6
    return m


def paint():
    """White road paint, chipped and rubbed thin at the edges."""
    m = D.mat("al_paint", (0.70, 0.71, 0.68), 0.55, (0.52, 0.53, 0.51), 60, 0.25)
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
    tc, no, sx, ab, ed, ad, mr = N("TexCoord"), N("TexNoise"), N("SeparateXYZ"), N("Math"), N("MapRange"), N("Math"), N("MapRange")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 26, 7
    ln(tc.outputs["Object"], no.inputs["Vector"]), ln(tc.outputs["Object"], sx.inputs[0])
    ab.operation, ad.operation = "ABSOLUTE", "SUBTRACT"
    ln(sx.outputs["X"], ab.inputs[0]), ln(ab.outputs[0], ed.inputs["Value"])
    for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (0.058, 0.080, 0.0, 0.36)):
        ed.inputs[k].default_value = v
    ln(no.outputs["Fac"], ad.inputs[0]), ln(ed.outputs[0], ad.inputs[1]), ln(ad.outputs[0], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.31, 0.37
    ln(mr.outputs[0], b.inputs["Alpha"])
    return m


def mats():
    m = dict(ME.mats())
    M, a = D.mat, (lambda q, k=0.0075, most=0.97: BI.air(q, k, most))
    m.update(
        asph=a(asphalt(), 0.006), line=paint(), litter=a(M("al_litter", (0.120, 0.075, 0.042), 1.0, (0.050, 0.034, 0.022), 5.5, 1.0)), grassv=a(M("al_grassv", (0.110, 0.125, 0.060), 1.0, (0.060, 0.062, 0.034), 9, 0.9)),
        blade=a(M("al_blade", (0.190, 0.200, 0.105), 0.8, (0.115, 0.115, 0.060), 7, 0.1)), soilk=M("al_soilk", (0.050, 0.036, 0.026), 1.0, (0.026, 0.019, 0.014), 26, 0.9),
        limeb=a(TI._bark("al_limeb", (0.190, 0.180, 0.160), (0.085, 0.080, 0.072), 9.0, 0.5)), wood_=a(M("al_wood", (0.110, 0.098, 0.084), 0.95, (0.052, 0.046, 0.041), 14, 0.5)), white_=a(M("al_white", (0.40, 0.40, 0.38), 0.9, (0.26, 0.26, 0.25), 16, 0.4)),
        oakb=TI._bark("al_oakb", (0.230, 0.196, 0.160), (0.130, 0.108, 0.088), 15.0, 0.8), oakw=M("al_oakw", (0.560, 0.400, 0.235), 0.8, (0.420, 0.290, 0.165), 26, 0.6), leafo=M("al_leafo", (0.300, 0.150, 0.062), 0.75, (0.170, 0.082, 0.036), 5, 0.1),
        parka=M("al_parka", (0.070, 0.095, 0.082), 0.75, (0.048, 0.066, 0.058), 300, 0.12), mskin=M("al_mskin", (0.560, 0.365, 0.275), 0.55, (0.455, 0.275, 0.205), 45, 0.12), mnail=M("al_mnail", (0.640, 0.440, 0.360), 0.35),
        knitr=M("al_knitr", (0.620, 0.022, 0.018), 0.95, (0.400, 0.012, 0.011), 240, 0.35), iron_=BI._metal(M("al_iron", (0.330, 0.335, 0.350), 0.42, (0.150, 0.145, 0.145), 40, 0.35), 0.85),
        horng=M("al_horng", (0.420, 0.330, 0.210), 0.35, (0.150, 0.105, 0.068), 9, 0.10), felt_=M("al_felt", (0.050, 0.048, 0.052), 1.0, (0.036, 0.035, 0.038), 210, 0.3), greyh=M("al_greyh", (0.500, 0.510, 0.530), 0.55, (0.340, 0.350, 0.375), 40),
        goldc=BI._metal(M("al_goldc", (1.0, 0.66, 0.22), 0.25, (0.80, 0.47, 0.12), 30, 0.05), 1.0), purse=M("al_purse", (0.150, 0.092, 0.052), 0.7, (0.090, 0.054, 0.030), 22, 0.6), tapew=M("al_tapew", (0.70, 0.70, 0.68), 0.6), steel_=BI._metal(M("al_steel", (0.5, 0.5, 0.52), 0.3), 0.9),
    )
    m["hood2"].node_tree  # the boy's sweatshirt keeps its blue
    W._translucent(m["leafo"], 0.25)
    m["dogeye"], m["dogeyek"] = V.emit("al_dogeye", (0.62, 0.82, 1.0), 0.55)
    m["dogtoe"] = D.mat("al_dogtoe", (0.036, 0.035, 0.040), 0.75, (0.016, 0.016, 0.019), 260, 0.5)
    m["broeye"] = M("al_broeye", (0.100, 0.046, 0.020), 0.06, (0.060, 0.026, 0.012), 90)
    m["dognose"] = M("al_dognose", (0.008, 0.008, 0.009), 0.3)
    m["spark"], m["sparkk"] = V.emit("al_spark", (1.0, 0.62, 0.26), 9.0)
    return m


# ---------------------------------------------------------------- the sky
class Storm:
    """Clouds that race in front of a moon nobody sees. set(t, ...): lo/hi the dark of the clouds, moon the light behind them, flash 0..1."""

    def __init__(self, sc):
        nt = sc.world.node_tree
        self.bg = nt.nodes["Background"]
        N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new

        def mt(op, a, b=None, c=None):
            q = N("Math")
            q.operation = op
            for i, v in enumerate((a, b, c)):
                if v is None:
                    continue
                if isinstance(v, (int, float)):
                    q.inputs[i].default_value = v
                else:
                    ln(v, q.inputs[i])
            return q.outputs[0]

        def rg(v, a, b, c=0.0, d=1.0):
            q = N("MapRange")
            q.interpolation_type = "SMOOTHSTEP"
            for k, x in zip(("From Min", "From Max", "To Min", "To Max"), (a, b, c, d)):
                q.inputs[k].default_value = x
            ln(v, q.inputs["Value"])
            return q.outputs["Result"]
        tc, no = N("TexCoord"), N("VectorMath")
        no.operation = "NORMALIZE"
        ln(tc.outputs["Generated"], no.inputs[0])
        d = no.outputs[0]
        sx = N("SeparateXYZ")
        ln(d, sx.inputs[0])
        z = mt("ADD", mt("MAXIMUM", sx.outputs["Z"], 0.0), 0.17)
        cb = N("CombineXYZ")
        ln(mt("DIVIDE", sx.outputs["X"], z), cb.inputs[0]), ln(mt("DIVIDE", sx.outputs["Y"], z), cb.inputs[1])

        def cloud(scale, detail, rough, warp):
            mp, n = N("Mapping"), N("TexNoise")
            ln(cb.outputs[0], mp.inputs["Vector"]), ln(mp.outputs[0], n.inputs["Vector"])
            n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value, n.inputs["Distortion"].default_value = scale, detail, rough, warp
            return n.outputs["Fac"], mp.inputs["Location"]
        big, self.l1 = cloud(0.62, 8, 0.60, 0.55)
        fine, self.l2 = cloud(1.70, 7, 0.62, 0.30)
        dens = mt("ADD", mt("MULTIPLY", big, 0.68), mt("MULTIPLY", fine, 0.32))
        body, edge = rg(dens, 0.40, 0.56), rg(dens, 0.35, 0.47)
        dt = N("VectorMath")
        dt.operation = "DOT_PRODUCT"
        ln(d, dt.inputs[0])
        dt.inputs[1].default_value = MOON
        dm = mt("MAXIMUM", dt.outputs["Value"], 0.0)
        glow = mt("ADD", mt("MULTIPLY", mt("POWER", dm, 5.0), 0.20), mt("ADD", mt("MULTIPLY", mt("POWER", dm, 34.0), 0.50), mt("MULTIPLY", mt("POWER", dm, 500.0), 1.2)))
        lit = mt("MULTIPLY", glow, mt("ADD", mt("MULTIPLY", mt("SUBTRACT", 1.0, body), 1.0), 0.035))        # thin clouds let it through
        rim = mt("MULTIPLY", glow, mt("MULTIPLY", mt("SUBTRACT", edge, body), 1.1))
        self.moon = N("Math")
        self.moon.operation = "MULTIPLY"
        ln(mt("ADD", lit, rim), self.moon.inputs[0])
        fd = N("VectorMath")
        fd.operation = "DOT_PRODUCT"
        ln(d, fd.inputs[0])
        self.fdir = fd.inputs[1]
        self.fl = N("Math")
        self.fl.operation = "MULTIPLY"
        ln(mt("MULTIPLY", mt("POWER", mt("MAXIMUM", fd.outputs["Value"], 0.0), 7.0), mt("POWER", dens, 2.2)), self.fl.inputs[0])
        gr = N("ValToRGB")                                      # dark from the ground up, broken by the clouds
        self.e = gr.color_ramp.elements
        ln(mt("ADD", sx.outputs["Z"], mt("MULTIPLY", mt("SUBTRACT", dens, 0.5), 0.9)), gr.inputs[0])
        self.e[0].position, self.e[1].position = 0.0, 0.80

        def tint(v, col):
            q = N("VectorMath")
            q.operation = "SCALE"
            q.inputs[0].default_value = col
            ln(v, q.inputs["Scale"])
            return q.outputs[0]

        def plus(a, b):
            q = N("VectorMath")
            ln(a, q.inputs[0]), ln(b, q.inputs[1])
            return q.outputs[0]
        out = plus(plus(gr.outputs[0], tint(self.moon.outputs[0], (0.62, 0.74, 0.92))), tint(self.fl.outputs[0], (0.72, 0.80, 1.0)))
        hz = N("MixRGB")                                        # the mist takes the lowest part of it
        ln(rg(sx.outputs["Z"], -0.02, 0.20, 1.0, 0.0), hz.inputs[0]), ln(out, hz.inputs[1])
        self.hz = hz.inputs[2]
        ln(hz.outputs[0], self.bg.inputs["Color"])

    def set(self, t, lo=(0.030, 0.040, 0.062), hi=(0.010, 0.014, 0.026), moon=1.0, flash=0.0, at=(0.3, 0.8, 0.4), mist=(0.036, 0.046, 0.064), wind=(0.16, -0.05), off=(0.0, 0.0)):
        self.e[0].color, self.e[1].color = (*lo, 1), (*hi, 1)
        self.moon.inputs[1].default_value = moon
        self.fl.inputs[1].default_value = flash
        self.fdir.default_value = V3(at).normalized()
        self.hz.default_value = (*mist, 1)
        BI.mist(mist)
        self.l1.default_value = (off[0] - wind[0] * t, off[1] - wind[1] * t, 0.02 * t)
        self.l2.default_value = (3.1 + off[0] * 1.5 - 1.5 * wind[0] * t, 1.7 + off[1] * 1.5 - 1.5 * wind[1] * t, 0.05 * t)


# ---------------------------------------------------------------- trees
class Tree:
    """Collects rods into one mesh."""

    def __init__(self):
        self.v, self.f, self.mi, self.n = [], [], [], 0
        self.tips = []

    def rod(self, P, R, n, mi=0, rough=0.0, seed=0.0):
        P, R = np.asarray(P, float), np.asarray(R, float)
        t = np.gradient(P, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
        up = np.where(np.abs(t[:, 2:3]) < 0.92, np.array((0, 0, 1.0)), np.array((1.0, 0, 0)))
        x = np.cross(t, up)
        x /= np.linalg.norm(x, axis=1)[:, None] + 1e-9
        for i in range(1, len(x)):                              # no sudden twist where the helper axis changes
            q = x[i - 1] - t[i] * (x[i - 1] @ t[i])
            x[i] = q / (np.linalg.norm(q) + 1e-9)
        y = np.cross(t, x)
        a = 2 * np.pi * np.arange(n) / n
        q = P[:, None] + (x[:, None] * np.cos(a)[None, :, None] + y[:, None] * np.sin(a)[None, :, None]) * R[:, None, None]
        if rough:
            q = q + (x[:, None] * np.cos(a)[None, :, None] + y[:, None] * np.sin(a)[None, :, None]) * R[:, None, None] * rough * V.nz(np.repeat(np.arange(len(P)) * 0.45, n) + seed, np.tile(np.cos(a) * 1.7 + np.sin(a * 2) * 0.6, len(P)), 1.0, seed).reshape(len(P), n, 1)
        k = self.n
        self.v.append(q.reshape(-1, 3))
        j, i = np.meshgrid(np.arange(len(P) - 1), np.arange(n), indexing="ij")
        self.f.append(np.stack([k + j * n + i, k + j * n + (i + 1) % n, k + (j + 1) * n + (i + 1) % n, k + (j + 1) * n + i], -1).reshape(-1, 4))
        self.mi.append(np.full((len(P) - 1) * n, mi))
        self.n += len(P) * n

    def limb(self, rng, p, d, L, r, lv, last, wob=0.16, up=0.05, sides=(12, 8, 5, 3, 3), kids=(9, 6, 5, 4), k0=0.25, ang=(0.7, 1.15), shrink=(0.42, 0.62), thin=0.55):
        n = (13, 9, 7, 5, 4)[min(lv, 4)]
        P, R, D_ = [np.array(p, float)], [r], []
        d = np.array(d, float) / np.linalg.norm(d)
        for k in range(n):
            d = d + np.array((rng.gauss(0, wob), rng.gauss(0, wob), rng.gauss(up, wob * 0.8)))
            d /= np.linalg.norm(d)
            P.append(P[-1] + d * L / n), R.append(r * (1 - (0.80 if lv else 0.72) * (k + 1) / n) + 0.002), D_.append(d)
        self.rod(P, R, sides[min(lv, 4)], 0, 0.10 if lv == 0 else 0.0, rng.random() * 9)
        if lv >= last:
            self.tips.append(P[-1]), self.tips.append(P[-2])
            return
        for q in range(kids[min(lv, 3)]):
            u = k0 + (1 - k0) * (q + rng.random()) / kids[min(lv, 3)] if lv == 0 else 0.22 + 0.78 * (q + rng.random()) / kids[min(lv, 3)]
            i = min(n - 1, int(u * n))
            a = D_[i]
            s = np.cross(a, (0.3, 0.2, 1.0) if abs(a[2]) < 0.9 else (1.0, 0.1, 0))
            s /= np.linalg.norm(s)
            w = np.cross(a, s)
            f, g = rng.uniform(0, 2 * PI), rng.uniform(*ang)
            e = a * C(g) + (s * C(f) + w * S(f)) * S(g)
            f_ = u * n - i
            self.limb(rng, P[i] * (1 - f_) + P[i + 1] * f_, e, L * rng.uniform(*shrink) * (1.25 - 0.55 * u if lv == 0 else 1.0), R[i] * thin * rng.uniform(0.8, 1.1), lv + 1, last, wob * 1.15, up, sides, kids, k0, ang, shrink, thin)

    def mesh(self, name, ms):
        me = bpy.data.meshes.new(name)
        v, f = np.concatenate(self.v), np.concatenate(self.f)
        me.from_pydata(v.tolist(), [], f.tolist())
        for q in ms:
            me.materials.append(q)
        me.polygons.foreach_set("material_index", np.concatenate(self.mi).astype(np.int32))
        me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
        return me


def lime(rng, m, h=15.0, r=0.27, band=True, last=3):
    """A bare avenue tree: a straight trunk with a white painted band, a crown that starts above the lorries."""
    t = Tree()
    t.limb(rng, (0, 0, -0.3), (0, 0, 1), h, r, 0, last, 0.035, 0.05, (12, 6, 4, 3, 3), (15, 6, 5), 0.30, (0.65, 1.05), (0.26, 0.38), 0.42)
    if band:
        a = np.arange(13) * 2 * np.pi / 12
        _ = a
        P = t.v[0].reshape(-1, 12, 3)
        c, k = P.mean(1), 1.02
        z = [0.95, 0.955, 1.20, 1.45, 1.455]
        rows = []
        for q, w in zip(z, (1.0, k, k, k, 1.0)):
            j = max(1, int(np.searchsorted(c[:, 2], q)))
            u = (q - c[j - 1, 2]) / (c[j, 2] - c[j - 1, 2])
            ring = P[j - 1] * (1 - u) + P[j] * u
            rows.append(ring.mean(0) + (ring - ring.mean(0)) * w)
        k0 = t.n
        t.v.append(np.concatenate(rows))
        j, i = np.meshgrid(np.arange(4), np.arange(12), indexing="ij")
        t.f.append(np.stack([k0 + j * 12 + i, k0 + j * 12 + (i + 1) % 12, k0 + (j + 1) * 12 + (i + 1) % 12, k0 + (j + 1) * 12 + i], -1).reshape(-1, 4))
        t.mi.append(np.full(48, 1))
        t.n += 60
    return t.mesh("x_lime", [m["limeb"] if band else m["wood_"], m["white_"]])


# ---------------------------------------------------------------- the road
def hw(y):
    """Half the width of the road: it opens round the oak."""
    return 3.0 + 3.3 * np.exp(-(np.asarray(y, float) / 7.5) ** 2)


def ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    a, h = np.abs(x), hw(y)
    road = 0.05 * (1 - np.minimum(1, a / h) ** 2)
    out = a - h
    v = 0.03 * V.nz(x * 0.9, y * 0.9, 1.0, 3) + 0.03
    ditch = -0.42 * np.exp(-((out - 2.4) / 0.60) ** 2)
    wood = sm((out - 3.2) / 5) * (0.22 + 0.30 * V.nz(x * 0.12, y * 0.12, 1.0, 5) + 0.06 * V.nz(x * 0.7, y * 0.7, 1.0, 8))
    r = np.hypot(x, y)
    heave = 0.10 * np.exp(-((r - 1.25) / 0.55) ** 2) * (0.7 + 0.3 * V.nz(x * 1.3, y * 1.3, 1.0, 2))
    return np.where(out < 0, road + heave, sm(out / 0.5) * v - 0.02 + ditch + wood)


def gz(x, y):
    return float(ground(np.array([x]), np.array([y]))[0])


ROZ = ((-0.5, 1.60), (0.0, 1.24), (0.25, 1.03), (0.6, 0.90), (1.1, 0.80), (1.7, 0.755), (2.4, 0.76), (3.0, 0.86), (3.5, 0.80), (3.9, 0.45), (4.1, 0.05))


def oak_r(a, z):
    """How thick the oak is at height z in the direction a (arrays)."""
    a, z = np.asarray(a, float), np.asarray(z, float)
    R = np.interp(z, *zip(*ROZ))
    fl = np.clip(1 - z / 1.1, 0, 1.5)
    return R * (1 + 0.13 * fl * np.cos(7 * a + 0.8 * np.sin(2 * a)) + 0.045 * V.nz(np.cos(a) * 1.3, np.sin(a) * 1.3 + z * 0.55, 1.0, 4)) + 0.022 * V.nz(a * 5.2, z * 0.8, 1.0, 9)


def on_oak(a, z, off=0.0):
    r = float(oak_r(np.array([a]), np.array([z]))[0]) + off
    return V3((C(a) * r, S(a) * r, z))


class Oak:
    """The old oak in the middle of the road, with its roots, the plates of asphalt round its foot and a poster. pull(k): it is dragged out of the ground."""

    def __init__(self, m, seed=11):
        rng = random.Random(seed)
        e = self.root = H.empty("al_oak")
        n, j = 128, 74
        zz = np.linspace(-0.5, 4.1, j)
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        A_, ZZ = np.meshgrid(a, zz)
        R = oak_r(A_.ravel(), ZZ.ravel()).reshape(j, n)
        t = Tree()
        t.v.append(np.stack([np.cos(A_) * R, np.sin(A_) * R, ZZ], -1).reshape(-1, 3))
        q, i = np.meshgrid(np.arange(j - 1), np.arange(n), indexing="ij")
        t.f.append(np.stack([q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i], -1).reshape(-1, 4))
        t.mi.append(np.zeros((j - 1) * n, int))
        t.n = n * j
        for k in range(7):
            b = 2 * PI * (k + 0.5) / 7 + rng.uniform(-0.2, 0.2)
            z0 = rng.uniform(2.7, 3.4)
            t.limb(rng, (C(b) * 0.30, S(b) * 0.30, z0 - 0.25), (C(b), S(b), rng.uniform(0.45, 1.1)), rng.uniform(6.2, 8.6), rng.uniform(0.30, 0.40), 1, 4, 0.17, 0.05, (16, 14, 8, 5, 3), (8, 8, 6, 4), 0.25, (0.6, 1.15), (0.42, 0.62), 0.60)
        t.limb(rng, (0, 0, 3.3), (0.05, 0.1, 1), 7.5, 0.40, 1, 4, 0.15, 0.05, (16, 14, 8, 5, 3), (8, 8, 6, 4), 0.25, (0.6, 1.1), (0.42, 0.60), 0.60)
        self.tree = bpy.data.objects.new("al_oak_t", t.mesh("al_oak_t", [m["oakb"]]))
        self.tree.parent = e
        bpy.context.scene.collection.objects.link(self.tree)
        r = np.random.default_rng(4)                            # some of last year's leaves are still on
        T_ = np.array(t.tips)
        c = T_[r.integers(0, len(T_), 5200)] + r.normal(size=(5200, 3)) * 0.12
        self.lv = leaves("al_oak_l", c, r, m["leafo"], e, (0.035, 0.070))
        for k in range(9):                                      # roots over and under the road
            b = 2 * PI * k / 9 + rng.uniform(-0.18, 0.18)
            P, Rr = [], []
            for q in range(15):
                u = q / 14
                d = 0.80 + (1.7 + 0.5 * rng.random()) * u if q == 0 else P[-1][3] + 0.155
                b += rng.gauss(0, 0.035)
                P.append((C(b) * d, S(b) * d, 0.17 - 0.20 * u - 0.12 * u ** 3 + 0.02 * S(9 * u + k), d)), Rr.append(0.19 * (1 - u) ** 0.8 + 0.022)
            t2 = Tree()
            t2.rod([p[:3] for p in P], Rr, 12, 0, 0.16, k)
            o = bpy.data.objects.new("al_root", t2.mesh("al_root", [m["oakb"]]))
            o.parent = e
            bpy.context.scene.collection.objects.link(o)
        V.grid("al_foot", 48, 8, lambda u, v: (np.cos(u * 2 * np.pi) * (0.7 + 0.72 * v), np.sin(u * 2 * np.pi) * (0.7 + 0.72 * v), 0.125 - 0.02 * v + 0.02 * V.nz(np.cos(u * 6.28) * 4 + v * 3, np.sin(u * 6.28) * 4, 1.0, 1)), m["soilk"])
        self.plates = []                                        # broken pieces of road that lie flat until something lifts them
        N = 13
        cut = [2 * PI * (k + rng.uniform(-0.25, 0.25)) / N for k in range(N)]
        for k in range(N):
            b0, b1 = cut[k], cut[(k + 1) % N] + (2 * PI if k == N - 1 else 0)
            for ring, (r0, r1) in enumerate(((1.30, 1.78), (1.79, 2.40))):
                g = 0.012
                w = rng.uniform(-0.07, 0.07)
                pts = []
                for s in range(7):
                    q = b0 + g / r1 + (b1 - b0 - 2 * g / r1) * s / 6
                    pts.append((q, r1 + (w if ring else 0) + (0.03 * S(q * 23) if ring else 0)))
                for s in range(7):
                    q = b1 - g / r0 - (b1 - b0 - 2 * g / r0) * s / 6
                    pts.append((q, r0 + (0.035 * S(q * 19) if not ring else 0)))
                mid = (b0 + b1) / 2
                piv = V3((C(mid) * r1, S(mid) * r1, 0))
                vs = []
                for dz in (0.006, -0.075):
                    for q, d in pts:
                        x, y = C(q) * d, S(q) * d
                        vs.append((x - piv.x, y - piv.y, gz(x, y) + dz))
                L = len(pts)
                fs = [tuple(range(L))[::1], tuple(range(2 * L - 1, L - 1, -1))] + [(i, L + i, L + (i + 1) % L, (i + 1) % L) for i in range(L)]
                o = E.solid("al_plate", vs, fs, m["asph"], None, False)
                o.location = piv
                self.plates.append((o, mid, ring, rng.random()))
        self.poster = None
        self.pull()

    def pull(self, k=0.0, shake=0.0, t=0.0):
        """k 0..1: how far out it is; it leans towards +Y, where the chain goes up."""
        self.k = k
        j = shake * 0.012
        self.M = tr((j * S(t * 61), j * S(t * 47 + 1), 0.16 * k)) @ rot(-0.075 * k, 4, "X") @ rot(0.012 * k, 4, "Y")
        self.root.matrix_world = self.M
        for o, a, ring, q in self.plates:
            h = k * (0.30 if ring == 0 else 0.13) * (0.5 + q) * (1.0 + 0.4 * S(a))
            o.matrix_world = tr(o.location) @ rot(a, 4, "Z") @ rot(h, 4, "Y") @ rot(-a, 4, "Z")


def leaves(name, c, r, mt, par=None, size=(0.030, 0.055), flat=False, bend=0.25):
    """Dead leaves at the points c: small folded quads."""
    n = len(c)
    a, b = r.normal(size=(n, 3)), r.normal(size=(n, 3))
    if flat:
        a[:, 2] *= 0.10
        b[:, 2] *= 0.10
    a /= np.linalg.norm(a, axis=1)[:, None]
    b -= (a * b).sum(1)[:, None] * a
    b /= np.linalg.norm(b, axis=1)[:, None]
    w = np.cross(a, b)
    s = r.uniform(*size, (n, 1))
    q, f = _oakleaf(c, a, b, w, s, bend)
    return E.solid(name, q, f, mt, par, False)


LOBE = ((-1.35, 0.02), (-0.80, 0.04), (-0.62, 0.24), (-0.44, 0.14), (-0.20, 0.42), (0.02, 0.24), (0.26, 0.52), (0.46, 0.30), (0.68, 0.36), (0.88, 0.16), (1.0, 0.02))    # an oak leaf: along, half width


def _oakleaf(c, a, b, w, s, bend):
    """Leaves at c: a = along the stalk, b = across, w = up, s = half length (n, 1). Returns points and faces."""
    u, h = np.array(LOBE).T
    k, n = len(u), len(c)
    arc = 0.22 * (1 - u ** 2)                                   # curled along, folded across
    P = [c[:, None] + s[:, None] * (u[:, None] * a[:, None] + y[:, None] * b[:, None] + (z + arc)[:, None] * w[:, None])
         for y, z in ((0 * h, 0 * h), (h, h * bend * 1.8), (-h, h * bend * 1.8))]
    i = np.arange(k - 1)
    one = np.concatenate([np.stack([i, i + 1, i + 1 + k, i + k], 1), np.stack([i + 1, i, i + 2 * k, i + 1 + 2 * k], 1)])
    return np.concatenate(P, 1).reshape(-1, 3), (one[None] + 3 * k * np.arange(n)[:, None, None]).reshape(-1, 4)


class Allee:
    """The road, the avenue and the forest."""

    def __init__(self, m, rng):
        r = np.random.default_rng(3)

        def land(u, v):
            q = 2 * u - 1
            x = np.sign(q) * (2.2 * np.abs(q) + 9 * np.abs(q) ** 2 + 60 * np.abs(q) ** 5)
            y = np.sign(2 * v - 1) * (30 * np.abs(2 * v - 1) + 120 * np.abs(2 * v - 1) ** 3)
            z = ground(x, y)
            return x, y, np.where(np.abs(x) < hw(y) - 0.12, z - 0.30, z)
        V.grid("al_land", 260, 460, land, m["litter"])

        def road(u, v):
            y = np.sign(2 * v - 1) * (24 * np.abs(2 * v - 1) + 126 * np.abs(2 * v - 1) ** 3)
            x = (2 * u - 1) * (hw(y) + 0.05 * V.nz(y * 0.9, 0 * y + np.sign(u - 0.5) * 3, 1.0, 6))
            return x, y, ground(x, y) + 0.001
        V.grid("al_road", 60, 640, road, m["asph"])
        for y0, y1 in ((-150, -1.32), (1.32, 150)):
            def strip(u, v, y0=y0, y1=y1):
                x, y = (u - 0.5) * 0.164, y0 + (y1 - y0) * v
                return x, y, ground(x, y) + 0.010
            V.grid("al_line", 5, 900, strip, m["line"])
        sp = [[], [], []]                                       # the avenue
        for s in (-1, 1):
            for k in range(-13, 14):
                y = 8.6 * k + (4.3 if s > 0 else 0) + rng.uniform(-0.4, 0.4)
                if abs(y) > 3.0:
                    x = s * (float(hw(y)) + 1.15)
                    sp[rng.randrange(3)].append((x, y, gz(x, y) - 0.02, rng.uniform(0.90, 1.10), rng.uniform(0, 6.28)))
        self.av = [W.scatter(f"al_lime{i}", lime(random.Random(20 + i), m), q) for i, q in enumerate(sp)]
        sp = [[], [], []]                                       # the forest behind it
        for _ in range(900):
            y = rng.uniform(-120, 120)
            x = rng.choice((-1, 1)) * (float(hw(y)) + 5.4 + rng.expovariate(1 / 17))
            if abs(x) < 72:
                sp[rng.randrange(3)].append((x, y, gz(x, y) - 0.05, rng.uniform(0.75, 1.25), rng.uniform(0, 6.28)))
        self.wood = [W.scatter(f"al_wood{i}", lime(random.Random(40 + i), m, 16, 0.20, False, 2), q) for i, q in enumerate(sp)]
        t = D.tuft(random.Random(2), m["blade"], 16, 0.20, 0.55)
        q = []
        for _ in range(5200):
            y = rng.uniform(-60, 60)
            q.append((x := rng.choice((-1, 1)) * (float(hw(y)) + 0.10 + rng.expovariate(1 / 0.9)), y, gz(x, y) - 0.02, rng.uniform(0.6, 1.5), rng.uniform(0, 6.28)))
        W.scatter("al_tuft", t, q)
        n = 5200                                                # leaves on the road, more of them at the sides
        y = r.uniform(-40, 40, n)
        s = np.sign(r.normal(size=n))
        x = s * hw(y) * np.where(r.random(n) < 0.55, 1.0 - np.abs(r.normal(0, 0.14, n)), r.random(n))
        c = np.stack([x, y, ground(x, y) + 0.012], 1)
        c = c[(np.hypot(x, y) > 2.3) & (np.abs(x) > 0.20)]
        leaves("al_fall", c, r, m["leafo"], None, (0.028, 0.058), True)
        n = 26000
        y = np.sign(r.normal(size=n)) * r.random(n) ** 1.5 * 60
        x = np.sign(r.normal(size=n)) * (hw(y) + 2.6 + r.exponential(4.5, n))
        c = np.stack([x, y, ground(x, y) + 0.03], 1)
        leaves("al_fall2", c, r, m["leafo"], None, (0.030, 0.070), False)
        for s in (-1, 1):                                       # white posts with a black band, as on every road there
            for k in range(-5, 6):
                y = 25.0 * k + 12.5
                x = s * (float(hw(y)) + 0.55)
                e = H.empty("al_post", None, (x, y, gz(x, y)))
                Q.bx("al_postb", (0, 0, 0.48), (0.11, 0.09, 1.0), m["white_"], e, 0.02)
                Q.bx("al_postk", (0, 0, 0.80), (0.113, 0.093, 0.20), m["dognose"], e, 0.012)


class Blow:
    """Leaves in the wind round the camera."""

    def __init__(self, m, n=150):
        self.n, self.r = n, np.random.default_rng(8).random((n, 6))
        r = np.random.default_rng(5)
        self.ax = r.normal(size=(2, n, 3))
        self.s = r.uniform(0.026, 0.046, (n, 1))
        z = np.zeros((n, 3))
        q, f = _oakleaf(z, z + (1, 0, 0), z + (0, 1, 0), z + (0, 0, 1), self.s, 0.25)
        self.o = E.solid("al_blow", q, f, m["leafo"], None, False)

    def set(self, t, cam, on=1.0, wind=(5.0, 0.6), box=(9.0, 12.0, 5.0), fwd=(0, 1, 0)):
        if on <= 0:
            self.o.hide_render = self.o.hide_viewport = True
            return
        self.o.hide_render = self.o.hide_viewport = False
        r, (bx_, by, bz) = self.r, box
        x = ((r[:, 0] + (wind[0] * (0.6 + 0.8 * r[:, 3]) * t) / bx_) % 1 - 0.5) * bx_
        y = ((r[:, 1] + (wind[1] * t + 0.4 * np.sin(t * 1.3 + r[:, 4] * 6)) / by) % 1 - 0.5) * by
        z = ((r[:, 2] - 0.25 * (0.5 + r[:, 5]) * t / bz * 1.6) % 1) * bz + 0.25 * np.sin(t * (2 + 3 * r[:, 4]) + r[:, 5] * 6)
        P = np.stack([cam[0] + x + fwd[0] * by * 0.55, cam[1] + y + fwd[1] * by * 0.55, np.maximum(0.05, z)], 1)
        P[r[:, 0] > on] = (0, 0, -300)
        d = np.linalg.norm(P - np.array(tuple(cam)), axis=1)
        P[d < 1.1] = (0, 0, -300)
        g, h = (t * (3 + 7 * r[:, 4]) + 6.28 * r[:, 1])[:, None], (t * (2 + 4 * r[:, 5]) + 6.28 * r[:, 3])[:, None]    # it tumbles
        u, v = self.ax
        u = u / np.linalg.norm(u, axis=1)[:, None]
        v = v - (u * v).sum(1)[:, None] * u
        v /= np.linalg.norm(v, axis=1)[:, None]
        w = np.cross(u, v)
        a = u * np.cos(g) + v * np.sin(g)
        b0 = v * np.cos(g) - u * np.sin(g)
        b = b0 * np.cos(h) + w * np.sin(h)
        q, _ = _oakleaf(P, a, b, np.cross(a, b), self.s, 0.25)
        self.o.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
        self.o.data.update()


# ---------------------------------------------------------------- the dogs
COAT = ((0.018, 0.018, 0.021), (0.046, 0.045, 0.050), (0.110, 0.105, 0.108))


def _mw(q):
    """From the bones (forward, side, up) to the mesh."""
    return V3((q[1], -q[0], q[2]))


class Hound(WF.Wolf):
    """A lean dark hunting dog with hanging ears. pose() as in wolf.py."""

    def __init__(self, sc, m, fur=42000, seed=4, hair=0.42, coat=COAT, name="hound", eye="dogeye"):
        super().__init__(sc, fur=fur, seed=seed, coat=coat, hair=hair)
        r = self.rest
        z0 = 1.002                                              # the ears fold over and hang beside the head
        q = (r[:, 2] > z0) & (r[:, 0] > 0.48) & (np.abs(r[:, 1]) > 0.008)
        h, s = r[q, 2] - z0, np.sign(r[q, 1])
        r[q, 2] = z0 + 0.012 * np.sin(np.minimum(1, h / 0.02) * np.pi / 2) - 1.45 * np.maximum(0, h - 0.012)
        r[q, 1] += s * (0.040 * np.minimum(1, h / 0.030) + 0.16 * h)
        r[q, 0] = r[q, 0] - 0.10 * h + (r[q, 0] - 0.565) * 0.35 * np.minimum(1, h / 0.05)
        k = np.clip((r[:, 0] - 0.30) / 0.10, 0, 1)              # narrow in the waist, deep in the chest
        waist = np.exp(-((r[:, 0] + 0.12) / 0.17) ** 2) * (r[:, 2] > 0.46)
        r[:, 1] *= 1 - 0.20 * waist
        r[:, 2] += 0.055 * waist * np.clip((0.74 - r[:, 2]) / 0.20, 0, 1)
        _ = k
        self.me.name, self.ob.name = name + "_fur", name + "_fur"
        for o, _, _ in self.bits[:2]:
            o.data = o.data.copy()
            o.data.materials[0] = m[eye]
        for o, _, _ in self.bits[3:]:
            bpy.data.objects.remove(o)
        self.bits = self.bits[:3]
        self.obs = [self.ob] + [b[0] for b in self.bits]
        self.hide()

    def hide(self):
        show(self.obs, False)

    def pose(self, *a, **k):
        show(self.obs, True)
        super().pose(*a, **k)
        self.X = self.root.matrix_world.copy()

    def bone(self, n):
        """(place, turn) of a bone as a matrix of the world, on the mesh axes."""
        M = self.M[n]
        R = Matrix(M[:3, :3].tolist())
        P = Matrix(((0, 1, 0), (-1, 0, 0), (0, 0, 1)))
        return self.X, lambda p: self.X @ _mw(M[:3, :3] @ np.asarray(p, float) + M[:3, 3]), P @ R @ P.inverted()


class Pack:
    """Many dogs that share twelve pictures of one gallop. set([(matrix, how far it has run), ...])."""

    def __init__(self, sc, m, n=40, fur=7000, phases=12):
        w = Hound(sc, m, fur, 9, 0.42, name="packdog")
        self.me, self.em = [], []
        for k in range(phases):
            w.pose(0, 0, 0, dist=1.9 * k / phases, gait="run", low=0.35, jaw=0.22 + 0.10 * S(2 * PI * k / phases), t=0.0)
            q = w.me.copy()
            q.name = f"al_dog{k}"
            vs, fs, mi = [], [], []
            for j, (o, _, _) in enumerate(w.bits):
                L = Matrix.LocRotScale(o.location, None, o.scale)
                b = len(vs)
                vs += [tuple(L @ v.co) for v in o.data.vertices]
                fs += [tuple(b + i for i in p.vertices) for p in o.data.polygons]
                mi += [0 if j < 2 else 1] * len(o.data.polygons)
            e = bpy.data.meshes.new(f"al_dogb{k}")
            e.from_pydata(vs, [], fs)
            e.materials.append(m["dogeye"]), e.materials.append(m["dognose"])
            e.polygons.foreach_set("material_index", mi)
            self.me.append(q), self.em.append(e)
        for o in (*w.obs, w.root):
            bpy.data.objects.remove(o)
        self.o = []
        for i in range(n):
            a, b = bpy.data.objects.new(f"packdog{i}", self.me[0]), bpy.data.objects.new(f"packeye{i}", self.em[0])
            for q in (a, b):
                sc.collection.objects.link(q)
                q.matrix_world = FAR
            self.o.append((a, b))
        self.set()

    def set(self, items=()):
        for i, (a, b) in enumerate(self.o):
            on = i < len(items)
            a.hide_render = a.hide_viewport = b.hide_render = b.hide_viewport = not on
            if on:
                M, d = items[i]
                k = int((d / 1.9 % 1.0) * len(self.me)) % len(self.me)
                a.data, b.data = self.me[k], self.em[k]
                a.matrix_world = b.matrix_world = M


class Strip:
    """A length of knitted scarf that hangs or flies. set(where it starts, way it flies, across, t)."""

    def __init__(self, name, m, L=0.42, w=0.085, n=22, k=6):
        self.L, self.w, self.n, self.k = L, w, n, k
        i = np.arange(n * k).reshape(n, k)
        self.o = E.solid(name, np.zeros((n * k, 3)), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m)
        self.o.modifiers.new("t", "SOLIDIFY").thickness = 0.011
        self.fr = E.solid(name + "_f", np.zeros((14 * 4, 3)), [(4 * q, 4 * q + 1, 4 * q + 2, 4 * q + 3) for q in range(14)], m)

    def hide(self):
        show([self.o, self.fr], False)

    def set(self, P, fly, side, t, k=1.0, wind=0.5, s=1.0, seed=0.0, clear=None):
        """fly: a direction (world); wind 0 hangs straight down, 1 streams along fly."""
        show([self.o, self.fr], True)
        P, fly, side = V3(P), V3(fly).normalized(), V3(side).normalized()
        d0 = (V3((0, 0, -1)) * (1 - wind) + fly * wind).normalized()
        p, d, rows, D_ = P.copy(), (d0 * 0.6 + V3((0, 0, -0.4))).normalized(), [], []
        n = d0.cross(side).normalized()
        st = self.L * s / (self.n - 1)
        for j in range(self.n):
            u = j / (self.n - 1)
            f = (0.55 * wind + 0.06) * u * S(t * (5.0 + 5 * wind) - 6.0 * u + seed) + 0.25 * wind * u * S(t * 8.3 - 11 * u + 2 * seed)
            d = (d * 0.55 + (d0 + n * f * 1.5).normalized() * 0.45).normalized()
            p = p + d * st
            if clear:
                p = clear(p)
            sd = (side - d * side.dot(d)).normalized()
            tw = 0.5 * wind * u * S(t * 6.1 - 5 * u + 1 + seed)
            nn = d.cross(sd)
            sd = sd * C(tw) + nn * S(tw)
            w = self.w * s * (0.34 + 0.22 * min(1, u * 3))
            rows += [p + sd * w * (2 * q / (self.k - 1) - 1) + nn * 0.004 * S(q * 2.2 + u * 9) for q in range(self.k)]
            D_.append((p.copy(), d.copy(), sd.copy(), w))
        self.o.data.vertices.foreach_set("co", np.array(rows, np.float32).ravel())
        self.o.data.update()
        p, d, sd, w = D_[-1]
        v = []
        for q in range(14):                                     # the fringe
            c = p + sd * w * (2 * (q + 0.5) / 14 - 1)
            e = c + (d + sd * 0.12 * S(q * 2.7) + V3((0, 0, -0.10))).normalized() * 0.036 * s
            v += [c - sd * 0.0035 * s, c + sd * 0.0035 * s, e + sd * 0.0025 * s, e - sd * 0.0025 * s]
        self.fr.data.vertices.foreach_set("co", np.array(v, np.float32).ravel())
        self.fr.data.update()
        return p


class Scarf:
    """The red scarf round somebody's neck: a turn and a half and two ends."""

    def __init__(self, name, m, L=(0.46, 0.36), w=0.105):
        self.n, self.k = 48, 14
        i = np.arange(self.n * self.k).reshape(self.k, self.n)
        self.o = E.solid(name + "_r", np.zeros((self.n * self.k, 3)), np.stack([i, np.roll(i, -1, 1), np.roll(np.roll(i, -1, 1), -1, 0), np.roll(i, -1, 0)], -1).reshape(-1, 4), m["knitr"])
        self.e = [Strip(f"{name}_e{q}", m["knitr"], l_, w) for q, l_ in enumerate(L)]
        self.hide()

    def hide(self):
        show([self.o], False)
        for q in self.e:
            q.hide()

    def ring(self, c, ax, x, rad, t=0.0, h=0.050, fat=0.022, s=1.0, sag=0.0):
        """c: middle, ax: along the neck, x: one side; rad(angle) -> how far out the inside of the scarf is. The knot is at angle 0."""
        show([self.o], True)
        c, ax = V3(c), V3(ax).normalized()
        x = (V3(x) - ax * V3(x).dot(ax)).normalized()
        y = ax.cross(x)
        v = []
        for j in range(self.k):                                 # a fat roll with a crease, as a scarf wound twice
            b = 2 * PI * j / self.k
            for i in range(self.n):
                a = 2 * PI * i / self.n
                r = rad(a) + fat * s * (0.85 + C(b) * 0.95) + 0.004 * s * S(5 * a + 3 * C(b))
                z = h * s * S(b) * (1 - 0.18 * abs(C(3 * a))) - 0.010 * s * C(2 * b) * S(2 * a) - sag * C(a)
                v.append(c + (x * C(a) + y * S(a)) * r + ax * z)
        self.o.data.vertices.foreach_set("co", np.array(v, np.float32).ravel())
        self.o.data.update()
        self.knot = c + x * (rad(0) + fat * s * 1.5) - ax * h * s * 0.3
        self.x, self.y = x, y

    def on_dog(self, w, t, fly=(0, 1, 0.1), wind=0.7, s=1.0):
        """w: a posed Hound."""
        _, at, _ = w.bone("neck")
        a, b = np.array(WF.H["neck"]), np.array(WF.T["neck"])
        c0, c1 = at(a + (b - a) * 0.38), at(a + (b - a) * 0.62)
        ax = (c1 - c0).normalized()
        side = (at(a + (0, 0.1, 0)) - at(a)).normalized()
        low = side.cross(ax).normalized()
        low = low if low.z < 0 else -low
        k = (at(a + (0, 0.1, 0)) - at(a)).length / 0.1
        c = (c0 + c1) / 2
        x = (low * 0.80 + side * 0.60).normalized()
        self.ring(c, ax, x, lambda q: k * (0.074 + 0.012 * C(2 * (q - 0.64))), t, 0.046, 0.019, k * s)
        for i, e in enumerate(self.e):
            e.set(self.knot + self.y * (0.030 * (1 - 2 * i)) * k - x * 0.022 * k, fly, (side * (1 - 1.7 * i) + ax * 0.55) if wind < 0.4 else (side * 0.45 + V3((0, 0, 1))), t, 1, wind, k * s, i * 1.9)


# ---------------------------------------------------------------- the chain
class Chain:
    """Big iron links on a line of points. set(points) hangs as many links as fit; the rest are put away."""
    PITCH = 0.118

    def __init__(self, m, n=230):
        a, b, w = 0.044, 0.034, 0.0125                          # half the straight piece, half the width, the wire
        ring = [(b * C(q), a + b * S(q)) for q in [PI * i / 10 for i in range(11)]] + [(-b * C(q), -a - b * S(q)) for q in [PI * i / 10 for i in range(11)]]
        rows = []
        N = len(ring)
        for i in range(N):
            p, q0, q1 = V3((ring[i][0], 0, ring[i][1])), ring[i - 1], ring[(i + 1) % N]
            d = V3((q1[0] - q0[0], 0, q1[1] - q0[1])).normalized()
            nn = d.cross(V3((0, 1, 0)))
            rows.append([tuple(p + nn * C(t) * w + V3((0, 1, 0)) * S(t) * w) for t in [2 * PI * k / 10 for k in range(10)]])
        v = [p for r in rows for p in r]
        f = [(i * 10 + k, i * 10 + (k + 1) % 10, ((i + 1) % N) * 10 + (k + 1) % 10, ((i + 1) % N) * 10 + k) for i in range(N) for k in range(10)]
        o = E.solid("al_link", v, f, m["iron_"])
        self.o = [o]
        for _ in range(n - 1):
            q = bpy.data.objects.new("al_link", o.data)
            bpy.context.scene.collection.objects.link(q)
            self.o.append(q)
        self.set()

    def set(self, P=None, shift=0.0, s=1.0, roll=0.0):
        """shift: how far the chain has run along the line."""
        if P is None:
            show(self.o, False)
            return
        P = np.array([tuple(p) for p in P], float)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        pt = self.PITCH * s
        n = min(len(self.o), int((d[-1] - (shift % pt)) / pt))
        u = (shift % pt) + pt * (np.arange(n + 1))
        q = np.stack([np.interp(u, d, P[:, k]) for k in range(3)], 1)
        k0 = int(shift // pt)
        x = V3((1, 0, 0))
        for i, o in enumerate(self.o):
            on = i < n
            o.hide_render = o.hide_viewport = not on
            if not on:
                continue
            a, b = V3(q[i]), V3(q[i + 1])
            t = (b - a).normalized()
            x = x - t * x.dot(t)
            x = x.normalized() if x.length > 1e-3 else V3((0, 1, 0))
            y = t.cross(x)
            g = roll + (PI / 4 if (i - k0) % 2 else -PI / 4)
            X = x * C(g) + y * S(g)
            o.matrix_world = tr((a + b) / 2) @ Matrix((X, t.cross(X), t)).transposed().to_4x4() @ Matrix.Scale(s, 4)


def wound(turns, z0=1.02, a0=-PI / 2 - 0.55, rise=0.155, off=0.030, n=40):
    """The way of a chain round the oak, from the angle a0 on, counted in turns."""
    out = []
    for i in range(int(n * turns) + 1):
        u = i / n
        a = a0 + 2 * PI * u
        out.append(on_oak(a % (2 * PI), z0 + rise * u, off))
    return out


# ---------------------------------------------------------------- the rider
class OneEye(Z.Face):
    """An old face under a hat. His left eye is shut for good; the other one is as pale as ice."""

    def __init__(self, m, skin, size=1.14):
        super().__init__("gramps", m, skin, (0.50, 0.74, 1.0), (0.62, 0.74, 0.86), size, 0.55)
        g, me, hr = self.g, self.me, m["greyh"]
        self.eyes[1].scale = (0.5, 0.5, 0.5)
        for o in self.eyes[1].children:
            bpy.data.objects.remove(o)
        # beard, moustache, brows, long hair
        Z.strands("wo_beard", me, lambda x, y, z: sm((-0.050 - z + 0.35 * np.maximum(0, y + 0.02)) / 0.012) * sm((z + 0.128) / 0.02) * (y < 0.035) * (np.hypot(x / 0.024, (z + 0.066) / 0.008) > 1.0), 15000, lambda x, y, z: 0.200 - 1.1 * np.abs(x) + 0.3 * np.maximum(0, -0.07 - z),
                  lambda x, y, z: (-x * 1.5 + 0.12, -0.34 + 0 * x, -1 + 0 * x), 0.0009, hr, g, 5, 9, 0.18, 0.012)
        Z.strands("wo_tash", me, lambda x, y, z: np.exp(-((z + 0.044 + 0.12 * np.abs(x)) / 0.0050) ** 2) * (np.abs(x) < 0.036) * (y < -0.066), 4200, lambda x, y, z: 0.052 + 0.6 * np.abs(x), lambda x, y, z: (np.sign(x) * 0.9, -0.40 + 0 * x, -0.85 + 0 * x), 0.0008, hr, g, 6, 7, 0.35, 0.008)
        Z.strands("wo_brow", me, lambda x, y, z: np.exp(-((z - 0.0335 - 0.05 * np.abs(x)) / 0.0055) ** 2) * (np.abs(x) > 0.010) * (np.abs(x) < 0.056) * (y < -0.048), 2600, lambda x, y, z: 0.026 + 0 * x, lambda x, y, z: (np.sign(x), -0.85 + 0 * x, -0.12 + 0 * x), 0.0007, hr, g, 7, 6, 0.3, 0.006)
        Z.strands("wo_hair", me, lambda x, y, z: sm((y + 0.030 + 0.2 * z) / 0.02) * sm((z + 0.075) / 0.02) * sm((0.020 - z) / 0.02) * (np.hypot((np.abs(x) - 0.083) / 0.018, np.hypot(y - 0.016, z + 0.004) / 0.040) > 1.0), 12000, lambda x, y, z: 0.260 + 0 * x,
                  lambda x, y, z: (x * 2.2, 0.45 + 0 * x, -1 + 0 * x), 0.0009, hr, g, 8, 9, 0.12, 0.014)
        r = H.empty("wo_hat", g)                                # a wide hat, pulled down over the blind side
        r.matrix_local = tr((0.004, 0.012, 0.078)) @ rot(-0.05, 4, "X") @ rot(0.12, 4, "Y")
        rows = []
        for rad, z in ((0.004, 0.128), (0.045, 0.130), (0.074, 0.120), (0.088, 0.092), (0.094, 0.050), (0.100, 0.012), (0.107, 0.002), (0.150, -0.002), (0.205, -0.004), (0.246, -0.012), (0.250, -0.016), (0.246, -0.018), (0.180, -0.012), (0.110, -0.006)):
            row = []
            for t in [2 * PI * i / 72 for i in range(72)]:
                b = max(0, rad - 0.10) / 0.15
                dz = b * (-0.030 * max(0, -S(t)) - 0.022 * max(0, C(t)) + 0.030 * max(0, -C(t)) ** 2 + 0.010 * S(3 * t + 1) + 0.007 * S(7 * t))
                dent = 0.030 * max(0, 1 - rad / 0.06) + 0.012 * max(0, -S(t)) ** 3 * (0.05 < rad < 0.09)
                row.append((C(t) * rad, S(t) * rad * 1.14, z + dz - dent))
            rows.append(row)
        D.loft("wo_hat_s", rows, m["felt_"], r, cap=False)
        D.loft("wo_hat_b", [[(C(t) * q, S(t) * q * 1.14, z) for t in [2 * PI * i / 64 for i in range(64)]] for q, z in ((0.1010, 0.010), (0.1025, 0.014), (0.0990, 0.036), (0.0965, 0.038))], m["strap_"], r, cap=False)

    def face(self, jaw=0.0, smile=0.0, lids=0.0, look=(0.0, 0.0)):
        l_ = self.q["l"]
        if not hasattr(self, "l0"):
            self.l0 = l_.astype(float).copy()
        P = self.v
        self.q = dict(self.q) if not isinstance(self.q, dict) else self.q
        k = max(lids, 1e-3)
        self.q["l"] = self.l0 * np.where(P[:, 0] > 0.004, 1.0 / k, 1.0)
        super().face(jaw, smile, k, look)


class Wode(Z.Dullahan):
    """He who hunts: a grey horse, a wide hat, a long cloak and one eye. ride(...) puts both of them somewhere, then pose(...)."""

    def __init__(self, sc, m):
        z = self.z = Z.mats()
        z["coat"] = BI.air(D.mat("wo_coat", (0.058, 0.055, 0.050), 0.95, (0.044, 0.041, 0.038), 260, 0.25), 0.004)
        z["cloak"] = BI.air(D.mat("wo_cloak", (0.036, 0.042, 0.055), 0.95, (0.027, 0.032, 0.042), 240, 0.25), 0.004)
        z["strap_"], z["greyh"], z["felt_"] = z["strap"], m["greyh"], m["felt_"]
        self.wm = m
        self.horse = Z.Steed(sc, z)
        for nm, a, b in (("horse_coat", (0.400, 0.415, 0.440), (0.200, 0.210, 0.235)), ("horse_hair", (0.620, 0.640, 0.680), (0.420, 0.440, 0.480))):
            q = D.mat("wo_" + nm, a, 0.70, b, 7 if "coat" in nm else 20, 0.12)
            for i, x in enumerate(self.horse.me.materials):
                if x and x.name.startswith(nm):
                    self.horse.me.materials[i] = q
        super().__init__(z)
        D.loft("wo_neck", [[(C(t) * a, 0.010 + S(t) * a, h) for t in [2 * PI * i / 32 for i in range(32)]] for a, h in ((0.062, 1.99), (0.060, 2.06), (0.058, 2.16))], z["gramp"], self.root)
        self.hd = OneEye(z, z["gramp"])
        self.horn = self._horn(m)
        self.purse = self._purse(m)
        self.obs = Z.fam(self.horse.root) + Z.fam(self.horse.tack) + fam(self.root) + fam(self.hd.root) + [s.o for s in self.sl + self.reins] + [o for h in self.hands for o in (h.ob, h.nob)]
        self.obs = [o for o in self.obs if o.type != "EMPTY"]
        self.hide()

    def _dress(self):
        """No head in his fist: whoever wrote this body meant it for somebody else."""
        for o in fam(self.head.root):
            bpy.data.objects.remove(o)

        class Stub:
            size, root = 1.0, H.empty("wo_stub")

            def face(self, *a, **k):
                pass
        self.head = Stub()

    def _horn(self, m):
        r = H.empty("wo_horn")
        P = [V3((0, 0, 0)), V3((0.0, -0.10, -0.012)), V3((-0.03, -0.22, -0.010)), V3((-0.09, -0.35, 0.050)), V3((-0.17, -0.44, 0.170)), V3((-0.22, -0.455, 0.290))]
        f = D.bez(P, 30)
        rows = []
        for j, p in enumerate(f):
            u = j / 30
            d = (f[min(30, j + 1)] - f[max(0, j - 1)]).normalized()
            y = d.cross(V3((1, 0, 0))).normalized()
            q = 0.008 + 0.054 * u ** 1.35
            rows.append([tuple(p + (V3((1, 0, 0)) * C(t) + y * S(t)) * q) for t in [2 * PI * i / 28 for i in range(28)]])
        rows += [[tuple(V3(rows[-1 - i][k]).lerp(f[30 - i], 0.10)) for k in range(28)] for i in range(12)]
        D.loft("wo_horn_s", rows, m["horng"], r, cap=False)
        for j in (2, 28):
            q = 0.008 + 0.054 * (j / 30) ** 1.35 + 0.002
            o = B.torus("wo_horn_r", q, 0.0032, 0.0, m["steel_"], r)
            d = (f[j + 1] - f[j - 1]).normalized()
            o.matrix_local = tr(f[j]) @ V3((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
        return r

    def _purse(self, m):
        r = H.empty("wo_purse")
        rows = []
        for u, q, z in ((0, 0.004, -0.150), (0.1, 0.050, -0.146), (0.3, 0.078, -0.110), (0.5, 0.080, -0.075), (0.7, 0.062, -0.035), (0.85, 0.050, -0.012), (0.95, 0.060, 0.012), (1, 0.070, 0.026)):
            rows.append([(C(t) * q * (1 + 0.09 * u * S(9 * t)), S(t) * q * (1 + 0.09 * u * S(9 * t + 1)), z + 0.004 * S(5 * t)) for t in [2 * PI * i / 54 for i in range(54)]])
        D.loft("wo_purse_s", rows, m["purse"], r, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
        rng = random.Random(3)
        for k in range(26):
            a, q = rng.uniform(0, 6.28), 0.050 * rng.random() ** 0.5
            o = D.loft("wo_coin", [[(C(t) * w, S(t) * w, z) for t in [2 * PI * i / 22 for i in range(22)]] for z, w in ((-0.0012, 0.0125), (-0.0010, 0.0135), (0.0010, 0.0135), (0.0012, 0.0125))], m["goldc"], r)
            o.matrix_local = tr((C(a) * q, S(a) * q, 0.004 + 0.012 * rng.random())) @ rot(rng.uniform(-0.6, 0.6), 4, "X") @ rot(rng.uniform(-0.6, 0.6), 4, "Y")
        return r

    def hide(self):
        show(self.obs, False)
        for q in (self.horn, self.purse):
            show(fam(q), False)
        self.halo((0, 0, -300), (0, 0, 0), 0.1, 0.0)

    def ride(self, **k):
        show(self.obs, True)
        self.horse.ride(**k)

    def sit(self, cam, t=0.0, look=(0, 0), nod=0.0, tilt=0.0, jaw=0.0, lids=0.0, thing=None, **k):
        """look: (yaw, pitch) of the head in degrees, + his left, + down. thing: "horn", "purse" or None."""
        super().pose(self.horse, cam, t, glow=0.0, haze=0.0, **k)
        self.lamp.data.energy = 0.0
        M = self.root.matrix_world
        g = math.radians
        self.HM = M @ tr((0, -0.004, 2.120)) @ rot(g(look[0]), 4, "Z") @ rot(g(look[1]), 4, "X") @ rot(tilt, 4, "Y") @ tr((0, -0.004, 0.105))
        self.hd.root.matrix_world = self.HM
        self.hd.face(jaw, 0.0, lids, (0, 0))
        self.eye = self.HM @ V3((-0.034, -0.10, 0.008))
        for nm, q in (("horn", self.horn), ("purse", self.purse)):
            show(fam(q), nm == thing)
        if thing == "horn":                                     # from his lips, through his fist
            a = self.HM @ V3((0, -0.100, -0.072))
            d = (self.G - a).normalized()
            x = V3((0, 0, 1)).cross(d).normalized()
            y = -d
            self.horn.matrix_world = tr(a) @ Matrix((x, y, x.cross(y))).transposed().to_4x4()
        elif thing == "purse":
            self.purse.matrix_world = tr(self.G + V3((0, 0, -0.035)))


# ---------------------------------------------------------------- my brother and me
class Boy(ME.Sam):
    """My little brother, eleven, in his school sweatshirt and my scarf."""

    def __init__(self, m):
        super().__init__(m, "bro", 0.83)
        self.sc = Scarf("bro_sc", m, (0.50, 0.40), 0.095)

    def hide(self):
        super().hide()
        if hasattr(self, "sc"):
            self.sc.hide()

    def up(self, x, y, turn=0.0, t=0.0, fly=(1, 0.2, 0), wind=0.35, **k):
        M = self.stand(x, y, turn, **k)
        g = self.g
        c = M @ V3((0, 0.006, g.zs + 0.052))
        ax = (M.to_3x3() @ V3((0, 0.10, 1))).normalized()
        x_ = M.to_3x3().normalized() @ V3((-0.40, -0.92, 0))
        s = self.k
        self.sc.ring(c, ax, x_, lambda q: s * (0.070 + 0.010 * C(2 * q)), t, 0.040, 0.020, s, 0.012)
        I = M.inverted()

        def clear(p):                                           # the ends lie on his chest, not in it
            q = I @ p
            u = min(1.0, max(0.0, (g.zs + 0.02 - q.z) / 0.16))
            a_, b_ = 0.100 + 0.120 * u, 0.100 + 0.088 * u
            r = math.hypot(q.x / a_, q.y / b_)
            return M @ V3((q.x / r, q.y / r, q.z)) if 1e-4 < r < 1.0 else p
        for i, e in enumerate(self.sc.e):
            e.set(self.sc.knot + self.sc.y * 0.030 * (1 - 2 * i) * s - self.sc.x * 0.026 * s, fly, self.sc.y, t, 1, wind, s, i * 1.7, clear)
        return M


def myhand(name, m, s):
    return X.myhand(name, dict(m, sky=m["mskin"], nail=m["mnail"], linen=m["parka"]), s)


def me(m):
    """My own body from the neck down."""
    g = TI.Logger(dict(m, skinm=m["mskin"], al_p=m["parka"]), "al_me", 1.08, "al_p", "q_jean", "cap", "al_p", "brown", 0.0, 3, 200)
    for o in [q for q in fam(g.root) if q.name.startswith(("l_collar", "l_button"))] + list(g.head.children_recursive):
        if o.type != "EMPTY":
            bpy.data.objects.remove(o)
    return g


class Paws:
    """Two forelegs of a dog, each with its paw at the origin and its elbow above it. For looking down at what my hands have become."""

    def __init__(self, sc, m):
        w = Hound(sc, m, 210000, 4, 0.55, ((0.014, 0.014, 0.017), (0.034, 0.033, 0.037), (0.075, 0.072, 0.076)), name="mydog")
        w.pose(0, 0, 0, gait="stand")
        me_ = w.me
        P = np.empty(len(me_.vertices) * 3, np.float32)
        me_.vertices.foreach_get("co", P)
        P = P.reshape(-1, 3)
        self.o = []
        for k, L in enumerate(("FL", "FR")):
            j = [i for i, n in enumerate(WF.NAMES) if n.startswith(L)]
            hit = (np.asarray(w.w)[:, j].sum(1) > 0.25) & (P[:, 2] < 0.47) & (np.abs(P[:, 0] - (0.105 if k == 0 else -0.105)) < 0.085)
            f = [tuple(p.vertices) for p in me_.polygons if all(hit[v] for v in p.vertices)]
            mi = [p.material_index for p in me_.polygons if all(hit[v] for v in p.vertices)]
            use = sorted({v for q in f for v in q})
            new = {v: i for i, v in enumerate(use)}
            foot = P[use][P[use][:, 2] < 0.05].mean(0)
            q = bpy.data.meshes.new(f"al_paw{k}")
            A_ = [(P[v, 0] - foot[0], P[v, 1] - foot[1], P[v, 2]) for v in use]    # stretched back to under my chin, as arms on the ground are
            q.from_pydata([(float(1.55 * x + 0.10 * (1 - 2 * k) * -z), float(1.45 * y + 2.2 * max(0.0, z - 0.05)), float(z)) for x, y, z in A_], [], [tuple(new[v] for v in p) for p in f])
            for t in me_.materials:
                q.materials.append(t)
            q.polygons.foreach_set("material_index", mi)
            for t in me_.attributes:                            # the colour of every hair
                if t.domain == "POINT" and t.data_type in ("FLOAT", "FLOAT_COLOR", "BYTE_COLOR") and t.name not in ("position",):
                    n = q.attributes.new(t.name, t.data_type, "POINT")
                    for i, v in enumerate(use):
                        if t.data_type == "FLOAT":
                            n.data[i].value = t.data[v].value
                        else:
                            n.data[i].color = t.data[v].color
            o = bpy.data.objects.new(f"mypaw{k}", q)
            sc.collection.objects.link(o)
            self.o.append([o])
            front = min(p[1] for p in A_ if p[2] < 0.05) * 1.45 - 0.020
            for x, y, r in ((-0.043, 0.014, 0.0185), (-0.015, -0.004, 0.0205), (0.015, -0.004, 0.0205), (0.043, 0.014, 0.0185)):    # four toes, four claws
                t = D.loft("al_toe", [[(x + C(a_) * r * S(b), front + y + 0.012 - 0.034 * C(b), max(0.002, 0.024 + S(a_) * r * 1.15 * S(b))) for a_ in [2 * PI * i / 20 for i in range(20)]] for b in [PI * (0.04 + 0.92 * j / 12) for j in range(13)]], m["dogtoe"], None)
                q_ = D.loft("al_claw", [[(x * 1.03 + C(a_) * w_, front + y - 0.016 - ln, z_ + S(a_) * w_) for a_ in [2 * PI * i / 12 for i in range(12)]] for ln, z_, w_ in ((0.0, 0.026, 0.0072), (0.014, 0.023, 0.0060), (0.029, 0.013, 0.0036), (0.037, 0.004, 0.0008))], m["dognose"], None)
                self.o[-1] += [t, q_]
        for o in (*w.obs, w.root):
            bpy.data.objects.remove(o)
        self.set()

    def set(self, *Ms):
        for i, q in enumerate(self.o):
            on = i < len(Ms)
            show(q, on)
            if on:
                for o in q:
                    o.matrix_world = Ms[i]


class Torch:
    """A pocket torch: the light, and the thing itself when it lies on the road."""

    def __init__(self, sc, m):
        li = bpy.data.lights.new("al_torch", "SPOT")
        li.color, li.spot_blend, li.shadow_soft_size = (1.0, 0.92, 0.78), 0.75, 0.025
        self.li, self.l = li, bpy.data.objects.new("al_torch", li)
        self.l.visible_glossy = False
        sc.collection.objects.link(self.l)
        r = self.r = H.empty("al_torchbody")
        ME.lathe("al_tb", [(0.0, -0.150), (0.013, -0.150), (0.0145, -0.146), (0.0145, -0.030), (0.021, -0.008), (0.0225, 0.0), (0.0225, 0.010), (0.019, 0.010), (0.017, 0.002), (0.0, 0.002)], m["iron_"], r, n=36)
        lit, self.k = V.emit("al_tlit", (1.0, 0.93, 0.80), 6.0)
        self.d = K.disc("al_tdisc", 0.0165, lit, r, 0.0035, 0.0045, 24)

    def set(self, p=None, q=None, e=60.0, ang=46.0, body=False, soft=0.025):
        """p, q: from where to where."""
        show(fam(self.r), body and p is not None)
        self.li.energy = e if p is not None else 0.0
        if p is None:
            return
        self.li.spot_size, self.li.shadow_soft_size = math.radians(ang), soft
        d = (V3(q) - V3(p)).normalized()
        R = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        self.r.matrix_world = tr(p) @ R
        self.l.matrix_world = tr(V3(p) + d * 0.02) @ d.to_track_quat("-Z", "Y").to_matrix().to_4x4()


def poster(m):
    """MISSING. It has hung on the oak since last winter; one corner is loose."""
    mt = BL.paper("al_poster", "jonas_poster")
    w, h, z0, n = 0.44, 0.622, 1.84, 24
    r = 0.004 + max(math.hypot(*on_oak(-PI / 2 + (u - 0.5) * w / 0.80, z0 + (v - 0.5) * h, 0.012)[:2]) for u in np.linspace(0, 1, 9) for v in np.linspace(0, 1, 9))

    def at(u, v, off=0.0):                                      # v 0: the lower edge
        a = -PI / 2 + (u - 0.5) * w / r
        q = r + off + 0.060 * max(0.0, (u + 1 - v - 1.55) / 0.45) ** 1.6 + 0.004 * S(u * 9 + v * 5)
        return V3((C(a) * q, S(a) * q, z0 + (v - 0.5) * h))
    P = [[at(i / n, j / n) for i in range(n + 1)] for j in range(n + 1)]
    o = BL.sheet("al_poster", P, [[(i / n, j / n) for i in range(n + 1)] for j in range(n + 1)], mt, None)
    pin = [K.disc("al_pin", 0.008, m["steel_"], None, 0, 0.004, 14) for _ in range(3)]
    for b, (u, v) in zip(pin, ((0.05, 0.96), (0.95, 0.96), (0.05, 0.04))):
        b.matrix_world = tr(at(u, v, 0.003)) @ rot(PI / 2, 4, "X")
    return [o, *pin]

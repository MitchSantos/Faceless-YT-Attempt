"""A village in Bengal on a warm night: a pond with brick steps, coconut palms and banana plants in jade mist, a mud house with a curved
thatched roof, one room with two beds under mosquito nets, the Nishi in a marigold sari with its feet on backwards, a mother, a
grandmother's old hand, and hands that count. Everything is modelled here; the thing outside has no face."""
import math
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import detail as D
import hag as H
import hunan as HU
import village as V
import wheat as W

MIST = (0.070, 0.128, 0.108)
WATER = -0.55                             # the pond, below the yard
FAR = Matrix.Translation((0, -450, 0))
C, S = math.cos, math.sin


def ss(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def mats():
    m = dict(
        mud=D.mat("b_mud", (0.300, 0.205, 0.130), 0.97, (0.225, 0.150, 0.092), 2.4, 0.45, (0.0, 0.55, (0.120, 0.078, 0.048))),
        floor=D.mat("b_floor", (0.165, 0.112, 0.072), 0.85, (0.120, 0.080, 0.050), 1.8, 0.30),
        earth=D.mat("b_earth", (0.105, 0.078, 0.048), 0.92, (0.060, 0.050, 0.030), 1.3, 0.55),
        thatch=D.mat("b_thatch", (0.215, 0.165, 0.088), 1.0, (0.105, 0.080, 0.044), 26, 1.0),
        straw=D.mat("b_straw", (0.270, 0.205, 0.105), 1.0, (0.150, 0.112, 0.058), 9, 0.4),
        bam=D.mat("b_bam", (0.250, 0.190, 0.095), 0.55, (0.170, 0.120, 0.058), 7, 0.25),
        wood=D.mat("b_wood", (0.120, 0.070, 0.040), 0.65, (0.062, 0.036, 0.022), 7, 0.6),
        plank=D.mat("b_plank", (0.165, 0.098, 0.055), 0.75, (0.085, 0.050, 0.030), 9, 0.7),
        brick=D.mat("b_brick", (0.260, 0.100, 0.066), 0.92, (0.130, 0.068, 0.048), 5, 0.7),
        iron=D.mat("b_iron", (0.045, 0.043, 0.042), 0.5, (0.095, 0.055, 0.035), 16, 0.3),
        brass=D.mat("b_brass", (0.420, 0.270, 0.080), 0.32, (0.300, 0.180, 0.050), 12, 0.1),
        clay=D.mat("b_clay", (0.330, 0.140, 0.076), 0.85, (0.230, 0.095, 0.052), 8, 0.2),
        sheet=D.mat("b_sheet", (0.560, 0.540, 0.480), 0.96, (0.450, 0.430, 0.380), 26, 0.3),
        jute=D.mat("b_jute", (0.250, 0.180, 0.095), 1.0, (0.160, 0.110, 0.058), 40, 0.6),
        white=D.mat("b_white", (0.560, 0.545, 0.490), 0.95, (0.460, 0.440, 0.390), 12, 0.1),
        shell=D.mat("b_shell", (0.700, 0.670, 0.600), 0.35, (0.600, 0.560, 0.480), 30, 0.1),
        coral=D.mat("b_coral", (0.420, 0.030, 0.024), 0.30, (0.330, 0.020, 0.018), 30, 0.05),
        gold=D.mat("b_gold", (0.620, 0.380, 0.090), 0.28, (0.500, 0.290, 0.060), 20, 0.05),
        zari=D.mat("b_zari", (0.500, 0.300, 0.060), 0.75, (0.380, 0.220, 0.040), 60, 0.2),
        sari=D.mat("b_sari", (0.640, 0.260, 0.026), 0.92, (0.500, 0.185, 0.018), 30, 0.25),
        wet=D.mat("b_wet", (0.560, 0.235, 0.032), 0.70, (0.430, 0.165, 0.022), 24, 0.25, (0.02, 0.62, (0.085, 0.050, 0.020))),
        red=D.mat("b_red", (0.300, 0.018, 0.022), 0.85, (0.220, 0.012, 0.016), 30, 0.2),
        hair=D.mat("b_hair", (0.012, 0.010, 0.010), 0.42, (0.022, 0.018, 0.016), 80, 0.7),
        skin=D.mat("b_skin", (0.330, 0.178, 0.108), 0.52, (0.270, 0.140, 0.083), 34, 0.10),
        boy=D.mat("b_boy", (0.350, 0.192, 0.118), 0.52, (0.300, 0.158, 0.095), 34, 0.08),
        old=D.mat("b_old", (0.290, 0.160, 0.100), 0.62, (0.235, 0.125, 0.077), 46, 0.22),
        dead=D.mat("b_dead", (0.250, 0.265, 0.205), 0.42, (0.165, 0.180, 0.140), 30, 0.25),
        nail=D.mat("b_nail", (0.440, 0.260, 0.190), 0.30, (0.400, 0.230, 0.165), 30),
        nailx=D.mat("b_nailx", (0.060, 0.055, 0.042), 0.35, (0.035, 0.032, 0.026), 30),
        dark=D.mat("b_dark", (0.004, 0.004, 0.004), 1.0),
        frog=D.mat("b_frog", (0.105, 0.135, 0.038), 0.25, (0.055, 0.075, 0.022), 40, 0.4),
        frogb=D.mat("b_frogb", (0.420, 0.400, 0.240), 0.35, (0.350, 0.330, 0.190), 30, 0.2))
    for k in ("brass", "gold"):
        m[k].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.85
    for k in ("frog", "frogb", "dead"):
        m[k].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.55
    return m


# ---------------------------------------------------------------- hands that count
class Hand:
    """Wrist at the origin, fingers up +Z, palm toward -Y, thumb on side s (+X when s = 1). set(curl, thumb): 0 straight, 1 folded."""
    F = ((0.0285, 0.086, 0.070, 0.0083, 0.10), (0.0095, 0.092, 0.078, 0.0086, 0.02), (-0.0095, 0.088, 0.071, 0.0082, -0.05), (-0.0268, 0.077, 0.056, 0.0072, -0.14))
    NS, NA = 24, 14
    ALL = []

    def __init__(self, name, skin, nail, s=1, size=1.0, long=1.0, thin=1.0, knob=0.05, arm=0.0, vox=0.0026):
        self.curl0 = None
        Hand.ALL.append(self)
        self.s, self.size, self.long, self.thin, self.knob, self.arm = s, size, long, thin, knob, arm
        self.root = H.empty(name)
        v, f, nv, nf = self._mesh([0] * 4, 0.0)
        self.me = bpy.data.meshes.new(name + "_m")
        self.me.from_pydata(v.tolist(), [], f)
        self.me.materials.append(skin)
        self.ob = bpy.data.objects.new(name + "_skin", self.me)
        self.nme = bpy.data.meshes.new(name + "_n")
        self.nme.from_pydata(nv.tolist(), [], nf)
        self.nme.materials.append(nail)
        self.nme.polygons.foreach_set("use_smooth", np.ones(len(nf), bool))
        self.nob = bpy.data.objects.new(name + "_nail", self.nme)
        for o in (self.ob, self.nob):
            o.parent = self.root
            bpy.context.scene.collection.objects.link(o)
        r = self.ob.modifiers.new("r", "REMESH")                # one skin over palm and fingers, no seams
        r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", vox * size, True
        q = self.ob.modifiers.new("s", "SMOOTH")
        q.factor, q.iterations = 0.5, 4
        self.last = None

    def _tube(self, P, X, Nn, R, flat=0.92):
        a = 2 * np.pi * np.arange(self.NA) / self.NA
        return (P[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * X[:, None] + flat * np.sin(a)[None, :, None] * Nn[:, None])).reshape(-1, 3)

    def _faces(self, base, rows):
        n, f = self.NA, []
        for j in range(rows - 1):
            for i in range(n):
                f.append((base + j * n + i, base + j * n + (i + 1) % n, base + (j + 1) * n + (i + 1) % n, base + (j + 1) * n + i))
        f += [tuple(base + i for i in range(n))[::-1], tuple(base + (rows - 1) * n + i for i in range(n))]
        return f

    def _mesh(self, curl, thumb):
        vs, fs, nv, nf, base = [], [], [], [], 0
        s, th = self.s, self.thin

        def add(P, X, Nn, R, flat=0.92):
            nonlocal base
            vs.append(self._tube(P, X, Nn, R, flat)), fs.extend(self._faces(base, len(P)))
            base += len(P) * self.NA

        def nail(c, d, x, back, r):
            b = len(nv) and sum(len(q) for q in nv)
            u, w = np.meshgrid(np.linspace(-1, 1, 6), np.linspace(-1, 1, 6))
            u, w = u.ravel(), w.ravel()
            k = np.sqrt(np.clip(1 - 0.35 * np.abs(u) ** 4, 0, 1))
            nv.append(c + (d[None] * (0.0056 * u)[:, None] + x[None] * (0.0047 * k * w * r / 0.0070)[:, None] + back[None] * (r * 0.99 - 0.0028 * w ** 2 - 0.0006 * u ** 2)[:, None]))
            nf.extend((b + j * 6 + i, b + j * 6 + i + 1, b + j * 6 + i + 7, b + j * 6 + i + 6) for j in range(5) for i in range(5))
        for q, (x0, z0, L, r0, sp) in enumerate(self.F):
            L, r0, c = L * self.long, r0 * th, curl[q]
            t = np.concatenate([np.linspace(-0.018, L - r0, self.NS - 6), L - r0 + r0 * np.sin(np.linspace(0.25, 1.50, 6))])
            j1, j2 = 0.47 * L, 0.75 * L
            fine = np.linspace(-0.018, L, 240)
            an = c * (1.50 * ss((fine + 0.006) / 0.020) + 1.78 * ss((fine - j1 + 0.009) / 0.018) + 1.05 * ss((fine - j2 + 0.007) / 0.014)) + 0.06
            sx = sp * s * (1 - 0.8 * c)
            d = np.stack([S(sx) * np.cos(an), -np.sin(an), C(sx) * np.cos(an)], 1)
            path = np.cumsum(d, 0) * (fine[1] - fine[0])
            path += np.array((x0 * s * (0.93 + 0.07 * th), 0.001, z0 - 0.0)) - path[np.searchsorted(fine, 0)]
            ix = np.clip(np.searchsorted(fine, t), 0, 239)
            P, dd, aa = path[ix], d[ix], an[ix]
            X = np.tile(np.array((C(sx), 0, -S(sx))), (len(t), 1))
            Nn = np.stack([np.zeros(len(t)), -np.cos(aa), -np.sin(aa)], 1)
            tip = np.sqrt(np.clip(1 - np.clip((t - (L - r0)) / r0, 0, 1) ** 2, 0.02, 1))
            R = r0 * (1.04 - 0.24 * np.clip(t / L, 0, 1)) * tip * (1 + self.knob * (np.exp(-((t - j1) / 0.0065) ** 2) + 0.8 * np.exp(-((t - j2) / 0.0055) ** 2)))
            add(P, X, Nn, R)
            k = -7
            nail(P[k] + dd[k] * 0.002, dd[k], X[k], -Nn[k], R[k])
        z = np.array((-0.052, -0.030, -0.010, 0.008, 0.026, 0.045, 0.064, 0.080, 0.092, 0.099))      # the palm
        w = np.array((0.0235, 0.0228, 0.0240, 0.0285, 0.0345, 0.0385, 0.0398, 0.0385, 0.0335, 0.0200)) * (0.80 + 0.20 * th)
        h = np.array((0.0175, 0.0165, 0.0160, 0.0165, 0.0170, 0.0165, 0.0150, 0.0130, 0.0100, 0.0050)) * (0.70 + 0.30 * th)
        if self.arm:
            q = np.linspace(self.arm, 0.06, 10)
            k = np.minimum((q - 0.06) / 0.2, 1.0 + 0.25 * (q - 0.26))
            z, w, h = np.concatenate([-q, z]), np.concatenate([(0.0235 + 0.012 * k) * (0.7 + 0.3 * th), w]), np.concatenate([(0.0178 + 0.015 * k) * (0.7 + 0.3 * th), h])
        P = np.stack([0 * z, 0 * z, z], 1)
        a = 2 * np.pi * np.arange(self.NA) / self.NA
        ca, sa = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.85, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.85
        vs.append(np.stack([w[:, None] * ca[None], h[:, None] * sa[None], np.repeat(z[:, None], self.NA, 1)], -1).reshape(-1, 3)), fs.extend(self._faces(base, len(z)))
        base += len(z) * self.NA
        t = np.linspace(-1, 1, 12)                              # the ball of the thumb
        add(np.stack([s * (0.016 + 0.010 * (t + 1) / 2), -0.0085 + 0 * t, 0.030 + 0.029 * t], 1), np.tile((1.0, 0, 0), (12, 1)), np.tile((0, -1.0, 0), (12, 1)), 0.0155 * np.sqrt(np.clip(1 - t ** 2, 0.02, 1)), 0.85)
        A = np.array([(0.019, -0.006, 0.020), (0.043, -0.011, 0.052), (0.058, -0.017, 0.078), (0.066, -0.021, 0.106)])
        B = np.array([(0.019, -0.008, 0.020), (0.036, -0.029, 0.047), (0.024, -0.043, 0.064), (-0.004, -0.046, 0.070)])
        Q = (A * (1 - thumb) + B * thumb) * np.array((s, 1, 1))
        Q[2:] += (Q[2:] - Q[1]) * (self.long - 1) * 0.55
        q = np.linspace(0, 1, 26)
        pt = lambda u: Q[0] * ((1 - u) ** 3)[:, None] + Q[1] * (3 * u * (1 - u) ** 2)[:, None] + Q[2] * (3 * u * u * (1 - u))[:, None] + Q[3] * (u ** 3)[:, None]    # noqa: E731
        q = np.concatenate([q[:-1] * 0.93, 0.93 + 0.07 * np.sin(np.linspace(0.3, 1.5, 5))])
        P, dd = pt(q), pt(np.clip(q + 0.01, 0, 1)) - pt(np.clip(q - 0.01, 0, 1))
        dd /= np.linalg.norm(dd, axis=1)[:, None]
        up = np.array((-s * 0.55 * (1 - thumb) - 0.0 * thumb, -0.80, 0.0 - 0.45 * thumb))
        X = np.cross(dd, up)
        X /= np.linalg.norm(X, axis=1)[:, None]
        Nn = np.cross(X, dd)
        R = 0.0102 * th * (1 - 0.16 * q) * np.where(q > 0.93, np.sqrt(np.clip(1 - ((q - 0.93) / 0.07) ** 2, 0.03, 1)), 1)
        add(P, X, Nn, R)
        nail(P[-7], dd[-7], X[-7], -Nn[-7], R[-7])
        return np.concatenate(vs) * self.size, fs, np.concatenate(nv) * self.size, nf

    def set(self, curl, thumb=0.0):
        key = (*curl, thumb)
        if key == self.last:
            return
        self.last = key
        q = sys._getframe(1)                                    # the fingers a figure was built with: every frame starts from them (see fresh)
        while q:
            if q.f_code.co_name in ("__init__", "build", "need", "need_"):
                self.curl0 = key
                break
            q = q.f_back
        v, _, n, _ = self._mesh(curl, thumb)
        self.me.vertices.foreach_set("co", v.ravel()), self.nme.vertices.foreach_set("co", n.ravel())
        self.me.update(), self.nme.update()

    @staticmethod
    def fresh():
        """Every hand back to the fingers it was built with, so that a frame never depends on the one posed before it."""
        for h in list(Hand.ALL):
            k = h.curl0 or (0, 0, 0, 0, 0.0)
            try:
                if h.last is not None and h.last != k:
                    h.set(k[:4], k[4])
            except ReferenceError:                              # it was taken off its figure
                Hand.ALL.remove(h)

    def count(self, k, thumb=1.0):
        """k: how many fingers are up, may be a fraction."""
        self.set([1 - min(1, max(0, k - q)) for q in range(4)], thumb)

    def place(self, m=None):
        self.root.matrix_world = FAR if m is None else m


def foot(parent, s, skin, nail, toes=0.0):
    """A bare foot pointing to -Y under one smooth skin; s: which side; toes: how much longer than a person's."""
    vs, fs, base, nv, nf = [], [], 0, [], []

    def sweep(pts, rad, flat=1.0, n=16, k=26):
        nonlocal base
        P = np.array([tuple(p) for p in D.bez([Vector(p) for p in pts], k - 1)])
        q = np.linspace(0, len(rad) - 1, k)
        R = np.interp(q, range(len(rad)), rad)
        e = np.concatenate([np.sin(np.linspace(0.25, math.pi / 2, 4)), np.ones(k - 8), np.sin(np.linspace(math.pi / 2, 0.25, 4))])
        T_ = np.gradient(P, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        X = np.cross(T_, np.array((0, 0, 1.0)) if abs(T_[k // 2][2]) < 0.8 else np.array((0, 1.0, 0)))
        X /= np.linalg.norm(X, axis=1)[:, None]
        U = np.cross(X, T_)
        a = 2 * np.pi * np.arange(n) / n
        vs.append((P[:, None] + (R * e)[:, None, None] * (np.cos(a)[None, :, None] * X[:, None] + flat * np.sin(a)[None, :, None] * U[:, None])).reshape(-1, 3))
        for j in range(k - 1):
            for i in range(n):
                fs.append((base + j * n + i, base + j * n + (i + 1) % n, base + (j + 1) * n + (i + 1) % n, base + (j + 1) * n + i))
        fs.append(tuple(base + i for i in range(n))[::-1]), fs.append(tuple(base + (k - 1) * n + i for i in range(n)))
        base += k * n
    sweep(((0, 0.066, 0.027), (0, 0.035, 0.034), (s * 0.002, -0.030, 0.036), (s * 0.004, -0.080, 0.026), (s * 0.006, -0.128, 0.017)), (0.024, 0.030, 0.031, 0.036, 0.034), 0.74)
    sweep(((0, 0.040, 0.030), (0, 0.030, 0.070), (0, 0.030, 0.140), (0, 0.032, 0.290)), (0.029, 0.026, 0.0225, 0.0290))
    sweep(((0, 0.030, 0.080), (0, -0.010, 0.060), (s * 0.003, -0.070, 0.036)), (0.022, 0.026, 0.024), 0.85)
    for q in (-1, 1):                                           # ankle bones
        sweep(((q * 0.018, 0.032, 0.062), (q * 0.022, 0.030, 0.070), (q * 0.018, 0.028, 0.078)), (0.010, 0.012, 0.010))
    for k in range(5):                                          # the big toe lies on the inner side
        i = k if s > 0 else 4 - k
        x, L, r = s * 0.006 + (k - 2) * 0.0145, (0.040, 0.041, 0.037, 0.032, 0.026)[i] + toes, (0.0112, 0.0084, 0.0080, 0.0076, 0.0072)[i]
        y0 = -0.118 + 0.0045 * i
        sweep(((x * 0.94, y0 + 0.012, 0.017), (x * 1.04, y0 - L * 0.40, 0.019), (x * 1.08, y0 - L * 0.78, 0.0125), (x * 1.09, y0 - L, 0.0095)), (r, r * 0.95, r * 0.95, r * 0.85), 0.92, 12)
        b = len(nv)
        for v in range(4):
            for u in range(5):
                a, c = (u / 4 * 2 - 1), v / 3
                nv.append((x * 1.09 + a * r * 0.66, y0 - L * 0.80 - c * (L * 0.10 + 0.005 + 0.7 * toes), 0.0125 + r * 0.92 - 0.0026 * c - 0.0030 * a * a))
        nf += [(b + 5 * v + u, b + 5 * v + u + 1, b + 5 * v + u + 6, b + 5 * v + u + 5) for v in range(3) for u in range(4)]
    for nm, V_, F_, q in (("w_footm", np.concatenate(vs).tolist(), fs, skin), ("w_toenail", nv, nf, nail)):
        me = bpy.data.meshes.new(nm)
        me.from_pydata(V_, [], F_)
        me.materials.append(q)
        me.polygons.foreach_set("use_smooth", np.ones(len(F_), bool))
        o = bpy.data.objects.new(nm, me)
        o.parent = parent
        bpy.context.scene.collection.objects.link(o)
        if nm == "w_footm":
            r = o.modifiers.new("r", "REMESH")
            r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", 0.0028, True
            q = o.modifiers.new("s", "SMOOTH")
            q.factor, q.iterations = 0.5, 5


def grip(at, fingers, palm):
    """Matrix for a hand at a wrist position: which way the fingers point, which way the palm looks."""
    z = Vector(fingers).normalized()
    y = -(Vector(palm) - z * Vector(palm).dot(z)).normalized()
    return Matrix.Translation(at) @ Matrix((y.cross(z), y, z)).transposed().to_4x4()


def torus(name, r, t, z, m, parent, sq=0.80):
    rows = [[(C(a) * (r + t * C(b)), sq * S(a) * (r + t * C(b)), z + t * S(b)) for b in [2 * math.pi * j / 10 for j in range(10)]] for a in [2 * math.pi * i / 48 for i in range(49)]]
    return D.loft(name, rows, m, parent, cap=False)


# ---------------------------------------------------------------- the two women
PROF = [(0.03, 0.222, 0.196, 0.0, 0.024), (0.45, 0.190, 0.160, 0.0, 0.017), (0.80, 0.172, 0.138, 0.0, 0.010), (0.97, 0.136, 0.106, 0.0, 0.004), (1.12, 0.156, 0.112, -0.004, 0.003), (1.22, 0.166, 0.100, -0.002, 0.002),
        (1.290, 0.128, 0.078, -0.002, 0.0), (1.335, 0.056, 0.054, -0.006, 0.0)]


def around(a, z, k=1.0, out=0.0):
    w, d, yc, fo = D.interp(PROF, z)
    f = fo * (math.sin(a * 12 + 1.4 * noise.noise((a * 0.9, z * 1.1, 1))) + 0.7 * noise.noise((C(a) * 3, S(a) * 3, z * 0.8)))
    f += 0.9 * fo * math.exp(-((a + math.pi / 2) / 0.42) ** 2) * math.sin((a + math.pi / 2) * 46) * min(1, z / 0.2 + 0.4)        # pleats in front
    return (C(a) * (w * k + f + out), yc + S(a) * (d * k + f + out), z)


class Woman:
    """1.55 m tall in a sari, its end drawn over her head. kind "ma": a face, a bun, bangles. kind "it": wet cloth, a long braid, no face, and
    the feet on backwards. pose() places the body; reach() bends an arm to a hand position."""

    def __init__(self, m, kind):
        it = kind == "it"
        self.kind, cl = kind, m["wet" if it else "sari"]
        sk = m["dead" if it else "skin"]
        self.root = H.empty(kind + "_root")
        n, rings = 170, []
        z0 = 0.150 if it else 0.03
        for j in range(100):
            z = z0 + (1.335 - z0) * j / 99
            r = [around(2 * math.pi * i / n - math.pi, z) for i in range(n)]
            if j == 0:
                r = [(x, y, z + 0.014 * noise.noise((x * 7, y * 7, 4))) for x, y, z in r]
            rings.append(r)
        o = D.loft("w_body", rings, cl, self.root, cap=False)
        for q in (m["red"], m["zari"], sk):
            o.data.materials.append(q)
        for p in o.data.polygons:                              # the border: red, a gold thread, and the bodice
            z = p.center.z - z0
            p.material_index = 1 if z < 0.062 or 0.092 < z < 0.104 else 2 if 0.066 < z < 0.074 else 1 if p.center.z > 1.02 else 0
            if p.center.z > 1.302:
                p.material_index = 3
        rows = []                                              # the end of the sari, across the chest and over the left shoulder
        for i in range(70):
            u = i / 69
            a = math.radians(20 - 200 * ss(u * 0.96)) if u < 0.999 else math.radians(-172)
            zc = 0.94 + 0.355 * ss((u - 0.05) / 0.80)
            row = []
            for j in range(34):
                v = j / 33
                z = zc + (v - 0.45) * (0.24 - 0.10 * u)
                x, y, z = around(a + 0.18 * (v - 0.5), min(1.30, max(0.80, z)), 1.05, 0.008 + 0.004 * math.sin(v * 22 + 3 * u))
                row.append((x, y, z + 0.010 * u))
            rows.append(row)
        o = D.loft("w_drape", rows, cl, self.root, cap=False, closed=False)
        o.data.materials.append(m["red"])
        for p in o.data.polygons:
            if p.index % 33 in (0, 1, 2, 30, 31, 32):
                p.material_index = 1
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        self.head = H.empty(kind + "_head", self.root, (0, -0.012, 1.335))
        hc = self.hc = Vector((0, -0.018, 0.120))
        D.tube("w_neck", [Vector((0, 0.008, -0.07)), Vector((0, 0.0, 0.0)), Vector((0, -0.008, 0.07))], 0.041, sk, self.head)
        self.veil(m, cl, hc)
        if it:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1, location=hc + Vector((0, 0.004, 0.004)))
            o = bpy.context.object
            o.name, o.scale, o.parent = "w_void", (0.083, 0.100, 0.122), self.head
            o.data.materials.append(m["dark"])
            rows = []                                          # the braid, wet, down to the back of the knees
            for j in range(120):
                u = j / 119
                z, r = 1.10 - 0.64 * u, 0.0215 * (1 - 0.45 * u) * (1 + 0.20 * abs(math.sin(u * 44))) * min(1, (1 - u) * 14 + 0.10)
                sx = 0.0065 * math.sin(u * 44)
                y = max(around(math.pi / 2, max(0.3, z - 0.10 + 0.10 * k))[1] for k in range(3)) + 0.030 + 0.012 * u
                rows.append([(0.015 * math.sin(u * 2.4) + sx + C(a) * r, y + S(a) * r * 0.85, z) for a in [2 * math.pi * i / 16 for i in range(16)]])
            D.loft("w_braid", rows, m["hair"], self.root)
        else:
            self.face(m, hc, sk)
        self.feet = []
        for s in (-1, 1):
            f = H.empty(kind + "_foot", self.root, (s * 0.075, 0, 0))
            t = H.empty(kind + "_footr", f)
            t.rotation_euler = (0, 0, math.pi if it else 0)     # the Nishi's point the wrong way
            foot(t, s, sk, m["nailx" if it else "nail"], 0.010 if it else 0.0)
            self.feet.append(f)
        self.A = 0.335 if it else 0.262
        self.arms, self.hands = [], []
        for s in (-1, 1):
            u, f = H.empty(kind + "_upper"), H.empty(kind + "_fore")
            for par, r0, r1 in ((u, 0.0350, 0.0290), (f, 0.0300, 0.0210)):
                k_ = 0.80 if it else 1.0
                rs = [[(C(a) * r, S(a) * r * 0.92, 0.014 - (self.A + 0.022) * j / 23) for a in [2 * math.pi * i / 26 for i in range(26)]]
                      for j, r in ((j, k_ * (r0 + (r1 - r0) * j / 23 + 0.0035 * math.sin(math.pi * j / 23)) * (min(1, 0.55 + j / 6) if par is u else (1, 0.93, 0.80, 0.42)[max(0, j - 20)])) for j in range(24))]
                D.loft("w_arm", rs, sk, par)
            rs = [[(C(a) * r * (1 + 0.015 * math.sin(9 * a)), S(a) * r * (1 + 0.015 * math.sin(9 * a)), 0.030 - 0.145 * j / 9) for a in [2 * math.pi * i / 40 for i in range(40)]] for j, r in ((j, (0.026, 0.040, 0.0455, 0.046, 0.0445, 0.043, 0.042, 0.0415, 0.0410, 0.0405)[j] * (0.86 if it else 1)) for j in range(10))]
            D.loft("w_sleeve", rs, m["red"], u, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.002
            h = Hand(kind + "_hand", sk, m["nailx" if it else "nail"], s=-s, size=0.94 if not it else 1.05, long=1.0 if not it else 1.75, thin=1.0 if not it else 0.80, knob=0.05 if not it else 0.22)
            if not it:                                         # the white shell bangle and the red one of a married woman
                torus("w_bangle", 0.0335, 0.0042, -0.040, m["shell"], h.root), torus("w_bangle", 0.0335, 0.0036, -0.052, m["coral"], h.root), torus("w_bangle", 0.0335, 0.0020, -0.0315, m["gold"], h.root)
            self.arms.append((u, f)), self.hands.append(h)

    def veil(self, m, cl, hc):
        tab = [(0.0, 0.004, 0.004, 0.158, 0.010), (0.10, 0.052, 0.058, 0.148, 0.010), (0.22, 0.088, 0.100, 0.108, 0.010), (0.36, 0.101, 0.119, 0.045, 0.010), (0.50, 0.110, 0.122, -0.030, 0.012), (0.62, 0.132, 0.120, -0.095, 0.014),
               (0.72, 0.162, 0.122, -0.145, 0.012), (0.82, 0.187, 0.126, -0.190, 0.010), (0.90, 0.200, 0.132, -0.240, 0.010), (1.0, 0.203, 0.150, -0.420, 0.012)]
        rows = []
        for i in range(80):
            p = i / 79
            rx, ry, z, yo = D.interp(tab, p)
            am = math.radians(180 - 58 * float(ss((p - 0.16) / 0.16)) - 14 * float(ss((p - 0.55) / 0.2)) - 14 * float(ss((p - 0.8) / 0.2)))
            row = []
            for j in range(91):
                u = -1 + 2 * j / 90
                a = u * am
                f = 1 + 0.020 * noise.noise((S(a) * 2.6, C(a) * 2.6, p * 5)) + (0.006 + 0.022 * p * p) * math.sin(a * 10 + 3 * p)
                fr = max(0, abs(u) - 0.86) / 0.14
                row.append(hc + Vector((S(a) * rx * f * (1 - 0.03 * fr), C(a) * ry * f + yo - 0.030 * fr ** 1.4 * (0.2 < p < 0.75), z)))
            rows.append(row)
        o = D.loft("w_veil", rows, cl, self.head, cap=False, closed=False)
        o.data.materials.append(m["red"]), o.data.materials.append(m["zari"])
        for q in o.data.polygons:
            j, i = q.index % 90, q.index // 90
            e = min(j, 89 - j, (78 - i) * 1.3)
            q.material_index = (1 if e < 4 or 6.5 <= e < 7.5 else 2 if 4.5 <= e < 5.5 else 0) if i > 9 else 0
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.0028

    def face(self, m, hc, skin):
        self.key, self.fac = W._face(self.head, hc, skin)
        for o in self.head.children:
            if o.name.startswith("n_"):
                o.name = "w_" + o.name[2:]
        wh = D.mat("w_eyew", (0.46, 0.44, 0.41), 0.12, (0.40, 0.37, 0.34), 40)
        ir = D.mat("w_iris", (0.055, 0.026, 0.012), 0.08, (0.030, 0.014, 0.008), 300)
        ld = skin.copy()
        self.gaze, self.lids = [], []
        for s in (-1, 1):
            e = H.empty("w_eye", self.head, hc + Vector((s * 0.0290, -0.0700, 0.0095)))
            g = H.empty("w_gaze", e)
            for nm, at, r, q in (("w_eyeb", (0, 0, 0), (0.0142,) * 3, wh), ("w_irisb", (0, -0.0110, 0), (0.0082, 0.0042, 0.0082), ir), ("w_pupilb", (0, -0.0131, 0), (0.0042, 0.0030, 0.0042), m["dark"])):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=26, ring_count=16, radius=1, location=at)
                o = bpy.context.object
                o.name, o.scale, o.parent = nm, r, g
                o.data.materials.append(q)
                o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
            for up in (1, -1):
                l_ = H.empty("w_lid", e)
                bm = bmesh.new()
                bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=28, radius=0.0168)
                bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.z * up < (0.0046 if up > 0 else 0.0068) and v.co.y < 0.004) or v.co.y > 0.006], context="VERTS")
                D.obj("w_lidm", bm, ld, l_)
                z = 0.0050 * up if up > 0 else -0.0072
                r = math.sqrt(0.0172 ** 2 - z * z)             # kohl along the lids
                D.tube("w_kohl", [Vector((S(a) * r, -C(a) * r, z)) for a in [math.radians(-74 + 148 * i / 6) for i in range(7)]], 0.0011 if up > 0 else 0.0007, m["dark"], l_)
                if up > 0:
                    self.lids.append(l_)
            self.gaze.append(g)
            D.tube("w_brow", [hc + Vector((s * x, y, z)) for x, y, z in ((0.0125, -0.0925, 0.0330), (0.0250, -0.0905, 0.0385), (0.0400, -0.0805, 0.0385), (0.0500, -0.0685, 0.0325))], 0.0021, m["hair"], self.head)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1, location=hc + Vector((0, -0.0955, 0.0420)))
        o = bpy.context.object                                 # the red dot
        o.name, o.scale, o.parent = "w_bindi", (0.0062, 0.0022, 0.0062), self.head
        o.data.materials.append(m["coral"])
        rows = []                                              # hair, parted in the middle, under the cloth
        for i in range(30):
            p = math.radians(4 + 100 * i / 29)
            row = []
            for j in range(80):
                a = 2 * math.pi * j / 80
                y = -C(a) * S(p)
                lift = 1.035 + 0.030 * (1 - math.exp(-(S(a) * S(p) / 0.10) ** 2)) + 0.006 * math.sin(p * 60 + 6 * abs(S(a)))
                row.append(hc + Vector((S(a) * S(p) * 0.082 * lift, y * 0.098 * lift + 0.004, C(p) * 0.124 * lift)))
            rows.append(row)
        bm = bmesh.new()
        vs = [[bm.verts.new(p) for p in r] for r in rows]
        for i, (a, b) in enumerate(zip(vs, vs[1:])):
            for j in range(80):
                c = (rows[i][j] + rows[i + 1][(j + 1) % 80]) / 2 - hc
                if c.y < 0 and c.z < 0.082 - 0.9 * abs(c.x):   # the forehead stays bare
                    continue
                bm.faces.new((a[j], a[(j + 1) % 80], b[(j + 1) % 80], b[j]))
        o = D.obj("w_hairc", bm, m["hair"], self.head)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        D.tube("w_part", [hc + Vector((0, -0.066, 0.0975)), hc + Vector((0, -0.045, 0.1165)), hc + Vector((0, -0.020, 0.1270))], 0.0024, m["coral"], self.head)
        torus_ = [hc + Vector((0.0135 + 0.0065 * C(a), -0.108 - 0.002 * S(a), -0.0265 + 0.0065 * S(a))) for a in [2 * math.pi * i / 12 for i in range(11)]]
        D.tube("w_ring", torus_, 0.0008, m["gold"], self.head)

    def parts(self):
        fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
        return [o for r in [self.root, *[x for a in self.arms for x in a], *[h.root for h in self.hands]] for o in fam(r) if o.type != "EMPTY"]

    def look(self, yaw=0.0, pitch=0.0, lids=1.0):
        for g in self.gaze:
            g.rotation_euler = (math.radians(pitch), 0, math.radians(yaw))
        for e in self.lids:
            e.rotation_euler.x = math.radians(50) * (1 - lids) + math.radians(0.5 * pitch)     # 1 open, 0 shut

    def pose(self, at=None, heading=0.0, nod=0.0, turn=0.0, tilt=0.0, step=None, lean=0.0, s=1.0, hands=None):
        """heading 0 looks to -Y. hands: per side None (hangs) or a hand matrix in world space."""
        if at is None:
            for e in (self.root, *[x for a in self.arms for x in a], *[h.root for h in self.hands]):
                e.matrix_world = FAR
            return
        ph = (step or 0) / 0.30 * math.pi / 2
        bob = 0.008 * abs(S(ph)) if step is not None else 0.0
        M = Matrix.Translation((at[0], at[1], at[2] + bob)) @ Matrix.Rotation(math.radians(heading), 4, "Z") @ Matrix.Rotation(lean, 4, "X") @ Matrix.Scale(s, 4)
        self.M = M
        self.root.matrix_world = M
        self.head.rotation_euler = (nod, tilt, turn)
        for f, p in zip(self.feet, (0, math.pi)):
            q = S(ph + p) if step is not None else 0
            f.location = (f.location.x, -0.085 * q, 0.030 * max(0, C(ph + p)) if step is not None else 0)
        R = M.to_3x3().normalized()
        for i, (u, f) in enumerate(self.arms):
            sd = (-1, 1)[i]
            sh = M @ Vector((sd * 0.142, -0.002, 1.238))
            hm = hands[i] if hands and hands[i] is not None else None
            w = hm.translation.copy() if hm else sh + R @ Vector((sd * 0.050, -0.030 + (0.05 * S(ph + (0, math.pi)[i]) if step is not None else 0), -(2 * self.A - 0.03) * s))
            v = w - sh
            A_ = self.A * s
            L = min(v.length, 2 * A_ - 0.003)
            v = v.normalized()
            w = sh + v * L
            hint = R @ Vector((sd * 0.45, 0.55, -0.55))
            hp = hint - v * hint.dot(v)
            el = sh + v * L / 2 + hp.normalized() * math.sqrt(max(1e-6, A_ ** 2 - L * L / 4))
            sc = Matrix.Scale(s, 4)
            u.matrix_world, f.matrix_world = H.Arm._frame(sh, el - sh, hp) @ sc, H.Arm._frame(el, w - el, hp) @ sc
            if hm:
                hm = hm.copy()
                hm.translation = w
                self.hands[i].place(hm @ sc)
            else:
                self.hands[i].place(grip(w, w - el, R @ Vector((-sd, 0.15, 0))) @ sc)


# ---------------------------------------------------------------- the village
def ground(x, y):
    """Height of the land: the yard is flat, a pond lies in front of it, a low bank on the far side."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = np.hypot((x - 0.4) / 13.0, (y + 15.6) / 8.6) + 0.035 * np.sin(x * 0.9 + 1) + 0.025 * np.sin(x * 2.1 + y * 0.7) + 0.02 * np.sin(y * 1.7)
    z = -1.55 * (1 - ss((r - 0.72) / 0.36))
    z = z + 0.22 * ss((r - 1.05) / 0.5) * (y < -15) + 0.018 * np.sin(x * 1.3 + 0.4 * y) * np.sin(y * 1.1) * (r > 1.02)
    return z


def water():
    m = bpy.data.materials.new("b_water")
    m.use_nodes = True
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.004, 0.014, 0.011, 1), 0.07
    b.inputs["Specular IOR Level"].default_value = 0.6
    tc, mp, n1, bp = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeBump"))
    mp.inputs["Scale"].default_value = (0.7, 2.0, 1)
    n1.noise_dimensions = "4D"
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 1.6, 3
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.16, 0.02
    nt.links.new(tc.outputs["Object"], mp.inputs[0]), nt.links.new(mp.outputs[0], n1.inputs["Vector"]), nt.links.new(n1.outputs["Fac"], bp.inputs["Height"]), nt.links.new(bp.outputs[0], b.inputs["Normal"])
    V.grid("pondwater", 2, 2, lambda u, v: (-18 + 36 * u, -27 + 21 * v, WATER + 0 * u), m)
    return n1.inputs["W"]


def palm_mesh(rng, m, h=8.0, lean=0.9):
    """A coconut palm: ringed trunk, long drooping fronds, a bunch of nuts."""
    bm = bmesh.new()
    P = [Vector((lean * (u ** 1.7), 0.15 * lean * S(u * 3), h * u)) for u in [i / 60 for i in range(61)]]
    prev = None
    for i, p in enumerate(P):
        u = i / 60
        r = (0.155 - 0.075 * u + 0.09 * math.exp(-u * 22)) * (1.05 if i % 2 else 0.97)
        cur = [bm.verts.new(p + Vector((C(a) * r, S(a) * r, 0))) for a in [2 * math.pi * k / 12 for k in range(12)]]
        if prev:
            for k in range(12):
                bm.faces.new((prev[k], prev[(k + 1) % 12], cur[(k + 1) % 12], cur[k]))
        prev = cur
    n0 = len(bm.faces)
    top = P[-1]
    for q in range(24):
        az, el, L = q * 2.399 + rng.uniform(-0.2, 0.2), rng.uniform(-0.35, 1.25), rng.uniform(2.3, 3.1)
        d = Vector((C(az), S(az), 0))
        sd = Vector((-S(az), C(az), 0))
        pt, ang = top.copy(), el
        last = None
        for j in range(30):
            u = j / 29
            pt = pt + (d * C(ang) + Vector((0, 0, S(ang)))) * (L / 30)
            ang -= 0.040 + 0.050 * u
            t = d * C(ang) + Vector((0, 0, S(ang)))
            w = 0.016 * (1 - 0.8 * u)
            cur = (bm.verts.new(pt - sd * w), bm.verts.new(pt + sd * w))
            if last:
                bm.faces.new((last[0], last[1], cur[1], cur[0]))
            last = cur
            if j < 3:
                continue
            for s in (-1, 1):
                for e in (0, 0.5):
                    ll = 0.62 * math.sin(math.pi * min(1, 0.16 + u * 0.80)) ** 0.7 * rng.uniform(0.85, 1.1)
                    a = pt + t * (e * L / 30)
                    dr = (sd * s * 0.80 + t * 0.55 + Vector((0, 0, -0.30 - 0.35 * rng.random()))).normalized()
                    b = a + dr * ll * 0.55
                    c = a + dr * ll + Vector((0, 0, -0.16 * ll))
                    k = t * 0.017
                    bm.faces.new([bm.verts.new(x) for x in (a - k * 0.6, b - k, c, b + k, a + k * 0.6)])
    for q in range(9):
        a = q * 0.72
        c = top + Vector((C(a) * 0.20, S(a) * 0.20, -0.20 - 0.07 * (q % 3)))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.105, matrix=Matrix.Translation(c))
    me = bpy.data.meshes.new("palm")
    bm.to_mesh(me)
    bm.free()
    for q in m:
        me.materials.append(q)
    for p in me.polygons:
        p.use_smooth = p.index < n0
        p.material_index = 0 if p.index < n0 else 1
    return me


def banana_mesh(rng, m, h=2.1):
    """A banana plant: a thick green stem and wide torn leaves."""
    bm = bmesh.new()
    prev = None
    for i in range(16):
        u = i / 15
        r = 0.105 - 0.055 * u
        cur = [bm.verts.new((C(a) * r + 0.05 * u * u, S(a) * r, h * 0.72 * u)) for a in [2 * math.pi * k / 14 for k in range(14)]]
        if prev:
            for k in range(14):
                bm.faces.new((prev[k], prev[(k + 1) % 14], cur[(k + 1) % 14], cur[k]))
        prev = cur
    n0 = len(bm.faces)
    for q in range(9):
        az, el, L, wd = q * 2.399 + rng.uniform(-0.25, 0.25), rng.uniform(0.75, 1.35), h * rng.uniform(0.72, 0.98), rng.uniform(0.20, 0.27)
        d, sd = Vector((C(az), S(az), 0)), Vector((-S(az), C(az), 0))
        pt, ang, rib = Vector((0.05, 0, h * 0.70)), el, []
        N = 34
        for j in range(N):
            u = j / (N - 1)
            pt = pt + (d * C(ang) + Vector((0, 0, S(ang)))) * (L / N)
            ang -= 0.022 + 0.085 * u * u + 0.012
            t = d * C(ang) + Vector((0, 0, S(ang)))
            up = sd.cross(t) * -1
            rib.append((pt.copy(), up.normalized() if up.z > 0 else -up.normalized(), wd * math.sin(math.pi * min(1, max(0, (u - 0.10) / 0.90)) ** 0.75) + 0.008))
        for s in (-1, 1):
            j = 1
            while j < N - 1:                                    # each side splits into strips along the veins
                k = min(N - 1, j + rng.choice((1, 2, 2, 3, 4, 6)))
                dr = rng.uniform(0.05, 0.42)
                last = None
                for i in range(j, k + 1):
                    p, up, w = rib[i]
                    pull = 0.96 if i in (j, k) else 1.0
                    row = [bm.verts.new(p + sd * s * w * e * pull + up * (0.10 * w * math.sin(e * 2.2) - dr * w * e * e)) for e in (0, 0.33, 0.67, 1.0)]
                    if last:
                        for a in range(3):
                            bm.faces.new((last[a], last[a + 1], row[a + 1], row[a]))
                    last = row
                j = k
    me = bpy.data.meshes.new("banana")
    bm.to_mesh(me)
    bm.free()
    for q in m:
        me.materials.append(q)
    for p in me.polygons:
        p.use_smooth = True
        p.material_index = 0 if p.index < n0 else 1
    return me


def lantern(m, name, at, energy_name, sc, hang=False):
    """A hurricane lantern: tank, globe in a wire cage, chimney cap, bail."""
    e = H.empty(name, None, at)
    ring = lambda prof, n=36: [[(C(t) * r, S(t) * r, z) for t in [2 * math.pi * i / n for i in range(n)]] for z, r in prof]    # noqa: E731
    D.loft("l_tank", ring([(0.0, 0.058), (0.006, 0.066), (0.040, 0.066), (0.052, 0.052), (0.060, 0.030), (0.078, 0.028), (0.080, 0.004)]), m["iron"], e)
    D.loft("l_cap", ring([(0.205, 0.004), (0.206, 0.040), (0.218, 0.042), (0.226, 0.026), (0.250, 0.024), (0.256, 0.034), (0.262, 0.030), (0.264, 0.004)]), m["iron"], e)
    gl = bpy.data.materials.get("l_glass")
    if not gl:
        gl = bpy.data.materials.new("l_glass")
        gl.use_nodes = True
        b = gl.node_tree.nodes["Principled BSDF"]
        b.inputs["Transmission Weight"].default_value, b.inputs["Roughness"].default_value, b.inputs["IOR"].default_value = 1.0, 0.04, 1.10
    g = D.loft("l_globe", ring([(0.080, 0.028), (0.098, 0.043), (0.130, 0.052), (0.165, 0.043), (0.205, 0.029)]), gl, e, cap=False)
    g.visible_shadow = False
    for s in (-1, 1):
        D.tube("l_side", [Vector((s * 0.050, 0, 0.040)), Vector((s * 0.076, 0, 0.075)), Vector((s * 0.076, 0, 0.190)), Vector((s * 0.034, 0, 0.232))], 0.0055, m["iron"], e)
    for z in (0.110, 0.150):
        D.tube("l_wire", [Vector((C(t) * 0.057, S(t) * 0.057, z)) for t in [2 * math.pi * i / 12 for i in range(13)]], 0.0016, m["iron"], e)
    D.tube("l_bail", [Vector((-0.076, 0, 0.165)), Vector((-0.080, 0.0, 0.27)), Vector((0, 0.0, 0.345)), Vector((0.080, 0.0, 0.27)), Vector((0.076, 0, 0.165))] if hang else
           [Vector((-0.076, 0, 0.165)), Vector((-0.070, 0.09, 0.19)), Vector((0, 0.150, 0.20)), Vector((0.070, 0.09, 0.19)), Vector((0.076, 0, 0.165))], 0.0022, m["iron"], e)
    fm, fb = V.emit(name + "_fl", (1.0, 0.44, 0.10), 5.5)
    fb.inputs["Base Color"].default_value = (0, 0, 0, 1)
    f = D.loft("l_flame", ring([(-1.0, 0.45), (-0.8, 0.85), (-0.45, 1.0), (0.0, 0.86), (0.4, 0.52), (0.75, 0.20), (1.0, 0.01)], 20), fm, e)
    f.location, f.scale = (0, 0, 0.108), (0.0095, 0.0065, 0.024)
    f.visible_shadow = False
    li = bpy.data.lights.new(energy_name, "POINT")
    li.color, li.energy, li.shadow_soft_size = (1.0, 0.56, 0.22), 0, 0.03
    lo = bpy.data.objects.new(energy_name, li)
    lo.location, lo.parent = (0, 0, 0.128), e
    lo.visible_camera = lo.visible_transmission = lo.visible_glossy = False
    sc.collection.objects.link(lo)
    return e, li, f


def roof(m, w, y0, y1, zw, rise, over, bend, rng, name="b_roof"):
    """The curved thatched roof of Bengal: the ridge arches, the eaves dip at the corners."""
    n, k = 90, 46
    yc, hd = (y0 + y1) / 2, (y1 - y0) / 2 + over

    def surf(u, v, lift=0.0):
        x = (u * 2 - 1) * (w / 2 + over)
        q = v * 2 - 1
        arch = bend * (1 - (u * 2 - 1) ** 2)
        z = zw + rise * (1 - np.abs(q) ** 1.35) + arch * (0.55 + 0.45 * (1 - np.abs(q))) - 0.30
        return x, yc + q * hd * (1 + 0.05 * arch), z + lift
    up = lambda u, v: (lambda p: (p[0], p[1], p[2] + 0.17 + 0.025 * V.nz(p[0], p[1], 5, 2) + 0.010 * np.sin(p[1] * 60) * 0.5))(surf(u, v))    # noqa: E731
    V.grid(name, n * 2, k * 3, up, m["thatch"])
    V.grid(name + "_in", n, k, lambda u, v: surf(u, v), m["straw"])
    bm = bmesh.new()                                           # straw ends along the eaves and the gables
    for _ in range(15000):
        side = rng.random()
        if side < 0.36:
            u, v = rng.random(), 0.0
        elif side < 0.72:
            u, v = rng.random(), 1.0
        else:
            u, v = float(rng.random() < 0.5), rng.random()
        p = Vector([float(x) for x in surf(np.array(u), np.array(v), rng.uniform(-0.01, 0.17))])
        out = Vector(((u * 2 - 1) if v not in (0.0, 1.0) else 0, (v * 2 - 1) if v in (0.0, 1.0) else 0, -0.55)).normalized()
        d = (out + Vector((rng.gauss(0, 0.16), rng.gauss(0, 0.16), rng.gauss(0, 0.16)))).normalized() * rng.uniform(0.06, 0.20)
        s = Vector((rng.gauss(0, 1), rng.gauss(0, 1), 0)).normalized() * 0.004
        bm.faces.new([bm.verts.new(p - s), bm.verts.new(p + s), bm.verts.new(p + d)])
    D.obj(name + "_ends", bm, m["straw"], None, shade=False)
    return surf


def alpona(at, r, m, seed=0):
    """A round flower painted on mud with rice paste."""
    bm = bmesh.new()

    def stroke(pts, w):
        prev = None
        for i, (x, z) in enumerate(pts):
            j, k = min(i + 1, len(pts) - 1), max(i - 1, 0)
            dx, dz = pts[j][0] - pts[k][0], pts[j][1] - pts[k][1]
            L = math.hypot(dx, dz) + 1e-9
            ww = w * (0.55 + 0.45 * math.sin(math.pi * i / (len(pts) - 1)))
            cur = [bm.verts.new((x - dz / L * ww * q, 0, z + dx / L * ww * q)) for q in (-1, 1)]
            if prev:
                bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
            prev = cur
    circ = lambda q, n=60: [(q * C(2 * math.pi * i / n), q * S(2 * math.pi * i / n)) for i in range(n + 1)]    # noqa: E731
    for q, w in ((0.98, 0.016), (0.90, 0.008), (0.36, 0.011), (0.14, 0.012)):
        stroke(circ(r * q), w * r)
    for k in range(8):
        a = 2 * math.pi * k / 8
        for s in (-1, 1):
            stroke([(r * (0.36 + 0.50 * u) * C(a + s * 0.33 * math.sin(math.pi * u)), r * (0.36 + 0.50 * u) * S(a + s * 0.33 * math.sin(math.pi * u))) for u in [i / 16 for i in range(17)]], 0.013 * r)
        stroke([(r * (0.44 + 0.26 * u) * C(a), r * (0.44 + 0.26 * u) * S(a)) for u in [i / 8 for i in range(9)]], 0.011 * r)
        b = a + math.pi / 8
        stroke([(r * 0.24 * C(b) + r * 0.045 * C(t), r * 0.24 * S(b) + r * 0.045 * S(t)) for t in [2 * math.pi * i / 14 for i in range(15)]], 0.012 * r)
    o = D.obj("b_alpona", bm, m["white"], None, shade=False)
    o.location = at
    return o


def village(m, rng, sc):
    hz = lambda q, k=0.020, most=0.94: HU.haze(q, MIST, k, most)    # noqa: E731
    for k in ("earth", "mud", "thatch", "straw", "brick"):
        m[k + "o"] = hz(m[k].copy())
    out = dict(m, mud=m["mudo"], thatch=m["thatcho"], straw=m["strawo"])
    V.grid("b_ground", 230, 230, lambda u, v: (lambda x, y: (x, y, ground(x, y)))(np.sign(u - 0.5) * (np.abs(u - 0.5) * 2) ** 1.8 * 42, -14 + np.sign(v - 0.5) * (np.abs(v - 0.5) * 2) ** 1.6 * 46), m["eartho"])
    w4 = water()
    # the steps down to the water
    for k in range(9):
        for i in range(8):
            V.box("b_step", (-1.05 + 0.30 * i + (0.15 if k % 2 else 0) - 0.075, -6.95 - 0.34 * k, 0.045 - 0.115 * k), (0.292, 0.36, 0.125), m["bricko"], 0.012, (0, 0, rng.uniform(-0.012, 0.012)))
    for s in (-1, 1):
        for k in range(9):
            V.box("b_curb", (s * 1.42 - 0.02, -6.95 - 0.34 * k, 0.16 - 0.115 * k), (0.26, 0.345, 0.20), m["bricko"], 0.016)
    # the house: floor raised on mud, a porch, a door and a barred window
    W_, dp, z0, zw = 5.4, 3.6, 0.30, 2.25
    dx, wx = -1.05, 0.75
    V.box("b_plinth", (0, dp / 2 - 0.75, z0 / 2), (W_ + 0.5, dp + 2.0, z0), m["mudo"], 0.05)
    V.box("b_doorstep", (dx, -1.92, 0.075), (1.0, 0.36, 0.15), m["mudo"], 0.04)
    t = 0.24
    parts = [((-W_ / 2 + dx - 0.45) / 2, dx - 0.45 + W_ / 2, z0, zw), ((dx + 0.45 + wx - 0.46) / 2, wx - 0.46 - dx - 0.45, z0, zw), ((wx + 0.46 + W_ / 2) / 2, W_ / 2 - wx - 0.46, z0, zw), (dx, 0.92, z0 + 1.76, zw), (wx, 0.94, z0, z0 + 0.86), (wx, 0.94, z0 + 1.68, zw)]
    for cx, sx, a, b in parts:
        V.box("b_wall", (cx, 0.12, (a + b) / 2), (sx + 0.004, t, b - a), m["mudo"], 0.012)
    for s in (-1, 1):
        V.box("b_wall", (s * (W_ / 2 - 0.12), dp / 2, (z0 + zw) / 2), (t, dp, zw - z0), m["mudo"], 0.03)
    V.box("b_wall", (0, dp - 0.12, (z0 + zw) / 2), (W_, t, zw - z0), m["mudo"], 0.03)
    dark = D.mat("b_in", (0.02, 0.014, 0.010), 1.0)
    V.box("b_dark", (0, 0.42, 1.2), (W_ - 0.6, 0.02, 2.0), dark, 0.0)
    for k in range(4):
        V.box("b_odoor", (dx - 0.315 + 0.21 * k, 0.10, z0 + 0.88), (0.204, 0.045, 1.74), m["plank"], 0.005)
    for zz in (0.36, 1.40):
        V.box("b_odoorb", (dx, 0.066, z0 + zz), (0.80, 0.028, 0.09), m["wood"], 0.005)
    for s in (-1, 1):
        V.box("b_oframe", (dx + s * 0.455, 0.02, z0 + 0.89), (0.09, 0.10, 1.80), m["wood"], 0.008)
        V.box("b_oframe", (wx + s * 0.455, 0.02, z0 + 1.27), (0.07, 0.10, 0.88), m["wood"], 0.008)
        V.box("b_oshut", (wx + s * 0.70, -0.045, z0 + 1.27), (0.42, 0.030, 0.84), m["plank"], 0.006, (0, 0, s * 0.10))
    V.box("b_oframe", (dx, 0.02, z0 + 1.80), (1.02, 0.11, 0.09), m["wood"], 0.008)
    for zz in (0.84, 1.70):
        V.box("b_oframe", (wx, 0.02, z0 + zz), (1.0, 0.11, 0.07), m["wood"], 0.008)
    for k in range(7):
        x = wx - 0.36 + 0.12 * k
        D.tube("b_obar", [Vector((x, 0.03, z0 + 0.86)), Vector((x, 0.03, z0 + 1.27)), Vector((x, 0.03, z0 + 1.69))], 0.012, m["wood"], None)
    alpona((-0.10, -0.004, z0 + 1.22), 0.30, m), alpona((2.05, -0.004, z0 + 1.15), 0.36, m), alpona((-2.12, -0.004, z0 + 1.15), 0.36, m)
    px = (-2.60, -1.74, 0.16, 2.60)
    for x in px:
        D.tube("b_post", [Vector((x, -1.42, z0 - 0.02)), Vector((x + 0.01, -1.42, 1.2)), Vector((x, -1.42, 2.02))], 0.044, m["bam"], None)
        for z in (0.62, 0.98, 1.36, 1.72):
            torus("b_node", 0.045, 0.006, z, m["bam"], None, 1.0).location = (x, -1.42, 0)
    D.tube("b_beam", [Vector((-2.95, -1.42, 2.05)), Vector((0, -1.42, 2.08)), Vector((2.95, -1.42, 2.05))], 0.045, m["bam"], None)
    roof(out, W_, -1.45, dp, zw + 0.02, 1.35, 0.42, 0.40, rng)
    lan = lantern(m, "outlamp", (-0.20, -1.42, 1.60), "outlampl", sc, True)
    D.tube("l_rope", [Vector((-0.20, -1.42, 1.94)), Vector((-0.20, -1.42, 1.99)), Vector((-0.20, -1.42, 2.06))], 0.004, m["jute"], None)
    # things on the porch and in the yard
    pot = lambda x, y, z, s: D.loft("b_pot", [[(x + C(a) * r * s, y + S(a) * r * s, z + q * s) for a in [2 * math.pi * i / 30 for i in range(30)]] for q, r in ((0.0, 0.07), (0.02, 0.11), (0.12, 0.175), (0.20, 0.165), (0.27, 0.09), (0.30, 0.075), (0.325, 0.10), (0.33, 0.092), (0.30, 0.066))], m["clay"], None)    # noqa: E731
    pot(2.18, -0.42, z0, 1.0), pot(1.82, -0.36, z0, 0.75), pot(-2.35, -0.45, z0, 0.9)
    hx, hy = 5.6, 1.2                                           # the haystack
    D.loft("b_hay", [[(hx + C(a) * r * (1 + 0.05 * noise.noise((C(a) * 3, S(a) * 3, z))), hy + S(a) * r * (1 + 0.05 * noise.noise((C(a) * 3, S(a) * 3, z + 5))), z) for a in [2 * math.pi * i / 70 for i in range(70)]] for z, r in ((0, 1.0), (0.5, 1.22), (1.2, 1.36), (1.6, 1.30), (2.2, 0.95), (2.8, 0.45), (3.1, 0.05))], out["thatch"], None)
    D.tube("b_haypole", [Vector((hx, hy, 2.9)), Vector((hx, hy, 3.3)), Vector((hx + 0.02, hy, 3.75))], 0.035, m["bam"], None)
    # plants
    lf = W._translucent(hz(D.mat("b_leaf", (0.070, 0.145, 0.040), 0.55, (0.040, 0.095, 0.028), 3, 0.2)))
    fr = hz(D.mat("b_frond", (0.052, 0.098, 0.034), 0.60, (0.030, 0.064, 0.022), 2, 0.1))
    tk = hz(D.mat("b_trunk", (0.175, 0.150, 0.120), 0.95, (0.100, 0.085, 0.068), 5, 0.7))
    st_ = hz(D.mat("b_stem", (0.105, 0.130, 0.055), 0.65, (0.090, 0.075, 0.040), 5, 0.3))
    PM = [palm_mesh(random.Random(40 + k), (tk, fr), h, ln) for k, (h, ln) in enumerate(((8.2, 1.3), (9.6, 0.5), (7.0, 1.9)))]
    BM = [banana_mesh(random.Random(60 + k), (st_, lf), h) for k, h in enumerate((2.3, 1.9, 2.7))]
    for k, x, y, s, a in ((0, -4.6, -4.2, 1.0, 2.6), (1, 4.9, -3.4, 1.0, 0.4), (2, -7.8, 2.6, 1.1, 5.9), (1, 7.9, 4.2, 1.15, 3.0), (0, 2.9, 7.0, 1.2, 1.1), (1, -3.6, 6.8, 1.1, 4.0), (2, 11.5, 0.5, 1.1, 2.2), (0, -12.5, -1.0, 1.1, 0.7),
                          (0, -8.6, -25.8, 1.0, 5.6), (1, -4.4, -28.0, 1.05, 1.0), (2, 6.2, -26.2, 1.0, 3.5), (0, 10.4, -28.5, 1.1, 0.2), (1, 1.9, -30.5, 1.15, 2.0), (2, -14.5, -22.0, 1.1, 0.3), (1, 15.5, -20.5, 1.1, 4.2), (0, -1.6, -34.0, 1.1, 3.0),
                          (1, 17.0, -9.0, 1.1, 1.4), (2, -17.0, -10.0, 1.1, 5.0)):
        D.put(PM[k], x, y, float(ground(x, y)) - 0.05, s, a).name = "b_palm"
    for k, x, y, s, a in ((0, -3.9, -1.9, 1.0, 0.4), (1, -4.5, -1.2, 1.0, 2.0), (2, 3.9, 0.2, 1.0, 1.0), (1, 3.7, -0.9, 0.9, 3.4), (0, -5.3, -2.6, 0.9, 4.1), (2, -5.6, 1.0, 1.05, 5.0), (0, 6.9, -2.5, 1.1, 2.2), (1, 6.2, -3.3, 1.0, 0.1),
                          (2, -3.3, -24.9, 1.0, 1.6), (0, -4.2, -25.6, 1.1, 0.6), (1, 3.6, -25.0, 1.1, 2.8), (2, 4.5, -25.9, 1.0, 4.4), (0, 8.3, -24.4, 1.0, 5.0), (2, -11.0, -24.0, 1.1, 0.9), (1, -7.2, -25.0, 1.0, 3.0)):
        D.put(BM[k], x, y, float(ground(x, y)) - 0.03, s, a).name = "b_banana"
    gm = [hz(D.mat(f"b_grass{k}", c, 0.8, tuple(q * 0.55 for q in c), 3)) for k, c in enumerate(((0.070, 0.110, 0.036), (0.115, 0.125, 0.050)))]
    T = [D.tuft(random.Random(80 + k), gm[k % 2], 34, (0.42, 0.30, 0.55)[k], 0.5) for k in range(3)]
    lots = [[] for _ in T]
    for _ in range(9000):
        x, y = rng.gauss(0, 10), rng.uniform(-30, 9)
        z = float(ground(x, y))
        if z < WATER - 0.03 or (abs(x) < 3.6 and -7.0 < y < 5) or (abs(x) < 1.75 and y > -10.5) or (abs(x) < 3.1 and y > 0) or math.hypot(x - hx, y - hy) < 1.4:
            continue
        near = z < -0.12
        if not near and rng.random() < 0.55:
            continue
        lots[2 if near and rng.random() < 0.6 else rng.randrange(2)].append((x, y, z - 0.02, rng.uniform(0.6, 1.25), rng.uniform(0, 6.28)))
    for k, (me, sp) in enumerate(zip(T, lots)):
        W.scatter(f"b_grassf{k}", me, sp)
    pads(m, rng, hz)
    # a wall of trees at the edge of the world
    tr = hz(D.mat("b_far", (0.030, 0.052, 0.026), 1.0, (0.018, 0.034, 0.018), 0.4), 0.020, 0.90)
    for yy, sgn in ((-40, 1), (20, -1)):
        V.grid("b_treeline", 420, 16, lambda u, v, yy=yy: (-60 + 120 * u, yy + 0 * u + 1.5 * np.sin(u * 90) * (1 - v), v * (3.4 + 1.6 * V.nz(u * 100, 0 * u + yy, 0.10) + 1.3 * np.abs(V.nz(u * 100, 0 * u + yy, 0.45, 3)) + 0.5 * V.nz(u * 100, v * 3, 1.7, 5)) - 0.3), tr)
    return dict(w4=w4, lamp=lan, door=(dx, 0.0, z0), window=(wx, 0.0, z0 + 1.27), z0=z0)


def pads(m, rng, hz):
    """Lily pads, a few flowers, floating hyacinth."""
    pm = [hz(D.mat(f"b_pad{k}", c, 0.35, tuple(q * 0.6 for q in c), 6, 0.2)) for k, c in enumerate(((0.050, 0.105, 0.040), (0.075, 0.115, 0.038)))]
    pk = hz(D.mat("b_lily", (0.62, 0.42, 0.46), 0.6, (0.52, 0.26, 0.33), 8))
    spots = [(1.62, -9.75, 0.19)]
    for cx, cy, n, sp in ((3.6, -10.5, 34, 1.0), (-3.8, -11.5, 40, 1.2), (6.8, -15, 40, 1.6), (-7.0, -17, 44, 1.8), (2.2, -21.0, 34, 1.5), (-2.4, -20, 14, 1.0), (2.1, -9.9, 10, 0.4)):
        for _ in range(n):
            spots.append((rng.gauss(cx, sp), rng.gauss(cy, sp * 0.7), rng.uniform(0.09, 0.20)))
    keep = []
    for x, y, r in spots:
        if float(ground(x, y)) < WATER - 0.08 and all(math.hypot(x - a, y - b) > (r + c) * 0.98 for a, b, c in keep):
            keep.append((x, y, r))
    bm = bmesh.new()
    for x, y, r in keep:
        a0 = rng.uniform(0, 6.28) if (x, y, r) != keep[0] else 2.0
        c = bm.verts.new((x, y, WATER + 0.006))
        rows = [[bm.verts.new((x + C(a0 + 0.16 + (6.283 - 0.32) * i / 22) * r * q, y + S(a0 + 0.16 + (6.283 - 0.32) * i / 22) * r * q, WATER + z)) for i in range(23)] for q, z in ((0.5, 0.007), (0.92, 0.009), (1.0, 0.022))]
        for i in range(22):
            bm.faces.new((c, rows[0][i], rows[0][i + 1]))
            for p, q in zip(rows, rows[1:]):
                bm.faces.new((p[i], q[i], q[i + 1], p[i + 1]))
    D.obj("b_pads", bm, pm[0])
    bm = bmesh.new()
    for x, y, r in keep[1:]:
        if rng.random() > 0.16:
            continue
        x, y = x + r * 0.9, y + 0.05
        for ly, (n, L, el) in enumerate(((9, 0.105, 0.55), (8, 0.095, 0.95), (6, 0.075, 1.30))):
            for k in range(n):
                a = 2 * math.pi * k / n + ly * 0.35
                d, s = Vector((C(a) * C(el), S(a) * C(el), S(el))), Vector((-S(a), C(a), 0))
                p = Vector((x, y, WATER + 0.02))
                bm.faces.new([bm.verts.new(q) for q in (p, p + d * L * 0.45 + s * L * 0.17, p + d * L, p + d * L * 0.45 - s * L * 0.17)])
    D.obj("b_lilies", bm, pk, None, shade=False)


def frog(m):
    """A small bullfrog on a lily pad. Returns the parts that move: root, throat."""
    r = H.empty("frog")

    def ball(nm, at, s, q, par=r):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1, location=at)
        o = bpy.context.object
        o.name, o.scale, o.parent = nm, s, par
        o.data.materials.append(q)
        o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
        return o
    ball("f_body", (0, 0.012, 0.030), (0.027, 0.038, 0.021), m["frog"]).rotation_euler = (0.42, 0, 0)
    ball("f_head", (0, -0.022, 0.044), (0.024, 0.022, 0.0135), m["frog"])
    ball("f_belly", (0, -0.008, 0.024), (0.0225, 0.026, 0.016), m["frogb"])
    th = ball("f_throat", (0, -0.026, 0.033), (0.017, 0.014, 0.011), m["frogb"])
    for s in (-1, 1):
        ball("f_eyeb", (s * 0.0155, -0.022, 0.0560), (0.0072, 0.0072, 0.0070), m["frog"])
        ball("f_eye", (s * 0.0190, -0.0245, 0.0568), (0.0052, 0.0052, 0.0054), m["gold"])
        ball("f_pup", (s * 0.0222, -0.0268, 0.0570), (0.0030, 0.0026, 0.0022), m["dark"])
        D.tube("f_hind", [Vector((s * 0.018, 0.034, 0.020)), Vector((s * 0.040, 0.012, 0.026)), Vector((s * 0.036, 0.040, 0.008)), Vector((s * 0.052, 0.014, 0.004))], 0.0075, m["frog"], r)
        D.tube("f_fore", [Vector((s * 0.020, -0.016, 0.026)), Vector((s * 0.031, -0.018, 0.014)), Vector((s * 0.029, -0.034, 0.003))], 0.0050, m["frog"], r)
        for k in range(3):
            D.tube("f_toe", [Vector((s * 0.029, -0.034, 0.003)), Vector((s * 0.029 + 0.004 * (k - 1), -0.042, 0.003)), Vector((s * 0.029 + 0.007 * (k - 1), -0.047, 0.002))], 0.0017, m["frog"], r)
    return r, th


def mistcards(rng):
    """Low mist lying over the pond: soft sheets that drift. Returns the sockets that move them."""
    out = []
    for k, (y, h, st) in enumerate(((-11.5, 1.1, 0.05), (-15.5, 1.7, 0.08), (-20.5, 2.4, 0.11), (-25.5, 3.2, 0.12))):
        m = bpy.data.materials.new(f"mist{k}")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        N, ln = (lambda q: nt.nodes.new(q)), nt.links.new
        co, sx, mp, no, mr, up, dn, m1, m2, m3, tr, em, ad, ou = (N(q) for q in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeMapRange", "ShaderNodeMapRange", "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath",
                                                                       "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeAddShader", "ShaderNodeOutputMaterial"))
        mp.inputs["Scale"].default_value = (0.16, 1.0, 0.62)
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.3, 4
        for q in (mr, up, dn):
            q.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.34, 0.72
        up.inputs["From Min"].default_value, up.inputs["From Max"].default_value = 0.0, 0.22 * h
        dn.inputs["From Min"].default_value, dn.inputs["From Max"].default_value, dn.inputs["To Min"].default_value, dn.inputs["To Max"].default_value = 0.25 * h, h, 1.0, 0.0
        for q in (m1, m2, m3):
            q.operation = "MULTIPLY"
        m3.inputs[1].default_value = st
        ln(co.outputs["Object"], sx.inputs[0]), ln(co.outputs["Object"], mp.inputs["Vector"]), ln(mp.outputs[0], no.inputs["Vector"]), ln(no.outputs["Fac"], mr.inputs["Value"])
        ln(sx.outputs["Z"], up.inputs["Value"]), ln(sx.outputs["Z"], dn.inputs["Value"]), ln(up.outputs[0], m1.inputs[0]), ln(dn.outputs[0], m1.inputs[1]), ln(m1.outputs[0], m2.inputs[0]), ln(mr.outputs[0], m2.inputs[1]), ln(m2.outputs[0], m3.inputs[0])
        ln(m3.outputs[0], em.inputs["Strength"]), ln(tr.outputs[0], ad.inputs[0]), ln(em.outputs[0], ad.inputs[1]), ln(ad.outputs[0], ou.inputs["Surface"])
        em.inputs["Color"].default_value = (0.62, 1.0, 0.82, 1)
        o = V.grid("b_mist", 2, 2, lambda u, v, h=h: (-30 + 60 * u, 0 * u, h * v), m)
        o.location = (0, y, WATER)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        out.append((mp.inputs["Location"], 0.05 + 0.02 * k, m3.inputs[1], st))
    return out


def fireflies(n, rng):
    fm, b = V.emit("fly", (0.70, 1.0, 0.25), 0.0)
    out = []
    for k in range(n):
        q = fm.copy()
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.012, location=(0, -400, 0))
        o = bpy.context.object
        o.name = "fly"
        o.data.materials.append(q)
        out.append((o, q.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], (rng.uniform(-6, 6), rng.uniform(-24, -3), rng.uniform(0.3, 2.2)), rng.uniform(0, 6.28), rng.uniform(0.5, 1.1)))
    return out


def ring_wave():
    """A ripple spreading on the pond: a flat ring that catches the moon."""
    m = D.mat("b_ripple", (0.10, 0.17, 0.15), 0.05, (0.10, 0.17, 0.15), 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 1.0
    out = []
    for k in range(3):
        o = torus("b_ring", 1.0, 0.010, 0.0, m, None, 1.0)
        out.append(o)
    return out


# ---------------------------------------------------------------- the room
def netmat():
    m = bpy.data.materials.new("r_net")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = lambda k: nt.nodes.new(k)    # noqa: E731
    lw, mr, tr, di, tl, ad, mx, ou = N("ShaderNodeLayerWeight"), N("ShaderNodeMapRange"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeBsdfDiffuse"), N("ShaderNodeBsdfTranslucent"), N("ShaderNodeMixShader"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial")
    lw.inputs["Blend"].default_value = 0.45
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.05, 0.95, 0.20, 0.72
    di.inputs[0].default_value = tl.inputs[0].default_value = (0.60, 0.62, 0.56, 1)
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"]), nt.links.new(mr.outputs[0], mx.inputs["Fac"]), nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(di.outputs[0], ad.inputs[1]), nt.links.new(tl.outputs[0], ad.inputs[2]), nt.links.new(ad.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], ou.inputs["Surface"])
    return m


def net(name, x0, x1, y0, y1, z0, z1, m, jute, wall, skip=()):
    """A mosquito net hung from four strings: a sagging top and four folded sides. Returns the sides by letter."""
    cx, cy, out = (x0 + x1) / 2, (y0 + y1) / 2, {}
    top = lambda x, y: z1 - 0.050 * np.cos((x - cx) / (x1 - x0) * np.pi) * np.cos((y - cy) / (y1 - y0) * np.pi)    # noqa: E731
    out["t"] = V.grid(name + "_top", 30, 40, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, top(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v)), m)

    def side(k, a, b, nx, ny):
        L = math.hypot(b[0] - a[0], b[1] - a[1])

        def f(u, v):
            d = (1 - v) ** 0.8
            w = (0.004 + 0.020 * d) * np.sin(u * L * 34 + 2.0 * V.nz(u * 5, v * 1.5, 1.0, k)) + 0.030 * d * V.nz(u * 4, v * 2, 1.0, k + 9) + 0.020 * d
            return a[0] + (b[0] - a[0]) * u + nx * w, a[1] + (b[1] - a[1]) * u + ny * w, z0 + (z1 - z0) * v - 0.012 * np.sin(np.pi * u) * v
        return V.grid(name + "_" + "nswe"[k], 150, 26, f, m)
    for k, (a, b, nx, ny) in enumerate((((x0, y1), (x1, y1), 0, 1), ((x0, y0), (x1, y0), 0, -1), ((x0, y0), (x0, y1), -1, 0), ((x1, y0), (x1, y1), 1, 0))):
        if "nswe"[k] not in skip:
            out["nswe"[k]] = side(k, a, b, nx, ny)
    for x, sx in ((x0, -1), (x1, 1)):
        for y, sy in ((y0, -1), (y1, 1)):
            D.tube("r_string", [Vector((x, y, z1)), Vector((x + sx * 0.10, y + sy * 0.08, z1 + 0.16)), Vector((x + sx * 0.20, y + sy * 0.16, z1 + 0.34))], 0.0022, jute, None)
    return out


def bed(name, x0, x1, y0, y1, top, m, rng, tossed=False):
    """A low wooden bed: turned legs, a thin mattress, a white sheet; tossed: the blanket thrown back."""
    for x in (x0 + 0.06, x1 - 0.06):
        for y in (y0 + 0.06, y1 - 0.06):
            D.loft("r_leg", [[(x + C(a) * r, y + S(a) * r, z) for a in [2 * math.pi * i / 24 for i in range(24)]] for z, r in ((0.0, 0.032), (0.04, 0.040), (0.09, 0.026), (0.16, 0.042), (0.24, 0.028), (top - 0.14, 0.045), (top - 0.06, 0.045))], m["wood"], None)
    for x in (x0 + 0.03, x1 - 0.03):
        V.box("r_rail", (x, (y0 + y1) / 2, top - 0.10), (0.05, y1 - y0, 0.11), m["wood"], 0.008)
    for y in (y0 + 0.03, y1 - 0.03):
        V.box("r_rail", ((x0 + x1) / 2, y, top - 0.10), (x1 - x0, 0.05, 0.11), m["wood"], 0.008)
    V.grid("r_sheet", 90, 130, lambda u, v: (lambda x, y, e: (x, y, top + 0.012 + 0.005 * np.sin(x * 31 + 4 * np.sin(y * 6)) * np.sin(y * 9) + 0.010 * V.nz(x, y, 4, 2) - 0.09 * np.clip(e, 0, 1) ** 2))(
        x0 - 0.01 + (x1 - x0 + 0.02) * u, y0 - 0.01 + (y1 - y0 + 0.02) * v, np.maximum(np.abs(u - 0.5) * 2 - 0.93, np.abs(v - 0.5) * 2 - 0.95) / 0.07), m["sheet"])
    V.box("r_matt", ((x0 + x1) / 2, (y0 + y1) / 2, top - 0.045), (x1 - x0 - 0.03, y1 - y0 - 0.03, 0.09), m["sheet"], 0.03)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1, location=((x0 + x1) / 2, y0 + 0.22, top + 0.065))
    o = bpy.context.object
    o.name, o.scale = "r_pillow", (0.26, 0.15, 0.065)
    o.data.materials.append(m["red"] if tossed else m["sheet"])


def room(X, rng, sc, m):
    """4.6 x 4.8 m of mud wall. Beds on the near side (-Y), window and door in the far wall (+Y), the night behind it."""
    x0, x1, y0, y1, zw = -2.3, 2.3, -2.6, 2.2, 2.20
    wx, wz0, wz1, ww = -0.75, 0.70, 1.76, 0.54
    dx, dw, dh = 1.05, 0.43, 1.76
    B = lambda n, c, s, q, b=0.01, r=(0, 0, 0): V.box(n, (X + c[0], c[1], c[2]), s, q, b, r)    # noqa: E731
    V.grid("r_floor", 90, 90, lambda u, v: (X + x0 + 4.6 * u, y0 + 4.9 * v, 0.006 * V.nz(u * 9, v * 9, 0.8)), m["floor"])
    t, yc = 0.26, y1 + 0.13
    for a, b, c, d in ((x0 - 0.3, wx - ww, 0, zw), (wx + ww, dx - dw, 0, zw), (dx + dw, x1 + 0.3, 0, zw), (wx - ww, wx + ww, 0, wz0), (wx - ww, wx + ww, wz1, zw), (dx - dw, dx + dw, dh, zw)):
        B("r_wall", ((a + b) / 2, yc, (c + d) / 2), (b - a + 0.004, t, d - c + 0.004), m["mud"], 0.004)
    B("r_wall", (x0 - 0.13, -0.2, zw / 2 + 0.6), (0.26, 5.2, zw + 1.2), m["mud"], 0.01), B("r_wall", (x1 + 0.13, -0.2, zw / 2 + 0.6), (0.26, 5.2, zw + 1.2), m["mud"], 0.01), B("r_wall", (0, y0 - 0.13, zw / 2 + 0.6), (5.2, 0.26, zw + 1.2), m["mud"], 0.01)
    sh = D.mat("r_shell", (0.02, 0.018, 0.014), 1.0)            # nothing leaks in through the roof
    for s in (-1, 1):
        V.grid("r_thatch", 60, 40, lambda u, v, s=s: (X - 2.7 + 5.4 * u, -0.2 + s * 2.75 * v, 3.35 - 1.30 * v + 0.020 * V.nz(u * 60, v * 30, 0.9)), m["straw"])
        V.grid("r_shell", 2, 2, lambda u, v, s=s: (X - 2.9 + 5.8 * u, -0.2 + s * 2.95 * v, 3.45 - 1.30 * v), sh)
        for k in range(9):
            x = X - 2.1 + 0.525 * k
            D.tube("r_rafter", [Vector((x, -0.2, 3.27)), Vector((x + 0.01, -0.2 + s * 1.3, 2.655)), Vector((x, -0.2 + s * 2.45, 2.11))], 0.030, m["bam"], None)
        for v in (0.25, 0.5, 0.75):
            D.tube("r_purlin", [Vector((X - 2.3, -0.2 + s * 2.75 * v, 3.33 - 1.30 * v)), Vector((X, -0.2 + s * 2.75 * v, 3.325 - 1.30 * v)), Vector((X + 2.3, -0.2 + s * 2.75 * v, 3.33 - 1.30 * v))], 0.016, m["bam"], None)
    for a in (-3.0, 3.0):
        B("r_shell", (a, -0.2, 2.6), (0.1, 6.0, 2.4), sh, 0.0)
    B("r_shell", (0, y1 + 0.30, 2.52), (6.2, 0.06, 0.62), sh, 0.0)
    # the window: frame, seven bars, shutters folded back
    for s in (-1, 1):
        B("r_wframe", (wx + s * (ww + 0.01), y1 + 0.02, (wz0 + wz1) / 2), (0.07, 0.10, wz1 - wz0 + 0.10), m["wood"], 0.008)
        q = wx + s * (ww + 0.235)
        for k in range(3):
            B("r_shut", (q + (k - 1) * 0.132, y1 - 0.036, (wz0 + wz1) / 2), (0.128, 0.024, wz1 - wz0 + 0.02), m["plank"], 0.004)
        for zz in (wz0 + 0.12, wz1 - 0.12):
            B("r_shutb", (q, y1 - 0.056, zz), (0.37, 0.018, 0.055), m["wood"], 0.004)
    for zz in (wz0 - 0.01, wz1 + 0.01):
        B("r_wframe", (wx, y1 + 0.02, zz), (2 * ww + 0.10, 0.11, 0.06), m["wood"], 0.008)
    for k in range(8):
        x = X + wx - 0.4725 + 0.135 * k
        D.tube("r_bar", [Vector((x, y1 + 0.045, wz0)), Vector((x, y1 + 0.045, (wz0 + wz1) / 2)), Vector((x, y1 + 0.045, wz1))], 0.0125, m["wood"], None)
    # the door: two leaves of old planks with the night between them, a wooden bolt
    k = 0
    for s in (-1, 1):
        for q, w in ((0.085, 0.150), (0.243, 0.152), (0.375, 0.098)):
            B("r_door", (dx + s * (q + 0.004), y1 + 0.045 + rng.uniform(-0.002, 0.002), dh / 2 + 0.018), (w, 0.040, dh - 0.036), m["plank"], 0.004)
            k += 1
        for zz in (0.30, 1.42):
            B("r_doorb", (dx + s * 0.217, y1 + 0.012, zz), (0.40, 0.026, 0.095), m["wood"], 0.005)
        B("r_dframe", (dx + s * (dw + 0.022), y1 + 0.01, dh / 2 + 0.01), (0.085, 0.10, dh + 0.06), m["wood"], 0.008)
    B("r_dframe", (dx, y1 + 0.01, dh + 0.03), (2 * dw + 0.12, 0.11, 0.09), m["wood"], 0.008)
    bz = 0.98
    B("r_bolt", (dx + 0.02, y1 - 0.020, bz), (0.50, 0.042, 0.058), m["bam"], 0.010)
    for q in (-0.30, -0.10, 0.16):
        B("r_bracket", (dx + q * 0.72, y1 - 0.004, bz), (0.040, 0.086, 0.105), m["wood"], 0.006)
    # hanging jute nets with pots, a trunk, a water jar, a brass plate, a palm fan, a painted flower
    alp = alpona((X + 0.15, y1 - 0.003, 1.34), 0.20, m)
    alp.rotation_euler = (0, 0, 0)
    pot = lambda x, y, z, s, q: D.loft("r_pot", [[(X + x + C(a) * r * s, y + S(a) * r * s, z + h * s) for a in [2 * math.pi * i / 36 for i in range(36)]] for h, r in ((0.0, 0.07), (0.02, 0.11), (0.12, 0.175), (0.20, 0.165), (0.27, 0.09), (0.30, 0.075), (0.325, 0.10), (0.33, 0.092), (0.30, 0.066))], q, None)    # noqa: E731
    pot(-1.95, 1.80, 0.0, 1.05, m["clay"]), pot(-1.60, 1.93, 0.0, 0.72, m["brass"])
    for x, y, z in ((-2.00, 1.55, 1.42), (2.02, 0.35, 1.50)):
        pot(x, y, z, 0.62, m["clay"])
        for k in range(4):
            a = k * math.pi / 2 + 0.6
            D.tube("r_shika", [Vector((X + x, y, z + 0.95)), Vector((X + x + C(a) * 0.055, y + S(a) * 0.055, z + 0.40)), Vector((X + x + C(a) * 0.116, y + S(a) * 0.116, z + 0.12)), Vector((X + x + C(a) * 0.05, y + S(a) * 0.05, z - 0.012)), Vector((X + x, y, z - 0.03))], 0.0055, m["jute"], None)
        D.tube("r_shika", [Vector((X + x, y, z + 0.94)), Vector((X + x, y, z + 1.0)), Vector((X + x, y, z + 1.12))], 0.007, m["jute"], None)
    tin = D.mat("r_tin", (0.060, 0.100, 0.088), 0.60, (0.075, 0.085, 0.064), 9, 0.3)
    B("r_trunk", (0.16, 1.88, 0.185), (0.62, 0.40, 0.33), tin, 0.015), B("r_trunkl", (0.16, 1.88, 0.365), (0.64, 0.42, 0.045), tin, 0.012), B("r_hasp", (0.16, 1.676, 0.31), (0.06, 0.012, 0.09), m["brass"], 0.003)
    fan = []
    for j in range(2):
        fan.append([(X + 0.20 + C(a) * r, y1 - 0.030 - 0.004 * (i % 2), 1.42 + S(a) * r) for i, a in enumerate([math.radians(-40 + 260 * i / 40) for i in range(41)]) for r in ((0.035, 0.170)[j],)])
    D.loft("r_fan", fan, m["straw"], None, cap=False, closed=False)
    D.tube("r_fanh", [Vector((X + 0.20, y1 - 0.030, 1.44)), Vector((X + 0.20, y1 - 0.030, 1.30)), Vector((X + 0.205, y1 - 0.030, 1.13))], 0.008, m["bam"], None)
    # the beds
    bed("a", X - 1.62, X - 0.42, -2.42, -0.36, 0.46, m, rng)
    bed("b", X + 0.60, X + 1.68, -2.36, -0.32, 0.46, m, rng, True)
    nm = netmat()
    mine = net("r_neta", X - 1.60, X - 0.44, -2.40, -0.38, 0.40, 1.86, nm, m["jute"], None)
    hers = net("r_netb", X + 0.62, X + 1.66, -2.34, -0.34, 0.40, 1.82, nm, m["jute"], None)
    # her net gathered to one side, for when the bed is empty
    def bunch(u, v):
        q = np.abs(v - 0.42) ** 1.2 * 1.5
        yy = -2.30 + (0.10 + 0.55 * np.clip(q, 0, 1)) * u
        return X + 0.60 - 0.030 * np.sin(u * 46) * (0.35 + q) - 0.05 * np.sin(np.pi * v), yy + 0.02 * np.sin(v * 7), 0.44 + 1.38 * v
    gath = V.grid("r_bunch", 160, 40, bunch, nm)
    kantha = [D.mat(f"r_kantha{k}", c, 0.97, tuple(q * 0.7 for q in c), 30, 0.4) for k, c in enumerate(((0.040, 0.115, 0.105), (0.40, 0.37, 0.30), (0.270, 0.030, 0.030)))]

    def blanket(u, v, flat):
        """flat: over a sleeper. Otherwise thrown back in folds."""
        q = (u - 0.5) * 2
        if flat:
            x, y = X + 1.14 + q * 0.50, -0.42 - 1.42 * (1 - v)
            body = 0.17 * np.exp(-((q - 0.05) / 0.42) ** 2) * (0.75 + 0.25 * np.sin(v * 4.2 + 0.6)) * ss((1 - v) / 0.12) + 0.05 * np.exp(-((q - 0.10) / 0.22) ** 2) * np.exp(-((v - 0.90) / 0.06) ** 2)
            return x, y, 0.49 + body + 0.008 * np.sin(y * 21 + 5 * q) * np.cos(q * 6) + 0.012 * V.nz(x, y, 4, 7)
        k = 0.45 + 0.16 * np.sin(v * 5)
        x = X + 1.52 + (q * k - 0.02) * 0.62
        y = -0.46 - 1.02 * (1 - v) + 0.07 * np.sin(q * 3)
        return np.minimum(x, X + 1.655), y, 0.50 + 0.050 * np.abs(np.sin(q * 7 + 2.2 * np.sin(v * 5))) + 0.055 * np.abs(np.sin(q * 3.1 + v * 9)) * (1 - 0.3 * v) + 0.02 * V.nz(q * 3, v * 5, 1, 5)
    bl = []
    for nme, fl in (("r_blanket", True), ("r_thrown", False)):
        o = V.grid(nme, 120, 170, lambda u, v, fl=fl: blanket(u, v, fl), kantha[0])
        o.data.materials.append(kantha[1]), o.data.materials.append(kantha[2])
        for p in o.data.polygons:                              # rows of running stitch
            i, j = p.index % 119, p.index // 119
            e = min(i, 118 - i, j, 168 - j)
            p.material_index = 2 if e < 5 else 1 if (j % 8 == 0 and i % 4 < 2) or e == 6 else 0
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.010
        bl.append(o)
    lan = lantern(m, "inlamp", (X + 0.02, 0.92, 0.0), "inlampl", sc)
    # the night behind the wall: glowing mist, a yard, a few leaves
    bk = bpy.data.materials.new("r_night")
    bk.use_nodes = True
    nt = bk.node_tree
    nt.nodes.clear()
    co, vl, mr, rp, em, ou = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeVectorMath", "ShaderNodeMapRange", "ShaderNodeValToRGB", "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
    vl.operation = "LENGTH"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 7.5
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (0.34, 0.50, 0.40, 1), 1.0, (0.020, 0.050, 0.044, 1)
    rp.color_ramp.elements.new(0.28).color = (0.125, 0.225, 0.180, 1)
    nt.links.new(co.outputs["Object"], vl.inputs[0]), nt.links.new(vl.outputs["Value"], mr.inputs["Value"]), nt.links.new(mr.outputs[0], rp.inputs[0]), nt.links.new(rp.outputs[0], em.inputs["Color"]), nt.links.new(em.outputs[0], ou.inputs["Surface"])
    o = V.grid("r_back", 2, 2, lambda u, v: (-14 + 28 * u, 0 * u, -6 + 14 * v), bk)
    o.location = (X - 1.6, y1 + 13.0, 3.1)
    o.visible_diffuse = o.visible_shadow = o.visible_glossy = False
    V.grid("r_yard", 30, 30, lambda u, v: (X - 9 + 18 * u, y1 + 0.26 + 13 * v, -0.30 + 0.02 * V.nz(u * 20, v * 20, 1)), m["earth"])
    lf = W._translucent(D.mat("r_leaf", (0.060, 0.125, 0.036), 0.55, (0.035, 0.082, 0.025), 3, 0.2))
    st_ = D.mat("r_stem", (0.100, 0.125, 0.052), 0.65, (0.085, 0.070, 0.038), 5, 0.3)
    bm_ = [banana_mesh(random.Random(160 + k), (st_, lf), h) for k, h in enumerate((2.4, 2.0))]
    for k, x, y, a in ((0, -4.6, 7.4, 0.6), (1, 3.4, 7.4, 2.0), (0, 3.4, 5.6, 4.0), (1, -6.0, 9.0, 3.0)):
        D.put(bm_[k], X + x, y1 + y - 2.2, -0.30, 1.0, a).name = "r_banana"

    def area(name, col, at, aim, size):
        li = bpy.data.lights.new(name, "AREA")
        li.color, li.size, li.energy = col, size, 0
        o = bpy.data.objects.new(name, li)
        o.location, o.rotation_euler = at, Vector(aim).to_track_quat("-Z", "Y").to_euler()
        o.visible_camera = False
        sc.collection.objects.link(o)
        return o
    fill = area("r_fill", (0.42, 0.72, 0.60), (X - 0.2, -0.6, 2.0), (0.1, 0.25, -1), 2.2)
    slit = area("r_slit", (0.55, 0.85, 0.72), (X, 0, 1), (0, 1, 0), 0.05)
    return dict(lamp=lan, mine=mine, hers=hers, bunch=gath, blankets=bl, fill=fill, slit=slit, window=(X + wx, y1, (wz0 + wz1) / 2), door=(X + dx, y1), bolt=(X + dx + 0.02, y1 - 0.041, bz))


def moth(m):
    r = H.empty("moth")
    wings = []
    for s in (-1, 1):
        w = H.empty("m_wingr", r)
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(p) for p in ((0, -0.004, 0), (s * 0.014, -0.010, 0), (s * 0.017, 0.0, 0), (s * 0.010, 0.009, 0), (0, 0.006, 0))])
        D.obj("m_wing", bm, m["white"], w, shade=False)
        wings.append(w)
    D.tube("m_body", [Vector((0, -0.007, 0)), Vector((0, 0, 0.0005)), Vector((0, 0.008, -0.001))], 0.0022, m["jute"], r)
    return r, wings

"""A wooden house in the mountains of the Dominican Republic after the rain, the mud in front of it, the forest path, the room, and the
Ciguapa: hair down to the ground, and her feet are on backwards."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import bengal as B
import birch as BI
import detail as D
import eire as E
import hag as H
import hunan as HU
import rider as R
import village as V
import wheat as W

C, S, PI, FAR = math.cos, math.sin, math.pi, B.FAR
AIR = 0.016
F = 0.42                                                        # height of the porch floor
RX, PX, CX = 40.0, 90.0, 150.0                                  # the room, the path, your cousin's house


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- materials
def _paint(name, col, under, scale=3.2, air=True):
    """Old house paint on boards: brush streaks along the board, chips where the wood shows."""
    m = D.mat(name, col, 0.62, tuple(q * 0.70 for q in col), scale, 0.12)
    nt = m.node_tree
    N, ln = nt.nodes.new, nt.links.new
    b = nt.nodes["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    mp, no, rp, mx = N("ShaderNodeMapping"), N("ShaderNodeTexNoise"), N("ShaderNodeMapRange"), N("ShaderNodeMix")
    ob = N("ShaderNodeObjectInfo")
    mp.inputs["Scale"].default_value = (9.0, 9.0, 1.6)
    no.noise_dimensions = "4D"
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 2.2, 9
    ln(tc.outputs["Object"], mp.inputs[0]), ln(mp.outputs[0], no.inputs["Vector"]), ln(ob.outputs["Random"], no.inputs["W"])
    rp.inputs["From Min"].default_value, rp.inputs["From Max"].default_value = 0.625, 0.655
    ln(no.outputs["Fac"], rp.inputs["Value"])
    mx.data_type = "RGBA"
    ln(rp.outputs["Result"], mx.inputs["Factor"]), ln(src, mx.inputs["A"])
    mx.inputs["B"].default_value = (*under, 1)
    ln(mx.outputs["Result"], b.inputs["Base Color"])
    return BI.air(m, AIR) if air else m


def _mud():
    """Wet red-brown earth: dull where it stands up, shining where it is low."""
    m = D.mat("c_mud", (0.235, 0.128, 0.076), 0.6, (0.150, 0.080, 0.050), 2.6, 0.0)
    nt = m.node_tree
    N, ln = nt.nodes.new, nt.links.new
    b = nt.nodes["Principled BSDF"]
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    prev = None
    for sc, det, st, ds in ((14.0, 4, 0.50, 0.010), (120.0, 3, 0.55, 0.0020)):
        no, bp = N("ShaderNodeTexNoise"), N("ShaderNodeBump")
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = sc, det
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = st, ds
        ln(tc.outputs["Object"], no.inputs["Vector"]), ln(no.outputs["Fac"], bp.inputs["Height"])
        if prev:
            ln(prev, bp.inputs["Normal"])
        prev = bp.outputs["Normal"]
    ln(prev, b.inputs["Normal"])
    no, mr = N("ShaderNodeTexNoise"), N("ShaderNodeMapRange")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 3.4, 5
    ln(tc.outputs["Object"], no.inputs["Vector"]), ln(no.outputs["Fac"], mr.inputs["Value"])
    for k, v in (("From Min", 0.38), ("From Max", 0.62), ("To Min", 0.22), ("To Max", 0.60)):
        mr.inputs[k].default_value = v
    ln(mr.outputs[0], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.42
    return BI.air(m, AIR)


def _zinc():
    m = D.mat("c_zinc", (0.300, 0.310, 0.310), 0.48, (0.215, 0.105, 0.055), 1.5, 0.05)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.6
    return BI.air(m, AIR)


def mats():
    out = lambda q, k=AIR, most=0.97: BI.air(q, k, most)    # noqa: E731
    wood = (0.105, 0.072, 0.048)
    m = R.mats({})
    m.update(
        mud=_mud(), zinc=_zinc(),
        teal=_paint("c_teal", (0.030, 0.330, 0.330), wood), coral=_paint("c_coral", (0.620, 0.120, 0.080), wood), cream=_paint("c_cream", (0.600, 0.520, 0.380), wood), mango=_paint("c_mango", (0.640, 0.300, 0.060), wood), sky=_paint("c_skyb", (0.100, 0.300, 0.480), wood),
        inner=_paint("c_inner", (0.075, 0.270, 0.255), wood, air=False), board=out(D.mat("c_board", (0.200, 0.135, 0.088), 0.55, (0.105, 0.068, 0.045), 7, 0.6)),
        wood=out(D.mat("c_wood", (0.150, 0.098, 0.062), 0.8, (0.076, 0.050, 0.034), 7, 0.6)), maho=D.mat("c_maho", (0.200, 0.070, 0.034), 0.36, (0.110, 0.036, 0.020), 9, 0.25),
        dark=D.mat("c_dark", (0.004, 0.004, 0.004), 1.0), cut=D.mat("c_cut", (0.012, 0.008, 0.007), 0.5),
        trunk=out(D.mat("c_trunk", (0.130, 0.098, 0.070), 0.95, (0.058, 0.046, 0.034), 9, 1.0)), leaf=out(D.mat("c_leaf", (0.040, 0.135, 0.040), 0.34, (0.020, 0.074, 0.028), 3.0, 0.2)), frond=out(D.mat("c_frond", (0.045, 0.120, 0.040), 0.60, (0.024, 0.068, 0.028), 3.0, 0.2)),
        fern=out(D.mat("c_fern", (0.050, 0.130, 0.034), 0.5, (0.026, 0.074, 0.024), 5, 0.1)), grass=out(D.mat("c_grass", (0.060, 0.125, 0.030), 0.6, (0.034, 0.075, 0.022), 5, 0.1)), hill=BI.air(D.mat("c_hill", (0.018, 0.050, 0.036), 1.0, (0.010, 0.028, 0.022), 0.25), 0.007, 0.94),
        moss=out(D.mat("c_moss", (0.052, 0.088, 0.030), 0.95, (0.026, 0.048, 0.020), 26, 0.8)), brown=D.mat("c_brown", (0.215, 0.108, 0.062), 0.42, (0.160, 0.076, 0.044), 30, 0.10), brownn=D.mat("c_brownn", (0.330, 0.190, 0.130), 0.32, (0.270, 0.150, 0.100), 30),
        mane=D.mat("c_mane", (0.010, 0.007, 0.006), 0.36, (0.020, 0.013, 0.010), 60), mane2=D.mat("c_mane2", (0.020, 0.013, 0.010), 0.34, (0.032, 0.020, 0.014), 60), mane3=D.mat("c_mane3", (0.038, 0.024, 0.017), 0.32, (0.056, 0.035, 0.024), 60), shift=D.mat("c_shift", (0.250, 0.150, 0.070), 0.95, (0.150, 0.086, 0.040), 14, 0.4), tin=D.mat("c_tin", (0.42, 0.40, 0.36), 0.35, (0.26, 0.14, 0.08), 18, 0.2),
        enamel=D.mat("c_enamel", (0.62, 0.63, 0.60), 0.22, (0.52, 0.53, 0.50), 20), rim=D.mat("c_rim", (0.040, 0.075, 0.270), 0.25), oil=D.mat("c_oil", (0.560, 0.105, 0.075), 0.28, (0.470, 0.075, 0.055), 4), iron=D.mat("b_iron", (0.045, 0.043, 0.042), 0.5, (0.095, 0.055, 0.035), 16, 0.3),
        water=None, wool=D.mat("c_sleeve", (0.200, 0.150, 0.050), 0.95, (0.150, 0.110, 0.036), 200, 0.15))
    for k in ("mane", "mane2", "mane3"):
        m[k].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.55
    for k in ("leaf", "frond", "fern"):
        m[k].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.30
    m["skin"] = m["brown"]
    w = bpy.data.materials.new("c_water")
    w.use_nodes = True
    b = w.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.030, 0.018, 0.012, 1), 0.035
    b.inputs["Specular IOR Level"].default_value = 0.9
    m["water"] = BI.air(w, AIR)
    m["step"] = D.mat("c_step", (0.055, 0.028, 0.017), 0.24, (0.034, 0.017, 0.011), 30, 0.3)
    m["step"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.6
    return m


# ---------------------------------------------------------------- footprints
def _sole(px, py, L=0.26, side=1):
    """How far a point is from a bare foot (toes toward +y); below 0 is inside."""
    d = np.full(px.shape, 9.0)
    k = L / 0.232
    for x, y, a, b in ((0.0, -0.078, 0.029, 0.036), (0.010 * side, -0.030, 0.021, 0.045), (0.006 * side, 0.018, 0.030, 0.040), (0.000, 0.050, 0.041, 0.030)):
        d = np.minimum(d, (np.hypot((px - x * k) / (a * k), (py - y * k) / (b * k)) - 1) * 0.9)
    for x, y, r in ((-0.0275, 0.1030, 0.0140), (-0.0070, 0.1110, 0.0095), (0.0100, 0.1060, 0.0088), (0.0250, 0.0965, 0.0082), (0.0385, 0.0830, 0.0074)):
        d = np.minimum(d, (np.hypot((px - x * side * k) / (r * k), (py - y * k) / (r * 1.25 * k)) - 1) * 0.42)
    return d


def _boot(px, py, L=0.29, side=1):
    """The sole of a boot with its bars."""
    k = L / 0.29
    a = np.minimum((np.hypot((px - 0.004 * side) / (0.049 * k), (py - 0.055 * k) / (0.092 * k)) - 1), (np.hypot(px / (0.037 * k), (py + 0.095 * k) / (0.050 * k)) - 1))
    bar = np.abs(((py / k) / 0.030) % 1.0 - 0.5) * 2                # 0 between the bars, 1 on them
    return a + np.where(a < -0.10, 0.42 * (bar < 0.42), 0.0)


def _paw(px, py, L=0.075, side=1):
    k = L / 0.075
    d = np.hypot(px / (0.024 * k), (py + 0.012 * k) / (0.019 * k)) - 1
    for x, y in ((-0.026, 0.012), (-0.010, 0.030), (0.010, 0.030), (0.026, 0.012)):
        d = np.minimum(d, (np.hypot((px - x * k) / (0.0090 * k), (py - y * k) / (0.0125 * k)) - 1) * 0.7)
    return d


KIND = dict(bare=(_sole, 0.26, 0.0230, 0.36), boot=(_boot, 0.29, 0.0200, 0.30), paw=(_paw, 0.080, 0.0150, 0.40))


def _press(d, depth, w=0.36):
    """Pushed in, with a small rim round it."""
    u = np.clip(d / w + 0.5, 0, 1)
    return -depth * (1 - u ** 2 * (3 - 2 * u)) + depth * 0.36 * np.exp(-((d - w * 0.95) / (w * 0.55)) ** 2)


def trail(pts, n, wide=0.085, start=1, kind="bare", heading=None, jitter=0.03, seed=2):
    """Prints evenly along a line of points. heading: the way the toes point (radians, 0 = +y, clockwise); None = along the line; "back" = against it."""
    r = random.Random(seed)
    P = np.array(pts, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    out = []
    for i in range(n):
        q = d[-1] * i / max(1, n - 1)
        x, y = np.interp(q, d, P[:, 0]), np.interp(q, d, P[:, 1])
        x1, y1, x0, y0 = (np.interp(min(d[-1], q + 0.15), d, P[:, 0]), np.interp(min(d[-1], q + 0.15), d, P[:, 1]), np.interp(max(0, q - 0.15), d, P[:, 0]), np.interp(max(0, q - 0.15), d, P[:, 1]))
        h = math.atan2(x1 - x0, y1 - y0) + (PI if heading == "back" else 0)
        if isinstance(heading, (int, float)):
            h = heading
        s = start if i % 2 == 0 else -start                       # +1 is a right foot
        out.append((x + s * wide * C(h), y - s * wide * S(h), h + 0.10 * s + r.uniform(-1, 1) * jitter, s, kind))
    return out


class Mud:
    """A finely modelled piece of wet ground. Prints can be there or not yet: set(which)."""

    def __init__(self, name, m, x0, x1, y0, y1, prints=(), step=0.0065, lift=0.0045, seed=1, water=-0.0085, rough=1.0, tail=0.32, puddles=True):
        nx, ny = int((x1 - x0) / step), int((y1 - y0) / step)
        X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny))
        X, Y = X.ravel(), Y.ravel()
        e = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)) + 0.05 * HU.nz(X, Y, 3.0, 8)
        z = lift + rough * (0.0085 * HU.nz(X, Y, 1.7, seed) + 0.0055 * HU.nz(X, Y, 6.0, seed + 3) + 0.0020 * HU.nz(X, Y, 21.0, seed + 5)) - 0.030 * np.clip(1 - e / tail, 0, 1) ** 2
        i = np.arange(nx * ny).reshape(ny, nx)
        q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        me = bpy.data.meshes.new(name)
        me.vertices.add(nx * ny)
        self.co = np.stack([X, Y, z], 1).astype(np.float32)
        me.vertices.foreach_set("co", self.co.ravel())
        me.loops.add(q.size), me.polygons.add(len(q))
        me.loops.foreach_set("vertex_index", q.ravel().astype(np.int32))
        me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32))
        me.polygons.foreach_set("use_smooth", np.ones(len(q), bool))
        me.update()
        me.materials.append(m["mud"])
        self.o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(self.o)
        self.dents = []
        for x, y, h, sd, kind in prints:
            f, L, dep, w = KIND[kind]
            j = np.nonzero((np.abs(X - x) < L * 0.95) & (np.abs(Y - y) < L * 0.95))[0]
            dx, dy = X[j] - x, Y[j] - y
            dz = _press(f(dx * C(h) - dy * S(h), dx * S(h) + dy * C(h), L, sd), dep, w)
            keep = np.abs(dz) > 1e-5
            self.dents.append((j[keep], dz[keep].astype(np.float32)))
        self.now = None
        if puddles:
            V.grid(name + "_w", 2, 2, lambda u, v: (x0 + 0.5 + (x1 - x0 - 1.0) * u, y0 + 0.5 + (y1 - y0 - 1.0) * v, water + 0 * u), m["water"])
        # rain water stands in every print
        q = [(x + a * C(h) + b * S(h), y - a * S(h) + b * C(h), water - 0.0002 * (k % 3) - 0.0002) for k, (x, y, h, sd, kind) in enumerate(prints) for L in (KIND[kind][1],) for a, b in ((-0.26 * L, -0.60 * L), (0.26 * L, -0.60 * L), (0.26 * L, 0.60 * L), (-0.26 * L, 0.60 * L))]
        E.solid(name + "_wp", q, [tuple(range(4 * k, 4 * k + 4)) for k in range(len(prints))], m["water"])
        self.set()

    def set(self, amount=None):
        """amount(i) 0..1: how far print i is pressed in. None: all of them."""
        a = tuple(1.0 if amount is None else round(float(amount(i)), 3) for i in range(len(self.dents)))
        if a == self.now:
            return
        self.now = a
        co = self.co.copy()
        for k, (j, dz) in zip(a, self.dents):
            if k > 0:
                co[j, 2] += dz * k
        self.o.data.vertices.foreach_set("co", co.ravel())
        self.o.data.update()


def stain(name, m, kind="bare", side=1, seed=1, L=0.26):
    """A muddy footprint on a dry board: a thin film with a ragged edge. Origin on the board, toes to +y."""
    n = 92
    g = np.linspace(-0.20, 0.20, n)
    X, Y = np.meshgrid(g, g)
    d = KIND[kind][0](X.ravel(), Y.ravel(), L, side) + 0.20 * HU.nz(X.ravel(), Y.ravel(), 26.0, seed) + 0.16 * HU.nz(X.ravel(), Y.ravel(), 70.0, seed + 2)
    ok = d < 0.02
    z = 0.0012 + 0.0045 * np.clip(-d * 1.5, 0, 1) * (0.5 + 0.5 * HU.nz(X.ravel(), Y.ravel(), 40, seed + 4))
    i = np.arange(n * n).reshape(n, n)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    q = q[ok[q].all(1)]
    us, inv = np.unique(q, return_inverse=True)
    v = np.stack([X.ravel(), Y.ravel(), z], 1)[us]
    return E.solid(name, v.tolist(), inv.reshape(-1, 4).tolist(), m["step"])


# ---------------------------------------------------------------- the house
class House:
    """Boards, a tin roof, a porch. The front looks to -Y, the door is at x = 0. swing(a): how far the door stands open (radians)."""

    def __init__(self, m, name, at, paint, trim, seed=3, lamp=True, sc=None):
        rng = random.Random(seed)
        have = set(bpy.data.objects)
        w = 5.4
        for k in range(int(w / 0.158)):                          # the wall: standing boards round a door and two windows
            x = -w / 2 + (k + 0.5) * 0.158
            y = rng.uniform(-0.006, 0.006)
            parts = [(F, 2.95)]
            if abs(x) < 0.47:
                parts = [(F + 2.06, 2.95)]
            elif abs(abs(x) - 1.62) < 0.44:
                parts = [(F, F + 0.92), (F + 1.86, 2.95)]
            for a, b in parts:
                V.box("h_plank", (x, y, (a + b) / 2), (0.150, 0.030, b - a), m[paint], 0.004, (0, 0, rng.uniform(-0.01, 0.01)))
        for x, z, a, b in ((-0.52, F + 1.05, 0.10, 2.20), (0.52, F + 1.05, 0.10, 2.20), (0, F + 2.12, 1.14, 0.12)):
            V.box("h_frame", (x, -0.030 - (0.007 if x == 0 else 0), z), (a, 0.075, b), m[trim], 0.008)
        for sx in (-1, 1):                                       # windows with louvres
            cx = sx * 1.62
            for x, z, a, b in ((-0.47, F + 1.39, 0.08, 1.04), (0.47, F + 1.39, 0.08, 1.04), (0, F + 1.88, 1.02, 0.08), (0, F + 0.90, 1.10, 0.09)):
                V.box("h_wframe", (cx + x, -0.035 - (0.007 if x == 0 else 0), z), (a, 0.080, b), m[trim], 0.008)
            V.box("h_wmid", (cx, -0.020, F + 1.39), (0.05, 0.05, 0.94), m[trim], 0.006)
            for h in (-1, 1):
                for k in range(13):
                    V.box("h_louvre", (cx + h * 0.225, 0.005, F + 0.975 + 0.069 * k), (0.40, 0.012, 0.074), m[trim], 0.003, (0.75, 0, 0))
            V.box("h_wblack", (cx, 0.075, F + 1.39), (1.0, 0.01, 1.1), m["dark"])
        for x in (-0.8, 0.8):                                    # it is black inside
            V.box("h_in", (x, 1.23, F + 1.22), (0.02, 2.36, 2.46), m["dark"])
        V.box("h_in", (0, 2.4, F + 1.22), (1.7, 0.02, 2.46), m["dark"]), V.box("h_in", (0, 1.23, F + 2.44), (1.7, 2.36, 0.02), m["dark"]), V.box("h_in", (0, 1.2, F - 0.02), (1.7, 2.4, 0.04), m["board"])
        for s in (-1, 1):                                        # the ends of the house
            for k in range(26):
                y = 0.09 + 0.158 * k
                top = 2.95 + min(y, 4.1 - y) * 0.50
                V.box("h_side", (s * w / 2, y, (F + top) / 2), (0.030, 0.150, top - F), m[paint], 0.004)
        n = int(w / 0.142)
        for k in range(n):                                       # the porch
            V.box("h_floor", (-w / 2 + (k + 0.5) * w / n, -0.80 + rng.uniform(-0.02, 0.02), F - 0.02 + rng.uniform(-0.002, 0.002)), (w / n - 0.007, 1.62, 0.04), m["board"], 0.004)
        V.box("h_joist", (0, -1.50, F - 0.10), (w, 0.08, 0.12), m["wood"])
        V.box("h_under", (0, -0.8, F / 2 - 0.05), (w - 0.3, 1.3, F - 0.12), m["dark"])
        for k in range(2):
            V.box("h_step", (0, -1.80 - 0.30 * k, F - 0.16 - 0.14 * k), (1.35, 0.31, 0.055), m["board"], 0.008)
            for s in (-1, 1):
                V.box("h_stepl", (s * 0.60, -1.80 - 0.30 * k, (F - 0.19 - 0.14 * k) / 2), (0.07, 0.24, F - 0.19 - 0.14 * k), m["wood"], 0.006)
        for x in (-2.55, -0.86, 0.86, 2.55):
            V.box("h_post", (x, -1.50, (F + 2.62) / 2 + F / 2), (0.095, 0.095, 2.62 - F + 0.10), m[trim], 0.010)
            for s in (-1, 1):
                V.box("h_brace", (x + s * 0.15, -1.50, 2.46), (0.045, 0.05, 0.42), m[trim], 0.006, (0, s * 0.80, 0))
        V.box("h_beam", (0, -1.50, 2.66), (w + 0.3, 0.09, 0.10), m[trim], 0.008)
        for a, b in ((-2.50, -0.91), (0.91, 2.50)):               # a rail with thin bars
            V.box("h_rail", ((a + b) / 2, -1.50, F + 0.80), (b - a, 0.055, 0.050), m[trim], 0.008), V.box("h_rail", ((a + b) / 2, -1.50, F + 0.14), (b - a, 0.045, 0.045), m[trim], 0.008)
            for k in range(11):
                V.box("h_bar", (a + (k + 0.5) * (b - a) / 11, -1.50, F + 0.47), (0.028, 0.028, 0.64), m[trim], 0.004)
        nx, ny = 560, 24                                         # tin: one slope over porch and front room, one behind
        for nm, y0, z0, y1, z1 in (("h_tinf", -2.02, 2.58, 2.10, 4.02), ("h_tinb", 2.06, 4.03, 4.9, 2.80)):
            q = V.grid(nm, nx, ny, lambda u, v: ((u - 0.5) * (w + 0.9), y0 + (y1 - y0) * v, z0 + (z1 - z0) * v + 0.0125 * np.sin(u * (w + 0.9) * 2 * PI / 0.076) + 0.010 * np.sin(u * 7 + 3 * v)), m["zinc"])
            q.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        for k in range(5):
            y = -1.9 + 0.95 * k
            V.box("h_purlin", (0, y, 2.58 + (y + 2.02) * 0.3495 - 0.045), (w + 0.5, 0.05, 0.05), m["wood"])
        # the door
        self.hinge = H.empty(name + "_door", None, (-0.455, 0.0, F))
        for k in range(5):
            o = V.box("h_door", (0.090 + 0.182 * k, 0, 1.03), (0.176, 0.034, 2.02), m[trim], 0.005)
            o.parent = self.hinge
        for z in (0.30, 1.05, 1.76):
            o = V.box("h_doorl", (0.455, 0.028, z), (0.88, 0.026, 0.12), m[trim], 0.005)
            o.parent = self.hinge
        o = D.loft("h_knob", [[(0.845 + C(a) * r_, -0.030 - d, 1.02 + S(a) * r_) for a in [2 * PI * i / 20 for i in range(20)]] for d, r_ in ((-0.02, 0.012), (0.0, 0.012), (0.012, 0.026), (0.030, 0.028), (0.042, 0.016))], m["tin"], self.hinge)
        # plants in old tins, a rocking chair
        cans = random.Random(seed + 9)
        for k, x in enumerate((-2.30, -1.95, 1.22, 2.28)):
            r_, h = 0.085 + 0.012 * (k % 2), 0.17 + 0.03 * (k % 3)
            y = -1.30 if k != 2 else -0.22
            D.loft("h_can", HU_rings(((F, r_ * 0.96), (F + h * 0.5, r_), (F + h, r_), (F + h, r_ * 0.93), (F + h - 0.03, 0.01)), x, y), m["tin"], None)
            me = D.fern(cans, m["leaf"]) if k % 2 else D.tuft(cans, m["leaf"], 26, 0.42, 0.75)
            o = D.put(me, x, y, F + h - 0.03, (0.62,) * 3 if k % 2 else (1.6, 1.6, 1.0), cans.uniform(0, 6))
        self.chair = rocker(m, name + "_chair")
        self.seat = Matrix.Translation((1.72, -0.72, F)) @ Matrix.Rotation(-0.35, 4, "Z")
        self.new = [o for o in bpy.data.objects if o not in have and o.parent is None]
        self.root = H.empty(name + "_root")
        for o in self.new:
            o.parent = self.root
        self.at = Matrix.Translation(at)
        self.root.matrix_world = self.at
        self.lamp = None
        if lamp:
            e, li, fl = B.lantern(m, name + "_lamp", (0, 0, 0), name + "_l", sc, hang=True)
            e.scale = (1.15,) * 3
            self.lamp, self.light, self.flame = e, li, fl
            D.tube("h_hook", [Vector((0, 0, 0.345)), Vector((0, 0, 0.70))], 0.0025, m["iron"], e)
        self.swing(0.6), self.rock(0.0)

    def swing(self, a):
        self.hinge.rotation_euler = (0, 0, a)

    def rock(self, a):
        """The chair on its runners."""
        self.chair.matrix_basis = self.seat @ Matrix.Translation((0, -0.62 * a, 0.0)) @ Matrix.Translation((0, 0, 0.62)) @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation((0, 0, -0.62))

    def light_up(self, t, e, x=0.72, y=-1.02, z=1.62):
        self.lamp.matrix_world = self.at @ Matrix.Translation((x, y, F + z)) @ Matrix.Rotation(0.035 * S(1.3 * t), 4, "X") @ Matrix.Scale(1.15, 4)
        self.light.energy = e * (1 + 0.05 * S(11 * t) + 0.04 * S(17.3 * t + 1))


def HU_rings(prof, x, y, n=36):
    return [[(x + C(a) * r, y + S(a) * r, z) for a in [2 * PI * i / n for i in range(n)]] for z, r in prof]


def rocker(m, name):
    """A Dominican rocking chair: turned mahogany, a cane seat. Faces -Y, stands on z = 0."""
    e = H.empty(name)
    T = lambda pts, r: D.tube("h_rock", [Vector(p) for p in pts], r, m["maho"], e)    # noqa: E731
    for s in (-1, 1):
        x = s * 0.25
        T([(x, -0.40, 0.060), (x, -0.20, 0.022), (x, 0.05, 0.015), (x, 0.30, 0.050), (x, 0.46, 0.105)], 0.016)
        T([(x, -0.22, 0.030), (x, -0.23, 0.22), (x, -0.235, 0.42), (x * 1.04, -0.24, 0.63)], 0.017)
        T([(x, 0.18, 0.030), (x, 0.19, 0.38), (x * 0.98, 0.26, 0.80), (x * 0.94, 0.34, 1.14)], 0.017)
        T([(x * 1.06, -0.29, 0.645), (x * 1.08, -0.10, 0.655), (x, 0.235, 0.660)], 0.020)
        T([(x, -0.22, 0.20), (x, 0.0, 0.20), (x, 0.185, 0.20)], 0.010)
    for y, z, r in ((-0.23, 0.40, 0.014), (0.19, 0.40, 0.014), (-0.22, 0.18, 0.010), (0.27, 0.86, 0.016), (0.335, 1.12, 0.024), (0.205, 0.52, 0.014)):
        T([(-0.25, y, z), (0, y, z), (0.25, y, z)], r)
    for k in range(6):
        x = -0.17 + 0.068 * k
        T([(x, 0.205, 0.52), (x, 0.262, 0.80), (x, 0.335, 1.12)], 0.0085)
    q = V.box("h_cane", (0, -0.02, 0.408), (0.47, 0.42, 0.016), m["shift"], 0.006)
    q.parent = e
    return e


# ---------------------------------------------------------------- what grows
class Plants:
    def __init__(self, m, rng):
        self.ban = [B.banana_mesh(random.Random(k), (m["trunk"], m["leaf"]), h) for k, h in ((3, 2.6), (7, 3.2), (11, 2.1))]
        self.palm = [B.palm_mesh(random.Random(k), (m["trunk"], m["frond"]), h, q) for k, h, q in ((3, 7.4, 1.3), (5, 9.0, -1.0), (8, 6.2, 1.8))]
        self.fern = [D.fern(random.Random(20 + k), m["fern"]) for k in range(3)]
        self.tuft = [D.tuft(random.Random(30 + k), m["grass"], 46, 0.34, 0.9) for k in range(3)]

    def grow(self, name, kind, spots):
        """spots: x, y, z, scale, turn"""
        ms = getattr(self, kind)
        for k, me in enumerate(ms):
            q = [s for i, s in enumerate(spots) if i % len(ms) == k]
            if q:
                W.scatter(f"{name}_{kind}{k}", me, q)


def ground(name, m, x, y0, y1, half, f, step=0.16):
    """The coarse land round a finely modelled piece."""
    nx, ny = int(2 * half / step), int((y1 - y0) / step)
    return V.grid(name, nx, ny, lambda u, v: (x + (2 * u - 1) * half, y0 + (y1 - y0) * v, f(x + (2 * u - 1) * half, y0 + (y1 - y0) * v)), m["mud"])


YARD = (-1.75, 1.75, -9.4, -2.28)                               # the fine mud before the steps
WAY = [(0.04, -2.55), (-0.02, -4.2), (0.16, -5.8), (0.62, -7.4), (1.05, -9.0)]      # from the steps to the trees


def yard_z(x, y):
    """Level before the house, rising behind it, falling away in front of the trees."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    q = np.maximum(np.maximum(YARD[0] - x, x - YARD[1]), np.maximum(YARD[2] - y, y - YARD[3]))
    under = -0.050 * np.clip((-q - 0.02) / 0.10, 0, 1)
    return under + 0.040 * HU.nz(x, y, 0.55, 3) * np.clip(q / 1.0, 0, 1) + 0.10 * np.clip(y - 4.4, 0, 60) + 0.05 * np.clip(np.abs(x) - 5, 0, 40) - 0.02 * np.clip(-y - 12, 0, 60) + 0.004


def yard(m, rng, P, sc, x0=0.0, name="yard", close=1.0):
    """Trees and leaves round a house at x0."""
    ground(name + "_land", m, x0, -34, 40, 34, lambda x, y: yard_z(x - x0, y), 0.22)
    free = lambda x, y: (abs(x) > 3.1 or y > 4.9 or y < -2.3) and not (abs(x) < 2.0 + 0.12 * max(0, -y - 3) and -10.5 < y < 0)    # noqa: E731
    def spots(n, bx, by, s, gap=None):
        out = []
        while len(out) < n:
            x, y = rng.uniform(*bx), rng.uniform(*by)
            if free(x, y) and (gap is None or gap(x, y)):
                out.append((x0 + x, y, float(yard_z(x, y)) - 0.02, rng.uniform(*s), rng.uniform(0, 6.28)))
        return out
    P.grow(name, "ban", [(x0 + x, y, float(yard_z(x, y)) - 0.04, s, a) for x, y, s, a in ((-3.7, -0.6, 0.95, 0.3), (-4.6, 0.8, 1.15, 2.2), (3.9, -0.2, 1.0, 1.3), (4.9, 1.4, 1.2, 4.0), (-3.9, -4.6, 0.80, 5.0), (4.3, -4.0, 0.85, 0.7), (-5.6, -2.6, 1.1, 3.3), (6.2, -2.2, 1.15, 2.7), (0.1, -11.6, 0.95, 0.6), (2.6, -10.5, 1.0, 2.0), (-2.7, -11.7, 0.9, 4.0), (1.5, -12.6, 1.15, 1.2), (-0.9, -13.0, 1.2, 5.2), (3.6, -12.4, 1.2, 3.4), (-3.4, -12.6, 1.15, 0.9))] + spots(16, (-13, 13), (-15, 12), (0.8, 1.3), lambda x, y: abs(x) > 5.4))
    P.grow(name, "palm", [(x0 + x, y, float(yard_z(x, y)) - 0.1, s, a) for x, y, s, a in ((-4.4, 3.6, 0.95, 0.4), (5.2, 4.6, 1.0, 2.8), (-7.6, 1.0, 1.05, 5.0), (8.2, 0.4, 0.95, 3.6), (-2.2, 9.5, 1.15, 1.1), (3.4, 11.5, 1.2, 4.4), (-10.5, 7.0, 1.1, 2.0), (11.5, 8.0, 1.15, 0.2), (-7.0, -8.6, 0.9, 5.6), (7.6, -9.5, 0.9, 3.0), (-12.5, -4, 1, 1), (13, -3, 1, 2))])
    P.grow(name, "fern", spots(150, (-9, 9), (-13, 6), (0.55, 1.25)))
    P.grow(name, "tuft", spots(620, (-8, 8), (-13, 5), (0.5, 1.3)) + [(x0 + s * rng.uniform(1.78, 2.4), rng.uniform(-9.5, -2.4), -0.01, rng.uniform(0.4, 0.9), rng.uniform(0, 6)) for _ in range(120) for s in (-1, 1)])


def hills(m, x0, y0=48, seed=2, name="hills", turn=1):
    """A wooded ridge behind the mist."""
    top = lambda x: 15 + 6 * np.sin(x * 0.047 + seed) + 3.4 * np.sin(x * 0.113 + 2 * seed) + 1.2 * np.sin(x * 0.31) + 0.5 * np.abs(np.sin(x * 1.9 + np.sin(x * 0.7)))    # noqa: E731
    return V.grid(name, 700, 8, lambda u, v: (x0 - 120 + 240 * u, turn * (y0 + 5 * v), -3 + (3 + top(-120 + 240 * u)) * v), m["hill"])


# ---------------------------------------------------------------- the path that splits
BOUGH = 2.70                                                    # a dead limb over the left path; it ends at y 4.70


def arm(s, y):
    """Middle of the left (-1) or right (1) path."""
    u = np.clip((np.asarray(y, float) - 0.6) / 3.2, 0, None)
    return s * (0.62 * u ** 0.9 * np.where(u < 1, 1, 1) + 0.10 * np.maximum(0, u - 1))


def _sm(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def path_z(x, y):
    x, y = np.asarray(x, float) - PX, np.asarray(y, float)
    side = np.minimum(np.abs(x - arm(-1, y)), np.abs(x - arm(1, y)))
    k = np.clip((side - 0.62) / 0.5, 0, 1)
    in_ = np.clip((3.6 - np.maximum(np.abs(x) * 1.55, np.abs(y - 3.1) * 0.86)) / 0.12, 0, 1)
    return 0.34 * k * k * (3 - 2 * k) + 0.07 * k * HU.nz(x, y, 1.2, 4) - 0.060 * in_ * (1 - _sm((side - 0.28) / 0.22)) + 0.010


class Path:
    """Two ways through banana leaves. On the left the toes point at you, on the right they point away."""

    def __init__(self, m, rng, P):
        self.left = trail([(PX + float(arm(-1, y)), y) for y in (1.75, 2.6, 3.4, 4.4, 5.4, 6.6)], 9, 0.080, 1, "bare", "back", seed=4)
        self.right = trail([(PX + float(arm(1, y)), y) for y in (1.75, 2.6, 3.4, 4.4, 5.4, 6.6)], 9, 0.080, 1, "bare", None, seed=5)
        def cut(o, f):                                          # the banks stand up through the flat piece
            co = o.co
            co[:, 2] += f(co[:, 0], co[:, 1]).astype(np.float32)
            o.now = None
            o.set()
        def bank(x, y):
            side = np.minimum(np.abs(x - PX - arm(-1, y)), np.abs(x - PX - arm(1, y)))
            return -0.10 * _sm((side - 0.48) / 0.25)
        self.mud = Mud("path_mud", m, PX - 2.3, PX + 2.3, -1.0, 7.2, self.left + self.right, 0.0068, seed=6, puddles=False)
        cut(self.mud, bank)
        near_x = lambda u: PX + 26 * np.sign(2 * u - 1) * np.abs(2 * u - 1) ** 1.8    # noqa: E731   (finer where we walk)
        near_y = lambda v: 4 + 40 * np.sign(1.62 * v - 0.62) * np.abs(1.62 * v - 0.62) ** 1.7    # noqa: E731
        V.grid("path_land", 460, 520, lambda u, v: (near_x(u), near_y(v), path_z(near_x(u), near_y(v))), m["mud"])
        way = lambda x, y: min(abs(x - float(arm(-1, y))), abs(x - float(arm(1, y))))    # noqa: E731
        def spots(n, bx, by, s, gap):
            out = []
            while len(out) < n:
                x, y = rng.uniform(*bx), rng.uniform(*by)
                if way(x, y) > gap:
                    out.append((PX + x, y, float(path_z(PX + x, y)) - 0.03, rng.uniform(*s), rng.uniform(0, 6.28)))
            return out
        P.grow("path", "ban", [(PX + x, y, float(path_z(PX + x, y)) - 0.05, s, a) for x, y, s, a in ((-2.3, 2.2, 0.80, 0.5), (2.4, 2.4, 0.85, 2.0), (0.05, 5.6, 0.72, 1.2), (-3.0, 5.0, 1.0, 3.0), (3.1, 5.4, 1.0, 5.0), (0.1, 8.4, 1.05, 0.2), (-2.0, -0.4, 0.8, 4.2), (2.1, -0.6, 0.8, 1.0), (-3.0, 4.6, 1.2, 0.9), (0.75, 6.9, 1.15, 2.6))] + spots(34, (-13, 13), (-8, 30), (0.75, 1.35), 1.9))
        P.grow("path", "palm", spots(16, (-15, 15), (2, 34), (0.8, 1.2), 2.4))
        P.grow("path", "fern", spots(190, (-7, 7), (-5, 20), (0.6, 1.4), 0.92))
        P.grow("path", "tuft", spots(620, (-6, 6), (-4, 18), (0.5, 1.4), 0.78))
        # the big tree in the middle
        rows = []
        for j in range(60):
            u = j / 59
            z = -0.15 + 6.2 * u
            row = []
            for i in range(48):
                a = 2 * PI * i / 48
                r = 0.30 - 0.09 * u + 0.34 * math.exp(-max(0, z) * 2.6) * (0.55 + 0.45 * S(a * 5 + 1.2) ** 2) + 0.030 * noise.noise((C(a) * 2.2, S(a) * 2.2, z * 1.4))
                row.append((PX + 0.04 + C(a) * r + 0.10 * S(z * 0.7), 3.35 + S(a) * r, z))
            rows.append(row)
        self.tree = D.loft("path_trunk", rows, m["trunk"], None)
        # the bough over the left path
        q = PX + float(arm(-1, 4.6))
        ln = D.bez([Vector(p) for p in ((q - 1.5, 9.2, -0.4), (q - 1.45, 9.0, 2.0), (q - 0.9, 7.6, 2.62), (q - 0.1, 6.0, BOUGH - 0.02), (q, 4.66, BOUGH))], 90)
        rows = []
        for j, p in enumerate(ln):
            u = j / (len(ln) - 1)
            t_ = (ln[min(len(ln) - 1, j + 1)] - ln[max(0, j - 1)]).normalized()
            x_ = t_.cross(Vector((0, 0, 1))).normalized() if abs(t_.z) < 0.98 else Vector((1, 0, 0))
            y_ = x_.cross(t_)
            row = []
            for i in range(40):
                a = 2 * PI * i / 40
                r = (0.150 - 0.075 * u) * (1 + 0.16 * noise.noise((C(a) * 1.6, S(a) * 1.6, u * 9)) + 0.07 * noise.noise((C(a) * 6, S(a) * 6, u * 14)))
                back = 0.075 * max(0, (u - 0.965) / 0.035) * (0.5 + 0.9 * noise.noise((C(a) * 1.7, S(a) * 1.7, 3.0)) + 0.35 * noise.noise((C(a) * 9, S(a) * 9, 1.0)))     # a splintered end
                r *= 1 - 0.30 * max(0, (u - 0.965) / 0.035)
                row.append(tuple(p + x_ * C(a) * r + y_ * S(a) * r - t_ * back))
            rows.append(row)
        self.bough = D.loft("path_bough", rows, m["trunk"], None)


# ---------------------------------------------------------------- her
class Ciguapa(R.Girl):
    """Small and brown, a plain shift, hair that reaches the ground. The feet are turned round. mane: standing; fall: hanging down in front of her
    face when she lies on a bough above you."""

    def __init__(self, m, fall=True):
        super().__init__(m | dict(dress=m["shift"], hair=m["mane"]), "cig", False, False, {}, 4)
        for o in self.cardi + self.long + [self.collar]:
            o.hide_render = o.hide_viewport = True
        for lg, s in zip(self.legs, (-1, 1)):
            for o in list(lg.children):
                bpy.data.objects.remove(o)
        self.shins, self.shanks = [], []
        for s in (-1, 1):                                       # foot and leg in one piece; the toes look to +Y
            e = H.empty("cig_step", self.root, (s * 0.080, 0.02, 0))
            t = H.empty("cig_turn", e)
            t.rotation_euler = (0, 0, PI)
            B.foot(t, -s, m["brown"], m["brownn"], 0.004)
            k = H.empty("cig_shank", None)                       # from the ankle to the hip
            D.loft("cig_leg", [[(C(a) * r_, S(a) * r_ + y, z) for a in [2 * PI * i / 24 for i in range(24)]] for z, r_, y in ((-0.020, 0.0235, 0.0), (0.0, 0.0265, 0.0), (0.075, 0.036, 0.006), (0.165, 0.043, 0.010), (0.265, 0.042, 0.004), (0.365, 0.050, 0.0), (0.50, 0.056, 0.0))], m["brown"], k, cap=False)
            self.shins.append(e), self.shanks.append(k)
        ms = [m["mane"], m["mane2"], m["mane3"]]
        self.mane = mane("cig_mane", self.root, self.head.location + self.hc, ms)
        self.veil = mane("cig_cover", self.root, self.head.location + self.hc, ms, True)
        self.fall = fall_("cig_fall", self.head, self.hc, ms) if fall else []
        self.dressed("mane")

    def part(self, k):
        """The hair in front of her face slides apart like a curtain: 0 closed (you would think it is the back of her head), 1 her whole face."""
        hc = np.array(self.head.location + self.hc)
        if not hasattr(self, "_veil"):
            self._veil = []
            r = np.random.default_rng(12)
            for o in self.veil[:3]:
                co = np.empty(len(o.data.vertices) * 3, np.float32)
                o.data.vertices.foreach_get("co", co)
                P = co.reshape(-1, 2, 62, 3).astype(float) - hc
                C_ = P.mean(1)
                i = np.argmin(np.abs(C_[:, :, 2] + 0.02), 1)
                a = np.arctan2(C_[:, :, 0], -C_[:, :, 1])
                n = len(P)
                sd = np.where(a[np.arange(n), i] + 0.10 >= 0, 1.0, -1.0)
                self._veil.append((o, P, sd[:, None, None], r.uniform(0.86, 1.10, n)[:, None, None]))
        for o, P, sd, own in self._veil:
            x, y, z = P[..., 0], P[..., 1], P[..., 2]
            a, q = np.arctan2(x, -y), np.hypot(x, y)
            up, dn = np.clip((0.108 - z) / 0.082, 0, 1), np.clip((z + 0.42) / 0.30, 0, 1)
            A = 0.66 * k * own * up * up * (3 - 2 * up) * dn * dn * (3 - 2 * dn)
            L_ = 2.0
            b = np.clip(sd * a, -0.5, None)
            b = np.where(b < L_, A + b * (L_ - A) / L_, b)
            f = np.clip((L_ - np.abs(a)) / 0.3, 0, 1)
            a2 = a * (1 - f) + sd * b * f
            e = lambda v: 1 / np.sqrt((np.sin(v) / HR[0]) ** 2 + (np.cos(v) / HR[1]) ** 2)      # round the skull, not through it
            q2 = q * (e(a2) / e(a)) + 0.004 * k * f * up
            V = np.stack([np.sin(a2) * q2, -np.cos(a2) * q2, z], -1) + hc
            o.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
            o.data.update()

    def dressed(self, how):
        for a, b in ((self.mane, "mane"), (self.veil, "cover"), (self.fall, "fall")):
            for o in a:
                o.hide_render = o.hide_viewport = b != how

    def pose(self, M, feet=(None, None), **kw):
        super().pose(M, **kw)
        for e, s, q in zip(self.shins, (-1, 1), feet):
            q = M @ Matrix.Translation((s * 0.080, 0.02, 0)) if q is None else q
            e.matrix_local = M.inverted() @ q
        for k, s, q in zip(self.shanks, (-1, 1), feet):
            q = M @ Matrix.Translation((s * 0.080, 0.02, 0)) if q is None else q
            a = q @ Vector((0, -0.030, 0.255))
            d = (M @ Vector((s * 0.070, 0.0, 0.76)) - a).normalized()
            x = (M.to_3x3() @ Vector((1, 0, 0))).normalized()
            y = d.cross(x).normalized()
            k.matrix_world = Matrix.Translation(a) @ Matrix((y.cross(d), y, d)).transposed().to_4x4()

    def hide(self):
        super().hide()
        for k in self.shanks:
            k.matrix_world = FAR

    def parts(self):
        return super().parts() + [o for k in self.shanks for o in k.children]


HR = np.array((0.080, 0.098, 0.122)) * 1.095


def _ribbons(name, parent, P, w, m, out):
    """P: strands x points x 3; out: a direction the flat side roughly looks to, per strand and point."""
    n, k = P.shape[:2]
    t = np.gradient(P, axis=1)
    sd = np.cross(t, out)
    sd /= np.linalg.norm(sd, axis=2)[:, :, None] + 1e-9
    w = w[:, None, None] * (1 - 0.65 * np.linspace(0, 1, k) ** 3)[None, :, None]
    v = np.concatenate([P - sd * w, P + sd * w], 1).reshape(-1, 3)
    b = (np.arange(n) * 2 * k)[:, None] + np.arange(k - 1)[None]
    f = np.stack([b, b + 1, b + k + 1, b + k], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v)), me.loops.add(f.size), me.polygons.add(len(f))
    me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32))
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.update()
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.parent = parent
    bpy.context.scene.collection.objects.link(o)
    return o


def _cap(name, parent, hc, m, front=-0.45):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=72, radius=1.045)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.40 or (v.co.y < front and v.co.z < 0.60 - 0.5 * v.co.x ** 2) or (v.co.y < 0.0 and v.co.z < 0.04)], context="VERTS")
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.080, v.co.y * 0.098, v.co.z * 0.122)) + Vector(hc)
    return D.obj(name, bm, m, parent)


GOWN = ((1.62, 0.090, 0.108), (1.40, 0.100, 0.116), (1.32, 0.118, 0.120), (1.265, 0.155, 0.122), (1.20, 0.176, 0.134), (1.12, 0.166, 0.140), (1.02, 0.152, 0.138), (0.93, 0.182, 0.152), (0.80, 0.230, 0.190), (0.62, 0.283, 0.240), (0.44, 0.318, 0.276),
        (0.26, 0.330, 0.290), (0.02, 0.326, 0.292))


def mane(name, parent, hc, ms, cover=False, n=19000, seed=5, holes=False):
    """Hair to the ground in wet, wavy locks: down her back and down her front, the arms outside it. Parted in the middle, or (cover) thrown over the
    face so that only her eyes show between the locks."""
    r = np.random.default_rng(seed)
    hc = np.array(hc)
    d = r.normal(size=(n * 3, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    d = d[(d[:, 2] > -0.12) & ~((d[:, 1] < -0.50) & (d[:, 2] < 0.40 + 0.10 * np.abs(d[:, 0])))][:n]
    if cover:                                                    # more of it on the crown
        d[::6] = r.normal(size=d[::6].shape) * (0.26, 0.26, 0.05) + (0, -0.22, 1.0)
        d /= np.linalg.norm(d, axis=1)[:, None]
    n, k = len(d), 62
    az0 = np.arctan2(d[:, 0], -d[:, 1])                          # 0 in front, + to her left
    lim = math.radians(98)
    q = np.abs(az0) + r.normal(size=n) * 0.12
    front = q < lim
    nf, nb = 40, 58
    sgn = np.where(az0 + 0.05 * r.normal(size=n) > 0, 1.0, -1.0)
    if cover:
        fz = np.linspace(-0.98, 0.98, nf)
        want = np.clip(az0 / lim, -1, 1) * 0.98
    else:
        fz = np.concatenate([-np.linspace(0.34, 0.98, nf // 2)[::-1], np.linspace(0.34, 0.98, nf // 2)])
        want = sgn * (0.34 + 0.64 * np.clip(np.abs(az0) / lim, 0, 1))
    fz = fz + r.normal(size=nf) * 0.02
    bz = np.linspace(math.radians(104), 2 * PI - math.radians(104), nb) + r.normal(size=nb) * 0.03
    lf = np.argmin(np.abs((want + r.normal(size=n) * 0.03)[:, None] - fz[None]), 1)
    wb = np.clip(np.where(az0 < 0, az0 + 2 * PI, az0), bz.min(), bz.max())
    lb = np.argmin(np.abs((wb + r.normal(size=n) * 0.03)[:, None] - bz[None]), 1)
    lock = np.where(front, lf, nf + lb)
    goal = np.concatenate([fz, bz])[lock]
    start = np.where(front, az0, np.where(az0 < 0, az0 + 2 * PI, az0))
    N = nf + nb
    rad, amp, ph, fr = r.uniform(0.0, 0.17, N), r.uniform(0.035, 0.085, N), r.uniform(0, 2 * PI, N), r.uniform(1.6, 2.7, N)
    low = r.uniform(0.15, 0.30, N)
    low[::9] = r.uniform(0.07, 0.11, len(low[::9]))
    low[:nf] = r.uniform(0.27, 0.44, nf) if cover else r.uniform(0.21, 0.38, nf)
    u = np.linspace(0, 1, k)[None]
    top = hc[2] + d[:, 2] * HR[2]
    end = low[lock] + r.uniform(-0.01, 0.13, n) * r.random(n)
    z = top[:, None] + 0.020 * np.sin(np.minimum(1, u * 6) * PI) * np.maximum(0, d[:, 2:3]) - (top - end)[:, None] * u ** 1.12
    Z, X_, Y_ = (np.array([b_[i] for b_ in GOWN[::-1]]) for i in range(3))
    rx, ry = np.interp(z.ravel(), Z, X_).reshape(n, k), np.interp(z.ravel(), Z, Y_).reshape(n, k)
    v = np.clip((z - hc[2]) / HR[2], -1, 1)                      # on the head it follows the skull
    head = np.sqrt(np.maximum(0.0, 1 - np.maximum(0, v) ** 2)) + 0.05
    on = np.clip((z - (hc[2] - 0.03)) / 0.05, 0, 1)
    rx, ry = rx * (1 - on) + HR[0] * head * on, ry * (1 - on) + HR[1] * head * on
    w = np.clip(u * 5.5, 0, 1)
    w = w * w * (3 - 2 * w)
    off = r.uniform(-1, 1, n)[:, None] * 0.100 * (1 - 0.62 * u ** 1.2)
    wave = amp[lock][:, None] * np.sin(2 * PI * fr[lock][:, None] * u + ph[lock][:, None]) * np.clip(u * 4, 0, 1)
    aim = goal[:, None] + off + wave
    if not cover:                                                # past the temples first, then down over the chest
        g = np.clip((z - 1.24) / 0.15, 0, 1)
        side = np.sign(goal)[:, None] * (0.98 + 0.42 * np.abs(goal)[:, None]) + 0.6 * off
        aim = np.where(front[:, None], aim * (1 - g) + side * g, aim)
        w = np.where(front[:, None], np.clip(u * 24, 0, 1), w)
    az = start[:, None] * (1 - w) + aim * w
    out_ = 1 + (rad[lock][:, None] * np.clip(u * 3, 0, 1) + r.uniform(0, 0.085, n)[:, None] * (1 - 0.55 * u) + 0.02 * np.cos(2 * PI * fr[lock][:, None] * u + ph[lock][:, None]) * np.clip(u * 4, 0, 1))
    x, y = np.sin(az) * rx * out_ + hc[0], -np.cos(az) * ry * out_ + 0.004
    if cover:                                                    # clear of the nose and the mouth
        f_ = np.exp(-((z - (hc[2] - 0.035)) / 0.075) ** 2) * np.clip(np.cos(az) * 1.6 - 0.35, 0, 1)
        y = y - (0.010 + 0.022 * np.exp(-((x - hc[0]) / 0.017) ** 2)) * f_ - 0.012 * np.exp(-((z - (hc[2] + 0.055)) / 0.040) ** 2) * np.clip(np.cos(az), 0, 1)
        for s, k_, wd in ((1, 0.985, 0.024), (-1, 0.90, 0.013)):   # one eye shows more than the other
            near = np.exp(-((z - hc[2] - 0.0095) / 0.034) ** 2) * np.clip(np.cos(az) * 3, 0, 1)
            i_ = np.argmin(np.abs(z - hc[2] - 0.0095), 1)
            dx = x[np.arange(n), i_] - s * 0.0290               # where each hair passes the eye: it keeps to that side of it
            mv = np.where(np.abs(dx) < wd, (wd - np.abs(dx) * 0.6) * np.where(dx * s >= -0.004, s, -s), 0) * (r.random(n) < k_)
            x = x + mv[:, None] * near * holes
            a_, b_ = wd * 0.92, 0.030 if s > 0 else 0.022        # and none is left right in front of it
            zz_ = (z - hc[2] - 0.0095) / b_
            half = a_ * np.sqrt(np.clip(1 - zz_ ** 2, 0, 1))
            sd = np.where(x[np.arange(n), i_] >= s * 0.0290, 1, -1)[:, None]
            in_ = (np.abs(x - s * 0.0290) < half) & (np.cos(az) > 0.4) & (r.random(n) < (1.0 if s > 0 else 0.97))[:, None]
            x = np.where(in_ & holes, s * 0.0290 + sd * half, x)
    if not cover:                                                # combed from the parting over the sides of the head, then down
        j = np.nonzero(front)[0]
        s_, k1 = np.sign(goal[j]), 18
        y0 = np.clip(-0.86 + 1.25 * (np.abs(goal[j]) - 0.34) / 0.64 + r.normal(size=len(j)) * 0.10, -0.86, 0.45)
        ph_ = np.linspace(0.02, 1.62, k1)[None]
        z0, e_ = np.sqrt(1 - y0 ** 2)[:, None], np.linspace(0, 1, k1)[None] ** 1.4
        lift = 1 + r.uniform(0, 0.06, len(j))[:, None] + 0.03 * np.sin(lock[j][:, None] * 3.1 + 3 * ph_)
        ys = y0[:, None] + ((-0.40 + 0.42 * (y0 + 0.86))[:, None] - y0[:, None]) * e_
        hx, hy, hz = s_[:, None] * z0 * np.sin(ph_) * HR[0] * lift, ys * HR[1] * lift, z0 * np.cos(ph_) * HR[2] * lift
        hx = hx * (1 - e_) + s_[:, None] * HR[0] * 1.02 * np.sin(ph_) * lift * e_
        v_ = np.linspace(0, 1, k - k1 + 1)[None, 1:]
        zb = hc[2] + hz[:, -1:]
        zz = zb - (zb - end[j][:, None]) * v_ ** 1.06
        a0 = np.arctan2(hx[:, -1], -hy[:, -1])[:, None]
        g = np.clip((zz - 1.22) / 0.20, 0, 1)
        g = g * g * (3 - 2 * g)
        wv = off[j][:, k1:] + wave[j][:, k1:]
        lo_ = np.clip((0.85 - zz) / 0.40, 0, 1)                  # further down it leaves room for the legs
        aa = (goal[j][:, None] * (1 - lo_) + s_[:, None] * (0.40 + 0.70 * np.abs(goal[j]))[:, None] * lo_ + wv) * (1 - g) + (a0 + 0.4 * wv) * g
        gx, gy = np.interp(zz.ravel(), Z, X_).reshape(zz.shape), np.interp(zz.ravel(), Z, Y_).reshape(zz.shape)
        gx, gy = gx * (1 - g) + np.abs(hx[:, -1:] / np.sin(a0)) * g, gy * (1 - g) + np.abs(hx[:, -1:] / np.sin(a0)) * g
        o_ = 1 + (out_[j][:, k1:] - 1) * np.clip(v_ * 5, 0, 1)
        x[j] = np.concatenate([hx, np.sin(aa) * gx * o_], 1)
        y[j] = np.concatenate([hy + hc[1], -np.cos(aa) * gy * o_ + 0.004 * (1 - g) + hc[1] * g], 1)
        z[j] = np.concatenate([hz + hc[2], zz], 1)
        az[j] = np.concatenate([np.arctan2(hx, -hy), aa], 1)
    P = np.stack([x, y, z], 2)
    out = np.stack([np.sin(az), -np.cos(az), np.zeros_like(az)], 2) + 0.35 * r.normal(size=(n, 1, 3))
    tone = (r.random(n) + 0.5 * np.sin(lock * 7.7)) * 2
    parts = [tone < 0.7, (tone >= 0.7) & (tone < 1.8), tone >= 1.8]
    wd = r.uniform(0.0008, 0.0018, n)
    return [_ribbons(f"{name}{i}", parent, P[c], wd[c], mt, out[c]) for i, (c, mt) in enumerate(zip(parts, ms))] + [_cap(name + "_cap", parent, hc, ms[0])]


def fall_(name, parent, hc, m, n=11000, seed=8, L=2.15):
    """Hair when her face looks straight down: it falls past the face on all sides, wet, in ropes. Local -Y is down."""
    r = np.random.default_rng(seed)
    hc = np.array(hc)
    d = r.normal(size=(n * 3, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    d = d[(d[:, 2] > -0.45) & ~((d[:, 1] < -0.50) & (d[:, 2] < 0.62))][:n]
    n, k = len(d), 64
    a0 = np.arctan2(d[:, 0], d[:, 2])                           # round the face, 0 at the top of the head
    ropes = 46
    ra = np.array([(1 if i % 2 else -1) * (0.60 + 1.95 * (i // 2) / (ropes // 2)) + r.uniform(-0.03, 0.03) for i in range(ropes)])     # parted in the middle
    rr, rl = r.uniform(0.125, 0.25, ropes), L * r.uniform(0.50, 1.06, ropes)
    w = np.argmin(np.abs(a0[:, None] + r.normal(size=(n, 1)) * 0.10 - ra[None]), 1)
    u = np.linspace(0, 1, k)[None]
    Ls = rl[w] * r.uniform(0.86, 1.02, n)
    p0 = d * HR
    down = p0[:, 1:2] - Ls[:, None] * u ** 1.05
    gone = np.clip((p0[:, 1:2] - down) / 0.55, 0, 1)
    gone = gone * gone * (3 - 2 * gone)
    rad0 = np.hypot(p0[:, 0], p0[:, 2])
    g = np.stack([np.sin(a0) * np.maximum(rad0, 0.05), np.cos(a0) * np.maximum(rad0, 0.05)], 1)
    bulge = np.maximum(0, 1.10 - rad0 / (0.080 + 0.040 * np.abs(np.cos(a0))))[:, None] * np.sin(np.clip((p0[:, 1:2] - down) / 0.20, 0, 1) * PI / 2)
    thick = 0.0165 * (1 - 0.70 * u) * (0.3 + 0.7 * r.random(n))[:, None]
    ph = r.uniform(0, 2 * PI, n)[:, None] + 6.0 * u * np.where(w % 2, 1, -1)[:, None]
    tx = np.sin(ra[w])[:, None] * rr[w][:, None] + np.cos(ph) * thick + 0.016 * np.sin(u * 7 + w[:, None] * 1.9)
    tz = np.cos(ra[w])[:, None] * rr[w][:, None] + np.sin(ph) * thick + 0.012 * np.sin(u * 6 + w[:, None] * 2.7)
    x = g[:, :1] * (1 + bulge) * (1 - gone) + tx * gone
    z = g[:, 1:] * (1 + bulge) * (1 - gone) + tz * gone
    P = np.stack([x, down, z], 2) + hc
    out = np.stack([x, np.zeros_like(x), z], 2) + 1e-4
    tone = (r.random(n) + 0.5 * np.sin(w * 7.7)) * 2
    parts, wd = [tone < 0.7, (tone >= 0.7) & (tone < 1.8), tone >= 1.8], r.uniform(0.0009, 0.0018, n)
    return [_ribbons(f"{name}{i}", parent, P[c], wd[c], mt, out[c]) for i, (c, mt) in enumerate(zip(parts, m))] + [_cap(name + "_cap", parent, hc, m[0])]


# ---------------------------------------------------------------- the room
def room(m, rng, sc):
    """Inside grandma's house: a corner, a table with an oilcloth, a shelf with enamel cups, the back of a chair. Corner at (RX+1.35, 2.3)."""
    x0, x1, y1, h = RX - 2.3, RX + 1.35, 2.3, 2.75
    for k in range(int((x1 - x0) / 0.158) + 1):
        V.box("r_plankb", (x0 + 0.158 * k, y1 + rng.uniform(-0.005, 0.005), h / 2), (0.151, 0.03, h), m["inner"], 0.004)
    for k in range(34):
        V.box("r_plankr", (x1 + rng.uniform(-0.005, 0.005), y1 - 0.09 - 0.158 * k, h / 2), (0.03, 0.151, h), m["inner"], 0.004)
        V.box("r_plankl", (x0, y1 - 0.09 - 0.158 * k, h / 2), (0.03, 0.151, h), m["inner"], 0.004)
    for k in range(27):
        V.box("r_floor", (x0 + 0.07 + 0.140 * k, 0.0, -0.02 + rng.uniform(-0.002, 0.002)), (0.133, 5.2, 0.04), m["board"], 0.004)
    V.box("r_ceil", ((x0 + x1) / 2, 0, h + 0.05), (4.0, 5.4, 0.04), m["wood"])
    for k in range(5):
        V.box("r_rafter", ((x0 + x1) / 2, -1.9 + 1.0 * k, h - 0.02), (4.0, 0.08, 0.10), m["wood"])
    for z in (0.09, 1.02):
        V.box("r_railb", ((x0 + x1) / 2, y1 - 0.025, z), (x1 - x0, 0.03, 0.07), m["wood"], 0.004)
    tx, ty = RX - 1.05, 1.72                                     # the table
    V.box("r_top", (tx, ty, 0.745), (1.05, 0.66, 0.03), m["maho"], 0.006)
    q = V.grid("r_cloth", 90, 70, lambda u, v: ((tx - 0.56 + 1.12 * u), (ty - 0.37 + 0.74 * v), 0.764 - 0.16 * (np.clip(np.maximum(np.abs(u - 0.5) * 1.12 - 0.525, np.abs(v - 0.5) * 0.74 - 0.33) / 0.04, 0, 1) ** 0.7) * (1 + 0.15 * np.sin(u * 40) * np.sin(v * 34))), m["oil"])
    q.modifiers.new("t", "SOLIDIFY").thickness = 0.002
    for sx in (-0.46, 0.46):
        for sy in (-0.27, 0.27):
            V.box("r_leg", (tx + sx, ty + sy, 0.365), (0.05, 0.05, 0.73), m["maho"], 0.006)
    pot = lambda x, y, z, p, mt: D.loft("r_pot", HU_rings([(z + a, b) for a, b in p], x, y), mt, None)    # noqa: E731
    pot(tx + 0.22, ty + 0.05, 0.766, ((0, 0.045), (0.004, 0.052), (0.085, 0.040), (0.092, 0.036), (0.100, 0.040), (0.175, 0.052), (0.180, 0.048), (0.205, 0.012), (0.222, 0.012), (0.226, 0.003)), m["tin"])      # a coffee pot
    D.tube("r_potarm", [Vector((tx + 0.265, ty + 0.05, 0.93)), Vector((tx + 0.33, ty + 0.05, 0.925)), Vector((tx + 0.325, ty + 0.05, 0.86))], 0.007, m["dark"], None)
    for x, y in ((-0.18, -0.08), (-0.02, 0.10)):
        pot(tx + x, ty + y, 0.766, ((0, 0.024), (0.004, 0.030), (0.050, 0.037), (0.052, 0.034), (0.008, 0.026)), m["enamel"])
    V.box("r_shelf", (RX - 0.95, y1 - 0.12, 1.52), (1.2, 0.20, 0.025), m["wood"], 0.005)
    for k in range(4):                                          # plates on edge
        o = D.loft("r_plate", [[(C(a) * r_, d, S(a) * r_) for a in [2 * PI * i / 44 for i in range(44)]] for d, r_ in ((0.0, 0.001), (0.0, 0.070), (-0.010, 0.095), (-0.013, 0.105), (-0.008, 0.106), (0.006, 0.070), (0.006, 0.001))], m["enamel"], None)
        o.location, o.rotation_euler = (RX - 1.38 + 0.27 * k, y1 - 0.055, 1.645), (0.20, 0, 0)
        g = D.tube("r_platerim", [Vector((C(a) * 0.106, -0.011, S(a) * 0.106)) for a in [2 * PI * i / 40 for i in range(41)]], 0.0022, m["rim"], o)
        g.name = "r_plate_rim"
    ch = rocker(m, "room_chair")
    ch.matrix_world = Matrix.Translation((RX + 0.10, 1.35, 0)) @ Matrix.Rotation(0.75, 4, "Z")
    return ch


def torch(sc, name="torch"):
    """The light of a phone, a hand's width beside the lens."""
    li = bpy.data.lights.new(name, "SPOT")
    li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = (0.93, 0.97, 1.0), math.radians(46), 0.55, 0.012
    o = bpy.data.objects.new(name, li)
    o.visible_camera = o.visible_glossy = False
    sc.collection.objects.link(o)

    def put(cam, e=0.0, aim=(0, 0, -1), off=(0.10, -0.12, 0.0), size=46):
        li.energy, li.spot_size = e, math.radians(size)
        o.matrix_world = cam @ Matrix.Translation(off) @ Vector(aim).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    return put

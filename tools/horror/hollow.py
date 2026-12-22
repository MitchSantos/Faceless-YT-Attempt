"""An Appalachian hollow in winter: a one-room log cabin (inside and out), three hounds' worth of dark woods, old Amos by his
fire, and the thing that wants its tail back: yellow eyes, tufted ears, long claws, black fur, and the tail itself."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector, noise

import detail as D
import village as V

R, PITCH = 0.108, 0.222                    # a wall log, and how far the next one sits above it
X0, X1, Y0, Y1, H = -2.1, 2.1, -2.6, 2.6, 2.35
GX, GW, GK = -1.55, 0.26, 3                # the gap between the logs in the far wall: middle, half width, below log GK
GZ = PITCH * GK + 0.010
DX, DW, DH = 1.02, 0.42, 1.86              # the door
BY0, BY1, BW, BT = -2.45, -0.30, 0.62, 0.52     # the bed: head, foot, half width, top
FB = 0.90                                  # top of the footboard
TX, TY = -0.52, 1.62                       # the table


# ---------------------------------------------------------------- logs
def log(name, a, b, r, m, seed=0, pinch=None, ends=None, parent=None):
    """A hewn log from a to b. pinch: (centre, half width, amount) in metres along it: a worn, thinner stretch."""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    d = d / L
    s = d.cross(Vector((0, 0, 1))).normalized()
    u = s.cross(d)
    n, k = 18, max(2, int(L / 0.10))
    vs = []
    for j in range(k + 1):
        x = L * j / k
        q = 1.0
        if pinch:
            q -= pinch[2] * math.exp(-(max(0, abs(x - pinch[0]) - pinch[1] * 0.7) / 0.09) ** 2)
        for i in range(n):
            t = 2 * math.pi * i / n
            f = 1 + 0.045 * noise.noise((math.cos(t) * 1.4 + seed * 3.1, math.sin(t) * 1.4, x * 1.3 + seed)) + 0.018 * noise.noise((math.cos(t) * 5, math.sin(t) * 5 + seed, x * 5))
            vs.append(tuple(a + d * x + s * math.cos(t) * r * f + u * math.sin(t) * r * f * q))
    fs = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(k) for i in range(n)]
    fs += [tuple(range(n)), tuple(k * n + i for i in range(n))[::-1]]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(m)
    if ends:
        me.materials.append(ends)
        me.polygons[-1].material_index = me.polygons[-2].material_index = 1
    for p in me.polygons[:-2]:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    o.parent = parent
    bpy.context.scene.collection.objects.link(o)
    return o


def logwall(name, a, b, n, m, clay, holes=(), gap=None, over=0.0, ends=None, z0=0.0, seed=0):
    """Logs from a to b (x, y), n courses. holes: (from, to, z0, z1) metres along the wall. gap: (centre, half width, course)."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    d = (b - a).normalized()
    L = (b - a).length
    for i in range(n):
        z = z0 + PITCH * (i + 0.5)
        for what in ("log", "clay"):
            zz = z if what == "log" else z0 + PITCH * i
            cuts = [(h[0], h[1]) for h in holes if h[2] - 0.02 < zz < h[3] + 0.02]
            if what == "clay" and gap and i == gap[2]:
                cuts.append((gap[0] - gap[1], gap[0] + gap[1]))
            p = -over
            for c in sorted(cuts) + [(L + over, L + over)]:
                if c[0] - p > 0.04:
                    if what == "log":
                        pn = (gap[0] - p, gap[1], 0.34) if gap and i in (gap[2], gap[2] - 1) and p < gap[0] < c[0] else None
                        log(name, a + d * p + Vector((0, 0, z)), a + d * c[0] + Vector((0, 0, z)), R, m, seed + i * 7 + p, pn, ends)
                    else:
                        q = a + d * (max(p, 0) + min(c[0], L)) / 2 + Vector((0, 0, zz))
                        V.box(name + "_clay", q, (min(c[0], L) - max(p, 0), 0.115, 0.085), clay, 0.012, (0, 0, math.atan2(d.y, d.x)))
                p = c[1]


def mats():
    lg = D.mat("h_log", (0.150, 0.098, 0.060), 0.88, (0.072, 0.045, 0.028), 5.5, 1.0)
    en = D.mat("h_logend", (0.235, 0.165, 0.100), 0.9, (0.130, 0.085, 0.050), 26, 0.6)
    cl = D.mat("h_clay", (0.205, 0.175, 0.135), 1.0, (0.115, 0.095, 0.070), 14, 0.9)
    wd = D.mat("h_wood", (0.135, 0.082, 0.047), 0.72, (0.070, 0.042, 0.025), 7, 0.6)
    fl = D.mat("h_floor", (0.120, 0.074, 0.044), 0.62, (0.060, 0.038, 0.024), 5, 0.7)
    ir = D.mat("h_iron", (0.050, 0.046, 0.042), 0.50, (0.085, 0.052, 0.032), 14, 0.6)
    ir.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.6
    return dict(log=lg, end=en, clay=cl, wood=wd, floor=fl, iron=ir)


# ---------------------------------------------------------------- the room
def room(X, rng, sc, M):
    """One room of logs. The bed's head is at the near wall (-Y); door and gap in the far wall; the hearth is out of the picture on the left."""
    wl = lambda pts: [(p[0] - X0, p[1] - X0, p[2], p[3]) for p in pts]    # noqa: E731
    n = 10
    logwall("h_far", (X + X0, Y1 + R), (X + X1, Y1 + R), n, M["log"], M["clay"], wl([(DX - DW - 0.04, DX + DW + 0.04, -1, DH)]), (GX - X0, GW, GK), 0.0, seed=1)
    logwall("h_left", (X + X0 - R, Y0), (X + X0 - R, Y1), n, M["log"], M["clay"], seed=40)
    logwall("h_right", (X + X1 + R, Y0), (X + X1 + R, Y1), n, M["log"], M["clay"], seed=80)
    logwall("h_near", (X + X0, Y0 - R), (X + X1, Y0 - R), n, M["log"], M["clay"], seed=120)
    k, x = 0, X0
    while x < X1:
        w = min(rng.uniform(0.17, 0.25), X1 - x)
        V.box("h_floorb", (X + x + w / 2, 0, -0.03 + rng.uniform(-0.003, 0.003)), (w - 0.006, Y1 - Y0 + 0.2, 0.06), M["floor"], 0.005, (0, rng.uniform(-0.004, 0.004), 0))
        x, k = x + w, k + 1
    for k in range(17):
        V.box("h_ceil", (X, Y0 + 0.16 + 0.32 * k, H + 0.12), (X1 - X0 + 0.3, 0.31, 0.05), M["wood"], 0.006)
    for y in (-1.5, 0.1, 1.7):
        log("h_beam", (X + X0 - 0.1, y, H + 0.0), (X + X1 + 0.1, y, H + 0.0), 0.085, M["log"], 200 + y)
    sh = D.mat("h_shell", (0.02, 0.018, 0.016), 1.0)
    for c, s in (((X + X0 - 0.30, 0, H / 2), (0.1, 6.2, H + 0.8)), ((X + X1 + 0.30, 0, H / 2), (0.1, 6.2, H + 0.8)), ((X, Y0 - 0.32, H / 2), (5.2, 0.1, H + 0.8)), ((X, 0, H + 0.22), (5.2, 6.2, 0.1)), ((X, 0, -0.14), (5.2, 5.6, 0.1))):
        V.box("h_shell", c, s, sh, 0.0)
    # the door: planks, two ledges, a bar; cold light under it
    for k in range(5):
        V.box("h_door", (X + DX - DW + DW * 0.2 + DW * 0.4 * k, Y1 + 0.05, 0.022 + DH / 2), (DW * 0.4 - 0.006, 0.05, DH - 0.045), M["wood"], 0.006, (0, 0, rng.uniform(-0.01, 0.01)))
    for z in (0.42, 1.46):
        V.box("h_doorb", (X + DX, Y1 + 0.012, z), (2 * DW - 0.06, 0.035, 0.12), M["wood"], 0.008)
    for s in (-1, 1):
        V.box("h_post", (X + DX + s * (DW + 0.05), Y1 + 0.03, DH / 2 + 0.03), (0.11, 0.17, DH + 0.06), M["wood"], 0.012)
        V.box("h_bracket", (X + DX + s * (DW - 0.02), Y1 - 0.045, 1.02), (0.05, 0.09, 0.15), M["iron"], 0.006)
    V.box("h_post", (X + DX, Y1 + 0.03, DH + 0.06), (2 * DW + 0.24, 0.18, 0.13), M["wood"], 0.012)
    V.box("h_bar", (X + DX, Y1 - 0.045, 1.02), (2 * DW + 0.16, 0.055, 0.095), M["log"], 0.012)
    slit = V.emit("h_slit", (0.42, 0.62, 1.0), 0.9)
    V.box("h_slit", (X + DX, Y1 + 0.13, 0.012), (2 * DW + 0.05, 0.01, 0.10), slit[0], 0.0)
    feet = [V.box("h_shade", (X + DX, Y1 + 0.10, 0.02), (0.13, 0.03, 0.12), sh, 0.02) for _ in range(2)]
    # the table: an empty bowl and a spoon
    for k in range(3):
        V.box("h_table", (X + TX, TY - 0.20 + 0.20 * k, 0.70), (1.02, 0.195, 0.035), M["wood"], 0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            V.box("h_tleg", (X + TX + sx * 0.43, TY + sy * 0.22, 0.34), (0.055, 0.055, 0.68), M["wood"], 0.008)
    ring = lambda cx, cy, p, n=40: [[(cx + math.cos(t) * r, cy + math.sin(t) * r, zz) for t in [2 * math.pi * i / n for i in range(n)]] for zz, r in p]    # noqa: E731
    tin = D.mat("h_tin", (0.30, 0.285, 0.26), 0.36, (0.16, 0.145, 0.125), 14, 0.25)
    tin.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.8
    cx, cy, s = X + TX + 0.06, TY - 0.10, 0.7175
    D.loft("h_bowl", ring(cx, cy, [(s, 0.050), (s + 0.004, 0.056), (s + 0.030, 0.082), (s + 0.046, 0.090), (s + 0.049, 0.088), (s + 0.034, 0.078), (s + 0.010, 0.050), (s + 0.008, 0.002)]), tin, None)
    D.tube("h_spoon", [Vector((cx + 0.115, cy - 0.10, s + 0.006)), Vector((cx + 0.125, cy - 0.01, s + 0.010)), Vector((cx + 0.130, cy + 0.045, s + 0.006))], 0.0042, tin, None)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=1, location=(cx + 0.132, cy + 0.066, s + 0.007))
    o = bpy.context.object
    o.name, o.scale = "h_spoon", (0.016, 0.026, 0.005)
    o.data.materials.append(tin)
    # the bed
    for yy, hh in ((BY0, 1.05), (BY1, FB)):
        for q in (-1, 1):
            V.box("h_bedpost", (X + q * (BW + 0.03), yy, hh / 2 + 0.03), (0.075, 0.075, hh + 0.06), M["wood"], 0.012)
        for z, w in ((0.42, 0.17), (0.62, 0.17), (hh - 0.10, 0.19)):
            V.box("h_bedboard", (X, yy, z), (2 * BW, 0.035, w), M["wood"], 0.010)
    for q in (-1, 1):
        V.box("h_bedside", (X + q * (BW + 0.02), (BY0 + BY1) / 2, 0.34), (0.04, BY1 - BY0, 0.14), M["wood"], 0.008)
    tick = D.mat("h_tick", (0.33, 0.30, 0.24), 0.95, (0.23, 0.21, 0.17), 30, 0.3)
    V.box("h_matt", (X, (BY0 + BY1) / 2, 0.42), (2 * BW - 0.03, BY1 - BY0 - 0.06, 0.16), tick, 0.05)
    cols = [(0.105, 0.030, 0.024), (0.150, 0.125, 0.090), (0.040, 0.055, 0.060), (0.120, 0.075, 0.032), (0.060, 0.040, 0.034)]
    qm = [D.mat(f"h_quilt{k}", c, 0.98, tuple(q * 0.70 for q in c), 34, 0.6) for k, c in enumerate(cols)]

    def quilt(u, v):
        q = (u - 0.5) * 2
        yy = BY1 - 0.045 - 1.45 * (1 - v)
        side = np.clip((np.abs(q) - 0.78) / 0.22, 0, 1)
        xx = np.sign(q) * np.minimum(np.abs(q) / 0.78, 1) * (BW - 0.005) + np.sign(q) * 0.012 * side
        a = np.abs(xx) / BW
        z = BT + 0.030 - 0.055 * side
        leg = 0.100 * np.exp(-(np.maximum(0, np.abs(a - 0.22) - 0.05) / 0.17) ** 2) * (1 - 0.35 * v)
        foot = 0.075 * np.exp(-((a - 0.25) / 0.15) ** 2) * np.exp(-((v - 0.84) / 0.060) ** 2)
        wr = 0.008 * np.sin(yy * 23 + 6 * q) * np.cos(yy * 7) + 0.012 * V.nz(xx, yy, 5)
        return X + xx, yy, z + (leg + foot + wr) * (1 - side) + 0.0045 * (np.abs(np.sin(q * 22)) * np.abs(np.sin(yy * 22))) ** 0.4
    o = V.grid("h_quilt", 150, 170, quilt, qm[0])
    for m in qm[1:]:
        o.data.materials.append(m)
    r2 = random.Random(8)
    plan = {}
    for p in o.data.polygons:
        i, j = p.index % 149, p.index // 149
        key = (i // 19, j // 19)
        p.material_index = plan.setdefault(key, r2.randrange(5))
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.012

    def light(name, kind, col, at, size, aim=None):
        li = bpy.data.lights.new(name, kind)
        li.color, li.energy = col, 0
        if kind == "POINT":
            li.shadow_soft_size = size
        else:
            li.size = size
        o = bpy.data.objects.new(name, li)
        o.location = at
        if aim:
            o.rotation_euler = Vector(aim).to_track_quat("-Z", "Y").to_euler()
        o.visible_camera = False
        sc.collection.objects.link(o)
        return o
    L = dict(fire=light("h_fire", "POINT", (1.0, 0.42, 0.13), (X - 1.72, -0.75, 0.52), 0.13), glow=light("h_glow", "AREA", (1.0, 0.50, 0.20), (X - 1.3, -1.5, 1.9), 1.0, (0.7, 1.0, -0.6)),
             moon=light("h_moon", "AREA", (0.40, 0.60, 1.0), (X + GX + 0.45, Y1 + 1.15, 1.25), 0.5, (-0.45, -1.0, -0.55)))
    return dict(feet=feet, slit=slit[1], **L)


# ---------------------------------------------------------------- fur
def fuzz(name, balls, n, rng, mat, parent, w=0.0016, tuft=0.0):
    """Fur over a union of ellipsoids: dict(c, r, L, lie) each; blades that would start inside another one are left out."""
    ar = np.array([(b["r"][0] * b["r"][1] + b["r"][1] * b["r"][2] + b["r"][0] * b["r"][2]) for b in balls])
    vs, fs = [], []
    for bi, b in enumerate(balls):
        c, r = np.array(b["c"], float), np.array(b["r"], float)
        k = int(n * ar[bi] / ar.sum() * b.get("dens", 1.0))
        d = rng.normal(size=(k, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        p = c + d * r
        keep = np.ones(k, bool)
        for bj, q in enumerate(balls):
            if bj != bi:
                keep &= (((p - np.array(q["c"])) / np.array(q["r"])) ** 2).sum(1) > 0.96
        p, d = p[keep], d[keep]
        nr = d / r
        nr /= np.linalg.norm(nr, axis=1)[:, None]
        lie = np.array(b.get("lie", (0, 0.7, -0.7)), float)
        t = lie - (nr @ lie)[:, None] * nr
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-6
        cl = np.array([[noise.noise((x * 24 + s * 9, y * 24, z * 24)) for s in range(3)] for x, y, z in p]) * 0.45
        g = t * 0.80 + nr * b.get("up", 0.50) + cl + rng.normal(size=p.shape) * 0.12
        g /= np.linalg.norm(g, axis=1)[:, None]
        L = b["L"] * rng.uniform(0.6, 1.2, len(p))
        s = np.cross(g, nr)
        s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9
        W = (w + 0.012 * L)[:, None] * s
        mid, tip, root = p + g * (L * 0.5)[:, None], p + g * L[:, None] + np.array((0, 0, -1.0)) * (L * 0.12)[:, None], p - nr * 0.003
        i0, F = len(vs), len(p)
        vs += np.concatenate([root - W, root + W, mid - W * 0.7, mid + W * 0.7, tip]).tolist()
        i = np.arange(F) + i0
        fs += np.stack([i, i + F, i + 3 * F, i + 2 * F], 1).tolist() + np.stack([i + 2 * F, i + 3 * F, i + 4 * F], 1).tolist()
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    o = bpy.data.objects.new(name, me)
    o.parent = parent
    bpy.context.scene.collection.objects.link(o)
    for b in balls:                                            # the skin under it
        bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=20, radius=1, location=b["c"])
        q = bpy.context.object
        q.name, q.scale, q.parent = name + "_skin", b["r"], parent
        q.data.materials.append(mat)
        q.data.polygons.foreach_set("use_smooth", np.ones(len(q.data.polygons), bool))
    return o


def furmats():
    a = D.mat("t_fur", (0.020, 0.016, 0.014), 0.52, (0.009, 0.007, 0.007), 30)
    a.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.45
    h = D.mat("t_claw", (0.34, 0.27, 0.17), 0.32, (0.16, 0.115, 0.070), 30, 0.1)
    return dict(fur=a, claw=h)


def empty(name):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    return e


FAR = Matrix.Translation((0, -400, 0))


class Thing:
    """What came in between the logs. The head looks along -Y; paws and tail are posed on their own."""

    def __init__(self, sc, M):
        rng = np.random.default_rng(5)
        self.M = M
        self.head = empty("t_head")
        face, back = dict(L=0.012, up=0.25), (0, 0.9, -0.2)
        fuzz("t_headfur", [
            dict(c=(0, 0, 0), r=(0.104, 0.112, 0.092), L=0.026, lie=back, up=0.35), dict(c=(0, -0.098, -0.036), r=(0.042, 0.052, 0.034), **face, lie=back),
            dict(c=(0.060, -0.035, -0.034), r=(0.050, 0.056, 0.050), L=0.045, lie=(0.8, 0.5, -0.5)), dict(c=(-0.060, -0.035, -0.034), r=(0.050, 0.056, 0.050), L=0.045, lie=(-0.8, 0.5, -0.5)),
            dict(c=(0, 0.075, -0.150), r=(0.105, 0.110, 0.150), L=0.060, lie=(0, 0.3, -0.9)), dict(c=(0, 0.200, -0.260), r=(0.175, 0.170, 0.210), L=0.075, lie=(0, 0.6, -0.8))], 15000, rng, M["fur"], self.head)
        er = random.Random(3)
        for s in (-1, 1):                                      # tall ears with long tufts
            rows = []
            for j in range(12):
                k = j / 11
                w, d = 0.036 * (1 - k) ** 0.8 + 0.0015, 0.013 * (1 - k) + 0.0012
                rows.append([(s * (0.060 + 0.030 * k) + math.cos(t) * w, 0.012 + 0.020 * k + math.sin(t) * d, 0.062 + 0.125 * k) for t in [2 * math.pi * i / 18 for i in range(18)]])
            D.loft("t_ear", rows, M["fur"], self.head)
            bm = bmesh.new()
            for q in range(150):
                k = er.uniform(0.05, 1.0) if q < 70 else 1.0
                p = Vector((s * (0.060 + 0.030 * k) + er.gauss(0, 0.6) * 0.030 * (1 - k), 0.004 + 0.020 * k, 0.062 + 0.125 * k))
                g = Vector((s * 0.35 + er.gauss(0, 0.20), er.gauss(0, 0.20), 1.0)).normalized()
                L = er.uniform(0.012, 0.026) if q < 70 else er.uniform(0.035, 0.075)
                e = g.cross(Vector((er.gauss(0, 1), er.gauss(0, 1), 0.1))).normalized() * 0.0013
                v = [bm.verts.new(x) for x in (p - e, p + e, p + g * L)]
                bm.faces.new(v)
            D.obj("t_eartuft", bm, M["fur"], self.head)
        self.eye, self.eye_b = V.emit("t_eye", (1.0, 0.50, 0.015), 1.0)
        self.eye_b.inputs["Roughness"].default_value = 0.1
        blk = D.mat("t_pupil", (0.004, 0.003, 0.003), 0.2)
        self.eyes = []
        for s in (-1, 1):
            e = empty("t_eyeball")
            e.parent, e.location = self.head, (s * 0.043, -0.088, 0.016)
            for nm, at, r, m in (("t_eye", (0, 0, 0), (0.0205, 0.0205, 0.0205), self.eye), ("t_slit", (s * 0.001, -0.0165, 0), (0.0032, 0.0060, 0.0150), blk)):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1, location=at)
                o = bpy.context.object
                o.name, o.scale, o.parent = nm, r, e
                o.data.materials.append(m)
                o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
            self.eyes.append(e)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=10, radius=1, location=(0, -0.150, -0.026))
        o = bpy.context.object
        o.name, o.scale, o.parent = "t_nose", (0.013, 0.010, 0.009), self.head
        o.data.materials.append(blk)
        self.paws = [self._paw(s, rng) for s in (-1, 1)]
        self.tail = Tail(M)

    def _paw(self, s, rng):
        """Claws forward (-Y) and down; the arm goes back (+Y) and down, out of sight."""
        e = empty("t_paw")
        toes = [dict(c=((k - 1.5) * 0.0205, -0.036 - 0.007 * (k in (1, 2)), -0.002), r=(0.0125, 0.021, 0.013), L=0.009, up=0.3, lie=(0, 0.9, 0.1)) for k in range(4)]
        fuzz("t_pawfur", [dict(c=(0, 0, 0), r=(0.041, 0.040, 0.022), L=0.016, up=0.35, lie=(0, 0.95, 0.1)), *toes, dict(c=(0, 0.052, -0.016), r=(0.030, 0.045, 0.027), L=0.034, lie=(0, 0.9, -0.3)),
                          dict(c=(0, 0.095, -0.075), r=(0.034, 0.038, 0.080), L=0.045, lie=(0, 0.3, -0.9)), dict(c=(0, 0.120, -0.190), r=(0.042, 0.046, 0.110), L=0.055, lie=(0, 0.3, -0.9))], 5200, rng, self.M["fur"], e)
        for k in range(4):
            x = (k - 1.5) * 0.0225
            pts = [Vector((x * 0.95, -0.050 - 0.007 * (k in (1, 2)), 0.002)), Vector((x * 1.10, -0.075 - 0.008 * (k in (1, 2)), 0.004)), Vector((x * 1.20, -0.094 - 0.008 * (k in (1, 2)), -0.012)), Vector((x * 1.22, -0.100 - 0.008 * (k in (1, 2)), -0.036))]
            f = D.bez(pts, 14)
            rows = []
            for i, p in enumerate(f):
                t = (f[min(i + 1, 14)] - f[max(i - 1, 0)]).normalized()
                a = t.cross(Vector((1, 0, 0))).normalized()
                r = 0.0058 * (1 - i / 14) ** 0.75 + 0.0004
                rows.append([p + Vector((1, 0, 0)) * math.cos(q) * r * 0.75 + a * math.sin(q) * r for q in [2 * math.pi * j / 12 for j in range(12)]])
            D.loft("t_claw", rows, self.M["claw"], e)
        return e

    def pose(self, m=None, lids=1.0, look=(0.0, 0.0), glow=1.0):
        self.head.matrix_world = m if m is not None else FAR
        for s, e in zip((-1, 1), self.eyes):
            e.scale = (1, 1, max(0.03, lids))
            e.rotation_euler = (math.radians(look[1]), 0, math.radians(look[0]))
        self.eye_b.inputs["Emission Strength"].default_value = 1.05 * glow

    def paw(self, i, m=None):
        self.paws[i].matrix_world = m if m is not None else FAR


class Tail:
    """A long, bushy black tail that follows any curve."""
    N, L = 60, 0.92

    def __init__(self, M, n=9000):
        rng = np.random.default_rng(9)
        self.prof = lambda s: 0.013 + 0.017 * np.sin(np.pi * np.clip(s, 0, 1) ** 0.8) ** 0.8    # bare radius along it  # noqa: E731
        k = 14
        s = np.repeat(np.linspace(0, 1, self.N), k)
        a = np.tile(2 * np.pi * np.arange(k) / k, self.N)
        body = np.stack([s, np.cos(a) * self.prof(s) * (s < 0.999), np.sin(a) * self.prof(s) * (s < 0.999)], 1)
        fs = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(self.N - 1) for i in range(k)] + [tuple(range(k))[::-1]]
        s, a = rng.uniform(0, 1, n) ** 0.92, rng.uniform(0, 2 * np.pi, n)
        c, sn = np.cos(a), np.sin(a)
        ln = (0.030 + 0.050 * np.sin(np.pi * np.clip(s, 0, 1)) ** 0.7 + 0.045 * np.clip((s - 0.85) / 0.15, 0, 1)) * rng.uniform(0.6, 1.2, n)
        r = self.prof(s) * 0.92
        q = rng.normal(size=(2, n)) * 0.25
        dn = np.stack([c * 0.55 + q[0], sn * 0.55 + q[1]], 1)
        al = 0.85                                              # the hair lies toward the tip
        w = 0.0017 + 0.010 * ln
        tw = np.stack([-sn, c], 1) * w[:, None]
        P0 = np.stack([c * r, sn * r], 1)
        mid, tip = P0 + dn * (ln * 0.5)[:, None], P0 + dn * ln[:, None]
        sm, st = s + al * ln * 0.5 / self.L, s + al * ln / self.L
        cat = lambda S, P: np.concatenate([S[:, None], P], 1)    # noqa: E731
        i0 = len(body)
        self.rest = np.concatenate([body, cat(s, P0 - tw), cat(s, P0 + tw), cat(sm, mid - tw * 0.7), cat(sm, mid + tw * 0.7), cat(st, tip)])
        i = np.arange(n) + i0
        fs += np.stack([i, i + n, i + 3 * n, i + 2 * n], 1).tolist() + np.stack([i + 2 * n, i + 3 * n, i + 4 * n], 1).tolist()
        me = bpy.data.meshes.new("t_tail")
        me.from_pydata(self.rest.tolist(), [], fs)
        me.materials.append(M["fur"])
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        self.me, self.ob = me, bpy.data.objects.new("t_tail", me)
        bpy.context.scene.collection.objects.link(self.ob)

    def pose(self, pts=None, s0=0.0, s1=1.0):
        """pts: control points of a smooth curve in the world; the stretch s0..s1 of the tail is spread over it."""
        if pts is None:
            self.ob.location = (0, -400, 0)
            return
        self.ob.location = (0, 0, 0)
        P = np.array([tuple(p) for p in pts], float)
        t = np.linspace(0, 1, len(P))
        u = np.linspace(0, 1, 160)
        import dstage
        C = np.stack([dstage.pchip(t, P, x) for x in u])
        C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
        T = np.gradient(C, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
        g = np.interp(np.linspace(0, ln[-1], 160), ln, u)
        ip = lambda A, x: np.stack([np.interp(x, u, A[:, k]) for k in range(3)], 1)    # noqa: E731
        s = self.rest[:, 0] * (s1 - s0) + s0
        x = np.interp(np.clip(s, 0, 1), np.linspace(0, 1, 160), g)
        c, d = ip(C, x), ip(T, x)
        c = c + d * ((s - np.clip(s, 0, 1)) * ln[-1])[:, None]
        up = np.array((0, 0, 1.0))
        a = np.cross(d, up)
        a /= np.linalg.norm(a, axis=1)[:, None] + 1e-6
        b = np.cross(a, d)
        co = c + a * self.rest[:, 1:2] + b * self.rest[:, 2:3]
        self.me.vertices.foreach_set("co", co.astype(np.float32).ravel())
        self.me.update()


# ---------------------------------------------------------------- the hatchet
def hatchet(M):
    """The edge of the blade is at the origin, pointing down (-Z); the handle runs back along +X and a little up."""
    e = empty("a_hatchet")
    st = D.mat("a_steel", (0.30, 0.295, 0.285), 0.34, (0.12, 0.105, 0.090), 20, 0.3)
    st.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.9
    prof = [((-0.052, 0.004), 0.0006), ((0.0, -0.002), 0.0006), ((0.052, 0.004), 0.0006), ((0.036, 0.045), 0.007), ((0.022, 0.082), 0.013), ((0.024, 0.128), 0.015), ((-0.024, 0.128), 0.015), ((-0.020, 0.082), 0.013), ((-0.032, 0.045), 0.007)]
    bm = bmesh.new()
    side = [[bm.verts.new((x, s * w, z)) for (x, z), w in prof] for s in (-1, 1)]
    n = len(prof)
    quads = [(0, 1, 8), (1, 2, 3), (1, 3, 8), (8, 3, 4, 7), (7, 4, 5, 6)]
    for q in quads:
        bm.faces.new([side[0][k] for k in q]), bm.faces.new([side[1][k] for k in reversed(q)])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((side[0][j], side[0][i], side[1][i], side[1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    D.obj("a_head", bm, st, e, shade=False)
    pts = [Vector((-0.040, 0, 0.106)), Vector((0.06, 0, 0.106)), Vector((0.20, 0, 0.116)), Vector((0.33, 0, 0.112)), Vector((0.43, 0, 0.098))]
    f = D.bez(pts, 24)
    rows = []
    for i, p in enumerate(f):
        r = (0.0125 if i < 18 else 0.0125 + 0.0045 * (i - 18) / 6) * (0.55 if i in (0, 24) else 1)
        rows.append([p + Vector((0, math.cos(q) * r * 0.78, math.sin(q) * r * 1.25)) for q in [2 * math.pi * k / 18 for k in range(18)]])
    D.loft("a_handle", rows, M["wood"], e)
    grip = empty("a_grip")
    grip.parent, grip.location, grip.rotation_euler = e, (0.34, 0, 0.110), (math.radians(-108), 0, 0)     # the forearm comes from your side, not up through the floor
    import plains as P
    P.fist(grip, (0.36, 0.235, 0.165))
    return e, grip


# ---------------------------------------------------------------- outside
def ground(rng):
    m = D.mat("w_snow", (0.60, 0.65, 0.74), 0.78, (0.50, 0.55, 0.64), 2.6, 0.5)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.3
    V.grid("w_snowg", 260, 300, lambda u, v: (-26 + 52 * u, -16 + 66 * v, snowz(-26 + 52 * u, -16 + 66 * v)), m)


def snowz(x, y):
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
    z = 0.14 * V.nz(x, y, 0.16) + 0.045 * V.nz(x, y, 0.8, 3) + 0.05 * np.clip(np.abs(x) - 3, 0, 9) * 0.6
    p = np.exp(-((x - 0.25 * np.sin(y * 0.35)) / 0.75) ** 2) * (y > -0.5) * (y < 24)        # the way to the woods, trodden flat
    b = np.clip((np.maximum(np.abs(x) - 2.6, np.maximum(-y - 5.6, y - 0.9))) / 1.2, 0, 1)
    return z * (1 - 0.8 * p) * b - 0.02 * p


def cabin(rng, sc, M):
    """From outside: the same logs, front wall at y = 0 facing +Y, a low shake roof under snow, a stone chimney, one lit window."""
    n, w, dp = 10, 4.3, 5.2
    h = PITCH * n
    holes = [(w / 2 - 0.42, w / 2 + 0.42, -1, 1.86), (w / 2 + 0.92, w / 2 + 1.50, 1.00, 1.62)]
    logwall("w_front", (-w / 2, 0), (w / 2, 0), n, M["log"], M["clay"], holes, None, 0.22, M["end"], seed=300)
    logwall("w_side", (-w / 2 + 0.11, -dp), (-w / 2 + 0.11, 0), n, M["log"], M["clay"], (), None, 0.20, M["end"], z0=PITCH / 2, seed=340)
    logwall("w_side", (w / 2 - 0.11, -dp), (w / 2 - 0.11, 0), n, M["log"], M["clay"], (), None, 0.20, M["end"], z0=PITCH / 2, seed=380)
    dark = D.mat("w_dark", (0.02, 0.016, 0.012), 1.0)
    V.box("w_back", (0, -0.16, h / 2), (w - 0.3, 0.02, h), dark)
    for k in range(5):
        V.box("w_door", (-0.336 + 0.168 * k, 0.02, 0.93), (0.160, 0.05, 1.82), M["wood"], 0.006)
    for z in (0.4, 1.45):
        V.box("w_doorb", (0, 0.055, z), (0.78, 0.03, 0.12), M["wood"], 0.006)
    for s in (-1, 1):
        V.box("w_jamb", (s * 0.47, 0.06, 0.95), (0.10, 0.22, 1.92), M["wood"], 0.010)
    V.box("w_jamb", (0, 0.06, 1.92), (1.06, 0.24, 0.12), M["wood"], 0.010)
    glow = V.emit("w_glow", (1.0, 0.47, 0.15), 3.6)[0]
    V.box("w_pane", (1.21, -0.03, 1.31), (0.56, 0.01, 0.60), glow)
    for q, e in (((0, 0), (0.030, 0.05, 0.60)), ((0, 0), (0.56, 0.05, 0.030)), ((-0.31, 0), (0.07, 0.24, 0.74)), ((0.31, 0), (0.07, 0.24, 0.74)), ((0, 0.34), (0.70, 0.24, 0.07)), ((0, -0.34), (0.74, 0.28, 0.07))):
        V.box("w_win", (1.21 + q[0], 0.05, 1.31 + q[1]), e, M["wood"], 0.006)
    sn = D.mat("w_roofsnow", (0.62, 0.67, 0.76), 0.8, (0.53, 0.58, 0.67), 3, 0.4)
    for s in (-1, 1):                                          # shakes under snow; the ridge runs front to back
        for j in range(8):
            for k in range(26):
                u = (j + 0.5) / 8
                V.box("w_shake", (s * (2.75 * (1 - u)), 0.55 - 6.2 * (k + 0.5) / 26 + rng.uniform(-0.01, 0.01), h + 0.02 + 1.18 * u), (0.44, 0.225, 0.022), M["wood"], 0.003, (0, s * 0.405, 0)) if j < 2 else None

        def f(u, v, s=s):
            x, y = s * 2.62 * u, 0.42 - 6.0 * v
            e = np.clip(np.minimum(np.minimum(v, 1 - v) * 24, (1 - u) * 14), 0, 1) ** 0.5
            return x, y, h + 1.21 - 0.43 * np.abs(x) + (0.17 + 0.06 * V.nz(x, y, 1.4, 2 + s)) * e
        V.grid("w_roofs", 60, 90, f, sn)
    for k in range(6):
        ww = 4.5 * (1 - k / 6.2) - 0.1
        log("w_gable", (-ww / 2, 0, h + PITCH * (k + 0.5) - 0.02), (ww / 2, 0, h + PITCH * (k + 0.5) - 0.02), R, M["log"], 420 + k, None, M["end"])
    st = [D.mat(f"w_st{k}", c, 0.95, tuple(q * 0.5 for q in c), 6, 0.9) for k, c in enumerate(((0.19, 0.175, 0.155), (0.13, 0.125, 0.115), (0.16, 0.14, 0.115)))]
    rocks = [D.rock_mesh(random.Random(690 + k), st[k % 3], 0.85) for k in range(9)]
    for z in np.arange(0.05, 4.1, 0.17):                       # the chimney on the left gable side
        ww = 0.62 if z < 1.7 else 0.40
        for a in range(4 if z < 1.7 else 3):
            for yy in (-1.0, -1.0 - 2 * ww * 0.7):
                D.put(rng.choice(rocks), -w / 2 - 0.42 + (a - 1.5) * ww * 0.48, yy + rng.uniform(-0.03, 0.03), z, (ww * 0.30, 0.15, 0.10), rng.uniform(-0.1, 0.1)).name = "w_chim"
    V.box("w_chimc", (-w / 2 - 0.42, -1.4, 2.0), (0.62, 0.75, 4.1), D.mat("w_mort", (0.035, 0.031, 0.027), 1.0))
    V.box("w_step", (0, 0.42, 0.05), (1.1, 0.40, 0.14), M["log"], 0.02)

    def light(name, col, at, size, aim):
        li = bpy.data.lights.new(name, "AREA")
        li.size, li.color, li.energy = size, col, 0
        o = bpy.data.objects.new(name, li)
        o.location, o.rotation_euler, o.visible_camera = at, Vector(aim).to_track_quat("-Z", "Y").to_euler(), False
        sc.collection.objects.link(o)
        return o
    return dict(win=light("w_winl", (1.0, 0.50, 0.18), (1.21, 0.22, 1.31), 0.5, (0, 1, -0.5)), door=light("w_doorl", (1.0, 0.50, 0.20), (0, 0.30, 1.45), 0.8, (0, 1, -0.34)))


def woods(rng, bark):
    m = D.mat("w_nomoss", (0.36, 0.41, 0.50), 0.95, (0.10, 0.10, 0.11), 9, 0.6)              # snow blown against the roots
    T = [D.tree_mesh(rng, bark, m) for _ in range(8)]
    spots = []
    for _ in range(2200):
        y = 7.0 + 40 * rng.random() ** 1.15
        x = rng.uniform(-1, 1) * (5 + 0.42 * y)
        if abs(x - 0.25 * math.sin(y * 0.35)) < (1.15 if y < 20 else 0.4) or any((x - a) ** 2 + (y - b) ** 2 < 1.15 ** 2 for a, b in spots):
            continue
        spots.append((x, y))
        D.put(rng.choice(T), x, y, float(snowz(x, y)[0]) - 0.05, rng.uniform(0.62, 1.05), rng.uniform(0, 6.283)).name = "w_tree"
        if len(spots) >= 150:
            break
    for x, y in ((-5.2, -1.5), (-6.4, 2.6), (5.6, -0.6), (6.6, 3.2), (-4.6, -7.0), (4.8, -7.5), (-1.8, -8.6), (1.6, -9.2), (-7.6, -5.0), (7.8, -4.6), (0.2, -11.5), (-3.6, -11.0), (3.7, -12.0)):
        D.put(rng.choice(T), x, y, float(snowz(x, y)[0]) - 0.05, rng.uniform(0.75, 1.1), rng.uniform(0, 6.283)).name = "w_tree"
    return spots


def tracks(rng):
    """Paw prints leading into the trees."""
    m = D.mat("w_print", (0.26, 0.31, 0.40), 0.95)
    e = empty("w_tracks")
    bm = bmesh.new()
    for lane in (-0.42, 0.05, 0.50):
        y = 1.0
        k = 0
        while y < 17:
            x = lane + 0.25 * math.sin(y * 0.35) + (0.07 if k % 2 else -0.07) + rng.uniform(-0.03, 0.03)
            z = float(snowz(x, y)[0]) + 0.006
            for dx, dy, r in ((0, 0, 0.030), (-0.024, 0.040, 0.013), (0, 0.050, 0.013), (0.024, 0.040, 0.013)):
                vs = [bm.verts.new((x + dx + math.cos(t) * r, y + dy + math.sin(t) * r * 1.2, z)) for t in [2 * math.pi * i / 10 for i in range(10)]]
                bm.faces.new(vs)
            y, k = y + rng.uniform(0.28, 0.40), k + 1
    o = D.obj("w_prints", bm, m, e)
    return e


class Snowfall:
    def __init__(self, rng, n=900):
        m = V.emit("w_flake", (0.55, 0.62, 0.75), 0.10)[0]
        bm = bmesh.new()
        self.H = 5.0
        for _ in range(n):
            x, y, z, r = rng.uniform(-7, 7), rng.uniform(1.0, 16), rng.uniform(0, self.H), rng.uniform(0.004, 0.009)
            for dz in (0, self.H):
                vs = [bm.verts.new((x + a, y, z + dz + b)) for a, b in ((-r, 0), (0, -r), (r, 0), (0, r))]
                bm.faces.new(vs)
        self.o = D.obj("w_flakes", bm, m)

    def set(self, t, on=True):
        self.o.location = (0.25 * math.sin(t * 0.4), 0, -((t * 0.55) % self.H)) if on else (0, -400, 0)


# ---------------------------------------------------------------- Amos
def amos(x, y, z0, rng):
    """The old man and his fire: loch.fireside with a felt hat, a faded red shirt, braces, and a cooking pot instead of a kettle."""
    import loch
    R_ = loch.fireside(x, y, z0, rng)
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] in ("kettle", "kettle_h", "kettle_s", "gf_cap", "gf_visor", "clock", "clock_ring", "clock_face", "clock_hand"):
            bpy.data.objects.remove(o)
    V.box("hearthfloor", (x, y - 2.3, z0 - 0.045), (5.0, 5.2, 0.05), D.mat("hearthdirt", (0.105, 0.085, 0.065), 1.0, (0.060, 0.050, 0.040), 9, 0.8), 0.0)
    tim = bpy.data.materials["htimber"]
    for k in range(15):                                        # a low plank ceiling on two beams, log walls either side
        V.box("hceil", (x, y - 0.12 - 0.33 * k, z0 + 2.42), (4.8, 0.32, 0.04), tim, 0.006)
    lg = bpy.data.materials.get("h_log") or tim
    for yy in (-0.62, -2.5, -4.2):
        log("hbeam", (x - 2.4, y + yy, z0 + 2.31), (x + 2.4, y + yy, z0 + 2.31), 0.085, lg, 500 + yy)
    for sx in (-1, 1):
        logwall("hside", (x + sx * 2.2, y - 4.8), (x + sx * 2.2, y - 0.02), 11, lg, bpy.data.materials.get("h_clay") or tim, seed=520 + sx * 20, z0=z0)
    w = bpy.data.materials["wool"].node_tree.nodes
    rp = next(k for k in w if k.type == "VALTORGB").color_ramp.elements
    rp[0].color, rp[1].color = (0.075, 0.022, 0.018, 1), (0.150, 0.045, 0.034, 1)
    head = R_["head"]
    felt = D.mat("felt", (0.060, 0.046, 0.034), 1.0, (0.030, 0.023, 0.018), 40, 0.6)
    ring = lambda a, b, oy, zz, f=None, n=72: [(math.cos(t) * a, oy + math.sin(t) * b, zz + (f(t) if f else 0)) for t in [2 * math.pi * i / n for i in range(n)]]    # noqa: E731
    sag = lambda k: (lambda t: k * (-0.016 * math.cos(2 * t) - 0.012 * max(0, -math.sin(t))))    # noqa: E731
    D.loft("gf_hat", [ring(0.100, 0.118, 0.004, 0.050), ring(0.185, 0.205, 0.0, 0.040, sag(1.0)), ring(0.187, 0.207, 0.0, 0.046, sag(1.0)), ring(0.106, 0.124, 0.004, 0.060), ring(0.104, 0.121, 0.004, 0.100), ring(0.098, 0.112, 0.002, 0.140), ring(0.080, 0.092, 0.0, 0.166),
                      ring(0.045, 0.060, -0.004, 0.162), ring(0.004, 0.006, -0.004, 0.156)], felt, head)
    band = D.mat("hatband", (0.030, 0.022, 0.018), 0.7)
    D.loft("gf_band", [ring(0.1075, 0.1255, 0.004, 0.061), ring(0.1068, 0.1245, 0.004, 0.084)], band, head, cap=False)
    cool = R_["cool"]                                          # what comes in behind us: enough for a back and a chair
    cool.location, cool.rotation_euler, cool.data.size = (x + 1.2, y - 4.3, z0 + 1.95), Vector((-0.9, 2.6, -0.95)).to_track_quat("-Z", "Y").to_euler(), 0.9
    cool.visible_camera, cool.data.color = False, (0.96, 0.82, 0.68)
    cx, cy = x - 0.16, y - 1.35
    br = D.mat("brace", (0.050, 0.036, 0.026), 0.6, (0.030, 0.021, 0.016), 20, 0.3)
    for s in (-1, 1):                                          # braces over the shoulders, crossing at the back
        D.tube("gf_brace", [Vector((cx - s * 0.055, cy - 0.180, z0 + 0.62)), Vector((cx + s * 0.02, cy - 0.176, z0 + 0.80)), Vector((cx + s * 0.085, cy - 0.158, z0 + 0.94)), Vector((cx + s * 0.105, cy - 0.080, z0 + 1.035)), Vector((cx + s * 0.095, cy + 0.045, z0 + 0.985)), Vector((cx + s * 0.085, cy + 0.095, z0 + 0.82))], 0.0105, br, None)
    # the pot
    ir = bpy.data.materials["hiron"]
    kx, ky = x - 0.10, y + 0.24
    rg = lambda p, n=48: [[(kx + math.cos(t) * r, ky + math.sin(t) * r, z0 + zz) for t in [2 * math.pi * i / n for i in range(n)]] for zz, r in p]    # noqa: E731
    D.loft("pot", rg([(0.400, 0.060), (0.405, 0.110), (0.435, 0.150), (0.500, 0.172), (0.570, 0.165), (0.610, 0.150), (0.622, 0.160), (0.634, 0.160), (0.636, 0.146), (0.600, 0.140), (0.560, 0.150), (0.545, 0.002)]), ir, None)
    st = D.mat("stew", (0.085, 0.040, 0.018), 0.22, (0.045, 0.020, 0.010), 24, 0.7)
    D.loft("pot_stew", rg([(0.588, 0.144), (0.592, 0.140), (0.594, 0.002)]), st, None)
    bub = []
    for k in range(9):
        a, r = k * 2.4, 0.115 * math.sqrt((k + 0.5) / 9)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1, location=(kx + r * math.cos(a), ky + r * math.sin(a), z0 + 0.592))
        o = bpy.context.object
        o.name = "pot_bubble"
        o.data.materials.append(st)
        bub.append((o, rng.uniform(0, 1), rng.uniform(0.010, 0.019)))
    D.tube("pot_bail", [Vector((kx - 0.158, ky, z0 + 0.620)), Vector((kx - 0.13, ky, z0 + 0.755)), Vector((kx, ky, z0 + 0.860)), Vector((kx + 0.13, ky, z0 + 0.755)), Vector((kx + 0.158, ky, z0 + 0.620))], 0.0062, ir, None)
    D.tube("pot_spoon", [Vector((kx + 0.06, ky - 0.03, z0 + 0.585)), Vector((kx + 0.13, ky - 0.09, z0 + 0.69)), Vector((kx + 0.185, ky - 0.155, z0 + 0.80))], 0.0095, bpy.data.materials["htimber"], None)
    return dict(R_, bubbles=bub, pot=(kx, ky, z0 + 0.59), at=(cx, cy, z0))

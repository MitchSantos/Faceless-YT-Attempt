"""The woman who rides along (one woman, many years), her lilies, the coat, and the cemetery."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import bengal as B
import birch as BI
import car as K
import detail as D
import hag as H
import village as V
import wheat as W

C, S, PI, FAR = math.cos, math.sin, math.pi, B.FAR
ss = K.ss


def sweep(name, pts, rad, m, parent, n=128, k=70, folds=0.05, seed=1, lap=0.0, hem=0.0, power=1.0):
    """Cloth round a spine that may bend: the front keeps its side. rad: (half width, half depth) at every point."""
    P = D.bez([Vector(p) for p in pts], k)
    rows = []
    for j, c in enumerate(P):
        t = (P[min(k, j + 1)] - P[max(0, j - 1)]).normalized()
        nn = Vector((1, 0, 0)).cross(t).normalized()
        u = j / k * (len(rad) - 1)
        i = min(int(u), len(rad) - 2)
        f = u - i
        f = f * f * (3 - 2 * f)
        w, d, fo = (rad[i][q] * (1 - f) + rad[i + 1][q] * f for q in range(3))
        flat = abs(t.y) * lap
        row = []
        for i in range(n):
            a = 2 * PI * i / n
            q = 1 + folds * fo * (S(a * 13 + 1.8 * noise.noise((C(a), S(a), j * 0.05 + seed))) * 0.55 + 1.3 * noise.noise((C(a) * 2.4, S(a) * 2.4, j * 0.06 + seed)))
            x, y = math.copysign(abs(C(a)) ** power, C(a)), math.copysign(abs(S(a)) ** power, S(a))
            dip = 1 - 0.30 * flat * math.exp(-(C(a) / 0.24) ** 2) * max(0, S(a)) + 0.42 * flat * max(0, S(a)) * (math.exp(-((C(a) - 0.50) / 0.26) ** 2) + math.exp(-((C(a) + 0.50) / 0.26) ** 2))      # two legs under it
            p = c + Vector((x * w * q, 0, 0)) + nn * y * d * q * dip
            if j == 0 and hem:
                p -= t * hem * noise.noise((C(a) * 5, S(a) * 5, seed))
            row.append(tuple(p))
        rows.append(row)
    o = D.loft(name, rows, m, parent, cap=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
    return o


def hair(name, parent, hc, m, kind, n, seed, width=0.0011):
    """Real strands in locks. kind "long": wet, to the shoulder blades; "waves": to the shoulder, a comb on one side; "bun": pinned up."""
    r = np.random.default_rng(seed)
    HRX = np.array((0.080, 0.098, 0.122)) * 1.045
    verts, faces = [], []
    locks = 150
    d = r.normal(size=(locks * 4, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    ok = (d[:, 2] > -0.42) & ~((d[:, 1] < -0.52) & (d[:, 2] < 0.60)) & ~((d[:, 1] < 0.02) & (d[:, 2] < 0.05))
    d = d[ok][:locks]
    st = 26
    for _ in range(n):
        q = d[r.integers(len(d))]
        v = q + r.normal(size=3) * 0.13
        v /= np.linalg.norm(v)
        if (v[1] < -0.50 and v[2] < 0.60) or v[2] < -0.5:
            continue
        side = 1.0 if v[0] > 0.10 else -1.0                     # the parting
        p = v * HRX
        P = [p.copy()]
        s_ = r.random()
        if kind == "bun":                                       # everything runs back to a knot low on the neck
            knot = np.array((0.0, 0.090, -0.066))
            loose = r.random() < 0.0035 and v[1] < 0.1
            for j in range(1, st):
                u = j / (st - 1)
                if loose:
                    e = v * (1 - u) + np.array((side * 0.95, -0.12, -0.55)) * u
                else:
                    e = v * (1 - u) + (knot / HRX + r.normal(size=3) * 0.02) * u + np.array((0, 0, -0.10 * S(PI * u)))
                e = e / np.linalg.norm(e) * (1.02 + 0.03 * S(PI * u) + 0.02 * s_)
                x = e * HRX
                if loose:
                    x = x + np.array((side * (0.004 + 0.006 * S(u * 9 + 6 * s_)), 0.030 * u, -0.045 * u * u))
                P.append(x)
        else:
            Lh = (0.40 if kind == "long" else 0.285) * r.uniform(0.80, 1.08)
            dirn = v * np.array((0.6, 0.6, 0.2)) + np.array((side * 0.35, 0.10, 0.10))
            g = np.array((q[0], q[1], 0)) / (np.hypot(q[0], q[1]) + 1e-6)
            for j in range(1, st):
                u = j / (st - 1)
                dirn = dirn * 0.70 + np.array((0, 0, -1.0)) * 0.30
                wv = (0.0045 if kind == "long" else 0.017) * S(u * (9 if kind == "long" else 15) + 5 * q[0] + 3 * q[1] + 0.5 * s_)
                p = p + dirn / np.linalg.norm(dirn) * Lh / (st - 1)
                x = p + g * wv * u ** 0.5 + (r.normal(size=3) * 0.0008)
                e = x / HRX
                R = np.linalg.norm(e)
                lim = 1.03 + 0.05 * s_
                if x[1] > -0.045 or x[2] > 0.02:
                    if R < lim:
                        x = e / R * lim * HRX
                    p = x - g * wv * u ** 0.5
                else:                                           # beside the face, not across it
                    if abs(x[0]) < 0.066:
                        x[0] = side * (0.066 + 0.012 * s_)
                        p = x.copy()
                if x[2] < -0.150:                               # it lies on the shoulders and down the back
                    zz = np.clip((-0.150 - x[2]) / 0.05, 0, 1)
                    lim = 0.066 + 0.030 * zz
                    rr = np.hypot(x[0], x[1] - 0.02)
                    if rr < lim:
                        x[:2] = np.array((0, 0.02)) + (x[:2] - np.array((0, 0.02))) / (rr + 1e-6) * lim
                        p = x.copy()
                    y0 = 0.075 + 0.030 * s_
                    if x[1] > 0 and x[1] < y0 * min(1, zz) and abs(x[0]) < 0.12:
                        x[1] = y0 * zz
                P.append(x)
            c = (d[np.argmin(((d - q) ** 2).sum(1))])
        P = np.array(P)
        t = np.gradient(P, axis=0)
        sd = np.cross(t, P + np.array((0, 0, 0.05)))
        sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9
        w = width * (0.5 if kind == "bun" and loose else 1.0) * (1 - 0.7 * np.linspace(0, 1, st) ** 2)[:, None]
        b = len(verts)
        verts += (P - sd * w).tolist() + (P + sd * w).tolist()
        faces += [(b + j, b + j + 1, b + st + j + 1, b + st + j) for j in range(st - 1)]
    if kind == "bun":
        for _ in range(n // 4):                                 # the knot itself
            a0, tilt, rr = r.uniform(0, 6.28), r.uniform(-1.0, 1.0), r.uniform(0.92, 1.05)
            a = a0 + np.linspace(0, 2.6, st)
            q = np.stack([np.cos(a) * 0.036, 0.024 + 0.024 * np.sin(a * 0.5 + tilt) * 0.6, np.sin(a) * 0.032], 1) * rr
            q = q @ np.array(Matrix.Rotation(tilt * 0.35, 3, "X")).T + np.array((0, 0.090, -0.066))
            t = np.gradient(q, axis=0)
            sd = np.cross(t, q - np.array((0, 0.090, -0.066)))
            sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9
            b = len(verts)
            verts += (q - sd * width).tolist() + (q + sd * width).tolist()
            faces += [(b + j, b + j + 1, b + st + j + 1, b + st + j) for j in range(st - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata((np.array(verts) + np.array(hc)).tolist(), [], faces)
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.parent = parent
    bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new()                                            # what lies under the strands
    bmesh.ops.create_uvsphere(bm, u_segments=60, v_segments=44, radius=1.025)
    lowest = -0.40 if kind != "bun" else -0.36
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < lowest or (v.co.y < -0.50 and v.co.z < 0.62) or (v.co.y < 0.0 and v.co.z < 0.04)], context="VERTS")
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.080, v.co.y * 0.098, v.co.z * 0.122)) + Vector(hc)
    cap = D.obj(name + "_cap", bm, m, parent)
    if kind == "bun":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=26, ring_count=18, radius=1, location=Vector(hc) + Vector((0, 0.089, -0.066)))
        k = bpy.context.object
        k.name, k.scale, k.parent = name + "_knot", (0.033, 0.024, 0.028), parent
        k.data.materials.append(m)
        return [o, cap, k]
    return [o, cap]


def age(o):
    """The years: folds beside the mouth, bags and crow's feet by the eyes, lines on the forehead, hollow cheeks. Works on the unit head."""
    seg = [((0.175, -0.20), (0.37, -0.50), 0.034, 0.030), ((0.40, -0.50), (0.35, -0.66), 0.036, 0.018), ((0.22, -0.085), (0.50, -0.085), 0.024, 0.016), ((0.24, -0.150), (0.46, -0.160), 0.026, 0.010),
           ((0.56, 0.055), (0.74, 0.130), 0.018, 0.014), ((0.57, 0.020), (0.76, 0.030), 0.018, 0.014), ((0.56, -0.015), (0.73, -0.065), 0.018, 0.013),
           ((0.0, 0.42), (0.42, 0.44), 0.020, 0.011), ((0.0, 0.515), (0.38, 0.525), 0.020, 0.010), ((0.0, 0.60), (0.30, 0.60), 0.020, 0.008), ((0.050, 0.20), (0.062, 0.33), 0.018, 0.012)]
    me = o.data
    n = len(me.vertices)
    keys = me.shape_keys.key_blocks
    dark = np.zeros(n)
    for k in keys:
        v = np.empty(n * 3)
        k.data.foreach_get("co", v)
        v = v.reshape(n, 3)
        x, z, fr = np.abs(v[:, 0]), v[:, 2], np.clip(-v[:, 1] * 4, 0, 1)
        d = 0.040 * np.exp(-((x - 0.62) / 0.16) ** 2 - ((z + 0.30) / 0.17) ** 2)
        for (x0, z0), (x1, z1), w, dep in seg:
            ax, az = x1 - x0, z1 - z0
            u = np.clip(((x - x0) * ax + (z - z0) * az) / (ax * ax + az * az), 0, 1)
            sag = -0.022 * np.sin(PI * u) if (z0 + z1) < 0 and abs(z1 - z0) < 0.05 else 0.0
            r_ = np.hypot(x - x0 - ax * u, z - z0 - az * u - sag)
            g = np.exp(-(r_ / w) ** 2) * (0.35 + 0.65 * np.sin(PI * np.clip(0.12 + 0.76 * u, 0, 1)))
            d = d + dep * g
            if k == keys[0]:
                dark = np.maximum(dark, 0.42 * g * fr)
        nr = v / (np.linalg.norm(v, axis=1)[:, None] + 1e-9)
        v = v - nr * (d * fr)[:, None]
        k.data.foreach_set("co", v.astype(np.float32).ravel())
    v = np.empty(n * 3)
    keys[0].data.foreach_get("co", v)
    me.vertices.foreach_set("co", v)
    vi = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", vi)
    for a in me.color_attributes:
        c = np.empty(len(a.data) * 4)
        a.data.foreach_get("color", c)
        c = c.reshape(-1, 4)
        c[:, :3] *= (1 - dark[vi])[:, None]
        a.data.foreach_set("color", c.ravel())
    me.update()


HAIRLINE = [(0, -0.665, 0.745), (0.34, -0.60, 0.72), (0.60, -0.51, 0.615), (0.785, -0.43, 0.44), (0.90, -0.345, 0.25), (0.955, -0.17, 0.215), (0.955, 0.08, 0.265), (0.93, 0.31, 0.12), (0.89, 0.44, -0.10), (0.76, 0.585, -0.30), (0.50, 0.76, -0.42), (0.22, 0.87, -0.44), (0, 0.90, -0.44)]


def pinned(name, parent, hc, m, seed):
    """Grey hair combed back from the hairline into a coiled bun low on the neck: overlapping locks with fine strands on them."""
    r = np.random.default_rng(seed)
    HL = np.array(HAIRLINE, float)
    R0 = np.array((0.080, 0.098, 0.122))
    kn = np.array((0.0, 0.925, -0.470))

    def start(q):                                               # q -1..1 round the hairline, 0 in the middle of the forehead
        x = abs(q) * (len(HL) - 1)
        a = min(len(HL) - 2, int(x))
        v = HL[a] + (HL[a + 1] - HL[a]) * (x - a)
        v = v * np.array((1 if q >= 0 else -1, 1, 1))
        return v / np.linalg.norm(v)

    def path(v, n, lift):
        c = v * 0.5 + kn * 0.5 + np.array((v[0] * 0.55, 0, 1.25 * max(0, v[2])))
        P = []
        for j in range(n):
            u = j / (n - 1)
            e = v * (1 - u) ** 2 + c * 2 * u * (1 - u) + kn * u * u
            P.append(e / np.linalg.norm(e) * (1.030 + lift + 0.035 * S(PI * min(1, u * 1.1)) + 0.03 * u * u) * R0)
        return np.array(P)

    verts, faces = [], []
    n = 30
    N = 118
    for i in range(N):                                          # the locks
        q = -1 + 2 * (i + 0.5) / N + r.normal() * 0.004
        P = path(start(q), n, r.uniform(-0.006, 0.014))
        t = np.gradient(P, axis=0)
        nr = P / R0 ** 2
        nr /= np.linalg.norm(nr, axis=1)[:, None]
        sd = np.cross(t, nr)
        sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9
        b = len(verts)
        for k in range(9):
            a = -1 + k / 4
            u = np.linspace(0, 1, n)[:, None]
            w = 0.0074 * (0.55 + 0.45 * np.minimum(1, u * 5)) * (1 - 0.45 * u)
            h = 0.0030 * (1 - a * a) + 0.00055 * math.cos(a * 11 + i) - 0.0010
            verts += (P + sd * w * a + nr * h * np.minimum(1, 0.25 + u * 6)).tolist()
        faces += [(b + k * n + j, b + k * n + j + 1, b + (k + 1) * n + j + 1, b + (k + 1) * n + j) for k in range(8) for j in range(n - 1)]
    for i in range(1500):                                       # single hairs, a few of them loose
        loose = i < 16
        q = r.uniform(-1, 1)
        P = path(start(q) + r.normal(size=3) * 0.02, n, r.uniform(0.020, 0.036))
        if loose:
            v = start((1 if i % 2 else -1) * r.uniform(0.28, 0.42))
            P = np.array([v * R0 * 1.04 + np.array((np.sign(v[0]) * (0.004 + 0.008 * S(2.4 * u + i)), 0.022 * u, -0.062 * u)) for u in np.linspace(0, 1, n)])
        t = np.gradient(P, axis=0)
        sd = np.cross(t, P)
        sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9
        w = (0.00055 * (1 - 0.6 * np.linspace(0, 1, n) ** 2))[:, None]
        b = len(verts)
        verts += (P - sd * w).tolist() + (P + sd * w).tolist()
        faces += [(b + j, b + j + 1, b + n + j + 1, b + n + j) for j in range(n - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata((np.array(verts) + np.array(hc)).tolist(), [], faces)
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.parent = parent
    bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new()                                            # what lies under the locks
    bmesh.ops.create_uvsphere(bm, u_segments=80, v_segments=60, radius=1.022)
    ok = lambda x, y, z: (y > 0.40 and z > -0.38) or (z > 0.34 and y > -0.05) or (z > 0.80 and y > -0.52)    # noqa: E731
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not ok(*v.co)], context="VERTS")
    for v in bm.verts:
        v.co = Vector((v.co.x * R0[0], v.co.y * R0[1], v.co.z * R0[2])) + Vector(hc)
    cap = D.obj(name + "_cap", bm, m, parent)
    X_ = Matrix.Rotation(math.radians(-28), 3, "X")             # the coil, flat against the back of the head
    at = Vector((0, 0.0905, -0.0590)) + Vector(hc)
    rows, C_ = [], []
    J = 120
    for j in range(J):
        u = j / (J - 1)
        th, rr = 4.4 * PI * u, 0.0275 * (1 - u) + 0.0035
        C_.append(Vector((rr * C(th), 0.002 + 0.017 * u, rr * S(th))))
    for j in range(J):
        u = j / (J - 1)
        t = (C_[min(J - 1, j + 1)] - C_[max(0, j - 1)]).normalized()
        y = Vector((0, 1, 0))
        x = y.cross(t).normalized()
        rad = 0.0128 * min(1, 0.4 + 6 * u) * (1 - 0.30 * u)
        rows.append([at + X_ @ (C_[j] + (x * C(a) + y * S(a)) * rad * (1 + 0.055 * S(7 * a + 9 * u * PI))) for a in [2 * PI * i / 44 for i in range(44)]])
    kn_ = D.loft(name + "_knot", rows, m, parent)
    return [o, cap, kn_]


def ear(name, parent, at, s, m):
    rows = []
    for j in range(16):
        u = j / 15
        a = math.radians(-70 + 250 * u)
        c = Vector((0.004 * S(PI * u), -C(a) * 0.0125 * (0.6 + 0.4 * S(PI * u)) * 1.0 + 0.004, S(a) * 0.0235 + 0.002))
        r_ = 0.0036 + 0.0014 * S(PI * u)
        rows.append([c + Vector((C(b) * r_ * 1.2, 0, 0)) + Vector((0, C(a), -S(a))).normalized() * S(b) * r_ for b in [2 * PI * i / 10 for i in range(10)]])
    o = D.loft(name, [[Vector((p.x * s, p.y, p.z)) for p in r_] for r_ in rows], m, parent)
    o.location, o.rotation_euler = at, (0.12, 0, s * 0.35)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=1, location=Vector(at) + Vector((-s * 0.004, 0.004, -0.002)))
    q = bpy.context.object
    q.name, q.scale, q.parent = name + "b", (0.004, 0.0115, 0.020), parent
    q.data.materials.append(m)
    return [o, q]


def skins(old=False):
    if old:
        return D.mat("h_old", (0.44, 0.305, 0.235), 0.55, (0.335, 0.205, 0.150), 62, 0.45)
    return D.mat("h_skin", (0.50, 0.335, 0.255), 0.48, (0.430, 0.275, 0.205), 34, 0.08)


class Girl:
    """seat=True sits (local origin where she sits), else stands. Faces -Y. pose(matrix, nod, turn, hands=[right, left] world matrices)."""

    def __init__(self, m, name, seat, old, styles, seed=1, strand=0.0011):
        self.seat, self.name = seat, name
        self.root = H.empty(name + "_root")
        sk, cl, cr = m["old" if old else "skin"], m["dress"], m["knit"]
        self.zs = zs = 0.545 if seat else 1.285                 # height of the shoulders
        if seat:
            self.dress = sweep("h_dress", [(0, -0.545, -0.42), (0, -0.560, -0.16), (0, -0.500, 0.045), (0, -0.300, 0.088), (0, -0.090, 0.090), (0, 0.030, 0.150), (0, 0.045, 0.300), (0, 0.020, 0.430), (0, 0.008, 0.520), (0, 0.004, 0.565)],
                               [(0.235, 0.100, 1.5), (0.215, 0.092, 1.3), (0.190, 0.088, 1.0), (0.185, 0.080, 0.8), (0.178, 0.086, 0.6), (0.158, 0.108, 0.5), (0.128, 0.094, 0.3), (0.160, 0.110, 0.3), (0.150, 0.086, 0.2), (0.075, 0.062, 0.1)], cl, self.root, lap=1.0, seed=seed)
        else:
            self.dress = sweep("h_dress", [(0, 0, 0.44), (0, 0, 0.62), (0, 0, 0.80), (0, 0, 0.93), (0, 0, 1.02), (0, -0.004, 1.12), (0, -0.002, 1.20), (0, 0.002, 1.265), (0, 0.002, 1.305)],
                               [(0.300, 0.250, 1.9), (0.255, 0.208, 1.7), (0.205, 0.162, 1.2), (0.158, 0.122, 0.7), (0.126, 0.096, 0.3), (0.152, 0.112, 0.3), (0.166, 0.104, 0.3), (0.146, 0.082, 0.2), (0.075, 0.062, 0.1)], cl, self.root, seed=seed, hem=0.012)
            self.legs = []
            for s in (-1, 1):                                   # legs and shoes, swinging from the hip
                lg = H.empty(name + "_leg", self.root, (0, 0, 0.70))
                self.legs.append(lg)
                D.loft("h_leg", [[(s * 0.075 + C(a) * r_, 0.012 + S(a) * r_, z) for a in [2 * PI * i / 20 for i in range(20)]] for z, r_ in ((0.055, 0.030), (0.12, 0.031), (0.28, 0.046), (0.40, 0.048), (0.60, 0.058))], sk, lg).location.z = -0.70
                rows = []
                for y, w, h, z0 in ((0.066, 0.018, 0.030, 0.0), (0.050, 0.030, 0.060, 0.0), (0.0, 0.034, 0.064, 0.0), (-0.06, 0.038, 0.044, 0.0), (-0.12, 0.036, 0.034, 0.0), (-0.160, 0.024, 0.026, 0.0), (-0.172, 0.008, 0.014, 0.004)):
                    rows.append([(s * 0.078 + C(a) * w, y, z0 + max(0, S(a) * 0.5 + 0.5) ** 0.6 * h) for a in [2 * PI * i / 22 for i in range(22)]])
                D.loft("h_shoe", rows, m["shoe"], lg).location.z = -0.70
        # a knitted cardigan, open in front, for the later years
        z0, z1 = (0.175, zs + 0.018) if seat else (0.86, zs + 0.018)
        rows = []
        prof = ([(0.0, 0.176, 0.128, 0.030), (0.35, 0.156, 0.120, 0.040), (0.62, 0.180, 0.130, 0.020), (0.85, 0.176, 0.108, 0.006), (0.95, 0.120, 0.080, 0.006), (1.0, 0.082, 0.066, 0.008)] if seat else
                [(0.0, 0.196, 0.156, 0.0), (0.35, 0.158, 0.128, 0.0), (0.65, 0.176, 0.132, -0.002), (0.86, 0.180, 0.112, 0.0), (0.955, 0.120, 0.080, 0.004), (1.0, 0.082, 0.066, 0.004)])
        for j in range(60):
            u = j / 59
            w, d, yc = D.interp(prof, u)
            op = math.radians(24 + 10 * (1 - u) + 8 * max(0, u - 0.8) / 0.2)
            row = []
            for i in range(110):
                a = -PI / 2 + op + (2 * PI - 2 * op) * i / 109
                f = 1 + 0.030 * noise.noise((C(a) * 3, S(a) * 3, u * 4 + seed)) + 0.012 * S(a * 9 + 3 * u) * (1 - u)
                row.append((C(a) * w * f, yc + S(a) * d * f, z0 + (z1 - z0) * u))
            rows.append(row)
        self.cardi = [D.loft("h_cardi", rows, cr, self.root, cap=False, closed=False)]
        self.cardi[0].modifiers.new("t", "SOLIDIFY").thickness = 0.006
        # a round collar
        rows = [[(C(a) * w, 0.002 + S(a) * d, z) for a in [math.radians(-84 + 348 * i / 60) for i in range(61)]] for w, d, z in ((0.056, 0.054, zs + 0.044), (0.072, 0.066, zs + 0.040), (0.100, 0.082, zs + 0.012), (0.108, 0.088, zs - 0.004))]
        self.collar = D.loft("h_collar", rows, m["linen"], self.root, cap=False, closed=False)
        self.collar.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        self.head = H.empty(name + "_head", self.root, (0, -0.006, zs + 0.050))
        hc = self.hc = Vector((0, -0.018, 0.120))
        D.tube("h_neck", [Vector((0, 0.010, -0.10)), Vector((0, 0.002, -0.02)), Vector((0, -0.006, 0.07))], 0.043, sk, self.head)
        have = set(bpy.data.objects)
        self.key = self.fac = None
        B.Woman.face(self, dict(m, dark=m["cut"]), hc, sk)
        for o in [o for o in bpy.data.objects if o not in have]:
            if o.name.startswith(("w_bindi", "w_hairc", "w_part", "w_ring", "w_kohl")):
                bpy.data.objects.remove(o)
            elif o.name.startswith("w_"):
                o.name = "h_" + o.name[2:]
        if old:
            age([o for o in self.head.children if o.name.startswith("h_face")][0])
        for s in (-1, 1):
            ear("h_ear", self.head, hc + Vector((s * 0.0785, 0.010, -0.006)), s, sk)
        self.hair = {k: pinned("h_hair_bun", self.head, hc, m["hair"], seed) if k == "bun" else hair("h_hair_" + k, self.head, hc, m["hair"], k, n, seed + i, strand) for i, (k, n) in enumerate(styles.items())}
        self.A = 0.258
        self.arms, self.hands, self.long, self.short = [], [], [], []
        for s in (-1, 1):
            u, f = H.empty(name + "_upper"), H.empty(name + "_fore")
            for par, r0, r1 in ((u, 0.0360, 0.0300), (f, 0.0305, 0.0205)):
                rs = [[(C(a) * r_, S(a) * r_ * 0.92, 0.014 - (self.A + 0.022) * j / 23) for a in [2 * PI * i / 26 for i in range(26)]]
                      for j, r_ in ((j, (r0 + (r1 - r0) * j / 23 + 0.0035 * S(PI * j / 23)) * (min(1, 0.55 + j / 6) if par is u else (1, 0.93, 0.80, 0.42)[max(0, j - 20)])) for j in range(24))]
                D.loft("h_arm", rs, sk, par)
            rs = [[(C(a) * r_ * (1 + 0.035 * S(8 * a)), S(a) * r_ * (1 + 0.035 * S(8 * a)), 0.030 - 0.130 * j / 11) for a in [2 * PI * i / 56 for i in range(56)]] for j, r_ in enumerate((0.020, 0.040, 0.050, 0.056, 0.059, 0.060, 0.060, 0.058, 0.054, 0.048, 0.043, 0.042))]
            q = D.loft("h_puff", rs, cl, u, cap=False)
            q.modifiers.new("t", "SOLIDIFY").thickness = 0.002
            self.short.append(q)
            for par, tab, L0, L1 in ((u, (0.026, 0.046, 0.0515, 0.052, 0.050, 0.048, 0.046, 0.045, 0.044), 0.034, 0.300), (f, (0.040, 0.0455, 0.045, 0.043, 0.041, 0.0385, 0.036, 0.0335, 0.0315), 0.026, 0.262)):
                rs = []
                for j in range(30):
                    r_ = np.interp(j / 29 * 8, range(9), tab)
                    rs.append([(C(a) * r_ * (1 + 0.05 * noise.noise((C(a) * 2, S(a) * 2, j * 0.35 + s))), S(a) * r_ * (1 + 0.05 * noise.noise((C(a) * 2 + 5, S(a) * 2, j * 0.35))), L0 - L1 * j / 29) for a in [2 * PI * i / 40 for i in range(40)]])
                q = D.loft("h_sleeve", rs, cr, par, cap=False)
                q.modifiers.new("t", "SOLIDIFY").thickness = 0.004
                self.long.append(q)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=30, ring_count=20, radius=0.0452, location=(0, 0, -self.A))    # the bent elbow
            q = bpy.context.object
            q.name, q.parent = "h_sleeve_el", u
            q.data.materials.append(cr)
            q.data.polygons.foreach_set("use_smooth", np.ones(len(q.data.polygons), bool))
            self.long.append(q)
            h = B.Hand(name + "_hand", sk, m["nail"], s=-s, size=0.94, thin=0.86 if old else 0.94, knob=0.20 if old else 0.05)
            self.arms.append((u, f)), self.hands.append(h)

    def parts(self):
        fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
        return [o for r in [self.root, *[x for a in self.arms for x in a], *[h.root for h in self.hands]] for o in fam(r) if o.type != "EMPTY"]

    def wear(self, style, cardigan):
        for k, v in self.hair.items():
            for o in v:
                o.hide_render = k != style
        for o in self.cardi + self.long:
            o.hide_render = not cardigan
        for o in self.short:
            o.hide_render = cardigan

    def look(self, yaw=0.0, pitch=0.0, lids=1.0, mouth=0.0):
        for g in self.gaze:
            g.rotation_euler = (math.radians(pitch), 0, math.radians(yaw))
        for e in self.lids:                                     # 1 open, 0 shut
            e.rotation_euler.x = math.radians(44 * (1 - lids) + 0.5 * pitch)
        self.key.value = self.fac.default_value = mouth

    def hide(self):
        for e in (self.root, *[x for a in self.arms for x in a], *[h.root for h in self.hands]):
            e.matrix_world = FAR

    def pose(self, M, nod=0.0, turn=0.0, tilt=0.0, hands=(None, None), hint=(0.55, 0.45, -0.60), step=None):
        if step is not None:                                    # metres walked
            ph = step / 0.31 * PI / 2
            M = M @ Matrix.Translation((0.010 * S(ph), 0, 0.012 * abs(C(ph)))) @ Matrix.Rotation(0.018 * S(ph), 4, "Y")
            for lg, q in zip(self.legs, (0, PI)):
                lg.rotation_euler.x = 0.30 * S(ph + q)
        elif not self.seat:
            for lg in self.legs:
                lg.rotation_euler.x = 0
        self.root.matrix_world = M
        self.head.rotation_euler = (nod, tilt, turn)
        R = M.to_3x3().normalized()
        for i, (u, f) in enumerate(self.arms):
            sd = (-1, 1)[i]
            sh = M @ Vector((sd * 0.146, 0.004, self.zs - 0.034))
            hm = hands[i]
            w = hm.translation.copy() if hm else sh + R @ Vector((sd * 0.060, -0.030, -(2 * self.A - 0.03)))
            v = w - sh
            L = min(v.length, 2 * self.A - 0.003)
            v = v.normalized()
            w = sh + v * L
            q = R @ Vector((sd * hint[0], hint[1], hint[2]))
            hp = q - v * q.dot(v)
            el = sh + v * L / 2 + hp.normalized() * math.sqrt(max(1e-6, self.A ** 2 - L * L / 4))
            u.matrix_world, f.matrix_world = H.Arm._frame(sh, el - sh, hp), H.Arm._frame(el, w - el, hp)
            if hm:
                hm = hm.copy()
                hm.translation = w
                self.hands[i].place(hm)
            else:
                self.hands[i].place(B.grip(w, w - el, R @ Vector((-sd, 0.15, 0))))


def mats(m):
    """Adds what she wears. The dress and the hair change colour with the years: see tint()."""
    m.update(skin=skins(), old=skins(True), nail=D.mat("h_nail", (0.58, 0.40, 0.33), 0.30, (0.54, 0.36, 0.29), 30), dress=D.mat("h_dressm", (0.6, 0.6, 0.55), 0.85, (0.5, 0.5, 0.45), 30, 0.25), knit=D.mat("h_knit", (0.15, 0.15, 0.16), 0.95, (0.11, 0.11, 0.12), 260, 0.10),
             linen=D.mat("h_linen", (0.62, 0.60, 0.54), 0.9, (0.54, 0.52, 0.46), 40, 0.2), shoe=D.mat("h_shoem", (0.05, 0.03, 0.022), 0.35, (0.03, 0.018, 0.014), 20, 0.1), hair=D.mat("h_hairm", (0.05, 0.03, 0.02), 0.36, (0.03, 0.018, 0.012), 90, 0.4),
             coral=D.mat("h_coral", (0.3, 0.1, 0.1), 0.5), gold=K._metal(D.mat("h_gold", (0.70, 0.46, 0.14), 0.25), 1.0),
             petal=D.mat("h_petal", (0.80, 0.79, 0.73), 0.50, (0.70, 0.71, 0.62), 18, 0.12), stem=D.mat("h_stem", (0.060, 0.120, 0.034), 0.45, (0.040, 0.085, 0.024), 20, 0.15), stamen=D.mat("h_stamen", (0.55, 0.22, 0.02), 0.8), ribbon=D.mat("h_ribbon", (0.40, 0.030, 0.032), 0.45, (0.33, 0.024, 0.026), 20),
             wool=D.mat("h_wool", (0.170, 0.128, 0.086), 0.95, (0.125, 0.092, 0.060), 240, 0.10), silk=D.mat("h_silk", (0.080, 0.050, 0.034), 0.40, (0.060, 0.038, 0.026), 20), button=D.mat("h_button", (0.040, 0.022, 0.014), 0.25))
    for k in ("hair",):
        q = m[k].node_tree.nodes["Principled BSDF"].inputs
        q["Specular IOR Level"].default_value = 0.55
    q = m["petal"].node_tree.nodes["Principled BSDF"].inputs
    q["Subsurface Weight"].default_value, q["Subsurface Radius"].default_value, q["Subsurface Scale"].default_value = 0.0, (0.01, 0.01, 0.006), 0.5
    return m


def tint(m, col, k=0.72):
    """New colour for a two-tone material."""
    rp = next(n for n in m.node_tree.nodes if n.type == "VALTORGB")
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (*[c * k for c in col], 1), (*col, 1)


def bouquet(name, m, rng, blooms=6):
    """White lilies tied with a red ribbon. The hand holds it at the origin; the flowers look up +Z."""
    e = H.empty(name)

    def bloom(at_, d, s, open_=1.0):
        q = H.empty(name + "_b", e)
        q.matrix_local = Matrix.Translation(at_) @ Vector(d).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(rng.uniform(0, 6.28), 4, "Z") @ Matrix.Scale(s, 4)
        for k in range(6):
            a, wide = k * PI / 3, 0.021 if k % 2 else 0.027
            u, v = np.meshgrid(np.linspace(0, 1, 22), np.linspace(-1, 1, 11))
            u, v = u.ravel(), v.ravel()
            w = wide * np.sin(np.pi * np.clip(u * 0.90 + 0.07, 0, 1)) ** 0.75 * (1 - 0.25 * u)
            r_ = 0.006 + (0.022 + 0.060 * open_) * u ** 1.7 + 0.004 * np.cos(v * 3) * u
            z = 0.098 * u - 0.052 * open_ * u ** 3.2
            r_ = r_ - 0.0095 * (v ** 2) * np.sin(np.pi * u) ** 0.5 + 0.0016 * np.sin(u * 30 + v * 5) * u * np.abs(v) - (0.002 if k % 2 else 0)
            x, y = r_, w * v
            P = np.stack([x * C(a) - y * S(a), x * S(a) + y * C(a), z], 1)
            i = np.arange(22 * 11).reshape(11, 22)
            F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
            me = bpy.data.meshes.new("h_petalm")
            me.from_pydata(P.tolist(), [], F.tolist())
            me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
            me.materials.append(m["petal"])
            o = bpy.data.objects.new("h_petal", me)
            o.parent = q
            bpy.context.scene.collection.objects.link(o)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.0009
        for k in range(6):
            a = k * PI / 3 + 0.5
            t = Vector((C(a) * 0.020, S(a) * 0.020, 0.074))
            D.tube("h_fil", [Vector((0, 0, 0.004)), Vector((C(a) * 0.007, S(a) * 0.007, 0.045)), t], 0.0007, m["stem"], q)
            D.tube("h_anther", [t + Vector((-S(a) * 0.005, C(a) * 0.005, 0.001)), t + Vector((S(a) * 0.005, -C(a) * 0.005, 0.001))], 0.0017, m["stamen"], q)
        D.tube("h_pistil", [Vector((0, 0, 0)), Vector((0.002, 0, 0.086))], 0.0013, m["stem"], q)
    for k in range(blooms + 2):
        a = 2.4 * k + 0.4
        rr = 0.020 + 0.050 * math.sqrt(k / (blooms + 1))
        top = Vector((C(a) * rr, S(a) * rr, 0.205 + 0.030 * C(k * 1.9) - 0.6 * rr))
        d = Vector((C(a) * rr * 11, S(a) * rr * 11, 1.0)).normalized()
        D.tube("h_stemt", [Vector((-C(a) * 0.012, -S(a) * 0.012, -0.135 - 0.02 * S(k * 3))), Vector((C(a) * 0.006, S(a) * 0.006, 0.0)), top - d * 0.05, top], 0.0029, m["stem"], e)
        if k < blooms:
            bloom(top, d, rng.uniform(0.92, 1.08), rng.uniform(0.65, 1.0))
        else:                                                   # two buds still shut
            D.loft("h_bud", [[tuple(top + (d.to_track_quat("Z", "Y").to_matrix() @ Vector((C(b) * r_ * (1 + 0.12 * C(3 * b)), S(b) * r_ * (1 + 0.12 * C(3 * b)), z)))) for b in [2 * PI * i / 18 for i in range(18)]] for z, r_ in ((0, 0.004), (0.016, 0.010), (0.040, 0.0125), (0.062, 0.0085), (0.074, 0.002))], m["petal"], e)
    for k in range(9):                                          # long leaves
        a, L = 2 * PI * k / 9 + rng.uniform(-0.3, 0.3), rng.uniform(0.13, 0.20)
        u, v = np.meshgrid(np.linspace(0, 1, 14), np.linspace(-1, 1, 5))
        u, v = u.ravel(), v.ravel()
        w, r_, z = 0.0105 * np.sin(np.pi * (0.10 + 0.86 * u)) * v, 0.008 + 0.095 * u ** 1.6, 0.010 + L * u - 0.075 * u ** 3
        i = np.arange(14 * 5).reshape(5, 14)
        F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        me = bpy.data.meshes.new("h_leafm")
        me.from_pydata(np.stack([r_ * C(a) - w * S(a), r_ * S(a) + w * C(a), z - 0.004 * np.abs(v)], 1).tolist(), [], F.tolist())
        me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
        me.materials.append(m["stem"])
        o = bpy.data.objects.new("h_leaf", me)
        o.parent = e
        bpy.context.scene.collection.objects.link(o)
    for z in (0.052, 0.060, 0.068):
        B.torus("h_tie", 0.0155, 0.0052, z, m["ribbon"], e, 1.0)
    for s in (-1, 1):
        D.tube("h_bow", [Vector((0, -0.016, 0.060)), Vector((s * 0.030, -0.030, 0.076)), Vector((s * 0.036, -0.032, 0.052)), Vector((0, -0.018, 0.058))], 0.0042, m["ribbon"], e, flat=1.0)
        D.tube("h_bow", [Vector((0, -0.018, 0.058)), Vector((s * 0.014, -0.034, 0.020)), Vector((s * 0.026, -0.030, -0.040))], 0.0046, m["ribbon"], e, flat=1.0)
    return e


def coat(name, m, prof, collar, sleeves, seed=1, openings=(16, 26), folds=1.0, square=1.0):
    """A man's wool overcoat over something. prof: (u, half width, half depth, z, y centre) from the collar down; collar: (half w, half d, z)."""
    e = H.empty(name)
    rows = []
    for j in range(90):
        u = j / 89
        w, d, z, yc = D.interp(prof, u)
        op = math.radians(openings[0] + (openings[1] - openings[0]) * u)
        row = []
        for i in range(150):
            q = i / 149
            a = -PI / 2 + op + (2 * PI - 2 * op) * q
            f = folds * u * (0.050 * S(a * 7 + 1.5 * noise.noise((C(a), S(a), seed))) + 0.060 * noise.noise((C(a) * 2.5, S(a) * 2.5, u * 2 + seed)))
            edge = max(0, 1 - min(q, 1 - q) / 0.05)
            ca, sa = (math.copysign(abs(q_) ** (1 + (square - 1) * min(1, u * 9)), q_) for q_ in (C(a), S(a)))    # squarer over a stone
            row.append((ca * w * (1 + f), yc + sa * d * (1 + f) - 0.010 * edge * (1 - 0.4 * u), z + (0.012 * noise.noise((C(a) * 4, S(a) * 4, 3)) if j == 89 else 0)))
        rows.append(row)
    o = D.loft("k_coat", rows, m["wool"], e, cap=False, closed=False)
    o.data.materials.append(m["silk"])
    t = o.modifiers.new("t", "SOLIDIFY")
    t.thickness, t.offset, t.material_offset = 0.007, 1.0, 0
    n = 150
    cw, cd, cz = collar                                          # the collar, folded over, and the lapels
    rows = []
    for r_, dz in ((0.0, 0.0), (0.004, 0.024), (0.014, 0.034), (0.030, 0.022), (0.050, -0.012), (0.056, -0.026)):
        rows.append([(C(a) * (cw + r_), S(a) * (cd + r_) + prof[0][4], cz + dz) for a in [math.radians(-90 + openings[0] + (360 - 2 * openings[0]) * i / 80) for i in range(81)]])
    D.loft("k_collar", rows, m["wool"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
    for s in (-1, 1):
        ed = [Vector(r_[0 if s > 0 else 149]) for r_ in o_rows(o, 90, 150)]
        L = []
        for j in range(4, 40):
            u = (j - 4) / 35
            p = ed[j]
            wd = 0.064 * (S(PI * min(1, u * 1.25 + 0.12)) if u < 0.7 else S(PI * min(1, u * 1.25 + 0.12)) * 0.9)
            L.append([p + Vector((s * wd * q, -0.012 - 0.006 * S(PI * q), 0.004 * q)) for q in (0, 0.25, 0.5, 0.75, 1.0)])
        D.loft("k_lapel", L, m["wool"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
        if s > 0:
            for j in (44, 58, 72):
                p = ed[j]
                b = D.loft("k_button", [[(C(a) * r_, y, S(a) * r_) for a in [2 * PI * i / 20 for i in range(20)]] for y, r_ in ((0.004, 0.0115), (-0.003, 0.0125), (-0.005, 0.0095))], m["button"], e)
                b.location = p + Vector((0.030, -0.012, 0))
    for s, pts in zip((-1, 1), sleeves):                         # empty sleeves
        P = D.bez([Vector(p) for p in pts], 30)
        rows = []
        for j, c in enumerate(P):
            u = j / 30
            t_ = (P[min(30, j + 1)] - P[max(0, j - 1)]).normalized()
            x = t_.cross(Vector((0, 1, 0))).normalized()
            y = x.cross(t_).normalized()
            rx, ry = 0.034 + 0.034 * min(1, u * 5) - 0.010 * u, (0.030 + 0.016 * min(1, u * 4)) * (1 - 0.45 * u)
            rows.append([c + x * C(a) * rx * (1 + 0.10 * noise.noise((C(a) * 2, S(a) * 2, u * 7 + s)) + 0.10 * S(u * 26 + 2 * C(a)) * u) + y * S(a) * ry * (1 + 0.10 * noise.noise((C(a) * 2, S(a) * 2 + 7, u * 7 + s))) for a in [2 * PI * i / 34 for i in range(34)]])
        D.loft("k_sleeve", rows, m["wool"], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
    return e


def o_rows(o, a, b):
    v = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", v)
    return v.reshape(a, b, 3).tolist()


SEATCOAT = dict(prof=[(0.0, 0.066, 0.064, 0.612, 0.004), (0.06, 0.112, 0.086, 0.585, 0.004), (0.13, 0.182, 0.116, 0.548, 0.006), (0.22, 0.212, 0.136, 0.485, 0.010), (0.50, 0.222, 0.148, 0.300, 0.030), (0.80, 0.236, 0.146, 0.150, 0.045), (1.0, 0.250, 0.130, 0.085, 0.055)],
                collar=(0.066, 0.064, 0.612), sleeves=[[(-0.185, -0.010, 0.520), (-0.246, -0.022, 0.40), (-0.258, -0.055, 0.24), (-0.262, -0.10, 0.12)], [(0.185, -0.010, 0.520), (0.246, -0.022, 0.40), (0.258, -0.055, 0.24), (0.262, -0.10, 0.12)]])
WALKCOAT = dict(prof=[(0.0, 0.066, 0.064, 1.352, 0.004), (0.045, 0.112, 0.086, 1.326, 0.004), (0.09, 0.184, 0.118, 1.290, 0.006), (0.16, 0.214, 0.140, 1.215, 0.010), (0.50, 0.262, 0.212, 0.86, 0.012), (0.80, 0.335, 0.292, 0.54, 0.010), (1.0, 0.375, 0.330, 0.34, 0.010)],
                collar=(0.066, 0.064, 1.352), sleeves=[[(-0.190, -0.005, 1.255), (-0.262, -0.012, 1.12), (-0.285, -0.020, 0.92), (-0.300, -0.030, 0.72)], [(0.190, -0.005, 1.255), (0.262, -0.012, 1.12), (0.285, -0.020, 0.92), (0.300, -0.030, 0.72)]])
SW, SH, SD = 0.250, 0.86, 0.055                                 # the stone: half width, height, half depth
STONECOAT = dict(square=0.50, openings=(34, 58), prof=[(0.0, 0.086, 0.064, SH + 0.022, 0.004), (0.05, 0.150, 0.074, SH - 0.006, 0.004), (0.12, 0.222, 0.082, SH - 0.062, 0.004), (0.18, 0.266, 0.090, SH - 0.135, 0.004), (0.45, 0.280, 0.100, SH - 0.36, 0.004), (0.80, 0.294, 0.114, SH - 0.53, 0.002), (1.0, 0.304, 0.124, 0.215, 0.0)],
                 collar=(0.086, 0.064, SH + 0.022), sleeves=[[(-0.215, -0.01, SH - 0.085), (-0.292, -0.040, SH - 0.22), (-0.312, -0.060, SH - 0.40), (-0.318, -0.055, SH - 0.62)], [(0.215, -0.01, SH - 0.085), (0.292, -0.040, SH - 0.22), (0.312, -0.060, SH - 0.40), (0.318, -0.055, SH - 0.62)]])


# ---------------------------------------------------------------- the cemetery
def tablet(name, w, h, d, m, seed, round_=1.0, rough=0.004):
    """A stone with a round head."""
    out = []
    n = 60
    for i in range(n):
        a = 2 * PI * i / n
        x = math.copysign(abs(C(a)) ** 0.18, C(a)) * w
        out.append((x, S(a)))
    prof = [(-w, -0.10)] + [(-w, h - w * 0.72 * round_)] + [(-w * C(b), h - w * 0.72 * round_ + S(b) * w * 0.72 * round_) for b in np.linspace(0.08, PI - 0.08, 26)] + [(w, h - w * 0.72 * round_)] + [(w, -0.10)]
    rows = []
    for k, y in ((0.965, -d), (0.99, -d + 0.006), (1.0, -d + 0.014), (1.0, d - 0.014), (0.99, d - 0.006), (0.965, d)):
        rows.append([(x * k + rough * noise.noise((x * 9, z * 9, seed)), y + rough * noise.noise((x * 7, z * 7, seed + 4)), (z - h * 0.4) * (k if z > 0 else 1) + h * 0.4) for x, z in prof])
    return D.loft(name, rows, m, None)


def yard(rng, m, sc):
    """Gate at y = GATE, the path runs on north; Danny's stone on the right of it, facing us. Returns the root and its parts."""
    r = H.empty("y_root")

    def zf(x, y):
        return -0.02 + 0.10 * V.nz(x, y, 0.22) * np.clip((np.abs(x - 0.2) - 1.0) / 2, 0, 1) - 0.03 * np.exp(-((np.abs(x - 0.2) - 1.0) / 0.2) ** 2)
    g = K.grid("y_ground", 110, 160, lambda u, v: ((u * 2 - 1) * 30, 4 + 60 * v, zf((u * 2 - 1) * 30, 4 + 60 * v)), m["grass"])
    g.parent = r
    p = K.grid("y_path", 12, 220, lambda u, v: (0.2 + (u * 2 - 1) * (0.92 + 0.07 * V.nz(v * 60, u * 0 + np.sign(u - 0.5) * 9, 0.8)), 3 + 50 * v, 0.012 + 0.012 * V.nz((u * 2 - 1), v * 50, 2.0) - 0.03 * np.abs(u * 2 - 1) ** 4), m["gravel"])
    p.parent = r
    K.grid("y_yardroad", 4, 30, lambda u, v: ((u * 2 - 1) * 14, -6 + 11.0 * v, 0 * u - 0.012), m["asphalt"]).parent = r
    # pillars, a little iron arch, two leaves standing open
    for s in (-1, 1):
        x = 0.2 + s * 1.62
        BI.slabs("y_pillar", [(Matrix.Translation((x, GATE_, 0.31 + 0.42 * k)), (0.52 - 0.004 * k, 0.52 - 0.004 * k, 0.415)) for k in range(5)] + [(Matrix.Translation((x, GATE_, 2.16)), (0.64, 0.64, 0.13)), (Matrix.Translation((x, GATE_, 0.05)), (0.62, 0.62, 0.22))], m["stone"], r)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=0.17, location=(x, GATE_, 2.38))
        o = bpy.context.object
        o.name, o.parent = "y_ball", r
        o.data.materials.append(m["stone"])
        bpy.ops.object.shade_smooth()
        leaf = H.empty("y_leaf", r, (x - s * 0.30, GATE_ + 0.05, 0))
        leaf.rotation_euler.z = s * math.radians(-72)            # they open away from us
        for k in range(9):
            q = -s * (0.06 + 0.15 * k)
            hh = 1.45 + 0.30 * S(PI * 0.5 * k / 8)
            D.tube("y_bar", [Vector((q, 0, 0.10)), Vector((q + 0.0005, 0, hh))], 0.010, m["iron"], leaf)
            D.tube("y_tip", [Vector((q, 0, hh)), Vector((q, 0, hh + 0.05)), Vector((q + 0.0004, 0, hh + 0.11))], 0.016, m["iron"], leaf)
        for z in (0.22, 0.80, 1.36):
            D.tube("y_bar", [Vector((0, 0, z)), Vector((-s * 1.28, 0, z + 0.0005))], 0.014, m["iron"], leaf)
        for k in range(46):                                      # the fence goes on and on
            q = x + s * (0.42 + 0.17 * k)
            D.tube("y_bar", [Vector((q, GATE_, 0.05)), Vector((q + 0.0005, GATE_, 1.28))], 0.009, m["iron"], r)
        for z in (0.24, 1.10):
            D.tube("y_bar", [Vector((x + s * 0.2, GATE_, z)), Vector((x + s * 8.2, GATE_, z + 0.0005))], 0.013, m["iron"], r)
    arch = [Vector((0.2 + 1.62 * C(a), GATE_, 2.42 + 0.62 * S(a))) for a in np.linspace(0.10, PI - 0.10, 16)]
    D.tube("y_arch", arch, 0.018, m["iron"], r), D.tube("y_arch", [Vector((0.2 + (q.x - 0.2) * 0.90, q.y, 2.42 + (q.z - 2.42) * 0.72)) for q in arch], 0.013, m["iron"], r)
    for k in range(2, 14):
        q = arch[k]
        D.tube("y_archs", [Vector((0.2 + (q.x - 0.2) * 0.90, q.y, 2.42 + (q.z - 2.42) * 0.72)), q], 0.008, m["iron"], r)
    # other people's stones
    kinds = [tablet(f"y_stone{k}", w, h, d, m["stone"], k + 3, q, 0.012) for k, (w, h, d, q) in enumerate(((0.30, 0.95, 0.06, 1.0), (0.36, 0.72, 0.08, 0.55), (0.24, 1.15, 0.07, 1.0), (0.42, 0.60, 0.10, 0.2)))]
    for o in kinds:
        o.location = (0, -300, 0)
    for iy in range(9):
        for ix in range(-5, 6):
            if ix == 0:
                continue
            x, y = 0.2 + ix * 1.95 + (0.45 if ix > 0 else -0.45) + rng.uniform(-0.25, 0.25), GATE_ + 3.6 + 2.75 * iy + rng.uniform(-0.35, 0.35)
            if abs(x - K.DX) < 1.45 and abs(y - K.DY) < 2.3 or rng.random() < 0.18:
                continue
            o = D.put(rng.choice(kinds).data, x, y, -0.02 + rng.uniform(-0.08, 0), rng.uniform(0.85, 1.12), rng.gauss(0, 0.10), rng.gauss(0, 0.05))
            o.parent = r
    T_ = [D.tree_mesh(rng, m["bark"], m["moss"]) for _ in range(3)]
    for x, y in ((-7.5, 20), (6.8, 31), (-4.6, 36), (9.5, 17), (-13, 30), (14, 38), (3.4, 42), (-9, 46), (18, 25), (-19, 20), (0.5, 52), (11, 50)):
        D.put(rng.choice(T_), x, y, -0.1, rng.uniform(0.8, 1.2), rng.uniform(0, 6.28)).parent = r
    tufts = D.tuft(rng, m["blade"], 26, 0.17, 0.55)
    sp = []
    for _ in range(5200):
        x, y = rng.gauss(0.2, 6), rng.uniform(5.4, 44)
        if abs(x - 0.2) < 1.02 or (abs(x - K.DX) < 0.34 and abs(y - K.DY) < 0.16):
            continue
        sp.append((x, y, -0.03, rng.uniform(0.6, 1.5), rng.uniform(0, 6.28)))
    W.scatter("y_tufts", tufts, sp).parent = r
    # his
    dn = tablet("y_danny", SW, SH, SD, m["marble"], 1, 0.9, 0.0016)
    dn.parent, dn.location = r, (K.DX, K.DY, 0)
    BI.slabs("y_foot", [(Matrix.Translation((K.DX, K.DY, 0.03)), (2 * SW + 0.14, 0.25, 0.10))], m["marble"], r)
    for s_, z, body in ((0.118, SH - 0.270, "DANNY"), (0.064, SH - 0.375, "1938 \u2013 1957"), (0.045, SH - 0.475, "MY BIG BROTHER")):
        K.text("y_words", body, s_, m["cut"], (K.DX, K.DY - SD + 0.0010, z), (PI / 2, 0, 0), r, 0.0022)
    return r


GATE_ = K.GATE

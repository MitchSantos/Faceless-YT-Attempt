"""A gold mine half a mile down (Nightmare Minutes EP28): a timbered tunnel, miners with a flame on the helmet, a pasty on a ledge, the
tommyknockers, a roof that comes down, the mouth of the mine at night, and a kitchen wall many years later.
The tunnel runs along +Y (the way out is -Y); the kitchen wall stands at x = KX, y = 0 and looks at -Y; the mouth of the mine is at x = GX."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import bengal as B  # noqa: E402
import birch as BI  # noqa: E402
import detail as D  # noqa: E402
import eire as E  # noqa: E402
import hag as H  # noqa: E402
import timber as W  # noqa: E402
import village as V  # noqa: E402

C, S, PI = math.cos, math.sin, math.pi
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, 0, -400))
Y0, Y1 = -9.0, 21.0                                             # the tunnel from end to end
LY, LZ = 3.42, 1.16                                             # the ledge in the right wall: where, how high
KX, GX = 60.0, 150.0
SETS = [-7.9 + 1.8 * k for k in range(16)]                      # the timber frames
fam, ease = W.fam, W.ease


def bx(name, c, s, m, par=None, bevel=0.004, rt=(0, 0, 0)):
    o = V.box(name, c, s, m, bevel, rt)
    o.parent = par
    return o


def ringed(tab, n=32, sq=1.0):
    return [[(C(a) * r, S(a) * r * sq, z) for a in [2 * PI * i / n for i in range(n)]] for z, r in tab]


# ---------------------------------------------------------------- stone
def _hash(I, k):
    q = np.sin(I @ np.array((127.1, 311.7, 74.7)) + 53.7 * k) * 43758.5453
    return q - np.floor(q)


def facets(P, size, seed=0.0, sharp=22.0):
    """Broken stone: every seed has its own tilted face, and a point follows the nearest ones. No jumps, only edges. Returns (offset, id)."""
    Q = P / size + seed
    I0 = np.floor(Q)
    best, out, wt, who = np.full(len(P), 9e9), np.zeros(len(P)), np.full(len(P), 1e-30), np.zeros(len(P))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                I = I0 + (dx, dy, dz)
                c = I + 0.5 + 0.42 * (2 * np.stack([_hash(I, k) for k in (1, 2, 3)], 1) - 1)
                d = ((Q - c) ** 2).sum(1)
                t = 2 * np.stack([_hash(I, k) for k in (4, 5, 6)], 1) - 1
                h = ((Q - c) * t).sum(1) * 0.55 + 0.5 * (2 * _hash(I, 7) - 1)
                q = d < best
                best, who = np.where(q, d, best), np.where(q, _hash(I, 8), who)
                w = np.exp(-sharp * d)
                out, wt = out + w * h, wt + w
    return out / wt * size, who


def soft(P, f, seed=0.0):
    """Slow waves, cheap: sums of sines in turned directions."""
    r = np.random.default_rng(int(seed * 7) + 3)
    out = np.zeros(len(P))
    for k in range(9):
        d = r.normal(size=3)
        d *= f * r.uniform(0.6, 1.6) / np.linalg.norm(d)
        out += np.sin(P @ d + r.uniform(0, 6.3))
    return out / 5


def mats():
    m = W.mats()
    a = lambda q, k=0.045: BI.air(q, k)    # noqa: E731
    brass = BI._metal(D.mat("k_brass", (0.62, 0.40, 0.13), 0.34, (0.34, 0.20, 0.07), 34, 0.25), 0.9)
    qz = a(D.mat("k_quartz", (0.62, 0.585, 0.52), 0.42, (0.40, 0.345, 0.27), 26, 0.5))
    m.update(
        stone=a(D.mat("k_stone", (0.300, 0.268, 0.240), 0.88, (0.130, 0.115, 0.105), 5.5, 0.9)), quartz=qz, floor=a(D.mat("k_floor", (0.175, 0.150, 0.125), 0.95, (0.082, 0.070, 0.060), 9, 1.0)),
        log=a(D.mat("k_log", (0.300, 0.200, 0.115), 0.9, (0.150, 0.095, 0.055), 10, 0.9)), board=a(D.mat("k_board", (0.330, 0.225, 0.130), 0.88, (0.175, 0.112, 0.064), 15, 0.7)),
        rail=a(BI._metal(D.mat("k_rail", (0.30, 0.24, 0.20), 0.45, (0.16, 0.090, 0.055), 40, 0.4), 0.7)), brass=brass,
        crust=D.mat("k_crust", (0.66, 0.385, 0.135), 0.55, (0.44, 0.205, 0.055), 34, 0.5), meat=D.mat("k_meat", (0.30, 0.165, 0.085), 0.8, (0.52, 0.40, 0.20), 90, 0.9),
        shell=a(D.mat("k_shell", (0.120, 0.072, 0.042), 0.42, (0.062, 0.037, 0.024), 26, 0.35), 0.03), clay=D.mat("k_clay", (0.36, 0.29, 0.22), 0.95, (0.24, 0.19, 0.145), 40, 0.6),
        wax=D.mat("k_wax", (0.70, 0.62, 0.45), 0.5, (0.56, 0.48, 0.33), 20), cloth=D.mat("k_cloth", (0.52, 0.50, 0.44), 0.95, (0.36, 0.34, 0.29), 60, 0.5),
        denim=a(D.mat("k_denim", (0.090, 0.112, 0.150), 0.95, (0.052, 0.066, 0.092), 120, 0.5), 0.03), khaki=a(D.mat("k_khaki", (0.225, 0.170, 0.100), 0.95, (0.145, 0.106, 0.064), 110, 0.5), 0.03))
    m["lamp"], m["lampk"] = V.emit("k_lamp", (1.0, 0.72, 0.36), 26.0)
    m["taper"], m["taperk"] = V.emit("k_taper", (1.0, 0.56, 0.18), 16.0)
    return m


def section(u):
    """Once round the tunnel, from the left foot over the roof to the right foot and back along the floor."""
    a = np.where(u < 0.72, PI * (1.06 - 1.12 * u / 0.72), 0) * 1.0
    x, z = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.62 * 1.14, 0.98 + 1.12 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.62
    e = (u - 0.72) / 0.28
    k = u >= 0.72
    x0, z0 = 1.14 * abs(math.cos(0.06 * PI)) ** 0.62, 0.98 - 1.12 * abs(math.sin(0.06 * PI)) ** 0.62
    x = np.where(k, x0 * (1 - 2 * e), x)
    z = np.where(k, z0 - 0.62 * np.sin(PI * np.clip(e, 0, 1)) ** 0.35, z)
    return x, z


class Drift:
    def __init__(self, m, rng):
        # sampling: fine round the ledge, coarse elsewhere
        ys = np.concatenate([np.arange(Y0, LY - 1.3, 0.050), np.arange(LY - 1.3, LY + 1.3, 0.0165), np.arange(LY + 1.3, Y1 + 0.05, 0.055)])
        us = np.concatenate([np.linspace(0, 0.40, 62, endpoint=False), np.linspace(0.40, 0.66, 92, endpoint=False), np.linspace(0.66, 1.0, 58)])
        U, Yy = np.meshgrid(us, ys)
        u, y = U.ravel(), Yy.ravel()
        x, z = section(u)
        P = np.stack([x, y, z], 1)
        O = np.stack([x / 1.14, 0 * y, (z - 1.0) / 1.1], 1)
        O /= np.linalg.norm(O, axis=1)[:, None]
        f1, _ = facets(P, 0.55, 3.1)
        f2, _ = facets(P, 0.19, 7.7)
        f3, _ = facets(P, 0.070, 1.3)
        fl = np.clip((z - 0.02) / 0.35, 0, 1)
        d = (0.42 * f1 + 0.42 * f2 + 0.40 * f3) * (0.25 + 0.75 * fl) + 0.05 * soft(P, 1.7, 1.0) * fl - 0.17 * fl * np.clip(np.abs(x) / 0.9, 0, 1) ** 2
        # the hole behind the ledge, a calmer wall round it
        side = np.clip((x - 0.7) / 0.2, 0, 1)
        calm = side * np.exp(-(((y - LY) / 0.55) ** 4) - ((z - LZ) / 0.42) ** 4)
        d = d * (1 - 0.62 * calm) - 0.045 * calm
        r = np.sqrt(((y - LY - 0.05) / 0.155) ** 2 + ((z - LZ - 0.10) / 0.150) ** 2) + 0.16 * soft(P, 13.0, 2.0)
        hole = np.clip((1.05 - r) / 0.32, 0, 1)
        d = d + side * 0.50 * hole * hole * (3 - 2 * hole)
        P = np.stack([x, y, z], 1) + O * d[:, None]
        P[:, 2] = np.maximum(P[:, 2], -0.030 + 0.030 * soft(P, 3.0, 4.0) + 0.018 * soft(P, 11.0, 5.0))
        nu, nv = len(us), len(ys)
        i = np.arange(nu * nv).reshape(nv, nu)
        F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        self.rock = E.solid("k_rock", P, F, m["stone"], None, False)
        me = self.rock.data
        me.materials.append(m["quartz"]), me.materials.append(m["floor"])
        c = P[F].mean(1)
        vein = np.abs(c[:, 2] - 1.45 - 0.42 * c[:, 0] - 0.30 * np.sin(0.42 * c[:, 1] + 0.6) - 0.10 * soft(c, 4.0, 6.0)) < 0.030 + 0.028 * soft(c, 2.2, 8.0)
        slab = D.rock_mesh(rng, m["stone"], 0.34)              # the ledge: a slab that sticks out of the wall, flat on top
        q = np.empty(len(slab.vertices) * 3)
        slab.vertices.foreach_get("co", q)
        q = q.reshape(-1, 3)
        a, _ = facets(q + 9, 0.6, 2.0)
        q = q * (1 + 0.55 * a[:, None])
        q = np.stack([1.02 + 0.265 * q[:, 0], LY + 0.40 * q[:, 1], np.minimum(LZ - 0.050 + 0.30 * q[:, 2], LZ - 0.004 + 0.004 * soft(q, 7.0, 3.0))], 1)
        slab.vertices.foreach_set("co", q.ravel())
        self.slab = bpy.data.objects.new("k_slab", slab)
        bpy.context.scene.collection.objects.link(self.slab)
        idx = np.where(c[:, 2] < 0.05, 2, np.where(vein & (c[:, 2] > 0.25), 1, 0))
        me.polygons.foreach_set("material_index", idx.astype(np.int32))
        # the end of the tunnel
        n = 60
        gx, gz = np.meshgrid(np.linspace(-1.5, 1.5, n), np.linspace(-0.2, 2.6, n))
        Q = np.stack([gx.ravel(), np.full(n * n, Y1 - 0.25), gz.ravel()], 1)
        a, _ = facets(Q, 0.5, 2.0)
        b, _ = facets(Q, 0.17, 5.0)
        Q[:, 1] += 0.9 * a + 0.8 * b
        i = np.arange(n * n).reshape(n, n)
        E.solid("k_face", Q, np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["stone"], None, False)
        # frames: two posts, a cap, boards behind them; every frame is its own thing, so that it can break
        self.sets = []
        for k, y in enumerate(SETS):
            e = H.empty(f"set{k}")
            parts = []
            for s in (-1, 1):
                p = H.empty(f"post{k}{s}", e)
                parts.append(p)
                r = 0.088 + 0.012 * rng.random()
                q = [(z, r * (1 + 0.05 * math.sin(3 * z + k)), 0.02 * math.sin(1.7 * z + s + k)) for z in np.linspace(-0.05, 1.86, 16)]
                D.loft("k_post", [[(s * (0.885 - 0.055 * zz / 1.86) + b_ + C(a) * rr * (1 + 0.045 * noise.noise((C(a) * 2, S(a) * 2 + k, zz * 1.4))), y + S(a) * rr * (1 + 0.045 * noise.noise((C(a) * 2 + 7, S(a) * 2 + k, zz * 1.4))), zz) for a in [2 * PI * i_ / 22 for i_ in range(22)]] for zz, rr, b_ in q], m["log"], p)
            cap = H.empty(f"cap{k}", e)
            parts.append(cap)
            r = 0.105 + 0.012 * rng.random()
            D.loft("k_cap", [[(xx, y + C(a) * r * (1 + 0.05 * noise.noise((xx * 1.5, C(a) * 2 + k, S(a) * 2))), 1.945 + S(a) * r * (1 + 0.05 * noise.noise((xx * 1.5, C(a) * 2 + 5, S(a) * 2 + k))) - 0.015 * (1 - (xx / 1.1) ** 2)) for a in [2 * PI * i_ / 22 for i_ in range(22)]] for xx in np.linspace(-1.08, 1.08, 16)], m["log"], cap)
            for j in range(5):                                  # boards from this cap to the next
                if rng.random() < 0.14:
                    continue
                xx = -0.74 + 0.37 * j + rng.uniform(-0.03, 0.03)
                bx("k_lag", (xx, y + 0.90, 2.075 + rng.uniform(-0.008, 0.014)), (0.27 + rng.uniform(-0.03, 0.05), 1.94, 0.034), m["board"], cap, 0.006, (0, rng.uniform(-0.04, 0.04), rng.uniform(-0.03, 0.03)))
            self.sets.append((e, parts, y))
        # rails and ties
        for s in (-1, 1):
            rows = []
            for y in np.arange(Y0, Y1 - 1.2, 0.35):
                x = s * 0.27 - 0.10 + 0.010 * math.sin(y * 1.3 + s)
                rows.append([(x - 0.017, y, 0.030), (x - 0.017, y, 0.036), (x - 0.006, y, 0.042), (x - 0.006, y, 0.066), (x - 0.013, y, 0.070), (x - 0.013, y, 0.084), (x + 0.013, y, 0.084), (x + 0.013, y, 0.070), (x + 0.006, y, 0.066), (x + 0.006, y, 0.042), (x + 0.017, y, 0.036), (x + 0.017, y, 0.030)])
            D.loft("k_railo", rows, m["rail"], None).data.polygons.foreach_set("use_smooth", [False] * (12 * (len(rows) - 1) + 2))
        for y in np.arange(Y0 + 0.2, Y1 - 1.4, 0.62):
            bx("k_tie", (-0.10 + rng.uniform(-0.02, 0.02), y, 0.010), (0.84, 0.115, 0.052), m["log"], None, 0.010, (0, 0, rng.uniform(-0.05, 0.05)))
        rk = [D.rock_mesh(rng, m["stone"], q) for q in (0.75, 0.55, 0.9)]
        for k in range(210):                                    # broken stone along the feet of the walls
            s = rng.choice((-1, 1))
            y = rng.uniform(Y0, Y1 - 0.6)
            sz = 0.018 + 0.070 * rng.random() ** 2.4
            x = s * rng.uniform(0.62, 1.02)
            if s > 0 and abs(y - LY) < 0.95 and x < 1.0:
                continue
            D.put(rk[k % 3], x, y, 0.35 * sz, sz, rng.uniform(0, 6), rng.uniform(-0.5, 0.5)).name = "k_rubble"

    def wall(self, y, z, s=1):
        """Where the right (s = 1) or left wall is at this height."""
        hit, p, *_ = self.rock.ray_cast(Vector((0, y, z)), Vector((s, 0, 0)))
        return p.x if hit else s * 1.1

    def rest(self):
        for e, parts, y in self.sets:
            for p in parts:
                p.matrix_world = Matrix.Identity(4)

    def broken(self, front, t, w=4.6):
        """The frames give way: front is how far (y) the fall has come toward -Y."""
        for k, (e, parts, y) in enumerate(self.sets):
            u = ease((y - front) / w)
            for i, p in enumerate(parts):
                if i < 2:
                    s = (-1, 1)[i]
                    piv = Vector((s * 0.86, y, 0))
                    p.matrix_world = tr(piv) @ rot(-s * (0.55 + 0.25 * S(k * 2.1)) * u ** 1.5, 4, "Y") @ rot(0.35 * S(k * 1.3 + i) * u, 4, "X") @ tr(-piv)
                else:
                    piv = Vector((0.9 * (1 if k % 2 else -1), y, 1.95))
                    p.matrix_world = tr((0, 0, -1.35 * u ** 2)) @ tr(piv) @ rot((0.55 if k % 2 else -0.55) * u ** 1.4, 4, "Y") @ rot(0.25 * u, 4, "X") @ tr(-piv)


class Fall:
    """The roof: stones that let go one after the other. set(front, t): everything above y > front is down or on its way."""

    def __init__(self, m, n=230, seed=4):
        rng = random.Random(seed)
        me = [D.rock_mesh(rng, m["stone"], q) for q in (0.8, 0.62, 0.95, 0.7)]
        self.r = []
        for k in range(n):
            o = D.put(me[k % 4], 0, 0, -400, 0.06 + 0.26 * rng.random() ** 1.7, rng.uniform(0, 6))
            o.name = "k_fall"
            o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
            self.r.append((o, rng.uniform(-0.92, 0.92), rng.uniform(-4.5, 15.5), rng.uniform(0, 0.55), rng.uniform(-3, 3), rng.uniform(-3, 3), rng.random()))

    def hide(self):
        for o, *_ in self.r:
            o.matrix_world = FAR

    def set(self, time_at, t):
        """time_at(y): when the fall reaches y."""
        for k, (o, x, y, dly, a, b, h) in enumerate(self.r):
            q = t - time_at(y) - dly
            if q < 0:
                o.matrix_world = FAR
                continue
            top, rest = 2.15, 0.10 + 0.95 * h * (1 - abs(x))
            z = top - 0.5 * 9.0 * q * q
            z, u = (z, q) if z > rest else (rest, math.sqrt(2 * (top - rest) / 9.0))
            s = (0.06 + 0.26 * ((k * 0.61803) % 1) ** 1.7)
            o.matrix_world = tr((x, y, z)) @ rot(a * u, 4, "X") @ rot(b * u, 4, "Y") @ Matrix.Scale(s, 4)


# ---------------------------------------------------------------- what a miner carries
class Lamp:
    """A carbide lamp: a brass can, a round dish and one white-yellow flame. The dish looks along -Y; the origin is the middle of the dish."""

    def __init__(self, m, name, par, at, k=1.0, e=170.0, cone=80):
        r = self.root = H.empty(name, par, at)
        r.scale = (k,) * 3
        fw = lambda tab, n=36: [[(C(a) * q, y, S(a) * q) for a in [2 * PI * i / n for i in range(n)]] for y, q in tab]    # noqa: E731
        D.loft("k_dish", fw(((0.010, 0.0065), (0.008, 0.016), (0.000, 0.0285), (-0.010, 0.0345), (-0.013, 0.0345), (-0.004, 0.0275), (0.004, 0.0150), (0.0055, 0.0040))), m["brass"], r)
        D.loft("k_can", [[(p[0], p[1] + 0.024, p[2]) for p in q] for q in ringed(((-0.046, 0.0190), (-0.044, 0.0205), (-0.012, 0.0205), (-0.010, 0.0225), (-0.002, 0.0225), (0.000, 0.0185), (0.024, 0.0165), (0.030, 0.0120), (0.031, 0.0050)))], m["brass"], r)
        self.fl = D.loft("k_flame", fw(((0.004, 0.0008), (-0.004, 0.0042), (-0.014, 0.0050), (-0.026, 0.0030), (-0.036, 0.0004)), 14), m["lamp"], r)
        self.fl.visible_shadow = False
        li = bpy.data.lights.new(name, "SPOT")
        li.spot_size, li.spot_blend, li.shadow_soft_size, li.color = math.radians(cone), 0.75, 0.022, (1.0, 0.74, 0.42)
        self.sp = bpy.data.objects.new(name + "_sp", li)
        self.sp.parent = r
        self.sp.matrix_local = tr((0, -0.050, 0)) @ Vector((0, -1, -0.16)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        lp = bpy.data.lights.new(name + "p", "POINT")
        lp.shadow_soft_size, lp.color = 0.02, (1.0, 0.66, 0.32)
        self.pt = bpy.data.objects.new(name + "_pt", lp)
        self.pt.parent, self.pt.location = r, (0, -0.075, 0.012)
        for o in (self.sp, self.pt):
            o.visible_glossy = False
            bpy.context.scene.collection.objects.link(o)
        self.e = e

    def set(self, k=1.0, t=0.0, seed=0.0):
        f = 1 + 0.05 * S(t * 23 + seed) * S(t * 7.1) + 0.03 * S(t * 41 + seed)
        self.sp.data.energy, self.pt.data.energy = self.e * k * f, 0.022 * self.e * k * f
        self.fl.scale = (1, f, 1) if k > 0.02 else (0, 0, 0)


def helmet(m, par, hc, name="helmet"):
    """The hard hat of the forties: pressed fibre, ribs over the crown, a turned brim, a bracket for the lamp."""
    e = H.empty(name, par, hc)
    rows = []
    for zz, a, b in ((0.034, 0.094, 0.113), (0.050, 0.0965, 0.1155), (0.080, 0.095, 0.113), (0.110, 0.086, 0.103), (0.136, 0.068, 0.082), (0.152, 0.044, 0.054), (0.160, 0.016, 0.020), (0.161, 0.001, 0.001)):
        rows.append([(C(t) * a * (1 + 0.020 * max(0, C(4 * t + PI)) ** 8), 0.004 + S(t) * b * (1 + 0.020 * max(0, C(4 * t + PI)) ** 8), zz + 0.004 * max(0, C(4 * t + PI)) ** 8) for t in [2 * PI * i / 80 for i in range(80)]])
    D.loft("k_shello", rows, m["shell"], e)
    rows = []
    for q, up in ((0.0, 0.002), (0.012, 0.000), (0.024, -0.006), (0.030, -0.009), (0.031, -0.013), (0.022, -0.010), (0.0, -0.006)):
        rows.append([(C(t) * (0.0935 + q * (1 + 0.45 * max(0, -S(t)))), 0.004 + S(t) * (0.1125 + q * (1 + 0.75 * max(0, -S(t)))), 0.040 + up - 0.10 * q * max(0, -S(t))) for t in [2 * PI * i / 80 for i in range(80)]])
    D.loft("k_brim", rows, m["shell"], e, cap=False)
    bx("k_bracket", (0, -0.113, 0.083), (0.034, 0.010, 0.042), m["rail"], e, 0.002, (0.10, 0, 0))
    return e


class Miner(W.Logger):
    def __init__(self, m, name, k=1.12, coat="denim", pants="khaki", hair="brown", beard=0.5, seed=1, hairs=5000, e=170.0):
        super().__init__(m, name, k, coat, pants, "cap", "felt2", hair, beard, seed, hairs, False)
        for o in list(self.head.children):
            if o.name.startswith(("l_cap", "l_visor")):
                bpy.data.objects.remove(o)
        self.hat = helmet(m, self.head, self.hc, name + "_hat")
        self.lamp = Lamp(m, name + "_lamp", self.hat, (0, -0.146, 0.086), 1.0, e)

    def parts(self):
        return [o for o in super().parts() if o.type != "LIGHT"]

    def run(self, M, s, nod=0.04, turn=0.0, stride=2.05):
        """s: metres run. Both feet leave the ground, the arms are bent and swing."""
        K, ph = self.k, s / stride
        ft = []
        for i in (0, 1):
            p = (ph + 0.5 * i) % 1.0
            a = 0.17 * stride / K
            if p < 0.34:                                        # on the ground
                u = p / 0.34
                y, z, r = -a + 2 * a * u, 0.10 * max(0, (u - 0.7) / 0.3) ** 2, -0.10 * max(0, 1 - u / 0.3) + 0.75 * max(0, (u - 0.6) / 0.4) ** 1.5
            else:                                               # heel up behind, knee through, foot down in front
                u = (p - 0.34) / 0.66
                e = u * u * (3 - 2 * u)
                y = a - 2 * a * e - 0.16 * S(PI * u) * (1 - 2 * u) * -1.0
                z = 0.10 * (1 - u) ** 2 + 0.40 * S(PI * min(1, u * 1.08)) ** 1.3 * (1 - 0.35 * u)
                r = 0.75 * (1 - u) + 0.55 * S(PI * u) - 0.10 * u
            ft.append(((-0.065, 0.065)[i], y, max(0, z), r))
        q = 2 * PI * ph
        drop = 0.050 + 0.030 * C(2 * q - 0.7)
        kw = dict(drop=drop, lean=0.20, nod=nod - 0.12, turn=turn, twist=0.12 * S(q + 0.6), feet=ft, hint=(0.35, 0.95, -0.35))
        self.pose(M, **kw)
        R3 = self.T.to_3x3().normalized()
        hands = []
        for i, sd in enumerate((-1, 1)):
            w = S(q + 0.6 + (0 if i else PI))
            p = self.shoulder(self.T, i) + R3 @ Vector((-sd * (0.02 + 0.05 * max(0, w)), -0.20 - 0.17 * w, -0.24 + 0.12 * w)) * K
            hands.append(B.grip(p, R3 @ Vector((-sd * 0.25, -1, 0.35 + 0.5 * w)), R3 @ Vector((-sd, -0.1, -0.1))))
        self.pose(M, hands=hands, **kw)


class Tommy(W.Logger):
    """Two feet tall, hands made for a man, a white beard, and a candle stuck to the hat with a lump of clay."""

    def __init__(self, m, name, k=0.41, coat="wool6", hair="white", seed=1, hairs=7000, e=7.0):
        super().__init__(m, name, k, coat, "pants", "felt", "felt2", hair, 1.0, seed, hairs, True)
        self.head.scale = (1.42, 1.42, 1.42)
        for h in self.hands:
            h.ob.scale = h.nob.scale = (2.05, 2.05, 1.70)
        hc = self.hc
        D.loft("k_lump", [[(hc.x + p[0], hc.y - 0.066 + p[1], hc.z + p[2]) for p in q] for q in ringed(((0.105, 0.018), (0.112, 0.027), (0.126, 0.027), (0.142, 0.018), (0.146, 0.010)), 20)], m["clay"], self.head)
        D.loft("k_stub", [[(hc.x + p[0], hc.y - 0.066 + p[1], hc.z + p[2]) for p in q] for q in ringed(((0.130, 0.0115), (0.186, 0.0110), (0.190, 0.0095), (0.187, 0.006)), 20)], m["wax"], self.head)
        self.fl = D.loft("k_taper", ringed(((0.000, 0.0012), (0.007, 0.0062), (0.016, 0.0070), (0.030, 0.0040), (0.046, 0.0004)), 14), m["taper"], self.head)
        self.fl.location, self.fl.visible_shadow = hc + Vector((0, -0.066, 0.188)), False
        li = bpy.data.lights.new(name + "_c", "POINT")
        li.shadow_soft_size, li.color = 0.012, (1.0, 0.58, 0.24)
        self.li = bpy.data.objects.new(name + "_c", li)
        self.li.parent, self.li.location, self.li.visible_glossy = self.head, hc + Vector((0, -0.090, 0.232)), False
        bpy.context.scene.collection.objects.link(self.li)
        self.e = e

    def light(self, k, t=0.0, seed=0.0):
        f = 1 + 0.10 * S(t * 9.3 + seed) * S(t * 4.7 + 2 * seed) + 0.04 * S(t * 21 + seed)
        self.li.data.energy = self.e * k * f
        self.fl.scale = (1, 1, f) if k > 0.02 else (0, 0, 0)

    def parts(self):
        return [o for o in super().parts() if o.type != "LIGHT"]


def pasty(name, m, par=None, a=-1.0, b=1.0, seed=1):
    """A folded pasty, 20 cm long along X, the crimp on the -Y side. a..b cuts a piece out of it: the end crust is 0.42..1."""
    e = H.empty(name, par)
    n, L = 60, 0.100
    rows = []
    for x in np.linspace(max(-0.995, a), min(0.995, b), n):
        w, h = 0.058 * (1 - abs(x) ** 2.3) ** 0.62, 0.046 * (1 - abs(x) ** 2.3) ** 0.60
        rows.append([(L * x, 0.010 + C(t) * w * (1 + 0.03 * noise.noise((x * 3, C(t), S(t) + seed))), max(0.0, 0.40 * h + S(t) * h * 0.72 * (1 + 0.05 * noise.noise((x * 4 + 3, C(t) * 2, S(t) * 2 + seed))))) for t in [2 * PI * i / 40 for i in range(40)]])
    D.loft("k_body", rows, m["crust"], e)
    for x, s in ((a, -1), (b, 1)):                              # what is inside, where somebody has bitten
        if abs(x) < 0.99:
            q = rows[0] if s < 0 else rows[-1]
            c = Vector((sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q), sum(p[2] for p in q) / len(q)))
            D.loft("k_bite", [[tuple(c + (Vector(p) - c) * f + Vector((s * dx, 0, 0))) for p in q] for f, dx in ((0.93, 0.0003), (0.90, 0.0012), (0.5, -0.003), (0.02, -0.004))], m["meat"], e, cap=False)
    pts = []
    for x in np.linspace(max(-0.97, a), min(0.97, b), 200):     # the crimp: a rope along the edge
        w = 0.058 * (1 - abs(x) ** 2.3) ** 0.62
        q = 2 * PI * x * 11
        pts.append((L * x * 1.03, 0.010 - w - 0.004 + 0.0045 * C(q), 0.016 + 0.0050 * S(q)))
    if len(pts) > 4:
        E.tubes("k_crimp", [pts], 0.0072, m["crust"], e, 10)
    return e


class Pail:
    """A round lunch pail with a lid and a wire handle."""

    def __init__(self, m):
        e = self.root = H.empty("pail")
        D.loft("k_pail", ringed(((0.0, 0.074), (0.002, 0.078), (0.150, 0.080), (0.152, 0.083), (0.156, 0.083), (0.156, 0.078), (0.010, 0.074), (0.008, 0.002)), 48), m["tin"], e, cap=False)
        D.tube("k_bail", [Vector((-0.083, 0, 0.140)), Vector((-0.080, -0.05, 0.16)), Vector((-0.04, -0.105, 0.165)), Vector((0.04, -0.105, 0.165)), Vector((0.080, -0.05, 0.16)), Vector((0.083, 0, 0.140))], 0.0024, m["tin"], e)
        c = self.cloth = H.empty("pailcloth", e)
        n = 40
        g = np.linspace(-1, 1, n)
        X, Y = np.meshgrid(g, g)
        r = np.sqrt(X ** 2 + Y ** 2)
        Zz = np.where(r < 0.62, 0.150 + 0.010 * np.sin(7 * X + 2 * Y), 0.158 - 0.13 * np.clip(r - 0.66, 0, 1)) + 0.006 * np.sin(9 * X - 4 * Y) + 0.005 * np.sin(8 * Y + 3 * X)
        Q = np.stack([X * 0.125, Y * 0.125, Zz], -1).reshape(-1, 3)
        i = np.arange(n * n).reshape(n, n)
        o = E.solid("k_napkin", Q, np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["cloth"], c)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.003


def sticking_tommy(m, at, y_dir=-1):
    """The miner's candlestick: an iron spike driven into the post, a loop, a candle."""
    e = H.empty("stick")
    e.matrix_world = tr(at)
    D.tube("k_spike", [Vector((0.10, 0, 0)), Vector((0.02, 0, 0)), Vector((-0.08, 0, 0.0)), Vector((-0.105, 0.0, 0.022)), Vector((-0.12, 0, 0.0))], 0.0045, m["rail"], e)
    D.loft("k_loop", ringed(((-0.022, 0.0155), (-0.020, 0.0175), (0.022, 0.0175), (0.024, 0.0155)), 24), m["rail"], e, cap=False).location = (-0.045, -0.020, 0)
    D.loft("k_dip", ringed(((-0.030, 0.0135), (0.085, 0.0130), (0.092, 0.0110), (0.089, 0.0070)), 24), m["wax"], e).location = (-0.045, -0.020, 0)
    fl = D.loft("k_dipf", ringed(((0.0, 0.0014), (0.008, 0.0066), (0.018, 0.0076), (0.034, 0.0044), (0.052, 0.0004)), 16), m["taper"], e)
    fl.location, fl.visible_shadow = (-0.045, -0.020, 0.094), False
    li = bpy.data.lights.new("k_dipl", "POINT")
    li.shadow_soft_size, li.color = 0.014, (1.0, 0.56, 0.22)
    lo = bpy.data.objects.new("k_dipl", li)
    lo.parent, lo.location, lo.visible_glossy = e, (-0.060, -0.030, 0.125), False
    bpy.context.scene.collection.objects.link(lo)

    def put(k, t=0.0):
        f = 1 + 0.07 * S(t * 8.7) * S(t * 3.9 + 1) + 0.03 * S(t * 19)
        li.energy, fl.scale = k * f, (1, 1, f) if k > 0 else (0, 0, 0)
    return e, put


class Dust:
    """Dust in the lamp light, grit that trickles from a joint, and the cloud that follows a fall."""

    def __init__(self, m):
        r = np.random.default_rng(9)
        gm, _ = V.emit("k_mote", (1.0, 0.80, 0.55), 0.55)
        self.a = E.Specks("k_motes", 260, gm, 0.0016, 3, 0.8)
        self.p, self.q = r.random((260, 3)), r.random((260, 3))
        self.g = E.Specks("k_grit", 420, m["stone"], 0.0042, 5, 0.5)
        self.gr = r.random((420, 5))
        self.c = E.Puffs("k_cloud", 34, True)

    def motes(self, t, at, box=(2.2, 3.0, 2.2), k=1.0):
        b = np.array(box)
        p = self.p * b
        p[:, 2] = (p[:, 2] - 0.030 * (0.5 + self.q[:, 0]) * t) % b[2]
        p[:, 0] += 0.05 * np.sin(0.7 * t + 6.3 * self.q[:, 1])
        p[:, 1] += 0.05 * np.sin(0.5 * t + 6.3 * self.q[:, 2])
        p = p + np.array(at) - b / 2
        p[self.q[:, 1] > k] = (0, 0, -400)
        self.a.set(p, 0.2 * t)

    def grit(self, bursts, t, floor=0.02):
        """bursts: (moment, place, spread x, spread y, strength 0..1)."""
        P = np.tile(np.array((0.0, 0.0, -400.0)), (420, 1))
        n = 420 // max(1, len(bursts))
        for k, (t0, at, sx, sy, amt) in enumerate(bursts):
            r = self.gr[k * n:(k + 1) * n]
            q = t - t0 - 0.55 * r[:, 0] ** 2
            ok = (q > 0) & (r[:, 4] < amt)
            z = at[2] - 0.15 * q - 4.4 * q * q
            p = np.stack([at[0] + sx * (2 * r[:, 1] - 1) * (1 + q), at[1] + sy * (2 * r[:, 2] - 1) - 0.12 * r[:, 3] * q, np.maximum(z, floor)], 1)
            P[k * n:(k + 1) * n][ok] = p[ok]
        self.g.set(P, 1.5 * t)

    def hide(self):
        self.a.set(), self.g.set(), self.c.hide()


class Sparks:
    """Lamps too far away to see who carries them. set(list of places, camera, size)."""

    def __init__(self, m, n):
        self.o = []
        for k in range(n):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=1)
            o = bpy.context.object
            o.name = "k_spark"
            o.data.materials.append(m["taper"])
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
            self.o.append(o)

    def set(self, P=(), r=0.02, t=0.0):
        for k, o in enumerate(self.o):
            o.matrix_world = tr(P[k]) @ Matrix.Diagonal((r * 0.7, r * 0.7, r * (1.5 + 0.3 * S(9 * t + 2 * k)), 1)) if k < len(P) and P[k] is not None else FAR


# ---------------------------------------------------------------- the kitchen, sixty years later
class Kitchen:
    """One wall: boards below, a ledge, paper above; the old helmet on its hook, three cups, the saucer with the crust."""
    RZ = 1.060                                                  # the top of the ledge

    def __init__(self, m, rng):
        e = self.root = H.empty("kitchen")
        a = lambda n, c, r, c2=None, s=8, b=0.0: D.mat(n, c, r, c2, s, b)    # noqa: E731
        pt, wd = a("q_paint", (0.30, 0.37, 0.32), 0.55, (0.235, 0.300, 0.262), 7, 0.25), a("q_wood", (0.240, 0.135, 0.070), 0.5, (0.150, 0.080, 0.040), 14, 0.3)
        self.tin, self.white = BI._metal(a("q_hook", (0.50, 0.42, 0.28), 0.4), 0.9), a("q_white", (0.70, 0.68, 0.61), 0.28, (0.62, 0.60, 0.53), 20)
        blue = a("q_blue", (0.075, 0.130, 0.260), 0.3)
        for i in range(28):
            x = -1.68 + 0.125 * i
            bx("q_board", (x, 0.004 + rng.uniform(-0.001, 0.001), 0.50), (0.122, 0.022, 1.02), pt, e, 0.005)
        bx("q_ledge", (0, -0.052, self.RZ - 0.014), (3.6, 0.130, 0.028), wd, e, 0.006)
        bx("q_lip", (0, -0.012, self.RZ - 0.052), (3.6, 0.034, 0.048), wd, e, 0.008)
        bx("q_skirt", (0, -0.014, 0.075), (3.6, 0.030, 0.15), pt, e, 0.006)
        # the paper: a grid that can be pushed from behind
        nx, nz = 150, 100
        gx, gz = np.meshgrid(np.linspace(-1.75, 1.75, nx), np.linspace(self.RZ - 0.01, 2.65, nz))
        P = np.stack([gx.ravel(), 0.0025 * soft(np.stack([gx.ravel(), 0 * gx.ravel(), gz.ravel()], 1), 5.0, 2.0), gz.ravel()], 1)
        i = np.arange(nx * nz).reshape(nz, nx)
        self.paper = E.solid("q_paper", P, np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), self._sprigs(), e)
        self.P0 = P.copy()
        # a shelf with cups on hooks
        self.shelf = H.empty("shelf", e, (0.46, -0.09, 1.86))
        bx("q_shelf", (0, 0, 0), (0.86, 0.19, 0.024), wd, self.shelf, 0.005)
        for s in (-1, 1):
            bx("q_brack", (s * 0.34, 0.050, -0.055), (0.022, 0.085, 0.090), wd, self.shelf, 0.006)
        self.cups = []
        for k in range(4):
            x = -0.315 + 0.21 * k
            D.tube("q_hook", [Vector((x, -0.045, -0.010)), Vector((x, -0.045, -0.030)), Vector((x, -0.060, -0.044)), Vector((x, -0.074, -0.034)), Vector((x, -0.074, -0.024))], 0.0021, self.tin, self.shelf)
            c = H.empty(f"cup{k}", self.shelf, (x, -0.060, -0.041))
            D.loft("q_cup", [[(p[2] - 0.062, p[0], p[1] - 0.034) for p in q] for q in ringed(((0.0, 0.020), (0.002, 0.026), (0.010, 0.036), (0.034, 0.043), (0.066, 0.0455), (0.068, 0.0440), (0.034, 0.0410), (0.010, 0.0335), (0.006, 0.002)), 40)], (self.white, blue)[k % 2], c, cap=False)
            D.tube("q_ear", [Vector((-0.050, 0, -0.072 + 0.079)), Vector((-0.040, 0, 0.0175)), Vector((-0.016, 0, 0.0170)), Vector((-0.006, 0, 0.003)), Vector((-0.010, 0, -0.001))], 0.0042, (self.white, blue)[k % 2], c)
            self.cups.append(c)
        for k, (x, r, h) in enumerate(((-0.30, 0.055, 0.15), (-0.12, 0.050, 0.13), (0.22, 0.062, 0.11))):    # tins on the shelf
            D.loft("q_tin", [[(p[0] + x, p[1], p[2] + 0.012) for p in q] for q in ringed(((0, r - 0.003), (0.002, r), (h, r), (h + 0.002, r + 0.002), (h + 0.022, r + 0.002), (h + 0.026, r - 0.004), (h + 0.027, 0.002)), 40)], (a("q_tin0", (0.36, 0.060, 0.045), 0.4), a("q_tin1", (0.40, 0.30, 0.10), 0.4), a("q_tin2", (0.10, 0.20, 0.17), 0.4))[k], self.shelf)
        # the helmet on its hook, the lamp still on it
        self.hat = H.empty("oldhat", e, (-0.29, -0.085, 1.70))
        q = helmet(m, self.hat, Vector((0, 0, 0)), "oldhelmet")
        q.matrix_world = tr((0, 0.010, 0)) @ rot(math.radians(17), 4, "X") @ tr((0, 0.02, -0.10))
        self.lamp = Lamp(m, "oldlamp", q, (0, -0.146, 0.086), 1.0, 7.0)
        self.lamp.set(0)
        D.tube("q_peg", [Vector((-0.29, 0.004, 1.745)), Vector((-0.29, -0.060, 1.750)), Vector((-0.29, -0.075, 1.772))], 0.007, wd, e)
        # saucer and crust
        self.saucer = H.empty("saucer", e, (0.02, -0.060, self.RZ))
        D.loft("q_saucer", ringed(((0.0, 0.030), (0.003, 0.034), (0.010, 0.056), (0.013, 0.0575), (0.014, 0.0560), (0.006, 0.033), (0.005, 0.002)), 48), self.white, self.saucer, cap=False)
        self.crust = pasty("crust", m, self.saucer, 0.36, 1.0, 5)
        self.cm = tr((0.0, 0, 0.006)) @ rot(0.55, 4, "Z") @ Matrix.Scale(1.0, 4) @ tr((-0.068, 0, 0))
        self.crust.matrix_local = self.cm
        g = np.random.default_rng(4)
        self.crumbs = [D.put(D.rock_mesh(rng, m["crust"], 0.7), 0, 0, 0, 0.0012 + 0.0022 * g.random(), g.uniform(0, 6)) for _ in range(9)]
        for o in self.crumbs:
            r, b = 0.028 * math.sqrt(g.random()), g.uniform(0, 6.3)
            o.parent, o.location, o.name = self.saucer, (r * C(b), r * S(b), 0.0072), "q_crumb"
        e.matrix_world = tr((KX, 0, 0))

    def _sprigs(self):
        """Cream paper with small sprigs in rows, brown with age."""
        m = D.mat("q_paperm", (0.50, 0.43, 0.30), 0.85, (0.43, 0.355, 0.235), 3.0, 0.1)
        nt, bs = m.node_tree, m.node_tree.nodes["Principled BSDF"]
        base = bs.inputs["Base Color"].links[0].from_socket
        N = lambda k, op=None: (lambda q: (setattr(q, "operation", op) if op else None, q)[1])(nt.nodes.new(k))    # noqa: E731
        tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
        sx = N("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sx.inputs[0])

        def ma(op, a, b=None, c=None):
            q = N("ShaderNodeMath", op)
            for k, v in enumerate((a, b, c)):
                if v is None:
                    continue
                if isinstance(v, (int, float)):
                    q.inputs[k].default_value = v
                else:
                    nt.links.new(v, q.inputs[k])
            return q.outputs[0]
        G = 0.105
        row = ma("FLOOR", ma("DIVIDE", sx.outputs["Z"], G))
        x = ma("ADD", ma("DIVIDE", sx.outputs["X"], G), ma("MULTIPLY", row, 0.5))
        fx, fz = ma("SUBTRACT", ma("FRACT", x), 0.5), ma("SUBTRACT", ma("FRACT", ma("DIVIDE", sx.outputs["Z"], G)), 0.5)
        blob = lambda cx, cz, rx, rz: ma("LESS_THAN", ma("ADD", ma("POWER", ma("DIVIDE", ma("SUBTRACT", fx, cx), rx), 2.0), ma("POWER", ma("DIVIDE", ma("SUBTRACT", fz, cz), rz), 2.0)), 1.0)    # noqa: E731
        leaf = ma("MAXIMUM", ma("MAXIMUM", blob(-0.10, -0.06, 0.095, 0.042), blob(0.10, 0.00, 0.095, 0.042)), blob(0.0, -0.08, 0.014, 0.19))
        bud = ma("MAXIMUM", blob(0.0, 0.17, 0.075, 0.075), ma("MAXIMUM", blob(-0.09, 0.10, 0.045, 0.045), blob(0.10, 0.12, 0.045, 0.045)))
        out = base
        for fac, col in ((leaf, (0.150, 0.180, 0.095)), (bud, (0.400, 0.115, 0.070))):
            mx = N("ShaderNodeMix")
            mx.data_type = "RGBA"
            nt.links.new(ma("MULTIPLY", fac, 0.78), mx.inputs["Factor"]), nt.links.new(out, mx.inputs["A"])
            mx.inputs["B"].default_value = (*col, 1)
            out = mx.outputs["Result"]
        nt.links.new(out, bs.inputs["Base Color"])
        return m

    def set(self, t, hits=(), at=(0.10, 1.42), crust=1.0):
        """hits: moments of a knock from inside, at (x, z) of the wall."""
        push = sum(math.exp(-(t - h) / 0.055) * (1 - math.exp(-(t - h) / 0.008)) for h in hits if t > h)
        ring = sum(math.exp(-(t - h) / 0.32) * S(34 * (t - h)) for h in hits if t > h)
        P = self.P0.copy()
        d2 = (P[:, 0] - at[0]) ** 2 + (P[:, 2] - at[1]) ** 2
        P[:, 1] -= 0.030 * push * np.exp(-d2 / 0.0075) + 0.006 * push * np.exp(-d2 / 0.06)
        self.paper.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.paper.data.update()
        for k, c in enumerate(self.cups):
            c.rotation_euler = (0.16 * ring * C(k * 1.9), 0.10 * ring * S(k * 2.3 + 1), 0.05 * ring)
        self.hat.rotation_euler = (0, 0.045 * ring, 0)
        self.saucer.location.z = self.RZ + 0.006 * push
        self.crust.matrix_local = tr((0, 0, 0.014 * push)) @ self.cm @ Matrix.Scale(max(1e-4, crust), 4)
        for o in self.crumbs:
            o.hide_render = crust > 0.5


# ---------------------------------------------------------------- the mouth of the mine
class Mouth:
    """A hillside with a timbered door in it and rails that come out. The door is in the plane y = 0 and looks at -Y."""

    def __init__(self, m, rng):
        e = self.root = H.empty("mouth")
        gr = BI.air(D.mat("g_ground", (0.135, 0.105, 0.070), 0.98, (0.070, 0.062, 0.042), 2.2, 0.9), 0.012)
        nx, ny = 190, 170

        def f(u, v):
            x, y = -26 + 52 * u, -20 + 52 * v
            z = self.h(x, y)
            return x, y, z
        o = V.grid("g_hill", nx, ny, f, gr)
        o.parent = e
        for s in (-1, 1):                                       # the frame
            D.loft("g_jamb", [[(s * 1.06 + C(a) * 0.15 * (1 + 0.05 * noise.noise((C(a) * 2, S(a) * 2, z * 1.3 + s))), -0.05 + S(a) * 0.15, z) for a in [2 * PI * i / 24 for i in range(24)]] for z in np.linspace(-0.2, 2.35, 18)], m["log"], e)
        D.loft("g_head", [[(x, -0.06 + C(a) * 0.17, 2.46 + S(a) * 0.17) for a in [2 * PI * i / 24 for i in range(24)]] for x in np.linspace(-1.55, 1.55, 18)], m["log"], e)
        for k in range(4):
            bx("g_over", (0, 0.10 + 0.02 * k, 2.72 + 0.20 * k), (3.1 - 0.32 * k, 0.10, 0.19), m["board"], e, 0.01, (0, rng.uniform(-0.02, 0.02), 0))
        dk = D.mat("g_black", (0.0, 0.0, 0.0), 1.0)
        dk.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
        o = V.grid("g_void", 2, 2, lambda u, v: (-1.1 + 2.2 * u, 4.2 + 0 * u, -0.2 + 2.8 * v), dk)
        o.parent = e
        for s in (-1, 1):                                       # rough walls just inside
            q = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 26))
            P = np.stack([np.full(1040, s * 1.0), 0.05 + 4.2 * q[0].ravel(), 2.45 * q[1].ravel()], 1)
            a, _ = facets(P, 0.45, 3 + s)
            P[:, 0] += s * 0.8 * a
            i = np.arange(1040).reshape(26, 40)
            E.solid("g_in", P, np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["stone"], e, False)
        bx("g_roof", (0, 2.3, 2.56), (3.6, 4.6, 0.06), dk, e, 0.0)
        for s in (-1, 1):                                       # stacked timbers hold the slope back on both sides
            for k in range(11):
                bx("g_wing", (s * (1.86 + rng.uniform(-0.03, 0.03)), 0.12 + rng.uniform(-0.015, 0.015), 0.10 + 0.235 * k), (1.36, 0.20, 0.225), m["log"], e, 0.016, (0, rng.uniform(-0.012, 0.012), 0))
        self.doors = []
        for s in (-1, 1):                                       # two leaves of planks
            d = H.empty("leaf", e, (s * 0.93, -0.12, 0.02))
            for k in range(4):
                bx("g_plank", (-s * (0.115 + 0.232 * k), 0, 1.13), (0.222, 0.046, 2.22), m["board"], d, 0.006)
            for z in (0.45, 1.80):
                bx("g_bar", (-s * 0.46, -0.040, z), (0.90, 0.034, 0.13), m["board"], d, 0.006)
            self.doors.append((d, s))
        for s in (-1, 1):
            rows = []
            for y in np.arange(4.0, -14.0, -0.4):
                x = s * 0.27 + 0.020 * max(0, -y - 3) ** 2
                rows.append([(x + dx, y, self.h(x, y) + 0.05 + dz) for dx, dz in ((-0.016, 0), (-0.016, 0.055), (0.016, 0.055), (0.016, 0))])
            D.loft("g_rail", rows, m["rail"], e)
        for y in np.arange(3.6, -13.6, -0.66):
            x = 0.020 * max(0, -y - 3) ** 2
            bx("g_tie", (x, y, self.h(x, y) + 0.02), (0.92, 0.14, 0.07), m["log"], e, 0.012, (0, 0, 0.04 * max(0, -y - 3) + rng.uniform(-0.04, 0.04)))
        gm = BI.air(D.mat("g_grass", (0.240, 0.185, 0.080), 0.9, (0.130, 0.105, 0.045), 1.0), 0.012)
        me = [D.tuft(rng, gm, 26, 0.34, 0.24) for _ in range(3)]
        sp = [[] for _ in me]
        for _ in range(2600):
            x, y = rng.gauss(0, 9), rng.uniform(-14, 22)
            if abs(x - 0.020 * max(0, -y - 3) ** 2) < 0.95 + 0.5 * rng.random() and y < 0.3 or abs(x) < 1.7 and -0.6 < y < 1.6:
                continue
            sp[rng.randrange(3)].append((x, y, self.h(x, y) - 0.02, rng.uniform(0.5, 1.25), rng.uniform(0, 6.3), rng.uniform(-0.12, 0.12)))
        for k, (q, s) in enumerate(zip(me, sp)):
            D.merged(f"g_tufts{k}", q, s).parent = e
        rk = [D.rock_mesh(rng, m["stone"], q) for q in (0.7, 0.85)]
        for k in range(120):
            x, y = rng.gauss(0, 6), rng.uniform(-9, 14)
            if abs(x) < 1.75 and y < 1.5:
                continue
            q = D.put(rk[k % 2], x, y, self.h(x, y), 0.08 + 0.42 * rng.random() ** 3, rng.uniform(0, 6), rng.uniform(-0.3, 0.3))
            q.name, q.parent = "g_stone", e
        self.pines(m, rng, e)
        e.matrix_world = tr((GX, 0, 0))

    def sign(self, m, words, at, font):
        s = H.empty("sign", self.root, at)
        bx("g_signb", (0, 0, 0), (1.30, 0.035, 0.36), m["board"], s, 0.006)
        cu = bpy.data.curves.new("g_words", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = words, 0.205, "CENTER", "CENTER", 0.0008
        cu.font = bpy.data.fonts.load(str(HERE.parents[1] / "assets/fonts" / font))
        cu.materials.append(D.mat("g_paint", (0.62, 0.60, 0.54), 0.9, (0.40, 0.38, 0.33), 30))
        o = bpy.data.objects.new("g_words", cu)
        bpy.context.scene.collection.objects.link(o)
        o.parent, o.location, o.rotation_euler = s, (0, -0.0195, -0.004), (PI / 2, 0, 0)
        s.rotation_euler = (0, math.radians(-2.2), 0)
        return s

    def pines(self, m, rng, e):
        """Black firs along the ridge: stacked skirts of boughs."""
        fm = BI.air(D.mat("g_fir", (0.020, 0.030, 0.022), 0.95, (0.010, 0.016, 0.012), 6), 0.010)
        r = np.random.default_rng(6)
        V_, F_, b = [], [], 0
        for k in range(46):
            x, y = r.uniform(-24, 24), r.uniform(9, 27)
            h = r.uniform(4.5, 9.0)
            z0 = float(self.h(np.array(x), np.array(y)))
            n = 340
            u = r.random(n) ** 0.7
            a = r.uniform(0, 2 * PI, n)
            L = (0.20 + 0.23 * h * u) * r.uniform(0.6, 1.1, n)
            zz = z0 + h * (1 - 0.93 * u)
            d = np.stack([np.cos(a), np.sin(a), np.full(n, -0.38)], 1)
            sd = np.stack([-np.sin(a), np.cos(a), 0 * a], 1) * (0.05 + 0.035 * h * u)[:, None]
            c = np.stack([np.full(n, x), np.full(n, y), zz], 1)
            q = np.stack([c, c + d * (0.55 * L)[:, None] + sd, c + d * L[:, None], c + d * (0.55 * L)[:, None] - sd], 1).reshape(-1, 3)
            V_.append(q), F_.extend((b + 4 * i, b + 4 * i + 1, b + 4 * i + 2, b + 4 * i + 3) for i in range(n))
            b += 4 * n
        E.solid("g_firs", np.concatenate(V_), F_, fm, e, False)

    @staticmethod
    def h(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        up = np.clip((y - 0.15) / 1.0, 0, 1)
        up = up * up * (3 - 2 * up)
        side = 1 - np.exp(-(np.abs(x) / 2.05) ** 10)
        cut = np.where(y < 4.3, side, 1.0)
        n = 0.16 * np.sin(0.9 * x + 1.3 * y) + 0.12 * np.sin(1.7 * x - 0.8 * y + 1) + 0.05 * np.sin(4.1 * x + 3.3 * y)
        hill = up * (2.55 + 0.52 * np.maximum(0, y - 1.0)) + 0.10 * np.abs(x) * np.clip((y + 6) / 6, 0, 1) * np.clip(np.abs(x) - 2, 0, 3) / 3
        return hill * cut + n * np.clip((np.abs(x - 0.020 * np.maximum(0, -y - 3) ** 2) - 0.7) / 1.5, 0, 1) - 0.02

    def open(self, q):
        """0 shut, 1 wide open."""
        for d, s in self.doors:
            d.rotation_euler.z = s * 1.95 * q

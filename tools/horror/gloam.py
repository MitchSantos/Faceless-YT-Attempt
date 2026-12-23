"""A bog road at sunset (Nightmare Minutes EP26, the Dullahan): a rider who carries his own head, a black horse that can walk, run and stop dead, gates that
fall open, a hospital on the hill, an old man and his ring. The road runs along y; he comes from -Y, out of the sunset; the hospital stands at +Y."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector as V3, noise  # noqa: E402

import aegean as A  # noqa: E402
import birch as BI  # noqa: E402
import car as K  # noqa: E402
import detail as D  # noqa: E402
import eire as E  # noqa: E402
import hag as H  # noqa: E402
import horse as HO  # noqa: E402
import hunan as HU  # noqa: E402
import station as Q  # noqa: E402
import umi as U  # noqa: E402
import village as V  # noqa: E402

B, W = U.B, U.W
C, S, PI = math.cos, math.sin, math.pi
tr, rot, fam, ease = W.tr, W.rot, W.fam, W.ease
AIR = 0.0075
FAR = B.FAR


def sm(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def bx(name, c, s, m, par=None, bevel=0.006, rt=(0, 0, 0)):
    return Q.bx(name, c, s, m, par, bevel, rt)


def _air(q, k=AIR):
    return BI.air(q, k)


def show(obs, on):
    for o in obs:
        o.hide_render = o.hide_viewport = not on


def co(o):
    P = np.empty(len(o.vertices) * 3, np.float32)
    o.vertices.foreach_get("co", P)
    return P.reshape(-1, 3).astype(float)


# ---------------------------------------------------------------- materials
def mats():
    m = {}
    a = _air
    cl = lambda n, c, d, s=60, b=0.6, r=0.95: a(D.mat(n, c, r, d, s, b))    # noqa: E731
    m.update(
        coat=cl("l_coat", (0.034, 0.030, 0.034), (0.018, 0.016, 0.020), 90, 0.5), cloak=cl("l_cloak", (0.026, 0.022, 0.028), (0.013, 0.011, 0.015), 70, 0.7), breech=cl("l_breech", (0.120, 0.104, 0.082), (0.070, 0.060, 0.048), 90, 0.4),
        boot=a(U._wet(D.mat("l_boot", (0.020, 0.015, 0.012), 0.4, (0.011, 0.009, 0.008), 20, 0.3), 0.34, 0.5)), void=D.mat("l_void", (0.0006, 0.0006, 0.0007), 1.0), pewter=a(BI._metal(D.mat("l_pewter", (0.30, 0.30, 0.31), 0.42, (0.16, 0.16, 0.17), 40, 0.3), 0.8)),
        linen=cl("l_linen", (0.46, 0.43, 0.35), (0.30, 0.27, 0.21), 60, 0.4), strap=a(D.mat("l_strap", (0.060, 0.034, 0.020), 0.55, (0.030, 0.018, 0.011), 60, 0.4)), deadhand=a(D.mat("l_deadhand", (0.300, 0.330, 0.250), 0.5, (0.200, 0.225, 0.165), 45, 0.4)),
        deadnail=a(D.mat("l_deadnail", (0.170, 0.170, 0.110), 0.4)), hairb=a(D.mat("l_hairb", (0.030, 0.026, 0.022), 0.45, (0.014, 0.012, 0.011), 60)), tooth=D.mat("l_tooth", (0.55, 0.49, 0.30), 0.32, (0.36, 0.29, 0.15), 60, 0.2),
        gold=BI._metal(D.mat("l_gold", (1.00, 0.62, 0.17), 0.20, (0.86, 0.48, 0.11), 30, 0.05), 1.0), mine=D.mat("l_mine", (0.52, 0.345, 0.265), 0.5, (0.42, 0.265, 0.195), 45, 0.25), minen=D.mat("l_minen", (0.62, 0.46, 0.39), 0.35),
        hoodie=D.mat("l_hoodie", (0.115, 0.150, 0.175), 0.98, (0.075, 0.100, 0.120), 120, 0.7), oldh=D.mat("l_oldh", (0.50, 0.320, 0.245), 0.55, (0.385, 0.225, 0.165), 40, 0.7), oldn=D.mat("l_oldn", (0.60, 0.47, 0.38), 0.4), white=D.mat("l_white", (0.74, 0.74, 0.70), 0.6, (0.52, 0.52, 0.50), 60),
        gown=D.mat("l_gown", (0.40, 0.52, 0.54), 0.95, (0.32, 0.43, 0.46), 24, 0.4))
    # the head: pale as dough, and it glows a little from inside, like wood that rots in the dark
    m["dough"] = A.mapped("l_dough", (0.560, 0.560, 0.330), (0.430, 0.450, 0.245), (0.300, 0.130, 0.070), (0.060, 0.055, 0.020), 38, 0.22, 0.45)
    b = m["dough"].node_tree.nodes["Principled BSDF"]
    nt = m["dough"].node_tree
    nt.links.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"])
    m["glowk"] = b.inputs["Emission Strength"]
    m["gramp"] = A.mapped("l_gramp", (0.545, 0.350, 0.270), (0.440, 0.255, 0.190), (0.430, 0.150, 0.110), (0.090, 0.040, 0.030), 55, 0.20, 0.52)
    for k in ("dough", "gramp"):
        b = m[k].node_tree.nodes["Principled BSDF"].inputs
        b["Subsurface Weight"].default_value, b["Subsurface Radius"].default_value = 0.12, (0.006, 0.002, 0.001)
    return m


# ---------------------------------------------------------------- a sculpted head that can talk
EYES = dict(gramps=(0.0300, -0.0735, 0.0070, 0.0134), dulla=(0.0355, -0.0690, 0.0110, 0.0186))


class Face:
    """Origin: the middle of the head, front -Y. face(jaw, smile, lids, look)."""

    def __init__(self, kind, m, skin, iris, white, size=1.12, glow=0.0):
        sc = bpy.context.scene
        self.kind, self.size = kind, size
        self.root = H.empty(kind)
        g = self.g = H.empty(kind + "_g", self.root)
        g.scale = (size,) * 3
        self.q, self.v, self.me = BI.load(kind)
        self.me.materials.append(skin)
        c = self.q["c"].astype(float)
        self.me.color_attributes.new("map", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([c, np.ones((len(c), 1))], 1).ravel())
        self.ob = bpy.data.objects.new(kind + "_face", self.me)
        self.ob.parent = g
        sc.collection.objects.link(self.ob)
        ex, ey, ez, er = EYES[kind]
        wh = D.mat(kind + "_white", white, 0.10, tuple(0.8 * q for q in white), 60)
        ir = D.mat(kind + "_iris", iris, 0.08)
        bk = D.mat(kind + "_pupil", (0.002, 0.002, 0.002), 0.05)
        if glow:
            for q, k in ((wh, 1.0), (ir, 1.3)):
                b = q.node_tree.nodes["Principled BSDF"]
                b.inputs["Emission Color"].default_value = (*(white if k == 1.0 else iris), 1)
                b.inputs["Emission Strength"].default_value = glow * k
        k = er / 0.0134
        self.eyes = []
        for s in (-1, 1):
            e = H.empty(kind + "_eye", g, (s * ex, ey, ez))
            A.ball(kind + "_eyeb", (0, 0, 0), (er,) * 3, wh, e, 30)
            A.ball(kind + "_irisb", (0, -0.0100 * k, 0), (0.0066 * k, 0.0044 * k, 0.0066 * k), ir, e, 26)
            A.ball(kind + "_pupilb", (0, -0.0122 * k, 0), (0.0026 * k, 0.0030 * k, 0.0026 * k), bk, e, 20)
            self.eyes.append(e)
        self.jaw = H.empty(kind + "_jaw", g, (0, 0, -0.02))
        self.face()

    def face(self, jaw=0.0, smile=0.0, lids=0.0, look=(0.0, 0.0)):
        P, q = self.v.copy(), self.q
        a = np.radians(15 if self.kind == "gramps" else 20) * jaw
        an = a * q["j"].astype(float)
        y, z = P[:, 1].copy(), P[:, 2] + 0.02
        P[:, 1], P[:, 2] = y * np.cos(an) - z * np.sin(an), -0.02 + y * np.sin(an) + z * np.cos(an)
        P += smile * q["sm"].astype(float)
        _, ey, ez, _ = EYES[self.kind]
        l = q["l"].astype(float) * lids * np.radians(38)
        y, z = P[:, 1] - ey, P[:, 2] - ez
        P[:, 1], P[:, 2] = ey + y * np.cos(l) - z * np.sin(l), ez + y * np.sin(l) + z * np.cos(l)
        self.me.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.me.update()
        self.jaw.rotation_euler = (a, 0, 0)
        for e in self.eyes:
            e.rotation_euler = (look[1], 0, look[0])


def strands(name, me, sel, n, length, lie, width, m, par, seed=1, k=7, sag=0.0, lift=0.012):
    """Hair on a sculpt. sel(x, y, z) -> how likely a point has one; lie(x, y, z) -> the way it lies."""
    r = np.random.default_rng(seed)
    P = co(me)
    N = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("normal", N)
    N = N.reshape(-1, 3).astype(float)
    p = np.clip(sel(*P.T), 0, None)
    i = r.choice(len(P), n, p=p / p.sum())
    P, N = P[i] + r.normal(size=(n, 3)) * 0.0006, N[i]
    L = length(*P.T) * r.uniform(0.65, 1.15, n)
    d = np.stack(np.broadcast_arrays(*lie(*P.T)), 1).astype(float)
    d = d / np.linalg.norm(d, axis=1)[:, None] + r.normal(size=(n, 3)) * 0.14
    d -= np.minimum(0, (d * N).sum(1))[:, None] * N                                         # never into the head
    d /= np.linalg.norm(d, axis=1)[:, None]
    u = np.linspace(0, 1, k)[None, :, None]
    X = P[:, None] + N[:, None] * (0.0006 + lift * np.sin(PI * u * 0.75)) + d[:, None] * L[:, None, None] * u + np.array((0, 0, -1.0)) * sag * L[:, None, None] * u ** 2
    return E.ribbons(name, X, width * (1 - 0.65 * np.linspace(0, 1, k)), m, par)


# ---------------------------------------------------------------- the horse
SWAP = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))    # (forward, side, up) -> the mesh: forward is -Y


class Steed(HO.Horse):
    """The black horse with legs that work. ride(x, y, heading, dist...) puts him on the road; saddle: where the rider sits."""
    JO = (((0.360, 0.980), (0.400, 0.475), (0.390, 0.140), 1.0), ((-0.440, 1.000), (-0.632, 0.520), (-0.572, 0.140), -1.0))
    WALK = ((0.62, 0.32, 0.12), (0.25, 0.75, 0.0, 0.50))
    RUN = ((0.34, 0.50, 0.30), (0.52, 0.34, 0.0, 0.14))                # legs: front left, front right, hind left, hind right (as in HOOF)

    def __init__(self, sc, m):
        super().__init__(sc, backward=False, seed=11)
        P, n, e = self.rest, self.n_body, self.n_hair
        dr = self.drop[n:e]
        i0 = np.flatnonzero(np.diff(np.concatenate([[1], dr])) < 0)
        Q_ = P.copy()
        Q_[n:e] = P[n:e][i0[np.searchsorted(i0, np.arange(e - n), side="right") - 1]]
        x, y, z = Q_.T
        lock = np.zeros(len(P), bool)
        lock[n:e] = Q_[n:e, 2] > 0.30
        self.lock, self.rootz = lock, Q_[:, 2]
        up = sm((1.06 - z) / 0.28) * sm(np.abs(y) / 0.055) * ~lock
        zf = sm((z - 0.70) / 0.14)
        self.legs = []
        for k, (hx, hy) in enumerate(HO.HOOF):
            J = [np.array(q) for q in self.JO[k // 2][:3]]
            mx = np.where(k < 2, (x > -0.05) * (1 - zf) + zf * sm((x - 0.14) / 0.16), (x <= -0.05) * (1 - zf) + zf * sm((-0.14 - x) / 0.18))
            w1 = up * mx * (np.sign(y) == np.sign(hy))
            i = np.flatnonzero(w1 > 0.001)
            self.legs.append((J, self.JO[k // 2][3], i, w1[i][:, None], sm((J[1][1] + 0.055 - z[i]) / 0.11)[:, None], sm((J[2][1] + 0.035 - z[i]) / 0.06)[:, None]))
        self.hoofs = [o for o in self.root.children if o.name.startswith("horse_hoof")]
        self.tack = H.empty("tack")
        self._bridle(sc, m)

    def _bridle(self, sc, m):
        from mathutils.bvhtree import BVHTree
        P = self.rest[:self.n_body]
        f = [tuple(p.vertices) for p in self.me.polygons if p.material_index == 0 and max(p.vertices) < self.n_body]
        t = BVHTree.FromPolygons(P.tolist(), f)

        def band(c, ax, ref, wd, a0=0.0, a1=2 * PI, n=56, shut=True):
            c, ax = V3(c), V3(ax).normalized()
            u = (V3(ref) - ax * V3(ref).dot(ax)).normalized()
            v = ax.cross(u)
            rows = [[], [], []]
            for i in range(n + (not shut)):
                q = a0 + (a1 - a0) * i / n
                d = u * C(q) + v * S(q)
                h = t.ray_cast(c + d * 0.24, -d)[0]
                h = (h if h is not None else c + d * 0.08) + d * 0.0045
                for j, k in enumerate((-1, 0, 1)):
                    p = h + ax * wd * k
                    rows[j].append((p.y, -p.x, p.z))
            o = D.loft("tk_band", rows, m["strap"], self.tack, cap=False, closed=shut)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.005
            return [V3(q) for q in rows[1]]
        nose = (0.428, 0, -0.403)
        band((1.235, 0, 1.490), nose, (0, 1, 0), 0.011)
        band((1.030, 0, 1.690), (0.75, 0, -0.65), (0, 1, 0), 0.010)
        for s in (-1, 1):                                       # cheek straps, and a ring at the corner of the mouth
            pts = [(1.000, 1.735), (1.080, 1.640), (1.170, 1.550), (1.255, 1.445), (1.290, 1.385)]
            q = []
            for x, z in pts:
                h = t.ray_cast(V3((x, s * 0.3, z)), V3((0, -s, 0)))[0]
                h = h if h is not None else V3((x, s * 0.07, z))
                q.append(V3((h.y + s * 0.004, -h.x, h.z)))
            D.tube("tk_cheek", q, 0.0065, m["strap"], self.tack)
            o = B.torus("tk_ring", 0.020, 0.0032, 0.0, m["pewter"], self.tack)
            o.matrix_local = tr(q[-1] + V3((s * 0.004, 0, 0))) @ rot(PI / 2, 4, "Y")
        self.bit = [V3((s * 0.066, -1.290, 1.385)) for s in (-1, 1)]

    def _leg(self, J, sg, F, turn, T):
        """Two bones to a foot. J: rest joints, F: where the fetlock should be, turn: of the hoof. Returns the moves of the three parts."""
        s = T(J[0])
        L1, L2 = np.linalg.norm(J[1] - J[0]), np.linalg.norm(J[2] - J[1])
        d = F - s
        n = min(np.linalg.norm(d), (L1 + L2) * 0.9985)
        d = d / np.linalg.norm(d)
        F = s + d * n
        b = sg * math.acos(np.clip((L1 ** 2 + n ** 2 - L2 ** 2) / (2 * L1 * n), -1, 1))
        k = s + L1 * np.array((d[0] * C(b) - d[1] * S(b), d[0] * S(b) + d[1] * C(b)))
        an = lambda p: math.atan2(p[1], p[0])    # noqa: E731
        return (J[0], s, an(k - s) - an(J[1] - J[0])), (J[1], k, an(F - k) - an(J[2] - J[1])), (J[2], F, turn)

    def feet(self, dist, run, amp, brace):
        """Where the four fetlocks are, seen from the body: gait by distance, or braced against the road."""
        out = []
        for k in range(4):
            r = self.JO[k // 2][2]
            x = z = turn = 0.0
            for (du, A_, lift), ph, w in ((self.WALK[0], self.WALK[1][k], 1 - run), (self.RUN[0], self.RUN[1][k], run)):
                p = (dist / (2 * A_ / du) + ph) % 1.0
                if p < du:
                    u = p / du
                    q = (A_ * (1 - 2 * u), 0.0, 0.55 * max(0, u - 0.72) / 0.28)
                else:
                    u = (p - du) / (1 - du)
                    e = u * u * (3 - 2 * u)
                    q = (-A_ + 2 * A_ * e, lift * S(PI * u) ** 1.2 * (1.0 if k < 2 else 0.75), (0.55 + 0.75 * S(PI * min(1, u * 1.4))) * (1 - u) ** 0.8)
                x, z, turn = x + w * q[0], z + w * q[1], turn + w * q[2]
            x, z, turn = x * amp, z * amp, turn * amp
            bx_, bt = ((0.34, -0.22), (0.20, -0.22), (0.42, 0.10), (0.26, 0.10))[k]
            out.append((np.array((r[0] + x * (1 - brace) + bx_ * brace, r[1] + z * (1 - brace) + 0.004)), turn * (1 - brace) + bt * brace))
        return out

    def ride(self, x, y, heading=180.0, dist=0.0, run=0.0, amp=1.0, brace=0.0, neck=0.0, nod=0.0, yaw=0.0, t=0.0, wind=0.0, s=1.0, z=0.0, rear=0.0, paw=0.0):
        """run 0 walk .. 1 gallop, amp 0: stands. brace: all four feet against the ground. wind: hair flies back."""
        ph = dist / (2 * self.RUN[0][1] / self.RUN[0][0]) * 2 * PI
        pw = dist / (2 * self.WALK[0][1] / self.WALK[0][0]) * 4 * PI
        neck += amp * (run * 7 * S(ph + 0.6) + (1 - run) * 3.0 * S(pw)) - 26 * rear
        self.pose(x, y, heading, neck, nod, yaw, t, z, s)
        P = co(self.me)
        P = np.stack([-P[:, 1], P[:, 0], P[:, 2]], 1)           # forward, side, up
        lk = self.lock
        d = self.drop[lk][:, None]
        fl = 0.5 + 0.5 * np.sin(t * 9 + self.rootz[lk][:, None] * 21 + P[lk, 1:2] * 30)
        P[lk] += wind * d ** 1.25 * np.concatenate([-0.42 * np.ones_like(d), 0.05 * np.sin(t * 7 + d * 4 + self.rootz[lk][:, None] * 13), 0.24 + 0.10 * fl], 1)
        th = amp * run * 0.050 * S(ph + 2.2) + 0.115 * brace + 0.62 * rear
        dz = -0.030 * amp - 0.050 * brace + amp * run * 0.045 * S(ph + 0.9) - 0.02 * paw
        c0 = np.array((-0.10, 1.0)) if rear < 0.01 else np.array((-0.50, 0.95))
        R2 = np.array(((C(th), -S(th)), (S(th), C(th))))
        T = lambda p: (np.asarray(p) - c0) @ R2.T + c0 + (0, dz)    # noqa: E731
        O = P.copy()
        O[:, [0, 2]] = T(P[:, [0, 2]])
        O[:, 2] = np.where(P[:, 2] < 0.30, P[:, 2], O[:, 2])
        fe = self.feet(dist, run, amp, brace)
        if rear > 0:
            for k in (0, 1):
                f = T(np.array((0.62 + 0.05 * S(5 * t + k), 0.62 - 0.10 * k)))
                fe[k] = (fe[k][0] * (1 - rear) + f * rear, fe[k][1] * (1 - rear) + 0.9 * rear)
        if paw > 0:                                             # one foreleg strikes the road
            fe[0] = (fe[0][0] + (0.10 * paw * S(6 * t), 0.17 * paw * max(0, C(6 * t))), 0.5 * paw * max(0, C(6 * t)))
        rt = lambda p, q: (lambda v, a: np.stack([q[1][0] + v[:, 0] * C(a) - v[:, 1] * S(a), q[1][1] + v[:, 0] * S(a) + v[:, 1] * C(a)], 1))(p - q[0], q[2])    # noqa: E731
        for k, (J, sg, i, w1, w2, w3) in enumerate(self.legs):
            parts = self._leg(J, sg, fe[k][0], -fe[k][1] if True else 0, T)
            p = P[i][:, [0, 2]]
            a, b, c = (rt(p, q) for q in parts)
            O[np.ix_(i, (0, 2))] = O[np.ix_(i, (0, 2))] * (1 - w1) + w1 * (a * (1 - w2) + w2 * (b * (1 - w3) + w3 * c))
            q = parts[2]
            M = tr((q[1][0], 0, q[1][1])) @ rot(-q[2], 4, "Y") @ tr((-q[0][0], 0, -q[0][1]))
            self.hoofs[k].matrix_local = SWAP @ M @ SWAP.inverted()
        X = np.stack([O[:, 1], -O[:, 0], np.maximum(O[:, 2], 0.003 if rear < 0.01 else -9)], 1)
        self.me.vertices.foreach_set("co", X.astype(np.float32).ravel())
        self.me.update()
        Tm = tr((0, -c0[0], c0[1] + dz)) @ rot(-th, 4, "X") @ tr((0, c0[0], -c0[1]))
        for o, _ in self.eyes:
            o.location = Tm @ o.location
        self.saddle = self.root.matrix_world @ Tm
        # the bridle goes with the head
        ry = lambda a: np.array(((C(a), 0, S(a)), (0, 1, 0), (-S(a), 0, C(a))))    # noqa: E731
        rz = lambda a: np.array(((C(a), -S(a), 0), (S(a), C(a), 0), (0, 0, 1)))    # noqa: E731
        N = rz(math.radians(yaw * 0.55)) @ ry(math.radians(neck + 0.6 * S(t * 1.1)))
        G = N @ rz(math.radians(yaw * 0.45)) @ ry(math.radians(nod + 0.5 * S(t * 0.9 + 1)))
        p0, p1 = np.array(HO.R["neck"][0]), np.array(HO.R["neck"][1])
        q1 = N @ (p1 - p0) + p0
        M = Matrix.Identity(4)
        for a in range(3):
            for b in range(3):
                M[a][b] = G[a][b]
            M[a][3] = (q1 - G @ p1)[a]
        self.tack.matrix_world = self.saddle @ SWAP @ M @ SWAP.inverted()
        self.bits = [self.tack.matrix_world @ q for q in self.bit]


# ---------------------------------------------------------------- cloth that is redrawn in every picture
class Sleeve:
    """An arm in cloth between three places: shoulder, elbow, wrist."""

    def __init__(self, name, m, prof, n=46, k=30, folds=0.07):
        self.n, self.k, self.prof, self.folds = n, k, prof, folds
        f = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(n - 1) for i in range(k)]
        self.o = E.solid(name, np.zeros((n * k, 3)), f, m)
        self.o.modifiers.new("t", "SOLIDIFY").thickness = -0.004

    def set(self, sh, el, wr, up=(0, 0, 1)):
        sh, el, wr = V3(sh), V3(el), V3(wr)
        f = D.bez([sh, sh.lerp(el, 0.55), el, el.lerp(wr, 0.45), wr], self.n - 1)
        a = 2 * PI * np.arange(self.k) / self.k
        side, X = None, []
        for j, p in enumerate(f):
            t = (f[min(j + 1, self.n - 1)] - f[max(j - 1, 0)]).normalized()
            side = (side - t * side.dot(t)).normalized() if side else (V3(up) - t * V3(up).dot(t)).normalized()
            b, u = t.cross(side), j / (self.n - 1)
            r = np.interp(u, *zip(*self.prof))
            w = math.exp(-((u - 0.52) / 0.13) ** 2)
            rr = r * (1 + self.folds * (0.35 + w) * np.sin(u * 62 + 2.2 * np.cos(a)) + 0.03 * np.sin(5 * a + u * 9))
            X.append(np.array(p)[None] + rr[:, None] * (np.cos(a)[:, None] * np.array(side)[None] + np.sin(a)[:, None] * np.array(b)[None]))
        self.o.data.vertices.foreach_set("co", np.concatenate(X).astype(np.float32).ravel())
        self.o.data.update()


def elbow(sh, wr, L, hint):
    """The elbow of an arm with two parts of length L."""
    sh, wr = V3(sh), V3(wr)
    d = wr - sh
    n = min(d.length, 2 * L * 0.998)
    d.normalize()
    h = V3(hint)
    h = (h - d * h.dot(d)).normalized()
    return sh + d * n / 2 + h * math.sqrt(max(0.0, L * L - n * n / 4))


class Dullahan:
    """The rider: riding boots, a black coat, a standing collar with nothing in it. He holds his head up by the hair. pose() after steed.ride()."""

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("dull")
        ring = lambda a, b, z, y=0.0, f=0.0, n=72, k=11: [(C(t) * a * (1 + f * S(k * t)), y + S(t) * b * (1 + f * S(k * t)), z(t) if callable(z) else z) for t in [2 * PI * i / n for i in range(n)]]    # noqa: E731
        D.loft("du_body", [ring(0.170, 0.145, 1.44), ring(0.175, 0.145, 1.52), ring(0.158, 0.128, 1.64, 0.0, 0.01), ring(0.172, 0.134, 1.74, 0.0, 0.01), ring(0.192, 0.142, 1.85, 0.005), ring(0.200, 0.130, 1.93, 0.010), ring(0.176, 0.112, 1.985, 0.014),
                           ring(0.112, 0.090, 2.025, 0.014), ring(0.082, 0.080, 2.045, 0.012)], m["coat"], r)
        rows = []                                               # the skirts of the coat lie over his legs and the horse
        for j in range(16):
            u = j / 15
            rows.append([(C(t) * (0.176 + 0.170 * u ** 0.8) * (1 + 0.035 * u * S(13 * t)), S(t) * (0.148 + 0.200 * u), 1.545 - u * (0.045 + 0.36 * C(t) ** 2) + 0.012 * u * S(9 * t)) for t in [2 * PI * i / 110 for i in range(110)]])
        D.loft("du_skirt", rows, m["coat"], r, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.007
        rows = []                                               # the collar stands round nothing
        for j in range(12):
            u = j / 11
            rows.append([(C(t) * (0.084 + 0.020 * u) * 1.02, 0.012 + S(t) * (0.082 + 0.018 * u), 2.030 + (0.115 + 0.040 * (0.5 + 0.5 * S(t))) * u) for t in [-PI / 2 + 0.30 + (2 * PI - 0.60) * i / 60 for i in range(61)]])
        o = D.loft("du_collar", rows, m["coat"], r, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.012
        D.loft("du_void", [ring(0.086, 0.084, 2.036, 0.012), ring(0.090, 0.088, 2.088, 0.013), ring(0.060, 0.060, 2.080, 0.013), ring(0.002, 0.002, 2.072, 0.013)], m["void"], r)
        for k in range(6):                                      # pewter buttons: nothing on him is gold
            z = 1.50 + 0.088 * k
            y = -float(np.interp(z, (1.44, 1.52, 1.64, 1.74, 1.85, 1.93, 1.985), (0.145, 0.145, 0.128, 0.134, 0.137, 0.120, 0.098))) - 0.002
            for s in (-1, 1):
                A.ball("du_button", (s * (0.040 + 0.010 * k / 5), y + 0.002, z), (0.0115, 0.0065, 0.0115), m["pewter"], r, 18)
        rows = []                                               # a short cape over the shoulders
        for j in range(26):
            u = j / 25
            w, d = np.interp(u, (0, 0.12, 0.35, 0.7, 1), (0.090, 0.150, 0.232, 0.268, 0.292)), np.interp(u, (0, 0.12, 0.35, 0.7, 1), (0.088, 0.112, 0.156, 0.190, 0.212))
            row = []
            for i in range(121):
                t = -PI / 2 + 0.13 + 0.25 * u + (2 * PI - 0.26 - 0.50 * u) * i / 120
                f = 1 + u * (0.045 * S(12 * t + 1.5 * S(3 * t)) + 0.03 * noise.noise((C(t) * 2, S(t) * 2, u * 2)))
                row.append((C(t) * w * f, 0.012 + S(t) * d * f, 2.050 - 0.36 * u ** 1.15 + 0.03 * u * C(t) ** 2))
            rows.append(row)
        D.loft("du_cape", rows, m["cloak"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.008
        for s in (-1, 1):                                       # legs: breeches, tall boots with a turned top, pewter spurs
            A.taper("du_thigh", [(s * 0.095, 0.02, 1.50), (s * 0.215, -0.14, 1.41), (s * 0.312, -0.300, 1.190), (s * 0.320, -0.285, 1.110)], 0.098, 0.066, m["breech"], r, 26, 26)
            rows = []
            f = D.bez([V3((s * 0.321, -0.292, 1.150)), V3((s * 0.326, -0.225, 0.980)), V3((s * 0.330, -0.120, 0.790)), V3((s * 0.332, -0.092, 0.700))], 26)
            for j, p in enumerate(f):
                u = j / 26
                q = float(np.interp(u, (0, 0.06, 0.14, 0.16, 0.45, 0.85, 1), (0.080, 0.081, 0.079, 0.069, 0.066, 0.046, 0.049)))
                rows.append([(p.x + C(t) * q, p.y + S(t) * q * 1.05, p.z + 0.25 * S(t) * q) for t in [2 * PI * i / 30 for i in range(30)]])
            D.loft("du_boot", rows, m["boot"], r)
            D.loft("du_foot", [[(s * (0.332 + 0.020 * u) + C(t) * w, -0.055 - 0.275 * u, 0.655 + 0.030 * u + S(t) * h + dz) for t in [2 * PI * i / 26 for i in range(26)]] for u, w, h, dz in ((0.0, 0.020, 0.022, 0), (0.03, 0.036, 0.040, 0), (0.25, 0.042, 0.050, 0.006), (0.50, 0.044, 0.040, -0.004), (0.80, 0.046, 0.030, -0.012), (0.95, 0.034, 0.022, -0.016), (1.0, 0.012, 0.012, -0.016))], m["boot"], r)
            o = B.torus("du_stir", 0.066, 0.0055, 0.0, m["pewter"], r)
            o.matrix_local = tr((s * 0.344, -0.205, 0.690)) @ rot(PI / 2, 4, "X") @ Matrix.Diagonal((0.95, 1.05, 1.0, 1))
            D.tube("du_leather", [V3((s * 0.345, -0.205, 0.750)), V3((s * 0.348, -0.180, 0.960)), V3((s * 0.338, -0.110, 1.230))], 0.007, m["strap"], r)
        # the long cloak behind him
        self.cn, self.cm = 64, 46
        i = np.arange(self.cn * self.cm).reshape(self.cm, self.cn)
        self.cloak = E.solid("du_cloak", np.zeros((self.cn * self.cm, 3)), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["cloak"], r)
        self.cloak.modifiers.new("t", "SOLIDIFY").thickness = 0.008
        prof = ((0, 0.074), (0.10, 0.072), (0.5, 0.058), (0.86, 0.048), (0.88, 0.062), (0.97, 0.062), (1.0, 0.057))
        self.sl = [Sleeve(f"du_sleeve{k}", m["coat"], prof) for k in range(2)]
        self.hands = [B.Hand(f"du_hand{k}", m["deadhand"], m["deadnail"], s=s, size=1.06, long=1.06, thin=0.84, knob=0.25, arm=0.08) for k, s in enumerate((-1, 1))]
        self.reins = [Sleeve(f"du_rein{k}", m["strap"], ((0, 0.0055), (1, 0.0055)), 30, 8, 0.0) for k in range(2)]
        self.head = Face("dulla", m, m["dough"], (0.62, 0.60, 0.10), (0.80, 0.82, 0.50), 1.30, 0.35)
        self._dress()
        self.halo = HU.halo("du_halo", (0.72, 1.0, 0.30))
        self.lamp = bpy.data.objects.new("du_lamp", bpy.data.lights.new("du_lamp", "POINT"))
        self.lamp.data.shadow_soft_size, self.lamp.data.color = 0.10, (0.74, 1.0, 0.34)
        self.lamp.visible_camera = self.lamp.visible_glossy = False
        bpy.context.scene.collection.objects.link(self.lamp)

    def _dress(self):
        """Teeth, the hair in his fist, a neckcloth where a neck would be."""
        h, m = self.head, self.m
        g = h.g
        lip = lambda X: -0.0620 + 10.5 * X * X    # noqa: E731
        rr = random.Random(3)
        for i in range(12):
            X = (i - 5.5) / 5.5 * 0.0430
            y = -0.0890 + 9.6 * X * X
            a = math.atan(2 * 9.6 * X)
            for up, par in ((1, g), (-1, h.jaw)):
                w = 0.0078 * (1 - 0.30 * abs(i - 5.5) / 5.5)
                z = lip(X) + up * 0.0056 + (0.020 if up < 0 else 0)
                o = bx("dulla_tooth", (X * (1 if up > 0 else 0.95), y + (0.0022 if up < 0 else 0), z), (w * 0.93, 0.0052, 0.0118 * rr.uniform(0.9, 1.06)), m["tooth"], par, 0.0014, (0, rr.uniform(-0.05, 0.05), a))
        A.ball("dulla_dark", (0, -0.040, -0.062), (0.036, 0.034, 0.016), m["void"], g, 24)
        G = np.array((0.0, 0.012, 0.222))                          # where the fist holds it
        r = np.random.default_rng(4)
        P = co(h.me)
        p = sm((P[:, 2] - 0.058 + 0.35 * P[:, 1]) / 0.020) * (P[:, 1] > -0.085)
        i = r.choice(len(P), 4200, p=p / p.sum())
        R = P[i]
        k = 16
        u = np.linspace(0, 1, k)[None, :, None]
        c = np.array((0, 0.012, 0.030))
        n = (R - c) / np.linalg.norm(R - c, axis=1)[:, None]
        q = G + r.normal(size=(len(R), 3)) * (0.0062, 0.0062, 0.010)
        a = R + n * np.array((0.012, 0.012, 0.026)) + (0, 0, 0.012)
        b = q - np.array((0, 0, 0.085)) + (R - c) * (0.07, 0.07, 0.0)
        X = (1 - u) ** 3 * R[:, None] + 3 * (1 - u) ** 2 * u * a[:, None] + 3 * (1 - u) * u ** 2 * b[:, None] + u ** 3 * q[:, None]
        X += r.normal(size=(len(R), 1, 3)) * 0.0030 * np.sin(PI * u)
        E.ribbons("dulla_hair", X, 0.0011 * np.ones(k), m["hairb"], g)
        j = r.choice(len(q), 900)                                  # and falls away behind the fist
        an = r.uniform(0.15 * PI, 0.85 * PI, 900)
        L = r.uniform(0.07, 0.17, 900)[:, None, None]
        d = np.stack([np.cos(an), np.sin(an), 0 * an], 1)[:, None]
        X = q[j][:, None] + d * (0.055 * np.sin(np.minimum(u * 2.2, 1.0) * PI / 2)) * r.uniform(0.7, 1.3, (900, 1, 1)) + np.array((0, 0, 1.0)) * (0.075 * np.sin(np.minimum(u * 2.6, PI)) - L * u ** 1.8)
        E.ribbons("dulla_tail", X, 0.0010 * (1 - 0.6 * np.linspace(0, 1, k)), m["hairb"], g)
        sel = lambda x, y, z: sm((y - 0.020) / 0.03) * sm((z + 0.060) / 0.03) * sm((0.085 - z) / 0.03)    # noqa: E731
        strands("dulla_back", h.me, sel, 2600, lambda x, y, z: 0.085 + 0 * x, lambda x, y, z: (x * 3, 0.25 + 0 * x, -1 + 0 * x), 0.0011, m["hairb"], g, 6, 10, 0.2, 0.010)
        strands("dulla_brow", h.me, lambda x, y, z: np.exp(-((z - 0.044 - 0.10 * np.abs(x)) / 0.0035) ** 2) * (np.abs(x) > 0.012) * (np.abs(x) < 0.058) * (y < -0.045), 420, lambda x, y, z: 0.012 + 0 * x, lambda x, y, z: (np.sign(x), -0.25 + 0 * x, 0.25 + 0 * x), 0.0008, m["hairb"], g, 7, 5)
        rows = []                                               # the neckcloth: three turns, tied, two ends
        for j in range(40):
            v = j / 39
            q_ = 0.052 + 0.0055 * abs(S(v * 3 * PI)) + 0.004 * v
            rows.append([(C(t) * q_ * (1 + 0.03 * S(7 * t + 9 * v)), 0.014 + S(t) * q_, -0.100 - 0.078 * v + 0.007 * S(t * 2 + v * 5)) for t in [2 * PI * i / 60 for i in range(60)]])
        rows.append([(x * 0.3, 0.014 + (y - 0.014) * 0.3, -0.182) for x, y, _ in rows[-1]])
        D.loft("dulla_cloth", rows, m["linen"], g)
        A.ball("dulla_knot", (0, -0.050, -0.150), (0.020, 0.014, 0.015), m["linen"], g, 22)
        for s, ln in ((-1, 0.075), (1, 0.095)):
            D.loft("dulla_end", [[(s * (0.006 + 0.022 * v) + q * (0.010 + 0.014 * v), -0.054 - 0.010 * S(v * 3) + 0.004 * S(q * 6 + v * 4), -0.150 - ln * v) for q in [-1 + 2 * i / 10 for i in range(11)]] for v in [j / 14 for j in range(15)]], m["linen"], g, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003

    def _cloak(self, t, wind, sway):
        u, v = np.meshgrid(np.linspace(-1, 1, self.cn), np.linspace(0, 1, self.cm))
        au = np.abs(u)
        x0, y0, z0 = 0.170 * u, 0.110 + 0.050 * (1 - u * u), 2.000 - 0.020 * u * u
        # the middle lies on the horse's back, the sides hang
        yc, zc = np.interp(v, (0, 0.38, 0.55, 1.0), (0.0, 0.10, 0.22, 0.70)), np.interp(v, (0, 0.38, 0.55, 1.0), (0.0, -0.42, -0.500, -0.600))
        ys, zs = 0.30 * v, -1.12 * v
        k = sm((au - 0.25) / 0.6)
        x = x0 * (1 + 0.9 * np.minimum(1, v * 1.6)) + 0.030 * v * np.sign(u) * au
        y, z = y0 + yc * (1 - k) + ys * k, z0 + zc * (1 - k) + zs * k
        fo = 0.020 * np.sin(u * 19 + 2 * np.sin(u * 5)) * np.minimum(1, v * 2)
        x, y = x + fo * k, y + fo * (1 - k) * 0.6
        w = wind * np.clip(v - 0.10, 0, 1) ** 1.3
        y += w * (0.62 - 0.35 * k + 0.10 * np.sin(t * 6 - v * 5 + u * 2))
        z += w * (0.16 + 0.55 * k + 0.13 * np.sin(t * 7.5 - v * 7 + u * 3.3))
        x += w * (0.06 * np.sin(t * 6.3 - v * 6)) + sway * v * 0.1
        # stay outside the horse
        ax, az = 0.262, 0.300
        cz = np.where(y > 0.25, 1.175, 1.13)
        dx, dz = x / ax, (z - cz) / az
        r = np.sqrt(dx ** 2 + dz ** 2) + 1e-6
        q = np.where((r < 1.0) & (y < 0.98), 1.0 / r, 1.0)
        x, z = dx * q * ax, cz + dz * q * az
        self.cloak.data.vertices.foreach_set("co", np.stack([x, y, z], -1).reshape(-1, 3).astype(np.float32).ravel())
        self.cloak.data.update()

    def pose(self, st, cam, t=0.0, lean=0.0, twist=0.0, hold=(0.42, -0.34, 2.13), side=1, aim=None, tip=0.0, roll=0.0, jaw=0.0, smile=0.0, lids=0.0, look=(0, 0), glow=1.0, wind=0.0, bob=0.0, rein=0.0):
        """st: the horse. hold: where the fist is (in the saddle's frame, side +1 his left hand). aim: a world point the head turns to."""
        M = st.saddle @ tr((0, 0, 1.44)) @ rot(-lean, 4, "X") @ rot(twist, 4, "Z") @ tr((0, 0, -1.44))
        self.root.matrix_world = M
        self._cloak(t, wind, twist)
        R = M.to_3x3().normalized()
        G = M @ V3(hold)                                       # the arm that holds the head
        s = side
        sh = M @ V3((s * 0.185, 0.012, 1.945))
        A_ = (V3((0, 0, 1)) + R @ V3((0.10 * s, 0, 0))).normalized()    # the hair hangs down from the fist
        out = (G - sh).normalized()
        F = (out - A_ * out.dot(A_)).normalized()
        k = 0 if s < 0 else 1
        n = A_.cross(F) * (-s)                                 # the palm looks to the middle
        wr = G - F * 0.074 - n * 0.026
        self.hands[k].set((0.93, 0.95, 0.96, 0.96), 0.75), self.hands[k].place(B.grip(wr, F, n))
        wb = wr - F * 0.055
        el = elbow(sh, wb, 0.315, R @ V3((s * 0.75, 0.10, -0.85)))
        self.sl[k].set(sh, el, wb, R @ V3((0, 0, 1)))
        z = self.head.size
        c = G - A_ * 0.222 * z
        aim = V3(aim) if aim is not None else c + R @ V3((0, -5, 0))
        d = (aim - c).normalized()
        yaw = math.atan2(d.x, -d.y)
        X = tr(c) @ (V3((0, 0, 1)).rotation_difference(A_)).to_matrix().to_4x4() @ rot(yaw, 4, "Z") @ rot(tip - math.asin(max(-1, min(1, d.z))) * 0.55, 4, "X") @ rot(roll, 4, "Y")
        self.head.root.matrix_world = X
        self.head.face(jaw, smile, lids, look)
        self.eye = X @ V3((0, -0.12, 0.012))
        k2 = 1 - k                                             # the other hand keeps the reins
        g2 = M @ V3((-s * 0.070, -0.335 - 0.06 * rein, 1.585 + 0.05 * rein))
        sh2 = M @ V3((-s * 0.185, 0.012, 1.945))
        F2, n2 = (R @ V3((s * 0.25, -1, -0.05))).normalized(), (R @ V3((s * 1.0, 0.25, -0.15))).normalized()
        self.hands[k2].set((0.92, 0.94, 0.95, 0.95), 0.8)
        w2 = g2 - F2 * 0.074 - n2 * 0.026
        self.hands[k2].place(B.grip(w2, F2, n2))
        wb2 = w2 - F2 * 0.055
        self.sl[k2].set(sh2, elbow(sh2, wb2, 0.300, R @ V3((-s * 0.8, 0.5, -0.5))), wb2, R @ V3((0, 0, 1)))
        for o, b in zip(self.reins, st.bits):
            mid = b.lerp(g2, 0.55) + V3((0, 0, -0.10 * (1 - rein)))
            o.set(b, mid, g2)
        self.m["glowk"].default_value = 0.16 * glow
        self.lamp.location = self.eye + d * 0.20
        self.lamp.data.energy = 2.6 * glow
        self.halo(c, cam, 0.62 * z, 0.22 * glow)
        self.c, self.G = c, G

    def all(self):
        return fam(self.root) + fam(self.head.root) + [s.o for s in self.sl + self.reins] + [o for h in self.hands for o in (h.ob, h.nob)]

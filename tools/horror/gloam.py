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
AIR = 0.0050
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
        hoodie=D.mat("l_hoodie", (0.115, 0.150, 0.175), 0.98, (0.075, 0.100, 0.120), 120, 0.7), oldh=D.mat("l_oldh", (0.56, 0.395, 0.320), 0.55, (0.460, 0.300, 0.235), 40, 0.45), oldn=D.mat("l_oldn", (0.60, 0.47, 0.38), 0.4), white=D.mat("l_white", (0.74, 0.74, 0.70), 0.6, (0.52, 0.52, 0.50), 60),
        slate=None, ivory=D.mat("l_ivory", (0.66, 0.60, 0.46), 0.3), glove=D.mat("l_glove", (0.110, 0.250, 0.560), 0.42, (0.090, 0.210, 0.490), 70, 0.25), scrub=D.mat("l_scrub", (0.62, 0.64, 0.66), 0.95, (0.54, 0.56, 0.58), 100, 0.3),
        gown=D.mat("l_gown", (0.40, 0.52, 0.54), 0.95, (0.32, 0.43, 0.46), 24, 0.4))
    m.pop("slate")
    b = m["gold"].node_tree.nodes["Principled BSDF"].inputs
    m["goldk"] = b["Emission Strength"]
    b["Emission Color"].default_value, b["Emission Strength"].default_value = (1.0, 0.56, 0.13, 1), 0.035
    # the head: pale as dough, and it glows a little from inside, like wood that rots in the dark
    m["dough"] = A.mapped("l_dough", (0.560, 0.560, 0.330), (0.430, 0.450, 0.245), (0.300, 0.130, 0.070), (0.060, 0.055, 0.020), 38, 0.22, 0.45)
    b = m["dough"].node_tree.nodes["Principled BSDF"]
    nt = m["dough"].node_tree
    nt.links.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"])
    m["glowk"] = b.inputs["Emission Strength"]
    m["gramp"] = A.mapped("l_gramp", (0.600, 0.425, 0.345), (0.510, 0.335, 0.265), (0.500, 0.235, 0.190), (0.130, 0.070, 0.055), 55, 0.18, 0.55)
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
            A.ball(kind + "_pupilb", (0, -0.0122 * k, 0), ((0.0026 if glow else 0.0035) * k, 0.0030 * k, (0.0026 if glow else 0.0035) * k), bk, e, 20)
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
    me.update()
    N = np.empty(len(me.vertices) * 3, np.float32)
    me.vertex_normals.foreach_get("vector", N)
    N = N.reshape(-1, 3).astype(float)
    N *= np.sign(((P - np.array((0, 0.016, 0.034))) * N).sum(1).mean())    # sculpt.py leaves some of them inside out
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
        self.eye = self.c = self.G = V3((0, -2, 1.8))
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
        self.lamp.data.energy = 0.0                             # dark until somebody poses him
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

    def pose(self, st, cam, t=0.0, lean=0.0, twist=0.0, hold=(0.42, -0.34, 2.13), side=1, aim=None, tip=0.0, roll=0.0, jaw=0.0, smile=0.0, lids=0.0, look=(0, 0), glow=1.0, wind=0.0, bob=0.0, rein=0.0, haze=1.0):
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
        self.halo(c, cam, 0.62 * z, 0.22 * glow * haze)
        self.c, self.G = c, G

    def all(self):
        return fam(self.root) + fam(self.head.root) + [s.o for s in self.sl + self.reins] + [o for h in self.hands for o in (h.ob, h.nob)]


# ================================================================ the evening
# low, middle, high, zenith for the side of the sunset; the same for the other side; cloud colours (sunset side, other side); strength, clouds, stars, sun disc
SKIES = dict(
    sunset=(((1.00, 0.46, 0.13), (0.95, 0.26, 0.15), (0.40, 0.155, 0.235), (0.055, 0.080, 0.150)), ((0.30, 0.155, 0.215), (0.225, 0.130, 0.225), (0.090, 0.092, 0.180), (0.040, 0.062, 0.130)), ((1.00, 0.33, 0.13), (0.40, 0.155, 0.185)), 1.0, 0.85, 0.0, 1.0),
    dusk=(((0.80, 0.20, 0.090), (0.48, 0.115, 0.125), (0.140, 0.075, 0.160), (0.020, 0.036, 0.085)), ((0.085, 0.060, 0.120), (0.060, 0.052, 0.115), (0.030, 0.040, 0.095), (0.014, 0.025, 0.064)), ((0.52, 0.105, 0.080), (0.075, 0.050, 0.100)), 0.85, 0.80, 0.25, 0.0),
    night=(((0.044, 0.055, 0.088), (0.026, 0.036, 0.070), (0.012, 0.020, 0.048), (0.006, 0.011, 0.030)), ((0.036, 0.048, 0.080), (0.022, 0.032, 0.064), (0.011, 0.019, 0.046), (0.006, 0.011, 0.030)), ((0.020, 0.026, 0.045), (0.020, 0.026, 0.045)), 0.85, 0.35, 1.0, 0.0),
    dawn=(((0.42, 0.36, 0.42), (0.30, 0.32, 0.44), (0.185, 0.260, 0.400), (0.110, 0.185, 0.330)), ((1.00, 0.70, 0.40), (0.95, 0.56, 0.40), (0.42, 0.40, 0.46), (0.130, 0.205, 0.340)), ((0.62, 0.42, 0.42), (1.00, 0.58, 0.38)), 1.0, 0.75, 0.0, 0.0))
SUN = V3((-0.105, -1.0, 0.022)).normalized()                    # half behind the hills
DAWN = V3((0.35, 1.0, 0.13)).normalized()


def mixsky(a, b, k):
    f = lambda x, y: tuple(f(p, q) for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * k    # noqa: E731
    return f(SKIES[a], SKIES[b])


class Sky:
    """A sky that burns on one side and is cold on the other, with streaks of cloud, stars that turn and half a sun."""

    def __init__(self, sc):
        nt = sc.world.node_tree
        self.bg = nt.nodes["Background"]
        N, L = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new

        def math_(op, a, b=None, c=None):
            m = N("Math")
            m.operation = op
            for i, q in enumerate((a, b, c)):
                if q is None:
                    continue
                if isinstance(q, (int, float)):
                    m.inputs[i].default_value = q
                else:
                    L(q, m.inputs[i])
            return m.outputs[0]

        def rng_(v, a, b, c=0.0, d=1.0):
            m = N("MapRange")
            m.interpolation_type = "SMOOTHSTEP"
            for k, q in zip(("From Min", "From Max", "To Min", "To Max"), (a, b, c, d)):
                m.inputs[k].default_value = q
            L(v, m.inputs["Value"])
            return m.outputs["Result"]

        def mix(f, a, b, how="MIX"):
            m = N("Mix")
            m.data_type, m.blend_type = "RGBA", how
            for k, q in (("Factor", f), ("A", a), ("B", b)):
                s = [x for x in m.inputs if x.name == k and (x.type == "RGBA" or k == "Factor")][0]
                if isinstance(q, (int, float)):
                    s.default_value = q
                elif isinstance(q, tuple):
                    s.default_value = (*q, 1)
                else:
                    L(q, s)
            return [x for x in m.outputs if x.type == "RGBA"][0]
        tc = N("TexCoord")
        no = N("VectorMath")
        no.operation = "NORMALIZE"
        L(tc.outputs["Generated"], no.inputs[0])
        sx = N("SeparateXYZ")
        L(no.outputs[0], sx.inputs[0])
        z, y, x = sx.outputs["Z"], sx.outputs["Y"], sx.outputs["X"]
        side = rng_(math_("MULTIPLY", y, -1.0), -0.35, 0.80)
        self.r = []
        for k in range(2):
            rp = N("ValToRGB")
            L(z, rp.inputs[0])
            e = rp.color_ramp.elements
            e[0].position, e[1].position = 0.0, 0.75
            e.new(0.10), e.new(0.30)
            self.r.append(rp)
        base = mix(side, self.r[1].outputs[0], self.r[0].outputs[0])
        # clouds: long streaks on a flat ceiling
        dv = math_("ADD", math_("MAXIMUM", z, 0.0), 0.085)
        cv = N("CombineXYZ")
        L(math_("DIVIDE", x, dv), cv.inputs[0]), L(math_("DIVIDE", y, dv), cv.inputs[1])
        self.drift = cv.inputs[2]
        mp = N("Mapping")
        mp.inputs["Scale"].default_value = (0.36, 0.95, 1.0)
        mp.inputs["Rotation"].default_value = (0, 0, 0.22)
        L(cv.outputs[0], mp.inputs[0])
        nz_ = N("TexNoise")
        nz_.inputs["Scale"].default_value, nz_.inputs["Detail"].default_value, nz_.inputs["Roughness"].default_value, nz_.inputs["Distortion"].default_value = 0.85, 7, 0.60, 0.5
        L(mp.outputs[0], nz_.inputs["Vector"])
        cl = rng_(nz_.outputs["Fac"], 0.47, 0.66)
        self.cloud = N("Math")
        self.cloud.operation = "MULTIPLY"
        L(math_("MULTIPLY", cl, rng_(z, 0.0, 0.05)), self.cloud.inputs[0])
        rim = rng_(nz_.outputs["Fac"], 0.50, 0.72)                 # thick parts are dark below
        self.ccol = [N("RGB"), N("RGB")]
        cc = mix(side, self.ccol[1].outputs[0], self.ccol[0].outputs[0])
        cd = mix(math_("MULTIPLY", rim, 0.62), cc, mix(0.62, cc, (0.0, 0.0, 0.0)))
        base = mix(self.cloud.outputs[0], base, cd)
        # stars
        vr = N("VectorRotate")
        vr.rotation_type = "AXIS_ANGLE"
        vr.inputs["Axis"].default_value = (0.10, 0.62, 0.78)
        L(no.outputs[0], vr.inputs["Vector"])
        self.turn = vr.inputs["Angle"]
        st = None
        for sc_, r_, k in ((46.0, 0.060, 1.0), (95.0, 0.060, 0.42)):
            vo = N("TexVoronoi")
            vo.inputs["Scale"].default_value = sc_
            L(vr.outputs[0], vo.inputs["Vector"])
            sp = N("SeparateColor")
            L(vo.outputs["Color"], sp.inputs[0])
            s = math_("MULTIPLY", math_("MULTIPLY", rng_(vo.outputs["Distance"], r_ * 1.9, r_ * 0.4), math_("POWER", sp.outputs[0], 3.0)), k)
            st = s if st is None else math_("ADD", st, s)
        self.star = N("Math")
        self.star.operation = "MULTIPLY"
        L(math_("MULTIPLY", st, rng_(z, 0.02, 0.22)), self.star.inputs[0])
        stc = mix(1.0, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))
        m2 = N("VectorMath")
        m2.operation = "SCALE"
        m2.inputs[0].default_value = (0.86, 0.93, 1.0)
        L(math_("MULTIPLY", self.star.outputs[0], math_("SUBTRACT", 1.0, self.cloud.outputs[0])), m2.inputs["Scale"])
        ad = N("VectorMath")
        L(base, ad.inputs[0]), L(m2.outputs[0], ad.inputs[1])
        # the sun and the fire round it
        dt = N("VectorMath")
        dt.operation = "DOT_PRODUCT"
        dt.inputs[1].default_value = SUN
        L(no.outputs[0], dt.inputs[0])
        c = dt.outputs["Value"]
        dk, gl = rng_(c, math.cos(math.radians(2.55)), math.cos(math.radians(2.35))), math_("POWER", math_("MAXIMUM", c, 0.0), 60.0)
        self.sun = N("VectorMath")
        self.sun.operation = "SCALE"
        s1, s2, s3 = N("VectorMath"), N("VectorMath"), N("VectorMath")
        s1.operation = s2.operation = "SCALE"
        s1.inputs[0].default_value, s2.inputs[0].default_value = (4.6, 2.05, 0.62), (0.62, 0.21, 0.045)
        L(dk, s1.inputs["Scale"]), L(gl, s2.inputs["Scale"]), L(s1.outputs[0], s3.inputs[0]), L(s2.outputs[0], s3.inputs[1]), L(s3.outputs[0], self.sun.inputs[0])
        a2 = N("VectorMath")
        L(ad.outputs[0], a2.inputs[0]), L(self.sun.outputs[0], a2.inputs[1])
        L(a2.outputs[0], self.bg.inputs["Color"])
        _ = stc

    def set(self, a, b=None, k=0.0, turn=0.0, drift=0.0, dim=1.0, east=0.4):
        """a..b by k. east: how much of the far air takes the colour of the cold side (1 when the camera looks at the hospital)."""
        W_, E_, c, s, cl, st, su = mixsky(a, b or a, k)
        for rp, cols in zip(self.r, (W_, E_)):
            for e, q in zip(rp.color_ramp.elements, cols):
                e.color = (*q, 1)
        for n, q in zip(self.ccol, c):
            n.outputs[0].default_value = (*q, 1)
        self.bg.inputs["Strength"].default_value = s * dim
        self.cloud.inputs[1].default_value, self.star.inputs[1].default_value, self.sun.inputs["Scale"].default_value = cl, 5.0 * st, su
        self.turn.default_value, self.drift.default_value = turn, drift
        lo = [(1 - east) * 0.62 * p + east * q for p, q in zip(W_[1], E_[0])]
        BI.mist(tuple(0.62 * s * dim * q for q in lo))
        return lo


# ---------------------------------------------------------------- the road through the bog
RW, WX = 1.30, 1.78                                             # half the road; the walls
GATES = (-9.0, -19.0, -30.0, -43.0)
HX, HY, HZ = 14.0, 165.0, 15.0                                 # the hospital


def fbm(x, y, f, s=0.0, o=3):
    """Cheap smooth noise for many points."""
    r = np.random.default_rng(int(s * 10) + 5)
    out, a = 0.0, 1.0
    for k in range(o):
        for _ in range(4):
            q, p, w = r.uniform(0, 2 * PI), r.uniform(0, 2 * PI), r.uniform(0.7, 1.4)
            out = out + a * np.sin((x * C(q) + y * S(q)) * f * w + p + 0.6 * np.sin((x * S(q) - y * C(q)) * f * w * 0.7 + p * 2)) / 4
        f, a = f * 2.1, a * 0.5
    return out


def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = np.abs(x)
    z = 0.030 * np.exp(-(d / 0.26) ** 2) - 0.034 * np.exp(-((d - 0.70) / 0.17) ** 2) + 0.010 * fbm(x, y, 5.0, 1.0)
    off = sm((d - 1.95) / 1.6)
    z = z + off * (0.10 * fbm(x, y, 1.1, 2.0) + 0.42 * fbm(x, y, 0.16, 3.0) - 0.10)
    z = z + (HZ - 0.2) * sm((y - 82.0) / 68.0) * (1 - 0.35 * sm((np.abs(x - HX) - 40) / 80))
    return z


def pools():
    """Black water between the heather: where the noise is low, outside the walls."""
    r = random.Random(4)
    out = []
    while len(out) < 26:
        s = r.choice((-1, 1))
        x, y = s * r.uniform(4.0, 34), r.uniform(-90, 75)
        if all((x - a) ** 2 + (y - b) ** 2 > (q + 3) ** 2 for a, b, q, *_ in out):
            out.append((x, y, r.uniform(0.9, 3.4), r.uniform(0.35, 0.7), r.uniform(0, PI)))
    return out


def near_mesh(rng, m, sub, jag):
    """A field stone with few points."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    o = V3((rng.uniform(0, 99), rng.uniform(0, 99), 0))
    for v in bm.verts:
        p = v.co.copy()
        q = V3([math.copysign(abs(c) ** 0.72, c) for c in p])
        v.co = q * (0.86 + jag * noise.noise(p * 0.9 + o) + 0.10 * noise.noise(p * 2.6 + o))
    me = bpy.data.meshes.new("wallstone")
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(m)
    return me


def stones(name, mes, spots):
    """spots: (x, y, z, (sx, sy, sz), turn, tilt). One object."""
    r = np.random.default_rng(8)
    pick = r.integers(0, len(mes), len(spots))
    vs, fs, b = [], [], 0
    for k, me in enumerate(mes):
        a = np.array([(*s[:3], *s[3], s[4], s[5]) for s, p in zip(spots, pick) if p == k])
        v = co(me)
        f = np.array([tuple(p.vertices) for p in me.polygons])
        X = v[None] * a[:, None, 3:6]
        ct, st = np.cos(a[:, 7:8]), np.sin(a[:, 7:8])
        y, z = X[..., 1] * ct - X[..., 2] * st, X[..., 1] * st + X[..., 2] * ct
        c, s = np.cos(a[:, 6:7]), np.sin(a[:, 6:7])
        O = np.stack([X[..., 0] * c - y * s + a[:, 0:1], X[..., 0] * s + y * c + a[:, 1:2], z + a[:, 2:3]], -1)
        vs.append(O.reshape(-1, 3))
        fs.append((f[None] + (np.arange(len(a)) * len(v))[:, None, None] + b).reshape(-1, f.shape[1]))
        b += len(a) * len(v)
    return E.solid(name, np.concatenate(vs), np.concatenate(fs), mes[0].materials[0])


class Road:
    """The bog road: ruts with water, two walls of field stones, four gates, thorn trees, mountains, the hospital."""

    def __init__(self, sc, m, seed=7):
        rng = random.Random(seed)
        n0 = set(bpy.data.objects)
        a = _air
        peat = a(D.mat("g_peat", (0.050, 0.036, 0.026), 0.95, (0.026, 0.019, 0.015), 5, 0.9))
        track = a(U._wet(D.mat("g_track", (0.120, 0.092, 0.068), 0.75, (0.058, 0.044, 0.034), 7, 0.9), 0.52, 0.45))
        gr = a(D.mat("g_grass", (0.150, 0.120, 0.044), 0.85, (0.080, 0.074, 0.030), 6))
        gr2 = a(D.mat("g_heath", (0.090, 0.046, 0.044), 0.9, (0.048, 0.032, 0.026), 9))
        rock = a(D.mat("g_rock", (0.185, 0.175, 0.170), 0.92, (0.085, 0.082, 0.080), 9, 0.9))
        lich = a(D.mat("g_rock2", (0.260, 0.245, 0.200), 0.95, (0.110, 0.105, 0.095), 14, 0.9))
        wood = a(D.mat("g_wood", (0.120, 0.106, 0.094), 0.9, (0.058, 0.050, 0.045), 18, 0.7))
        iron = a(BI._metal(D.mat("g_iron", (0.070, 0.048, 0.038), 0.6, (0.040, 0.026, 0.020), 60, 0.4), 0.5))
        far = a(D.mat("g_hill", (0.030, 0.024, 0.026), 1.0, (0.018, 0.015, 0.018), 0.05))
        bark = a(D.mat("g_bark", (0.060, 0.048, 0.042), 0.95, (0.030, 0.025, 0.023), 12, 0.7))
        water = D.mat("g_water", (0.010, 0.009, 0.010), 0.045)
        water.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 1.0
        self.water = water
        wet = D.mat("g_wet", (0.020, 0.017, 0.016), 0.24)
        wet.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.8
        # the ground: fine near the road, coarse far away
        def lay(name, x0, x1, y0, y1, nx, ny, mt, px=1.0, dz=0.0):    # noqa: E306
            f = lambda u, v: (lambda X, Y: (X, Y, height(X, Y) + dz))(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v)    # noqa: E731
            return V.grid(name, nx, ny, f, mt)
        lay("g_road", -1.95, 1.95, -24, 22, 66, 760, track), lay("g_road", -1.95, 1.95, 22, 160, 22, 420, track), lay("g_road", -1.95, 1.95, -190, -24, 22, 420, track)
        for s in (-1, 1):
            q = sorted((1.95 * s, 14.0 * s))
            lay("g_moor", *q, -34, 34, 70, 330, peat)
            q = sorted((14.0 * s, 60.0 * s))
            lay("g_moor", *q, -190, 190, 40, 330, peat)
            q = sorted((60.0 * s, 420.0 * s))
            lay("g_moor", *q, -420, 420, 40, 90, peat)
            q = sorted((1.95 * s, 14.0 * s))
            lay("g_moor", *q, -190, -34, 24, 160, peat), lay("g_moor", *q, 34, 190, 24, 160, peat)
        lay("g_moor", -60, 60, -420, -190, 40, 40, peat, dz=-0.05), lay("g_moor", -60, 60, 190, 420, 40, 40, peat, dz=-0.05)
        # water in the ruts and in the bog
        for k in range(0):
            y, s = rng.uniform(-60, 40), rng.choice((-1, 1))
            L = rng.uniform(0.35, 1.5)
            wd, L = rng.uniform(0.09, 0.155) * 0.8, rng.uniform(0.22, 0.85) * 0.7
            sq = lambda c: math.copysign(abs(c) ** 0.95, c)    # noqa: E731
            pts = [(s * 0.70 + wd * sq(C(t)) * (1.0 + 0.30 * S(3 * t + k) + 0.18 * S(5 * t + 2 * k) + 0.10 * S(9 * t)), y + L * sq(S(t)) * (1 + 0.22 * S(2 * t + k) + 0.14 * S(7 * t + k)), float(height(0.70, y)) + 0.016) for t in [2 * PI * i / 40 for i in range(40)]]
            D.loft("g_puddle", [pts, [(s * 0.70 + (x - s * 0.70) * 0.02, y + (q - y) * 0.02, z) for x, q, z in pts]], wet, None, cap=False)
        self.pool = pools()
        for x, y, r, sq, an in self.pool:
            z = float(height(x, y)) + 0.10
            pts = [(x + r * (C(t) * C(an) - sq * S(t) * S(an)) * (1 + 0.16 * S(3 * t + x) + 0.08 * S(5 * t + y)), y + r * (C(t) * S(an) + sq * S(t) * C(an)) * (1 + 0.16 * S(3 * t + x) + 0.08 * S(5 * t + y)), z) for t in [2 * PI * i / 60 for i in range(60)]]
            D.loft("g_pool", [pts, [(x + (p - x) * 0.01, y + (q - y) * 0.01, z) for p, q, _ in pts]], water, None, cap=False)
        # grass and heather
        me = [D.tuft(rng, gr, 26, 0.30, 0.55), D.tuft(rng, gr, 20, 0.42, 0.75), D.tuft(rng, gr2, 34, 0.24, 0.80)]
        inp = lambda x, y: any(((x - a_) * C(c) + (y - b) * S(c)) ** 2 + ((-(x - a_) * S(c) + (y - b) * C(c)) / q) ** 2 < (r * 1.05) ** 2 for a_, b, r, q, c in self.pool)    # noqa: E731
        for k, me_ in enumerate(me):
            sp = []
            for _ in range((2600, 1500, 2600)[k]):
                w = rng.random()
                if w < 0.40:
                    x, y = rng.choice((-1, 1)) * rng.uniform(2.10, 6.5), rng.uniform(-40, 40)
                else:
                    x, y = rng.choice((-1, 1)) * (2.2 + 30 * rng.random() ** 1.6), rng.uniform(-110, 95)
                if not inp(x, y):
                    sp.append((x, y, float(height(x, y)) - 0.02, rng.uniform(0.7, 1.5) * (1 + 0.02 * abs(x)), rng.uniform(0, 6.28), rng.uniform(-0.15, 0.15)))
            D.merged("g_tufts", me_, sp)
        sp = []
        for _ in range(1500):                                   # the strip in the middle of the road and the edges of it
            y = rng.uniform(-34, 34)
            x = rng.gauss(0, 0.13) if rng.random() < 0.55 else rng.choice((-1, 1)) * rng.uniform(1.12, 1.62)
            if abs(x) < 0.5 and -1.6 < y < 1.6:
                continue                                        # bare gravel where the ring will lie
            sp.append((x, y, float(height(x, y)) - 0.012, rng.uniform(0.16, 0.42) if abs(x) < 0.6 else rng.uniform(0.3, 0.7), rng.uniform(0, 6.28), rng.uniform(-0.2, 0.2)))
        D.merged("g_strip", me[0], sp)
        gm = [near_mesh(rng, rock, 1, 0.3) for _ in range(3)]
        sp = []
        for _ in range(5200):
            y = rng.uniform(-3.5, 3.5) if rng.random() < 0.45 else rng.uniform(-26, 24)
            x, q = rng.uniform(-1.6, 1.6), rng.uniform(0.004, 0.015) * (1 + 1.2 * (rng.random() < 0.04))
            sp.append((x, y, float(height(x, y)) + q * 0.25, (q, q * rng.uniform(0.7, 1.2), q * 0.65), rng.uniform(0, 6.28), rng.uniform(-0.3, 0.3)))
        stones("g_gravel", gm, sp)
        # the walls
        ms = [near_mesh(rng, q, 2, 0.34) for q in (rock,) * 4]
        ml = [near_mesh(rng, lich, 2, 0.34) for _ in range(2)]
        A1, A2 = [], []
        for s in (-1, 1):
            z, row = 0.05, 0
            while z < 0.98:
                hh, y = rng.uniform(0.085, 0.135), -46 + rng.uniform(0, 0.2)
                top = z + hh * 1.6 >= 0.98
                while y < 40:
                    wd = rng.choice((0.15, 0.20, 0.27, 0.36)) * rng.uniform(0.85, 1.2) * (1.0 if not top else 1.15)
                    q = (s * (WX + 0.14 - 0.04 * z) + rng.uniform(-0.025, 0.025), y + wd / 2, float(height(s * WX, y)) + z + rng.uniform(-0.012, 0.012), (wd * 0.60, 0.21 if not top else 0.25, hh * 0.98), PI / 2 + rng.uniform(-0.07, 0.07), rng.uniform(-0.08, 0.08))
                    (A2 if rng.random() < 0.16 else A1).append(q)
                    y += wd
                z, row = z + hh * 1.52, row + 1
        stones("g_wall", ms, A1), stones("g_wall", ml, A2)
        lo = [near_mesh(rng, rock, 1, 0.3) for _ in range(3)]
        sp = []
        for s in (-1, 1):
            for y0, y1 in ((-190, -46), (40, 150)):
                y = y0
                while y < y1:
                    wd = rng.uniform(0.45, 0.95)
                    for q in range(3):
                        sp.append((s * (WX + 0.14), y + wd / 2 + 0.2 * q, float(height(s * WX, y)) + 0.16 + 0.32 * q, (wd * 0.62, 0.24, 0.19), PI / 2 + rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1)))
                    y += wd
        stones("g_wallfar", lo, sp)
        # the gates across the road
        self.gate, pil = [], []
        for y in GATES:
            z0 = 0.0
            for s in (-1, 1):
                for j in range(9):
                    for q in range(4):
                        t = q * PI / 2 + 0.6 * (j % 2)
                        pil.append((s * 1.62 + 0.13 * C(t), y + 0.13 * S(t), z0 + 0.08 + 0.150 * j, (0.165, 0.135, 0.088), t + PI / 2, rng.uniform(-0.06, 0.06)))
                pil.append((s * 1.62, y, z0 + 1.45, (0.30, 0.28, 0.075), rng.uniform(0, 1), 0.03))
            g = H.empty("g_gate", None, (-1.36, y, z0))
            for k, z in enumerate((0.26, 0.44, 0.64, 0.87, 1.13)):
                bx("g_bar", (1.34, 0, z), (2.62, 0.034, 0.095), wood, g, 0.010, (0, rng.uniform(-0.006, 0.006), 0))
            bx("g_heel", (0.05, 0, 0.72), (0.095, 0.070, 1.20), wood, g, 0.012), bx("g_head", (2.62, 0, 0.70), (0.080, 0.060, 1.10), wood, g, 0.012)
            ln = math.hypot(2.5, 0.80)
            bx("g_brace", (1.32, -0.030, 0.69), (ln, 0.026, 0.085), wood, g, 0.010, (0, -math.atan2(0.80, 2.5), 0))
            for z in (0.30, 1.08):
                bx("g_strap", (0.30, -0.024, z), (0.62, 0.008, 0.045), iron, g, 0.002)
            o = B.torus("g_latch", 0.055, 0.007, 0.0, iron, g)
            o.matrix_local = tr((2.70, -0.035, 0.98)) @ rot(PI / 2, 4, "X")
            self.gate.append(g)
        stones("g_pillar", ms, pil)
        # thorns bent by the wind
        th = [E.thorn(rng, bark, (0.9, 0.35)) for _ in range(3)]
        for k, (x, y, s) in enumerate(((3.9, -13, 1.25), (-4.6, -26, 1.5), (5.6, -47, 1.5), (4.5, 16, 1.15), (-5.6, 27, 1.5), (-7.5, 42, 1.7), (9.0, 58, 1.8), (-9, -62, 1.7), (15, -80, 2.0), (-20, 8, 1.7), (21, -5, 1.8))):
            D.put(th[k % 3], x, y, float(height(x, y)) - 0.05, s, rng.uniform(-0.4, 0.4))
        # mountains: long ragged backs, one behind the other
        for k, (d, h, s) in enumerate(((330, 26, 1.0), (520, 62, 2.0), (760, 105, 3.0))):
            t = np.linspace(0, 2 * PI, 700)
            q = 0.5 + 0.5 * fbm(t * 6, 0 * t + s, 1.0, 4.0 + k, 5)
            q = h * (0.25 + 0.75 * q) * (1 - 0.55 * np.exp(-((np.abs(t - 1.5 * PI)) / 0.30) ** 2))    # lower where the sun goes down
            v = np.concatenate([np.stack([d * np.cos(t), d * np.sin(t), 0 * t - 12], 1), np.stack([(d + h * 1.2) * np.cos(t), (d + h * 1.2) * np.sin(t), q], 1)])
            i = np.arange(699)
            o = E.solid("g_ridge", v, np.stack([i, i + 1, i + 701, i + 700], 1), far)
            o.visible_shadow = False
        self._hospital(m)
        self.obs = [o for o in bpy.data.objects if o not in n0]
        for o in self.obs:
            if o.name.startswith(("g_strip", "g_gravel", "g_tufts")):
                o.visible_shadow = not o.name.startswith("g_gravel")

    def _hospital(self, m):
        wall = _air(D.mat("h_wall", (0.150, 0.140, 0.150), 0.9, (0.115, 0.108, 0.118), 0.3))
        dark = _air(D.mat("h_dark", (0.014, 0.016, 0.022), 0.25))
        frame = _air(D.mat("h_frame", (0.25, 0.24, 0.24), 0.7))
        self.cool, b1 = V.emit("h_cool", (0.62, 0.86, 0.92), 0.55)
        self.warm, self.wk = V.emit("h_warm", (1.0, 0.66, 0.26), 6.0)
        self.sign, self.sk = V.emit("h_sign", (0.92, 0.96, 1.0), 2.2)
        r = self.hos = H.empty("hos", None, (HX, HY, HZ - 0.4))
        bx("h_body", (0, 6, 7.0), (46, 12, 14.4), wall, r, 0.05), bx("h_wing", (-28, 9, 4.5), (18, 10, 9.4), wall, r, 0.05), bx("h_tower", (16.5, 5.6, 9.2), (7, 13, 19.0), wall, r, 0.05)
        rr = random.Random(5)
        for f in range(4):
            for k in range(13):
                x, z = -20.8 + 2.75 * k, 2.4 + 3.3 * f
                if x > 12.4:
                    continue
                mine = f == 3 and k == 9
                lit = rr.random()
                mt = self.warm if mine else self.cool if lit < 0.16 else dark
                bx("h_win", (x, -0.02, z), (1.55, 0.10, 1.75), mt, r, 0.0)
                for q in (-0.80, 0.0, 0.80):
                    bx("h_fr", (x + q, -0.09, z), (0.07, 0.06, 1.85), frame, r, 0.0)
                bx("h_fr", (x, -0.09, z - 0.92), (1.80, 0.20, 0.10), frame, r, 0.0), bx("h_fr", (x, -0.09, z + 0.92), (1.70, 0.08, 0.08), frame, r, 0.0)
                if mine:
                    self.win = V3((HX + x, HY - 0.15, HZ - 0.4 + z))
        for f in range(2):
            for k in range(5):
                bx("h_win", (-35 + 3.4 * k, 3.96, 2.4 + 3.3 * f), (1.6, 0.10, 1.7), self.cool if (f, k) == (0, 3) else dark, r, 0.0)
        for f in range(5):
            bx("h_win", (16.5, -0.92, 2.6 + 3.3 * f), (1.2, 0.10, 1.9), dark, r, 0.0)
        o = K.text("h_text", "HOSPITAL", 2.5, self.sign, (-4.5, -0.4, 15.6), (PI / 2, 0, 0), r, 0.10)
        o.data.space_character = 1.12
        for x in (-10, -4.5, 1):
            bx("h_leg", (x, 0.2, 14.6), (0.10, 0.10, 1.2), frame, r, 0.0)
        self.glow = HU.halo("h_glow", (1.0, 0.62, 0.24))
        self.sglow = HU.halo("h_sglow", (0.70, 0.86, 1.0))

    def set(self, cam, gates=(0, 0, 0, 0), window=1.0, sign=1.0, glow=1.0):
        """gates: 0 shut .. 1 wide open (they swing toward the hospital)."""
        for g, a in zip(self.gate, gates):
            g.rotation_euler = (0, 0, 1.75 * a)
        self.wk.inputs["Emission Strength"].default_value = 6.0 * window
        self.sk.inputs["Emission Strength"].default_value = 2.2 * sign
        self.glow(self.win + V3((0, -0.6, 0)), cam, 5.0, 0.55 * window * glow)
        self.sglow(V3((HX - 4.5, HY - 1.2, HZ + 15.2)), cam, 13.0, 0.10 * sign * glow)
        self.wk.inputs["Base Color"].default_value = (0.6 * window + 0.010, 0.4 * window + 0.012, 0.16 * window + 0.018, 1)


# ================================================================ the ring, and the hands that wear it
def on_finger(h, q, curl, u=0.27, turn=0.0):
    """Where a ring sits on finger q of a hand: matrix with z along the finger, y away from the palm, and the finger's thickness there."""
    x0, z0, L, r0, sp = h.F[q]
    L, r0, c = L * h.long, r0 * h.thin, curl[q]
    ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))    # noqa: E731
    fine = np.linspace(-0.018, L, 240)
    j1, j2 = 0.47 * L, 0.75 * L
    an = c * (1.50 * ss((fine + 0.006) / 0.020) + 1.78 * ss((fine - j1 + 0.009) / 0.018) + 1.05 * ss((fine - j2 + 0.007) / 0.014)) + 0.06
    sx = sp * h.s * (1 - 0.8 * c)
    d = np.stack([S(sx) * np.cos(an), -np.sin(an), C(sx) * np.cos(an)], 1)
    P = np.cumsum(d, 0) * (fine[1] - fine[0])
    P += np.array((x0 * h.s * (0.93 + 0.07 * h.thin), 0.001, z0)) - P[np.searchsorted(fine, 0)]
    i = int(np.clip(np.searchsorted(fine, u * L), 0, 239))
    z = V3(d[i]).normalized()
    y = V3((0, math.cos(an[i]), math.sin(an[i])))
    y = (y - z * y.dot(z)).normalized()
    M = Matrix.Translation(P[i] * h.size) @ Matrix((y.cross(z), y, z)).transposed().to_4x4() @ rot(turn, 4, "Z")
    return h.root.matrix_world @ M, float(r0 * (1.04 - 0.24 * u) * h.size)


class Ring:
    """A plain old gold band, worn thin. place(matrix: z is the axis, inner radius)."""
    R = 0.0100

    def __init__(self, m, name="ring"):
        rows = []
        R = self.R
        for i in range(97):
            a = 2 * PI * i / 96
            row = []
            for j in range(20):
                b = 2 * PI * j / 20
                w, t = 0.0036 * math.copysign(abs(S(b)) ** 0.7, S(b)), 0.00125 * C(b)
                q = R + 0.00125 + t * (1.0 + 0.10 * noise.noise((C(a) * 3, S(a) * 3, b)))
                row.append((C(a) * q, S(a) * q, w))
            rows.append(row)
        self.o = D.loft(name, rows, m["gold"], None, cap=False)
        self.o.name = name

    def place(self, M=None, r=None):
        self.o.matrix_world = FAR if M is None else M @ Matrix.Scale((r or self.R) / self.R, 4)
        self.o.hide_render = self.o.hide_viewport = M is None


def thumbtip(h, th):
    s = h.s
    a, b = np.array((0.066, -0.021, 0.106)), np.array((-0.004, -0.046, 0.070))
    return V3((a * (1 - th) + b * th) * (s, 1, 1)) * h.size


_PIN = {}


def pinch(h, at, F, n, gap=0.021, rest=(0.62, 0.74, 0.84)):
    """The hand holds something of that thickness between finger and thumb at a place. Returns the wrist's place."""
    key = (h.name if hasattr(h, "name") else id(h), round(gap, 4))
    if key not in _PIN:
        best, root = None, h.root.matrix_world.copy()
        h.root.matrix_world = Matrix.Identity(4)
        for c in np.linspace(0.20, 0.75, 34):
            M, r = on_finger(h, 0, (c, 0, 0, 0), 0.93)
            p = M.translation - M.to_3x3() @ V3((0, r * 0.8, 0))
            for th in np.linspace(0.3, 1.0, 22):
                q = thumbtip(h, th)
                d = (p - q).length - 0.0075 * h.size
                e = abs(d - gap) + 0.15 * abs(th - 0.75) * 0.02
                if best is None or e < best[0]:
                    best = (e, c, th, (p + q) / 2)
        h.root.matrix_world = root
        _PIN[key] = best
    _, c, th, P = _PIN[key]
    h.set((c, *rest), th)
    R = B.grip(V3((0, 0, 0)), V3(F), V3(n))
    w = V3(at) - R.to_3x3() @ P
    h.place(B.grip(w, V3(F), V3(n)))
    return w


CURL = dict(flat=(0.05, 0.05, 0.05, 0.08), soft=(0.24, 0.27, 0.30, 0.34), fist=(0.93, 0.95, 0.96, 0.96), cup=(0.30, 0.33, 0.34, 0.36), pinch=(0.52, 0.62, 0.74, 0.84), rest=(0.16, 0.20, 0.24, 0.30))


def mixc(a, b, k):
    a, b = (CURL[q] if isinstance(q, str) else q for q in (a, b))
    return tuple(x + (y - x) * k for x, y in zip(a, b))


# ================================================================ the kitchen at home
KX, KY, KZ = -118.0, -60.0, 1.2                                # the floor; the window looks to the sunset (-Y)


class Kitchen:
    """A sink under a window that looks at the bog. Years ago his hands, tonight a phone and a ring in a saucer."""
    TOP = 0.90

    def __init__(self, sc, m, rng):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("kit", None, (KX, KY, KZ))
        tile = D.mat("k_tile", (0.50, 0.47, 0.37), 0.22, (0.43, 0.40, 0.31), 3, 0.05)
        wall = D.mat("k_wall", (0.33, 0.36, 0.30), 0.95, (0.27, 0.30, 0.25), 4, 0.1)
        wood = D.mat("k_wood", (0.190, 0.118, 0.072), 0.42, (0.115, 0.068, 0.042), 6, 0.15)
        paint = D.mat("k_paint", (0.60, 0.57, 0.48), 0.45, (0.50, 0.47, 0.39), 14, 0.1)
        sink = D.mat("k_sink", (0.74, 0.72, 0.66), 0.12, (0.66, 0.63, 0.56), 5)
        brass = BI._metal(D.mat("k_brass", (0.42, 0.33, 0.20), 0.30, (0.24, 0.18, 0.11), 30, 0.1), 0.9)
        cloth = D.mat("k_cloth", (0.52, 0.12, 0.095), 0.95, (0.40, 0.085, 0.070), 60, 0.3)
        lace = D.mat("k_lace", (0.66, 0.62, 0.52), 0.95, (0.54, 0.50, 0.41), 40, 0.3)
        T = self.TOP
        # the wall with the window; the opening is 1.30 wide, from 1.10 to 2.10
        for c, s in (((-1.75, -0.66, 1.4), (2.20, 0.16, 2.8)), ((1.75, -0.66, 1.4), (2.20, 0.16, 2.8)), ((0, -0.66, 0.55), (1.30, 0.16, 1.10)), ((0, -0.66, 2.45), (1.30, 0.16, 0.70))):
            bx("k_wallp", c, s, wall, r, 0.0)
        bx("k_side", (-1.55, 0.6, 1.4), (0.1, 2.6, 2.8), wall, r, 0.0), bx("k_side", (1.55, 0.6, 1.4), (0.1, 2.6, 2.8), wall, r, 0.0), bx("k_ceil", (0, 0.6, 2.62), (3.3, 2.8, 0.1), wall, r, 0.0)
        for k in range(20):                                     # a row of tiles behind the worktop
            bx("k_tile", (-1.425 + 0.150 * k, -0.572, T + 0.080), (0.145, 0.012, 0.145), tile, r, 0.004)
        bx("k_sill", (0, -0.60, 1.085), (1.42, 0.24, 0.035), paint, r, 0.008)
        for c, s in (((-0.625, -0.70, 1.60), (0.06, 0.06, 1.0)), ((0.625, -0.70, 1.60), (0.06, 0.06, 1.0)), ((0, -0.70, 1.13), (1.25, 0.06, 0.06)), ((0, -0.70, 2.07), (1.25, 0.06, 0.06)), ((0, -0.70, 1.60), (0.045, 0.045, 0.95)), ((0, -0.70, 1.70), (1.25, 0.04, 0.04))):
            bx("k_frame", c, s, paint, r, 0.006)
        for s in (-1, 1):                                       # short curtains, tied back
            f = lambda u, v, s=s: (s * (0.70 - (0.05 + 0.26 * (0.35 + 0.65 * np.abs(v - 0.42) ** 0.7)) * u), -0.555 + 0.020 * np.sin(u * 30 + 2 * v), 2.16 - 0.98 * v)    # noqa: E731
            K.sheet("k_curt", f, 40, 40, cloth, r, 0.004)
        K.sheet("k_val", lambda u, v: (-0.74 + 1.48 * u, -0.535 + 0.018 * np.sin(u * 70), 2.20 - 0.20 * v - 0.025 * np.abs(np.sin(u * 28)) * v), 120, 10, lace, r, 0.003)
        # the worktop with a deep white sink on the left of the picture (+x)
        bx("k_top", (-0.70, -0.27, T - 0.025), (1.60, 0.60, 0.05), wood, r, 0.008), bx("k_top", (1.20, -0.27, T - 0.025), (0.60, 0.60, 0.05), wood, r, 0.008), bx("k_top", (0.50, -0.545, T - 0.025), (0.80, 0.05, 0.05), wood, r, 0.004)
        for c, s in (((0.115, -0.27, T - 0.115), (0.035, 0.50, 0.25)), ((0.885, -0.27, T - 0.115), (0.035, 0.50, 0.25)), ((0.50, -0.505, T - 0.115), (0.80, 0.035, 0.25)), ((0.50, 0.010, T - 0.115), (0.80, 0.045, 0.25)), ((0.50, -0.25, T - 0.235), (0.80, 0.50, 0.03))):
            bx("k_sinkp", c, s, sink, r, 0.012)
        bx("k_front", (0, 0.0, 0.42), (3.0, 0.04, 0.80), paint, r, 0.0)
        wm = D.mat("k_suds", (0.60, 0.66, 0.66), 0.12, (0.52, 0.58, 0.58), 6)
        self.water = K.sheet("k_water", lambda u, v: (0.14 + 0.72 * u, -0.49 + 0.48 * v, T - 0.075 + 0.002 * np.sin(u * 40 + 3 * np.sin(v * 20))), 60, 40, wm, r)
        bub = D.mat("k_bub", (0.84, 0.86, 0.86), 0.25)
        bub.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.9
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
        bo = bpy.context.object
        bo.data.materials.append(bub)
        bo.data.polygons.foreach_set("use_smooth", [True] * len(bo.data.polygons))
        sp = []
        for _ in range(900):
            a, q = rng.uniform(0, 2 * PI), rng.random() ** 0.5
            c = rng.choice(((0.34, -0.36, 0.11), (0.70, -0.30, 0.10), (0.52, -0.42, 0.13), (0.22, -0.18, 0.08), (0.78, -0.12, 0.07)))
            sp.append((c[0] + c[2] * q * C(a), c[1] + c[2] * q * S(a) * 0.8, T - 0.074 + 0.026 * (1 - q * q) * rng.random(), rng.uniform(0.004, 0.013) * (1.2 - 0.5 * q), 0, 0))
        o = D.merged("k_foam", bo.data, sp)
        o.parent = r
        bpy.data.objects.remove(bo)
        D.tube("k_tap", [V3(q) for q in ((0.50, -0.53, T), (0.50, -0.53, T + 0.18), (0.50, -0.50, T + 0.245), (0.50, -0.42, T + 0.250), (0.50, -0.375, T + 0.200))], 0.0125, brass, r)
        A.ball("k_tapb", (0.50, -0.53, T + 0.01), (0.024, 0.024, 0.016), brass, r, 24)
        for s in (-1, 1):
            D.tube("k_tapk", [V3((0.50 + s * 0.020, -0.53, T + 0.06)), V3((0.50 + s * 0.055, -0.53, T + 0.075)), V3((0.50 + s * 0.085, -0.525, T + 0.080))], 0.006, brass, r)
        st = D.mat("k_stream", (0.62, 0.70, 0.72), 0.05)
        b = st.node_tree.nodes["Principled BSDF"].inputs
        b["Transmission Weight"].default_value, b["IOR"].default_value = 0.6, 1.33
        self.stream = Sleeve("k_streamo", st, ((0, 0.0055), (0.4, 0.0042), (1, 0.0060)), 40, 14, 0.0)
        self.stream.o.modifiers.clear()
        # saucer, phone, a plant, a photograph of two people from behind
        self.sauc = (-0.305, -0.225)
        R_ = ((0.030, 0.004), (0.032, 0.0), (0.034, 0.004), (0.052, 0.010), (0.072, 0.019), (0.073, 0.022), (0.070, 0.0215), (0.050, 0.014), (0.032, 0.009), (0.001, 0.008))
        D.loft("k_saucer", [[(self.sauc[0] + C(a) * q, self.sauc[1] + S(a) * q, T + z) for a in [2 * PI * i / 60 for i in range(60)]] for q, z in R_], sink, r, cap=False)
        D.loft("k_sline", [[(self.sauc[0] + C(a) * q, self.sauc[1] + S(a) * q, T + z) for a in [2 * PI * i / 60 for i in range(60)]] for q, z in ((0.0665, 0.0208), (0.0685, 0.0215))], D.mat("k_blue", (0.05, 0.10, 0.28), 0.2), r, cap=False)
        pot = D.mat("k_pot", (0.36, 0.145, 0.075), 0.9, (0.27, 0.10, 0.05), 20, 0.2)
        D.loft("k_potb", [[(-0.46 + C(a) * q, -0.605 + S(a) * q, 1.103 + z) for a in [2 * PI * i / 40 for i in range(40)]] for q, z in ((0.040, 0), (0.052, 0.080), (0.060, 0.082), (0.060, 0.105), (0.052, 0.105), (0.050, 0.092), (0.001, 0.092))], pot, r)
        leaf = D.mat("k_leaf", (0.075, 0.150, 0.045), 0.5, (0.040, 0.090, 0.030), 30)
        for k in range(26):
            a, L = rng.uniform(0, 6.28), rng.uniform(0.08, 0.19)
            tip = V3((-0.46 + C(a) * L * 0.55, -0.590 + abs(S(a)) * L * 0.45 - 0.02, 1.195 + L * rng.uniform(0.4, 0.95)))
            D.tube("k_stem", [V3((-0.46, -0.605, 1.19)), V3((-0.46 + C(a) * L * 0.22, -0.60, 1.195 + L * 0.45)), tip], 0.0014, leaf, r)
            o = A.ball("k_lf", (0, 0, 0), (0.024, 0.020, 0.0022), leaf, r, 14)
            o.matrix_local = tr(tip) @ rot(rng.uniform(-0.6, 0.6), 4, "X") @ rot(rng.uniform(-0.6, 0.6), 4, "Y")
        self.phone = self._phone(m)
        # his hands, in rolled sleeves
        self.old = [E.myhand(f"k_old{k}", m, m["oldh"], m["oldn"], m["gown"], s, 0.135, 0.60, knob=0.42, size=1.10) for k, s in enumerate((-1, 1))]
        self.obs = [o for o in bpy.data.objects if o not in n0]

    def _phone(self, m):
        p = self.ph = H.empty("phone", self.root)
        body, blk = D.mat("p_body", (0.030, 0.032, 0.040), 0.25), D.mat("p_glass", (0.004, 0.004, 0.006), 0.05)
        bx("p_b", (0, 0, 0.0040), (0.0735, 0.150, 0.0080), body, p, 0.0038), bx("p_g", (0, 0, 0.0082), (0.0705, 0.147, 0.0006), blk, p, 0.0)
        self.scr, self.sk = V.emit("p_scr", (0.075, 0.115, 0.180), 1.0)
        bx("p_s", (0, 0, 0.0086), (0.0675, 0.143, 0.0002), self.scr, p, 0.0)
        self.txt, self.tk = V.emit("p_txt", (0.92, 0.95, 1.0), 1.5)
        self.grn, self.gk = V.emit("p_grn", (0.10, 0.70, 0.25), 1.2)
        self.red, self.rk = V.emit("p_red", (0.90, 0.09, 0.07), 1.2)
        self.dim_, self.dk = V.emit("p_dim", (0.42, 0.50, 0.62), 1.0)
        z = 0.0090
        self.name = K.text("p_name", "GRANDPA", 0.0140, self.txt, (0, 0.034, z), (0, 0, 0), p, 0.0001)
        self.ring_ = [K.text("p_call", "calling...", 0.0086, self.dim_, (0, 0.021, z), (0, 0, 0), p, 0.0001)]
        for x, mt in ((-0.0185, self.red), (0.0185, self.grn)):
            o = K.disc("p_dot", 0.0098, mt, p, z - 0.0002, z, 40)
            o.location = (x, -0.046, 0)
            self.ring_.append(o)
        self.talk = [K.disc("p_dot", 0.0098, self.red, p, z - 0.0002, z, 40)]
        self.talk[0].location = (0, -0.046, 0)
        self.time = [K.text("p_t", f"0:0{k}", 0.0098, self.dim_, (0, 0.021, z), (0, 0, 0), p, 0.0001) for k in range(6)]
        c = K.disc("p_pic", 0.0145, self.dim_, p, z - 0.0002, z, 48)
        c.location = (0, 0.056, 0)
        A.ball("p_pich", (0, 0.0585, z), (0.0050, 0.0055, 0.0003), self.scr, p, 20), A.ball("p_picb", (0, 0.0475, z), (0.0092, 0.0050, 0.0003), self.scr, p, 20)
        return p

    def call(self, state, sec=0.0, buzz=0.0, t=0.0, at=(-0.435, -0.225), turn=0.12):
        """state: 0 dark, 1 ringing, 2 talking."""
        show(self.ring_, state == 1), show(self.talk, state == 2), show([self.name], state > 0)
        for k, o in enumerate(self.time):
            show([o], state == 2 and k == min(5, int(sec)))
        for o in self.ph.children:
            if o.name.startswith(("p_pic", "p_s")):
                show([o], state > 0)
        j = buzz * 0.0011
        self.ph.matrix_local = tr((at[0] + j * S(t * 171), at[1] + j * C(t * 143), self.TOP)) @ rot(turn + buzz * 0.012 * S(t * 157), 4, "Z") @ rot(PI, 4, "Z")

    def at(self, x, y, z):
        return V3((KX + x, KY + y, KZ + z))


# ================================================================ the room on the top floor
class Ward:
    """The room behind the bright window. Its own axes run as in the world: the window at y = 0 looks to -Y, down to the road; the bed stands along x, his head at +x."""

    def __init__(self, sc, m, rng, win):
        n0 = set(bpy.data.objects)
        self.o0 = V3((win.x, HY - 0.4, win.z - 1.55))
        r = self.root = H.empty("ward", None, self.o0)
        wall = D.mat("w_wall", (0.42, 0.47, 0.42), 0.9, (0.36, 0.41, 0.37), 3, 0.05)
        low = D.mat("w_low", (0.215, 0.290, 0.260), 0.6, (0.180, 0.250, 0.225), 4, 0.05)
        paint = D.mat("w_paint", (0.62, 0.61, 0.56), 0.4, (0.54, 0.53, 0.48), 12, 0.05)
        steel = BI._metal(D.mat("w_steel", (0.52, 0.53, 0.55), 0.28, (0.40, 0.41, 0.43), 40), 0.9)
        sheet = D.mat("w_sheet", (0.68, 0.70, 0.70), 0.95, (0.58, 0.60, 0.61), 18, 0.3)
        blank = D.mat("w_blank", (0.195, 0.330, 0.400), 0.98, (0.160, 0.280, 0.345), 220, 0.35)
        floor = D.mat("w_floor", (0.20, 0.19, 0.17), 0.4, (0.16, 0.15, 0.135), 5)
        cur = D.mat("w_cur", (0.52, 0.46, 0.33), 0.95, (0.43, 0.37, 0.26), 30, 0.3)
        for c, s in (((-1.90, 0.0, 1.4), (2.20, 0.16, 2.8)), ((1.90, 0.0, 1.4), (2.20, 0.16, 2.8)), ((0, 0, 0.42), (1.60, 0.16, 0.84)), ((0, 0, 2.60), (1.60, 0.16, 0.40))):
            bx("w_w", c, s, wall, r, 0.0)
        bx("w_side", (2.42, 2.2, 1.4), (0.1, 4.6, 2.8), wall, r, 0.0), bx("w_side", (-2.75, 2.2, 1.4), (0.1, 4.6, 2.8), wall, r, 0.0), bx("w_back", (0, 4.5, 1.4), (5.6, 0.1, 2.8), wall, r, 0.0)
        bx("w_floor", (0, 2.2, -0.05), (5.6, 4.8, 0.1), floor, r, 0.0), bx("w_ceil", (0, 2.2, 2.85), (5.6, 4.8, 0.1), wall, r, 0.0)
        bx("w_dado", (2.36, 2.2, 0.55), (0.03, 4.6, 1.1), low, r, 0.0), bx("w_rail", (2.35, 2.2, 1.12), (0.05, 4.6, 0.06), paint, r, 0.006)
        bx("w_sill", (0, 0.10, 0.85), (1.72, 0.30, 0.04), paint, r, 0.008)
        for c, s in (((-0.77, 0, 1.62), (0.06, 0.07, 1.56)), ((0.77, 0, 1.62), (0.06, 0.07, 1.56)), ((0, 0, 0.88), (1.6, 0.07, 0.06)), ((0, 0, 2.38), (1.6, 0.07, 0.06)), ((0, 0, 1.62), (0.05, 0.05, 1.5)), ((0, 0, 1.98), (1.6, 0.045, 0.045))):
            bx("w_fr", c, s, paint, r, 0.006)
        for s, w in ((-1, 0.34), (1, 0.30)):
            K.sheet("w_curt", lambda u, v, s=s, w=w: (s * (0.98 - w * u), 0.135 + 0.030 * np.sin(u * 26 + 0.8 * np.sin(v * 5)), 2.52 - 1.86 * v), 60, 30, cur, r, 0.004)
        # the bed
        self.top = Tz = 0.66
        Y = self.by = 1.42
        bx("w_mat", (0.70, Y, Tz - 0.09), (2.00, 0.92, 0.17), sheet, r, 0.04), bx("w_under", (0.70, Y, Tz - 0.21), (2.02, 0.90, 0.05), steel, r, 0.01)
        for x in (-0.33, 1.76):
            for y in (Y - 0.44, Y + 0.44):
                D.tube("w_leg", [V3((x, y, 0.03)), V3((x, y, 0.5)), V3((x, y, 1.10 if x > 1 else 0.98))], 0.017, steel, r)
            z = 1.10 if x > 1 else 0.98
            D.tube("w_bar", [V3((x, Y - 0.44, z)), V3((x, Y, z + 0.03)), V3((x, Y + 0.44, z))], 0.017, steel, r)
            for q in (-0.26, 0, 0.26):
                D.tube("w_bar", [V3((x, Y + q, 0.55)), V3((x, Y + q, 0.8)), V3((x, Y + q, z + 0.015))], 0.008, steel, r)

        def pillow(name, at, a, sx, sy, sz):    # noqa: E306
            M = tr(at) @ rot(a, 4, "Y")
            rows = []
            for j in range(26):
                v = -1 + 2 * j / 25
                w = (1 - abs(v) ** 3.2) ** (1 / 3.2) if abs(v) < 1 else 0.0
                rows.append([tuple(M @ V3((C(t) * sx * max(w, 0.02) * (1 + 0.05 * S(4 * t)), v * sy, S(t) * sz * max(w, 0.02) ** 1.5 * (1 + 0.10 * noise.noise((C(t) * 2, S(t) * 2, v * 3)))))) for t in [2 * PI * i / 40 for i in range(40)]])
            return D.loft(name, rows, sheet, r)
        pillow("w_pil", (1.385, Y, Tz + 0.235), -0.98, 0.25, 0.37, 0.085), pillow("w_pil", (1.545, Y, Tz + 0.500), -1.08, 0.23, 0.35, 0.080)

        def blanket(u, v):    # noqa: E306
            x, y = 1.02 - 1.36 * u, Y - 0.56 + 1.12 * v
            q = np.abs(v - 0.5) * 2
            legs = 0.090 * np.exp(-((v - 0.36) / 0.10) ** 2) + 0.085 * np.exp(-((v - 0.63) / 0.10) ** 2)
            z = Tz + 0.012 + (0.10 * np.exp(-(u / 0.22) ** 2) * np.exp(-((v - 0.5) / 0.26) ** 2) + legs * (0.55 + 0.45 * np.cos(u * 1.4)) * (1 - 0.3 * sm((u - 0.8) / 0.2))) + 0.008 * np.sin(u * 23 + 5 * v) * np.sin(v * 17 + 3 * u)
            z = z + 0.13 * np.exp(-(u / 0.13) ** 2) * np.exp(-((v - 0.5) / 0.14) ** 2)     # pulled up over his lap
            z = z - 0.30 * sm((q - 0.80) / 0.20)
            return x, y, z
        K.sheet("w_blanket", blanket, 110, 90, blank, r, 0.010)
        K.sheet("w_fold", lambda u, v: (1.10 - 0.16 * u, Y - 0.555 + 1.11 * v, blanket(np.full_like(u, 0.04), v)[2] + 0.018 + 0.006 * np.sin(v * 40)), 12, 90, sheet, r, 0.012)
        # a cabinet with a lamp and a glass, a drip, a small screen with his heart on it
        bx("w_cab", (2.10, Y + 0.86, 0.36), (0.46, 0.44, 0.72), paint, r, 0.012), bx("w_cabt", (2.10, Y + 0.86, 0.735), (0.50, 0.48, 0.03), steel, r, 0.006)
        self.shade, self.lk = V.emit("w_shade", (1.0, 0.70, 0.36), 2.0)
        D.loft("w_lampb", [[(2.16 + C(a) * q, Y + 0.95 + S(a) * q, 0.75 + z) for a in [2 * PI * i / 30 for i in range(30)]] for q, z in ((0.06, 0), (0.06, 0.02), (0.014, 0.03), (0.012, 0.22))], steel, r)
        D.loft("w_lamps", [[(2.16 + C(a) * q, Y + 0.95 + S(a) * q, 0.93 + z) for a in [2 * PI * i / 40 for i in range(40)]] for q, z in ((0.125, 0), (0.075, 0.17))], self.shade, r, cap=False)
        D.tube("w_drip", [V3((1.92, Y - 0.72, 0.03)), V3((1.92, Y - 0.72, 1.0)), V3((1.92, Y - 0.72, 1.95))], 0.011, steel, r)
        D.tube("w_drip", [V3((1.80, Y - 0.72, 1.92)), V3((1.92, Y - 0.72, 1.97)), V3((2.04, Y - 0.72, 1.92))], 0.007, steel, r)
        bag = D.mat("w_bag", (0.60, 0.68, 0.70), 0.15)
        bx("w_bagb", (1.80, Y - 0.72, 1.76), (0.12, 0.035, 0.24), bag, r, 0.02)
        D.tube("w_line", [V3((1.80, Y - 0.72, 1.64)), V3((1.74, Y - 0.62, 1.25)), V3((1.52, Y - 0.40, 0.95)), V3((1.20, Y - 0.34, 0.86))], 0.0028, bag, r)
        self._grandpa(m, sheet)
        self.obs = [o for o in bpy.data.objects if o not in n0]
        for k, s in enumerate((-1, 1)):
            self.obs += [q.o for q in self.sl]

    def _grandpa(self, m, sheet):
        """He sits against his pillows. In the room's own axes; the face is a Face."""
        r, Y, Tz = self.root, self.by, self.top
        a0, a1 = V3((1.02, Y, Tz + 0.15)), V3((1.270, Y, Tz + 0.53))
        ax = (a1 - a0).normalized()
        up = V3((-ax.z, 0, ax.x))                                # out of his chest
        rows = []
        for u, w, d, dy in ((0.0, 0.165, 0.110, 0), (0.25, 0.168, 0.118, 0.012), (0.55, 0.172, 0.108, 0.006), (0.80, 0.180, 0.092, 0), (0.95, 0.160, 0.076, -0.004), (1.03, 0.115, 0.066, -0.006), (1.09, 0.074, 0.062, -0.004), (1.10, 0.066, 0.056, -0.004)):
            c = a0.lerp(a1, u) + up * dy
            rows.append([c + V3((0, 1, 0)) * C(t) * w * (1 + 0.012 * S(9 * t + u * 7)) + up * S(t) * d * (1 + 0.03 * S(7 * t + u * 11)) for t in [2 * PI * i / 64 for i in range(64)]])
        D.loft("gp_body", rows, m["gown"], r)
        for s in (-1, 1):                                       # a pyjama collar
            K.sheet("gp_col", lambda u, v, s=s: tuple(np.array([list(a0.lerp(a1, 1.075 - 0.17 * p * (0.4 + 0.6 * q)) + V3((0, s * (0.018 + 0.070 * q + 0.016 * p), 0)) + up * (0.082 - 0.042 * q ** 1.5 + 0.004 - 0.006 * p)) for p, q in zip(u, v)]).T), 14, 14, m["gown"], r, 0.004)
        for k in range(3):
            c = a0.lerp(a1, 0.82 - 0.24 * k) + up * (0.106 + 0.006 * k)
            A.ball("gp_btn", c, (0.0085, 0.0085, 0.0085), m["white"], r, 16)
        self.neck = a0.lerp(a1, 1.05)
        n = a1 + ax * 0.115
        self.head = Face("gramps", m, m["gramp"], (0.13, 0.21, 0.27), (0.62, 0.60, 0.54), 1.22)
        self.hc = a1 + V3((-0.012, 0, 0.212))
        g, me = self.head.g, self.head.me
        wh = m["white"]
        strands("gp_hair", me, lambda x, y, z: sm((z + 0.95 * y - 0.036 + 0.25 * np.abs(x)) / 0.012) * sm((z + 0.058) / 0.02) * (np.hypot((np.abs(x) - 0.083) / 0.018, np.hypot(y - 0.016, z + 0.004) / 0.040) > 1.0), 26000, lambda x, y, z: 0.030 + 0 * x, lambda x, y, z: (x * 3 + 0.25, 0.85 + 0 * x, 0.05 - 8 * y), 0.00070, wh, g, 3, 6, 0.1, 0.007)
        strands("gp_brow", me, lambda x, y, z: np.exp(-((z - 0.0335 - 0.06 * np.abs(x)) / 0.0050) ** 2) * (np.abs(x) > 0.010) * (np.abs(x) < 0.054) * (y < -0.050), 1700, lambda x, y, z: 0.014 + 0 * x, lambda x, y, z: (np.sign(x), -0.55 + 0 * x, 0.15 + 0 * x), 0.0007, wh, g, 4, 5, 0.15)
        strands("gp_tash", me, lambda x, y, z: np.exp(-((z + 0.0462 + 0.10 * np.abs(x)) / 0.0042) ** 2) * (np.abs(x) < 0.031) * (y < -0.070), 4200, lambda x, y, z: 0.0125 + 0 * x, lambda x, y, z: (np.sign(x) * 1.2, -0.25 + 0 * x, -0.62 + 0 * x), 0.0008, wh, g, 5, 6, 0.10, 0.005)
        strands("gp_stub", me, lambda x, y, z: sm((-0.052 - z) / 0.02) * sm((z + 0.125) / 0.02) * (y < 0.01), 2600, lambda x, y, z: 0.0030 + 0 * x, lambda x, y, z: (x * 6, -0.6 + 0 * x, -0.8 + 0 * x), 0.00035, wh, g, 6, 3, 0, 0.0004)
        for up_ in (1, -1):                                     # his own teeth, nearly all of them
            for i in range(8):
                X = (i - 3.5) / 3.5 * 0.0195
                bx("gp_tooth", (X, -0.0800 + 9.0 * X * X, -0.0705 + up_ * 0.0052 + (0.020 if up_ < 0 else 0)), (0.0052, 0.0046, 0.0100), m["ivory"], g if up_ > 0 else self.head.jaw, 0.0012, (0, 0, math.atan(18 * X)))
        self.sh = [a0.lerp(a1, 0.86) + V3((0, s * 0.158, 0)) for s in (-1, 1)]       # -1: by the window (his left), +1: toward the door
        for q in self.sh:                                       # round shoulders, or one sees where the sleeve is cut off
            A.ball("gp_shoulder", q, (0.062, 0.062, 0.062), m["gown"], r, 32)
        prof = ((0, 0.058), (0.12, 0.058), (0.5, 0.048), (0.9, 0.040), (1.0, 0.040))
        self.sl = [Sleeve(f"gp_sleeve{k}", m["gown"], prof) for k in range(2)]
        self.hands = [B.Hand(f"gp_hand{k}", m["oldh"], m["oldn"], s=s, size=1.08, arm=0.16, knob=0.42) for k, s in enumerate((-1, 1))]

    def pose(self, look=(-1, 1, 0), roll=0.0, tip=0.0, jaw=0.0, smile=0.0, lids=0.25, eyes=(0, 0), hands=None, curls=("rest", "rest"), thumbs=(0.2, 0.2), breath=0.0):
        """look: which way the face points (room axes). hands: two (wrist, fingers, palm) in room axes; [0] by the window, [1] by the door."""
        W0 = tr(self.o0)
        d = V3(look).normalized()
        yaw = math.atan2(d.x, -d.y)
        self.head.root.matrix_world = W0 @ tr(self.hc + V3((0, 0, 0.004 * breath))) @ rot(yaw, 4, "Z") @ rot(tip - math.asin(max(-1, min(1, d.z))) , 4, "X") @ rot(roll, 4, "Y")
        self.head.face(jaw, smile, lids, eyes)
        Y, Tz = self.by, self.top
        hands = hands or [(V3((0.86, Y - 0.20, Tz + 0.165)), (-0.75, 0.30, -0.10), (0, 0, -1)), (V3((0.90, Y + 0.24, Tz + 0.150)), (-0.80, -0.35, -0.08), (0, 0, -1))]
        for k, (w, F, n) in enumerate(hands):
            c = curls[k]
            self.hands[k].set(CURL[c] if isinstance(c, str) else c, thumbs[k])
            self.hands[k].place(B.grip(self.o0 + V3(w), V3(F), V3(n)))
            F_ = V3(F).normalized()
            wb = V3(w) - F_ * 0.050                            # the sleeve runs along the forearm, or its end would show
            self.sl[k].set(self.o0 + self.sh[k], self.o0 + V3(w) - F_ * 0.255, self.o0 + wb)

    def at(self, x, y, z):
        return self.o0 + V3((x, y, z))

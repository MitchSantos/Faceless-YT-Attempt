"""EP44, the eggshells: a farmhouse kitchen at the edge of the Westerwald, a cradle, a mother, two brothers."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import bpy  # noqa: E402
import bmesh  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import barbe as A  # noqa: E402
import belle as P  # noqa: E402
import bengal as B  # noqa: E402
import birch as BI  # noqa: E402
import breizh as BZ  # noqa: E402
import car as K  # noqa: E402
import detail as D  # noqa: E402
import eire as E  # noqa: E402
import gloam as Z  # noqa: E402
import hag as H  # noqa: E402
import ridge as RG  # noqa: E402
import ruban as RU  # noqa: E402
import umi as U  # noqa: E402
import village as V  # noqa: E402
from qilou import Fire  # noqa: E402

S, C, PI = math.sin, math.cos, math.pi
tr, rot = Matrix.Translation, Matrix.Rotation
SKULL = RU.SKULL
FAR = RU.FAR
bx, lathe, fam, show = A.bx, A.lathe, A.fam, A.show
FW, HT = 2.2, 2.36                                              # the back wall, the ceiling
WIN, DOOR = (-0.98, -0.18, 0.98, 1.66), (0.70, 1.46, 0.0, 1.90)
POST, MARK = (0.40, 0.66), 1.150                                # the wide beam beside the door; how tall I am. Every year.
FIRE = Vector((-1.70, 0.62, 0.42))
POTS = (Vector((-1.40, 0.40, 0.418)), Vector((-1.385, 0.52, 0.418)))
CR = (-0.45, 0.62)                                              # the cradle: its foot towards me, its hood towards the window
TAB = (1.12, -0.42)


class Baby(RU.Head):
    """The baby (old=False) and what is in his cradle when he laughs (old=True). Coordinates as in ruban.Head."""

    def __init__(self, name, m, par, old=False):
        self.aged, self.m_ = old, m
        self.big = 1.0 if old else 1.22                         # a baby's iris nearly fills the eye
        super().__init__(name, "babyold" if old else "baby", m, m["bskino" if old else "bskin"], par, m["biris"], m["fuzz"], 9 if old else 5)

    def _brows(self, r, m, grey):
        L = []
        for s in (-1, 1):
            for _ in range(300 if self.aged else 70):
                u = r.random()
                x, z = 0.0130 + 0.0300 * u, 0.0262 + 0.0055 * S(min(1, u * 1.25) * 1.75) + r.normal() * (0.0019 if self.aged else 0.0013)
                q = []
                ln = (0.0125 if self.aged else 0.0045) * r.uniform(0.7, 1.2)
                for k in range(5):
                    w = k / 4
                    a, _, _, _ = self.tree.ray_cast(Vector((s * (x + ln * w * 0.9), -0.3, z + ln * (0.35 * w - 0.5 * w * w * u))), Vector((0, 1, 0)))
                    if a is None:
                        break
                    q.append((a.x, a.y - 0.0004 - (0.0042 if self.aged else 0.0005) * S(PI * w), a.z))
                if len(q) == 5:
                    L.append(q)
        RU.strands(self.name + "_brow", L, 0.00026 if self.aged else 0.00012, self.m_["fuzzo"] if self.aged else m, self.head, 0.8)
        for e in self.eyes:                                     # called after the eyes are made
            e.scale = (self.big, 1.0, self.big)

    def _hair(self, r, m, grey):
        """Down: short, fine, swept forward and to one side from a whirl at the back; thin over the forehead."""
        c0 = np.array((0.16, 0.62, 0.77))
        c0 /= np.linalg.norm(c0)
        L, W_ = [], []
        for _ in range(15000):
            d = r.normal(size=3)
            d /= np.linalg.norm(d)
            az, el = math.atan2(d[0], -d[1]), math.asin(d[2])
            low = float(np.interp(abs(az), (0, 0.6, 1.1, 1.45, 1.8, 2.4, 3.15), (0.80, 0.70, 0.42, 0.12, -0.16, -0.40, -0.46)))
            if el < low + r.normal() * 0.05 or r.random() > 0.35 + 0.65 * min(1, (el - low) / 0.35):
                continue
            away = d - c0 * float(d @ c0)
            n_ = np.linalg.norm(away)
            if n_ < 0.05:
                continue
            away /= n_
            t = away + 0.55 * np.cross(d, away) + r.normal(size=3) * 0.16
            ln = r.uniform(0.016, 0.036) * (0.75 if el < 0.3 else 1.0)
            q = []
            for k in range(7):
                u = k / 6
                e = d + t * (ln * u / 0.09)
                e /= np.linalg.norm(e)
                q.append((e, 0.0006 + 0.0030 * S(PI * 0.62 * u) + 0.0010 * u))
            L.append(q), W_.append(r.uniform(0.00016, 0.00034))
        P = [[tuple(self.on(e, lf)) for e, lf in q] for q in L]
        self.hair = [RU.strands(self.name + "_hair", P, W_, m, self.head)]

    def teeth(self, m):
        """The boy has none. The other one has all of his."""
        if not self.aged:
            return None
        o = super().teeth(m)
        o.location = (0, 0.0020, 0.0190)
        o.scale = (0.74, 1, 1)
        return o


    def set(self, yaw=0.0, nod=0.0, tilt=0.0, gaze=(0, 0), lids=1.0, jaw=0.0, smile=0.0, wink=0.0):
        """As ruban.Head.set; wink: how far his left eye is shut."""
        self.rot = (rot(yaw, 3, "Z") @ rot(nod, 3, "X") @ rot(tilt, 3, "Y")).to_quaternion()
        self.head.matrix_local = self.matrix(1.0)
        v = self.v0 + self.sm * smile
        a = (0.20 * jaw - 0.016) * self.j
        y, z = v[:, 1] + 0.004, v[:, 2] + 0.020
        v[:, 1], v[:, 2] = y * np.cos(a) - z * np.sin(a) - 0.004, y * np.sin(a) + z * np.cos(a) - 0.020
        if wink:                                                # that cheek goes up
            c = np.exp(-(((v[:, 0] - 0.040) / 0.020) ** 2 + ((v[:, 2] + 0.018) / 0.018) ** 2)) * (v[:, 1] < -0.02)
            v[:, 2] += 0.0050 * wink * c
            v[:, 1] -= 0.0030 * wink * c
        for s, e, l_ in zip((-1, 1), self.eyes, self.lash):
            sh = 1 - lids * (1 - wink * (s > 0)) + 0.010 * gaze[1]
            k = np.where((v[:, 0] * s > 0) & (self.l > 0.001))[0]
            a = math.radians(47) * sh * self.l[k]
            y, z = v[k, 1] - self.eye.y, v[k, 2] - self.eye.z
            v[k, 1], v[k, 2] = y * np.cos(a) - z * np.sin(a) + self.eye.y, y * np.sin(a) + z * np.cos(a) + self.eye.z
            e.rotation_euler, l_.rotation_euler.x = (math.radians(-gaze[1]), 0, math.radians(gaze[0])), math.radians(47) * sh
        v = self.move(v, self.wt)
        self.now = v
        self.me.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.me.update()


def bonnet(h, m, name, trim, lift=0.004, open_=(40, 70, 100), r0=0.104, waves=34, wide=0.017):
    """A cap tied under the chin, on a ruban.Head. open_: how far from the nose its edge lies at the top, at the sides, below (degrees)."""
    K_ = 120

    def at(al, be, up):
        d = Vector((C(al) * S(be), -C(be), S(al) * S(be)))
        p = Vector(h.on(d, 0.0)) - Vector(SKULL)
        return Vector(SKULL) + d * (min(p.length, r0) + up)

    def edge(al):
        q = S(al)
        return math.radians(open_[1] + (open_[0] - open_[1]) * max(0, q) ** 1.4 + (open_[2] - open_[1]) * max(0, -q) ** 1.6)
    R = np.array([[at(2 * PI * i / K_, edge(2 * PI * i / K_) + (PI - 0.02 - edge(2 * PI * i / K_)) * u, 0.0) for i in range(K_)] for u in np.linspace(0, 1, 26)])
    Q = R.copy()
    for _ in range(3):                                          # cloth does not follow every hollow
        Q = (Q + np.roll(Q, 1, 1) + np.roll(Q, -1, 1)) / 3
    n = Q - SKULL
    n /= np.linalg.norm(n, axis=2)[..., None]
    a = np.arange(K_) * 2 * PI / K_
    u = np.linspace(0, 1, 26)[:, None]
    puff = lift + 0.007 * np.maximum(np.sin(PI * np.clip(u * 1.1, 0, 1)) ** 0.6, 0.85 * (u > 0.45)) + 0.0014 * np.sin(a * 23 + 2 * np.sin(3 * a))[None] * np.clip(u * 3, 0, 1) * (1 - 0.3 * u)
    X = Q + n * puff[..., None]
    o = D.loft(name + "_cap", [[tuple(p) for p in q] for q in X], m, h.head, cap=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.0018
    rows = []                                                   # the frill round the face
    for v in np.linspace(0, 1, 9):
        rows.append([tuple(Vector(X[0][i]) + Vector((0, -1, 0)) * (wide * v) + Vector(n[0][i]) * (0.0012 + (0.006 * v + 0.0045 * v * S(waves * a[i])) * (wide / 0.017))) for i in range(K_)])
    f = D.loft(name + "_frill", rows, trim, h.head, cap=False)
    f.modifiers.new("t", "SOLIDIFY").thickness = 0.0010
    return [o, f]


class Little:
    """The one in the cradle, in a gown and a cap, with both faces. Origin where he sits, he looks towards -Y. k: his size."""
    K, HZ, A = 0.74, 0.318, 0.108

    def __init__(self, m):
        self.root, r = H.empty("e_little"), None
        r = self.root
        self.neck = H.empty("e_lneck", r, (0, 0, self.HZ))
        self.neck.scale = (self.K,) * 3
        self.h = {}
        for k in ("young", "old"):
            e = H.empty("e_l" + k, self.neck)
            h = self.h[k] = Baby("e_" + k[0], m, e, k == "old")
            bonnet(h, m["capw"], "e_" + k[0], m["capw"])
            h.obs = [o for o in fam(e) if o.type != "EMPTY"]
        tab = [(0.0, 0.118, 0.105, -0.010), (0.05, 0.124, 0.108, -0.008), (0.12, 0.108, 0.092, 0.0), (0.18, 0.096, 0.076, 0.002), (0.212, 0.080, 0.062, 0.003), (0.232, 0.052, 0.046, 0.002), (0.244, 0.040, 0.037, 0.0), (0.252, 0.043, 0.040, 0.0)]
        rows = []
        for j in range(44):
            z = 0.252 * j / 43
            w, d, yc = D.interp(tab, z)
            g = 0.0045 * (1 - 0.5 * z / 0.252)
            rows.append([(C(a) * (w + g * S(a * 19 + 1.7 * S(3 * a + z * 9))), yc + S(a) * (d + g * S(a * 19 + 1.7 * S(3 * a + z * 9))), z) for a in [2 * PI * i / 120 for i in range(120)]])
        self.gown = D.loft("e_gown", rows, m["gown"], r, cap=True)
        self.arms = [Z.Sleeve(f"e_lsl{k}", m["gown"], [(0, 0.030), (0.45, 0.029), (0.86, 0.027), (0.93, 0.019), (1, 0.023)], 40, 30, 0.10) for k in range(2)]
        self.hands = [B.Hand(f"e_lh{k}", m["bskin"], m["nail"], s=s, size=0.44, long=0.80, thin=1.34, knob=0.0) for k, s in enumerate((-1, 1))]
        self.hide()

    def hide(self):
        self.root.matrix_world = FAR
        for a in self.arms:
            a.o.hide_render = a.o.hide_viewport = True
        for h in self.hands:
            h.place()

    def pose(self, M, old=False, hands=(None, None), curl=(0.35, 0.3), arms=True, breath=0.0, **kw):
        """hands: matrices of the wrists in the world."""
        self.root.matrix_world = M @ Matrix.Diagonal((1 + breath, 1 + breath, 1, 1))
        for k, h in self.h.items():
            on = (k == "old") == bool(old)
            show(h.obs, on)
            if on:
                h.set(**kw)
        R = M.to_3x3().normalized()
        for i, s in enumerate((-1, 1)):
            a = self.arms[i]
            a.o.hide_render = a.o.hide_viewport = not arms
            if not arms:
                self.hands[i].place()
                continue
            sh = M @ Vector((s * 0.066, 0.002, 0.196))
            w = hands[i] if hands[i] is not None else B.grip(M @ Vector((s * 0.080, -0.110, 0.095)), R @ Vector((-s * 0.55, -0.75, -0.25)), R @ Vector((-s * 0.5, 0.2, -0.8)))
            q = w.translation
            v = q - sh
            if v.length > 2 * self.A * 0.97:
                q = sh + v.normalized() * 2 * self.A * 0.97
                w = w.copy()
                w.translation = q
            back = (w.to_3x3() @ Vector((0, 0, 1))).normalized()
            self.arms[i].set(sh, Z.elbow(sh, q, self.A, R @ Vector((s * 0.7, 0.35, -0.6))), q + back * 0.006, R @ Vector((0, -1, 0)))
            self.hands[i].set((curl[0],) * 4, curl[1]) if not isinstance(curl[0], tuple) else self.hands[i].set(*curl[i])
            self.hands[i].place(w)

    def parts(self):
        return [o for o in fam(self.root) if o.type in ("MESH", "CURVE")] + [a.o for a in self.arms] + [o for h in self.hands for o in fam(h.root) if o.type == "MESH"]


def around(name, L_, m, rows, n=150, a0=-PI, a1=PI, closed=True, thick=0.003):
    """Cloth over ruban.Lady's dress. rows: (z, how far off, extra width sideways)."""
    out = []
    for z, off, wide in rows:
        w, d, yc, fo = D.interp(RU.Lady.TAB, z)
        q = []
        for i in range(n if closed else n + 1):
            a = a0 + (a1 - a0) * i / n
            f = fo * (S(a * 17 + 2.2 * noise.noise((C(a), S(a), z * 1.3))) + 0.7 * noise.noise((C(a) * 3, S(a) * 3, z * 1.5)))
            q.append((C(a) * (w + f + off + wide * abs(C(a)) ** 2), yc + S(a) * (d + f + off), z))
        out.append(q)
    o = D.loft(name, out, m, L_.g.root, cap=False, closed=closed)
    o.modifiers.new("t", "SOLIDIFY").thickness = thick
    return o


def collar(L_, m, name, top=-0.158, frill=True):
    """A linen collar that stands up round the neck."""
    rows, n = [], 96
    zs = list(np.linspace(-0.246, top, 14))
    for j, z in enumerate(zs):
        u = j / 13
        row = []
        for i in range(n):
            a = 2 * PI * i / n
            zz = z - (0.012 * max(0, -S(a)) if u > 0.5 else 0.012 * u * 2 * max(0, -S(a)))
            o, d = Vector((0, 0.030, zz)), Vector((C(a), S(a), 0))
            p, _, _, _ = L_.h.tree.ray_cast(o + d * 0.35, -d)
            r = min((p - o).length if p is not None else 0.06, 0.092) + 0.0062 + (0.0030 * S(24 * a) * max(0, u - 0.80) / 0.20 + 0.006 * max(0, u - 0.80) / 0.20 if frill else 0)
            row.append((d.x * r, 0.030 + d.y * r, zz))
        rows.append(row)
    o = D.loft(name + "_coll", rows, m, L_.body, cap=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.0020
    return o


def unbun(h):
    """The coil at the back goes: it is under the cloth."""
    for o in list(h.hair):
        if o.name.startswith((h.name + "_coil", h.name + "_core")):
            h.hair.remove(o)
            bpy.data.objects.remove(o)


class Mother(RU.Lady):
    """A blue dress, white sleeves, a white apron; her hair pinned up."""

    def __init__(self, m):
        super().__init__("em", m, False, "blue")
        self.rib.none()
        self.dressed("blue")
        for o in self.g.long + self.g.short:
            for i in range(len(o.data.materials)):
                o.data.materials[i] = m["linen"]
        unbun(self.h)
        bonnet(self.h, m["ochre"], "em", m["ochre"], 0.0090, (45, 66, 92), 0.112, 0, 0.004)
        a = 1.02
        self.apron = around("em_apron", self, m["apron"], [(z, 0.012, 0.0) for z in np.linspace(0.16, 1.105, 40)], 90, -PI / 2 - a, -PI / 2 + a, False, 0.002)
        around("em_band", self, m["apron"], [(1.098, 0.0065, 0.0), (1.101, 0.0085, 0.0), (1.132, 0.0085, 0.0), (1.135, 0.0065, 0.0)], 100, thick=0.001)
        rs = []                                                 # a kerchief over the shoulders, its ends crossed in front
        for j in range(34):
            u = j / 33
            row = []
            for i in range(121):
                q = -1 + 2 * i / 120
                a_ = PI / 2 + q * (PI * 0.965)
                fr = 0.5 + 0.5 * C(a_ + PI / 2)                 # 1 in front, 0 at the back
                z = 1.346 - 0.034 * fr - (0.172 + 0.060 * (1 - fr) - 0.030 * fr) * u
                w, d, yc, _ = D.interp(RU.Lady.TAB, z)
                sd = abs(C(a_)) ** 2
                k = 0.010 + 0.012 * u + 0.004 * S(26 * u + 9 * q) * u
                row.append((C(a_) * (w + k + 0.050 * sd * min(1, u * 2.6)), yc + S(a_) * (d + k + 0.004), z))
            rs.append(row)
        collar(self, m["linen"], "em", -0.140)
        self.shawl = D.loft("em_shawl", rs, m["check"], self.g.root, cap=False, closed=False)
        self.shawl.modifiers.new("t", "SOLIDIFY").thickness = 0.003


class Neighbour(RU.Lady):
    """The old woman next door: black dress, a red kerchief on her head, a grey shawl."""

    def __init__(self, m):
        super().__init__("en", m, True, "black")
        self.rib.none()
        unbun(self.h)
        bonnet(self.h, m["kerch"], "en", m["kerch"], 0.010, (38, 60, 92), 0.108, 0, 0.006)
        lathe("en_knot", ((0.0, -0.011), (0.009, -0.008), (0.0125, 0.0), (0.009, 0.008), (0.0, 0.011)), m["kerch"], self.h.head, (0.0, -0.078, -0.128), 20)
        for s in (-1, 1):                                       # tied under the chin
            tail = [[(s * (0.004 + 0.024 * u + w_ * (0.004 + 0.016 * S(PI * min(1, u * 1.15)))), -0.080 - 0.006 * S(PI * u) + 0.003 * S(6 * u + 8 * w_), -0.130 - 0.075 * u + 0.008 * abs(w_)) for w_ in np.linspace(-1, 1, 9)] for u in np.linspace(0, 1, 16)]
            D.loft("en_tail", tail, m["kerch"], self.h.head, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.002
        rs = []
        for j in range(44):
            u = j / 43
            row = []
            for i in range(161):
                q = -1 + 2 * i / 160
                a_ = PI / 2 + q * (PI * 0.955)
                fr = 0.5 + 0.5 * C(a_ + PI / 2)
                z = 1.352 - 0.024 * fr - (0.352 + 0.12 * (1 - fr)) * u
                w, d, yc, _ = D.interp(RU.Lady.TAB, z)
                sd = abs(C(a_)) ** 2
                k = 0.012 + 0.022 * u + 0.010 * S(9 * q * PI + 1.6 * S(5 * u)) * u
                row.append((C(a_) * (w + k + 0.060 * sd * min(1, u * 3.0)), yc + S(a_) * (d + k + 0.004), z))
            rs.append(row)
        collar(self, m["black"], "en", -0.150, False)
        self.shawl = D.loft("en_shawl", rs, m["shawl"], self.g.root, cap=False, closed=False)
        self.shawl.modifiers.new("t", "SOLIDIFY").thickness = 0.006


def boycap(h, m, name):
    """A cloth cap with a short peak, pulled down to the ears."""
    rows = []
    for u in np.linspace(0, 1, 22):
        el = 0.30 + (PI / 2 - 0.32) * u
        row = []
        for i in range(90):
            a = 2 * PI * i / 90
            d = Vector((S(a) * C(el), -C(a) * C(el), S(el) - 0.10 * (1 - u) * (0.5 - 0.5 * C(a))))
            p = Vector(h.on(d, 0.0)) - Vector(SKULL)
            row.append(tuple(Vector(SKULL) + p.normalized() * (p.length + 0.0055 + 0.020 * S(PI * min(1, u * 1.25)) ** 0.7 + 0.0025 * S(5 * a + 7 * u) * u)))
        rows.append(row)
    o = D.loft(name + "_bcap", rows, m, h.head, cap=True)
    pk = []
    for v in np.linspace(0, 1, 8):
        pk.append([tuple(Vector(rows[0][i % 90]) + Vector((0.25 * S(2 * PI * i / 90) * 0.04 * v, -0.045 * v * C(2 * PI * i / 90) ** 0.8, -0.014 * v ** 1.3 + 0.004))) for i in range(-19, 20)])
    q = D.loft(name + "_peak", pk, m, h.head, cap=False, closed=False)
    q.modifiers.new("t", "SOLIDIFY").thickness = 0.005
    return [o, q]


class Kid(Baby):
    """The face of a boy of ten: the mother's bones, brown hair cut straight. face: 'lady' or 'babyold'."""

    def __init__(self, name, m, par):
        self.aged = False
        self.big = 1.16
        RU.Head.__init__(self, name, "baby", m, m["sky"], par, m["biris"], m["brown"], 11)

    def _hair(self, r, m, grey):
        L, W_ = [], []
        for _ in range(9000):
            a, el = r.uniform(-PI, PI), math.asin(r.uniform(-0.45, 1.0))
            low = float(np.interp(abs(a), (0, 0.7, 1.15, 1.45, 1.8, 2.4, 3.15), (0.56, 0.50, 0.22, -0.10, -0.24, -0.42, -0.45)))
            if el < low:
                continue
            q = []
            ln = r.uniform(0.035, 0.060)
            for k in range(8):
                u = k / 7
                e = max(el - ln * u / 0.09, low - 0.30)
                q.append(tuple(self.on((S(a + 0.12 * u * r.normal()) * C(e), -C(a) * C(e), S(e)), 0.0015 + 0.007 * S(PI * 0.7 * u))))
            L.append(q), W_.append(r.uniform(0.0004, 0.0007))
        self.hair = [RU.strands(self.name + "_hair", L, W_, m, self.head)]


class Son:
    """Her real boy: ten years old and tall for it. A patched jacket, a cap, boots. Origin on the ground, he looks towards -Y."""
    HZ = 1.300

    def __init__(self, m):
        r = self.root = H.empty("e_son")
        self.neck = H.empty("e_sneck", r, (0, -0.012, self.HZ))
        self.neck.scale = (0.94, 0.94, 1.02)
        self.h = Kid("e_s", m, self.neck)
        boycap(self.h, m["jack"], "e_s")
        cl = lambda nm, tab, mt, wr=0.004, par=r, n=60: D.loft(nm, [[(xc + C(a) * (w + wr * S(5 * a + z * 40)), yc + S(a) * (d + wr * S(5 * a + z * 40)), z) for a in [2 * PI * i / n for i in range(n)]] for z, w, d, xc, yc in tab], mt, par)    # noqa: E731
        fine = lambda tab, n=40: [(z, *[float(np.interp(z, [q[0] for q in tab], [q[k] for q in tab])) for k in (1, 2, 3, 4)]) for z in np.linspace(tab[0][0], tab[-1][0], n)]    # noqa: E731
        cl("e_sjack", fine([(0.60, 0.150, 0.105, 0, 0), (0.72, 0.146, 0.100, 0, 0), (0.86, 0.142, 0.096, 0, 0), (1.00, 0.152, 0.098, 0, 0), (1.08, 0.146, 0.088, 0, 0), (1.13, 0.095, 0.072, 0, 0.004), (1.165, 0.058, 0.058, 0, 0.006)]), m["jack"])
        cl("e_sscarf", fine([(1.120, 0.060, 0.058, 0, 0), (1.140, 0.078, 0.074, 0, 0), (1.175, 0.076, 0.072, 0, 0), (1.190, 0.056, 0.056, 0, 0)], 14), m["kerch"], 0.003)
        for s in (-1, 1):
            cl("e_sleg", fine([(0.09, 0.046, 0.050, s * 0.074, 0), (0.12, 0.052, 0.056, s * 0.074, 0), (0.38, 0.058, 0.062, s * 0.072, 0), (0.66, 0.076, 0.084, s * 0.068, 0)]), m["trous"], 0.003)
            D.loft("e_sboot", [[(s * 0.080 + C(a) * w, yc + S(a) * d, z) for a in [2 * PI * i / 40 for i in range(40)]] for z, w, d, yc in ((0.0, 0.040, 0.105, -0.045), (0.018, 0.044, 0.110, -0.045), (0.045, 0.042, 0.100, -0.040), (0.075, 0.044, 0.062, -0.006), (0.17, 0.052, 0.054, 0.0), (0.175, 0.048, 0.050, 0.0))], m["boot"], r)
            sh, el, wr = Vector((s * 0.128, 0.004, 1.075)), Vector((s * 0.188, 0.012, 0.860)), Vector((s * 0.178, -0.030, 0.660))
            D.tube("e_sarm", D.bez([sh, sh.lerp(el, 0.6), el, el.lerp(wr, 0.4), wr], 18), 0.043, m["jack"], r)
            h = B.Hand(f"e_shand{s}", m["sky"], m["nail"], s=s, size=0.80, thin=1.0, knob=0.02)
            h.set((0.35, 0.40, 0.45, 0.5), 0.3)
            h.root.parent = r
            h.root.matrix_local = B.grip(wr + Vector((0, 0, 0.008)), Vector((0.0, -0.12, -1)), Vector((-s, 0.1, 0)))
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None, **kw):
        show(self.obs, M is not None)
        self.root.matrix_world = M if M is not None else FAR
        if M is not None:
            self.h.set(**kw)


class Me:
    """What the dark window shows: my cap, my collar, my face. Origin between the ears, it looks towards -Y."""

    def __init__(self, m):
        r = self.root = H.empty("e_me")
        self.k = H.empty("e_mek", r)
        self.k.scale = (0.86,) * 3
        self.h = Baby("e_m", m, self.k, True)
        boycap(self.h, m["jack"], "e_m")
        tab = [(-0.34, 0.165, 0.110, 0.02), (-0.19, 0.150, 0.092, 0.022), (-0.135, 0.100, 0.072, 0.024), (-0.108, 0.060, 0.056, 0.022), (-0.080, 0.056, 0.054, 0.018), (-0.078, 0.052, 0.050, 0.018)]
        rows = []
        for z in np.linspace(-0.34, -0.078, 40):
            w, d, yc = D.interp(tab, z)
            rows.append([(C(a) * (w + 0.003 * S(9 * a + 40 * z)), yc + S(a) * (d + 0.003 * S(9 * a + 40 * z)), z) for a in [2 * PI * i / 70 for i in range(70)]])
        D.loft("e_meshirt", rows, m["linen"], r)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None, **kw):
        show(self.obs, M is not None)
        self.root.matrix_world = M if M is not None else FAR
        if M is not None:
            self.h.set(**kw)


def myhand(name, m, s):
    """My own hand: a boy's, in a wide shirt sleeve with a tight cuff."""
    h = B.Hand(name, m["sky"], m["nail"], s=s, arm=0.14, size=0.80, thin=1.02, knob=0.03)
    rows = []
    for j in range(64):
        u = j / 63
        r = 0.0290 + 0.017 * min(1, u * 7) ** 0.7 + 0.010 * u
        f = 0.0030 * S(u * 27 + 1.4 * S(u * 9)) * min(1, u * 6)
        rows.append([(C(a) * (r + f * (0.6 + 0.4 * C(a * 2 + u * 7)) + 0.0016 * S(16 * a) * (1 - min(1, u * 4))), S(a) * (r + f + 0.0016 * S(16 * a) * (1 - min(1, u * 4))) * 0.92, -0.066 - 0.44 * u) for a in [2 * PI * i / 64 for i in range(64)]])
    D.loft(name + "_sleeve", rows, m["linen"], h.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
    D.loft(name + "_cuff", [[(C(a) * r, S(a) * r * 0.90, z) for a in [2 * PI * i / 40 for i in range(40)]] for r, z in ((0.0300, -0.078), (0.0310, -0.046), (0.0300, -0.044), (0.0280, -0.046), (0.0270, -0.078))], m["linen"], h.root, cap=False)
    return h


def eggform(u):
    """Radius and height of an egg, 58 mm high, u 0 (blunt end, below) .. 1 (point)."""
    a = PI * u
    return 0.0218 * S(a) * (1 + 0.13 * C(a)), 0.029 - 0.029 * C(a)


def halfshell(name, m, inn, par=None, cut=0.60, seed=1, flip=False):
    """The lower or (flip) the upper part of an eggshell with a broken edge. Origin at its bottom end."""
    r = random.Random(seed)
    ph = [r.uniform(0, 6) for _ in range(4)]
    n, rows, ins = 72, [], []
    edge = [cut + 0.030 * S(3 * a + ph[0]) + 0.022 * S(7 * a + ph[1]) + 0.016 * S(13 * a + ph[2]) + 0.010 * S(22 * a + ph[3]) for a in [2 * PI * i / n for i in range(n)]]
    for j in range(30):
        u = 0.012 + (1 - 0.012) * j / 29
        A_, B_ = [], []
        for i in range(n):
            a = 2 * PI * i / n
            q, z = eggform(1 - u * edge[i]) if flip else eggform(u * edge[i])
            z = 0.058 - z if flip else z
            A_.append((C(a) * q, S(a) * q, z)), B_.append((C(a) * (q - 0.0009), S(a) * (q - 0.0009), z + 0.0008 * (1 - j / 29)))
        rows.append(A_), ins.append(B_)
    o = D.loft(name, rows + [ins[-1]], m, par, cap=False)
    q = D.loft(name + "_in", ins, inn, par, cap=False)
    return [o, q]


class Kitchen:
    """The room, the hearth, the table, what stands before the door and the window. set(day, t, cam)."""

    def __init__(self, m, rng, sc):
        r = self.root = H.empty("e_room")
        E.wall("e_back", -2.3, 2.2, HT, [WIN, DOOR], m["lime"], r, 0.012, 3.0, 0.06, 0.24).matrix_local = tr((0, FW, 0))
        E.wall("e_left", -2.6, 2.3, HT, [], m["lime"], r, 0.012, 6.0, 0.10).matrix_local = tr((-2.10, 0, 0)) @ rot(PI / 2, 4, "Z")
        E.wall("e_right", -2.3, 2.6, HT, [(-1.12, -0.42, 0.0, 1.72)], m["lime"], r, 0.012, 9.0, 0.10, 0.30).matrix_local = tr((2.05, 0, 0)) @ rot(-PI / 2, 4, "Z")
        E.wall("e_front", -2.3, 2.3, HT, [], m["lime"], r, 0.012, 5.0, 0.12).matrix_local = tr((0, -2.5, 0)) @ rot(PI, 4, "Z")
        for x0, x1, z0, z1 in ((-2.4, WIN[0] - 0.03, 0, HT), (WIN[1] + 0.03, DOOR[0] - 0.03, 0, HT), (DOOR[1] + 0.03, 2.4, 0, HT), (WIN[0] - 0.03, WIN[1] + 0.03, 0, WIN[2] - 0.03), (WIN[0] - 0.03, WIN[1] + 0.03, WIN[3] + 0.03, HT), (DOOR[0] - 0.03, DOOR[1] + 0.03, DOOR[3] + 0.03, HT)):
            bx("e_blk", ((x0 + x1) / 2, FW + 0.17, (z0 + z1) / 2), (x1 - x0, 0.14, z1 - z0), m["soot"], r, 0)
        # the frame: dark oak let into the plaster
        up, al, dp = m["timz"], m["timx"], m["timy"]
        b = lambda c, s, k, rt=(0, 0, 0): bx("e_tim", c, s, k, r, 0.008, rt)    # noqa: E731
        y = FW - 0.012
        for x in (-2.02, WIN[0] - 0.085, WIN[1] + 0.085, 1.62, 1.98):
            b((x, y, HT / 2), (0.145, 0.07, HT), up)
        b(((POST[0] + POST[1]) / 2, y - 0.012, HT / 2), (POST[1] - POST[0], 0.085, HT), up)
        b((DOOR[1] + 0.052, y - 0.008, HT / 2), (0.110, 0.08, HT), up)
        for z in (WIN[2] - 0.060, WIN[3] + 0.060):
            b(((WIN[0] + WIN[1]) / 2, y - 0.004, z), (WIN[1] - WIN[0] + 0.03, 0.074, 0.110), al)
        b(((DOOR[0] + DOOR[1]) / 2, y - 0.006, DOOR[3] + 0.060), (DOOR[1] - DOOR[0] + 0.10, 0.080, 0.115), al)
        b((0.15, y - 0.002, 0.98), (0.37, 0.066, 0.105), al), b((0.15, y - 0.001, 0.46), (0.115, 0.064, 1.05), up, (0, 0.36, 0)), b((-1.55, y, 1.30), (0.115, 0.064, 2.1), up, (0, -0.42, 0))
        for yy in (-1.55, -0.35, 0.85, 2.02):
            b((0, yy, HT - 0.075), (4.3, 0.17, 0.17), al)
        bx("e_roof", (0, -0.1, HT + 0.09), (4.6, 5.4, 0.04), m["soot"], r, 0)
        BI.slabs("e_ceil", [(tr((-2.1 + 0.21 * k, -0.1, HT + 0.02)), (0.204, 4.9, 0.03)) for k in range(21)], dp, r, 0.002, 4)
        for yy in (1.35, -0.55, -2.0):
            b((2.03, yy, HT / 2), (0.06, 0.14, HT), up)
        # the floor: flagstones
        g = V.grid("e_under", 2, 2, lambda u, v: (-2.3 + 4.6 * u, -2.6 + 5.2 * v, 0 * u - 0.012), m["joint"])
        g.parent = r
        it, yy = [], -2.6
        q = random.Random(12)
        while yy < 2.45:
            h, x = q.uniform(0.34, 0.50), -2.3 - q.uniform(0, 0.3)
            while x < 2.2:
                w = q.uniform(0.38, 0.70)
                it.append((tr((x + w / 2, yy + h / 2, -0.012 + q.uniform(-0.002, 0.002))) @ rot(q.uniform(-0.006, 0.006), 4, "X"), (w - 0.012, h - 0.012, 0.028)))
                x += w
            yy += h
        o = BI.slabs("e_flag", it, m["flag"], r, 0.004, 3)
        o.modifiers.new("b", "BEVEL").width = 0.005
        self._hearth(m, r, rng, sc)
        self._window(m, r)
        self._door(m, r)
        self._table(m, r, rng)
        self._things(m, r, rng)
        self._out(m, r, rng)

    def _hearth(self, m, r, rng, sc):
        q = random.Random(5)
        it = []
        for z0, z1, off in ((0.0, 0.205, 0.0), (0.205, 0.395, 0.16)):
            y = -0.22 - off
            while y < 1.44:
                w = min(q.uniform(0.26, 0.42), 1.46 - y)
                a, b_ = max(y, -0.20), y + w
                if b_ - a > 0.04:
                    it.append((tr((-1.40, (a + b_) / 2, (z0 + z1) / 2)), (0.30, b_ - a - 0.008, z1 - z0 - 0.007)))
                y += w
        o = BI.slabs("e_hst", it, m["stone"], r, 0.006, 2)
        o.modifiers.new("b", "BEVEL").width = 0.012
        bx("e_hcore", (-1.70, 0.62, 0.19), (0.72, 1.58, 0.38), m["soot"], r, 0)
        o = BI.slabs("e_htop", [(tr((-1.67, -0.20 + 0.277 * (k + 0.5), 0.398)), (0.90, 0.270, 0.024)) for k in range(6)], m["stone"], r, 0.003, 8)
        o.modifiers.new("b", "BEVEL").width = 0.005
        bx("e_iron", (-2.075, 0.62, 0.86), (0.03, 0.92, 0.80), m["iron"], r, 0.01)
        V.grid("e_soot", 20, 20, lambda u, v: (-2.080 + 0 * u, -0.10 + 1.44 * u, 0.40 + 1.15 * v), m["soot"]).parent = r
        rows = []                                               # the hood
        for j in range(12):
            u = j / 11
            z, x, ya, yb = 1.56 + (HT - 1.56) * u, -1.06 - 0.62 * u ** 0.8, -0.26 + 0.42 * u, 1.50 - 0.42 * u
            P_ = [(-2.12, ya)] + [(-2.12 + (x + 2.12) * k / 8, ya) for k in range(1, 9)] + [(x, ya + (yb - ya) * k / 16) for k in range(1, 17)] + [(x + (-2.12 - x) * k / 8, yb) for k in range(1, 9)]
            rows.append([(a + 0.006 * noise.noise((a * 4, b_ * 4, z * 4)), b_, z) for a, b_ in P_])
        D.loft("e_hood", rows, m["lime"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.03
        bx("e_mantel", (-1.055, 0.62, 1.550), (0.115, 1.86, 0.130), m["timy"], r, 0.012)
        for yy in (-0.27, 1.51):
            bx("e_mantel", (-1.57, yy, 1.550), (1.08, 0.100, 0.130), m["timx"], r, 0.012)
        for k, yy in enumerate((-0.10, 0.17, 0.44, 0.80, 1.08, 1.34)):      # plates and mugs on the beam
            if k in (2, 4):
                lathe("e_mug", ((0.0, 0.0), (0.034, 0.0), (0.036, 0.006), (0.033, 0.05), (0.036, 0.088), (0.033, 0.090), (0.030, 0.05), (0.0, 0.010)), m["pewter"], r, (-1.055, yy, 1.615), 32, False)
            else:
                o = lathe("e_plate", ((0.0, 0.0), (0.068, 0.0), (0.082, 0.010), (0.112, 0.016), (0.113, 0.019), (0.080, 0.014), (0.066, 0.004), (0.0, 0.004)), m["pewter"], r, (0, 0, 0), 48, False)
                o.matrix_local = tr((-1.085, yy, 1.728)) @ rot(math.radians(78), 4, "Y")
        # chain, hook and kettle
        cy = 0.98
        for k in range(26):
            o = B.torus("e_chain", 0.013, 0.0026, 0, m["iron"], r, 1.0)
            o.matrix_local = tr((-1.66, cy, 1.02 + 0.031 * k)) @ rot(PI / 2 * (k % 2), 4, "Z") @ rot(PI / 2, 4, "X") @ Matrix.Diagonal((0.72, 1.45, 1, 1))
        lathe("e_kettle", ((0.0, 0.640), (0.080, 0.640), (0.135, 0.665), (0.158, 0.730), (0.146, 0.800), (0.120, 0.842), (0.128, 0.856), (0.122, 0.860), (0.112, 0.842), (0.10, 0.80), (0.0, 0.80)), m["iron"], r, (-1.66, cy, 0), 48, False)
        D.tube("e_bail", [Vector((-1.66, cy + 0.128 * C(PI * k / 20), 0.850 + 0.165 * S(PI * k / 20))) for k in range(21)], 0.0052, m["iron"], r)
        # the bed of ash and coals
        ash = V.grid("e_ashbed", 60, 60, lambda u, v: (-2.02 + 0.74 * u, 0.02 + 1.08 * v, 0.412 + 0.030 * np.exp(-(((u - 0.45) / 0.30) ** 2 + ((v - 0.54) / 0.28) ** 2)) + 0.006 * V.nz(u * 9, v * 13, 1.0)), m["ash"])
        ash.parent = r
        bits, hot = [], []
        for k in range(330):
            a, d = q.uniform(0, 2 * PI), abs(q.gauss(0, 0.20))
            x, y = FIRE.x + 0.06 + 0.85 * d * C(a), FIRE.y + 1.05 * d * S(a)
            if x < -1.98 or x > -1.33 or (x > -1.47 and 0.33 < y < 0.60):
                continue
            z = 0.418 + 0.040 * math.exp(-(d / 0.17) ** 2)
            (hot if d < 0.26 and q.random() < 0.55 else bits).append((x, y, z, q.uniform(0.010, 0.030), q.uniform(0, 6.3), q.uniform(-1, 1)))
        for k in range(30):                                     # coals raked up round the two shells
            a, d = q.uniform(0, 2 * PI), q.uniform(0.036, 0.062)
            (hot if q.random() < 0.6 else bits).append((POTS[k % 2].x + d * C(a), POTS[k % 2].y + d * S(a), 0.417, q.uniform(0.006, 0.013), q.uniform(0, 6.3), 0.4))
        lump = D.rock_mesh(rng, m["coal"], 0.8)
        lump2 = D.rock_mesh(rng, m["ember"], 0.8)
        self.coal, self.hot = D.merged("e_coal", lump, bits), D.merged("e_hot", lump2, hot)
        self.coal.parent = self.hot.parent = r
        for k, (a, x, y) in enumerate(((0.5, -1.72, 0.55), (-0.45, -1.72, 0.70), (1.45, -1.80, 0.62), (0.1, -1.66, 0.62))):
            o = D.tube("e_log", [Vector((-0.20, 0, 0)), Vector((-0.05, 0.008, 0.004)), Vector((0.10, -0.005, 0)), Vector((0.20, 0.004, 0))], 0.036 - 0.004 * k, m["burnt"], r)
            o.matrix_local = tr((x, y, 0.470 + 0.028 * k)) @ rot(a, 4, "Z") @ rot(0.12 * (-1) ** k, 4, "Y")
        self.fire = Fire(m, 7, sc, 9)

    def _window(self, m, r):
        x0, x1, z0, z1 = WIN
        f = lambda c, s: bx("e_sash", c, s, m["timz"] if s[2] > s[0] else m["timx"], r, 0.004)    # noqa: E731
        y = FW + 0.115
        for x in (x0 + 0.022, (x0 + x1) / 2, x1 - 0.022):
            f((x, y, (z0 + z1) / 2), (0.044, 0.045, z1 - z0))
        for z in (z0 + 0.020, z1 - 0.020):
            f(((x0 + x1) / 2, y, z), (x1 - x0, 0.045, 0.040))
        f(((x0 + x1) / 2, y, z0 + (z1 - z0) * 0.40), (x1 - x0, 0.026, 0.018))
        self.pane = bx("e_pane", ((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0 - 0.05, 0.003, z1 - z0 - 0.05), m["pane"], r, 0)
        self.pane.visible_shadow = False
        bx("e_sill", ((x0 + x1) / 2, FW - 0.02, z0 - 0.010), (x1 - x0 + 0.10, 0.30, 0.030), m["timx"], r, 0.006)
        for s, a, b in ((-1, x0 - 0.05, x0 + 0.15), (1, x1 - 0.15, x1 + 0.05)):
            P.curtain("e_cur", a, b, FW - 0.085, z0 + 0.02, z1 + 0.10, m["check"], r, z0 + 0.24, s)
        D.tube("e_rod", [Vector((x0 - 0.10, FW - 0.085, z1 + 0.105)), Vector((x1 + 0.10, FW - 0.085, z1 + 0.105))], 0.007, m["iron"], r)

    def _door(self, m, r):
        x0, x1, _, z1 = DOOR
        d = self.door = H.empty("e_door", r, (x1 - 0.012, FW + 0.055, 0))
        w = x1 - x0 - 0.024
        for i in range(5):
            bx("e_dpl", (-w * (i + 0.5) / 5, 0, 0.012 + (z1 - 0.030) / 2), (w / 5 - 0.003, 0.040, z1 - 0.030), m["plankz"], d, 0.004)
        for z in (0.34, 1.52):
            bx("e_dbar", (-w / 2, -0.032, z), (w - 0.06, 0.026, 0.110), m["plankx"], d, 0.006)
            bx("e_strap", (-0.24, -0.050, z), (0.46, 0.008, 0.036), m["iron"], d, 0.002)
        bx("e_lplate", (-w + 0.060, -0.024, 1.00), (0.040, 0.010, 0.150), m["iron"], d, 0.002)
        D.tube("e_lgrip", D.bez([Vector((-w + 0.060, -0.026, 1.050)), Vector((-w + 0.060, -0.070, 1.040)), Vector((-w + 0.060, -0.070, 0.965)), Vector((-w + 0.060, -0.026, 0.955))], 14), 0.0055, m["iron"], d)
        self.latch = H.empty("e_latch", d, (-w + 0.170, -0.030, 1.085))
        bx("e_lbar", (-0.110, 0, 0), (0.250, 0.010, 0.022), m["iron"], self.latch, 0.002)
        bx("e_keeper", (POST[1] - 0.012, FW - 0.060, 1.085), (0.030, 0.030, 0.050), m["iron"], r, 0.002)
        bx("e_thresh", ((x0 + x1) / 2, FW + 0.12, 0.004), (x1 - x0, 0.24, 0.022), m["timx"], r, 0.006)
        # my birthdays: one cut for every year, from left to right
        self.marks = []
        yy = FW - 0.0668
        for k, n in enumerate((5, 6, 7, 8, 9, 10)):
            x = POST[0] + 0.030 + 0.0400 * k
            self.marks.append(bx("e_mark", (x, yy, MARK + (0.0012, -0.0008, 0.0, 0.0010, -0.0010, 0.0004)[k]), (0.029, 0.0012, 0.0042), m["cutw"], r, 0, (0, 0.03 * S(5 * k), 0)))
            self.marks.append(K.text("e_num", str(n), 0.030, m["cutw"], (x, yy, MARK + 0.026), (PI / 2, 0, 0), r, 0.0004, str(HERE.parents[1] / "assets/fonts/Lora-Bold.ttf")))

    def _table(self, m, r, rng):
        x, y = TAB
        BI.slabs("e_ttop", [(tr((x, y - 0.36 + 0.144 * (k + 0.5), 0.715)), (1.20, 0.142, 0.042)) for k in range(5)], m["tabx"], r, 0.002, 6).modifiers.new("b", "BEVEL").width = 0.004
        for sx in (-1, 1):
            for sy in (-1, 1):
                bx("e_tleg", (x + sx * 0.52, y + sy * 0.29, 0.347), (0.075, 0.075, 0.694), m["timz"], r, 0.008)
            bx("e_trail", (x + sx * 0.52, y, 0.64), (0.045, 0.52, 0.09), m["timy"], r, 0.005)
        bx("e_trail", (x, y - 0.30, 0.64), (0.98, 0.030, 0.09), m["timx"], r, 0.005), bx("e_trail", (x, y + 0.30, 0.64), (0.98, 0.030, 0.09), m["timx"], r, 0.005)
        T = 0.736
        bx("e_board", (x - 0.22, y + 0.02, T + 0.010), (0.36, 0.235, 0.020), m["plankx"], r, 0.006)
        # half a loaf: round rye bread, the open side towards me, and something has been at it
        q = random.Random(4)
        bites = [(q.uniform(-0.085, 0.085), q.uniform(0.020, 0.075), q.uniform(0.011, 0.017)) for _ in range(9)]
        crust, crumb = [], []
        for j in range(30):
            v = PI * j / 29
            row = []
            for i in range(41):
                a = PI * i / 40
                rr = 1 + 0.04 * noise.noise((3 * C(a) * S(v), 3 * S(a) * S(v), 3 * C(v)))
                row.append((0.122 * C(v) * rr, 0.115 * S(v) * S(a) * rr * 0.9 if False else 0.112 * S(v) * C(a / 2) ** 0.6 * rr, 0.088 * S(v) ** 0.7 * S(a / 2) * rr))
            crust.append(row)
        e = self.loaf = H.empty("e_loaf", r)
        e.matrix_local = tr((x - 0.23, y + 0.005, T + 0.021)) @ rot(0.25, 4, "Z")
        D.loft("e_crust", crust, m["crust"], e, cap=False, closed=False)

        def face(u, v):
            X = 0.120 * (2 * u - 1)
            Zt = 0.086 * np.clip(1 - (2 * u - 1) ** 2, 0, 1) ** 0.35
            z_ = Zt * v
            dp = 0.0035 * V.nz(X * 90, z_ * 90, 1.0)
            for bx_, bz, br in bites:
                dp = np.maximum(dp, 0.018 * np.sqrt(np.clip(1 - ((X - bx_) ** 2 + (z_ - bz) ** 2) / br ** 2, 0, 1)))
            return X, dp, z_
        V.grid("e_crumb", 110, 70, face, m["crumb"]).parent = e
        for k in range(46):
            a, d = q.uniform(PI * 1.05, PI * 1.95), q.uniform(0.02, 0.16)
            bits_ = D.rock_mesh(random.Random(k), m["crumb"], 0.8) if k < 4 else bits_  # noqa: F821
            o = bpy.data.objects.new("e_bit", bits_)
            bpy.context.scene.collection.objects.link(o)
            o.parent, o.location, o.scale = e, (0.9 * d * C(a), d * S(a), 0.002 - (0.021 if d > 0.12 else 0)), (q.uniform(0.0018, 0.0042),) * 3
        # jug, bowl, eggs, a knife
        lathe("e_jug", ((0.0, 0.0), (0.050, 0.0), (0.054, 0.010), (0.078, 0.070), (0.074, 0.130), (0.046, 0.175), (0.048, 0.205), (0.054, 0.215), (0.050, 0.216), (0.042, 0.200), (0.040, 0.175), (0.0, 0.10)), m["crock"], r, (x + 0.44, y + 0.20, T), 48, False)
        D.tube("e_jugh", D.bez([Vector((x + 0.488, y + 0.20, T + 0.195)), Vector((x + 0.555, y + 0.20, T + 0.190)), Vector((x + 0.560, y + 0.20, T + 0.110)), Vector((x + 0.513, y + 0.20, T + 0.085))], 14), 0.0085, m["crock"], r)
        self.bowl = Vector((x + 0.10, y + 0.10, T))
        lathe("e_bowl", ((0.0, 0.0), (0.045, 0.0), (0.050, 0.008), (0.092, 0.050), (0.108, 0.075), (0.105, 0.078), (0.088, 0.054), (0.045, 0.014), (0.0, 0.012)), m["crock"], r, tuple(self.bowl), 56, False)
        self.yolk = [D.loft("e_white", [[(C(a) * q_ * (1 + 0.05 * S(3 * a)), S(a) * q_, z) for a in [2 * PI * i / 40 for i in range(40)]] for q_, z in ((0.066, 0.026), (0.050, 0.029), (0.0, 0.030))], m["eggw"], r, cap=False)]
        self.yolk[0].location = self.bowl
        for k, (a, b_) in enumerate(((-0.018, 0.012), (0.024, -0.014))):
            self.yolk.append(lathe("e_yolk", ((0.0, 0.040), (0.009, 0.039), (0.015, 0.035), (0.018, 0.029), (0.018, 0.026)), m["yolk"], r, (self.bowl.x + a, self.bowl.y + b_, self.bowl.z), 30, False))
        self.eggs = []
        for k, (a, b_, c) in enumerate(((0.300, 0.045, 0.4), (0.355, 0.060, 2.0), (0.320, 0.100, 1.1))):
            o = lathe("e_egg", [eggform(u) for u in np.linspace(0.004, 0.996, 34)], m["shell"], r, (0, 0, 0), 44)
            o.matrix_local = tr((x - 0.02 + a, y + b_, T + 0.0215)) @ rot(c, 4, "Z") @ rot(PI / 2, 4, "Y") @ tr((0, 0, -0.029))
            self.eggs.append(o)
        k_ = H.empty("e_knife", r)
        k_.matrix_local = tr((x - 0.24, y - 0.155, T + 0.004)) @ rot(-0.16, 4, "Z")
        D.loft("e_kblade", [[(X, w * u - 0.012, z) for u, z in ((0, 0.0006), (1, 0.0014), (1, 0.0024), (0, 0.0012))] for X, w in ((-0.02, 0.026), (0.08, 0.026), (0.13, 0.018), (0.155, 0.002))], m["pewter"], k_)
        bx("e_kgrip", (-0.075, 0.0, 0.005), (0.110, 0.022, 0.015), m["timx"], k_, 0.005)
        bx("e_bench", (x + 0.02, y - 0.70, 0.43), (1.10, 0.26, 0.036), m["tabx"], r, 0.006)
        for sx in (-0.42, 0.46):
            bx("e_bleg", (x + sx, y - 0.70, 0.205), (0.05, 0.22, 0.41), m["timz"], r, 0.006)

    def _things(self, m, r, rng):
        q = random.Random(8)
        for y in (0.52, 1.05):                                  # bunches of herbs and a plait of onions under the beams
            for x in ((0.10, 0.42) if y < 1 else (-0.05, 1.05)):
                n = 90
                L = []
                for _ in range(n):
                    a, d = q.uniform(0, 2 * PI), q.uniform(0, 1) ** 0.5
                    L.append([(x + 0.012 * d * C(a) + 0.050 * d * C(a) * u ** 1.4, 0.85 + 0.0 * y + (y - 0.785) * 0.55 + 0.012 * d * S(a) + 0.050 * d * S(a) * u ** 1.4, HT - 0.165 - (0.20 + 0.05 * q.random()) * u) for u in (0, 0.35, 0.7, 1.0)])
                E.tubes("e_herb", L, 0.0011, m["herb"], r, 4)
                E.cards(q, [(p[k][0], p[k][1], p[k][2]) for p in L for k in (2, 3)], m["herb"]) if False else None
        sh = 1.30                                               # a shelf between window and door
        bx("e_shelf", (0.155, FW - 0.115, sh), (0.42, 0.17, 0.024), m["timx"], r, 0.004)
        for k, (x, h, w, mt) in enumerate(((0.02, 0.13, 0.044, "crock"), (0.13, 0.09, 0.038, "pewter"), (0.245, 0.15, 0.048, "crock"))):
            lathe("e_pot", ((0.0, 0.0), (w * 0.8, 0.0), (w, h * 0.35), (w * 0.95, h * 0.70), (w * 0.66, h * 0.88), (w * 0.72, h), (w * 0.62, h), (w * 0.55, h * 0.85), (0.0, h * 0.8)), m[mt], r, (x, FW - 0.115, sh + 0.012), 36, False)
        # the pantry: a dark opening with shelves
        for z in (0.55, 1.00, 1.42):
            bx("e_pshelf", (2.36, 0.77, z), (0.34, 0.80, 0.022), m["timy"], r, 0.003)
            for k in range(3):
                lathe("e_ppot", ((0.0, 0.0), (0.050, 0.0), (0.062, 0.06), (0.058, 0.11), (0.040, 0.14), (0.0, 0.14)), m["crock"], r, (2.36, 0.52 + 0.24 * k, z + 0.012), 28, False)
        bx("e_pback", (2.56, 0.77, 0.95), (0.03, 0.95, 1.95), m["soot"], r, 0)
        for yy in (0.36, 1.18):
            bx("e_pjamb", (2.035, yy, 0.90), (0.07, 0.090, 1.80), m["timz"], r, 0.006)
        bx("e_pjamb", (2.035, 0.77, 1.765), (0.07, 0.92, 0.095), m["timy"], r, 0.006)
        # the ash he walked through, and his feet
        a0 = V.grid("e_ashf", 130, 130, lambda u, v: self._ashz(u, v), m["ashf"])
        a0.parent = r
        uv = a0.data
        at_ = uv.attributes.new("thin", "FLOAT", "POINT")       # it peters out over the stones
        xy = np.array([tuple(v.co)[:2] for v in uv.vertices])
        at_.data.foreach_set("value", np.clip(self._thick((xy[:, 0] + 1.28) / 1.36, (xy[:, 1] + 0.78) / 1.02) * 0.36 + 0.10, 0, 1).astype(np.float32))
        self.prints = []
        FT, FP = self._foot(m["printm"]), self._foot(m["ashp"])
        path = [Vector((-0.40, -0.02)), Vector((-0.22, -0.34)), Vector((0.30, -0.30)), Vector((1.00, 0.30)), Vector((1.95, 0.70))]
        W_ = D.bez([Vector((p.x, p.y, 0)) for p in path], 60)
        L_ = [0.0]
        for a, b_ in zip(W_, W_[1:]):
            L_.append(L_[-1] + (b_ - a).length)
        for way in (0, 1):
            for k in range(int(L_[-1] / 0.135)):
                s_ = 0.05 + 0.135 * k + 0.06 * way
                p = Vector([float(np.interp(s_, L_, [w[i] for w in W_])) for i in range(3)])
                p2 = Vector([float(np.interp(s_ + 0.05, L_, [w[i] for w in W_])) for i in range(3)])
                d = (p2 - p).normalized() if (p2 - p).length > 1e-4 else Vector((1, 0, 0))
                n_ = Vector((-d.y, d.x, 0))
                sd = 1 if k % 2 else -1
                at = p + n_ * (0.030 * sd + (0.085 if way else -0.015))
                o = bpy.data.objects.new("e_print", (FT if self._ashz2(at.x, at.y) else FP)[0 if sd > 0 else 1])
                bpy.context.scene.collection.objects.link(o)
                o.parent = r
                o.matrix_local = tr((at.x, at.y, 0.0172 if self._ashz2(at.x, at.y) else 0.0105)) @ rot(math.atan2(d.y, d.x) - PI / 2 + (PI if way else 0) + 0.12 * sd + q.uniform(-0.1, 0.1), 4, "Z")
                self.prints.append(o)

    @staticmethod
    def _ashz(u, v):
        x, y = -1.28 + 1.36 * u, -0.78 + 1.02 * v
        return x, y, 0.0118 + 0.0032 * np.clip(Kitchen._thick(u, v), 0, 1) + 0.0004 * V.nz(u * 60, v * 60, 1.0)

    @staticmethod
    def _thick(u, v):
        return 4.6 * (0.80 - np.sqrt(((u - 0.46) / 0.50) ** 2 + ((v - 0.50) / 0.50) ** 2)) + 0.8 * V.nz(u * 4, v * 4, 1.0) + 0.5 * V.nz(u * 14, v * 14, 1.0)

    @staticmethod
    def _ashz2(x, y):
        return ((x + 0.654) / 0.50) ** 2 + ((y + 0.27) / 0.40) ** 2 < 1

    @staticmethod
    def _foot(m):
        """The print of a small bare foot, 10 cm: heel, side, ball, five toes. Toes towards +Y."""
        out = []
        for s in (-1, 1):
            vs, fs = [], []

            def blob(cx, cy, rx, ry, n=20):
                b = len(vs)  # noqa: B023
                vs.extend([(s * (cx + rx * C(2 * PI * i / n)), cy + ry * S(2 * PI * i / n), 0.0) for i in range(n)])  # noqa: B023
                fs.append(tuple(range(b, b + n)) if s > 0 else tuple(range(b + n - 1, b - 1, -1)))  # noqa: B023
            blob(0.002, -0.034, 0.0135, 0.0160), blob(0.0085, -0.010, 0.0085, 0.022), blob(0.0, 0.018, 0.0190, 0.0150)
            for k, (x, y, q) in enumerate(((-0.0150, 0.0430, 0.0068), (-0.0045, 0.0455, 0.0050), (0.0045, 0.0435, 0.0046), (0.0120, 0.0395, 0.0042), (0.0185, 0.0340, 0.0038))):
                blob(x, y, q * 0.9, q * 1.1)
            me = bpy.data.meshes.new("e_ft")
            me.from_pydata([(x, y, 0.00002 * i) for i, (x, y, _) in enumerate(vs)], [], fs)
            me.materials.append(m)
            out.append(me)
        return out

    def _out(self, m, r, rng):
        q = random.Random(21)
        g = V.grid("e_ground", 70, 70, lambda u, v: (-22 + 44 * u, FW + 0.26 + 40 * v, -0.05 + 0.10 * V.nz(u * 14, v * 14, 1.0) + 1.6 * v ** 2), m["moss"])
        g.parent = r
        for k in range(46):
            x, y = q.uniform(-15, 15), FW + q.uniform(5.0, 26)
            if abs(x - 1.1 - 0.05 * y) < 1.1 and y < FW + 15:
                continue
            if abs(x + 0.4) < 0.36 * (y - FW) and y < FW + 13:       # the window looks into the mist
                continue
            h, w = q.uniform(8, 14), q.uniform(1.1, 1.9)
            rows, n = [], 44
            for j in range(24):
                u = j / 23
                for a_, b_ in ((1.0, 0.0), (0.62, 0.030)):
                    rr = w * (1 - u) ** 0.9 * a_ + 0.03
                    L_ = [(1 + a_ * q.uniform(-0.42, 0.20), q.uniform(-0.03, 0.03), q.uniform(0.20, 0.42)) for _ in range(n)]
                    rows.append([(C(2 * PI * i / n + e_) * rr * d_, S(2 * PI * i / n + e_) * rr * d_, 0.9 + h * (u * 0.94 + b_) - z_ * rr * d_ * a_) for i, (d_, e_, z_) in enumerate(L_)])
            o = D.loft("e_tree", rows, m["dark"], r)
            o.location = (x, y, 0)
            D.tube("e_trunk", [Vector((x, y, -0.3)), Vector((x + 0.05, y, 2.5))], 0.16, m["dark"], r)
        for k in range(26):                                     # the path from the wood
            o = bpy.data.objects.new("e_pst", D.rock_mesh(random.Random(k), m["stone"], 0.5))
            bpy.context.scene.collection.objects.link(o)
            o.parent, o.location, o.scale = r, (1.08 + 0.05 * 0.42 * k + q.uniform(-0.18, 0.18), FW + 0.55 + 0.42 * k, -0.10), (q.uniform(0.16, 0.26), q.uniform(0.14, 0.2), 0.10)
        self.mist = E.Puffs("e_mist", 9, True)

    def set(self, t, cam, burn=1.0, glow=1.0, eggs=False, night=True, misty=0.0):
        k = burn * (0.94 + 0.06 * S(9.0 * t) * S(5.3 * t + 1))
        P_ = [(-1.71, 0.62, 0.47, 0.74 * k, 1.0), (-1.76, 0.54, 0.47, 0.60 * k, 1.0), (-1.74, 0.70, 0.47, 0.62 * k, 1.0), (-1.66, 0.57, 0.46, 0.46 * k, 1.0), (-1.67, 0.68, 0.46, 0.50 * k, 1.0), (-1.72, 0.47, 0.45, 0.40 * k, 1.0), (-1.70, 0.79, 0.45, 0.42 * k, 1.0)] if burn > 0.03 else []
        self.fire.set(P_, t, cam, 6.0 * k, 0.16 * k)
        for i in range(9):
            a = 2.3 * i
            y = FW + 2.2 + 1.5 * i
            self.mist.set(i, (1.1 + 1.9 * S(a) + 0.10 * S(0.3 * t + a), y, 0.5 + 0.35 * C(a) + 0.04 * y), tuple(cam), 1.5 + 0.16 * y, 0.42 * misty, (0.20, 0.30, 0.40), 0.05 * t)


class Crack:
    """An egg between two hands, and what falls out of it. set(M left, M right, drop 0..1): the open sides look at each other."""

    def __init__(self, m):
        self.a, self.b, self.d = H.empty("e_cra"), H.empty("e_crb"), H.empty("e_drop")
        halfshell("e_ca", m["shell"], m["shellin"], self.a, 0.52, 11), halfshell("e_cb", m["shell"], m["shellin"], self.b, 0.52, 11, True)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=0.0150)
        D.obj("e_dyolk", bm, m["yolk"], self.d)
        lathe("e_dwhite", ((0.0, 0.050), (0.0022, 0.040), (0.0045, 0.020), (0.0165, 0.004), (0.0185, -0.008), (0.012, -0.019), (0.0, -0.022)), m["glair"], self.d, (0, 0, 0), 28)
        self.obs = [o for e in (self.a, self.b) for o in fam(e) if o.type != "EMPTY"]
        self.wet = [o for o in fam(self.d) if o.type != "EMPTY"]
        self.set()

    def set(self, a=None, b=None, drop=None, at=(0, 0, 0), end=(0, 0, 0)):
        show(self.obs, a is not None)
        show(self.wet, drop is not None and 0 < drop < 1)
        if a is not None:
            self.a.matrix_world, self.b.matrix_world = a, b
        if drop is not None:
            p = Vector(at).lerp(Vector(end), drop ** 1.8)
            self.d.matrix_world = tr(p) @ Matrix.Diagonal((1 - 0.15 * drop, 1 - 0.15 * drop, 1 + 0.35 * drop, 1))


class Pots:
    """The two eggshells on the coals, full of water. set(on, boil 0..1, t, cam)."""

    def __init__(self, m):
        self.root = H.empty("e_pots")
        for k, p in enumerate(POTS):
            e = H.empty("e_pot1", self.root, p + Vector((0, 0, -0.006)))
            e.rotation_euler = (0.05 * (-1) ** k, 0.04, 1.7 * k)
            halfshell("e_ps", m["shell"], m["shellin"], e, 0.56, 3 + k)
            q, z = eggform(0.500)
            D.loft("e_water", [[(C(a) * w, S(a) * w, z + d) for a in [2 * PI * i / 40 for i in range(40)]] for w, d in ((q - 0.0012, 0.0006), (q - 0.0028, 0.0), (0.0, 0.0))], m["water"], e, cap=False)
        self.obs = [o for o in fam(self.root) if o.type != "EMPTY"]
        self.bub = []
        r = random.Random(3)
        for k in range(34):
            o = lathe("e_bub", ((0.0, 0.0011), (0.0006, 0.0009), (0.0010, 0.0005), (0.0011, 0.0)), m["glair"], None, (0, 0, 0), 12)
            a, d = r.uniform(0, 2 * PI), 0.0160 * r.random() ** 0.5
            self.bub.append((o, POTS[k % 2] + Vector((d * C(a), d * S(a), 0.0232)), r.random(), r.uniform(1.3, 2.6), r.uniform(0.8, 2.2)))
        self.st = E.Puffs("e_steam", 8, True)
        self.set(False)

    def set(self, on, boil=0.0, t=0.0, cam=(0, 0, 0), steam=1.0):
        show(self.obs, on)
        for o, p, ph, f, s in self.bub:
            u = (t * f + ph) % 1.0
            v = on and boil > ph * 0.8
            o.hide_render = o.hide_viewport = not v
            o.location, o.scale = p, (s * (0.3 + 0.7 * u),) * 3
        for k in range(8):
            u = (t * 0.55 + k / 8) % 1.0
            p = POTS[k % 2] + Vector((0.008 * S(3 * t + k) * u, 0.010 * S(2 * t + 2 * k) * u, 0.030 + 0.16 * u))
            self.st.set(k, tuple(p), tuple(cam), 0.014 + 0.050 * u, float(0.22 * boil * steam * S(PI * u)) if on else 0.0, (0.70, 0.62, 0.52), t + k)


def mats():
    m = RG.mats()
    m.update(RU.mats())
    n, w = D.mat, E._straw
    a, b = (0.105, 0.060, 0.033), (0.045, 0.025, 0.014)
    c, d = (0.250, 0.155, 0.085), (0.140, 0.080, 0.042)
    m.update(bskin=RU.skin("e_skin", (0.690, 0.470, 0.375), (0.640, 0.420, 0.330), (0.560, 0.200, 0.165), (0.190, 0.070, 0.055), 0.05),
             bskino=RU.skin("e_skino", (0.670, 0.520, 0.430), (0.590, 0.440, 0.360), (0.420, 0.170, 0.150), (0.130, 0.065, 0.050), 0.16),
             biris=n("e_iris", (0.120, 0.170, 0.215), 0.10, (0.060, 0.090, 0.125), 900), fuzzo=n("e_fuzzo", (0.600, 0.560, 0.500), 0.6, (0.460, 0.420, 0.370), 90), fuzz=n("e_fuzz", (0.330, 0.215, 0.115), 0.45, (0.230, 0.140, 0.070), 90),
             timz=w("e_timz", a, b, (20.0, 20.0, 1.2)), timx=w("e_timx", a, b, (1.2, 20.0, 20.0)), timy=w("e_timy", a, b, (20.0, 1.2, 20.0)), tabx=w("e_tabx", c, d, (1.5, 24.0, 24.0)), plankx=w("e_plankx", c, d, (1.5, 24.0, 24.0)), plankz=w("e_plankz", (0.160, 0.095, 0.052), (0.080, 0.046, 0.026), (22.0, 22.0, 1.2)),
             cutw=n("e_cutw", (0.560, 0.400, 0.240), 0.9, (0.470, 0.320, 0.185), 60), lime=n("e_lime", (0.440, 0.395, 0.310), 0.95, (0.330, 0.288, 0.220), 4, 0.25), flag=n("e_flag", (0.120, 0.108, 0.094), 0.62, (0.070, 0.062, 0.054), 5, 0.35), joint=n("e_joint", (0.030, 0.026, 0.022), 1.0),
             stone=n("e_stone", (0.170, 0.150, 0.128), 0.85, (0.090, 0.078, 0.066), 6, 0.6), soot=n("e_soot", (0.012, 0.010, 0.009), 1.0, (0.022, 0.018, 0.015), 9, 0.4), ash=n("e_ash", (0.300, 0.280, 0.255), 1.0, (0.170, 0.155, 0.140), 30, 0.5), ashf=n("e_ashf", (0.420, 0.395, 0.360), 1.0, (0.330, 0.308, 0.280), 26, 0.4),
             printm=n("e_print", (0.075, 0.066, 0.056), 0.9, (0.060, 0.052, 0.044), 50), coal=n("e_coalm", (0.020, 0.017, 0.015), 0.9, (0.060, 0.055, 0.050), 30, 0.5), burnt=n("e_burnt", (0.030, 0.020, 0.015), 1.0, (0.120, 0.105, 0.095), 14, 0.7),
             pewter=BI._metal(n("e_pewter", (0.330, 0.320, 0.300), 0.36, (0.240, 0.230, 0.215), 40), 0.9), iron=BI._metal(n("e_ironm", (0.060, 0.055, 0.052), 0.50, (0.036, 0.032, 0.030), 40), 0.7), crock=n("e_crock", (0.270, 0.180, 0.110), 0.32, (0.190, 0.120, 0.070), 12), herb=n("e_herbm", (0.115, 0.125, 0.060), 0.95, (0.070, 0.078, 0.036), 40),
             crust=n("e_crustm", (0.200, 0.098, 0.040), 0.75, (0.110, 0.050, 0.020), 22, 0.5), crumb=n("e_crumbm", (0.430, 0.300, 0.170), 0.95, (0.320, 0.205, 0.105), 130, 0.6), shell=n("e_shell", (0.800, 0.715, 0.600), 0.42, (0.740, 0.640, 0.520), 200, 0.06), shellin=n("e_shellin", (0.860, 0.830, 0.770), 0.35), eggw=n("e_eggw", (0.620, 0.560, 0.400), 0.06), yolk=n("e_yolkm", (0.850, 0.360, 0.030), 0.12),
             gown=n("e_gownm", (0.600, 0.560, 0.480), 0.95, (0.520, 0.478, 0.400), 60, 0.25), capw=n("e_capw", (0.660, 0.620, 0.545), 0.95, (0.590, 0.548, 0.470), 90, 0.2), apron=n("e_apron", (0.620, 0.585, 0.510), 0.95, (0.540, 0.505, 0.430), 50, 0.3), blue=n("e_blue", (0.090, 0.130, 0.180), 0.95, (0.062, 0.092, 0.132), 300, 0.2),
             kerch=n("e_kerch", (0.260, 0.052, 0.036), 0.95, (0.180, 0.034, 0.025), 60, 0.25), shawl=n("e_shawl", (0.130, 0.118, 0.108), 1.0, (0.085, 0.076, 0.070), 160, 0.5), check=RG.TI.plaid("e_check", (0.520, 0.470, 0.380), (0.300, 0.090, 0.060), 0.034), jack=n("e_jack", (0.105, 0.078, 0.052), 1.0, (0.068, 0.050, 0.034), 120, 0.4), trous=n("e_trous", (0.070, 0.066, 0.064), 1.0, (0.044, 0.042, 0.041), 120, 0.4),
             boot=n("e_boot", (0.040, 0.026, 0.018), 0.45, (0.024, 0.016, 0.011), 20), moss=n("e_moss", (0.030, 0.042, 0.030), 1.0, (0.016, 0.022, 0.016), 5, 0.6), dark=n("e_dark", (0.012, 0.020, 0.018), 1.0, (0.007, 0.012, 0.011), 3, 0.2), water=n("e_water", (0.330, 0.250, 0.165), 0.03, (0.270, 0.200, 0.130), 60), glair=n("e_glair", (0.640, 0.590, 0.430), 0.04))
    m["linen"] = n("e_linen", (0.600, 0.560, 0.480), 0.95, (0.520, 0.480, 0.400), 60, 0.3)
    m["ochre"] = n("e_ochre", (0.420, 0.255, 0.085), 0.9, (0.340, 0.200, 0.065), 60, 0.3)
    nt = m["ashf"].node_tree                                    # ash: grains, fewer and fewer of them
    m["ashf"] = m["ashf"].copy()
    m["ashp"] = n("e_ashp", (0.250, 0.232, 0.208), 1.0, (0.200, 0.186, 0.166), 26, 0.4)
    nt = m["ashf"].node_tree
    aa, gn, mr, cr = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    aa.attribute_name, gn.inputs["Scale"].default_value, gn.inputs["Detail"].default_value, mr.operation = "thin", 260, 3, "SUBTRACT"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    cr.inputs["From Min"].default_value, cr.inputs["From Max"].default_value = -0.10, 0.22
    nt.links.new(tc.outputs["Object"], gn.inputs["Vector"]), nt.links.new(aa.outputs["Fac"], mr.inputs[0]), nt.links.new(gn.outputs["Fac"], mr.inputs[1]), nt.links.new(mr.outputs[0], cr.inputs["Value"])
    nt.links.new(cr.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Alpha"])
    e = m["ember"] = bpy.data.materials.new("e_ember")          # glowing under a crust of ash
    e.use_nodes = True
    nt = e.node_tree
    sh = nt.nodes["Principled BSDF"]
    tc, no, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 70, 4
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(no.outputs["Fac"], rp.inputs["Fac"]), nt.links.new(rp.outputs["Color"], sh.inputs["Emission Color"])
    el = rp.color_ramp.elements
    el[0].position, el[0].color, el[1].position, el[1].color = 0.40, (0.030, 0.003, 0.0, 1), 0.66, (1.0, 0.36, 0.05, 1)
    q_ = el.new(0.52)
    q_.color = (0.80, 0.090, 0.008, 1)
    sh.inputs["Base Color"].default_value, sh.inputs["Roughness"].default_value = (0.05, 0.04, 0.035, 1), 1.0
    m["emberh"] = sh
    sh.inputs["Emission Strength"].default_value = 1.3
    f = m["fire"] = U._fire()
    f.name = "e_firem"
    rp = next(q for q in f.node_tree.nodes if q.type == "VALTORGB")
    for e, c_ in zip(rp.color_ramp.elements, ((1.0, 0.26, 0.03, 1), (1.0, 0.58, 0.15, 1), (1.0, 0.34, 0.04, 1), (0.9, 0.12, 0.01, 1))):
        e.color = c_
    next(q for q in f.node_tree.nodes if q.type == "EMISSION").inputs["Strength"].default_value = 1.15
    m["steel"] = m["iron"]
    m["babyb"] = RG.TI.plaid("e_quilt", (0.430, 0.380, 0.300), (0.210, 0.075, 0.055), 0.085)
    m["porch"] = w("e_crad", (0.215, 0.125, 0.066), (0.110, 0.062, 0.034), (22.0, 1.2, 22.0))
    return m

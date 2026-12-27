"""EP92: New Year's Day in a small street with paper lanterns. A lion with two cousins in it, and one without.
x = 0 the street (it runs along +Y; the last door, number 28, is on the right at y = LAST), x = 1000 the hall where the lion sleeps, x = 2000 my room and the hallway behind its door. Metres.
Red belongs to people: ribbons, paper, lanterns, my hood, the drum. The one without shoes has none, not even its tongue."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3
from mathutils.bvhtree import BVHTree

import barbe as A
import bazyl as BA
import belle as BL
import bengal as B
import birch as BI
import biscuit as BC
import breizh as BZ
import car as K
import detail as D
import eire as E
import fuente as FU
import gott as GT
import gumnut as GN
import hag as H
import marche as MC
import nianbeat as NB
import ruban as RU
import salar as SA
import soot as SO
import station as Q
import umi as U
import varde as VD
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
HX, RX = 1000.0, 2000.0
WALL, LAST = 3.60, 13.0                                         # the fronts stand at x = -WALL and +WALL; the last door
GOLD, OCHRE, WHITE, TEAL, INK, RED, BLUE, LEAF = (np.array(q) for q in ((0.820, 0.430, 0.050), (0.520, 0.215, 0.028), (0.800, 0.740, 0.610), (0.020, 0.270, 0.260), (0.016, 0.014, 0.018), (0.620, 0.026, 0.016), (0.020, 0.075, 0.260), (0.120, 0.300, 0.045)))
# the one without shoes: the same lion, after a long time at the bottom of the sea
WILD, WILDD, BONE, DEEP, SLATE = (np.array(q) for q in ((0.560, 0.330, 0.085), (0.250, 0.130, 0.036), (0.560, 0.500, 0.390), (0.016, 0.075, 0.095), (0.030, 0.050, 0.085)))


# ---------------------------------------------------------------- blades of hair, all at once
def _uni(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


def _tint(me, col):
    at = me.color_attributes.get("tone") or me.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.concatenate([col, np.ones((len(col), 1))], 1).astype(np.float32).ravel())


class Blades:
    """n hairs that grow out of points that may move. L: length; out, along, side: which way (of the normal, the line, across it); fall: how much they hang; tone (n, 3)."""

    def __init__(self, name, m, par, L, out, along, side, fall, tone, w=0.0022, seg=4, seed=1, root=0.45):
        r = np.random.default_rng(seed)
        n = self.n = len(L)
        self.L = np.asarray(L) * r.uniform(0.72, 1.14, n)
        self.dir = np.stack([np.broadcast_to(q, (n,)) for q in (out, along, side)], 1) + r.normal(size=(n, 3)) * np.array((0.10, 0.16, 0.20))
        self.curl = r.normal(size=(n, 3)) * np.array((0.10, 0.16, 0.20))
        self.fall = np.broadcast_to(np.asarray(fall, float), (n,)) * r.uniform(0.7, 1.3, n)
        self.u = np.linspace(0, 1, seg + 1)
        self.w = w * (1 - 0.74 * self.u ** 1.6)[None] * np.clip(self.L / 0.05, 0.6, 1.7)[:, None]
        self.tw = r.uniform(-1, 1, n)[:, None]
        k = seg + 1
        j = np.arange(seg)
        b = np.arange(n)[:, None] * 2 * k
        f = np.stack([b + j, b + j + 1, b + k + j + 1, b + k + j], -1).reshape(-1, 4)
        self.o = E.solid(name, np.zeros((n * 2 * k, 3)), f, m, par)
        c = np.asarray(tone) * r.uniform(0.74, 1.22, n)[:, None]
        c = c[:, None] * (root + (1.10 - root) * self.u ** 0.7)[None, :, None]
        _tint(self.o.data, np.concatenate([c, c], 1).reshape(-1, 3))

    def set(self, P, N, T, wind=0.0, k=1.0):
        """P, N, T (n, 3): where each root is, the way out, the way along. wind: a push along +side."""
        S_ = _uni(np.cross(N, T))
        T = np.cross(S_, N)
        fr = np.stack([N, T, S_], 1)                             # rows
        d = _uni(np.einsum("ni,nij->nj", self.dir, fr))
        c = np.einsum("ni,nij->nj", self.curl, fr)
        u, L = self.u[None, :, None], (self.L * k)[:, None, None]
        c = c + wind * S_ - np.array((0, 0, 1.0)) * self.fall[:, None]
        X = P[:, None] + (d[:, None] * u + c[:, None] * u ** 2) * L
        ln = np.linalg.norm(X[:, -1] - P, axis=1)[:, None, None]  # what hangs does not get longer
        X = P[:, None] + (X - P[:, None]) * np.clip(1.12 * L / (ln + 1e-6), 0, 1)
        side = _uni(S_ + N * self.tw * 0.8)[:, None] * (self.w * k)[..., None]
        v = np.concatenate([X - side, X + side], 1).reshape(-1, 3)
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel()), self.o.data.update()
        return self


class Hide:
    """Cloth or skin on a line that moves, with its hair. prof(a) -> (across, up) for a unit section, a = 0 on top; hairs: list of dicts for Blades with u and a (n,)."""

    def __init__(self, name, skin, fur, nu, a, prof, tone, hairs, closed=False, thick=0.0):
        self.nu, self.a, self.closed = nu, np.asarray(a), closed
        nv = self.nv = len(self.a)
        self.px, self.pz = prof(self.a)
        i = np.arange(nv if closed else nv - 1)
        j = np.arange(nu - 1)[:, None]
        f = np.stack([j * nv + i, j * nv + (i + 1) % nv, (j + 1) * nv + (i + 1) % nv, (j + 1) * nv + i], -1).reshape(-1, 4)
        self.o = E.solid(name, np.zeros((nu * nv, 3)), f, skin, None)
        u_, a_ = np.meshgrid(np.linspace(0, 1, nu), self.a, indexing="ij")
        _tint(self.o.data, tone(u_.ravel(), a_.ravel()))
        if thick:
            self.o.modifiers.new("t", "SOLIDIFY").thickness = thick
        self.h = []
        for q, h in enumerate(hairs):
            h = dict(h)
            u, a = np.clip(h.pop("u"), 0, 1) * (nu - 1.0001), h.pop("a")
            fa = np.interp(a, self.a, np.arange(nv)) if not closed else ((a - self.a[0]) / (2 * PI) % 1.0) * nv
            iu, ia = u.astype(int), np.minimum(fa.astype(int), nv - (1 if closed else 2))
            self.h.append((Blades(f"{name}_f{q}", fur, None, **h), iu, (u - iu)[:, None], ia, (fa - ia)[:, None]))
        self.obs = [self.o] + [q[0].o for q in self.h]
        self.set()

    def set(self, P=None, up=(0, 0, 1), rx=None, rz=None, extra=None, wind=0.0, k=1.0):
        """P (nu, 3) the line; rx, rz (nu,) the section; extra (nu, nv, 3) is added."""
        show(self.obs, P is not None)
        if P is None:
            return
        P = np.asarray(P, float)
        T = _uni(np.gradient(P, axis=0))
        up = np.broadcast_to(np.asarray(up, float), P.shape)
        Bn = _uni(up - T * (T * up).sum(1, keepdims=True))
        Sd = np.cross(Bn, T)                                    # to its left when it looks back along the line
        X = P[:, None] + Sd[:, None] * (np.asarray(rx)[:, None] * self.px)[..., None] + Bn[:, None] * (np.asarray(rz)[:, None] * self.pz)[..., None]
        if extra is not None:
            X = X + extra
        self.o.data.vertices.foreach_set("co", X.reshape(-1, 3).astype(np.float32).ravel()), self.o.data.update()
        du = np.gradient(X, axis=0)
        dv = np.roll(X, -1, 1) - np.roll(X, 1, 1) if self.closed else np.gradient(X, axis=1)
        N = _uni(np.cross(dv, du))
        c = (X - P[:, None])
        N = N * np.where((N * c).sum(-1, keepdims=True) < 0, -1, 1)
        T3 = np.broadcast_to(T[:, None], X.shape)
        nv = self.nv
        for bl, iu, fu, ia, fa in self.h:
            jb = (ia + 1) % nv
            g = lambda q: (q[iu, ia] * (1 - fa) + q[iu, jb] * fa) * (1 - fu) + (q[iu + 1, ia] * (1 - fa) + q[iu + 1, jb] * fa) * fu    # noqa: E731
            bl.set(g(X), _uni(g(N)), _uni(g(T3)), wind, k)


def _bend(P, n):
    """n points on a smooth line through P (Catmull-Rom), as an array."""
    P = [np.array(tuple(p), float) for p in P]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    m = len(P) - 3
    t = np.linspace(0, m, n)
    i = np.minimum(t.astype(int), m - 1)
    f = (t - i)[:, None]
    P = np.array(P)
    a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


# ---------------------------------------------------------------- the lion's head
def _art(name):
    q = np.load(BI.ART / f"{name}.npz")
    return q["v"].astype(float) / 1e5 * 2, q["f"], q["c"].astype(float)


def _mesh(name, v, f, m, par, col=None):
    o = E.solid(name, v, f, m, par)
    if col is not None:
        _tint(o.data, col)
    return o


def _wild(c, v):
    """The paint of the other one: the same pattern, but it grew like that. No red in it, and the gloss is gone."""
    lum = c.mean(1, keepdims=True)
    n = GN._wave(v, 26, 3)[:, None]
    gold = np.clip((c[:, :1] - c[:, 2:3]) * 1.7, 0, 1) * (c[:, 1:2] < c[:, :1])
    q = c * np.array((0.34, 0.42, 0.44)) * (0.75 + 0.5 * n) + lum * 0.05
    q = q * (1 - gold) + (WILD * (0.72 + 0.35 * n) + WILDD * 0.4) * gold
    white = np.clip((lum - 0.55) * 4, 0, 1)
    q = q * (1 - white) + BONE * (0.62 + 0.45 * n) * white
    return np.clip(q, 0.004, 1)


class Head:
    """The head on its own. wild: no paint, no ribbons, teeth. set(M, jaw 0..1, lids (left, right) 1 open, ear (l, r), gaze (h, v), wag)."""
    EYE = V3((0.158, -0.300, 0.092))
    HINGE = V3((0, 0.020, -0.115))

    def __init__(self, m, name, wild=False):
        self.wild, self.m, self.nm = wild, m, name
        r = np.random.default_rng(12 if wild else 11)
        e = self.root = H.empty(name + "_head")
        j = self.j = H.empty(name + "_jaw", e, tuple(self.HINGE))
        skin, fur = m["ti_hide" if wild else "ti_lacq"], m["ti_furw" if wild else "ti_fur"]
        v, f, c = _art("lionhead")
        c = _wild(c, v) if wild else c
        inside = (v[:, 2] < 0.02) & (np.sqrt((v[:, 0] / 0.27) ** 2 + ((v[:, 1] + 0.14) / 0.262) ** 2) < 0.93)
        inside |= (v[:, 1] > 0.0) & (np.sqrt(v[:, 0] ** 2 + (v[:, 2] - 0.06) ** 2) < 0.262) & (v[:, 1] < 0.236)
        c[inside] = (0.020, 0.030, 0.040) if wild else (0.300, 0.030, 0.022)
        self.skull = _mesh(name + "_skull", v, f, skin, e, c)
        self.tree = BVHTree.FromPolygons([tuple(q) for q in v], [tuple(int(i) for i in q) for q in f])
        v2, f2, c2 = _art("lionjaw")
        c2 = _wild(c2, v2) if wild else c2
        rr = np.sqrt((v2[:, 0] / 0.268) ** 2 + ((v2[:, 1] + 0.140) / 0.250) ** 2)
        c2[(rr < 0.90) & (v2[:, 2] > -0.245)] = (0.020, 0.030, 0.040) if wild else (0.300, 0.030, 0.022)
        _mesh(name + "_jawm", v2 - np.array(tuple(self.HINGE)), f2, skin, j, c2)
        self.jtree = BVHTree.FromPolygons([tuple(q) for q in v2], [tuple(int(i) for i in q) for q in f2])
        self._eyes(m, e, name, wild)
        self._trims(m, e, j, name, wild, r, fur)
        self._ears(m, e, name, wild, r, fur)
        if wild:
            self._teeth(m, e, j, name, r)
        else:
            self._silk(m, e, j, name, r, fur)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    # -- where the skin is
    def on(self, p, d=None, lift=0.0, tree=None):
        """The point of the skin that lies in the direction p from the middle of the head (or from far away along d), and the way out of it."""
        o = V3((0, -0.02, 0.10))
        p = V3(p)
        d = (p - o).normalized() if d is None else -V3(d).normalized()
        a, n, *_ = (tree or self.tree).ray_cast(o + d * 1.2 if tree is None else p + d * 0.6, -d)
        if a is None:
            a, n, *_ = (tree or self.tree).find_nearest(p)
        n = n if n.dot(d) > 0 else -n
        return np.array(tuple(a + n * lift)), np.array(tuple(n))

    def _strip(self, P, n, r, spread, tree=None):
        """n roots along the line P (points near the skin), a little to both sides of it: roots, normals, the way along."""
        L = _bend(P, 240)
        k = r.uniform(0, 239, n)
        i = np.minimum(k.astype(int), 238)
        p = L[i] * (1 - (k - i))[:, None] + L[i + 1] * (k - i)[:, None]
        t = _uni(L[i + 1] - L[i])
        X, N = [], []
        for a in p + r.normal(size=(n, 3)) * spread:
            q, w, *_ = (tree or self.tree).find_nearest(V3(a))
            X.append(tuple(q)), N.append(tuple(w))
        X, N = np.array(X), np.array(N)
        c = np.array((0, -0.02, 0.05 if tree is None else -0.10))
        N = N * np.where(((X - c) * N).sum(1) < 0, -1, 1)[:, None]
        return X, _uni(N), t

    def _tuft(self, name, m, par, X, N, T, L, out, along, side, fall, tone, off=None, **k):
        if off is not None:
            X = X - np.array(tuple(off))
        Blades(name, m, par, L, out, along, side, fall, tone, **k).set(X, N, T)

    def _eyes(self, m, e, name, wild):
        self.eyes, self.lids = [], []
        nu, nv = 72, 60
        th, ph = np.meshgrid(np.linspace(0, PI, nv), np.linspace(0, 2 * PI, nu, endpoint=False), indexing="ij")
        d = np.stack([np.sin(th) * np.cos(ph), -np.cos(th), np.sin(th) * np.sin(ph)], -1).reshape(-1, 3)
        t, p = th.ravel(), ph.ravel()
        F = [(a * nu + b, a * nu + (b + 1) % nu, (a + 1) * nu + (b + 1) % nu, (a + 1) * nu + b) for a in range(nv - 1) for b in range(nu)]
        st = lambda q, w=0.02: 1 / (1 + np.exp(-np.clip(q / w * 2.2, -30, 30)))    # noqa: E731
        c = np.tile(np.array((0.80, 0.77, 0.68)) if not wild else np.array((0.52, 0.47, 0.36)), (len(t), 1))

        def lay(col, k):
            nonlocal c
            c = c * (1 - k[:, None]) + np.asarray(col) * k[:, None]
        if wild:                                                # wet, amber, far too big
            ray = 0.5 + 0.5 * np.sin(p * 46 + 5 * np.sin(p * 7)) * np.sin(t * 60)
            lay((0.30, 0.060, 0.030), st(np.sin(p * 9 + 6 * t + 2 * np.sin(p * 4)) - 0.93, 0.06) * st(t - 0.86) * 0.0)
            lay((0.010, 0.014, 0.012), st(0.80 - t)), lay(np.array((0.480, 0.270, 0.030)), st(0.745 - t))
            lay((0.190, 0.110, 0.016), st(0.745 - t) * ray * 0.75), lay((0.640, 0.430, 0.070), st(0.50 - t, 0.06) * 0.7)
            lay((0.003, 0.004, 0.005), st(0.40 - t, 0.012))
        else:                                                   # painted
            lay(INK, st(0.70 - t)), lay(LEAF, st(0.655 - t)), lay(INK, st(0.50 - t)), lay((0.80, 0.77, 0.68), st(0.0) * np.exp(-((t - 0.24) / 0.055) ** 2) * (np.cos(p - 2.2) > 0.55))
        for s in (-1, 1):
            q = H.empty(f"{name}_eye", e, (s * self.EYE.x, self.EYE.y, self.EYE.z))
            _mesh(f"{name}_ball", d * 0.0875, F, m["ti_wet" if wild else "ti_lacq"], q, c)
            self.eyes.append(q)
            g = H.empty(f"{name}_lid", e, (s * self.EYE.x, self.EYE.y, self.EYE.z))
            na, nb = 40, 48
            R, lo, hi = 0.0935, -0.98, 1.12                     # a visor that swings down over it
            A_, B_ = np.meshgrid(np.linspace(lo, hi, na), np.linspace(-1.44, 1.44, nb), indexing="ij")
            P = np.stack([np.sin(B_), -np.cos(B_) * np.cos(A_), np.cos(B_) * np.sin(A_)], -1).reshape(-1, 3) * R
            fc = [(i * nb + k, i * nb + k + 1, (i + 1) * nb + k + 1, (i + 1) * nb + k) for i in range(na - 1) for k in range(nb - 1)]
            a_ = A_.ravel()
            col = np.tile(WILD * 0.75 if wild else GOLD, (len(P), 1))
            k_ = st(lo + 0.34 - a_, 0.03)[:, None]
            col = col * (1 - k_) + (BONE if wild else WHITE) * k_
            k_ = st(lo + 0.16 - a_, 0.03)[:, None]
            col = col * (1 - k_) + (SLATE if wild else TEAL) * k_
            o = _mesh(f"{name}_lidm", P, fc, m["ti_hide" if wild else "ti_lacq"], g, col)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
            r = np.random.default_rng(4 + s)
            n = 420                                             # lashes of white fur
            b = r.uniform(-1.30, 1.30, n)
            al = np.full(n, lo + 0.02) + r.uniform(0, 0.10, n)
            X = np.stack([np.sin(b), -np.cos(b) * np.cos(al), np.cos(b) * np.sin(al)], 1) * R
            T = np.stack([np.cos(b), np.sin(b) * np.cos(al), 0 * b], 1)
            self._tuft(f"{name}_lash", m["ti_furw" if wild else "ti_fur"], g, X, _uni(X), _uni(T), np.full(n, 0.030 if wild else 0.026), 0.9, 0.05 * np.sign(b), -0.55, 0.2, np.tile(BONE if wild else WHITE, (n, 1)), w=0.0013, seed=9 + s)
            self.lids.append(g)

    def _trims(self, m, e, j, name, wild, r, fur):
        big = 1.35 if wild else 1.0
        w1, w2, w3, dk = (BONE, WILD, WILDD, DEEP) if wild else (WHITE, GOLD, OCHRE, TEAL)
        for s in (-1, 1):                                       # the brows
            P = [(s * 0.046, -0.335, 0.176), (s * 0.115, -0.352, 0.232), (s * 0.200, -0.318, 0.252), (s * 0.300, -0.225, 0.196)]
            n = 1500
            X, N, T = self._strip(P, n, r, 0.010)
            T = T * s
            tn = np.where(r.random(n)[:, None] < 0.75, w1, dk)
            self._tuft(name + "_brow", fur, e, X, N, _uni(T), np.full(n, 0.062 * big) * (0.7 + 0.6 * r.random(n)), 0.75, 0.55 * s, 0.55 * s, 0.30, tn, w=0.0017, seed=20 + s)
            P = [(s * 0.225, -0.300, -0.065), (s * 0.330, -0.175, -0.075), (s * 0.345, -0.02, -0.055)]      # under the cheeks
            n = 900
            X, N, T = self._strip(P, n, r, 0.012)
            self._tuft(name + "_chk", fur, e, X, N, T * s, np.full(n, 0.085 * big), 0.7, 0.75 * s, 0.0, 0.55, np.where(r.random(n)[:, None] < 0.8, w1, w2), w=0.0019, seed=30 + s)
        a = np.linspace(-1.75, 1.75, 40)                        # the upper lip: a white moustache all along it
        P = np.stack([0.300 * np.sin(a), -0.150 - 0.268 * np.cos(a), -0.100 + 0.030 * np.exp(-(0.300 * np.sin(a) / 0.10) ** 2)], 1)
        n = 2600
        X, N, T = self._strip(P, n, r, 0.006)
        N = _uni(N * np.array((1, 1, 0.3)))
        mid = np.abs(X[:, 0]) < 0.055
        self._tuft(name + "_lip", fur, e, X, N, T, np.where(mid, 0.026, 0.050 * big), 0.85, 0.30 * np.sign(X[:, 0]), 0.15, 0.55, np.tile(w1, (n, 1)), w=0.0016, seed=40)
        a = np.linspace(-1.60, 1.60, 40)                        # the lower one, and the beard
        P = np.stack([0.276 * np.sin(a), -0.140 - 0.258 * np.cos(a), np.full(40, -0.160)], 1)
        n = 2200
        X, N, T = self._strip(P, n, r, 0.008, self.jtree)
        N = _uni(N * np.array((1, 1, 0.2)))
        self._tuft(name + "_jlip", fur, j, X, N, T, np.full(n, 0.048 * big), 0.80, 0.25 * np.sign(X[:, 0]), 0.0, 0.8, np.tile(w1, (n, 1)), self.HINGE, w=0.0016, seed=41)
        P = np.stack([0.200 * np.sin(a), -0.150 - 0.215 * np.cos(a), np.full(40, -0.236)], 1)
        n = 2600
        X, N, T = self._strip(P, n, r, 0.018, self.jtree)
        N = _uni(N * np.array((1, 1, 0.5)) + np.array((0, -0.2, -0.3)))
        k = np.exp(-(X[:, 0] / 0.13) ** 2)
        tn = np.where(r.random(n)[:, None] < 0.60, w1, np.where(r.random(n)[:, None] < 0.5, w2, dk))
        self._tuft(name + "_beard", fur, j, X, N, T, (0.080 + 0.150 * k) * big, 0.55, 0.10 * np.sign(X[:, 0]), 0.0, 1.3, tn, self.HINGE, w=0.0021, seed=42, seg=6)
        a = np.linspace(-2.45, 2.45, 60)                        # the mane, three rows where the head ends
        for i, (y, R, L, cl) in enumerate(((0.085, 0.330, 0.13, w1), (0.150, 0.320, 0.17, w2), (0.212, 0.300, 0.21, w1 if not wild else w3))):
            P = np.stack([R * np.sin(a), np.full(60, y), 0.060 + 0.285 * np.cos(a)], 1)
            n = 3000
            X, N, T = self._strip(P, n, r, 0.014)
            tn = np.where(r.random(n)[:, None] < 0.82, cl, dk if i != 1 else w3)
            back = np.tile((0.0, 1.0, 0.0), (n, 1))
            self._tuft(name + "_mane", fur, e, X, N, back, np.full(n, L * big), 0.62, 0.85, 0.0, 0.55, tn, w=0.0024, seed=50 + i, seg=5)
        n = 700                                                 # round the foot of the horn
        a = r.uniform(0, 2 * PI, n)
        X, N = np.stack([0.062 * np.cos(a), -0.062 + 0.062 * np.sin(a), np.full(n, 0.372)], 1), np.stack([np.cos(a), np.sin(a), np.full(n, 0.35)], 1)
        T = np.stack([-np.sin(a), np.cos(a), 0 * a], 1)
        self._tuft(name + "_hornf", fur, e, X, _uni(N), T, np.full(n, 0.055 * big), 0.9, 0.0, 0.0, 0.35, np.tile(w1, (n, 1)), w=0.0017, seed=61)
        if wild:                                                # fur everywhere on it where the other one has gold paint
            v, f, c = _art("lionhead")
            gold = (c[:, 0] > 0.42) & (c[:, 2] < 0.22) & ((v[:, 1] > -0.16) | (v[:, 2] > 0.30))
            q = np.nonzero(gold & (v[:, 1] < 0.23) & (v[:, 2] > -0.09) & (np.sqrt(v[:, 0] ** 2 + (v[:, 2] - 0.06) ** 2) > 0.27))[0]
            q = r.choice(q, 15000)
            X = v[q] + r.normal(size=(len(q), 3)) * 0.003
            N = _uni(X - np.array((0, 0.02, 0.07)))
            L = 0.030 + 0.035 * np.clip((X[:, 1] + 0.16) / 0.3, 0, 1)
            tn = GN.mix(np.tile(WILD, (len(q), 1)), np.tile(WILDD, (len(q), 1)), 0.5 + 0.6 * GN._wave(X, 18, 8))
            self._tuft(name + "_coat", fur, e, X, N, np.tile((0.0, 1.0, 0.0), (len(q), 1)), L, 0.50, 0.95, 0.0, 0.25, tn, w=0.0017, seed=70, seg=3)

    def _ears(self, m, e, name, wild, r, fur):
        self.ears = []
        for s in (-1, 1):
            g = H.empty(name + "_ear", e, (s * 0.272, 0.010, 0.285))
            nu, nv = 26, 25
            u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing="ij")
            w = 0.082 * np.sin(PI * np.clip(u * 0.86 + 0.13, 0, 1)) ** 0.8 * (1 - 0.25 * u)
            X = np.stack([s * (0.200 * u + 0.012 * v ** 2), w * v, 0.055 * u + 0.030 * (v ** 2) * (1 - 0.5 * u) - 0.045 * u ** 2], -1)
            fc = [(i * nv + k, i * nv + k + 1, (i + 1) * nv + k + 1, (i + 1) * nv + k) for i in range(nu - 1) for k in range(nv - 1)]
            c0, c1 = (np.array((0.060, 0.085, 0.100)), WILDD) if wild else (LEAF * 0.8, GOLD)
            kk = (np.clip(1.15 - np.abs(v) * 1.5, 0, 1) * np.clip(1.2 - u, 0, 1)).ravel()[:, None]
            o = _mesh(name + "_earm", X.reshape(-1, 3), fc, m["ti_hide" if wild else "ti_cloth"], g, c1 * (1 - kk) + c0 * kk)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
            n = 900
            t = r.uniform(-1, 1, n)                              # its edge
            uu = 1 - np.abs(t) ** 1.6
            vv = np.sign(t) * np.where(np.abs(t) > 0.02, 1.0, 0.0)
            ww = 0.082 * np.sin(PI * np.clip(uu * 0.86 + 0.13, 0, 1)) ** 0.8 * (1 - 0.25 * uu)
            P = np.stack([s * (0.200 * uu + 0.012), ww * vv, 0.055 * uu + 0.030 * (1 - 0.5 * uu) - 0.045 * uu ** 2], 1)
            N = _uni(np.stack([s * (uu - 0.35), vv * 0.9, 0.15 + 0 * uu], 1))
            self._tuft(name + "_earf", fur, g, P, N, np.tile((0.0, 0.0, 1.0), (n, 1)), np.full(n, 0.060 if wild else 0.042), 0.9, 0.15, 0.0, 0.35, np.tile(BONE if wild else WHITE, (n, 1)), w=0.0016, seed=80 + s)
            self.ears.append(g)

    def _teeth(self, m, e, j, name, r):
        """Broad ones for grinding all round, four long ones in front; and what lies between them is blue."""
        for up in (True, False):
            par, z0, sg = (e, -0.112, -1) if up else (j, -0.150 - self.HINGE.z, 1)
            off = V3((0, 0, 0)) if up else self.HINGE
            for a in np.linspace(-1.42, 1.42, 23):
                x, y = 0.262 * S(a), -0.150 - 0.232 * C(a)
                dog = 0.25 < abs(a) < 0.42 if up else 0.38 < abs(a) < 0.55
                L, w = (0.074, 0.0135) if dog else (0.024 + 0.006 * r.random(), 0.0145)
                rows = []
                for k in range(8):
                    q = k / 7
                    rad = w * ((1 - q ** 2.2) ** 0.5 if dog else (1 - 0.35 * q ** 3)) + 0.0006
                    bend = -0.012 * q * q if dog else 0
                    rows.append([(rad * C(b) + bend * S(a) * -1, (rad * (0.9 if dog else 0.62)) * S(b) + bend * -C(a) * -1, sg * L * q) for b in [2 * PI * i / 14 for i in range(14)]])
                o = D.loft(name + "_tooth", rows, m["ti_tooth"], par)
                z = z0 + (0.030 * math.exp(-(x / 0.10) ** 2) if up else 0)
                o.matrix_local = tr((x - off.x, y - off.y, z)) @ rot(a, 4, "Z")
        rows = []
        for i in range(30):                                     # the tongue
            u = i / 29
            c = V3((0, 0.02 - 0.330 * u, -0.030 - 0.045 * S(PI * u * 0.55) + 0.035 * u))
            w, h = 0.120 * (1 - u ** 5) ** 0.5 * (0.8 + 0.2 * S(PI * u)), 0.030 * (1 - u ** 4) ** 0.5
            rows.append([(c.x + w * C(b), c.y, c.z + h * S(b) - 0.012 * math.exp(-(C(b) / 0.16) ** 2) * (S(b) > 0)) for b in [2 * PI * k / 30 for k in range(30)]])
        self.tongue = D.loft(name + "_tongue", rows, m["ti_tongw"], j)

    def _silk(self, m, e, j, name, r, fur):
        """What people have given it: a mirror, red pompoms on springs, a ribbon, a red tongue."""
        p, n = self.on((0, -0.40, 0.215))
        M = tr(V3(p) + V3(n) * 0.012) @ V3(n).to_track_quat("Z", "Y").to_matrix().to_4x4()
        o = lathe(name + "_mirr", [(0.0001, 0.004), (0.045, 0.003)], m["ti_mirror"], e, (0, 0, 0), 40, False)
        o.matrix_local = M
        B.torus(name + "_mrim", 0.049, 0.010, 0.0, m["ti_brass"], e, 1.0).matrix_local = M
        self.pom = []
        for i, (x, y, z, k) in enumerate(((0, -0.034, 0.590, 1.15), (-0.125, -0.350, 0.300, 1.0), (0.125, -0.350, 0.300, 1.0), (-0.262, -0.262, 0.290, 0.85), (0.262, -0.262, 0.290, 0.85), (0, -0.430, 0.098, 0.7))):
            g = H.empty(name + "_pom", e, (x, y, z))
            q = 900
            d = _uni(r.normal(size=(q, 3)))
            T = _uni(np.cross(d, r.normal(size=(q, 3))))
            Blades(name + "_pomf", fur, g, np.full(q, 0.030 * k), 1.0, 0.0, 0.0, 0.05, np.tile(RED, (q, 1)), w=0.0021, seg=2, seed=90 + i, root=0.30).set(d * 0.007 * k, d, T)
            SA.BY_ball(name + "_pomc", 0.014 * k, m["ti_red"], g, 14, 10)
            if 0 < i < 5:                                       # a spring under it
                b, _ = self.on((x, y, z - 0.09))
                c = V3(b) - V3((x, y, z))
                D.tube(name + "_spr", [c * (1 - t) + V3((0.006 * C(t * 40), 0.006 * S(t * 40), 0)) * S(PI * t) for t in np.linspace(0, 1, 60)], 0.0013, m["ti_brass"], g)
            self.pom.append((g, V3((x, y, z)), i))
        self.bow = H.empty(name + "_bow", e, (0, -0.052, 0.445))      # red silk round the horn
        lathe(name + "_bowr", [(0.050, -0.016), (0.056, -0.012), (0.055, 0.010), (0.047, 0.014)], m["ti_silk"], self.bow, (0, 0, 0), 40, False)
        for s in (-1, 1):
            P = [V3((s * 0.010, -0.052, 0.0)), V3((s * 0.060, -0.085, 0.030)), V3((s * 0.115, -0.080, 0.022)), V3((s * 0.110, -0.075, -0.018)), V3((s * 0.055, -0.080, -0.014)), V3((s * 0.010, -0.054, 0.0))]
            self._band(name + "_loop", D.bez(P, 40), 0.030, m, self.bow)
            P = [V3((s * 0.008, -0.055, 0)), V3((s * 0.040, -0.085, -0.020)), V3((s * 0.070, -0.100, -0.090)), V3((s * 0.105, -0.090, -0.170)), V3((s * 0.120, -0.060, -0.250))]
            self._band(name + "_end", D.bez(P, 40), 0.028, m, self.bow)
        SA.BY_ball(name + "_knot", 0.017, m["ti_silk"], self.bow, 16, 12).location = (0, -0.060, 0)
        rows = [[(0.105 * (1 - u ** 4) ** 0.5 * q, 0.000 - 0.330 * u, 0.012 * S(3 * u) - 0.05 - 0.020 * q * q + 0.05 * u) for q in np.linspace(-1, 1, 15)] for u in np.linspace(0, 1, 24)]
        o = D.loft(name + "_tongue", rows, m["ti_silk"], j, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.008

    def _band(self, name, P, w, m, par):
        rows = []
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            a = t.cross(V3((0, -1, 0.25))).normalized()
            rows.append([tuple(p + a * w * q) for q in np.linspace(-0.5, 0.5, 7)])
        o = D.loft(name, rows, m["ti_silk"], par, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.0015

    def set(self, M=None, jaw=0.0, lids=1.0, ear=0.0, gaze=(0, 0), wag=0.0, tongue=0.0):
        if M is None:
            self.root.matrix_world = FAR
            show(self.obs, False)
            return
        show(self.obs, True)
        self.root.matrix_world = M
        self.j.rotation_euler.x = 0.62 * jaw
        L = lids if isinstance(lids, (tuple, list)) else (lids, lids)
        a = ear if isinstance(ear, (tuple, list)) else (ear, ear)
        for i, s in enumerate((-1, 1)):
            self.eyes[i].rotation_euler = (math.radians(gaze[1]), 0, math.radians(gaze[0]))
            self.lids[i].rotation_euler = (-1.62 * min(1.12, L[i]), 0, 0)
            self.ears[i].rotation_euler = (0, -s * (0.15 + 0.75 * a[i]), s * 0.10)
        if not self.wild:
            for g, p, i in self.pom:                            # springs answer late
                g.location = p + V3((0.012 * S(7 * wag + i), 0.008 * S(9 * wag + 2 * i), 0.010 * S(11 * wag + 3 * i))) * (0 if i == 5 else 1)
            self.bow.rotation_euler = (0.10 * S(5 * wag), 0, 0.06 * S(4 * wag + 1))

    def at(self, p):
        return self.root.matrix_world @ V3(p)


# ---------------------------------------------------------------- shoes, paws
def shoe(m, name, par=None):
    """A canvas shoe, size: a teenager's. The ankle is at (0, 0, 0.09), the toes point to -Y."""
    e = H.empty(name + "_shoe", par)
    out = lambda q, k=1.0: [(k * (0.036 + 0.010 * C(a) ** 2 * (S(a) < 0)) * C(a) * (1 + 0.10 * S(a)), -0.052 + (0.122 * S(a) - 0.0) * k - 0.004, q) for a in [2 * PI * i / 40 for i in range(40)]]    # noqa: E731
    out = lambda q, k=1.0: [(k * C(a) * (0.0400 - 0.0055 * S(a) + 0.004 * S(a) ** 2), -0.050 + k * 0.128 * S(a), q) for a in [2 * PI * i / 40 for i in range(40)]]    # noqa: E731
    D.loft(name + "_sole", [out(0.0, 0.96), out(0.004, 1.0), out(0.020, 1.02), out(0.026, 0.99)], m["ti_sole"], e)
    D.loft(name + "_line", [out(0.0135, 1.028), out(0.0175, 1.028)], m["ti_red"], e)
    rows = []
    for i in range(18):                                         # the upper: a foot that rises to the ankle
        u = i / 17
        z = 0.024 + 0.090 * u
        fr = -0.176 + 0.132 * u ** 0.62 if u < 0.62 else -0.176 + 0.132 * 0.62 ** 0.62 + 0.020 * (u - 0.62)
        bk = 0.076 - 0.018 * u
        w = 0.0395 - 0.004 * u
        rows.append([(w * C(a), (fr + bk) / 2 + (bk - fr) / 2 * S(a), z + 0.012 * u * max(0.0, S(a))) for a in [2 * PI * k / 40 for k in range(40)]])
    D.loft(name + "_up", rows, m["ti_canvas"], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
    for i in range(5):                                          # laces
        u = 0.18 + 0.10 * i
        y, z = -0.176 + 0.132 * u ** 0.62 - 0.003, 0.026 + 0.090 * u
        D.tube(name + "_lace", [V3((-0.018, y + 0.006, z)), V3((0, y, z + 0.004)), V3((0.018, y + 0.006, z))], 0.0030, m["ti_sole"], e)
    lathe(name + "_sock", [(0.031, 0.085), (0.034, 0.100), (0.034, 0.150)], m["ti_sole"], e, (0, 0.010, 0), 24, False)
    return e


def paw(m, name, par=None, s=1):
    """No shoe. A paw as wide as a plate: four toes, four claws, fur down to the floor. Ankle at (0, 0, 0.11), toes to -Y."""
    e = H.empty(name + "_paw", par)
    toes = [(-0.076, -0.060, -0.10), (-0.028, -0.092, -0.03), (0.028, -0.092, 0.03), (0.076, -0.060, 0.10)]
    balls = [((0, 0.020, 0.062), (0.090, 0.110, 0.066)), ((0, 0.010, 0.120), (0.070, 0.070, 0.070))] + [((x, y, 0.040), (0.036, 0.060, 0.040)) for x, y, _ in toes]
    tone = lambda P, N: GN.mix(np.tile(WILD, (len(P), 1)), np.tile(BONE, (len(P), 1)), np.clip((0.055 - P[:, 2]) / 0.03, 0, 1) * 0.85)    # noqa: E731
    me = GN.pelt(name + "_pelt", balls, 9000, m["ti_furw"], lambda P, N: 0.016 + 0.028 * np.clip((P[:, 2] - 0.03) / 0.09, 0, 1), lambda P, N: np.array((0.0, -0.45, -1.0)), tone, 5 + int(s), 0.55, 0.5, 0.0017)
    o = bpy.data.objects.new(name + "_pelt", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = e
    for x, y, a in toes:                                        # claws
        c = [V3((0, 0, 0)), V3((0, -0.024, 0.006)), V3((0, -0.048, -0.002)), V3((0, -0.066, -0.022)), V3((0, -0.074, -0.044))]
        P = D.bez(c, 18)
        rows = []
        for i, p in enumerate(P):
            t = (P[min(i + 1, 18)] - P[max(i - 1, 0)]).normalized()
            n = t.cross(V3((1, 0, 0))).normalized()
            q = 0.0125 * (1 - (i / 18) ** 1.7) + 0.0004
            rows.append([tuple(p + V3((1, 0, 0)) * (q * 0.72 * C(b)) + n * (q * S(b))) for b in [2 * PI * k / 16 for k in range(16)]])
        q = D.loft(name + "_claw", rows, m["ti_claw"], e)
        q.matrix_local = tr((x, y - 0.046, 0.046)) @ rot(-a * 1.6, 4, "Z")
    return e


# ---------------------------------------------------------------- the whole of it
def _arch(a):
    b = np.abs(a)
    h = np.maximum(0, b - PI / 2)
    return np.where(b < PI / 2, np.sin(a), np.sign(a) * (1 + 0.05 * h)), np.where(b < PI / 2, np.cos(a), -h)


def _ring(a):
    return np.sin(a), np.cos(a)


HEM = PI / 2 + 1.72


class Lion:
    """The lion. wild=False: two cousins under a cloth, four canvas shoes. wild=True: nobody. It looks to -Y, its feet stand at z = 0."""
    NU = 104

    def __init__(self, m, name, wild=False):
        self.wild, self.m = wild, m
        self.h = Head(m, name, wild)
        r = np.random.default_rng(31 + wild)
        fur, skin = m["ti_furw" if wild else "ti_fur"], m["ti_hide" if wild else "ti_cloth"]
        BAND = np.array((0.045, 0.185, 0.325, 0.465, 0.605, 0.745, 0.885))

        def tone(u, a):
            """The cloth: gold with scales, a blue ridge, a green border."""
            v = 0.5 + 0.5 * np.sin(u * 150) * np.sin(a * 11)
            b, d = np.abs(a), np.abs((u - 0.045) / 0.14 % 1.0 - 0.5)
            if wild:
                c = np.tile(WILDD * 0.7, (len(u), 1))
                return GN.mix(c, np.tile(DEEP, (len(u), 1)), np.clip(1.4 - b * 2.2, 0, 1))
            c = np.tile(GOLD, (len(u), 1)) * (0.72 + 0.36 * v[:, None])
            c = GN.mix(c, np.tile(BLUE, (len(u), 1)), (np.clip((0.62 - b - 1.0 * (0.5 - d)) * 14, 0, 1)))
            c = GN.mix(c, np.tile(WHITE, (len(u), 1)), np.clip(1 - np.abs(0.62 - b - 1.0 * (0.5 - d)) * 26, 0, 1))
            c = GN.mix(c, np.tile(TEAL, (len(u), 1)), np.clip((b - HEM + 0.42) * 30, 0, 1))
            c = GN.mix(c, np.tile(WHITE, (len(u), 1)), np.clip(1 - np.abs(b - HEM + 0.42) * 26, 0, 1))
            return c
        hairs = []
        if wild:
            n = 21000
            u, a = r.uniform(0, 1, n), r.uniform(-HEM, HEM, n)
            d = np.min(np.abs(u[:, None] - BAND[None]), 1)
            tn = GN.mix(np.tile(WILD, (n, 1)), np.tile(WILDD, (n, 1)), 0.45 + 0.7 * np.sin(u * 40 + 3 * np.sin(a * 5)))
            tn = GN.mix(tn, np.tile(BONE, (n, 1)), np.clip(1.5 - d / 0.016, 0, 1) * 0.9)
            tn = GN.mix(tn, np.tile(DEEP, (n, 1)), np.clip(1.6 - np.abs(a) * 4.0, 0, 1))
            hairs.append(dict(u=u, a=a, L=0.085 + 0.055 * np.clip(np.abs(a) - 1.2, 0, 1.6) + 0.05 * (np.abs(a) < 0.3), out=0.45, along=0.80, side=0.0, fall=0.75, tone=tn, w=0.0034, seg=4, seed=5))
        else:
            for i, b in enumerate(BAND):
                n = 1500
                w = WHITE if i % 2 == 0 else (0.80, 0.33, 0.02)
                hairs.append(dict(u=b + r.normal(size=n) * 0.0035, a=r.uniform(-HEM, HEM, n), L=np.full(n, 0.075), out=0.80, along=0.55, side=0.0, fall=0.55, tone=np.tile(w, (n, 1)), w=0.0024, seg=3, seed=7 + i))
        n = 3600
        sg = r.choice((-1, 1), n)                               # the hem
        hairs.append(dict(u=r.uniform(0, 1, n), a=sg * (HEM - 0.01 - 0.10 * r.random(n)), L=np.full(n, 0.20 if wild else 0.095), out=0.25, along=0.10, side=0.0, fall=1.5, tone=np.where(r.random(n)[:, None] < 0.7, BONE if wild else WHITE, WILDD if wild else GOLD), w=0.0032, seg=4, seed=20))
        self.b = Hide(name + "_body", skin, fur, self.NU, np.linspace(-HEM, HEM, 61), _arch, tone, hairs, thick=0.004)
        self.legs, self.feet = [], []
        for i in range(4):
            lt = lambda u, a: np.tile(WILDD * 0.8 if wild else GOLD * 0.92, (len(u), 1)) * (0.9 + 0.1 * np.sin(a * 6)[:, None])    # noqa: E731
            if wild:
                n = 3200
                u = r.uniform(0.02, 1, n)
                hs = [dict(u=u, a=r.uniform(-PI, PI, n), L=0.080 - 0.030 * u, out=0.45, along=0.75, side=0.0, fall=0.6, tone=GN.mix(np.tile(WILD, (n, 1)), np.tile(WILDD, (n, 1)), 0.5 + 0.7 * np.sin(u * 30 + i)), w=0.0028, seg=3, seed=40 + i)]
            else:
                hs = []
                for q, b in enumerate((0.42, 0.58, 0.74, 0.90)):    # fringes round the shins
                    n = 620
                    hs.append(dict(u=b + r.normal(size=n) * 0.006, a=r.uniform(-PI, PI, n), L=np.full(n, 0.070), out=0.65, along=0.75, side=0.0, fall=0.8, tone=np.tile((WHITE, TEAL, WHITE, GOLD)[q], (n, 1)), w=0.0026, seg=3, seed=50 + 5 * i + q))
            a = np.linspace(-PI, PI, 22, endpoint=False)
            self.legs.append(Hide(f"{name}_leg{i}", skin, fur, 26, a, _ring, lt, hs, closed=True))
            self.feet.append(paw(m, f"{name}_{i}", None, i) if wild else shoe(m, f"{name}_{i}"))
        n = 900                                                 # a tail like a brush
        u = r.uniform(0.0, 1, n)
        cols = (BONE, WILDD, DEEP) if wild else (WHITE, GOLD, TEAL)
        self.t = Hide(name + "_tail", skin, fur, 20, np.linspace(-PI, PI, 12, endpoint=False), _ring, lambda u, a: np.tile(cols[1], (len(u), 1)), [dict(u=u, a=r.uniform(-PI, PI, n), L=0.05 + 0.11 * u ** 2, out=0.50, along=0.85, side=0.0, fall=0.4, tone=np.where(r.random(n)[:, None] < 0.6, cols[0], np.where(r.random(n)[:, None] < 0.5, cols[1], cols[2])), w=0.0030, seg=4, seed=71)], closed=True)
        self.obs = self.h.obs + self.b.obs + self.t.obs + [o for q in self.legs for o in q.obs] + [o for q in self.feet for o in fam(q) if o.type != "EMPTY"]
        self.set()

    def objs(self):
        return self.obs

    def hide(self):
        self.set()

    def set(self, M=None, b=0.0, e=1.0, at=None, look=(0, 0, 0), jaw=None, lids=None, ear=None, gaze=(0, 0), rump=None, feet=None, wag=0.0, legs=True, sway=1.0, step=True, tail=0.0, path=None, cyc=4.0, low=0.0, gulp=None, hips=None):
        """M: where it stands. b: the beat it has reached. e: how much it dances (0 stands still). at: the head (own metres); look: head yaw, nod, tilt; rump: (x, y, z); feet: four (x, y, z, pitch) or None. path(b) -> M at another beat: the feet then stand where they came down. cyc: beats between two steps of one foot. low: it goes down in front. gulp: 0..1, how far down a lump has got. hips: where the four legs begin, if not there (None: there)."""
        if M is None:
            self.h.set(), self.b.set(), self.t.set()
            for q in self.legs:
                q.set()
            for q in self.feet:
                q.matrix_world = FAR
                show(fam(q), False)
            return
        w = self.wild
        k = M.to_scale().x
        c2, s1 = C(2 * PI * b), S(PI * b / 2)
        z0 = 1.02 if w else 1.24
        at = V3(at if at is not None else (0.0, -0.34, z0))
        at = at + V3((0.075 * s1, 0.035 * S(PI * b + 0.8), -0.050 * c2)) * e
        ya, no, ti = look
        ya, no, ti = ya + 0.30 * S(PI * b / 2 + 0.4) * e, no + 0.13 * S(2 * PI * b + 0.6) * e, ti + 0.17 * C(PI * b / 2) * e
        Hm = tr(at) @ rot(ya, 4, "Z") @ rot(no, 4, "X") @ rot(ti, 4, "Y")
        bl = 1.0
        if e > 0.3:
            x = (b + 0.35) % 4.0
            bl = 1 - max(0.0, 1 - abs(x - 1.75) / 0.30)
        if lids is not None:
            bl = lids if isinstance(lids, (tuple, list)) else min(bl, lids)
        jw = (0.22 + 0.20 * C(2 * PI * b + 0.5)) * e if jaw is None else jaw
        er = (0.5 * e * max(0, S(2 * PI * b)), 0.5 * e * max(0, S(2 * PI * b + PI))) if ear is None else ear
        self.h.set(M @ Hm, jw, bl, er, gaze, b * 0.9 + wag)
        # the line of its back
        rp = V3(rump if rump is not None else (0, 1.62, 0.86 if w else 0.96))
        rp = rp + V3((-0.10 * S(PI * b / 2 - 0.9), 0, 0.035 * C(2 * PI * b + 1.0))) * e
        nk = Hm @ V3((0, 0.060, 0.045))
        nb = Hm @ V3((0, 0.300, 0.000))
        md = nb.lerp(rp, 0.48) + V3((0.060 * S(PI * b / 2 + 2.2) * e, 0, 0.035 + 0.030 * e * C(2 * PI * b + 2.4)))
        en = rp + V3((0, 0.30, -0.12))
        P = _bend([nk, nb, md, rp, en], self.NU)
        u = np.linspace(0, 1, self.NU)
        rx = np.interp(u, (0, 0.10, 0.30, 0.55, 0.80, 1), (0.270, 0.290, 0.300, 0.285, 0.290, 0.250) if w else (0.260, 0.275, 0.290, 0.285, 0.285, 0.240))
        en_ = np.clip((u - 0.80) / 0.20, 0, 1)
        rx = rx * np.sqrt(np.clip(1 - en_ ** 2.6, 0, 1)) + 0.004
        rz = np.interp(u, (0, 0.10, 0.5, 0.82, 1), (0.255, 0.270, 0.280, 0.285, 0.235))
        if gulp is not None:
            q = np.exp(-((u - (0.02 + 0.50 * gulp)) / 0.045) ** 2)
            rx, rz = rx * (1 + 0.42 * q), rz * (1 + 0.55 * q)
        # cloth that hangs, and swings
        a = self.b.a[None]
        hg = np.clip((np.abs(a) - PI / 2) / (HEM - PI / 2), 0, 1)
        ex = np.zeros((self.NU, self.b.nv, 3))
        ph = 2 * PI * (2.2 * u[:, None] - 0.5 * b)
        fold = 0.020 * np.sin(2 * PI * 9 * u[:, None] + 1.5 * np.sin(5 * u[:, None]) + (a > 0)) * hg
        ex[..., 0] = np.sign(a) * (fold + sway * 0.030 * (0.25 + e) * np.sin(ph + (a > 0) * 1.3) * hg ** 1.5 - 0.055 * hg)
        ex[..., 2] = 0.018 * e * np.abs(np.sin(PI * b + 7 * u[:, None])) * hg
        Mn = np.array(M)
        R3, p3 = Mn[:3, :3], Mn[:3, 3]
        up = np.broadcast_to(np.array((0, 0, 1.0)), P.shape).copy()
        hu = np.array(tuple(Hm.to_3x3() @ V3((0, 0, 1))))
        kk = np.clip(1 - u / 0.22, 0, 1)[:, None]
        up = up * (1 - kk) + hu * kk
        if True:
            self.b.set(P @ R3.T + p3, up @ R3.T, rx * k, rz * k, ex @ R3.T, 0.10 * S(2 * PI * b) * e, k)
            ta = tail + 0.5 * S(PI * b) * e
            q = en + V3((0, -0.10, rz[-1] + 0.02))
            Tp = _bend([q + V3((0, -0.04, -0.05)), q + V3((0, 0.06, 0.06)), q + V3((0.10 * S(ta), 0.12, 0.17)), q + V3((0.24 * S(ta), 0.14, 0.27))], 20)
            self.t.set(Tp @ R3.T + p3, (0, 1, 0.2), np.linspace(0.030, 0.012, 20) * k, np.linspace(0.030, 0.012, 20) * k, None, 0.0, k)
        # legs: they step on the beat, one after another
        land = (0, 2, 3, 1) if cyc > 2 else (0, 1, 1, 0)
        Mi = M.inverted()
        for i in range(4):
            if not legs:
                self.legs[i].set(), show(fam(self.feet[i]), False)
                self.feet[i].matrix_world = FAR
                continue
            sd = (-1, 1, -1, 1)[i]
            hip = (V3((sd * 0.155, at.y + 0.42, 0.72 - low)) if i < 2 else V3((rp.x + sd * 0.150, rp.y - 0.08, 0.70))) if w else (V3((at.x * 0.6 + sd * 0.105, at.y + 0.40, 0.86 - low)) if i < 2 else V3((rp.x + sd * 0.105, rp.y - 0.10, 0.84)))
            if hips is not None and hips[i] is not None:
                hip = V3(hips[i])
            if feet is not None and feet[i] is not None:
                x, y, z, pi_ = feet[i]
                ft = V3((x, y, z))
            else:
                sw = 0.86 if cyc > 2 else 0.80
                x = (land[i] - b) % cyc                          # beats until it comes down
                up_ = S(PI * (1 - x / sw)) if x < sw and step else 0.0
                y0 = (at.y + 0.26 if i < 2 else rp.y + 0.02) if w else hip.y + 0.01
                ft = V3((sd * (0.190 if w else 0.135), y0 - 0.05 * up_ * e, 0.165 * up_ * e))
                pi_ = -0.35 * up_ * e
                if path is not None:
                    f_ = lambda q: Mi @ (path(q) @ V3((ft.x, y0, 0)))    # noqa: E731
                    nx = b + x                                  # when it lands; it stands there until nx + cyc - sw
                    n_ = f_(nx + (cyc - sw) / 2)
                    o_ = f_(nx - cyc + (cyc - sw) / 2)
                    q = o_.lerp(n_, sm(1 - x / sw)) if x < sw else o_
                    ft = V3((q.x, q.y, q.z + ft.z))
            Fm = tr(ft) @ rot(-pi_, 4, "X")
            an = Fm @ V3((0, 0.012 if not w else 0.02, 0.100))
            dl = an - hip
            LL = 0.400 if w else 0.430
            h_ = math.sqrt(max(0.0008, LL * LL - (dl.length / 2) ** 2)) if dl.length < 2 * LL else 0.02
            po = V3((0, 1 if (w and i < 2) else -1, 0))
            po = (po - dl * (po.dot(dl) / dl.length_squared)).normalized()
            kn = hip.lerp(an, 0.5) + po * h_
            Lp = _bend([hip, kn, an], 26)
            r_ = np.interp(np.linspace(0, 1, 26), (0, 0.25, 0.55, 0.85, 1), (0.130, 0.105, 0.080, 0.068, 0.070) if w else (0.105, 0.098, 0.088, 0.074, 0.062))
            self.legs[i].set(Lp @ R3.T + p3, tuple(M.to_3x3() @ V3((0, -1, 0.0)) / k), r_ * k, r_ * k, None, 0.0, k)
            show(fam(self.feet[i]), True)
            self.feet[i].matrix_world = M @ Fm


# ---------------------------------------------------------------- what things are made of
def mats():
    m = BC.mats()
    n, g = D.mat, Q.gloss
    for k, v in MC.city_mats({}).items():
        m.setdefault(k, v)
    m["ti_lacq"] = g(GN.tonemat("ti_lacq", 0.24, 0.5), 0.24, 0.5)
    m["ti_cloth"], m["ti_hide"] = GN.tonemat("ti_cloth", 0.62, 0.35), GN.tonemat("ti_hide", 0.55, 0.35)
    m["ti_fur"], m["ti_furw"] = GN.furmat("ti_fur", 0.35), GN.furmat("ti_furw", 0.15)
    w = m["ti_wet"] = GN.tonemat("ti_wet", 0.10, 0.5)
    p = w.node_tree.nodes["Principled BSDF"]
    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 1.0, 0.02
    m["ti_mirror"] = BI._metal(n("ti_mirror", (0.850, 0.860, 0.880), 0.04), 1.0)
    m["ti_brass"] = BI._metal(n("ti_brass", (0.700, 0.470, 0.150), 0.28, (0.560, 0.360, 0.110), 40, 0.05), 1.0)
    m["ti_red"], m["ti_silk"] = n("ti_red", tuple(RED), 0.6), g(n("ti_silk", (0.600, 0.022, 0.014), 0.35, (0.480, 0.014, 0.010), 9, 0.1), 0.34, 0.5)
    m["ti_sole"], m["ti_canvas"] = n("ti_sole", (0.720, 0.700, 0.650), 0.7), n("ti_canvas", (0.030, 0.034, 0.045), 0.9, (0.022, 0.026, 0.036), 380, 0.4)
    m["ti_claw"] = g(n("ti_claw", (0.030, 0.028, 0.030), 0.2, (0.075, 0.066, 0.058), 40, 0.1), 0.16, 0.6)
    m["ti_tooth"], m["ti_tongw"] = g(n("ti_tooth", (0.560, 0.480, 0.330), 0.25, (0.440, 0.350, 0.210), 60, 0.1), 0.2, 0.5), g(n("ti_tongw", (0.045, 0.060, 0.095), 0.2, (0.030, 0.042, 0.072), 160, 0.6), 0.16, 0.6)
    return m


def setts(name):
    """Worn stone slabs laid like bricks across the street, no two the same grey."""
    m = D.mat(name, (0.2, 0.2, 0.2), 0.8)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, L = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    for k in ("Base Color", "Normal"):
        for q in list(p.inputs[k].links):
            nt.links.remove(q)
    tc, br, no, n2, mx, hs, bm, ad, rr = N("TexCoord"), N("TexBrick"), N("TexNoise"), N("TexNoise"), N("Mix"), N("HueSaturation"), N("Bump"), N("Math"), N("MapRange")
    br.offset, br.squash = 0.5, 1.0
    for k, v in (("Color1", (0.250, 0.235, 0.210, 1)), ("Color2", (0.150, 0.145, 0.140, 1)), ("Mortar", (0.045, 0.040, 0.036, 1)), ("Scale", 1.0), ("Mortar Size", 0.010), ("Mortar Smooth", 0.4), ("Bias", 0.0), ("Brick Width", 0.62), ("Row Height", 0.34)):
        br.inputs[k].default_value = v
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.3, 6
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 38, 4
    rr.inputs["From Min"].default_value, rr.inputs["From Max"].default_value, rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = 0.3, 0.7, 0.72, 1.22
    L(tc.outputs["Object"], br.inputs["Vector"]), L(tc.outputs["Object"], no.inputs["Vector"]), L(tc.outputs["Object"], n2.inputs["Vector"])
    L(no.outputs["Fac"], rr.inputs["Value"]), L(rr.outputs[0], hs.inputs["Value"]), L(br.outputs["Color"], hs.inputs["Color"]), L(hs.outputs[0], p.inputs["Base Color"])
    ad.operation, ad.inputs[2].default_value = "MULTIPLY_ADD", 0.0
    ad.inputs[1].default_value = 0.35
    L(n2.outputs["Fac"], ad.inputs[0]), L(br.outputs["Fac"], ad.inputs[2])
    bm.inputs["Strength"].default_value, bm.inputs["Distance"].default_value, bm.invert = 0.55, 0.006, True
    L(ad.outputs[0], bm.inputs["Height"]), L(bm.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.72
    nt.nodes.remove(mx)
    return m


def moremats(m):
    """The street, the hall, my room, the clothes."""
    n, g = D.mat, Q.gloss
    m["ti_paper"] = VD.printed("ti_paper", "noshoes_paper.jpg")[0]
    m["ti_paper"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.55
    for i, (a, b) in enumerate((((0.560, 0.400, 0.170), (0.480, 0.330, 0.130)), ((0.235, 0.330, 0.250), (0.190, 0.275, 0.205)), ((0.500, 0.245, 0.170), (0.420, 0.195, 0.135)), ((0.200, 0.290, 0.360), (0.160, 0.240, 0.310)))):
        m[f"ti_wall{i}"] = n(f"ti_wall{i}", a, 0.92, b, 3.2, 0.10)
    m["ti_stone"], m["ti_trim"] = n("ti_stone", (0.430, 0.400, 0.340), 0.9, (0.340, 0.315, 0.270), 7, 0.25), n("ti_trim", (0.560, 0.520, 0.430), 0.7, (0.500, 0.460, 0.380), 12, 0.1)
    for i, a in enumerate(((0.030, 0.085, 0.090), (0.070, 0.105, 0.045), (0.110, 0.058, 0.026))):
        m[f"ti_door{i}"] = g(n(f"ti_door{i}", a, 0.45, tuple(0.75 * q for q in a), 9, 0.08), 0.42, 0.4)
    m["ti_pave"] = setts("ti_pave")
    m["ti_kerb"] = n("ti_kerb", (0.300, 0.285, 0.260), 0.9, (0.230, 0.215, 0.195), 6, 0.3)
    m["ti_bits"] = n("ti_bits", (0.500, 0.022, 0.018), 0.8, (0.360, 0.014, 0.012), 30)
    m["ti_lant"], m["_lant"] = V.emit("ti_lant", (1.0, 0.115, 0.040), 0.0)
    p = m["ti_lant"].node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (0.560, 0.020, 0.014, 1), 0.6
    m["ti_gold"] = BI._metal(n("ti_gold", (0.760, 0.500, 0.130), 0.35), 0.8)
    m["ti_tass"] = n("ti_tass", (0.700, 0.420, 0.060), 0.9)
    m["ti_string"] = n("ti_string", (0.100, 0.030, 0.026), 0.9)
    m["ti_glass"] = g(n("ti_glass", (0.040, 0.055, 0.065), 0.08), 0.06, 0.7)
    m["ti_lit"], m["_lit"] = V.emit("ti_lit", (1.0, 0.62, 0.28), 0.0)
    m["_lit"].inputs["Base Color"].default_value = (0.060, 0.062, 0.060, 1)
    m["ti_wood"], m["ti_wood2"] = U._wood("ti_wood", (0.250, 0.130, 0.060), (0.150, 0.075, 0.034), "y", 6.0, 0.12), U._wood("ti_wood2", (0.460, 0.300, 0.150), (0.350, 0.215, 0.100), "z", 7.0, 0.10)
    m["ti_floor"], m["ti_floorh"] = BC.boards("ti_floor", (0.330, 0.180, 0.085), (0.215, 0.112, 0.052), 0.095), BC.boards("ti_floorh", (0.470, 0.290, 0.140), (0.360, 0.210, 0.098), 0.085)
    m["ti_hall"], m["ti_cream"] = VD.stripes("ti_hall", ((0.330, 0.360, 0.300), (0.290, 0.322, 0.268)), 0.11, "Y", 0.04), n("ti_cream", (0.600, 0.545, 0.430), 0.92, (0.560, 0.505, 0.395), 5, 0.05)
    m["ti_room"] = n("ti_room", (0.165, 0.235, 0.290), 0.92, (0.145, 0.212, 0.265), 6, 0.05)
    m["ti_drumr"] = g(n("ti_drumr", (0.480, 0.018, 0.012), 0.2, (0.400, 0.012, 0.009), 20), 0.16, 0.55)
    m["ti_skin_"] = n("ti_skin_", (0.660, 0.560, 0.400), 0.6, (0.560, 0.450, 0.300), 14, 0.08)
    m["ti_stick"] = n("ti_stick", (0.600, 0.400, 0.200), 0.5, (0.500, 0.310, 0.140), 60, 0.08)
    m["ti_raw"] = n("ti_raw", (0.720, 0.530, 0.300), 0.9, (0.620, 0.430, 0.220), 200, 0.5)
    m["ti_strap"] = n("ti_strap", (0.090, 0.055, 0.030), 0.8, (0.070, 0.042, 0.022), 90, 0.3)
    m["ti_hood"], m["ti_hoodd"] = n("ti_hood", (0.440, 0.024, 0.020), 0.95, (0.360, 0.018, 0.015), 300, 0.3), n("ti_hoodd", (0.300, 0.014, 0.012), 0.95, (0.240, 0.011, 0.010), 300, 0.4)
    m["ti_tee"], m["ti_navy"], m["ti_navyd"] = n("ti_tee", (0.520, 0.030, 0.024), 0.9, (0.450, 0.024, 0.020), 420, 0.12), n("ti_navy", (0.024, 0.036, 0.075), 0.8, (0.018, 0.028, 0.060), 260, 0.15), n("ti_navyd", (0.040, 0.042, 0.048), 0.9, (0.030, 0.032, 0.038), 300, 0.2)
    m["ti_trou"] = n("ti_trou", tuple(GOLD * 0.92), 0.7, tuple(OCHRE), 14, 0.1)
    m["ti_must"], m["ti_plum"], m["ti_sage"], m["ti_oat"] = n("ti_must", (0.480, 0.280, 0.050), 0.95, (0.420, 0.235, 0.040), 230, 0.5), n("ti_plum", (0.150, 0.050, 0.110), 0.95, (0.120, 0.040, 0.090), 230, 0.5), n("ti_sage", (0.145, 0.215, 0.140), 0.95, (0.120, 0.180, 0.115), 230, 0.5), n("ti_oat", (0.480, 0.390, 0.260), 0.95, (0.420, 0.335, 0.220), 230, 0.5)
    m["ti_sk"] = n("ti_sk", (0.560, 0.360, 0.245), 0.5, (0.500, 0.300, 0.200), 26, 0.05)
    m["ti_hd"], m["ti_nl"] = n("ti_hd", (0.545, 0.340, 0.230), 0.5, (0.480, 0.280, 0.185), 40, 0.08), n("ti_nl", (0.640, 0.420, 0.320), 0.35)
    m["ti_salt"] = n("ti_salt", (0.050, 0.047, 0.046), 0.5, (0.110, 0.105, 0.100), 300)
    m["ti_ink"] = n("ti_ink", (0.012, 0.011, 0.012), 0.7)
    m["ti_leaf"] = GN.tonemat("ti_leaf", 0.45, 0.4, 0.35)
    m["ti_bowl"] = g(n("ti_bowl", (0.640, 0.640, 0.620), 0.1), 0.10, 0.6)
    m["ti_dump"] = n("ti_dump", (0.680, 0.600, 0.460), 0.45, (0.620, 0.530, 0.380), 40, 0.08)
    m["ti_quilt"], m["ti_sheet"] = VD.stripes("ti_quilt", ((0.090, 0.180, 0.240), (0.560, 0.500, 0.390)), 0.09, "X", 0.06), n("ti_sheet", (0.560, 0.540, 0.480), 0.95, (0.520, 0.500, 0.440), 200, 0.15)
    m["ti_shade"], m["_shade"] = V.emit("ti_shade", (1.0, 0.66, 0.34), 0.0)
    m["_shade"].inputs["Base Color"].default_value = (0.560, 0.480, 0.350, 1)
    return m


# ---------------------------------------------------------------- paper
UV_ = dict(right=(0.0, 0.00676, 0.10254, 1.0), left=(0.10449, 0.00676, 0.20703, 1.0), top=(0.20996, 0.83108, 0.69824, 1.0), fu=(0.20996, 0.42162, 0.50293, 0.82703), an=(0.50781, 0.19189, 0.62012, 0.82703), li=(0.62207, 0.19189, 0.73438, 0.82703), env=(0.7373, 0.46216, 0.89844, 0.82703), bless=(0.20996, 0.01351, 0.69824, 0.18243), plain=(0.20996, 0.18919, 0.50293, 0.41892))


def paper(name, kind, w, m, par, n=12, wob=0.004, curl=0.0, turn=0.0, seed=1):
    """A sheet of red paper in the plane y = 0 facing -Y, its middle at the origin, w wide. curl: its lower end comes off. turn: rotated in its plane."""
    a, b, c, d = UV_[kind]
    h = w * ((d - b) * 1480) / ((c - a) * 2048)
    r = random.Random(seed)
    q = r.random() * 6
    nx, nz = (n, max(n, int(n * h / w))) if h > w else (max(n, int(n * w / h)), n)
    P, U_ = [], []
    ct, s_ = C(turn), S(turn)
    for j in range(nz + 1):
        for_u, pr, ur = j / nz, [], []
        for i in range(nx + 1):
            x, z = (i / nx - 0.5) * w, (for_u - 0.5) * h
            y = -0.002 - wob * (1 + S(9 * x / w + 7 * z / h + q)) * 0.5
            if curl:
                k = max(0.0, 0.45 - for_u) / 0.45
                y -= curl * h * 0.55 * k ** 2
                z += curl * h * 0.30 * k ** 3
            pr.append((x * ct - z * s_, y, x * s_ + z * ct)), ur.append((a + (c - a) * i / nx, b + (d - b) * for_u))
        P.append(pr), U_.append(ur)
    return BL.sheet(name, P, U_, m["ti_paper"], par)


# ---------------------------------------------------------------- the street
def side(s, y):
    """The frame of a house front on that side, its door side to the road."""
    return tr((s * WALL, y, 0)) @ rot(-s * PI / 2, 4, "Z")


BASE = 0.30                                                     # how high the ground floors lie


def MC_door(seed, w):
    """Where marche.rowhouse puts the door of the house with that seed."""
    dx = -w / 2 + 0.95 if random.Random(seed).random() < 0.5 else w / 2 - 0.95
    return min((-w / 2 + w * (i + 0.5) / 3 for i in range(3)), key=lambda x: abs(x - dx))


class Lantern:
    """A round red one with gold ends and a tassel; it hangs from its own origin. All of them share their meshes."""

    def __init__(self, m):
        rows = []
        for i in range(21):
            u = i / 20
            z, R = -0.09 - 0.30 * u, 0.055 + 0.150 * S(PI * u) ** 0.62
            rows.append([(R * (1 - 0.035 * abs(S(9 * a)) ** 3) * C(a), R * (1 - 0.035 * abs(S(9 * a)) ** 3) * S(a), z) for a in [2 * PI * j / 72 for j in range(72)]])
        a = D.loft("lt_b", rows, m["ti_lant"], None)
        b = lathe("lt_c", [(0.0001, -0.055), (0.062, -0.058), (0.064, -0.095), (0.0001, -0.095)], m["ti_gold"], None, (0, 0, 0), 28, False)
        c = lathe("lt_d", [(0.0001, -0.385), (0.062, -0.388), (0.064, -0.425), (0.0001, -0.428)], m["ti_gold"], None, (0, 0, 0), 28, False)
        t = lathe("lt_t", [(0.0001, -0.43), (0.010, -0.44), (0.012, -0.47), (0.020, -0.49), (0.024, -0.62), (0.0001, -0.62)], m["ti_tass"], None, (0, 0, 0), 14, False)
        s = lathe("lt_s", [(0.0025, 0.0), (0.0025, -0.06)], m["ti_string"], None, (0, 0, 0), 6, False)
        self.me = [o.data for o in (a, b, c, t, s)]
        for nm in [o.name for o in (a, b, c, t, s)]:
            bpy.data.objects.remove(bpy.data.objects[nm])

    def one(self, par, at, k=1.0):
        e = H.empty("lt", par, at)
        e.scale = (k, k, k)
        for q in self.me:
            o = bpy.data.objects.new("lt_o", q)
            bpy.context.scene.collection.objects.link(o)
            o.parent = e
        return e


def leafmesh(name, m, seed, w=0.17, h=0.24, cup=0.35, dark=1.0):
    """One leaf of lettuce, frilled, standing up from its foot at the origin; it bends to -Y."""
    r = np.random.default_rng(seed)
    q = r.uniform(0, 6, 4)
    nu, nv = 18, 27
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing="ij")
    wd = w * 0.5 * (0.18 + 0.95 * np.sin(PI * np.clip(u * 0.62 + 0.03, 0, 1)) ** 0.8)
    fr = np.clip(np.maximum(np.abs(v), u * 1.02) - 0.55, 0, 1) / 0.45
    x = wd * v * (1 - 0.10 * fr)
    y = -cup * h * u ** 1.6 + 0.35 * wd * v ** 2 + 0.018 * fr ** 1.5 * np.sin(17 * v + q[0]) + 0.014 * fr ** 1.5 * np.sin(23 * u + 9 * v + q[1])
    z = h * u * (1 - 0.12 * v ** 2) + 0.010 * fr * np.sin(21 * v + q[2])
    vein = np.exp(-(v / 0.10) ** 2) * (1 - u) ** 0.5
    vein = np.maximum(vein, 0.35 * np.exp(-((np.abs(v) - 0.75 * ((u * 5) % 1.0)) / 0.05) ** 2) * (1 - fr))
    c = LEAF * (0.75 + 0.55 * fr[..., None]) * dark
    c = c * (1 - vein[..., None]) + np.array((0.52, 0.62, 0.32)) * vein[..., None]
    f = [(i * nv + k, i * nv + k + 1, (i + 1) * nv + k + 1, (i + 1) * nv + k) for i in range(nu - 1) for k in range(nv - 1)]
    return GN.tonemesh(name, np.stack([x, y, z], -1).reshape(-1, 3), f, c.reshape(-1, 3), m["ti_leaf"])


class Lettuce:
    """A whole one, hung by its foot from a red string with an envelope in it. root = where the string is tied."""

    def __init__(self, m, name):
        e = self.root = H.empty(name)
        g = self.g = H.empty(name + "_g", e, (0, 0, -0.42))
        r = random.Random(4)
        for i in range(15):
            q = i / 14
            o = bpy.data.objects.new(name + "_l", leafmesh(name, m, i, 0.15 + 0.10 * q, 0.17 + 0.09 * q, 0.10 + 0.55 * q))
            bpy.context.scene.collection.objects.link(o)
            o.parent = g
            o.matrix_local = rot(PI, 4, "X") @ rot(i * 2.4 + 0.3 * r.random(), 4, "Z") @ tr((0, 0.012 + 0.045 * q, -0.02)) @ rot(-0.10 - 0.42 * q, 4, "X")
        lathe(name + "_foot", [(0.0001, 0.045), (0.022, 0.043), (0.026, 0.020), (0.032, 0.0), (0.0001, -0.01)], m["ti_oat"], g, (0, 0, 0), 20, False)
        D.tube(name + "_str", [V3((0, 0, 0)), V3((0.002, 0, -0.2)), V3((0, 0, -0.385))], 0.0032, m["ti_red"], e)
        B.torus(name + "_tie", 0.027, 0.006, 0.030, m["ti_red"], g, 1.0)
        p = paper(name + "_env", "env", 0.085, m, g, 6, 0.001)
        p.matrix_local = tr((0.035, -0.075, -0.055)) @ rot(0.25, 4, "Y") @ rot(-0.20, 4, "X")
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]


class Street:
    """set(on, dusk 0..1, sway for each string of lanterns, ours: how far our own door stands open 0..1)."""
    W = 4.60

    def __init__(self, m, sc, rng):
        self.m = m
        r = self.root = H.empty("tg_street")
        Q.plane("tg_road", -WALL - 0.2, WALL + 0.2, -12, 24, 0.0, m["ti_pave"], 2, 2, r, 1)
        for s in (-1, 1):                                       # a gutter stone along each side
            bx("tg_kerb", (s * 2.55, 6, 0.004), (0.16, 36, 0.05), m["ti_kerb"], r, 0.008)
        self.door, self.lant = {}, []
        q = random.Random(9)
        k = 0
        self.dx = MC_door(41, self.W - 0.02)
        for s in (-1, 1):
            for i in range(-3, 4):
                last = s > 0 and i == 1
                e = MC.rowhouse(r, dict(m, mbr0=m[f"ti_wall{k % 4}"], mbr1=m[f"ti_wall{k % 4}"], mbr2=m[f"ti_wall{k % 4}"], mstone=m["ti_trim"], mstone2=m["ti_stone"], mdoor0=m["ti_door0"], mdoor1=m["ti_door1"], mdoor2=m["ti_door2"], mglass=m["ti_glass"], mwin=m["ti_lit"], mframe=m["ti_trim"], mcorn=m["ti_trim"], mpaper=m["ti_oat"]), Matrix.Identity(4), self.W - 0.02, 2 if (k * 7) % 3 else 3, 40 + k * 3 if not last else 41, BASE, 6.0, 0 if last else None, lit=[f"{q.randrange(2)}{q.randrange(3)}" for _ in range(3)])
                dx = e["door"]
                yc = LAST + self.dx + (i - 1) * self.W if s > 0 else 11.2 + (i - 1) * self.W
                M = side(s, yc)
                e.matrix_world = M
                kill = [o.name for o in fam(e) if o.name.startswith(("rw_stoop", "rw_rail", "rw_bar") + (("rw_door", "rw_dpan", "rw_knob", "rw_roof") if last else ()))]
                for nm in kill:
                    bpy.data.objects.remove(bpy.data.objects[nm])
                BZ.boxes("tg_step", [(tr((dx, -0.17, BASE / 4)), (1.52, 0.70, BASE / 2)), (tr((dx, 0.00, BASE / 2 - 0.004)), (1.30, 0.36, BASE - 0.008))], m["ti_stone"], e)
                self.door[(s, i)] = M @ V3((dx, 0, BASE))
                if last:
                    self.own, self.dx = e, dx
                    self._ours(m, e, dx)
                else:
                    for sd, kd in ((1, "right"), (-1, "left")):
                        paper("tg_cp", kd, 0.190, m, e, 10, 0.006, 0.0, 0.008 * q.uniform(-1, 1), k).location = (dx + sd * 0.650, -0.006, BASE + 1.22)
                    paper("tg_cp", "top" if k % 3 else "bless", 0.92, m, e, 8, 0.004, 0.0, 0.0, k).location = (dx, -0.074, BASE + 2.45)
                    paper("tg_cp", "fu", 0.34, m, e, 8, 0.002, 0.0, PI / 4, k).location = (dx, 0.128, BASE + 1.45)
                if k % 2 == 0 or last:                          # a string of crackers beside the door
                    self._crackers(m, e, (dx + 0.86 * (1 if dx < 0 else -1), -0.10, 2.45), 1.15, k)
                k += 1
        for y, a in ((21.0, 0.0), (-10.0, PI)):                 # both ends are closed
            for i in (-1, 0, 1):
                e = MC.rowhouse(r, dict(m, mbr0=m["ti_wall0"], mbr1=m["ti_wall3"], mbr2=m["ti_wall1"], mstone=m["ti_trim"], mstone2=m["ti_stone"], mglass=m["ti_glass"], mwin=m["ti_lit"], mframe=m["ti_trim"], mcorn=m["ti_trim"], mpaper=m["ti_oat"]), tr((i * 4.6, y, 0)) @ rot(a, 4, "Z"), 4.58, 3, 71 + i + int(y), BASE, 5.0, None, lit=("11", "20", "02"))
                for nm in [o.name for o in fam(e) if o.name.startswith(("rw_rail", "rw_bar", "rw_stoop"))]:
                    bpy.data.objects.remove(bpy.data.objects[nm])
        L = Lantern(m)
        for j, y in enumerate(np.arange(-7.0, 20.0, 2.45)):      # over the road, wall to wall
            y1 = y + q.uniform(-0.4, 0.4)
            a, b = V3((-WALL + 0.02, y, 4.55)), V3((WALL - 0.02, y1, 4.50))
            P = [a.lerp(b, i / 30) + V3((0, 0, -0.62 * 4 * (i / 30) * (1 - i / 30))) for i in range(31)]
            D.tube("tg_line", P, 0.006, m["ti_string"], r)
            row = [(L.one(r, tuple(P[int(30 * u)]), q.uniform(0.95, 1.12)), q.random() * 6) for u in (0.10, 0.30, 0.50, 0.70, 0.90)]
            self.lant.append((float(y), row))
        # what the crackers have left: red paper, thickest by the doors
        g = np.random.default_rng(6)
        n = 7600
        x = np.sign(g.uniform(-1, 1, n)) * (WALL - 0.25 - np.abs(g.normal(size=n)) * 1.35)
        x = np.where(np.abs(x) > WALL - 0.1, g.uniform(-3, 3, n), x)
        P = np.stack([x, g.uniform(-9, 20, n), np.zeros(n)], 1)
        P[:, 2] = 0.004 + 0.006 * g.random(n) + (np.abs(np.abs(P[:, 0]) - 2.55) < 0.10) * 0.028
        bits = []
        for p in P:
            on = any((abs(p[1] - d.y) < 0.78 and abs(abs(p[0]) - abs(d.x)) < 0.53 and p[0] * d.x > 0) for d in self.door.values())
            if on:
                continue
            bits.append((p[0], p[1], p[2], g.uniform(0.5, 1.25), g.uniform(0, 6.28), g.uniform(-0.5, 0.5)))
        me = E.solid("tg_bit", [(-0.019, -0.009, 0), (0.0, -0.0095, 0.006), (0.019, -0.008, 0), (0.019, 0.009, 0), (0.001, 0.0085, 0.007), (-0.019, 0.008, 0)], [(0, 1, 4, 5), (1, 2, 3, 4)], m["ti_bits"]).data
        bpy.data.objects.remove(bpy.data.objects["tg_bit"])
        D.merged("tg_bits", me, bits).parent = r
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.li = [BZ.lamp(f"tg_l{i}", "POINT", (1.0, 0.36, 0.16), 0.0, 0.25) for i in range(4)]
        self.in_ = BZ.lamp("tg_in", "POINT", (1.0, 0.70, 0.40), 0.0, 0.10)
        self.set(False)

    def _crackers(self, m, e, at, L, seed):
        r = random.Random(seed)
        it = []
        n = int(L / 0.036)
        for i in range(n):
            for s in (-1, 1):
                it.append((tr((at[0] + s * 0.021, at[1] + r.uniform(-0.006, 0.006), at[2] - 0.04 - i * 0.036)) @ rot(s * (0.62 + 0.2 * r.random()), 4, "Y") @ rot(r.random() * 3, 4, "Z"), (0.016, 0.016, 0.052)))
        BZ.boxes("tg_crk", it, m["ti_red"], e)
        D.tube("tg_crs", [V3((at[0], at[1] + 0.10, at[2] + 0.10)), V3(at), V3((at[0], at[1], at[2] - L))], 0.004, m["ti_string"], e)

    def _ours(self, m, e, dx):
        """Number 28. The papers have come off; you can see where they were."""
        pale = m["ti_pale"] = D.mat("ti_pale", (0.360, 0.470, 0.540), 0.92, (0.320, 0.430, 0.500), 8, 0.08)
        for q in fam(e):
            if q.name.startswith("rw_brick"):
                q.data.materials[0] = m["ti_wall3"]
        for sd in (-1, 1):
            BZ.boxes("tg_was", [(tr((dx + sd * 0.650, -0.0012, BASE + 1.22)), (0.190, 0.004, 1.33))], pale, e)
        BZ.boxes("tg_plate", [(tr((dx - 0.640, -0.012, BASE + 2.08)), (0.200, 0.022, 0.135))], m["ti_navy"], e)
        K.text("tg_28", "28", 0.115, m["ti_trim"], (dx - 0.640, -0.0245, BASE + 2.08), (PI / 2, 0, 0), e)
        h = self.leaf = H.empty("tg_hinge", e, (dx - 0.455, 0.150, BASE))
        bx("tg_leaf", (0.455, 0.028, 1.06), (0.905, 0.050, 2.105), m["ti_door0"], h, 0.004)
        for a in (-1, 1):
            for zz, hh in ((0.48, 0.62), (1.45, 0.92)):
                bx("tg_dpan", (0.455 + a * 0.21, -0.002, zz), (0.29, 0.016, hh), m["ti_door0"], h, 0.006), bx("tg_dpan", (0.455 + a * 0.21, 0.058, zz), (0.29, 0.016, hh), m["ti_door0"], h, 0.006)
        for y, s in ((0.003, 1), (0.053, -1)):
            lathe("tg_knob", [(0.0, 0.055), (0.026, 0.045), (0.030, 0.030), (0.014, 0.016), (0.014, 0.0)], m["mbrass"], h, (0, 0, 0), 18, False).matrix_local = tr((0.84, y, 0.98)) @ rot(s * PI / 2, 4, "X")
        # the hall behind it
        x0, x1, y0, y1, z0, z1 = dx - 0.80, dx + 0.80, 0.30, 5.2, BASE, BASE + 2.75
        Q.plane("tg_hfl", x0, x1, 0.0, y1, z0, m["ti_floor"], 2, 2, e, 1), Q.plane("tg_hce", x0, x1, y0, y1, z1, m["ti_cream"], 2, 2, e, -1)
        BZ.boxes("tg_hw", [(tr((x, (y0 + y1) / 2, (z0 + z1) / 2)), (0.10, y1 - y0, z1 - z0)) for x in (x0 - 0.05, x1 + 0.05)] + [(tr((dx, y1 + 0.05, (z0 + z1) / 2)), (1.8, 0.1, z1 - z0))], m["ti_hall"], e)
        BZ.boxes("tg_hsk", [(tr((x, (y0 + y1) / 2, z0 + 0.07)), (0.024, y1 - y0, 0.14)) for x in (x0 + 0.010, x1 - 0.010)], m["ti_trim"], e)
        bx("tg_hdoor", (dx, y1 - 0.02, z0 + 1.03), (0.84, 0.05, 2.06), m["ti_wood2"], e, 0.004)
        lathe("tg_hlamp", [(0.0001, 0.0), (0.05, -0.01), (0.13, -0.05), (0.15, -0.10), (0.12, -0.15), (0.0001, -0.17)], m["ti_shade"], e, (dx, 2.2, z1), 30, False)
        # and the strips, on the step and on the stones
        a = paper("tg_off", "right", 0.190, m, e, 10, 0.03, 0.10, 0, 3)
        a.matrix_local = tr((dx + 0.30, -0.62, 0.030)) @ rot(-1.15, 4, "Z") @ rot(-PI / 2, 4, "X")
        a = paper("tg_off", "left", 0.190, m, e, 10, 0.03, 0.06, 0, 5)
        a.matrix_local = tr((dx - 0.62, -0.95, 0.028)) @ rot(0.42, 4, "Z") @ rot(-PI / 2, 4, "X")
        a = paper("tg_off", "top", 0.92, m, e, 8, 0.02, 0.0, 0, 6)
        a.matrix_local = tr((dx + 0.05, -0.27, BASE / 2 + 0.022)) @ rot(0.10, 4, "Z") @ rot(-PI / 2, 4, "X")

    def set(self, on=True, dusk=0.0, sway=None, ours=0.0, t=0.0):
        show(self.obs, on)
        for i, q in enumerate(self.li):
            q.data.energy = 26.0 * dusk if on else 0.0
            q.location = ((-1) ** i * 1.2, -3.0 + 5.6 * i, 3.55)
        q = self.own.matrix_world @ V3((self.dx, 2.2, BASE + 2.30))
        self.in_.location, self.in_.data.energy = q, (30.0 * dusk + 3.0) if on else 0.0
        if not on:
            return
        self.m["_lant"].inputs["Emission Strength"].default_value = 0.10 + 1.15 * dusk
        self.m["_lit"].inputs["Emission Strength"].default_value = 0.03 + 0.85 * dusk
        self.m["_shade"].inputs["Emission Strength"].default_value = 1.2 + 4.0 * dusk
        self.leaf.rotation_euler = (0, 0, 1.75 * ours)
        for y, row in self.lant:
            k = sway(y) if sway else 0.0
            for i, (e, q) in enumerate(row):
                e.rotation_euler = (0.035 * S(1.3 * t + q) + k * S(5.4 * t + 0.7 * i), 0.030 * S(1.1 * t + 2 * q) + 0.35 * k * S(4.6 * t + q), 0)


# ---------------------------------------------------------------- the drum
class Drum:
    """Red lacquer, gold coins, brass studs, a pale skin with a rim. root: the middle of the upper skin, +Z out of it."""
    R, HT = 0.190, 0.270

    def __init__(self, m, name="dr"):
        e = self.root = H.empty(name)
        R, h = self.R, self.HT
        f = lambda z: R + 0.030 * S(PI * z / h)                  # noqa: E731
        rows = [(f(q * h), -q * h) for q in np.linspace(0.02, 0.98, 30)]
        th, zz = np.meshgrid(np.linspace(0, 2 * PI, 240, endpoint=False), np.linspace(0.02, 0.98, 60), indexing="ij")
        V_ = np.stack([np.interp(zz, np.linspace(0.02, 0.98, 30), [q[0] for q in rows]) * np.cos(th), np.interp(zz, np.linspace(0.02, 0.98, 30), [q[0] for q in rows]) * np.sin(th), -zz * h], -1)
        F = [(i * 60 + j, ((i + 1) % 240) * 60 + j, ((i + 1) % 240) * 60 + j + 1, i * 60 + j + 1) for i in range(240) for j in range(59)]
        u, v = (th * 6 / (2 * PI)) % 1.0 - 0.5, (zz - 0.5) * 2.1      # six times round
        k = np.zeros_like(u)
        a_, b_ = u, v * 0.60                                      # an old coin: a ring with a square hole
        k = np.maximum(k, np.clip(1 - np.abs(np.sqrt(a_ ** 2 + b_ ** 2) - 0.235) * 38, 0, 1))
        k = np.maximum(k, np.clip(1 - np.abs(np.maximum(np.abs(a_), np.abs(b_)) - 0.075) * 48, 0, 1))
        for s_ in (-1, 1):                                       # and a petal on each side of it
            k = np.maximum(k, np.clip(1 - np.abs(np.abs(a_ - s_ * 0.40) + np.abs(b_) * 0.8 - 0.055) * 50, 0, 1))
        k = np.maximum(k, np.clip(1 - np.abs(np.abs(v) - 0.74) * 40, 0, 1))
        c = np.array((0.440, 0.014, 0.010)) * (1 - k[..., None]) + np.array((0.780, 0.480, 0.100)) * k[..., None]
        m.setdefault("ti_drumt", Q.gloss(GN.tonemat("ti_drumt", 0.18, 0.55), 0.18, 0.55))
        o = E.solid(name + "_b", V_.reshape(-1, 3), F, m["ti_drumt"], e)
        _tint(o.data, c.reshape(-1, 3))
        for z in (0.0, -h):
            s = 1 if z == 0 else -1
            lathe(name + "_skin", [(0.0001, z), (R * 0.62, z), (R * 0.96, z - s * 0.001), (R + 0.004, z - s * 0.007), (R + 0.0075, z - s * 0.030), (R + 0.006, z - s * 0.032)], m["ti_skin_"], e, (0, 0, 0), 72, False)
            it = []
            for i in range(34):
                a = 2 * PI * i / 34
                q = SA.BY_ball(name + "_stud", 0.0070, m["ti_brass"], e, 12, 8)
                q.location, q.scale = ((R + 0.0085) * C(a), (R + 0.0085) * S(a), z - s * 0.019), (1, 1, 1)
        B.torus(name + "_ringp", 0.105, 0.0022, 0.0004, m["ti_drumr"], e, 1.0)
        for a in (0, PI):                                       # rings for the strap
            q = SA.BY_ring(name + "_ring", 0.017, 0.0032, m["ti_brass"], e, 28, 10)
            q.matrix_local = tr(((R + 0.042) * C(a), 0, -0.075))
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None):
        show(self.obs, M is not None)
        self.root.matrix_world = FAR if M is None else M


class Stick:
    """0.31 m of beech with a red end. Its origin is where the fist holds it, +Z to the tip. broken: only the lower part, with splinters."""
    TIP = 0.235

    def __init__(self, m, name, half=False, top=False):
        e = self.root = H.empty(name)
        prof = [(0.0001, -0.075), (0.0072, -0.073), (0.0088, -0.066), (0.0088, 0.02), (0.0080, 0.16), (0.0074, 0.222), (0.0086, 0.229), (0.0078, 0.236), (0.0001, 0.239)]
        cut = 0.085
        if half:
            prof = [q for q in prof if q[1] < 0.03] + [(0.0085, cut)]
        if top:
            prof = [(0.0085, cut)] + [q for q in prof if q[1] > 0.1]
        lathe(name + "_s", prof, m["ti_stick"], e, (0, 0, 0), 18, False)
        if not top:
            lathe(name + "_g", [(0.0094, -0.068), (0.0097, -0.066), (0.0097, -0.046), (0.0094, -0.044)], m["ti_red"], e, (0, 0, 0), 18, False)
        if half or top:
            r = random.Random(3)
            s = 1 if half else -1
            lathe(name + "_x", [(0.0085, cut), (0.0001, cut)], m["ti_raw"], e, (0, 0, 0), 18, False)
            for i in range(15):
                a, q = 2 * PI * i / 15, 0.0062 * r.random() ** 0.4
                L = r.uniform(0.008, 0.032)
                D.loft(name + "_sp", [[(q * C(a) + w * C(b), q * S(a) + w * S(b), cut + s * z) for b in (0, 2.1, 4.2)] for w, z in ((0.0022, -0.002), (0.0013, L * 0.6), (0.0001, L))], m["ti_raw"], e)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None):
        show(self.obs, M is not None)
        self.root.matrix_world = FAR if M is None else M


def fist(i, at, along, out, k=1.0):
    """The hand (0 her right, 1 her left) round a bar that runs along `along` (to the thumb) through `at`; knuckles to `out`. Any frame."""
    a = V3(along).normalized()
    f = V3(out)
    f = (f - a * f.dot(a)).normalized()
    n = a.cross(f) * (1, -1)[i]
    return B.grip(tuple(V3(at) - f * 0.066 * k - n * 0.022 * k), tuple(f), tuple(n))


def drumarms(k, lift, D0, reach=0.30):
    """Where the fists and sticks are over a drum whose skin's middle is D0 (own metres of a child, unscaled). lift: (right, left) metres. -> hands (own frame), sticks (own frame)."""
    H_, S_ = [], []
    for i, sd in ((0, -1), (1, 1)):
        h = lift[i] / k
        T = V3(D0) + V3((sd * 0.050, -0.020, 0.004))
        d = V3((-sd * 0.78, -0.46, -0.42)).normalized()
        W = T - d * reach + V3((0, 0.02 * h, 0.42 * h))
        d = (T + V3((sd * 0.10 * h, 0.05 * h, 1.05 * h)) - W).normalized()
        H_.append(fist(i, tuple(W), tuple(d), (sd * 0.30, -0.90, 0.34)))
        S_.append(tr(W) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
    return H_, S_


# ---------------------------------------------------------------- people
TEE = ((1.300, 0.066, 0.058), (1.288, 0.098, 0.080), (1.262, 0.130, 0.098), (1.215, 0.153, 0.115), (1.130, 0.160, 0.128), (1.000, 0.166, 0.134), (0.860, 0.176, 0.144), (0.760, 0.184, 0.152), (0.690, 0.186, 0.156))


def _kid(m, name, k, hair, style, cloth, jean="bz_jean", curls=False, shoe="bz_boot"):
    real = VI.VA.Head
    VI.VA.Head = lambda nm, mm, par, hr, st, iris, cu: real(nm, mm, par, hr, style, iris, curls)
    try:
        p = VI._kid(m, name, k, "ti_sk", "ti_hd", "ti_nl", "bz_iris", hair, cloth, shoe, jean, False)
    finally:
        VI.VA.Head = real
    return p


def hood(p, m, key, dark):
    """The hood lies on the shoulders, two cords in front."""
    R = p.g.root
    rows = []
    for i in range(25):
        a = -2.55 + 5.10 * i / 24                                # from one side of the neck round the back to the other
        w = 0.030 + 0.026 * C(a / 2) ** 2
        c = V3((0.098 * S(a), 0.012 + 0.078 * C(a), 1.300 - 0.030 * (abs(a) / 2.55) ** 2 - 0.012 * C(a / 2)))
        o = V3((S(a), C(a), 0))
        rows.append([tuple(c + o * (w * 1.15 * C(b)) + V3((0, 0, w * 0.95 * S(b)))) for b in [2 * PI * j / 20 for j in range(20)]])
    D.loft(p.nm + "_hood", rows, m[dark], R)
    for s in (-1, 1):
        D.tube(p.nm + "_cord", D.bez([V3((s * 0.040, -0.088, 1.288)), V3((s * 0.046, -0.135, 1.250)), V3((s * 0.050, -0.150, 1.190)), V3((s * 0.048, -0.152, 1.140))], 16), 0.0042, m["ti_oat"], R)


def me_(m):
    """Me: Kit, eleven, a red hoodie, a drum that is a little too big."""
    p = _kid(m, "kit", 0.80, "bz_hair2", "parted", "ti_hood")
    VI._dress(p, m, "ti_hood", BC.PYJ, "ti_hoodd", 0.0, 0.0, 1.05)
    hood(p, m, "ti_hood", "ti_hoodd")
    MC.boots(p, m, "bz_boot", 0.160)
    q = KN_benchlegs(p, m)
    return q


def KN_benchlegs(p, m, jean="bz_jean"):
    import skogs as SK
    return SK.benchlegs(p, m, jean)


def cousin(m, name, k, style, curls):
    """One half of a lion."""
    p = _kid(m, name, k, "bz_hair2", style, "ti_tee", "ti_trou", curls, "ti_canvas")
    VI._dress(p, m, "ti_tee", TEE, "ti_tee", 0.045, 0.0, 0.96)
    lathe(name + "_nb", [(0.060, 1.300), (0.066, 1.304), (0.064, 1.316), (0.058, 1.318)], m["ti_oat"], p.g.root, (0, 0.002, 0), 48, False)
    return KN_benchlegs(p, m, "ti_trou")


UNCLE = (((0.0, -0.105, -0.020), (0, 0.007, 0.0), 0.022), ((0.050, -0.055, -0.045), (0.006, -0.002, 0.0), 0.030), ((0.0, -0.085, -0.080), (0, 0.003, 0.004), 0.026))


def manhair(p, m, key, seed=1, part=1, n=8600, low=0.0):
    """Short hair on a man, combed back and to one side, with a hairline and room for the ears."""
    h = p.h
    for o in (h.hair if isinstance(h.hair, (list, tuple)) else [h.hair]):
        if o is not None and o.name in bpy.data.objects:
            bpy.data.objects.remove(o)
    r = np.random.default_rng(seed)
    nA, nE = 96, 56
    A_, E_ = np.linspace(-PI, PI, nA), np.linspace(-1.05, 1.5, nE)
    G_ = np.array([[h.on((S(a) * C(e), -C(a) * C(e), S(e))) for e in E_] for a in A_])
    o_ = np.array(RU.SKULL)
    q_ = np.linalg.norm(G_ - o_, axis=2)
    G_ = o_ + (G_ - o_) * (np.minimum(q_, 0.112) / q_)[..., None]

    def skin(d):
        a, e = np.arctan2(d[..., 0], -d[..., 1]), np.arcsin(np.clip(d[..., 2], -1, 1))
        x, y = np.clip((a + PI) / (2 * PI) * (nA - 1), 0, nA - 1.001), np.clip((e + 1.05) / 2.55 * (nE - 1), 0, nE - 1.001)
        i, j = x.astype(int), y.astype(int)
        u, v = (x - i)[..., None], (y - j)[..., None]
        return (G_[i, j] * (1 - u) + G_[i + 1, j] * u) * (1 - v) + (G_[i, j + 1] * (1 - u) + G_[i + 1, j + 1] * u) * v
    line = lambda a: np.interp(np.abs(a), (0, 0.40, 0.72, 0.98, 1.16, 1.30, 1.42, 1.62, 1.86, 2.2, 2.7, PI), (0.70 - low, 0.72 - low, 0.66 - 0.8 * low, 0.42, 0.12, -0.16, 0.06, 0.20, -0.20, -0.44, -0.56, -0.58))    # noqa: E731
    st = 12
    a, e = r.uniform(-PI, PI, n * 2), np.arcsin(r.uniform(-0.6, 1.0, n * 2))
    ok = e > line(a) + 0.010
    a, e = a[ok][:n], e[ok][:n]
    n = len(a)
    d0 = np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], 1)
    top = np.clip((e - 0.45) / 0.5, 0, 1)
    fl = np.stack([0.55 * part * top + 0.10 * r.normal(size=n), 1.0 + 0 * a, -0.55 * (1 - top) + 0.10 * r.normal(size=n)], 1)
    fl -= d0 * (fl * d0).sum(1)[:, None]
    fl /= np.linalg.norm(fl, axis=1)[:, None]
    w = np.linspace(0, 1, st)[None]
    ln = (0.16 + 0.30 * top)[:, None] * (0.75 + 0.5 * r.random(n))[:, None]
    D_ = d0[:, None] * np.cos(ln * w)[..., None] + fl[:, None] * np.sin(ln * w)[..., None]
    up = (0.0030 + 0.0105 * top * np.clip(1.15 - 0.55 * (d0[:, 1] > 0.3), 0, 1))[:, None] * np.sin(PI * np.clip(w * 0.72 + 0.04, 0, 1)) ** 0.7 * (0.75 + 0.5 * r.random(n))[:, None]
    P = skin(D_) + D_ * (0.0012 + up)[..., None]
    o = E.ribbons(h.name + "_cut", P, 0.0011 * np.interp(np.linspace(0, 1, st), (0, 0.1, 0.8, 1), (0.6, 1, 1, 0.45)), m[key], h.head)
    cap, F = [], []
    ca = np.linspace(-PI, PI, 120)
    for i in range(120):
        e0 = float(line(ca[i])) + 0.030
        for j in range(26):
            q = e0 + (PI / 2 - 0.002 - e0) * j / 25
            d = np.array((S(ca[i]) * C(q), -C(ca[i]) * C(q), S(q)))
            cap.append(skin(d[None])[0] + d * (0.0003 + 0.0042 * min(1, j / 5)))
    for i in range(119):
        for j in range(25):
            F.append((i * 26 + j, (i + 1) * 26 + j, (i + 1) * 26 + j + 1, i * 26 + j + 1))
    h.hair = [o, E.solid(h.name + "_under", np.array(cap), F, m[key], h.head)]


def uncle_(m):
    """My uncle: fifty, a navy jacket with a zip, hair that has started to go grey, a voice that never hurries."""
    p = BA.man(dict(m, bz_grn=m["bz_iris"], bz_nl=m["ti_nl"]), "unc", 1.00, (0.530, 0.335, 0.225), "ti_navy", "ti_navyd", "ti_salt", "deacon", UNCLE, 92)
    BA.nohat(p)
    manhair(p, m, "ti_salt", 5)
    g = p.g.root
    lathe("unc_col", [(0.064, 1.300), (0.074, 1.306), (0.078, 1.330), (0.075, 1.352), (0.070, 1.350), (0.066, 1.330)], m["ti_navy"], g, (0, 0.006, 0), 48, False)
    D.tube("unc_zip", D.bez([V3((0, -0.070, 1.345)), V3((0, -0.118, 1.300)), V3((0, -0.152, 1.200)), V3((0, -0.156, 1.050)), V3((0, -0.152, 0.900)), V3((0, -0.150, 0.810))], 40), 0.0042, m["ti_brass"], g)
    for s in (-1, 1):                                           # a red line down each side of the chest
        D.tube("unc_pip", D.bez([V3((s * 0.105, -0.112, 1.285)), V3((s * 0.120, -0.142, 1.180)), V3((s * 0.125, -0.144, 1.000)), V3((s * 0.128, -0.143, 0.830))], 30), 0.0032, m["ti_red"], g)
    return p


def _mama(m, wool, hair="bz_hair2"):
    f = {k: v for k, v in FU.mats().items() if k.startswith("fu_") or k not in m}
    f.update(m)
    p = FU.Mama(dict(f, fu_wool=m[wool], fu_skin=m["ti_sk"], fu_hand=m["ti_hd"], fu_nail=m["ti_nl"], fu_hair=m[hair], fu_iris=m["bz_iris"]))
    p.k = getattr(p, "k", 1.0)
    return p


def aunt_(m):
    return _mama(m, "ti_must")


def lady_(m):
    return _mama(m, "ti_sage")


def mister_(m):
    """The neighbour from number 12, with a cap his daughter knitted."""
    p = BA.man(dict(m, bz_grn=m["bz_iris"], bz_nl=m["ti_nl"]), "mr12", 0.98, (0.520, 0.325, 0.220), "ti_oat", "ti_navyd", "bz_grey", "deacon", (((0.050, -0.055, -0.050), (0.013, -0.004, 0.0), 0.034), ((0.0, -0.105, -0.020), (0.0, 0.004, -0.002), 0.024), ((0.0, -0.085, -0.080), (0, 0.002, 0.004), 0.026)), 93)
    BA.nohat(p)
    GN.beanie(p.hat, m, "ti_plum")
    return p


class Bundle:
    """The baby in its red blanket: a round face, a cap with two ears. set(M: the middle of the bundle, head to +Z, face to -Y)."""

    def __init__(self, m):
        import eier as EI
        q = m
        for k, v in EI.mats().items():
            if k not in q:
                q[k] = v
        q["bskin"] = m["ti_sk"]
        q["biris"] = m["bz_iris"]
        e = self.root = H.empty("bab")
        self.h = EI.Baby("bab", q, e)
        self.k = 0.74
        rows = []
        for i in range(34):                                     # the blanket, a cocoon
            u = i / 33
            z = 0.045 - 0.40 * u
            w = float(np.interp(u, (0, 0.06, 0.25, 0.6, 0.9, 1), (0.055, 0.080, 0.098, 0.092, 0.060, 0.012)))
            rows.append([(w * S(a) * (1 + 0.02 * S(7 * a + 9 * u)), 0.014 - w * 0.82 * C(a) * (1 + 0.02 * S(7 * a + 9 * u)), z) for a in [2 * PI * j / 48 for j in range(48)]])
        D.loft("bab_wrap", rows, m["ti_red"], e)
        self.cap = H.empty("bab_cap", e)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None, **face):
        show(self.obs, M is not None)
        self.root.matrix_world = FAR if M is None else M


# ---------------------------------------------------------------- the hall where it sleeps
class Hall:
    """New Year's morning, before anybody has got up. x from -3 to 3, y from 0 (the camera's side) to 5, high windows on the left."""

    def __init__(self, m, sc):
        r = self.root = H.empty("hl92", None, (HX, 0, 0))
        Q.plane("ha_fl", -3.2, 3.2, -2.5, 5.0, 0, m["ti_floorh"], 2, 2, r, 1), Q.plane("ha_ce", -3.2, 3.2, -2.5, 5.0, 3.4, m["ti_cream"], 2, 2, r, -1)
        W = [(tr((0, 5.06, 1.7)), (6.6, 0.12, 3.4)), (tr((3.26, 1.25, 1.7)), (0.12, 7.6, 3.4)), (tr((0, -2.56, 1.7)), (6.6, 0.12, 3.4)), (tr((-3.26, 1.25, 0.55)), (0.12, 7.6, 1.10)), (tr((-3.26, 1.25, 3.10)), (0.12, 7.6, 0.60))]
        W += [(tr((-3.26, y, 1.95)), (0.12, 0.44, 1.70)) for y in (-2.3, 0.1, 2.5, 4.8)]
        BZ.boxes("ha_w", W, m["ti_cream"], r)
        BZ.boxes("ha_ws", [(tr((0, 4.99, 0.50)), (6.4, 0.02, 1.0)), (tr((3.19, 1.25, 0.50)), (0.02, 7.5, 1.0)), (tr((-3.19, 1.25, 0.50)), (0.02, 7.5, 1.0))], m["ti_wood2"], r)
        BZ.boxes("ha_rl", [(tr((0, 4.975, 1.02)), (6.4, 0.05, 0.05)), (tr((3.175, 1.25, 1.02)), (0.05, 7.5, 0.05)), (tr((-3.175, 1.25, 1.02)), (0.05, 7.5, 0.05))], m["ti_wood"], r)
        BZ.boxes("ha_wf", [(tr((-3.24, y, 1.95)), (0.05, 0.05, 1.70)) for y in (-1.1, 1.3, 3.65)] + [(tr((-3.24, y, 1.95)), (0.05, 2.0, 0.05)) for y in (-1.1, 1.3, 3.65)], m["ti_trim"], r)
        paper("ha_bl", "bless", 1.70, m, r, 10, 0.006).location = (0.55, 4.985, 2.55)
        for x, k in ((-1.55, "an"), (2.55, "li")):
            paper("ha_cp", k, 0.30, m, r, 10, 0.006).location = (x, 4.985, 2.20)
        # the rack it lies on: two trestles and a pole
        for y in (0.95, 2.30):
            for s in (-1, 1):
                D.tube("ha_tr", [V3((s * 0.30, y, 0)), V3((0, y, 0.98))], 0.024, m["ti_wood"], r)
        D.tube("ha_pole", [V3((0, 0.30, 0.985)), V3((0, 2.55, 0.985))], 0.028, m["ti_wood"], r)
        # a shelf with cups, a gong
        bx("ha_sh", (2.2, 4.86, 1.42), (1.5, 0.24, 0.035), m["ti_wood"], r, 0.004)
        for i, x in enumerate((1.65, 1.98, 2.34, 2.70)):
            q = 0.8 + 0.12 * ((i * 3) % 4)
            lathe("ha_cup", [(0.0001, 0.0), (0.050, 0.0), (0.052, 0.020), (0.014, 0.032), (0.012, 0.070), (0.050, 0.100), (0.062, 0.160), (0.064, 0.200), (0.060, 0.200), (0.046, 0.110), (0.0001, 0.100)], m["ti_gold"], r, (0, 0, 0), 30, False).matrix_local = tr((x, 4.86, 1.4375)) @ Matrix.Scale(q, 4)
        for s in (-1, 1):
            D.tube("ha_gs", [V3((-2.2 + s * 0.42, 4.55, 0)), V3((-2.2 + s * 0.42, 4.55, 1.45))], 0.026, m["ti_wood"], r)
        D.tube("ha_gs", [V3((-2.70, 4.55, 1.42)), V3((-1.70, 4.55, 1.42))], 0.026, m["ti_wood"], r)
        lathe("ha_gong", [(0.0001, 0.030), (0.06, 0.028), (0.075, 0.010), (0.30, 0.0), (0.325, -0.012), (0.330, -0.045), (0.322, -0.045)], m["ti_brass"], r, (0, 0, 0), 60, False).matrix_local = tr((-2.2, 4.55, 0.98)) @ rot(PI / 2, 4, "X")
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.li = [BZ.lamp("ha_l0", "AREA", (1.0, 0.93, 0.82), 0.0, 2.2), BZ.lamp("ha_l1", "AREA", (0.90, 0.95, 1.0), 0.0, 2.4)]
        self.li[0].data.size, self.li[1].data.size = 2.2, 2.4
        self.li[0].matrix_world = tr((HX - 2.95, 1.0, 2.35)) @ (V3((1, 0.1, -0.35))).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        self.li[1].matrix_world = tr((HX + 0.8, -1.6, 3.1)) @ (V3((-0.2, 0.75, -0.6))).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        self.set(False)

    def set(self, on=True):
        show(self.obs, on)
        self.li[0].data.energy, self.li[1].data.energy = (150.0, 45.0) if on else (0, 0)


# ---------------------------------------------------------------- my room, and what stands outside it
class Room:
    """x from -1.75 to 1.75, y from 0 (the wall with the door) to 3.5; the hallway goes on behind the door to y = -5.3. set(on, lamp, hall, leaf 0..1)."""
    DW, DH = 0.475, 2.08

    def __init__(self, m, sc):
        r = self.root = H.empty("rm92", None, (RX, 0, 0))
        d, h = self.DW, self.DH
        Q.plane("rm_fl", -1.75, 1.75, -0.14, 3.5, 0, m["ti_floor"], 2, 2, r, 1), Q.plane("rm_ce", -1.75, 1.75, 0, 3.5, 2.60, m["ti_cream"], 2, 2, r, -1)
        BZ.boxes("rm_w", [(tr((s * (1.75 + d) / 2, -0.035, 1.30)), (1.75 - d, 0.07, 2.60)) for s in (-1, 1)] + [(tr((0, -0.035, (h + 2.60) / 2)), (2 * d, 0.07, 2.60 - h)), (tr((-1.80, 1.75, 1.30)), (0.10, 3.7, 2.60)), (tr((1.80, 1.75, 1.30)), (0.10, 3.7, 2.60)), (tr((0, 3.55, 1.30)), (3.7, 0.10, 2.60))], m["ti_room"], r)
        BZ.boxes("rm_wb", [(tr((s * (0.80 + d) / 2, -0.106, 1.30)), (0.80 - d, 0.070, 2.60)) for s in (-1, 1)] + [(tr((0, -0.106, (h + 2.60) / 2)), (2 * d, 0.070, 2.60 - h))], m["ti_hall"], r)
        Q.plane("rm_hf", -0.80, 0.80, -5.3, -0.139, 0, m["ti_floor"], 2, 2, r, 1), Q.plane("rm_hc", -0.80, 0.80, -5.3, -0.139, 2.60, m["ti_cream"], 2, 2, r, -1)
        BZ.boxes("rm_hw", [(tr((s * 0.85, -2.72, 1.30)), (0.10, 5.16, 2.60)) for s in (-1, 1)] + [(tr((0, -5.35, 1.30)), (1.8, 0.10, 2.60))], m["ti_hall"], r)
        BZ.boxes("rm_sk", [(tr((s * 0.789, -2.72, 0.07)), (0.022, 5.14, 0.14)) for s in (-1, 1)] + [(tr((s * (1.75 + d + 0.07) / 2, 0.011, 0.07)), (1.75 - d - 0.07, 0.022, 0.14)) for s in (-1, 1)] + [(tr((s * 1.739, 1.75, 0.07)), (0.022, 3.5, 0.14)) for s in (-1, 1)] + [(tr((0, 3.489, 0.07)), (3.5, 0.022, 0.14))], m["ti_trim"], r)
        bx("rm_run", (0, -2.7, 0.006), (0.86, 4.6, 0.012), m["ti_plum"], r, 0.003)
        T = [(tr((s * (d + 0.035), y, h / 2 + 0.03)), (0.07, 0.022, h + 0.06)) for s in (-1, 1) for y in (0.011, -0.152)] + [(tr((0, y, h + 0.035)), (2 * d + 0.14, 0.022, 0.07)) for y in (0.011, -0.152)] + [(tr((s * (d - 0.008), -0.070, h / 2)), (0.016, 0.142, h)) for s in (-1, 1)] + [(tr((0, -0.070, h - 0.008)), (2 * d, 0.142, 0.016))]
        BZ.boxes("rm_fr", T, m["ti_trim"], r)
        bx("rm_fd", (0, -5.285, 1.03), (0.88, 0.03, 2.06), m["ti_door0"], r, 0.004)
        for s in (-1, 1):
            bx("rm_pic", (s * 0.796, -1.9 + s * 0.6, 1.55), (0.018, 0.36, 0.46), m["ti_wood"], r, 0.004), bx("rm_pic2", (s * 0.785, -1.9 + s * 0.6, 1.55), (0.006, 0.28, 0.38), m["ti_oat"], r, 0.0)
        g = self.leaf = H.empty("rm_hinge", r, (d - 0.018, 0.012, 0))    # it opens into the room, to her left
        bx("rm_leaf", (-(d - 0.018), 0.0, h / 2 - 0.004), (2 * d - 0.042, 0.040, h - 0.030), m["ti_trim"], g, 0.004)
        for y in (-0.0215, 0.0215):
            BZ.boxes("rm_pan", [(tr((-(d - 0.018), y, z)), (2 * d - 0.26, 0.010, q)) for z, q in ((0.55, 0.72), (1.48, 0.86))], m["ti_cream"], g)
            lathe("rm_knob", [(0.010, 0.0), (0.010, 0.030), (0.024, 0.036), (0.027, 0.048), (0.020, 0.060), (0.0001, 0.064)], m["ti_brass"], g, (0, 0, 0), 24, False).matrix_local = tr((-(2 * d - 0.095), y, 1.0)) @ rot(PI / 2 * (1 if y < 0 else -1), 4, "X")
        a = self.fu = paper("rm_fu", "fu", 0.46, m, g, 10, 0.004, 0.0, PI / 4 * 0 + 0.03, 2)     # I made it myself: it hangs on the outside
        a.location = (-(d - 0.018), -0.030, 1.50)
        for s, k in ((-1, "li"), (1, "an")):                    # and one on each side, round the frame
            q = paper("rm_cp", k, 0.150, m, r, 8, 0.004, 0.0, 0.03 * s, 3 + s)
            q.location = (s * (d + 0.162), -0.146, 1.30)
        q = paper("rm_cpt", "top", 0.70, m, r, 8, 0.003, 0.0, -0.015, 8)
        q.location = (0, -0.146, h + 0.17)
        self.inn = []
        for s, k in ((-1, "li"), (1, "an")):                    # the same on my side
            q = paper("rm_cq", k, 0.170, m, r, 8, 0.004, 0.0, 0.03 * s, 13 + s)
            q.matrix_local = tr((s * (d + 0.185), 0.006, 1.32)) @ rot(PI, 4, "Z")
        q = paper("rm_cqt", "top", 0.74, m, r, 8, 0.003, 0.0, 0.015, 18)
        q.matrix_local = tr((0, 0.006, h + 0.19)) @ rot(PI, 4, "Z")
        self._things(m, r)
        lathe("rm_hl", [(0.0001, 0.0), (0.05, -0.01), (0.13, -0.05), (0.15, -0.10), (0.12, -0.15), (0.0001, -0.17)], m["ti_shade"], r, (0, -3.9, 2.60), 30, False)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.hall = BZ.lamp("rm_lh", "POINT", (1.0, 0.72, 0.42), 0.0, 0.12)
        self.hall2 = BZ.lamp("rm_lh2", "POINT", (1.0, 0.74, 0.46), 0.0, 0.16)
        self.lamp = BZ.lamp("rm_lr", "POINT", (1.0, 0.64, 0.32), 0.0, 0.07)
        self.win = BZ.lamp("rm_win", "AREA", (0.42, 0.56, 1.0), 0.0, 1.0)
        self.hall.location, self.hall2.location, self.lamp.location = (RX, -3.9, 2.20), (RX, -0.75, 2.35), (RX - 1.32, 2.95, 1.02)
        self.win.data.size = 1.0
        self.win.matrix_world = tr((RX + 1.60, 1.4, 1.75)) @ (V3((-1, 0.2, -0.45))).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        self.set(False)

    BZ_ = 0.44                                                   # the top of the bed

    def _things(self, m, r):
        z = self.BZ_
        # the bed stands along the back wall
        bx("rm_bf", (0.10, 2.98, 0.17), (2.02, 0.92, 0.20), m["ti_wood"], r, 0.010)
        bx("rm_bm", (0.10, 2.98, 0.335), (1.96, 0.88, 0.17), m["ti_sheet"], r, 0.045)
        f = lambda u, v: (0.34 + 1.52 * (u - 0.5), 2.975 + 0.99 * (v - 0.5) * 1.0, z + 0.006 + 0.010 * np.sin(9 * u + 3 * v) * np.sin(7 * v + 2) - 0.30 * np.clip((0.075 - v) / 0.075, 0, 1) ** 1.6 * 1.0)    # noqa: E731
        K.sheet("rm_qu", f, 90, 60, m["ti_quilt"], r, 0.022)
        GN_p = SA.BY_ball("rm_pl", 0.20, m["ti_sheet"], r, 40, 26)
        GN_p.location, GN_p.scale = (-0.72, 3.05, z + 0.075), (0.86, 1.55, 0.42)
        for x in (-0.86, 1.06):
            for y in (2.58, 3.38):
                bx("rm_bl", (x, y, 0.05), (0.07, 0.07, 0.14), m["ti_wood"], r, 0.006)
        # a small table with a lamp
        bx("rm_nt", (-1.36, 2.98, 0.52), (0.44, 0.44, 0.035), m["ti_wood"], r, 0.006), bx("rm_nb", (-1.36, 2.98, 0.26), (0.38, 0.38, 0.50), m["ti_wood2"], r, 0.004)
        lathe("rm_lf", [(0.0001, 0.538), (0.070, 0.538), (0.072, 0.552), (0.018, 0.565), (0.014, 0.62), (0.030, 0.70), (0.014, 0.78), (0.010, 0.86)], m["ti_brass"], r, (-1.36, 2.98, 0), 32, False)
        lathe("rm_ls", [(0.135, 0.83), (0.085, 1.04)], m["ti_shade"], r, (-1.36, 2.98, 0), 40, False).modifiers.new("t", "SOLIDIFY").thickness = 0.003
        # window with the street's lanterns far below, a shelf, a picture of the lion
        bx("rm_wo", (1.744, 1.55, 1.52), (0.012, 0.92, 1.12), m["ti_trim"], r, 0.0), bx("rm_wg", (1.735, 1.55, 1.52), (0.010, 0.80, 1.00), m["ti_night"], r, 0.0)
        BZ.boxes("rm_wc", [(tr((1.728, 1.55, 1.52)), (0.020, 0.030, 1.0)), (tr((1.728, 1.55, 1.52)), (0.020, 0.80, 0.030))], m["ti_trim"], r)
        bx("rm_sh", (1.63, 0.62, 1.25), (0.22, 0.70, 0.025), m["ti_wood"], r, 0.003)
        q = random.Random(5)
        y = 0.32
        while y < 0.82:                                         # books
            w, h = q.uniform(0.018, 0.040), q.uniform(0.16, 0.23)
            bx("rm_bk", (1.64, y + w / 2, 1.2625 + h / 2), (0.14, w - 0.002, h), m[q.choice(("ti_must", "ti_sage", "ti_plum", "ti_navy", "ti_oat"))], r, 0.002)
            y += w

    def set(self, on=True, lamp=1.0, hall=1.0, leaf=1.0, win=1.0, near=0.0):
        show(self.obs, on)
        self.hall.data.energy, self.lamp.data.energy, self.win.data.energy, self.hall2.data.energy = (95.0 * hall, 13.0 * lamp, 7.0 * win, near) if on else (0, 0, 0, 0)
        if on:
            self.leaf.rotation_euler = (0, 0, -1.92 * leaf)


def allmats():
    m = moremats(mats())
    m["ti_night"], q = V.emit("ti_night", (0.050, 0.080, 0.160), 0.35)
    return m


# ---------------------------------------------------------------- playing it
class Player:
    """Me with my drum: on a strap in front of me in the street, on a stand in front of my bed at night."""
    UP, DOWN = V3((0, -0.435, 0.900)), 0.700                     # the skin's middle in my own metres; how high it is on the stand

    def __init__(self, m):
        self.m, p = m, me_(m)
        self.p, self.k = p, p.k
        self.d = Drum(m)
        self.s = [Stick(m, "stR"), Stick(m, "stL")]
        self.half, self.top = Stick(m, "stH", half=True), Stick(m, "stT", top=True)
        k, R = p.k, p.g.root
        q = [V3((-0.290, -0.435, 0.812)), V3((-0.262, -0.330, 0.960)), V3((-0.170, -0.185, 1.170)), V3((-0.122, -0.080, 1.318)), V3((-0.105, 0.050, 1.348)), V3((0, 0.104, 1.350))]
        L = q + [V3((-a.x, a.y, a.z)) for a in q[-2::-1]]
        P = [V3(tuple(a)) for a in _bend(L, 90)]
        rows = []
        for i, a in enumerate(P):                               # a flat strap
            t = (P[min(i + 1, 89)] - P[max(i - 1, 0)]).normalized()
            out = V3((a.x * 0.6, a.y - 0.02, 0.35 if a.z > 1.25 else 0.0)).normalized()
            w = t.cross(out).normalized()
            n = w.cross(t).normalized()
            rows.append([tuple(a + w * (0.020 * c) + n * (0.0035 * s)) for c, s in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        self.strap = D.loft("kit_strap", rows, m["ti_strap"], R)
        e = self.stand = H.empty("dr_stand")                     # crossed legs, a ring
        h = self.DOWN - Drum.HT
        B.torus("dr_ring", 0.170, 0.012, h - 0.006, m["ti_wood"], e, 1.0)
        for i in range(4):
            a = PI / 4 + i * PI / 2
            D.tube("dr_leg", [V3((0.205 * C(a), 0.205 * S(a), 0.0)), V3((0.165 * C(a), 0.165 * S(a), h))], 0.0125, m["ti_wood"], e)
        for i in range(2):
            a = PI / 4 + i * PI / 2
            D.tube("dr_leg", [V3((0.19 * C(a), 0.19 * S(a), 0.16 + 0.03 * i)), V3((-0.19 * C(a), -0.19 * S(a), 0.16 + 0.03 * i))], 0.0095, m["ti_wood"], e)
        self.sobs = [o for o in fam(e) if o.type != "EMPTY"]
        self.hide()

    def hide(self):
        self.p.hide(), self.d.set(), self.half.set(), self.top.set()
        for q in self.s:
            q.set()
        show(self.sobs, False), show([self.strap], False)
        self.stand.matrix_world = FAR

    def objs(self):
        return self.p.objs() + self.d.obs + self.s[0].obs + self.s[1].obs + self.half.obs + self.top.obs + self.sobs + [self.strap]

    def play(self, x, y, turn=0.0, z=0.0, lift=(0.0, 0.0), sit=False, drum=True, sticks=(True, True), hands=(None, None), lean=0.0, wear=True, hint=(0.70, 0.35, -0.60), half=False, **kw):
        """lift: how high the sticks are over the skin (right, left); hands: world matrices instead of holding a stick; half: the right stick is broken."""
        p, k = self.p, self.k
        if sit:
            lean = lean or 0.16
            z0 = z + Room.BZ_ + 0.028 - 0.365
            Ms = tr((x, y, z0 + p.off)) @ rot(turn, 4, "Z") @ rot(lean, 4, "X")
            Dw = tr((x, y, z)) @ rot(turn, 4, "Z") @ tr((0, -0.560, self.DOWN))
        else:
            Ms = tr((x, y, z)) @ rot(turn, 4, "Z") @ rot(lean, 4, "X")
            Dw = Ms @ tr(self.UP * k) @ rot(0.10, 4, "X")
        Mi = Ms.inverted()
        D0 = (Mi @ Dw).translation / k
        Hh, Sh = drumarms(k, lift, D0)
        R3 = Ms.to_3x3()
        W = []
        for i in range(2):
            if hands[i] is not None or not sticks[i]:
                W.append(hands[i])
                self.s[i].set()
                continue
            S0 = Sh[i]
            at, d = Ms @ (S0.translation * k), R3 @ (S0.to_3x3() @ V3((0, 0, 1)))
            f = R3 @ V3((-0.30 if i == 0 else 0.30, -0.90, 0.34))
            W.append(fist(i, tuple(at), tuple(d), tuple(f), k))
            Mst = tr(at) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
            if half and i == 0:
                self.s[i].set(), self.half.set(Mst)
            else:
                self.s[i].set(Mst)
        if not (half and sticks[0]):
            self.half.set()
        for i in range(2):
            p.g.hands[i].sign("fist" if sticks[i] and hands[i] is None else "hang")
        if sit:
            M = p.sit(x, y, turn, z0, hands=tuple(W), hint=hint, lean=lean, **kw)
            self.stand.matrix_world = tr((x, y, z)) @ rot(turn, 4, "Z") @ tr((0, -0.560, 0))
        else:
            M = p.stand(x, y, turn, z, hands=tuple(W), hint=hint, lean=lean, **kw)
            self.stand.matrix_world = FAR
        show(self.sobs, sit and drum), show([self.strap], drum and not sit and wear)
        self.d.set(Dw if drum else None)
        self.M = M
        return M


def world(M, k, p, f, n, i=0):
    """A hand matrix from a figure's own frame: M is where it stands (without its size), k its size."""
    R3 = M.to_3x3()
    return B.grip(tuple(M @ (V3(p) * k)), tuple(R3 @ V3(f)), tuple(R3 @ V3(n)))


class Leaves:
    """Lettuce in small pieces. set(i, M) one leaf; hide()."""

    def __init__(self, m, n=26):
        ms = [leafmesh(f"lv{i}", m, 30 + i, 0.115 + 0.012 * i, 0.150 + 0.010 * i, 0.30, 1.05) for i in range(6)]
        self.o = []
        for i in range(n):
            o = bpy.data.objects.new(f"lv_{i}", ms[i % 6])
            bpy.context.scene.collection.objects.link(o)
            self.o.append(o)
        self.hide()

    def hide(self):
        for o in self.o:
            o.matrix_world = FAR
            o.hide_render = o.hide_viewport = True

    def set(self, i, M):
        self.o[i].hide_render = self.o[i].hide_viewport = False
        self.o[i].matrix_world = M


class Lunch:
    """A bowl of dumplings, chopsticks, one dumpling on its way. bowl(M), sticks(M), bit(M): None hides."""

    def __init__(self, m):
        self.b, self.c, self.d = H.empty("ln_b"), H.empty("ln_c"), H.empty("ln_d")
        lathe("ln_bowl", [(0.0001, 0.004), (0.026, 0.004), (0.028, 0.0), (0.030, 0.0), (0.031, 0.008), (0.052, 0.026), (0.066, 0.056), (0.0675, 0.0565), (0.063, 0.052), (0.046, 0.026), (0.0001, 0.018)], m["ti_bowl"], self.b, (0, 0, 0), 48, False)
        lathe("ln_line", [(0.0672, 0.0480), (0.0682, 0.0500), (0.0686, 0.0530)], m["ti_red"], self.b, (0, 0, 0), 48, False)
        r = random.Random(2)
        for i in range(5):
            o = self._one(m, self.b)
            a = i * 1.26
            o.matrix_local = tr((0.026 * C(a), 0.026 * S(a), 0.046 + 0.006 * (i % 2))) @ rot(a + 1.2 + r.random(), 4, "Z") @ rot(0.25 * r.uniform(-1, 1), 4, "X")
        self._one(m, self.d)
        for s in (-1, 1):
            D.tube("ln_cs", [V3((s * 0.006, 0, -0.07)), V3((s * 0.007, 0, 0.0)), V3((s * 0.010, 0, 0.145))], 0.0026, m["ti_wood"], self.c)
        self.obs = [o for e in (self.b, self.c, self.d) for o in fam(e) if o.type != "EMPTY"]
        self.hide()

    @staticmethod
    def _one(m, par):
        """A dumpling: a half moon with a pleated edge."""
        nu, nv = 30, 16
        u, v = np.meshgrid(np.linspace(0, PI, nu), np.linspace(0, 2 * PI, nv, endpoint=False), indexing="ij")
        R = 0.0115 * np.sin(u) ** 0.6
        x = -0.026 * np.cos(u)
        y = R * np.cos(v) * 0.95
        z = R * np.sin(v) + 0.010 * np.sin(u) + np.clip(np.sin(v), 0, 1) ** 6 * (0.007 + 0.0016 * np.sin(u * 22)) * np.sin(u) ** 0.4
        f = [(i * nv + k, i * nv + (k + 1) % nv, (i + 1) * nv + (k + 1) % nv, (i + 1) * nv + k) for i in range(nu - 1) for k in range(nv)]
        return E.solid("ln_dump", np.stack([x, y, z], -1).reshape(-1, 3), f, m["ti_dump"], par)

    def hide(self):
        for e in (self.b, self.c, self.d):
            e.matrix_world = FAR
        show(self.obs, False)

    def set(self, b=None, c=None, d=None):
        for e, M in ((self.b, b), (self.c, c), (self.d, d)):
            show(fam(e), M is not None)
            e.matrix_world = FAR if M is None else M


def bench(m, name, par=None):
    e = H.empty(name, par)
    for i in range(3):
        bx(name + "_s", (0, -0.13 + 0.13 * i, 0.385), (1.90, 0.115, 0.030), m["ti_wood2"], e, 0.004)
    for x in (-0.78, 0.78):
        for y in (-0.14, 0.14):
            bx(name + "_l", (x, y, 0.185), (0.055, 0.055, 0.37), m["ti_wood"], e, 0.004)
        bx(name + "_c", (x, 0, 0.350), (0.05, 0.34, 0.04), m["ti_wood"], e, 0.004)
    return e

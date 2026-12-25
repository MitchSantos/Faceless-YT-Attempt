"""gott.py: the world of EP66, the new bridge (after the Devil's Bridge legends of the Alps). A gorge with one stone bridge over it, a village
in the first snow, a story cut out of black paper, a barn, and Toni: a Valais goat, black in front, white behind.
Green belongs to one man alone.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import basso as BS
import belle as BL
import bengal as B
import birch as BI
import boskop as BK
import boto as BT
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eier as X
import eire as E
import gogae as GO
import hag as H
import hameln as HA
import khlong as KH
import mere as ME
import ruban as RU
import soot as SO
import station as Q
import timber as TI
import umi as U
import varde as VD
import village as V
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, -500, -90))
bx, lathe, ease, fam, show = SO.bx, SO.lathe, KH.ease, KH.fam, KH.show


def _attr(name, rough, spec, key="tone"):
    """A material that takes its colour from the points."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    a = m.node_tree.nodes.new("ShaderNodeVertexColor")
    a.layer_name = key
    m.node_tree.links.new(a.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = rough, spec
    return m


def mats():
    keep = BK.mats()
    m = dict(keep)
    n = D.mat
    m.update(
        ghair=_attr("gt_hair", 0.62, 0.22), gskin=_attr("gt_skin", 0.55, 0.30), geye=_attr("gt_eye", 0.10, 0.65),
        ghorn=Q.gloss(n("gt_horn", (0.105, 0.082, 0.060), 0.5, (0.040, 0.031, 0.024), 46, 0.5), 0.42, 0.4), ghoof=Q.gloss(n("gt_hoof", (0.050, 0.041, 0.034), 0.5, (0.026, 0.021, 0.018), 60, 0.3), 0.40, 0.4),
        gbelt=n("gt_belt", (0.120, 0.052, 0.022), 0.6, (0.070, 0.030, 0.014), 70, 0.4), gbell=BS._lit(BI._metal(n("gt_bell", (0.520, 0.330, 0.110), 0.34, (0.300, 0.180, 0.060), 26, 0.12), 0.85), (0.52, 0.33, 0.11), 0.03),
    )
    return m


# ---------------------------------------------------------------- Toni
def _grid(name, V_, f, m, col=None, par=None, smooth=True):
    me = bpy.data.meshes.new(name)
    V_ = np.asarray(V_, np.float32)
    f = np.asarray(f, np.int32)
    k = f.shape[1]
    me.vertices.add(len(V_)), me.loops.add(f.size), me.polygons.add(len(f))
    me.vertices.foreach_set("co", V_.ravel()), me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, k, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.full(len(f), smooth))
    if col is not None:
        a = me.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate([col, np.ones((len(col), 1))], 1).astype(np.float32).ravel())
    me.update(), me.validate()
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = par
    return o


def _pelt(v, f, many, seed, length, lie, sag, width, seg=5, keep=None):
    """Hanging hair. length(p) metres, lie(p, n) wanted direction, sag 0..1 how fast it falls. Returns points (many, seg, 3), sides (many, 3), widths."""
    r = np.random.default_rng(seed)
    t = f[:, [0, 1, 2]] if f.shape[1] == 3 else np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    A, B_, C_ = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    nr = np.cross(B_ - A, C_ - A)
    ar = np.linalg.norm(nr, axis=1)
    if keep is not None:
        ar = ar * keep((A + B_ + C_) / 3)
    nr = nr / (np.linalg.norm(nr, axis=1)[:, None] + 1e-12)
    k = r.choice(len(t), many, p=ar / ar.sum())
    u, w = r.random((2, many))
    q = u + w > 1
    u[q], w[q] = 1 - u[q], 1 - w[q]
    p = A[k] + (B_[k] - A[k]) * u[:, None] + (C_[k] - A[k]) * w[:, None]
    n = nr[k]
    clump = np.stack([WFN(p, 26, seed + j) for j in range(3)], 1)
    d = lie(p, n) + clump * 0.42 + r.normal(size=(many, 3)) * 0.09
    d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
    d = d - np.minimum((d * n).sum(1) - 0.16, 0)[:, None] * n      # never into the skin
    d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
    L = length(p) * r.uniform(0.66, 1.12, many) * (1 + 0.35 * WFN(p, 34, seed + 7))
    P = np.zeros((many, seg, 3))
    P[:, 0] = p - n * 0.003
    q, g = d.copy(), np.array((0, 0, -1.0))
    wave = 0.10 * np.stack([WFN(p, 60, seed + 11), WFN(p, 60, seed + 12), 0 * L], 1)
    for j in range(1, seg):
        P[:, j] = P[:, j - 1] + q * (L / (seg - 1))[:, None]
        q = q + g * (sag * np.clip(L / 0.10, 0, 1.4) * 0.55)[:, None] + wave * (1 if j % 2 else -1)
        q = q - np.minimum((q * n).sum(1), 0)[:, None] * n * 0.85
        q /= np.linalg.norm(q, axis=1)[:, None] + 1e-9
    side = np.cross(P[:, -1] - P[:, 0], n)
    side /= np.linalg.norm(side, axis=1)[:, None] + 1e-9
    return P, side, width * (0.7 + 0.6 * r.random(many)), p


def WFN(p, f, seed):
    r = np.random.default_rng(seed)
    out = np.zeros(len(p))
    for _ in range(6):
        out += np.sin(p @ (r.normal(size=3) * f) + r.uniform(0, 6.3))
    return out / 6


def _blades(P, side, w):
    """Ribbons of the strands: points and quads."""
    n, s, _ = P.shape
    tap = np.interp(np.linspace(0, 1, s), (0, 0.5, 1), (1.0, 0.85, 0.12))
    off = side[:, None] * (w[:, None] * tap[None])[..., None]
    v = np.concatenate([(P - off).reshape(-1, 3), (P + off).reshape(-1, 3)])
    i = (np.arange(n)[:, None] * s + np.arange(s - 1)[None]).ravel()
    m = n * s
    return v, np.stack([i, i + 1, i + 1 + m, i + m], 1)


class Goat:
    """Toni. pose(M, yaw, pitch, roll of the head in radians (pitch + = nose down), jaw 0..1, chew -1..1 sideways, lids 0 open..1 shut, ears (l, r) -1 back..1 up,
    lift 0..1 = his right front foot, lie 0..1 = lying down). M: his feet, he looks along its -Y. .eye the point between the eyes, .nose, .H the head's matrix."""
    PB, PT = np.array((0, -0.215, 0.585)), np.array((0, -0.378, 0.915))
    REST = 0.52                                                 # how far the nose hangs down

    def __init__(self, m, fur=1.0, seed=3, bell=True):
        self.root = H.empty("gt_root")
        self.hd = H.empty("gt_head")
        z = np.load(__file__.rsplit("/tools/", 1)[0] + "/assets/horror/goatbody.npz")
        v, f = z["v"].astype(float) / 1e5 * 4, z["f"]
        z = np.load(__file__.rsplit("/tools/", 1)[0] + "/assets/horror/goathead.npz")
        hv, hf = z["v"].astype(float) / 1e5, z["f"]
        self.hv, self.j, self.l, hc = hv, z["j"].astype(float), z["l"].astype(float), z["c"].astype(float)
        BLK, WHT = np.array((0.0135, 0.0118, 0.0112)), np.array((0.600, 0.560, 0.480))
        # ---- the body: white behind a straight line, black before it
        line = lambda p: p[:, 1] - 0.035 - 0.05 * WFN(p, 9, 5) + 0.03 * (p[:, 2] - 0.5)    # noqa: E731
        col = lambda p: np.where((line(p) > 0)[:, None], WHT[None], BLK[None])    # noqa: E731
        shank = lambda p: np.clip((0.36 - p[:, 2]) / 0.10, 0, 1)    # noqa: E731

        def length(p):
            a = np.interp(p[:, 2], (0.0, 0.12, 0.26, 0.38, 0.50, 0.64, 0.72, 0.95), (0.018, 0.022, 0.034, 0.130, 0.215, 0.250, 0.200, 0.150))
            return a * np.where((p[:, 1] > 0.40) & (p[:, 2] > 0.56), 0.8, 1.0)

        def lie(p, n):
            back = np.where(p[:, 1] > -0.18, 0.18, 0.02)
            out = np.sign(p[:, 0]) * np.clip(np.abs(p[:, 0]) / 0.05, 0, 1)
            top = np.clip((p[:, 2] - 0.60) / 0.08, 0, 1) * (p[:, 1] > -0.2)
            return np.stack([out * (0.30 + 1.1 * top), back + 0 * out, -1.0 + 0.7 * top], 1)
        P, sd, w, p = _pelt(v, f, int(58000 * fur), seed, length, lie, 1.0, 0.00125, keep=lambda q: 0.55 + 1.0 * (q[:, 2] > 0.36))
        bv, bf = _blades(P, sd, w)
        r = np.random.default_rng(seed + 1)
        s_, n_ = P.shape[1], len(P)
        shade = np.interp(np.linspace(0, 1, s_), (0, 0.4, 1), (0.52, 0.92, 1.12))
        cb = (col(p) * (1 + 0.20 * WFN(p, 45, 21) + 0.13 * r.normal(size=n_)).clip(0.5, 1.5)[:, None])[:, None] * shade[None, :, None]
        cb = np.concatenate([cb.reshape(-1, 3)] * 2)
        self.rest = [v, bv]
        up = lambda q: np.clip(((q - self.PB) @ (self.PT - self.PB)) / ((self.PT - self.PB) @ (self.PT - self.PB)), 0, 1) * np.clip((0.02 - q[:, 1]) / 0.10, 0, 1)    # noqa: E731
        sm = lambda u: u * u * (3 - 2 * u)    # noqa: E731
        self.u = [sm(up(v)), np.tile(np.repeat(sm(up(p)), s_), 2)]
        knee = lambda q: np.clip((0.300 - q[:, 2]) / 0.065, 0, 1) * (q[:, 0] < 0) * (q[:, 1] < 0)    # noqa: E731
        self.kn = [sm(knee(v)), np.tile(np.repeat(sm(knee(p)), s_), 2)]
        leg = lambda q: np.clip((0.44 - q[:, 2]) / 0.12, 0, 1)    # noqa: E731
        self.lg = [sm(leg(v)), np.tile(np.repeat(sm(leg(p)), s_), 2)]
        self.fr = [v[:, 1] < 0, np.tile(np.repeat(p[:, 1] < 0, s_), 2)]
        self.obs = [_grid("gt_body", v, f, m["gskin"], col(v) * 0.55, self.root), _grid("gt_fur", bv, bf, m["ghair"], cb, self.root)]
        # ---- the head: short hair that runs from the nose to the poll, a fringe between the horns, a beard
        dark = hc[:, 0:1]
        skin = BLK * 1.2 * (1 - dark) + np.array((0.030, 0.026, 0.026)) * dark
        skin = skin * (1 - 0.6 * hc[:, 2:3])
        self.head = _grid("gt_face", hv, hf, m["gskin"], skin, self.hd)
        eye = lambda q: np.sqrt((np.abs(q[:, 0]) - 0.0405) ** 2 + (q[:, 1] + 0.070) ** 2 + (q[:, 2] - 0.0125) ** 2)    # noqa: E731
        beard = lambda q: (q[:, 2] < -0.072) & (q[:, 1] < -0.120) & (q[:, 1] > -0.205) & (np.abs(q[:, 0]) < 0.017)    # noqa: E731
        fringe = lambda q: (q[:, 2] > 0.050) & (q[:, 1] > -0.050) & (np.abs(q[:, 0]) < 0.030)    # noqa: E731

        def length(p):    # noqa: F811
            a = np.interp(p[:, 1], (-0.245, -0.20, -0.12, -0.05, 0.03), (0.004, 0.007, 0.014, 0.030, 0.075))
            a = np.where(beard(p), 0.125, np.where(fringe(p), 0.074, a))
            return np.where(eye(p) < 0.030, 0.0042, np.where((eye(p) < 0.062) & (p[:, 2] > 0.0), np.minimum(a, 0.012), a))

        def lie(p, n):    # noqa: F811
            q = np.stack([np.sign(p[:, 0]) * 0.12, 0.9 + 0 * p[:, 0], 0.20 - 0.45 * (p[:, 2] < 0.0)], 1)
            q[beard(p)] = (0, 0.30, -1.0)
            q[fringe(p)] = np.stack([-p[:, 0] * 9, -1.0 + 0 * p[:, 0], 0.40 + 0 * p[:, 0]], 1)[fringe(p)]
            return q
        nose = lambda q: ((q[:, 1] > -0.232) | (q[:, 2] > -0.012)) * (eye(q) > 0.0235) * (1 + 5.0 * beard(q) + 1.2 * fringe(q))    # noqa: E731
        P, sd, w, p = _pelt(hv, hf, int(26000 * fur), seed + 5, length, lie, 0.75, 0.00062, 4, keep=nose)
        bv, bf = _blades(P, sd, w)
        n_, s_ = len(P), P.shape[1]
        shade = np.interp(np.linspace(0, 1, s_), (0, 1), (0.7, 1.35))
        cb = (np.array((0.0150, 0.0128, 0.0120))[None] * (1 + 0.25 * r.normal(size=n_)).clip(0.4, 1.7)[:, None])[:, None] * shade[None, :, None]
        jb = np.clip((-0.0600 - p[:, 2]) / 0.004, 0, 1) * np.clip((-0.045 - p[:, 1]) / 0.07, 0, 1)
        self.hb, self.jb = bv, np.tile(np.repeat(jb, s_), 2)
        self.down = _grid("gt_down", bv, bf, m["ghair"], np.concatenate([cb.reshape(-1, 3)] * 2), self.hd)
        # ---- eyes: amber, the pupil a slot that lies on its side
        k, q = 72, 120
        self.eyes = []
        for s in (-1, 1):
            a, b = np.meshgrid(np.linspace(0, PI, k), np.linspace(0, 2 * PI, q, endpoint=False), indexing="ij")
            e = np.stack([np.sin(a) * np.cos(b), -np.cos(a), np.sin(a) * np.sin(b)], -1).reshape(-1, 3)       # the pole looks along -Y
            i = (np.arange(k - 1)[:, None] * q + np.arange(q)[None]).ravel()
            j = (np.arange(k - 1)[:, None] * q + (np.arange(q)[None] + 1) % q).ravel()
            x, z_ = e[:, 0], e[:, 2]
            front = e[:, 1] < 0
            slot = np.maximum(np.abs(x) - 0.40, 0) ** 2 + z_ ** 2 < 0.165 ** 2
            ring = np.sqrt(x * x + z_ * z_)
            am = np.array((0.560, 0.330, 0.070))[None] * (0.72 + 0.35 * np.abs(np.sin(13 * np.arctan2(z_, x))))[:, None] * np.interp(ring, (0.2, 0.62, 0.80), (1.15, 0.95, 0.45))[:, None]
            cc = np.where((front & slot)[:, None], 0.0015, np.where((front & (ring < 0.82))[:, None], am, np.array((0.045, 0.026, 0.014))[None]))
            o = _grid(f"gt_eye{s}", e * 0.0205, np.stack([i, j, j + q, i + q], 1), m["geye"], cc, self.hd)
            self.eyes.append(o)
        # ---- horns, ears
        for s in (-1, 1):
            p_ = D.bez([V3((s * 0.029, -0.004, 0.058)), V3((s * 0.040, 0.016, 0.150)), V3((s * 0.074, 0.090, 0.246)), V3((s * 0.128, 0.208, 0.272)), V3((s * 0.176, 0.310, 0.215))], 90)
            rows, side = [], V3((1, 0, 0))
            for i, a in enumerate(p_):
                u = i / 90
                t = (p_[min(i + 1, 90)] - p_[max(i - 1, 0)]).normalized()
                side = (side - t * side.dot(t)).normalized()
                b = t.cross(side)
                rr = 0.0200 * (1 - u) ** 0.72 + 0.0022
                rr *= 1 + 0.055 * (S(u * 78) > 0.2) * (1 - u) + 0.02 * S(u * 200)
                rows.append([a + side * (C(q_) * rr * 0.80) + b * (S(q_) * rr * 1.22) for q_ in [2 * PI * h / 28 for h in range(28)]])
            D.loft("gt_horn", rows, m["ghorn"], self.hd, cap=True)
        self.ears = []
        for s in (-1, 1):
            e = H.empty(f"gt_ear{s}", self.hd, (s * 0.046, 0.002, 0.018))
            rows = []
            for i in range(24):
                u = i / 23
                w_ = 0.026 * (S(PI * min(1, 0.16 + 0.84 * u)) ** 0.75) + 0.002
                rows.append([(0.150 * u, (h - 0.5) * 2 * w_, -0.030 * u * u - 0.55 * w_ * (1 - (2 * h - 1) ** 2) * (1 - 0.5 * u)) for h in np.linspace(0, 1, 15)])
            v_ = np.array(rows).reshape(-1, 3)
            v_[:, 0] *= s
            i = (np.arange(23)[:, None] * 15 + np.arange(14)[None]).ravel()
            g = np.stack([i, i + 1, i + 16, i + 15], 1)
            o = _grid("gt_earl", v_, g, m["gskin"], np.tile(BLK * 1.6, (len(v_), 1)), e)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.0035
            P, sd, w, p = _pelt(v_, g if s < 0 else g[:, ::-1], int(3200 * fur), seed + 9, lambda q: 0.020 + 0 * q[:, 0], lambda q, n: np.stack([s + 0 * q[:, 0], 0 * q[:, 0], -0.3 + 0 * q[:, 0]], 1), 0.8, 0.0005, 4)
            bv, bf = _blades(P, sd, w)
            _grid("gt_earf", bv, bf, m["ghair"], np.tile(BLK * 1.2, (len(bv), 1)), e)
            self.ears.append(e)
        # ---- hooves: two toes each
        self.feet = []
        for x, y in ((-0.076, -0.206), (0.076, -0.206), (-0.078, 0.316), (0.078, 0.316)):
            e = H.empty("gt_hoof", self.root, (x, y, 0))
            for s in (-1, 1):
                rows = []
                for z_, w_, a, b in ((0.000, 0.0165, -0.040, 0.022), (0.004, 0.0170, -0.040, 0.022), (0.024, 0.0155, -0.032, 0.022), (0.042, 0.0135, -0.022, 0.020), (0.050, 0.0100, -0.014, 0.014)):
                    ring_ = []
                    for h in range(26):
                        q_ = 2 * PI * h / 26
                        yy = (a + b) / 2 + C(q_) * (b - a) / 2
                        nar = 1 - 0.55 * max(0, -C(q_)) ** 1.5
                        ring_.append((s * 0.0175 + S(q_) * w_ * nar - s * 0.004 * max(0, -C(q_)), yy, z_))
                    rows.append(ring_)
                D.loft("gt_toe", rows, m["ghoof"], e)
            self.feet.append(e)
        # ---- a collar and a bell
        self.bell = None
        if bell:
            self.strap = H.empty("gt_strap", self.root)
            e = self.bell = H.empty("gt_bell", self.root)
            q_ = [(0.066 * C(a), 0.074 * S(a)) for a in [2 * PI * h / 60 for h in range(60)]]
            D.loft("gt_collar", [[(x * k_, y * k_, z_) for x, y in q_] for z_, k_ in ((-0.014, 1.02), (-0.013, 1.08), (0.013, 1.08), (0.014, 1.02))], m["gbelt"], self.strap, cap=False)
            rows = []
            for z_, a, b in ((0.0, 0.020, 0.013), (-0.006, 0.026, 0.018), (-0.034, 0.032, 0.022), (-0.062, 0.031, 0.022), (-0.066, 0.030, 0.021), (-0.060, 0.028, 0.019), (-0.010, 0.023, 0.015)):
                rows.append([(C(t) * a, S(t) * b, z_) for t in [2 * PI * h / 40 for h in range(40)]])
            D.loft("gt_bellb", rows, m["gbell"], e, cap=False)
            D.loft("gt_bellt", [[(C(t) * a, S(t) * b, 0.0004 * i) for t in [2 * PI * h / 40 for h in range(40)]] for i, (a, b) in enumerate(((0.020, 0.013), (0.001, 0.001)))], m["gbell"], e, cap=False)
            D.tube("gt_loop", D.bez([V3((-0.012, 0, 0)), V3((-0.012, 0, 0.024)), V3((0.012, 0, 0.024)), V3((0.012, 0, 0))], 16), 0.003, m["gbell"], e)
            D.tube("gt_clap", [V3((0, 0, -0.01)), V3((0, 0, -0.066))], 0.0035, m["ghorn"], e)
        self.all = [*fam(self.root), *fam(self.hd)]
        self.hide()

    def hide(self):
        self.root.matrix_world = self.hd.matrix_world = FAR

    def objs(self):
        return [o for o in self.all if o.type in ("MESH", "CURVE")]

    def pose(self, M, yaw=0.0, pitch=0.0, roll=0.0, jaw=0.0, chew=0.0, lids=0.0, ears=(0.0, 0.0), lift=0.0, lie=0.0, swing=0.0, neck=0.0, breath=0.0):
        M = Matrix(M)
        rn = lambda q: np.array((rot(yaw * 0.62 * q, 3, "Z") @ rot((-neck) * q, 3, "X") @ rot(roll * 0.3 * q, 3, "Y")))    # noqa: E731
        g = np.linspace(0, 1, 17)
        R = np.stack([rn(q) for q in g])
        ax = self.PT - self.PB
        c = np.zeros((17, 3))
        c[0] = self.PB
        for i in range(1, 17):
            c[i] = c[i - 1] + (R[i - 1] + R[i]) @ ax / 32
        down = -0.345 * lie
        kp = np.array((0, -0.196, 0.262))
        ka = np.array(rot(1.45 * lift, 3, "X"))                 # the shank folds back, the whole leg comes up
        for o, v, u, kn, lg, fr in zip(self.obs, self.rest, self.u, self.kn, self.lg, self.fr):
            q = v.copy()
            if breath:
                q[:, 0] *= 1 + breath * 0.02 * (1 - u)
            if lift > 0:
                p = kp + (v - kp) @ ka.T
                q = q * (1 - kn[:, None]) + p * kn[:, None]
                q[:, 2] += 0.045 * lift * np.where((v[:, 0] < 0) & (v[:, 1] < 0), lg, 0)
                q[:, 1] -= 0.045 * lift * np.where((v[:, 0] < 0) & (v[:, 1] < 0), lg, 0)
            if lie > 0:                                         # the legs fold under him, only the hair is seen
                z = np.maximum(q[:, 2] + down, 0.012 + 0.10 * np.clip(q[:, 2], 0, 0.36))
                q[:, 1] += np.where(fr, -0.15, -0.10) * lg * lie
                q[:, 0] *= 1 + 0.35 * lg * lie
                q[:, 2] = q[:, 2] * (1 - lie) + z * lie
            k = u > 1e-4
            if k.any():
                w = u[k] * 16
                i = np.minimum(w.astype(int), 15)
                t = (w - i)[:, None]
                Ru = R[i] * (1 - t[..., None]) + R[i + 1] * t[..., None]
                cu = c[i] * (1 - t) + c[i + 1] * t
                c0 = self.PB + ax * u[k][:, None]
                q[k] = cu + np.einsum("nij,nj->ni", Ru, v[k] - c0) + np.array((0, 0, down))
            o.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
            o.data.update()
        self.root.matrix_world = M
        for i, e in enumerate(self.feet):
            m_ = tr(e.location if False else V3((-0.076 if i % 2 == 0 else 0.076, -0.206, 0)) if i < 2 else V3((-0.078 if i % 2 == 0 else 0.078, 0.316, 0)))
            if i == 0 and lift > 0:
                m_ = tr((0, -0.045 * lift, 0.045 * lift)) @ tr(kp) @ rot(1.45 * lift, 4, "X") @ tr(-V3(kp)) @ m_
            if lie > 0.5:
                m_ = tr((0, -0.10 if i < 2 else -0.06, 0.004)) @ m_ @ rot(-0.9, 4, "X")
            e.matrix_world = M @ m_
        top = V3(c[-1]) + V3((0, 0, down))
        Hm = M @ tr(top) @ rot(yaw, 4, "Z") @ rot(self.REST + pitch - neck * 0.35, 4, "X") @ rot(roll, 4, "Y") @ tr((0, -0.006, 0.018))
        self.H = Hm
        self.hd.matrix_world = Hm
        hinge = np.array((0, -0.030, -0.030))
        ja = np.array(rot(0.42 * jaw, 3, "X") @ rot(0.16 * chew, 3, "Z"))
        v = self.hv
        a = hinge + (v - hinge) @ ja.T
        q = v + (a - v) * self.j[:, None]
        q[:, 2] -= 0.0235 * lids * self.l
        q[:, 1] -= 0.0030 * lids * self.l
        self.head.data.vertices.foreach_set("co", q.astype(np.float32).ravel()), self.head.data.update()
        b = self.hb
        a = hinge + (b - hinge) @ ja.T
        self.down.data.vertices.foreach_set("co", (b + (a - b) * self.jb[:, None]).astype(np.float32).ravel()), self.down.data.update()
        for s, o in zip((-1, 1), self.eyes):
            d = V3((s * 0.66, -0.75, 0.06)).normalized()
            z = (V3((0, 0, 1)) - d * d.z).normalized()
            x = (-d).cross(z)
            o.matrix_world = Hm @ (tr((s * 0.0400, -0.0735, 0.0128)) @ Matrix((x, -d, z)).transposed().to_4x4())
        for s, e, k in zip((-1, 1), self.ears, ears):
            e.matrix_world = Hm @ tr((s * 0.046, 0.002, 0.018)) @ rot(-s * (0.18 + 0.55 * k), 4, "Y") @ rot(s * (0.30 - 0.35 * k), 4, "Z") @ rot(0.5, 4, "X")
        if self.bell:
            i = 9
            A = M @ tr(V3(c[i]) + V3((0, 0, down))) @ Matrix(R[i].tolist()).to_4x4()
            ang = math.atan2(ax[1], ax[2])
            self.strap.matrix_world = A @ rot(-ang, 4, "X") @ Matrix.Diagonal((1.28, 1.30, 1, 1))
            p = A @ rot(-ang, 4, "X") @ V3((0, -0.100, -0.012))
            yw = M.to_euler().z + yaw * 0.5
            self.bell.matrix_world = tr(p) @ rot(yw, 4, "Z") @ rot(0.10 + swing, 4, "X") @ rot(swing * 0.6, 4, "Y") @ tr((0, 0, -0.018)) @ Matrix.Scale(1.25, 4)
        self.eye, self.nose = Hm @ V3((0, -0.085, 0.020)), Hm @ V3((0, -0.245, -0.035))
        return Hm


# ---------------------------------------------------------------- snow that can be switched on
_SNOW = []
HA_FONT = __file__.rsplit("/tools/", 1)[0] + "/assets/fonts/Inter-Black.otf"


def snowy(m, lo=0.42, hi=0.74, col=(0.640, 0.690, 0.780)):
    """Give a material snow on everything that faces up. snow(k) turns it on for all of them."""
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    g, sx, no, ad, mr, mu, w, mx = N("NewGeometry"), N("SeparateXYZ"), N("TexNoise"), N("Math"), N("MapRange"), N("Math"), N("Value"), N("MixRGB")
    ln(g.outputs["Normal"], sx.inputs[0])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 3.1, 5
    ln(g.outputs["Position"], no.inputs["Vector"])
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.36
    ln(no.outputs["Fac"], ad.inputs[0]), ln(sx.outputs["Z"], ad.inputs[2])
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = lo + 0.18, hi + 0.18
    ln(ad.outputs[0], mr.inputs["Value"])
    mu.operation = "MULTIPLY"
    ln(mr.outputs[0], mu.inputs[0]), ln(w.outputs[0], mu.inputs[1]), ln(mu.outputs[0], mx.inputs["Fac"])
    b = p.inputs["Base Color"]
    if b.is_linked:
        ln(b.links[0].from_socket, mx.inputs["Color1"])
    else:
        mx.inputs["Color1"].default_value = b.default_value
    mx.inputs["Color2"].default_value = (*col, 1)
    ln(mx.outputs[0], b)
    w.outputs[0].default_value = 0.0
    _SNOW.append(w.outputs[0])
    return m


def snow(k):
    for w in _SNOW:
        w.default_value = float(k)


def land_mats(m):
    """What the gorge and the village are made of. Nothing here is green."""
    n = D.mat
    rock = n("gt_rock", (0.430, 0.415, 0.405), 0.95, (0.235, 0.228, 0.232), 0.9, 0.7)
    turf = n("gt_turf", (0.170, 0.138, 0.078), 1.0, (0.095, 0.076, 0.046), 1.7, 0.7)
    m.update(rockg=snowy(rock, 0.30, 0.62), mount=n("gt_mount", (0.300, 0.340, 0.400), 1.0, (0.150, 0.170, 0.205), 0.045, 0.6), turf=snowy(turf, 0.10, 0.40), path_=snowy(n("gt_path", (0.200, 0.182, 0.158), 1.0, (0.130, 0.116, 0.100), 5.5, 0.6), 0.05, 0.35),
             snow_=n("gt_snow", (0.660, 0.710, 0.800), 0.72, (0.590, 0.650, 0.760), 9.0, 0.10),
             newst=snowy(BZ.blocks("gt_new", (0.400, 0.392, 0.372), (0.325, 0.320, 0.308), (0.190, 0.185, 0.178), 0.62, 0.30, 0.7), 0.35, 0.65), oldst=snowy(BZ.blocks("gt_old", (0.150, 0.138, 0.120), (0.108, 0.100, 0.088), (0.058, 0.052, 0.046), 0.52, 0.27, 1.1), 0.35, 0.65),
             ringn=snowy(n("gt_ring", (0.450, 0.440, 0.415), 0.9, (0.340, 0.333, 0.318), 3.2, 0.5), 0.4, 0.7), ringo=snowy(n("gt_ringo", (0.170, 0.156, 0.135), 0.95, (0.098, 0.090, 0.080), 3.2, 0.9), 0.4, 0.7),
             deckn=snowy(BZ.blocks("gt_deck", (0.300, 0.290, 0.270), (0.225, 0.218, 0.204), (0.120, 0.114, 0.104), 0.34, 0.24, 0.9, True), 0.1, 0.4),
             logs_=snowy(U._wood("gt_logs", (0.150, 0.088, 0.048), (0.074, 0.043, 0.025), "x", 1.1, 0.6), 0.45, 0.75), logsy=snowy(U._wood("gt_logy", (0.140, 0.082, 0.045), (0.070, 0.040, 0.023), "y", 1.1, 0.6), 0.45, 0.75),
             grey_=snowy(U._wood("gt_grey", (0.190, 0.170, 0.148), (0.105, 0.092, 0.080), "z", 1.0, 0.7), 0.45, 0.75), dark_=U._wood("gt_dark", (0.090, 0.054, 0.031), (0.046, 0.027, 0.016), "z", 1.0, 0.5),
             lime_=snowy(BS.old_plaster("gt_lime", (0.560, 0.530, 0.470), (0.500, 0.465, 0.405), (0.410, 0.370, 0.315)), 0.45, 0.75), slate=snowy(n("gt_slate", (0.090, 0.092, 0.100), 0.7, (0.052, 0.054, 0.060), 14, 0.8), 0.20, 0.45),
             black_=n("gt_black", (0.004, 0.004, 0.005), 1.0), winw2=V.emit("gt_winw2", (1.0, 0.66, 0.32), 0.85)[0], shutr=n("gt_shut", (0.300, 0.050, 0.034), 0.7, (0.210, 0.034, 0.024), 20, 0.3), winw=V.emit("gt_winw", (1.0, 0.62, 0.26), 1.5)[0], wind=Q.gloss(n("gt_wind", (0.030, 0.038, 0.050), 0.1), 0.08, 0.5),
             fir=n("gt_fir", (0.040, 0.050, 0.058), 1.0, (0.022, 0.028, 0.034), 6, 0.4), firs=snowy(n("gt_firs", (0.044, 0.054, 0.062), 1.0, (0.022, 0.028, 0.034), 6, 0.4), 0.10, 0.60), whitep=n("gt_whitep", (0.70, 0.69, 0.66), 0.6, (0.62, 0.61, 0.58), 20, 0.05),
             redp=n("gt_redp", (0.420, 0.030, 0.022), 0.5, (0.340, 0.022, 0.016), 14, 0.05), inkk=n("gt_ink", (0.022, 0.022, 0.024), 0.8), steel_=BI._metal(n("gt_steel", (0.30, 0.30, 0.31), 0.45, (0.20, 0.20, 0.21), 30, 0.1), 0.8),
             foam=n("gt_foam", (0.560, 0.640, 0.700), 0.6, (0.150, 0.215, 0.270), 0.42, 0.8))
    return m


def _lip(x, a):
    return 0.30 * np.sin(x * 2.9 + a) * np.sin(x * 1.7 + 2 * a) + 0.17 * np.sin(x * 6.3 + 3 * a) + 0.09 * np.sin(x * 13.7 + a)


def edge0(x):
    """Where the village ends."""
    x = np.asarray(x, float)
    k = np.clip((np.abs(x) - 2.1) / 2.5, 0, 1)
    return 0.05 + k * (1.3 * np.sin(x * 0.55 + 0.6) + 0.8 * np.sin(x * 1.23) - 0.5 - 0.02 * np.abs(x) + _lip(x, 1.0))


def edge1(x):
    x = np.asarray(x, float)
    k = np.clip((np.abs(x) - 2.1) / 2.5, 0, 1)
    return SPAN - 0.05 + k * (1.2 * np.sin(x * 0.47 + 2.6) + 0.8 * np.sin(x * 1.05 + 1.0) + 0.7 + _lip(x, 4.0))


SPAN, HW = 16.0, 1.62                                           # the gap, half the width of the bridge between its walls


def deck(y):
    """The road over the bridge: a slow hump."""
    y = np.asarray(y, float)
    u = np.clip(y / SPAN, 0, 1)
    return 1.05 * np.sin(PI * u) ** 1.35


def hill0(x, y):
    """Ground on the village side."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    a = np.clip((np.abs(x) - 7) / 30, 0, 1.6)
    return 9.0 * a ** 1.5 + 0.10 * np.sin(x * 0.9 + 1) * np.sin(y * 0.7) * np.clip((np.abs(x) - 3) / 3, 0, 1)


def hill1(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = np.clip(y - SPAN - 2.5, 0, 80)
    return 0.085 * d + np.clip(d - 26, 0, 80) * 0.42 + 6.0 * np.clip((np.abs(x) - 12) / 30, 0, 1.4) ** 1.4 + 0.12 * np.sin(x * 0.8) * np.sin(y * 0.6) * np.clip((np.abs(x) - 3) / 3, 0, 1)


def _rough(P, k, seed):
    """Broken rock: ledges and cracks, pushed along the second axis."""
    out = np.zeros(len(P))
    r = np.random.default_rng(seed)
    for f, a in ((0.16, 0.9), (0.37, 0.55), (0.9, 0.38), (2.1, 0.26), (4.6, 0.13)):
        q = np.zeros(len(P))
        for _ in range(5):
            q += np.sin(P @ (r.normal(size=3) * f * np.array((1.0, 1.0, 1.7))) + r.uniform(0, 6.3))
        out += a * (np.abs(q / 2.2) * 2 - 0.9)
    return out * k


def fir_mesh(m, seed=1, h=9.0):
    """A dark spruce, tier under tier, drooping."""
    r = random.Random(seed)
    v, f = [], []
    n = 17
    for j in range(n):
        u = j / (n - 1)
        z, w = h * (0.10 + 0.88 * u), h * 0.21 * (1 - u) ** 0.85 + 0.05
        k = 22
        b = len(v)
        v.append((0, 0, z + h * 0.075))
        for i in range(k):
            a = 2 * PI * i / k + j
            q = w * (1.0 if i % 2 else 0.52) * r.uniform(0.85, 1.12)
            v.append((C(a) * q, S(a) * q, z - q * (0.42 if i % 2 else 0.20)))
        f += [(b, b + 1 + i, b + 1 + (i + 1) % k) for i in range(k)]
    k = len(v)
    v += [(0.13 * C(a), 0.13 * S(a), z) for z in (-0.6, h * 0.3) for a in [2 * PI * i / 8 for i in range(8)]]
    f += [(k + i, k + (i + 1) % 8, k + 8 + (i + 1) % 8, k + 8 + i) for i in range(8)]
    me = bpy.data.meshes.new("gt_fir")
    me.from_pydata(v, [], f)
    me.materials.append(m)
    return me


class Bridge:
    """The bridge from y = 0 to y = SPAN. old: only the two stumps are left. Fingerprints in the wall on the right (x > 0), y about 6."""

    def __init__(self, m, old=False):
        e = self.root = H.empty("br_old" if old else "br_new")
        r = random.Random(4 + old)
        ys = np.linspace(0, SPAN, 97)
        rise, foot = 5.4, -6.6                                  # the arch, underneath

        def low(y):
            u = np.clip((np.asarray(y, float) - SPAN / 2) / (SPAN / 2 - 0.35), -1, 1)
            return foot + rise * np.sqrt(np.clip(1 - np.abs(u) ** 2.2, 0, 1)) + 0.25
        self.low = low
        gone = (4.3, 12.0) if old else (99, 99)
        st, ring = m["oldst" if old else "newst"], m["ringo" if old else "ringn"]
        hw = HW + 0.34
        for a, b in (((0, gone[0]), (gone[1], SPAN)) if old else ((0, SPAN),)):
            n = max(8, int((b - a) * 7))
            for s in (-1, 1):
                rows = []
                for j in range(15):
                    row = []
                    for i in range(n + 1):
                        y = a + (b - a) * i / n
                        if old and j < 14:                      # the torn end
                            y += 0.55 * S(j * 2.1 + s) * max(0, 1 - (gone[0] - y if a == 0 else y - gone[1]) / 1.2) * (1 if a == 0 else -1)
                        z0, z1 = float(low(y)) + 0.42, float(deck(y)) + 0.02
                        row.append((s * hw, y, z0 + (z1 - z0) * j / 14))
                    rows.append(row)
                D.loft("br_side", rows, st, e, cap=False, closed=False)
            rows = [[(x, a + (b - a) * i / n, float(deck(a + (b - a) * i / n)) + 0.012 * noise.noise((x * 1.7, i * 0.3, 3))) for x in np.linspace(-hw, hw, 13)] for i in range(n + 1)]
            D.loft("br_deck", rows, m["deckn"], e, cap=False, closed=False)
            it = []
            t = np.linspace(0, 1, 39)
            Y = SPAN / 2 - (SPAN / 2 - 0.35) * np.cos(PI * t)
            for y0, y1 in zip(Y, Y[1:]):                        # the ring of the arch, stone by stone
                if old and not (y1 < gone[0] + 0.3 or y0 > gone[1] - 0.3):
                    continue
                if not (a - 0.1 <= y0 and y1 <= b + 0.6):
                    continue
                p, q = V3((0, y0, float(low(y0)))), V3((0, y1, float(low(y1))))
                d = q - p
                ang = math.atan2(d.z, d.y)
                it.append((tr((p + q) / 2) @ rot(ang, 4, "X") @ tr((0, 0, 0.21)), (2 * hw + 0.10 + r.uniform(-0.02, 0.03), d.length + 0.02, 0.50 + r.uniform(-0.03, 0.03))))
            BZ.boxes("br_ring", it, ring, e)
        if old:                                                 # rubble where it broke off
            for i in range(30):
                far = i % 2
                y = (gone[1] + r.uniform(-0.1, 1.3)) if far else (gone[0] - r.uniform(-0.1, 1.3))
                o = bpy.data.objects.new("br_rub", D.rock_mesh(random.Random(i), ring, 0.7))
                bpy.context.scene.collection.objects.link(o)
                o.parent, o.location = e, (r.uniform(-hw, hw), y, float(deck(y)) - 0.05 - 0.30 * r.random())
                o.scale, o.rotation_euler = [r.uniform(0.14, 0.42)] * 3, (r.random() * 6, r.random() * 6, r.random() * 6)
        self.caps = []
        for s in (-1, 1):                                       # the two low walls
            it, cp = [], []
            y = -0.55
            while y < SPAN + 0.5:
                ln = r.uniform(0.72, 0.95)
                if not (old and gone[0] - 1.3 < y + ln / 2 < gone[1] + 1.3):
                    z, z1 = float(deck(y)), float(deck(y + ln))
                    ang = math.atan2(z1 - z, ln)
                    M = tr((s * (HW + 0.17), y + ln / 2, (z + z1) / 2)) @ rot(ang, 4, "X")
                    it.append((M @ tr((0, 0, 0.36)), (0.34 + 0.008 * (len(it) % 2), ln + 0.12, 0.86 + 0.006 * (len(it) % 2))))
                    cp.append((M @ tr((0, 0, 0.86)) @ rot(r.uniform(-0.008, 0.008), 4, "Y"), (0.46, ln - 0.012, 0.15)))
                y += ln
            BZ.boxes("br_wall", it, st, e), BZ.boxes("br_cap", cp, ring, e)
            if not old:
                rows = []                                       # the snow that lies on them
                for y_ in np.linspace(-0.55, SPAN + 0.5, 150):
                    z = float(deck(y_)) + 0.925
                    rows.append([(s * (HW + 0.17) + C(a) * 0.235, y_, z + max(0.0, S(a)) ** 0.7 * (0.115 + 0.025 * noise.noise((y_ * 0.8, s, a)))) for a in np.linspace(0, PI, 15)])
                self.caps.append(D.loft("br_snow", rows, m["snow_"], e, cap=False, closed=False))
        if not old:
            self.prints(m, e)

    def prints(self, m, e):
        """Somebody very large took hold of the wall while it was still soft: four fingertips on the inside."""
        y0, y1, nx, nz = 5.05, 7.35, 640, 230
        Y, Z = np.meshgrid(np.linspace(y0, y1, nx), np.linspace(0.02, 0.775, nz))
        y, z = Y.ravel(), Z.ravel()
        d = np.zeros(len(y))
        self.tips = []
        for i, (cy, cz, h, tl) in enumerate(((5.42, 0.46, 0.62, 0.10), (5.92, 0.38, 0.72, 0.03), (6.42, 0.40, 0.70, -0.03), (6.90, 0.50, 0.56, -0.12))):
            u, w = (y - cy) - tl * (z - cz), z - cz
            a = np.sqrt((u / 0.205) ** 2 + (np.where(w < 0, w / (h * 0.52), w / 0.9)) ** 2)
            k = np.clip((1.0 - a) / 0.30, 0, 1)
            k = k * k * (3 - 2 * k)
            cw = -0.06 + 0.02 * i
            q = np.sqrt((u * 1.25 + 0.05 * (w - cw) * (1 if i % 2 else -1)) ** 2 + ((w - cw) * np.where(w > cw, 0.62, 1.0)) ** 2)
            q = q + 0.012 * np.sin(9 * u + 5 * w + i) + 0.006 * np.sin(31 * w + 17 * u)
            ridge = np.sin(2 * PI * q / 0.0300)
            d += k * (0.040 + 0.0105 * ridge * np.clip(k * 1.4, 0, 1)) - 0.016 * np.exp(-((a - 1.05) / 0.10) ** 2)
            self.tips.append(V3((HW - 0.047, cy, float(deck(cy)) + cz)))
        edge = np.clip(np.minimum(np.minimum(y - y0, y1 - y), np.minimum(z - 0.02, 0.80 - z)) / 0.05, 0, 1)
        x = HW - 0.075 * edge + 0.02 * (1 - edge) + d * edge + 0.004 * WFN(np.stack([y * 9, z * 9, 0 * y], 1), 1.0, 5)
        v = np.stack([x, y, z + deck(y)], 1)
        i = (np.arange(nz - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel()
        self.panel = _grid("br_print", v, np.stack([i, i + nx, i + nx + 1, i + 1], 1), m["softst"], None, e)

    def set(self, on, snow_=0.0):
        show(fam(self.root), on)
        if on:
            show(self.caps, snow_ > 0.5)


class Gorge:
    """Two cliffs, the river between them, mountains behind, the school on the other side. set(t, on, snow, bridge "old"|"none"|"new", fog 0..1)."""
    SCHOOL = V3((6.6, 31.0, 0))

    def __init__(self, m, rng):
        e = self.root = H.empty("go_root")
        m["softst"] = D.mat("gt_soft", (0.400, 0.390, 0.368), 0.88, (0.330, 0.322, 0.304), 7.0, 0.25)
        X_ = np.concatenate([np.linspace(-70, -14, 60), np.linspace(-13.6, 13.6, 160), np.linspace(14, 70, 60)])
        for side in (0, 1):
            ed = edge0(X_) if side == 0 else edge1(X_)
            rows, n = [], 64                                    # the ground, away from the edge
            for j in range(n):
                u = (j / (n - 1)) ** 1.9
                y = ed - 62 * u if side == 0 else ed + 95 * u
                z = hill0(X_, y) if side == 0 else hill1(X_, y)
                rows.append(np.stack([X_, y, z - 0.012], 1))
            v = np.concatenate(rows)
            k = len(X_)
            i = (np.arange(n - 1)[:, None] * k + np.arange(k - 1)[None]).ravel()
            _grid("go_land", v, np.stack([i, i + 1, i + 1 + k, i + k] if side else [i, i + k, i + 1 + k, i + 1], 1), m["turf"], None, e)
            n, rows = 74, []                                    # the cliff: broken faces, not a cloth
            q_ = np.random.default_rng(31 + side)
            X2 = np.concatenate([np.linspace(-70, -14, 60), np.linspace(-13.6, 13.6, 116), np.linspace(14, 70, 60)])
            for j in range(n):
                q = (j / (n - 1)) ** 1.25
                x2 = X2 + q_.uniform(-0.085, 0.085, len(X2)) * (1.0 if j else 0.0)
                e2 = edge0(x2) if side == 0 else edge1(x2)
                z = (hill0(x2, e2) if side == 0 else hill1(x2, e2)) * (1 - q) - 0.012 - 34 * q + q_.uniform(-0.12, 0.12, len(X2)) * min(1, j / 2)
                P = np.stack([x2, e2 + 40 * side, z], 1)
                b = np.clip(q * 14, 0, 1) * np.where(np.abs(x2) < 2.2, 0.35, 1.0)
                ledge = 0.55 * (np.floor(z / 1.35 + 0.35 * np.sin(x2 * 0.7)) * 1.35 - z) * np.clip(q * 10, 0, 1)
                r_ = (_rough(P, 1.0, 6 + side) + ledge + q_.uniform(-0.07, 0.07, len(X2))) * b + 2.6 * q
                rows.append(np.stack([x2, e2 + (r_ if side == 0 else -r_), z], 1))
            v = np.concatenate(rows)
            k2 = len(X2)
            i = (np.arange(n - 1)[:, None] * k2 + np.arange(k2 - 1)[None]).ravel()
            tri = np.concatenate([np.stack([i, i + k2, i + 1 + k2], 1), np.stack([i, i + 1 + k2, i + 1], 1)])
            o = _grid("go_cliff", v, tri if side else tri[:, ::-1], m["rockg"], None, e, False)
        V.grid("go_river", 90, 50, lambda u, w: (-70 + 140 * u, 1 + 14 * w, -31 + 0.5 * V.nz((u * 60).ravel(), (w * 9).ravel(), 0.9).reshape(np.shape(u))), m["foam"]).parent = e
        for sd, (y, hh, x0) in enumerate(((95, 46, 0), (150, 88, 20), (175, 100, -40), (-104, 40, 0), (-160, 92, 0))):       # mountains
            xs = np.linspace(-190, 190, 150)
            rows = []
            for j in range(30):
                q = j / 29
                top = hh * (0.62 + 0.42 * np.sin(xs * 0.021 + sd * 2 + 0.4) + 0.20 * np.sin(xs * 0.06 + sd) + 0.10 * np.sin(xs * 0.17 + 3 * sd))
                P = np.stack([xs, np.full(150, y - math.copysign(40, y) * (1 - q) ** 0.8), top * q ** 1.2], 1)
                P[:, 2] += _rough(P * 0.35, 5.0, 20 + sd) * S(PI * min(0.98, q * 0.9 + 0.05))
                rows.append(P)
            v = np.concatenate(rows)
            i = (np.arange(29)[:, None] * 150 + np.arange(149)[None]).ravel()
            _grid("go_mount", v, np.stack([i, i + 1, i + 151, i + 150], 1), m["mount"], None, e)
        spots = []
        r = random.Random(12)
        for _ in range(420):
            far = r.random() < 0.72
            x = r.uniform(-60, 60)
            y = r.uniform(SPAN + 4, SPAN + 66) if far else r.uniform(-50, -4)
            if (far and (abs(x) < 4.5 or (0 < x < 14 and 22 < y < 42) or (abs(x) < 13 and y < 44 and r.random() < 0.8))) or (not far and abs(x) < 17):
                continue
            z = float(hill1(x, y) if far else hill0(x, y))
            spots.append((x, y, z, r.uniform(0.6, 1.15), r.uniform(0, 6.3)))
        W.scatter("go_firs", fir_mesh(m["firs"], 3, 9.0), spots).parent = e
        self.school(m, e)
        self.new, self.old = Bridge(m), Bridge(m, True)
        self.sign(m, e)
        self.puffs = E.Puffs("go_mist", 26, 2.2)
        q = np.random.default_rng(9)
        self.at = np.stack([q.uniform(-26, 26, 26), q.uniform(2, 14, 26), q.uniform(-15, -5, 26), q.uniform(4.0, 8.0, 26)], 1)
        self.all = fam(e)

    def school(self, m, par):
        c = self.SCHOOL
        z = float(hill1(c.x, c.y)) - 0.1
        e = H.empty("sc_root", par, (c.x, c.y, z))
        bx("sc_wall", (0, 0, 2.4), (9.0, 6.0, 4.9), m["lime_"], e, 0.0)
        for s in (-1, 1):
            o = bx("sc_roof", (0, 0, 0), (9.9, 4.05, 0.22), m["slate"], e, 0.0)
            o.matrix_local = tr((0, s * 1.62, 5.95)) @ rot(-s * 0.60, 4, "X")
        D.loft("sc_gab", [[(4.49, -3.0, 4.8), (4.49, 3.0, 4.8), (4.49, 0, 6.9)], [(-4.49, -3.0, 4.8), (-4.49, 3.0, 4.8), (-4.49, 0, 6.9)]], m["lime_"], e)
        for x in (-3.3, -1.65, 1.65, 3.3):
            for h in (1.35, 3.55):
                bx("sc_win", (x, -3.02, h), (0.86, 0.04, 1.20), m["winw"], e, 0.0), bx("sc_mull", (x, -3.05, h), (0.05, 0.03, 1.20), m["whitep"], e, 0.0), bx("sc_mull", (x, -3.05, h + 0.1), (0.86, 0.03, 0.05), m["whitep"], e, 0.0)
        bx("sc_door", (0, -3.03, 1.15), (1.3, 0.05, 2.3), m["dark_"], e, 0.0)
        bx("sc_board", (0, -3.07, 2.78), (2.7, 0.05, 0.52), m["whitep"], e, 0.0)
        K.text("sc_txt", "SCHOOL", 0.40, m["inkk"], (0, -3.11, 2.64), (PI / 2, 0, 0), e, 0.01, HA_FONT)
        bx("sc_tow", (0, -0.6, 7.7), (1.5, 1.5, 2.0), m["lime_"], e, 0.0)
        lathe("sc_spire", [(1.30, 0.0), (0.55, 1.1), (0.02, 3.2)], m["slate"], e, (0, -0.6, 8.7), 4)
        bx("sc_bell", (0, -1.36, 7.85), (0.7, 0.04, 1.0), m["inkk"], e, 0.0)
        rows = []
        for u in np.linspace(0, 1, 40):
            x0, y = c.x * u ** 1.6, SPAN - 0.2 + (c.y - 3.1 - SPAN) * u
            rows.append([(x0 + k, y, float(hill1(x0 + k, y)) + 0.025) for k in np.linspace(-1.3, 1.3, 9)])
        D.loft("sc_path", rows, m["path_"], par, cap=False, closed=False)

    def sign(self, m, par):
        """BRIDGE OUT."""
        e = self.board = H.empty("sg_root", par, (0.0, -1.15, 0.0))
        for s in (-1, 1):
            bx("sg_post", (s * 0.92, 0, 0.62), (0.08, 0.08, 1.26), m["grey_"], e, 0.004)
        for k in range(9):
            bx("sg_bar", (-0.98 + 0.245 * k, -0.050, 0.42), (0.245, 0.024, 0.16), m["redp"] if k % 2 else m["whitep"], e, 0.0)
        bx("sg_board", (0, -0.055, 0.96), (1.70, 0.028, 0.66), m["whitep"], e, 0.004)
        K.text("sg_t1", "BRIDGE OUT", 0.215, m["redp"], (0, -0.075, 1.035), (PI / 2, 0, 0), e, 0.004, HA_FONT)
        K.text("sg_t2", "New bridge in 2 years", 0.125, m["inkk"], (0, -0.075, 0.800), (PI / 2, 0, 0), e, 0.004, HA_FONT)

    def set(self, t=0.0, on=True, snow_=0.0, bridge="new", fog=0.35, cam=None, sign=False, col=(0.52, 0.60, 0.68)):
        show(self.all, on)
        self.new.set(on and bridge == "new", snow_), self.old.set(on and bridge == "old")
        show(fam(self.board), on and sign)
        if on:
            snow(snow_)
        if on and cam is not None and fog > 0:
            for i, (x, y, z, r) in enumerate(self.at):
                up = z + 13.0 * max(0.0, fog - 0.5) + 0.5 * S(0.3 * t + i)
                self.puffs.set(i, (float(x + 0.35 * t * (1 if i % 2 else 0.6)), float(y), float(up)), cam, float(r), 0.42 * min(1.0, fog * 1.4), col, 0.0)
        else:
            self.puffs.hide()




# ---------------------------------------------------------------- his tracks: a shoe, a hoof
STEP = 0.62


def track(y):
    """Where he walked: over the bridge, through the village, to the barn."""
    y = np.asarray(y, float)
    return 0.10 * np.sin(y * 0.42 + 0.5) + 0.06 * np.sin(y * 1.1) - 0.02


def steps(y0, y1):
    """(x, y, turn, kind) of every print between y0 and y1; he comes toward -Y. The hoof is his left foot."""
    out = []
    for k in range(math.ceil(y0 / STEP), math.floor(y1 / STEP) + 1):
        y = k * STEP
        kind = "shoe" if k % 2 else "hoof"
        dx = (float(track(y + 0.1)) - float(track(y - 0.1))) / 0.2
        s = -1 if kind == "shoe" else 1
        out.append((float(track(y)) + s * 0.092, y, math.atan(dx) + s * 0.10, kind))
    return out


def dent(x, y, seed=0):
    """How deep the snow is pressed in (0..1) at the points x, y, and the little wall pushed up round it."""
    d, w = np.zeros(len(x)), np.zeros(len(x))
    ys = steps(float(y.min()) - 0.4, float(y.max()) + 0.4)
    for px, py, a, kind in ys:
        q = np.where((np.abs(x - px) < 0.20) & (np.abs(y - py) < 0.27))[0]
        if not len(q):
            continue
        X_, Y = x[q] - px, y[q] - py
        u, v = -(Y * C(a) - X_ * S(a)), X_ * C(a) + Y * S(a)    # u runs toward the toes (-Y), v to his left
        if kind == "shoe":
            c = np.interp(u, (-0.15, 0.0, 0.17), (0.006, 0.0, 0.010))
            h = np.interp(u, (-0.155, -0.150, -0.120, -0.070, -0.040, 0.020, 0.080, 0.130, 0.158, 0.170), (0.0, 0.018, 0.034, 0.034, 0.027, 0.036, 0.047, 0.042, 0.022, 0.0))
            sd = np.abs(v - c) - h
            far = np.maximum(np.maximum(-0.153 - u, u - 0.166), 0)
            sd = np.where(far > 0, np.hypot(np.maximum(sd, 0), far) + 0.004, sd)
            deep = np.where((u > -0.062) & (u < -0.018), 0.72, 1.0)
            sole = 0.05 * np.sin(u * 420) * (u > 0.0)
            k = np.clip(0.5 - sd / 0.011, 0, 1) * (deep + sole)
        else:
            k, sd = np.zeros(len(u)), np.full(len(u), 9.0)
            for s in (-1, 1):                                   # two toes that spread a little
                vv = s * v - 0.0075 - 0.13 * np.clip(u + 0.02, 0, 1)
                h0 = np.interp(u, (-0.088, -0.080, -0.046, 0.000, 0.046, 0.082, 0.098), (0.0, 0.020, 0.035, 0.036, 0.029, 0.014, 0.003))
                e = np.maximum(-vv, vv - h0)
                far = np.maximum(np.maximum(-0.086 - u, u - 0.097), 0)
                e = np.where(far > 0, np.hypot(np.maximum(e, 0), far) + 0.004, e)
                sd = np.minimum(sd, e)
                k = np.maximum(k, np.clip(0.5 - e / 0.010, 0, 1))
        d[q] = np.maximum(d[q], k)
        w[q] = np.maximum(w[q], np.exp(-((sd - 0.020) / 0.013) ** 2) * (k < 0.4))
    return d, w


def carpet(name, m, y0, y1, half, base, fine=None, par=None, deep=0.085, step=0.012):
    """Fresh snow with the tracks in it. fine: (y0, y1) where one looks closely. base(x, y): the ground under it."""
    xs = np.concatenate([np.linspace(-half, -0.42, max(8, int((half - 0.42) / 0.05))), np.arange(-0.41, 0.411, 0.0055 if fine else step), np.linspace(0.42, half, max(8, int((half - 0.42) / 0.05)))])
    ys = np.arange(y0, y1, step)
    if fine:
        ys = np.concatenate([ys[ys < fine[0]], np.arange(fine[0], fine[1], 0.0052), ys[ys > fine[1]]])
    X_, Y = np.meshgrid(xs, ys)
    off = track(Y) * np.clip(1 - (np.abs(X_) - 0.42) / (half - 0.42), 0, 1)       # the fine part follows the tracks
    X_ = X_ + off
    x, y = X_.ravel(), Y.ravel()
    d, w = dent(x, y)
    z = deep + 0.012 * WFN(np.stack([x, y, 0 * x], 1), 2.3, 3) + 0.004 * WFN(np.stack([x, y, 0 * x], 1), 11, 4) + 0.0011 * WFN(np.stack([x * 0.81 + y * 0.59, y * 0.81 - x * 0.59, 0.31 * x], 1), 43, 8) + 0.0007 * WFN(np.stack([x * 0.34 - y * 0.94, y * 0.34 + x * 0.94, 0.47 * y], 1), 91, 11)
    z = z * np.clip((half + 0.02 - np.abs(x)) / 0.10, 0, 1) ** 0.6
    z = z - d * (deep - 0.012) + 0.0085 * w
    v = np.stack([x, y, base(x, y) + z], 1)
    k = len(xs)
    i = (np.arange(len(ys) - 1)[:, None] * k + np.arange(k - 1)[None]).ravel()
    return _grid(name, v, np.stack([i, i + 1, i + 1 + k, i + k], 1), m, None, par)


# ---------------------------------------------------------------- the village: a lane that runs from the bridge down to the barn
BARN = -35.0


class Village:
    """Lane along -Y. Church on the +X side at y -13, bakery on the -X side at y -21, the barn across the end."""

    def __init__(self, m, rng):
        e = self.root = H.empty("vi_root")
        r = random.Random(8)
        self.white = []
        rows = [[(x, y, 0.012 - 0.02 * abs(x) / 2.4) for x in np.linspace(-2.5, 2.5, 13)] for y in np.linspace(-40, 0.25, 80)]
        D.loft("vi_lane", rows, m["path_"], e, cap=False, closed=False)
        for k, (x, y, turn, w, d, h, kind) in enumerate(((6.6, -5.6, -PI / 2, 5.6, 6.0, 5.0, 1), (-6.6, -7.8, PI / 2, 6.0, 6.0, 5.4, 0), (-6.4, -14.4, PI / 2, 5.0, 5.8, 4.8, 1), (6.8, -23.6, -PI / 2, 6.2, 6.0, 5.2, 0),
                                                         (-6.6, -21.2, PI / 2, 6.0, 6.0, 5.0, "bakery"), (6.7, -30.6, -PI / 2, 5.6, 6.0, 4.9, 1), (-6.7, -28.6, PI / 2, 5.4, 6.0, 5.2, 0))):
            self.chalet(m, e, tr((x, y, float(hill0(0, y)))) @ rot(turn, 4, "Z"), w, d, h, kind, r)
        CN.steeple(dict(m, lamp=m["winw"], snowt=m["slate"]), e, 10.6, -14.2, -0.3)
        self.barn(m, e, r)
        # lamps, a trough, wood
        for x, y in ((3.0, -10.0), (-3.0, -25.5)):
            SO.lamppost(e, dict(m, gas=m["winw"]), (x, y, 0))
        bx("vi_tr", (3.1, -19.0, 0.34), (0.75, 1.9, 0.68), m["ringo"], e, 0.03), bx("vi_wat", (3.1, -19.0, 0.655), (0.52, 1.66, 0.04), m["wind"], e, 0.0)
        for k in range(46):
            D.tube("vi_log", [V3((-3.45, -10.9 - 0.17 * (k % 12) - 0.08 * (k // 12 % 2), 0.10 + 0.15 * (k // 12))), V3((-3.0, -10.9 - 0.17 * (k % 12) - 0.08 * (k // 12 % 2), 0.10 + 0.15 * (k // 12)))], 0.078, m["logs_"], e)
        self.all = fam(e)

    def chalet(self, m, par, M, w, d, h, kind, r):
        """A house of dark beams on a white foot; its gable looks along its -Y. Origin in the middle on the ground."""
        e = H.empty("ch_root", par)
        e.matrix_local = M
        f = -d / 2
        foot = 2.35 if kind == "bakery" else 1.05
        bx("ch_foot", (0, 0, foot / 2 - 0.3), (w, d, foot + 0.6), m["lime_"], e, 0.0)
        it, n = [], int((h - 1.1 - foot) / 0.19)
        for j in range(n):                                      # squared logs, crossing at the corners
            z = foot + 0.095 + 0.19 * j
            ex = 0.16 if j % 2 else 0.02
            it += [(tr((0, f + 0.05, z)), (w + 2 * ex, 0.16, 0.176)), (tr((0, -f - 0.05, z)), (w + 2 * ex, 0.16, 0.176))]
        BZ.boxes("ch_logx", it, m["logs_"], e)
        it = []
        for j in range(n):
            z = foot + 0.095 + 0.19 * j
            ex = 0.02 if j % 2 else 0.16
            it += [(tr((s * (w / 2 - 0.05), 0, z)), (0.16, d + 2 * ex, 0.176)) for s in (-1, 1)]
        BZ.boxes("ch_logy", it, m["logsy"], e)
        top = foot + 0.19 * n
        g = w / 2 * 0.42                                        # height of the gable
        it = []
        for j in range(int(g / 0.19) + 1):
            z = top + 0.095 + 0.19 * j
            ww = w * max(0.02, 1 - (z - top) / g)
            it += [(tr((0, f + 0.05, z)), (ww, 0.15, 0.176)), (tr((0, -f - 0.05, z)), (ww, 0.15, 0.176))]
        BZ.boxes("ch_gab", it, m["logs_"], e)
        a = math.atan2(g, w / 2)
        ln = (w / 2 + 0.75) / C(a)
        for s in (-1, 1):
            q = tr((s * (w / 4 + 0.375), -0.25, top + g / 2 - 0.375 * math.tan(a) + 0.13)) @ rot(s * a, 4, "Y")
            BZ.boxes("ch_roof", [(q, (ln, d + 1.7, 0.10))], m["slate"], e)
            BZ.boxes("ch_verge", [(q @ tr((0, -(d + 1.7) / 2 + 0.03, -0.09)), (ln, 0.07, 0.16))], m["logs_"], e)
            rows = []                                           # a thick quilt of snow
            for v in np.linspace(-1, 1, 30):
                row = []
                for u in np.linspace(-1, 1, 34):
                    k = min(1, (1 - abs(u)) * 9 + 0.0) ** 0.5 * min(1, (1 - abs(v)) * 16) ** 0.5
                    if u * s < 0:
                        k = min(1, (1 - abs(v)) * 16) ** 0.5
                    row.append(q @ V3((u * ln / 2 * 1.005, v * (d + 1.7) / 2 * 1.004, 0.045 + (0.24 + 0.05 * noise.noise((u * 3, v * 5, s))) * k)))
                rows.append(row)
            self.white.append(D.loft("ch_white", rows, m["snow_"], e, cap=False, closed=False))
        # windows with small panes and shutters, a balcony
        zf = f - 0.035
        cols = (-w * 0.28, 0.0, w * 0.28)
        if kind == "bakery":
            bx("ba_win", (-0.95, zf + 0.02, 1.35), (2.35, 0.05, 1.45), m["winw2"], e, 0.0)
            for x in (-2.15, -1.35, -0.55, 0.25):
                bx("ba_mul", (x, zf - 0.03, 1.35), (0.07, 0.08, 1.56), m["whitep"], e, 0.0)
            for z in (0.60, 2.10):
                bx("ba_mul", (-0.95, zf - 0.03, z), (2.47, 0.09, 0.08), m["whitep"], e, 0.0)
            bx("ba_sill", (-0.95, zf - 0.10, 0.52), (2.6, 0.24, 0.07), m["ringo"], e, 0.0)
            bx("ba_shelf", (-0.95, zf - 0.02, 1.02), (2.30, 0.10, 0.03), m["logs_"], e, 0.0), bx("ba_shelf", (-0.95, zf - 0.02, 1.52), (2.30, 0.10, 0.03), m["logs_"], e, 0.0)
            for z in (0.74, 1.10, 1.60):
                for i in range(7):
                    x = -1.95 + 0.33 * i + r.uniform(-0.02, 0.02)
                    if any(abs(x - q) < 0.09 for q in (-1.35, -0.55)):
                        continue
                    o = lathe("ba_loaf", [(0.002, 0.10), (0.06, 0.095), (0.105, 0.06), (0.115, 0.02), (0.10, 0.0)], m["crust"], e, (0, 0, 0), 20)
                    o.location, o.scale = (x, zf - 0.075, z - 0.05), (1.15, 0.32, 1.0)
            bx("ba_door", (1.55, zf, 1.02), (0.98, 0.06, 2.04), m["dark_"], e, 0.0), bx("ba_dwin", (1.55, zf - 0.035, 1.45), (0.60, 0.03, 0.80), m["winw2"], e, 0.0)
            bx("ba_sign", (-0.3, zf - 0.05, 2.56), (3.4, 0.07, 0.52), m["shutr"], e, 0.0)
            K.text("ba_txt", "BAKERY", 0.36, m["whitep"], (-0.3, zf - 0.092, 2.56), (PI / 2, 0, 0), e, 0.008, HA_FONT)
        else:
            bx("ch_door", (w * 0.30, zf + 0.01, 0.98), (0.95, 0.07, 2.02), m["dark_"], e, 0.0)
        for z, hh in ((foot + 0.95, 0.95), (top + 0.42, 0.62)):
            for i, x in enumerate(cols if z < top - 0.2 else (0.0,)):
                if kind != "bakery" and x > w * 0.2 and foot < 1.2 and z < 2.3:
                    continue
                on = (i + (kind != 0)) % 2 == 0
                bx("ch_win", (x, zf - 0.02, z), (0.72, 0.05, hh), m["winw"] if on else m["wind"], e, 0.0)
                for q in (-0.36, 0.0, 0.36):
                    bx("ch_mul", (x + q, zf - 0.055, z), (0.045, 0.04, hh + 0.06), m["whitep"], e, 0.0)
                for q in (-hh / 2, 0.0, hh / 2):
                    bx("ch_mul", (x, zf - 0.055, z + q), (0.76, 0.04, 0.045), m["whitep"], e, 0.0)
                for s in (-1, 1):
                    bx("ch_shut", (x + s * 0.60, zf - 0.045, z), (0.38, 0.045, hh + 0.04), m["shutr"], e, 0.0)
        for x in (w * 0.22,):
            bx("ch_chim", (x, 0.8, top + g + 0.15), (0.55, 0.55, 1.5), m["lime_"], e, 0.0), bx("ch_chimt", (x, 0.8, top + g + 0.95), (0.70, 0.70, 0.12), m["slate"], e, 0.0)

    def barn(self, m, par, r):
        """Its big door stands a hand's width open. Front in the plane y = BARN, looking to +Y."""
        e = H.empty("bn_root", par, (0, BARN, 0))
        w, h = 7.4, 3.6
        it = []
        x = -w / 2
        while x < w / 2:
            q = r.uniform(0.17, 0.24)
            if x + q < -0.62 or x > 1.12:
                g = h + (w / 2 - abs(x + q / 2)) * 0.52
                it.append((tr((x + q / 2, r.uniform(-0.010, 0.010), g / 2)), (q - 0.010, 0.045, g)))
            else:
                g = h + (w / 2 - abs(x + q / 2)) * 0.52
                it.append((tr((x + q / 2, r.uniform(-0.010, 0.010), (2.42 + g) / 2)), (q - 0.010, 0.045, g - 2.42)))
            x += q
        BZ.boxes("bn_front", it, m["grey_"], e)
        for s in (-1, 1):
            bx("bn_side", (s * w / 2, -3.0, h / 2), (0.06, 6.0, h), m["grey_"], e, 0.0)
        a = math.atan2(0.52, 1)
        ln = (w / 2 + 0.7) / C(a)
        for s in (-1, 1):
            q = tr((s * (w / 4 + 0.35), -2.8, h + w / 4 * 0.52 - 0.35 * 0.52 + 0.10)) @ rot(s * a, 4, "Y")
            BZ.boxes("bn_roof", [(q, (ln, 7.4, 0.10))], m["slate"], e)
            rows = []
            for v in np.linspace(-1, 1, 26):
                rows.append([q @ V3((u * ln / 2, v * 3.7, 0.05 + 0.30 * (min(1, (1 - (u * s)) * 9) ** 0.5 if u * s > 0 else 1) * min(1, (1 - abs(v)) * 16) ** 0.5)) for u in np.linspace(-1, 1, 30)])
            self.white.append(D.loft("bn_white", rows, m["snow_"], e, cap=False, closed=False))
        bx("bn_dark", (0.0, -0.55, 1.75), (7.2, 0.05, 3.5), m["black_"], e, 0.0)
        bx("bn_lint", (0.25, 0.05, 2.46), (2.05, 0.14, 0.14), m["dark_"], e, 0.0)
        for x in (-0.68, 1.18):
            bx("bn_jamb", (x, 0.05, 1.22), (0.12, 0.14, 2.44), m["dark_"], e, 0.0)
        self.door = H.empty("bn_door", e, (1.12, 0.045, 0))      # hinges on the +X side
        it = [(tr((-0.105 - 0.205 * k, 0, 1.20)), (0.198, 0.045, 2.36)) for k in range(8)]
        BZ.boxes("bn_leaf", it, m["grey_"], self.door)
        BZ.boxes("bn_ledge", [(tr((-0.83, 0.040, z)), (1.56, 0.035, 0.15)) for z in (0.45, 1.95)] + [(tr((-0.83, 0.040, 1.20)) @ rot(0.78, 4, "Y"), (1.92, 0.033, 0.13))], m["grey_"], self.door)
        o = D.tube("bn_ring", [V3((-1.48 + 0.055 * C(q), 0.075, 1.12 + 0.055 * S(q))) for q in np.linspace(0, 2 * PI, 25)], 0.008, m["steel_"], self.door)

    def set(self, on, snow_=1.0, door=0.0):
        show(self.all, on)
        if on:
            show(self.white, snow_ > 0.5)
            self.door.rotation_euler = (0, 0, door)


# ---------------------------------------------------------------- the people
def folk_mats(m):
    n = D.mat
    m.update(ochre=n("gt_ochre", (0.520, 0.290, 0.055), 1.0, (0.400, 0.215, 0.040), 330, 0.55), coatn=n("gt_coatn", (0.040, 0.050, 0.078), 1.0, (0.026, 0.033, 0.054), 300, 0.4), coatb=n("gt_coatb", (0.165, 0.098, 0.058), 1.0, (0.115, 0.068, 0.040), 300, 0.5),
             coatg=n("gt_coatg", (0.170, 0.168, 0.165), 1.0, (0.115, 0.114, 0.114), 300, 0.5), coatr=n("gt_coatr", (0.225, 0.046, 0.040), 1.0, (0.160, 0.032, 0.028), 300, 0.5), pantd=n("gt_pantd", (0.060, 0.058, 0.060), 1.0, (0.040, 0.039, 0.041), 260, 0.4),
             silverh=n("gt_silver", (0.420, 0.410, 0.395), 0.55, (0.330, 0.322, 0.312), 420, 0.1), greyhr=n("gt_greyhr", (0.190, 0.178, 0.165), 0.55, (0.085, 0.079, 0.073), 420, 0.12), greenc=n("gt_green", (0.030, 0.195, 0.058), 0.95, (0.018, 0.135, 0.040), 300, 0.5), greenp=n("gt_greenp", (0.040, 0.260, 0.075), 0.9, (0.034, 0.225, 0.064), 90, 0.1),
             goldc=BS._lit(BI._metal(n("gt_goldc", (0.760, 0.500, 0.150), 0.25, (0.600, 0.370, 0.100), 30, 0.1), 0.95), (0.8, 0.52, 0.16), 0.06), ribb=n("gt_ribb", (0.560, 0.028, 0.026), 0.45, (0.450, 0.020, 0.018), 60, 0.05),
             satch=n("gt_satch", (0.235, 0.118, 0.052), 0.55, (0.160, 0.076, 0.034), 60, 0.35), letter=n("gt_lett", (0.680, 0.640, 0.540), 0.9, (0.620, 0.580, 0.480), 30, 0.05), rope_=n("gt_rope", (0.380, 0.290, 0.170), 1.0, (0.260, 0.195, 0.110), 300, 0.6),
             palesk=n("gt_pale", (0.520, 0.400, 0.330), 0.5, (0.470, 0.350, 0.285), 60, 0.2), feath=n("gt_feath", (0.480, 0.470, 0.440), 0.8, (0.090, 0.085, 0.080), 46, 0.1))
    return m


def lena(m, k=0.84):
    """Eleven, two plaits, an ochre jumper with a hood, jeans, boots. Same calls as mere.Sam."""
    real = HA.KidHead
    HA.KidHead = lambda nm, mm, par, *_: real(nm, dict(mm, sky=m["kidskin"]), par, "auburn", "girl", "biris")
    try:
        p = ME.Sam(dict(m, hood2=m["ochre"], bskin=m["kidskin"], sky=m["kidskin"], q_nail=m["nnail"], q_snk=m["satch"], q_sole=m["leather"], q_jean=m["jeans"]), "lena", k)
    finally:
        HA.KidHead = real
    for o in fam(p.g.root):
        if o.name.startswith(("h_string", "h_cord", "h_knot")):
            bpy.data.objects.remove(o)
    for o in fam(p.h.root):
        if o.name.startswith("lena") and "_plait" in o.name:
            for sp in o.data.splines:
                for v in (sp.bezier_points if sp.type == "BEZIER" else sp.points):
                    k_ = ease(-v.co[2], 0.10, 0.22)
                    v.co = (v.co[0] * (1 + 0.10 * k_), v.co[1] - 0.052 * k_, *v.co[2:])
    for o in fam(p.h.root):
        if o.name.startswith("lena") and "_tie" in o.name:
            for v in o.data.vertices:
                v.co.y -= 0.052
                v.co.x *= 1.10
    p.objs = lambda: [o for q in (p.g.root, p.g.head, p.neck, p.h.root, p.hd, *[h.root for h in p.g.hands], *[e for a in p.g.arms for e in a], *getattr(p.g, "legs", [])) for o in fam(q) if o.type != "EMPTY"]
    return p


class Man(BT.Homem):
    """A villager: a jacket that slopes at the shoulders."""

    def __init__(self, m, name, k, skin, coat, trous, hair, sculpt="deacon", warp=(), seed=21):
        mm = dict(m, leath=m["leather"], ivory=m["inkk"], menail=m["nnail"], straw_=m["inkk"], bhair=m[hair])
        super().__init__(mm, name, k, skin, coat, trous, hair, sculpt, warp, "straw_", seed, 0)
        for o in fam(self.g.root):
            if o.name.startswith(name + "_sh"):
                for v in o.data.vertices:
                    s_ = 1 if v.co.x > 0 else -1
                    c_ = V3((s_ * 0.172, 0.004, self.g.zs - 0.050))
                    v.co = c_ + (v.co - c_) * 0.84 + V3((-s_ * 0.013, 0, -0.012))
        for o in list(self.hat.children_recursive):
            bpy.data.objects.remove(o)


def peaked(m, par, key):
    """A postman's cap."""
    rows = [[(C(a) * q, S(a) * q * 1.12, z + 0.010 * S(a)) for a in [2 * PI * i / 60 for i in range(60)]] for q, z in ((0.004, 0.092), (0.070, 0.090), (0.106, 0.078), (0.112, 0.066), (0.104, 0.052), (0.0925, 0.044), (0.0910, 0.006), (0.0880, 0.004))]
    D.loft("pk_top", rows, m[key], par, cap=False)
    D.loft("pk_band", [[(C(a) * q, S(a) * q * 1.12, z) for a in [2 * PI * i / 60 for i in range(60)]] for q, z in ((0.0930, 0.008), (0.0940, 0.010), (0.0940, 0.030), (0.0930, 0.032))], m["ribb"], par, cap=False)
    rows = []
    for j in range(9):
        u = j / 8
        rows.append([(S(a) * (0.092 + 0.012 * u), -C(a) * (0.101 + 0.046 * u * C(a * 0.8)), 0.010 - 0.026 * u) for a in np.linspace(-1.05, 1.05, 30)])
    D.loft("pk_visor", rows, m["leather"], par, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003


class Village_folk:
    """mayor, post, baker, opa, f1, f2: built once, placed by the shot."""

    def __init__(self, m):
        self.mayor = Man(m, "my", 1.10, (0.560, 0.350, 0.265), "coatn", "pantd", "greyhr", "deacon", (((0.055, -0.050, -0.050), (0.008, -0.002, -0.002), 0.030), ((0.0, -0.105, -0.022), (0, -0.004, 0.0), 0.018), ((0.0, -0.050, -0.105), (0, -0.004, -0.006), 0.030)), 31)
        g = self.mayor.g
        P = [V3((x, y, z)) for x, y, z in ((0.108, 0.050, 1.338), (0.122, -0.030, 1.322), (0.118, -0.108, 1.270), (0.078, -0.158, 1.180), (0.0, -0.172, 1.095), (-0.078, -0.158, 1.180), (-0.118, -0.108, 1.270), (-0.122, -0.030, 1.322), (-0.108, 0.050, 1.338))]
        q = D.bez(P, 74)
        for i in range(0, 74, 2):                               # the chain of office
            t = (q[i + 1] - q[i]).normalized()
            o = B.torus("my_lk", 0.0085, 0.0024, 0, m["goldc"], g.root, 1.35)
            o.matrix_local = tr(q[i]) @ t.to_track_quat("Y", "Z").to_matrix().to_4x4() @ rot(PI / 2 if i % 4 else 0.35, 4, "Y")
        o = lathe("my_med", [(0.0, 0.006), (0.024, 0.005), (0.030, 0.001), (0.030, -0.003), (0.0, -0.003)], m["goldc"], g.root, n=40)
        o.matrix_local = tr((0, -0.168, 1.060)) @ rot(PI / 2 + 0.1, 4, "X")
        self.post = Man(m, "po", 1.05, (0.440, 0.262, 0.180), "coatg", "pantd", "hairc", "deacon", (((0.050, -0.055, -0.050), (-0.005, 0.0, 0.0), 0.028), ((0.0, -0.105, -0.020), (0, -0.006, 0.003), 0.016)), 47)
        peaked(m, self.post.hat, "coatg")
        g = self.post.g
        GO._strip("po_strap", [(0.120 - 0.330 * u, 0.0 - 0.158 * S(PI * min(1, u * 1.08 + 0.02)), 1.332 - 0.470 * u) for u in np.linspace(0, 1, 26)], [(0.020, 0, 0.0)] * 26, m["satch"], g.root)
        GO._strip("po_strapb", [(0.120 - 0.330 * u, 0.0 + 0.150 * S(PI * min(1, u * 1.05)), 1.332 - 0.470 * u) for u in np.linspace(0, 1, 26)], [(0.020, 0, 0.0)] * 26, m["satch"], g.root)
        bx("po_bag", (-0.268, -0.010, 0.800), (0.090, 0.300, 0.230), m["satch"], g.root, 0.02), bx("po_flap", (-0.318, -0.010, 0.850), (0.014, 0.290, 0.150), m["satch"], g.root, 0.006)
        for i in range(5):
            bx("po_let", (-0.250 - 0.012 * i, -0.02 + 0.012 * i, 0.905 + 0.006 * (i % 3)), (0.003, 0.20 - 0.01 * i, 0.10), m["letter"], g.root, 0.0)
        self.baker = BK.Mama(m)
        self.opa = Man(m, "op", 1.03, (0.520, 0.325, 0.245), "coatb", "pantd", "silverh", "gramps", (((0.0, -0.105, -0.020), (0, -0.004, 0.0), 0.020),), 12)
        mm = dict(m, skinm=m["kidskin"], wool1=m["coatr"], pants=m["pantd"], wool2=m["coatb"])
        self.f1 = TI.Logger(mm, "fa", 1.10, "wool1", "pants", "felt", "felt", "brown", 1.0, 5, 4200)
        self.f2 = TI.Logger(mm, "fb", 1.04, "wool2", "pants", "toque", "coatg", "whiteb", 0.7, 9, 4200)
        self.list = dict(mayor=self.mayor, post=self.post, baker=self.baker, opa=self.opa, f1=self.f1, f2=self.f2)
        self.hide()

    def hide(self):
        for q in self.list.values():
            q.hide()

    def stand(self, who, x, y, turn, z=0.0, **kw):
        q = self.list[who]
        M = tr((x, y, z)) @ rot(turn, 4, "Z")
        kw.setdefault("feet", ((-0.095, 0.01, 0, 0), (0.095, -0.03, 0, 0)))
        if who in ("f1", "f2"):
            kw.pop("face", None)
            q.pose(M, **kw)
        elif who == "baker":
            q.pose(M, kw.pop("face", None), **kw)
        else:
            q.pose(M, kw.pop("face", None), hat=True if who == "post" else None, **kw)
        return M

    def objs(self):
        out = []
        for k, q in self.list.items():
            out += [o for o in (q.objs() if hasattr(q, "objs") else q.parts()) if o.type != "EMPTY"]
        return out


class Rope:
    """The goat's rope: from a fist to his collar."""

    def __init__(self, m):
        self.o = E.solid("rp_line", np.zeros((24 * 10, 3)), [(i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j) for i in range(23) for j in range(10)], m["rope_"])
        self.o.location = (0, -500, -90)

    def set(self, a=None, b=None, sag=0.18):
        if a is None:
            self.o.location = (0, -500, -90)
            return
        self.o.location = (0, 0, 0)
        p = [V3(a).lerp(V3(b), i / 23) - V3((0, 0, sag * 4 * (i / 23) * (1 - i / 23))) for i in range(24)]
        me = self.o.data
        k = len(me.vertices) // 24
        v = np.zeros((24, k, 3))
        for i in range(24):
            t = (p[min(i + 1, 23)] - p[max(i - 1, 0)]).normalized()
            s = t.cross(V3((0, 0, 1))).normalized()
            u = s.cross(t)
            for j in range(k):
                q = 2 * PI * j / k
                v[i, j] = p[i] + s * (C(q) * 0.0062) + u * (S(q) * 0.0062)
        me.vertices.foreach_set("co", v.astype(np.float32).ravel()), me.update()


# ---------------------------------------------------------------- cut out of paper
def cut(name, polys, m, par, at=(0, 0, 0), s=1.0, flip=False, rz=0.0, thick=0.0011):
    """Outlines (lists of x, up) as one sheet of paper; an outline inside another one is a hole. at: x, up, layer (metres toward us)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", thick / 2
    for q in polys:
        sp = cu.splines.new("POLY")
        sp.points.add(len(q) - 1)
        sp.points.foreach_set("co", np.array([(x * (-1 if flip else 1), y, 0, 1) for x, y in q], np.float32).ravel())
        sp.use_cyclic_u = True
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.location, o.scale, o.rotation_euler = par, at, (s, s, 1), (0, 0, rz)
    return o


PMAN = [(-.13, 0), (-.02, 0), (-.03, .035), (-.055, .05), (-.03, .30), (0, .33), (.03, .30), (.04, .05), (.03, 0), (.15, 0), (.14, .03), (.095, .05), (.10, .36), (.13, .38), (.105, .62), (.085, .70), (.06, .735), (.035, .75), (.035, .775), (.075, .785), (.08, .81),
        (.10, .83), (.085, .85), (.085, .885), (.15, .893), (.15, .905), (.07, .915), (.06, .985), (-.05, .99), (-.065, .915), (-.13, .905), (-.13, .893), (-.055, .885), (-.065, .82), (-.03, .77), (-.04, .745), (-.09, .72), (-.115, .64), (-.14, .38), (-.115, .36), (-.10, .05)]
PWOMAN = [(-.17, 0), (.17, 0), (.14, .15), (.075, .46), (.085, .60), (.075, .70), (.03, .75), (.035, .775), (.07, .785), (.075, .815), (.095, .83), (.08, .85), (.08, .90), (.05, .945), (-.01, .955), (-.055, .93), (-.075, .88), (-.10, .86), (-.11, .82), (-.075, .80),
          (-.04, .77), (-.04, .745), (-.085, .70), (-.095, .58), (-.075, .46), (-.14, .15)]
PGREEN = [(-.115, 0), (-.07, 0), (-.065, .014), (-.06, 0), (-.02, 0), (-.04, .06), (-.085, .165), (-.01, .30), (.02, .34), (.045, .22), (.045, .05), (.04, 0), (.18, 0), (.175, .025), (.10, .05), (.10, .30), (.095, .44), (.115, .55), (.11, .66), (.085, .72), (.045, .755),
          (.045, .775), (.07, .772), (.105, .738), (.092, .80), (.128, .822), (.095, .855), (.10, .885), (.19, .90), (.185, .912), (.085, .92), (.065, 1.0), (-.045, 1.005), (-.065, .925), (-.15, .93), (-.155, .917), (-.06, .89), (-.07, .83), (-.04, .775), (-.045, .75), (-.10, .72),
          (-.125, .62), (-.11, .50), (-.19, .26), (-.155, .25), (-.075, .42), (-.06, .33), (-.125, .18), (-.085, .05)]
PFEATH = [(-.05, .93), (-.12, 1.02), (-.24, 1.10), (-.31, 1.10), (-.24, 1.04), (-.10, .93)]
PARM = [(-.03, .03), (.10, .035), (.24, .028), (.30, .042), (.36, .036), (.37, .018), (.33, .006), (.375, -.004), (.35, -.02), (.28, -.012), (.22, -.025), (.08, -.035), (-.03, -.035)]
PGOAT = [(-.44, 0), (-.375, 0), (-.385, .05), (-.365, .22), (-.31, .30), (-.20, .27), (-.10, .30), (0, .27), (.09, .29), (.125, .25), (.12, .05), (.11, 0), (.175, 0), (.18, .06), (.195, .24), (.215, .06), (.235, 0), (.30, 0), (.27, .06), (.27, .28), (.30, .40), (.335, .50), (.37, .545),
         (.40, .54), (.425, .47), (.44, .54), (.51, .545), (.525, .575), (.51, .60), (.40, .70), (.365, .74), (.335, .86), (.24, .965), (.08, .975), (.20, .925), (.28, .84), (.305, .735), (.25, .735), (.215, .70), (.29, .69), (.25, .585), (.16, .545), (-.10, .54), (-.34, .53),
         (-.40, .605), (-.45, .58), (-.425, .50), (-.45, .36), (-.42, .28), (-.46, .18), (-.43, .05)]


def heart(x, y, s):
    return [(x + s * 0.062 * 16 * S(t) ** 3 / 16 * 1.0, y + s * 0.0040 * (13 * C(t) - 5 * C(2 * t) - 2 * C(3 * t) - C(4 * t))) for t in [2 * PI * i / 40 for i in range(40)]]


def box2(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def spruce2(h, n=6, seed=1):
    r = random.Random(seed)
    L_, w = [(0.0, h)], h * 0.27
    for j in range(n):
        u = (j + 1) / n
        z = h * (1 - 0.86 * u)
        L_ += [(w * u * r.uniform(0.9, 1.1), z), (w * u * 0.52, z + h * 0.03)]
    L_ += [(h * 0.028, h * 0.16), (h * 0.028, 0)]
    return L_ + [(-x, y) for x, y in reversed(L_[1:])]


def ridge2(x0, x1, base, top, seed, step=0.03, jag=0.5):
    """A jagged mountain line, closed below."""
    r = np.random.default_rng(seed)
    xs = np.arange(x0, x1 + step, step)
    q = sum(a * np.sin(xs * f + p) for a, f, p in ((0.5, 5, r.uniform(0, 6)), (0.3, 11, r.uniform(0, 6)), (0.16, 27, r.uniform(0, 6)))) + jag * 0.16 * r.normal(size=len(xs))
    return [(x0, base), *[(float(x), float(top + 0.11 * z)) for x, z in zip(xs, q)], (x1, base)][::-1]


def hut(w, h, wins=((-.25, .22), (.25, .22)), roof=0.45, door=True, love=True):
    """An old house with cut-out windows."""
    p = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (w * 0.66, h * 0.98), (0, h + w * roof), (-w * 0.66, h * 0.98), (-w / 2, h)]
    out = [p]
    for x, y in wins:
        out += [box2(w * x - w * .09, h * y, w * x - w * .012, h * (y + .24)), box2(w * x + w * .012, h * y, w * x + w * .09, h * (y + .24))]
    if door:
        out.append(box2(-w * .065, h * .03, w * .065, h * .42))
    if love:
        out.append(heart(0, h * 1.10, w * 1.0))
    return out


class Paper:
    """The old story. Origin of the sheet at x = PX; its own axes: x, up, layer. The village on the left, he on the right. set(t, T) plays it."""
    GAP = 0.185                                                 # half the width of the ravine
    TOP = -0.10                                                 # where people stand

    def __init__(self, m):
        self.m = m
        e = self.root = H.empty("pa_root", None, (PX, 0, 0))
        e.rotation_euler = (PI / 2, 0, 0)
        blk, W_ = m["pblack"], self.GAP
        cut("pa_sheet", [box2(-2.4, -1.6, 2.4, 2.6)], m["cream"], e, (0, 0, -0.012))
        cut("pa_m1", [ridge2(-2.3, 2.3, -1.5, 0.56, 3)], m["plight"], e, (0, 0, 0.0)), cut("pa_m2", [ridge2(-2.3, 2.3, -1.5, 0.34, 8)], m["pmid"], e, (0, 0, 0.010))
        # his mountain, on the right, with a path that winds down
        zig = [(1.10, 1.30), (0.80, 1.05), (0.93, 0.80), (0.55, 0.62), (0.74, 0.38), (0.42, 0.20), (0.62, 0.02), (0.40, self.TOP)]
        self.zig = zig
        cut("pa_m3", [[(0.24, -1.5), (2.3, -1.5), (2.3, 1.72), (1.60, 1.66), (1.28, 1.42), (1.10, 1.38), (0.98, 1.20), (0.70, 1.13), (0.66, 0.93), (0.52, 0.78), (0.40, 0.70), (0.42, 0.52), (0.33, 0.40), (0.30, 0.24), (0.235, 0.12), (0.225, -0.2)]], m["pgrey"], e, (0, 0, 0.020))
        L_, R_ = [], []
        for i, (x, y) in enumerate(self._smooth(zig, 26)):
            L_.append((x, y - 0.004)), R_.append((x, y - 0.022 - 0.004 * S(i * 0.7)))
        cut("pa_path", [L_ + R_[::-1]], m["plight"], e, (0, 0, 0.022))
        for i, (x, y, h) in enumerate(((1.02, 1.02, .16), (1.12, .72, .20), (.62, .88, .13), (.90, .52, .19), (1.04, .30, .24), (.455, .46, .11), (.80, .14, .22), (.93, -.02, .26), (.345, .20, .09))):
            cut("pa_tr", [spruce2(h, 6, i)], blk, e, (x, y - 0.03, 0.026))
        # the two banks and the water
        r = random.Random(5)
        left = [(-2.4, self.TOP), (-W_ - 0.02, self.TOP), (-W_, self.TOP - 0.012)]
        z = self.TOP
        while z > -1.3:
            z -= r.uniform(0.035, 0.07)
            left.append((-W_ + r.uniform(-0.03, 0.035) + 0.03 * (z + 0.6), z))
        cut("pa_left", [left + [(-2.4, -1.4)]], blk, e, (0, 0, 0.034))
        cut("pa_right", [[(-x, y) for x, y in left] + [(2.4, -1.4)]], blk, e, (0, 0, 0.034))
        self.water = []
        for j in range(5):
            y = -0.66 - 0.07 * j
            up = [(x, y + 0.012 * S(x * 40 + j)) for x in np.linspace(-0.55, 0.55, 90)]
            self.water.append(cut("pa_wat", [up + [(x, q - 0.016 - 0.006 * S(x * 40 + j + 1)) for x, q in reversed(up)]], m["pmid"], e, (0, 0, 0.016)))
        # the bridge in eleven stones and a road
        self.stones = []
        for k in range(11):
            a0, a1 = PI * (1 - k / 11) , PI * (1 - (k + 1) / 11)
            w, h = W_ + 0.012, 0.150
            p = lambda a, q: (C(a) * (w - 0.030 + 0.030 * q + 0.004), self.TOP - 0.178 + S(a) * (h - 0.026 + 0.050 * q))    # noqa: E731
            g = 0.012
            self.stones.append(cut("pa_st", [[p(a0 - g, 0), p(a1 + g, 0), p(a1 + g, 1), p(a0 - g, 1)]], blk, e, (0, 0, 0.034)))
        road = [(x, self.TOP + 0.026 * C(x / (W_ + 0.06) * PI / 2)) for x in np.linspace(-W_ - 0.06, W_ + 0.06, 40)]
        fill = [(x, max(self.TOP - 0.178 + 0.176 * math.sqrt(max(0.0, 1 - (x / (W_ + 0.018)) ** 2)), self.TOP - 0.15)) for x in np.linspace(W_ + 0.004, -W_ - 0.004, 40)]
        self.road = cut("pa_road", [road + [(W_ + 0.06, self.TOP - 0.004), *fill, (-W_ - 0.06, self.TOP - 0.004)]], blk, e, (0, 0, 0.0325))
        # the village, three times
        def trees(L_):
            return [cut("pa_vt", [spruce2(h, 6, i + 3)], m["phouse"], e, (x, self.TOP - 0.004, 0.030)) for i, (x, h) in enumerate(L_)]
        V_ = self.vill = [[], [], []]
        V_[0] += [cut("pa_h", hut(w, h), m["phouse"], e, (x, self.TOP - 0.004, 0.030)) for x, w, h in ((-1.02, .24, .17), (-0.70, .20, .15), (-0.40, .165, .125))] + trees(((-1.20, .34), (-.86, .30), (-.55, .26)))
        V_[1] += [cut("pa_h", hut(w, h, ((-.27, .16), (.27, .16), (-.27, .56), (0, .56), (.27, .56)), .40), m["phouse"], e, (x, self.TOP - 0.004, 0.030)) for x, w, h in ((-1.04, .26, .27), (-0.42, .19, .22))]
        V_[1].append(cut("pa_ch", [[(-.10, 0), (.13, 0), (.13, .20), (.02, .28), (.02, .36), (-.04, .54), (-.10, .36)], box2(-.055, .27, -.025, .33), heart(.06, .10, .55), [(-.055, .10), (-.025, .10), (-.025, .17), (-.04, .19), (-.055, .17)]], m["phouse"], e, (-0.72, self.TOP - 0.004, 0.030)))
        V_[1] += trees(((-1.24, .30), (-.89, .26)))
        flat = [box2(-.10, 0, .10, .46)] + [box2(-.075 + .055 * i, .05 + .065 * j, -.040 + .055 * i, .090 + .065 * j) for i in range(3) for j in range(6)]
        V_[2] += [cut("pa_fl", flat, m["phouse"], e, (-0.76, self.TOP - 0.004, 0.030)), cut("pa_h", hut(.21, .24, ((-.27, .16), (.27, .16), (-.27, .56), (0, .56), (.27, .56)), .40), m["phouse"], e, (-0.42, self.TOP - 0.004, 0.030)), cut("pa_h", hut(.27, .30, ((-.27, .14), (0, .14), (.27, .14), (-.27, .56), (0, .56), (.27, .56)), .30, False), m["phouse"], e, (-1.08, self.TOP - 0.004, 0.030))]
        for x in (-0.42, -1.08):                                # aerials on the roofs
            V_[2].append(cut("pa_an", [box2(-.003, 0, .003, .13), box2(-.045, .115, .045, .121), box2(-.035, .092, .035, .098), box2(-.025, .070, .025, .076)], m["phouse"], e, (x + .03, self.TOP + (.27 if x > -1 else .33), 0.030)))
        self.cable = cut("pa_cab", [[(-1.4, .60), (1.4, 1.16), (1.4, 1.163), (-1.4, .604)]], blk, e, (0, 0, 0.027))
        self.gond = cut("pa_gon", [[(-.055, -.13), (.055, -.13), (.062, -.045), (.006, -.040), (.004, .0), (-.004, 0), (-.006, -.040), (-.062, -.045)], box2(-.046, -.095, -.006, -.058), box2(.006, -.095, .046, -.058)], blk, e, (0, 0, 0.0285))
        # who laughs
        self.crowd = []
        for i, (x, s, wom) in enumerate(((-0.245, .168, 0), (-0.325, .158, 1), (-0.405, .172, 0), (-0.480, .150, 1), (-0.560, .166, 0), (-0.640, .155, 1))):
            p = PWOMAN if wom else PMAN
            o = cut("pa_p", [p] + ([heart(0, .30, 1.0)] if wom else []), blk, e, (x, self.TOP, 0.040 + 0.0016 * i), s)
            mo = cut("pa_mo", [[(-.026, 0), (.030, -.020), (.030, .020)]], m["cream"], o, (.060, .800, 0.0012), 1.0)
            self.crowd.append((o, mo, x, s))
        self.goat = cut("pa_goat", [PGOAT, [(.385, .640), (.405, .640), (.405, .648), (.385, .648)]], blk, e, (0, 0, 0.044), 0.155)
        self.man = H.empty("pa_man", e, (0, 0, 0.042))
        gr = m["greenp"]
        cut("pa_gm", [PGREEN, [(.078, .832), (.094, .836), (.092, .846), (.076, .842)]], gr, self.man, (0, 0, 0), 1.0)
        cut("pa_gf", [PFEATH], blk, self.man, (0, 0, 0.0014), 1.0), cut("pa_gb", [[(-.066, .888), (.086, .888), (.0855, .905), (-.066, .908)]], blk, self.man, (0, 0, 0.0014), 1.0)
        self.arm = cut("pa_ga", [PARM], gr, self.man, (0.005, 0.665, 0.003), 1.0)
        self.all = fam(e)

    @staticmethod
    def _smooth(P, k):
        P = np.array(P, float)
        t = np.arange(len(P))
        u = np.linspace(0, len(P) - 1, (len(P) - 1) * k + 1)
        from numpy import interp
        a = np.stack([interp(u, t, P[:, 0]), interp(u, t, P[:, 1])], 1)
        for _ in range(60):
            a[1:-1] = 0.5 * a[1:-1] + 0.25 * (a[:-2] + a[2:])
        return [tuple(q) for q in a]

    def walkpath(self, u):
        q = self._smooth(self.zig, 26)
        f = max(0.0, min(1.0, u)) * (len(q) - 1)
        i = min(int(f), len(q) - 2)
        return tuple(a + (b - a) * (f - i) for a, b in zip(q[i], q[i + 1])), q[min(i + 3, len(q) - 1)][0] - q[max(i - 2, 0)][0]

    def set(self, on, t=0.0, T=None):
        show(self.all, on)
        if not on:
            return
        sm = lambda a, b: ease(t, T(a) if isinstance(a, str) else a, T(b) if isinstance(b, str) else b)    # noqa: E731
        built = T("build")
        # the stones drop in from both sides, the keystone last; then the road lies on them
        for k, o in enumerate(self.stones):
            q = min(k, 10 - k)
            u = max(0.0, min(1.0, (t - built + 0.45 - 0.20 * q) / 0.24))
            o.location = (0, 0.30 * (1 - u) ** 2, 0.034)
            o.hide_render = u <= 0
        u = max(0.0, min(1.0, (t - built - 0.95) / 0.30))
        self.road.location, self.road.hide_render = (0, 0.22 * (1 - u) ** 2, 0.0325), u <= 0
        # he comes down the mountain, stands, lifts his arm, holds out his hand
        d = max(0.0, min(1.0, (t - T("g2") + 0.55) / (T("build") - 0.45 - T("g2") + 0.55)))
        (x, y), way = self.walkpath(d)
        s, rock = 0.205, 0.0
        if d < 1:
            rock = 0.075 * S(t * 9.5)
            y += 0.006 * abs(S(t * 9.5))
            s = 0.170 + 0.035 * d
        face = 1 if (d < 0.97 and way > 0.004) else -1
        end = 0.285
        k = sm("build-0.35", "build+0.15")
        if d >= 1:
            x = x + (end - x) * k
        late = t > T("eight")
        self.man.location, self.man.scale, self.man.rotation_euler = (x, y, 0.042), (s * face, s, 1), (0, 0, rock * face)
        lift = path_(t, (T("build") - 0.25, 0.0), (T("build") + 0.05, 1.0), (T("build") + 1.35, 1.0), (T("build") + 1.7, 0.15), (T("soul") - 0.25, 0.15), (T("soul") + 0.1, 0.62), (T("goat1") + 0.75, 0.62), (T("goat1") + 1.35, 0.0))
        self.arm.rotation_euler = (0, 0, -1.32 + 1.62 * lift + 0.05 * S(t * 2.0) * (lift > 0.3))
        # the villagers: closer to look, one step back all together, then they laugh
        back = sm("soul+0.30", "soul+0.55")
        for i, (o, mo, x0, s0) in enumerate(self.crowd):
            lau = sm("laughed-0.75", "laughed-0.35") * (1 - sm("eight-0.35", "eight+0.05"))
            h = abs(S(t * 8.4 + i * 0.9)) * 0.010 * lau
            o.location = (x0 - 0.050 * back + 0.004 * S(t * 1.3 + i), self.TOP + h, 0.040 + 0.0016 * i)
            o.rotation_euler = (0, 0, 0.13 * S(t * 8.4 + i * 1.3) * lau + 0.06 * lau)
            mo.scale = (1, 0.35 + 1.0 * lau * (0.5 + 0.5 * S(t * 16.8 + i)), 1)
            mo.hide_render = lau < 0.1
            o.hide_render = t > T("eight") + 0.10 + 0.05 * i
        # the goat trots over
        go = max(0.0, min(1.0, (t - T("sent") + 0.10) / 1.35))
        g = -0.36 + (0.185 + 0.36) * go
        up = 0.026 * C(max(-1, min(1, g / (self.GAP + 0.06))) * PI / 2)
        moving = 0 < go < 1
        self.goat.location = (g, self.TOP + max(0, up) + (0.012 * abs(S(t * 13)) if moving else 0), 0.044)
        self.goat.rotation_euler = (0, 0, 0.10 * S(t * 13) if moving else 0.0)
        self.goat.hide_render = t < T("sent") - 0.35 or t > T("laughed") + 0.6
        # eight hundred years: one village folds away, the next one stands up
        c = (T("eight") + 0.25, T("eight") + 0.95)
        for j, grp in enumerate(self.vill):
            a = 1.0 if j == 0 else ease(t, c[j - 1], c[j - 1] + 0.28)
            b = 1.0 - (ease(t, c[j] - 0.10, c[j] + 0.12) if j < 2 else 0.0)
            for i, o in enumerate(grp):
                v = a * b
                o.scale, o.hide_render = (1, max(0.001, v), 1), v < 0.01
        k3 = t > c[1] + 0.2
        self.cable.hide_render = self.gond.hide_render = not k3
        gx = -0.95 + 0.22 * (t - c[1])
        self.gond.location = (gx, 0.88 + 0.2 * gx - 0.0, 0.0285)
        for j, o in enumerate(self.water):
            o.location = (0.030 * S(t * 1.6 + j * 1.9), 0, 0.016)


def path_(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            return p + (q - p) * ease(t, a, b)
    return keys[-1][1]


BX, KX, PX = 120.0, 160.0, 215.0                                # barn, Grandpa's table, the paper


# ---------------------------------------------------------------- the barn from inside
class Stall:
    """Origin on the floor at x = BX. The door is behind us at y = -3.2; Toni stands at y = 0.6 and looks at it."""

    def __init__(self, m, rng):
        e = self.root = H.empty("bi_root", None, (BX, 0, 0))
        r = random.Random(4)
        it = []
        x = -2.6
        while x < 2.6:                                          # the back wall, light between the boards
            q = r.uniform(0.17, 0.25)
            it.append((tr((x + q / 2, 3.0 + r.uniform(-0.01, 0.01), 1.7)), (q - r.uniform(0.004, 0.014), 0.05, 3.4)))
            x += q
        BZ.boxes("bi_back", it, m["darkb"], e)
        for s in (-1, 1):
            it, y = [], -3.4
            while y < 3.0:
                q = r.uniform(0.17, 0.25)
                it.append((tr((s * 2.6, y + q / 2, 1.7)), (0.05, q - r.uniform(0.004, 0.012), 3.4)))
                y += q
            BZ.boxes("bi_side", it, m["darkb"], e)
        bx("bi_sky", (0, 3.9, 1.7), (7.0, 0.05, 4.2), m["slit"], e, 0.0)
        for s in (-1, 1):
            bx("bi_sky", (s * 3.3, 0, 1.7), (0.05, 7.0, 4.2), m["slit"], e, 0.0)
        for y in (-1.6, 0.9, 2.86):
            bx("bi_beam", (0, y, 2.62), (5.2, 0.20, 0.22), m["logs2"], e, 0.01)
        for s in (-1, 1):
            for y in (0.9, 2.86):
                bx("bi_post", (s * 1.45, y, 1.3), (0.18, 0.18, 2.6), m["darkb"], e, 0.01)
        bx("bi_loft", (0, 1.4, 2.80), (5.2, 3.4, 0.06), m["darkb"], e, 0.0)
        # the floor and the straw on it
        bx("bi_floor", (0, 0, -0.04), (5.4, 7.2, 0.08), m["earth_"], e, 0.0)
        q = np.random.default_rng(6)

        def straws(name, n, at, k=0.0):
            a, el, ln = q.uniform(0, 2 * PI, n), q.normal(0, 0.20 + k, n), q.uniform(0.10, 0.30, n)
            d = np.stack([np.cos(a) * np.cos(el), np.sin(a) * np.cos(el), np.sin(el)], 1)
            P = at(n)
            u = np.linspace(-0.5, 0.5, 4)
            bend = np.cross(d, q.normal(size=(n, 3))) * 0.06
            L_ = P[:, None] + d[:, None] * (ln[:, None] * u[None])[..., None] + bend[:, None] * ((u ** 2)[None] * ln[:, None])[..., None]
            v, f = _blades(L_, np.cross(d, (0.1, 0.2, 1.0)) / np.linalg.norm(np.cross(d, (0.1, 0.2, 1.0)), axis=1)[:, None], q.uniform(0.0012, 0.0024, n))
            c = np.array((0.50, 0.360, 0.150))[None] * q.uniform(0.45, 1.15, (n, 1))
            return _grid(name, v, f, m["strawt"], np.tile(np.repeat(c, 4, 0), (2, 1)), e)
        straws("bi_straw", 9000, lambda n: np.stack([q.uniform(-2.5, 2.5, n), q.uniform(-3.2, 2.9, n), q.uniform(0.004, 0.030, n)], 1))

        def pile(c, rr):
            def at(n):
                d = q.normal(size=(n, 3))
                d /= np.linalg.norm(d, axis=1)[:, None]
                d[:, 2] = np.abs(d[:, 2])
                return np.array(c) + d * np.array(rr) * (1 + 0.05 * q.normal(size=(n, 1)))
            return at
        for c, rr, n in (((-1.55, 1.75, 0), (0.95, 0.85, 1.15), 7000), ((1.75, 2.0, 0), (0.75, 0.80, 0.85), 4500), ((-0.42, 0.50, 0), (0.42, 0.34, 0.24), 2600)):
            lathe("bi_heap", [(S(a) * 0.96, C(a) * 0.96) for a in np.linspace(0.01, PI / 2, 14)], m["strawd_"], e, n=30).matrix_local = tr(c) @ Matrix.Diagonal((*rr, 1))
            straws("bi_hay", n, pile(c, rr), 0.25)
        # tools on the wall, a manger, a lantern
        D.tube("bi_fork", [V3((0.95, 2.93, 0.3)), V3((1.02, 2.93, 1.75))], 0.016, m["logs2"], e)
        for k in range(4):
            D.tube("bi_tine", D.bez([V3((0.93 + 0.055 * k, 2.92, 2.08)), V3((0.93 + 0.055 * k, 2.90, 1.90)), V3((1.02, 2.92, 1.78))], 10), 0.006, m["steel_"], e)
        bx("bi_mang", (1.25, 1.2, 0.72), (0.42, 1.3, 0.06), m["logs2"], e, 0.01)
        for s in (-1, 1):
            o = bx("bi_mang", (1.25 + s * 0.24, 1.2, 0.88), (0.04, 1.3, 0.36), m["logs2"], e, 0.006)
            o.rotation_euler = (0, s * 0.35, 0)
        self.lamp = V3((BX - 0.95, 0.95, 1.98))
        D.tube("bi_hook", [V3((-0.95, 0.95, 2.52)), V3((-0.95, 0.95, 2.16))], 0.004, m["steel_"], e)
        lathe("bi_lcap", [(0.004, 0.10), (0.03, 0.095), (0.062, 0.055), (0.066, 0.045), (0.05, 0.045)], m["steel_"], e, (-0.95, 0.95, 2.05), 30), lathe("bi_lbot", [(0.05, 0.0), (0.066, 0.0), (0.066, -0.035), (0.0, -0.035)], m["steel_"], e, (-0.95, 0.95, 1.91), 30)
        lathe("bi_lgl", [(0.044, 0.0), (0.050, 0.07), (0.044, 0.14)], m["lampg_"], e, (-0.95, 0.95, 1.91), 30, False)
        for k in range(4):
            D.tube("bi_lrod", [V3((-0.95 + 0.060 * C(k * PI / 2), 0.95 + 0.060 * S(k * PI / 2), 1.90)), V3((-0.95 + 0.060 * C(k * PI / 2), 0.95 + 0.060 * S(k * PI / 2), 2.10))], 0.003, m["steel_"], e)
        self.all = fam(e)

    def set(self, on):
        show(self.all, on)


def green_hat(m):
    """His hat, held in front of him: brim down, crown away. Origin in the middle of the opening."""
    e = H.empty("gh_root")
    rows = []
    for q, z in ((0.004, 0.128), (0.040, 0.124), (0.066, 0.116), (0.083, 0.094), (0.096, 0.030), (0.100, 0.006), (0.108, -0.002), (0.140, -0.004), (0.176, 0.006), (0.188, 0.018), (0.187, 0.012), (0.174, -0.001), (0.140, -0.010), (0.100, -0.006), (0.094, 0.004), (0.090, 0.030)):
        rows.append([(C(a) * q, S(a) * q * 1.14, z - (0.016 * max(0, 1 - abs(C(a)) * 2.2) if q < 0.07 and z > 0.11 else 0) + 0.010 * C(2 * a) * max(0, q - 0.1) / 0.09) for a in [2 * PI * i / 84 for i in range(84)]])
    D.loft("gh_felt", rows, m["greenc"], e, cap=False)
    D.loft("gh_band", [[(C(a) * q, S(a) * q * 1.14, z) for a in [2 * PI * i / 84 for i in range(84)]] for q, z in ((0.1010, 0.010), (0.1022, 0.013), (0.0985, 0.036), (0.0972, 0.038))], m["leather"], e, cap=False)
    # a long feather, stuck in the band
    P = D.bez([V3((0.098, -0.02, 0.018)), V3((0.120, 0.03, 0.075)), V3((0.130, 0.12, 0.150)), V3((0.118, 0.23, 0.175))], 40)
    D.tube("gh_quill", P, 0.0016, m["feath"], e)
    q, L_ = random.Random(3), []
    for i in range(6, 40):
        for s in (-1, 1):
            for j in range(3):
                t = (P[min(i + 1, 40)] - P[i - 1]).normalized()
                w = 0.030 * S(PI * min(1, (i - 4) / 38 + 0.12)) ** 0.7
                n_ = V3((0, -t.z, t.y)).normalized() * s
                a = P[i] + (P[min(i + 1, 40)] - P[i]) * j / 3
                L_.append([tuple(a), tuple(a + n_ * w * 0.5 + t * w * 0.42), tuple(a + n_ * w * q.uniform(0.9, 1.05) + t * w * 1.1)])
    E.ribbons("gh_vane", np.array(L_), np.array([0.0012, 0.0014, 0.0004]), m["feath"], e)
    return e


# ---------------------------------------------------------------- Grandpa's table
class Stube:
    """A panelled room at x = KX. He sits behind the table at y = 1.32 and looks toward -Y; his paper cuts hang on the wall at y = 2.4."""

    def __init__(self, m, rng):
        e = self.root = H.empty("st_root", None, (KX, 0, 0))
        r = random.Random(2)
        for k in range(24):
            bx("st_pan", (-2.4 + 0.205 * k, 2.42 + r.uniform(-0.003, 0.003), 1.3), (0.200, 0.03, 2.6), m["pine"], e, 0.004)
        for s in (-1, 1):
            bx("st_side", (s * 2.4, 0.6, 1.3), (0.04, 4.0, 2.6), m["pine"], e, 0.0)
        bx("st_ceil", (0, 0.6, 2.6), (4.9, 4.2, 0.05), m["pine"], e, 0.0), bx("st_floor", (0, 0.6, -0.02), (4.9, 4.4, 0.04), m["pine"], e, 0.0)
        bx("st_top", (0, 0.78, 0.742), (1.70, 0.82, 0.040), m["tabl"], e, 0.008)
        for x in (-0.76, 0.76):
            for y in (0.44, 1.12):
                bx("st_leg", (x, y, 0.36), (0.07, 0.07, 0.72), m["tabl"], e, 0.006)
        bx("st_bench", (0, 1.62, 0.44), (1.7, 0.34, 0.05), m["tabl"], e, 0.01), bx("st_benchb", (0, 1.80, 0.80), (1.7, 0.04, 0.5), m["tabl"], e, 0.01)
        # a window on the left with the mountains in it
        bx("st_glass", (-1.30, 2.395, 1.62), (0.74, 0.01, 0.92), m["daylit"], e, 0.0)
        for x in (-1.69, -1.30, -0.91):
            bx("st_wf", (x, 2.375, 1.62), (0.05, 0.05, 1.0), m["whitep"], e, 0.003)
        for z in (1.14, 1.62, 2.10):
            bx("st_wf", (-1.30, 2.375, z), (0.83, 0.05, 0.05), m["whitep"], e, 0.003)
        # his frames
        self.frames = []
        for x, z, w, h, k in ((0.30, 1.86, 0.62, 0.46, "bridge"), (1.02, 1.80, 0.34, 0.44, "tree"), (0.98, 1.30, 0.40, 0.32, "cow"), (-0.42, 1.92, 0.30, 0.38, "house")):
            f = H.empty("st_fr", e, (x, 2.385, z))
            bx("st_mat", (0, 0.004, 0), (w, 0.004, h), m["cream"], f, 0.0)
            for s in (-1, 1):
                bx("st_fm", (s * (w / 2 + 0.012), -0.006, 0), (0.030, 0.026, h + 0.054), m["dark_"], f, 0.003), bx("st_fm", (0, -0.006, s * (h / 2 + 0.012)), (w + 0.05, 0.026, 0.030), m["dark_"], f, 0.003)
            p = H.empty("st_pp", f, (0, 0, 0))
            p.rotation_euler = (PI / 2, 0, 0)
            self.picture(m, p, k, w, h)
            self.frames.append(f)
        # on the table: scraps, a cup
        for k in range(26):
            a, x, y = r.uniform(0, 6.3), r.uniform(-0.45, 0.50), r.uniform(0.44, 0.82)
            s = r.uniform(0.010, 0.030)
            o = E.solid("st_scr", [(C(a) * s, S(a) * s, 0), (C(a + 2.0) * s * 1.3, S(a + 2.0) * s * 1.3, 0.001), (C(a + 4.1) * s, S(a + 4.1) * s, 0.002)], [(0, 1, 2)], m["pblack"], e)
            o.location = (x, y, 0.7645)
        lathe("st_cup", [(0.0, 0.002), (0.030, 0.002), (0.040, 0.02), (0.043, 0.085), (0.040, 0.085), (0.037, 0.02), (0.0, 0.012)], m["whitep"], e, (0.56, 0.66, 0.762), 40)
        self.all = fam(e)

    def picture(self, m, p, k, w, h):
        blk = m["pblack"]
        if k == "bridge":
            g, top = 0.105, 0.02
            for s in (-1, 1):
                cut("sp_b", [[(s * g, top), (s * w * 0.46, top), (s * w * 0.46, -h * 0.44), (s * (g - 0.02), -h * 0.44), (s * (g + 0.005), -0.10), (s * (g - 0.012), -0.05)][::s]], blk, p, (0, 0, 0.002))
            arc = [(x, top + 0.014 * C(x / 0.12 * PI / 2)) for x in np.linspace(-0.12, 0.12, 24)]
            und = [(x, top - 0.085 + 0.078 * math.sqrt(max(0, 1 - (x / 0.108) ** 2))) for x in np.linspace(0.107, -0.107, 24)]
            cut("sp_a", [arc + und], blk, p, (0, 0, 0.0024))
            cut("sp_g", [PGOAT], blk, p, (0.0, top + 0.012, 0.003), 0.082)
            cut("sp_m", [PGREEN], m["greenp"], p, (0.185, top - 0.001, 0.0034), 0.125, True), cut("sp_f", [PFEATH], blk, p, (0.185, top - 0.001, 0.0040), 0.125, True)
            for i, x in enumerate((-0.150, -0.190, -0.230, -0.268)):
                cut("sp_p", [PWOMAN if i % 2 else PMAN], blk, p, (x, top - 0.001, 0.003 + 0.0004 * i), 0.092 - 0.006 * (i % 2))
            for x, q in ((-0.29, .14), (0.265, .16)):
                cut("sp_t", [spruce2(q, 6, 4)], blk, p, (x, top - 0.002, 0.0022))
        elif k == "tree":
            cut("sp_t", [spruce2(0.30, 7, 9)], blk, p, (0, -0.16, 0.002)), cut("sp_h", [heart(0, 0, 1.3)], blk, p, (-0.11, 0.10, 0.002)), cut("sp_h", [heart(0, 0, 1.3)], blk, p, (0.11, 0.10, 0.002))
        elif k == "house":
            cut("sp_h", hut(0.17, 0.12), blk, p, (0, -0.10, 0.002))
        else:
            cut("sp_g", [PGOAT], blk, p, (0, -0.09, 0.002), 0.20)

    def set(self, on):
        show(self.all, on)


class Leaf_cut:
    """The sheet of black paper he is cutting: folded in the middle, a row of little goats along the edge. set(M)."""

    def __init__(self, m):
        self.root = H.empty("lc_root")
        p = [(-.10, -.075), (.10, -.075), (.10, .010), (.085, .020), (.080, .055), (.062, .060), (.055, .030), (.030, .036), (.022, .072), (0, .080), (-.022, .072), (-.030, .036), (-.055, .030), (-.062, .060), (-.080, .055), (-.085, .020), (-.10, .010)]
        cut("lc_p", [p, heart(0, .02, .85), heart(-.055, -.035, .6), heart(.055, -.035, .6), box2(-.075, -.066, -.030, -.060), box2(.030, -.066, .075, -.060)], m["pblack"], self.root)

    def set(self, M=None):
        self.root.matrix_world = FAR if M is None else M


def last_mats(m):
    n = D.mat
    m["cream"], m["pblack"], m["pgrey"], m["pmid"], m["plight"] = (n("pa_cream", (0.700, 0.620, 0.470), 0.95, (0.640, 0.560, 0.415), 34, 0.08), n("pa_black", (0.012, 0.011, 0.012), 0.92), n("pa_grey", (0.085, 0.078, 0.070), 0.95, (0.070, 0.064, 0.058), 60, 0.05),
                                                                 n("pa_mid", (0.245, 0.218, 0.180), 0.95, (0.220, 0.196, 0.160), 60, 0.05), n("pa_light", (0.470, 0.415, 0.320), 0.95, (0.435, 0.382, 0.292), 60, 0.05))
    m["phouse"] = n("pa_house", (0.128, 0.114, 0.096), 0.95, (0.112, 0.100, 0.084), 60, 0.05)
    m.update(darkb=U._wood("gt_darkb", (0.120, 0.078, 0.046), (0.060, 0.038, 0.023), "z", 1.0, 0.6), logs2=U._wood("gt_logs2", (0.150, 0.098, 0.057), (0.078, 0.050, 0.030), "x", 1.0, 0.5), slit=V.emit("gt_slit", (0.72, 0.84, 1.0), 1.6)[0],
             earth_=n("gt_earth", (0.110, 0.084, 0.058), 1.0, (0.070, 0.053, 0.037), 7, 0.6), strawt=_attr("gt_straw", 0.75, 0.2), strawd_=n("gt_strawd", (0.200, 0.140, 0.060), 1.0, (0.110, 0.076, 0.034), 30, 0.8), lampg_=V.emit("gt_lampg", (1.0, 0.62, 0.26), 2.2)[0],
             pine=U._wood("gt_pine", (0.330, 0.195, 0.098), (0.225, 0.128, 0.062), "z", 1.1, 0.35), tabl=U._wood("gt_tabl", (0.265, 0.150, 0.076), (0.170, 0.094, 0.047), "x", 1.1, 0.3), daylit=V.emit("gt_day", (0.66, 0.78, 0.92), 1.1)[0])
    return m


class Band:
    """The red ribbon across the road. set(points): it hangs flat between them; width along world up."""
    N_ = 60

    def __init__(self, m, w=0.021):
        n = self.N_
        self.w = w
        self.o = E.solid("rb_strip", np.zeros((2 * n, 3)), [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m["ribb"])

    def set(self, pts=None, t=0.0):
        self.o.hide_render = self.o.hide_viewport = pts is None
        if pts is None:
            return
        P = [V3(p) for p in pts]
        f = D.bez(P, self.N_ - 1) if len(P) > 2 else [P[0].lerp(P[1], i / (self.N_ - 1)) for i in range(self.N_)]
        out = []
        for k in (-1, 1):
            for i, p in enumerate(f):
                a = 0.60 * S(i * 0.21 + 1.1 * t) * S(PI * i / (self.N_ - 1))
                out.append(p + V3((0, S(a) * self.w * k, C(a) * self.w * k)) + V3((0, 0.004 * S(i * 0.5 + 2 * t), 0)))
        self.o.data.vertices.foreach_set("co", np.array(out, np.float32).ravel()), self.o.data.update()


class Sleeve_arm(VD.Arm):
    """Lena's own arm: an ochre jumper."""

    def __init__(self, name, m, s):
        super().__init__(name, dict(m, boyskin=m["kidskin"], pyj=m["ochre"], pyja=m["ochre"]), s)


class Green_arm(VD.Arm):
    """An arm in green cloth, a grown man's hand."""

    def __init__(self, name, m, s):
        super().__init__(name, dict(m, boyskin=m["palesk"], pyj=m["greenc"], pyja=m["greenc"]), s)


def snowcap(m, par, at, r, seed=1):
    return CN.heap("gt_flk", m["snow_"], par, at, r, seed)


def powder(m, g, many=620, seed=5):
    """The first snow on his nose and between his horns: a dusting, not a cap."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    b_ = np.array([v.co for v in bm.verts])
    t_ = np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    o = next(q for q in fam(g.hd) if q.name.startswith("gt_face"))
    n = len(o.data.vertices)
    P, N = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
    o.data.vertices.foreach_get("co", P), o.data.vertices.foreach_get("normal", N)
    P, N = P.reshape(-1, 3), N.reshape(-1, 3)
    if float((N * (P - P.mean(0))).sum()) < 0:                  # this sculpt is inside out
        N = -N
    r = np.random.default_rng(seed)
    up = np.clip((N[:, 2] - 0.15) / 0.6, 0, 1)
    nose = np.exp(-(P[:, 0] / 0.022) ** 2) * np.exp(-((P[:, 1] + 0.160) / 0.055) ** 2)      # thins out on every side
    brow = 2.2 * np.exp(-(P[:, 0] / 0.030) ** 2) * np.exp(-((P[:, 1] + 0.005) / 0.035) ** 2)
    lump = 0.25 + (np.sin(173 * P[:, 0] + 61 * P[:, 1]) * np.sin(97 * P[:, 1] - 140 * P[:, 0] + 1.3)).clip(0) ** 1.5 * 2
    w = up * (nose + brow) * lump
    ix = r.choice(n, many, p=w / w.sum())
    s_ = 0.00035 + 0.00085 * r.random(many) ** 2.4
    c = P[ix] + N[ix] * (0.0062 + s_[:, None] * 0.5)
    v = (c[:, None] + b_[None] * s_[:, None, None] * np.array((1.1, 1.1, 0.75))).reshape(-1, 3)
    f = (t_[None] + (np.arange(many) * len(b_))[:, None, None]).reshape(-1, 3)
    q = _grid("gt_flk", v, f, m["snow_"], None, g.hd)
    q.matrix_basis, q.matrix_parent_inverse = o.matrix_basis.copy(), o.matrix_parent_inverse.copy()
    return [q]

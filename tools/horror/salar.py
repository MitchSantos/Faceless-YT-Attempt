"""EP83: a salt desert at night, and the bird that eats gold.
Sets, all in one scene: the salt flat round the origin; the edge of the canyon at x = CX; our house and yard at x = HX; the room inside at x = IX.
The bird faces -Y with its feet on the ground at the origin; Bird.set() says how full it is, how bright, how far it has walked and where its head is."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import banya as BY
import barbe as A
import basso as BS
import belle as BL
import bengal as B
import birch as BI
import boto as BT
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import gogae as GO
import gott as GT
import hag as H
import hunan as HU
import murmur as MU
import ruban as RU
import school as SL
import soot as SO
import station as Q
import umi as U
import varde as VD
import village as V
import wheat as W

S, C, PI = math.sin, math.cos, math.pi
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease

CX, HX, IX = 3000.0, 6000.0, 9000.0
AIRK = 0.010


def nodes(m):
    nt = m.node_tree
    return nt, nt.nodes["Principled BSDF"], (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new


# ---------------------------------------------------------------- materials
def plate(name="sa_plate", col=(0.95, 0.58, 0.17), dark=(0.42, 0.20, 0.045)):
    """A feather of gold leaf: ribs across the vane, a bright rim, and the light of the body behind its root. Uses the uv (across, root to tip) and the attribute "tint"."""
    m = D.mat(name, col, 0.30)
    nt, b, N, link = nodes(m)
    uv, sx, at = N("UVMap"), N("SeparateXYZ"), N("Attribute")
    at.attribute_name = "tint"
    link(uv.outputs[0], sx.inputs[0])
    wv = N("TexWave")                                           # the barbs, slanted toward the tip
    wv.wave_type, wv.bands_direction, wv.inputs["Scale"].default_value, wv.inputs["Distortion"].default_value = "BANDS", "Y", 7.0, 0.6
    ab, cb = N("Math"), N("CombineXYZ")
    ab.operation = "ABSOLUTE"
    su, ad = N("Math"), N("Math")
    su.operation, su.inputs[1].default_value = "SUBTRACT", 0.5
    link(sx.outputs["X"], su.inputs[0]), link(su.outputs[0], ab.inputs[0])
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", -0.55
    link(ab.outputs[0], ad.inputs[0]), link(sx.outputs["Y"], ad.inputs[2])
    link(ad.outputs[0], cb.inputs["Y"]), link(cb.outputs[0], wv.inputs["Vector"])
    bp = N("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.35, 0.004
    link(wv.outputs["Fac"], bp.inputs["Height"]), link(bp.outputs[0], b.inputs["Normal"])
    mx = N("MixRGB")
    mx.inputs[1].default_value, mx.inputs[2].default_value = (*dark, 1), (*col, 1)
    link(at.outputs["Fac"], mx.inputs["Fac"]), link(mx.outputs[0], b.inputs["Base Color"])
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = 1.0, 0.33
    # the light under it: strongest at the root and along both edges
    rp, ed, mu, mu2 = N("MapRange"), N("MapRange"), N("Math"), N("Math")
    rp.inputs["From Min"].default_value, rp.inputs["From Max"].default_value, rp.inputs["To Min"].default_value, rp.inputs["To Max"].default_value = 0.05, 0.75, 1.0, 0.10
    ed.inputs["From Min"].default_value, ed.inputs["From Max"].default_value, ed.inputs["To Min"].default_value, ed.inputs["To Max"].default_value = 0.30, 0.50, 0.35, 1.25
    link(sx.outputs["Y"], rp.inputs["Value"]), link(ab.outputs[0], ed.inputs["Value"])
    mu.operation = mu2.operation = "MULTIPLY"
    link(rp.outputs[0], mu.inputs[0]), link(ed.outputs[0], mu.inputs[1]), link(mu.outputs[0], mu2.inputs[0])
    mu2.inputs[1].default_value = 0.0
    b.inputs["Emission Color"].default_value = (1.0, 0.50, 0.12, 1)
    link(mu2.outputs[0], b.inputs["Emission Strength"])
    return m, mu2.inputs[1]


def mats():
    m = SL.mats()
    m.update(MU.mats())
    birdmats(m)
    groundmats(m)
    return homemats(m)


def birdmats(m):
    n = D.mat
    met = lambda q, k=1.0: BI._metal(q, k)    # noqa: E731
    m["sa_plate"], m["sa_platek"] = plate()
    m["sa_core"], q = V.emit("sa_corem", (1.0, 0.38, 0.06), 1.0)
    m["sa_corek"] = q.inputs["Emission Strength"]
    m["sa_eye"], q = V.emit("sa_eyem", (1.0, 0.42, 0.05), 1.0)
    m["sa_eyek"] = q.inputs["Emission Strength"]
    q.inputs["Base Color"].default_value, q.inputs["Roughness"].default_value = (0.05, 0.02, 0.004, 1), 0.10
    m.update(
        sa_beak=met(n("sa_beak", (0.110, 0.080, 0.060), 0.34, (0.050, 0.038, 0.032), 90, 0.25), 0.45), sa_leg=met(n("sa_leg", (0.250, 0.150, 0.060), 0.42, (0.110, 0.066, 0.030), 140, 0.6), 0.55),
        sa_claw=n("sa_claw", (0.030, 0.024, 0.022), 0.30), sa_pup=n("sa_pup", (0.004, 0.003, 0.003), 0.10), sa_lid=met(n("sa_lid", (0.46, 0.26, 0.090), 0.45, (0.300, 0.150, 0.050), 160, 0.35), 0.6),
        sa_nug=met(n("sa_nug", (1.0, 0.66, 0.22), 0.30, (0.86, 0.50, 0.13), 60, 0.12), 1.0), sa_tongue=n("sa_tongue", (0.420, 0.110, 0.070), 0.45),
    )
    BS._lit(m["sa_nug"], (1.0, 0.50, 0.10), 0.10)
    return m


# ---------------------------------------------------------------- the bird
NA, NS = 48, 74                                                 # round the body, along the body


def catmull(P, n):
    """A smooth line through the points P, n of them at even distances."""
    P = np.asarray(P, float)
    Q_ = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q_) - 2):
        t = np.linspace(0, 1, 16, endpoint=False)[:, None]
        a, b, c, d = Q_[i - 1:i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    X = np.vstack(out + [P[-1:]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
    u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, X[:, k]) for k in range(3)], 1)


class Bird:
    """Alicanto. Feathers of gold leaf over something that glows."""
    BODY = 0.50                                                 # up to here the line along the body is trunk, after it neck

    def __init__(self, m, name="al", seed=5):
        self.m, self.n = m, name
        r = np.random.default_rng(seed)
        e = self.root = H.empty(name + "_root")
        F = [(j * NA + i, j * NA + (i + 1) % NA, (j + 1) * NA + (i + 1) % NA, (j + 1) * NA + i) for j in range(NS - 1) for i in range(NA)]
        self.core = E.solid(name + "_core", np.zeros((NS * NA, 3)), F, m["sa_core"], e)
        # the feathers that lie on it: along (0 tail .. 1 head), round (0 = back, +-pi = belly), length and width
        sp = []
        s, j = 1.0, 0
        while s > 0.02:
            neck = max(0.0, (s - 0.50) / 0.48)
            wide = 0.36 - 0.10 * (1 - neck) - 0.03 * neck                       # radians of one feather
            many = int(round(2 * PI / (wide * 0.62)))
            for i in range(many):
                a = 2 * PI * (i + 0.5 * (j % 2)) / many + r.normal() * 0.03 - PI
                sp.append((s + r.normal() * 0.003, a, 0.070 - 0.030 * neck + r.normal() * 0.004, wide * (1 + 0.08 * r.normal()), r.uniform(0.35, 1.0), r.uniform(0.6, 1.35)))
            s -= 0.0205 - 0.0075 * neck
            j += 1
        self.f = np.array(sp)
        nl, nw = 6, 5
        L_, W_ = np.meshgrid(np.linspace(0, 1, nl), np.linspace(-1, 1, nw), indexing="ij")
        self.L_, self.W_ = L_.ravel(), W_.ravel()
        self.shape = np.interp(self.L_, (0, 0.2, 0.55, 0.82, 1.0), (0.55, 0.85, 1.0, 0.78, 0.18))
        self.coat = self._plates(name + "_coat", len(sp), nl, nw, self.f[:, 4], e)
        # wings: (bone, place on it, length, width, layer)
        fl = []
        for i in range(10):
            fl.append((2, i / 9.0, 0.50 - 0.012 * i + 0.02 * (i < 2), 0.062, 0))
        for i in range(11):
            fl.append((1, i / 10.0, 0.40 - 0.006 * i, 0.060, 0))
        for row, (ln, nn) in enumerate(((0.25, 20), (0.17, 21), (0.11, 22))):
            for i in range(nn):
                u = i / (nn - 1) * 3
                fl.append((min(2, int(u)), u - min(2, int(u)), ln * r.uniform(0.94, 1.06), 0.054 - 0.004 * row, row + 1))
        self.wf = fl
        self.wing = [self._plates(f"{name}_wing{s_}", len(fl), 9, 5, r.uniform(0.35, 1.0, len(fl)), e) for s_ in (-1, 1)]
        g1, g2 = np.meshgrid(np.linspace(0, 1, 9), np.linspace(-1, 1, 5), indexing="ij")
        self.wL, self.wW = g1.ravel(), g2.ravel()
        self.wS = np.interp(self.wL, (0, 0.15, 0.6, 0.88, 1.0), (0.45, 0.80, 1.0, 0.86, 0.20))
        # the tail
        self.nt = 13
        self.tail = self._plates(name + "_tail", self.nt, 9, 5, r.uniform(0.4, 1.0, self.nt), e)
        self._head()
        self._legs()
        self.lamp = BZ.lamp(name + "_lamp", "POINT", (1.0, 0.60, 0.22), 0, 0.20)
        self.lamp2 = BZ.lamp(name + "_lamp2", "POINT", (1.0, 0.56, 0.18), 0, 0.10)
        for q in (self.lamp, self.lamp2):
            q.visible_glossy = False
        co = bpy.data.collections.new(name + "_nohead")         # the lamp over its back is a hand's breadth from its head: that one is left out
        for o in fam(self.head):
            if o.type in ("MESH", "CURVE"):
                co.objects.link(o)
        for q in co.collection_objects:
            q.light_linking.link_state = "EXCLUDE"
        self.lamp.light_linking.receiver_collection = co
        self.eye = V3((0, 0, 1))
        self.hide()

    # ---- pieces
    def _plates(self, nm, n, nl, nw, tint, par):
        k = nl * nw
        F = [(f * k + j * nw + i, f * k + j * nw + i + 1, f * k + (j + 1) * nw + i + 1, f * k + (j + 1) * nw + i) for f in range(n) for j in range(nl - 1) for i in range(nw - 1)]
        o = E.solid(nm, np.zeros((n * k, 3)), F, self.m["sa_plate"], par)
        me = o.data
        lay = me.uv_layers.new(name="UVMap")
        idx = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", idx)
        q = idx % k
        lay.data.foreach_set("uv", np.stack([(q % nw) / (nw - 1), (q // nw) / (nl - 1)], 1).astype(np.float32).ravel())
        a = me.attributes.new("tint", "FLOAT", "POINT")
        a.data.foreach_set("value", np.repeat(np.asarray(tint, np.float32), k))
        return o

    def _head(self):
        m, n = self.m, self.n
        e = self.head = H.empty(n + "_head")
        prof = lambda y: np.interp(y, (-0.092, -0.080, -0.050, -0.010, 0.035, 0.066, 0.078), (0.016, 0.030, 0.044, 0.054, 0.050, 0.030, 0.008))    # noqa: E731
        rows = []
        for y in np.linspace(-0.092, 0.078, 26):
            w = float(prof(y))
            rows.append([(C(a) * w * 0.92, float(y), 0.010 * (1 - abs(y) / 0.09) + S(a) * w * (1.02 if S(a) > 0 else 0.92)) for a in [2 * PI * i / 40 for i in range(40)]])
        D.loft(n + "_skull", rows, m["sa_lid"], e)
        r = np.random.default_rng(11)
        P, T_ = [], []                                          # small plates over the skull
        for j, y in enumerate(np.linspace(-0.066, 0.070, 12)):
            w = float(prof(y))
            for i in range(17):
                a = 2 * PI * (i + 0.5 * (j % 2)) / 17
                if abs(S(a) - 0.25) < 0.42 and -0.058 < y < 0.004:   # room for the eyes
                    continue
                c = V3((C(a) * w * 0.94, y, 0.010 * (1 - abs(y) / 0.09) + S(a) * w * 1.02))
                nn = V3((C(a), 0, S(a)))
                sd = V3((-S(a), 0, C(a)))
                for l_ in np.linspace(0, 1, 4):
                    for u in (-1, 0, 1):
                        ww = 0.0105 * float(np.interp(l_, (0, 0.5, 1), (0.6, 1, 0.25)))
                        P.append(c + nn * (0.0018 + 0.0042 * l_ - 0.0012 * u * u) + V3((0, 0.026 * l_, 0)) + sd * (u * ww))
                T_.append(r.uniform(0.35, 1.0))
        o = self._plates(n + "_cap", len(T_), 4, 3, T_, e)
        o.data.vertices.foreach_set("co", np.array(P, np.float32).ravel()), o.data.update()

        def beak(nm, y0, L, h0, w0, hook, up, par, nseg=18):
            rows = []
            for j in range(nseg):
                u = j / (nseg - 1)
                w, h = w0 * (1 - u) ** 0.62 + 0.0016, h0 * (1 - u ** 1.5) ** 0.8 + 0.0016
                y = y0 - L * u
                z = up * 0.002 - hook * u ** 2.6 + (0.010 * S(PI * min(1, u * 1.25)) if up > 0 else -0.003 * S(PI * u))
                rows.append([(C(a) * w, y, z + (S(a) * h if S(a) * up > 0 else S(a) * h * 0.16)) for a in [2 * PI * i / 28 for i in range(28)]])
            return D.loft(nm, rows, m["sa_beak"], par)
        beak(n + "_up", -0.070, 0.128, 0.032, 0.028, 0.030, 1, e)
        j_ = self.jaw = H.empty(n + "_jaw", e, (0, -0.052, -0.014))
        beak(n + "_lo", -0.020, 0.092, 0.017, 0.024, 0.000, -1, j_)
        D.loft(n + "_tng", [[(C(a) * 0.012 * (1 - 0.6 * u), -0.022 - 0.062 * u, 0.003 + S(a) * 0.004) for a in [2 * PI * i / 16 for i in range(16)]] for u in np.linspace(0, 1, 8)], m["sa_tongue"], j_)
        self.eyes, self.pup, self.lids = [], [], []
        for s in (-1, 1):
            q = H.empty(n + "_eye", e, (s * 0.0365, -0.036, 0.0225))
            q.rotation_euler = (0, 0, s * 1.02)                 # looks a little forward
            BY_ball(n + "_eyeb", 0.0205, m["sa_eye"], q)
            p = lathe(n + "_pup", [(0.0, 0.0012), (0.55, 0.0010), (0.98, 0.0), (1.0, -0.0008)], m["sa_pup"], q, (0, 0, 0), 32, False)
            p.matrix_local = tr((0, -0.0202, 0)) @ rot(PI / 2, 4, "X") @ Matrix.Scale(0.008, 4)
            self.pup.append(p)
            L_ = []
            for up in (1, -1):
                l_ = H.empty(n + "_lid", q)
                rows = [[(C(a) * 0.0222 * S(b_), -S(a) * 0.0222 * S(b_), up * 0.0222 * C(b_)) for a in [PI * (i / 24) for i in range(25)]] for b_ in np.linspace(0.05, PI / 2, 12)]
                D.loft(n + "_lidm", rows, m["sa_lid"], l_, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0010
                L_.append(l_)
            self.lids.append(L_)
            BY_ring(n + "_brow", 0.0236, 0.0030, m["sa_beak"], q)
            self.eyes.append(q)
        self.crest = []
        for i in range(9):                                      # wires with a coin of gold leaf at the end
            a = (i - 4) / 4.0
            q = H.empty(n + "_cr", e, (0.018 * a, 0.012 + 0.010 * abs(a), 0.052 - 0.006 * a * a))
            L_ = 0.150 - 0.036 * a * a
            pts = [V3((0.10 * a * u * L_ / 0.15, 0.060 * u ** 1.7, L_ * u)) for u in np.linspace(0, 1, 9)]
            D.tube(n + "_wire", pts, 0.0011, m["sa_beak"], q)
            c = lathe(n + "_coin", [(0.0, 0.0008), (0.0105, 0.0008), (0.0115, 0.0), (0.0105, -0.0008), (0.0, -0.0008)], m["sa_nug"], q, (0, 0, 0), 24, False)
            c.matrix_local = tr(pts[-1] + V3((0, 0, 0.010))) @ rot(PI / 2 + 0.2, 4, "X")
            self.crest.append(q)
        self.nug = nugget(m, n + "_nug", 0.024, 4)
        self.nug.parent = e

    def _legs(self):
        m, n = self.m, self.n
        self.leg = []
        for s in (-1, 1):
            th, sh, ft = H.empty(n + "_th"), H.empty(n + "_sh"), H.empty(n + "_ft")
            rows = []                                           # thigh: a drumstick, z along the bone
            for u in np.linspace(0, 1, 16):
                w = float(np.interp(u, (0, 0.12, 0.4, 0.8, 1.0), (0.060, 0.082, 0.070, 0.034, 0.022)))
                rows.append([(C(a) * w, S(a) * w * 1.18, 0.30 * u) for a in [2 * PI * i / 28 for i in range(28)]])
            D.loft(n + "_thm", rows, m["sa_core"], th)
            P, T_ = [], []
            r = np.random.default_rng(7)
            for j, u in enumerate(np.linspace(0.02, 0.84, 9)):
                w = float(np.interp(u, (0, 0.12, 0.4, 0.8, 1.0), (0.060, 0.082, 0.070, 0.034, 0.022)))
                k = 13 if u < 0.5 else 9
                for i in range(k):
                    a = 2 * PI * (i + 0.5 * (j % 2)) / k
                    c, nn, sd = V3((C(a) * w, S(a) * w * 1.18, 0.30 * u)), V3((C(a), S(a), 0)), V3((-S(a), C(a), 0))
                    for l_ in np.linspace(0, 1, 5):
                        for x in (-1, 0, 1):
                            ww = w * 0.36 * float(np.interp(l_, (0, 0.5, 1), (0.7, 1, 0.2)))
                            P.append(c + nn * (0.003 + 0.006 * l_ - 0.002 * x * x - 0.10 * w * l_) + V3((0, 0, 0.062 * l_)) + sd * (x * ww))
                    T_.append(r.uniform(0.35, 1.0))
            o = self._plates(n + "_thp", len(T_), 5, 3, T_, th)
            o.data.vertices.foreach_set("co", np.array(P, np.float32).ravel()), o.data.update()
            rows = []                                           # shank: scales like rings
            for u in np.linspace(0, 1, 60):
                w = float(np.interp(u, (0, 0.06, 0.2, 0.9, 1.0), (0.022, 0.024, 0.0165, 0.0170, 0.020))) * (1 + 0.05 * S(u * 95))
                rows.append([(C(a) * w, S(a) * w * 1.12, 0.33 * u) for a in [2 * PI * i / 22 for i in range(22)]])
            D.loft(n + "_shm", rows, m["sa_leg"], sh)
            for a, L_ in ((0.0, 0.150), (0.50, 0.125), (-0.50, 0.125), (PI, 0.070)):   # toes
                d = V3((S(a), -C(a), 0))
                up = V3((0, 0, 1))
                sd = d.cross(up)
                rows = []
                for u in np.linspace(0, 1, 26):
                    w = float(np.interp(u, (0, 0.10, 0.85, 1.0), (0.017, 0.0165, 0.0115, 0.0095))) * (1 + 0.07 * S(u * 42))
                    z = 0.012 + 0.012 * S(PI * min(1, u * 1.2)) * (1 - u)
                    rows.append([tuple(d * (L_ * u) + sd * (C(b_) * w) + up * (z + S(b_) * w * 0.80)) for b_ in [2 * PI * i / 16 for i in range(16)]])
                D.loft(n + "_toe", rows, m["sa_leg"], ft)
                rows = []
                for u in np.linspace(0, 1, 12):
                    w = 0.0090 * (1 - u) ** 0.8 + 0.0008
                    rows.append([tuple(d * (L_ - 0.004 + 0.036 * u) + sd * (C(b_) * w) + up * (0.014 - 0.012 * u ** 2 + 0.006 * S(PI * u) + S(b_) * w)) for b_ in [2 * PI * i / 12 for i in range(12)]])
                D.loft(n + "_claw", rows, m["sa_claw"], ft)
            self.leg.append((th, sh, ft))

    # ---- calls
    def objs(self):
        return [o for q in (self.root, self.head, *[e for l_ in self.leg for e in l_]) for o in fam(q) if o.type != "EMPTY"]

    def hide(self):
        self.root.matrix_world = self.head.matrix_world = FAR
        for l_ in self.leg:
            for e in l_:
                e.matrix_world = FAR
        self.lamp.data.energy = self.lamp2.data.energy = 0
        self.lamp.location = self.lamp2.location = (0, 0, -300)

    def set(self, M, full=0.5, glow=1.0, walk=0.0, stride=0.20, lift=0.07, still=0.0, head=None, aim=None, jaw=0.0, lids=1.0, pupil=1.0, bulge=None, wing=0.0, t=0.0, eyes=1.0, nug=False, power=1.0, bend=0.0, roll=1.0):
        """M: where it stands (feet), facing -Y. full 0..1. walk: metres walked. still 1: both feet down. head: place of the head in its own frame (None: carried high);
        aim: a world point the head looks at, or a direction in its own frame as ("dir", x, y, z). bulge 0..1: something sliding down the neck. wing 0..1: open."""
        m = self.m
        f = full
        ph = walk / (2 * stride) if stride else 0.0
        A_ = 0.6 * stride
        feet = []
        for i in range(2):
            p = (ph + 0.5 * i) % 1.0
            if p < 0.6:
                y, z, pit = -A_ + 2 * A_ * p / 0.6, 0.0, 0.0
            else:
                q = (p - 0.6) / 0.4
                y, z, pit = A_ - 2 * A_ * (q * q * (3 - 2 * q)), lift * S(PI * q), 0.75 * S(PI * q) * min(1.0, lift / 0.09)
            y, z, pit = y * (1 - still), z * (1 - still), pit * (1 - still)
            feet.append((y, z, pit))
        w8 = (1 - still) * roll
        sway = S(2 * PI * ph + 0.35) * w8                       # leans over the foot that stands
        bob = abs(C(2 * PI * ph)) * w8
        zb = 0.64 - 0.130 * f + (0.010 + 0.10 * lift) * bob     # height of the body's line
        Rb = rot(0.13 * f * sway + 0.03 * sway, 4, "Y") @ rot(-0.05 * sway, 4, "Z") @ rot(bend, 4, "X")
        X_ = tr((0.035 * f * sway, 0, 0)) @ tr((0, 0, zb)) @ Rb @ tr((0, 0, -zb))
        # the line from the tail over the chest up to the head
        hp = V3(head) if head is not None else V3((0, -0.40, 1.20 - 0.10 * f))
        Xi = X_.inverted()
        h_ = Xi @ hp
        a_ = V3((0, -0.23 - 0.10 * f, zb + 0.030))              # the chest
        up = max(0.10, (h_ - a_).length)
        n1 = a_ + V3((0, -0.055 - 0.01 * f, 0.10)) * min(1.2, up / 0.40)
        back = (h_ - n1)
        n2 = n1.lerp(h_, 0.55) + V3((0, 0.055 * min(1.0, up / 0.5), -0.004)) - V3((0, back.y, 0)) * 0.10
        nb = h_ + V3((0, 0.020, -0.016))
        P = catmull([(0, 0.44 + 0.03 * f, zb + 0.030), (0, 0.24, zb + 0.012), (0, 0.0, zb), tuple(a_), tuple(n1), tuple(n2), tuple(nb)], NS)
        T_ = np.gradient(P, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        sd = np.cross(T_, np.array((0, 0, 1.0)) * 0 + np.stack([np.zeros(NS), -T_[:, 2] * 0 + 0.0, np.ones(NS)], 1))
        sd = np.where(np.linalg.norm(sd, axis=1)[:, None] < 0.05, np.array((-1.0, 0, 0)), sd)
        sd /= np.linalg.norm(sd, axis=1)[:, None]
        for i in range(1, NS):                                  # never flips
            if sd[i] @ sd[i - 1] < 0:
                sd[i] = -sd[i]
        nr = np.cross(sd, T_)
        nr *= np.sign(nr[NS // 4, 2])
        # the trunk ends where the line passes the chest
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        ic = int(np.argmin(np.linalg.norm(P - np.array(a_), axis=1)))
        u = np.where(np.arange(NS) <= ic, 0.5 * L / L[ic], 0.5 + 0.5 * (L - L[ic]) / (L[-1] - L[ic]))
        br = 1 + 0.018 * S(2.1 * t) * (0.4 + 0.6 * still)       # breathes
        xs = (0.0, 0.06, 0.16, 0.30, 0.42, 0.50, 0.58, 0.68, 0.82, 1.0)
        lo_w, hi_w = (0.018, 0.070, 0.118, 0.140, 0.128, 0.104, 0.072, 0.051, 0.042, 0.040), (0.026, 0.140, 0.250, 0.318, 0.296, 0.232, 0.136, 0.082, 0.054, 0.042)
        lo_d, hi_d = (0.016, 0.070, 0.130, 0.160, 0.158, 0.130, 0.080, 0.052, 0.042, 0.040), (0.026, 0.160, 0.290, 0.385, 0.370, 0.265, 0.142, 0.082, 0.054, 0.042)
        lo_u, hi_u = (0.018, 0.070, 0.116, 0.130, 0.110, 0.078, 0.056, 0.047, 0.042, 0.040), (0.026, 0.120, 0.180, 0.205, 0.170, 0.100, 0.070, 0.056, 0.048, 0.042)
        mixp = lambda a, b: np.interp(u, xs, np.array(a) * (1 - f) + np.array(b) * f) * br    # noqa: E731
        w, dn, uu = mixp(lo_w, hi_w), mixp(lo_d, hi_d), mixp(lo_u, hi_u)
        if bulge is not None:                                   # a lump on its way down
            q = 1.0 - bulge
            g_ = np.exp(-((u - (0.44 + 0.55 * q)) / 0.034) ** 2) * min(1.0, 6 * bulge + 0.2) * min(1.0, max(0.0, (1.0 - bulge) * 5))
            w, dn, uu = w + 0.026 * g_, dn + 0.036 * g_, uu + 0.018 * g_
        self.tab = (P, sd, nr, u, w, dn, uu)

        def surf(uv, a, h):
            """points on the body: along, round (0 = back), above the skin"""
            x = np.interp(uv, u, np.arange(NS))
            g_ = lambda T: np.stack([np.interp(x, np.arange(NS), T[:, k]) for k in range(3)], -1)    # noqa: E731
            c_, s_, n_ = g_(P), g_(sd), g_(nr)
            w_, d_, u_ = np.interp(uv, u, w), np.interp(uv, u, dn), np.interp(uv, u, uu)
            ca, sa = np.cos(a), np.sin(a)
            v_ = np.where(ca > 0, u_, d_)
            q = np.clip(-uv / 0.062, 0, 1)                      # behind the last ring everything runs together into a point
            c_, k = c_ - T_[0] * (0.10 * q)[:, None], 1 - q ** 1.4 * 0.97
            return c_ + s_ * (sa * (w_ + h) * k)[:, None] + n_ * (ca * (v_ + h) * k)[:, None]
        a = 2 * PI * np.arange(NA) / NA
        uu_, aa = np.repeat(u, NA), np.tile(a, NS)
        shut = np.clip(1 - uu_ / 0.05, 0, 1) ** 2                  # and what glows is shut there
        self._co(self.core, surf(uu_, aa, -0.006 - 0.020 * np.clip((uu_ - 0.90) / 0.06, 0, 1) - 0.024 * shut))
        fe = self.f
        s_ = (fe[:, 0][:, None] - fe[:, 2][:, None] * self.L_[None] * (1.0 + 0.10 * f)).ravel()
        wf = 1.0 - 0.20 * f
        aa = (fe[:, 1][:, None] + 0.5 * fe[:, 3][:, None] * wf * self.W_[None] * self.shape[None]).ravel()
        thick = np.interp(fe[:, 0], (0.0, 0.5, 1.0), (1.0, 1.0, 0.45))[:, None]
        flut = 1 + 0.25 * np.sin(5.0 * t + 40 * fe[:, 1] + 90 * fe[:, 0])[:, None]
        hh = (thick * (0.002 + (0.013 + 0.010 * f) * fe[:, 5][:, None] * flut * self.L_[None] ** 1.4 - 0.004 * self.W_[None] ** 2)).ravel()
        self._co(self.coat, surf(np.maximum(s_, -0.062), aa, hh))
        self._tail(P, zb, f, t, wing)
        self._wings(P, zb, f, t, wing, w, dn, uu)
        self.root.matrix_world = M @ X_
        # legs
        for i, s in enumerate((-1, 1)):
            y, z, pit = feet[i]
            hip = X_ @ V3((s * (0.082 + 0.060 * f), 0.045, zb - 0.070 - 0.10 * f))
            sole = V3((s * (0.085 + 0.055 * f), y + 0.020, z))
            Rf = rot(pit, 4, "X")
            an = sole + V3((0, 0.012, 0.016)) + Rf.to_3x3() @ V3((0, 0, 0.004))
            v = an - hip
            L1, L2 = 0.30, 0.33
            d_ = min(v.length, L1 + L2 - 0.004)
            v.normalize()
            a1 = (L1 * L1 - L2 * L2 + d_ * d_) / (2 * d_)
            hh_ = math.sqrt(max(1e-6, L1 * L1 - a1 * a1))
            pole = V3((s * 0.10, 1.0, 0.10))
            pole = (pole - v * pole.dot(v)).normalized()
            kn = hip + v * a1 + pole * hh_
            th, sh, ft = self.leg[i]
            th.matrix_world = M @ along(hip, kn)
            sh.matrix_world = M @ along(kn, an)
            ft.matrix_world = M @ tr(sole) @ rot(-s * 0.10, 4, "Z") @ Rf
        # the head
        He = M @ hp
        if aim is None:
            d = M.to_3x3() @ V3((0, -1, -0.10))
        elif isinstance(aim, tuple) and aim[0] == "dir":
            d = M.to_3x3() @ V3(aim[1:4])
        else:
            d = V3(aim) - He
        d.normalize()
        z_ = V3((0, 0, 1)) if abs(d.z) < 0.97 else M.to_3x3() @ V3((0, -1, 0))
        x_ = (-d).cross(z_).normalized()
        z_ = x_.cross(-d).normalized()
        Hm = Matrix(((x_.x, -d.x, z_.x, He.x), (x_.y, -d.y, z_.y, He.y), (x_.z, -d.z, z_.z, He.z), (0, 0, 0, 1)))
        self.H = Hm @ Matrix.Scale(1.18, 4)
        self.head.matrix_world = self.H
        self.jaw.rotation_euler.x = -0.62 * jaw
        for s, q in enumerate(self.lids):
            q[0].rotation_euler.x = -0.72 * lids + 0.0
            q[1].rotation_euler.x = 0.90 * lids
        for q in self.pup:
            q.matrix_local = tr((0, -0.0202, 0)) @ rot(PI / 2, 4, "X") @ Matrix.Diagonal((0.0105 * pupil, 0.0128 * (0.55 + 0.45 * pupil), 1.0, 1))
        for i, q in enumerate(self.crest):
            q.rotation_euler = (0.10 + 0.07 * S(3.1 * t + i) + 0.35 * jaw, 0.05 * S(2.3 * t + 2 * i), 0)
        self.nug.hide_render = self.nug.hide_viewport = not nug
        self.nug.matrix_local = tr((0.0, -0.140, -0.020 - 0.030 * jaw)) @ rot(0.5, 4, "Z")
        self.eye = self.H @ V3((0, -0.06, 0.02))
        # the light
        m["sa_corek"].default_value = 2.1 * glow
        m["sa_platek"].default_value = 0.85 * glow
        m["sa_eyek"].default_value = 0.95 * eyes
        W_ = M @ X_
        self.lamp.location = W_ @ V3((0, -0.02, zb + 0.46 + 0.10 * f))
        self.lamp2.location = W_ @ V3((0, -0.10, max(0.055, 0.10 + 0.10 * (1 - f))))
        self.lamp.data.energy = 52.0 * glow * (0.35 + 0.65 * f) * power
        self.lamp2.data.energy = 12.0 * glow * (0.35 + 0.65 * f) * power
        self.mid = W_ @ V3((0, 0, zb))

    def _co(self, o, X):
        o.data.vertices.foreach_set("co", X.astype(np.float32).ravel())
        o.data.update()

    def _tail(self, P, zb, f, t, wing):
        out = []
        p0 = V3(P[0]) + V3((0, -0.06, 0.004))
        for i in range(self.nt):
            a = (i - (self.nt - 1) / 2) / ((self.nt - 1) / 2)
            yaw, pit = a * (0.62 + 0.45 * wing), 0.52 - 0.22 * a * a + 0.02 * S(2.2 * t + i)
            d = V3((S(yaw) * C(pit), C(yaw) * C(pit), S(pit)))
            sd = d.cross(V3((0, 0, 1))).normalized()
            up = sd.cross(d)
            L_ = 0.44 - 0.08 * a * a
            q = p0 + V3((a * 0.035, 0, -0.012 * abs(a) + 0.0035 * (i % 2)))
            c = np.array(q)[None] + np.outer(self.wL * L_, d) + np.outer(0.10 * self.wL ** 2.4, np.array((0, 0, -1.0)))
            out.append(c + np.outer(self.wW * self.wS * 0.036, sd) + np.outer(-0.006 * self.wW ** 2, up))
        self._co(self.tail, np.vstack(out))

    def _wings(self, P, zb, f, t, k, w, dn, uu):
        """k 0: folded on the flank, 1: spread."""
        wb = lambda y: np.interp(-np.asarray(y), -P[::-1, 1][::-1][:NS], w)    # noqa: E731,F841
        body = P[:, 1] > P[int(NS * 0.35), 1] - 0.30
        ys, ws, cz = P[body, 1][::-1], w[body][::-1], P[body, 2][::-1]
        ds, us = dn[body][::-1], uu[body][::-1]
        for o, s in zip(self.wing, (-1, 1)):
            sh = V3((s * (0.080 + 0.120 * f), -0.200, zb + 0.062 + 0.030 * f))
            e_ = lambda a, b: a + (b - a) * k                    # noqa: E731
            U1 = V3((s * e_(0.30, 0.86), e_(0.95, 0.10), e_(-0.12, 0.50))).normalized() * 0.20
            U2 = V3((s * e_(0.06, 0.96), e_(-0.60, -0.10), e_(-0.26, 0.28))).normalized() * e_(0.10, 0.24)
            U3 = V3((s * e_(-0.02, 0.93), e_(1.0, 0.18), e_(-0.10, 0.34))).normalized() * e_(0.16, 0.22)
            J = [sh, sh + U1, sh + U1 + U2, sh + U1 + U2 + U3]
            out = []
            for i, (b_, u, L_, wd, row) in enumerate(self.wf):
                p = J[b_].lerp(J[b_ + 1], u)
                g = (b_ + u) / 3.0                              # 0 at the shoulder, 1 at the tip
                fo = V3((s * 0.03, 1.0, -0.16 - 0.10 * (1 - g)))
                op = V3((s * (0.12 + 1.50 * max(0.0, g - 0.22)), 0.22, -1.0 + 1.75 * max(0.0, g - 0.25)))
                d = fo.lerp(op, k).normalized()
                n_ = (V3((s, 0, 0.18)).lerp(V3((-s * 0.10, -1.0, 0.16)), k)).normalized()
                sd = d.cross(n_).normalized()
                n_ = sd.cross(d) * (1 if sd.cross(d).dot(n_) > 0 else -1)
                off = 0.006 + 0.0055 * row + 0.0022 * (i % 2)
                q = np.array(p + n_ * off + d * (-0.03 * (row > 0)))
                c = q[None] + np.outer(self.wL * L_ * (0.86 + 0.14 * k), d) + np.outer(-0.030 * k * self.wL ** 2, n_)
                v = c + np.outer(self.wW * self.wS * wd * 0.62 * (1 + 0.25 * k), sd) + np.outer((-0.005 * self.wW ** 2 + 0.004 * self.wL), n_)
                if k < 0.98:                                    # the flank pushes it out
                    x = v[:, 0] * s
                    W1, Z1 = np.interp(v[:, 1], ys, ws), np.interp(v[:, 1], ys, cz)
                    Dn, Up = np.interp(v[:, 1], ys, ds), np.interp(v[:, 1], ys, us)
                    dz = v[:, 2] - Z1
                    q_ = 1 - (dz / np.where(dz > 0, Up, Dn)) ** 2
                    lim = np.where(q_ > 0, W1 * np.sqrt(np.maximum(q_, 0)), 0) + 0.018 + off
                    lim = np.where(v[:, 1] > ys[-1] + 0.02, 0, lim)
                    v[:, 0] = s * np.maximum(x, lim * (1 - k) + (lim - 0.03) * k)
                out.append(v)
            self._co(o, np.vstack(out))


def along(a, b):
    """A frame at a with z toward b."""
    d = V3(b) - V3(a)
    return tr(a) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()


def BY_ball(name, r, m, par, seg=32, ring=20):
    rows = [[(C(a) * S(b) * r, S(a) * S(b) * r, C(b) * r) for a in [2 * PI * i / seg for i in range(seg)]] for b in np.linspace(0.02, PI - 0.02, ring)]
    return D.loft(name, rows, m, par)


def BY_ring(name, R, r, m, par, n=36, k=10):
    """A ring that stands up, facing -Y."""
    V_, F = [], []
    for i in range(n):
        a = 2 * PI * i / n
        for j in range(k):
            b = 2 * PI * j / k
            V_.append(((R + r * C(b)) * C(a), r * S(b) - 0.0045, (R + r * C(b)) * S(a)))
            F.append((i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j))
    return E.solid(name, np.array(V_), F, m, par)


def nugget(m, name, r, seed=1, key="sa_nug"):
    """A lump of gold, smooth in the hollows."""
    rows = []
    n, k = 44, 26
    for j in range(k):
        b = 0.02 + (PI - 0.04) * j / (k - 1)
        row = []
        for i in range(n):
            a = 2 * PI * i / n
            d = V3((C(a) * S(b), S(a) * S(b), C(b)))
            q = 1 + 0.34 * noise.noise(d * 1.6 + V3((seed * 7.1, 0, 0))) + 0.22 * abs(noise.noise(d * 3.6 + V3((0, seed * 3.7, 0)))) + 0.05 * noise.noise(d * 12)
            row.append((d.x * r * q * 1.12, d.y * r * q * 0.98, d.z * r * q * 0.86))
        rows.append(row)
    return D.loft(name, rows, m[key], None)


# ---------------------------------------------------------------- ground: plates of salt with raised rims
G_ = 1.35                                                       # about how wide one plate is


def _seed(ix, iy):
    """The middle of plate (ix, iy)."""
    h1 = np.sin(ix * 127.1 + iy * 311.7) * 43758.5453
    h2 = np.sin(ix * 269.5 + iy * 183.3) * 43758.5453
    return (ix + 0.5 + 0.72 * (h1 - np.floor(h1) - 0.5) + 0.5 * (iy % 2)) * G_, (iy + 0.5 + 0.60 * (h2 - np.floor(h2) - 0.5)) * G_ * 0.90


def plates(x, y):
    """Distance to the nearest rim, and a number 0..1 for the plate."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    iy = np.floor(y / (G_ * 0.90))
    ix = np.floor(x / G_)
    best, bx_, by_ = np.full(x.shape, 1e9), np.zeros(x.shape), np.zeros(x.shape)
    cs = []
    for j in (-2, -1, 0, 1, 2):
        for i in (-2, -1, 0, 1, 2):
            px, py = _seed(ix + i, iy + j)
            d = (px - x) ** 2 + (py - y) ** 2
            cs.append((px, py))
            c = d < best
            best, bx_, by_ = np.where(c, d, best), np.where(c, px, bx_), np.where(c, py, by_)
    rim = np.full(x.shape, 1e9)
    for px, py in cs:
        dx, dy = px - bx_, py - by_
        L = np.hypot(dx, dy)
        ok = L > 1e-6
        L = np.where(ok, L, 1)
        q = ((px + bx_) / 2 - x) * dx / L + ((py + by_) / 2 - y) * dy / L
        rim = np.where(ok, np.minimum(rim, q), rim)
    r = np.sin(bx_ * 12.9898 + by_ * 78.233) * 43758.5453
    return np.maximum(rim, 0), r - np.floor(r)


def gz(x, y, more=False):
    """The height of the salt."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    wx, wy = x + 0.10 * HU.nz(x, y, 1.3, 3.0) + 0.030 * HU.nz(x, y, 5.0, 9.0), y + 0.10 * HU.nz(x, y, 1.3, 13.0) + 0.030 * HU.nz(x, y, 5.0, 19.0)
    d, c = plates(wx, wy)
    a = 0.72 + 0.5 * HU.nz(x, y, 0.8, 5.0)
    rim = np.exp(-(d / 0.050) ** 1.5)
    z = 0.050 * a * rim + 0.012 * np.exp(-(d / 0.22) ** 2) + 0.010 * HU.nz(x, y, 0.35, 1.0) + 0.0030 * HU.nz(x, y, 9.0, 2.0) * (1 + 2.5 * rim) + 0.007 * (c - 0.5)
    return (z, rim, c) if more else z


def gz1(x, y):
    return float(gz(np.array([x]), np.array([y]))[0])


def gridfast(name, X, Y, Z, m, attr=None):
    """Arrays (rows, columns) as one smooth mesh, quickly."""
    ny, nx = X.shape
    me = bpy.data.meshes.new(name)
    i = np.arange(nx * ny, dtype=np.int32).reshape(ny, nx)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1)
    n = len(q) // 4
    me.vertices.add(nx * ny), me.loops.add(4 * n), me.polygons.add(n)
    me.vertices.foreach_set("co", np.stack([X, Y, Z], -1).astype(np.float32).ravel())
    me.loops.foreach_set("vertex_index", q)
    me.polygons.foreach_set("loop_start", np.arange(0, 4 * n, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(n, bool))
    me.update(calc_edges=True)
    for k, v in (attr or {}).items():
        a = me.attributes.new(k, "FLOAT", "POINT")
        a.data.foreach_set("value", np.asarray(v, np.float32).ravel())
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def saltmat(name="sa_salt", far=False):
    """White crust on the rims, a dusty pale floor in the plates. Attributes rim and cell; far away the rims are drawn by the shader."""
    m = D.mat(name, (0.60, 0.60, 0.60), 0.80, (0.44, 0.43, 0.44), 2.6, 0.0)
    nt, b, N, link = nodes(m)
    src = b.inputs["Base Color"].links[0].from_socket
    tc = next(q for q in nt.nodes if q.type == "TEX_COORD")
    mx, hs = N("MixRGB"), N("MixRGB")
    if far:
        vo, mr = N("TexVoronoi"), N("MapRange")
        vo.feature, vo.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 0.72
        link(tc.outputs["Object"], vo.inputs["Vector"])
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.0, 0.075, 1.0, 0.0
        link(vo.outputs["Distance"], mr.inputs["Value"])
        rim, cell = mr.outputs[0], vo.outputs["Distance"]
    else:
        a, c = N("Attribute"), N("Attribute")
        a.attribute_name, c.attribute_name = "rim", "cell"
        rim, cell = a.outputs["Fac"], c.outputs["Fac"]
    hs.blend_type, hs.inputs[0].default_value = "MULTIPLY", 1.0
    rp = N("ValToRGB")
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.80, 0.74, 0.72, 1), (1.0, 1.0, 1.0, 1)
    link(cell, rp.inputs[0]), link(src, hs.inputs[1]), link(rp.outputs[0], hs.inputs[2])
    mx.inputs[2].default_value = (0.86, 0.87, 0.88, 1)
    link(rim, mx.inputs[0]), link(hs.outputs[0], mx.inputs[1]), link(mx.outputs[0], b.inputs["Base Color"])
    n1, n2, ad, bp = N("TexNoise"), N("TexVoronoi"), N("Math"), N("Bump")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 42, 6
    n2.inputs["Scale"].default_value = 85
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.45
    link(tc.outputs["Object"], n1.inputs["Vector"]), link(tc.outputs["Object"], n2.inputs["Vector"])
    link(n2.outputs["Distance"], ad.inputs[0]), link(n1.outputs["Fac"], ad.inputs[2]), link(ad.outputs[0], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.65, 0.010
    link(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.30
    return m


def rockmat(name="sa_rock", a=(0.255, 0.115, 0.070), b_=(0.135, 0.062, 0.048), pale=(0.440, 0.285, 0.195), tall=1.0):
    """Red rock in layers: thin pale bands, darker ones between them."""
    m = D.mat(name, a, 0.95, b_, 1.3, 0.0)
    nt, b, N, link = nodes(m)
    src = b.inputs["Base Color"].links[0].from_socket
    tc = next(q for q in nt.nodes if q.type == "TEX_COORD")
    sx, ns, ad, no, rp, mx = N("SeparateXYZ"), N("TexNoise"), N("Math"), N("TexNoise"), N("ValToRGB"), N("MixRGB")
    link(tc.outputs["Object"], sx.inputs[0]), link(tc.outputs["Object"], ns.inputs["Vector"])
    ns.inputs["Scale"].default_value = 0.9 / tall
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.55 * tall
    link(ns.outputs["Fac"], ad.inputs[0]), link(sx.outputs["Z"], ad.inputs[2])
    no.noise_dimensions = "1D"
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 2.1 / tall, 5
    link(ad.outputs[0], no.inputs["W"])
    e = rp.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = 0.50, 0.66, (0, 0, 0, 1), (1, 1, 1, 1)
    link(no.outputs["Fac"], rp.inputs[0]), link(rp.outputs[0], mx.inputs[0]), link(src, mx.inputs[1])
    mx.inputs[2].default_value = (*pale, 1)
    link(mx.outputs[0], b.inputs["Base Color"])
    n1, a2, bp = N("TexNoise"), N("Math"), N("Bump")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 7.0 / tall, 9
    a2.operation, a2.inputs[1].default_value = "MULTIPLY_ADD", 0.8
    link(tc.outputs["Object"], n1.inputs["Vector"]), link(no.outputs["Fac"], a2.inputs[0]), link(n1.outputs["Fac"], a2.inputs[2]), link(a2.outputs[0], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.75, 0.10 * tall
    link(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.12
    return m


def dust(name="sa_dust", a=(0.330, 0.205, 0.135), b_=(0.215, 0.120, 0.080)):
    """Red dust with a thin skin of salt on it in patches."""
    m = D.mat(name, a, 0.97, b_, 2.0, 0.0)
    nt, b, N, link = nodes(m)
    src = b.inputs["Base Color"].links[0].from_socket
    tc = next(q for q in nt.nodes if q.type == "TEX_COORD")
    n1, rp, mx, n2, bp = N("TexNoise"), N("ValToRGB"), N("MixRGB"), N("TexNoise"), N("Bump")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 0.85, 7
    e = rp.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = 0.53, 0.66, (0, 0, 0, 1), (0.8, 0.8, 0.8, 1)
    mx.inputs[2].default_value = (0.60, 0.56, 0.54, 1)
    link(tc.outputs["Object"], n1.inputs["Vector"]), link(n1.outputs["Fac"], rp.inputs[0]), link(rp.outputs[0], mx.inputs[0]), link(src, mx.inputs[1]), link(mx.outputs[0], b.inputs["Base Color"])
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 30, 8
    link(tc.outputs["Object"], n2.inputs["Vector"]), link(n2.outputs["Fac"], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.7, 0.012
    link(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.10
    return m


def groundmats(m):
    a = lambda q, k=AIRK, most=0.96: BI.air(q, k, most)    # noqa: E731
    m.update(sa_salt=a(saltmat(), 0.0085), sa_salt2=a(saltmat("sa_saltf", True), 0.0085), sa_rock=a(rockmat(), 0.0050), sa_dust=a(dust(), 0.0085),
             sa_far=a(rockmat("sa_farrock", (0.270, 0.130, 0.105), (0.190, 0.092, 0.080), (0.300, 0.165, 0.130), 60.0), 0.00135, 0.93), sa_snow=a(D.mat("sa_snow", (0.62, 0.66, 0.74), 0.9), 0.00100, 0.90),
             sa_stone=a(D.mat("sa_stone", (0.235, 0.130, 0.090), 0.95, (0.130, 0.072, 0.056), 9, 0.7), 0.0085), sa_milk=milky(),
             sa_far2=a(rockmat("sa_farrock2", (0.300, 0.140, 0.100), (0.170, 0.080, 0.068), (0.460, 0.300, 0.215), 11.0), 0.0042, 0.90))
    return m


def milky(name="sa_milk"):
    """The Milky Way on the inside of a big ball: light only, nothing between the clouds."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, link = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, nm = N("TexCoord"), N("VectorMath")
    nm.operation = "NORMALIZE"
    link(tc.outputs["Object"], nm.inputs[0])
    ax = V3((0.78, 0.18, 0.60)).normalized()                    # square to the band
    dt, n1, n2, a1, ga, sq, rp, mu, rf = N("VectorMath"), N("TexNoise"), N("TexNoise"), N("Math"), N("Math"), N("Math"), N("ValToRGB"), N("Math"), N("MapRange")
    dt.operation, dt.inputs[1].default_value = "DOT_PRODUCT", ax
    link(nm.outputs[0], dt.inputs[0])
    for q, s, d in ((n1, 2.6, 10), (n2, 11.0, 12)):
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value, q.inputs["Roughness"].default_value = s, d, 0.62
        link(nm.outputs[0], q.inputs["Vector"])
    a1.operation, a1.inputs[1].default_value = "MULTIPLY_ADD", 0.20   # the band wavers
    sb = N("Math")
    sb.operation, sb.inputs[1].default_value = "SUBTRACT", 0.5
    link(n1.outputs["Fac"], sb.inputs[0]), link(sb.outputs[0], a1.inputs[0]), link(dt.outputs["Value"], a1.inputs[2])
    sq.operation, sq.inputs[1].default_value = "POWER", 2.0
    ab = N("Math")
    ab.operation = "ABSOLUTE"
    link(a1.outputs[0], ab.inputs[0]), link(ab.outputs[0], sq.inputs[0])
    ga.operation, ga.inputs[1].default_value = "MULTIPLY", -44.0
    ex = N("Math")
    ex.operation = "EXPONENT"
    link(sq.outputs[0], ga.inputs[0]), link(ga.outputs[0], ex.inputs[0])
    rf.inputs["From Min"].default_value, rf.inputs["From Max"].default_value = 0.36, 0.78      # dark lanes
    link(n2.outputs["Fac"], rf.inputs["Value"])
    mu.operation = "MULTIPLY"
    link(ex.outputs[0], mu.inputs[0]), link(rf.outputs[0], mu.inputs[1])
    e = rp.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = 0.0, 1.0, (0.16, 0.22, 0.52, 1), (0.92, 0.80, 0.86, 1)
    link(mu.outputs[0], rp.inputs[0])
    em, tr_, ad, ou, st = N("Emission"), N("BsdfTransparent"), N("AddShader"), N("OutputMaterial"), N("Math")
    st.operation, st.inputs[1].default_value = "MULTIPLY", 0.40
    st.name = "power"
    link(mu.outputs[0], st.inputs[0]), link(rp.outputs[0], em.inputs["Color"]), link(st.outputs[0], em.inputs["Strength"])
    link(tr_.outputs[0], ad.inputs[0]), link(em.outputs[0], ad.inputs[1]), link(ad.outputs[0], ou.inputs["Surface"])
    return m


class Night:
    """Stars, the Milky Way, mountains all round and two volcanoes. put(camera place, how strong, turn)."""

    def __init__(self, m):
        self.st = CN.stars(9, 1500)
        q = self.st.material_slots[0].material
        self.sk = next(n for n in q.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
        rows = [[(700 * C(a) * C(b), 700 * S(a) * C(b), 700 * S(b)) for a in [2 * PI * i / 96 for i in range(96)]] for b in np.linspace(-0.10, 1.55, 40)]
        o = self.milk = D.loft("sa_milkb", rows, m["sa_milk"], None, cap=False)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
        self.mk = m["sa_milk"].node_tree.nodes["power"].inputs[1]
        e = self.far = H.empty("sa_farr")
        th = np.linspace(0, 2 * PI, 721)
        for k, (R, h, f, sd) in enumerate(((330, 13, 9, 2.0), (560, 34, 7, 6.0), (980, 74, 5, 11.0))):
            v = np.linspace(0, 1, 26)[:, None]
            c_, s_ = np.cos(th), np.sin(th)
            n = 0.55 + 0.9 * HU.nz(c_, s_, f, sd) + 0.45 * HU.nz(c_, s_, f * 3.1, sd + 3) + 0.16 * HU.nz(c_, s_, f * 9.0, sd + 5)
            top = np.maximum(0.05, n) * h
            if k == 2:                                          # the volcanoes
                for a0, hh, ww in ((-1.86, 168, 0.34), (-1.20, 112, 0.27), (1.30, 150, 0.32), (2.35, 118, 0.26)):
                    d_ = np.abs((th - a0 + PI) % (2 * PI) - PI) / ww
                    top = np.maximum(top, hh * (np.exp(-2.6 * np.maximum(d_, 0.050)) - 0.074) * (1 + 0.05 * HU.nz(c_, s_, 40.0, 1.0) + 0.03 * HU.nz(c_, s_, 110.0, 1.0)))
            r_ = R - 0.16 * R * (1 - v) + 0.0 * th[None]
            r_ = r_ + 0.035 * R * HU.nz(np.repeat(th[None] * 9, 26, 0).ravel(), (v * 3 + 0 * th[None]).ravel(), 1.0, sd).reshape(26, -1) * (1 - v)
            o = gridfast("sa_ridge", r_ * c_[None], r_ * s_[None], top[None] * v ** 1.25 - 1.0, m["sa_far"])
            o.parent = e
            for p in o.data.polygons:
                p.use_smooth = False
        self.off()

    def off(self):
        for o in (self.st, self.milk):
            o.hide_render = o.hide_viewport = True
        show(fam(self.far), False)

    def put(self, cam, k=1.0, turn=0.0, z=0.0, stars=1.0):
        for o in (self.st, self.milk):
            o.hide_render = o.hide_viewport = k <= 0
            o.location, o.rotation_euler = cam, (0, 0, turn)
        self.mk.default_value, self.sk.default_value = 0.30 * k, 1.6 * k * stars
        show(fam(self.far), True)
        self.far.location, self.far.rotation_euler = (cam[0], cam[1], z), (0, 0, turn)


class Flat:
    """The salt flat round the origin."""

    def __init__(self, m):
        e = self.root = H.empty("sa_flat")

        def patch(name, x0, x1, y0, y1, d, mk, hole=None, drop=0.0):
            X, Y = np.meshgrid(np.arange(x0, x1 + d / 2, d), np.arange(y0, y1 + d / 2, d))
            sh = X.shape
            if mk == "sa_salt":
                z, r, c = gz(X.ravel(), Y.ravel(), True)
            else:
                z = 0.010 * HU.nz(X.ravel(), Y.ravel(), 0.35, 1.0)
                r = c = np.zeros(z.shape)
            z = z.reshape(sh) - drop
            if hole:
                z = np.where((X > hole[0] + 2 * d) & (X < hole[1] - 2 * d) & (Y > hole[2] + 2 * d) & (Y < hole[3] - 2 * d), z - 0.6, z)
            o = gridfast(name, X, Y, z, m[mk], dict(rim=r, cell=c))
            o.parent = e
        a, b = (-6.0, 6.0, -26.0, 13.0), (-42.0, 42.0, -62.0, 40.0)
        patch("sa_near", *a, 0.040, "sa_salt")
        patch("sa_mid", *b, 0.150, "sa_salt", a, 0.004)
        patch("sa_wide", -900.0, 900.0, -900.0, 900.0, 7.0, "sa_salt2", b, 0.02)
        r = random.Random(4)
        P = []
        for _ in range(150):                                    # stones, never on the way
            x, y = r.uniform(-24, 24), r.uniform(-45, 20)
            if abs(x) < 3.2:
                continue
            P.append((x, y, gz1(x, y) - 0.02, r.uniform(0.05, 0.22) * (1 + (abs(x) > 9) * r.random() * 2.5), r.uniform(0, 6), 0.0))
        D.merged("sa_stones", D.rock_mesh(r, m["sa_stone"], 0.7), P).parent = e
        self.all = fam(e)

    def show(self, on):
        show(self.all, on)


# ---------------------------------------------------------------- the edge
def rim_y(x):
    x = np.asarray(x, float)
    return 0.55 * HU.nz(x, 0 * x, 0.33, 4.0) + 0.17 * HU.nz(x, 0 * x, 1.4, 8.0) + 0.05 * HU.nz(x, 0 * x, 5.0, 2.0) + 0.10


def cz(x, y):
    """The ground before the edge."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    return 0.055 * HU.nz(x, y, 0.28, 7.0) + 0.020 * HU.nz(x, y, 1.4, 3.0) + 0.006 * HU.nz(x, y, 6.0, 5.0) - 0.05 * np.exp(-((rim_y(x) - y) / 0.25))


def cz1(x, y):
    return float(cz(np.array([x]), np.array([y]))[0])


LEDGE = -4.30


class Canyon:
    """Ground at z = 0 for y < rim_y(x); then a wall of red layers down to the floor sixty metres below. A ledge at LEDGE. Local coordinates, the set stands at x = CX."""

    def __init__(self, m):
        e = self.root = H.empty("sa_canyon", None, (CX, 0, 0))
        r = random.Random(8)

        def top(name, x0, x1, y0, dx, ny, p):
            x = np.arange(x0, x1 + dx / 2, dx)
            v = np.linspace(0, 1, ny)[:, None]
            X = np.repeat(x[None], ny, 0)
            Y = y0 + (rim_y(x)[None] - y0) * (1 - (1 - v) ** p)
            o = gridfast(name, X, Y, cz(X.ravel(), Y.ravel()).reshape(X.shape), m["sa_dust"])
            o.parent = e
        top("cy_top", -9.0, 9.0, -13.0, 0.045, 330, 1.35)
        for a, b in ((-160.0, -9.0), (9.0, 160.0)):
            top("cy_topw", a, b, -13.0, 0.40, 60, 1.35)
        X, Y = np.meshgrid(np.linspace(-160, 160, 260), np.linspace(-300, -13.0, 90))
        gridfast("cy_back", X, Y, cz(X.ravel(), Y.ravel()).reshape(X.shape), m["sa_dust"]).parent = e

        def wall(name, x0, x1, dx, zs):
            x = np.arange(x0, x1 + dx / 2, dx)
            X = np.repeat(x[None], len(zs), 0)
            Z = np.repeat(np.asarray(zs)[:, None], len(x), 1)
            y0 = rim_y(x)[None]
            dn = -Z
            st = np.abs(((Z * 0.62 + 0.35 * HU.nz(X.ravel(), Z.ravel(), 0.25, 3.0).reshape(X.shape)) % 1.0) - 0.5) * 2          # layers stand out
            Y = y0 + 0.13 * dn + 0.0026 * dn ** 2 * 0 + (0.42 * HU.nz(X.ravel(), 0.35 * Z.ravel(), 0.55, 6.0).reshape(X.shape) + 0.15 * HU.nz(X.ravel(), Z.ravel(), 2.1, 9.0).reshape(X.shape) + 0.34 * (st - 0.5)) * np.clip(dn / 1.2, 0, 1)
            lg = np.exp(-((X - 0.1) / 1.75) ** 6)               # over the ledge the wall stands back, below it comes forward
            Y = np.where(Z > LEDGE, np.minimum(Y, y0 + 0.10 + 0.05 * dn) * lg + Y * (1 - lg), Y + (1.55 + 0.20 * HU.nz(X.ravel(), 0 * X.ravel(), 1.1, 2.0).reshape(X.shape)) * lg * np.exp(-np.maximum(0, LEDGE - Z) / 7))
            z0 = cz(x, rim_y(x))[None]
            Z = Z + z0 * np.exp(-dn / 0.4)
            o = gridfast(name, X, Y, Z, m["sa_rock"])
            o.parent = e
            return o
        fine = np.concatenate([np.linspace(0, -0.30, 9), np.linspace(-0.34, LEDGE + 0.02, 100), [LEDGE - 0.001], np.linspace(LEDGE - 0.03, -12, 130), np.linspace(-12.3, -62, 90)])
        wall("cy_wall", -9.0, 9.0, 0.055, fine)
        rough = np.concatenate([np.linspace(0, -12, 60), np.linspace(-12.6, -62, 60)])
        for q in (wall("cy_wallw", -160.0, -8.4, 0.60, rough), wall("cy_wallw", 8.4, 160.0, 0.60, rough)):
            q.location.y = -0.07
        X, Y = np.meshgrid(np.linspace(-260, 260, 160), np.linspace(2, 260, 100))   # the floor, with a dry river
        ri = np.exp(-((Y - 60 - 26 * np.sin(X * 0.022)) / 9) ** 2)
        gridfast("cy_floor", X, Y, -60 + 5 * HU.nz(X.ravel(), Y.ravel(), 0.03, 4.0).reshape(X.shape) - 3.5 * ri, m["sa_far2"]).parent = e
        x = np.linspace(-420, 420, 520)                         # the other side
        zs = np.linspace(-62, 9, 70)
        X, Z = np.repeat(x[None], 70, 0), np.repeat(zs[:, None], 520, 1)
        st = np.abs(((Z * 0.10 + 0.5 * HU.nz(X.ravel(), Z.ravel(), 0.02, 3.0).reshape(X.shape)) % 1.0) - 0.5) * 2
        yy = 150 + 26 * HU.nz(x, 0 * x, 0.012, 1.0)[None] + 11 * np.abs(HU.nz(x, 0 * x, 0.05, 5.0))[None]
        gridfast("cy_other", X, yy + (Z + 62) * 0.30 + 5 * st, Z + 7 * HU.nz(x, 0 * x, 0.010, 7.0)[None] * np.clip((Z + 62) / 71, 0, 1), m["sa_far2"]).parent = e
        X, Y = np.meshgrid(np.linspace(-420, 420, 120), np.linspace(0, 1, 30))
        yb = np.interp(X.ravel(), x, yy[0]).reshape(X.shape) + 71 * 0.30 + 5
        gridfast("cy_beyond", X, yb - 4 + 600 * Y ** 2, 9 + 7 * HU.nz(X.ravel(), 0 * X.ravel(), 0.010, 7.0).reshape(X.shape) - 1.2 + 6 * Y, m["sa_far2"]).parent = e
        P = []
        for _ in range(260):
            x, y = r.gauss(0, 5.5), -abs(r.gauss(0, 4.0)) - 0.25
            y += float(rim_y(np.array([x]))[0])
            if abs(x) < 1.0 and y > -4.5:
                continue
            P.append((x, y, cz1(x, y) - 0.012, r.uniform(0.02, 0.085) * (1 + 2 * (r.random() < 0.08)), r.uniform(0, 6), 0.0))
        D.merged("cy_stones", D.rock_mesh(r, m["sa_stone"], 0.7), P).parent = e
        P = [(r.uniform(-1.3, 1.5), float(rim_y(np.array([0.0]))[0]) + r.uniform(0.45, 1.6), LEDGE + 0.0, r.uniform(0.02, 0.06), r.uniform(0, 6), 0.0) for _ in range(40)]
        D.merged("cy_stonesl", D.rock_mesh(r, m["sa_stone"], 0.7), P).parent = e
        self.all = fam(e)

    def show(self, on):
        show(self.all, on)


# ---------------------------------------------------------------- everything people made
def homemats(m):
    """On top of murmur.mats (arms, bed) and school.mats (the pupil's keys)."""
    n, g, met = D.mat, Q.gloss, BI._metal
    air = lambda q: BI.air(q, 0.0085)    # noqa: E731
    m["sa_plas"] = air(n("sa_plas", (0.640, 0.590, 0.510), 0.95, (0.500, 0.440, 0.370), 1.7, 0.30))
    m["sa_plasb"] = air(n("sa_plasb", (0.110, 0.290, 0.330), 0.90, (0.080, 0.225, 0.262), 2.4, 0.25))
    m["sa_plasi"] = n("sa_plasi", (0.480, 0.470, 0.420), 0.95, (0.400, 0.385, 0.340), 2.2, 0.22)
    m["sa_plasib"] = n("sa_plasib", (0.115, 0.275, 0.295), 0.90, (0.088, 0.222, 0.245), 3.0, 0.20)
    m["sa_tin"] = air(met(n("sa_tin", (0.330, 0.330, 0.335), 0.52, (0.260, 0.150, 0.095), 1.5, 0.12), 0.55))
    m["sa_tin2"] = air(met(n("sa_tin2", (0.290, 0.150, 0.090), 0.70, (0.360, 0.230, 0.160), 2.6, 0.18), 0.35))
    m["sa_tarp"] = air(g(n("sa_tarp", (0.040, 0.170, 0.420), 0.45, (0.034, 0.140, 0.360), 7, 0.15), 0.42, 0.45))
    m["sa_wood"] = air(U._wood("sa_wood", (0.270, 0.185, 0.115), (0.165, 0.110, 0.070), "x", 7.0, 0.35))
    m["sa_woodz"] = air(U._wood("sa_woodz", (0.270, 0.185, 0.115), (0.165, 0.110, 0.070), "z", 7.0, 0.35))
    m["sa_table"] = U._wood("sa_table", (0.330, 0.205, 0.115), (0.215, 0.130, 0.072), "x", 6.0, 0.20)
    m["sa_door"] = air(n("sa_door", (0.070, 0.240, 0.300), 0.72, (0.180, 0.150, 0.110), 3.2, 0.25))
    m["sa_floor"] = n("sa_floor", (0.235, 0.140, 0.095), 0.95, (0.175, 0.102, 0.070), 2.8, 0.25)
    m["sa_plate_"] = g(n("sa_plate_", (0.620, 0.620, 0.590), 0.30, (0.560, 0.560, 0.530), 8), 0.26, 0.5)
    m["sa_prim"] = g(n("sa_prim", (0.040, 0.110, 0.260), 0.30), 0.26, 0.5)
    m["sa_sack"] = burlap("sa_sack", (0.420, 0.300, 0.175), (0.300, 0.205, 0.115))
    m["sa_patch"] = burlap("sa_patch", (0.330, 0.130, 0.080), (0.250, 0.095, 0.060))
    m["sa_rope"] = ropemat()
    m["sa_print"] = BI.air(met(n("sa_print", (0.330, 0.215, 0.080), 0.62, (0.200, 0.150, 0.105), 34, 0.3), 0.35), 0.0085)
    m["sa_iron"] = met(n("sa_iron", (0.110, 0.105, 0.100), 0.45, (0.070, 0.062, 0.056), 30, 0.3), 0.7)
    m["sa_torch"] = g(n("sa_torch", (0.520, 0.075, 0.045), 0.35, (0.470, 0.064, 0.040), 20, 0.03), 0.32, 0.5)
    m["sa_lens"], q = V.emit("sa_lensm", (1.0, 0.93, 0.74), 0.0)
    m["sa_lensk"] = q.inputs["Emission Strength"]
    m["sa_pane"], m["sa_shine"] = Q.pane("sa_pane", 0.05)
    # my father
    m["sa_jack"] = n("sa_jack", (0.115, 0.205, 0.215), 0.92, (0.086, 0.160, 0.170), 260, 0.22)
    m["sa_trou"] = n("sa_trou", (0.150, 0.120, 0.090), 0.95, (0.110, 0.088, 0.066), 240, 0.25)
    m["sa_felt"] = n("sa_felt", (0.175, 0.110, 0.066), 0.98, (0.125, 0.078, 0.046), 34, 0.25)
    m["sa_belt"] = n("sa_belt", (0.052, 0.030, 0.018), 0.55, (0.034, 0.020, 0.012), 40, 0.15)
    m["sa_hair"] = n("sa_hair", (0.034, 0.026, 0.022), 0.50, (0.052, 0.042, 0.036), 220, 0.05)
    m["sa_stub"] = n("sa_stub", (0.085, 0.060, 0.048), 0.8)
    m["sa_iris"] = n("sa_iris", (0.120, 0.062, 0.028), 0.2, (0.065, 0.034, 0.016), 160)
    m["sa_bone"] = g(n("sa_bone", (0.640, 0.600, 0.500), 0.30), 0.26, 0.5)
    m["sa_tooth"] = met(n("sa_tooth", (1.0, 0.66, 0.20), 0.18), 1.0)
    BS._lit(m["sa_tooth"], (1.0, 0.56, 0.12), 0.60)
    m["sa_dnail"] = n("sa_dnail", (0.440, 0.300, 0.230), 0.4)
    # me
    m["sa_me"] = RU.skin("sa_me", (0.440, 0.262, 0.172), (0.378, 0.216, 0.140), (0.450, 0.190, 0.132), (0.205, 0.112, 0.076), 0.03)
    m["sa_men"] = n("sa_men", (0.560, 0.380, 0.300), 0.35)
    m["sa_coat"] = n("sa_coat", (0.420, 0.095, 0.060), 0.92, (0.350, 0.076, 0.048), 260, 0.20)
    m["sa_coatr"] = n("sa_coatr", (0.140, 0.125, 0.110), 0.95, (0.105, 0.094, 0.084), 300, 0.25)
    m["sa_jean"] = n("sa_jean", (0.072, 0.092, 0.135), 0.95, (0.052, 0.068, 0.102), 240, 0.3)
    m["sa_shoe"] = n("sa_shoe", (0.120, 0.075, 0.046), 0.75, (0.084, 0.052, 0.032), 40, 0.2)
    m["sa_mhair"] = n("sa_mhair", (0.030, 0.021, 0.016), 0.5, (0.050, 0.036, 0.028), 220, 0.05)
    return m


def burlap(name, a, b_):
    """Coarse weave: two sets of threads. Uses the uv in metres."""
    m = D.mat(name, a, 0.97, b_, 5.0, 0.0)
    nt, b, N, link = nodes(m)
    uv, w1, w2, ad, bp = N("UVMap"), N("TexWave"), N("TexWave"), N("Math"), N("Bump")
    for q, d in ((w1, "X"), (w2, "Y")):
        q.bands_direction, q.inputs["Scale"].default_value, q.inputs["Distortion"].default_value, q.inputs["Detail Scale"].default_value = d, 38.0, 1.4, 3.0
        link(uv.outputs[0], q.inputs["Vector"])
    ad.operation = "ADD"
    link(w1.outputs["Fac"], ad.inputs[0]), link(w2.outputs["Fac"], ad.inputs[1]), link(ad.outputs[0], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.6, 0.004
    link(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.08
    return m


def ropemat(name="sa_ropem"):
    """Twisted strands: uv x round, y in turns of the lay."""
    m = D.mat(name, (0.560, 0.430, 0.270), 0.95, (0.440, 0.330, 0.200), 60, 0.0)
    nt, b, N, link = nodes(m)
    uv, sx, ad, sn, bp = N("UVMap"), N("SeparateXYZ"), N("Math"), N("Math"), N("Bump")
    link(uv.outputs[0], sx.inputs[0])
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 3.0
    link(sx.outputs["X"], ad.inputs[0]), link(sx.outputs["Y"], ad.inputs[2])
    sn.operation = "PINGPONG"
    sn.inputs[1].default_value = 0.5
    link(ad.outputs[0], sn.inputs[0]), link(sn.outputs[0], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 1.0, 0.006
    link(bp.outputs[0], b.inputs["Normal"])
    return m


class Line:
    """A rope along any points, always the same number of rings. set(points) or set()."""

    def __init__(self, m, name="sa_line", n=160, r=0.0075):
        self.n, self.k, self.r = n, 9, r
        k = self.k
        self.o = E.solid(name, np.zeros((n * (k + 1), 3)), [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(n - 1) for i in range(k)], m["sa_rope"])
        self.uv = self.o.data.uv_layers.new(name="UVMap")
        self.idx = np.empty(len(self.o.data.loops), np.int32)
        self.o.data.loops.foreach_get("vertex_index", self.idx)
        self.set()

    def set(self, P=None, smooth=True):
        self.o.hide_render = self.o.hide_viewport = P is None
        if P is None:
            return
        P = catmull([tuple(p) for p in P], self.n) if smooth else np.asarray(P, float)
        T_ = np.gradient(P, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9
        s = np.cross(T_, np.where(np.abs(T_[:, 2:3]) > 0.94, np.array((1.0, 0, 0)), np.array((0, 0, 1.0))))
        for i in range(1, len(s)):                              # no sudden twist
            v = s[i - 1] - T_[i] * (s[i - 1] @ T_[i])
            q = np.linalg.norm(v)
            s[i] = v / q if q > 1e-6 else s[i]
        s[0] /= np.linalg.norm(s[0]) + 1e-9
        u = np.cross(s, T_)
        k = self.k
        a = 2 * PI * np.arange(k + 1) / k
        X = P[:, None] + self.r * (np.cos(a)[None, :, None] * s[:, None] + np.sin(a)[None, :, None] * u[:, None])
        self.o.data.vertices.foreach_set("co", X.astype(np.float32).ravel())
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / 0.040
        self.uv.data.foreach_set("uv", np.stack([(self.idx % (k + 1)) / k, L[self.idx // (k + 1)]], 1).astype(np.float32).ravel())
        self.o.data.update()


class Coil:
    """A coiled rope, hung from the origin: the fist or the hook goes through the top."""

    def __init__(self, m, name="sa_coil", turns=7, h=0.36, w=0.105, seed=2):
        r = random.Random(seed)
        self.root = H.empty(name)
        P = []
        n = 44
        for k in range(turns):
            hh, ww, off, th = h * r.uniform(0.93, 1.04), w * r.uniform(0.85, 1.12), (k - turns / 2) * 0.0125, r.uniform(-0.05, 0.05)
            for i in range(n):
                a = 2 * PI * i / n
                u = i / n
                x = ww * S(a) * (1 - 0.30 * (0.5 + 0.5 * C(a)))
                P.append((x, off + 0.0125 * u + th * (0.5 - 0.5 * C(a)) * hh, -hh * (0.5 - 0.5 * C(a))))
        ln = Line(m, name + "_l", len(P), 0.0072)
        ln.set(np.array(P), False)
        wrap = Line(m, name + "_w", 120, 0.0072)
        Q_ = []
        for i in range(120):
            a = 2 * PI * 5 * i / 119
            Q_.append((0.034 * C(a), 0.052 * S(a), -0.075 - 0.066 * i / 119))
        wrap.set(np.array(Q_), False)
        for q in (ln, wrap):
            q.o.parent = self.root
        self.put()

    def put(self, M=None):
        show(fam(self.root), M is not None)
        self.root.matrix_world = M if M is not None else FAR


class Sack:
    """An empty sack, w wide and L long. hang(fist, ...) lets it hang from a fist; drop(k) lets it fall and fold up on the ground."""
    N, K_ = 64, 60

    def __init__(self, m, name="sa_bag", w=0.62, L=1.05, seed=1, patch_=True):
        self.w, self.L, self.seed = w, L, seed
        n, k = self.N, self.K_
        F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k - 1) for i in range(n)]
        self.o = E.solid(name, np.zeros(((n + 1) * k, 3)), F, m["sa_sack"])
        me = self.o.data
        me.materials.append(m["sa_patch"])
        idx = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", idx)
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([(idx % (n + 1)) / n * 2 * w, (idx // (n + 1)) / (k - 1) * L], 1).astype(np.float32).ravel())
        if patch_:
            fi = np.arange(len(F))
            c, r_ = fi % n, fi // n
            me.polygons.foreach_set("material_index", ((c > 41) & (c < 52) & (r_ > 26) & (r_ < 41)).astype(np.int32))
        self.o.modifiers.new("t", "SOLIDIFY").thickness = 0.005
        u, v = np.meshgrid(np.linspace(0, 2 * PI, n + 1), np.linspace(0, 1, k))
        self.u, self.v = u, v
        self.set()

    def shape(self, swing=0.0, open_=0.0, belly=0.0, t=0.0):
        """In the fist's frame: hangs along -z, broad side toward -y."""
        u, v, s = self.u, self.v, self.seed
        full = np.interp(v, (0, 0.03, 0.10, 0.30, 0.62, 0.94, 1.0), (0.10, 0.075, 0.24, 0.66, 0.95, 1.0, 0.985))
        W_ = self.w / 2 * full
        D_ = (0.028 + 0.035 * np.interp(v, (0, 0.1, 0.4, 0.8, 1.0), (0.1, 0.5, 1.0, 1.0, 0.12)) + 0.16 * belly * np.interp(v, (0, 0.25, 0.7, 1.0), (0, 0.4, 1.0, 0.35)))
        fold = np.interp(v, (0, 0.08, 0.35, 1.0), (0.2, 1.0, 0.7, 0.18))
        x = np.cos(u) * W_ * (1 + 0.02 * np.sin(5 * u + 7 * v))
        y = np.sin(u) * D_ + fold * (0.020 * np.sin(7 * u + 1.3 * s + 2.0 * v) + 0.012 * np.sin(11 * u + 2.1 * s)) + 0.030 * np.sin(2.6 * v + 1.7 * np.cos(u) + s) * v
        z = -self.L * v - 0.035 * np.abs(np.cos(u)) ** 3 * np.interp(v, (0.6, 1.0), (0, 1)) * -1 - 0.02 * np.sin(3 * u + s) * v * (1 - v)
        y = y + swing * v ** 1.4 + 0.012 * np.sin(2.3 * t + 3 * v) * v
        return np.stack([x, y, z], -1)

    def _put(self, X):
        self.o.data.vertices.foreach_set("co", X.reshape(-1, 3).astype(np.float32).ravel())
        self.o.data.update()

    def set(self, M=None, fall=0.0, ground=0.0, **k):
        """M: the fist. fall: metres it has dropped. ground: height of the floor (world); what reaches it folds up."""
        self.o.hide_render = self.o.hide_viewport = M is None
        if M is None:
            return
        X = self.shape(**k)
        Mn = np.array(M)
        P = X @ Mn[:3, :3].T + Mn[:3, 3]
        P[..., 2] -= fall
        c = P[0].mean(0)
        g = ground + 0.012
        d = np.maximum(0.0, g - P[..., 2])                      # how far below the floor it would be
        if d.max() > 0:
            v, u, s = self.v, self.u, self.seed
            q = d / self.L                                      # 0 just touching .. 1 all of it is down
            a = u + 0.8 * np.sin(2.2 * v + s)
            wave = 0.5 + 0.5 * np.sin(17.0 * q + 2.0 * np.sin(u * 2 + s) + 1.4 * s)
            out = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
            lay = np.maximum(0, d - 0.02)
            amt = 1 - np.exp(-lay / 0.18)
            ax = np.array(Mn[:3, 0])                            # it falls broadside and spreads
            P = P + out * (0.15 * amt * (0.55 + 0.45 * wave) * (0.04 + 0.96 * np.clip(v * 1.5 - 0.10, 0, 1)))[..., None] + ax[None, None] * (0.10 * amt * np.cos(u) * (1 - v))[..., None]
            top = np.clip((g + 0.004) - 0 * v, None, None)
            hump = 0.150 * np.exp(-((np.hypot(P[..., 0] - c[0], P[..., 1] - c[1])) / (0.55 * self.w)) ** 2)
            z = top + hump * amt * (0.30 + 0.70 * (1 - v)) * (0.45 + 0.55 * wave) + 0.010 * (1 + np.sin(5 * u + 9 * v)) * amt
            P[..., 2] = np.where(d > 0, z, P[..., 2])
        self._put(P)


class Torch:
    """A red flashlight. The beam leaves along -Y."""

    def __init__(self, m):
        e = self.root = H.empty("sa_torch")
        R_ = rot(PI / 2, 4, "X")
        for nm, prof, key in (("a", [(0.0, -0.085), (0.0185, -0.084), (0.0190, -0.080), (0.0190, 0.030), (0.0235, 0.048), (0.0310, 0.060), (0.0315, 0.088), (0.0290, 0.090)], "sa_torch"), ("b", [(0.0290, 0.0895), (0.0280, 0.078), (0.010, 0.056), (0.0, 0.055)], "sa_iron"),
                              ("c", [(0.0275, 0.0840), (0.015, 0.0855), (0.0, 0.0860)], "sa_lens")):
            lathe("sa_to" + nm, prof, m[key], e, (0, 0, 0), 40, False).matrix_local = R_
        bx("sa_tosw", (0, -0.012, 0.0195), (0.009, 0.020, 0.005), m["sa_iron"], e, 0.001)
        self.li = BZ.lamp("sa_tol", "SPOT", (1.0, 0.92, 0.74), 0, 0.02)
        self.li.data.spot_size, self.li.data.spot_blend = 0.60, 0.6
        self.k = m["sa_lensk"]
        self.put()

    def put(self, M=None, on=0.0):
        show(fam(self.root), M is not None)
        self.root.matrix_world = M if M is not None else FAR
        self.k.default_value = 9.0 * on
        self.li.data.energy = 90 * on
        self.li.matrix_world = (M @ tr((0, -0.095, 0)) @ rot(PI / 2, 4, "X")) if M is not None else FAR


# ---------------------------------------------------------------- my father
class DadHead_(BT.Cabeca):
    """Thick black hair, three days of beard, and one tooth of gold."""

    def _hair(self, r, m, grey):
        GO.NaHead._hair(self, r, m, grey)

    def teeth(self, m):
        o = super().teeth(m)
        zt, y0 = (-0.0745, -0.0885) if self.man else (-0.0652, -0.0850)
        rows = []
        for u in np.linspace(0, 1, 7):                          # the eye tooth on his left: the one that shows when he grins
            row = []
            for q in np.linspace(-1, 1, 11):
                x = 0.0112 + 0.0046 * q
                row.append((x, y0 + 0.020 * (abs(x) / 0.0225) ** 2.2 - 0.0015 + 0.0012 * q * q + 0.0010 * u ** 2, zt - 0.0016 + 0.0143 * u + 0.0014 * q * q * (1 - u)))
            rows.append(row)
        self.gold = D.loft(self.name + "_gold", rows, m["sa_tooth"], self.head, cap=False, closed=False)
        return o


class Dad(BT.Homem):
    """My father: a teal work jacket, a brown felt hat, three days without a razor, one gold tooth."""

    def __init__(self, m, name="dad"):
        was, BT.Cabeca = BT.Cabeca, DadHead_
        try:
            super().__init__(dict(m, leath=m["sa_belt"], menail=m["sa_dnail"], iris=m["sa_iris"], ivory=m["sa_bone"], bhair=m["sa_hair"]), name, 1.08, (0.455, 0.275, 0.182), "sa_jack", "sa_trou", "sa_hair", "deacon",
                             (((0.050, -0.055, -0.045), (0.006, -0.002, 0.0), 0.026), ((0.0, -0.105, -0.020), (0, 0.001, 0.002), 0.020), ((0.0, -0.075, -0.095), (0, -0.004, -0.002), 0.024)), "sa_felt", 41, 0)
        finally:
            BT.Cabeca = was
        h, r = self.h, np.random.default_rng(12)
        P = []
        for _ in range(9000):                                   # three days without a razor: very short, very fine
            a, e = r.normal() * 0.62, r.uniform(-1.05, -0.44)
            if abs(a) > 1.22 or (abs(a) < 0.30 and -0.80 < e < -0.60) or r.random() < 0.55 * max(0, abs(a) - 0.75):
                continue
            p = np.array(h.on((S(a) * C(e), -C(a) * C(e), S(e)), 0.0002))
            v = np.array((S(a) * 0.5, -0.5, -0.8)) + 0.25 * r.normal(size=3)
            P.append(p + v / np.linalg.norm(v) * 0.0026 * np.linspace(0, 1, 3)[:, None])
        RU.strands(name + "_stub", np.array(P), np.full(len(P), 0.00020), m["sa_stub"], h.head, 0.6)
        P = []
        for _ in range(900):                                    # a little more of it under the nose
            a = r.uniform(-0.335, 0.335)
            e = -0.505 - 0.10 * abs(a) - 0.30 * a * a + r.normal() * 0.022
            p = np.array(h.on((S(a) * C(e), -C(a) * C(e), S(e)), 0.0006))
            sd = np.sign(a) if abs(a) > 0.02 else r.choice((-1, 1))
            v = np.array((sd * (0.55 + 1.1 * abs(a)), -0.42, -0.85)) + 0.10 * r.normal(size=3)
            v /= np.linalg.norm(v)
            L_ = r.uniform(0.0036, 0.0056)
            P.append([p + v * L_ * u + np.array((0, 0.0030, -0.0010)) * u * u for u in np.linspace(0, 1, 5)])
        RU.strands(name + "_mou", np.array(P), np.full(len(P), 0.00022), m["sa_stub"], h.head, 0.55)
        for o in list(self.hat.children_recursive):             # a felt hat with a pinch in it
            bpy.data.objects.remove(o)
        prof = [(0.003, 0.100), (0.030, 0.099), (0.056, 0.104), (0.072, 0.101), (0.080, 0.088), (0.0850, 0.055), (0.0885, 0.018), (0.0905, 0.004), (0.100, -0.001), (0.120, -0.004), (0.136, -0.003), (0.143, 0.000), (0.1440, -0.003), (0.135, -0.007), (0.120, -0.008), (0.0915, -0.005), (0.0860, 0.004), (0.0820, 0.030), (0.0720, 0.070), (0.030, 0.078), (0.003, 0.079)]
        prof = MU.MI.round6(prof, 4)
        A_ = np.linspace(0, 2 * PI, 97)[:-1]
        rows = []
        for q, z in prof:
            x, y = np.cos(A_) * q, np.sin(A_) * q * 1.13
            up, br = np.clip((z - 0.045) / 0.05, 0, 1), np.clip((q - 0.095) / 0.050, 0, 1)
            x = x * (1 - 0.30 * up * np.clip(-y / 0.09, 0, 1))  # narrower in front
            zz = z - 0.018 * up * np.exp(-(x / 0.020) ** 2) * np.clip(1.2 - (y + 0.02) / 0.10, 0, 1) + br * (0.007 * np.cos(2 * A_) - 0.012 * np.clip(-np.sin(A_), 0, 1)) + 0.0030 * np.sin(5 * A_ + 1) * br + 0.0025 * np.sin(3 * A_) * br
            rows.append([(float(a), float(b), float(c)) for a, b, c in zip(x, y, zz)])
        D.loft(name + "_felt", rows, m["sa_felt"], self.hat, cap=False)
        D.loft(name + "_fband", [[(C(a) * q, S(a) * q * 1.13, z) for a in [2 * PI * i / 72 for i in range(72)]] for q, z in ((0.0900, 0.006), (0.0920, 0.008), (0.0905, 0.022), (0.0885, 0.024))], m["sa_belt"], self.hat, cap=False)


def me_(m, name="sa_kid"):
    """Me, twelve: a red jacket, jeans, boots."""
    return SL.pupil(m, name, 0.92, "sa_me", "sa_me", "sa_men", "sa_mhair", "boy", "sa_coat", "sa_jean", "sa_shoe", iris="sa_iris")


def myarm(m, name, s):
    """My own arm: a red sleeve with a grey knitted cuff."""
    return BY.Aermel(name, dict(m, boyskin=m["sa_me"], nnail=m["sa_men"], pyj=m["sa_coat"], pyja=m["sa_coat"], band_=m["sa_coatr"]), s)


# ---------------------------------------------------------------- the house from outside
def corrugated(name, x0, x1, p0, p1, m, par, wave=0.076, amp=0.010, sag=0.0, seed=1):
    """A sheet of corrugated iron from the line y,z = p0 up to p1."""
    nx = max(8, int((x1 - x0) / wave * 10))
    X, V_ = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(0, 1, 14))
    d = np.array(p1) - np.array(p0)
    L = np.hypot(*d)
    nv = np.array((-d[1], d[0])) / L
    h = amp * np.sin(2 * PI * X / wave) + sag * np.sin(PI * V_) + 0.006 * np.sin(3.1 * X + 5 * V_ + seed)
    o = gridfast(name, X, p0[0] + d[0] * V_ + nv[0] * h, p0[1] + d[1] * V_ + nv[1] * h, m)
    o.parent = par
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.002
    return o


WX0, WX1, WZ0, WZ1 = -1.62, -0.56, 0.96, 1.80                   # our window


class House:
    """Our house at x = HX, its front toward -Y: whitewashed mud, a blue foot, an iron roof with a sheet missing."""

    def __init__(self, m):
        e = self.root = H.empty("sa_house", None, (HX, 0, 0))
        r = random.Random(6)
        W_, Dp, h0, h1 = 2.75, 3.6, 2.28, 3.42
        d0 = (0.42, 1.34, 0.0, 1.95)
        wn = (WX0, WX1, WZ0, WZ1)
        f = E.wall("sa_front", -W_, W_, h0, [d0, wn], m["sa_plas"], e, 0.020, 3.0, 0.075, 0.24)
        top = lambda x: h0 + (h1 - h0) * (x / Dp)    # noqa: E731
        for s in (-1, 1):
            q = E.wall("sa_side", 0, Dp, h0, [], m["sa_plas"], e, 0.020, 5.0 + s, 0.10, 0, top)
            q.matrix_local = tr((s * W_, 0, 0)) @ rot(s * PI / 2, 4, "Z") @ (tr((0, 0, 0)) if s > 0 else Matrix.Diagonal((-1, 1, 1, 1)))
        q = E.wall("sa_backw", -W_, W_, h1, [], m["sa_plas"], e, 0.020, 9.0, 0.20)
        q.location.y = Dp
        for a, b in ((-W_, d0[0] - 0.02), (d0[1] + 0.02, W_)):  # a blue foot along the wall
            n = max(4, int((b - a) / 0.08))
            X, Z = np.meshgrid(np.linspace(a, b, n), np.linspace(0, 0.52, 9))
            bump = np.array([0.020 * (noise.noise((x * 1.1, z * 1.1, 3.0)) + 0.45 * noise.noise((x * 4.3, z * 4.3, 10.0))) for x, z in zip(X.ravel(), Z.ravel())]).reshape(X.shape)
            gridfast("sa_foot", X, bump - 0.005 + 0.004 * (Z > 0.50), Z + 0.012 * np.sin(5 * X) * (Z > 0.5), m["sa_plasb"]).parent = e
        # door, a frame, planks
        bx("sa_lint", ((d0[0] + d0[1]) / 2, 0.10, 2.02), (1.20, 0.26, 0.14), m["sa_wood"], e, 0.012)
        bx("sa_lint", ((WX0 + WX1) / 2, 0.10, WZ1 + 0.06), (1.32, 0.26, 0.12), m["sa_wood"], e, 0.012)
        bx("sa_sill", ((WX0 + WX1) / 2, 0.04, WZ0 - 0.03), (1.20, 0.34, 0.05), m["sa_wood"], e, 0.010)
        self.door = H.empty("sa_door", e, (d0[0] + 0.03, 0.17, 0))
        for i in range(6):
            bx("sa_plank", (0.072 + 0.144 * i, 0, 0.965), (0.140, 0.034, 1.90), m["sa_door"], self.door, 0.004)
        for z in (0.32, 1.02, 1.66):
            bx("sa_batt", (0.43, -0.024, z), (0.84, 0.020, 0.10), m["sa_door"], self.door, 0.004)
        bx("sa_dlatch", (0.80, -0.040, 1.02), (0.030, 0.030, 0.12), m["sa_iron"], self.door, 0.004)
        for x in (WX0 + 0.03, (WX0 + WX1) / 2, WX1 - 0.03):     # the window's bars
            bx("sa_winf", (x, 0.13, (WZ0 + WZ1) / 2), (0.050, 0.045, WZ1 - WZ0), m["sa_door"], e, 0.004)
        for z in (WZ0 + 0.025, WZ1 - 0.025):
            bx("sa_winf", ((WX0 + WX1) / 2, 0.125, z), (WX1 - WX0, 0.050, 0.050), m["sa_door"], e, 0.004)
        self.pane = bx("sa_wpane", ((WX0 + WX1) / 2, 0.135, (WZ0 + WZ1) / 2), (WX1 - WX0 - 0.06, 0.004, WZ1 - WZ0 - 0.06), m["sa_pane"], e)
        bx("sa_dark", (0, 1.9, 1.15), (5.3, 3.2, 2.2), m["sa_plasi"], e)
        # the roof: seven sheets in two rows, one is missing
        ya, za, yb, zb = -0.42, h0 - 0.10, Dp + 0.25, h1 + 0.13
        ym, zm = (ya + yb) / 2, (za + zb) / 2
        for y in (-0.30, 0.95, 2.25, 3.55):
            z = za + (zb - za) * (y - ya) / (yb - ya) - 0.055
            bx("sa_purl", (0, y, z), (2 * W_ + 0.3, 0.07, 0.07), m["sa_wood"], e, 0.006)
        for i in range(7):
            x0 = -W_ - 0.18 + i * 0.850
            for j, (p, q) in enumerate((((ya, za), (ym + 0.08, zm + 0.024)), ((ym - 0.02, zm + 0.010), (yb, zb)))):
                if i == 2 and j == 0:
                    continue
                corrugated("sa_sheet", x0, x0 + 0.885, (p[0], p[1] + 0.005 * (i % 2)), (q[0], q[1] + 0.005 * (i % 2)), m["sa_tin2"] if (i * 3 + j * 5) % 7 in (1, 4) else m["sa_tin"], e, seed=i)
        X, Vv = np.meshgrid(np.linspace(-1.50, -0.62, 40), np.linspace(0, 1, 40))    # a tarp over half the hole
        T_ = np.linspace(0.52, 1.02, 40)[:, None]
        yy, zz = ya + (ym + 0.2 - ya) * T_, za + (zm + 0.07 - za) * T_
        fl = 0.035 + 0.030 * np.sin(4 * X + 9 * Vv) + 0.018 * np.sin(11 * X - 5 * Vv) - 0.06 * np.exp(-((X + 1.06) / 0.25) ** 2) * np.exp(-((Vv - 0.35) / 0.3) ** 2)
        o = gridfast("sa_tarp", X + 0.05 * np.sin(6 * Vv), yy + 0 * X, zz + fl, m["sa_tarp"])
        o.parent = e
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        P = []
        for x, u in ((-1.48, 0.55), (-0.66, 0.56), (-1.50, 0.98), (-0.60, 0.99), (0.9, 0.30), (2.1, 0.62), (-2.4, 0.42), (1.6, 0.9)):
            P.append((x, ya + (yb - ya) * u * (0.52 if x < -0.5 and x > -1.6 else 1.0), za + (zb - za) * u * (0.52 if x < -0.5 and x > -1.6 else 1.0) + 0.05, r.uniform(0.07, 0.10), r.uniform(0, 6), 0.0))
        D.merged("sa_rstone", D.rock_mesh(r, m["sa_stone"], 0.7), P).parent = e
        # the yard
        X, Y = np.meshgrid(np.arange(-14, 14.01, 0.09), np.arange(-15, 6.01, 0.09))
        zz = self.gz(X.ravel(), Y.ravel()).reshape(X.shape)
        gridfast("sa_yard", X, Y, zz, m["sa_dust"]).parent = e
        X, Y = np.meshgrid(np.linspace(-700, 700, 220), np.linspace(-700, 700, 220))
        gridfast("sa_yardf", X, Y, np.where((np.abs(X) < 13) & (np.abs(Y + 4.5) < 9.5), -1.0, -0.03 + 0.03 * HU.nz(X.ravel(), Y.ravel(), 0.05).reshape(X.shape)), m["sa_dust"]).parent = e
        P = [(x + r.gauss(0, 0.05), -4.6 + r.gauss(0, 0.06) + 0.03 * x, 0.10 + 0.17 * j + r.gauss(0, 0.01), r.uniform(0.13, 0.19), r.uniform(0, 6), 0.0) for j in range(3) for x in np.arange(-13, -2.2 - 0.2 * j, 0.27)]
        P += [(x + r.gauss(0, 0.05), -4.6 + r.gauss(0, 0.06) + 0.03 * x, 0.10 + 0.17 * j + r.gauss(0, 0.01), r.uniform(0.13, 0.19), r.uniform(0, 6), 0.0) for j in range(3) for x in np.arange(2.4 + 0.2 * j, 13, 0.27)]
        P += [(r.uniform(-10, 10), r.uniform(-12, -0.6), 0.0, r.uniform(0.02, 0.07), r.uniform(0, 6), 0.0) for _ in range(90)]
        D.merged("sa_pirca", D.rock_mesh(r, m["sa_stone"], 0.75), P).parent = e
        lathe("sa_barrel", [(0.0, 0.0), (0.27, 0.0), (0.285, 0.02), (0.285, 0.29), (0.297, 0.30), (0.285, 0.31), (0.285, 0.58), (0.297, 0.59), (0.285, 0.60), (0.285, 0.86), (0.293, 0.875), (0.27, 0.875), (0.268, 0.80), (0.0, 0.80)], m["sa_tin2"], e, (2.10, -0.42, 0), 48, False)
        for x in (-1.75, -0.45):
            bx("sa_bleg", (x, -0.40, 0.20), (0.06, 0.26, 0.40), m["sa_woodz"], e, 0.006)
        bx("sa_bench", (-1.10, -0.40, 0.42), (1.60, 0.30, 0.045), m["sa_wood"], e, 0.008)
        self.all = fam(e)

    @staticmethod
    def gz(x, y):
        return 0.030 * HU.nz(x, y, 0.35, 2.0) + 0.010 * HU.nz(x, y, 2.4, 6.0) * np.clip(-(y + 0.1) / 0.5, 0, 1)

    def show(self, on):
        show(self.all, on)


# ---------------------------------------------------------------- the one room
class Room:
    """x -1.9..1.9, y -1.9..1.9, 2.25 high; the window in the wall at +Y; three hooks on the wall at -X; the hole in the roof over the table. Stands at x = IX."""
    HOLE = (-0.42, 0.40, -0.15, 0.95)

    def __init__(self, m):
        e = self.root = H.empty("sa_room", None, (IX, 0, 0))
        wx = (-0.85, 0.25, 0.92, 1.78)
        self.win = wx
        h = 2.30
        for name, M, L, holes, sd in (("n", tr((0, 1.9, 0)), 1.95, [wx], 1.0), ("w", tr((-1.9, 0, 0)) @ rot(PI / 2, 4, "Z"), 1.95, [], 2.0), ("e", tr((1.9, 0, 0)) @ rot(-PI / 2, 4, "Z"), 1.95, [], 3.0), ("s", tr((0, -1.9, 0)) @ rot(PI, 4, "Z"), 1.95, [], 4.0)):
            o = E.wall("sr_w" + name, -L, L, h, holes, m["sa_plasi"], e, 0.018, sd, 0.08, 0.26 if holes else 0.0)
            o.matrix_local = M
            n = 60
            for a, b, zt in ([(-L, L, 0.86)] if True else []):
                X, Z = np.meshgrid(np.linspace(a, b, n), np.linspace(0, zt, 14))
                bump = np.array([0.018 * (noise.noise((x * 1.1, z * 1.1, sd)) + 0.45 * noise.noise((x * 4.3, z * 4.3, sd + 7))) for x, z in zip(X.ravel(), Z.ravel())]).reshape(X.shape)
                q = gridfast("sr_b" + name, X, bump - 0.006, Z + 0.006 * np.sin(4 * X) * (Z > zt - 0.01), m["sa_plasib"])
                q.parent, q.matrix_local = e, M
        bx("sr_floor", (0, 0, -0.03), (4.2, 4.2, 0.06), m["sa_floor"], e)
        a, b, c, d = self.HOLE
        for y in (-1.35, -0.25, 1.05):                          # beams and the iron over them
            bx("sr_beam", (0, y, h - 0.02), (4.0, 0.09, 0.10), m["sa_wood"], e, 0.008)
        for i in range(5):
            x0 = -2.05 + 0.82 * i
            for y0, y1 in (((-2.05, 2.1),) if i != 2 else ((-2.05, c), (d, 2.1))):
                corrugated("sr_tin", x0, x0 + 0.84, (y0, h + 0.045 + 0.004 * (i % 2)), (y1, h + 0.045 + 0.004 * (i % 2)), m["sa_tin2"] if i in (1, 4) else m["sa_tin"], e, seed=i)
        X, Vv = np.meshgrid(np.linspace(a - 0.1, b + 0.12, 30), np.linspace(0, 1, 26))
        o = gridfast("sr_tarp", X, 0.58 + 0.50 * Vv, h + 0.075 - 0.07 * np.sin(PI * (X - a) / (b - a + 0.05)) * np.clip(1.2 - Vv, 0, 1) + 0.010 * np.sin(12 * X + 7 * Vv), m["sa_tarp"])
        o.parent = e
        x0, x1, z0, z1 = wx
        for x in (x0 + 0.03, (x0 + x1) / 2, x1 - 0.03):
            bx("sr_winf", (x, 2.05, (z0 + z1) / 2), (0.048, 0.045, z1 - z0), m["sa_door"], e, 0.004)
        for z in (z0 + 0.025, z1 - 0.025):
            bx("sr_winf", ((x0 + x1) / 2, 2.045, z), (x1 - x0, 0.050, 0.050), m["sa_door"], e, 0.004)
        self.pane = bx("sr_pane", ((x0 + x1) / 2, 2.055, (z0 + z1) / 2), (x1 - x0 - 0.06, 0.004, z1 - z0 - 0.06), m["sa_pane"], e)
        bx("sr_sill", ((x0 + x1) / 2, 1.99, z0 - 0.02), (x1 - x0 + 0.06, 0.26, 0.045), m["sa_wood"], e, 0.008)
        X, Y = np.meshgrid(np.linspace(-9, 9, 260), np.linspace(2.15, 26, 260))
        gridfast("sr_out", X, Y, House.gz(X.ravel(), Y.ravel()).reshape(X.shape) - 0.02, m["sa_dust"]).parent = e
        # hooks
        bx("sr_board", (-1.875, 0.15, 1.52), (0.030, 1.36, 0.11), m["sa_wood"], e, 0.006)
        for y in self.HOOK:
            D.tube("sr_hook", [V3((-1.865, y, 1.535)), V3((-1.800, y, 1.530)), V3((-1.785, y, 1.500)), V3((-1.790, y, 1.480)), V3((-1.805, y, 1.485))][:3] + [V3((-1.775, y, 1.545))], 0.0055, m["sa_iron"], e)
        self.shell = [o for o in fam(e)]
        # the table and three dinners
        t = self.tab = H.empty("sr_table", e, (0.0, 0.42, 0))
        for i in range(4):
            bx("sr_top", (0, -0.255 + 0.170 * i, 0.735), (1.36, 0.166, 0.034), m["sa_table"], t, 0.005)
        for x in (-0.60, 0.60):
            for y in (-0.27, 0.27):
                bx("sr_leg", (x, y, 0.36), (0.055, 0.055, 0.72), m["sa_table"], t, 0.006)
        bx("sr_apr", (0, -0.285, 0.675), (1.18, 0.022, 0.085), m["sa_table"], t, 0.004)
        for i, x in enumerate((-0.42, 0.0, 0.42)):
            for z, tn in ((0.7525, 0.0), (0.8010, PI)):        # a plate, and one upside down on it to keep it warm
                q = lathe("sr_plate", [(0.0, 0.004), (0.070, 0.005), (0.082, 0.012), (0.112, 0.020), (0.116, 0.022), (0.112, 0.024), (0.080, 0.016), (0.068, 0.010), (0.0, 0.009)], m["sa_plate_"], t, (0, 0, 0), 56, False)
                q.matrix_local = tr((x, -0.02, z + (0.0 if tn == 0 else 0.0))) @ rot(tn, 4, "X") @ rot(0.4 * i, 4, "Z")
                q = lathe("sr_prim", [(0.1155, 0.0215), (0.1175, 0.0225), (0.1155, 0.0245)], m["sa_prim"], t, (0, 0, 0), 56, False)
                q.matrix_local = tr((x, -0.02, z)) @ rot(tn, 4, "X")
            bx("sr_fork", (x + 0.150, -0.03, 0.7555), (0.010, 0.150, 0.0025), m["sa_iron"], t, 0.001)
            bx("sr_forkh", (x + 0.150, 0.052, 0.7555), (0.022, 0.045, 0.0025), m["sa_iron"], t, 0.001)
        c = self.chair = H.empty("sr_chair", e, (0.05, 1.05, 0))
        BS.chair(dict(m, chair_=m["sa_table"], seat_=m["sa_sack"]), c, (0, 0, 0), 0.0, 1.0)
        self.table = [o for q in (t, c) for o in fam(q)]

    HOOK = (-0.33, 0.15, 0.63)                                  # rope, sack, flashlight

    def show(self, on, table=True):
        show(self.shell, on), show(self.table, on and table)


# ---------------------------------------------------------------- marks on the salt
def threetoes(name, items, m, lift=0.004):
    """Prints of the bird. items: (x, y, z, size, turn). One object."""
    vs, fs = [], []
    for x, y, z, s, a in items:
        for ta, L_, w in ((0.0, 0.165, 0.020), (0.50, 0.140, 0.018), (-0.50, 0.140, 0.018), (PI, 0.075, 0.016)):
            d, sd = V3((S(a + ta), -C(a + ta), 0)), V3((C(a + ta), S(a + ta), 0))
            b = len(vs)
            for u in np.linspace(0, 1, 7):
                ww = w * float(np.interp(u, (0, 0.2, 0.8, 1), (0.8, 1, 0.75, 0.12)))
                for q in (-1, 0, 1):
                    p = V3((x, y, z + lift + (0.004 if q == 0 else 0.0))) + d * (L_ * u * s) + sd * (q * ww * s)
                    vs.append(tuple(p))
            fs += [(b + 3 * j + i, b + 3 * j + i + 1, b + 3 * j + i + 4, b + 3 * j + i + 3) for j in range(6) for i in range(2)]
    return E.solid(name, np.array(vs), fs, m)


class Glint:
    """A small star of light on something polished. set(at, cam, size, turn); .set() puts it out."""

    def __init__(self, m):
        mt, p = V.emit("sa_glint", (1.0, 0.86, 0.50), 6.0)
        vs, fs = [(0, 0, 0)], []
        for i in range(8):
            a = i * PI / 4
            r = 1.0 if i % 4 == 0 else (0.62 if i % 4 == 2 else 0.085)
            vs.append((r * C(a), r * S(a), 0))
        for i in range(8):
            fs.append((0, 1 + i, 1 + (i + 1) % 8))
        self.o = E.solid("sa_glint", vs, fs, mt, None, False)
        for k in ("visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission"):
            setattr(self.o, k, False)
        self.set()

    def set(self, at=None, cam=None, size=0.02, turn=0.0):
        on = at is not None and size > 0.0004
        self.o.hide_render = self.o.hide_viewport = not on
        if on:
            d = (V3(cam) - V3(at)).normalized()
            self.o.matrix_world = tr(tuple(V3(at) + d * 0.012)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(turn, 4, "Z") @ Matrix.Scale(size, 4)


class Pebbles:
    """A handful of small stones. set(places): the ones left over are gone."""

    def __init__(self, m, n=16, seed=3):
        r = random.Random(seed)
        me = [D.rock_mesh(r, m["sa_stone"], 0.7) for _ in range(3)]
        self.o = []
        for i in range(n):
            o = bpy.data.objects.new("sa_peb", me[i % 3])
            bpy.context.scene.collection.objects.link(o)
            o.scale = (r.uniform(0.010, 0.026),) * 3
            self.o.append(o)
        self.set()

    def set(self, P=()):
        for i, o in enumerate(self.o):
            on = i < len(P) and P[i] is not None
            o.hide_render = o.hide_viewport = not on
            if on:
                o.location, o.rotation_euler = P[i][0], P[i][1]


class Prints:
    """The bird's track. set([(x, y, z, size, turn), ...]): as many as there are, up to n."""

    def __init__(self, m, n=60, key="sa_print"):
        self.n = n
        self.o = threetoes("sa_track", [(0, 0, 0, 1.0, 0.0)] * n, m[key])
        self.v0 = np.empty(len(self.o.data.vertices) * 3, np.float32)
        self.o.data.vertices.foreach_get("co", self.v0)
        self.v0 = self.v0.reshape(n, -1, 3)
        self.set()

    def set(self, items=()):
        self.o.hide_render = self.o.hide_viewport = not items
        if not items:
            return
        v = np.zeros_like(self.v0)
        v[..., 2] = -400
        for i, (x, y, z, s, a) in enumerate(items[-self.n:]):
            q = self.v0[i]
            c_, s_ = C(a), S(a)
            v[i] = np.stack([x + s * (q[:, 0] * c_ - q[:, 1] * s_), y + s * (q[:, 0] * s_ + q[:, 1] * c_), z + q[:, 2]], 1)
        self.o.data.vertices.foreach_set("co", v.ravel()), self.o.data.update()

    def walk(self, y0, s, stride, full, gz_, x0=0.0, back=9.0, way=-1, off=(0.0, 0.0)):
        """Prints it has left after s metres from y0 (way -1: toward -Y). They begin `back` metres before."""
        P = []
        for i, q in enumerate((-1, 1)):
            n0, n1 = int(-back / (2 * stride)) - 1, int(s / (2 * stride)) + 1
            for n in range(n0, n1 + 1):
                at = 2 * stride * (n + 0.30 - 0.5 * i)          # the middle of that foot's stand
                if at > s - 0.62 * stride or at < -back:
                    continue
                x, y = x0 - way * -1 * q * (0.085 + 0.055 * full), y0 + way * (at + 0.0) + way * -0.02
                P.append((at, (off[0] + x, off[1] + y, gz_(x, y), 1.0, 0.0 if way < 0 else PI)))
        self.set([p for _, p in sorted(P)])

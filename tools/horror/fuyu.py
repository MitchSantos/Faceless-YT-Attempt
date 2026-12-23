"""A winter that does not end: a hut without a fire, a woman in white, the wife who sits far from the hearth, ten children under their quilts, an oiled paper umbrella.
The home is the room of iwate.py (round the origin, its door in the far wall at +Y, now with the snow right behind it); the road is iwate.py's yard at y = HY.
The hut stands round x = HU: we lie along x = HU + ME, the old man along x = HU + OLD, both with the head toward +Y; the door is in the wall at +X."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import aegean as A
import bengal as B
import birch as BI
import detail as D
import eire as E
import hag as H
import iwate as J
import rider as R
import station as Q
import timber as W
import umi as U
import village as V

C, S, PI = math.cos, math.sin, math.pi
FAR = J.FAR
tr, rot = Matrix.Translation, Matrix.Rotation
fam = W.fam
HU, ME, OLD, DY = -40.0, -0.42, 0.42, -0.42                     # the hut; where we lie; where he lies; the middle of its door
HX0, HX1, HY0, HY1, HH = -1.30, 1.55, -2.30, 0.95, 1.95
KH = 0.56                                                       # how much lower she is when she kneels
HRX = np.array((0.080, 0.098, 0.122)) * 1.045


def mats():
    m = J.mats()
    wd = lambda n, c, ax, s=1.0, b=0.7: U._wood(n, c, tuple(q * 0.42 for q in c), ax, s, b)    # noqa: E731
    m.update(
        silk=D.mat("f_silk", (0.700, 0.745, 0.810), 0.75, (0.600, 0.650, 0.725), 40, 0.15), yskin=D.mat("f_skin", (0.60, 0.46, 0.38), 0.50, (0.55, 0.40, 0.325), 34, 0.05),
        flakes=J.cloth("f_flakes", (0.052, 0.046, 0.120), (0.034, 0.030, 0.084), "dots", (0.62, 0.66, 0.74), 9, 1.25), obi=D.mat("f_obi", (0.460, 0.035, 0.030), 0.85, (0.330, 0.022, 0.020), 60, 0.4),
        plank=wd("f_plank", (0.120, 0.100, 0.084), "z"), plankx=wd("f_plankx", (0.120, 0.100, 0.084), "x"), planky=wd("f_planky", (0.120, 0.100, 0.084), "y"),
        rime=D.mat("f_rime", (0.76, 0.81, 0.88), 0.85, (0.60, 0.67, 0.77), 26, 0.9), mino=D.mat("f_mino", (0.300, 0.225, 0.110), 0.95, (0.165, 0.118, 0.056), 30, 0.9), kasa=D.mat("f_kasa", (0.360, 0.270, 0.130), 0.9, (0.230, 0.165, 0.078), 40, 0.7),
        bamboo=D.mat("f_bamboo", (0.420, 0.330, 0.150), 0.5, (0.340, 0.260, 0.110), 8, 0.1), cup=D.mat("f_cup", (0.115, 0.150, 0.165), 0.35, (0.080, 0.108, 0.120), 9, 0.2), thr=D.mat("f_thr", (0.55, 0.03, 0.025), 0.7),
        steel=BI._metal(D.mat("f_steel", (0.70, 0.71, 0.72), 0.2, (0.6, 0.61, 0.62), 30), 1.0))
    m["paper"], m["paperk"] = V.emit("f_paper", (1.0, 0.62, 0.30), 1.6)
    m["umb"], m["umbk"] = V.emit("f_umb", (0.66, 0.035, 0.022), 0.10)
    m["umb"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.42
    m["whiteout"], m["whiteoutk"] = V.emit("f_white", (0.62, 0.74, 0.92), 1.0)
    return m


# ---------------------------------------------------------------- she
YT = [(0.065, 0.196, 0.160, 0.0), (0.40, 0.186, 0.150, 0.0), (0.72, 0.182, 0.146, 0.0), (0.88, 0.168, 0.130, 0.0), (1.00, 0.146, 0.112, -0.001), (1.12, 0.160, 0.116, -0.003), (1.21, 0.160, 0.102, 0.0), (1.275, 0.116, 0.082, 0.002), (1.312, 0.062, 0.058, 0.006)]
YW = [(-0.02, 0.330, 0.330, 0.050), (0.06, 0.290, 0.280, 0.036), (0.22, 0.226, 0.200, 0.014)] + YT[1:]           # the white one has no feet that anybody has seen


def hang(name, parent, hc, m, pitch, n=5200, seed=4, L=0.52, open_=0.090):
    """Loose hair of a head that looks down by `pitch`: parted in the middle, it falls straight down on both sides of the face."""
    r = np.random.default_rng(seed)
    v = r.normal(size=(n * 5, 3))
    v /= np.linalg.norm(v, axis=1)[:, None]
    ok = (v[:, 2] > -0.30) & ~((v[:, 1] < -0.52) & (v[:, 2] < 0.62)) & ~((v[:, 1] < 0.02) & (v[:, 2] < 0.10))
    v = v[ok][:n]
    n = len(v)
    s = np.where(v[:, 0] + 0.02 * r.normal(size=n) > 0, 1.0, -1.0)
    g = np.array((0.0, -math.sin(pitch), -math.cos(pitch)))
    st = 30
    ln = L * r.uniform(0.72, 1.06, n)
    p = v * HRX * 1.02
    d = np.stack([s * 0.50, 0.06 + 0 * s, 0.0 * s], 1) + v * 0.15
    P = [p.copy()]
    lk = np.floor(r.random(n) * 46)                             # locks
    for j in range(1, st):
        k = 0.34 if j < 7 else 0.52
        d = d / np.linalg.norm(d, axis=1)[:, None] * (1 - k) + g * k
        p = p + d / np.linalg.norm(d, axis=1)[:, None] * (ln / (st - 1))[:, None]
        e = np.linalg.norm(p / HRX, axis=1)
        lim = 1.035 + 0.05 * ((lk * 0.37) % 1)
        q = e < lim
        p[q] = p[q] / e[q][:, None] * lim[q][:, None]
        near = (np.abs(p[:, 0]) < open_) & (p[:, 1] < -0.03) & (p[:, 2] < 0.085)    # never across the face
        p[near, 0] = s[near] * (open_ + 0.016 * ((lk[near] * 0.61) % 1))
        x = p.copy()
        u = j / (st - 1)
        x[:, 0] += 0.0055 * np.sin(u * 7 + lk * 1.9) * u + 0.0025 * np.sin(u * 19 + lk) * u
        x[:, 1] += 0.0050 * np.sin(u * 6 + lk * 2.7) * u
        P.append(x)
    P = np.stack(P, 1) + np.array(hc)
    o = E.ribbons(name, P, 0.00125 * (1 - 0.55 * np.linspace(0, 1, st) ** 2), m, parent)
    vs, fs = [], []                                             # what lies under it
    for j in range(25):
        for i in range(48):
            a, b = 2 * PI * i / 48, PI * 0.62 * j / 24
            q = Vector((C(a) * S(b), S(a) * S(b), C(b)))
            front = q.y < 0.10 and q.z < 0.42
            k = 0.90 if front else 1.012
            vs.append(tuple(Vector((q.x * HRX[0], q.y * HRX[1], q.z * HRX[2])) * k + Vector(hc)))
    for j in range(24):
        for i in range(48):
            b, a = PI * 0.64 * (j + 1) / 24, 2 * PI * (i + 0.5) / 48
            if S(a) * S(b) < 0.16 and C(b) < 0.30:                 # the face is not hair
                continue
            fs.append((j * 48 + i, j * 48 + (i + 1) % 48, (j + 1) * 48 + (i + 1) % 48, (j + 1) * 48 + i))
    c = E.solid(name + "_cap", vs, fs, m, parent, True)
    return [o, c]


def swept(name, parent, hc, m, n=5200, seed=9, L=0.62):
    """The same hair thrown back: from the forehead over the ears to the nape, then down along the back. The face is free from the side."""
    r = np.random.default_rng(seed)
    v = r.normal(size=(n * 5, 3))
    v /= np.linalg.norm(v, axis=1)[:, None]
    ok = (v[:, 2] > -0.34) & ~((v[:, 1] < -0.52) & (v[:, 2] < 0.62)) & ~((v[:, 1] < 0.02) & (v[:, 2] < 0.10))
    v = v[ok][:n]
    n = len(v)
    lk = np.floor(r.random(n) * 40)
    nape = np.stack([0.62 * v[:, 0] + 0.10 * r.normal(size=n), np.full(n, 0.80), np.full(n, -0.62)], 1)
    P, a = [], 13
    for j in range(a):                                          # over the skull
        u = j / (a - 1)
        q = v * (1 - u) + nape * u + np.array((0, 0.0, 0.16)) * S(PI * u)
        q = q / np.linalg.norm(q, axis=1)[:, None] * (1.03 + 0.05 * ((lk * 0.37) % 1) * u)[:, None]
        P.append(q * HRX)
    p, d = P[-1].copy(), P[-1] - P[-2]
    d /= np.linalg.norm(d, axis=1)[:, None]
    b = 20
    ln = L * r.uniform(0.70, 1.05, n)
    for j in range(b):
        u = (j + 1) / b
        d = d * 0.62 + np.array((0, 0.10, -1.0)) * 0.38
        d = d / np.linalg.norm(d, axis=1)[:, None]
        p = p + d * (ln / b)[:, None]
        w = np.clip((-0.13 - p[:, 2]) / 0.10, 0, 1)             # on the back, not in it
        p[:, 1] = np.maximum(p[:, 1], (0.118 + 0.022 * ((lk * 0.61) % 1)) * w - (1 - w))
        x = p.copy()
        x[:, 0] += (0.0060 * np.sin(u * 7 + lk * 1.9) + 0.0030 * np.sin(u * 17 + lk)) * u
        P.append(x)
    P = np.stack(P, 1) + np.array(hc)
    st = P.shape[1]
    o = E.ribbons(name, P, 0.00125 * (1 - 0.5 * np.linspace(0, 1, st) ** 2), m, parent)
    vs, fs = [], []
    for j in range(25):
        for i in range(48):
            aa, bb = 2 * PI * i / 48, PI * 0.66 * j / 24
            q = Vector((C(aa) * S(bb), S(aa) * S(bb), C(bb)))
            k = 0.90 if q.y < 0.10 and q.z < 0.42 else 1.012
            vs.append(tuple(Vector((q.x * HRX[0], q.y * HRX[1], q.z * HRX[2])) * k + Vector(hc)))
    for j in range(24):
        for i in range(48):
            b, a = PI * 0.64 * (j + 1) / 24, 2 * PI * (i + 0.5) / 48
            if S(a) * S(b) < 0.16 and C(b) < 0.30:                 # the face is not hair
                continue
            fs.append((j * 48 + i, j * 48 + (i + 1) % 48, (j + 1) * 48 + (i + 1) % 48, (j + 1) * 48 + i))
    return [o, E.solid(name + "_cap", vs, fs, m, parent, True)]


class Yuki(R.Girl):
    """One face, two lives: dress("white") or dress("wife"). kneel(...) and stand(...) place her; look() moves the eyes."""

    def __init__(self, m):
        super().__init__(dict(m, skin=m["yskin"], linen=m["silk"], knit=m["silk"], dress=m["silk"], hair=m["jblack"]), "yu", False, False, dict(bun=5200), 7, 0.0012)
        gone = [self.dress, self.collar, *self.cardi, *self.short, *self.long] + [o for lg in self.legs for o in fam(lg) if o.name.startswith("h_shoe")]
        for o in {q.name: q for q in gone}.values():
            bpy.data.objects.remove(o)
        self.cardi, self.short, self.long = [], [], []
        self.m, self.on = m, {}
        have = set(bpy.data.objects)

        def new():
            nonlocal have
            q = [o for o in bpy.data.objects if o not in have and o.type != "EMPTY"]
            have = set(bpy.data.objects)
            return q
        _, self.kw = J.kimono("yw", m["silk"], m["silk"], self.root, YW, folds=0.034, seed=3, skin=m["yskin"], neck=0.76)
        J.sash("yw", m["silk"], self.root, YW, 0.985, 0.105, False)
        J.sleeves("yw", self, m["silk"], 0.062, 0.070, 0.55, 3, 0.86)
        self.on["white"] = new()
        _, self.kc = J.kimono("yc", m["flakes"], m["cream"], self.root, YT, folds=0.020, seed=5, skin=m["yskin"], neck=0.76)
        J.sash("yc", m["obi"], self.root, YT, 1.000, 0.150, True, 0.014)
        J.sleeves("yc", self, m["flakes"], 0.060, 0.062, 0.40, 5, 0.86)
        E.tubes("yc_cord", [[(C(a) * 0.170, -0.001 + S(a) * 0.137, 1.000 + 0.002 * S(4 * a)) for a in np.linspace(0, 2 * PI, 61)]], 0.0050, m["cream"], self.root)
        self.on["wife"] = new()
        for s, lg in zip((-1, 1), self.legs):                    # white socks, straw sandals
            rw = []
            for y, w, h in ((0.070, 0.016, 0.040), (0.050, 0.032, 0.078), (0.0, 0.036, 0.078), (-0.060, 0.041, 0.052), (-0.115, 0.039, 0.040), (-0.150, 0.028, 0.030), (-0.162, 0.010, 0.014)):
                rw.append([(s * 0.080 + C(a) * w, y, 0.016 + max(0, S(a) * 0.5 + 0.5) ** 0.5 * h - 0.70) for a in [2 * PI * i / 26 for i in range(26)]])
            D.loft("yc_tabi", rw, m["tabi"], lg)
            D.loft("yc_tabi", [[(s * 0.077 + C(a) * 0.042, 0.014 + S(a) * 0.044, z - 0.70) for a in [2 * PI * i / 24 for i in range(24)]] for z in (0.055, 0.10, 0.17)], m["tabi"], lg)
            D.loft("yc_zori", [[(s * 0.080 + C(a) * 0.050 * q, -0.045 + S(a) * 0.130 * q, z - 0.70) for a in [2 * PI * i / 30 for i in range(30)]] for z, q in ((0.0, 0.94), (0.004, 1.0), (0.014, 1.0), (0.018, 0.94))], m["mino"], lg)
            E.tubes("yc_strap", [[(s * 0.080, -0.100, 0.060 - 0.70), (s * 0.080 + q * 0.030, -0.060, 0.078 - 0.70), (s * 0.080 + q * 0.046, -0.010, 0.030 - 0.70)] for q in (-1, 1)], 0.0048, m["obi"], lg)
        self.lap = {}
        for k, mt in (("white", m["silk"]), ("wife", m["flakes"])):
            wide = 1.16 if k == "white" else 1.0
            rs = []
            for u in np.linspace(0, 1, 24):
                b = u * PI / 2
                rs.append([(math.copysign(abs(C(a)) ** 0.62, C(a)) * 0.232 * wide * C(b) ** 0.45, -0.165 + math.copysign(abs(S(a)) ** 0.75, S(a)) * 0.315 * wide * C(b) ** 0.45,
                            0.002 + 0.232 * S(b) * (1 - 0.10 * max(0, -S(a))) + 0.007 * noise.noise((C(a) * 3 + 2, S(a) * 3, u * 4))) for a in [2 * PI * i / 72 for i in range(72)]])
            self.lap[k] = D.loft("y_lap", rs, mt, None)
        have = set(bpy.data.objects)
        self.hair["hang"] = hang("y_hang", self.head, self.hc, m["jblack"], math.radians(72), 8200, open_=0.084)
        self.hair["long"] = hang("y_fall", self.head, self.hc, m["jblack"], 0.04, 7600, 6, 0.66, 0.078)
        self.hair["swept"] = swept("y_swept", self.head, self.hc, m["jblack"], 7200)
        pin = D.tube("y_pin", [Vector(self.hc) + Vector(q) for q in ((-0.070, 0.100, -0.030), (0.0, 0.118, -0.050), (0.074, 0.104, -0.082))], 0.0030, m["obi"], self.head)
        self.hair["bun"] = [*self.hair["bun"], pin]
        for e in self.head.children_recursive:                  # larger eyes, a little narrower
            if e.type == "EMPTY" and e.name.startswith(("w_eye", "h_eye")):
                e.scale = (1.10, 1.02, 1.04)
        self.jaw, self.msm, self.mop = Q.speech(self.head, self.hc)
        self.who = "wife"
        self.dressed("wife"), self.gone()

    def look(self, yaw=0.0, pitch=0.0, lids=1.0, mouth=0.0, jaw=0.0):
        super().look(yaw, pitch, lids, mouth)
        self.jaw.value = self.mop.value = jaw
        self.msm.value = mouth

    def dressed(self, who, hair=None):
        self.who = who
        for k, q in self.on.items():
            for o in q:
                o.hide_render = o.hide_viewport = k != who
        hair = hair or ("long" if who == "white" else "bun")
        for k, q in self.hair.items():
            for o in q:
                o.hide_render = o.hide_viewport = k != hair
        for lg in self.legs:
            for o in fam(lg):
                o.hide_render = who == "white"
        R.tint(self.m["yskin"], (0.70, 0.755, 0.83) if who == "white" else (0.63, 0.485, 0.40), 0.88)

    def gone(self):
        self.hide()
        for o in self.lap.values():
            o.matrix_world = FAR

    def kneel(self, at, face, lean=0.0, nod=0.0, turn=0.0, tilt=0.0, hands=None, hint=(0.60, 0.40, -0.40), up=0.0, side=0.0):
        """at: where her hips are, on the floor. face: 0 looks to -Y, PI/2 to +X. up: 0 sits on her heels .. 1 stands."""
        G = tr(at) @ rot(face, 4, "Z")
        hp = 0.60
        K = G @ tr((0, 0, -KH * (1 - up))) @ tr((0, 0, hp)) @ rot(lean, 4, "X") @ rot(side, 4, "Y") @ tr((0, 0, -hp))
        for k, o in self.lap.items():
            o.matrix_world = G if k == self.who and up < 0.5 else FAR
        if hands is None:                                       # they lie in her lap
            R3 = G.to_3x3()
            hands = [B.grip(G @ Vector((s * 0.088, -0.235, 0.262)), R3 @ Vector((-s * 0.62, -0.72, -0.10)), R3 @ Vector((0, 0.08, -1))) for s in (-1, 1)]
        self.pose(K, nod, turn, tilt, hands, hint)
        for h in self.hands:
            h.set((0.30, 0.34, 0.38, 0.42), 0.25)
        self.M, self.G = K, G

    def stand(self, at, face, lean=0.0, nod=0.0, turn=0.0, tilt=0.0, hands=(None, None), hint=(0.55, 0.45, -0.60), step=None, sway=(0.0, 0.0)):
        for o in self.lap.values():
            o.matrix_world = FAR
        K = tr(at) @ rot(face, 4, "Z") @ tr((0, 0, 0.6)) @ rot(lean, 4, "X") @ tr((0, 0, -0.6))
        self.pose(K, nod, turn, tilt, hands, hint, step if self.who == "wife" else None)
        q = self.kw if self.who == "white" else self.kc
        q["sx"].value, q["sy"].value = sway
        q["st"].value = 1.1 * abs(S(step / 0.31 * PI / 2)) if step is not None and self.who == "wife" else 0
        for h in self.hands:
            h.set((0.26, 0.30, 0.34, 0.38), 0.22)
        self.M = K

    def mouth(self, d=0.0):
        """Just in front of her lips, in the world."""
        bpy.context.view_layer.update()
        return self.head.matrix_world @ (Vector(self.hc) + Vector((0, -0.108 - d, -0.050)))

    def eyes(self):
        bpy.context.view_layer.update()
        return self.head.matrix_world @ (Vector(self.hc) + Vector((0, -0.095, 0.012)))


# ---------------------------------------------------------------- the hut
class Hut:
    """Planks with gaps, a floor of boards, one door. set(open): 0 shut, 1 open. snow(k): how much has drifted in."""

    def __init__(self, m, sc, rng):
        self.m = m
        r = self.root = H.empty("u_root", None, (HU, 0, 0))

        def b(n, c, s, mt, bv=0.004, rz=(0, 0, 0)):
            o = V.box(n, c, s, mt, bv)
            o.parent = r
            if any(rz):
                o.rotation_euler = rz
            return o
        for k in range(15):                                     # floor boards, along x
            y = HY0 + 0.11 + 0.218 * k
            b("u_floor", ((HX0 + HX1) / 2, y, -0.021 + rng.uniform(-0.003, 0.003)), (HX1 - HX0 + 0.1, 0.212, 0.04), m["plankx"], 0.006)
        b("u_under", ((HX0 + HX1) / 2, (HY0 + HY1) / 2, -0.10), (3.4, 3.8, 0.06), m["dark"], 0.0)

        def wall(axis, at, a0, a1, z0=0.0, z1=HH):
            x, k = a0, 0
            while x < a1 - 0.02:
                w = min(rng.uniform(0.13, 0.20), a1 - x)
                c = (x + w / 2, (z0 + z1) / 2)
                gap = 0.004 if rng.random() < 0.72 else 0.013
                s = (w - gap, 0.026, z1 - z0) if axis == "y" else (0.026, w - gap, z1 - z0)
                p = (c[0], at + rng.uniform(-0.004, 0.004), c[1]) if axis == "y" else (at + rng.uniform(-0.004, 0.004), c[0], c[1])
                b("u_wall", p, s, m["plank"], 0.004)
                x, k = x + w, k + 1
        wall("y", HY1, HX0, HX1), wall("y", HY0, HX0, HX1), wall("x", HX0, HY0, HY1)
        d0, d1 = DY - 0.50, DY + 0.50
        wall("x", HX1, HY0, d0), wall("x", HX1, d1, HY1), wall("x", HX1, d0, d1, 1.72, HH)
        for x, y in ((HX0, HY0), (HX1, HY0), (HX0, HY1), (HX1, HY1), (HX1, d0), (HX1, d1)):
            b("u_post", (x, y, HH / 2), (0.10, 0.10, HH), m["plank"], 0.008)
        for y in (HY0, HY1):
            b("u_rail", ((HX0 + HX1) / 2, y, 0.95), (HX1 - HX0, 0.07, 0.09), m["plankx"], 0.006), b("u_rail", ((HX0 + HX1) / 2, y, HH), (HX1 - HX0 + 0.1, 0.12, 0.12), m["plankx"], 0.006)
        for x in (HX0, HX1):
            b("u_rail", (x, (HY0 + HY1) / 2, HH), (0.12, HY1 - HY0 + 0.1, 0.12), m["planky"], 0.006)
        b("u_rail", (HX1 - 0.01, DY, 1.72), (0.10, 1.10, 0.09), m["planky"], 0.006), b("u_sill", (HX1, DY, 0.012), (0.12, 1.00, 0.05), m["planky"], 0.006)
        for i in range(6):                                       # the roof: rafters and boards under thatch
            b("u_raft", ((HX0 + HX1) / 2, HY0 + 0.3 + 0.55 * i, HH + 0.18), (HX1 - HX0 + 0.5, 0.075, 0.075), m["plankx"], 0.006)
        b("u_roof", ((HX0 + HX1) / 2, (HY0 + HY1) / 2, HH + 0.26), (3.9, 4.3, 0.06), m["dark"], 0.0)
        e = self.door = H.empty("u_door", r)
        for k in range(6):
            o = V.box("u_leaf", (HX1 - 0.055, DY - 0.42 + 0.168 * k, 0.87), (0.024, 0.160, 1.68), m["plank"], 0.004)
            o.parent = e
        for z in (0.35, 1.35):
            V.box("u_leaf", (HX1 - 0.076, DY, z), (0.022, 0.98, 0.09), m["planky"], 0.004).parent = e
        # snow: in the room, and the night outside
        self.drift = V.grid("u_drift", 90, 90, lambda u, v: (HU + HX1 - 1.75 * u ** 1.1 - 0.03, DY - 0.70 + 1.40 * v, -0.020 + 0.150 * np.exp(-(u / 0.34) ** 1.5) * np.exp(-((v - 0.5) / 0.36) ** 4) + 0.030 * np.exp(-(u / 0.75) ** 3) * np.exp(-((v - 0.5) / 0.30) ** 2) * (1 + 0.8 * V.nz(u * 7, v * 9, 1.0))), m["rime"])
        self.out = V.grid("u_out", 80, 80, lambda u, v: (HU + HX1 + 0.05 + 14 * u, -9 + 18 * v, 0.02 + 0.20 * V.nz(u * 4, v * 6, 1.0) + 0.6 * u * u), m["snowm"])
        w = self.glow = bpy.data.objects.new("u_glow", bpy.data.lights.new("u_glow", "AREA"))
        w.data.shape, w.data.size, w.data.size_y, w.data.color = "RECTANGLE", 1.0, 1.7, (0.66, 0.80, 1.0)
        w.matrix_world = tr((HU + HX1 + 0.55, DY, 1.05)) @ Vector((-1, 0, -0.12)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        w.visible_camera = w.visible_glossy = False
        sc.collection.objects.link(w)
        # straw mats that lie over the two of us
        self.cover = []
        for nm, x0, top in (("old", OLD, 0.330), ("me", ME, 0.270)):
            def f(u, v, x0=x0, top=top):
                x, y = -0.40 + 0.80 * u, -2.12 + 1.28 * v
                h = top * (0.74 + 0.26 * np.clip(v * 1.7 - 0.55, 0, 1)) * np.clip(1 - np.abs(x / 0.385) ** 3.2, 0, 1) ** 0.62
                return HU + x0 + x, y, np.maximum(0.006, h * (0.90 + 0.10 * np.exp(-((v - 0.05) / 0.09) ** 2)) + 0.014 * V.nz(u * 5, v * 9, 1.0, 3) + 0.004 * np.sin(u * 95))
            self.cover.append(V.grid("u_cover_" + nm, 110, 110, f, m["mino"]))
            g = np.random.default_rng(6)
            P = []
            for k in range(620):                                # the ragged ends of the straw
                u = g.random()
                x, y, z = (float(np.ravel(q)[0]) for q in f(np.array([u]), np.array([0.985])))
                P.append([(x + 0.01 * q * g.normal(), y - 0.02 + 0.085 * q * g.uniform(0.4, 1.0), max(0.004, z + 0.010 - 0.020 * q * q)) for q in np.linspace(0, 1, 4)])
            self.cover.append(E.ribbons("u_straw_" + nm, np.array(P), 0.0022 * np.array((1, 1, 0.8, 0.4)), m["mino"], None))
        self.white = V.grid("u_white", 110, 110, lambda u, v: (HU + OLD - 0.40 + 0.80 * u, -2.12 + 1.28 * v, (0.330 * (0.74 + 0.26 * np.clip(v * 1.7 - 0.55, 0, 1)) * np.clip(1 - np.abs((-0.40 + 0.80 * u) / 0.385) ** 3.2, 0, 1) ** 0.62) + 0.030 + 0.030 * V.nz(u * 4, v * 7, 1.0, 3)
                                                              - 0.060 * (V.nz(u * 3 + 4, v * 5, 1.0, 5) > 0.35)), m["rime"])

    def set(self, open_=0.0, snow=1.0, light=1.0, frozen=0.0):
        self.door.location.y = 1.02 * open_
        self.drift.location.z = -0.20 * (1 - snow)
        self.glow.data.energy = 60 * light * min(1, open_ * 1.2)
        self.white.location.z = -0.50 if frozen <= 0 else -0.045 * (1 - frozen)
        self.white.hide_render = self.white.hide_viewport = frozen <= 0


def old_man(m):
    """He works, he sleeps, he does not wake up."""
    g = U.Fisher(m, "oldm", 0.99)
    return g


def lay(g, x, y, z=0.135, turn=0.0, nod=0.0):
    """On his back, the head toward +Y with its middle at y."""
    hc = Vector(g.hc)
    M = tr((x, 0, z)) @ rot(-PI / 2, 4, "X")
    g.pose(M, nod=nod, turn=turn)
    bpy.context.view_layer.update()
    d = (g.head.matrix_world @ hc).y - y
    g.pose(tr((0, -d, 0)) @ M, nod=nod, turn=turn)


# ---------------------------------------------------------------- the road
class Walker:
    """Somebody in a straw cape and a wide straw hat, seen from behind in a storm."""

    def __init__(self, m, name, k, seed):
        self.g = W.Logger(dict(m, boot=m["indigo2"], sole=m["straw"], band=m["collar"]), name, k, "indigo", "indigo2", "cap", "felt", "brown", 0.0, seed, 900)
        r, rng = self.g.root, np.random.default_rng(seed)
        self.own = []
        for j, (z0, z1, w0, w1) in enumerate(((0.62, 1.05, 0.300, 0.230), (0.92, 1.35, 0.285, 0.090))):
            P = []
            for _ in range(2600):
                a, q = rng.uniform(0, 2 * PI), rng.uniform(-0.02, 0.02)
                P.append([(C(a) * (w1 + (w0 - w1) * u ** 0.7 + q) * 1.0, S(a) * (w1 + (w0 - w1) * u ** 0.7 + q) * 0.82, z1 - (z1 - z0) * u * rng.uniform(0.93, 1.05)) for u in np.linspace(0, 1, 6)])
            self.own.append(E.ribbons(name + "_mino", np.array(P), 0.0034 * np.array((1, 1, 1, 0.9, 0.7, 0.3)), m["mino"], r))
            self.own.append(D.loft(name + "_minou", [[(C(a) * (w1 + (w0 - w1) * u ** 0.7 - 0.012), S(a) * (w1 + (w0 - w1) * u ** 0.7 - 0.012) * 0.82, z1 - (z1 - z0) * u * 0.92) for a in [2 * PI * i / 48 for i in range(48)]] for u in np.linspace(0, 1, 8)], m["mino"], r, cap=False))
        c = Vector(self.g.hc) + Vector((0, 0.01, 0.075))
        self.own.append(D.loft(name + "_kasa", [[tuple(c + Vector((C(a) * q, S(a) * q, z + 0.004 * S(9 * a) * q))) for a in [2 * PI * i / 72 for i in range(72)]] for z, q in ((0.120, 0.004), (0.112, 0.040), (0.066, 0.150), (0.002, 0.270), (-0.030, 0.325), (-0.036, 0.322), (-0.004, 0.262))], m["kasa"], self.g.head))
        self.own.append(D.loft(name + "_snow", [[tuple(c + Vector((C(a) * q, S(a) * q, z + 0.006 * noise.noise((C(a) * 3, S(a) * 3, q * 9))))) for a in [2 * PI * i / 60 for i in range(60)]] for z, q in ((0.150, 0.004), (0.140, 0.050), (0.090, 0.150), (0.030, 0.250), (0.000, 0.290))], m["snowm"], self.g.head, cap=False))

    def walk(self, M, s, **kw):
        self.g.walk(M, s, **kw)

    def hide(self):
        self.g.hide()


class Umbrella:
    """Oiled red paper on bamboo ribs. put(M): the origin is where the hand holds the stick, +Z along it."""

    def __init__(self, m):
        e = self.root = H.empty("b_umb")
        n, z = 40, 0.62
        prof = ((0.115, 0.012), (0.104, 0.060), (0.072, 0.170), (0.020, 0.320), (-0.050, 0.470), (-0.074, 0.515))
        rows = [[(C(a) * q * (1 - 0.018 * (0.5 - 0.5 * C(a * n))), S(a) * q * (1 - 0.018 * (0.5 - 0.5 * C(a * n))), z + h) for a in [2 * PI * i / (n * 4) for i in range(n * 4)]] for h, q in prof]
        D.loft("b_paper", rows, m["umb"], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0015
        E.tubes("b_rib", [[(C(a) * q, S(a) * q, z + h - 0.006) for h, q in prof] for a in [2 * PI * i / n for i in range(n)]], 0.0021, m["bamboo"], e)
        E.tubes("b_strut", [[(C(a) * 0.016, S(a) * 0.016, z - 0.10), (C(a) * 0.255, S(a) * 0.255, z + 0.040)] for a in [2 * PI * i / n for i in range(n)]], 0.0016, m["bamboo"], e)
        D.tube("b_stick", [Vector((0, 0, -0.16)), Vector((0, 0, 0.3)), Vector((0, 0, z + 0.13))], 0.0085, m["bamboo"], e)
        D.loft("b_capk", [[(C(a) * q, S(a) * q, z + h) for a in [2 * PI * i / 24 for i in range(24)]] for h, q in ((0.150, 0.002), (0.146, 0.018), (0.112, 0.034), (0.098, 0.036))], m["lacq"], e)
        self.snow = V.grid("b_snow", 60, 90, lambda u, v: (np.cos(2 * PI * v) * (0.02 + 0.31 * u), np.sin(2 * PI * v) * (0.02 + 0.31 * u), z + np.interp(0.02 + 0.31 * u, [q for _, q in prof], [h for h, _ in prof]) + 0.004 + (0.022 + 0.014 * V.nz(np.cos(2 * PI * v) * u * 4, np.sin(2 * PI * v) * u * 4, 1.0)) * np.clip((1 - u) * 5, 0, 1)), m["snowm"])
        self.snow.parent = e
        self.put()

    def put(self, M=None):
        self.root.matrix_world = M if M is not None else FAR


# ---------------------------------------------------------------- things in the house
class Andon:
    """A paper lamp on the floor. set(k)."""

    def __init__(self, m, sc):
        self.m = m
        e = self.root = H.empty("d_lamp")
        w, h = 0.125, 0.52
        for sx in (-1, 1):
            for sy in (-1, 1):
                V.box("d_leg", (sx * w, sy * w, h / 2), (0.016, 0.016, h), m["lacq"], 0.002).parent = e
        for z in (0.035, 0.10, h - 0.012):
            for s in (-1, 1):
                V.box("d_bar", (0, s * w, z), (2 * w, 0.013, 0.013), m["lacq"], 0.002).parent = e
                V.box("d_bar", (s * w, 0, z), (0.013, 2 * w, 0.013), m["lacq"], 0.002).parent = e
        for s in (-1, 1):
            for a, c in (("x", (0, s * (w - 0.004), 0.305)), ("y", (s * (w - 0.004), 0, 0.305))):
                o = V.box("d_paper", c, (2 * w - 0.01, 0.002, 0.40) if a == "x" else (0.002, 2 * w - 0.01, 0.40), m["paper"], 0.0)
                o.parent = e
                o.visible_shadow = False
        V.box("d_foot", (0, 0, 0.012), (0.30, 0.30, 0.022), m["lacq"], 0.004).parent = e
        self.li = bpy.data.objects.new("d_li", bpy.data.lights.new("d_li", "POINT"))
        self.li.data.shadow_soft_size = 0.09
        sc.collection.objects.link(self.li)

    def set(self, at=None, k=1.0, t=0.0, col=(1.0, 0.60, 0.28), e=20.0):
        self.root.matrix_world = tr(at) if at is not None else FAR
        f = 1 + 0.05 * S(8.3 * t) * S(3.1 * t) + 0.03 * S(19 * t)
        self.li.location = Vector(at) + Vector((0, 0, 0.36)) if at is not None else (0, -450, -80)
        self.li.data.energy, self.li.data.color = e * k * f if at is not None else 0.0, col
        self.m["paperk"].inputs["Emission Strength"].default_value = 1.9 * k * f + 0.02
        self.m["paperk"].inputs["Emission Color"].default_value = (*[c ** 1.3 for c in col], 1) if "Emission Color" in self.m["paperk"].inputs else (1, 1, 1, 1)


class Tea:
    """A cup of tea that freezes. ice: 0 hot .. 1 a white skin from rim to rim."""

    def __init__(self, m):
        e = self.root = H.empty("t_cup")
        D.loft("t_cupb", [[(C(a) * q * (1 + 0.010 * S(3 * a)), S(a) * q * (1 + 0.010 * S(3 * a)), z) for a in [2 * PI * i / 64 for i in range(64)]] for z, q in ((0.0, 0.022), (0.004, 0.027), (0.010, 0.028), (0.016, 0.034), (0.040, 0.0405), (0.075, 0.0425), (0.079, 0.0415), (0.079, 0.0385), (0.074, 0.0380), (0.040, 0.036), (0.014, 0.024))], m["cup"], e)
        q = bpy.data.materials.new("f_tea")
        q.use_nodes = True
        nt = q.node_tree
        N, ln = (lambda n: nt.nodes.new(n)), nt.links.new
        bs = nt.nodes["Principled BSDF"].inputs
        co, le, no = N("ShaderNodeTexCoord"), N("ShaderNodeVectorMath"), N("ShaderNodeTexVoronoi")
        le.operation = "LENGTH"
        n2 = N("ShaderNodeTexNoise")
        n2.inputs["Scale"].default_value = 60
        no.feature, no.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 95
        ln(co.outputs["Object"], le.inputs[0]), ln(co.outputs["Object"], n2.inputs["Vector"]), ln(co.outputs["Object"], no.inputs["Vector"])
        a = J._mth(nt, "MULTIPLY", le.outputs["Value"], 1 / 0.038)
        a = J._mth(nt, "ADD", a, J._mth(nt, "MULTIPLY", J._mth(nt, "SUBTRACT", n2.outputs[0], 0.5), 0.55))
        ad = N("ShaderNodeMath")
        ad.operation = "ADD"
        ln(a, ad.inputs[0])
        self.k = ad.inputs[1]
        mr = N("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 1.0, 1.10
        ln(ad.outputs[0], mr.inputs["Value"])
        cr = N("ShaderNodeMapRange")                            # the seams of the crystals
        cr.inputs["From Min"].default_value, cr.inputs["From Max"].default_value, cr.inputs["To Min"].default_value = 0.0, 0.10, 0.55
        ln(no.outputs["Distance"], cr.inputs["Value"])
        mx, sc_ = N("ShaderNodeMix"), N("ShaderNodeVectorMath")
        mx.data_type, sc_.operation = "RGBA", "SCALE"
        sc_.inputs[0].default_value = (0.80, 0.87, 0.95)
        ln(cr.outputs[0], sc_.inputs["Scale"])
        ln(mr.outputs[0], mx.inputs["Factor"]), ln(sc_.outputs[0], mx.inputs["B"])
        mx.inputs["A"].default_value = (0.060, 0.050, 0.012, 1)
        ln(mx.outputs["Result"], bs["Base Color"])
        rg = N("ShaderNodeMapRange")
        rg.inputs["To Min"].default_value, rg.inputs["To Max"].default_value = 0.04, 0.55
        ln(mr.outputs[0], rg.inputs["Value"]), ln(rg.outputs[0], bs["Roughness"])
        D.loft("t_tea", [[(C(a) * q, S(a) * q, 0.0) for a in [2 * PI * i / 64 for i in range(64)]] for q in (0.0378, 0.024, 0.010, 0.0005)], q, H.empty("t_teae", e, (0, 0, 0.066)), cap=False)
        self.put()

    def put(self, M=None, ice=0.0):
        self.root.matrix_world = M if M is not None else FAR
        self.k.default_value = -0.40 + 1.75 * ice


class Sewing:
    """A child's white shirt over her knees, a needle and a red thread. put(G of her kneel(), t)."""

    def __init__(self, m):
        e = self.root = H.empty("n_sew")
        V.grid("n_cloth", 70, 70, lambda u, v: (-0.24 + 0.48 * u, -0.47 + 0.36 * v, 0.262 - 0.55 * np.clip(0.30 - v, 0, 1) ** 1.6 - 0.25 * np.clip(np.abs(u - 0.5) - 0.34, 0, 1) + 0.012 * V.nz(u * 5, v * 5, 1.0) + 0.010 * np.sin(u * 14 + 3 * v)), m["silk"]).parent = e
        self.needle = D.tube("n_needle", [Vector((0, 0, -0.024)), Vector((0, 0, 0.0)), Vector((0, 0, 0.026))], 0.0009, m["steel"], None)
        self.nd = H.empty("n_nd")
        self.needle.parent = self.nd
        self.th = D.loft("n_thr", [[(C(2 * PI * i / 6) * 0.0009, S(2 * PI * i / 6) * 0.0009, 0.1 * k) for i in range(6)] for k in range(12)], m["thr"], None, cap=False)
        self.base = np.array([tuple(v.co) for v in self.th.data.vertices])
        self.put()

    def put(self, G=None, t=0.0, pull=0.0):
        self.root.matrix_world = G if G is not None else FAR
        if G is None:
            self.nd.matrix_world = self.th.matrix_world = FAR
            return None
        a = pull * pull * (3 - 2 * pull)
        P = Vector((-0.045 - 0.10 * a, -0.285 - 0.02 * a, 0.300 + 0.19 * a))
        self.nd.matrix_world = G @ tr(P) @ rot(-0.9 + 0.5 * a, 4, "Y") @ rot(0.4, 4, "X")
        A0 = Vector((0.020, -0.300, 0.281))
        pts = [G @ (A0.lerp(P, u) + Vector((0, -0.02, -0.075 * (1 - 0.85 * a))) * S(PI * u)) for u in np.linspace(0, 1, 12)]
        self.th.matrix_world = Matrix.Identity(4)
        n = len(self.base) // 12
        v = np.zeros_like(self.base)
        for k in range(12):
            c = np.array(pts[k])
            for i in range(n):
                q = 2 * PI * i / n
                v[k * n + i] = c + np.array((C(q) * 0.0009, 0, S(q) * 0.0009))
        self.th.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.th.data.update()
        return G @ P


class Row:
    """Ten children asleep along the near wall, heads to -Y, tallest at the left. set(k): 1 they sleep, 0 the places are empty and folded."""

    def __init__(self, m, sc):
        kids = J.cousins(m)
        self.kids, self.objs, self.quilts = kids, [], []
        cols = ("quilt", "quilt2", "plum", "check", "leaf", "kasuri", "mustard", "quilt", "quilt2", "red")
        for j in range(10):
            x, k = -2.20 + 0.489 * j, 0.96 - 0.052 * j
            c, src = Vector((x, -1.86, 0.118)), kids[(j * 3) % 5 if j < 5 else (j * 3 + 1) % 5]
            if j < 5:
                g = kids[(j * 3) % 5]
                hs = [g.head]
            else:
                n0 = set(bpy.data.objects)
                U._clone(src.head, None)
                hs = [next(o for o in bpy.data.objects if o not in n0 and o.parent is None and o.type == "EMPTY")]
            self.objs.append((hs[0], src, c, k))
            def f(u, v, x=x, k=k, j=j):
                w = 0.225
                X_, Y_ = -w + 2 * w * u, -1.66 + (1.20 * k) * v
                h = (0.150 + 0.045 * np.exp(-((v - 0.16) / 0.16) ** 2) + 0.03 * np.exp(-((v - 0.93) / 0.06) ** 2)) * np.clip(1 - np.abs(X_ / w) ** 3.0, 0, 1) ** 0.6
                return x + X_ + 0.012 * np.sin(v * 5 + j), Y_, 0.012 + np.maximum(0.0, h * (0.8 + 0.2 * k) + 0.012 * V.nz(u * 3 + j, v * 6, 1.0, j))
            self.quilts.append(V.grid("w_quilt", 40, 70, f, m[cols[j]]))
            self.quilts.append(V.box("w_mat", (x, -1.45, 0.012), (0.46, 1.15, 0.022), m["cream"], 0.008))
            self.quilts.append(A.ball("w_pillow", (x, -1.90, 0.040), (0.150, 0.095, 0.040), m["cream"], None, 28))
        self.folded = []
        for j in range(10):
            x, z = -0.75 + 0.62 * (j // 3), 0.07 + 0.125 * (j % 3)
            if j == 9:
                x, z = -0.75 + 0.62 * 3, 0.07
            self.folded.append(V.box("w_fold", (x, -1.92, z), (0.52, 0.40, 0.118), m[cols[j]], 0.045))
        self.set(0)

    def set(self, k=0, t=0.0, empty=False):
        for g in self.kids:
            g.hide()
        for j, (h, src, c, s) in enumerate(self.objs):
            if k:
                br = 0.0025 * S(1.5 * t + j * 1.3)
                q = 0.93 * (0.72 + 0.34 * s) * src.big
                M = tr(c + Vector((0, 0, br))) @ rot(PI, 4, "Z") @ rot(-PI / 2 + 0.25, 4, "X") @ rot((-0.75, 0.5, 0.2, -0.4, 0.8, -0.2, 0.6, -0.8, 0.1, 0.5)[j], 4, "Z") @ Matrix.Scale(q, 4) @ tr(-Vector(src.hc))
                h.matrix_world = M
            else:
                h.matrix_world = FAR
        for g in self.kids:
            g.look(lids=0.0)
        for o in self.quilts:
            o.location.z = (0 if o.name.startswith("w_quilt") else o.get("z0", o.location.z)) if k else -60
            if "z0" not in o:
                o["z0"] = 0.012 if o.name.startswith("w_mat") else 0.040 if o.name.startswith("w_pillow") else 0.0
        for o in self.folded:
            o.hide_render = o.hide_viewport = not empty


def outside(m):
    """The passage behind the door of the room goes away: there is only snow."""
    bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        if o.type != "MESH" or not o.name.startswith("j_"):
            continue
        c = sum((o.matrix_world @ Vector(q) for q in o.bound_box), Vector()) / 8
        if o.name.startswith("j_pass") or (o.name.startswith("j_shell") and c.y > J.YF + 0.5 and c.z < 2.2):
            bpy.data.objects.remove(o)
    V.box("f_deck", (0, J.YF + 0.50, -0.05), (5.6, 0.86, 0.06), m["smokex"], 0.004)
    V.grid("f_decksnow", 70, 20, lambda u, v: (-2.8 + 5.6 * u, J.YF + 0.14 + 0.80 * v, -0.028 + 0.050 * v ** 1.5 * (1 + 0.5 * V.nz(u * 9, v * 3, 1.0))), m["snowm"])
    V.grid("f_snow", 90, 90, lambda u, v: (-12 + 24 * u, J.YF + 0.90 + 20 * v, -0.30 + 0.16 * V.nz(u * 6, v * 5, 1.0) + 1.1 * v * v + 0.12 * np.clip(1 - v * 14, 0, 1)), m["snowm"])


class Mist:
    """What she is made of: slow white breath. stream(...) from a point to a point; cloud(...) round a point."""

    def __init__(self, n=16):
        self.p, self.n = E.Puffs("f_mist", n, True), n

    def off(self):
        self.p.hide()

    def stream(self, a, b, cam, t, k=1.0, r0=0.012, r1=0.085, col=(0.80, 0.90, 1.0), thick=0.30, first=0, n=14, speed=0.55):
        a, b = Vector(a), Vector(b)
        for i in range(n):
            u = (i / n + t * speed) % 1.0
            q = a.lerp(b, u ** 0.85) + Vector((0.020 * S(5 * u + i * 2.4) * u, 0.020 * S(4 * u + i * 1.7) * u, 0.012 * S(7 * u + i)))
            f = min(1, u * 9) * (1 - u) ** 0.7
            self.p.set(first + i, q, cam, r0 + (r1 - r0) * u ** 0.8, float(k * thick * f), col, w=float(0.8 * t + i))

    def cloud(self, c, cam, t, r=0.5, k=1.0, col=(0.80, 0.90, 1.0), size=0.42, thick=0.32, first=0, n=14):
        c = Vector(c)
        for i in range(n):
            g = 2.399 * i
            q = c + Vector((C(g + 0.5 * t) * r * math.sqrt((i + 0.5) / n), S(g + 0.4 * t) * r * math.sqrt((i + 0.5) / n) * 0.6, r * 1.2 * S(1.7 * i + 0.3 * t)))
            d = (q - Vector(cam)).length
            self.p.set(first + i, q, cam, size * (0.8 + 0.4 * ((i * 0.37) % 1)), float(k * thick * min(1, max(0, d - 0.5))), col, w=float(0.35 * t + i))

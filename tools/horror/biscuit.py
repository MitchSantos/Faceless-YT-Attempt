"""EP88: a bedroom with a bed that is a little too tall, a hall, a kitchen. A small dog called Biscuit, and the other one.
x = 0 the bedroom (the bed along Y, its head at +Y), x = 1000 the hall (it runs along -Y from the bedroom door), x = 2000 the kitchen. Metres.
Whatever the other dog has touched is wet and cold blue; the dog itself is only ever fur in the dark."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import basso as BS
import bazyl as BA
import belle as BL
import bengal as B
import birch as BI
import breizh as BZ
import car as K
import detail as D
import eire as E
import fuente as FU
import gott as GT
import gumnut as GN
import hag as H
import marche as MC
import murmur as MU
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
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
pelt, mix, frame, sm = GN.pelt, GN.mix, GN.frame, GN.sm
HX, KX = 1000.0, 2000.0
LIFT = 0.215                                                    # how far the bed is off the floor
KIDX = 0.24                                                     # she lies nearer to the side where her hand hangs
FONT = VD.FONT

GOLD, CREAM, EARC, SLATE, TIP, NIGHT = (np.array(q) for q in ((0.420, 0.245, 0.110), (0.640, 0.500, 0.340), (0.200, 0.092, 0.040), (0.014, 0.019, 0.029), (0.050, 0.068, 0.098), (0.006, 0.008, 0.012)))


# ---------------------------------------------------------------- Biscuit
def pupmesh(m):
    """Every piece of him. Lengths along +Z for the limbs, the head looks along -Y."""
    f = m["bi_fur"]
    z3 = lambda *v: np.array(v, float)    # noqa: E731
    o = {}
    body = [((0, -0.105, 0.0), (0.098, 0.118, 0.108)), ((0, 0.030, 0.0), (0.092, 0.150, 0.096)), ((0, 0.145, 0.0), (0.095, 0.095, 0.098))]
    tb = lambda P, N: mix(GOLD, CREAM, sm((-P[:, 2] - 0.010) / 0.06) + 0.8 * sm((-P[:, 1] - 0.15) / 0.05))    # noqa: E731
    o["body"] = pelt("bi_body", body, 24000, f, lambda P, N: 0.050, lambda P, N: z3(0, 0.9, -0.55), tb, 11, 0.50)
    o["neck"] = pelt("bi_neck", [((0, 0, 0.055), (0.072, 0.074, 0.085))], 7000, f, lambda P, N: 0.050, lambda P, N: z3(0, 0.1, -1), lambda P, N: mix(GOLD, CREAM, sm((-N[:, 1] - 0.1) / 0.5)), 13, 0.55)
    head = [((0, 0, 0), (0.084, 0.086, 0.078)), ((0, -0.085, -0.026), (0.047, 0.060, 0.038)), ((0.036, -0.040, -0.026), (0.044, 0.050, 0.044)), ((-0.036, -0.040, -0.026), (0.044, 0.050, 0.044))]

    def lh(P, N):
        muz = sm((-P[:, 1] - 0.075) / 0.03)
        L = 0.036 * (1 - muz) + muz * np.where(P[:, 2] < -0.030, 0.034, np.interp(P[:, 1], (-0.145, -0.10), (0.006, 0.020)))
        e = np.minimum(np.linalg.norm(P - np.array(PEYE), axis=1), np.linalg.norm(P - np.array((-PEYE.x, PEYE.y, PEYE.z)), axis=1))
        L = np.where(e < 0.040, np.clip((e - 0.014) * 0.45, 0.0015, 0.010), L)
        return np.where((P[:, 2] > 0.030) & (P[:, 1] < -0.045) & (np.abs(P[:, 0]) > 0.012), 0.011, L)
    th = lambda P, N: mix(GOLD * 1.05, CREAM, np.maximum(sm((-P[:, 1] - 0.070) / 0.025), sm((-P[:, 2] - 0.02) / 0.04)))    # noqa: E731
    o["head"] = pelt("bi_head", head, 30000, f, lh, lambda P, N: np.stack([P[:, 0] * 5, 0.35 + 0 * P[:, 0], P[:, 2] * 6 - 0.10], 1), th, 21, 0.46, 0.6, 0.0014)
    o["ear"] = pelt("bi_ear", [((0, 0, -0.050), (0.036, 0.013, 0.058))], 5000, f, lambda P, N: 0.026 + 0.018 * sm((-P[:, 2] - 0.05) / 0.05), lambda P, N: z3(0, 0, -1), lambda P, N: EARC * np.ones((len(P), 1)), 31, 0.35, 0.8, 0.0014)
    o["chin"] = pelt("bi_chin", [((0, -0.040, -0.006), (0.034, 0.050, 0.016))], 2500, f, lambda P, N: np.where(N[:, 2] < 0.2, 0.034, 0.004), lambda P, N: z3(0, -0.4, -1), lambda P, N: CREAM * np.ones((len(P), 1)), 41, 0.45, 0.8, 0.0014)
    tl = lambda P, N: mix(GOLD, CREAM, sm((P[:, 2] - 0.08) / 0.05) * 0.7)    # noqa: E731
    o["fore1"] = pelt("bi_fore1", [((0, 0, 0.030), (0.046, 0.054, 0.060)), ((0, 0, 0.085), (0.036, 0.040, 0.060))], 4500, f, lambda P, N: 0.036, lambda P, N: z3(0, 0.2, 1), lambda P, N: GOLD * np.ones((len(P), 1)), 51, 0.45)
    o["fore2"] = pelt("bi_fore2", [((0, 0, 0.060), (0.029, 0.031, 0.078))], 4000, f, lambda P, N: 0.028, lambda P, N: z3(0, 0.2, 1), tl, 61, 0.45)
    o["hind1"] = pelt("bi_hind1", [((0, 0, 0.030), (0.056, 0.080, 0.072)), ((0, 0, 0.090), (0.044, 0.058, 0.066))], 5500, f, lambda P, N: 0.040, lambda P, N: z3(0, 0.3, 1), lambda P, N: GOLD * np.ones((len(P), 1)), 71, 0.45)
    toes = [((x, y, -0.004), (0.0120, 0.020, 0.0145)) for x, y in ((-0.022, -0.030), (-0.0075, -0.040), (0.0075, -0.040), (0.022, -0.030))]
    o["paw"] = pelt("bi_paw", [((0, 0, 0.002), (0.033, 0.040, 0.023))] + toes, 4000, f, lambda P, N: np.where(N[:, 2] < -0.5, 0.002, 0.014), lambda P, N: z3(0, -1, -0.1), lambda P, N: CREAM * np.ones((len(P), 1)), 81, 0.35, 0.8, 0.0012)
    o["tail"] = pelt("bi_tail", [((0, 0, 0.045), (0.024, 0.024, 0.055)), ((0, 0.010, 0.105), (0.020, 0.020, 0.050)), ((0, 0.026, 0.155), (0.015, 0.015, 0.036))], 7000, f, lambda P, N: 0.052, lambda P, N: z3(0, 0.45, 1), lambda P, N: mix(GOLD, CREAM, sm((P[:, 2] - 0.09) / 0.05)), 91, 0.42)
    lid = pelt("bi_lid", [((0, 0, 0), (0.0197, 0.0197, 0.0197))], 5000, f, lambda P, N: np.where(P[:, 2] > 0.001, 0.0045, 0.0001), lambda P, N: z3(0, 0.3, 1), lambda P, N: GOLD * 0.9 * np.ones((len(P), 1)), 95, 0.35, 0.8, 0.0009)
    v = np.array([q.co for q in lid.vertices])
    low = v[:, 2] < 0
    v[low, 2] = 0
    r = np.linalg.norm(v[low], axis=1)
    v[low] *= (np.minimum(r, 0.0191) / (r + 1e-9))[:, None]
    lid.vertices.foreach_set("co", v.ravel())
    o["lid"] = lid
    # a wet black nose with two nostrils, a small pink tongue
    nu, nv, v = 48, 30, []
    for j in range(nv):
        for i in range(nu):
            a, b = 2 * PI * i / nu, 0.02 + (PI - 0.04) * j / (nv - 1)
            d = V3((S(b) * C(a), S(b) * S(a), C(b)))
            w = 0.0165 + 0.0050 * float(sm(np.array((d.z + 0.3) / 1.0)))
            p = V3((d.x * w, d.y * 0.0150, d.z * 0.0145))
            for s in (-1, 1):
                p.y += 0.0070 * math.exp(-(((p.x - s * 0.0088) / 0.0040) ** 2 + ((p.z + 0.0015) / 0.0045) ** 2)) * (d.y < 0)
            v.append(p + V3((0, -0.1470, -0.0100)))
    F = [(j * nu + i, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu, j * nu + (i + 1) % nu) for j in range(nv - 1) for i in range(nu)]
    o["nose"] = GN._many("bi_nose", [(v, F)], m["bi_nose"])
    return o


PEYE = V3((0.0400, -0.0680, 0.0220))


class Pup:
    """Biscuit. His own frame: he stands at the origin and looks along -Y; about 30 cm at the shoulder.
    pose(M, how="stand"|"sit"|"lie"|"sleep", ...): see there. The wool hides the joints."""
    L1, L2 = 0.118, 0.125

    def __init__(self, m, name="pup"):
        self.name, p = name, pupmesh(m)
        q = lambda k: self._ob(k, p[k])    # noqa: E731
        self.body, self.neck, self.head, self.chin, self.nose, self.tail = q("body"), q("neck"), q("head"), q("chin"), q("nose"), q("tail")
        self.ears, self.lids = [q("ear") for _ in (0, 1)], [q("lid") for _ in range(4)]
        self.fore, self.hind = [(q("fore1"), q("fore2"), q("paw")) for _ in (0, 1)], [(q("hind1"), q("fore2"), q("paw")) for _ in (0, 1)]
        self.eyes_ = [SA.BY_ball(name + "_eye", 0.0182, m["bi_eye"], None, 32, 22) for _ in (0, 1)]
        self.spark = [SA.BY_ball(name + "_spk", 0.0034 if i % 2 == 0 else 0.0016, m["gn_spark"], None, 12, 8) for i in range(4)]
        n, k = 14, 10
        vs = []
        for sg in (1, -1):
            for j in range(k):
                for i in range(n):
                    u, w = i / (n - 1) * 2 - 1, j / (k - 1)
                    r = 0.0165 * (1 - 0.10 * w) * math.sqrt(max(0.0, 1 - max(0.0, (w - 0.72) / 0.29) ** 2))
                    vs.append((u * r, -0.052 * w, 0.0035 * sg * (1 - u ** 4) - 0.0030 * (1 - abs(u)) ** 2 * (sg > 0) - 0.010 * w * w))
        F = [(b + j * n + i, b + j * n + i + 1, b + (j + 1) * n + i + 1, b + (j + 1) * n + i) for b in (0, n * k) for j in range(k - 1) for i in range(n - 1)]
        self.tongue = E.solid(name + "_tongue", vs, F, m["bi_pink"], None)
        self.eye = V3((0, 0, 1))
        self.hide()

    def _ob(self, k, me):
        o = bpy.data.objects.new(f"{self.name}_{k}", me)
        bpy.context.scene.collection.objects.link(o)
        return o

    def objs(self):
        return [self.body, self.neck, self.head, self.chin, self.nose, self.tail, self.tongue] + self.ears + self.lids + self.eyes_ + self.spark + [o for q in self.fore + self.hind for o in q]

    def hide(self):
        for o in self.objs():
            o.matrix_world = FAR

    def pose(self, M, how="sit", head=(0.0, 0.0, 0.0), up=None, tail=(0.5, 0.0), lids=1.0, look=None, gaze=(0.0, 0.0), jaw=0.0, lick=0.0, ears=0.0, fore=None, hind=None, breath=0.0, lean=0.0, twist=0.0, to=None, k=1.0, shine=1.0):
        """head = (yaw, nod, tilt), nod + = down; up: where the head is (own frame); tail = (how high, to the side) in radians; ears 0 hang, 1 pricked;
        fore/hind: where the paws are ((x,y,z) own right first); to = (other posture, 0..1) blends into it."""
        T = dict(stand=((0, 0.0, 0.285), 0.0, (0, -0.235, 0.435), ((-0.060, -0.130, 0.024), (0.060, -0.130, 0.024)), ((-0.062, 0.175, 0.024), (0.062, 0.175, 0.024))),
                 sit=((0, 0.035, 0.225), -0.86, (0, -0.120, 0.470), ((-0.052, -0.128, 0.024), (0.052, -0.128, 0.024)), ((-0.105, -0.010, 0.024), (0.105, -0.010, 0.024))),
                 lie=((0, 0.0, 0.112), 0.0, (0, -0.230, 0.270), ((-0.062, -0.290, 0.024), (0.062, -0.290, 0.024)), ((-0.122, 0.090, 0.024), (0.122, 0.090, 0.024))),
                 sleep=((0, 0.0, 0.106), 0.0, (0, -0.265, 0.106), ((-0.050, -0.300, 0.022), (0.050, -0.300, 0.022)), ((-0.122, 0.090, 0.024), (0.122, 0.090, 0.024))))
        c, pit, hp, fp, bp = T[how]
        if to:
            c2, p2, h2, f2, b2 = T[to[0]]
            q = to[1]
            mixv = lambda a, b: tuple(x + (y - x) * q for x, y in zip(a, b))    # noqa: E731
            c, pit, hp = mixv(c, c2), pit + (p2 - pit) * q, mixv(hp, h2)
            fp, bp = [mixv(a, b) for a, b in zip(fp, f2)], [mixv(a, b) for a, b in zip(bp, b2)]
        fp, bp, hp = fore or fp, hind or bp, up or hp
        M = M @ Matrix.Scale(k, 4)
        R = M.to_3x3().normalized()
        B_ = M @ tr(c) @ rot(twist, 4, "Z") @ rot(pit + lean, 4, "X")
        self.body.matrix_world = B_ @ Matrix.Diagonal((1 + 0.035 * breath, 1, 1 + 0.045 * breath, 1))
        hd = self.H = M @ tr(hp) @ rot(head[0], 4, "Z") @ rot(head[2], 4, "Y") @ rot(head[1], 4, "X") @ Matrix.Scale(1.10, 4)
        self.head.matrix_world = self.nose.matrix_world = hd
        a, b = B_ @ V3((0, -0.125, 0.030)), hd @ V3((0, 0.030, -0.030))
        self.neck.matrix_world = frame(a, b - a, R @ V3((0, 1, 0.3))) @ Matrix.Diagonal((k, k, max(0.55, (b - a).length / 0.115), 1))
        for i, sd in enumerate((-1, 1)):
            self.ears[i].matrix_world = hd @ tr((sd * 0.070, 0.008, 0.052)) @ rot(-sd * (0.34 + 0.34 * ears), 4, "Y") @ rot(-0.10 - 0.62 * ears, 4, "X") @ rot(sd * 0.35, 4, "Z")
            e = V3((sd * PEYE.x, PEYE.y, PEYE.z))
            out = rot(sd * 0.30, 4, "Z") @ rot(-0.10, 4, "X")
            F, g = hd @ tr(e) @ out, gaze
            if look is not None:
                v = F.inverted() @ V3(look)
                g = (max(-0.5, min(0.5, math.atan2(v.x, -v.y))), max(-0.4, min(0.4, math.atan2(v.z, math.hypot(v.x, v.y)))))
            self.eyes_[i].matrix_world = F @ rot(g[0], 4, "Z") @ rot(-g[1], 4, "X")
            for j, (x_, z_) in enumerate(((-0.36, 0.44), (0.30, -0.36))):
                n_ = V3((x_, -math.sqrt(1 - x_ * x_ - z_ * z_), z_))
                self.spark[2 * i + j].matrix_world = F @ rot(g[0] * 0.7, 4, "Z") @ rot(-g[1] * 0.7, 4, "X") @ tr(n_ * 0.0180) @ Matrix.Scale(shine, 4) if lids > 0.45 and shine > 0.02 else FAR
            self.lids[i].matrix_world = F @ rot(-0.72 + 1.27 * (1 - lids), 4, "X")
            self.lids[i + 2].matrix_world = F @ rot(0.66 - 0.62 * (1 - lids), 4, "X") @ Matrix.Diagonal((1, 1, -1, 1))
        J = hd @ tr((0, -0.050, -0.058)) @ rot(0.55 * jaw, 4, "X")
        self.chin.matrix_world = J
        self.tongue.matrix_world = J @ tr((0, -0.050 - 0.028 * lick, 0.014)) @ rot(0.35 + 0.35 * lick, 4, "X") if jaw > 0.12 else FAR
        for seg, joint, at, pole in ((self.fore, (0.062, -0.128, -0.030), fp, (0, 1, 0.1)), (self.hind, (0.062, 0.150, -0.020), bp, (0, -1, 0.2))):
            for i, sd in enumerate((-1, 1)):
                a = B_ @ V3((sd * joint[0], joint[1], joint[2]))
                w = M @ V3(at[i])
                el, w = GN.Drop._bend(a, w + R @ V3((0, 0.012, 0.012)) * k, self.L1 * k, self.L2 * k, R @ V3((sd * 0.25, pole[1], pole[2])))
                q = seg[i]
                q[0].matrix_world = frame(a, el - a, R @ V3((0, 1, 0.2))) @ Matrix.Diagonal((k, k, k, 1))
                q[1].matrix_world = frame(el, w - el, R @ V3((0, 1, 0.2))) @ Matrix.Diagonal((k, k, k, 1))
                q[2].matrix_world = tr(w - R @ V3((0, 0.012, 0.012)) * k) @ (R.to_4x4()) @ rot(-sd * 0.12, 4, "Z") @ Matrix.Scale(k, 4)
        a = B_ @ V3((0, 0.222, 0.045))
        d = R @ V3((S(tail[1]) * C(tail[0] * 0.4), C(tail[1]) * C(tail[0]) if abs(tail[0]) < 1.5 else 0.05, S(tail[0]) + 0.02))
        self.tail.matrix_world = frame(a, d, R @ V3((0, -1, 0.3))) @ Matrix.Scale(k, 4)
        self.eye = hd @ V3((0, -0.09, 0.02))
        return hd


# ---------------------------------------------------------------- the other one: nothing but fur, a tongue, and what it leaves behind
class Mass:
    """The dark under the bed. If you look closely it is wool, and it breathes. set(z, breath, shake) in the frame of the room; None hides it."""

    def __init__(self, m):
        balls = [((0.0, 0.62, 0.0), (0.435, 0.50, 0.230)), ((0.0, 1.22, 0.0), (0.450, 0.55, 0.255)), ((0.0, 1.78, 0.0), (0.430, 0.42, 0.235))]
        self.o = bpy.data.objects.new("bi_mass", pelt("bi_mass", balls, 42000, m["bi_furd"], lambda P, N: 0.085, lambda P, N: np.array((0.0, 0.5, -1.0)), lambda P, N: mix(NIGHT * 0.8, SLATE * 0.75, sm(_blot(P))), 111, 0.45, 0.5, 0.0030))
        bpy.context.scene.collection.objects.link(self.o)
        self.set()

    def set(self, z=None, breath=0.0, shake=0.0):
        self.o.matrix_world = FAR if z is None else tr((shake, 0, z)) @ Matrix.Diagonal((1 + 0.02 * breath, 1, 1 + 0.06 * breath, 1))

    def put(self, M):
        self.o.matrix_world = M


def _blot(P):
    return 0.5 + 0.9 * GN._wave(P, 9, 77)


class Tail:
    """A tail as long as a broom: a chain of four pieces that swing one after the other. set(M, wag, lift)."""

    def __init__(self, m):
        self.p = []
        for i, (r, L) in enumerate(((0.075, 0.21), (0.080, 0.22), (0.070, 0.21), (0.050, 0.20))):
            me = pelt(f"bi_bt{i}", [((0, 0, L / 2), (r, r, L * 0.66))], 7000, m["bi_furd"], lambda P, N: 0.115, lambda P, N: np.array((0, 0.10, 1.0)), lambda P, N, i=i: mix(SLATE, TIP, sm((P[:, 2] - 0.05) / 0.15) * (0.4 + 0.2 * i)), 121 + i, 0.35, 0.6, 0.0030)
            o = bpy.data.objects.new(f"bi_btail{i}", me)
            bpy.context.scene.collection.objects.link(o)
            self.p.append((o, L))
        self.set()

    def set(self, M=None, wag=0.0, lift=0.0):
        """M: where it starts, +Z the way it lies, +Y up."""
        for i, (o, L) in enumerate(self.p):
            if M is None:
                o.matrix_world = FAR
                continue
            M = M @ rot(wag * (0.55, 0.30, 0.24, 0.20)[i], 4, "Y") @ rot(-lift * (0.2, 0.35, 0.35, 0.3)[i], 4, "X")
            o.matrix_world = M
            M = M @ tr((0, 0, L))


class Tongue:
    """As wide as a plate, cold. set(points along it, how wide, up, curl): the points are its middle line, up the side it licks with."""
    N, K = 46, 21

    def __init__(self, m, name="bi_big"):
        n, k = self.N, self.K
        F = []
        for b in (0, n * k):
            for j in range(n - 1):
                for i in range(k - 1):
                    q = (b + j * k + i, b + j * k + i + 1, b + (j + 1) * k + i + 1, b + (j + 1) * k + i)
                    F.append(q if b == 0 else q[::-1])
        for j in range(n - 1):                                  # the rim
            for i in (0, k - 1):
                F.append((j * k + i, (j + 1) * k + i, n * k + (j + 1) * k + i, n * k + j * k + i))
        F += [((n - 1) * k + i, (n - 1) * k + i + 1, n * k + (n - 1) * k + i + 1, n * k + (n - 1) * k + i) for i in range(k - 1)]
        self.o = E.solid(name, np.zeros((2 * n * k, 3)), F, m["bi_lick"], None)
        self.set()

    def set(self, pts=None, w=0.062, up=(0, 0, 1), curl=0.0, tip=1.0):
        show([self.o], pts is not None)
        if pts is None:
            return
        n, k = self.N, self.K
        P = np.array([tuple(p) for p in D.bez([V3(p) for p in pts], n - 1)], float)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        U_ = np.array(up, float) - T * (T @ np.array(up, float))[:, None]
        U_ /= np.linalg.norm(U_, axis=1)[:, None] + 1e-9
        X = np.cross(T, U_)
        u = np.linspace(0, 1, n)
        s = np.linspace(-1, 1, k)
        wd = w * (0.80 + 0.28 * np.sin(PI * np.clip(u * 0.9, 0, 1))) * np.sqrt(np.clip(1 - np.clip((u - 0.80) / 0.205, 0, 1) ** 2.2, 0, 1))
        th = 0.0135 * (1 - 0.45 * u) * np.clip(wd / (w * 0.35), 0.10, 1)
        out = []
        for sg in (1, -1):
            h = sg * th[:, None] * (1 - np.abs(s)[None] ** 3.2) - (0.0085 * np.exp(-(s / 0.10) ** 2)[None] * (1 - u[:, None] * 0.6) * np.clip(wd / w, 0, 1)[:, None] if sg > 0 else 0)
            h = h + curl * wd[:, None] * (np.abs(s)[None] ** 2.0) * 0.8
            out.append(P[:, None] + X[:, None] * (wd[:, None] * s[None])[:, :, None] + U_[:, None] * h[:, :, None])
        self.o.data.vertices.foreach_set("co", np.concatenate(out).astype(np.float32).ravel())
        self.o.data.update()


def wetmark(name, m, blobs, par=None, seed=1, z=0.0025):
    """Something wet on the floor: soft puddles (x, y, rx, ry, turn)."""
    parts, r = [], np.random.default_rng(seed)
    for x, y, a, b, w in blobs:
        n = 40
        f = [1 + 0.07 * S(3 * q + r.uniform(0, 6)) + 0.05 * S(5 * q + r.uniform(0, 6)) for q in [2 * PI * i / n for i in range(n)]]
        ring = lambda k, h: [(x + (C(2 * PI * i / n) * a * C(w) - S(2 * PI * i / n) * b * S(w)) * f[i] * k, y + (C(2 * PI * i / n) * a * S(w) + S(2 * PI * i / n) * b * C(w)) * f[i] * k, h) for i in range(n)]    # noqa: E731
        v = ring(1.0, 0.0) + ring(0.93, z) + ring(0.7, z * 1.35) + [(x, y, z * 1.4)]
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
        parts.append((v, F))
    o = bpy.data.objects.new(name, GN._many(name, parts, m["bi_wet"]))
    bpy.context.scene.collection.objects.link(o)
    o.parent = par
    return o


def pawprint(k=1.0):
    """The blobs of one paw, 24 cm wide at k = 1, toes to -Y."""
    return [(0, 0.030 * k, 0.062 * k, 0.050 * k, 0.0)] + [(x * k, y * k, 0.024 * k, 0.034 * k, a) for x, y, a in ((-0.084, -0.045, 0.45), (-0.031, -0.088, 0.12), (0.031, -0.088, -0.12), (0.084, -0.045, -0.45))]


class Ball:
    """His ball: red rubber with a pale stripe. wet: a cold film round it and a few drops hanging."""
    R = 0.036

    def __init__(self, m):
        self.o = SA.BY_ball("bi_ball", self.R, m["bz_ball"], None, 48, 32)
        self.o.data.materials.append(m["bz_ballw"])
        for p in self.o.data.polygons:
            if abs(p.center.z) < self.R * 0.20:
                p.material_index = 1
        self.film = SA.BY_ball("bi_ballf", self.R * 1.035, m["bi_slime"], None, 48, 32)
        r = random.Random(5)
        for v in self.film.data.vertices:                       # it runs down
            d = v.co.normalized()
            v.co *= 1 + 0.10 * max(0.0, S(5 * math.atan2(d.y, d.x) + 1.3)) ** 3 * (1 - abs(d.z)) + 0.05 * max(0, -d.z)
        self.drops = [SA.BY_ball("bi_ballf", r.uniform(0.0035, 0.0065), m["bi_slime"], None, 16, 12) for _ in range(5)]
        self.at = [V3((C(a) * self.R * 1.01, S(a) * self.R * 1.01, z)) for a, z in ((0.3, 0.006), (1.5, -0.012), (2.9, 0.012), (4.0, -0.004), (5.2, 0.018))]
        self.set()

    def objs(self):
        return [self.o, self.film] + self.drops

    def set(self, at=None, turn=None, wet=False):
        """turn: how it lies (a rotation matrix)."""
        T_ = FAR if at is None else tr(at)
        self.o.matrix_world = T_ @ (turn or Matrix())
        self.film.matrix_world = T_ if wet else FAR
        for o, p in zip(self.drops, self.at):
            o.matrix_world = T_ @ tr(p) @ Matrix.Diagonal((1, 1, 1.5, 1)) if wet else FAR


class Rules:
    """The sheet on the wall over the bed, two strips of tape."""

    def __init__(self, m):
        e = self.root = H.empty("bi_rul")
        w, h = 0.30, 0.39
        P = [[(x, -0.003 - 0.010 * max(0, (0.05 - z) / 0.05) * (0.4 + abs(x) * 3) - 0.0022 * (1 + S(26 * x + 9 * z)), z) for x in np.linspace(-w / 2, w / 2, 24)] for z in np.linspace(0, h, 30)]
        BL.sheet("bi_rulp", P, [[(u, v) for u in np.linspace(0, 1, 24)] for v in np.linspace(0, 1, 30)], m["bi_rules"], e)
        for x, a in ((-w / 2 + 0.012, 0.7), (w / 2 - 0.012, -0.7)):
            o = bx("bi_tape", (0, 0, 0), (0.070, 0.0012, 0.020), m["bi_tape"], e, 0.0)
            o.matrix_local = tr((x, -0.0090, h - 0.012)) @ rot(-a, 4, "Y")
        self.set()

    def set(self, at=None):
        self.root.matrix_world = FAR if at is None else tr(at)


class Pud:
    """Where the ball stopped: a wet patch on the rug."""

    def __init__(self, m):
        self.o = wetmark("bi_pud", m, [(0, 0, 0.074, 0.056, 0.4), (-0.095, 0.030, 0.030, 0.018, 0.3), (-0.160, 0.056, 0.017, 0.010, 0.3), (0.070, -0.058, 0.013, 0.010, 0)], None, 3, 0.0032)
        self.set()

    def set(self, at=None, k=1.0):
        self.o.matrix_world = FAR if at is None or k < 0.03 else tr(at) @ Matrix.Diagonal((k, k, 1, 1))


class Steps:
    """Paw prints as wide as a dinner plate, from the bed to the door. set(M's, how many are there already)."""

    def __init__(self, m):
        self.o = [wetmark(f"bi_step{i}", m, pawprint(1.0), None, 10 + i, 0.0026) for i in range(7)]
        self.set()

    def set(self, M=()):
        for i, o in enumerate(self.o):
            o.matrix_world = M[i] if i < len(M) else FAR


class Gap:
    """The light of the hall behind the closed door, as one sees it through the gap: a bright strip."""

    def __init__(self, m):
        self.o = bx("bi_gap", (0, 0, 0), (0.004, 1.5, 0.30), m["bi_gap"], None, 0.0)
        self.set()

    def set(self, on=False):
        self.o.matrix_world = tr((3.05, -0.12, 0.14)) if on else FAR


# ---------------------------------------------------------------- the bedroom
RX0, RX1, RY0, RY1, RH = -1.25, 2.30, -2.30, 2.40, 2.62
WIN = (1.02, 1.84, 0.98, 2.06)                                  # the window in the back wall: x0, x1, z0, z1
CLO = (0.25, 1.05, 2.06)                                        # the closet in the wall opposite: x0, x1, height
DOR = (-0.55, 0.31, 2.06)                                       # the door in the right wall: y0, y1, height
STO = (0.80, 1.97)                                              # the stool


def cover(x, y, full=1.0):
    """The quilt over a girl of nine who is propped up on two pillows, her feet at the bottom."""
    prof = np.interp(y, (0.18, 0.36, 0.46, 0.56, 0.80, 1.05, 1.20, 1.30, 1.40, 1.60), (0.0, 0.0, 0.110, 0.140, 0.125, 0.160, 0.215, 0.255, 0.305, 0.390))
    k = np.clip(1.40 - (np.abs(x - KIDX) - 0.125) / 0.15, 0, 1)
    return 0.575 + 0.006 * np.sin(9 * x + 4 * y) + full * prof * k * k * (3 - 2 * k)


class Bed(MU.Bed):
    """White iron, brass knobs; everything hangs on self.root, so the whole of it goes up and down. put(z, full, top)."""

    def __init__(self, m):
        super().__init__(dict(m, mu_iron=m["bi_enam"], mu_brass=m["bi_brass"], mu_sheet=m["bi_sheet"]))
        self.q.data.attributes["sq"].data.foreach_set("vector", np.stack([self.u * 9.0 + 0.5, self.v * 11.0 + 0.5, 0 * self.u], 2).astype(np.float32).ravel())
        for o in fam(self.root):                                # the foot end is low: nothing hides the dog
            for v in (o.data.vertices if o.type == "MESH" else ()):
                if o.name.startswith(("mu_iron", "mu_bknob")) and abs(v.co.y - 0.150) < 0.06 and v.co.z > 0.40:
                    v.co.z = 0.40 + (v.co.z - 0.40) * 0.40 if o.name.startswith("mu_iron") else v.co.z - 0.276
            if o.type == "CURVE" and o.name.startswith("mu_iron"):
                for sp in o.data.splines:
                    for q in (sp.points if sp.type != "BEZIER" else sp.bezier_points):
                        if abs(q.co.y - 0.150) < 0.06 and q.co.z > 0.40:
                            q.co.z = 0.40 + (q.co.z - 0.40) * 0.40
        self.q.data.materials[0] = m["bi_quilt"]
        bx("bi_slats", (0, 1.19, 0.386), (0.94, 1.98, 0.012), m["bi_floorx"], self.root, 0.0)
        for s in (-1, 1):
            for y in (2.225, 0.150):
                lathe("bi_cast", [(0.0001, -0.002), (0.021, -0.002), (0.024, 0.006), (0.024, 0.022), (0.017, 0.030), (0.0155, 0.034)], m["bi_brass"], self.root, (s * 0.50, y, 0.0), 24)
        self.pil[0].matrix_local = tr((0.02, 1.985, 0.745)) @ rot(0.86, 4, "X") @ Matrix.Diagonal((0.385, 0.25, 0.085, 1))
        self.pil[1].matrix_local = tr((0.05, 1.860, 0.740)) @ rot(0.62, 4, "X") @ Matrix.Diagonal((0.350, 0.24, 0.080, 1))
        self.all = [o for o in fam(self.root) if o.type in ("MESH", "CURVE")]
        self.key = None

    def put(self, z=0.0, full=1.0, top=1.40, tilt=0.0):
        self.root.location = (0, 0, z)
        self.root.rotation_euler = (tilt, 0, 0)
        if self.key != (full, top):
            was, MU.bedcloth = MU.bedcloth, cover
            try:
                self.set(True, full, top, 0.0)
            finally:
                MU.bedcloth = was
            self.key = (full, top)
        else:
            show(self.all, True)

    def off(self):
        show(self.all, False)


def knob_(m, par, x, z, d=0.036, sides=(-1, 1)):
    for sg in sides:
        o = lathe("bi_knob", [(0.0001, 0.062), (0.018, 0.060), (0.026, 0.048), (0.026, 0.038), (0.016, 0.026), (0.010, 0.018), (0.010, 0.006), (0.024, 0.004), (0.026, 0.0)], m["bi_brass"], par, (0, 0, 0), 30)
        o.matrix_local = tr((x, sg * d / 2, z)) @ rot(-sg * -PI / 2, 4, "X")


def door_(par, m, key, w, h, name="bi_door", d=0.036):
    bx(name, (w / 2, 0, h / 2), (w, d, h), m[key], par, 0.002)
    for z0, z1 in ((0.17, 0.86), (1.02, h - 0.15)):
        a = (w - 0.24, z1 - z0)
        for sg in (-1, 1):
            for i, (px, pz, sx, sz) in enumerate(((w / 2, z0, a[0], 0.026), (w / 2, z1, a[0], 0.026), (w / 2 - a[0] / 2, (z0 + z1) / 2, 0.026, a[1]), (w / 2 + a[0] / 2, (z0 + z1) / 2, 0.026, a[1]))):
                bx(name + "_p", (px, sg * (d / 2 + 0.003 + 0.0012 * (i > 1)), pz), (sx + 0.02, 0.012, sz), m[key], par, 0.004)
    knob_(m, par, w - 0.065, 0.955, d)


class Room:
    """Hers. set(on). .clo, .dor: the hinges (rotation_euler.z); .bolt; the lamp shade material bi_shadek."""

    def __init__(self, m):
        e = self.e = H.empty("bi_room")
        w, tk = m["bi_wall"], 0.14
        bx("bi_floor", ((RX0 + RX1) / 2, (RY0 + RY1) / 2, -0.03), (RX1 - RX0 + 0.4, RY1 - RY0 + 0.4, 0.06), m["bi_floor"], e, 0.0)
        bx("bi_ceil", ((RX0 + RX1) / 2, (RY0 + RY1) / 2, RH + 0.05), (RX1 - RX0 + 0.4, RY1 - RY0 + 0.4, 0.1), m["bi_ceil"], e, 0.0)
        x0, x1, z0, z1 = WIN
        for a, b, c, d in ((RX0, x0, 0, RH), (x1, RX1, 0, RH), (x0, x1, 0, z0), (x0, x1, z1, RH)):
            bx("bi_wb", ((a + b) / 2, RY1 + tk / 2, (c + d) / 2), (b - a, tk, d - c), w, e, 0.0)
        bx("bi_wl", (RX0 - tk / 2, (RY0 + RY1) / 2, RH / 2), (tk, RY1 - RY0 + 0.3, RH), w, e, 0.0)
        y0, y1, h = DOR
        for a, b, c, d in ((RY0 - 0.14, y0, 0, RH), (y1, RY1 + 0.14, 0, RH), (y0, y1, h, RH)):
            bx("bi_wr", (RX1 + tk / 2, (a + b) / 2, (c + d) / 2), (tk, b - a, d - c), w, e, 0.0)
        x0, x1, h = CLO
        for a, b, c, d in ((RX0, x0, 0, RH), (x1, RX1, 0, RH), (x0, x1, h, RH)):
            bx("bi_wf", ((a + b) / 2, RY0 - tk / 2, (c + d) / 2), (b - a, tk, d - c), w, e, 0.0)
        for a, b in (((RX0 + RX1) / 2, RY1 - 0.010), ):         # skirting
            bx("bi_sk", (a, b, 0.06), (RX1 - RX0, 0.020, 0.12), m["bi_trim"], e, 0.003)
        bx("bi_sk", (RX0 + 0.010, (RY0 + RY1) / 2, 0.06), (0.020, RY1 - RY0, 0.12), m["bi_trim"], e, 0.003)
        for a, b in ((RY0, DOR[0] - 0.09), (DOR[1] + 0.09, RY1)):
            bx("bi_sk", (RX1 - 0.010, (a + b) / 2, 0.06), (0.020, b - a, 0.12), m["bi_trim"], e, 0.003)
        for a, b in ((RX0, CLO[0] - 0.09), (CLO[1] + 0.09, RX1)):
            bx("bi_sk", ((a + b) / 2, RY0 + 0.010, 0.06), (b - a, 0.020, 0.12), m["bi_trim"], e, 0.003)
        # the window: frame, bars, the night behind it, two curtains
        x0, x1, z0, z1 = WIN
        for c, s_ in ((((x0 + x1) / 2, RY1 - 0.005, z0 - 0.02), (x1 - x0 + 0.16, 0.11, 0.04)), (((x0 + x1) / 2, RY1 - 0.012, z1 + 0.03), (x1 - x0 + 0.14, 0.03, 0.07)), ((x0 - 0.03, RY1 - 0.011, (z0 + z1) / 2), (0.06, 0.028, z1 - z0)), ((x1 + 0.03, RY1 - 0.011, (z0 + z1) / 2), (0.06, 0.028, z1 - z0)),
                      (((x0 + x1) / 2, RY1 + 0.06, (z0 + z1) / 2), (0.026, 0.030, z1 - z0)), (((x0 + x1) / 2, RY1 + 0.062, (z0 + z1) / 2 + 0.06), (x1 - x0, 0.030, 0.030))):
            bx("bi_wf_", c, s_, m["bi_trim"], e, 0.003)
        bx("bi_rod", ((x0 + x1) / 2, RY1 - 0.085, z1 + 0.135), (x1 - x0 + 0.42, 0.016, 0.016), m["bi_brass"], e, 0.004)
        BL.curtain("bi_cu", x0 - 0.20, x0 + 0.12, RY1 - 0.085, z0 - 0.30, z1 + 0.13, m["bi_curt"], e)
        BL.curtain("bi_cu", x1 - 0.12, x1 + 0.20, RY1 - 0.085, z0 - 0.30, z1 + 0.13, m["bi_curt"], e)
        # door frames
        for a in (CLO[0] - 0.045, CLO[1] + 0.045):
            bx("bi_fr", (a, RY0 + 0.012, CLO[2] / 2), (0.09, 0.026, CLO[2]), m["bi_trim"], e, 0.004)
        bx("bi_fr", ((CLO[0] + CLO[1]) / 2, RY0 + 0.013, CLO[2] + 0.045), (CLO[1] - CLO[0] + 0.20, 0.030, 0.09), m["bi_trim"], e, 0.004)
        for a in (DOR[0] - 0.045, DOR[1] + 0.045):
            bx("bi_fr", (RX1 - 0.012, a, DOR[2] / 2), (0.026, 0.09, DOR[2]), m["bi_trim"], e, 0.004)
        bx("bi_fr", (RX1 - 0.013, (DOR[0] + DOR[1]) / 2, DOR[2] + 0.045), (0.030, DOR[1] - DOR[0] + 0.20, 0.09), m["bi_trim"], e, 0.004)
        # inside the closet: black walls, a rail, three dresses, boxes
        x0, x1 = CLO[0] - 0.35, CLO[1] + 0.35
        for c, s_ in ((((x0 + x1) / 2, RY0 - 1.00, 1.2), (x1 - x0, 0.04, 2.4)), ((x0, RY0 - 0.57, 1.2), (0.04, 0.88, 2.4)), ((x1, RY0 - 0.57, 1.2), (0.04, 0.88, 2.4)), (((x0 + x1) / 2, RY0 - 0.57, 2.30), (x1 - x0, 0.88, 0.04)), (((x0 + x1) / 2, RY0 - 0.57, -0.01), (x1 - x0, 0.88, 0.03))):
            bx("bi_cin", c, s_, m["bi_black"], e, 0.0)
        self.clo = H.empty("bi_cloh", e)
        self.clo.location = (CLO[0] + 0.006, RY0 - 0.020, 0.012)
        door_(self.clo, m, "bi_trim", CLO[1] - CLO[0] - 0.012, CLO[2] - 0.020, "bi_cdoor")
        self.dor = H.empty("bi_dorh", e)
        self.dor.location = (RX1 + 0.022, DOR[1] - 0.006, 0.030)
        self.dor.rotation_euler.z = -PI / 2
        door_(self.dor, m, "bi_trim", DOR[1] - DOR[0] - 0.012, DOR[2] - 0.038, "bi_hdoor")
        # the bolt on the inside of the hall door
        self.bolt = H.empty("bi_bolt", self.dor)
        w_ = DOR[1] - DOR[0] - 0.012
        for x in (w_ - 0.150, w_ - 0.060):
            bx("bi_bk", (x, -0.039, 1.16), (0.022, 0.044, 0.046), m["bi_brass"], self.dor, 0.003)
        D.tube("bi_br", [V3((w_ - 0.185, -0.053, 1.16)), V3((w_ + 0.026, -0.053, 1.16))], 0.0072, m["bi_brass"], self.bolt)
        D.tube("bi_bh", [V3((w_ - 0.078, -0.053, 1.16)), V3((w_ - 0.078, -0.084, 1.148))], 0.0058, m["bi_brass"], self.bolt)
        SA.BY_ball("bi_bn", 0.0100, m["bi_brass"], self.bolt, 20, 14).location = (w_ - 0.078, -0.087, 1.147)
        bx("bi_bc", (RX1 - 0.034, DOR[0] - 0.024, 1.190), (0.034, 0.024, 0.050), m["bi_brass"], e, 0.003)
        # a round braided rug with four old dents where the bed used to stand
        self.rug = E.solid("bi_rug", *_rug(), m["bi_rug"], e)
        # the small table: a lamp like a moon, a glass of water, a book
        t = self.tab = (-0.86, 2.02)
        lathe("bi_tt", [(0.0001, 0.60), (0.215, 0.60), (0.222, 0.592), (0.215, 0.578), (0.04, 0.572), (0.026, 0.50), (0.034, 0.36), (0.024, 0.20), (0.05, 0.05), (0.15, 0.016), (0.155, 0.0)], m["bi_trim"], e, (*t, 0), 48)
        lathe("bi_lb", [(0.0001, 0.0), (0.060, 0.0), (0.064, 0.008), (0.050, 0.018), (0.018, 0.030), (0.014, 0.060)], m["bi_brass"], e, (t[0], t[1], 0.602), 36)
        self.lampb = SA.BY_ball("bi_moonl", 0.098, m["bi_shade"], e, 48, 32)
        self.lampb.location = (t[0], t[1], 0.752)
        BS.glass_(m, e, (t[0] + 0.145, t[1] - 0.080, 0.602))
        # pictures on the wall, one of them of two dogs
        self.pics = []
        for i, (x, z, w_, h_, key) in enumerate(((-0.62, 1.66, 0.34, 0.44, "bi_draw"), (0.42, 1.92, 0.40, 0.30, "bi_moonp"))):
            p = H.empty("bi_pic", e)
            p.location = (x, RY1 - 0.016, z + h_ / 2)
            for (cx, cz, sx, sz) in ((0, 0, w_ + 0.036, 0.018), (0, -h_, w_ + 0.036, 0.018), (-w_ / 2 - 0.009, -h_ / 2, 0.018, h_), (w_ / 2 + 0.009, -h_ / 2, 0.018, h_)):
                bx("bi_pf", (cx, 0, cz), (sx, 0.022, sz), m["bi_frame"], p, 0.003)
            VD.leaflet("bi_pp", [(-w_ / 2, -0.004, -h_), (w_ / 2, -0.004, -h_), (w_ / 2, -0.004, 0), (-w_ / 2, -0.004, 0)], [(0, 0), (1, 0), (1, 1), (0, 1)], m[key], p)
            self.pics.append(p)
        # a shelf over the closet side, a chest of toys, blocks
        bx("bi_shelf", (RX0 + 0.13, 0.20, 1.42), (0.24, 1.10, 0.026), m["bi_trim"], e, 0.004)
        r = random.Random(4)
        y = -0.30
        while y < 0.30:
            d_, h_ = r.uniform(0.020, 0.045), r.uniform(0.17, 0.25)
            bx("bi_book", (RX0 + 0.115, y + d_ / 2, 1.433 + h_ / 2), (0.15, d_ - 0.002, h_), m[r.choice(("bi_b1", "bi_b2", "bi_b3", "bi_b4"))], e, 0.002)
            y += d_
        SA.BY_ball("bi_globe", 0.085, m["bi_b2"], e, 40, 28).location = (RX0 + 0.13, 0.56, 1.545)
        lathe("bi_globef", [(0.0001, 0.0), (0.05, 0.0), (0.052, 0.008), (0.012, 0.016), (0.010, 0.03)], m["bi_brass"], e, (RX0 + 0.13, 0.56, 1.433), 30)
        # the step she needs to get into bed
        s = self.stool = H.empty("bi_stool", e)
        s.location = (STO[0], STO[1], 0)
        bx("bi_st", (0, 0, 0.215), (0.36, 0.26, 0.030), m["bi_paint"], s, 0.008)
        for x in (-0.14, 0.14):
            for y in (-0.09, 0.09):
                bx("bi_sl", (x, y, 0.10), (0.032, 0.032, 0.20), m["bi_paint"], s, 0.004)
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = True

    def set(self, on=False):
        if on != self.v:
            show(self.all, on)
            self.v = on


def _rug():
    """Round, braided, 1.5 m across, under the foot half of the bed and out to the side; dents under the brass feet."""
    nr, na = 60, 120
    vs = []
    for j in range(nr):
        r = 0.02 + 0.98 * j / (nr - 1)
        for i in range(na):
            a = 2 * PI * i / na
            x, y = 0.62 + 1.02 * r * C(a), 0.30 + 0.92 * r * S(a)
            z = 0.012 + 0.0035 * abs(S(r * 46)) - 0.010 * max(0, (r - 0.97) / 0.03)
            d = math.hypot(x - 0.50, y - 0.15)
            z -= 0.0105 * math.exp(-(d / 0.026) ** 4)
            z += 0.0040 * math.exp(-((d - 0.040) / 0.012) ** 2)
            vs.append((x, y, z))
    F = [(j * na + i, (j + 1) * na + i, (j + 1) * na + (i + 1) % na, j * na + (i + 1) % na) for j in range(nr - 1) for i in range(na)]
    return vs, [q[::-1] for q in F]


# ---------------------------------------------------------------- the hall and the kitchen
class Hall:
    """A long hall. Her door is at its end (y = 0, seen from -Y), pictures on both sides, a runner, a lamp. .pics swing, .dor the hinge."""
    W, L = 0.62, 5.2

    def __init__(self, m):
        e = self.e = H.empty("bi_hall")
        e.location.x = HX
        W, L = self.W, self.L
        bx("bi_hf", (0, -L / 2 + 0.6, -0.03), (2 * W + 0.3, L + 2.6, 0.06), m["bi_floory"], e, 0.0)
        bx("bi_hc", (0, -L / 2 + 0.6, 2.50), (2 * W + 0.3, L + 2.6, 0.1), m["bi_ceil"], e, 0.0)
        for s in (-1, 1):
            bx("bi_hw", (s * (W + 0.06), -L / 2, 1.25), (0.12, L, 2.5), m["bi_wall2"], e, 0.0)
            bx("bi_hs", (s * (W - 0.008), -L / 2, 0.06), (0.016, L, 0.12), m["bi_trim"], e, 0.002)
            bx("bi_hr", (s * (W - 0.008), -L / 2, 0.92), (0.018, L, 0.05), m["bi_trim"], e, 0.002)
        for a, b, c, d in ((-W, -0.43, 0, 2.5), (0.43, W, 0, 2.5), (-0.43, 0.43, 2.06, 2.5)):
            bx("bi_he", ((a + b) / 2, 0.07, (c + d) / 2), (b - a, 0.14, d - c), m["bi_wall2"], e, 0.0)
        for s in (-1, 1):
            bx("bi_hfr", (s * 0.475, -0.012, 1.03), (0.09, 0.026, 2.06), m["bi_trim"], e, 0.004)
        bx("bi_hfr", (0, -0.013, 2.105), (1.04, 0.030, 0.09), m["bi_trim"], e, 0.004)
        for x0, x1, y in ((-1.4, 1.4, 1.6),):                   # what one sees of her room behind it
            bx("bi_hb", (0, y, 1.25), (2.8, 0.1, 2.5), m["bi_wall"], e, 0.0)
        self.dor = H.empty("bi_hdh", e)
        self.dor.location = (-0.424, 0.030, 0.018)
        door_(self.dor, m, "bi_trim", 0.848, 2.03, "bi_hdoo")
        rows = [[(x, y, 0.008 + 0.0012 * S(y * 60)) for x in np.linspace(-0.36, 0.36, 12)] for y in np.linspace(-L + 0.3, -0.25, 160)]
        self.runner = SA.gridfast("bi_run", *[np.array([[p[i] for p in q] for q in rows]) for i in range(3)], m["bi_runner"], None)
        self.runner.parent = e
        self.pics = []
        r = random.Random(8)
        for s in (-1, 1):
            for i in range(5):
                y, w_, h_ = -0.62 - 0.82 * i, r.uniform(0.24, 0.34), r.uniform(0.28, 0.40)
                p = H.empty("bi_hp", e)
                p.location = (s * (W - 0.012), y, 1.66 + r.uniform(-0.05, 0.05) + h_ / 2)
                p.rotation_euler = (0, 0, -s * PI / 2)
                for (cx, cz, sx, sz) in ((0, 0, w_ + 0.036, 0.020), (0, -h_, w_ + 0.036, 0.020), (-w_ / 2 - 0.010, -h_ / 2, 0.020, h_), (w_ / 2 + 0.010, -h_ / 2, 0.020, h_)):
                    bx("bi_hpf", (cx, 0, cz), (sx, 0.022, sz), m["bi_frame"], p, 0.003)
                bx("bi_hpp", (0, 0.004, -h_ / 2), (w_, 0.006, h_), m[r.choice(("bi_b1", "bi_b2", "bi_b3", "bi_b4", "bi_sheet"))], p, 0.0)
                self.pics.append(p)
        self.lamp = H.empty("bi_hl", e)
        self.lamp.location = (0, -1.9, 2.45)
        D.tube("bi_hlc", [V3((0, 0, 0)), V3((0, 0, -0.26))], 0.004, m["bi_brass"], self.lamp)
        q = SA.BY_ball("bi_hlb", 0.095, m["bi_hshade"], self.lamp, 40, 28)
        q.location = (0, 0, -0.34)
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = True

    def set(self, on=False):
        if on != self.v:
            show(self.all, on)
            self.v = on


class Kitchen:
    """Morning: a counter, a window, a sack as big as a man, and a tub that has been licked clean."""

    def __init__(self, m):
        e = self.e = H.empty("bi_kit")
        e.location.x = KX
        Q.plane("bi_kf", -2.6, 2.6, -3.2, 1.6, 0.0, m["bi_check"], 2, 2, e)
        bx("bi_kw", (0, 1.66, 1.35), (5.2, 0.12, 2.7), m["bi_kwall"], e, 0.0)
        bx("bi_kce", (0, -0.8, 2.75), (5.4, 5.1, 0.1), m["bi_ceil"], e, 0.0)
        for s in (-1, 1):
            bx("bi_ks", (s * 2.6, -0.8, 1.35), (0.12, 4.9, 2.7), m["bi_kwall"], e, 0.0)
        for i in range(5):                                      # cupboards
            x = -2.0 + 0.62 * i
            bx("bi_kc", (x, 1.31, 0.45), (0.60, 0.56, 0.86), m["bi_kcup"], e, 0.006)
            bx("bi_kd", (x, 1.022, 0.45), (0.52, 0.018, 0.72), m["bi_kcup"], e, 0.006)
            SA.BY_ball("bi_kk", 0.014, m["bi_brass"], e, 16, 12).location = (x + 0.20, 1.000, 0.70)
            if i != 3:
                bx("bi_kc", (x, 1.42, 1.90), (0.60, 0.34, 0.66), m["bi_kcup"], e, 0.006)
                SA.BY_ball("bi_kk", 0.014, m["bi_brass"], e, 16, 12).location = (x + 0.20, 1.236, 1.68)
        bx("bi_kt", (-0.76, 1.30, 0.905), (3.14, 0.62, 0.040), m["bi_ktop"], e, 0.006)
        # a fridge, a window over the sink with the morning in it
        bx("bi_fr1", (1.55, 1.22, 0.92), (0.74, 0.70, 1.80), m["bi_fridge"], e, 0.05)
        bx("bi_fr2", (1.55, 0.862, 1.24), (0.70, 0.020, 0.006), m["bi_black"], e, 0.0)
        bx("bi_fr3", (1.28, 0.845, 1.42), (0.024, 0.034, 0.26), m["bi_steel"], e, 0.008)
        bx("bi_kwf", (-0.14, 1.592, 1.62), (0.62, 0.030, 0.78), m["bi_trim"], e, 0.006)
        bx("bi_kwn", (-0.14, 1.574, 1.62), (0.52, 0.004, 0.68), m["bi_morn"], e, 0.0)
        for c, s_ in (((-0.14, 1.568, 1.62), (0.020, 0.020, 0.68)), ((-0.14, 1.567, 1.66), (0.52, 0.020, 0.020))):
            bx("bi_kwb", c, s_, m["bi_trim"], e, 0.002)
        # the sack
        s = self.sack = H.empty("bi_sack", e)
        rows = []
        for z in np.linspace(0, 1, 40):
            a, b = 0.265 * (1 - 0.10 * abs(z - 0.45) * 2) * (1 - 0.42 * max(0, (z - 0.86) / 0.14) ** 2 * 0), 0.150 * (1 - max(0, (z - 0.72) / 0.28) ** 1.6 * 0.94)
            row = []
            for i in range(56):
                q = 2 * PI * i / 56
                n = 3.2
                x = math.copysign(abs(C(q)) ** (2 / n), C(q)) * a * (1 + 0.03 * S(9 * z + 3 * q))
                y = math.copysign(abs(S(q)) ** (2 / n), S(q)) * b * (1 + 0.05 * S(7 * z + 2 * q))
                row.append((x, y, z * 0.98 + 0.006 * S(5 * q) * z))
            rows.append(row)
        D.loft("bi_sackm", rows, m["bi_paper"], s, cap=True)
        P = [[(x, -0.158 - 0.004 * S(PI * (x + 0.19) / 0.38) + 0.03 * max(0, z - 0.66), z) for x in np.linspace(-0.19, 0.19, 8)] for z in np.linspace(0.26, 0.76, 10)]
        BL.sheet("bi_label", P, [[(u, v) for u in np.linspace(0, 1, 8)] for v in np.linspace(0, 1, 10)], m["bi_label"], s)
        # two bowls: his, and a tin tub
        lathe("bi_bowl", [(0.0001, 0.010), (0.062, 0.010), (0.074, 0.018), (0.084, 0.052), (0.090, 0.054), (0.094, 0.050), (0.088, 0.004), (0.084, 0.0), (0.0001, 0.0)], m["bz_ball"], e, (-0.62, -0.30, 0), 60)
        lathe("bi_tub", [(0.0001, 0.012), (0.250, 0.012), (0.268, 0.030), (0.312, 0.275), (0.320, 0.282), (0.328, 0.276), (0.284, 0.018), (0.272, 0.0), (0.0001, 0.0)], m["bi_enam"], e, (0.30, -0.42, 0), 90)
        SA.BY_ring("bi_tubr", 0.322, 0.0085, m["bi_blue"], e, 96, 14).location = (0.30, -0.42, 0.278)
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = True

    def set(self, on=False):
        if on != self.v:
            show(self.all, on)
            self.v = on


# ---------------------------------------------------------------- the people
PYJ = ((1.296, 0.062, 0.056), (1.284, 0.094, 0.078), (1.256, 0.126, 0.096), (1.205, 0.150, 0.114), (1.120, 0.158, 0.126), (1.000, 0.162, 0.132), (0.880, 0.170, 0.140), (0.770, 0.180, 0.150), (0.700, 0.186, 0.156))


def me_(m, k=0.80):
    """Me: nine, two puffs, pyjamas the colour of egg yolk with small moons."""
    p = VI._kid(m, "me88", k, "bz_sk2", "bz_hd2", "bz_nl2", "bz_iris", "bz_hair2", "bi_pyj", "bi_sock", "bi_pyj", True)
    VI._dress(p, m, "bi_pyj", PYJ, "bi_pyjd", 0.03, 0.0, 0.94)
    g, zs = p.g.root, p.g.zs
    co = lathe("me88_coll", [(0.064, -0.022), (0.086, -0.030), (0.098, -0.022), (0.092, 0.000), (0.080, 0.016), (0.070, 0.016)], m["bi_pyjd"], g, (0, 0.002, zs + 0.002), 60, False)
    co.scale = (1.06, 1.0, 1.0)
    for z in (1.21, 1.12, 1.03, 0.94, 0.85):                    # buttons
        q = SA.BY_ball("me88_but", 0.0085, m["bi_trim"], g, 18, 12)
        q.location, q.scale = VI._round(PYJ, 0.0, z) * 1.02, (1, 0.45, 1)
    for s in (-1, 1):                                           # something red round the puffs
        SA.BY_ring("me88_tie", 0.024, 0.0085, m["bz_ball"], p.h.head, 30, 12).matrix_local = tr((s * 0.062, 0.030, 0.072)) @ rot(s * 0.95, 4, "Y")
    return p


def mom_(m):
    f = {k: v for k, v in FU.mats().items() if k.startswith("fu_") or k not in m}
    f.update(m)
    return FU.Mama(dict(f, fu_wool=m["bi_mom"], fu_skin=m["bz_sk2"], fu_hand=m["bz_hd2"], fu_nail=m["bz_nl2"], fu_hair=m["bz_hair2"], fu_iris=m["bz_iris"]))


def sleeve(m, name, s):
    """My arm from my side: yolk-yellow pyjamas."""
    import wadi as WD
    return WD.Sleeve(name, dict(m, boyskin=m["bz_hd2"], nnail=m["bz_nl2"], pyj=m["bi_pyj"], pyja=m["bi_pyj"], band_=m["bi_pyjd"]), s)


class Paws:
    """What stands on the other side of the door: only two broad feet."""

    def __init__(self, m):
        self.o = []
        for i in (0, 1):
            o = bpy.data.objects.new("bi_bigpaw", pelt("bi_bigpaw", [((0, 0, 0.055), (0.105, 0.120, 0.075)), ((0, 0, 0.22), (0.080, 0.085, 0.20))], 6000, m["bi_furd"], lambda P, N: 0.050, lambda P, N: np.array((0, 0.0, -1.0)), lambda P, N: SLATE * np.ones((len(P), 1)), 151, 0.45, 0.6, 0.0026))
            bpy.context.scene.collection.objects.link(o)
            self.o.append(o)
        self.set()

    def set(self, spots=()):
        for i, o in enumerate(self.o):
            o.matrix_world = tr(spots[i]) if i < len(spots) else FAR


def lie(p, z=0.0, face=None, nod=0.45, yaw=0.0, tilt=0.0, hands=(None, None), up=0.0, hint=(0.85, -0.30, -0.40)):
    """Me in bed, propped on two pillows, z: how high the bed is. up: sits up by that angle. The legs are under the quilt, where nobody misses them."""
    a = -1.15 + up
    M = p.stand(KIDX, 1.60 - 1.028 * S(-a), 0.0, z + 0.830 - 1.028 * C(a), nod=nod, head=yaw, tilt=tilt, hands=hands, hint=hint, lean=a, face=face)
    legs(p, False)
    return M


def legs(p, on):
    for q in p.g.legs:
        show([o for o in fam(q) if o.type in ("MESH", "CURVE")], on)


# ---------------------------------------------------------------- paper and cloth
def moons(name, a, b):
    """Cotton with small crescents."""
    m = D.mat(name, a, 0.95, tuple(q * 0.82 for q in a), 260, 0.25)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, L = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    src = p.inputs["Base Color"].links[0].from_socket if p.inputs["Base Color"].links else None
    tc, d1, d2, v1, v2 = N("TexCoord"), N("VectorMath"), N("VectorMath"), N("TexVoronoi"), N("TexVoronoi")
    for d, off in ((d1, (0, 0, 0)), (d2, (0.0055, 0.0, 0.0030))):
        d.operation = "ADD"
        d.inputs[1].default_value = off
        L(tc.outputs["Object"], d.inputs[0])
    for v, d in ((v1, d1), (v2, d2)):
        v.inputs["Scale"].default_value, v.inputs["Randomness"].default_value = 17.0, 0.55
        L(d.outputs[0], v.inputs["Vector"])
    a1, a2, mu, mx = N("Math"), N("Math"), N("Math"), N("MixRGB")
    a1.operation, a2.operation, mu.operation = "LESS_THAN", "GREATER_THAN", "MULTIPLY"
    a1.inputs[1].default_value, a2.inputs[1].default_value = 0.21, 0.20
    L(v1.outputs["Distance"], a1.inputs[0]), L(v2.outputs["Distance"], a2.inputs[0]), L(a1.outputs[0], mu.inputs[0]), L(a2.outputs[0], mu.inputs[1])
    L(mu.outputs[0], mx.inputs["Fac"])
    mx.inputs["Color1"].default_value, mx.inputs["Color2"].default_value = (*a, 1), (*b, 1)
    if src:
        L(src, mx.inputs["Color1"])
    L(mx.outputs[0], p.inputs["Base Color"])
    return m


def mats():
    m = GN.mats()
    n, g, met = D.mat, Q.gloss, BI._metal
    m["bi_fur"], m["bi_furd"] = GN.furmat("bi_fur", 0.25), GN.furmat("bi_furd", 0.10)
    m["bi_nose"] = g(n("bi_nose", (0.012, 0.010, 0.010), 0.25, (0.022, 0.018, 0.018), 300, 0.25), 0.22, 0.6)
    m["bi_eye"] = g(n("bi_eye", (0.020, 0.010, 0.006), 0.06), 0.05, 0.6)
    m["bi_pink"] = g(n("bi_pink", (0.520, 0.170, 0.170), 0.30, (0.430, 0.130, 0.135), 200, 0.15), 0.28, 0.5)
    t = m["bi_lick"] = g(n("bi_lick", (0.150, 0.215, 0.300), 0.22, (0.105, 0.155, 0.235), 420, 0.35), 0.16, 0.6)
    p = t.node_tree.nodes["Principled BSDF"]
    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.8, 0.06
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Radius"].default_value, p.inputs["Subsurface Scale"].default_value = 0.25, (0.4, 0.6, 1.0), 0.010
    w = m["bi_wet"] = bpy.data.materials.new("bi_wet")
    w.use_nodes = True
    p = w.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value, p.inputs["Alpha"].default_value = (0.045, 0.085, 0.130, 1), 0.04, 0.62
    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 1.0, 0.02
    m["bi_wall"], m["bi_wall2"] = VD.stripes("bi_wall", ((0.200, 0.255, 0.290), (0.225, 0.285, 0.320)), 0.16, "X", 0.05, 0.0, "Object"), n("bi_wall2", (0.330, 0.250, 0.165), 0.9, (0.300, 0.225, 0.148), 5, 0.08)
    m["bi_ceil"], m["bi_trim"] = n("bi_ceil", (0.480, 0.470, 0.440), 0.95), n("bi_trim", (0.560, 0.540, 0.490), 0.45, (0.520, 0.500, 0.452), 8, 0.05)
    m["bi_floor"], m["bi_floorx"], m["bi_floory"] = boards("bi_floor", (0.250, 0.140, 0.070), (0.150, 0.080, 0.040)), U._wood("bi_floorx", (0.250, 0.150, 0.080), (0.150, 0.085, 0.045), "x", 4.0, 0.2), boards("bi_floory", (0.235, 0.130, 0.064), (0.140, 0.074, 0.036))
    m["bi_enam"], m["bi_brass"] = g(n("bi_enam", (0.560, 0.555, 0.530), 0.35, (0.500, 0.495, 0.470), 30, 0.08), 0.28, 0.5), met(n("bi_brass", (0.620, 0.400, 0.140), 0.26, (0.480, 0.300, 0.100), 40, 0.08), 0.95)
    m["bi_sheet"] = n("bi_sheet", (0.560, 0.560, 0.545), 0.95, (0.500, 0.500, 0.490), 380, 0.2)
    m["bi_quilt"] = patch("bi_quilt", ((0.300, 0.052, 0.040), (0.480, 0.420, 0.320), (0.055, 0.110, 0.175), (0.420, 0.215, 0.050), (0.160, 0.215, 0.190)))
    m["bi_curt"] = n("bi_curt", (0.300, 0.070, 0.050), 0.95, (0.235, 0.052, 0.038), 300, 0.25)
    m["bi_black"] = n("bi_black", (0.006, 0.006, 0.007), 0.95)
    m["bi_rug"] = rings("bi_rug", ((0.330, 0.085, 0.055), (0.470, 0.400, 0.300), (0.070, 0.120, 0.160), (0.360, 0.200, 0.060)))
    m["bi_runner"] = VD.stripes("bi_runner", ((0.200, 0.035, 0.030), (0.260, 0.052, 0.040), (0.200, 0.035, 0.030), (0.360, 0.260, 0.130)), 0.18, "X", 0.4, 0.002, "Object")
    m["bi_shade"], m["bi_shadek"] = V.emit("bi_shade", (1.0, 0.60, 0.26), 2.2)
    m["bi_shadek"] = m["bi_shadek"].inputs["Emission Strength"]
    m["bi_hshade"], q = V.emit("bi_hshade", (1.0, 0.66, 0.32), 2.2)
    m["bi_hshadek"] = q.inputs["Emission Strength"]
    m["bi_frame"], m["bi_paint"] = n("bi_frame", (0.090, 0.050, 0.028), 0.5, (0.060, 0.034, 0.019), 14, 0.1), n("bi_paint", (0.060, 0.170, 0.190), 0.5, (0.050, 0.145, 0.165), 9, 0.08)
    for k, c in enumerate(((0.330, 0.060, 0.045), (0.060, 0.130, 0.190), (0.400, 0.260, 0.080), (0.100, 0.170, 0.110)), 1):
        m[f"bi_b{k}"] = n(f"bi_b{k}", c, 0.7, tuple(q * 0.82 for q in c), 30, 0.08)
    m["bi_pyj"], m["bi_pyjd"] = moons("bi_pyj", (0.560, 0.330, 0.050), (0.640, 0.600, 0.500)), n("bi_pyjd", (0.420, 0.225, 0.034), 0.95, (0.350, 0.185, 0.028), 300, 0.25)
    m["bi_mom"] = n("bi_mom", (0.300, 0.075, 0.060), 0.95, (0.250, 0.060, 0.048), 260, 0.4)
    m["bi_sock"] = n("bi_sock", (0.400, 0.380, 0.350), 0.95, (0.330, 0.312, 0.290), 260, 0.5)
    for key, file in (("bi_draw", "twodogs_draw.jpg"), ("bi_rules", "twodogs_rules.jpg"), ("bi_label", "twodogs_sack.jpg")):
        m[key] = VD.printed(key, file)[0]
    m["bi_moonp"] = n("bi_moonp", (0.045, 0.070, 0.130), 0.8, (0.160, 0.180, 0.190), 9, 0.0)
    m["bi_kwall"], m["bi_kcup"] = n("bi_kwall", (0.500, 0.440, 0.290), 0.9, (0.460, 0.405, 0.265), 4, 0.05), n("bi_kcup", (0.250, 0.340, 0.300), 0.5, (0.225, 0.310, 0.272), 6, 0.05)
    m["bi_ktop"], m["bi_fridge"], m["bi_steel"], m["bi_tin"] = U._wood("bi_ktop", (0.330, 0.200, 0.105), (0.225, 0.130, 0.066), "x", 5.0, 0.2), g(n("bi_fridge", (0.520, 0.500, 0.450), 0.3), 0.25, 0.5), met(n("bi_steel", (0.55, 0.55, 0.56), 0.25), 0.95), met(n("bi_tin", (0.480, 0.490, 0.500), 0.34, (0.400, 0.410, 0.425), 24, 0.10), 0.92)
    m["bi_blue"] = Q.gloss(n("bi_blue", (0.040, 0.085, 0.190), 0.3), 0.25, 0.5)
    m["bi_tape"] = n("bi_tape", (0.520, 0.470, 0.330), 0.6)
    m["bi_gap"], q = V.emit("bi_gap", (1.0, 0.70, 0.36), 0.0)
    m["bi_gapk"] = q.inputs["Emission Strength"]
    w = m["bi_slime"] = bpy.data.materials.new("bi_slime")
    w.use_nodes = True
    p = w.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value, p.inputs["Alpha"].default_value = (0.070, 0.150, 0.230, 1), 0.03, 0.17
    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 1.0, 0.02
    m["bi_check"] = Q.tiles("bi_check", (0.420, 0.390, 0.330), (0.200, 0.180, 0.150), 0.30, 0.25)
    m["bi_paper"] = n("bi_paper", (0.360, 0.245, 0.140), 0.9, (0.300, 0.202, 0.114), 14, 0.3)
    m["bi_morn"], q = V.emit("bi_morn", (0.86, 0.93, 1.0), 2.0)
    m["bi_mornk"] = q.inputs["Emission Strength"]
    return m


def boards(name, a, b, w=0.135):
    """A floor of long boards along Y with dark joints."""
    m = U._wood(name, a, b, "y", 3.2, 0.18)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, L = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, br, mx = N("TexCoord"), N("TexBrick"), N("MixRGB")
    mp = N("Mapping")
    mp.inputs["Rotation"].default_value = (0, 0, PI / 2)
    L(tc.outputs["Object"], mp.inputs[0]), L(mp.outputs[0], br.inputs["Vector"])
    br.inputs["Scale"].default_value, br.inputs["Mortar Size"].default_value, br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = 1.0, 0.0022, 1.35, w
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (1.12, 1.12, 1.12, 1), (0.74, 0.74, 0.74, 1), (0.10, 0.10, 0.10, 1)
    mx.blend_type, mx.inputs["Fac"].default_value = "MULTIPLY", 1.0
    src = p.inputs["Base Color"].links[0].from_socket
    L(src, mx.inputs["Color1"]), L(br.outputs["Color"], mx.inputs["Color2"]), L(mx.outputs[0], p.inputs["Base Color"])
    return Q.gloss(m, 0.42, 0.4)


def patch(name, cols):
    """The patchwork of her quilt."""
    m = BZ.quilt()
    m.name = name
    for nd in m.node_tree.nodes:
        if nd.type == "VALTORGB":
            for el, c in zip(nd.color_ramp.elements, cols):
                el.color = (*c, 1)
    return m


def rings(name, cols):
    """Braided wool in rings."""
    m = D.mat(name, cols[0], 0.95, tuple(q * 0.7 for q in cols[0]), 180, 0.6)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, L = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, mp, ln, ml, fr, rp = N("TexCoord"), N("Mapping"), N("VectorMath"), N("Math"), N("Math"), N("ValToRGB")
    mp.inputs["Location"].default_value, mp.inputs["Scale"].default_value = (-0.62 / 1.02, -0.30 / 0.92, 0), (1 / 1.02, 1 / 0.92, 0)
    ln.operation, ml.operation, fr.operation = "LENGTH", "MULTIPLY", "FRACT"
    ml.inputs[1].default_value = 3.0
    L(tc.outputs["Object"], mp.inputs[0]), L(mp.outputs[0], ln.inputs[0]), L(ln.outputs["Value"], ml.inputs[0]), L(ml.outputs[0], fr.inputs[0]), L(fr.outputs[0], rp.inputs[0])
    rp.color_ramp.interpolation = "CONSTANT"
    e = rp.color_ramp.elements
    for k, c in enumerate(cols):
        el = e[k] if k < 2 else e.new(k / len(cols))
        el.position, el.color = k / len(cols), (*c, 1)
    mx, no = N("MixRGB"), N("TexNoise")
    no.inputs["Scale"].default_value = 90
    mx.blend_type, mx.inputs["Fac"].default_value = "MULTIPLY", 0.6
    L(tc.outputs["Object"], no.inputs["Vector"]), L(rp.outputs[0], mx.inputs["Color1"]), L(no.outputs["Fac"], mx.inputs["Color2"]), L(mx.outputs[0], p.inputs["Base Color"])
    return m

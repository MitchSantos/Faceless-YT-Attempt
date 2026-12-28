"""EP106: a hill above a small town, a fire, a hut on wheels, the town's sheep, and Kevin; and a dog that nobody owns.
The hilltop is the origin; the ridge (where it stands the first night) lies towards +Y, the town deep down towards -Y. Metres.
Pink is one flower. Whoever wears it is the same animal."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import barbe as A
import bazyl as BA
import bengal as B
import birch as BI
import biscuit as BC
import breizh as BZ
import canot as CN
import detail as D
import dresser as DR
import eire as E
import ginkgo as GK
import gogae as GO
import gott as GT
import gumnut as GN
import hag as H
import hunan as HU
import lea as LE
import marche as MC
import qilou as QL
import rails as RA
import salar as SA
import skogs as SK
import souris as RI
import station as Q
import tangren as TG
import varde as VD
import village as V
import vitrine as VI
import umi as U
import wheat as W
import wolf as WF

PI, S, C = math.pi, math.sin, math.cos
G2 = PI / 2
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, place = GT.fam, GT.show, A.bx, A.lathe, A.ease, RI.place
FAR = tr((0, 0, -300))
CB = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))     # the wolf's own frame (forward +X) to ours (forward -Y)


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- materials
def mats():
    m = LE.mats()
    n, g = D.mat, Q.gloss
    m["fo_wool"], m["fo_hair"] = GN.tonemat("fo_wool", 0.92, 0.08, 0.10), GN.tonemat("fo_hair", 0.62, 0.25)
    m["fo_hoof"] = g(n("fo_hoof", (0.030, 0.026, 0.024), 0.6), 0.45, 0.4)
    m["fo_ball"] = g(n("fo_ball", (0.760, 0.740, 0.690), 0.2), 0.07, 0.6)
    m["fo_amber"] = g(n("fo_amber", (0.420, 0.250, 0.050), 0.2, (0.300, 0.160, 0.030), 60, 0.0), 0.06, 0.7)
    m["fo_pupil"] = g(n("fo_pupil", (0.004, 0.004, 0.005), 0.15), 0.05, 0.7)
    m["fo_tooth"] = g(n("fo_tooth", (0.640, 0.560, 0.380), 0.4, (0.520, 0.430, 0.270), 60, 0.05), 0.25, 0.5)
    m["fo_gum"] = g(n("fo_gum", (0.240, 0.110, 0.100), 0.5), 0.25, 0.4)
    m["fo_tongue"] = g(n("fo_tongue", (0.520, 0.170, 0.160), 0.45, (0.430, 0.130, 0.125), 60, 0.1), 0.28, 0.5)
    m["fo_pink"] = n("fo_pink", (0.900, 0.050, 0.330), 0.6, (0.760, 0.030, 0.250), 40, 0.05)
    m["fo_yolk"] = n("fo_yolk", (0.800, 0.440, 0.040), 0.8, (0.620, 0.300, 0.020), 120, 0.5)
    # the hill
    m["fo_turf"], m["fo_blade"] = LE.DR.turf("fo_turf"), GN.tonemat("fo_blade", 0.62, 0.22, 0.25)
    r1 = next(q for q in m["fo_turf"].node_tree.nodes if q.type == "VALTORGB").color_ramp.elements
    r1[0].color, r1[1].color = (0.016, 0.052, 0.042, 1), (0.046, 0.110, 0.070, 1)
    m["fo_wall"], m["fo_roof"], m["fo_dark"] = n("fo_wall", (0.170, 0.170, 0.230), 0.9, (0.130, 0.130, 0.185), 1.6, 0.1), n("fo_roof", (0.052, 0.044, 0.078), 0.9, (0.036, 0.031, 0.056), 3, 0.2), n("fo_dark", (0.012, 0.014, 0.030), 0.5)
    m["fo_win"], m["_win"] = [], []
    for k in range(3):
        a, q = V.emit(f"fo_win{k}", (1.0, 0.60, 0.20), 0.0)
        q.inputs["Base Color"].default_value = (0.016, 0.019, 0.040, 1)
        m["fo_win"].append(a), m["_win"].append(q.inputs["Emission Strength"])
    m["fo_far"] = n("fo_far", (0.012, 0.030, 0.034), 0.95, (0.008, 0.020, 0.025), 0.5, 0.0)
    m["fo_street"] = n("fo_street", (0.105, 0.095, 0.120), 0.95, (0.070, 0.064, 0.086), 1.4, 0.2)
    m["fo_bark"], m["bark"], m["leafx"] = n("fo_bark", (0.085, 0.062, 0.052), 0.95, (0.040, 0.028, 0.026), 14, 0.8), n("fo_barkt", (0.050, 0.040, 0.044), 0.95, (0.026, 0.021, 0.024), 12, 0.7), n("fo_leaf", (0.034, 0.085, 0.050), 0.8, (0.020, 0.054, 0.036), 9, 0.2)
    m["fo_cut"] = n("fo_cut", (0.460, 0.320, 0.180), 0.85, (0.330, 0.215, 0.110), 40, 0.3)
    m["fo_ash"], m["fo_rock"] = n("fo_ash", (0.055, 0.050, 0.050), 0.95, (0.150, 0.140, 0.135), 22, 0.6), n("fo_rock", (0.150, 0.145, 0.160), 0.9, (0.090, 0.088, 0.104), 9, 0.6)
    m["fo_ember"], q = V.emit("fo_ember", (1.0, 0.22, 0.02), 2.2)
    q.inputs["Base Color"].default_value = (0.05, 0.02, 0.01, 1)
    m["fo_tin"] = BI._metal(n("fo_tin", (0.420, 0.420, 0.430), 0.35, (0.330, 0.330, 0.345), 40, 0.1), 0.9)
    m["fo_iron"] = BI._metal(n("fo_iron", (0.045, 0.046, 0.052), 0.5, (0.030, 0.030, 0.036), 40, 0.2), 0.8)
    f = m["fire"] = U._fire()
    rp = next(q for q in f.node_tree.nodes if q.type == "VALTORGB")
    for e, c in zip(rp.color_ramp.elements, ((1.0, 0.30, 0.04, 1), (1.0, 0.72, 0.26, 1), (1.0, 0.42, 0.06, 1), (0.9, 0.16, 0.01, 1))):
        e.color = c
    for q in f.node_tree.nodes:
        if q.type == "EMISSION" and not q.inputs["Strength"].is_linked:
            q.inputs["Strength"].default_value = 1.7
    # the hut
    m["fo_board"] = U._wood("fo_board", (0.115, 0.215, 0.200), (0.080, 0.160, 0.152), "x", 5.0, 0.25)
    m["fo_frame"] = n("fo_frame", (0.500, 0.450, 0.350), 0.8, (0.400, 0.355, 0.270), 20, 0.2)
    m["fo_troof"] = g(n("fo_troof", (0.095, 0.100, 0.115), 0.5, (0.150, 0.090, 0.065), 5, 0.1), 0.45, 0.4)
    m["fo_hwin"], q = V.emit("fo_hwin", (1.0, 0.58, 0.20), 4.0)
    m["_hwin"] = q.inputs["Emission Strength"]
    # clothes
    m["fo_coat"], m["fo_coatd"] = n("fo_coat", (0.085, 0.270, 0.470), 0.85, (0.060, 0.215, 0.390), 40, 0.25), n("fo_coatd", (0.052, 0.160, 0.300), 0.9)
    m["fo_cord"] = n("fo_cord", (0.215, 0.125, 0.062), 0.9, (0.160, 0.090, 0.042), 120, 0.4)
    m["fo_cream"], m["fo_pom"] = n("fo_cream", (0.620, 0.560, 0.440), 0.92, (0.500, 0.445, 0.340), 130, 0.6), n("fo_pom", (0.700, 0.640, 0.520), 0.95)
    m["fo_gown"], m["fo_gownd"] = n("fo_gown", (0.500, 0.540, 0.590), 0.9, (0.430, 0.470, 0.520), 60, 0.25), n("fo_gownd", (0.360, 0.410, 0.480), 0.9)
    m["fo_pjs"] = VD.stripes("fo_pjs", ((0.420, 0.440, 0.500), (0.420, 0.440, 0.500), (0.090, 0.130, 0.260)), 0.052, "X", 0.2)
    m["fo_navy"], m["fo_choc"], m["fo_must"], m["fo_wine"], m["fo_teal"], m["fo_plum"], m["fo_sage"] = (n("fo_" + a, c, 0.9, tuple(q * 0.78 for q in c), 60, 0.3) for a, c in (
        ("navy", (0.050, 0.075, 0.150)), ("choc", (0.120, 0.070, 0.045)), ("must", (0.420, 0.260, 0.050)), ("wine", (0.230, 0.040, 0.060)), ("teal", (0.040, 0.180, 0.180)), ("plum", (0.150, 0.075, 0.170)), ("sage", (0.190, 0.240, 0.150))))
    m["fo_dough"] = n("fo_dough", (0.560, 0.500, 0.400), 0.9)
    m["fo_frk"] = n("fo_frk", (0.420, 0.215, 0.130), 0.7)
    m["fo_saus"] = g(n("fo_saus", (0.360, 0.110, 0.045), 0.3, (0.260, 0.070, 0.028), 30, 0.1), 0.22, 0.5)
    m["fo_bristle"], m["fo_string"] = n("fo_bristle", (0.480, 0.340, 0.130), 0.9, (0.380, 0.260, 0.090), 60, 0.2), n("fo_string", (0.700, 0.690, 0.620), 0.6)
    m["fo_glass"], q = V.emit("fo_glass", (1.0, 0.62, 0.22), 5.0)
    m["_glass"] = q.inputs["Emission Strength"]
    for k, a in (("fo_turf", 0.0062), ("fo_blade", 0.0062), ("fo_wall", 0.0062), ("fo_roof", 0.0062), ("fo_far", 0.0062), ("fo_street", 0.0062), ("leafx", 0.0062)):
        BI.air(m[k], a, 0.80)
    m["fo_stem"] = n("fo_stem", (0.070, 0.150, 0.040), 0.8)
    return m


# ---------------------------------------------------------------- a dog
class Rex(WF.Wolf):
    """The dog. The same animal as the wolf, to the last hair: only the way he holds himself is different.
    set(x, y, turn (0 = he looks along -Y, radians), dog=1 (0 = wolf: ears up, head low, eyes that shine), wag=(how far, how fast), sit, lie, look, gait, dist, jaw, tongue, flower, z, t)."""
    S_ = 0.86

    def __init__(self, sc, m, fur=90000):
        super().__init__(sc, fur=fur, seed=8, coat=((0.050, 0.050, 0.058), (0.150, 0.150, 0.165), (0.400, 0.395, 0.400)), hair=0.86, throat=0.062)
        self.ob.name, self.me.name = "fo_dog_fur", "fo_dog_fur"
        self.r0 = self.rest.copy()
        n0 = len(WF._body()[0])
        F = (len(self.rest) - n0) // 5
        root = (self.r0[n0:n0 + F] + self.r0[n0 + F:n0 + 2 * F]) / 2
        P = np.concatenate([self.r0[:n0]] + [root] * 5)
        self.ear = [np.where((P[:, 2] > 1.018) & (P[:, 0] > 0.45) & (P[:, 1] * s > 0.0))[0] for s in (1, -1)]
        self.m = m
        for o, c, sq in self.bits:
            o.name = "fo_dog_bit"
        self.bits = [(o, c, tuple(q * k for q in sq)) for (o, c, sq), k in zip(self.bits, (1.36, 1.36, 1.12, 1.55, 1.55))]
        self.pup = [np.array((0.690, s * 0.046, 0.962)) for s in (1, -1)]
        q = self.eye_m.node_tree.nodes["Principled BSDF"]
        q.inputs["Base Color"].default_value = (0.110, 0.050, 0.012, 1)
        e = self.e = H.empty("fo_dog_head")
        self.sp = [SA.BY_ball("fo_dog_spk", r, m["gn_spark"], e, 10, 8) for r in (0.0030, 0.0030)]
        for s, o in zip((1, -1), self.sp):
            o.location = (0.7078, s * 0.0475 + 0.004, 0.9690)
        n, k, vs = 13, 12, []                                   # his tongue, over his teeth
        for sg in (1, -1):
            for j in range(k):
                for i in range(n):
                    u, w = i / (n - 1) * 2 - 1, j / (k - 1)
                    r = 0.024 * (1 + 0.15 * w) * math.sqrt(max(0.0, 1 - max(0.0, (w - 0.70) / 0.31) ** 2))
                    a = 1.25 * w
                    vs.append((0.730 + 0.095 * S(min(a, G2)) / 1.0 * 0.92, u * r, 0.852 - 0.070 * w ** 2.2 + 0.004 * sg * (1 - u ** 4) - 0.004 * (1 - abs(u)) ** 2 * (sg > 0)))
        fs = [(b + j * n + i, b + j * n + i + 1, b + (j + 1) * n + i + 1, b + (j + 1) * n + i) for b in (0, n * k) for j in range(k - 1) for i in range(n - 1)]
        self.tg = E.solid("fo_dog_tongue", vs, fs, m["fo_tongue"], e)
        self.fl = flower(m, "fo_dog_fl", e)
        self.fl.matrix_basis = tr((0.612, 0.098, 1.012)) @ V3((0.86, 0.42, 0.40)).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(1.22, 4)
        self.set()

    def objs(self):
        return [self.ob, self.tg] + [b[0] for b in self.bits] + self.sp + [o for o in fam(self.fl) if o.type != "EMPTY"]

    def set(self, x=None, y=0.0, turn=0.0, dog=1.0, wag=(0.0, 0.0), t=0.0, z=0.0, flower=False, tongue=None, eyes=None, ears=None, s=1.0, tail=None, gaze=(0.0, 0.0), **kw):
        on = x is not None
        show(self.objs(), on)
        if not on:
            self.root.matrix_world = FAR
            self.e.matrix_world = FAR
            return
        up = (1 - dog) if ears is None else ears                # how far his ears stand up, each (l, r) or both
        up = up if isinstance(up, tuple) else (up, up)
        self.rest = self.r0.copy()
        for sg, i, u in zip((1, -1), self.ear, up):             # an ear is a strip that bends: outwards and forwards, and it is longer when it hangs
            p, w_ = self.rest[i] - np.array((0.545, sg * 0.056, 1.018)), np.array((0.62, sg * 0.78, 0.0))
            f = 1 - u
            h = p[:, 2] * (1 + 0.75 * f)
            a1 = 2.75 * f                                       # the angle at the tip (h = 0.10 * 1.75)
            sp = np.clip(h / 0.175, 0, 1.2)
            th = a1 * sm((sp - 0.10) / 0.62)
            s_ = np.linspace(0, 1.2, 40)
            t_ = a1 * sm((s_ - 0.10) / 0.62)
            out_, up_ = np.concatenate([[0], np.cumsum(np.sin(t_[1:]))]) * 0.175 * 1.2 / 39, np.concatenate([[0], np.cumsum(np.cos(t_[1:]))]) * 0.175 * 1.2 / 39
            o_ = p[:, 0] * w_[0] + p[:, 1] * w_[1]              # across the bend
            side = p[:, :2] - o_[:, None] * w_[None, :2]
            wd = 1 + 0.45 * f * sm(sp / 0.4)
            oo, zz = np.interp(sp, s_, out_) + o_ * np.cos(th), np.interp(sp, s_, up_) - o_ * np.sin(th)
            q = np.stack([side[:, 0] * wd + oo * w_[0], side[:, 1] * wd + oo * w_[1], zz], 1)
            self.rest[i] = q + np.array((0.545, sg * 0.056, 1.018))
        w = wag[0] * S(wag[1] * t) if wag[0] else 0.0
        jaw = kw.pop("jaw", 0.0)
        tn = (dog > 0.6) if tongue is None else tongue
        for i in (3, 4):                                      # where his pupils look
            d = np.array((1.0, (0.24 if i == 3 else -0.24) + 0.55 * gaze[0], 0.08 + 0.5 * gaze[1]))
            self.bits[i] = (self.bits[i][0], self.pup[i - 3] + d / np.linalg.norm(d) * 0.0115, self.bits[i][2])
        self.pose(x, y, math.degrees(turn), t=t, z=z, s=self.S_ * s, eyes=(1.6 * (1 - dog)) if eyes is None else eyes, wag=w, tail=(0.55 * dog if wag[0] else 0.0) if tail is None else tail, jaw=max(jaw, 0.20 if tn else 0.0), **kw)
        self.e.matrix_world = self.root.matrix_world @ CB @ Matrix(self.M["head"].tolist())
        jm = Matrix(self.M["head"].tolist()).inverted() @ Matrix(self.M["jaw"].tolist())
        self.tg.matrix_basis = jm
        show([self.tg], bool(tn))
        show([o for o in fam(self.fl) if o.type != "EMPTY"], flower)

    def at(self, p):
        """A place on his head, given in his own frame (0.7, 0, 0.95 is between the eyes)."""
        return self.root.matrix_world @ CB @ Matrix(self.M["head"].tolist()) @ V3(p)


def flower(m, name, par=None, r=0.034, n=6):
    """One flower, facing up its own Z."""
    e = H.empty(name, par)
    vs, fs = [], []
    for k in range(n):
        a = 2 * PI * k / n
        b = len(vs)
        for j in range(7):
            u = j / 6
            w = r * 0.62 * S(PI * min(1, 0.12 + 0.80 * u)) ** 0.8
            for i in range(5):
                q = i / 4 * 2 - 1
                px, py = 0.006 + r * u * (1 - 0.10 * q * q), q * w
                pz = 0.010 * S(u * 2.4) - 0.006 * u + 0.004 * q * q + 0.0007 * k
                vs.append((px * C(a) - py * S(a), px * S(a) + py * C(a), pz + 0.0016 * (k % 2)))
        fs += [(b + j * 5 + i, b + j * 5 + i + 1, b + j * 5 + i + 6, b + j * 5 + i + 5) for j in range(6) for i in range(4)]
    E.solid(name + "_p", vs, fs, m["fo_pink"], e)
    o = SA.BY_ball(name + "_y", 0.0095, m["fo_yolk"], e, 16, 10)
    o.location, o.scale = (0, 0, 0.0065), (1, 1, 0.62)
    return e


# ---------------------------------------------------------------- sheep
WOOL = [((0, 0.02, 0.0), (0.225, 0.360, 0.215)), ((0, -0.20, 0.030), (0.180, 0.200, 0.190)), ((0, 0.24, 0.005), (0.205, 0.190, 0.200)), ((0.075, 0.03, 0.045), (0.160, 0.30, 0.165)), ((-0.075, 0.03, 0.045), (0.160, 0.30, 0.165))]
SKULL = [((0, 0, 0), (0.066, 0.076, 0.074)), ((0, -0.075, -0.022), (0.049, 0.075, 0.054)), ((0, -0.140, -0.040), (0.040, 0.046, 0.040))]


def sheepmesh(m, name, seed, dark, light=(0.640, 0.590, 0.500), n=26000):
    """Every piece of one sheep once: body (its middle at the hips' height), head (looks along -Y), ear, leg, tail."""
    f, h = m["fo_wool"], m["fo_hair"]
    z3 = lambda *v: np.array(v, float)    # noqa: E731
    lt, dk = np.array(light), np.array(dark)
    r = np.random.default_rng(seed)
    kn = r.uniform(-1, 1, (260, 3)) * np.array((0.26, 0.44, 0.25))
    lump = lambda P: np.exp(-(((P[:, None] - kn[None]) ** 2).sum(-1)).min(1) / 0.0011)    # noqa: E731
    o = {}
    o["body"] = GN.pelt(name + "_body", WOOL, n, f, lambda P, N: 0.034 + 0.026 * lump(P), lambda P, N: np.stack([S_(P, 31, 1), S_(P, 27, 2), -0.35 + S_(P, 29, 3)], 1),
                        lambda P, N: lt * (0.74 + 0.34 * lump(P))[:, None] * (0.80 + 0.20 * sm((P[:, 2] + 0.16) / 0.20))[:, None], seed, 0.62, 0.55, 0.0036, 4)

    def lh(P, N):
        return np.where(P[:, 1] < -0.04, 0.0065, 0.013)
    o["head"] = GN.pelt(name + "_head", SKULL, 9000, h, lh, lambda P, N: z3(0, 0.8, 0.4), lambda P, N: dk * np.ones((len(P), 1)), seed + 1, 0.25, 0.9, 0.0016)
    o["cap"] = GN.pelt(name + "_cap", [((0, 0.026, 0.062), (0.066, 0.062, 0.042)), ((0, -0.022, 0.078), (0.046, 0.042, 0.030))], 5200, f, lambda P, N: 0.026, lambda P, N: np.stack([S_(P, 60, 4), -0.4 + S_(P, 55, 5), S_(P, 50, 6)], 1),
                       lambda P, N: lt * np.ones((len(P), 1)), seed + 2, 0.60, 0.6, 0.0032, 4)
    o["ear"] = GN.pelt(name + "_ear", [((0.052, 0, 0), (0.056, 0.012, 0.025))], 1700, h, lambda P, N: 0.007, lambda P, N: z3(1, 0, 0), lambda P, N: dk * 1.15 * np.ones((len(P), 1)), seed + 3, 0.25, 0.9, 0.0015)
    o["leg"] = GN.pelt(name + "_leg", [((0, 0, -0.10), (0.036, 0.042, 0.13)), ((0, 0, -0.25), (0.024, 0.026, 0.12))], 2600, h, lambda P, N: 0.008, lambda P, N: z3(0, 0, -1), lambda P, N: dk * np.ones((len(P), 1)), seed + 4, 0.25, 0.9, 0.0016)
    o["tail"] = GN.pelt(name + "_tail", [((0, 0.02, -0.05), (0.036, 0.034, 0.080))], 2000, f, lambda P, N: 0.030, lambda P, N: z3(0, 0.2, -1), lambda P, N: lt * 0.92 * np.ones((len(P), 1)), seed + 5, 0.55, 0.6, 0.0034, 4)
    return o


def S_(P, f, seed):
    return 0.8 * np.sin(P[:, 0] * f + seed * 1.7) * np.cos(P[:, 1] * f * 0.9 + seed) + 0.5 * np.sin(P[:, 2] * f * 1.1 + seed * 2.3)


class Sheep:
    """set(x, y, turn, z, graze 0..1 (nose in the grass), look (yaw, nod) of the head, chew, step, kevin: (left eye, right eye) = where the pupils look (h, v), jaw)."""

    def __init__(self, m, name, me, kevin=False):
        self.name, self.kevin = name, kevin
        e = self.root = H.empty(name)
        put = lambda k, q, p, at=(0, 0, 0): self._ob(k, q, p, at)    # noqa: E731
        self.body = put("body", me["body"], e, (0, 0, 0.60))
        self.tail = put("tail", me["tail"], e, (0, 0.40, 0.66))
        self.legs = [put(f"leg{i}", me["leg"], e, (sx * 0.105, y, 0.385)) for i, (sx, y) in enumerate(((-1, -0.20), (1, -0.20), (-1, 0.24), (1, 0.24)))]
        for lg in self.legs:
            lathe(name + "_hoof", [(0.030, -0.385), (0.032, -0.380), (0.026, -0.335), (0.022, -0.330)], m["fo_hoof"], lg, (0, 0, 0), 16)
        n = self.neck = H.empty(name + "_neck", e, (0, -0.27, 0.70))
        h = self.head = H.empty(name + "_head", n, (0, -0.145, 0.125))
        k = 1.24 if kevin else 1.12
        h.scale = (k, k, k)
        self.skull = put("skull", me["head"], h)
        self.cap = put("cap", me["cap"], h)
        self.nk = put("nk", me["nk"], n)
        self.ears = [put(f"ear{i}", me["ear"], h, (sx * 0.056, 0.020, 0.030)) for i, sx in enumerate((-1, 1))]
        self.eyes = []
        for i, sx in enumerate((-1, 1)):
            r = 0.0235 if kevin else 0.0150
            a = H.empty(name + f"_eye{i}", h, (sx * (0.046 if kevin else 0.051), -0.046 if kevin else -0.040, 0.030 if kevin else 0.020))
            SA.BY_ball(name + "_ball", r, m["fo_ball"] if kevin else m["fo_amber"], a, 26, 18)
            p = H.empty(name + f"_pu{i}", a)
            if kevin:
                q = SA.BY_ball(name + "_iris", r * 0.60, m["fo_amber"], p, 20, 14)
                q.location, q.scale = (0, -r * 0.62, 0), (1, 0.72, 1)
            q = SA.BY_ball(name + "_pupil", r * (0.40 if kevin else 0.55), m["fo_pupil"], p, 18, 12)
            q.location, q.scale = (0, -r * (0.92 if kevin else 0.66), 0), (1.30, 0.62 if kevin else 0.70, 0.62)
            q = SA.BY_ball(name + "_spk", r * 0.13, m["gn_spark"], a, 8, 6)
            q.location = (0.30 * r, -r * 1.13, 0.42 * r)
            self.eyes.append(p)
        for sx in (-1, 1):                                      # nostrils
            q = SA.BY_ball(name + "_nost", 0.0075, m["fo_pupil"], h, 12, 8)
            q.location, q.scale = (sx * 0.0165, -0.1815, -0.032), (1.0, 0.45, 0.60)
        j = self.jaw = H.empty(name + "_jaw", h, (0, -0.030, -0.070))
        self.j0 = -0.070 if not kevin else -0.076
        self.chin = put("chin", me["chin"], j)
        if kevin:
            self.chin.scale = (1.12, 1.26, 1.10)
        if kevin:                                               # he bites the wrong way round
            for i, (x, a, hh) in enumerate(((-0.0130, 0.16, 0.026), (0.0095, -0.10, 0.034))):
                q = bx(name + "_tooth", (x, -0.1640, 0.012 + hh * 0.35), (0.0175, 0.0075, hh), m["fo_tooth"], j, 0.0030)
                q.rotation_euler = (0.12, a, 0)
        self.mesh = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def _ob(self, k, me, p, at):
        o = bpy.data.objects.new(f"{self.name}_{k}", me)
        bpy.context.scene.collection.objects.link(o)
        o.parent, o.location = p, at
        return o

    def objs(self):
        return self.mesh

    def set(self, x=None, y=0.0, turn=0.0, z=0.0, graze=0.0, look=(0.0, 0.0), chew=0.0, step=None, eyes=((0, 0), (0, 0)), jaw=0.0, ears=(0.0, 0.0), s=1.0, tilt=0.0, wag=0.0):
        on = x is not None
        show(self.mesh, on)
        self.root.matrix_world = (tr((x, y, z)) @ rot(turn, 4, "Z") @ Matrix.Scale(s, 4)) if on else FAR
        if not on:
            return
        self.neck.rotation_euler = (1.28 * graze + 0.15 * look[1], 0, 0.45 * look[0])
        self.head.rotation_euler = (0.18 - 0.34 * graze + 0.85 * look[1], tilt, 0.55 * look[0])
        self.jaw.rotation_euler = (0.06 + jaw + 0.05 * abs(chew), 0, 0)
        self.jaw.location = (0.012 * chew, -0.030, self.j0 - 0.004 * abs(chew))
        for i, sx in enumerate((-1, 1)):
            self.ears[i].rotation_euler = (0.25, 0.42 + 0.5 * ears[i] if sx > 0 else -(0.42 + 0.5 * ears[i]) + PI, 0.30 * sx)
            self.eyes[i].rotation_euler = (-0.75 * eyes[i][1] - 0.22, 0, 0.75 * eyes[i][0])
        for i, lg in enumerate(self.legs):
            lg.rotation_euler = ((0.42 * S((step or 0.0) / 0.13 + (0, PI, PI, 0)[i])) if step is not None else 0.0, 0, 0)
        self.tail.rotation_euler = (0.25, 0, wag)


def flockmeshes(m):
    f, h = m["fo_wool"], m["fo_hair"]
    out = []
    for i, (dk, lt) in enumerate((((0.030, 0.027, 0.027), (0.640, 0.590, 0.500)), ((0.060, 0.044, 0.036), (0.560, 0.510, 0.420)), ((0.330, 0.280, 0.225), (0.700, 0.655, 0.565)))):
        o = sheepmesh(m, f"fo_sh{i}", 40 + 10 * i, dk, lt)
        d, l_ = np.array(dk), np.array(lt)
        o["chin"] = GN.pelt(f"fo_sh{i}_chin", [((0, -0.070, -0.010), (0.033, 0.068, 0.017))], 1500, h, lambda P, N: 0.007, lambda P, N: np.array((0, 0.6, -0.5)), lambda P, N, d=d: d * np.ones((len(P), 1)), 48 + i, 0.25, 0.9, 0.0015)
        o["nk"] = GN.pelt(f"fo_sh{i}_nk", [((0, -0.060, 0.045), (0.105, 0.135, 0.120))], 5200, f, lambda P, N: 0.040, lambda P, N: np.stack([S_(P, 40, 4), 0.2 + S_(P, 35, 5), -0.4 + S_(P, 30, 6)], 1),
                         lambda P, N, l_=l_: l_ * 0.92 * np.ones((len(P), 1)), 58 + i, 0.60, 0.55, 0.0036, 4)
        out.append(o)
    return out


# ---------------------------------------------------------------- the hill
FIRE, LOG, DOG = V3((0.0, 0.0, 0.0)), V3((-0.45, 1.10, 0.0)), V3((0.38, 1.02, 0.0))
SEAT = V3((-0.20, 1.08, 0.0))
BOWL, HUT, TREE = V3((0.93, 0.80, 0.0)), V3((-5.4, 5.4, 0.0)), V3((15.0, 13.5, 0.0))
RIDGE = V3((1.4, 20.0, 0.0))
KEV = V3((-1.55, 4.1, 0.0))
TOWN = V3((2.0, -92.0, -27.0))


def wayx(y):
    """The path from the top down to the town (y < -1)."""
    y = np.asarray(y, float)
    q = np.clip((-y - 2.0) / 60.0, 0, 1)
    return 1.5 + 3.6 * np.sin(0.115 * (y + 2.0)) * np.clip((-y - 2) / 8.0, 0, 1) * (1 - 0.75 * q)


def gz(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = 0.030 * np.sin(0.8 * x + 0.5 * y) * np.sin(0.6 * y - 0.7 * x + 1.0)
    z = z + 3.9 * np.exp(-((y - 20.5 - 0.012 * x * x) / 6.2) ** 2) * (1 + 0.10 * np.sin(0.21 * x + 0.6)) - 0.10 * np.clip(y - 27, 0, 60) ** 1.1
    d = np.clip((-y - 3.0) / 46.0, 0, 1)                       # down to the town
    z = z + (TOWN.z) * (d * d * (3 - 2 * d))
    s = np.clip((np.abs(x) - 11.0) / 60.0, 0, 1)
    return z - 16.0 * s ** 1.4 * (1 - d)


def gz1(x, y):
    return float(gz(x, y))


for _p in (FIRE, LOG, DOG, SEAT, BOWL, HUT, TREE, RIDGE, KEV):
    _p.z = gz1(_p.x, _p.y)


def log_(m, par, at, turn, L=0.98, r=0.180):
    """A piece of a tree to sit on: its top is at 2 r."""
    e = H.empty("fo_log", par, at)
    e.rotation_euler = (0, 0, turn)
    g = random.Random(3)
    rows = []
    for i in range(40):
        x = -L / 2 + L * i / 39
        rows.append([(x, r * (1 + 0.035 * S(9 * a + 2 * x) + 0.030 * noise.noise(V3((x * 6, C(a) * 3, S(a) * 3)))) * C(a), r + r * (1 + 0.035 * S(9 * a + 2 * x) + 0.030 * noise.noise(V3((x * 6, C(a) * 3, S(a) * 3)))) * S(a)) for a in [2 * PI * j / 72 for j in range(72)]])
    D.loft("fo_logb", rows, m["fo_bark"], e, cap=False)
    for s in (-1, 1):
        for k, q in enumerate((0.985, 0.72, 0.46, 0.22)):
            o = SA.BY_ball("fo_logc", 1.0, m["fo_cut"], e, 40, 6)
            o.scale, o.location = (0.006 + 0.0016 * k, r * q, r * q), (s * L / 2, 0, r)
    del g
    return e


class Hill:
    """The top of the hill with everything that stands on it. set(on, fire 0..1, t, cam, win (light in the hut), flat (his place in the grass is empty))."""

    def __init__(self, m, sc):
        self.m = m
        e = self.e = H.empty("fo_hill")
        r = np.random.default_rng(17)
        gx = np.concatenate([-np.geomspace(95, 9.2, 40), np.linspace(-9, 9, 120), np.geomspace(9.2, 95, 40)])
        gy = np.concatenate([-np.geomspace(150, 9.2, 80), np.linspace(-9, 9, 120), np.geomspace(9.2, 62, 60)])
        X, Y = np.meshgrid(gx, gy, indexing="ij")
        p = 0.8 * np.exp(-((X - wayx(Y)) / 0.34) ** 4) * (Y < -1.2) * (Y > -61)
        p = np.maximum(p, 0.75 * np.exp(-(np.hypot(X, Y) / 0.62) ** 6))
        SA.gridfast("fo_land", X, Y, gz(X, Y), m["fo_turf"], dict(pth=p.astype(np.float32))).parent = e
        n = 170000
        a, q = r.uniform(0, 2 * PI, n), 12.0 * np.sqrt(r.random(n))
        P = np.column_stack([q * np.cos(a), q * np.sin(a) + 1.5])
        far = lambda c, d: np.hypot(P[:, 0] - c.x, P[:, 1] - c.y) > d * (0.86 + 0.28 * r.random(n))    # noqa: E731
        ok = far(FIRE, 0.62) & far(DOG, 0.44) & far(BOWL, 0.12) & far(LOG, 0.20)
        ok &= ~((np.abs(P[:, 0] - LOG.x) < 0.50) & (np.abs(P[:, 1] - LOG.y) < 0.18))
        ok &= (np.abs(P[:, 0] - wayx(P[:, 1])) > 0.22 + 0.16 * r.random(n)) | (P[:, 1] > -1.3)
        ok &= ~((np.abs(P[:, 0] - HUT.x) < 1.2) & (np.abs(P[:, 1] - HUT.y) < 0.8)) | (r.random(n) < 0.4)
        P = P[ok]
        hi = 0.5 + 0.5 * np.sin(0.9 * P[:, 0] + 0.7) * np.sin(0.7 * P[:, 1] + 0.3)
        for i, (lo, up, tone) in enumerate(((0.05, 0.12, (0.040, 0.118, 0.066)), (0.06, 0.15, (0.058, 0.132, 0.074)), (0.09, 0.22, (0.046, 0.108, 0.080)))):
            k = (hi * 2.999).astype(int) == i
            DR.blades("fo_gr", m["fo_blade"], P[k], r, lo, up, tone, 2.4, gz).parent = e
        n = 60000                                               # and on the ridge
        P = np.column_stack([r.uniform(-15, 17, n), r.uniform(12.5, 22.5, n)])
        DR.blades("fo_gr", m["fo_blade"], P, r, 0.10, 0.24, (0.046, 0.108, 0.074), 5.0, gz).parent = e
        # his place: grass that lies down in a round, the way he turned before he lay down
        n = 9000
        a, q = r.uniform(0, 2 * PI, n), 0.44 * np.sqrt(r.random(n))
        B0 = np.column_stack([DOG.x + q * np.cos(a), DOG.y + q * np.sin(a)])
        d = np.column_stack([-np.sin(a) - 0.35 * np.cos(a), np.cos(a) - 0.35 * np.sin(a)])
        s = np.column_stack([-d[:, 1], d[:, 0]])
        L, w = r.uniform(0.07, 0.15, n), r.uniform(0.0035, 0.0065, n)
        V_ = []
        for u, h, t in ((0.0, 0.004, 1.0), (0.5, 0.030, 0.85), (1.0, 0.014, 0.12)):
            c = B0 + d * (L * u)[:, None]
            zz = gz(c[:, 0], c[:, 1]) + h * (0.6 + 0.8 * r.random(n))
            for sg in (-1, 1):
                V_.append(np.column_stack([c + sg * s * (w * t)[:, None], zz]))
        V_ = np.stack(V_, 1).reshape(-1, 3)
        b = np.arange(n)[:, None] * 6
        F = np.concatenate([b + np.array((0, 1, 3, 2)), b + np.array((2, 3, 5, 4))])
        c = np.array((0.100, 0.178, 0.092)) * r.uniform(0.6, 1.25, (n, 1))
        o = bpy.data.objects.new("fo_flat", GN.tonemesh("fo_flat", V_, F, np.repeat(c, 6, 0), m["fo_blade"]))
        bpy.context.scene.collection.objects.link(o)
        o.parent = e
        # his bowl
        o = lathe("fo_bowl", [(0.070, 0.004), (0.082, 0.006), (0.100, 0.052), (0.108, 0.056), (0.106, 0.060), (0.096, 0.055), (0.076, 0.014), (0.0005, 0.012)], m["fo_tin"], e, (0, 0, 0), 56, False)
        o.location = BOWL + V3((0, 0, 0.012))
        # the seat, the fire
        log_(m, e, LOG, 0.06)
        f = self.fe = H.empty("fo_firee", e, FIRE)
        o = SA.BY_ball("fo_ashb", 1.0, m["fo_ash"], f, 40, 12)
        o.scale, o.location = (0.34, 0.34, 0.035), (0, 0, 0.0)
        g = random.Random(5)
        me = D.rock_mesh(g, m["fo_rock"], 0.8)
        for k in range(11):
            a = 2 * PI * k / 11 + g.uniform(-0.1, 0.1)
            o = D.put(me, 0.41 * C(a), 0.41 * S(a), 0.035, g.uniform(0.070, 0.105), g.uniform(0, 6), 0.3)
            o.parent = f
        for k in range(7):
            a = 2 * PI * k / 7 + 0.3
            q = H.empty("fo_stick", f, (0.13 * C(a), 0.13 * S(a), 0.135))
            q.rotation_euler = (V3((-C(a), -S(a), 1.0))).to_track_quat("Z", "Y").to_euler()
            lathe("fo_sticks", [(0.0005, -0.19), (0.024, -0.19), (0.030, -0.05), (0.024, 0.18), (0.0005, 0.182)], m["fo_bark"], q, (0, 0, 0), 14)
        for k in range(16):
            a, q = g.uniform(0, 6.28), g.uniform(0.02, 0.18)
            o = SA.BY_ball("fo_emb", g.uniform(0.012, 0.026), m["fo_ember"], f, 10, 8)
            o.location = (q * C(a), q * S(a), 0.036)
        self.fire = QL.Fire(m, 9, sc, 9)
        self.lamp = BZ.lamp("fo_fl", "POINT", (1.0, 0.46, 0.16), 0.0, 0.16)
        # the hut on wheels
        self.hut = hut_(m, e, HUT, 0.62)
        self.hl = BZ.lamp("fo_hl", "POINT", (1.0, 0.60, 0.24), 0.0, 0.35)
        self.hl.parent, self.hl.location = self.hut, (0.55, -1.75, 1.35)
        # one tree, a fence
        t = bpy.data.objects.new("fo_tree", RA.oak(random.Random(11), m, 6.4, 4.0, 15000))
        bpy.context.scene.collection.objects.link(t)
        t.parent, t.location = e, TREE + V3((0, 0, -0.05))
        L = []
        for k in range(9):
            x, y = -11.5 + 2.2 * k * 0.92, 11.3 + 0.10 * k
            bx("fo_post", (x, y, gz1(x, y) + 0.45), (0.11, 0.11, 1.15), m["fo_bark"], e, 0.012, (0.04 * S(3 * k), 0.05 * S(2 * k), 0.1 * k))
            L.append(V3((x, y, gz1(x, y))))
        for a, b in zip(L[:-1], L[1:]):
            for h in (0.45, 0.82):
                D.tube("fo_rail", [a + V3((-0.05, -0.07, h)), (a + b) / 2 + V3((0, -0.07, h - 0.03)), b + V3((0.05, -0.07, h + 0.02))], 0.034, m["fo_bark"], e)
        self.obs = [o for o in fam(e) if o.type in ("MESH", "CURVE")]
        self.v = None
        self.set()

    def set(self, on=False, fire=1.0, t=0.0, cam=(0, -5, 1), win=1.0, power=62.0):
        if on != self.v:
            show(self.obs, on)
            self.v = on
        F_ = FIRE
        spots = [(F_.x + 0.11 * C(2.4 * k) * (k > 0), F_.y + 0.11 * S(2.4 * k) * (k > 0), F_.z + 0.045 - 0.02 * (k > 0), (1.55, 1.15, 1.2, 1.0, 1.1, 0.95, 0.9)[k], fire) for k in range(7)] if on and fire > 0.02 else []
        self.fire.set(spots, t, cam, 0.0, 0.34)
        self.lamp.data.energy = power * fire * (1 + 0.07 * S(7.9 * t) * S(2.7 * t) + 0.05 * S(12.1 * t)) if on else 0.0
        self.lamp.location = F_ + V3((0.03 * S(3.1 * t), 0.03 * S(2.3 * t), 0.42))
        self.hl.data.energy = 26.0 * win if on else 0.0
        self.m["_hwin"].default_value = 4.0 * win


def hut_(m, par, at, turn):
    """A shepherd's hut: a tin roof like a loaf, four iron wheels, a window with a light in it (towards -Y), a little stove pipe."""
    e = H.empty("fo_hut", par, at)
    e.rotation_euler = (0, 0, turn)
    W_, D_, z0, z1 = 2.5, 1.55, 0.62, 2.10
    for s in (-1, 1):                                           # boards, one by one
        for k in range(10):
            bx("fo_hb", (0, s * D_ / 2, z0 + 0.075 + 0.148 * k), (W_, 0.035, 0.143), m["fo_board"], e, 0.004)
        for k in range(10):
            bx("fo_hbe", (s * W_ / 2, 0, z0 + 0.075 + 0.148 * k), (0.035, D_, 0.143), m["fo_board"], e, 0.004)
        for y in (-1, 1):
            bx("fo_hc", (s * W_ / 2, y * D_ / 2, (z0 + z1) / 2), (0.09, 0.09, z1 - z0 + 0.04), m["fo_frame"], e, 0.008)
    bx("fo_hf", (0, 0, z0 - 0.03), (W_ + 0.1, D_ + 0.06, 0.09), m["fo_frame"], e, 0.01)
    rows = []
    for i in range(2):
        x = (-1, 1)[i] * (W_ / 2 + 0.16)
        rows.append([(x, -(D_ / 2 + 0.14) * C(PI * j / 28), z1 - 0.02 + 0.50 * S(PI * j / 28) + 0.012 * C(PI * j)) for j in range(29)])
    D.loft("fo_hr", rows, m["fo_troof"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.02
    for s in (-1, 1):
        E.solid("fo_hg", [(s * W_ / 2, -(D_ / 2 + 0.0) * C(PI * j / 28), z1 - 0.02 + 0.48 * S(PI * j / 28)) for j in range(29)], [tuple(range(29))], m["fo_board"], e, False)
    # window and door towards the fire
    bx("fo_hwf", (0.55, -D_ / 2 - 0.020, 1.45), (0.66, 0.05, 0.62), m["fo_frame"], e, 0.008)
    bx("fo_hwg", (0.55, -D_ / 2 - 0.042, 1.45), (0.54, 0.02, 0.50), m["fo_hwin"], e, 0.0)
    for q in ((0.55, 1.45, 0.030, 0.50), (0.55, 1.45, 0.54, 0.030)):
        bx("fo_hwb", (q[0], -D_ / 2 - 0.056, q[1]), (q[2], 0.02, q[3]), m["fo_frame"], e, 0.003)
    bx("fo_hd", (-0.52, -D_ / 2 - 0.022, 1.32), (0.68, 0.04, 1.34), m["fo_frame"], e, 0.008)
    bx("fo_hd2", (-0.52, -D_ / 2 - 0.040, 1.32), (0.58, 0.03, 1.24), m["fo_board"], e, 0.008)
    q = SA.BY_ball("fo_hk", 0.022, m["fo_iron"], e, 16, 12)
    q.location = (-0.30, -D_ / 2 - 0.072, 1.28)
    for k in range(3):
        bx("fo_hs", (-0.52, -D_ / 2 - 0.16 - 0.17 * k, 0.50 - 0.17 * k), (0.62, 0.19, 0.045), m["fo_frame"], e, 0.006)
    for x in (-0.86, 0.86):
        for s in (-1, 1):
            w = H.empty("fo_whl", e, (x, s * (D_ / 2 - 0.10), 0.30))
            w.rotation_euler = (0, 0, 0)
            SA.BY_ring("fo_whr", 0.285, 0.022, m["fo_iron"], w, 56, 10)
            for k in range(8):
                a = 2 * PI * k / 8
                D.tube("fo_whs", [V3((0, 0, 0)), V3((0.14 * C(a), 0, 0.14 * S(a))), V3((0.28 * C(a), 0, 0.28 * S(a)))], 0.011, m["fo_iron"], w)
            SA.BY_ball("fo_whh", 0.048, m["fo_iron"], w, 18, 12)
        bx("fo_hax", (x, 0, 0.30), (0.06, D_ - 0.2, 0.06), m["fo_iron"], e, 0.006), bx("fo_hax2", (x, 0, 0.45), (0.10, D_ - 0.1, 0.24), m["fo_frame"], e, 0.006)
    lathe("fo_pipe", [(0.050, 2.35), (0.050, 2.95), (0.054, 2.96), (0.044, 2.95), (0.044, 2.40)], m["fo_iron"], e, (0.85, 0.25, 0), 24, False)
    lathe("fo_pipec", [(0.0005, 3.10), (0.10, 3.03), (0.098, 3.02), (0.0005, 3.05)], m["fo_iron"], e, (0.85, 0.25, 0), 24, False)
    return e


class Town:
    """The town, far below. set(on, lit 0..1: how many windows have woken up)."""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("fo_town")
        g = random.Random(21)
        used = []
        self.doors = []
        bx("fo_plain", (0, TOWN.y - 60, TOWN.z - 0.62), (420, 190, 1.0), m["fo_far"], e, 0.0)
        w = m["fo_win"]

        def house(x, y, a, s_, lit, door=None):
            q = dict(m, dr_hwall=m["fo_wall"], dr_hroof=m["fo_roof"], dr_win=w[g.randrange(3)], dr_dark=w[g.randrange(3)])
            h = DR.cottage(q, e, x, y, TOWN.z, a, s_, lit)
            if door:
                bx("fo_door", (0.0, -2.12, 1.05), (1.05, 0.10, 2.10), m[door], h, 0.0), bx("fo_doorf", (0.0, -2.11, 1.10), (1.30, 0.06, 2.30), m["fo_frame"], h, 0.0)
                bx("fo_step", (0.0, -2.45, 0.08), (1.5, 0.7, 0.18), m["fo_street"], h, 0.0)
        for k in range(5):                                      # both sides of the street
            for sd in (-1, 1):
                x, y = TOWN.x + sd * (4.9 + 0.3 * g.random()), TOWN.y + 20 - 8.2 * k + 1.5 * sd
                used.append((x, y))
                house(x, y, -sd * G2 + g.uniform(-0.05, 0.05), g.uniform(0.94, 1.06), (1, 0, 1), ("fo_choc", "fo_teal", "fo_wine", "fo_navy")[(2 * k + (sd > 0)) % 4])
        for i in range(48):
            for _ in range(60):
                x, y = TOWN.x + g.gauss(0, 17), TOWN.y + g.gauss(0, 14)
                if y > -66 or (abs(x - TOWN.x) < 9.5 and y > TOWN.y - 20) or any(math.hypot(x - a, y - b) < 7.8 for a, b in used):
                    continue
                break
            else:
                continue
            used.append((x, y))
            house(x, y, PI + g.uniform(-0.35, 0.35), g.uniform(0.85, 1.15), tuple(g.randrange(2) for _ in range(3)))
        # the street that leads up to us, with doors on both sides
        bx("fo_strt", (TOWN.x, TOWN.y + 2, TOWN.z - 0.02), (5.2, 46, 0.14), m["fo_street"], e, 0.0)
        # the tower with the bell
        bx("fo_tw", (TOWN.x + 11.5, TOWN.y + 1, TOWN.z + 5.0), (3.2, 3.2, 10.0), m["fo_wall"], e, 0.0)
        bx("fo_twh", (TOWN.x + 11.5, TOWN.y + 2.62, TOWN.z + 8.6), (1.3, 0.05, 1.8), m["fo_dark"], e, 0.0)
        z = TOWN.z + 10.0
        E.solid("fo_twr", [(TOWN.x + 11.5 + a * 1.9, TOWN.y + 1 + b * 1.9, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(TOWN.x + 11.5, TOWN.y + 1, z + 5.2)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m["fo_roof"], e, False)
        L = []
        for i in range(110):
            a, q = g.uniform(0, 6.28), g.uniform(24, 85)
            x, y = TOWN.x + q * S(a), TOWN.y - 6 + q * C(a) * 0.8
            if y > -62:
                continue
            L.append((x, y, TOWN.z + 0.8, g.uniform(1.6, 3.4), g.uniform(0, 6.28), 0))
        D.merged("fo_ttr", D.rock_mesh(random.Random(3), m["fo_far"], 0.55), L).parent = e
        self.obs = [o for o in fam(e) if o.type in ("MESH", "CURVE")]
        self.v = None
        self.set()

    def set(self, on=False, lit=0.0):
        if on != self.v:
            show(self.obs, on)
            self.v = on
        for k, q in enumerate(self.m["_win"]):
            q.default_value = 9.0 * float(sm(lit * 3 - k)) + 0.0


# ---------------------------------------------------------------- the people
def me_(m, k=0.86):
    """Me: ten, two ginger braids, a coat as blue as an enamel jug, a cream hat with a bobble."""
    p = SK._kid(m, "fme", k, "3", "bz_hair", "girl", "fo_coat", jean="fo_cord")
    VI._dress(p, m, "fo_coat", VI.PUFF, "fo_coatd", 0.0, 0.0, 1.10)
    lathe("fme_nb", [(0.062, 1.292), (0.088, 1.296), (0.098, 1.318), (0.090, 1.345), (0.078, 1.348)], m["fo_cream"], p.g.root, (0, 0.002, 0), 48, False)
    for i in range(4):
        SA.BY_ball("fme_bt", 0.0125, m["fo_frame"], p.g.root, 18, 14).location = (0.0, -0.152 - 0.0135 * min(i, 2) + 0.004 * (i == 3), 1.215 - 0.125 * i)
    GK.cuffs(p, m, "fo_cream")
    SK.benchlegs(p, m, "fo_cord")
    BA.cap(m, p, "fo_cream", "fo_pom", "fme_cap")
    import savon as SV
    r = random.Random(4)
    fr = []
    for i in range(22):
        x, z = r.uniform(-0.052, 0.052), r.uniform(-0.034, -0.004)
        try:
            q, n = DR.skin_at(p, x, z)
        except Exception:                                       # beside the cheek
            continue
        o = SA.BY_ball("fme_fr", r.uniform(0.0016, 0.0026), m["fo_frk"], p.h.head, 8, 6)
        o.location, o.scale, o.rotation_euler = q, (1, 0.25, 1), n.to_track_quat("-Y", "Z").to_euler()
        fr.append(o)
    del SV
    return p


def wee_(m, k=0.62):
    """The little girl with the flower: four, two puffs, a nightgown."""
    p = LE.SKID(m, "fwe", k, "2", "bz_hair2", "boy", True, "fo_gown", "fo_cord", True)
    VI._dress(p, m, "fo_gown", LE.SMOCK, "fo_gownd", 0.0, 0.0, 1.0)
    lathe("fwe_nb", [(0.060, 1.290), (0.082, 1.292), (0.092, 1.304), (0.078, 1.322), (0.064, 1.324)], m["fo_gownd"], p.g.root, (0, 0.002, 0), 48, False)
    GK.cuffs(p, m, "fo_gownd")
    SK.benchlegs(p, m, "fo_cord")
    return p


# what they brought: every tool runs along its own Z, the hand holds it at the origin
def broom(m, par=None):
    e = H.empty("fo_broom", par)
    lathe("fo_brs", [(0.0005, -0.34), (0.0125, -0.34), (0.0125, 0.62), (0.0005, 0.63)], m["fo_cut"], e, (0, 0, 0), 14)
    rows = []
    for z, w, t in ((0.60, 0.020, 0.020), (0.66, 0.060, 0.030), (0.74, 0.115, 0.036), (0.98, 0.165, 0.030)):
        rows.append([(w * C(a) * (1 + 0.05 * S(17 * a)), t * S(a) * (1 + 0.05 * S(17 * a)), z + 0.012 * S(23 * a) * (z > 0.9)) for a in [2 * PI * i / 72 for i in range(72)]])
    D.loft("fo_brb", rows, m["fo_bristle"], e, cap=True)
    for z, w in ((0.70, 0.094), (0.76, 0.123)):
        o = lathe("fo_brt", [(1.0, -0.006), (1.04, 0.0), (1.0, 0.006)], m["fo_wine"], e, (0, 0, 0), 48, False)
        o.scale, o.location = (w, 0.037, 1), (0, 0, z)
    return e


def pan(m, par=None):
    e = H.empty("fo_pan", par)
    bx("fo_pah", (0, 0, 0.06), (0.030, 0.016, 0.34), m["fo_iron"], e, 0.006)
    o = lathe("fo_pab", [(0.0005, 0.0), (0.125, 0.0), (0.150, 0.045), (0.156, 0.047), (0.156, 0.041), (0.130, -0.008), (0.0005, -0.008)], m["fo_iron"], e, (0, 0, 0), 56, False)
    o.matrix_local = tr((0, 0.0, 0.37)) @ rot(PI / 2, 4, "X")
    return e


def racket(m, par=None):
    e = H.empty("fo_rck", par)
    lathe("fo_rch", [(0.0005, -0.10), (0.018, -0.10), (0.017, 0.10), (0.011, 0.13), (0.011, 0.24)], m["fo_choc"], e, (0, 0, 0), 20)
    P = [V3((0.128 * S(a), 0, 0.44 - 0.172 * C(a))) for a in [2 * PI * i / 40 for i in range(41)]]
    E.tubes("fo_rcr", [P, [V3((0, 0, 0.24)), V3((0.05, 0, 0.29))], [V3((0, 0, 0.24)), V3((-0.05, 0, 0.29))]], 0.0095, m["fo_cut"], e, 8)
    L = []
    for i in range(-6, 7):
        x = i * 0.0185
        h = 0.168 * math.sqrt(max(0, 1 - (x / 0.126) ** 2))
        L.append([V3((x, 0.0012, 0.44 - h)), V3((x, 0.0012, 0.44 + h))])
    for i in range(-8, 9):
        z = i * 0.0190
        h = 0.126 * math.sqrt(max(0, 1 - (z / 0.170) ** 2))
        L.append([V3((-h, -0.0012, 0.44 + z)), V3((h, -0.0012, 0.44 + z))])
    E.tubes("fo_rcs", L, 0.0016, m["fo_string"], e, 5)
    return e


def lantern(m, par=None):
    """A lantern that hangs from its ring at the origin."""
    e = H.empty("fo_lan", par)
    SA.BY_ring("fo_lar", 0.030, 0.0030, m["fo_iron"], e, 28, 8).location = (0, 0, -0.026)
    lathe("fo_lat", [(0.0005, -0.056), (0.026, -0.060), (0.058, -0.092), (0.060, -0.098), (0.0005, -0.098)], m["fo_iron"], e, (0, 0, 0), 32)
    o = lathe("fo_lag", [(0.0005, -0.100), (0.036, -0.100), (0.044, -0.130), (0.044, -0.190), (0.036, -0.215), (0.0005, -0.215)], m["fo_glass"], e, (0, 0, 0), 32)
    o.visible_shadow = False
    lathe("fo_lab", [(0.0005, -0.214), (0.056, -0.214), (0.058, -0.236), (0.0005, -0.236)], m["fo_iron"], e, (0, 0, 0), 32)
    for k in range(4):
        a = PI / 4 + k * PI / 2
        D.tube("fo_law", [V3((0.050 * C(a), 0.050 * S(a), -0.096)), V3((0.054 * C(a), 0.054 * S(a), -0.155)), V3((0.050 * C(a), 0.050 * S(a), -0.216))], 0.0026, m["fo_iron"], e)
    return e


SKINS = dict(fta_skin=(0.520, 0.330, 0.250), ftb_skin=(0.230, 0.130, 0.085), fte_skin=(0.420, 0.260, 0.180))
FOLKF = str(Path(__file__).resolve().parents[2] / "assets" / "horror" / "fold_folk.npz")


def _light(p, BF):
    """Combs out hair, smooths faces and takes off every modifier of somebody who only stands in a crowd, once and for all."""
    import bmesh
    for o in {q.name: q for q in BF.objs_(p)}.values():
        if o.type != "MESH":
            continue
        o.modifiers.clear()
        n = len(o.data.vertices)
        if n < 400 or "hand" in o.name or "_hd" in o.name:     # hands are bent vertex by vertex
            continue
        hair = any(q in o.name for q in ("hair", "fringe", "tail"))
        if not hair:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
            me = o.data.copy()
            bm.to_mesh(me)
            bm.free()
            o.data = me
            n = len(me.vertices)
        to = 5200 if hair else 4200 if "skin" in o.name else 0.45 * min(n, 3000)
        if n > to:
            o.modifiers.new("d", "DECIMATE").ratio = max(0.012, to / n)
            bpy.context.view_layer.update()
            me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            o.modifiers.clear()
            o.data = me


def folkbake(m):
    """Offline (python3 fold.py): the crowd in all its attitudes, into assets/horror/fold_folk.npz."""
    mm = dict(m, ti_sk=m["bz_sk3"], ti_hd=m["bz_hd3"], ti_nl=m["bz_nl"])
    mb = dict(m, ti_sk=m["bz_sk2"], ti_hd=m["bz_hd2"], ti_nl=m["bz_nl2"])
    import belfry as BF

    def capped(p, key, kind):
        BA.nohat(p)
        (GN.beanie if kind else GN.felt)(p.hat, m, key)
        return p
    W_ = ((0.0, -0.105, -0.020), (0, 0.004, 0.0), 0.020)
    mk = ((lambda: capped(BA.man(m, "fta", 1.04, (0.520, 0.330, 0.250), "fo_pjs", "fo_navy", "bz_grey", "deacon", (((0.050, -0.055, -0.050), (0.010, -0.004, 0.0), 0.034),), 31), "fo_choc", 0), broom),
          (lambda: TG._mama(mm, "fo_wine", "bz_hair"), pan),
          (lambda: capped(BA.man(m, "ftb", 1.08, (0.230, 0.130, 0.085), "fo_must", "fo_navy", "bz_hair2", "deacon", (W_,), 33), "fo_teal", 1), racket),
          (lambda: TG._mama(mb, "fo_teal", "bz_hair2"), lantern),
          (lambda: SK._kid(m, "ftc", 0.78, "3", "bz_hair3", "girl", "fo_plum"), pan),
          (lambda: SK._kid(m, "ftd", 0.68, "2", "bz_hair2", "boy", "fo_sage", True), broom),
          (lambda: capped(BA.man(m, "fte", 1.00, (0.420, 0.260, 0.180), "fo_sage", "fo_choc", "bz_hair", "deacon", (((0.055, -0.045, -0.055), (0.006, -0.001, 0.0), 0.026), W_), 37), "fo_wine", 1), lantern))
    out, names, lan_ = {}, [], []
    I = Matrix()
    for i, (f, tl) in enumerate(mk):
        p, kid, mom, L = f(), i in (4, 5), i in (1, 3), []
        k = p.k if kid else 1.0
        _light(p, BF)
        tool = tl(m)
        lan = tl is lantern
        for q in range(8):
            run, ph = q < 6, 2 * PI * q / 6
            sg = C(ph)
            wr = V3((-0.30, -0.24, 1.36 + 0.03 * S(2 * ph))) if run else V3((-0.26, -0.16, 0.90)) if q == 7 else V3((-0.30, -0.20, 1.00))
            if lan:
                wr = V3((-0.27, -0.36, 1.18 + 0.05 * S(2 * ph))) if run else V3((-0.27, -0.36, 1.16)) if q == 6 else V3((-0.24, -0.20, 0.90))
            kk = k if kid else p.k * 1.0
            wr = wr * kk
            al = V3((0.0, -0.05 + 0.10 * S(ph), 1.0)) if run else V3((-0.62, -0.30, 0.75)) if q == 6 else V3((-0.10, -0.62, -0.75))
            h0 = p.g.hands[0]
            if lan:
                G = GO.clench(h0, wr, V3((0.10, -1.0, 0.0)), V3((0.05, 0.0, -1.0)), -1, kk)
                tool.matrix_world = tr(wr) @ rot(0.16 * sg if run else 0.0, 4, "X")
            else:
                al = al.normalized()
                G = GO.clench(h0, wr, al, V3((0.0, -1.0, 0.25)), -1, kk)
                tool.matrix_world = tr(wr) @ al.to_track_quat("Z", "Y").to_matrix().to_4x4()
            h = (G, None)
            if run:                                         # the free arm swings
                y_ = -0.10 - 0.16 * sg
                w1 = V3((0.235, y_, 0.98 + 0.10 * sg)) * kk
                h = (G, B.grip(w1, V3((-0.10, -0.75, 0.55)).normalized(), V3((-0.9, 0.05, 0.05)).normalized()))
            nod, lean, yaw = (-0.05, 0.20, 0.0) if run else (-0.16, 0.0, (0.25, -0.3, 0.15, -0.2, 0.3, -0.25, 0.1)[i]) if q == 6 else (0.34, 0.05, 0.10)
            face = dict(lids=1.1, smile=-0.1, jaw=0.65) if run else dict(lids=1.0, smile=-0.25, jaw=0.18) if q == 6 else dict(lids=0.28, smile=-0.2, jaw=0.05)
            kw = dict(hands=h, hint=((0.75, 0.25, -0.55), (0.35, 0.80, -0.55)) if run and not kid and not mom else (0.75, 0.25, -0.55))
            if not kid and not mom:
                kw["hint"] = (0.75, 0.25, -0.55)
            ft = [(0.085 * (-1, 1)[j], -0.36 * C(ph + PI * j), 0.015 + 0.20 * max(0.0, S(ph + PI * j)), 0.75 * max(0.0, S(ph + PI * j - 0.5)) - 0.18 * max(0.0, C(ph + PI * j))) for j in (0, 1)] if run else ((-0.095, 0.01, 0, 0), (0.095, -0.02, 0, 0))
            if kid:
                p.stand(0, 0, 0, 0, nod=nod, head=yaw, lean=lean * 0.7, step=0.10 * sg if run else None, face=face, **kw)
                if run:
                    for j, lg in enumerate(p.g.legs):
                        lg.rotation_euler.x = -0.52 * C(ph + PI * j)
                h0.sign("fist"), p.g.hands[1].sign("fist" if run else "rest")
            else:
                fc = dict(face, nod=nod, yaw=yaw)
                if mom:
                    p.pose(I, fc, lean=lean * 0.7, feet=ft, drop=0.05 if run else 0.0, **kw)
                else:
                    p.pose(I, fc, True, lean=lean, feet=ft, drop=0.06 if run else 0.0, **kw)
                p.g.hands[1].set((0.9, 0.95, 1.0, 1.05) if run else (0.35, 0.40, 0.46, 0.52), 0.25)
            bpy.context.view_layer.update()
            if lan:
                lan_.append((i, q, *(wr + V3((0, 0, -0.16)))))
            me = MC.bake(f"fo_{i}{q}", list({o.name: o for o in BF.objs_(p) + [o for o in fam(tool) if o.type != "EMPTY"] if o.matrix_world.translation.z > -50}.values()))
            a = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", a)
            lp, lt, mi, s_ = np.empty(len(me.loops), np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), bool)
            me.loops.foreach_get("vertex_index", lp), me.polygons.foreach_get("loop_total", lt), me.polygons.foreach_get("material_index", mi), me.polygons.foreach_get("use_smooth", s_)
            if q == 0:                                          # who somebody is made of never changes, only where it is
                ms = [q_.name.split(".")[0] for q_ in me.materials]
                for q_ in ms:
                    if q_ not in names:
                        names.append(q_)
                used, lp0 = np.unique(lp), lp
                new = np.zeros(len(me.vertices), np.int32)
                new[used] = np.arange(len(used))
                out[f"{i}_l"], out[f"{i}_n"], out[f"{i}_s"] = new[lp].astype(np.uint16 if len(used) < 65536 else np.uint32), lt.astype(np.uint8), s_
                out[f"{i}_m"] = np.array([names.index(q_) for q_ in ms], np.uint8)[mi]
            assert len(lp) == len(lp0) and (lp == lp0).all()
            a = np.round(a.reshape(-1, 3)[used] * 3000).astype(np.int16)
            out[f"{i}{q}_v"] = a if q == 0 else (a - first).astype(np.int16)
            first = a if q == 0 else first
            bpy.data.meshes.remove(me)
        print(i, len(used), len(lt), flush=True)
        for nm in [o.name for o in BF.objs_(p)] + [o.name for o in fam(tool)]:
            if nm in bpy.data.objects:
                bpy.data.objects.remove(bpy.data.objects[nm])
    out["names"], out["lan"] = np.array(names), np.array(lan_)
    np.savez_compressed(FOLKF, **out)
    print("materials", names)




class Folk:
    """The town on its feet. Seven people (0 broom, 1 pan, 2 racket, 3 lantern, 4 girl with a pan, 5 boy with a broom, 6 lantern), each in eight attitudes: 0 to 5 a whole step of running, 6 looking where the wolf ought to be, 7 half asleep. What they brought is in their hands.
    set([(who, attitude, matrix), ...]); the first four who carry a lantern really give light."""

    def __init__(self, m, n=40):
        z = np.load(FOLKF)
        look_ = {q.name.split(".")[0]: q for q in bpy.data.materials}
        look_.update({q.name.split(".")[0]: q for q in m.values() if isinstance(q, bpy.types.Material)})
        if any(str(q) not in look_ and str(q) not in SKINS for q in z["names"]):
            import fuente as FU
            for q in FU.mats().values():
                if isinstance(q, bpy.types.Material):
                    look_.setdefault(q.name.split(".")[0], q)
        for q in z["names"]:                                    # skins that belong to one of them only
            if str(q) not in look_:
                look_[str(q)] = D.mat(str(q), SKINS[str(q)], 0.6)
        ms = [look_[str(q)] for q in z["names"]]
        self.me = []
        for i in range(7):
            L = []
            lp, lt, mi, s_ = z[f"{i}_l"].astype(np.int32), z[f"{i}_n"].astype(np.int32), z[f"{i}_m"].astype(np.int32), z[f"{i}_s"]
            for q in range(8):
                k = f"{i}{q}"
                P = ((z[k + "_v"].astype(np.int32) + (z[f"{i}0_v"] if q else 0)) / 3000.0).astype(np.float32)
                me = bpy.data.meshes.new("fo_folk_" + k)
                me.vertices.add(len(P)), me.loops.add(len(lp)), me.polygons.add(len(lt))
                me.vertices.foreach_set("co", P.ravel()), me.loops.foreach_set("vertex_index", lp)
                me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(lt)[:-1]]).astype(np.int32))
                for q_ in ms:
                    me.materials.append(q_)
                me.update()
                me.polygons.foreach_set("material_index", mi), me.polygons.foreach_set("use_smooth", s_)
                me.update(), me.validate()
                L.append(me)
            self.me.append(L)
        self.LAN = {(int(a), int(b)): V3((x, y, w)) for a, b, x, y, w in z["lan"]}
        self.o = []
        for i in range(n):
            o = bpy.data.objects.new(f"fo_wn{i}", self.me[i % 7][0])
            bpy.context.scene.collection.objects.link(o)
            self.o.append(o)
        self.li = [BZ.lamp(f"fo_fkl{i}", "POINT", (1.0, 0.60, 0.24), 0.0, 0.10) for i in range(4)]
        self.set()

    def objs(self):
        return self.o

    def set(self, L=(), power=9.0):
        n = 0
        for li in self.li:
            li.data.energy = 0.0
        for o, q in zip(self.o, list(L) + [None] * (len(self.o) - len(L))):
            o.hide_render = o.hide_viewport = q is None
            if q is None:
                o.matrix_world = FAR
                continue
            o.data, o.matrix_world = self.me[q[0]][q[1]], q[2]
            at = self.LAN.get((q[0], q[1]))
            if at is not None and n < len(self.li):
                self.li[n].location, self.li[n].data.energy = q[2] @ (at + V3((0, -0.12, 0.0))), power
                n += 1


def rolling(m, par=None):
    """A rolling pin; the hand holds it by one end at the origin."""
    e = H.empty("fo_pin", par)
    lathe("fo_pinb", [(0.0005, -0.055), (0.013, -0.055), (0.016, -0.020), (0.012, 0.045), (0.030, 0.052), (0.032, 0.060), (0.032, 0.300), (0.030, 0.308), (0.012, 0.315), (0.016, 0.380), (0.013, 0.415), (0.0005, 0.415)], m["fo_cut"], e, (0, 0, 0), 28)
    return e


def sausage(m, par=None):
    e = H.empty("fo_ssg", par)
    P = [V3((0.012 * (1 - (2 * u - 1) ** 2), 0, -0.085 + 0.170 * u)) for u in np.linspace(0, 1, 16)]
    rows = []
    for i, c in enumerate(P):
        u = i / 15 * 2 - 1
        r = 0.0190 * max(0.02, (1 - abs(u) ** 7)) ** 0.5
        rows.append([(c.x + r * C(a), c.y + r * S(a), c.z) for a in [2 * PI * j / 28 for j in range(28)]])
    D.loft("fo_ssgb", rows, m["fo_saus"], e, cap=True)
    return e


def bloom(m, name="fo_blm"):
    """The flower while somebody holds it: its stem runs down its own Z."""
    e = flower(m, name)
    D.tube(name + "_s", [V3((0, 0, 0.002)), V3((0.004, 0, -0.030)), V3((0.0, 0.003, -0.075))], 0.0022, m["fo_stem"], e)
    e.scale = (1.0,) * 3
    return e


def sleeve(m, name, s, cloth="fo_must", dark="fo_must", skin="2"):
    """A grown-up arm from the side."""
    import wadi as WD
    return WD.Sleeve(name, dict(m, boyskin=m["bz_hd" + skin], nnail=m["bz_nl" + ("2" if skin == "2" else "")], pyj=m[cloth], pyja=m[cloth], band_=m[dark]), s)


class Fornaio(BA.Baker):
    """The baker, and an apron that gives way to his knees: every point of it lies in front of thigh, knee and boot, and hangs from there."""

    def __init__(self, m):
        super().__init__(m)
        o = self._apr = [q for q in fam(self.g.root) if q.name.split(".")[0] == "apr"][0]
        o.data.materials[0] = D.mat("fo_apr", (0.400, 0.380, 0.340), 0.95, (0.330, 0.310, 0.275), 240, 0.25)
        v = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.vertices.foreach_get("co", v)
        self._base = v.reshape(30, 34, 3).astype(float)         # rows from the hem up

    def pose(self, M, face=None, **kw):
        super().pose(M, face, **kw)
        bpy.context.view_layer.update()
        b, inv = self._base, self._apr.matrix_world.inverted()
        X, Z = b[:, :, 0], b[:, :, 2]
        y = b[:, :, 1].copy()
        for th, sh, ft in self.g.leg:
            h, k, a = (np.array(inv @ q.matrix_world.translation) for q in (th, sh, ft))
            for p, q, ra, rb in ((h, k, 0.100, 0.090), (k, a, 0.090, 0.092)):
                for u in np.linspace(0, 1, 26):
                    c, R = p + (q - p) * u, ra + (rb - ra) * u + 0.014
                    w = R * R - (Z - c[2]) ** 2 - (X - c[0]) ** 2
                    y = np.minimum(y, np.where(w > 0, c[1] - np.sqrt(np.maximum(w, 0)), 9.0))
        push = b[:, :, 1] - y                                   # how far it has to come forward
        for i in range(28, -1, -1):
            push[i] = np.maximum(push[i], push[i + 1] - 0.012)
        top = push
        for _ in range(5):
            q = np.pad(top, ((1, 1), (4, 4)), "edge")
            wide = sum(w * q[1:-1, 4 + s_:q.shape[1] - 4 + s_] for s_, w in ((-4, 0.08), (-3, 0.10), (-2, 0.13), (-1, 0.13), (0, 0.12), (1, 0.13), (2, 0.13), (3, 0.10), (4, 0.08)))
            top = np.maximum(push, 0.5 * wide + 0.25 * (q[:-2, 4:-4] + q[2:, 4:-4]))
        fix = np.clip((1.02 - Z) / 0.14, 0, 1)
        v = b.copy()
        v[:, :, 1] = b[:, :, 1] - np.maximum(push * (fix > 0.05), top * fix)
        self._apr.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self._apr.data.update()


def baker_(m):
    """The baker, still floury."""
    return Fornaio(m)


if __name__ == "__main__":
    import sys
    sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "explainer")]
    folkbake(mats())

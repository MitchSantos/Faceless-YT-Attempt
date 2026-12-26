"""EP80: an old clothes shop on a wet morning, closed for nine years. Five mannequins stand in the window, each with one hand up, and the hands spell.
The window glass is the plane y = 0; we stand on the pavement at -Y; the floor of the display is z = FL. Under the window: a grate, and below it the same cellar.
Every hand that spells is a Sign: right hands, palm to the reader, letters of the American manual alphabet."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import basso as BS
import bengal as B
import birch as BI
import breizh as BZ
import car as K
import detail as D
import eire as E
import fuente as FU
import gott as GT
import hag as H
import hunan as HU
import marche as MC
import murmur as MU
import ruban as RU
import school as SL
import soot as SO
import station as Q
import timber as TI
import umi as U
import varde as VD
import village as V
import wheat as W

S, C, PI = math.sin, math.cos, math.pi
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
_ss = B.ss

FL, WX0, WX1, WZ1, DEEP = 0.25, -1.22, 1.22, 2.34, 1.75         # the display: its floor, its sides, the top of the glass, how deep it is
XS = (-0.66, -0.33, 0.0, 0.33, 0.66)                            # the five hands
HY, HZ = 0.205, 1.315                                           # how far behind the glass, how high the wrists are
FZ = 1.085                                                      # the middle of the letters she writes
GRX, GRY = (-0.56, 0.56), (-0.86, -0.16)                        # the grate in the pavement
GAP = V3((0.16, -0.50, 0.0))                                    # where a bar is missing


def mats():
    m = MU.mats()
    m.update(MC.all_mats())
    n, g, met = D.mat, Q.gloss, BI._metal
    m["vi_plast"] = g(n("vi_plast", (0.600, 0.505, 0.395), 0.36, (0.560, 0.465, 0.360), 7, 0.02), 0.34, 0.50)
    m["vi_pnail"] = g(n("vi_pnail", (0.560, 0.460, 0.360), 0.30), 0.28, 0.5)
    m["vi_seam"] = n("vi_seam", (0.110, 0.080, 0.058), 0.8)
    m["vi_grey"] = RU.skin("vi_grey", (0.400, 0.405, 0.380), (0.330, 0.340, 0.325), (0.350, 0.320, 0.300), (0.130, 0.135, 0.135), 0.10)
    m["vi_gnail"] = n("vi_gnail", (0.120, 0.120, 0.115), 0.35)
    m["vi_turq"] = n("vi_turq", (0.075, 0.250, 0.240), 0.55, (0.055, 0.190, 0.185), 9, 0.16)
    m["vi_turqd"] = n("vi_turqd", (0.045, 0.150, 0.146), 0.6, (0.034, 0.115, 0.113), 9, 0.16)
    m["vi_cream"] = n("vi_cream", (0.620, 0.520, 0.350), 0.6, (0.500, 0.410, 0.270), 24, 0.10)
    m["vi_peach"] = n("vi_peach", (0.440, 0.225, 0.155), 0.95, (0.360, 0.180, 0.125), 300, 0.15)
    m["vi_wall"] = n("vi_wall", (0.360, 0.215, 0.160), 0.9, (0.300, 0.175, 0.130), 5, 0.10)
    m["vi_floor"] = U._wood("vi_floor", (0.270, 0.190, 0.125), (0.175, 0.120, 0.080), "x", 6.0, 0.16)
    m["vi_tile"] = Q.tiles("vi_tile", (0.170, 0.240, 0.225), (0.060, 0.080, 0.076), 0.15, 0.35)
    m["vi_iron"] = g(met(n("vi_iron", (0.115, 0.120, 0.125), 0.42, (0.070, 0.060, 0.052), 22, 0.35), 0.7), 0.40, 0.6)
    m["vi_slab"] = K.wet(n("vi_slab", (0.155, 0.160, 0.162), 0.4, (0.105, 0.110, 0.114), 8, 0.22), 0.06, 0.48, 0.8)
    m["vi_joint"] = n("vi_joint", (0.038, 0.040, 0.042), 0.7)
    m["vi_road"] = K.wet(n("vi_road", (0.062, 0.065, 0.069), 0.4, (0.040, 0.042, 0.046), 18, 0.35), 0.05, 0.42, 0.5)
    m["vi_deep"] = K.wet(n("vi_deep", (0.040, 0.043, 0.044), 0.5, (0.018, 0.020, 0.021), 6, 0.5), 0.10, 0.60, 2.0)
    m["vi_black"] = n("vi_black", (0.002, 0.002, 0.003), 1.0)
    m["vi_shut"] = n("vi_shut", (0.170, 0.180, 0.185), 0.55, (0.125, 0.130, 0.134), 5, 0.12)
    m["vi_glass"], m["vi_shine"] = Q.pane("vi_glass", 0.030)
    m["vi_sign"] = n("vi_sign", (0.560, 0.520, 0.430), 0.8, (0.460, 0.420, 0.340), 30, 0.08)
    m["vi_ink"] = n("vi_ink", (0.200, 0.050, 0.040), 0.8)
    cl = dict(a=((0.200, 0.040, 0.050), (0.150, 0.028, 0.036)), b=((0.045, 0.150, 0.160), (0.032, 0.115, 0.122)), c=((0.430, 0.400, 0.330), (0.350, 0.325, 0.265)), d=((0.240, 0.150, 0.045), (0.180, 0.110, 0.032)), e=((0.150, 0.105, 0.190), (0.112, 0.078, 0.145)))
    for k, (a, b_) in cl.items():
        m["vi_d" + k] = n("vi_d" + k, a, 0.92, b_, 330, 0.20)
    m["vi_lace"] = n("vi_lace", (0.480, 0.455, 0.390), 0.95, (0.330, 0.310, 0.260), 130, 0.5)
    m["vi_dust"] = n("vi_dust", (0.250, 0.235, 0.210), 1.0)
    m["vi_skin"] = RU.skin("vi_skin", (0.330, 0.190, 0.120), (0.280, 0.155, 0.095), (0.340, 0.130, 0.090), (0.140, 0.075, 0.050), 0.03)
    m["vi_hand"] = RU.skin("vi_hand", (0.330, 0.190, 0.120), (0.285, 0.158, 0.098), (0.350, 0.150, 0.105), (0.150, 0.080, 0.054), 0.04)
    m["vi_nail"] = n("vi_nail", (0.470, 0.290, 0.220), 0.35)
    m["vi_hair"] = g(n("vi_hair", (0.022, 0.014, 0.011), 0.45, (0.044, 0.028, 0.020), 240, 0.05), 0.42, 0.4)
    m["vi_iris"] = n("vi_iris", (0.070, 0.036, 0.018), 0.2, (0.040, 0.020, 0.010), 160)
    m["vi_mine"] = RU.skin("vi_mine", (0.400, 0.240, 0.160), (0.345, 0.198, 0.130), (0.410, 0.180, 0.130), (0.190, 0.105, 0.072), 0.04)
    m["vi_mnail"] = n("vi_mnail", (0.540, 0.350, 0.270), 0.35)
    m["vi_olive"] = n("vi_olive", (0.150, 0.165, 0.045), 0.80, (0.112, 0.125, 0.032), 260, 0.14)
    m["vi_orange"] = n("vi_orange", (0.560, 0.190, 0.035), 0.80, (0.480, 0.155, 0.028), 300, 0.15)
    m["vi_rust"] = n("vi_rust", (0.300, 0.075, 0.035), 0.55, (0.245, 0.058, 0.028), 40, 0.10)
    m["vi_rustd"] = n("vi_rustd", (0.130, 0.036, 0.022), 0.9, (0.100, 0.028, 0.018), 300, 0.3)
    m["vi_jean"] = n("vi_jean", (0.070, 0.100, 0.150), 0.95, (0.050, 0.074, 0.115), 240, 0.3)
    m["vi_boot"] = g(n("vi_boot", (0.560, 0.190, 0.035), 0.30), 0.25, 0.5)
    m["vi_shoe"] = n("vi_shoe", (0.110, 0.115, 0.125), 0.6)
    m["vi_lilac"] = g(n("vi_lilac", (0.420, 0.270, 0.560), 0.3), 0.25, 0.5)
    m["vi_clear"] = g(n("vi_clear", (0.600, 0.500, 0.560), 0.2), 0.1, 0.7)
    m["vi_thread"] = n("vi_thread", (0.700, 0.660, 0.520), 0.9)
    return m


# ---------------------------------------------------------------- letters
# every finger: how far it bends at the knuckle, the middle joint, the last joint; how far it leans sideways (+ = away from the thumb side is minus)
UP, FIST = (0.02, 0.03, 0.02), (1.48, 2.02, 1.02)
_OV = ((0.019, -0.008, 0.020), (0.040, -0.030, 0.044), (0.026, -0.0485, 0.062), (-0.004, -0.0500, 0.069))      # the thumb lies over the bent fingers
_PIN, _FWD, _UPW = (0.0, 0.90, 0.15), (0.0, -0.90, -0.30), (-0.10, 0.10, 1.0)                                    # where its pad looks


def _sh(f, sp, th, pad):
    return tuple((*q, s) for q, s in zip(f, sp)), (*[x for p in th for x in p], *pad)


SHAPES = {
    "A": _sh((FIST,) * 4, (0.03, 0.0, -0.02, -0.05), ((0.019, -0.006, 0.020), (0.049, -0.006, 0.036), (0.0520, -0.013, 0.072), (0.0475, -0.017, 0.113)), (-0.90, 0.35, 0.0)),
    "B": _sh((UP,) * 4, (0.0, 0.0, -0.01, -0.03), ((0.019, -0.008, 0.020), (0.040, -0.026, 0.040), (0.018, -0.0330, 0.056), (-0.012, -0.0290, 0.062)), _PIN),
    "E": _sh(((0.40, 1.96, 1.00),) * 4, (0.02, 0.0, -0.01, -0.03), ((0.019, -0.008, 0.020), (0.052, -0.022, 0.036), (0.040, -0.0360, 0.080), (-0.020, -0.0310, 0.0745)), _PIN),
    "I": _sh((FIST, FIST, FIST, UP), (0.03, 0.0, -0.02, -0.16), _OV, _PIN),
    "L": _sh((UP, FIST, FIST, FIST), (0.03, 0.0, -0.02, -0.05), ((0.017, -0.004, 0.018), (0.040, -0.008, 0.034), (0.072, -0.010, 0.046), (0.104, -0.010, 0.054)), _FWD),
    "O": _sh(((0.86, 0.96, 0.56), (0.94, 0.94, 0.56), (0.96, 0.98, 0.56), (0.90, 0.98, 0.50)), (-0.14, 0.0, 0.12, 0.24), ((0.019, -0.006, 0.020), (0.050, -0.016, 0.028), (0.047, -0.056, 0.040), (0.0185, -0.0560, 0.0850)), _UPW),
    "V": _sh((UP, UP, FIST, FIST), (0.20, -0.17, -0.03, -0.05), ((0.019, -0.008, 0.020), (0.040, -0.028, 0.042), (0.020, -0.0480, 0.060), (-0.014, -0.0500, 0.066)), _PIN),
    "W": _sh((UP, UP, UP, (1.36, 1.72, 0.90)), (0.24, 0.02, -0.22, -0.02), ((0.019, -0.008, 0.020), (0.040, -0.026, 0.040), (0.012, -0.0400, 0.052), (-0.0245, -0.0420, 0.060)), _PIN),
    "rest": _sh(((0.30, 0.42, 0.22), (0.38, 0.48, 0.26), (0.42, 0.54, 0.28), (0.44, 0.58, 0.30)), (0.06, 0.01, -0.05, -0.12), ((0.019, -0.006, 0.020), (0.043, -0.018, 0.050), (0.052, -0.030, 0.074), (0.050, -0.040, 0.100)), (-0.65, -0.55, 0.0)),
    "open": _sh(((0.06, 0.10, 0.06),) * 4, (0.16, 0.04, -0.09, -0.24), ((0.019, -0.006, 0.020), (0.043, -0.011, 0.050), (0.062, -0.017, 0.074), (0.076, -0.021, 0.100)), (-0.55, -0.80, 0.0)),
    "hang": _sh(((0.16, 0.26, 0.14), (0.20, 0.30, 0.16), (0.24, 0.34, 0.18), (0.28, 0.38, 0.20)), (0.04, 0.01, -0.03, -0.08), ((0.019, -0.006, 0.020), (0.040, -0.012, 0.050), (0.046, -0.018, 0.076), (0.044, -0.024, 0.102)), (-0.75, -0.45, 0.0)),
    "fist": _sh((FIST,) * 4, (0.03, 0.0, -0.02, -0.05), _OV, _PIN),
    "love": _sh((UP, FIST, FIST, UP), (0.06, 0.0, -0.02, -0.20), ((0.017, -0.004, 0.018), (0.040, -0.008, 0.034), (0.072, -0.010, 0.050), (0.102, -0.010, 0.062)), _FWD),
}


def between(a, b_, k):
    """From one letter to the next: the hand opens a little on the way, or the fingers would run through each other."""
    k = min(1.0, max(0.0, k))
    if k <= 0 or a == b_:
        return SHAPES[a]
    if k >= 1:
        return SHAPES[b_]
    P, R, Q_ = (np.array([x for f in SHAPES[n][0] for x in f] + list(SHAPES[n][1])) for n in (a, "rest", b_))
    e = k * k * (3 - 2 * k)
    v = P * (1 - e) + Q_ * e
    h = 0.62 * math.sin(PI * k) ** 1.2
    v = v * (1 - h) + R * h
    v = [round(float(x), 4) for x in v]
    return tuple(tuple(v[4 * i:4 * i + 4]) for i in range(4)), tuple(v[16:])


class Sign(B.Hand):
    """A hand with a will of its own in every joint. sign("A") or sign("A", "L", 0.4)."""

    def _mesh(self, curl, thumb):
        vs, fs, nv, nf, base = [], [], [], [], 0
        s, th, lg = self.s, self.thin, self.long
        if not isinstance(curl[0], tuple):                      # Hand.fresh knows only one number for each finger
            curl, thumb = SHAPES["open"]

        def add(P, X, Nn, R, flat=0.92):
            nonlocal base
            vs.append(self._tube(P, X, Nn, R, flat)), fs.extend(self._faces(base, len(P)))
            base += len(P) * self.NA

        def nail(c, d, x, back, r):
            b = len(nv) and sum(len(q) for q in nv)
            u, w = np.meshgrid(np.linspace(-1, 1, 6), np.linspace(-1, 1, 6))
            u, w = u.ravel(), w.ravel()
            k = np.sqrt(np.clip(1 - 0.35 * np.abs(u) ** 4, 0, 1))
            nv.append(c + (d[None] * (0.0056 * u)[:, None] + x[None] * (0.0047 * k * w * r / 0.0070)[:, None] + back[None] * (r * 0.99 - 0.0028 * w ** 2 - 0.0006 * u ** 2)[:, None]))
            nf.extend((b + j * 6 + i, b + j * 6 + i + 1, b + j * 6 + i + 7, b + j * 6 + i + 6) for j in range(5) for i in range(5))
        for q, (x0, z0, L, r0, _) in enumerate(self.F):
            a1, a2, a3, sp = curl[q]
            L, r0 = L * lg, r0 * th
            t = np.concatenate([np.linspace(-0.018, L - r0, self.NS - 6), L - r0 + r0 * np.sin(np.linspace(0.25, 1.50, 6))])
            j1, j2 = 0.47 * L, 0.75 * L
            fine = np.linspace(-0.018, L, 240)
            an = a1 * _ss((fine + 0.006) / 0.020) + a2 * _ss((fine - j1 + 0.009) / 0.018) + a3 * _ss((fine - j2 + 0.007) / 0.014) + 0.03
            sx = sp * s
            d = np.stack([S(sx) * np.cos(an), -np.sin(an), C(sx) * np.cos(an)], 1)
            path = np.cumsum(d, 0) * (fine[1] - fine[0])
            path += np.array((x0 * s * (0.93 + 0.07 * th), 0.001, z0)) - path[np.searchsorted(fine, 0)]
            ix = np.clip(np.searchsorted(fine, t), 0, 239)
            P, dd, aa = path[ix], d[ix], an[ix]
            X = np.tile(np.array((C(sx), 0, -S(sx))), (len(t), 1))
            Nn = np.stack([np.zeros(len(t)), -np.cos(aa), -np.sin(aa)], 1)
            tip = np.sqrt(np.clip(1 - np.clip((t - (L - r0)) / r0, 0, 1) ** 2, 0.02, 1))
            R = r0 * (1.04 - 0.24 * np.clip(t / L, 0, 1)) * tip * (1 + self.knob * (np.exp(-((t - j1) / 0.0065) ** 2) + 0.8 * np.exp(-((t - j2) / 0.0055) ** 2)))
            add(P, X, Nn, R)
            full = _ss((a1 + a2 - 2.3) / 0.9)                   # a closed fist is full of finger: no hole to look through
            c = P[(t > 0.10 * L)].mean(0) + np.array((0, 0.004, -0.002)) * full
            q_ = np.linspace(-1, 1, 9)
            add(c + np.array((1.0, 0, 0)) * ((0.002 + 0.0078 * full) * q_)[:, None], np.tile((0, 1.0, 0), (9, 1)), np.tile((0, 0, 1.0), (9, 1)), (0.0010 + full * 0.0125) * lg * np.sqrt(np.clip(1 - q_ ** 4, 0.02, 1)), 1.0)
            nail(P[-7] + dd[-7] * 0.002, dd[-7], X[-7], -Nn[-7], R[-7])
        z = np.array((-0.052, -0.030, -0.010, 0.008, 0.026, 0.045, 0.064, 0.080, 0.092, 0.099))      # the palm
        w = np.array((0.0235, 0.0228, 0.0240, 0.0285, 0.0345, 0.0385, 0.0398, 0.0385, 0.0335, 0.0200)) * (0.80 + 0.20 * th)
        h = np.array((0.0175, 0.0165, 0.0160, 0.0165, 0.0170, 0.0165, 0.0150, 0.0130, 0.0100, 0.0050)) * (0.70 + 0.30 * th)
        if self.arm:
            q = np.linspace(self.arm, 0.06, 10)
            k = np.minimum((q - 0.06) / 0.2, 1.0 + 0.25 * (q - 0.26))
            z, w, h = np.concatenate([-q, z]), np.concatenate([(0.0235 + 0.012 * k) * (0.7 + 0.3 * th), w]), np.concatenate([(0.0178 + 0.015 * k) * (0.7 + 0.3 * th), h])
        P = np.stack([0 * z, 0 * z, z], 1)
        a = 2 * np.pi * np.arange(self.NA) / self.NA
        ca, sa = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.85, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.85
        vs.append(np.stack([w[:, None] * ca[None], h[:, None] * sa[None], np.repeat(z[:, None], self.NA, 1)], -1).reshape(-1, 3)), fs.extend(self._faces(base, len(z)))
        base += len(z) * self.NA
        t = np.linspace(-1, 1, 12)                              # the ball of the thumb
        add(np.stack([s * (0.016 + 0.010 * (t + 1) / 2), -0.0085 + 0 * t, 0.030 + 0.029 * t], 1), np.tile((1.0, 0, 0), (12, 1)), np.tile((0, -1.0, 0), (12, 1)), 0.0155 * np.sqrt(np.clip(1 - t ** 2, 0.02, 1)), 0.85)
        Q_ = np.array(thumb[:12]).reshape(4, 3) * np.array((s, 1, 1))
        o_ = min(1.0, max(0.0, thumb[14]))                      # for the O it has to meet the fingertips wherever they are
        y_ = 1 + (0.55 + 0.40 * o_) * (lg - 1)
        Q_[1:] = Q_[0] + (Q_[1:] - Q_[0]) * np.array((1 + 0.30 * (lg - 1), y_, 1 + (0.45 - 0.35 * o_) * (lg - 1)))        # longer fingers fold into a thicker fist
        q = np.linspace(0, 1, 26)
        pt = lambda u: Q_[0] * ((1 - u) ** 3)[:, None] + Q_[1] * (3 * u * (1 - u) ** 2)[:, None] + Q_[2] * (3 * u * u * (1 - u))[:, None] + Q_[3] * (u ** 3)[:, None]    # noqa: E731
        q = np.concatenate([q[:-1] * 0.93, 0.93 + 0.07 * np.sin(np.linspace(0.3, 1.5, 5))])
        P, dd = pt(q), pt(np.clip(q + 0.01, 0, 1)) - pt(np.clip(q - 0.01, 0, 1))
        dd /= np.linalg.norm(dd, axis=1)[:, None]
        X = np.cross(dd, np.array(thumb[12:]) * np.array((s, 1, 1)))
        X /= np.linalg.norm(X, axis=1)[:, None] + 1e-9
        Nn = np.cross(X, dd)
        R = 0.0116 * th * (1 - 0.18 * q) * np.where(q > 0.93, np.sqrt(np.clip(1 - ((q - 0.93) / 0.07) ** 2, 0.03, 1)), 1) * (1 + 0.7 * self.knob * np.exp(-((q - 0.55) / 0.06) ** 2))
        add(P, X, Nn, R)
        nail(P[-7], dd[-7], X[-7], -Nn[-7], R[-7])
        return np.concatenate(vs) * self.size, fs, np.concatenate(nv) * self.size, nf

    def sign(self, a, b_=None, k=0.0):
        self.set(*between(a, b_ or a, k))


# ---------------------------------------------------------------- what she writes on the glass
ORDER = "ALIVEBOW"                                              # the tiles of assets/horror/vi_fog.png


def _arc(cx, cy, rx, ry, a0, a1, n=26):
    return [(cx + rx * S(a), cy - ry * C(a)) for a in np.linspace(a0, a1, n)]


STROKES = dict(
    A=[[(.24, .82), (.37, .50), (.51, .17), (.63, .49), (.77, .83)], [(.33, .60), (.68, .58)]], L=[[(.31, .16), (.305, .5), (.31, .80), (.52, .80), (.73, .785)]], I=[[(.50, .16), (.505, .5), (.50, .83)]],
    V=[[(.23, .18), (.37, .52), (.50, .83), (.63, .50), (.78, .16)]], E=[[(.69, .18), (.50, .185), (.31, .20), (.30, .5), (.31, .80), (.50, .81), (.71, .80)], [(.31, .495), (.61, .485)]],
    B=[[(.31, .17), (.305, .5), (.31, .83)], [(.31, .175), *_arc(.50, .335, .17, .155, 0.1, PI - .05), (.32, .495), *_arc(.51, .655, .21, .165, 0.1, PI - .05), (.31, .825)]],
    O=[_arc(.50, .50, .27, .335, -0.15, 2 * PI - .10, 44)], W=[[(.15, .18), (.24, .52), (.33, .82), (.42, .56), (.50, .34), (.58, .56), (.67, .82), (.76, .50), (.86, .16)]])


def pen(L, k):
    """Where the fingertip is while it writes L: (right 0..1, up 0..1, how far off the glass 0..1). k as in the picture: 0..1."""
    P = [np.array(p) for p in STROKES[L]]
    ln = [np.hypot(*np.diff(p, axis=0).T).sum() for p in P]
    lift = 0.12 if len(P) > 1 else 0.0
    t, last = 0.0, P[0][0]
    k = min(1.0, max(0.0, k))
    for i, (p, q) in enumerate(zip(P, ln)):
        w = q / sum(ln) * (1 - lift * (len(P) - 1))
        if k <= t + w or i == len(P) - 1:
            d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
            if k < t:                                           # on the way to the next stroke
                u = (k - t + lift) / lift
                a = last * (1 - u) + p[0] * u
                return 0.5 + (a[0] - 0.5) * 0.8, 0.5 - (a[1] - 0.5) * 0.8, S(PI * u)
            s = min(1.0, (k - t) / w) * d[-1]
            return 0.5 + (np.interp(s, d, p[:, 0]) - 0.5) * 0.8, 0.5 - (np.interp(s, d, p[:, 1]) - 0.5) * 0.8, 0.0
        t, last = t + w + lift, p[-1]


def fogmat(name):
    """One tile of breath on glass with a letter in it. Returns (material, which tile, how thick, how far written)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    im = bpy.data.images.get("vi_fog.png") or bpy.data.images.load(str(BS.HOR / "vi_fog.png"))
    im.colorspace_settings.name = "Non-Color"
    uv, sp, ad, mu, cb, tx, sc = N("UVMap"), N("SeparateXYZ"), N("Math"), N("Math"), N("CombineXYZ"), N("TexImage"), N("SeparateColor")
    tx.image, tx.extension = im, "CLIP"
    mu.operation, mu.inputs[1].default_value = "DIVIDE", 8.0
    ln(uv.outputs["UV"], sp.inputs[0]), ln(sp.outputs["X"], ad.inputs[0]), ln(ad.outputs[0], mu.inputs[0]), ln(mu.outputs[0], cb.inputs["X"]), ln(sp.outputs["Y"], cb.inputs["Y"])
    ln(cb.outputs[0], tx.inputs["Vector"]), ln(tx.outputs["Color"], sc.inputs[0])
    st, k, on, al, df, em, ads, tr_, mx, ou = N("MapRange"), N("Math"), N("Math"), N("Math"), N("BsdfDiffuse"), N("Emission"), N("AddShader"), N("BsdfTransparent"), N("MixShader"), N("OutputMaterial")
    k.operation, k.inputs[1].default_value = "SUBTRACT", 0.0       # red minus how far she has come
    ln(sc.outputs["Red"], k.inputs[0]), ln(k.outputs[0], st.inputs["Value"])
    st.inputs["From Min"].default_value, st.inputs["From Max"].default_value, st.inputs["To Min"].default_value, st.inputs["To Max"].default_value = -0.008, 0.012, 0.07, 1.0
    on.operation = al.operation = "MULTIPLY"
    ln(sc.outputs["Green"], on.inputs[0]), ln(on.outputs[0], al.inputs[0]), ln(st.outputs[0], al.inputs[1])
    df.inputs["Color"].default_value, em.inputs["Color"].default_value, em.inputs["Strength"].default_value = (0.66, 0.71, 0.72, 1), (0.60, 0.70, 0.74, 1), 0.10
    ln(df.outputs[0], ads.inputs[0]), ln(em.outputs[0], ads.inputs[1]), ln(al.outputs[0], mx.inputs[0]), ln(tr_.outputs[0], mx.inputs[1]), ln(ads.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
    return m, ad.inputs[1], on.inputs[1], k.inputs[1], em.inputs["Strength"]


class Fog:
    """set("ALIVE", thickness 0..1 (one or five), written 0..1.4 (one or five)): one letter under every hand. set() wipes the glass."""
    W_ = 0.31

    def __init__(self, m, xs, z, y=-0.012):
        self.xs, self.z, self.y, self.q = xs, z, y, []
        for i, x in enumerate(xs):
            mt, *sk = fogmat(f"vi_fog{i}")
            h = self.W_ / 2
            o = E.solid(f"vi_fogp{i}", [(x - h, y - 0.0006 * i, z - h), (x + h, y - 0.0006 * i, z - h), (x + h, y - 0.0006 * i, z + h), (x - h, y - 0.0006 * i, z + h)], [(0, 1, 2, 3)], mt, None, False)
            u = o.data.uv_layers.new(name="UVMap")
            for l_, c in zip(u.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
                l_.uv = c
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
            self.q.append((o, *sk))
        self.set()

    def set(self, word=None, on=1.0, k=1.0, glow=0.10):
        for i, (o, ix, th, wr, em) in enumerate(self.q):
            a = (on[i] if isinstance(on, (tuple, list)) else on) if word else 0.0
            o.hide_render = o.hide_viewport = a < 0.01
            if a >= 0.01:
                ix.default_value, th.default_value, em.default_value = float(ORDER.index(word[i])), 0.86 * a, glow
                wr.default_value = (k[i] if isinstance(k, (tuple, list)) else k) / 1.4 - (0.02 if (k[i] if isinstance(k, (tuple, list)) else k) <= 0 else 0)

    def at(self, i, L, k):
        """The place on the glass where her fingertip is."""
        u, v, up = pen(L, k)
        return V3((self.xs[i] + (u - 0.5) * self.W_, self.y - 0.004 - 0.030 * up, self.z + (v - 0.5) * self.W_))


# ---------------------------------------------------------------- limbs
class Tube:
    """A limb that is laid along any line. set(points, radii, hand): the end runs into the wrist of a Sign."""

    def __init__(self, name, m, n=40, k=28):
        self.n, self.k = n, k
        self.o = E.solid(name, np.zeros((n * k, 3)), [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(n - 1) for i in range(k)], m, None)
        self.set()

    def set(self, P=None, R=None, h=None, M=None, wob=0.0, seed=0.0):
        self.o.hide_render = self.o.hide_viewport = P is None
        if P is None:
            return
        f = D.bez([V3(p) for p in P], self.n - 1)
        u, a = np.linspace(0, 1, self.n), 2 * PI * np.arange(self.k) / self.k
        r = np.interp(u, np.linspace(0, 1, len(R)), R)
        F, v, side = np.array([tuple(p) for p in f]), [], None
        for j, p in enumerate(f):
            t = (f[min(j + 1, self.n - 1)] - f[max(j - 1, 0)]).normalized()
            side = (side - t * side.dot(t)).normalized() if side else (V3((1, 0, 0)) - t * t.x).normalized()
            b = t.cross(side)
            q = r[j] * (1 + wob * (np.sin(2 * a + 5 * u[j] + seed) + 0.6 * np.sin(3 * a - 9 * u[j] + 2 * seed)))
            v.append(F[j] + q[:, None] * (np.cos(a)[:, None] * np.array(side) + np.sin(a)[:, None] * np.array(b)))
        v = np.array(v)
        if h is not None:                                       # the last fifth takes the shape of the wrist
            th, z_ = h.thin, h.size
            Mi = np.array(M.inverted())
            p = (v @ Mi[:3, :3].T + Mi[:3, 3])
            g = np.arctan2(p[..., 1], p[..., 0])
            re_ = z_ * 1.03 / np.sqrt((np.cos(g) / (0.0232 * (0.8 + 0.2 * th))) ** 2 + (np.sin(g) / (0.0172 * (0.7 + 0.3 * th))) ** 2)
            q = np.stack([np.cos(g) * re_, np.sin(g) * re_, p[..., 2]], -1)
            w = np.clip((u - 0.74) / 0.20, 0, 1)
            w = (w * w * (3 - 2 * w))[:, None, None]
            p = p * (1 - w) + q * w
            Mn = np.array(M)
            v = p @ Mn[:3, :3].T + Mn[:3, 3]
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel()), self.o.data.update()


class Long:
    """What reaches up: a long grey arm with one elbow too low, and a hand that learns. set(hand matrix, where it comes from, elbow)."""

    def __init__(self, m, name, size=1.12):
        self.h = Sign(name + "_h", m["vi_grey"], m["vi_gnail"], s=1, size=size, long=1.26, thin=0.84, knob=0.17, arm=0.10)
        self.a = Tube(name + "_a", m["vi_grey"], 56, 26)
        self.set()

    def set(self, M=None, root=None, elbow=None, k=1.0):
        self.h.place(M)
        if M is None:
            return self.a.set()
        w = M @ V3((0, 0, -0.075 * self.h.size))
        w2 = M @ V3((0, 0, -0.20))
        r, e = V3(root), V3(elbow)
        self.a.set([r, r.lerp(e, 0.55), e + (e - w2).normalized() * -0.02, e.lerp(w2, 0.5), w2, w], [q * k for q in (0.034, 0.030, 0.027, 0.028, 0.040, 0.034, 0.030, 0.027, 0.0235, 0.022)], self.h, M, 0.045, 1.7)

    def objs(self):
        return [self.h.ob, self.h.nob, self.a.o]


class Sleeve(VD.Arm):
    """A child's arm in a coat, with a Sign for a hand. who "her": olive green, orange cuff; "me": a rust quilted jacket."""

    def __init__(self, m, name, s=1, who="her"):
        her = who == "her"
        self.who, self.cb = who, None
        old = VD.X.myhand

        def hand(nm, mm, s_):
            return Sign(nm, m["vi_hand" if her else "vi_mine"], m["vi_nail" if her else "vi_mnail"], s=s_, size=0.80 if her else 0.92, thin=1.02, knob=0.02, arm=0.07)
        VD.X.myhand = hand
        try:
            super().__init__(name, dict(m, boyskin=m["vi_hand"], nnail=m["vi_nail"], pyj=m["vi_olive" if her else "vi_rust"], pyja=m["vi_olive" if her else "vi_rust"]), s)
        finally:
            VD.X.myhand = old
        n, k = 7, self.K_
        self.cb = E.solid(name + "_cb", np.zeros((n * (k + 1), 3)), [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(n - 1) for i in range(k)], m["vi_orange" if her else "vi_rustd"], None)
        self.cb.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        self.place()

    def sign(self, *a):
        self.h.sign(*a)

    def place(self, M=None, sh=None, hint=(0.4, 0.3, -0.8), L=0.25):
        super().place(M, sh, hint, L)
        if self.cb is None:
            return
        self.cb.hide_render = self.cb.hide_viewport = M is None
        if M is None:
            return
        n, k = self.N_, self.K_ + 1
        v = np.empty(n * k * 3, np.float32)
        self.o.data.vertices.foreach_get("co", v)
        v = v.reshape(n, k, 3)
        c = v[:, :-1].mean(1)[:, None]
        u = np.linspace(0, 1, n)
        w = (0.92 + 0.06 * np.exp(-((u - 0.80) / 0.08) ** 2)) if self.who == "her" else (1.12 + 0.10 * np.abs(np.sin(u * 27)) ** 0.6)
        w = np.where(u > 0.95, w * 1.02, w)
        v = c + (v - c) * w[:, None, None]
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel()), self.o.data.update()
        j = np.linspace(n - 8, n - 1.001, 7)
        j0 = j.astype(int)
        q = v[j0] * (1 - (j - j0))[:, None, None] + v[j0 + 1] * (j - j0)[:, None, None]
        cc = q[:, :-1].mean(1)[:, None]
        q = cc + (q - cc) * np.array((1.04, 1.10, 1.11, 1.11, 1.11, 1.10, 1.02))[:, None, None]
        self.cb.data.vertices.foreach_set("co", q.astype(np.float32).ravel()), self.cb.data.update()

    def objs(self):
        return super().objs() + [self.cb]


# ---------------------------------------------------------------- the five of them
# hem, half width there, cloth, what is on the head
DRESS = (("vi_da", 0.62, 0.205, "cloche"), ("vi_db", 0.72, 0.235, None), ("vi_dc", 0.06, 0.300, "veil"), ("vi_dd", 0.66, 0.215, "scarf"), ("vi_de", 0.58, 0.200, None))
BK_ = 0.90                                                      # their size
BODY = tuple(V3((x + (0.06 if i % 2 == 0 else 0.13), 0.45 if i % 2 == 0 else 0.63, FL)) for i, x in enumerate(XS))
TURN = (0.06, -0.10, 0.0, 0.12, -0.05)


def egg(name, m, par):
    """A head without a face: a brow, a nose, a chin that you only see from the side."""
    rows = []
    for p in np.linspace(0.02, PI - 0.02, 44):
        z, r = C(p), S(p) ** 0.86
        row = []
        for i in range(64):
            a = 2 * PI * i / 64
            x, y = S(a) * r, -C(a) * r
            w, d = 0.076 * (1 - 0.20 * max(0, -z) ** 1.5), 0.098 * (1 - 0.10 * max(0, -z))
            v = V3((x * w, y * d + 0.010, z * 0.124))
            f = max(0.0, C(a))
            v.y -= f ** 6 * (0.022 * math.exp(-((v.z + 0.012) / 0.020) ** 2) + 0.011 * math.exp(-((v.z - 0.016) / 0.020) ** 2) + 0.007 * math.exp(-((v.z + 0.092) / 0.016) ** 2))
            v.y += 0.010 * f * math.exp(-((v.z - 0.012) / 0.016) ** 2) * math.exp(-((abs(v.x) - 0.030) / 0.016) ** 2)
            row.append(tuple(v))
        rows.append(row)
    return D.loft(name, rows[::-1], m, par)


class Dummy:
    """Cream plastic in old clothes, stands on a rod."""

    def __init__(self, m, i):
        key, hem, wide, top = DRESS[i]
        r = self.root = H.empty(f"vi_du{i}")
        cl = m[key]
        lofty = lambda nm, tab, mt, wr=0.0, seed=0, cap=True, sq=0.94: TI._loft(nm, TI.fine(tab, 5), mt, r, 72, sq, wr, seed, cap)    # noqa: E731
        up = [(0.985, 0.128, 0.088, 0.004), (1.06, 0.136, 0.094, 0.0), (1.15, 0.152, 0.106, -0.006), (1.24, 0.164, 0.112, -0.008), (1.32, 0.172, 0.098, 0.0), (1.385, 0.160, 0.082, 0.008), (1.425, 0.115, 0.070, 0.012), (1.452, 0.070, 0.060, 0.012)]
        lofty("vi_bodice", up, cl, 0.018, 7 * i)
        hip = [(hem, wide, wide * 0.80, 0.0), (hem + 0.10, wide * 0.96, wide * 0.77, 0.0), (0.80, max(0.172, wide * 0.80), 0.128, 0.002), (0.90, 0.160, 0.110, 0.004), (0.985, 0.131, 0.090, 0.004), (1.000, 0.129, 0.089, 0.004)]
        if hem < 0.3:
            hip = [(hem, wide, wide * 0.92, 0.02), (0.25, 0.262, 0.232, 0.016), (0.50, 0.222, 0.182, 0.010), (0.74, 0.188, 0.144, 0.004), (0.90, 0.160, 0.110, 0.004), (0.985, 0.131, 0.090, 0.004), (1.000, 0.129, 0.089, 0.004)]
        lofty("vi_skirt", hip, cl, 0.075, 11 * i, True)
        lathe("vi_belt", [(0.128, -0.016), (0.134, -0.014), (0.134, 0.014), (0.128, 0.016)], m["vi_seam" if i in (0, 3) else "vi_cream" if i != 2 else "vi_lace"], r, (0, 0, 0), 60, False).matrix_local = tr((0, 0.003, 0.990)) @ Matrix.Diagonal((1.015, 0.72, 1, 1))
        lathe("vi_neck", [(0.052, 1.43), (0.045, 1.47), (0.043, 1.52), (0.046, 1.56)], m["vi_plast"], r, (0, 0.012, 0), 40)
        lathe("vi_nseam", [(0.0425, -0.0025), (0.0445, 0.0), (0.0425, 0.0025)], m["vi_seam"], r, (0, 0.012, 1.505), 40, False)
        e = self.head = H.empty(f"vi_dh{i}", r, (0, 0.004, 1.652))
        egg("vi_egg", m["vi_plast"], e)
        if i == 0:                                              # a collar, a row of buttons
            for k in range(5):
                lathe("vi_but", [(0.0, 0.006), (0.010, 0.005), (0.012, 0.0)], m["vi_cream"], r, (0, 0, 0), 18, False).matrix_local = tr((0.0, float(np.interp(1.04 + 0.075 * k, (0.985, 1.15, 1.24, 1.32), (-0.086, -0.114, -0.122, -0.100))), 1.04 + 0.075 * k)) @ rot(PI / 2, 4, "X")
        if i in (0, 1, 3, 4):
            lathe("vi_coll", [(0.052, 0.030), (0.068, 0.026), (0.096, -0.010), (0.092, -0.014), (0.060, 0.010)], m[("vi_cream", "vi_lace", "", "vi_seam", "vi_lace")[i]], r, (0, 0.012, 1.438), 48, False)
        for s in (-1, 1):
            if hem > 0.3:
                D.tube("vi_leg", [V3((s * 0.066, 0.004, 0.10)), V3((s * 0.068, 0.012, 0.40)), V3((s * 0.076, 0.0, 0.76))], 0.034, m["vi_plast"], r)
                D.loft("vi_foot", [[(s * 0.068 + w * C(a), y, 0.028 + h_ * (0.5 + 0.5 * S(a)) - 0.012) for a in [2 * PI * j / 20 for j in range(20)]] for y, w, h_ in ((0.040, 0.012, 0.030), (0.030, 0.026, 0.085), (0.0, 0.030, 0.095), (-0.05, 0.030, 0.060), (-0.105, 0.030, 0.034), (-0.140, 0.014, 0.018))], m["vi_seam"], r)
        lathe("vi_base", [(0.0, 0.016), (0.150, 0.014), (0.160, 0.006), (0.160, 0.0)], m["vi_iron"], r, (0, 0.03, 0), 40)
        if top == "cloche":
            lathe("vi_hat", [(0.114, -0.050), (0.108, -0.030), (0.099, 0.0), (0.098, 0.040), (0.086, 0.090), (0.052, 0.126), (0.0, 0.136)], cl, e, (0, 0.012, 0.022), 48, False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
            lathe("vi_hatb", [(0.101, -0.004), (0.104, 0.0), (0.103, 0.026), (0.099, 0.030)], m["vi_cream"], e, (0, 0.012, 0.022), 48, False)
        elif top == "scarf":
            rows = []
            for p in np.linspace(0.06, 1.86, 22):
                rows.append([(S(a) * S(p) ** 0.86 * 0.084, 0.012 - C(a) * S(p) ** 0.86 * 0.107, 0.004 + C(p) * 0.133) for a in np.linspace(0.80 * min(1, max(0, (p - 0.5) / 0.6)) + 0.02, 2 * PI - 0.80 * min(1, max(0, (p - 0.5) / 0.6)) - 0.02, 48)])
            D.loft("vi_scarf", rows, m["vi_db"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
            BS_ = E.solid("vi_knot", *_ball(0.020, 14), m["vi_db"], e, True)
            BS_.location = (0.0, -0.066, -0.118)
        elif top == "veil":                                     # only at the back of her head
            rows = [[(0.120 * S(a) * (0.80 + 0.95 * u ** 0.7) * (1 + 0.05 * S(9 * a + 3 * u)), 0.050 + 0.075 * C(a) * (1 + 0.6 * u) + 0.012 * S(13 * a) * u, 0.098 - 1.02 * u - 0.030 * a * a) for a in np.linspace(-1.35, 1.35, 60)] for u in np.linspace(0, 1, 26)]
            D.loft("vi_veil", rows, m["vi_lace"], e, cap=False, closed=False)
            for k in range(9):
                a = -1.2 + 0.30 * k
                o = E.solid("vi_flow", *_ball(0.013, 10), m["vi_cream"], e, True)
                o.location = (0.080 * S(a), 0.030 + 0.030 * C(a), 0.104 - 0.018 * a * a)
        else:                                                   # moulded hair, painted on
            rows = []
            for p in np.linspace(0.06, 2.0, 26):
                rows.append([(S(a) * S(p) ** 0.86 * (0.086 + 0.004 * S(7 * p + 1.5 * C(a))), 0.014 - C(a) * S(p) ** 0.86 * (0.104 + 0.004 * S(7 * p)), 0.010 + C(p) * 0.132) for a in np.linspace(1.02 * min(1, max(0, (p - 0.35) / 0.8)) + 0.02, 2 * PI - 1.02 * min(1, max(0, (p - 0.35) / 0.8)) - 0.02, 56)])
            D.loft("vi_wig", rows, m["vi_seam" if i == 1 else "vi_dd"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.008
        self.r, self.i = r, i
        self.M = tr(BODY[i]) @ rot(TURN[i], 4, "Z") @ Matrix.Scale(BK_, 4)
        r.matrix_world = self.M
        # arms: the left one always hangs; the right one is up, or hangs as well
        self.lh, self.rh, self.uh = (Sign(f"vi_{q}{i}", m["vi_plast"], m["vi_pnail"], s=s, size=z, knob=0.02, arm=0.0) for q, s, z in (("lh", -1, 0.92), ("rh", 1, 0.92), ("uh", 1, 1.16)))
        self.la, self.ra, self.ua = (Tube(f"vi_{q}{i}", m["vi_plast"], 30, 24) for q in ("la", "ra", "ua"))
        self.ls, self.rs, self.us = (Tube(f"vi_{q}{i}", cl, 26, 28) for q in ("ls", "rs", "us"))
        self.seam = [lathe("vi_wseam", [(0.0212, -0.0022), (0.0238, 0.0), (0.0212, 0.0022)], m["vi_seam"], None, (0, 0, 0), 36, False) for _ in range(3)]
        for s, hd, a_, sl, sm in ((1, self.lh, self.la, self.ls, 0), (-1, self.rh, self.ra, self.rs, 1)):
            hd.sign("hang")
            q = lambda x, y, z: self.M @ V3((s * x, y, z))    # noqa: E731, B023
            sh, el, wr = q(0.166, 0.006, 1.376), q(0.216, 0.030 * s + 0.012, 1.110), q(0.214, 0.034 * s - 0.030, 0.880)
            G = B.grip(wr, self.M.to_3x3() @ V3((-0.05 * s, -0.12, -1)), self.M.to_3x3() @ V3((-s, 0.10, 0.02)))
            hd.place(G)
            end = G @ V3((0, 0, -0.050 * hd.size))
            a_.set([el.lerp(sh, 0.3), el, el.lerp(end, 0.5), end], (0.034, 0.033, 0.030, 0.024), hd, G)
            low = 0.42 if i in (1, 4) else 0.80
            sl.set([sh, sh.lerp(el, 0.6), el, el.lerp(end, low)], (0.060, 0.050, 0.045, 0.045), None, None, 0.03, i)
            self.seam[sm].matrix_world = G @ tr((0, 0, -0.050 * hd.size)) @ Matrix.Diagonal((1.0 * hd.size, 0.76 * hd.size, 1, 1))
        self.right = [self.rh.ob, self.rh.nob, self.ra.o, self.rs.o, self.seam[1]]
        self.raised = [self.uh.ob, self.uh.nob, self.ua.o, self.us.o, self.seam[2]]
        self.set()

    def set(self, on=True, up=True, letter=("A",), turn=0.0, lift=0.0, sway=0.0):
        """up: the right arm holds a letter. turn: how far that hand is turned about its own axis."""
        show(fam(self.r) + [self.lh.ob, self.lh.nob, self.la.o, self.ls.o, self.seam[0]], on)
        show(self.right, on and not up), show(self.raised, on and up)
        if not (on and up):
            return
        x = XS[self.i]
        self.uh.sign(*letter)
        F, n_ = V3((0.02, 0.05, 1)).normalized(), V3((-S(turn), -C(turn), 0.05))
        G = B.grip(V3((x, HY + sway, HZ + lift)), F, n_)
        self.uh.place(G)
        end = G @ V3((0, 0, -0.052 * 1.16))
        sh = self.M @ V3((-0.166, 0.006, 1.376))
        el = V3((x - 0.050 + 0.35 * (sh.x - x), sh.y - 0.085, HZ - 0.150 + 0.3 * lift))
        self.ua.set([el, el.lerp(end, 0.35) + V3((0, 0, -0.020)), V3((x + 0.002, HY + sway + 0.030, HZ - 0.120 + lift)), end], (0.036, 0.034, 0.030, 0.026), self.uh, G)
        self.us.set([sh, sh.lerp(el, 0.45) + V3((-0.012, 0, 0.012)), el + V3((0, 0.012, -0.012)), el.lerp(end, 0.42) + V3((0, 0, -0.018))], (0.058, 0.050, 0.047, 0.044), None, None, 0.03, self.i)
        self.seam[2].matrix_world = G @ tr((0, 0, -0.052 * 1.16)) @ Matrix.Diagonal((1.16, 0.88, 1, 1))

    def objs(self):
        return [o for o in fam(self.r) if o.type != "EMPTY"] + [self.lh.ob, self.lh.nob, self.la.o, self.ls.o, *self.right, *self.raised, self.seam[0]]


def _ball(r, n):
    v = [(r * S(PI * j / n) * C(2 * PI * i / n), r * S(PI * j / n) * S(2 * PI * i / n), r * C(PI * j / n)) for j in range(n + 1) for i in range(n)]
    return v, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(n) for i in range(n)]

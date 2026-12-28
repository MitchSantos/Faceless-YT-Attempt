"""Sculpts made of smooth solids (signed distances), stored as plain meshes in assets/horror, so the render machines need nothing extra.
    PYTHONPATH=<where scikit-image is> python tools/horror/sculpt.py [skull] [crone] [yiayia] [gramps] [dulla] [goblin] [horse]
Front is -Y, up is +Z, metres. crone.npz also holds how each point moves: jaw (j), smile (sm), upper lids (l) and a colour map (c)."""
import os
import sys
from pathlib import Path

import numpy as np
from skimage import measure

OUT = Path(__file__).resolve().parents[2] / "assets/horror"
V = lambda *a: np.array(a, np.float32)    # noqa: E731


class Field:
    def __init__(self, lo, hi, h):
        self.lo, self.h = np.array(lo, np.float32), h
        ax = [np.arange(a, b, h, dtype=np.float32) for a, b in zip(lo, hi)]
        self.P = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
        self.d = np.full(self.P.shape[:3], 9.0, np.float32)

    def ell(self, c, r):
        r = V(*r)
        q = (self.P - V(*c)) / r
        k = np.sqrt((q * q).sum(-1))
        return (k - 1) * r.min() * 0.6 + (k - 1) * r.mean() * 0.4

    def cap(self, a, b, r0, r1=None):
        r1 = r0 if r1 is None else r1
        a, b = V(*a), V(*b)
        ab, ap = b - a, self.P - a
        t = np.clip((ap @ ab) / (ab @ ab), 0, 1)
        return np.sqrt(((ap - t[..., None] * ab) ** 2).sum(-1)) - (r0 + (r1 - r0) * t)

    def add(self, e, k=0.004):
        h = np.clip(0.5 + 0.5 * (self.d - e) / k, 0, 1)
        self.d = self.d * (1 - h) + e * h - k * h * (1 - h)

    def cut(self, e, k=0.004):
        h = np.clip(0.5 - 0.5 * (self.d + e) / k, 0, 1)
        self.d = self.d * (1 - h) - e * h + k * h * (1 - h)

    def mesh(self):
        v, f, n, _ = measure.marching_cubes(self.d, 0.0, spacing=(self.h,) * 3)
        return v + self.lo, f[:, ::-1], n


def both(fn):
    for s in (-1, 1):
        fn(s)


def skull():
    F = Field((-0.092, -0.120, -0.135), (0.092, 0.125, 0.130), 0.0015)
    F.add(F.ell((0, 0.018, 0.046), (0.073, 0.093, 0.073)))
    F.add(F.ell((0, -0.030, 0.050), (0.062, 0.058, 0.052)), 0.02)
    F.add(F.ell((0, -0.044, -0.010), (0.046, 0.040, 0.052)), 0.018)
    both(lambda s: F.add(F.cap((s * 0.012, -0.081, 0.026), (s * 0.050, -0.064, 0.030), 0.0095, 0.0085), 0.010))
    F.add(F.ell((0, -0.070, -0.048), (0.030, 0.024, 0.026)), 0.012)
    F.add(F.ell((0, -0.072, -0.068), (0.029, 0.021, 0.013)), 0.006)
    both(lambda s: F.add(F.cap((s * 0.034, -0.072, -0.023), (s * 0.0535, -0.046, -0.018), 0.0098, 0.0072), 0.016))
    both(lambda s: F.cut(F.ell((s * 0.090, -0.036, 0.016), (0.030, 0.036, 0.034)), 0.012))
    both(lambda s: F.cut(F.ell((s * 0.062, -0.030, -0.042), (0.022, 0.030, 0.026)), 0.008))
    both(lambda s: [F.add(F.cap((s * 0.0535, -0.046, -0.018), (s * 0.0600, -0.022, -0.013), 0.0060, 0.0050), 0.008), F.add(F.cap((s * 0.0600, -0.022, -0.013), (s * 0.0600, 0.008, -0.008), 0.0050, 0.0056), 0.008)])
    both(lambda s: F.cut(F.ell((s * 0.0305, -0.086, 0.007), (0.0195, 0.036, 0.0175)), 0.005))
    both(lambda s: F.cut(F.ell((s * 0.0290, -0.060, 0.006), (0.0165, 0.030, 0.0150)), 0.004))
    both(lambda s: F.cut(F.ell((s * 0.0058, -0.092, -0.026), (0.0072, 0.030, 0.0115)), 0.003))
    F.cut(F.ell((0, -0.092, -0.013), (0.0062, 0.028, 0.0120)), 0.003)
    F.add(F.cap((0, -0.086, 0.012), (0, -0.0915, -0.004), 0.0060, 0.0048), 0.004)
    rng = np.random.default_rng(4)
    for i in range(12):                                         # teeth, a few of them gone
        a = (i - 5.5) / 5.5
        x, y = 0.0265 * np.sin(a * 1.35), -0.094 + 0.028 * (1 - np.cos(a * 1.35))
        if i not in (3, 9):
            F.add(F.ell((x, y + 0.003, -0.0800 + rng.uniform(-0.001, 0.001)), (0.0031, 0.0040, 0.0080)), 0.0012)
        if i not in (1, 7):
            x, y = x * 0.92, y + 0.0035
            F.add(F.ell((x, y + 0.003, -0.0995 + rng.uniform(-0.001, 0.001)), (0.0028, 0.0038, 0.0070)), 0.0012)
    F.add(F.cap((-0.013, -0.084, -0.115), (0.013, -0.084, -0.115), 0.0125, 0.0125), 0.003)      # the lower jaw
    both(lambda s: F.add(F.cap((s * 0.014, -0.084, -0.112), (s * 0.049, -0.018, -0.090), 0.0115, 0.0085), 0.008))
    both(lambda s: [F.add(F.cap((s * 0.049, -0.018 + q, -0.088 + 0.5 * q), (s * 0.056, 0.000 + q * 0.8, -0.020), 0.0078, 0.0056), 0.010) for q in (0.0, 0.010, 0.020)])
    P = F.P * 1.0
    F.d += 0.0006 * np.sin(P[..., 0] * 160 + 3 * np.sin(P[..., 2] * 70)) * np.sin(P[..., 1] * 150 + 2 * np.sin(P[..., 0] * 90)) * np.sin(P[..., 2] * 140)
    v, f, n = F.mesh()
    save("skull", v, f, dict())


def crone(kind="crone"):
    old = kind == "gramps"                                      # her brother: big ears, a big nose, a square jaw
    kind_ = kind in ("yiayia", "gramps")                                    # a kind grandmother: a smaller nose, a rounder chin, no wart
    F = Field((-0.104 if old else -0.092, -0.158, -0.215), (0.104 if old else 0.092, 0.122, 0.128), 0.00125)
    x, y, z = (F.P[..., i] for i in range(3))
    ax = np.abs(x)
    F.add(F.ell((0, 0.018, 0.034), (0.078, 0.097, 0.088)))
    F.add(F.ell((0, -0.028, -0.034), (0.059, 0.060, 0.082)), 0.02)
    F.add(F.cap((0, 0.010, -0.080), (0, 0.030, -0.230), 0.034, 0.036), 0.02)
    both(lambda s: F.add(F.cap((s * 0.043, -0.004, -0.066), (s * 0.014, -0.066, -0.108), 0.0125, 0.0120), 0.018))
    F.add(F.ell((0, -0.077, -0.110), (0.0195, 0.0165, 0.0150)) if kind_ else F.ell((0, -0.084, -0.110), (0.0165, 0.0165, 0.0150)), 0.014)                       # a chin that comes up to meet the nose
    F.add(F.ell((0, -0.068, -0.066), (0.034, 0.030, 0.030)), 0.012)
    both(lambda s: F.add(F.ell((s * 0.0400, -0.062, -0.022), (0.0210, 0.0175, 0.0140)), 0.022))
    both(lambda s: F.cut(F.ell((s * 0.0600, -0.066, -0.060), (0.0200, 0.0260, 0.0270)), 0.018))
    both(lambda s: F.add(F.cap((s * 0.009, -0.087, 0.0245), (s * 0.047, -0.066, 0.0310), 0.0088, 0.0070), 0.016))
    both(lambda s: F.cut(F.ell((s * 0.0305, -0.106, 0.007), (0.0195, 0.0190, 0.0150)), 0.009))
    F.add(F.ell((0, -0.080, -0.020), (0.0190, 0.0250, 0.0360)), 0.014)
    if kind_:
        F.add(F.cap((0, -0.082, 0.020), (0, -0.103, -0.010), 0.0068, 0.0084), 0.014)
        F.add(F.cap((0, -0.103, -0.010), (0, -0.113, -0.030), 0.0084, 0.0108), 0.010)
        both(lambda s: F.add(F.ell((s * 0.0125, -0.1000, -0.0350), (0.0086, 0.0115, 0.0086)), 0.006))
        both(lambda s: F.cut(F.ell((s * 0.0066, -0.1060, -0.0450), (0.0040, 0.0080, 0.0050)), 0.003))
    else:
        F.add(F.cap((0, -0.082, 0.022), (0, -0.113, -0.006), 0.0070, 0.0088), 0.014)              # the nose: a hump, then down over the lip
        F.add(F.cap((0, -0.113, -0.006), (0, -0.131, -0.036), 0.0088, 0.0098), 0.010)
        F.add(F.cap((0, -0.131, -0.036), (0, -0.1310, -0.055), 0.0102, 0.0074), 0.006)
        both(lambda s: F.add(F.ell((s * 0.0120, -0.1080, -0.0410), (0.0080, 0.0130, 0.0085)), 0.006))
        both(lambda s: F.cut(F.ell((s * 0.0066, -0.1160, -0.0520), (0.0040, 0.0090, 0.0056)), 0.003))
    if old:
        F.add(F.cap((0, -0.094, 0.010), (0, -0.115, -0.026), 0.0085, 0.0118), 0.010)
        both(lambda s: F.add(F.ell((s * 0.0140, -0.1010, -0.0340), (0.0098, 0.0125, 0.0098)), 0.006))
        both(lambda s: F.cut(F.ell((s * 0.0072, -0.1090, -0.0460), (0.0044, 0.0080, 0.0050)), 0.003))
        both(lambda s: F.add(F.cap((s * 0.055, -0.004, -0.062), (s * 0.022, -0.062, -0.106), 0.0160, 0.0150), 0.018))
        F.add(F.ell((0, -0.076, -0.108), (0.0260, 0.0170, 0.0150)), 0.014)
        both(lambda s: F.add(F.cap((s * 0.010, -0.089, 0.0270), (s * 0.050, -0.066, 0.0330), 0.0100, 0.0082), 0.012))
        for s in (-1, 1):                                       # ears never stop growing
            F.add(F.ell((s * 0.0830, 0.016, -0.004), (0.0085, 0.0210, 0.0370)), 0.006)
            F.cut(F.ell((s * 0.0930, 0.008, 0.002), (0.0090, 0.0125, 0.0230)), 0.004)
            F.add(F.ell((s * 0.0820, 0.006, -0.036), (0.0075, 0.0110, 0.0110)), 0.005)
    both(lambda s: F.cut(F.cap((s * 0.0205, -0.1010, -0.0360), (s * 0.0350, -0.0880, -0.0660), 0.0016, 0.0022), 0.005))
    both(lambda s: F.cut(F.cap((s * 0.0350, -0.0880, -0.0660), (s * 0.0310, -0.0790, -0.0960), 0.0022, 0.0012), 0.005))
    for s in (-1, 1):                                           # lids round the eyes, bags under them, crow's feet
        e = (s * 0.0300, -0.0735, 0.0070)
        F.add(F.ell(e, (0.0156,) * 3), 0.003)
        F.cut(F.ell((s * 0.0300, -0.0905, 0.0066), (0.0122, 0.0150, 0.0050)), 0.0016)
        F.cut(F.ell(e, (0.0136,) * 3), 0.0008)
        for r, dz in ((0.0036, -0.0125), (0.0030, -0.0195)):
            for k in range(6):
                a0, a1 = -1 + k / 3, -1 + (k + 1) / 3
                q = lambda a: (s * 0.0305 + 0.0155 * a, -0.0885 + 0.010 * a * a + (0.004 if dz < -0.015 else 0.0) + 0.0035 * s * a, 0.007 + dz + 0.0055 * a * a)    # noqa: B023, E731
                F.add(F.cap(q(a0), q(a1), r * (1 - 0.4 * a0 * a0), r * (1 - 0.4 * a1 * a1)), 0.0035)
        for k in range(5):
            a = -0.75 + 0.36 * k
            F.cut(F.cap((s * 0.0500, -0.0690, 0.006 + 0.004 * a), (s * 0.0660, -0.0470, 0.006 + 0.021 * a), 0.0008, 0.0004), 0.0028)
    lip = lambda X: -0.0705 + 0.0022 * np.cos(X * 130) - 2.2 * X * X    # noqa: E731
    w = np.exp(-(x / 0.023) ** 4)
    for dz, r in ((0.0042, 0.0042), (-0.0046, 0.0046)):         # thin lips, drawn in
        cy = -0.0945 + 13.0 * x * x
        F.add(np.sqrt((y - cy) ** 2 * 0.55 + (z - lip(x) - dz) ** 2) - r * w * 0.92 + 0.004 * (1 - w), 0.0035)
    F.cut(np.maximum(np.maximum(np.abs(z - lip(x)) - 0.0011, ax - 0.0235), np.maximum(y + 0.040, -(y + 0.115))), 0.0010)
    F.cut(F.ell((0, -0.066, -0.0705), (0.0200, 0.0180, 0.0120)), 0.002)                      # the inside of the mouth
    F.add(F.cap((0, -0.096, -0.040), (0, -0.111, -0.040), 0.0060, 0.0062) if kind_ else F.cap((0, -0.098, -0.042), (0, -0.126, -0.046), 0.0060, 0.0062), 0.006)
    if not kind_:
        F.add(F.ell((0.0088, -0.1205, -0.0225), (0.0036,) * 3), 0.0022)                          # a wart
    front = 1 / (1 + np.exp((y + 0.035) / 0.010))
    near = lambda c, r: np.exp(-(((F.P - V(*c)) / V(*r)) ** 2).sum(-1))    # noqa: E731
    F.d += front * (0.00050 * np.sin(x * 1450 + 1.5 * np.sin(z * 200)) * (near((0, -0.094, -0.0600), (0.022, 0.03, 0.0085)) + near((0, -0.094, -0.0815), (0.022, 0.03, 0.0080)))      # lines into the lips
                    + 0.00085 * np.sin((z - 0.9 * x * x * 6) * 780 + 1.3 * np.sin(x * 70)) * near((0, -0.08, 0.060), (0.050, 0.05, 0.022))
                    + 0.00060 * np.sin((ax * 0.75 + z * 0.66) * 760 + 1.2 * np.sin(z * 150)) * (near((0.049, -0.055, -0.052), (0.017, 0.04, 0.030)) + near((-0.049, -0.055, -0.052), (0.017, 0.04, 0.030)))
                    + 0.00055 * np.sin(z * 900 + 40 * x) * near((0, -0.100, 0.018), (0.012, 0.02, 0.012)))
    F.d += 0.0007 * np.sin(x * 420 + 3 * np.sin(z * 60)) * near((0, -0.02, -0.150), (0.05, 0.05, 0.050))                                        # a stringy neck
    v, f, n = F.mesh()
    x, y, z = v.T
    ax = np.abs(x)
    sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))    # noqa: E731
    lower = z < lip(x)
    infront = sm((-0.005 - y) / 0.045)
    # below the slit the skin follows the jaw; beside the mouth it stretches softly between the two
    side = sm((ax - 0.0215) / 0.016)
    j = np.where(lower, 1.0 - 0.75 * np.clip(ax / 0.0235, 0, 1) ** 2.2 * np.exp(-((z - lip(x)) / 0.012) ** 2), 0.0) * (1 - side) + side * sm((lip(np.minimum(ax, 0.03)) + 0.020 - z) / 0.050)
    j *= infront * sm((z + 0.175) / 0.045)
    neck = sm((-0.112 - z) / 0.030) * sm((y + 0.080) / 0.040)
    j *= 1 - 0.75 * neck
    g = lambda cx, cy, cz, r: np.exp(-(((ax - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / r ** 2))    # noqa: E731
    sg = np.sign(x)
    c = g(0.0265, -0.086, -0.072, 0.0165)
    ch = g(0.044, -0.070, -0.032, 0.022)
    sv = np.stack([sg * (0.0125 * c + 0.0020 * ch), 0.0070 * c - 0.0045 * ch, 0.0145 * c + 0.0060 * ch], 1)
    e = np.stack([ax - 0.0300, y + 0.0735, z - 0.0070], 1)
    r = np.sqrt((e ** 2).sum(1))
    l = (r < 0.0172) * (r > 0.0128) * (e[:, 1] < 0.0) * sm((e[:, 2] + 0.0004) / 0.0030) * sm((0.0185 - np.abs(e[:, 0])) / 0.006) * sm((0.0145 - e[:, 2]) / 0.006)
    inner = (y > -0.092) * (np.abs(z + 0.0705) < 0.014) * (ax < 0.0235) * (y > -0.090 + 13 * x * x + 0.004) * (y < -0.03)
    sock = np.exp(-((ax - 0.0305) / 0.021) ** 2 - ((z - 0.008) / 0.016) ** 2) * (y < -0.03)
    fold = np.exp(-(((ax - 0.030) / 0.007) ** 2 + ((z + 0.066) / 0.026) ** 2)) * (y < -0.05)
    red = (0.35 * g(0.0, -0.115, -0.030, 0.015) if kind_ else g(0.0, -0.133, -0.046, 0.017)) + 0.7 * g(0.043, -0.075, -0.022, 0.018) + 0.8 * g(0.0, -0.096, -0.071, 0.013)
    col = np.stack([np.clip(0.42 * sock + 0.30 * fold + 1.0 * inner, 0, 1), np.clip(red, 0, 1), inner * 1.0], 1)
    save(kind, v, f, dict(j=j, sm=sv, l=l, c=col))


def yiayia():
    crone("yiayia")


def gramps():
    crone("gramps")


def dulla():
    """The head a rider carries: pale as dough, a grin from ear to ear, eyes too big for it. Same maps as the crone. It ends in a neckcloth, not in a neck."""
    F = Field((-0.108, -0.150, -0.168), (0.108, 0.122, 0.132), 0.00135)
    x, y, z = (F.P[..., i] for i in range(3))
    ax = np.abs(x)
    F.add(F.ell((0, 0.016, 0.034), (0.080, 0.096, 0.088)))
    F.add(F.ell((0, -0.034, -0.040), (0.064, 0.056, 0.060)), 0.022)
    F.add(F.cap((0, 0.012, -0.060), (0, 0.022, -0.190), 0.040, 0.040), 0.020)
    both(lambda s: F.add(F.cap((s * 0.058, -0.004, -0.050), (s * 0.018, -0.066, -0.100), 0.0150, 0.0140), 0.018))
    F.add(F.ell((0, -0.078, -0.104), (0.0240, 0.0190, 0.0160)), 0.014)                          # the chin
    both(lambda s: F.add(F.ell((s * 0.0560, -0.052, -0.018), (0.0230, 0.0210, 0.0170)), 0.018))   # cheeks pushed up by the grin
    both(lambda s: F.cut(F.ell((s * 0.0840, -0.044, -0.058), (0.0180, 0.0300, 0.0200)), 0.016))
    both(lambda s: F.cut(F.ell((s * 0.0860, -0.036, 0.040), (0.0170, 0.0360, 0.0300)), 0.016))
    both(lambda s: F.add(F.cap((s * 0.010, -0.088, 0.0370), (s * 0.058, -0.058, 0.0480), 0.0085, 0.0070), 0.014))
    both(lambda s: F.cut(F.ell((s * 0.0350, -0.106, 0.0130), (0.0245, 0.0240, 0.0210)), 0.010))
    F.add(F.cap((0, -0.084, 0.026), (0, -0.112, -0.006), 0.0068, 0.0084), 0.013)               # a thin nose that hooks down
    F.add(F.cap((0, -0.112, -0.006), (0, -0.1200, -0.026), 0.0084, 0.0088), 0.008)
    both(lambda s: F.add(F.ell((s * 0.0110, -0.1030, -0.0220), (0.0076, 0.0110, 0.0078)), 0.006))
    both(lambda s: F.cut(F.ell((s * 0.0062, -0.1090, -0.0310), (0.0036, 0.0080, 0.0046)), 0.003))
    for s in (-1, 1):
        e = (s * 0.0355, -0.0690, 0.0110)
        F.add(F.ell(e, (0.0212,) * 3), 0.003)
        F.cut(F.ell((s * 0.0356, -0.0930, 0.0112), (0.0184, 0.0190, 0.0132)), 0.0020)
        F.cut(F.ell(e, (0.0190,) * 3), 0.0008)
        for dz, r in ((-0.0205, 0.0034), (-0.0275, 0.0026)):
            for k in range(6):
                a0, a1 = -1 + k / 3, -1 + (k + 1) / 3
                q = lambda a: (s * (0.0355 + 0.0185 * a), -0.0875 + 0.013 * a * a + (0.004 if dz < -0.024 else 0.0) + 0.004 * a, 0.011 + dz + 0.0080 * a * a)    # noqa: B023, E731
                F.add(F.cap(q(a0), q(a1), r * (1 - 0.5 * a0 * a0), r * (1 - 0.5 * a1 * a1)), 0.0035)
        F.add(F.ell((s * 0.0860, 0.018, -0.004), (0.0075, 0.0170, 0.0270)), 0.006)             # small ears
        F.cut(F.ell((s * 0.0945, 0.011, 0.000), (0.0080, 0.0100, 0.0170)), 0.004)
    H = 0.0530                                                  # half the mouth
    lip = lambda X: -0.0620 + 10.5 * X * X    # noqa: E731
    w = np.exp(-(x / (H * 1.02)) ** 6)
    for dz, r in ((0.0038, 0.0034), (-0.0044, 0.0040)):
        cy = -0.0965 + 9.6 * x * x
        F.add(np.sqrt((y - cy) ** 2 * 0.55 + (z - lip(x) - dz) ** 2) - r * w * 0.95 + 0.004 * (1 - w), 0.0035)
    F.cut(np.maximum(np.maximum(np.abs(z - lip(x)) - 0.0030 * np.clip(1 - (ax / H) ** 2, 0, 1) - 0.0006, ax - H), np.maximum(y + 0.036, -(y + 0.122))), 0.0010)
    k = (x / (H * 0.94)) ** 2 + ((y + 0.054) / 0.0320) ** 2 + ((z - lip(np.minimum(ax, H))) / 0.0145) ** 2
    F.cut((np.sqrt(k) - 1) * 0.0145, 0.002)
    for s in (-1, 1):                                           # the folds beside a grin like that
        F.cut(F.cap((s * 0.0190, -0.1000, -0.0250), (s * 0.0560, -0.0690, -0.0350), 0.0014, 0.0022), 0.005)
        F.cut(F.cap((s * 0.0560, -0.0690, -0.0350), (s * 0.0680, -0.0480, -0.0560), 0.0022, 0.0010), 0.005)
    near = lambda c, r: np.exp(-(((F.P - V(*c)) / V(*r)) ** 2).sum(-1))    # noqa: E731
    F.d += (0.00090 * np.sin((z - 0.9 * x * x * 5) * 640 + 1.3 * np.sin(x * 70)) * near((0, -0.08, 0.070), (0.055, 0.06, 0.020))
            + 0.00080 * np.sin((ax * 0.8 + z * 0.6) * 700) * (near((0.066, -0.045, 0.010), (0.014, 0.04, 0.022)) + near((-0.066, -0.045, 0.010), (0.014, 0.04, 0.022)))
            + 0.00060 * np.sin(x * 290 + 2 * np.sin(z * 90)) * np.sin(z * 270 + 2 * np.sin(y * 80)) * np.sin(y * 280))
    v, f, n = F.mesh()
    x, y, z = v.T
    ax = np.abs(x)
    sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))    # noqa: E731
    lp = lip(np.minimum(ax, H))
    side = sm((ax - (H - 0.003)) / 0.018)
    j = np.where(z < lp, 1.0 - 0.80 * np.clip(ax / H, 0, 1) ** 2.4 * np.exp(-((z - lp) / 0.014) ** 2), 0.0) * (1 - side) + side * sm((lp + 0.004 - z) / 0.050)
    j *= sm((0.004 - y) / 0.045) * sm((z + 0.160) / 0.040)
    j *= 1 - 0.85 * sm((-0.104 - z) / 0.030) * sm((y + 0.070) / 0.040)
    g = lambda cx, cy, cz, r: np.exp(-(((ax - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / r ** 2))    # noqa: E731
    sg = np.sign(x)
    c, ch = g(0.053, -0.068, float(lip(0.052)), 0.0190), g(0.056, -0.058, -0.014, 0.024)
    sv = np.stack([sg * (0.0075 * c + 0.0020 * ch), 0.0050 * c - 0.0040 * ch, 0.0100 * c + 0.0055 * ch], 1)
    e = np.stack([ax - 0.0355, y + 0.0690, z - 0.0110], 1)
    r = np.sqrt((e ** 2).sum(1))
    l = (r < 0.0232) * (r > 0.0180) * (e[:, 1] < 0.0) * sm((e[:, 2] + 0.0004) / 0.0040) * sm((0.0246 - np.abs(e[:, 0])) / 0.007) * sm((0.0205 - e[:, 2]) / 0.007)
    inner = (np.abs(z - lp) < 0.016) * (ax < H) * (y > -0.093 + 9.6 * x * x + 0.004) * (y < -0.02)
    sock = np.exp(-((ax - 0.0355) / 0.026) ** 2 - ((z - 0.011) / 0.021) ** 2) * (y < -0.03)
    fold = np.exp(-((z + 0.030) / 0.006) ** 2) * (ax > 0.018) * (ax < 0.062) * (y < -0.055)
    red = 0.8 * np.exp(-((z - lp) / 0.006) ** 2) * (ax < H) * (y < -0.055)
    save("dulla", v, f, dict(j=j, sm=sv, l=l, c=np.stack([np.clip(0.55 * sock + 0.25 * fold + 1.0 * inner, 0, 1), np.clip(red, 0, 1), inner * 1.0], 1)))


def goblin():
    """A kallikantzaros: goat's brow and snout, a mouth from ear to ear. Same maps as the crone."""
    F = Field((-0.108, -0.150, -0.170), (0.108, 0.118, 0.126), 0.00135)
    x, y, z = (F.P[..., i] for i in range(3))
    ax = np.abs(x)
    F.add(F.ell((0, 0.012, 0.030), (0.084, 0.092, 0.080)))
    F.add(F.ell((0, -0.040, -0.044), (0.061, 0.052, 0.050)), 0.020)
    F.add(F.cap((0, 0.015, -0.060), (0, 0.055, -0.190), 0.036, 0.042), 0.020)
    both(lambda s: F.add(F.cap((s * 0.050, -0.010, -0.052), (s * 0.014, -0.066, -0.092), 0.0140, 0.0130), 0.018))
    F.add(F.cap((0, -0.070, -0.090), (0, -0.090, -0.114), 0.0170, 0.0075), 0.012)             # a chin like a goat's
    both(lambda s: F.add(F.ell((s * 0.0560, -0.050, -0.012), (0.0220, 0.0180, 0.0130)), 0.020))
    both(lambda s: F.cut(F.ell((s * 0.0820, -0.050, -0.052), (0.0200, 0.0300, 0.0220)), 0.016))
    both(lambda s: F.add(F.cap((s * 0.008, -0.090, 0.0255), (s * 0.062, -0.056, 0.0500), 0.0110, 0.0080), 0.013))
    both(lambda s: F.cut(F.ell((s * 0.0370, -0.106, 0.0100), (0.0250, 0.0250, 0.0190)), 0.009))
    F.add(F.cap((0, -0.084, 0.020), (0, -0.108, -0.014), 0.0100, 0.0125), 0.014)              # a short flat snout
    both(lambda s: F.add(F.ell((s * 0.0125, -0.1040, -0.0190), (0.0100, 0.0115, 0.0090)), 0.007))
    both(lambda s: F.cut(F.cap((s * 0.0070, -0.1190, -0.0225), (s * 0.0150, -0.1130, -0.0150), 0.0034, 0.0020), 0.0025))
    F.cut(F.cap((0, -0.1210, -0.0100), (0, -0.1120, -0.0330), 0.0010, 0.0010), 0.0040)
    for s in (-1, 1):
        e = (s * 0.0370, -0.0700, 0.0100)
        F.add(F.ell(e, (0.0208,) * 3), 0.003)
        F.cut(F.ell((s * 0.0372, -0.0940, 0.0095), (0.0180, 0.0190, 0.0098)), 0.0020)
        F.cut(F.ell(e, (0.0186,) * 3), 0.0008)
        for dz, r in ((-0.0160, 0.0036), (-0.0235, 0.0028)):
            for k in range(6):
                a0, a1 = -1 + k / 3, -1 + (k + 1) / 3
                q = lambda a: (s * (0.0370 + 0.0190 * a), -0.0890 + 0.013 * a * a + (0.004 if dz < -0.02 else 0.0) + 0.004 * a, 0.010 + dz + 0.0070 * a * a)    # noqa: B023, E731
                F.add(F.cap(q(a0), q(a1), r * (1 - 0.5 * a0 * a0), r * (1 - 0.5 * a1 * a1)), 0.0035)
    H = 0.0450                                                  # half the mouth
    lip = lambda X: -0.0540 + 9.5 * X * X    # noqa: E731
    w = np.exp(-(x / (H * 1.02)) ** 6)
    for dz, r in ((0.0034, 0.0036), (-0.0040, 0.0042)):
        cy = -0.0925 + 9.0 * x * x
        F.add(np.sqrt((y - cy) ** 2 * 0.55 + (z - lip(x) - dz) ** 2) - r * w * 0.95 + 0.004 * (1 - w), 0.0035)
    F.cut(np.maximum(np.maximum(np.abs(z - lip(x)) - 0.0012, ax - H), np.maximum(y + 0.036, -(y + 0.118))), 0.0010)
    F.cut(np.maximum(((x / (H * 0.94)) ** 2 + ((y + 0.052) / 0.0300) ** 2 + ((z - lip(np.minimum(ax, H))) / 0.0135) ** 2) - 1, 0) * 0.012 - 0.0001 + 0.012 * (np.minimum(((x / (H * 0.94)) ** 2 + ((y + 0.052) / 0.0300) ** 2 + ((z - lip(np.minimum(ax, H))) / 0.0135) ** 2) - 1, 0)), 0.002)
    near = lambda c, r: np.exp(-(((F.P - V(*c)) / V(*r)) ** 2).sum(-1))    # noqa: E731
    F.d += (0.00100 * np.sin((z - 0.9 * x * x * 5) * 620 + 1.3 * np.sin(x * 70)) * near((0, -0.08, 0.064), (0.055, 0.06, 0.020))
            + 0.00090 * np.sin(z * 760 + 30 * ax) * near((0, -0.106, 0.010), (0.016, 0.03, 0.016))
            + 0.00090 * np.sin((ax * 0.9 - z * 0.5) * 640) * (near((0.060, -0.055, -0.030), (0.016, 0.04, 0.026)) + near((-0.060, -0.055, -0.030), (0.016, 0.04, 0.026)))
            + 0.00055 * np.sin(x * 310 + 2 * np.sin(z * 90)) * np.sin(z * 290 + 2 * np.sin(y * 80)) * np.sin(y * 300))
    v, f, n = F.mesh()
    x, y, z = v.T
    ax = np.abs(x)
    sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))    # noqa: E731
    lp = lip(np.minimum(ax, H))
    side = sm((ax - (H - 0.003)) / 0.018)
    j = np.where(z < lp, 1.0 - 0.80 * np.clip(ax / H, 0, 1) ** 2.4 * np.exp(-((z - lp) / 0.014) ** 2), 0.0) * (1 - side) + side * sm((lp + 0.004 - z) / 0.050)
    j *= sm((0.004 - y) / 0.045) * sm((z + 0.160) / 0.040)
    j *= 1 - 0.85 * sm((-0.100 - z) / 0.030) * sm((y + 0.070) / 0.040)
    g = lambda cx, cy, cz, r: np.exp(-(((ax - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / r ** 2))    # noqa: E731
    sg = np.sign(x)
    c, ch = g(0.047, -0.070, float(lip(0.045)), 0.0190), g(0.056, -0.060, -0.010, 0.024)
    sv = np.stack([sg * (0.0095 * c + 0.0020 * ch), 0.0060 * c - 0.0045 * ch, 0.0135 * c + 0.0065 * ch], 1)
    e = np.stack([ax - 0.0370, y + 0.0700, z - 0.0100], 1)
    r = np.sqrt((e ** 2).sum(1))
    l = (r < 0.0228) * (r > 0.0176) * (e[:, 1] < 0.0) * sm((e[:, 2] + 0.0004) / 0.0040) * sm((0.0240 - np.abs(e[:, 0])) / 0.007) * sm((0.0195 - e[:, 2]) / 0.007)
    inner = (np.abs(z - lp) < 0.015) * (ax < H) * (y > -0.089 + 9.0 * x * x + 0.004) * (y < -0.02)
    sock = np.exp(-((ax - 0.037) / 0.026) ** 2 - ((z - 0.010) / 0.020) ** 2) * (y < -0.03)
    red = 0.9 * g(0.0, -0.118, -0.018, 0.018) + 0.9 * np.exp(-((z - lp) / 0.006) ** 2) * (ax < H) * (y < -0.055)
    save("goblin", v, f, dict(j=j, sm=sv, l=l, c=np.stack([np.clip(0.55 * sock + 1.0 * inner, 0, 1), np.clip(red, 0, 1), inner * 1.0], 1)))

def horse():
    """A horse's skull, about 0.60 m long, the muzzle towards -Y; the lower jaw is a mesh of its own (hinge at 0, 0.135, -0.045)."""
    F = Field((-0.135, -0.350, -0.150), (0.135, 0.290, 0.150), 0.0026)
    # brain case, forehead, the long nose
    F.add(F.ell((0, 0.185, 0.030), (0.056, 0.090, 0.056)))
    F.add(F.cap((0, 0.215, 0.050), (0, 0.262, 0.052), 0.026, 0.020), 0.020)                      # the crest at the back
    F.add(F.ell((0, 0.075, 0.034), (0.084, 0.092, 0.050)), 0.030)
    F.add(F.ell((0, 0.000, 0.022), (0.072, 0.100, 0.050)), 0.030)
    F.add(F.cap((0, 0.020, 0.024), (0, -0.215, -0.014), 0.050, 0.028), 0.028)
    F.add(F.cap((0, 0.040, -0.024), (0, -0.150, -0.046), 0.052, 0.036), 0.030)                   # the upper jaw, deep at the back
    both(lambda s: F.add(F.cap((s * 0.034, 0.050, -0.050), (s * 0.030, -0.105, -0.062), 0.022, 0.018), 0.018))
    both(lambda s: F.add(F.cap((s * 0.022, -0.150, -0.050), (s * 0.026, -0.300, -0.066), 0.0165, 0.0150), 0.020))      # the bones that carry the front teeth
    F.add(F.ell((0, -0.298, -0.064), (0.038, 0.026, 0.021)), 0.014)
    F.add(F.cap((0, -0.150, 0.004), (0, -0.248, -0.016), 0.0190, 0.0065), 0.014)                 # the tip of the nose bone, over nothing
    # the ridge of the cheek and the ring round the eye
    both(lambda s: F.add(F.cap((s * 0.050, -0.070, -0.026), (s * 0.090, 0.075, -0.020), 0.0085, 0.0115), 0.014))
    both(lambda s: F.add(F.cap((s * 0.090, 0.075, -0.020), (s * 0.094, 0.165, -0.008), 0.0110, 0.0100), 0.012))
    both(lambda s: F.add(F.cap((s * 0.094, 0.165, -0.008), (s * 0.062, 0.205, 0.002), 0.0100, 0.0120), 0.014))
    ring = [(0.078, 0.020, 0.030), (0.092, 0.050, 0.060), (0.096, 0.088, 0.060), (0.098, 0.116, 0.034), (0.098, 0.112, -0.002), (0.092, 0.080, -0.020), (0.080, 0.040, -0.014), (0.076, 0.018, 0.008)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        both(lambda s: F.add(F.cap((s * a[0], a[1], a[2]), (s * b[0], b[1], b[2]), 0.0105, 0.0105), 0.010))
    # hollows
    both(lambda s: F.cut(F.ell((s * 0.092, 0.068, 0.021), (0.040, 0.036, 0.031)), 0.007))
    both(lambda s: F.cut(F.ell((s * 0.088, 0.150, 0.030), (0.026, 0.038, 0.030)), 0.012))        # behind the eye
    both(lambda s: F.cut(F.ell((s * 0.082, -0.060, 0.022), (0.034, 0.080, 0.026)), 0.020))       # the flat of the nose
    both(lambda s: F.cut(F.ell((s * 0.021, -0.214, -0.026), (0.0165, 0.062, 0.0165)), 0.006))    # the nose
    F.cut(F.ell((0, -0.238, -0.036), (0.030, 0.050, 0.014)), 0.008)
    F.cut(F.ell((0, -0.080, -0.085), (0.017, 0.190, 0.022)), 0.010)                              # the roof of the mouth
    both(lambda s: F.cut(F.ell((s * 0.052, -0.115, -0.012), (0.0040, 0.0060, 0.0040)), 0.003))
    # sutures
    y = F.P[..., 1]
    F.d += 0.0016 * np.exp(-(F.P[..., 0] / 0.0016) ** 2) * (F.P[..., 2] > -0.005)
    F.d += 0.0013 * np.exp(-((y - 0.020 + 0.05 * np.abs(F.P[..., 0]) + 0.003 * np.sin(F.P[..., 0] * 700)) / 0.0018) ** 2) * (F.P[..., 2] > 0.0)
    rng = np.random.default_rng(8)
    for i in range(6):                                          # the front teeth, long and yellow
        a = (i - 2.5) / 2.5
        x, yy = 0.030 * np.sin(a * 1.15), -0.318 + 0.030 * (1 - np.cos(a * 1.25))
        F.add(F.cap((x, yy + 0.016, -0.074), (x * 1.04, yy - 0.004, -0.104 + rng.uniform(-0.0015, 0.0015)), 0.0062, 0.0056), 0.0014)
    for i in range(6):                                          # the grinders
        yy = 0.045 - 0.0285 * i
        both(lambda s: F.add(F.ell((s * (0.038 - 0.0012 * i), yy, -0.080 + rng.uniform(-0.001, 0.001)), (0.0100, 0.0135, 0.0190)), 0.0016))
    P = F.P
    F.d += 0.0008 * np.sin(P[..., 0] * 90 + 3 * np.sin(P[..., 2] * 40)) * np.sin(P[..., 1] * 80 + 2 * np.sin(P[..., 0] * 60)) * np.sin(P[..., 2] * 85)
    v, f, n = F.mesh()
    save("horse", v, f, dict())
    # the lower jaw
    F = Field((-0.115, -0.340, -0.265), (0.115, 0.190, 0.015), 0.0026)
    both(lambda s: F.add(F.cap((s * 0.020, -0.255, -0.128), (s * 0.034, -0.110, -0.138), 0.0175, 0.0200), 0.016))
    both(lambda s: F.add(F.cap((s * 0.034, -0.110, -0.138), (s * 0.052, 0.040, -0.160), 0.0200, 0.0230), 0.016))
    both(lambda s: F.add(F.ell((s * 0.062, 0.095, -0.155), (0.0125, 0.066, 0.076)), 0.022))
    both(lambda s: F.add(F.cap((s * 0.066, 0.125, -0.110), (s * 0.078, 0.135, -0.040), 0.0150, 0.0105), 0.018))
    both(lambda s: F.add(F.cap((s * 0.062, 0.085, -0.090), (s * 0.066, 0.092, -0.028), 0.0110, 0.0060), 0.014))
    F.add(F.ell((0, -0.268, -0.128), (0.034, 0.036, 0.018)), 0.016)
    F.add(F.cap((-0.016, -0.215, -0.132), (0.016, -0.215, -0.132), 0.0150, 0.0150), 0.012)
    both(lambda s: F.cut(F.ell((s * 0.082, 0.100, -0.150), (0.012, 0.040, 0.048)), 0.010))
    for i in range(6):
        a = (i - 2.5) / 2.5
        x, yy = 0.029 * np.sin(a * 1.15), -0.312 + 0.030 * (1 - np.cos(a * 1.25))
        F.add(F.cap((x, yy + 0.018, -0.128), (x * 1.04, yy - 0.004, -0.108 + rng.uniform(-0.0015, 0.0015)), 0.0060, 0.0054), 0.0014)
    for i in range(6):
        yy = 0.045 - 0.0285 * i
        both(lambda s: F.add(F.ell((s * (0.040 - 0.0014 * i), yy, -0.114 + rng.uniform(-0.001, 0.001)), (0.0090, 0.0135, 0.0160)), 0.0016))
    P = F.P
    F.d += 0.0007 * np.sin(P[..., 0] * 90 + 3 * np.sin(P[..., 2] * 40)) * np.sin(P[..., 1] * 80 + 2 * np.sin(P[..., 0] * 60)) * np.sin(P[..., 2] * 85)
    v, f, n = F.mesh()
    save("horsejaw", v, f, dict())



def passenger():
    """The one in the back seat: a head that is too long, no hair, no ears to speak of, deep eyes and a thin shut mouth. c = (hollow, damp, line)."""
    F = Field((-0.098, -0.128, -0.326), (0.098, 0.128, 0.176), 0.00150)
    x, y, z = (F.P[..., i] for i in range(3))
    ax = np.abs(x)
    F.add(F.ell((0, 0.022, 0.066), (0.071, 0.092, 0.096)))
    F.add(F.ell((0, -0.026, 0.020), (0.059, 0.058, 0.070)), 0.024)
    F.add(F.ell((0, -0.034, -0.052), (0.043, 0.040, 0.066)), 0.024)
    F.add(F.cap((0, -0.050, -0.098), (0, -0.058, -0.132), 0.0215, 0.0150), 0.016)             # a long narrow chin
    both(lambda s: F.add(F.cap((s * 0.046, 0.000, -0.050), (s * 0.018, -0.050, -0.116), 0.0110, 0.0100), 0.018))
    both(lambda s: F.add(F.cap((s * 0.052, -0.026, -0.014), (s * 0.029, -0.066, -0.026), 0.0100, 0.0085), 0.016))
    both(lambda s: F.cut(F.ell((s * 0.066, -0.052, -0.064), (0.0230, 0.0330, 0.0380)), 0.018))
    both(lambda s: F.cut(F.ell((s * 0.086, -0.030, 0.040), (0.0200, 0.0400, 0.0360)), 0.016))
    both(lambda s: F.add(F.cap((s * 0.010, -0.079, 0.0330), (s * 0.050, -0.054, 0.0370), 0.0080, 0.0070), 0.012))
    both(lambda s: F.cut(F.ell((s * 0.0300, -0.094, 0.0120), (0.0215, 0.0300, 0.0190)), 0.010))
    F.add(F.cap((0, -0.078, 0.022), (0, -0.0900, -0.024), 0.0062, 0.0078), 0.010)              # hardly a nose
    both(lambda s: F.cut(F.cap((s * 0.0034, -0.0990, -0.0320), (s * 0.0056, -0.0940, -0.0215), 0.0022, 0.0014), 0.0025))
    for s in (-1, 1):
        e = (s * 0.0300, -0.0600, 0.0110)
        F.add(F.ell(e, (0.0196,) * 3), 0.004)
        F.cut(F.ell((s * 0.0300, -0.0820, 0.0110), (0.0165, 0.0170, 0.0100)), 0.0022)
        F.cut(F.ell(e, (0.0176,) * 3), 0.0008)
    lip = lambda X: -0.0660 - 6.0 * X * X    # noqa: E731
    F.cut(np.maximum(np.sqrt(((z - lip(x)) / 0.0011) ** 2 + ((y + 0.0830 - 7.0 * x * x) / 0.0150) ** 2) * 0.0011 - 0.0011, ax - 0.0300), 0.0030)
    F.add(F.cap((0, 0.016, -0.060), (0, 0.050, -0.420), 0.0330, 0.0360), 0.020)               # the neck, and its cords
    both(lambda s: F.add(F.cap((s * 0.040, 0.020, -0.040), (s * 0.014, 0.006, -0.420), 0.0090, 0.0095), 0.012))
    both(lambda s: F.add(F.cap((s * 0.0085, -0.006, -0.110), (s * 0.0075, 0.006, -0.420), 0.0080, 0.0080), 0.010))
    both(lambda s: F.cut(F.ell((s * 0.0725, 0.012, 0.004), (0.0080, 0.0085, 0.0130)), 0.0060))    # a hollow where an ear would be
    near = lambda c, r: np.exp(-(((F.P - V(*c)) / V(*r)) ** 2).sum(-1))    # noqa: E731
    F.d += (0.00045 * np.sin((z - 4.0 * x * x) * 560) * near((0, -0.075, 0.070), (0.050, 0.05, 0.022)) + 0.00025 * np.sin((ax * 0.8 - z * 0.7) * 600) * near((0, -0.07, -0.055), (0.060, 0.04, 0.040))
            + 0.00025 * np.sin(z * 420 + 40 * ax) * near((0, 0.0, -0.200), (0.08, 0.09, 0.10)) + 0.00040 * np.sin(x * 330 + 2 * np.sin(z * 90)) * np.sin(z * 300 + 2 * np.sin(y * 80)) * np.sin(y * 310))
    v, f, n = F.mesh()
    x, y, z = v.T
    ax = np.abs(x)
    sock = np.exp(-((ax - 0.030) / 0.022) ** 2 - ((z - 0.011) / 0.018) ** 2) * (y < -0.03)
    line = np.exp(-((z - lip(np.minimum(ax, 0.034))) / 0.0045) ** 2) * (ax < 0.034) * (y < -0.055)
    save("passenger", v, f, dict(c=np.stack([np.clip(sock + 0.5 * np.exp(-((ax - 0.055) / 0.02) ** 2 - ((z + 0.064) / 0.03) ** 2) * (y < -0.01), 0, 1), np.clip(line, 0, 1), np.clip(line, 0, 1)], 1)))


def weld(v, f, nr, eps):
    """Marching cubes leaves slivers whose shading shows as dark dots: points closer than eps become one."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    p = cKDTree(v).query_pairs(eps, output_type="ndarray")
    n, lab = connected_components(coo_matrix((np.ones(len(p)), (p[:, 0], p[:, 1])), shape=(len(v),) * 2), directed=False)
    k = np.bincount(lab, minlength=n)
    w = np.stack([np.bincount(lab, v[:, i], n) / k for i in range(3)], 1)
    g = lab[f]
    g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]
    m = np.stack([np.bincount(lab, nr[:, i], n) for i in range(3)], 1)
    m /= np.linalg.norm(m, axis=1)[:, None] + 1e-9
    e = np.concatenate([g[:, (0, 1)], g[:, (1, 2)], g[:, (2, 0)]])
    e = np.concatenate([e, e[:, ::-1]])
    A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)).tocsr()
    dg = np.asarray(A.sum(1))
    for _ in range(8):                                          # slide the points along the surface until the triangles are even
        d = A @ w / np.maximum(dg, 1) - w
        w = w + 0.5 * (d - m * (d * m).sum(1)[:, None])
    return w.astype(np.float32), g


def lady(old=0, lad=0):
    """The wife in EP42, twice: lady() is thirty, lady(1) is seventy, the same bones. The neck runs down into the shoulders, whole and smooth.
    lad=1: a man of thirty with a heavier jaw and brow, hollow cheeks and thin lips (the deacon in EP43)."""
    H_ = float(os.environ.get("LADY_H", 0.00135))                # coarser for a quick look
    F = Field((-0.190, -0.128, -0.322), (0.190, 0.128, 0.128), H_)
    x, y, z = (F.P[..., i] for i in range(3))
    ax = np.abs(x)
    F.add(F.ell((0, 0.018, 0.034), (0.0755, 0.0960, 0.0880)))
    F.add(F.ell((0, -0.026, -0.030), (0.0560, 0.0590, 0.0760)), 0.022)
    both(lambda s: F.add(F.cap((s * 0.0410, -0.002, -0.056), (s * 0.0110, -0.0620, -0.0970), 0.0125, 0.0115), 0.026))
    F.add(F.ell((0, -0.0735, -0.0985), (0.0150, 0.0135, 0.0120)), 0.016)                     # chin
    F.add(F.ell((0, -0.066, -0.062), (0.0300, 0.0270, 0.0270)), 0.014)
    both(lambda s: F.add(F.ell((s * 0.0360, -0.0600, -0.0250), (0.0215, 0.0180, 0.0190)), 0.028))   # cheeks
    if lad:
        both(lambda s: F.add(F.cap((s * 0.0450, 0.004, -0.056), (s * 0.0135, -0.0620, -0.0995), 0.0140, 0.0120), 0.020))    # the jaw, square
        F.add(F.ell((0, -0.0750, -0.1020), (0.0165, 0.0135, 0.0135)), 0.012)
        both(lambda s: F.add(F.cap((s * 0.0560, -0.0350, -0.0190), (s * 0.0390, -0.0650, -0.0230), 0.0100, 0.0080), 0.016))    # cheekbones
    both(lambda s: F.cut(F.ell((s * (0.0660 if not lad else 0.0630), -0.0690, -0.0600), (0.0120, 0.0190, 0.0260)), 0.034 if not old else 0.026))
    # the neck, long, a little forward at the top, and the slope of the shoulders
    F.add(F.cap((0, 0.022, -0.050), (0, 0.040, -0.235), 0.0400, 0.0425), 0.022)
    F.add(F.cap((0, 0.010, -0.075), (0, 0.022, -0.220), 0.0350, 0.0400), 0.020)
    if lad:
        F.add(F.cap((0, 0.018, -0.060), (0, 0.030, -0.235), 0.0440, 0.0480), 0.020)
        F.add(F.ell((0, -0.0290, -0.1500), (0.0070, 0.0095, 0.0110)), 0.016)
    both(lambda s: F.add(F.cap((s * 0.030, 0.046, -0.215), (s * 0.150, 0.046, -0.290), 0.0300, 0.0400), 0.045))
    F.add(F.ell((0, 0.020, -0.330), (0.150, 0.078, 0.075)), 0.045)
    both(lambda s: F.add(F.cap((s * 0.0430, 0.008, -0.070), (s * 0.0110, -0.0170, -0.238), 0.0085, 0.0070), 0.016))   # the two long muscles
    both(lambda s: F.add(F.cap((s * 0.0140, -0.0310, -0.2560), (s * 0.1200, 0.012, -0.2520), 0.0062, 0.0050), 0.026))  # collarbones
    F.cut(F.ell((0, -0.0420, -0.2380), (0.0105, 0.0120, 0.0110)), 0.014)
    both(lambda s: F.add(F.cap((s * 0.0150, 0.0520, -0.050), (s * 0.0200, 0.0690, -0.230), 0.0085, 0.0100), 0.022))    # the nape
    F.add(F.ell((0, 0.0830, -0.2300), (0.0080, 0.0060, 0.0100)), 0.014)
    # brow, sockets, nose
    both(lambda s: F.add(F.cap((s * 0.0100, -0.0815, 0.0250), (s * 0.0400, -0.0640, 0.0290), 0.0062, 0.0030), 0.026))
    both(lambda s: F.cut(F.ell((s * 0.0300, -0.1030, 0.0080), (0.0200, 0.0180, 0.0150)), 0.016))
    if lad:                                                     # a straight, heavy brow and a longer nose
        both(lambda s: F.add(F.cap((s * 0.0080, -0.0855, 0.0215), (s * 0.0440, -0.0650, 0.0250), 0.0082, 0.0046), 0.016))
        F.add(F.cap((0, -0.0850, 0.0170), (0, -0.1000, -0.0170), 0.0058, 0.0066), 0.011)
        F.add(F.ell((0, -0.1010, -0.0232), (0.0080, 0.0088, 0.0076)), 0.009)
        both(lambda s: F.add(F.ell((s * 0.0096, -0.0885, -0.0232), (0.0045, 0.0078, 0.0050)), 0.008))
    F.add(F.cap((0, -0.0795, 0.0200), (0, -0.0965, -0.0150), 0.0046, 0.0052), 0.013)
    F.add(F.ell((0, -0.0990, -0.0222), (0.0064, 0.0078, 0.0070)), 0.010)
    both(lambda s: F.add(F.ell((s * 0.0080, -0.0880, -0.0222), (0.0038, 0.0070, 0.0042)), 0.008))
    both(lambda s: F.cut(F.ell((s * 0.0046, -0.0925, -0.0300), (0.0020, 0.0042, 0.0022)), 0.0026))
    for s in (-1, 1):                                           # small ears, close to the head
        F.add(F.ell((s * 0.0755, 0.0140, -0.0060), (0.0070, 0.0165, 0.0275)), 0.006)
        F.cut(F.ell((s * 0.0835, 0.0080, -0.0020), (0.0070, 0.0095, 0.0165)), 0.004)
        F.add(F.ell((s * 0.0735, 0.0050, -0.0300), (0.0055, 0.0070, 0.0075)), 0.005)
        F.add(F.ell((s * 0.0765, -0.0015, -0.0080), (0.0035, 0.0045, 0.0060)), 0.003)
        # lids
        e = (s * 0.0300, -0.0715, 0.0070)
        F.add(F.ell(e, (0.0160,) * 3), 0.0045)
        F.cut(F.cap((s * 0.0180, -0.0915, 0.0040), (s * 0.0425, -0.0820, 0.0066), 0.0024, 0.0022), 0.0014)
        F.cut(F.ell((s * 0.0302, -0.0885, 0.0064), (0.0130, 0.0150, 0.0052)), 0.0016)
        F.cut(F.ell(e, (0.0139,) * 3), 0.0008)
        fold = lambda a: (s * (0.0300 + 0.0155 * a), -0.0880 + 0.0105 * a * a + 0.0025 * a, 0.0186 - 0.0072 * a * a - 0.0006 * a)    # noqa: B023, E731

        def clear(p):                                           # never so deep that the lid breaks
            d = np.array(p) - np.array(e)                       # noqa: B023
            return tuple(np.array(e) + d * max(1.0, 0.0186 / np.linalg.norm(d)))    # noqa: B023
        for k in range(8):
            a0, a1 = -1 + k / 4, -1 + (k + 1) / 4
            F.cut(F.cap(clear(fold(a0)), clear(fold(a1)), 0.0007), 0.0026)
        if old:
            for r, dz in ((0.0030, -0.0135), (0.0024, -0.0195)):
                for k in range(6):
                    a0, a1 = -1 + k / 3, -1 + (k + 1) / 3
                    q = lambda a: (s * (0.0305 + 0.0150 * a), -0.0850 + 0.010 * a * a + (0.004 if dz < -0.015 else 0.0) + 0.0030 * a, 0.007 + dz + 0.0055 * a * a)    # noqa: B023, E731
                    F.add(F.cap(q(a0), q(a1), r * (1 - 0.4 * a0 * a0), r * (1 - 0.4 * a1 * a1)), 0.0040)
            for k in range(5):
                a = -0.75 + 0.36 * k
                F.cut(F.cap((s * 0.0490, -0.0670, 0.006 + 0.004 * a), (s * 0.0650, -0.0440, 0.006 + 0.021 * a), 0.0007, 0.0004), 0.0028)
            F.cut(F.cap((s * 0.0185, -0.0920, -0.0280), (s * 0.0320, -0.0815, -0.0600), 0.0012, 0.0016), 0.006)
            F.cut(F.cap((s * 0.0320, -0.0815, -0.0600), (s * 0.0290, -0.0740, -0.0880), 0.0016, 0.0008), 0.006)
            F.add(F.ell((s * 0.0350, -0.0480, -0.0880), (0.0130, 0.0170, 0.0120)), 0.016)      # the jaw has softened
            F.add(F.cap((s * 0.0120, -0.0290, -0.1050), (s * 0.0100, -0.0160, -0.2350), 0.0050, 0.0050), 0.016)
    # the mouth: full lips, a bow in the upper one
    lip = lambda X: -0.0620 + 0.0013 * np.cos(X * 190) - 0.6 * X * X    # noqa: E731
    w = np.exp(-(x / 0.0225) ** 4)
    k_ = 0.72 if old else 0.66 if lad else 1.0
    bow = 0.0009 * np.exp(-((ax - 0.0062) / 0.0035) ** 2) - 0.0008 * np.exp(-(x / 0.0026) ** 2)
    bow = bow * (0.4 if lad else 1.0)
    for dz, r in ((0.0040, 0.0043 * k_), (-0.0050, 0.0054 * k_)):
        cy = -0.0895 + 11.0 * x * x + (0.0012 if dz > 0 else 0.0004)
        rr = (r + (bow if dz > 0 else 0)) * w
        F.add(np.sqrt((y - cy) ** 2 * 0.60 + (z - lip(x) - dz * (0.35 + 0.65 * w)) ** 2) - rr * 0.95 + 0.004 * (1 - w), 0.0030)
    F.cut(np.maximum(np.maximum(np.abs(z - lip(x)) - 0.0010, ax - 0.0225), np.maximum(y + 0.040, -(y + 0.115))), 0.0009)
    F.cut(F.ell((0, -0.063, -0.0620), (0.0185, 0.0180, 0.0110)), 0.002)
    F.cut(F.cap((0, -0.0935, -0.0360), (0, -0.0925, -0.0500), 0.0014, 0.0018), 0.0045)        # the groove under the nose
    F.cut(F.ell((0, -0.0890, -0.0795), (0.0120, 0.0060, 0.0040)), 0.010)
    near = lambda c, r: np.exp(-(((F.P - V(*c)) / V(*r)) ** 2).sum(-1))    # noqa: E731
    front = 1 / (1 + np.exp((y + 0.035) / 0.010))
    if old:
        F.d += front * (0.00036 * np.sin(x * 1450 + 1.5 * np.sin(z * 200)) * (near((0, -0.092, -0.0510), (0.020, 0.03, 0.0070)) + near((0, -0.092, -0.0745), (0.020, 0.03, 0.0065)))
                        + 0.00060 * np.sin((z - 0.9 * x * x * 6) * 780 + 1.3 * np.sin(x * 70)) * near((0, -0.08, 0.058), (0.048, 0.05, 0.020))
                        + 0.00026 * np.sin((ax * 0.75 + z * 0.66) * 760 + 1.2 * np.sin(z * 150)) * (near((0.047, -0.053, -0.046), (0.016, 0.04, 0.028)) + near((-0.047, -0.053, -0.046), (0.016, 0.04, 0.028))))
        for z0, dp in ((-0.122, 0.0006), (-0.204, 0.0005)):                                    # two soft creases; none where the ribbon sits
            F.d += dp * np.exp(-((z - z0 + 0.10 * (y - 0.02) + 0.002 * np.sin(x * 60 + z0 * 900)) / 0.0024) ** 2) * near((0, -0.02, z0), (0.070, 0.055, 0.03))
    v, f, n = F.mesh()
    v, f = weld(v, f, n, H_ * 0.30)
    x, y, z = v.T
    ax = np.abs(x)
    sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))    # noqa: E731
    infront = sm((-0.005 - y) / 0.045)
    side = sm((ax - 0.0205) / 0.016)
    j = np.where(z < lip(x), 1.0 - 0.75 * np.clip(ax / 0.0212, 0, 1) ** 2.2 * np.exp(-((z - lip(x)) / 0.012) ** 2), 0.0) * (1 - side) + side * sm((lip(np.minimum(ax, 0.03)) + 0.020 - z) / 0.050)
    j *= infront * sm((z + 0.150) / 0.040)
    j *= 1 - 0.80 * sm((-0.100 - z) / 0.025) * sm((y + 0.075) / 0.035)
    g = lambda cx, cy, cz, r: np.exp(-(((ax - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / r ** 2))    # noqa: E731
    sg = np.sign(x)
    c, ch = g(0.0235, -0.083, -0.062, 0.0150), g(0.042, -0.068, -0.028, 0.022)
    sv = np.stack([sg * (0.0100 * c + 0.0018 * ch), 0.0060 * c - 0.0040 * ch, 0.0100 * c + 0.0050 * ch], 1)
    e = np.stack([ax - 0.0300, y + 0.0715, z - 0.0070], 1)
    r = np.sqrt((e ** 2).sum(1))
    l = (r < 0.0178) * (r > 0.0132) * (e[:, 1] < 0.0) * sm((e[:, 2] + 0.0002) / 0.0030) * sm((0.0190 - np.abs(e[:, 0])) / 0.006) * sm((0.0150 - e[:, 2]) / 0.006)
    inner = (y > -0.089) * (np.abs(z + 0.0620) < 0.013) * (ax < 0.0212) * (y > -0.0855 + 11 * x * x + 0.004) * (y < -0.03)
    sock = np.exp(-((ax - 0.0305) / 0.021) ** 2 - ((z - 0.010) / 0.015) ** 2) * (y < -0.03)
    lips = np.exp(-((z - lip(np.minimum(ax, 0.022)) + 0.0006) / (0.0078 * k_ + 0.0008)) ** 4) * np.exp(-(ax / 0.0212) ** 6) * (y < -0.070)
    blush = 0.16 * g(0.0, -0.103, -0.021, 0.013) + 0.42 * g(0.043, -0.066, -0.026, 0.020) + 0.22 * g(0.077, 0.012, -0.010, 0.026)
    col = np.stack([np.clip((0.30 if old else 0.16) * sock + 1.0 * inner, 0, 1), np.clip(blush + (0.74 if not lad else 0.40) * lips, 0, 1), inner * 1.0], 1)
    save("deacon" if lad else "ladyold" if old else "lady", v, f, dict(j=j, sm=sv, l=l, c=col))
    print("lady", old, len(v))


def ladyold():
    lady(1)


def deacon():
    lady(0, 1)


def baby(old=0):
    """EP44: six months old, round, a big forehead, a button nose. baby(1) is what sits in his cradle when it laughs: the same head, a few hundred years on it.
    Same size and the same eyes as lady(), so that ruban.Head can move it; the figure scales it down."""
    H_ = float(os.environ.get("LADY_H", 0.00135))
    F = Field((-0.105, -0.118, -0.182), (0.105, 0.140, 0.146), H_)
    x, y, z = (F.P[..., i] for i in range(3))
    ax = np.abs(x)
    LZ, MW = -0.0425, 0.0175                                    # the mouth: height, half width
    F.add(F.ell((0, 0.026, 0.036), (0.0850, 0.1020, 0.0820)))
    F.add(F.ell((0, -0.034, 0.038), (0.0640, 0.0520, 0.0480)), 0.020)                         # forehead
    F.add(F.ell((0, -0.020, -0.022), (0.0640, 0.0570, 0.0500)), 0.024)
    both(lambda s: F.add(F.ell((s * 0.0380, -0.0545, -0.0265), (0.0265, 0.0235, 0.0220)), 0.026))   # cheeks, full
    F.add(F.ell((0, -0.0720, -0.0645), (0.0130, 0.0115, 0.0092)), 0.014)                      # chin
    F.add(F.ell((0, -0.0400, -0.0730), (0.0340, 0.0300, 0.0150)), 0.020)                      # and the one below it
    F.add(F.ell((0, -0.0660, -0.0425), (0.0280, 0.0235, 0.0205)), 0.016)
    F.add(F.cap((0, 0.012, -0.060), (0, 0.022, -0.180), 0.0360, 0.0400), 0.022)
    both(lambda s: F.cut(F.ell((s * 0.0300, -0.1040, 0.0075), (0.0190, 0.0165, 0.0135)), 0.016))
    F.add(F.cap((0, -0.0790, 0.0120), (0, -0.0880, -0.0110), 0.0040, 0.0052), 0.013)
    F.add(F.ell((0, -0.0930, -0.0165), (0.0082, 0.0074, 0.0066)), 0.009)
    both(lambda s: F.add(F.ell((s * 0.0082, -0.0860, -0.0172), (0.0040, 0.0060, 0.0040)), 0.007))
    both(lambda s: F.cut(F.ell((s * 0.0044, -0.0890, -0.0232), (0.0018, 0.0036, 0.0019)), 0.0024))
    for s in (-1, 1):
        F.add(F.ell((s * 0.0810, 0.0160, -0.0080), (0.0070, 0.0160, 0.0240)), 0.006)
        F.cut(F.ell((s * 0.0890, 0.0100, -0.0050), (0.0070, 0.0090, 0.0140)), 0.004)
        e = (s * 0.0300, -0.0715, 0.0070)
        F.add(F.ell(e, (0.0162,) * 3), 0.0060)
        F.cut(F.cap((s * 0.0180, -0.0915, 0.0040), (s * 0.0425, -0.0820, 0.0058), 0.0024, 0.0022), 0.0014)
        F.cut(F.ell((s * 0.0302, -0.0885, 0.0066), (0.0132, 0.0150, 0.0058 if old else 0.0074)), 0.0018)
        F.cut(F.ell(e, (0.0139,) * 3), 0.0008)
        fold = lambda a: (s * (0.0300 + 0.0150 * a), -0.0880 + 0.0105 * a * a + 0.0025 * a, 0.0182 - 0.0066 * a * a)    # noqa: B023, E731

        def clear(p):
            d = np.array(p) - np.array(e)                       # noqa: B023
            return tuple(np.array(e) + d * max(1.0, 0.0188 / np.linalg.norm(d)))    # noqa: B023
        for k in range(8):
            a0, a1 = -1 + k / 4, -1 + (k + 1) / 4
            F.cut(F.cap(clear(fold(a0)), clear(fold(a1)), 0.0006), 0.0026)
        if old:
            for r, dz in ((0.0030, -0.0135), (0.0025, -0.0190)):                              # bags
                for k in range(6):
                    a0, a1 = -1 + k / 3, -1 + (k + 1) / 3
                    q = lambda a: (s * (0.0305 + 0.0150 * a), -0.0850 + 0.010 * a * a + (0.004 if dz < -0.015 else 0.0) + 0.0030 * a, 0.007 + dz + 0.0055 * a * a)    # noqa: B023, E731
                    F.add(F.cap(q(a0), q(a1), r * (1 - 0.4 * a0 * a0), r * (1 - 0.4 * a1 * a1)), 0.0040)
            for k in range(6):                                  # crow's feet
                a = -0.90 + 0.34 * k
                F.cut(F.cap((s * 0.0490, -0.0690, 0.006 + 0.004 * a), (s * 0.0690, -0.0440, 0.006 + 0.024 * a), 0.0009, 0.0004), 0.0030)
            F.cut(F.cap((s * 0.0165, -0.0900, -0.0205), (s * 0.0275, -0.0835, -0.0425), 0.0014, 0.0018), 0.006)
            F.cut(F.cap((s * 0.0275, -0.0835, -0.0425), (s * 0.0240, -0.0760, -0.0620), 0.0018, 0.0008), 0.006)
            F.cut(F.cap((s * 0.0045, -0.0880, 0.0180), (s * 0.0075, -0.0870, 0.0330), 0.0009, 0.0004), 0.004)
    lip = lambda X: LZ + 0.0014 * np.cos(X * 215) - 0.9 * X * X    # noqa: E731
    w = np.exp(-(x / MW) ** 4)
    k_ = 0.80 if old else 1.0
    bow = 0.0010 * np.exp(-((ax - 0.0056) / 0.0032) ** 2) - 0.0008 * np.exp(-(x / 0.0024) ** 2)
    for dz, r in ((0.0038, 0.0044 * k_), (-0.0044, 0.0050 * k_)):
        cy = -0.0875 + 13.0 * x * x + (0.0012 if dz > 0 else 0.0004)
        rr = (r + (bow if dz > 0 else 0)) * w
        F.add(np.sqrt((y - cy) ** 2 * 0.60 + (z - lip(x) - dz * (0.35 + 0.65 * w)) ** 2) - rr * 0.95 + 0.004 * (1 - w), 0.0030)
    F.cut(np.maximum(np.maximum(np.abs(z - lip(x)) - 0.0010, ax - MW), np.maximum(y + 0.040, -(y + 0.115))), 0.0009)
    F.cut(F.ell((0, -0.061, LZ), (0.0165, 0.0180, 0.0105)), 0.002)
    F.cut(F.cap((0, -0.0900, -0.0255), (0, -0.0900, -0.0335), 0.0012, 0.0016), 0.0042)
    F.cut(F.ell((0, -0.0850, -0.0555), (0.0105, 0.0050, 0.0032)), 0.008)
    near = lambda c, r: np.exp(-(((F.P - V(*c)) / V(*r)) ** 2).sum(-1))    # noqa: E731
    front = 1 / (1 + np.exp((y + 0.030) / 0.010))
    if old:
        F.d += front * (0.00036 * np.sin(x * 1450 + 1.5 * np.sin(z * 200)) * (near((0, -0.092, LZ + 0.0105), (0.018, 0.03, 0.0060)) + near((0, -0.092, LZ - 0.0110), (0.018, 0.03, 0.0055)))
                        + 0.00085 * np.sin((z - 0.9 * x * x * 6) * 720 + 1.3 * np.sin(x * 70)) * near((0, -0.08, 0.056), (0.050, 0.05, 0.022))
                        + 0.00030 * np.sin((ax * 0.75 + z * 0.66) * 760 + 1.2 * np.sin(z * 150)) * (near((0.047, -0.053, -0.038), (0.016, 0.04, 0.026)) + near((-0.047, -0.053, -0.038), (0.016, 0.04, 0.026))))
    v, f, n = F.mesh()
    v, f = weld(v, f, n, H_ * 0.30)
    x, y, z = v.T
    ax = np.abs(x)
    sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))    # noqa: E731
    infront = sm((-0.005 - y) / 0.045)
    side = sm((ax - 0.0180) / 0.016)
    j = np.where(z < lip(x), 1.0 - 0.75 * np.clip(ax / (MW * 0.945), 0, 1) ** 2.2 * np.exp(-((z - lip(x)) / 0.012) ** 2), 0.0) * (1 - side) + side * sm((lip(np.minimum(ax, 0.028)) + 0.016 - z) / 0.045)
    j *= infront * sm((z + 0.112) / 0.034)
    j *= 1 - 0.80 * sm((-0.072 - z) / 0.020) * sm((y + 0.070) / 0.035)
    g = lambda cx, cy, cz, r: np.exp(-(((ax - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / r ** 2))    # noqa: E731
    sg = np.sign(x)
    c, ch = g(MW + 0.0012, -0.081, LZ, 0.0145), g(0.040, -0.072, -0.022, 0.021)
    sv = np.stack([sg * (0.0100 * c + 0.0020 * ch), 0.0058 * c - 0.0045 * ch, 0.0095 * c + 0.0056 * ch], 1)
    e = np.stack([ax - 0.0300, y + 0.0715, z - 0.0070], 1)
    r = np.sqrt((e ** 2).sum(1))
    l = (r < 0.0180) * (r > 0.0132) * (e[:, 1] < 0.0) * sm((e[:, 2] + 0.0002) / 0.0030) * sm((0.0190 - np.abs(e[:, 0])) / 0.006) * sm((0.0150 - e[:, 2]) / 0.006)
    inner = (y > -0.086) * (np.abs(z - LZ) < 0.0125) * (ax < MW - 0.0010) * (y > -0.0835 + 13 * x * x + 0.004) * (y < -0.03)
    sock = np.exp(-((ax - 0.0305) / 0.021) ** 2 - ((z - 0.010) / 0.015) ** 2) * (y < -0.03)
    lips = np.exp(-((z - lip(np.minimum(ax, MW)) + 0.0004) / (0.0072 * k_ + 0.0008)) ** 4) * np.exp(-(ax / (MW * 0.95)) ** 6) * (y < -0.066)
    blush = 0.22 * g(0.0, -0.096, -0.016, 0.013) + 0.52 * g(0.041, -0.074, -0.024, 0.020) + 0.22 * g(0.083, 0.012, -0.010, 0.026)
    col = np.stack([np.clip((0.34 if old else 0.06) * sock + 1.0 * inner, 0, 1), np.clip(blush * (0.5 if old else 1.0) + (0.55 if old else 0.62) * lips, 0, 1), inner * 1.0], 1)
    save("babyold" if old else "baby", v, f, dict(j=j, sm=sv, l=l, c=col))
    print("baby", old, len(v))


def babyold():
    baby(1)


def goathead():
    """EP66: the head of a goat, 0.26 m long. The poll at the origin, the muzzle toward -Y. j: how far a point goes with the jaw (hinge 0, -0.030, -0.030); l: upper lids; c: dark skin of nose and lips, rims of the eyes."""
    F = Field((-0.105, -0.285, -0.125), (0.105, 0.085, 0.105), 0.0019)
    F.add(F.ell((0, -0.020, 0.004), (0.053, 0.060, 0.056)))
    F.add(F.ell((0, -0.056, 0.018), (0.050, 0.050, 0.043)), 0.022)                              # the forehead
    F.add(F.cap((0, -0.075, 0.010), (0, -0.214, -0.030), 0.0385, 0.0245), 0.026)                 # a long straight nose
    F.add(F.cap((0, -0.150, -0.024), (0, -0.222, -0.043), 0.0280, 0.0235), 0.018)
    both(lambda s: F.add(F.ell((s * 0.030, -0.052, -0.040), (0.0250, 0.044, 0.036)), 0.024))     # cheeks
    F.add(F.cap((0, -0.060, -0.060), (0, -0.196, -0.068), 0.0225, 0.0165), 0.018)                # the lower jaw
    F.add(F.ell((0, -0.206, -0.070), (0.0180, 0.0200, 0.0130)), 0.012)
    both(lambda s: F.add(F.cap((s * 0.030, -0.040, 0.044), (s * 0.044, -0.082, 0.030), 0.0125, 0.0100), 0.014))      # the bone over the eye
    both(lambda s: F.add(F.cap((s * 0.026, -0.012, 0.046), (s * 0.030, 0.000, 0.066), 0.0170, 0.0150), 0.014))       # where the horns stand
    both(lambda s: F.add(F.ell((s * 0.0165, -0.226, -0.030), (0.0120, 0.0135, 0.0125)), 0.010))  # nostrils
    both(lambda s: F.cut(F.cap((s * 0.0150, -0.240, -0.030), (s * 0.0235, -0.228, -0.021), 0.0040, 0.0026), 0.0035))
    F.cut(F.cap((0, -0.246, -0.036), (0, -0.240, -0.054), 0.0014, 0.0014), 0.005)                # the split of the lip
    x, y, z = (F.P[..., i] for i in range(3))
    # the mouth: a line that runs back and, being a goat's, a little up at the end
    line = -0.0585 + 0.012 * np.clip((y + 0.225) / 0.10, 0, 1) ** 2
    F.d += 0.0062 * np.exp(-((z - line) / 0.0022) ** 2) * (1 / (1 + np.exp((y + 0.128) / 0.004)))
    both(lambda s: F.cut(F.ell((s * 0.056, -0.070, 0.0130), (0.0165, 0.0190, 0.0150)), 0.008))   # sockets
    both(lambda s: F.add(F.ell((s * 0.0405, -0.070, 0.0125), (0.0160, 0.0195, 0.0168)), 0.006))
    F.d += 0.0007 * np.sin(x * 160 + 2 * np.sin(z * 90)) * np.sin(y * 150) * np.sin(z * 170)
    v, f, n = F.mesh()
    x, y, z = v.T
    ln = -0.0585 + 0.012 * np.clip((y + 0.225) / 0.10, 0, 1) ** 2
    sm = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))    # noqa: E731
    j = sm((ln - z) / 0.004 + 0.5) * sm((-0.040 - y) / 0.075) * (y < -0.02)
    e = np.stack([np.abs(x) - 0.0405, y + 0.070, z - 0.0125], 1)
    r = np.sqrt((e ** 2).sum(1))
    l = (r < 0.024) * sm(e[:, 2] / 0.006) * (np.abs(x) > 0.036)
    dark = np.clip(sm((-0.205 - y) / 0.018) * sm((z + 0.056) / 0.02 + 0.4), 0, 1)
    c = np.stack([dark, np.exp(-(r / 0.021) ** 6), np.exp(-((z - ln) / 0.004) ** 2) * (y < -0.125)], 1)
    save("goathead", v, f, dict(j=j, l=l, c=c))


def goatbody():
    """EP66: the rest of her, 0.72 m at the shoulder, without a head: looking toward -Y, hooves at z = 0. Stored at a quarter of its size."""
    F = Field((-0.215, -0.50, -0.004), (0.215, 0.56, 1.02), 0.0052)
    F.add(F.ell((0, 0.000, 0.515), (0.138, 0.255, 0.165)))
    F.add(F.ell((0, 0.110, 0.470), (0.152, 0.215, 0.150)), 0.05)                                # a hay belly
    F.add(F.ell((0, 0.300, 0.545), (0.108, 0.140, 0.125)), 0.05)
    F.add(F.cap((0, -0.170, 0.655), (0, 0.330, 0.640), 0.030, 0.034), 0.05)                      # the line of the back
    both(lambda s: F.add(F.ell((s * 0.072, -0.185, 0.510), (0.056, 0.092, 0.140)), 0.045))
    F.add(F.ell((0, -0.245, 0.500), (0.078, 0.075, 0.105)), 0.045)
    F.add(F.cap((0, -0.220, 0.600), (0, -0.350, 0.835), 0.098, 0.060), 0.05)                     # the neck
    F.add(F.cap((0, -0.350, 0.835), (0, -0.375, 0.905), 0.058, 0.046), 0.02)
    F.add(F.cap((0, 0.405, 0.610), (0, 0.492, 0.662), 0.034, 0.016), 0.030)                      # the tail
    for s in (-1, 1):
        a = [(s * 0.078, -0.190, 0.440), (s * 0.076, -0.196, 0.262), (s * 0.076, -0.186, 0.092), (s * 0.076, -0.206, 0.040)]
        F.add(F.cap(a[0], a[1], 0.048, 0.0265), 0.035)
        F.add(F.ell(a[1], (0.0270, 0.0280, 0.0330)), 0.012)
        F.add(F.cap(a[1], a[2], 0.0215, 0.0195), 0.012)
        F.add(F.ell(a[2], (0.0240, 0.0260, 0.0250)), 0.010)
        F.add(F.cap(a[2], a[3], 0.0205, 0.0235), 0.010)
        b = [(s * 0.076, 0.290, 0.500), (s * 0.090, 0.225, 0.370), (s * 0.080, 0.365, 0.252), (s * 0.078, 0.338, 0.092), (s * 0.078, 0.316, 0.040)]
        F.add(F.cap(b[0], b[1], 0.092, 0.056), 0.045)
        F.add(F.cap(b[1], b[2], 0.050, 0.0270), 0.025)
        F.add(F.ell(b[2], (0.0230, 0.0330, 0.0320)), 0.012)
        F.add(F.cap(b[2], b[3], 0.0210, 0.0195), 0.012)
        F.add(F.ell(b[3], (0.0240, 0.0260, 0.0250)), 0.010)
        F.add(F.cap(b[3], b[4], 0.0205, 0.0235), 0.010)
    v, f, n = F.mesh()
    save("goatbody", v * 0.25, f, {})


def lionhead():
    """EP92: the head of a dancing lion, 0.72 m wide, in two pieces (lionhead: all but the lower jaw; lionjaw: that one, hinge at 0, 0.02, -0.115). Front -Y. c = the paint, straight RGB, before any light. Stored at half its size."""
    F = Field((-0.42, -0.50, -0.26), (0.42, 0.40, 0.66), 0.0052)
    x, y, z = (F.P[..., i] for i in range(3))
    ax = np.abs(x)
    F.add(F.ell((0, 0.020, 0.075), (0.330, 0.330, 0.295)))
    F.add(F.ell((0, -0.120, 0.225), (0.235, 0.205, 0.185)), 0.09)                                # a forehead with something in it
    F.add(F.ell((0, -0.205, -0.055), (0.300, 0.215, 0.092)), 0.06)                               # the upper jaw, wide as a drawer
    both(lambda s: F.add(F.ell((s * 0.262, -0.185, -0.030), (0.098, 0.120, 0.098)), 0.05))       # cheeks
    for s in (-1, 1):                                                                           # brows that go up like roofs
        q = [(s * 0.050, -0.325, 0.165), (s * 0.115, -0.345, 0.212), (s * 0.200, -0.310, 0.228), (s * 0.285, -0.225, 0.175)]
        for a, b, r0, r1 in zip(q, q[1:], (0.026, 0.034, 0.036), (0.034, 0.036, 0.024)):
            F.add(F.cap(a, b, r0, r1), 0.022)
    F.add(F.cap((0, -0.330, 0.105), (0, -0.395, 0.000), 0.046, 0.062), 0.035)                    # the bridge of the nose
    F.add(F.ell((0, -0.405, -0.018), (0.108, 0.070, 0.056)), 0.020)
    both(lambda s: F.add(F.ell((s * 0.078, -0.400, -0.022), (0.048, 0.050, 0.044)), 0.014))
    both(lambda s: F.cut(F.ell((s * 0.058, -0.462, -0.030), (0.021, 0.026, 0.017)), 0.008))
    F.add(F.cap((0, -0.060, 0.385), (0, -0.030, 0.505), 0.052, 0.036), 0.050)                    # the horn, with a knob
    F.add(F.ell((0, -0.026, 0.535), (0.044, 0.044, 0.040)), 0.012)
    both(lambda s: F.cut(F.ell((s * 0.158, -0.345, 0.092), (0.092, 0.095, 0.084)), 0.014))       # where the eyes sit
    # the mouth: hollow, open downwards and to the back; a rolled lip runs round it
    F.cut(F.ell((0, -0.130, -0.170), (0.262, 0.282, 0.112)), 0.012)
    F.cut(F.ell((0, 0.110, -0.020), (0.250, 0.300, 0.215)), 0.020)
    F.cut(z + 0.128, 0.006)
    F.cut(0.235 - y, 0.008)
    lip = np.sqrt((np.sqrt((x / 0.292) ** 2 + ((y + 0.150) / 0.262) ** 2) - 1) ** 2 * 0.0745 + (z + 0.118 - 0.030 * np.exp(-(x / 0.10) ** 2) + 0.020 * (ax / 0.29) ** 4) ** 2) - 0.0175
    F.add(np.where(y < 0.07, lip, 9.0), 0.010)
    v, f, n = F.mesh()
    x, y, z = v.T
    ax = np.abs(x)
    GOLD, DEEP, WHITE, INK, TEAL, LEAF, BLUE = V(0.86, 0.42, 0.040), V(0.60, 0.200, 0.012), V(0.88, 0.80, 0.64), V(0.014, 0.012, 0.014), V(0.020, 0.300, 0.290), V(0.130, 0.330, 0.045), V(0.020, 0.085, 0.330)
    c = np.tile(GOLD, (len(v), 1))
    st = lambda d, w=0.0045: 1 / (1 + np.exp(-np.clip(d / w * 2.2, -30, 30)))    # noqa: E731

    def lay(col, k):
        nonlocal c
        c = c * (1 - k[:, None]) + col * k[:, None]
    lay(DEEP, np.clip(0.55 * (0.5 + 0.5 * np.sin(z * 30 + 6 * ax)) * st(y - 0.02, 0.03), 0, 1))
    front = st(-(y + 0.02), 0.02)
    # flames that run back from the forehead
    a = np.arctan2(x, z - 0.205)
    rf = np.sqrt(x ** 2 + (z - 0.205) ** 2)
    wav = 0.150 + 0.030 * np.abs(np.sin(a * 4.5)) ** 0.6
    k = front * st(z - 0.10, 0.012)
    lay(INK, k * st(wav + 0.012 - rf)), lay(WHITE, k * st(wav - rf)), lay(BLUE, k * st(wav - 0.022 - rf)), lay(INK, k * st(0.092 - rf)), lay(TEAL, k * st(0.084 - rf))
    for j in range(12):
        q = 2 * np.pi * j / 12
        lay(WHITE, k * st(0.0085 - np.sqrt((x - 0.105 * np.sin(q)) ** 2 + (z - 0.205 - 0.105 * np.cos(q)) ** 2)))
    # round the eyes
    e = np.sqrt((ax - 0.158) ** 2 + (z - 0.092) ** 2 + 0.25 * (y + 0.300) ** 2)
    wob = 0.010 * np.abs(np.sin(6 * np.arctan2(ax - 0.158, z - 0.092)))
    lay(INK, front * st(0.146 + wob - e)), lay(WHITE, front * st(0.137 + wob - e)), lay(LEAF, front * st(0.118 - e)), lay(INK, front * st(0.104 - e)), lay(WHITE, front * st(0.097 - e))
    # cheeks: a curl that winds itself up
    dx, dz = ax - 0.285, z + 0.035
    r, t = np.sqrt(dx ** 2 + dz ** 2 + 0.35 * (y + 0.215) ** 2), np.arctan2(dz, dx)
    curl = np.sin(t + 2 * np.pi * r / 0.034)
    kc = front * st(0.076 - r) * st(-0.030 - z + 0.07)
    lay(TEAL, kc), lay(WHITE, kc * st(curl * 0.010 - 0.002)), lay(INK, front * st(0.083 - r) * st(r - 0.076))
    # the nose, green with dots, and the lip
    nose = st(0.118 - np.sqrt((x / 1.05) ** 2 + ((z + 0.016) / 0.62) ** 2 + ((y + 0.42) / 1.1) ** 2))
    lay(INK, nose), lay(LEAF, st(0.106 - np.sqrt((x / 1.05) ** 2 + ((z + 0.016) / 0.62) ** 2 + ((y + 0.42) / 1.1) ** 2)))
    lay(INK, np.exp(-((ax - 0.058) / 0.026) ** 2 - ((z + 0.030) / 0.020) ** 2) * st(-(y + 0.425), 0.006))
    for px, pz in ((0.0, 0.032), (0.030, 0.026), (0.060, 0.018), (0.090, 0.004)):
        lay(WHITE, st(0.0070 - np.sqrt((ax - px) ** 2 + (z - pz) ** 2)) * st(-(y + 0.36), 0.01))
    bridge = st(0.030 - ax) * st(-(y + 0.33), 0.008) * st(z - 0.035) * st(0.150 - z)
    lay(INK, st(0.036 - ax) * st(-(y + 0.33), 0.008) * st(z - 0.035) * st(0.156 - z)), lay(WHITE, bridge * st(np.sin(z * 260) * 0.01)), lay(BLUE, bridge * st(-np.sin(z * 260) * 0.01))
    lipk = st(-0.094 + 0.030 * np.exp(-(x / 0.10) ** 2) - z) * st(0.05 - y, 0.01)
    lay(INK, lipk), lay(WHITE, st(-0.104 + 0.030 * np.exp(-(x / 0.10) ** 2) - z) * st(0.05 - y, 0.01))
    # the horn in rings
    hr = st(z - 0.375, 0.006) * st(0.10 - np.sqrt(x ** 2 + (y + 0.045) ** 2))
    lay(LEAF, hr), lay(INK, hr * st(np.sin((z - 0.375) * 170) * 0.012 - 0.0075)), lay(WHITE, hr * st(z - 0.500, 0.004)), lay(INK, hr * st(z - 0.555, 0.004))
    save("lionhead", v * 0.5, f, dict(c=c))

    F = Field((-0.36, -0.46, -0.32), (0.36, 0.10, -0.04), 0.0052)
    x, y, z = (F.P[..., i] for i in range(3))
    F.add(F.ell((0, -0.140, -0.165), (0.278, 0.262, 0.088)))
    F.add(F.ell((0, -0.355, -0.190), (0.095, 0.052, 0.050)), 0.030)
    F.cut(F.ell((0, -0.115, -0.105), (0.238, 0.238, 0.098)), 0.010)
    F.cut(-(z + 0.136), 0.006)
    F.cut(0.055 - y, 0.008)
    rim = np.sqrt((np.sqrt((x / 0.268) ** 2 + ((y + 0.140) / 0.250) ** 2) - 1) ** 2 * 0.066 + (z + 0.138) ** 2) - 0.0165
    F.add(np.where(y < 0.045, rim, 9.0), 0.010)
    v, f, n = F.mesh()
    x, y, z = v.T
    ax = np.abs(x)
    c = np.tile(GOLD, (len(v), 1))
    r = np.sqrt((x / 0.268) ** 2 + ((y + 0.140) / 0.250) ** 2)
    lay(DEEP, st(-0.205 - z, 0.02) * 0.6)
    lay(INK, st(z + 0.163)), lay(WHITE, st(z + 0.153))
    for j in range(-6, 7):
        q = j / 6 * 1.35
        lay(TEAL, st(0.021 - np.sqrt((x - 0.275 * np.sin(q)) ** 2 + (y + 0.140 + 0.255 * np.cos(q)) ** 2 + (z + 0.190) ** 2))), lay(WHITE, st(0.009 - np.sqrt((x - 0.275 * np.sin(q)) ** 2 + (y + 0.140 + 0.255 * np.cos(q)) ** 2 + (z + 0.190) ** 2)))
    lay(V(0.035, 0.022, 0.030), st(0.900 - r, 0.02) * st(n[:, 2] - 0.1, 0.1))
    save("lionjaw", v * 0.5, f, dict(c=c))


def teeth104():
    """EP104: milk teeth, ten times life size, the crown up, the neck of the tooth at z 0: toothi (front), toothc (corner), toothm (back)."""
    F = Field((-0.075, -0.065, -0.115), (0.075, 0.065, 0.125), 0.0030)          # front
    x, y, z = (F.P[..., i] for i in range(3))
    F.add(F.ell((0, 0, 0.040), (0.043, 0.033, 0.062)))
    F.add(F.ell((0, -0.004, 0.072), (0.047, 0.020, 0.036)), 0.020)
    F.add(F.cap((0, 0, 0.010), (0, 0.006, -0.090), 0.026, 0.010), 0.014)
    F.cut(F.ell((0, 0.052, 0.075), (0.034, 0.036, 0.046)), 0.012)
    F.cut(0.104 - z, 0.006)
    v, f, n = F.mesh()
    save("toothi", v, f, {})
    F = Field((-0.070, -0.070, -0.125), (0.070, 0.070, 0.125), 0.0030)          # corner
    F.add(F.ell((0, 0, 0.034), (0.042, 0.040, 0.050)))
    F.add(F.cap((0, -0.002, 0.050), (0, -0.004, 0.092), 0.030, 0.008), 0.022)
    F.add(F.cap((0, 0, 0.010), (0, 0.008, -0.100), 0.028, 0.010), 0.014)
    v, f, n = F.mesh()
    save("toothc", v, f, {})
    F = Field((-0.085, -0.080, -0.110), (0.085, 0.080, 0.095), 0.0030)          # back
    P = F.P
    bx_ = (np.abs(P[..., 0] / 0.056) ** 3.2 + np.abs(P[..., 1] / 0.052) ** 3.2 + np.abs((P[..., 2] - 0.030) / 0.036) ** 3.2) ** (1 / 3.2)
    F.add((bx_ - 1) * 0.045)
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        F.add(F.ell((a * 0.029, b * 0.026, 0.056), (0.023, 0.022, 0.020)), 0.010)
        F.add(F.cap((a * 0.026, b * 0.022, 0.004), (a * 0.040, b * 0.032, -0.078), 0.020, 0.0085), 0.014)
    F.cut(F.cap((-0.05, 0, 0.082), (0.05, 0, 0.082), 0.013), 0.010)
    F.cut(F.cap((0, -0.05, 0.082), (0, 0.05, 0.082), 0.013), 0.010)
    v, f, n = F.mesh()
    save("toothm", v, f, {})


def maus():
    """EP104: the head and the lower jaw of a mouse, ten times life size (it stands one metre tall). Origin inside the skull, the nose towards -Y."""
    F = Field((-0.21, -0.32, -0.19), (0.21, 0.23, 0.21), 0.0042)
    F.add(F.ell((0, 0.030, 0.030), (0.150, 0.165, 0.142)))
    both(lambda s: F.add(F.ell((s * 0.072, -0.055, -0.040), (0.086, 0.100, 0.078)), 0.040))
    F.add(F.cap((0, -0.060, 0.000), (0, -0.225, -0.036), 0.100, 0.043), 0.040)
    both(lambda s: F.add(F.ell((s * 0.027, -0.212, -0.058), (0.036, 0.050, 0.030)), 0.012))
    both(lambda s: F.add(F.cap((s * 0.050, -0.105, 0.098), (s * 0.112, -0.050, 0.088), 0.020, 0.016), 0.030))
    both(lambda s: F.cut(F.ell((s * 0.104, -0.112, 0.048), (0.044, 0.046, 0.044)), 0.016))
    F.cut(F.cap((0, -0.285, -0.036), (0, -0.262, -0.095), 0.007), 0.008)
    v, f, n = F.mesh()
    save("maus", v, f, {})
    F = Field((-0.12, -0.25, -0.17), (0.12, 0.08, -0.02), 0.0035)
    F.add(F.cap((0, 0.000, -0.090), (0, -0.165, -0.098), 0.060, 0.024))
    F.cut(F.ell((0, -0.150, -0.066), (0.034, 0.090, 0.020)), 0.008)
    v, f, n = F.mesh()
    save("mausjaw", v, f, {})


def mauspaw():
    """EP104: the mouse's hands (0 open, 1 closed round something) and its hind foot, ten times life size. Hand: the wrist at 0, fingers +Z, the palm looks to -Y, the thumb on +X. Foot: the ankle over 0, toes to -Y, the sole at z 0."""
    for k, nm in ((0, "mpaw0"), (1, "mpaw1")):
        F = Field((-0.075, -0.080, -0.030), (0.075, 0.040, 0.125), 0.0021)
        F.add(F.ell((0, 0, 0.026), (0.029, 0.017, 0.032)))
        F.add(F.cap((0, 0.002, -0.020), (0, 0, 0.010), 0.019, 0.020), 0.012)
        for x, ln in ((-0.024, 0.036), (-0.008, 0.043), (0.008, 0.043), (0.024, 0.037)):
            a = (x, 0.001, 0.046)
            if k == 0:
                b = (x * 1.75, -0.006, 0.046 + ln)
                F.add(F.cap(a, b, 0.0088, 0.0070), 0.007), F.add(F.ell(b, (0.0088, 0.0088, 0.0095)), 0.004)
            else:
                b, c = (x * 1.1, -0.020, 0.046 + 0.55 * ln), (x * 1.05, -0.046, 0.046 + 0.15 * ln)
                F.add(F.cap(a, b, 0.0088, 0.0082), 0.006), F.add(F.cap(b, c, 0.0082, 0.0078), 0.004)
        b = (0.047, -0.016, 0.036) if k == 0 else (0.030, -0.040, 0.026)
        F.add(F.cap((0.018, -0.003, 0.014), b, 0.0095, 0.0080), 0.008)
        v, f, n = F.mesh()
        save(nm, v, f, {})
    F = Field((-0.065, -0.200, -0.006), (0.065, 0.060, 0.070), 0.0027)
    F.add(F.cap((0, 0.018, 0.022), (0, -0.105, 0.017), 0.024, 0.021))
    F.add(F.cap((0, 0.010, 0.024), (0, 0.006, 0.055), 0.021, 0.021), 0.016)
    for x in (-0.026, 0.0, 0.026):
        F.add(F.cap((x * 0.7, -0.105, 0.016), (x * 1.5, -0.158 - 0.012 * (x == 0), 0.0125), 0.0135, 0.0100), 0.010)
    F.cut(F.P[..., 2] - 0.002, 0.004)
    v, f, n = F.mesh()
    save("mfoot", v, f, {})


def save(name, v, f, extra):
    np.savez_compressed(OUT / f"{name}.npz", v=(v * 1e5).astype(np.int16), f=f.astype(np.int32), **{k: np.round(np.asarray(a, np.float32), 4).astype(np.float16) for k, a in extra.items()})
    print(name, len(v), "points", (OUT / f"{name}.npz").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    for q in sys.argv[1:] or ("skull", "crone"):
        globals()[q]()

"""Small clay animals that several CuboLab episodes share (from EP124 on). Everything faces -y (towards us) unless it says otherwise."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import PI, R, T, V, ball, bez, blob, box, empty, mat, put, retube, ring, show, smooth, tube  # noqa: E402,F401

M4 = cena.Matrix


class Moth:
    """A moth: flies along -y, its back is +z. s 1 = about one unit wide."""

    def __init__(self, M, wing=(0.86, 0.74, 0.56), spot=(0.60, 0.40, 0.26), n=""):
        b, w, d = mat("mtb" + n, tuple(0.62 * c for c in wing), 0.8), mat("mtw" + n, wing, 0.75), mat("mts" + n, spot, 0.75)
        self.root = empty("mt" + n)
        q = [blob("ab", (0, 0.20, 0), (0.085, 0.25, 0.085), b, 20), ball("th", (0, -0.06, 0.02), 0.115, b, 20), ball("hd", (0, -0.21, 0.02), 0.085, b, 20)]
        for s in (-1, 1):
            q += [ball("ey", (s * 0.055, -0.265, 0.045), 0.042, M["eye"], 14), tube("an", bez([(s * 0.03, -0.26, 0.09), (s * 0.12, -0.36, 0.16), (s * 0.20, -0.40, 0.13)], 8), 0.011, b)]
        for o in q:
            o.parent = self.root
        self.w = []
        for s in (-1, 1):
            e = empty("mw", (s * 0.06, 0, 0.05), self.root)
            for p, r, rz in (((0.27, -0.10, 0), (0.27, 0.165, 0.012), 0.42), ((0.22, 0.16, 0.004), (0.20, 0.155, 0.012), -0.50)):
                o = blob("wg", (0, 0, 0), r, w, 24)
                o.parent, o.location, o.rotation_euler = e, (s * p[0], p[1], p[2]), (0, 0, -s * rz)
            o = blob("sp", (s * 0.30, -0.11, 0.010), (0.055, 0.055, 0.008), d, 16)
            o.parent = e
            self.w.append(e)

    def flap(self, a):
        for i, e in enumerate(self.w):
            e.rotation_euler = (0, (1 if i == 0 else -1) * a, 0)

    def set(self, m, s=1.0, t=0.0, still=False):
        """m: a matrix (or a place) for the middle of the body."""
        if not isinstance(m, M4):
            m = T(V(m))
        self.root.matrix_basis = m @ M4.Scale(max(s, 1e-5), 4)
        show(self.root, s > 1e-4)
        self.flap(0.12 if still else 0.25 + 0.75 * math.sin(t * 34))
        return self


class Sloth:
    """A three-toed sloth that hugs a trunk of radius r standing behind it (trunk along z through (0, r + .20))."""

    def __init__(self, M, r=0.24, green=0.0):
        f, d, p, g = mat("slf", (0.56, 0.47, 0.35), 0.95), mat("sld", (0.29, 0.22, 0.17), 0.9), mat("slp", (0.88, 0.79, 0.62), 0.9), mat("slg", (0.44, 0.60, 0.30), 0.95)
        self.r = r
        self.root = empty("sloth")
        self.head = empty("slhead", (0, -0.03, 0.40), self.root)
        for o in (blob("b0", (0, 0, 0), (0.30, 0.25, 0.42), f, 36), blob("b1", (0, -0.055, -0.02), (0.22, 0.215, 0.33), mat("slb", (0.70, 0.60, 0.46), 0.95), 32)):
            o.parent = self.root
        q = [blob("h0", (0, 0, 0.14), (0.250, 0.220, 0.215), f, 32), blob("h1", (0, -0.075, 0.125), (0.200, 0.165, 0.165), p, 32), blob("h2", (0, -0.225, 0.120), (0.052, 0.036, 0.036), M["eye"], 18)]
        for s in (-1, 1):
            o = blob("h3", (s * 0.105, -0.180, 0.150), (0.088, 0.050, 0.044), d, 20)
            o.rotation_euler = (0, s * 0.42, s * 0.30)
            q += [o, ball("h4", (s * 0.082, -0.224, 0.160), 0.027, M["eye"], 14), ball("h5", (s * 0.075, -0.246, 0.168), 0.008, M["white"], 8)]
        q.append(tube("h6", [(0.090 * math.cos(a), -0.232 + 0.055 * abs(math.cos(a)) ** 2, 0.082 + 0.040 * math.sin(a)) for a in [PI + PI * k / 14 for k in range(15)]], 0.0085, M["eye"]))
        q += [blob("h7", (0.02 * k, 0.02, 0.335 + 0.01 * (k % 2)), (0.05, 0.05, 0.05), f, 12) for k in (-3, 0, 3)]
        for o in q:
            o.parent = self.head
        if green:
            for k in range(7):
                a = 2.39 * k
                o = blob("gr", (0.255 * math.cos(a), -0.02 + 0.10 * math.sin(a), -0.25 + 0.085 * k), (0.075, 0.09, 0.055), g, 14)
                o.parent = self.root
        self.limb = [tube("lm", [(0, 0, k * 0.1) for k in range(13)], 0.088, f, taper=[1.15 - 0.35 * k / 12 for k in range(13)]) for _ in range(4)]
        self.claw = [[tube("cl", [(0, 0, 0.1 * k) for k in range(6)], 0.017, p, taper=[1, 1, 0.95, 0.85, 0.7, 0.35]) for _ in range(3)] for _ in range(4)]
        for o in self.limb + [c for q in self.claw for c in q]:
            o.parent = self.root

    def set(self, loc, t=0.0, climb=0.0, look=(0.0, 0.0), tilt=0.0, s=1.0, free=None):
        """climb: metres walked along the trunk. free: up to four places (own frame) where the paws are instead, order: left arm, right arm, left leg, right leg."""
        self.root.matrix_basis = T(V(loc)) @ M4.Scale(max(s, 1e-5), 4)
        show(self.root, s > 1e-4)
        self.head.matrix_basis = T((0, -0.03, 0.40)) @ R(look[0], 4, "Z") @ R(-look[1], 4, "X") @ R(tilt, 4, "Y")
        for i, l in enumerate(self.limb):
            sd = -1 if i % 2 == 0 else 1
            arm = i < 2
            ph = math.sin(climb * 9.0 + (0 if i in (0, 3) else PI))
            a = V((sd * 0.21, 0.02, 0.27 if arm else -0.26))
            fr = free[i] if free else None
            if fr is None:
                e = V((sd * (self.r + 0.02), 0.20 + self.r * 0.55, (0.62 if arm else -0.52) + 0.13 * ph))
                m = V((sd * 0.46, 0.02, a.z + (0.20 if arm else -0.10)))
                tip = [e + V((-sd * 0.03 * k, -0.045 * k, -0.018 * k * k / 5)) for k in range(6)]
            else:
                e = V(fr)
                m = (a + e) / 2 + V((sd * 0.13, 0, 0.02))
                dr = (e - m).normalized()
                tip = [e + dr * 0.030 * k + V((0, -0.010 * k, 0)) for k in range(6)]
            retube(l, bez([a, m, e], 12))
            for j, c in enumerate(self.claw[i]):
                o = V((0, 0, 0.045 * (j - 1))) if fr is None else V((0.045 * (j - 1), 0, 0))
                retube(c, [q + o for q in tip])
        return self


def heap(M, name="heap", s=1.0):
    """The famous little pile, with no smell."""
    b = mat("heapm", (0.42, 0.28, 0.18), 0.6)
    q = []
    for k, (r, w, z) in enumerate(((0.15, 0.080, 0.075), (0.095, 0.070, 0.185), (0.040, 0.055, 0.280))):
        q.append(ring("hp", (0, 0, z * s), r * s, w * s, b, seg=28))
        q.append(blob("hq", (0, 0, z * s), (r * s, r * s, w * s * 0.9), b, 18))
    q.append(tube("ht", bez([(0.03 * s, 0, 0.30 * s), (0.0, 0, 0.36 * s), (0.03 * s, 0, 0.42 * s)], 8), 0.035 * s, b, taper=[1 - 0.10 * k for k in range(9)]))
    return cena.join(name, q)


class Dolphin:
    """A dolphin along x (nose at +x), belly down, about two units long at s 1. eyes: how far (near, far) are open."""

    def __init__(self, M):
        g, w = mat("dolg", (0.42, 0.56, 0.68), 0.35), mat("dolw", (0.88, 0.92, 0.94), 0.4)
        self.root = empty("dolphin")
        self.n = 25
        self.r = [0.03, 0.10, 0.145, 0.175, 0.205, 0.235, 0.262, 0.282, 0.295, 0.30, 0.298, 0.29, 0.277, 0.26, 0.24, 0.216, 0.19, 0.162, 0.135, 0.108, 0.085, 0.068, 0.055, 0.046, 0.036]
        self.body = tube("db", [(0.80 - 0.075 * k, 0, 0) for k in range(self.n)], 1.0, g, taper=self.r, res=14)
        rb = lambda x: self.r[int(q)] + (q - int(q)) * (self.r[int(q) + 1] - self.r[int(q)]) if (q := (0.80 - x) / 0.075) >= 0 else 0.03   # the body's thickness at x
        self.bel = tube("dw", [(0.77 - 0.07 * k, 0, -0.045) for k in range(18)], 1.0, w, taper=[max(0.01, rb(0.77 - 0.07 * k) - 0.045 * (0.55 + 0.55 * smooth((k - 3) / 12))) for k in range(18)], res=14)
        self.nose = tube("dn", [(0.76, 0, -0.03), (0.90, 0, -0.045), (1.06, 0, -0.05), (1.10, 0, -0.05)], 0.085, g, taper=[1.15, 0.85, 0.62, 0.3])
        self.fin = [blob("df", (0, 0, 0), (0.17, 0.028, 0.20), g, 18), blob("dp", (0, 0, 0), (0.12, 0.030, 0.24), g, 18), blob("dp", (0, 0, 0), (0.12, 0.030, 0.24), g, 18), blob("dt", (0, 0, 0), (0.12, 0.23, 0.024), g, 18), blob("dt", (0, 0, 0), (0.12, 0.23, 0.024), g, 18)]
        self.eye = [ball("de", (0, 0, 0), 0.034, M["eye"], 14) for _ in (0, 1)]
        self.lid = [tube("dl", [(0.050 * math.cos(math.pi + math.pi * k / 10), 0, 0.012 + 0.030 * math.sin(math.pi + math.pi * k / 10)) for k in range(11)], 0.011, M["eye"]) for _ in (0, 1)]
        self.smile = [tube("ds", [(0.02 * k, 0, 0) for k in range(9)], 0.009, M["eye"]) for _ in (0, 1)]
        for o in [self.body, self.bel, self.nose, *self.fin, *self.eye, *self.lid, *self.smile]:
            o.parent = self.root

    def set(self, m, s=1.0, t=0.0, swim=1.0, eyes=(1.0, 1.0)):
        if not isinstance(m, M4):
            m = T(V(m))
        self.root.matrix_basis = m @ M4.Scale(max(s, 1e-5), 4)
        show(self.root, s > 1e-4)

        def z(x):                                                 # the tail beats, the head hardly moves
            u = max(0.0, 0.35 - x)
            return swim * 0.16 * u * u * math.sin(t * 4.2 + 1.6 * u)
        retube(self.body, [(0.80 - 0.075 * k, 0, z(0.80 - 0.075 * k)) for k in range(self.n)])
        retube(self.bel, [(0.77 - 0.07 * k, 0, z(0.77 - 0.07 * k) - 0.045) for k in range(18)])
        q = self.fin
        q[0].matrix_basis = T((-0.02, 0, 0.35 + z(0.0))) @ R(-0.55, 4, "Y")
        for i, sd in ((1, -1), (2, 1)):
            q[i].matrix_basis = T((0.36, sd * 0.24, -0.20)) @ R(sd * 0.75, 4, "X") @ R(0.55 + 0.10 * math.sin(t * 2.1), 4, "Y")
        zt = z(-1.0)
        a = (z(-0.95) - z(-1.05)) / 0.1
        for i, sd in ((3, -1), (4, 1)):
            q[i].matrix_basis = T((-1.04, 0, zt)) @ R(-a, 4, "Y") @ R(sd * 0.55, 4, "Z") @ T((-0.02, sd * 0.17, 0))
        for i, sd in ((0, -1), (1, 1)):
            k = eyes[i] > 0.5
            put(self.eye[i], (0.62, sd * 0.178, 0.015), None, 1.0 if k else 0.0)
            put(self.lid[i], (0.62, sd * 0.208, 0.015), (0, 0, sd * 0.28), 0.0 if k else 1.0)
            retube(self.smile[i], [(1.02 - 0.047 * j, sd * (0.045 + 0.0165 * j), -0.075 - 0.012 * math.sin(math.pi * j / 8) + (0.012 if j > 6 else 0) * (j - 6)) for j in range(9)])
        return self

    def at(self, p):
        return self.root.matrix_basis @ V(p)


class Worm:
    """A caterpillar that crawls along a line: a row of soft balls. set(points) wants 9 places from head to tail."""

    def __init__(self, M, col=(0.56, 0.78, 0.32), col2=(0.98, 0.80, 0.28), r=0.13):
        a, b = mat("wrm", col, 0.6), mat("wrm2", col2, 0.6)
        self.q = [ball("wb", (0, 0, 0), r * (1.12 if i == 0 else 1.0 - 0.035 * i), b if i % 3 == 0 and i else a, 22) for i in range(9)]
        self.root = empty("worm")
        self.face = empty("wf")
        e = [ball("we", (s * 0.055, -0.120, 0.035), 0.030, M["eye"], 12) for s in (-1, 1)] + [tube("wa", [(s * 0.04, -0.03, 0.12), (s * 0.075, -0.06, 0.22)], 0.012, M["eye"]) for s in (-1, 1)]
        e += [tube("wm", [(0.040 * math.cos(x), -0.140 - 0.004, -0.028 + 0.022 * math.sin(x)) for x in [math.pi + math.pi * k / 10 for k in range(11)]], 0.0075, M["eye"])]
        for o in e:
            o.parent = self.face
        self.leg = [ball("wl", (0, 0, 0), r * 0.26, mat("wrm3", (0.36, 0.50, 0.20), 0.6), 10) for _ in range(16)]

    def set(self, P, face=0.0, s=1.0, on=True):
        for i, o in enumerate(self.q):
            put(o, P[i], None, s if on else 0.0)
        put(self.face, P[0], (0, 0, face), s if on else 0.0)
        for i, o in enumerate(self.leg):
            p = V(P[1 + i // 2])
            put(o, tuple(p + V((0, -0.055 * s if i % 2 else 0.055 * s, -0.115 * s))), None, s if on else 0.0)
        show([*self.q, *self.leg, self.face], on)


def crawl(t, x0, z0, dx=0.17, hump=0.055, sp=5.0, y=0.0):
    """Nine places of a caterpillar with its head at x0, walking to +x with a wave through its body."""
    return [(x0 - dx * i + 0.018 * math.sin(sp * t - 0.9 * i), y, z0 + hump * max(0.0, math.sin(sp * t - 0.9 * i))) for i in range(9)]

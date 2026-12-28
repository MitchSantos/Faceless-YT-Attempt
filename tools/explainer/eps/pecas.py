"""Parts shared by CuboLab EP145 and later: a dog, falling streaks, arrows, a pump, a frame for photos."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import PI, R, T, V, ball, blob, box, cyl, empty, join, mat, prism, put, ring, show, tube  # noqa: E402


class Dog:
    """A clay dog that sits or stands. Its nose points to -y, like the people's."""

    def __init__(self, M, fur=(0.80, 0.56, 0.30), ear=(0.46, 0.28, 0.16), belly=(0.96, 0.90, 0.78), collar=None, n=""):
        f, e, b = mat("dfur" + n, fur, 0.8), mat("dear" + n, ear, 0.8), mat("dbel" + n, belly, 0.8)
        co = collar or M["accent"]
        self.root = empty("dog")
        # sitting
        self.sit = [blob("d0", (0, 0.10, 0.34), (0.25, 0.27, 0.36), f, 28), blob("d1", (0, -0.075, 0.37), (0.16, 0.12, 0.24), b, 22)]
        for s in (-1, 1):
            self.sit += [blob("d2", (s * 0.22, 0.08, 0.17), (0.12, 0.23, 0.17), f, 22), blob("d3", (s * 0.25, -0.17, 0.05), (0.085, 0.14, 0.055), b, 18), cyl("d4", (s * 0.105, -0.13, 0.20), 0.070, 0.38, f, 20), blob("d5", (s * 0.105, -0.17, 0.05), (0.082, 0.12, 0.055), b, 18)]
        # standing
        self.std = [blob("e0", (0, 0.0, 0.48), (0.22, 0.44, 0.23), f, 28), blob("e1", (0, -0.24, 0.45), (0.19, 0.22, 0.23), f, 24)]
        self.leg = []
        for i, (s, y) in enumerate(((-1, -0.28), (1, -0.28), (-1, 0.28), (1, 0.28))):
            g = empty("dleg", (s * 0.125, y, 0.40))
            for o in (cyl("e2", (0, 0, -0.17), 0.068, 0.36, f, 18), blob("e3", (0, -0.035, -0.35), (0.078, 0.11, 0.055), b, 16)):
                o.parent = g
            self.leg.append(g)
            self.std += [g]
        for o in self.sit + self.std:
            o.parent = self.root
        # tail
        self.tail = empty("dtail", parent=self.root)
        tube("e4", [(0, 0, 0), (0, 0.10, 0.10), (0, 0.15, 0.24), (0, 0.13, 0.36)], 0.045, f, taper=[1.1, 1.0, 0.9, 0.7]).parent = self.tail
        # head
        H = self.head = empty("dhead", parent=self.root)
        q = [blob("h0", (0, 0, 0.10), (0.27, 0.245, 0.235), f, 30), blob("h1", (0, -0.22, 0.02), (0.145, 0.135, 0.105), b, 24), blob("h2", (0, -0.345, 0.065), (0.055, 0.038, 0.042), M["eye"], 18), tube("h3", [(-0.120, -0.270, 0.030), (-0.085, -0.310, -0.018), (-0.040, -0.340, -0.034), (0, -0.350, -0.010), (0.040, -0.340, -0.034), (0.085, -0.310, -0.018), (0.120, -0.270, 0.030)], 0.011, M["eye"])]
        self.eye = []
        for s in (-1, 1):
            a = blob("h4", (s * 0.112, -0.205, 0.150), (0.043, 0.026, 0.054), M["eye"], 18)
            g = blob("h5", (s * 0.112 - 0.013, -0.229, 0.172), (0.013, 0.007, 0.015), M["white"], 10)
            self.eye.append((a, g))
            q += [a, g, blob("h6", (s * 0.105, -0.195, 0.235), (0.045, 0.028, 0.013), b, 12)]
        q.append(ring("h7", (0, 0.05, -0.115), 0.185, 0.034, co, (0.25, 0, 0), 30))
        q.append(cyl("h8", (0, -0.150, -0.165), 0.040, 0.018, mat("dtag", (0.98, 0.80, 0.24), 0.4), 20, (PI / 2, 0, 0)))
        self.tongue = blob("h9", (0.0, -0.275, -0.075), (0.047, 0.050, 0.075), mat("dtong", (0.94, 0.46, 0.48), 0.6), 18)
        q.append(self.tongue)
        self.ears = []
        for s in (-1, 1):
            g = empty("dearg", (s * 0.205, 0.0, 0.245), H)
            o = blob("h10", (s * 0.045, 0.0, -0.145), (0.070, 0.105, 0.185), e, 22)
            o.parent = g
            self.ears.append((g, s))
        for o in q:
            o.parent = H

    def set(self, loc, face=0.0, s=1.0, stand=False, tilt=0.0, look=(0.0, 0.0), nod=0.0, t=0.0, wag=1.0, ears=0.0, tongue=False, walk=None, eyes=1.0):
        """tilt: the head leans to one side. ears 0 = hanging, 1 = up. walk: distance walked (standing)."""
        self.root.matrix_basis = T(V(loc)) @ R(face, 4, "Z") @ cena.Matrix.Scale(s, 4)
        for o in self.sit:
            show(o, not stand)
        for o in self.std:
            show(o, stand)
        b = 0.0
        if stand:
            for i, g in enumerate(self.leg):
                a = 0.0 if walk is None else 0.55 * math.sin(walk * 9 + (0 if i in (0, 3) else PI))
                g.rotation_euler = (a, 0, 0)
            b = 0.0 if walk is None else 0.015 * abs(math.sin(walk * 9))
        self.head.location = (0, -0.50, 0.72 + b) if stand else (0, -0.06, 0.80)
        self.head.rotation_euler = (nod, tilt, look[0])
        self.tail.location = (0, 0.40, 0.56) if stand else (0, 0.32, 0.10)
        self.tail.rotation_euler = (0.0 if stand else 0.35, 0.55 * wag * math.sin(t * 11), 0)
        for g, sg in self.ears:
            g.rotation_euler = (0, -sg * (1.05 * ears + 0.05 * math.sin(t * 2.3)), 0)
        show(self.tongue, tongue)
        for a, g in self.eye:
            a.scale = (a.scale[0], a.scale[1], max(0.12, eyes))
            show(g, eyes > 0.5)
        return self

    def at(self, p):
        return tuple(self.root.matrix_basis @ V(p))


def streaks(n, m, L=0.34, w=0.018):
    """n thin upright drops for rain (see rain())."""
    return [box("rn", (0, 0, 0), (w, w, L), m, 0.004) for _ in range(n)]


def rain(objs, t, x0, x1, y0, y1, z0, z1, v=5.0, k=1.0, seed=3):
    for i, o in enumerate(objs):
        r = random.Random(seed * 1000 + i)
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        u = (r.random() + t * v / (z1 - z0)) % 1
        put(o, (x, y, z1 - (z1 - z0) * u), None, k)


def arrow(name, m, L=0.7, w=0.16, d=0.08):
    """An arrow in the picture plane that points to +x; its tail is at the origin."""
    h = 1.9 * w
    return prism(name, [(0, -w / 2), (L - h, -w / 2), (L - h, -h * 0.62), (L, 0), (L - h, h * 0.62), (L - h, w / 2), (0, w / 2)], d, m, (0, 0, 0), min(0.02, d / 4))


def cross(name, m, r=0.4, w=0.10, d=0.07):
    a = box("x0", (0, 0, 0), (2 * r, d, w), m, 0.02)
    b = box("x1", (0, -0.012, 0), (2 * r, d, w), m, 0.02)
    a.rotation_euler, b.rotation_euler = (0, PI / 4, 0), (0, -PI / 4, 0)
    return join(name, [a, b])


def cloud(m, loc, k=1.0, d=0.12):
    return join("cloud", [blob("cl", (dx * k, 0, dz * k), (r * 1.2 * k, d, r * k), m, 20) for dx, dz, r in ((0, 0, 0.26), (0.28, -0.03, 0.20), (-0.30, -0.05, 0.19), (0.10, 0.12, 0.20))], loc)


def lens(name, m, r=0.62, grip=0.75):
    """A magnifying glass held up: the hole is at the origin, the grip points down to the right."""
    e = join(name, [ring("l0", (0, 0, 0), r, 0.055, m, (PI / 2, 0, 0), 56)])
    g = cyl("l1", ((r + grip / 2 + 0.03) * 0.707, 0, -(r + grip / 2 + 0.03) * 0.707), 0.075, grip, m, 24, (0, -PI / 4, 0))
    g.parent = e
    return e

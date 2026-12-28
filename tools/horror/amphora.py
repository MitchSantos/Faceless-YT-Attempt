"""EP110: the picture round Nobody's old jar. Red figures on black, drawn afresh for every moment, so that the painting moves.
draw(scene, u, t) returns an RGB array (h, w, 3), 0..1; scene is one of SCENES, u runs 0..1 through the scene, t is the time in seconds (for small movements).
World of the panel: x from -1 to 1, y from 0 (ground line) up to 2.3."""
import math

import numpy as np
from PIL import Image, ImageDraw

W, H, SS = 1200, 1440, 2
CLAY, DARK, INK, LIGHT, SEA, PALE = (198, 98, 44), (142, 62, 26), (16, 13, 12), (236, 208, 160), (58, 150, 112), (222, 134, 72)
S, C, PI = math.sin, math.cos, math.pi


def ease(u, a, b):
    k = min(1.0, max(0.0, (u - a) / (b - a)))
    return k * k * (3 - 2 * k)


def lerp(p, q, k):
    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)


def curve(P, closed=True, n=8):
    """A smooth line through the points."""
    P = [np.array(p, float) for p in P]
    m = len(P)
    out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]) if closed else (P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, m - 1)])
        for j in range(n):
            k = j / n
            out.append(0.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k * k + (3 * b - a - 3 * c + d) * k ** 3))
    if not closed:
        out.append(P[-1])
    return [tuple(p) for p in out]


class Pen:
    def __init__(self):
        self.im = Image.new("RGB", (W * SS, H * SS), INK)
        self.d = ImageDraw.Draw(self.im)
        self.k = W * SS / 2.0

    def q(self, p):
        return (W * SS / 2 + p[0] * self.k, H * SS - (p[1] + 0.10) * self.k)

    def fill(self, P, col=CLAY, smooth=True, edge=0.0):
        P = [self.q(p) for p in (curve(P) if smooth else P)]
        if edge:
            self.d.line(P + P[:2], fill=INK, width=int(edge * 2 * self.k), joint="curve")
        self.d.polygon(P, fill=col)

    def line(self, P, w=0.010, col=INK, smooth=True):
        P = [self.q(p) for p in (curve(P, False) if smooth and len(P) > 2 else P)]
        r = w * self.k / 2
        self.d.line(P, fill=col, width=max(1, int(w * self.k)), joint="curve")
        for p in (P[0], P[-1]):
            self.d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col)

    def dot(self, p, r, col=INK, ry=None):
        x, y = self.q(p)
        a, b = r * self.k, (ry or r) * self.k
        self.d.ellipse((x - a, y - b, x + a, y + b), fill=col)

    def ring(self, p, r, w, col=INK):
        self.line([(p[0] + r * C(a), p[1] + r * S(a)) for a in np.linspace(0, 2 * PI, 25)], w, col, False)

    def limb(self, a, b, c, r, col=CLAY, edge=0.012):
        """An arm or a leg through three points, r = its three radii."""
        for e, k in ((edge, INK), (0.0, col)):
            if e == 0.0 and k is INK:
                continue
            for p, s, q, w in ((a, r[0], b, r[1]), (b, r[1], c, r[2])):
                dx, dy = q[0] - p[0], q[1] - p[1]
                L = math.hypot(dx, dy) or 1e-6
                nx, ny = -dy / L, dx / L
                self.d.polygon([self.q(v) for v in ((p[0] + nx * (s + e), p[1] + ny * (s + e)), (q[0] + nx * (w + e), q[1] + ny * (w + e)), (q[0] - nx * (w + e), q[1] - ny * (w + e)), (p[0] - nx * (s + e), p[1] - ny * (s + e)))], fill=k)
            for p, s in ((a, r[0]), (b, r[1]), (c, r[2])):
                self.dot(p, s + e, k)

    def spiral(self, p, r, turns=1.6, w=0.009, col=INK, a0=0.0, s=1):
        self.line([(p[0] + r * (1 - 0.86 * k) * C(a0 + s * k * turns * 2 * PI), p[1] + r * (1 - 0.86 * k) * S(a0 + s * k * turns * 2 * PI)) for k in np.linspace(0, 1, 26)], w, col, False)


def bend(a, c, l1, l2, side):
    """The elbow between a and c."""
    dx, dy = c[0] - a[0], c[1] - a[1]
    d = min(max(math.hypot(dx, dy), 1e-4), (l1 + l2) * 0.999)
    k = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - k * k))
    L = math.hypot(dx, dy) or 1e-6
    ux, uy = dx / L, dy / L
    return (a[0] + ux * k - uy * h * side, a[1] + uy * k + ux * h * side), (a[0] + ux * d, a[1] + uy * d)


def man(g, x, y, h=0.62, d=1, lean=0.0, hands=((0.10, 0.52), (0.22, 0.55)), feet=((-0.07, 0.0), (0.09, 0.0)), nod=0.0, mouth=0.0, sit=0.0, back=1.0, eye=1.0):
    """Nobody, from the side. d = 1: he looks to the right. Everything in his own measure: feet at 0, the top of his cap at 1."""
    cl, sl = C(lean), S(lean)
    hip = 0.47 - 0.24 * sit

    def f(p):                                                   # leaning from the hips
        px, py = p
        if py > hip:
            px, py = px + (py - hip) * sl, hip + (py - hip) * cl
        return (x + d * px * h, y + py * h)
    u = lambda v: v * h    # noqa: E731
    L = lambda P: [f(p) for p in P]    # noqa: E731
    sh = (0.015, hip + 0.29)
    raw = lambda p: (x + d * p[0] * h, y + p[1] * h)    # noqa: E731

    def arm(i, far):
        a = f((sh[0] + (0.03 if far else -0.02), sh[1]))
        c = raw(hands[i])
        b, c = bend(a, c, u(0.165), u(0.165), -d)
        g.limb(a, b, c, (u(0.042), u(0.034), u(0.026)), DARK if far else CLAY)
        g.dot(c, u(0.036), DARK if far else CLAY)

    def leg(i, far):
        a = raw((-0.015 if not far else 0.02, hip + 0.01))
        c = raw((feet[i][0], feet[i][1] + 0.035))
        b, c = bend(a, c, u(0.235), u(0.235), d)
        g.limb(a, b, c, (u(0.062), u(0.046), u(0.028)), DARK if far else CLAY)
        g.fill([(c[0] - d * u(0.035), c[1] + u(0.02)), (c[0] + d * u(0.03), c[1] + u(0.022)), (c[0] + d * u(0.105), c[1] - u(0.012)), (c[0] + d * u(0.10), c[1] - u(0.036)), (c[0] - d * u(0.04), c[1] - u(0.036))], DARK if far else CLAY, edge=0.007)
    arm(0, True), leg(0, True)
    if back:                                                    # his cloak, behind him
        sw = 0.05 * back
        g.fill(L([(0.02, sh[1] + 0.05), (-0.10, sh[1] + 0.01), (-0.15 - sw, hip + 0.10), (-0.17 - 1.6 * sw, hip - 0.10), (-0.05, hip - 0.12), (-0.02, hip + 0.10)]), SEA, edge=0.008)
        for k in (0.3, 0.62):
            g.line(L([(-0.05 - 0.05 * k, sh[1]), (-0.09 - 0.06 * k - sw * k, hip + 0.08), (-0.07 - 0.10 * k - 1.4 * sw * k, hip - 0.09)]), 0.007)
    leg(1, False)
    # the tunic
    g.fill(L([(-0.075, sh[1] + 0.045), (0.06, sh[1] + 0.05), (0.095, sh[1] - 0.06), (0.075, hip + 0.06), (0.125, hip - 0.135), (0.0, hip - 0.155), (-0.12, hip - 0.13), (-0.075, hip + 0.06), (-0.10, sh[1] - 0.04)]), PALE, edge=0.010)
    for k in np.linspace(-0.08, 0.09, 6):
        g.line(L([(0.6 * k, hip + 0.03), (k * 1.05, hip - 0.135)]), 0.006, smooth=False)
    g.line(L([(-0.074, hip + 0.055), (0.0, hip + 0.040), (0.076, hip + 0.055)]), 0.020)
    for k in (-0.03, 0.02, 0.06):
        g.line(L([(k, sh[1] + 0.02), (k * 0.7 + 0.01, hip + 0.08)]), 0.005, smooth=False)
    # the head
    n = f((0.018, sh[1] + 0.045))
    top = f((0.030, sh[1] + 0.135))
    g.limb(n, lerp(n, top, 0.5), top, (u(0.034),) * 3)
    r = u(0.088)
    a = lean * 0.6 + nod
    ca, sa = C(a), S(a)
    e = lambda p: (top[0] + d * r * (p[0] * ca + p[1] * sa), top[1] + r * (p[1] * ca - p[0] * sa))    # noqa: E731
    E = lambda P: [e(p) for p in P]    # noqa: E731
    g.fill(E([(-0.2, 1.0), (0.5, 0.86), (0.80, 0.38), (1.12, -0.10), (0.88, -0.22), (0.92, -0.36), (0.80, -0.46), (0.90, -0.56 - 0.12 * mouth), (0.70, -0.80), (0.2, -0.86), (-0.45, -0.70), (-0.95, -0.3), (-1.0, 0.3), (-0.8, 0.8)]), CLAY, edge=0.009)
    g.fill(E([(0.80, -0.62 - 0.14 * mouth), (1.02, -1.24 - 0.14 * mouth), (0.42, -1.10), (-0.22, -0.72), (-0.30, -0.12), (0.02, -0.18), (0.24, -0.50), (0.62, -0.42)]), CLAY)
    g.fill(E([(0.76, -0.66 - 0.14 * mouth), (0.94, -1.14 - 0.14 * mouth), (0.42, -1.02), (-0.16, -0.68), (-0.24, -0.16), (0.02, -0.24), (0.24, -0.56), (0.58, -0.48)]), INK)
    if mouth > 0.1:
        g.fill(E([(0.55, -0.50), (0.92, -0.42), (0.86, -0.60 - 0.12 * mouth)]), INK)
    else:
        g.line(E([(0.56, -0.44), (0.86, -0.46)]), 0.006, smooth=False)
    g.fill(E([(-0.35, 0.42), (0.55, 0.62), (0.40, 0.30), (-0.05, 0.20), (-0.25, -0.45), (-0.80, -0.55), (-0.98, 0.1), (-0.85, 0.5)]), INK)
    if eye:
        g.fill(E([(0.30, 0.12), (0.52, 0.24), (0.78, 0.10), (0.54, 0.02)]), LIGHT, edge=0.004)
        g.dot(e((0.60, 0.12)), r * 0.10)
    else:
        g.line(E([(0.30, 0.10), (0.54, 0.02), (0.76, 0.10)]), 0.006)
    g.line(E([(0.26, 0.36), (0.55, 0.44), (0.82, 0.32)]), 0.006)
    g.fill(E([(-0.95, 0.42), (-0.2, 0.56), (0.76, 0.50), (0.62, 1.05), (0.05, 1.62), (-0.28, 1.68), (-0.62, 1.25), (-0.95, 0.85)]), SEA, edge=0.009)     # his cap
    g.line(E([(-0.92, 0.55), (-0.2, 0.70), (0.72, 0.63)]), 0.009)
    leg_ = f((0, 0))
    arm(1, False)
    return dict(mouth=e((1.05, -0.42)), top=e((-0.2, 1.7)), foot=leg_)


def face(g, x, y, r, jaw=0.0, look=(0.0, 0.0), lid=1.0, hair=0, tilt=0.0, beard=True, brow=0.0):
    """A giant's head from the front: one eye in the middle."""
    ca, sa = C(tilt), S(tilt)
    e = lambda p: (x + r * (p[0] * ca - p[1] * sa), y + r * (p[1] * ca + p[0] * sa))    # noqa: E731
    E = lambda P: [e(p) for p in P]    # noqa: E731
    for s in (-1, 1):
        g.dot(e((s * 0.98, -0.02)), r * 0.20, CLAY), g.ring(e((s * 0.99, -0.02)), r * 0.10, 0.008)
    if beard:
        n = 11
        for i in range(n):
            a = PI + (i + 0.5) / n * PI
            g.dot(e((0.86 * C(a), -0.20 + (0.88 + 0.42 * jaw) * S(a))), r * 0.25, CLAY)
        for i in range(n):
            a = PI + (i + 0.5) / n * PI
            p = e((0.86 * C(a), -0.20 + (0.88 + 0.42 * jaw) * S(a)))
            g.dot(p, r * 0.21, INK), g.spiral(p, r * 0.15, 1.3, 0.008, DARK, i, 1 if i % 2 else -1)
    g.fill(E([(0, 0.98), (0.62, 0.80), (0.94, 0.20), (0.84, -0.40), (0.50, -0.80 - 0.40 * jaw), (0, -0.94 - 0.44 * jaw), (-0.50, -0.80 - 0.40 * jaw), (-0.84, -0.40), (-0.94, 0.20), (-0.62, 0.80)]), CLAY, edge=0.010)
    if hair == 0:
        for i in range(9):
            a = PI * (0.08 + 0.84 * i / 8)
            p = e((0.90 * C(a), 0.10 + 0.92 * S(a)))
            g.dot(p, r * 0.215, CLAY), g.dot(p, r * 0.18, INK), g.spiral(p, r * 0.12, 1.2, 0.007, DARK, i)
    elif hair == 1:                                             # bald, with a tuft
        for s in (-1, 0, 1):
            g.line(E([(0.05 * s, 0.94), (0.14 * s, 1.18), (0.34 * s, 1.30)]), 0.020, CLAY), g.line(E([(0.05 * s, 0.94), (0.14 * s, 1.18), (0.34 * s, 1.30)]), 0.010)
    else:                                                       # a fringe
        g.fill(E([(-1.06, 0.06), (-0.98, 0.80), (-0.38, 1.20), (0.38, 1.20), (0.98, 0.80), (1.06, 0.06), (0.74, 0.50), (0.36, 0.44), (0, 0.58), (-0.36, 0.44), (-0.74, 0.50)]), CLAY)
        g.fill(E([(-0.92, 0.24), (-0.84, 0.72), (-0.33, 1.05), (0.33, 1.05), (0.84, 0.72), (0.92, 0.24), (0.72, 0.60), (0.36, 0.53), (0, 0.67), (-0.36, 0.53), (-0.72, 0.60)]), INK)
    # the eye
    w, hh = 0.40, 0.25 * max(0.06, lid)
    if lid > 0.15:
        g.fill(E([(-w, 0.20), (-w * 0.5, 0.20 + hh), (0, 0.20 + hh * 1.22), (w * 0.5, 0.20 + hh), (w, 0.20), (w * 0.5, 0.20 - hh * 0.9), (0, 0.20 - hh * 1.1), (-w * 0.5, 0.20 - hh * 0.9)]), LIGHT, edge=0.009)
        g.dot(e((0.16 * look[0], 0.20 + 0.08 * look[1])), r * min(0.17, hh * 0.9)), g.dot(e((0.16 * look[0] + 0.05, 0.27 + 0.08 * look[1])), r * 0.045, LIGHT)
    else:
        g.line(E([(-w, 0.24), (-w * 0.5, 0.12), (0, 0.08), (w * 0.5, 0.12), (w, 0.24)]), 0.014)
        for k in (-0.6, -0.2, 0.2, 0.6):
            g.line(E([(w * k, 0.10 + 0.05 * abs(k)), (w * k * 1.15, -0.02)]), 0.008, smooth=False)
    g.line(E([(-0.50, 0.50 + 0.10 * brow), (0, 0.60 - 0.04 * brow), (0.50, 0.50 + 0.10 * brow)]), 0.022)
    # nose and mouth
    g.line(E([(-0.05, 0.00), (-0.16, -0.24), (-0.12, -0.32), (0, -0.28), (0.12, -0.32), (0.16, -0.24), (0.05, 0.00)]), 0.010)
    if jaw > 0.12:
        g.fill(E([(-0.38, -0.46), (0, -0.42), (0.38, -0.46), (0.32, -0.60 - 0.40 * jaw), (0, -0.68 - 0.46 * jaw), (-0.32, -0.60 - 0.40 * jaw)]), INK)
        g.fill(E([(-0.18, -0.62 - 0.36 * jaw), (0, -0.52 - 0.34 * jaw), (0.18, -0.62 - 0.36 * jaw), (0, -0.66 - 0.42 * jaw)]), DARK)
        g.fill(E([(-0.30, -0.47), (0, -0.44), (0.30, -0.47), (0.27, -0.53), (-0.27, -0.53)]), LIGHT, False)
    else:
        g.line(E([(-0.26, -0.52), (0, -0.56), (0.26, -0.52)]), 0.012)


def giant(g, x, y, h=1.5, jaw=0.0, look=(0, 0), hands=None, lid=1.0, lean=0.0, brow=0.0, hop=0.0):
    """The giant sitting on his rock, from the front, in a sheepskin."""
    y += hop
    q = lambda px, py: (x + (px + lean * py * 0.5) * h, y + py * h)    # noqa: E731
    u = lambda v: v * h    # noqa: E731
    for s in (-1, 1):                                           # legs: knees apart
        a, b, c = q(s * 0.10, 0.27), q(s * 0.26, 0.30), q(s * 0.24, 0.05)
        g.limb(a, b, c, (u(0.085), u(0.075), u(0.045)), CLAY, 0.012)
        g.fill([q(s * 0.20, 0.07), q(s * 0.29, 0.06), q(s * 0.36, 0.015), q(s * 0.33, -0.005), q(s * 0.20, -0.005)], CLAY, edge=0.009)
        for k in range(3):
            g.line([q(s * (0.335 - 0.026 * k), 0.028), q(s * (0.325 - 0.026 * k), 0.002)], 0.007, smooth=False)
    g.fill([q(-0.15, 0.66), q(0.15, 0.66), q(0.225, 0.50), q(0.235, 0.34), q(0.14, 0.22), q(-0.14, 0.22), q(-0.235, 0.34), q(-0.225, 0.50)], CLAY, edge=0.012)     # belly
    g.fill([q(-0.20, 0.67), q(-0.06, 0.66), q(0.10, 0.44), q(0.24, 0.36), q(0.25, 0.22), q(0.0, 0.16), q(-0.25, 0.22), q(-0.24, 0.48)], PALE, edge=0.010)               # sheepskin
    for i, (px, py) in enumerate(((-0.16, 0.58), (-0.08, 0.55), (-0.17, 0.48), (-0.07, 0.45), (0.02, 0.44), (-0.18, 0.37), (-0.08, 0.35), (0.02, 0.35), (0.11, 0.35), (0.19, 0.31), (-0.17, 0.27), (-0.07, 0.25), (0.03, 0.25), (0.13, 0.25))):
        g.spiral(q(px, py), u(0.036), 1.4, 0.009, INK, 0.7 * i, 1 if i % 2 else -1)
    g.line([q(0.10, 0.56), q(0.13, 0.545), q(0.15, 0.56)], 0.009)
    face(g, *q(0.0, 0.80), u(0.155), jaw, look, lid, 0, 0.06 * S(9 * jaw), True, brow)
    for s in (-1, 1):
        a = q(s * 0.185, 0.61)
        c = hands[0 if s < 0 else 1] if hands else (s * 0.26, 0.33)
        b, c = bend(a, q(*c), u(0.20), u(0.20), s)
        g.limb(a, b, c, (u(0.068), u(0.054), u(0.040)), CLAY, 0.012)
        g.dot(c, u(0.056) + 0.010), g.dot(c, u(0.056), CLAY)
        for k in (-1, 0, 1):
            g.line([(c[0] + k * u(0.020), c[1] - u(0.010)), (c[0] + k * u(0.024), c[1] - u(0.045))], 0.006, smooth=False)


def cheese(g, p, r, a=0.0, cut=False):
    g.dot(p, r + 0.009), g.dot(p, r, LIGHT), g.ring(p, r * 0.86, 0.006, DARK)
    for i, (b, k, s) in enumerate(((0.4, 0.50, 0.17), (2.1, 0.55, 0.12), (3.6, 0.42, 0.20), (5.0, 0.60, 0.13), (1.2, 0.10, 0.12))):
        g.dot((p[0] + r * k * C(a + b), p[1] + r * k * S(a + b)), r * s, DARK)


def cave(g, x0=-0.96, x1=0.96, top=2.12):
    """The mouth of the cave: a thick wavy line with stones on it."""
    P = [(x0, 0.0), (x0 + 0.03, 0.6), (x0 + 0.02, 1.2), (x0 + 0.13, 1.72), (x0 + 0.42, top - 0.08), (0.5 * (x0 + x1), top), (x1 - 0.42, top - 0.06), (x1 - 0.13, 1.74), (x1 - 0.02, 1.2), (x1 - 0.03, 0.6), (x1, 0.0)]
    P = [(a + 0.022 * S(9 * b + 3 * a), b + 0.018 * S(11 * a)) for a, b in P]
    g.line(P, 0.085, DARK), g.line(P, 0.052, CLAY), g.line(P, 0.012, INK)


def sheep(g, x, y, h, d=1, graze=0.0):
    f = lambda p: (x + d * p[0] * h, y + p[1] * h)    # noqa: E731
    for px in (-0.30, -0.18, 0.16, 0.28):
        g.line([f((px, 0.34)), f((px + 0.01, 0.0))], 0.055 * h / 0.5, CLAY, False)
    g.fill([f(p) for p in ((-0.46, 0.52), (-0.36, 0.74), (0.0, 0.80), (0.34, 0.74), (0.44, 0.52), (0.30, 0.32), (0.0, 0.27), (-0.34, 0.32))], LIGHT, edge=0.009)
    for i, p in enumerate(((-0.32, 0.55), (-0.18, 0.66), (0.0, 0.68), (0.19, 0.66), (0.32, 0.54), (-0.17, 0.44), (0.0, 0.50), (0.17, 0.42))):
        g.spiral(f(p), 0.075 * h, 1.4, 0.008, DARK, i)
    k = 0.30 * graze
    g.fill([f(p) for p in ((0.36, 0.80 - k), (0.52, 0.92 - k), (0.66, 0.84 - k), (0.80, 0.62 - k), (0.72, 0.55 - k), (0.52, 0.62 - k), (0.40, 0.60))], CLAY, edge=0.008)
    g.dot(f((0.62, 0.77 - k)), 0.022 * h / 0.5 * 0.5)
    g.spiral(f((0.47, 0.80 - k)), 0.07 * h, 1.3, 0.010, INK, 0, -1)


LET = dict(O=[[(C(a) * 0.42, 0.5 + 0.46 * S(a)) for a in np.linspace(0, 2 * PI, 22)]], Y=[[(-0.40, 1.0), (0, 0.48), (0.40, 1.0)], [(0, 0.48), (0, 0)]], T=[[(-0.42, 1.0), (0.42, 1.0)], [(0, 1.0), (0, 0)]], I=[[(0, 1.0), (0, 0)]],
           S=[[(0.36, 1.0), (-0.36, 1.0), (0.10, 0.52), (-0.36, 0.0), (0.38, 0.0)]], Z=[[(-0.34, 1.0), (0.34, 1.0), (-0.34, 0.0), (0.36, 0.0)]])


def word(g, w, p, q, size, n=None, col=LIGHT, thick=0.13, wob=0.0):
    """Letters that come out of a mouth, from p towards q, as the old painters wrote them."""
    L = len(w)
    n = L if n is None else n
    for i, ch in enumerate(w):
        k = min(1.0, max(0.0, n - i))
        if k <= 0:
            continue
        c = lerp(p, q, (i + 0.5) / L)
        s = size * (0.4 + 0.6 * k)
        for P in LET[ch]:
            g.line([(c[0] + s * a, c[1] + s * (b - 0.5) + wob * S(2.1 * i)) for a, b in P], thick * s, col, False)


def border(g):
    """The key pattern below, the leaves above."""
    k = 0.125
    g.d.rectangle((0, *[g.q((0, 0.0))[1]], W * SS, H * SS), fill=CLAY)
    y0, y1 = -0.088, -0.018
    g.d.rectangle((0, g.q((0, y1))[1], W * SS, g.q((0, y0))[1]), fill=INK)
    for i in range(-9, 9):
        x = i * k
        g.line([(x, y0 + 0.012), (x, y1 - 0.012), (x + 0.092, y1 - 0.012), (x + 0.092, y0 + 0.030), (x + 0.040, y0 + 0.030), (x + 0.040, y1 - 0.030)], 0.010, CLAY, False)
        g.line([(x, y0 + 0.012), (x + 0.125, y0 + 0.012)], 0.010, CLAY, False)
    T_ = 2.215
    g.line([(-1.1, T_), (1.1, T_)], 0.012, CLAY, False)
    for i in range(-13, 13):
        x = i * 0.085
        g.fill([(x, T_ + 0.012), (x + 0.032, T_ + 0.045), (x + 0.022, T_ + 0.085), (x - 0.006, T_ + 0.045)], CLAY)


def shelf(g, n, x0=0.30, x1=0.92, y=1.18, wob=0.0):
    """The giant's cheeses, n of six are left."""
    g.line([(x0 - 0.05, y), (x1 + 0.03, y)], 0.030, CLAY, False)
    for i in range(6):
        if i < n:
            j, r = i % 3, 0.090
            cheese(g, (x0 + 0.09 + j * 0.205 + 0.10 * (i // 3) * (1 if j < 2 else 0), y + 0.018 + r + (i // 3) * 0.172), r, i) if i < 3 or j < 2 else None


# ---------------------------------------------------------------- what happens
def s_cave(g, u, t):
    cave(g), shelf(g, 6, 0.26, 0.86, 1.36)
    giant(g, 0.30, 0.0, 1.36, 0.0, (-0.9, -0.7), ((-0.25, 0.32), (0.25, 0.32)), brow=0.3 * S(2 * t))
    sheep(g, -0.30, 0.0, 0.30, -1, 0.5 + 0.5 * S(1.6 * t))
    k = ease(u, 0.0, 0.6)
    w = S(13 * t) * (1 - ease(u, 0.52, 0.62))
    man(g, -1.06 + 0.36 * k, 0.0, 0.60, 1, -0.06, ((0.20, 0.50 + 0.03 * w), (0.12, 0.46 - 0.03 * w)), ((-0.10 * w, 0.02 * max(0, w)), (0.11 * w, 0.02 * max(0, -w))), 0.0 - 0.30 * k)


def s_ask(g, u, t):
    cave(g), shelf(g, 6, 0.26, 0.86, 1.36)
    k = ease(u, 0.0, 0.35)
    giant(g, 0.34 - 0.06 * k, 0.0, 1.36, 0.45 * abs(S(9 * t)) * (0.2 < u < 0.85), (-1.0, -0.9), ((-0.42 * k - 0.24 * (1 - k), 0.44 * k + 0.32 * (1 - k)), (0.25, 0.32)), lean=-0.20 * k, brow=0.8)
    man(g, -0.68, 0.0, 0.60, 1, -0.10, ((0.13, 0.50), (0.06, 0.45)), nod=-0.42)


def s_name(g, u, t):
    k = ease(u, 0.0, 0.2)
    m = man(g, -0.44, -0.72, 1.95, 1, -0.05, ((0.24, 0.50), (0.02, 0.62)), nod=-0.24, mouth=0.9 * abs(S(7 * t)) * (0.08 < u < 0.7))
    word(g, "OYTIS", (m["mouth"][0] + 0.08, m["mouth"][1] + 0.02), (0.96, 1.62), 0.145, 6.5 * u * k * 1.2, wob=0.008)


def s_gone(g, u, t):
    cave(g)
    n = 0
    shelf(g, n, 0.26, 0.86, 1.36)
    giant(g, 0.36, 0.0, 1.36, 0.0, (0, 0), ((-0.24, 0.30), (0.24, 0.30)), lid=0.0, lean=0.03 * S(2.4 * t))
    word(g, "ZZ", (0.02, 1.52), (-0.10, 1.78), 0.075, 2.0, CLAY)
    x = -0.22 - 0.62 * u
    w = S(12 * t)
    a = -(x + 0.2) / 0.20
    cheese(g, (x - 0.30, 0.20), 0.20, a)
    man(g, x, 0.0, 0.60, -1, 0.34, ((0.30, 0.52), (0.28, 0.58)), ((-0.12 + 0.12 * w, 0.03 * max(0, w)), (-0.06 - 0.12 * w, 0.03 * max(0, -w))), 0.0)
    for i in range(3):
        cheese(g, (x + 0.02 + 0.02 * S(5 * t + i), 0.70 + 0.10 * i), 0.052, i)


def s_yell(g, u, t):
    cave(g), shelf(g, 0, 0.26, 0.86, 1.36)
    j = ease(u, 0.05, 0.3)
    sh = 0.012 * S(40 * t) * j
    giant(g, 0.10 + sh, 0.0, 1.42, 0.95 * j, (0.0, 0.7), ((-0.36, 0.80 + 0.02 * S(31 * t)), (0.36, 0.80 - 0.02 * S(29 * t))) if j > 0.5 else ((-0.25, 0.32), (0.25, 0.32)), brow=1.4 * j, hop=0.03 * abs(S(13 * t)) * j)


def s_come(g, u, t):
    k = [ease(u, 0.02 + 0.10 * i, 0.30 + 0.10 * i) for i in range(3)]
    giant(g, 0.0, -0.62, 1.42, 0.2, (0.0, 1.0), ((-0.34, 0.86), (0.34, 0.86)), brow=1.2)
    cave(g)
    if k[0] > 0.02:                                             # they lean in from outside, over the edge
        face(g, -0.98 + 0.44 * k[0], 1.62, 0.33, 0.28 * abs(S(8 * t)) * (0.55 < u), (0.5, -1.0), 1.0, 1, -0.30, False)
    if k[1] > 0.02:
        face(g, 1.00 - 0.46 * k[1], 1.66, 0.32, 0.20 * abs(S(7 * t + 1)) * (0.5 < u), (-0.6, -1.0), 1.0, 2, 0.28, False)
    if k[2] > 0.02:
        face(g, 0.0, 2.42 - 0.72 * k[2], 0.28, 0.24 * abs(S(9 * t + 2)) * (0.6 < u), (0.1, -1.0), 1.0, 0, 0.0, True)


def s_roar(g, u, t):
    j = ease(u, 0.0, 0.10) * (1 - 0.7 * ease(u, 0.75, 1.0))
    s = 0.012 * S(46 * t) * j
    face(g, 0.0 + s, 0.98, 0.70 + 0.05 * j, 1.0 * j, (0.0, 0.4), 1.0, 0, 0.03 * S(37 * t) * j, True, 1.5)
    word(g, "OYTIS", (-0.98, 1.98), (0.98, 1.98), 0.30 + 0.04 * j, 40 * u, LIGHT, 0.15, 0.03 * S(30 * t) * j)


def s_bed(g, u, t):
    for i, (x, y, hr) in enumerate(((-0.10, 1.42, 1), (0.10, 0.76, 2), (-0.10, 0.10, 0))):
        b = 0.018 * S(2.2 * t + 1.3 * i)
        d = 1 if i % 2 == 0 else -1
        face(g, x - d * 0.58, y + 0.32, 0.215, 0.25 + 9 * b, (0, 0), 0.0, hr, d * 0.30, hr != 1)
        g.fill([(x - d * 0.42, y + 0.10), (x - d * 0.38, y + 0.36 + b), (x - d * 0.10, y + 0.46 + 1.5 * b), (x + d * 0.30, y + 0.36 + b), (x + d * 0.72, y + 0.30), (x + d * 0.80, y + 0.10)], SEA if False else PALE, edge=0.012)
        for k in range(7):
            q = x - d * (0.36 - 0.17 * k)
            g.line([(q, y + 0.12), (q + d * 0.02, y + 0.26 + 0.05 * S(1 + 0.8 * k))], 0.011, DARK)
        for k in (0, 1):                                        # feet at the end
            g.fill([(x + d * (0.76 + 0.02 * k), y + 0.12), (x + d * (0.80 + 0.03 * k), y + 0.36 + 0.02 * k), (x + d * (0.86 + 0.03 * k), y + 0.38), (x + d * (0.87 + 0.02 * k), y + 0.12)], CLAY, edge=0.009)
        g.line([(x - d * 0.84, y + 0.08), (x + d * 0.90, y + 0.08)], 0.050, CLAY, False)
        for s in (-0.80, 0.84):
            g.line([(x + d * s, y + 0.08), (x + d * s, y - 0.06)], 0.050, CLAY, False)
        word(g, "ZZ", (x - d * 0.50, y + 0.56), (x - d * 0.24, y + 0.60), 0.085, 2 * ease(S(1.6 * t + i), -0.4, 0.4), LIGHT)


def s_ship(g, u, t):
    r = 0.05 * S(2.3 * t)
    y = 0.42 + 0.03 * S(2.6 * t)
    f = lambda px, py: (px * C(r) - py * S(r), y + px * S(r) + py * C(r))    # noqa: E731
    g.line([f(0.05, 0.1), f(0.05, 1.42)], 0.034, CLAY, False)
    b = 0.05 * S(1.7 * t)
    g.fill([f(-0.44, 1.32), f(0.05, 1.36), f(0.54, 1.32), f(0.62 + b, 0.98), f(0.50, 0.62), f(0.05, 0.56), f(-0.40, 0.62), f(-0.36 + b, 0.98)], LIGHT, edge=0.010)
    for k in (-0.28, -0.06, 0.16, 0.38):
        g.line([f(k, 1.31), f(k + 0.06 + b, 0.97), f(k, 0.62)], 0.028, SEA)
    g.fill([f(-0.84, 0.44), f(-0.72, 0.14), f(-0.40, -0.05), f(0.30, -0.06), f(0.66, 0.10), f(0.80, 0.42), f(0.86, 0.60), f(0.66, 0.36), f(0.45, 0.20), f(-0.45, 0.20), f(-0.70, 0.34)], CLAY, edge=0.012)
    g.line([f(-0.66, 0.16), f(-0.36, 0.06), f(0.30, 0.05), f(0.62, 0.18)], 0.012)
    g.fill([f(-0.62, 0.17), f(-0.55, 0.235), f(-0.46, 0.17), f(-0.55, 0.12)], LIGHT, edge=0.007), g.dot(f(-0.54, 0.175), 0.024)
    j = abs(S(7.5 * t))
    m = f(-0.10, 0.20)
    man(g, m[0], m[1] + 0.05 * j, 0.50, -1, -0.10, ((0.17, 1.10), (-0.13, 1.10)), ((-0.09, 0.10 * j), (0.10, 0.0)), -0.3, 0.8)
    for i in range(3):
        c = f(0.24 + 0.17 * i, 0.265)
        cheese(g, c, 0.078, i)
    c = (m[0] + 0.005, m[1] + 0.05 * j + 0.60)
    cheese(g, (c[0], c[1] + 0.05), 0.085, 3 * t)
    for row, (yy, col) in enumerate(((0.30, DARK), (0.17, CLAY), (0.05, CLAY))):
        x = -1.25 + ((0.30 * t * (1 + 0.3 * row)) % 0.25)
        while x < 1.2:
            g.line([(x, yy - 0.05), (x + 0.10, yy + 0.05), (x + 0.17, yy + 0.02), (x + 0.15, yy - 0.02), (x + 0.12, yy - 0.01)], 0.022, col)
            g.line([(x, yy - 0.05), (x + 0.25, yy - 0.05)], 0.018, col, False)
            x += 0.25


def house(g, lit=0.0):
    for x in (0.02, 0.86):
        g.fill([(x - 0.055, 0.0), (x + 0.055, 0.0), (x + 0.042, 1.36), (x - 0.042, 1.36)], CLAY, False)
        for k in (-0.02, 0.0, 0.02):
            g.line([(x + k, 0.06), (x + 0.8 * k, 1.30)], 0.006, smooth=False)
        g.fill([(x - 0.085, 1.36), (x + 0.085, 1.36), (x + 0.085, 1.42), (x - 0.085, 1.42)], CLAY, False)
    g.fill([(-0.12, 1.42), (1.0, 1.42), (1.0, 1.52), (-0.12, 1.52)], CLAY, False)
    g.fill([(-0.16, 1.54), (1.04, 1.54), (0.44, 1.98)], CLAY, False), g.fill([(0.02, 1.58), (0.86, 1.58), (0.44, 1.88)], INK, False)
    g.fill([(0.44 + 0.05 * C(a), 1.685 + 0.05 * S(a)) for a in np.linspace(0, 2 * PI, 9)[:-1]], CLAY)
    g.fill([(0.16, 0.0), (0.72, 0.0), (0.72, 1.18), (0.16, 1.18)], PALE, False)          # the door
    g.line([(0.44, 0.0), (0.44, 1.18)], 0.010, smooth=False)
    for x in (0.19, 0.47):
        for y in (0.08, 0.62):
            g.line([(x, y), (x + 0.22, y), (x + 0.22, y + 0.46), (x, y + 0.46), (x, y)], 0.009, smooth=False)
    for y in (0.58, 1.12, 0.04):
        for x in np.linspace(0.20, 0.68, 7):
            g.dot((x, y), 0.010)


def s_knock(g, u, t):
    house(g)
    k = ease(u, 0.0, 0.30)
    w = S(12 * t) * (1 - ease(u, 0.24, 0.32))
    b = max(0.0, S(18 * t)) * (0.34 < u < 0.62)
    man(g, -0.74 + 0.62 * k, 0.0, 0.86, 1, 0.05 + 0.03 * b, ((0.10, 0.46), (0.27 + 0.055 * b, 0.66)) if k > 0.98 else ((0.12 * w + 0.08, 0.46), (0.10 - 0.12 * w, 0.46)), ((-0.05 - 0.11 * w, 0.02 * max(0, w)), (0.07 + 0.11 * w, 0.02 * max(0, -w))), -0.10)


def s_shut(g, u, t):
    house(g)
    k = ease(u, 0.42, 0.70)
    m = 0.9 * abs(S(7 * t)) * (0.05 < u < 0.26)
    p = man(g, -0.16 - 0.10 * k, 0.0, 0.86, 1, 0.02 + 0.22 * k, ((0.14, 0.46 - 0.14 * k), (0.20, 0.52 - 0.18 * k)), ((-0.06, 0.0), (0.09 + 0.10 * k, 0.0)), -0.12 + 0.62 * k, m, sit=0.0, eye=1 - (k > 0.6))
    if u < 0.60:
        word(g, "OYTIS", (p["mouth"][0] - 0.10, p["mouth"][1] + 0.30), (p["mouth"][0] + 0.62, p["mouth"][1] + 0.30), 0.105, 40 * (u - 0.03), LIGHT)


SCENES = dict(cave=s_cave, ask=s_ask, name=s_name, gone=s_gone, yell=s_yell, come=s_come, roar=s_roar, bed=s_bed, ship=s_ship, knock=s_knock, shut=s_shut)
_wear = {}


def wear():
    """Two thousand years: scratches, thin places in the black, a crack."""
    if "k" not in _wear:
        r = np.random.default_rng(11)
        a = np.zeros((H, W), np.float32)
        for n, k in ((6, 0.35), (17, 0.30), (55, 0.22), (170, 0.18)):
            q = Image.fromarray(r.random((n * H // W + 1, n)).astype(np.float32)).resize((W, H), Image.BICUBIC)
            a += k * np.asarray(q)
        im = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(im)
        for i in range(120):
            x, y, b, L = r.uniform(0, W), r.uniform(0, H), r.uniform(0, 6.3), r.uniform(8, 60)
            d.line([(x, y), (x + L * C(b), y + L * S(b))], fill=int(r.uniform(40, 150)), width=1)
        for x, y, b in ((W * 0.16, 0, 1.45), (W * 0.93, H * 0.35, 2.6)):
            P = [(x, y)]
            for i in range(26):
                b += r.uniform(-0.45, 0.45) * 0.6 + (1.5 - b) * 0.05
                P.append((P[-1][0] + 34 * C(b), P[-1][1] + 34 * S(b)))
            d.line(P, fill=235, width=3)
        _wear["k"] = (a, np.asarray(im, np.float32) / 255)
    return _wear["k"]


def draw(scene, u, t):
    g = Pen()
    SCENES[scene](g, float(u), float(t))
    border(g)
    a = np.asarray(g.im.resize((W, H), Image.LANCZOS), np.float32) / 255
    n, s = wear()
    a = a * (0.80 + 0.40 * n[..., None])
    thin = np.clip((n - 0.62) * 5, 0, 1)[..., None] * 0.10
    a = a * (1 - thin) + thin * np.array((0.42, 0.20, 0.10), np.float32)
    s = s[..., None]
    return np.clip(a * (1 - 0.75 * s) + 0.75 * s * np.array((0.30, 0.19, 0.12), np.float32), 0, 1)


if __name__ == "__main__":
    import sys
    out = sys.argv[1]
    ims = [Image.fromarray((draw(n, u, u * 2.0 + 0.3) * 255).astype(np.uint8)).resize((300, 360)) for n in (sys.argv[2:] or SCENES) for u in (0.15, 0.5, 0.85)]
    c = min(9, len(ims))
    sh = Image.new("RGB", (c * 304, -(-len(ims) // c) * 364))
    for i, q in enumerate(ims):
        sh.paste(q, (i % c * 304, i // c * 364))
    sh.save(out)

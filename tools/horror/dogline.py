"""EP103: the dog I drew. Pencil strokes on a unit square: x to the right, y up, the paws at y = 0, about 1 high, his nose to the left.
Five legs, an ear too many on one side, one eye beside the head, and far too many teeth. dog(pose) -> [(kind, width, points (n, 2))] in the order in which they were drawn."""
import math

import numpy as np

PI = math.pi


def _cat(P, step=0.012):
    """A round line through the points."""
    P = np.array(P, float)
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        n = max(3, int(np.linalg.norm(c - b) / step))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(out + [P[-1:]])


def _straight(P, step=0.012):
    P = np.array(P, float)
    out = []
    for b, c in zip(P[:-1], P[1:]):
        n = max(2, int(np.linalg.norm(c - b) / step))
        out.append(b + (c - b) * np.linspace(0, 1, n, endpoint=False)[:, None])
    return np.concatenate(out + [P[-1:]])


def _hand(P, r, k=0.006):
    """A child's hand: it wanders, and never quite closes."""
    n = len(P)
    w = np.zeros((n, 2))
    for f, g in ((2.3, 1.0), (5.1, 0.55), (11.0, 0.28)):
        w += g * np.stack([np.sin(2 * PI * f * np.linspace(0, 1, n) + r.uniform(0, 6)), np.sin(2 * PI * f * np.linspace(0, 1, n) + r.uniform(0, 6))], 1)
    return P + k * w


def _round(cx, cy, rx, ry, a0=0.4, over=0.35, n=26, wob=0.05, r=None):
    a = a0 + np.linspace(0, 2 * PI + over, n)
    q = 1 + wob * np.sin(3 * a + 1.0) + 0.5 * wob * np.sin(5 * a)
    return np.stack([cx + rx * q * np.cos(a), cy + ry * q * np.sin(a)], 1)


def _teeth(top, n, long, sign, r):
    """A row of teeth along a line: up and down, and up and down."""
    top = np.array(top)
    at = np.linspace(0, len(top) - 1, 2 * n + 1).astype(int)
    out = []
    for i, j in enumerate(at):
        p = top[j].copy()
        if i % 2:
            p[1] += sign * long * r.uniform(0.70, 1.25)
            p[0] += r.uniform(-0.004, 0.004)
        out.append(p)
    return _straight(out)


def dog(pose="stand", seed=4):
    r = np.random.default_rng(seed)
    S = []

    def add(kind, w, P, k=0.006, twice=False):
        S.append((kind, w, _hand(np.array(P, float), r, k)))
        if twice:
            S.append((kind, w * 0.8, _hand(np.array(P, float)[int(0.06 * len(P)):] + r.uniform(-0.006, 0.006, 2), r, k * 1.6)))
    run = pose == "run"
    hx, hy = (0.250, 0.700) if not run else (0.225, 0.640)      # the head
    # the body: a potato
    add("y", 1.0, _cat(_round(0.80, 0.475 if not run else 0.500, 0.360, 0.150, 2.6, 0.5)), 0.008, True)
    # the head, a smaller potato
    add("y", 1.0, _cat(_round(hx, hy, 0.215, 0.172, 1.2, 0.5, wob=0.06)), 0.007, True)
    add("y", 1.0, _cat([(hx + 0.17, hy - 0.10), (hx + 0.235, hy - 0.155), (hx + 0.30, hy - 0.165)]))
    add("y", 1.0, _cat([(hx + 0.12, hy + 0.13), (hx + 0.26, hy + 0.06), (hx + 0.42, hy - 0.085)]))
    # two ears, both on the same side, and a third one that did not work out
    add("y", 1.0, _cat([(hx + 0.08, hy + 0.155), (hx + 0.10, hy + 0.285), (hx + 0.175, hy + 0.300), (hx + 0.185, hy + 0.190), (hx + 0.150, hy + 0.115)]), 0.005, True)
    add("y", 1.0, _cat([(hx + 0.17, hy + 0.115), (hx + 0.255, hy + 0.235), (hx + 0.325, hy + 0.190), (hx + 0.285, hy + 0.090), (hx + 0.200, hy + 0.050)]), 0.005, True)
    add("y", 0.8, _cat([(hx - 0.02, hy + 0.175), (hx - 0.015, hy + 0.235), (hx + 0.025, hy + 0.230)]), 0.004)
    # his mouth goes from one side of the head to the other, and a little further
    a = np.linspace(0, 1, 26)
    up = np.stack([hx - 0.255 + 0.470 * a, hy - 0.020 - 0.062 * np.sin(PI * a)], 1)
    lo = np.stack([hx - 0.255 + 0.470 * a, hy - 0.020 - (0.190 if not run else 0.225) * np.sin(PI * a) ** 0.62], 1)
    add("y", 1.05, _cat(up), 0.003, True), add("y", 1.05, _cat(lo), 0.003, True)
    add("y", 0.72, _teeth(up[1:-1], 15, 0.055, -1, r), 0.0012), add("y", 0.72, _teeth(lo[2:-2], 13, 0.048, 1, r), 0.0012)
    add("y", 0.72, _straight([(hx - 0.262, hy - 0.022), (hx - 0.280, hy - 0.060), (hx - 0.292, hy - 0.020), (hx - 0.312, hy - 0.052), (hx - 0.322, hy - 0.014)]), 0.001)      # and some teeth had no room left
    # the nose, scribbled full; the eyes: one where it belongs, one beside the head
    add("y", 0.9, _cat(_round(hx - 0.185, hy + 0.052, 0.034, 0.026, 0.0, 9.0, 60, 0.12)), 0.004)
    add("y", 0.9, _cat(_round(hx - 0.030, hy + 0.068, 0.046, 0.050, 0.0, 0.4)), 0.003), add("y", 0.9, _cat(_round(hx - 0.044, hy + 0.062, 0.011, 0.013, 0.0, 11.0, 50, 0.1)), 0.002)
    add("y", 0.9, _cat(_round(hx - 0.232, hy + 0.170, 0.056, 0.052, 2.0, 0.4)), 0.003), add("y", 0.9, _cat(_round(hx - 0.240, hy + 0.158, 0.014, 0.013, 0.0, 11.0, 50, 0.1)), 0.002)
    # the legs: one, two, three, four, five
    if run:
        L = (((0.53, 0.44), (0.40, 0.27), (0.20, 0.16)), ((0.62, 0.38), (0.50, 0.17), (0.34, 0.03)), ((0.80, 0.355), (0.83, 0.17), (0.74, 0.0)), ((0.98, 0.38), (1.12, 0.20), (1.30, 0.10)), ((1.06, 0.42), (1.24, 0.32), (1.45, 0.27)))
    else:
        L = (((0.530, 0.400), (0.515, 0.20), (0.520, 0.012)), ((0.635, 0.350), (0.650, 0.18), (0.632, 0.0)), ((0.780, 0.330), (0.770, 0.18), (0.790, 0.050)), ((0.930, 0.345), (0.945, 0.18), (0.925, 0.004)), ((1.055, 0.390), (1.080, 0.20), (1.070, 0.018)))
    for i, (a_, b_, c_) in enumerate(L):
        for d in (-0.022, 0.022):
            add("y", 1.0, _cat([(a_[0] + d, a_[1]), (b_[0] + d, b_[1]), (c_[0] + d * 0.8, c_[1] + 0.012)]), 0.004)
        x, y = c_
        add("y", 1.0, _cat([(x + 0.022, y + 0.012), (x - 0.020, y - 0.004), (x - 0.062, y - 0.002), (x - 0.074, y + 0.018), (x - 0.050, y + 0.034), (x - 0.018, y + 0.030)]), 0.002)
        for j in range(3 + (i == 2)):
            add("y", 0.7, _straight([(x - 0.066 + 0.015 * j, y + 0.012), (x - 0.074 + 0.015 * j, y - 0.012)]), 0.0005)
    # the tail: somebody was proud of this tail
    a = np.linspace(0, 4.6 * PI, 70)
    q = 0.012 + 0.0078 * a
    add("y", 1.0, _cat([(1.135, 0.515), (1.21, 0.575), (1.245, 0.660)]), 0.003), add("y", 1.0, np.stack([1.245 + 0.112 - q * np.cos(a[::-1]) - 0.0, 0.690 + q * np.sin(a[::-1])], 1) if False else np.stack([1.350 - q[::-1] * np.cos(a), 0.660 + q[::-1] * np.sin(a)], 1), 0.003)
    # the collar and its tag
    add("y", 1.3, _cat([(hx + 0.215, hy + 0.075), (hx + 0.262, hy - 0.03), (hx + 0.242, hy - 0.150)]), 0.003), add("y", 0.8, _cat(_round(hx + 0.222, hy - 0.190, 0.026, 0.026, 1.5, 0.5)), 0.002)
    # and some fur, quickly
    P = []
    x0, x1, cy = 0.50, 1.10, 0.475 if not run else 0.500
    for i in range(30):
        x = x0 + (x1 - x0) * i / 29
        h = 0.120 * math.sqrt(max(0.0, 1 - ((x - 0.80) / 0.36) ** 2))
        P.append((x + 0.035, cy + h * r.uniform(0.7, 1.02))), P.append((x - 0.020, cy - h * r.uniform(0.7, 1.05)))
    add("f", 0.62, _straight(P), 0.002)
    return S


def cloth(pose="stand"):
    """What he has between his teeth: a corner of a gray coat, torn off."""
    hx, hy = (0.250, 0.700) if pose != "run" else (0.225, 0.640)
    return np.array([(hx - 0.135, hy - 0.105), (hx - 0.020, hy - 0.120), (hx + 0.020, hy - 0.230), (hx - 0.012, hy - 0.330), (hx - 0.030, hy - 0.300), (hx - 0.058, hy - 0.372), (hx - 0.080, hy - 0.322), (hx - 0.112, hy - 0.392), (hx - 0.128, hy - 0.330), (hx - 0.165, hy - 0.348), (hx - 0.158, hy - 0.220)])


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1700, 700), (150, 152, 150))
    d = ImageDraw.Draw(im)
    for i, p in enumerate(("stand", "run")):
        f = lambda P: [(120 + 850 * i + 460 * x, 640 - 460 * y) for x, y in P]    # noqa: E731,B023
        for k, w, P in dog(p):
            d.line(f(P), fill=(238, 188, 20) if k == "y" else (226, 182, 40), width=max(1, int(6 * w)), joint="curve")
        if i:
            d.polygon(f(cloth(p)), fill=(70, 72, 76))
    im.save("/tmp/claude-0/s/373530575819/scratchpad/sign/dog103.png")
    print(sum(len(q[2]) for q in dog("stand")))

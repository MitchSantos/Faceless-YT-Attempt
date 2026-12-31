"""CuboLab EP92: "Por que o pica-pau não se machuca?" (no cushion: a hammer with a small brain). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_SLOW, T_OLD, T_NEW, T_HAM, T_BR, T_CART, T_END, T_CARD = 5.4, 10.2, 14.6, 19.0, 25.0, 28.2, 32.2, 36.8


def drum(t, per=2.1, on=1.4):
    """(how far forward the head is: 1 = beak on the wood, pecks so far)."""
    c = t % per
    n = 20 * (math.floor(t / per) * on + min(c, on))
    if c < on:
        return 0.5 + 0.5 * math.cos(2 * PI * 8 * c), n
    return 0.25 * smooth((c - on) / 0.15), n


class Pica:
    """A woodpecker that clings to a trunk; the wood starts at x 0 and is on its right."""

    def __init__(self, M, s=1.0):
        self.k = s
        ink, whi, red = mat("pink", (0.13, 0.14, 0.20), 0.5), mat("pwhite", (0.95, 0.93, 0.86), 0.5), mat("pred", (0.90, 0.16, 0.13), 0.45)
        beak, foot = mat("pbeak", (0.40, 0.38, 0.36), 0.35), mat("pfoot", (0.52, 0.46, 0.40), 0.5)
        self.root = empty("pica")
        b = [blob("b0", (0, 0, 0), (0.185, 0.175, 0.36), ink, 32), blob("b1", (0.055, 0, 0.02), (0.155, 0.150, 0.31), whi, 28)]
        for s_ in (-1, 1):
            b.append(blob("w0", (-0.045, s_ * 0.135, -0.04), (0.125, 0.060, 0.32), ink, 24))
            b += [blob("w1", (-0.02 + 0.03 * (k % 2), s_ * (0.190 - 0.006 * k), 0.14 - 0.10 * k), (0.045, 0.016, 0.022), whi, 12) for k in range(4)]
        body = join("body", b, (-0.36, 0, 0.0))
        body.rotation_euler = (0, -0.16, 0)
        tail = prism("tail", [(-0.36, -0.22), (-0.24, -0.26), (-0.02, -0.66), (-0.08, -0.70)], 0.15, ink, bevel=0.015)
        feet = [tube("ft", bez([(-0.26, q * 0.07, -0.10), (-0.13, q * 0.10, -0.12), (0.0, q * 0.10, -0.05 + 0.09 * k)], 8), 0.018, foot) for q in (-1, 1) for k in (-1, 0, 1)]
        self.neck = tube("neck", [(0, 0, 0)] * 9, 0.125, ink, taper=[1.15, 1.1, 1.05, 1, 1, 1, 1, 1, 1], res=8)
        bk = lathe("bk", [(0.066, 0.12), (0.052, 0.22), (0.026, 0.36), (0.010, 0.44), (0.0, 0.445)], beak, seg=20)
        bk.rotation_euler = (0, PI / 2, 0)
        self.head = join("head", [bk, ball("h0", (0, 0, 0), 0.165, ink, 32), blob("h1", (0.02, 0, -0.045), (0.150, 0.152, 0.085), whi, 24), *[blob("cr", (-0.055 - 0.045 * k, 0, 0.135 - 0.012 * k), (0.105, 0.055 - 0.008 * k, 0.085 - 0.008 * k), red, 18) for k in range(4)], *[ball("e0", (0.055, q * 0.126, 0.045), 0.050, whi, 18) for q in (-1, 1)], *[ball("e1", (0.066, q * 0.156, 0.047), 0.030, M["eye"], 14) for q in (-1, 1)], *[ball("e2", (0.078, q * 0.180, 0.060), 0.009, M["white"], 8) for q in (-1, 1)]])
        for o in (body, tail, *feet, self.neck, self.head):
            o.parent = self.root

    def set(self, loc, k=0.0, s=1.0, turn=0.0, t=0.0):
        """k 1: the beak touches the wood; turn: it looks at us."""
        put(self.root, loc, None, self.k * s)
        h = V((lerp(-0.70, -0.445, k), 0, lerp(0.50, 0.46, k)))
        self.head.location = h
        self.head.rotation_euler = (0, lerp(-0.12, 0.0, k), -turn)
        a = V((-0.41, 0, 0.18))
        retube(self.neck, bez([a, a.lerp(h, 0.5) + V((-0.03, 0, 0.02)), h], 8), [1.15, 1.1, 1.05, 1, 1, 1, 1, 1, 1])
        return self


def trunk(name, x, r=0.62, h=4.6, holes=()):
    bark, dark = mat("bark", (0.50, 0.36, 0.25), 0.8), mat("barkd", (0.30, 0.20, 0.14), 0.8)
    rr = random.Random(5)
    q = [lathe("t0", [(r * 1.22, 0.0), (r * 1.06, 0.18), (r, 0.5), (r, h), (0, h)], bark, seg=56)]
    for k in range(26):
        a, z = PI + rr.uniform(-0.4, 2.0), rr.uniform(0.3, h - 0.5)
        q.append(tube("t1", [(r * 1.004 * math.cos(a + 0.05 * math.sin(3 * u)), r * 1.004 * math.sin(a + 0.05 * math.sin(3 * u)), z + 0.45 * u) for u in (0, 0.33, 0.66, 1)], 0.016, dark, taper=[0.3, 1, 1, 0.3]))
    for a, z in holes:
        o = blob("t2", (r * math.cos(a), r * math.sin(a), z), (0.09, 0.09, 0.11), dark, 18)
        o.scale = (0.9, 0.9, 1.0)
        q.append(o)
    return join(name, q, (x, 0.12, 0.02))


def helmet(m):
    return join("helm", [lathe("h0", [(0.001, 0.30), (0.12, 0.285), (0.225, 0.21), (0.275, 0.09), (0.285, 0.0), (0.262, 0.0), (0.001, 0.02)], m, seg=40), box("h1", (0, -0.27, 0.015), (0.34, 0.17, 0.028), m, 0.012), *[tube("h2", bez([(x, -0.262, 0.05), (x, -0.15, 0.262), (x * 0.6, 0.0, 0.318), (x, 0.15, 0.262), (x, 0.262, 0.05)], 12), 0.014, m) for x in (-0.075, 0.075)]])


def wear(o, Y, z=0.335):
    o.matrix_basis = Y.M @ Y.B @ Y.H @ T((0, 0, z)) @ cena.Matrix.Diagonal((0.93, 0.93, 0.82, 1))


def brain(name, m, dk, stem=True):
    q = [blob("b0", (0, 0, 0), (0.62, 0.42, 0.46), m, 40), blob("b1", (0.36, 0.02, -0.30), (0.26, 0.24, 0.17), m, 24), tube("b2", [(0.20, 0.02, -0.34), (0.26, 0.02, -0.62)], 0.085, m)]
    if not stem:
        for o in q[1:]:
            bpy.data.objects.remove(o)
        q = q[:1]
    for k in range(7):
        x = -0.46 + 0.155 * k
        h = 0.46 * math.sqrt(max(0.05, 1 - (x / 0.62) ** 2))
        P = []
        for i in range(13):
            u = -0.85 + 1.7 * i / 12
            z = h * u
            xx = x + 0.050 * math.sin(u * 7 + k * 1.7)
            y = -0.42 * math.sqrt(max(0.0, 1 - (xx / 0.62) ** 2 - (z / 0.46) ** 2))
            P.append((xx, y - 0.002, z))
        q.append(tube("bw", P, 0.017, dk, taper=[0.3] + [1] * 11 + [0.3]))
    return join(name, q)


def coil(z0, z1, r, n=5):
    return [(r * math.cos(2 * PI * n * i / 60), r * math.sin(2 * PI * n * i / 60), lerp(z0, z1, i / 60)) for i in range(61)]


def build(st):
    M = st.M
    O = {}
    wood, metal, red = mat("wood", (0.80, 0.58, 0.34), 0.6), mat("steel", (0.70, 0.73, 0.78), 0.25), mat("spr", (0.94, 0.32, 0.24), 0.3)
    chip = mat("chip", (0.90, 0.72, 0.46), 0.6)
    yel = mat("yel", (0.98, 0.74, 0.16), 0.35)
    # ---- the tree
    st.set("arvore", 5.8, 4.6, (0.56, 0.62, 0.38), (0.56, 0.74, 0.84))
    trunk("trunk", 1.12, 0.66, 4.8, ((PI + 0.62, 1.62), (PI + 0.75, 2.9)))
    O["p1"] = Pica(M, 1.75)
    O["you"] = Boneco(M, you=True, s=1.3)
    O["h1"] = helmet(yel)
    O["chips"] = [(box("ch", (0, 0, 0), (0.07, 0.03, 0.045), chip, 0.008), k) for k in range(14)]
    # ---- slowly
    st.set("lenta", 5.8, 4.6, (0.56, 0.62, 0.38), (0.36, 0.46, 0.62))
    trunk("trunk2", 1.42, 0.72, 4.8)
    O["p2"] = Pica(M, 2.55)
    O["wave"] = [ring("wv", (0, 0, 0), 0.30, 0.022, mat("wv", (1.0, 0.86, 0.42), 0.3, emit=(1.0, 0.75, 0.3), strength=0.5), (PI / 2, 0, 0)) for _ in range(3)]
    # ---- inside the head: the old idea, then what the films showed
    st.set("cranio", 5.8, 4.6, (0.62, 0.54, 0.66), (0.42, 0.62, 0.62))
    lathe("bl", [(0.42, 0), (0.42, 3.0), (0, 3.0)], mat("bark", (0.50, 0.36, 0.25), 0.8), (1.62, 0.2, 0.02), 40)
    bone, pinkm, dk = mat("bone", (0.96, 0.91, 0.78), 0.5), mat("brainm", (0.94, 0.58, 0.60), 0.45), mat("braind", (0.72, 0.36, 0.42), 0.5)
    O["skull"] = join("skull", [cyl("s0", (0, 0.10, 0), 0.86, 0.36, bone, 72, (PI / 2, 0, 0)), cyl("s1", (0, -0.06, 0), 0.73, 0.10, mat("cave", (0.40, 0.26, 0.28), 0.7), 72, (PI / 2, 0, 0)), *[blob("cr", (-0.42 - 0.20 * k, 0.10, 0.76 - 0.12 * k), (0.42, 0.14, 0.26), mat("pred", (0.90, 0.16, 0.13), 0.45), 20) for k in range(3)], ring("s2", (0.0, -0.10, 0), 0.795, 0.045, mat("pink", (0.13, 0.14, 0.20), 0.5), (PI / 2, 0, 0))])
    O["br0"] = brain("br0", pinkm, dk)
    O["beak"] = join("beak", [prism("k0", [(0.0, 0.26), (0.0, -0.26), (1.02, -0.045), (1.05, 0.0), (1.02, 0.045)], 0.34, mat("pbeak", (0.40, 0.38, 0.36), 0.35), bevel=0.03), box("k1", (0.02, 0, 0), (0.10, 0.36, 0.62), metal, 0.03)])
    O["coil"] = tube("coil", [(0, 0, 0)] * 61, 0.036, red)
    O["dots"] = [ball("dt", (0, 0, 0), 0.075, mat("dot", (1.0, 0.84, 0.20), 0.3, emit=(1.0, 0.72, 0.1), strength=0.8), 20) for _ in range(3)]
    # ---- two hammers
    st.set("martelo", 5.8, 4.6, (0.72, 0.50, 0.34), (0.32, 0.46, 0.60))
    O["nail"], O["ham"] = [], []
    for i, x in enumerate((-0.74, 0.74)):
        box("wb", (x, 0, 0.42), (1.22, 1.1, 0.80), wood, 0.05)
        O["nail"].append(join("nail", [cyl("n0", (0, 0, 0.30), 0.036, 0.66, metal, 16), cyl("n1", (0, 0, 0.65), 0.100, 0.045, metal, 28)]))
        h = [box("m1", (0, 0, 0.40 if i == 0 else 0.22), (0.44, 0.44, 0.34), metal, 0.05), box("m2", (-0.02, 0.62, 0.40 if i == 0 else 0.22), (0.13, 1.1, 0.13), mat("handle", (0.90, 0.62, 0.30), 0.5), 0.04)]
        if i == 1:
            h += [box("m3", (0, 0, 0.03), (0.34, 0.34, 0.10), metal, 0.03)]
        O["ham"].append(join("ham", h))
    O["face"] = box("hf", (0, 0, 0), (0.36, 0.36, 0.09), metal, 0.03)
    O["hc"] = tube("hc", [(0, 0, 0)] * 61, 0.026, red)
    # ---- two brains, on a cart
    st.set("cerebro", 5.8, 4.6, (0.62, 0.54, 0.66), (0.86, 0.64, 0.42))
    O["cart"] = join("cart", [box("c0", (0, 0, 0.30), (2.7, 0.9, 0.12), wood, 0.03), *[cyl("c1", (x, y, 0.15), 0.15, 0.09, M["dark"], 28, (PI / 2, 0, 0)) for x in (-1.0, 1.0) for y in (-0.40, 0.40)]])
    O["b1"] = brain("b1", pinkm, dk, False)
    O["b2"] = brain("b2", pinkm, dk, False)
    O["ped"] = join("ped", [cyl("pd", (0, 0, 0.36), 0.20, 0.72, M["white"], 32)])
    O["stop"] = box("st", (1.62, 0, 0.36), (0.30, 1.2, 0.70), mat("stop", (0.86, 0.28, 0.22), 0.4), 0.05)
    # ---- the end
    st.set("fim", 5.8, 4.6, (0.56, 0.62, 0.38), (0.56, 0.74, 0.84))
    trunk("trunk3", 1.12, 0.66, 4.8, ((PI + 0.62, 1.55), (PI + 0.75, 3.0)))
    O["p3"] = Pica(M, 1.55)
    O["you3"] = Boneco(M, you=True, s=1.3)
    O["h3"] = helmet(yel)
    return O


OLD = [T_OLD + 1.0, T_OLD + 2.1, T_OLD + 3.2]
NEW = [T_NEW + 1.3, T_NEW + 2.5, T_NEW + 3.7]
HITS = [T_HAM + 1.2, T_HAM + 2.4, T_HAM + 3.6]


def strike(t, hits, back=0.40):
    """Forward (1) at each hit, drawn back in between."""
    a = 0.0
    for h in hits:
        u = t - h
        if -0.16 < u <= 0:
            a = max(a, ((u + 0.16) / 0.16) ** 2)
        elif 0 < u < back:
            a = max(a, 1 - smooth(u / back))
    return a


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "arvore":
        k, n = drum(t)
        O["p1"].set((0.46, 0.12, 2.02), k, t=t)
        Y = O["you"].set((-0.72, -0.35, 0.03), 0.45, armL=(0.3, 0.3), armR=(2.0 + 0.1 * S(t * 5), 0.1), look=(0.20, 0.42), mouth="o", brow=1.0, t=t, arrow=False)
        wear(O["h1"], Y)
        for o, i in O["chips"]:
            on = (t % 2.1) < 1.6
            u = (t * 1.7 + i / 14) % 1.0
            p = V((0.40 - (0.4 + 0.9 * ((i * 5) % 14) / 14) * u, 0.0 - 0.35 * ((i * 3) % 7) / 7, 2.80 + 0.55 * u * (0.4 + (i % 4) / 4) - 2.4 * u * u))
            put(o, p, (u * 9, u * 7 + i, 0), 1.2 * (1 - u) ** 0.3 if on and t > u / 1.7 else 0.0)
        return {"pts": {}, "n": n}
    if w == "lenta":
        a = t - T_SLOW
        c = (a + 0.55) % 1.5
        k = smooth(c / 0.55) ** 3 if c < 0.55 else 1 - smooth((c - 0.75) / 0.6)
        O["p2"].set((0.70, 0.12, 1.45), k, t=t)
        for i, o in enumerate(O["wave"]):
            u = (c - 0.55 - 0.10 * i) / 0.6
            put(o, (0.68, -0.30, 1.45 + 0.46 * 2.55), None, lerp(0.3, 2.4, u) if 0 < u < 1 else 0.0)
            if 0 < u < 1:
                o.scale = (lerp(0.3, 2.4, u),) * 2 + (max(0.05, 1 - u),)
        return {"pts": {}, "a": a}
    if w == "cranio":
        old = t < T_NEW
        k = strike(t, OLD if old else NEW)
        gone = smooth((t - T_NEW - 0.1) / 0.35)
        # how far the beak has gone in to the spring (old idea) — or nothing (what the films show)
        x0 = -0.62 + (0.13 if old else 0.42) * k + 0.24 * gone * 0
        push = 0.0
        if old:
            x0 = -0.62 + 0.40 * k
        zc = 1.92
        put(O["skull"], (x0, 0, zc), (0, 0, 0))
        wob = 0.0
        put(O["br0"], (x0 - 0.05 + wob, -0.30, zc + 0.05), None, 0.80)
        gap = lerp(0.42, 0.0, gone)
        squeeze = 0.26 * k if old else 0.0
        bx = x0 + 0.84 + gap - squeeze
        put(O["beak"], (bx, 0.0, zc - 0.08), None, 0.72 if old else lerp(0.72, 0.98, gone))
        if gone < 0.98:
            put(O["coil"], (x0 + 0.84, 0, zc - 0.08), (0, PI / 2, 0), 1.0)
            retube(O["coil"], coil(0.0, max(0.05, gap - squeeze), 0.17))
        else:
            put(O["coil"], s=0.0)
        on = pop(t, T_NEW + 0.7, 0.3)
        for o, p in zip(O["dots"], ((bx + 0.80, -0.24, zc - 0.08), (bx + 0.20, -0.24, zc - 0.08), (x0 + 0.30, -0.62, zc + 0.12))):
            put(o, p, s=on * (1 + 0.2 * S(t * 6)))
        return {"pts": {"m": (x0 + 1.02, -0.4, zc + 0.30), "b": (x0 - 0.05, -0.8, zc - 0.62)}, "old": old}
    if w == "martelo":
        a = t - T_HAM
        k = strike(t, HITS, 0.7)
        n = sum(t >= h for h in HITS)
        f = min(1.0, max(0.0, (t - HITS[max(0, n - 1)]) / 0.05)) if n else 0.0
        for i, x in enumerate((-0.74, 0.74)):
            d = (0.045, 0.205)[i]
            down = d * (max(0, n - 1) + f) if n else 0.0
            top = 0.82 + 0.68 - down
            O["nail"][i].location = (x, -0.10, 0.82 - down)
            z = lerp(top + 1.05 + 0.04 * S(t * 2 + i), top, k)
            tl = 0.42 * (1 - k)
            put(O["ham"][i], (x, -0.10, z + (0.10 if i == 0 else 0.02)), (-tl, 0, 0))
            if i == 0:
                sq = 0.26 * k
                O["ham"][0].location.z = z + 0.05 - sq * 0.55
                put(O["face"], (x, -0.10, z + 0.045 - 0.0), (-tl, 0, 0), 1.0)
                m0 = O["face"].location
                m1 = O["ham"][0].matrix_basis @ V((0, 0, 0.24))
                L = max(0.05, (m1 - V(m0)).length)
                put(O["hc"], tuple(m0), (-tl, 0, 0), 1.0)
                retube(O["hc"], coil(0.03, L, 0.13, 4))
        return {"pts": {"l": (-0.74, -0.8, 0.42), "r": (0.74, -0.8, 0.42)}, "n": n}
    if w == "cerebro":
        a = t - T_BR
        b = t - T_CART
        # on the cart: rolls in from the left and stops dead
        q = b - 0.9
        if b < 0:
            x = 0.0
        elif q < 0:
            x = lerp(-0.55, 0.10, (b / 0.9) ** 1.6)
        else:
            q2 = q % 2.0
            x = 0.10 if q < 1.1 else (lerp(0.10, -0.55, smooth((q - 1.1) / 0.5)) if q < 1.6 else lerp(-0.55, 0.10, min(1.0, max(0.0, (q - 1.75) / 0.6)) ** 1.6))
        h = 0.0
        for q0 in (0.9, 3.25):
            if b > q0:
                h = math.exp(-2.4 * (b - q0)) * C((b - q0) * 13)
        k = 0 if b < 0 else 1          # the camera cuts to the loaded cart
        put(O["cart"], (x, 0, 0.03), None, k)
        put(O["ped"], (1.0, 0, 0.03), None, (1, 1, 1 - k))
        put(O["stop"], None, None, k)
        base = lerp(0.03, 0.39, k)
        sz = 1 + 0.15 * h * (b > 0)
        put(O["b1"], (x * k - 0.42 + 0.16 * h, 0, base + 0.535 * sz), (0, 0.10 * h, 0), pop(a, 0.0, 0.4))
        s1 = 1.18 * pop(a, 0.0, 0.4)
        O["b1"].scale = (s1 * (1 - 0.18 * h * (b > 0)), s1, s1 * sz)
        put(O["b2"], lerp(1.0, 0.86, k) * V((1, 0, 0)) + V((x * k + 0.012 * h, 0, lerp(0.75, 0.39, k) + 0.058)), None, 1.18 / 8.9 * pop(a, 0.6, 0.4) * lerp(1.0, 1.0, k))
        return {"pts": {"y": (x * k - 0.42, -0.6, base + 1.36), "p": (x * k + lerp(1.0, 0.86, k), -0.6, lerp(1.30, 0.86, k))}, "a": a, "b": b, "n": 1 + 699 * smooth((a - 0.8) / 1.2)}
    if w == "fim":
        a = t - T_END
        kn = [0.8, 1.15, 1.5, 4.9, 5.25, 5.6]
        kk = strike(a, kn, 0.22)
        rat = 2.0 < a < 3.3 or a > 6.0 and (a - 6.0) % 2.4 < 1.3
        k = 0.5 + 0.5 * C(2 * PI * 8 * a) if rat else 0.0
        O["p3"].set((0.46, 0.12, 2.12), k, turn=0.9 * smooth((a - 0.7) / 0.2) * (1 - smooth((a - 1.7) / 0.2)), t=t)
        Y = O["you3"].set((-0.52, -0.42, 0.03), 0.95, armL=(1.35 + 0.35 * kk, 0.05), armR=(0.2, 0.2), look=(0.15, 0.42 if rat else 0.05), mouth="laugh" if rat else "smile", t=t, hop=0.06 * abs(S(t * 9)) * rat, arrow=False)
        wear(O["h3"], Y)
        return {"pts": {"k": (0.10, -0.8, 1.42), "r": (-0.35, -0.6, 3.30)}, "a": a, "rat": rat}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "arvore":
        return (f"{int(row['n'])} BICADAS", "ATÉ 20 POR SEGUNDO", GOLD, INK)
    if w == "lenta":
        return (f"{min(1200, round(1200 * smooth(row['a'] / 1.4), -1)):,.0f} g".replace(",", ".").replace("g", "g"), "A FREADA EM CADA BATIDA", RED, CREAM)
    if w == "cranio":
        return ("A IDEIA ANTIGA", None) if row["old"] else ("FILMARAM EM 2022", None, TEAL, CREAM)
    if w == "martelo":
        return (f"BATIDA {row['n']}", None) if row["n"] else ("QUAL PREGA MELHOR?", None, GOLD, INK)
    if w == "cerebro":
        if row["a"] < 0.8:
            return ("E O CÉREBRO DELE?", None, GOLD, INK)
        return (f"{row['n']:.0f} VEZES MENOR", "O CÉREBRO DO PICA-PAU, EM PESO", GOLD, INK, 60) if row["b"] < 0 else ("FREOU DE REPENTE", None, RED, CREAM)
    return ("TOC, TOC, TOC", None) if not row["rat"] else ("RATATATATÁ!", None, GOLD, INK)


EP = dict(
    end=END, title=("POR QUE O PICA-PAU", "NÃO SE MACHUCA?"), counter=counter, fstop=3.2,
    shots=[(0, "arvore", (0.0, 0, 1.92), 5.5, -5, 4), (T_SLOW, "arvore", (0.05, 0, 2.05), 5.0, 4, 4), (T_SLOW, "lenta", (0.0, 0, 1.98), 5.2, -4, 4, "cut"), (T_OLD, "lenta", (0.05, 0, 2.05), 4.7, 4, 4), (T_OLD, "cranio", (0.05, 0, 1.80), 5.4, -4, 4, "cut"), (T_NEW, "cranio", (0.05, 0, 1.80), 5.1, 0, 4), (T_HAM, "cranio", (0.05, 0, 1.80), 5.0, 4, 4),
           (T_HAM, "martelo", (0, 0, 1.55), 5.2, -5, 8, "cut"), (T_BR, "martelo", (0, 0, 1.45), 4.8, 4, 8), (T_BR, "cerebro", (0.1, 0, 1.15), 5.2, -4, 6, "cut"), (T_CART, "cerebro", (0.1, 0, 1.15), 5.0, 0, 6), (T_CART, "cerebro", (0.0, 0, 1.45), 6.9, 0, 6, "cut"), (T_END, "cerebro", (0.02, 0, 1.45), 6.7, 4, 6), (T_END, "fim", (0.0, 0, 1.92), 5.5, -5, 4, "cut"), (T_CARD - 0.1, "fim", (0.05, 0, 1.95), 5.2, 4, 4), (T_CARD + 1.2, "fim", (0.05, 0, 1.15), 8.4, 4, 4)],
    caps=[(0.0, "ELE BATE A CABEÇA NA MADEIRA"), (2.4, "O DIA INTEIRO! E NÃO DÓI?", GOLD, INK), (T_SLOW, "A CABEÇA PARA NA HORA"), (T_SLOW + 2.3, "É 1.200 VEZES A GRAVIDADE", RED, CREAM), (T_OLD, "TEM UM AMORTECEDOR ALI DENTRO?"), (T_OLD + 2.2, "ERA O QUE TODO MUNDO ACHAVA"), (T_NEW, "NÃO TEM!", RED, CREAM), (T_NEW + 1.4, "BICO E CABEÇA PARAM JUNTOS", TEAL, CREAM), (T_HAM, "UM MARTELO COM MOLA E UM DURO"), (T_HAM + 3.8, "MOLA SÓ GASTARIA A FORÇA", GOLD, INK), (T_BR, "O SEGREDO: CÉREBRO PEQUENO"), (T_CART, "O GRANDE BALANÇA MUITO…"), (T_CART + 1.8, "…O PEQUENO QUASE NADA", GOLD, INK), (T_END, "ELE É UM MARTELO COM ASAS"), (T_END + 2.3, "JÁ OUVIU UM DE PERTO?", GOLD, INK)],
    tags=[(T_OLD + 0.6, T_NEW, "m", "MOLA?", RED, CREAM, 0, 38), (T_HAM + 0.5, T_BR, "l", "COM MOLA", CREAM, INK, 0, 38), (T_HAM + 0.5, T_BR, "r", "DURO", CREAM, INK, 0, 38), (T_BR + 0.5, T_END, "y", "O NOSSO", CREAM, INK, 0, 38), (T_BR + 1.0, T_END, "p", "O DELE", GOLD, INK, 0, 38)],
    card=(T_CARD, [(RED, "NÃO TEM AMORTECEDOR", "bico e cabeça param juntos"), (GOLD, "CÉREBRO 700 VEZES MENOR", "pequeno e leve, ele aguenta a freada"), (TEAL, "ATÉ 20 BICADAS POR SEGUNDO", "um martelo com asas")], "PRÓXIMO: POR QUE O METAL PARECE GELADO?"),
    cues=[*[(2.1 * j + 0.125 * i, "knock.wav", 0.22) for j in range(3) for i in range(11) if 2.1 * j + 0.125 * i < T_SLOW - 0.1], *[(T_SLOW + 1.5 * i, "clonk_big.wav", 0.45) for i in range(4)], (T_SLOW + 0.3, "slide-down.wav", 0.2), *[(h, "boing.wav", 0.35) for h in OLD], (T_NEW, "puff.wav", 0.45), *[(h, "clonk_big.wav", 0.45) for h in NEW], *[(h, "clonk.wav", 0.5) for h in HITS], *[(h + 0.03, "boing.wav", 0.25) for h in HITS], (T_BR, "puff.wav", 0.3), (T_BR + 0.6, "squeak.wav", 0.4), (T_CART + 0.9, "clonk_big.wav", 0.5), (T_CART + 1.0, "boing.wav", 0.35), (T_CART + 3.25, "clonk_big.wav", 0.45), *[(T_END + x, "knock.wav", 0.5) for x in (0.8, 1.15, 1.5)], *[(T_END + 2.0 + 0.125 * i, "knock.wav", 0.22) for i in range(10)], (T_END + 2.3, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

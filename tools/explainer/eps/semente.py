"""CuboLab EP95: "A semente que esperou 2 mil anos" (Methuselah, the Judean date palm). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_RUN, T_DIG, T_POT, T_UP, T_MALE, T_HAN, T_DATE, T_ASK, T_CARD = 2.6, 10.8, 15.6, 18.0, 22.6, 26.2, 29.6, 33.4, 36.8


def seed(name, m, dk):
    """A date stone: long, with a groove."""
    return join(name, [blob("s0", (0, 0, 0), (0.30, 0.125, 0.125), m, 36), tube("s1", bez([(-0.24, -0.080, 0.02), (-0.10, -0.128, 0.0), (0.10, -0.128, 0.0), (0.24, -0.080, 0.02)], 14), 0.016, dk, taper=[0.3] + [1] * 13 + [0.3])])


class Palm:
    """A date palm; `set(k)` lets it grow from 0 to 1."""

    def __init__(self, seed_=1, face=None, M=None):
        r = random.Random(seed_)
        bark, dk, leaf = mat("palmb", (0.60, 0.42, 0.26), 0.7), mat("palmd", (0.42, 0.28, 0.17), 0.7), mat("palml", (0.36, 0.60, 0.28), 0.5)
        self.root = empty("palm")
        self.tr = merge("trunk", [lathe("t0", [(0.0, 0.0), (0.20, 0.0), (0.16, 0.10), (0.125, 0.5), (0.115, 1.5), (0.13, 1.62), (0.0, 1.66)], bark, seg=28), *[lathe("t1", [(0.128, 0.0), (0.150, 0.055), (0.122, 0.075)], dk, (0, 0, 0.16 + 0.125 * k), 14) for k in range(12)]])
        self.tr.parent = self.root
        self.top = empty("crown", (0, 0, 1.60), self.root)
        spine = bez([(0, 0, 0), (0.34, 0, 0.38), (0.80, 0, 0.36), (1.12, 0, -0.16)], 18)
        q = [tube("f0", spine, 0.020, leaf, taper=[1.4 - 0.055 * i for i in range(19)])]
        vs, fs = [], []
        for i in range(2, 19):
            p = V(spine[i])
            d = (V(spine[min(18, i + 1)]) - V(spine[i - 1])).normalized()
            L = 0.32 * math.sin(PI * (0.16 + 0.80 * i / 18)) + 0.03
            for s_ in (-1, 1):
                a = p + d * 0.028
                b = p - d * 0.028
                c = p + V((0, s_ * L, -0.30 * L)) + d * 0.62 * L
                n = len(vs)
                vs += [tuple(a), tuple(b), tuple(c), tuple((a + b) / 2 + V((0, s_ * 0.03, 0.016)))]
                fs += [(n, n + 1, n + 2), (n, n + 2, n + 3), (n + 1, n + 3, n + 2)]
        q.append(mesh("f1", vs, fs, leaf, smooth_shade=False))
        base = merge("frond", q)
        self.fr = []
        for k in range(13):
            o = base if k == 0 else copy(base)
            o.parent = self.top
            low = k % 2
            self.fr.append((o, 2 * PI * k / 13 + r.uniform(-0.12, 0.12), r.uniform(-0.05, 0.10) + (0.34 if low else -0.18), r.uniform(0, 6), 0.82 if low else 0.95))
        self.eyes = []
        if M:                                                   # a face on the trunk
            self.eyes = [blob("pe", (q_ * 0.055, -0.118, 1.24), (0.026, 0.018, 0.036), M["eye"], 14) for q_ in (-1, 1)]
            self.mo = tube("pm", [(0, 0, 0)] * 7, 0.010, M["eye"])
            for o in (*self.eyes, self.mo):
                o.parent = self.root

    def set(self, loc, k=1.0, s=1.0, t=0.0, rz=0.0, sad=0.0, sway=1.0):
        put(self.root, loc, (0, 0.02 * sway * math.sin(t * 1.3), rz), s)
        h = max(0.02, k)
        self.tr.scale = (0.45 + 0.55 * k, 0.45 + 0.55 * k, h)
        self.top.location = (0, 0, 1.60 * h)
        f = 0.25 + 0.75 * k
        self.top.scale = (f, f, f)
        for o, a, dn, ph, q in self.fr:
            o.rotation_euler = (0, dn + 0.05 * math.sin(t * 1.9 + ph) - 0.5 * (1 - k), a)
            o.scale = (q, q, q)
        for o in self.eyes:
            show(o, k > 0.9)
        if self.eyes:
            show(self.mo, k > 0.9)
            c = -1 if sad > 0.5 else 1
            retube(self.mo, [(0.045 * math.cos(a), -0.122, 1.155 - (0.02 if c > 0 else -0.012) + c * 0.026 * math.sin(a)) for a in [PI + PI * i / 6 for i in range(7)]])
        return self


def cluster(name, n, m, stem):
    r = random.Random(4)
    q = [tube("c0", bez([(0, 0, 0), (0.06, -0.04, -0.10), (0.05, -0.06, -0.28)], 8), 0.018, stem)]
    for k in range(n):
        a, z = k * 2.4, -0.16 - 0.34 * (k / n)
        rr = 0.055 + 0.055 * math.sin(PI * (k + 0.5) / n)
        q.append(blob("c1", (0.05 + rr * math.cos(a), -0.05 + rr * math.sin(a), z + r.uniform(-0.01, 0.01)), (0.034, 0.034, 0.052), m, 10))
    return merge(name, q)


def build(st):
    M = st.M
    O = {}
    r = random.Random(7)
    sand, earth, dk = mat("sand", (0.90, 0.74, 0.50), 0.8), mat("earth", (0.62, 0.42, 0.27), 0.8), mat("earthd", (0.44, 0.29, 0.19), 0.8)
    sd, sdd = mat("seed", (0.58, 0.36, 0.20), 0.5), mat("seedd", (0.34, 0.20, 0.11), 0.6)
    stone, roof = mat("stone", (0.88, 0.84, 0.76), 0.6), mat("roof", (0.80, 0.36, 0.26), 0.5)
    # ---- the seed under the ground, history above it
    st.set("tempo", 5.8, 4.6, (0.78, 0.60, 0.42), (0.92, 0.72, 0.50))
    box("e0", (0, 0.4, 0.92), (3.7, 1.5, 1.80), earth, 0.05)
    box("e1", (0, 0.4, 1.86), (3.7, 1.52, 0.12), sand, 0.04)
    for k in range(30):
        x, z = r.uniform(-1.75, 1.75), r.uniform(0.15, 1.7)
        if abs(x) > 0.55 or abs(z - 0.95) > 0.4:
            blob("pb", (x, -0.355, z), (r.uniform(0.04, 0.10), 0.03, r.uniform(0.03, 0.07)), dk if k % 2 else sand, 14)
    blob("cav", (0, -0.34, 0.95), (0.56, 0.05, 0.34), dk, 32)
    O["sd"] = seed("sd", sd, sdd)
    O["zz"] = [text("Z", (0, 0, 0), 0.26, M["white"]) for _ in range(3)]
    E = O["era"] = []
    E.append(join("era0", [box("a", (0, 0, 0.05), (1.7, 0.7, 0.10), stone, 0.02), *[cyl("a", (x, 0, 0.52), 0.085, 0.86, stone, 20) for x in (-0.66, -0.22, 0.22, 0.66)], box("a", (0, 0, 1.00), (1.7, 0.66, 0.12), stone, 0.02), prism("a", [(-0.88, 0), (0.88, 0), (0, 0.42)], 0.60, stone, (0, 0, 1.06))]))
    E.append(join("era1", [box("b", (0, 0, 0.42), (1.25, 0.6, 0.84), mat("cast", (0.62, 0.62, 0.66)), 0.02), *[box("b", (-0.52 + 0.26 * k, -0.2, 0.90), (0.13, 0.13, 0.14), mat("cast", (0.62, 0.62, 0.66)), 0.01) for k in range(5)], *[cyl("b", (x, -0.05, 0.62), 0.24, 1.24, mat("cast2", (0.70, 0.70, 0.73)), 28) for x in (-0.74, 0.74)], *[lathe("b", [(0.32, 0), (0.0, 0.46)], roof, (x, -0.05, 1.24), 28) for x in (-0.74, 0.74)], prism("b", [(-0.15, 0), (0.15, 0), (0.15, 0.30), (0, 0.42), (-0.15, 0.30)], 0.05, dk, (0, -0.31, 0.0))]))
    E.append(join("era2", [box("c", (0.15, 0, 0.40), (1.4, 0.7, 0.80), mat("brick", (0.72, 0.38, 0.28)), 0.02), *[prism("c", [(0, 0), (0.44, 0), (0.44, 0.30)], 0.66, mat("roofg", (0.40, 0.42, 0.46)), (-0.52 + 0.46 * k, 0, 0.80)) for k in range(3)], *[cyl("c", (-0.82 + 0.28 * k, 0.05, 0.85), 0.095, 1.7, mat("brick2", (0.62, 0.31, 0.24)), 20) for k in range(2)], *[box("c", (-0.24 + 0.36 * k, -0.35, 0.42), (0.20, 0.03, 0.26), mat("glow", (1.0, 0.84, 0.42), 0.4), 0.01) for k in range(3)]]))
    E.append(join("era3", [*[box("d", (x, y, h / 2), (0.40, 0.40, h), mat("gl%d" % i, c, 0.25), 0.02) for i, (x, y, h, c) in enumerate(((-0.62, 0, 1.15, (0.40, 0.62, 0.80)), (-0.12, 0.1, 1.72, (0.30, 0.48, 0.70)), (0.42, 0, 1.35, (0.52, 0.72, 0.80)), (0.84, 0.15, 0.9, (0.36, 0.56, 0.70))))], *[box("d", (x - 0.10 + 0.20 * i, -0.205, 0.22 + 0.24 * j), (0.10, 0.02, 0.12), mat("glow", (1.0, 0.84, 0.42), 0.4), 0.0) for x, n in ((-0.62, 4), (0.42, 5)) for i in range(2) for j in range(n)]]))
    O["smoke"] = [ball("sm", (0, 0, 0), 0.12, M["white"], 14) for _ in range(5)]
    # ---- found in the desert
    st.set("deserto", 5.8, 4.6, (0.92, 0.76, 0.52), (0.60, 0.78, 0.88))
    rock = mat("mesa", (0.82, 0.58, 0.40), 0.8)
    lathe("m0", [(1.42, 0.0), (1.20, 0.5), (1.12, 0.85), (0.95, 1.30), (0.92, 1.72), (0.0, 1.74)], rock, (0.55, 1.05, 0.0), 11)
    for k in range(9):
        a = PI + PI * k / 8
        box("m1", (0.55 + 0.80 * math.cos(a), 1.05 + 0.80 * math.sin(a), 1.84), (0.24, 0.12, 0.22), stone, 0.01).rotation_euler = (0, 0, a + PI / 2)
    box("m2", (0.45, 1.05, 1.98), (0.50, 0.40, 0.50), stone, 0.02)
    box("m2", (0.95, 1.15, 1.88), (0.34, 0.30, 0.30), stone, 0.02)
    O["you"] = Boneco(M, you=True, s=1.45)
    O["hat"] = lathe("hat", [(0.0, 0.30), (0.17, 0.28), (0.21, 0.10), (0.38, 0.05), (0.38, 0.02), (0.0, 0.04)], mat("straw", (0.86, 0.68, 0.38), 0.7), seg=40)
    O["jar"] = join("jar", [lathe("j", [(0.0, 0.0), (0.16, 0.0), (0.30, 0.22), (0.30, 0.42), (0.16, 0.58), (0.20, 0.66), (0.15, 0.66), (0.11, 0.58), (0.0, 0.50)], mat("clayj", (0.80, 0.46, 0.30), 0.6), seg=40), ring("j", (0, 0, 0.34), 0.305, 0.014, dk)])
    O["sd2"] = seed("sd2", sd, sdd)
    O["pile"] = blob("pl", (0.35, -0.55, 0.0), (0.72, 0.42, 0.17), sand, 28)
    # ---- in a pot, with water
    st.set("vaso", 5.8, 4.6, (0.80, 0.70, 0.56), (0.42, 0.60, 0.62))
    lathe("p0", [(0.0, 0.0), (0.62, 0.0), (0.92, 1.05), (1.02, 1.05), (1.02, 1.28), (0.88, 1.28), (0.86, 1.10), (0.0, 1.10)], mat("pot", (0.86, 0.46, 0.30), 0.5), (0, 0, 0.03), 56)
    cyl("p1", (0, 0, 1.17), 0.87, 0.10, earth, 48)
    O["can"] = join("can", [cyl("w", (0, 0, 0.0), 0.26, 0.46, M["accent"], 32), tube("w", bez([(-0.20, 0, -0.10), (-0.50, 0, 0.02), (-0.66, 0, 0.26)], 10), 0.045, M["accent"]), blob("w", (-0.68, 0, 0.29), (0.10, 0.10, 0.05), M["accent"], 18), tube("w", bez([(0.18, 0, 0.18), (0.52, 0, 0.28), (0.52, 0, -0.18), (0.22, 0, -0.16)], 14), 0.035, M["accent"])])
    wat = mat("water", (0.44, 0.74, 0.96), 0.1)
    O["wd"] = [ball("wd", (0, 0, 0), 0.036, wat, 10) for _ in range(16)]
    O["spr"] = tube("spr", [(0, 0, 0)] * 13, 0.075, mat("sprout", (0.52, 0.76, 0.34), 0.45), taper=[1.0, 1.0, 1, 0.98, 0.95, 0.9, 0.84, 0.76, 0.66, 0.54, 0.40, 0.24, 0.06], res=8)
    O["crumb"] = [blob("cr", (0, 0, 0), (0.07, 0.06, 0.05), dk, 10) for _ in range(9)]
    O["p1"] = Palm(2)
    # ---- the two of them
    st.set("par", 5.8, 4.6, (0.92, 0.76, 0.52), (0.60, 0.78, 0.88))
    O["he"] = Palm(3, True, M)
    O["she"] = Palm(8, True, M)
    O["bow"] = join("bow", [blob("bw", (q * 0.10, 0, 0), (0.10, 0.045, 0.075), mat("bow", (0.94, 0.36, 0.50), 0.4), 18) for q in (-1, 1)] + [ball("bw", (0, -0.02, 0), 0.045, mat("bow", (0.94, 0.36, 0.50), 0.4), 14)])
    pol = mat("pollen", (1.0, 0.86, 0.32), 0.4, emit=(1.0, 0.75, 0.2), strength=0.4)
    O["pol"] = [ball("po", (0, 0, 0), 0.034, pol, 10) for _ in range(26)]
    dat, stm = mat("date", (0.66, 0.34, 0.14), 0.3), mat("stem", (0.92, 0.70, 0.30), 0.5)
    c0 = cluster("clu", 26, dat, stm)
    O["clu"] = [c0] + [copy(c0) for _ in range(4)]
    # ---- a taste
    st.set("prova", 5.8, 4.6, (0.92, 0.76, 0.52), (0.96, 0.72, 0.42))
    O["she2"] = Palm(8, True, M)
    O["bow2"] = copy(O["bow"])
    O["you2"] = Boneco(M, you=True, s=1.7)
    O["dt"] = blob("dt", (0, 0, 0), (0.075, 0.075, 0.115), dat, 20)
    O["bas"] = join("bas", [lathe("b", [(0.0, 0.0), (0.30, 0.0), (0.40, 0.30), (0.36, 0.30), (0.28, 0.05), (0.0, 0.05)], mat("wick", (0.80, 0.58, 0.32), 0.7), seg=36), *[ring("b", (0, 0, z), rr, 0.022, mat("wickd", (0.62, 0.42, 0.22), 0.7)) for z, rr in ((0.10, 0.335), (0.20, 0.37), (0.30, 0.385))], *[blob("b", (0.26 * math.sqrt((k + 0.5) / 24) * math.cos(k * 2.4), 0.26 * math.sqrt((k + 0.5) / 24) * math.sin(k * 2.4), 0.30 + 0.05 * (k % 3) / 3), (0.055, 0.055, 0.080), dat, 12) for k in range(24)]])
    O["hon"] = [blob("hn", (0, 0, 0), (0.05, 0.05, 0.065), mat("honey", (1.0, 0.70, 0.14), 0.15), 14) for _ in range(5)]
    return O


YR = ((2.6, 4.8), (4.8, 6.7), (6.7, 8.5), (8.5, 99.0))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "tempo":
        put(O["sd"], (0, -0.45, 0.95), (0, 0.05 * S(t * 1.6), 0.10 * S(t * 0.9)), 1.25 * (1 + 0.02 * S(t * 2.2)))
        for i, o in enumerate(O["zz"]):
            u = (t * 0.45 + i / 3) % 1.0
            put(o, (0.44 + 0.34 * u, -0.55, 1.05 + 0.50 * u), (PI / 2, 0.2 * S(t * 2 + i), 0), 1.0 * min(1, 5 * u) * (1 - u) ** 0.5)
        for (a, b), o in zip(YR, O["era"]):
            up = pop(t, a, 0.35) if a > 2.7 else 1.0
            dn = smooth((t - b + 0.30) / 0.30)
            k = up * (1 - dn)
            put(o, (0, 0.35, 1.90 - 0.2 * dn), (0, 0.25 * dn, 0), (1.0, 1.0, max(0.0, k)) if k > 0.01 else 0.0)
        for i, o in enumerate(O["smoke"]):
            u = (t * 0.6 + i / 5) % 1.0
            put(o, (-0.82 + 0.28 * (i % 2) + 0.25 * u, 0.38, 3.62 + 0.55 * u), s=(0.4 + u) * (1 - u) ** 0.5 if YR[2][0] + 0.3 < t < YR[2][1] - 0.3 else 0.0)
        yr = 2000 * min(1.0, max(0.0, (t - T_RUN) / 7.0))
        return {"pts": {"s": (0, -0.6, 0.50)}, "y": yr}
    if w == "deserto":
        a = t - T_DIG
        up = smooth((a - 1.2) / 0.7)
        op = smooth((a - 2.4) / 0.5)
        Y = O["you"].set((-0.62, -0.55, 0.03), 0.55, lean=lerp(0.35, 0.0, up), armL=(lerp(1.0 + 0.4 * S(t * 11), 1.35, up), 0.0), armR=(lerp(1.0 - 0.4 * S(t * 11), 1.35, up), 0.0), look=(0.0, lerp(-0.3, -0.05, up)), mouth="o" if up > 0.5 else "smile", brow=up, t=t, arrow=False)
        O["hat"].matrix_basis = Y.M @ Y.B @ Y.H @ T((0, 0, 0.385)) @ cena.Matrix.Diagonal((0.95, 0.95, 0.9, 1))
        j = V((0.10, -0.98, lerp(-0.45, 0.82, up)))
        put(O["jar"], j, (0, 0, 0.3), 0.90 if a > 1.15 else 0.0)
        put(O["sd2"], j + V((0.0, -0.05, 0.62 + 0.62 * op)), (0, 0.15 * S(t * 2), t * 1.2 * op), 0.95 * smooth(op / 0.3))
        return {"pts": {"m": (0.55, 0.2, 2.62), "s": tuple(j + V((0.0, -0.3, 1.66)))}, "a": a}
    if w == "vaso":
        a = t - T_POT
        b = t - T_UP
        pr = smooth((a - 0.2) / 0.4) * (1 - smooth((a - 2.0) / 0.4))
        put(O["can"], (lerp(2.1, 0.86, pr), -0.10, 2.30), (0, -0.62 * smooth((a - 0.5) / 0.3) * pr, 0), 1.0 if pr > 0.01 else 0.0)
        for i, o in enumerate(O["wd"]):
            u = (t * 2.0 + i / 16) % 1.0
            on = 0.75 < a < 1.95
            put(o, (0.13 - 0.10 * u + 0.05 * S(i * 2.4), -0.10 + 0.05 * C(i * 2.4), 2.05 - 0.85 * u * u), s=1.1 if on else 0.0)
        g = smooth(b / 1.5)
        h = 0.95 * g
        k = 1 - smooth((b - 2.0) / 0.5)
        sw = 0.05 * S(t * 2.2)
        retube(O["spr"], bez([(0, 0, 1.12), (0.0, 0, 1.12 + 0.4 * h), (0.02 + sw, 0, 1.12 + 0.75 * h), (0.10 * g + 2 * sw, 0, 1.12 + h + 0.01)], 12), [1.0, 1.0, 1, 0.98, 0.95, 0.9, 0.84, 0.76, 0.66, 0.54, 0.40, 0.24, 0.06])
        put(O["spr"], None, None, 1.0 if g > 0.01 and k > 0.02 else 0.0)
        for i, o in enumerate(O["crumb"]):
            an = i * 0.7
            e = smooth(b / 0.6)
            put(o, ((0.10 + 0.12 * e) * C(an), (0.10 + 0.12 * e) * S(an), 1.22 + 0.10 * S(PI * min(1, max(0, b / 0.6)))), None, 1.0 if b > 0 else 0.0)
        O["p1"].set((0, 0, 1.16), 0.55 * pop(b, 2.0, 0.6), 1.05 if b > 2.0 else 0.0, t)
        return {"pts": {"n": (0.0, -0.95, 0.72)}, "a": a, "b": b}
    if w == "par":
        a = t - T_MALE
        c = t - T_HAN
        d = t - T_DATE
        k = smooth((c + 0.2) / 0.6)
        hx = lerp(0.0, -0.80, k)
        hop = 0.10 * abs(S(t * 5)) * (d > 0)
        O["he"].set((hx, 0, 0.03 + (0.06 * abs(S(t * 5)) if c > 0.6 else 0)), 1.0, lerp(1.62, 1.30, k), t, 0.0, sad=1.0 if 1.4 < a and c < 0.4 else 0.0)
        s2 = 1.30 * pop(c, 0.3, 0.5)
        O["she"].set((0.80, 0, 0.03 + hop), 1.0, s2, t + 1.7)
        put(O["bow"], (0.80, -0.20 * s2 / 1.3, 0.03 + hop + 1.44 * s2), (0, 0.15 * S(t * 3), 0), s2 * 0.95)
        for i, o in enumerate(O["pol"]):
            u = (c - 1.1) * 0.62 - 0.028 * i
            u = u % 1.0 if 0 < u < 2.6 and c < 6.0 else -1
            p = V((-0.80, -0.15, 2.45)).lerp(V((0.80, -0.15, 2.30)), max(0, u)) + V((0, -0.2 * S(PI * max(0, u)), 0.42 * S(PI * max(0, u)) + 0.07 * S(i * 2.1 + t * 3)))
            put(o, p, s=1.2 if u > 0 and d < 0.6 else 0.0)
        for i, o in enumerate(O["clu"]):
            an = -PI / 2 + (-1.35, -0.95, 2.6, 0.95, 1.35)[i]
            e = pop(d, 0.1 + 0.22 * i, 0.4)
            put(o, (0.80 + 0.30 * C(an), 0.30 * S(an), 0.03 + hop + 1.62 * 1.30), (0, 0.05 * S(t * 4 + i), an + PI / 2), 1.3 * e)
        return {"pts": {"h": (hx, -0.6, lerp(0.92, 0.72, k)), "s": (0.80, -0.6, 0.72)}, "n": 111 * smooth((d - 0.2) / 1.7), "a": a, "c": c, "d": d}
    if w == "prova":
        a = t - T_ASK
        O["she2"].set((0.95, 0.75, 0.03), 1.0, 1.45, t + 1.7)
        put(O["bow2"], (0.95, 0.52, 0.03 + 1.44 * 1.45), (0, 0.15 * S(t * 3), 0), 1.35)
        eat = smooth((a - 0.5) / 0.5)
        Y = O["you2"].set((-0.42, -0.35, 0.03), 0.15, armR=(lerp(0.9, 2.12, eat), lerp(0.05, -0.34, eat)), armL=(0.3, 0.2), mouth=("o" if S(t * 14) > 0 else "flat") if 0.9 < a < 2.2 else "laugh" if a >= 2.2 else "o", eyes=0.12 if a > 2.2 and a < 3.4 else 1.0, look=(0.0, 0.05), hop=0.05 * abs(S(t * 5)) * (a > 2.2), t=t)
        put(O["dt"], Y.hand(1, (0, -0.02, -0.42)).translation, (0.3, 0.2, 0), 1.25 if a < 1.3 else 0.0)
        put(O["bas"], (0.80, -0.85, 0.03), None, 1.15)
        for i, o in enumerate(O["hon"]):
            u = (t * 0.6 + i / 5) % 1.0
            put(o, (-0.42 + (-0.62 if i % 2 else 0.62) * (1 + 0.15 * S(t + i)), -0.5, 1.5 + 0.8 * u), s=1.2 * min(1, 5 * u) * (1 - u) ** 0.4 * (a > 1.6))
        return {"pts": {"b": (0.80, -1.2, 0.95)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "tempo":
        return ("DORMINDO…", None) if t < T_RUN else (f"{int(row['y']):,} ANOS".replace(",", "."), "CERCA DE" if row["y"] >= 2000 else "ESPERANDO", CREAM if row["y"] < 2000 else GOLD, INK)
    if w == "deserto":
        return ("NO DESERTO DA JUDEIA", None, CREAM, INK, 56) if row["a"] < 2.4 else ("AINDA INTEIRA!", None, GOLD, INK)
    if w == "vaso":
        return ("ANO: 2005", None) if row["b"] < 1.2 else ("NASCEU!", "ANO: 2005", TEAL, CREAM)
    if w == "par":
        if row["d"] > 0.1:
            return (f"{row['n']:.0f} TÂMARAS", "ANO: 2020", GOLD, INK)
        return ("MATUSALÉM", "O NOME QUE GANHOU", CREAM, INK) if row["c"] < 0.3 else ("PÓLEN DELE, FLOR DELA", None, CREAM, INK, 52)
    return ("GOSTO DE MEL", None, GOLD, INK)


EP = dict(
    end=END, title=("A SEMENTE QUE", "ESPEROU 2 MIL ANOS"), counter=counter, fstop=3.2,
    shots=[(0, "tempo", (0.0, 0, 1.72), 5.3, -4, 5), (T_RUN, "tempo", (0.0, 0, 1.75), 4.9, -2, 5), (T_DIG, "tempo", (0.0, 0, 1.95), 5.5, 4, 5), (T_DIG, "deserto", (0.0, 0, 1.45), 5.0, -5, 7, "cut"), (T_POT, "deserto", (0.0, 0, 1.40), 4.5, 4, 7), (T_POT, "vaso", (0.05, 0, 1.65), 5.0, -4, 12, "cut"), (T_UP, "vaso", (0.0, 0, 1.60), 4.5, 0, 14), (T_MALE, "vaso", (0.0, 0, 1.75), 5.2, 4, 10),
           (T_MALE, "par", (0, 0, 1.75), 5.4, -4, 5, "cut"), (T_DATE, "par", (0, 0, 1.75), 5.6, 0, 5), (T_ASK, "par", (0.1, 0, 1.70), 5.2, 4, 5), (T_ASK, "prova", (0.05, 0, 1.55), 5.0, -4, 7, "cut"), (T_CARD - 0.1, "prova", (0.05, 0, 1.55), 4.8, 3, 7), (T_CARD + 1.2, "prova", (0.05, 0, 1.00), 7.8, 3, 7)],
    caps=[(0.0, "ELA CAIU NO CHÃO HÁ 2 MIL ANOS"), (T_RUN, "O MUNDO MUDOU LÁ EM CIMA…"), (T_RUN + 3.8, "…E ELA DORMINDO"), (T_DIG, "UM DIA, CAVARAM UMA FORTALEZA"), (T_DIG + 2.4, "SERÁ QUE AINDA NASCE?", GOLD, INK), (T_POT, "EM 2005, PLANTARAM"), (T_UP + 0.4, "SIM!", TEAL, CREAM), (T_UP + 2.0, "UMA TAMAREIRA ANTIGA", GOLD, INK), (T_MALE, "SÓ TINHA UM PROBLEMA…"), (T_MALE + 1.4, "ERA MACHO: NÃO DÁ FRUTA", RED, CREAM), (T_HAN + 0.3, "HANNAH: OUTRA SEMENTE ANTIGA", (226, 96, 128), CREAM), (T_DATE, "E ELES TIVERAM… TÂMARAS!", GOLD, INK), (T_ASK, "QUEM PROVOU SENTIU MEL"), (T_ASK + 1.8, "VOCÊ PROVARIA?", GOLD, INK)],
    tags=[(0.4, T_RUN + 1.0, "s", "SEMENTE DE TÂMARA", CREAM, INK, 0, 36), (T_DIG + 0.4, T_POT, "m", "MASSADA", CREAM, INK, 0, 38), (T_MALE + 0.4, T_ASK, "h", "MATUSALÉM", CREAM, INK, 0, 36), (T_HAN + 0.8, T_ASK, "s", "HANNAH", (226, 96, 128), CREAM, 0, 36)],
    card=(T_CARD, [(GOLD, "CERCA DE 2.000 ANOS", "a idade da semente achada em Massada"), (TEAL, "NASCEU EM 2005", "e ganhou o nome de Matusalém"), (RED, "111 TÂMARAS EM 2020", "com Hannah, de outra semente antiga")], "PRÓXIMO: POR QUE A JANELA DO AVIÃO É REDONDA?"),
    cues=[(0.1, "puff.wav", 0.25), (T_RUN, "power-up.wav", 0.35), *[(a, "clonk.wav", 0.4) for a, _ in YR[1:]], *[(b - 0.3, "slide-down.wav", 0.25) for _, b in YR[:3]], (9.6, "ding.wav", 0.45), *[(T_DIG + 0.1 + 0.28 * i, "dig.wav", 0.4) for i in range(4)], (T_DIG + 1.3, "zip-up.wav", 0.4), (T_DIG + 2.5, "sparkle.wav", 0.45), *[(T_POT + 0.8 + 0.2 * i, "drip.wav", 0.35) for i in range(6)], (T_UP, "squeak.wav", 0.4), (T_UP + 0.4, "ding.wav", 0.45), (T_UP + 2.0, "boing.wav", 0.4), (T_MALE + 1.4, "slide-down.wav", 0.4), (T_HAN + 0.3, "boing.wav", 0.4), (T_HAN + 1.2, "sparkle.wav", 0.35), *[(T_DATE + 0.1 + 0.22 * i, "clink.wav", 0.4) for i in range(5)], (T_DATE + 1.9, "ding.wav", 0.4), (T_ASK + 0.9, "clonk.wav", 0.25), (T_ASK + 2.2, "sparkle.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

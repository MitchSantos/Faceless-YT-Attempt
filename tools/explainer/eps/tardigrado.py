"""CuboLab EP98: "O bicho que sobrevive no espaço" (tardigrades dry up into a barrel). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
import nascer  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_SIZE, T_DRY, T_DAYS, T_HOME, T_ICE, T_END, T_CARD = 5.0, 9.4, 13.8, 20.2, 25.0, 31.2, 36.8


class Tardi:
    """A tardigrade, chubby, eight legs, nose to the left; it stands on z 0 and is about 1.5 long."""

    def __init__(self, M):
        sk, dk, cl = mat("tskin", (0.82, 0.62, 0.52), 0.45), mat("tfold", (0.64, 0.44, 0.38), 0.55), mat("tclaw", (0.40, 0.28, 0.26), 0.4)
        self.root = empty("tardi")
        self.body = empty("tb", (0, 0, 0), self.root)
        q = [blob("s0", (-0.44, 0, 0.52), (0.27, 0.26, 0.26), sk, 32), blob("s1", (-0.16, 0, 0.55), (0.28, 0.32, 0.32), sk, 32), blob("s2", (0.14, 0, 0.56), (0.28, 0.34, 0.34), sk, 32), blob("s3", (0.42, 0, 0.52), (0.27, 0.30, 0.30), sk, 32)]
        q += [tube("sf", [(x, r * 0.98 * math.cos(a), 0.545 + r * math.sin(a)) for a in [-0.5 + (PI + 1.0) * i / 18 for i in range(19)]], 0.012, dk) for x, r in ((-0.31, 0.262), (0.0, 0.325), (0.29, 0.318))]
        self.head = join("th", [blob("h0", (0, 0, 0), (0.24, 0.235, 0.225), sk, 32), blob("h1", (-0.19, 0, -0.045), (0.125, 0.125, 0.115), sk, 26), ring("h2", (-0.305, 0, -0.050), 0.060, 0.022, dk, (0, PI / 2, 0), 28), cyl("h3", (-0.300, 0, -0.050), 0.052, 0.02, cl, 24, (0, PI / 2, 0)), *[blob("h4", (-0.155, s_ * 0.150, 0.075), (0.026, 0.026, 0.036), M["eye"], 14) for s_ in (-1, 1)], *[ball("h5", (-0.172, s_ * 0.166, 0.090), 0.009, M["white"], 8) for s_ in (-1, 1)]], (-0.64, 0, 0.56))
        for o in (*q, self.head):
            o.parent = self.body
        self.leg = []
        for i in range(4):
            for s_ in (-1, 1):
                g = empty("tl", (-0.40 + 0.28 * i, s_ * 0.17, 0.40), self.body)
                for o in [tube("l0", [(0, 0, 0), (0, s_ * 0.10, -0.16), (0, s_ * 0.12, -0.31)], 0.108, sk, taper=[1.1, 1.0, 0.86], res=8), ball("l1", (0, s_ * 0.12, -0.31), 0.092, sk, 18)] + [tube("l2", bez([(k * 0.045, s_ * 0.12, -0.36), (k * 0.060 - 0.02, s_ * 0.15, -0.42), (k * 0.060 - 0.07, s_ * 0.16, -0.43)], 5), 0.012, cl) for k in (-1, 0, 1)]:
                    o.parent = g
                self.leg.append((g, i, s_))

    def set(self, loc, rot=(0, 0, 0), s=1.0, walk=0.0, t=0.0, look=(0.0, 0.0), wave=0.0, float_=0.0):
        put(self.root, loc, rot, s)
        b = 1 + 0.018 * math.sin(t * 3.1)
        self.body.scale = (1, b, b)
        self.head.rotation_euler = (0, look[1], look[0])
        for g, i, s_ in self.leg:
            p = 2 * PI * walk + i * 1.55 + (PI if s_ > 0 else 0)
            if float_:
                g.rotation_euler = (s_ * 0.45 + 0.18 * math.sin(t * 2.3 + i * 1.3 + s_), 0.25 * math.sin(t * 2.0 + i * 0.9), 0)
            else:
                g.rotation_euler = (s_ * 0.05 * max(0.0, math.cos(p)), -0.42 * math.sin(p) * (walk != 0), 0)
            if wave and i == 0 and s_ < 0:
                g.rotation_euler = (-1.9 * wave + 0.35 * math.sin(t * 9) * wave, 0, 0.2)
        return self


def tun(name, M):
    """The same animal dried up: a wrinkled little barrel."""
    m, dk = mat("tund", (0.70, 0.50, 0.40), 0.7), mat("tfold", (0.64, 0.44, 0.38), 0.55)
    pr = [(0.0, -0.36)]
    for i in range(29):
        u = i / 28
        z = -0.34 + 0.68 * u
        r = 0.10 + 0.22 * math.sin(PI * (0.10 + 0.80 * u)) ** 0.7
        pr.append((r * (1 + 0.10 * math.cos(2 * PI * 4.5 * u)), z))
    pr.append((0.0, 0.36))
    o = lathe("tu", pr, m, seg=36)
    o.rotation_euler = (0, PI / 2, 0)
    return join(name, [o, *[blob("tn", (-0.27 + 0.18 * i, s_ * 0.22, -0.18), (0.055, 0.06, 0.05), dk, 14) for i in range(4) for s_ in (-1, 1)]])


def moss(n, r, w, d, m, base):
    q = [blob("m0", (0, 0, 0.0), (w, d, 0.10), base, 24)]
    for _ in range(n):
        a, k = r.uniform(0, 2 * PI), math.sqrt(r.random())
        x, y, h = w * 0.95 * k * math.cos(a), d * 0.95 * k * math.sin(a), r.uniform(0.14, 0.30)
        q.append(tube("m1", [(x, y, 0.0), (x + r.uniform(-0.04, 0.04), y, h * 0.6), (x + r.uniform(-0.08, 0.08), y + r.uniform(-0.04, 0.04), h)], 0.020, m, taper=[1, 0.9, 0.3], res=2))
    return merge("moss", q)


def build(st):
    M = st.M
    O = {}
    r = random.Random(11)
    starm = mat("starm", (1, 1, 1), 0.5, emit=(1.0, 0.96, 0.88), strength=2.2, clay=0)
    wat = glass("wat", (0.44, 0.74, 0.96), 0.45)

    def stars(n=70):
        s0 = ball("s", (0, 0, 0), 0.016, starm, 8)
        for k in range(n):
            o = s0 if k == 0 else copy(s0)
            o.location, q = (r.uniform(-2.8, 2.8), 1.9, r.uniform(0.6, 4.6)), r.uniform(0.5, 1.5)
            o.scale = (q, q, q)
    # ---- out there, no suit
    st.set("espaco", 6.4, 4.6, (0.10, 0.11, 0.18), (0.05, 0.07, 0.16), dark=True)
    stars()
    O["glb"] = nascer.globe("glb", M, 1.5)
    O["sta"] = nascer.station(M)
    O["t1"] = Tardi(M)
    # ---- how small
    st.set("regua", 5.8, 4.6, (0.72, 0.58, 0.44), (0.46, 0.62, 0.64))
    box("ru", (0, -0.35, 0.10), (5.4, 1.3, 0.14), mat("ruler", (0.96, 0.80, 0.36), 0.4), 0.02)
    for k in range(-5, 6):
        x = 1.2 * k - 0.6
        lg = k % 2 == 0
        box("rm", (x, -0.72 if not lg else -0.62, 0.175), (0.030, 0.34 if not lg else 0.54, 0.012), M["eye"], 0.0)
    for x, n in ((-1.8 + 0.0, ""), (-0.6, "0"), (1.8, "1")):
        if n:
            text(n, (x + 0.17, -0.72, 0.30), 0.28, M["eye"])
    O["t2"] = Tardi(M)
    # ---- it dries up
    st.set("seca", 5.8, 4.6, (0.86, 0.72, 0.52), (0.92, 0.70, 0.46))
    O["pud"] = blob("pud", (0, -0.1, 0.03), (1.25, 0.75, 0.05), wat, 48)
    O["t3"] = Tardi(M)
    O["u3"] = tun("u3", M)
    O["cr"] = [tube("ck", [(1.1 * math.cos(a), -0.1 + 0.62 * math.sin(a), 0.035), (0.72 * math.cos(a + 0.2), -0.1 + 0.42 * math.sin(a + 0.2), 0.035), (0.42 * math.cos(a), -0.1 + 0.26 * math.sin(a), 0.035)], 0.014, mat("crk", (0.52, 0.38, 0.26), 0.8)) for a in [k * 0.785 + 0.2 for k in range(8)]]
    O["vap"] = [tube("vp", [(0, 0, 0)] * 13, 0.024, M["white"], taper=[0.25 + 0.85 * math.sin(PI * k / 12) for k in range(13)]) for _ in range(5)]
    # ---- ten days outside
    st.set("fora", 6.4, 4.6, (0.10, 0.11, 0.18), (0.05, 0.07, 0.16), dark=True)
    stars()
    O["sun"] = ball("sun", (0, 0, 0), 0.42, mat("sunm", (1.0, 0.84, 0.36), 0.4, emit=(1.0, 0.72, 0.22), strength=2.6, clay=0), 40)
    O["u4"] = [tun("u4%d" % i, M) for i in range(2)]
    O["box"] = join("bx", [box("b0", (0, 0.0, -0.40), (1.02, 0.9, 0.07), mat("stw", (0.90, 0.90, 0.88)), 0.02), box("b1", (0, 0.42, 0.0), (1.02, 0.07, 0.86), mat("stw", (0.90, 0.90, 0.88)), 0.02), box("b2", (0, 0.0, 0.43), (1.12, 1.0, 0.09), mat("stg", (0.86, 0.62, 0.24), 0.3), 0.02)])
    O["bx2"] = join("bx2", [box("b0", (0, 0.0, -0.40), (1.02, 0.9, 0.07), mat("stw", (0.90, 0.90, 0.88)), 0.02), box("b1", (0, 0.42, 0.0), (1.02, 0.07, 0.86), mat("stw", (0.90, 0.90, 0.88)), 0.02)])
    O["ray"] = [prism("ry", [(-0.035, 0.0), (0.035, 0.0), (0.035, 0.20), (0.085, 0.20), (0.0, 0.33), (-0.085, 0.20), (-0.035, 0.20)], 0.04, mat("rym", (0.80, 0.42, 0.98), 0.3, emit=(0.6, 0.2, 1.0), strength=1.0), bevel=0.005) for _ in range(9)]
    # ---- one drop of water
    st.set("volta", 5.8, 4.6, (0.86, 0.72, 0.52), (0.40, 0.60, 0.70))
    O["u5"] = tun("u5", M)
    O["t5"] = Tardi(M)
    O["drop"] = lathe("drop", [(0.001, 0.62), (0.05, 0.46), (0.20, 0.20), (0.28, 0.0), (0.24, -0.16), (0.13, -0.26), (0.001, -0.29)], wat, seg=40, sub=1)
    O["pud5"] = blob("p5", (0, -0.1, 0.03), (1.25, 0.75, 0.05), wat, 48)
    O["spl"] = [ball("sp", (0, 0, 0), 0.050, wat, 12) for _ in range(12)]
    # ---- thirty years in the ice
    st.set("gelo", 5.8, 4.6, (0.78, 0.86, 0.92), (0.40, 0.56, 0.72))
    O["ice"] = box("ice", (0, 0, 0), (2.1, 1.3, 1.45), glass("iceg", (0.70, 0.88, 1.0), 0.34), 0.10)
    O["t6"] = Tardi(M)
    O["egg"] = [join("egg", [ball("e0", (0, 0, 0), 0.13, mat("egg", (0.98, 0.90, 0.66), 0.5), 24), *[ball("e1", (0.125 * math.cos(a) * math.cos(b), 0.125 * math.sin(a) * math.cos(b), 0.125 * math.sin(b)), 0.026, mat("egg2", (0.92, 0.78, 0.50), 0.5), 10) for b in (-0.5, 0.35, 0.95) for a in [k * PI / 3 + b for k in range(6)]]]) for _ in range(4)]
    O["snow"] = [(ball("sn", (0, 0, 0), 0.030, M["white"], 8), r.uniform(-1.9, 1.9), r.uniform(-0.9, 1.3), r.random()) for _ in range(26)]
    # ---- in the moss next to you
    st.set("fim", 5.8, 4.6, (0.66, 0.62, 0.54), (0.60, 0.72, 0.60))
    blob("rk", (0.66, 0.0, 0.32), (0.92, 0.62, 0.42), mat("rock", (0.56, 0.55, 0.54), 0.8), 24)
    ms = moss(110, r, 0.72, 0.46, mat("moss", (0.40, 0.62, 0.22), 0.6), mat("mossd", (0.24, 0.42, 0.16), 0.7))
    ms.location = (0.66, -0.05, 0.64)
    O["you"] = Boneco(M, you=True, s=1.5)
    O["lup"] = join("lup", [ring("l0", (0, 0, 0), 0.46, 0.045, M["dark"], (PI / 2, 0, 0)), tube("l1", [(-0.30, 0, -0.34), (-0.66, 0, -0.79)], 0.042, mat("handle", (0.70, 0.34, 0.22), 0.4)), cyl("l2", (0, 0.06, 0), 0.44, 0.02, mat("lens", (0.74, 0.88, 0.90), 0.3), 48, (PI / 2, 0, 0))])
    O["t7"] = Tardi(M)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "espaco":
        put(O["glb"], (1.15, 1.0, 0.35), (0.35, 0, t * 0.12))
        put(O["sta"], (-1.25 + 0.06 * t, 0.9, 3.05), (0.35, 0.1, 0.45), 1.05)
        O["t1"].set((0.10 + 0.05 * S(t * 0.9), -0.4, 1.38 + 0.08 * S(t * 1.5)), (0.10 * S(t * 0.8), 0.16 + 0.08 * S(t * 1.1), 0.62 + 0.10 * S(t * 0.7)), 1.55, t=t, wave=smooth((t - 0.15) / 0.3), float_=1.0, look=(0.22, 0.0))
        return {"pts": {}}
    if w == "regua":
        a = t - T_SIZE
        x = lerp(1.3, 0.05, smooth(a / 1.8))
        O["t2"].set((x - 0.02, -0.25, 0.17), (0, 0, 0.22), 0.78 * 1.0, walk=a * 1.6 if a < 1.8 else 0.0, t=t, look=(0.3 * S(t * 1.8), -0.1 * S(t * 2)))
        return {"pts": {"m": (0.0, -0.9, 1.42)}, "a": a}
    if w == "seca":
        a = t - T_DRY
        d = smooth((a - 0.3) / 1.8)
        put(O["pud"], None, None, (max(0.02, 1 - d),) * 2 + (1.0,) if d < 0.98 else 0.0)
        for o in O["cr"]:
            show(o, d > 0.75)
        c = smooth((a - 1.5) / 0.7)
        O["t3"].set((0.05, -0.1, 0.03), (0, 0, 0.25), 1.30 * (1 - 0.45 * c) if c < 0.9 else 0.0, t=t, look=(0.35 * S(t * 4), 0.3 * d))
        put(O["u3"], (0.05, -0.1, 0.50 + 0.25 * abs(S(PI * min(1, max(0, (a - 2.1) / 0.45))))), (0, 0.04 * S(t * 3), 0.35), 1.45 * pop(a, 2.08, 0.4))
        for i, o in enumerate(O["vap"]):
            x = -0.9 + 0.45 * i
            z = 0.25 + 0.5 * ((t * 0.6 + i * 0.37) % 1.0)
            retube(o, bez([V((x + 0.10 * S(t * 2.4 + i + 4 * u), -0.6, z + 0.7 * u)) for u in (0, 0.25, 0.5, 0.75, 1)], 12), [0.25 + 0.85 * S(PI * k / 12) for k in range(13)])
            show(o, 0.4 < a < 2.4)
        return {"pts": {"u": (0.05, -0.8, 1.30)}, "a": a}
    if w == "fora":
        a = t - T_DAYS
        put(O["sun"], (1.05 + 0.0 * a, 0.9, 3.35), s=1.0 + 0.02 * S(t * 5))
        ok = smooth((a - 3.0) / 0.6)
        zc = 1.72 + 0.05 * S(t * 1.1)
        put(O["box"], (-0.74, 0.0, zc), (0, 0, 0.12))
        put(O["bx2"], (0.76, 0.0, zc), (0, 0, -0.08))
        for i, o in enumerate(O["u4"]):
            put(o, ((-0.74, 0.76)[i], -0.08, zc - 0.03 + 0.03 * S(t * 1.7 + 2 * i)), (0.1 * S(t + i), 0.25 * S(t * 0.8 + i), 0.3), 1.0)
        for i, o in enumerate(O["ray"]):
            lf = i % 2
            u = (t * 0.55 + i / 9) % 1.0
            x = (-0.74, 0.76)[lf] + 0.26 * ((i // 2) - 1.8)
            top, bot = zc + 1.35, (zc + 0.86) if not lf else (zc + 0.34)
            put(o, (x, -0.25, lerp(top, bot, u)), (0, PI, 0), 0.95 * min(1, 5 * u, 4 * (1 - u)) * (a > 2.6))
        return {"pts": {"a": (-0.74, -0.7, 0.98), "b": (0.76, -0.7, 0.98)}, "d": 10 * min(1.0, a / 2.6), "ok": ok}
    if w == "volta":
        a = t - T_HOME
        hit = 1.0
        f = min(1.0, max(0.0, (a - 0.3) / (hit - 0.3)))
        put(O["drop"], (0.0, -0.1, lerp(4.0, 0.95, f * f)), None, 1.0 if a < hit else 0.0)
        for i, o in enumerate(O["spl"]):
            u = (a - hit) / 0.7
            an = i * PI / 6
            put(o, (1.1 * u * C(an), -0.1 + 0.6 * u * S(an), 0.5 + 1.5 * u - 2.0 * u * u), s=1 - u if 0 < u < 1 else 0.0)
        p = smooth((a - hit) / 0.6)
        put(O["pud5"], None, None, (0.98 * p, 0.98 * p, 1.0) if p > 0.01 else 0.0)
        g = smooth((a - 1.7) / 0.8)
        put(O["u5"], (0.05, -0.1, 0.50), (0, 0.10 * S(t * 13) * (0 < a - hit < 1.0), 0.35), 1.45 * (1 + 0.25 * smooth((a - 1.2) / 0.6)) if g < 0.4 else 0.0)
        x = 0.05 - 0.10 * max(0.0, a - 2.9)
        O["t5"].set((x, -0.1, 0.03), (0, 0, 0.25), 1.30 * lerp(0.72, 1.0, g) if g >= 0.4 else 0.0, walk=max(0.0, a - 2.9) * 1.5, t=t, look=(0.2 * S(t * 2), -0.12))
        return {"pts": {}, "a": a}
    if w == "gelo":
        a = t - T_ICE
        m = smooth((a - 2.8) / 1.2)
        put(O["ice"], (0, 0, 0.03 + 0.725 * (1 - m)), (0, 0, 0.12), (1 + 0.1 * m, 1 + 0.1 * m, max(0.02, 1 - m)) if m < 0.98 else 0.0)
        O["t6"].set((0.10 - 0.16 * max(0.0, a - 4.2), 0.0, lerp(0.22, 0.03, m)), (0, 0, 0.30), 1.05, walk=max(0.0, a - 4.2) * 1.2, t=t if m > 0.5 else 0.0, look=(0.25 * S(t * 2.2) * m, 0.0))
        for i, o in enumerate(O["egg"]):
            put(o, (0.62 + 0.27 * (i % 2) + 0.1 * (i // 2), -0.62 + 0.26 * (i // 2), 0.15), (0, 0, i), 1.0 * pop(a, 4.4 + 0.18 * i, 0.3))
        for o, x, y, ph in O["snow"]:
            u = (t * 0.28 + ph) % 1.0
            put(o, (x + 0.1 * S(t + ph * 9), y, 4.2 - 4.1 * u), s=1.0 if a < 3.2 else 0.0)
        return {"pts": {"e": (0.80, -0.9, 0.62)}, "y": 30 * min(1.0, a / 2.6), "a": a}
    if w == "fim":
        a = t - T_END
        k = smooth((a - 0.4) / 0.6)
        Y = O["you"].set((-0.74, -0.50, 0.03), 0.55, armR=(1.27 + 0.03 * S(t * 2), 0.0), armL=(0.3, 0.2), look=(0.15, -0.02), mouth="o" if a < 2.4 else "laugh", brow=1.0, hop=0.05 * abs(S(t * 5)) * (a > 2.4), t=t)
        c = V(Y.hand(1).translation) + 1.12 * V((0.53, 0, 0.6275))      # the handle lies in the hand
        put(O["lup"], c, None, 1.12)
        O["t7"].set((c.x + 0.10 - 0.05 * S(t), c.y - 0.10, c.z - 0.24), (0, 0, 0.15), 0.44 * k, walk=t * 0.9, t=t, look=(0.2 * S(t * 2), 0))
        return {"pts": {"m": (0.66, -0.9, 0.42)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "espaco":
        return ("SEM ROUPA ESPACIAL", None, CREAM, INK, 60)
    if w == "regua":
        return ("TARDÍGRADO", None) if row["a"] < 1.8 else ("MEIO MILÍMETRO", "CERCA DE", GOLD, INK)
    if w == "seca":
        return ("SECANDO…", None) if row["a"] < 2.2 else ("MODO BARRIL", None, GOLD, INK)
    if w == "fora":
        d = row["d"]
        return (f"{d:.0f} DIA{'S' if d >= 1.5 else ''} NO ESPAÇO", "EM 2007", CREAM if d < 9.9 else GOLD, INK, 60)
    if w == "volta":
        return ("DE VOLTA PRA CASA", None, CREAM, INK, 60) if row["a"] < 1.9 else ("ACORDOU!", None, TEAL, CREAM)
    if w == "gelo":
        return (f"{row['y']:.0f} ANOS NO GELO", None) if row["a"] < 3.0 else ("E BOTOU OVOS!", None, GOLD, INK)
    return ("MORA NO MUSGO", None, TEAL, CREAM) if row["a"] < 2.6 else ("SEU BICHO DE ESTIMAÇÃO?", None, GOLD, INK, 50)


EP = dict(
    end=END, title=("O BICHO QUE", "SOBREVIVE NO ESPAÇO"), counter=counter, fstop=3.2,
    shots=[(0, "espaco", (0.0, 0, 1.95), 5.4, -4, 2), (T_SIZE, "espaco", (0.0, 0, 1.98), 4.9, 4, 2), (T_SIZE, "regua", (0.0, 0, 0.92), 4.4, -5, 26, "cut"), (T_DRY, "regua", (0.0, 0, 0.85), 3.9, 3, 28), (T_DRY, "seca", (0.0, 0, 1.05), 4.2, -4, 14, "cut"), (T_DAYS, "seca", (0.0, 0, 0.95), 3.7, 4, 14), (T_DAYS, "fora", (0, 0, 2.02), 5.4, -4, 3, "cut"), (T_HOME, "fora", (0.03, 0, 2.02), 5.5, 3, 3),
           (T_HOME, "volta", (0, 0, 1.15), 4.6, -4, 14, "cut"), (T_ICE, "volta", (-0.05, 0, 0.98), 3.9, 4, 14), (T_ICE, "gelo", (0, 0, 1.12), 4.4, -4, 13, "cut"), (T_END, "gelo", (0.05, 0, 1.00), 3.9, 4, 15), (T_END, "fim", (0, 0, 1.40), 4.7, -4, 8, "cut"), (T_CARD - 0.1, "fim", (0, 0, 1.40), 4.5, 3, 8), (T_CARD + 1.2, "fim", (0, 0, 0.92), 7.4, 3, 8)],
    caps=[(0.0, "ESSE AQUI SAIU SEM CAPACETE"), (2.4, "E VOLTOU VIVO", GOLD, INK), (T_SIZE, "OITO PATAS E BEM GORDINHO"), (T_SIZE + 1.8, "CABERIAM 2 EM 1 MILÍMETRO", GOLD, INK), (T_DRY, "O TRUQUE: ELE SECA"), (T_DRY + 2.2, "ENCOLHE E DESLIGA QUASE TUDO", GOLD, INK), (T_DAYS, "ASSIM ELE FOI PRO ESPAÇO"), (T_DAYS + 2.8, "COM SOMBRA: A MAIORIA VIVEU", TEAL, CREAM), (T_DAYS + 4.6, "NO SOL DIRETO: QUASE NENHUM", RED, CREAM), (T_HOME, "EM CASA, UMA GOTA DE ÁGUA…"), (T_HOME + 1.9, "E ELE SAI ANDANDO", TEAL, CREAM), (T_ICE, "OUTRO FICOU 30 ANOS CONGELADO"), (T_ICE + 3.0, "DERRETEU… E TEVE FILHOTES", GOLD, INK), (T_END, "ELE VIVE PERTO DE VOCÊ"), (T_END + 2.6, "QUE NOME VOCÊ DARIA?", GOLD, INK)],
    tags=[(T_SIZE + 1.9, T_DRY, "m", "0,5 mm", CREAM, INK, 0, 42), (T_DRY + 2.4, T_DAYS, "u", "BARRIL", CREAM, INK, 0, 38), (T_DAYS + 2.6, T_HOME, "a", "SOMBRA", TEAL, CREAM, 0, 38), (T_DAYS + 4.4, T_HOME, "b", "SOL", RED, CREAM, 0, 38), (T_ICE + 4.8, T_END, "e", "OVOS", GOLD, INK, 0, 38), (T_END + 0.6, T_CARD, "m", "MUSGO", CREAM, INK, 0, 38)],
    card=(T_CARD, [(TEAL, "10 DIAS NO ESPAÇO, SEM ROUPA", "secos e na sombra, a maioria viveu"), (GOLD, "ELE VIRA UM BARRIL SECO", "com água, acorda e anda"), (RED, "30 ANOS CONGELADO", "derreteu e ainda botou ovos")], "PRÓXIMO: O PLÁSTICO-BOLHA ERA PAPEL DE PAREDE"),
    cues=[(0.1, "sparkle.wav", 0.35), (2.4, "ding.wav", 0.4), *[(T_SIZE + 0.2 + 0.3 * i, "clink.wav", 0.15) for i in range(6)], (T_SIZE + 1.9, "ding.wav", 0.4), (T_DRY + 0.4, "slide-down.wav", 0.35), (T_DRY + 2.1, "boing.wav", 0.45), (T_DAYS, "zip-up.wav", 0.35), *[(T_DAYS + 0.26 * i, "clink.wav", 0.2) for i in range(1, 11)], (T_DAYS + 2.8, "ding.wav", 0.4), (T_DAYS + 4.6, "clonk.wav", 0.4), (T_HOME + 0.3, "slide-down.wav", 0.3), (T_HOME + 1.0, "splash.wav", 0.55), (T_HOME + 1.9, "boing.wav", 0.45), *[(T_HOME + 2.9 + 0.33 * i, "clink.wav", 0.15) for i in range(5)], (T_ICE, "clonk_big.wav", 0.4), (T_ICE + 2.8, "splash.wav", 0.3), *[(T_ICE + 4.4 + 0.18 * i, "clink.wav", 0.4) for i in range(4)], (T_END + 0.4, "zip-up.wav", 0.35), (T_END + 2.6, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

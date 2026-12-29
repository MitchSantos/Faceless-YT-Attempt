"""CuboLab EP167: "Pra que a cobra põe a língua pra fora?" (it smells left and right). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import arrow  # noqa: E402

END = 42.0
T_GUESS, T_PEGA, T_CEU, T_DOIS, T_SEGUE, T_ASK, T_CARD = 4.2, 7.8, 13.8, 20.0, 26.2, 32.4, 36.8


class Snake:
    """Head looks to +x, the jaw line lies in the picture plane; the body is a tube that is laid every picture."""

    def __init__(self, M, n=40, col=(0.36, 0.62, 0.26), r=0.085):
        g, b = mat("sng", col, 0.6), mat("snb", (0.90, 0.84, 0.52), 0.7)
        self.r, self.n = r, n
        self.body = tube("snake", [(0.02 * k, 0, 0) for k in range(n + 1)], r, g, taper=[1.0] * (n + 1))
        self.head = empty("snh")
        q = [blob("h0", (0.10, 0, 0.02), (0.20, 0.135, 0.10), g, 30), blob("h1", (0.12, 0, -0.030), (0.17, 0.115, 0.060), b, 26)]
        for s in (-1, 1):
            q += [ball("h2", (0.13, s * 0.085, 0.080), 0.046, M["white"], 18), ball("h3", (0.158, s * 0.112, 0.088), 0.027, M["eye"], 14), ball("h4", (0.285, s * 0.035, 0.035), 0.011, M["dark"], 10)]
        for o in q:
            o.parent = self.head
        t_ = mat("tong", (0.92, 0.16, 0.22), 0.5)
        self.ton = [tube("tg", [(0.02 * k, 0, 0) for k in range(9)], 0.020, t_, taper=[1.0] * 9) for _ in range(3)]
        self.sp = [ball("spot", (0, 0, 0), 0.034, mat("sny", (0.96, 0.78, 0.26), 0.6), 12) for _ in range(9)]

    def set(self, P, face=(1, 0, 0), out=0.0, s=1.0, wag=0.0, wide=1.0, up=(0, 0, 1)):
        """P: points of the body from tail to neck; face: where the nose points; out: how far the tongue is out, 0..1."""
        P = [V(p) for p in P]
        k = self.n
        retube(self.body, [tuple(p) for p in P], [max(0.12, min(1.0, 0.15 + 5.0 * j / k)) * (1.0 if j < k * 0.86 else 0.9) for j in range(k + 1)])
        x = V(face).normalized()
        z = (V(up) - x * V(up).dot(x)).normalized()
        y = z.cross(x)
        m = cena.Matrix((x, y, z)).transposed().to_4x4()
        self.head.matrix_basis = T(P[-1]) @ m @ cena.Matrix.Scale(s, 4)
        H = self.head.matrix_basis
        L = 0.34 * max(0.0, out)
        a = [H @ V((0.24 + (0.04 + L) * j / 8, 0, 0.004 + 0.05 * wag * (j / 8) ** 2)) for j in range(9)]
        retube(self.ton[0], [tuple(p) for p in a], [s] * 9)
        e = V((0.28 + L, 0, 0.004 + 0.05 * wag))
        f = 0.17 * smooth((out - 0.35) / 0.4)
        self.tips = []
        for i, sg in enumerate((-1, 1)):
            b = [H @ (e + V((f * j / 8, sg * 0.42 * wide * f * (j / 8) ** 0.8, 0.9 * f * (0.35 * wag) * (j / 8) + (0.30 * sg * f * (j / 8) ** 0.8 if wide < 0.9 else 0)))) for j in range(9)]
            retube(self.ton[1 + i], [tuple(p) for p in b], [s * (1 - 0.6 * j / 8) if f > 0.01 else 1e-3 for j in range(9)])
            self.tips.append(b[-1])
        for i, o in enumerate(self.sp):
            j = int(k * (0.16 + 0.085 * i))
            put(o, tuple(P[j] + V((0, -self.r * 0.55, self.r * 0.72))), None, (1.0, 0.8)[i % 2])
        return self


def coil(t, x=0.0, z=0.0, lift=0.95):
    """Two rings on the ground and a raised neck."""
    P = []
    for j in range(41):
        u = j / 40
        if u < 0.68:
            v = u / 0.68
            a = -0.4 + 4 * PI * v
            r = 0.52 - 0.16 * v
            P.append((x + r * math.cos(a), 0.35 + 0.62 * r * math.sin(a), 0.11 + 0.17 * v))
        else:
            v = (u - 0.68) / 0.32
            P.append((x + 0.36 * math.cos(-0.4) * (1 - v) + (0.10 * math.sin(v * PI) + 0.06 * v) + 0.03 * v * math.sin(t * 1.6), 0.35 - 0.087 * (1 - v) * 1.0 - 0.10 * v, 0.28 + lift * v))
    return P


def flick(t, every=1.5, long=0.75):
    """0..1: the tongue goes out and comes back; the second value whips up and down."""
    u = (t % every) / long
    return (math.sin(PI * min(1.0, u)) ** 0.6 if u < 1 else 0.0), math.sin(u * 22) if u < 1 else 0.0


def mouse(M):
    g = mat("mou", (0.66, 0.60, 0.58), 0.8)
    q = [blob("m0", (0, 0, 0.12), (0.19, 0.12, 0.115), g, 24), blob("m1", (-0.17, 0, 0.13), (0.10, 0.08, 0.075), g, 20), ball("m2", (-0.262, 0, 0.125), 0.018, mat("pinkn", (0.92, 0.50, 0.52), 0.6), 10)]
    for s in (-1, 1):
        q += [cyl("m3", (-0.13, s * 0.065, 0.215), 0.050, 0.016, mat("pinkn", (0.92, 0.50, 0.52), 0.6), 18, (PI / 2, 0, 0)), ball("m4", (-0.205, s * 0.055, 0.16), 0.016, M["eye"], 10)]
    q.append(tube("m5", [(0.17, 0, 0.10), (0.30, 0.03, 0.07), (0.42, -0.02, 0.10)], 0.012, mat("pinkn", (0.92, 0.50, 0.52), 0.6)))
    return join("mouse", q)


def build(st):
    M = st.M
    O = {}
    lea, gd = mat("leafg", (0.30, 0.52, 0.24), 0.8), mat("smell", (1.0, 0.72, 0.16), 0.4, emit=(1, 0.6, 0.05), strength=0.3)
    # ---- a snake looks at us
    st.set("mato", 6.0, 4.8, (0.62, 0.52, 0.34), (0.62, 0.82, 0.72))
    O["s1"] = Snake(M)
    rg = random.Random(2)
    for k in range(16):
        x = rg.uniform(-2.2, 2.2)
        prism("gr", [(-0.05, 0), (0.05, 0), (0.0 + rg.uniform(-0.1, 0.1), rg.uniform(0.4, 0.9))], 0.03, lea, (x, rg.uniform(1.2, 1.9), 0.02))
    blob("rock", (-1.35, 0.95, 0.12), (0.42, 0.32, 0.26), mat("rockm", (0.56, 0.54, 0.52), 0.9), 26)
    O["you"] = Boneco(M, you=True, s=0.86)
    # ---- smells stick to the tips
    st.set("cheiro", 6.0, 4.8, (0.62, 0.52, 0.34), (0.26, 0.40, 0.42))
    O["s2"] = Snake(M, r=0.20)
    O["dots"] = [ball("dt", (0, 0, 0), 0.045, gd, 14) for _ in range(26)]
    # ---- the roof of the mouth, cut open
    st.set("boca", 6.0, 4.8, (0.62, 0.52, 0.34), (0.44, 0.30, 0.46))
    skin, pal = mat("sng", (0.36, 0.62, 0.26), 0.6), mat("pal", (0.94, 0.62, 0.58), 0.7)
    prism("up", [(-1.25, 0.10), (-1.25, 0.86), (-0.55, 1.10), (0.35, 0.98), (0.95, 0.62), (1.10, 0.30), (1.02, 0.12), (0.80, 0.06)], 0.55, skin, (0, 0.25, 1.05), 0.05)
    prism("up2", [(-1.24, 0.10), (-1.24, 0.40), (-0.30, 0.50), (0.45, 0.42), (0.92, 0.20), (0.80, 0.08)], 0.06, pal, (0, -0.06, 1.05), 0.02)
    prism("lo", [(-1.25, 0.0), (0.70, 0.0), (0.98, 0.10), (0.92, -0.16), (0.55, -0.34), (-1.25, -0.40)], 0.55, skin, (0, 0.25, 0.86), 0.05)
    prism("lo2", [(-1.24, -0.03), (0.70, -0.03), (0.88, 0.05), (0.80, -0.10), (0.50, -0.22), (-1.24, -0.26)], 0.06, pal, (0, -0.06, 0.86), 0.02)
    O["pit"] = tint("pit")
    O["org"] = [blob("og", (0.30, -0.12, 1.40), (0.17, 0.07, 0.11), O["pit"], 26), tube("ogc", [(0.30, -0.13, 1.32), (0.34, -0.13, 1.20), (0.36, -0.13, 1.12)], 0.035, O["pit"])]
    cyl("ey", (0.28, -0.07, 1.80), 0.13, 0.04, M["white"], 30, (PI / 2, 0, 0)), cyl("ey2", (0.31, -0.10, 1.80), 0.07, 0.04, M["eye"], 24, (PI / 2, 0, 0))
    O["tg"] = [tube("tgx", [(0.02 * k, 0, 0) for k in range(9)], 0.045, mat("tong", (0.92, 0.16, 0.22), 0.5), taper=[1.0] * 9) for _ in range(3)]
    O["d3"] = [ball("dt", (0, 0, 0), 0.042, gd, 14) for _ in range(6)]
    O["nv"] = [ball("nv", (0, 0, 0), 0.040, mat("nvm", (0.40, 0.84, 0.96), 0.4, emit=(0.2, 0.7, 0.9), strength=0.3), 12) for _ in range(5)]
    # ---- from above: left or right?
    st.set("chao", 6.0, 4.8, (0.66, 0.54, 0.34), (0.60, 0.82, 0.92))
    O["s3"] = Snake(M, r=0.075)
    O["mo"] = mouse(M)
    O["tra"] = [cyl("tr", (0, 0, 0), 0.050, 0.014, gd, 16) for _ in range(24)]
    ye, gy = mat("tealg", (0.12, 0.78, 0.72), 0.4, emit=(0.05, 0.65, 0.55), strength=0.25), mat("gyg", (0.62, 0.62, 0.66), 0.6)
    O["arr"] = arrow("arr", ye, 0.42, 0.13)
    O["bars"] = [box("ba", (0, 0, 0), (0.14, 0.05, 1.0), m, 0.02) for m in (ye, gy)]
    return O


TRAIL = [(0.10, -0.75), (0.02, -0.40), (-0.10, -0.08), (-0.34, 0.20), (-0.62, 0.42), (-0.74, 0.76), (-0.52, 1.10)]


def trail(u):
    f = max(0.0, min(0.9999, u)) * (len(TRAIL) - 1)
    i = int(f)
    k = f - i
    p = [V((q[0], q[1], 0)) for q in (TRAIL[max(0, i - 1)], TRAIL[i], TRAIL[i + 1], TRAIL[min(len(TRAIL) - 1, i + 2)])]
    return 0.5 * ((2 * p[1]) + (p[2] - p[0]) * k + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * k * k + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * k ** 3)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "mato":
        y = t - T_ASK
        o, g = flick(t + 0.55, 1.45)
        O["s1"].set(coil(t, -0.32), (0.52, -0.84, -0.05), o, 1.15, g, up=(0, 0, 1))
        O["you"].set((0.86, 0.05, 0.03), -0.35 if y < 0 else 0.0, armL=(0.3, 0.3), armR=(0.3, 0.3) if t % 3 < 2 else (0.9, 0.5), look=(0.35 if y < 0 else 0, 0.05), mouth="o" if y < 0 else "smile", brow=0.7, lean=-0.08, t=t, arrow=True)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "cheiro":
        a = t - T_PEGA
        u = a % 3.0
        out = smooth(u / 0.35) * (1 - smooth((u - 1.7) / 0.35))
        wag = S(u * 11) * (0.35 < u < 1.7)
        P = [(-2.62 + 1.75 * j / 40, 0.30, 1.22 + 0.05 * S(j * 0.16 + t)) for j in range(41)]
        O["s2"].set(P, (1, 0, 0.02), out, 2.5, wag, wide=0.6)
        tips = O["s2"].tips
        for i, o in enumerate(O["dots"]):
            r = random.Random(i)
            v = (t * 0.10 + r.random()) % 1
            p = V((lerp(1.35, -0.1, v), -0.05 + 0.3 * r.random(), 0.75 + 1.25 * r.random() + 0.06 * S(t * 2 + i)))
            s = S(PI * v)
            if i < 8:                                           # these ones get caught
                tip = tips[i % 2] + V((-0.05 * (i // 2), -0.05, 0.02 * (-1) ** i))
                k = smooth((u - 0.5 - 0.10 * i) / 0.18)
                p = V((0.72 + 0.4 * r.random(), 0.0, 0.9 + 0.75 * r.random())).lerp(tip, k)
                s = smooth(u / 0.3) if u < 2.02 else 0.0
            put(o, tuple(p), None, s)
        return {"pts": {"p": (0.86, -0.3, 0.66)}, "a": a}
    if w == "boca":
        a = t - T_CEU
        u = (a % 3.1)
        inn = smooth((u - 0.2) / 0.5) * (1 - smooth((u - 2.6) / 0.4))
        x1 = lerp(1.12, 0.36, inn)
        touch = smooth((u - 0.75) / 0.3) * (1 - smooth((u - 2.2) / 0.3))
        z1 = 0.95 + 0.16 * touch
        b = [(lerp(-1.1, x1 - 0.30, j / 8), -0.16, 0.93 + 0.02 * S(j)) for j in range(9)]
        retube(O["tg"][0], b, [1.0] * 9)
        for i, sg in enumerate((-1, 1)):
            retube(O["tg"][1 + i], [(x1 - 0.30 + 0.30 * j / 8, -0.16 - 0.03 * sg, 0.93 + (z1 - 0.93 + 0.045 * sg * (1 - touch) + 0.02 * sg) * (j / 8) ** 1.5) for j in range(9)], [1.0 - 0.5 * j / 8 for j in range(9)])
        for i, o in enumerate(O["d3"]):
            sg = -1 if i % 2 else 1
            v = smooth((u - 1.05 - 0.12 * i) / 0.45)
            p = V((x1 - 0.05 * (i // 2), -0.24, z1 + 0.04 * sg)).lerp(V((0.30 + 0.05 * sg, -0.24, 1.40)), v)
            put(o, tuple(p), None, (1 - smooth((v - 0.8) / 0.2)) * (u < 2.5))
        k = smooth((u - 1.3) / 0.4) * (1 - smooth((u - 2.5) / 0.4))
        for o in O["org"]:
            o.color = (lerp(0.55, 0.20, k), lerp(0.30, 0.85, k), lerp(0.62, 0.90, k), 1)
        for i, o in enumerate(O["nv"]):
            v = (u - 1.5) / 0.7 - i * 0.12
            put(o, (lerp(0.20, -0.85, v), -0.24, 1.46 + 0.28 * S(PI * min(1, max(0, v)) * 0.6)), None, 1.0 if 0 < v < 1 else 0.0)
        return {"pts": {"o": (0.30, -0.3, 1.40), "t": (0.80, -0.3, 0.52)}, "a": a}
    if w == "chao":
        a, b = t - T_DOIS, t - T_SEGUE
        k = smooth((a - 2.6) / 0.8)
        run = 0.30 * smooth(b / 1.2) + 0.45 * smooth((b - 1.0) / 4.4)
        P = []
        for j in range(41):                                     # the body follows the way the head has gone
            s = run - 0.55 * (1 - j / 40)
            q = trail(s) if s > 0 else V((0.10 - 0.25 * s, -0.75 + 1.9 * s, 0))
            P.append((q.x + 0.075 * S(7.5 * (s + 0.55) * 2.2 - t * (3 if b > 0 else 1.0)) * (1 - j / 40) ** 0.5, q.y, 0.115))
        d = trail(run + 0.05) - trail(run)
        o, g = flick(t, 1.0, 0.7)
        if b < 0:
            o = smooth((a - 0.4) / 0.4)
        O["s3"].set(P, (d.x - 0.10 * k * (b < 0), d.y, 0.0), o, 0.95, 0.0, wide=2.2, up=(0, 0, 1))
        for i, q in enumerate(O["tra"]):
            p = trail(0.22 + 0.78 * i / 23)
            r = random.Random(i)
            put(q, (p.x - 0.03 + r.uniform(-0.06, 0.02), p.y + r.uniform(-0.03, 0.03), 0.034), None, (0.7 + 0.6 * r.random()) * (0.22 + 0.78 * i / 23 > run + 0.02))
        put(O["mo"], (-0.30 + 0.03 * S(t * 9) * (b > 2), 1.18, 0.03), (0, 0, 0.5), 1.0)
        put(O["arr"], (-0.64, 0.06, 0.10), (PI / 2, 0, PI - 0.5), pop(a, 3.0, 0.3) * (b < 0))
        for i, (o_, h) in enumerate(zip(O["bars"], (0.62, 0.20))):
            q = smooth((a - 1.4) / 0.6) * (b < 0)
            put(o_, ((-0.56, 0.86)[i], -0.95, 0.05 + 0.5 * h * q), None, (1, 1, max(1e-3, h * q)) if q > 0.01 else 0.0)
        return {"pts": {"l": (-0.56, -1.0, 0.86), "r": (0.86, -1.0, 0.46)}, "a": a, "b": b}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "mato":
        if row["y"] > 0:
            return ("CONTA AQUI!", None, GOLD, INK, 62)
        return ("SSSSSSS…", None, CREAM, INK, 66) if row["g"] < 0 else (["É PRA PICAR?", "TÁ FAZENDO CARETA?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 56)
    if w == "cheiro":
        return ("ELA ESTÁ CHEIRANDO!", None, GOLD, INK, 56)
    if w == "boca":
        return ("O CHEIRO GRUDA NA PONTA", None, CREAM, INK, 48) if row["a"] < 1.2 else ("E VAI PRO CÉU DA BOCA", None, TEAL, CREAM, 52)
    return ("2 PONTAS = 2 LADOS", None, CREAM, INK, 58) if row["a"] < 2.8 else ("É PRA ESQUERDA!", None, GOLD, INK, 60) if row["b"] < 0 else ("SEGUINDO O RASTRO", None, TEAL, CREAM, 56)


EP = dict(
    end=END, title=("PRA QUE A COBRA PÕE", "A LÍNGUA PRA FORA?"), counter=counter, fstop=4.0,
    shots=[(0, "mato", (0, 0, 1.12), 4.0, -4, 9), (T_GUESS, "mato", (0, 0, 1.12), 3.7, 4, 9), (T_PEGA, "mato", (0, 0, 1.12), 3.7, 1, 9), (T_PEGA, "cheiro", (0.05, 0, 1.22), 4.2, -3, 4, "cut"), (T_CEU, "cheiro", (0.05, 0, 1.22), 4.0, 3, 4), (T_CEU, "boca", (0, 0, 1.18), 4.2, -3, 4, "cut"), (T_DOIS, "boca", (0, 0, 1.18), 3.9, 2, 4),
           (T_DOIS, "chao", (0, 0.10, 0.30), 4.0, 0, 52, "cut"), (T_SEGUE, "chao", (0, 0.12, 0.30), 3.9, 0, 52), (T_ASK, "chao", (0, 0.20, 0.30), 4.0, 2, 50),
           (T_ASK, "mato", (0, 0, 1.12), 3.9, 3, 9, "cut"), (T_CARD - 0.1, "mato", (0, 0, 1.12), 3.8, -3, 9), (T_CARD + 1.2, "mato", (0, 0, 0.75), 7.2, -3, 9)],
    caps=[(0.0, "ELA FAZ ISSO O DIA INTEIRO"), (1.9, "E NÃO É PRA ASSUSTAR", GOLD, INK), (T_GUESS, "PRA QUÊ?"), (T_PEGA, "O AR TEM CHEIRO DE TUDO"), (T_PEGA + 2.6, "A LÍNGUA PEGA UM POUCO", TEAL, CREAM), (T_CEU, "ELA PUXA PRA DENTRO"), (T_CEU + 2.6, "LÁ TEM UM SEGUNDO NARIZ", GOLD, INK),
          (T_DOIS, "CADA PONTA CHEIRA UM LUGAR"), (T_DOIS + 2.8, "ONDE ESTÁ MAIS FORTE?", TEAL, CREAM), (T_SEGUE, "É COMO TER 2 OUVIDOS"), (T_SEGUE + 2.8, "SÓ QUE PRA CHEIRO", GOLD, INK), (T_ASK, "QUAL BICHO TE DÁ MAIS MEDO?")],
    tags=[(T_CEU + 1.4, T_DOIS, "o", "SEGUNDO NARIZ", TEAL, CREAM, -78, 28), (T_DOIS + 1.8, T_SEGUE, "l", "FORTE", TEAL, CREAM, 0, 28), (T_DOIS + 1.8, T_SEGUE, "r", "FRACO", CREAM, INK, 0, 26)],
    card=(T_CARD, [(GOLD, "A LÍNGUA PEGA CHEIRO", "não pica e não tem veneno"), (TEAL, "O NARIZ É NO CÉU DA BOCA", "é lá que ela entrega"), (RED, "2 PONTAS, 2 LADOS", "ela sabe pra onde ir")], "PRÓXIMO: POR QUE A COLA NÃO GRUDA NO TUBO?"),
    cues=[(0.1, "wind_mighty.wav", 0.08), (0.9, "squeak.wav", 0.15), (1.9, "ding.wav", 0.3), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_PEGA + 0.3, "slide-down.wav", 0.2), (T_PEGA + 2.6, "sparkle.wav", 0.25), (T_CEU + 1.3, "power-up.wav", 0.3), (T_CEU + 4.4, "power-up.wav", 0.2),
          (T_DOIS + 1.4, "clink.wav", 0.3), (T_DOIS + 2.8, "ding.wav", 0.35), (T_SEGUE + 1.0, "slide-down.wav", 0.2), (T_SEGUE + 3.4, "squeak.wav", 0.3), (T_ASK, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP142: "Por que a aranha não gruda na teia?" (only the spiral is sticky). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from planta import Fly  # noqa: E402

END = 42.0
T_GUESS, T_TWO, T_STICK, T_LEG, T_OIL, T_WASH, T_ASK, T_CARD = 4.2, 7.8, 11.4, 15.6, 20.4, 25.0, 32.0, 36.8
WC, WR, NR = (0.0, 0.30, 1.72), 1.36, 16


def beads(name, P, r, m):
    """Many little drops as one mesh."""
    vs, fs = [], []
    for p in P:
        n = len(vs)
        rr = r * (p[3] if len(p) > 3 else 1)
        vs.append((p[0], p[1], p[2] + rr))
        for a in (0.65, 0.0, -0.65):
            z, q = rr * math.sin(a * 1.2), rr * math.cos(a * 1.2)
            vs += [(p[0] + q * math.cos(PI * k / 4), p[1] + q * math.sin(PI * k / 4), p[2] + z) for k in range(8)]
        vs.append((p[0], p[1], p[2] - rr))
        fs += [(n, n + 1 + k, n + 1 + (k + 1) % 8) for k in range(8)]
        fs += [(n + 1 + 8 * j + k, n + 9 + 8 * j + k, n + 9 + 8 * j + (k + 1) % 8, n + 1 + 8 * j + (k + 1) % 8) for j in (0, 1) for k in range(8)]
        fs += [(n + 17 + k, n + 25, n + 17 + (k + 1) % 8) for k in range(8)]
    return mesh(name, vs, fs, m)


def web(M):
    """The whole web in the plane y = WC.y: dry spokes and a sticky spiral with its drops."""
    s, d = mat("silk", (0.94, 0.95, 0.97), 0.5), mat("glue", (0.98, 0.84, 0.40), 0.2, emit=(1.0, 0.75, 0.25), strength=0.25)
    cx, cy, cz = WC
    A = [2 * PI * (k + 0.12 * math.sin(k * 7.1)) / NR for k in range(NR)]
    q = [tube("sp", [(cx + 0.02 * math.cos(a), cy, cz + 0.02 * math.sin(a)), (cx + (WR + 0.35) * math.cos(a), cy, cz + (WR + 0.35) * math.sin(a))], 0.0095, s, res=2) for a in A]
    merge("spokes", q)
    n, P, B = NR * 7, [], []
    for k in range(n + 1):
        r = 0.24 + (WR - 0.24) * k / n
        a = A[k % NR] + 2 * PI * (k // NR)
        P.append((cx + r * math.cos(a), cy - 0.004, cz + r * math.sin(a)))
    Q = []
    for k in range(n):
        a, b = V(P[k]), V(P[k + 1])
        for j in range(4):
            u = j / 4
            p = a.lerp(b, u) * 1.0
            c = V((cx, cy - 0.004, cz))
            p = c + (p - c) * (1 - 0.055 * math.sin(PI * u))
            Q.append(tuple(p))
            if j in (1, 2, 3):
                B.append((p.x, p.y, p.z, 0.8 + 0.4 * ((k * 7 + j * 3) % 5) / 5))
    tube("spiral", Q, 0.0075, s, res=2)
    beads("glue", B, 0.021, d)


class Spider:
    """A round, friendly spider on the web; .set(place, heading, t, walk path) moves its eight feet by itself."""

    def __init__(self, M):
        a, b = mat("spd", (0.36, 0.26, 0.40), 0.55), mat("spd2", (0.66, 0.48, 0.70), 0.55)
        self.root = empty("spider")
        q = [blob("ab", (0, 0.0, -0.20), (0.20, 0.17, 0.235), a, 30), blob("hd", (0, -0.01, 0.10), (0.145, 0.13, 0.135), a, 26)]
        q += [blob("sp", (x, -0.145 + 0.10 * abs(x), z), (0.036, 0.018, 0.036), b, 12) for x, z in ((0, -0.10), (-0.07, -0.20), (0.07, -0.20), (0, -0.30))]
        for s in (-1, 1):
            q += [ball("ey", (s * 0.060, -0.108, 0.135), 0.056, M["white"], 20), ball("pu", (s * 0.056, -0.152, 0.140), 0.027, M["eye"], 14)]
        for x in q:
            x.parent = self.root
        self.leg = [tube("lg", bez([(0, 0, 0), (0.2, -0.1, 0.1), (0.5, 0, 0)], 14), 0.022, a, taper=[1.25 - 0.05 * k for k in range(15)]) for _ in range(8)]

    def set(self, path, t, s=1.0, P=0.42):
        """path(t) -> (x, z, heading); heading 0 = head up."""
        x, z, h = path(t)
        y = WC[1] - 0.17 * s
        self.root.matrix_basis = T((x, y, z)) @ R(h, 4, "Y") @ cena.Matrix.Scale(s, 4)
        for i, o in enumerate(self.leg):
            sd, k = (1 if i % 2 else -1), i // 2
            an = (0.50, 1.15, 1.95, 2.60)[k]
            ln = (0.60, 0.50, 0.48, 0.62)[k] * s
            ph = 0.5 * ((k + (i % 2)) % 2)

            def home(q):
                X, Z, H = path(q)
                g = H + sd * an
                return V((X + ln * math.sin(g), WC[1] - 0.012, Z + ln * math.cos(g)))
            u = t / P + ph
            n = math.floor(u)
            f = u - n
            A, B = home((n - ph + 0.25) * P), home((n - ph + 1.25) * P)
            e = smooth((f - 0.5) / 0.5)
            ft = A.lerp(B, e) + V((0, -0.10 * s * math.sin(PI * e), 0))
            hip = V((x, y, z)) + R(h, 3, "Y") @ V((sd * 0.10 * s, 0.02, (0.10 - 0.055 * k) * s))
            mid = hip.lerp(ft, 0.52) + V((0, -0.17 * s, 0))
            retube(o, bez([tuple(hip), tuple(mid), tuple(ft)], 14))
        return self


def build(st):
    M = st.M
    O = {}
    # ---- the web
    st.set("teia", 5.8, 4.6, (0.40, 0.52, 0.40), (0.20, 0.30, 0.40))
    wd = mat("bark", (0.44, 0.31, 0.21), 0.9)
    tube("b1", bez([(-1.75, 0.35, 0.0), (-1.62, 0.32, 1.4), (-1.75, 0.35, 2.8), (-1.5, 0.35, 4.2)], 24), 0.10, wd)
    tube("b2", bez([(1.75, 0.35, 0.0), (1.66, 0.32, 1.6), (1.80, 0.35, 3.0), (1.6, 0.35, 4.2)], 24), 0.09, wd)
    web(M)
    O["sp"], O["fly"] = Spider(M), Fly(M)
    # ---- two kinds of thread
    st.set("fios", 5.8, 4.6, (0.66, 0.70, 0.62), (0.22, 0.36, 0.42))
    si, gl = mat("silk", (0.94, 0.95, 0.97), 0.5), mat("gluebig", (0.99, 0.78, 0.30), 0.15, emit=(1.0, 0.7, 0.2), strength=0.2)
    O["dry"] = tube("dry", [(-1.8 + 0.1 * k, 0, 2.35) for k in range(37)], 0.034, si)
    O["wet"] = tube("wet", [(-1.8 + 0.1 * k, 0, 1.35) for k in range(37)], 0.026, si)
    O["dr"] = [blob("dp", (0, 0, 0), (0.092, 0.078, 0.078), gl, 18) for _ in range(9)]
    O["fg"] = [join("fg", [blob("f0", (0, 0, -0.10), (0.19, 0.17, 0.24), M["skin"][1], 28), cyl("f1", (0, 0, -0.52), 0.185, 0.85, M["skin"][1], 32), blob("f2", (0, -0.150, -0.06), (0.105, 0.040, 0.125), mat("nail", (0.98, 0.80, 0.74), 0.3), 20), cyl("f3", (0, 0, -1.92), 0.24, 2.20, M["accent"], 32)]) for _ in (0,)]
    # ---- one foot, very close
    st.set("pata", 5.8, 4.6, (0.62, 0.56, 0.66), (0.94, 0.80, 0.52))
    O["th"] = tube("th", [(-1.8 + 0.1 * k, 0.0, 1.05) for k in range(37)], 0.030, si)
    O["d2"] = [blob("dp", (0, 0, 0), (0.115, 0.095, 0.095), gl, 18) for _ in range(8)]
    lg, hr = mat("spleg", (0.42, 0.31, 0.46), 0.6), mat("sphair", (0.26, 0.19, 0.30), 0.6)
    LP = bez([(0, 0, 0), (0.10, 0, 0.42), (0.34, 0, 0.95), (0.80, 0, 1.70), (1.5, 0, 2.6)], 30)
    ta = [0.55 + 0.9 * smooth(k / 22) for k in range(31)]
    q = [tube("l0", LP, 0.150, lg, taper=ta), ball("l1", (0, 0, 0.0), 0.080, lg, 18)]
    for k in range(3, 22):
        for j in range(5):
            a = -PI / 2 + (j - 2) * 0.62 + (0.3 if k % 2 else 0.0)
            c, r = V(LP[k]), 0.150 * ta[k]
            d = V((math.cos(a) * 1.0 if False else math.sin((j - 2) * 0.75 + (0.3 if k % 2 else 0)), -math.cos((j - 2) * 0.75), -0.55)).normalized()
            q.append(tube("h", [tuple(c + d * r * 0.8), tuple(c + d * (r + 0.09) + V((0, 0, -0.02))), tuple(c + d * (r + 0.17) + V((0, 0, -0.07)))], 0.011, hr, taper=[1.0, 0.8, 0.3], res=2))
    O["leg"] = join("leg", q)
    O["claw"] = join("claw", [tube("c0", bez([(s * 0.04, -0.03, -0.03), (s * 0.12, -0.04, -0.12), (s * 0.07, -0.04, -0.20)], 8), 0.020, hr, taper=[1.0 - 0.09 * k for k in range(9)]) for s in (-1, 1)])
    O["coat"] = tube("oil", LP, 0.150, glass("oilc", (1.0, 0.86, 0.36), 0.30), taper=[1.40 * x for x in ta])
    O["soap"] = [ball("so", (0, 0, 0), 0.10, glass("soapb", (0.90, 0.97, 1.0), 0.35), 16) for _ in range(14)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "teia":
        y = t - T_ASK

        def path(q):
            a = 0.55 * q
            r = 0.52 + 0.10 * S(a * 1.7)
            x, z = WC[0] - 0.05 + r * S(a) * 1.05, WC[2] - 0.10 + 0.62 * r * C(a * 1.0)
            return x, z, a + PI / 2
        O["sp"].set(path, t, 0.95)
        k = smooth(t / 0.75) if t < 3 else 1.0
        F = V((0.70, WC[1] - 0.10, 2.26))
        p = V((1.9, -0.9, 3.0)).lerp(F, k)
        wig = 0.35 * S(t * 26) * (1 if (t % 2.0) < 0.9 else 0.1) if k >= 1 else 0.0
        O["fly"].root.matrix_basis = T(p + V((0.02 * wig, 0, 0.02 * abs(wig)))) @ R(0.3 + 0.35 * wig, 4, "Y") @ R(PI / 2 - 0.25, 4, "X") @ cena.Matrix.Scale(0.85, 4)
        for e, s in O["fly"].w:
            e.rotation_euler = (0, s * (0.5 + 0.5 * S(t * 60)) * (1 if abs(wig) > 0.05 or k < 1 else 0.1), 0)
        return {"pts": {"f": (0.80, -0.4, 1.90), "s": (-0.72, -0.4, 0.52)}, "g": t - T_GUESS, "y": y}
    if w == "fios":
        a, b = t - T_TWO, t - T_STICK
        hat = lambda x, c, ww: max(0.0, 1 - abs(x - c) / ww) ** 1.0    # noqa: E731
        # the finger: first the dry thread from below, later the sticky one
        if b < 0:
            up = smooth((a - 0.3) / 0.6) * (1 - smooth((a - 1.7) / 0.6))
            zf = lerp(1.0, 2.35 - 0.06, up)
            push = 0.0
            sag, off = 0.0, 0.05 * S(9 * (a - 1.75)) * math.exp(-2.5 * (a - 1.75)) if a > 1.75 else 0.0
            O["fg"][0].matrix_basis = T((0.0, -0.16, zf - 0.0))
        else:
            c = max(0.0, b - 0.3)
            up = smooth(c / 0.5)
            pull = 0.55 * smooth((c - 0.9) / 1.0) * (1 - 0.35 * S(max(0.0, c - 1.9) * 3.0) ** 2 * (1 if c > 1.9 else 0))
            zf = lerp(lerp(1.0, 0.85, smooth(b / 0.3)), 1.35 - 0.05, up) - (pull if c > 0.9 else 0.0)
            sag, off = pull if c > 0.9 else 0.0, 0.0
            O["fg"][0].matrix_basis = T((0.0, lerp(-0.16, -0.10, smooth(b / 0.3)), zf))
        retube(O["dry"], [(-1.8 + 0.1 * k, 0, 2.35 + off * hat(-1.8 + 0.1 * k, 0, 1.8)) for k in range(37)])
        f = lambda x: 1.35 - sag * hat(x, 0, 1.35) ** 1.15    # noqa: E731
        retube(O["wet"], [(-1.8 + 0.1 * k, 0, f(-1.8 + 0.1 * k)) for k in range(37)])
        for i, o in enumerate(O["dr"]):
            x = -1.36 + 0.34 * i
            put(o, (x, 0, f(x) - 0.01), None, 1.0)
        return {"pts": {"d": (0.86, -0.4, 2.10), "w": (0.86, -0.4, 1.66)}, "a": a, "b": b}
    if w == "pata":
        a, o_, h = t - T_LEG, t - T_OIL, t - T_WASH
        T0 = 1.05
        per = 2.4
        c = (a if h < 0 else h - 1.3) % per
        lift = 0.75 * smooth((c - 1.1) / 0.55) * (1 - smooth((c - 2.0) / 0.40))
        washed = h > 0
        if washed and h < 1.3:                          # up out of the thread for the bath, and down again
            q = a % per
            was = 0.75 * smooth((T_WASH - T_LEG) % per / 0.55 - 2.0) * (1 - smooth(((T_WASH - T_LEG) % per - 2.0) / 0.40))
            lift = lerp(was, 0.75, smooth(h / 0.35)) * (1 - smooth((h - 0.90) / 0.38))
        stick = 0.0
        if washed and h >= 1.3:                         # the thread comes along and will not let go
            lift = 0.60 * smooth((c - 1.0) / 1.1) * (1 - smooth((c - 2.25) / 0.15))
            stick = lift
        L = T((-0.10, -0.06, T0 + 0.13 + lift))
        for q in (O["leg"], O["claw"]):
            q.matrix_basis = L
        O["coat"].matrix_basis = L
        show(O["coat"], o_ > 0.5 and h < 0.55)
        hat = lambda x: max(0.0, 1 - abs(x + 0.10) / 1.5)    # noqa: E731
        z = lambda x: T0 + stick * hat(x) + (0.03 * S(12 * c) * math.exp(-3 * c) * hat(x) if not washed else 0)    # noqa: E731
        retube(O["th"], [(-1.8 + 0.1 * k, 0.0, z(-1.8 + 0.1 * k)) for k in range(37)])
        for i, o in enumerate(O["d2"]):
            x = -1.30 + 0.36 * i
            dz = 0.0
            if i == 3 and not washed:                   # this drop hangs on a hair for a moment, then slides back
                dz = 0.30 * smooth((c - 1.15) / 0.25) * (1 - smooth((c - 1.45) / 0.25))
            put(o, (x, -0.02 if i != 3 else -0.04, z(x) + dz), (0, 0, 0), 1.0 if not (washed and i in (3, 4)) else 1.15)
        for i, o in enumerate(O["soap"]):
            r = random.Random(i)
            u = h - 0.05 * i
            put(o, (r.uniform(-0.55, 0.75), -0.35, 1.6 + r.random() * 1.1 + 0.4 * max(0.0, u)), None, (0.6 + 0.8 * r.random()) * pop(u, 0.0, 0.2) * (1 - smooth((u - 0.9) / 0.35)) if 0 < u < 1.3 else 0.0)
        return {"pts": {"h": (-0.62, -0.6, 1.86 + lift * 0.5), "o": (0.98, -0.6, 1.86), "g": (-0.85, -0.6, 0.72)}, "a": a, "o": o_, "h": h, "stick": stick}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "teia":
        if row["y"] >= 0:
            return ("ELA FICA OU SAI?", None, GOLD, INK, 60)
        if row["g"] >= 0:
            return (["SAPATO ANTIADERENTE?", "ANDA NA PONTA DO PÉ?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 50)
        return ("BZZZZ…", None, CREAM, INK) if t < 0.75 else ("GRUDOU!", None, RED, CREAM)
    if w == "fios":
        return ("ESTE É SECO", None, CREAM, INK, 64) if row["b"] < 0 else ("ESTE TEM COLA!", None, RED, CREAM, 60)
    if row["h"] >= 0:
        return ("PATA LAVADA…", None, CREAM, INK, 60) if row["h"] < 1.6 else ("GRUDOU MAIS!", None, RED, CREAM, 60)
    return ("PELINHOS", None, TEAL, CREAM) if row["o"] < 0 else ("+ UMA CAMADA DE ÓLEO", None, GOLD, INK, 52)


EP = dict(
    end=END, title=("POR QUE A ARANHA NÃO", "GRUDA NA TEIA?"), counter=counter, fstop=3.3,
    shots=[(0, "teia", (0.05, 0, 1.60), 4.4, -5, 4), (T_GUESS, "teia", (0.0, 0, 1.60), 4.0, 4, 4), (T_TWO, "teia", (0.0, 0, 1.62), 4.2, -4, 4), (T_TWO, "fios", (0.05, 0, 1.70), 4.0, -5, 5, "cut"), (T_STICK, "fios", (0.0, 0, 1.62), 3.9, 3, 5), (T_LEG, "fios", (0.0, 0, 1.35), 3.7, -3, 5), (T_LEG, "pata", (0.05, 0, 1.55), 3.8, -8, 5, "cut"), (T_OIL, "pata", (0.05, 0, 1.55), 3.5, 3, 5), (T_WASH, "pata", (0.05, 0, 1.55), 3.7, 6, 5), (T_ASK, "pata", (0.0, 0, 1.60), 3.9, -4, 5),
           (T_ASK, "teia", (0.0, 0, 1.60), 4.3, 5, 4, "cut"), (T_CARD - 0.1, "teia", (0.0, 0, 1.60), 4.1, -3, 4), (T_CARD + 1.2, "teia", (0, 0, 0.95), 7.6, -3, 4)],
    caps=[(0.0, "A MOSCA ENCOSTA E…"), (0.9, "PRONTO, NÃO SAI MAIS", RED, CREAM), (2.4, "E A ARANHA PASSEIA À VONTADE", GOLD, INK), (T_GUESS, "COMO ELA NÃO GRUDA?"), (T_TWO, "SEGREDO 1: SÃO DOIS FIOS"), (T_TWO + 1.8, "OS RETOS NÃO TÊM COLA", GOLD, INK), (T_STICK, "SÓ A ESPIRAL TEM GOTINHAS", RED, CREAM), (T_STICK + 2.1, "MAS ELA PISA NESSES TAMBÉM!"), (T_LEG, "SEGREDO 2: A PATA É PELUDA"), (T_LEG + 2.2, "A GOTA ESCORREGA NOS PELINHOS", GOLD, INK), (T_OIL, "SEGREDO 3: ÓLEO NA PATA"), (T_OIL + 2.2, "UMA CAMADA BEM FININHA", GOLD, INK), (T_WASH, "CIENTISTAS LAVARAM AS PATAS…"), (T_WASH + 1.7, "E ELAS GRUDARAM MAIS!", RED, CREAM), (T_WASH + 4.4, "SEM BANHO, SEM PROBLEMA", GOLD, INK), (T_ASK, "ARANHINHA NO CANTO DA SALA:"), (T_ASK + 1.8, "VOCÊ DEIXA OU TIRA?", GOLD, INK)],
    tags=[(1.0, T_TWO, "f", "PRESA", RED, CREAM, 0, 34), (T_TWO + 0.4, T_LEG, "d", "FIO RETO", CREAM, INK, 0, 34), (T_STICK + 0.2, T_LEG, "w", "ESPIRAL", RED, CREAM, 0, 34), (T_LEG + 0.6, T_OIL, "h", "PELOS", CREAM, INK, 0, 34), (T_LEG + 0.6, T_WASH, "g", "COLA", RED, CREAM, 0, 34), (T_OIL + 0.7, T_WASH, "o", "ÓLEO", GOLD, INK, 0, 34)],
    card=(T_CARD, [(RED, "SÓ A ESPIRAL GRUDA", "os fios retos são secos"), (GOLD, "PATAS PELUDAS", "a gota de cola escorrega"), (TEAL, "ÓLEO NOS PÉS", "lavou a pata, gruda mais")], "PRÓXIMO: POR QUE A PIZZA É REDONDA E A CAIXA QUADRADA?"),
    cues=[(0.1, "squeak.wav", 0.25), (0.75, "clonk.wav", 0.4), (1.1, "boing.wav", 0.3), (2.4, "sparkle.wav", 0.25), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_TWO + 0.8, "ding.wav", 0.35), (T_TWO + 1.75, "boing.wav", 0.25), (T_STICK + 0.7, "drip.wav", 0.4), (T_STICK + 1.4, "squeak.wav", 0.35), (T_LEG + 1.2, "squeak.wav", 0.2), (T_LEG + 1.5, "drip.wav", 0.35), (T_LEG + 3.9, "drip.wav", 0.35), (T_OIL + 0.5, "ding.wav", 0.35), (T_OIL + 2.2, "drip.wav", 0.3), (T_WASH, "splash.wav", 0.3), (T_WASH + 2.6, "squeak.wav", 0.4), (T_WASH + 3.6, "boing.wav", 0.4), (T_ASK, "sparkle.wav", 0.25), (T_ASK + 1.8, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

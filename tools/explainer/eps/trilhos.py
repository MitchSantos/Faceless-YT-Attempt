"""CuboLab EP166: "Pra que serve a pedra no trilho do trem?" (it spreads the weight and lets the rain through). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import arrow, rain, streaks  # noqa: E402

END = 42.0
T_GUESS, T_PESO, T_CHUVA, T_TRAVA, T_CALOR, T_ASK, T_CARD = 4.2, 7.8, 14.4, 20.4, 26.6, 32.4, 36.8

ICO = [(0, 1, 1.618), (0, -1, 1.618), (0, 1, -1.618), (0, -1, -1.618), (1, 1.618, 0), (-1, 1.618, 0), (1, -1.618, 0), (-1, -1.618, 0), (1.618, 0, 1), (-1.618, 0, 1), (1.618, 0, -1), (-1.618, 0, -1)]
ICF = [(0, 1, 8), (0, 9, 1), (0, 8, 4), (0, 4, 5), (0, 5, 9), (1, 9, 7), (1, 7, 6), (1, 6, 8), (8, 6, 10), (8, 10, 4), (4, 10, 2), (4, 2, 5), (5, 2, 11), (5, 11, 9), (9, 11, 7), (7, 11, 3), (7, 3, 6), (6, 3, 10), (2, 10, 3), (2, 3, 11)]


def rocks(name, spots, m, seed=1):
    """Broken stones with edges, all in one mesh: spots = (x, y, z, r)."""
    rg = random.Random(seed)
    vs, fs = [], []
    for x, y, z, r in spots:
        q = R(rg.uniform(0, 6), 4, "X") @ R(rg.uniform(0, 6), 4, "Z")
        n = len(vs)
        for p in ICO:
            v = q @ (V(p) * (r / 1.9 * rg.uniform(0.72, 1.12)))
            vs.append((x + v.x, y + v.y, z + v.z * 0.85))
        fs += [tuple(n + i for i in f) for f in ICF]
    return mesh(name, vs, fs, m)


def train(M, col):
    e = empty("train")
    q = [box("t0", (0, 0, 0.86), (1.06, 1.1, 1.20), col, 0.16), box("t1", (0, -0.555, 1.06), (0.84, 0.03, 0.46), mat("twin", (0.10, 0.16, 0.24), 0.15), 0.05), box("t2", (0, -0.57, 0.62), (1.08, 0.04, 0.13), M["white"], 0.02),
         box("t3", (0, -0.42, 0.24), (0.86, 0.30, 0.14), M["dark"], 0.04), box("t4", (0, -0.52, 1.52), (0.62, 0.06, 0.13), M["dark"], 0.03)]
    for s in (-1, 1):
        q.append(cyl("tl", (s * 0.34, -0.575, 0.46), 0.085, 0.04, mat("lampy", (1.0, 0.86, 0.45), 0.4, emit=(1, 0.8, 0.35), strength=0.35), 24, (PI / 2, 0, 0)))
        q.append(ball("te", (s * 0.18, -0.585, 1.08), 0.0, M["white"], 8))
    for o in q:
        o.parent = e
    return e


def build(st):
    M = st.M
    O = {}
    gr, gd = mat("stone", (0.50, 0.50, 0.52), 0.95), mat("stone2", (0.34, 0.34, 0.37), 0.95)
    steel, wood, soil = mat("steel", (0.62, 0.66, 0.72), 0.35), mat("slp", (0.44, 0.29, 0.18), 0.85), mat("soil", (0.42, 0.27, 0.17), 0.95)
    wb = mat("watb", (0.30, 0.64, 0.94), 0.2)
    rg = random.Random(4)
    # ---- the track, coming towards us
    st.set("linha", 6.0, 4.8, (0.46, 0.66, 0.36), (0.60, 0.82, 0.92))
    prism("bed", [(-1.08, 0), (0.92, 0), (0.70, 0.17), (-0.86, 0.17)], 4.5, gd, (0, 0, 0.02))
    for c, m in enumerate((gr, gd, gr)):
        sp = []
        for _ in range((420, 260, 300)[c]):
            x = rg.uniform(-1.16, 1.00) if c < 2 else rg.uniform(-0.60, 0.44)
            sp.append((x, rg.uniform(-2.2, 2.2), 0.19 - 0.17 * max(0.0, (abs(x + 0.08) - 0.78) / 0.30) + 0.02, rg.uniform(0.060, 0.105)))
        rocks("rk%d" % c, sp, m, c + 3)
    for k in range(7):
        box("sl", (-0.08, -2.0 + 0.62 * k, 0.225), (1.40, 0.20, 0.09), wood, 0.02)
    for s in (-1, 1):
        box("ra", (-0.08 + s * 0.46, 0, 0.315), (0.07, 4.5, 0.12), steel, 0.015)
    O["tr"] = train(M, mat("tred", (0.84, 0.22, 0.18), 0.5))
    O["you"] = Boneco(M, you=True, s=1.02)
    O["pk"] = rocks("pk", [(0, 0, 0, 0.135)], gr, 9)
    # ---- the cut: without and with stones
    st.set("corte", 6.0, 4.8, (0.80, 0.70, 0.56), (0.30, 0.46, 0.62))
    O["bog"] = []
    for i, x in enumerate((-0.64, 0.64)):
        box("so", (x, 0.1, 0.36), (1.10, 0.70, 0.66), soil, 0.03)
        e = empty("bog", (x, 0, 0))
        q = [box("b0", (0, 0.1, 0.055), (0.86, 0.34, 0.11), wood, 0.02), box("b3", (0, 0.1, 0.93), (0.80, 0.50, 0.46), mat("tred", (0.84, 0.22, 0.18), 0.5), 0.06), box("b4", (0, 0.1, 0.62), (0.86, 0.10, 0.09), steel, 0.02)]
        for s in (-1, 1):
            q += [box("b1", (s * 0.27, 0.1, 0.16), (0.07, 0.50, 0.10), steel, 0.01), cyl("b2", (s * 0.27, 0.1, 0.43), 0.23, 0.085, M["dark"], 34, (0, PI / 2, 0)), box("b5", (s * 0.19, -0.16, 0.98), (0.24, 0.02, 0.18), mat("twin", (0.10, 0.16, 0.24), 0.15), 0.02)]
        for o in q:
            o.parent = e
        O["bog"].append(e)
    rocks("lay", [(0.64 + rg.uniform(-0.50, 0.50), 0.1 + rg.uniform(-0.31, 0.31), 0.73 + rg.uniform(0, 0.24), rg.uniform(0.060, 0.090)) for _ in range(210)], gr, 5)
    rocks("lay2", [(0.64 + rg.uniform(-0.50, 0.50), 0.1 + rg.uniform(-0.31, 0.31), 0.73 + rg.uniform(0, 0.22), rg.uniform(0.060, 0.090)) for _ in range(120)], gd, 6)
    ye, rd = mat("goldg", (1.0, 0.74, 0.12), 0.4, emit=(1, 0.6, 0.05), strength=0.3), mat("redg", (0.94, 0.30, 0.24), 0.4, emit=(1, 0.15, 0.08), strength=0.15)
    O["fan"] = [arrow("fan", ye, 0.30, 0.075) for _ in range(5)]
    O["one"] = [arrow("one", rd, 0.42, 0.12) for _ in range(2)]
    O["rain"] = streaks(46, mat("rainm", (0.62, 0.82, 0.98), 0.3), 0.20, 0.014)
    O["pud"] = blob("pud", (0, 0, 0), (0.52, 0.32, 0.06), mat("pudm", (0.24, 0.50, 0.72), 0.15), 36)
    O["run"] = [ball("run", (0, 0, 0), 0.036, wb, 12) for _ in range(16)]
    # ---- round or broken
    st.set("trava", 6.0, 4.8, (0.80, 0.70, 0.56), (0.94, 0.72, 0.42))
    O["peb"] = [ball("peb", (0, 0, 0), 0.125, mat("pebm", (0.62, 0.66, 0.72), 0.5), 24) for _ in range(18)]
    O["ps"] = []
    for row, n in enumerate((4, 3, 2)):
        for i in range(n):
            for j in (0, 1):
                O["ps"].append(((i - (n - 1) / 2) * 0.25, 0.02 + 0.25 * j, 0.155 + 0.215 * row))
    sp = [(0.64 + rg.uniform(-0.52, 0.52), 0.14 + rg.uniform(-0.22, 0.26), 0.0, 0) for _ in range(330)]
    sp = [(x, y, 0.06 + rg.random() * max(0.02, 0.60 - 1.05 * abs(x - 0.64)), rg.uniform(0.075, 0.115)) for x, y, _, _ in sp]
    rocks("hp", sp[:210], gr, 7), rocks("hp2", sp[210:], gd, 8)
    O["slb"] = []
    for i in (0, 1):
        O["slb"].append(join("slb", [box("q0", (0, 0.14, 0), (0.60, 0.42, 0.10), wood, 0.02), box("q1", (0, 0.14, 0.09), (0.08, 0.56, 0.10), steel, 0.01)]))
    O["push"] = [arrow("push", rd, 0.40, 0.11) for _ in range(2)]
    # ---- the rails grow in the heat
    st.set("calor", 6.0, 4.8, (0.86, 0.72, 0.46), (0.98, 0.66, 0.36))
    rocks("cb", [(rg.uniform(-1.9, 1.9), rg.uniform(-0.45, 0.55), 0.03 + 0.16 * rg.random(), rg.uniform(0.065, 0.10)) for _ in range(420)], gr, 11)
    rocks("cb2", [(rg.uniform(-1.9, 1.9), rg.uniform(-0.45, 0.55), 0.03 + 0.14 * rg.random(), rg.uniform(0.065, 0.10)) for _ in range(200)], gd, 12)
    for k in range(8):
        box("cs", (-1.75 + 0.5 * k, 0.04, 0.235), (0.20, 0.86, 0.09), wood, 0.02)
    O["hot"] = tint("hot")
    O["r1"] = [box("cr", (0, y, 0.34), (3.3, 0.07, 0.12), O["hot"], 0.015) for y in (-0.22, 0.30)]
    O["sun"] = cyl("sun", (0.72, 1.4, 2.42), 0.30, 0.06, mat("sunm", (1.0, 0.76, 0.20), 0.4, emit=(1, 0.7, 0.1), strength=0.4), 40, (PI / 2, 0, 0))
    O["ex"] = [arrow("ex", ye, 0.36, 0.10) for _ in range(2)]
    O["y2"] = Boneco(M, you=True, s=0.90)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "linha":
        y = t - T_ASK
        q = t if y < 0 else y
        put(O["tr"], (-0.08, lerp(2.1, 0.85, smooth(q / 3.4)), 0.25 + 0.012 * S(t * 16) * (1 - smooth((q - 2.6) / 0.8))))
        b = O["you"].set((0.96, -0.55, 0.03), 0.0 if y > 0 else lerp(-0.5, -0.15, smooth((t - 1.8) / 0.8)), armL=(0.2, 0.15), armR=(1.35, 0.10), look=(-0.25 if y < 0 else 0, -0.15), mouth="o" if y < 0 and t < 4 else "smile", brow=0.5, t=t, arrow=True)
        h = b.hand(1).translation
        put(O["pk"], (h.x, h.y - 0.05, h.z + 0.13), (0.3 * S(t), 0.4, t * 0.6), 1.0)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "corte":
        a, r = t - T_PESO, t - T_CHUVA
        k = smooth((a - 1.0) / 1.6)
        sink = 0.27 * k + 0.05 * smooth(r / 4)
        hop = 0.5 * (1 - smooth(a / 0.8))
        O["bog"][0].matrix_basis = T((-0.64, 0, 0.69 + hop - sink)) @ R(-0.075 * k, 4, "Y")
        O["bog"][1].matrix_basis = T((0.64, 0, 0.99 + hop - 0.012 * abs(S(a * 5)) * (1 - k)))
        for i, o in enumerate(O["one"]):
            put(o, (-0.64 + (-0.27, 0.27)[i], -0.36, 0.56 - 0.05 * S(t * 5)), (0, PI / 2, 0), pop(a, 1.2, 0.3) * (1 - smooth(r / 0.4)))
        for i, o in enumerate(O["fan"]):
            g = -0.90 + 0.45 * i
            u = 0.5 + 0.5 * S(t * 5 - 0.5)
            put(o, (0.64 + 0.34 * S(g) * (0.75 + 0.25 * u), -0.36, 0.80 - 0.24 * C(g) * (0.75 + 0.25 * u)), (0, PI / 2 - g, 0), pop(a, 3.4 + 0.12 * i, 0.3) * (1 - smooth(r / 0.4)))
        rain(O["rain"], t, -1.2, 1.2, -0.5, 0.5, 0.75, 3.0, 5.0, 1.0 if r > 0 else 0.0, 3)
        put(O["pud"], (-0.64, 0.02, 0.695), None, smooth((r - 0.6) / 2.4))
        for i, o in enumerate(O["run"]):                        # through the stones, then out at the side
            u = (r * 0.62 + i / 16) % 1
            rr = random.Random(i)
            sg = 1 if i % 2 else -1
            x0 = rr.uniform(0.05, 0.40)
            if u < 0.55:
                p = (0.64 + sg * lerp(x0, 0.50, u / 0.55), -0.27, lerp(1.0, 0.74, u / 0.55))
            else:
                v = (u - 0.55) / 0.45
                p = (0.64 + sg * (0.50 + 0.10 * v), -0.27 - 0.05 * v, 0.74 - 0.66 * v * v)
            put(o, p, None, smooth((r - 1.4) / 0.6) if r > 0 else 0.0)
        return {"pts": {"l": (-0.64, -0.5, 2.02), "r": (0.64, -0.5, 2.24)}, "a": a, "r": r}
    if w == "trava":
        a = t - T_TRAVA
        f = smooth((a - 1.5) / 0.5)
        d = max(0.0, a - 1.9)
        for i, (o, p) in enumerate(zip(O["peb"], O["ps"])):
            rr = random.Random(i + 5)
            sg = 1 if p[0] > 0 else -1
            u = smooth(d / (0.7 + 0.3 * rr.random()))
            fx = -0.64 + p[0] + (sg * rr.uniform(0.05, 0.36) if p[2] < 0.3 else (0.18 + 0.30 * rr.random()) * sg) * u
            fx = min(-0.14, max(-1.16, fx))
            z = lerp(p[2], 0.155, u) + 0.10 * S(PI * u) * (p[2] > 0.2)
            put(o, (fx, 0.0 + p[1] - (0.34 * rr.random() if p[2] > 0.2 else 0.0) * u, z), (0, u * 5 * sg, 0), 1.0)
        put(O["slb"][0], (-0.64 + 0.10 * f + 0.05 * smooth(d / 0.6), 0, lerp(0.79, 0.34, smooth(d / 0.45))), (0, 0.42 * smooth(d / 0.5), 0), 1.0)
        put(O["slb"][1], (0.64 + 0.012 * S(a * 30) * (1.4 < a < 2.4), 0, 0.72), None, 1.0)
        for i, o in enumerate(O["push"]):
            x = (-0.64, 0.64)[i]
            u = smooth((a - 0.8) / 0.6)
            put(o, (x - 0.62 + 0.16 * u + 0.03 * S(t * 9) * (a > 1.4), -0.05, (0.86, 0.80)[i]), None, pop(a, 0.6, 0.3) * (1 - smooth((a - 2.8) / 0.4)))
        return {"pts": {"l": (-0.64, -0.4, 1.34), "r": (0.64, -0.4, 1.34)}, "a": a}
    if w == "calor":
        a = t - T_CALOR
        k = smooth((a - 0.6) / 2.6)
        for o in O["r1"]:
            o.color = (lerp(0.58, 0.95, k), lerp(0.62, 0.36, k), lerp(0.68, 0.18, k), 1)
            o.scale = (1 + 0.10 * k, 1, 1)
        put(O["sun"], (0.62, 1.2, 1.98), None, 1.0 + 0.10 * k + 0.03 * S(t * 4))
        for i, o in enumerate(O["ex"]):
            s = -1 if i == 0 else 1
            put(o, (s * (0.66 + 0.14 * k + 0.03 * S(t * 6)), -0.55, 0.64), (0, PI if i == 0 else 0, 0), pop(a, 1.6, 0.3))
        O["y2"].set((-0.62, 0.75, 0.03), 0.15, armL=(0.1, 0.2), armR=(2.5, -0.1), look=(0.1, 0.1), mouth="o", t=t, arrow=False)
        return {"pts": {"p": (0.0, -0.6, 0.86)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "linha":
        if row["y"] > 0:
            return ("TREM OU AVIÃO?", None, GOLD, INK, 60)
        return ("QUANTA PEDRA!", None, CREAM, INK, 60) if row["g"] < 0 else (["PRA NÃO CRESCER MATO?", "PRA FICAR BONITO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 50)
    if w == "corte":
        if row["r"] > 0:
            return ("A CHUVA VAI EMBORA", None, TEAL, CREAM, 56)
        return ("SEM PEDRA, AFUNDA", None, RED, CREAM, 56) if row["a"] < 3.4 else ("A PEDRA ESPALHA O PESO", None, GOLD, INK, 50)
    if w == "trava":
        return ("REDONDA OU QUEBRADA?", None, CREAM, INK, 52) if row["a"] < 1.9 else ("A QUEBRADA TRAVA", None, GOLD, INK, 58)
    return ("NO CALOR, O AÇO CRESCE", None, RED, CREAM, 50)


EP = dict(
    end=END, title=("PRA QUE SERVE A PEDRA", "NO TRILHO DO TREM?"), counter=counter, fstop=4.0,
    shots=[(0, "linha", (0.05, 0, 0.98), 4.6, -4, 17), (T_GUESS, "linha", (0.05, 0, 0.95), 4.3, 4, 17), (T_PESO, "linha", (0.05, 0, 0.95), 4.3, 2, 17), (T_PESO, "corte", (0, 0, 1.22), 4.4, -4, 6, "cut"), (T_CHUVA, "corte", (0, 0, 1.22), 4.3, 3, 7), (T_TRAVA, "corte", (0, 0, 1.22), 4.3, -2, 7),
           (T_TRAVA, "trava", (0, 0, 1.00), 4.2, -4, 10, "cut"), (T_CALOR, "trava", (0, 0, 0.96), 4.0, 3, 11), (T_CALOR, "calor", (0, 0, 1.12), 4.3, -5, 14, "cut"), (T_ASK, "calor", (0, 0, 1.10), 4.2, 3, 14),
           (T_ASK, "linha", (0.05, 0, 0.98), 4.4, 4, 17, "cut"), (T_CARD - 0.1, "linha", (0.05, 0, 0.98), 4.3, -3, 17), (T_CARD + 1.2, "linha", (0, 0, 0.75), 7.4, -3, 14)],
    caps=[(0.0, "TODO TRILHO TEM ISSO"), (1.9, "MILHARES DE PEDRAS", GOLD, INK), (T_GUESS, "PRA QUÊ?"), (T_PESO, "O TREM É PESADO DEMAIS"), (T_PESO + 3.4, "CADA PEDRA EMPURRA AS DE BAIXO", TEAL, CREAM), (T_CHUVA, "A ÁGUA PASSA ENTRE ELAS"), (T_CHUVA + 3.0, "SEM POÇA, SEM LAMA", GOLD, INK),
          (T_TRAVA, "NÃO SERVE QUALQUER PEDRA"), (T_TRAVA + 2.4, "AS PONTAS SE ENCAIXAM", TEAL, CREAM), (T_CALOR, "E ELAS DEIXAM O TRILHO"), (T_CALOR + 2.4, "SE MEXER UM POUQUINHO", GOLD, INK), (T_ASK, "PRA VIAJAR, VOCÊ ESCOLHE…")],
    tags=[(T_PESO + 0.8, T_CHUVA, "l", "SEM", RED, CREAM, 0, 30), (T_PESO + 0.8, T_CHUVA, "r", "COM", TEAL, CREAM, 0, 30), (T_TRAVA + 0.4, T_CALOR, "l", "REDONDA", RED, CREAM, 0, 28), (T_TRAVA + 0.4, T_CALOR, "r", "QUEBRADA", TEAL, CREAM, 0, 28)],
    card=(T_CARD, [(GOLD, "ESPALHA O PESO", "o trem não afunda no chão"), (TEAL, "DEIXA A CHUVA PASSAR", "a água escorre pelos lados"), (RED, "SEGURA O TRILHO", "as pontas travam umas nas outras")], "PRÓXIMO: PRA QUE A COBRA PÕE A LÍNGUA PRA FORA?"),
    cues=[(0.1, "quake.wav", 0.14), (1.9, "ding.wav", 0.3), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_PESO + 0.7, "stomp.wav", 0.45), (T_PESO + 1.2, "slide-down.wav", 0.3), (T_PESO + 3.4, "power-up.wav", 0.3), (T_CHUVA, "rain_short.wav", 0.3), (T_CHUVA + 3.0, "drip.wav", 0.3),
          (T_TRAVA + 1.9, "chains_fall.wav", 0.2), (T_TRAVA + 2.4, "ding.wav", 0.35), (T_CALOR + 0.6, "fire_roar.wav", 0.12), (T_CALOR + 1.6, "squeak.wav", 0.25), (T_ASK, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

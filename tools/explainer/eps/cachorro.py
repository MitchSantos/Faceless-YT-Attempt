"""CuboLab EP146: "Por que o cachorro inclina a cabeça?" (it is thinking about the word). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import Dog, arrow  # noqa: E402

END = 42.0
T_GUESS, T_TEST, T_RES, T_HEAD, T_SIDE, T_ASK, T_CARD = 4.2, 7.8, 13.2, 18.8, 26.0, 32.4, 36.8


def toy(kind, M):
    if kind == "bola":
        return join("toy", [ball("t0", (0, 0, 0), 0.16, mat("tball", (0.92, 0.30, 0.26), 0.5), 30), ring("t1", (0, 0, 0), 0.161, 0.018, M["white"], (0.4, 0.3, 0), 36)])
    if kind == "osso":
        b = mat("tbone", (0.98, 0.94, 0.82), 0.6)
        return join("toy", [box("t0", (0, 0, 0), (0.30, 0.09, 0.09), b, 0.03), *[ball("t1", (sx * 0.16, 0, sz * 0.045), 0.065, b, 18) for sx in (-1, 1) for sz in (-1, 1)]])
    y = mat("tduck", (0.99, 0.80, 0.20), 0.5)
    return join("toy", [blob("t0", (0, 0, 0), (0.17, 0.13, 0.11), y, 24), ball("t1", (0.10, 0, 0.13), 0.085, y, 20), prism("t2", [(0.17, 0.10), (0.27, 0.125), (0.17, 0.155)], 0.07, mat("tbeak", (0.95, 0.46, 0.14), 0.5), bevel=0.01), ball("t3", (0.13, -0.070, 0.155), 0.014, M["eye"], 10)])


def build(st):
    M = st.M
    O = {}
    # ---- in the living room
    st.set("sala", 5.8, 4.6, (0.78, 0.60, 0.42), (0.96, 0.78, 0.50))
    cyl("rug", (0.25, -0.35, 0.035), 1.25, 0.03, mat("rug", (0.26, 0.52, 0.56), 0.9), 60)
    cyl("rug2", (0.25, -0.35, 0.045), 0.98, 0.03, mat("rug2", (0.92, 0.86, 0.72), 0.9), 60)
    sf_ = mat("sofa", (0.36, 0.46, 0.66), 0.8)
    merge("sofa", [box("s0", (0.2, 1.45, 0.32), (2.8, 0.8, 0.46), sf_, 0.10), box("s1", (0.2, 1.78, 0.78), (2.8, 0.26, 0.90), sf_, 0.10), box("s2", (-1.25, 1.40, 0.52), (0.30, 0.86, 0.66), sf_, 0.10), box("s3", (1.65, 1.40, 0.52), (0.30, 0.86, 0.66), sf_, 0.10)])
    O["dog"] = Dog(M)
    O["you"] = Boneco(M, you=True, s=0.98)
    O["tq"] = [toy(k, M) for k in ("bola", "osso")]
    # ---- the test: a dog that knows names, a dog that does not
    st.set("teste", 5.8, 4.6, (0.72, 0.78, 0.62), (0.36, 0.60, 0.60))
    O["a"], O["b"] = Dog(M, (0.20, 0.21, 0.25), (0.13, 0.13, 0.16), (0.96, 0.95, 0.92), mat("cola", (0.98, 0.76, 0.22), 0.5), "bc"), Dog(M, (0.93, 0.80, 0.58), (0.78, 0.58, 0.34), (0.99, 0.95, 0.86), mat("colb", (0.86, 0.36, 0.30), 0.5), "lb")
    O["ta"] = [toy(k, M) for k in ("bola", "pato", "osso")]
    O["bub"] = join("bub", [blob("b0", (0, 0, 0), (0.50, 0.10, 0.30), M["white"], 32), prism("b1", [(-0.14, -0.22), (0.06, -0.26), (0.0, -0.48)], 0.08, M["white"], bevel=0.02)])
    O["bt"] = toy("pato", M)
    # ---- the numbers
    st.set("conta", 5.8, 4.6, (0.80, 0.72, 0.58), (0.30, 0.44, 0.52))
    O["bars"] = [box("ba", (0, 0, 0.5), (0.56, 0.50, 1.0), mat(n, c, 0.5), 0.03) for n, c in (("bar1", (0.98, 0.76, 0.22)), ("bar2", (0.86, 0.36, 0.30)))]
    O["c"], O["d"] = Dog(M, (0.20, 0.21, 0.25), (0.13, 0.13, 0.16), (0.96, 0.95, 0.92), mat("cola", (0.98, 0.76, 0.22), 0.5), "bc"), Dog(M, (0.93, 0.80, 0.58), (0.78, 0.58, 0.34), (0.99, 0.95, 0.86), mat("colb", (0.86, 0.36, 0.30), 0.5), "lb")
    # ---- inside the head
    st.set("cabeca", 5.8, 4.6, (0.80, 0.64, 0.46), (0.22, 0.30, 0.44))
    O["big"] = Dog(M)
    O["dots"] = [ball("dt", (0, 0, 0), r, M["white"], 18) for r in (0.05, 0.08)]
    O["bal"] = blob("bal", (0, 0, 0), (0.92, 0.10, 0.50), M["white"], 40)
    O["th"] = [toy(k, M) for k in ("osso", "bola", "pato")]
    O["ok"] = join("ok", [tube("k0", [(-0.13, 0, 0.0), (-0.03, 0, -0.10), (0.16, 0, 0.13)], 0.034, mat("good", (0.12, 0.66, 0.44), 0.4))])
    O["no"] = [join("no", [box("x0", (0, 0, 0), (0.44, 0.03, 0.045), mat("bad", (0.88, 0.16, 0.12), 0.4), 0.008)]) for _ in range(2)]
    # ---- every dog has its side
    st.set("lado", 5.8, 4.6, (0.72, 0.78, 0.62), (0.96, 0.70, 0.46))
    O["three"] = [Dog(M, *q) for q in (((0.80, 0.56, 0.30), (0.46, 0.28, 0.16), (0.96, 0.90, 0.78), None, ""), ((0.20, 0.21, 0.25), (0.13, 0.13, 0.16), (0.96, 0.95, 0.92), mat("cola", (0.98, 0.76, 0.22), 0.5), "bc"), ((0.93, 0.80, 0.58), (0.78, 0.58, 0.34), (0.99, 0.95, 0.86), mat("colb", (0.86, 0.36, 0.30), 0.5), "lb"))]
    O["ar"] = [arrow("ar", mat("gold", (1.0, 0.78, 0.18), 0.4, emit=(1, 0.7, 0.1), strength=0.25), 0.46, 0.10) for _ in range(3)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "sala":
        y = t - T_ASK
        c = t if y < 0 else y
        k = smooth((c - 1.5) / 0.35)
        if y > 0:                                               # one side, then the other
            k = smooth((c - 0.8) / 0.3) - 2 * smooth((c - 2.0) / 0.4) + 2 * smooth((c - 3.2) / 0.4)
        elif t > T_GUESS:
            k = 1 - 2 * smooth((t - T_GUESS - 1.6) / 0.4)
        O["dog"].set((0.42, -0.55, 0.05), -0.25, 1.32, tilt=0.42 * k, t=t, wag=1.0, ears=0.35 * abs(k), look=(-0.12, 0))
        O["you"].set((-0.88, -0.25, 0.03), 0.95 if y < 0 else 0.35, armR=(1.15 + 0.12 * S(t * 7), 0.0) if c < 3.0 else (0.2, 0.1), armL=(0.2, 0.1), look=(0.0, -0.12), mouth="o" if c < 1.5 else "laugh", t=t, arrow=True)
        for o in O["tq"]:
            put(o, None, None, 0.0)
        return {"pts": {"d": (0.42, -0.9, 1.98)}, "g": t - T_GUESS, "y": y}
    if w == "teste":
        a = t - T_TEST
        k = smooth((a - 2.2) / 0.35)
        O["a"].set((-0.68, -0.05, 0.03), 0.10, 1.02, tilt=-0.42 * k, t=t, ears=0.35 * k)
        O["b"].set((0.68, -0.05, 0.03), -0.10, 1.02, tilt=0.03 * S(t), t=t + 0.4, tongue=True)
        for i, o in enumerate(O["ta"]):
            put(o, (-0.52 + 0.52 * i, -1.25, (0.20, 0.148, 0.148)[i]), (0, 0, 0.3 * i), pop(a, 0.2 + 0.15 * i, 0.3) * 1.05)
        b = pop(a, 1.2, 0.35)
        put(O["bub"], (0.0, 0.35, 2.05), None, max(1e-4, b) * 1.12)
        put(O["bt"], (-0.02, 0.18, 2.03), None, max(1e-4, b) * 1.25)
        return {"pts": {"a": (-0.68, -0.4, 1.46), "b": (0.68, -0.4, 1.46)}, "a": a}
    if w == "conta":
        a = t - T_RES
        h = (0.43 * 2.1, 0.02 * 2.1)
        for i, o in enumerate(O["bars"]):
            u = smooth((a - 0.4 - 1.4 * i) / 0.9)
            put(o, ((-0.68, 0.68)[i], 0.10, 0.05 + h[i] * u / 2), None, (1, 1, max(0.001, h[i] * u)))
        z0, z1 = (0.05 + h[i] * smooth((a - 0.4 - 1.4 * i) / 0.9) for i in (0, 1))
        O["c"].set((-0.68, 0.10, z0), 0.0, 0.86, tilt=-0.42 * smooth((a - 0.7) / 0.3), t=t, ears=0.3)
        O["d"].set((0.68, 0.10, z1), 0.0, 0.86, tilt=0.0, t=t + 0.5, tongue=True)
        return {"pts": {"a": (-0.68, -0.6, 0.42), "b": (0.68, -0.6, 0.30)}, "a": a}
    if w == "cabeca":
        a = t - T_HEAD
        k = smooth((a - 1.2) / 0.4)
        O["big"].set((0.0, -0.15, 0.03), 0.0, 1.45, tilt=0.38 * k, t=t, ears=0.35 * k, wag=1.2)
        for i, o in enumerate(O["dots"]):
            put(o, (0.44 + 0.02 * i, -0.2, 1.78 + 0.12 * i), None, pop(a, 1.3 + 0.12 * i, 0.25))
        b = max(1e-4, pop(a, 1.55, 0.35))
        put(O["bal"], (0.0, 0.0, 2.34), None, b)
        for i, o in enumerate(O["th"]):
            on = pop(a, 1.9 + 0.35 * i, 0.3)
            big = 1 + 0.30 * smooth((a - 4.4) / 0.4) if i == 2 else 1 - 0.25 * smooth((a - 4.4) / 0.4)
            put(o, (-0.52 + 0.52 * i, -0.16, 2.34), None, on * big * 0.98)
        put(O["ok"], (0.70, -0.30, 2.02), None, max(1e-4, pop(a, 4.6, 0.3)))
        for i, o in enumerate(O["no"]):
            put(o, (-0.52 + 0.52 * i, -0.36, 2.34), (0, -0.7, 0), max(1e-4, pop(a, 3.6 + 0.35 * i, 0.25)))
        return {"pts": {}, "a": a}
    if w == "lado":
        a = t - T_SIDE
        sd = (1, -1, -1)
        for i, d in enumerate(O["three"]):
            k = smooth((a - 0.6 - 0.8 * i) / 0.3) * (1 - 0.9 * max(0.0, S((a - 3.2) * 2.4)) if a > 3.2 else 1)
            d.set((-0.88 + 0.88 * i, 0.0 + 0.10 * (i % 2), 0.03), 0.0, 1.06, tilt=0.44 * sd[i] * k, t=t + i, ears=0.3 * k)
            put(O["ar"][i], (-0.88 + 0.88 * i - 0.23 * sd[i], -0.15, 1.58), (0, 0 if sd[i] > 0 else PI, 0), max(1e-4, pop(a, 0.8 + 0.8 * i, 0.3)))
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "sala":
        if row["y"] > 0:
            return ("E O SEU?", None, GOLD, INK)
        return ("CADÊ A BOLINHA?", None, CREAM, INK, 60) if row["g"] < 0 else (["PRA FICAR FOFO?", "PRA OUVIR MELHOR?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 56)
    if w == "teste":
        return ("CADÊ O PATO?", None, GOLD, INK, 64)
    if w == "conta":
        return ("43% × 2%", "DAS VEZES, INCLINOU", GOLD, INK) if row["a"] > 2.6 else ("43%", "DAS VEZES, INCLINOU", GOLD, INK) if row["a"] > 0.8 else ("CONTANDO…", None, CREAM, INK)
    if w == "cabeca":
        return ("PENSANDO…", None, CREAM, INK) if row["a"] < 4.6 else ("AH, O PATO!", None, TEAL, CREAM)
    return ("CADA UM TEM O SEU LADO", None, GOLD, INK, 50)


EP = dict(
    end=END, title=("POR QUE O CACHORRO", "INCLINA A CABEÇA?"), counter=counter, fstop=3.4,
    shots=[(0, "sala", (-0.10, 0, 1.12), 4.7, -5, 7), (T_GUESS, "sala", (-0.04, 0, 1.12), 4.4, 2, 7), (T_TEST, "sala", (-0.02, 0, 1.13), 4.15, 4, 7), (T_TEST, "teste", (0, 0, 1.18), 4.7, -4, 7, "cut"), (T_RES, "teste", (0, 0, 1.18), 4.5, 3, 7), (T_RES, "conta", (0, 0, 1.18), 4.7, -3, 6, "cut"), (T_HEAD, "conta", (0, 0, 1.18), 4.4, 4, 6), (T_HEAD, "cabeca", (0, 0, 1.55), 4.9, -3, 5, "cut"), (T_SIDE, "cabeca", (0, 0, 1.58), 4.8, 3, 5),
           (T_SIDE, "lado", (0, 0, 0.95), 4.9, -3, 7, "cut"), (T_ASK, "lado", (0, 0, 0.95), 4.7, 3, 7), (T_ASK, "sala", (-0.05, 0, 1.12), 4.6, 4, 7, "cut"), (T_CARD - 0.1, "sala", (-0.05, 0, 1.12), 4.5, -3, 7), (T_CARD + 1.2, "sala", (0, 0, 0.70), 7.4, -3, 8)],
    caps=[(0.0, "“CADÊ A BOLINHA?”"), (1.6, "E ELE FAZ ISSO", GOLD, INK), (T_GUESS, "POR QUÊ?"), (T_TEST, "TESTE: 40 CACHORROS, UM NOME"), (T_TEST + 2.2, "UNS SABEM O NOME DO BRINQUEDO", GOLD, INK), (T_TEST + 3.9, "OUTROS NEM IMAGINAM"), (T_RES, "QUEM SABIA INCLINOU 43% DAS VEZES", GOLD, INK), (T_RES + 1.9, "OS OUTROS, SÓ 2%", RED, CREAM), (T_RES + 3.6, "20 VEZES MENOS!"), (T_HEAD, "A IDEIA MAIS ACEITA:"), (T_HEAD + 1.5, "ELE PROCURA A PALAVRA NA MEMÓRIA", GOLD, INK), (T_HEAD + 4.4, "ACHOU!", TEAL, CREAM), (T_HEAD + 5.6, "INCLINAR É PRESTAR ATENÇÃO"), (T_SIDE, "E CADA CACHORRO TEM UM LADO"), (T_SIDE + 1.8, "UNS SEMPRE PRA LÁ, OUTROS PRA CÁ", GOLD, INK), (T_SIDE + 3.8, "QUASE COMO DESTRO E CANHOTO"), (T_ASK, "FALE UMA PALAVRA QUE ELE CONHECE"), (T_ASK + 1.9, "ELE INCLINA PRA QUE LADO?", GOLD, INK)],
    tags=[(T_TEST + 2.3, T_RES, "a", "SABE O NOME", GOLD, INK, 0, 30), (T_TEST + 3.9, T_RES, "b", "NÃO SABE", RED, CREAM, 0, 30), (T_RES + 1.0, T_HEAD, "a", "43%", GOLD, INK, 0, 40), (T_RES + 2.2, T_HEAD, "b", "2%", RED, CREAM, 0, 40)],
    card=(T_CARD, [(GOLD, "43% × 2%", "quem conhecia a palavra inclinou mais"), (TEAL, "ELE ESTÁ PENSANDO", "a ideia mais aceita: busca na memória"), (RED, "CADA UM TEM SEU LADO", "teste de 2021, com 40 cachorros")], "PRÓXIMO: COMO O ZÍPER CONSEGUE FECHAR?"),
    cues=[(0.1, "squeak.wav", 0.35), (1.6, "boing.wav", 0.4), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.8, "boing.wav", 0.3), (T_TEST + 0.2, "puff.wav", 0.25), (T_TEST + 1.2, "squeak.wav", 0.35), (T_TEST + 2.2, "ding.wav", 0.35), (T_RES + 0.4, "slide-down.wav", 0.2), (T_RES + 1.2, "ding.wav", 0.35), (T_RES + 2.0, "clonk.wav", 0.35), (T_HEAD + 1.5, "puff.wav", 0.3), (T_HEAD + 1.9, "clink.wav", 0.3), (T_HEAD + 2.3, "clink.wav", 0.3), (T_HEAD + 2.6, "clink.wav", 0.3), (T_HEAD + 3.6, "clonk.wav", 0.2), (T_HEAD + 4.0, "clonk.wav", 0.2), (T_HEAD + 4.5, "ding.wav", 0.5), (T_SIDE + 0.7, "boing.wav", 0.25), (T_SIDE + 1.5, "boing.wav", 0.25), (T_SIDE + 2.3, "boing.wav", 0.25), (T_ASK, "squeak.wav", 0.3), (T_ASK + 0.8, "boing.wav", 0.3), (T_ASK + 1.9, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP184: "Por que os anos passam mais rápido?" (fewer first times). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_PIZZA, T_LENTO, T_ROTINA, T_ESTICA, T_ASK, T_CARD = 4.2, 7.8, 13.8, 20.2, 26.2, 32.4, 36.8


def wedge(name, m, r, a0, a1, d=0.10, n=30):
    """A slice of a round cake standing up; angles from the top, clockwise."""
    P = [(0.0, 0.0)] + [(r * math.sin(a0 + (a1 - a0) * k / n), r * math.cos(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    return prism(name, P, d, m, (0, 0, 0), 0.006)


def sheet(M, name, word, col):
    """One month of a wall calendar."""
    q = [box("c0", (0, 0, 0), (0.62, 0.02, 0.66), mat("paperb", (0.90, 0.88, 0.82), 0.95), 0.0), box("c1", (0, -0.006, 0.24), (0.62, 0.02, 0.18), mat(col[0], col[1], 0.7), 0.0)]
    for i in range(20):
        q.append(box("c2", (-0.23 + 0.115 * (i % 5), -0.012, 0.09 - 0.115 * (i // 5)), (0.07, 0.01, 0.07), mat("cday", (0.62, 0.66, 0.70), 0.9), 0.0))
    w = text(word, (0, -0.022, 0.20), 0.115, M["white"])
    e = empty(name)
    for o in q + [w]:
        o.parent = e
    return e


def photo(M, name, i):
    """A little picture card: beach, bike, snow, music, cat, cake."""
    e = empty(name)
    bg = ((0.52, 0.80, 0.92), (0.60, 0.80, 0.50), (0.58, 0.68, 0.86), (0.90, 0.62, 0.74), (0.98, 0.80, 0.46), (0.62, 0.84, 0.80))[i % 6]
    q = [box("p0", (0, 0, 0), (0.44, 0.02, 0.44), M["white"], 0.01), box("p1", (0, -0.008, 0.02), (0.37, 0.02, 0.33), mat("pb%d" % (i % 6), bg, 0.8), 0.0)]
    a, b = mat("pg", (1.0, 0.74, 0.14), 0.6), mat("pr", (0.88, 0.22, 0.20), 0.6)
    k = i % 6
    if k == 0:
        q += [cyl("p2", (0.09, -0.024, 0.10), 0.05, 0.012, a, 20, (PI / 2, 0, 0)), box("p3", (0, -0.022, -0.09), (0.36, 0.012, 0.10), mat("psand", (0.92, 0.76, 0.46), 0.9), 0.0)]
    elif k == 1:
        q += [ring("p2", (s * 0.09, -0.024, -0.05), 0.06, 0.016, M["dark"], (PI / 2, 0, 0), 24) for s in (-1, 1)] + [tube("p3", [(-0.09, -0.024, -0.05), (0.0, -0.024, 0.06), (0.09, -0.024, -0.05)], 0.010, b)]
    elif k == 2:
        q += [cyl("p2", (0, -0.024, -0.05), 0.075, 0.012, M["white"], 24, (PI / 2, 0, 0)), cyl("p3", (0, -0.024, 0.07), 0.05, 0.012, M["white"], 24, (PI / 2, 0, 0)), box("p4", (0, -0.028, 0.115), (0.08, 0.012, 0.04), M["dark"], 0.0)]
    elif k == 3:
        q += [cyl("p2", (-0.04, -0.024, -0.05), 0.035, 0.012, M["dark"], 20, (PI / 2, 0, 0)), box("p3", (-0.01, -0.024, 0.03), (0.014, 0.012, 0.17), M["dark"], 0.0), box("p4", (0.03, -0.024, 0.10), (0.08, 0.012, 0.03), M["dark"], 0.0)]
    elif k == 4:
        q += [cyl("p2", (0, -0.024, 0.0), 0.085, 0.012, M["hair"][1], 24, (PI / 2, 0, 0))] + [prism("p3", [(s * 0.02, 0.06), (s * 0.085, 0.03), (s * 0.075, 0.125)], 0.012, M["hair"][1], (0, -0.024, 0)) for s in (-1, 1)]
    else:
        q += [box("p2", (0, -0.024, -0.06), (0.20, 0.012, 0.10), b, 0.0), box("p3", (0, -0.026, 0.01), (0.20, 0.012, 0.04), M["white"], 0.0), box("p4", (0, -0.026, 0.07), (0.02, 0.012, 0.08), a, 0.0)]
    for o in q:
        o.parent = e
    return e


def build(st):
    M = st.M
    O = {}
    go, te, re = mat("goldg", (1.0, 0.74, 0.12), 0.5), mat("tealk", (0.10, 0.62, 0.60), 0.6), mat("redk", (0.88, 0.16, 0.14), 0.5)
    # ---- the calendar that flies away
    st.set("sala", 6.0, 4.8, (0.80, 0.68, 0.52), (0.60, 0.76, 0.84))
    mm = "JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ".split()
    cc = [("mr", (0.86, 0.24, 0.20)), ("mt", (0.10, 0.60, 0.58)), ("my", (0.94, 0.62, 0.14)), ("mb", (0.24, 0.40, 0.72))]
    O["mo"] = [sheet(M, "mo%d" % i, w, cc[i % 4]) for i, w in enumerate(mm)]
    O["you"] = Boneco(M, you=True, s=1.05)
    # ---- one year next to a whole life
    st.set("fatia", 6.0, 4.8, (0.80, 0.68, 0.52), (0.42, 0.44, 0.64))
    O["w5"] = [wedge("w5", (go if i == 4 else mat("cakea", (0.86, 0.84, 0.90), 0.8) if i % 2 else mat("cakeb", (0.74, 0.74, 0.84), 0.8)), 0.44, 2 * PI * i / 5 + 0.02, 2 * PI * (i + 1) / 5 - 0.02) for i in range(5)]
    O["w50"] = [wedge("w50", (go if i == 49 else mat("cakea", (0.86, 0.84, 0.90), 0.8) if i % 2 else mat("cakeb", (0.74, 0.74, 0.84), 0.8)), 0.44, 2 * PI * i / 50, 2 * PI * (i + 1) / 50, 0.10, 3) for i in range(50)]
    O["k5"] = Boneco(M, shirt=1, skin=2, hair=0, s=0.56)
    O["k50"] = Boneco(M, shirt=3, skin=2, hair=mat("greyh", (0.62, 0.62, 0.64), 0.9), s=0.92)
    # ---- a year full of firsts, a year full of the same
    st.set("album", 6.0, 4.8, (0.80, 0.68, 0.52), (0.94, 0.74, 0.50))
    for i in range(2):
        z = 1.62 - 0.86 * i
        box("sh", (0.10, 0.35, z - 0.30), (2.0, 0.30, 0.05), mat("wood", (0.60, 0.42, 0.27), 0.8), 0.01)
    O["ph"] = [photo(M, "ph%d" % i, i) for i in range(12)]
    O["bz"] = [box("bz", (0, 0, 0), (0.30, 0.03, 0.34), mat("day", (0.60, 0.62, 0.66), 0.9), 0.01) for _ in range(6)]
    # ---- stretch the year
    st.set("estica", 6.0, 4.8, (0.80, 0.68, 0.52), (0.46, 0.68, 0.58))
    O["band"] = box("band", (0, 0.1, 0.55), (1.0, 0.24, 0.20), go, 0.03)
    O["p5"] = [photo(M, "pe%d" % i, i) for i in range(5)]
    O["b5"] = [Boneco(M, you=True, s=0.95), Boneco(M, shirt=1, skin=3, hair=1, s=0.90)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "sala":
        y = t - T_ASK
        q = t if y < 0 else y * 0.8 + 0.4
        for i, e in enumerate(O["mo"]):
            t0 = 0.45 + 0.30 * i
            v = q - t0
            if v < 0 or i == 11:
                m = T((-0.52, 0.42 + 0.03 * i, 1.55))
            else:                                               # torn off by the wind
                u = min(1.0, v / 1.4)
                sw = 1 if i % 2 else -1
                m = T((-0.52 + 2.6 * u ** 1.3 * (0.8 + 0.1 * (i % 3)), 0.20 - 0.55 * u, 1.55 + 0.35 * S(PI * u) * sw + 0.35 * u - 0.25 * (i % 3) * u)) @ R(1.6 * u * sw, 4, "Y") @ R(1.2 * u, 4, "Z") @ cena.Matrix.Scale(1.0 if u < 1 else 1e-3, 4)
            e.matrix_basis = m
        O["you"].set((0.46, -0.10, 0.03), 0.10, armL=(0.3, 0.35), armR=(0.3, 0.35), look=(-0.35 + 0.5 * abs(S(q * 1.7)), 0.12), mouth="o" if y < 0 else "smile", brow=0.9, t=t, arrow=True)
        n = max(0, min(11, int((q - 0.45) / 0.30) + 1)) if q > 0.45 else 0
        return {"pts": {}, "g": t - T_GUESS, "y": y, "n": n}
    if w == "fatia":
        a = t - T_PIZZA
        k = smooth((a - 2.6) / 0.6)
        out = smooth((a - 1.0) / 0.5)
        for i, o in enumerate(O["w5"]):
            m = 2 * PI * (i + 0.5) / 5
            d = 0.13 * out if i == 4 else 0.0
            put(o, (-0.58 + d * S(m), 0.2, 1.58 + d * C(m)), None, pop(a, 0.05, 0.35))
        for i, o in enumerate(O["w50"]):
            m = 2 * PI * (i + 0.5) / 50
            d = 0.13 * k if i == 49 else 0.0
            put(o, (0.58 + d * S(m), 0.2, 1.58 + d * C(m)), None, pop(a, 2.0, 0.35))
        O["k5"].set((-0.58, -0.05, 0.03), 0.0, armL=(0.2, 0.2), armR=(2.6, 0.2) if a > 0.9 else (0.2, 0.2), look=(0, 0.25), mouth="laugh", brow=0.7, t=t, arrow=False)
        O["k50"].set((0.58, -0.05, 0.03), 0.0, armL=(0.2, 0.2), armR=(0.2, 0.2), look=(0.0, 0.25 * k), mouth="o" if a > 2.6 else "smile", brow=0.7 * k, t=t + 2, arrow=False)
        return {"pts": {"a": (-0.58, -0.4, 0.86), "b": (0.58, -0.4, 1.10)}, "a": a}
    if w == "album":
        a = t - T_LENTO
        b = t - T_ROTINA
        for i, e in enumerate(O["ph"]):
            j = i if i < 6 else i - 6
            q = pop(a, 0.4 + 0.35 * j, 0.3) if i < 5 else 0.0
            e.matrix_basis = T((-0.72 + 0.42 * j, 0.20, 1.565 + 0.0)) @ R(0.05 * (1 if j % 2 else -1), 4, "Y") @ cena.Matrix.Scale(max(1e-3, q * 0.92), 4)
        fold_ = smooth((b - 2.0) / 0.8) if b > 0 else 0.0
        for i, o in enumerate(O["bz"]):
            x = -0.70 + 0.32 * i
            put(o, (lerp(x, -0.70 + 0.035 * i, fold_), 0.20 + 0.012 * i * fold_, 0.625), None, pop(b, 0.3 + 0.22 * i, 0.3) if b > 0 else 0.0)
        return {"pts": {"u": (0.10, -0.4, 1.20), "d": (0.10, -0.4, 0.34)}, "a": a, "b": b, "f": fold_}
    if w == "estica":
        a = t - T_ESTICA
        k = smooth((a - 0.8) / 2.4)
        k += 0.02 * S(t * 7) * (0 < k < 1)
        L = lerp(0.42, 1.36, k)
        put(O["band"], (0, -0.02, 0.62), None, (L, 1, lerp(1.35, 0.85, k)))
        for i, (b, s) in enumerate(zip(O["b5"], (-1, 1))):
            b.set((s * (L / 2 + 0.26), 0.12, 0.03), s * 0.35, armL=(1.35, 0.05), armR=(1.35, 0.05), lean=0.0, side=0.16 * (1 if s > 0 else -1) * (0 < k < 1), mouth="laugh" if a > 3.0 else "flat", brow=0.6 if a > 3.0 else -0.4, t=t, arrow=False)
        for i, e in enumerate(O["p5"]):
            q = pop(a, 1.3 + 0.38 * i, 0.3)
            e.matrix_basis = T(((i - 2) * 0.27 * lerp(0.4, 1.0, k), -0.05, 1.42 + 0.22 * (i % 2) + 0.03 * S(t * 2 + i))) @ cena.Matrix.Scale(max(1e-3, q * 0.72), 4)
        return {"pts": {"m": (0, -0.4, 0.62)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "sala":
        if row["y"] > 0:
            return ("VOOU OU DEMOROU?", None, GOLD, INK, 60)
        if row["g"] > 0:
            return (["O RELÓGIO ACELEROU?", "A TERRA GIRA MAIS?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 54)
        return ("JÁ É " + "JANEIRO FEVEREIRO MARÇO ABRIL MAIO JUNHO JULHO AGOSTO SETEMBRO OUTUBRO NOVEMBRO DEZEMBRO".split()[row["n"]] + "?!", None, CREAM, INK, 56)
    if w == "fatia":
        return ("1 ANO, AOS 5 DE IDADE", None, GOLD, INK, 52) if row["a"] < 2.0 else ("1 ANO, AOS 50", None, GOLD, INK, 62)
    if w == "album":
        if row["b"] < 0.1:
            return ("ANO CHEIO DE NOVIDADE", None, TEAL, CREAM, 52)
        return ("ANO SEMPRE IGUAL", None, CREAM, INK, 58) if row["f"] < 0.4 else ("A MEMÓRIA GUARDA POUCO", None, RED, CREAM, 50)
    return ("COISA NOVA ESTICA O ANO", None, GOLD, INK, 50)


EP = dict(
    end=END, title=("POR QUE OS ANOS", "PASSAM MAIS RÁPIDO?"), counter=counter, fstop=4.0,
    shots=[(0, "sala", (0, 0, 1.18), 4.0, -4, 6), (T_GUESS, "sala", (0, 0, 1.18), 3.8, 4, 6), (T_PIZZA, "sala", (0, 0, 1.18), 3.7, 2, 6), (T_PIZZA, "fatia", (0, 0, 1.18), 4.2, -3, 5, "cut"), (T_LENTO, "fatia", (0, 0, 1.18), 4.0, 3, 5), (T_LENTO, "album", (0, 0, 1.14), 4.0, -3, 5, "cut"), (T_ROTINA, "album", (0, 0, 1.12), 3.9, 1, 5), (T_ESTICA, "album", (0, 0, 1.10), 3.8, 3, 5),
           (T_ESTICA, "estica", (0, 0, 1.12), 4.0, -4, 6, "cut"), (T_ASK, "estica", (0, 0, 1.10), 4.2, 3, 6), (T_ASK, "sala", (0, 0, 1.18), 3.9, 4, 6, "cut"), (T_CARD - 0.1, "sala", (0, 0, 1.18), 3.8, -3, 6), (T_CARD + 1.2, "sala", (0, 0, 0.80), 7.2, -3, 6)],
    caps=[(0.0, "PISCOU, ACABOU O ANO"), (2.2, "ANTES DEMORAVA TANTO…", GOLD, INK), (T_GUESS, "O QUE MUDOU?"), (T_PIZZA, "IDEIA 1: A FATIA"), (T_PIZZA + 1.0, "UM QUINTO DA VIDA INTEIRA!", GOLD, INK), (T_PIZZA + 2.6, "SÓ UMA LASQUINHA", TEAL, CREAM), (T_LENTO, "IDEIA 2: A MEMÓRIA"), (T_LENTO + 2.8, "TUDO É PRIMEIRA VEZ", GOLD, INK), (T_ROTINA, "DEPOIS VEM A ROTINA"), (T_ROTINA + 2.4, "E O ANO PARECE CURTINHO", GOLD, INK),
          (T_ESTICA, "ENTÃO DÁ PRA ESTICAR?"), (T_ESTICA + 3.0, "NINGUÉM BATEU O MARTELO AINDA", GOLD, INK), (T_ASK, "E O SEU ÚLTIMO ANO?")],
    tags=[(T_PIZZA + 0.5, T_LENTO, "a", "5 ANOS", CREAM, INK, 0, 28), (T_PIZZA + 2.3, T_LENTO, "b", "50 ANOS", CREAM, INK, 0, 28), (T_LENTO + 0.4, T_ESTICA, "u", "NOVIDADES", TEAL, CREAM, 0, 26), (T_ROTINA + 0.3, T_ESTICA, "d", "ROTINA", CREAM, INK, 0, 26), (T_ESTICA + 0.4, T_ASK, "m", "1 ANO", CREAM, INK, 0, 28)],
    card=(T_CARD, [(GOLD, "A FATIA DIMINUI", "cada ano pesa menos na vida"), (TEAL, "NOVIDADE ENCHE A MEMÓRIA", "e o ano parece comprido"), (RED, "ROTINA ENCOLHE", "ainda estão estudando")], "PRÓXIMO: POR QUE A NEVE DEIXA TUDO EM SILÊNCIO?"),
    cues=[(0.5 + 0.6 * i, "zip-up.wav", 0.12) for i in range(6)] + [(T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_PIZZA + 1.0, "ding.wav", 0.35), (T_PIZZA + 2.0, "boing.wav", 0.2), (T_PIZZA + 2.7, "squeak.wav", 0.3)] + [(T_LENTO + 0.4 + 0.35 * i, "clink.wav", 0.25) for i in range(5)] + [(T_LENTO + 2.8, "ding.wav", 0.3), (T_ROTINA + 0.4, "clonk.wav", 0.2), (T_ROTINA + 1.0, "clonk.wav", 0.2), (T_ROTINA + 2.1, "slide-down.wav", 0.25),
          (T_ESTICA + 0.9, "power-up.wav", 0.25), (T_ESTICA + 3.0, "ding.wav", 0.3), (T_ASK, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

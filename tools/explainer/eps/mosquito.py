"""CuboLab EP104: "Sangue doce existe?" (it is the smell of the skin). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_MYTH, T_SKIN, T_TEST, T_CUP, T_HUND, T_YEARS, T_DUEL, T_CARD = 4.0, 8.6, 13.6, 18.0, 23.6, 28.4, 31.8, 36.8


class Mosca:
    """A mosquito, about one unit long, facing -y."""

    def __init__(self, M, n=""):
        d, g = mat("mqd", (0.22, 0.20, 0.26), 0.45), mat("mqg", (0.62, 0.56, 0.62), 0.5)
        self.root = empty("mq" + n)
        self.body = q = [blob("ab", (0, 0.36, -0.06), (0.095, 0.34, 0.095), g, 24), ball("th", (0, 0.0, 0.05), 0.155, d, 24), ball("hd", (0, -0.20, 0.0), 0.115, d, 24)]
        q += [ring("st", (0, 0.24 + 0.13 * k, -0.045 - 0.008 * k), 0.094 - 0.012 * k, 0.012, d, (PI / 2, 0, 0), 24) for k in range(3)]
        for s in (-1, 1):
            q += [ball("ey", (s * 0.075, -0.27, 0.035), 0.066, M["eye"], 18), ball("pu", (s * 0.080, -0.325, 0.035), 0.030, d, 12)]
            q.append(tube("an", bez([(s * 0.05, -0.28, 0.09), (s * 0.12, -0.40, 0.17), (s * 0.17, -0.52, 0.14)], 8), 0.010, d))
            for k, y in enumerate((-0.07, 0.02, 0.11)):
                q.append(tube("lg", bez([(s * 0.09, y, -0.02), (s * 0.36, y + (k - 1) * 0.16, 0.20), (s * 0.48, y + (k - 1) * 0.28, -0.40)], 12), 0.013, d))
        q.append(tube("pr", [(0, -0.30, -0.04), (0, -0.66, -0.20)], 0.014, d))
        for o in q:
            o.parent = self.root
        self.w = []
        for s in (-1, 1):
            e = empty("wp", (s * 0.07, 0.03, 0.17), self.root)
            o = blob("wg", (0, 0, 0), (0.34, 0.115, 0.008), glass("mqw", (0.86, 0.94, 1.0), 0.45), 24)
            o.parent, o.location, o.rotation_euler = e, (s * 0.30, 0.10, 0), (0, 0, s * 0.35)
            self.w.append(e)

    def set(self, p, face=0.0, s=1.0, t=0.0, pitch=0.0, still=False):
        put(self.root, p, (pitch, 0, face), s)
        for i, e in enumerate(self.w):
            e.rotation_euler = (0, (1 if i else -1) * (0.15 if still else -0.25 + 0.75 * math.sin(t * 61 + i * 0)), 0)


def small(name, up):
    """The same mosquito in one piece for the cloud of a hundred: thicker legs, wings up or down."""
    S, C = math.sin, math.cos
    d, g, w = mat("mqd", (0.22, 0.20, 0.26), 0.45), mat("mqg", (0.62, 0.56, 0.62), 0.5), mat("mqs", (0.86, 0.92, 1.0), 0.4)
    k = 0.30
    q = [blob("q0", (0, 0.36 * k, -0.06 * k), (0.105 * k, 0.34 * k, 0.105 * k), g, 12), ball("q1", (0, 0, 0.05 * k), 0.165 * k, d, 12), ball("q2", (0, -0.20 * k, 0), 0.125 * k, d, 12)]
    q.append(tube("q3", [(0, -0.28 * k, -0.04 * k), (0, -0.66 * k, -0.22 * k)], 0.022 * k, d))
    for s in (-1, 1):
        q.append(ball("q4", (s * 0.075 * k, -0.28 * k, 0.04 * k), 0.055 * k, mat("mqe", (0.95, 0.95, 0.95), 0.3), 10))
        for j, y in enumerate((-0.07, 0.02, 0.11)):
            q.append(tube("q5", [(s * 0.09 * k, y * k, 0), (s * 0.34 * k, (y + (j - 1) * 0.16) * k, 0.17 * k), (s * 0.46 * k, (y + (j - 1) * 0.28) * k, -0.38 * k)], 0.020 * k, d))
        a = 0.95 if up else 0.10
        o = blob("q6", (0, 0, 0), (0.34 * k, 0.125 * k, 0.012 * k), w, 12)
        o.location, o.rotation_euler = (s * (0.07 + 0.30 * C(a)) * k, 0.12 * k, (0.17 + 0.30 * S(a)) * k), (0, -s * a, s * 0.30)
        q.append(o)
    return merge(name, q)


def stocking(name, m, m2):
    """An empty nylon stocking standing up like a sleeve."""
    q = [lathe("sk", [(0.0, 0.0), (0.10, 0.01), (0.19, 0.08), (0.21, 0.30), (0.19, 0.62), (0.235, 0.98), (0.21, 0.98), (0.0, 0.94)], m, seg=36)]
    q += [ring("sb", (0, 0, z), r, 0.022, m2, seg=36) for z, r in ((0.98, 0.225), (0.90, 0.222))]
    return join(name, q)


def build(st):
    M = st.M
    O = {}
    # ---- a summer night on the bench: they all go for you
    st.set("noite", 5.8, 4.6, (0.30, 0.44, 0.36), (0.18, 0.24, 0.46), light=0.92)
    wd = mat("bench", (0.62, 0.38, 0.22), 0.5)
    box("bs", (0, 0.42, 0.50), (2.7, 0.52, 0.10), wd, 0.03)
    box("bk", (0, 0.66, 0.92), (2.7, 0.08, 0.26), wd, 0.03)
    for x in (-1.1, 1.1):
        box("bl", (x, 0.44, 0.24), (0.12, 0.46, 0.44), M["dark"], 0.02)
    O["you"], O["fr"] = Boneco(M, you=True, s=1.5), Boneco(M, shirt=1, skin=3, hair=2, s=1.5, long_hair=True)
    O["mq"] = [Mosca(M, str(i)) for i in range(7)]
    red = mat("bump", (0.94, 0.30, 0.24), 0.5)
    O["bump"] = [blob("bp", (0, 0, 0), (0.035, 0.018, 0.035), red, 14) for _ in range(4)]
    # ---- blood in a bottle, with a spoon of sugar?
    st.set("mito", 5.6, 4.4, (0.86, 0.76, 0.60), (0.78, 0.38, 0.34))
    lathe("jr", [(0.0, 0.0), (0.44, 0.0), (0.50, 0.08), (0.50, 1.10), (0.36, 1.32), (0.36, 1.50), (0.32, 1.50), (0.32, 1.30), (0.45, 1.06), (0.45, 0.06), (0.0, 0.06)], glass("jar", (0.94, 0.98, 1.0), 0.20), (-0.55, 0, 0.03), 56)
    lathe("bl", [(0.0, 0.0), (0.44, 0.0), (0.44, 0.86), (0.0, 0.86)], mat("blood", (0.78, 0.10, 0.12), 0.25), (-0.55, 0, 0.10), 48)
    O["cube"] = [box("sg", (0, 0, 0), (0.24, 0.24, 0.24), M["white"], 0.03) for _ in range(5)]
    O["m1"] = Mosca(M, "a")
    O["cross"] = join("cross", [box("c0", (0, 0, 0), (1.7, 0.10, 0.24), red, 0.04, ), box("c1", (0, 0, 0), (0.24, 0.13, 1.7), red, 0.04)])
    # ---- it smells the skin
    st.set("pele", 5.6, 4.4, (0.86, 0.60, 0.46), (0.42, 0.62, 0.66))
    sk = M["skin"][1]
    O["skin"] = blob("sk", (0, 0.55, -0.55), (2.5, 1.9, 1.15), sk, 48)
    O["puf"] = [ball("pf", (0, 0, 0), 0.075, mat("puf%d" % (i % 3), ((0.98, 0.78, 0.30), (0.96, 0.60, 0.36), (0.80, 0.86, 0.40))[i % 3], 0.35), 14) for i in range(30)]
    O["m2"] = Mosca(M, "b")
    # ---- the tournament of the stockings
    st.set("meia", 5.8, 4.6, (0.66, 0.62, 0.66), (0.36, 0.42, 0.60))
    ny, nb = mat("nylon", (0.86, 0.68, 0.54), 0.5), [mat("nb0", (0.90, 0.30, 0.24)), mat("nb1", (0.22, 0.60, 0.60))]
    O["sock"] = [stocking("sock%d" % i, ny, nb[i]) for i in range(2)]
    for i, x in enumerate((-0.86, 0.86)):
        lathe("gj", [(0.62, 0.0), (0.62, 1.55), (0.58, 1.55), (0.58, 0.0)], glass("gj", (0.90, 0.97, 1.0), 0.10), (x, 0, 0.05), 56)
        ring("gr", (x, 0, 1.60), 0.60, 0.030, nb[i])
        box("gb", (x, 0, 0.03), (1.36, 1.3, 0.10), M["dark"], 0.03)
    O["m3"] = [Mosca(M, "c%d" % i) for i in range(16)]
    O["cup"] = lathe("cup", [(0.0, 0.0), (0.20, 0.0), (0.18, 0.05), (0.05, 0.10), (0.05, 0.28), (0.24, 0.46), (0.27, 0.78), (0.23, 0.78), (0.0, 0.50)], mat("cupm", (0.96, 0.72, 0.20), 0.25), seg=40)
    # ---- 100 against 1
    st.set("cem", 5.8, 5.4, (0.42, 0.50, 0.56), (0.26, 0.34, 0.52))
    O["pa"], O["pb"] = Boneco(M, you=True, s=1.3), Boneco(M, shirt=2, skin=0, hair=1, s=1.3)
    b, b2 = small("mqs", True), small("mqt", False)
    O["b"], O["b2"], O["sw"] = b, b2, [copy(b) for _ in range(101)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "noite":
        g = [(0, 0)]
        sl = (t * 1.6) % 1 < 0.35
        Y = O["you"].set((-0.62, 0.16, 0.52 - 0.30 * 1.5 + 0.09), 0.10, legs=(1.40, 1.40), armL=(1.35 + 0.8 * S(t * 11), 0.35), armR=(2.85 + 0.35 * S(t * 13), 0.35 + 0.20 * S(t * 9)), look=(0.35 * S(t * 5), 0.10), mouth="sad", brow=-0.8, t=t)
        O["fr"].set((0.70, 0.16, 0.52 - 0.30 * 1.5 + 0.09), -0.30, legs=(1.40, 1.40), armL=(0.5, 0.05), armR=(0.5, 0.05), look=(-0.35, 0.05), mouth="smile", t=t + 1)
        for i, q in enumerate(O["mq"]):
            a = t * (1.5 + 0.13 * i) + i * 0.9
            p = (-0.62 + (0.62 + 0.08 * (i % 3)) * C(a), 0.0 + 0.50 * S(a) - 0.15, 1.72 + 0.34 * S(a * 1.7 + i))
            q.set(p, a + PI, 0.30, t + i)
        for i, o in enumerate(O["bump"]):
            dx, dz = ((-0.10, 0.27), (0.11, 0.08), (0.02, 0.30), (-0.13, 0.12))[i]
            o.matrix_basis = Y.M @ Y.B @ Y.H @ T((dx, -0.205, dz))
            show(o, t > 0.5 + 0.6 * i)
        return {"pts": {"y": (-0.62, -0.4, 2.30), "f": (0.70, -0.4, 2.15)}, "a": t}
    if w == "mito":
        a = t - T_MYTH
        for i, o in enumerate(O["cube"]):
            u = min(1.0, max(0.0, (a - 0.3 - 0.28 * i) / 0.55))
            put(o, (-0.55 + 0.10 * S(i * 2.1), 0.05 * C(i), lerp(3.6, 0.90 + 0.05 * (i % 2), u * u) - 0.0), (0.3 * i, 0.5 * i + 4 * (1 - u), 0), 0.8 if 0 < u < 1 else 0.0)
        O["m1"].set((0.86, -0.05, 1.05 + 0.08 * S(t * 3)), -PI / 2 + 0.5, 0.95, t, 0.1)
        k = pop(a, 2.5, 0.3)
        put(O["cross"], (-0.55, -0.75, 0.95), (0, PI / 4, 0), 0.85 * k)
        return {"pts": {}, "a": a}
    if w == "pele":
        a = t - T_SKIN
        for i, o in enumerate(O["puf"]):
            u = (t * 0.34 + i / 30) % 1
            x0, y0 = -1.35 + 0.27 * ((i * 7) % 11), -0.9 + 0.22 * ((i * 5) % 6)
            z0 = -0.55 + 1.15 * math.sqrt(max(0.05, 1 - (x0 / 2.5) ** 2 - ((y0 - 0.55) / 1.9) ** 2))
            put(o, (lerp(x0, 0.30 + 0.25 * S(i), u) + 0.10 * S(5 * u + i), y0 * (1 - 0.5 * u), z0 + 1.75 * u), None, min(1.0, 5 * u, 5 * (1 - u)))
        O["m2"].set((0.45 + 0.12 * S(t * 2.1), -0.35, lerp(2.70, 2.15, smooth(a / 4.5)) + 0.06 * S(t * 4)), 0.55 + 0.2 * S(t * 1.3), 1.25, t, 0.25)
        return {"pts": {"o": (-0.62, -0.8, 1.35)}, "a": a}
    if w == "meia":
        a, b = t - T_TEST, t - T_CUP
        for i, x in enumerate((-0.86, 0.86)):
            put(O["sock"][i], (x, 0.0, 0.078), (0, 0.03 * S(t * 2 + i), 0), pop(a, 0.2 + 0.3 * i, 0.35) * 1.15)
        go = smooth(b / 1.6)
        for i, q in enumerate(O["m3"]):
            left = i != 5                                       # fifteen of sixteen choose the left one
            ang = t * (1.3 + 0.07 * i) + i * 2.4
            free = V((1.15 * C(ang * 0.8), 0.35 * S(ang) - 0.2, 2.35 + 0.35 * S(ang * 1.3)))
            c = V((-0.86 if left else 0.86, 0, 0))
            near = c + V(((0.36 + 0.05 * (i % 3)) * C(ang), (0.34 + 0.05 * (i % 3)) * S(ang), 0.45 + 0.065 * i))
            u = smooth((b - 0.06 * i) / 1.3)
            q.set(tuple(free.lerp(near, u) + V((0, 0, 0.55 * 4 * u * (1 - u)))), ang + PI, 0.24, t + i)
        put(O["cup"], (-0.86, -0.72, 0.09 + 0.05 * abs(S(t * 5))), None, 0.80 * pop(b, 2.4, 0.4))
        return {"pts": {"a": (-0.86, -0.7, 1.95), "b": (0.86, -0.7, 1.95)}, "a": a, "b": b}
    if w == "cem":
        a = t - T_HUND
        yr = t > T_YEARS
        du = t > T_DUEL
        O["pa"].set((-0.80, 0.1, 0.03), 0.15, armL=(0.4, 0.3), armR=(2.6, 0.2) if du else (0.5, 0.5), mouth="sad" if not du else "o", brow=-0.7, look=(0.2 if du else 0.0, 0.12), t=t, arrow=not du)
        O["pb"].set((0.80, 0.1, 0.03), -0.15, armL=(0.1, 0.1), armR=(0.1, 0.1), mouth="laugh" if du and (t * 2.2) % 1 < 0.6 else "smile", look=(-0.2, 0.05), t=t + 2, arrow=False)
        n = 0
        for i, o in enumerate(O["sw"]):
            o.data = O["b"].data if math.sin(t * 61 + i) > 0 else O["b2"].data      # the wings beat
            on = pop(a, 0.2 + 0.022 * i, 0.25) if i < 100 else pop(a, 1.2, 0.3)
            n += on > 0.5 and i < 100
            c = -0.80 if i < 100 else 0.80
            h = (i * 0.618) % 1
            r = 0.50 + 0.42 * ((i * 0.755) % 1)
            an = t * (0.8 + 1.1 * ((i * 0.5698) % 1)) * (1 if i % 2 else -1) + i * 2.4
            p = (c + r * C(an), 0.1 + r * S(an), 0.45 + 1.95 * h + 0.10 * S((2 + 2 * ((i * 0.43) % 1)) * t + i)) if i < 100 else (c + 0.60 * C(t * 1.4), 0.1 + 0.55 * S(t * 1.4), 1.72 + 0.08 * S(3 * t))
            put(o, p, (0, 0.10 * S(t * 7 + i), an + (PI if i % 2 else 0)), (0.68 if i < 100 else 0.9) * on)
        show(O["b"], False)
        show(O["b2"], False)
        return {"pts": {"a": (-0.80, -0.7, 2.42), "b": (0.80, -0.7, 2.42)}, "n": n, "a": a, "yr": yr, "du": du}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "noite":
        return ("7 EM VOCÊ, 0 NA AMIGA", None, RED, CREAM, 56)
    if w == "mito":
        return ("SANGUE COM AÇÚCAR?", None) if row["a"] < 2.5 else ("NÃO É O GOSTO", None, RED, CREAM)
    if w == "pele":
        return ("ELE SENTE O CHEIRO", "ANTES DE POUSAR", TEAL, CREAM)
    if w == "meia":
        return ("DUELO DE MEIAS", "6 HORAS POR DIA NO BRAÇO", CREAM, INK) if row["b"] < 0.4 else ("TEMOS UM CAMPEÃO", None, GOLD, INK)
    if row["du"]:
        return ("QUEM É O ÍMÃ AÍ?", None, GOLD, INK)
    if row["yr"]:
        return ("O MESMO POR ANOS", None, TEAL, CREAM)
    return (f"{max(1, row['n'])} × MAIS ATRAENTE", None, RED, CREAM, 56)


EP = dict(
    end=END, title=("SANGUE DOCE", "EXISTE?"), counter=counter, fstop=3.2,
    shots=[(0, "noite", (0.0, 0, 1.42), 5.0, -5, 9), (T_MYTH, "noite", (-0.05, 0, 1.45), 4.6, 5, 8), (T_MYTH, "mito", (0.05, 0, 1.25), 5.3, -5, 9, "cut"), (T_SKIN, "mito", (0.05, 0, 1.22), 5.0, 4, 8),
           (T_SKIN, "pele", (0.05, 0, 1.45), 4.9, -5, 8, "cut"), (T_TEST, "pele", (0.10, 0, 1.45), 4.5, 5, 8), (T_TEST, "meia", (0, 0, 1.45), 5.7, -4, 10, "cut"), (T_HUND, "meia", (0, 0, 1.40), 5.4, 4, 10),
           (T_HUND, "cem", (0, 0, 1.45), 5.6, -4, 9, "cut"), (T_CARD - 0.1, "cem", (0, 0, 1.40), 5.2, 4, 9), (T_CARD + 1.2, "cem", (0, 0, 0.85), 7.8, 4, 9)],
    caps=[(0.0, "TODO MOSQUITO ESCOLHE A MESMA PESSOA"), (2.4, "“ELA TEM SANGUE DOCE”", GOLD, INK), (T_MYTH, "SERÁ QUE É O SANGUE?"), (T_MYTH + 2.5, "ELE ESCOLHE ANTES DE PROVAR", RED, CREAM), (T_SKIN, "O QUE CHAMA É A SUA PELE"), (T_SKIN + 2.5, "ELA SOLTA CHEIROS O TEMPO TODO"), (T_TEST, "CIENTISTAS FIZERAM UM TORNEIO"), (T_TEST + 2.3, "MEIAS USADAS NO BRAÇO"), (T_CUP, "PRA QUAL ELES VOAM?"), (T_CUP + 2.4, "A MESMA MEIA GANHAVA SEMPRE", GOLD, INK), (T_HUND, "A PELE CAMPEÃ ATRAÍA"), (T_HUND + 2.6, "100 VEZES MAIS QUE A ÚLTIMA", RED, CREAM), (T_YEARS, "E ISSO NÃO MUDOU COM O TEMPO"), (T_DUEL, "TODA FAMÍLIA TEM UM ÍMÃ"), (T_DUEL + 2.2, "MARQUE QUEM É O SEU", GOLD, INK)],
    tags=[(0.8, T_MYTH, "y", "BZZZ", CREAM, INK, 0, 38), (T_SKIN + 0.6, T_TEST, "o", "CHEIRO DA PELE", GOLD, INK, 0, 34), (T_TEST + 0.7, T_HUND, "a", "PESSOA 1", RED, CREAM, 0, 34), (T_TEST + 1.0, T_HUND, "b", "PESSOA 2", TEAL, CREAM, 0, 34), (T_HUND + 0.6, T_CARD, "a", "100", RED, CREAM, 0, 46), (T_HUND + 1.4, T_CARD, "b", "1", TEAL, CREAM, 0, 46)],
    card=(T_CARD, [(RED, "NÃO É SANGUE DOCE", "ele escolhe antes de provar"), (GOLD, "É O CHEIRO DA PELE", "cada pessoa tem o seu"), (TEAL, "ATÉ 100 VEZES", "a diferença entre o primeiro e o último")], "PRÓXIMO: POR QUE O BUEIRO É REDONDO?"),
    cues=[(0.1, "squeak.wav", 0.2), *[(0.5 + 0.6 * i, "clink.wav", 0.25) for i in range(4)], (2.4, "ding.wav", 0.35), (T_MYTH, "puff.wav", 0.25), *[(T_MYTH + 0.8 + 0.28 * i, "drip.wav", 0.35) for i in range(5)], (T_MYTH + 2.5, "clonk_big.wav", 0.45), (T_SKIN, "zip-up.wav", 0.3), (T_SKIN + 2.5, "puff.wav", 0.3), (T_TEST + 0.2, "boing.wav", 0.3), (T_TEST + 0.5, "boing.wav", 0.3), (T_CUP, "slide-down.wav", 0.3), (T_CUP + 2.4, "sparkle.wav", 0.45), (T_HUND, "power-up.wav", 0.35), (T_HUND + 2.6, "ding.wav", 0.45), (T_YEARS, "clonk.wav", 0.35), (T_DUEL, "boing.wav", 0.4), (T_DUEL + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP179: "Por que a estátua ficou verde?" (copper makes its own coat). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_NOVA, T_CAPA, T_FINA, T_PROTEGE, T_ASK, T_CARD = 4.2, 7.8, 14.6, 20.8, 26.4, 32.4, 36.8

COPPER, BROWN, GREEN = (0.86, 0.42, 0.20), (0.34, 0.20, 0.13), (0.32, 0.66, 0.54)


def hue(k):
    """0 = new copper, 1 = brown, 2 = green."""
    a, b, u = (COPPER, BROWN, k) if k < 1 else (BROWN, GREEN, k - 1)
    u = max(0.0, min(1.0, u))
    return tuple(lerp(x, y, u) for x, y in zip(a, b)) + (1,)


def statue(M, name):
    """A clay lady with a torch and a crown of rays, ~2.0 tall with her plinth; one colour that can change."""
    c = tint(name, 0.0, True)
    s = mat("plinth", (0.76, 0.70, 0.60), 0.9)
    e = empty(name)
    st_ = [box("p0", (0, 0, 0.12), (0.92, 0.72, 0.24), s, 0.03), box("p1", (0, 0, 0.40), (0.66, 0.54, 0.34), s, 0.03)]
    q = [lathe("s0", [(0.0, 0.56), (0.27, 0.56), (0.25, 0.75), (0.20, 1.05), (0.17, 1.25), (0.13, 1.38), (0.06, 1.42), (0.0, 1.42)], c, (0, 0, 0), 30)]
    for i in range(7):                                          # folds of the robe
        a = -PI / 2 + (i - 3) * 0.42
        q.append(tube("s1", [(0.265 * math.cos(a), 0.265 * math.sin(a), 0.58), (0.225 * math.cos(a + 0.05), 0.225 * math.sin(a + 0.05), 0.90), (0.165 * math.cos(a + 0.12), 0.165 * math.sin(a + 0.12), 1.24)], 0.016, c))
    q += [blob("s2", (0, -0.01, 1.52), (0.098, 0.095, 0.120), c, 24), blob("s3", (0, 0.035, 1.55), (0.112, 0.100, 0.110), c, 22), ring("s4", (0, 0.0, 1.60), 0.108, 0.030, c, (0.15, 0, 0), 30)]
    for i in range(7):
        a = PI * (0.10 + 0.80 * i / 6)
        q.append(tube("s5", [(0.10 * math.cos(a), 0.02, 1.60 + 0.07 * math.sin(a)), (0.25 * math.cos(a), 0.02, 1.60 + 0.24 * math.sin(a))], 0.017, c, taper=[1.0, 0.25]))
    q += [tube("s6", [(-0.13, 0, 1.33), (-0.24, -0.02, 1.52), (-0.25, -0.03, 1.80)], 0.046, c), lathe("s7", [(0.0, 0.0), (0.025, 0.0), (0.03, 0.12), (0.075, 0.17), (0.075, 0.20), (0.0, 0.20)], c, (-0.25, -0.03, 1.80), 22),
          tube("s8", [(0.13, 0, 1.33), (0.23, -0.06, 1.18), (0.16, -0.20, 1.08)], 0.046, c), box("s9", (0.15, -0.20, 1.12), (0.17, 0.05, 0.27), c, 0.01)]
    eyes = [blob("s10", (sg * 0.036, -0.100, 1.53), (0.012, 0.008, 0.016), M["dark"], 10) for sg in (-1, 1)]
    fl = blob("s11", (-0.25, -0.03, 2.07), (0.055, 0.055, 0.095), mat("goldf", (0.98, 0.76, 0.24), 0.4, emit=(1, 0.6, 0.1), strength=0.3), 18)
    for o in st_ + q + eyes + [fl]:
        o.parent = e
    return e, q


def paint(q, k):
    for o in q:
        o.color = hue(k)


def build(st):
    M = st.M
    O = {}
    # ---- the island
    st.set("ilha", 6.0, 4.8, (0.20, 0.50, 0.66), (0.60, 0.82, 0.92))
    cyl("isl", (-0.28, 0.4, 0.04), 1.25, 0.10, mat("grass", (0.44, 0.64, 0.34), 0.9), 60)
    O["s1"] = statue(M, "sta")
    O["s1"][0].matrix_basis = T((-0.40, 0.35, 0.08)) @ cena.Matrix.Scale(1.10, 4)
    O["you"] = Boneco(M, you=True, s=0.74)
    O["cn"] = join("cn", [cyl("c0", (0, 0, 0), 0.13, 0.03, mat("coin", COPPER, 0.35), 36, (PI / 2, 0, 0)), ring("c1", (0, -0.016, 0), 0.115, 0.012, mat("coin", COPPER, 0.35), (PI / 2, 0, 0), 36)])
    # ---- the years go by
    st.set("anos", 6.0, 4.8, (0.20, 0.50, 0.66), (0.92, 0.76, 0.52))
    cyl("isl", (0, 0.4, 0.04), 1.35, 0.10, mat("grass", (0.44, 0.64, 0.34), 0.9), 60)
    O["s2"] = statue(M, "stb")
    O["s2"][0].matrix_basis = T((0, 0.35, 0.08)) @ cena.Matrix.Scale(1.14, 4)
    O["cl"] = [join("cl", [blob("c", (dx, 0, dz), (r * 1.2, 0.12, r), M["white"], 18) for dx, dz, r in ((0, 0, 0.20), (0.22, -0.03, 0.15), (-0.23, -0.04, 0.14))]) for _ in range(3)]
    O["rn"] = streaks(30, mat("rainm", (0.40, 0.66, 0.92), 0.3), 0.16, 0.012)
    O["bar"] = box("bar", (0, 0, 0), (1.0, 0.05, 0.09), mat("goldg", (1.0, 0.74, 0.12), 0.4), 0.01)
    box("bab", (0, -0.62, 0.20), (1.9, 0.03, 0.12), mat("bak", (0.18, 0.24, 0.32), 0.7), 0.01)
    # ---- copper + air + water
    st.set("capa", 6.0, 4.8, (0.80, 0.68, 0.52), (0.28, 0.38, 0.52))
    O["me"] = box("me", (0, 0.2, 0.42), (2.5, 0.7, 0.66), mat("copp", COPPER, 0.35), 0.03)
    O["ti"] = [[box("ti", (-1.02 + 0.227 * i + (0.11 if r_ % 2 else 0), 0.15, 0.80 + 0.09 * r_), (0.215, 0.62, 0.082), tint("tl%d_%d" % (r_, i), 0.0, True), 0.015) for i in range(10)] for r_ in range(2)]
    O["ai"] = [ball("ai", (0, 0, 0), 0.055, mat("oxy", (0.92, 0.96, 1.0), 0.4), 16) for _ in range(14)]
    O["wa"] = [ball("wa", (0, 0, 0), 0.055, mat("watb", (0.28, 0.62, 0.94), 0.25), 16) for _ in range(14)]
    # ---- how thin she is
    st.set("fina", 6.0, 4.8, (0.80, 0.68, 0.52), (0.74, 0.60, 0.72))
    O["co"] = [join("co", [cyl("c0", (0, 0, 0), 0.36, 0.115, mat("coin2", (0.84, 0.56, 0.24), 0.35), 48), ring("c1", (0, 0, 0.055), 0.32, 0.022, mat("coin2", (0.84, 0.56, 0.24), 0.35), (0, 0, 0), 48), cyl("c2", (0, 0, 0.056), 0.11, 0.02, mat("coin3", (0.70, 0.42, 0.16), 0.4), 30)]) for _ in range(2)]
    O["sh"] = box("sh", (0.56, 0.1, 0.72), (0.23, 0.60, 1.30), mat("copp", COPPER, 0.35), 0.02)
    O["sg"] = box("sg", (0.445, 0.1, 0.72), (0.03, 0.61, 1.31), mat("patg", GREEN, 0.8), 0.0)
    O["dp"] = [ball("dp", (0, 0, 0), 0.045, mat("watb", (0.28, 0.62, 0.94), 0.25), 14) for _ in range(18)]
    O["y3"] = Boneco(M, you=True, s=0.7)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "ilha":
        y = t - T_ASK
        paint(O["s1"][1], 2)
        b = O["you"].set((0.72, -0.25, 0.10), -0.35, armL=(0.2, 0.2), armR=(1.15, 0.55), look=(0.20, 0.30 if y < 0 else 0.1), mouth="o" if y < 0 else "smile", brow=0.8, t=t, arrow=True)
        h = b.hand(1).translation
        put(O["cn"], (h.x, h.y - 0.06, h.z + 0.14), (0, 0, 1.2 * S(t * 1.4)), 1.0)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "anos":
        a = t - T_NOVA
        yr = 30 * smooth((a - 1.3) / 4.4)
        k = 1.0 * smooth(yr / 11) + 1.0 * smooth((yr - 12) / 16)
        paint(O["s2"][1], k)
        for i, o in enumerate(O["cl"]):
            u = (t * (0.35 + 0.05 * i) * (1 if a < 1.3 else 1.6) + i * 0.36) % 1
            put(o, (lerp(-2.0, 2.0, u), 1.6, 1.95 + 0.28 * i - 0.2 * (i == 2)), None, 1.0)
        rain(O["rn"], t, -1.2, 1.2, -0.2, 0.9, 0.2, 2.8, 5.0, 1.0 if (yr > 6 and yr < 10) or (yr > 15 and yr < 21) else 0.0, 4)
        f = max(1e-3, yr / 30)
        put(O["bar"], (-0.93 + 0.93 * f, -0.66, 0.20), None, (1.86 * f, 1, 1))
        return {"pts": {}, "a": a, "yr": yr}
    if w == "capa":
        a = t - T_CAPA
        n = 20 * smooth((a - 1.4) / 3.2)
        for r_, row in enumerate(O["ti"]):
            for i, o in enumerate(row):
                k = smooth(n - (r_ * 10 + ((i * 7) % 10)) + 0.5)
                o.color = GREEN + (1,)
                o.scale = (1, 1, max(1e-3, k))
                show(o, k > 0.01)
        for lst, c in ((O["ai"], 0), (O["wa"], 1)):
            for i, o in enumerate(lst):
                r = random.Random(i + 50 * c)
                u = (a * 0.42 + i / 14 + 0.03 * c) % 1
                x = r.uniform(-1.05, 1.05)
                put(o, (x + 0.05 * S(t * 2 + i), -0.12 - 0.12 * r.random(), lerp(2.35, 0.95, u)), None, smooth(u / 0.1) * (1 - smooth((u - 0.85) / 0.15)))
        return {"pts": {"c": (0.0, -0.4, 0.42), "g": (0.0, -0.4, 1.10)}, "a": a, "n": n}
    if w == "fina":
        a = t - T_FINA
        p = t - T_PROTEGE
        for i, o in enumerate(O["co"]):
            u = smooth((a - 0.2 - 0.4 * i) / 0.4)
            put(o, (-0.52, 0.0, 0.10 + 0.118 * i + 1.6 * (1 - u)), None, 1.0 - smooth(p / 0.3))
        O["y3"].set((-0.62, 0.30, 0.03), 0.4, s=1.35 * smooth((p - 0.1) / 0.35), armL=(0.2, 0.2), armR=(0.2, 0.2 + 2.2 * (p > 2.8)), look=(0.25, 0.10), mouth="smile", t=t, arrow=False)
        for i, o in enumerate(O["dp"]):                         # the rain only reaches the green coat and jumps off again
            r = random.Random(i)
            u = (p * 0.75 + i / 18) % 1
            z0 = 0.45 + 0.75 * r.random()
            if u < 0.55:
                v = u / 0.55
                q = (lerp(-0.75, 0.39, v), -0.28, z0 + 1.15 * (1 - v))
            else:
                v = (u - 0.55) / 0.45
                q = (0.39 - 0.42 * v, -0.28 - 0.05 * v, z0 + 0.30 * v - 1.1 * v * v)
            put(o, q, None, smooth((p - 0.3) / 0.4) * smooth(u / 0.1) * (1 - smooth((u - 0.88) / 0.12)) if q[2] > 0.06 else 0.0)
        return {"pts": {"c": (-0.52, -0.4, 0.58), "s": (0.56, -0.4, 1.56)}, "a": a, "p": p}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "ilha":
        if row["y"] > 0:
            return ("COR DE MOEDA OU VERDE?", None, GOLD, INK, 50)
        return ("ELA ERA ASSIM: COR DE MOEDA", None, GOLD, INK, 44) if row["g"] < 0 else (["PINTARAM DE VERDE?", "É MOFO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 56)
    if w == "anos":
        return ("1886: NOVINHA", None, GOLD, INK, 62) if row["yr"] < 0.5 else ("+%d ANOS" % round(row["yr"]), None, CREAM, INK, 66) if row["yr"] < 28 else ("VERDE EM 20 A 30 ANOS", None, TEAL, CREAM, 52)
    if w == "capa":
        return ("COBRE + AR + ÁGUA", None, CREAM, INK, 58) if row["a"] < 2.6 else ("NASCE UMA CAPA VERDE", None, TEAL, CREAM, 52)
    return ("A PELE DELA É FININHA", None, CREAM, INK, 52) if row["p"] < 0 else ("O VERDE PROTEGE O COBRE", None, TEAL, CREAM, 48)


EP = dict(
    end=END, title=("POR QUE A ESTÁTUA", "DA LIBERDADE É VERDE?"), counter=counter, fstop=4.0,
    shots=[(0, "ilha", (0, 0, 1.36), 4.5, -4, 6), (T_GUESS, "ilha", (0, 0, 1.34), 4.3, 4, 6), (T_NOVA, "ilha", (0, 0, 1.34), 4.3, 2, 6), (T_NOVA, "anos", (0, 0, 1.30), 4.5, -4, 6, "cut"), (T_CAPA, "anos", (0, 0, 1.28), 4.3, 3, 6), (T_CAPA, "capa", (0, 0, 1.22), 4.1, -3, 8, "cut"), (T_FINA, "capa", (0, 0, 1.18), 3.8, 3, 8),
           (T_FINA, "fina", (0, 0, 0.98), 3.9, -5, 8, "cut"), (T_PROTEGE, "fina", (0, 0, 0.98), 3.8, 1, 8), (T_ASK, "fina", (0, 0, 0.98), 3.7, 5, 8), (T_ASK, "ilha", (0, 0, 1.34), 4.4, 4, 6, "cut"), (T_CARD - 0.1, "ilha", (0, 0, 1.32), 4.3, -3, 6), (T_CARD + 1.2, "ilha", (0, 0, 0.85), 7.4, -3, 6)],
    caps=[(0.0, "ELA NÃO NASCEU VERDE"), (2.0, "FOI FEITA DE COBRE", GOLD, INK), (T_GUESS, "O QUE ACONTECEU?"), (T_NOVA, "OLHA O TEMPO PASSANDO"), (T_NOVA + 3.0, "MARROM… E DEPOIS VERDE", GOLD, INK), (T_CAPA, "O AR E A CHUVA MEXEM NO COBRE"), (T_CAPA + 3.0, "NINGUÉM PASSOU TINTA", GOLD, INK), (T_FINA, "O COBRE DELA É FINO"), (T_FINA + 2.4, "CERCA DE 2 MOEDINHAS", GOLD, INK),
          (T_PROTEGE, "A CAPA SEGURA O TEMPO LÁ FORA"), (T_PROTEGE + 2.8, "UM CASACO QUE ELA MESMA FEZ", GOLD, INK), (T_ASK, "QUAL FICA MAIS BONITA?")],
    tags=[(T_CAPA + 0.4, T_FINA, "c", "COBRE", GOLD, INK, 0, 28), (T_FINA + 1.0, T_PROTEGE, "c", "2 MOEDAS", GOLD, INK, 0, 26), (T_FINA + 1.0, T_ASK, "s", "PELE DA ESTÁTUA", CREAM, INK, 0, 24)],
    card=(T_CARD, [(GOLD, "ELA É DE COBRE", "já foi cor de moeda"), (TEAL, "O AR E A CHUVA", "fizeram a capa verde"), (RED, "A CAPA PROTEGE", "o cobre de dentro fica guardado")], "PRÓXIMO: POR QUE O ECO RESPONDE?"),
    cues=[(0.2, "sparkle.wav", 0.2), (2.0, "clink.wav", 0.35), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_NOVA + 0.1, "sparkle.wav", 0.3), (T_NOVA + 1.8, "rain_short.wav", 0.2), (T_NOVA + 3.4, "rain_short.wav", 0.2), (T_NOVA + 5.4, "ding.wav", 0.35), (T_CAPA + 1.4, "zip-up.wav", 0.25), (T_CAPA + 3.0, "power-up.wav", 0.3),
          (T_FINA + 0.6, "clink.wav", 0.4), (T_FINA + 1.0, "clink.wav", 0.4), (T_PROTEGE + 0.6, "rain_short.wav", 0.25), (T_PROTEGE + 2.8, "ding.wav", 0.3), (T_ASK, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

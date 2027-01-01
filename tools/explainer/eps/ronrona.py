"""CuboLab EP114: "Como o gato ronrona?" (pads in the vocal folds). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from gato import Cat  # noqa: E402

END = 42.0
T_NUM, T_IN, T_PAD, T_TEST, T_AIR, T_MAYBE, T_LAP, T_CARD = 4.4, 9.0, 14.4, 20.0, 22.4, 27.2, 31.0, 36.8


def purr(O, key, c, t, k=1.0, y=-0.2):
    """Rings of sound that leave point c."""
    for i, o in enumerate(O[key]):
        u = (t * 1.1 + i / len(O[key])) % 1
        o.data.bevel_depth = max(1e-4, 0.022 * smooth((1 - u) / 0.35) * smooth(u / 0.10))              # it gets thin before it is gone
        put(o, (c[0], c[1] + y, c[2]), None, (0.25 + 1.05 * u) * k if k > 0 and 0.01 < u < 0.985 else 0.0)


def build(st):
    M = st.M
    O = {}
    fur, drk, bel = mat("furx", (0.56, 0.57, 0.64)), mat("furxd", (0.32, 0.33, 0.42)), mat("furxb", (0.94, 0.93, 0.92))
    gr = mat("rng", (0.99, 0.80, 0.26), 0.4, emit=(1.0, 0.72, 0.18), strength=0.5)

    def rings(n):
        return [ring("rg", (0, 0, 0), 1.0, 0.022, gr, (PI / 2, 0, 0), 56) for _ in range(n)]
    # ---- the little motor on the cushion
    st.set("sofa", 5.8, 4.4, (0.74, 0.58, 0.46), (0.30, 0.50, 0.54))
    O["cat"] = Cat("cat", fur, drk, bel, M, 1.45)
    blob("cu", (0, 0, 0.22), (1.62, 1.00, 0.26), mat("cum", (0.86, 0.40, 0.34)), 48)
    O["r1"] = rings(4)
    O["you"] = Boneco(M, you=True, s=1.55)
    # ---- inside the throat
    st.set("garganta", 5.6, 4.4, (0.62, 0.36, 0.38), (0.40, 0.18, 0.24))
    pk, pk2, dk = mat("thr", (0.90, 0.52, 0.52), 0.55), mat("fold", (0.98, 0.70, 0.66), 0.45), mat("thrd", (0.70, 0.34, 0.38), 0.6)
    for sx in (-1, 1):
        prism("wl", [(sx * 0.62, -0.3), (sx * 0.56, 0.8), (sx * 0.78, 1.5), (sx * 0.56, 2.2), (sx * 0.62, 4.6), (sx * 2.6, 4.6), (sx * 2.6, -0.3)][::sx], 1.0, pk, (0, 0.35, 0.03), 0.05)
        prism("wm", [(sx * 0.62, -0.3), (sx * 0.56, 0.8), (sx * 0.78, 1.5), (sx * 0.56, 2.2), (sx * 0.62, 4.6), (sx * 0.72, 4.6), (sx * 0.68, 2.2), (sx * 0.92, 1.5), (sx * 0.68, 0.8), (sx * 0.72, -0.3)][::sx], 0.06, dk, (0, -0.18, 0.03), 0.01)
    O["fd"] = [blob("fd", (0, 0, 0), (0.44, 0.42, 0.27), pk2, 40) for _ in range(2)]
    O["pd"] = [blob("pd", (0, 0, 0), (0.17, 0.14, 0.15), mat("pad", (0.99, 0.78, 0.26), 0.4), 28) for _ in range(2)]
    O["ai"] = [ball("ai", (0, 0, 0), 0.055, mat("airb", (0.72, 0.90, 0.98), 0.4), 14) for _ in range(26)]
    O["wv"] = tube("wv", [(0, 0, 0)] * 90, 0.030, mat("wvm", (0.99, 0.96, 0.88), 0.4, emit=(1, 0.95, 0.85), strength=0.4))
    # ---- nothing but air
    st.set("teste", 5.8, 4.6, (0.66, 0.64, 0.68), (0.36, 0.44, 0.60))
    box("t0", (0.55, 0.1, 0.44), (1.5, 0.9, 0.84), mat("bench", (0.62, 0.42, 0.28)), 0.04)
    O["thro"] = join("thro", [lathe("h0", [(0.30, 0.0), (0.33, 0.0), (0.33, 0.42), (0.30, 0.42)], glass("tubeg", (0.86, 0.95, 1.0), 0.30), seg=40), ring("h1", (0, 0, 0.0), 0.33, 0.035, M["dark"]), ring("h2", (0, 0, 0.42), 0.33, 0.035, M["dark"])], (0.62, 0.0, 1.18))
    cyl("h3", (0.62, 0.0, 1.02), 0.16, 0.34, M["dark"], 24)
    O["fe"] = [blob("fe", (0, 0, 0), (0.17, 0.20, 0.085), pk2, 28) for _ in range(2)]
    O["pe"] = [blob("pe", (0, 0, 0), (0.065, 0.10, 0.055), mat("pad", (0.99, 0.78, 0.26), 0.4), 20) for _ in range(2)]
    tube("ho", bez([(-0.62, -0.25, 0.10), (-0.10, -0.75, 0.05), (0.10, -0.55, 0.85), (0.62, -0.10, 0.92)], 24), 0.045, M["dark"])
    lathe("p0", [(0.0, 0.0), (0.20, 0.0), (0.20, 0.40), (0.0, 0.40)], mat("pump", (0.90, 0.32, 0.24), 0.35), (-0.72, -0.12, 0.05), 32)
    O["pis"] = join("pis", [cyl("q0", (0, 0, 0.10), 0.030, 0.48, M["white"], 14), box("q1", (0, 0, 0.34), (0.56, 0.09, 0.09), M["dark"], 0.03)])
    O["r2"] = rings(4)
    O["am"] = [ball("am", (0, 0, 0), 0.040, mat("airb", (0.72, 0.90, 0.98), 0.4), 12) for _ in range(14)]
    O["y2"] = Boneco(M, you=True, s=1.45)
    # ---- on the lap
    st.set("colo", 5.8, 4.4, (0.74, 0.58, 0.46), (0.94, 0.68, 0.44))
    so = mat("sofa", (0.28, 0.50, 0.56), 0.85)
    box("s0", (0, 0.55, 0.38), (2.7, 1.30, 0.70), so, 0.12)
    box("s1", (0, 1.15, 1.10), (2.7, 0.36, 1.30), so, 0.14)
    for sx in (-1, 1):
        box("s2", (sx * 1.38, 0.50, 0.66), (0.34, 1.40, 0.95), so, 0.12)
    O["cat3"] = Cat("cat3", fur, drk, bel, M, 0.92)
    O["y3"] = Boneco(M, you=True, s=1.75)
    O["r3"] = rings(3)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    bz = S(t * 64)                                              # the quick trembling
    if w == "sofa":
        c = (-0.10 + 0.010 * bz, -0.10, 0.80 + 0.008 * S(t * 71) + 0.02 * S(t * 2.4))
        sl = 0.14 if t < T_NUM else 0.75
        O["cat"].set(c, 0.0, fa=1.0, ba=1.0, fold=0.9, tail=0.4 * S(t * 1.2), look=1.15 + 0.10 * S(t * 0.9), nod=0.05 * S(t * 2.4), eyes=sl, t=t)
        purr(O, "r1", (0.66, -0.55, 0.92), t, 0.46)
        O["you"].set((-0.62, 0.92, 0.03), 0.18, armL=(1.35, -0.05 + 0.08 * S(t * 3)), armR=(0.3, 0.2), look=(0.30, -0.22), mouth="smile" if t < 2.2 else "o", brow=0.6, tilt=-0.10, t=t, arrow=t < 3.0)
        n = int(27 * min(1.0, max(0.0, t - T_NUM - 1.0) / 2.4))
        return {"pts": {"c": (0.82, -0.8, 1.85)}, "n": n}
    if w == "garganta":
        a, p = t - T_IN, t - T_PAD
        k = smooth((p - 0.5) / 0.5)
        ph = 34 * a if p < 0.6 else 34 * (T_PAD + 0.6 - T_IN) + 9.5 * (p - 0.6)
        g = 0.03 + (0.07 + 0.09 * k) * max(0.0, S(ph))
        lift = (0.03 + 0.05 * k) * S(ph + 0.8)
        for i, sx in enumerate((-1, 1)):
            put(O["fd"][i], (sx * (0.45 + g), -0.10, 1.50 + lift), (0, sx * 0.30 * S(ph), 0), 1.0)
            put(O["pd"][i], (sx * (0.27 + g), -0.42, 1.52 + lift), None, pop(p, 0.35 + 0.15 * i, 0.4))
        for i, o in enumerate(O["ai"]):
            u = (t * 0.42 + i / 26) % 1
            z = 0.10 + 3.0 * u
            nar = 1 - 0.80 * math.exp(-((z - 1.5) / 0.42) ** 2)
            put(o, (0.44 * nar * S(i * 2.4 + 2 * u), -0.30 + 0.1 * C(i * 1.7), z), None, min(1.0, 8 * u, 8 * (1 - u)) * (0.7 if abs(z - 1.5) < 0.2 else 1.0))
        P = []
        for i in range(90):
            x = -1.05 + 2.1 * i / 89
            f, am = lerp(34, 9.0, k), lerp(0.07, 0.17, k)
            P.append((x, -0.95, 2.62 + am * S(f * x - ph * (1.0 if p < 0.6 else 1.0)) * min(1.0, 6 * (1.05 - abs(x)))))
        retube(O["wv"], P)
        return {"pts": {"f": (0.72, -0.8, 1.98), "p": (-0.50, -0.8, 1.05)}, "k": k, "a": a}
    if w == "teste":
        a, b = t - T_TEST, t - T_AIR
        on = smooth((b + 0.6) / 0.6)
        pz = 0.5 + 0.5 * S(t * 4.2)
        put(O["pis"], (-0.72, -0.12, 0.34 + 0.22 * pz))
        gph = 30 * t
        for i, sx in enumerate((-1, 1)):
            g = 0.015 + 0.040 * max(0.0, S(gph)) * on
            put(O["fe"][i], (0.62 + sx * (0.165 + g), 0.0, 1.38 + 0.015 * S(gph) * on), None, 1.0)
            put(O["pe"][i], (0.62 + sx * (0.085 + g), -0.13, 1.39 + 0.015 * S(gph) * on), None, 1.0)
        for i, o in enumerate(O["am"]):
            u = (t * 0.8 + i / 14) % 1
            put(o, (0.62 + 0.12 * S(i * 2.1) * (1 + 2.0 * u), -0.05, 1.45 + 0.95 * u), None, on * min(1.0, 6 * u, 4 * (1 - u)))
        purr(O, "r2", (0.62, -0.45, 1.42), t, 0.50 * on)
        O["y2"].set((-0.72, 0.36, 0.03), 0.0, armL=(1.08 + 0.46 * pz, -0.12), armR=(1.08 + 0.46 * pz, -0.12), look=(0.45, -0.05), lean=0.10 * (1 - pz), mouth="smile" if on > 0.5 else "flat", brow=0.4, t=t, arrow=False)
        return {"pts": {"m": (0.62, -0.7, 2.38)}, "b": b, "q": t > T_MAYBE}
    if w == "colo":
        a = t - T_LAP
        Y = O["y3"].set((0, 0.42, 0.32), 0.0, legs=(1.45, 1.45), armL=(1.05 + 0.10 * S(t * 3.2), -0.05), armR=(1.0, 0.0), look=(0.10, -0.12), mouth="smile", t=t, arrow=False)
        O["cat3"].set((-0.10 + 0.006 * bz, -0.22, 1.10 + 0.006 * S(t * 71)), 0.0, fa=1.0, ba=1.0, fold=0.9, tail=0.4 * S(t * 1.1), look=1.2, nod=0.04 * S(t * 2), eyes=0.14, t=t)
        purr(O, "r3", (0.36, -0.62, 1.12), t, 0.30)
        return {"pts": {"a": (-0.92, -0.8, 2.30), "b": (0.0, -0.8, 2.62), "c": (0.92, -0.8, 2.30)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "sofa":
        return ("PRRRRRRRR…", None, GOLD, INK) if t < T_NUM + 0.9 else (f"{row['n']} TREMIDAS", "EM 1 SEGUNDO (EM CÂMERA LENTA)", CREAM, INK)
    if w == "garganta":
        return ("RÁPIDO = SOM FININHO", None, CREAM, INK, 54) if row["k"] < 0.5 else ("PESADO = SOM GROSSO", None, GOLD, INK, 54)
    if w == "teste":
        return ("TESTE DE 2023: SÓ AR", None, TEAL, CREAM, 56) if not row["q"] else ("AINDA EM DISCUSSÃO", None, RED, CREAM, 56)
    return ("QUANDO O SEU RONRONA?", None, GOLD, INK, 54)


EP = dict(
    end=END, title=("COMO O GATO", "RONRONA?"), counter=counter, fstop=3.2,
    shots=[(0, "sofa", (0.10, 0, 1.40), 6.0, -5, 9), (T_NUM, "sofa", (0.12, 0, 1.38), 5.7, 6, 9), (T_NUM + 1.0, "sofa", (0.22, 0, 1.34), 5.4, 10, 8), (T_IN, "sofa", (0.28, 0, 1.32), 5.2, 14, 8), (T_IN, "garganta", (0, 0, 1.60), 4.9, -4, 5, "cut"), (T_PAD, "garganta", (0, 0, 1.60), 4.6, 3, 5), (T_TEST, "garganta", (0, 0, 1.60), 4.4, 5, 5),
           (T_TEST, "teste", (0.0, 0, 1.30), 5.6, -5, 9, "cut"), (T_LAP, "teste", (0.0, 0, 1.30), 5.3, 5, 9), (T_LAP, "colo", (0, 0, 1.50), 5.4, -4, 6, "cut"), (T_CARD - 0.1, "colo", (0, 0, 1.50), 5.1, 4, 6), (T_CARD + 1.2, "colo", (0, 0, 0.95), 7.9, 4, 6)],
    caps=[(0.0, "ENCOSTA O OUVIDO AQUI"), (2.2, "DE ONDE SAI ESSE MOTORZINHO?", GOLD, INK), (T_NUM, "ELE TREME SEM PARAR"), (T_NUM + 2.2, "DE 25 A 30 VEZES POR SEGUNDO"), (T_IN, "VEM DA GARGANTA, NA RESPIRAÇÃO"), (T_IN + 2.6, "MAS BICHO PEQUENO FAZ SOM FINO…"), (T_PAD, "O SEGREDO: DUAS ALMOFADINHAS", GOLD, INK), (T_PAD + 2.6, "ELAS PESAM E DEIXAM TUDO LENTO"), (T_TEST, "CIENTISTAS SOPRARAM SÓ AR"), (T_AIR + 0.4, "E A GARGANTA RONRONOU!", GOLD, INK), (T_MAYBE, "O MÚSCULO AJUDA? NÃO SE SABE"), (T_LAP, "E O SEU, RONRONA QUANDO?"), (T_LAP + 2.4, "A, B OU C?", GOLD, INK)],
    tags=[(0.6, T_NUM, "c", "PRRR", GOLD, INK, 0, 36), (T_IN + 0.6, T_PAD, "f", "PREGAS DA VOZ", CREAM, INK, 0, 28), (T_PAD + 0.9, T_TEST, "p", "ATÉ 4 mm", GOLD, INK, 0, 32), (T_AIR + 0.2, T_LAP, "m", "PRRR", GOLD, INK, 0, 34), (T_LAP + 0.4, T_CARD, "a", "A: CARINHO", CREAM, INK, 0, 26), (T_LAP + 0.9, T_CARD, "b", "B: COMIDA", CREAM, INK, 0, 26), (T_LAP + 1.4, T_CARD, "c", "C: 5 DA MANHÃ", CREAM, INK, 0, 26)],
    card=(T_CARD, [(GOLD, "25 A 30 POR SEGUNDO", "é a garganta tremendo"), (TEAL, "DUAS ALMOFADINHAS", "deixam a vibração bem lenta"), (RED, "SÓ O AR JÁ BASTOU", "no teste de 2023")], "PRÓXIMO: POR QUE ESSE VIDRO VIRA CUBINHO?"),
    cues=[(0.1, "puff.wav", 0.2), (2.2, "ding.wav", 0.35), *[(0.3 + 0.12 * i, "clonk.wav", 0.05) for i in range(32)], (T_NUM, "zip-up.wav", 0.25), *[(T_NUM + 1.0 + 0.09 * i, "clink.wav", 0.14) for i in range(27)], (T_IN, "puff.wav", 0.35), (T_IN + 2.6, "squeak.wav", 0.35), (T_PAD + 0.35, "boing.wav", 0.35), (T_PAD + 0.5, "boing.wav", 0.35), (T_PAD + 2.6, "ding.wav", 0.3), *[(T_TEST + 0.4 + 1.5 * i, "puff.wav", 0.35) for i in range(6)], (T_AIR + 0.4, "sparkle.wav", 0.4), (T_MAYBE, "clonk.wav", 0.35), (T_LAP, "puff.wav", 0.2), (T_LAP + 0.4, "clink.wav", 0.35), (T_LAP + 0.9, "clink.wav", 0.35), (T_LAP + 1.4, "clink.wav", 0.35), (T_LAP + 2.4, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

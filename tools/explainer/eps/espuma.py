"""CuboLab EP113: "Por que a espuma é sempre branca?" (thousands of clear skins mix all colours). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_WHY, T_ONE, T_MANY, T_RAY, T_MIX, T_DYE, T_SPREAD, T_YOU, T_CARD = 3.8, 6.4, 10.4, 15.0, 19.6, 23.4, 25.2, 30.0, 36.8
PINK = (0.98, 0.34, 0.60)


def foam(name, spots, m, seed, r=(0.055, 0.115), n=70):
    """A heap of little white bubbles filling the ellipsoids in `spots`: (centre, radii, share)."""
    g = random.Random(seed)
    q = []
    for (c, rad, k) in spots:
        for _ in range(int(n * k)):
            while True:
                p = V((g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-1, 1)))
                if 0.45 < p.length < 1:
                    break
            q.append(ball("f", (c[0] + p.x * rad[0], c[1] + p.y * rad[1], c[2] + p.z * rad[2]), g.uniform(*r), m, 12))
        q.append(blob("f0", c, tuple(x * 0.92 for x in rad), m, 24))
    return merge(name, q)


def bottle(name, m, cap):
    return merge(name, [lathe("b0", [(0.0, 0.0), (0.27, 0.0), (0.30, 0.05), (0.30, 0.66), (0.24, 0.80), (0.10, 0.86), (0.0, 0.86)], m, seg=40), lathe("b1", [(0.0, 0.84), (0.12, 0.84), (0.12, 0.96), (0.05, 0.98), (0.05, 1.08), (0.0, 1.08)], cap, seg=24), box("b2", (-0.235, 0, 1.08), (0.53, 0.09, 0.07), cap, 0.02), blob("b3", (0, -0.285, 0.36), (0.17, 0.035, 0.17), cap, 24)])


def build(st):
    M = st.M
    O = {}
    wh = mat("foamw", (0.97, 0.97, 0.98), 0.75)
    pk = mat("pinks", PINK, 0.18)
    # ---- pink shampoo, white foam
    st.set("banho", 5.6, 4.4, (0.62, 0.80, 0.82), (0.36, 0.62, 0.72))
    ti = mat("tilel", (0.80, 0.90, 0.92), 0.4)
    for k in range(7):
        box("tl", (-2.7 + 0.9 * k, 2.17, 2.4), (0.03, 0.02, 4.8), ti, 0.0)
    for k in range(6):
        box("tl", (0, 2.17, 0.45 + 0.9 * k), (5.6, 0.02, 0.03), ti, 0.0)
    O["you"] = Boneco(M, you=True, s=1.75)
    O["fh"] = foam("fh", [((0, 0.0, 0.47), (0.27, 0.25, 0.17), 1.0), ((-0.21, -0.02, 0.36), (0.10, 0.18, 0.12), 0.35), ((0.21, -0.02, 0.36), (0.10, 0.18, 0.12), 0.35), ((0.05, 0, 0.66), (0.12, 0.12, 0.11), 0.3)], wh, 2)
    O["bot"] = bottle("bot", pk, M["white"])
    O["fly"] = [foam("fl%d" % i, [((0, 0, 0), (0.07, 0.07, 0.06), 0.14)], wh, 20 + i, (0.03, 0.06)) for i in range(6)]
    O["glob"] = blob("glob", (0, 0, 0), (0.13, 0.11, 0.09), pk, 28)
    # ---- one bubble alone
    st.set("uma", 5.6, 4.4, (0.82, 0.74, 0.60), (0.94, 0.62, 0.36))
    O["big"] = ball("big", (0, 0, 0), 0.92, glass("skin1", (0.95, 0.98, 1.0), 0.10), 64)
    O["rim"] = ring("rim", (0, 0, 0), 0.915, 0.012, glass("skin2", (1, 1, 1), 0.55), (PI / 2, 0, 0), 80)
    O["hi"] = join("hi", [blob("h0", (-0.42, -0.72, 0.46), (0.15, 0.03, 0.09), M["white"], 20), blob("h1", (-0.22, -0.82, 0.62), (0.05, 0.02, 0.04), M["white"], 14), blob("h2", (0.44, -0.72, -0.44), (0.10, 0.02, 0.05), M["white"], 16)])
    O["y1"] = Boneco(M, you=True, s=1.45)
    # ---- a heap of bubbles hides what is behind it
    st.set("monte", 5.6, 4.6, (0.60, 0.54, 0.62), (0.20, 0.26, 0.46))
    O["duck"] = join("duck", [blob("d0", (0, 0, 0.30), (0.46, 0.34, 0.30), mat("dy", (0.98, 0.76, 0.14), 0.4), 32), ball("d1", (-0.26, -0.05, 0.74), 0.25, mat("dy", (0.98, 0.76, 0.14), 0.4), 28), blob("d2", (-0.50, -0.12, 0.70), (0.13, 0.10, 0.05), mat("db", (0.96, 0.44, 0.14), 0.4), 18), ball("d3", (-0.36, -0.26, 0.82), 0.035, M["eye"], 12), blob("d4", (0.42, 0, 0.48), (0.14, 0.12, 0.10), mat("dy", (0.98, 0.76, 0.14), 0.4), 18)])
    O["duck"].scale = (1.35, 1.35, 1.35)
    bm = mat("bub", (1.0, 1.0, 1.0), 0.35, emit=(0.96, 0.98, 1.0), strength=0.38, clay=0)
    bm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.17
    b0 = ball("bb", (0, 0, 0), 1.0, bm, 20)
    b0.location = (0, 0, -60)
    g = random.Random(8)
    O["bb"] = []
    for i in range(300):
        while True:
            x, z = g.uniform(-1.18, 1.18), g.uniform(0.0, 2.15)
            if (x / 1.22) ** 2 + ((z - 0.2) / 1.95) ** 2 < 1:
                break
        r = g.uniform(0.10, 0.20)
        O["bb"].append((copy(b0), V((x, -0.55 - g.uniform(0, 0.85), max(r + 0.03, z))), r))
    g2 = random.Random(5)                                         # and a few more in front of the duck's face: it has to be gone
    for x, z in ((-0.52, 1.02), (-0.38, 1.10), (-0.24, 1.06), (-0.44, 1.26), (-0.28, 1.28), (-0.58, 1.18), (-0.36, 0.94), (-0.14, 1.18), (-0.50, 1.36), (-0.18, 0.92), (-0.34, 1.20), (-0.46, 1.12)):
        for y in (-0.75, -1.05, -1.30):
            O["bb"].append((copy(b0), V((x + g2.uniform(-0.05, 0.05), y, z + g2.uniform(-0.05, 0.05))), g2.uniform(0.13, 0.18)))
    O["ray"] = []
    for i, c in enumerate(((0.96, 0.26, 0.20), (0.99, 0.78, 0.16), (0.24, 0.72, 0.36), (0.26, 0.46, 0.94))):
        m = mat("ray%d" % i, c, 0.4, emit=c, strength=0.9)
        P = [V((-1.55, -1.75, 2.75 - 0.16 * i)), V((-0.62 + 0.10 * i, -1.62, 1.75 - 0.14 * i))]
        for k in range(6):
            P.append(V((g.uniform(-0.75, 0.75), -1.64 - 0.02 * i, g.uniform(0.40, 1.70))))
        P.append(V((1.55, -1.85, 0.70 + 0.55 * i)))
        O["ray"].append((tube("ry", [(0, 0, 0)] * 40, 0.026, m), P))
    # ---- every colour of light together
    st.set("cores", 5.6, 4.4, (0.30, 0.28, 0.40), (0.10, 0.11, 0.22), light=0.8)
    O["lt"] = [ball("lt%d" % i, (0, 0, 0), 0.40, mat("lt%d" % i, c, 0.5, emit=c, strength=1.1), 36) for i, c in enumerate(((0.96, 0.20, 0.16), (0.20, 0.78, 0.30), (0.20, 0.36, 0.98)))]
    O["wt"] = ball("wt", (0, 0, 0), 0.60, mat("wt", (1, 1, 1), 0.5, emit=(1, 1, 1), strength=1.3), 40)
    # ---- one pink drop for a hundred bubbles
    st.set("gota", 5.6, 4.4, (0.86, 0.78, 0.66), (0.34, 0.58, 0.60))
    O["dm"] = tint("dyem")
    b1 = ball("dd", (0, 0, 0), 1.0, O["dm"], 24)
    O["dd"] = [copy(b1) for _ in range(90)]
    b1.location = (0, 0, -60)
    O["drop"] = lathe("drp", [(0.46 * math.sin(a) * math.sin(a / 2) ** 1.5, 0.20 + 0.62 * math.cos(a)) for a in [PI - PI * k / 30 for k in range(31)]], pk, seg=48)
    # ---- what would you make of it?
    st.set("voce", 5.6, 4.4, (0.62, 0.80, 0.82), (0.96, 0.62, 0.66))
    O["y2"] = Boneco(M, you=True, s=2.0)
    O["fx"] = [foam("fx0", [((0, -0.19, 0.0), (0.19, 0.09, 0.13), 0.8), ((0, -0.20, -0.14), (0.11, 0.08, 0.10), 0.35)], wh, 31, (0.035, 0.07)),
               foam("fx1", [((0, 0.0, 0.52), (0.07, 0.24, 0.13), 0.5), ((0, -0.05, 0.66), (0.06, 0.19, 0.10), 0.4), ((0, -0.08, 0.78), (0.05, 0.12, 0.08), 0.3)], wh, 32, (0.035, 0.07)),
               foam("fx2", [((sx * (0.17 + 0.03 * k), 0.0, 0.44 + 0.11 * k), (0.08 - 0.018 * k, 0.08 - 0.018 * k, 0.08), 0.22) for sx in (-1, 1) for k in range(3)], wh, 33, (0.03, 0.055))]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "banho":
        k = S(t * 8)
        Y = O["you"].set((-0.28, 0.10, 0.03), 0.10, armL=(2.75 + 0.12 * k, -0.02), armR=(2.75 - 0.12 * k, -0.02), look=(0.35 if t > 1.6 else 0.0, -0.05), mouth="smile" if t < T_WHY else "flat", brow=0.2 if t < T_WHY else 0.8, eyes=1.0, t=t, arrow=False)
        O["fh"].matrix_basis = Y.M @ Y.B @ Y.H @ cena.Matrix.Diagonal((1 + 0.03 * k, 1, 1 - 0.03 * k, 1))
        show(O["fh"], True)
        put(O["bot"], (0.98, -0.45, 0.03), (0, 0, 0.12 * S(t * 1.3)), 1.18)
        q = t * 0.6 % 1.0                                         # it drips beside the bottle, lands and spreads
        z = max(0.075, 1.19 - 2.9 * q * q)
        f = smooth((q - 0.62) / 0.10)
        put(O["glob"], (0.98 - 0.525, -0.45, lerp(z, 0.040, f)), None, tuple(0.72 * min(1.0, 7 * q) * c * (1 - smooth((q - 0.80) / 0.18)) + 1e-4 for c in (lerp(0.85, 1.25, f), lerp(0.85, 1.25, f), lerp(1.15, 0.30, f))))
        for i, o in enumerate(O["fly"]):
            u = (t * 0.35 + i / 6) % 1
            put(o, (-0.28 + 0.95 * S(2.4 * i + 1.2 * u), -0.50 - 0.1 * (i % 3), 1.75 + 0.95 * u), None, 0.9 * min(1.0, 5 * u, 5 * (1 - u)))
        return {"pts": {"b": (0.98, -0.8, 1.48), "f": (-0.62, -0.7, 2.42)}}
    if w == "uma":
        a = t - T_ONE
        c = V((0.0, -0.75, 1.55 + 0.06 * S(t * 2)))
        k = pop(a, 0.05, 0.5)
        for o in (O["big"], O["hi"]):
            put(o, c, None, (k * (1 + 0.02 * S(t * 4)), k, k * (1 - 0.02 * S(t * 4))))
        put(O["rim"], c, None, k)
        O["y1"].set((0.0, 0.70, 0.03), 0.0, armL=(2.5, 0.4 + 0.2 * S(t * 8)), armR=(0.3, 0.2), look=(0, 0.05), mouth="smile", t=t, arrow=False)
        return {"pts": {}, "a": a}
    if w == "monte":
        a = t - T_MANY
        put(O["duck"], (0.05, 0.35, 0.03 + 0.03 * abs(S(t * 3))))
        for i, (o, p, r) in enumerate(O["bb"]):
            t0 = 0.5 + 0.35 * (i / 12) if i < 12 else 1.4 + 2.4 * (i - 12) / 288 if i < 300 else 2.7 + 0.03 * (i - 300)
            put(o, p, None, r * pop(a, t0, 0.25))
        for i, (o, P) in enumerate(O["ray"]):
            b = (t - T_RAY - 0.25 * i) / 1.7
            L = [0.0]
            for p, q in zip(P, P[1:]):
                L.append(L[-1] + (q - p).length)

            def at(s):
                s = min(L[-1], max(0.0, s))
                for j in range(len(P) - 1):
                    if s <= L[j + 1]:
                        return P[j].lerp(P[j + 1], (s - L[j]) / (L[j + 1] - L[j]))
                return P[-1]
            hd = L[-1] * max(0.0, b)
            if b > 0:
                n = 40
                s1 = min(L[-1], hd)
                retube(o, [at(s1 * k / (n - 1)) for k in range(n)])
            put(o, None, None, 1.0 if b > 0 else 0.0)
        n = 1 if a < 0.9 else 12 if a < 1.4 else int(12 + 988 * smooth((a - 1.4) / 2.4))
        return {"pts": {}, "n": n, "a": a, "ray": t > T_RAY}
    if w == "cores":
        a = t - T_MIX
        k = smooth((a - 0.9) / 1.3)
        for i, o in enumerate(O["lt"]):
            b = 2 * PI * i / 3 + 2.6 * a + PI / 2
            r = 0.92 * (1 - k)
            put(o, (r * C(b), -0.1 - 0.15 * S(b), 1.62 + r * S(b)), None, pop(a, 0.05 + 0.12 * i, 0.3) * (1 - 0.9 * smooth((k - 0.75) / 0.25)))
        put(O["wt"], (0, -0.1, 1.62), None, smooth((k - 0.70) / 0.30) * (1 + 0.04 * S(t * 5)) * 1.25)
        return {"pts": {}, "k": k}
    if w == "gota":
        a, b = t - T_DYE, t - T_SPREAD
        k = smooth(b / 1.8)
        put(O["drop"], (0, -0.2, 1.50 + 0.05 * S(t * 3)), None, pop(a, 0.05, 0.35) * (1 - smooth(b / 0.35)) * 1.2)
        for i, o in enumerate(O["dd"]):
            x, z = i % 9, i // 9
            home = V((-1.16 + 0.29 * x, -0.2, 0.32 + 0.265 * z))
            u = smooth((b - 0.006 * i) / 1.5)
            p = V((0, -0.2, 1.50)).lerp(home, u)
            c = tuple(lerp(q, r, min(1.0, u ** 0.6)) for q, r in zip(PINK, (0.965, 0.925, 0.942)))
            o.color = (*c, 1)
            put(o, p + V((0, 0, 0.015 * S(t * 3 + i))), None, (0.05 + 0.085 * u) if b > 0.05 else 0.0)
        return {"pts": {"g": (0.75, -0.6, 1.62)}, "b": b, "k": k}
    if w == "voce":
        a = t - T_YOU
        j = min(2, int(a / 1.75)) if t < T_CARD else 0
        q = a - 1.75 * j if t < T_CARD else 9.0
        Y = O["y2"].set((0, 0.15, 0.03), 0.22 * S(t * 1.5), armL=(2.2, 0.5) if j else (0.4, 0.3), armR=(2.2, 0.5) if j else (1.8, 0.05), look=(0, 0.04), mouth="none" if j == 0 else "laugh" if (t * 2) % 1 < 0.5 else "smile", brow=0.4, t=t, arrow=False)
        for i, o in enumerate(O["fx"]):
            o.matrix_basis = Y.M @ Y.B @ Y.H @ cena.Matrix.Scale(max(1e-4, pop(q, 0.0, 0.3) if i == j else 0.0), 4)
            show(o, i == j)
        return {"pts": {}, "j": j}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "banho":
        return ("ROSA NO FRASCO, BRANCA AQUI", None, CREAM, INK, 48) if t < T_WHY else ("CADÊ O ROSA?", None, RED, CREAM)
    if w == "uma":
        return ("1 BOLHA: DÁ PRA VER ATRAVÉS", None, CREAM, INK, 48)
    if w == "monte":
        n = row["n"]
        return ("1 BOLHA", None) if n == 1 else (("MILHARES DE BOLHAS" if n >= 1000 else f"{n} BOLHAS"), None, CREAM if n < 1000 else TEAL, INK if n < 1000 else CREAM)
    if w == "cores":
        return ("VERMELHO + VERDE + AZUL", None, CREAM, INK, 52) if row["k"] < 0.85 else ("= LUZ BRANCA", None, CREAM, INK)
    if w == "gota":
        return ("O CORANTE ESTÁ AÍ", None, RED, CREAM) if row["b"] < 1.2 else ("SÓ QUE ESPALHADO DEMAIS", None, CREAM, INK, 52)
    return (["BARBA?", "MOICANO?", "CHIFRINHO?"][row["j"]], None, GOLD, INK)


EP = dict(
    end=END, title=("POR QUE A ESPUMA", "É SEMPRE BRANCA?"), counter=counter, fstop=3.2,
    shots=[(0, "banho", (0.16, 0, 1.45), 5.2, -5, 8), (T_ONE, "banho", (0.14, 0, 1.50), 4.8, 4, 8), (T_ONE, "uma", (0, 0, 1.40), 5.0, -4, 5, "cut"), (T_MANY, "uma", (0, 0, 1.42), 4.6, 4, 5),
           (T_MANY, "monte", (0, 0, 1.32), 5.3, -5, 8, "cut"), (T_RAY, "monte", (0, 0, 1.32), 5.0, 3, 8), (T_MIX, "monte", (0, 0, 1.40), 5.4, 5, 7), (T_MIX, "cores", (0, 0, 1.55), 5.0, -4, 5, "cut"), (T_DYE, "cores", (0, 0, 1.55), 4.7, 4, 5),
           (T_DYE, "gota", (0, 0, 1.45), 5.6, -4, 6, "cut"), (T_YOU, "gota", (0, 0, 1.45), 5.3, 4, 6), (T_YOU, "voce", (0, 0, 1.52), 5.0, -4, 5, "cut"), (T_CARD - 0.1, "voce", (0, 0, 1.52), 4.7, 4, 5), (T_CARD + 1.2, "voce", (0, 0, 1.00), 8.0, 4, 5)],
    caps=[(0.0, "O SHAMPOO É ROSA"), (1.8, "E A ESPUMA? BRANCA!", GOLD, INK), (T_WHY, "PRA ONDE FOI A COR?"), (T_ONE, "UMA BOLHA É QUASE INVISÍVEL"), (T_MANY, "MAS EMPILHE MILHARES…"), (T_MANY + 2.8, "SUMIU O PATO!", GOLD, INK), (T_RAY, "A LUZ ENTRA E BATE EM TUDO"), (T_RAY + 2.2, "E SAI TODA MISTURADA"), (T_MIX, "TODAS AS CORES JUNTAS…"), (T_MIX + 2.0, "O OLHO VÊ BRANCO", GOLD, INK), (T_DYE, "E O ROSA DO SHAMPOO?"), (T_SPREAD + 1.0, "TEM TÃO POUCO QUE NEM APARECE"), (T_YOU, "AGORA A PERGUNTA SÉRIA"), (T_YOU + 1.75, "O QUE VOCÊ FAZ COM A ESPUMA?", GOLD, INK)],
    tags=[(0.5, T_ONE, "b", "ROSA", RED, CREAM, 0, 36), (1.8, T_ONE, "f", "BRANCA", CREAM, INK, 0, 34), (T_DYE + 0.5, T_SPREAD + 0.2, "g", "1 GOTA", RED, CREAM, 0, 36)],
    card=(T_CARD, [(TEAL, "MILHARES DE BOLHINHAS", "cada uma quase transparente"), (GOLD, "A LUZ SAI MISTURADA", "todas as cores juntas = branco"), (RED, "A COR CONTINUA LÁ", "só que espalhada demais")], "PRÓXIMO: COMO O GATO RONRONA?"),
    cues=[(0.1, "squeak.wav", 0.25), (0.9, "squeak.wav", 0.22), (1.8, "ding.wav", 0.35), (T_WHY, "clonk.wav", 0.3), (T_ONE, "boing.wav", 0.35), *[(T_MANY + 0.5 + 0.12 * i, "drip.wav", 0.22) for i in range(24)], (T_MANY + 2.8, "ding.wav", 0.35), *[(T_RAY + 0.25 * i, "zip-up.wav", 0.25) for i in range(4)], (T_MIX, "power-up.wav", 0.35), (T_MIX + 2.0, "sparkle.wav", 0.45), (T_DYE, "drip.wav", 0.5), (T_SPREAD, "splash.wav", 0.35), (T_SPREAD + 1.0, "ding.wav", 0.3), *[(T_YOU + 1.75 * i, "puff.wav", 0.4) for i in range(3)], (T_YOU + 1.75, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

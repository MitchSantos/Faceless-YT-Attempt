"""CuboLab EP185: "Por que a neve deixa tudo em silêncio?" (full of little holes). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_FLOCO, T_ENGOLE, T_ESTUDIO, T_GELO, T_ASK, T_CARD = 4.2, 7.8, 13.8, 20.0, 26.0, 32.4, 36.8


def house(M, x, y, wall, roof, s=1.0, snow=None):
    """A clay house; returns the snow cap (or None)."""
    box("h0", (x, y, 0.45 * s), (0.95 * s, 0.7 * s, 0.90 * s), wall, 0.02)
    prism("h1", [(-0.60 * s, 0), (0.60 * s, 0), (0, 0.50 * s)], 0.84 * s, roof, (x, y, 0.90 * s), 0.02)
    box("h2", (x - 0.22 * s, y - 0.36 * s, 0.30 * s), (0.22 * s, 0.03, 0.56 * s), mat("wood", (0.50, 0.32, 0.20), 0.8), 0.01)
    box("h3", (x + 0.20 * s, y - 0.36 * s, 0.52 * s), (0.28 * s, 0.03, 0.26 * s), mat("winy", (1.0, 0.82, 0.42), 0.4, emit=(1, 0.7, 0.25), strength=0.25), 0.01)
    if snow:
        P = [(-0.68 * s, -0.03 * s), (-0.60 * s, 0.10 * s), (0, 0.63 * s), (0.60 * s, 0.10 * s), (0.68 * s, -0.03 * s), (0.60 * s, -0.01 * s), (0, 0.49 * s), (-0.60 * s, -0.01 * s)]
        return prism("h4", P, 0.94 * s, snow, (x, y, 0.92 * s), 0.03)
    return None


def flake(m, r=0.1, d=0.02):
    """A six-armed snow crystal, standing up."""
    q = []
    for k in range(6):
        a = k * PI / 3
        q.append(tube("f0", [(0, 0, 0), (r * math.sin(a), 0, r * math.cos(a))], d * 0.5, m))
        for s in (-1, 1):
            b = a + s * 0.75
            p = (0.58 * r * math.sin(a), 0, 0.58 * r * math.cos(a))
            q.append(tube("f1", [p, (p[0] + 0.34 * r * math.sin(b), 0, p[2] + 0.34 * r * math.cos(b))], d * 0.42, m))
    return merge("fl", q)


def build(st):
    M = st.M
    O = {}
    sn = mat("snowm", (0.80, 0.84, 0.90), 0.95)
    ye = (1.0, 0.74, 0.14)
    wv = mat("wavg", ye, 0.4, emit=ye, strength=0.25)
    # ---- the street, first loud, then white
    st.set("rua", 6.0, 4.8, (0.52, 0.52, 0.54), (0.54, 0.70, 0.84))
    O["cap"] = [house(M, -0.72, 1.05, mat("wa", (0.86, 0.48, 0.36), 0.9), mat("ra", (0.40, 0.26, 0.26), 0.9), 1.0, sn), house(M, 0.62, 1.15, mat("wb", (0.38, 0.62, 0.66), 0.9), mat("ra", (0.40, 0.26, 0.26), 0.9), 1.12, sn)]
    O["gr"] = [box("sg", (0, 0.2, 0.05), (5.6, 4.2, 0.10), sn, 0.02), blob("s0", (-0.95, 0.35, 0.05), (0.42, 0.26, 0.20), sn, 26), blob("s1", (1.05, 0.40, 0.05), (0.38, 0.28, 0.24), sn, 26)]
    O["you"] = Boneco(M, you=True, s=1.05)
    O["sc"] = ring("sc", (0, 0, 0), 0.13, 0.075, mat("redk", (0.88, 0.16, 0.14), 0.9), (0, 0, 0), 30)
    O["no"] = [join("nt", [blob("n0", (0, 0, 0), (0.060, 0.03, 0.046), M["dark"], 14), box("n1", (0.050, 0, 0.115), (0.018, 0.02, 0.23), M["dark"], 0.0), box("n2", (0.090, 0, 0.215), (0.090, 0.02, 0.035), M["dark"], 0.0)]) for _ in range(7)]
    O["fk"] = [flake(M["white"], 0.052, 0.016) for _ in range(38)]
    # ---- flakes don't fit together
    st.set("flocos", 6.0, 4.8, (0.80, 0.68, 0.52), (0.20, 0.28, 0.46))
    ic = mat("icem", (0.70, 0.82, 0.94), 0.5)
    r = random.Random(8)
    O["big"] = []
    for i in range(34):
        o = flake(ic, r.uniform(0.20, 0.27), 0.06)
        O["big"].append((o, (-1.12 + 0.32 * (i % 8) + (0.15 if (i // 8) % 2 else 0) + r.uniform(-0.04, 0.04), r.uniform(-0.05, 0.30), 0.22 + 0.27 * (i // 8) + r.uniform(-0.04, 0.04)), r.uniform(0, PI), r.uniform(-0.5, 0.5)))
    O["air"] = [ball("ai", (0, 0, 0), 0.05, tint("airm", 0.25, False), 14) for _ in range(18)]
    # ---- sound goes in and doesn't come out
    st.set("engole", 6.0, 4.8, (0.80, 0.84, 0.90), (0.30, 0.42, 0.60))
    O["b3"] = Boneco(M, you=True, s=1.05)
    O["sc3"] = ring("sc", (0, 0, 0), 0.13, 0.075, mat("redk", (0.88, 0.16, 0.14), 0.9), (0, 0, 0), 30)
    q = []
    for i in range(46):
        q.append(blob("sw", (0.86 + r.uniform(-0.16, 0.50), r.uniform(-0.45, 0.9), r.uniform(0.02, 1.55)), (r.uniform(0.13, 0.22),) * 3, sn, 18))
    O["bank"] = q
    O["pt"] = [ball("pt", (0, 0, 0), 0.050, wv, 16) for _ in range(20)]
    # ---- like the foam on a studio wall
    st.set("estudio", 6.0, 4.8, (0.36, 0.30, 0.34), (0.30, 0.28, 0.34))
    fo = mat("foamg", (0.40, 0.42, 0.50), 0.95)
    for ix in range(7):
        for iz in range(6):
            x, z = -1.08 + 0.36 * ix, 0.28 + 0.36 * iz
            mesh("pyr", [(x - 0.17, 1.20, z - 0.17), (x + 0.17, 1.20, z - 0.17), (x + 0.17, 1.20, z + 0.17), (x - 0.17, 1.20, z + 0.17), (x, 0.94, z)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], fo)
    O["mic"] = join("mic", [cyl("m0", (0, 0, 0.0), 0.020, 1.05, M["dark"], 16), cyl("m1", (0, 0, -0.52), 0.18, 0.03, M["dark"], 30), blob("m2", (0, 0, 0.60), (0.095, 0.095, 0.13), mat("micg", (0.62, 0.64, 0.68), 0.4), 24)])
    O["b4"] = Boneco(M, shirt=3, skin=3, hair=1, long_hair=True, s=1.18)
    O["w4"] = [tube("wv", [(0, 0, 0)] * 13, 0.022, wv) for _ in range(6)]
    # ---- old hard snow
    st.set("gelo", 6.0, 4.8, (0.80, 0.84, 0.90), (0.72, 0.62, 0.78))
    box("ic", (0.86, 0.25, 0.80), (0.46, 1.3, 1.56), mat("icew", (0.62, 0.78, 0.90), 0.12), 0.05)
    for x, z, a in ((0.66, 1.2, 0.5), (0.70, 0.6, -0.4), (0.80, 0.9, 0.9)):
        box("cr", (x, -0.405, z), (0.012, 0.012, 0.36), M["white"], 0.0, 0.0).rotation_euler = (0, a, 0)
    O["b5"] = Boneco(M, you=True, s=1.05)
    O["sc5"] = ring("sc", (0, 0, 0), 0.13, 0.075, mat("redk", (0.88, 0.16, 0.14), 0.9), (0, 0, 0), 30)
    O["p5"] = [ball("pt", (0, 0, 0), 0.050, wv, 16) for _ in range(20)]
    return O


def scarf(o, b, s):
    p = b.at((0, 0.0, 0.015))
    put(o, tuple(p), None, 1.55 * s)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "rua":
        y = t - T_ASK
        k = smooth((t - 1.3) / 0.9) if y < 0 else 1.0
        for i, o in enumerate(O["cap"]):
            put(o, None, None, k if k > 0.01 else 0.0)
        for i, o in enumerate(O["gr"]):
            show(o, k > 0.02)
            if i:
                o.scale = (max(1e-3, k),) * 3
            else:
                o.location.z = lerp(-0.06, 0.05, k)
        b = O["you"].set((0.02, -0.25, 0.03 + 0.07 * k), 0.05 * S(t), armL=(0.2, 0.25), armR=(0.2, 0.25) if k < 0.5 or y > 0 else (2.45, 0.12), look=(0.25 * S(t * 1.1), 0.1), mouth="flat" if t < 1.3 else "o" if y < 0 else "smile", brow=-0.3 if t < 1.3 else 0.8, t=t, arrow=y > 0 or t > T_GUESS)
        scarf(O["sc"], b, 1.05)
        for i, o in enumerate(O["no"]):                         # the noise of the street, until the snow comes
            u = (t * 0.8 + i / 7) % 1
            sd = -1 if i % 2 else 1
            put(o, (sd * lerp(0.35, 1.05, u), -0.35, 0.75 + 0.85 * u + 0.06 * S(t * 9 + i)), (0, 0.3 * S(t * 7 + i), 0), 1.25 * S(PI * u) * (1 - smooth((t - 1.2) / 0.6)) if y < 0 else 0.0)
        for i, o in enumerate(O["fk"]):
            r = random.Random(i)
            v = (t * (0.16 + 0.05 * r.random()) + r.random()) % 1
            z = lerp(2.75, 0.10, v)
            put(o, (r.uniform(-1.25, 1.25) + 0.07 * S(t * 1.2 + i), r.uniform(-0.7, 0.8), z), (0, t * 0.6 + i, 0.4 * S(t + i)), (1.0 if t > 0.8 + 1.0 * (1 - z / 2.75) or y > 0 else 0.0))
        return {"pts": {}, "g": t - T_GUESS, "y": y, "k": k}
    if w == "flocos":
        a = t - T_FLOCO
        for i, (o, p, an, tl) in enumerate(O["big"]):
            u = smooth((a - 0.055 * i) / 0.5)
            put(o, (p[0], p[1], p[2] + 1.9 * (1 - u)), (0, an + 1.4 * (1 - u), tl), 1.0 if a > 0.055 * i else 0.0)
        for i, o in enumerate(O["air"]):
            r = random.Random(i + 5)
            g = 0.5 + 0.5 * S(t * 3 + i)
            o.color = (0.98, 0.74 + 0.1 * g, 0.26, 1)
            put(o, (r.uniform(-1.0, 1.0), -0.12, 0.28 + 1.0 * r.random()), None, pop(a, 2.7 + 0.07 * i, 0.3) * (0.85 + 0.2 * g))
        return {"pts": {"a": (0.0, -0.4, 0.70)}, "a": a}
    if w == "engole":
        a = t - T_ENGOLE
        b = O["b3"].set((-0.66, 0.0, 0.03), PI / 2 * 0.72, armL=(1.9, -0.25) if a % 2.4 < 0.8 else (0.2, 0.2), armR=(1.9, -0.25) if a % 2.4 < 0.8 else (2.5, 0.1), mouth="laugh" if a % 2.4 < 0.8 else "o", brow=0.8, t=t, arrow=False)
        scarf(O["sc3"], b, 1.05)
        for i, o in enumerate(O["pt"]):
            r = random.Random(i)
            u = (a % 2.4 - 0.10 - 0.030 * i) / 1.8
            z0, z1 = 0.92, 0.92 + 0.75 * (r.random() - 0.5)
            back = i % 5 < 2                                    # two in five come back, three stay in
            if u < 0 or u > 1:
                put(o, (0, 0, -5), None, 0.0)
                continue
            if u < 0.45:
                p = (lerp(-0.22, 0.66, u / 0.45), -0.42, lerp(z0, z1, u / 0.45))
                s = 1.0
            elif back:
                v = (u - 0.45) / 0.55
                p = (lerp(0.66, -0.35, v), -0.42, z1 + 0.5 * (r.random() - 0.4) * v)
                s = 1 - smooth((v - 0.75) / 0.25)
            else:
                v = (u - 0.45) / 0.55
                p = (0.66 + 0.10 * v, -0.42 + 0.25 * v, z1 + 0.05 * S(v * 20))
                s = 1 - smooth(v / 0.6)
            put(o, p, None, s)
        return {"pts": {"n": (0.92, -0.6, 0.34)}, "a": a}
    if w == "estudio":
        a = t - T_ESTUDIO
        O["b4"].set((0.30, 0.15, 0.03), -0.50, armL=(0.3, 0.3 + 0.1 * S(t * 3)), armR=(0.3, 0.3 - 0.1 * S(t * 3)), mouth="laugh" if S(t * 5) > -0.3 else "o", look=(0, 0.05), tilt=0.10 * S(t * 2.5), brow=0.5, t=t, arrow=False)
        put(O["mic"], (-0.42, -0.25, 0.57), None, 1.0)
        for i, o in enumerate(O["w4"]):
            u = (a * 0.5 + i / 6) % 1
            rr = 0.25 + 1.0 * u
            P = [(0.12 + rr * S(q), 0.10 + 0.6 * u, 1.10 + rr * C(q) * 0.9) for q in [-1.1 + 2.2 * j / 12 for j in range(13)]]
            retube(o, P, [max(1e-3, (1 - u) * smooth(u / 0.1))] * 13)
        return {"pts": {"e": (0.72, -0.5, 1.98)}, "a": a}
    if w == "gelo":
        a = t - T_GELO
        b = O["b5"].set((-0.66, 0.0, 0.03), PI / 2 * 0.72, armL=(1.9, -0.25) if a % 2.4 < 0.8 else (0.2, 0.2), armR=(1.9, -0.25) if a % 2.4 < 0.8 else (2.5, 0.1), mouth="laugh" if a % 2.4 < 0.8 else "o", brow=0.8, t=t, arrow=False)
        scarf(O["sc5"], b, 1.05)
        for i, o in enumerate(O["p5"]):
            r = random.Random(i)
            u = (a % 2.4 - 0.10 - 0.030 * i) / 1.8
            z0, z1 = 0.92, 0.92 + 0.75 * (r.random() - 0.5)
            if u < 0 or u > 1:
                put(o, (0, 0, -5), None, 0.0)
                continue
            if u < 0.45:
                p, s = (lerp(-0.22, 0.58, u / 0.45), -0.42, lerp(z0, z1, u / 0.45)), 1.0
            else:
                v = (u - 0.45) / 0.55
                p, s = (lerp(0.58, -0.35, v), -0.42, z1 + 0.8 * (z1 - z0) * v), 1 - smooth((v - 0.8) / 0.2)
            put(o, p, None, s)
        return {"pts": {"i": (0.90, -0.6, 0.30)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "rua":
        if row["y"] > 0:
            return ("JÁ VIU OU QUER VER?", None, GOLD, INK, 56)
        if row["g"] > 0:
            return (["TODO MUNDO SAIU?", "MEU OUVIDO CONGELOU?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 54)
        return ("QUE BARULHO!", None, RED, CREAM, 62) if t < 1.6 else ("…", None, CREAM, INK, 80)
    if w == "flocos":
        return ("OS FLOCOS NÃO SE ENCAIXAM", None, CREAM, INK, 48) if row["a"] < 2.8 else ("SOBRA MUITO BURAQUINHO", None, GOLD, INK, 52)
    if w == "engole":
        return ("O SOM ENTRA…", None, CREAM, INK, 60) if row["a"] < 2.4 else ("CERCA DE 60% NÃO VOLTA", None, TEAL, CREAM, 52)
    if w == "estudio":
        return ("IGUAL ESPUMA DE ESTÚDIO", None, GOLD, INK, 50)
    return ("VIROU GELO? O SOM VOLTA!", None, RED, CREAM, 48)


EP = dict(
    end=END, title=("POR QUE A NEVE DEIXA", "TUDO EM SILÊNCIO?"), counter=counter, fstop=4.0,
    shots=[(0, "rua", (0, 0, 1.18), 4.0, -4, 6), (T_GUESS, "rua", (0, 0, 1.18), 3.8, 4, 6), (T_FLOCO, "rua", (0, 0, 1.18), 3.7, 2, 6), (T_FLOCO, "flocos", (0, 0, 1.06), 3.8, -3, 5, "cut"), (T_ENGOLE, "flocos", (0, 0, 1.00), 3.3, 3, 5), (T_ENGOLE, "engole", (0, 0, 1.12), 3.9, -4, 6, "cut"), (T_ESTUDIO, "engole", (0, 0, 1.10), 3.7, 3, 6), (T_ESTUDIO, "estudio", (0, 0, 1.14), 3.8, -4, 5, "cut"), (T_GELO, "estudio", (0, 0, 1.14), 3.6, 3, 5),
           (T_GELO, "gelo", (0, 0, 1.12), 3.9, -4, 6, "cut"), (T_ASK, "gelo", (0, 0, 1.10), 3.7, 3, 6), (T_ASK, "rua", (0, 0, 1.18), 3.9, 4, 6, "cut"), (T_CARD - 0.1, "rua", (0, 0, 1.18), 3.8, -3, 6), (T_CARD + 1.2, "rua", (0, 0, 0.80), 7.2, -3, 6)],
    caps=[(0.0, "A RUA É BARULHENTA"), (1.6, "NEVOU… E SUMIU O SOM", GOLD, INK), (T_GUESS, "CADÊ O BARULHO?"), (T_FLOCO, "OLHA A NEVE DE PERTO"), (T_FLOCO + 2.8, "CHEIOS DE AR", TEAL, CREAM), (T_ENGOLE, "GRITA PRA ELA"), (T_ENGOLE + 2.4, "O SOM SE PERDE LÁ DENTRO", GOLD, INK), (T_ESTUDIO, "PARECE UMA SALA DE GRAVAÇÃO"), (T_ESTUDIO + 2.8, "BURAQUINHO TAMBÉM", TEAL, CREAM),
          (T_GELO, "E A NEVE VELHA, DURA?"), (T_GELO + 2.6, "LISA E DURA: BATE E VOLTA", GOLD, INK), (T_ASK, "E VOCÊ, NEVE…")],
    tags=[(T_FLOCO + 3.4, T_ENGOLE, "a", "AR", GOLD, INK, 0, 30), (T_ENGOLE + 0.4, T_ESTUDIO, "n", "NEVE FOFA", CREAM, INK, 0, 26), (T_ESTUDIO + 0.6, T_GELO, "e", "ESPUMA", CREAM, INK, 0, 26), (T_GELO + 0.4, T_ASK, "i", "NEVE GELADA E DURA", CREAM, INK, 0, 22)],
    card=(T_CARD, [(TEAL, "NEVE FOFA TEM BURAQUINHO", "cheio de ar"), (GOLD, "O SOM ENTRA E SE PERDE", "cerca de 60% não volta"), (RED, "DURA, ELA REBATE", "e o silêncio acaba")], "PRÓXIMO: POR QUE 1 MINUTO TEM 60 SEGUNDOS?"),
    cues=[(0.1, "crowd_walk.wav", 0.18), (0.5, "clonk.wav", 0.2), (1.4, "puff.wav", 0.35), (T_GUESS, "squeak.wav", 0.12), (T_GUESS + 1.8, "clonk.wav", 0.14), (T_FLOCO + 0.2, "sparkle.wav", 0.25), (T_FLOCO + 2.8, "ding.wav", 0.3), (T_ENGOLE + 0.1, "boing.wav", 0.35), (T_ENGOLE + 0.9, "puff.wav", 0.25), (T_ENGOLE + 2.5, "boing.wav", 0.35), (T_ENGOLE + 3.3, "puff.wav", 0.25),
          (T_ESTUDIO + 0.3, "ding.wav", 0.25), (T_ESTUDIO + 2.8, "ding.wav", 0.25), (T_GELO + 0.1, "boing.wav", 0.35), (T_GELO + 0.9, "clonk.wav", 0.35), (T_GELO + 2.5, "boing.wav", 0.3), (T_GELO + 3.3, "clonk.wav", 0.35), (T_ASK, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

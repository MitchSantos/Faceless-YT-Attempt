"""CuboLab EP170: "Por que a veia parece azul?" (red light goes in and does not come back). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_SANGUE, T_LUZ, T_VOLTA, T_TRUQUE, T_ASK, T_CARD = 4.2, 7.8, 12.6, 18.6, 24.6, 32.4, 36.8


def veins(name, m, y=-0.31):
    """The lines on the inside of a forearm that stands upright."""
    def soft(P):
        """A smooth line through the points."""
        P = [V((x, y, z)) for x, z in P]
        out = []
        for i in range(len(P) - 1):
            a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
            for j in range(6):
                k = j / 6
                out.append(tuple(0.5 * ((2 * b) + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k * k + (3 * b - a - 3 * c + d) * k ** 3)))
        return out + [tuple(P[-1])]

    q = [tube("v0", soft([(-0.10, -0.62), (-0.13, -0.30), (-0.05, 0.02), (-0.09, 0.34), (-0.05, 0.62)]), 0.030, m),
         tube("v1", soft([(-0.05, 0.02), (0.07, 0.20), (0.10, 0.42), (0.06, 0.62)]), 0.024, m),
         tube("v2", soft([(0.13, -0.62), (0.10, -0.34), (0.15, -0.10), (0.10, 0.20)]), 0.022, m)]
    return q


def build(st):
    M = st.M
    O = {}
    sk, sk2 = mat("skinx", (0.90, 0.66, 0.50), 0.8), mat("skiny", (0.96, 0.76, 0.62), 0.8)
    ve = mat("vein", (0.34, 0.46, 0.62), 0.7)
    red, dred = mat("redb", (0.86, 0.10, 0.08), 0.35), mat("redd", (0.42, 0.03, 0.05), 0.35)
    # ---- a giant arm on the desk
    st.set("braco", 6.0, 4.8, (0.80, 0.68, 0.52), (0.46, 0.70, 0.72))
    box("arm", (-0.38, 0.05, 0.85), (0.72, 0.52, 1.66), sk, 0.16)
    box("palm", (-0.38, 0.05, 1.86), (0.84, 0.44, 0.52), sk, 0.14)
    for i, (x, h) in enumerate(((-0.30, 0.34), (-0.10, 0.40), (0.10, 0.38), (0.30, 0.28))):
        box("fing", (-0.38 + x, 0.05, 2.10 + h / 2), (0.175, 0.26, h + 0.10), sk, 0.07)
    o = box("thumb", (0.12, 0.05, 1.94), (0.18, 0.26, 0.44), sk, 0.07)
    o.rotation_euler = (0, 0.75, 0)
    q = veins("v", ve, -0.215)
    for o in q:
        o.location = (-0.38, 0, 0.92)
        o.scale = (1.35, 1, 1.05)
    O["v"] = q
    O["you"] = Boneco(M, you=True, s=1.0)
    # ---- blood is always red
    st.set("sangue", 6.0, 4.8, (0.80, 0.68, 0.52), (0.60, 0.76, 0.66))
    gl = glass("tubeg", (0.84, 0.94, 1.0), 0.05)
    O["fl"] = []
    for i, x in enumerate((-0.52, 0.52)):
        lathe("tt", [(0.0, 0.0), (0.14, 0.02), (0.205, 0.09), (0.225, 0.20), (0.225, 1.45), (0.25, 1.47), (0.225, 1.49), (0.205, 1.46), (0.205, 0.20), (0.0, 0.05)], gl, (x, 0, 0.18), 40)
        O["fl"].append(lathe("li", [(0.0, 0.0), (0.12, 0.01), (0.185, 0.07), (0.203, 0.17), (0.203, 1.0), (0.0, 1.0)], (red, dred)[i], (x, 0, 0.20), 36))
        cyl("ft", (x, 0, 0.09), 0.26, 0.14, mat("wood", (0.60, 0.42, 0.27), 0.8), 36)
    O["bl"] = [ball("bd", (0, 0, 0), 0.060, (red, dred)[i % 2], 16) for i in range(6)]
    # ---- light goes into the skin
    st.set("pele", 6.0, 4.8, (0.80, 0.68, 0.52), (0.26, 0.34, 0.50))
    box("s0", (0, 0.25, 0.78), (2.6, 0.5, 1.42), sk, 0.03), box("s1", (0, 0.24, 1.44), (2.62, 0.54, 0.13), sk2, 0.04)
    for k in range(9):
        blob("fat", (-1.05 + 0.27 * k, -0.005, 0.22 + 0.10 * (k % 2)), (0.12, 0.012, 0.09), mat("fatm", (0.96, 0.80, 0.52), 0.8), 18)
    O["vn"] = join("vn", [cyl("vo", (0.36, 0.0, 0.76), 0.27, 0.06, mat("vwall", (0.72, 0.34, 0.36), 0.7), 44, (PI / 2, 0, 0)), cyl("vi", (0.36, -0.025, 0.76), 0.215, 0.06, dred, 44, (PI / 2, 0, 0))])
    rl, bl = mat("lred", (1.0, 0.22, 0.12), 0.4, emit=(1, 0.10, 0.04), strength=0.4), mat("lblu", (0.20, 0.52, 1.0), 0.4, emit=(0.05, 0.35, 1.0), strength=0.4)
    O["lr"] = [ball("lr", (0, 0, 0), 0.056, rl, 16) for _ in range(16)]
    O["lb"] = [ball("lb", (0, 0, 0), 0.056, bl, 16) for _ in range(16)]
    O["eye"] = join("eye", [blob("e0", (0, 0, 0), (0.30, 0.12, 0.20), M["white"], 30), blob("e1", (0.03, -0.095, -0.02), (0.105, 0.045, 0.105), mat("iris", (0.44, 0.28, 0.14), 0.4), 24), blob("e2", (0.03, -0.132, -0.02), (0.052, 0.02, 0.052), M["eye"], 18)])
    # ---- the same grey twice
    st.set("truque", 6.0, 4.8, (0.80, 0.68, 0.52), (0.86, 0.80, 0.68))
    O["pl"] = [box("pa", (-0.56, 0.10, 1.32), (1.04, 0.04, 1.30), mat("oran", (0.94, 0.56, 0.32), 0.9), 0.02), box("pb", (0.56, 0.10, 1.32), (1.04, 0.04, 1.30), mat("blup", (0.30, 0.52, 0.84), 0.9), 0.02)]
    gy = mat("greyv", (0.54, 0.53, 0.52), 0.9)
    O["g"] = [box("ga", (-0.56, 0.055, 1.32), (0.26, 0.02, 1.02), gy, 0.01), box("gb", (0.56, 0.055, 1.32), (0.26, 0.02, 1.02), gy, 0.01)]
    O["br"] = box("gc", (0, 0.052, 1.32), (1.12, 0.02, 0.26), gy, 0.01)
    O["y2"] = Boneco(M, you=True, s=0.72)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "braco":
        y = t - T_ASK
        if y < 0:
            O["you"].set((0.72, -0.10, 0.03), 0.70 if t < T_GUESS else 0.25, armL=(1.9, 0.10) if t < T_GUESS else (0.3, 0.2), armR=(0.2, 0.2), look=(0.3, 0.12), mouth="o", brow=0.7, t=t, arrow=True)
        else:                                                   # looking at one's own arm
            O["you"].set((0.72, -0.10, 0.03), 0.15, armL=(1.45, -0.15), armR=(0.2, 0.2), look=(0.10, -0.35 + 0.05 * S(t * 2)), mouth="o" if y % 3 < 1.6 else "smile", brow=0.6, t=t, arrow=True)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "sangue":
        a = t - T_SANGUE
        for i, o in enumerate(O["fl"]):
            put(o, None, None, (1, 1, max(1e-3, smooth((a - 0.3 - 0.4 * i) / 1.3))))
        for i, o in enumerate(O["bl"]):
            u = (a - 0.1 - 0.20 * (i // 2) - 0.4 * (i % 2)) / 0.45
            put(o, ((-0.52, 0.52)[i % 2], 0, lerp(2.2, 0.45, max(0.0, min(1.0, u)) ** 2)), None, 1.0 if 0 < u < 1 else 0.0)
        return {"pts": {"l": (-0.52, -0.3, 1.94), "r": (0.52, -0.3, 1.94)}, "a": a}
    if w == "pele":
        a, b = t - T_LUZ, t - T_VOLTA
        put(O["eye"], (-0.72, -0.2, 2.26), (0, 0.55, 0), 1.0)
        P = 2.4
        on = b > 0
        for col, ob in (("r", O["lr"]), ("b", O["lb"])):
            for i, o in enumerate(ob):
                r = random.Random(i * 5 + (0 if col == "r" else 900))
                ph = i / len(ob)
                c = ((a if not on else b + 0.4) + P * ph) % P
                start = (a if not on else b + 0.4) - c
                x = r.uniform(-0.05, 0.80) if col == "r" or not on else r.uniform(-0.55, 0.95)
                s0, y_ = V((0.62 + 0.35 * r.random(), -0.10, 2.62)), -0.07
                top = V((x, y_, 1.50))
                if col == "r":
                    end = V((lerp(x, 0.36, 0.75), y_, 0.80))    # it goes deep: the vein swallows it
                    k = c / P
                    p = s0.lerp(top, k / 0.40) if k < 0.40 else top.lerp(end, min(1, (k - 0.40) / 0.35))
                    s = 1.0 if k < 0.72 else 1 - smooth((k - 0.72) / 0.06)
                else:
                    end = V((x, y_, 1.50 - 0.16 - 0.12 * r.random()))   # it turns round early
                    k = c / P
                    e2 = V((-0.62 + 0.1 * r.random(), -0.12, 2.16))
                    p = s0.lerp(top, k / 0.40) if k < 0.40 else top.lerp(end, (k - 0.40) / 0.12) if k < 0.52 else end.lerp(e2, (k - 0.52) / 0.40)
                    s = 1.0 if k < 0.90 else 1 - smooth((k - 0.90) / 0.06)
                show_ = (col == "r" and not on) or (col == "b" and on)
                put(o, tuple(p), None, s * smooth(c / 0.12) if show_ and start > -P else 0.0)
        O["vn"].scale = (1, 1, 1)
        return {"pts": {"v": (0.36, -0.3, 0.36), "e": (-0.70, -0.3, 1.90)}, "a": a, "b": b}
    if w == "truque":
        a = t - T_TRUQUE
        k = smooth((a - 3.4) / 0.9)
        put(O["br"], None, None, (max(1e-3, k), 1, 1) if k > 0.01 else 0.0)
        O["y2"].set((0.0, -0.75, 0.03), PI if a < 3.6 else 0.0, armL=(0.2, 0.2) if a < 3.9 else (0.3, 1.2), armR=(0.2, 0.2) if a < 3.9 else (0.3, 1.2), look=(0.25 * S(a * 2.2) if a < 3.4 else 0, 0.10), mouth="o", brow=0.9, t=t, arrow=False)
        return {"pts": {"l": (-0.56, -0.3, 2.10), "r": (0.56, -0.3, 2.10)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "braco":
        if row["y"] > 0:
            return ("AZUL OU VERDE?", None, GOLD, INK, 60)
        return ("OLHA O SEU PULSO", None, CREAM, INK, 60) if row["g"] < 0 else (["O SANGUE É AZUL?", "É FRIO LÁ DENTRO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 56)
    if w == "sangue":
        return ("SANGUE É SEMPRE VERMELHO", None, RED, CREAM, 48)
    if w == "pele":
        return ("LUZ VERMELHA: VAI FUNDO", None, RED, CREAM, 50) if row["b"] < 0 else ("LUZ AZUL: VOLTA LOGO", None, TEAL, CREAM, 54)
    return ("QUAL É MAIS AZUL?", None, CREAM, INK, 58) if row["a"] < 3.4 else ("É A MESMA COR!", None, GOLD, INK, 64)


EP = dict(
    end=END, title=("POR QUE A VEIA", "PARECE AZUL?"), counter=counter, fstop=4.0,
    shots=[(0, "braco", (0, 0, 1.38), 4.6, -4, 7), (T_GUESS, "braco", (0, 0, 1.30), 4.2, 4, 7), (T_SANGUE, "braco", (0, 0, 1.30), 4.2, 2, 7), (T_SANGUE, "sangue", (0, 0, 1.24), 4.2, -4, 7, "cut"), (T_LUZ, "sangue", (0, 0, 1.22), 4.0, 3, 7), (T_LUZ, "pele", (0, 0, 1.36), 4.4, -3, 4, "cut"), (T_VOLTA, "pele", (0, 0, 1.36), 4.3, 1, 4), (T_TRUQUE, "pele", (0, 0, 1.36), 4.2, 3, 4),
           (T_TRUQUE, "truque", (0, 0, 1.24), 4.2, -2, 4, "cut"), (T_ASK, "truque", (0, 0, 1.24), 4.0, 2, 4), (T_ASK, "braco", (0, 0, 1.36), 4.5, 4, 7, "cut"), (T_CARD - 0.1, "braco", (0, 0, 1.34), 4.4, -3, 7), (T_CARD + 1.2, "braco", (0, 0, 0.80), 7.4, -3, 7)],
    caps=[(0.0, "ESSAS LINHAS AÍ"), (1.9, "SÃO SANGUE PASSANDO", GOLD, INK), (T_GUESS, "MAS POR QUE AZUL?"), (T_SANGUE, "CLARO OU ESCURO…"), (T_SANGUE + 2.4, "…MAS NUNCA AZUL!", GOLD, INK), (T_LUZ, "A LUZ ENTRA NA PELE"), (T_LUZ + 3.0, "A VEIA ENGOLE A VERMELHA", RED, CREAM), (T_VOLTA + 0.2, "A AZUL NEM CHEGA LÁ", TEAL, CREAM), (T_VOLTA + 3.0, "E BATE NO SEU OLHO", GOLD, INK),
          (T_TRUQUE, "O CÉREBRO COMPARA"), (T_TRUQUE + 3.6, "AO LADO DA PELE, PARECE AZUL", TEAL, CREAM), (T_ASK, "DE QUE COR SÃO AS SUAS?")],
    tags=[(T_LUZ + 0.6, T_TRUQUE, "v", "VEIA", CREAM, INK, 0, 28)],
    card=(T_CARD, [(RED, "O SANGUE É VERMELHO", "sempre, em todo mundo"), (TEAL, "A LUZ AZUL VOLTA MAIS", "a vermelha fica na veia"), (GOLD, "O CÉREBRO COMPARA", "e a veia parece azul")], "PRÓXIMO: O PEIXINHO ESQUECE TUDO EM 3 SEGUNDOS?"),
    cues=[(0.2, "squeak.wav", 0.15), (1.9, "ding.wav", 0.3), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_SANGUE + 0.3, "pour_oil.wav", 0.3), (T_SANGUE + 2.4, "ding.wav", 0.35), (T_LUZ + 0.3, "sparkle.wav", 0.25), (T_LUZ + 3.0, "splash.wav", 0.12), (T_VOLTA + 0.3, "boing.wav", 0.2), (T_VOLTA + 3.0, "ding.wav", 0.3),
          (T_TRUQUE + 0.3, "squeak.wav", 0.2), (T_TRUQUE + 3.4, "slide-down.wav", 0.25), (T_TRUQUE + 4.2, "power-up.wav", 0.35), (T_ASK, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

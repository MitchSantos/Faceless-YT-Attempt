"""CuboLab EP163: "Por que a gota dança na panela quente?" (a cushion of its own steam). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_WARM, T_HOT, T_RACE, T_COOL, T_ASK, T_CARD = 4.2, 7.8, 13.0, 19.8, 26.4, 32.4, 36.8


def flame(M, n):
    return [prism("f0", [(-0.09, 0), (0.09, 0), (0.11, 0.09), (0.0, 0.30), (-0.11, 0.09)], 0.10, mat("flb", (0.24, 0.56, 0.96), 0.4, emit=(0.1, 0.4, 1.0), strength=0.5), (0, 0, 0), 0.02) for _ in range(n)]


def pan(M, r=0.56, name="pan", hs=1):
    m = mat("panm", (0.22, 0.23, 0.27), 0.4)
    return join(name, [lathe("p0", [(0.0, 0.0), (r, 0.0), (r + 0.08, 0.16), (r + 0.04, 0.16), (r - 0.03, 0.035), (0.0, 0.035)], m, (0, 0, 0), 48), box("p1", (hs * (r + 0.36), 0, 0.12), (0.56, 0.12, 0.06), mat("panh", (0.70, 0.42, 0.26), 0.6), 0.03)])


def thermo(M, name):
    e = empty(name)
    q = [box("t0", (0, 0, 0.62), (0.22, 0.10, 1.24), M["white"], 0.06), ball("t1", (0, -0.05, 0.13), 0.085, mat("merc", (0.90, 0.16, 0.12), 0.4), 20), box("t2", (0, -0.055, 0.66), (0.065, 0.02, 1.02), mat("tdk", (0.70, 0.72, 0.76), 0.6), 0.01)]
    b = box("t3", (0, -0.070, 0.5), (0.055, 0.02, 1.0), mat("merc", (0.90, 0.16, 0.12), 0.4), 0.005)
    b.location = (0, -0.070, 0.0)
    for o in q + [b]:
        o.parent = e
    return e, b


def mercury(b, k):
    """k 0..1"""
    h = max(0.01, k)
    b.scale = (1, 1, h)
    b.location = (0, -0.070, 0.16 + 0.5 * h)


def drop(M, name, r=0.1):
    """A drop with a face."""
    w_ = mat("wdr", (0.30, 0.66, 0.92), 0.15)
    e = empty(name)
    q = [ball("d0", (0, 0, 0), r, w_, 30)]
    for s in (-1, 1):
        q += [blob("d1", (s * r * 0.36, -r * 0.93, r * 0.12), (r * 0.13, r * 0.06, r * 0.20), M["eye"], 14)]
    q += [tube("d2", [(-r * 0.24, -r * 0.94, -r * 0.24), (0, -r * 0.95, -r * 0.36), (r * 0.24, -r * 0.94, -r * 0.24)], r * 0.05, M["eye"]), blob("d3", (-r * 0.40, -r * 0.74, r * 0.52), (r * 0.16, r * 0.08, r * 0.12), M["white"], 12)]
    for o in q:
        o.parent = e
    return e


def puffs(objs, t, cx, cy, z, k, n0=0.0, spread=0.3, h=0.7):
    for i, o in enumerate(objs):
        u = (t * 0.9 + i / len(objs) + n0) % 1
        put(o, (cx + spread * math.sin(i * 2.4) * (0.4 + u), cy + 0.08 * math.cos(i * 1.7), z + h * u), None, max(0.0, k * (0.35 + 0.9 * u) * (1 - u) * 1.8))


def build(st):
    M = st.M
    O = {}
    stm = mat("steam", (0.93, 0.95, 0.97), 0.9)
    # ---- the kitchen
    st.set("cozinha", 5.8, 4.6, (0.84, 0.80, 0.74), (0.94, 0.74, 0.48))
    join("stove", [box("s0", (0.10, 0.10, 0.42), (1.50, 1.0, 0.82), M["white"], 0.05), box("s1", (0.10, -0.41, 0.38), (1.05, 0.03, 0.46), mat("ovn", (0.30, 0.34, 0.40), 0.4), 0.04), box("s2", (0.10, 0.10, 0.845), (1.44, 0.94, 0.04), mat("top", (0.34, 0.36, 0.40), 0.5), 0.01), *[cyl("s3", (-0.38 + 0.24 * i, -0.42, 0.72), 0.045, 0.05, mat("knob", (0.88, 0.32, 0.24), 0.5), 20, (PI / 2, 0, 0)) for i in range(5)]])
    O["p1"] = pan(M, 0.56, "p1")
    O["p1"].location = (0.0, 0.05, 0.98)
    O["f1"] = flame(M, 9)
    O["dd"] = [drop(M, "dd", 0.105) for _ in range(3)]
    O["ch"] = Boneco(M, shirt=M["white"], skin=2, hair=1, s=1.75, long_hair=True)
    O["you"] = Boneco(M, you=True, s=1.15)
    O["pf1"] = [ball("pf", (0, 0, 0), 0.055, stm, 12) for _ in range(6)]
    # ---- cut open: warm
    st.set("morna", 5.8, 4.6, (0.80, 0.70, 0.56), (0.30, 0.50, 0.58))
    pm = mat("pancut", (0.26, 0.27, 0.31), 0.5)
    box("pc", (0.0, 0.10, 0.92), (2.30, 0.80, 0.16), pm, 0.02)
    O["f2"] = flame(M, 7)
    O["big"] = drop(M, "big", 0.36)
    O["th"], O["mb"] = thermo(M, "th")
    O["bb"] = [ball("bb", (0, 0, 0), 0.05, glass("bubg", (0.95, 0.99, 1.0), 0.55), 14) for _ in range(12)]
    O["pf2"] = [ball("pf", (0, 0, 0), 0.10, stm, 14) for _ in range(14)]
    # ---- cut open: very hot
    st.set("quente", 5.8, 4.6, (0.80, 0.70, 0.56), (0.62, 0.30, 0.26))
    box("pc", (0.0, 0.10, 0.92), (2.30, 0.80, 0.16), mat("panhot", (0.50, 0.24, 0.20), 0.5, emit=(1.0, 0.2, 0.05), strength=0.10), 0.02)
    O["f3"] = flame(M, 9)
    O["b3"] = drop(M, "b3", 0.40)
    O["cus"] = [ball("cu", (0, 0, 0), 0.075, stm, 16) for _ in range(22)]
    O["ar"] = [arrow("ar", mat("teal2", (0.12, 0.74, 0.68), 0.4, emit=(0.05, 0.6, 0.5), strength=0.25), 0.34, 0.09) for _ in range(3)]
    O["th3"], O["m3"] = thermo(M, "th3")
    # ---- the race
    st.set("corrida", 5.8, 4.6, (0.84, 0.80, 0.74), (0.24, 0.36, 0.50))
    O["r1"], O["r2"] = pan(M, 0.42, "r1", -1), pan(M, 0.42, "r2", 1)
    O["r1"].location, O["r2"].location = (-0.62, 0, 0.62), (0.62, 0, 0.62)
    for x in (-0.62, 0.62):
        join("burn", [cyl("b0", (x, 0, 0.12), 0.34, 0.20, mat("top", (0.34, 0.36, 0.40), 0.5), 36)])
    O["f4"], O["f5"] = flame(M, 3), flame(M, 7)
    O["d1"], O["d2"] = drop(M, "d1", 0.13), drop(M, "d2", 0.13)
    O["pf4"] = [ball("pf", (0, 0, 0), 0.075, stm, 14) for _ in range(9)]
    O["clk"] = join("clk", [cyl("c0", (0, 0, 0), 0.36, 0.06, M["white"], 44, (PI / 2, 0, 0)), ring("c1", (0, -0.02, 0), 0.36, 0.035, mat("clkr", (0.90, 0.36, 0.26), 0.5), (PI / 2, 0, 0), 48)] + [box("c2", (0.29 * math.sin(k * PI / 6), -0.036, 0.29 * math.cos(k * PI / 6)), (0.022, 0.01, 0.022), M["dark"], 0.002) for k in range(12)])
    O["hd"] = box("hd", (0, 0, 0.12), (0.028, 0.02, 0.27), mat("clkr", (0.90, 0.36, 0.26), 0.5), 0.004)
    # ---- it cools down
    st.set("esfria", 5.8, 4.6, (0.80, 0.70, 0.56), (0.36, 0.44, 0.62))
    O["ph"] = pan(M, 0.66, "ph")
    O["ph"].location = (-0.30, 0, 0.55)
    join("rest", [box("r0", (-0.30, 0, 0.28), (1.10, 0.8, 0.50), mat("wood", (0.62, 0.44, 0.29), 0.8), 0.03)])
    O["d6"] = drop(M, "d6", 0.17)
    O["th6"], O["m6"] = thermo(M, "th6")
    O["pf6"] = [ball("pf", (0, 0, 0), 0.085, stm, 14) for _ in range(12)]
    return O


def burn(fl, t, cx, cy, z, w, k):
    n = len(fl)
    for i, o in enumerate(fl):
        x = cx + (0 if n == 1 else lerp(-w, w, i / (n - 1)))
        put(o, (x, cy, z), None, (0.85, 0.85, max(1e-3, k * (0.85 + 0.20 * math.sin(t * 13 + i * 2.1)))))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "cozinha":
        y = t - T_ASK
        burn(O["f1"], t, 0.0, -0.16, 0.86, 0.34, 0.55)
        for i, d in enumerate(O["dd"]):
            tt = t if y < 0 else y + 0.6
            u = tt - 0.5 - 0.25 * i                             # falls in, then runs about on the pan
            q = u * (1.7 + 0.3 * i) + i * 2.1
            r = 0.34 * min(1.0, max(0.0, u - 0.2))
            x, yy = r * (1.0 if i == 1 else 0.82) * S(q * 1.3), -0.01 + 0.25 * (i - 1) + 0.02 * S(q * 2.1 + i)      # each one in its own lane: they never run into each other
            z = 1.165 + (max(0.0, 0.9 - 5.0 * u * u) if u < 0.43 else 0.05 * abs(S(u * 9)))
            sq = 1 + 0.10 * S(t * 16 + i)
            d.matrix_basis = T((x, yy + 0.01, z)) @ R(0.3 * S(q), 4, "Z") @ cena.Matrix.Diagonal((sq * 1.25, sq * 1.25, 1.25 / sq, 1)) if u > 0 else T((0, 0, -20))
        puffs(O["pf1"], t, 0.0, -0.05, 1.14, 0.65, 0, 0.30, 0.55)
        O["ch"].set((-0.42, 1.06, 0.03), 0.18, armL=(0.2, 0.1), armR=(2.05 + 0.08 * S(t * 8), 0.10), look=(0.05, -0.28), mouth="smile" if y < 0 else "laugh", t=t, arrow=False)
        O["you"].set((0.90, -0.62 if y < 0 else -0.60, 0.03), -0.50, armL=(0.2, 0.1) if y < 0 else (1.7, 0.2), look=(-0.35, 0.22), mouth="o", brow=0.8, t=t, arrow=True)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "morna":
        a = t - T_WARM
        burn(O["f2"], t, 0, 0.0, 0.36, 0.72, 1.0)
        O["th"].matrix_basis = T((-0.98, -0.35, 1.50)) @ cena.Matrix.Scale(0.82, 4)
        mercury(O["mb"], 0.42 + 0.01 * S(t * 3))
        gone = smooth((a - 0.8) / 2.4)
        fl = smooth((a - 0.35) / 0.3)
        k = (1 - gone) ** 0.5
        z = 1.00 + 0.36 * lerp(1.0, 0.45, fl) * k + max(0.0, 1.0 - 9 * max(0.0, a) ** 2)
        O["big"].matrix_basis = T((0.10, -0.12, z)) @ cena.Matrix.Diagonal((lerp(1, 1.65, fl) * k + 1e-4, lerp(1, 1.2, fl) * k + 1e-4, lerp(1, 0.45, fl) * k + 1e-4, 1))
        for i, o in enumerate(O["bb"]):
            u = (t * 1.6 + i * 0.37) % 1
            put(o, (0.10 + 0.50 * S(i * 2.4) * k, -0.50, 1.02 + 0.26 * u * k), None, 0.9 * fl * k * (1 - u))
        puffs(O["pf2"], t, 0.10, -0.15, 1.08, fl * (1 - smooth((a - 3.4) / 0.8)) * 1.1, 0, 0.45, 1.15)
        return {"pts": {"t": (-1.02, -0.6, 1.36)}, "a": a, "gone": gone}
    if w == "quente":
        a = t - T_HOT
        burn(O["f3"], t, 0, 0.0, 0.36, 0.86, 1.35)
        O["th3"].matrix_basis = T((-0.98, -0.35, 1.50)) @ cena.Matrix.Scale(0.82, 4)
        mercury(O["m3"], 0.42 + 0.50 * smooth(a / 0.8))
        fall = max(0.0, 1.0 - 6 * max(0.0, a) ** 2)
        x = 0.16 + 0.10 * S(a * 1.3)
        q = 1 + 0.05 * S(t * 7)
        O["b3"].matrix_basis = T((x, -0.12, 1.51 + fall + 0.025 * S(t * 7))) @ cena.Matrix.Diagonal((1.12 * q, 1.0, 0.92 / q, 1))
        k = smooth((a - 0.5) / 0.4)
        for i, o in enumerate(O["cus"]):
            u = (t * 1.4 + i / 22) % 1
            s = 1 if i % 2 else -1
            put(o, (x + s * (0.06 + 0.62 * u), -0.34 + 0.05 * S(i * 1.9), 1.075 + 0.05 * u + 0.02 * S(i * 4)), None, k * (1.05 - 0.75 * u) * min(1.0, u * 6))
        for i, o in enumerate(O["ar"]):
            put(o, (x - 0.26 + 0.26 * i, -0.62, 1.10 + 0.05 * S(t * 6)), (0, -PI / 2, 0), pop(a, 2.6 + 0.15 * i, 0.25) * 0.85)
        return {"pts": {"v": (0.92, -0.6, 1.36), "t": (-1.02, -0.6, 1.36)}, "a": a}
    if w == "corrida":
        a = t - T_RACE
        burn(O["f4"], t, -0.62, -0.10, 0.28, 0.16, 0.7)
        burn(O["f5"], t, 0.62, -0.10, 0.28, 0.27, 1.15)
        u = smooth((a - 0.9) / 1.3)
        k = (1 - u) ** 0.5
        z = lambda s: 0.655 + 0.13 * s + max(0.0, 1.1 - 9 * max(0.0, a - 0.3) ** 2)    # noqa: E731
        O["d1"].matrix_basis = T((-0.62, -0.10, z(1.1 * k))) @ cena.Matrix.Diagonal((1.8 * k + 1e-4, 1.5 * k + 1e-4, 1.0 * k + 1e-4, 1)) if a > 0.05 else T((0, 0, -20))
        k2 = 1 - 0.25 * smooth((a - 1.0) / 5.5)
        go = smooth((a - 0.8) / 0.5)
        O["d2"].matrix_basis = T((0.62 + 0.18 * go * S(a * 2.7), -0.10 + 0.10 * go * S(a * 4.1), z(1.5 * k2) + 0.03 * go * abs(S(a * 8)))) @ cena.Matrix.Scale(1.5 * k2, 4)
        puffs(O["pf4"], t, -0.62, -0.10, 0.74, smooth((a - 0.6) / 0.2) * (1 - smooth((a - 2.4) / 0.5)) * 1.2, 0, 0.24, 0.9)
        O["clk"].location = (0, 0.6, 1.92)
        O["hd"].matrix_basis = T((0, 0.54, 1.92)) @ R(a * 1.0, 4, "Y") @ T((0, 0, 0.11))
        return {"pts": {"a": (-0.62, -0.7, 0.20), "b": (0.62, -0.7, 0.20)}, "a": a, "gone": u}
    if w == "esfria":
        a = t - T_COOL
        tc = lerp(240, 120, min(1.0, max(0.0, (a - 0.4) / 4.6)))
        br = smooth((139 - tc) / 6)
        O["th6"].matrix_basis = T((1.02, -0.30, 0.55)) @ cena.Matrix.Scale(1.15, 4)
        mercury(O["m6"], tc / 260)
        gone = smooth((139 - tc) / 19)
        k = max(0.0, 1 - gone) ** 0.5
        q = 1 + 0.06 * S(t * 9) * (1 - br)
        O["d6"].matrix_basis = T((-0.30 + 0.26 * S(a * 1.9) * (1 - br), -0.12 + 0.12 * S(a * 2.9) * (1 - br), 0.60 + 0.17 * lerp(1.45, 0.8, br) * k + 0.05 * abs(S(a * 7)) * (1 - br))) @ cena.Matrix.Diagonal((lerp(1.45, 2.1, br) * q * k + 1e-4, 1.45 * k + 1e-4, lerp(1.45, 0.8, br) / q * k + 1e-4, 1))
        puffs(O["pf6"], t, -0.30, -0.12, 0.72, br * 1.25, 0, 0.36, 1.1)
        return {"pts": {"t": (0.96, -0.6, 0.36)}, "a": a, "tc": tc}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "cozinha":
        if row["y"] > 0:
            return ("JÁ VIU ESSA DANÇA?", None, GOLD, INK, 58)
        return ("ELA CORRE E NÃO SOME!", None, GOLD, INK, 52) if row["g"] < 0 else (["TÁ FUGINDO?", "É MÁGICA?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 62)
    if w == "morna":
        return ("PANELA MORNA", "ACIMA DE 100 °C", CREAM, INK) if row["gone"] < 0.95 else ("TSSS… SUMIU", None, RED, CREAM)
    if w == "quente":
        return ("CERCA DE 240 °C", None, RED, CREAM, 62) if row["a"] < 2.6 else ("ELA FLUTUA!", None, TEAL, CREAM)
    if w == "corrida":
        return ("QUEM DURA MAIS?", None, CREAM, INK, 60) if row["gone"] < 0.9 else ("A MAIS QUENTE DURA MAIS!", None, GOLD, INK, 48)
    return (f"{int(round(row['tc'] / 5) * 5)} °C", "FOGO DESLIGADO", TEAL if row["tc"] > 140 else RED, CREAM)


EP = dict(
    end=END, title=("POR QUE A GOTA DANÇA", "NA PANELA QUENTE?"), counter=counter, fstop=3.8,
    shots=[(0, "cozinha", (0.12, 0, 1.28), 4.6, -4, 14), (T_GUESS, "cozinha", (0.12, 0, 1.26), 4.3, 2, 15), (T_WARM, "cozinha", (0.12, 0, 1.24), 4.1, -3, 15), (T_WARM, "morna", (-0.05, 0, 1.42), 4.7, -3, 4, "cut"), (T_HOT, "morna", (-0.05, 0, 1.42), 4.5, 3, 4), (T_HOT, "quente", (-0.05, 0, 1.42), 4.7, -3, 4, "cut"), (T_RACE, "quente", (-0.05, 0, 1.40), 4.3, 3, 4), (T_RACE, "corrida", (0, 0, 1.20), 4.7, -3, 12, "cut"), (T_COOL, "corrida", (0, 0, 1.18), 4.5, 3, 12), (T_COOL, "esfria", (0.12, 0, 1.12), 4.5, -3, 12, "cut"), (T_ASK, "esfria", (0.12, 0, 1.10), 4.3, 3, 12),
           (T_ASK, "cozinha", (0.12, 0, 1.28), 4.6, 4, 14, "cut"), (T_CARD - 0.1, "cozinha", (0.12, 0, 1.28), 4.5, -3, 14), (T_CARD + 1.2, "cozinha", (0.05, 0, 0.85), 7.6, -3, 12)],
    caps=[(0.0, "ÁGUA NA PANELA MUITO QUENTE"), (1.7, "E ELA SAI DANÇANDO", GOLD, INK), (T_GUESS, "POR QUE NÃO SOME NA HORA?"), (T_WARM, "PANELA MORNA: A GOTA ENCOSTA"), (T_WARM + 1.8, "FERVE INTEIRA E SOME", RED, CREAM), (T_HOT, "PANELA MUITO QUENTE:"), (T_HOT + 1.3, "SÓ A PARTE DE BAIXO VIRA VAPOR", GOLD, INK), (T_HOT + 3.6, "E A GOTA FICA EM CIMA DELE", TEAL, CREAM), (T_RACE, "DUAS GOTAS, DUAS PANELAS"), (T_RACE + 2.4, "A MORNA JÁ ERA", RED, CREAM), (T_RACE + 4.0, "O VAPOR PROTEGE A OUTRA", GOLD, INK), (T_COOL, "E SE DESLIGAR O FOGO?"), (T_COOL + 1.6, "ELA AGUENTA ATÉ CERCA DE 140 °C", TEAL, CREAM), (T_COOL + 4.3, "AÍ ENCOSTA. TSSS!", RED, CREAM), (T_ASK, "JÁ VIU NA SUA COZINHA?"), (T_ASK + 1.8, "PANELA QUENTE, SÓ COM ADULTO!", RED, CREAM)],
    tags=[(T_HOT + 1.4, T_RACE, "v", "VAPOR", CREAM, INK, 0, 30), (T_RACE + 0.4, T_COOL, "a", "MORNA", CREAM, INK, 0, 30), (T_RACE + 0.4, T_COOL, "b", "MUITO QUENTE", RED, CREAM, 0, 30)],
    card=(T_CARD, [(RED, "MORNA: ELA SOME", "a gota encosta e ferve inteira"), (GOLD, "QUENTÍSSIMA: ELA DANÇA", "flutua no próprio vapor"), (TEAL, "ATÉ CERCA DE 140 °C", "mais frio que isso, ela encosta")], "PRÓXIMO: POR QUE OS PÁSSAROS VOAM EM V?"),
    cues=[(0.9, "drip.wav", 0.4), (1.2, "drip.wav", 0.35), (1.5, "drip.wav", 0.3), (1.7, "squeak.wav", 0.25), (T_GUESS, "boing.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_WARM + 0.35, "drip.wav", 0.45), (T_WARM + 0.7, "fire_roar.wav", 0.12), (T_WARM + 3.0, "puff.wav", 0.4), (T_HOT, "fire_roar.wav", 0.15), (T_HOT + 0.45, "drip.wav", 0.4), (T_HOT + 1.3, "ding.wav", 0.35), (T_HOT + 2.6, "power-up.wav", 0.35), (T_RACE + 0.6, "drip.wav", 0.4), (T_RACE + 2.2, "puff.wav", 0.4), (T_RACE + 4.0, "ding.wav", 0.45), (T_COOL + 0.3, "clonk.wav", 0.35), (T_COOL + 1.6, "slide-down.wav", 0.25), (T_COOL + 4.4, "puff.wav", 0.45), (T_ASK, "squeak.wav", 0.25), (T_ASK + 1.8, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

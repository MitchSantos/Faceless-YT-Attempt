"""CuboLab EP165: "Pra onde vai a cera da vela?" (it climbs, turns to vapour and burns). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_CLIMB, T_GAS, T_OUT, T_SCALE, T_ASK, T_CARD = 4.2, 7.8, 13.4, 19.0, 25.6, 32.4, 36.8


def flame(M, n, r):
    """A candle flame: yellow outside, a pale heart, a little blue at the foot."""
    e = empty(n)
    prof = [(max(0.0, p.x), p.z) for p in bez([V((0.0, 0, -0.12)), V((0.50, 0, -0.02)), V((0.90, 0, 0.36)), V((0.96, 0, 0.82)), V((0.74, 0, 1.36)), V((0.40, 0, 1.92)), V((0.15, 0, 2.42)), V((0.0, 0, 2.80))], 34)]
    prof[0], prof[-1] = (0.0, prof[0][1]), (0.0, prof[-1][1])
    out = lathe("fo", [(x * r, z * r) for x, z in prof], glass("flg", (1.0, 0.66, 0.16), 0.80), (0, 0, 0), 36)
    inn = lathe("fi", [(x * r * 0.60, z * r * 0.62 + 0.10 * r) for x, z in prof], mat("fli", (1.0, 0.90, 0.50), 0.4, emit=(1, 0.80, 0.30), strength=0.6), (0, 0, 0), 30)
    for o in (out, inn):
        o.parent = e
    return e


def flick(e, loc, t, k=1.0, s=0.0):
    a = 0.06 * math.sin(t * 7 + s) + 0.03 * math.sin(t * 13 + s * 2)
    e.matrix_basis = T(V(loc)) @ R(a, 4, "Y") @ cena.Matrix.Diagonal((max(1e-4, k * (1 - 0.04 * math.sin(t * 11 + s))), max(1e-4, k), max(1e-4, k * (1 + 0.07 * math.sin(t * 9 + s))), 1))


def path(ps, u):
    ls = [(b - a).length for a, b in zip(ps, ps[1:])]
    s = max(0.0, min(1.0, u)) * sum(ls)
    for a, b, l_ in zip(ps, ps[1:], ls):
        if s <= l_:
            return a.lerp(b, s / l_ if l_ else 0)
        s -= l_
    return ps[-1]


def build(st):
    M = st.M
    O = {}
    wax, wd = mat("wax", (0.90, 0.40, 0.34), 0.5), mat("waxl", (0.98, 0.62, 0.40), 0.3)
    wick = mat("wickm", (0.24, 0.20, 0.18), 0.9)
    dish = mat("dish", (0.40, 0.60, 0.66), 0.5)
    # ---- a tall candle becomes a short one, and the plate stays clean
    st.set("mesa", 5.8, 4.6, (0.66, 0.46, 0.32), (0.26, 0.30, 0.44))
    O["you"] = Boneco(M, you=True, s=1.45)
    lathe("dsh", [(0.0, 0.0), (0.40, 0.0), (0.52, 0.09), (0.49, 0.10), (0.38, 0.03), (0.0, 0.03)], dish, (0.42, -0.30, 0.03), 44)
    O["cd"] = cyl("cd", (0, 0, 0), 0.17, 1.0, wax, 40)
    O["wk"] = cyl("wk", (0, 0, 0), 0.016, 0.13, wick, 12)
    O["fl"] = flame(M, "fl", 0.115)
    O["gh"] = cyl("gh", (0.42, -0.30, 0.86), 0.17, 1.60, glass("ghg", (1.0, 0.80, 0.72), 0.10), 40)
    # ---- cut open: the wax climbs
    st.set("corte", 5.8, 4.6, (0.66, 0.46, 0.32), (0.22, 0.28, 0.42))
    prism("c0", [(-0.62, 0.0), (0.62, 0.0), (0.62, 1.16), (0.40, 1.08), (0.0, 1.03), (-0.40, 1.08), (-0.62, 1.16)], 0.60, wax, (0, 0.35, 0.03), 0.03)
    O["pool"] = prism("pl", [(-0.55, 1.120), (-0.40, 1.082), (0.0, 1.032), (0.40, 1.082), (0.55, 1.120)], 0.10, mat("pool", (1.0, 0.74, 0.30), 0.25), (0, 0.02, 0.03), 0.004)
    tube("wi", [(0, 0.03, 0.10), (0, 0.03, 0.70), (0.01, 0.03, 1.30), (0.03, 0.03, 1.55), (0.08, 0.03, 1.66)], 0.055, mat("wick2", (0.93, 0.90, 0.80), 0.9))
    for k in range(17):                                         # the twist of the thread
        z = 0.14 + 0.085 * k
        tube("tw", [(-0.052, -0.012, z), (0.0, -0.032, z + 0.035), (0.052, -0.012, z + 0.07)], 0.010, mat("wick3", (0.70, 0.64, 0.52), 0.9))
    O["big"] = flame(M, "big", 0.40)
    lq = mat("liq", (1.0, 0.66, 0.16), 0.3, emit=(1, 0.5, 0.05), strength=0.20)
    O["liq"] = [ball("lq", (0, 0, 0), 0.052, lq, 16) for _ in range(16)]
    O["gas"] = [ball("gs", (0, 0, 0), 0.060, glass("gasg", (1.0, 0.96, 0.86), 0.62), 16) for _ in range(16)]
    O["sp"] = [ball("spk", (0, 0, 0), 0.036, mat("spk", (1.0, 0.86, 0.30), 0.4, emit=(1, 0.7, 0.1), strength=0.6), 10) for _ in range(12)]
    # ---- what flies away
    st.set("saida", 5.8, 4.6, (0.66, 0.46, 0.32), (0.34, 0.50, 0.60))
    cyl("cd2", (0, 0, 0.36), 0.30, 0.66, wax, 44)
    cyl("wk2", (0, 0, 0.75), 0.026, 0.16, wick, 12)
    O["f2"] = flame(M, "f2", 0.21)
    b1, b2, b3 = mat("oxy", (0.92, 0.26, 0.22), 0.4), mat("hyd", (0.96, 0.96, 0.94), 0.4), mat("car", (0.16, 0.17, 0.20), 0.5)
    O["h2o"], O["co2"] = [], []
    for _ in range(6):
        O["h2o"].append(join("h2o", [ball("o", (0, 0, 0), 0.095, b1, 20), ball("h", (-0.085, 0, -0.065), 0.058, b2, 16), ball("h", (0.085, 0, -0.065), 0.058, b2, 16)]))
        O["co2"].append(join("co2", [ball("c", (0, 0, 0), 0.085, b3, 20), ball("o", (-0.135, 0, 0), 0.085, b1, 20), ball("o", (0.135, 0, 0), 0.085, b1, 20)]))
    # ---- on the balance
    st.set("balanca", 5.8, 4.6, (0.66, 0.46, 0.32), (0.92, 0.70, 0.46))
    sm = mat("scale", (0.90, 0.84, 0.70), 0.5)
    box("sb", (0, 0, 0.12), (0.62, 0.42, 0.18), mat("scb", (0.44, 0.34, 0.28), 0.7), 0.03)
    cyl("sp", (0, 0, 0.70), 0.045, 1.05, sm, 20)
    O["beam"] = join("beam", [box("bm", (0, 0, 0), (1.76, 0.09, 0.07), sm, 0.02), ball("bk", (0, -0.02, 0), 0.075, mat("scb", (0.44, 0.34, 0.28), 0.7), 18)] + [cyl("pn", (s * 0.80, 0, 0.06), 0.34, 0.04, sm, 36) for s in (-1, 1)])
    O["c5"] = cyl("c5", (0, 0, 0), 0.14, 1.0, wax, 36)
    O["w5"] = cyl("w5", (0, 0, 0), 0.015, 0.10, wick, 10)
    O["f5"] = flame(M, "f5", 0.095)
    O["wt"] = join("wt", [cyl("w0", (0, 0, 0.18), 0.17, 0.36, mat("iron", (0.40, 0.44, 0.50), 0.4), 36), cyl("w1", (0, 0, 0.40), 0.05, 0.10, mat("iron", (0.40, 0.44, 0.50), 0.4), 20), ball("w2", (0, 0, 0.47), 0.075, mat("iron", (0.40, 0.44, 0.50), 0.4), 20)])
    # ---- the cake
    st.set("bolo", 5.8, 4.6, (0.84, 0.70, 0.56), (0.36, 0.58, 0.60))
    lathe("pl", [(0.0, 0.0), (0.95, 0.0), (1.08, 0.08), (1.03, 0.09), (0.93, 0.03), (0.0, 0.03)], M["white"], (0, -0.10, 0.03), 60)
    cyl("k0", (0, -0.10, 0.30), 0.84, 0.46, mat("cake", (0.78, 0.52, 0.32), 0.9), 60)
    cyl("k1", (0, -0.10, 0.58), 0.87, 0.14, mat("ice", (0.98, 0.80, 0.82), 0.6), 60)
    for k in range(18):
        a = 2 * PI * k / 18
        blob("dr", (0.86 * math.cos(a), -0.10 + 0.86 * math.sin(a), 0.50 - 0.03 * (k % 3)), (0.085, 0.085, 0.12), mat("ice", (0.98, 0.80, 0.82), 0.6), 18)
    O["cn"] = []
    for i in range(9):
        a = PI * (0.08 + 0.84 * i / 8) + PI
        x, y = 0.60 * math.cos(a), -0.10 + 0.52 * math.sin(a)
        cyl("kc", (x, y, 0.79), 0.036, 0.30, mat("kc%d" % (i % 3), ((0.96, 0.72, 0.24), (0.24, 0.62, 0.64), (0.90, 0.36, 0.30))[i % 3], 0.5), 18)
        f = flame(M, "kf", 0.052)
        O["cn"].append((f, (x, y, 0.97)))
    O["y6"] = Boneco(M, you=True, s=1.40)
    O["p6"] = [Boneco(M, shirt=2, skin=3, hair=0, s=1.25), Boneco(M, shirt=4, skin=2, hair=1, s=1.25, long_hair=True)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "mesa":
        u = smooth((t - 0.35) / 2.4)
        h = lerp(1.60, 0.30, u)
        O["cd"].scale = (1, 1, h)
        O["cd"].location = (0.42, -0.30, 0.06 + h / 2)
        O["wk"].location = (0.42, -0.30, 0.06 + h + 0.05)
        flick(O["fl"], (0.42, -0.30, 0.06 + h + 0.12), t)
        show(O["gh"], t > 3.0)
        ask = t > 2.9
        O["you"].set((-0.48, 0.15, 0.03), 0.42, armL=(0.2, 0.1), armR=(1.45, 0.05) if ask else (0.2, 0.1), look=(0.10, lerp(0.15, -0.25, u)), mouth="o" if ask else "smile", brow=0.8 if ask else 0.1, t=t, arrow=False)
        return {"pts": {"p": (0.42, -0.9, 0.0)}, "g": t - T_GUESS, "u": u}
    if w == "corte":
        a = t - T_CLIMB
        g = t - T_GAS
        flick(O["big"], (0.05, 0.18, 1.62), t, 1.0)
        P = [V((-0.48, -0.10, 1.13)), V((-0.10, -0.10, 1.09)), V((-0.02, -0.10, 1.20)), V((0.03, -0.10, 1.60))]
        Q = [V((0.48, -0.10, 1.13)), V((0.10, -0.10, 1.09)), V((0.02, -0.10, 1.20)), V((0.03, -0.10, 1.60))]
        for i, o in enumerate(O["liq"]):
            c = (t * 0.45 + i / 16) % 1
            put(o, tuple(path(P if i % 2 else Q, c)), None, pop(a, 1.0 + 0.06 * i, 0.3) * min(1.0, c * 9) * min(1.0, (1 - c) * 9))
        for i, o in enumerate(O["gas"]):
            c = (t * 0.7 + i / 16) % 1
            q = i * 2.39996
            put(o, (0.05 + (0.05 + 0.20 * c) * C(q), -0.26, 1.66 + 0.52 * c), None, pop(g, 0.5 + 0.05 * i, 0.3) * min(1.0, c * 8) * (1 - c) * 1.35)
        for i, o in enumerate(O["sp"]):
            c = (t * 1.1 + i / 12) % 1
            q = i * 2.39996 + 1
            put(o, (0.05 + 0.34 * C(q) * (0.8 + 0.3 * c), -0.30, 2.02 + 0.30 * S(q) + 0.16 * c), None, pop(g, 2.4, 0.3) * S(PI * c) * 1.2)
        return {"pts": {"w": (-0.62, -0.5, 1.36), "l": (0.70, -0.5, 1.36), "v": (0.80, -0.5, 1.92)}, "a": a, "g": g}
    if w == "saida":
        a = t - T_OUT
        flick(O["f2"], (0, 0, 0.88), t)
        for L, x0, d in ((O["h2o"], -0.52, 0.0), (O["co2"], 0.52, 1 / 12)):
            for i, o in enumerate(L):
                c = (t * 0.26 + i / 6 + d) % 1
                x = lerp(0.0, x0, smooth(c / 0.35)) + (0.17 if i % 2 else -0.17) * smooth(c / 0.35)      # two columns, one in front of the other: they never run into each other
                put(o, (x, -0.35 if i % 2 else -0.15, 1.36 + 1.42 * c), (0, 0.45 * S(i * 1.7 + t), 0), pop(a, 0.4 + (1.4 if L is O["co2"] else 0), 0.3) * min(1.0, c * 7) * min(1.0, (1 - c) * 7) * 0.92)
        return {"pts": {"a": (-0.72, -0.6, 1.16), "b": (0.74, -0.6, 1.16)}, "a": a}
    if w == "balanca":
        a = t - T_SCALE
        u = smooth((a - 0.8) / 3.8)
        ang = lerp(0.0, 0.20, u)
        O["beam"].matrix_basis = T((0, 0, 1.22)) @ R(ang, 4, "Y")
        m = O["beam"].matrix_basis
        h = lerp(0.86, 0.26, u)
        up = lambda v: V((v.x, v.y, v.z))    # noqa: E731
        p = up(m @ V((-0.80, 0, 0.08)))
        O["c5"].matrix_basis = m @ T((-0.80, 0, 0.08 + h / 2)) @ cena.Matrix.Diagonal((1, 1, h, 1))
        O["w5"].matrix_basis = m @ T((-0.80, 0, 0.08 + h + 0.04))
        q = m @ V((-0.80, 0, 0.08 + h + 0.10))
        flick(O["f5"], tuple(q), t)
        O["wt"].matrix_basis = m @ T((0.80, 0, 0.08))
        return {"pts": {"c": (p.x, -0.5, p.z - 0.30), "w": (0.80, -0.5, 0.62)}, "a": a, "u": u}
    if w == "bolo":
        y = t - T_ASK
        for i, (f, p) in enumerate(O["cn"]):
            flick(f, p, t, pop(y, 0.3 + 0.16 * i, 0.2) if y < 9 else 1.0, i)
        n = sum(1 for i in range(9) if y > 0.4 + 0.16 * i)
        O["y6"].set((0.0, 0.98, 0.10), 0.0, armL=(0.1, 1.9 + 0.3 * S(t * 7)), armR=(0.1, 1.9 - 0.3 * S(t * 7)), look=(0, -0.15), mouth="laugh", t=t, arrow=True)
        for b, x, s in zip(O["p6"], (-0.92, 0.92), (0, 2)):
            b.set((x, 0.80, 0.05), -0.25 if x > 0 else 0.25, armL=(1.3 + 0.2 * S(t * 11 + s), -0.35), armR=(1.3 + 0.2 * S(t * 11 + s), -0.35), look=(0, -0.1), mouth="smile", t=t + s, arrow=False)
        return {"pts": {}, "y": y, "n": n}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "mesa":
        if row["g"] > 0:
            return (["ESCORREU TUDO?", "O PAVIO COMEU?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 60)
        return ("QUEIMANDO…", None, CREAM, INK) if row["u"] < 0.97 else ("E O PRATO TÁ LIMPO!", None, RED, CREAM, 56)
    if w == "corte":
        return ("O PAVIO É UM CANUDINHO", None, CREAM, INK, 50) if row["a"] < 2.4 else ("A CERA SOBE", None, GOLD, INK, 62) if row["g"] < 0.6 else ("VIROU GÁS!", None, TEAL, CREAM) if row["g"] < 2.6 else ("É O GÁS QUE QUEIMA", None, RED, CREAM, 56)
    if w == "saida":
        return ("FOI PRO AR!", None, TEAL, CREAM)
    if w == "balanca":
        return ("EMPATE", None, CREAM, INK) if row["u"] < 0.04 else ("FICANDO MAIS LEVE…", None, GOLD, INK, 56)
    return (f"{row['n']} VELA{'S' if row['n'] != 1 else ''}", None, GOLD, INK)


EP = dict(
    end=END, title=("PRA ONDE VAI", "A CERA DA VELA?"), counter=counter, fstop=3.8,
    shots=[(0, "mesa", (0.0, 0, 1.18), 4.6, -4, 8), (T_GUESS, "mesa", (0.02, 0, 1.12), 4.3, 3, 9), (T_CLIMB, "mesa", (0.05, 0, 1.08), 4.1, -3, 9), (T_CLIMB, "corte", (0.05, 0, 1.46), 4.6, -3, 4, "cut"), (T_GAS, "corte", (0.05, 0, 1.62), 3.9, 1, 4), (T_OUT, "corte", (0.05, 0, 1.70), 3.7, 3, 4), (T_OUT, "saida", (0, 0, 1.52), 4.8, -3, 4, "cut"), (T_SCALE, "saida", (0, 0, 1.52), 4.6, 3, 4), (T_SCALE, "balanca", (0, 0, 1.25), 4.7, -3, 6, "cut"), (T_ASK, "balanca", (0, 0, 1.25), 4.5, 3, 6),
           (T_ASK, "bolo", (0, 0, 1.28), 4.8, 4, 12, "cut"), (T_CARD - 0.1, "bolo", (0, 0, 1.28), 4.7, -3, 12), (T_CARD + 1.2, "bolo", (0, 0, 0.75), 7.6, -3, 11)],
    caps=[(0.0, "A VELA ERA DESTE TAMANHO…"), (2.7, "CADÊ O RESTO?", GOLD, INK), (T_GUESS, "NO PRATO NÃO TÁ"), (T_CLIMB, "O CALOR DERRETE A CERA"), (T_CLIMB + 2.0, "ELA SOBE PELO PAVIO", GOLD, INK), (T_CLIMB + 3.8, "IGUAL ÁGUA NO PAPEL TOALHA"), (T_GAS, "LÁ EM CIMA ELA VIRA GÁS", TEAL, CREAM), (T_GAS + 2.4, "O FOGO COME A CERA, NÃO O FIO", RED, CREAM), (T_OUT, "E O QUE SOBRA?"), (T_OUT + 0.9, "VAPOR DE ÁGUA…", TEAL, CREAM), (T_OUT + 2.4, "E GÁS CARBÔNICO", GOLD, INK), (T_OUT + 4.4, "OS DOIS VÃO EMBORA PELO AR"), (T_SCALE, "QUER A PROVA?"), (T_SCALE + 1.4, "A VELA VAI PERDENDO PESO", GOLD, INK), (T_SCALE + 4.4, "A CERA ESTÁ VOANDO", TEAL, CREAM), (T_ASK, "NO SEU PRÓXIMO BOLO"), (T_ASK + 1.6, "VÃO QUANTAS VELAS?", GOLD, INK)],
    tags=[(2.9, T_CLIMB, "p", "LIMPINHO", CREAM, INK, 0, 28), (T_CLIMB + 0.5, T_GAS, "w", "PAVIO", CREAM, INK, 0, 30), (T_CLIMB + 1.4, T_GAS, "l", "CERA LÍQUIDA", GOLD, INK, 0, 28), (T_GAS + 0.8, T_OUT, "v", "CERA EM GÁS", TEAL, CREAM, 0, 28), (T_OUT + 0.9, T_SCALE, "a", "ÁGUA", TEAL, CREAM, 0, 30), (T_OUT + 2.4, T_SCALE, "b", "GÁS CARBÔNICO", GOLD, INK, 0, 26)],
    card=(T_CARD, [(GOLD, "A CERA SOBE", "derrete e sobe pelo pavio"), (RED, "VIRA GÁS E QUEIMA", "é ela que alimenta o fogo"), (TEAL, "VAI PRO AR", "vapor de água e gás carbônico")], "PRÓXIMO: PRA QUE SERVE A PEDRA NO TRILHO DO TREM?"),
    cues=[(0.3, "slide-down.wav", 0.35), (2.7, "ding.wav", 0.35), (T_GUESS, "squeak.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_CLIMB + 0.2, "drip.wav", 0.35), (T_CLIMB + 2.0, "power-up.wav", 0.35), (T_GAS + 0.4, "puff.wav", 0.35), (T_GAS + 2.4, "fire_roar.wav", 0.15), (T_GAS + 2.6, "ding.wav", 0.35), (T_OUT + 0.6, "drip.wav", 0.3), (T_OUT + 0.9, "ding.wav", 0.3), (T_OUT + 2.4, "ding.wav", 0.35), (T_OUT + 4.4, "puff.wav", 0.3), (T_SCALE + 0.2, "clink.wav", 0.35), (T_SCALE + 1.4, "slide-down.wav", 0.2), (T_SCALE + 4.6, "clonk.wav", 0.35), (T_ASK + 0.4, "crowd_shout.wav", 0.12), (T_ASK + 1.6, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

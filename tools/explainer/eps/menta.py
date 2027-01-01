"""CuboLab EP135: "Por que a bala de menta explode o refri?" (thousands of tiny pits). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_FIZZ, T_ROUGH, T_BORN, T_SINK, T_PH, T_CRUSH, T_ASK, T_CARD = 4.2, 8.0, 11.4, 14.8, 18.4, 23.2, 27.6, 32.6, 36.8
BP = [(0.0, 0.0), (0.36, 0.0), (0.42, 0.06), (0.42, 0.32), (0.385, 0.42), (0.42, 0.55), (0.42, 1.12), (0.36, 1.34), (0.20, 1.56), (0.125, 1.70), (0.125, 1.86), (0.0, 1.86)]


def bottle(M, name="bt", s=1.0, cola=(0.24, 0.10, 0.06)):
    """A bottle of dark soda, its foot at z 0, open at the top (no brand, just a red band)."""
    li, gl = mat("cola", cola, 0.15), glass("btg", (0.80, 0.92, 0.94), 0.24)
    e = empty(name)
    q = [lathe(name + "l", [(0.93 * r * s, (z + 0.02) * s) for r, z in BP[:-3]] + [(0.0, 1.57 * s)], li, seg=48), lathe(name + "g", [(r * s, z * s) for r, z in BP[:-1]] + [(0.105 * s, 1.86 * s)], gl, seg=48), lathe(name + "b", [(0.428 * s, 0.62 * s), (0.436 * s, 0.63 * s), (0.436 * s, 1.03 * s), (0.428 * s, 1.04 * s)], mat("band", (0.94, 0.42, 0.24), 0.5), seg=48), ring(name + "r", (0, 0, 1.69 * s), 0.128 * s, 0.022 * s, mat("band", (0.94, 0.42, 0.24), 0.5), seg=32)]
    for o in q:
        o.parent = e
    return e


def mint(name, m, s=1.0):
    return lathe(name, [(0.0, -0.062 * s), (0.07 * s, -0.060 * s), (0.105 * s, -0.035 * s), (0.115 * s, 0.0), (0.105 * s, 0.035 * s), (0.07 * s, 0.060 * s), (0.0, 0.062 * s)], m, seg=28)


def build(st):
    M = st.M
    O = {}
    mw = mat("mint", (0.95, 0.97, 0.95), 0.75)
    fo = mat("foam", (0.90, 0.70, 0.48), 0.6)
    # ---- the fountain in the yard
    st.set("quintal", 5.8, 4.8, (0.52, 0.70, 0.36), (0.56, 0.78, 0.92))
    for i in range(12):
        box("fe", (-2.6 + 0.47 * i, 1.9, 0.62), (0.40, 0.09, 1.25), mat("fen%d" % (i % 2), ((0.94, 0.90, 0.82), (0.88, 0.84, 0.75))[i % 2], 0.8), 0.03)
    O["bt"] = bottle(M, "bta", 0.80)
    O["bt"].location = (0.12, 0, 0.03)
    O["mi"] = [mint("mi", mw, 0.85) for _ in range(3)]
    O["you"] = Boneco(M, you=True, s=1.05)
    O["jet"] = [ball("jt", (0, 0, 0), 0.085, fo, 14) for _ in range(120)]
    O["pud"] = blob("pd", (0, 0, 0), (0.95, 0.60, 0.018), mat("cola2", (0.46, 0.24, 0.14), 0.15), 36)
    # ---- the sweet, very near
    st.set("bala", 5.8, 4.8, (0.34, 0.18, 0.12), (0.26, 0.13, 0.09))
    big = mat("mint", (0.95, 0.97, 0.95), 0.75)
    O["big"] = blob("bg", (0, 0.35, 1.35), (1.45, 0.95, 1.05), big, 64)
    rr = random.Random(7)
    O["pit"] = []
    dk = mat("pit", (0.74, 0.80, 0.78), 0.9)
    for i in range(46):
        for k in range(400):                                      # every pit has its own place, none grows into another
            a, b = rr.uniform(-1.15, 1.15), rr.uniform(-0.95, 1.05)
            n = V((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
            p = V((0 + 1.45 * n.x, 0.35 + 0.95 * n.y, 1.35 + 1.05 * n.z))
            r = rr.uniform(0.05, 0.11 if k < 200 else 0.07)
            if all((p - p2).length > 1.33 * (r + r2) + 0.02 for p2, _, r2 in O["pit"]):
                break
        nn = V((n.x / 1.45, n.y / 0.95, n.z / 1.05)).normalized()
        o = ring("pt", (0, 0, 0), r, r * 0.30, dk, (0, 0, 0), 20)
        o.matrix_basis = T(p) @ nn.to_track_quat("Z", "Y").to_matrix().to_4x4()
        c = cyl("pc", (0, 0, 0), r * 0.86, 0.012, mat("pit2", (0.52, 0.60, 0.58), 0.9), 18)
        c.matrix_basis = T(p + nn * 0.004) @ nn.to_track_quat("Z", "Y").to_matrix().to_4x4()
        O["pit"].append((p, nn, r))
    bub = glass("bub", (0.95, 0.88, 0.78), 0.55)
    O["bb"] = [ball("bb", (0, 0, 0), 0.10, bub, 18) for _ in range(46)]
    O["fr"] = [ball("fr", (0, 0, 0), 0.030, mat("gas", (0.98, 0.82, 0.60), 0.4), 8) for _ in range(40)]
    # ---- it sinks
    st.set("fundo", 5.8, 4.8, (0.80, 0.66, 0.50), (0.34, 0.50, 0.52))
    O["b2"] = bottle(M, "btb", 1.55, (0.42, 0.21, 0.13))
    O["b2"].location = (0, 0.45, 0.03)
    for o in O["b2"].children:                                    # no band here: we look at what happens inside
        if o.name.startswith("btbb"):
            o.scale, o.location = (1e-4, 1e-4, 1e-4), (0, 0, 0.5)
    O["m2"] = mint("m2", mw, 1.45)
    O["b3"] = [ball("b3", (0, 0, 0), 0.055, mat("gasb", (0.99, 0.88, 0.70), 0.4), 12) for _ in range(90)]
    # ---- before and after: the same
    st.set("teste", 5.8, 4.6, (0.86, 0.84, 0.78), (0.44, 0.60, 0.62))
    O["cup"] = []
    for i, x in enumerate((-0.72, 0.72)):
        lathe("cg", [(0.0, 0.0), (0.36, 0.0), (0.44, 0.95), (0.42, 0.95), (0.34, 0.03), (0.0, 0.03)], glass("cupg", (0.85, 0.94, 0.95), 0.22), (x, 0, 0.03), 40)
        lathe("cl", [(0.0, 0.04), (0.335, 0.04), (0.395, 0.66), (0.0, 0.66)], mat("cola", (0.24, 0.10, 0.06), 0.15), (x, 0, 0.03), 40)
    O["m3"] = mint("m3", mw, 1.0)
    O["pap"] = [box("pa", (0, 0, 0), (0.20, 0.03, 1.15), mat("paper", (0.96, 0.90, 0.60), 0.8), 0.01) for _ in (0, 1)]
    O["wet"] = [box("pw", (0, 0, 0), (0.204, 0.034, 0.42), mat("acid", (0.96, 0.46, 0.22), 0.7), 0.01) for _ in (0, 1)]
    O["eq"] = [box("eq", (0, 0, 0), (0.42, 0.07, 0.10), M["accent"], 0.02) for _ in (0, 1)]
    # ---- whole and crushed
    st.set("moida", 5.8, 4.8, (0.52, 0.70, 0.36), (0.56, 0.78, 0.92))
    O["c1"], O["c2"] = bottle(M, "btc", 0.62), bottle(M, "btd", 0.62)
    O["c1"].location, O["c2"].location = (-0.72, 0, 0.03), (0.72, 0, 0.03)
    O["j1"] = [ball("j1", (0, 0, 0), 0.070, fo, 12) for _ in range(70)]
    O["j2"] = [ball("j2", (0, 0, 0), 0.050, fo, 12) for _ in range(26)]
    O["dst"] = [ball("ds", (0, 0, 0), 0.020 + 0.012 * (i % 3), mw, 8) for i in range(24)]
    O["pl"] = [mint("pl", mw, 0.75), None]
    return O


def jet(balls, t, x, z0, h, on, width=0.10, seed=0, floor=0.06):
    """A fountain of foam: balls go up in a column, open at the top and fall round it."""
    n = len(balls)
    for i, o in enumerate(balls):
        u = (t * 0.95 + i / n) % 1
        a = 2.39 * i + seed
        up = 0.52
        if u < up:
            q = u / up
            p = (x + (0.035 + width * q * q) * math.cos(a), 0.0 + (0.035 + width * q * q) * math.sin(a), z0 + h * (1 - (1 - q) ** 2) * (0.90 + 0.10 * math.sin(3 * i)))
            k = 0.55 + 0.65 * q
        else:
            q = (u - up) / (1 - up)
            r = width + 0.62 * q * (0.6 + 0.4 * abs(math.sin(1.7 * i))) * min(1.0, h / 1.2 + 0.25)
            top = z0 + h * (0.90 + 0.10 * math.sin(3 * i))
            p = (x + r * math.cos(a), r * 0.75 * math.sin(a), max(floor, top - (top - floor) * q * q))
            k = 1.2 - 0.8 * q
        put(o, p, None, max(0.0, k * on))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "quintal":
        y = t - T_ASK
        tt = t if y < 0 else y + 0.4
        dr = smooth((tt - 0.5) / 0.5)
        on = smooth((tt - 1.25) / 0.35) * (1 - 0.92 * smooth((tt - 6.4) / 0.9)) if y < 0 else smooth((tt - 0.6) / 0.35)
        h = 1.75 * (1 + 0.06 * S(t * 9))
        for i, o in enumerate(O["mi"]):
            f = (tt - 0.55 - 0.13 * i) / 0.42
            z = lerp(2.75, 1.50, min(1.0, max(0.0, f)) ** 2)
            put(o, (0.12, 0, z), (0.2 * i, 2.0 * f, 0), 1.0 if f < 1 and tt < 1.6 else 0.0)
        jet(O["jet"], t, 0.12, 1.50, h * max(0.05, on), 1.0 if on > 0.03 else 0.0)
        put(O["pud"], (0.12, -0.05, 0.045), None, max(1e-4, smooth((tt - 1.6) / 3.0)))
        run = smooth((tt - 1.3) / 0.7)
        if tt < 1.3:
            O["you"].set((-0.55, -0.35, 0.03), 0.75, armR=(2.6, -0.15), armL=(0.2, 0.2), look=(0.1, 0.35), mouth="smile", t=t, arrow=True)
        else:
            O["you"].set((lerp(-0.55, -1.02, run), -0.35 - 0.2 * run, 0.03 + 0.05 * abs(S(t * 9)) * (1 if on > 0.3 else 0)), 0.55, armL=(2.6, 0.3 + 0.2 * S(t * 9)), armR=(2.6, 0.3 - 0.2 * S(t * 9)), look=(0.05, 0.40), mouth="laugh", brow=0.9, t=t, arrow=True)
        return {"pts": {"t": (0.12, -0.5, 3.0)}, "g": t - T_GUESS, "y": y}
    if w == "bala":
        a, r, b = t - T_FIZZ, t - T_ROUGH, t - T_BORN
        for i, (o, (p, n, rad)) in enumerate(zip(O["bb"], O["pit"])):
            c = 1.6 + 0.5 * (i % 4) * 0.4
            u = ((t + 0.37 * i) % c) / c
            k = smooth(u / 0.55)
            q = p + n * (0.03 + 0.10 * k)
            if u > 0.55:
                v = (u - 0.55) / 0.45
                q = q + V((0.06 * S(5 * v + i), -0.10 * v, 2.3 * v * v + 0.2 * v))
            put(o, tuple(q), None, (0.25 + 1.05 * k) * smooth((1 - u) / 0.07) * smooth(u / 0.05) * pop(b, 0.02 * i, 0.3) if b > 0 else 0.0)
        for i, o in enumerate(O["fr"]):                           # the gas that hides in the drink
            an = 2.39 * i + 0.3 * t
            q = V((1.75 * C(an) * (0.5 + 0.5 * ((i * 0.618) % 1)), -0.95 - 0.15 * S(t + i), 1.5 + 1.35 * S(an * 1.3)))
            put(o, tuple(q), None, pop(a, 0.03 * i, 0.2) * (1.0 if b < 0 else 0.6))
        return {"pts": {"p": (0.18, -1.0, 1.72), "g": (-0.62, -1.1, 2.58)}, "a": a, "r": r, "b": b}
    if w == "fundo":
        a = t - T_SINK
        f = min(1.0, max(0.0, (a - 0.5) / 1.6))
        z = lerp(2.35, 0.28, f)
        wob = 0.10 * S(f * 14) * (1 - f)
        # laid in front of the dark drink, so that we can follow it
        put(O["m2"], (wob, -0.28, z), (0.35 * S(f * 9), 0.4 * S(f * 11), 0), 1.0 if a > 0.3 else 0.0)
        for i, o in enumerate(O["b3"]):
            u = (t * 0.75 + i * 0.5698) % 1
            z0 = lerp(2.35, z, ((i * 0.37) % 1)) if f < 1 else 0.36
            zz = z0 + (2.70 - z0) * u ** 1.3
            wd = 0.50 if zz < 1.9 else lerp(0.50, 0.14, smooth((zz - 1.9) / 0.6))
            x = wd * (2 * ((i * 0.7548) % 1) - 1) * (0.25 + 0.75 * min(1.0, u * 2.2)) + 0.03 * S(7 * u + i)
            put(o, (x, -0.22 - 0.12 * abs(C(2.39 * i)), zz), None, (0.45 + 1.0 * u) if a > 0.55 and zz < 2.68 else 0.0)
        return {"pts": {"m": (0.0, -0.6, z - 0.32 if z > 0.7 else 0.78)}, "a": a, "f": f}
    if w == "teste":
        a = t - T_PH
        for i in (0, 1):
            x = (-0.72, 0.72)[i]
            k = smooth((a - 0.5 - 0.9 * i) / 0.35) * (1 - smooth((a - 1.3 - 0.9 * i) / 0.4))
            z = lerp(2.05, 1.02, k)
            put(O["pap"][i], (x, -0.02, z), (0, 0.05 * S(t * 2 + i), 0), 1.0)
            put(O["wet"][i], (x - 0.37 * S(0.05 * S(t * 2 + i)), -0.02, z - 0.37 * C(0.05 * S(t * 2 + i))), (0, 0.05 * S(t * 2 + i), 0), 1.0 if a > 1.3 + 0.9 * i else 0.0)
        put(O["m3"], (0.72, -0.05, 0.32), (0.3, 0.2, 0), 1.0)
        for i, o in enumerate(O["eq"]):
            put(o, (0, -0.1, 2.02 + 0.17 * i), None, pop(a, 2.7, 0.3))
        return {"pts": {"a": (-0.72, -0.5, 0.42), "b": (0.72, -0.5, 0.42)}, "a": a}
    if w == "moida":
        a = t - T_CRUSH
        jet(O["j1"], t, -0.72, 1.17, 1.75 * smooth((a - 0.5) / 0.4), 1.0 if a > 0.5 else 0.0, 0.07)
        jet(O["j2"], t, 0.72, 1.17, 0.26 * smooth((a - 1.2) / 0.4), 0.9 if a > 1.2 else 0.0, 0.05, 1.0)
        for i, o in enumerate(O["dst"]):
            u = (a - 0.4 - 0.02 * i) / 0.8
            put(o, (0.72 + 0.10 * S(2.4 * i) * (1 - u), 0.08 * C(2.4 * i) * (1 - u), lerp(2.55, 1.15, min(1, max(0, u)) ** 2)), None, 1.0 if u < 1 else 0.0)
        put(O["pl"][0], (-0.72, 0, lerp(2.55, 1.15, min(1, max(0, a / 0.5)) ** 2)), (0, 6 * a, 0), 1.0 if a < 0.5 else 0.0)
        return {"pts": {"a": (-0.72, -0.5, 0.62), "b": (0.72, -0.5, 0.62), "h": (0.80, -0.4, 1.98)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "quintal":
        if row["y"] > 0:
            return ("SÓ LÁ FORA, HEIN!", None, GOLD, INK, 58)
        return ("3, 2, 1…", None, CREAM, INK) if t < 1.3 else ("CORRE!", None, RED, CREAM) if row["g"] < 0 else (["ÁCIDO?", "AÇÚCAR?"][min(1, int(row["g"] / 1.9))], None, CREAM, INK)
    if w == "bala":
        return ("GÁS PRESO NA BEBIDA", None, CREAM, INK, 54) if row["r"] < 0 else ("BURAQUINHOS: MILHARES", None, GOLD, INK, 50) if row["b"] < 0 else ("CADA UM FAZ BOLHA", None, RED, CREAM, 56)
    if w == "fundo":
        return ("AFUNDA RÁPIDO", None, CREAM, INK, 60) if row["f"] < 1 else ("BOLHAS DE BAIXO A CIMA", None, RED, CREAM, 48)
    if w == "teste":
        return ("ACIDEZ: ANTES E DEPOIS", None, CREAM, INK, 48) if row["a"] < 2.6 else ("IGUALZINHA", None, TEAL, CREAM, 60)
    return ("INTEIRA × MOÍDA", None, CREAM, INK, 60)


EP = dict(
    end=END, title=("POR QUE A BALA DE MENTA", "EXPLODE O REFRI?"), counter=counter, fstop=3.3,
    shots=[(0, "quintal", (0.05, 0, 1.55), 5.0, -4, 6), (T_FIZZ, "quintal", (0.05, 0, 1.65), 4.7, 4, 6), (T_FIZZ, "bala", (0, 0, 1.55), 6.0, -5, 5, "cut"), (T_ROUGH, "bala", (0, 0, 1.50), 5.2, 0, 5), (T_BORN, "bala", (0.05, 0, 1.55), 3.3, 5, 6), (T_SINK, "bala", (0, 0, 1.65), 4.2, 0, 6), (T_SINK, "fundo", (0, 0, 1.55), 4.8, -4, 5, "cut"), (T_PH, "fundo", (0, 0, 1.55), 4.4, 4, 5),
           (T_PH, "teste", (0, 0, 1.30), 4.4, -4, 7, "cut"), (T_CRUSH, "teste", (0, 0, 1.30), 4.1, 4, 7), (T_CRUSH, "moida", (0, 0, 1.55), 4.9, -4, 6, "cut"), (T_ASK, "moida", (0, 0, 1.55), 4.7, 4, 6), (T_ASK, "quintal", (0.05, 0, 1.60), 5.0, 4, 6, "cut"), (T_CARD - 0.1, "quintal", (0.05, 0, 1.60), 4.8, -3, 6), (T_CARD + 1.2, "quintal", (0, 0, 0.95), 7.6, -3, 6)],
    caps=[(0.0, "3 BALINHAS DENTRO DO REFRI"), (1.6, "PSSSSSHHHH!", GOLD, INK), (T_GUESS, "SERÁ REAÇÃO QUÍMICA?"), (T_FIZZ, "TODO REFRI TEM GÁS ESCONDIDO"), (T_FIZZ + 1.9, "ELE QUER SAIR, MAS FALTA ONDE", GOLD, INK), (T_ROUGH, "A BALA PARECE LISA… NÃO É"), (T_ROUGH + 1.8, "ELA É CHEIA DE BURAQUINHOS", RED, CREAM), (T_BORN, "CADA BURAQUINHO VIRA UMA BOLHA"), (T_BORN + 1.9, "TODAS AO MESMO TEMPO!", GOLD, INK), (T_SINK, "E ELA É PESADA: VAI PRO FUNDO"), (T_SINK + 2.3, "A BOLHA EMPURRA TUDO PRA CIMA", RED, CREAM), (T_PH, "QUÍMICA? MEDIRAM O ÁCIDO"), (T_PH + 2.6, "NÃO MUDOU NADA", GOLD, INK), (T_CRUSH, "E SE MOER A BALA?"), (T_CRUSH + 1.8, "SÓ UNS 30 CENTÍMETROS", RED, CREAM), (T_ASK, "O SEU FOI ATÉ ONDE?"), (T_ASK + 2.0, "NUNCA NA COZINHA DA MÃE", GOLD, INK)],
    tags=[(T_FIZZ + 0.5, T_ROUGH, "g", "GÁS", CREAM, INK, 0, 36), (T_ROUGH + 1.6, T_SINK, "p", "BURAQUINHO", RED, CREAM, 0, 32), (T_PH + 0.3, T_CRUSH, "a", "ANTES", CREAM, INK, 0, 34), (T_PH + 0.5, T_CRUSH, "b", "DEPOIS", CREAM, INK, 0, 34), (T_CRUSH + 0.3, T_ASK, "a", "INTEIRA", CREAM, INK, 0, 32), (T_CRUSH + 0.5, T_ASK, "b", "MOÍDA", CREAM, INK, 0, 32), (T_CRUSH + 1.8, T_ASK, "h", "30 CM", RED, CREAM, 0, 34)],
    card=(T_CARD, [(RED, "O GÁS JÁ ESTAVA LÁ", "só faltava lugar pra virar bolha"), (GOLD, "A BALA TEM MIL BURAQUINHOS", "cada um solta uma bolha"), (TEAL, "ELA AFUNDA", "e empurra tudo de baixo pra cima")], "PRÓXIMO: O GOLFINHO DORME COM MEIO CÉREBRO"),
    cues=[(0.55, "drip.wav", 0.4), (0.7, "drip.wav", 0.4), (0.85, "drip.wav", 0.4), (1.3, "splash.wav", 0.45), (1.4, "fire_roar.wav", 0.25), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.9, "clonk.wav", 0.25), (T_FIZZ, "sparkle.wav", 0.35), (T_ROUGH, "zip-up.wav", 0.3), (T_ROUGH + 1.8, "ding.wav", 0.35), *[(T_BORN + 0.25 * i, "drip.wav", 0.2) for i in range(12)], (T_SINK + 0.5, "slide-down.wav", 0.4), (T_SINK + 2.1, "clonk.wav", 0.4), (T_SINK + 2.4, "power-up.wav", 0.35), (T_PH + 0.6, "drip.wav", 0.35), (T_PH + 1.5, "drip.wav", 0.35), (T_PH + 2.7, "ding.wav", 0.45), (T_CRUSH + 0.5, "splash.wav", 0.4), (T_CRUSH + 1.2, "puff.wav", 0.35), (T_ASK + 0.3, "splash.wav", 0.4), (T_ASK + 2.0, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

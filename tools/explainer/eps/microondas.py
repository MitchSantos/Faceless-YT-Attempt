"""CuboLab EP144: "Por que o prato do micro-ondas gira?" (hot spots 6 cm apart). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_WAVE, T_SPOT, T_TEST, T_TURN, T_MID, T_ASK, T_CARD = 4.2, 7.8, 12.6, 17.0, 22.6, 27.4, 32.4, 36.8
HOT = [(-0.60 + 0.40 * i, -0.60 + 0.40 * j) for i in range(4) for j in range(4) if (i + j) % 2 == 0]      # the hot spots on the floor of the oven
HR = 0.17


def heat(x, y):
    """How hot it gets at this place, 0..1."""
    return max(0.0, 1 - min(math.hypot(x - a, y - b) for a, b in HOT) / 0.22)


def build(st):
    M = st.M
    O = {}
    dk, wh, gr = mat("mwd", (0.17, 0.19, 0.22), 0.5), mat("mww", (0.90, 0.90, 0.88), 0.45), mat("mwi", (0.62, 0.63, 0.60), 0.5)
    gl = glass("plate", (0.72, 0.92, 0.96), 0.42)
    # ---- in the kitchen
    st.set("cozinha", 5.8, 4.6, (0.80, 0.70, 0.56), (0.36, 0.60, 0.60))
    for i in range(7):
        for j in range(5):
            box("tl", (-2.4 + 0.8 * i, 1.93, 0.4 + 0.8 * j), (0.76, 0.02, 0.76), mat("tile", (0.52, 0.74, 0.72), 0.4), 0.02)
    x0, z0 = -0.20, 0.62
    q = [box("m0", (x0, 0.55, z0 + 0.03), (2.10, 1.0, 0.07), wh, 0.03), box("m1", (x0, 0.55, z0 + 1.17), (2.10, 1.0, 0.07), wh, 0.03), box("m2", (x0 - 1.02, 0.55, z0 + 0.60), (0.07, 1.0, 1.20), wh, 0.03), box("m3", (x0 + 0.83, 0.55, z0 + 0.60), (0.46, 1.0, 1.20), wh, 0.03), box("m4", (x0 - 0.1, 1.02, z0 + 0.60), (1.9, 0.05, 1.20), gr, 0.0), box("m5", (x0 - 0.20, 0.55, z0 + 0.075), (1.58, 0.92, 0.02), gr, 0.0)]
    q += [box("d0", (x0 - 0.20, 0.03, z0 + 0.10), (1.70, 0.07, 0.17), dk, 0.03), box("d1", (x0 - 0.20, 0.03, z0 + 1.10), (1.70, 0.07, 0.17), dk, 0.03), box("d2", (x0 - 0.98, 0.031, z0 + 0.60), (0.15, 0.07, 1.10), dk, 0.03), box("d3", (x0 + 0.575, 0.031, z0 + 0.60), (0.15, 0.07, 1.10), dk, 0.03), tube("d4", [(x0 + 0.555, -0.06, z0 + 0.28), (x0 + 0.555, -0.10, z0 + 0.32), (x0 + 0.555, -0.10, z0 + 0.88), (x0 + 0.555, -0.06, z0 + 0.92)], 0.026, wh)]
    q += [box("k%d" % i, (x0 + 0.74 + 0.10 * (i % 3), 0.035, z0 + 0.62 - 0.12 * (i // 3)), (0.075, 0.03, 0.085), mat("key", (0.70, 0.72, 0.72), 0.5), 0.012) for i in range(9)]
    q += [box("k9", (x0 + 0.84, 0.035, z0 + 0.98), (0.32, 0.03, 0.19), dk, 0.02), box("k8", (x0 + 0.84, 0.030, z0 + 0.17), (0.30, 0.03, 0.12), mat("push", (0.16, 0.78, 0.62), 0.4), 0.02)]
    q += [box("ct", (0, 0.55, 0.33), (5.8, 1.5, 0.58), mat("bench", (0.92, 0.88, 0.80), 0.6), 0.03)]
    box("win", (x0 - 0.20, 0.028, z0 + 0.60), (1.46, 0.012, 0.86), glass("window", (0.50, 0.74, 0.84), 0.05), 0.0)
    ball("bulb", (x0 - 0.75, 0.85, z0 + 0.98), 0.05, mat("bulbm", (1.0, 0.90, 0.60), 0.3, emit=(1.0, 0.85, 0.5), strength=2.0), 16)
    pl = [lathe("p0", [(0.0, 0.0), (0.56, 0.0), (0.60, 0.05), (0.57, 0.05), (0.54, 0.022), (0.0, 0.022)], gl, seg=56), lathe("p1", [(0.0, 0.022), (0.20, 0.022), (0.36, 0.05), (0.38, 0.065), (0.34, 0.06), (0.0, 0.04)], M["white"], (-0.08, 0, 0), 44)]
    pl += [blob("r0", (-0.12, 0.05, 0.10), (0.17, 0.14, 0.09), mat("rice", (0.97, 0.94, 0.84), 0.9), 22), blob("r1", (0.06, 0.10, 0.09), (0.11, 0.10, 0.07), mat("beans", (0.36, 0.20, 0.15), 0.6), 20), blob("r2", (0.02, -0.12, 0.085), (0.16, 0.08, 0.05), mat("steak", (0.52, 0.30, 0.20), 0.7), 20), blob("r3", (-0.18, -0.13, 0.085), (0.08, 0.06, 0.05), mat("basil", (0.28, 0.56, 0.26), 0.7), 14)]
    pl += [cyl("g0", (0.42, 0.0, 0.13), 0.095, 0.21, mat("mug", (0.94, 0.42, 0.30), 0.4), 32), ring("g1", (0.545, 0, 0.13), 0.055, 0.018, mat("mug", (0.94, 0.42, 0.30), 0.4), (PI / 2, 0, 0), 24), cyl("g2", (0.42, 0.0, 0.232), 0.080, 0.012, mat("milk", (0.58, 0.36, 0.24), 0.5), 28)]
    O["pl"] = join("plate", pl)
    O["pl0"] = (x0 - 0.20, 0.52, z0 + 0.10)
    O["you"] = Boneco(M, you=True, s=0.92)
    # ---- the waves inside: an oven with its front and its lid taken off
    for nm in ("ondas", "teste"):
        st.set(nm, 5.8, 4.8, (0.78, 0.70, 0.58), (0.30, 0.34, 0.46) if nm == "ondas" else (0.36, 0.60, 0.60))
        if nm == "ondas":
            merge("ov", [box("o0", (0, 0.05, 0.05), (2.10, 1.86, 0.08), wh, 0.03), box("o1", (-1.02, 0.05, 0.60), (0.07, 1.86, 1.14), wh, 0.03), box("o2", (1.02, 0.05, 0.60), (0.07, 1.86, 1.14), wh, 0.03), box("o3", (0, 0.95, 0.60), (2.10, 0.07, 1.14), wh, 0.03)])
            box("oi", (0, 0.05, 0.098), (1.94, 1.74, 0.012), gr, 0.0)
            wm = mat("wave", (1.0, 0.56, 0.06), 0.4, emit=(1.0, 0.42, 0.02), strength=0.35)
            O["wv"] = [tube("wv", [(0, 0, 0)] * 61, 0.026, wm) for _ in range(3)]
            O["src"] = join("src", [box("s0", (0, 0, 0), (0.10, 0.40, 0.30), dk, 0.03), *[box("s1", (-0.055, -0.12 + 0.08 * k, 0), (0.012, 0.03, 0.20), mat("wave", (1.0, 0.72, 0.22), 0.4), 0.004) for k in range(4)]])
            O["src"].location = (0.94, 0.30, 0.78)
            O["hot"] = [cyl("ht", (0, 0, 0), HR, 0.016, mat("hotm", (0.90, 0.12, 0.08), 0.4, emit=(1.0, 0.10, 0.03), strength=0.15), 36) for _ in HOT]
            O["cold"] = [cyl("cd", (0, 0, 0), HR * 0.72, 0.012, mat("coldm", (0.12, 0.40, 0.84), 0.5), 30) for _ in range(8)]
            O["rul"] = join("rul", [box("u0", (0, 0, 0), (0.40, 0.03, 0.03), M["white"], 0.006), box("u1", (-0.20, 0, 0), (0.025, 0.10, 0.04), M["white"], 0.004), box("u2", (0.20, 0, 0), (0.025, 0.10, 0.04), M["white"], 0.004)])
            O["gp"] = lathe("gp", [(0.0, 0.0), (0.80, 0.0), (0.84, 0.04), (0.81, 0.04), (0.78, 0.018), (0.0, 0.018)], glass("plate2", (0.80, 0.95, 0.98), 0.22), seg=64)
            O["fd"] = [join("fd", [box("f0", (0, 0, 0.07), (0.20, 0.20, 0.12), mat("lasag", (0.96, 0.74, 0.34), 0.6), 0.03), box("f1", (0, 0, 0.135), (0.17, 0.17, 0.02), mat("tom", (0.86, 0.26, 0.16), 0.6), 0.01)]) for _ in range(2)]
            O["gz"] = [tube("gz", [(0, 0, 0.02 * k) for k in range(12)], 0.014, M["white"], taper=[S_ for S_ in [0.3 + 0.7 * math.sin(PI * k / 11) for k in range(12)]]) for _ in range(4)]
    # ---- the marshmallow test: one plate stands still, one goes round
    O["tr"] = []
    for s in (-1, 1):
        e = empty("tray", (0, 0, 0))
        q = lathe("tp", [(0.0, 0.0), (0.72, 0.0), (0.76, 0.05), (0.73, 0.05), (0.70, 0.022), (0.0, 0.022)], mat("tray", (0.44, 0.56, 0.66), 0.4), seg=60)
        q.parent = e
        L = []
        for i in range(-4, 5):
            for j in range(-4, 5):
                x, y = 0.15 * i, 0.15 * j
                if math.hypot(x, y) > 0.62:
                    continue
                a = cyl("mm", (x, y, 0.075), 0.062, 0.095, mat("marsh", (0.98, 0.95, 0.93), 0.8), 20)
                b = blob("mb", (x, y, 0.085), (0.080, 0.080, 0.075), mat("toast", (0.80, 0.50, 0.24), 0.7), 16)
                for o in (a, b):
                    o.parent = e
                L.append((a, b, x, y))
        O["tr"].append((e, L))
    return O


def bounce(P, u):
    """The path through the points P, drawn up to the part u (0..1), as a wavy line of 61 points."""
    seg = [(V(b) - V(a)).length for a, b in zip(P, P[1:])]
    tot = sum(seg)
    Q = []
    for k in range(61):
        d = min(tot * u, tot * k / 60)
        dd, i = d, 0
        while i < len(seg) - 1 and dd > seg[i]:
            dd -= seg[i]
            i += 1
        a, b = V(P[i]), V(P[i + 1])
        p = a.lerp(b, min(1.0, dd / seg[i]))
        Q.append(tuple(p + V((0, 0, 0.045 * math.sin(d * 26)))))
    return Q


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "cozinha":
        y = t - T_ASK
        O["pl"].matrix_basis = T(O["pl0"]) @ R(t * 1.5, 4, "Z")
        O["you"].set((0.92, -0.95, 0.03), 0.0 if y > 0 else -2.55 + 0.1 * S(t), look=(-0.55, 0.10) if y > 0 else (0.0, 0.05), mouth="flat" if y < 0 else "smile", armR=(0.3, 0.1), armL=(0.3, 0.1), brow=0.4, tilt=0.12 * S(t * 1.5) if y < 0 else 0.0, t=t, arrow=True)
        return {"pts": {"p": (-0.40, -0.3, 1.55)}, "g": t - T_GUESS, "y": y}
    if w == "ondas":
        a, s, m = t - T_WAVE, t - T_SPOT, t - T_MID
        R3 = [[(0.88, 0.30, 0.78), (-0.95, 0.62, 0.60), (-0.10, -0.75, 0.42), (0.95, 0.10, 0.36), (0.0, 0.85, 0.30), (-0.95, -0.20, 0.26)],
              [(0.88, 0.24, 0.82), (-0.30, 0.88, 0.70), (-0.95, -0.10, 0.52), (0.30, -0.78, 0.38), (0.95, 0.50, 0.30), (-0.50, 0.88, 0.24)],
              [(0.88, 0.36, 0.74), (0.10, -0.78, 0.60), (-0.95, 0.30, 0.44), (0.20, 0.88, 0.34), (0.95, -0.40, 0.26), (-0.60, -0.70, 0.20)]]
        for i, o in enumerate(O["wv"]):
            on = s < 0.6 and m < 0
            retube(o, bounce(R3[i], max(0.02, smooth((a - 0.5 - 0.5 * i) / 2.6))))
            show(o, on and a > 0.5 + 0.5 * i)
        for i, (o, (x, y)) in enumerate(zip(O["hot"], HOT)):
            put(o, (x, y - 0.0, 0.112), None, pop(s, 0.5 + 0.09 * i, 0.3) * (1 + 0.05 * S(t * 7 + i)))
        CD = [(-0.60 + 0.40 * i, -0.60 + 0.40 * j) for i in range(4) for j in range(4) if (i + j) % 2]
        for i, (o, (x, y)) in enumerate(zip(O["cold"], CD)):
            put(o, (x, y, 0.110), None, pop(s, 1.5 + 0.06 * i, 0.3))
        put(O["rul"], (-0.40, -0.40, 0.17), (0, 0, PI / 4), 0.0)
        O["rul"].matrix_basis = T((-0.40, -0.40, 0.15)) @ R(PI / 4, 4, "Z") @ cena.Matrix.Diagonal((1.414, 1, 1, 1)) @ cena.Matrix.Scale(max(1e-4, pop(s, 2.6, 0.3) if m < 0 else 1e-4), 4)
        show(O["gp"], m > 0)
        put(O["gp"], (0, 0.0, 0.135), None, 1.0 if m > 0 else 0.0)
        an = t * 1.7
        px, py = 0.60 * C(an), 0.60 * S(an)
        put(O["fd"][0], (px, py, 0.155), (0, 0, an), 1.0 if m > 0 else 0.0)
        put(O["fd"][1], (0, 0, 0.155), (0, 0, an), 1.0 if m > 0 else 0.0)
        for i, o in enumerate(O["gz"]):
            k = (t * 0.8 + i * 0.25) % 1
            put(o, (px + 0.05 * S(i * 2.1), py + 0.04 * C(i * 3.0), 0.33 + 0.22 * k), None, S(PI * k) if m > 0.8 else 0.0)
        return {"pts": {"s": (0.80, 0.0, 1.34), "h": (-0.60, -0.9, 0.30), "c": (0.62, -0.9, 0.30), "b": (0.62, -1.0, 0.45), "m": (0.0, -0.35, 0.60)}, "a": a, "s": s, "m": m}
    if w == "teste":
        a, b = t - T_TEST, t - T_TURN
        H = (2.30, 0.78)
        for k, (e, L) in enumerate(O["tr"]):
            turn = 0.0 if k == 0 else 1.9 * max(0.0, b + 0.4)
            cook = smooth((a - 1.2) / 2.6) if k == 0 else smooth((b - 1.0) / 2.8)
            tilt = 0.95
            e.matrix_basis = T((0.0, 0.10, 2.06 if k == 0 else 0.86)) @ R(tilt, 4, "X") @ R(turn, 4, "Z") @ cena.Matrix.Scale(0.92 * (pop(a, 0.0, 0.3) if k == 0 else pop(b, 0.0, 0.3)), 4)
            for wh_, br, x, y in L:
                h = heat(x, y) if k == 0 else 0.45 + 0.25 * heat(y, x) * 0.5
                q = min(1.0, 1.7 * h) * cook
                put(br, None, None, 0.88 + 0.14 * q if q > 0.42 else 0.0)
                put(wh_, None, None, 1.0 if q <= 0.42 else 0.0)
        return {"pts": {"p": (0.92, -0.8, 2.76), "g": (0.92, -0.9, 1.50)}, "a": a, "b": b}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "cozinha":
        if row["y"] > 0:
            return ("00:01…", None, GOLD, INK)
        return ("HMMMMM…", None, CREAM, INK) if row["g"] < 0 else (["PRA SE EXIBIR?", "PRA VOCÊ OLHAR?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 60)
    if w == "ondas":
        if row["m"] > 0:
            return ("ANDANDO: QUENTE", None, RED, CREAM, 60) if row["m"] < 2.0 else ("PARADA: SORTE OU AZAR", None, CREAM, INK, 52)
        return ("AS ONDAS QUICAM", None, GOLD, INK, 60) if row["s"] < 0.5 else ("QUENTE × FRIO", None, RED, CREAM, 62) if row["s"] < 2.6 else ("CERCA DE 6 CM", "DE UM PONTO QUENTE AO OUTRO", GOLD, INK, 62)
    return ("PRATO PARADO", None, RED, CREAM, 62) if row["b"] < 0 else ("PRATO GIRANDO", None, TEAL, CREAM, 62)


EP = dict(
    end=END, title=("POR QUE O PRATO DO", "MICRO-ONDAS GIRA?"), counter=counter, fstop=3.6,
    shots=[(0, "cozinha", (0.0, 0, 1.25), 4.4, -5, 8), (T_GUESS, "cozinha", (0.02, 0, 1.25), 4.3, 4, 9), (T_WAVE, "cozinha", (-0.25, 0, 1.22), 3.6, -3, 9), (T_WAVE, "ondas", (0, 0, 0.62), 4.1, -6, 34, "cut"), (T_SPOT, "ondas", (0, 0, 0.55), 3.9, 4, 40), (T_TEST, "ondas", (0, -0.05, 0.42), 3.6, -4, 50), (T_TEST, "teste", (0.02, 0, 1.55), 4.5, -3, 6, "cut"), (T_MID, "teste", (0.02, 0, 1.55), 4.3, 3, 6), (T_MID, "ondas", (0, 0, 0.50), 3.8, 5, 44, "cut"), (T_ASK, "ondas", (0, 0, 0.45), 3.6, -4, 48),
           (T_ASK, "cozinha", (0.0, 0, 1.25), 4.3, 5, 8, "cut"), (T_CARD - 0.1, "cozinha", (0.0, 0, 1.25), 4.2, -3, 8), (T_CARD + 1.2, "cozinha", (0, 0, 0.8), 7.2, -3, 8)],
    caps=[(0.0, "VOCÊ JÁ FICOU HIPNOTIZADO AQUI"), (2.2, "MAS PRA QUE ELE GIRA?", GOLD, INK), (T_GUESS, "NÃO É PRA FICAR BONITO"), (T_WAVE, "AS ONDAS SAEM DO LADO"), (T_WAVE + 1.7, "E BATEM NAS PAREDES DE METAL", GOLD, INK), (T_SPOT, "ELAS SE ENCONTRAM NO CAMINHO"), (T_SPOT + 1.6, "UNS PONTOS FERVEM, OUTROS NADA", RED, CREAM), (T_TEST, "TESTE: MARSHMALLOW, SEM GIRAR"), (T_TEST + 2.2, "UNS TOSTAM, OUTROS NEM AÍ", RED, CREAM), (T_TURN, "AGORA GIRANDO"), (T_TURN + 1.8, "CADA UM PASSA NOS DOIS", GOLD, INK), (T_MID, "NA BEIRADA, A COMIDA PASSEIA"), (T_MID + 2.0, "BEM NO MEIO, ELA QUASE NÃO ANDA", GOLD, INK), (T_MID + 3.6, "PONHA NA BEIRADA!", TEAL, CREAM), (T_ASK, "FALTA UM SEGUNDO…"), (T_ASK + 1.7, "VOCÊ ESPERA O BIP OU ABRE?", GOLD, INK)],
    tags=[(T_WAVE + 0.6, T_SPOT + 0.4, "s", "ONDAS", GOLD, INK, 0, 34), (T_SPOT + 1.4, T_TEST, "h", "QUENTE", RED, CREAM, 0, 32), (T_SPOT + 1.7, T_TEST, "c", "FRIO", CREAM, INK, 0, 32), (T_TEST + 0.4, T_MID, "p", "PARADO", RED, CREAM, 0, 32), (T_TURN + 0.4, T_MID, "g", "GIRANDO", TEAL, CREAM, 0, 32)],
    card=(T_CARD, [(RED, "PONTOS QUENTES FIXOS", "a cerca de 6 cm um do outro"), (GOLD, "GIRAR MISTURA", "a comida passa por todos"), (TEAL, "USE A BEIRADA", "no meio ela quase não anda")], "PRÓXIMO: PRA QUE SERVE ESSA SETINHA NO PAINEL?"),
    cues=[(0.1, "squeak.wav", 0.2), (2.2, "ding.wav", 0.35), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_WAVE + 0.5, "power-up.wav", 0.35), (T_WAVE + 1.4, "clink.wav", 0.3), (T_WAVE + 2.0, "clink.wav", 0.3), (T_WAVE + 2.6, "clink.wav", 0.3), (T_SPOT + 0.6, "sparkle.wav", 0.35), (T_SPOT + 1.6, "drip.wav", 0.35), (T_SPOT + 2.6, "ding.wav", 0.35), (T_TEST, "puff.wav", 0.3), (T_TEST + 2.2, "fire_roar.wav", 0.2), (T_TURN, "puff.wav", 0.3), (T_TURN + 1.8, "ding.wav", 0.4), (T_MID, "squeak.wav", 0.25), (T_MID + 2.0, "clonk.wav", 0.3), (T_MID + 3.6, "ding.wav", 0.4), (T_ASK, "clink.wav", 0.3), (T_ASK + 1.7, "ding.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

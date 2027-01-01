"""CuboLab EP150: "Por que o sorvete dói na testa?" (one nerve, two addresses). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import cross  # noqa: E402

END = 42.0
T_GUESS, T_IN, T_WIRE, T_WRONG, T_FIX, T_ASK, T_CARD = 4.2, 7.8, 13.0, 19.2, 25.8, 32.4, 36.8


def cone(M, s=1.0, bites=0):
    w = mat("wafer", (0.88, 0.62, 0.32), 0.7)
    q = [lathe("w0", [(0.0, -0.42), (0.03, -0.42), (0.19, 0.02), (0.20, 0.05), (0.0, 0.05)], w, seg=32)]
    q += [ball("i0", (0, 0, 0.14), 0.205, mat("pink", (0.96, 0.52, 0.60), 0.6), 30), ball("i1", (0, 0, 0.38), 0.175, mat("mintc", (0.50, 0.86, 0.72), 0.6), 28)]
    q += [torus_drip(0.195, 0.06, mat("pink", (0.96, 0.52, 0.60), 0.6))]
    q.append(ball("i2", (0.02, 0, 0.57), 0.055, mat("cher", (0.86, 0.12, 0.16), 0.35), 18))
    return join("cone", q)


def torus_drip(r, w, m):
    return tube("drip", [(r * math.cos(2 * PI * k / 40), r * math.sin(2 * PI * k / 40), 0.03 + 0.022 * math.sin(5 * 2 * PI * k / 40)) for k in range(40)], w * 0.7, m, True)


def bolt(name, m, s=1.0):
    return prism(name, [(-0.05 * s, 0.26 * s), (0.10 * s, 0.26 * s), (0.03 * s, 0.05 * s), (0.13 * s, 0.05 * s), (-0.07 * s, -0.28 * s), (-0.01 * s, -0.04 * s), (-0.11 * s, -0.04 * s)], 0.05, m, (0, 0, 0), 0.008)


def build(st):
    M = st.M
    O = {}
    yel = mat("bolt", (1.0, 0.74, 0.10), 0.4, emit=(1, 0.6, 0.05), strength=0.35)
    ice = mat("ice", (0.58, 0.84, 0.98), 0.25)
    # ---- a hot day
    st.set("praca", 5.8, 4.6, (0.60, 0.74, 0.46), (0.56, 0.80, 0.92))
    cyl("sun", (0.98, 1.9, 2.95), 0.30, 0.06, mat("sunm", (1.0, 0.80, 0.24), 0.4, emit=(1, 0.7, 0.1), strength=0.5), 40, (PI / 2, 0, 0))
    O["you"] = Boneco(M, you=True, s=2.05)
    O["cone"] = cone(M)
    O["bolts"] = [bolt("bl", yel, 1.05) for _ in range(4)]
    O["frost"] = join("frost", [prism("ic", [(-0.045, 0), (0.045, 0), (0, -0.075 - 0.035 * (k % 2))], 0.05, ice, (-0.18 + 0.09 * k, 0, 0), 0.01) for k in range(5)] + [box("ib", (0, 0, 0.02), (0.46, 0.05, 0.06), ice, 0.02)])
    O["frost"].parent = O["you"].head
    O["frost"].location = (0, -0.225, 0.355)
    # ---- the head from the side, cut open
    st.set("cabeca", 5.8, 4.6, (0.80, 0.70, 0.56), (0.24, 0.34, 0.48))
    skin = M["skin"][1]
    # profile that looks to the left: skull, brow, nose, mouth, chin
    P = [(0.95, 0.30), (0.95, 2.35), (0.70, 2.62), (-0.55, 2.62), (-0.84, 2.36), (-0.88, 1.66), (-1.12, 1.42), (-0.90, 1.28), (-0.90, 1.14), (-0.30, 1.14), (0.10, 1.10), (0.10, 0.96), (-0.30, 0.90), (-0.88, 0.90), (-0.88, 0.48), (-0.62, 0.30)]
    prism("hd", P, 0.34, skin, (0, 0.30, 0), 0.05)
    prism("hair", [(1.02, 1.60), (1.02, 2.44), (0.74, 2.74), (-0.60, 2.74), (-0.90, 2.44), (-0.80, 2.36), (-0.55, 2.52), (0.62, 2.52), (0.80, 2.34), (0.80, 1.60)], 0.40, M["hair"][0], (0, 0.30, 0), 0.05)
    blob("brain", (0.10, 0.10, 2.02), (0.60, 0.10, 0.40), mat("brainm", (0.92, 0.56, 0.60), 0.6), 36)
    for k in range(6):
        tube("fold", [(-0.32 + 0.16 * k + 0.05 * math.sin(j * 1.6), 0.0 - 0.012 * math.cos(j - 3), 2.30 - 0.095 * j * (1 - 0.06 * abs(k - 2.5))) for j in range(7)], 0.022, mat("brainf", (0.80, 0.40, 0.46), 0.6))
    box("eye", (-0.72, 0.115, 1.78), (0.07, 0.03, 0.17), M["eye"], 0.02)
    box("mouthin", (-0.40, 0.125, 1.02), (0.96, 0.02, 0.17), mat("mth", (0.46, 0.12, 0.14), 0.7), 0.02)
    O["tong"] = tube("tong", [(0, 0, 0)] * 9, 0.075, mat("tongm", (0.92, 0.42, 0.46), 0.6), taper=[0.75, 1, 1.1, 1.1, 1.1, 1.1, 1.05, 1.0, 0.9])
    O["pal"] = tube("pal", [(-0.84, 0.08, 1.155), (-0.55, 0.08, 1.175), (-0.25, 0.08, 1.170), (0.05, 0.08, 1.14)], 0.042, mat("palm", (0.96, 0.40, 0.44), 0.5))
    O["palb"] = tube("palb", [(-0.84, 0.075, 1.155), (-0.55, 0.075, 1.175), (-0.25, 0.075, 1.170), (0.05, 0.075, 1.14)], 0.050, ice)
    O["scoop"] = ball("scoop", (0, 0, 0), 0.115, mat("mintc", (0.50, 0.86, 0.72), 0.6), 26)
    NA, NB_, NC = (-0.20, 0.02, 1.20), (0.58, 0.0, 1.42), (0.42, 0.0, 1.80)
    FH = (-0.70, 0.02, 2.24)
    nm = mat("nerve", (0.98, 0.90, 0.62), 0.5)
    O["n1"] = [V(p) for p in bez([NA, (0.10, 0.02, 1.32), NB_], 30)]
    O["n2"] = [V(p) for p in bez([FH, (-0.40, 0.0, 1.62), (0.05, 0.0, 1.46), NB_], 30)]
    O["n3"] = [V(p) for p in bez([NB_, (0.60, 0.0, 1.62), NC], 20)]
    for q, r in ((O["n1"], 0.026), (O["n2"], 0.026), (O["n3"], 0.036)):
        tube("nv", [tuple(p) for p in q], r, nm)
    ball("nk", NB_, 0.075, nm, 20)
    O["msg"] = [ball("ms", (0, 0, 0), 0.060, yel, 16) for _ in range(4)]
    O["q"] = join("q", [ring("q0", (0, 0, 0), 0.20, 0.028, mat("redr", (0.92, 0.14, 0.10), 0.4, emit=(1, 0.05, 0.02), strength=0.35), (PI / 2, 0, 0), 40), ring("q1", (0, 0, 0), 0.11, 0.028, mat("redr", (0.92, 0.14, 0.10), 0.4, emit=(1, 0.05, 0.02), strength=0.35), (PI / 2, 0, 0), 32)])
    # ---- the brain as a post office with one letter box for two houses
    st.set("correio", 5.8, 4.6, (0.80, 0.70, 0.56), (0.94, 0.74, 0.50))
    for x, c, n in ((-0.78, (0.92, 0.42, 0.46), "BOCA"), (0.78, (0.30, 0.56, 0.80), "TESTA")):
        q = [box("h0", (0, 0, 0.36), (0.72, 0.60, 0.66), mat("hw" + n, c, 0.7), 0.04), prism("h1", [(-0.46, 0.66), (0.46, 0.66), (0, 1.02)], 0.70, mat("roofc", (0.52, 0.30, 0.22), 0.7), (0, 0, 0), 0.02), box("h2", (0, -0.31, 0.24), (0.20, 0.03, 0.40), M["dark"], 0.02)]
        q.append(text(n, (0, -0.42, 1.16), 0.20, M["dark"]))
        join("hs", q, (x, 0.75, 0.001))
    O["post"] = Boneco(M, shirt=1, skin=2, hair=1, s=1.05, cap=mat("capb", (0.96, 0.76, 0.20), 0.5))
    O["let"] = join("let", [box("l0", (0, 0, 0), (0.46, 0.03, 0.30), M["white"], 0.01), tube("l1", [(-0.21, -0.02, 0.13), (0, -0.02, -0.02), (0.21, -0.02, 0.13)], 0.008, M["dark"]), bolt("l2", yel, 0.32)])
    O["let"].children[2].location = (0, -0.035, -0.06)
    O["x"] = cross("x", mat("redr", (0.92, 0.14, 0.10), 0.4, emit=(1, 0.05, 0.02), strength=0.35), 0.24, 0.07)
    return O


def along(P, u):
    j = max(0.0, min(0.9999, u)) * (len(P) - 1)
    return P[int(j)].lerp(P[int(j) + 1], j - int(j))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "praca":
        y = t - T_ASK
        c = t if y < 0 else 99
        bite = smooth((c - 0.5) / 0.4) * (1 - smooth((c - 1.3) / 0.3)) if y < 0 else 0.0
        hurt = 1.0 if (1.8 < t and y < 0) else 0.0
        me = O["you"].set((0.0, 0.0, 0.03), 0.0, armR=(1.20 + 0.70 * bite + (0.45 * max(0.0, S(y * 3)) if y > 0 else 0), 0.22 - 0.50 * bite), armL=(2.75, -0.25) if hurt else (0.2, 0.1), eyes=0.10 if hurt and t < T_GUESS else 1.0, mouth="o" if hurt or bite > 0.3 else "smile" if y < 0 or S(y * 3) < 0 else "laugh", brow=-0.9 if hurt else 0.2, look=(0.0, -0.10 * bite), tilt=0.05 * S(t * 20) if 1.8 < t < 3.2 else 0.0, t=t, arrow=False)
        h = me.hand(1)
        O["cone"].matrix_basis = T(h.translation + V((0.0, -0.10, 0.30))) @ R(0.10, 4, "Y") @ cena.Matrix.Scale(0.98, 4)
        show(O["frost"], bool(hurt))
        for i, o in enumerate(O["bolts"]):
            a = (-1, 1)[i % 2]
            put(o, (a * (0.62 + 0.09 * (i // 2)), -0.35, 2.20 + 0.36 * (i // 2) + 0.03 * S(t * 12 + i)), (0, a * 0.5, 0), hurt * (0.8 + 0.2 * S(t * 14 + i * 2)))
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "cabeca":
        a, b, f = t - T_IN, t - T_WIRE, t - T_FIX
        fix = f > 0
        cold = smooth((a - 1.3) / 0.5) if not fix else 1 - smooth((f - 1.6) / 1.6)
        u = smooth(a / 1.2)
        put(O["scoop"], (lerp(-1.6, -0.45, u), -0.02, lerp(1.06, 1.045, u)), None, 0.0 if fix else 1 - 0.6 * smooth((a - 2.0) / 3.0))
        lift = smooth((f - 0.7) / 0.5) if fix else 0.0
        retube(O["tong"], [(-0.78 + 0.115 * k, 0.04, 0.935 + lift * 0.135 * S(PI * min(1.0, (8 - k) / 6.0) * 0.5)) for k in range(9)])
        show(O["palb"], cold > 0.05)
        O["palb"].scale = (1, 1, 1)
        O["palb"].data.bevel_depth = 0.002 + 0.048 * cold
        for i, o in enumerate(O["msg"]):
            k = ((b * 0.55 + i * 0.25) % 1) if b > 0 else 0
            p = along(O["n1"], k / 0.62) if k < 0.62 else along(O["n3"], (k - 0.62) / 0.38)
            put(o, tuple(p + V((0, -0.05, 0))), None, (1.0 if b > 0.2 else 0.0) * (cold if fix else 1.0) * (0.8 + 0.2 * S(t * 16)))
        put(O["q"], (-0.76, -0.05, 2.20), None, (pop(b, 3.4, 0.3) * (1 if not fix else cold)) * (1 + 0.10 * S(t * 9)) if b > 0 else 0.0)
        return {"pts": {"p": (-0.30, -0.4, 0.70), "n": (0.34, -0.4, 1.24), "f": (-0.56, -0.4, 2.50), "c": (0.24, -0.4, 2.10)}, "a": a, "b": b, "f": f, "fix": fix}
    if w == "correio":
        a = t - T_WRONG
        # the letter comes from BOCA, the postman reads it and brings the answer to TESTA
        x = lerp(-0.78, 0.0, smooth((a - 0.2) / 1.0)) if a < 2.6 else lerp(0.0, 0.20, smooth((a - 2.8) / 0.8))
        go = 0.2 < a < 1.2 or 2.8 < a < 3.6
        p = O["post"].set((x, -0.70, 0.03), (PI / 2 if go else 0.0) * 0.8, walk=(0.93 * smooth((a - 0.2) / 1.0) if a < 2 else 0.31 * smooth((a - 2.8) / 0.8)) if go else None, armR=(1.3, 0.1), armL=(0.2, 0.1) if not 1.3 < a < 2.7 else (2.4, 0.4), look=(0, -0.1), mouth="flat" if a < 2.7 else "smile", brow=0.8 if 1.3 < a < 2.7 else 0.0, tilt=0.18 * S(a * 4) if 1.3 < a < 2.7 else 0.0, t=t, arrow=False)
        h = p.hand(1).translation
        O["let"].matrix_basis = T(h + V((0.0, -0.10, 0.12))) @ R(0.08 * S(t * 3), 4, "Y") @ cena.Matrix.Scale(1.05, 4)
        put(O["x"], (0.80, 0.15, 0.62), None, max(1e-4, pop(a, 4.0, 0.3)) * (1 + 0.06 * S(t * 8)))
        return {"pts": {"a": (-0.78, -0.2, 0.20)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "praca":
        if row["y"] > 0:
            return ("LAMBE OU MORDE?", None, GOLD, INK, 60)
        return ("HUMMM…", None, CREAM, INK) if t < 1.8 else ("AAAI, MINHA TESTA!", None, RED, CREAM, 56) if row["g"] < 0 else (["CONGELOU O CÉREBRO?", "SORVETE ESTRAGADO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 54)
    if w == "cabeca":
        if row["fix"]:
            return ("LÍNGUA NO CÉU DA BOCA", None, TEAL, CREAM, 52) if row["f"] < 3.4 else ("30 A 60 SEGUNDOS", "E PASSA SOZINHO", GOLD, INK, 60)
        return ("CÉU DA BOCA GELADO", None, CREAM, INK, 56) if row["b"] < 0 else ("O MESMO NERVO", "SERVE A BOCA E A TESTA", GOLD, INK, 62)
    return ("CARTA DE: BOCA", None, CREAM, INK, 60) if row["a"] < 2.8 else ("ENTREGOU NA TESTA!", None, RED, CREAM, 56)


EP = dict(
    end=END, title=("POR QUE O SORVETE", "DÓI NA TESTA?"), counter=counter, fstop=3.5,
    shots=[(0, "praca", (0.05, 0, 1.38), 4.4, -4, 5), (T_GUESS, "praca", (0.0, 0, 1.50), 4.0, 3, 5), (T_IN, "praca", (0.0, 0, 1.52), 3.8, -3, 5), (T_IN, "cabeca", (-0.08, 0, 1.52), 4.8, -4, 4, "cut"), (T_WIRE, "cabeca", (-0.10, 0, 1.40), 4.1, 0, 4), (T_WIRE + 3.2, "cabeca", (-0.05, 0, 1.50), 4.3, 3, 4), (T_WRONG, "cabeca", (-0.10, 0, 1.55), 4.5, 3, 4), (T_WRONG, "correio", (0, 0, 0.98), 4.4, -4, 8, "cut"), (T_FIX, "correio", (0, 0, 0.98), 4.2, 3, 8),
           (T_FIX, "cabeca", (-0.12, 0, 1.42), 4.2, 3, 4, "cut"), (T_ASK, "cabeca", (-0.08, 0, 1.52), 4.6, -3, 4), (T_ASK, "praca", (0.05, 0, 1.42), 4.2, 4, 5, "cut"), (T_CARD - 0.1, "praca", (0.05, 0, 1.42), 4.2, -3, 5), (T_CARD + 1.2, "praca", (0, 0, 0.95), 7.2, -3, 6)],
    caps=[(0.0, "PRIMEIRA MORDIDA…"), (1.8, "AAAI!", RED, CREAM), (T_GUESS, "MAS O SORVETE TÁ NA BOCA…"), (T_GUESS + 1.8, "POR QUE DÓI NA TESTA?", GOLD, INK), (T_IN, "O GELADO ENCOSTA NO CÉU DA BOCA"), (T_IN + 2.4, "ALI PASSA UM NERVO BEM GRANDE", GOLD, INK), (T_WIRE, "ELE AVISA O CÉREBRO: FRIO!"), (T_WIRE + 1.9, "SÓ QUE O NERVO DA TESTA…"), (T_WIRE + 3.4, "É O MESMO!", RED, CREAM), (T_WRONG, "O CÉREBRO É O CARTEIRO"), (T_WRONG + 1.5, "ELE NÃO SABE DE ONDE VEIO"), (T_WRONG + 2.9, "E ENTREGA NO ENDEREÇO ERRADO", RED, CREAM), (T_FIX, "TRUQUE: ESQUENTE O LUGAR CERTO"), (T_FIX + 1.6, "ENCOSTE A LÍNGUA LÁ EM CIMA", TEAL, CREAM), (T_FIX + 3.6, "NÃO FAZ MAL, E PASSA RAPIDINHO", GOLD, INK), (T_ASK, "PRA NÃO DOER: DEVAGAR!"), (T_ASK + 1.7, "VOCÊ LAMBE OU MORDE?", GOLD, INK)],
    tags=[(T_IN + 1.6, T_WIRE + 1.4, "p", "CÉU DA BOCA", CREAM, INK, 0, 30), (T_WIRE + 1.6, T_WRONG, "n", "NERVO", GOLD, INK, 0, 30), (T_WIRE + 3.4, T_WRONG, "f", "DÓI AQUI", RED, CREAM, 0, 30)],
    card=(T_CARD, [(TEAL, "O FRIO É NA BOCA", "lá em cima, no céu da boca"), (RED, "A DOR É NA TESTA", "um nervo só pros dois lugares"), (GOLD, "LÍNGUA PRA CIMA", "esquenta e passa em até 1 minuto")], "PRÓXIMO: POR QUE A BICICLETA NÃO CAI ANDANDO?"),
    cues=[(0.7, "squeak.wav", 0.3), (1.8, "ding.wav", 0.4), (1.9, "crowd_shout.wav", 0.12), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_IN + 1.0, "splash.wav", 0.2), (T_IN + 1.4, "sparkle.wav", 0.3), (T_WIRE + 0.2, "power-up.wav", 0.35), (T_WIRE + 3.4, "clonk.wav", 0.5), (T_WRONG + 0.3, "crowd_walk.wav", 0.15), (T_WRONG + 1.5, "squeak.wav", 0.3), (T_WRONG + 2.9, "crowd_walk.wav", 0.15), (T_WRONG + 4.0, "knock.wav", 0.45), (T_FIX + 0.8, "boing.wav", 0.35), (T_FIX + 1.7, "puff.wav", 0.35), (T_FIX + 3.6, "ding.wav", 0.4), (T_ASK, "ding.wav", 0.3), (T_ASK + 1.7, "squeak.wav", 0.3), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

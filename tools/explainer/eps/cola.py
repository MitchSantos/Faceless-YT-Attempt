"""CuboLab EP168: "Por que a cola não gruda no tubo?" (the water has no way out). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import arrow, cross  # noqa: E402

END = 42.0
T_GUESS, T_DENTRO, T_PAPEL, T_SECA, T_SUPER, T_ASK, T_CARD = 4.2, 7.8, 13.6, 19.0, 25.4, 32.4, 36.8


def bottle(M, name, k=1.0, front=False):
    """A squeeze bottle for white glue with an orange cap; origin at the foot."""
    w = mat("botw", (0.86, 0.88, 0.90), 0.5)
    a = lathe(name, [(0.0, 0.0), (0.27, 0.0), (0.29, 0.03), (0.29, 0.62), (0.26, 0.74), (0.12, 0.82), (0.12, 0.88), (0.0, 0.88)], w, (0, 0, 0), 40)
    l_ = lathe(name + "l", [(0.294, 0.14), (0.297, 0.15), (0.297, 0.56), (0.294, 0.57)], mat("botl", (0.16, 0.42, 0.72), 0.6), (0, 0, 0), 40)
    c = lathe(name + "c", [(0.0, 0.88), (0.13, 0.88), (0.135, 0.93), (0.07, 1.02), (0.035, 1.16), (0.0, 1.17)], mat("capo", (0.96, 0.46, 0.12), 0.5), (0, 0, 0), 32)
    t_ = text("COLA", (0, -0.300, 0.35), 0.17, M["white"])
    return [a, l_, c, t_]


def build(st):
    M = st.M
    O = {}
    wg = mat("glue", (0.90, 0.90, 0.88), 0.35)
    gl, wb = mat("glb", (0.98, 0.72, 0.24), 0.5), mat("watb", (0.28, 0.62, 0.94), 0.25)
    # ---- the bottle and the paper
    st.set("mesa", 6.0, 4.8, (0.80, 0.68, 0.52), (0.40, 0.66, 0.68))
    O["b1"] = empty("b1")
    for o in bottle(M, "ba"):
        o.parent = O["b1"]
    O["drop"] = [ball("dg", (0, 0, 0), 0.05, wg, 16) for _ in range(6)]
    O["pap"] = box("pap", (0, 0, 0), (0.62, 0.02, 0.62), mat("papr", (0.96, 0.42, 0.36), 0.8), 0.0)
    O["you"] = Boneco(M, you=True, s=1.06)
    # ---- inside the closed bottle
    st.set("dentro", 6.0, 4.8, (0.80, 0.68, 0.52), (0.26, 0.34, 0.50))
    sh = mat("botw", (0.86, 0.88, 0.90), 0.5)
    O["wall"] = [box("w0", (-0.92, 0.1, 0.92), (0.10, 0.6, 1.62), sh, 0.03), box("w1", (0.92, 0.1, 0.92), (0.10, 0.6, 1.62), sh, 0.03), box("w2", (0, 0.1, 0.10), (1.94, 0.6, 0.12), sh, 0.03)]
    for s in (-1, 1):
        o = box("w3", (s * 0.62, 0.1, 1.84), (0.72, 0.6, 0.10), sh, 0.03)
        o.rotation_euler = (0, s * 0.42, 0)
    box("bk", (0, 0.42, 0.90), (1.80, 0.03, 1.60), mat("bkm", (0.40, 0.50, 0.64), 0.8), 0.0)
    O["cap"] = join("cap", [box("c0", (0, 0.1, 0.0), (0.70, 0.62, 0.16), mat("capo", (0.96, 0.46, 0.12), 0.5), 0.05), box("c1", (0, 0.1, 0.17), (0.34, 0.40, 0.22), mat("capo", (0.96, 0.46, 0.12), 0.5), 0.06)])
    O["gg"] = [ball("gg", (0, 0, 0), 0.105, gl, 22) for _ in range(15)]
    O["ge"] = [join("ge", [ball("e0", (-0.035, -0.095, 0.02), 0.018, M["eye"], 10), ball("e1", (0.035, -0.095, 0.02), 0.018, M["eye"], 10)]) for _ in range(15)]
    O["ww"] = [ball("ww", (0, 0, 0), 0.062, wb, 16) for _ in range(34)]
    O["no"] = cross("no", mat("redg", (0.94, 0.30, 0.24), 0.4, emit=(1, 0.15, 0.08), strength=0.15), 0.17, 0.07)
    # ---- on the paper the water leaves
    st.set("papel", 6.0, 4.8, (0.80, 0.68, 0.52), (0.62, 0.78, 0.60))
    box("p0", (0, 0.1, 0.52), (2.5, 0.9, 0.10), mat("papr", (0.96, 0.42, 0.36), 0.8), 0.01)
    box("p0b", (0, 0.1, 0.25), (2.7, 1.0, 0.44), mat("wood", (0.60, 0.42, 0.27), 0.8), 0.02)
    O["pt"] = box("pt", (0, 0, 0), (1.9, 0.62, 0.10), mat("papy", (0.98, 0.80, 0.30), 0.8), 0.01)
    O["g2"] = [ball("gg", (0, 0, 0), 0.105, gl, 22) for _ in range(12)]
    O["e2"] = [join("ge", [ball("e0", (-0.035, -0.095, 0.02), 0.018, M["eye"], 10), ball("e1", (0.035, -0.095, 0.02), 0.018, M["eye"], 10)]) for _ in range(12)]
    O["w2"] = [ball("ww", (0, 0, 0), 0.062, wb, 16) for _ in range(26)]
    O["hold"] = [tube("hd", [(0, 0, 0)] * 5, 0.030, gl) for _ in range(11)]
    # ---- super glue: the other way round
    st.set("super", 6.0, 4.8, (0.80, 0.68, 0.52), (0.52, 0.34, 0.48))
    O["tb"] = join("tb", [lathe("t0", [(0.0, 0.0), (0.15, 0.0), (0.16, 0.05), (0.16, 0.44), (0.06, 0.56), (0.035, 0.74), (0.0, 0.75)], mat("supm", (0.92, 0.82, 0.20), 0.45), (0, 0, 0), 32), lathe("t1", [(0.163, 0.12), (0.166, 0.13), (0.166, 0.34), (0.163, 0.35)], mat("supl", (0.86, 0.18, 0.18), 0.5), (0, 0, 0), 32)])
    O["cup"] = [join("mug", [lathe("m0", [(0.0, 0.0), (0.25, 0.0), (0.27, 0.03), (0.27, 0.52), (0.235, 0.52), (0.235, 0.05), (0.0, 0.05)], mat("mugm", (0.94, 0.94, 0.92), 0.4), (0, 0, 0), 40)]),
                tube("hn", [(0, 0, 0.40), (0.13, 0, 0.42), (0.21, 0, 0.28), (0.13, 0, 0.12), (0, 0, 0.13)], 0.036, mat("mugm", (0.94, 0.94, 0.92), 0.4))]
    O["sd"] = [ball("sd", (0, 0, 0), 0.045, mat("sdm", (0.80, 0.94, 0.98), 0.1), 16) for _ in range(2)]
    O["air"] = [ball("ww", (0, 0, 0), 0.050, wb, 14) for _ in range(22)]
    O["y2"] = Boneco(M, you=True, s=1.02)
    return O


def eyes(o, p, s):
    put(o, p, None, s)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "mesa":
        y = t - T_ASK
        q = t if y < 0 else 9.0
        k = smooth((q - 0.4) / 0.6)
        sq = 0.05 * max(0, S(t * 4)) * (0.8 < q < 2.6)
        O["b1"].matrix_basis = T((-0.62, 0.05, lerp(0.03, 1.62, k) if y < 0 else 0.03)) @ R(PI * 0.80 * k if y < 0 else 0.0, 4, "Y") @ cena.Matrix.Diagonal((1.12 - sq, 1.12 + sq, 1.12, 1))
        for i, o in enumerate(O["drop"]):
            u = (q - 1.1 - 0.30 * i) / 0.45
            p0 = V((-0.62 + 1.31 * S(PI * 0.80), -0.02, 1.62 + 1.31 * C(PI * 0.80)))
            put(o, (p0.x, p0.y, lerp(p0.z, 0.07, max(0, min(1, u)) ** 2)), None, 0.0 if u < 0 or y > 0 else (1.0 if u < 1 else 1.0 + 0.25 * i) if u < 1.0 or i == 5 else 0.0)
        put(O["pap"], (0.28, 0.0, 0.045), (PI / 2, 0, 0.1), 1.0 if y < 0 else 0.0)
        a = smooth((y - 0.2) / 0.5) if y > 0 else 0.0
        O["you"].set((0.86 if y < 0 else 0.42, 0.25, 0.03), -0.45 if y < 0 else 0.0, armL=(0.3, 0.2) if y < 0 else (1.9, -0.20), armR=(0.3, 0.2 + 1.5 * (t > 2.6)) if y < 0 else (1.9, -0.20 + 0.10 * S(t * 9) * (S(t * 1.6) > 0)), look=(0.35, -0.2) if y < 0 else (0.1 * S(t), -0.2), mouth="smile" if y < 0 else "o", brow=0.7, t=t, arrow=True)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "dentro":
        a = t - T_DENTRO
        lid = smooth((a - 0.7) / 0.5)
        put(O["cap"], (0, 0, 2.02 + 0.7 * (1 - lid)), None, 1.0)
        for i, o in enumerate(O["gg"]):
            r = random.Random(i)
            c, l_ = i % 5, i // 5
            p = (-0.68 + 0.34 * c + 0.05 * S(t * 1.1 + i * 2), 0.02 + 0.04 * C(i), 0.36 + 0.40 * l_ + 0.05 * S(t * 1.4 + i * 1.7))
            put(o, p, None, 1.0)
            eyes(O["ge"][i], p, 1.0)
        for i, o in enumerate(O["ww"]):
            r = random.Random(i + 40)
            up = i < 6
            x, z = r.uniform(-0.78, 0.78), 0.24 + 1.22 * ((i * 0.618) % 1)
            p = V((x + 0.09 * S(t * 1.7 + i), -0.04 + 0.05 * S(i), z + 0.07 * S(t * 1.9 + i * 2.1)))
            if up:                                              # these want to get out and bump into the lid
                v = (t * 0.62 + i / 6) % 1
                p = V((-0.14 + 0.056 * i + 0.02 * S(t * 3 + i), -0.10, 1.42 + 0.40 * S(PI * v)))
            put(o, tuple(p), None, 1.0)
        put(O["no"], (0.52, -0.35, 2.20), None, pop(a, 2.6, 0.3))
        return {"pts": {"g": (-0.68, -0.4, 0.24), "w": (0.30, -0.4, 1.70)}, "a": a}
    if w == "papel":
        a, b = t - T_PAPEL, t - T_SECA
        k = smooth((b - 0.2) / 3.2)                              # how much of the water has gone
        dn = smooth((a - 0.5) / 0.7)
        h = lerp(0.62, 0.30, k)
        top = 0.57 + h
        put(O["pt"], (0, 0.1, top + 0.05 + 0.9 * (1 - dn)), (0, 0.05 * S(a * 3) * (1 - dn), 0), 1.0)
        G = []
        for i, o in enumerate(O["g2"]):
            c, l_ = i % 6, i // 6
            p = V((-0.80 + 0.32 * c + 0.05 * S(t * 1.2 + i * 2) * (1 - k), 0.0, lerp(0.70 + 0.27 * l_ + 0.03 * S(t * 1.5 + i), 0.665 + 0.150 * l_, k)))
            if l_:
                p.x += 0.10 * k
            G.append(p)
            put(o, tuple(p), None, 1.0)
            eyes(O["e2"][i], tuple(p), 1.0)
        for i, o in enumerate(O["w2"]):
            r = random.Random(i + 9)
            v = (b - 0.2 - 2.6 * i / 26) / 1.4
            x0 = -0.92 + 1.84 * ((i * 0.618) % 1)
            p = V((x0 + 0.05 * S(t * 2 + i), -0.12, 0.66 + (h - 0.14) * r.random()))
            if v > 0:                                           # it leaves at the sides and floats up as vapour
                sg = 1 if x0 > 0 else -1
                e = V((sg * (1.02 + 0.12 * r.random()), -0.16, top + 0.05))
                p = p.lerp(e, smooth(v / 0.45)) if v < 0.45 else e + V((0.06 * S(t * 3 + i), 0, 1.3 * (v - 0.45)))
            put(o, tuple(p), None, max(0.0, 1 - max(0, v - 0.45) / 0.55) * dn)
        for i, o in enumerate(O["hold"]):
            q = G[i], G[i + 1] if i % 6 != 5 else G[(i + 6) % 12]
            s = smooth((b - 2.4 - 0.05 * i) / 0.4) if i != 11 else 0
            retube(o, [tuple(q[0].lerp(q[1], j / 4) + V((0, -0.03, 0.03 * S(PI * j / 4)))) for j in range(5)], [max(1e-3, s)] * 5)
        return {"pts": {"w": (-0.98, -0.4, 1.50)}, "a": a, "b": b}
    if w == "super":
        a = t - T_SUPER
        for i, o in enumerate(O["cup"]):
            c = smooth((a - 2.8) / 0.4)
            put(o, (-0.42 if i == 0 else -0.42 + 0.265 + 0.30 * (1 - c), 0.1, 0.30 + 0.0), None, 1.25)
        tl = smooth((a - 0.4) / 0.5) * (1 - smooth((a - 2.2) / 0.5))
        O["tb"].matrix_basis = T((0.36, 0.0, lerp(0.03, 1.22, tl))) @ R(-2.0 * tl, 4, "Y") @ cena.Matrix.Scale(0.95, 4)
        for i, o in enumerate(O["sd"]):
            put(o, (-0.09, 0.06, 0.48 + 0.33 * i), None, smooth((a - 1.3 - 0.2 * i) / 0.3) * (1 - 0.5 * smooth((a - 3.0) / 0.3)))
        for i, o in enumerate(O["air"]):                        # the moisture of the air comes to the glue
            r = random.Random(i)
            v = smooth((a - 1.7 - 0.05 * i) / 1.2)
            p = V((r.uniform(-1.2, 1.2), -0.1 - 0.2 * r.random(), r.uniform(1.2, 2.4) + 0.05 * S(t * 2 + i)))
            g = V((-0.09, -0.05, 0.48 + 0.33 * (i % 2)))
            put(o, tuple(p.lerp(g, v if i < 14 else 0.0)), None, 1 - smooth((v - 0.85) / 0.15) if i < 14 else 1.0)
        O["y2"].set((0.86, 0.62, 0.03), -0.20, armL=(0.2, 0.2), armR=(0.2, 0.2 + 2.2 * (a > 3.3)), look=(0.2, -0.1), mouth="laugh" if a > 3.3 else "o", t=t, arrow=False)
        return {"pts": {"w": (0.55, -0.3, 2.02)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "mesa":
        if row["y"] > 0:
            return ("QUEM NUNCA?", None, GOLD, INK, 62)
        return ("GRUDA EM TUDO!", None, CREAM, INK, 60) if row["g"] < 0 else (["O TUBO É LISO?", "TEM ÓLEO LÁ DENTRO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 56)
    if w == "dentro":
        return ("COLA + ÁGUA", None, TEAL, CREAM, 64) if row["a"] < 2.6 else ("A ÁGUA NÃO TEM SAÍDA", None, RED, CREAM, 52)
    if w == "papel":
        return ("AGORA TEM SAÍDA", None, CREAM, INK, 58) if row["b"] < 0.3 else ("A ÁGUA VAI EMBORA…", None, TEAL, CREAM, 56) if row["b"] < 2.8 else ("…E A COLA SE AGARRA!", None, GOLD, INK, 54)
    return ("SUPERCOLA: AO CONTRÁRIO!", None, RED, CREAM, 48) if row["a"] < 2.8 else ("A UMIDADE ENDURECE", None, GOLD, INK, 54)


EP = dict(
    end=END, title=("POR QUE A COLA NÃO", "GRUDA NO TUBO?"), counter=counter, fstop=4.0,
    shots=[(0, "mesa", (0, 0, 1.12), 4.2, -4, 10), (T_GUESS, "mesa", (0, 0, 1.12), 4.0, 4, 10), (T_DENTRO, "mesa", (0, 0, 1.12), 4.0, 2, 10), (T_DENTRO, "dentro", (0, 0, 1.36), 4.4, -3, 5, "cut"), (T_PAPEL, "dentro", (0, 0, 1.36), 4.2, 3, 5), (T_PAPEL, "papel", (0, 0, 1.12), 4.2, -3, 8, "cut"), (T_SECA, "papel", (0, 0, 1.10), 4.1, 2, 8), (T_SUPER, "papel", (0, 0, 1.06), 3.9, -2, 8),
           (T_SUPER, "super", (0, 0, 1.16), 4.2, -4, 9, "cut"), (T_ASK, "super", (0, 0, 1.12), 4.0, 3, 9), (T_ASK, "mesa", (0, 0, 1.12), 4.2, 4, 9, "cut"), (T_CARD - 0.1, "mesa", (0, 0, 1.12), 4.1, -3, 9), (T_CARD + 1.2, "mesa", (0, 0, 0.75), 7.2, -3, 9)],
    caps=[(0.0, "ELA GRUDA NO PAPEL, NO DEDO…"), (1.9, "MAS NO TUBO, NÃO!", GOLD, INK), (T_GUESS, "POR QUÊ?"), (T_DENTRO, "OLHA DENTRO DO TUBO"), (T_DENTRO + 2.6, "COM ÁGUA, ELA NÃO PRENDE", TEAL, CREAM), (T_PAPEL, "NO PAPEL É DIFERENTE"), (T_PAPEL + 2.6, "O AR LEVA A ÁGUA", TEAL, CREAM), (T_SECA + 2.8, "SÓ FICA O QUE GRUDA", GOLD, INK),
          (T_SUPER, "A SUPERCOLA NÃO SECA"), (T_SUPER + 2.8, "ELA PRECISA DA ÁGUA DO AR", TEAL, CREAM), (T_ASK, "JÁ COLOU OS DEDOS?")],
    tags=[(T_DENTRO + 1.4, T_PAPEL, "g", "COLA", GOLD, INK, 0, 28), (T_DENTRO + 1.4, T_PAPEL, "w", "ÁGUA", TEAL, CREAM, 0, 28), (T_SECA + 0.6, T_SUPER - 2.6, "w", "ÁGUA SAINDO", TEAL, CREAM, 0, 26), (T_SUPER + 0.6, T_ASK - 2.6, "w", "UMIDADE DO AR", TEAL, CREAM, 0, 26)],
    card=(T_CARD, [(TEAL, "NO TUBO TEM ÁGUA", "fechado, ela não sai"), (GOLD, "NO PAPEL ELA SECA", "e a cola se agarra"), (RED, "SUPERCOLA É O CONTRÁRIO", "endurece com a umidade do ar")], "PRÓXIMO: POR QUE O POMBO BALANÇA A CABEÇA?"),
    cues=[(0.4, "slide-down.wav", 0.2), (1.1, "drip.wav", 0.3), (1.4, "drip.wav", 0.3), (1.9, "ding.wav", 0.3), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_DENTRO + 1.1, "clonk.wav", 0.35), (T_DENTRO + 2.6, "boing.wav", 0.25), (T_PAPEL + 1.1, "stomp.wav", 0.25), (T_SECA + 0.3, "wind_mighty.wav", 0.10),
          (T_SECA + 2.8, "power-up.wav", 0.35), (T_SUPER + 1.3, "drip.wav", 0.3), (T_SUPER + 3.2, "clink.wav", 0.4), (T_ASK, "boing.wav", 0.3), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

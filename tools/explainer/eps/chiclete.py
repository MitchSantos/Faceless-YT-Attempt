"""CuboLab EP138: "E se você engolir chiclete?" (out in a few days). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
WAD = (0.0, -0.215, 0.078)                                         # the gum sits on the mouth and turns with the head
T_GUESS, T_DOWN, T_SUGAR, T_BASE, T_MOVE, T_OUT, T_LOTS, T_ASK, T_CARD = 4.0, 7.6, 10.8, 14.4, 18.4, 23.0, 28.0, 32.8, 36.8
GUT = [(0.10, 3.55), (0.10, 3.10), (0.10, 2.78), (0.26, 2.56), (0.36, 2.36), (0.20, 2.14), (-0.12, 2.08), (-0.48, 2.02), (-0.70, 1.86), (-0.52, 1.72), (0.0, 1.72), (0.52, 1.70), (0.70, 1.56), (0.52, 1.42), (0.0, 1.42), (-0.52, 1.40), (-0.70, 1.26), (-0.52, 1.12), (0.0, 1.12), (0.52, 1.10), (0.68, 0.94), (0.48, 0.80), (0.0, 0.76), (-0.02, 0.45), (-0.02, 0.10)]


def way(u):
    """A place on the road through the belly, u from 0 (mouth) to 1 (out)."""
    global _P
    if "_P" not in globals():
        _P = bez([(x, 0.0, z) for x, z in GUT], 480)
    j = max(0.0, min(479.99, u * 480))
    a, b = V(_P[int(j)]), V(_P[int(j) + 1])
    return a.lerp(b, j % 1)


def build(st):
    M = st.M
    O = {}
    pink = mat("gum", (0.98, 0.50, 0.66), 0.35)
    # ---- chewing
    st.set("boca", 5.8, 4.6, (0.80, 0.62, 0.74), (0.98, 0.80, 0.50))
    O["you"] = Boneco(M, you=True, s=2.05)
    O["bal"] = ball("bal", (0, 0, 0), 0.40, glass("gumb", (0.99, 0.56, 0.72), 0.93), 40)
    O["wad"] = blob("wad", (0, 0, 0), (0.12, 0.10, 0.10), pink, 20)
    O["pop"] = [blob("pp", (0, 0, 0), (0.07, 0.04, 0.05), pink, 12) for _ in range(12)]
    O["go"] = ball("go", (0, 0, 0), 0.10, pink, 20)
    # ---- through the belly
    st.set("barriga", 5.8, 4.6, (0.86, 0.66, 0.56), (0.44, 0.22, 0.28))
    gl = glass("gut", (0.99, 0.80, 0.76), 0.17)
    road = [(0.10, 0.0, 4.6), (0.10, 0.0, 4.0)] + [tuple(way(k / 130)) for k in range(0, 131)]
    out = [((p[0] - 0.22) / 0.46) ** 2 + ((p[2] - 2.36) / 0.33) ** 2 > 1 for p in road]      # the pipe stops at the wall of the stomach and goes on behind it
    i0, i1 = out.index(False), len(out) - 1 - out[::-1].index(False)
    O["gul"] = tube("gl", road[:i0 + 1], 0.180, gl)
    O["gut"] = tube("gt", road[i1:], 0.135, gl)
    O["sto"] = blob("sto", (0.22, 0.05, 2.36), (0.50, 0.28, 0.36), glass("sto", (0.98, 0.72, 0.68), 0.18), 40)
    O["g"] = blob("g", (0, 0, 0), (0.115, 0.105, 0.105), pink, 22)
    O["food"] = [ball("fd", (0, 0, 0), (0.075, 0.062, 0.070)[i % 3], mat("fd%d" % (i % 3), ((0.90, 0.26, 0.22), (0.50, 0.74, 0.30), (0.96, 0.78, 0.36))[i % 3], 0.5), 16) for i in range(18)]
    O["sug"] = [box("sg", (0, 0, 0), (0.055, 0.055, 0.055), M["white"], 0.01) for _ in range(16)]
    # ---- 7 years?
    st.set("anos", 5.8, 4.8, (0.86, 0.84, 0.78), (0.36, 0.52, 0.60))
    O["yr"] = []
    for i in range(7):
        x, z = -0.93 + 0.62 * (i % 4) + (0.31 if i > 3 else 0), 2.65 - 0.72 * (i // 4)
        o = join("yr", [box("y0", (0, 0, 0), (0.54, 0.16, 0.60), M["white"], 0.04), box("y1", (0, -0.03, 0.23), (0.54, 0.16, 0.15), mat("band", (0.94, 0.42, 0.24), 0.5), 0.03), text(str(i + 1), (0, -0.090, -0.06), 0.34, M["dark"])])
        next(c for c in o.children if c.type == "FONT").rotation_euler = (PI / 2, 0, 0)
        O["yr"].append((o, x, z))
    no = mat("nor", (0.92, 0.22, 0.20), 0.4)
    O["x"] = [box("n0", (0, 0, 0), (0.17, 0.09, 2.9), no, 0.04) for _ in (0, 1)]
    # the little room
    st.set("banheiro", 5.8, 4.6, (0.82, 0.88, 0.90), (0.46, 0.72, 0.74))
    w = mat("porc", (0.97, 0.97, 0.98), 0.15)
    join("wc", [lathe("t0", [(0.0, 0.0), (0.30, 0.0), (0.27, 0.12), (0.22, 0.30), (0.34, 0.52), (0.46, 0.70), (0.46, 0.76), (0.34, 0.76), (0.28, 0.60), (0.0, 0.50)], w, seg=40), box("t1", (0, 0.52, 1.08), (0.90, 0.30, 0.66), w, 0.06), box("t2", (0, 0.52, 1.43), (0.96, 0.35, 0.09), w, 0.035)]).location = (0.42, 0.25, 0.03)
    O["lid"] = join("lid", [blob("l0", (0, -0.46, 0.0), (0.47, 0.47, 0.045), mat("lidm", (0.98, 0.76, 0.30), 0.4), 36)])
    O["btn"] = cyl("btn", (0.42, 0.77, 1.52), 0.10, 0.06, M["accent"], 24)
    O["star"] = [ball("st", (0, 0, 0), 0.045, mat("spk", (1.0, 0.86, 0.30), 0.4, emit=(1.0, 0.75, 0.2), strength=1.2), 8) for _ in range(12)]
    O["b"] = Boneco(M, you=True, s=1.15)
    cyl("rol", (-1.02, 1.55, 1.42), 0.17, 0.26, M["white"], 28, (0, PI / 2, 0))
    box("pap", (-1.02, 1.37, 1.20), (0.26, 0.02, 0.42), M["white"], 0.004)
    # ---- too many
    st.set("muito", 5.8, 4.6, (0.86, 0.66, 0.56), (0.44, 0.22, 0.28))
    O["pipe"] = tube("pp", [(0, 0, 3.5), (0, 0, 2.6), (0.05, 0, 1.9), (0, 0, 1.2), (0, 0, 0.35)], 0.36, glass("gut2", (0.99, 0.80, 0.76), 0.15))
    O["many"] = [blob("mn", (0, 0, 0), (0.17, 0.15, 0.15), mat("gum%d" % (i % 3), ((0.98, 0.50, 0.66), (0.46, 0.80, 0.72), (0.98, 0.78, 0.36))[i % 3], 0.35), 20) for i in range(17)]
    O["bk"] = [ball("bk", (0, 0, 0), 0.075, mat("fd%d" % (i % 3), ((0.90, 0.26, 0.22), (0.50, 0.74, 0.30), (0.96, 0.78, 0.36))[i % 3], 0.5), 14) for i in range(7)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "boca":
        y = t - T_ASK
        a = t if y < 0 else y % 4.4                              # he blows one bubble after another
        chew = smooth((a - 2.4) / 0.5) * (1 - smooth((a - 3.9) / 0.4)) if y > 0 else 0.0
        big = smooth((a - 0.2) / 1.3) * (1 if a < 1.75 else 0)
        gulp = 1.9 < a and y < 0
        P = O["you"].set((0.0, 0.1, 0.03), 0.0, mouth="flat" if a < 1.75 or y > 0 else "o" if t < 4.0 else "flat", eyes=1.0, brow=0.2 + 0.7 * (1 if gulp else 0), look=(0.16 * S(y * 1.7) * chew if y > 0 else 0.0, 0.0 if t < 2.3 and y < 0 else 0.08 * S(y * 5.2) * chew if y > 0 else -0.12), t=t, arrow=False, armL=(0.2 + (0.22 * S(y * 2.6) * chew if y > 0 else 0.0), 0.1) if not gulp else (1.5, -0.25), armR=(0.2 - (0.22 * S(y * 2.6) * chew if y > 0 else 0.0), 0.1) if not gulp else (1.5, -0.25), squash=1 + 0.015 * S(t * (9 if a < 1.7 else 3)))
        m = V((0.0, -0.36, 1.575))
        r = (0.18 + 0.92 * big + 0.03 * S(t * 11)) * (smooth((a - 0.1) / 0.25) if y > 4 else 1.0)
        put(O["bal"], tuple(m + V((0, -0.36 * r - 0.03, 0.0))), None, r if (a < 1.75) else 0.0)
        for i, o in enumerate(O["pop"]):
            u = a - 1.75
            an = 2 * PI * i / 12
            put(o, tuple(m + V(((0.15 + 0.9 * u) * C(an), -0.3 - 0.4 * u, (0.15 + 0.9 * u) * S(an) - 1.6 * u * u))), None, 1.2 * (1 - u / 0.8) if 0 < u < 0.8 else 0.0)
        g = (t - 2.35) / 0.9                                      # gulp: it slides down
        put(O["go"], (0.0, -0.32, lerp(1.575, 0.85, smooth(g))), None, 1.0 if 0 < g < 1.6 and y < 0 else 0.0)
        put(O["wad"], tuple(P.at(WAD)), None, 0.7 if 1.75 < a < 2.35 or y > 1.75 else 0.0)
        return {"pts": {"g": (0.55, -0.6, 1.05)}, "g": t - T_GUESS, "y": y, "a": a}
    if w == "barriga":
        d, s, b, v = t - T_DOWN, t - T_SUGAR, t - T_BASE, t - T_MOVE
        if d < 3.2:
            u = lerp(0.0, 0.13, smooth(d / 1.6))
        else:
            u = 0.13
        if v > -0.2:
            u = lerp(0.13, 0.985, smooth((v + 0.2) / 4.6) * 0.5 + 0.5 * min(1.0, max(0.0, (v + 0.2) / 4.6)))
        p = way(u)
        hang = V((0.06 * S(t * 2.1), -0.05, 0.05 * S(t * 2.7))) if d > 1.4 and v < 0 else V((0, -0.05, 0))
        melt = 1 - 0.28 * smooth((s - 0.4) / 2.0)
        put(O["g"], tuple(p + hang), (0, 0.6 * S(t * 2), 0), (1.35 if v < 0 else 1.05) * melt)
        for i, o in enumerate(O["food"]):
            if v < -0.2:
                q = (t * 0.10 + i / 18) % 1
                an = 2.39 * i + t * 0.8
                rr_ = (((i // 2) + 0.5) / 9) ** 0.5                # nine bites, each with its own place, turning together
                an = 2.39996 * (i // 2) + 0.5 * t
                pos = V((0.22 + 0.34 * rr_ * C(an), 0.12, 2.32 + 0.24 * rr_ * S(an)))
                k = pop(d, 0.10 * i * 0.6, 0.2) * max(0.15, 1 - 0.75 * smooth(b / 3.5)) if i % 2 else 0.0
            else:
                uu = max(0.0, min(1.0, u + 0.030 * (i - 8) / 2 * (1 if i % 2 else -1) * 0.9))
                pos = way(uu)
                k = 0.7 if 0.10 < uu < 0.97 else 0.0
            put(o, tuple(pos), None, k)
        for i, o in enumerate(O["sug"]):                          # sugar and taste leave it
            q = s - 0.4 - 0.10 * i
            an = 2.39 * i
            put(o, tuple(p + hang + V((0.55 * q * C(an), -0.08, 0.40 * q * S(an)))), (0, q * 3, 0), max(0.0, 1.3 * (1 - q / 1.1)) if 0 < q < 1.1 else 0.0)
        return {"pts": {"g": tuple(p + V((0.62 if p.x < 0.3 else -0.62, -0.3, 0.12))), "s": (-0.62, -0.3, 2.72)}, "d": d, "s": s, "b": b, "v": v, "u": u}
    if w == "anos":
        a = t - T_GUESS
        for i, (o, x, z) in enumerate(O["yr"]):
            put(o, (x, 0.1, z + 0.03 * S(t * 3 + i)), (0, 0.05 * S(t * 2 + i), 0), pop(a, 0.15 + 0.13 * i, 0.25))
        for i, o in enumerate(O["x"]):
            put(o, (0, -0.25 - 0.10 * i, 2.29), (0, 0.95 if i else -0.95, 0), pop(a, 2.2, 0.25))
        return {"pts": {}, "a": a}
    if w == "banheiro":
        a = t - T_OUT
        op = smooth((a - 0.2) / 0.4) * (1 - smooth((a - 2.3) / 0.25))
        O["lid"].matrix_basis = T((0.42, 0.57, 0.86)) @ R(-1.45 * op, 4, "X")
        put(O["btn"], (0.42, 0.77, 1.52 - 0.03 * (1 if 2.7 < a < 3.0 else 0)), None, 1.0)
        for i, o in enumerate(O["star"]):
            u = (t * 0.6 + i / 12) % 1
            put(o, (0.42 + 0.75 * C(2.39 * i) * (0.5 + 0.5 * u), -0.2, 0.9 + 1.5 * u + 0.1 * S(i)), None, S(PI * u) * (1.0 if a > 3.0 else 0.0))
        O["b"].set((-0.62, -0.55, 0.03 + 0.10 * abs(S(t * 7)) * (1 if a > 3.0 else 0)), 0.45 if a < 3.0 else 0.0, armL=(0.4, 0.1) if a < 3.0 else (2.7, 0.3), armR=(1.5, 0.0) if 2.4 < a < 3.0 else (0.4, 0.1) if a < 3.0 else (2.7, 0.3), look=(0.1, 0.0), mouth="smile" if a < 3.0 else "laugh", t=t, arrow=True)
        return {"pts": {"o": (0.42, -0.5, 2.05)}, "a": a, "n": 1 + min(2, int(max(0.0, a) / 0.75))}
    if w == "muito":
        a = t - T_LOTS
        P = []
        for i, o in enumerate(O["many"]):
            z = 0.95 + 0.105 * i
            x = 0.145 * S(2.2 * i)
            f = smooth((a - 0.09 * i) / 0.5)
            put(o, (x, -0.05 + 0.10 * C(2.2 * i), lerp(3.9, z, f)), (0, 1.3 * i, 0), 1.0 + 0.03 * S(t * 4 + i) if f > 0 else 0.0)
        for i, o in enumerate(O["bk"]):
            f = smooth((a - 1.8 - 0.1 * i) / 0.5)
            put(o, (0.18 * S(2.4 * i), -0.02, lerp(3.9, 2.88 + 0.11 * (i % 4), f) + 0.03 * abs(S(t * 6 + i))), None, 1.0 if f > 0 else 0.0)
        return {"pts": {"n": (0.78, -0.4, 1.75)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "boca":
        return ("E VOCÊ, JÁ ENGOLIU?", None, GOLD, INK, 54) if row["y"] > 0 else ("GLUP!", None, RED, CREAM) if t > 2.3 else ("NHAC, NHAC…", None, CREAM, INK, 62)
    if w == "anos":
        return ("7 ANOS NA BARRIGA?", None, CREAM, INK, 56) if row["a"] < 2.2 else ("MENTIRA!", None, RED, CREAM, 66)
    if w == "barriga":
        if row["v"] > -0.2:
            return ("SEGUE COM O RESTO", None, TEAL, CREAM, 56)
        if row["b"] > 0:
            return ("A GOMA NÃO DERRETE", None, RED, CREAM, 54)
        return ("DESCENDO…", None, CREAM, INK, 62) if row["s"] < 0 else ("O AÇÚCAR DERRETE", None, GOLD, INK, 56)
    if w == "banheiro":
        return ((f"DIA {row['n']}" if row["a"] < 2.3 else "TCHAU, CHICLETE!"), "ALGUNS DIAS, E PRONTO", TEAL, CREAM, 58)
    return ("MUITOS JUNTOS: ENTOPE", None, RED, CREAM, 50)


EP = dict(
    end=END, title=("E SE VOCÊ", "ENGOLIR CHICLETE?"), counter=counter, fstop=3.3,
    shots=[(0, "boca", (0.0, 0, 1.50), 4.1, -4, 4), (T_GUESS, "boca", (0.0, 0, 1.42), 4.4, 4, 4), (T_GUESS, "anos", (0, 0, 2.00), 5.0, -4, 4, "cut"), (T_DOWN, "anos", (0, 0, 2.00), 4.6, 4, 4), (T_DOWN, "barriga", (0.0, 0, 1.90), 4.6, -3, 4, "cut"), (T_BASE, "barriga", (0.05, 0, 2.10), 3.8, 3, 4), (T_MOVE, "barriga", (0.0, 0, 1.75), 4.5, -3, 4), (T_OUT, "barriga", (0.0, 0, 1.70), 4.7, 3, 4),
           (T_OUT, "banheiro", (0.0, 0, 1.30), 4.5, -4, 6, "cut"), (T_LOTS, "banheiro", (0.0, 0, 1.30), 4.2, 4, 6), (T_LOTS, "muito", (0, 0, 1.85), 4.7, -4, 4, "cut"), (T_ASK, "muito", (0, 0, 1.85), 4.3, 4, 4), (T_ASK, "boca", (0.0, 0, 1.50), 4.2, 4, 4, "cut"), (T_CARD - 0.1, "boca", (0.0, 0, 1.50), 4.0, -3, 4), (T_CARD + 1.2, "boca", (0, 0, 0.95), 7.4, -3, 5)],
    caps=[(0.0, "VOCÊ ESTÁ LÁ, MASCANDO…"), (2.3, "OPA. ENGOLIU!", RED, CREAM), (T_GUESS, "DIZEM QUE FICA 7 ANOS"), (T_GUESS + 2.2, "FICA NADA!", GOLD, INK), (T_DOWN, "ELE CAI NO SEU ESTÔMAGO"), (T_SUGAR, "O DOCE E O SABOR SE DESMANCHAM"), (T_BASE, "MAS A PARTE DE BORRACHA, NÃO"), (T_BASE + 2.0, "SEU CORPO NÃO SABE DIGERIR", GOLD, INK), (T_MOVE, "SÓ QUE ELE NÃO GRUDA"), (T_MOVE + 2.0, "VAI ANDANDO COM O ALMOÇO", GOLD, INK), (T_OUT, "UNS DIAS DEPOIS…"), (T_OUT + 2.3, "SAIU PELA PORTA DOS FUNDOS", RED, CREAM), (T_LOTS, "SÓ NÃO FAÇA DISSO UM COSTUME"), (T_LOTS + 2.0, "MUITOS DE UMA VEZ PODEM ENTUPIR", RED, CREAM), (T_ASK, "CHICLETE É PRA MASCAR"), (T_ASK + 1.9, "CONTA: JÁ ENGOLIU UM?", GOLD, INK)],
    tags=[(T_DOWN + 1.0, T_MOVE - 0.2, "g", "CHICLETE", RED, CREAM, 0, 30), (T_MOVE, T_OUT, "g", "AQUI", RED, CREAM, 0, 32), (T_DOWN + 0.6, T_SUGAR + 2.5, "s", "ESTÔMAGO", CREAM, INK, 0, 30)],
    card=(T_CARD, [(RED, "7 ANOS É MENTIRA", "ele sai em alguns dias"), (GOLD, "SÓ O DOCE SE DESMANCHA", "a goma passa inteira"), (TEAL, "UM SÓ, SEM SUSTO", "muitos de uma vez podem entupir")], "PRÓXIMO: POR QUE A CORUJA VIRA TANTO A CABEÇA?"),
    cues=[(0.2, "squeak.wav", 0.2), (0.7, "squeak.wav", 0.2), (1.75, "clonk.wav", 0.5), (2.35, "slide-down.wav", 0.45), *[(T_GUESS + 0.15 + 0.13 * i, "clink.wav", 0.25) for i in range(7)], (T_GUESS + 2.2, "clonk_big.wav", 0.4), (T_DOWN + 0.2, "slide-down.wav", 0.35), (T_DOWN + 1.6, "splash.wav", 0.35), (T_SUGAR + 0.4, "sparkle.wav", 0.35), (T_BASE, "boing.wav", 0.35), (T_BASE + 1.5, "boing.wav", 0.25), (T_MOVE, "zip-up.wav", 0.35), (T_MOVE + 2.0, "slide-down.wav", 0.3), (T_OUT + 0.2, "squeak.wav", 0.3), (T_OUT + 2.45, "clonk.wav", 0.4), (T_OUT + 2.8, "splash.wav", 0.5), (T_OUT + 3.2, "sparkle.wav", 0.35), *[(T_LOTS + 0.15 * i, "drip.wav", 0.2) for i in range(10)], (T_LOTS + 2.0, "clonk_big.wav", 0.4), (T_ASK + 0.3, "squeak.wav", 0.2), (T_ASK + 1.75, "clonk.wav", 0.45), (T_ASK + 1.9, "ding.wav", 0.35), (T_ASK + 4.65, "squeak.wav", 0.18), (T_ASK + 6.15, "clonk.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

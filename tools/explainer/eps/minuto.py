"""CuboLab EP186: "Por que 1 minuto tem 60 segundos?" (60 is easy to share). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_VELHO, T_DIVIDE, T_CEM, T_RESTO, T_ASK, T_CARD = 4.2, 7.8, 13.8, 21.4, 27.0, 32.4, 36.8


def dial(M, name, r, n=60, y=0.0):
    """A clock face with n marks; the middle at the origin, looking to −y."""
    q = [cyl("d0", (0, 0.03, 0), r, 0.06, M["white"], 72, (PI / 2, 0, 0)), ring("d1", (0, 0.0, 0), r, r * 0.10, mat("tealk", (0.10, 0.62, 0.60), 0.5), (PI / 2, 0, 0), 72)]
    for k in range(n):
        a = 2 * PI * k / n
        big = k % 5 == 0
        o = box("d2", (0, 0, 0), (r * (0.030 if big else 0.014), 0.012, r * (0.12 if big else 0.06)), M["dark"], 0.0)
        o.matrix_basis = T((r * 0.82 * math.sin(a), -0.006, r * 0.82 * math.cos(a))) @ R(a, 4, "Y")
        q.append(o)
    e = empty(name)
    for o in q:
        o.parent = e
    return e


def build(st):
    M = st.M
    O = {}
    re = mat("redk", (0.88, 0.16, 0.14), 0.5)
    # ---- the clock
    st.set("relogio", 6.0, 4.8, (0.80, 0.68, 0.52), (0.94, 0.72, 0.42))
    O["c"] = dial(M, "dc", 0.78)
    O["c"].location = (-0.18, 0.55, 1.48)
    O["h"] = box("hd", (0, 0, 0), (0.030, 0.02, 0.66), re, 0.004)
    O["hb"] = cyl("hb", (-0.18, 0.50, 1.48), 0.045, 0.05, re, 24, (PI / 2, 0, 0))
    O["you"] = Boneco(M, you=True, s=0.80)
    # ---- a very old idea
    st.set("barro", 6.0, 4.8, (0.86, 0.68, 0.42), (0.60, 0.80, 0.86))
    cl, dk = mat("tabl", (0.74, 0.48, 0.30), 0.95), mat("tabd", (0.38, 0.22, 0.14), 0.95)
    box("tb", (-0.32, 0.2, 0.98), (1.22, 0.22, 1.30), cl, 0.09)
    O["mk"] = []
    for i in range(6):                                          # six bundles of ten: one wedge each
        x, z = -0.32 + 0.36 * (i % 3 - 1), 1.30 - 0.52 * (i // 3)
        O["mk"].append([prism("wk", [(-0.07, 0.10), (0.07, 0.10), (0.012, 0.0), (0.012, -0.15), (-0.012, -0.15), (-0.012, 0.0)], 0.03, dk, (x, 0.075, z), 0.002)])
    for k, (x, y, w_) in enumerate(((1.12, 1.4, 0.9), (1.12, 1.4, 0.62), (1.12, 1.4, 0.36))):
        box("zg", (x, y, 0.16 + 0.32 * k), (w_ * 1.5, 0.8, 0.32), mat("zig", (0.80, 0.60, 0.38), 0.95), 0.02)
    O["m2"] = Boneco(M, shirt=mat("linen", (0.30, 0.46, 0.62), 0.9), skin=2, hair=0, s=1.0)
    # ---- sixty balls that share out well
    st.set("divide", 6.0, 4.8, (0.80, 0.68, 0.52), (0.28, 0.36, 0.54))
    O["b"] = [ball("b", (0, 0, 0), 0.058, tint("bm%d" % i, 0.10, True), 18) for i in range(60)]
    O["tr"] = [box("tr", (0, 0, 0), (1.0, 0.24, 0.05), mat("wood", (0.60, 0.42, 0.27), 0.8), 0.01) for _ in range(6)]
    # ---- a hundred only does some
    st.set("cem", 6.0, 4.8, (0.80, 0.68, 0.52), (0.62, 0.42, 0.46))
    O["d"] = [ball("b", (0, 0, 0), 0.052, tint("dm%d" % i, 0.10, True), 16) for i in range(100)]
    O["t3"] = [box("tr", (0, 0, 0), (0.62, 0.24, 0.05), mat("wood", (0.60, 0.42, 0.27), 0.8), 0.01) for _ in range(3)]
    # ---- it stayed everywhere
    st.set("fica", 6.0, 4.8, (0.80, 0.68, 0.52), (0.44, 0.66, 0.60))
    O["c5"] = dial(M, "d5", 0.52)
    O["c5"].location = (-0.60, 0.5, 1.52)
    O["h5"] = [box("hd", (0, 0, 0), (0.026, 0.02, 0.42), re, 0.004), box("hd", (0, 0, 0), (0.036, 0.02, 0.30), M["dark"], 0.004)]
    O["wd"] = [prism("wd", [(0, 0)] + [(0.50 * math.sin(2 * PI * (i + j / 8) / 6), 0.50 * math.cos(2 * PI * (i + j / 8) / 6)) for j in range(9)], 0.08, mat("wd%d" % (i % 3), ((1.0, 0.74, 0.14), (0.10, 0.62, 0.60), (0.88, 0.26, 0.22))[i % 3], 0.6), (0.60, 0.5, 1.52), 0.01) for i in range(6)]
    O["y5"] = Boneco(M, you=True, s=0.92)
    return O


COL = ((1.0, 0.70, 0.14), (0.12, 0.66, 0.62), (0.90, 0.26, 0.22), (0.46, 0.42, 0.80), (0.42, 0.72, 0.30), (0.94, 0.52, 0.66))


def share(n, i, total, w=2.05):
    """Place of ball i when total balls are shared by n trays standing one above the other."""
    per = total // n
    g = min(n - 1, i // per)
    j = i - g * per
    if n == 1:
        c = 10
        return (-0.95 + 1.9 * (j % c) / (c - 1), 0.62 + 0.165 * (j // c)), 0
    row = 30 if per >= 30 else per
    lines = 1
    while row / lines > 15:
        lines += 1
    c = -(-per // lines)
    z = 0.62 + (1.30 / max(1, n - 1)) * (n - 1 - g) if n > 1 else 1.0
    span = min(w, 0.135 * (c - 1) if n < 6 else 0.17 * (c - 1))
    return (-span / 2 + span * (j % c) / max(1, c - 1), z + 0.125 * (j // c)), g


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "relogio":
        y = t - T_ASK
        q = t if y < 0 else y
        a = 2 * PI * (int(q * 2.0) + smooth((q * 2.0 % 1) / 0.35)) / 60 * 5     # five marks with every tick
        put(O["h"], (-0.18 + 0.27 * S(a), 0.505, 1.48 + 0.27 * C(a)), (0, a, 0), 1.0)
        O["you"].set((0.74, -0.30, 0.03), -0.50, armL=(0.2, 0.2), armR=(0.2, 0.2) if t < 1.8 or y > 0 else (2.45, 0.05), look=(0.28, 0.25), mouth="o" if y < 0 else "smile", brow=0.8, t=t, arrow=True)
        return {"pts": {}, "g": t - T_GUESS, "y": y, "n": min(60, int(q * 2.0) * 5)}
    if w == "barro":
        a = t - T_VELHO
        for i, g in enumerate(O["mk"]):
            for o in g:
                put(o, None, None, pop(a, 0.8 + 0.42 * i, 0.25))
        n = max(0, min(6, int((a - 0.8) / 0.42) + 1)) if a > 0.8 else 0
        O["m2"].set((0.70, -0.15, 0.03), -0.55, armL=(0.2, 0.2), armR=(1.5 + 0.25 * S(a * 15) * (n < 6), -0.05), look=(0.2, 0.0), mouth="smile", brow=0.4, t=t, arrow=False)
        return {"pts": {"t": (-0.32, -0.3, 0.46)}, "a": a, "n": n}
    if w == "divide":
        a = t - T_DIVIDE
        L = (1, 2, 3, 4, 5, 6)
        u = max(0.0, (a - 1.0) / 1.02)
        k = min(5, int(u))
        f = smooth((u - k) / 0.42) if u < 6 else 1.0
        n0, n1 = L[max(0, k)], L[min(5, k + 1)]
        if u <= 0:
            n0, n1, f = 1, 1, 0.0
        if k >= 5:
            n0, n1, f = 6, 6, 1.0
        for i, o in enumerate(O["b"]):
            (x0, z0), g0 = share(n0, i, 60)
            (x1, z1), g1 = share(n1, i, 60)
            put(o, (lerp(x0, x1, f), -0.05 - 0.10 * S(PI * f), lerp(z0, z1, f) + 0.12 * S(PI * f)), None, 1.0)
            o.color = tuple(lerp(p, q, f) for p, q in zip(COL[g0], COL[g1])) + (1,)
        now = n1 if f > 0.5 else n0
        for i, o in enumerate(O["tr"]):
            on = now > 1 and i < now
            z = 0.62 + (1.30 / max(1, now - 1)) * i - 0.085
            put(o, (0, 0, z), None, (2.3, 1, 1) if on else 0.0)
        return {"pts": {}, "a": a, "n": now}
    if w == "cem":
        a = t - T_CEM
        f = smooth((a - 1.2) / 0.7)
        for i, o in enumerate(O["d"]):
            x0, z0 = -0.95 + 1.9 * (i % 20) / 19, 0.95 + 0.15 * (i // 20)
            if i < 99:
                g, j = i // 33, i % 33
                x1, z1 = -0.74 + 0.74 * g - 0.26 + 0.13 * (j % 5), 0.66 + 0.125 * (j // 5)
            else:                                               # the one that is left over
                g, x1, z1 = 2, 0.0, 1.98 + 0.06 * abs(S(t * 5))
            put(o, (lerp(x0, x1, f), -0.05, lerp(z0, z1, f)), None, lerp(1.0, 1.0 if i < 99 else 1.9, f))
            c = (0.78, 0.78, 0.80) if i < 99 else (1.0, 0.20, 0.14)
            o.color = tuple(lerp(0.75, q, f) for q in c) + (1,)
        for i, o in enumerate(O["t3"]):
            put(o, (-0.74 + 0.74 * i, 0, 0.575), None, f if f > 0.05 else 0.0)
        return {"pts": {"o": (0.0, -0.4, 2.24)}, "a": a, "f": f}
    if w == "fica":
        a = t - T_RESTO
        s, m = 2 * PI * (int(a * 2) + smooth((a * 2 % 1) / 0.35)) / 60 * 5, 1.1 + a * 0.05
        for o, an, r_, y_ in ((O["h5"][0], s, 0.17, 0.452), (O["h5"][1], m, 0.11, 0.470)):
            put(o, (-0.60 + r_ * S(an), y_, 1.52 + r_ * C(an)), (0, an, 0), 1.0)
        for i, o in enumerate(O["wd"]):
            an = 2 * PI * (i + 0.5) / 6
            d = 0.055 + 0.02 * S(t * 2)
            put(o, (0.60 + d * S(an), 0.5, 1.52 + d * C(an)), None, pop(a, 1.6 + 0.18 * i, 0.3))
        O["y5"].set((0.0, -0.25, 0.03), 0.0, armL=(2.2, 0.45) if a > 1.6 else (0.2, 0.2), armR=(2.2, 0.45) if a > 0.3 and a < 1.6 or a > 2.8 else (0.2, 0.2), mouth="laugh", brow=0.6, t=t, arrow=False)
        return {"pts": {"a": (-0.60, -0.4, 0.84), "b": (0.60, -0.4, 0.84)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "relogio":
        if row["y"] > 0:
            return ("60 OU 100?", None, GOLD, INK, 68)
        return ("%d…" % row["n"], None, CREAM, INK, 76) if row["g"] < 0 else (["ALGUÉM SORTEOU?", "NÃO CABIA 100?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 58)
    if w == "barro":
        return ("CERCA DE 4.000 ANOS ATRÁS", None, GOLD, INK, 46) if row["n"] == 0 else ("%d" % (10 * row["n"]), None, CREAM, INK, 80) if row["n"] < 6 else ("60: UM PACOTE CHEIO", None, TEAL, CREAM, 54)
    if w == "divide":
        return ("60 BOLINHAS", None, CREAM, INK, 64) if row["n"] == 1 else ("60 ÷ %d = %d" % (row["n"], 60 // row["n"]), None, GOLD, INK, 72)
    if w == "cem":
        return ("E SE FOSSE 100?", None, CREAM, INK, 62) if row["f"] < 0.6 else ("100 ÷ 3… SOBROU 1!", None, RED, CREAM, 58)
    return ("60 × 6 = 360", None, GOLD, INK, 68) if row["a"] > 2.7 else ("A GENTE NUNCA TROCOU", None, TEAL, CREAM, 52)


EP = dict(
    end=END, title=("POR QUE 1 MINUTO", "TEM 60 SEGUNDOS?"), counter=counter, fstop=4.0,
    shots=[(0, "relogio", (0, 0, 1.18), 4.0, -4, 5), (T_GUESS, "relogio", (0, 0, 1.18), 3.9, 4, 5), (T_VELHO, "relogio", (0, 0, 1.18), 3.8, 2, 5), (T_VELHO, "barro", (0, 0, 1.10), 3.9, -4, 6, "cut"), (T_DIVIDE, "barro", (0, 0, 1.08), 3.7, 3, 6), (T_DIVIDE, "divide", (0, 0, 1.30), 4.3, -2, 5, "cut"), (T_CEM, "divide", (0, 0, 1.30), 4.2, 2, 5), (T_CEM, "cem", (0, 0, 1.30), 4.3, -3, 5, "cut"), (T_RESTO, "cem", (0, 0, 1.30), 4.1, 3, 5),
           (T_RESTO, "fica", (0, 0, 1.18), 4.2, -3, 5, "cut"), (T_ASK, "fica", (0, 0, 1.16), 4.0, 3, 5), (T_ASK, "relogio", (0, 0, 1.18), 4.0, 4, 5, "cut"), (T_CARD - 0.1, "relogio", (0, 0, 1.18), 3.9, -3, 5), (T_CARD + 1.2, "relogio", (0, 0, 0.80), 7.2, -3, 6)],
    caps=[(0.0, "A GENTE CONTA DE 10 EM 10…"), (1.8, "…E O MINUTO TEM 60?", GOLD, INK), (T_GUESS, "QUEM ESCOLHEU ISSO?"), (T_VELHO, "NA MESOPOTÂMIA, NO BARRO"), (T_VELHO + 3.2, "ELES CONTAVAM DE 60 EM 60", TEAL, CREAM), (T_DIVIDE, "UMA IDEIA: DIVIDE FÁCIL"), (T_DIVIDE + 3.2, "NÃO SOBRA NENHUMA!", TEAL, CREAM), (T_CEM, "AGORA TENTA COM 100"), (T_CEM + 2.0, "POR 3 JÁ NÃO DÁ", GOLD, INK),
          (T_RESTO, "FICOU NO RELÓGIO"), (T_RESTO + 1.6, "E NAS VOLTAS DE 360 GRAUS", GOLD, INK), (T_RESTO + 3.8, "CERTEZA, NINGUÉM TEM", TEAL, CREAM), (T_ASK, "VOCÊ TROCARIA?")],
    tags=[(T_CEM + 2.0, T_RESTO, "o", "SOBROU!", RED, CREAM, 0, 28), (T_RESTO + 0.3, T_ASK, "a", "60", CREAM, INK, 0, 28), (T_RESTO + 2.0, T_ASK, "b", "360", CREAM, INK, 0, 28)],
    card=(T_CARD, [(GOLD, "IDEIA MUITO ANTIGA", "cerca de 4.000 anos"), (TEAL, "60 DIVIDE FÁCIL", "por 2, 3, 4, 5 e 6"), (RED, "FICOU ATÉ HOJE", "ninguém sabe o porquê certo")], "AMANHÃ TEM MAIS"),
    cues=[(0.5 * i, "clink.wav", 0.16) for i in range(1, 9)] + [(T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25)] + [(T_VELHO + 0.8 + 0.42 * i, "knock.wav", 0.3) for i in range(6)] + [(T_VELHO + 3.3, "ding.wav", 0.35)] + [(T_DIVIDE + 1.1 + 1.02 * i, "clink.wav", 0.35) for i in range(5)] + [(T_DIVIDE + 6.2, "ding.wav", 0.35), (T_CEM + 1.3, "chains_fall.wav", 0.15), (T_CEM + 2.0, "clonk.wav", 0.4),
          (T_RESTO + 0.3, "ding.wav", 0.25), (T_RESTO + 1.6, "power-up.wav", 0.25), (T_ASK, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

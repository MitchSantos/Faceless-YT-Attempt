"""CuboLab EP121: "Por que a maçã fica marrom?" (cut cells meet the air). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_BROWN, T_IN, T_CUT, T_AIR, T_MIX, T_LEMON, T_DRIP, T_WAIT, T_ASK, T_CARD = 1.6, 6.4, 9.4, 12.0, 14.6, 19.4, 21.0, 24.4, 30.6, 36.8
FRESH, BROWN = (0.98, 0.93, 0.74), (0.52, 0.30, 0.13)


def half(M, name, skin, flesh):
    """Half an apple, its cut side to us (-y). The flesh takes a colour. Origin in the middle."""
    P = [(0.0, -0.66), (0.16, -0.74), (0.34, -0.74), (0.62, -0.50), (0.80, -0.08), (0.82, 0.22), (0.70, 0.52), (0.44, 0.66), (0.18, 0.62), (0.0, 0.48)]
    B = []
    for k in range(len(P) - 1):                                 # a round outline from the few points
        p0, p1, p2, p3 = P[max(0, k - 1)], P[k], P[k + 1], P[min(len(P) - 1, k + 2)]
        for j in range(6):
            u = j / 6
            B.append(tuple(0.5 * (2 * p1[i] + (p2[i] - p0[i]) * u + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * u * u + (3 * p1[i] - p0[i] - 3 * p2[i] + p3[i]) * u ** 3) for i in (0, 1)))
    B.append(P[-1])
    n, m = 40, len(B)
    vs, fs = [], []
    for i in range(n + 1):
        a = PI * i / n
        vs += [(max(0.0, r) * math.cos(a), max(0.0, r) * math.sin(a), z) for r, z in B]
    for i in range(n):
        for j in range(m - 1):
            fs.append((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1))
    sk = mesh("h0", vs, fs, skin)
    out = [(r, z) for r, z in B] + [(-r, z) for r, z in B[::-1][1:-1]]
    fl = prism("h1", [(x * 0.965, z * 0.965) for x, z in out][::-1], 0.05, flesh, (0, 0.012, 0), 0.0)
    q = []
    for sx in (-1, 1):
        c = blob("h2", (sx * 0.115, -0.018, -0.06), (0.10, 0.012, 0.19), mat("core", (0.90, 0.80, 0.52), 0.8), 24)
        s = blob("h3", (sx * 0.115, -0.030, -0.07), (0.045, 0.022, 0.095), mat("seed", (0.26, 0.14, 0.08), 0.35), 18)
        c.rotation_euler = s.rotation_euler = (0, sx * 0.25, 0)
        q += [c, s]
    q += [tube("h4", bez([(0, 0.05, 0.46), (0.02, 0.05, 0.66), (0.07, 0.05, 0.86)], 10), 0.034, mat("stem", (0.42, 0.26, 0.14), 0.8), taper=[1 - 0.02 * k for k in range(11)])]
    lf = blob("h5", (0.24, 0.05, 0.80), (0.19, 0.03, 0.085), mat("leafa", (0.27, 0.50, 0.22)), 20)
    lf.rotation_euler = (0, -0.45, 0)
    return join(name, [sk, fl, lf] + q), fl


def lemon(M, name):
    y = mat("lem", (0.98, 0.84, 0.20), 0.4)
    q = [lathe("l0", [(0.0, 0.0), (0.30, 0.0), (0.34, 0.06), (0.30, 0.24), (0.16, 0.38), (0.05, 0.43), (0.04, 0.49), (0.0, 0.50)], y, seg=40), lathe("l1", [(0.0, -0.012), (0.27, -0.012), (0.27, 0.0), (0.0, 0.0)], mat("lemi", (1.0, 0.95, 0.62), 0.4), seg=40)]
    for k in range(8):
        q.append(prism("l2", [(0.035, 0.0), (0.235, -0.075), (0.250, 0.0), (0.235, 0.075)], 0.012, mat("lemj", (0.99, 0.88, 0.36), 0.2), bevel=0.0))
        q[-1].matrix_basis = T((0, 0, -0.016)) @ R(k * PI / 4, 4, "Z") @ R(PI / 2, 4, "X")
    return merge(name, q)


def build(st):
    M = st.M
    O = {}
    red = mat("apr", (0.84, 0.16, 0.14), 0.25)
    O["fm"] = fm = tint("flesh")
    st.set("corta", 5.8, 4.4, (0.74, 0.58, 0.42), (0.44, 0.66, 0.60))
    lathe("bd", [(0.0, 0.0), (1.22, 0.0), (1.28, 0.05), (1.22, 0.11), (0.0, 0.11)], mat("board", (0.80, 0.58, 0.36), 0.7), (-0.25, 0.15, 0.03), 64)
    O["a1"], O["f1"] = half(M, "a1", red, fm)
    O["you"] = Boneco(M, you=True, s=1.05)
    from_clock = [lathe("k0", [(0, 0), (0.33, 0), (0.33, 0.05), (0, 0.05)], M["white"], seg=48), ring("k1", (0, 0, 0.03), 0.34, 0.040, M["accent"], seg=48)] + [box("k2", (0.26 * math.sin(k * PI / 6), 0.26 * math.cos(k * PI / 6), 0.055), (0.022, 0.05, 0.01), M["dark"], 0.0) for k in range(12)]
    for o in from_clock[2:]:
        o.rotation_euler = (0, 0, -math.atan2(o.location.x, o.location.y))
    O["clk"] = join("clk", from_clock)
    O["clh"] = join("clh", [box("k3", (0, 0.11, 0.065), (0.030, 0.24, 0.012), M["dark"], 0.003)])
    # ---- the little rooms inside
    st.set("celula", 5.8, 4.4, (0.80, 0.70, 0.52), (0.76, 0.30, 0.26))
    O["cw"], O["ce"], O["pp"], O["en"] = [], [], [], []
    w0, w1 = mat("cellw", (0.96, 0.90, 0.66), 0.7), tint("cellin")
    O["w1"] = w1
    for j in range(4):
        for i in range(4):
            x, z = -1.17 + 0.70 * i + (0.18 if j % 2 else -0.0), 0.44 + 0.70 * j
            out = [(0.33 * math.cos(a) * (1 + 0.06 * math.cos(6 * a)), 0.33 * math.sin(a) * (1 + 0.06 * math.cos(6 * a))) for a in [2 * PI * k / 30 for k in range(30)]]
            wl = tube("cw", [(px, 0, pz) for px, pz in out], 0.036, w0, closed=True)
            inn = prism("ci", out, 0.10, w1, bevel=0.0)
            for o in (wl, inn):
                o.location = (x, 0.12 if o is inn else 0.05, z)
            O["cw"].append((wl, V((x, 0.05, z))))
            O["ce"].append((inn, V((x, 0.12, z))))
            O["pp"].append((ball("pp", (0, 0, 0), 0.085, mat("poly", (0.64, 0.40, 0.82), 0.35), 18), V((x - 0.11, -0.02, z + 0.06)), V((x, 0, z))))
            O["en"].append((ball("en", (0, 0, 0), 0.085, mat("enz", (0.98, 0.76, 0.18), 0.35), 18), V((x + 0.11, -0.02, z - 0.06)), V((x, 0, z))))
    O["ox"] = [ball("ox", (0, 0, 0), 0.055, mat("oxy", (0.50, 0.80, 0.98), 0.3), 14) for _ in range(34)]
    O["kn"] = join("kn", [prism("n0", [(0.0, -1.7), (0.0, 1.0), (0.26, 1.0), (0.26, -1.3)], 0.030, mat("blade", (0.90, 0.92, 0.95), 0.15), bevel=0.006), box("n1", (0.13, 0, 1.45), (0.24, 0.12, 0.9), M["dark"], 0.04)])
    # ---- with and without lemon
    st.set("limao", 6.0, 4.6, (0.62, 0.72, 0.62), (0.96, 0.80, 0.46))
    O["a2"], O["f2"] = half(M, "a2", red, fm)
    O["a3"], O["f3"] = half(M, "a3", red, fm)
    O["lem"] = lemon(M, "lem")
    O["dp"] = [blob("dp", (0, 0, 0), (0.038, 0.038, 0.056), mat("juice", (1.0, 0.92, 0.42), 0.15), 14) for _ in range(9)]
    O["ck2"], O["ch2"] = (merge("ckm", [lathe("k0", [(0, 0), (0.33, 0), (0.33, 0.05), (0, 0.05)], M["white"], seg=48), ring("k1", (0, 0, 0.03), 0.34, 0.040, M["accent"], seg=48)])), box("k3", (0, 0, 0), (0.030, 0.24, 0.012), M["dark"], 0.003)
    # ---- would you eat it?
    st.set("come", 5.8, 4.4, (0.74, 0.58, 0.42), (0.40, 0.56, 0.68))
    O["a4"], O["f4"] = half(M, "a4", red, fm)
    O["y4"] = Boneco(M, you=True, s=1.75)
    return O


def tone(o, k):
    c = tuple(lerp(a, b, k) for a, b in zip(FRESH, BROWN))
    o.color = (*c, 1)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "corta":
        k = smooth((t - T_BROWN) / 3.0)
        put(O["a1"], (-0.28, -0.05, 0.98 + 0.02 * S(t * 2)), (0.0, 0.03 * S(t * 1.6), 0.10 * S(t * 0.9)), 1.12)
        tone(O["f1"], 0.92 * k)
        O["you"].set((1.08, -0.62, 0.03), -0.55, armL=(0.3, 0.2), armR=(1.8, 0.1) if t < 4 else (2.4, 0.3), look=(-0.28, 0.12), mouth="smile" if k < 0.35 else "o" if k < 0.9 else "sad", brow=0.2 if k < 0.35 else 1.0, t=t, arrow=t < 1.8)
        an = 0.4 + 5.0 * max(0.0, t - T_BROWN) if t < T_BROWN + 3.0 else 0.4 + 15.0
        put(O["clk"], (1.02, 0.70, 2.25), (PI / 2, 0, 0), 0.95)
        O["clh"].matrix_basis = T((1.02, 0.70, 2.25)) @ R(PI / 2, 4, "X") @ R(-an, 4, "Z") @ cena.Matrix.Scale(0.95, 4)
        return {"pts": {"a": (-0.28, -0.9, 0.42)}, "min": int(30 * k), "k": k}
    if w == "celula":
        a, b, c, d = t - T_IN, t - T_CUT, t - T_AIR, t - T_MIX
        kx = 0.12
        ky = lerp(6.8, 1.76, smooth((b + 0.2) / 0.75)) + 5.2 * smooth((b - 1.2) / 0.6)     # out of the picture at first; the tip stops on the table
        put(O["kn"], (kx - 0.02, -0.42, ky), (0, 0.0, 0), 1.0)
        op = smooth((b - 0.25) / 0.5)
        for (o, h), (q, h2), (p, hp, cc), (e, he, _) in zip(O["cw"], O["ce"], O["pp"], O["en"]):
            near = math.exp(-((cc.x - kx) / 0.62) ** 2)
            sx = 1 if cc.x > kx else -1
            sh = V((sx * 0.15 * op, 0, 0))
            rt = sx * 0.18 * near * op
            ps = pop(a, 0.03 * (cc.x + 1.2) * 3 + 0.1 * cc.z, 0.3)
            put(o, h + sh, (0, rt, 0), ps)
            put(q, h2 + sh, (0, rt, 0), ps)
            mix_ = smooth((d - 0.35 * abs(cc.x - kx)) / 1.6)
            q.color = (*tuple(lerp(u, v, mix_) for u, v in zip((1.0, 0.96, 0.80), (0.50, 0.29, 0.13))), 1)
            jn = smooth((b - 0.5) / 0.7)
            sp = 0.05
            for (o2, h3, s1) in ((p, hp, 0.0), (e, he, 1.7)):
                wv = V((sp * S(t * 1.9 + s1 + cc.x * 3), 0, sp * C(t * 1.6 + s1 + cc.z * 3)))
                tgt = lerp(1.0, 0.35, jn)
                put(o2, cc + (h3 - cc) * tgt + sh + wv * (1 - 0.4 * jn) + V((0, -0.02, 0)), None, ps * (1 - 0.75 * mix_))
        for i, o in enumerate(O["ox"]):
            _, h, cc = O["pp"][i % 16]
            u = smooth((c - 0.05 * i) / 1.3)
            st_ = V((kx + 0.35 * S(i * 2.3), -1.3, 3.9 + 0.3 * (i % 5)))
            md = V((kx, -0.35, cc.z + 0.3))
            tg = cc + V((0.15 * (1 if cc.x > kx else -1) + 0.12 * S(i * 1.7), -0.06, 0.12 * C(i * 2.1)))
            p = st_.lerp(md, u).lerp(md.lerp(tg, u), u)
            put(o, p, None, min(1.0, 6 * u) * (1 - smooth((d - 1.0) / 1.2)))
        return {"pts": {"p": (-0.95, -0.6, 3.05), "o": (0.72, -0.9, 3.05)}, "b": b, "c": c, "d": d}
    if w == "limao":
        a, b, d = t - T_LEMON, t - T_DRIP, t - T_WAIT
        k = smooth(d / 4.2)
        put(O["a2"], (-0.80, 0.1, 0.728), (0, 0, 0.08), 0.92)
        put(O["a3"], (0.80, 0.1, 0.728), (0, 0, -0.08), 0.92)
        tone(O["f2"], 0.92 * k), tone(O["f3"], 0.10 * k)
        sq = 0.10 * abs(S(t * 5)) * (0 < b < 2.6)
        up = smooth((d + 0.2) / 0.5)
        put(O["lem"], (0.80, -0.25, 2.12 + 3.4 * up), (0.15, 0.10 * S(t * 3), 0), (pop(a, 0.2, 0.35) * (1 - sq), pop(a, 0.2, 0.35) * (1 + 0.4 * sq), pop(a, 0.2, 0.35)))
        for i, o in enumerate(O["dp"]):
            u = (b * 1.5 - i / 9 * 1.0) % 1
            on = 0 < b - i / 14 and b < 2.9
            put(o, (0.80 + 0.17 * S(i * 2.3), -0.30, lerp(2.05, 1.15 - 0.3 * abs(S(i * 1.7)), u * u)), None, 1.15 if on else 0.0)
        cl = V((0.0, 0.75, 2.62))
        s = 0.80 * pop(d, 0.0, 0.3)
        put(O["ck2"], cl, (PI / 2, 0, 0), s)
        O["ch2"].matrix_basis = T(cl) @ R(PI / 2, 4, "X") @ R(-(0.4 + 4.2 * min(4.2, max(0.0, d))), 4, "Z") @ T((0, 0.10 * 0.8, 0.055)) @ cena.Matrix.Scale(max(1e-4, s), 4)
        return {"pts": {"a": (-0.80, -0.80, 0.06), "b": (0.80, -0.80, 0.06)}, "d": d, "min": int(30 * k), "b": b}
    if w == "come":
        a = t - T_ASK
        tone(O["f4"], 0.85)
        Y = O["y4"].set((-0.18, 0.20, 0.03), 0.10, armL=(1.55 + 0.30 * S(t * 3.0), -0.05), armR=(0.3 + 0.07 * S(t * 1.5), 0.2), look=(0.26 + 0.17 * S(t * 1.5), -0.07 + 0.11 * S(t * 3.0)), mouth="flat" if (a % 2.4) < 1.5 else "o", brow=0.7, gaze=(0.6, 0), tilt=0.10 * S(t * 1.4), t=t, arrow=False)
        h = Y.hand(1).translation
        put(O["a4"], (h.x + 0.22, h.y - 0.30, h.z + 0.18), (0, 0.10 * S(t * 1.4), -0.10), 0.62)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "corta":
        return ("ACABOU DE CORTAR", None, CREAM, INK, 56) if row["min"] < 1 else (f"{row['min']} MINUTOS", "TEMPO ACELERADO", RED if row["min"] > 24 else CREAM, CREAM if row["min"] > 24 else INK)
    if w == "celula":
        return ("TUDO SEPARADINHO", None, TEAL, CREAM, 56) if row["b"] < 0.3 else ("A FACA ABRIU TUDO", None, RED, CREAM, 56) if row["c"] < 0 else ("O AR ENTROU", None, CREAM, INK) if row["d"] < 0.6 else ("FICOU MARROM", None, GOLD, INK)
    if w == "limao":
        return ("GOTAS DE LIMÃO", None, GOLD, INK) if row["d"] < 0 else (f"{row['min']} MINUTOS", "TEMPO ACELERADO", CREAM, INK)
    return ("VOCÊ COME ASSIM?", None, GOLD, INK)


EP = dict(
    end=END, title=("POR QUE A MAÇÃ", "FICA MARROM?"), counter=counter, fstop=3.2,
    shots=[(0, "corta", (0.10, 0, 1.28), 5.6, -5, 8), (T_IN, "corta", (0.12, 0, 1.28), 5.4, 4, 8), (T_IN, "celula", (0, 0, 1.55), 5.2, -3, 4, "cut"), (T_AIR, "celula", (0, 0, 1.60), 5.5, 3, 4), (T_LEMON, "celula", (0, 0, 1.55), 5.1, -2, 4),
           (T_LEMON, "limao", (0, 0, 1.44), 6.2, -4, 7, "cut"), (T_ASK, "limao", (0, 0, 1.44), 6.0, 4, 7), (T_ASK, "come", (0.05, 0, 1.42), 5.0, -4, 6, "cut"), (T_CARD - 0.1, "come", (0.05, 0, 1.42), 4.7, 4, 6), (T_CARD + 1.2, "come", (0.05, 0, 0.92), 8.0, 4, 6)],
    caps=[(0.0, "CORTOU, VIROU AS COSTAS…"), (T_BROWN + 1.4, "E ELA JÁ ESTÁ ASSIM!", GOLD, INK), (T_IN, "DENTRO DELA TEM SALINHAS"), (T_IN + 1.6, "CADA COISA NO SEU CANTO"), (T_CUT, "A FACA RASGA AS PAREDES", RED, CREAM), (T_AIR, "E O AR ENTRA PELO CORTE"), (T_MIX, "QUANDO TUDO SE ENCONTRA…"), (T_MIX + 1.8, "APARECE O MARROM", GOLD, INK), (T_LEMON, "QUER SEGURAR ISSO?"), (T_DRIP, "PINGUE LIMÃO", GOLD, INK), (T_WAIT, "AGORA É SÓ ESPERAR"), (T_WAIT + 3.2, "OLHA A DIFERENÇA!", GOLD, INK), (T_ASK, "E A PERGUNTA QUE IMPORTA"), (T_ASK + 2.2, "COME OU JOGA FORA?", GOLD, INK)],
    tags=[(T_AIR + 0.3, T_MIX + 1.0, "o", "AR", TEAL, CREAM, 0, 38), (T_LEMON + 0.4, T_ASK, "a", "SEM", CREAM, INK, 0, 34), (T_LEMON + 0.6, T_ASK, "b", "COM LIMÃO", GOLD, INK, 0, 30)],
    card=(T_CARD, [(RED, "O CORTE ABRE TUDO", "o que era separado se mistura"), (TEAL, "O AR ENTRA", "e a cor muda rapidinho"), (GOLD, "LIMÃO SEGURA", "o ácido atrasa o marrom")], "PRÓXIMO: POR QUE A SEMANA TEM 7 DIAS?"),
    cues=[(0.1, "clonk.wav", 0.4), *[(T_BROWN + 0.25 * i, "clink.wav", 0.18) for i in range(12)], (T_BROWN + 1.4, "slide-down.wav", 0.35), (T_IN, "boing.wav", 0.3), (T_CUT, "zip-up.wav", 0.45), (T_CUT + 0.3, "splash.wav", 0.3), (T_AIR, "wind_mighty.wav", 0.18), *[(T_AIR + 0.5 + 0.2 * i, "drip.wav", 0.22) for i in range(8)], (T_MIX + 1.8, "ding.wav", 0.35), (T_LEMON + 0.2, "boing.wav", 0.35), (T_DRIP, "squeak.wav", 0.35), *[(T_DRIP + 0.4 + 0.22 * i, "drip.wav", 0.35) for i in range(10)], *[(T_WAIT + 0.25 * i, "clink.wav", 0.16) for i in range(16)], (T_WAIT + 3.2, "sparkle.wav", 0.45), (T_ASK, "puff.wav", 0.25), (T_ASK + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP130: "Por que o bumerangue volta?" (the wing on top is faster). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_SPIN, T_TOP, T_BOT, T_PIAO, T_TURN, T_ISS, T_OLD, T_ASK, T_CARD = 3.8, 7.6, 10.4, 12.8, 16.2, 20.2, 24.4, 29.0, 33.0, 36.8


def boom(M, name="bm", s=1.0, col=(0.80, 0.48, 0.24)):
    """A returning boomerang, flat in the x-z plane, its middle at the origin."""
    w, a = mat("boomw", col, 0.45), mat("booma", (0.98, 0.93, 0.82), 0.5)
    q = []
    for sd in (-1, 1):
        an = sd * math.radians(54)
        P = []
        for k in range(13):
            u = k / 12
            P.append((0.72 * u, 0.115 - 0.02 * u))
        P += [(0.76, 0.05), (0.76, -0.05)] + [(0.72 * u, -0.115 + 0.02 * u) for u in [1 - k / 12 for k in range(13)]]
        c, s_ = math.cos(PI / 2 + an), math.sin(PI / 2 + an)
        q.append(prism(name + "a", [((x * c - z * s_) * s, (x * s_ + z * c) * s) for x, z in P], 0.055 * s, w, (0, 0, 0), 0.02 * s))
        for r in (0.50, 0.58):
            q.append(box(name + "s", (r * c * s, -0.030 * s, r * s_ * s), (0.045 * s, 0.012 * s, 0.185 * s), a, 0.003))
            q[-1].rotation_euler = (0, -(PI / 2 + an), 0)
    q.append(cyl(name + "m", (0, 0, 0), 0.128 * s, 0.056 * s, w, 32, (PI / 2, 0, 0)))
    e = empty(name)
    m = merge(name + "g", q)
    m.location = (0, 0, -0.22 * s)
    m.parent = e
    return e


def build(st):
    M = st.M
    O = {}
    gr = [mat("hill%d" % i, c, 0.9) for i, c in enumerate(((0.42, 0.62, 0.32), (0.52, 0.70, 0.36)))]
    # ---- a field
    st.set("campo", 6.4, 5.2, (0.56, 0.72, 0.38), (0.56, 0.78, 0.92))
    for i, (x, r) in enumerate(((-2.0, 1.3), (0.2, 1.7), (2.1, 1.2))):
        blob("hl", (x, 2.3, 0), (r, 0.5, 0.62), gr[i % 2], 32)
    O["b"] = boom(M, "ba", 0.62)
    O["you"] = Boneco(M, you=True, s=1.05)
    O["tr"] = [ball("tr", (0, 0, 0), 0.030, M["white"], 8) for _ in range(56)]
    # ---- the two wings, near
    st.set("asas", 5.8, 4.8, (0.84, 0.74, 0.58), (0.28, 0.44, 0.52))
    O["b2"] = boom(M, "bb", 1.35)
    am = dict(r=mat("arrr", (0.92, 0.30, 0.22), 0.4), t=mat("arrt", (0.22, 0.62, 0.60), 0.4))
    ar = lambda n, L, c: merge(n, [box("a0", (0, 0, 0), (L, 0.09, 0.15), am[c], 0.03), prism("a1", [(L / 2 - 0.02, 0.22), (L / 2 + 0.32, 0), (L / 2 - 0.02, -0.22)], 0.09, am[c], (0, 0, 0), 0.015)])    # noqa: E731
    O["up"], O["dn"] = ar("up", 1.35, "r"), ar("dn", 0.42, "t")
    O["fly"] = ar("fl", 0.60, "t")
    O["win"] = [tube("wi", [(0.05 * k, 0, 0) for k in range(9)], 0.018, M["white"]) for _ in range(12)]
    # ---- a spinning top
    st.set("piao", 5.8, 4.8, (0.80, 0.62, 0.42), (0.36, 0.48, 0.42))
    O["top"] = join("top", [lathe("t0", [(0.0, 0.0), (0.05, 0.10), (0.16, 0.22), (0.44, 0.55), (0.56, 0.86), (0.50, 1.06), (0.24, 1.16), (0.0, 1.18)], mat("topm", (0.90, 0.34, 0.24), 0.35), seg=48), ring("t1", (0, 0, 0.86), 0.55, 0.045, mat("topg", (0.98, 0.78, 0.26), 0.4), seg=48), ring("t1", (0, 0, 0.66), 0.485, 0.030, M["white"], seg=48), cyl("t2", (0, 0, 1.28), 0.07, 0.24, M["dark"]), *[box("t3", (0.42 * math.cos(a), 0.42 * math.sin(a), 1.045), (0.16, 0.10, 0.05), M["white"], 0.015, a) for a in (0, PI / 2, PI, 3 * PI / 2)]])
    O["fing"] = join("fg", [tube("f0", bez([(1.9, 0, 0.35), (1.1, 0, 0.20), (0.35, 0, 0.0)], 10), 0.135, M["skin"][1]), ball("f1", (0.35, 0, 0.0), 0.135, M["skin"][1], 20), blob("f2", (0.27, -0.09, 0.05), (0.07, 0.05, 0.075), M["skin"][0], 14), tube("f3", [(1.9, 0, 0.35), (1.25, 0, 0.235)], 0.20, M["accent"])])
    # ---- in space
    st.set("estacao", 5.8, 4.8, (0.66, 0.70, 0.74), (0.84, 0.86, 0.88))
    for z in (0.62, 1.52, 2.42, 3.32):
        box("pn", (0, 1.30, z), (5.2, 0.10, 0.80), mat("pnl", (0.90, 0.90, 0.88), 0.5), 0.05)
    rr = random.Random(8)
    merge("bits", [box("bt", (rr.uniform(-2.3, 2.3), 1.22, z + rr.uniform(-0.22, 0.22)), (rr.uniform(0.12, 0.40), 0.05, rr.uniform(0.06, 0.16)), [M["dark"], mat("bitb", (0.30, 0.52, 0.74), 0.4), mat("bity", (0.96, 0.76, 0.30), 0.5)][rr.randrange(3)], 0.012) for z in (0.62, 1.52, 2.42, 3.32) for _ in range(9)])
    for x in (-1.9, 1.9):
        tube("rl", [(x, 1.05, 0.3), (x, 1.05, 3.5)], 0.045, mat("rail", (0.36, 0.56, 0.80), 0.4))
    blob("wn0", (0.0, 1.20, 2.62), (0.62, 0.06, 0.62), M["dark"], 40)
    blob("wn1", (0.0, 1.165, 2.62), (0.52, 0.05, 0.52), mat("space", (0.05, 0.07, 0.16), 0.9), 40)
    merge("wst", [ball("ws", (x, 1.10, z), q, mat("wstm", (1, 1, 1), 0.5, emit=(1, 1, 1), strength=1.2), 8) for x, z, q in ((-0.34, 2.72, 0.013), (-0.20, 2.92, 0.010), (0.02, 2.98, 0.013), (0.22, 2.90, 0.009), (-0.10, 2.80, 0.008), (-0.38, 2.50, 0.010), (0.36, 2.80, 0.011))])
    land = mat("lnd", (0.42, 0.66, 0.30), 0.6, emit=(0.20, 0.34, 0.12), strength=0.4)
    merge("lands", [blob("ld", (0.12 + 0.91 * x, 1.094 + 0.030 * (x * x / 0.13 + z * z / 0.09) * 0.5, 2.46 + 0.91 * z), (a, 0.014, c), land, 20) for x, z, a, c in ((-0.12, 0.10, 0.11, 0.075), (-0.05, 0.03, 0.055, 0.06), (0.03, -0.11, 0.07, 0.10), (0.20, 0.07, 0.085, 0.055), (0.17, -0.07, 0.05, 0.04))] + [blob("lc", (0.12 + 0.91 * x, 1.085 + 0.030 * (x * x / 0.13 + z * z / 0.09) * 0.5, 2.46 + 0.91 * z), (a, 0.012, 0.018), M["white"], 14) for x, z, a in ((0.08, 0.17, 0.10), (-0.18, -0.07, 0.08), (0.12, 0.00, 0.07))])
    O["earth"] = blob("eth", (0.12, 1.12, 2.46), (0.33, 0.03, 0.275), mat("eth", (0.24, 0.52, 0.86), 0.5, emit=(0.16, 0.36, 0.66), strength=0.5), 32)
    O["as"] = Boneco(M, shirt=mat("suit", (0.22, 0.34, 0.62), 0.7), skin=0, hair=0, pants=mat("suit", (0.22, 0.34, 0.62), 0.7), s=1.35)
    O["b3"] = boom(M, "bc", 0.50, (0.80, 0.48, 0.24))
    O["pen"] = cyl("pen", (0, 0, 0), 0.03, 0.42, mat("arrr", (0.92, 0.30, 0.22), 0.4))
    # ---- the old ones
    st.set("museu", 5.8, 4.8, (0.74, 0.54, 0.36), (0.44, 0.32, 0.26))
    box("bd", (0, 0.55, 1.55), (3.1, 0.14, 2.55), mat("felt", (0.88, 0.80, 0.64), 0.9), 0.04)
    wd = [mat("wd%d" % i, c, 0.55) for i, c in enumerate(((0.44, 0.24, 0.13), (0.58, 0.34, 0.18), (0.36, 0.20, 0.12)))]
    O["old"] = []
    for i, (z, bnd, L) in enumerate(((2.42, 0.16, 1.18), (1.95, 0.10, 1.25), (1.48, 0.22, 1.12))):
        e = empty("od", (0, 0.40, z))
        o = tube("ol", bez([(-L, 0, -bnd), (-L * 0.45, 0, bnd * 0.5), (0, 0, bnd * 0.75), (L * 0.5, 0, bnd * 0.4), (L, 0, -bnd * 1.1)], 24), 0.105, wd[i], taper=[0.62 + 0.38 * math.sin(PI * min(24, max(0, k)) / 24) ** 0.6 for k in range(25)])
        o.scale = (1, 0.45, 1)
        o.parent = e
        O["old"].append(e)
    O["b4"] = boom(M, "bd4", 0.62)
    O["you2"] = Boneco(M, you=True, s=1.0)
    return O


def loopway(u):
    """The round trip over the field: out to the right, round the back, home. u 0..1"""
    a = 2 * PI * u
    w = math.cos(PI * u) ** 4                                    # both ends lie in front of the hand, clear of the head
    return V((-1.05 + 1.25 * math.sin(a * 0.5) ** 2 * 1.75 + 0.10 * math.sin(a) + 0.65 * w, 0.35 - 0.855 * math.cos(a) - 0.45 * w, 1.25 + 1.05 * math.sin(PI * u) - 0.25 * w))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "campo":
        y = t - T_ASK
        c = 3.3
        u = ((t - 0.5) % c) / c if y < 0 else ((y - 0.3) % c) / c
        fl = min(1.0, u / 0.78)
        air = u < 0.78 and (t > 0.5 if y < 0 else y > 0.3)
        P = loopway(fl)
        thr = smooth(1 - u / 0.10) if air else smooth((u - 0.80) / 0.1)
        O["you"].set((-1.05, -0.55, 0.03), lerp(0.45, 0.75, smooth((u - 0.86) / 0.12) + 1 - smooth((u - 0.44) / 0.12)), armL=(0.2, 0.2), armR=(1.5 + 1.1 * thr, 0.15 + 0.45 * thr), look=(lerp(-0.18, 0.45 - 0.9 * abs(fl - 0.3), smooth(fl / 0.08)), 0.30 * S(PI * fl)), mouth="smile" if not air or fl < 0.6 else "laugh", brow=0.5, lean=0.08 * thr, t=t, arrow=True)
        B = O["you"]
        H = B.M @ B.B @ B.A[1] @ V((0.02, 0.06, -0.36)) + V((0.20, -0.12, 0.10))              # it leaves the hand and comes back into it
        k = smooth(fl / 0.15) * (1 - smooth((fl - 0.87) / 0.13)) if air else 0.0
        put(O["b"], tuple(H.lerp(P, k)), (0.75 * S(PI * fl) * (1.0 if air else 0.0) + 0.25, 0.3 + (16 * PI * fl if air else 0.0), 0.0), 1.0)
        for i, o in enumerate(O["tr"]):
            q = i / 55
            put(o, tuple(loopway(q)), None, 1.0 if air and q < fl - 0.03 else 0.0)
        return {"pts": {"b": tuple(P + V((0, 0, 0.45)))}, "g": t - T_GUESS, "y": y}
    if w == "asas":
        a, b, c = t - T_SPIN, t - T_TOP, t - T_BOT
        ang = t * 2.6
        O["b2"].matrix_basis = T((0, 0, 1.58)) @ R(ang, 4, "Y")
        put(O["fly"], (0.0, -0.30, 0.46), None, pop(a, 0.4, 0.3) if b < 0 else 0.0)
        k = 1 + 0.05 * S(t * 9)
        put(O["up"], (-0.10, -0.35, 2.66), None, (max(1e-4, pop(b, 0.2, 0.35)) * k, 1, max(1e-4, pop(b, 0.2, 0.35))))
        put(O["dn"], (-0.05, -0.35, 0.42), None, (max(1e-4, pop(c, 0.2, 0.35)) * k, 1, max(1e-4, pop(c, 0.2, 0.35))))
        show(O["up"], b > 0.2)
        show(O["dn"], c > 0.2)
        for i, o in enumerate(O["win"]):
            q = (t * (0.9 + 0.05 * (i % 4)) + i / 12) % 1
            put(o, (1.55 - 3.1 * q, 0.30, 0.50 + 2.2 * ((i * 0.618) % 1)), None, min(1.0, 5 * q, 5 * (1 - q)))
        return {"pts": {"u": (-0.10, -0.5, 2.40), "d": (-0.05, -0.5, 0.68)}, "a": a, "b": b, "c": c}
    if w == "piao":
        a, b = t - T_PIAO, t - T_TURN
        push = smooth((a - 1.2) / 0.5) * (1 - smooth((a - 2.2) / 0.4))
        ln = 0.42 * smooth((a - 1.6) / 1.2)
        ph = 1.5 * max(0.0, a - 1.7)
        O["top"].matrix_basis = T((-0.12, 0, 0.03)) @ R(ph, 4, "Z") @ R(-ln, 4, "Y") @ R(-ph + t * 21, 4, "Z")
        put(O["fing"], (lerp(1.2, 0.08, push), -0.05, 1.42), None, 1.0 if a < 2.9 else 0.0)
        return {"pts": {"t": (0.0, -0.5, 1.95)}, "a": a, "b": b}
    if w == "estacao":
        a = t - T_ISS
        c = 2.3
        u = ((a - 0.4) % c) / c
        fl = min(1.0, u / 0.8)
        air = u < 0.8 and a > 0.4
        an = 2 * PI * fl
        P = V((-0.20 + 0.75 * (1 - C(an)) * 0.75, -0.75 + 0.62 * S(an), 1.62 + 0.30 * S(PI * fl)))
        rl = 0.10 * S(t * 0.8)
        B = O["as"].set((-0.85, -0.20, 0.62 + 0.06 * S(t * 1.2)), 0.55, roll=0.18 + rl, legs=(0.5, 0.2), armL=(0.6, 0.7), armR=(1.6 + 0.9 * (1 - min(1, u * 8)) if air else 1.7, 0.1), look=(0.35 * S(an + 0.6), 0.05), mouth="laugh" if fl > 0.7 else "smile", brow=0.6, t=t)
        h = B.hand(1).translation + V((0.08, -0.12, 0.05))
        put(O["b3"], tuple(h.lerp(P, min(1.0, 9 * fl, 9 * (1 - fl))) if air else h), (0.6 * S(PI * fl), t * 17 if air else 0.95, 0), 1.0)
        put(O["pen"], (1.05 + 0.1 * S(t * 0.5), -0.1, 0.95 + 0.15 * S(t * 0.7)), (t * 0.5, t * 0.8, 0), 1.0)
        return {"pts": {"b": (-0.80, -0.6, 2.62)}, "a": a}
    if w == "museu":
        a = t - T_OLD
        for i, e in enumerate(O["old"]):
            put(e, (0, 0.40, (2.42, 1.95, 1.48)[i]), (0, 0.02 * S(t * 2 + i), 0), pop(a, 0.15 + 0.25 * i, 0.35))
        put(O["b4"], (0.62, 0.36, 0.86), (0, 0.15 * S(t * 2.2), 0), pop(a, 2.0, 0.35))
        O["you2"].set((-0.95, -0.75, 0.03), 0.6, armL=(0.2, 0.1), armR=(1.9, 0.1), look=(0.3, 0.30), mouth="o", brow=0.8, t=t, arrow=False)
        return {"pts": {"o": (0.62, 0.1, 2.72), "r": (0.98, 0.1, 1.12)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "campo":
        if row["y"] >= 0:
            return ("VOCÊ JÁ TENTOU?", None, GOLD, INK, 58)
        return ("VAI E VOLTA SOZINHO", None, CREAM, INK, 54) if row["g"] < 0 else (["ÍMÃ?", "VENTO?"][min(1, int(row["g"] / 1.9))], None, CREAM, INK)
    if w == "asas":
        if row["b"] < 0:
            return ("2 ASAS GIRANDO EM PÉ", None, CREAM, INK, 52)
        return ("EM CIMA: MAIS RÁPIDA", None, RED, CREAM, 52) if row["c"] < 0 else ("EMBAIXO: MAIS LENTA", None, TEAL, CREAM, 52)
    if w == "piao":
        return ("IGUAL A UM PIÃO", None, CREAM, INK, 58) if row["b"] < 0 else ("NÃO CAI: FAZ A CURVA", None, GOLD, INK, 52)
    if w == "estacao":
        return ("NO ESPAÇO, 2008", "E ELE VOLTOU", GOLD, INK)
    return ("FEITOS PRA IR RETO", None, CREAM, INK, 56)


EP = dict(
    end=END, title=("POR QUE O", "BUMERANGUE VOLTA?"), counter=counter, fstop=3.4,
    shots=[(0, "campo", (0.10, 0, 1.45), 5.5, -4, 10), (T_SPIN, "campo", (0.10, 0, 1.45), 5.2, 4, 10), (T_SPIN, "asas", (0, 0, 1.62), 5.1, -5, 5, "cut"), (T_PIAO, "asas", (0, 0, 1.62), 4.8, 4, 5), (T_PIAO, "piao", (0.0, 0, 1.15), 4.4, -4, 12, "cut"), (T_ISS, "piao", (0.0, 0, 1.10), 4.0, 4, 13),
           (T_ISS, "estacao", (-0.02, 0, 1.62), 4.7, -5, 4, "cut"), (T_OLD, "estacao", (-0.02, 0, 1.62), 4.4, 4, 4), (T_OLD, "museu", (0, 0, 1.52), 4.9, -3, 6, "cut"), (T_ASK, "museu", (0, 0, 1.52), 4.6, 3, 6), (T_ASK, "campo", (0.10, 0, 1.45), 5.4, -3, 10, "cut"), (T_CARD - 0.1, "campo", (0.10, 0, 1.45), 5.2, 3, 10), (T_CARD + 1.2, "campo", (0, 0, 0.85), 7.6, 3, 9)],
    caps=[(0.0, "VOCÊ JOGA PRA FRENTE"), (1.8, "E ELE VEM BUSCAR A SUA MÃO", GOLD, INK), (T_SPIN, "ELE NÃO VOA DEITADO: VOA EM PÉ"), (T_TOP, "A ASA DE CIMA GIRA PRA FRENTE"), (T_BOT, "A DE BAIXO GIRA PRA TRÁS"), (T_BOT + 1.7, "ENTÃO O AR EMPURRA MAIS EM CIMA", RED, CREAM), (T_PIAO, "EMPURRA ALGO QUE GIRA…"), (T_PIAO + 2.2, "ELE NÃO TOMBA: ELE VAI VIRANDO", GOLD, INK), (T_TURN, "VIRANDO UM POUQUINHO SEM PARAR"), (T_TURN + 2.2, "O CAMINHO FECHA UM CÍRCULO", GOLD, INK), (T_ISS, "UM ASTRONAUTA TESTOU LÁ EM CIMA"), (T_ISS + 2.3, "SEM PESO, MAS COM AR: VOLTOU!", RED, CREAM), (T_OLD, "E SABIA? OS ANTIGOS, NA AUSTRÁLIA,"), (T_OLD + 2.0, "QUASE NUNCA VOLTAVAM", GOLD, INK), (T_ASK, "O SEU VOLTOU OU SUMIU?"), (T_ASK + 2.0, "CONTA AQUI NOS COMENTÁRIOS")],
    tags=[(T_TOP + 0.4, T_PIAO, "u", "RÁPIDA", RED, CREAM, 0, 36), (T_BOT + 0.4, T_PIAO, "d", "LENTA", TEAL, CREAM, 0, 34), (T_ISS + 0.5, T_OLD, "b", "ASTRONAUTA", CREAM, INK, 0, 30), (T_OLD + 0.6, T_ASK, "o", "DE CAÇA", CREAM, INK, 0, 30), (T_OLD + 2.2, T_ASK, "r", "O QUE VOLTA", GOLD, INK, 0, 28)],
    card=(T_CARD, [(RED, "A ASA DE CIMA É MAIS RÁPIDA", "o ar empurra mais ali"), (GOLD, "QUEM GIRA NÃO TOMBA", "vai virando até fechar o círculo"), (TEAL, "PRECISA DE AR, NÃO DE PESO", "voltou até na estação espacial")], "PRÓXIMO: POR QUE O PÉ FORMIGA?"),
    cues=[(0.5, "zip-up.wav", 0.35), (3.0, "clonk.wav", 0.35), (3.8, "zip-up.wav", 0.3), (6.3, "clonk.wav", 0.3), (T_SPIN, "power-up.wav", 0.3), (T_TOP + 0.2, "boing.wav", 0.35), (T_BOT + 0.2, "boing.wav", 0.25), (T_BOT + 1.7, "ding.wav", 0.4), (T_PIAO, "clink.wav", 0.3), (T_PIAO + 1.6, "squeak.wav", 0.3), (T_PIAO + 2.2, "boing.wav", 0.35), (T_TURN + 2.2, "sparkle.wav", 0.4), (T_ISS, "power-up.wav", 0.3), (T_ISS + 0.4, "zip-up.wav", 0.3), (T_ISS + 2.3, "ding.wav", 0.45), (T_OLD, "clonk.wav", 0.3), (T_OLD + 0.4, "clonk.wav", 0.25), (T_OLD + 0.65, "clonk.wav", 0.25), (T_OLD + 2.0, "ding.wav", 0.35), (T_ASK + 0.3, "zip-up.wav", 0.35), (T_ASK + 2.0, "ding.wav", 0.35), (T_ASK + 2.9, "clonk.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

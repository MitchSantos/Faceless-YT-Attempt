"""CuboLab EP155: "Por que o ovo endurece no calor?" (threads that knot together). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_BALL, T_OPEN, T_NET, T_BACK, T_ASK, T_CARD = 4.2, 7.8, 13.0, 19.0, 26.0, 32.4, 36.8


def pan(M, name):
    q = [lathe("p0", [(0.0, 0.0), (0.56, 0.0), (0.64, 0.16), (0.60, 0.16), (0.53, 0.035), (0.0, 0.035)], mat("panm", (0.22, 0.23, 0.27), 0.4), (0, 0, 0), 48), box("p1", (0, -0.86, 0.12), (0.12, 0.50, 0.06), mat("panh", (0.50, 0.30, 0.20), 0.6), 0.025)]
    return join(name, q)


def flame(M):
    out = [prism("f0", [(-0.09, 0), (0.09, 0), (0.11, 0.09), (0.0, 0.30), (-0.11, 0.09)], 0.10, mat("flb", (0.24, 0.56, 0.96), 0.4, emit=(0.1, 0.4, 1.0), strength=0.5), (0, 0, 0), 0.02) for _ in range(7)]
    return out


def curl(i, k, t=0.0, hot=0.0):
    """Points of one thread: k = 0 a tidy ball, k = 1 a long wavy line."""
    r = random.Random(i * 13 + 1)
    a0, b0 = r.uniform(0, 6.28), r.uniform(0, 6.28)
    out = []
    for j in range(61):
        u = j / 60
        th, ph = a0 + u * 21.0, PI * (0.12 + 0.76 * (0.5 - 0.5 * math.cos(u * PI * 3.0 + b0)))
        B = V((0.235 * math.sin(ph) * math.cos(th), 0.200 * math.sin(ph) * math.sin(th), 0.235 * math.cos(ph)))
        L = V((lerp(-0.72, 0.72, u), 0.05 * math.sin(u * 9 + a0), 0.15 * math.sin(u * 8.5 + a0 + t * 1.5) + 0.07 * math.sin(u * 19 + b0)))
        w = r.uniform(-1, 1) * 0.012 * hot
        out.append(B.lerp(L, k) + V((w, 0, w)))
    return out


LAY = [(-0.62, 0.0, 1.45, PI / 2 - 0.25), (0.0, 0.0, 1.45, PI / 2 + 0.10), (0.60, 0.0, 1.45, PI / 2 - 0.12), (0.0, 0.0, 0.92, 0.12), (0.0, 0.0, 1.32, -0.10), (0.0, 0.0, 1.72, 0.08), (0.0, 0.0, 2.10, -0.06)]


def crossings():
    """Where each of the three standing threads meets each of the four lying ones in the finished net, from the bottom up."""
    lines = [[V(l[:3]) + R(-l[3], 4, "Y") @ V((v.x * 1.30, v.y, v.z * 0.55)) for v in curl(i, 1.0)] for i, l in enumerate(LAY)]
    out = []
    for h in lines[3:]:
        for u in lines[:3]:
            p, q = min(((a, b) for a in u for b in h), key=lambda e: (e[0].x - e[1].x) ** 2 + (e[0].z - e[1].z) ** 2)
            out.append(((p.x + q.x) / 2, (p.z + q.z) / 2))
    return out


def build(st):
    M = st.M
    O = {}
    # ---- the stove
    st.set("fogao", 5.8, 4.6, (0.84, 0.84, 0.82), (0.96, 0.78, 0.50))
    box("sv", (0, -0.10, 0.20), (2.70, 1.70, 0.36), mat("stv", (0.93, 0.93, 0.92), 0.35), 0.06)
    O["fl"] = []
    for x in (-0.66, 0.66):
        cyl("bn", (x, 0.0, 0.42), 0.30, 0.06, M["dark"], 34)
        for k, o in enumerate(flame(M)):
            a = 2 * PI * k / 7
            O["fl"].append((o, (x + 0.26 * math.cos(a), 0.26 * math.sin(a), 0.42)))
    for i in range(4):
        cyl("kn", (-0.9 + 0.6 * i, -0.97, 0.24), 0.075, 0.06, M["dark"], 22, (PI / 2, 0, 0))
    O["pn"] = [pan(M, "pan%d" % i) for i in range(2)]
    for o, x in zip(O["pn"], (-0.66, 0.66)):
        o.location = (x, 0.0, 0.66)
    O["butter"] = box("btr", (0, 0, 0), (0.34, 0.24, 0.16), mat("butm", (1.0, 0.84, 0.36), 0.35), 0.03)
    O["pool"] = cyl("pool", (0, 0, 0), 0.46, 0.012, mat("butp", (1.0, 0.80, 0.26), 0.15), 44)
    O["clear"] = blob("eg0", (0, 0, 0), (0.42, 0.38, 0.030), glass("eggc", (0.98, 0.94, 0.80), 0.35), 40)
    O["white"] = join("eg1", [blob("e", (0, 0, 0), (0.40, 0.36, 0.045), M["white"], 40), blob("e", (0.24, 0.16, 0), (0.18, 0.17, 0.040), M["white"], 28), blob("e", (-0.27, -0.08, 0), (0.17, 0.18, 0.040), M["white"], 28)])
    O["yolk"] = blob("yk", (0, 0, 0), (0.155, 0.155, 0.105), mat("yolk", (1.0, 0.66, 0.10), 0.3), 32)
    O["you"] = Boneco(M, you=True, s=1.0)
    # ---- the balls of thread
    st.set("novelos", 5.8, 4.6, (0.80, 0.70, 0.56), (0.34, 0.56, 0.62))
    cols = [(0.92, 0.36, 0.30), (0.96, 0.92, 0.84), (0.98, 0.72, 0.22), (0.36, 0.62, 0.86), (0.60, 0.44, 0.76), (0.40, 0.70, 0.46), (0.96, 0.56, 0.62)]
    O["th"] = [tube("th", [(0, 0, 0)] * 61, 0.040, mat("yarn%d" % i, c, 0.8)) for i, c in enumerate(cols)]
    O["wt"] = [ball("wt", (0, 0, 0), 0.050, mat("wdr", (0.60, 0.84, 0.98), 0.2), 14) for _ in range(26)]
    O["f2"] = flame(M)
    # ---- the net
    O["kn"] = [ball("kt", (0, 0, 0), 0.070, mat("knot", (0.92, 0.24, 0.20), 0.4, emit=(1, 0.1, 0.05), strength=0.2), 18) for _ in range(12)]
    O["xz"] = crossings()
    # ---- cooling down
    st.set("geladeira", 5.8, 4.6, (0.84, 0.84, 0.82), (0.62, 0.80, 0.90))
    fr = mat("frg", (0.90, 0.93, 0.95), 0.35)
    join("frd", [box("r0", (0, 0.86, 1.36), (2.42, 0.10, 2.66), mat("frin", (0.80, 0.90, 0.96), 0.5), 0.02), box("r1", (-1.17, 0.45, 1.36), (0.12, 0.90, 2.66), fr, 0.03), box("r2", (1.17, 0.45, 1.36), (0.12, 0.90, 2.66), fr, 0.03), box("r3", (0, 0.44, 2.66), (2.50, 0.98, 0.13), fr, 0.03), box("r4", (0, 0.44, 0.08), (2.50, 0.98, 0.13), fr, 0.03), box("r5", (0, 0.42, 1.02), (2.24, 0.80, 0.05), glass("shf", (0.70, 0.88, 0.96), 0.45), 0.01)])
    O["dish"] = [cyl("ds", (x, 0.20, 1.075), 0.47, 0.04, mat("dsh", (0.36, 0.56, 0.72), 0.4), 44) for x in (-0.55, 0.55)]
    O["b2"] = box("btr2", (0, 0, 0), (0.34, 0.24, 0.16), mat("butm", (1.0, 0.84, 0.36), 0.35), 0.03)
    O["p2"] = cyl("pool2", (0, 0, 0), 0.40, 0.012, mat("butp", (1.0, 0.80, 0.26), 0.15), 44)
    O["e2"] = join("eg2", [blob("e", (0, 0, 0), (0.36, 0.33, 0.045), M["white"], 40), blob("e", (0.20, 0.14, 0), (0.16, 0.15, 0.040), M["white"], 28), blob("yk", (0, 0, 0.05), (0.15, 0.15, 0.10), mat("yolk", (1.0, 0.66, 0.10), 0.3), 32)])
    O["ic"] = [ball("sn", (0, 0, 0), 0.028, M["white"], 10) for _ in range(20)]
    # ---- soft or hard
    st.set("prato", 5.8, 4.6, (0.80, 0.62, 0.42), (0.90, 0.56, 0.42))
    O["half"] = []
    for x, hard in ((-0.62, False), (0.62, True)):
        cy = cyl("pt", (0, 0, 0.06), 0.56, 0.06, M["white"], 48)
        ring("ptr", (0, 0, 0.03), 0.54, 0.030, mat("ptb", (0.26, 0.50, 0.70), 0.4), (0, 0, 0), 48).parent = cy
        e = join("hf", [blob("w", (0, 0, 0), (0.36, 0.20, 0.47), M["white"], 40), blob("y", (0, -0.150, -0.06), (0.215, 0.090, 0.215), mat("yh" if hard else "ys", (0.98, 0.80, 0.36) if hard else (1.0, 0.56, 0.06), 0.7 if hard else 0.12), 34)])
        cy.location = (x, -0.10, 0.061)
        e.matrix_basis = T((x, -0.05, 0.556)) @ R(-0.12, 4, "X")
        O["half"].append(e)
    O["drip"] = join("dr", [tube("dr", [(-0.62, -0.262, 0.456), (-0.60, -0.285, 0.316), (-0.60, -0.270, 0.17), (-0.59, -0.33, 0.115)], 0.050, mat("ys", (1.0, 0.56, 0.06), 0.12), taper=[1.3, 1.0, 0.9, 1.4]), blob("dq", (-0.59, -0.335, 0.105), (0.115, 0.080, 0.022), mat("ys", (1.0, 0.56, 0.06), 0.12), 28)])
    O["y2"] = Boneco(M, you=True, s=1.0)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "fogao":
        k = smooth((t - 0.8) / 3.0)
        for i, (o, p) in enumerate(O["fl"]):
            put(o, p, None, (1.0, 1.0, 0.75 + 0.25 * S(t * 14 + i * 1.7)))
        put(O["butter"], (-0.66 + 0.10 * S(t * 1.5), 0.0, 0.70 + 0.085 * (1 - k)), (0, 0, 0.3 + 0.2 * t), (max(1e-3, 1 - 0.95 * k) ** 0.5, max(1e-3, 1 - 0.95 * k) ** 0.5, max(1e-3, 1 - k)))
        put(O["pool"], (-0.66, 0.0, 0.705), None, (0.25 + 0.75 * k, 0.25 + 0.75 * k, 1))
        put(O["clear"], (0.66, 0.0, 0.715), None, (1, 1, 1) if k < 0.98 else 0.0)
        put(O["white"], (0.66, 0.0, 0.712), None, (max(1e-3, k), max(1e-3, k), 1.0))
        put(O["yolk"], (0.66, 0.02, 0.76 + 0.004 * S(t * 7)), None, 1.0)
        O["you"].set((0.0, 1.05, 0.03), 0.0, look=(0.45 * S(t * 1.6), -0.12), mouth="o" if t < T_GUESS else "flat", brow=0.8, armR=(1.9, 0.3) if t > T_GUESS else (0.2, 0.1), armL=(0.2, 0.1), t=t, arrow=True)
        return {"pts": {"b": (-0.66, -0.9, 0.98), "e": (0.66, -0.9, 0.98)}, "g": t - T_GUESS}
    if w == "novelos":
        a, b, n = t - T_BALL, t - T_OPEN, t - T_NET
        k = smooth((b - 0.8) / 2.6) if b > 0 else 0.0
        net = smooth((n - 0.2) / 1.6) if n > 0 else 0.0
        hot = smooth((b - 0.2) / 0.6) if b > 0 else 0.0
        home = [(-0.72, 0.0, 1.92), (0.70, 0.1, 1.98), (0.0, 0.05, 1.48), (-0.74, 0.05, 1.02), (0.76, 0.0, 1.06), (0.02, 0.1, 0.62), (0.02, -0.05, 2.30)]
        # in the net the threads lie across each other like a mat
        lay = LAY
        for i, o in enumerate(O["th"]):
            h = V(home[i]) + V((0.06 * S(t * 0.9 + i * 2), 0, 0.06 * C(t * 1.1 + i))) * (1 - net)
            q = curl(i, k, t * (1 - net), hot * (1 - net))
            L = lay[i]
            c = V(L[:3])
            sc = 1.0 + 0.30 * net
            P = []
            rr = R(lerp(0.9 * S(i * 2.3 + t * 0.35 * (1 - net)) * k, 0, net) - 0 * i, 4, "Y")
            r2 = R(-L[3], 4, "Y")
            for v in q:
                p0 = h + (rr @ v)
                p1 = c + (r2 @ V((v.x * sc, v.y + (0.05 if i < 3 else -0.05), v.z * 0.55)))
                P.append(tuple(p0.lerp(p1, net)))
            retube(o, P)
        for i, o in enumerate(O["wt"]):
            r = random.Random(i + 90)
            x, z = r.uniform(-1.05, 1.05), r.uniform(0.45, 2.45)
            m = 1 - 0.8 * net
            put(o, (x + 0.10 * m * S(t * 1.3 + i), 0.22, z + 0.10 * m * C(t * 1.1 + i * 2)), None, 1.0)
        for i, o in enumerate(O["kn"]):
            put(o, (O["xz"][i][0], -0.10, O["xz"][i][1]), None, pop(n, 1.6 + 0.12 * i, 0.25) if n > 0 else 0.0)
        for i, o in enumerate(O["f2"]):
            put(o, (-0.96 + 0.32 * i, -0.30, 0.03), None, (1.2 * hot + 1e-4, 1.0 * hot + 1e-4, (1.2 + 0.35 * S(t * 14 + i * 1.7)) * hot + 1e-4))
        return {"pts": {"p": (0.0, -0.5, 1.15), "w": (0.72, -0.4, 1.52), "k": (0.58, -0.4, 0.70)}, "a": a, "b": b, "n": n}
    if w == "geladeira":
        a = t - T_BACK
        k = smooth((a - 1.0) / 1.6)
        put(O["p2"], (-0.55, 0.20, 1.102), None, (max(1e-3, 1 - 0.6 * k), max(1e-3, 1 - 0.6 * k), 1) if k < 0.98 else 0.0)
        put(O["b2"], (-0.55, 0.18, 1.10 + 0.08 * k), (0, 0, 0.35), max(1e-3, k) * 1.25)
        put(O["e2"], (0.55, 0.18, 1.125), None, 1.0 + 0.02 * S(t * 22) * (1 if 2.6 < a < 3.4 else 0))
        for i, o in enumerate(O["ic"]):
            r = random.Random(i)
            put(o, (r.uniform(-1.0, 1.0) + 0.06 * S(t + i), 0.0, 2.55 - 2.3 * ((r.random() + 0.25 * t) % 1)), None, 1.0)
        return {"pts": {"b": (-0.55, -0.4, 0.80), "e": (0.55, -0.4, 0.80)}, "a": a, "k": k}
    if w == "prato":
        y = t - T_ASK
        O["y2"].set((0.0, 0.95, 0.03), 0.0, look=(0.5 * S(y * 2.4), -0.12), mouth="smile" if S(y * 3) < 0 else "laugh", armL=(1.3, 0.5), armR=(1.3, 0.5), t=t, arrow=True)
        return {"pts": {"a": (-0.62, -0.9, 0.02), "b": (0.62, -0.9, 0.02)}, "y": y}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "fogao":
        return ("MOLE × DURO", "O MESMO FOGO!", GOLD, INK) if row["g"] < 0 else (["O OVO SECOU?", "O OVO CONGELOU?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 60)
    if w == "novelos":
        if row["n"] > 0:
            return ("VIROU UMA REDE", None, TEAL, CREAM, 62)
        return ("OVO CRU: NOVELOS", None, CREAM, INK, 58) if row["b"] < 0 else ("ESQUENTOU: ABRIU", None, RED, CREAM, 58)
    if w == "geladeira":
        return ("ESFRIANDO…", None, CREAM, INK) if row["a"] < 2.6 else ("MANTEIGA VOLTA. OVO, NÃO", None, RED, CREAM, 48)
    return ("MOLE OU DURA?", None, GOLD, INK, 64)


EP = dict(
    end=END, title=("POR QUE O OVO", "ENDURECE NO CALOR?"), counter=counter, fstop=3.8,
    shots=[(0, "fogao", (0, 0, 1.00), 4.7, -4, 24), (T_GUESS, "fogao", (0, 0, 1.00), 4.5, 3, 22), (T_BALL, "fogao", (0, 0, 1.00), 4.4, -3, 20), (T_BALL, "novelos", (0, 0, 1.42), 4.8, -4, 4, "cut"), (T_OPEN, "novelos", (0, 0, 1.42), 4.6, 3, 4), (T_NET, "novelos", (0, 0, 1.42), 4.7, -2, 4), (T_NET + 3.4, "novelos", (0, 0, 1.45), 4.2, 2, 4), (T_BACK, "novelos", (0, 0, 1.45), 4.0, 4, 4), (T_BACK, "geladeira", (0, 0, 1.30), 4.6, -4, 8, "cut"), (T_ASK, "geladeira", (0, 0, 1.28), 4.3, 3, 10),
           (T_ASK, "prato", (0, 0, 0.92), 4.6, 4, 9, "cut"), (T_CARD - 0.1, "prato", (0, 0, 0.92), 4.5, -3, 9), (T_CARD + 1.2, "prato", (0, 0, 0.60), 7.4, -3, 9)],
    caps=[(0.0, "A MANTEIGA DERRETE"), (1.8, "E O OVO… ENDURECE!", GOLD, INK), (T_GUESS, "MESMO FOGO. POR QUÊ?"), (T_BALL, "O OVO É ÁGUA COM NOVELINHOS"), (T_BALL + 2.0, "CADA UM É UMA PROTEÍNA", GOLD, INK), (T_BALL + 3.8, "ELES NADAM SOLTOS: FICA MOLE"), (T_OPEN, "O CALOR BALANÇA TUDO", RED, CREAM), (T_OPEN + 1.6, "E OS NOVELOS DESENROLAM"), (T_OPEN + 3.8, "FIO SOLTO PRA TODO LADO…"), (T_NET, "UM SE AMARRA NO OUTRO", GOLD, INK), (T_NET + 2.0, "VIRA UMA REDE"), (T_NET + 3.8, "A ÁGUA FICA PRESA: DURINHO!", TEAL, CREAM), (T_BACK, "E SE ESFRIAR, VOLTA?"), (T_BACK + 2.6, "A MANTEIGA, SIM"), (T_BACK + 4.0, "O NÓ DO OVO NÃO DESFAZ", RED, CREAM), (T_ASK, "PERGUNTA SÉRIA:"), (T_ASK + 1.4, "GEMA MOLE OU GEMA DURA?", GOLD, INK)],
    tags=[(0.3, T_GUESS, "b", "MANTEIGA", CREAM, INK, 0, 30), (0.3, T_GUESS, "e", "OVO", GOLD, INK, 0, 30), (T_BALL + 2.0, T_OPEN, "p", "PROTEÍNA", GOLD, INK, 0, 30), (T_BALL + 0.6, T_OPEN, "w", "ÁGUA", TEAL, CREAM, 0, 30), (T_NET + 1.7, T_BACK, "k", "NÓ", RED, CREAM, 0, 34), (T_ASK + 0.3, T_CARD, "a", "MOLE", GOLD, INK, 0, 34), (T_ASK + 0.3, T_CARD, "b", "DURA", CREAM, INK, 0, 34)],
    card=(T_CARD, [(GOLD, "CRU: NOVELINHOS", "proteínas enroladas, nadando na água"), (RED, "QUENTE: DESENROLA", "os fios se soltam e dão nó"), (TEAL, "A REDE SEGURA A ÁGUA", "e o nó não desfaz mais")], "PRÓXIMO: POR QUE A LUA PARECE GIGANTE?"),
    cues=[(0.2, "fire_roar.wav", 0.12), (0.8, "splash.wav", 0.2), (1.8, "ding.wav", 0.35), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_BALL + 0.1, "puff.wav", 0.3), (T_BALL + 2.0, "ding.wav", 0.3), (T_OPEN + 0.2, "fire_roar.wav", 0.2), (T_OPEN + 1.0, "zip-up.wav", 0.35), (T_OPEN + 1.9, "zip-up.wav", 0.3), (T_NET + 0.4, "squeak.wav", 0.3), (T_NET + 1.6, "clink.wav", 0.3), (T_NET + 2.0, "clink.wav", 0.3), (T_NET + 2.4, "clink.wav", 0.3), (T_NET + 2.8, "clink.wav", 0.3), (T_NET + 3.8, "ding.wav", 0.45), (T_BACK, "wind_mighty.wav", 0.15), (T_BACK + 2.6, "ding.wav", 0.35), (T_BACK + 4.0, "clonk.wav", 0.4), (T_ASK, "squeak.wav", 0.3), (T_ASK + 1.4, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

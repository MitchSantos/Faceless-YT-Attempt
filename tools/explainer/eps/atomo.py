"""CuboLab EP70: "Quanto de você é vazio?" (the size of the nucleus inside the atom). Facts and sources: docs/explainer/SLATE3.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_CELL, T_MOL, T_ATOM, T_STAD, T_EMPTY, T_CHAIR, T_PUSH, T_CARD = 2.6, 4.8, 7.0, 10.6, 20.0, 25.4, 29.6, 36.8


def build(st):
    M = st.M
    O = {}
    r = random.Random(70)
    # ---- the hook: VOCÊ holds out a hand, the picture dives into it
    st.set("mao", 5.6, 4.2, (0.86, 0.74, 0.58), (0.20, 0.42, 0.47))
    O["you"] = Boneco(M, you=True, s=2.1)
    O["lens"] = join("lens", [ring("lr", (0, 0, 0), 0.40, 0.055, M["dark"], (PI / 2, 0, 0)), tube("lh", [(0.29, 0, -0.29), (0.72, 0, -0.72)], 0.06, M["shelf"])])
    # ---- skin cells
    st.set("celula", 6.0, 5.0, (0.90, 0.66, 0.56), (0.78, 0.44, 0.40))
    cl, nu = glass("cell", (0.98, 0.72, 0.62), 0.55), mat("nuc", (0.62, 0.30, 0.52))
    O["cells"] = []
    for i in range(5):
        for j in range(6):
            x, z = (i - 2) * 1.02 + 0.5 * (j % 2) - 0.25, 0.5 + 0.86 * j
            g = join("cell", [blob("c", (0, 0, 0), (0.50, 0.26, 0.42), cl, 24), ball("n", (r.uniform(-0.08, 0.08), -0.16, r.uniform(-0.06, 0.06)), 0.15, nu, 20)])
            O["cells"].append((g, V((x, 0, z)), r.uniform(0, 6)))
    # ---- water molecules
    st.set("molecula", 6.0, 5.0, (0.60, 0.76, 0.86), (0.16, 0.30, 0.48))
    ox, hy = mat("ox", (0.88, 0.22, 0.18), 0.3), mat("hy", (0.95, 0.94, 0.90), 0.3)
    O["mol"] = []
    for i in range(17):
        g = join("mol", [ball("o", (0, 0, 0), 0.30, ox, 24), ball("h", (0.24, 0, 0.20), 0.19, hy, 20), ball("h", (-0.24, 0, 0.20), 0.19, hy, 20)])
        O["mol"].append((g, V((-1.9 + 0.95 * (i % 5) + 0.45 * (i // 5 % 2), 0.2 * (i % 3), 0.6 + 1.15 * (i // 5))), r.uniform(0, 6)))
    # ---- one atom: a spark in the middle, shells round it
    st.set("atomo", 6.0, 5.0, (0.40, 0.42, 0.58), (0.08, 0.10, 0.22), light=0.75)
    eb = mat("el", (0.35, 0.78, 1.0), emit=(0.25, 0.70, 1.0), strength=1.6, clay=0)
    O["nuc"] = join("nuc", [ball("np", (0.09 * math.cos(k * 2.4) * (0.4 + 0.12 * k), 0.09 * math.sin(k * 2.4) * (0.4 + 0.12 * k), 0.05 * ((k % 3) - 1)), 0.075, mat("pr1", (0.93, 0.30, 0.24)) if k % 2 else mat("ne1", (0.90, 0.86, 0.78)), 16) for k in range(8)])
    line = mat("orb", (0.55, 0.62, 0.86), emit=(0.30, 0.36, 0.60), strength=0.5, clay=0)
    O["orb"] = []
    for k, (rad, tx, tz, n) in enumerate(((1.0, 1.15, 0.5, 2), (1.55, 1.2, -0.55, 3), (1.55, 1.25, 1.35, 3))):
        g = empty("orbg", (0, 0, 2.05))
        g.rotation_euler = (tx, 0, tz)
        ri = tube("or", [(rad * math.cos(2 * PI * q / 72), rad * math.sin(2 * PI * q / 72), 0) for q in range(72)], 0.009, line, closed=True)
        ri.parent = g
        es = [ball("e", (0, 0, 0), 0.075, eb, 18) for _ in range(n)]
        for e in es:
            e.parent = g
        O["orb"].append((g, rad, es, 1.5 + 0.35 * k))
    # ---- the stadium
    st.set("estadio", 8.4, 7.4, (0.70, 0.62, 0.52), (0.36, 0.58, 0.76), k=1.4)
    grass, grass2 = mat("gr", (0.30, 0.56, 0.24)), mat("gr2", (0.36, 0.63, 0.28))
    for i in range(10):
        box("pitch", (-2.02 + 0.45 * i, 0, 0.055), (0.45, 2.9, 0.06), grass if i % 2 else grass2, 0.0)
    W = M["white"]
    zz = 0.092
    for a, b in (((-2.1, -1.32), (2.1, -1.32)), ((-2.1, 1.32), (2.1, 1.32)), ((-2.1, -1.32), (-2.1, 1.32)), ((2.1, -1.32), (2.1, 1.32)), ((0, -1.32), (0, 1.32)), ((-1.45, -0.7), (-1.45, 0.7)), ((1.45, -0.7), (1.45, 0.7)), ((-2.1, -0.7), (-1.45, -0.7)), ((-2.1, 0.7), (-1.45, 0.7)), ((2.1, -0.7), (1.45, -0.7)), ((2.1, 0.7), (1.45, 0.7))):
        tube("ln", [(*a, zz), (*b, zz)], 0.014, W)
    tube("cc", [(0.42 * math.cos(2 * PI * k / 48), 0.42 * math.sin(2 * PI * k / 48), zz) for k in range(48)], 0.014, W, closed=True)
    # stands: rings of steps and people on them
    con = [mat("con1", (0.80, 0.78, 0.74)), mat("con2", (0.66, 0.66, 0.68))]

    def oval(a, k):
        n = 3.0                                                 # a rounded rectangle
        c, s = math.cos(a), math.sin(a)
        q = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
        return (2.42 + 0.23 * k) * c * q, (1.62 + 0.23 * k) * s * q
    NS = 96
    for k in range(6):
        vs, fs = [], []
        z0, z1 = 0.03, 0.22 + 0.17 * k
        for j in range(NS):
            a = 2 * PI * j / NS
            p, q = oval(a, k), oval(a, k + 1.02)
            vs += [(*p, z0), (*p, z1), (*q, z1), (*q, z0)]
        for j in range(NS):
            i, n_ = 4 * j, 4 * ((j + 1) % NS)
            fs += [(i, i + 1, n_ + 1, n_), (i + 1, i + 2, n_ + 2, n_ + 1), (i + 2, i + 3, n_ + 3, n_ + 2)]
        mesh("std", vs, fs, con[k % 2])
    cols = [mat(f"fan{i}", c) for i, c in enumerate(((0.86, 0.30, 0.24), (0.95, 0.74, 0.24), (0.28, 0.52, 0.80), (0.92, 0.90, 0.84), (0.40, 0.62, 0.32), (0.62, 0.42, 0.72)))]
    fans = [merge("fan", [box("fb", (0, 0, 0.06), (0.11, 0.09, 0.14), c, 0.015), box("fh", (0, 0, 0.19), (0.105, 0.10, 0.10), M["skin"][i % len(M["skin"])], 0.015)]) for i, c in enumerate(cols)]
    O["fans"] = []
    for k in range(6):
        for j in range(64 + 5 * k):
            a = 2 * PI * (j + 0.5 * (k % 2)) / (64 + 5 * k)
            if r.random() < 0.10:
                continue
            x, y = oval(a, k + 0.5)
            O["fans"].append((copy(fans[r.randrange(6)], (x, y, 0.22 + 0.17 * k), (0, 0, math.atan2(x, -y) + PI)), 0.22 + 0.17 * k, r.uniform(0, 6)))
    for f in fans:
        put(f, (0, 0, -50))
    O["marb"] = ball("marb", (0, 0, 0.12), 0.030, mat("marb", (0.95, 0.20, 0.14), emit=(1.0, 0.16, 0.08), strength=0.8, clay=0), 24)
    O["halo"] = ring("halo", (0, 0, 0.10), 0.16, 0.012, mat("halo", (1.0, 0.80, 0.25), emit=(1.0, 0.72, 0.15), strength=1.5, clay=0))
    O["se"] = [ball("se", (0, 0, 0), 0.075, eb, 18) for _ in range(7)]
    O["oval"] = oval
    # ---- big marble, face to face with VOCÊ
    st.set("grao", 5.6, 4.2, (0.30, 0.56, 0.24), (0.36, 0.58, 0.76))
    O["bm"] = ball("bm", (0, 0, 0), 0.17, mat("marb", (0.95, 0.20, 0.14)), 36)
    O["you2"] = Boneco(M, you=True, s=1.7)
    # ---- the chair
    st.set("cadeira", 5.6, 4.2, (0.86, 0.76, 0.60), (0.62, 0.34, 0.28))
    wd = mat("wood", (0.62, 0.40, 0.24))
    box("seat", (0, 0.05, 0.86), (1.25, 1.15, 0.13), wd, 0.03)
    box("back", (0, 0.62, 1.62), (1.25, 0.12, 1.40), wd, 0.03)
    for x in (-0.52, 0.52):
        for y in (-0.42, 0.52):
            box("leg", (x, y, 0.42), (0.12, 0.12, 0.80), wd, 0.02)
    O["you3"] = Boneco(M, you=True, s=1.75)
    # ---- two atoms push each other
    st.set("empurra", 5.6, 4.6, (0.40, 0.42, 0.58), (0.08, 0.10, 0.22), light=0.75)
    O["pair"] = []
    for k, c in enumerate(((0.20, 0.72, 0.68), (0.72, 0.46, 0.28))):
        sh = ball("sh", (0, 0, 0), 0.72, glass(f"shell{k}", c, 0.30), 40)
        n = ball("n", (0, 0, 0), 0.06, mat("pr1", (0.93, 0.30, 0.24)), 18)
        es = [ball("e", (0, 0, 0), 0.085, eb, 18) for _ in range(6)]
        O["pair"].append((sh, n, es))
    O["bolt"] = [tube("bt", [(0, 0, 0.13), (0.05, 0, 0.03), (-0.05, 0, -0.03), (0, 0, -0.13)], 0.022, mat("bolt", (1.0, 0.86, 0.35), emit=(1.0, 0.80, 0.25), strength=1.6, clay=0)) for _ in range(5)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "mao":
        end = t > T_CARD - 4
        O["you"].set((-0.35 if not end else 0, 0.1, 0.03), 0.0, armL=(0.2, 0.05), armR=(1.35, 0.25), look=(-0.12, -0.14), mouth="o" if t > 1.2 else "smile", brow=0.8, t=t, arrow=False)
        h = O["you"].hand(1).translation
        put(O["lens"], V(h) + V((0.05 + 0.5 * (1 - smooth(t / 0.6)), -0.42, 0.02)), s=1.1 + 0.25 * t)
        return {"pts": {}}
    if w == "celula":
        for g, p, q in O["cells"]:
            put(g, p + V((0.03 * S(t * 1.6 + q), 0, 0.03 * C(t * 1.4 + q))), s=1 + 0.03 * S(t * 2 + q))
        return {"pts": {}}
    if w == "molecula":
        for g, p, q in O["mol"]:
            put(g, p + V((0.12 * S(t * 2.6 + q), 0, 0.12 * C(t * 2.2 + 2 * q))), (0.3 * S(t + q), 0.9 * S(t * 1.9 + q), 0.4 * C(t * 1.3 + q)))
        return {"pts": {}}
    if w == "atomo":
        put(O["nuc"], (0, 0, 2.05), (0.4 * t, 0.9 * t, 0), 0.62 + 0.03 * S(t * 8))
        for k, (g, rad, es, sp) in enumerate(O["orb"]):
            for i, e in enumerate(es):
                a = sp * t + 2 * PI * i / len(es)
                e.location = (rad * C(a), rad * S(a), 0)
        return {"pts": {"n": (0, -0.2, 2.30)}}
    if w == "estadio":
        a = t - T_STAD
        for o, z, q in O["fans"]:
            x, y = o.location.x, o.location.y
            wv = max(0.0, S(math.atan2(y, x) - 2.6 * t)) ** 6
            o.location.z = z + 0.09 * wv
        g = 1.0 + 0.6 * S(t * 5)
        put(O["halo"], s=0.9 + 0.25 * S(t * 5))
        for i, o in enumerate(O["se"]):
            an = 1.9 * t + 2 * PI * i / 7 + 0.4 * S(t + i)
            x, y = O["oval"](an, 6.4)
            put(o, (x, y, 1.32 + 0.14 * S(t * 3 + i * 2)))
        return {"pts": {"m": (0, 0, 0.30), "e": (*O["oval"](1.9 * T_STAD + 0, 6.4), 1.5)}, "a": a}
    if w == "grao":
        O["you2"].set((-0.75, 0.1, 0.03), 0.35, armL=(0.2, 0.1), armR=(1.40, -0.12), look=(0.10, -0.12), mouth="o", brow=0.9, t=t, arrow=False)
        h = O["you2"].hand(1).translation
        put(O["bm"], V(h) + V((0.02, -0.02, 0.27)), (0, 0, t))
        return {"pts": {"m": tuple(V(h) + V((0.05, -0.2, 0.52)))}}
    if w == "cadeira":
        end = t > T_CARD - 3.2
        a = t - (T_CHAIR if not end else T_CARD - 3.2)
        fall = 0.0 if end else smooth((a - 0.0) / 0.45)
        bob = 0.05 * math.exp(-5 * max(0, a - 0.45)) * C(16 * (a - 0.45)) if a > 0.45 and not end else 0
        z = 0.585 + (0 if end else 0.75 * (1 - fall)) + bob
        gap = 0.10 * smooth((a - 0.8) / 0.6) if end else 0.0
        O["you3"].set((0, 0.0, z + gap), 0.0, sit=1.0, armL=(0.5, 0.15), armR=(0.5 + (1.7 if end and a > 1.4 else 0), 0.25), look=(0, -0.22 * (0.6 < a < 2.4)), mouth="o" if 0.6 < a < 2.8 else "smile", brow=0.8, t=t, arrow=False)
        return {"pts": {"s": (0.95, -0.7, 0.90)}, "end": end}
    if w == "empurra":
        a = t - T_PUSH
        near = 0.5 + 0.5 * S(a * 2.2 - PI / 2)
        d = lerp(1.24, 0.84, near)                              # half the distance between the two middles, never touching
        d = max(0.80, d)
        for k, (sh, n, es) in enumerate(O["pair"]):
            c = V((0, 0, 2.05 + (d if k == 0 else -d) * 1.0))
            sh.location, n.location = c, c
            for i, e in enumerate(es):
                q = 1.6 * t * (1 if k else -1) + i * PI / 3
                p = V((0.72 * C(q), 0.72 * S(q) * 0.75, 0.30 * S(q * 2 + i)))
                p.z += (0.16 if k == 0 else -0.16) * near      # pushed away from the other one
                p = p.normalized() * 0.72
                e.location = c + p
        for i, o in enumerate(O["bolt"]):
            put(o, ((i - 2) * 0.22, -0.2, 2.05), s=max(0.0, near - 0.55) / 0.45 * (1.0 + 0.4 * S(t * 30 + i)))
        return {"pts": {"a": (0, -0.75, 2.05 + d + 0.10), "b": (0, -0.75, 2.05 - d + 0.10)}, "near": near}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "mao":
        return ("SUA MÃO", None)
    if w == "celula":
        return ("CÉLULAS DA PELE", "ZOOM")
    if w == "molecula":
        return ("MOLÉCULAS", "MAIS ZOOM")
    if w == "atomo":
        return ("UM ÁTOMO", "MAIS ZOOM AINDA", GOLD, INK)
    if w == "estadio":
        return ("ÁTOMO DO TAMANHO DE UM ESTÁDIO", None, CREAM, INK, 48) if t < T_STAD + 3.4 else ("NÚCLEO: UMA BOLINHA DE GUDE", None, RED, CREAM, 50) if t < T_EMPTY else ("MAIS DE 99,9% VAZIO", None, GOLD, INK)
    if w == "grao":
        return ("O NÚCLEO, NESSA ESCALA", None, RED, CREAM)
    if w == "empurra":
        return ("OS ELÉTRONS SE EMPURRAM", None, TEAL, CREAM)
    return ("POR QUE VOCÊ NÃO ATRAVESSA?", None) if not row["end"] else ("ENCOSTOU MESMO?", None, GOLD, INK)


EP = dict(
    end=END, title=("QUANTO DE VOCÊ", "É VAZIO?"), counter=counter, fstop=2.8,
    shots=[(0, "mao", (0.1, 0, 1.55), 5.4, -5, 5), (T_CELL - 0.5, "mao", (0.32, -0.6, 1.32), 3.6, 0, 4), (T_CELL, "mao", (0.30, -0.6, 1.30), 1.4, 0, 3),
           (T_CELL, "celula", (0, 0, 2.3), 6.4, 0, 4, "cut"), (T_MOL - 0.4, "celula", (0, 0, 2.3), 4.6, 0, 4), (T_MOL, "celula", (0, 0, 2.3), 2.2, 0, 3),
           (T_MOL, "molecula", (0, 0, 2.2), 6.0, 0, 4, "cut"), (T_ATOM - 0.4, "molecula", (0, 0, 2.2), 4.2, 0, 4), (T_ATOM, "molecula", (0, 0, 2.2), 1.8, 0, 3),
           (T_ATOM, "atomo", (0, 0, 1.95), 7.6, -8, 6, "cut"), (T_STAD, "atomo", (0, 0, 1.95), 6.4, 8, 6),
           (T_STAD, "estadio", (0, 0, 0.3), 13.2, -22, 40, "cut"), (T_STAD + 3.2, "estadio", (0, 0, 0.3), 12.2, -8, 42), (T_STAD + 5.0, "estadio", (0, 0, 0.15), 2.6, -4, 38), (T_STAD + 6.4, "estadio", (0, 0, 0.15), 2.3, -2, 38),
           (T_STAD + 6.4, "grao", (0, 0, 1.45), 5.0, -4, 5, "cut"), (T_EMPTY, "grao", (0, 0, 1.45), 4.6, 2, 5),
           (T_EMPTY, "estadio", (0, 0, 0.15), 3.0, 4, 40, "cut"), (T_EMPTY + 2.6, "estadio", (0, 0, 0.3), 12.6, 14, 42), (T_CHAIR, "estadio", (0, 0, 0.3), 12.4, 24, 44),
           (T_CHAIR, "cadeira", (0, 0, 1.45), 6.2, -8, 6, "cut"), (T_PUSH - 0.6, "cadeira", (0, 0, 1.45), 5.6, 2, 6), (T_PUSH, "cadeira", (0.2, -0.3, 0.95), 2.2, 4, 4),
           (T_PUSH, "empurra", (0, 0, 2.05), 7.4, -5, 4, "cut"), (T_CARD - 3.2, "empurra", (0, 0, 2.05), 7.0, 5, 4),
           (T_CARD - 3.2, "cadeira", (0, 0, 1.50), 6.0, 5, 5, "cut"), (T_CARD - 0.1, "cadeira", (0, 0, 1.50), 5.8, 0, 5), (T_CARD + 1.2, "cadeira", (0, 0, 0.85), 8.6, 0, 5)],
    caps=[(0.0, "VAMOS ENTRAR NA SUA MÃO"), (T_CELL, "PASSA DA PELE…"), (T_MOL, "DAS MOLÉCULAS…"), (T_ATOM, "…ATÉ UM ÁTOMO SÓ", GOLD, INK), (T_STAD, "ESTICA ELE ATÉ VIRAR UM ESTÁDIO"), (T_STAD + 3.4, "CADÊ O NÚCLEO? NO MEIO DO CAMPO", RED, CREAM), (T_STAD + 6.4, "SÓ ESSA BOLINHA DE GUDE"), (T_EMPTY, "E O RESTO DO ESTÁDIO?"), (T_EMPTY + 2.2, "QUASE TUDO VAZIO", GOLD, INK),
          (T_CHAIR, "SE É TUDO VAZIO…"), (T_CHAIR + 1.8, "…POR QUE NÃO CAI PELA CADEIRA?", GOLD, INK), (T_PUSH, "SEUS ÁTOMOS × OS DA CADEIRA"), (T_PUSH + 1.9, "CHEGOU PERTO, EMPURRA DE VOLTA", TEAL, CREAM), (T_CARD - 3.2, "VOCÊ JÁ ENCOSTOU EM ALGUMA COISA?", GOLD, INK)],
    tags=[(T_ATOM + 0.4, T_STAD, "n", "NÚCLEO", RED, CREAM, -6, 36), (T_STAD + 3.4, T_STAD + 6.4, "m", "NÚCLEO", RED, CREAM, -10, 36), (T_PUSH + 0.2, T_CARD - 3.2, "a", "VOCÊ", TEAL, CREAM, 0, 36), (T_PUSH + 0.2, T_CARD - 3.2, "b", "CADEIRA", GOLD, INK, 0, 36)],
    card=(T_CARD, [(RED, "O NÚCLEO É MINÚSCULO", "cerca de 100 mil vezes menor que o átomo"), (GOLD, "MAIS DE 99,9% VAZIO", "vale pra você e pra cadeira"), (TEAL, "POR QUE VOCÊ NÃO ATRAVESSA", "os elétrons se empurram")], "PRÓXIMO: E SE VOCÊ TIVESSE FORÇA DE BESOURO?"),
    cues=[(0.0, "zip-up.wav", 0.35), (T_CELL - 0.35, "puff.wav", 0.45), (T_MOL - 0.35, "puff.wav", 0.45), (T_ATOM - 0.35, "puff.wav", 0.45), (T_ATOM, "sparkle.wav", 0.4), (T_STAD, "crowd_shout.wav", 0.22), (T_STAD + 3.4, "slide-down.wav", 0.4), (T_STAD + 5.0, "clink.wav", 0.5), (T_STAD + 6.4, "clink.wav", 0.45), (T_EMPTY, "zip-up.wav", 0.4), (T_EMPTY + 2.2, "ding.wav", 0.5), (T_CHAIR + 0.42, "clonk_big.wav", 0.45), (T_CHAIR + 1.8, "puff.wav", 0.35),
          *[(T_PUSH + PI / 2.2 + 2 * PI / 2.2 * i - 0.1, "boing.wav", 0.45) for i in range(2)], (T_CARD - 3.2, "ding.wav", 0.4), (T_CARD - 2.4, "sparkle.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

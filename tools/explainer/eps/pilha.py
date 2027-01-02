"""CuboLab EP153: "Por que a pilha usada quica?" (gel turns into little bridges). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_IN, T_DROP, T_HALF, T_TRASH, T_ASK, T_CARD = 4.2, 7.8, 14.2, 19.8, 26.6, 32.4, 36.8
G = 13.0


def fall(a, h, e, n=7):
    """Height above the table a seconds after letting go at height h; e = how much of the speed comes back."""
    if a <= 0:
        return h
    t1 = math.sqrt(2 * h / G)
    if a < t1:
        return h - G * a * a / 2
    a -= t1
    v = e * math.sqrt(2 * G * h)
    for _ in range(n):
        d = 2 * v / G
        if a < d:
            return v * a - G * a * a / 2
        a -= d
        v *= e
    return 0.0


def cell(M, name, col, r=0.20, h=0.92, k=1.0):
    """A battery that stands on its foot (z = 0)."""
    q = [cyl("c0", (0, 0, h * 0.36), r, h * 0.72, mat("cel" + name, col, 0.4), 44), cyl("c1", (0, 0, h * 0.83), r, h * 0.22, mat("celtop", (0.86, 0.66, 0.26), 0.35), 44), cyl("c2", (0, 0, h * 0.97), r * 0.36, h * 0.07, mat("celmet", (0.80, 0.82, 0.84), 0.3), 28), cyl("c3", (0, 0, 0.012), r * 0.92, 0.03, mat("celmet", (0.80, 0.82, 0.84), 0.3), 36)]
    q += [box("c4", (0, -r - 0.004, h * 0.50), (r * 0.52, 0.014, r * 0.15), M["white"], 0.004), box("c5", (0, -r - 0.009, h * 0.50), (r * 0.15, 0.014, r * 0.52), M["white"], 0.004), box("c6", (0, -r - 0.004, h * 0.16), (r * 0.52, 0.014, r * 0.15), M["white"], 0.004)]
    return join("cell", q)


def build(st):
    M = st.M
    O = {}
    NEW, OLD = (0.16, 0.60, 0.44), (0.88, 0.32, 0.24)
    # ---- the table
    st.set("mesa", 5.8, 4.6, (0.80, 0.62, 0.42), (0.52, 0.72, 0.80))
    O["n"], O["o"] = cell(M, "n", NEW, 0.27, 1.20), cell(M, "o", OLD, 0.27, 1.20)
    O["you"] = Boneco(M, you=True, s=0.90)
    # ---- cut open
    st.set("dentro", 5.8, 4.6, (0.80, 0.68, 0.52), (0.24, 0.34, 0.48))
    met = mat("celmet", (0.80, 0.82, 0.84), 0.3)
    O["cut"] = []
    for i, c in enumerate((NEW, OLD)):
        e = empty("cut")
        P = [(0.54 * math.cos(lerp(0.12, PI - 0.12, j / 24)), 0.54 * math.sin(lerp(0.12, PI - 0.12, j / 24))) for j in range(25)]
        P += [(0.47 * math.cos(lerp(PI - 0.12, 0.12, j / 24)), 0.47 * math.sin(lerp(PI - 0.12, 0.12, j / 24))) for j in range(25)]
        o = prism("wall", P, 1.86, mat("cel" + "no"[i], c, 0.4), (0, 0, 0), 0.01)
        o.rotation_euler = (-PI / 2, 0, 0)
        o.location = (0, 0, 1.03)
        q = [o, cyl("cb", (0, 0.10, 0.05), 0.50, 0.08, met, 44), cyl("ct", (0, 0.10, 2.02), 0.54, 0.12, mat("celtop", (0.86, 0.66, 0.26), 0.35), 44), cyl("cn", (0, 0.10, 2.13), 0.17, 0.12, met, 28)]
        for x in q:
            x.parent = e
        O["cut"].append(e)
    gel = mat("gel", (0.62, 0.72, 0.84), 0.25)
    O["gel"] = [ball("ge", (0, 0, 0), 0.080, gel, 18) for _ in range(66)]
    grain = mat("zno", (0.95, 0.90, 0.78), 0.8)
    PT = []
    for i in range(34):
        r = random.Random(i * 7 + 2)
        for _ in range(60):
            p = V((r.uniform(-0.37, 0.37), r.uniform(-0.08, 0.22), r.uniform(0.17, 1.88)))
            if all((p - q).length > 0.21 for q in PT):
                PT.append(p)
                break
    O["net"] = []
    for p in PT:
        o = ball("zg", tuple(p), 0.062, grain, 16)
        O["net"].append((p.z, o))
    for i, p in enumerate(PT):
        for q in sorted(PT[i + 1:], key=lambda q: (q - p).length)[:3]:
            if (q - p).length < 0.40:
                O["net"].append((max(p.z, q.z), tube("br", [tuple(p), tuple((p + q) / 2 + V((0, -0.01, 0.01))), tuple(q)], 0.026, mat("bridge", (0.98, 0.66, 0.24), 0.5))))
    for _, o in O["net"]:
        o.parent = O["cut"][1]
    for o in O["gel"]:
        o.parent = O["cut"][0]
    # ---- four batteries
    st.set("quatro", 5.8, 4.6, (0.80, 0.62, 0.42), (0.94, 0.74, 0.48))
    O["four"], O["lv"] = [], []
    for i, f in enumerate((1.0, 0.75, 0.5, 0.1)):
        O["four"].append(cell(M, "q%d" % i, ((0.16, 0.60, 0.44), (0.62, 0.70, 0.24), (0.96, 0.66, 0.16), (0.88, 0.32, 0.24))[i], 0.17, 0.78))
        box("lb", (-0.93 + 0.62 * i, -1.10, 0.14), (0.46, 0.07, 0.22), M["dark"], 0.03)
        box("lf", (-0.93 + 0.62 * i - 0.19 * (1 - f), -1.145, 0.14), (0.38 * f, 0.03, 0.14), mat("lvl%d" % i, ((0.20, 0.78, 0.44), (0.72, 0.80, 0.24), (0.98, 0.68, 0.16), (0.92, 0.26, 0.18))[i], 0.4, emit=(0.3, 0.3, 0.1), strength=0.2), 0.01)
    # ---- the drawer
    st.set("gaveta", 5.8, 4.6, (0.74, 0.62, 0.50), (0.36, 0.60, 0.60))
    wd = mat("dww", (0.66, 0.44, 0.28), 0.7)
    join("dwr", [box("w0", (0, 0.05, 0.10), (2.30, 1.30, 0.10), wd, 0.02), box("w1", (0, 0.70, 0.36), (2.30, 0.09, 0.56), wd, 0.02), box("w2", (-1.13, 0.05, 0.36), (0.09, 1.30, 0.56), wd, 0.02), box("w3", (1.13, 0.05, 0.36), (0.09, 1.30, 0.56), wd, 0.02), box("w4", (0, -0.62, 0.32), (2.38, 0.09, 0.52), mat("dwf", (0.80, 0.56, 0.36), 0.7), 0.03), cyl("w5", (0, -0.70, 0.34), 0.07, 0.08, met, 24, (PI / 2, 0, 0))])
    O["heap"] = []
    for i in range(16):
        r = random.Random(i + 40)
        o = cell(M, "h%d" % (i % 4), ((0.16, 0.60, 0.44), (0.88, 0.32, 0.24), (0.24, 0.44, 0.72), (0.96, 0.66, 0.16))[i % 4], 0.10, 0.46)
        O["heap"].append((o, T((r.uniform(-0.80, 0.70), -0.36 + 0.24 * (i % 4), 0.27 + 0.16 * (i // 8))) @ R(r.uniform(-0.5, 0.5), 4, "Z") @ R(PI / 2, 4, "Y") @ T((0, 0, -0.2))))
    O["y2"] = Boneco(M, you=True, s=1.0)
    # ---- the collecting box
    st.set("coleta", 5.8, 4.6, (0.80, 0.70, 0.56), (0.58, 0.78, 0.62))
    gb = mat("binb", (0.14, 0.52, 0.42), 0.5)
    box("bn", (0.42, 0.25, 0.62), (0.98, 0.76, 1.18), gb, 0.06)
    box("bs", (0.42, 0.12, 1.24), (0.50, 0.24, 0.05), M["dark"], 0.02)
    text("PILHAS", (0.42, -0.15, 0.86), 0.24, M["white"])
    O["ic"] = cell(M, "n", NEW, 0.12, 0.54)
    O["ic"].matrix_basis = T((0.18, -0.17, 0.46)) @ R(PI / 2, 4, "Y") @ cena.Matrix.Scale(0.9, 4)
    O["fly"] = [cell(M, "h%d" % i, ((0.88, 0.32, 0.24), (0.24, 0.44, 0.72), (0.96, 0.66, 0.16))[i], 0.10, 0.46) for i in range(3)]
    O["y3"] = Boneco(M, you=True, s=1.02)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "mesa":
        a = (t - 0.7) % 3.6
        for o, x, e in ((O["n"], -0.68, 0.10), (O["o"], 0.70, 0.60)):
            z = fall(a, 1.05, e) if a > 0 else 1.05
            if a > 3.0:                                         # back up for the next drop
                z = 1.05 * smooth((a - 3.0) / 0.5)
            put(o, (x, -0.45, 0.05 + z), (0.0, 0.10 * S(a * 9) * math.exp(-2.5 * a) if e > 0.3 and a > 0.4 else 0.0, 0), 1.0)
        O["you"].set((0.02, 0.85, 0.03), 0.0, look=(0.3 * S(t * 2), 0.0), mouth="o", brow=0.7, armL=(0.2, 0.1), armR=(0.2, 0.1), t=t, arrow=True)
        return {"pts": {"n": (-0.68, -0.95, 0.02), "o": (0.70, -0.95, 0.02)}, "g": t - T_GUESS}
    if w == "dentro":
        a, d = t - T_IN, t - T_DROP
        h = 0.55
        zs = [0.0, 0.0]
        if d > 0:
            b = (d - 0.5) % 2.5
            for i, e in enumerate((0.06, 0.62)):
                zs[i] = fall(b, h, e) if b > 0 else h
                if b > 2.0:
                    zs[i] = h * smooth((b - 2.0) / 0.4)
                if d < 0.5:
                    zs[i] = h * smooth(d / 0.4)
        for i, e in enumerate(O["cut"]):
            e.matrix_basis = T((-0.62 + 1.24 * i, 0.05, 0.03 + zs[i])) @ cena.Matrix.Scale(0.92 * (1.0 if i == 0 else max(1e-3, pop(a, 2.2, 0.35))), 4)
        hit = 0.0
        if d > 0.5:
            b = (d - 0.5) % 2.5 - math.sqrt(2 * h / G)
            hit = math.exp(-3.5 * b) * abs(S(b * 12)) if b > 0 else 0.0
        for i, o in enumerate(O["gel"]):
            r = random.Random(i)
            lay, j = divmod(i, 11)
            x = -0.36 + 0.24 * (j % 4) + (0.12 if j // 4 == 1 else 0)
            y = -0.08 + 0.15 * (j // 4)
            z = 0.19 + 0.29 * lay + 0.05 * r.uniform(-1, 1)
            z = 0.12 + (z - 0.12) * (1 - 0.22 * hit)
            put(o, (max(-0.37, min(0.37, x + 0.035 * S(t * 1.6 + i))), y, z + 0.03 * S(t * 1.9 + i * 1.3)), None, 1.35)
        for z, o in O["net"]:
            show(o, a > 2.6 + 1.1 * z)
        return {"pts": {"n": (-0.62, -0.7, 0.0), "o": (0.62, -0.7, 0.0)}, "a": a, "d": d}
    if w == "quatro":
        a = t - T_HALF
        for i, (o, h) in enumerate(zip(O["four"], (0.06, 0.38, 0.60, 0.60))):
            b = (a - 0.5) % 2.6
            z = fall(b, 0.95, h) if a > 0.5 else 0.95
            if b > 2.1 and a > 0.5:
                z = 0.95 * smooth((b - 2.1) / 0.4)
            put(o, (-0.93 + 0.62 * i, -0.45, 0.05 + z), None, 1.0)
        return {"pts": {"a": (-0.93, -1.2, -0.12), "b": (-0.31, -1.2, -0.12), "c": (0.31, -1.2, -0.12), "d": (0.93, -1.2, -0.12)}, "a": a}
    if w == "gaveta":
        y = t - T_ASK
        for i, (o, m) in enumerate(O["heap"]):
            o.matrix_basis = T((0, 0, 0.012 * abs(S(t * 9 + i)) if y < 1.0 else 0)) @ m
        O["y2"].set((0.0, 1.10, 0.03), 0.0, armL=(1.7, 0.55), armR=(1.7, 0.55), look=(0.25 * S(t * 1.8), -0.2), mouth="laugh" if y > 1.6 else "o", brow=0.7, t=t, arrow=True)
        return {"pts": {}, "y": y}
    if w == "coleta":
        a = t - T_TRASH
        for i, o in enumerate(O["fly"]):
            u = (a - 0.7 - 1.3 * i) / 0.8
            u = min(1.0, max(0.0, u))
            p = V((lerp(-0.40, 0.42, u), lerp(-0.35, 0.10, u), lerp(1.10, 1.30, u) + 0.9 * u * (1 - u) * 2.2))
            o.matrix_basis = T(p) @ R(u * 9, 4, "Y") @ T((0, 0, -0.23)) @ cena.Matrix.Scale(1e-4 if u >= 1.0 or u <= 0 else 1.0, 4)
        th = max(0.0, S(PI * max(0.0, min(1.0, ((a - 0.4) % 1.3) / 0.8)))) if 0.4 < a < 4.2 else 0.0
        O["y3"].set((-0.74, -0.35, 0.03), 0.55, armR=(0.9 + 1.5 * th, 0.05), armL=(0.9 + 1.5 * th, 0.05), look=(0.15, 0.05), mouth="smile", t=t, arrow=True)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "mesa":
        return ("PLOC! × BOING!", None, GOLD, INK, 62) if row["g"] < 0 else (["TEM MOLA DENTRO?", "FICOU MAIS LEVE?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 58)
    if w == "dentro":
        if row["d"] > 0:
            return ("GEL PARA. PONTE PULA", None, TEAL, CREAM, 52)
        return ("NOVA: É GEL", None, CREAM, INK, 64) if row["a"] < 2.2 else ("USADA: PONTINHAS", None, GOLD, INK, 58)
    if w == "quatro":
        return ("100 · 75 · 50 · 10%", None, CREAM, INK, 56) if row["a"] < 3.0 else ("METADE JÁ QUICA IGUAL!", None, RED, CREAM, 50)
    if w == "coleta":
        return ("PONTO DE COLETA", None, TEAL, CREAM, 58)
    return ("QUANTAS MORTAS?", None, GOLD, INK, 60)


EP = dict(
    end=END, title=("POR QUE A PILHA", "USADA QUICA?"), counter=counter, fstop=3.6,
    shots=[(0, "mesa", (0, 0, 1.10), 4.5, -4, 8), (T_GUESS, "mesa", (0, 0, 1.08), 4.2, 3, 8), (T_IN, "mesa", (0, 0, 1.06), 4.1, -3, 8), (T_IN, "dentro", (0, 0, 1.28), 4.7, -4, 6, "cut"), (T_DROP, "dentro", (0, 0, 1.28), 4.5, 3, 6), (T_HALF, "dentro", (0, 0, 1.32), 4.6, -2, 6), (T_HALF, "quatro", (0, 0, 1.02), 4.5, -4, 8, "cut"), (T_TRASH, "quatro", (0, 0, 1.00), 4.4, 3, 8), (T_TRASH, "coleta", (0, 0, 1.12), 4.4, -4, 7, "cut"), (T_ASK, "coleta", (0, 0, 1.12), 4.2, 3, 7),
           (T_ASK, "gaveta", (0, 0, 0.90), 4.6, 4, 22, "cut"), (T_CARD - 0.1, "gaveta", (0, 0, 0.90), 4.5, -3, 22), (T_CARD + 1.2, "gaveta", (0, 0, 0.55), 7.2, -3, 18)],
    caps=[(0.0, "SOLTEI DUAS PILHAS IGUAIS"), (1.9, "UMA CAI. A OUTRA PULA!", GOLD, INK), (T_GUESS, "O QUE MUDOU POR DENTRO?"), (T_IN, "A NOVA É CHEIA DE GEL COM ZINCO"), (T_IN + 2.2, "USANDO, O ZINCO VIRA OUTRA COISA", GOLD, INK), (T_IN + 4.4, "E FORMA PONTINHAS DURAS"), (T_DROP, "NO TOMBO, O GEL ENGOLE O PULO", TEAL, CREAM), (T_DROP + 2.4, "AS PONTINHAS DEVOLVEM", GOLD, INK), (T_HALF, "ENTÃO QUICOU, JOGO FORA?"), (T_HALF + 1.6, "CALMA!", RED, CREAM), (T_HALF + 3.0, "PELA METADE, JÁ QUICA IGUAL", GOLD, INK), (T_HALF + 5.0, "QUICAR É “USADA”, NÃO “VAZIA”"), (T_TRASH, "E NUNCA ABRA UMA PILHA", RED, CREAM), (T_TRASH + 2.2, "A MORTA VAI PRO PONTO DE COLETA", TEAL, CREAM), (T_ASK, "AGORA A VERDADE:"), (T_ASK + 1.3, "QUANTAS TÃO NA SUA GAVETA?", GOLD, INK)],
    tags=[(0.3, T_GUESS, "n", "NOVA", TEAL, CREAM, 0, 32), (0.3, T_GUESS, "o", "USADA", RED, CREAM, 0, 32), (T_IN + 0.4, T_HALF, "n", "NOVA", TEAL, CREAM, 0, 32), (T_IN + 2.5, T_HALF, "o", "USADA", RED, CREAM, 0, 32), (T_HALF + 0.2, T_TRASH, "a", "100%", TEAL, CREAM, 0, 28), (T_HALF + 0.2, T_TRASH, "b", "75%", CREAM, INK, 0, 28), (T_HALF + 0.2, T_TRASH, "c", "50%", GOLD, INK, 0, 28), (T_HALF + 0.2, T_TRASH, "d", "10%", RED, CREAM, 0, 28)],
    card=(T_CARD, [(TEAL, "NOVA: GEL", "o gel engole o tombo"), (GOLD, "USADA: PONTINHAS", "ficou dura por dentro, então pula"), (RED, "NÃO QUER DIZER VAZIA", "da metade em diante, quica igual")], "PRÓXIMO: COMO O GALO SABE A HORA?"),
    cues=[(1.1, "clonk.wav", 0.5), (1.12, "boing.wav", 0.35), (4.7, "clonk.wav", 0.35), (4.72, "boing.wav", 0.25), (T_IN + 0.2, "splash.wav", 0.2), (T_IN + 2.2, "puff.wav", 0.3), (T_IN + 3.0, "clink.wav", 0.25), (T_IN + 3.6, "clink.wav", 0.25), (T_IN + 4.2, "clink.wav", 0.25), (T_IN + 4.8, "clink.wav", 0.25), (T_DROP + 0.8, "clonk.wav", 0.4), (T_DROP + 0.85, "boing.wav", 0.35), (T_DROP + 3.3, "clonk.wav", 0.4), (T_DROP + 3.35, "boing.wav", 0.35), (T_HALF + 0.9, "clonk.wav", 0.4), (T_HALF + 1.6, "ding.wav", 0.3), (T_HALF + 3.5, "clonk.wav", 0.4), (T_HALF + 3.55, "boing.wav", 0.3), (T_TRASH + 0.1, "clonk.wav", 0.4), (T_TRASH + 1.5, "clink.wav", 0.35), (T_TRASH + 2.8, "clink.wav", 0.35), (T_TRASH + 4.1, "clink.wav", 0.35), (T_ASK, "iron_gate.wav", 0.15), (T_ASK + 1.3, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP154: "Como o galo sabe a hora?" (a clock inside, and the boss first). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_LAB, T_CLOCK, T_RANK, T_GONE, T_ASK, T_CARD = 4.2, 7.8, 14.0, 19.6, 25.8, 32.4, 36.8


class Galo:
    """A clay rooster that looks to -y."""

    def __init__(self, M, body=(0.86, 0.42, 0.18), tail=(0.14, 0.42, 0.44), neck=(0.98, 0.74, 0.30), n="", see=False):
        b, tl, nk = mat("gbo" + n, body, 0.7), mat("gta" + n, tail, 0.6), mat("gnk" + n, neck, 0.7)
        rd, ye = mat("gred", (0.88, 0.14, 0.14), 0.5), mat("gyel", (0.98, 0.70, 0.16), 0.5)
        self.root = empty("galo")
        q = [blob("g0", (0, 0.04, 0.52), (0.27, 0.36, 0.28), glass("ggl", body, 0.22) if see else b, 34), blob("g1", (0, 0.30, 0.66), (0.17, 0.18, 0.17), b, 24)]
        for s in (-1, 1):
            if not see:
                w = blob("g2", (s * 0.255, 0.08, 0.54), (0.065, 0.24, 0.16), tl, 24)
                w.rotation_euler = (0.25, 0, 0)
                q.append(w)
            q += [tube("g3", [(s * 0.11, 0.03, 0.27), (s * 0.115, 0.01, 0.02)], 0.026, ye)]
            q += [tube("g4", [(s * 0.115, 0.02, 0.025), (s * 0.115 + dx, dy, 0.018)], 0.020, ye) for dx, dy in ((0, -0.14), (-0.08, -0.10), (0.08, -0.10), (0, 0.09))]
        for i, (dx, h, bk) in enumerate(((0, 0.62, 0.34), (-0.07, 0.56, 0.42), (0.07, 0.56, 0.42), (-0.12, 0.42, 0.48), (0.12, 0.42, 0.48), (-0.05, 0.30, 0.52), (0.05, 0.30, 0.52))):
            q.append(tube("g5", [(dx * 0.6, 0.34, 0.68), (dx, 0.42, 0.68 + h * 0.75), (dx * 1.3, 0.34 + bk * 0.8, 0.68 + h), (dx * 1.6, 0.34 + bk * 1.15, 0.68 + h * 0.62)], 0.055, tl, taper=[0.8, 1.2, 1.0, 0.35]))
        for o in q:
            o.parent = self.root
        self.neck = tube("gn", [(0, 0, 0)] * 9, 0.150, nk, taper=[1.45, 1.35, 1.2, 1.05, 0.95, 0.88, 0.82, 0.80, 0.78])
        self.neck.parent = self.root
        H = self.head = empty("gh", parent=self.root)
        h = [ball("h0", (0, 0, 0.02), 0.145, nk, 24)] + [ball("h1", (0, -0.10 + 0.075 * k, 0.155 + 0.035 * math.sin(PI * k / 3)), 0.062, rd, 16) for k in range(4)]
        for s in (-1, 1):
            h += [ball("h2", (s * 0.115, -0.070, 0.045), 0.034, M["white"], 16), ball("h3", (s * 0.132, -0.090, 0.048), 0.019, M["eye"], 12), blob("h4", (s * 0.035, -0.125, -0.115), (0.032, 0.030, 0.070), rd, 14)]
        for o in h:
            o.parent = H
        self.bk = []
        for s in (1, -1):
            e = empty("bk", (0, -0.12, 0.01), H)
            prism("b", [(-0.055, 0), (0.055, 0), (0.0, 0.17)], 0.045, ye, (0, 0, s * 0.020), 0.012, (PI / 2, 0, 0)).parent = e
            self.bk.append((s, e))
        self.objs = [self.root]

    def set(self, loc, face=0.0, s=1.0, crow=0.0, t=0.0, look=0.0, peck=0.0):
        self.root.matrix_basis = T(V(loc)) @ R(face, 4, "Z") @ cena.Matrix.Scale(s, 4)
        p = V((0, -0.30 - 0.10 * crow - 0.02 * math.sin(t * 2.2), 0.99 + 0.10 * crow))
        self.head.matrix_basis = T(p) @ R(look, 4, "Z") @ R(-0.75 * crow, 4, "X") @ R(0.05 * math.sin(t * 2.2), 4, "Y")
        retube(self.neck, [tuple(v) for v in bez([V((0, -0.10, 0.56)), V((0, -0.24, 0.72)), p + V((0, 0.02, -0.03))], 8)])
        for sg, e in self.bk:
            e.rotation_euler = (-sg * (0.05 + 0.42 * crow * (0.75 + 0.25 * math.sin(t * 22))), 0, 0)
        return self

    def mouth(self):
        return self.root.matrix_basis @ (self.head.matrix_basis @ V((0, -0.30, 0.02)))


def call(a, t0, d=1.3):
    """The crow: 0..1, starting at t0."""
    return smooth((a - t0) / 0.18) * (1 - smooth((a - t0 - d) / 0.25))


def notes(st, name="nt"):
    m = mat("notem", (1.0, 0.80, 0.20), 0.4, emit=(1, 0.7, 0.1), strength=0.35)
    return [join(name, [blob("n0", (0, 0, 0), (0.055, 0.03, 0.042), m, 14), tube("n1", [(0.045, 0, 0.01), (0.045, 0, 0.20), (0.10, 0, 0.15)], 0.013, m)]) for _ in range(4)]


def fly(N, p, on, t, d=1.0):
    for i, o in enumerate(N):
        u = (t * 0.9 + i / len(N)) % 1
        put(o, (p.x + d * 0.62 * u + 0.05 * math.sin(t * 6 + i), p.y - 0.1, p.z + 0.12 + 0.55 * u), None, 1.15 * on * math.sin(PI * u))


def clockface(M, r):
    q = [cyl("k0", (0, 0, 0), r, 0.06, M["white"], 48, (PI / 2, 0, 0)), ring("k1", (0, -0.02, 0), r, r * 0.10, mat("krim", (0.90, 0.36, 0.26), 0.4), (PI / 2, 0, 0), 48)]
    for k in range(12):
        a = 2 * PI * k / 12
        o = box("k2", (0.78 * r * math.sin(a), -0.035, 0.78 * r * math.cos(a)), (0.05 * r, 0.012, (0.22 if k % 3 == 0 else 0.12) * r), M["dark"], 0.002)
        o.rotation_euler = (0, a, 0)
        q.append(o)
    e = join("clk", q)
    hh = [prism("hd", [(-w, -0.08 * r), (w, -0.08 * r), (w * 0.5, l), (-w * 0.5, l)], 0.018, M["dark"], (0, -0.052 - 0.014 * i, 0), 0.002) for i, (w, l) in enumerate(((0.065 * r, 0.46 * r), (0.045 * r, 0.70 * r)))]
    for h in hh:
        h.parent = e
    return e, hh


def tell(h, hour):
    h[0].rotation_euler = (0, 2 * PI * hour / 12, 0)
    h[1].rotation_euler = (0, 2 * PI * hour, 0)


def build(st):
    M = st.M
    O = {}
    # ---- before dawn
    st.set("telhado", 5.8, 4.6, (0.40, 0.46, 0.40), (0.13, 0.17, 0.32))
    prism("rf", [(-1.55, 0.0), (1.55, 0.0), (0.0, 0.95)], 1.6, mat("rfm", (0.62, 0.30, 0.22), 0.7), (0, 0.55, 0.42), 0.03)
    box("hs", (0, 0.60, 0.24), (2.5, 1.4, 0.46), mat("hsw", (0.88, 0.80, 0.66), 0.8), 0.02)
    box("rd", (0, 0.55, 1.36), (0.40, 1.64, 0.10), mat("rfd", (0.48, 0.22, 0.17), 0.7), 0.03)
    for k in range(18):
        r = random.Random(k)
        ball("sr", (r.uniform(-2.3, 2.3), 2.15, r.uniform(1.7, 4.0)), 0.022, mat("starw", (1, 0.96, 0.8), 0.4, emit=(1, 0.95, 0.75), strength=0.6), 8)
    O["g"], O["nt"] = Galo(M), notes(st)
    O["you"] = Boneco(M, you=True, s=0.90)
    O["sun"] = cyl("sun", (0, 0, 0), 0.42, 0.05, mat("sunm", (1.0, 0.70, 0.22), 0.4, emit=(1, 0.55, 0.1), strength=0.5), 44, (PI / 2, 0, 0))
    # ---- the dim room
    st.set("lab", 5.8, 4.6, (0.42, 0.42, 0.46), (0.26, 0.28, 0.36), light=0.72)
    O["g2"], O["nt2"] = Galo(M), notes(st)
    box("str", (0.10, 0.0, 0.06), (1.5, 1.2, 0.06), mat("straw", (0.88, 0.72, 0.36), 0.9), 0.03)
    box("wn", (-0.72, 2.18, 2.10), (0.86, 0.06, 0.86), mat("wnf", (0.60, 0.56, 0.50), 0.7), 0.03)
    for k in range(5):
        box("wb", (-0.72, 2.13, 1.78 + 0.16 * k), (0.92, 0.05, 0.13), mat("wnb", (0.44, 0.34, 0.26), 0.8), 0.02)
    O["ck"], O["hh"] = clockface(M, 0.42)
    O["ck"].location = (0.62, 2.10, 2.16)
    # ---- the clock in the belly
    st.set("dentro", 5.8, 4.6, (0.80, 0.68, 0.52), (0.94, 0.74, 0.48))
    O["g3"], O["nt3"] = Galo(M, see=True), notes(st)
    O["ck3"], O["h3"] = clockface(M, 0.185)
    # ---- by rank
    st.set("fila", 6.0, 4.6, (0.62, 0.72, 0.42), (0.96, 0.66, 0.42))
    cols = [((0.86, 0.42, 0.18), (0.14, 0.42, 0.44), (0.98, 0.74, 0.30)), ((0.94, 0.92, 0.86), (0.62, 0.64, 0.68), (0.98, 0.94, 0.84)), ((0.24, 0.26, 0.32), (0.16, 0.34, 0.50), (0.62, 0.40, 0.20)), ((0.70, 0.30, 0.20), (0.24, 0.20, 0.18), (0.90, 0.56, 0.26))]
    O["row"] = [Galo(M, *c, n="r%d" % i) for i, c in enumerate(cols)]
    H = (0.92, 0.66, 0.42, 0.20)
    for i, h in enumerate(H):
        box("pod", (-0.99 + 0.66 * i, 0.35, 0.03 + h / 2), (0.60, 0.80, h), mat("pod%d" % i, ((0.98, 0.76, 0.22), (0.80, 0.82, 0.84), (0.84, 0.56, 0.34), (0.62, 0.50, 0.42))[i], 0.5), 0.03)
        text(str(i + 1), (-0.99 + 0.66 * i, -0.075, 0.03 + h * 0.5), min(0.34, h * 0.8), M["dark"])
    O["H"] = H
    O["rn"] = [notes(st) for _ in range(4)]
    crown = mat("crownm", (1.0, 0.78, 0.20), 0.3, emit=(1, 0.65, 0.1), strength=0.2)
    O["cr"] = prism("crw", [(-0.12, 0), (0.12, 0), (0.15, 0.17), (0.07, 0.09), (0, 0.20), (-0.07, 0.09), (-0.15, 0.17)], 0.10, crown, (0, 0, 0), 0.01)
    # ---- in bed
    st.set("quarto", 5.8, 4.6, (0.70, 0.54, 0.40), (0.36, 0.44, 0.62))
    join("bed", [box("d0", (-0.05, 0.10, 0.25), (2.0, 1.15, 0.44), mat("bedw", (0.72, 0.50, 0.32), 0.7), 0.05), box("d1", (-0.05, 0.10, 0.52), (1.9, 1.05, 0.16), M["white"], 0.06), box("d2", (-1.02, 0.10, 0.57), (0.10, 1.20, 1.08), mat("bedw", (0.72, 0.50, 0.32), 0.7), 0.04), box("d3", (-0.70, 0.10, 0.66), (0.42, 0.74, 0.16), mat("pil", (0.90, 0.92, 0.96), 0.8), 0.07)])
    O["bl"] = box("blk", (0.28, 0.08, 0.68), (1.22, 1.12, 0.22), mat("blkm", (0.30, 0.62, 0.62), 0.8), 0.08)
    O["yb"] = Boneco(M, you=True, s=1.0)
    O["g5"], O["nt5"] = Galo(M), notes(st)
    O["ph"] = join("ph", [box("p0", (0, 0, 0), (0.24, 0.05, 0.44), M["dark"], 0.03), box("p1", (0, -0.028, 0), (0.20, 0.01, 0.38), mat("scr", (0.98, 0.84, 0.40), 0.4, emit=(1, 0.75, 0.2), strength=0.4), 0.01)])
    box("tb", (0.92, 0.95, 0.42), (0.55, 0.45, 0.78), mat("bedw", (0.72, 0.50, 0.32), 0.7), 0.04)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "telhado":
        c = max(call(t, 0.35, 1.2), call(t, 2.3, 1.2), call(t, 6.0, 1.0))
        g = O["g"].set((0.05, 0.05, 1.41), 0.95, 0.98, crow=c, t=t)
        fly(O["nt"], g.mouth(), c, t)
        O["you"].set((-0.86, -1.05, 0.03), 0.0, look=(0.25, 0.25), armL=(2.6, 0.12) if c > 0.3 and t < T_GUESS else (0.2, 0.1), armR=(2.6, 0.12) if c > 0.3 and t < T_GUESS else (1.9, 0.3) if t > T_GUESS else (0.2, 0.1), eyes=0.35 if t < T_GUESS else 0.8, mouth="flat", brow=-0.5, t=t, arrow=True)
        put(O["sun"], (0.9, 2.1, 0.2), None, 0.0)
        return {"pts": {}, "g": t - T_GUESS}
    if w == "lab":
        a = t - T_LAB
        hour = lerp(20.0, 29.6, smooth((a - 1.4) / 2.2))        # 8 pm to about half past five
        tell(O["hh"], hour)
        c = max(call(a, 3.7, 1.1), call(a, 5.1, 0.9))
        g = O["g2"].set((-0.06, -0.05, 0.09), 0.70, 1.22, crow=c, t=t, look=0.3 * S(t * 1.1) * (1 - c))
        fly(O["nt2"], g.mouth(), c, t, 0.7)
        return {"pts": {"w": (-0.72, 1.9, 2.72)}, "a": a, "c": c}
    if w == "dentro":
        a = t - T_CLOCK
        c = call(a, 2.6, 1.4)
        g = O["g3"].set((0.0, -0.05, 0.03), 0.80, 1.62, crow=c, t=t)
        m = O["g3"].root.matrix_basis @ T((0, 0.15, 0.49)) @ R(-0.80, 4, "Z") @ cena.Matrix.Scale(1.0 + 0.05 * S(t * 6), 4)
        O["ck3"].matrix_basis = m
        tell(O["h3"], lerp(1.0, 5.5, min(1.0, a / 2.6)) if a < 2.6 else 5.5 + 0.02 * S(t * 30) * c)
        fly(O["nt3"], g.mouth(), c, t, 0.8)
        return {"pts": {"c": (-0.55, -0.9, 0.62)}, "a": a}
    if w == "fila":
        a, b = t - T_RANK, t - T_GONE
        gone = b > 0
        for i, g in enumerate(O["row"]):
            x, z = -0.99 + 0.66 * i, 0.03 + O["H"][i]
            if gone:
                c = 0.0 if i == 0 else call(b, 1.9 + 0.8 * (i - 1), 1.0) + call(b, 4.7 + 0.35 * (i - 1), 0.9)
            else:
                c = call(a, 1.3 + 0.9 * i, 1.1)
            u = smooth((b - 0.4) / 0.9) if gone and i == 0 else 0.0
            g.set((x - 1.6 * u, 0.40, z + 0.75 * S(PI * u) * (u < 1)), 0.45, 0.70, crow=min(1.0, c), t=t + i)
            fly(O["rn"][i], g.mouth(), min(1.0, c) * 0.9, t + i * 0.3, 0.4)
        k = 1 if gone and b > 1.4 else 0
        hd = O["row"][k]
        m = hd.root.matrix_basis @ hd.head.matrix_basis @ T((0, 0.02, 0.22)) @ R(-0.45, 4, "Z")
        O["cr"].matrix_basis = m @ cena.Matrix.Scale(1.25, 4)
        return {"pts": {}, "a": a, "b": b, "gone": gone}
    if w == "quarto":
        y = t - T_ASK
        c = max(call(y, 0.1, 1.1), call(y, 2.6, 1.0))
        O["yb"].set((-0.52, 0.02, 0.60), -PI / 2 * 0.0, sit=1.0, legs=(0, 0), eyes=0.25 if y < 1.6 else 1.0, mouth="o" if c > 0.3 else "flat", brow=-0.6, armL=(0.4, 0.1), armR=(0.4, 0.1), look=(0.35, 0), t=t, arrow=True, hop=0.10 * smooth(y / 0.1) * (1 - smooth((y - 0.15) / 0.2)))
        g = O["g5"].set((0.62, -0.62, 0.03), -0.75, 0.86, crow=c, t=t)
        fly(O["nt5"], g.mouth(), c, t, -0.7)
        put(O["ph"], (0.92 + 0.012 * S(t * 60) * (1 if 1.6 < y < 2.6 else 0), 0.85, 1.06), (-0.25, 0, 0), 1.25)
        return {"pts": {}, "y": y}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "telhado":
        return ("NEM CLAREOU AINDA!", None, RED, CREAM, 56) if row["g"] < 0 else (["ELE VÊ O SOL?", "ALGUÉM CUTUCA?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 60)
    if w == "lab":
        a = row["a"]
        return ("SEM SOL, SEM JANELA", None, CREAM, INK, 54) if a < 1.4 else ("ESPERANDO…", None, CREAM, INK) if a < 3.6 else ("CANTOU NA HORA!", None, TEAL, CREAM, 60)
    if w == "dentro":
        return ("RELÓGIO NO CORPO", None, GOLD, INK, 58)
    if w == "fila":
        if row["gone"]:
            return ("E SE O CHEFE SAIR?", None, CREAM, INK, 56) if row["b"] < 1.8 else ("O Nº 2 VIRA O PRIMEIRO", None, TEAL, CREAM, 50)
        return ("PRIMEIRO, O CHEFE", None, GOLD, INK, 58) if row["a"] < 2.3 else ("DEPOIS, UM POR UM", None, CREAM, INK, 56)
    return ("GALO OU CELULAR?", None, GOLD, INK, 60)


EP = dict(
    end=END, title=("COMO O GALO", "SABE A HORA?"), counter=counter, fstop=3.6,
    shots=[(0, "telhado", (0.0, 0, 1.50), 5.0, -4, 5), (T_GUESS, "telhado", (0.0, 0, 1.50), 4.8, 3, 5), (T_LAB, "telhado", (0.0, 0, 1.55), 4.6, -3, 5), (T_LAB, "lab", (0, 0, 1.35), 4.8, -4, 4, "cut"), (T_CLOCK, "lab", (0, 0, 1.35), 4.6, 3, 4), (T_CLOCK, "dentro", (0, 0, 1.18), 4.6, -4, 5, "cut"), (T_RANK, "dentro", (0, 0, 1.15), 4.3, 3, 5), (T_RANK, "fila", (0, 0, 1.18), 4.9, -3, 6, "cut"), (T_GONE, "fila", (0, 0, 1.18), 4.8, 3, 6), (T_ASK, "fila", (0, 0, 1.18), 4.7, -2, 6),
           (T_ASK, "quarto", (0, 0, 1.12), 4.6, 4, 10, "cut"), (T_CARD - 0.1, "quarto", (0, 0, 1.12), 4.5, -3, 10), (T_CARD + 1.2, "quarto", (0, 0, 0.72), 7.4, -3, 10)],
    caps=[(0.0, "COCORICÓÓÓ!", GOLD, INK), (1.8, "MAS AINDA É NOITE…"), (T_GUESS, "QUEM AVISOU O GALO?"), (T_LAB, "TESTE: LUZ FRACA O DIA INTEIRO"), (T_LAB + 1.6, "NINGUÉM CONTA QUE HORAS SÃO"), (T_LAB + 3.7, "CANTOU PERTO DO AMANHECER!", GOLD, INK), (T_CLOCK, "O RELÓGIO FICA DENTRO DELE"), (T_CLOCK + 1.9, "UMA VOLTA: CERCA DE 23,8 HORAS", GOLD, INK), (T_CLOCK + 4.0, "ELE COMEÇA ANTES DO SOL"), (T_RANK, "E TEM FILA PRA CANTAR"), (T_RANK + 1.4, "O CHEFE SEMPRE COMEÇA", GOLD, INK), (T_RANK + 3.2, "OS OUTROS ESPERAM A VEZ"), (T_GONE, "TIRARAM O CHEFE…", RED, CREAM), (T_GONE + 1.9, "O SEGUNDO ASSUMIU NA HORA", TEAL, CREAM), (T_GONE + 4.2, "NO GALINHEIRO TEM HIERARQUIA"), (T_ASK, "E VOCÊ ACORDA COM QUÊ?"), (T_ASK + 1.8, "GALO, CELULAR OU MÃE?", GOLD, INK)],
    tags=[(T_LAB + 0.4, T_LAB + 3.4, "w", "FECHADA", RED, CREAM, 0, 30)],
    card=(T_CARD, [(GOLD, "RELÓGIO POR DENTRO", "canta na hora certa até sem sol"), (TEAL, "CERCA DE 23,8 HORAS", "uma volta do relógio dele"), (RED, "O CHEFE COMEÇA", "depois cantam um por um")], "PRÓXIMO: POR QUE O OVO ENDURECE NO CALOR?"),
    cues=[(0.35, "rooster.wav", 0.5), (2.3, "rooster.wav", 0.35), (T_GUESS, "squeak.wav", 0.25), (6.0, "rooster.wav", 0.22), (T_LAB + 1.4, "clink.wav", 0.25), (T_LAB + 2.2, "clink.wav", 0.25), (T_LAB + 3.0, "clink.wav", 0.25), (T_LAB + 3.7, "rooster.wav", 0.45), (T_CLOCK + 0.1, "ding.wav", 0.35), (T_CLOCK + 1.0, "clink.wav", 0.2), (T_CLOCK + 1.8, "clink.wav", 0.2), (T_CLOCK + 2.6, "rooster.wav", 0.4), (T_RANK + 1.3, "rooster.wav", 0.4), (T_RANK + 3.1, "rooster.wav", 0.28), (T_RANK + 4.9, "rooster.wav", 0.2), (T_GONE + 0.4, "slide-down.wav", 0.35), (T_GONE + 1.9, "rooster.wav", 0.4), (T_GONE + 4.7, "rooster.wav", 0.25), (T_ASK + 0.1, "rooster.wav", 0.45), (T_ASK + 1.7, "ding.wav", 0.4), (T_ASK + 2.6, "rooster.wav", 0.25), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

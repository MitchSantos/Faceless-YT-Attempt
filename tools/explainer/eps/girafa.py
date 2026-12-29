"""CuboLab EP176: "Quantos ossos tem o pescoço da girafa?" (seven, like yours). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_CONTA, T_VOCE, T_GRANDE, T_SANGUE, T_ASK, T_CARD = 4.2, 7.8, 14.2, 19.8, 25.8, 32.4, 36.8


class Giraffe:
    """Looks to +x; the neck is long, the head can nod and turn."""

    def __init__(self, M, spots=True):
        f, s_, h, b = mat("gif", (0.94, 0.72, 0.34), 0.8), mat("gis", (0.62, 0.34, 0.15), 0.8), mat("gih", (0.36, 0.22, 0.14), 0.7), mat("gib", (0.98, 0.88, 0.66), 0.8)
        self.root = empty("gir")
        q = [blob("g0", (0, 0, 0.98), (0.44, 0.22, 0.26), f, 34), blob("g1", (0.26, 0, 1.06), (0.22, 0.19, 0.25), f, 28), tube("g2", [(-0.42, 0, 1.05), (-0.52, 0, 0.90), (-0.54, 0, 0.72)], 0.022, f), blob("g3", (-0.54, 0, 0.66), (0.035, 0.035, 0.08), h, 14)]
        for x in (-0.28, 0.28):
            for s in (-1, 1):
                q += [cyl("g4", (x, s * 0.12, 0.44), 0.058, 0.80, f, 20), cyl("g5", (x, s * 0.12, 0.05), 0.066, 0.10, h, 20)]
        rg = random.Random(6)
        for k in range(15):
            a, u = rg.uniform(-0.9, 0.9), rg.uniform(-0.9, 0.9)
            o = blob("g6", (0.40 * u, -0.215 * math.cos(a) * math.sqrt(max(0.05, 1 - u * u * 0.9)), 0.98 + 0.235 * math.sin(a) * math.sqrt(max(0.05, 1 - u * u * 0.9))), (0.070, 0.022, 0.060), s_, 14)
            q.append(o)
        for o in q:
            o.parent = self.root
        self.neck = tube("gn", [(0, 0, 0.1 * k) for k in range(13)], 0.115, f, taper=[1.0] * 13)
        self.neck.parent = self.root
        self.mane = tube("gm", [(0, 0, 0.1 * k) for k in range(13)], 0.040, h, taper=[1.0] * 13)
        self.mane.parent = self.root
        self.nsp = [blob("gns", (0, 0, 0), (0.058, 0.022, 0.066), s_, 14) for _ in range(8)]
        H = self.head = empty("gh", parent=self.root)
        q = [blob("h0", (0.02, 0, 0.04), (0.15, 0.115, 0.115), f, 26), blob("h1", (0.17, 0, -0.03), (0.14, 0.085, 0.075), b, 24), blob("h2", (0.29, 0, -0.025), (0.035, 0.055, 0.045), h, 14)]
        for s in (-1, 1):
            q += [cyl("h3", (-0.01, s * 0.05, 0.19), 0.018, 0.13, f, 12), ball("h4", (-0.01, s * 0.05, 0.26), 0.033, h, 14), ball("h5", (0.07, s * 0.092, 0.075), 0.036, M["white"], 16), ball("h6", (0.085, s * 0.114, 0.078), 0.023, M["eye"], 12)]
            e = blob("h7", (-0.09, s * 0.135, 0.10), (0.045, 0.085, 0.030), f, 16)
            q.append(e)
        for o in q + self.nsp:
            o.parent = H if o in q else self.root

    def set(self, loc, s=1.0, sway=0.0, nod=0.0, turn=0.0, face=0.0, bend=0.0):
        """bend 0 = neck up; 1 = the neck leans far forward."""
        self.root.matrix_basis = T(loc) @ R(face, 4, "Z") @ cena.Matrix.Scale(s, 4)
        a = V((0.34, 0, 1.14))
        P = []
        for j in range(13):
            u = j / 12
            P.append(a + V((0.34 * u + 0.12 * math.sin(PI * u * 0.5) * u + (sway + 0.55 * bend) * u * u, 0, 1.22 * u - 0.28 * bend * u * u)))
        self.P = P
        retube(self.neck, [tuple(p) for p in P], [1.45 - 0.72 * j / 12 for j in range(13)])
        retube(self.mane, [tuple(p + V((-0.115 * (1.45 - 0.72 * j / 12) * 0.95, 0, 0.02))) for j, p in enumerate(P)], [1.0] * 13)
        for i, o in enumerate(self.nsp):
            j = 1 + int(i * 1.35)
            p = P[min(11, j)]
            r = 0.115 * (1.45 - 0.72 * j / 12)
            put(o, (p.x + (0.05 if i % 2 else -0.05), -r * 0.93, p.z), None, 1.0 - 0.05 * i)
        self.head.matrix_basis = T(P[-1] + V((0.02, 0, 0.05))) @ R(turn, 4, "Z") @ R(nod, 4, "Y")
        return self


def vertebra(M, name, h, w):
    """One neck bone seen from the front: a rounded body with small wings."""
    b = mat("bone", (0.94, 0.90, 0.78), 0.7)
    q = [box("v0", (0, 0, 0), (w, w * 0.8, h * 0.82), b, min(0.05, h * 0.25))]
    for s in (-1, 1):
        q += [blob("v1", (s * w * 0.58, 0, h * 0.24), (w * 0.26, w * 0.24, h * 0.17), b, 16), blob("v1", (s * w * 0.58, 0, -h * 0.24), (w * 0.26, w * 0.24, h * 0.17), b, 16)]
    return join(name, q)


def tree(M, x, y, s=1.0):
    tube("tr", [(x, y, 0), (x + 0.05 * s, y, 1.0 * s), (x - 0.05 * s, y, 1.7 * s)], 0.06 * s, mat("wood", (0.50, 0.34, 0.22), 0.8))
    for dx, dz, r in ((-0.35, 1.75, 0.42), (0.30, 1.85, 0.46), (0.0, 2.0, 0.40)):
        blob("tl", (x + dx * s, y, dz * s), (r * s, 0.3 * s, 0.18 * s), mat("leafg", (0.34, 0.56, 0.26), 0.8), 22)


def build(st):
    M = st.M
    O = {}
    sav, sky = (0.86, 0.70, 0.40), (0.60, 0.82, 0.92)
    # ---- how long that neck is
    st.set("savana", 6.0, 4.8, sav, sky)
    tree(M, -1.35, 1.5, 0.9)
    O["g1"] = Giraffe(M)
    O["you"] = Boneco(M, you=True, s=0.70)
    # ---- count them
    st.set("conta", 6.0, 4.8, sav, (0.30, 0.40, 0.56))
    O["ne"] = tube("ne", [(0, 0, 0.1 * k) for k in range(13)], 0.27, glass("nes", (0.96, 0.74, 0.36), 0.30), taper=[1.0] * 13)
    O["vb"] = [vertebra(M, "vb%d" % i, 0.245, 0.215) for i in range(7)]
    O["hd"] = Giraffe(M)
    # ---- next to yours
    st.set("voce", 6.0, 4.8, sav, (0.94, 0.72, 0.46))
    O["va"] = [vertebra(M, "va%d" % i, 0.235, 0.21) for i in range(7)]
    O["vc"] = [vertebra(M, "vc%d" % i, 0.072, 0.15) for i in range(7)]
    box("b0", (-0.52, 0.1, 0.24), (0.52, 0.42, 0.12), mat("wood", (0.60, 0.42, 0.27), 0.8), 0.02), cyl("b1", (-0.52, 0.1, 0.10), 0.05, 0.2, mat("wood", (0.60, 0.42, 0.27), 0.8), 12)
    O["y2"] = Boneco(M, you=True, s=1.45)

    # ---- one bone, a ruler
    st.set("grande", 6.0, 4.8, sav, (0.46, 0.68, 0.62))
    O["vg"] = vertebra(M, "vg", 0.98, 0.66)
    O["ru"] = join("ru", [box("r0", (0, 0, 0), (0.24, 0.04, 1.30), mat("ruler", (0.98, 0.80, 0.28), 0.6), 0.01)] + [box("r1", (-0.12 + (0.05 if i % 5 else 0.075), -0.024, -0.60 + 0.048 * i), (0.10 if i % 5 else 0.15, 0.008, 0.010), M["dark"], 0.0) for i in range(26)])
    O["y3"] = Boneco(M, you=True, s=1.0)
    # ---- the pump
    st.set("sangue", 6.0, 4.8, sav, (0.36, 0.46, 0.62))
    O["g5"] = Giraffe(M)
    rd = mat("redh", (0.88, 0.12, 0.14), 0.5)
    O["he"] = join("he", [ball("h0", (-0.075, 0, 0.045), 0.098, rd, 22), ball("h1", (0.075, 0, 0.045), 0.098, rd, 22), prism("h2", [(-0.165, 0.030), (0.165, 0.030), (0.0, -0.20)], 0.12, rd, (0, 0, 0), 0.03)])
    O["dr"] = [ball("dr", (0, 0, 0), 0.036, rd, 12) for _ in range(15)]
    O["gau"] = [box("ga", (0, 0, 0), (0.20, 0.05, 1.0), mat("redk", (0.88, 0.16, 0.14), 0.5), 0.01), box("gb", (0, 0, 0), (0.20, 0.05, 1.0), mat("goldg", (1.0, 0.74, 0.12), 0.4), 0.01)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "savana":
        y = t - T_ASK
        dn = smooth((y - 0.5) / 1.0) * (0.85 + 0.15 * S(t)) if y > 0 else smooth((t - 1.9) / 0.6) * (1 - smooth((t - 3.6) / 0.6)) * 0.8
        O["g1"].set((-0.62, 0.15, 0.03), 1.0, 0.03 * S(t * 1.4), 0.25 + 0.55 * dn, 0.0 - 0.5 * (1 - dn), 0.0, dn)
        O["you"].set((0.62, -0.15, 0.03), -0.25, armL=(0.2, 0.2) if t < 2.4 or y > 0 else (2.7, -0.1), armR=(0.2, 0.2), look=(0.15, 0.40), mouth="o" if y < 0 else "laugh", brow=0.8, t=t, arrow=y > 0 or t > T_GUESS)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "conta":
        a = t - T_CONTA
        n = max(0, min(7, int((a - 1.0) / 0.62) + 1)) if a > 1.0 else 0
        x0 = -0.18
        P = [V((x0 + 0.22 * (j / 12) ** 1.5, 0.12, 0.10 + 1.90 * j / 12)) for j in range(13)]
        retube(O["ne"], [tuple(p) for p in P], [1.15 - 0.42 * j / 12 for j in range(13)])
        pts = {}
        for i, o in enumerate(O["vb"]):
            u = (i + 0.55) / 7.1
            p = V((x0 + 0.22 * u ** 1.5, 0.05, 0.10 + 1.90 * u))
            q = pop(a, 1.0 + 0.62 * i, 0.3)
            put(o, tuple(p), (0, 0.10 * u, 0), q)
            pts["n%d" % (i + 1)] = (p.x + 0.52, -0.3, p.z)
        g = O["hd"]
        g.set((x0 + 0.22 - 0.80 * 1.35, 0.12, 2.0 - 2.36 * 1.35 - 0.02), 1.35, 0, 0.15, -0.5)
        for o in list(g.root.children):
            if o is not g.head:
                o.scale = (1e-4,) * 3
        return {"pts": pts, "a": a, "n": n}
    if w == "voce":
        a = t - T_VOCE
        for i, o in enumerate(O["va"]):
            put(o, (-0.52, 0.0, 0.42 + 0.238 * i + 0.0), None, pop(a, 0.10 * i, 0.3))
        b = O["y2"].set((0.52, 0.05, 0.03), 0.0, armL=(0.2, 0.1), armR=(1.0 if a > 2.4 else 0.2, -0.1), mouth="o" if a > 1.2 else "smile", brow=0.8, t=t, arrow=False)
        # the head goes up like a lid and shows your own seven
        up = 0.62 * smooth((a - 1.2) / 0.6)
        b.head.matrix_basis = T((0, 0, up)) @ b.H
        m = b.M @ b.B
        for i, o in enumerate(O["vc"]):
            p = m @ V((0, 0, 0.42 + 0.078 * i * min(1, up / 0.55)))
            put(o, tuple(p), None, 1.4 * smooth((a - 1.3) / 0.3))
        return {"pts": {"l": (-0.02, -0.3, 1.30), "r": (1.00, -0.3, 1.04)}, "a": a}
    if w == "grande":
        a = t - T_GRANDE
        put(O["vg"], (-0.42, 0.05, 0.62 + 0.0), None, pop(a, 0.0, 0.35))
        r = smooth((a - 1.4) / 0.5)
        put(O["ru"], (lerp(-2.2, -0.98, r) + 0.10, -0.12, 0.68), None, 1.0)
        b = O["y3"].set((0.62, 0.0, 0.03), -0.35, armL=(1.5, -0.05), armR=(0.2, 0.2), look=(0.30, 0.0), mouth="o", brow=0.9, t=t, arrow=True)
        return {"pts": {"b": (-0.42, -0.3, 1.32)}, "a": a}
    if w == "sangue":
        a = t - T_SANGUE
        g = O["g5"].set((-0.52, 0.2, 0.03), 0.98, 0.0, 0.2, -0.4)
        beat = max(0.0, S(t * 7.5)) ** 3
        m = g.root.matrix_basis
        hp = m @ V((0.30, 0, 1.04))
        put(O["he"], (hp.x, hp.y - 0.28, hp.z), None, 1.05 + 0.20 * beat)
        way = [m @ V((0.32, 0, 1.14))] + [m @ p for p in g.P]
        for i, o in enumerate(O["dr"]):
            u = (t * 0.55 + i / 15) % 1
            f = u * (len(way) - 1)
            j = int(f)
            p = way[j].lerp(way[min(len(way) - 1, j + 1)], f - j)
            put(o, (p.x, p.y - 0.19 + 0.05 * u, p.z), None, S(PI * u) ** 0.4)
        for i, (o, h) in enumerate(zip(O["gau"], (0.92, 0.46))):
            k = smooth((a - 2.0 - 0.3 * i) / 0.6)
            put(o, (0.66 + 0.34 * i, -0.1, 0.06 + 0.5 * h * k), None, (1, 1, max(1e-3, h * k)) if k > 0.01 else 0.0)
        return {"pts": {"g": (0.66, -0.3, 1.14), "v": (1.00, -0.3, 0.68)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "savana":
        if row["y"] > 0:
            return ("SIM OU NÃO?", None, GOLD, INK, 64)
        return ("CHUTA UM NÚMERO", None, CREAM, INK, 60) if row["g"] < 0 else (["UNS 20?", "UNS 50?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 64)
    if w == "conta":
        return ("CONTANDO…", None, CREAM, INK, 64) if row["n"] == 0 else (str(row["n"]), None, CREAM, INK, 84) if row["n"] < 7 else ("SÓ 7 OSSOS!", None, GOLD, INK, 66)
    if w == "voce":
        return ("E NO SEU?", None, CREAM, INK, 64) if row["a"] < 1.9 else ("7 TAMBÉM!", None, TEAL, CREAM, 68)
    if w == "grande":
        return ("A DIFERENÇA É O TAMANHO", None, CREAM, INK, 50) if row["a"] < 2.0 else ("CADA UM: CERCA DE 25 CM", None, GOLD, INK, 50)
    return ("O SANGUE TEM QUE SUBIR TUDO", None, RED, CREAM, 44) if row["a"] < 2.4 else ("O DOBRO DA PRESSÃO", None, GOLD, INK, 56)


EP = dict(
    end=END, title=("QUANTOS OSSOS TEM", "O PESCOÇO DA GIRAFA?"), counter=counter, fstop=4.0,
    shots=[(0, "savana", (0, 0, 1.55), 4.9, -4, 5), (T_GUESS, "savana", (0, 0, 1.52), 4.7, 4, 5), (T_CONTA, "savana", (0, 0, 1.52), 4.7, 2, 5), (T_CONTA, "conta", (0.05, 0, 1.40), 4.6, -3, 3, "cut"), (T_VOCE, "conta", (0.05, 0, 1.38), 4.4, 3, 3), (T_VOCE, "voce", (0, 0, 1.36), 4.5, -3, 4, "cut"), (T_GRANDE, "voce", (0, 0, 1.36), 4.3, 3, 4),
           (T_GRANDE, "grande", (0, 0, 1.02), 4.0, -4, 6, "cut"), (T_SANGUE, "grande", (0, 0, 1.00), 3.8, 3, 6), (T_SANGUE, "sangue", (0, 0, 1.52), 4.8, -3, 4, "cut"), (T_ASK, "sangue", (0, 0, 1.50), 4.6, 3, 4),
           (T_ASK, "savana", (0, 0, 1.50), 4.7, 4, 5, "cut"), (T_CARD - 0.1, "savana", (0, 0, 1.48), 4.6, -3, 5), (T_CARD + 1.2, "savana", (0, 0, 0.80), 7.6, -3, 6)],
    caps=[(0.0, "ESSE PESCOÇO É ENORME"), (2.0, "TEM QUANTOS OSSOS AÍ?", GOLD, INK), (T_GUESS, "VAI, CHUTA!"), (T_CONTA, "VAMOS CONTAR JUNTOS"), (T_CONTA + 4.9, "SÉRIO, SÓ ISSO!", TEAL, CREAM), (T_VOCE, "E DENTRO DO SEU PESCOÇO"), (T_VOCE + 2.4, "VOCÊ E ELA: EMPATE", GOLD, INK), (T_GRANDE, "OLHA UM OSSO SÓ DELA"), (T_GRANDE + 2.4, "DO TAMANHO DE UMA RÉGUA", TEAL, CREAM),
          (T_SANGUE, "E ISSO DÁ TRABALHO"), (T_SANGUE + 2.6, "CORAÇÃO MUITO FORTE", GOLD, INK), (T_ASK, "QUERIA UM PESCOÇO DESSES?")],
    tags=[(T_CONTA + 1.0 + 0.62 * i, T_VOCE, "n%d" % (i + 1), str(i + 1), GOLD if i == 6 else CREAM, INK, 0, 30) for i in range(7)] + [(T_VOCE + 0.8, T_GRANDE, "l", "DELA: 7", CREAM, INK, 0, 26), (T_VOCE + 1.9, T_GRANDE, "r", "SEU: 7", TEAL, CREAM, 0, 26), (T_GRANDE + 0.4, T_SANGUE, "b", "1 OSSO DA GIRAFA", CREAM, INK, 0, 26), (T_SANGUE + 2.4, T_ASK, "g", "ELA", RED, CREAM, 0, 26), (T_SANGUE + 2.7, T_ASK, "v", "VOCÊ", GOLD, INK, 0, 26)],
    card=(T_CARD, [(GOLD, "SÓ 7 OSSOS", "igualzinho ao seu"), (TEAL, "CADA UM É GIGANTE", "cerca de 25 cm"), (RED, "O CORAÇÃO TRABALHA DOBRADO", "pra mandar sangue lá em cima")], "PRÓXIMO: PRA QUE SERVE A SOBRANCELHA?"),
    cues=[(0.2, "stomp.wav", 0.2), (2.0, "ding.wav", 0.3), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25)] + [(T_CONTA + 1.0 + 0.62 * i, "clink.wav", 0.35) for i in range(6)] + [(T_CONTA + 4.72, "ding.wav", 0.4), (T_VOCE + 1.2, "boing.wav", 0.3), (T_VOCE + 1.9, "ding.wav", 0.35), (T_GRANDE + 0.1, "stomp.wav", 0.35), (T_GRANDE + 1.5, "slide-down.wav", 0.2), (T_GRANDE + 2.0, "ding.wav", 0.3),
          (T_SANGUE + 0.3, "stomp.wav", 0.2), (T_SANGUE + 1.1, "stomp.wav", 0.2), (T_SANGUE + 2.4, "power-up.wav", 0.3), (T_ASK, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP172: "Por que o pão endurece e a bolacha amolece?" (one loses its order, the other drinks the air). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_PAO, T_GELA, T_BOL, T_POTE, T_ASK, T_CARD = 4.2, 7.8, 14.4, 19.6, 25.8, 32.4, 36.8


def bread(M, name="bread"):
    """A little French roll, cut on top; origin in the middle of its underside."""
    c, d = mat("crust", (0.82, 0.50, 0.22), 0.75), mat("crumb", (0.98, 0.88, 0.66), 0.9)
    q = [blob("b0", (0, 0, 0.17), (0.42, 0.22, 0.185), c, 34), blob("b1", (0.0, -0.060, 0.300), (0.27, 0.080, 0.055), d, 26), blob("b2", (-0.40, 0, 0.16), (0.07, 0.06, 0.05), c, 16), blob("b2", (0.40, 0, 0.16), (0.07, 0.06, 0.05), c, 16)]
    return join(name, q)


class Biscuit:
    """A round biscuit seen from the front that can bend like a wet leaf: a disc of points, laid again every picture."""

    def __init__(self, M, r=0.36, n=28, k=7):
        self.r, self.n, self.k = r, n, k
        vs, fs = [], []
        for side in (0, 1):
            for j in range(1, k + 1):
                for i in range(n):
                    vs.append((0, 0, 0))
        m = k * n
        for side in (0, 1):
            o = side * m
            for j in range(k - 1):
                for i in range(n):
                    a, b = o + j * n + i, o + j * n + (i + 1) % n
                    f = (a, b, b + n, a + n)
                    fs.append(f if side else f[::-1])
            fs.append(tuple(o + i for i in range(n)) if side == 0 else tuple(o + i for i in range(n))[::-1])
        for i in range(n):
            a, b = (k - 1) * n + i, (k - 1) * n + (i + 1) % n
            fs.append((a, b, b + m, a + m))
        self.o = mesh("bis", vs, fs, mat("bism", (0.86, 0.62, 0.32), 0.85), True)
        self.chips = [ball("chip", (0, 0, 0), 0.038, mat("choc", (0.26, 0.13, 0.07), 0.6), 14) for _ in range(9)]
        self.cp = [(0.0, 0.0)] + [(0.20 * math.cos(0.4 + i * PI / 4), 0.20 * math.sin(0.4 + i * PI / 4) * (1.0 if i % 2 else 1.25)) for i in range(8)]

    def set(self, loc, bend=0.0, tilt=0.0, s=1.0, d=0.035):
        """Flat on its back: seen a little from above; tilt turns it up towards us."""
        m = T(loc) @ R(tilt, 4, "X") @ cena.Matrix.Scale(s, 4)
        me = self.o.data
        i0 = 0
        for side in (0, 1):
            y = -d if side == 0 else d
            for j in range(1, self.k + 1):
                q = j / self.k
                rr = self.r * (q if j < self.k else 1.0)
                for i in range(self.n):
                    a = 2 * PI * i / self.n
                    w = 1 + 0.035 * math.sin(a * 14 + 0.5) * (q > 0.99)
                    b = self._b(rr * w * math.cos(a), rr * w * math.sin(a), y * (1.0 if j < self.k else 0.72), bend)
                    me.vertices[i0].co = m @ b
                    i0 += 1
        me.update()
        for o, (x, z) in zip(self.chips, self.cp):
            put(o, tuple(m @ self._b(x * self.r / 0.36, z * self.r / 0.36, -d - 0.008, bend)), None, s)

    def _b(self, x, z, y, bend):
        # the biscuit lies flat (z of the disc = depth), its two sides sag
        a = bend * x / self.r
        rad = self.r / max(bend, 1e-3)
        if bend < 1e-3:
            return V((x, z, -y))
        return V(((rad - y) * math.sin(a), z, (rad - y) * math.cos(a) - rad))


def build(st):
    M = st.M
    O = {}
    wood = mat("wood", (0.60, 0.42, 0.27), 0.8)
    wb = mat("watb", (0.28, 0.62, 0.94), 0.25)
    # ---- both on the table, over night
    st.set("mesa", 6.0, 4.8, (0.76, 0.56, 0.38), (0.94, 0.76, 0.50))
    for x in (-0.58, 0.52):
        lathe("pl", [(0.0, 0.0), (0.26, 0.0), (0.44, 0.05), (0.46, 0.065), (0.44, 0.075), (0.27, 0.025), (0.0, 0.025)], M["white"], (x, 0.0, 0.02), 48)
    O["br"] = bread(M)
    O["bi"] = Biscuit(M)
    O["you"] = Boneco(M, you=True, s=1.02)
    O["sk"] = cyl("sk", (0, 0, 0), 0.26, 0.05, mat("sunm", (1.0, 0.76, 0.20), 0.4, emit=(1, 0.7, 0.1), strength=0.4), 40, (PI / 2, 0, 0))
    O["mo"] = prism("moo", [(0.24 * math.cos(a), 0.24 * math.sin(a)) for a in [PI * 0.5 + PI * k / 14 for k in range(15)]] + [(-0.05 + 0.20 * math.cos(a) * 0.45, 0.24 * math.sin(a)) for a in [PI * 1.5 - PI * k / 14 for k in range(1, 14)]], 0.05, mat("moon", (0.96, 0.94, 0.80), 0.5, emit=(0.9, 0.9, 0.7), strength=0.3), (0, 0, 0), 0.0)
    # ---- the starch puts itself in order
    st.set("amido", 6.0, 4.8, (0.98, 0.88, 0.66), (0.60, 0.34, 0.20))
    st_ = mat("amid", (0.98, 0.84, 0.56), 0.7)
    O["ch"] = [tube("ch", [(0.05 * k, 0, 0) for k in range(17)], 0.052, st_) for _ in range(9)]
    O["bd"] = [[ball("cb", (0, 0, 0), 0.074, mat("amid2", (0.92, 0.66, 0.30), 0.7), 16) for _ in range(5)] for _ in range(9)]
    # ---- the fridge
    st.set("gela", 6.0, 4.8, (0.76, 0.56, 0.38), (0.52, 0.70, 0.78))
    fr, inn = mat("fri", (0.88, 0.90, 0.92), 0.4), mat("fri2", (0.72, 0.84, 0.94), 0.6, emit=(0.6, 0.8, 1.0), strength=0.12)
    box("f0", (0.56, 0.45, 1.06), (1.06, 0.80, 2.08), fr, 0.07), box("f1", (0.56, 0.04, 1.06), (0.88, 0.05, 1.86), inn, 0.03)
    for z in (0.62, 1.22):
        box("f2", (0.56, -0.02, z), (0.88, 0.30, 0.03), M["white"], 0.005)
    o = box("f3", (1.14, -0.36, 1.06), (0.10, 0.84, 2.02), fr, 0.03)
    O["b1"], O["b2"] = bread(M), bread(M)
    cyl("st", (-0.58, 0.0, 0.33), 0.50, 0.64, wood, 44)
    O["fl"] = [join("fk", [box("k", (0, 0, 0), (0.17, 0.018, 0.028), M["white"], 0.0)] + [prism("k2", [(-0.085 * math.cos(q) - 0.012 * math.sin(q), -0.085 * math.sin(q) + 0.012 * math.cos(q)), (-0.085 * math.cos(q) + 0.012 * math.sin(q), -0.085 * math.sin(q) - 0.012 * math.cos(q)), (0.085 * math.cos(q) + 0.012 * math.sin(q), 0.085 * math.sin(q) - 0.012 * math.cos(q)), (0.085 * math.cos(q) - 0.012 * math.sin(q), 0.085 * math.sin(q) + 0.012 * math.cos(q))], 0.018, M["white"], (0, 0, 0), 0.0) for q in (PI / 3, 2 * PI / 3)]) for _ in range(7)]
    O["ham"] = [box("rl", (0, 0, 0), (0.10, 0.02, 0.022), mat("goldg", (1.0, 0.74, 0.12), 0.4, emit=(1, 0.6, 0.05), strength=0.35), 0.0) for _ in range(6)]
    # ---- sugar drinks the air
    st.set("acucar", 6.0, 4.8, (0.76, 0.56, 0.38), (0.24, 0.36, 0.48))
    O["b3"] = Biscuit(M, 0.86)
    for x in (-0.72, 0.72):
        box("sp", (x, 0.1, 0.36), (0.22, 0.60, 0.68), wood, 0.02)
    O["su"] = [box("su", (0, 0, 0), (0.11, 0.11, 0.11), M["white"], 0.012) for _ in range(8)]
    O["wa"] = [ball("wa", (0, 0, 0), 0.050, wb, 14) for _ in range(34)]
    # ---- the jar
    st.set("pote", 6.0, 4.8, (0.76, 0.56, 0.38), (0.72, 0.52, 0.62))
    lathe("jr", [(0.0, 0.0), (0.42, 0.0), (0.46, 0.04), (0.46, 0.94), (0.40, 1.04), (0.42, 1.06), (0.43, 1.04), (0.445, 0.94), (0.445, 0.05), (0.0, 0.03)], glass("jarg", (0.84, 0.94, 1.0), 0.12), (-0.40, 0.0, 0.04), 52)
    O["lid"] = cyl("lid", (0, 0, 0), 0.47, 0.13, mat("redk", (0.88, 0.16, 0.14), 0.5), 48)
    O["jb"] = [Biscuit(M, 0.33) for _ in range(4)]
    O["w5"] = [ball("wa", (0, 0, 0), 0.050, wb, 14) for _ in range(16)]
    O["y2"] = Boneco(M, you=True, s=1.02)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "mesa":
        y = t - T_ASK
        k = smooth((t - 1.5) / 0.6) if y < 0 else 1.0            # the night goes by
        u = smooth((t - 0.6) / 1.1)
        up = smooth((t - 1.6) / 0.6)
        put(O["sk"], (-0.72 + 0.4 * u, 1.5, 1.92 - 1.5 * u), None, (1 - u) if y < 0 else 0.0)
        put(O["mo"], (0.70, 1.5, lerp(0.6, 1.92, u)), None, u * (1 - up) if y < 0 else 0.0)
        kn = max(0.0, S(t * 9)) * (t > 2.6 and t < T_GUESS)       # knocking on the bread
        put(O["br"], (-0.58, 0.0, 0.09), (0, 0, 0.15), (1.0, 1.0, 1.0 - 0.04 * k))
        lift = smooth((t - 2.5) / 0.4) if y < 0 else 0.0
        if y < 0:
            O["you"].set((-0.05, 0.70, 0.03), 0.0, armL=(1.25 + 0.35 * kn, 0.45) if t > 2.5 else (0.2, 0.2), armR=(1.35, 0.40) if t > 2.5 else (0.2, 0.2), look=(0.4 * S(t * 1.6), -0.25), mouth="smile" if t < 2.3 else "o", brow=0.7, t=t, arrow=True)
        else:
            O["you"].set((-0.05, 0.70, 0.03), 0.0, armL=(0.3, 0.9), armR=(0.3, 0.9), look=(0.35 * S(t * 1.8), -0.12), tilt=0.12 * S(t * 1.8), mouth="o", brow=0.8, t=t, arrow=True)
        h = O["you"].hand(1).translation
        p = V((0.52, 0.0, 0.14)).lerp(V((h.x + 0.24, h.y - 0.16, h.z + 0.05)), lift)
        O["bi"].set(tuple(p), 1.25 * k * max(lift, 0.25), 0.40 * lift, 1.0)
        return {"pts": {}, "g": t - T_GUESS, "y": y, "n": k}
    if w == "amido":
        a = t - T_PAO
        k = smooth((a - 1.8) / 2.6)
        for i, o in enumerate(O["ch"]):
            r = random.Random(i + 2)
            cx, cz = r.uniform(-0.45, 0.45), 0.55 + 0.21 * i
            ph, tu = r.uniform(0, 6), r.uniform(-1.2, 1.2)
            P = []
            for j in range(17):
                q = j / 16 - 0.5
                wob = 0.17 * S(9 * q + ph + t * 1.8) + 0.10 * S(17 * q - ph + t * 1.2)
                f = V((cx + 1.15 * q * C(tu) - wob * S(tu), 0.05 + 0.12 * S(5 * q + ph), min(2.28, max(0.35, cz + 1.0 * q * S(tu) + wob * C(tu)))))
                g = V((1.60 * q, 0.05, 0.52 + 0.205 * i))
                P.append(f.lerp(g, k))
            retube(o, [tuple(p) for p in P], [1.0] * 17)
            for j, b in enumerate(O["bd"][i]):
                p = P[2 + 3 * j]
                put(b, (p.x, p.y - 0.02, p.z), None, 1.0)
        return {"pts": {"p": (0.0, -0.3, 2.42)}, "a": a}
    if w == "gela":
        a = t - T_GELA
        put(O["b1"], (-0.58, 0.0, 0.65), (0, 0, 0.1), 0.98)
        put(O["b2"], (0.56, -0.04, 1.24), (0, 0, 0.1), 0.86)
        for i, o in enumerate(O["fl"]):
            r = random.Random(i)
            v = (t * 0.22 + r.random()) % 1
            put(o, (0.56 + r.uniform(-0.38, 0.38), -0.22, 2.0 - 1.75 * v), (0, t + i, 0), S(PI * v) * 0.85)
        kk = pop(a, 2.0, 0.3)
        for i, o in enumerate(O["ham"]):                        # hard as a stone
            q = PI * (0.12 + 0.152 * i)
            put(o, (0.56 + 0.52 * C(q), -0.25, 1.40 + 0.34 * S(q) + 0.0), (0, -q, 0), kk * (0.8 + 0.3 * S(t * 7)))
        return {"pts": {"l": (-0.58, -0.4, 1.22), "r": (0.56, -0.4, 1.92)}, "a": a}
    if w == "acucar":
        a = t - T_BOL
        k = smooth((a - 1.6) / 3.0)
        O["b3"].set((0.0, 0.1, 0.72 + 0.02), 1.15 * k, 0.0, 1.0, 0.055)
        # its two ends rest on the wood; the middle is where it gives way
        for i, o in enumerate(O["su"]):
            x = -0.62 + 0.177 * i
            p = O["b3"]._b(x, -0.30 + 0.24 * (i % 2), -0.115, 1.15 * k)
            put(o, (p.x, 0.1 + p.y, p.z + 0.74), (0, 1.15 * k * x / 0.86, 0.3 * i), 1.0)
        for i, o in enumerate(O["wa"]):
            r = random.Random(i)
            j = i % 8
            x = -0.62 + 0.177 * j
            q = O["b3"]._b(x, -0.36 + 0.24 * (j % 2), -0.16, 1.15 * k)
            g = V((q.x + r.uniform(-0.06, 0.06), 0.1 + q.y, q.z + 0.76))
            v = smooth((a - 0.7 - 0.09 * i) / 0.9)
            f = V((r.uniform(-1.05, 1.05), -0.25, r.uniform(1.35, 2.25) + 0.05 * S(t * 2 + i)))
            put(o, tuple(f.lerp(g, v)), None, 1 - 0.45 * smooth((v - 0.9) / 0.1))
        return {"pts": {"s": (0.0, -0.4, 1.10), "w": (0.55, -0.4, 2.30)}, "a": a}
    if w == "pote":
        a = t - T_POTE
        cl = smooth((a - 0.7) / 0.5)
        put(O["lid"], (-0.40, 0.0, 1.13 + 0.62 * (1 - cl)), (0, 0.2 * (1 - cl), 0), 1.0)
        for i, b in enumerate(O["jb"]):
            b.set((-0.40 + 0.03 * (-1) ** i, 0.0, 0.17 + 0.15 * i), 0.0, 0.0, 1.0)
        for i, o in enumerate(O["w5"]):                         # the damp air stays outside
            r = random.Random(i)
            v = (a * 0.5 + r.random()) % 1
            sg = -1 if i % 2 else 1
            x = -0.40 + sg * lerp(0.95, 0.54, S(PI * v))
            put(o, (x, -0.10, 0.35 + 0.72 * r.random() + 0.05 * S(t * 3 + i)), None, smooth((a - 1.0) / 0.4) * S(PI * v) ** 0.3)
        O["y2"].set((0.70, 0.15, 0.03), -0.25, armL=(1.35 if a < 1.4 else 0.3, 0.2), armR=(0.2, 0.2 + 2.0 * (a > 3.2)), look=(0.3, -0.05), mouth="smile", t=t, arrow=False)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "mesa":
        if row["y"] > 0:
            return ("BISCOITO OU BOLACHA?", None, GOLD, INK, 54)
        return ("HOJE", None, CREAM, INK, 64) if t < 1.3 else ("NO DIA SEGUINTE…", None, GOLD, INK, 56) if row["g"] < 0 else (["O AR ENTRA NO PÃO?", "É SÓ FALTA DE ÁGUA?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 54)
    if w == "amido":
        return ("AMIDO DO PÃO FRESCO", None, CREAM, INK, 54) if row["a"] < 2.0 else ("ELE SE ARRUMA… E ENDURECE", None, GOLD, INK, 46)
    if w == "gela":
        return ("NO FRIO É MAIS RÁPIDO!", None, RED, CREAM, 52)
    if w == "acucar":
        return ("BOLACHA: SECA E DOCE", None, CREAM, INK, 54) if row["a"] < 1.6 else ("PUXA A ÁGUA DO AR", None, TEAL, CREAM, 56)
    return ("POTE FECHADO", None, TEAL, CREAM, 62)


EP = dict(
    end=END, title=("POR QUE O PÃO ENDURECE", "E A BOLACHA AMOLECE?"), counter=counter, fstop=4.0,
    shots=[(0, "mesa", (0, 0, 1.06), 4.0, -4, 11), (T_GUESS, "mesa", (0, 0, 1.02), 3.7, 4, 11), (T_PAO, "mesa", (0, 0, 1.02), 3.7, 2, 11), (T_PAO, "amido", (0, 0, 1.36), 4.4, -3, 3, "cut"), (T_GELA, "amido", (0, 0, 1.36), 4.2, 3, 3), (T_GELA, "gela", (0, 0, 1.16), 4.3, -4, 7, "cut"), (T_BOL, "gela", (0, 0, 1.16), 4.1, 3, 7),
           (T_BOL, "acucar", (0, 0, 1.14), 4.1, -3, 9, "cut"), (T_POTE, "acucar", (0, 0, 1.12), 3.9, 3, 9), (T_POTE, "pote", (0, 0, 1.06), 4.0, -4, 8, "cut"), (T_ASK, "pote", (0, 0, 1.04), 3.9, 3, 8),
           (T_ASK, "mesa", (0, 0, 1.04), 3.9, 4, 11, "cut"), (T_CARD - 0.1, "mesa", (0, 0, 1.04), 3.8, -3, 11), (T_CARD + 1.2, "mesa", (0, 0, 0.72), 7.0, -3, 10)],
    caps=[(0.0, "OS DOIS FICARAM NA MESA"), (2.3, "UM ENDURECEU, O OUTRO AMOLECEU", GOLD, INK), (T_GUESS, "COMO PODE?"), (T_PAO, "BEM DE PERTO, NO PÃO"), (T_PAO + 3.2, "NÃO É SÓ SECAR!", GOLD, INK), (T_GELA, "NÃO GUARDA NA GELADEIRA"), (T_GELA + 2.4, "LÁ ELE ENDURECE ANTES", TEAL, CREAM), (T_BOL, "AGORA, A BOLACHA"), (T_BOL + 2.6, "O AÇÚCAR BEBE A UMIDADE", TEAL, CREAM),
          (T_POTE, "POR ISSO EXISTE O POTE"), (T_POTE + 2.8, "O AR ÚMIDO FICA DE FORA", GOLD, INK), (T_ASK, "AGORA A BRIGA DE VERDADE")],
    tags=[(T_GELA + 0.5, T_BOL, "l", "NA MESA", CREAM, INK, 0, 28), (T_BOL + 0.5, T_POTE, "s", "AÇÚCAR", GOLD, INK, 0, 26), (T_BOL + 0.5, T_BOL + 2.4, "w", "UMIDADE DO AR", TEAL, CREAM, 0, 26)],
    card=(T_CARD, [(GOLD, "PÃO: O AMIDO SE ARRUMA", "e ele fica duro"), (RED, "GELADEIRA PIORA", "no frio é mais rápido"), (TEAL, "BOLACHA BEBE O AR", "guarda no pote fechado")], "PRÓXIMO: O VENTILADOR ESFRIA O AR?"),
    cues=[(0.8, "slide-down.wav", 0.2), (1.7, "rooster.wav", 0.18), (2.6, "knock.wav", 0.35), (3.3, "knock.wav", 0.3), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_PAO + 1.8, "zip-up.wav", 0.25), (T_PAO + 4.4, "stomp.wav", 0.3), (T_GELA + 0.2, "wind_mighty.wav", 0.08), (T_GELA + 2.0, "clink.wav", 0.4),
          (T_BOL + 1.0, "drip.wav", 0.3), (T_BOL + 1.8, "drip.wav", 0.3), (T_BOL + 3.0, "slide-down.wav", 0.25), (T_POTE + 1.2, "clonk.wav", 0.35), (T_POTE + 2.8, "ding.wav", 0.3), (T_ASK, "boing.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

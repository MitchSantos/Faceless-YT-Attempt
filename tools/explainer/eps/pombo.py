"""CuboLab EP169: "Por que o pombo balança a cabeça?" (the head waits so that the eye sees). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_TRAVA, T_OLHO, T_ESTEIRA, T_TODOS, T_ASK, T_CARD = 4.2, 7.8, 14.0, 20.0, 26.4, 32.4, 36.8
STEP, BEAT = 0.30, 0.62                                          # metres and seconds of one step


class Pigeon:
    """Looks to +x. The head shoots forward and then waits in one place while the body walks on."""

    def __init__(self, M, hen=False):
        g, d, gr = mat("pg", (0.52, 0.56, 0.64), 0.8), mat("pgd", (0.30, 0.33, 0.40), 0.8), mat("pgn", (0.22, 0.52, 0.42), 0.45)
        if hen:
            g = gr = mat("hen", (0.90, 0.80, 0.62), 0.8)
            d = mat("hend", (0.72, 0.46, 0.24), 0.8)
        self.body = empty("pb")
        q = [blob("b0", (0, 0, 0.36), (0.26, 0.17, 0.165), g, 32), blob("b1", (0.13, 0, 0.42), (0.15, 0.13, 0.15), g, 28), prism("b2", [(-0.18, 0.36), (-0.46, 0.25), (-0.44, 0.33), (-0.18, 0.44)], 0.15, d, (0, 0, 0), 0.02)]
        for s in (-1, 1):
            q += [blob("b3", (-0.05, s * 0.145, 0.385), (0.21, 0.045, 0.105), mat("henw", (0.80, 0.60, 0.36), 0.8) if hen else mat("pgw", (0.62, 0.66, 0.72), 0.8), 26), prism("b4", [(-0.14, 0.42), (-0.10, 0.28), (-0.06, 0.28), (-0.10, 0.42)], 0.015, d, (0, s * 0.192, 0), 0.004), prism("b4", [(-0.05, 0.43), (-0.01, 0.29), (0.03, 0.29), (-0.01, 0.43)], 0.015, d, (0, s * 0.190, 0), 0.004)]
        for o in q:
            o.parent = self.body
        self.neck = tube("pn", [(0, 0, 0.1 * k) for k in range(9)], 0.085, gr, taper=[1.0] * 9)
        self.head = empty("ph")
        q = [blob("h0", (0, 0, 0), (0.105, 0.085, 0.090), g, 28), prism("h1", [(0.085, 0.026), (0.200, -0.022), (0.085, -0.034)], 0.045, mat("pgb", (0.26, 0.24, 0.26), 0.6), (0, 0, 0), 0.008), blob("h2", (0.10, 0, 0.024), (0.028, 0.026, 0.018), M["white"], 14)]
        if hen:
            rd = mat("comb", (0.88, 0.16, 0.14), 0.6)
            q += [prism("h5", [(-0.05, 0.075), (-0.055, 0.16), (-0.025, 0.12), (0.0, 0.18), (0.028, 0.125), (0.058, 0.155), (0.070, 0.070)], 0.03, rd, (0, 0, 0), 0.008), blob("h6", (0.10, 0, -0.075), (0.026, 0.022, 0.045), rd, 14)]
        for s in (-1, 1):
            q += [ball("h3", (0.030, s * 0.070, 0.022), 0.031, mat("pge", (0.96, 0.46, 0.14), 0.4), 18), ball("h4", (0.036, s * 0.092, 0.024), 0.017, M["eye"], 12)]
        for o in q:
            o.parent = self.head
        r = mat("pgl", (0.90, 0.40, 0.34), 0.7)
        self.leg = []
        for s in (-1, 1):
            e = empty("pl")
            for o in (tube("l0", [(0, 0, 0), (0.01, 0, -0.12), (0.0, 0, -0.235)], 0.018, r), prism("l1", [(-0.05, -0.245), (0.10, -0.245), (0.10, -0.228), (0.0, -0.215), (-0.05, -0.228)], 0.075, r, (0, 0, 0), 0.006)):
                o.parent = e
            self.leg.append((e, s))

    def set(self, x, y, d, s=1.0, z=0.03, still=False, bob=1.0, run=True, face=0.0):
        """d: metres walked (at s 1). still: the head rides along with the body (nothing moves past it)."""
        n = d / STEP
        k, ph = math.floor(n), n - math.floor(n)
        hx = (k + smooth((ph - 0.62) / 0.38) - n + 0.38) * STEP * bob * (0.0 if still else 1.0)
        m = T((x, y, z)) @ R(face, 4, "Z") @ cena.Matrix.Scale(s, 4)
        self.body.matrix_basis = m @ T((0, 0, 0.012 * abs(math.sin(PI * n)) * run))
        h = V((0.27 + hx, 0, 0.690))
        b = V((0.19, 0, 0.44))
        P = [b.lerp(h + V((-0.03, 0, -0.04)), j / 8) + V((0.03 * math.sin(PI * j / 8), 0, 0)) for j in range(9)]
        retube(self.neck, [tuple(m @ p) for p in P], [s * (1.55 - 0.70 * j / 8) for j in range(9)])
        self.head.matrix_basis = m @ T(h)
        for e, sg in self.leg:
            a = 0.62 * math.sin(PI * n + (0 if sg > 0 else PI)) * run
            e.matrix_basis = m @ T((0.0, sg * 0.07, 0.262)) @ R(-a, 4, "Y")
        self.hx = (m @ h)
        return self


def tree(M, x, y, s=1.0):
    cyl("tr", (x, y, 0.45 * s), 0.07 * s, 0.9 * s, mat("wood", (0.50, 0.34, 0.22), 0.8), 14)
    blob("tl", (x, y, 1.15 * s), (0.42 * s, 0.30 * s, 0.46 * s), mat("leafg", (0.34, 0.60, 0.30), 0.8), 24)


def picture(M, name):
    """What the eye sees: a small seed on the ground, drawn as a card."""
    q = [box("k0", (0, 0.02, 0), (0.92, 0.03, 0.92), mat("cardg", (0.66, 0.80, 0.56), 0.8), 0.02)]
    q += [prism("k1", [(-0.44, -0.44), (0.44, -0.44), (0.44, -0.16), (-0.44, -0.12)], 0.02, mat("cards", (0.78, 0.66, 0.46), 0.8), (0, -0.005, 0), 0.0), blob("k2", (0.02, -0.03, -0.26), (0.12, 0.03, 0.075), mat("seedm", (0.94, 0.66, 0.16), 0.5), 20)]
    q += [prism("k3", [(-0.30, -0.12), (-0.24, -0.12), (-0.24, 0.10), (-0.30, 0.10)], 0.02, mat("wood", (0.50, 0.34, 0.22), 0.8), (0, -0.01, 0), 0.0), blob("k4", (-0.27, -0.02, 0.20), (0.15, 0.02, 0.15), mat("leafg", (0.34, 0.60, 0.30), 0.8), 18)]
    return join(name, q)


def build(st):
    M = st.M
    O = {}
    # ---- the square
    st.set("praca", 6.0, 4.8, (0.76, 0.70, 0.60), (0.58, 0.80, 0.90))
    tree(M, -1.35, 1.5), tree(M, 1.45, 1.6, 1.1)
    for x in (-0.35, 0.35):
        box("bl", (x, 1.35, 0.14), (0.07, 0.30, 0.28), M["dark"], 0.01)
    box("bs", (0, 1.35, 0.31), (1.1, 0.34, 0.06), mat("wood", (0.60, 0.42, 0.27), 0.8), 0.01), box("bb", (0, 1.52, 0.58), (1.1, 0.05, 0.28), mat("wood", (0.60, 0.42, 0.27), 0.8), 0.01)
    O["p1"] = Pigeon(M)
    O["you"] = Boneco(M, you=True, s=1.0)
    # ---- the head waits
    st.set("trava", 6.0, 4.8, (0.76, 0.70, 0.60), (0.94, 0.72, 0.46))
    O["p2"] = Pigeon(M)
    ye = mat("goldg", (1.0, 0.74, 0.12), 0.4, emit=(1, 0.6, 0.05), strength=0.35)
    O["lin"] = box("lin", (0, 0, 0), (0.022, 0.02, 1.0), ye, 0.0)
    O["til"] = [box("ti", (0, 0, 0), (0.28, 0.9, 0.012), mat("tile", (0.66, 0.60, 0.50), 0.8), 0.0) for _ in range(14)]
    # ---- what the eye sees
    st.set("olho", 6.0, 4.8, (0.76, 0.70, 0.60), (0.30, 0.42, 0.56))
    O["pic"] = [picture(M, "pic%d" % i) for i in range(4)]
    O["gh"] = O["pic"][2:]
    for x in (-0.60, 0.60):
        for a, b, c, d in ((0, 0.52, 1.10, 0.09), (0, -0.52, 1.10, 0.09), (0.52, 0, 0.09, 1.10), (-0.52, 0, 0.09, 1.10)):
            box("fr", (x + a, -0.10, 1.70 + b), (c, 0.10, d), M["white"], 0.02)
    O["p3"] = [Pigeon(M) for _ in range(2)]
    # ---- the treadmill
    st.set("esteira", 6.0, 4.8, (0.80, 0.68, 0.52), (0.62, 0.52, 0.72))
    dk = mat("belt", (0.20, 0.21, 0.25), 0.7)
    box("tm", (0, 0.1, 0.24), (2.30, 0.74, 0.12), dk, 0.05), box("tb", (0, -0.29, 0.24), (2.36, 0.06, 0.16), mat("tmr", (0.86, 0.26, 0.22), 0.5), 0.02)
    for x in (-1.0, 1.0):
        box("tf", (x, 0.1, 0.11), (0.12, 0.70, 0.18), M["dark"], 0.02)
    O["mk"] = [box("mk", (0, 0, 0), (0.05, 0.60, 0.008), mat("mkm", (0.80, 0.80, 0.82), 0.7), 0.0) for _ in range(8)]
    O["p4"] = Pigeon(M)
    O["sci"] = Boneco(M, shirt=mat("coat", (0.90, 0.92, 0.94), 0.8), skin=3, hair=2, s=1.02)
    # ---- others do it too
    st.set("todos", 6.0, 4.8, (0.52, 0.70, 0.40), (0.60, 0.82, 0.92))
    O["p5"] = Pigeon(M)
    O["hen"] = Pigeon(M, hen=True)
    O["y2"] = Boneco(M, you=True, s=1.02)
    O["ar"] = [arrow("aa", m, 0.34, 0.10) for m in (mat("tealg", (0.08, 0.60, 0.56), 0.4, emit=(0.03, 0.5, 0.45), strength=0.2), mat("goldg", (1.0, 0.74, 0.12), 0.4, emit=(1, 0.6, 0.05), strength=0.35))]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    v = STEP / BEAT
    if w == "praca":
        y = t - T_ASK
        s = 1.20
        q = t + 0.5
        go, turn = 1.50 / (v * s), 0.45                         # walk across, turn round, walk back
        k, u = divmod(q, go + turn)
        w_ = min(u, go)
        x = -0.75 + v * s * w_
        if k % 2:
            x = -x
        f = PI * (k + smooth((u - go) / turn))
        if y < 0:
            O["p1"].set(x, -0.35, k * go * v + w_ * v, s, face=f, run=u < go)
        else:                                                   # now the pigeon watches you
            O["p1"].set(0.66, -0.30, 0.05 + 0.25 * STEP * smooth((y % 2.6 - 2.0) / 0.2) * (1 - smooth((y % 2.6 - 2.4) / 0.2)), 1.30, face=PI, run=False)
        if y < 0:
            O["you"].set((0.55, 0.92, 0.03), 0.0, armL=(0.2, 0.2), armR=(0.2, 0.2) if t < 1.9 else (1.9, -0.25), look=(max(-0.6, min(0.6, (x - 0.55) * 0.5)), -0.25), mouth="o", brow=0.6, s=1.32, t=t, arrow=True)
        else:                                                   # you try it as well
            n = y / BEAT
            p_, u_ = divmod(y, 2.4)
            O["you"].set((lerp(-0.90, -0.15, u_ / 2.4 if p_ % 2 == 0 else 1 - u_ / 2.4), 0.10, 0.03), PI / 2 * 0.75 * (lerp(-1, 1, smooth(u_ / 0.25)) if p_ % 2 == 0 else lerp(1, -1, smooth(u_ / 0.25))), armL=(-0.5, 0.75), armR=(-0.5, 0.75), look=(0.0, 0.30 * S(2 * PI * n)), lean=0.12 + 0.12 * S(2 * PI * n), walk=y * 0.9, mouth="laugh", t=t, arrow=True)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "trava":
        a = t - T_TRAVA
        sl = 0.45                                               # slow motion
        d = a * v * sl + 0.02
        s = 2.10
        n = d / STEP
        x = -0.95 + 0.0
        cam = d * s                                             # the camera walks along with the bird
        O["p2"].set(-0.12, 0.0, d, s)
        h = O["p2"].hx
        ph = n - math.floor(n)
        on = 1.0 if ph < 0.62 else 0.0
        put(O["lin"], (h.x + 0.02, 0.62, 1.50), None, (1, 1, 1.9))
        for i, o in enumerate(O["til"]):
            put(o, (((i * 0.62 - cam) % 8.68) - 4.0, 0.1, 0.030), None, 1.0)
        return {"pts": {"h": (h.x + 0.05, -0.4, 2.30), "b": (-0.40, -0.4, 0.42)}, "a": a, "on": on}
    if w == "olho":
        a = t - T_OLHO
        for i, x in enumerate((-0.60, 0.60)):
            j = 0.10 * S(t * 19) if i == 0 else 0.0
            put(O["pic"][i], (x + j, 0.0, 1.70), None, 1.0)
        for i, o in enumerate(O["gh"]):
            put(o, (0, 5, -5), None, 0.0)
        d = t * v
        for i, p in enumerate(O["p3"]):
            p.set((-0.68, 0.52)[i], 0.0, d, 1.0, still=i == 0)
        return {"pts": {"l": (-0.60, -0.4, 1.02), "r": (0.60, -0.4, 1.02)}, "a": a}
    if w == "esteira":
        a = t - T_ESTEIRA
        go = smooth((a - 0.5) / 0.5)
        d = max(0.0, a - 0.7) * v
        for i, o in enumerate(O["mk"]):
            put(o, (((i * 0.29 - d * 1.45) % 2.2) - 1.1, 0.1, 0.306), None, 1.0)
        O["p4"].set(-0.36, 0.05, d, 1.45, z=0.305, still=False, bob=0.12, run=go)
        O["sci"].set((0.76, 0.85, 0.03), -0.35, armL=(1.2, -0.1), armR=(0.3, 0.2), look=(0.3, -0.05), mouth="o" if a > 3 else "smile", brow=0.8 * (a > 3), t=t, arrow=False)
        return {"pts": {"h": (0.22, -0.4, 1.62)}, "a": a}
    if w == "todos":
        a = t - T_TODOS
        d = t * v
        # two halves of one step, side by side with the words
        ph = (a / 2.4) % 1
        one = ph < 0.5
        dd = STEP * (0.02 + (0.60 * ph / 0.5 if one else 0.62 + 0.36 * (ph - 0.5) / 0.5)) + STEP * math.floor(a / 2.4)
        for j, p in enumerate((O["p5"], O["hen"])):
            on = (a > 2.6) == (j == 1)
            p.set(-0.52, 0.0 if on else 60.0, dd, 1.60)
        put(O["ar"][0], (0.10, -0.45, 1.62), (0, 0, 0), 0.0 if one else 1.15)
        put(O["ar"][1], (-0.55, -0.55, 0.62), (0, 0, 0), 1.15 if one else 0.0)
        O["y2"].set((0.90, 0.75, 0.03), -0.3, armL=(0.2, 0.2), armR=(0.2, 0.2), look=(0.3, 0.05), mouth="smile", t=t, arrow=False)
        return {"pts": {}, "a": a, "one": one}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "praca":
        if row["y"] > 0:
            return ("TENTA AÍ!", None, GOLD, INK, 66)
        return ("PRA FRENTE E PRA TRÁS…", None, CREAM, INK, 50) if row["g"] < 0 else (["TÁ OUVINDO MÚSICA?", "É PRA NÃO CAIR?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 54)
    if w == "trava":
        return ("CABEÇA PARADA", "O CORPO CONTINUA", GOLD, INK, 60) if row["on"] else ("PULO PRA FRENTE!", None, TEAL, CREAM, 60)
    if w == "olho":
        return ("O QUE O OLHO VÊ", None, CREAM, INK, 58)
    if w == "esteira":
        return ("POMBO NA ESTEIRA", "TESTE DE 1978", CREAM, INK, 58) if row["a"] < 2.8 else ("QUASE PAROU DE BALANÇAR", None, GOLD, INK, 48)
    return ("1: O CORPO ANDA", None, GOLD, INK, 58) if row["one"] else ("2: A CABEÇA PULA", None, TEAL, CREAM, 58)


EP = dict(
    end=END, title=("POR QUE O POMBO", "BALANÇA A CABEÇA?"), counter=counter, fstop=4.0,
    shots=[(0, "praca", (0, 0, 1.05), 4.0, -4, 8), (T_GUESS, "praca", (0, 0, 1.05), 3.8, 4, 8), (T_TRAVA, "praca", (0, 0, 1.05), 3.8, 1, 8), (T_TRAVA, "trava", (0.05, 0, 1.22), 4.2, -3, 4, "cut"), (T_OLHO, "trava", (0.05, 0, 1.20), 4.0, 3, 4), (T_OLHO, "olho", (0, 0, 1.30), 4.3, -3, 5, "cut"), (T_ESTEIRA, "olho", (0, 0, 1.28), 4.1, 3, 5),
           (T_ESTEIRA, "esteira", (0, 0, 1.08), 4.1, -4, 8, "cut"), (T_TODOS, "esteira", (0, 0, 1.06), 3.9, 3, 8), (T_TODOS, "todos", (0, 0, 1.10), 4.0, -3, 6, "cut"), (T_ASK, "todos", (0, 0, 1.08), 3.8, 3, 6),
           (T_ASK, "praca", (0, 0, 1.05), 4.0, 3, 8, "cut"), (T_CARD - 0.1, "praca", (0, 0, 1.05), 3.9, -3, 8), (T_CARD + 1.2, "praca", (0, 0, 0.75), 7.2, -3, 8)],
    caps=[(0.0, "TODO POMBO ANDA ASSIM"), (1.9, "PARECE QUE TÁ DIZENDO SIM", GOLD, INK), (T_GUESS, "POR QUÊ?"), (T_TRAVA, "EM CÂMERA LENTA"), (T_TRAVA + 2.8, "ELA FICA PARADA NO AR", GOLD, INK), (T_OLHO, "SE A CABEÇA ANDASSE JUNTO…"), (T_OLHO + 2.8, "PARADA, ELE ENXERGA BEM", TEAL, CREAM),
          (T_ESTEIRA, "NA ESTEIRA, NADA PASSA POR ELE"), (T_ESTEIRA + 2.8, "ENTÃO NÃO PRECISA!", GOLD, INK), (T_TODOS, "É SEMPRE EM DOIS TEMPOS"), (T_TODOS + 2.8, "A GALINHA FAZ IGUAL", TEAL, CREAM), (T_ASK, "VOCÊ CONSEGUE ANDAR ASSIM?")],
    tags=[(T_OLHO + 0.6, T_ESTEIRA, "l", "TREMIDO", RED, CREAM, 0, 28), (T_OLHO + 0.6, T_ESTEIRA, "r", "NÍTIDO", TEAL, CREAM, 0, 28)],
    card=(T_CARD, [(GOLD, "A CABEÇA FICA PARADA", "enquanto o corpo anda"), (TEAL, "ASSIM ELE ENXERGA BEM", "comida, gato, tudo"), (RED, "NA ESTEIRA QUASE PAROU", "porque nada passava por ele")], "PRÓXIMO: POR QUE A VEIA PARECE AZUL?"),
    cues=[(0.1, "squeak.wav", 0.12), (1.9, "ding.wav", 0.3), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_TRAVA, "slide-down.wav", 0.25), (T_TRAVA + 2.8, "ding.wav", 0.3), (T_OLHO + 0.5, "chains_fall.wav", 0.10), (T_OLHO + 2.8, "sparkle.wav", 0.3), (T_ESTEIRA + 0.6, "power-up.wav", 0.3), (T_ESTEIRA + 2.8, "ding.wav", 0.35),
          (T_TODOS, "clink.wav", 0.25), (T_TODOS + 1.2, "boing.wav", 0.25), (T_TODOS + 2.4, "clink.wav", 0.25), (T_TODOS + 3.6, "boing.wav", 0.25), (T_ASK, "boing.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

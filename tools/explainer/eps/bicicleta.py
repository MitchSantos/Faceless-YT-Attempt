"""CuboLab EP151: "Por que a bicicleta não cai andando?" (it steers into the fall by itself). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import arrow, cross  # noqa: E402

END = 42.0
T_GUESS, T_FALL, T_LEAN, T_TEST, T_SO, T_ASK, T_CARD = 4.2, 7.8, 13.0, 20.0, 27.0, 32.4, 36.8


class Bike:
    """A bicycle that runs towards +x. The front (fork, wheel, bars) turns; the whole bike leans about the ground line."""

    def __init__(self, M, col, r=0.40, n="", small=False):
        f, ty, hub = mat("bf" + n, col, 0.4), mat("bty", (0.14, 0.14, 0.16), 0.8), mat("bhub", (0.80, 0.82, 0.84), 0.35)
        self.r = r
        self.root = empty("bike")
        self.W = []

        def whl(x):
            e = empty("wh")
            ring("w0", (0, 0, 0), r, 0.034, ty, (PI / 2, 0, 0), 48).parent = e
            ring("w1", (0, 0, 0), r * 0.90, 0.012, hub, (PI / 2, 0, 0), 40).parent = e
            for k in range(8):
                a = PI * k / 8
                tube("sp", [(-r * 0.9 * math.cos(a), 0, -r * 0.9 * math.sin(a)), (r * 0.9 * math.cos(a), 0, r * 0.9 * math.sin(a))], 0.007, hub).parent = e
            cyl("hb", (0, 0, 0), 0.040, 0.10, hub, 18, (PI / 2, 0, 0)).parent = e
            e.location = (x, 0, r)
            self.W.append(e)
            return e
        whl(-0.52).parent = self.root
        A, B_, C_, D_ = (-0.52, 0, r), (-0.24, 0, 0.86), (-0.10, 0, 0.36), (0.32, 0, 0.90)
        for p, q in ((A, B_), (A, C_), (C_, B_), (B_, D_), (C_, D_)):
            tube("fr", [p, q], 0.030, f).parent = self.root
        for o in (tube("fr", [B_, (-0.27, 0, 0.97)], 0.022, hub), blob("sd", (-0.29, 0, 1.00), (0.16, 0.075, 0.040), M["dark"], 22), cyl("cr", (-0.10, 0, 0.36), 0.10, 0.03, hub, 26, (PI / 2, 0, 0))):
            o.parent = self.root
        self.fr = empty("front", (0.35, 0, 0.90), self.root)     # turns round a slanted axis
        x = 0.52 - 0.35
        e = whl(0)
        e.parent, e.location = self.fr, (x, 0, r - 0.90)
        for o in (tube("fk", [(-0.015, 0, 0.06), (x, 0, r - 0.90)], 0.028, f), tube("st", [(-0.015, 0, 0.06), (-0.05, 0, 0.17)], 0.024, hub), tube("hbr", [(-0.31, -0.25, 0.15), (-0.17, -0.26, 0.19), (-0.06, -0.22, 0.20), (-0.04, 0, 0.18), (-0.06, 0.22, 0.20), (-0.17, 0.26, 0.19), (-0.31, 0.25, 0.15)], 0.024, M["dark"])):
            o.parent = self.fr

    def set(self, loc, yaw=0.0, lean=0.0, steer=0.0, roll=0.0, s=1.0):
        """lean > 0: to its right side (-y at yaw 0). steer > 0: the front turns to the right."""
        self.root.matrix_basis = T(V(loc)) @ R(yaw, 4, "Z") @ R(lean, 4, "X") @ cena.Matrix.Scale(s, 4)
        self.fr.matrix_basis = T((0.35, 0, 0.90)) @ R(-0.20, 4, "Y") @ R(-steer, 4, "Z") @ R(0.20, 4, "Y")
        for e in self.W:
            e.rotation_euler = (0, roll / self.r, 0)
        return self


def build(st):
    M = st.M
    O = {}
    # ---- the street
    st.set("rua", 6.4, 4.6, (0.56, 0.58, 0.60), (0.58, 0.80, 0.90))
    box("pav", (0, 1.45, 0.09), (6.2, 1.3, 0.14), mat("pave", (0.84, 0.80, 0.72), 0.8), 0.03)
    O["ln"] = [box("ln", (0, 0, 0.035), (0.50, 0.09, 0.012), M["white"], 0.004) for _ in range(6)]
    O["tr"] = [join("tree", [cyl("t0", (0, 0, 0.40), 0.065, 0.8, mat("trunk", (0.46, 0.30, 0.18), 0.8), 14), blob("t1", (0, 0, 1.05), (0.40, 0.34, 0.42), mat("leafb", (0.34, 0.62, 0.34), 0.8), 24)]) for _ in range(3)]
    O["bk"] = Bike(M, (0.92, 0.34, 0.24))
    O["you"] = Boneco(M, you=True, s=0.94)
    # ---- seen from the front
    st.set("frente", 5.8, 4.6, (0.56, 0.58, 0.60), (0.94, 0.72, 0.46))
    O["b2"] = Bike(M, (0.92, 0.34, 0.24))
    red = mat("redg", (0.92, 0.18, 0.12), 0.4, emit=(1, 0.1, 0.05), strength=0.2)
    grn = mat("teag", (0.08, 0.64, 0.56), 0.4, emit=(0.02, 0.6, 0.5), strength=0.15)
    O["a1"] = [tube("a1", [(0, 0, 0)] * 21, 0.036, m) for m in (red,)]
    O["fw"] = arrow("fw", grn, 0.55, 0.13)
    O["a2"] = [prism("a2", [(0, -0.12), (0.22, 0), (0, 0.12)], 0.07, m, (0, 0, 0), 0.01) for m in (red,)]
    O["ball"] = ball("wt", (0, 0, 0), 0.13, mat("wtm", (0.98, 0.76, 0.20), 0.4), 26)
    O["tk"] = tube("tk", [(0, 0, 0)] * 61, 0.020, mat("track", (0.36, 0.36, 0.38), 0.9))
    # ---- the strange bike of 2011
    st.set("teste", 6.2, 4.6, (0.78, 0.74, 0.66), (0.26, 0.38, 0.50))
    O["sb"] = empty("strange")
    f2 = mat("sbf", (0.96, 0.70, 0.20), 0.4)
    q = [tube("s0", [(-0.55, 0, 0.42), (0.10, 0, 0.98), (0.50, 0, 0.92)], 0.040, f2), tube("s1", [(-0.55, 0, 0.14), (-0.55, 0, 0.46)], 0.034, f2), tube("s2", [(-0.62, 0, 0.46), (-0.72, 0, 1.18)], 0.030, f2), blob("s3", (-0.73, 0, 1.22), (0.15, 0.11, 0.11), mat("lead", (0.44, 0.48, 0.56), 0.4), 22), tube("s6", [(0.50, 0, 0.92), (0.54, 0, 0.12)], 0.034, f2), tube("s7", [(0.52, 0, 0.62), (0.92, 0, 0.66)], 0.028, f2), blob("s8", (0.95, 0, 0.66), (0.12, 0.10, 0.10), mat("lead", (0.44, 0.48, 0.56), 0.4), 20)]
    for o in q:
        o.parent = O["sb"]
    O["sw"] = []
    for x in (-0.55, 0.55):
        for z, k in ((0.115, 1), (0.335, -1)):
            e = join("sw", [cyl("w0", (0, 0, 0), 0.112, 0.045, M["dark"] if k > 0 else mat("cw", (0.30, 0.66, 0.70), 0.45), 34, (PI / 2, 0, 0)), box("w1", (0, -0.026, 0), (0.17, 0.012, 0.030), M["white"], 0.003)])
            e.parent, e.location = O["sb"], (x, -0.03, z)
            O["sw"].append((e, k))
    O["sg"] = []
    for i, wd in enumerate(("GIRO", "RASTRO")):
        e = join("sg", [box("g0", (0, 0, 0), (1.10, 0.07, 0.42), M["white"], 0.04), text(wd, (0, -0.045, -0.0), 0.24, M["dark"])])
        x_ = cross("gx", mat("redg", (0.92, 0.18, 0.12), 0.4, emit=(1, 0.1, 0.05), strength=0.2), 0.17, 0.055, 0.05)
        x_.parent, x_.location = e, (0.40, -0.07, 0.14)
        O["sg"].append((e, x_))
    O["sci"] = [Boneco(M, shirt=M["white"], skin=k, hair=h, s=0.86, long_hair=l) for k, h, l in ((0, 3, False), (3, 0, True))]
    return O


def bend(o, tip, c, r, a0, a1, y):
    """A bent arrow in the picture plane round c, from a0 to a1 (clockwise from the top)."""
    e = a0 + (a1 - a0) * 0.8
    P = [(c[0] + r * math.sin(lerp(a0, e, k / 20)), y, c[1] + r * math.cos(lerp(a0, e, k / 20))) for k in range(21)]
    retube(o, P)
    tip.location = P[-1]
    tip.rotation_euler = (0, e + (0 if a1 > a0 else PI), 0)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "rua":
        y = t - T_ASK
        a = t - T_FALL
        run = 0 <= a < T_LEAN - T_FALL
        if y > 0:
            d, le = 2.2 * t, 0.05 * S(t * 2.4)
        elif not run:
            d, le = 2.2 * t, 0.16 * S(t * 1.7)
        else:                                                   # it stands still, and falls
            d = 2.2 * T_FALL
            k = max(0.0, a - 0.9)
            le = -1.32 * min(1.0, (k / 1.1) ** 2.2) if k > 0 else 0.03 * S(a * 9)
            if le <= -1.319:
                le = -1.32 + 0.10 * math.exp(-5 * (k - 1.1)) * abs(math.sin(11 * (k - 1.1)))
        sx = -0.05
        O["bk"].set((sx, -0.35 if run else -0.40 + 0.06 * S(t * 1.7), 0.070), 0.0, -le if run else le, 0.9 * le if not run else 0.25, d, 1.12)
        for i, o in enumerate(O["ln"]):
            o.location.x = 3.0 - ((i * 1.05 + d) % 6.3)
            show(o, abs(o.location.x) < 2.8)
            o.location.y = -1.35
        for i, o in enumerate(O["tr"]):
            x = 3.4 - ((i * 2.3 + d * 0.9) % 6.9)
            put(o, (x, 1.45, 0.14), None, 1.0 if abs(x) < 2.75 else 0.0)
        if y > 0:                                               # you ride it
            pd = d / 0.55
            M_ = O["bk"].root.matrix_basis
            O["you"].set(tuple(M_ @ V((-0.26, 0, 0.80))), PI / 2, armL=(1.32, 0.38), armR=(1.32, 0.38), legs=(0.75 + 0.45 * S(pd), 0.75 - 0.45 * S(pd)), lean=0.58, look=(-0.75, 0.40), mouth="laugh", t=t, arrow=True)
        elif run:
            O["you"].set((-0.98, 0.55, 0.05), 0.35, armL=(2.2, 0.4) if a > 1.8 else (0.2, 0.1), armR=(2.2, 0.4) if a > 1.8 else (0.2, 0.1), mouth="o" if a > 1.6 else "flat", brow=0.8, look=(0.2, -0.2), t=t, arrow=True)
        else:
            O["you"].set((0.95 - 0.0, 0.95, 0.15), -0.25, look=(-0.35, -0.12), mouth="o", brow=0.9, armL=(1.6, 0.4), armR=(0.2, 0.1), t=t, arrow=True)
        return {"pts": {}, "g": t - T_GUESS, "a": a, "y": y, "run": run}
    if w == "frente":
        a, b = t - T_LEAN, t - T_SO
        so = b >= 0
        # lean, steer into the fall, come back
        if not so:
            u = a
            if u < 1.6:
                le, stv = 0.0, 0.0
            else:
                q = u - 1.6
                le = 0.36 * smooth(q / 1.1) * (1 - smooth((q - 2.6) / 1.5))
                stv = 0.70 * smooth((q - 0.9) / 0.7) * (1 - smooth((q - 3.0) / 1.2))
            dx = 0.46 * smooth((u - 4.0) / 1.4)
        else:
            le, stv = 0.24 * S(b * 2.6), 0.55 * S(b * 2.6 - 0.5)
            dx = 0.22 * S(b * 2.6 - 1.1)
        O["b2"].set((-0.10 + dx, 0.55, 0.077), -PI / 2, -le, -stv, t * 2.0, 1.32)
        M_ = O["b2"].root.matrix_basis
        g = M_ @ V((0, 0, 0.86))
        O["ball"].location = (g.x, g.y - 0.75, g.z)
        show(O["ball"], True)
        c = (-0.10 + dx, 0.05)
        on0 = 1.8 < a < 4.2 and not so
        bend(O["a1"][0], O["a2"][0], c, 2.05, 0.02, 0.10 + max(0.02, le), -0.6)
        show([O["a1"][0], O["a2"][0]], on0)
        put(O["fw"], (0.52 + 0.05 * S(t * 9), -0.75, 0.34), None, pop(a, 2.7, 0.3) * (1 if a < 5.4 and not so else 0))
        retube(O["tk"], [(-0.10 + (0.22 * S((b - 0.02 * k) * 2.6 - 1.1) if so else dx * (1 - smooth(k / 40))), -0.2 + 0.045 * k, 0.05) for k in range(61)])
        show(O["tk"], so)
        return {"pts": {"g": (g.x + 0.62, -0.5, 1.95), "s": (0.80, -0.6, 0.10)}, "a": a, "b": b, "so": so, "le": le}
    if w == "teste":
        a = t - T_TEST
        x = lerp(-2.6, 0.0, smooth(a / 1.6)) if a < 4.6 else lerp(0.0, 0.18, 0)
        le = 0.16 * S(a * 3.4) * math.exp(-0.25 * max(0.0, a - 1.5))
        O["sb"].matrix_basis = T((x, -0.45, 0.04)) @ R(le, 4, "X") @ cena.Matrix.Scale(1.18, 4)
        for e, k in O["sw"]:
            e.rotation_euler = (0, k * t * 11, 0)
        for i, (e, x_) in enumerate(O["sg"]):
            put(e, (-0.62 + 1.24 * i, 0.35, 2.24), None, max(1e-4, pop(a, 1.6 + 1.0 * i, 0.3)) * 0.98)
            x_.scale = (1, 1, 1)
            show(x_, a > 2.2 + 1.0 * i)
        for i, p in enumerate(O["sci"]):
            p.set((-0.88 + 1.76 * i, 0.75, 0.03), 0.3 - 0.6 * i, look=(0.2 - 0.4 * i, -0.1), armL=(2.6, 0.4) if a > 4.4 else (0.2, 0.1), armR=(2.6, 0.4) if a > 4.4 else (0.2, 0.1), mouth="laugh" if a > 4.4 else "o", brow=0.6, t=t + i, arrow=False)
        return {"pts": {"w": (-0.60, -0.8, 0.88)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "rua":
        if row["y"] >= 0:
            return ("COM QUANTOS ANOS?", None, GOLD, INK, 58)
        if row["run"]:
            return ("PARADA: 0 KM/H", None, CREAM, INK, 60) if row["a"] < 1.9 else ("CAIU!", None, RED, CREAM)
        return ("SEM NINGUÉM!", None, TEAL, CREAM, 64) if row["g"] < 0 else (["TEM UM FANTASMA?", "É O VENTO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 58)
    if w == "frente":
        if row["so"]:
            return ("CAI, VIRA, VOLTA", None, TEAL, CREAM, 60)
        a = row["a"]
        return ("DE FRENTE", None, CREAM, INK) if a < 1.7 else ("VAI CAIR…", None, RED, CREAM) if a < 2.8 else ("A FRENTE VIRA SOZINHA", None, GOLD, INK, 52) if a < 4.4 else ("SALVA!", None, TEAL, CREAM)
    return ("TESTE DE 2011", None, CREAM, INK, 62) if row["a"] < 1.6 else ("NÃO É SÓ ISSO", None, RED, CREAM, 62) if row["a"] < 4.4 else ("FICOU EM PÉ!", "ACIMA DE CERCA DE 8 KM/H", TEAL, CREAM, 62)


EP = dict(
    end=END, title=("POR QUE A BICICLETA", "NÃO CAI ANDANDO?"), counter=counter, fstop=3.6,
    shots=[(0, "rua", (0.0, 0, 1.05), 4.6, -5, 8), (T_GUESS, "rua", (0.05, 0, 1.02), 4.3, 3, 8), (T_FALL, "rua", (0.05, 0, 1.02), 4.1, -3, 8), (T_FALL, "rua", (0, 0, 1.0), 4.4, 4, 12, "cut"), (T_LEAN, "rua", (0, 0, 0.98), 4.3, -3, 12), (T_LEAN, "frente", (0, 0, 1.12), 4.4, -3, 6, "cut"), (T_TEST, "frente", (0.10, 0, 1.12), 4.2, 3, 6), (T_TEST, "teste", (0, 0, 1.22), 4.7, -4, 6, "cut"), (T_SO, "teste", (0, 0, 1.22), 4.5, 3, 6),
           (T_SO, "frente", (0, 0, 1.12), 4.5, 3, 14, "cut"), (T_ASK, "frente", (0, 0, 1.12), 4.3, -3, 14), (T_ASK, "rua", (0, 0, 1.10), 4.7, 4, 7, "cut"), (T_CARD - 0.1, "rua", (0, 0, 1.10), 4.6, -3, 7), (T_CARD + 1.2, "rua", (0, 0, 0.70), 7.6, -3, 8)],
    caps=[(0.0, "ELA VAI SEM NINGUÉM"), (1.9, "E NÃO CAI!", GOLD, INK), (T_GUESS, "QUEM ESTÁ EQUILIBRANDO?"), (T_FALL, "PARADA, ELA CAI NA HORA", RED, CREAM), (T_FALL + 2.6, "ENTÃO O SEGREDO É ANDAR"), (T_LEAN, "OLHANDO DE FRENTE:"), (T_LEAN + 1.7, "ELA TOMBA PRA UM LADO", RED, CREAM), (T_LEAN + 2.9, "E O GUIDÃO VIRA PRA LÁ SOZINHO", GOLD, INK), (T_LEAN + 4.6, "AS RODAS VOLTAM PRA BAIXO DELA", TEAL, CREAM), (T_TEST, "MONTARAM UMA BEM ESQUISITA"), (T_TEST + 1.7, "SEM OS DOIS MOTIVOS FAMOSOS", RED, CREAM), (T_TEST + 4.4, "E ELA FICOU EM PÉ!", GOLD, INK), (T_TEST + 5.7, "NEM TUDO ESTÁ EXPLICADO AINDA"), (T_SO, "ELA CAI O TEMPO TODO"), (T_SO + 1.7, "SÓ QUE SE CONSERTA RAPIDINHO", GOLD, INK), (T_ASK, "E VOCÊ, FAZ ISSO SEM PENSAR"), (T_ASK + 1.8, "COM QUANTOS ANOS APRENDEU?", GOLD, INK)],
    tags=[(T_LEAN + 3.0, T_LEAN + 5.35, "s", "VIRA!", GOLD, INK, 0, 32)],
    card=(T_CARD, [(RED, "ELA TOMBA…", "um pouquinho, o tempo todo"), (GOLD, "O GUIDÃO VIRA", "sozinho, pro lado da queda"), (TEAL, "AS RODAS SALVAM", "voltam pra baixo do peso")], "PRÓXIMO: E SE A TARTARUGA TIRASSE O CASCO?"),
    cues=[(0.1, "squeak.wav", 0.25), (1.0, "squeak.wav", 0.2), (1.9, "ding.wav", 0.35), (T_GUESS, "wind_mighty.wav", 0.12), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_FALL + 1.0, "slide-down.wav", 0.35), (T_FALL + 2.0, "chains_fall.wav", 0.35), (T_LEAN + 1.7, "slide-down.wav", 0.35), (T_LEAN + 2.9, "ding.wav", 0.4), (T_LEAN + 4.6, "power-up.wav", 0.35), (T_TEST + 0.3, "squeak.wav", 0.25), (T_TEST + 1.6, "puff.wav", 0.3), (T_TEST + 2.2, "clonk.wav", 0.35), (T_TEST + 2.6, "puff.wav", 0.3), (T_TEST + 3.2, "clonk.wav", 0.35), (T_TEST + 4.4, "sparkle.wav", 0.4), (T_SO + 0.6, "squeak.wav", 0.2), (T_SO + 1.7, "ding.wav", 0.35), (T_SO + 2.6, "squeak.wav", 0.2), (T_ASK, "ding.wav", 0.4), (T_ASK + 1.8, "boing.wav", 0.3), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

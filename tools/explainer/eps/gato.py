"""CuboLab EP68: "Por que o gato cai de pé?" Facts and sources: docs/explainer/SLATE3.md."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_ONE, T_TWO, T_THREE, T_LAND, T_KIT, T_CARD = 5.0, 10.6, 17.6, 24.0, 30.0, 36.6
NB, NA = 60, 32                                                 # rings along the body, points round it


class Cat:
    """A clay cat whose front and back halves turn on their own round a spine that can bend."""

    def __init__(self, name, fur, dark, belly, M, s=1.0):
        self.s = s
        self.root = empty(name)
        vs = [(0, 0, 0)] * (NB * NA + 2)
        fs = [(j * NA + i, j * NA + (i + 1) % NA, (j + 1) * NA + (i + 1) % NA, (j + 1) * NA + i) for j in range(NB - 1) for i in range(NA)]
        fs += [(NB * NA, (i + 1) % NA, i) for i in range(NA)] + [(NB * NA + 1, (NB - 1) * NA + i, (NB - 1) * NA + (i + 1) % NA) for i in range(NA)]
        self.body = mesh(name + "_b", vs, fs, fur)
        self.body.data.materials.append(dark)
        self.body.data.materials.append(belly)
        for k, p in enumerate(self.body.data.polygons):         # stripes on the back, a light belly
            if k < (NB - 1) * NA:
                j, i = divmod(k, NA)
                a = abs(((i + 0.5) / NA * 2 * PI - PI / 2 + PI) % (2 * PI) - PI)
                p.material_index = 2 if a > 2.25 else 1 if a < 1.35 and j % 9 in (3, 4, 5) and 8 < j < 54 else 0
        self.body.parent = self.root
        H = self.head = empty(name + "_h", parent=self.root)
        q = [blob("ch", (0, 0, 0), (0.30, 0.27, 0.26), fur, 32), blob("cm", (0, -0.225, -0.075), (0.125, 0.085, 0.080), belly, 24), blob("cn", (0, -0.305, -0.030), (0.036, 0.024, 0.024), mat("cnose", (0.85, 0.42, 0.42)), 16)]
        for sx in (-1, 1):
            e = prism("ear", [(-0.115, 0), (0.115, 0), (0.02 * sx, 0.23)], 0.075, fur, (sx * 0.17, 0.0, 0.185), 0.025, (0, sx * 0.22, 0))
            e2 = prism("ear2", [(-0.065, 0), (0.065, 0), (0.012 * sx, 0.14)], 0.02, mat("cnose", (0.85, 0.42, 0.42)), (sx * 0.17, -0.042, 0.205), 0.006, (0, sx * 0.22, 0))
            q += [e, e2]
            for k in (-1, 0, 1):
                q.append(tube("wh", [(sx * 0.09, -0.29, -0.07 + 0.018 * k), (sx * 0.34, -0.27, -0.07 + 0.075 * k)], 0.0065, M["white"]))
        for sx in (-1, 0, 1):
            q.append(blob("cst", (sx * 0.075, -0.135, 0.205), (0.022, 0.095, 0.045), dark, 16))
        for o in q:
            o.parent = H
        self.eye = []
        for sx in (-1, 1):
            e = blob("ce", (sx * 0.115, -0.232, 0.035), (0.052, 0.030, 0.066), M["eye"], 20)
            g = blob("cg", (sx * 0.115 - 0.016, -0.262, 0.060), (0.015, 0.008, 0.018), M["white"], 12)
            e.parent = g.parent = H
            self.eye.append((e, g))
        self.mouth = tube("cmo", [(-0.055, -0.298, -0.105), (-0.028, -0.306, -0.122), (0, -0.306, -0.098), (0.028, -0.306, -0.122), (0.055, -0.298, -0.105)], 0.0085, M["eye"])
        self.mouth.parent = H
        self.oh = blob("coh", (0, -0.300, -0.125), (0.032, 0.014, 0.036), M["eye"], 16)
        self.oh.parent = H
        self.leg = []
        for _ in range(4):
            g = empty("cl", parent=self.root)
            u = blob("cu", (0, 0, -0.17), (0.088, 0.100, 0.215), fur, 20)
            f = blob("cf", (0, -0.035, -0.37), (0.082, 0.112, 0.060), belly, 20)
            u.parent = f.parent = g
            self.leg.append((g, u, f))
        self.tail = tube("ct", [(0, 0, 0)] * 24, 0.062, fur, taper=[1.0 - 0.25 * k / 23 for k in range(24)])
        self.tail.parent = self.root
        self.tip = ball("ctt", (0, 0, 0), 0.056, dark, 16)
        self.tip.parent = self.root

    def set(self, loc, face=0.0, front=0.0, back=0.0, bend=0.0, fa=0.0, ba=0.0, tail=0.0, look=0.0, nod=0.0, mouth="smile", eyes=1.0, t=0.0, stretch=1.0, fold=0.0, s=1.0, tw=0.0, tup=0.0):
        """front, back: how far each half is turned (0 = feet down). bend: the back bends in the middle. fa, ba: front / back
        legs 0 = straight down out, 1 = tucked in, -1 = stretched forward / back. The body runs along x, the head at +x."""
        k = self.s * s
        self.root.matrix_basis = T(V(loc)) @ R(face, 4, "Z") @ cena.Matrix.Scale(k, 4)
        L = 1.35 * stretch
        spine, frames = [], []
        for j in range(NB):
            u = j / (NB - 1)
            x = (u - 0.5) * L
            b = bend * 0.95
            y = 0.0
            if abs(b) > 1e-3:                                   # an arc whose middle is lowest (feet side of the average turn)
                rad = L / b
                ang = (u - 0.5) * b
                x, y = rad * math.sin(ang), rad * (math.cos(ang) - 1) + rad * (1 - math.cos(b / 4))
                tang = -ang
            else:
                tang = 0.0
            m = smooth((u - 0.32) / 0.36)
            spine.append(V((x, 0, y)))
            frames.append((tang, lerp(back, front, m), u))
        vs = np.empty((NB * NA + 2, 3), np.float32)
        a = 2 * PI * np.arange(NA) / NA
        self.F = []
        for j, (p, (tang, roll, u)) in enumerate(zip(spine, frames)):
            r = 0.215 + 0.035 * math.exp(-((u - 0.18) / 0.16) ** 2) + 0.030 * math.exp(-((u - 0.80) / 0.14) ** 2) - 0.020 * math.exp(-((u - 0.52) / 0.14) ** 2)
            r *= math.sqrt(max(0.0, 1 - max(0.0, (0.12 - u) / 0.12) ** 2)) if u < 0.12 else math.sqrt(max(0.0, 1 - max(0.0, (u - 0.90) / 0.10) ** 2 * 0.75)) if u > 0.90 else 1.0
            M_ = T(p) @ R(-tang if False else tang, 4, "Y") @ R(roll, 4, "X")
            self.F.append(M_)
            ring_ = np.stack([np.zeros(NA), np.cos(a) * r * 0.94, np.sin(a) * r], 1)
            m3 = np.array(M_.to_3x3())
            vs[j * NA:(j + 1) * NA] = ring_ @ m3.T + np.array(p)
        vs[-2], vs[-1] = spine[0], spine[-1]
        me = self.body.data
        me.vertices.foreach_set("co", vs.ravel())
        me.update()
        H = self.F[NB - 3] @ T((0.20, 0, 0.10)) @ R(PI / 2 - look * math.cos(front), 4, "Z") @ R(nod, 4, "X")
        self.head.matrix_basis = H
        for i, (g, up, f) in enumerate(self.leg):
            fr = i < 2
            q = (-1, 1)[i % 2]
            v = fa if fr else ba
            j = int((0.80 if fr else 0.17) * (NB - 1))
            swing = (0.55 if fr else -0.55) * max(0.0, -v) * 1.9
            short = 1 - 0.42 * max(0.0, v) - 0.35 * fold
            g.matrix_basis = self.F[j] @ T((0, q * 0.115, -0.10)) @ R(-swing, 4, "Y") @ R(q * 0.10, 4, "X") @ R(PI / 2, 4, "Z") @ cena.Matrix.Diagonal((1, 1, short, 1))
        b0 = self.F[1]
        pts = [b0 @ V((-0.02 - lerp(0.62, 0.20, tup) * w_ ** lerp(1.0, 0.7, tup), 0.16 * math.sin(2.6 * w_ + 3.2 * t + tail) * w_, 0.05 + lerp(0.30 + 0.25 * math.cos(tail), 0.52, tup) * w_ ** 1.5)) for w_ in [k_ / 23 for k_ in range(24)]]
        if tw:                                                  # the tail whirls the other way
            pts = [b0 @ (R(tw, 4, "X") @ V((-0.02 - 0.55 * w_, 0, 0.05 + 0.50 * w_ ** 1.3))) for w_ in [k_ / 23 for k_ in range(24)]]
        retube(self.tail, pts)
        self.tip.location = pts[-1]
        q = t % 3.7
        e = max(0.12, eyes * (1 - max(0.0, 1 - abs(q - 0.1) / 0.07)))
        for a_, g_ in self.eye:
            a_.scale = (1, 1, e)
            show(g_, e > 0.5)
        show(self.mouth, mouth == "smile"), show(self.oh, mouth == "o")
        return self

    def at(self, p):
        return self.root.matrix_basis @ V(p)


def build(st):
    M = st.M
    O = {}
    fur, drk, bel = mat("fur", (0.90, 0.55, 0.22)), mat("furd", (0.62, 0.32, 0.12)), mat("furb", (0.97, 0.90, 0.78))
    O["cats"] = {}
    st.set("ar", 5.6, 4.4, (0.86, 0.74, 0.58), (0.20, 0.42, 0.47))
    O["cats"]["ar"] = Cat("cat", fur, drk, bel, M, 1.55)
    blob("cush", (0, 0, 0.20), (1.60, 1.05, 0.24), mat("cushm", (0.62, 0.36, 0.58)), 48)
    ring("cushr", (0, 0, 0.20), 1.0, 0.035, mat("cushr", (0.95, 0.68, 0.18))).scale = (1.62, 1.07, 1)
    O["you"] = Boneco(M, you=True, s=0.95)
    ln = mat("line", (0.95, 0.93, 0.86))
    O["wind"] = [tube("wd", [(0, 0, 0), (0, 0, 0.55)], 0.018, ln) for _ in range(9)]
    # ---- skater: arms in = quick, arms out = slow
    st.set("roda", 5.6, 4.4, (0.80, 0.88, 0.93), (0.26, 0.34, 0.54))
    O["sk"] = [Boneco(M, 0, 2, 3, 1, s=1.35, long_hair=False), Boneco(M, 4, 1, 1, 0, s=1.35)]
    for x in (-1.05, 1.05):
        lathe("disc", [(0, 0.03), (0.72, 0.03), (0.72, 0.13), (0.66, 0.16), (0, 0.16)], mat("ice", (0.62, 0.80, 0.92), 0.2), (x, -0.2, 0))
    O["arr"] = [join("arr", [tube("ar", [(0.92 * math.cos(q), 0.92 * math.sin(q), 0) for q in [PI * 1.05 + PI * 0.9 * i / 20 for i in range(21)]], 0.045, M["accent"]), ]) for _ in range(2)]
    # ---- the kittens
    st.set("filhote", 5.6, 4.4, (0.86, 0.76, 0.60), (0.62, 0.34, 0.28))
    O["cats"]["mom"] = Cat("mom", fur, drk, bel, M, 1.12)
    O["cats"]["k1"] = Cat("k1", mat("fur2", (0.52, 0.50, 0.50)), mat("fur2d", (0.30, 0.29, 0.30)), bel, M, 0.72)
    blob("cush2", (1.06, -0.65, 0.10), (0.85, 0.62, 0.15), mat("cushm2", (0.20, 0.55, 0.58)), 40)
    return O


def flip(u):
    """The righting trick, u from 0 to 1: front turn, back turn, bend, legs (front in/out, back in/out), tail."""
    front = PI * (1 - smooth((u - 0.18) / 0.32))
    back = PI * (1 - smooth((u - 0.52) / 0.32)) + 0.30 * smooth((u - 0.18) / 0.30) * (1 - smooth((u - 0.50) / 0.20))
    bend = 0.95 * smooth(u / 0.16) * (1 - smooth((u - 0.80) / 0.16))
    fa = smooth(u / 0.14) * (1 - smooth((u - 0.48) / 0.10)) - 0.9 * smooth((u - 0.50) / 0.10) * (1 - smooth((u - 0.84) / 0.12))
    ba = -0.9 * smooth(u / 0.14) * (1 - smooth((u - 0.46) / 0.10)) + smooth((u - 0.50) / 0.10) * (1 - smooth((u - 0.82) / 0.12))
    return front, back, bend, fa, ba


def when(t):
    """(u of the flip, height) of the big cat"""
    if t < T_ONE:                                               # the hook: one real drop, again and again in the first seconds
        v = min(1.0, max(0.0, (t - 0.9) / 1.0))
        return v, lerp(3.05, 1.23, max(0.0, (t - 1.15) / 0.85) ** 2 if t < 2.0 else 1.0)
    if t < T_TWO:                                               # stop: upside down, looking for the floor
        return 0.0, 2.10
    if t < T_THREE:
        return 0.50 * smooth((t - T_TWO - 0.2) / 3.4), 2.10
    if t < T_LAND:
        return 0.50 + 0.50 * smooth((t - T_THREE - 2.8) / 2.6), 2.10
    return 1.0, lerp(2.10, 1.23, min(1.0, max(0.0, (t - T_LAND - 0.3) / 0.45)) ** 2)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    c = O["cats"]
    if w == "ar":
        u, z = when(t)
        fr, bk, bd, fa, ba = flip(u)
        down = z < 1.25
        since = t - 2.0 if t < T_ONE else t - T_LAND - 0.75
        sq = 0.55 * math.exp(-4 * max(0, since)) * C(9 * max(0, since)) if down and since > 0 else 0.0
        slow = T_ONE < t < T_LAND + 0.3
        look = 0.75
        mouth = "o" if not down and (t < T_TWO) else "smile"
        c["ar"].set((0.0, 0, z - 0.23 * max(0, sq) + (0.05 * S(t * 1.8) if slow else 0.0)), -0.34 if not slow else -0.30 + 0.12 * S(t * 0.6), fr, bk, bd, fa, ba, tail=1.0, look=look, nod=0.35 * (u < 0.1) * (T_ONE < t), mouth=mouth, t=t, fold=max(0.0, sq), tw=(6.0 * u + 0.01) if 0.02 < u < 0.98 else 0.0)
        O["you"].set((-1.72, -1.15, 0.03), 0.45, armL=(0.2, 0.1), armR=(1.9 if down else 0.4, 0.2), look=(0.25, 0.35 if z > 1.5 else 0.05), mouth="laugh" if down else "o", brow=0.8, t=t)
        for i, o in enumerate(O["wind"]):
            uu = (t * (2.2 if not slow else 0.45) + i * 0.37) % 1.0
            put(o, (-1.6 + 0.40 * i, 0.7 + 0.2 * (i % 2), 1.2 + 2.9 * uu), s=min(1, 5 * uu, 5 * (1 - uu)) if not down and not (t < 0.9) else 0.0)
        F, B = c["ar"].F[NB - 12], c["ar"].F[9]
        M_ = c["ar"].root.matrix_basis
        return {"pts": {"f": tuple(M_ @ (F @ V((0, 0, 0)) + V((0, -0.2, 0.42)))), "b": tuple(M_ @ (B @ V((0, 0, 0)) + V((0, -0.2, 0.42)))), "h": tuple(M_ @ (c["ar"].head.matrix_basis @ V((0, 0, 0)) + V((0, 0, 0.50))))},
                "fr": math.degrees(PI - fr), "bk": math.degrees(max(0.0, PI - bk)), "u": u, "down": down}
    if w == "roda":
        a = t - T_TWO - 4.0
        for k, b in enumerate(O["sk"]):
            tuck = k == 0
            sp = 9.0 if tuck else 1.7
            b.set(((-1.05, 1.05)[k], -0.2, 0.16), sp * a, armL=(0.5, 0.0) if tuck else (0.0, 1.52), armR=(0.5, 0.0) if tuck else (0.0, 1.52), mouth="smile", t=t)
            put(O["arr"][k], ((-1.05, 1.05)[k], -0.2, 0.42), (0, 0, sp * a), 1.0)
        return {"pts": {"p1": (-1.05, -0.9, 0.05), "p2": (1.05, -0.9, 0.05)}}
    if w == "filhote":
        a = t - T_KIT
        c["mom"].set((-1.05, 0.30, 0.60), -0.20, tail=1.0, look=0.55, mouth="smile", t=t)
        u = smooth((a - 0.9) / 1.3)
        z = lerp(2.05, 0.605, min(1.0, max(0.0, (a - 1.3) / 0.9)) ** 2)
        fr, bk, bd, fa, ba = flip(u)
        wob = 0.25 * S(9 * a) * math.exp(-1.6 * max(0, a - 2.2)) if a > 2.2 else 0.0
        c["k1"].set((1.06, -0.65, z), -0.35, fr + wob, bk + 0.6 * wob, bd, fa, ba, tail=1.0, look=0.7, mouth="o" if u < 0.9 else "smile", t=t + 1, tw=(6.0 * u + 0.01) if 0.02 < u < 0.98 else 0.0, tup=smooth((u - 0.90) / 0.08))
        return {"pts": {"k": (1.06, -0.8, z + 0.75)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "roda":
        return ("BRAÇO FECHADO GIRA MAIS", None, GOLD, INK)
    if w == "filhote":
        return ("JÁ SABE COM 3 A 4 SEMANAS", None, TEAL, CREAM) if row["a"] > 2.2 else ("FILHOTE", None)
    if t < T_ONE:
        return ("DE PÉ!", None, TEAL, CREAM) if row["down"] else ("DE COSTAS…", None)
    if t < T_TWO:
        return ("SEM NADA PRA SE APOIAR", None, RED, CREAM)
    if t < T_LAND:
        return (f"FRENTE {row['fr']:.0f}° · TRÁS {row['bk']:.0f}°", None)
    return ("DE PÉ!", None, TEAL, CREAM) if row["down"] else ("180° COMPLETOS", None)


EP = dict(
    end=END, title=("POR QUE O GATO", "CAI DE PÉ?"), counter=counter, fstop=3.2,
    shots=[(0, "ar", (0, 0, 2.05), 7.4, -5, 6), (T_ONE, "ar", (0, 0, 1.90), 7.0, 2, 6), (T_ONE, "ar", (0.0, 0, 2.05), 7.3, 6, 4, "cut"), (T_TWO, "ar", (0.0, 0, 2.10), 7.2, -2, 4), (T_TWO + 4.0, "ar", (0.0, 0, 2.10), 7.1, -8, 4),
           (T_TWO + 4.0, "roda", (0, 0, 1.15), 6.4, 0, 12, "cut"), (T_THREE + 1.8, "roda", (0, 0, 1.15), 6.1, 0, 12), (T_THREE + 1.8, "ar", (0.0, 0, 2.10), 7.2, -8, 4, "cut"), (T_LAND, "ar", (0.0, 0, 2.05), 7.2, 4, 5),
           (T_LAND + 0.8, "ar", (0, 0, 1.80), 7.2, 4, 6), (T_KIT, "ar", (0, 0, 1.80), 7.0, 0, 6), (T_KIT, "filhote", (0.06, 0, 1.45), 7.5, -5, 7, "cut"), (T_CARD - 0.1, "filhote", (0.06, 0, 1.35), 6.9, 3, 7), (T_CARD + 1.2, "filhote", (0.06, 0, 0.70), 8.4, 0, 7)],
    caps=[(0.0, "ELE CAI DE COSTAS…"), (2.0, "…E POUSA DE PÉ", GOLD, INK), (T_ONE, "PARA TUDO! NO AR NÃO TEM APOIO"), (T_ONE + 3.0, "COMO ELE VIRA, ENTÃO?", GOLD, INK), (T_TWO, "1º: ELE DOBRA NO MEIO"), (T_TWO + 1.9, "2º: GIRA SÓ A FRENTE", TEAL, CREAM), (T_TWO + 4.0, "PATA ENCOLHIDA GIRA RÁPIDO"), (T_TWO + 6.2, "PATA ESTICADA QUASE NÃO GIRA"),
          (T_THREE + 1.8, "3º: TROCA! AGORA GIRA A TRASEIRA", TEAL, CREAM), (T_LAND, "PRONTO, É SÓ POUSAR"), (T_LAND + 2.4, "MAS QUEDA AINDA MACHUCA: NÃO TESTE", RED, CREAM), (T_KIT, "E OS FILHOTES?"), (T_KIT + 2.3, "APRENDEM RAPIDINHO", TEAL, CREAM), (T_KIT + 4.4, "SEU GATO JÁ FEZ ISSO?", GOLD, INK)],
    tags=[(T_TWO + 0.4, T_LAND, "f", "FRENTE", TEAL, CREAM, 0, 32), (T_TWO + 0.4, T_LAND, "b", "TRÁS", GOLD, INK, 0, 32), (T_TWO + 4.2, T_THREE + 1.8, "p1", "ENCOLHIDO", TEAL, CREAM, 0, 34), (T_TWO + 4.2, T_THREE + 1.8, "p2", "ESTICADO", GOLD, INK, 0, 34)],
    card=(T_CARD, [(TEAL, "ELE GIRA EM DUAS METADES", "primeiro a frente, depois a traseira"), (GOLD, "ENCOLHE UMA, ESTICA A OUTRA", "a encolhida gira, a esticada segura"), (RED, "PRECISA DE UNS 30 CM", "e a queda ainda pode machucar")], "PRÓXIMO: POR QUE A PIMENTA ARDE?"),
    cues=[(0.9, "slide-down.wav", 0.5), (2.0, "boing.wav", 0.55), (2.3, "ding.wav", 0.4), (T_ONE, "zip-up.wav", 0.35), (T_ONE + 3.0, "puff.wav", 0.35), (T_TWO + 0.3, "squeak.wav", 0.4), (T_TWO + 1.9, "slide-down.wav", 0.4), (T_TWO + 4.0, "wind_mighty.wav", 0.14), (T_TWO + 6.2, "puff.wav", 0.3), (T_THREE + 2.8, "slide-down.wav", 0.45), (T_THREE + 5.4, "ding.wav", 0.4),
          (T_LAND + 0.75, "boing.wav", 0.55), (T_LAND + 1.0, "ding.wav", 0.45), (T_LAND + 2.4, "clonk.wav", 0.45), (T_KIT, "puff.wav", 0.35), (T_KIT + 0.9, "slide-down.wav", 0.35), (T_KIT + 2.2, "boing.wav", 0.4), (T_KIT + 2.5, "sparkle.wav", 0.45), (T_KIT + 4.4, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

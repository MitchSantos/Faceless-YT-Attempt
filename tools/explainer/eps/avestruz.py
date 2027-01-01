"""CuboLab EP161: "O avestruz enfia a cabeça na areia?" (it is turning its eggs). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_AIR, T_NEST, T_HIDE, T_RUN, T_ASK, T_CARD = 4.2, 7.8, 12.6, 19.4, 26.0, 32.4, 36.8


class Ostrich:
    """A clay ostrich that looks to -y (turn it by PI/2 for the side view)."""

    def __init__(self, M, n=""):
        f, w_, sk = mat("osf" + n, (0.17, 0.17, 0.21), 0.85), mat("osw" + n, (0.95, 0.94, 0.90), 0.85), mat("oss" + n, (0.90, 0.62, 0.52), 0.7)
        self.root = empty("ost")
        q = [blob("o0", (0, 0.05, 1.02), (0.31, 0.44, 0.31), f, 34)]
        for i in range(7):
            a = -0.9 + 0.3 * i
            q.append(blob("o1", (0.13 * math.sin(a * 1.6), 0.47, 1.10 + 0.12 * math.cos(a * 1.6)), (0.085, 0.16, 0.085), w_, 18))
        for s in (-1, 1):
            for k in range(3):
                o = blob("o2", (s * 0.285, 0.10 + 0.13 * k, 1.02 - 0.05 * k), (0.060, 0.19, 0.11), w_ if k == 2 else f, 20)
                o.rotation_euler = (0.35, 0, 0)
                q.append(o)
        for o in q:
            o.parent = self.root
        self.leg = []
        for s in (-1, 1):
            g, h = empty("ol", (s * 0.13, 0.04, 0.86), self.root), None
            blob("t", (0, 0, -0.10), (0.090, 0.115, 0.17), sk, 20).parent = g
            h = empty("ok", (0, 0.03, -0.30), g)
            for o in (tube("sh", [(0, 0, 0.08), (0, 0.01, -0.22), (0, 0, -0.50)], 0.040, sk), blob("ft", (0, -0.09, -0.525), (0.062, 0.155, 0.035), sk, 18)):
                o.parent = h
            self.leg.append((g, h))
        self.neck = tube("on", [(0, 0, 0)] * 19, 0.058, sk, taper=[2.0, 1.6, 1.3, 1.1] + [1.0] * 15)
        self.neck.parent = self.root
        H = self.head = empty("oh", parent=self.root)
        h = [blob("h0", (0, -0.02, 0.0), (0.088, 0.115, 0.082), sk, 24), prism("h1", [(-0.055, 0), (0.055, 0), (0.028, 0.15), (-0.028, 0.15)], 0.050, mat("osb" + n, (0.94, 0.72, 0.40), 0.5), (0, -0.09, -0.018), 0.015, (PI / 2, 0, 0))]
        for s in (-1, 1):
            h += [ball("h2", (s * 0.070, -0.045, 0.030), 0.043, M["white"], 18), ball("h3", (s * 0.092, -0.068, 0.032), 0.026, M["eye"], 14), blob("h4", (s * 0.070, -0.048, 0.072), (0.045, 0.045, 0.013), f, 14)]
        for k in range(5):
            h.append(tube("h5", [((k - 2) * 0.018, 0.02, 0.07), ((k - 2) * 0.035, 0.03, 0.13)], 0.007, f))
        for o in h:
            o.parent = H

    def set(self, loc, face=0.0, s=1.0, head=None, nod=0.0, look=0.0, run=None, sit=0.0, t=0.0):
        """head: place of the head in its own frame (None = up); run = distance; sit 1 = lies on the ground."""
        up = V((0, -0.62, 1.98 + 0.015 * math.sin(t * 2)))
        p = up if head is None else V(head)
        bob = 0.04 * abs(math.sin(run * 4)) if run is not None else 0.0
        self.root.matrix_basis = T(V(loc) + V((0, 0, (bob - 0.70 * sit) * s))) @ R(face, 4, "Z") @ cena.Matrix.Scale(s, 4)
        for i, (g, h) in enumerate(self.leg):
            if run is not None:
                q = run * 4 + (PI if i else 0)
                g.rotation_euler, h.rotation_euler = (-0.75 * math.sin(q), 0, 0), (0.55 + 0.55 * math.cos(q), 0, 0)
            else:
                g.rotation_euler, h.rotation_euler = (-0.6 * sit, 0, 0), (1.2 * sit, 0, 0)
            g.scale = [max(1e-3, 1 - sit)] * 3
        d = p - V((0, -0.30, 1.10))
        low = max(0.0, min(1.0, (1.4 - p.z) / 1.2))
        m0 = V((0, -0.52, 1.18)).lerp(V((0, -0.62, 1.02)), low)
        m1 = V((0, -0.60, 1.55)).lerp(V((0, (p.y - 0.62) / 2 - 0.10, max(p.z + 0.30, (p.z + 0.95) / 2))), low)
        m1.z = min(m1.z, max(p.z + 0.31 - 0.17 * max(0.0, min(1.0, (p.z - 0.8) / 0.4)), (p.z + 0.95) / 2))      # no sharp bend while the head goes up or down
        m0, m1 = m0.lerp(V((0, -0.58, 0.88)), sit), m1.lerp(V((0, (p.y - 0.58) / 2 - 0.05, 0.775)), sit)
        self.head.matrix_basis = T(p) @ R(look, 4, "Z") @ R(nod, 4, "X")
        retube(self.neck, [tuple(v) for v in bez([V((0, -0.24, lerp(1.08, 0.98, sit))), m0, m1, p + V((0, 0.02, -0.01))], 18)])
        return self


def savanna(st, name, wall, W=6.2):
    st.set(name, W, 4.8, (0.88, 0.74, 0.44), wall)
    for i in range(12):
        r = random.Random(i + 60)
        x, y = r.uniform(-2.7, 2.7), r.choice((r.uniform(1.2, 2.0), r.uniform(-2.0, -1.7)))
        for k in range(3):
            tube("gr", [(x + 0.04 * k, y, 0.02), (x + 0.04 * k + 0.03 * (k - 1), y, 0.16), (x + 0.04 * k + 0.10 * (k - 1), y, 0.27)], 0.016, mat("dry", (0.78, 0.62, 0.30), 0.9), taper=[1, 0.8, 0.3])


def build(st):
    M = st.M
    O = {}
    egg = mat("eggm", (0.97, 0.92, 0.80), 0.4)
    snd = mat("sandh", (0.82, 0.66, 0.38), 0.9)
    # ---- the story everybody knows
    savanna(st, "savana", (0.62, 0.84, 0.92))
    blob("mnd", (-0.62, -0.40, 0.03), (0.30, 0.24, 0.10), snd, 30)
    O["a"] = Ostrich(M)
    O["you"] = Boneco(M, you=True, s=0.92)
    O["x"] = cross("x", mat("redr", (0.92, 0.14, 0.10), 0.4, emit=(1, 0.05, 0.02), strength=0.35), 0.95, 0.13)
    # ---- no air down there
    st.set("areia", 5.8, 4.6, (0.88, 0.74, 0.44), (0.62, 0.84, 0.92))
    box("cut", (0, 0.55, 0.62), (4.6, 1.0, 1.18), mat("sandc", (0.80, 0.62, 0.36), 0.9), 0.02)
    for i in range(46):
        r = random.Random(i)
        ball("gn", (r.uniform(-2.0, 2.0), 0.05, r.uniform(0.12, 1.14)), r.uniform(0.012, 0.026), mat("grn%d" % (i % 2), ((0.66, 0.48, 0.26), (0.92, 0.78, 0.52))[i % 2], 0.9), 8)
    blob("hole", (-0.38, 0.045, 0.84), (0.23, 0.02, 0.33), mat("holem", (0.36, 0.24, 0.13), 0.95), 34)
    O["b"] = Ostrich(M)
    O["puf"] = [ball("pf", (0, 0, 0), 0.040, snd, 10) for _ in range(8)]
    # ---- the nest
    st.set("ninho", 5.8, 4.6, (0.88, 0.74, 0.44), (0.96, 0.76, 0.50))
    lathe("nst", [(0.62, 0.02), (0.60, 0.12), (0.50, 0.17), (0.40, 0.12), (0.34, 0.04), (0.0, 0.03)], snd, (-0.60, -0.45, 0.03), 44)
    O["c"] = Ostrich(M)
    O["egg"] = [blob("eg", (0, 0, 0), (0.115, 0.115, 0.145), egg, 26) for _ in range(5)]
    for i, o in enumerate(O["egg"]):
        for k in range(4):
            r = random.Random(i * 4 + k)
            q = V((r.uniform(-1, 1), r.uniform(-1, -0.2), r.uniform(-1, 1))).normalized()
            ball("sp", (q.x * 0.112, q.y * 0.112, q.z * 0.141), 0.014, mat("espk", (0.78, 0.66, 0.48), 0.7), 8).parent = o
    # ---- it lies flat
    savanna(st, "deitado", (0.92, 0.66, 0.44))
    O["d"] = Ostrich(M)
    O["hy"] = Boneco(M, shirt=3, skin=2, hair=0, s=0.95, cap=mat("expl", (0.80, 0.66, 0.42), 0.7))
    O["bin"] = join("bin", [cyl("b0", (s * 0.095, 0, 0), 0.066, 0.16, M["dark"], 24, (PI / 2, 0, 0)) for s in (-1, 1)] + [cyl("b1", (s * 0.095, -0.075, 0), 0.050, 0.03, M["glass"] if "glass" in M else M["white"], 24, (PI / 2, 0, 0)) for s in (-1, 1)] + [box("b2", (0, 0.01, 0.02), (0.10, 0.06, 0.05), M["dark"], 0.012)])
    # ---- and off it goes
    savanna(st, "corre", (0.62, 0.84, 0.92))
    O["e"] = Ostrich(M)
    O["dst"] = [ball("ds", (0, 0, 0), 0.10, mat("dustm", (0.94, 0.84, 0.62), 0.9), 16) for _ in range(10)]
    O["bush"] = [blob("bs", (0, 0, 0), (0.42, 0.26, 0.24), mat("bshd", (0.62, 0.62, 0.32), 0.9), 22) for _ in range(4)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "savana":
        y = t - T_ASK
        if y < 0:
            up = smooth((t - 3.0) / 0.5) * (1 - smooth((t - T_GUESS) / 0.55))
            u = smooth(t / 0.9) * (1 - up)
            O["a"].set((0.34, 0.10, 0.03), -PI / 2 + 0.52, 1.05, head=(0, lerp(-0.62, -0.98, u), lerp(1.98, 0.02, u)), nod=1.45 * u, t=t)
            O["you"].set((-0.93, -1.08, 0.03), 1.05 if t < 1.6 else 0.35, look=(0, 0.0 if t > 1.6 else -0.15), armR=(1.9, 0.4) if t > 1.6 else (0.2, 0.1), mouth="laugh" if t < T_GUESS else "flat", t=t, arrow=True)
            put(O["x"], None, None, 0.0)
        else:                                                   # it looks right into the camera, offended
            O["a"].set((0.42, 0.10, 0.03), -PI / 2 + 0.62, 1.05, head=(-0.10, -0.72, 1.62 + 0.04 * S(t * 2)), look=0.95, nod=0.05 * S(t * 7), t=t)
            O["you"].set((-0.72, -0.85, 0.03), 0.55, armL=(1.5, 0.5), armR=(1.5, 0.5), look=(0, 0.15), mouth="laugh" if S(y * 3) > 0 else "smile", t=t, arrow=True)
            put(O["x"], None, None, 0.0)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "areia":
        a = t - T_AIR
        u = 1 - smooth((a - 3.0) / 0.35)
        sh = 0.03 * S(t * 30) * (1 if 1.6 < a < 3.0 else 0)
        O["b"].set((0.60, 0.24, 1.21), -PI / 2 + 0.30, 0.80, head=(0, lerp(-0.62, -1.24, u) + sh, lerp(1.80, -0.52, u)), nod=0.95 * u, look=0.45 * u + 0.8 * (1 - u), t=t)
        for i, o in enumerate(O["puf"]):
            v = (a - 3.0) / 0.9
            q = i / 8 * 2 * PI
            put(o, (-0.36 + 0.50 * v * C(q), -0.05, 1.30 + 0.9 * v * (1.2 - v) + 0.15 * S(q)), None, 1.2 * (1 - v) if 0 < v < 1 else 0.0)
        return {"pts": {"h": (-0.40, -0.4, 0.36)}, "a": a}
    if w == "ninho":
        a = t - T_NEST
        k = 0.5 + 0.5 * S(a * 2.0)
        ang = -PI / 2 + 0.42
        O["c"].set((0.52, 0.35, 0.03), ang, 1.02, head=(0.10 * C(a * 2.0), -1.12 + 0.06 * S(a * 2.0), 0.42), nod=1.15, t=t)
        for i, o in enumerate(O["egg"]):
            q = i * 2 * PI / 5 + 0.4
            o.matrix_basis = T((-0.60 + 0.19 * C(q), -0.45 + 0.17 * S(q), 0.185)) @ R(0.9 * S(a * 2.0 + i) + a * 0.5, 4, "Y") @ R(1.1, 4, "X")
        return {"pts": {"e": (-0.60, -0.9, 0.42)}, "a": a}
    if w == "deitado":
        a = t - T_HIDE
        u = smooth((a - 0.7) / 0.7)
        O["d"].set((0.58, -0.10, 0.03), -PI / 2 + 0.25, 1.05, head=(0, lerp(-0.62, -1.42, u), lerp(1.98, 0.80, u)), nod=0.25 * u, sit=u, t=t, look=0.5 * (1 - u))
        O["hy"].set((-0.72, 1.20, 0.03), 0.25 * S(t * 1.6), armL=(2.0, 0.30), armR=(2.0, 0.30), clear=False, look=(0.2 * S(t * 1.6), 0.0), mouth="o", brow=0.8, t=t, arrow=False)
        h = O["hy"]
        O["bin"].matrix_basis = h.M @ h.B @ h.H @ T((0, -0.285, 0.20))
        return {"pts": {"n": (-0.45, -0.7, 0.42), "m": (0.42, -0.7, 0.98)}, "a": a, "u": u}
    if w == "corre":
        a = t - T_RUN
        d = t * 1.9
        O["e"].set((0.12 + 0.12 * S(t * 1.3), -0.20, 0.03), PI / 2 - 0.35, 1.10, head=(0, -0.72, 1.86 + 0.03 * S(t * 15)), run=d, t=t)
        for i, o in enumerate(O["dst"]):
            v = (t * 1.5 + i / 10) % 1
            put(o, (-0.35 - (0.7 + 0.4 * S(i * 3.7)) * v, -0.20 + 0.30 * S(i * 2.2), 0.08 + (0.28 + 0.24 * S(i * 1.9)) * v), None, (0.5 + 1.3 * v) * (1 - v) * (1.5 + 0.7 * S(i * 5.1)))
        for i, o in enumerate(O["bush"]):
            x = 3.2 - ((i * 1.65 + d * 0.95) % 6.6)
            put(o, (x, 1.40, 0.18), None, 1.0 if abs(x) < 2.7 else 0.0)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "savana":
        if row["y"] > 0:
            return ("“QUEM ESPALHOU ISSO?”", None, GOLD, INK, 50)
        return ("“NINGUÉM TÁ ME VENDO”", None, CREAM, INK, 48) if row["g"] < 0 else (["É MEDO?", "É SONO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK)
    if w == "areia":
        return ("SEM AR LÁ EMBAIXO", None, RED, CREAM, 56) if row["a"] < 3.0 else ("PUFF! IMPOSSÍVEL", None, GOLD, INK, 58)
    if w == "ninho":
        return ("VIRANDO OS OVOS", "VÁRIAS VEZES POR DIA", TEAL, CREAM, 60)
    if w == "deitado":
        return ("PERIGO À VISTA…", None, RED, CREAM, 58) if row["u"] < 0.9 else ("VIROU MONTINHO", None, TEAL, CREAM, 60)
    return ("E SE CHEGAR PERTO…", None, CREAM, INK, 54) if row["a"] < 1.4 else ("TCHAU!", None, GOLD, INK)


EP = dict(
    end=END, title=("O AVESTRUZ ENFIA", "A CABEÇA NA AREIA?"), counter=counter, fstop=3.8,
    shots=[(0, "savana", (0, 0, 1.18), 4.8, -4, 7), (T_GUESS, "savana", (0, 0, 1.12), 4.6, 3, 7), (T_AIR, "savana", (0, 0, 1.10), 4.4, -3, 7), (T_AIR, "areia", (0, 0, 1.45), 4.9, -3, 4, "cut"), (T_NEST, "areia", (0, 0, 1.45), 4.7, 3, 4), (T_NEST, "ninho", (0, 0, 1.08), 4.7, -4, 12, "cut"), (T_NEST + 2.6, "ninho", (-0.25, 0, 0.72), 3.5, 0, 16), (T_HIDE, "ninho", (-0.30, 0, 0.62), 3.1, 4, 18), (T_HIDE, "deitado", (0, 0, 1.08), 4.7, -3, 8, "cut"), (T_RUN, "deitado", (0, 0, 0.95), 4.4, 3, 9), (T_RUN, "corre", (0, 0, 1.15), 4.8, -3, 6, "cut"), (T_ASK, "corre", (0, 0, 1.15), 4.6, 3, 6),
           (T_ASK, "savana", (0, 0, 1.15), 4.7, 4, 7, "cut"), (T_CARD - 0.1, "savana", (0, 0, 1.15), 4.6, -3, 7), (T_CARD + 1.2, "savana", (0, 0, 0.75), 7.6, -3, 7)],
    caps=[(0.0, "“NA HORA DO MEDO, ELE FAZ ISSO”"), (2.4, "SERÁ?", GOLD, INK), (T_GUESS, "TODO MUNDO REPETE ESSA HISTÓRIA"), (T_AIR, "TENTE RESPIRAR NA AREIA"), (T_AIR + 1.5, "NÃO DÁ. NEM PRA ELE", RED, CREAM), (T_AIR + 3.0, "ENTÃO DE ONDE VEIO ISSO?"), (T_NEST, "O NINHO DELE É UM BURACO NO CHÃO"), (T_NEST + 2.4, "ELE BAIXA A CABEÇA…"), (T_NEST + 3.8, "PRA VIRAR OS OVOS COM O BICO", GOLD, INK), (T_NEST + 5.6, "DE LONGE, A CABEÇA “SOME”"), (T_HIDE, "E QUANDO TEM PERIGO?"), (T_HIDE + 1.5, "ELE DEITA COM O PESCOÇO NO CHÃO", GOLD, INK), (T_HIDE + 3.8, "DE LONGE, É SÓ UM MONTINHO", TEAL, CREAM), (T_RUN, "SE NÃO FUNCIONAR…"), (T_RUN + 1.5, "ELE CORRE. E MUITO!", GOLD, INK), (T_RUN + 3.6, "MEDROSO NADA: ESPERTO"), (T_ASK, "QUE OUTRA MENTIRA DE BICHO"), (T_ASK + 1.6, "TE CONTARAM?", GOLD, INK)],
    tags=[(T_AIR + 0.5, T_AIR + 3.0, "h", "SEM AR", RED, CREAM, 0, 32), (T_NEST + 0.5, T_NEST + 2.6, "e", "OVOS", GOLD, INK, 0, 32), (T_HIDE + 1.7, T_RUN, "n", "PESCOÇO", GOLD, INK, 0, 30)],
    card=(T_CARD, [(RED, "É MENTIRA", "na areia ele não conseguiria respirar"), (GOLD, "ELE VIRA OS OVOS", "o ninho é um buraco no chão"), (TEAL, "ELE SE DEITA", "pescoço no chão, parece um montinho")], "PRÓXIMO: POR QUE ROUPA MOLHADA FICA MAIS ESCURA?"),
    cues=[(0.6, "puff.wav", 0.4), (2.4, "ding.wav", 0.3), (3.1, "puff.wav", 0.3), (T_GUESS + 0.3, "clonk.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_AIR + 1.6, "squeak.wav", 0.3), (T_AIR + 2.3, "squeak.wav", 0.3), (T_AIR + 3.0, "boing.wav", 0.45), (T_AIR + 3.1, "puff.wav", 0.4), (T_NEST + 0.2, "ding.wav", 0.25), (T_NEST + 2.6, "clink.wav", 0.3), (T_NEST + 3.8, "clink.wav", 0.35), (T_NEST + 5.0, "clink.wav", 0.3), (T_HIDE + 0.8, "slide-down.wav", 0.35), (T_HIDE + 1.4, "puff.wav", 0.35), (T_HIDE + 3.8, "ding.wav", 0.35), (T_RUN, "zip-up.wav", 0.35), (T_RUN + 0.3, "crowd_walk.wav", 0.18), (T_RUN + 1.5, "ding.wav", 0.35), (T_RUN + 3.6, "sparkle.wav", 0.25), (T_ASK, "squeak.wav", 0.3), (T_ASK + 1.6, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

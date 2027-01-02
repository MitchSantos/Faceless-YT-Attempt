"""CuboLab EP139: "Por que a coruja vira tanto a cabeça?" (its eyes cannot move). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_TRY, T_EYE, T_FIX, T_BONE, T_COUNT, T_BLOOD, T_ASK, T_CARD = 4.0, 7.8, 11.4, 14.8, 18.8, 22.4, 26.6, 32.4, 36.8


class Owl:
    """A round owl, about 1.25 tall, facing us; .set(place, turn of the head in radians, …)."""

    def __init__(self, M):
        a, b, c = mat("ow1", (0.56, 0.40, 0.27), 0.85), mat("ow2", (0.93, 0.84, 0.70), 0.85), mat("ow3", (0.42, 0.29, 0.19), 0.85)
        o = mat("beak", (0.96, 0.66, 0.24), 0.4)
        self.root = empty("owl")
        q = [blob("b", (0, 0, 0.42), (0.36, 0.32, 0.44), a, 36), blob("bl", (0, -0.085, 0.38), (0.27, 0.26, 0.35), b, 32), *[blob("w", (s * 0.335, 0.03, 0.42), (0.085, 0.22, 0.33), c, 24) for s in (-1, 1)], blob("tl", (0, 0.22, 0.07), (0.14, 0.07, 0.20), c, 18)]
        for z, n in ((0.52, 3), (0.42, 4), (0.32, 3)):
            q += [blob("sp", ((k - (n - 1) / 2) * 0.115, -0.085 - 0.262 * math.sqrt(max(0.05, 1 - ((k - (n - 1) / 2) * 0.115 / 0.27) ** 2 - ((z - 0.38) / 0.35) ** 2)), z), (0.026, 0.012, 0.036), c, 10) for k in range(n)]
        for s in (-1, 1):
            q += [tube("ft", [(s * 0.13 + 0.055 * k, -0.16, 0.02), (s * 0.13 + 0.060 * k, -0.27, 0.015), (s * 0.13 + 0.062 * k, -0.31, -0.03)], 0.026, o) for k in (-1, 0, 1)]
        for x in q:
            x.parent = self.root
        self.head = empty("ohead", parent=self.root)
        h = [blob("h", (0, 0, 0.20), (0.36, 0.31, 0.28), a, 36), *[blob("d", (s * 0.135, -0.195, 0.20), (0.165, 0.125, 0.175), b, 28) for s in (-1, 1)], prism("bk", [(-0.045, 0.05), (0.045, 0.05), (0.0, -0.085)], 0.09, o, (0, -0.335, 0.165), 0.015)]
        h += [tube("tf", [(s * 0.17, -0.06, 0.40), (s * 0.23, -0.07, 0.50), (s * 0.29, -0.06, 0.58)], 0.062, c, taper=[1.0, 0.75, 0.25]) for s in (-1, 1)]
        h += [ball("e0", (s * 0.135, -0.292, 0.215), 0.080, mat("oiris", (1.0, 0.74, 0.18), 0.3), 24) for s in (-1, 1)]
        h += [blob("e1", (s * 0.135, -0.352, 0.215), (0.046, 0.026, 0.046), M["eye"], 18) for s in (-1, 1)]
        h += [ball("e2", (s * 0.135 + 0.018, -0.378, 0.235), 0.011, M["white"], 8) for s in (-1, 1)]
        for x in h:
            x.parent = self.head
        self.lid = [blob("ld", (s * 0.135, -0.30, 0.215), (0.090, 0.090, 0.086), a, 20) for s in (-1, 1)]
        for x in self.lid:
            x.parent = self.head

    def set(self, loc, turn=0.0, face=0.0, s=1.0, tilt=0.0, blink=0.0, hop=0.0):
        self.root.matrix_basis = T(V(loc) + V((0, 0, hop))) @ R(face, 4, "Z") @ cena.Matrix.Scale(max(1e-4, s), 4)
        self.head.matrix_basis = T((0, 0.0, 0.79)) @ R(turn, 4, "Z") @ R(tilt, 4, "Y")
        for x in self.lid:
            x.scale = (1, 1, max(0.001, blink))
            show(x, blink > 0.05 and s > 0.01)
        return self

    def at(self, p):
        return self.root.matrix_basis @ V(p)


def bone(name, m, s=1.0, h=1.0):
    """One bone of the neck, seen from the front: a ring with two wings."""
    return merge(name, [cyl("b0", (0, 0, 0), 0.15 * s, 0.105 * s * h, m, 28), blob("b1", (0.20 * s, 0, 0), (0.10 * s, 0.07 * s, 0.045 * s * h), m, 16), blob("b1", (-0.20 * s, 0, 0), (0.10 * s, 0.07 * s, 0.045 * s * h), m, 16), blob("b2", (0, -0.15 * s, 0), (0.05 * s, 0.09 * s, 0.045 * s), m, 14)])


def build(st):
    M = st.M
    O = {}
    # ---- on the branch, at night
    st.set("galho", 5.8, 4.6, (0.30, 0.40, 0.34), (0.16, 0.22, 0.38))
    wd = mat("bark", (0.44, 0.31, 0.21), 0.9)
    tube("br", bez([(-2.7, 0.35, 1.02), (-1.2, 0.2, 1.10), (0.2, 0.15, 1.12), (1.3, 0.25, 1.05), (2.7, 0.4, 1.22)], 30), 0.12, wd)
    tube("br2", bez([(1.2, 0.27, 1.06), (1.5, 0.35, 1.5), (1.95, 0.4, 1.85)], 12), 0.055, wd, taper=[1.0 - 0.05 * k for k in range(13)])
    for i, (x, z, a) in enumerate(((1.9, 1.88, 0.4), (1.62, 1.62, 2.4), (-1.6, 1.24, 1.9), (-2.1, 1.20, 0.9))):
        o = blob("lf", (x, 0.35, z), (0.22, 0.05, 0.10), mat("lfo", (0.34, 0.56, 0.36), 0.8), 16)
        o.rotation_euler = (0, -a, 0)
    ball("moon", (0.84, 1.9, 2.38), 0.23, mat("moonm", (0.98, 0.94, 0.78), 0.6, emit=(1.0, 0.92, 0.66), strength=0.9), 36)
    for i in range(16):
        ball("st", (-2.6 + 5.2 * ((i * 0.618) % 1), 1.95, 1.7 + 2.0 * ((i * 0.381) % 1)), 0.022, M["white"], 8)
    O["o"] = Owl(M)
    O["arc"] = [ball("ar", (0, 0, 0), 0.035, mat("arcm", (1.0, 0.78, 0.24), 0.4, emit=(1.0, 0.7, 0.2), strength=0.8), 10) for _ in range(28)]
    # ---- the boy tries it too
    st.set("menino", 5.8, 4.6, (0.86, 0.74, 0.54), (0.34, 0.56, 0.60))
    O["you"] = Boneco(M, you=True, s=1.75)
    O["o2"] = Owl(M)
    O["zig"] = [prism("zg", [(0.0, 0.16), (0.07, 0.02), (0.02, 0.02), (0.06, -0.14), (-0.06, 0.03), (-0.01, 0.03)], 0.03, mat("zigm", (0.98, 0.80, 0.24), 0.4), (0, 0, 0), 0.004) for _ in range(4)]
    # ---- the eyes: ours roll, the owl's are long tubes, fixed
    st.set("olho", 5.8, 4.6, (0.84, 0.72, 0.62), (0.26, 0.34, 0.46))
    ey, bn = mat("eyew", (0.97, 0.97, 0.96), 0.2), mat("skb", (0.90, 0.85, 0.74), 0.7)
    O["e1"] = join("eA", [ball("e0", (0, 0, 0), 0.36, ey, 40), blob("e1", (0, -0.30, 0), (0.17, 0.085, 0.17), mat("irisb", (0.40, 0.26, 0.16), 0.3), 28), blob("e2", (0, -0.365, 0), (0.085, 0.035, 0.085), M["eye"], 20)])
    O["r1"] = ring("rg", (0, 0, 0), 0.43, 0.06, bn, (PI / 2, 0, 0), 48)
    q = [lathe("t0", [(0.0, 0.34), (0.30, 0.32), (0.32, 0.20), (0.24, 0.04), (0.23, -0.16), (0.30, -0.34), (0.0, -0.36)], ey, seg=44), lathe("t1", [(0.0, -0.44), (0.12, -0.42), (0.22, -0.35), (0.0, -0.33)], mat("oiris", (1.0, 0.74, 0.18), 0.3), seg=36), lathe("t2", [(0.0, -0.47), (0.08, -0.445), (0.11, -0.41), (0.0, -0.40)], M["eye"], seg=30)]
    O["e2"] = join("eB", q)
    O["r2"] = lathe("rh", [(0.33, 0.10), (0.27, 0.02), (0.27, -0.12), (0.34, -0.26), (0.42, -0.24), (0.36, -0.10), (0.36, 0.02), (0.41, 0.12), (0.33, 0.10)], bn, seg=48)
    O["x"] = [box("n0", (0, 0, 0), (0.09, 0.06, 0.46), mat("nor", (0.92, 0.22, 0.20), 0.4), 0.02) for _ in (0, 1)]
    O["dot"] = ball("dot", (0, 0, 0), 0.075, mat("fly", (0.96, 0.36, 0.28), 0.4), 16)
    # ---- 7 and 14 bones
    st.set("ossos", 5.8, 4.8, (0.80, 0.76, 0.66), (0.30, 0.44, 0.44))
    O["b7"] = [bone("b7", bn, 1.0, 1.75) for _ in range(7)]
    O["b14"] = [bone("b14", mat("bn2", (0.98, 0.80, 0.46), 0.6), 0.86) for _ in range(14)]
    # ---- the hole for the blood vessel
    st.set("furo", 5.8, 4.6, (0.86, 0.66, 0.60), (0.38, 0.22, 0.30))
    O["big"] = [join("bh", [ring("h0", (0, 0, 0), 0.60, 0.17, bn, (0, 0, 0), 56), blob("h1", (0.78, 0.1, 0), (0.26, 0.20, 0.15), bn, 24), blob("h1", (-0.78, 0.1, 0), (0.26, 0.20, 0.15), bn, 24)]) for _ in range(3)]
    O["ves"] = tube("vs", [(0, 0, 0.3 + 0.1 * k) for k in range(31)], 0.060, mat("blood", (0.88, 0.16, 0.18), 0.3))
    O["cel"] = [ball("cl", (0, 0, 0), 0.085, mat("cell", (0.98, 0.44, 0.40), 0.35), 12) for _ in range(9)]
    return O


def look270(t, t0):
    """Slowly round to the back and on: 0 -> 270 degrees, a wait, back again. In degrees."""
    return 270 * smooth((t - t0) / 1.5) * (1 - smooth((t - t0 - 2.3) / 0.7))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "galho":
        y = t - T_ASK
        d = look270(t, 0.6) if y < 0 else look270(t, T_ASK + 1.0)
        O["o"].set((-0.05, 0.0, 1.20), math.radians(d), 0.0, 1.15, blink=1.0 if (t % 3.1) < 0.12 else 0.0, tilt=0.35 * smooth((t - 7.0) / 0.4) if y < 0 and t > 7.0 else 0.22 * S((y - 4.0) * 1.9) if y > 4.0 else 0.0)
        for i, o in enumerate(O["arc"]):
            a = math.radians(270 * i / 27)
            on = 270 * i / 27 <= d + 1 and d > 4
            put(o, (-0.05 + 0.66 * S(a), 0.0 - 0.66 * C(a), 2.02 + 0.0), None, 1.0 if on else 0.0)
        return {"pts": {"o": (0.80, -0.5, 1.72)}, "g": t - T_GUESS, "y": y, "d": d}
    if w == "menino":
        a = t - T_TRY
        k = smooth((a - 0.5) / 1.0)
        tw = 1.40 * k + (0.05 * S(t * 40) if 1.4 < a < 2.6 else 0)
        O["you"].set((-0.42, 0.0, 0.03), 0.0, look=(tw, 0.0), mouth="o" if a < 2.2 else "flat", brow=0.8, armL=(0.4, 0.4), armR=(0.4, 0.4), t=t, arrow=False)
        O["o2"].set((0.80, 0.15, 0.06), math.radians(look270(t, T_TRY + 0.3)), -0.15, 0.95)
        for i, o in enumerate(O["zig"]):
            u = a - 1.45 - 0.12 * i
            an = 0.5 + 0.7 * i
            put(o, (-0.42 + (0.42 + 0.25 * u) * C(an) * (1 if i % 2 else -1), -0.4, 1.20 + 0.15 * S(an) + 0.10 * u), (0, 0.6 * (i - 1.5), 0), 1.3 * pop(u, 0, 0.15) * (1 - smooth((u - 0.9) / 0.3)) if u > 0 else 0.0)
        return {"pts": {"b": (-0.42, -0.6, 2.42), "o": (0.80, -0.5, 1.62)}, "a": a}
    if w == "olho":
        a, f = t - T_EYE, t - T_FIX
        dx, dz = 0.55 * S(t * 1.7), 0.35 * S(t * 2.3)
        put(O["dot"], (0.0 + 0.95 * S(t * 1.7), -0.75, 2.32 + 0.28 * S(t * 2.3)), None, 1.0 if a > 0.3 else 0.0)
        O["e1"].matrix_basis = T((-0.62, 0.0, 1.62)) @ R(dx * 1.2, 4, "Z") @ R(-dz - 0.25, 4, "X")
        put(O["r1"], (-0.62, 0.0, 1.62), None, 1.0)
        n = 0.02 * S(t * 38) if f > 0 and (f % 1.2) < 0.4 else 0.0    # it tries, but it is stuck
        Q = T((0.62 + n, 0.05, 1.62)) @ R(-1.02, 4, "Z") @ R(-PI / 2, 4, "X")
        O["e2"].matrix_basis = Q @ cena.Matrix.Scale(1.15, 4)
        O["r2"].matrix_basis = Q @ cena.Matrix.Scale(1.15, 4)
        for i, o in enumerate(O["x"]):
            put(o, (0.62, -0.62 - 0.05 * i, 1.02), (0, PI / 4 if i else -PI / 4, 0), pop(f, 0.6, 0.25))
        return {"pts": {"n": (-0.62, -0.5, 0.62), "c": (0.62, -0.5, 0.62)}, "a": a, "f": f}
    if w == "ossos":
        a, c = t - T_BONE, t - T_COUNT
        tw = 0.5 + 0.5 * S((t - T_BONE) * 1.5 - 1.2)
        n7, n14 = max(0, min(7, int((a - 0.3) / 0.16) + 1 if a > 0.3 else 0)), max(0, min(14, int((a - 1.5) / 0.11) + 1 if a > 1.5 else 0))
        for i, o in enumerate(O["b7"]):
            put(o, (-0.64, 0.0, 0.82 + 0.252 * i), (0, 0, 0.0 if c < 0 else -0.19 * i * tw), pop(a, 0.3 + 0.16 * i, 0.2))
        for i, o in enumerate(O["b14"]):
            put(o, (0.64, 0.0, 0.78 + 0.126 * i), (0, 0, 0.0 if c < 0 else -0.335 * i * tw), pop(a, 1.5 + 0.11 * i, 0.2))
        return {"pts": {"a": (-0.64, -0.5, 0.52), "b": (0.64, -0.5, 0.52)}, "a": a, "c": c, "n7": n7, "n14": n14}
    if w == "furo":
        a = t - T_BLOOD
        tw = S(a * 1.6)
        P = []
        for k in range(31):
            z = 0.3 + 0.1 * k
            u = (z - 1.8) / 1.5
            P.append((0.20 * tw * S(2.2 * u), 0.10 * tw * C(1.5 * u) - 0.05, z))
        retube(O["ves"], P)
        for i, o in enumerate(O["big"]):
            put(o, (0.10 * tw * (i - 1), 0.0, 1.10 + 0.68 * i), (0, 0, 0.75 * tw * (i - 1) + 0.0), 1.0)
        for i, o in enumerate(O["cel"]):
            j = ((t * 0.55 + i / 9) % 1) * 30
            p = V(P[int(j)]).lerp(V(P[min(30, int(j) + 1)]), j % 1)
            put(o, tuple(p + V((0, -0.02, 0))), None, 0.95 * smooth(min(j, 30 - j) / 2.5))
        return {"pts": {"v": (0.36, -0.9, 2.86), "h": (-0.62, -0.9, 0.62)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "galho":
        if row["y"] > 0:
            return ("E VOCÊ COM 270°?", None, GOLD, INK, 58)
        return (f"{int(round(row['d']))} GRAUS", None, CREAM, INK) if row["g"] < 0 else (["TEM RODINHA?", "É UM PARAFUSO?"][min(1, int(row["g"] / 1.9))], None, CREAM, INK, 60)
    if w == "menino":
        return ("VOCÊ × CORUJA", None, CREAM, INK, 60) if row["a"] < 1.45 else ("CREC!", None, RED, CREAM)
    if w == "olho":
        return ("O SEU OLHO RODA", None, CREAM, INK, 58) if row["f"] < 0 else ("O DELA NÃO SAI DO LUGAR", None, RED, CREAM, 50)
    if w == "ossos":
        return (f"{row['n7']} × {row['n14']} OSSOS", "NO PESCOÇO", GOLD, INK, 60)
    return ("FURO COM FOLGA", "10 VEZES MAIS LARGO QUE A VEIA", TEAL, CREAM, 58)


EP = dict(
    end=END, title=("POR QUE A CORUJA VIRA", "TANTO A CABEÇA?"), counter=counter, fstop=3.3,
    shots=[(0, "galho", (0.0, 0, 1.75), 4.0, -4, 6), (T_GUESS, "galho", (0.0, 0, 1.75), 3.6, 4, 7), (T_TRY, "galho", (0.0, 0, 1.75), 3.8, -3, 6), (T_TRY, "menino", (0.05, 0, 1.30), 4.3, -4, 5, "cut"), (T_EYE, "menino", (0.05, 0, 1.30), 4.0, 4, 5), (T_EYE, "olho", (0, 0, 1.55), 4.3, -4, 5, "cut"), (T_FIX, "olho", (0.0, 0, 1.50), 4.4, 0, 5), (T_BONE, "olho", (0.1, 0, 1.45), 4.1, 4, 5),
           (T_BONE, "ossos", (0, 0, 1.60), 4.5, -4, 5, "cut"), (T_COUNT, "ossos", (0, 0, 1.60), 4.3, 0, 8), (T_BLOOD, "ossos", (0, 0, 1.60), 4.4, 4, 10), (T_BLOOD, "furo", (0, 0, 1.70), 4.4, -4, 12, "cut"), (T_ASK, "furo", (0, 0, 1.70), 4.0, 4, 12), (T_ASK, "galho", (0.0, 0, 1.75), 4.0, 4, 6, "cut"), (T_CARD - 0.1, "galho", (0.0, 0, 1.75), 3.8, -3, 6), (T_CARD + 1.2, "galho", (0, 0, 1.00), 7.4, -3, 6)],
    caps=[(0.0, "ELA OLHA PRA FRENTE…"), (1.4, "PRA TRÁS… E AINDA CONTINUA", GOLD, INK), (T_GUESS, "270 GRAUS: QUASE UMA VOLTA"), (T_TRY, "TENTA AÍ. DEVAGAR!"), (T_TRY + 1.6, "A GENTE MAL OLHA PRO LADO", GOLD, INK), (T_EYE, "MAS VOCÊ TEM UM TRUQUE:"), (T_EYE + 1.6, "SEU OLHO RODA SOZINHO", GOLD, INK), (T_FIX, "O DA CORUJA É UM TUBO, PRESO"), (T_FIX + 2.0, "PRA VER DO LADO, SÓ VIRANDO TUDO", RED, CREAM), (T_BONE, "ENTÃO O PESCOÇO CAPRICHOU"), (T_BONE + 1.8, "14 OSSOS. VOCÊ TEM 7", GOLD, INK), (T_COUNT, "CADA UM VIRA UM POUQUINHO"), (T_COUNT + 2.0, "SOMANDO TUDO, DÁ 270 GRAUS", RED, CREAM), (T_BLOOD, "E O SANGUE? NÃO DÁ NÓ?"), (T_BLOOD + 2.0, "A VEIA PASSA NUM FURO ENORME", RED, CREAM), (T_BLOOD + 4.0, "TORCE À VONTADE, SEM APERTAR", GOLD, INK), (T_ASK, "SE A SUA CABEÇA VIRASSE ASSIM"), (T_ASK + 1.9, "O QUE VOCÊ FAZIA PRIMEIRO?", GOLD, INK)],
    tags=[(1.6, T_GUESS, "o", "270°", RED, CREAM, 0, 40), (T_EYE + 0.5, T_BONE, "n", "O SEU", CREAM, INK, 0, 34), (T_EYE + 0.5, T_BONE, "c", "O DELA", RED, CREAM, 0, 34), (T_BONE + 0.4, T_BLOOD, "a", "VOCÊ: 7", CREAM, INK, 0, 34), (T_BONE + 1.8, T_BLOOD, "b", "CORUJA: 14", GOLD, INK, 0, 32), (T_BLOOD + 0.6, T_ASK, "v", "VEIA", RED, CREAM, 0, 34), (T_BLOOD + 2.0, T_ASK, "h", "OSSO", CREAM, INK, 0, 34)],
    card=(T_CARD, [(RED, "O OLHO DELA É FIXO", "pra olhar, vira a cabeça"), (GOLD, "14 OSSOS NO PESCOÇO", "o dobro dos seus 7"), (TEAL, "A VEIA TEM FOLGA", "o furo é 10 vezes mais largo")], "PRÓXIMO: POR QUE O SEMÁFORO É VERDE, AMARELO E VERMELHO?"),
    cues=[(0.6, "squeak.wav", 0.3), (1.4, "squeak.wav", 0.3), (2.1, "ding.wav", 0.4), (2.9, "zip-up.wav", 0.3), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.9, "clonk.wav", 0.25), (T_TRY + 0.5, "squeak.wav", 0.3), (T_TRY + 1.45, "clonk_big.wav", 0.45), (T_EYE, "boing.wav", 0.3), (T_EYE + 1.6, "sparkle.wav", 0.3), (T_FIX, "clink.wav", 0.35), (T_FIX + 0.6, "clonk.wav", 0.45), *[(T_BONE + 0.3 + 0.16 * i, "clink.wav", 0.22) for i in range(7)], *[(T_BONE + 1.5 + 0.11 * i, "clink.wav", 0.18) for i in range(14)], (T_COUNT, "squeak.wav", 0.3), (T_COUNT + 2.0, "ding.wav", 0.4), (T_BLOOD, "drip.wav", 0.35), (T_BLOOD + 2.0, "slide-down.wav", 0.3), (T_BLOOD + 4.0, "ding.wav", 0.35), (T_ASK + 1.0, "squeak.wav", 0.3), (T_ASK + 1.9, "boing.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

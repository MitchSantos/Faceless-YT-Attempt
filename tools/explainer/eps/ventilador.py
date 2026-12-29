"""CuboLab EP173: "O ventilador esfria o ar?" (it cools you, not the room). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import arrow, cross, streaks  # noqa: E402

END = 42.0
T_GUESS, T_TERM, T_PELE, T_SUOR, T_VAZIO, T_ASK, T_CARD = 4.2, 7.8, 14.0, 20.0, 26.0, 32.4, 36.8


class Fan:
    """A table fan; its face looks to -y, .set turns the head and the blades."""

    def __init__(self, M, col=(0.20, 0.56, 0.62)):
        c, g = mat("fanc", col, 0.5), mat("steel", (0.66, 0.70, 0.76), 0.35)
        self.root = empty("fan")
        self.head = empty("fanh", (0, 0, 0.98), self.root)
        for o in (lathe("n0", [(0.0, 0.0), (0.30, 0.0), (0.31, 0.03), (0.27, 0.08), (0.06, 0.12), (0.045, 0.16), (0.045, 0.78), (0.0, 0.79)], c, (0, 0, 0), 40), cyl("n1", (0, 0.05, 0.80), 0.07, 0.14, c, 24)):
            o.parent = self.root
        q = [cyl("n2", (0, 0.14, 0), 0.13, 0.26, c, 30, (PI / 2, 0, 0)), ring("n3", (0, -0.10, 0), 0.44, 0.024, g, (PI / 2, 0, 0), 56), ring("n3", (0, 0.04, 0), 0.44, 0.020, g, (PI / 2, 0, 0), 56), ring("n4", (0, -0.125, 0), 0.24, 0.010, g, (PI / 2, 0, 0), 44), cyl("n5", (0, -0.135, 0), 0.075, 0.03, c, 28, (PI / 2, 0, 0))]
        for i in range(14):
            a = 2 * PI * i / 14
            q.append(tube("n6", [(0.07 * math.cos(a), -0.135, 0.07 * math.sin(a)), (0.26 * math.cos(a), -0.132, 0.26 * math.sin(a)), (0.44 * math.cos(a), -0.10, 0.44 * math.sin(a))], 0.0075, g))
        for o in q:
            o.parent = self.head
        self.bl = empty("fanb", (0, -0.03, 0), self.head)
        for i in range(3):
            P = [(0.05, -0.05), (0.18, -0.13), (0.33, -0.15), (0.395, -0.05), (0.37, 0.07), (0.20, 0.08), (0.05, 0.05)]
            o = prism("n7", P, 0.018, mat("blade", (0.90, 0.92, 0.94), 0.5), (0, 0, 0), 0.006)
            o.rotation_euler = (0, 2 * PI * i / 3, 0)
            o.parent = self.bl

    def set(self, loc, face=0.0, s=1.0, turn=0.0, spin=0.0):
        self.root.matrix_basis = T(loc) @ R(face, 4, "Z") @ cena.Matrix.Scale(s, 4)
        self.head.rotation_euler = (0, 0, turn)
        self.bl.rotation_euler = (0, spin, 0)
        return self


def wind(objs, t, a, b, wide, high, v=1.6, k=1.0, seed=1):
    """Short white strokes that fly from a to b."""
    a, b = V(a), V(b)
    d = (b - a)
    for i, o in enumerate(objs):
        r = random.Random(seed * 97 + i)
        u = (r.random() + t * v / d.length) % 1
        p = a.lerp(b, u) + V((0, r.uniform(-wide, wide), r.uniform(-high, high) * (0.6 + 0.6 * u)))
        put(o, tuple(p), (0, -math.atan2(d.z, d.x), 0), k * smooth(u / 0.1) * smooth((1 - u) / 0.2))


def thermo(M, name, loc):
    x, y, z = loc
    box(name, (x, y, z), (0.44, 0.06, 1.24), M["white"], 0.05)
    cyl("tg", (x, y - 0.04, z + 0.06), 0.045, 0.88, mat("tgl", (0.78, 0.82, 0.86), 0.4), 20)
    ball("tg2", (x, y - 0.04, z - 0.42), 0.095, mat("redk", (0.88, 0.16, 0.14), 0.5), 24)
    for i in range(8):
        box("tk", (x + 0.13, y - 0.035, z - 0.24 + 0.10 * i), (0.08 if i % 2 else 0.05, 0.01, 0.014), M["dark"], 0.0)
    o = box("tm", (0, 0, 0.5), (0.052, 0.052, 1.0), mat("redk", (0.88, 0.16, 0.14), 0.5), 0.01)
    e = empty("tme", (x, y - 0.075, z - 0.40))
    o.parent = e
    return e


def build(st):
    M = st.M
    O = {}
    wood = mat("wood", (0.60, 0.42, 0.27), 0.8)
    wh = mat("wind", (0.90, 0.96, 1.0), 0.5, emit=(0.8, 0.9, 1.0), strength=0.25)
    # ---- a hot day
    st.set("sala", 6.0, 4.8, (0.80, 0.68, 0.52), (0.96, 0.64, 0.40))
    O["f1"] = Fan(M)
    O["you"] = Boneco(M, you=True, s=1.16)
    O["sw"] = [ball("sw", (0, 0, 0), 0.034, mat("swm", (0.40, 0.76, 0.96), 0.2), 12) for _ in range(5)]
    O["w1"] = [box("ws", (0, 0, 0), (0.26, 0.012, 0.012), wh, 0.004) for _ in range(12)]
    # ---- the test: a closed room
    st.set("teste", 6.0, 4.8, (0.80, 0.68, 0.52), (0.42, 0.62, 0.70))
    O["f2"] = Fan(M)
    O["th"] = thermo(M, "th", (0.68, 0.30, 1.28))
    box("ts", (0.68, 0.30, 0.34), (0.10, 0.10, 0.66), wood, 0.01), cyl("tb", (0.68, 0.30, 0.05), 0.24, 0.06, wood, 30)
    O["w2"] = [box("ws", (0, 0, 0), (0.26, 0.012, 0.012), wh, 0.004) for _ in range(12)]
    O["hot"] = [tube("hw", [(0, 0, 0)] * 9, 0.020, mat("heat", (1.0, 0.46, 0.16), 0.4, emit=(1, 0.35, 0.05), strength=0.35)) for _ in range(3)]
    # ---- close to the skin
    st.set("pele", 6.0, 4.8, (0.80, 0.68, 0.52), (0.30, 0.42, 0.56))
    sk, sk2 = mat("skinx", (0.90, 0.66, 0.50), 0.8), mat("skiny", (0.96, 0.76, 0.62), 0.8)
    box("s0", (0, 0.2, 0.42), (2.7, 0.7, 0.72), sk, 0.03), box("s1", (0, 0.19, 0.82), (2.72, 0.74, 0.14), sk2, 0.05)
    for i, x in enumerate((-0.78, -0.12, 0.62)):
        cyl("po", (x, -0.02, 0.892), 0.055, 0.012, mat("pore", (0.70, 0.42, 0.32), 0.9), 20)
        tube("hr", [(x + 0.28, 0.1, 0.86), (x + 0.30, 0.1, 1.10), (x + 0.36, 0.1, 1.30)], 0.014, M["dark"], taper=[1.2, 1.0, 0.4])
    O["wm"] = [ball("wm", (0, 0, 0), 0.082, mat("warm", (1.0, 0.50, 0.18), 0.4, emit=(1, 0.35, 0.05), strength=0.3), 18) for _ in range(30)]
    O["cd"] = [ball("cd", (0, 0, 0), 0.082, mat("cool", (0.50, 0.80, 0.96), 0.4, emit=(0.3, 0.7, 0.9), strength=0.2), 18) for _ in range(24)]
    O["w3"] = [box("ws", (0, 0, 0), (0.34, 0.014, 0.014), wh, 0.004) for _ in range(14)]
    O["dr"] = [blob("dr", (0, 0, 0), (0.13, 0.12, 0.10), mat("swm", (0.40, 0.76, 0.96), 0.2), 24) for _ in range(3)]
    O["va"] = [ball("va", (0, 0, 0), 0.034, mat("swm", (0.40, 0.76, 0.96), 0.2), 12) for _ in range(24)]
    # ---- nobody there
    st.set("vazio", 6.0, 4.8, (0.80, 0.68, 0.52), (0.58, 0.50, 0.70))
    O["f4"] = Fan(M)
    c = mat("chairm", (0.88, 0.62, 0.22), 0.7)
    box("c0", (0.56, 0.15, 0.46), (0.62, 0.56, 0.09), c, 0.02), box("c1", (0.84, 0.15, 0.88), (0.08, 0.56, 0.86), c, 0.02)
    for x in (0.31, 0.81):
        for y in (-0.08, 0.38):
            box("c2", (x, y, 0.22), (0.07, 0.07, 0.42), c, 0.01)
    O["w4"] = [box("ws", (0, 0, 0), (0.26, 0.012, 0.012), wh, 0.004) for _ in range(12)]
    O["y2"] = Boneco(M, you=True, s=1.0)
    O["plug"] = join("plug", [box("g0", (0, 0, 0), (0.20, 0.14, 0.16), M["dark"], 0.03), cyl("g1", (-0.14, 0.035, 0), 0.016, 0.12, mat("steel", (0.66, 0.70, 0.76), 0.35), 10, (0, PI / 2, 0)), cyl("g1", (-0.14, -0.035, 0), 0.016, 0.12, mat("steel", (0.66, 0.70, 0.76), 0.35), 10, (0, PI / 2, 0))])
    O["cord"] = tube("cord", [(0, 0, 0)] * 13, 0.018, M["dark"])
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "sala":
        y = t - T_ASK
        on = smooth((t - 1.3) / 0.8) if y < 0 else 1.0
        sp = 22 * max(0.0, t - 1.3) if y < 0 else 22 * t
        O["f1"].set((-0.66, 0.10, 0.03), PI / 2 * 0.72, 1.28, 0.0, sp)
        O["you"].set((0.60, 0.05, 0.03), -PI / 2 * 0.52 if y < 0 else -0.35, armL=(0.2, 0.15 + 1.1 * on), armR=(0.2, 0.15 + 1.1 * on), look=(0.0, 0.20 * on), eyes=0.0 if on > 0.6 and t % 2.4 < 1.6 else 1.0, mouth="smile" if on > 0.5 else "sad", hop=0, lean=-0.10 * on, t=t, arrow=True)
        for i, o in enumerate(O["sw"]):
            u = (t * 0.8 + i * 0.2) % 1
            put(o, ((0.30, 0.88, 0.34, 0.84, 0.32)[i], -0.24, 1.34 - 0.34 * u), None, (1 - on) * S(PI * u) if y < 0 else 0.0)
        wind(O["w1"], t, (-0.30, -0.15, 1.28), (0.62, -0.12, 1.10), 0.16, 0.26, 2.4, on, 1)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "teste":
        a = t - T_TERM
        O["f2"].set((-0.62, 0.15, 0.03), PI / 2 * 0.62, 1.22, 0.0, 22 * t)
        wind(O["w2"], t, (-0.25, -0.10, 1.22), (0.62, 0.05, 1.22), 0.16, 0.30, 2.4, 1.0, 2)
        k = 0.560 + 0.030 * smooth((a - 3.4) / 1.6)
        O["th"].scale = (1, 1, k)
        for i, o in enumerate(O["hot"]):                        # the motor is warm
            x0 = -0.80 + 0.13 * i
            q = pop(a, 3.2 + 0.15 * i, 0.4)
            retube(o, [(x0 + 0.030 * S(j * 1.1 + t * 5 + i), 0.10, 1.92 + 0.055 * j) for j in range(9)], [max(1e-3, q * (1.1 - 0.08 * j)) for j in range(9)])
        return {"pts": {"t": (0.68, -0.2, 2.06), "m": (-0.66, -0.2, 2.50)}, "a": a}
    if w == "pele":
        a, b = t - T_PELE, t - T_SUOR
        go = smooth((a - 2.2) / 0.5)
        for i, o in enumerate(O["wm"]):                         # a blanket of warm air sits on the skin
            r = random.Random(i)
            x0 = -1.15 + 2.3 * ((i * 0.618) % 1)
            p = V((x0 + 0.04 * S(t * 2 + i), -0.08 + 0.05 * S(i), 1.02 + 0.13 * (i % 3) + 0.03 * S(t * 2.4 + 2 * i)))
            u = max(0.0, a - 2.2 - 0.45 * (x0 + 1.15) / 2.3 - 0.25 * r.random()) / 0.9
            put(o, tuple(p + V((2.6 * u * u, 0, 0.55 * u * u))), None, 1.0 if u < 1.1 else 0.0)
        for i, o in enumerate(O["cd"]):
            r = random.Random(i + 60)
            v = (t * 0.55 + r.random()) % 1
            put(o, (lerp(-1.6, 1.6, v), -0.06, 1.06 + 0.55 * r.random() + 0.03 * S(t * 3 + i)), None, smooth((a - 2.6) / 0.6))
        wind(O["w3"], t, (-1.4, -0.16, 1.45), (1.5, -0.16, 1.55), 0.05, 0.42, 3.2, go, 3)
        for i, o in enumerate(O["dr"]):                         # the sweat dries
            k = smooth((b - 0.2 - 0.25 * i) / 0.5) * (1 - 0.92 * smooth((b - 1.6 - 0.3 * i) / 2.4))
            put(o, ((-0.78, -0.12, 0.62)[i], -0.04, 0.90 + 0.05 * k), None, k if b > 0 else 0.0)
        for i, o in enumerate(O["va"]):
            r = random.Random(i + 7)
            v = (b - 1.5 - 0.11 * i) / 1.1
            x = (-0.78, -0.12, 0.62)[i % 3] + r.uniform(-0.08, 0.08)
            put(o, (x + 0.9 * max(0, v) ** 1.5, -0.12, 0.98 + 0.75 * v), None, 1 - v if 0 < v < 1 else 0.0)
        return {"pts": {"w": (0.0, -0.3, 1.52), "s": (-0.12, -0.3, 1.16)}, "a": a, "b": b}
    if w == "vazio":
        a = t - T_VAZIO
        off = smooth((a - 3.2) / 0.3)
        sp = 22 * min(a, 3.3) + (22 * (1 - math.exp(-1.6 * max(0.0, a - 3.3))) / 1.6)
        O["f4"].set((-0.62, 0.35, 0.03), PI / 2 * 0.62, 1.10, 0.0, sp)
        wind(O["w4"], t, (-0.28, 0.0, 1.12), (0.70, 0.10, 1.00), 0.16, 0.24, 2.4, 1 - off, 4)
        g = smooth((a - 2.0) / 0.9)
        px = lerp(-0.70, -0.42, off)
        O["y2"].set((lerp(1.6, 0.28, g), -0.62, 0.03), -PI / 2 * 0.80 if a < 3.6 else 0.0, armL=(0.4 + 0.9 * smooth((a - 2.8) / 0.3), 0.1), armR=(0.4 + 0.9 * smooth((a - 2.8) / 0.3), 0.1) if a < 3.6 else (0.2, 0.2), walk=1.3 * g, look=(0, -0.2) if a < 3.6 else (0, 0), mouth="smile", t=t, arrow=False)
        pz = 0.32 + 0.12 * off
        put(O["plug"], (px + 0.18, -0.60, pz), None, 0.9)
        retube(O["cord"], [tuple(q) for q in bez([V((px + 0.28, -0.60, pz)), V((px + 0.45, -0.45, 0.08)), V((-0.3, -0.10, 0.05)), V((-0.60, 0.20, 0.08))], 12)], [1.0] * 13)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "sala":
        if row["y"] > 0:
            return ("SIM OU NÃO?", None, GOLD, INK, 64)
        return ("QUE CALOR…", None, RED, CREAM, 64) if t < 1.6 else ("AAAAH!", None, TEAL, CREAM, 66) if row["g"] < 0 else (["ELE FAZ VENTO FRIO?", "ELE GELA O AR?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 54)
    if w == "teste":
        return ("NEM 1 GRAU A MENOS!", None, RED, CREAM, 54) if row["a"] < 3.4 else ("O MOTOR ATÉ ESQUENTA", None, GOLD, INK, 52)
    if w == "pele":
        if row["b"] > 0:
            return ("O SUOR SECA MAIS RÁPIDO", None, TEAL, CREAM, 50)
        return ("UM COBERTOR DE AR QUENTE", None, RED, CREAM, 48) if row["a"] < 2.4 else ("O VENTO LEVA EMBORA", None, TEAL, CREAM, 54)
    return ("A CADEIRA NÃO SENTE NADA", None, CREAM, INK, 48) if row["a"] < 3.3 else ("SAIU? DESLIGA!", None, GOLD, INK, 60)


EP = dict(
    end=END, title=("O VENTILADOR", "ESFRIA O AR?"), counter=counter, fstop=4.0,
    shots=[(0, "sala", (0, 0, 1.14), 4.1, -4, 7), (T_GUESS, "sala", (0, 0, 1.12), 3.9, 4, 7), (T_TERM, "sala", (0, 0, 1.12), 3.9, 2, 7), (T_TERM, "teste", (0, 0, 1.24), 4.3, -4, 6, "cut"), (T_PELE, "teste", (0, 0, 1.22), 4.1, 3, 6), (T_PELE, "pele", (0, 0, 1.18), 4.1, -3, 5, "cut"), (T_SUOR, "pele", (0, 0, 1.16), 3.9, 1, 5), (T_VAZIO, "pele", (0, 0, 1.16), 3.8, 3, 5),
           (T_VAZIO, "vazio", (0, 0, 1.08), 4.1, -4, 8, "cut"), (T_ASK, "vazio", (0, 0, 1.06), 3.9, 3, 8), (T_ASK, "sala", (0, 0, 1.12), 4.0, 4, 7, "cut"), (T_CARD - 0.1, "sala", (0, 0, 1.12), 3.9, -3, 7), (T_CARD + 1.2, "sala", (0, 0, 0.75), 7.2, -3, 7)],
    caps=[(0.0, "DIA DE CALOR"), (1.6, "LIGA O VENTILADOR!", GOLD, INK), (T_GUESS, "MAS ELE ESFRIA O QUÊ?"), (T_TERM, "OLHA O TERMÔMETRO"), (T_TERM + 3.4, "O AR CONTINUA QUENTE", RED, CREAM), (T_PELE, "PERTO DA PELE"), (T_PELE + 2.8, "ELE ESFRIA VOCÊ!", GOLD, INK), (T_SUOR, "E TEM O SUOR"), (T_SUOR + 2.6, "SECANDO, ELE LEVA CALOR", TEAL, CREAM),
          (T_VAZIO, "SEM NINGUÉM NA SALA…"), (T_VAZIO + 3.3, "É SÓ GASTO DE LUZ", TEAL, CREAM), (T_ASK, "DORME DE VENTILADOR LIGADO?")],
    tags=[(T_PELE + 0.6, T_PELE + 2.4, "w", "AR QUENTE", RED, CREAM, -40, 28), (T_SUOR + 0.6, T_SUOR + 2.6, "s", "SUOR", TEAL, CREAM, -10, 28)],
    card=(T_CARD, [(RED, "O AR NÃO ESFRIA", "o motor até esquenta um pouco"), (TEAL, "ELE ESFRIA VOCÊ", "leva o ar quente e seca o suor"), (GOLD, "SAIU? DESLIGA", "a sala vazia não ganha nada")], "PRÓXIMO: COMO O VAGA-LUME ACENDE?"),
    cues=[(0.2, "drip.wav", 0.2), (1.3, "clink.wav", 0.3), (1.5, "wind_mighty.wav", 0.12), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_TERM, "wind_mighty.wav", 0.10), (T_TERM + 1.6, "ding.wav", 0.3), (T_TERM + 3.4, "slide-down.wav", 0.2), (T_PELE + 2.2, "wind_mighty.wav", 0.14), (T_PELE + 2.8, "power-up.wav", 0.3),
          (T_SUOR + 0.3, "drip.wav", 0.3), (T_SUOR + 2.6, "sparkle.wav", 0.25), (T_VAZIO + 3.2, "clonk.wav", 0.35), (T_VAZIO + 3.6, "slide-down.wav", 0.2), (T_ASK, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

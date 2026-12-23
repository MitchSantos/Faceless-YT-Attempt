"""CuboLab EP84: "Por que o pássaro não toma choque?" (both feet at the same voltage). Facts and sources: docs/explainer/SLATE4.md."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, blob, box, copy, cyl, empty, join, lathe, lerp, mat, pop, prism, put, ramp, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_PE, T_RAMP, T_ROLL, T_TWO, T_TOUCH, T_CHAO, T_LONGE, T_CARD = 5.0, 11.0, 14.6, 18.0, 21.2, 26.0, 30.4, 36.8
BOLT = [(-0.06, 0.50), (0.20, 0.50), (0.06, 0.10), (0.24, 0.10), (-0.14, -0.52), (0.0, -0.06), (-0.20, -0.06)]


class Bird:
    """A round clay bird. The origin is between its feet, on the wire; it looks at us."""

    def __init__(self, M, col, belly, s=1.0, stance=0.075):
        self.k, self.st = s, stance
        self.root = empty("bird")
        self.b = empty("birdb", parent=self.root)
        beak = mat("beak", (0.98, 0.62, 0.16), 0.4)
        for o in (blob("bb", (0, 0.03, 0.29), (0.205, 0.225, 0.215), col, 36), blob("bl", (0, -0.075, 0.255), (0.155, 0.135, 0.165), belly, 28), box("tl", (0, 0.32, 0.20), (0.15, 0.30, 0.045), col, 0.02)):
            o.parent = self.b
        self.h = empty("birdh", (0, -0.03, 0.53), self.b)
        for o in (ball("bh", (0, 0, 0), 0.158, col, 32), lathe("bk", [(0.0, 0.0), (0.050, 0.0), (0.030, 0.06), (0.001, 0.115)], beak, seg=20), blob("tu", (0, 0.02, 0.155), (0.028, 0.05, 0.05), col, 14)):
            o.parent = self.h
            if o.name.startswith("bk"):
                o.location, o.rotation_euler = (0, -0.135, -0.015), (PI / 2, 0, 0)
        self.eye = []
        for q in (-1, 1):
            e = join("be", [blob("e", (0, 0, 0), (0.030, 0.016, 0.040), M["eye"], 18), ball("g", (-0.009, -0.014, 0.014), 0.010, M["white"], 10)], (q * 0.074, -0.140, 0.035))
            e.parent = self.h
            self.eye.append(e)
        self.w = []
        for q in (-1, 1):
            w = empty("bw", (q * 0.175, 0.03, 0.40), self.b)
            for o in (blob("wa", (0, 0.03, -0.13), (0.042, 0.135, 0.165), col, 24), blob("wb", (0, 0.10, -0.24), (0.030, 0.085, 0.110), belly, 18)):
                o.parent = w
            self.w.append(w)
        self.f = []
        for q in (-1, 1):
            f = join("bf", [tube("lg", [(0, 0, 0.12), (0, 0, 0.0)], 0.014, beak), *[tube("to", [(d, -0.005, 0.012), (d * 1.6, -0.040, 0.006), (d * 1.7, -0.050, -0.020)], 0.013, beak) for d in (-0.022, 0, 0.022)]], (q * stance, 0, 0))
            f.parent = self.root
            self.f.append(f)

    def set(self, loc, rz=0.0, s=1.0, fly=0.0, wing=(0.0, 0.0), look=(0.0, 0.0), eyes=1.0, squash=1.0, long=1.0, t=None, tuck=0.0):
        put(self.root, loc, (0, 0, rz), self.k * s)
        if t is not None:
            q = (t + self.st * 31 + self.k) % 2.9
            eyes *= 1 - max(0.0, 1 - abs(q - 0.1) / 0.07)
        self.b.scale = (1 / math.sqrt(squash), 1 / math.sqrt(squash), squash)
        self.h.rotation_euler = (-look[1], 0, look[0])
        for e in self.eye:
            e.scale = (1, 1, max(0.1, eyes))
        for i, q in enumerate((-1, 1)):
            self.w[i].rotation_euler = (0, -q * (wing[i] + fly), 0)
            self.w[i].scale = (1, 1, long)
        for f in self.f:
            f.rotation_euler = (tuck, 0, 0)
        return self


def build(st):
    M = st.M
    O = {}
    wire, wood, porc = mat("wire", (0.13, 0.13, 0.16), 0.5), mat("pole", (0.50, 0.36, 0.25)), mat("porc", (0.62, 0.30, 0.20), 0.25)
    cols = [(mat("br%d" % i, a), mat("bs%d" % i, b)) for i, (a, b) in enumerate((((0.30, 0.52, 0.80), (0.86, 0.90, 0.92)), ((0.86, 0.36, 0.26), (0.98, 0.84, 0.70)), ((0.96, 0.74, 0.22), (1.0, 0.94, 0.76)), ((0.40, 0.62, 0.36), (0.88, 0.94, 0.78))))]
    spark = mat("spark", (1.0, 0.86, 0.22), emit=(1.0, 0.78, 0.15), strength=1.2, clay=0)

    def post(x, h, zs, y=0.55):
        o = [cyl("po", (x, y, h / 2), 0.10, h, wood)]
        for z in zs:
            o += [box("ca", (x, y / 2 + 0.05, z - 0.16), (0.12, y + 0.16, 0.10), wood, 0.02), lathe("in", [(0.0, 0), (0.07, 0), (0.05, 0.04), (0.08, 0.05), (0.05, 0.09), (0.03, 0.13)], porc, (x, 0, z - 0.12), 20)]
        return o
    # ---- the street
    st.set("rua", 5.8, 5.0, (0.48, 0.62, 0.36), (0.46, 0.70, 0.86))
    post(-1.62, 3.1, [2.42])
    tube("wi", [(-9, 0, 2.42), (9, 0, 2.42)], 0.032, wire)
    O["row"] = [(Bird(M, *cols[c], s=q), x) for c, x, q in ((0, -0.86, 1.12), (1, -0.22, 1.0), (2, 0.40, 1.18), (3, 1.02, 1.0))]
    O["you"] = Boneco(M, you=True, s=1.15)
    for x, c, r in ((-1.25, (0.90, 0.80, 0.62), (0.72, 0.32, 0.24)), (1.55, (0.74, 0.82, 0.80), (0.42, 0.34, 0.46))):
        box("ho", (x, 1.65, 0.45), (1.15, 0.9, 0.90), mat("ho%d" % (x > 0), c), 0.04)
        prism("ro", [(-0.70, 0), (0.70, 0), (0, 0.50)], 1.05, mat("ro%d" % (x > 0), r), (x, 1.65, 0.90), 0.03)
        box("wd", (x - 0.25, 1.19, 0.50), (0.26, 0.03, 0.28), mat("win", (0.98, 0.88, 0.56)), 0.02)
        box("dr", (x + 0.24, 1.19, 0.30), (0.25, 0.03, 0.56), mat("ro%d" % (x > 0), r), 0.02)
    O["bolt"] = [prism("bo", BOLT, 0.07, spark, bevel=0.012) for _ in range(5)]
    # ---- the feet, big
    st.set("pe", 5.8, 4.4, (0.48, 0.62, 0.36), (0.98, 0.80, 0.48))
    tube("wi", [(-9, 0, 1.28), (9, 0, 1.28)], 0.075, wire)
    O["big"] = Bird(M, *cols[0], s=2.75, stance=0.155)
    O["run"] = [prism("bo", BOLT, 0.10, spark, bevel=0.012) for _ in range(9)]
    # ---- the plank: a ball only rolls when one end is lower
    st.set("rampa", 5.8, 4.4, (0.80, 0.70, 0.54), (0.36, 0.52, 0.66))
    O["plank"] = join("plank", [box("pk", (0, 0, 0), (2.7, 0.62, 0.09), mat("pk", (0.86, 0.66, 0.42)), 0.02), *[box("pr", (0, y, 0.09), (2.7, 0.05, 0.10), mat("pk", (0.86, 0.66, 0.42)), 0.01) for y in (-0.29, 0.29)]])
    O["col"] = [box("cl", (x, 0, 0), (0.34, 0.50, 1.0), M["white"], 0.04) for x in (-1.18, 1.18)]
    O["ball"] = ball("ba", (0, 0, 0), 0.21, spark, 32)
    O["fbird"] = Bird(M, *cols[0], s=1.15, stance=0.14)
    # ---- two wires
    st.set("dois", 5.8, 4.4, (0.48, 0.62, 0.36), (0.56, 0.50, 0.74))
    post(-1.62, 3.7, [1.28, 3.02])
    for z, r in ((1.28, 0.045), (3.02, 0.045)):
        tube("wi", [(-9, 0, z), (9, 0, z)], r, wire)
    O["b2"] = Bird(M, *cols[1], s=2.0, stance=0.10)
    O["zap"] = [prism("bo", BOLT, 0.10, spark, bevel=0.012) for _ in range(4)]
    O["arc"] = tube("arc", [(0, 0, 0)] * 9, 0.050, spark)
    O["drop"] = [blob("sw", (0, 0, 0), (0.035, 0.035, 0.055), mat("sweat", (0.55, 0.82, 0.98), 0.2), 12) for _ in range(4)]
    # ---- you on the ground
    st.set("chao", 5.8, 4.6, (0.48, 0.62, 0.36), (0.94, 0.62, 0.40))
    post(-1.60, 3.5, [3.05])
    tube("wi", [(-9, 0, 3.05), (9, 0, 3.05)], 0.036, wire)
    O["kite"] = join("kite", [prism("k1", [(0, 0.42), (0.34, 0), (0, 0)], 0.03, mat("k1", (0.90, 0.30, 0.24)), bevel=0.004), prism("k2", [(0, 0.42), (0, 0), (-0.34, 0)], 0.03, mat("k2", (0.98, 0.80, 0.26)), bevel=0.004), prism("k3", [(0.34, 0), (0, -0.50), (0, 0)], 0.03, mat("k2", (0.98, 0.80, 0.26)), bevel=0.004), prism("k4", [(-0.34, 0), (0, 0), (0, -0.50)], 0.03, mat("k1", (0.90, 0.30, 0.24)), bevel=0.004)])
    O["tail"] = tube("tail", [(0, 0, 0)] * 14, 0.016, M["white"])
    O["you2"] = Boneco(M, you=True, s=1.45)
    O["b3"] = Bird(M, *cols[2], s=1.15)
    O["sign"] = join("sign", [box("s1", (0, 0, 0.45), (0.06, 0.05, 0.90), wood, 0.01), prism("s2", [(-0.42, 0), (0.42, 0), (0, 0.74)], 0.05, mat("sg", (0.98, 0.78, 0.14)), (0, -0.03, 0.78), 0.03), prism("s3", [(x * 0.42, z * 0.42) for x, z in BOLT], 0.03, M["dark"], (0, -0.07, 1.02), 0.004)])
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "rua":
        for i, (b, x) in enumerate(O["row"]):
            b.set((x, 0, 2.45), 0.25 * S(i * 2.1), look=(0.7 * S(t * 1.1 + i * 1.9) * (S(t * 0.9 + i) > -0.2), 0.0), squash=1 + 0.03 * S(t * 3 + i), t=t + i, wing=(0.12 * abs(S(t * 9)) * (i == int(t * 1.4) % 4),) * 2)
        O["you"].set((0.10, -0.85, 0.03), 0.0, armL=(0.2, 0.2), armR=(1.2 + 0.1 * S(t * 4), 0.1) if t > 2.2 else (0.2, 0.2), look=(0.2 * S(t * 1.3), 0.34), mouth="o", brow=1.0, t=t)
        for i, o in enumerate(O["bolt"]):
            u = (t * 0.32 + i / 5) % 1.0
            put(o, (lerp(-2.6, 2.6, u), -0.09, 2.42), (0, 0.9, 0), 0.34)
        return {"pts": {"w": (0.12, -0.2, 2.10)}}
    if w == "pe":
        a = t - T_PE
        O["big"].set((0, 0, 1.35), 0.0, look=(0.28 * S(t * 1.5), -0.30 if a > 1.6 else 0.0), squash=1 + 0.012 * S(t * 3), t=t)
        for i, o in enumerate(O["run"]):
            u = (t * 0.30 + i / 9) % 1.0
            put(o, (lerp(-3.0, 3.0, u), -0.13, 1.28), (0, 0.9 + 0.06 * S(t * 12 + i), 0), 0.50)
        g = 0.155 * 2.75
        return {"pts": {"l": (-g - 0.42, -0.2, 0.96), "r": (g + 0.42, -0.2, 0.96), "b": (0, -0.75, 2.15)}}
    if w == "rampa":
        a = t - T_RAMP
        d = smooth((t - T_ROLL) / 0.55)
        h0, h1 = 1.42, lerp(1.42, 0.62, d)
        for o, h in zip(O["col"], (h0, h1)):
            o.scale.z, o.location.z = h, h / 2 + 0.02
        ang = math.atan2(h0 - h1, 2.36)
        zc = (h0 + h1) / 2 + 0.07
        put(O["plank"], (0, 0, zc), (0, ang, 0))
        q = min(1.0, max(0.0, (t - T_ROLL - 0.25)) / 0.85)
        s = lerp(-0.92, 1.05, q * q)
        x = s * C(ang) + 0.25 * S(ang)
        fall = max(0.0, t - T_ROLL - 1.1)
        z = zc - s * S(ang) + 0.25 * C(ang)
        if fall > 0:                                            # it drops off the end and rolls on
            x += 1.5 * fall
            z = max(0.24, z - 4.9 * fall * fall)
        put(O["ball"], (x, 0, z), (0, (s + 0.92) / 0.21 + 3 * fall, 0))
        O["fbird"].set((0, -0.95, 0.03), 0.0, look=(-0.4 if a < 3.6 else 0.45, 0.25), eyes=1.0 if a < 3.7 else 1.3, t=t, wing=(1.2 * abs(S(t * 9)) * (a > 3.8),) * 2)
        return {"pts": {"a": (-1.18, -0.4, h0 + 0.52), "b": (1.18, -0.4, h1 + 0.52)}, "d": d}
    if w == "dois":
        a = t - T_TOUCH
        up = smooth((t - T_TWO - 0.8) / 1.6)
        go = max(0.0, a)
        x, z = 0.35 + 1.5 * go * go * 0.9, 1.325 + 3.0 * go
        near = up * (go <= 0)
        shake = 0.012 * S(t * 60) * (a > -0.9) * (go <= 0)
        O["b2"].set((x + shake, -0.10 * min(1, go * 4) - 0.6 * go, z), -0.35 * smooth(go * 3), wing=(2.45 * up, 0.15) if go <= 0 else (1.4 + 1.0 * S(t * 26),) * 2, look=(-0.5 * up, 0.35 * up) if go <= 0 else (0.0, 0.0), eyes=1.0 + 0.35 * smooth((a + 1.0) / 0.2), long=1.12 if go <= 0 else 1.35, t=t if a < -1.2 else None, tuck=0.9 * min(1, go * 5), s=1.0 if go < 2.0 else 0.0)
        if go >= 2.0:                                           # back again, on one wire only, wings shut
            d = smooth((go - 2.0) / 0.9)
            O["b2"].set((lerp(1.9, 0.20, d), -0.5 * (1 - d), lerp(3.9, 1.325, d)), -0.25 * (1 - d), wing=(lerp(1.4 + 1.0 * S(t * 26), 0.0, smooth((go - 2.8) / 0.2)),) * 2, look=(0.45 * S(go * 2.6) * d, 0.0), long=lerp(1.35, 1.0, d), t=t, tuck=0.9 * (1 - d), squash=1 - 0.10 * math.exp(-6 * max(0.0, go - 2.9)) * (go > 2.9))
        for i, o in enumerate(O["drop"]):
            u = (t * 1.5 + i / 4) % 1.0
            put(o, (x + (-1) ** i * (0.38 + 0.25 * u), -0.3, z + 1.25 + 0.1 * i + 0.3 * u), (0, (-1) ** i * -0.7, 0), 1.6 * S(PI * u) if -1.1 < a < 0 else 0.0)
        on = 0.35 < go < 0.62 or 0.80 < go < 0.98 or 1.2 < go < 1.55
        k = int(t * 24)
        O["arc"].data.splines[0].points.foreach_set("co", [c for i in range(9) for c in (0.10 + (0.16 * S(i * 2.7 + k * 1.9) if 0 < i < 8 else 0), -0.02, 1.30 + 1.70 * i / 8, 1.0)])
        O["arc"].data.update_tag()
        show(O["arc"], on)
        for i, o in enumerate(O["zap"]):
            put(o, (lerp(-1.1, 1.5, ((t * 0.35 + i / 4) % 1.0)), -0.10, (1.28, 3.02)[i % 2]), (0, 0.9, 0), 0.42)
        return {"pts": {"u": (0.95, -0.2, 3.22), "d": (0.95 if go <= 0 else 0.95, -0.2, 0.92), "z": (0.75, -0.3, 2.2)}, "a": a}
    if w == "chao":
        a = t - T_CHAO
        b = t - T_LONGE
        back = smooth(b / 0.9)
        x = lerp(-0.05, 0.92, back)
        O["you2"].set((x, -0.55, 0.03), lerp(-0.25, 0.30, back), armL=(0.25, 0.15) if b < 0 else (2.0, -0.05) if b > 1.0 else (0.6, 0.3), armR=(lerp(0.2, 2.0, smooth((a - 0.6) / 0.6)), 0.05) if b < 0 else (2.0, -0.05) if b > 1.0 else (0.6, 0.3), look=(-0.35 * (b < 0), 0.30 * (b < 0.4)) if b < 1.0 else (0.32 * S(t * 5) * (b < 2.6), 0.0), mouth="o" if b < 0 else "flat" if b < 2.6 else "smile", brow=1.0 if b < 0 else 0.0, t=t, walk=None if not 0 < back < 1 else 1.3 * back)
        kx, kz = -0.55 + 0.03 * S(t * 2.1), 2.72
        put(O["kite"], (kx, -0.10, kz), (0, 0.35 + 0.10 * S(t * 1.7), 0), 1.0)
        for i, p in enumerate(O["tail"].data.splines[0].points):
            u = i / 13
            p.co = (kx - 0.15 + 0.10 * S(u * 9 - t * 3) * u - 0.10 * u, -0.10, kz - 0.46 - 0.85 * u, 1.0)
        O["b3"].set((1.05, 0, 3.085), -0.1, look=(-0.5 * (a > 1), -0.35 * (a > 1)), t=t)
        put(O["sign"], (-0.62, -0.35, 0.03), (0, 0, 0.05), pop(b, 0.7, 0.35))
        return {"pts": {"w": (0.30, -0.1, 3.36), "g": (x, -0.7, 0.10), "f": (x - 0.02, -0.85, 0.02)}, "b": b}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "rua":
        return ("CHOQUE NO PÁSSARO: 0", None) if t > 1.8 else ("ALTA TENSÃO", None, RED, CREAM)
    if w == "pe":
        return ("DIFERENÇA: 0 VOLT", "ENTRE UM PÉ E O OUTRO", TEAL, CREAM, 56) if t > T_PE + 2.4 else ("13.800 V  X  13.800 V", None, CREAM, INK, 54)
    if w == "rampa":
        return ("DIFERENÇA: 0 VOLT", None, TEAL, CREAM, 56) if row["d"] < 0.5 else ("DIFERENÇA: 13.800 V", None, RED, CREAM, 56)
    if w == "dois":
        return ("PERIGO!", None, RED, CREAM) if row["a"] < 0 else ("UFA! ESCAPOU", None, GOLD, INK) if row["a"] < 2.9 else ("UM FIO SÓ: 0 VOLT", "DE DIFERENÇA", TEAL, CREAM, 56)
    return ("DIFERENÇA: 13.800 V", "DO FIO ATÉ O CHÃO", RED, CREAM, 56) if row["b"] < 0 else ("FIQUE LONGE DO FIO", None, RED, CREAM, 56)


EP = dict(
    end=END, title=("POR QUE O PÁSSARO", "NÃO TOMA CHOQUE?"), counter=counter, fstop=3.2,
    shots=[(0, "rua", (0.12, 0, 2.02), 5.1, -5, 4), (T_PE, "rua", (0.12, 0, 2.02), 4.9, 4, 4), (T_PE, "pe", (0, 0, 2.08), 5.9, -4, 4, "cut"), (T_RAMP, "pe", (0, 0, 2.05), 5.6, 4, 4), (T_RAMP, "rampa", (0, 0, 1.45), 5.6, -4, 7, "cut"), (T_TWO, "rampa", (0, 0, 1.40), 5.4, 4, 7),
           (T_TWO, "dois", (0.05, 0, 2.10), 5.6, -4, 3, "cut"), (T_TOUCH, "dois", (0.05, 0, 2.10), 5.2, 2, 3), (T_CHAO, "dois", (0.05, 0, 2.15), 5.8, 4, 3), (T_CHAO, "chao", (0.0, 0, 2.20), 6.5, -4, 4, "cut"), (T_CARD - 0.1, "chao", (0.0, 0, 2.18), 6.3, 4, 4), (T_CARD + 1.2, "chao", (0.0, 0, 1.10), 8.6, 4, 4)],
    caps=[(0.0, "ESSE FIO TEM 13.800 VOLTS"), (1.8, "E ELES NEM LIGAM. POR QUÊ?", GOLD, INK), (T_PE, "OLHE OS DOIS PÉS"), (T_PE + 2.4, "OS DOIS NA MESMA TENSÃO", TEAL, CREAM), (T_RAMP, "A CORRENTE É COMO UMA BOLA"), (T_RAMP + 1.8, "SEM DESNÍVEL, ELA NÃO ANDA"), (T_ROLL, "COM DESNÍVEL, ELA CORRE", RED, CREAM), (T_TWO, "E SE ELE TOCAR EM OUTRO FIO?"), (T_TOUCH - 0.9, "AÍ TEM DESNÍVEL…", RED, CREAM), (T_TOUCH + 0.35, "E A CORRENTE CORRE", RED, CREAM), (T_TOUCH + 2.4, "SAIU BEM NA HORA", GOLD, INK),
          (T_CHAO, "E VOCÊ, COM O PÉ NO CHÃO?"), (T_CHAO + 2.2, "O CHÃO É O SEU SEGUNDO FIO", RED, CREAM), (T_LONGE, "PIPA NO FIO? DEIXA LÁ", GOLD, INK), (T_LONGE + 2.8, "QUEM VOCÊ PRECISA AVISAR?")],
    tags=[(0.4, T_PE, "w", "13.800 V", RED, CREAM, 0, 40), (T_PE + 0.8, T_RAMP, "l", "13.800 V", RED, CREAM, 0, 36), (T_PE + 1.4, T_RAMP, "r", "13.800 V", RED, CREAM, 0, 36), (T_RAMP + 0.4, T_TWO, "a", "PÉ 1", GOLD, INK, 0, 40), (T_RAMP + 0.7, T_ROLL, "b", "PÉ 2", GOLD, INK, 0, 40), (T_ROLL, T_TWO, "b", "OUTRO FIO", RED, CREAM, 0, 36), (T_TWO + 0.4, T_CHAO, "u", "OUTRA TENSÃO", RED, CREAM, 0, 34),
          (T_CHAO + 0.4, T_CARD, "w", "13.800 V", RED, CREAM, 0, 36), (T_CHAO + 2.2, T_LONGE, "f", "CHÃO: 0 V", TEAL, CREAM, 0, 36)],
    card=(T_CARD, [(TEAL, "MESMO FIO: 0 DE DIFERENÇA", "quase nada passa pelo pássaro"), (RED, "DOIS FIOS: A CORRENTE CORRE", "de um para o outro, através dele"), (GOLD, "VOCÊ TEM O PÉ NO CHÃO", "então fique sempre longe do fio")], "PRÓXIMO: O MARTELO NÃO QUEBRA ESSE VIDRO"),
    cues=[(0.1, "power-up.wav", 0.25), (1.8, "ding.wav", 0.4), (T_PE, "puff.wav", 0.35), (T_PE + 0.8, "clonk.wav", 0.35), (T_PE + 1.4, "clonk.wav", 0.35), (T_PE + 2.4, "ding.wav", 0.45), (T_RAMP, "puff.wav", 0.3), (T_RAMP + 1.8, "clink.wav", 0.35), (T_ROLL, "slide-down.wav", 0.4), (T_ROLL + 1.45, "boing.wav", 0.4), (T_TWO, "puff.wav", 0.3), (T_TWO + 0.9, "zip-up.wav", 0.35), (T_TOUCH - 0.9, "squeak.wav", 0.45), (T_TOUCH, "puff.wav", 0.5), (T_TOUCH + 0.35, "zip-up.wav", 0.55), (T_TOUCH + 0.8, "zip-up.wav", 0.4), (T_TOUCH + 1.2, "clonk_big.wav", 0.4), (T_TOUCH + 2.4, "ding.wav", 0.4), (T_CHAO, "puff.wav", 0.3), (T_CHAO + 2.2, "clonk.wav", 0.5), (T_LONGE + 0.7, "boing.wav", 0.4), (T_LONGE + 2.8, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

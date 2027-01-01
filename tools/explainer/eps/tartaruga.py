"""CuboLab EP152: "E se a tartaruga tirasse o casco?" (the shell is its ribs). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_XRAY, T_YOU, T_FEEL, T_THREE, T_ASK, T_CARD = 4.2, 7.8, 14.0, 20.0, 25.6, 32.4, 36.8


def on_dome(x, y, a, b, c, z0):
    """Point and turn on the shell (half an ellipsoid) above (x, y)."""
    z = c * math.sqrt(max(0.0, 1 - (x / a) ** 2 - (y / b) ** 2))
    n = V((x / a ** 2, y / b ** 2, z / c ** 2)).normalized()
    return T((x, y, z0 + z)) @ V((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4()


class Turtle:
    """A clay tortoise that looks to -y. flip=True gives it flippers for the sea."""

    def __init__(self, M, shell, plate, skin, n="", c=0.40, flip=False, neck=1.0):
        a, b_, k = mat("tsh" + n, shell, 0.55), mat("tpl" + n, plate, 0.6), mat("tsk" + n, skin, 0.7)
        self.flip, self.nk = flip, neck
        self.root = empty("turt")
        self.shell = empty("tshell", parent=self.root)
        A, B_ = 0.44, 0.56
        q = [lathe("s0", [(0.0, 0.0), (0.93, 0.0), (1.03, 0.05), (1.0, 0.10)] + [(math.cos(PI / 2 * j / 14), 0.10 + c * math.sin(PI / 2 * j / 14)) for j in range(1, 15)], a, (0, 0, 0), 48)]
        q[0].scale = (A, B_, 1)
        for x, y, r in ((0, 0, 0.15), (0, 0.27, 0.12), (0, -0.27, 0.12), (0.225, 0.13, 0.115), (-0.225, 0.13, 0.115), (0.225, -0.14, 0.115), (-0.225, -0.14, 0.115)):
            o = blob("s1", (0, 0, 0), (r, r, 0.022), b_, 20)
            o.matrix_basis = on_dome(x, y, A, B_, c, 0.10)
            q.append(o)
        for o in q:
            o.parent = self.shell
        blob("s2", (0, 0, 0.0), (0.38, 0.50, 0.08), mat("tbe" + n, (0.94, 0.84, 0.58), 0.7), 26).parent = self.root
        self.head = empty("thd", parent=self.root)
        for o in [blob("h0", (0, -0.05, 0), (0.115, 0.135, 0.105), k, 24)] + [ball("h1", (s * 0.085, -0.10, 0.045), 0.030, M["white"], 16) for s in (-1, 1)] + [ball("h2", (s * 0.098, -0.120, 0.048), 0.017, M["eye"], 12) for s in (-1, 1)] + [tube("h3", [(-0.075, -0.145, -0.025), (0, -0.188, -0.045), (0.075, -0.145, -0.025)], 0.008, M["eye"])]:
            o.parent = self.head
        self.neck = tube("nk", [(0, 0, 0)] * 9, 0.075, k)
        self.neck.parent = self.root
        self.leg = []
        for i, (sx, y) in enumerate(((-1, -0.34), (1, -0.34), (-1, 0.34), (1, 0.34))):
            g = empty("tl", (sx * 0.34, y, 0.0), self.root)
            if flip:
                o = blob("l0", (sx * (0.24 if i < 2 else 0.12), -0.02, -0.01), (0.30 if i < 2 else 0.16, 0.11, 0.030), k, 24)
                o.rotation_euler = (0, 0, sx * (0.55 if i < 2 else -0.5))
            else:
                o = join("l1", [blob("l2", (0, 0, -0.10), (0.105, 0.115, 0.17), k, 20), blob("l3", (0, -0.03, -0.22), (0.110, 0.130, 0.050), k, 20)])
            o.parent = g
            self.leg.append(g)
        t = tube("tt", [(0, 0.48, 0.0), (0, 0.58, -0.04), (0, 0.66, -0.10)], 0.04, k, taper=[1.2, 0.8, 0.3])
        t.parent = self.root

    def set(self, loc, face=0.0, s=1.0, walk=None, out=1.0, t=0.0, kick=0.0, nod=0.0, look=0.0, h=0.25, lift=None):
        z = 0.06 if self.flip else h
        self.root.matrix_basis = (lift if lift is not None else T(V(loc) + V((0, 0, z * s))) @ R(face, 4, "Z")) @ cena.Matrix.Scale(s, 4)
        for i, g in enumerate(self.leg):
            ph = (walk or 0.0) * 9 + (PI if i in (0, 3) else 0)
            a = 0.30 * math.sin(ph) if walk is not None else 0.0
            a += kick * 0.75 * math.sin(t * 13 + i * 1.7)
            g.rotation_euler = ((0, 0.35 * math.sin(t * 2.4) * (1 if i % 2 else -1), 0) if self.flip else (a, 0, 0))
            k = 0.35 + 0.65 * out
            g.scale = (k, k, k)
        p = V((0.20 * look, -0.50 - 0.16 * out * self.nk, 0.06 + 0.16 * out * self.nk))
        self.head.matrix_basis = T(p) @ R(look, 4, "Z") @ R(nod, 4, "X")
        retube(self.neck, [tuple(v) for v in bez([V((0, -0.30, 0.03)), V((0.06 * look, -0.46, 0.04)), p + V((0, 0.05, -0.02))], 8)])
        return self


JAB = ((0.46, 0.30, 0.18), (0.92, 0.70, 0.28), (0.42, 0.40, 0.34))


def build(st):
    M = st.M
    O = {}
    # ---- the garden
    st.set("jardim", 5.8, 4.6, (0.52, 0.72, 0.38), (0.62, 0.82, 0.92))
    for i in range(16):
        r = random.Random(i + 3)
        tube("gr", [(x := r.uniform(-2.5, 2.5), y := r.choice((r.uniform(1.0, 2.0), r.uniform(-2.0, -1.5))), 0.02), (x + 0.03, y, 0.14), (x + 0.09, y, 0.24)], 0.022, mat("grass", (0.36, 0.62, 0.28), 0.8), taper=[1, 0.8, 0.3])
    O["tu"] = Turtle(M, *JAB, n="j")
    O["you"] = Boneco(M, you=True, s=1.0)
    O["leaf"] = join("lt", [blob("l", (0, 0, 0), (0.16, 0.05, 0.12), mat("lett", (0.52, 0.80, 0.34), 0.7), 20), blob("l", (0.07, 0.01, 0.05), (0.11, 0.05, 0.10), mat("lett", (0.52, 0.80, 0.34), 0.7), 18)])
    O["exc"] = [text("!", (0, 0, 0), 0.40, mat("redx", (0.92, 0.16, 0.12), 0.4, emit=(1, 0.1, 0.05), strength=0.3)) for _ in range(2)]
    # ---- the x-ray
    st.set("raio", 5.8, 4.6, (0.30, 0.34, 0.42), (0.13, 0.18, 0.28))
    bone = mat("boneg", (0.95, 0.93, 0.84), 0.5, emit=(0.9, 0.95, 1.0), strength=0.18)
    O["xr"] = empty("xr")
    A, B_, C_ = 0.92, 1.12, 0.78                                 # looks to the left: long axis along x
    dome = lathe("dm", [(1.0 * math.cos(PI / 2 * j / 26), math.sin(PI / 2 * j / 26)) for j in range(27)], glass("shg", (0.98, 0.76, 0.34), 0.16), (0, 0, 0), 56)
    dome.scale = (B_ * 1.03, A * 1.03, C_ * 1.05)
    q = [dome]
    spine = []
    for k in range(15):
        a = lerp(0.30, PI - 0.30, k / 14)
        o = box("vt", (-B_ * 0.95 * math.cos(a), 0, C_ * 0.95 * math.sin(a)), (0.115, 0.13, 0.12), bone, 0.03)
        o.rotation_euler = (0, a - PI / 2, 0)
        spine.append(o)
    ribs = []
    for k in range(8):
        a = lerp(0.52, PI - 0.52, k / 7)
        x, zt = -B_ * 0.95 * math.cos(a), C_ * 0.95 * math.sin(a)
        for s in (-1, 1):
            ribs.append(tube("rb", [(x * (1 + 0.05 * u), s * A * 0.95 * math.sin(a) * math.sin(u * 1.35), zt * math.cos(u * 1.35)) for u in [j / 10 for j in range(11)]], 0.036, bone, taper=[1.3] * 4 + [1.0] * 5 + [0.8, 0.6]))
    sk = [tube("nc", [(-B_ * 0.90, 0, 0.24), (-1.18, 0, 0.16), (-1.34, 0, 0.30), (-1.44, 0, 0.44)], 0.045, bone), blob("skl", (-1.50, 0, 0.50), (0.17, 0.12, 0.12), bone, 24), ball("sky", (-1.55, -0.105, 0.53), 0.038, M["eye"], 14)]
    for x in (-0.62, 0.62):
        sk += [tube("lb", [(x, -0.42, 0.20), (x * 1.10, -0.60, 0.02), (x * 1.06, -0.62, -0.22)], 0.045, bone), blob("ft", (x * 1.06 - 0.05, -0.62, -0.25), (0.12, 0.06, 0.035), bone, 16)]
    pl = blob("pls", (0, 0, 0.0), (1.02, 0.80, 0.06), glass("plg", (0.98, 0.84, 0.52), 0.14), 40)
    for o in q + spine + ribs + sk + [pl]:
        o.parent = O["xr"]
    O["sp"], O["rb"] = spine, ribs
    O["ln"] = box("scan", (0, -1.15, 0.6), (0.03, 0.03, 2.2), mat("scan", (0.40, 0.95, 0.90), 0.4, emit=(0.2, 0.9, 0.85), strength=0.5), 0.005)
    # ---- you and she
    st.set("voce", 5.8, 4.6, (0.30, 0.34, 0.42), (0.13, 0.18, 0.28))
    O["me"] = Boneco(M, you=True, s=1.62)
    b = O["me"].body
    for k in range(4):
        z = 0.30 - 0.072 * k
        for s in (-1, 1):
            tube("mr", [(0, -0.122, z), (s * 0.07, -0.128, z + 0.012), (s * 0.125, -0.122, z - 0.012), (s * 0.145, -0.112, z - 0.035)], 0.0125, bone).parent = b
    tube("ms", [(0, -0.128, 0.335), (0, -0.130, 0.06)], 0.018, bone).parent = b
    O["t2"] = Turtle(M, *JAB, n="j")
    for k in range(5):
        y = -0.36 + 0.18 * k
        w = 0.415 * math.sqrt(max(0.0, 1 - (y / 0.56) ** 2))
        tube("tr", [tuple(on_dome(w * math.sin(u), y, 0.44, 0.56, 0.40, 0.112).translation) for u in [lerp(-1.32, 1.32, j / 16) for j in range(17)]], 0.019, bone).parent = O["t2"].shell
    tube("tsp", [tuple(on_dome(0, lerp(-0.50, 0.50, j / 16), 0.44, 0.56, 0.40, 0.114).translation) for j in range(17)], 0.026, bone).parent = O["t2"].shell
    # ---- she feels it
    st.set("carinho", 5.8, 4.6, (0.52, 0.72, 0.38), (0.96, 0.78, 0.54))
    O["t3"] = Turtle(M, *JAB, n="j")
    O["me3"] = Boneco(M, you=True, s=1.0)
    O["brush"] = join("br", [box("b0", (0, 0, 0.04), (0.30, 0.12, 0.06), mat("woodb", (0.72, 0.48, 0.28), 0.6), 0.02), box("b1", (0, 0, -0.02), (0.26, 0.10, 0.07), M["white"], 0.01)])
    O["hrt"] = [prism("hr", [(0, -0.10), (0.11, 0.02), (0.10, 0.09), (0.05, 0.11), (0, 0.06), (-0.05, 0.11), (-0.10, 0.09), (-0.11, 0.02)], 0.05, mat("hrtm", (0.92, 0.24, 0.32), 0.4, emit=(1, 0.1, 0.15), strength=0.25), (0, 0, 0), 0.012) for _ in range(4)]
    # ---- three names
    st.set("tres", 6.0, 4.6, (0.62, 0.74, 0.42), (0.60, 0.80, 0.90))
    cyl("pond", (0.0, -0.30, 0.035), 0.56, 0.03, mat("pondm", (0.36, 0.66, 0.70), 0.3), 48)
    box("sea", (0.0, -1.55, 0.045), (5.9, 1.4, 0.05), mat("seam", (0.20, 0.52, 0.68), 0.3), 0.02)
    tube("foam", [(-2.9 + 5.8 * k / 40, -0.86 + 0.04 * S0(k), 0.06) for k in range(41)], 0.030, M["white"])
    O["a"] = Turtle(M, *JAB, n="j")
    O["b"] = Turtle(M, (0.26, 0.36, 0.24), (0.38, 0.50, 0.32), (0.34, 0.46, 0.32), n="c", c=0.24, neck=1.9)
    O["c"] = Turtle(M, (0.24, 0.46, 0.40), (0.42, 0.66, 0.50), (0.46, 0.66, 0.56), n="m", c=0.27, flip=True)
    return O


Z_UP = 0.95


def ramp01(k):
    return max(0.0, min(1.0, k))


def S0(k):
    return math.sin(k * 0.9)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "jardim":
        y = t - T_ASK
        if y < 0:                                               # you pull: the whole animal comes along
            u = ramp01((t - 1.2) / 0.85) - (ramp01((t - 3.55) / 0.6) if t < T_GUESS + 0.2 else 1.0)
            u = max(0.0, u)
            up, over = smooth(u / 0.55), smooth((u - 0.40) / 0.60)      # first straight up in front of him, then back until it rests on his head
            z = Z_UP * up
            tr_ = 0.03 * S(t * 24) * (1 if 1.0 < t < 3.6 else 0) * (1 - up)
            O["tu"].set((lerp(0.06, -0.02, up) + tr_, -0.55 + 1.00 * over - 0.10 * S(PI * up), 0.03 + z), lerp(0.75, PI / 2, up), 1.12, kick=0.8 * smooth((z - 0.02) / 0.35), t=t, look=-0.5 * S(t * 3) if t > 1.2 else 0.0, walk=None)
            for i in (0, 2):                                    # the two legs in his hands keep still
                O["tu"].leg[i].rotation_euler = (O["tu"].leg[i].rotation_euler[0] * (1 - over), 0, 0)
            m = smooth((t - 0.30) / 0.75) * (1 - smooth((t - 4.05) / 0.60))      # he walks round behind it, and back when it did not work
            hold = m > 0.6
            go = 0.02 < m < 0.98
            aw = lerp(0.2, 1.05 + 2.05 * u, m)
            O["you"].set((lerp(-0.82, -0.02, m), lerp(0.10, 0.12, m), 0.03), 0.45 * (1 - m) + (1.1 if t < 2 else -1.5) * S(PI * m) * go, walk=t * 1.7 if go else None, armL=(lerp(1.9, 1.05 + 2.05 * u, m), lerp(0.4, 0.18 + 0.42 * u, m)), armR=(aw, lerp(0.1, 0.18 + 0.42 * u, m)), look=(0, -0.22), mouth="o" if z > 0.1 else "flat", brow=0.9 if z > 0.1 else -0.4, lean=0.10 * (1 - u) * m, t=t, arrow=not hold)
            for i, o in enumerate(O["exc"]):
                o.rotation_euler = (PI / 2, 0, 0.0)
                put(o, (-0.98 + 0.16 * i, -0.2, 1.62 + 0.03 * S(t * 12 + i)), None, 1.0 if z > 0.15 else 0.0)
            put(O["leaf"], None, None, 0.0)
        else:
            O["tu"].set((0.30, -0.55, 0.03), -0.35, 1.12, t=t, nod=0.18 * S(y * 6), out=1.0, look=-0.35)
            O["you"].set((-0.66, -0.42, 0.03), 0.55, armR=(1.2, 0.05), armL=(1.2, 0.05), look=(0.1, -0.28), mouth="smile" if S(y * 3) < 0.4 else "laugh", t=t, arrow=True)
            O["leaf"].matrix_basis = O["tu"].root.matrix_basis @ O["tu"].head.matrix_basis @ T((0.02, -0.235, -0.045)) @ R(0.12 * S(t * 4), 4, "Y") @ cena.Matrix.Scale(max(1e-4, 0.80 * pop(y, 0.2, 0.3)), 4)   # in its mouth
            for o in O["exc"]:
                put(o, None, None, 0.0)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "raio":
        a = t - T_XRAY
        O["xr"].matrix_basis = T((0.12, 0.10, 0.92)) @ R(0.05 * S(t * 1.3), 4, "Z") @ cena.Matrix.Scale(0.76, 4)
        for k, o in enumerate(O["sp"]):
            put(o, None, None, pop(a, 1.4 + 0.05 * k, 0.2))
        for k, o in enumerate(O["rb"]):
            show(o, a > 2.6 + 0.10 * (k // 2))
        put(O["ln"], (lerp(-1.3, 1.3, (a * 0.45) % 1), -0.9, 1.1), None, 1.0)
        return {"pts": {"s": (0.10, -0.6, 1.80), "r": (0.62, -0.9, 0.62)}, "a": a, "n": min(50, int(max(0.0, a - 1.4) * 20))}
    if w == "voce":
        a = t - T_YOU
        O["me"].set((-0.62, 0.05, 0.03), 0.0, armL=(0.1, 0.55), armR=(0.1, 0.55), look=(0.25 * S(t), -0.05), mouth="smile", t=t, arrow=False)
        O["t2"].set((0.68, -0.15, 0.03), -0.30, 1.05 * max(0.01, pop(a, 1.9, 0.35)), t=t, look=0.4 * S(t * 1.4), nod=0.08 * S(t * 2))
        return {"pts": {"a": (-0.62, -0.6, 0.02), "b": (0.68, -0.8, 1.10)}, "a": a}
    if w == "carinho":
        a = t - T_FEEL
        O["t3"].set((0.24, -0.45, 0.03), -0.45 + 0.05 * S(t * 6), 1.25, t=t, look=-0.4 + 0.2 * S(t * 2), nod=-0.15 + 0.10 * S(t * 6))
        x = 0.12 * S(t * 7)
        m = O["me3"].set((-0.80, 0.02, 0.03), 0.85, armR=(1.18, 0.0), armL=(1.10 + 0.10 * S(t * 7), 0.0), look=(0.0, -0.20), mouth="laugh", t=t, arrow=True)
        O["brush"].matrix_basis = T((0.10 + x, -0.42, 0.97)) @ R(0.15, 4, "Y") @ cena.Matrix.Scale(1.1, 4)
        for i, o in enumerate(O["hrt"]):
            u = (t * 0.45 + i * 0.25) % 1
            put(o, (0.55 + 0.16 * S(i * 2.1 + t), -0.75, 1.05 + 0.95 * u), None, 1.1 * S(PI * u))
        return {"pts": {}, "a": a}
    if w == "tres":
        a = t - T_THREE
        O["a"].set((-0.62, 0.62, 0.03), 0.35, 0.88 * max(0.01, pop(a, 0.1, 0.3)), walk=t * 0.35, t=t, nod=0.08 * S(t * 3))
        O["b"].set((0.06, -0.20, -0.10), -0.45, 0.80 * max(0.01, pop(a, 1.5, 0.3)), t=t, look=0.5 * S(t * 1.3))
        O["c"].set((0.52, -1.32, 0.05), -0.95, 0.92 * max(0.01, pop(a, 2.9, 0.3)), t=t, nod=0.06 * S(t * 2))
        return {"pts": {"a": (-0.62, 0.2, 1.02), "b": (0.10, -0.4, 0.78), "c": (0.50, -1.5, 0.66)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "jardim":
        if row["y"] > 0:
            return ("QUAL VOCÊ JÁ VIU?", None, GOLD, INK, 58)
        return ("PUXA…", None, CREAM, INK) if t < 1.6 else ("VEIO TUDO JUNTO!", None, RED, CREAM, 58) if row["g"] < 0 else (["É TIPO MOCHILA?", "IGUAL CARAMUJO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 58)
    if w == "raio":
        return ("RAIO X", None, CREAM, INK) if row["n"] < 1 else (f"{row['n']} OSSOS", "JUNTOS, VIRARAM O CASCO", GOLD, INK)
    if w == "voce":
        return ("SUA COSTELA: DENTRO", None, CREAM, INK, 54) if row["a"] < 1.9 else ("A DELA: É A CASA!", None, GOLD, INK, 58)
    if w == "carinho":
        return ("SENTE TUDO", None, RED, CREAM)
    a = row["a"]
    return ("JABUTI: TERRA", None, GOLD, INK, 60) if a < 1.5 else ("CÁGADO: RIO E LAGO", None, TEAL, CREAM, 54) if a < 2.9 else ("TARTARUGA: MAR", None, TEAL, CREAM, 58)


EP = dict(
    end=END, title=("E SE A TARTARUGA", "TIRASSE O CASCO?"), counter=counter, fstop=3.6,
    shots=[(0, "jardim", (0.0, 0, 1.10), 4.7, -4, 10), (T_GUESS, "jardim", (0.0, 0, 1.06), 4.4, 3, 10), (T_XRAY, "jardim", (0.0, 0, 0.98), 4.0, -3, 10), (T_XRAY, "raio", (0, 0, 1.30), 4.3, -10, 9, "cut"), (T_YOU, "raio", (0, 0, 1.28), 4.1, 10, 11), (T_YOU, "voce", (0.02, 0, 1.12), 4.6, -3, 9, "cut"), (T_FEEL, "voce", (0.02, 0, 1.12), 4.4, 3, 11), (T_FEEL, "carinho", (0, 0, 0.98), 4.3, -4, 9, "cut"), (T_THREE, "carinho", (0, 0, 0.98), 4.1, 3, 9),
           (T_THREE, "tres", (0, 0, 0.50), 4.4, -3, 27, "cut"), (T_ASK, "tres", (0, 0, 0.50), 4.2, 3, 28), (T_ASK, "jardim", (-0.05, 0, 1.00), 4.3, 4, 10, "cut"), (T_CARD - 0.1, "jardim", (-0.05, 0, 1.00), 4.2, -3, 10), (T_CARD + 1.2, "jardim", (0, 0, 0.60), 7.2, -3, 10)],
    caps=[(0.0, "BORA TIRAR O CASCO DELA?"), (1.7, "OPA. A TARTARUGA VEIO JUNTO", RED, CREAM), (T_GUESS, "POR QUE NÃO SAI?"), (T_XRAY, "OLHA POR DENTRO:"), (T_XRAY + 1.4, "A COLUNA É GRUDADA NO CASCO", GOLD, INK), (T_XRAY + 2.9, "AS COSTELAS TAMBÉM"), (T_XRAY + 4.4, "CERCA DE 50 OSSOS NUMA PEÇA SÓ", GOLD, INK), (T_YOU, "SUAS COSTELAS FICAM ESCONDIDAS"), (T_YOU + 1.9, "AS DELA CRESCERAM PRA FORA", GOLD, INK), (T_YOU + 4.0, "O CASCO É O CORPO DELA", TEAL, CREAM), (T_FEEL, "E ELE É VIVO"), (T_FEEL + 1.5, "SE QUEBRAR, DÓI E SANGRA", RED, CREAM), (T_FEEL + 3.4, "ENTÃO: SÓ CARINHO", GOLD, INK), (T_THREE, "AH, E NEM TODAS SÃO TARTARUGA:"), (T_THREE + 1.5, "NO BRASIL, SÃO TRÊS NOMES"), (T_THREE + 4.4, "AGORA VOCÊ JÁ PODE CORRIGIR O TIO", GOLD, INK), (T_ASK, "JABUTI, CÁGADO OU TARTARUGA?"), (T_ASK + 1.9, "QUAL VOCÊ JÁ VIU DE PERTO?", GOLD, INK)],
    tags=[(T_XRAY + 2.0, T_YOU, "s", "COLUNA", GOLD, INK, 0, 30), (T_XRAY + 3.4, T_YOU, "r", "COSTELAS", CREAM, INK, 0, 30), (T_THREE + 0.3, T_ASK, "a", "JABUTI", GOLD, INK, 0, 30), (T_THREE + 1.7, T_ASK, "b", "CÁGADO", CREAM, INK, 0, 30), (T_THREE + 3.1, T_ASK, "c", "TARTARUGA", TEAL, CREAM, 0, 30)],
    card=(T_CARD, [(GOLD, "NÃO SAI", "coluna e costelas são o casco"), (TEAL, "CERCA DE 50 OSSOS", "todos numa peça só"), (RED, "O CASCO SENTE", "machuca se quebrar")], "PRÓXIMO: POR QUE A PILHA USADA QUICA?"),
    cues=[(0.7, "squeak.wav", 0.3), (1.5, "boing.wav", 0.45), (2.3, "boing.wav", 0.25), (3.9, "clonk.wav", 0.35), (T_GUESS, "zip-up.wav", 0.25), (T_GUESS + 1.8, "squeak.wav", 0.25), (T_XRAY, "power-up.wav", 0.35), (T_XRAY + 1.5, "clink.wav", 0.3), (T_XRAY + 2.0, "clink.wav", 0.3), (T_XRAY + 2.7, "clonk.wav", 0.25), (T_XRAY + 3.1, "clonk.wav", 0.25), (T_XRAY + 4.4, "ding.wav", 0.4), (T_YOU + 1.9, "ding.wav", 0.35), (T_YOU + 4.0, "sparkle.wav", 0.3), (T_FEEL + 0.4, "squeak.wav", 0.25), (T_FEEL + 1.5, "clonk.wav", 0.3), (T_FEEL + 3.4, "sparkle.wav", 0.35), (T_THREE + 0.1, "puff.wav", 0.3), (T_THREE + 1.5, "splash.wav", 0.3), (T_THREE + 2.9, "splash.wav", 0.35), (T_ASK, "ding.wav", 0.4), (T_ASK + 1.9, "boing.wav", 0.3), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

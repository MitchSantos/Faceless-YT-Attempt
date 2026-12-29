"""CuboLab EP171: "O peixinho esquece tudo em 3 segundos?" (he remembers for months). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_ALAV, T_HORA, T_MESES, T_CABECA, T_ASK, T_CARD = 4.2, 7.8, 14.2, 20.2, 26.2, 32.4, 36.8


class Fish:
    """A goldfish that looks to +x; its tail and fins move."""

    def __init__(self, M):
        o1, o2 = mat("gof", (0.98, 0.42, 0.08), 0.5), mat("gof2", (1.0, 0.62, 0.20), 0.6)
        self.root = empty("fish")
        q = [blob("f0", (0, 0, 0), (0.25, 0.12, 0.165), o1, 32), blob("f1", (0.03, 0, -0.045), (0.20, 0.105, 0.115), o2, 28), prism("f2", [(-0.10, 0.13), (-0.02, 0.27), (0.10, 0.25), (0.12, 0.12)], 0.022, o2, (0, 0, 0), 0.008), blob("f5", (0.245, 0, -0.020), (0.022, 0.030, 0.026), mat("lipf", (0.92, 0.34, 0.12), 0.6), 14)]
        for s in (-1, 1):
            q += [ball("f3", (0.135, s * 0.090, 0.045), 0.048, M["white"], 20), ball("f4", (0.152, s * 0.122, 0.048), 0.026, M["eye"], 14)]
        for o in q:
            o.parent = self.root
        self.tail = empty("ftail", (-0.22, 0, 0), self.root)
        prism("f6", [(0.02, 0.05), (-0.20, 0.20), (-0.27, 0.15), (-0.17, 0.0), (-0.27, -0.15), (-0.20, -0.20), (0.02, -0.05)], 0.022, o2, (0, 0, 0), 0.008).parent = self.tail
        self.fin = []
        for s in (-1, 1):
            e = empty("ffin", (0.05, s * 0.105, -0.05), self.root)
            prism("f7", [(0.03, 0.03), (-0.13, 0.01), (-0.12, -0.08), (0.02, -0.04)], 0.016, o2, (0, 0, 0), 0.005).parent = e
            self.fin.append((e, s))

    def set(self, loc, s=1.0, face=0.0, pitch=0.0, t=0.0, fast=1.0):
        self.root.matrix_basis = T(loc) @ R(face, 4, "Z") @ R(-pitch, 4, "Y") @ cena.Matrix.Scale(s, 4)
        self.tail.rotation_euler = (0, 0, 0.45 * math.sin(t * 9 * fast))
        for e, sg in self.fin:
            e.rotation_euler = (sg * (0.35 + 0.25 * math.sin(t * 7)), 0.2 * math.sin(t * 7), 0)
        return self


def tank(M, w=2.0, h=1.35, d=0.9, z=0.10, y=0.2):
    g, wa, rim = glass("tankg", (0.84, 0.94, 1.0), 0.08), glass("tankw", (0.30, 0.70, 0.90), 0.12), mat("rim", (0.20, 0.24, 0.30), 0.6)
    box("wat", (0, y, z + h * 0.45), (w - 0.06, d - 0.06, h * 0.86), wa, 0.0)
    box("bak", (0, y + d / 2 + 0.02, z + h * 0.48), (w, 0.02, h * 0.98), mat("bakm", (0.34, 0.62, 0.76), 0.8), 0.0)
    for x in (-w / 2, w / 2):
        for q in (-d / 2, d / 2):
            box("po", (x, y + q, z + h / 2), (0.045, 0.045, h), rim, 0.01)
    for q in (z, z + h):
        for yy in (-d / 2, d / 2):
            box("ri", (0, y + yy, q), (w + 0.045, 0.05, 0.05), rim, 0.01)
        for x in (-w / 2, w / 2):
            box("ri", (x, y, q), (0.05, d, 0.05), rim, 0.01)
    box("san", (0, y, z + 0.05), (w - 0.08, d - 0.08, 0.10), mat("sand", (0.92, 0.80, 0.56), 0.95), 0.02)
    for i in range(5):
        x = -w / 2 + 0.16 + 0.10 * i
        tube("wee", [(x, y + 0.25, z + 0.08), (x + 0.03, y + 0.25, z + 0.30), (x - 0.03, y + 0.25, z + 0.50 + 0.06 * (i % 3))], 0.022, mat("weed", (0.22, 0.56, 0.30), 0.8), taper=[1.0, 1.0, 0.5])
    return g


def lever(M):
    """A red paddle on a stick that hangs into the water from the right; origin = the hinge."""
    e = empty("lev")
    for o in (box("l0", (-0.17, 0, 0), (0.38, 0.05, 0.05), mat("steel", (0.62, 0.66, 0.72), 0.35), 0.01), ball("l1", (-0.38, 0, 0), 0.085, mat("redk", (0.88, 0.16, 0.14), 0.5), 22)):
        o.parent = e
    return e


def build(st):
    M = st.M
    O = {}
    # ---- the bowl
    st.set("aquario", 6.0, 4.8, (0.80, 0.68, 0.52), (0.94, 0.74, 0.50))
    cyl("tb", (-0.36, 0.1, 0.21), 0.66, 0.40, mat("wood", (0.60, 0.42, 0.27), 0.8), 50)
    lathe("bo", [(0.0, 0.0), (0.30, 0.0), (0.48, 0.12), (0.62, 0.38), (0.63, 0.58), (0.54, 0.86), (0.44, 0.98), (0.47, 1.02), (0.43, 1.00), (0.52, 0.86), (0.61, 0.58), (0.60, 0.38), (0.46, 0.14), (0.28, 0.02), (0.0, 0.02)], glass("bowlg", (0.84, 0.94, 1.0), 0.035), (-0.36, 0.1, 0.42), 56)
    lathe("bw", [(0.0, 0.03), (0.28, 0.03), (0.45, 0.14), (0.585, 0.38), (0.595, 0.58), (0.54, 0.78), (0.0, 0.78)], glass("bowlw", (0.30, 0.70, 0.90), 0.085), (-0.36, 0.1, 0.42), 50)
    blob("sa", (-0.36, 0.1, 0.49), (0.36, 0.36, 0.06), mat("sand", (0.92, 0.80, 0.56), 0.95), 28)
    O["f1"] = Fish(M)
    O["you"] = Boneco(M, you=True, s=1.18)
    O["q"] = text("?", (0, 0, 0), 0.62, mat("qm", (1.0, 0.78, 0.14), 0.4, emit=(1, 0.65, 0.05), strength=0.4))
    # ---- the lever
    st.set("alavanca", 6.0, 4.8, (0.80, 0.68, 0.52), (0.50, 0.40, 0.62))
    tank(M)
    O["lev"] = lever(M)
    O["lev"].location = (0.94, 0.0, 0.92)
    box("fe", (0.42, 0.2, 1.80), (0.44, 0.40, 0.40), mat("feed", (0.30, 0.34, 0.42), 0.5), 0.05)
    O["lamp"] = ball("la", (0.42, -0.02, 1.86), 0.055, M["white"], 16)
    box("fe2", (0.42, 0.2, 1.57), (0.16, 0.16, 0.10), M["dark"], 0.02)
    O["food"] = [ball("fo", (0, 0, 0), 0.034, mat("fom", (0.62, 0.34, 0.16), 0.8), 10) for _ in range(10)]
    O["f2"] = Fish(M)
    # ---- one hour a day
    st.set("hora", 6.0, 4.8, (0.80, 0.68, 0.52), (0.44, 0.66, 0.60))
    tank(M)
    l2 = lever(M)
    l2.location = (0.94, 0.0, 0.78)
    O["lev2"] = l2
    cyl("ck", (0, 0.45, 2.12), 0.40, 0.06, M["white"], 48, (PI / 2, 0, 0)), ring("ck2", (0, 0.42, 2.12), 0.40, 0.045, mat("rim", (0.20, 0.24, 0.30), 0.6), (PI / 2, 0, 0), 48)
    for k in range(12):
        a = k * PI / 6
        box("tk", (0.32 * math.sin(a), 0.405, 2.12 + 0.32 * math.cos(a)), (0.03, 0.02, 0.05), M["dark"], 0.0)
    O["zone"] = prism("zo", [(0, 0)] + [(0.30 * math.sin(a), 0.30 * math.cos(a)) for a in [k * PI / 6 / 6 + PI / 2 for k in range(7)]], 0.012, mat("zon", (0.98, 0.72, 0.14), 0.5), (0, 0.412, 2.12), 0.0)
    O["hh"] = box("hh", (0, 0, 0), (0.045, 0.02, 0.26), M["dark"], 0.005)
    O["f3"] = Fish(M)
    O["fo3"] = [ball("fo", (0, 0, 0), 0.034, mat("fom", (0.62, 0.34, 0.16), 0.8), 10) for _ in range(8)]
    # ---- months later
    st.set("meses", 6.0, 4.8, (0.80, 0.68, 0.52), (0.34, 0.50, 0.70))
    tank(M)
    O["lev4"] = lever(M)
    O["lev4"].location = (0.94, 0.0, 0.92)
    O["cal"] = box("cal", (0, 0.42, 2.12), (0.84, 0.05, 0.72), M["white"], 0.02)
    box("cal2", (0, 0.40, 2.44), (0.86, 0.07, 0.15), mat("redk", (0.88, 0.16, 0.14), 0.5), 0.02)
    O["wd"] = [text(w_, (0, 0.375, 2.02), 0.26, M["dark"]) for w_ in ("MÊS 1", "MÊS 2", "MÊS 3")]
    O["pg"] = [box("pg", (0, 0, 0), (0.80, 0.012, 0.56), M["white"], 0.0) for _ in range(2)]
    O["f4"] = Fish(M)
    O["fo4"] = [ball("fo", (0, 0, 0), 0.034, mat("fom", (0.62, 0.34, 0.16), 0.8), 10) for _ in range(8)]
    # ---- who forgets?
    st.set("cabeca", 6.0, 4.8, (0.80, 0.68, 0.52), (0.96, 0.66, 0.46))
    O["y2"] = Boneco(M, you=True, s=1.45)
    O["ph"] = join("ph", [box("p0", (0, 0, 0), (0.30, 0.05, 0.52), M["dark"], 0.04), box("p1", (0, -0.028, 0), (0.255, 0.01, 0.45), mat("scr", (0.86, 0.92, 0.98), 0.4, emit=(0.8, 0.9, 1.0), strength=0.2), 0.01)])
    O["dot"] = [text("*", (0, 0, 0), 0.17, M["dark"]) for _ in range(4)]
    O["no"] = join("no", [box("n0", (0, 0, 0), (0.22, 0.02, 0.05), mat("redk", (0.88, 0.16, 0.14), 0.5), 0.0)])
    cyl("tb3", (-0.62, 0.1, 0.31), 0.40, 0.60, mat("wood", (0.60, 0.42, 0.27), 0.8), 40)
    lathe("bo", [(0.0, 0.0), (0.18, 0.0), (0.29, 0.07), (0.37, 0.23), (0.38, 0.35), (0.32, 0.52), (0.265, 0.59), (0.28, 0.61), (0.255, 0.60), (0.31, 0.52), (0.367, 0.35), (0.36, 0.23), (0.28, 0.08), (0.17, 0.012), (0.0, 0.012)], glass("bowlg", (0.84, 0.94, 1.0), 0.035), (-0.62, 0.1, 0.62), 50)
    lathe("bw", [(0.0, 0.02), (0.17, 0.02), (0.27, 0.085), (0.352, 0.23), (0.358, 0.35), (0.325, 0.46), (0.0, 0.46)], glass("bowlw", (0.30, 0.70, 0.90), 0.085), (-0.62, 0.1, 0.62), 46)
    O["f5"] = Fish(M)
    return O


def press(O, lev, fish, food, a, P, t, z0, x_food=0.42, on=True):
    """One round: he swims to the lever, pushes it, food comes down and he eats."""
    u = a % P
    go = smooth(u / 0.9) * (1 - smooth((u - 1.7) / 0.7))
    x = lerp(-0.42, 0.24, go)
    z = lerp(0.62, z0 - 0.02, go) + 0.03 * math.sin(t * 2)
    eat = smooth((u - 1.9) / 0.6) * (1 - smooth((u - P + 0.4) / 0.4))
    x, z = lerp(x, 0.18, eat), lerp(z, 0.86, eat)
    face = PI * smooth((u - P + 0.5) / 0.25) * (1 - smooth((u - P + 0.22) / 0.2))
    fish.set((x, 0.0, z), 1.10, face * 0.5, 0.35 * eat, t, 1.5)
    hit = smooth((u - 0.85) / 0.15) * (1 - smooth((u - 1.5) / 0.3))
    lev.rotation_euler = (0, -0.42 * hit if on else 0, 0)
    for i, o in enumerate(food):
        r = random.Random(i)
        v = (u - 1.15 - 0.05 * i) / 1.3
        zz = 1.50 - 0.30 * v if v < 0.35 else 1.395 - 0.55 * (v - 0.35)
        gone = smooth((u - 2.2 - 0.09 * i) / 0.1)
        put(o, (x_food + r.uniform(-0.09, 0.09), 0.02 + r.uniform(-0.1, 0.1), zz), None, 1 - gone if v > 0 else 0.0)
    return hit


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "aquario":
        y = t - T_ASK
        a = t * 0.9
        O["f1"].set((-0.36 + 0.24 * C(a), 0.02 + 0.12 * S(a), 0.92 + 0.04 * S(t * 2)), 0.92, a + PI / 2, 0.0, t)
        q = (t % 3.0)
        on = t < T_GUESS and q > 2.0 or y > 0 and (y % 3.0) > 1.9
        put(O["q"], (-0.36, -0.10, 1.86 + 0.03 * S(t * 5)), None, 1.0 if on else 0.0)
        O["you"].set((0.68, 0.0, 0.03), -0.55 if y < 0 else 0.0, armL=(0.3, 0.2), armR=(0.3, 0.2) if y < 0 else (1.95, -0.25), look=(0.25, 0.02) if y < 0 else (0.1, 0.15), mouth="o" if on or y > 0 else "smile", brow=0.5, t=t, arrow=True)
        return {"pts": {}, "g": t - T_GUESS, "y": y, "q": 3 - int(q)}
    if w == "alavanca":
        a = t - T_ALAV
        h = press(O, O["lev"], O["f2"], O["food"], a, 3.2, t, 0.92)
        O["lamp"].color = (1, 1, 1, 1)
        put(O["lamp"], None, None, 1.0 + 0.5 * h)
        return {"pts": {"l": (0.72, -0.3, 1.14), "f": (0.42, -0.3, 2.14)}, "a": a}
    if w == "hora":
        a = t - T_HORA
        h = (a * 2.05 + 0.6) % 12                               # the clock runs fast
        put(O["hh"], (0.10 * S(h * PI / 6), 0.395, 2.12 + 0.10 * C(h * PI / 6)), (0, h * PI / 6, 0), 1.0)
        near = smooth((h - 2.3) / 0.6) * (1 - smooth((h - 4.05) / 0.6))
        now = 3.0 <= h <= 4.0
        O["f3"].set((lerp(-0.45 + 0.12 * S(t * 1.3), 0.24, near), 0.0, lerp(0.55, 0.78, near) + 0.03 * S(t * 2)), 1.10, 0, 0, t, 1 + near)
        O["lev2"].rotation_euler = (0, -0.42 * near * (0.6 + 0.4 * S(t * 14)) * (h > 2.75), 0)
        for i, o in enumerate(O["fo3"]):
            r = random.Random(i)
            v = (h - 3.05 - 0.08 * i) / 0.9
            put(o, (0.30 + r.uniform(-0.12, 0.12), 0.0 + r.uniform(-0.1, 0.1), 1.30 - 0.42 * v), None, 1.0 if 0 < v < 1 else 0.0)
        return {"pts": {}, "a": a, "now": now}
    if w == "meses":
        a = t - T_MESES
        k = min(2, int(a / 1.1))
        for i, o in enumerate(O["wd"]):
            put(o, None, None, 1.0 if i == k else 0.0)
        for i, o in enumerate(O["pg"]):
            u = (a - 1.1 * (i + 1)) / 0.5
            put(o, (0.25 * u, 0.36 - 0.4 * u, 2.06 - 0.9 * u * u), (0.8 * u, 0.6 * u, 0), 1.0 if 0 < u < 1.4 else 0.0)
        b = a - 3.0
        if b < 0:
            O["f4"].set((-0.42 + 0.1 * S(t), 0.0, 0.62 + 0.03 * S(t * 2)), 1.10, 0, 0, t)
            O["lev4"].rotation_euler = (0, 0, 0)
            for o in O["fo4"]:
                put(o, (0, 0, -5), None, 0.0)
        else:
            press(O, O["lev4"], O["f4"], O["fo4"], b, 3.2, t, 0.92, 0.42)
        return {"pts": {}, "a": a}
    if w == "cabeca":
        a = t - T_CABECA
        O["y2"].set((0.42, 0.2, 0.03), -0.05, armL=(1.55, -0.12), armR=(2.6, -0.25) if a > 1.4 else (0.2, 0.2), look=(0.18, -0.10), mouth="o" if a < 3.4 else "flat", brow=0.8, t=t, arrow=True)
        h = O["y2"].hand(0).translation
        put(O["ph"], (h.x + 0.02, h.y - 0.06, h.z + 0.24), (0, 0, 0), 1.0)
        n = int((a % 2.4) / 0.35)
        bad = (a % 2.4) > 1.6
        for i, o in enumerate(O["dot"]):
            put(o, (h.x - 0.075 + 0.055 * i, h.y - 0.10, h.z + 0.24), None, 1.0 if i < n and not bad else 0.0)
        put(O["no"], (h.x + 0.02, h.y - 0.10, h.z + 0.25), None, 1.0 if bad else 0.0)
        O["f5"].set((-0.62 + 0.04 * S(t * 1.2), 0.04, 0.90 + 0.02 * S(t * 2)), 0.62, 0.0, 0.0, t)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "aquario":
        if row["y"] > 0:
            return ("LEMBRA?", None, GOLD, INK, 66)
        return (("3…", "2…", "1…")[3 - row["q"]], "“QUEM É VOCÊ?”", CREAM, INK, 66) if row["g"] < 0 else (["VERDADE?", "OU MENTIRA?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 60)
    if w == "alavanca":
        return ("ELE APERTA A ALAVANCA…", None, CREAM, INK, 50) if row["a"] % 3.2 < 1.3 else ("…E GANHA COMIDA!", None, GOLD, INK, 56)
    if w == "hora":
        return ("SÓ FUNCIONA 1 HORA POR DIA", None, CREAM, INK, 46) if row["a"] < 2.6 else ("ELE APRENDEU A HORA!", None, GOLD, INK, 54)
    if w == "meses":
        return ("MESES DEPOIS…", None, CREAM, INK, 62) if row["a"] < 3.0 else ("ELE AINDA LEMBRA!", None, GOLD, INK, 60)
    return ("ESQUECEU A SENHA…", None, RED, CREAM, 58) if row["a"] % 2.4 > 1.6 else ("E VOCÊ?", None, CREAM, INK, 64)


EP = dict(
    end=END, title=("O PEIXINHO ESQUECE", "TUDO EM 3 SEGUNDOS?"), counter=counter, fstop=4.0,
    shots=[(0, "aquario", (0, 0, 1.16), 4.2, -4, 7), (T_GUESS, "aquario", (0, 0, 1.16), 4.0, 4, 7), (T_ALAV, "aquario", (0, 0, 1.16), 4.0, 2, 7), (T_ALAV, "alavanca", (0, 0, 1.16), 4.2, -3, 5, "cut"), (T_HORA, "alavanca", (0, 0, 1.14), 4.0, 3, 5), (T_HORA, "hora", (0, 0, 1.34), 4.4, -3, 5, "cut"), (T_MESES, "hora", (0, 0, 1.32), 4.2, 3, 5),
           (T_MESES, "meses", (0, 0, 1.34), 4.4, -3, 5, "cut"), (T_CABECA, "meses", (0, 0, 1.30), 4.2, 3, 5), (T_CABECA, "cabeca", (0, 0, 1.14), 4.1, -3, 7, "cut"), (T_ASK, "cabeca", (0, 0, 1.12), 3.9, 3, 7),
           (T_ASK, "aquario", (0, 0, 1.16), 4.2, 4, 7, "cut"), (T_CARD - 0.1, "aquario", (0, 0, 1.16), 4.1, -3, 7), (T_CARD + 1.2, "aquario", (0, 0, 0.75), 7.2, -3, 7)],
    caps=[(0.0, "TODO MUNDO DIZ ISSO"), (2.1, "3 SEGUNDOS E… PUF!", GOLD, INK), (T_GUESS, "SERÁ?"), (T_ALAV, "FIZERAM UM TESTE"), (T_ALAV + 3.0, "ELE APRENDEU RAPIDINHO", TEAL, CREAM), (T_HORA, "DEPOIS COMPLICARAM"), (T_HORA + 2.8, "ELE VINHA NA HORA CERTA", TEAL, CREAM), (T_MESES, "PASSOU MUITO TEMPO"), (T_MESES + 3.0, "NADA DE 3 SEGUNDOS!", GOLD, INK),
          (T_CABECA, "É UM MITO"), (T_CABECA + 2.8, "TEM GENTE QUE ESQUECE MAIS", TEAL, CREAM), (T_ASK, "O QUE VOCÊ ALMOÇOU ONTEM?")],
    tags=[(T_ALAV + 0.4, T_HORA, "f", "COMIDA", GOLD, INK, 0, 28)],
    card=(T_CARD, [(RED, "3 SEGUNDOS? É MITO", "os testes mostram outra coisa"), (TEAL, "ELE APRENDE TRUQUES", "alavanca = comida"), (GOLD, "LEMBRA POR MESES", "e sabe até a hora")], "PRÓXIMO: POR QUE O PÃO ENDURECE E A BOLACHA AMOLECE?"),
    cues=[(0.2, "drip.wav", 0.3), (2.1, "puff.wav", 0.35), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_ALAV + 0.9, "clink.wav", 0.35), (T_ALAV + 1.3, "drip.wav", 0.3), (T_ALAV + 4.1, "clink.wav", 0.3), (T_ALAV + 4.5, "drip.wav", 0.25), (T_HORA + 1.3, "ding.wav", 0.35), (T_HORA + 2.8, "sparkle.wav", 0.25),
          (T_MESES + 1.1, "zip-up.wav", 0.2), (T_MESES + 2.2, "zip-up.wav", 0.2), (T_MESES + 3.9, "power-up.wav", 0.35), (T_CABECA + 1.6, "clonk.wav", 0.3), (T_CABECA + 4.0, "clonk.wav", 0.3), (T_ASK, "boing.wav", 0.3), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

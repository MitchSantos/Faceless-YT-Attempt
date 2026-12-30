"""CuboLab EP78: "O tempo passa mais rápido lá em cima?" (GPS clocks). Facts and sources: docs/explainer/SLATE3.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401
from nascer import globe  # noqa: E402

END = 42.0
T_POR, T_MAPA, T_QUATRO, T_FIM, T_CARD = 7.6, 16.4, 25.0, 31.6, 37.0


class Clock:
    """A round clock that looks at us, radius r."""

    def __init__(self, M, r=0.5, rim=None):
        self.root = empty("clock")
        rim = rim or mat("rimr", (0.86, 0.30, 0.24))
        p = [lathe("cf", [(0, 0), (r * 0.96, 0), (r * 0.96, 0.05), (0, 0.05)], mat("face", (0.97, 0.95, 0.90)), seg=56), ring("cr", (0, 0, 0.03), r, r * 0.11, rim, seg=56)]
        for k in range(12):
            a = PI * k / 6
            b = box("tk", (r * 0.78 * math.sin(a), r * 0.78 * math.cos(a), 0.055), (r * 0.05, r * (0.18 if k % 3 == 0 else 0.09), 0.012), M["dark"], 0.002)
            b.rotation_euler = (0, 0, -a)
            p.append(b)
        for o in p:
            o.parent = self.root
        self.h = []
        for l, w, m in ((0.46, 0.085, M["dark"]), (0.72, 0.060, M["dark"])):
            e = empty("he", (0, 0, 0.07), self.root)
            b = box("hd", (0, r * l * 0.42, 0), (r * w, r * l, 0.018), m, 0.004)
            b.parent = e
            self.h.append(e)
        b = ball("cp", (0, 0, 0.075), r * 0.07, rim, 14)
        b.parent = self.root

    def set(self, loc, turns, s=1.0, yaw=0.0, roll=0.0):
        self.root.matrix_basis = T(loc) @ R(yaw, 4, "Z") @ R(PI / 2, 4, "X") @ R(roll, 4, "Z") @ cena.Matrix.Scale(max(1e-4, s), 4)
        self.h[1].rotation_euler = (0, 0, -2 * PI * turns)
        self.h[0].rotation_euler = (0, 0, -2 * PI * turns / 12)


def sat(M, name="sat"):
    """A satellite, 2.3 wide, that looks down."""
    gold, wh, pan, gr = mat("satg", (0.90, 0.66, 0.26), 0.35), mat("satw", (0.90, 0.90, 0.88)), mat("satp", (0.18, 0.28, 0.56), 0.3), mat("satl", (0.62, 0.72, 0.90))
    p = [box("b", (0, 0, 0), (0.50, 0.42, 0.56), gold, 0.04), lathe("ds", [(0.02, -0.04), (0.16, -0.10), (0.24, -0.20), (0.22, -0.20), (0.14, -0.08), (0.001, -0.02)], wh, (0, 0, -0.26), 36), cyl("ft", (0, 0, -0.42), 0.02, 0.18, wh, 10)]
    for s in (-1, 1):
        p += [cyl("ar", (s * 0.31, 0, 0), 0.025, 0.14, wh, 10, (0, PI / 2, 0)), box("pn", (s * 0.76, 0, 0), (0.76, 0.03, 0.46), pan, 0.01)]
        for k in range(4):
            p.append(box("pl", (s * (0.44 + 0.215 * k), -0.018, 0), (0.014, 0.012, 0.46), gr, 0.002))
        p.append(box("pm", (s * 0.76, -0.018, 0), (0.76, 0.012, 0.014), gr, 0.002))
    return merge(name, p)


def phone(M):
    return merge("phone", [box("ph", (0, 0, 0), (0.20, 0.035, 0.36), M["dark"], 0.02), box("ps", (0, -0.019, 0), (0.17, 0.008, 0.31), mat("pscr", (0.55, 0.85, 0.72), emit=(0.30, 0.62, 0.46), strength=0.6), 0.006), ball("pp", (0.02, -0.026, 0.03), 0.028, mat("ppin", (0.92, 0.26, 0.20)), 12)])


def stars(n, seed, x, z, y=1.9):
    rr = random.Random(seed)
    m = mat("star", (1, 1, 0.95), emit=(1.0, 0.95, 0.80), strength=1.6, clay=0)
    return [ball("s", (rr.uniform(-x, x), y, rr.uniform(*z)), rr.uniform(0.010, 0.022), m, 8) for _ in range(n)]


def build(st):
    M = st.M
    O = {}
    # ---- two clocks
    st.set("dois", 6.0, 4.6, (0.86, 0.76, 0.60), (0.12, 0.17, 0.34), light=0.95)
    stars(55, 3, 3.2, (1.6, 5.4))
    O["c1"], O["c2"] = Clock(M, 0.60), Clock(M, 0.46, mat("rimt", (0.16, 0.62, 0.60)))
    box("tbl", (-0.86, 0.1, 0.16), (1.2, 0.8, 0.28), M["shelf"], 0.04)
    box("tb2", (0.20, 0.02, 0.24), (0.62, 0.52, 0.44), M["shelf"], 0.04)
    O["sat1"] = sat(M)
    O["you"] = Boneco(M, you=True, s=1.35)
    # ---- why: two columns
    st.set("porque", 6.0, 4.6, (0.40, 0.42, 0.58), (0.10, 0.14, 0.30), light=0.95)
    stars(45, 5, 3.2, (1.6, 5.4))
    O["earth"] = globe("gearth", M, 0.62)
    O["sat2"] = sat(M, "sat2")
    O["gcol"] = prism("gc", [(-0.42, 0), (0.42, 0), (0.42, 1), (-0.42, 1)], 0.5, mat("gcol", (0.95, 0.68, 0.18)), bevel=0.0)
    O["rcol"] = prism("rc", [(-0.42, 0), (0.42, 0), (0.42, 1), (-0.42, 1)], 0.5, mat("rcol", (0.86, 0.28, 0.22)), bevel=0.0)
    O["t45"], O["t7"], O["t38"] = text("+45", (0, 0, 0), 0.42, mat("tw", (0.99, 0.97, 0.92))), text("-7", (0, 0, 0), 0.34, mat("tw", (0.99, 0.97, 0.92))), text("+38", (0, 0, 0), 0.42, mat("tw", (0.99, 0.97, 0.92)))
    # ---- the map
    st.set("mapa", 6.6, 6.0, (0.86, 0.76, 0.60), (0.40, 0.62, 0.66))
    box("land", (0, 0, 0.05), (4.4, 5.0, 0.12), mat("mland", (0.72, 0.78, 0.54)), 0.03)
    rd = mat("road", (0.96, 0.94, 0.88))
    for x in (-1.45, -0.45, 0.45):
        box("r", (x, 0, 0.115), (0.20, 4.9, 0.014), rd, 0.003)
    for y in (-1.5, -0.5, 0.6, 1.7):
        box("r", (-0.35, y, 0.117), (3.6, 0.20, 0.014), rd, 0.003)
    rr = random.Random(8)
    hc = [mat(f"hs{k}", c) for k, c in enumerate([(0.90, 0.58, 0.40), (0.86, 0.42, 0.36), (0.93, 0.78, 0.52), (0.62, 0.68, 0.80), (0.94, 0.90, 0.80)])]
    for x0, x1 in ((-2.05, -1.65), (-1.25, -0.65), (-0.25, 0.25)):
        for y0, y1 in ((-2.3, -1.7), (-1.3, -0.7), (-0.3, 0.4), (0.8, 1.5), (1.9, 2.4)):
            for k in range(2):
                w = (y1 - y0) / 2
                h = rr.uniform(0.16, 0.46)
                box("hs", ((x0 + x1) / 2, y0 + w * (k + 0.5), 0.11 + h / 2), ((x1 - x0) * 0.80, w * 0.78, h), rr.choice(hc), 0.02)
    lake = mat("mlake", (0.26, 0.56, 0.78), 0.25)
    blob("lk", (1.42, 0.30, 0.10), (0.72, 1.75, 0.035), lake, 48)
    O["pin"] = join("pin", [lathe("pb", [(0.001, 0), (0.06, 0.16), (0.19, 0.42), (0.235, 0.58), (0.21, 0.72), (0.12, 0.81), (0, 0.835)], mat("pinr", (0.90, 0.22, 0.18), 0.35), seg=36), ball("pw", (0, -0.17, 0.585), 0.10, M["white"], 20)])
    O["mini"] = Boneco(M, you=True, s=0.52)
    O["dots"] = [ball("dt", (0, 0, 0), 0.034, mat("pinr", (0.90, 0.22, 0.18), 0.35), 10) for _ in range(22)]
    O["rip"] = [ring("rp", (0, 0, 0), 0.30, 0.018, mat("foam", (0.90, 0.96, 0.98))) for _ in range(2)]
    # ---- four satellites
    st.set("quatro", 6.0, 4.6, (0.40, 0.42, 0.58), (0.12, 0.17, 0.34), light=0.95)
    stars(45, 7, 3.2, (1.6, 5.4))
    blob("hill", (0, 0.1, -1.55), (2.6, 2.0, 2.05), mat("hillg", (0.40, 0.60, 0.28)), 56)
    O["you4"] = Boneco(M, you=True, s=0.95)
    O["ph4"] = phone(M)
    O["ph4"].scale = (1.35, 1.35, 1.35)
    O["s4"] = [sat(M, f"s4{k}") for k in range(4)]
    O["p4"] = [(-1.18, 0.25, 2.72), (-0.50, 0.35, 3.72), (0.66, 0.35, 3.66), (1.22, 0.25, 2.62)]
    O["you4"].set((0, -0.55, 0.42), 0.0, armL=(0.2, 0.15), armR=(2.55, 0.32), t=0)
    cena.bpy.context.view_layer.update()
    O["tip"] = V(O["you4"].hand(1).translation) + V((0.02, -0.04, 0.16))
    cy, go = mat("strc", (0.35, 0.92, 0.95), emit=(0.18, 0.80, 0.88), strength=1.0, clay=0), mat("strg", (1.0, 0.76, 0.22), emit=(1.0, 0.62, 0.12), strength=1.1, clay=0)
    O["str"], O["pul"] = [], []
    for k, p in enumerate(O["p4"]):
        a = V(p) + V((0, 0, -0.26))
        O["str"].append(tube("st", [tuple(a), tuple((a + O["tip"]) / 2), tuple(O["tip"])], 0.016, go if k == 3 else cy))
        O["pul"].append([ball("pu", (0, 0, 0), 0.045, go if k == 3 else cy, 12) for _ in range(3)])
    # ---- the lake
    st.set("fim", 5.8, 4.4, (0.86, 0.76, 0.60), (0.40, 0.62, 0.66))
    O["water"] = blob("wt", (0, -0.15, 0.20), (2.35, 1.55, 0.42), mat("lakew", (0.24, 0.54, 0.76), 0.22), 64)
    for i in range(9):
        a = 0.25 + 0.33 * i
        x, y = 2.30 * math.cos(a), 1.0 + 0.55 * math.sin(a)
        for k in range(3):
            tube("rd", bez([(x + 0.07 * k, y, 0.05), (x + 0.07 * k + 0.02, y, 0.5), (x + 0.10 * k + 0.05, y, 0.85 + 0.12 * (k % 2))], 8), 0.022, mat("reed", (0.38, 0.55, 0.26)))
    O["you5"] = Boneco(M, you=True, s=1.75)
    O["ph5"] = phone(M)
    yl = mat("duck", (0.98, 0.80, 0.22))
    O["duck"] = join("duck", [blob("db", (0, 0, 0.12), (0.26, 0.17, 0.16), yl, 28), ball("dh", (-0.17, 0, 0.36), 0.125, yl, 24), blob("dk", (-0.31, 0, 0.345), (0.075, 0.055, 0.025), mat("beak", (0.94, 0.48, 0.14)), 16), ball("de", (-0.235, -0.085, 0.40), 0.022, M["dark"], 10), blob("dt", (0.25, 0, 0.20), (0.09, 0.07, 0.05), yl, 14)])
    O["rp5"] = [ring("rp", (0, 0, 0), 0.40, 0.018, mat("foam", (0.90, 0.96, 0.98))) for _ in range(3)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "dois":
        g = smooth((t - 1.6) / 2.6)
        lead = 0.30 * ramp(t, 3.6, 7.4) if False else 0.075 * max(0.0, t - 3.4)
        tm = 0.16 * t
        O["c1"].set((-0.86, -0.10, 0.96), tm)
        z = lerp(1.62, 3.05, g)
        x = lerp(0.60, 0.05, g) if False else 0.0
        put(O["sat1"], (x, 0.35, z + 0.03 * S(t * 1.6)), (0, 0.04 * S(t * 1.1), 0), pop(t, 1.0, 0.4))
        O["c2"].set((lerp(0.18, x, smooth((t - 1.0) / 0.5)), 0.35 - 0.32 if t > 1.2 else lerp(-0.10, 0.03, smooth((t - 1.0) / 0.2)), lerp(0.96, z + 0.03 * S(t * 1.6), smooth((t - 1.0) / 0.5))), tm + lead, s=1.0 + 0.04 * S(t * 12) * (t > 4.6))
        O["you"].set((lerp(1.18, 1.02, smooth((t - 1.4) / 0.6)), -0.45, 0.03), -0.35, armL=(0.2, 0.15), armR=(0.3 + 2.2 * smooth((t - 4.6) / 0.3), 0.15), look=(-0.25, 0.10 + 0.45 * g), mouth="smile" if t < 4.6 else "o", brow=0.9 * (t > 4.6), t=t, s=1.0, arrow=t < 1.6 or t > 3.4)
        return {"pts": {"s": (1.15, 0.0, 3.62), "d": (-0.86, -0.5, 1.78)}, "us": min(38.0, 38 * max(0.0, (t - 3.4) / 3.0))}
    if w == "porque":
        a = t - T_POR
        c = V((-0.78, 0.35, 1.95))
        put(O["earth"], c, (0.35, 0.15, 0.4 * a + 1.0))
        an = 1.5 * a - 2.0
        p = R(0.35, 4, "X") @ V((1.16 * C(an), 1.16 * S(an), 0))
        put(O["sat2"], c + p, (0, 0.2 * S(an), 0), 0.34)
        h1 = 2.25 * smooth((a - 0.5) / 1.6)
        cut = smooth((a - 3.2) / 0.7)
        go = smooth((a - 5.4) / 0.5)
        O["gcol"].matrix_basis = T((0.98, -0.1, 0.03)) @ cena.Matrix.Diagonal((1, 1, max(0.001, h1 - 0.35 * cut), 1))
        O["rcol"].matrix_basis = T((0.98, -0.1, 0.03 + h1 - 0.35 * cut + 0.55 * go)) @ cena.Matrix.Diagonal((1, 1, max(0.001, 0.35 * cut) * (1 - go) + 0.0001, 1)) @ cena.Matrix.Scale(1.0 if 0.001 < cut and go < 0.97 else 0.0001, 4)
        up = lambda o, z, s: setattr(o, "matrix_basis", T((0.98, -0.39, z)) @ R(PI / 2, 4, "X") @ cena.Matrix.Scale(max(1e-4, s), 4))    # noqa: E731
        put(O["t45"], (0.98, -0.40, 0.03 + h1 * 0.5), s=pop(a, 1.0, 0.35) * (1 - go))
        put(O["t7"], (0.98, -0.40, 0.03 + h1 - 0.175), s=pop(a, 3.6, 0.3) * (1 - go) * 0.85)
        put(O["t38"], (0.98, -0.40, 0.03 + 1.90 * 0.5), s=pop(a, 5.6, 0.35) * 1.15)
        return {"pts": {}, "a": a, "v": 45 * smooth((a - 0.5) / 1.6) - 7 * cut}
    if w == "mapa":
        a = t - T_MAPA
        f = smooth((a - 2.7) / 3.2)
        p0, p1 = V((-0.45, -0.50, 0.12)), V((1.30, 0.55, 0.13))
        p = p0.lerp(p1, f)
        sink = smooth((a - 6.0) / 0.3)
        put(O["pin"], (p.x, p.y, p.z + 0.62 * (1 - smooth((a - 2.3) / 0.4)) + 0.10 * abs(S(a * 6)) * (a < 2.3) + 0.03 * S(a * 7) * f - 0.10 * sink), (0, 0.10 * S(a * 9) * (0 < f < 1), 0), 1.15 * pop(a, 0.2, 0.4))
        O["mini"].set((p0.x, p0.y - 0.02, 0.12), 0.35 * f + 0.3, look=(0.3 * f, 0.15), mouth="smile" if f < 0.3 else "o", brow=0.9 * f, armL=(0.2, 0.15), armR=(0.3 + 2.0 * (f > 0.5), 0.2 + 0.4 * abs(S(a * 7)) * (f > 0.5)), t=t, arrow=False)
        for i, o in enumerate(O["dots"]):
            q = (i + 1) / 23
            put(o, p0.lerp(p1, q) + V((0, 0, 0.02)), s=1.0 if q < f - 0.02 else 0.0)
        for i, o in enumerate(O["rip"]):
            u = (a * 0.8 + 0.5 * i) % 1.0
            put(o, (p1.x, p1.y, 0.145), s=(0.5 + 1.1 * u) if a > 6.0 else 0.0)
        return {"pts": {"y": (-0.55, -0.7, 0.98), "p": (p1.x - 0.05, p1.y, 1.42)}, "km": 10 * f, "a": a}
    if w == "quatro":
        a = t - T_QUATRO
        O["you4"].set((0, -0.55, 0.42), 0.0, armL=(0.2, 0.15), armR=(2.55, 0.32), look=(0.15, 0.30), mouth="smile" if a > 1.0 else "flat", t=t, arrow=False)
        put(O["ph4"], O["tip"] + V((0, 0, -0.02)), (0, 0.12, 0), 1.35)
        for k, (o, p) in enumerate(zip(O["s4"], O["p4"])):
            t0 = 0.2 + 0.7 * k if k < 3 else 3.5
            put(o, V(p) + V((0, 0, 0.8 * (1 - smooth((a - t0) / 0.4)))), (0, (-0.35, -0.15, 0.15, 0.35)[k], 0), 0.46 * pop(a, t0, 0.4))
            on = a > t0 + 0.45
            put(O["str"][k], s=1.0 if on else 0.0)
            for j, b in enumerate(O["pul"][k]):
                u = (a * 0.9 + j / 3) % 1.0
                put(b, (V(p) + V((0, 0, -0.26))).lerp(O["tip"], u), s=1.0 if on else 0.0)
        return {"pts": {"h": (0.95, -0.5, 1.15), "c": (1.05, -0.2, 1.95)}, "n": sum(a > (0.2 + 0.7 * k if k < 3 else 3.5) + 0.3 for k in range(4)), "a": a}
    if w == "fim":
        a = t - T_FIM
        O["you5"].set((0.0, -0.30, 0.03 + 0.015 * S(t * 2)), 0.10, armL=(0.25, 0.35), armR=(1.55, -0.18), look=(-0.10, -0.15 if a < 2.4 else 0.05), mouth="flat" if a < 2.4 else "sad", brow=-0.4 if a < 2.4 else 0.5, tilt=0.06 * S(t * 1.5), t=t, arrow=False)
        h = V(O["you5"].hand(1).translation)
        put(O["ph5"], h + V((0.0, -0.10, 0.17)), (0.15, 0.10, 0.25), 1.55)
        x = lerp(2.3, 0.98, smooth((a - 0.6) / 2.2))
        put(O["duck"], (x, -0.95, 0.52 + 0.025 * S(t * 3)), (0.05 * S(t * 3), 0.05 * S(t * 2.3), 0.35), 1.15)
        for i, o in enumerate(O["rp5"]):
            u = (a * 0.35 + i / 3) % 1.0
            put(o, (0, -0.30, 0.625 - 0.035 * u), s=(0.75 + 1.1 * u, 0.55 + 0.75 * u, 1 - 0.7 * u))
        return {"pts": {"ph": (0.05, -0.9, 2.45)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "dois":
        return ("MESMA HORA", None) if t < 3.4 else (f"+{row['us']:.0f} MILIONÉSIMOS", "DE SEGUNDO POR DIA (AQUI, EXAGERADO)", CREAM if row["us"] < 37.5 else RED, INK if row["us"] < 37.5 else CREAM, 62)
    if w == "porque":
        return (f"+{row['v']:.0f} MILIONÉSIMOS", "DE SEGUNDO POR DIA", CREAM if row["a"] < 5.4 else GOLD, INK, 62)
    if w == "mapa":
        k = row["km"]
        return ("TUDO CERTO", None) if row["a"] < 2.6 else (f"ERRO: {k:.0f} KM", "EM 1 DIA SEM CORRIGIR", CREAM if k < 9.9 else RED, INK if k < 9.9 else CREAM, 76)
    if w == "quatro":
        return (f"SATÉLITES: {row['n']}", None, GOLD if row["n"] == 4 else CREAM, INK)
    return ("ERRO: 10 KM", None, RED, CREAM)


EP = dict(
    end=END, title=("O TEMPO PASSA MAIS", "RÁPIDO LÁ EM CIMA?"), counter=counter, fstop=3.4,
    shots=[(0, "dois", (0.0, 0, 1.80), 5.9, -3, 5), (1.6, "dois", (0.0, 0, 1.80), 5.9, -2, 5), (4.0, "dois", (0.05, 0, 2.10), 6.5, 2, 4), (T_POR, "dois", (0.05, 0, 2.10), 6.2, 4, 4), (T_POR, "porque", (0.05, 0, 1.75), 5.9, -5, 5, "cut"), (T_MAPA, "porque", (0.05, 0, 1.75), 5.6, 4, 5),
           (T_MAPA, "mapa", (-0.1, 0, 0.45), 5.3, -8, 36, "cut"), (T_MAPA + 2.6, "mapa", (0.1, 0.1, 0.45), 6.0, -3, 38), (T_QUATRO, "mapa", (0.15, 0.1, 0.45), 6.4, 5, 38), (T_QUATRO, "quatro", (0.02, 0, 2.15), 6.6, -4, 4, "cut"), (T_FIM, "quatro", (0.02, 0, 2.15), 6.3, 4, 4),
           (T_FIM, "fim", (0.05, 0, 1.45), 5.6, -4, 10, "cut"), (T_CARD - 0.1, "fim", (0.05, 0, 1.45), 5.4, 3, 10), (T_CARD + 1.2, "fim", (0.05, 0, 0.70), 8.2, 0, 9)],
    caps=[(0.0, "DOIS RELÓGIOS IGUAIS"), (1.5, "UM VAI PRO SATÉLITE DO GPS"), (4.4, "…E ELE COMEÇA A SE ADIANTAR!", RED, CREAM), (T_POR, "LÁ A GRAVIDADE É MAIS FRACA: +45"), (T_POR + 3.2, "MAS ELE CORRE MUITO: −7"), (T_POR + 5.4, "NO FIM DO DIA SOBRAM 38", GOLD, INK),
          (T_MAPA, "E DAÍ? O GPS É FEITO DE RELÓGIOS"), (T_MAPA + 2.7, "SEM CORRIGIR, O MAPA ESCORREGA", GOLD, INK), (T_MAPA + 6.0, "10 KM ERRADO EM UM DIA", RED, CREAM), (T_QUATRO, "3 SATÉLITES ACHAM O LUGAR"), (T_QUATRO + 3.4, "O 4º ACERTA A HORA DO CELULAR", GOLD, INK), (T_FIM, "SEM ESSA CONTA…"), (T_FIM + 2.4, "O GPS JÁ TE MANDOU PRO LUGAR ERRADO?", GOLD, INK)],
    tags=[(3.2, T_POR, "s", "20.200 KM", TEAL, CREAM, 0, 32), (3.2, T_POR, "d", "NO CHÃO", CREAM, INK, 0, 30), (T_MAPA + 0.6, T_QUATRO, "y", "VOCÊ", TEAL, CREAM, 0, 32), (T_MAPA + 6.0, T_QUATRO, "p", "\"VOCÊ ESTÁ AQUI\"", RED, CREAM, 0, 30), (T_QUATRO + 3.9, T_FIM, "c", "HORA CERTA", GOLD, INK, 0, 30), (T_FIM + 0.5, T_CARD, "ph", "\"VOCÊ CHEGOU AO SEU DESTINO\"", CREAM, INK, 0, 32)],
    card=(T_CARD, [(GOLD, "O RELÓGIO DE CIMA ADIANTA", "38 milionésimos de segundo por dia"), (RED, "SEM CORRIGIR: 10 KM POR DIA", "o mapa ia escorregando"), (TEAL, "SÃO 4 SATÉLITES", "3 pro lugar, 1 pra hora")], "PRÓXIMO: POR QUE A NOITE É ESCURA?"),
    cues=[*[(0.3 + 0.5 * i, "clink.wav", 0.22) for i in range(6)], (1.0, "clonk.wav", 0.4), (1.6, "zip-up.wav", 0.5), (4.4, "ding.wav", 0.55), (T_POR + 0.5, "zip-up.wav", 0.4), (T_POR + 3.2, "clonk_big.wav", 0.45), (T_POR + 5.6, "ding.wav", 0.55), (T_MAPA + 0.2, "boing.wav", 0.4), (T_MAPA + 2.7, "slide-down.wav", 0.5), (T_MAPA + 6.0, "splash.wav", 0.55),
          *[(T_QUATRO + 0.3 + 0.7 * i, "ding.wav", 0.35) for i in range(3)], (T_QUATRO + 3.6, "ding.wav", 0.6), (T_FIM, "splash.wav", 0.4), (T_FIM + 0.5, "ding.wav", 0.5), (T_FIM + 1.8, "squeak.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

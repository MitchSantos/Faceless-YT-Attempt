"""CuboLab EP157: "Tem água na corcova do camelo?" (a lunch box, not a tank). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_FAT, T_THIN, T_DRINK, T_TWO, T_ASK, T_CARD = 4.2, 7.8, 13.4, 19.0, 25.8, 32.4, 36.8


class Camel:
    """A clay camel that looks to -y (turn it by PI/2 to see it from the side). humps: 1 or 2."""

    def __init__(self, M, humps=1, col=(0.86, 0.62, 0.36), n="", see=False):
        a, d = mat("cam" + n, col, 0.8), mat("camd" + n, tuple(c * 0.66 for c in col), 0.8)
        self.root = empty("camel")
        q = [blob("c0", (0, 0.05, 0.88), (0.29, 0.52, 0.28), a, 34), blob("c1", (0, -0.36, 0.86), (0.20, 0.20, 0.24), a, 24), tube("c2", [(0, 0.55, 0.92), (0, 0.64, 0.80), (0, 0.66, 0.60)], 0.028, a, taper=[1, 0.8, 0.7]), ball("c3", (0, 0.66, 0.57), 0.045, d, 14)]
        for o in q:
            o.parent = self.root
        self.leg = []
        for sx, y in ((-1, -0.32), (1, -0.32), (-1, 0.38), (1, 0.38)):
            g = empty("cl", (sx * 0.15, y, 0.76), self.root)
            for o in (tube("l0", [(0, 0, 0), (0, 0.02, -0.34), (0, 0, -0.68)], 0.062, a, taper=[1.35, 0.95, 0.80]), ball("l1", (0, 0.01, -0.35), 0.068, d, 16), blob("l2", (0, -0.03, -0.705), (0.085, 0.105, 0.045), d, 18)):
                o.parent = g
            self.leg.append(g)
        self.neck = tube("cn", [(0, 0, 0)] * 13, 0.105, a, taper=[1.5, 1.35, 1.2, 1.1, 1.0, 0.95, 0.90, 0.88, 0.86, 0.85, 0.85, 0.85, 0.85])
        self.neck.parent = self.root
        H = self.head = empty("ch", parent=self.root)
        h = [blob("h0", (0, 0, 0), (0.125, 0.165, 0.120), a, 26), blob("h1", (0, -0.17, -0.045), (0.095, 0.120, 0.080), mat("camm" + n, tuple(min(1, c * 1.12) for c in col), 0.8), 24), tube("h5", [(-0.070, -0.255, -0.070), (0, -0.292, -0.080), (0.070, -0.255, -0.070)], 0.010, M["eye"])]
        for s in (-1, 1):
            h += [ball("h2", (s * 0.092, -0.085, 0.060), 0.036, M["white"], 16), ball("h3", (s * 0.110, -0.102, 0.062), 0.021, M["eye"], 12), blob("h4", (s * 0.115, 0.09, 0.090), (0.045, 0.030, 0.055), d, 14), ball("h6", (s * 0.035, -0.283, -0.020), 0.011, M["eye"], 8), blob("h7", (s * 0.094, -0.088, 0.092), (0.040, 0.040, 0.014), d, 14)]
        h.append(blob("h8", (0, 0.04, 0.115), (0.075, 0.085, 0.045), d, 18))
        for o in h:
            o.parent = H
        g = glass("camg" + n, col, 0.26) if see else mat("camh" + n, tuple(min(1, c * 1.05) for c in col), 0.8)
        self.hy = (0.05,) if humps == 1 else (-0.20, 0.30)
        self.hump = [tube("hp", [(0, 0, 0)] * 9, 0.20 if humps == 1 else 0.165, g, taper=[1.30, 1.28, 1.20, 1.08, 0.94, 0.76, 0.56, 0.36, 0.18]) for _ in self.hy]
        for o in self.hump:
            o.parent = self.root

    def set(self, loc, face=0.0, s=1.0, walk=None, down=0.0, full=1.0, t=0.0, look=0.0, jaw=0.0):
        """down 0..1 = the head goes to the ground; full 1 = hump upright, 0 = it has gone limp and hangs over."""
        z = 0.02 * abs(math.sin((walk or 0) * 5))
        self.root.matrix_basis = T(V(loc) + V((0, 0, z * s))) @ R(face, 4, "Z") @ cena.Matrix.Scale(s, 4)
        for i, g in enumerate(self.leg):
            a = 0.34 * math.sin((walk or 0) * 5 + (PI if i in (0, 3) else 0)) if walk is not None else 0.0
            g.rotation_euler = (a - (0.22 * down if i < 2 else 0), 0, 0)
        up = V((0, -0.78, 1.50 + 0.015 * math.sin(t * 2)))
        lo = V((0, -1.02, 0.34 + 0.02 * math.sin(t * 9) * jaw))
        p = up.lerp(lo, down)
        m0 = V((0, -0.70, 0.84)).lerp(V((0, -0.72, 0.62)), down)
        m1 = V((0, -0.80, 1.12)).lerp(V((0, -0.92, 0.44)), down)
        self.head.matrix_basis = T(p) @ R(look, 4, "Z") @ R(0.45 * down + 0.03 * math.sin(t * 2.4), 4, "X")
        retube(self.neck, [tuple(v) for v in bez([V((0, -0.36, 0.86)), m0, m1, p + V((0, 0.03, -0.02))], 12)])
        for o, y in zip(self.hump, self.hy):
            h, lim = lerp(0.26, 0.44, full), 1 - full
            P = [V((0, y, 1.00)), V((-0.02 * lim, y, 1.00 + h * 0.45)), V((-0.16 * lim, y + 0.02, 1.00 + h * (0.86 - 0.10 * lim))), V((-0.34 * lim, y + 0.03, 1.02 + h * (1.0 - 0.55 * lim)))]
            retube(o, [tuple(v) for v in bez(P, 8)], [lerp(k * 0.86, k, full) for k in (1.30, 1.28, 1.20, 1.08, 0.94, 0.76, 0.56, 0.36, 0.18)])
        return self


def dunes(st, name, wall):
    st.set(name, 6.2, 4.8, (0.94, 0.80, 0.52), wall)
    sd = mat("dune", (0.90, 0.72, 0.42), 0.9)
    for x, y, rx, rz in ((-1.6, 1.9, 1.5, 0.75), (1.3, 2.0, 1.7, 0.55), (0.1, 2.2, 1.4, 0.95)):
        blob("dn", (x, y, 0.0), (rx, 0.30, rz), sd, 40)


def build(st):
    M = st.M
    O = {}
    # ---- a tap on the hump
    dunes(st, "deserto", (0.60, 0.82, 0.92))
    O["sun"] = cyl("sun", (0.52, 2.30, 2.10), 0.17, 0.05, mat("sunm", (1.0, 0.80, 0.24), 0.4, emit=(1, 0.7, 0.1), strength=0.5), 40, (PI / 2, 0, 0))
    O["c"] = Camel(M)
    O["you"] = Boneco(M, you=True, s=0.95)
    st_ = mat("tapm", (0.72, 0.76, 0.80), 0.3)
    O["tap"] = join("tap", [cyl("t0", (0, -0.06, 0), 0.045, 0.16, st_, 20, (PI / 2, 0, 0)), tube("t1", [(0, -0.13, 0), (0, -0.24, 0.02), (0, -0.28, -0.08)], 0.036, st_), cyl("t2", (0, -0.17, 0.08), 0.022, 0.10, st_, 14), box("t3", (0, -0.17, 0.14), (0.17, 0.04, 0.035), mat("tapr", (0.88, 0.18, 0.16), 0.4), 0.012)])
    O["cup"] = join("cup", [lathe("cp", [(0.0, 0.0), (0.075, 0.0), (0.10, 0.20), (0.088, 0.20), (0.066, 0.02), (0.0, 0.02)], glass("cupg", (0.72, 0.90, 0.98), 0.35), (0, 0, 0), 28), tube("cw", [(-0.092, 0, 0.20), (-0.06, 0, 0.34), (0, 0, 0.42), (0.06, 0, 0.34), (0.092, 0, 0.20)], 0.009, st_)])
    O["dust"] = [ball("du", (0, 0, 0), 0.030, mat("dustm", (0.92, 0.80, 0.56), 0.9), 10) for _ in range(6)]
    # ---- what is really inside
    st.set("dentro", 5.8, 4.6, (0.94, 0.80, 0.52), (0.30, 0.50, 0.58))
    O["c2"] = Camel(M, n="s", see=True)
    fat = mat("fatm", (1.0, 0.82, 0.36), 0.45, emit=(1, 0.7, 0.2), strength=0.10)
    O["fat"] = [ball("ft", (0, 0, 0), 0.082, fat, 18) for _ in range(20)]
    O["mar"] = join("mar", [box("m0", (0, 0, 0), (0.56, 0.36, 0.26), mat("boxm", (0.90, 0.34, 0.26), 0.4), 0.04), box("m1", (0, 0, 0.15), (0.59, 0.39, 0.08), M["white"], 0.03), tube("m2", [(-0.15, 0, 0.18), (-0.13, 0, 0.32), (0.13, 0, 0.32), (0.15, 0, 0.18)], 0.025, M["white"])])
    O["x"] = cross("x", mat("redr", (0.92, 0.14, 0.10), 0.4, emit=(1, 0.05, 0.02), strength=0.35), 0.30, 0.07)
    O["dw"] = join("dw", [ball("d0", (0, 0, 0), 0.15, mat("watb", (0.34, 0.68, 0.94), 0.2), 26), prism("d1", [(-0.128, 0.075), (0.128, 0.075), (0, 0.34)], 0.13, mat("watb", (0.34, 0.68, 0.94), 0.2), (0, 0, 0), 0.03)])
    # ---- days without food
    dunes(st, "dias", (0.96, 0.72, 0.46))
    O["c3"] = Camel(M)
    # ---- it drinks
    st.set("agua", 5.8, 4.6, (0.94, 0.80, 0.52), (0.36, 0.60, 0.66))
    O["c4"] = Camel(M)
    join("trg", [box("g0", (-0.42, -0.50, 0.15), (0.92, 0.62, 0.05), mat("trw", (0.60, 0.40, 0.26), 0.7), 0.02), box("g1", (-0.42, -0.80, 0.24), (0.96, 0.05, 0.24), mat("trw", (0.60, 0.40, 0.26), 0.7), 0.02), box("g2", (-0.42, -0.20, 0.24), (0.96, 0.05, 0.24), mat("trw", (0.60, 0.40, 0.26), 0.7), 0.02), box("g3", (-0.90, -0.50, 0.24), (0.05, 0.62, 0.24), mat("trw", (0.60, 0.40, 0.26), 0.7), 0.02), box("g4", (0.06, -0.50, 0.24), (0.05, 0.62, 0.24), mat("trw", (0.60, 0.40, 0.26), 0.7), 0.02)])
    O["wat"] = box("wat", (-0.42, -0.50, 0.24), (0.90, 0.56, 0.12), mat("watb", (0.34, 0.68, 0.94), 0.2), 0.01)
    rd = mat("cellm", (0.90, 0.22, 0.20), 0.4)
    O["cel"] = [blob("rc", (0, 0, 0), (0.20, 0.06, 0.11), rd, 26) for _ in range(5)]
    O["lens"] = [ring("ln", (0.62, -0.62, 2.20), 0.62, 0.045, M["white"], (PI / 2, 0, 0), 56), cyl("lb", (0.62, -0.50, 2.20), 0.60, 0.03, mat("lensb", (0.98, 0.86, 0.80), 0.8), 56, (PI / 2, 0, 0))]
    # ---- one hump or two
    dunes(st, "dois", (0.62, 0.82, 0.88))
    O["d1"], O["d2"] = Camel(M), Camel(M, 2, (0.60, 0.40, 0.24), "b")
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "deserto":
        y = t - T_ASK
        c = O["c"].set((0.10, 0.28, 0.03), PI / 2 - 0.12, 1.12, t=t, look=-0.75 * smooth((t - 1.7) / 0.4) if y < 0 else -0.55, jaw=0.0)
        m = c.root.matrix_basis
        p = m @ V((-0.20, 0.05, 1.20))
        O["tap"].matrix_basis = T(p) @ R(0.35, 4, "Z") @ cena.Matrix.Scale(1.45, 4)
        tw = 0.9 < t < 3.2
        if y < 0:
            O["you"].set((-0.62, -0.72, 0.03), 0.55, armR=(2.05 + 0.12 * S(t * 12) * tw, 0.05), armL=(1.35, 0.0), look=(0.1, 0.18), mouth="o" if t > 1.8 else "smile", brow=0.8 if t > 1.8 else 0.1, t=t, arrow=True)
            h = O["you"].hand(0).translation
            O["cup"].matrix_basis = T((p.x + 0.12, p.y - 0.40, p.z - 0.10 - 0.42 * 1.4)) @ cena.Matrix.Scale(1.4, 4)
        else:
            O["you"].set((-0.56, -0.72, 0.03), 0.10, armL=(1.9 + 0.35 * S(y * 3), -0.1), armR=(0.2, 0.1), look=(0.1, 0.05), mouth="laugh" if S(y * 3) < 0 else "o", t=t, arrow=True)
            O["cup"].matrix_basis = T(O["you"].hand(0).translation + V((0, -0.05, -0.40)))
        for i, o in enumerate(O["dust"]):
            u = (t - 1.6 - 0.12 * i) / 0.7
            put(o, (p.x + 0.12 + 0.03 * S(i * 3), p.y - 0.42, p.z - 0.14 - 0.30 * u * u), None, 1.0 if 0 < u < 1 else 0.0)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "dentro":
        a = t - T_FAT
        c = O["c2"].set((0.06, 0.10, 0.03), PI / 2 - 0.10, 1.16, t=t, look=-0.6)
        m = c.root.matrix_basis
        for i, o in enumerate(O["fat"]):
            r = random.Random(i + 5)
            u = i / 20
            z = 1.05 + 0.32 * u
            w_ = 0.16 * (1 - 0.75 * u)
            p = m @ V((r.uniform(-w_, w_), 0.05 + 1.15 * w_ * math.sin(i * 2.4), z))
            put(o, tuple(p + V((0, 0, 0.008 * S(t * 3 + i)))), None, pop(a, 1.5 + 0.06 * i, 0.25) * (1.15 - 0.45 * u))
        put(O["dw"], (-0.62, -0.75, 2.10), None, pop(a, 0.2, 0.3) * (1 - smooth((a - 2.6) / 0.2)))
        put(O["x"], (-0.62, -0.95, 2.18), None, pop(a, 0.9, 0.25) * (1 - smooth((a - 2.6) / 0.2)))
        put(O["mar"], (-0.62, -0.75, 2.02), (0, 0.05 * S(t * 3), 0.25), pop(a, 2.9, 0.35) * 1.05)
        return {"pts": {"g": (0.62, -0.6, 1.92)}, "a": a}
    if w == "dias":
        a = t - T_THIN
        f = 1 - smooth((a - 0.5) / 2.6) + smooth((a - 4.2) / 0.9)
        O["c3"].set((0.02, 0.15, 0.03), PI / 2 - 0.45, 1.16, walk=t * 0.75, full=f, t=t, look=-0.4)
        return {"pts": {"h": (0.36, -0.5, 1.86)}, "a": a, "f": f}
    if w == "agua":
        a = t - T_DRINK
        dn = smooth((a - 0.2) / 0.7)
        # it stands on the right and looks to the left, over the trough
        O["c4"].set((0.62, 0.05, 0.03), -PI / 2 + 0.42, 0.96, down=dn, t=t, jaw=1.0, full=1.0)
        u = smooth((a - 0.8) / 4.4)
        O["wat"].location = (-0.42, -0.50, lerp(0.27, 0.16, u))
        for o in O["lens"]:
            o.location.z = 2.20
            show(o, a > 2.4)
        k = pop(a, 2.5, 0.3)
        g = 1 + 0.55 * smooth((a - 3.4) / 1.6)
        for i, o in enumerate(O["cel"]):
            x, z = ((-0.22, 0.26), (0.26, 0.22), (0.0, -0.02), (-0.28, -0.28), (0.24, -0.27))[i]
            put(o, (0.62 + x + 0.012 * S(t * 2 + i), -0.66, 2.20 + z), (0, 0.4 * S(i * 2.2) + 0.1 * S(t + i), 0), (max(1e-4, k * (0.72 + 0.28 * g * 0.9)), k * g + 1e-4, max(1e-4, k * (0.62 + 0.62 * (g - 1) * 1.4))))
        return {"pts": {"c": (0.62, -0.9, 1.42)}, "a": a, "u": u}
    if w == "dois":
        a = t - T_TWO
        O["d1"].set((-0.60, -0.10, 0.03), PI / 2 - 0.75, 0.80, t=t, look=-0.4 + 0.3 * S(t), walk=None)
        k = pop(a, 2.0, 0.35)
        O["d2"].set((0.62, 0.10, 0.03 if k > 0 else -20), PI / 2 - 0.75, 0.80 * max(0.01, k), t=t + 2, look=-0.4 + 0.3 * S(t + 2))
        return {"pts": {"a": (-0.52, -0.8, 0.02), "b": (0.66, -0.8, 0.02)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "deserto":
        if row["y"] > 0:
            return ("E VOCÊ, JÁ BEBEU?", None, GOLD, INK, 58)
        return ("ABRINDO A TORNEIRA…", None, CREAM, INK, 54) if t < 1.7 else ("SAIU SÓ POEIRA!", None, RED, CREAM, 60) if row["g"] < 0 else (["É CAIXA D'ÁGUA?", "É MÚSCULO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 60)
    if w == "dentro":
        return ("ÁGUA? NÃO", None, RED, CREAM) if row["a"] < 2.7 else ("GORDURA: A MARMITA", None, GOLD, INK, 56)
    if w == "dias":
        return (f"MARMITA: {int(round(100 * row['f'] / 5) * 5)}%", "ELA TOMBA PRO LADO" if row["a"] < 4.2 else "ENCHENDO DE NOVO", CREAM if row["f"] > 0.4 else RED, INK if row["f"] > 0.4 else CREAM)
    if w == "agua":
        return (f"{int(round(100 * row['u'] / 5) * 5)} LITROS", "DE UMA VEZ (ATÉ CERCA DE 100)", TEAL, CREAM)
    return ("1 = DROMEDÁRIO", None, GOLD, INK, 58) if row["a"] < 2.0 else ("2 = CAMELO", None, TEAL, CREAM, 62)


EP = dict(
    end=END, title=("TEM ÁGUA NA", "CORCOVA DO CAMELO?"), counter=counter, fstop=3.8,
    shots=[(0, "deserto", (0.05, 0, 1.22), 4.8, -4, 7), (T_GUESS, "deserto", (0.05, 0, 1.22), 4.5, 3, 7), (T_FAT, "deserto", (0.05, 0, 1.24), 4.4, -3, 7), (T_FAT, "dentro", (0.02, 0, 1.30), 4.8, -4, 6, "cut"), (T_THIN, "dentro", (0.02, 0, 1.32), 4.5, 3, 6), (T_THIN, "dias", (0, 0, 1.18), 4.8, -4, 7, "cut"), (T_DRINK, "dias", (0, 0, 1.20), 4.6, 3, 8), (T_DRINK, "agua", (0.05, 0, 1.36), 4.9, -3, 8, "cut"), (T_TWO, "agua", (0.05, 0, 1.38), 4.7, 3, 8), (T_TWO, "dois", (0, 0, 1.08), 4.6, -3, 7, "cut"), (T_ASK, "dois", (0, 0, 1.08), 4.4, 3, 7),
           (T_ASK, "deserto", (0.05, 0, 1.22), 4.7, 4, 7, "cut"), (T_CARD - 0.1, "deserto", (0.05, 0, 1.22), 4.6, -3, 7), (T_CARD + 1.2, "deserto", (0, 0, 0.85), 7.6, -3, 7)],
    caps=[(0.0, "SE TEM ÁGUA AÍ, É SÓ ABRIR"), (1.8, "NADA!", RED, CREAM), (T_GUESS, "ENTÃO O QUE TEM NA CORCOVA?"), (T_FAT, "ÁGUA, NÃO"), (T_FAT + 1.5, "É GORDURA", GOLD, INK), (T_FAT + 3.0, "A MARMITA DA VIAGEM", GOLD, INK), (T_THIN, "DIAS SEM COMIDA: ELE GASTA"), (T_THIN + 2.4, "A CORCOVA MURCHA E TOMBA", RED, CREAM), (T_THIN + 4.2, "COMEU? ELA FICA EM PÉ DE NOVO"), (T_DRINK, "E A ÁGUA?"), (T_DRINK + 0.9, "ELE BEBE UM MONTE DE UMA VEZ", TEAL, CREAM), (T_DRINK + 2.6, "O SANGUE DELE TEM CÉLULAS OVAIS"), (T_DRINK + 4.4, "ELAS INCHAM E NÃO ESTOURAM", GOLD, INK), (T_TWO, "UMA CORCOVA?"), (T_TWO + 2.0, "DUAS?"), (T_TWO + 3.6, "TODO MUNDO ERRA ESSA", GOLD, INK), (T_ASK, "ELE BEBE CERCA DE 100 LITROS"), (T_ASK + 1.8, "QUANTOS COPOS VOCÊ BEBEU HOJE?", GOLD, INK)],
    tags=[(T_FAT + 2.0, T_THIN, "g", "GORDURA", GOLD, INK, 0, 32), (T_DRINK + 3.0, T_TWO, "c", "SANGUE", RED, CREAM, 0, 30), (T_TWO + 0.3, T_ASK, "a", "DROMEDÁRIO", GOLD, INK, 0, 30), (T_TWO + 2.3, T_ASK, "b", "CAMELO", TEAL, CREAM, 0, 30)],
    card=(T_CARD, [(GOLD, "CORCOVA = GORDURA", "é a comida guardada pra viagem"), (RED, "GASTOU? ELA TOMBA", "depois de comer, levanta de novo"), (TEAL, "ÁGUA: NO SANGUE", "células ovais que incham sem estourar")], "PRÓXIMO: POR QUE A PERNA CHUTA SOZINHA?"),
    cues=[(0.9, "squeak.wav", 0.4), (1.3, "squeak.wav", 0.3), (1.8, "puff.wav", 0.4), (T_GUESS, "drip.wav", 0.35), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_FAT + 0.2, "drip.wav", 0.4), (T_FAT + 0.9, "clonk.wav", 0.45), (T_FAT + 1.6, "boing.wav", 0.3), (T_FAT + 2.9, "ding.wav", 0.4), (T_THIN + 0.4, "crowd_walk.wav", 0.10), (T_THIN + 2.2, "slide-down.wav", 0.35), (T_THIN + 3.6, "clonk.wav", 0.25), (T_DRINK + 0.9, "splash.wav", 0.3), (T_DRINK + 1.8, "splash.wav", 0.2), (T_DRINK + 2.5, "ding.wav", 0.3), (T_DRINK + 3.6, "power-up.wav", 0.35), (T_TWO, "ding.wav", 0.3), (T_TWO + 2.0, "puff.wav", 0.35), (T_TWO + 2.1, "ding.wav", 0.35), (T_ASK, "splash.wav", 0.25), (T_ASK + 1.8, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

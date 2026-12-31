"""CuboLab EP145: "Pra que serve essa setinha no painel?" (it points to the fuel cap). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pneu import car  # noqa: E402
from pecas import rain, streaks  # noqa: E402

END = 42.0
T_GUESS, T_PANEL, T_SIDE, T_RAIN, T_NOTE, T_ASK, T_CARD = 4.2, 7.8, 14.0, 20.0, 26.2, 32.4, 36.8


def pump(M, loc, col):
    q = [box("p0", (0, 0, 0.10), (0.62, 0.52, 0.16), mat("kerb", (0.80, 0.80, 0.76), 0.8), 0.03), box("p1", (0, 0, 0.86), (0.50, 0.40, 1.38), col, 0.06), box("p2", (0, -0.205, 1.16), (0.36, 0.03, 0.34), mat("pscr", (0.14, 0.20, 0.24), 0.4), 0.02)]
    q += [box("p3", (0, -0.225, 1.22 - 0.12 * k), (0.26, 0.012, 0.055), mat("pnum", (0.98, 0.86, 0.40), 0.4, emit=(1, 0.8, 0.3), strength=0.25), 0.006) for k in range(2)]
    q += [box("p4", (0, 0, 1.62), (0.60, 0.46, 0.18), M["white"], 0.05), box("p5", (0, -0.215, 0.62), (0.34, 0.02, 0.40), M["white"], 0.03)]
    return join("pump", q, loc)


def lid(side, k=1.0):
    """The little door over the fuel cap, open, on one side of a car that faces +x (side 1 = its left)."""
    g = [cyl("li0", (-0.86, side * 0.497, 0.64), 0.095, 0.03, mat("lidin", (0.12, 0.13, 0.16), 0.5), 28, (PI / 2, 0, 0)), cyl("li1", (-0.86, side * 0.525, 0.64), 0.058, 0.05, mat("capr", (0.94, 0.62, 0.10), 0.4, emit=(1, 0.5, 0.05), strength=0.3), 24, (PI / 2, 0, 0))]
    g.append(box("li2", (-1.00, side * 0.590, 0.64), (0.03, 0.18, 0.20), mat("capd", (0.94, 0.62, 0.10), 0.4, emit=(1, 0.5, 0.05), strength=0.3), 0.01))
    return g


def tri(name, m, s=1.0):
    return prism(name, [(-0.13 * s, 0), (0.09 * s, 0.13 * s), (0.09 * s, -0.13 * s)], 0.05, m, (0, 0, 0), 0.008)


def build(st):
    M = st.M
    O = {}
    amb = mat("amber", (1.0, 0.60, 0.06), 0.4, emit=(1.0, 0.50, 0.02), strength=0.35)
    tm = mat("tyrem", (0.12, 0.12, 0.14), 0.8)
    # ---- at the pump
    st.set("posto", 6.2, 4.8, (0.62, 0.64, 0.66), (0.50, 0.74, 0.88))
    O["car"], _, _ = car(M, "car", mat("carb", (0.90, 0.30, 0.26), 0.35), tm)
    for o in lid(1):
        o.parent = O["car"]
    q = [box("bl", (-1.29, s * 0.34, 0.60), (0.04, 0.16, 0.12), mat("tail", (0.80, 0.08, 0.08), 0.4), 0.02) for s in (-1, 1)] + [box("pl", (-1.31, 0, 0.42), (0.03, 0.34, 0.12), M["white"], 0.01), prism("rw", [(-0.36, 0.0), (0.36, 0.0), (0.28, 0.26), (-0.28, 0.26)], 0.03, mat("glassb", (0.62, 0.84, 0.92), 0.15), (-0.545, 0, 0.88), 0.01, (-0.45, 0, -PI / 2))]
    for o in q:
        o.parent = O["car"]
    pump(M, (1.22, 0.05, 0), mat("pumpg", (0.16, 0.56, 0.44), 0.5))
    O["hose"] = tube("hose", [(0, 0, 0)] * 25, 0.028, M["dark"])
    O["noz"] = join("noz", [box("n0", (0, 0, 0), (0.09, 0.07, 0.17), mat("nozm", (0.20, 0.62, 0.46), 0.5), 0.02), tube("n1", [(0, -0.02, -0.06), (0, -0.10, -0.12), (0, -0.20, -0.13)], 0.018, mat("steel", (0.72, 0.74, 0.76), 0.4))])
    O["you"] = Boneco(M, you=True, s=0.92)
    O["fr"] = Boneco(M, shirt=1, skin=3, hair=0, s=0.92, cap=mat("pumpg", (0.16, 0.56, 0.44), 0.5))
    # ---- the gauge
    st.set("painel", 5.8, 4.6, (0.30, 0.32, 0.38), (0.22, 0.26, 0.34))
    box("d0", (0, 0.30, 1.40), (2.70, 0.30, 2.60), mat("dash", (0.10, 0.11, 0.14), 0.6), 0.16)
    cyl("d1", (0, 0.12, 1.42), 1.18, 0.05, mat("face", (0.15, 0.17, 0.22), 0.6), 72, (PI / 2, 0, 0))
    ring("d2", (0, 0.09, 1.42), 1.18, 0.05, mat("rim", (0.62, 0.64, 0.68), 0.35), (PI / 2, 0, 0), 72)
    wh = mat("lit", (0.94, 0.94, 0.90), 0.5, emit=(1, 1, 0.95), strength=0.2)
    for k in range(9):
        a = lerp(2.45, 0.69, k / 8)
        o = box("tk", (0.94 * math.cos(a), 0.075, 1.30 + 0.94 * math.sin(a)), (0.17 if k % 4 == 0 else 0.10, 0.02, 0.045), mat("low", (0.94, 0.20, 0.14), 0.4, emit=(1, 0.1, 0.05), strength=0.25) if k < 2 else wh, 0.006)
        o.rotation_euler = (0, -a, 0)
    text("E", (-0.84, 0.07, 1.62), 0.26, wh)
    text("F", (0.84, 0.07, 1.62), 0.26, wh)
    O["needle"] = join("ndl", [prism("nd", [(-0.035, -0.12), (0.035, -0.12), (0.012, 0.82), (-0.012, 0.82)], 0.03, mat("ndm", (0.96, 0.24, 0.16), 0.4, emit=(1, 0.1, 0.05), strength=0.3), (0, 0, 0), 0.004), cyl("nh", (0, -0.01, 0), 0.10, 0.05, M["dark"], 30, (PI / 2, 0, 0))], (0, 0.045, 1.30))
    # the little pump and its arrow
    q = [box("i0", (0, 0, 0), (0.22, 0.03, 0.30), wh, 0.02), box("i1", (0, -0.012, 0.055), (0.13, 0.03, 0.10), mat("face", (0.15, 0.17, 0.22), 0.6), 0.008), box("i2", (0, 0, -0.17), (0.30, 0.03, 0.045), wh, 0.01), tube("i3", [(0.12, 0, -0.10), (0.18, 0, -0.10), (0.19, 0, 0.02), (0.17, 0, 0.12), (0.13, 0, 0.17)], 0.016, wh)]
    join("icon", q, (0.06, 0.07, 0.72))
    O["tri"] = tri("tri", amb, 1.0)
    O["hal"] = ring("hal", (0, 0, 0), 0.30, 0.022, mat("gold", (1.0, 0.80, 0.20), 0.4, emit=(1, 0.7, 0.1), strength=0.3), (PI / 2, 0, 0), 44)
    # ---- two cars, two arrows
    st.set("lados", 5.8, 4.6, (0.62, 0.64, 0.66), (0.98, 0.78, 0.46))
    O["two"] = []
    for i, s in enumerate((-1, 1)):
        r, _, _ = car(M, "car%d" % i, mat(("cara", "carc")[i], ((0.24, 0.52, 0.78), (0.90, 0.30, 0.26))[i], 0.35), tm)
        for o in lid(-s):
            o.parent = r
        for o in [box("bl", (-1.29, y * 0.34, 0.60), (0.04, 0.16, 0.12), mat("tail", (0.80, 0.08, 0.08), 0.4), 0.02) for y in (-1, 1)] + [box("pl", (-1.31, 0, 0.42), (0.03, 0.34, 0.12), M["white"], 0.01), prism("rw", [(-0.36, 0.0), (0.36, 0.0), (0.28, 0.26), (-0.28, 0.26)], 0.03, mat("glassb", (0.62, 0.84, 0.92), 0.15), (-0.545, 0, 0.88), 0.01, (-0.45, 0, -PI / 2))]:
            o.parent = r
        b = join("sig", [box("s0", (0, 0, 0), (0.92, 0.10, 0.50), mat("dash", (0.10, 0.11, 0.14), 0.6), 0.08), join("ic", [box("i0", (0, 0, 0), (0.16, 0.03, 0.22), wh, 0.02), box("i1", (0, -0.012, 0.04), (0.09, 0.03, 0.07), mat("face", (0.15, 0.17, 0.22), 0.6), 0.006), box("i2", (0, 0, -0.125), (0.22, 0.03, 0.035), wh, 0.008)], (0, -0.06, 0))])
        a = tri("t%d" % i, amb, 1.0)
        a.parent = b
        a.location = (s * 0.29, -0.065, 0)
        a.rotation_euler = (0, 0 if s < 0 else PI, 0)
        O["two"].append((r, b, s))
    # ---- 1986, in the rain
    st.set("chuva", 6.2, 4.8, (0.36, 0.40, 0.46), (0.26, 0.34, 0.46), light=0.92)
    old = mat("carold", (0.74, 0.66, 0.44), 0.45)
    P = [(-1.22, 0.30), (-1.24, 0.80), (-0.60, 0.84), (-0.50, 1.24), (0.40, 1.24), (0.56, 0.84), (1.24, 0.80), (1.26, 0.30)]
    q = [prism("o0", P, 0.98, old, bevel=0.05), prism("o1", [(-0.44, 0.88), (-0.38, 1.16), (-0.06, 1.16), (-0.06, 0.88)], 1.0, mat("glassb", (0.62, 0.84, 0.92), 0.15), bevel=0.02), prism("o2", [(0.02, 0.88), (0.02, 1.16), (0.32, 1.16), (0.44, 0.88)], 1.0, mat("glassb", (0.62, 0.84, 0.92), 0.15), bevel=0.02), box("o3", (1.28, 0, 0.40), (0.08, 1.0, 0.12), M["white"], 0.02), box("o4", (-1.26, 0, 0.40), (0.08, 1.0, 0.12), M["white"], 0.02)]
    q += [cyl("ow", (x, s * 0.50, 0.29), 0.29, 0.16, tm, 32, (PI / 2, 0, 0)) for x in (-0.76, 0.76) for s in (-1, 1)] + [cyl("ox", (x, s * 0.585, 0.29), 0.15, 0.02, M["white"], 24, (PI / 2, 0, 0)) for x in (-0.76, 0.76) for s in (-1, 1)]
    q += lid(1)
    join("old", q, (-0.10, 0.45, 0))
    pump(M, (-0.55, -1.05, 0), mat("pumpr", (0.80, 0.30, 0.22), 0.5))
    O["des"] = Boneco(M, you=True, s=0.92)
    O["rn"] = streaks(70, mat("drop", (0.66, 0.84, 0.96), 0.3), 0.30, 0.016)
    for i, (x, y, r) in enumerate(((0.9, -1.4, 0.42), (-1.6, -1.2, 0.30), (1.7, 0.2, 0.34))):
        blob("pud", (x, y, 0.035), (r, r * 0.6, 0.012), mat("pudm", (0.50, 0.64, 0.76), 0.2), 28)
    O["dr"] = [ball("dd", (0, 0, 0), 0.026, mat("drop", (0.66, 0.84, 0.96), 0.3), 12) for _ in range(9)]
    # ---- the note
    st.set("bilhete", 5.8, 4.6, (0.74, 0.52, 0.34), (0.36, 0.60, 0.60))
    O["pap"] = join("pap", [box("n0", (0, 0, 0), (1.42, 0.03, 1.72), mat("paper", (0.97, 0.95, 0.88), 0.9), 0.01), *[box("n1", (-0.02 * (k % 2) - 0.06, -0.022, 0.62 - 0.13 * k), (1.10 - 0.14 * (k % 3), 0.006, 0.030), mat("ink", (0.20, 0.26, 0.42), 0.8), 0.003) for k in range(4)], ring("n2", (0, -0.03, -0.34), 0.36, 0.018, mat("ink", (0.20, 0.26, 0.42), 0.8), (PI / 2, 0, 0), 44), box("n3", (0.05, -0.03, -0.34), (0.15, 0.02, 0.22), mat("ink", (0.20, 0.26, 0.42), 0.8), 0.01)])
    O["ptri"] = tri("ptri", amb, 0.8)
    O["ptri"].parent = O["pap"]
    O["ptri"].location = (-0.17, -0.04, -0.34)
    O["d2"], O["boss"] = Boneco(M, you=True, s=0.90), Boneco(M, shirt=3, skin=0, hair=3, s=0.98)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "posto":
        y = t - T_ASK
        ok = y > 0
        if not ok:                                              # the cap is on the far side of the pump
            O["car"].matrix_basis = T((-0.10, 0.75 - 1.9 * (1 - smooth(t / 1.0)) ** 2, 0)) @ R(PI / 2 + 0.30, 4, "Z")
        else:
            O["car"].matrix_basis = T((0.0, 0.70, 0)) @ R(-PI / 2 + 0.25, 4, "Z")
        g = t - T_GUESS
        O["you"].set((-0.98, -0.95, 0.03), 0.0 if ok or g > 0 else 0.45, armL=(1.9, 0.6) if 1.6 < t < T_GUESS else (0.1, 0.1), armR=(1.9, 0.6) if 1.6 < t < T_GUESS else (0.1, 0.1), look=(0.35 * S(t * 1.8) if g > 0 and not ok else 0.2, 0.0), mouth="smile" if ok else "o" if 1.6 < t < 3.4 else "flat", brow=0.0 if ok else 0.8, t=t, arrow=True, hop=0.06 * abs(S(t * 6)) if ok and y < 1.4 else 0.0)
        fx = 0.0 if ok else 1 - smooth((t - 0.45) / 0.75)                 # he walks in once the car has gone past
        f = O["fr"].set((0.66 + 0.75 * fx, -1.00, 0.03), lerp(-0.35, -1.2, min(1.0, 4 * fx * (1 - fx))), walk=t * 1.9 if 0.01 < fx < 0.99 else None, armR=(0.1, 0.05), armL=(1.25 + 0.05 * S(t * 3), 0.05), look=(-0.35, 0.05), mouth="laugh" if ok else "smile", t=t + 1, arrow=False)
        h = f.hand(0)
        p = h.translation
        O["noz"].matrix_basis = T(p) @ R(-0.35, 4, "Z")
        for o, pts in ((O["hose"], bez([(1.00, -0.14, 1.30), (0.92, -0.45, 0.75), (0.78, -0.85, 0.22), (p.x + 0.16, p.y + 0.02, 0.30), (p.x + 0.02, p.y + 0.03, p.z - 0.05)], 24)),):
            retube(o, [tuple(v) for v in pts])
        return {"pts": {"c": (-0.30, -0.6, 0.98)}, "g": g, "y": y}
    if w == "painel":
        a = t - T_PANEL
        an = lerp(2.32, 2.20, 0.5 + 0.5 * S(t * 2.2))           # nearly empty
        O["needle"].rotation_euler = (0, PI / 2 - an, 0)
        k = pop(a, 1.5, 0.35)
        put(O["tri"], (-0.24, 0.065, 0.72), None, 1.0 + 0.25 * k * (0.5 + 0.5 * S(t * 6)))
        put(O["hal"], (-0.24, 0.04, 0.72), None, k * (1 + 0.06 * S(t * 6)))
        return {"pts": {"t": (-0.24, -0.1, 0.32)}, "a": a}
    if w == "lados":
        a = t - T_SIDE
        for r, b, s in O["two"]:
            q = 0.0 if s < 0 else 1.5
            r.matrix_basis = T((s * 0.69, 0.35, 0)) @ R(PI / 2 - s * 0.45, 4, "Z") @ cena.Matrix.Scale(0.66 * max(1e-4, pop(a, 0.05 + q, 0.35)), 4)
            put(b, (s * 0.66, 0.0, 1.62 + 0.02 * S(t * 3)), None, max(1e-4, pop(a, 0.3 + q, 0.35)) * 1.05)
        return {"pts": {"l": (-0.69, -0.8, 1.06), "r": (0.69, -0.8, 1.06)}, "a": a}
    if w == "chuva":
        a = t - T_RAIN
        rain(O["rn"], t, -1.7, 1.7, -1.6, 1.8, 0.05, 3.4, 6.5)
        # he gets out on the pump's side, sees no cap, walks round the car
        P = [(0.0, (0.45, -1.10)), (1.8, (0.45, -1.10)), (3.0, (1.48, -0.70)), (4.2, (1.55, 0.55)), (5.2, (1.10, 1.45)), (9, (1.10, 1.45))]
        i = max(j for j in range(len(P) - 1) if P[j][0] <= max(0.0, a))
        (t0, p0), (t1, p1) = P[i], P[i + 1]
        u = min(1.0, max(0.0, (a - t0) / (t1 - t0)))
        x, y = lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u)
        go = p0 != p1 and a > 1.8
        d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        me = O["des"].set((x, y, 0.03), math.atan2(p1[0] - p0[0], -(p1[1] - p0[1])) if go else (0.0 if a < 2 else -1.1), walk=u * d if go else None, armL=(2.2, 0.35) if a > 0.8 else (0.1, 0.05), armR=(2.2, 0.35) if a > 0.8 else (0.1, 0.05), mouth="sad", brow=0.7, t=t, arrow=True, look=(0, -0.1))
        for i, o in enumerate(O["dr"]):
            r = random.Random(i)
            z = (r.random() + t * 1.6) % 1
            put(o, (x + r.uniform(-0.24, 0.24), y - 0.22, 1.0 - 0.85 * z), None, 1.0)
        return {"pts": {"d": me.top(0.72)}, "a": a}
    if w == "bilhete":
        a = t - T_NOTE
        put(O["pap"], (0, 0.45, 1.46), (-0.05, 0.04, 0), max(1e-4, pop(a, 0.1, 0.4)))
        put(O["ptri"], None, None, max(1e-4, pop(a, 1.2, 0.3)) * (1 + 0.12 * S(t * 6)))
        O["d2"].set((-0.86, -0.85, 0.03), 0.35, armR=(1.5, 0.3), armL=(0.1, 0.1), mouth="smile", t=t, arrow=True)
        O["boss"].set((0.86, -0.85, 0.03), -0.35, armL=(2.5, 0.2) if a > 2.6 else (0.2, 0.1), armR=(0.2, 0.1), look=(-0.2, 0.1 * S(t * 5) if a > 2.6 else 0.12), mouth="laugh" if a > 2.6 else "flat", t=t + 2, arrow=False)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "posto":
        if row["y"] > 0:
            return ("ESQUERDA OU DIREITA?", None, GOLD, INK, 54)
        return ("LADO ERRADO!", None, RED, CREAM, 64) if row["g"] < 0 else (["DESCER E OLHAR?", "PERGUNTAR AO PASSAGEIRO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 50)
    if w == "painel":
        return ("QUASE SEM GASOLINA", None, RED, CREAM, 54) if row["a"] < 1.6 else ("ESSA SETINHA!", None, GOLD, INK, 64)
    if w == "lados":
        return ("ESQUERDA", None, GOLD, INK, 66) if row["a"] < 1.6 else ("DIREITA", None, GOLD, INK, 66) if row["a"] < 3.4 else ("PONTA = TAMPA", None, TEAL, CREAM, 64)
    if w == "chuva":
        return ("1986", "ENSOPADO NO POSTO", CREAM, INK)
    return ("1986", "UM BILHETE", CREAM, INK) if row["a"] < 2.8 else ("1989", "JÁ NOS CARROS NOVOS", TEAL, CREAM)


EP = dict(
    end=END, title=("PRA QUE SERVE ESSA", "SETINHA NO PAINEL?"), counter=counter, fstop=3.6,
    shots=[(0, "posto", (0.05, 0, 1.18), 5.0, -9, 13), (T_GUESS, "posto", (0.02, 0, 1.16), 4.7, -3, 12), (T_PANEL, "posto", (0.02, 0, 1.14), 4.5, 3, 11), (T_PANEL, "painel", (0, 0, 1.40), 4.6, -4, 4, "cut"), (T_PANEL + 1.2, "painel", (0, 0, 1.38), 4.5, -2, 4), (T_PANEL + 2.2, "painel", (-0.10, 0, 0.86), 2.5, 0, 3), (T_SIDE, "painel", (-0.10, 0, 0.88), 2.3, 3, 3), (T_SIDE, "lados", (0, 0, 1.08), 4.6, -3, 9, "cut"), (T_RAIN, "lados", (0, 0, 1.08), 4.4, 3, 9),
           (T_RAIN, "chuva", (0.30, 0, 1.12), 5.0, 4, 14, "cut"), (T_RAIN + 1.8, "chuva", (0.30, 0, 1.12), 4.9, 6, 15), (T_NOTE, "chuva", (0.75, 0, 1.12), 4.7, 14, 18), (T_NOTE, "bilhete", (0, 0, 1.24), 4.6, -4, 7, "cut"), (T_ASK, "bilhete", (0, 0, 1.24), 4.4, 3, 7), (T_ASK, "posto", (0.0, 0, 1.16), 4.8, 4, 12, "cut"), (T_CARD - 0.1, "posto", (0.0, 0, 1.16), 4.7, -3, 12), (T_CARD + 1.2, "posto", (0, 0, 0.75), 7.6, -3, 11)],
    caps=[(0.0, "PAROU NA BOMBA…"), (1.6, "E A TAMPA É DO OUTRO LADO", RED, CREAM), (T_GUESS, "COMO SABER ANTES DE PARAR?"), (T_PANEL, "OLHA AQUI NO PAINEL"), (T_PANEL + 1.6, "TÁ VENDO ESSA SETINHA?", GOLD, INK), (T_PANEL + 3.8, "ELA APONTA PRO LADO DA TAMPA", TEAL, CREAM), (T_SIDE, "SETA PRA ESQUERDA: TAMPA ALI"), (T_SIDE + 1.6, "SETA PRA DIREITA: TAMPA LÁ", GOLD, INK), (T_SIDE + 3.5, "NUNCA MAIS PARE DO LADO ERRADO"), (T_RAIN, "A IDEIA NASCEU NA CHUVA"), (T_RAIN + 1.8, "UM DESIGNER PAROU DO LADO ERRADO", RED, CREAM), (T_RAIN + 4.0, "E DEU A VOLTA. ENSOPADO", GOLD, INK), (T_NOTE, "ELE ESCREVEU UM BILHETE PRO CHEFE"), (T_NOTE + 2.8, "TRÊS ANOS DEPOIS, TAVA NO CARRO", GOLD, INK), (T_ASK, "E NO CARRO DA SUA CASA?"), (T_ASK + 1.7, "APOSTE UM LADO E VÁ OLHAR!", GOLD, INK)],
    tags=[(1.7, T_GUESS, "c", "TAMPA", GOLD, INK, 0, 34), (T_SIDE + 0.6, T_RAIN, "l", "ESQUERDA", GOLD, INK, 0, 30), (T_SIDE + 2.1, T_RAIN, "r", "DIREITA", GOLD, INK, 0, 30)],
    card=(T_CARD, [(GOLD, "A SETINHA", "fica do lado da bombinha no painel"), (TEAL, "ONDE ELA APONTA", "é o lado da tampa do tanque"), (RED, "1986, NA CHUVA", "um designer ensopado teve a ideia")], "PRÓXIMO: POR QUE O CACHORRO INCLINA A CABEÇA?"),
    cues=[(0.9, "squeak.wav", 0.35), (1.7, "clonk.wav", 0.35), (T_GUESS, "squeak.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_PANEL + 1.6, "ding.wav", 0.45), (T_PANEL + 3.8, "sparkle.wav", 0.35), (T_SIDE + 0.1, "puff.wav", 0.3), (T_SIDE + 0.5, "ding.wav", 0.35), (T_SIDE + 1.6, "puff.wav", 0.3), (T_SIDE + 2.0, "ding.wav", 0.35), (T_RAIN, "rain_short.wav", 0.4), (T_RAIN + 2.2, "splash.wav", 0.3), (T_RAIN + 4.2, "splash.wav", 0.3), (T_NOTE + 0.1, "puff.wav", 0.3), (T_NOTE + 1.2, "ding.wav", 0.35), (T_NOTE + 2.8, "power-up.wav", 0.35), (T_ASK, "ding.wav", 0.4), (T_ASK + 1.7, "boing.wav", 0.3), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

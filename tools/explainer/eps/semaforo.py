"""CuboLab EP140: "Por que o semáforo é verde, amarelo e vermelho?" (it comes from the railway). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pneu import car  # noqa: E402

END = 42.0
T_GUESS, T_TRAIN, T_WHITE, T_BREAK, T_FIX, T_YEL, T_DET, T_ASK, T_CARD = 4.0, 7.6, 11.4, 15.0, 20.4, 24.0, 27.8, 32.6, 36.8
CR, CY, CG, CW = (0.96, 0.16, 0.14), (1.0, 0.74, 0.10), (0.16, 0.82, 0.36), (0.98, 0.96, 0.88)


def lamp_mat(name, c):
    m = mat(name, tuple(0.22 * q + 0.05 for q in c), 0.45, emit=c, strength=0.0)
    n = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
    return m, n


def glow(node, c, k):
    """How strongly a lamp shines, 0..1, and in which colour."""
    b = [lerp(0.22 * q + 0.05, q, k) for q in c]
    node.inputs["Base Color"].default_value = (*b, 1)
    node.inputs["Emission Color"].default_value = (*c, 1)
    node.inputs["Emission Strength"].default_value = (0.75 if c == CW else 0.30) * k


def light(M, name, n=3, pole=1.7):
    """A traffic light with n lamps, foot at z 0. Returns (root, [nodes from the top])."""
    d, y = mat("box", (0.16, 0.18, 0.20), 0.5), mat("boxy", (0.96, 0.74, 0.20), 0.5)
    h = 0.52 * n + 0.14
    q = [cyl("p", (0, 0, pole / 2), 0.075, pole, d, 20), cyl("f", (0, 0, 0.05), 0.24, 0.10, d, 28), box("b", (0, 0, pole + h / 2), (0.60, 0.34, h), y, 0.08)]
    N = []
    for i in range(n):
        z = pole + h - 0.33 - 0.52 * i
        m, nd = lamp_mat(f"{name}{i}", (CR, CY, CG)[i])
        q += [cyl("l", (0, -0.165, z), 0.205, 0.05, m, 36, (PI / 2, 0, 0)), tube("v", [(0.225 * math.cos(a), -0.26, z + 0.225 * math.sin(a)) for a in [PI * k / 14 for k in range(15)]], 0.022, d)]
        N.append(nd)
    return join(name, q), N


def loco(M):
    """A little steam engine, wheels on z 0, facing +x."""
    g, k, b, r = mat("lg", (0.16, 0.46, 0.44), 0.4), mat("lk", (0.14, 0.15, 0.17), 0.5), mat("lb", (0.94, 0.72, 0.28), 0.3), mat("lr", (0.84, 0.24, 0.20), 0.5)
    q = [cyl("b", (0.25, 0, 0.62), 0.27, 1.15, g, 36, (0, PI / 2, 0)), cyl("b1", (0.84, 0, 0.62), 0.285, 0.08, k, 36, (0, PI / 2, 0)), box("c", (-0.55, 0, 0.78), (0.52, 0.62, 0.86), g, 0.05), box("r", (-0.55, 0, 1.24), (0.64, 0.74, 0.08), k, 0.03), box("w", (-0.55, -0.32, 0.92), (0.28, 0.02, 0.28), mat("glassb", (0.62, 0.84, 0.92), 0.15), 0.02), lathe("ch", [(0.0, 0.0), (0.075, 0.0), (0.075, 0.22), (0.13, 0.36), (0.0, 0.36)], k, (0.62, 0, 0.84), 24), blob("dm", (0.18, 0, 0.90), (0.12, 0.12, 0.10), b, 20), box("fr", (0.05, 0, 0.30), (1.75, 0.50, 0.12), r, 0.03), prism("cw", [(0.90, 0.30), (0.90, 0.06), (1.14, 0.06)], 0.50, r, (0, 0, 0), 0.02), ball("hl", (0.92, 0, 0.66), 0.075, mat("lamp", (1.0, 0.92, 0.62), 0.3, emit=(1, 0.9, 0.5), strength=0.6), 18)]
    q += [ring("bd", (x, 0, 0.62), 0.277, 0.022, b, (0, PI / 2, 0), 40) for x in (0.0, 0.42)]
    W = []
    for x in (-0.55, -0.02, 0.50):
        for s in (-1, 1):
            e = join("wh", [cyl("w0", (0, 0, 0), 0.21, 0.07, k, 28, (PI / 2, 0, 0)), cyl("w1", (0, s * 0.04, 0), 0.055, 0.03, b, 16, (PI / 2, 0, 0)), box("w2", (0, s * 0.036, 0), (0.05, 0.02, 0.34), r, 0.008)])
            e.location = (x, s * 0.29, 0.21)
            W.append(e)
    return join("loco", q + W), W


def build(st):
    M = st.M
    O = {}
    as_ = mat("asph", (0.34, 0.36, 0.40), 0.9)
    # ---- the street
    st.set("rua", 5.8, 4.6, (0.62, 0.66, 0.60), (0.56, 0.76, 0.86))
    box("rd", (0, -0.35, 0.012), (5.8, 1.7, 0.024), as_, 0.0)
    for i in range(6):
        box("ln", (-2.5 + i, -0.35, 0.027), (0.5, 0.07, 0.008), M["white"], 0.0)
    for i, (x, h, c) in enumerate(((-1.7, 1.9, (0.90, 0.62, 0.46)), (-0.6, 2.4, (0.94, 0.84, 0.62)), (1.9, 2.1, (0.72, 0.62, 0.74)))):
        q = [box("bd", (x, 1.7, h / 2), (0.96, 0.5, h), mat("bld%d" % i, c, 0.85), 0.03)]
        q += [box("wn", (x - 0.24 + 0.24 * a, 1.44, 0.6 + 0.42 * b), (0.13, 0.02, 0.22), mat("winb", (0.36, 0.52, 0.62), 0.3), 0.01) for a in range(3) for b in range(int((h - 0.6) / 0.42))]
        merge("bl", q)
    O["sm"], O["n"] = light(M, "sema", 3, 0.96)
    O["sm"].location = (0.34, 0.62, 0.02)
    O["car"], O["W"], _ = car(M, "car", M["accent"], M["dark"])
    O["car2"], O["W2"], _ = car(M, "car2", mat("carr", (0.92, 0.44, 0.30), 0.35), M["dark"])
    O["you"] = Boneco(M, you=True, s=0.85)
    # ---- the railway, at night
    st.set("trem", 6.2, 4.6, (0.40, 0.46, 0.38), (0.15, 0.20, 0.35))
    for i in range(16):
        box("sl", (-3.0 + 0.40 * i, -0.2, 0.035), (0.13, 0.95, 0.06), mat("slp", (0.40, 0.28, 0.19), 0.9), 0.01)
    for s in (-1, 1):
        box("ra", (0, -0.2 + s * 0.29, 0.085), (6.2, 0.06, 0.06), mat("rail", (0.66, 0.68, 0.72), 0.3), 0.01)
    for i in range(18):
        ball("st", (-2.8 + 5.6 * ((i * 0.618) % 1), 1.9, 1.6 + 2.2 * ((i * 0.381) % 1)), 0.020, M["white"], 8)
    O["lo"], O["LW"] = loco(M)
    O["smk"] = [blob("sk", (0, 0, 0), (0.14, 0.12, 0.12), mat("smoke", (0.80, 0.82, 0.86), 0.95), 14) for _ in range(12)]
    # the post with its one lamp
    pw = mat("post", (0.86, 0.84, 0.78), 0.6)
    join("po", [cyl("p0", (0, 0, 1.15), 0.06, 2.3, pw, 18), cyl("p1", (0, 0, 0.05), 0.18, 0.10, pw, 24), box("p2", (0, 0, 2.52), (0.62, 0.30, 0.62), mat("box", (0.16, 0.18, 0.20), 0.5), 0.06), ball("p3", (0, 0, 2.90), 0.07, pw, 14)]).location = (0.86, 0.55, 0.03)
    m, O["ln"] = lamp_mat("tl", CR)
    O["bulb"] = cyl("bu", (0.86, 0.385, 2.55), 0.215, 0.05, m, 40, (PI / 2, 0, 0))
    O["gls"] = [prism("gl", P, 0.035, glass("rglass", (0.95, 0.12, 0.10), 0.80), (0, 0, 0), 0.004) for P in ([(0, 0), (0.20, 0.03), (0.12, 0.17), (0.0, 0.20)], [(0, 0), (0.0, 0.20), (-0.13, 0.16), (-0.20, 0.02)], [(0, 0), (-0.20, 0.02), (-0.15, -0.13), (-0.02, -0.20)], [(0, 0), (-0.02, -0.20), (0.15, -0.14), (0.20, 0.03)])]
    O["bar"] = join("bar", [box("b0", (0, 0, 0.5), (0.12, 1.3, 0.16), mat("nor", (0.92, 0.22, 0.20), 0.4), 0.03), *[box("b1", (0, s * 0.5, 0.24), (0.10, 0.10, 0.48), M["white"], 0.02) for s in (-1, 1)]])
    O["dv"] = Boneco(M, shirt=3, s=0.62, cap=M["dark"])
    # ---- the three words of the railway
    st.set("quadro", 5.8, 4.6, (0.82, 0.76, 0.66), (0.30, 0.36, 0.42))
    O["q"] = []
    for i in range(3):
        m, n = lamp_mat("qd%d" % i, (CR, CW, CG)[i])
        o = join("qd", [box("q0", (0, 0.05, 0), (0.70, 0.22, 0.70), mat("box", (0.16, 0.18, 0.20), 0.5), 0.07), cyl("q1", (0, -0.07, 0), 0.265, 0.05, m, 44, (PI / 2, 0, 0))])
        O["q"].append((o, n))
    m, n = lamp_mat("qd3", CY)
    O["q"].append((join("qd", [box("q0", (0, 0.05, 0), (0.70, 0.22, 0.70), mat("box", (0.16, 0.18, 0.20), 0.5), 0.07), cyl("q1", (0, -0.07, 0), 0.265, 0.05, m, 44, (PI / 2, 0, 0))]), n))
    O["x"] = [box("n0", (0, 0, 0), (0.11, 0.06, 0.86), mat("nor", (0.92, 0.22, 0.20), 0.4), 0.02) for _ in (0, 1)]
    # ---- Detroit, 1920: a tower in the middle of the crossing
    st.set("detroit", 5.8, 4.6, (0.66, 0.60, 0.50), (0.80, 0.72, 0.56))
    box("rd", (0, -0.3, 0.012), (5.8, 1.9, 0.024), mat("brk", (0.56, 0.42, 0.36), 0.9), 0.0)
    for i, (x, h, c) in enumerate(((-1.8, 2.3, (0.62, 0.36, 0.30)), (-0.7, 1.8, (0.76, 0.62, 0.46)), (0.6, 2.5, (0.56, 0.48, 0.44)), (1.8, 1.9, (0.70, 0.44, 0.34)))):
        q = [box("bd", (x, 1.7, h / 2), (1.0, 0.5, h), mat("bdd%d" % i, c, 0.85), 0.03)]
        q += [box("wn", (x - 0.26 + 0.26 * a, 1.44, 0.6 + 0.42 * b), (0.14, 0.02, 0.24), mat("winc", (0.94, 0.86, 0.60), 0.4), 0.01) for a in range(3) for b in range(int((h - 0.6) / 0.42))]
        merge("bl", q)
    O["dt"], O["dn"] = light(M, "detr", 3, 0.96)
    O["dt"].location = (0.0, 0.62, 0.02)
    O["pol"] = Boneco(M, shirt=mat("navyc", (0.16, 0.22, 0.42), 0.8), s=0.92, cap=mat("navyc", (0.16, 0.22, 0.42), 0.8))
    box("ped", (-0.86, 0.74, 0.29), (0.80, 0.56, 0.53), mat("slp", (0.40, 0.28, 0.19), 0.9), 0.03)
    O["old"] = []
    for i, c in enumerate(((0.18, 0.20, 0.24), (0.42, 0.16, 0.16))):
        b, k = mat("old%d" % i, c, 0.35), M["dark"]
        W = []
        for x in (-0.55, 0.62):
            for s in (-1, 1):
                e = join("ow", [ring("o0", (0, 0, 0), 0.22, 0.045, k, (PI / 2, 0, 0), 32), *[box("o1", (0, 0, 0), (0.03, 0.03, 0.40), mat("spoke", (0.90, 0.80, 0.56), 0.5), 0.004) for _ in (0,)], *[prism("o2", [(-0.20, 0.014), (0.20, 0.014), (0.20, -0.014), (-0.20, -0.014)], 0.028, mat("spoke", (0.90, 0.80, 0.56), 0.5), (0, 0.003, 0), 0.002)]])
                e.location = (x, s * 0.40, 0.26)
                W.append(e)
        r = join("oldc", [box("b0", (-0.25, 0, 0.62), (0.92, 0.66, 0.42), b, 0.06), box("b1", (0.55, 0, 0.55), (0.62, 0.46, 0.34), b, 0.07), box("b2", (-0.25, 0, 1.22), (1.02, 0.74, 0.07), k, 0.03), *[box("b3", (x, s * 0.31, 1.02), (0.05, 0.05, 0.40), k, 0.01) for x in (-0.68, 0.18) for s in (-1, 1)], *[ball("b4", (0.88, s * 0.18, 0.62), 0.07, mat("lamp", (1.0, 0.92, 0.62), 0.3, emit=(1, 0.9, 0.5), strength=0.6), 16) for s in (-1, 1)], box("b5", (0.05, 0, 0.30), (1.7, 0.60, 0.07), k, 0.02), *W])
        O["old"].append((r, W))
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "rua":
        y = t - T_ASK
        c = (t % 4.2) if y < 0 else (y + 1.2) % 4.2
        k = (1.0 if c > 2.7 else 0.0, 1.0 if 1.8 < c <= 2.7 else 0.0, 1.0 if c <= 1.8 else 0.0)       # green, yellow, red
        for n, q, v in zip(O["n"], (CR, CY, CG), k):
            glow(n, q, v)
        x = -3.4 + 3.1 * smooth((c - 1.9) / 1.0) if c > 1.8 else 0.0
        go = smooth(c / 1.5)
        X1 = -0.80 + 4.2 * go * go if c <= 1.8 else lerp(-3.9, -0.80, 1 - (1 - min(1.0, (c - 1.8) / 1.6)) ** 2)
        O["car"].matrix_basis = T((X1, -0.35, 0.03)) @ cena.Matrix.Scale(0.62, 4)
        for q in O["W"]:
            q.rotation_euler = (0, X1 / 0.19, 0)
        put(O["car2"], (0, 0, -9), None, 0.0)
        O["you"].set((1.00, 0.55, 0.03), -0.25, armR=(1.6, 0.5) if c > 1.8 else (0.2, 0.1), look=(-0.4, 0.15) if y < 0 else (0, 0), mouth="smile", t=t, arrow=True)
        return {"pts": {"a": (1.22, 0.2, 2.35)}, "g": t - T_GUESS, "y": y, "c": c}
    if w == "trem":
        a, b, d = t - T_TRAIN, t - T_WHITE, t - T_BREAK
        brk = d > 1.0
        if d < 0:
            red = 1.0 if (a < 1.9) else 0.0
            col = CR if a < 1.9 else CW
            x = -0.62 if a < 2.0 else lerp(-0.62, 4.6, smooth((a - 2.0) / 2.0) ** 1.6)
            if a < 0.8:
                x = lerp(-3.6, -0.62, 1 - (1 - a / 0.8) ** 2)
        else:
            col = CR if not brk else CW
            x = -3.4 if d < 1.8 else lerp(-3.4, -0.42, min(1.0, (d - 1.8) / 1.9))
        glow(O["ln"], col, 1.0)
        O["lo"].matrix_basis = T((x, -0.2, 0.12)) @ cena.Matrix.Scale(0.95, 4)
        for q in O["LW"]:
            q.rotation_euler = (0, x / 0.20, 0)
        for i, o in enumerate(O["smk"]):
            u = (t * 0.9 + i / 12) % 1
            put(o, (x + 0.60 - 0.75 * u, -0.2, 1.35 + 0.85 * u), None, (0.5 + 1.1 * u) * smooth((1 - u) / 0.22) if abs(x) < 3.0 else 0.0)
        for i, o in enumerate(O["gls"]):                          # the red glass in front of the lamp: whole, then it falls
            u = max(0.0, d - 1.0 - 0.03 * i)
            ox = 0.86 + (0.25 * (1 if i in (0, 3) else -1)) * u
            put(o, (ox, 0.335 - 0.3 * u, 2.55 - 2.6 * u * u) if d > 0 else (0.86, 0.335, 2.55), (0, 3 * u * (1 if i % 2 else -1), 0), 1.05 if (d > 0 and 2.55 - 2.6 * u * u > 0.1) else 0.0)
        put(O["bar"], (1.10, -0.2, 0.05), None, 1.0 if d > 0 else 0.0)
        late = d - 3.7
        O["dv"].set((x - 0.52, -0.62, 0.95) if d < 0 else (x - 0.52, -0.62, 0.95), 0.0 if late < 0 else 0.8, s=0.0)
        return {"pts": {"l": (0.86, -0.3, 1.98), "t": (min(0.6, x), -0.6, 1.95)}, "a": a, "b": b, "d": d}
    if w == "quadro":
        f, yv = t - T_FIX, t - T_YEL
        a = t - T_WHITE
        early = a < 3.7
        cols = (CR, CW, CG, CY)
        if early:
            xs, on = ((0, 2.62), (0, 1.82), (0, 1.02), (0, -9)), (pop(a, 0.2, 0.3), pop(a, 1.2, 0.3), pop(a, 2.2, 0.3), 0.0)
        else:
            m = smooth((f - 1.0) / 0.6)
            xs = ((0, 2.62), (lerp(0, -2.4, m), 1.82), (0, 1.02), (0, 1.82))
            on = (1.0, 1.0 if m < 0.98 else 0.0, 1.0, pop(yv, 0.4, 0.35))
        for (o, n), c, (x, z), k in zip(O["q"], cols, xs, on):
            put(o, (x - 0.55, 0.1, z), None, k)
            glow(n, c, 1.0)
        for i, o in enumerate(O["x"]):
            m = smooth((f - 1.0) / 0.6)
            put(o, (lerp(0, -2.4, m) - 0.55, -0.12 - 0.05 * i, 1.82), (0, PI / 4 if i else -PI / 4, 0), pop(f, 0.35, 0.2) if (not early and m < 0.98) else 0.0)
        return {"pts": {"r": (0.42, -0.2, 2.62), "m": (0.42, -0.2, 1.82), "g": (0.42, -0.2, 1.02)}, "f": f, "yv": yv, "a": a, "early": early}
    if w == "detroit":
        a = t - T_DET
        c = a % 3.6
        k = (1.0 if c > 2.4 else 0.0, 1.0 if 1.6 < c <= 2.4 else 0.0, 1.0 if c <= 1.6 else 0.0)
        for n, q, v in zip(O["dn"], (CR, CY, CG), k):
            glow(n, q, v)
        O["pol"].set((-0.86, 0.72, 0.56), 0.25, armL=(0.2, 0.2), armR=(2.4, 0.3) if c > 1.6 else (0.2, 0.2), look=(0.25, 0.15), mouth="smile", t=t, arrow=False)
        for i, (r, W) in enumerate(O["old"]):
            sd = 1 if i == 0 else -1
            u = a * 0.42 + 0.5 * i
            x = lerp(-3.6, 3.6, u % 1)
            r.matrix_basis = T((x * sd, -0.72 if i == 0 else 0.02, 0.03)) @ R(0 if i == 0 else PI, 4, "Z") @ cena.Matrix.Scale(0.80, 4)
            for q in W:
                q.rotation_euler = (0, x / 0.2, 0)
        return {"pts": {"d": (0.0, -0.3, 1.18)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "rua":
        if row["y"] > 0:
            return ("AMARELO: PARA OU ACELERA?", None, GOLD, INK, 46)
        if row["g"] > 0:
            return (["SORTEIO?", "GOSTO DO PINTOR?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 60)
        return ("VAI!", None, TEAL, CREAM) if row["c"] <= 1.8 else ("ATENÇÃO…", None, GOLD, INK) if row["c"] <= 2.7 else ("PAROU!", None, RED, CREAM)
    if w == "trem":
        if row["d"] < 0:
            return ("VERMELHO: PARE", None, RED, CREAM, 60) if row["a"] < 1.9 else ("BRANCO: PODE IR", None, CREAM, INK, 60)
        return ("DEVIA SER VERMELHO…", None, RED, CREAM, 52) if row["d"] < 1.0 else ("O TREM VÊ BRANCO!", None, CREAM, INK, 56) if row["d"] < 3.6 else ("UFA! QUASE!", None, GOLD, INK, 62)
    if w == "quadro":
        if row["early"]:
            return ("O CÓDIGO DOS TRENS", None, CREAM, INK, 54)
        return ("ADEUS, BRANCO", None, RED, CREAM, 60) if row["yv"] < 0 else ("O CÓDIGO NOVO", None, TEAL, CREAM, 60)
    return ("DETROIT, 1920", "O 1º DE 3 CORES PARA CARROS", GOLD, INK, 60)


EP = dict(
    end=END, title=("POR QUE O SEMÁFORO É", "VERDE, AMARELO E VERMELHO?"), counter=counter, fstop=3.3,
    shots=[(0, "rua", (0.0, 0, 1.55), 4.7, -4, 6), (T_TRAIN, "rua", (0.10, 0, 1.70), 4.3, 4, 6), (T_TRAIN, "trem", (0.0, 0, 1.55), 4.8, -4, 6, "cut"), (T_WHITE, "trem", (0.05, 0, 1.60), 4.5, 3, 6), (T_WHITE, "quadro", (0, 0, 1.75), 4.5, -4, 5, "cut"), (T_BREAK, "quadro", (0, 0, 1.75), 4.2, 4, 5), (T_BREAK, "trem", (0.35, 0, 1.75), 4.1, 3, 6, "cut"), (T_BREAK + 1.8, "trem", (0.10, 0, 1.55), 4.8, -2, 6), (T_FIX, "trem", (0.10, 0, 1.50), 4.6, -4, 6),
           (T_FIX, "quadro", (0, 0, 1.75), 4.4, 4, 5, "cut"), (T_DET, "quadro", (0, 0, 1.75), 4.1, -4, 5), (T_DET, "detroit", (0.0, 0, 1.55), 4.8, -4, 6, "cut"), (T_ASK, "detroit", (0.0, 0, 1.60), 4.4, 4, 6), (T_ASK, "rua", (0.0, 0, 1.55), 4.7, 4, 6, "cut"), (T_CARD - 0.1, "rua", (0.0, 0, 1.55), 4.5, -3, 6), (T_CARD + 1.2, "rua", (0, 0, 1.0), 7.6, -3, 6)],
    caps=[(0.0, "TODO MUNDO SABE ESSE CÓDIGO"), (2.0, "MAS QUEM ESCOLHEU AS CORES?", GOLD, INK), (T_GUESS, "NÃO FORAM OS CARROS"), (T_TRAIN, "FORAM OS TRENS"), (T_TRAIN + 1.9, "E O SINAL DE IR ERA BRANCO", RED, CREAM), (T_WHITE, "VERMELHO: PARE"), (T_WHITE + 1.2, "BRANCO: PODE IR"), (T_WHITE + 2.2, "VERDE: VÁ COM CUIDADO", GOLD, INK), (T_BREAK, "ATÉ QUE O VIDRO VERMELHO QUEBROU", RED, CREAM), (T_BREAK + 1.8, "E A LUZ DE PARE FICOU… BRANCA", GOLD, INK), (T_FIX, "O BRANCO FOI DEMITIDO", RED, CREAM), (T_FIX + 1.8, "O VERDE VIROU: PODE IR"), (T_YEL, "E NO MEIO ENTROU O AMARELO"), (T_YEL + 1.9, "PRA AVISAR: VAI MUDAR!", GOLD, INK), (T_DET, "OS CARROS COPIARAM OS TRENS"), (T_DET + 2.0, "UM POLICIAL MONTOU ESTE AQUI", GOLD, INK), (T_ASK, "E NO AMARELO, O QUE VOCÊS FAZEM?"), (T_ASK + 2.0, "A VERDADE NOS COMENTÁRIOS…", GOLD, INK)],
    tags=[(T_WHITE + 0.3, T_BREAK, "r", "PARE", RED, CREAM, 0, 40), (T_WHITE + 1.3, T_BREAK, "m", "PODE IR", CREAM, INK, 0, 38), (T_WHITE + 2.3, T_BREAK, "g", "CUIDADO", TEAL, CREAM, 0, 38), (T_FIX + 0.1, T_DET, "r", "PARE", RED, CREAM, 0, 40), (T_FIX + 1.8, T_DET, "g", "PODE IR", TEAL, CREAM, 0, 38), (T_YEL + 0.5, T_DET, "m", "VAI MUDAR", GOLD, INK, 0, 36)],
    card=(T_CARD, [(RED, "O CÓDIGO VEIO DOS TRENS", "e o sinal de ir era branco"), (GOLD, "UM VIDRO QUEBRADO", "vermelho sem vidro parecia branco"), (TEAL, "VERDE VIROU O PODE IR", "e o amarelo entrou no meio")], "PRÓXIMO: DE ONDE VEM O FRIOZINHO NA BARRIGA?"),
    cues=[(0.1, "ding.wav", 0.35), (1.8, "ding.wav", 0.3), (2.7, "squeak.wav", 0.35), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_TRAIN, "shofar_short.wav", 0.3), (T_TRAIN + 0.6, "squeak.wav", 0.3), (T_TRAIN + 1.9, "ding.wav", 0.4), (T_TRAIN + 2.2, "puff.wav", 0.4), (T_TRAIN + 2.8, "puff.wav", 0.35), (T_WHITE + 0.2, "clink.wav", 0.4), (T_WHITE + 1.2, "clink.wav", 0.4), (T_WHITE + 2.2, "clink.wav", 0.4), (T_BREAK + 1.0, "clonk_big.wav", 0.35), (T_BREAK + 1.05, "chains_fall.wav", 0.35), (T_BREAK + 1.8, "puff.wav", 0.35), (T_BREAK + 2.4, "puff.wav", 0.35), (T_BREAK + 3.2, "squeak.wav", 0.55), (T_BREAK + 3.7, "boing.wav", 0.35), (T_FIX + 0.35, "clonk.wav", 0.45), (T_FIX + 1.0, "slide-down.wav", 0.4), (T_YEL + 0.4, "ding.wav", 0.45), (T_DET, "crowd_walk.wav", 0.15), (T_DET + 1.6, "ding.wav", 0.3), (T_ASK, "ding.wav", 0.3), (T_ASK + 2.0, "boing.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

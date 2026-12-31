"""CuboLab EP159: "Por que o navio não afunda?" (mostly air). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_SAME, T_PUSH, T_AIR, T_LOAD, T_ASK, T_CARD = 4.2, 7.8, 14.4, 20.4, 26.4, 32.4, 36.8


def hull(name, L, W, H, m, red, k=1.0):
    """A ship's hull along x, open on top; returns one object (keel at z = 0)."""
    vs, fs = [], []
    n = 24
    for i in range(n + 1):
        u = i / n
        x = lerp(-L / 2, L / 2, u)
        b = min(1.0, 3.4 * u + 0.62) * min(1.0, 0.04 + 2.6 * (1 - u) ** 0.85)
        x2 = x + (0.10 * L * max(0.0, u - 0.7) / 0.3)             # the bow leans forward at the top
        for (y, z, xx) in ((0.0, 0.0, x), (b * W * 0.40, 0.03 * H, x), (b * W * 0.49, 0.42 * H, lerp(x, x2, 0.4)), (b * W * 0.52, H, x2)):
            vs.append((xx, y, z))
        for (y, z, xx) in ((b * W * 0.52, H, x2), (b * W * 0.49, 0.42 * H, lerp(x, x2, 0.4)), (b * W * 0.40, 0.03 * H, x)):
            vs.append((xx, -y, z))
    r = 7
    for i in range(n):
        for j in range(6):
            fs.append((i * r + j, i * r + (j + 1) % r, (i + 1) * r + (j + 1) % r, (i + 1) * r + j))
    # j order: 0 keel, 1 2 3 one side up, 4 5 6 other side down
    fs = [f for k_, f in enumerate(fs) if k_ % 6 != 3]
    for i in range(n):
        fs.append((i * r + 6, i * r, (i + 1) * r, (i + 1) * r + 6))
        fs.append((i * r + 3, i * r + 4, (i + 1) * r + 4, (i + 1) * r + 3))    # the deck
    fs.append(tuple(range(r)))
    fs.append(tuple(n * r + j for j in range(r - 1, -1, -1)))
    o = mesh(name, vs, fs, m, False)
    return o


def ship(M, name, k=1.0, col=(0.20, 0.32, 0.48)):
    e = empty(name)
    q = [hull("hl", 2.30, 0.66, 0.50, mat("hull", col, 0.45), None), box("wl", (-0.02, 0, 0.20), (2.10, 0.68, 0.035), mat("wline", (0.88, 0.26, 0.20), 0.5), 0.01)]
    wh = M["white"]
    q += [box("d0", (-0.78, 0, 0.66), (0.42, 0.50, 0.34), wh, 0.03), box("d1", (-0.78, 0, 0.93), (0.34, 0.44, 0.22), wh, 0.03), box("d2", (-0.72, 0, 1.08), (0.26, 0.50, 0.09), wh, 0.02), cyl("d3", (-0.98, 0, 1.08), 0.085, 0.34, mat("chim", (0.88, 0.30, 0.22), 0.5), 24)]
    for j in range(2):
        for i in range(3):
            q.append(cyl("w", (-0.90 + 0.12 * i, -0.255 + 0.03 * j, 0.68 + 0.24 * j), 0.030, 0.02, mat("winb", (0.24, 0.40, 0.54), 0.3), 16, (PI / 2, 0, 0)))
    for o in q:
        o.parent = e
    return e


def crate(i, w=0.30):
    c = ((0.90, 0.36, 0.26), (0.98, 0.72, 0.22), (0.24, 0.58, 0.60), (0.36, 0.48, 0.74), (0.52, 0.66, 0.34))[i % 5]
    return join("crt", [box("k0", (0, 0, 0), (w, 0.44, 0.20), mat("crt%d" % (i % 5), c, 0.5), 0.012)] + [box("k1", (-w / 2 + w * (j + 0.5) / 5, -0.222, 0), (0.014, 0.012, 0.17), mat("crtd%d" % (i % 5), tuple(x * 0.72 for x in c), 0.6), 0.002) for j in range(5)])


def wave(o, z, t, x0, x1, y, amp=0.018, n=40):
    retube(o, [(lerp(x0, x1, k / n), y, z + amp * math.sin(k * 0.55 + t * 2.2)) for k in range(n + 1)])


def tank(M, name, x0, x1, y0, y1, z0, z1):
    """An aquarium: glass panes and the water in it."""
    g, fr = glass("tankg", (0.80, 0.94, 0.98), 0.10), mat("tankf", (0.86, 0.88, 0.90), 0.4)
    for x in (x0, x1):
        for y in (y0, y1):
            box("tp", (x, y, (z0 + z1) / 2), (0.05, 0.05, z1 - z0), fr, 0.01)
    for z in (z0, z1):
        box("tr", ((x0 + x1) / 2, y0, z), (x1 - x0 + 0.05, 0.05, 0.05), fr, 0.01)
        box("tr", ((x0 + x1) / 2, y1, z), (x1 - x0 + 0.05, 0.05, 0.05), fr, 0.01)


def build(st):
    M = st.M
    O = {}
    wtr, foam = glass("watg", (0.20, 0.58, 0.80), 0.24), mat("foamm", (0.90, 0.97, 1.0), 0.5)
    # ---- at sea: the ship and the nail
    st.set("mar", 5.8, 4.6, (0.70, 0.62, 0.48), (0.62, 0.84, 0.94))
    O["sh"] = ship(M, "ship")
    O["w1"] = box("wt", (0, 0.10, 0.62), (4.6, 2.5, 1.16), wtr, 0.0)
    O["f1"] = [tube("fo", [(0, 0, 0)] * 41, 0.022, foam) for _ in range(2)]
    steel = mat("steels", (0.30, 0.34, 0.42), 0.3)
    O["nail"] = join("nail", [cyl("n0", (0, 0, 0), 0.034, 0.46, steel, 20), cyl("n1", (0, 0, 0.24), 0.095, 0.035, steel, 26), lathe("n2", [(0.0, -0.13), (0.034, 0.0), (0.0, 0.0)], steel, (0, 0, -0.23), 20)])
    O["bub"] = [ball("bb", (0, 0, 0), 0.034, glass("bubg", (0.92, 0.98, 1.0), 0.55), 14) for _ in range(9)]
    O["you"] = Boneco(M, you=True, s=0.52)
    # ---- the same steel, two shapes
    st.set("tanque", 5.8, 4.6, (0.80, 0.70, 0.56), (0.94, 0.74, 0.48))
    tank(M, "tk", -1.12, 1.12, -0.55, 0.60, 0.06, 1.72)
    O["w2"] = box("wt", (0, 0.02, 0.62), (2.18, 1.08, 1.10), wtr, 0.0)
    O["f2"] = tube("fo", [(0, 0, 0)] * 41, 0.018, foam)
    O["ball"] = ball("stb", (0, 0, 0), 0.20, steel, 34)
    O["bowl"] = lathe("bwl", [(0.0, 0.0), (0.30, 0.02), (0.46, 0.16), (0.52, 0.42), (0.49, 0.42), (0.43, 0.18), (0.28, 0.05), (0.0, 0.03)], steel, (0, 0, 0), 48)
    O["bowl"].scale = (1.0, 0.8, 1.0)
    # ---- the water it pushes away
    st.set("empurra", 5.8, 4.6, (0.80, 0.70, 0.56), (0.26, 0.40, 0.52))
    O["s3"] = ship(M, "ship3")
    box("bas", (0.0, 0.25, 0.42), (2.30, 1.1, 0.74), glass("watg", (0.20, 0.58, 0.80), 0.24), 0.0)
    O["f3"] = tube("fo", [(0, 0, 0)] * 41, 0.018, foam)
    st_ = mat("scale", (0.90, 0.84, 0.70), 0.5)
    box("sc0", (0, -0.75, 0.10), (0.50, 0.36, 0.16), mat("scb", (0.44, 0.34, 0.28), 0.7), 0.03)
    O["beam"] = join("beam", [box("sb", (0, 0, 0), (1.72, 0.09, 0.07), st_, 0.02), cyl("sp0", (-0.72, 0, 0.05), 0.40, 0.04, st_, 36), cyl("sp1", (0.72, 0, 0.05), 0.40, 0.04, st_, 36)])
    prism("piv", [(-0.13, 0), (0.13, 0), (0, 0.32)], 0.16, mat("scb", (0.44, 0.34, 0.28), 0.7), (0, -0.75, 0.16), 0.02)
    O["mini"] = ship(M, "mini")
    O["wb"] = box("wb", (0, 0, 0), (0.46, 0.40, 0.46), mat("watb", (0.34, 0.68, 0.94), 0.2), 0.05)
    # ---- cut open: mostly air
    st.set("corte", 5.8, 4.6, (0.70, 0.62, 0.48), (0.62, 0.84, 0.94))
    H_ = mat("hull", (0.20, 0.32, 0.48), 0.45)
    prof = lambda k, z0: [(-1.10 * k, z0 + 1.02), (-1.02 * k, z0 + 0.10), (-0.90 * k, z0), (0.80 * k, z0), (1.06 * k, z0 + 0.36), (1.22 * k, z0 + 1.02)]  # noqa: E731
    e = empty("cut")
    q = [prism("c0", prof(1.0, 0.0), 0.06, mat("hin", (0.86, 0.80, 0.68), 0.8), (0, 0.42, 0), 0.0)]
    P = prof(1.0, 0.0)
    for a_, b_ in zip(P, P[1:]):
        q.append(tube("c1", [(a_[0], 0.18, a_[1]), ((a_[0] + b_[0]) / 2, 0.18, (a_[1] + b_[1]) / 2), (b_[0], 0.18, b_[1])], 0.050, H_))
    q += [box("c2", (0.02, 0.18, z), (w_, 0.44, 0.035), H_, 0.005) for z, w_ in ((0.36, 2.02), (0.70, 2.14), (1.02, 2.30))]
    q += [box("c3", (x, 0.18, z), (0.035, 0.44, 0.34), H_, 0.005) for x, z in ((-0.45, 0.18), (0.25, 0.18), (-0.10, 0.53), (0.55, 0.53), (-0.60, 0.86), (0.10, 0.86))]
    q += [box("d0", (-0.62, 0.18, 1.24), (0.62, 0.40, 0.40), M["white"], 0.03), box("d1", (-0.56, 0.18, 1.54), (0.44, 0.36, 0.22), M["white"], 0.03), cyl("d3", (-0.86, 0.18, 1.68), 0.085, 0.42, mat("chim", (0.88, 0.30, 0.22), 0.5), 24)]
    for o in q:
        o.parent = e
    O["cut"] = e
    O["w4"] = box("wt", (0, 0.10, 0.55), (4.6, 1.6, 1.02), glass("watg4", (0.20, 0.58, 0.80), 0.26), 0.0)
    O["f4"] = tube("fo", [(0, 0, 0)] * 41, 0.022, foam)
    O["ppl"] = [Boneco(M, shirt=i % 6, skin=i % 5, hair=(i * 2) % 5, s=0.245) for i in range(5)]
    # ---- load it
    st.set("carga", 5.8, 4.6, (0.70, 0.62, 0.48), (0.96, 0.78, 0.54))
    O["s5"] = ship(M, "ship5")
    O["cr"] = [crate(i, 0.31) for i in range(11)]
    O["w5"] = box("wt", (0, 0.10, 0.55), (4.6, 2.3, 1.02), glass("watg", (0.20, 0.58, 0.80), 0.24), 0.0)
    O["f5"] = [tube("fo", [(0, 0, 0)] * 41, 0.022, foam) for _ in range(2)]
    O["dn"] = arrow("dn", mat("redr", (0.92, 0.14, 0.10), 0.4, emit=(1, 0.05, 0.02), strength=0.35), 0.44, 0.10)
    # ---- you in the water
    st.set("piscina", 5.8, 4.6, (0.84, 0.84, 0.80), (0.60, 0.80, 0.84))
    tank(M, "tk", -1.14, 1.14, -0.70, 0.75, 0.06, 1.16)
    O["w6"] = box("wt", (0, 0.02, 0.50), (2.22, 1.38, 0.86), glass("watg", (0.20, 0.58, 0.80), 0.24), 0.0)
    O["f6"] = tube("fo", [(0, 0, 0)] * 41, 0.018, foam)
    O["me"], O["pal"] = Boneco(M, you=True, s=0.96), Boneco(M, shirt=2, skin=3, hair=0, s=0.96)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "mar":
        O["sh"].matrix_basis = T((-0.06, 0.42, 1.02 + 0.02 * S(t * 1.6))) @ R(0.022 * S(t * 1.3), 4, "Y") @ cena.Matrix.Scale(0.86, 4)
        for i, o in enumerate(O["f1"]):
            wave(o, 1.205, t + i, -2.28, 2.28, (-1.14, 0.02)[i])
        c = t % 3.6
        u = c - 0.7
        if u < 0:
            p = V((-0.62, -0.75, 1.95))
        elif u < 0.36:
            p = V((-0.62, -0.75, 1.95 - 5.6 * u * u))
        else:
            p = V((-0.62 + 0.06 * S(u * 5), -0.75, max(0.40, 1.22 - 0.80 * (u - 0.36))))
        O["nail"].matrix_basis = T(p) @ R(0.0 if u < 0.4 else 0.35 * S((u - 0.4) * 4), 4, "Y") @ cena.Matrix.Scale(max(1e-3, 1.5 * (pop(c, 0.0, 0.25) if t > 3.6 else 1.0) * (1 - smooth((c - 3.35) / 0.22))), 4)
        for i, o in enumerate(O["bub"]):
            v = (u - 0.42 - 0.09 * i) / 1.1
            put(o, (-0.62 + 0.10 * S(i * 2.4 + t * 3), -0.75, 0.9 + 0.30 * v - 0.4 * (i / 9)), None, 0.9 * S(PI * v) if 0 < v < 1 else 0.0)
        O["you"].set((0.32, 0.40, 1.46 + 0.02 * S(t * 1.6)), 0.0, armL=(2.6 + 0.3 * S(t * 7), 0.4), armR=(0.3, 0.1), look=(-0.3, -0.2), mouth="laugh", t=t, arrow=True)
        return {"pts": {"n": (-0.62, -1.0, 0.30)}, "g": t - T_GUESS}
    if w == "tanque":
        a = t - T_SAME
        b = a - 0.9                                             # the ball
        z = 1.95 if b < 0 else 1.95 - 5.6 * b * b if b < 0.36 else max(0.29, 1.20 - 2.1 * (b - 0.36))
        put(O["ball"], (-0.62, 0.02, z), None, 1.0)
        c = a - 3.2
        zb = 1.90 if c < 0 else max(0.98, 1.90 - 2.6 * c * c) if c < 0.62 else 0.98 + 0.10 * S(9 * (c - 0.62)) * math.exp(-2.2 * (c - 0.62)) * -1
        O["bowl"].location = (0.52, 0.02, zb)
        show(O["bowl"], a > 2.4)
        wave(O["f2"], 1.175 + 0.02 * smooth((c - 0.5) / 0.3), t, -1.07, 1.07, -0.53, 0.010)
        return {"pts": {"b": (-0.62, -0.7, 0.68), "c": (0.52, -0.7, 0.72)}, "a": a}
    if w == "empurra":
        a = t - T_PUSH
        dn = smooth((a - 0.3) / 0.8)
        O["s3"].matrix_basis = T((-0.08, 0.25, lerp(1.10, 0.63, dn) + 0.01 * S(t * 2))) @ cena.Matrix.Scale(0.78, 4)
        wave(O["f3"], 0.79, t, -1.14, 1.14, -0.30, 0.010)
        bal = 0.24 * (1 - smooth((a - 3.2) / 0.7)) * smooth((a - 1.6) / 0.3) + 0.05 * S((a - 3.6) * 5) * math.exp(-1.6 * max(0.0, a - 3.6)) * (a > 3.6)
        on = a > 1.3
        O["beam"].matrix_basis = T((0, -0.75, 0.50 if on else -20)) @ R(-bal, 4, "Y")
        m = O["beam"].matrix_basis
        k = pop(a, 1.4, 0.3)
        O["mini"].matrix_basis = m @ T((-0.72, 0, 0.09)) @ cena.Matrix.Scale(max(1e-4, 0.33 * k), 4)
        k2 = pop(a, 2.8, 0.35)
        O["wb"].matrix_basis = m @ T((0.72, 0, 0.30)) @ cena.Matrix.Scale(max(1e-4, k2), 4)
        return {"pts": {"w": (0.74, -1.0, 1.20), "s": (-0.72, -1.0, 1.10)}, "a": a}
    if w == "corte":
        a = t - T_AIR
        z = 0.42 + 0.015 * S(t * 1.6)
        O["cut"].matrix_basis = T((0, 0, z))
        wave(O["f4"], 1.075, t, -2.28, 2.28, -0.72)
        for i, b in enumerate(O["ppl"]):
            x, dz = ((-0.75, 0.02), (0.02, 0.02), (0.30, 0.38), (-0.36, 0.72), (0.52, 0.72))[i]
            wk = 0.10 * S(t * 1.1 + i)
            b.set((x + wk, 0.02, z + dz), 0.6 * C(t * 1.1 + i), walk=t * 0.6 if i % 2 else None, armL=(2.6 + 0.3 * S(t * 6 + i), 0.3) if i % 2 == 0 else (0.2, 0.1), mouth="smile", t=t + i)
        return {"pts": {"a": (0.80, -0.4, 1.00)}, "a": a}
    if w == "carga":
        a = t - T_LOAD
        n = sum(1 for i in range(11) if a > 0.5 + 0.33 * i + 0.30)
        q = sum(smooth((a - 0.8 - 0.33 * i) / 0.4) for i in range(11)) / 11
        z = lerp(0.98, 0.66, q) + 0.012 * S(t * 1.7)
        m = T((-0.08, 0.42, z + 0.03)) @ R(0.012 * S(t * 1.4), 4, "Y") @ cena.Matrix.Scale(0.88, 4)
        O["s5"].matrix_basis = m
        for i, o in enumerate(O["cr"]):
            r_, k = (0, i) if i < 4 else (1, i - 4) if i < 8 else (2, i - 8)
            u = smooth((a - 0.5 - 0.33 * i) / 0.32)
            p = V((-0.34 + 0.335 * k + (0.0 if r_ < 2 else 0.16), 0, 0.62 + 0.215 * r_ + 0.9 * (1 - u)))
            o.matrix_basis = m @ T(p) @ cena.Matrix.Scale(1.0 if u > 0 else 1e-4, 4)
        for i, o in enumerate(O["f5"]):
            wave(o, 1.075, t + i, -2.28, 2.28, (-1.04, 0.05)[i])
        put(O["dn"], (1.08, -0.2, 1.95 - 0.05 * S(t * 6)), (0, PI / 2, 0), pop(a, 1.6, 0.3) * 0.9)
        return {"pts": {}, "a": a, "n": n}
    if w == "piscina":
        y = t - T_ASK
        wave(O["f6"], 0.935, t, -1.09, 1.09, -0.68, 0.014)
        O["me"].set((-0.54, 0.0, 0.42 + 0.05 * S(t * 2.2)), 0.0, armL=(0.1, 1.35 + 0.15 * S(t * 4)), armR=(0.1, 1.35 + 0.15 * S(t * 4 + 1)), legs=(0.4 * S(t * 6), -0.4 * S(t * 6)), mouth="laugh", t=t, arrow=True)
        k = 0.5 - 0.5 * C(y * 1.7)
        O["pal"].set((0.56, 0.0, lerp(0.36, -0.16 + 0.24, k)), 0.0, armL=(2.7, 0.3 + 0.2 * S(t * 9)), armR=(2.7, 0.3 + 0.2 * S(t * 9 + 1)), legs=(0.5 * S(t * 8), -0.5 * S(t * 8)), mouth="o", brow=0.8, t=t, arrow=False)
        return {"pts": {}, "y": y}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "mar":
        return ("PREGO: GLUB, GLUB", None, RED, CREAM, 58) if row["g"] < 0 else (["NAVIO É LEVE?", "O MAR SEGURA?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 60)
    if w == "tanque":
        return ("AÇO EM BOLINHA", None, CREAM, INK, 60) if row["a"] < 2.4 else ("O MESMO AÇO, ABERTO", None, GOLD, INK, 52) if row["a"] < 4.0 else ("BOIOU!", None, TEAL, CREAM)
    if w == "empurra":
        return ("ELE EMPURRA ÁGUA", None, CREAM, INK, 58) if row["a"] < 2.8 else ("PESO IGUAL = BOIA", None, TEAL, CREAM, 58)
    if w == "corte":
        return ("QUASE TUDO É AR", None, GOLD, INK, 60)
    if w == "carga":
        return (f"{row['n']} CAIXA{'S' if row['n'] != 1 else ''}", "CADA UMA, MAIS FUNDO", CREAM if row["n"] < 9 else RED, INK if row["n"] < 9 else CREAM)
    return ("BOIA OU AFUNDA?", None, GOLD, INK, 62)


EP = dict(
    end=END, title=("POR QUE O NAVIO", "NÃO AFUNDA?"), counter=counter, fstop=4.0,
    shots=[(0, "mar", (0, 0, 1.22), 4.8, -3, 7), (T_GUESS, "mar", (0, 0, 1.22), 4.6, 3, 7), (T_SAME, "mar", (0, 0, 1.24), 4.5, -2, 7), (T_SAME, "tanque", (0, 0, 1.18), 4.9, -3, 7, "cut"), (T_PUSH, "tanque", (0, 0, 1.18), 4.8, 3, 7), (T_PUSH, "empurra", (0, 0, 1.05), 4.6, -3, 9, "cut"), (T_AIR, "empurra", (0, 0, 1.05), 4.4, 3, 9), (T_AIR, "corte", (0, 0, 1.20), 4.7, -3, 5, "cut"), (T_LOAD, "corte", (0, 0, 1.20), 4.4, 3, 5), (T_LOAD, "carga", (0, 0, 1.25), 4.8, -3, 7, "cut"), (T_ASK, "carga", (0, 0, 1.22), 4.6, 3, 7),
           (T_ASK, "piscina", (0, 0, 1.05), 4.8, 4, 9, "cut"), (T_CARD - 0.1, "piscina", (0, 0, 1.05), 4.7, -3, 9), (T_CARD + 1.2, "piscina", (0, 0, 0.62), 7.4, -3, 9)],
    caps=[(0.0, "UM PREGO DE AÇO AFUNDA"), (1.9, "UM NAVIO DE AÇO, NÃO!", GOLD, INK), (T_GUESS, "COMO PODE?"), (T_SAME, "PEGUE UM POUCO DE AÇO"), (T_SAME + 1.3, "EM BOLINHA: AFUNDOU", RED, CREAM), (T_SAME + 2.6, "ABRA ELE COMO UMA TIGELA"), (T_SAME + 4.2, "O MESMO AÇO BOIA", TEAL, CREAM), (T_PUSH, "ABERTO, ELE EMPURRA MUITA ÁGUA"), (T_PUSH + 2.8, "ÁGUA EMPURRADA = PESO DELE", GOLD, INK), (T_PUSH + 4.6, "EMPATOU? A ÁGUA SEGURA", TEAL, CREAM), (T_AIR, "O NAVIO É UMA TIGELONA"), (T_AIR + 1.8, "CASCA DE AÇO, CHEIA DE AR", GOLD, INK), (T_AIR + 4.0, "POR ISSO FURO É TÃO PERIGOSO", RED, CREAM), (T_LOAD, "MAIS CARGA, MAIS FUNDO"), (T_LOAD + 2.2, "ELE DESCE ATÉ EMPATAR DE NOVO", GOLD, INK), (T_LOAD + 4.4, "SE NÃO EMPATAR… GLUB", RED, CREAM), (T_ASK, "E VOCÊ NA PISCINA?"), (T_ASK + 1.6, "BOIA OU AFUNDA?", GOLD, INK)],
    tags=[(T_PUSH + 3.0, T_AIR, "w", "ÁGUA EMPURRADA", TEAL, CREAM, 0, 28), (T_PUSH + 1.6, T_AIR, "s", "NAVIO", GOLD, INK, 0, 28), (T_AIR + 2.0, T_LOAD, "a", "AR", CREAM, INK, 0, 34)],
    card=(T_CARD, [(RED, "BOLINHA: AFUNDA", "empurra pouca água pro peso que tem"), (GOLD, "ABERTO: BOIA", "o mesmo aço empurra muito mais água"), (TEAL, "QUASE TUDO É AR", "o navio é uma casca de aço cheia de ar")], "PRÓXIMO: QUEM INVENTOU O GRUDA-GRUDA?"),
    cues=[(1.05, "splash.wav", 0.4), (1.9, "ding.wav", 0.3), (T_GUESS, "clonk.wav", 0.25), (4.65, "splash.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_SAME + 1.25, "splash.wav", 0.45), (T_SAME + 1.9, "clonk.wav", 0.35), (T_SAME + 2.5, "power-up.wav", 0.3), (T_SAME + 3.8, "splash.wav", 0.3), (T_SAME + 4.2, "ding.wav", 0.45), (T_PUSH + 0.8, "splash.wav", 0.35), (T_PUSH + 1.5, "clink.wav", 0.35), (T_PUSH + 2.8, "drip.wav", 0.4), (T_PUSH + 3.8, "ding.wav", 0.4), (T_AIR + 1.8, "puff.wav", 0.3), (T_AIR + 4.0, "clonk.wav", 0.3), (T_LOAD + 0.8, "clonk.wav", 0.35), (T_LOAD + 1.46, "clonk.wav", 0.35), (T_LOAD + 2.1, "clonk.wav", 0.35), (T_LOAD + 2.8, "clonk.wav", 0.35), (T_LOAD + 3.4, "clonk.wav", 0.35), (T_LOAD + 4.4, "slide-down.wav", 0.3), (T_ASK + 0.2, "splash.wav", 0.35), (T_ASK + 1.6, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

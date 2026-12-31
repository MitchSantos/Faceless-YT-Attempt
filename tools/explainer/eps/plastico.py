"""CuboLab EP99: "O plástico-bolha era papel de parede" (1957, three tries). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GLUE, T_WALL, T_GREEN, T_BOX, T_DROP, T_END, T_CARD = 5.2, 11.6, 17.4, 22.6, 27.2, 32.0, 36.8


def bubbles(n, m, rim, rad=0.135):
    """n copies of one bubble that looks to -y."""
    pr = [(rad, 0.0), (rad * 0.98, 0.035), (rad * 0.86, 0.072), (rad * 0.60, 0.098), (rad * 0.28, 0.110), (0.0, 0.112)]
    a = lathe("b0", pr, m, seg=24)
    b = ring("b1", (0, 0, 0.004), rad * 1.02, 0.012, rim, (0, 0, 0), 24)
    c = blob("b2", (-rad * 0.35, rad * 0.38, 0.088), (rad * 0.24, rad * 0.16, 0.012), mat("shine", (1, 1, 1), 0.1), 10)
    one = merge("bub", [a, b, c])
    return [one] + [copy(one) for _ in range(n - 1)]


def lay(o, x, y, z, k):
    """k 1: full of air, 0: popped."""
    o.location = (x, y, z)
    o.rotation_euler = (PI / 2, 0, 0)
    o.scale = (1, 1, lerp(0.08, 1.0, k))


def reel(M, name):
    q = [cyl("r0", (0, 0, 0), 0.30, 0.05, mat("reel", (0.62, 0.66, 0.70), 0.3), 40, (PI / 2, 0, 0)), cyl("r1", (0, -0.03, 0), 0.10, 0.05, M["white"], 24, (PI / 2, 0, 0)), *[cyl("r2", (0.19 * math.cos(a), -0.028, 0.19 * math.sin(a)), 0.060, 0.02, M["dark"], 18, (PI / 2, 0, 0)) for a in (0.5, 0.5 + 2 * PI / 3, 0.5 + 4 * PI / 3)]]
    return join(name, q)


def computer(M, name):
    """A big old computer, no name on it."""
    bl, wh = mat("cpu", (0.36, 0.54, 0.68), 0.4), mat("cpuw", (0.90, 0.92, 0.92), 0.4)
    q = [box("c0", (0, 0, 0.92), (1.15, 0.62, 1.80), wh, 0.05), box("c1", (0, -0.315, 1.30), (1.02, 0.02, 0.86), bl, 0.01)]
    q += [box("c2", (-0.40 + 0.16 * i, -0.32, 0.72 - 0.13 * j), (0.09, 0.02, 0.06), mat("lp%d" % ((i + j) % 3), ((0.98, 0.74, 0.24), (0.90, 0.32, 0.26), (0.40, 0.74, 0.48))[(i + j) % 3], 0.3), 0.005) for i in range(6) for j in range(2)]
    q.append(box("c3", (0, -0.32, 0.32), (0.92, 0.02, 0.22), M["dark"], 0.01))
    return join(name, q)


def build(st):
    M = st.M
    O = {}
    air = glass("airb", (0.74, 0.92, 0.98), 0.55)
    rim = mat("rim", (0.56, 0.80, 0.90), 0.3)
    film = glass("film", (0.74, 0.92, 0.98), 0.30)
    # ---- a whole wall of bubbles
    st.set("parede", 5.8, 4.6, (0.72, 0.56, 0.46), (0.90, 0.64, 0.50))
    box("bk", (0, 0.42, 1.95), (3.6, 0.05, 3.75), mat("sheet", (0.62, 0.84, 0.92), 0.4), 0.0)
    O["b1"] = bubbles(132, air, rim)
    O["pos"] = [(-1.65 + 0.30 * i + 0.15 * (j % 2), 0.385, 0.30 + 0.295 * j) for j in range(12) for i in range(11)]
    O["you"] = Boneco(M, you=True, s=1.5)
    pwm = mat("pow", (1.0, 0.80, 0.24), 0.3, emit=(1.0, 0.7, 0.1), strength=0.5)
    O["pw"] = [merge("pw", [prism("p", [(0.17 * math.cos(a) - 0.025 * math.sin(a), 0.17 * math.sin(a) + 0.025 * math.cos(a)), (0.17 * math.cos(a) + 0.025 * math.sin(a), 0.17 * math.sin(a) - 0.025 * math.cos(a)), (0.34 * math.cos(a), 0.34 * math.sin(a))][::-1], 0.03, pwm, bevel=0.0) for a in [k * PI / 4 for k in range(8)]]) for _ in range(3)]
    # ---- two curtains, glued
    st.set("cola", 5.8, 4.6, (0.66, 0.62, 0.58), (0.44, 0.56, 0.66))
    O["cur"] = []
    for k in range(2):
        c = mat("cu%d" % k, ((0.96, 0.62, 0.50), (0.50, 0.76, 0.86))[k], 0.4)
        vs, fs = [], []
        for i in range(61):
            x = -0.62 + 1.24 * i / 60
            y = 0.050 * math.sin(i * 0.62)
            vs += [(x, y, 0.0), (x, y, 2.0)]
        for i in range(60):
            fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        O["cur"].append(join("cur", [mesh("cw", vs, fs, c), *[ring("cr", (-0.55 + 0.22 * i, 0, 2.06), 0.045, 0.012, M["dark"], (0, 0, 0), 16) for i in range(6)]]))
    O["men"] = [Boneco(M, 3, 1, 2, 1, s=1.2), Boneco(M, 0, 2, 0, 0, s=1.2)]
    O["rol"] = [cyl("ro", (0, 0, 0), 0.17, 2.2, mat("rol", (0.36, 0.36, 0.42), 0.35), 32) for _ in range(2)]
    O["b2"] = bubbles(35, air, rim, 0.115)
    O["back"] = box("bk", (0, 0, 0), (1.26, 0.03, 2.0), film, 0.0)
    # ---- try 1: the living room
    st.set("sala", 5.8, 4.6, (0.60, 0.42, 0.32), (0.86, 0.78, 0.66))
    box("wl", (0, 0.92, 1.95), (3.7, 0.06, 3.8), mat("wp", (0.80, 0.90, 0.74), 0.5), 0.0)
    O["b3"] = bubbles(84, glass("airg", (0.78, 0.92, 0.70), 0.70), mat("rimg", (0.58, 0.76, 0.50), 0.4), 0.16)
    for i, o in enumerate(O["b3"]):
        lay(o, -1.62 + 0.36 * (i % 12 % 10) + 0.18 * ((i // 10) % 2) if False else -1.68 + 0.36 * (i % 10) + 0.18 * ((i // 10) % 2), 0.885, 0.62 + 0.36 * (i // 10), 1.0)
    box("rod", (0, 0.86, 0.16), (3.7, 0.05, 0.28), M["white"], 0.01)
    red = mat("sofa", (0.82, 0.32, 0.30), 0.6)
    join("sofa", [box("s0", (0, 0.30, 0.36), (1.7, 0.75, 0.38), red, 0.10), *[box("sf", (x, y, 0.10), (0.13, 0.13, 0.20), M["dark"], 0.02) for x in (-0.70, 0.70) for y in (0.04, 0.56)], box("s1", (0, 0.60, 0.76), (1.7, 0.24, 0.70), red, 0.10), *[box("s2", (q * 0.86, 0.26, 0.52), (0.24, 0.80, 0.52), red, 0.09) for q in (-1, 1)]])
    O["fam"] = [Boneco(M, 1, 3, 3, 0, s=1.15, long_hair=True), Boneco(M, 4, 0, 1, 2, s=1.2)]
    O["no"] = [join("no", [box("n", (0, 0, 0), (0.62, 0.09, 0.14), mat("nox", (0.90, 0.20, 0.18), 0.35), 0.03) for _ in range(1)] + [box("n", (0, 0, 0), (0.14, 0.105, 0.62), mat("nox", (0.90, 0.20, 0.18), 0.35), 0.03)]) for _ in range(2)]
    # ---- try 2: the greenhouse
    st.set("estufa", 5.8, 4.6, (0.58, 0.44, 0.32), (0.62, 0.80, 0.88))
    fr = mat("fr", (0.94, 0.94, 0.90), 0.4)
    for x in (-1.25, 0.0, 1.25):
        box("g0", (x, 0.55, 1.10), (0.085, 0.085, 2.20), fr, 0.01)
    for z in (0.10, 2.15):
        box("g1", (0, 0.55, z), (2.57, 0.07, 0.07), fr, 0.01)
    for q in (-1, 1):
        o = box("g2", (q * 0.64, 0.55, 2.62), (1.60, 0.07, 0.07), fr, 0.01)
        o.rotation_euler = (0, q * 0.62, 0)
    box("g3", (0, 0.62, 1.1), (2.5, 0.02, 2.0), film, 0.0)
    O["b4"] = bubbles(63, air, rim, 0.13)
    for i, o in enumerate(O["b4"]):
        lay(o, -1.12 + 0.28 * (i % 9), 0.52, 0.28 + 0.28 * (i // 9), 1.0)
    leaf, tom = mat("leaf", (0.36, 0.62, 0.30), 0.5), mat("tom", (0.90, 0.26, 0.18), 0.3)
    O["pl"] = []
    for x in (-0.9, -0.3, 0.3, 0.9):
        q = [lathe("p0", [(0.0, 0.0), (0.15, 0.0), (0.20, 0.30), (0.0, 0.30)], mat("pot", (0.84, 0.44, 0.30), 0.5), seg=28), tube("p1", [(0, 0, 0.3), (0.02, 0, 0.7), (0.0, 0, 1.08)], 0.022, leaf)]
        q += [blob("p2", (s_ * 0.14, -0.02, 0.50 + 0.17 * k), (0.15, 0.05, 0.07), leaf, 14) for k in range(4) for s_ in ((-1) ** k,)] + [ball("p3", (-s_ * 0.10, -0.09, 0.62 + 0.20 * k), 0.065, tom, 16) for k in range(2) for s_ in ((-1) ** k,)]
        O["pl"].append((join("pl", q), x))
    O["far"] = Boneco(M, 3, 2, 1, 1, s=1.15)
    O["hat"] = lathe("hat", [(0.0, 0.30), (0.17, 0.28), (0.21, 0.10), (0.38, 0.05), (0.38, 0.02), (0.0, 0.04)], mat("straw", (0.86, 0.68, 0.38), 0.7), seg=40)
    # ---- try 3: the computer
    st.set("caixa", 5.8, 4.6, (0.66, 0.62, 0.58), (0.36, 0.48, 0.64))
    O["cpu"] = computer(M, "cpu")
    O["re"] = [reel(M, "re%d" % i) for i in range(2)]
    O["b5"] = bubbles(40, air, rim, 0.13)
    card = mat("card", (0.80, 0.60, 0.38), 0.7)
    O["bx"] = join("bx", [box("x0", (0, 0.48, 0.60), (1.62, 0.06, 1.16), card, 0.01), box("x0", (0, 0, 0.05), (1.62, 1.0, 0.06), card, 0.01), *[box("x0", (q * 0.80, 0, 0.60), (0.06, 1.0, 1.16), card, 0.01) for q in (-1, 1)]])
    O["fx"] = join("fx", [box("x1", (0, 0, 0), (1.62, 0.05, 1.16), card, 0.01), box("x2", (0.40, -0.03, -0.25), (0.44, 0.02, 0.32), M["white"], 0.0)])
    O["lid"] = box("lid", (0, 0, 0), (1.66, 1.06, 0.07), card, 0.01)
    O["dust"] = [ball("du", (0, 0, 0), 0.10, M["white"], 12) for _ in range(12)]
    O["chk"] = join("chk", [tube("k", [(-0.26, 0, 0.02), (-0.06, 0, -0.20), (0.32, 0, 0.28)], 0.070, mat("chk", (0.30, 0.74, 0.44), 0.35))])
    # ---- the end
    st.set("fim", 5.8, 4.6, (0.72, 0.56, 0.46), (0.50, 0.70, 0.72))
    O["you2"] = Boneco(M, you=True, s=1.35)
    O["frd"] = Boneco(M, 2, 3, 3, 1, s=1.35, long_hair=True)
    O["b6"] = bubbles(20, air, rim, 0.105)
    O["sh"] = box("sh", (0, 0, 0), (1.02, 0.02, 0.86), mat("sheet", (0.62, 0.84, 0.92), 0.4), 0.0)
    O["tw"] = join("tw", [tube("t0", [(-0.52 + 0.052 * i, 0.075 * math.cos(i * 0.9 + k * 2.1), 0.075 * math.sin(i * 0.9 + k * 2.1)) for i in range(21)], 0.075, mat("sheet", (0.62, 0.84, 0.92), 0.4)) for k in range(3)])
    O["pow"] = [prism("pw", [(-0.03, 0.0), (0.03, 0.0), (0.0, 0.20)], 0.03, mat("pow", (1.0, 0.80, 0.24), 0.3, emit=(1.0, 0.7, 0.1), strength=0.5), bevel=0.004) for _ in range(8)]
    return O


def order(n, seed_=2):
    r = random.Random(seed_)
    k = list(range(n))
    r.shuffle(k)
    return k


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "parede":
        # he runs along and pops what he touches
        n = 0
        rate = 9.0
        seq = O.setdefault("seq", sorted(range(132), key=lambda i: (math.hypot(O["pos"][i][2] - 2.25, 0.9 * O["pos"][i][0]) + 0.40 * ((i * 37) % 11) / 11 + 5 * (O["pos"][i][2] > 2.75))))
        now = t * rate
        for j, i in enumerate(seq):
            k = 1 - smooth((now - j) / 0.6)
            n += now > j
            lay(O["b1"][i], *O["pos"][i], k)
        tgt = O["pos"][seq[min(131, int(now))]]
        for j, o in enumerate(O["pw"]):
            p = O["pos"][seq[min(131, max(0, int(now) - j))]]
            e = (now - int(now) + j) / 3
            put(o, (p[0], 0.22, p[2]), (0, j + int(now), 0), 0.9 * (0.5 + 0.8 * e) * (1 - e))
        x = 0.55 * S(t * 1.1)
        O["you"].set((x, -0.55, 0.03), lerp(PI + 0.35 * S(t * 1.1), 0.25 * S(t * 2), smooth((t - 2.05) / 0.45)), armL=(1.9 + 0.55 * S(t * 11), 0.15), armR=(1.9 - 0.55 * S(t * 11), 0.15), hop=0.07 * abs(S(t * 6)), mouth="laugh", look=(0.1 * S(t * 3), 0.15), t=t, arrow=t > 2.4)
        return {"pts": {}, "n": n}
    if w == "cola":
        a = t - T_GLUE
        j = smooth((a - 1.8) / 0.6)
        x = lerp(0.92, 0.0, j)
        gone = a > 2.45
        for k, o in enumerate(O["cur"]):
            q = -1 if k == 0 else 1
            put(o, (q * x, 0.1 * k, 0.55 + 0.03 * S(t * 3 + k)), (0, 0, 0), 1.0 if not gone else 0.0)
        d = pop(a, 2.4, 0.4)
        put(O["back"], (0, 0.06, 1.55), None, d)
        for i, o in enumerate(O["b2"]):
            lay(o, -0.48 + 0.24 * (i % 5), 0.03, 0.80 + 0.25 * (i // 5), 1.0)
            k = pop(a, 2.5 + 0.03 * i, 0.3)
            o.scale = (k, k, k)
            show(o, k > 0.01)
        for o in O["rol"]:
            put(o, s=0.0)
        for i, Y in enumerate(O["men"]):
            q = (-1, 1)[i]
            Y.set((q * lerp(1.15, 0.98, j), -0.50, 0.03), -q * lerp(0.4, 0.75, j), armL=(1.6, 0.0), armR=(1.6, 0.0), mouth="smile" if a < 2.6 else "o" if a < 4.6 else "smile", look=(0, 0.1), hop=0.05 * abs(S(t * 6)) * (a > 4.6), t=t)
        return {"pts": {"p": (0.0, -0.4, 2.76)}, "a": a}
    if w == "sala":
        a = t - T_WALL
        O["fam"][0].set((-0.42, -0.05, 0.56 - 1.15 * 0.30), 0.0, legs=(1.45, 1.45), armL=(0.5, 0.1), armR=(0.5, 0.1), look=(0.45 * S(a * 2.0), 0.35), mouth="flat" if a > 1.4 else "o", brow=-0.6 if a > 1.4 else 1.0, t=t)
        sq = a > 2.6
        O["fam"][1].set((0.42, -0.05, 0.56 - 1.2 * 0.30), 0.0, legs=(1.45, 1.45), armL=(0.5, 0.1), armR=(0.5, 0.1), look=(0.45 * S(a * 2.0 + 2) if not sq else 0.4 * S(t * 9), 0.2), mouth="flat", brow=-0.8, t=t)
        for i, o in enumerate(O["b3"]):
            show(o, i < 90)
        for i, o in enumerate(O["no"]):
            put(o, ((-0.42, 0.42)[i], -0.35, 2.10), (0, PI / 4, 0), 0.75 * pop(a, 2.6 + 0.2 * i, 0.3))
        return {"pts": {"w": (0.95, 0.5, 2.62)}, "a": a}
    if w == "estufa":
        a = t - T_GREEN
        for i, (o, x) in enumerate(O["pl"]):
            k = lerp(0.72, 1.0, smooth(a / 1.5))
            put(o, (x, 0.05, 0.03), (0, 0.04 * S(t * 2 + i), 0), k)
        Y = O["far"].set((0.55, -0.75, 0.03), -0.2, armL=(1.35, 0.85) if a > 2.2 else (0.3, 0.2), armR=(1.35, 0.85) if a > 2.2 else (0.3, 0.2), look=(0.4 * S(a * 1.8), 0.1), mouth="flat" if a > 2.2 else "smile", brow=0.6 * (a > 2.2), t=t)
        O["hat"].matrix_basis = Y.M @ Y.B @ Y.H @ T((0, 0, 0.385)) @ cena.Matrix.Diagonal((0.95, 0.95, 0.9, 1))
        return {"pts": {}, "a": a}
    if w == "caixa":
        a = t - T_BOX
        b = t - T_DROP
        wrap = lambda i: pop(a, 0.8 + 0.045 * i, 0.25)          # noqa: E731
        inb = smooth((a - 3.0) / 0.5)
        lift = S(PI * smooth((a - 2.6) / 0.9)) * 0.6
        fall = 0.0
        if b > 0:                                               # the box is dropped, bounces and is opened
            q = b - 0.55
            fall = 1.3 * smooth((a - 3.9) / 0.6) * (1 - (min(1.0, b / 0.55)) ** 2) if q < 0 else 0.30 * abs(S(q * 6.0)) * math.exp(-2.6 * q)
        elif a > 3.9:
            fall = 1.3 * smooth((a - 3.9) / 0.6)
        op = smooth((b - 1.6) / 0.5)
        zc = lerp(0.03, 0.10, inb) + lift + fall
        s = lerp(1.0, 0.56, inb)
        boxed = a > 2.6
        k0 = pop(a, 2.5, 0.35)
        put(O["bx"], (0, 0.0, 0.03 + fall), None, k0)
        put(O["fx"], (0, -0.50 - 0.6 * op, 0.63 + fall - 0.55 * op), (1.45 * op, 0, 0), k0 if a > 3.3 else 0.0)
        put(O["lid"], (0 + 1.9 * op, 0.0, 1.22 + fall + 0.5 * S(PI * op) - 0.95 * op), (0, 0.9 * S(PI * op), 0), 1.0 if a > 3.5 else 0.0)
        put(O["cpu"], (0, 0.0, zc), None, s)
        for i, o in enumerate(O["re"]):
            put(o, ((-0.27 + 0.54 * i) * s, -0.35 * s, zc + 1.42 * s), (0, t * 3.0 * (1 if i else 1.3), 0), 0.80 * s)
        for i, o in enumerate(O["b5"]):
            x, z = -0.48 + 0.24 * (i % 5), 0.16 + 0.24 * (i // 5)
            k = wrap(i) * (1 - smooth((b - 2.2 - 0.03 * i) / 0.2))
            lay(o, x * s, -0.36 * s, zc + z * s, 1.0)
            o.scale = (k * s, k * s, k * s)
            show(o, k > 0.01 and i < 40)
        for i, o in enumerate(O["dust"]):
            u = (b - 0.55) / 0.6
            q = -1 if i % 2 else 1
            put(o, (q * (0.85 + 0.6 * u), -0.5 + 0.18 * (i // 2), 0.10 + 0.22 * u), s=(0.5 + u) * (1 - u) if 0 < u < 1 else 0.0)
        put(O["chk"], (0, -0.75, 1.95 + 0.03 * S(t * 4)), None, 1.05 * pop(b, 2.1, 0.35))
        _ = boxed
        return {"pts": {}, "a": a, "b": b}
    if w == "fim":
        a = t - T_END
        # one pops them one by one, the other wrings the whole sheet
        n = int(a * 3.0)
        O["you2"].set((-0.62, -0.30, 0.03), 0.0, armL=(1.45, -0.05), armR=(1.45 + 0.25 * abs(S(a * 3.0 * PI)), -0.05), look=(0.0, -0.2), mouth="smile", t=t)
        put(O["sh"], (-0.62, -0.92, 0.80), None, 0.82)
        for i, o in enumerate(O["b6"]):
            lay(o, -0.62 + (-0.40 + 0.20 * (i % 5)) * 0.82, -0.935, 0.80 + (0.30 - 0.20 * (i // 5)) * 0.82, 1 - smooth((a * 3.0 - i) / 0.4))
            o.scale = (0.82, 0.82, o.scale[2] * 0.82)
        tw = 0.5 + 0.5 * S(t * 5)
        O["frd"].set((0.72, -0.30, 0.03), 0.0, armL=(1.45 + 0.35 * S(t * 5), 0.12), armR=(1.45 - 0.35 * S(t * 5), 0.12), look=(0.0, -0.1), mouth="laugh", hop=0.04 * tw, t=t)
        put(O["tw"], (0.72, -0.86, 0.84), (t * 6.0, 0.18 * S(t * 5), 0), 0.95)
        for i, o in enumerate(O["pow"]):
            u = (t * 1.9) % 1.0
            an = 2 * PI * i / 8
            put(o, (0.72 + (0.42 + 0.30 * u) * C(an) * 1.2, -1.0, 0.84 + (0.25 + 0.30 * u) * S(an)), (0, PI / 2 - an, 0), 0.9 * (1 - u))
        return {"pts": {"a": (-0.62, -0.95, 0.28), "b": (0.72, -0.95, 0.28)}, "n": n}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "parede":
        return (f"{row['n']} BOLHAS", "ESTOURADAS", GOLD, INK)
    if w == "cola":
        return ("ANO: 1957", None) if row["a"] < 2.6 else ("SURGIU SEM QUERER", "ANO: 1957", GOLD, INK, 60)
    if w == "sala":
        return ("TENTATIVA 1", "PAPEL DE PAREDE", CREAM, INK) if row["a"] < 2.6 else ("NINGUÉM QUIS", "TENTATIVA 1", RED, CREAM)
    if w == "estufa":
        return ("TENTATIVA 2", "ESTUFA DE PLANTAS", CREAM, INK) if row["a"] < 2.4 else ("TAMBÉM NÃO", "TENTATIVA 2", RED, CREAM)
    if w == "caixa":
        return ("TENTATIVA 3", "PROTEGER COMPUTADOR", CREAM, INK) if row["b"] < 2.1 else ("CHEGOU INTEIRO!", "TENTATIVA 3", TEAL, CREAM)
    return ("QUAL É O SEU TIME?", None, GOLD, INK, 60)


EP = dict(
    end=END, title=("O PLÁSTICO-BOLHA", "ERA PAPEL DE PAREDE"), counter=counter, fstop=3.2,
    shots=[(0, "parede", (0, 0, 1.72), 4.8, -4, 4), (T_GLUE, "parede", (0, 0, 1.68), 4.4, 4, 4), (T_GLUE, "cola", (0, 0, 1.66), 5.9, -4, 5, "cut"), (T_WALL, "cola", (0, 0, 1.55), 4.8, 4, 5), (T_WALL, "sala", (0, 0, 1.55), 5.0, -4, 5, "cut"), (T_GREEN, "sala", (0, 0, 1.50), 4.6, 4, 5), (T_GREEN, "estufa", (0, 0, 1.55), 5.2, -4, 6, "cut"), (T_BOX, "estufa", (0, 0, 1.50), 4.8, 4, 6),
           (T_BOX, "caixa", (0, 0, 1.38), 4.6, -4, 9, "cut"), (T_DROP, "caixa", (0, 0, 1.45), 4.8, 0, 9), (T_END, "caixa", (0, 0, 1.15), 4.4, 4, 9), (T_END, "fim", (0.05, 0, 1.32), 4.7, -4, 6, "cut"), (T_CARD - 0.1, "fim", (0.05, 0, 1.32), 4.5, 3, 6), (T_CARD + 1.2, "fim", (0.05, 0, 0.88), 7.4, 3, 6)],
    caps=[(0.0, "IMAGINE UMA PAREDE ASSIM"), (2.4, "ESSA ERA A IDEIA!", GOLD, INK), (T_GLUE, "DOIS HOMENS COLARAM 2 CORTINAS"), (T_GLUE + 2.6, "FICOU AR PRESO ENTRE ELAS", (62, 140, 214), CREAM), (T_GLUE + 4.4, "“VAMOS VENDER PRA PAREDE!”", GOLD, INK), (T_WALL, "MODERNO, NÃO?"), (T_WALL + 2.6, "NINGUÉM COMPROU", RED, CREAM), (T_GREEN, "ENTÃO: ESTUFA QUENTINHA?"), (T_GREEN + 2.4, "TAMBÉM NÃO DEU CERTO", RED, CREAM), (T_BOX, "POR VOLTA DE 1960…"), (T_BOX + 1.4, "…UM COMPUTADOR IA VIAJAR"), (T_DROP - 0.6, "E SE CAIR?", GOLD, INK), (T_DROP + 2.1, "ERA PRA ISSO QUE SERVIA", TEAL, CREAM), (T_END, "UMA POR UMA…"), (T_END + 1.8, "…OU TORCE TUDO?", GOLD, INK)],
    tags=[(T_GLUE + 2.9, T_WALL, "p", "AR PRESO", (62, 140, 214), CREAM, 0, 38), (T_END + 0.4, T_CARD, "a", "UMA POR UMA", CREAM, INK, 0, 36), (T_END + 1.8, T_CARD, "b", "TORCE TUDO", GOLD, INK, 0, 36)],
    card=(T_CARD, [(GOLD, "1957: DUAS CORTINAS COLADAS", "a ideia era vender como papel de parede"), (RED, "PAREDE E ESTUFA: NÃO DEU", "quase ninguém quis"), (TEAL, "≈ 1960: PROTEGER COMPUTADOR", "aí sim, e virou embalagem")], "PRÓXIMO: SEU CARREGADOR VENCE A APOLLO 11?"),
    cues=[*[(0.1 + 0.28 * i, "clink.wav", 0.22) for i in range(18)], (2.4, "ding.wav", 0.35), (T_GLUE, "puff.wav", 0.3), (T_GLUE + 2.3, "clonk.wav", 0.4), (T_GLUE + 2.6, "sparkle.wav", 0.4), (T_WALL, "zip-up.wav", 0.3), (T_WALL + 2.6, "clonk_big.wav", 0.45), (T_GREEN, "puff.wav", 0.3), (T_GREEN + 2.4, "slide-down.wav", 0.4), (T_BOX, "power-up.wav", 0.3), *[(T_BOX + 0.8 + 0.18 * i, "clink.wav", 0.2) for i in range(10)], (T_BOX + 3.4, "clonk.wav", 0.4), (T_DROP, "slide-down.wav", 0.4), (T_DROP + 0.55, "clonk_big.wav", 0.6), (T_DROP + 1.07, "clonk.wav", 0.35), (T_DROP + 2.1, "ding.wav", 0.45), *[(T_END + 0.33 * i, "clink.wav", 0.25) for i in range(14)], (T_END + 1.8, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

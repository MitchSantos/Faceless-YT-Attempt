"""CuboLab EP115: "Por que esse vidro vira cubinho?" (the skin squeezes, the inside pulls). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_HIT, T_TWO, T_SM, T_OVEN, T_COOL, T_CUT, T_CRACK, T_GO, T_STRONG, T_ASK, T_CARD = 1.1, 5.2, 6.8, 11.8, 15.0, 18.6, 23.2, 24.6, 28.4, 32.2, 36.8
NX, NZ, CS = 11, 13, 0.112


def dice(m):
    b = box("dice", (0, 0, 0), (CS * 0.94, 0.06, CS * 0.94), m, 0.010)
    b.location = (0, 0, -60)
    return b


def grid(b, c, nx=NX, nz=NZ):
    """Copies of the little cube b that together are a pane with its centre in c."""
    return [(copy(b), V((c[0] + (i - (nx - 1) / 2) * CS, c[1], c[2] + (j - (nz - 1) / 2) * CS))) for j in range(nz) for i in range(nx)]


def drop(o, h, t, seed, hit, push=0.8, zf=0.045, s=1.0):
    """One piece at time t after it came loose: it flies a little way out, falls and lies still."""
    g = random.Random(seed)
    if t <= 0:
        put(o, h, (0, 0, 0), s)
        return
    d = V((h.x - hit[0], 0, h.z - hit[1]))
    k = 1 / (0.35 + d.length)
    v = V((d.x * k * 0.55 * push + g.uniform(-0.15, 0.15), -g.uniform(0.1, 1.0) * push, 0.45 * d.z * k * push + g.uniform(0, 0.3)))
    zr = zf + abs(g.gauss(0, 0.045)) + 0.09 * math.exp(-(h.x - hit[0]) ** 2 * 3) * g.random()
    G = 5.2
    tl = (v.z + math.sqrt(max(0.0, v.z * v.z + 2 * G * max(0.0, h.z - zr)))) / G
    q = min(t, tl)
    p = h + v * q
    p.z = h.z + v.z * q - 0.5 * G * q * q
    put(o, p, (g.uniform(-5, 5) * q, g.uniform(-5, 5) * q, g.uniform(-4, 4) * q), s)


def hammer(M):
    return join("ham", [cyl("h0", (0, 0, -0.42), 0.035, 0.90, mat("hw", (0.64, 0.42, 0.24)), 16), box("h1", (0, -0.02, 0.06), (0.15, 0.40, 0.15), M["dark"], 0.03)])


def build(st):
    M = st.M
    O = {}
    gl = glass("pane", (0.66, 0.90, 0.90), 0.42)
    gc = glass("cube", (0.70, 0.94, 0.92), 0.62)
    b = dice(gc)
    fr = mat("frm", (0.20, 0.21, 0.26), 0.5)
    W, H = NX * CS, NZ * CS
    # ---- a car door and a ball
    st.set("carro", 5.8, 4.6, (0.60, 0.62, 0.64), (0.98, 0.76, 0.40))
    red = mat("door", (0.86, 0.24, 0.20), 0.3)
    prism("d0", [(-0.92, -0.072), (0.80, -0.072), (0.95, 0.30), (0.95, 0.98), (-0.92, 0.98)], 0.26, red, (0, 0.20, 0.10), 0.05)
    for a, c, d in (((-0.715, 0.20, 1.86), (0.14, 0.20, 1.62), 0), ((0.655, 0.20, 1.86), (0.14, 0.20, 1.62), 0), ((-0.03, 0.20, 2.62), (1.53, 0.23, 0.14), 0)):
        box("d1", a, c, red, 0.04)
    box("d2", (0.62, 0.04, 0.88), (0.30, 0.06, 0.08), M["white"], 0.02)
    O["p0"] = box("p0", (-0.03, 0.20, 1.82), (W, 0.05, H), gl, 0.005)
    O["g0"] = grid(b, (-0.03, 0.20, 1.82))
    O["ball"] = join("fb", [ball("f0", (0, 0, 0), 0.20, M["white"], 32), *[blob("f1", tuple(0.185 * c for c in d), (0.075, 0.075, 0.075), M["dark"], 12) for d in ((0, -1, 0), (0.85, -0.2, 0.5), (-0.85, -0.2, 0.5), (0.5, -0.3, -0.8), (-0.5, -0.3, -0.8), (0, 0.3, 0.95), (0, 1, 0))]])
    O["you"] = Boneco(M, you=True, s=1.15)
    # ---- ordinary against tempered
    st.set("dois", 6.0, 4.8, (0.74, 0.60, 0.46), (0.30, 0.42, 0.52))
    for x in (-0.78, 0.78):
        for dx in (-0.48, 0.48):
            box("ft", (x + dx, 0.2, 0.10), (0.12, 0.40, 0.14), mat("wood", (0.60, 0.38, 0.22)), 0.02)
    O["p1"] = box("p1", (-0.78, 0.2, 0.92), (W, 0.05, H), gl, 0.005)
    O["p2"] = box("p2", (0.78, 0.2, 0.92), (W, 0.05, H), gl, 0.005)
    O["g2"] = grid(b, (0.78, 0.2, 0.92))
    # long blades round the point that was hit
    c = V((0.05, 0, 0.12))
    ed = [(-W / 2, -H / 2), (-0.30, -H / 2), (0.02, -H / 2), (0.40, -H / 2), (W / 2, -H / 2), (W / 2, -0.15), (W / 2, 0.38), (W / 2, H / 2), (0.22, H / 2), (-0.10, H / 2), (-W / 2, H / 2), (-W / 2, 0.30), (-W / 2, -0.22)]
    O["bl"] = []
    for i, (p, q) in enumerate(zip(ed, ed[1:] + ed[:1])):
        m = V(((c.x + p[0] + q[0]) / 3, 0, (c.z + p[1] + q[1]) / 3))
        tri = [(c.x - m.x, c.z - m.z), (p[0] - m.x, p[1] - m.z), (q[0] - m.x, q[1] - m.z)]
        O["bl"].append((prism("bl", tri, 0.045, gc), V((-0.78 + m.x, 0.2, 0.92 + m.z))))
    O["hm"] = [hammer(M), hammer(M)]
    # ---- the oven and the cold wind
    st.set("forno", 5.8, 4.6, (0.56, 0.52, 0.56), (0.30, 0.24, 0.30))
    br, ho = mat("brick", (0.52, 0.30, 0.24), 0.9), mat("hot", (1.0, 0.50, 0.12), 0.6, emit=(1.0, 0.34, 0.05), strength=1.5)
    for a, d in (((-1.18, 0.93, 1.40), (0.55, 1.04, 2.24)), ((1.18, 0.93, 1.40), (0.55, 1.04, 2.24)), ((0, 0.9, 2.72), (2.92, 1.12, 0.42)), ((0, 0.9, 0.16), (2.92, 1.12, 0.26))):
        box("ov", a, d, br, 0.04)
    box("ob", (0, 1.38, 1.45), (1.9, 0.08, 2.4), ho, 0.0)
    O["pm"] = tint("panet", emission=0.55)
    O["p3"] = box("p3", (0, 0, 0), (1.15, 0.06, 1.45), O["pm"], 0.02)
    O["hook"] = [tube("hk", [(x, 0, 0.72), (x, 0, 3.4)], 0.014, M["dark"]) for x in (-0.4, 0.4)]
    O["nz"] = [join("nz", [cyl("n0", (0, 0, 0), 0.07, 1.6, M["accent"], 20), *[cyl("n1", (-sx * 0.10, 0, -0.6 + 0.3 * k), 0.030, 0.14, M["white"], 12, (0, PI / 2, 0)) for k in range(5)]]) for sx in (-1, 1)]
    O["wi"] = [tube("wi", [(-0.14, 0, 0), (0.14, 0, 0)], 0.016, mat("windm", (0.90, 0.97, 1.0), 0.4, emit=(0.85, 0.95, 1.0), strength=0.6)) for _ in range(30)]
    # ---- cut open: the skin squeezes, the inside pulls
    st.set("corte", 5.6, 4.4, (0.82, 0.74, 0.62), (0.88, 0.62, 0.42))
    sk, inn = mat("skn", (0.42, 0.76, 0.80), 0.35), mat("inn", (0.72, 0.90, 0.88), 0.35)
    box("k0", (0, 0.3, 1.374), (0.92, 0.7, 2.692), inn, 0.0)
    for sx in (-1, 1):
        box("k1", (sx * 0.65, 0.3, 1.374), (0.38, 0.7, 2.692), sk, 0.0)
    A = [(-0.055, 0.0), (0.055, 0.0), (0.055, 0.34), (0.16, 0.34), (0.0, 0.58), (-0.16, 0.34), (-0.055, 0.34)]
    B = [(x, -z) for x, z in A][::-1]
    bl, rd = mat("ablue", (0.14, 0.30, 0.52), 0.4), mat("ared", (0.90, 0.28, 0.22), 0.4)
    O["sq"] = [(prism("s0", A if z < 0 else B, 0.07, bl, bevel=0.012), sx, z) for sx in (-1, 1) for z in (-1, 1)]
    O["pu"] = [(prism("s1", B if z < 0 else A, 0.07, rd, bevel=0.012), z) for z in (-1, 1)]
    # ---- one crack and everything lets go
    st.set("trinca", 5.8, 4.6, (0.60, 0.62, 0.66), (0.22, 0.30, 0.44))
    for x in (-0.80, 0.80):
        box("tf", (x, 0.2, 0.215), (0.16, 0.5, 0.37), fr, 0.02)
    cc = (0, 0.2, 1.42)
    k = 1.42
    O["k"] = k
    O["p4"] = box("p4", cc, (W * k, 0.07, H * k), gl, 0.005)
    O["g4"] = [(o, V(((h.x - cc[0]) * k, h.y, cc[2] + (h.z - cc[2]) * k))) for o, h in grid(b, cc)]
    ln = mat("crk", (0.97, 1.0, 1.0), 0.4, emit=(0.9, 1.0, 1.0), strength=0.7)
    e0 = box("e0", (0, 0, 0), (0.014, 0.012, CS * k), ln, 0.0)
    e0.location = (0, 0, -60)
    x0, z0 = -W * k / 2, cc[2] - H * k / 2
    O["ed"] = []
    for i in range(NX + 1):
        for j in range(NZ + 1):
            if j < NZ and 0 < i < NX:
                O["ed"].append((copy(e0), V((x0 + i * CS * k, 0.155, z0 + (j + 0.5) * CS * k)), 0.0))
            if i < NX and 0 < j < NZ:
                O["ed"].append((copy(e0), V((x0 + (i + 0.5) * CS * k, 0.155, z0 + j * CS * k)), PI / 2))
    O["nail"] = hammer(M)
    # ---- four times as strong
    st.set("forca", 5.8, 4.6, (0.72, 0.60, 0.48), (0.36, 0.56, 0.52))
    for x in (-0.80, 0.80):
        for dx in (-0.55, 0.55):
            box("q0", (x + dx, 0.1, 0.36), (0.16, 0.8, 0.66), mat("wood", (0.60, 0.38, 0.22)), 0.03)
        box("q1", (x, 0.1, 0.72), (1.30, 0.70, 0.06), gl, 0.01)
    wt = merge("wt", [lathe("w0", [(0.0, 0.0), (0.24, 0.0), (0.27, 0.05), (0.27, 0.26), (0.20, 0.34), (0.0, 0.34)], M["dark"], seg=36)])
    O["wt"] = [copy(wt) for _ in range(5)]
    wt.location = (0, 0, -60)
    # ---- the shower door
    st.set("box", 5.6, 4.4, (0.62, 0.80, 0.82), (0.40, 0.66, 0.74))
    box("x0", (0, -0.35, 1.385), (1.70, 0.05, 2.67), glass("boxg", (0.80, 0.96, 0.97), 0.10), 0.01)
    for q in (-0.45, 0.05):
        prism("gls", [(q, 1.95), (q + 0.10, 1.95), (q + 0.42, 2.62), (q + 0.32, 2.62)], 0.004, glass("glsh", (1, 1, 1), 0.30), (0, -0.385, 0), 0.0)
    for x in (-0.90, 0.90):
        box("x1", (x, -0.35, 1.395), (0.08, 0.10, 2.75), M["white"], 0.01)
    box("x2", (0, -0.35, 2.78), (1.88, 0.10, 0.08), M["white"], 0.01)
    cyl("x3", (0.58, -0.44, 1.36), 0.022, 0.46, M["dark"], 12)
    tube("x4", [(0.45, 1.6, 2.35), (0.45, 0.9, 2.48), (0.45, 0.62, 2.42)], 0.035, M["dark"])
    lathe("x5", [(0.03, 0.10), (0.20, 0.0), (0.0, 0.0)], M["dark"], (0.45, 0.60, 2.32), 28)
    O["dr"] = [ball("dw", (0, 0, 0), 0.026, mat("water", (0.56, 0.82, 0.96), 0.2), 10) for _ in range(40)]
    O["y5"] = Boneco(M, you=True, s=1.65)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "carro":
        a = t - T_HIT
        hit = (-0.03, 1.90)
        show(O["p0"], a <= 0)
        for i, (o, h) in enumerate(O["g0"]):
            if a <= 0:
                put(o, None, None, 0.0)
            else:
                d = math.hypot(h.x - hit[0], h.z - hit[1])
                drop(o, h, a - 0.10 - 0.18 * d, i, hit, 0.9)
        if a < 0:
            u = t / T_HIT
            p = V((lerp(-0.90, -0.03, u), lerp(-1.9, 0.0, u), 1.05 + 0.85 * u + 0.45 * S(PI * u)))
        else:
            u = min(a, 1.15)
            p = V((-0.03 + 0.35 * u, 0.0 + 1.0 * u, 1.90 + 0.5 * u - 2.4 * u * u))
            p.z = max(0.23, p.z)
        put(O["ball"], p, (5 * min(t, 2.2), 0, 1.5 * min(t, 2.2)))
        O["you"].set((1.16, -0.72, 0.03), -0.5, armL=(2.4, 0.4) if a > 0.1 else (0.3, 0.2), armR=(2.4, 0.4) if a > 0.1 else (0.3, 0.2), look=(-0.40, 0.10 if a < 0.8 else -0.15), mouth="smile" if a < 0.05 else "o", brow=0.0 if a < 0.05 else 1.0, eyes=1.0 if a < 0.05 else 1.2, hop=0.12 * S(PI * min(1.0, max(0.0, a) / 0.35)), t=t, arrow=1.6 < t < 4.4)
        return {"pts": {"c": (-0.30, -1.2, 0.55)}, "a": a}
    if w == "dois":
        a = t - T_SM
        show(O["p1"], a <= 0), show(O["p2"], a <= 0)
        for i, (o, h) in enumerate(O["bl"]):
            if a <= 0:
                put(o, None, None, 0.0)
                continue
            g = random.Random(i + 40)
            q = max(0.0, a - 0.08 - 0.03 * (i % 4))
            tl = math.sqrt(2 * max(0.05, h.z - 0.06) / 5.2)
            u = min(1.0, q / tl)
            dst = V((-0.78 + (h.x + 0.78) * 1.10 + g.uniform(-0.08, 0.08), g.uniform(-0.85, 0.10), 0.055 + 0.022 * i))
            put(o, (lerp(h.x, dst.x, u), lerp(0.2, dst.y, u), lerp(h.z, dst.z, u * u)), (-PI / 2 * smooth(u), 0, g.uniform(-0.8, 0.8) * u), 1.0)
        for i, (o, h) in enumerate(O["g2"]):
            if a <= 0:
                put(o, None, None, 0.0)
            else:
                drop(o, h, a - 0.05 - 0.16 * math.hypot(h.x - 0.83, h.z - 1.04), i + 300, (0.83, 1.04), 0.7)
        for i, o in enumerate(O["hm"]):
            x = (-0.73, 0.83)[i]
            k = smooth((a + 0.45) / 0.45) if a < 0 else max(0.0, 1 - a / 0.8)
            off = smooth((a - 0.7) / 0.5)
            put(o, (x, -0.30 - 0.55 * (1 - k), 1.00 + 0.15 * (1 - k) + 2.4 * off), (-0.15 - 1.0 * (1 - k), 0, 0), pop(t, T_TWO + 0.2, 0.3) * (1 - smooth((a - 0.45) / 0.25)))
        return {"pts": {"a": (-0.78, -0.6, 1.95), "b": (0.78, -0.6, 1.95)}, "a": a}
    if w == "forno":
        a, b = t - T_OVEN, t - T_COOL
        heat = smooth((a - 0.3) / 2.4)
        cool = smooth((b - 0.7) / 1.5)
        k = heat * (1 - cool)
        c = tuple(lerp(p, q, k) for p, q in zip((0.50, 0.72, 0.74), (1.0, 0.36, 0.08)))
        O["p3"].color = (*c, 1)
        out = smooth(b / 0.7)
        p = V((0, lerp(0.95, -0.55, out), 1.42))
        put(O["p3"], p)
        for x, o in zip((-0.4, 0.4), O["hook"]):
            put(o, (0, p.y, p.z))
        for sx, o in zip((-1, 1), O["nz"]):
            put(o, (sx * lerp(2.6, 1.02, smooth((b + 0.1) / 0.6)), -0.60, 1.42), None, 1.0)
        for i, o in enumerate(O["wi"]):
            sx = -1 if i % 2 else 1
            u = (t * 2.6 + i * 0.137) % 1
            on = smooth((b - 0.6) / 0.2) * (1 - smooth((b - 3.0) / 0.4))
            put(o, (sx * lerp(0.86, 0.10, u), -0.68 - 0.04 * (i % 3), 0.82 + 0.3 * (i // 2 % 5) + 0.05 * S(i * 3)), None, on * min(1.0, 5 * u, 5 * (1 - u)))
        return {"pts": {}, "deg": 20 + 610 * heat, "b": b}
    if w == "corte":
        a = t - T_CUT
        for (o, sx, z) in O["sq"]:
            u = 0.10 * abs(S(t * 2.6))
            put(o, (sx * 0.65, -0.12, 1.42 + z * (0.95 - u)), None, pop(a, 0.5, 0.35))
        for (o, z) in O["pu"]:
            u = 0.10 * abs(S(t * 2.6))
            put(o, (0, -0.12, 1.42 + z * (0.16 + u)), None, pop(a, 2.2, 0.35) * 1.15)
        return {"pts": {"s": (0.66, -0.7, 0.42), "m": (0.0, -0.7, 2.42)}, "a": a}
    if w == "trinca":
        a, b = t - T_CRACK, t - T_GO
        c0 = V((-0.87, 0, 1.42))
        go = b > 1.05
        show(O["p4"], not go)
        kh = smooth((b + 0.35) / 0.35) * (1 - 0.7 * smooth((b - 0.06) / 0.3))
        put(O["nail"], (-1.095 - 0.16 * (1 - kh) - 1.1 * smooth((b - 0.35) / 0.5), 0.2, 1.36), (-0.32 * (1 - kh), 0, PI / 2), pop(a, 0.1, 0.3))
        for i, (o, h, r) in enumerate(O["ed"]):
            d = math.hypot(h.x - c0.x, h.z - c0.z)
            f = d + 0.22 * S(i * 2.7) - 2.6 * b
            put(o, h, (0, r, 0), 1.0 if f < 0 and b > 0 and not go else 0.0)
        for i, (o, h) in enumerate(O["g4"]):
            if not go:
                put(o, None, None, 0.0)
            else:
                drop(o, h, b - 1.10 - 0.20 * math.hypot(h.x - c0.x, h.z - c0.z), i + 700, (0, 1.42), 0.8, 0.07, O["k"])
        return {"pts": {"n": (-0.62, -0.5, 1.02)}, "b": b}
    if w == "forca":
        a = t - T_STRONG
        for i, o in enumerate(O["wt"]):
            x, y, z = (-0.80, 0.1, 0.0) if i == 0 else ((0.80 + (-0.29, 0.29)[(i - 1) % 2], 0.1, 0.35 * ((i - 1) // 2)))
            u = smooth((a - 0.3 - 0.35 * i) / 0.35)
            put(o, (x, y, 0.75 + z + 1.8 * (1 - u * u)), None, 0.98 if a > 0.3 + 0.35 * i - 0.05 else 0.0)
        return {"pts": {"a": (-0.80, -0.6, 1.72), "b": (0.80, -0.6, 1.95)}, "n": max(0, min(4, int((a - 0.6) / 0.35)))}
    if w == "box":
        a = t - T_ASK
        for i, o in enumerate(O["dr"]):
            u = (t * 1.1 + i * 0.0731 * 7) % 1
            put(o, (0.45 + 0.16 * S(i * 2.4) * (1 + 1.2 * u), 0.60 + 0.12 * C(i * 1.9), 2.30 - 2.2 * u), None, 1.0 if u < 0.97 else 0.0)
        O["y5"].set((-0.10, 0.45, 0.03), 0.0, armL=(2.5, 0.35 + 0.22 * S(t * 8)), armR=(1.2, 0.0), look=(0, 0.06), mouth="smile", t=t, arrow=False)
        return {"pts": {}}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "carro":
        return ("CUIDADO COM A BOLA!", None) if row["a"] < 0 else ("NENHUMA PONTA AFIADA", None, GOLD, INK, 56)
    if w == "dois":
        return ("MESMA MARTELADA", None) if row["a"] < 0.4 else ("LÂMINAS × CUBINHOS", None, RED, CREAM, 56)
    if w == "forno":
        return (f"{round(row['deg'] / 10) * 10:.0f} °C", "DENTRO DO FORNO", RED if row["deg"] > 550 else CREAM, CREAM if row["deg"] > 550 else INK) if row["b"] < 0.5 else ("AR FRIO, BEM RÁPIDO", None, TEAL, CREAM, 56)
    if w == "corte":
        return ("O VIDRO BRIGA CONSIGO", None, CREAM, INK, 52)
    if w == "trinca":
        return ("BASTA 1 TRINCA", None, CREAM, INK) if row["b"] < 1.0 else ("SOLTOU TUDO DE UMA VEZ", None, RED, CREAM, 52)
    if w == "forca":
        return ("4 VEZES MAIS FORTE", None, TEAL, CREAM, 56) if row["n"] >= 4 else (f"AGUENTA {max(1, row['n'])}×", None)
    return ("JÁ VIU UM QUEBRAR?", None, GOLD, INK)


EP = dict(
    end=END, title=("POR QUE ESSE VIDRO", "VIRA CUBINHO?"), counter=counter, fstop=3.2,
    shots=[(0, "carro", (0.12, 0, 1.42), 5.6, -5, 9), (T_TWO, "carro", (0.12, 0, 1.38), 5.2, 4, 10), (T_TWO, "dois", (0, 0, 1.02), 5.8, -4, 14, "cut"), (T_SM + 1.2, "dois", (0, 0, 0.95), 5.6, 0, 18), (T_SM + 2.4, "dois", (0, -0.2, 0.62), 5.7, 2, 32), (T_OVEN, "dois", (0, -0.2, 0.60), 5.5, 4, 34),
           (T_OVEN, "forno", (0, 0, 1.55), 5.6, -5, 6, "cut"), (T_CUT, "forno", (0, 0, 1.52), 5.0, 4, 6), (T_CUT, "corte", (0, 0, 1.50), 5.2, -4, 5, "cut"), (T_CRACK, "corte", (0, 0, 1.50), 4.9, 4, 5),
           (T_CRACK, "trinca", (0, 0, 1.42), 5.3, -5, 8, "cut"), (T_STRONG, "trinca", (0, 0, 1.30), 5.0, 4, 10), (T_STRONG, "forca", (0, 0, 1.05), 5.6, -4, 11, "cut"), (T_ASK, "forca", (0, 0, 1.05), 5.3, 4, 11),
           (T_ASK, "box", (0, 0, 1.50), 5.2, -4, 5, "cut"), (T_CARD - 0.1, "box", (0, 0, 1.50), 5.0, 4, 5), (T_CARD + 1.2, "box", (0, 0, 1.00), 7.9, 4, 5)],
    caps=[(0.0, "OLHA A BOLA NO VIDRO DO CARRO…"), (T_HIT + 0.3, "VIROU UM MONTE DE CUBINHO!", GOLD, INK), (T_TWO, "VIDRO COMUM × ESSE VIDRO"), (T_SM + 1.4, "UM CORTA, O OUTRO NÃO TEM PONTA"), (T_OVEN, "O SEGREDO COMEÇA NO FORNO"), (T_OVEN + 1.8, "PASSA DOS 600 GRAUS", RED, CREAM), (T_COOL, "E LEVA UM VENTO GELADO", TEAL, CREAM), (T_CUT, "A CASCA FICA APERTANDO"), (T_CUT + 2.2, "E O MIOLO FICA PUXANDO", RED, CREAM), (T_CRACK, "ENQUANTO ESTÁ INTEIRO, AGUENTA"), (T_GO, "MAS SE TRINCAR UM PONTO…"), (T_GO + 1.1, "TUDO SE SOLTA", GOLD, INK), (T_STRONG, "E ELE AINDA É MAIS FORTE"), (T_ASK, "NO CARRO E NO BOX DO BANHEIRO"), (T_ASK + 2.2, "JÁ ACONTECEU COM VOCÊ?", GOLD, INK)],
    tags=[(T_TWO + 0.4, T_OVEN, "a", "COMUM", CREAM, INK, 0, 34), (T_TWO + 0.6, T_OVEN, "b", "TEMPERADO", GOLD, INK, 0, 32), (T_CUT + 0.8, T_CRACK, "s", "CASCA", NAVY, CREAM, 0, 32), (T_CUT + 2.4, T_CRACK, "m", "MIOLO", RED, CREAM, 0, 32), (T_STRONG + 0.3, T_ASK, "a", "COMUM", CREAM, INK, 0, 32), (T_STRONG + 0.6, T_ASK, "b", "TEMPERADO", GOLD, INK, 0, 30)],
    card=(T_CARD, [(RED, "FORNO + VENTO FRIO", "a casca aperta, o miolo puxa"), (GOLD, "UMA TRINCA SOLTA TUDO", "vira cubinho sem ponta"), (TEAL, "CERCA DE 4× MAIS FORTE", "que o vidro comum")], "PRÓXIMO: POR QUE VOCÊ ENJOA NO CARRO?"),
    cues=[(0.1, "boing.wav", 0.3), (T_HIT, "clonk_big.wav", 0.5), (T_HIT + 0.05, "sparkle.wav", 0.4), *[(T_HIT + 0.3 + 0.07 * i, "clink.wav", 0.28) for i in range(14)], (T_TWO, "puff.wav", 0.2), (T_SM, "clonk_big.wav", 0.5), (T_SM + 0.2, "clink.wav", 0.5), *[(T_SM + 0.35 + 0.08 * i, "clink.wav", 0.26) for i in range(12)], (T_OVEN, "fire_roar.wav", 0.18), (T_OVEN + 1.8, "ding.wav", 0.3), (T_COOL + 0.6, "wind_mighty.wav", 0.28), (T_CUT + 0.5, "clonk.wav", 0.35), (T_CUT + 2.2, "boing.wav", 0.35), (T_CRACK + 0.2, "zip-up.wav", 0.25), (T_GO, "clonk.wav", 0.35), (T_GO, "clink.wav", 0.5), *[(T_GO + 0.08 * i, "clink.wav", 0.14) for i in range(12)], (T_GO + 1.1, "sparkle.wav", 0.45), *[(T_GO + 1.4 + 0.07 * i, "clink.wav", 0.28) for i in range(14)], *[(T_STRONG + 0.65 + 0.35 * i, "clonk.wav", 0.4) for i in range(5)], (T_STRONG + 2.6, "ding.wav", 0.35), (T_ASK, "drip.wav", 0.35), (T_ASK + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

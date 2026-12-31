"""CuboLab EP96: "Por que a janela do avião é redonda?" (corners gather the pull). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_AIR, T_FLOW, T_CORNER, T_ROUND, T_HOLE, T_SEAT, T_ASK, T_CARD = 6.2, 12.2, 14.8, 19.0, 23.8, 29.4, 33.0, 36.8


def outline(half, rad, n=16):
    """A square of half-side `half` with rounded corners, counter-clockwise from the right side."""
    P = []
    for k in range(4):
        a0 = k * PI / 2
        cx, cz = [(1, 1), (-1, 1), (-1, -1), (1, -1)][k]
        for i in range(n + 1):
            a = a0 + PI / 2 * i / n
            P.append((cx * (half - rad) + rad * math.cos(a), cz * (half - rad) + rad * math.sin(a)))
    return P


def panel(name, w, h, hole, m, d=0.14):
    """A plate w x h with a hole of any shape (list of points around the middle)."""
    n = len(hole)
    out = []
    for x, z in hole:                                           # the same ray, out to the edge of the plate
        k = min((w / 2) / max(1e-6, abs(x)), (h / 2) / max(1e-6, abs(z)))
        out.append((x * k, z * k))
    corners = [(w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2)]
    for cx, cz in corners:                                      # keep the corners sharp
        i = min(range(n), key=lambda j: (out[j][0] - cx) ** 2 + (out[j][1] - cz) ** 2)
        out[i] = (cx, cz)
    vs = [(x, y, z) for y in (-d / 2, d / 2) for L in (hole, out) for x, z in L]
    fs = []
    for i in range(n):
        j = (i + 1) % n
        fs += [(i, n + i, n + j, j), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i), (i, j, 2 * n + j, 2 * n + i), (n + i, 3 * n + i, 3 * n + j, n + j)]
    return mesh(name, vs, fs, m, smooth_shade=False)


def field(x, z, half, soft):
    """How far a line that comes down at x is pushed aside at height z by the window."""
    k = math.exp(-((abs(z) / (half * 1.12)) ** (8 if soft < 0.3 else 2.6)))
    s = 1 if x >= 0 else -1
    a = abs(x)
    lim = half * 1.06
    if a < lim * 1.75:
        return s * lerp(a, lim + a * (1 - 1 / 1.75) * 0.98 + 0.0, k)
    return x


def build(st):
    M = st.M
    O = {}
    alu, frame, blue = mat("alu", (0.86, 0.87, 0.88), 0.35), mat("frame", (0.98, 0.95, 0.88), 0.4), mat("stripe", (0.20, 0.46, 0.74), 0.4)
    sky = mat("sky", (0.55, 0.80, 0.96), 0.4)
    crack = mat("crack", (0.10, 0.05, 0.05), 0.8)
    hot = mat("hot", (0.98, 0.26, 0.16), 0.4, emit=(1.0, 0.2, 0.08), strength=0.8)
    sq, rd = outline(0.42, 0.045), outline(0.42, 0.34)
    # ---- two pieces of an aeroplane, pulled
    st.set("puxa", 5.8, 4.6, (0.66, 0.66, 0.70), (0.46, 0.66, 0.82))
    O["pan"] = []
    for i, (x, ho) in enumerate(((-0.72, sq), (0.72, rd))):
        g = empty("pan%d" % i, (x, 0, 1.55))
        q = [panel("pn", 1.24, 1.9, ho, alu), box("bl", (0, 0.12, 0), (1.0, 0.03, 1.1), sky, 0.0), box("st", (0, -0.075, -0.70), (1.24, 0.012, 0.16), blue, 0.0)]
        q += [tube("fr", [(px * 1.03, -0.075, pz * 1.03) for px, pz in ho], 0.030, frame, closed=True)]
        q += [ball("rv", (sx * 0.54, -0.07, -0.85 + 0.17 * k), 0.018, mat("riv", (0.62, 0.64, 0.68), 0.3), 10) for sx in (-1, 1) for k in range(11)]
        for o in q:
            o.parent = g
        O["pan"].append(g)
    r = random.Random(3)
    O["ck"] = []
    for cx, cz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        P = [V((cx * (0.42 + 0.042 * i) + r.uniform(-0.02, 0.02), -0.082, cz * (0.42 + 0.075 * i) + r.uniform(-0.02, 0.02))) for i in range(6)]
        P[0] = V((cx * 0.41, -0.082, cz * 0.41))
        o = tube("ck", P, 0.026, crack, taper=[1, 0.9, 0.8, 0.6, 0.4, 0.1])
        o.parent = O["pan"][0]
        O["ck"].append((o, P))
    O["men"] = [Boneco(M, *c, s=0.86) for c in ((0, 1, 0, 0), (3, 3, 3, 1), (4, 0, 2, 2), (2, 4, 1, 0))]
    O["rope"] = [tube("rp", [(0, 0, 0), (0, 0, 1)], 0.022, mat("rope", (0.86, 0.68, 0.40), 0.7)) for _ in range(4)]
    # ---- the cabin breathes
    st.set("respira", 5.8, 4.6, (0.98, 0.98, 0.99), (0.44, 0.68, 0.88))
    O["fly"] = empty("fly")
    prof = [(0.0, -1.62), (0.16, -1.58), (0.34, -1.40), (0.47, -1.08), (0.52, -0.7), (0.52, 0.6), (0.44, 1.05), (0.22, 1.55), (0.0, 1.72)]
    O["hull"] = lathe("hull", prof, alu, (0, 0, 0), 56, 1)
    O["hull"].rotation_euler = (0, PI / 2, 0)
    o2 = [prism("wg", [(-0.30, 0), (0.42, 0), (0.86, -1.5), (0.56, -1.5)], 0.07, alu, (0, -0.30, -0.12), rot=(-1.15, 0, 0)), prism("tl", [(1.12, 0.22), (1.66, 0.22), (1.82, 0.98), (1.50, 0.98)], 0.07, blue)]
    o2 += [cyl("wn", (-0.75 + 0.26 * k, -0.497, 0.12), 0.066, 0.05, mat("pane", (0.24, 0.36, 0.50), 0.2), 24, (PI / 2, 0, 0)) for k in range(7)]
    o2 += [blob("ck", (-1.37, -0.18, 0.17), (0.13, 0.17, 0.08), mat("pane", (0.24, 0.36, 0.50), 0.2), 18)]
    O["wn"] = o2[2:]
    for o in [O["hull"]] + o2:
        o.parent = O["fly"]
    O["air"] = [(ball("ar", (0, 0, 0), 0.050, mat("airb", (1.0, 0.80, 0.34), 0.3, emit=(1.0, 0.7, 0.2), strength=0.4), 12), 2 * PI * k / 12) for k in range(12)]
    O["cld"] = [join("cl", [blob("c", (dx, 0, dz), (s_, s_ * 0.6, s_ * 0.7), M["white"], 18) for dx, dz, s_ in ((0, 0, 0.30), (0.28, -0.04, 0.22), (-0.28, -0.05, 0.20))]) for _ in range(5)]
    # ---- the pull goes round the window
    st.set("forca", 5.8, 4.6, (0.66, 0.66, 0.70), (0.34, 0.42, 0.60))
    O["fp"] = []
    for k, ho in enumerate((outline(0.72, 0.07), outline(0.72, 0.60))):
        o = join("fp%d" % k, [panel("fq", 3.5, 4.4, ho, alu, 0.12), box("fb", (0, 0.10, 0), (1.7, 0.03, 1.7), sky, 0.0), tube("fr", [(px * 1.03, -0.065, pz * 1.03) for px, pz in ho], 0.038, frame, closed=True)], (0, 0.35, 1.95))
        O["fp"].append(o)
    cold = mat("cold", (0.20, 0.52, 0.78), 0.4)
    O["ln"] = [(tube("ln", [(0, 0, 0)] * 41, 0.021, cold), -1.50 + 3.0 * i / 13) for i in range(14)]
    O["hot"] = [ball("ht", (0, 0, 0), 0.17, hot, 20) for _ in range(4)]
    O["bd"] = [(ball("bd", (0, 0, 0), 0.050, mat("bead", (1.0, 0.86, 0.36), 0.3), 12), i % 14, (i * 0.618) % 1.0) for i in range(42)]
    # ---- the tiny hole
    st.set("furo", 5.8, 4.6, (0.66, 0.66, 0.70), (0.42, 0.62, 0.78))
    pg = glass("pg", (0.80, 0.94, 1.0), 0.30)
    for x, c in ((-0.62, pg), (0.42, pg)):
        for z0, z1 in (((0.25, 1.86), (1.98, 3.3)) if x > 0 else ((0.25, 3.3),)):
            box("pn", (x, 0, (z0 + z1) / 2), (0.16, 1.5, z1 - z0), c, 0.02)
    for x in (-0.62, 0.42):
        box("ft", (x, 0, 0.16), (0.30, 1.6, 0.26), M["dark"], 0.03)
    O["dots"] = [(ball("dd", (0, 0, 0), 0.050, mat("airb", (1.0, 0.80, 0.34), 0.3, emit=(1.0, 0.7, 0.2), strength=0.4), 12), r.uniform(0, 1), r.uniform(-0.45, 0.2), r.uniform(0.45, 3.1)) for _ in range(48)]
    O["youf"] = Boneco(M, you=True, s=0.95)
    # ---- the seat by the window
    st.set("lugar", 5.8, 4.6, (0.40, 0.46, 0.58), (0.90, 0.86, 0.78))
    w = panel("ws", 4.4, 4.6, [(x * 0.92, z * 1.22) for x, z in outline(0.60, 0.46)], mat("cabin", (0.92, 0.90, 0.84), 0.5), 0.12)
    w.location = (0.30, 0.95, 2.05)
    fr = tube("wf", [(x * 0.97 + 0.30, 0.88, z * 1.27 + 2.05) for x, z in outline(0.60, 0.46)], 0.075, frame, closed=True)
    _ = fr
    box("sk", (0.3, 2.3, 2.1), (3.4, 0.04, 3.2), mat("sk2", (0.46, 0.74, 0.95), 0.5, emit=(0.40, 0.70, 0.95), strength=0.35), 0.0)
    cyl("ho", (0.30, 0.885, 1.46), 0.026, 0.02, M["dark"], 14, (PI / 2, 0, 0))
    O["cl2"] = [join("cl", [blob("c", (dx, 0, dz), (s_, s_ * 0.5, s_ * 0.7), M["white"], 18) for dx, dz, s_ in ((0, 0, 0.26), (0.24, -0.04, 0.18), (-0.24, -0.05, 0.17))]) for _ in range(4)]
    O["seat"] = join("seat", [box("s0", (0, 0.42, 1.05), (1.02, 0.22, 1.75), mat("seat", (0.24, 0.38, 0.62), 0.6), 0.10), box("s5", (0, 0.12, 0.15), (0.50, 0.50, 0.32), M["dark"], 0.03), box("s1", (0, 0.02, 0.40), (1.02, 0.80, 0.24), mat("seat", (0.24, 0.38, 0.62), 0.6), 0.08), box("s2", (0, 0.29, 1.80), (0.66, 0.05, 0.26), M["white"], 0.03), *[box("s3", (q * 0.58, 0.05, 0.62), (0.12, 0.66, 0.12), M["dark"], 0.03) for q in (-1, 1)]], (-0.62, 0, 0))
    O["you"] = Boneco(M, you=True, s=1.45)
    return O


def breath(a, per=2.0):
    """0 on the ground, 1 high up: the cabin is blown up."""
    c = (a % per) / per
    return smooth(c / 0.35) * (1 - smooth((c - 0.60) / 0.35))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "puxa":
        tug = 0.5 + 0.5 * S(t * 5.5)
        k = smooth((t - 1.4) / 1.6)
        for g in O["pan"]:
            g.scale = (1, 1, 1 + 0.018 * tug)
            g.rotation_euler = (0, 0.012 * S(t * 31) * k * (g is O["pan"][0]), 0)
        for i, (o, P) in enumerate(O["ck"]):
            f = min(1.0, max(0.0, (t - 1.5 - 0.35 * i) / 0.8)) * (1.0 + 0.35 * smooth((t - 3.4) / 2.0))
            retube(o, [P[0].lerp(p, min(1.6, f)) for p in P], [1, 0.9, 0.8, 0.6, 0.4, 0.1])
            show(o, f > 0.02)
        for i, Y in enumerate(O["men"]):
            x = (-0.72, 0.72)[i // 2]
            up = i % 2 == 0
            z = 2.52 if up else 0.03
            if up:                                              # stands on the top edge and pulls up
                Y.set((x, 0.0, z + 0.03 * tug), 0.0, armL=(0.25, 0.35), armR=(0.25, 0.35), squash=1 + 0.05 * tug, mouth="flat", eyes=0.3 + 0.7 * (1 - tug), brow=-0.8, t=None, arrow=False)
            else:                                               # hangs on to the bottom edge
                Y.set((x, -0.42, z), 0.0, armL=(2.75, 0.1), armR=(2.75, 0.1), squash=1 - 0.05 * tug, mouth="flat", brow=-0.8, look=(0, 0.2), t=t, arrow=False)
        for o in O["rope"]:
            put(o, s=0.0)
        return {"pts": {"a": (-0.72, -0.5, 1.55), "b": (0.72, -0.5, 1.55)}, "k": k}
    if w == "respira":
        a = t - T_AIR
        q = breath(a)
        n = int(a / 2.0) + 1
        put(O["fly"], (0.0, 0, 1.30 + 1.05 * q), (0, 0.16 * C(PI * (a % 2.0) / 2.0) * (q < 0.98), 0), 0.98)
        f = 1 + 0.16 * q
        O["hull"].scale = (f, f, 1.0)
        for o in O["wn"]:
            o.location.y = -0.497 * f if o is not O["wn"][-1] else -0.18 * f
        for o, an in O["air"]:
            put(o, (0.10 + 0.95 * C(an) * (0.35 + 0.65 * q), -0.72, 1.30 + 1.05 * q + 0.42 * S(an) * (0.35 + 0.65 * q)), s=1.1 * smooth((q - 0.1) / 0.4))
        for i, o in enumerate(O["cld"]):
            u = ((i * 0.61 + a * 0.20) % 1.0)
            put(o, (2.3 - 4.6 * u, 1.0 - 0.3 * (i % 2), (2.9, 1.5, 3.3, 2.2, 0.9)[i]), s=1.0)
        return {"pts": {"p": (0.0, -0.8, 2.25 + 1.05 * q)}, "n": int(1 + 4999 * smooth(a / 5.0) ** 2), "q": q, "first": n}
    if w == "forca":
        rd = t >= T_ROUND
        a = t - (T_ROUND if rd else T_FLOW)
        show(O["fp"][0], not rd)
        show(O["fp"][1], rd)
        soft = 0.6 if rd else 0.07
        g = min(1.0, a / 1.1)
        lines = []
        for o, x0 in O["ln"]:
            P = []
            for i in range(41):
                z = 1.95 + lerp(2.1, -2.1, g * i / 40)
                P.append((field(x0, z - 1.95, 0.72, soft), 0.26, z))
            retube(o, P)
            show(o, True)
            lines.append(x0)
        for o, li, ph in O["bd"]:
            u = (a * 0.55 + ph) % 1.0
            z = lerp(2.1, -2.1, u)
            put(o, (field(lines[li], z, 0.72, soft), 0.22, 1.95 + z), s=1.0 if a > 1.1 else 0.0)
        c = t - T_CORNER
        for i, o in enumerate(O["hot"]):
            sx, sz = ((1, 1), (-1, 1), (-1, -1), (1, -1))[i]
            k = pop(c, 0.1 * i, 0.3) * (1 + 0.16 * S(t * 9)) if not rd else 0.0
            put(o, (sx * 0.80, 0.20, 1.95 + sz * 0.80), None, (k, 0.5 * k, k) if k > 0.01 else 0.0)
        return {"pts": {"c": (0.0, -0.1, 1.95), "h": (-0.80, -0.1, 3.02)}, "rd": rd}
    if w == "furo":
        a = t - T_HOLE
        for i, (o, ph, y, z) in enumerate(O["dots"]):           # the cabin air is on the left; through the hole it gets between the panes
            if i < 26:
                p = V((0.62 + 0.75 * ph + 0.05 * S(t * 2 + i), y, z + 0.05 * C(t * 2.3 + i)))
                s = 1.0
            else:
                u = (a - 0.9) * 0.9 - 0.13 * (i - 26)
                p0, p1, p2 = V((0.95, 0, 1.92)), V((0.42, -0.02, 1.92)), V((-0.42 + 0.68 * ph, y, z))
                if u < 0:
                    p, s = p0, 0.0
                elif u < 0.5:
                    p, s = p0.lerp(p1, u / 0.5), 1.0
                else:
                    p, s = p1.lerp(p2, smooth((u - 0.5) / 0.9)) + V((0, 0, 0.04 * S(t * 2 + i))), 1.0
            put(o, p, s=s)
        O["youf"].set((1.12, -0.95, 0.03), -0.35, armL=(0.3, 0.2), armR=(0.3, 0.2) if a < 0.6 else (2.0, 0.0), look=(-0.2, 0.35), mouth="o", t=t)
        return {"pts": {"h": (0.42, -0.9, 2.25), "o": (-0.62, -0.8, 2.95), "m": (0.0, -0.8, 0.50)}, "a": a}
    if w == "lugar":
        a = t - T_SEAT
        for i, o in enumerate(O["cl2"]):
            u = (i * 0.27 + a * 0.10) % 1.0
            put(o, (1.7 - 3.0 * u, 1.75, (1.75, 2.35, 1.5, 2.1)[i]), s=1.0)
        pt = smooth((a - 0.8) / 0.4) * (1 - smooth((a - 3.4) / 0.4))
        hap = a > 3.6
        O["you"].set((-0.62, -0.05, 0.52 - 1.45 * 0.30 + 0.02), lerp(0.0, 0.10, pt), legs=(1.45, 1.45), armL=(0.5, 0.15), armR=(lerp(0.5, 0.35, pt) + 1.2 * S(PI * pt), lerp(0.12, 1.75, pt)), look=(lerp(0.0, 0.95, pt), 0.05), mouth="smile" if not hap else "laugh", brow=pt, t=t, arrow=hap)
        return {"pts": {"h": (0.30, 0.7, 1.24), "w": (0.30, 0.7, 2.05)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "puxa":
        return ("QUADRADA  X  REDONDA", None, CREAM, INK, 56) if t < 2.6 else ("RACHOU NO CANTO!", None, RED, CREAM, 60)
    if w == "respira":
        return (f"{row['n']:,} VOOS".replace(",", "."), "ENCHE E ESVAZIA, ENCHE E ESVAZIA…", CREAM, INK)
    if w == "forca":
        if row["rd"]:
            return ("A FORÇA DÁ A VOLTA", None, TEAL, CREAM, 56)
        return ("A FORÇA DESVIA", None) if t < T_CORNER else ("AMONTOA NOS CANTOS", None, RED, CREAM, 56)
    if w == "furo":
        return ("O FURINHO DA JANELA", None, CREAM, INK, 56) if row["a"] < 2.6 else ("E NÃO EMBAÇA", None, TEAL, CREAM)
    return ("AÍ ESTÁ ELE!", None) if t < T_ASK else ("JANELA OU CORREDOR?", None, GOLD, INK, 56)


EP = dict(
    end=END, title=("POR QUE A JANELA DO", "AVIÃO É REDONDA?"), counter=counter, fstop=3.2,
    shots=[(0, "puxa", (0, 0, 1.76), 6.4, -4, 4), (T_AIR, "puxa", (0, 0, 1.76), 6.0, 4, 4), (T_AIR, "respira", (0.05, 0, 2.10), 6.2, -5, 6, "cut"), (T_FLOW, "respira", (0.05, 0, 2.10), 5.9, 4, 6), (T_FLOW, "forca", (0, 0, 1.90), 5.0, -3, 2, "cut"), (T_CORNER, "forca", (0, 0, 1.90), 4.8, 0, 2), (T_ROUND, "forca", (0, 0, 1.90), 4.6, 2, 2), (T_ROUND, "forca", (0, 0, 1.90), 5.0, -2, 2, "cut"), (T_HOLE, "forca", (0, 0, 1.90), 4.7, 3, 2),
           (T_HOLE, "furo", (0.20, 0, 1.95), 5.4, -6, 5, "cut"), (T_SEAT, "furo", (0.12, 0, 1.95), 4.8, 6, 5), (T_SEAT, "lugar", (-0.10, 0, 1.75), 4.6, -4, 4, "cut"), (T_CARD - 0.1, "lugar", (-0.10, 0, 1.75), 4.4, 3, 4), (T_CARD + 1.2, "lugar", (-0.10, 0, 1.05), 7.4, 3, 4)],
    caps=[(0.0, "PRIMEIROS JATOS: JANELA COM CANTO"), (2.4, "E O CANTO RACHAVA", RED, CREAM), (4.4, "MAS POR QUE NO CANTO?", GOLD, INK), (T_AIR, "LÁ NO ALTO, A CABINE INCHA"), (T_AIR + 2.0, "NO CHÃO, ELA MURCHA"), (T_AIR + 4.0, "TODO VOO PUXA A LATARIA", GOLD, INK), (T_FLOW, "A FORÇA CONTORNA A JANELA"), (T_CORNER, "NO CANTO, ELA SE AMONTOA", RED, CREAM), (T_CORNER + 2.3, "É ALI QUE COMEÇA A RACHAR"), (T_ROUND, "SEM CANTO, ELA SÓ DESLIZA", TEAL, CREAM), (T_HOLE, "E ESSE FURINHO NO MEIO?"), (T_HOLE + 1.8, "DEIXA O AR PASSAR AOS POUCOS"), (T_HOLE + 3.6, "O VIDRO DE FORA SEGURA TUDO", GOLD, INK), (T_SEAT, "NO PRÓXIMO VOO, PROCURE ELE"), (T_ASK, "VOCÊ É DO TIME…", GOLD, INK)],
    tags=[(T_ROUND + 0.6, T_HOLE, "c", "SEM CANTO", TEAL, CREAM, 0, 40), (T_HOLE + 0.6, T_SEAT, "h", "FURO", GOLD, INK, 0, 38), (T_HOLE + 1.4, T_SEAT, "o", "VIDRO DE FORA", CREAM, INK, 0, 34), (T_SEAT + 1.3, T_ASK, "h", "O FURINHO", GOLD, INK, 0, 38)],
    card=(T_CARD, [(GOLD, "TODO VOO PUXA A LATARIA", "a cabine incha lá em cima"), (RED, "O CANTO JUNTA A FORÇA", "e era ali que rachava"), (TEAL, "REDONDA, A FORÇA DESLIZA", "e o furinho evita que embace")], "PRÓXIMO: POR QUE O TECLADO NÃO É A-B-C?"),
    cues=[(0.1, "puff.wav", 0.25), (0.6, "squeak.wav", 0.35), *[(1.5 + 0.35 * i, "clonk.wav", 0.45) for i in range(4)], (2.4, "clonk_big.wav", 0.45), (4.4, "ding.wav", 0.35), *[(T_AIR + 2.0 * i + 0.1, "zip-up.wav", 0.35) for i in range(3)], *[(T_AIR + 2.0 * i + 1.3, "slide-down.wav", 0.3) for i in range(3)], (T_FLOW, "zip-up.wav", 0.35), *[(T_CORNER + 0.1 * i, "clonk.wav", 0.35) for i in range(4)], (T_CORNER + 2.3, "ding.wav", 0.35), (T_ROUND, "sparkle.wav", 0.4), (T_HOLE, "puff.wav", 0.35), *[(T_HOLE + 1.4 + 0.25 * i, "clink.wav", 0.2) for i in range(10)], (T_HOLE + 3.6, "ding.wav", 0.4), (T_SEAT + 1.0, "boing.wav", 0.35), (T_ASK, "ding.wav", 0.45), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

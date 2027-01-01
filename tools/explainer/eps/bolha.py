"""CuboLab EP102: "Por que a bolha é sempre redonda?" (the smallest skin for the same air). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_OUT, T_PULL, T_SKIN, T_MANY, T_BONUS, T_END, T_CARD = 5.4, 9.6, 14.8, 21.6, 26.6, 32.0, 36.8
BLUE = (62, 140, 214)


class Morph:
    """A skin that can be a cube (k 0), a ball (k 1) or anything between, always with the same air inside."""

    def __init__(self, name, m, n=14):
        vs, fs, idx = [], [], {}

        def at(p):
            key = tuple(round(q, 5) for q in p)
            if key not in idx:
                idx[key] = len(vs)
                vs.append(p)
            return idx[key]
        for ax in range(3):
            for sg in (-1, 1):
                for i in range(n):
                    for j in range(n):
                        q = []
                        for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                            u, v = math.tan((a / n - 0.5) * PI / 2), math.tan((b / n - 0.5) * PI / 2)
                            p = [0, 0, 0]
                            p[ax], p[(ax + 1) % 3], p[(ax + 2) % 3] = sg, sg * u, v
                            q.append(at(tuple(p)))
                        fs.append(q)
        self.dir = [V(p).normalized() for p in vs]
        self.o = mesh(name, vs, fs, m)

    def set(self, loc, k, r, rot=(0, 0, 0), s=1.0, wob=0.0, t=0.0):
        """r: radius of the ball it becomes."""
        k = min(1.0, max(0.0, k))
        e = 2.0 + 16.0 * (1 - k) ** 2.6
        P, vol = [], 0.0
        for d in self.dir:
            q = (abs(d.x) ** e + abs(d.y) ** e + abs(d.z) ** e) ** (-1 / e)
            q *= 1 + wob * (0.6 * math.sin(3.0 * d.z + t * 9.0) + 0.5 * math.sin(4.0 * d.x - t * 7.0) + 0.4 * math.cos(3.5 * d.y + t * 8.0))
            P.append(d * q)
        me = self.o.data
        me.vertices.foreach_set("co", [c for p in P for c in p])
        me.update()
        for f in me.polygons:                                   # keep the air inside the same
            a, b, c, d = (P[i] for i in f.vertices)
            vol += (a.dot(b.cross(c)) + a.dot(c.cross(d))) / 6
        f = (4 / 3 * PI / abs(vol)) ** (1 / 3)
        put(self.o, loc, rot, s * r * f)


def wand(M, name, square=True):
    m = mat("wand", (0.92, 0.34, 0.42), 0.35)
    if square:
        q = [box("w0", (0, 0, z), (0.62, 0.055, 0.055), m, 0.02) for z in (-0.285, 0.285)] + [box("w1", (x, 0, 0), (0.055, 0.055, 0.62), m, 0.02) for x in (-0.285, 0.285)]
        q.append(cyl("w2", (0, 0, -0.60), 0.030, 0.62, m, 16))
    else:
        q = [ring("w0", (0, 0, 0), 0.29, 0.03, m, (PI / 2, 0, 0), 40), cyl("w2", (0, 0, -0.60), 0.030, 0.62, m, 16)]
    return join(name, q)


def shine(M, name):
    """The white window light on a bubble, seen from the front, for a ball of radius 1."""
    w = mat("shine", (1, 1, 1), 0.2, emit=(1, 1, 1), strength=0.5)
    return join(name, [tube("s0", [(0.80 * math.cos(a), -0.62 * 1.0, 0.80 * math.sin(a)) for a in [2.0 + 0.8 * i / 10 for i in range(11)]], 0.045, w, taper=[0.3 + 0.9 * math.sin(PI * i / 10) for i in range(11)]), blob("s1", (0.55, -0.80, -0.38), (0.07, 0.03, 0.05), w, 12)])


def build(st):
    M = st.M
    O = {}
    r = random.Random(8)
    film = glass("film", (0.62, 0.86, 1.0), 0.40)
    film2 = glass("film2", (0.86, 0.72, 1.0), 0.40)
    # ---- a square ring
    st.set("sopro", 5.8, 4.6, (0.72, 0.56, 0.44), (0.42, 0.54, 0.70))
    O["you"] = Boneco(M, you=True, s=1.7)
    O["wa"] = wand(M, "wa")
    O["sk"] = mesh("sk", [(x / 10 - 0.5, 0, z / 10 - 0.5) for z in range(11) for x in range(11)], [(z * 11 + x, z * 11 + x + 1, z * 11 + x + 12, z * 11 + x + 11) for z in range(10) for x in range(10)], film)
    O["opt"] = [join("o0", [box("oa", (0, 0, 0), (0.56, 0.10, 0.56), mat("optc", (0.98, 0.78, 0.30), 0.4), 0.03)]), join("o1", [cyl("ob", (0, 0, 0), 0.31, 0.10, mat("optr", (0.30, 0.72, 0.68), 0.4), 48, (PI / 2, 0, 0))])]
    O["blow"] = [ball("bw", (0, 0, 0), 0.035, M["white"], 10) for _ in range(9)]
    # ---- out it comes
    st.set("sai", 5.8, 4.6, (0.72, 0.56, 0.44), (0.42, 0.54, 0.70))
    O["m2"] = Morph("m2", film)
    O["sh2"] = shine(M, "sh2")
    O["wa2"] = wand(M, "wa2")
    O["you2"] = Boneco(M, you=True, s=1.35)
    # ---- the skin pulls
    st.set("puxa", 5.8, 4.6, (0.72, 0.56, 0.44), (0.92, 0.70, 0.56))
    O["m3"] = Morph("m3", film2)
    O["sh3"] = shine(M, "sh3")
    ar = mat("arp", (0.92, 0.34, 0.26), 0.35)
    O["ar3"] = [prism("a3", [(-0.05, -0.20), (0.05, -0.20), (0.05, 0.02), (0.13, 0.02), (0.0, 0.20), (-0.13, 0.02), (-0.05, 0.02)], 0.05, ar, bevel=0.01) for _ in range(8)]
    # ---- the two skins, tile by tile
    st.set("pele", 5.8, 4.6, (0.72, 0.56, 0.44), (0.32, 0.44, 0.60))
    O["m4"] = [Morph("m4%d" % k, (glass("fc", (1.0, 0.82, 0.40), 0.62), glass("fb", (0.50, 0.92, 0.86), 0.62))[k]) for k in (0, 1)]
    O["sh4"] = shine(M, "sh4")
    tc, tb, ex = mat("tc", (0.98, 0.78, 0.30), 0.4), mat("tb", (0.30, 0.72, 0.68), 0.4), mat("tex", (0.92, 0.30, 0.24), 0.35)
    base = [box("tl", (0, 0, 0), (0.106, 0.03, 0.106), m, 0.008) for m in (tc, tb, ex)]
    O["tl"] = []
    for k in (0, 1):
        for i in range(124 if k == 0 else 100):
            o = copy(base[2 if (k == 0 and i >= 100) else k])
            O["tl"].append((o, k, i))
    for o in base:
        show(o, False)
        o.scale = (0, 0, 0)
    # ---- many together
    st.set("juntas", 5.8, 4.6, (0.72, 0.56, 0.44), (0.40, 0.60, 0.62))
    O["trio"] = [Morph("tr%d" % k, (film, film2, glass("film3", (0.72, 1.0, 0.82), 0.40))[k], 10) for k in range(3)]
    wl = mat("wall", (0.90, 0.97, 1.0), 0.2, emit=(0.6, 0.8, 1.0), strength=0.25)
    O["y"] = join("y", [tube("yy", [(0, 0, 0), (0.62 * math.cos(a), 0, 0.62 * math.sin(a))], 0.035, wl) for a in (PI / 2, PI / 2 + 2 * PI / 3, PI / 2 + 4 * PI / 3)])
    O["arc"] = [tube("ac", [(0.24 * math.cos(b), -0.02, 0.24 * math.sin(b)) for b in [a + 0.22 + (2 * PI / 3 - 0.44) * i / 12 for i in range(13)]], 0.022, mat("arcm", (0.98, 0.76, 0.24), 0.3)) for a in (PI / 2, PI / 2 + 2 * PI / 3, PI / 2 + 4 * PI / 3)]
    hx = []
    s = 0.36
    for j in range(-3, 4):
        for i in range(-3, 4):
            cx, cz = math.sqrt(3) * s * (i + 0.5 * (j % 2)), 1.5 * s * j
            if abs(cx) < 1.62 and abs(cz) < 1.5:
                hx.append((cx, cz))
    cols = [glass("hx%d" % k, c, 0.62) for k, c in enumerate(((0.62, 0.86, 1.0), (0.86, 0.72, 1.0), (0.72, 1.0, 0.82)))]
    O["hex"] = []
    for i, (cx, cz) in enumerate(hx):
        P = [(s * 0.93 * math.cos(PI / 6 + k * PI / 3), s * 0.93 * math.sin(PI / 6 + k * PI / 3)) for k in range(6)]
        g = join("hxg", [prism("h0", P, 0.10, cols[(i * 2 + int(cz * 3)) % 3], bevel=0.03), tube("h1", [(s * math.cos(PI / 6 + k * PI / 3), -0.02, s * math.sin(PI / 6 + k * PI / 3)) for k in range(6)], 0.020, wl, closed=True)])
        O["hex"].append((g, cx, cz))
    # ---- the square one
    st.set("cubo", 5.8, 4.6, (0.72, 0.56, 0.44), (0.52, 0.40, 0.62))
    O["fr"] = empty("fr")
    wr = mat("wire", (0.94, 0.78, 0.34), 0.25)
    c8 = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    ed = [(a, b) for i, a in enumerate(c8) for b in c8[i + 1:] if sum(p != q for p, q in zip(a, b)) == 1]
    for a, b in ed:
        tube("w", [a, b], 0.045, wr).parent = O["fr"]
    for a in c8:
        ball("wb", a, 0.062, wr, 14).parent = O["fr"]
    k = 0.40
    f1 = glass("f1", (0.70, 0.88, 1.0), 0.17)
    O["film6"] = []
    for a, b in ed:
        o = mesh("fm", [a, b, tuple(k * q for q in b), tuple(k * q for q in a)], [(0, 1, 2, 3)], f1, smooth_shade=False)
        o.parent = O["fr"]
        O["film6"].append(o)
    O["in"] = Morph("inn", glass("inn", (1.0, 0.70, 0.86), 0.66))
    O["in"].o.parent = O["fr"]
    O["ine"] = [tube("ie", [tuple(k * q for q in a), tuple(1.05 * k * (p + q) / 2 for p, q in zip(a, b)), tuple(k * q for q in b)], 0.020, wl) for a, b in ed]
    for o in O["ine"]:
        o.parent = O["fr"]
    O["bow"] = join("bow", [lathe("b0", [(0.0, 0.0), (1.05, 0.0), (1.25, 0.42), (1.20, 0.42), (1.02, 0.06), (0.0, 0.06)], mat("bowl", (0.40, 0.66, 0.80), 0.35), seg=56), cyl("b1", (0, 0, 0.30), 1.16, 0.03, glass("soap", (0.80, 0.94, 1.0), 0.75), 56)])
    # ---- the end
    st.set("fim", 5.8, 4.6, (0.72, 0.56, 0.44), (0.42, 0.54, 0.70))
    O["you6"] = Boneco(M, you=True, s=1.6)
    O["wa6"] = wand(M, "wa6")
    b0 = ball("bb", (0, 0, 0), 1.0, film, 40)
    b1 = ball("bb", (0, 0, 0), 1.0, film2, 40)
    s0 = merge("shm", [tube("s0", [(0.80 * math.cos(a), -0.62, 0.80 * math.sin(a)) for a in [2.0 + 0.8 * i / 10 for i in range(11)]], 0.045, M["white"], taper=[0.3 + 0.9 * math.sin(PI * i / 10) for i in range(11)]), blob("s1", (0.55, -0.80, -0.38), (0.07, 0.03, 0.05), M["white"], 12)])
    O["bub"] = []
    for i in range(13):
        a = (b0, b1)[i % 2]
        O["bub"].append((a if i < 2 else copy(a), s0 if i == 0 else copy(s0), r.uniform(0.10, 0.24), r.random(), r.uniform(-1, 1)))
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "sopro":
        blow = smooth((t - 2.6) / 0.5)
        Y = O["you"].set((-0.72, 0.0, 0.03), 0.95, armL=(0.3, 0.2), armR=(1.72, -0.10), look=(0.0, 0.05), mouth="o", brow=0.8, lean=-0.05 * blow, squash=1 + 0.02 * S(t * 3), t=t)
        _ = Y
        c = V((0.42, -0.52, 1.52))
        rot = (0.05 * S(t * 1.7), 0, -0.30)
        put(O["wa"], c, rot, 1.35)
        me = O["sk"].data
        co = []
        for z in range(11):
            for x in range(11):
                u, v = x / 10 - 0.5, z / 10 - 0.5
                e = (1 - (2 * u) ** 2) * (1 - (2 * v) ** 2)
                co += [u * 1.06, -e * (0.10 * S(t * 6 + 3 * u) * (1 - blow) + 0.62 * blow * (1 + 0.10 * S(t * 11))), v * 1.06]
        me.vertices.foreach_set("co", co)
        me.update()
        put(O["sk"], c, (rot[0], 0, rot[2] + 0.62 * blow), 0.76)
        for i, o in enumerate(O["opt"]):
            put(o, ((0.16, 1.04)[i], -0.75, 0.36 + 0.10 * abs(S(t * 3.2 + i * PI / 2))), (0, 0, 0.12 * S(t * 2 + i)), 0.92 * pop(t, 0.2 + 0.35 * i, 0.35))
        for i, o in enumerate(O["blow"]):
            u = (t * 1.6 + i / 9) % 1.0
            put(o, (lerp(-0.30, 0.36, u), -0.56 + 0.05 * S(i * 2), 1.50 + (0.02 + 0.16 * u) * S(i * 2.4)), None, blow * (1 - u) * 1.1)
        return {"pts": {"o": (0.42, -0.6, 2.24)}, "t": t}
    if w == "sai":
        a = t - T_OUT
        k = smooth((a - 0.9) / 1.6)
        g = smooth(a / 0.9)
        z = 1.62 + 0.07 * S(t * 1.8)
        up = smooth((a - 2.2) / 0.35)
        O["you2"].set((-0.98, 0.0, 0.03), 0.95, armL=(lerp(0.3, 2.7, up), lerp(0.3, 0.35, up)), armR=(1.6, 0.10), look=(0.0, 0.18), mouth="o" if a < 2.2 else "laugh", brow=1.0, hop=0.08 * abs(S(t * 6)) * up, t=t)
        h = O["you2"].hand(1, (0, 0, -0.33)).translation                     # the same grip as in the last scene, all the way through
        tip = R(0.16 + 0.04 * S(t * 3), 3, "Y")
        ring_ = h + V((0, -0.03, 0)) + tip @ V((0, 0, 0.60))
        put(O["wa2"], ring_, (tip @ R(0.75, 3, "Z")).to_euler(), 0.86)
        x = lerp(-0.12, 0.56, smooth(a / 1.1))
        wob = 0.10 * math.exp(-0.75 * max(0.0, a - 0.5)) * g
        O["m2"].set((x, -0.35, z), k, lerp(0.24, 0.72, g), (0.10 * S(t), 0.35 * (1 - k) * S(t * 2), 0.4 + 0.2 * t), 1.0, wob, t)
        put(O["sh2"], (x, -0.35, z), (0, 0, 0), 0.72 * smooth((a - 2.0) / 0.5))
        return {"pts": {}, "a": a}
    if w == "puxa":
        a = t - T_PULL
        # it is pulled into a cube twice and snaps back
        p = a % 2.6
        k = 1 - smooth(p / 0.5) if p < 1.2 else smooth((p - 1.2) / 0.22) - 0.22 * math.exp(-5 * (p - 1.42)) * abs(S((p - 1.42) * 16)) * (p > 1.42)
        c = V((0, -0.1, 1.55))
        rz = 0.55 + 0.25 * S(t * 0.8)
        O["m3"].set(c, k, 0.82, (0.25, 0, rz), 1.0)
        put(O["sh3"], c, None, 0.82 * smooth((k - 0.8) / 0.2))
        for i, o in enumerate(O["ar3"]):
            an = PI / 8 + i * PI / 4
            d = 1.36 - 0.16 * ((t * 1.6) % 1.0)
            put(o, (c.x + d * C(an), -0.5, c.z + d * S(an)), (0, -PI / 2 - an, 0), 0.92 * min(1, 5 * ((t * 1.6) % 1.0), 4 * (1 - (t * 1.6) % 1.0)))
        return {"pts": {}, "a": a}
    if w == "pele":
        a = t - T_SKIN
        g = smooth((a - 1.5) / 0.6)
        O["m4"][0].set((-0.72, 0, 2.62), 0.0, 0.44, (0.28, 0, 0.55 + 0.4 * S(t * 0.9)), pop(a, 0.1, 0.35) * (1 - 0.06 * S(t * 3)))
        O["m4"][1].set((0.72, 0, 2.62), 1.0, 0.44, (0, 0, 0), pop(a, 0.4, 0.35) * (1 + 0.06 * S(t * 3)))
        put(O["sh4"], (0.72, 0, 2.62), None, 0.44 * pop(a, 0.4, 0.35))
        n = [0, 0]
        for o, k, i in O["tl"]:
            t0 = 1.5 + (0.022 * i if i < 100 else 2.9 + 0.045 * (i - 100))
            u = smooth((a - t0) / 0.35)
            n[k] += u > 0.5
            x = (-0.72, 0.72)[k] + (i % 10 - 4.5) * 0.112
            z = 0.12 + (i // 10) * 0.112
            put(o, (lerp((-0.72, 0.72)[k], x, u), -0.05 - 0.3 * S(PI * u), lerp(2.4, z, u)), (3 * (1 - u), 0, 0), min(1.0, 2.5 * u))
        _ = g
        return {"pts": {"c": (-0.72, -0.4, 1.66), "b": (0.72, -0.4, 1.36)}, "n": n, "a": a}
    if w == "juntas":
        a = t - T_MANY
        j = smooth((a - 0.3) / 0.7)
        off = smooth((a - 2.6) / 0.4)
        c = V((0, 0, 1.55))
        for i, m in enumerate(O["trio"]):
            an = PI / 2 + PI / 3 + i * 2 * PI / 3
            d = lerp(1.25, 0.56, j) + 0.015 * S(t * 5 + i)
            m.set((c.x + d * C(an), 0.10, c.z + d * S(an)), 1.0, 0.62, (0, 0, 0), 1 - off, 0.02 * (a > 0.8) * math.exp(-1.5 * max(0, a - 0.8)), t)
        k = pop(a, 1.0, 0.35) * (1 - off)
        put(O["y"], (c.x, -0.66, c.z), None, 1.05 * k)
        for i, o in enumerate(O["arc"]):
            put(o, (c.x, -0.70, c.z), None, 1.05 * pop(a, 1.3 + 0.15 * i, 0.3) * (1 - off))
        for i, (o, cx, cz) in enumerate(O["hex"]):
            q = pop(a, 2.8 + 0.30 * math.hypot(cx, cz) + 0.02 * (i % 3), 0.3)
            put(o, (cx, 0.0, c.z + cz), None, q)
        return {"pts": {"g": (0.0, -0.9, 1.06)}, "a": a}
    if w == "cubo":
        a = t - T_BONUS
        up = smooth((a - 0.4) / 1.3)
        put(O["bow"], (0, 0, 0.03), None, (1.10, 1.10, 1.0))
        z = lerp(0.94, 1.82, up)
        put(O["fr"], (0, 0, z), (0.20, 0, 0.42 + 0.38 * (t - T_BONUS)), 0.70)
        fk = smooth((a - 0.9) / 0.5)
        for o in O["film6"]:
            show(o, fk > 0.5)
        p = pop(a, 2.0, 0.45)
        O["in"].set((0, 0, 0), 0.38, 0.505, (0, 0, 0), p)
        for o in O["ine"]:
            put(o, None, None, p)
        return {"pts": {"q": (0.0, -1.2, 2.92)}, "a": a}
    if w == "fim":
        a = t - T_END
        O["you6"].set((-0.58, 0.0, 0.03), lerp(0.95, 0.60, smooth((a - 2.2) / 0.4)), armL=(0.4, 0.3), armR=(1.60, 0.10), look=(0.0, 0.05), mouth="o" if a < 2.2 else "laugh", hop=0.05 * abs(S(t * 5)) * (a > 2.2), t=t)
        h = O["you6"].hand(1, (0, 0, -0.33)).translation
        tip = R(0.16 + 0.05 * S(t * 3), 3, "Y")          # leans away from the face and turns in the fist
        put(O["wa6"], h + V((0, -0.03, 0)) + tip @ V((0, 0, 0.72)), (tip @ R(-0.2, 3, "Z")).to_euler(), 1.05)
        for i, (o, s_, q, ph, dx) in enumerate(O["bub"]):
            u = (t * 0.20 + ph) % 1.0
            p = V((h.x + 0.25 * u + (0.95 * dx + 0.25) * u, h.y - 0.35 - 0.3 * u, h.z + 0.72 + 1.35 * u + 0.06 * S(t * 2 + i)))
            s = q * min(1.0, 6 * u) * (1 if u < 0.93 else 0)
            put(o, p, None, s)
            put(s_, p, None, s)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "sopro":
        return ("VOTE!", "QUADRADA OU REDONDA?", GOLD, INK)
    if w == "sai":
        return ("SAINDO…", None) if row["a"] < 2.2 else ("REDONDA!", None, TEAL, CREAM)
    if w == "puxa":
        return ("A PELE SEMPRE PUXA", None, CREAM, INK, 60)
    if w == "pele":
        c, b = row["n"]
        return (f"{c}  X  {b}", "PEDAÇOS DE PELE, MESMO AR", CREAM if c <= 100 else GOLD, INK)
    if w == "juntas":
        return ("120 GRAUS", "SEMPRE QUE 3 SE ENCOSTAM", GOLD, INK) if row["a"] < 2.8 else ("VIROU COLMEIA", None, TEAL, CREAM)
    if w == "cubo":
        return ("BÔNUS", None, CREAM, INK) if row["a"] < 2.1 else ("BOLHA QUADRADA!", None, GOLD, INK, 64)
    return ("VOCÊ ACERTOU?", None, GOLD, INK)


EP = dict(
    end=END, title=("POR QUE A BOLHA", "É SEMPRE REDONDA?"), counter=counter, fstop=3.2,
    shots=[(0, "sopro", (0.0, 0, 1.45), 5.0, -4, 5), (T_OUT, "sopro", (0.05, 0, 1.45), 4.6, 4, 5), (T_OUT, "sai", (0, 0, 1.45), 5.0, -4, 5, "cut"), (T_PULL, "sai", (0.05, 0, 1.45), 4.7, 4, 5), (T_PULL, "puxa", (0, 0, 1.62), 5.4, -4, 5, "cut"), (T_SKIN, "puxa", (0, 0, 1.62), 5.1, 4, 5), (T_SKIN, "pele", (0, 0, 1.72), 5.6, -4, 4, "cut"), (T_MANY, "pele", (0, 0, 1.70), 5.4, 4, 4),
           (T_MANY, "juntas", (0, 0, 1.65), 5.4, -4, 3, "cut"), (T_BONUS, "juntas", (0, 0, 1.62), 5.0, 4, 3), (T_BONUS, "cubo", (0, 0, 1.60), 5.4, -4, 10, "cut"), (T_END, "cubo", (0, 0, 1.75), 4.9, 4, 10), (T_END, "fim", (0.05, 0, 1.62), 5.2, -4, 5, "cut"), (T_CARD - 0.1, "fim", (0.05, 0, 1.62), 5.0, 3, 5), (T_CARD + 1.2, "fim", (0.05, 0, 0.95), 7.6, 3, 5)],
    caps=[(0.0, "O ARO É QUADRADO"), (2.4, "A BOLHA SAI QUADRADA?", GOLD, INK), (T_OUT, "ELA SAI TREMENDO…"), (T_OUT + 2.2, "…E VIRA UMA BOLA", TEAL, CREAM), (T_PULL, "A PELE PUXA PRA DENTRO"), (T_PULL + 2.6, "ELA QUER SER A MENOR POSSÍVEL", GOLD, INK), (T_SKIN, "O MESMO AR DENTRO DOS DOIS"), (T_SKIN + 1.6, "QUANTA PELE CADA UM GASTA?"), (T_SKIN + 4.4, "O CUBO GASTA 24% A MAIS", RED, CREAM), (T_MANY, "E QUANDO ELAS SE JUNTAM?"), (T_MANY + 1.3, "OS ÂNGULOS FICAM IGUAIS", GOLD, INK), (T_BONUS, "DÁ PRA FAZER UMA QUADRADA?"), (T_BONUS + 2.1, "SÓ PRESA ENTRE OUTRAS SEIS", TEAL, CREAM), (T_END, "SOZINHA, É SEMPRE BOLA"), (T_END + 2.2, "O QUE VOCÊ VOTOU?", GOLD, INK)],
    tags=[(0.6, T_OUT, "o", "QUADRADO", CREAM, INK, 0, 38), (T_SKIN + 3.8, T_MANY, "c", "CUBO", GOLD, INK, 0, 38), (T_SKIN + 3.8, T_MANY, "b", "BOLA", TEAL, CREAM, 0, 38), (T_MANY + 1.6, T_MANY + 2.7, "g", "120°", CREAM, INK, 0, 40)],
    card=(T_CARD, [(TEAL, "A PELE PUXA PRA DENTRO", "e fica do menor tamanho possível"), (GOLD, "A BOLA É QUEM GASTA MENOS", "o cubo gasta 24% a mais"), (RED, "QUADRADA? SÓ ENTRE OUTRAS", "presa no meio de seis bolhas")], "PRÓXIMO: POR QUE O PÃO CAI COM A MANTEIGA PRA BAIXO?"),
    cues=[(0.1, "squeak.wav", 0.25), (0.6, "ding.wav", 0.3), (2.6, "wind_mighty.wav", 0.16), (T_OUT + 0.1, "boing.wav", 0.35), (T_OUT + 2.2, "sparkle.wav", 0.5), *[(T_PULL + 2.6 * i + 0.1, "slide-down.wav", 0.25) for i in range(2)], *[(T_PULL + 2.6 * i + 1.25, "boing.wav", 0.45) for i in range(2)], (T_SKIN + 0.1, "puff.wav", 0.3), (T_SKIN + 0.4, "puff.wav", 0.3), *[(T_SKIN + 1.5 + 0.18 * i, "clink.wav", 0.16) for i in range(12)], *[(T_SKIN + 4.4 + 0.12 * i, "clonk.wav", 0.18) for i in range(9)], (T_MANY + 0.9, "boing.wav", 0.35), (T_MANY + 1.4, "ding.wav", 0.4), *[(T_MANY + 2.8 + 0.12 * i, "clink.wav", 0.18) for i in range(8)], (T_BONUS + 0.4, "splash.wav", 0.35), (T_BONUS + 2.0, "power-up.wav", 0.45), (T_END, "puff.wav", 0.3), *[(T_END + 0.5 * i, "clink.wav", 0.14) for i in range(7)], (T_END + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

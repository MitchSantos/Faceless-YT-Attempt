"""CuboLab EP101: "Por que o pinguim não congela o pé?" (warm blood beside cold blood). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_CUT, T_NEAR, T_WITHOUT, T_DUCK, T_ASK, T_CARD = 5.6, 11.4, 19.6, 26.4, 31.6, 36.8
WARM, COLD = (0.92, 0.20, 0.14), (0.16, 0.42, 0.88)
BLUE = (62, 140, 214)


def mix(a, b, k):
    k = min(1.0, max(0.0, k))
    return tuple(x + (y - x) * k for x, y in zip(a, b))


class Pinguim:
    """A clay penguin that looks at us, about 1.5 tall at s 1."""

    def __init__(self, M, blue=False):
        bk, wh, og = mat("pbk", (0.13, 0.15, 0.20), 0.45), mat("pwh", (0.95, 0.94, 0.90), 0.5), mat("pog", (0.95, 0.52, 0.16), 0.4)
        ye = mat("pye", (0.98, 0.78, 0.30), 0.4)
        self.root = empty("ping")
        self.body = empty("pb", (0, 0, 0), self.root)
        self.head = empty("ph", (0, 0, 1.06), self.body)
        self.belly = blob("b1", (0, -0.165, 0.55), (0.325, 0.285, 0.45), wh, 40)
        for o in [lathe("b0", [(0.0, 0.10), (0.26, 0.11), (0.38, 0.28), (0.41, 0.52), (0.36, 0.80), (0.27, 1.00), (0.0, 1.10)], bk, seg=44, sub=1), self.belly, prism("tl", [(-0.10, 0.0), (0.10, 0.0), (0.0, 0.20)], 0.05, bk, (0, 0.34, 0.06), bevel=0.01, rot=(1.9, 0, 0))]:
            o.parent = self.body
        for o in [blob("h0", (0, 0, 0.10), (0.265, 0.255, 0.245), bk, 36), *[blob("h1", (q * 0.095, -0.165, 0.10), (0.115, 0.105, 0.135), wh, 24) for q in (-1, 1)], *[blob("h2", (q * 0.105, -0.262, 0.125), (0.032, 0.020, 0.044), M["eye"], 16) for q in (-1, 1)], *[ball("h3", (q * 0.105 + 0.010, -0.280, 0.142), 0.010, M["white"], 8) for q in (-1, 1)], blob("h4", (0, -0.300, 0.050), (0.062, 0.105, 0.036), og, 20), *[blob("h5", (q * 0.205, -0.075, 0.00), (0.055, 0.09, 0.085), ye, 16) for q in (-1, 1)]]:
            o.parent = self.head
        self.wing, self.foot = [], []
        for q in (-1, 1):
            g = empty("pw", (q * 0.33, 0, 0.88), self.body)
            blob("w0", (q * 0.035, 0, -0.27), (0.055, 0.135, 0.31), bk, 24).parent = g
            self.wing.append(g)
            f = empty("pf", (q * 0.17, -0.02, 0.0), self.root)
            for o in [blob("f0", (0, -0.09, 0.045), (0.12, 0.17, 0.045), og, 22), *[blob("f1", (k * 0.072, -0.22, 0.036), (0.038, 0.062, 0.032), og, 14) for k in (-1, 0, 1)], cyl("f2", (0, 0.0, 0.10), 0.055, 0.14, og, 18)]:
                o.parent = f
            self.foot.append(f)

    def set(self, loc, face=0.0, s=1.0, t=0.0, wings=0.12, look=(0.0, 0.0), walk=None, shake=0.0, tilt=0.0):
        put(self.root, loc, (0, 0, face), s)
        if s <= 1e-4:
            return self
        sw = 0.0 if walk is None else math.sin(walk * 2 * PI)
        self.body.rotation_euler = (tilt, 0.09 * sw + shake * 0.03 * math.sin(t * 47), 0)
        self.body.scale = (1, 1, 1 + 0.010 * math.sin(t * 2.6))
        self.head.rotation_euler = (-look[1], 0, look[0])
        for i, q in enumerate((-1, 1)):
            w = wings[i] if isinstance(wings, tuple) else wings
            self.wing[i].rotation_euler = (0, -q * w, 0)
            up = 0.0 if walk is None else max(0.0, q * sw) * 0.07
            self.foot[i].location.z = up
        return self


def thermo(name, M):
    """A thermometer, 1.3 tall; the red column is a separate piece with its foot on z 0.20."""
    g = [box("t0", (0, 0.02, 0.66), (0.30, 0.05, 1.36), mat("tcard", (0.95, 0.92, 0.84), 0.5), 0.05), *[box("t1", (0.085, -0.012, 0.30 + 0.115 * k), (0.07 if k % 2 else 0.11, 0.01, 0.012), M["dark"], 0.0) for k in range(9)], ball("t2", (-0.05, -0.03, 0.17), 0.075, mat("tred", (0.88, 0.16, 0.12), 0.3), 22)]
    return join(name, g), cyl(name + "c", (0, 0, 0), 0.032, 1.0, mat("tred", (0.88, 0.16, 0.12), 0.3), 16)


def setth(th, x, y, z, k, s=1.0):
    put(th[0], (x, y, z), None, s)
    h = 0.12 + 0.88 * k
    put(th[1], (x - 0.05 * s, y - 0.03 * s, z + (0.17 + h / 2) * s), None, (s, s, h * s) if s > 0.01 else 0.0)


def duck(M, name):
    br, gr, wh, og = mat("dbr", (0.62, 0.48, 0.36), 0.5), mat("dgr", (0.14, 0.44, 0.30), 0.35), mat("dwh", (0.94, 0.93, 0.89), 0.5), mat("pog", (0.95, 0.52, 0.16), 0.4)
    q = [blob("d0", (0, 0, 0.50), (0.42, 0.27, 0.24), br, 32), blob("d1", (0.40, 0, 0.60), (0.16, 0.12, 0.09), wh, 20), blob("d2", (0.02, -0.20, 0.54), (0.27, 0.09, 0.15), mat("dbr2", (0.48, 0.36, 0.28), 0.5), 24), tube("d3", bez([(-0.28, 0, 0.60), (-0.40, 0, 0.78), (-0.38, 0, 0.98)], 8), 0.115, dgr if False else gr), ring("d4", (-0.345, 0, 0.74), 0.112, 0.022, wh, (0, -0.45, 0), 26), blob("d5", (-0.40, 0, 1.06), (0.17, 0.145, 0.145), gr, 26), blob("d6", (-0.60, 0, 1.03), (0.115, 0.075, 0.032), mat("dbk", (0.94, 0.76, 0.24), 0.4), 18)]
    q += [ball("d7", (-0.46, s_ * 0.130, 1.10), 0.026, M["eye"], 12) for s_ in (-1, 1)]
    for s_ in (-1, 1):
        q += [cyl("d8", (0.02, s_ * 0.11, 0.18), 0.030, 0.32, og, 14), prism("d9", [(-0.17, 0.0), (0.05, 0.0), (0.05, 0.035), (-0.17, 0.035)], 0.17, og, (0.0, s_ * 0.11, 0.0), bevel=0.012)]
    return join(name, q)


def ice(name, w, d):
    m = mat("icem", (0.72, 0.88, 0.96), 0.15)
    o = box(name, (0, 0, 0), (w, d, 0.16), m, 0.05)
    return o


def build(st):
    M = st.M
    O = {}
    r = random.Random(4)
    snow = M["white"]

    def flakes(n=26):
        s0 = ball("sn", (0, 0, 0), 0.030, snow, 8)
        return [(s0 if k == 0 else copy(s0), r.uniform(-2.0, 2.0), r.uniform(-0.6, 1.4), r.random()) for k in range(n)]
    # ---- barefoot on the ice
    st.set("gelo", 5.8, 4.6, (0.82, 0.90, 0.95), (0.40, 0.58, 0.76))
    ice("ic", 3.5, 2.0).location = (0, 0, 0.08)
    O["you"] = Boneco(M, you=True, s=1.45)
    for i in (0, 1):
        for c in O["you"].leg[i].children:
            if c.name.startswith("shoe"):
                c.data.materials[0] = M["skin"][0]
    O["p1"] = Pinguim(M)
    O["fl1"] = flakes()
    # ---- cut open
    st.set("corte", 5.8, 4.6, (0.82, 0.90, 0.95), (0.86, 0.70, 0.56))
    ice("ic", 3.5, 2.0).location = (0, 0, 0.08)
    O["p2"] = Pinguim(M)
    O["win"] = join("win", [blob("w0", (0, -0.405, 0.50), (0.250, 0.085, 0.37), mat("pink", (0.98, 0.64, 0.56), 0.5), 36)])
    hp = [(0.0, -0.11)] + [(0.115 * math.sin(a) ** 3 * 1.05, 0.0085 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in [PI - 2 * PI * k / 32 for k in range(1, 32)]]
    O["hrt"] = prism("hrt", hp, 0.07, mat("hrt", (0.88, 0.14, 0.18), 0.3), bevel=0.02)
    O["v2"] = [tube("v%d" % k, bez([(0.02 + 0.05 * k, -0.505, 0.72), (0.10 + 0.05 * k, -0.53, 0.55), (0.14 + 0.055 * k, -0.51, 0.30), (0.145 + 0.055 * k, -0.33, 0.15), (0.145 + 0.055 * k, -0.24, 0.10)], 16), 0.020, mat("vr" if k == 0 else "vb", WARM if k == 0 else COLD, 0.3)) for k in (0, 1)]
    O["dr2"] = [ball("dr", (0, 0, 0), 0.030, mat("vrl" if k % 2 == 0 else "vbl", (1.0, 0.56, 0.48) if k % 2 == 0 else (0.60, 0.80, 1.0), 0.3), 12) for k in range(8)]
    # ---- the two lines, very close
    st.set("perto", 5.8, 4.6, (0.82, 0.90, 0.95), (0.96, 0.76, 0.66))
    O["seg"] = []
    sgm = tint("sgm", 0.0, False)
    for k, x in enumerate((-0.30, 0.30)):
        q = []
        for i in range(28):
            c = mesh("sg", [(0.235 * math.cos(2 * PI * k / 40), 0.235 * math.sin(2 * PI * k / 40), h) for h in (0.0, 0.1185) for k in range(40)], [(k, (k + 1) % 40, 40 + (k + 1) % 40, 40 + k) for k in range(40)], sgm)
            c.location = (x, 0, 0.36 + 0.1175 * i)
            q.append(c)
        O["seg"].append(q)
    O["cel"] = [ball("ce", (0, 0, 0), 0.075, tint("cem", 0.0, 0.3), 16) for _ in range(12)]
    O["ht"] = [prism("ha", [(-0.10, -0.030), (0.02, -0.030), (0.02, -0.080), (0.12, 0.0), (0.02, 0.080), (0.02, 0.030), (-0.10, 0.030)], 0.04, mat("ha", (1.0, 0.74, 0.22), 0.3, emit=(1.0, 0.6, 0.1), strength=0.7), bevel=0.006) for _ in range(7)]
    O["arr"] = [prism("ar", [(-0.05, -0.20), (0.05, -0.20), (0.05, 0.04), (0.13, 0.04), (0.0, 0.22), (-0.13, 0.04), (-0.05, 0.04)], 0.05, mat("ar%d" % k, (WARM, COLD)[k], 0.4), bevel=0.01) for k in (0, 1)]
    O["ft"] = blob("ft", (0, 0, 0), (0.95, 0.60, 0.30), mat("pog", (0.95, 0.52, 0.16), 0.4), 36)
    # ---- with and without
    st.set("sem", 5.8, 4.6, (0.82, 0.90, 0.95), (0.36, 0.46, 0.62))
    ice("ic", 3.6, 2.0).location = (0, 0, 0.08)
    O["p4"] = [Pinguim(M), Pinguim(M)]
    O["t4"] = [thermo("th%d" % k, M) for k in (0, 1)]
    O["frost"] = [blob("fr", (0, 0, 0), (0.10, 0.10, 0.07), mat("fro", (0.80, 0.92, 1.0), 0.3), 14) for _ in range(9)]
    O["fpos"] = [(r.uniform(-0.38, 0.38), r.uniform(-0.42, -0.05), r.uniform(0.7, 1.3)) for _ in range(9)]
    O["loss"] = [tube("ls", [(0, 0, 0)] * 13, 0.024, mat("loss", (1.0, 0.56, 0.36), 0.4), taper=[0.3 + 0.8 * math.sin(PI * k / 12) for k in range(13)]) for _ in range(4)]
    # ---- the duck does it too
    st.set("pato", 5.8, 4.6, (0.82, 0.90, 0.95), (0.62, 0.76, 0.80))
    ice("ic", 3.6, 2.2).location = (0, 0, 0.08)
    O["dk"] = [duck(M, "dk%d" % k) for k in range(2)]
    O["p5"] = Pinguim(M)
    for x, y, s in ((-1.4, 1.25, 1.0), (1.45, 1.35, 0.8)):
        q = [cyl("rd", (x + 0.13 * k, y + 0.04 * (k % 2), 0.55 * s + 0.08 * (k % 3)), 0.018, 1.1 * s + 0.16 * (k % 3), mat("reed", (0.70, 0.62, 0.36), 0.6), 10) for k in range(5)] + [cyl("rt", (x + 0.13 * k, y + 0.04 * (k % 2), 1.16 * s + 0.16 * (k % 3)), 0.045, 0.24, mat("reedt", (0.44, 0.28, 0.18), 0.6), 14) for k in range(5)]
        _ = q
    O["fl5"] = flakes(18)
    # ---- cold feet
    st.set("fim", 5.8, 4.6, (0.72, 0.56, 0.44), (0.56, 0.70, 0.72))
    O["you6"] = Boneco(M, you=True, s=1.55)
    O["p6"] = Pinguim(M)
    so = [mat("so%d" % k, c, 0.7) for k, c in enumerate(((0.88, 0.30, 0.28), (0.96, 0.92, 0.84)))]
    O["sock"] = [join("sk", [cyl("s%d" % j, (0, 0, 0.045 + 0.05 * j), 0.105, 0.052, so[j % 2], 24) for j in range(5)] + [blob("sf", (0, -0.100, 0.045), (0.135, 0.19, 0.070), so[0], 20)]) for _ in range(2)]
    return O


def snowfall(L, t):
    for o, x, y, ph in L:
        u = (t * 0.30 + ph) % 1.0
        put(o, (x + 0.12 * math.sin(t + ph * 9), y, 4.4 - 4.2 * u))


def along(ps, u):
    u = min(0.9999, max(0.0, u)) * (len(ps) - 1)
    i = int(u)
    return ps[i].lerp(ps[i + 1], u - i)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "gelo":
        snowfall(O["fl1"], t)
        O["you"].set((-0.62, -0.10, 0.16), 0.12, armL=(1.5 + 0.7 * S(t * 13), 0.7), armR=(1.5 - 0.7 * S(t * 13), 0.7), legs=(0.9 * max(0, S(t * 9.5)), 0.9 * max(0, -S(t * 9.5))), hop=0.13 * abs(S(t * 9.5)), mouth="o", brow=1.0, look=(0.2 * S(t * 2), -0.15), t=t)
        O["p1"].set((0.72, -0.10, 0.16), -0.15 - 0.25 * smooth((t - 1.0) / 0.5), 1.25, t=t, look=(-0.35 * smooth((t - 1.0) / 0.5) * (1 if t < 3.4 else 0.2), 0.0), wings=0.14 if t < 3.2 else 0.30)
        return {"pts": {"y": (-0.62, -0.6, 2.05), "p": (0.72, -0.6, 2.05)}, "sec": t}
    if w == "corte":
        a = t - T_CUT
        s = 1.95
        O["p2"].set((0, 0.05, 0.16), 0.0, s, t=t, look=(0.12 * S(t * 1.4), -0.12), wings=0.16)
        k = pop(a, 0.6, 0.45)
        base = V((0, 0.05, 0.16))
        put(O["win"], base + V((0, -0.405, 0.50)) * s * (1 - k), None, s * k if k > 0.02 else 0.0)      # it grows from the middle of the belly
        put(O["hrt"], base + V((-0.07, -0.515, 0.70)) * s, None, s * 0.95 * k * (1 + 0.09 * max(0, S(t * 7))))
        for i, o in enumerate(O["v2"]):
            put(o, base, None, s * pop(a, (1.2, 2.8)[i], 0.4))
        P = [bez([(0.02 + 0.05 * q, -0.530, 0.72), (0.10 + 0.05 * q, -0.555, 0.55), (0.14 + 0.055 * q, -0.535, 0.30), (0.145 + 0.055 * q, -0.355, 0.15), (0.145 + 0.055 * q, -0.265, 0.10)], 24) for q in (0, 1)]
        for i, o in enumerate(O["dr2"]):
            q = i % 2
            u = (t * 0.45 + (i // 2) / 4) % 1.0
            p = along([V(x) for x in P[q]], u if q == 0 else 1 - u)
            put(o, base + p * s, None, s * 0.8 if a > (1.5, 3.1)[q] else 0.0)
        return {"pts": {"r": (-0.36, -1.2, 0.92), "b": (0.62, -1.2, 1.12)}, "a": a}
    if w == "perto":
        a = t - T_NEAR
        on = smooth((a - 1.6) / 1.4)                            # the heat starts to jump across
        n = len(O["seg"][0])
        ca = []
        for i in range(n):
            u = i / (n - 1)                                     # 0 foot, 1 belly
            down = mix(WARM, mix(COLD, WARM, u), 0.92 * on)
            up = mix(COLD, mix(COLD, WARM, u), 0.92 * on)
            O["seg"][0][i].color = (*down, 1)
            O["seg"][1][i].color = (*up, 1)
            ca.append((down, up))
        for i, o in enumerate(O["cel"]):
            q = i % 2
            u = (t * 0.30 + (i // 2) / 6) % 1.0
            z = 0.42 + 3.17 * ((1 - u) if q == 0 else u)
            j = int(((1 - u) if q == 0 else u) * (n - 1))
            c = mix(ca[j][q], (1, 1, 1), 0.45)
            o.color = (*c, 1)
            put(o, ((-0.30, 0.30)[q] + 0.07 * S(i * 2.1), -0.215, z), None, 1.0)
        for i, o in enumerate(O["ht"]):
            u = (t * 0.9 + i * 0.37) % 1.0
            put(o, (lerp(-0.26, 0.30, smooth(u)), -0.32, 0.80 + 0.40 * i), None, 1.15 * on * min(1, 5 * u, 5 * (1 - u)))
        put(O["arr"][0], (-0.88, 0, 1.70 + 0.05 * S(t * 4)), (0, PI, 0), 1.25)
        put(O["arr"][1], (0.88, 0, 1.70 + 0.05 * S(t * 4)), None, 1.25)
        put(O["ft"], (0, -0.05, 0.26))
        return {"pts": {"b": (0, -0.6, 3.02), "f": (0, -0.75, 0.52)}, "a": a}
    if w == "sem":
        a = t - T_WITHOUT
        cold = smooth((a - 1.4) / 3.0)
        O["p4"][0].set((-0.92, 0.0, 0.16), 0.12, 1.12, t=t, look=(0.12 * S(t * 1.6), 0), wings=0.14 + 0.1 * abs(S(t * 3)) * (a > 3.5))
        O["p4"][1].set((0.62, 0.0, 0.16), -0.05, 1.12, t=t, look=(0.10 * S(t * 23) * cold, -0.1), wings=0.10 - 0.06 * cold, shake=cold)
        setth(O["t4"][0], -0.26, -0.45, 0.17, 0.86, 1.0)
        setth(O["t4"][1], 1.24, -0.45, 0.17, lerp(0.86, 0.18, cold), 1.0)
        for i, (o, (x, y, sz)) in enumerate(zip(O["frost"], O["fpos"])):
            put(o, (0.62 + x, y, 0.17), None, sz * pop(a, 2.2 + 0.2 * i, 0.4))
        for i, o in enumerate(O["loss"]):
            u = (t * 0.8 + i / 4) % 1.0
            x = 0.62 + (-0.42, -0.20, 0.22, 0.44)[i]
            z = 0.24 + 0.22 * u
            retube(o, bez([V((x + 0.05 * S(t * 3 + i + 5 * v), -0.72, z + 0.34 * v)) for v in (0, 0.25, 0.5, 0.75, 1)], 12), [0.3 + 0.8 * S(PI * k / 12) for k in range(13)])
            show(o, 1.0 < a and 0.05 < u < 0.92)
        return {"pts": {"a": (-0.92, -0.6, 2.05), "b": (0.62, -0.6, 2.05)}, "a": a}
    if w == "pato":
        a = t - T_DUCK
        snowfall(O["fl5"], t)
        for k, o in enumerate(O["dk"]):
            x0 = (0.34, 1.14)[k]
            x = x0 + lerp(1.6, 0.0, smooth(a / 1.6))
            go = a < 1.6
            put(o, (x, (-0.45, 0.35)[k], 0.16), (0.07 * S(t * 11 + k) if go else 0.0, 0.03 * S(t * 2.2 + k), 0.12), (1.30, 1.02)[k])
        O["p5"].set((lerp(-2.6, -0.98, smooth((a - 1.9) / 1.0)), 0.10, 0.16), 0.5, 1.12, t=t, walk=a * 1.6 if 1.9 < a < 2.9 else None, wings=(0.14, 0.14 + 1.3 * smooth((a - 2.9) / 0.4) * (0.8 + 0.2 * S(t * 9))), look=(0.2, 0))
        return {"pts": {"d": (0.30, -0.8, 2.02)}, "a": a}
    if w == "fim":
        a = t - T_ASK
        g = smooth((a - 1.0) / 0.35)
        O["you6"].set((-0.62, -0.10, 0.03), 0.10, armL=(0.4, 0.3), armR=(0.4, 0.3) if a < 2.2 else (1.3, 0.7), hop=0.05 * abs(S(t * 5)) * g, look=(0.35, -0.15) if a < 2.2 else (0.0, 0.0), mouth="smile" if a < 1.2 else "laugh", t=t)
        O["p6"].set((0.72, -0.10, 0.03), -0.25, 1.35, t=t, look=(lerp(-0.3, 0.12 * S(t * 2), g), lerp(-0.2, 0.0, g)), wings=0.14 + 0.75 * abs(S(t * 5)) * g)
        k = pop(a, 0.5, 0.4)
        F = T((0.72, -0.10, 0.03)) @ R(-0.25, 4, "Z")
        for i, q in enumerate((-1, 1)):
            p = F @ V((q * 0.17 * 1.35, -0.055, 0.0))
            put(O["sock"][i], (p.x, p.y, 0.035 + 0.5 * (1 - min(1, k))), (0, 0, -0.25), 1.62 * k)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "gelo":
        s = int(row["sec"])
        return (f"{s} SEGUNDO{'S' if s != 1 else ''}", "DESCALÇO NO GELO", CREAM, INK)
    if w == "corte":
        return ("DESCE QUENTE", None, RED, CREAM) if row["a"] < 2.8 else ("SOBE GELADO", None, BLUE, CREAM)
    if w == "perto":
        return ("UM AO LADO DO OUTRO", None, CREAM, INK, 58) if row["a"] < 2.2 else ("O CALOR PULA DE LADO", None, GOLD, INK, 58)
    if w == "sem":
        return ("COM X SEM O TRUQUE", None, CREAM, INK, 58) if row["a"] < 3.4 else ("ELE IA GELAR TODO", None, BLUE, CREAM, 58)
    if w == "pato":
        return ("PATO: MESMO TRUQUE", None, TEAL, CREAM, 58)
    return ("PÉ GELADO", None, CREAM, INK) if row["a"] < 2.0 else ("MANDE PRA ESSA PESSOA", None, GOLD, INK, 52)


EP = dict(
    end=END, title=("POR QUE O PINGUIM", "NÃO CONGELA O PÉ?"), counter=counter, fstop=3.2,
    shots=[(0, "gelo", (0.05, 0, 1.40), 5.0, -4, 7), (T_CUT, "gelo", (0.05, 0, 1.38), 4.7, 4, 7), (T_CUT, "corte", (0, 0, 1.72), 5.4, -4, 5, "cut"), (T_CUT + 1.6, "corte", (0.06, 0, 0.94), 2.75, 0, 6), (T_NEAR, "corte", (0.12, 0, 0.90), 2.6, 4, 6), (T_NEAR, "perto", (0, 0, 1.90), 5.2, -4, 3, "cut"), (T_WITHOUT, "perto", (0, 0, 1.90), 4.9, 4, 3),
           (T_WITHOUT, "sem", (0.10, 0, 1.40), 5.7, -3, 6, "cut"), (T_DUCK, "sem", (0.10, 0, 1.38), 5.5, 3, 6), (T_DUCK, "pato", (-0.05, 0, 1.45), 5.2, -4, 6, "cut"), (T_ASK, "pato", (-0.10, 0, 1.45), 5.0, 4, 6), (T_ASK, "fim", (0.05, 0, 1.42), 5.0, -4, 6, "cut"), (T_CARD - 0.1, "fim", (0.05, 0, 1.42), 4.8, 3, 6), (T_CARD + 1.2, "fim", (0.05, 0, 0.92), 7.6, 3, 6)],
    caps=[(0.0, "VOCÊ NÃO AGUENTA"), (2.6, "ELE NEM LIGA", GOLD, INK), (T_CUT, "O SEGREDO ESTÁ NA PERNA"), (T_CUT + 1.2, "O SANGUE DESCE QUENTE", RED, CREAM), (T_CUT + 2.8, "E VOLTA GELADO DO PÉ", BLUE, CREAM), (T_NEAR, "OS DOIS CAMINHOS SE ENCOSTAM"), (T_NEAR + 2.2, "O QUENTE ESQUENTA O GELADO", GOLD, INK), (T_NEAR + 5.0, "O PÉ RECEBE SÓ O NECESSÁRIO", TEAL, CREAM), (T_WITHOUT, "COM O TRUQUE: BARRIGA QUENTE"), (T_WITHOUT + 1.6, "SEM: O CALOR FOGE PELO PÉ", RED, CREAM), (T_WITHOUT + 4.2, "O FRIO SUBIRIA PRA BARRIGA", BLUE, CREAM), (T_DUCK, "OLHE O PATO NO LAGO GELADO"), (T_DUCK + 2.4, "ELE FAZ IGUALZINHO", TEAL, CREAM), (T_ASK, "MEIA AJUDA TAMBÉM"), (T_ASK + 2.0, "QUEM TEM O PÉ MAIS GELADO?", GOLD, INK)],
    tags=[(0.4, T_CUT, "y", "AI! AI! AI!", RED, CREAM, 0, 38), (2.7, T_CUT, "p", "TRANQUILO", TEAL, CREAM, 0, 38), (T_CUT + 1.7, T_NEAR, "r", "QUENTE", RED, CREAM, 0, 38), (T_CUT + 3.1, T_NEAR, "b", "GELADO", BLUE, CREAM, 0, 38), (T_NEAR + 0.3, T_WITHOUT, "b", "BARRIGA", CREAM, INK, 0, 38), (T_NEAR + 0.3, T_WITHOUT, "f", "PÉ: POUCO ACIMA DE 0 °C", CREAM, INK, 0, 34), (T_WITHOUT + 0.3, T_DUCK, "a", "COM", TEAL, CREAM, 0, 40), (T_WITHOUT + 0.5, T_DUCK, "b", "SEM", RED, CREAM, 0, 40), (T_DUCK + 1.8, T_ASK, "d", "PÉ GELADO, CORPO QUENTE", CREAM, INK, 0, 34)],
    card=(T_CARD, [(RED, "O SANGUE DESCE QUENTE", "bem do lado do que sobe gelado"), (GOLD, "O CALOR PULA DE UM PRO OUTRO", "e quase nada se perde no gelo"), (TEAL, "O PÉ FICA SÓ ACIMA DE 0 °C", "não congela, e o corpo segue quente")], "PRÓXIMO: POR QUE A BOLHA É SEMPRE REDONDA?"),
    cues=[*[(0.1 + 0.33 * i, "squeak.wav", 0.22) for i in range(15)], (2.6, "ding.wav", 0.35), (T_CUT + 0.6, "zip-up.wav", 0.4), *[(T_CUT + 1.0 + 0.9 * i, "stomp.wav", 0.18) for i in range(5)], (T_CUT + 1.2, "slide-down.wav", 0.3), (T_CUT + 2.8, "zip-up.wav", 0.3), (T_NEAR, "puff.wav", 0.3), (T_NEAR + 2.0, "power-up.wav", 0.35), *[(T_NEAR + 2.4 + 0.6 * i, "clink.wav", 0.18) for i in range(9)], (T_NEAR + 5.0, "ding.wav", 0.4), (T_WITHOUT + 1.6, "slide-down.wav", 0.35), *[(T_WITHOUT + 2.2 + 0.2 * i, "clink.wav", 0.22) for i in range(9)], (T_WITHOUT + 4.2, "clonk.wav", 0.35), (T_DUCK + 0.2, "squeak.wav", 0.35), (T_DUCK + 0.7, "squeak.wav", 0.3), (T_DUCK + 2.4, "ding.wav", 0.4), (T_ASK + 0.5, "boing.wav", 0.45), (T_ASK + 2.0, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

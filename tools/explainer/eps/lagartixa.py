"""CuboLab EP89: "Como a lagartixa anda no teto?" (half a million hairs per foot). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, pop, prism, put, ramp, retube, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_NO, T_FOOT, T_HAIR, T_TIP, T_PULL, T_ANT, T_PEEL, T_END, T_CARD = 3.2, 7.6, 12.0, 16.6, 19.4, 23.4, 28.0, 32.4, 36.8


class Gecko:
    """A clay gecko, flat on the ground, nose to the left (-x), its back up (+z), feet at z 0."""

    def __init__(self, M, s=1.0):
        skin, spot, belly = mat("gskin", (0.52, 0.72, 0.36), 0.45), mat("gspot", (0.88, 0.60, 0.24)), mat("gbelly", (0.92, 0.88, 0.68))
        self.k = s
        self.root = empty("gecko")
        q = [tube("g0", bez([(-0.42, 0, 0.20), (0, 0, 0.21), (0.42, 0, 0.17)], 14), 0.175, skin, taper=[0.72, 0.86, 0.95, 1, 1.03, 1.05, 1.05, 1.04, 1.02, 0.98, 0.92, 0.84, 0.75, 0.64, 0.52], res=10), blob("gb", (0.0, 0, 0.13), (0.40, 0.145, 0.12), belly, 24)]
        q += [blob("sp", (x, y, z), (0.050, 0.045, 0.022), spot, 14) for x, y, z in ((-0.24, 0.06, 0.365), (-0.08, -0.07, 0.385), (0.10, 0.06, 0.385), (0.26, -0.04, 0.345), (-0.16, -0.12, 0.33), (0.18, -0.12, 0.33), (0.02, 0.13, 0.34))]
        for o in q:
            o.parent = self.root
        self.tail = tube("gt", [(0, 0, 0)] * 15, 0.095, skin, taper=[1.0 - 0.062 * k for k in range(15)], res=8)
        self.tail.parent = self.root
        self.h = empty("gh", (-0.52, 0, 0.22), self.root)
        q = [blob("h0", (-0.08, 0, 0.0), (0.235, 0.195, 0.145), skin, 32), blob("h1", (-0.10, 0, -0.055), (0.205, 0.170, 0.10), belly, 28)]
        self.eye = []
        for s_ in (-1, 1):
            e = join("ge", [ball("e0", (0, 0, 0), 0.085, mat("gwhite", (0.96, 0.94, 0.82), 0.25), 24), blob("e1", (-0.035, s_ * 0.060, 0.012), (0.040, 0.030, 0.052), M["eye"], 18), ball("e2", (-0.055, s_ * 0.082, 0.034), 0.013, M["white"], 10)], (-0.10, s_ * 0.135, 0.105))
            q.append(e)
            self.eye.append(e)
        q += [tube("gm", bez([(-0.12, s_ * 0.186, -0.040), (-0.24, s_ * 0.135, -0.055), (-0.312, 0, -0.045)], 10), 0.010, M["eye"]) for s_ in (-1, 1)]
        for o in q:
            o.parent = self.h
        self.leg = []
        for x, s_ in ((-0.28, -1), (-0.28, 1), (0.30, -1), (0.30, 1)):
            pad = merge("pad", [blob("p0", (0, 0, 0.022), (0.075, 0.075, 0.028), skin, 18), *[tube("p1", [(0, 0, 0.022), (0.125 * math.cos(a), 0.125 * math.sin(a), 0.018)], 0.022, skin) for a in [i * 2 * PI / 6.2 for i in range(5)]], *[blob("p2", (0.150 * math.cos(a), 0.150 * math.sin(a), 0.018), (0.047, 0.047, 0.020), spot, 14) for a in [i * 2 * PI / 6.2 for i in range(5)]]])
            leg = tube("gl", [(0, 0, 0)] * 9, 0.052, skin, taper=[1.15, 1.1, 1.05, 1.0, 0.95, 0.92, 0.9, 0.88, 0.85], res=6)
            pad.parent = leg.parent = self.root
            self.leg.append((leg, pad, x, s_))

    def set(self, M4, walk=0.0, t=0.0, look=(0.0, 0.0), eyes=1.0, s=1.0, lift=None):
        """M4: where it is, as a matrix; walk: distance it has walked."""
        self.root.matrix_basis = M4 @ cena.Matrix.Scale(self.k * s, 4)
        self.h.rotation_euler = (0, look[1], look[0])
        q = (t + 0.7) % 3.4
        e = eyes * (1 - max(0.0, 1 - abs(q - 0.1) / 0.07))
        for o in self.eye:
            o.scale = (1, 1, max(0.12, e))
        for i, (leg, pad, x, s_) in enumerate(self.leg):
            u = walk / 0.36 + (0.0 if i in (0, 3) else 0.5)
            u -= math.floor(u)
            f = (lerp(-0.13, 0.13, u / 0.6) if u < 0.6 else lerp(0.13, -0.13, smooth((u - 0.6) / 0.4)))
            up = 0.0 if u < 0.6 else 0.10 * math.sin(PI * (u - 0.6) / 0.4)
            if lift and lift[0] == i:
                up = max(up, lift[1])
            a = V((x * 1.05, s_ * 0.11, 0.20))
            c = V((x * 1.25 + f, s_ * 0.44, 0.03 + up))
            retube(leg, bez([a, (a + c) / 2 + V((-0.10 if x < 0 else 0.10, s_ * 0.05, 0.13)), c], 8), [1.15, 1.1, 1.05, 1.0, 0.95, 0.92, 0.9, 0.88, 0.85])
            put(pad, c - V((0, 0, 0.025)), (0, 0, {(-1): -PI / 2 - 0.9, 1: PI / 2 - 0.9}[s_] + (0.3 if x > 0 else -0.3) * s_), 1.0)
        w = 0.10 * math.sin(t * 3.1)
        retube(self.tail, bez([(0.36, 0, 0.17), (0.70, 0.10 * math.sin(t * 2.2), 0.13), (1.02, -0.16 * math.sin(t * 2.2 + 0.6), 0.08), (1.28, 0.20 * math.sin(t * 2.2 + 1.2) + w, 0.05)], 14), [1.0 - 0.062 * k for k in range(15)])
        return self


def ant(M):
    m = mat("antc", (0.42, 0.18, 0.12), 0.3)
    return join("ant", [blob("a0", (-0.17, 0, 0), (0.115, 0.095, 0.095), m, 24), blob("a1", (0.0, 0, 0.0), (0.090, 0.065, 0.065), m, 20), blob("a2", (0.21, 0, -0.01), (0.155, 0.110, 0.105), m, 24), *[tube("al", bez([(0.05 * k, q * 0.05, 0), (0.11 * k, q * 0.16, 0.07), (0.17 * k, q * 0.22, -0.13)], 6), 0.013, m) for k in (-1, 0, 1) for q in (-1, 1)], *[tube("an", bez([(-0.24, q * 0.04, 0.05), (-0.34, q * 0.09, 0.15), (-0.42, q * 0.11, 0.10)], 6), 0.011, m) for q in (-1, 1)], *[ball("ae", (-0.235, q * 0.060, 0.030), 0.026, M["white"], 14) for q in (-1, 1)], *[ball("ap", (-0.250, q * 0.074, 0.032), 0.014, M["eye"], 10) for q in (-1, 1)]])


def build(st):
    M = st.M
    O = {}
    skin, pad, hair = mat("gskin", (0.52, 0.72, 0.36), 0.45), mat("gspot", (0.88, 0.60, 0.24)), mat("hair", (0.96, 0.72, 0.34), 0.4)
    ceil = mat("ceil", (0.90, 0.86, 0.78))
    # ---- the ceiling
    st.set("teto", 5.8, 4.4, (0.62, 0.48, 0.42), (0.36, 0.52, 0.62))
    box("ce", (0, 0.1, 3.16), (5.8, 3.4, 0.30), ceil, 0.04)
    O["g1"] = Gecko(M, 1.25)
    O["you"] = Boneco(M, you=True, s=1.25)
    O["shade"] = join("lamp", [tube("lc", [(0, 0, 0), (0, 0, -0.35)], 0.018, M["dark"]), lathe("ls", [(0.05, 0.0), (0.10, -0.03), (0.26, -0.26), (0.24, -0.26), (0.08, -0.03)], mat("lamp", (0.94, 0.42, 0.28)), (0, 0, -0.33), 28), ball("lb", (0, 0, -0.55), 0.075, mat("bulb", (1, 0.9, 0.6), emit=(1.0, 0.82, 0.45), strength=2.0, clay=0), 16)], (-1.22, 0.5, 3.02))
    # ---- one foot against a pane of glass
    st.set("pata", 5.8, 4.4, (0.62, 0.48, 0.42), (0.28, 0.44, 0.48))
    q = [blob("f0", (0, 0.10, 0), (0.46, 0.20, 0.46), skin, 40), tube("f1", bez([(0, 0.1, -0.1), (0.05, 0.3, -0.9), (0.10, 0.6, -2.2)], 10), 0.34, skin, taper=[0.9 + 0.02 * k for k in range(11)], res=10)]
    for i in range(5):
        a = PI / 2 + (i - 2) * 0.86
        c, s_ = math.cos(a), math.sin(a)
        q.append(tube("f2", [(0.3 * c, 0.1, 0.3 * s_), (0.82 * c, 0.06, 0.82 * s_)], 0.150, skin, res=8))
        q.append(blob("f3", (0, 0, 0), (0.44, 0.10, 0.29), pad, 36))
        q[-1].location, q[-1].rotation_euler = (1.10 * c, 0.02, 1.10 * s_), (0, -a, 0)
        for k in range(7):                                      # the ridges
            u = -0.32 + 0.105 * k
            h = 0.27 * math.sqrt(max(0.05, 1 - (u / 0.45) ** 2))
            b = box("f4", (0, 0, 0), (0.040, 0.05, 2 * h), hair, 0.015)
            r = 1.10 + u
            b.location, b.rotation_euler = (r * c, -0.085, r * s_), (0, -a, 0)
            q.append(b)
    O["foot"] = join("foot", q, (0, 0, 1.95))
    # ---- the hairs, up close: they come down from the toe on to the wall
    st.set("pelos", 5.8, 4.4, (0.72, 0.70, 0.66), (0.44, 0.40, 0.58))
    box("wl", (0, 0.2, 0.36), (5.6, 1.9, 0.66), mat("wallp", (0.76, 0.74, 0.70), 0.6), 0.03)
    r = random.Random(3)
    O["toe"] = empty("toe")
    box("tp", (0, 0.2, 3.70), (4.6, 1.9, 0.80), pad, 0.16).parent = O["toe"]
    O["hairs"] = []
    for j in range(3):
        for i in range(15):
            x, y = -1.75 + 0.25 * i + 0.12 * (j % 2) + r.uniform(-0.03, 0.03), -0.45 + 0.42 * j
            o = tube("hr", bez([(x, y, 3.34), (x + 0.02, y, 2.5), (x + 0.10, y, 1.85), (x + 0.30, y, 1.42)], 10), 0.045, hair, taper=[1.25 - 0.055 * k for k in range(11)])
            o.parent = O["toe"]
    # ---- one hair with its hundreds of tips
    st.set("ponta", 5.8, 4.4, (0.72, 0.70, 0.66), (0.44, 0.40, 0.58))
    box("wl", (0, 0.2, 0.36), (5.6, 1.9, 0.66), mat("wallp", (0.76, 0.74, 0.70), 0.6), 0.03)
    O["one"] = empty("one")
    parts = [tube("st", bez([(-0.35, 0, 4.6), (-0.30, 0, 3.6), (-0.1, 0, 2.9), (0.0, 0, 2.55)], 14), 0.24, hair, taper=[1.3 - 0.03 * k for k in range(15)], res=10)]
    tips = mat("tips", (0.98, 0.84, 0.52), 0.4)
    O["ends"] = []
    for i in range(46):
        u = i / 45
        x = lerp(-1.18, 1.18, u) + r.uniform(-0.02, 0.02)
        y = r.uniform(-0.30, 0.45)
        parts.append(tube("tp", bez([(0.02 + 0.08 * x, 0.0, 2.62), (0.42 * x, 0.4 * y, 2.25), (0.92 * x, y, 1.65), (x, y, 1.02)], 9), 0.030, tips, taper=[1.7, 1.5, 1.3, 1.1, 1, 0.95, 0.9, 0.85, 0.8, 0.8]))
        parts.append(blob("ts", (x, y, 1.0), (0.055, 0.055, 0.016), tips, 12))
        if i % 5 == 2:
            O["ends"].append((x, y))
    O["bunch"] = merge("bunch", parts)
    O["bunch"].parent = O["one"]
    O["mg"] = [[prism("mg", [(-0.055, 0.0), (0.055, 0.0), (0.0, 0.11)], 0.04, M["accent"] if k else mat("pull", (0.95, 0.35, 0.28), 0.3), bevel=0.008) for k in (0, 1)] for _ in O["ends"]]
    # ---- one hair carries an ant
    st.set("formiga", 5.8, 4.4, (0.62, 0.48, 0.42), (0.88, 0.62, 0.40))
    box("tp", (0, 0.2, 3.78), (4.6, 1.7, 0.60), pad, 0.16)
    for i in range(13):
        x = -1.8 + 0.30 * i
        if i != 6:
            tube("hr", bez([(x, 0.1, 3.52), (x + 0.02, 0.1, 3.3), (x + 0.10, 0.1, 3.1)], 8), 0.040, hair, taper=[1.2 - 0.06 * k for k in range(9)])
    O["str"] = tube("str", [(0, 0, 0)] * 12, 0.045, hair, taper=[1.25 - 0.04 * k for k in range(12)])
    O["ant"] = ant(M)
    O["ant"].scale = (2.4, 2.4, 2.4)
    O["harn"] = cena.ring("harn", (0, 0, 0), 0.27, 0.035, M["accent"], (0, PI / 2, 0))
    # ---- how it lets go
    st.set("solta", 5.8, 4.4, (0.62, 0.48, 0.42), (0.40, 0.58, 0.46))
    O["glass"] = box("wl", (0, 0.3, 0.86), (3.6, 1.6, 0.16), mat("wallp", (0.76, 0.74, 0.70), 0.6), 0.03)
    n = 26
    O["toe2"] = tube("toe2", [(0, 0, 0)] * n, 0.17, pad, taper=[1.0] * (n - 5) + [0.98, 0.93, 0.84, 0.68, 0.45], res=10)
    O["bri"] = [tube("br", [(0, 0, 0), (0, 0, -0.12)], 0.022, hair) for _ in range(20)]
    # ---- the end
    st.set("fim", 5.8, 4.4, (0.62, 0.48, 0.42), (0.36, 0.52, 0.62))
    box("pw", (1.05, 0.1, 1.95), (0.40, 1.9, 3.86), ceil, 0.04)
    O["g2"] = Gecko(M, 0.78)
    O["you2"] = Boneco(M, you=True, s=1.25)
    O["pads"] = [join("gl", [box("g0", (0, 0, 0), (0.135, 0.16, 0.10), skin, 0.03), *[ball("g1", (-0.05 + 0.05 * k, -0.06, -0.05), 0.030, pad, 12) for k in range(3)]]) for _ in range(2)]
    return O


CEIL = 3.01


def upside(x, y, z, face=0.0):
    return T((x, y, z)) @ R(PI, 4, "X") @ R(face, 4, "Z")


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "teto":
        d = 0.22 * min(t, 2.6) if t < 2.6 else 0.57
        O["g1"].set(upside(0.42 - d, -0.35, CEIL), walk=d, t=t, look=(-0.35 if t > 2.8 else 0.0, -0.45 * smooth((t - 2.8) / 0.4)), eyes=1.0)
        O["you"].set((-0.25, -0.55, 0.03), 0.0, armL=(0.2, 0.2), armR=(0.3, 0.2) if t < 3.2 else (2.0 + 0.1 * S(t * 5), 0.1), look=(0.10 * S(t * 2), 0.42), mouth="o", brow=1.0, t=t, arrow=False)
        return {"pts": {"y": (-0.25, -0.8, 1.88)}}
    if w == "pata":
        a = t - T_FOOT
        k = 1 + 0.025 * S(t * 3)
        put(O["foot"], (0.0, 0.5 * (1 - smooth(a / 0.35)), 1.95), (0, 0.05 * S(t * 1.3), 0), pop(a, 0.0, 0.35) * 0.98 * (0.985 + 0.015 * k))
        return {"pts": {}, "a": a}
    if w == "pelos":
        a = t - T_HAIR
        d = 0.42 * smooth((a - 1.2) / 1.0)
        O["toe"].location = (0.10 * smooth((a - 2.0) / 0.6) + 0.015 * S(t * 2), 0, 0.12 - d)
        return {"pts": {}, "n": 500000 * smooth(a / 2.6), "a": a}
    if w == "ponta":
        a = t - T_TIP
        d = smooth((t - T_PULL + 0.4) / 0.6)
        O["one"].location = (0, 0, 0.46 * (1 - d) + 0.0 + 0.02 * S(t * 3) * (1 - d) - 0.29)
        on = pop(t, T_PULL + 0.3, 0.3)
        q = 0.5 + 0.5 * S(t * 8)
        for (x, y), (u, v) in zip(O["ends"], O["mg"]):
            put(u, (x, -0.80, 0.80 + 0.03 * q), (0, 0, 0), 1.35 * on)
            put(v, (x, -0.80, 0.60 - 0.03 * q), (0, 0, 0), 1.35 * on)
        return {"pts": {"p": (0.0, -0.9, 0.42)}, "a": a, "d": d}
    if w == "formiga":
        a = t - T_ANT
        sw = 0.22 * S(t * 1.9)
        L = 1.62
        top = V((0, -0.1, 3.52))
        end = top + V((L * S(sw), 0, -L * C(sw)))
        mid = top.lerp(end, 0.5) + V((-0.10 * C(t * 1.9), 0, 0))
        retube(O["str"], bez([top, mid, end], 11), [1.25 - 0.04 * k for k in range(12)])
        put(O["ant"], end + V((0.02, 0, -0.30)), (0, sw * 0.8 + 0.06 * S(t * 11), 0.25 * S(t * 1.1)), 2.4 * pop(a, 0.0, 0.35))
        put(O["harn"], end + V((0.02, 0, -0.29)), (0, PI / 2 + sw * 0.8, 0.25 * S(t * 1.1)), pop(a, 0.0, 0.35))
        return {"pts": {"p": tuple(end + V((0.55, -0.4, 0.55)))}, "a": a}
    if w == "solta":
        a = t - T_PEEL
        cyc = ((a - 0.8) % 2.4) / 2.4 if a > 0.8 else 0.0
        c = smooth(cyc / 0.40) * (1 - smooth((cyc - 0.62) / 0.30))       # 0 flat on the wall, 1 rolled up
        n = 26
        P, x, z, an = [], 1.15, 1.115, 0.0
        for i in range(n):                                      # from the foot (right) to the tip (left)
            P.append(V((x, 0.1, z)))
            u = i / (n - 1)
            an = 2.9 * c * max(0.0, (u - 0.30) / 0.70) ** 1.2
            x -= 0.085 * C(an)
            z += 0.085 * S(an)
        retube(O["toe2"], P, [1.0] * (n - 5) + [0.98, 0.93, 0.84, 0.68, 0.45])
        for i, o in enumerate(O["bri"]):
            j = 3 + i
            d = (P[j + 1] - P[j - 1]).normalized()
            nrm = V((d.z, 0, -d.x))
            if nrm.z > 0 and c < 0.02:
                nrm = -nrm
            nrm = V((d.z, 0, -d.x)) if d.x < 0 and False else V((-d.z, 0, d.x))
            put(o, P[j] + nrm * 0.13 + V((0, -0.10, 0)), (0, math.atan2(-nrm.x, -nrm.z), 0), 1.1)
        return {"pts": {"p": tuple(P[-1] + V((0, -0.3, 0.42)))}, "c": c, "a": a}
    if w == "fim":
        a = t - T_END
        g = min(1.0, max(0.0, (a - 0.5) / 3.0))
        wall = cena.Matrix(((0, 0, -1, 0.845), (0, -1, 0, 0.30), (-1, 0, 0, 2.22 + 0.08 * min(a, 6.0)), (0, 0, 0, 1)))
        O["g2"].set(wall, walk=0.115 * min(a, 6.0), t=t, look=(0.25 + 0.22 * S(max(0.0, a - 3.6) * 1.9), -0.40))
        # he climbs the wall hand over hand, his face to us
        z = 0.03 + 0.42 * g
        sw = S(a * 6.0) * (0.0 < g < 1.0)
        wv = min(1.0, max(0.0, (a - 3.6) / 0.35))
        kick = sw + wv * S((a - 3.6) * 5.0)      # up there his legs keep swinging
        Y = O["you2"].set((0.39, -0.45, z), PI / 2, armL=(1.95 + 0.30 * sw, 0.0), armR=(1.95 - 0.30 * sw, 0.0), legs=(0.55 - 0.35 * kick, 0.55 + 0.35 * kick) if g > 0 else (0.0, 0.0), mouth="laugh" if g > 0.3 else "o", look=(-0.95, 0.12 + 0.05 * wv * S((a - 3.5) * 3.5)), t=t, arrow=False)
        for i, o in enumerate(O["pads"]):
            o.matrix_basis = Y.hand(i, (0, 0, -0.32)) @ cena.Matrix.Diagonal((1.05, 1.05, 1.05, 1))
        return {"pts": {"y": (0.45, -0.8, 1.6)}, "a": a}
    return {}


def milhar(v):
    return f"{int(v):,}".replace(",", ".")


def counter(t, row):
    w = row["set"]
    if w == "teto":
        k = int((t - T_NO) / 1.4)
        return ("DE CABEÇA PRA BAIXO", None) if t < T_NO else (("COLA? NÃO", "VENTOSA? NÃO", "GARRA? NÃO")[min(k, 2)], None, RED, CREAM)
    if w == "pata":
        return ("A SOLA DA PATA", None) if row["a"] < 2.2 else ("SÃO PELINHOS", None, GOLD, INK)
    if w == "pelos":
        return (milhar(round(row["n"], -3)), "PELINHOS EM CADA PATA", CREAM if row["a"] < 2.6 else GOLD, INK)
    if w == "ponta":
        return ("CENTENAS DE PONTAS", "EM CADA PELINHO", CREAM, INK, 56) if t < T_PULL else ("PONTA E PAREDE SE PUXAM", None, TEAL, CREAM, 50)
    if w == "formiga":
        return ("1 PELINHO = 1 FORMIGA", None, GOLD, INK, 54)
    if w == "solta":
        return ("GRUDOU", None, TEAL, CREAM) if row["c"] < 0.35 else ("SOLTOU", None, GOLD, INK)
    return ("LUVA DE LAGARTIXA?", None, GOLD, INK, 56)


EP = dict(
    end=END, title=("COMO A LAGARTIXA", "ANDA NO TETO?"), counter=counter, fstop=3.2,
    shots=[(0, "teto", (0.0, 0, 1.86), 5.7, -5, 3), (T_NO, "teto", (0.0, 0, 1.90), 5.3, -2, 3), (T_NO, "teto", (-0.10, 0, 2.30), 3.7, -8, 1, "cut"), (T_FOOT, "teto", (-0.10, 0, 2.32), 3.4, 2, 1), (T_FOOT, "pata", (0, 0, 1.80), 5.2, -4, 3, "cut"), (T_HAIR, "pata", (0.0, 0, 2.55), 2.5, 2, 3), (T_HAIR, "pelos", (0, 0, 2.05), 4.9, -4, 5, "cut"), (T_TIP, "pelos", (0, 0, 1.80), 4.2, 4, 5), (T_TIP, "ponta", (0, 0, 2.00), 5.2, -4, 4, "cut"), (T_PULL, "ponta", (0, 0, 1.70), 4.7, 0, 4), (T_ANT, "ponta", (0, 0, 1.65), 4.5, 4, 4),
           (T_ANT, "formiga", (0, 0, 2.05), 5.2, -5, 4, "cut"), (T_PEEL, "formiga", (0, 0, 2.05), 4.9, 5, 4), (T_PEEL, "solta", (-0.05, 0, 1.50), 4.6, -4, 6, "cut"), (T_END, "solta", (-0.05, 0, 1.50), 4.4, 4, 6), (T_END, "fim", (0.0, 0, 1.95), 5.2, -5, 3, "cut"), (T_CARD - 0.1, "fim", (0.0, 0, 1.95), 5.0, 4, 3), (T_CARD + 1.2, "fim", (0.0, 0, 1.30), 8.4, 4, 3)],
    caps=[(0.0, "ELA ANDA NO TETO SEM CAIR"), (1.8, "O QUE SEGURA ELA?", GOLD, INK), (T_NO, "NÃO É COLA"), (T_NO + 1.4, "NÃO É VENTOSA"), (T_NO + 2.8, "NO VIDRO LISO, NEM GARRA"), (T_FOOT, "OLHE A SOLA DA PATA"), (T_FOOT + 2.2, "ESSAS RISCAS SÃO PELINHOS", GOLD, INK), (T_HAIR, "UNS 500 MIL POR PATA"), (T_TIP, "CADA UM SE ABRE EM PONTINHAS"), (T_PULL, "TÃO PERTO QUE GRUDAM SOZINHAS", TEAL, CREAM), (T_ANT, "UM SÓ PELINHO SEGURA…"), (T_ANT + 1.6, "…O PESO DE UMA FORMIGA", GOLD, INK), (T_PEEL, "E COMO ELA SE SOLTA?"), (T_PEEL + 1.4, "ENROLA O DEDO, IGUAL FITA", TEAL, CREAM), (T_END, "E SE EXISTISSE ESSA LUVA?"), (T_END + 2.2, "VOCÊ SUBIRIA NA PAREDE?", GOLD, INK)],
    tags=[(T_ANT + 0.6, T_PEEL, "p", "CERCA DE 20 mg", CREAM, INK, 0, 38)],
    card=(T_CARD, [(GOLD, "500 MIL PELINHOS POR PATA", "sem cola e sem ventosa"), (TEAL, "PONTINHAS GRUDAM SOZINHAS", "de tão perto que chegam da parede"), (RED, "PRA SOLTAR, ENROLA O DEDO", "descola como fita adesiva")], "PRÓXIMO: POR QUE A TAMPA DA CANETA TEM FURO?"),
    cues=[(0.1, "puff.wav", 0.25), *[(0.3 + 0.4 * i, "clink.wav", 0.18) for i in range(6)], (1.8, "ding.wav", 0.35), *[(T_NO + 1.4 * i, "squeak.wav", 0.4) for i in range(3)], (T_FOOT, "clonk.wav", 0.5), (T_FOOT + 2.2, "ding.wav", 0.4), (T_HAIR, "power-up.wav", 0.3), (T_HAIR + 1.4, "puff.wav", 0.35), (T_TIP, "zip-up.wav", 0.35), (T_PULL, "clonk.wav", 0.45), (T_PULL + 0.3, "sparkle.wav", 0.4), (T_ANT, "boing.wav", 0.4), (T_ANT + 1.6, "ding.wav", 0.4), (T_PEEL, "puff.wav", 0.3), (T_PEEL + 0.9, "zip-up.wav", 0.4), (T_PEEL + 3.3, "zip-up.wav", 0.35), (T_END, "puff.wav", 0.3), (T_END + 0.4, "zip-up.wav", 0.4), (T_END + 1.0, "clonk.wav", 0.4), (T_END + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

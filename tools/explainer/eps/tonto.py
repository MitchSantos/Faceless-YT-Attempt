"""CuboLab EP94: "Por que você fica tonto ao girar?" (the fluid in the ear goes on turning). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_STOP, T_CUP, T_CSTOP, T_EAR, T_CAN, T_CSTP, T_FIGHT, T_END, T_CARD = 3.2, 8.4, 11.4, 15.2, 18.6, 21.6, 26.6, 32.4, 36.8
W0 = 7.4


def turned(t, stop, w=W0, slow=1.1):
    """Angle after turning at speed w until `stop` and then braking for `slow` seconds."""
    if t < stop:
        return w * t
    q = min(t - stop, slow)
    return w * stop + w * (q - q * q / (2 * slow))


def coast(t, stop, w=W0, tau=2.4):
    """The same for something that goes on by itself."""
    return w * t if t < stop else w * stop + w * tau * (1 - math.exp(-(t - stop) / tau))


def room(st, M):
    """Everything on the walls of a round room, in one turning group."""
    g = empty("room")
    fr, sky, leaf = mat("frame", (0.96, 0.92, 0.84), 0.5), mat("sky", (0.62, 0.84, 0.96), 0.4), mat("leaf", (0.36, 0.62, 0.34))
    n = 9
    rad = 2.15
    for k in range(n):
        a = 2 * PI * k / n
        u = empty("seg", (rad * math.cos(a), rad * math.sin(a), 0), g)
        u.rotation_euler = (0, 0, a - PI / 2)                    # the local -y looks at the middle
        q = [box("wall", (0, 0.10, 1.55), (1.60, 0.08, 3.1), mat("wa%d" % (k % 3), ((0.90, 0.60, 0.44), (0.94, 0.76, 0.52), (0.62, 0.72, 0.66))[k % 3]), 0.02)]
        if k % 3 == 0:                                          # a window
            q += [box("wi", (0, 0.04, 1.85), (0.78, 0.06, 0.92), sky, 0.01), *[box("wi", (x, 0.0, 1.85), (0.07, 0.07, 1.0), fr, 0.01) for x in (-0.40, 0, 0.40)], *[box("wi", (0, 0.0, z), (0.88, 0.07, 0.07), fr, 0.01) for z in (1.38, 1.85, 2.32)]]
        elif k % 3 == 1:                                        # a door
            q += [box("do", (0, 0.03, 1.02), (0.78, 0.07, 2.0), mat("door", (0.46, 0.30, 0.22)), 0.02), ball("dk", (0.28, -0.03, 1.0), 0.05, mat("knob", (0.95, 0.76, 0.30), 0.25), 14)]
        else:                                                   # a picture and a plant
            q += [box("pi", (0, 0.03, 2.0), (0.70, 0.05, 0.54), fr, 0.01), ball("ps", (0.12, 0.0, 2.08), 0.09, mat("psun", (0.98, 0.76, 0.22)), 16), blob("ph", (-0.08, 0.0, 1.85), (0.24, 0.02, 0.08), leaf, 16), lathe("pp", [(0.0, 0.0), (0.13, 0.0), (0.18, 0.30), (0.0, 0.30)], mat("pot", (0.86, 0.44, 0.30)), (0, -0.12, 0.03), 24), *[tube("pl", bez([(0, -0.12, 0.3), (0.10 * c, -0.12 - 0.05 * s_, 0.62), (0.26 * c, -0.12 - 0.10 * s_, 0.76)], 6), 0.030, leaf, taper=[1, 1, 1, 1, 0.8, 0.5, 0.2]) for c, s_ in ((1, 0), (-1, 0), (0.4, 1), (-0.4, 1), (0, 0.5))]]
        for o in q:
            o.parent = u
    return g


def bigear(name, skin, dk):
    return join(name, [blob("b0", (0, 0.06, 0), (0.46, 0.16, 0.62), skin, 36), tube("b1", bez([(0.12, -0.06, -0.46), (0.52, -0.06, -0.10), (0.44, -0.06, 0.60), (-0.26, -0.06, 0.62), (-0.40, -0.06, 0.12)], 22), 0.085, skin, res=8), tube("b2", bez([(0.20, -0.10, 0.28), (0.06, -0.12, 0.40), (-0.14, -0.10, 0.20), (0.02, -0.10, -0.06), (-0.10, -0.10, -0.22)], 16), 0.055, dk, res=6)])


def build(st):
    M = st.M
    O = {}
    r = random.Random(9)
    # ---- the room
    st.set("quarto", 5.8, 4.6, (0.78, 0.56, 0.40), (0.62, 0.50, 0.46))
    O["room"] = room(st, M)
    O["you"] = Boneco(M, you=True, s=1.75)
    star = mat("star", (1.0, 0.84, 0.24), 0.3, emit=(1.0, 0.7, 0.1), strength=0.6)
    O["st"] = [prism("sr", [((0.10 if k % 2 else 0.045) * math.sin(k * PI / 5), (0.10 if k % 2 else 0.045) * math.cos(k * PI / 5)) for k in range(10)], 0.04, star, bevel=0.006) for _ in range(5)]
    # ---- a glass of water, from above
    st.set("copo", 5.8, 4.6, (0.70, 0.60, 0.52), (0.44, 0.58, 0.60))
    lathe("tt", [(1.52, 0.0), (1.52, 0.10), (0, 0.10)], mat("disc", (0.90, 0.36, 0.28), 0.4), (0, 0, 0.03), 72)
    O["disc"] = join("disc", [box("dm", (1.40, 0, 0.145), (0.18, 0.10, 0.03), M["white"], 0.01), box("dm", (-1.40, 0, 0.145), (0.18, 0.10, 0.03), M["white"], 0.01), *[box("cu", (1.03 * math.cos(a), 1.03 * math.sin(a), 0.62), (0.05, 0.16, 0.86), mat("mark", (0.98, 0.78, 0.24), 0.4), 0.01) for a in (0.0, PI)]])
    lathe("cg", [(0.0, 0.16), (0.98, 0.16), (1.02, 1.22), (0.96, 1.22), (0.93, 0.22), (0.0, 0.22)], glass("cg", (0.88, 0.97, 1.0), 0.24), (0, 0, 0), 72)
    lathe("wa", [(0.0, 0.23), (0.915, 0.23), (0.94, 0.98), (0.0, 0.98)], glass("wat", (0.34, 0.66, 0.94), 0.55), (0, 0, 0), 64)
    O["water"] = empty("water", (0, 0, 1.0))
    gr = [mat("lf%d" % k, c) for k, c in enumerate(((0.40, 0.68, 0.30), (0.94, 0.68, 0.22), (0.90, 0.42, 0.24)))]
    for k in range(13):
        a, d = k * 2.4, 0.80 * math.sqrt((k + 0.6) / 13)
        o = blob("fl", (d * math.cos(a), d * math.sin(a), 0.0), (0.15, 0.065, 0.014), gr[k % 3], 18)
        o.rotation_euler = (0, 0, a + PI / 2 + 0.4)
        o.parent = O["water"]
    for k in range(4):
        rr = 0.24 + 0.18 * k
        o = tube("sw", [(rr * math.cos(2 * PI * k / 4 + 2.2 * i / 14), rr * math.sin(2 * PI * k / 4 + 2.2 * i / 14), 0.0) for i in range(15)], 0.014, M["white"], taper=[math.sin(PI * i / 14) + 0.05 for i in range(15)])
        o.parent = O["water"]
    # ---- where it is: the ear, cut open
    st.set("ouvido", 5.8, 4.6, (0.70, 0.60, 0.52), (0.46, 0.56, 0.70))
    skin, bone = M["skin"][1], mat("canal", (0.96, 0.80, 0.54), 0.4)
    hd = box("hd", (0, 0.35, 2.02), (2.9, 0.7, 2.7), skin, 0.22)
    box("hr", (0, 0.35, 3.42), (3.04, 0.84, 0.44), M["hair"][0] if isinstance(M["hair"], (list, tuple)) else M["hair"], 0.12)
    _ = hd
    O["ear"] = bigear("ear", skin, mat("skd", (0.80, 0.52, 0.38), 0.5))
    O["loops"] = join("loops", [ring("c0", (0, 0, 0.30), 0.40, 0.060, bone, (PI / 2, 0, 0)), ring("c1", (0.10, -0.02, 0.02), 0.38, 0.060, bone, (PI / 2 + 0.5, 0.0, 1.2)), ring("c2", (0.02, -0.04, -0.02), 0.40, 0.060, bone, (0.35, 0.2, 0)), blob("c3", (0, 0, -0.10), (0.20, 0.16, 0.17), bone, 24), tube("c4", [((0.18 - 0.010 * i) * math.cos(i * 0.5) + 0.05, -0.02 - 0.004 * i, -0.42 + (0.18 - 0.010 * i) * math.sin(i * 0.5)) for i in range(18)], 0.060, bone, taper=[1 - 0.04 * i for i in range(18)])], (0.62, -0.25, 2.02))
    # ---- one canal, big
    st.set("canal", 5.8, 4.6, (0.70, 0.60, 0.52), (0.34, 0.36, 0.56))
    O["can"] = empty("can", (0, 0, 1.95))
    q = [ring("k0", (0, 0.10, 0), 1.10, 0.330, glass("tubeg", (0.98, 0.84, 0.60), 0.34), (PI / 2, 0, 0), 96), ring("k1", (0, 0.36, 0), 1.10, 0.12, bone, (PI / 2, 0, 0), 96)]
    for o in q:
        o.parent = O["can"]
    O["mk"] = [box("mk", (1.50 * math.cos(a), 0.0, 1.50 * math.sin(a)), (0.13, 0.13, 0.13), mat("mark", (0.98, 0.78, 0.24), 0.4), 0.02) for a in (0.4, 0.4 + PI)]
    for o in O["mk"]:
        o.parent = O["can"]
    flu = mat("flu", (0.42, 0.76, 0.98), 0.2)
    b0 = ball("fd", (0, 0, 0), 0.060, flu, 14)
    O["flu"] = [(b0 if k == 0 else copy(b0), 2 * PI * k / 40 + r.uniform(-0.05, 0.05), 1.10 + r.uniform(-0.18, 0.18), r.uniform(-0.12, 0.05)) for k in range(40)]
    hairm = mat("hairs", (0.96, 0.40, 0.44), 0.4)
    O["hs"] = [tube("hs", [(0, 0, 0)] * 9, 0.030, hairm, taper=[1.4, 1.3, 1.2, 1.1, 1, 0.9, 0.8, 0.7, 0.6]) for _ in range(7)]
    O["base"] = blob("hb", (0, 0, 0), (0.36, 0.20, 0.11), hairm, 24)
    # ---- the ear and the eye quarrel
    st.set("briga", 5.8, 4.6, (0.70, 0.60, 0.52), (0.84, 0.60, 0.42))
    O["you2"] = Boneco(M, you=True, s=1.35)
    O["bigear"] = bigear("be", skin, mat("skd", (0.80, 0.52, 0.38), 0.5))
    O["bigeye"] = join("by", [ball("y0", (0, 0, 0), 0.52, M["white"], 44)])
    O["iris"] = join("ir", [cyl("i0", (0, 0, 0), 0.24, 0.06, mat("iris", (0.24, 0.56, 0.78), 0.3), 40, (PI / 2, 0, 0)), cyl("i1", (0, -0.02, 0), 0.12, 0.06, M["eye"], 32, (PI / 2, 0, 0)), ball("i2", (0.07, -0.05, 0.09), 0.040, M["white"], 14)])
    O["legs"] = [[tube("lg", [(0, 0, 0), (0, 0, -0.26)], 0.045, M["dark"]), blob("ft", (0, 0, 0), (0.09, 0.13, 0.05), M["dark"], 16)] for _ in range(4)]
    O["arc"] = join("arc", [tube("a0", [(0.80 * math.cos(a), 0, 0.80 * math.sin(a)) for a in [PI * (0.10 + 0.55 * i / 16) for i in range(17)]], 0.050, M["accent"])])
    O["stopb"] = join("sb", [cyl("s0", (0, 0, 0), 0.24, 0.05, mat("stopr", (0.88, 0.20, 0.18), 0.4), 8, (PI / 2, PI / 8, 0)), box("s1", (0, -0.035, 0), (0.28, 0.03, 0.075), M["white"], 0.005)])
    # ---- the end
    st.set("fim", 5.8, 4.6, (0.78, 0.56, 0.40), (0.62, 0.50, 0.46))
    O["room2"] = room(st, M)
    O["you3"] = Boneco(M, you=True, s=1.6)
    return O


def spinroom(O, key, a):
    g = O[key]
    g.rotation_euler = (0, 0, a)
    for u in g.children:                                        # only the far half is there: the near half would hide the scene
        an = (math.atan2(u.location.y, u.location.x) + a) % (2 * PI)
        show(u, 0.02 < an < PI - 0.02)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "quarto":
        b = t - T_STOP
        a = turned(t, T_STOP - 0.5, W0, 0.5) if t < T_STOP else turned(T_STOP, T_STOP - 0.5, W0, 0.5)
        end = turned(T_STOP, T_STOP - 0.5, W0, 0.5)
        a = a - end                                             # he ends with his face to us
        g = 0.0
        if b > 0:                                               # the room goes on the other way round
            g = -(4.6 * 3.0 * (1 - math.exp(-b / 3.0)))
        spinroom(O, "room", 0.35 + g)
        wob = math.exp(-b / 4.0) if b > 0 else 0.0
        O["you"].set((0.16 * S(b * 2.6) * wob, -0.25, 0.03), a, armL=(0.0, 1.45) if b < 0 else (0.5 + 0.3 * S(b * 5), 0.9), armR=(0.0, 1.45) if b < 0 else (0.5 - 0.3 * S(b * 5), 0.9), side=0.20 * S(b * 2.6) * wob, tilt=0.18 * S(b * 2.6 + 0.6) * wob, legs=(0.25 * S(b * 5.2) * wob, -0.25 * S(b * 5.2) * wob), mouth="laugh" if b < 0 else "o", gaze=(0.0 if b < 0 else 0.9 * (((b * 3.0) % 1.0) * 2 - 1) * wob, 0.0), brow=0.0 if b < 0 else 0.8, t=t, arrow=False)
        for i, o in enumerate(O["st"]):
            an = t * 3.4 + 2 * PI * i / 5
            put(o, (0.62 * C(an) + 0.10 * S(b * 2.6), -0.25 + 0.55 * S(an), 2.16 + 0.05 * S(t * 5 + i)), (0, 0, an), 0.95 * pop(b, 0.4 + 0.1 * i, 0.3))
        return {"pts": {}, "b": b}
    if w == "copo":
        a = t - T_CUP
        st_ = T_CSTOP - T_CUP
        g = turned(a, st_ - 0.25, 4.2, 0.25)
        f = coast(a, st_ - 0.25, 4.2, 2.8)
        O["disc"].rotation_euler = (0, 0, g)
        O["water"].rotation_euler = (0, 0, f)
        return {"pts": {"g": (1.0, -0.6, 0.42), "w": (0.0, -0.2, 1.34)}, "on": a < st_}
    if w == "ouvido":
        a = t - T_EAR
        k = smooth((a - 1.0) / 0.6)
        put(O["ear"], (lerp(0.0, -0.62, k), -0.10, 1.90), (0, 0, 0), lerp(1.45, 1.05, k))
        put(O["loops"], (0.62, -0.30, 1.98), (0, 0.10 * S(t * 1.5), 0.25 * S(t * 1.1)), 1.28 * pop(a, 1.1, 0.4))
        return {"pts": {"c": (0.66, -0.7, 2.98)}, "a": a}
    if w == "canal":
        a = t - T_CAN
        s0 = T_CSTP - T_CAN - 0.25
        g = turned(a, s0, 2.6, 0.25)
        f = coast(a, s0, 2.6, 2.6)
        put(O["can"], (0, 0, 1.95), (0, -g, 0), 1.0)
        for o, an, rr, y in O["flu"]:
            q = an + f
            put(o, (rr * C(q), 0.0 + y, 1.95 + rr * S(q)), s=1.0)
        # the hairs sit on the wall of the canal, and bend with the fluid that passes them
        rel = 0.0 if a < s0 else math.exp(-(a - s0) / 2.6) * smooth((a - s0) / 0.25)
        base = -PI / 2 + g - turned(s0 + 0.25, s0, 2.6, 0.25)
        up, side = V((-C(base), 0, -S(base))), V((-S(base), 0, C(base)))
        b0 = V((0, -0.05, 1.95)) + V((C(base), 0, S(base))) * 1.40
        put(O["base"], b0, (0, -(base + PI / 2), 0), 1.0)
        for i, o in enumerate(O["hs"]):
            p = b0 + side * (-0.24 + 0.08 * i) + V((0, -0.04 * (i % 2), 0))
            bend = rel * 0.42 + 0.03 * S(t * 6 + i)
            retube(o, bez([p, p + up * 0.26 + side * 0.06 * bend, p + up * (0.50 - 0.16 * abs(bend)) + side * bend], 8), [1.4, 1.3, 1.2, 1.1, 1, 0.9, 0.8, 0.7, 0.6])
        return {"pts": {"h": (0.62, -0.7, 0.92), "f": (0, -0.7, 1.95)}, "on": a < s0, "rel": rel}
    if w == "briga":
        a = t - T_FIGHT
        O["you2"].set((0.0, 0.25, 0.03), 0.0, look=(0.5 * S(a * 2.6), 0.1), tilt=0.10 * S(a * 2.6), mouth="flat" if a > 1.0 else "o", brow=0.8, gaze=(0.8 * (((a * 2.4) % 1.0) * 2 - 1), 0), armL=(0.3, 0.3), armR=(0.3, 0.3), t=t, arrow=False)
        h1, h2 = 0.10 * abs(S(t * 6)) * (int(a / 1.1) % 2 == 0), 0.10 * abs(S(t * 6)) * (int(a / 1.1) % 2 == 1)
        s1, s2 = pop(a, 0.1, 0.35), pop(a, 0.5, 0.35)
        put(O["bigear"], (-0.98, -0.45, 0.095 + h1 + 0.785 * s1), (0, 0.10 * S(t * 3), 0.25), 0.88 * s1)
        ze = 0.095 + h2 + 0.785 * s2
        put(O["bigeye"], (0.98, -0.45, ze), None, 0.98 * s2)
        gx = -0.22 + 0.10 * S(t * 2)
        d = V((gx, -0.95, 0.10)).normalized()
        put(O["iris"], V((0.98, -0.45, ze)) + d * 0.49 * s2, (math.asin(d.z) * -1.0, 0, math.atan2(d.x, -d.y)), 0.98 * s2)
        for i, (lg, ft) in enumerate(O["legs"]):
            x = (-1.14, -0.84, 0.84, 1.14)[i]
            hh = h1 if i < 2 else h2
            k = s1 if i < 2 else s2
            put(lg, (x, -0.45, 0.095 + hh + 0.335 * k), None, (k, k, 1.30 * k))
            put(ft, (x, -0.50, 0.08 + hh), None, k)
        put(O["arc"], (-0.98, -0.62, 1.20), (0, t * -3.0, 0), 0.62 * pop(a, 0.6, 0.3))
        put(O["stopb"], (0.98, -0.62, 1.80 + 0.03 * S(t * 4)), None, 1.05 * pop(a, 1.0, 0.3))
        return {"pts": {"e": (-0.98, -0.8, 2.22), "o": (0.98, -0.8, 2.30)}, "n": max(0.0, 10 * (1 - smooth(a / 5.4)))}
    if w == "fim":
        a = t - T_END
        spinroom(O, "room2", 0.35 - 1.7 * max(0.0, 1 - a / 1.6) ** 2 * 1.6)
        O["you3"].set((0, -0.25, 0.03), 0.0, tilt=0.12 * S(a * 2.4) * math.exp(-a / 1.4), side=0.10 * S(a * 2.4) * math.exp(-a / 1.4), armL=(2.7, 0.35 + 0.2 * S(t * 6)) if a > 2.0 else (0.4, 0.4), armR=(0.3, 0.3), mouth="laugh" if a > 1.6 else "o", hop=0.06 * abs(S(t * 5)) * (a > 1.6), t=t)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "quarto":
        return ("GIRANDO…", None) if row["b"] < 0 else ("O QUARTO GIRA?!", None, RED, CREAM)
    if w == "copo":
        return ("COPO E ÁGUA GIRAM", None, CREAM, INK, 60) if row["on"] else ("SÓ O COPO PAROU", None, (62, 140, 214), CREAM, 60)
    if w == "ouvido":
        return ("DENTRO DO OUVIDO", "3 CANAIS COM LÍQUIDO", CREAM, INK, 60) if row["a"] > 1.2 else ("AQUI DENTRO", None)
    if w == "canal":
        return ("VOCÊ GIRANDO", None) if row["on"] else ("VOCÊ PAROU", "O LÍQUIDO AINDA NÃO", (62, 140, 214), CREAM)
    if w == "briga":
        return (f"MAIS {row['n']:.0f} SEGUNDOS…", None, GOLD, INK, 60) if row["n"] > 0.5 else ("PASSOU!", None, TEAL, CREAM)
    return ("PARADINHO", None, TEAL, CREAM) if row["a"] < 2.2 else ("JÁ CAIU GIRANDO?", None, GOLD, INK, 60)


EP = dict(
    end=END, title=("POR QUE VOCÊ FICA", "TONTO AO GIRAR?"), counter=counter, fstop=3.2,
    shots=[(0, "quarto", (0.0, 0, 1.35), 4.8, -3, 5), (T_CUP, "quarto", (0.0, 0, 1.38), 4.4, 3, 5), (T_CUP, "copo", (0, 0, 0.95), 4.8, -8, 38, "cut"), (T_EAR, "copo", (0, 0, 0.92), 4.4, 8, 38), (T_EAR, "ouvido", (0.05, 0, 1.92), 5.0, -4, 3, "cut"), (T_CAN, "ouvido", (0.05, 0, 1.98), 4.5, 4, 3), (T_CAN, "canal", (0, 0, 1.92), 5.4, -4, 4, "cut"), (T_CSTP, "canal", (0, 0, 1.85), 5.0, 0, 4), (T_FIGHT, "canal", (0, 0, 1.55), 4.0, 4, 4),
           (T_FIGHT, "briga", (0, 0, 1.45), 5.2, -5, 6, "cut"), (T_END, "briga", (0, 0, 1.45), 4.8, 4, 6), (T_END, "fim", (0, 0, 1.38), 4.8, -4, 5, "cut"), (T_CARD - 0.1, "fim", (0, 0, 1.38), 4.6, 4, 5), (T_CARD + 1.2, "fim", (0, 0, 0.92), 7.4, 4, 5)],
    caps=[(0.0, "GIRA, GIRA, GIRA…"), (T_STOP, "PAROU! MAS O QUARTO NÃO", RED, CREAM), (T_STOP + 2.6, "POR QUÊ?", GOLD, INK), (T_CUP, "OLHE UM COPO COM ÁGUA"), (T_CSTOP, "O COPO PARA…"), (T_CSTOP + 1.4, "…E A ÁGUA CONTINUA", (62, 140, 214), CREAM), (T_EAR, "SEU OUVIDO TEM ISSO TAMBÉM"), (T_CAN, "O LÍQUIDO GIRA COM VOCÊ"), (T_CSTP, "VOCÊ PARA. ELE NÃO!", (62, 140, 214), CREAM), (T_CSTP + 2.2, "E ENTORTA ESSES PELINHOS", RED, CREAM), (T_FIGHT, "OUVIDO: “ESTÁ GIRANDO!”", TEAL, CREAM), (T_FIGHT + 2.0, "OLHO: “ESTÁ PARADO!”", RED, CREAM), (T_FIGHT + 4.0, "DESSA BRIGA VEM A TONTURA", GOLD, INK), (T_END, "O QUARTO NUNCA GIROU"), (T_END + 2.2, "QUEM JÁ CAIU DEPOIS DE GIRAR?", GOLD, INK)],
    tags=[(T_CSTOP + 0.3, T_EAR, "g", "PAROU", RED, CREAM, 0, 38), (T_CSTOP + 0.9, T_EAR, "w", "CONTINUA", (62, 140, 214), CREAM, 0, 38), (T_EAR + 1.6, T_CAN, "c", "LABIRINTO", GOLD, INK, 0, 38), (T_CSTP + 0.4, T_FIGHT, "h", "PELINHOS", (214, 74, 86), CREAM, 0, 36), (T_FIGHT + 0.5, T_END, "e", "GIRANDO!", TEAL, CREAM, 0, 38), (T_FIGHT + 1.0, T_END, "o", "PARADO!", RED, CREAM, 0, 38)],
    card=(T_CARD, [((62, 140, 214), "HÁ LÍQUIDO NO SEU OUVIDO", "ele continua girando quando você para"), (RED, "O OUVIDO DIZ: GIRANDO!", "e o olho diz: parado!"), (GOLD, "A TONTURA PASSA", "quando o líquido também para")], "PRÓXIMO: A SEMENTE QUE ESPEROU 2 MIL ANOS"),
    cues=[(0.1, "puff.wav", 0.25), (0.3, "zip-up.wav", 0.3), (1.6, "zip-up.wav", 0.3), (T_STOP - 0.2, "slide-down.wav", 0.4), (T_STOP, "boing.wav", 0.5), (T_STOP + 1.4, "boing.wav", 0.3), (T_STOP + 2.6, "ding.wav", 0.35), (T_CUP, "splash.wav", 0.3), (T_CSTOP, "clonk_big.wav", 0.5), (T_CSTOP + 1.4, "ding.wav", 0.4), (T_EAR, "puff.wav", 0.3), (T_EAR + 1.1, "sparkle.wav", 0.35), (T_CAN, "zip-up.wav", 0.3), (T_CSTP, "clonk_big.wav", 0.5), (T_CSTP + 2.2, "squeak.wav", 0.4), *[(T_FIGHT + 1.1 * i, ("boing.wav", "clonk.wav")[i % 2], 0.35) for i in range(5)], (T_FIGHT + 5.2, "ding.wav", 0.4), (T_END, "slide-down.wav", 0.35), (T_END + 1.6, "sparkle.wav", 0.35), (T_END + 2.2, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

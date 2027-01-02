"""CuboLab EP119: "Por que ninguém lembra de quando era bebê?" (the memories may still be there). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from picapau import brain  # noqa: E402

END = 42.0
T_NONE, T_SCAN, T_SHOW, T_BRAIN, T_REC, T_LOCK, T_TRY, T_YOU, T_CARD = 4.6, 9.6, 12.2, 16.4, 18.6, 23.4, 26.2, 31.0, 36.8


def baby(M, s, romper):
    """A baby: big head, one curl, a dummy."""
    b = Boneco(M, romper, 1, 1, romper, s=s)
    for o in b.hair:
        o.scale = (0, 0, 0)
        o.parent = None
        o.location = (0, 0, -70)
    cu = tube("curl", [(0.05 * math.cos(q) * (1 - 0.08 * q), -0.02, 0.40 + 0.045 * math.sin(q) + 0.012 * q) for q in [k * 0.55 for k in range(14)]], 0.018, M["hair"][1], taper=[1 - 0.04 * k for k in range(14)])
    d = [cyl("dm", (0, -0.222, 0.075), 0.062, 0.022, mat("dum", (0.96, 0.44, 0.56), 0.4), 24, (PI / 2, 0, 0)), ring("dr", (0, -0.245, 0.055), 0.034, 0.011, M["white"], (PI / 2, 0, 0), 20)]
    for o in [cu] + d:
        o.parent = b.head
    for q in (-1, 1):
        c = blob("ck", (q * 0.165, -0.196, 0.105), (0.042, 0.014, 0.030), mat("cheek", (0.96, 0.56, 0.48)), 16)
        c.parent = b.head
    return b


def pic(M, k):
    """Little pictures: duck, ball, flower, cake."""
    if k == 0:
        y = mat("dy", (0.98, 0.76, 0.14), 0.4)
        return merge("p0", [blob("d0", (0.02, 0, -0.05), (0.17, 0.05, 0.11), y, 24), ball("d1", (-0.09, 0, 0.10), 0.085, y, 20), blob("d2", (-0.19, 0, 0.09), (0.05, 0.03, 0.02), mat("db", (0.96, 0.44, 0.14), 0.4), 14), ball("d3", (-0.115, -0.075, 0.125), 0.014, M["eye"], 10)])
    if k == 1:
        return merge("p1", [ball("b0", (0, 0, 0), 0.17, mat("bl", (0.90, 0.28, 0.24), 0.35), 28), ring("b1", (0, 0, 0), 0.171, 0.018, M["white"], (0, 0, 0), 40), ring("b2", (0, 0, 0), 0.171, 0.018, M["white"], (0, PI / 2, 0), 40)])
    if k == 2:
        pk = mat("fl", (0.96, 0.46, 0.62), 0.5)
        return merge("p2", [blob("f0", (0.095 * math.cos(a), 0, 0.05 + 0.095 * math.sin(a)), (0.062, 0.03, 0.062), pk, 16) for a in [q * 2 * PI / 6 for q in range(6)]] + [blob("f1", (0, -0.025, 0.05), (0.055, 0.03, 0.055), mat("dy", (0.98, 0.76, 0.14), 0.4), 16), box("f2", (0, 0.01, -0.14), (0.022, 0.02, 0.20), mat("leafa", (0.27, 0.50, 0.22)), 0.004)])
    return merge("p3", [box("k0", (0, 0, -0.07), (0.34, 0.06, 0.16), mat("cake", (0.62, 0.38, 0.24)), 0.02), box("k1", (0, -0.004, 0.02), (0.35, 0.07, 0.05), M["white"], 0.02), box("k2", (0, 0, 0.10), (0.024, 0.024, 0.12), mat("fl", (0.96, 0.46, 0.62), 0.5), 0.004), blob("k3", (0, 0, 0.185), (0.018, 0.018, 0.032), mat("fla", (1.0, 0.80, 0.22), 0.4, emit=(1, 0.6, 0.1), strength=1.5), 12)])


def build(st):
    M = st.M
    O = {}
    rom, wd, whp = mat("romper", (0.98, 0.80, 0.36)), mat("tab", (0.76, 0.54, 0.34), 0.6), M["white"]
    # ---- the first birthday
    st.set("festa", 5.8, 4.4, (0.72, 0.56, 0.44), (0.96, 0.70, 0.62))
    box("t0", (0, -0.55, 0.38), (1.75, 0.80, 0.09), wd, 0.03)
    for x in (-0.76, 0.76):
        box("t1", (x, -0.55, 0.19), (0.10, 0.6, 0.32), wd, 0.02)
    lathe("ca", [(0.0, 0.0), (0.42, 0.0), (0.42, 0.26), (0.0, 0.26)], mat("cake", (0.62, 0.38, 0.24)), (0, -0.62, 0.43), 40)
    lathe("ca", [(0.0, 0.0), (0.44, 0.0), (0.45, 0.05), (0.42, 0.09), (0.0, 0.09)], whp, (0, -0.62, 0.68), 40)
    for k in range(9):
        ball("ch", (0.33 * math.cos(k * 0.698), -0.62 + 0.33 * math.sin(k * 0.698), 0.80), 0.045, mat("cher", (0.90, 0.22, 0.24), 0.3), 14)
    x = text("1", (0, -0.62, 0.91), 0.34, mat("one", (0.24, 0.62, 0.66), 0.4))
    x.rotation_euler = (PI / 2, 0, 0)
    O["fl"] = blob("fl", (0, 0, 0), (0.045, 0.045, 0.085), mat("fla", (1.0, 0.80, 0.22), 0.4, emit=(1, 0.6, 0.1), strength=1.5), 16)
    O["bb"] = baby(M, 1.75, rom)
    ha = lathe("hat", [(0.0, 0.34), (0.150, 0.0), (0.135, 0.0), (0.0, 0.30)], mat("one", (0.24, 0.62, 0.66), 0.4), seg=28)
    ha.parent = O["bb"].head
    ha.location = (0, 0.02, 0.36)
    O["bal"] = [join("bal", [blob("b0", (0, 0, 0), (0.24, 0.24, 0.29), mat("bal%d" % i, c, 0.3), 28), tube("b1", [(0, 0, -0.29), (0.03, 0, -0.7), (0, 0, -1.2)], 0.008, whp)]) for i, c in enumerate(((0.92, 0.34, 0.28), (0.26, 0.58, 0.82), (0.98, 0.78, 0.26), (0.52, 0.76, 0.42)))]
    # ---- the album
    st.set("album", 5.8, 4.4, (0.72, 0.56, 0.44), (0.32, 0.46, 0.54))
    O["fr"] = []
    for i in range(6):
        c = V((-0.92 + 0.92 * (i % 3), 0.9, 2.42 - 0.92 * (i // 3)))
        f = join("fr", [box("f0", (0, 0, 0), (0.80, 0.06, 0.78), wd, 0.02), box("f1", (0, -0.035, 0), (0.66, 0.02, 0.64), M["white"] if i > 1 else mat("blank", (0.52, 0.54, 0.60)), 0.0)])
        p = pic(M, (3, 0, 2, 1)[i - 2]) if i > 1 else None
        q = None
        if i < 2:
            q = text("?", (0, 0, 0), 0.52, whp)
            q.rotation_euler = (PI / 2, 0, 0)
        O["fr"].append((f, p, q, c))
    O["y1"] = Boneco(M, you=True, s=1.15)
    # ---- the scanner
    st.set("maquina", 5.8, 4.6, (0.66, 0.70, 0.72), (0.36, 0.56, 0.62))
    P = [(0.62, -0.55), (0.70, -0.62), (1.10, -0.62), (1.20, -0.52), (1.20, 0.52), (1.10, 0.62), (0.70, 0.62), (0.62, 0.55)]
    to = lathe("sc", P + [P[0]], mat("mach", (0.95, 0.95, 0.96), 0.35), seg=72)
    to.data.transform(R(PI / 2, 4, "X"))
    to.location = (0, 0.55, 1.30)
    rn = ring("sr", (0, -0.09, 1.30), 0.90, 0.030, M["accent"], (PI / 2, 0, 0), 64)
    box("sb", (0, 0.55, 0.16), (1.5, 1.0, 0.28), mat("mach", (0.95, 0.95, 0.96), 0.35), 0.06)
    box("bd", (0, -0.30, 0.86), (0.66, 1.9, 0.12), mat("bedm", (0.60, 0.78, 0.82), 0.8), 0.05)
    box("bp", (0, -0.95, 0.42), (0.34, 0.34, 0.80), mat("mach", (0.95, 0.95, 0.96), 0.35), 0.05)
    O["b2"] = baby(M, 1.25, rom)
    box("sn", (0, -0.35, 2.92), (1.30, 0.08, 0.92), M["dark"], 0.03)
    box("sn", (0, -0.40, 2.92), (1.16, 0.02, 0.78), mat("scr", (0.80, 0.92, 0.96), 0.5, emit=(0.6, 0.85, 0.95), strength=0.35), 0.0)
    O["ps"] = [pic(M, k) for k in range(3)]
    # ---- the memory centre
    st.set("cerebro", 5.8, 4.4, (0.56, 0.50, 0.60), (0.24, 0.26, 0.46))
    bm = glass("brg", (0.98, 0.66, 0.68), 0.52)
    O["br"] = brain("br", bm, mat("brnd", (0.76, 0.38, 0.42)))
    O["hm"] = tint("hip", emission=1.0)
    O["hp"] = tube("hp", bez([(-0.20, 0, 0.02), (-0.06, 0, 0.17), (0.18, 0, 0.12), (0.22, 0, -0.04), (0.10, 0, -0.11)], 22), 0.070, O["hm"], taper=[0.55 + 0.6 * math.sin(PI * (0.15 + 0.7 * k / 22)) for k in range(23)])
    O["pb"] = [pic(M, k) for k in range(4)]
    # ---- locked
    st.set("gaveta", 5.8, 4.4, (0.72, 0.60, 0.48), (0.88, 0.62, 0.42))
    cb = mat("cab", (0.34, 0.52, 0.56), 0.5)
    box("g0", (0.42, 0.55, 1.36), (1.24, 0.90, 2.66), cb, 0.04)
    O["dw"] = []
    for i, wd_ in enumerate(("BEBÊ", "3 ANOS", "5 ANOS", "HOJE")):
        z = 2.32 - 0.62 * i
        q = [box("g1", (0, 0, 0), (1.10, 0.08, 0.54), mat("cabl", (0.48, 0.66, 0.68), 0.5) if i else mat("one2", (0.98, 0.76, 0.30), 0.5), 0.02), box("g2", (0, 0.38, -0.05), (1.02, 0.74, 0.38), cb, 0.01), box("g3", (0, -0.065, -0.14), (0.34, 0.06, 0.06), M["dark"], 0.02)]
        x = text(wd_, (0, -0.052, 0.10), 0.20, M["dark"])
        x.rotation_euler = (PI / 2, 0, 0)
        O["dw"].append((join("dw", q + [x]), V((0.42, 0.08, z))))
    O["lk"] = join("lk", [box("l0", (0, 0, 0), (0.24, 0.10, 0.20), mat("goldw", (0.96, 0.72, 0.22), 0.25), 0.03), tube("l1", bez([(-0.075, 0, 0.08), (-0.08, 0, 0.26), (0.08, 0, 0.26), (0.075, 0, 0.08)], 14), 0.024, M["white"]), cyl("l2", (0, -0.055, 0.0), 0.025, 0.02, M["dark"], 14, (PI / 2, 0, 0))])
    O["y4"] = Boneco(M, you=True, s=1.45)
    O["pg"] = [pic(M, k) for k in (2, 3)]
    # ---- your oldest one
    st.set("voce", 5.6, 4.4, (0.66, 0.60, 0.70), (0.96, 0.78, 0.48))
    O["y5"] = Boneco(M, you=True, s=1.70)
    O["cl"] = [ball("cl", (0, 0, 0), r, whp, 28) for r in (0.07, 0.11)] + [merge("cl", [blob("c", (x, 0, z), (r, r * 0.6, r), whp, 28) for x, z, r in ((-0.46, 0, 0.30), (0.0, 0.10, 0.40), (0.46, 0.0, 0.32), (-0.20, -0.16, 0.30), (0.24, -0.16, 0.30))])]
    O["pv"] = [pic(M, k) for k in range(4)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "festa":
        O["bb"].set((0, 0.20, 0.03), 0.0, armL=(1.5 + 0.5 * abs(S(t * 7)), -0.05 + 0.25 * abs(S(t * 7))), armR=(1.5 + 0.5 * abs(S(t * 7)), -0.05 + 0.25 * abs(S(t * 7))), look=(0.12 * S(t * 2.1), -0.05), tilt=0.08 * S(t * 3), mouth="none", t=t, brow=0.6)
        put(O["fl"], (0, -0.62, 1.14), None, (1 + 0.1 * S(t * 17), 1, 1 + 0.16 * S(t * 13)))
        for i, o in enumerate(O["bal"]):
            put(o, ((-1.25, -0.88, 0.92, 1.28)[i] + 0.04 * S(t * 1.4 + i), 0.9, (2.15, 2.62, 2.55, 2.05)[i] + 0.05 * S(t * 1.8 + i)), (0, 0.06 * S(t * 1.4 + i), 0))
        return {"pts": {"b": (0.0, -0.4, 2.45)}}
    if w == "album":
        a = t - T_NONE
        for i, (f, p, q, c) in enumerate(O["fr"]):
            k = pop(a, 0.05 + 0.12 * i, 0.3)
            put(f, c, (0, 0.02 * S(t * 2 + i), 0), k)
            if p:
                put(p, c + V((0, -0.10, 0.02)), None, k * 1.35)
            if q:
                put(q, c + V((0, -0.07, -0.02)), None, k * (1 + 0.10 * S(t * 5 + i)))
        O["y1"].set((-0.55, -0.45, 0.03), PI * 0.0 + 0.0, armL=(0.3, 0.2), armR=(2.3, 0.35), look=(-0.35, 0.32), mouth="o", brow=0.9, t=t, arrow=a < 2.4)
        return {"pts": {"n": (-0.46, 0.2, 1.90)}, "a": a}
    if w == "maquina":
        a, b = t - T_SCAN, t - T_SHOW
        O["b2"].set((0, -1.18, 0.98), PI, pitch=-PI / 2, legs=(0.10 + 0.12 * S(t * 4), 0.10 - 0.12 * S(t * 4)), armL=(0.5 + 0.2 * S(t * 3), 0.3), armR=(0.5 - 0.2 * S(t * 3), 0.3), mouth="none", t=t, brow=0.4)
        for i, o in enumerate(O["ps"]):
            u = (max(0.0, b) / 1.35) % 3
            on = b > 0 and int(u) == i
            put(o, (0, -0.52, 2.95), None, 1.55 * pop(u % 1, 0.0, 0.18) if on else 0.0)
        return {"pts": {}, "a": a, "b": b}
    if w == "cerebro":
        a, b = t - T_BRAIN, t - T_REC
        c = V((0, 0.1, 1.62 + 0.03 * S(t * 2)))
        put(O["br"], c, (0, 0, 0.18 * S(t * 0.9)), 1.55)
        f = b % 1.05
        gl = (math.exp(-3.0 * max(0.0, f - 0.55)) if f > 0.55 else 0.0) if b > 0 else 0.0
        k = 0.35 + 0.65 * gl if b > 0 else 0.25
        O["hp"].color = (1.0 * k, 0.74 * k, 0.16 * k, 1)
        put(O["hp"], (c.x + 0.05, c.y - 0.75, c.z - 0.06), (0, 0, 0), 1.35 * (1 + 0.14 * gl) * pop(a, 0.6, 0.35))
        for i, o in enumerate(O["pb"]):
            n = int(max(0.0, b) / 1.05)
            u = f / 0.6
            on = b > 0 and n % 4 == i and u < 1
            put(o, (lerp(-1.55 if n % 2 else 1.55, 0.05, u * u), -1.0, lerp(0.75, c.z - 0.06, u)), None, 1.3 * (1 - 0.85 * smooth((u - 0.55) / 0.45)) if on else 0.0)
        return {"pts": {"m": (0.62, -1.0, 2.52)}, "b": b, "n": int(max(0.0, b) / 1.05)}
    if w == "gaveta":
        a, b = t - T_LOCK, t - T_TRY
        pull = (0.5 + 0.5 * S(t * 8)) * (0.6 < a < 2.6)
        for i, (o, h) in enumerate(O["dw"]):
            out = 0.0
            if i == 0:
                out = 0.025 * pull
            elif i in (1, 2):
                out = (0.40, 0.74)[i - 1] * smooth((b - 0.2 - 0.6 * (i - 1)) / 0.35)  # the lower one further out, so its cake stands in front of the upper one
            put(o, h + V((0, -out, 0)))
        put(O["lk"], (0.86, -0.02 - 0.03 * pull, 2.18), (0, 0.20 * S(t * 16) * pull, 0), 1.05)
        for i, o in enumerate(O["pg"]):
            u = smooth((b - 0.5 - 0.6 * i) / 0.5)
            put(o, (0.42 + (-0.18, 0.20)[i], (-0.17, -0.52)[i], (1.70, 1.08)[i] - 0.10 + 0.46 * u + 0.03 * S(t * 3 + i)), None, 1.25 * u)
        if b < 0:
            O["y4"].set((-0.62, -0.42, 0.03), 0.85, armL=(2.35, -0.10), armR=(2.35, -0.10), look=(0.15, 0.28), lean=-0.10 - 0.12 * pull, mouth="flat" if a < 1.4 else "sad", brow=-0.7, t=t, arrow=False)
        else:
            O["y4"].set((lerp(-0.62, -0.72, smooth(b / 0.35)), -0.42, 0.03), 0.45, armL=(1.7, 0.1), armR=(0.3, 0.2), look=(0.30, 0.18), mouth="smile", brow=0.5, t=t, arrow=False)
        return {"pts": {"l": (0.95, -0.7, 2.82)}, "a": a, "b": b}
    if w == "voce":
        a = t - T_YOU
        O["y5"].set((-0.35, 0.10, 0.03), 0.12 + 0.05 * S(a * 1.2), armL=(2.15 + 0.07 * S(a * 6.0), -0.45), armR=(0.3 + 0.14 * S(a * 2.2), 0.15), look=(0.24 + 0.13 * S(a * 1.2), 0.20 + 0.09 * S(a * 2.4)), tilt=0.07 * S(a * 1.2), mouth="flat" if a < 2.0 else "smile", brow=0.6, gaze=(0.6, 0.7), t=t, arrow=False)
        Q = (V((0.16, -0.2, 2.02)), V((0.34, -0.2, 2.20)), V((0.52, 0.1, 2.78)))
        for i, o in enumerate(O["cl"]):
            put(o, Q[i] + V((0, 0, 0.02 * S(t * 2 + i))), None, pop(a, 0.3 + 0.2 * i, 0.3) * (1.0 if i < 2 else 0.92))
        n = int(max(0.0, a - 1.0) / 1.1)
        for i, o in enumerate(O["pv"]):
            u = (max(0.0, a - 1.0) / 1.1) % 1
            put(o, Q[2] + V((0.0, -0.42, 0.06)), None, 1.45 * pop(u, 0.0, 0.2) if a > 1.0 and n % 4 == i else 0.0)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "festa":
        return ("FOI A SUA FESTA!", "1 ANO DE IDADE", GOLD, INK)
    if w == "album":
        return ("OS PRIMEIROS ANOS: NADA", None, RED, CREAM, 52)
    if w == "maquina":
        return ("BEBÊS DE 4 MESES A 2 ANOS", None, CREAM, INK, 50) if row["b"] < 0 else ("ACORDADOS, VENDO FIGURAS", None, TEAL, CREAM, 50)
    if w == "cerebro":
        return ("O CENTRO DA MEMÓRIA", None, CREAM, INK, 56) if row["b"] < 0 else (f"GRAVANDO… {row['n'] + 1}", "A PARTIR DE CERCA DE 1 ANO", GOLD, INK)
    if w == "gaveta":
        return ("TRANCADA?", None, RED, CREAM) if row["b"] < 0 else ("AS OUTRAS ABREM", None, TEAL, CREAM)
    return ("QUAL É A SUA PRIMEIRA?", None, GOLD, INK, 54)


EP = dict(
    end=END, title=("POR QUE NINGUÉM LEMBRA", "DE QUANDO ERA BEBÊ?"), counter=counter, fstop=3.2,
    shots=[(0, "festa", (0, 0, 1.38), 5.2, -4, 9), (T_NONE, "festa", (0, 0, 1.42), 4.7, 4, 9), (T_NONE, "album", (0, 0, 1.55), 5.3, -4, 5, "cut"), (T_SCAN, "album", (0, 0, 1.55), 5.0, 4, 5),
           (T_SCAN, "maquina", (0, 0, 1.65), 5.9, -10, 14, "cut"), (T_BRAIN, "maquina", (0, 0, 1.68), 5.5, 8, 12), (T_BRAIN, "cerebro", (0, 0, 1.55), 5.2, -4, 5, "cut"), (T_LOCK, "cerebro", (0, 0, 1.55), 4.8, 4, 5),
           (T_LOCK, "gaveta", (0.05, 0, 1.55), 5.5, -5, 7, "cut"), (T_YOU, "gaveta", (0.05, 0, 1.52), 5.2, 4, 8), (T_YOU, "voce", (0.05, 0, 1.58), 5.4, -4, 5, "cut"), (T_CARD - 0.1, "voce", (0.05, 0, 1.58), 5.2, 4, 5), (T_CARD + 1.2, "voce", (0.05, 0, 1.05), 8.0, 4, 5)],
    caps=[(0.0, "SUA FESTA DE 1 ANO"), (2.2, "VOCÊ ESTAVA LÁ. LEMBRA?", GOLD, INK), (T_NONE, "DO COMEÇO DA VIDA, FICA VAZIO"), (T_NONE + 2.6, "O CÉREBRO NÃO GRAVAVA?"), (T_SCAN, "EM 2025 FORAM OLHAR DENTRO"), (T_SHOW, "MOSTRARAM FIGURAS PROS BEBÊS"), (T_BRAIN, "E O CENTRO DA MEMÓRIA…"), (T_REC, "JÁ ESTAVA GRAVANDO!", GOLD, INK), (T_REC + 2.4, "DESDE CERCA DE 1 ANO"), (T_LOCK, "ENTÃO TALVEZ ESTEJA TUDO LÁ"), (T_TRY, "SÓ QUE VOCÊ NÃO ABRE MAIS"), (T_TRY + 2.4, "AINDA ESTÃO TESTANDO ISSO"), (T_YOU, "QUAL É A SUA LEMBRANÇA"), (T_YOU + 1.6, "MAIS ANTIGA DE TODAS?", GOLD, INK)],
    tags=[(0.6, T_NONE, "b", "VOCÊ", CREAM, INK, 0, 36), (T_BRAIN + 1.0, T_LOCK, "m", "MEMÓRIA", GOLD, INK, 0, 32), (T_LOCK + 0.8, T_TRY, "l", "TRAVOU!", RED, CREAM, 0, 32)],
    card=(T_CARD, [(GOLD, "O BEBÊ JÁ GRAVA", "a partir de cerca de 1 ano"), (RED, "MAS NÃO ABRE MAIS", "talvez a lembrança esteja lá"), (TEAL, "ESTUDO DE 2025", "e os testes continuam")], "PRÓXIMO: POR QUE A LATINHA TEM O FUNDO PRA DENTRO?"),
    cues=[(0.1, "sparkle.wav", 0.35), *[(0.45 * i + 0.3, "clonk.wav", 0.16) for i in range(8)], (2.2, "ding.wav", 0.35), *[(T_NONE + 0.05 + 0.12 * i, "clonk.wav", 0.22) for i in range(6)], (T_NONE + 2.6, "slide-down.wav", 0.3), (T_SCAN, "power-up.wav", 0.35), *[(T_SHOW + 1.35 * i, "boing.wav", 0.25) for i in range(3)], (T_BRAIN + 0.6, "sparkle.wav", 0.3), *[(T_REC + 0.55 + 1.05 * i, "ding.wav", 0.26) for i in range(4)], *[(T_LOCK + 0.8 + 0.39 * i, "clonk.wav", 0.3) for i in range(5)], (T_TRY + 0.2, "zip-up.wav", 0.3), (T_TRY + 0.8, "zip-up.wav", 0.3), (T_YOU + 0.3, "puff.wav", 0.3), (T_YOU + 1.6, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

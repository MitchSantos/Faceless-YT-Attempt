"""CuboLab EP62: "Por que a pipoca estoura?" Facts and sources: docs/explainer/SLATE3.md (Virot & Ponomarenko, 2015)."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, V, Boneco, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, ring, show, smooth, tint, tube  # noqa: E402,F401

END = 41.0
T_POP, T_CUT, T_PRESS, T_170, T_180, T_SLOW, T_BOWL, T_CARD = 1.55, 3.4, 9.4, 14.6, 18.4, 22.0, 31.2, 35.6
S0, S1 = T_SLOW + 1.3, T_SLOW + 8.9                             # the 90 thousandths of a second last this long here


def slow(t):
    return min(1.0, max(0.0, (t - S0) / (S1 - S0)))


def kernel(M, amber, tipc, s=1.0):
    k = lathe("kernel", [(0, -0.34), (0.10, -0.33), (0.17, -0.22), (0.27, -0.02), (0.315, 0.16), (0.28, 0.29), (0.16, 0.365), (0, 0.385)], amber, seg=32, sub=1)
    t = lathe("ktip", [(0, -0.39), (0.075, -0.375), (0.115, -0.30), (0.125, -0.22), (0, -0.20)], tipc, seg=24, sub=1)
    k.scale, t.scale = (1, 0.72, 1), (1, 0.72, 1)
    return merge("kernel", [k, t])


BLOBS = [((0.0, 0.0, 0.06), 0.27), ((0.24, -0.06, 0.16), 0.22), ((-0.25, -0.04, 0.12), 0.23), ((0.05, 0.12, 0.30), 0.24), ((-0.10, -0.16, 0.30), 0.21), ((0.17, -0.17, 0.02), 0.19), ((-0.17, 0.12, -0.05), 0.20), ((0.13, 0.05, -0.14), 0.18), ((-0.05, -0.05, 0.47), 0.17), ((0.29, 0.10, 0.34), 0.15)]


def flake(M, white, hull, seed):
    r = random.Random(seed)
    P = [blob("fl", [c + r.uniform(-0.05, 0.05) for c in p], [q * r.uniform(0.85, 1.12) for _ in range(3)], white, 16) for p, q in BLOBS]
    P += [blob("flh", (r.uniform(-0.1, 0.1), -0.10, -0.20), (0.13, 0.10, 0.06), hull, 12)]
    return merge("flake", P)


def build(st):
    M = st.M
    amber, tipc, white, hull = mat("amber", (0.92, 0.55, 0.07), 0.42, clay=0.12), mat("ktip", (0.90, 0.80, 0.55)), mat("starch", (0.97, 0.94, 0.86)), mat("hull", (0.66, 0.36, 0.10))
    iron, handle, flame, flame2 = mat("iron", (0.13, 0.13, 0.15), 0.5), mat("handle", (0.55, 0.20, 0.13)), mat("flame", (0.10, 0.35, 1.0), emit=(0.10, 0.40, 1.0), strength=2.5, clay=0), mat("flame2", (1.0, 0.55, 0.12), emit=(1.0, 0.45, 0.08), strength=2.2, clay=0)
    O = {}
    # ---- the pan on the stove
    st.set("pan", 6.2, 4.6, (0.88, 0.80, 0.66), (0.24, 0.47, 0.50))
    box("stove", (0, 0.2, 0.42), (4.0, 3.0, 0.78), M["white"], 0.12)
    for x in (-1.2, -0.4, 0.4, 1.2):
        c = cyl("knob", (x, -1.33, 0.42), 0.15, 0.12, M["red"], 24, (PI / 2, 0, 0))
    O["flames"] = []
    for i in range(12):
        a = 2 * PI * i / 12
        f = lathe("flame", [(0, 0), (0.07, 0.04), (0.085, 0.12), (0.05, 0.24), (0, 0.36)], flame if i % 2 else flame2, seg=12)
        f.location = (0.72 * math.cos(a), 0.2 + 0.72 * math.sin(a), 0.80)
        O["flames"].append(f)
    for a in (0, PI / 2):
        box("grate", (0, 0.2, 1.10), (2.5, 0.12, 0.08), iron, 0.03, a)
    pan = lathe("pan", [(0, 1.20), (1.36, 1.20), (1.50, 1.24), (1.66, 1.62), (1.70, 1.62), (1.70, 1.57), (1.55, 1.17), (1.40, 1.13), (0, 1.13)], iron, (0, 0.2, 0), 64)
    h = box("panh", (2.45, 0.2, 1.52), (1.6, 0.24, 0.13), handle, 0.06)
    O["panp"] = join("panp", [pan, h])
    k0 = kernel(M, amber, tipc)
    fl = [flake(M, white, hull, q) for q in range(4)]
    O["k"], O["f"] = k0, fl[0]
    O["you"] = Boneco(M, you=True, s=1.75)
    # ---- the kernel, cut in half
    st.set("cut", 5.6, 4.4, (0.86, 0.74, 0.56), (0.55, 0.33, 0.24))
    foot = lathe("foot", [(0, 0.03), (0.75, 0.03), (0.75, 0.13), (0.30, 0.22), (0.16, 0.45), (0.16, 0.72), (0, 0.72)], M["shelf"])
    sil = lambda k, n=44: [(k * (1.10 * math.sin(q) * (1 - 0.26 * math.cos(q)) if True else 0), k * (-1.42 * math.cos(q))) for q in [2 * PI * i / n for i in range(n)]]    # noqa: E731
    shell = prism("shell", sil(1.0), 0.62, amber, (0, 0.10, 2.25), 0.10)
    inner = prism("inner", sil(0.88), 0.10, white, (0, -0.215, 2.25), 0.03)
    heart = prism("germ", [(x * 0.42, z * 0.40 - 0.55) for x, z in sil(1.0)], 0.06, mat("germ", (0.93, 0.80, 0.50)), (0, -0.275, 2.25), 0.02)
    O["cutk"] = join("cutk", [shell, inner, heart])
    blue = mat("drop", (0.12, 0.45, 0.85), 0.18, clay=0)
    O["dm"] = tint("dropm", 0.35, clay=False)
    O["drops"] = []
    r = random.Random(4)
    pts = []
    while len(pts) < 16:
        p = (r.uniform(-0.75, 0.75), r.uniform(-0.75, 1.02))
        if (p[0] / 0.82) ** 2 + ((p[1] - 0.12) / 1.0) ** 2 < 1 and all((p[0] - a) ** 2 + (p[1] - b) ** 2 > 0.085 for a, b in pts):
            pts.append(p)
    for x, z in pts:
        q = blob("drop", (0, 0, 0), (0.10, 0.07, 0.10), O["dm"], 20)
        O["drops"].append((q, x, z))
    O["arrows"] = []
    for i in range(8):
        a = 2 * PI * i / 8 + 0.2
        q = prism("arr", [(-0.07, -0.22), (0.07, -0.22), (0.07, 0.04), (0.17, 0.04), (0, 0.26), (-0.17, 0.04), (-0.07, 0.04)], 0.08, M["red_glow"], bevel=0.015)
        O["arrows"].append((q, a))
    dial = [cyl("dial", (0, 0, 0), 0.62, 0.16, M["white"], 48, (PI / 2, 0, 0)), ring("dialr", (0, -0.09, 0), 0.62, 0.055, M["dark"], (PI / 2, 0, 0))]
    for i in range(11):
        a = math.radians(210 - 24 * i)
        dial.append(box("tick", (0.47 * math.cos(a), -0.095, 0.47 * math.sin(a)), (0.035, 0.02, 0.12), M["dark"] if i < 8 else M["red"], 0.004))
        dial[-1].rotation_euler.y = PI / 2 - a
    O["needle"] = box("needle", (0, -0.12, 0), (0.055, 0.03, 0.44), M["red"], 0.01)
    O["needle"].data.transform(cena.T((0, 0, 0.17)))
    dial.append(O["needle"])
    dial.append(box("dialp", (0, 0.05, -0.77), (0.14, 0.14, 0.5), M["dark"], 0.03))
    O["dial"] = join("dialg", dial, (1.36, -0.75, 1.05))
    O["you2"] = Boneco(M, you=True, s=1.05)
    # ---- fifty kernels
    st.set("tray", 6.6, 8.6, (0.80, 0.70, 0.54), (0.24, 0.47, 0.50), 1.25)
    tray = [box("trayb", (0, 0, 0.12), (5.5, 7.7, 0.14), iron, 0.06)]
    for x, y, w, d in ((0, 3.85, 5.6, 0.16), (0, -3.85, 5.6, 0.16), (2.75, 0, 0.16, 7.8), (-2.75, 0, 0.16, 7.8)):
        box("trayr", (x, y, 0.26), (w, d, 0.36), iron, 0.06)
    O["fifty"] = []
    for i in range(50):
        x, y = -2.12 + 1.06 * (i % 5) + r.uniform(-0.08, 0.08), -3.33 + 0.74 * (i // 5) + r.uniform(-0.06, 0.06)
        a = r.uniform(0, 6.28)
        q = copy(k0, (x, y, 0.42), (PI / 2 - 0.15, 0, a), 0.86)
        f = copy(fl[i % 4], (x, y, 0.55), (r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), a), 1.0)
        O["fifty"].append((q, f, x, y, r.random()))
    order = sorted(range(50), key=lambda i: O["fifty"][i][4])
    O["when"] = {}
    for n, i in enumerate(order[:17]):                          # 34 % at 170 degrees
        O["when"][i] = T_170 + 0.9 + 2.2 * n / 17
    for n, i in enumerate(order[17:48]):                        # 96 % at 180 degrees
        O["when"][i] = T_180 + 0.7 + 1.9 * n / 31
    # ---- slow motion
    st.set("slow", 5.6, 4.4, (0.20, 0.21, 0.24), (0.16, 0.20, 0.32))
    O["sk"] = copy(k0, s=2.0)
    O["skh"] = [copy(k0, s=2.0) for _ in range(0)]
    O["sb"] = [blob("sb", (0, 0, 0), (1, 1, 1), white, 32) for _ in BLOBS]
    O["leg"] = lathe("leg", [(0, 0), (0.13, 0.02), (0.17, 0.12), (0.12, 0.40), (0.16, 0.75), (0.22, 1.0), (0, 1.05)], white, seg=24, sub=1)
    O["hulls"] = [blob("hu", (0, 0, 0), (0.47, 0.26, 0.66), amber, 24) for _ in (0, 1)]
    O["steam"] = [blob("st", (0, 0, 0), (1, 1, 1), glass("steam", (0.95, 0.97, 1.0), 0.20), 20) for _ in range(9)]
    O["ruler"] = join("ruler", [box("rul", (-1.95, 0.5, 1.75), (0.34, 0.08, 3.4), M["shelf"], 0.03)] + [box("rt", (-1.95 + 0.06, 0.45, 0.35 + 0.28 * i), (0.20 if i % 5 == 0 else 0.12, 0.02, 0.025), M["white"], 0.004) for i in range(12)])
    # ---- the bowl
    st.set("bowl", 6.2, 4.6, (0.88, 0.78, 0.62), (0.80, 0.50, 0.24))
    lathe("bowl", [(0, 0.05), (0.75, 0.05), (0.85, 0.12), (1.45, 1.05), (1.52, 1.35), (1.60, 1.35), (1.55, 1.0), (0.95, 0.04), (0, 0.03)], M["red"], (0.45, -0.1, 0.0), 64)
    O["heap"] = []
    for i in range(95):
        a, d = r.uniform(0, 2 * PI), math.sqrt(r.random())
        rr = 1.28 * d
        z = 1.10 + 0.78 * (1 - d * d) + r.uniform(-0.12, 0.10)
        O["heap"].append((copy(fl[i % 4], (0.45 + rr * math.cos(a), -0.1 + rr * math.sin(a), z), (r.uniform(-3, 3), r.uniform(-3, 3), a), 0.62), z, r.uniform(0, 1.6)))
    O["heap"].sort(key=lambda q: q[1])
    O["you3"] = Boneco(M, you=True, s=1.45)
    O["last"] = copy(k0, s=0.8)
    O["bite"] = copy(fl[1], s=0.55)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "pan":
        for i, f in enumerate(O["flames"]):
            f.scale = (1, 1, 0.75 + 0.30 * S(t * 11 + i * 2.1) * S(t * 7 + i))
        sh = ramp(t, 0.0, T_POP) * (t < T_POP)
        jump = max(0.0, 1 - ((t - T_POP - 0.55) / 0.55) ** 2) if t > T_POP else 0.0
        O["panp"].location = (0.012 * S(t * 47) * sh, 0, 0.010 * S(t * 61) * sh)
        put(O["k"], (0.0 + 0.05 * S(t * 53) * sh, 0.0, 1.52 + 0.10 * sh * abs(S(t * 19))), (0.25 * S(t * 41) * sh, 0.55 + 0.35 * S(t * 37) * sh, 0.3), 1.15 if t < T_POP else 0.0)
        k = pop(t, T_POP, 0.22) if t >= T_POP else 0.0
        put(O["f"], (0.05, 0.0, 1.62 + 1.35 * jump), (2.4 * max(0, t - T_POP) if t < T_POP + 1.1 else 2.64, 0.4, 0.2), 1.35 * k)
        up = ramp(t, T_POP, T_POP + 0.12)
        O["you"].set((-1.25, 1.55, 0.03 + 0.25 * up * max(0.0, 1 - ((t - T_POP - 0.25) / 0.25) ** 2)), 0.55, armL=(0.3 + 2.4 * up, 0.3 * up), armR=(0.3 + 2.4 * up, 0.3 * up), look=(0.15, -0.15 + 0.35 * up), mouth="laugh" if up > 0.5 else "o", brow=0.6 + 0.4 * up, eyes=1.0 + 0.15 * up, t=t)
        return {"pts": {"you": O["you"].top(0.95)}, "deg": 25 + 155 * ramp(t, -0.4, T_POP)}
    if w == "cut":
        heat, pr = ramp(t, T_CUT + 2.6, T_PRESS + 3.6), ramp(t, T_PRESS - 0.6, T_PRESS + 3.6)
        sh = pr ** 2 * 0.02
        put(O["cutk"], (sh * S(t * 57), 0, sh * S(t * 71)), s=1 + 0.02 * pr * S(t * 23) ** 2)
        c = V((0.10, 0.42, 0.90)).lerp(V((1.0, 0.95, 0.90)), pr)
        for i, (q, x, z) in enumerate(O["drops"]):
            a = 0.02 + 0.05 * heat + 0.05 * pr
            q.color = (*c, 1)
            g = pop(t, T_CUT + 0.9 + 0.06 * i, 0.3) * (1 + 0.95 * pr + 0.10 * pr * S(t * 17 + i))
            put(q, (x + a * S(t * (9 + 14 * pr) + i * 1.9) + sh * S(t * 57), -0.30, 2.25 + z + a * C(t * (8 + 13 * pr) + i * 2.7)), s=max(g, 1e-3))
        for q, a in O["arrows"]:
            k = pop(t, T_PRESS + 0.4, 0.35) * (1 + 0.12 * S(t * 12))
            d = 0.60 + 0.07 * S(t * 12)
            put(q, (d * 0.98 * S(a), -0.40, 2.25 + d * 1.22 * C(a)), (0, a, 0), max(k, 0) * 1.05)
        O["needle"].rotation_euler.y = -math.radians(120 - 240 * (0.02 + 0.93 * pr) - (3 * S(t * 31) if pr > 0.9 else 0))
        put(O["dial"], s=max(1e-3, pop(t, T_CUT + 3.4, 0.35)))
        scared = pr > 0.6
        O["you2"].set((-1.52, -0.75, 0.03), 0.85 - 0.15 * scared, armL=(0.2 + 0.8 * scared, 0.2), armR=(1.7 - 0.7 * scared + 0.15 * S(t * 3), 0.1), look=(0.10, 0.30), mouth="o" if scared else "smile", brow=0.8 if scared else 0.2, lean=0.12 * scared, t=t)
        return {"pts": {"drop": (0.05, -0.3, 2.70), "shell": (-0.98, -0.2, 2.85), "dial": (1.36, -0.6, 1.95), "you": O["you2"].top(1.0)}, "deg": 25 + 145 * heat, "pr": 1 + 9 * pr}
    if w == "tray":
        n = 0
        hot = 170 + 10 * ramp(t, T_180 - 0.5, T_180 + 0.4)
        for i, (k, f, x, y, z) in enumerate(O["fifty"]):
            tw = O["when"].get(i, 1e9)
            g = pop(t, tw, 0.2) if t > tw else 0.0
            u = (t - tw) / 0.7
            h = 1.6 * (1 - (2 * u - 1) ** 2) if 0 < u < 1 else 0.0
            sh = 0.02 if t < tw else 0.0
            put(k, (x + sh * S(t * 47 + i), y + sh * S(t * 53 + 2 * i), 0.42), s=0.86 if t <= tw else 0.0)
            put(f, (x, y, 0.55 + h), s=1.0 * g)
            n += t > tw
        return {"pts": {}, "deg": hot, "n": n}
    if w == "slow":
        u = slow(t)
        ms = 90 * u
        crack, grow, legk, fly = ramp(u, 0.02, 0.10), 0.16 + 0.84 * ramp(u, 0.08, 0.60), ramp(u, 0.14, 0.40), max(0.0, (u - 0.42) / 0.58)
        z0 = 0.80
        z = z0 + 0.55 * legk + 1.75 * (fly - 0.30 * fly * fly)
        turn = 2.6 * fly
        sh = 0.03 * (1 - crack) * ramp(t, T_SLOW + 0.2, S0)
        put(O["sk"], (sh * S(t * 43), 0, z0 + sh * S(t * 57)), (0, 0.0, 0), 2.0 + 0.10 * crack if u < 0.12 else 0.0)
        M_ = cena.T((0, 0, z)) @ cena.R(turn, 4, "Y")
        for i, (o, (p, r)) in enumerate(zip(O["sb"], BLOBS)):
            g = max(0.42 * ramp(u, 0.0, 0.08), ramp(grow, 0.06 * i - 0.1, 0.55 + 0.045 * i))
            P = M_ @ (V(p) * (0.6 + 1.5 * g))
            q = 2.0 * r * g * (0.55 + 0.75 * g)
            put(o, P, s=q if u > 0.05 else 0.0)
        for i, o in enumerate(O["hulls"]):
            sg = (-1, 1)[i]
            op = ramp(u, 0.10, 0.55)
            P = M_ @ V((sg * (0.15 + 0.62 * op), 0.06, 0.04 - 0.10 * op))
            put(o, P, (0, turn + sg * (-0.16 + 1.15 * op), 0), (1.0 if u >= 0.12 else 0.0) * (1 - 0.42 * op))
        L = 0.02 + 0.95 * legk
        P = M_ @ V((0.10, -0.05, -0.30 - L * 0.80))
        put(O["leg"], P, (0, turn, 0), (1.0 * min(1, 3 * legk), 1.0 * min(1, 3 * legk), max(1e-3, L)) if legk > 0 else 0.0)
        for i, o in enumerate(O["steam"]):
            a = 2 * PI * i / 9
            q = ramp(u, 0.06, 0.45)
            put(o, (1.9 * q * C(a), 0.3 + 0.5 * S(a), z0 + 1.3 * q * S(a) + 0.2), s=(0.12 + 0.34 * q) * (q > 0) * (1 - ramp(u, 0.35, 0.60)))
        return {"pts": {"leg": tuple(M_ @ V((0.10, -0.3, -0.42 - L * 0.40))), "fl": tuple(M_ @ V((0, 0, 1.25)))}, "ms": ms}
    if w == "bowl":
        k = ramp(t, T_BOWL - 0.1, T_BOWL + 1.3)
        for i, (o, z, d) in enumerate(O["heap"]):
            u = (t - T_BOWL + 0.55 - 0.012 * i) / 0.45
            put(o, (o.location.x, o.location.y, z + max(0.0, 1 - u) ** 1.0 * 4.0), s=0.62 if u > 0 else 0.0)
        c = (t - T_BOWL - 1.9) % 2.1 if t > T_BOWL + 1.9 else 0.0
        bite = ramp(c, 0.1, 0.65) * (1 - ramp(c, 1.15, 1.40))
        O["you3"].set((-1.62, -0.35, 0.03 + 0.10 * abs(S(t * 7)) * (t < T_BOWL + 1.7)), 0.45 - 0.35 * bite, armL=(2.7 * (t < T_BOWL + 1.7) + 0.1, 0.25), armR=(lerp(2.7 if t < T_BOWL + 1.7 else 0.5, 1.95, bite), lerp(0.25, -0.28, bite)), mouth="laugh" if bite < 0.5 else "o", brow=0.5, t=t)
        O["bite"].matrix_world = O["you3"].hand(1, (0, -0.02, -0.42)) @ cena.Matrix.Scale(0.34, 4)
        show(O["bite"], t > T_BOWL + 1.7 and c < 0.95)
        put(O["last"], (1.95, -1.75, 0.20), (PI / 2, 0, 0.6), 0.8)
        return {"pts": {"last": (1.95, -1.75, 0.55), "you": O["you3"].top(1.0)}}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "pan":
        return (f"{row['deg']:.0f} °C", None, RED if row["deg"] > 170 else CREAM, CREAM if row["deg"] > 170 else INK)
    if w == "cut":
        if t < T_PRESS:
            return (f"{row['deg']:.0f} °C",)
        return (f"PRESSÃO: {row['pr']:.0f} X A DE FORA", f"{row['deg']:.0f} °C", RED if row["pr"] > 7 else CREAM, CREAM if row["pr"] > 7 else INK)
    if w == "tray":
        return (f"ESTOURARAM: {row['n'] * 2}%", f"{row['deg']:.0f} °C", TEAL if row["n"] >= 48 else CREAM, CREAM if row["n"] >= 48 else INK)
    if w == "slow":
        return (f"{row['ms'] / 1000:.3f}".replace(".", ",") + " SEGUNDO", "CÂMERA LENTA")
    return ("PANELINHA DE PRESSÃO", None, TEAL, CREAM)


EP = dict(
    end=END, title=("POR QUE A PIPOCA", "ESTOURA?"), counter=counter, fstop=3.4,
    shots=[(0, "pan", (-0.1, 0, 2.05), 7.6, -8, 20), (T_CUT, "pan", (-0.1, 0, 2.30), 7.0, -5, 18),
           (T_CUT, "cut", (0, 0, 2.05), 7.2, 6, 10, "cut"), (T_PRESS - 0.6, "cut", (0, 0, 2.05), 6.6, 2, 10), (T_PRESS + 1.0, "cut", (0.05, 0, 2.05), 6.9, 0, 9), (T_170, "cut", (0.05, 0, 2.10), 6.3, -4, 9),
           (T_170, "tray", (0, 0.0, 0.2), 13.2, -14, 52, "cut"), (T_SLOW, "tray", (0, 0.0, 0.2), 12.0, 8, 50),
           (T_SLOW, "slow", (0, 0, 1.55), 5.4, 0, 8, "cut"), (S0 + 1.6, "slow", (0, 0, 1.65), 5.4, 4, 8), (S1, "slow", (0, 0, 2.45), 7.0, 8, 8), (T_BOWL, "slow", (0, 0, 2.50), 7.2, 10, 8),
           (T_BOWL, "bowl", (0.10, 0, 1.55), 8.3, -6, 18, "cut"), (T_CARD - 0.2, "bowl", (0.10, 0, 1.55), 7.9, 0, 18), (T_CARD + 1.4, "bowl", (0.10, 0, 0.45), 8.6, 0, 18)],
    caps=[(0.0, "UM GRÃO DE MILHO NO FOGO…"), (T_POP, "POP!", RED, CREAM), (T_CUT, "VAMOS CORTAR UM NO MEIO"), (T_CUT + 2.2, "TEM ÁGUA AQUI DENTRO", TEAL, CREAM), (T_CUT + 4.4, "ELA ESQUENTA E VIRA VAPOR…"),
          (T_PRESS, "…MAS A CASCA NÃO DEIXA SAIR", RED, CREAM), (T_PRESS + 2.6, "A PRESSÃO SÓ AUMENTA…"), (T_170, "TESTE: 50 GRÃOS A 170 °C"), (T_180, "E A 180 °C?", GOLD, INK), (T_180 + 2.0, "QUASE TODOS!", TEAL, CREAM),
          (T_SLOW, "AGORA BEM DEVAGAR…"), (S0 + 0.1, "A CASCA RACHA", RED, CREAM), (S0 + 1.3, "O MIOLO INCHA CERCA DE 8 VEZES"), (S0 + 3.2, "UMA PERNINHA EMPURRA O CHÃO…", GOLD, INK), (S0 + 5.2, "…E ELA PULA!", TEAL, CREAM),
          (T_BOWL, "CADA GRÃO É UMA"), (T_BOWL + 0.01, "CADA GRÃO: UMA PANELA DE PRESSÃO"), (T_BOWL + 2.4, "MAS SEMPRE SOBRA UM…", GOLD, INK)],
    tags=[(T_CUT + 2.3, T_PRESS - 0.2, "drop", "ÁGUA", TEAL, CREAM, 0, 36), (T_PRESS + 0.2, T_170 - 0.2, "shell", "CASCA", GOLD, INK, 0, 34), (S0 + 2.2, S0 + 4.6, "leg", "PERNINHA", TEAL, CREAM, 0, 34), (T_BOWL + 2.4, T_CARD, "last", "EU?", RED, CREAM, -30, 38)],
    card=(T_CARD, [(TEAL, "TEM ÁGUA DENTRO DO GRÃO", "ela vira vapor e a casca segura"), (RED, "CERCA DE 180 °C: 96% ESTOURAM", "a 170 °C, só 34%"), (GOLD, "MENOS DE 0,1 SEGUNDO", "o miolo incha cerca de 8 vezes")], "PRÓXIMO: E SE TODO MUNDO PULASSE JUNTO?"),
    cues=[(0.0, "zip-up.wav", 0.35), (T_POP, "boing.wav", 0.8), (T_POP, "puff.wav", 0.7), (T_CUT, "clonk.wav", 0.4), (T_CUT + 0.9, "drip.wav", 0.6), (T_CUT + 2.2, "ding.wav", 0.4), (T_CUT + 3.4, "clink.wav", 0.4), (T_PRESS, "squeak.wav", 0.5), (T_PRESS + 0.4, "power-up.wav", 0.35), (T_PRESS + 2.6, "squeak.wav", 0.4),
          (T_170, "ding.wav", 0.4), *[(T_170 + 0.9 + 2.2 * n / 9, "puff.wav", 0.30) for n in range(9)], (T_180, "zip-up.wav", 0.4), *[(T_180 + 0.7 + 1.9 * n / 14, "puff.wav", 0.34) for n in range(14)], (T_180 + 2.6, "sparkle.wav", 0.45),
          (T_SLOW, "slide-down.wav", 0.4), (S0 + 0.1, "clonk.wav", 0.6), (S0 + 1.3, "zip-up.wav", 0.4), (S0 + 3.2, "squeak.wav", 0.45), (S0 + 4.6, "boing.wav", 0.6), (T_BOWL, "crowd_shout.wav", 0.0), (T_BOWL + 0.2, "puff.wav", 0.5), (T_BOWL + 0.6, "puff.wav", 0.4), (T_BOWL + 1.0, "sparkle.wav", 0.5), (T_BOWL + 2.4, "squeak.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)],
)
EP["caps"] = [c for c in EP["caps"] if c[1] != "CADA GRÃO É UMA"]
EP["cues"] = [c for c in EP["cues"] if c[2] > 0]

if __name__ == "__main__":
    cena.main(EP, build, pose)

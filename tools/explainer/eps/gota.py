"""CuboLab EP85: "O martelo não quebra esse vidro" (Prince Rupert's drop). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_HIT1, T_HIT2, T_MAKE, T_CUT, T_TAIL, T_CRACK, T_POOF, T_CARD = 1.1, 3.0, 6.4, 13.6, 21.6, 25.6, 28.2, 36.8
TAIL = [(0, 0, 0.60), (0.02, 0, 0.95), (0.10, 0, 1.30), (0.02, 0, 1.62), (0.16, 0, 1.92), (0.40, 0, 2.05)]


def drop(name, m, s=1.0):
    """A tadpole of glass: the round head at the origin, the tail running up."""
    pr = [(0.0, -0.40), (0.17, -0.37), (0.32, -0.25), (0.385, -0.06), (0.36, 0.13), (0.27, 0.31), (0.165, 0.46), (0.095, 0.58), (0.066, 0.68), (0.001, 0.70)]
    o = join(name, [lathe("dh", pr, m, seg=48, sub=2), tube("dt", bez(TAIL, 40), 0.066, m, taper=[1.0 - 0.72 * k / 40 for k in range(41)], res=8)])
    o.scale = (s, s, s)
    return o


def goggles(M):
    return join("gog", [*[ring("gr", (q * 0.105, -0.225, 0.19), 0.092, 0.022, M["dark"], (PI / 2, 0, 0)) for q in (-1, 1)], box("gb", (0, -0.225, 0.19), (0.04, 0.03, 0.04), M["dark"], 0.008), *[box("gs", (q * 0.228, 0.0, 0.19), (0.025, 0.42, 0.055), M["dark"], 0.008) for q in (-1, 1)], *[blob("gl", (q * 0.105, -0.222, 0.19), (0.088, 0.008, 0.088), glass("ggl", (0.72, 0.92, 1.0), 0.08), 24) for q in (-1, 1)]])


def build(st):
    M = st.M
    O = {}
    gl = mat("gla", (0.52, 0.86, 0.92), 0.08)
    gl.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.62
    steel, wood, hot = mat("steel", (0.55, 0.58, 0.62), 0.25), mat("hwood", (0.70, 0.46, 0.26)), mat("hot", (1.0, 0.46, 0.10), 0.3, emit=(1.0, 0.36, 0.06), strength=1.6, clay=0)
    spark = mat("spark", (1.0, 0.86, 0.22), emit=(1.0, 0.78, 0.15), strength=1.2, clay=0)
    # ---- the hammer
    st.set("golpe", 5.8, 4.4, (0.64, 0.56, 0.50), (0.30, 0.50, 0.58))
    O["anv"] = join("anv", [box("a1", (0.30, 0, 0.62), (1.50, 0.85, 0.34), steel, 0.05), box("a2", (0.30, 0, 0.32), (0.72, 0.6, 0.40), steel, 0.05), box("a3", (0.30, 0, 0.10), (1.15, 0.8, 0.18), steel, 0.04)])
    O["d1"] = drop("d1", gl, 0.98)
    O["ham"] = join("ham", [cyl("hh", (0, 0, 0), 0.075, 1.75, wood, rot=(0, PI / 2, 0)), box("hb", (-0.95, 0, -0.06), (0.36, 0.40, 0.72), steel, 0.05), box("hc", (-0.95, 0, -0.44), (0.42, 0.46, 0.12), steel, 0.03)])
    O["you"] = Boneco(M, you=True, s=1.35)
    O["gog"] = goggles(M)
    O["ding"] = [prism("st", [(0.0, 0.5), (0.10, 0.10), (0.0, -0.05), (-0.10, 0.10)], 0.05, spark, bevel=0.01) for _ in range(9)]
    # ---- how it is made
    st.set("feito", 5.8, 4.4, (0.60, 0.62, 0.66), (0.28, 0.32, 0.48))
    O["rod"] = join("rod", [cyl("rd", (0, 0, 0.75), 0.07, 1.5, steel), ball("rb", (0, 0, 0), 0.22, hot, 28)])
    O["dr"] = drop("dr", tint("cool", 0.8, False), 0.72)
    O["dr"].children[0].data.materials[0] = O["dr"].children[1].data.materials[0]
    lathe("bk", [(0.0, 0.02), (0.92, 0.02), (0.96, 0.08), (0.98, 1.80), (1.03, 1.84), (1.00, 1.86), (0.94, 1.82), (0.91, 0.10), (0.0, 0.10)], glass("bkg", (0.86, 0.96, 1.0), 0.22), (0, 0, 0), 64)
    lathe("wa", [(0.0, 0.10), (0.90, 0.10), (0.92, 1.45), (0.0, 1.45)], glass("wat", (0.24, 0.62, 0.92), 0.42), (0, 0, 0), 64)
    O["st"] = [ball("sm", (0, 0, 0), 0.20, mat("steam", (0.92, 0.94, 0.98)), 16) for _ in range(14)]
    O["bb"] = [ball("bu", (0, 0, 0), 0.05, mat("bub", (0.86, 0.96, 1.0), 0.2), 12) for _ in range(16)]
    # ---- cut open
    st.set("corte", 5.8, 4.4, (0.70, 0.66, 0.58), (0.96, 0.80, 0.56))
    out = [(0.385 * math.sin(a) * (1 if a < PI / 2 else 1), -0.40 * math.cos(a)) for a in (0,)]
    prof = [(0.0, -0.40), (0.17, -0.37), (0.30, -0.27), (0.378, -0.10), (0.375, 0.07), (0.31, 0.24), (0.215, 0.39), (0.125, 0.53), (0.07, 0.68), (0.05, 0.90)]
    pts = [(p.x, p.z) for p in bez([(x, 0, z) for x, z in prof], 36)]
    poly = pts + [(-x, z) for x, z in reversed(pts[1:])]
    k = 2.35
    prism("c1", [(x * k, z * k) for x, z in poly], 0.26, mat("cold", (0.30, 0.62, 0.92), 0.3), (0, 0, 1.52), 0.05)
    inn = [(x * 0.66, z * 0.74 - 0.005) for x, z in poly if z < 0.62]
    O["core"] = prism("c2", [(x * k, z * k) for x, z in inn], 0.10, mat("pull", (0.94, 0.36, 0.26), 0.35), (0, -0.14, 1.52), 0.03)
    aw = [(0, 0.055), (0.24, 0.055), (0.24, 0.13), (0.42, 0), (0.24, -0.13), (0.24, -0.055), (0, -0.055)]
    O["in"] = [(prism("ai", aw, 0.08, M["white"], bevel=0.015), a) for a in [2 * PI * i / 9 - PI / 2 + 0.35 for i in range(9)]]
    O["pl"] = [(prism("ap", aw, 0.05, M["white"], bevel=0.01), a) for a in (0.5, PI - 0.5, PI + 0.6, 2 * PI - 0.6)]
    # ---- the tail
    st.set("cauda", 5.8, 4.4, (0.60, 0.56, 0.66), (0.24, 0.46, 0.54))
    box("ta", (-0.05, 0, 0.30), (3.0, 1.0, 0.56), wood, 0.05)
    O["d2"] = drop("d2", gl, 1.05)
    O["you2"] = Boneco(M, you=True, s=1.2)
    O["gog2"] = goggles(M)
    O["ham2"] = join("ham2", [cyl("hh", (0, 0, 0), 0.055, 1.35, wood, rot=(0, PI / 2, 0)), box("hb", (-0.72, 0, -0.05), (0.27, 0.30, 0.52), steel, 0.04), box("hc", (-0.72, 0, -0.32), (0.31, 0.34, 0.09), steel, 0.02)])
    O["front"] = ball("fr", (0, 0, 0), 0.11, spark, 18)
    O["wh"] = tube("wh", [(0, 0, 0)] * 41, 0.076, mat("crk", (0.97, 0.98, 1.0)), taper=[1.0 - 0.60 * k / 40 for k in range(41)], res=6)
    r = random.Random(4)
    dust = mat("dust", (0.80, 0.94, 0.98), 0.2)
    O["bit"] = [(prism("bt", [(-0.05, -0.04), (0.06, -0.02), (0.0, 0.07)], 0.03, dust, bevel=0.004), r.uniform(0, 2 * PI), r.uniform(-0.5, 1.4), r.uniform(0.7, 2.3), r.uniform(-6, 6)) for _ in range(90)]
    O["cl"] = [(ball("cl", (0, 0, 0), 0.26, dust, 16), r.uniform(0, 2 * PI), r.uniform(-0.6, 1.4), r.uniform(0.3, 0.9)) for _ in range(16)]
    O["pile"] = [blob("pi", (0.55 + r.gauss(0, 0.34), max(-0.36, min(0.36, r.gauss(-0.1, 0.18))), 0.585), (0.10, 0.09, 0.05), dust, 12) for _ in range(26)]
    O["hd"] = [blob("hd", (0, 0, 0), (0.10, 0.09, 0.05), dust, 12) for _ in range(7)]
    return O


def hammer(t, hits):
    """Angle of the hammer: up, down on each hit, and a bounce."""
    a = 1.05 + 0.05 * math.sin(t * 2)
    for h in hits:
        u = t - h
        if -0.22 < u <= 0:
            a = lerp(1.05, 0.0, ((u + 0.22) / 0.22) ** 2)
        elif 0 < u < 0.9:
            a = 0.62 * math.sin(min(PI, u / 0.42 * PI)) if u < 0.42 else 1.05 * smooth((u - 0.42) / 0.45)
    return a


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "golpe":
        last = max([h for h in (T_HIT1, T_HIT2, 4.4) if h <= t] or [-9])
        u = t - last
        j = 0.03 * S(u * 70) * math.exp(-9 * u) if u < 0.6 else 0.0
        put(O["d1"], (0.30, j, 1.19 + abs(j)), (0, -0.55, 0))
        a = hammer(t, (T_HIT1, T_HIT2, 4.4))
        # the pivot is the hand's end of the handle, out on the right; the head comes down on the round part
        O["ham"].matrix_basis = T((2.13, 0, 2.13)) @ R(a, 4, "Y") @ T((-0.875, 0, 0))
        O["you"].set((-0.95, 0.35, 0.03), 0.35, armL=(0.4, 0.2) if u > 0.5 else (2.3, 0.3), armR=(0.4, 0.2) if u > 0.5 else (2.3, 0.3), look=(0.25, 0.0), mouth="o" if u < 1.6 else "flat", brow=float(u < 1.6), eyes=1.2 if u < 1.0 else 1.0, t=t, arrow=False, hop=0.12 * S(PI * min(1, max(0, u / 0.3))) if u < 0.3 else 0.0)
        O["gog"].matrix_basis = O["you"].M @ O["you"].B @ O["you"].H
        O["gog"].scale = [x * 1.0 for x in O["gog"].scale]
        for i, o in enumerate(O["ding"]):
            q = u / 0.45
            an = PI * (i + 0.5) / 9
            put(o, (0.22 + (0.42 + 0.55 * q) * C(an), -0.45, 1.52 + (0.20 + 0.55 * q) * S(an)), (0, PI / 2 - an, 0), max(0.0, 0.62 * (1 - q)) if 0 <= q < 1 else 0.0)
        return {"pts": {"d": (0.05, -0.5, 0.80)}, "n": sum(h <= t for h in (T_HIT1, T_HIT2, 4.4))}
    if w == "feito":
        a = t - T_MAKE
        f = max(0.0, a - 1.5)
        g = min(1.0, max(0.0, a / 1.5))
        put(O["rod"], (0, 0, 3.05 + 0.02 * S(t * 3) + 2.4 * smooth((f - 0.7) / 0.8)), s=1.0)
        z = 2.95 - 0.55 * g - 4.0 * f * f if f < 0.42 else max(0.40, 1.70 - 0.55 * (f - 0.42))
        if f >= 0.42:
            z = max(0.40, 1.69 - 0.62 * (f - 0.42))
        hot = 1 - ramp(a, 2.2, 4.6)
        put(O["dr"], (0.02 * S(t * 9) * (f > 0.4) * (z > 0.41), 0, z), (0, 0.25 * (1 - smooth((z - 0.62) / 0.6)) * 0 + 0.10 * S(t * 2) * (z > 0.41), 0), lerp(0.25, 0.72, g))
        O["dr"].children[1].scale = (1, 1, lerp(0.35, 1.0, g))
        col = (lerp(0.45, 1.0, hot), lerp(0.84, 0.42, hot), lerp(0.92, 0.08, hot), 1.0)
        for c in O["dr"].children:
            c.color = col
        for i, o in enumerate(O["st"]):
            u = (t * 0.45 + i / 14) % 1.0
            on = ramp(a, 1.95, 2.2) * (1 - ramp(a, 5.6, 6.6))
            put(o, (0.65 * S(i * 2.4) + 0.2 * S(t + i), 0.4 * C(i * 2.4), 1.55 + 1.75 * u), s=on * (0.5 + 1.0 * u) * min(1, 5 * u, 4 * (1 - u)))
        for i, o in enumerate(O["bb"]):
            u = (t * 1.1 + i / 16) % 1.0
            put(o, (0.30 * S(i * 2.4), 0.30 * C(i * 2.4) - 0.1, lerp(z, 1.42, u)), s=ramp(a, 1.95, 2.1) * (1 - ramp(a, 5.2, 6.4)) * (0.6 + 0.8 * u))
        return {"pts": {"o": (0.0, -0.4, 3.45), "w": (0.0, -1.0, 0.42)}, "a": a}
    if w == "corte":
        a = t - T_CUT
        q = 0.06 * S(t * 7)
        put(O["core"], s=(pop(a, 2.9, 0.4) * (1 - 0.03 * (0.5 + 0.5 * S(t * 7))),) * 3)
        O["core"].location = (0, -0.14, 1.52)
        for i, (o, an) in enumerate(O["in"]):
            rad = 1.34 + q
            x, z = C(an), S(an)
            put(o, (x * rad, -0.05, 1.62 + z * (rad + 0.12)), (0, PI - an, 0), pop(a, 1.0 + 0.06 * i, 0.3))
        for i, (o, an) in enumerate(O["pl"]):
            put(o, (C(an) * (0.44 + q), -0.24, 1.42 + S(an) * (0.50 + q)), (0, PI - an, 0), 0.80 * pop(a, 3.4 + 0.08 * i, 0.3))
        return {"pts": {"a": (0.78, -0.4, 2.72), "b": (0.0, -0.4, 1.42)}, "a": a, "v": 7.0 * smooth((a - 4.6) / 1.4)}
    if w == "cauda":
        c = min(1.0, max(0.0, (t - T_CRACK) / (T_POOF - T_CRACK)))
        gone = t >= T_POOF
        p = t - T_POOF
        base, turn, k0 = V((0.88, 0, 0.58 + 0.40 * 0.74)), R(-1.35, 3, "Y"), 0.74
        put(O["d2"], base + V((0.006 * S(t * 60) * (0 < c < 1), 0, 0)), (0, -1.35, 0), k0 * pop(p, 3.4, 0.35) if gone else k0)
        hit = T_POOF + 4.6
        O["ham2"].matrix_basis = T((2.26, 0, 1.515)) @ R(hammer(t, (hit, hit + 1.2)) if p > 0 else 1.0, 4, "Y") @ T((-0.66, 0, 0))
        show(O["ham2"], p > 3.4)
        path = [turn @ p for p in bez(TAIL, 40)]
        k = int(round(40 * (1 - c)))
        for i, q in enumerate(O["wh"].data.splines[0].points):
            v = path[max(i, k)] * k0 + base
            q.co = (*v, 1.0)
        show(O["wh"], 0 < c < 1 and not gone)
        f = 40 * (1 - c)
        n = min(int(f), 39)
        v = path[n].lerp(path[n + 1], f - n) * k0 + base
        put(O["front"], v + V((0, -0.05, 0)), s=(0.9 + 0.3 * S(t * 40)) if 0 < c < 1 else 0.0)
        reach = smooth((t - T_TAIL - 1.4) / 1.2)
        Y = O["you2"]
        if not gone:
            Y.set((-1.06, -0.02, 0.03 + 0.55), 1.10, armR=(lerp(0.3, 1.92, reach), lerp(0.1, -0.10, reach)), armL=(0.3, 0.2), look=(-0.35, 0.02), mouth="flat" if t < T_CRACK - 0.1 else "o", brow=float(t > T_CRACK), eyes=1.0 if t < T_CRACK else 1.25, t=t if t < T_CRACK else None, lean=0.06 * reach)
        else:
            k2, hop = smooth((p - 3.5) / 0.5), max([0.10 * S(PI * min(1.0, (t - h) / 0.3)) for h in (hit, hit + 1.2) if 0 < t - h < 0.3] or [0.0])
            tr = smooth((p - 6.6) / 0.6) * (0.75 + 0.25 * S(t * 3.5))
            Y.set((-1.06, -0.02, 0.03 + 0.55), lerp(lerp(1.10, 0.10, smooth((p - 0.3) / 0.6)), 1.05, k2), armL=(0.2, 0.35), armR=(lerp(0.2, 1.75, tr), lerp(0.35, 0.0, tr)), look=(-0.30 * k2, 0.02), mouth="flat" if p < 4.6 or p > 6.6 else "o", eyes=0.1 if 0.8 < p < 1.1 or 1.6 < p < 1.85 else 1.1, t=None, arrow=p > 1.0, hop=hop)
        O["gog2"].matrix_basis = Y.M @ Y.B @ Y.H
        for i, (o, an, h, sp, ro) in enumerate(O["bit"]):
            if gone:
                land = lambda q: V((base.x + C(an) * sp * min(q, 1.2) * 0.9 - 0.7 * max(0.0, h), S(an) * sp * min(q, 1.2) * 0.5 - 0.2, base.z + h * 0.3 + 2.2 * q - 4.9 * q * q))      # noqa: E731
                down = lambda z: 0.2245 + (0.0504 + (base.z + h * 0.3 - z) / 4.9) ** 0.5      # noqa: E731  seconds until a splinter is down at height z
                y, low = land(down(0.62)), 0.62
                if not (-1.48 < y.x < 1.38 and -0.44 < y.y < 0.44):
                    low = 0.065      # misses the block: down to the table
                q = min(p, down(low))
                x = land(q)
                x.z = max(x.z, low)
                put(o, x, (ro * q, ro * 1.3 * q, an), 0.0 if abs(y.x + 1.06) < 0.30 and -0.42 < y.y < 0.25 else 1.0)      # none in the hero's shoes
            else:
                put(o, s=0.0)
        for i, (o, an, h, sp) in enumerate(O["cl"]):
            u = max(0.0, p / 1.3)
            put(o, base + V((C(an) * sp * u ** 0.5, S(an) * 0.5 * sp * u ** 0.5 - 0.1, h * 0.22 + 0.4 * u)) - V((0.75 * max(0.0, h), 0, 0)), s=max(0.0, 1.5 * min(1, 14 * u) * (1 - u)) if gone and u < 1 else 0.0)
        for o in O["pile"]:
            show(o, p > 0.35)
        for i, o in enumerate(O["hd"]):
            o.matrix_basis = Y.M @ Y.B @ Y.H @ T((-0.16 + 0.055 * i, 0.10 * S(i * 2.3), 0.445))
            show(o, p > 0.3)
        return {"pts": {"t": tuple(base + V((-1.5, -0.2, 0.9))), "f": (v.x + 0.34, v.y - 0.2, v.z)}, "c": c, "p": p}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "golpe":
        n = row["n"]
        return (f"MARTELO {n}  X  0 VIDRO" if False else f"{n} MARTELADAS, 0 TRINCAS" if n != 1 else "1 MARTELADA, 0 TRINCAS", None, CREAM, INK, 52)
    if w == "feito":
        return ("VIDRO DERRETIDO", None, (232, 120, 40), CREAM, 56) if row["a"] < 2.0 else ("ESFRIANDO…", None, (62, 140, 214), CREAM) if row["a"] < 4.4 else ("GOTA PRONTA", None, TEAL, CREAM)
    if w == "corte":
        v = row["v"]
        return ("POR FORA X POR DENTRO", None, CREAM, INK, 52) if v < 0.2 else (f"≈ {v:.0f} TONELADAS/cm²", "O APERTO NA CASCA", (62, 140, 214), CREAM, 50)
    if row["p"] >= 0:
        return ("VIROU PÓ", None, GOLD, INK) if row["p"] < 3.4 else ("CABEÇA  X  RABO", None, CREAM, INK) if row["p"] < 6.5 else ("SIM OU NÃO?", None, GOLD, INK)
    return ("SÓ UM TOQUE NO RABO…", None, CREAM, INK, 54) if row["c"] <= 0 else ("6.000 km/h", "EM CÂMERA MUITO LENTA", RED, CREAM)


EP = dict(
    end=END, title=("O MARTELO NÃO", "QUEBRA ESSE VIDRO"), counter=counter, fstop=3.2,
    shots=[(0, "golpe", (0.06, 0, 1.60), 5.5, -4, 6), (T_HIT2, "golpe", (0.06, 0, 1.60), 5.3, 0, 6), (T_MAKE, "golpe", (0.06, 0, 1.60), 5.1, 5, 6), (T_MAKE, "feito", (0, 0, 1.90), 5.4, -4, 8, "cut"), (T_CUT, "feito", (0, 0, 1.55), 4.6, 4, 8), (T_CUT, "corte", (0, 0, 2.10), 6.1, -4, 4, "cut"), (T_TAIL, "corte", (0, 0, 2.10), 5.8, 4, 4),
           (T_TAIL, "cauda", (-0.16, 0, 1.62), 5.4, -4, 5, "cut"), (T_CRACK, "cauda", (-0.14, 0, 1.60), 5.1, 0, 5), (T_POOF, "cauda", (-0.14, 0, 1.60), 5.15, 2, 5), (T_POOF + 1.8, "cauda", (-0.15, 0, 1.65), 5.25, 3, 5), (T_CARD - 0.1, "cauda", (-0.14, 0, 1.62), 5.0, 5, 5), (T_CARD + 1.2, "cauda", (-0.10, 0, 0.95), 7.6, 5, 5)],
    caps=[(0.0, "ISSO É VIDRO"), (T_HIT1, "BONC!", RED, CREAM), (T_HIT1 + 0.9, "NADA?!"), (T_HIT2, "BONC! NADA DE NOVO", RED, CREAM), (4.9, "COMO ASSIM?", GOLD, INK), (T_MAKE, "PINGUE VIDRO DERRETIDO…"), (T_MAKE + 2.0, "…NA ÁGUA FRIA", (62, 140, 214), CREAM), (T_MAKE + 4.4, "NASCE A GOTA DO PRÍNCIPE RUPERT", GOLD, INK), (T_CUT, "POR FORA, ELA ESFRIA PRIMEIRO", (62, 140, 214), CREAM), (T_CUT + 2.9, "O MIOLO ENCOLHE E PUXA A CASCA", RED, CREAM), (T_CUT + 5.2, "CASCA ESPREMIDA NÃO TRINCA"), (T_TAIL, "MAS ELA TEM UM PONTO FRACO"), (T_TAIL + 1.8, "A PONTA DO RABINHO", GOLD, INK), (T_CRACK, "A TRINCA CORRE POR DENTRO…", RED, CREAM), (T_POOF, "PUF!", RED, CREAM), (T_POOF + 1.4, "A GOTA TODA VIRA PÓ"), (T_POOF + 4.0, "FORTE NA CABEÇA, FRÁGIL NO RABO", GOLD, INK), (T_POOF + 6.5, "VOCÊ APERTARIA?")],
    tags=[(T_CUT + 1.0, T_TAIL, "a", "CASCA", (62, 140, 214), CREAM, 0, 40), (T_CUT + 3.2, T_TAIL, "b", "MIOLO", RED, CREAM, 0, 38)],
    card=(T_CARD, [((62, 140, 214), "A CASCA ESFRIA PRIMEIRO", "e fica espremida por fora"), (TEAL, "MARTELO NA CABEÇA: NADA", "a trinca não consegue abrir"), (RED, "TOQUE NO RABO: PÓ", "a trinca corre a 6.000 km/h")], "PRÓXIMO: POR QUE O QUEIJO TEM BURACO?"),
    cues=[(0.1, "puff.wav", 0.25), (T_HIT1, "clonk_big.wav", 0.7), (T_HIT1 + 0.08, "clink.wav", 0.4), (T_HIT2, "clonk_big.wav", 0.7), (T_HIT2 + 0.08, "clink.wav", 0.4), (4.4, "clonk_big.wav", 0.6), (4.9, "ding.wav", 0.4), (T_MAKE, "puff.wav", 0.3), (T_MAKE + 1.5, "drip.wav", 0.4), (T_MAKE + 1.95, "splash.wav", 0.5), (T_MAKE + 2.1, "puff.wav", 0.5), (T_MAKE + 4.4, "sparkle.wav", 0.4), (T_CUT, "clink.wav", 0.4), *[(T_CUT + 1.0 + 0.09 * i, "clonk.wav", 0.18) for i in range(7)], (T_CUT + 2.9, "boing.wav", 0.35), (T_CUT + 5.2, "ding.wav", 0.4), (T_TAIL, "puff.wav", 0.3), (T_TAIL + 2.4, "squeak.wav", 0.35), (T_CRACK, "clink.wav", 0.5), (T_CRACK + 0.2, "zip-up.wav", 0.45), (T_POOF, "clonk_big.wav", 0.6), (T_POOF, "puff.wav", 0.6), (T_POOF + 0.1, "sparkle.wav", 0.5), (T_POOF + 3.4, "boing.wav", 0.35), (T_POOF + 4.6, "clonk_big.wav", 0.6), (T_POOF + 5.8, "clonk_big.wav", 0.6), (T_POOF + 6.5, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

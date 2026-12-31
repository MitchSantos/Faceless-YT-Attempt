"""CuboLab EP93: "Por que o metal parece gelado?" (it takes your heat away faster). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_TERM, T_HEAT, T_SKIN, T_ICE, T_MELT, T_SUN, T_ASK, T_CARD = 4.4, 9.4, 16.2, 20.6, 23.8, 28.6, 33.4, 36.8


def plank(name, x, y, z, w, d, h, m, line):
    """A block of wood with its grain."""
    q = [box("p0", (0, 0, 0), (w, d, h), m, 0.04)]
    for k in range(max(2, int(h / 0.16))):
        zz = -h / 2 + (k + 0.7) * h / max(2, int(h / 0.16)) * 0.98
        if abs(zz) < h / 2 - 0.03:
            q.append(tube("p1", [(-w / 2 + 0.05 + (w - 0.1) * i / 8, -d / 2 - 0.002, zz + 0.022 * math.sin(i * 1.3 + k * 2.1)) for i in range(9)], 0.009, line))
    return join(name, q, (x, y, z))


def heat(M, m, n):
    """Little pieces of heat with a face."""
    one = cena.merge("heat", [blob("h0", (0, 0, 0), (0.085, 0.085, 0.085), m, 18), *[ball("h1", (q * 0.030, -0.075, 0.018), 0.015, M["eye"], 10) for q in (-1, 1)], tube("h2", [(0.026 * math.cos(a), -0.082, -0.018 + 0.016 * math.sin(a)) for a in [PI + PI * i / 6 for i in range(7)]], 0.006, M["eye"])])
    return [one] + [copy(one) for _ in range(n - 1)]


def therm(m, dark):
    """A thermometer: glass, scale, bulb. The red column is a separate cylinder."""
    q = [cyl("t0", (0, 0, 0.62), 0.085, 1.10, glass("tg", (0.92, 0.97, 1.0), 0.26), 28), ball("t1", (0, 0, 0.10), 0.135, m, 28), ball("t2", (0, 0, 1.17), 0.085, glass("tg", (0.92, 0.97, 1.0), 0.26), 20)]
    q += [box("t3", (0.10, -0.03, 0.34 + 0.11 * k), (0.07 if k % 2 else 0.12, 0.012, 0.014), dark, 0.0) for k in range(8)]
    return join("therm", q)


def build(st):
    M = st.M
    O = {}
    steel, wood, line = mat("steel", (0.62, 0.66, 0.72), 0.22), mat("wood", (0.80, 0.56, 0.32), 0.6), mat("grain", (0.60, 0.38, 0.20), 0.7)
    steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.55
    hot = mat("hot", (1.0, 0.52, 0.16), 0.4, emit=(1.0, 0.40, 0.08), strength=0.7)
    red, skin = mat("redl", (0.92, 0.20, 0.16), 0.3), M["skin"][1]
    # ---- one hand on each
    st.set("mesa", 5.8, 4.6, (0.70, 0.62, 0.56), (0.36, 0.52, 0.66))
    box("m0", (-0.66, -0.35, 0.36), (1.02, 0.86, 0.70), steel, 0.05)
    for q in (-1, 1):
        for z in (0.12, 0.60):
            blob("bolt", (-0.66 + q * 0.42, -0.785, z), (0.035, 0.018, 0.035), mat("bolt", (0.40, 0.43, 0.48), 0.3), 14)
    plank("w0", 0.66, -0.35, 0.36, 1.02, 0.86, 0.70, wood, line)
    O["you"] = Boneco(M, you=True, s=1.85)
    O["th"] = [therm(red, M["dark"]) for _ in range(2)]
    O["col"] = [cyl("tc", (0, 0, 0.5), 0.050, 1.0, red, 20) for _ in range(2)]
    O["flk"] = [join("flk", [box("f", (0, 0, 0), (0.030, 0.02, 0.20), mat("ice", (0.80, 0.93, 1.0), 0.2), 0.005, ) for _ in range(1)] + [prism("f", [(-0.015, -0.10), (0.015, -0.10), (0.015, 0.10), (-0.015, 0.10)], 0.02, mat("ice", (0.80, 0.93, 1.0), 0.2), bevel=0.002, rot=(0, a, 0)) for a in (PI / 3, -PI / 3)]) for _ in range(7)]
    # ---- the heat walks out of the finger
    st.set("calor", 5.8, 4.6, (0.70, 0.62, 0.56), (0.52, 0.40, 0.52))
    box("m1", (-0.74, 0.25, 1.02), (1.30, 0.8, 1.98), steel, 0.05)
    plank("w1", 0.74, 0.25, 1.02, 1.30, 0.8, 1.98, wood, line)
    for x in (-0.74, 0.74):
        lathe("fi", [(0.0, 0.0), (0.16, 0.03), (0.26, 0.13), (0.30, 0.30), (0.30, 0.95), (0.32, 1.10), (0.31, 1.30), (0.33, 2.6), (0.0, 2.6)], skin, (x, 0.10, 2.02), 40, 1)
        blob("na", (x, -0.17, 2.36), (0.17, 0.06, 0.20), mat("nail", (0.98, 0.80, 0.72), 0.3), 24)
    O["hm"] = heat(M, hot, 34)
    O["hw"] = heat(M, hot, 5)
    # ---- what the skin feels: a speedometer
    st.set("pele", 5.8, 4.6, (0.70, 0.62, 0.56), (0.30, 0.46, 0.50))
    O["nd"] = []
    for x, m in ((-0.76, steel), (0.76, wood)):
        cyl("g0", (x, 0.10, 2.25), 0.70, 0.16, m, 64, (PI / 2, 0, 0))
        cyl("g1", (x, 0.0, 2.25), 0.60, 0.06, M["white"], 64, (PI / 2, 0, 0))
        for k in range(9):
            a = PI * (1.12 - 1.24 * k / 8)
            c = (0.30, 0.66, 0.40) if k < 3 else (0.98, 0.76, 0.22) if k < 6 else (0.92, 0.26, 0.20)
            o = box("g2", (x + 0.49 * math.cos(a), -0.05, 2.25 + 0.49 * math.sin(a)), (0.13, 0.03, 0.055), mat("gk%d" % (k // 3), c, 0.4), 0.01)
            o.rotation_euler = (0, -a, 0)
        O["nd"].append(join("nd", [prism("n0", [(0.0, -0.045), (0.47, 0.0), (0.0, 0.045), (-0.08, 0.0)], 0.04, M["dark"], bevel=0.005), cyl("n1", (0, 0, 0), 0.075, 0.07, M["dark"], 24, (PI / 2, 0, 0))], (x, -0.09, 2.25)))
    O["you2"] = Boneco(M, you=True, s=1.35)
    # ---- two ice cubes
    st.set("gelo", 5.8, 4.6, (0.70, 0.62, 0.56), (0.90, 0.66, 0.44))
    box("m2", (-0.74, -0.1, 0.20), (1.26, 1.3, 0.34), steel, 0.05)
    plank("w2", 0.74, -0.1, 0.20, 1.26, 1.3, 0.34, wood, line)
    ice = glass("iceg", (0.72, 0.90, 1.0), 0.55)
    O["ice"] = [box("ic", (0, 0, 0), (0.80, 0.80, 0.80), ice, 0.10) for _ in range(2)]
    O["core"] = [join("ico", [blob("i0", (x, -0.1, z), (0.05, 0.05, 0.13), mat("icew", (0.97, 0.99, 1.0), 0.3), 12) for x, z in ((-0.12, 0.05), (0.04, -0.06), (0.15, 0.10), (0.0, 0.16))]) for _ in range(2)]
    wat = mat("water", (0.50, 0.78, 0.96), 0.08)
    O["pud"] = [blob("pu", (0, 0, 0), (0.60, 0.58, 0.022), wat, 40) for _ in range(2)]
    O["drip"] = [ball("dp", (0, 0, 0), 0.040, wat, 12) for _ in range(5)]
    O["clk"] = [cyl("k0", (0, 0.5, 2.05), 0.40, 0.10, M["white"], 56, (PI / 2, 0, 0)), ring("k1", (0, 0.44, 2.05), 0.40, 0.045, M["dark"], (PI / 2, 0, 0))]
    O["h1"] = join("h1", [box("h", (0, 0, 0.13), (0.035, 0.02, 0.30), M["dark"], 0.005)], (0, 0.42, 2.05))
    O["h2"] = join("h2", [box("h", (0, 0, 0.09), (0.050, 0.02, 0.20), M["dark"], 0.005)], (0, 0.42, 2.05))
    # ---- in the sun it turns round
    st.set("sol", 5.8, 4.6, (0.92, 0.80, 0.56), (0.98, 0.76, 0.40))
    for x, m in ((-0.72, steel), (0.76, wood)):
        for k in range(3):
            box("s0", (x, -0.42 + 0.21 * k, 0.52), (1.24, 0.17, 0.07), m, 0.02)
        for z in (0.82, 1.03):
            box("s1", (x, 0.18, z), (1.24, 0.06, 0.16), m, 0.02)
        for q in (-0.50, 0.50):
            box("s2", (x + q, -0.20, 0.25), (0.07, 0.50, 0.50), M["dark"], 0.02)
            box("s3", (x + q, 0.23, 0.80), (0.07, 0.06, 0.62), M["dark"], 0.02)
    sun = mat("sun", (1.0, 0.86, 0.30), 0.4, emit=(1.0, 0.70, 0.16), strength=1.6)
    O["sun"] = join("sun", [ball("u0", (0, 0, 0), 0.34, sun, 36), *[prism("u1", [(0.44, -0.07), (0.68, 0.0), (0.44, 0.07)], 0.06, sun, bevel=0.01, rot=(0, k * PI / 5, 0)) for k in range(10)]], (0.0, 1.1, 2.62))
    O["you3"] = Boneco(M, you=True, s=1.25)
    O["frd"] = Boneco(M, 3, 3, 3, 1, s=1.25, long_hair=True)
    O["hs"] = heat(M, hot, 12)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "mesa":
        sh = 0.035 * S(t * 47) * (t > 0.5)
        on = t > T_TERM
        O["you"].set((0.012 * S(t * 41) * (t > 0.5), 0.36, 0.03), 0.0, armR=(0.98, -0.02), armL=(0.98, -0.02 + 0.8 * sh), look=(-0.55 if 0.5 < t < 2.4 or 6.4 < t else 0.55 if t < T_TERM else 0.0, -0.22), mouth="o" if t < 2.4 else "smile" if t < T_TERM else "o", brow=1.0, eyes=1.0, t=t, arrow=False, tilt=-0.05 if t < 2.4 else 0.05)
        for i, o in enumerate(O["flk"]):
            u = (t * 0.45 + i / 7) % 1.0
            put(o, (-1.20 + 0.17 * i + 0.05 * S(t * 2 + i), -0.86, 0.75 + 0.85 * u), (0, t + i, 0), 0.85 * min(1, 5 * u) * (1 - u) ** 0.5 * (t > 0.4) * (t < T_TERM))
        for i, x in enumerate((-0.66, 0.66)):
            k = pop(t, T_TERM + 0.15 * i, 0.35)
            put(O["th"][i], (x * 1.62, -0.62, 0.72), None, 1.02 * k)
            v = 0.10 + 0.52 * smooth((t - T_TERM - 0.4) / 1.6)
            put(O["col"][i], (x * 1.62, -0.62, 0.72 + 1.02 * (0.10 + v / 2)), None, (1, 1, v * 1.02) if k > 0.6 else 0.0)
        return {"pts": {"a": (-0.66, -0.9, 0.36), "b": (0.66, -0.9, 0.36)}, "c": 22 * smooth((t - T_TERM - 0.4) / 1.6)}
    if w == "calor":
        a = t - T_HEAT
        for i, o in enumerate(O["hm"]):
            u = (a * 0.62 + i / 34) % 1.0
            if a * 0.62 + i / 34 < 1.0 and u > a * 0.62 + 0.001:
                put(o, s=0.0)
                continue
            f = -0.52 + 1.04 * ((i * 13) % 34 + 0.5) / 34
            z = lerp(2.10, 0.14, u ** 0.9)
            x = -0.74 + f * smooth(u / 0.35)
            put(o, (x, -0.24, z + 0.03 * abs(S(t * 13 + i))), (0, 0.2 * S(t * 9 + i), 0), 1.05 * min(1.0, 8 * u, 6 * (1 - u)))
        for i, o in enumerate(O["hw"]):
            z = 1.90 - 0.175 * i
            k = pop(a, 0.25 + 0.95 * i, 0.3)
            put(o, (0.74 + 0.08 * S(i * 2.2 + t * 1.3), -0.24, z + 0.018 * S(t * 4 + i) + 0.2 * (1 - k)), (0, 0.12 * S(t * 2 + i), 0), 1.05 * k)
        return {"pts": {"a": (-0.74, -0.6, 2.62), "b": (0.74, -0.6, 2.62)}, "a": a}
    if w == "pele":
        a = t - T_SKIN
        for i, (o, v) in enumerate(zip(O["nd"], (0.90, 0.16))):
            k = smooth((a - 0.3 - 0.5 * i) / 0.7) * v + 0.02 * S(t * (19 if i == 0 else 5)) * (a > 0.6)
            o.rotation_euler = (0, -PI * (1.12 - 1.24 * k), 0)
        O["you2"].set((0, -0.35, 0.03), 0.0, armL=(1.9 + 0.1 * S(t * 4), 0.75), armR=(1.9 - 0.1 * S(t * 4), 0.75), look=(0.35 * S(a * 1.7), 0.35), mouth="o" if a < 2.2 else "smile", t=t, arrow=False)
        return {"pts": {"a": (-0.76, -0.5, 1.42), "b": (0.76, -0.5, 1.42)}, "a": a}
    if w == "gelo":
        a = t - T_ICE
        m = max(0.0, t - T_MELT)
        mel = (smooth(m / 3.8), 0.13 * smooth(m / 4.2))
        for i, x in enumerate((-0.74, 0.74)):
            f = min(1.0, max(0.0, (a - 0.2 * i) / 0.42))
            s = 1 - 0.93 * mel[i]
            z = 0.37 + 0.40 * s ** 1.15 + 3.3 * (1 - f * f)
            put(O["ice"][i], (x, -0.1, z), (0, 0, 0.3), (s, s, s ** 1.15))
            put(O["core"][i], (x, -0.1, z), (0, 0, 0.3), s * 0.95 if s > 0.2 else 0.0)
            p = smooth(mel[i] * 1.6)
            put(O["pud"][i], (x, -0.1, 0.375), None, (max(0.02, 0.98 * p),) * 2 + (1.0,) if m > 0 else 0.0)
        for i, o in enumerate(O["drip"]):
            u = (m * 1.1 + i / 5) % 1.0
            put(o, (-1.10 + 0.17 * i, -0.755 - 0.02, 0.36 - 0.30 * u * u), s=(1 - 0.4 * u) if 1.6 < m < 4.6 else 0.0)
        sp = smooth(m / 0.5) * m
        O["h1"].rotation_euler = (0, 3.6 * sp, 0)
        O["h2"].rotation_euler = (0, 0.6 + 0.3 * sp, 0)
        for o in O["clk"] + [O["h1"], O["h2"]]:
            show(o, True)
        return {"pts": {"a": (-0.74, -0.9, 0.20), "b": (0.74, -0.9, 0.20)}, "a": a, "m": m}
    if w == "sol":
        a = t - T_SUN
        O["sun"].rotation_euler = (0, t * 0.35, 0)
        q = (a - 1.0) % 2.6 if a > 1.0 else -1
        up = abs(S(PI * min(1, q / 0.55))) * 0.55 if 0 <= q < 0.55 else 0.0
        ouch = 0 <= q < 1.2
        sit = dict(sit=True) if False else {}
        O["you3"].set((-0.72, -0.36, 0.55 - 1.25 * 0.30 + 0.02 + up), 0.0, legs=(1.45, 1.45), armL=(1.0 if not ouch else 2.4, 0.02 if not ouch else 0.6 + 0.2 * S(t * 25)), armR=(1.0 if not ouch else 2.4, 0.02 if not ouch else 0.6 - 0.2 * S(t * 25)), mouth="o" if ouch else "flat", brow=1.0 if ouch else 0.0, look=(0.0, 0.1) if ouch else (0.7, 0.0), t=t, arrow=False, **sit)
        O["frd"].set((0.76, -0.36, 0.55 - 1.25 * 0.30 + 0.02), 0.0, legs=(1.45, 1.45), armL=(0.5, 0.2), armR=(0.5, 0.2), mouth="laugh" if ouch else "smile", look=(-0.6, 0.0), t=t)
        for i, o in enumerate(O["hs"]):
            # along the seat and the two slats of the back, from both ends towards you
            side, row = (-1 if i % 2 else 1), i // 2 % 3
            u = (a * 0.8 + (i // 6) * 0.5 + row * 0.17 + (0.08 if side > 0 else 0.0)) % 1.0
            y, zz = ((-0.33, 0.645), (0.06, 0.82), (0.06, 1.03))[row]
            put(o, (-0.72 + side * lerp(0.57, 0.20, u), y, zz + 0.03 * abs(S(t * 11 + i))), (0, 0.2 * S(t * 9 + i), 0), 0.86 * min(1.0, 6 * u, 5 * (1 - u)) * ramp(a, 0.6, 0.9))
        return {"pts": {"a": (-0.72, -0.8, 0.30), "b": (0.76, -0.8, 0.30)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "mesa":
        return ("METAL  X  MADEIRA", None) if t < T_TERM else (f"{row['c']:.0f} °C  =  {row['c']:.0f} °C", "A MESMA TEMPERATURA", CREAM if t < T_TERM + 2 else GOLD, INK)
    if w == "calor":
        return ("ESTRADA LIVRE  X  FILA", None, CREAM, INK, 56)
    if w == "pele":
        return ("VELOCIDADE DO CALOR", None, TEAL, CREAM, 56)
    if w == "gelo":
        return ("METAL OU MADEIRA?", None, GOLD, INK, 60) if row["m"] <= 0 else ("O METAL GANHOU", None, TEAL, CREAM) if row["m"] > 3.0 else ("DERRETENDO…", None)
    return ("AI!", None, RED, CREAM) if t < T_ASK else ("QUEM JÁ PULOU?", None, GOLD, INK)


EP = dict(
    end=END, title=("POR QUE O METAL", "PARECE GELADO?"), counter=counter, fstop=3.2,
    shots=[(0, "mesa", (0.0, 0, 1.38), 4.9, -5, 9), (T_TERM, "mesa", (0.0, 0, 1.34), 4.5, 2, 9), (T_HEAT, "mesa", (0.0, 0, 1.36), 4.9, 5, 9), (T_HEAT, "calor", (0, 0, 1.72), 5.2, -4, 5, "cut"), (T_SKIN, "calor", (0, 0, 1.66), 4.9, 4, 5), (T_SKIN, "pele", (0, 0, 1.75), 5.3, -4, 4, "cut"), (T_ICE, "pele", (0, 0, 1.75), 5.1, 4, 4),
           (T_ICE, "gelo", (0, 0, 1.28), 4.8, -5, 12, "cut"), (T_MELT, "gelo", (0, 0, 1.28), 4.7, -2, 12), (T_SUN, "gelo", (0, 0, 1.26), 4.6, 5, 12), (T_SUN, "sol", (0, 0, 1.45), 5.2, -5, 8, "cut"), (T_CARD - 0.1, "sol", (0, 0, 1.45), 5.0, 4, 8), (T_CARD + 1.2, "sol", (0, 0, 0.95), 8.0, 4, 8)],
    caps=[(0.0, "UMA MÃO NO METAL, UMA NA MADEIRA"), (2.4, "QUAL ESTÁ MAIS FRIO?", GOLD, INK), (T_TERM, "OLHE OS TERMÔMETROS…"), (T_TERM + 2.0, "NENHUM! ESTÃO IGUAIS", RED, CREAM), (T_HEAT, "MAS O CALOR SAI DO SEU DEDO"), (T_HEAT + 1.8, "NO METAL, ELE CORRE EMBORA", RED, CREAM), (T_HEAT + 4.2, "NA MADEIRA, QUASE NÃO ANDA", GOLD, INK), (T_SKIN, "SUA PELE NÃO É TERMÔMETRO"), (T_SKIN + 2.0, "ELA SENTE O CALOR IR EMBORA", TEAL, CREAM), (T_ICE, "ONDE O GELO DERRETE PRIMEIRO?", GOLD, INK), (T_MELT, "VALENDO!"), (T_MELT + 3.0, "NO METAL, QUE PARECIA GELADO", RED, CREAM), (T_SUN, "E NO SOL FORTE?"), (T_SUN + 1.0, "AÍ O CALOR CORRE PRA VOCÊ", RED, CREAM), (T_ASK, "JÁ SENTOU NUM BANCO ASSIM?", GOLD, INK)],
    tags=[(0.3, T_HEAT, "a", "METAL", CREAM, INK, 0, 38), (0.5, T_HEAT, "b", "MADEIRA", (150, 92, 54), CREAM, 0, 38), (T_HEAT + 0.3, T_SKIN, "a", "METAL", CREAM, INK, 0, 38), (T_HEAT + 0.5, T_SKIN, "b", "MADEIRA", (150, 92, 54), CREAM, 0, 38), (T_SKIN + 0.3, T_ICE, "a", "METAL", CREAM, INK, 0, 38), (T_SKIN + 0.8, T_ICE, "b", "MADEIRA", (150, 92, 54), CREAM, 0, 38), (T_ICE + 0.5, T_SUN, "a", "METAL", CREAM, INK, 0, 38), (T_ICE + 0.7, T_SUN, "b", "MADEIRA", (150, 92, 54), CREAM, 0, 38)],
    card=(T_CARD, [(GOLD, "A TEMPERATURA É A MESMA", "se os dois ficaram no mesmo lugar"), (RED, "O METAL LEVA SEU CALOR", "rápido, por isso parece gelado"), (TEAL, "NO SOL, É O CONTRÁRIO", "ele entrega o calor rápido também")], "PRÓXIMO: POR QUE VOCÊ FICA TONTO AO GIRAR?"),
    cues=[(0.1, "puff.wav", 0.25), (0.5, "squeak.wav", 0.4), (2.4, "ding.wav", 0.35), (T_TERM, "clink.wav", 0.4), (T_TERM + 0.4, "zip-up.wav", 0.35), (T_TERM + 2.0, "ding.wav", 0.45), (T_HEAT, "puff.wav", 0.35), *[(T_HEAT + 0.4 + 0.22 * i, "clink.wav", 0.12) for i in range(26)], (T_SKIN, "clonk.wav", 0.4), (T_SKIN + 0.4, "power-up.wav", 0.35), (T_SKIN + 2.0, "ding.wav", 0.35), (T_ICE + 0.4, "clonk_big.wav", 0.4), (T_ICE + 0.6, "clonk_big.wav", 0.4), (T_MELT, "ding.wav", 0.4), *[(T_MELT + 0.4 + 0.45 * i, "drip.wav", 0.35) for i in range(8)], (T_MELT + 3.0, "sparkle.wav", 0.4), *[(T_SUN + 1.0 + 2.6 * i, "boing.wav", 0.45) for i in range(3)], *[(T_SUN + 1.02 + 2.6 * i, "squeak.wav", 0.4) for i in range(3)], (T_ASK, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP91: "Por que a chuva tem cheiro?" (petrichor: bubbles throw it up). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_SOIL, T_DROP, T_HIT, T_FIZZ, T_NOSE, T_NAME, T_ASK, T_CARD = 5.6, 11.6, 13.4, 16.2, 22.4, 28.0, 32.6, 36.8


def many(o, n):
    """The same shape n times (one mesh, quick to build)."""
    return [o] + [copy(o) for _ in range(n - 1)]


def grains(base, spots):
    """Still grains: one mesh, many places; spots = (x, y, z, rx, ry, rz)."""
    for q, (x, y, z, a, b, c) in zip(many(base, len(spots)), spots):
        q.location, q.scale = (x, y, z), (a, b, c)


def wisp(m, r=0.030):
    return tube("wi", [(0, 0, 0)] * 13, r, m, taper=[0.25 + 0.85 * math.sin(PI * k / 12) for k in range(13)])


def curl(o, p, t, k, h=1.1, a=0.14):
    retube(o, bez([V(p) + V((a * math.sin(t * 2.2 + k + 4.2 * u) * (0.3 + u), 0, h * u)) for u in (0, 0.25, 0.5, 0.75, 1.0)], 12), [0.25 + 0.85 * math.sin(PI * i / 12) for i in range(13)])


def build(st):
    M = st.M
    O = {}
    r = random.Random(12)
    earth, dark, wat = mat("earth", (0.66, 0.44, 0.28), 0.8), mat("earthd", (0.42, 0.27, 0.18), 0.8), mat("water", (0.38, 0.68, 0.94), 0.1)
    gold = mat("geo", (0.98, 0.76, 0.22), 0.3, emit=(0.9, 0.6, 0.1), strength=0.35)
    # ---- dry earth, the first drops
    st.set("terra", 5.8, 4.6, (0.70, 0.48, 0.32), (0.44, 0.54, 0.66))
    for k in range(34):                                         # cracks
        x, y, a = r.uniform(-2.6, 2.6), r.uniform(-1.9, 1.9), r.uniform(0, PI)
        tube("cr", [(x, y, 0.036), (x + 0.16 * math.cos(a), y + 0.16 * math.sin(a), 0.036), (x + 0.30 * math.cos(a + 0.6), y + 0.30 * math.sin(a + 0.6), 0.036)], 0.016, dark, taper=[1, 0.8, 0.3])
    O["you"] = Boneco(M, you=True, s=1.75)
    O["dr"] = [(d, r.uniform(-1.4, 1.4), r.uniform(-0.6, 1.0), r.uniform(0, 1)) for d in many(lathe("d", [(0.001, 0.13), (0.018, 0.08), (0.045, 0.01), (0.048, -0.02), (0.034, -0.045), (0.001, -0.055)], wat, seg=20), 12)]
    O["spot"] = [cyl("sp", (x, y, 0.038 + 0.0012 * i), 0.10, 0.012, dark, 24) for i, (_, x, y, _) in enumerate(O["dr"])]
    O["wi"] = [wisp(gold) for _ in range(6)]
    # ---- inside the ground
    st.set("solo", 5.8, 4.6, (0.70, 0.48, 0.32), (0.56, 0.72, 0.80))
    box("s0", (0, 0.5, 1.12), (3.6, 1.0, 2.16), earth, 0.05)
    box("s1", (0, 0.5, 2.26), (3.6, 1.02, 0.14), mat("top", (0.76, 0.56, 0.36), 0.8), 0.04)
    peb = mat("peb", (0.80, 0.64, 0.46), 0.7)
    for q in (dark, peb):
        grains(ball("st", (0, 0, 0), 1.0, q, 16), [(r.uniform(-1.7, 1.7), -0.005, r.uniform(0.15, 2.1), r.uniform(0.04, 0.12), 0.03, r.uniform(0.03, 0.09)) for _ in range(23)])
    grn = mat("leaf", (0.42, 0.66, 0.32))
    for x in (-0.95, 1.0):
        tube("pl", bez([(x, 0.2, 2.3), (x + 0.05, 0.2, 2.7), (x - 0.02, 0.2, 3.05)], 8), 0.030, grn)
        for q, z in ((-1, 2.66), (1, 2.84), (-1, 3.02)):
            blob("lf", (x + q * 0.17, 0.2, z), (0.17, 0.03, 0.075), grn, 18)
    bug = mat("bug", (0.46, 0.78, 0.50), 0.35)
    O["bug"] = [(join("bg", [tube("b", [(-0.09, 0, 0), (0.09, 0, 0)], 0.075, bug, res=8), ball("l", (-0.09, 0, 0), 0.075, bug, 16), ball("rr", (0.09, 0, 0), 0.075, bug, 16), *[ball("e", (q * 0.035, -0.066, 0.018), 0.017, M["eye"], 10) for q in (-1, 1)], tube("s", [(0.03 * math.cos(a), -0.072, -0.020 + 0.018 * math.sin(a)) for a in [PI + PI * i / 6 for i in range(7)]], 0.006, M["eye"])]), x, z) for x, z in ((-1.1, 1.55), (-0.35, 1.75), (0.45, 1.42), (1.15, 1.72), (-0.75, 0.85), (0.05, 1.02), (0.85, 0.80))]
    O["geo"] = [(q, k % 7, k) for k, q in enumerate(many(ball("ge", (0, 0, 0), 0.050, gold, 14), 35))]
    # ---- one drop, slowly
    st.set("gota", 5.8, 4.6, (0.70, 0.48, 0.32), (0.30, 0.40, 0.58))
    box("g0", (0, 0.4, 0.55), (4.2, 1.7, 1.06), earth, 0.05)
    for q, n in ((peb, 46), (dark, 24)):
        grains(ball("gr", (0, 0, 0), 1.0, q, 14), [(r.uniform(-1.95, 1.95), r.uniform(-0.3, 1.1), 1.07, r.uniform(0.06, 0.13), r.uniform(0.06, 0.12), r.uniform(0.02, 0.05)) for _ in range(n)])
    g2 = glass("gdrop", (0.36, 0.68, 0.96), 0.42)
    O["fall"] = lathe("fa", [(0.001, 0.95), (0.05, 0.75), (0.20, 0.45), (0.38, 0.12), (0.42, -0.08), (0.36, -0.28), (0.20, -0.41), (0.001, -0.45)], g2, seg=48, sub=1)
    O["dome"] = lathe("do", [(0.001, 1.0), (0.38, 0.95), (0.70, 0.74), (0.92, 0.42), (1.0, 0.10), (1.02, 0.0), (0.001, 0.0)], g2, seg=56, sub=1)
    O["bub"] = [(q, r.uniform(0, 2 * PI), math.sqrt(r.random()), r.random(), r.uniform(0.6, 1.3)) for q in many(ball("bu", (0, 0, 0), 0.075, mat("bub", (0.95, 0.98, 1.0), 0.1), 16), 34)]
    O["jet"] = [(q, r.uniform(-1, 1), r.uniform(-0.5, 0.5), r.random(), r.uniform(0.7, 1.4)) for q in many(ball("je", (0, 0, 0), 0.040, gold, 10), 40) + many(ball("je", (0, 0, 0), 0.040, wat, 10), 20)]
    O["wi2"] = [wisp(gold, 0.036) for _ in range(5)]
    # ---- five in a trillion
    st.set("nariz", 5.8, 4.6, (0.70, 0.48, 0.32), (0.34, 0.30, 0.48))
    O["you2"] = Boneco(M, you=True, s=2.3)
    O["nose"] = box("no", (0, -0.235, 0.145), (0.085, 0.10, 0.085), M["skin"][1], 0.03)
    O["nose"].parent = O["you2"].head
    grey = mat("mol", (0.62, 0.64, 0.74), 0.5)
    O["mol"] = []                                               # six clouds that drift a little against each other
    base = ball("mo", (0, 0, 0), 0.030, grey, 8)
    for k in range(6):
        c = empty("cloud")
        for _ in range(38):
            q = copy(base, (r.uniform(-1.6, 1.6), 0, r.uniform(2.35, 4.1)))
            q.parent = c
        O["mol"].append((c, k * 1.1))
    bpy.data.objects.remove(base)
    O["five"] = [(ball("fi", (0, 0, 0), 0.062, gold, 18), x, z, k) for k, (x, z) in enumerate(((-1.05, 3.3), (-0.45, 3.75), (0.15, 3.2), (0.70, 3.72), (1.10, 3.15)))]
    # ---- the name
    st.set("nome", 5.8, 4.6, (0.52, 0.40, 0.30), (0.40, 0.56, 0.62))
    O["you3"] = Boneco(M, you=True, s=1.45)
    um = [lathe("u0", [(0.001, 0.42), (0.30, 0.38), (0.62, 0.22), (0.84, 0.0), (0.80, 0.0), (0.58, 0.18), (0.001, 0.36)], mat("umb", (0.94, 0.34, 0.28)), seg=8), tube("u1", [(0, 0, 0.42), (0, 0, -1.16)], 0.022, M["dark"])]
    O["umb"] = join("umb", um)
    O["rain"] = [(q, r.uniform(-2.0, 2.0), r.uniform(-1.4, 1.2), r.random()) for q in many(ball("rn", (0, 0, 0), 0.026, wat, 8), 70)]
    for _ in range(9):
        blob("pud", (r.uniform(-1.9, 1.9), r.uniform(-1.5, 0.9), 0.036), (r.uniform(0.14, 0.34), r.uniform(0.10, 0.2), 0.010), wat, 24)
    O["wi3"] = [wisp(gold) for _ in range(7)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "terra":
        sn = 0.5 + 0.5 * S(t * 5.2)
        on = ramp(t, 1.30, 1.75)
        O["you"].set((0.0, 0.15, 0.03), 0.0, look=(0.18 * S(t * 1.4), lerp(-0.1, 0.22, on)), lean=-0.05 * sn * on, squash=1 + 0.035 * sn * on, eyes=1.1 - 1.0 * ramp(t, 1.42, 1.62) + 1.0 * ramp(t, 3.75, 3.92), mouth="smile", brow=on, armL=(0.2, 0.25), armR=(0.2, 0.25))
        for i, (o, x, y, ph) in enumerate(O["dr"]):
            t0 = -0.40 + 0.26 * i
            u = (t - t0) / 0.45
            v = ((t - t0 - 0.45) % 1.3) / 0.45 if t > t0 + 0.45 else -1
            z = lerp(3.9, 0.06, u) if 0 <= u <= 1 else lerp(3.9, 0.06, v) if 0 <= v <= 1 else -9
            put(o, (x, y, z), s=1.5 if z > 0 else 0.0)
            put(O["spot"][i], None, None, max(0.0, 1.0 + 0.8 * ramp(t, t0 + 0.45, t0 + 2.4)) * pop(t, t0 + 0.45, 0.15))
        for i, o in enumerate(O["wi"]):
            x = -1.25 + 0.50 * i
            curl(o, (x, -0.55 + 0.25 * (i % 3), 0.10 + 0.35 * ((t * 0.4 + 0.3 * i) % 1.0)), t, i * 1.7, 1.15)
            o.data.bevel_depth = 0.034 * ramp(t, 1.0 + 0.12 * i, 1.8 + 0.12 * i)
        return {"pts": {}}
    if w == "solo":
        a = t - T_SOIL
        for i, (o, x, z) in enumerate(O["bug"]):
            put(o, (x + 0.05 * S(t * 1.6 + i), -0.10, z + 0.04 * C(t * 1.9 + i)), (0, 0.35 * S(t * 1.2 + 2 * i), 0), 1.45 * pop(a, 0.5 + 0.12 * i, 0.3) * (1 + 0.05 * S(t * 9 + i)))
        for o, j, k in O["geo"]:
            _, x, z = O["bug"][j]
            u = min(1.0, max(0.0, (a - 1.8 - 0.09 * k) / 0.8))
            an = k * 2.4
            d = 0.20 + 0.16 * ((k * 5) % 7) / 7
            put(o, (x + d * C(an) * smooth(u) * 1.5, -0.14, z + d * S(an) * smooth(u)), s=u and pop(a, 1.8 + 0.09 * k, 0.3) * 1.05)
        return {"pts": {"b": (-0.35, -0.4, 2.06), "g": (0.62, -0.4, 1.18)}}
    if w == "gota":
        a = t - T_DROP
        h = t - T_HIT
        if h < 0:
            u = max(0.0, 1 + h / 1.75)
            put(O["fall"], (0, 0.1, lerp(4.2, 1.52, u ** 1.3)), None, 1.0)
            put(O["dome"], s=0.0)
        else:
            put(O["fall"], s=0.0)
            q = smooth(h / 0.35)
            wob = 0.10 * S(h * 14) * math.exp(-2.6 * h)
            put(O["dome"], (0, 0.1, 1.06), None, (lerp(0.42, 1.12, q) - wob * 0.4, lerp(0.42, 1.0, q) - wob * 0.4, lerp(0.95, 0.72, q) + wob))
        n = 0
        for i, (o, an, rr, ph, sz) in enumerate(O["bub"]):
            t0 = T_HIT + 0.35 + 2.4 * ph
            if t < t0:
                put(o, s=0.0)
                continue
            per = 1.3 + 0.7 * ph
            u = ((t - t0) / per) % 1.0
            n += int((t - t0) / per) + 1
            x, y = 0.86 * rr * C(an) * (1 - 0.12 * u), 0.1 + 0.6 * rr * S(an) - 0.15
            top = 0.72 * math.sqrt(max(0.0, 1 - (0.80 * rr) ** 2)) * 0.96
            put(o, (x, y, 1.08 + top * smooth(u)), s=sz * min(1.0, 6 * u) * (1.0 if u < 0.92 else 1 + 6 * (u - 0.92)))
        for i, (o, x, y, ph, sp) in enumerate(O["jet"]):
            if t < T_FIZZ:
                put(o, s=0.0)
                continue
            u = (t * 0.95 / sp + ph) % 1.0
            if t - T_FIZZ < u * sp:
                put(o, s=0.0)
                continue
            z = 1.62 - 0.45 * abs(x) + 1.75 * sp * u - 1.05 * u * u
            put(o, (0.70 * x * (1 + 0.9 * u), y * 0.6 - 0.1, z), s=min(1.0, 8 * u) * (1 - u) ** 0.4)
        for i, o in enumerate(O["wi2"]):
            curl(o, (-0.95 + 0.48 * i, -0.2, 1.95 + 0.30 * ((t * 0.4 + 0.3 * i) % 1.0)), t, i * 1.7, 1.3, 0.17)
            o.data.bevel_depth = 0.036 * ramp(t, T_FIZZ + 1.0 + 0.2 * i, T_FIZZ + 2.0 + 0.2 * i)
        return {"pts": {"a": (0.55, -0.6, 1.20), "g": (0.0, -0.5, 3.1)}, "n": n}
    if w == "nariz":
        a = t - T_NOSE
        sn = 0.5 + 0.5 * S(t * 6)
        Y = O["you2"].set((0, 0.2, -0.45), 0.0, look=(0.10 * S(t * 1.2), 0.10), squash=1 + 0.02 * sn, mouth="smile" if a > 2.2 else "flat", eyes=1.0, gaze=(0.7 * S(t * 1.7), 0.6), brow=0.8, t=t, arrow=False)
        N = Y.at((0, -0.30, 0.13))
        for o, ph in O["mol"]:
            o.location = (0.06 * S(t * 1.1 + ph), -0.35, 0.06 * C(t * 1.3 + ph))
        for o, x, z, k in O["five"]:
            u = smooth((a - 2.4 - 0.35 * k) / 0.9)
            p = V((x + 0.04 * S(t + k), -0.55, z + 0.04 * C(t * 1.2 + k))).lerp(N, u)
            put(o, p, s=pop(a, 0.8 + 0.18 * k, 0.3) * (1 + 0.12 * S(t * 7 + k)) * (1 - smooth((u - 0.90) / 0.10)))
        return {"pts": {"f": (0.15, -0.8, 3.36)}, "n": sum(pop(a, 0.8 + 0.18 * k, 0.3) > 0.3 for k in range(5))}
    if w == "nome":
        a = t - T_NAME
        ask = t > T_ASK
        up = ramp(t, T_ASK - 0.10, T_ASK + 0.25)          # the free arm rises, it does not snap up
        Y = O["you3"].set((0, -0.1, 0.03), 0.18 * S(t * 1.5), armR=(1.45, 0.40), armL=(lerp(0.2, 1.6, up), lerp(0.2, 0.5, up)), look=(0.15 * S(t), 0.12), mouth="laugh" if not ask else "smile", t=t, hop=0.07 * abs(S(t * 4)) * (1 - up), arrow=False)
        h = Y.hand(1, (0, 0, -0.34)).translation
        tip = R(-0.20 + 0.03 * S(t * 2), 3, "Y") @ R(-0.10, 3, "X")          # leans over the head; the fist holds the end of the stick
        c = h + tip @ V((0, 0, 1.05))
        put(O["umb"], c, (tip @ R(t * 0.4, 3, "Z")).to_euler(), 1.02)
        for o, x, y, ph in O["rain"]:
            u = (t * 1.5 + ph) % 1.0
            z = lerp(4.6, 0.05, u)
            rr = ((x - c.x) ** 2 + (y - c.y) ** 2) / 0.92 ** 2            # under the umbrella (or in its cloth)
            und = rr < 1 and z < c.z + 0.12 + 0.44 * math.sqrt(1 - rr)
            put(o, (x, y, z), None, (1, 1, 3.2) if not und else 0.0)
        for i, o in enumerate(O["wi3"]):
            curl(o, (-1.5 + 0.5 * i, -0.75 + 0.2 * (i % 3), 0.08 + 0.35 * ((t * 0.4 + 0.3 * i) % 1.0)), t, i * 1.7, 1.0)
            o.data.bevel_depth = 0.032
        return {"pts": {}}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "terra":
        return ("SNIF, SNIF…", None) if t < 3.4 else ("ELE TEM NOME", None, GOLD, INK)
    if w == "solo":
        return ("DENTRO DA TERRA SECA", None, CREAM, INK, 56)
    if w == "gota":
        return ("CÂMERA LENTA", None) if t < T_HIT + 0.4 else (f"{row['n']} BOLHAS", None, (62, 140, 214), CREAM)
    if w == "nariz":
        return (f"{row['n']} EM 1 TRILHÃO", "E SEU NARIZ PERCEBE", GOLD, INK)
    return ("PETRICOR", "O CHEIRO DE CHUVA NA TERRA", TEAL, CREAM) if t < T_ASK else ("QUEM AÍ AMA?", None, GOLD, INK)


EP = dict(
    end=END, title=("POR QUE A CHUVA", "TEM CHEIRO?"), counter=counter, fstop=3.2,
    shots=[(0, "terra", (0.0, 0, 1.45), 5.2, -5, 9), (T_SOIL, "terra", (0.0, 0, 1.50), 4.7, 4, 9), (T_SOIL, "solo", (0, 0, 1.72), 5.3, -4, 4, "cut"), (T_DROP, "solo", (0, 0, 1.68), 4.7, 4, 4), (T_DROP, "gota", (0, 0, 2.05), 5.2, -4, 8, "cut"), (T_HIT + 0.5, "gota", (0, 0, 1.85), 4.4, 0, 8), (T_NOSE, "gota", (0, 0, 2.05), 5.2, 4, 8),
           (T_NOSE, "nariz", (0, 0, 2.20), 5.4, -4, 3, "cut"), (T_NAME, "nariz", (0, 0, 2.10), 4.9, 4, 3), (T_NAME, "nome", (0, 0, 1.45), 5.1, -5, 8, "cut"), (T_CARD - 0.1, "nome", (0, 0, 1.45), 4.9, 4, 8), (T_CARD + 1.2, "nome", (0, 0, 0.90), 7.8, 4, 8)],
    caps=[(0.0, "PRIMEIRA CHUVA NA TERRA SECA…"), (1.5, "QUE CHEIRO É ESSE?", GOLD, INK), (3.4, "NÃO É O CHEIRO DA ÁGUA"), (T_SOIL, "NO SOLO MORAM BACTÉRIAS", (74, 150, 86), CREAM), (T_SOIL + 1.9, "ELAS FAZEM A GEOSMINA", GOLD, INK), (T_SOIL + 4.0, "E AS PLANTAS DEIXAM ÓLEOS"), (T_DROP, "AÍ CAI UMA GOTA…"), (T_HIT + 0.1, "ELA PRENDE AR EMBAIXO DELA", (62, 140, 214), CREAM), (T_FIZZ, "AS BOLHAS SOBEM E ESTOURAM"), (T_FIZZ + 2.4, "IGUAL REFRIGERANTE!", GOLD, INK), (T_FIZZ + 4.4, "E JOGAM O CHEIRO PRO ALTO"), (T_NOSE, "SEU NARIZ É UM CRAQUE NISSO"), (T_NOSE + 2.4, "SENTE 5 PARTES EM 1 TRILHÃO", GOLD, INK), (T_NAME, "O NOME DESSE CHEIRO É…"), (T_NAME + 1.3, "PETRICOR", TEAL, CREAM), (T_ASK, "ELE TE LEMBRA QUE LUGAR?", GOLD, INK)],
    tags=[(T_SOIL + 0.9, T_DROP, "b", "BACTÉRIA", (74, 150, 86), CREAM, 0, 36), (T_SOIL + 2.4, T_DROP, "g", "GEOSMINA", GOLD, INK, 0, 36), (T_HIT + 0.6, T_FIZZ, "a", "AR PRESO", CREAM, INK, 0, 36)],
    card=(T_CARD, [((74, 150, 86), "O CHEIRO JÁ ESTAVA NA TERRA", "bactérias do solo e óleos de plantas"), ((62, 140, 214), "A GOTA PRENDE AR", "as bolhas estouram e o jogam pro alto"), (GOLD, "NOME: PETRICOR", "seu nariz sente quase nada dele")], "PRÓXIMO: POR QUE O PICA-PAU NÃO SE MACHUCA?"),
    cues=[*[(0.05 + 0.52 * i, "drip.wav", 0.35) for i in range(9)], (1.5, "ding.wav", 0.35), (T_SOIL, "puff.wav", 0.35), (T_SOIL + 0.5, "squeak.wav", 0.35), (T_SOIL + 1.9, "sparkle.wav", 0.4), (T_DROP, "slide-down.wav", 0.35), (T_HIT, "splash.wav", 0.6), (T_HIT + 0.6, "boing.wav", 0.25), *[(T_FIZZ + 0.35 * i, "clink.wav", 0.14) for i in range(14)], (T_FIZZ + 2.4, "ding.wav", 0.4), (T_FIZZ + 4.4, "zip-up.wav", 0.3), (T_NOSE, "puff.wav", 0.3), *[(T_NOSE + 0.8 + 0.18 * i, "clink.wav", 0.35) for i in range(5)], (T_NOSE + 2.4, "zip-up.wav", 0.35), (T_NAME, "rain_short.wav", 0.35), (T_NAME + 1.3, "ding.wav", 0.5), (T_ASK, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP100: "Seu carregador vence a Apollo 11?" (1 tick against 48). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_RACE, T_WIN, T_MEM, T_PHONE, T_MOON, T_LAND, T_JOB, T_ASK, T_CARD = 4.8, 9.6, 13.2, 16.6, 21.0, 25.0, 28.6, 32.6, 36.8


def charger(M, name, face=False):
    """A phone charger with a short cable; about 0.8 tall."""
    wh, me = mat("chw", (0.95, 0.95, 0.94), 0.3), mat("chm", (0.72, 0.74, 0.78), 0.25)
    q = [box("c0", (0, 0, 0.42), (0.62, 0.44, 0.66), wh, 0.09), box("c1", (0, 0, 0.10), (0.40, 0.30, 0.04), wh, 0.01), *[cyl("c2", (x, 0, 0.78 + 0.02), 0.035, 0.12, me, 14) for x in (-0.13, 0.13)], box("c3", (0, -0.222, 0.20), (0.18, 0.02, 0.055), M["dark"], 0.01)]
    if face:
        q += [blob("c4", (x, -0.225, 0.50), (0.032, 0.014, 0.046), M["eye"], 14) for x in (-0.12, 0.12)] + [tube("c5", [(0.075 * math.cos(a), -0.226, 0.39 + 0.04 * math.sin(a)) for a in [PI + PI * i / 8 for i in range(9)]], 0.011, M["eye"])]
    return join(name, q)


def brainbox(M, name, face=False):
    """The Moon ship's computer: a flat metal box with a panel of keys and digits."""
    me, dk, gl = mat("bbm", (0.62, 0.62, 0.58), 0.35), mat("bbd", (0.22, 0.24, 0.26), 0.4), mat("bbg", (0.46, 0.96, 0.52), 0.3, emit=(0.2, 0.9, 0.3), strength=0.6)
    q = [box("b0", (0, 0, 0.42), (0.80, 0.44, 0.78), me, 0.05), box("b1", (0.0, -0.225, 0.63), (0.62, 0.02, 0.24), dk, 0.01)]
    q += [box("b2", (-0.22 + 0.11 * i, -0.238, 0.63), (0.055, 0.01, 0.12), gl, 0.0) for i in range(5)]
    q += [box("b3", (-0.24 + 0.16 * i, -0.232, 0.36 - 0.13 * j), (0.11, 0.03, 0.085), dk, 0.01) for i in range(4) for j in range(2)]
    q += [box("b4", (sx * 0.36, -0.224, z), (0.03, 0.02, 0.03), dk, 0.0) for sx in (-1, 1) for z in (0.10, 0.74)]
    return join(name, q)


def lander(M, name):
    """The little ship that landed; z 0 is under its feet, about 1.9 tall."""
    foil, gr, dk = mat("foil", (0.92, 0.66, 0.24), 0.3), mat("lgr", (0.74, 0.75, 0.76), 0.4), mat("ldk", (0.24, 0.26, 0.30), 0.4)
    q = [lathe("l0", [(0.0, 0.52), (0.62, 0.52), (0.66, 0.58), (0.66, 0.92), (0.60, 0.98), (0.0, 0.98)], foil, seg=8), lathe("l1", [(0.10, 0.52), (0.24, 0.26), (0.21, 0.26), (0.08, 0.50)], dk, seg=28)]
    q += [blob("l2", (0, 0, 1.32), (0.46, 0.40, 0.36), gr, 9), box("l3", (0, -0.24, 1.18), (0.42, 0.34, 0.36), gr, 0.05), cyl("l4", (0, 0.05, 1.68), 0.12, 0.12, dk, 20)]
    q += [prism("l5", [(-0.09, 0.05), (0.09, 0.05), (0.02, -0.10)], 0.02, dk, (sx * 0.23, -0.36, 1.46), bevel=0.002, rot=(0.35, 0, sx * 0.25)) for sx in (-1, 1)]
    q += [box("l6", (0, -0.42, 1.12), (0.20, 0.02, 0.22), dk, 0.01), tube("l7", bez([(0.34, 0.1, 1.5), (0.50, 0.1, 1.66), (0.56, 0.1, 1.80)], 6), 0.012, dk), lathe("l8", [(0.0, 0.0), (0.12, 0.05), (0.13, 0.06), (0.0, 0.02)], gr, (0.56, 0.1, 1.80), 24)]
    for k in range(4):
        a = PI / 4 + k * PI / 2
        c, s_ = math.cos(a), math.sin(a)
        q += [tube("l9", [(0.60 * c, 0.60 * s_, 0.90), (1.02 * c, 1.02 * s_, 0.06)], 0.030, foil), tube("l9", [(0.58 * c, 0.58 * s_, 0.58), (0.92 * c, 0.92 * s_, 0.28)], 0.018, gr), lathe("la", [(0.0, 0.0), (0.12, 0.0), (0.15, 0.05), (0.0, 0.04)], foil, (1.02 * c, 1.02 * s_, 0.0), 20)]
    return join(name, q)


def phone(M, name):
    q = [box("p0", (0, 0, 0.62), (0.62, 0.08, 1.22), M["dark"], 0.06), box("p1", (0, -0.045, 0.62), (0.54, 0.012, 1.10), mat("scr", (0.42, 0.74, 0.86), 0.3, emit=(0.2, 0.5, 0.7), strength=0.3), 0.0)]
    q += [box("p2", (-0.16 + 0.16 * i, -0.056, 0.92 - 0.17 * j), (0.11, 0.012, 0.11), mat("app%d" % ((i + 2 * j) % 4), ((0.96, 0.46, 0.34), (0.98, 0.78, 0.28), (0.44, 0.76, 0.46), (0.94, 0.92, 0.86))[(i + 2 * j) % 4], 0.4), 0.01) for i in range(3) for j in range(4)]
    return join(name, q)


def build(st):
    M = st.M
    O = {}
    r = random.Random(6)
    # ---- a see-saw
    st.set("balanca", 5.8, 4.6, (0.72, 0.56, 0.44), (0.42, 0.54, 0.70))
    prism("fu", [(-0.34, 0.0), (0.34, 0.0), (0.0, 0.62)], 0.5, mat("fu", (0.86, 0.36, 0.28), 0.4), (0, 0.1, 0.03), bevel=0.03)
    O["pl"] = box("pl", (0, 0, 0), (3.0, 0.62, 0.09), mat("plank", (0.84, 0.62, 0.38), 0.5), 0.03)
    O["c1"] = charger(M, "c1", True)
    O["l1"] = lander(M, "l1")
    O["you"] = Boneco(M, you=True, s=1.05)
    # ---- the race: one step against forty-eight
    st.set("corrida", 5.8, 4.6, (0.72, 0.56, 0.44), (0.30, 0.40, 0.58))
    lane, lit = mat("lane", (0.88, 0.86, 0.80), 0.5), mat("rung", (0.50, 0.48, 0.46), 0.5)
    for x in (-0.72, 0.72):
        box("la", (x, 0.35, 1.83), (0.94, 0.06, 3.65), lane, 0.03)
        for k in range(49):
            box("rn", (x - 0.36, 0.31, 0.44 + 3.0 * k / 48), (0.20 if k % 4 else 0.30, 0.03, 0.014), lit, 0.0)
    O["fin"] = [box("fl", (0.72 - 0.42 + 0.12 * i, 0.30, 3.50 + 0.06 * (j - 0.5)), (0.12, 0.03, 0.06), M["dark"] if (i + j) % 2 else M["white"], 0.0) for i in range(8) for j in range(2)]
    O["b2"] = brainbox(M, "b2")
    O["c2"] = charger(M, "c2", True)
    O["trl"] = [box("tr", (0, 0, 0), (0.05, 0.02, 0.34), mat("trl", (1.0, 0.80, 0.30), 0.4, emit=(1.0, 0.7, 0.2), strength=0.4), 0.0) for _ in range(5)]
    # ---- memory as sheets of paper
    st.set("memoria", 5.8, 4.6, (0.72, 0.56, 0.44), (0.86, 0.64, 0.46))
    O["b3"] = brainbox(M, "b3")
    pap, ln = M["white"], mat("line", (0.56, 0.60, 0.66), 0.6)
    O["pg"] = [join("pg", [box("p0", (0, 0, 0), (0.62, 0.02, 0.86), pap, 0.0)] + [box("p1", (-0.03 * (k % 3 == 2), -0.013, 0.34 - 0.075 * k), (0.50 - 0.12 * (k % 3 == 2), 0.004, 0.022), ln, 0.0) for k in range(10)]) for _ in range(2)]
    O["ph"] = phone(M, "ph")
    s0 = box("st", (0, 0, 0), (0.92, 0.70, 0.055), pap, 0.006)
    O["stk"] = [s0 if k == 0 else copy(s0) for k in range(120)]
    O["jit"] = [(r.uniform(-0.05, 0.05), r.uniform(-0.04, 0.04), r.uniform(-0.12, 0.12)) for _ in range(120)]
    # ---- the Moon
    st.set("lua", 6.4, 4.8, (0.10, 0.11, 0.16), (0.04, 0.05, 0.12), dark=True)
    moon = mat("moon", (0.66, 0.65, 0.62), 0.9)
    q = [box("m0", (0, 0.2, 0.32), (5.6, 3.6, 0.62), moon, 0.06)]
    _ = q
    for k in range(13):
        x, y, s = r.uniform(-1.9, 1.9), r.uniform(-1.3, 1.5), r.uniform(0.10, 0.30)
        ring("cr", (x, y, 0.635), s, 0.24 * s, moon, (0, 0, 0), 28)
    starm = mat("starm", (1, 1, 1), 0.5, emit=(1.0, 0.96, 0.88), strength=2.2, clay=0)
    s1 = ball("s", (0, 0, 0), 0.016, starm, 8)
    for k in range(60):
        o = s1 if k == 0 else copy(s1)
        o.location = (r.uniform(-2.8, 2.8), 2.2, r.uniform(1.2, 5.0))
    O["ear"] = join("ear", [ball("e0", (0, 0, 0), 0.34, mat("sea", (0.16, 0.42, 0.66), 0.35), 40), *[blob("e1", (0.27 * math.cos(a) * math.cos(b), -0.30 * math.cos(b) + 0.05 * abs(math.cos(a)), 0.28 * math.sin(b) + 0.05 * math.sin(3 * a)), (0.13, 0.06, 0.09), mat("land", (0.38, 0.58, 0.26)), 18) for a, b in ((0.6, 0.5), (2.2, 0.1), (1.0, -0.6), (2.6, 0.8))]])
    O["l2"] = lander(M, "l2")
    O["jet"] = lathe("jet", [(0.0, 0.0), (0.12, -0.06), (0.14, -0.22), (0.0, -0.72)], mat("jet", (1.0, 0.74, 0.30), 0.4, emit=(1.0, 0.55, 0.12), strength=2.6, clay=0), seg=24)
    O["dust"] = [(ball("du", (0, 0, 0), 0.10, moon, 12), 2 * PI * k / 26 + r.uniform(-0.1, 0.1), r.uniform(0.6, 1.2)) for k in range(26)]
    # ---- each its own job
    st.set("tarefa", 5.8, 4.6, (0.72, 0.56, 0.44), (0.36, 0.58, 0.56))
    O["b4"] = brainbox(M, "b4")
    O["c4"] = charger(M, "c4", True)
    O["med"] = join("med", [cyl("d0", (0, 0, 0), 0.20, 0.05, mat("gold", (0.98, 0.76, 0.24), 0.25), 36, (PI / 2, 0, 0)), *[prism("d1", [(q * 0.05 - 0.05, 0.14), (q * 0.05 + 0.05, 0.14), (q * 0.16 + 0.05, 0.48), (q * 0.16 - 0.05, 0.48)], 0.02, M["accent"], (0, 0.02, 0)) for q in (-1, 1)], text("1", (0, -0.03, 0), 0.26, M["eye"])])
    for c in O["med"].children:
        if c.type == "FONT":
            c.rotation_euler = (PI / 2, 0, 0)
    O["bat"] = join("bat", [box("t0", (0, 0, 0), (0.66, 0.10, 0.34), M["white"], 0.04), box("t1", (0.37, 0, 0), (0.07, 0.08, 0.14), M["white"], 0.01)])
    O["bar"] = [box("br", (-0.21 + 0.14 * k, -0.055, 0), (0.10, 0.03, 0.24), mat("bar", (0.34, 0.76, 0.44), 0.4), 0.01) for k in range(4)]
    # ---- the end
    st.set("fim", 5.8, 4.6, (0.72, 0.56, 0.44), (0.42, 0.54, 0.70))
    O["you3"] = Boneco(M, you=True, s=1.75)
    O["p5"] = phone(M, "p5")
    O["l5"] = lander(M, "l5")
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "balanca":
        a = 0.13 * S(t * 1.9)
        put(O["pl"], (0, 0.1, 0.70), (0, a, 0))
        Mp = T((0, 0.1, 0.745)) @ R(a, 4, "Y")
        put(O["c1"], tuple(Mp @ V((-1.02, 0, -0.077))), (0, a, 0), 0.98)
        put(O["l1"], tuple(Mp @ V((0.86, 0, 0.0))), (0, a, -0.25), 0.62)
        O["you"].set((0.0, -0.95, 0.03), 0.0, armL=(1.35, 0.85), armR=(1.35, 0.85), look=(0.6 * S(t * 1.9 + 0.5), 0.25), mouth="o", brow=1.0, t=t)
        return {"pts": {"c": tuple(Mp @ V((-1.02, -0.4, 1.12))), "l": tuple(Mp @ V((0.86, -0.4, 1.36)))}}
    if w == "corrida":
        a = t - T_RACE
        # one second of film is one tick of the old computer
        go = max(0.0, a - 1.2)
        n1 = min(4, int(go + 1e-6) + (1 if go > 0 else 0)) if go > 0 else 0
        f1 = smooth((go - math.floor(go)) / 0.18) if go > 0 else 0.0
        s1 = (min(4, math.floor(go)) + (f1 if go < 4 else 0)) if go > 0 else 0.0
        k2 = min(1.0, go / 1.0)
        z1, z2 = 0.44 + 3.0 * s1 / 48, 0.44 + 3.0 * k2
        put(O["b2"], (-0.62, 0.0, z1 - 0.38), (0, 0.05 * S(t * 9) * (go > 0), 0), 0.80)
        done = go > 1.0
        put(O["c2"], (0.84, 0.0, z2 - 0.38 + (0.08 * abs(S(t * 6)) if done else 0.0)), (0, 0.06 * S(t * 22) * (0 < go < 1), 0), 0.95)
        for i, o in enumerate(O["trl"]):
            put(o, (0.62 + 0.11 * i, 0.05, z2 - 0.62 - 0.14 * (i % 2)), s=1.0 if 0.05 < go < 1.0 else 0.0)
        return {"pts": {"b": (-0.62, -0.4, z1 + 0.52), "c": (0.84, -0.4, z2 + 0.66 if not done else z2 - 0.52)}, "n1": max(0, math.ceil(min(4.0, s1) - 1e-6)), "n2": int(round(48 * k2)), "go": go}
    if w == "memoria":
        a = t - T_MEM
        b = t - T_PHONE
        k = 1 - smooth((b - 0.0) / 0.4)
        put(O["b3"], (-0.70, 0.0, -0.004), None, 1.15 * k)
        for i, o in enumerate(O["pg"]):
            u = pop(a, 0.6 + 0.35 * i, 0.35)
            put(o, (0.42 + 0.66 * i, -0.05 - 0.1 * i, 0.62 + 0.03 * S(t * 2 + i)), (0, 0.06 * S(t * 1.6 + i), 0), 0.98 * u * k)
        put(O["ph"], (-0.82, -0.25, 0.03), (0, 0, 0.25), 1.15 * pop(b, 0.2, 0.4))
        n = max(0.0, (b - 0.7) * 46)
        for i, o in enumerate(O["stk"]):
            x, y, rz = O["jit"][i]
            f = smooth((n - i) / 5.0)
            put(o, (0.52 + x, 0.10 + y, 0.06 + 0.058 * i + 0.6 * (1 - f)), (0, 0, rz), 1.0 if n > i else 0.0)
        return {"pts": {}, "a": a, "b": b}
    if w == "lua":
        a = t - T_MOON
        d = smooth(min(1.0, a / (T_LAND - T_MOON)))
        z = 0.65 + 1.15 * (1 - d) ** 1.5
        hit = t - T_LAND
        if hit > 0:
            z = 0.65 - 0.03 * math.exp(-6 * hit) * S(hit * 20)
        put(O["l2"], (0.05 + 0.25 * (1 - d) * S(t * 1.4), 0.1, z), (0, 0.05 * (1 - d) * S(t * 2.1), -0.3), 0.98)
        put(O["ear"], (-1.05, 1.9, 2.95), (0.3, 0, t * 0.1), 1.0)
        fl = (0.85 + 0.25 * S(t * 37)) if hit < 0 else 0.0
        put(O["jet"], (0.05 + 0.25 * (1 - d) * S(t * 1.4), 0.1, z + 0.28), None, (1.0, 1.0, fl) if fl > 0.02 else 0.0)
        for i, (o, an, sp) in enumerate(O["dust"]):
            near = smooth((0.9 - (z - 0.65)) / 0.8)
            if hit < 0:
                u = (t * 1.3 * sp + i / 26) % 1.0
                s = near * (1 - u) * (0.4 + u)
            else:
                u = min(1.0, (T_LAND * 1.3 * sp + i / 26) % 1.0 + hit * 0.7)
                s = (1 - u) * (0.4 + u)
            put(o, (0.05 + (0.35 + 1.5 * u) * C(an), 0.1 + (0.25 + 0.9 * u) * S(an), 0.72 + 0.35 * S(PI * u)), s=1.2 * s)
        return {"pts": {}, "hit": hit}
    if w == "tarefa":
        a = t - T_JOB
        hop = 0.06 * abs(S(t * 5))
        put(O["b4"], (-0.74, 0, 0.03 + hop * (a > 1.0)), None, 1.30 * pop(a, 0.0, 0.35))
        put(O["med"], (-0.74, -0.40, 1.62 + 0.03 * S(t * 3)), (0, 0.12 * S(t * 2.6), 0), 1.25 * pop(a, 0.7, 0.35))
        k = pop(a, 1.6, 0.35)
        put(O["c4"], (0.76, 0, -0.02), (0, 0.04 * S(t * 3), 0), 1.35 * k)
        put(O["bat"], (0.76, -0.2, 1.62), None, 1.15 * pop(a, 2.0, 0.3))
        n = int((a - 2.2) * 3) % 5 if a > 2.2 else 0
        for i, o in enumerate(O["bar"]):
            put(o, (0.76 + (-0.21 + 0.14 * i) * 1.15, -0.2 - 0.065, 1.62), None, 1.15 if i < n else 0.0)
        return {"pts": {"b": (-0.74, -0.5, 0.30), "c": (0.76, -0.5, 0.30)}, "a": a}
    if w == "fim":
        a = t - T_ASK
        Y = O["you3"].set((-0.18, 0.0, 0.03), 0.0, armL=(1.55, 0.05), armR=(0.3, 0.2) if a < 2.0 else (2.6, 0.5 + 0.15 * S(t * 7)), look=(0.25, -0.12) if a < 1.8 else (0.0, 0.05), mouth="smile" if a < 1.8 else "laugh", t=t)
        h = Y.hand(1 if False else 0, (0, 0, -0.36)).translation
        put(O["p5"], (h.x - 0.02, h.y - 0.10, h.z - 0.32), (0, 0, 0.0), 0.66)
        put(O["l5"], (1.02, 0.5, 0.03), (0, 0, -0.3), 0.62)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "balanca":
        return ("QUEM É MAIS RÁPIDO?", None, GOLD, INK, 58)
    if w == "corrida":
        if row["go"] <= 0:
            return ("PREPARAR…", None)
        return (f"{row['n1']}  X  {row['n2']}", "TIQUES DO RELÓGIO" if row["go"] < 1.0 else "O CARREGADOR JÁ CHEGOU", CREAM if row["go"] < 1.0 else GOLD, INK)
    if w == "memoria":
        return ("4 KB = 2 PÁGINAS", "MEMÓRIA DE TRABALHO, CERCA DE", CREAM, INK, 60) if row["b"] < 0.6 else ("2 MILHÕES DE VEZES", "MAIS MEMÓRIA, OU ATÉ 3", GOLD, INK, 60)
    if w == "lua":
        return ("DESCENDO…", "ANO: 1969", CREAM, INK) if row["hit"] < 0 else ("POUSOU!", "ANO: 1969", TEAL, CREAM)
    if w == "tarefa":
        return ("FEITO PRA UMA COISA SÓ", None, CREAM, INK, 50)
    return ("E O SEU CELULAR?", None, GOLD, INK, 60)


EP = dict(
    end=END, title=("SEU CARREGADOR", "VENCE A APOLLO 11?"), counter=counter, fstop=3.2,
    shots=[(0, "balanca", (0, 0, 1.30), 5.0, -4, 6), (T_RACE, "balanca", (0, 0, 1.30), 4.7, 4, 6), (T_RACE, "corrida", (0, 0, 2.20), 6.5, -3, 3, "cut"), (T_WIN, "corrida", (0, 0, 2.20), 6.4, 0, 3), (T_MEM, "corrida", (0, 0, 2.20), 6.3, 3, 3), (T_MEM, "memoria", (0.05, 0, 1.20), 4.8, -4, 6, "cut"), (T_PHONE + 0.8, "memoria", (0.05, 0, 1.02), 5.0, 0, 6), (T_PHONE + 2.4, "memoria", (0.05, 0, 3.2), 6.2, 2, 2), (T_MOON, "memoria", (0.05, 0, 5.4), 5.6, 4, 0),
           (T_MOON, "lua", (0, 0, 2.05), 5.6, -4, 5, "cut"), (T_JOB, "lua", (0.0, 0, 1.75), 4.7, 4, 5), (T_JOB, "tarefa", (0, 0, 1.25), 4.8, -4, 5, "cut"), (T_ASK, "tarefa", (0, 0, 1.25), 4.6, 4, 5), (T_ASK, "fim", (0.05, 0, 1.55), 5.0, -4, 5, "cut"), (T_CARD - 0.1, "fim", (0.05, 0, 1.55), 4.8, 3, 5), (T_CARD + 1.2, "fim", (0.05, 0, 1.0), 7.6, 3, 5)],
    caps=[(0.0, "CARREGADOR X NAVE DA LUA"), (2.2, "QUAL PENSA MAIS RÁPIDO?", GOLD, INK), (T_RACE, "CADA DEGRAU É UM TIQUE"), (T_RACE + 1.2, "VALENDO!"), (T_RACE + 2.4, "O CHIP DO CARREGADOR: 48", GOLD, INK), (T_WIN, "O COMPUTADOR DA LUA: 1"), (T_WIN + 1.8, "NO MESMO TEMPO!", RED, CREAM), (T_MEM, "E A MEMÓRIA DELE?"), (T_MEM + 1.2, "2 PÁGINAS DE TEXTO"), (T_PHONE, "A DO SEU CELULAR…"), (T_PHONE + 2.0, "…NEM CABE NA TELA", GOLD, INK), (T_MOON, "MAS OLHE O QUE ELE FEZ"), (T_LAND, "LEVOU GENTE ATÉ A LUA", TEAL, CREAM), (T_JOB, "ELE SÓ TINHA UMA TAREFA"), (T_JOB + 1.6, "O CARREGADOR TAMBÉM", GOLD, INK), (T_ASK, "O CELULAR FAZ DE TUDO…"), (T_ASK + 1.9, "E VOCÊ USA PRA QUÊ?", GOLD, INK)],
    tags=[(0.3, T_RACE, "c", "CARREGADOR", CREAM, INK, 0, 36), (0.6, T_RACE, "l", "NAVE", CREAM, INK, 0, 36), (T_RACE + 0.3, T_MEM, "b", "LUA, 1969", CREAM, INK, 0, 34), (T_RACE + 0.5, T_MEM, "c", "CARREGADOR", GOLD, INK, 0, 34), (T_JOB + 0.8, T_ASK, "b", "POUSAR", TEAL, CREAM, 0, 38), (T_JOB + 2.0, T_ASK, "c", "CARREGAR", GOLD, INK, 0, 38)],
    card=(T_CARD, [(GOLD, "48 TIQUES CONTRA 1", "o chip do carregador ganha a corrida"), (RED, "SÓ 2 PÁGINAS DE MEMÓRIA", "cerca de 4 KB pra trabalhar"), (TEAL, "E MESMO ASSIM POUSOU", "ele era feito só pra isso")], "PRÓXIMO: POR QUE O PINGUIM NÃO CONGELA O PÉ?"),
    cues=[(0.1, "puff.wav", 0.25), (0.8, "squeak.wav", 0.3), (2.2, "ding.wav", 0.35), (T_RACE + 0.6, "clink.wav", 0.35), (T_RACE + 1.2, "power-up.wav", 0.45), *[(T_RACE + 1.2 + i, "clonk.wav", 0.4) for i in range(4)], (T_RACE + 2.2, "ding.wav", 0.5), (T_WIN + 1.8, "boing.wav", 0.35), (T_MEM + 0.6, "puff.wav", 0.35), (T_MEM + 0.95, "puff.wav", 0.35), (T_PHONE + 0.3, "boing.wav", 0.35), *[(T_PHONE + 0.8 + 0.16 * i, "clink.wav", 0.14) for i in range(16)], (T_MOON, "wind_mighty.wav", 0.12), (T_LAND, "clonk_big.wav", 0.5), (T_LAND + 0.4, "sparkle.wav", 0.45), (T_JOB + 0.7, "ding.wav", 0.4), (T_JOB + 1.7, "boing.wav", 0.35), *[(T_JOB + 2.5 + 0.33 * i, "clink.wav", 0.25) for i in range(4)], (T_ASK, "puff.wav", 0.3), (T_ASK + 1.9, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

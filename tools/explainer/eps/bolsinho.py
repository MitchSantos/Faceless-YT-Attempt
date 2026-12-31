"""CuboLab EP117: "Pra que serve esse bolsinho?" (a pocket watch). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from gps import Clock  # noqa: E402

END = 42.0
T_GUESS, T_WATCH, T_IN, T_OLD, T_YEAR, T_WRIST, T_STAY, T_YOU, T_CARD = 3.8, 8.4, 11.6, 15.0, 18.2, 23.0, 27.4, 31.2, 36.8
PX, PZ = -0.62, 1.72                                            # the little pocket: middle and top edge


def build(st):
    M = st.M
    O = {}
    dn, dn2, sti, cop = mat("denim", (0.16, 0.30, 0.54), 0.9), mat("denim2", (0.12, 0.23, 0.44), 0.9), mat("stitch", (0.96, 0.66, 0.24), 0.6), mat("copper", (0.80, 0.46, 0.26), 0.3)
    gold = mat("goldw", (0.96, 0.72, 0.22), 0.25)
    # ---- a very big pair of jeans
    st.set("calca", 6.0, 4.8, (0.72, 0.60, 0.48), (0.94, 0.80, 0.58))
    prism("j0", [(-1.32, 2.36), (-1.56, 1.40), (-1.62, 0.03), (-0.16, 0.03), (0.0, 0.92), (0.16, 0.03), (1.62, 0.03), (1.56, 1.40), (1.32, 2.36)][::-1], 0.50, dn, (0, 0.15, 0), 0.06)
    box("j1", (0, 0.15, 2.46), (2.72, 0.56, 0.30), dn, 0.05)
    for x in (-1.0, -0.36, 0.40, 1.0):
        box("j2", (x, -0.155, 2.46), (0.11, 0.05, 0.38), dn2, 0.015)
    cyl("j3", (0.0, -0.17, 2.46), 0.095, 0.06, cop, 28, (PI / 2, 0, 0))
    zs = -0.108
    for x0 in (0.0,):
        tube("j4", bez([(x0 + 0.16, zs, 2.28), (x0 + 0.17, zs, 1.50), (x0 + 0.12, zs, 1.12), (x0 + 0.0, zs, 1.02)], 16), 0.012, sti)
        tube("j4", [(0.0, zs, 2.28), (0.0, zs, 0.96)], 0.012, sti)
    for z in (2.345, 2.575):
        tube("j5", [(-1.33, -0.142, z), (1.33, -0.142, z)], 0.010, sti)
    for sx in (-1, 1):                                          # the big pockets
        cu = bez([(sx * 0.36, zs, 2.30), (sx * 0.40, zs, 1.70), (sx * 0.80, zs, 1.32), (sx * 1.52, zs, 1.36)], 20)
        in_ = [(p[0], p[2]) for p in cu] + [(sx * 1.36, 2.30)]
        prism("j6", in_ if sx > 0 else in_[::-1], 0.02, dn2, (0, -0.105, 0), 0.0)
        tube("j7", [(p[0], -0.122, p[2]) for p in cu], 0.013, sti)
        tube("j7", [(p[0] - sx * 0.05, -0.108, p[2] - 0.05) for p in cu], 0.011, sti)
        for p in (cu[0], cu[-1]):
            cyl("j8", (p[0] + sx * 0.03, -0.125, p[2] - (0.02 if p is cu[0] else 0.0)), 0.036, 0.04, cop, 18, (PI / 2, 0, 0))
        tube("j9", [(sx * 1.50, -0.09, 1.30), (sx * 1.54, -0.09, 0.05)], 0.011, sti)
    # the little one, open at the top
    w, h = 0.56, 0.50
    box("s0", (PX, -0.285, PZ - h / 2), (w, 0.045, h), dn, 0.015)
    for sx in (-1, 1):
        box("s1", (PX + sx * (w / 2 - 0.02), -0.20, PZ - h / 2), (0.04, 0.18, h), dn, 0.01)
        cyl("s2", (PX + sx * (w / 2 - 0.045), -0.315, PZ - 0.05), 0.030, 0.03, cop, 18, (PI / 2, 0, 0))
    box("s3", (PX, -0.20, PZ - h + 0.02), (w, 0.18, 0.04), dn, 0.01)
    for d in (0.05, 0.095):
        tube("s4", [(PX - w / 2 + d, -0.312, PZ - 0.10), (PX - w / 2 + d, -0.312, PZ - h + d), (PX + w / 2 - d, -0.312, PZ - h + d), (PX + w / 2 - d, -0.312, PZ - 0.10)], 0.008, sti)
    tube("s5", [(PX - w / 2 + 0.03, -0.312, PZ - 0.035), (PX + w / 2 - 0.03, -0.312, PZ - 0.035)], 0.008, sti)
    O["you"] = Boneco(M, you=True, s=0.95)
    O["tiny"] = Boneco(M, you=True, s=0.80)
    for q in O["tiny"].leg:                              # inside the pocket nobody sees them
        for c in q.children:
            c.scale = (0, 0, 0)
    O["ar"] = join("ar", [tube("a0", bez([(0.95, 0, 0.42), (0.70, 0, 0.62), (0.40, 0, 0.42), (0.20, 0, 0.16)], 16), 0.036, mat("arrr", (0.94, 0.30, 0.24), 0.35)), prism("a1", [(-0.12, 0.0), (0.12, 0.0), (0.0, 0.22)], 0.07, mat("arrr", (0.94, 0.30, 0.24), 0.35), (0.21, 0, 0.18), 0.01, (0, -2.55, 0))])
    O["gu"] = [cyl("g0", (0, 0, 0), 0.17, 0.045, mat("coing", (0.96, 0.78, 0.30), 0.3), 36, (PI / 2, 0, 0)),
               join("gum", [box("g1", (0, 0, 0), (0.17, 0.05, 0.40), mat("gumw", (0.98, 0.52, 0.66)), 0.01), box("g2", (0, 0, -0.06), (0.175, 0.055, 0.20), M["white"], 0.005)]),
               join("key", [ring("g3", (0, 0, 0.12), 0.085, 0.026, M["white"], (PI / 2, 0, 0), 24), box("g4", (0, 0, -0.10), (0.045, 0.035, 0.30), M["white"], 0.006), box("g5", (0.05, 0, -0.20), (0.08, 0.041, 0.035), M["white"], 0.004), box("g5", (0.045, 0, -0.13), (0.06, 0.041, 0.03), M["white"], 0.004)])]

    def pocketwatch(r):
        c = Clock(M, r, gold)
        for o in (ring("pw", (0, r * 1.36, 0.03), r * 0.20, r * 0.055, gold, seg=24), cyl("pw", (0, r * 1.10, 0.03), r * 0.09, r * 0.18, gold, 16, (PI / 2, 0, 0))):
            o.parent = c.root
        return c
    O["pw"] = pocketwatch(0.215)
    O["ch"] = [ring("ch", (0, 0, 0), 0.042, 0.013, gold, seg=16) for _ in range(26)]
    # ---- a worker of the 19th century
    st.set("obra", 5.8, 4.6, (0.70, 0.52, 0.36), (0.86, 0.62, 0.40))
    wd = mat("plank", (0.50, 0.32, 0.20), 0.85)
    for k in range(4):
        box("o0", (-1.95 + 0.13 * k, 1.5, 1.3 + 0.03 * (k % 2)), (0.12, 0.14, 2.6), wd, 0.02)
        box("o0", (1.95 - 0.13 * k, 1.5, 1.3 + 0.03 * (k % 2)), (0.12, 0.14, 2.6), wd, 0.02)
    box("o1", (0, 1.5, 2.72), (4.4, 0.20, 0.24), wd, 0.03)
    prism("o2", [(-1.4, 0.0), (-1.4, 2.0), (-0.8, 2.55), (0.8, 2.55), (1.4, 2.0), (1.4, 0.0)][::-1], 0.05, mat("cave", (0.20, 0.13, 0.12), 0.95), (0, 1.80, 0.03), 0.0)
    for (x, y) in ((-1.05, 0.95), (1.12, 0.85)):
        lathe("ba", [(0.0, 0.0), (0.25, 0.0), (0.31, 0.32), (0.25, 0.66), (0.0, 0.66)], wd, (x, y, 0.03), 28)
        for z in (0.16, 0.56):
            ring("bh", (x, y, z), 0.285, 0.016, M["dark"], seg=32)
    O["wk"] = Boneco(M, mat("shirtw", (0.90, 0.84, 0.70)), 1, 0, dn, s=1.75)
    hat = lathe("hat", [(0.0, 0.26), (0.17, 0.26), (0.21, 0.20), (0.23, 0.03), (0.42, 0.02), (0.46, 0.05), (0.45, 0.0), (0.0, 0.0)], mat("hatm", (0.42, 0.26, 0.16), 0.9), seg=40)
    hat.parent = O["wk"].head
    hat.location = (0, 0.01, 0.420)
    ve = box("vest", (0, 0.0, 0.20), (0.385, 0.245, 0.30), mat("vest", (0.40, 0.24, 0.20), 0.9), 0.05)
    ve.parent = O["wk"].body
    mu = tube("mus", [(-0.12, -0.215, 0.105), (-0.05, -0.225, 0.130), (0.0, -0.225, 0.118), (0.05, -0.225, 0.130), (0.12, -0.215, 0.105)], 0.026, M["hair"][0], taper=[0.4, 1, 0.9, 1, 0.4])
    mu.parent = O["wk"].head
    lg = O["wk"].leg[1]                                          # the little pocket on his jeans, where the chain ends
    for o in (box("pk", (0, -0.088, -0.080), (0.092, 0.016, 0.100), dn2, 0.005), box("pk", (0, -0.0975, -0.046), (0.080, 0.004, 0.006), sti, 0.0), cyl("pk", (-0.036, -0.098, -0.040), 0.007, 0.010, cop, 14, (PI / 2, 0, 0)), cyl("pk", (0.036, -0.098, -0.040), 0.007, 0.010, cop, 14, (PI / 2, 0, 0))):
        o.parent = lg
    O["pw2"] = pocketwatch(0.26)
    O["ch2"] = [ring("ch", (0, 0, 0), 0.040, 0.012, gold, seg=16) for _ in range(22)]
    # ---- the watch moves to the wrist
    st.set("pulso", 5.8, 4.4, (0.74, 0.64, 0.54), (0.30, 0.50, 0.56))
    sk = M["skin"][1]
    O["arm"] = join("arm", [box("m0", (-1.30, 0, 0), (1.9, 0.62, 0.70), M["accent"], 0.16), box("m1", (-0.05, 0, 0), (1.2, 0.46, 0.52), sk, 0.14), box("m2", (0.92, -0.02, 0.0), (0.86, 0.56, 0.66), sk, 0.18), *[box("m3", (1.24, -0.30, 0.22 - 0.148 * k), (0.42, 0.20, 0.135), sk, 0.05) for k in range(4)]])
    O["wr"] = Clock(M, 0.40, gold)
    O["st"] = join("strap", [box("n0", (0, 0, 0), (0.34, 0.50, 0.565), mat("strap", (0.42, 0.24, 0.16), 0.8), 0.13)])
    O["pw3"] = pocketwatch(0.30)
    return O


def chain(R_, a, b, n, sag=0.25, y=0.0):
    """Lay the links in a hanging line from a to b."""
    a, b = V(a), V(b)
    for i, o in enumerate(R_):
        if i >= n:
            put(o, None, None, 0.0)
            continue
        u = i / (n - 1)
        p = a.lerp(b, u) + V((0, 0, -sag * 4 * u * (1 - u)))
        d = (b - a) + V((0, 0, -sag * 4 * (1 - 2 * u)))
        o.matrix_basis = T(p) @ R(-math.atan2(d.z, d.x), 4, "Y") @ R(PI / 2 if i % 2 else 0.25, 4, "X") @ cena.Matrix.Diagonal((1.35, 1, 1, 1))
        show(o, True)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "calca":
        top = (PX, -0.22, PZ)
        first = t < T_WATCH
        ask = t >= T_YOU
        g = t - T_GUESS
        put(O["ar"], (PX + 0.32 + 0.05 * S(t * 7), -0.42, PZ - 0.05 + 0.05 * S(t * 7)), None, pop(t, 0.0, 0.01) * (1.0 if first else 0.0))
        for i, o in enumerate(O["gu"]):
            u = (g - 0.25 - 1.25 * i) / 0.55
            v = (g - 0.95 - 1.25 * i) / 0.35
            if not first or u < 0 or g < 0:
                put(o, None, None, 0.0)
                continue
            z = PZ + 0.10 + 0.55 * smooth(u) + 0.03 * S(t * 6)
            x = PX + 0.9 * smooth(v) * (1 if i % 2 else -1)
            put(o, (x, -0.22 - 0.10 * smooth(u) - 0.3 * smooth(v), z + 0.4 * v * (v > 0) - 2.4 * max(0.0, v) ** 2), (0, 3.0 * max(0.0, v), 0), 1.05 if v < 2.0 else 0.0)
        O["you"].set((-1.00, -1.00, 0.03), 0.45, armR=(0.3, 0.2), armL=(2.3, 0.0) if first else (0.3, 0.2), look=(0.20, 0.36), mouth="o" if first and t > 1.0 else "smile", brow=0.8 * first, t=t, arrow=False, s=0.0 if ask else 1.0)
        a = t - T_WATCH
        if T_WATCH <= t < T_OLD or T_STAY <= t < T_YOU:
            if t < T_OLD:
                k = smooth((t - T_IN) / 0.9)
                x = PX + (0.20 * S(t * 2.6)) * (1 - k)
                z = lerp(PZ + 0.62, PZ - 0.24, k)
                yy = lerp(-0.34, -0.160, k)
                O["pw"].set((x, yy, z), 0.1 + 0.05 * a, s=pop(a, 0.0, 0.4) * lerp(1.45, 1.0, k), roll=-0.25 * C(t * 2.6) * (1 - k))
                chain(O["ch"], (x, yy - 0.02, z + 0.29 * lerp(1.45, 1.0, k)), (0.36, -0.20, 2.42), 18, 0.10 + 0.10 * k)
            else:
                O["pw"].set((0, 0, 0), 0, s=0.0)
                chain(O["ch"], (0, 0, 0), (1, 0, 0), 0)
        else:
            O["pw"].set((0, 0, 0), 0, s=0.0)
            chain(O["ch"], (0, 0, 0), (1, 0, 0), 0)
        if ask:
            b = t - T_YOU
            O["tiny"].set((PX, -0.225, PZ - 0.30 + 0.05 * abs(S(b * 7)) * (b < 0.9)), 0.0, armL=(2.6, 0.35 + 0.25 * S(t * 9)), armR=(2.6, 0.30), look=(0.12 * S(t * 2), 0.02), mouth="laugh" if (t * 1.7) % 1 < 0.5 else "smile", t=t, arrow=True)
        else:
            O["tiny"].hide()
        return {"pts": {"p": (PX, -0.6, PZ - 0.68), "w": (0.55, -0.6, 2.02)}, "g": g, "ask": ask, "stay": T_STAY <= t < T_YOU}
    if w == "obra":
        a, b = t - T_OLD, t - T_YEAR
        k = smooth((a - 0.9) / 0.7)
        Y = O["wk"].set((0, 0.20, 0.03), 0.10, armR=(0.30, 0.15), armL=(lerp(0.15, 1.45, k), lerp(0.05, -0.05, k)), look=(-0.12 * k, -0.20 * k), mouth="none", brow=0.3, eyes=1.0, t=t, arrow=False)
        h = Y.hand(0).translation
        q = smooth((a - 1.12) / 0.45)                       # the watch comes out while the hand goes up; its chain runs to the little pocket of the jeans
        O["pw2"].set((h.x, h.y - 0.03, h.z - 0.39 * q), 0.62 + 0.03 * a, s=max(q, 0.0) if q > 0.02 else 0.0)
        pk = Y.M @ V((0.085, -0.108, 0.262))
        chain(O["ch2"], (h.x + 0.02, h.y - 0.04, h.z - 0.03), tuple(pk), 22, 0.05)
        return {"pts": {"w": (0.62, -0.5, 0.40)}, "a": a, "b": b}
    if w == "pulso":
        a = t - T_WRIST
        k = smooth((a - 1.0) / 0.7)
        c = V((-0.02, -0.33, 1.52 + 0.03 * S(t * 2)))
        put(O["arm"], (0, 0, 1.52 + 0.03 * S(t * 2)), (0, 0.04 * S(t * 1.3), 0))
        O["pw3"].set((lerp(-0.02, c.x, k), lerp(-0.5, c.y, k), lerp(2.75, c.z, k * k)), 0.8, s=1.0 if k < 0.98 else 0.0, roll=0.3 * S(t * 3) * (1 - k))
        O["wr"].set(tuple(c), 0.8 + 0.02 * a, s=pop(a, 1.68, 0.3) if k >= 0.97 else 0.0)
        put(O["st"], (-0.02, 0, 1.52 + 0.03 * S(t * 2)), None, pop(a, 1.6, 0.3))
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "calca":
        if row["ask"]:
            return ("O QUE TEM NO SEU?", None, GOLD, INK)
        if row["stay"]:
            return ("E O BOLSINHO? FICOU", None, TEAL, CREAM, 56)
        if t >= T_WATCH:
            return ("RELÓGIO DE BOLSO!", None, GOLD, INK)
        if row["g"] < 0:
            return ("CABE O QUÊ AQUI?", None, CREAM, INK)
        return (["MOEDA?", "CHICLETE?", "CHAVE?"][min(2, max(0, int((row["g"] - 0.1) / 1.25)))], None, CREAM, INK)
    if w == "obra":
        return ("SÉCULO 19", "ANTES DO RELÓGIO DE PULSO", CREAM, INK) if row["b"] < 0 else ("1879", "JÁ TINHA O BOLSINHO", GOLD, INK)
    return ("DO BOLSO PRO PULSO", None, TEAL, CREAM, 56)


EP = dict(
    end=END, title=("PRA QUE SERVE", "ESSE BOLSINHO?"), counter=counter, fstop=3.2,
    shots=[(0, "calca", (0.0, 0, 1.42), 5.9, -5, 6), (T_GUESS, "calca", (-0.10, 0, 1.48), 5.4, 3, 6), (T_WATCH, "calca", (-0.44, 0, 1.68), 4.4, 5, 5), (T_IN, "calca", (-0.50, 0, 1.72), 4.0, -2, 6), (T_OLD, "calca", (-0.54, 0, 1.62), 3.5, -5, 8),
           (T_OLD, "obra", (0, 0, 1.30), 5.0, -4, 6, "cut"), (T_YEAR, "obra", (-0.02, 0, 1.32), 4.5, 3, 6), (T_WRIST, "obra", (-0.05, 0, 1.30), 4.1, 5, 6), (T_WRIST, "pulso", (0, 0, 1.62), 5.4, -5, 7, "cut"), (T_STAY, "pulso", (0, 0, 1.58), 4.9, 4, 7),
           (T_STAY, "calca", (-0.30, 0, 1.55), 4.6, -4, 7, "cut"), (T_YOU, "calca", (-0.42, 0, 1.66), 3.9, 3, 7), (T_YOU, "calca", (-0.42, 0, 1.70), 3.5, -8, 7, "cut"), (T_CARD - 0.1, "calca", (-0.40, 0, 1.70), 3.7, -2, 6), (T_CARD + 1.2, "calca", (-0.05, 0, 1.15), 7.8, -2, 6)],
    caps=[(0.0, "TODO JEANS TEM ESSE BOLSINHO"), (2.0, "VOCÊ SABE PRA QUÊ?", GOLD, INK), (T_GUESS, "NEM O DEDO CABE DIREITO…"), (T_WATCH, "ELE FOI FEITO PRA ISTO"), (T_IN, "ENCAIXA CERTINHO!", GOLD, INK), (T_OLD, "O TRABALHADOR GUARDAVA ALI"), (T_OLD + 1.8, "PRA NÃO QUEBRAR NO SERVIÇO"), (T_YEAR, "O JEANS MAIS ANTIGO GUARDADO"), (T_YEAR + 2.2, "É DE CERCA DE 1879 E JÁ TEM", GOLD, INK), (T_WRIST, "AÍ O RELÓGIO MUDOU DE LUGAR"), (T_STAY, "NINGUÉM TIROU O BOLSINHO"), (T_YOU, "HOJE CABE DE TUDO UM POUCO"), (T_YOU + 2.2, "O QUE VOCÊ GUARDA AÍ?", GOLD, INK)],
    tags=[(T_YOU + 1.0, T_CARD, "p", "EU!", CREAM, INK, 0, 34), (T_YEAR + 0.2, T_WRIST, "w", "AQUI!", GOLD, INK, 0, 32)],
    card=(T_CARD, [(GOLD, "ERA PRO RELÓGIO", "aquele de bolso, com corrente"), (RED, "CERCA DE 1879", "o jeans mais antigo já tinha"), (TEAL, "O RELÓGIO SAIU", "o bolsinho ficou")], "PRÓXIMO: POR QUE O PAPEL CORTA TANTO?"),
    cues=[(0.1, "puff.wav", 0.2), (2.0, "ding.wav", 0.35), *[(T_GUESS + 0.3 + 1.25 * i, "boing.wav", 0.3) for i in range(3)], *[(T_GUESS + 1.0 + 1.25 * i, "slide-down.wav", 0.18) for i in range(3)], (T_WATCH, "sparkle.wav", 0.45), *[(T_WATCH + 0.6 + 0.5 * i, "clink.wav", 0.22) for i in range(6)], (T_IN + 0.8, "clonk.wav", 0.4), (T_OLD, "puff.wav", 0.25), (T_OLD + 1.0, "zip-up.wav", 0.25), *[(T_OLD + 1.8 + 0.5 * i, "clink.wav", 0.18) for i in range(10)], (T_YEAR + 2.2, "ding.wav", 0.4), (T_WRIST + 1.6, "clonk.wav", 0.4), (T_WRIST + 1.7, "sparkle.wav", 0.35), (T_STAY, "ding.wav", 0.3), (T_YOU + 0.3, "boing.wav", 0.4), (T_YOU + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

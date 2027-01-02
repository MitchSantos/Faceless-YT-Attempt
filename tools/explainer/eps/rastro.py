"""CuboLab EP137: "Por que o avião deixa rastro branco?" (breath that freezes). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_HOT, T_BREATH, T_ICE, T_CLOUD, T_DRY, T_DAMP, T_ASK, T_CARD = 3.8, 7.6, 11.4, 15.2, 19.6, 23.4, 27.6, 32.6, 36.8


def slab(name, pts, th, m):
    """A flat piece with a thickness, its outline given as points in space."""
    o = mesh(name, pts, [tuple(range(len(pts)))], m)
    q = o.modifiers.new("t", "SOLIDIFY")
    q.thickness, q.offset = th, 0
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments = th * 0.35, 3
    return o


def plane(M, col, name="pl"):
    """An airliner along +x, about 2.4 long at scale 1, wings along y."""
    w, c, g = M["white"], mat("pl" + name, col, 0.4), mat("plg", (0.30, 0.42, 0.54), 0.2)
    r = [0.05, 0.13, 0.185, 0.205, 0.21, 0.21, 0.21, 0.21, 0.21, 0.21, 0.205, 0.19, 0.16, 0.115, 0.06]
    q = [tube("f", [(1.20 - 0.17 * k, 0, 0.03 * max(0, k - 10) ** 1.2 * 0.5) for k in range(15)], 1.0, w, taper=r)]
    q += [slab("w", [(0.32, s * 0.12, -0.08), (-0.18, s * 0.12, -0.08), (-0.62, s * 1.10, 0.06), (-0.40, s * 1.10, 0.06)], 0.045, c) for s in (-1, 1)]
    q += [slab("h", [(-0.86, s * 0.06, 0.08), (-1.10, s * 0.06, 0.08), (-1.30, s * 0.44, 0.12), (-1.18, s * 0.44, 0.12)], 0.035, c) for s in (-1, 1)]
    q += [slab("v", [(-0.80, 0, 0.15), (-1.12, 0, 0.15), (-1.34, 0, 0.62), (-1.16, 0, 0.62)], 0.045, c)]
    for s in (-1, 1):
        q += [tube("e", [(0.22, s * 0.46, -0.19), (0.10, s * 0.46, -0.19), (-0.12, s * 0.46, -0.19), (-0.22, s * 0.46, -0.19)], 0.085, c, taper=[0.95, 1.05, 0.95, 0.7])]
        q += [ball("i", (0.62 - 0.14 * k, s * 0.203, 0.05), 0.030, g, 12) for k in range(9)]
        q += [blob("n", (1.02, s * 0.115, 0.085), (0.07, 0.05, 0.035), g, 14)]
    return join(name, q)


def puffs(name, n, m, r=0.12):
    return [blob(name, (0, 0, 0), (r * (0.9 + 0.3 * ((i * 0.618) % 1)), r, r * (0.85 + 0.2 * ((i * 0.37) % 1))), m, 14) for i in range(n)]


def trail(ps, t, at, L, r0, r1, gone=9.0, back=1.0, spread=0.0):
    """White balls that start behind the engines and drift away to the left, bigger and bigger."""
    n = len(ps)
    for i, o in enumerate(ps):
        d = ((i / n) * L + t * 0.55) % L
        k = r0 + (r1 - r0) * min(1.0, d / 1.4)
        k *= max(0.0, 1 - max(0.0, d - gone) / 0.35)
        k *= min(1.0, d / 0.10) * min(1.0, (L - d) / 0.2) * back
        j = math.sin(2.39 * i)
        put(o, (at[0] - d, at[1] + (0.10 * (1 if i % 2 else -1) + 0.05 * j), at[2] + 0.05 * j * (0.4 + d) + spread * d * math.cos(3.7 * i)), None, max(0.0, k))


def build(st):
    M = st.M
    O = {}
    wh = mat("cloudw", (0.97, 0.98, 1.0), 0.95)
    # ---- the sky
    st.set("ceu", 5.8, 4.8, (0.52, 0.70, 0.36), (0.36, 0.62, 0.88))
    O["p"] = plane(M, (0.94, 0.42, 0.24), "pa")
    O["tr"] = puffs("tr", 54, wh)
    O["cl"] = [merge("cl", [blob("c", (x, 0, z), (r, r * 0.6, r * 0.8), mat("cloud2", (0.88, 0.93, 0.98), 0.95), 20) for x, z, r in ((-0.35, 0, 0.22), (0, 0.10, 0.30), (0.34, 0.0, 0.24))]) for _ in range(3)]
    O["you"] = Boneco(M, you=True, s=1.0)
    for i in range(7):
        x = -2.4 + 0.8 * i
        merge("tree", [cyl("t0", (x, 1.7, 0.18), 0.05, 0.36, mat("trunk", (0.46, 0.32, 0.20), 0.9), 10), blob("t1", (x, 1.7, 0.58), (0.30, 0.28, 0.34), mat("tree%d" % (i % 2), ((0.34, 0.58, 0.28), (0.42, 0.66, 0.32))[i % 2], 0.9), 18)])
    # ---- the engine, cut open
    st.set("motor", 5.8, 4.8, (0.80, 0.86, 0.92), (0.24, 0.40, 0.62))
    e = mat("eng", (0.92, 0.93, 0.95), 0.4)
    O["shell"] = [tube("sh", bez([(1.15, 0.30, 2.05 + s * 0.52), (0.6, 0.30, 2.05 + s * 0.60), (-0.2, 0.30, 2.05 + s * 0.52), (-0.75, 0.30, 2.05 + s * 0.36)], 16), 0.075, e) for s in (-1, 1)]
    prism("back", [(1.12, 1.55), (0.6, 1.47), (-0.2, 1.55), (-0.75, 1.72), (-0.75, 2.38), (-0.2, 2.55), (0.6, 2.63), (1.12, 2.55)], 0.05, mat("engi", (0.40, 0.46, 0.54), 0.6), (0, 0.45, 0), 0.02)
    O["fan"] = join("fan", [ball("f0", (0, 0, 0), 0.12, M["dark"], 18), *[box("f1", (0, 0.0, s * 0.27), (0.05, 0.10, 0.40), mat("blade", (0.70, 0.74, 0.80), 0.3), 0.015) for s in (-1, 1)]])
    O["fan2"] = [join("fan2", [box("f1", (0, 0.0, s * 0.18), (0.035, 0.08, 0.30), mat("blade", (0.70, 0.74, 0.80), 0.3), 0.012) for s in (-1, 1)]) for _ in range(2)]
    O["fire"] = [blob("fr", (0, 0, 0), (0.15, 0.08, 0.10), mat("fire%d" % i, ((1.0, 0.50, 0.14), (1.0, 0.76, 0.22))[i], 0.5, emit=((1.0, 0.35, 0.05), (1.0, 0.7, 0.15))[i], strength=0.9), 18) for i in (0, 1, 0, 1)]
    O["dr"] = [blob("dr", (0, 0, 0), (0.062, 0.05, 0.062), mat("drop", (0.30, 0.64, 0.94), 0.15), 14) for _ in range(26)]
    ic = mat("flake", (0.95, 0.98, 1.0), 0.3)
    O["fl"] = [merge("fl", [box("s%d" % k, (0, 0.001 * k, 0), (0.17, 0.030, 0.030), ic, 0.006, 0) for k in range(1)] + [prism("s", [(-0.085 * math.cos(a) - 0.014 * math.sin(a), -0.085 * math.sin(a) + 0.014 * math.cos(a)), (0.085 * math.cos(a) - 0.014 * math.sin(a), 0.085 * math.sin(a) + 0.014 * math.cos(a)), (0.085 * math.cos(a) + 0.014 * math.sin(a), 0.085 * math.sin(a) - 0.014 * math.cos(a)), (-0.085 * math.cos(a) + 0.014 * math.sin(a), -0.085 * math.sin(a) - 0.014 * math.cos(a))], 0.032, ic, (0, 0.002, 0), 0.004) for a in (PI / 3, 2 * PI / 3)]) for _ in range(26)]
    O["cloud"] = puffs("cd", 34, wh, 0.17)
    # ---- a cold morning
    st.set("frio", 5.8, 4.6, (0.93, 0.95, 0.98), (0.56, 0.70, 0.86))
    O["you2"] = Boneco(M, you=True, s=1.75, cap=mat("wool", (0.86, 0.26, 0.24), 0.9))
    O["scarf"] = join("sc", [ring("s0", (0, 0, 0), 0.20, 0.075, mat("wool", (0.86, 0.26, 0.24), 0.9), (0, 0, 0), 32), box("s1", (0.11, -0.17, -0.17), (0.11, 0.05, 0.34), mat("wool", (0.86, 0.26, 0.24), 0.9), 0.02)])
    O["br"] = puffs("br", 26, wh, 0.11)
    O["sn"] = [ball("sn", (0, 0, 0), 0.030, M["white"], 8) for _ in range(30)]
    # ---- two planes, two kinds of air
    st.set("dois", 5.8, 4.8, (0.52, 0.70, 0.36), (0.36, 0.62, 0.88))
    O["p1"], O["p2"] = plane(M, (0.98, 0.76, 0.24), "pb"), plane(M, (0.16, 0.62, 0.62), "pc")
    O["t1"], O["t2"] = puffs("t1", 40, wh), puffs("t2", 60, wh)
    O["mo"] = [ball("mo", (0, 0, 0), 0.032, mat("drop", (0.30, 0.64, 0.94), 0.15), 8) for _ in range(34)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "ceu":
        y = t - T_ASK
        x = lerp(-1.7, 0.45, smooth(t / 1.8)) if y < 0 else 0.45
        z = 2.55 + 0.05 * S(t * 1.1)
        O["p"].matrix_basis = T((x, 0.2, z)) @ R(-0.28, 4, "Z") @ R(-0.10 + 0.02 * S(t), 4, "Y") @ cena.Matrix.Scale(0.62, 4)
        trail(O["tr"], t, (x - 0.35, 0.28, z - 0.10), min(3.2, 0.35 + 0.9 * t) if y < 0 else 3.2, 0.45, 0.95)
        for i, o in enumerate(O["cl"]):
            u = (0.10 * t + i / 3) % 1
            put(o, (2.6 - 5.2 * u, 1.3, 2.05 + 0.75 * ((i * 0.7) % 1)), None, 0.9)
        O["you"].set((-0.62, -0.75, 0.03), 0.35 if y < 0 else 0.15, armR=(2.7, 0.05) if y < 0 else (2.5, 0.2 + 0.2 * S(t * 8)), armL=(0.1, 0.1), look=(0.10, 0.45) if y < 0 or y > 2 else (0, 0.05), mouth="o" if y < 0 else "smile", brow=0.7, t=t, arrow=True)
        return {"pts": {"t": (-0.55, -0.2, 2.86)}, "g": t - T_GUESS, "y": y}
    if w == "motor":
        a, c, d = t - T_HOT, t - T_ICE, t - T_CLOUD
        put(O["fan"], (0.86, 0.28, 2.05), (t * 13, 0, 0), 1.0)
        for i, o in enumerate(O["fan2"]):
            put(o, (0.42 - 0.26 * i, 0.28, 2.05), (t * 13 + 1 + i, 0, 0), 1.0)
        for i, o in enumerate(O["fire"]):
            k = 1 + 0.18 * S(t * 17 + 2 * i)
            put(o, (-0.12 - 0.13 * i, 0.20 - 0.01 * i, 2.05 + 0.05 * (-1) ** i), None, (1.1 * k, 1, k))
        for i, (o, f) in enumerate(zip(O["dr"], O["fl"])):
            u = (t * 0.42 + i / 24) % 1
            p = V((-0.62 - 1.35 * u, 0.0, 2.05 + (0.16 + 0.36 * u) * (-1.0, 0.33, -0.33, 1.0)[i % 4] + 0.02 * S(t * 5 + i % 4)))
            fz = c > 0 and u > max(0.32, 0.95 - 0.5 * c)             # further out it is so cold that the drop freezes
            on = min(1.0, 8 * u, 8 * (1 - u)) * (1.0 if a > 0.6 and i < 24 else 0.0)
            put(o, tuple(p), None, 0.0 if fz else on)
            put(f, tuple(p + V((0, -0.03, 0))), (0, t * 1.5 + i, 0), 1.05 * on if fz else 0.0)
        for i, o in enumerate(O["cloud"]):
            u = (t * 0.16 + i / 34) % 1
            put(o, (-0.95 - 1.2 * u, 0.20 + 0.10 * S(i), 2.05 + (0.18 + 0.42 * u) * S(2.39 * i + 1)), None, (0.6 + 0.8 * u) * pop(d, 0.02 * i, 0.5) if d > 0 else 0.0)
        return {"pts": {"h": (0.20, -0.3, 1.32), "w": (-0.80, -0.3, 2.66), "i": (-0.95, -0.3, 1.24)}, "a": a, "c": c, "d": d}
    if w == "frio":
        a = t - T_BREATH
        n = 1.7
        b = a % n
        P = O["you2"].set((-0.42, -0.2, 0.03), 0.62, look=(0.1, 0.0), mouth="o" if 0.25 < b < 0.95 else "smile", squash=1 + 0.02 * S(t * 3.7), t=t, arrow=False, armL=(0.5, 0.1), armR=(0.5, 0.1))
        h = V(P.top())
        O["scarf"].matrix_basis = P.M @ T((0, 0, 0.600)) @ cena.Matrix.Diagonal((1.0, 1.0, 0.85, 1)) if hasattr(P, "M") else T((0, 0, -9))
        m = V((-0.42, -0.2, 0.03)) + V((0.30, -0.42, 1.36))
        for i, o in enumerate(O["br"]):
            u = b - 0.30 - 0.022 * i
            k = max(0.0, min(1.0, u / 0.9))
            sd = S(2.39 * i)
            put(o, tuple(m + V((1.05 * k ** 0.7 + 0.08 * sd, -0.28 * k, 0.22 * k * k + (0.05 + 0.24 * k) * sd))), None, (0.35 + 0.95 * k) * (1 - k ** 3) if u > 0 else 0.0)
        for i, o in enumerate(O["sn"]):
            u = (t * 0.22 + i / 30) % 1
            put(o, (-1.6 + 3.2 * ((i * 0.618) % 1) + 0.2 * S(3 * u + i), -0.9 + 1.9 * ((i * 0.381) % 1), 3.8 - 3.8 * u), None, 1.0)
        return {"pts": {"b": (0.62, -0.7, 2.02)}, "a": a}
    if w == "dois":
        a, d = t - T_DRY, t - T_DAMP
        x = 0.55
        for p, z in ((O["p1"], 2.72), (O["p2"], 1.50)):
            p.matrix_basis = T((x + 0.04 * S(t + z), 0.2, z + 0.04 * S(1.3 * t + z))) @ R(-0.28, 4, "Z") @ R(-0.04, 4, "Y") @ cena.Matrix.Scale(0.54, 4)
        trail(O["t1"], t, (x - 0.32, 0.26, 2.63), 2.4, 0.45, 0.60, gone=0.55)
        trail(O["t2"], t, (x - 0.32, 0.26, 1.41), 2.4, 0.45, 0.95 + 0.75 * smooth(d / 2.5), spread=0.10 * smooth(d / 2.5), back=1.0)
        for i, o in enumerate(O["mo"]):
            put(o, (-1.5 + 3.0 * ((random.Random(i).random() + 0.02 * t) % 1), 0.75, 0.86 + 1.15 * random.Random(90 + i).random()), None, pop(d, 0.02 * i, 0.3))
        return {"pts": {"s": (0.72, -0.5, 2.34), "u": (0.72, -0.5, 1.10)}, "a": a, "d": d}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "ceu":
        if row["y"] > 0:
            return ("CURTO OU COMPRIDO?", None, GOLD, INK, 56)
        return ("UM RISCO NO CÉU", None, CREAM, INK, 60) if row["g"] < 0 else (["FUMAÇA?", "GIZ DE GIGANTE?"][min(1, int(row["g"] / 1.9))], None, CREAM, INK, 60)
    if w == "motor":
        if row["d"] > 0:
            return ("É UMA NUVEM!", None, TEAL, CREAM, 62)
        return ("MOTOR SOLTA VAPOR", None, CREAM, INK, 56) if row["c"] < 0 else ("CONGELA NA HORA", None, RED, CREAM, 58)
    if w == "frio":
        return ("IGUAL AO SEU BAFO", None, GOLD, INK, 58)
    return ("AR SECO: SOME LOGO", None, CREAM, INK, 54) if row["d"] < 0 else ("AR ÚMIDO: FICA", None, TEAL, CREAM, 60)


EP = dict(
    end=END, title=("POR QUE O AVIÃO DEIXA", "RASTRO BRANCO?"), counter=counter, fstop=3.3,
    shots=[(0, "ceu", (0.0, 0, 1.75), 4.7, -4, 4), (T_HOT, "ceu", (0.05, 0, 1.95), 4.2, 4, 4), (T_HOT, "motor", (0.0, 0, 1.80), 4.6, 4, 5, "cut"), (T_BREATH, "motor", (0.0, 0, 1.85), 4.2, -3, 5), (T_BREATH, "frio", (0.05, 0, 1.40), 4.4, -4, 5, "cut"), (T_ICE, "frio", (0.10, 0, 1.45), 4.0, 4, 5), (T_ICE, "motor", (-0.35, 0, 1.85), 4.3, 4, 5, "cut"), (T_CLOUD, "motor", (-0.45, 0, 1.85), 4.1, -3, 5), (T_DRY, "motor", (-0.30, 0, 1.80), 4.7, 0, 5),
           (T_DRY, "dois", (0.0, 0, 1.95), 4.8, -4, 4, "cut"), (T_DAMP, "dois", (0.0, 0, 1.95), 4.6, 3, 4), (T_ASK, "dois", (-0.05, 0, 1.80), 4.4, -3, 4), (T_ASK, "ceu", (0.0, 0, 1.75), 4.6, 4, 4, "cut"), (T_CARD - 0.1, "ceu", (0.0, 0, 1.75), 4.4, -3, 4), (T_CARD + 1.2, "ceu", (0, 0, 1.0), 7.6, -3, 5)],
    caps=[(0.0, "O AVIÃO PASSA E RISCA O CÉU"), (2.0, "MAS ISSO NÃO É FUMAÇA", GOLD, INK), (T_HOT, "O MOTOR QUEIMA COMBUSTÍVEL"), (T_HOT + 1.8, "E SOLTA ÁGUA QUENTE, INVISÍVEL", RED, CREAM), (T_BREATH, "SABE O SEU BAFO NO FRIO?"), (T_BREATH + 2.0, "É ÁGUA QUE VOCÊ PASSA A VER", GOLD, INK), (T_ICE, "LÁ EM CIMA É MUITO MAIS FRIO"), (T_ICE + 2.0, "A ÁGUA VIRA CRISTAL DE GELO", RED, CREAM), (T_CLOUD, "MILHÕES DE CRISTAIS JUNTOS:"), (T_CLOUD + 1.7, "UMA NUVEM EM LINHA RETA", GOLD, INK), (T_DRY, "SE O AR ESTÁ SECO"), (T_DRY + 1.8, "O RASTRO SOME NUM INSTANTE", RED, CREAM), (T_DAMP, "SE O AR ESTÁ ÚMIDO"), (T_DAMP + 1.8, "ELE FICA E VAI SE ESPALHANDO", GOLD, INK), (T_ASK, "OLHA PRO CÉU HOJE"), (T_ASK + 1.9, "COMO ESTAVA O RASTRO AÍ?", GOLD, INK)],
    tags=[(T_HOT + 0.4, T_BREATH, "h", "QUENTE", RED, CREAM, 0, 34), (T_HOT + 1.8, T_BREATH, "w", "VAPOR DE ÁGUA", TEAL, CREAM, 0, 30), (T_ICE + 2.0, T_CLOUD, "i", "GELO", CREAM, INK, 0, 34), (T_DRY + 0.4, T_ASK, "s", "AR SECO", CREAM, INK, 0, 32), (T_DAMP + 0.3, T_ASK, "u", "AR ÚMIDO", TEAL, CREAM, 0, 32)],
    card=(T_CARD, [(RED, "O MOTOR SOLTA VAPOR", "água quente que ninguém vê"), (GOLD, "LÁ EM CIMA ELE CONGELA", "e vira uma nuvem de gelo"), (TEAL, "RASTRO COMPRIDO = AR ÚMIDO", "no ar seco ele some logo")], "PRÓXIMO: E SE VOCÊ ENGOLIR CHICLETE?"),
    cues=[(0.1, "fire_roar.wav", 0.2), (0.3, "slide-down.wav", 0.25), (2.0, "ding.wav", 0.35), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.9, "clonk.wav", 0.25), (T_HOT, "power-up.wav", 0.3), (T_HOT + 1.8, "puff.wav", 0.35), (T_BREATH + 0.3, "puff.wav", 0.4), (T_BREATH + 2.0, "puff.wav", 0.4), (T_ICE + 1.0, "sparkle.wav", 0.4), (T_ICE + 2.0, "clink.wav", 0.4), (T_CLOUD, "puff.wav", 0.35), (T_CLOUD + 1.7, "ding.wav", 0.4), (T_DRY, "zip-up.wav", 0.3), (T_DRY + 1.8, "slide-down.wav", 0.3), (T_DAMP + 0.3, "drip.wav", 0.35), (T_DAMP + 1.8, "puff.wav", 0.3), (T_ASK, "boing.wav", 0.35), (T_ASK + 1.9, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

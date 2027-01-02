"""CuboLab EP160: "Quem inventou o gruda-gruda?" (a walk with the dog). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import Dog, lens  # noqa: E402

END = 42.0
T_GUESS, T_LENS, T_IDEA, T_CLOTH, T_TIME, T_ASK, T_CARD = 4.2, 7.8, 13.8, 19.0, 26.0, 32.4, 36.8


def hookpts(b, d, L, r, k=1.0):
    """A little hook: from b along the unit vector d, bent back at the tip (to the side k)."""
    side = V((d.z, 0, -d.x)) * k
    P = [b, b + d * L * 0.55, b + d * L]
    for j in range(1, 6):
        a = PI * j / 5 * 1.05
        P.append(b + d * (L + r * math.sin(a)) + side * (r - r * math.cos(a)))
    return [tuple(p) for p in P]


def burr(name, r, L, m1, m2, n=26, flat=False):
    """A round seed head with hooks all over."""
    q = [ball("b0", (0, 0, 0), r, m1, 22)]
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = i * 2.39996
        d = V((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
        if d.y > 0.75:
            continue
        q.append(tube("b1", hookpts(d * r * 0.94, d, L, L * 0.20, 1 if i % 2 else -1), L * 0.085, m2, taper=[1.5, 1.1, 0.9, 0.85, 0.8, 0.75, 0.7, 0.5]))
    return join(name, q)


def build(st):
    M = st.M
    O = {}
    b1, b2 = mat("bur1", (0.52, 0.36, 0.20), 0.8), mat("bur2", (0.74, 0.56, 0.30), 0.7)
    # ---- the walk
    st.set("trilha", 6.0, 4.6, (0.50, 0.68, 0.36), (0.62, 0.82, 0.90))
    box("path", (0, -0.45, 0.04), (5.9, 1.25, 0.03), mat("pth", (0.80, 0.66, 0.46), 0.9), 0.01)
    for i in range(7):
        r = random.Random(i + 2)
        x = -2.4 + 0.8 * i
        blob("bsh", (x, 1.35 + 0.2 * (i % 2), 0.30), (0.50, 0.36, 0.42 + 0.12 * (i % 3)), mat("leafb", (0.34, 0.62, 0.34), 0.8), 24)
        for k in range(3):
            ball("bd", (x + r.uniform(-0.35, 0.35), 1.02, 0.35 + 0.18 * k), 0.055, b2, 14)
    O["dog"] = Dog(M)
    O["you"] = Boneco(M, you=True, s=1.08)
    O["bo"] = [burr("bo", 0.036, 0.040, b1, b2, 12) for _ in range(9)]
    O["bb"] = [burr("bb", 0.036, 0.040, b1, b2, 12) for _ in range(6)]
    # ---- under the lens
    st.set("lupa", 5.8, 4.6, (0.80, 0.70, 0.56), (0.30, 0.50, 0.54))
    O["big"] = burr("big", 0.46, 0.36, b1, b2, 44)
    O["ln"] = ring("ln", (0, -0.75, 1.52), 0.98, 0.065, mat("lring", (0.22, 0.24, 0.30), 0.4), (PI / 2, 0, 0), 64)
    tube("lh", [(0.68, -0.75, 0.82), (0.98, -0.75, 0.50), (1.24, -0.75, 0.22)], 0.085, mat("lgrip", (0.62, 0.36, 0.20), 0.6))
    # ---- the fur: hook meets thread
    st.set("pelo", 5.8, 4.6, (0.80, 0.70, 0.56), (0.42, 0.60, 0.70))
    O["hk"] = tube("hk", [(0, 0, 0)] * 25, 0.105, mat("hkd", (0.40, 0.25, 0.12), 0.7), taper=[1.35 - 0.6 * k / 24 for k in range(25)])
    fur = mat("furl", (0.86, 0.62, 0.36), 0.8)
    O["lp"] = [tube("lp", [(0, 0, 0)] * 25, 0.055, fur) for _ in range(5)]
    # ---- two strips of cloth
    st.set("tiras", 5.8, 4.6, (0.80, 0.70, 0.56), (0.24, 0.34, 0.48))
    O["up"], O["lo"] = empty("up"), empty("lo")
    ca, cb = mat("tira1", (0.90, 0.36, 0.26), 0.8), mat("tira2", (0.16, 0.52, 0.54), 0.8)
    box("u0", (0, 0, 0.09), (2.30, 0.62, 0.16), ca, 0.03).parent = O["up"]
    box("l0", (0, 0, -0.09), (2.30, 0.62, 0.16), cb, 0.03).parent = O["lo"]
    hm, lm = mat("hkm", (0.98, 0.76, 0.26), 0.4), mat("lpm", (0.72, 0.92, 0.88), 0.6)
    q = []
    for i in range(11):
        for j in range(3):
            q.append(tube("h", hookpts(V((-1.05 + 0.21 * i, -0.24 + 0.22 * j, 0.0)), V((0, 0, -1)), 0.16, 0.045, 1 if (i + j) % 2 else -1), 0.017, hm))
    o = merge("hooks", q)
    o.parent = O["up"]
    q = []
    for i in range(16):
        for j in range(3):
            r = random.Random(i * 5 + j)
            x, y, h = -1.08 + 0.144 * i + r.uniform(-0.02, 0.02), -0.24 + 0.22 * j, r.uniform(0.17, 0.23)
            q.append(tube("l", [(x - 0.03, y, 0.0), (x - 0.075, y + 0.01, h * 0.6), (x, y, h), (x + 0.075, y - 0.01, h * 0.6), (x + 0.03, y, 0.0)], 0.014, lm))
    o = merge("loops", q)
    o.parent = O["lo"]
    O["bz"] = [box("bz", (0, 0, 0), (0.05, 0.03, 0.20), mat("gold", (1.0, 0.78, 0.18), 0.4, emit=(1, 0.7, 0.1), strength=0.25), 0.01) for _ in range(5)]
    # ---- years of work
    st.set("oficina", 5.8, 4.6, (0.72, 0.56, 0.40), (0.62, 0.72, 0.60))
    box("stp", (0.05, 0.92, 0.09), (0.70, 0.46, 0.17), M["shelf"], 0.02)                       # the inventor stands on a step
    join("dsk", [box("d0", (0.10, 0.10, 0.62), (2.2, 0.95, 0.10), mat("dskm", (0.62, 0.42, 0.28), 0.7), 0.03), *[box("d1", (0.10 + sx * 0.98, 0.10 + sy * 0.36, 0.30), (0.10, 0.10, 0.58), mat("dskm", (0.62, 0.42, 0.28), 0.7), 0.02) for sx in (-1, 1) for sy in (-1, 1)]])
    O["inv"] = Boneco(M, shirt=4, skin=1, hair=3, s=1.15)
    for s in (-1, 1):
        ring("gl", (s * 0.10, -0.225, 0.19), 0.075, 0.012, M["dark"], (PI / 2, 0, 0), 28).parent = O["inv"].head
    O["dg"] = Dog(M)
    O["trash"] = [box("tr", (0, 0, 0), (0.24, 0.05, 0.12), ca if i % 2 else cb, 0.02) for i in range(12)]
    O["win"] = join("win", [box("w0", (0, 0, 0.03), (0.62, 0.24, 0.06), ca, 0.02), box("w1", (0.06, 0, -0.03), (0.62, 0.24, 0.06), cb, 0.02)])
    # ---- two shoes
    st.set("tenis", 5.8, 4.6, (0.80, 0.70, 0.56), (0.96, 0.72, 0.46))
    O["shoe"] = []
    for k, c in enumerate(((0.30, 0.52, 0.78), (0.92, 0.36, 0.28))):
        m = mat("sho%d" % k, c, 0.6)
        q = [box("s0", (0, 0, 0.075), (0.52, 1.10, 0.13), M["white"], 0.05), blob("s1", (0, -0.28, 0.20), (0.245, 0.30, 0.19), m, 28), box("s2", (0, 0.20, 0.34), (0.44, 0.62, 0.46), m, 0.10), cyl("s3", (0, 0.24, 0.575), 0.165, 0.02, M["dark"], 30), box("s4", (0, -0.12, 0.40), (0.20, 0.30, 0.20), M["white"], 0.05)]
        q[4].rotation_euler = (0.55, 0, 0)
        if k == 0:
            for j in range(4):
                z = 0.28 + 0.075 * j
                y = -0.375 + 0.085 * j
                q.append(tube("la", [(-0.17, y + 0.05, z - 0.02), (0, y - 0.045, z + 0.03), (0.17, y + 0.05, z + 0.02)], 0.020, M["white"]))
            for s in (-1, 1):
                q.append(tube("bow", [(0, -0.13, 0.58), (s * 0.12, -0.17, 0.68), (s * 0.22, -0.18, 0.60), (s * 0.12, -0.19, 0.53), (0, -0.14, 0.57)], 0.018, M["white"]))
                q.append(tube("bo2", [(0, -0.14, 0.57), (s * 0.08, -0.26, 0.48), (s * 0.13, -0.32, 0.36)], 0.016, M["white"]))
        O["shoe"].append(join("shoe", q))
    O["strap"] = [box("sp", (0, 0, 0), (0.46, 0.13, 0.05), M["white"], 0.02) for _ in range(2)]
    O["y2"] = Boneco(M, you=True, s=0.98)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "trilha":
        x = lerp(-0.55, 0.0, smooth(t / 1.6))
        go = t < 1.6
        tn = smooth((t - 1.6) / 0.35)
        d = O["dog"].set((x + 0.48, -0.70, 0.05), lerp(PI / 2 - 0.55, 0.15, tn), 1.18, stand=1.0, t=t, walk=t * (PI * 4 / 9 / 1.6) if go else None, wag=1.0, tilt=0.25 * S(t * 2) * tn)
        O["you"].set((x - 0.52, -0.45, 0.05), PI / 2 - 0.35 if go else 0.10, walk=t * 0.775 if go else None, armL=(0.2, 0.1) if go else (1.1 + 0.3 * S(t * 9), -0.2), armR=(0.2, 0.1), look=(0, -0.05) if go else (0.1, -0.35), mouth="smile" if t < 1.7 else "o", brow=0.7 if t > 1.7 else 0, t=t, arrow=True)
        m = O["dog"].root.matrix_basis
        P = ((-0.10, -0.34, 0.62), (0.12, -0.42, 0.52), (-0.21, -0.12, 0.52), (0.20, 0.02, 0.60), (-0.05, -0.48, 0.38), (0.22, -0.22, 0.40), (-0.14, 0.18, 0.66), (0.20, 0.26, 0.48), (-0.20, 0.10, 0.36))
        for i, (o, p) in enumerate(zip(O["bo"], P)):
            put(o, tuple(m @ V(p)), None, pop(t, 0.5 + 0.13 * i, 0.2) * 1.75)
        b = O["you"].root.matrix_basis
        Q = ((-0.13, -0.10, 0.22), (0.10, -0.11, 0.16), (-0.08, -0.12, 0.50), (0.13, -0.12, 0.56), (0.02, -0.12, 0.40), (0.12, -0.10, 0.28))
        for i, (o, p) in enumerate(zip(O["bb"], Q)):
            put(o, tuple(b @ V(p)), None, pop(t, 0.7 + 0.15 * i, 0.2) * 1.15)
        return {"pts": {"c": (0.98, -1.1, 0.42)}, "g": t - T_GUESS}
    if w == "lupa":
        a = t - T_LENS
        k = smooth(a / 0.9)
        O["big"].matrix_basis = T((0, 0.05, 1.52)) @ R(0.35 * S(a * 0.55), 4, "Y") @ R(0.30 * S(a * 0.4), 4, "Z") @ cena.Matrix.Scale(lerp(0.35, 1.0, k), 4)
        return {"pts": {"h": (-0.05, -0.9, 0.36)}, "a": a}
    if w == "pelo":
        a = t - T_IDEA
        dn = lerp(1.0, 0.0, smooth((a - 0.5) / 0.9))
        up = 0.40 * smooth((a - 2.6) / 0.7) + 0.02 * S(t * 18) * (1 if 2.6 < a < 4.2 else 0)
        h = 0.95 * dn + up
        o_ = V((0.0, -0.05, 1.10 + h))
        P = [o_ + V((0.42, 0, 2.60)), o_ + V((0.42, 0, 1.2)), o_ + V((0.40, 0, 0.25)), o_ + V((0.22, 0, -0.16)), o_ + V((-0.06, 0, -0.22)), o_ + V((-0.30, 0, -0.04)), o_ + V((-0.34, 0, 0.20))]
        retube(O["hk"], [tuple(v) for v in bez(P, 24)])
        cat = smooth((a - 1.2) / 0.3)
        for i, o in enumerate(O["lp"]):
            x = -0.92 + 0.46 * i
            top = V((x + 0.05 * S(t * 1.4 + i), 0.16 * S(i * 2.1), 1.02 + 0.10 * S(i * 1.7)))
            if i == 2:                                          # this one lies over the hook
                top = V((x, -0.05, 1.02)).lerp(o_ + V((0.02, 0, -0.06)), cat)
            wd = 0.22
            P = [V((x - 0.10, 0.10, 0.04)), V((x - wd, 0.02, lerp(0.55, 0.62, cat))), top + V((0, 0, 0.02)), V((x + wd, 0.0, lerp(0.55, 0.62, cat))), V((x + 0.10, 0.10, 0.04))]
            retube(o, [tuple(v) for v in bez(P, 24)])
        return {"pts": {"h": (0.86, -0.5, 1.95), "p": (-0.86, -0.5, 1.36)}, "a": a}
    if w == "tiras":
        a = t - T_CLOTH
        # apart, together, pulled sideways (holds), then peeled off with a rip
        close = smooth((a - 1.9) / 0.5)
        rip = smooth((a - 4.6) / 0.9)
        pull = 0.03 * S(t * 26) * (1 if 2.8 < a < 4.2 else 0)
        z = lerp(1.95, 1.545, close)
        ang = 0.50 * rip
        O["up"].matrix_basis = T((-1.15 + pull, 0, z + 0.05 * rip)) @ R(-ang, 4, "Y") @ T((1.15, 0, 0))
        O["lo"].matrix_basis = T((-pull * 0.5, 0, 1.30))
        for i, o in enumerate(O["bz"]):
            put(o, (0.62 + 0.16 * i, -0.45, 2.42 + 0.10 * (i % 2)), (0, -0.4 + 0.2 * i, 0), 0.0)                 # no loose sticks: they looked like broken hooks
        return {"pts": {"h": (-0.72, -0.6, 2.42), "l": (-0.72, -0.6, 0.92)}, "a": a}
    if w == "oficina":
        a = t - T_TIME
        n = int(lerp(1, 12, min(1.0, max(0.0, a / 3.4))))
        for i, o in enumerate(O["trash"]):
            r = random.Random(i)
            put(o, (r.uniform(-1.0, 0.0), r.uniform(-1.25, -0.55), 0.07 + 0.05 * (i // 5)), (0, 0, r.uniform(0, 3)), 1.0 if i < n else 0.0)
        ok = a > 3.8
        ku = smooth((a - 3.45) / 0.30)                          # he holds it out in both hands
        fw = 1.48 + 0.16 * S(t * 6.5)
        B = O["inv"].set((0.05, 0.92, 0.18), 0.0, armL=(lerp(1.35 + 0.2 * S(t * 8), fw, ku), -0.1), armR=(lerp(1.35 + 0.2 * S(t * 8 + 2), fw, ku), -0.1), look=(0.10 * S(t * 3.2) * ku, lerp(-0.25, 0.02, ku)), mouth="laugh" if ok else "flat", brow=0.5 if ok else -0.6, t=t, arrow=False)
        h = (B.hand(0, (0, 0, -0.33)).translation + B.hand(1, (0, 0, -0.33)).translation) / 2
        put(O["win"], (h.x, h.y - 0.10, h.z - 0.02), (0.30, 0, 0), pop(a, 3.5, 0.25))
        O["dg"].set((0.86, -0.85, 0.03), -0.35, 0.95, t=t, wag=1.0, tilt=0.35 * S(t * 1.5), tongue=True)
        return {"pts": {}, "a": a}
    if w == "tenis":
        y = t - T_ASK
        for i, o in enumerate(O["shoe"]):
            o.matrix_basis = T((-0.60 + 1.20 * i, -0.55, 0.019 + 0.05 * abs(S(t * 3 + i * 1.5)))) @ R(0.45 - 0.9 * i, 4, "Z") @ cena.Matrix.Scale(1.12, 4)
        op = 0.5 - 0.5 * C(max(0.0, y - 1.2) * 3.2)
        for j, o in enumerate(O["strap"]):
            m = O["shoe"][1].matrix_basis @ T((-0.19, -0.235 + 0.150 * j, 0.405 + 0.115 * j)) @ R(0.60, 4, "X")
            o.matrix_basis = m @ R(-0.85 * op, 4, "Y") @ T((0.21, 0, 0))
        O["y2"].set((0.0, 0.75, 0.03), 0.0, look=(0.5 * S(y * 2.2), -0.2), armL=(1.7, 0.7), armR=(1.7, 0.7), mouth="laugh", t=t, arrow=True)
        return {"pts": {"a": (-0.62, -1.2, 0.0), "b": (0.62, -1.2, 0.0)}, "y": y}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "trilha":
        return ("CHEIO DE CARRAPICHO!", None, RED, CREAM, 52) if row["g"] < 0 else (["TEM COLA NELE?", "É ÍMÃ DE CACHORRO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 56)
    if w == "lupa":
        return ("LÁ EM 1941…", None, CREAM, INK) if row["a"] < 1.8 else ("GANCHINHOS!", None, GOLD, INK)
    if w == "pelo":
        return ("GANCHO + PELO", None, CREAM, INK, 62) if row["a"] < 1.5 else ("PRENDEU!", None, TEAL, CREAM)
    if w == "tiras":
        a = row["a"]
        return ("GANCHOS + ARGOLAS", None, CREAM, INK, 56) if a < 2.2 else ("SEGURA FIRME", None, TEAL, CREAM, 62) if a < 4.6 else ("RRRIP!", None, RED, CREAM)
    if w == "oficina":
        return ("ANOS TENTANDO…", None, CREAM, INK, 60) if row["a"] < 3.8 else ("1955: PATENTE!", None, GOLD, INK, 60)
    return ("CADARÇO × GRUDA", None, GOLD, INK, 58)


EP = dict(
    end=END, title=("QUEM INVENTOU", "O GRUDA-GRUDA?"), counter=counter, fstop=3.8,
    shots=[(0, "trilha", (0, 0, 1.05), 4.6, -4, 8), (T_GUESS, "trilha", (0, 0, 1.02), 4.2, 3, 8), (T_LENS, "trilha", (0.10, 0, 0.98), 4.0, -3, 8), (T_LENS, "lupa", (0, 0, 1.42), 4.7, -4, 4, "cut"), (T_IDEA, "lupa", (0, 0, 1.50), 4.0, 3, 4), (T_IDEA, "pelo", (0, 0, 1.42), 4.6, -4, 5, "cut"), (T_CLOTH, "pelo", (0, 0, 1.42), 4.4, 3, 5), (T_CLOTH, "tiras", (0, 0, 1.55), 4.7, -3, 5, "cut"), (T_CLOTH + 2.4, "tiras", (0, 0, 1.50), 4.4, 1, 4), (T_TIME, "tiras", (0, 0, 1.55), 4.7, 4, 4), (T_TIME, "oficina", (0, 0, 1.00), 4.6, -3, 9, "cut"), (T_ASK, "oficina", (0, 0, 1.00), 4.4, 3, 9),
           (T_ASK, "tenis", (0, 0, 0.92), 4.5, 4, 12, "cut"), (T_CARD - 0.1, "tenis", (0, 0, 0.92), 4.4, -3, 12), (T_CARD + 1.2, "tenis", (0, 0, 0.55), 7.4, -3, 12)],
    caps=[(0.0, "UM HOMEM E O CACHORRO PASSEANDO"), (1.8, "VOLTARAM CHEIOS DE BOLINHAS", RED, CREAM), (T_GUESS, "POR QUE ISSO NÃO SOLTA?"), (T_LENS, "ELE PÔS UMA NO MICROSCÓPIO"), (T_LENS + 1.9, "CADA PONTA ERA UM GANCHO", GOLD, INK), (T_IDEA, "O GANCHO PEGA O PELO…"), (T_IDEA + 2.6, "E NÃO LARGA MAIS", TEAL, CREAM), (T_CLOTH, "AÍ VEIO A IDEIA: COPIAR"), (T_CLOTH + 2.0, "UM LADO GANCHO, OUTRO ARGOLA", GOLD, INK), (T_CLOTH + 4.6, "PRA SOLTAR, É SÓ DESCASCAR", RED, CREAM), (T_TIME, "NA TEORIA, FÁCIL"), (T_TIME + 1.6, "NA PRÁTICA, ANOS DE TESTE", GOLD, INK), (T_TIME + 3.8, "TUDO POR CAUSA DO CACHORRO", TEAL, CREAM), (T_ASK, "AGORA DECIDE:"), (T_ASK + 1.3, "CADARÇO OU GRUDA-GRUDA?", GOLD, INK)],
    tags=[(2.4, T_GUESS, "c", "CARRAPICHO", GOLD, INK, 0, 30), (T_LENS + 2.2, T_IDEA, "h", "GANCHO", GOLD, INK, 0, 32), (T_IDEA + 0.5, T_CLOTH, "h", "GANCHO", GOLD, INK, 0, 30), (T_IDEA + 0.5, T_CLOTH, "p", "PELO", CREAM, INK, 0, 30), (T_CLOTH + 0.4, T_CLOTH + 2.0, "h", "GANCHOS", GOLD, INK, 0, 30), (T_CLOTH + 0.4, T_CLOTH + 4.5, "l", "ARGOLAS", TEAL, CREAM, 0, 30), (T_ASK + 0.3, T_CARD, "a", "CADARÇO", CREAM, INK, 0, 30), (T_ASK + 0.3, T_CARD, "b", "GRUDA-GRUDA", GOLD, INK, 0, 30)],
    card=(T_CARD, [(GOLD, "O CARRAPICHO", "tem um ganchinho em cada ponta"), (TEAL, "A CÓPIA", "ganchos de um lado, argolas do outro"), (RED, "ANOS DE TESTE", "passeio em 1941, patente em 1955")], "PRÓXIMO: O AVESTRUZ ENFIA A CABEÇA NA AREIA?"),
    cues=[(0.1, "crowd_walk.wav", 0.10), (0.7, "clink.wav", 0.2), (1.1, "clink.wav", 0.2), (1.8, "squeak.wav", 0.35), (T_GUESS, "squeak.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_LENS + 0.1, "power-up.wav", 0.3), (T_LENS + 1.9, "ding.wav", 0.45), (T_IDEA + 1.2, "clonk.wav", 0.35), (T_IDEA + 2.7, "squeak.wav", 0.35), (T_IDEA + 3.4, "squeak.wav", 0.3), (T_CLOTH, "ding.wav", 0.35), (T_CLOTH + 2.2, "clonk.wav", 0.4), (T_CLOTH + 3.0, "squeak.wav", 0.25), (T_CLOTH + 4.6, "zip-up.wav", 0.55), (T_TIME + 0.5, "clonk.wav", 0.25), (T_TIME + 1.3, "clonk.wav", 0.25), (T_TIME + 2.1, "clonk.wav", 0.25), (T_TIME + 2.9, "clonk.wav", 0.25), (T_TIME + 3.8, "crowd_shout.wav", 0.15), (T_TIME + 3.8, "ding.wav", 0.4), (T_ASK + 1.3, "zip-up.wav", 0.4), (T_ASK + 2.3, "ding.wav", 0.35), (T_ASK + 3.2, "zip-up.wav", 0.3), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP183: "Como a borracha apaga o lápis?" (graphite likes rubber better). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import arrow  # noqa: E402

END = 42.0
T_GUESS, T_FIBRA, T_GRUDA, T_PAO, T_ERRO, T_ASK, T_CARD = 4.2, 7.8, 13.8, 20.0, 26.4, 32.4, 36.8


def star_pts(cx, cz, r):
    return [(cx + (r if k % 2 == 0 else r * 0.45) * math.sin(k * PI / 5), cz + (r if k % 2 == 0 else r * 0.45) * math.cos(k * PI / 5)) for k in range(11)]


def drawing(m, y, r=0.020):
    """A cat face drawn as separate short strokes: [(object, middle x, middle z)]."""
    L = [[(0.46 * math.cos(a), 0.40 * math.sin(a)) for a in [2 * PI * (k + j / 3) / 14 for j in range(4)]] for k in range(14)]
    L += [[(-0.40, 0.20), (-0.42, 0.40), (-0.38, 0.62)], [(-0.38, 0.62), (-0.28, 0.50), (-0.16, 0.38)], [(0.40, 0.20), (0.42, 0.40), (0.38, 0.62)], [(0.38, 0.62), (0.28, 0.50), (0.16, 0.38)]]
    L += [[(-0.18, 0.12), (-0.18, 0.05), (-0.18, -0.01)], [(0.18, 0.12), (0.18, 0.05), (0.18, -0.01)], [(-0.05, -0.10), (0.0, -0.13), (0.05, -0.10)], [(0.0, -0.13), (-0.05, -0.21), (-0.13, -0.19)], [(0.0, -0.13), (0.05, -0.21), (0.13, -0.19)]]
    for s in (-1, 1):
        for dz in (-0.04, 0.05):
            L.append([(s * 0.28, -0.10 + dz * 0.6), (s * 0.45, -0.10 + dz), (s * 0.62, -0.10 + dz * 1.8)])
    return [(tube("ln", [(x, y, z) for x, z in P], r, m), sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)) for P in L]


def rubber(M, name="ru", s=1.0):
    return join(name, [box("r0", (0, 0, 0), (0.42 * s, 0.16 * s, 0.24 * s), mat("rub", (0.96, 0.58, 0.62), 0.85), 0.05 * s), box("r1", (0.06 * s, 0, 0), (0.26 * s, 0.17 * s, 0.25 * s), mat("rubs", (0.24, 0.42, 0.78), 0.7), 0.02 * s)])


def pencil(M, name="pe"):
    """Point at the origin, body along +z."""
    y = mat("pency", (1.0, 0.74, 0.16), 0.5)
    return join(name, [lathe("p0", [(0.0, 0.0), (0.012, 0.03), (0.016, 0.05)], M["dark"], (0, 0, 0), 16), lathe("p1", [(0.016, 0.05), (0.050, 0.17)], mat("pwood", (0.90, 0.70, 0.46), 0.8), (0, 0, 0), 16), cyl("p2", (0, 0, 0.52), 0.050, 0.70, y, 8), cyl("p3", (0, 0, 0.90), 0.053, 0.07, mat("pmet", (0.70, 0.72, 0.74), 0.35), 16), cyl("p4", (0, 0, 0.97), 0.047, 0.08, mat("rub", (0.96, 0.58, 0.62), 0.85), 16)])


def bread(M, name="br"):
    c, w = mat("crust", (0.70, 0.42, 0.20), 0.85), mat("crumb", (0.97, 0.88, 0.70), 0.95)
    P = [(-0.20, -0.18), (0.20, -0.18), (0.21, 0.06), (0.24, 0.14), (0.16, 0.23), (0.0, 0.25), (-0.16, 0.23), (-0.24, 0.14), (-0.21, 0.06)]
    return join(name, [prism("b0", P, 0.12, c, (0, 0, 0), 0.03), prism("b1", [(x * 0.84, z * 0.84) for x, z in P], 0.13, w, (0, -0.004, 0), 0.02)])


def build(st):
    M = st.M
    O = {}
    pap, gra = mat("paperb", (0.88, 0.86, 0.80), 0.95), mat("graph", (0.13, 0.14, 0.17), 0.6)
    wood = mat("wood", (0.60, 0.42, 0.27), 0.8)
    # ---- the drawing
    st.set("papel", 6.0, 4.8, (0.80, 0.68, 0.52), (0.52, 0.72, 0.76))
    box("sh", (-0.15, 0.30, 1.32), (1.66, 0.03, 1.66), pap, 0.0), box("bd", (-0.15, 0.36, 1.30), (1.86, 0.07, 1.86), wood, 0.03)
    for x in (-0.85, 0.55):
        tube("lg", [(x, 0.45, 0.42), (x * 1.12, 0.55, 0.0)], 0.045, wood)
    O["cat"] = drawing(gra, 0.0)
    for o, x, z in O["cat"]:
        o.location = (-0.15, 0.275, 1.28)
    O["ru"], O["pe"] = rubber(M), pencil(M)
    O["cr"] = [tube("cr", [(-0.04, 0, 0), (0, 0, 0.012), (0.04, 0, -0.004)], 0.014, mat("crm", (0.46, 0.34, 0.38), 0.9)) for _ in range(12)]
    O["you"] = Boneco(M, you=True, s=0.80)
    # ---- the paper from very near
    st.set("perto", 6.0, 4.8, (0.80, 0.68, 0.52), (0.28, 0.36, 0.52))
    r = random.Random(4)
    fb = [mat("fib%d" % i, c, 0.95) for i, c in enumerate(((0.92, 0.88, 0.78), (0.84, 0.78, 0.66), (0.96, 0.93, 0.86)))]
    for i in range(46):
        a, x, z = r.uniform(-0.5, 0.5), r.uniform(-1.2, 1.2), r.uniform(0.10, 0.92)
        L = r.uniform(0.4, 0.8)
        tube("fb", [(x - L * math.cos(a), r.uniform(-0.12, 0.35), z - L * 0.35 * math.sin(a)), (x, r.uniform(-0.12, 0.35), z + r.uniform(-0.05, 0.05)), (x + L * math.cos(a), r.uniform(-0.12, 0.35), z + L * 0.35 * math.sin(a))], 0.046, fb[i % 3])
    O["fl"] = [prism("fl", [(0.10 * math.cos(k * PI / 3), 0.085 * math.sin(k * PI / 3)) for k in range(6)], 0.03, gra, (0, 0, 0), 0.006) for _ in range(22)]
    O["fp"] = [(-0.95 + 1.9 * ((i * 0.618) % 1), -0.24 - 0.02 * (i % 4), 0.80 + 0.14 * random.Random(i).random(), random.Random(i + 9).uniform(-1.2, 1.2)) for i in range(22)]
    O["p2"], O["r2"] = pencil(M), rubber(M, "rb", 2.6)
    O["c2"] = [tube("cb", [(-0.15, 0, 0), (0, 0, 0.04), (0.15, 0, -0.01)], 0.055, mat("crm2", (0.80, 0.46, 0.50), 0.9)) for _ in range(6)]
    # ---- bread
    st.set("pao", 6.0, 4.8, (0.60, 0.42, 0.27), (0.94, 0.74, 0.48))
    box("sh", (-0.10, 0.30, 1.32), (1.50, 0.03, 1.40), pap, 0.0), box("bd", (-0.10, 0.36, 1.30), (1.70, 0.07, 1.60), wood, 0.03)
    O["st"] = [(tube("s", [(x0, 0, z0), ((x0 + x1) / 2, 0, (z0 + z1) / 2), (x1, 0, z1)], 0.020, gra), (x0 + x1) / 2, (z0 + z1) / 2) for (x0, z0), (x1, z1) in [(p, q) for a, b in zip(star_pts(0, 0, 0.50)[:-1], star_pts(0, 0, 0.50)[1:]) for p, q in ((a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)), (((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b))]]
    for o, x, z in O["st"]:
        o.location = (-0.10, 0.275, 1.28)
    O["bd"] = bread(M)
    O["bc"] = [ball("bc", (0, 0, 0), 0.028, mat("crumb", (0.97, 0.88, 0.70), 0.95), 10) for _ in range(16)]
    O["man"] = Boneco(M, shirt=mat("coatb", (0.36, 0.24, 0.40), 0.9), skin=1, hair=3, long_hair=True, s=0.86)
    # ---- the lucky mistake
    st.set("mesa", 6.0, 4.8, (0.60, 0.42, 0.27), (0.44, 0.52, 0.66))
    box("tp", (0, 0.05, 0.62), (2.2, 0.9, 0.09), wood, 0.02)
    for x in (-0.95, 0.95):
        box("tl", (x, 0.05, 0.29), (0.11, 0.7, 0.58), wood, 0.02)
    O["b4"], O["r4"] = bread(M, "br4"), join("r4", [box("r0", (0, 0, 0), (0.36, 0.26, 0.20), mat("raw", (0.40, 0.28, 0.20), 0.8), 0.06)])
    O["m4"] = Boneco(M, shirt=mat("coatb", (0.36, 0.24, 0.40), 0.9), skin=1, hair=3, long_hair=True, s=1.45)
    O["ex"] = text("!", (0, 0, 0), 0.50, mat("qm", (1.0, 0.78, 0.14), 0.4, emit=(1, 0.65, 0.05), strength=0.4))
    return O


def scrub(u):
    """Where the rubber is while it wipes the drawing; u 0..1, from the top to the bottom."""
    return 0.55 * math.sin(u * PI * 9), lerp(0.62, -0.42, u)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "papel":
        y = t - T_ASK
        # drawn already; the rubber wipes it off; later the pencil draws it again
        u = smooth((t - 1.0) / 2.8) if y < 0 else 0.0
        back = smooth((y - 0.4) / 3.0) if y > 0 else 0.0
        x, z = scrub(u)
        n = len(O["cat"])
        tip = None
        for i, (o, cx, cz) in enumerate(O["cat"]):
            if y < 0:
                on = cz < z - 0.02 or u <= 0.0
                show(o, on)
            else:
                show(o, i < back * n)
                if i < back * n:
                    tip = (cx, cz)
        rub = 0 < u < 1
        put(O["ru"], (-0.15 + x, 0.14, 1.28 + z) if y < 0 and t < 3.9 else (0.78, -0.45, 0.15), (0, 0.25 * C(u * PI * 9) if rub else 0, 0.1), 0.95)
        if y > 0 and back < 1 and tip:
            put(O["pe"], (-0.15 + tip[0], 0.24, 1.28 + tip[1]), (0.55, 0.45, 0), 0.95)
        else:
            put(O["pe"], (0.50, -0.62, 0.075), (0, PI / 2, 0.25), 0.80)
        for i, o in enumerate(O["cr"]):
            r = random.Random(i)
            t0 = 1.2 + 2.4 * i / 12
            v = (t - t0) if y < 0 else 9
            xx, zz = scrub(smooth((t0 - 1.0) / 2.8))
            zf = 1.28 + zz - 2.2 * v * v
            put(o, (-0.15 + xx + 0.12 * (r.random() - 0.5) * min(v, 1), 0.10 - 0.25 * min(1, max(0, v)) * r.random(), max(0.045, zf)), (0, r.uniform(-1, 1), r.uniform(-1, 1)), 1.0 if v > 0 else 0.0)
        O["you"].set((0.84, -0.30, 0.03) if y < 0 else (0.88, -0.30, 0.03), -0.45, armL=(0.2, 0.2), armR=(0.2, 0.2), look=(0.30, 0.15), mouth="o" if y < 0 else "smile", brow=0.8, t=t, arrow=True)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "perto":
        a, b = t - T_FIBRA, t - T_GRUDA
        k = smooth((a - 0.5) / 3.2)
        px = lerp(-1.05, 1.05, k)
        put(O["p2"], (px, -0.26, 0.98 + 0.015 * S(t * 24) * (0 < k < 1)), (0, 0.45, 0), 1.35 * (1 - smooth((a - 4.4) / 0.4)))
        rx = lerp(-1.9, 1.9, smooth((b - 0.6) / 4.0)) if b > 0 else -2.6
        put(O["r2"], (rx + 0.10 * S(t * 11) * (abs(rx) < 1.6), -0.10, 1.28), (0, 0.06 * S(t * 11), 0), 1.0 if b > 0.05 else 0.0)
        for i, o in enumerate(O["fl"]):
            x, y_, z, an = O["fp"][i]
            on = px > x and a > 0.5
            took = b > 0 and rx - 0.30 > x
            if not took:
                put(o, (x, y_, z), (0, an, 0), 1.0 if on else 0.0)
            else:                                               # sticks to the rubber, then rolls up in a crumb
                j = i % 6
                put(o, (O["c2"][j].location.x + 0.05 * C(i), O["c2"][j].location.y - 0.055, O["c2"][j].location.z + 0.03 * S(i)), (0, an + t, 0), 0.55)
        for j, o in enumerate(O["c2"]):
            x0 = -1.0 + 0.36 * j
            v = max(0.0, (rx - 0.15 - x0) / 1.2)
            put(o, (x0 + 0.16 * min(1, v), -0.36, 1.02 + 0.42 * S(PI * min(1, v * 1.3)) * (v < 0.77) + 0.03), (0, 3 * min(1, v), 0.2 * j), smooth(v / 0.15) if b > 0 else 0.0)
        return {"pts": {"g": (0.70, -0.5, 1.12), "f": (-0.62, -0.5, 0.36), "b": (rx, -0.6, 1.72)}, "a": a, "b": b}
    if w == "pao":
        a = t - T_PAO
        u = smooth((a - 1.2) / 3.6)
        x, z = 0.48 * S(u * PI * 8), lerp(0.55, -0.50, u)
        for o, cx, cz in O["st"]:
            show(o, cz < z - 0.02 or u <= 0)
        put(O["bd"], (-0.10 + x, 0.10, 1.28 + z), (0, 0.2 * C(u * PI * 8), 0), 0.95)
        for i, o in enumerate(O["bc"]):
            r = random.Random(i)
            t0 = 1.3 + 3.3 * i / 16
            v = a - t0
            uu = smooth((t0 - 1.2) / 3.6)
            put(o, (-0.10 + 0.48 * S(uu * PI * 8) + 0.2 * (r.random() - 0.5) * min(1, max(0, v)), 0.02 - 0.3 * r.random() * min(1, max(0, v)), max(0.045, 1.28 + lerp(0.55, -0.50, uu) - 2.2 * max(0, v) ** 2)), None, 1.0 if v > 0 else 0.0)
        O["man"].set((0.88, -0.35, 0.03), -0.45, armL=(0.2, 0.2), armR=(0.2, 0.2), look=(0.30, 0.15), mouth="smile", brow=0.5, t=t, arrow=False)
        return {"pts": {}, "a": a}
    if w == "mesa":
        a = t - T_ERRO
        gr = smooth((a - 1.0) / 0.5)
        up = smooth((a - 1.7) / 0.6)
        b = O["m4"].set((0.0, 0.70, 0.03), 0.0, armL=(1.1 + 0.55 * gr + 0.35 * up, 0.25 - 0.30 * up), armR=(1.0, 0.15), look=(-0.30 * (1 - gr) + 0.20 * gr * (1 - up), -0.05), mouth="flat" if a < 1.8 else "o" if a < 3.4 else "laugh", brow=0.0 if a < 1.8 else 1.0, t=t, arrow=False)
        h = b.hand(0).translation
        put(O["b4"], (0.62, -0.15, 0.80), (0, 0, 0.2), 0.72)
        p = V((-0.62, -0.20, 0.77)).lerp(V((h.x, h.y - 0.16, h.z + 0.02)), smooth((a - 1.3) / 0.3))
        put(O["r4"], tuple(p), (0, 0, 0.3), 1.0)
        put(O["ex"], (0.50, 0.3, 2.10 + 0.03 * S(t * 6)), None, pop(a, 2.2, 0.3))
        return {"pts": {"b": (0.66, -0.4, 0.44), "r": (-0.62, -0.4, 0.44)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "papel":
        if row["y"] > 0:
            return ("LÁPIS OU CANETA?", None, GOLD, INK, 60)
        return ("ESFREGA, ESFREGA…", None, CREAM, INK, 58) if t < 3.8 else ("SUMIU!", None, TEAL, CREAM, 68) if row["g"] < 0.6 else (["ELA COME O RISCO?", "ELA PINTA DE BRANCO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 54)
    if w == "perto":
        return ("O RISCO É SÓ PÓZINHO", None, CREAM, INK, 54) if row["b"] < 0 else ("O GRAFITE GRUDA NELA", None, GOLD, INK, 54) if row["b"] < 3.0 else ("E SAI NAS MIGALHAS", None, TEAL, CREAM, 56)
    if w == "pao":
        return ("A BORRACHA ERA… PÃO!", None, GOLD, INK, 54)
    return ("1770: CADÊ O MEU PÃO?", None, CREAM, INK, 52) if row["a"] < 2.2 else ("PEGOU ERRADO. DEU CERTO!", None, GOLD, INK, 48)


EP = dict(
    end=END, title=("COMO A BORRACHA", "APAGA O LÁPIS?"), counter=counter, fstop=4.0,
    shots=[(0, "papel", (0, 0, 1.18), 4.0, -4, 6), (T_GUESS, "papel", (0, 0, 1.16), 3.9, 4, 6), (T_FIBRA, "papel", (0, 0, 1.16), 3.8, 2, 6), (T_FIBRA, "perto", (0, 0, 1.06), 3.9, -3, 7, "cut"), (T_GRUDA, "perto", (0, 0, 1.06), 3.8, 0, 7), (T_PAO, "perto", (0, 0, 1.06), 3.7, 3, 7), (T_PAO, "pao", (0, 0, 1.18), 4.0, -4, 6, "cut"), (T_ERRO, "pao", (0, 0, 1.16), 3.8, 3, 6),
           (T_ERRO, "mesa", (0, 0, 1.18), 3.9, -4, 7, "cut"), (T_ASK, "mesa", (0, 0, 1.18), 3.7, 3, 7), (T_ASK, "papel", (0, 0, 1.18), 4.0, 4, 6, "cut"), (T_CARD - 0.1, "papel", (0, 0, 1.18), 3.9, -3, 6), (T_CARD + 1.2, "papel", (0, 0, 0.80), 7.2, -3, 6)],
    caps=[(0.0, "ERROU? É SÓ APAGAR"), (1.6, "MAS PRA ONDE VAI O RISCO?", GOLD, INK), (T_GUESS, "VAI, CHUTA!"), (T_FIBRA, "O PAPEL, BEM DE PERTO"), (T_FIBRA + 2.8, "O GRAFITE FICA NAS FIBRAS", GOLD, INK), (T_GRUDA, "AÍ PASSA A BORRACHA"), (T_GRUDA + 3.0, "ELA LEVA O RISCO EMBORA", TEAL, CREAM), (T_PAO, "E ANTES DA BORRACHA?"), (T_PAO + 2.6, "MIOLO DE PÃO, SÉRIO!", TEAL, CREAM),
          (T_ERRO, "ELE FOI PEGAR O PÃO…"), (T_ERRO + 2.2, "É O QUE ELE CONTAVA", TEAL, CREAM), (T_ASK, "VOCÊ ESCREVE COM O QUÊ?")],
    tags=[(T_FIBRA + 0.6, T_GRUDA, "f", "FIBRAS DO PAPEL", CREAM, INK, 0, 26), (T_FIBRA + 3.4, T_GRUDA, "g", "GRAFITE", GOLD, INK, 0, 26), (T_ERRO + 0.3, T_ERRO + 2.2, "b", "PÃO", CREAM, INK, 0, 26), (T_ERRO + 0.3, T_ERRO + 1.2, "r", "BORRACHA", CREAM, INK, 0, 26)],
    card=(T_CARD, [(GOLD, "O GRAFITE É UM PÓ", "preso nas fibras do papel"), (TEAL, "ELE GRUDA NA BORRACHA", "e sai nas migalhas"), (RED, "ANTES SE USAVA PÃO", "miolo mesmo")], "PRÓXIMO: POR QUE OS ANOS PASSAM MAIS RÁPIDO?"),
    cues=[(1.1, "squeak.wav", 0.25), (1.9, "squeak.wav", 0.25), (2.7, "squeak.wav", 0.25), (3.8, "ding.wav", 0.35), (T_GUESS + 0.7, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_FIBRA + 0.6, "dig.wav", 0.15), (T_FIBRA + 2.8, "ding.wav", 0.3), (T_GRUDA + 0.7, "squeak.wav", 0.3), (T_GRUDA + 2.0, "squeak.wav", 0.3), (T_GRUDA + 3.2, "puff.wav", 0.3),
          (T_PAO + 0.2, "boing.wav", 0.3), (T_PAO + 1.4, "squeak.wav", 0.2), (T_PAO + 3.0, "squeak.wav", 0.2), (T_ERRO + 1.3, "clonk.wav", 0.3), (T_ERRO + 2.2, "ding.wav", 0.4), (T_ERRO + 3.4, "sparkle.wav", 0.25), (T_ASK, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

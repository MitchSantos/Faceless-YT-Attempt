"""CuboLab EP75: "O soluço que durou 68 anos". The farmer is a made-up cube person, not a likeness. Facts and sources: docs/explainer/SLATE3.md."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 41.5
T_HOW, T_COUNT, T_WHY, T_STOP, T_CARD = 6.6, 17.4, 24.4, 30.2, 36.4
HOOK = [0.12, 0.95, 1.75, 2.5, 3.2, 3.85, 4.45, 5.0, 5.5, 6.0]  # the hiccups of the first shot, quicker and quicker
SOUP = [0.5 + 0.9 * i for i in range(8)]                         # ... at the table
ROW = [0.6 + 0.42 * i for i in range(12)]                        # ... of the people in a row


def jolt(t, ts, d=0.34):
    """0..1: how high a hiccup lifts the body right now."""
    k = 0.0
    for q in ts:
        if q <= t < q + d:
            k = max(k, math.sin(PI * (t - q) / d))
    return k


class Farmer:
    def __init__(self, M, s):
        self.h = tint("fhair", 0.0, True)
        ov = mat("overall", (0.24, 0.38, 0.62))
        self.b = Boneco(M, mat("fshirt", (0.86, 0.36, 0.28)), 2, self.h, ov, s=s)
        b, st = self.b, mat("straw", (0.90, 0.74, 0.42), 0.8)
        for o in (lathe("brim", [(0.001, 0.02), (0.20, 0.02), (0.38, -0.005), (0.40, 0.012), (0.20, 0.05), (0.001, 0.05)], st, (0, 0.01, 0.415), 40), lathe("crown", [(0.205, 0.0), (0.195, 0.13), (0.15, 0.175), (0.001, 0.18)], st, (0, 0.01, 0.44), 40), ring("band", (0, 0.01, 0.475), 0.205, 0.018, mat("fband", (0.62, 0.28, 0.20)))):
            o.parent = b.head
        for o in (box("bib", (0, -0.118, 0.14), (0.24, 0.03, 0.24), ov, 0.012), box("sa", (-0.09, -0.112, 0.30), (0.045, 0.03, 0.16), ov, 0.008), box("sb", (0.09, -0.112, 0.30), (0.045, 0.03, 0.16), ov, 0.008)):
            o.parent = b.body

    def set(self, *a, grey=0.0, **k):
        c = [lerp(p, q, grey) for p, q in zip((0.24, 0.13, 0.07), (0.86, 0.85, 0.82))]
        for o in self.b.hair + self.b.brow:
            o.color = (*c, 1)
        return self.b.set(*a, **k)


def build(st):
    M = st.M
    O = {}
    # ---- the farm
    st.set("fazenda", 6.2, 5.0, (0.44, 0.56, 0.28), (0.46, 0.66, 0.80))
    red, wh = mat("barn", (0.72, 0.22, 0.17)), mat("barnw", (0.93, 0.90, 0.84))
    prism("barn", [(-1.0, 0), (1.0, 0), (1.0, 1.35), (0.62, 1.95), (0, 2.25), (-0.62, 1.95), (-1.0, 1.35)], 1.1, red, (-1.25, 1.35, 0.03), 0.03)
    for a, b in (((-1.08, 1.30), (-0.68, 2.00)), ((-0.68, 2.00), (0, 2.34)), ((0, 2.34), (0.68, 2.00)), ((0.68, 2.00), (1.08, 1.30))):
        tube("rf", [(a[0] - 1.25, 0.76, a[1]), (b[0] - 1.25, 0.76, b[1])], 0.055, wh)
    box("door", (-1.25, 0.79, 0.52), (0.80, 0.05, 0.98), wh, 0.02)
    box("door2", (-1.25, 0.765, 0.52), (0.66, 0.05, 0.84), red, 0.02)
    box("dx", (-1.25, 0.745, 0.52), (0.98, 0.04, 0.07), wh, 0.01).rotation_euler = (0, 0.90, 0)
    box("dy", (-1.25, 0.740, 0.52), (0.98, 0.04, 0.07), wh, 0.01).rotation_euler = (0, -0.90, 0)
    for i in range(5):
        box("fp", (0.35 + 0.55 * i, 1.15, 0.35), (0.09, 0.07, 0.66), wh, 0.02)
    for z in (0.28, 0.52):
        box("fr", (1.5, 1.10, z), (2.6, 0.05, 0.08), wh, 0.015)
    hay = mat("hay", (0.88, 0.70, 0.36), 0.9)
    cyl("hay", (1.65, 0.45, 0.42), 0.40, 0.62, hay, 40, (0, PI / 2, 0.5))
    O["f"] = Farmer(M, 1.75)
    O["you"] = Boneco(M, you=True, s=1.25)
    # ---- inside the chest
    st.set("peito", 5.8, 4.6, (0.90, 0.72, 0.62), (0.44, 0.26, 0.34))
    box("skin", (0, 0.62, 2.0), (3.5, 0.10, 3.7), mat("inn", (0.70, 0.34, 0.34)), 0.05)
    for x in (-1.82, 1.82):
        box("side", (x, 0.25, 2.0), (0.20, 0.95, 3.75), mat("cskin", (0.86, 0.60, 0.44)), 0.09)
    for i in range(4):
        for s in (-1, 1):
            tube("rib", bez([(s * 1.68, 0.30, 1.35 + 0.47 * i), (s * 1.40, 0.50, 1.42 + 0.47 * i), (s * 0.55, 0.55, 1.62 + 0.47 * i)], 14), 0.055, mat("bone", (0.93, 0.89, 0.80)))
    lung, pipe = mat("lung", (0.93, 0.56, 0.56)), glass("pipe", (0.86, 0.93, 0.98), 0.30)
    O["lung"] = [blob("lu", (0, 0, 0), (0.52, 0.30, 0.74), lung, 40) for _ in (0, 1)]
    tube("wp", [(0, 0.02, 4.4), (0, 0.02, 2.95)], 0.23, pipe, res=8)
    for s in (-1, 1):
        tube("wb", bez([(0, 0.02, 2.95), (s * 0.22, 0.02, 2.75), (s * 0.55, 0.02, 2.52)], 14), 0.11, pipe, res=8)
    O["gate"] = []
    for s in (-1, 1):
        g = empty("gt", (s * 0.26, 0.02, 3.42))
        o = prism("gp", [(0, -0.055), (-s * 0.25, -0.03), (-s * 0.25, 0.03), (0, 0.055)], 0.40, M["dark"], (0, 0, 0), 0.015)
        o.parent = g
        O["gate"].append((g, s))
    box("gf", (0.40, 0.02, 3.42), (0.24, 0.5, 0.26), mat("gfr", (0.95, 0.68, 0.18)), 0.05), box("gf", (-0.40, 0.02, 3.42), (0.24, 0.5, 0.26), mat("gfr", (0.95, 0.68, 0.18)), 0.05)
    dm = [(1.62 * math.sin(q), math.cos(q)) for q in [0.001 + (PI / 2) * k / 24 for k in range(25)]]
    O["dia"] = lathe("dia", [(r, z) for r, z in dm] + [(r - 0.06 if r > 0.06 else 0.001, z - 0.10) for r, z in reversed(dm)], mat("dia", (0.78, 0.20, 0.20), 0.4), seg=64)
    O["air"] = [ball("air", (0, 0, 0), 0.065, mat("airm", (0.42, 0.78, 0.98), emit=(0.25, 0.62, 0.95), strength=0.5, clay=0), 14) for _ in range(26)]
    # ---- the soup
    st.set("mesa", 5.6, 4.2, (0.86, 0.76, 0.60), (0.56, 0.42, 0.30))
    O["f2"] = Farmer(M, 1.75)
    box("tb", (0, -0.62, 0.74), (3.2, 1.0, 0.12), M["shelf"], 0.03)
    # he stands on a small crate, so that his face clears the plate
    box("cr", (0, 0.10, 0.12), (1.02, 0.66, 0.20), M["shelf"], 0.02)
    box("cr", (0, 0.10, 0.25), (1.10, 0.74, 0.06), M["shelf"], 0.015)
    for x in (-1.4, 1.4):
        box("tl", (x, -0.62, 0.36), (0.14, 0.8, 0.70), M["shelf"], 0.02)
    lathe("plate", [(0, 0), (0.24, 0), (0.42, 0.14), (0.50, 0.26), (0.45, 0.26), (0.36, 0.16), (0, 0.06)], mat("bowlw", (0.93, 0.92, 0.88), 0.3), (0, -0.78, 0.80), 48)
    sm = mat("soup", (0.92, 0.48, 0.16), 0.25)
    O["soup"] = lathe("soup", [(0.45, 0.0), (0.42, 0.012), (0, 0.012)], sm, (0, -0.78, 1.03), 48)
    O["drop"] = [ball("sd", (0, 0, 0), 0.055, sm, 14) for _ in range(12)]
    O["cal"] = join("cal", [box("cb", (0, 0, 0), (0.80, 0.06, 0.84), M["white"], 0.03), box("ct", (0, -0.02, 0.33), (0.80, 0.07, 0.20), M["red"] if "red" in M else mat("calr", (0.86, 0.22, 0.18)), 0.02)] + [box("cd", (-0.27 + 0.18 * (i % 4), -0.035, 0.12 - 0.17 * (i // 4)), (0.12, 0.02, 0.11), mat("cald", (0.72, 0.74, 0.76)), 0.01) for i in range(12)])
    O["cal"].location = (1.02, 1.98, 2.36)
    # ---- nobody knows
    st.set("fila", 5.8, 4.4, (0.86, 0.74, 0.58), (0.20, 0.42, 0.47))
    O["row"] = [Boneco(M, i, (0, 3, 1)[i], (1, 0, 3)[i], i, s=1.35, long_hair=i == 1) for i in range(3)]
    O["q"] = text("?", (0, 0, 0), 1.7, mat("qm", (0.95, 0.68, 0.18)), extrude=0.10) if "extrude" in text.__code__.co_varnames else text("?", (0, 0, 0), 1.7, mat("qm", (0.95, 0.68, 0.18)))
    return O


def chest(a):
    """(diaphragm down, air speed, gate shut) at a seconds into the chest shot."""
    if a < 6.9:
        d = smooth((a - 2.2) / 0.14) * (1 - smooth((a - 6.2) / 0.5))
        air = smooth((a - 3.3) / 0.2) * (1 - smooth((a - 5.35) / 0.1))
        g = smooth((a - 5.4) / 0.06) * (1 - smooth((a - 6.2) / 0.4))
        return d, air, g
    u = (a - 6.9) % 1.05
    return smooth(u / 0.08) * (1 - smooth((u - 0.52) / 0.3)), smooth((u - 0.04) / 0.05) * (1 - smooth((u - 0.32) / 0.04)), smooth((u - 0.34) / 0.05) * (1 - smooth((u - 0.70) / 0.2))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "fazenda":
        end = t >= T_STOP
        a = t - T_STOP
        if not end:
            j = jolt(t, HOOK)
            g = smooth((t - 0.6) / 5.6)
            O["f"].set((0.25, -0.35, 0.03), 0.10 * S(t * 0.7), grey=g, hop=0.16 * j, squash=1 + 0.10 * j, armL=(0.2 + 0.8 * j, 0.15 + 0.9 * j), armR=(0.2 + 0.8 * j, 0.15 + 0.9 * j), mouth="o" if j > 0.05 else "flat", eyes=1.25 if j > 0.05 else 1.0, brow=1.0 * j, look=(0, 0.25 * j), t=None if j > 0.05 else t)
            O["you"].set((9, 9, -9), s=0.0)
            return {"pts": {"h": (0.95, -0.7, 2.18)}, "year": 1922 + round(68 * min(1.0, max(0.0, (t - 0.5) / 5.6)))}
        hic = jolt(a, [3.7, 4.9], 0.34)
        O["f"].set((-0.45, -0.35, 0.03), 0.0 if a < 3.6 else 0.75 * smooth((a - 3.9) / 0.3), grey=1.0, armL=(0.2, 0.12), armR=(0.2, 0.12), mouth="flat" if a < 1.6 else "smile" if a < 3.9 else "o", brow=0.6 if a > 0.8 else 0.0, look=(0.35 * S(a * 2.4) * (a < 1.8), 0.05), t=t)
        O["you"].set((lerp(2.6, 1.02, smooth((a - 1.9) / 1.3)), -0.75, 0.03), -PI / 2 * (1 - smooth((a - 3.1) / 0.3)) * (a < 3.4), walk=(2.6 - lerp(2.6, 1.02, smooth((a - 1.9) / 1.3))) / 1.25 if 1.9 < a < 3.2 else None, hop=0.18 * hic, squash=1 + 0.10 * hic, armL=(0.3 + 0.9 * hic, 0.15 + 0.9 * hic), armR=(0.3 + 0.9 * hic, 0.15 + 0.9 * hic), mouth="o" if hic > 0.05 else "smile" if a < 3.7 else "flat", brow=hic, eyes=1.2 if hic > 0.05 else 1.0, t=None if hic > 0.05 else t, s=1.0 if a > 1.8 else 0.0)
        return {"pts": {"y": (1.05, -1.0, 2.02)}, "end": True, "a": a}
    if w == "peito":
        a = t - T_HOW
        d, air, g = chest(a)
        br = 0.5 + 0.5 * S(a * 2.4) if a < 2.2 else 0.5
        h = lerp(0.62 - 0.14 * br * (a < 2.2), 0.14, d)
        put(O["dia"], (0, 0.05, 0.72), s=(1, 0.42, h))
        for o, s in zip(O["lung"], (-1, 1)):
            z1 = 1.0 + 0.30 * d + 0.06 * br * (a < 2.2)
            put(o, (s * 0.70, 0.02, 2.62 - 0.74 * z1), (0, s * 0.10, 0), (1 + 0.10 * d, 1 + 0.1 * d, z1))
        for (q, s) in O["gate"]:
            q.rotation_euler = (0, s * lerp(-1.25, 0.0, g), 0)
        for i, o in enumerate(O["air"]):
            u = (t * 1.9 + i / 26) % 1.0
            s = 1 if i % 2 else -1
            z = 4.5 - 2.6 * u
            x = 0.10 * S(i * 2.2) if z > 2.95 else s * (0.62 * smooth((2.95 - z) / 0.55)) + 0.08 * S(i * 2.2)
            put(o, (x, -0.18 if z > 2.5 else -0.36, z), s=air * min(1, 7 * u, 6 * (1 - u)) * 1.1)
        return {"pts": {"d": (1.0, -0.6, 0.72), "g": (1.05, -0.3, 3.42), "hic": (0, -0.3, 3.92)}, "d": d, "air": air, "g": g, "a": a}
    if w == "mesa":
        a = t - T_COUNT
        j = jolt(a, SOUP)
        sp = 0.5 + 0.5 * S(a * 2 * PI / 0.9 - 1.2)
        O["f2"].set((0, 0.10, 0.28), 0.0, grey=0.45, hop=0.13 * j, squash=1 + 0.09 * j, armL=(0.75, 0.05), armR=(1.15 + 0.5 * sp, -0.10), mouth="o" if j > 0.05 else "sad" if a > 3.0 else "flat", eyes=1.25 if j > 0.05 else 1.0, brow=j - 0.3 * (a > 3), look=(0, 0.2 * j - 0.12), t=None if j > 0.05 else t)
        O["soup"].scale = (1, 1, 1 + 4 * j)
        for i, o in enumerate(O["drop"]):
            q = max([x for x in SOUP if x <= a], default=-9)
            f = a - q - 0.05
            an, v = i * 2.4 + q, 0.7 + 0.25 * S(i * 3 + q)
            z = 1.08 + (1.9 + 0.5 * S(i * 1.7)) * f - 5.2 * f * f
            put(o, (v * C(an) * f * 1.5, -0.78 + 0.5 * v * S(an) * f, z), s=1.0 if 0 < f < 0.75 and z > 0.84 else 0.0)
        O["cal"].rotation_euler = (0, 0.03 * S(a * 7), 0)
        return {"pts": {"h": (-0.92, -0.9, 2.30)}, "n": 430 * smooth(a / 4.2), "a": a}
    if w == "fila":
        a = t - T_WHY
        for i, b in enumerate(O["row"]):
            j = jolt(a, ROW[i::3])
            b.set(((i - 1) * 1.12, -0.35 - 0.15 * (i == 1), 0.03), 0.15 * (1 - i), hop=0.15 * j, squash=1 + 0.09 * j, armL=(0.2 + 0.7 * j, 0.12 + 0.8 * j + (0.75 if a > 3.2 else 0) * (1 - j)), armR=(0.2 + 0.7 * j, 0.12 + 0.8 * j + (0.75 if a > 3.2 else 0) * (1 - j)), mouth="o" if j > 0.05 else "flat", brow=0.8 if j > 0.05 or a > 3.2 else 0.2, eyes=1.2 if j > 0.05 else 1.0, tilt=0.12 * S(t + i) * (a > 3.2), t=None if j > 0.05 else t)
        put(O["q"], (0, 0.4, 2.45 + 0.05 * S(t * 2)), (O["q"].rotation_euler.x, 0, 0.30 * S(t * 1.4)), pop(a, 1.2, 0.4))
        return {"pts": {}, "a": a}
    return {}


def state(a):
    d, air, g = chest(a)
    return "hic" if g > 0.5 else "air" if air > 0.5 else "pull" if d > 0.5 and a < 6.9 else "calm" if a < 2.2 else "again"


STATE = dict(hic=("HIC!", None, RED, CREAM, 80), air=("O AR ENTRA", None, NAVY, CREAM), pull=("TRANCO!", None, GOLD, INK), calm=("RESPIRANDO NORMAL", None), again=("DE NOVO…", None))


def steady(a):
    """The word for this moment; one that would flash for a picture or two gives way to the next one."""
    k = state(a)
    return state(a + 0.095) if state(a - 0.095) != k and state(a + 0.095) != k else k


def counter(t, row):
    w = row["set"]
    if w == "fazenda":
        if row.get("end"):
            return ("1990: SILÊNCIO", None, TEAL, CREAM) if row["a"] < 3.7 else ("AH, NÃO…", None, RED, CREAM)
        return (f"ANO: {row['year']}", "SEM PARAR DESDE 1922", CREAM if row["year"] < 1990 else RED, INK if row["year"] < 1990 else CREAM, 76)
    if w == "peito":
        return STATE[steady(row["a"])]
    if w == "mesa":
        n = row["n"]
        return (f"{n:.0f} MILHÕES DE SOLUÇOS", None, CREAM, INK, 56) if n < 429 else ("CERCA DE 430 MILHÕES", "DE SOLUÇOS", RED, CREAM)
    return ("PRA QUE SERVE?", None) if row["a"] < 3.0 else ("MISTÉRIO", None, GOLD, INK)


EP = dict(
    end=END, title=("O SOLUÇO QUE", "DUROU 68 ANOS"), counter=counter, fstop=3.2,
    shots=[(0, "fazenda", (0, 0, 1.45), 5.9, -4, 6), (T_HOW, "fazenda", (0.1, 0, 1.45), 5.3, 3, 6), (T_HOW, "peito", (0, 0, 2.25), 7.2, -5, 4, "cut"), (T_HOW + 5.2, "peito", (0, 0, 2.25), 6.8, 0, 4), (T_COUNT, "peito", (0, 0, 2.25), 6.9, 5, 4),
           (T_COUNT, "mesa", (0, 0, 1.65), 5.8, -4, 8, "cut"), (T_WHY, "mesa", (0, 0, 1.65), 5.3, 4, 8), (T_WHY, "fila", (0, 0, 1.55), 6.6, -5, 6, "cut"), (T_STOP, "fila", (0, 0, 1.55), 6.2, 4, 6),
           (T_STOP, "fazenda", (0.05, 0, 1.45), 5.9, 4, 6, "cut"), (T_CARD - 0.1, "fazenda", (0.05, 0, 1.45), 5.7, 0, 6), (T_CARD + 1.2, "fazenda", (0.05, 0, 0.75), 8.4, 0, 6)],
    caps=[(0.0, "ISTO COMEÇOU EM 1922"), (2.4, "E NÃO PAROU MAIS", GOLD, INK), (4.6, "RECORDE MUNDIAL DE SOLUÇO", RED, CREAM), (T_HOW, "O QUE ACONTECE LÁ DENTRO?"), (T_HOW + 2.2, "O DIAFRAGMA DÁ UM TRANCO", GOLD, INK), (T_HOW + 3.4, "O AR ENTRA CORRENDO…"), (T_HOW + 5.4, "…E A GARGANTA FECHA: HIC!", RED, CREAM), (T_HOW + 7.2, "TUDO DE NOVO, E DE NOVO…"),
          (T_COUNT, "AGORA IMAGINA TOMAR SOPA"), (T_COUNT + 3.0, "UNS 12 POR MINUTO, POR 68 ANOS", GOLD, INK), (T_WHY, "E PRA QUE SERVE O SOLUÇO?"), (T_WHY + 3.0, "NINGUÉM SABE AO CERTO", GOLD, INK), (T_STOP, "UM DIA ELE PAROU SOZINHO"), (T_STOP + 3.7, "…", RED, CREAM), (T_STOP + 4.4, "QUAL TRUQUE FUNCIONA COM VOCÊ?", GOLD, INK)],
    tags=[*[(q, q + 0.40, "h", "HIC!", RED, CREAM, 0, 46) for q in HOOK], (T_HOW + 0.5, T_COUNT, "d", "DIAFRAGMA", GOLD, INK, 0, 32), (T_HOW + 0.8, T_COUNT, "g", "GARGANTA", CREAM, INK, 0, 32), *[(T_COUNT + q, T_COUNT + q + 0.40, "h", "HIC!", RED, CREAM, 0, 46) for q in SOUP if q < T_WHY - T_COUNT - 0.3], *[(T_STOP + q, T_STOP + q + 0.5, "y", "HIC!", RED, CREAM, 0, 46) for q in (3.7, 4.9)]],
    card=(T_CARD, [(RED, "68 ANOS SEM PARAR", "Charles Osborne, EUA, de 1922 a 1990"), (GOLD, "TRANCO + AR + GARGANTA", "o diafragma puxa, a garganta fecha"), (TEAL, "PRA QUE SERVE?", "ninguém sabe ao certo")], "PRÓXIMO: QUANTO VOA A ABELHA POR 1 POTE DE MEL?"),
    cues=[*[(q, "boing.wav", 0.5) for q in HOOK], (T_HOW, "zip-up.wav", 0.35), (T_HOW + 2.2, "clonk_big.wav", 0.5), (T_HOW + 3.3, "wind_mighty.wav", 0.20), (T_HOW + 5.42, "iron_gate.wav", 0.3), (T_HOW + 5.42, "boing.wav", 0.5), *[(T_HOW + 6.9 + 1.05 * i + 0.36, "boing.wav", 0.42) for i in range(4)], *[(T_COUNT + q, "boing.wav", 0.42) for q in SOUP[:7]], *[(T_COUNT + q + 0.1, "splash.wav", 0.12) for q in SOUP[:7]],
          *[(T_WHY + q, "boing.wav", 0.32) for q in ROW], (T_WHY + 1.2, "ding.wav", 0.4), (T_STOP, "sparkle.wav", 0.4), (T_STOP + 3.7, "boing.wav", 0.55), (T_STOP + 4.9, "boing.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

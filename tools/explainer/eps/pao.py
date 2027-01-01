"""CuboLab EP103: "Por que o pão cai com a manteiga pra baixo?" (only time for half a turn). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_VOTE, T_SLOW, T_WHY, T_TEST, T_HIGH, T_FALL, T_TOP, T_CARD = 3.6, 6.6, 14.2, 19.8, 26.4, 28.4, 32.4, 36.8
TH = 0.085                                                      # how thick the slice is (for one unit of width)


def slice_(name, M, butter=True):
    """A slice of toast one unit wide, lying flat with its buttered side up."""
    P = [(-0.42, -0.46), (0.42, -0.46), (0.45, 0.10), (0.50, 0.22), (0.47, 0.38), (0.34, 0.46), (0.0, 0.48), (-0.34, 0.46), (-0.47, 0.38), (-0.50, 0.22), (-0.45, 0.10)]
    q = [prism("s0", P, 0.17, mat("crust", (0.56, 0.29, 0.11), 0.7), bevel=0.05), prism("s1", [(x * 0.86, z * 0.86) for x, z in P], 0.185, mat("crumb", (0.93, 0.74, 0.44), 0.8), bevel=0.02),
         prism("s3", [(x * 0.80, z * 0.80) for x, z in P], 0.03, mat("toasted", (0.52, 0.27, 0.12), 0.8), (0, 0.085, 0), 0.0)]
    if butter:
        q.append(prism("s2", [(x * 0.74 + 0.02 * math.sin(9 * z), z * 0.74) for x, z in P], 0.06, mat("butter", (1.0, 0.80, 0.12), 0.25), (0, -0.095, 0), 0.028))
    o = merge(name, q)
    o.rotation_euler = (-PI / 2, 0, 0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    return o


def table(M, x0, x1, h, d=1.5):
    w = mat("wood", (0.60, 0.36, 0.20), 0.5)
    box("tt", ((x0 + x1) / 2, 0, h - 0.05), (x1 - x0, d, 0.10), w, 0.03)
    for x in (x0 + 0.12, x1 - 0.14):
        for y in (-d / 2 + 0.14, d / 2 - 0.14):
            box("tl", (x, y, (h - 0.10) / 2 + 0.015), (0.10, 0.10, h - 0.10), w, 0.02)


def drop(t, t0, d, H, w, turns):
    """The way of a slice (w wide) off a table with its edge at x 0: (place, angle, 0..1 of the fall)"""
    k = (t - t0) / d
    if k < 0.30:
        return V((lerp(-0.62, 0.02, smooth(max(0.0, k) / 0.30)), 0, H + TH * w)), 0.0, 0.0
    u = min(1.0, (k - 0.30) / 0.70)
    return V((0.02 + 0.52 * u ** 0.8, 0, H + TH * w - (H - 0.03) * u * u)), 2 * PI * turns * u ** 0.9, u


def build(st):
    M = st.M
    O = {}
    gold = mat("spl", (1.0, 0.80, 0.22), 0.25)
    # ---- the breakfast table
    st.set("mesa", 5.6, 4.4, (0.80, 0.70, 0.60), (0.94, 0.66, 0.42))
    table(M, -1.75, 0.0, 1.0)
    O["pao"] = slice_("pao", M)
    lathe("pl", [(0.0, 0.0), (0.20, 0.0), (0.34, 0.05), (0.33, 0.07), (0.19, 0.02), (0.0, 0.02)], M["white"], (-1.12, 0.20, 1.0), 48)
    lathe("mug", [(0.0, 0.0), (0.12, 0.0), (0.13, 0.26), (0.11, 0.26), (0.10, 0.03), (0.0, 0.03)], M["accent"], (-1.50, -0.30, 1.0), 36)
    O["spl"] = blob("spl", (0, 0, 0), (0.30, 0.26, 0.022), gold, 28)
    O["bit"] = [ball("bi", (0, 0, 0), 0.035, gold, 12) for _ in range(9)]
    O["you"] = Boneco(M, you=True, s=1.5)
    # ---- does the butter pull it down?
    st.set("balanca", 5.6, 4.4, (0.72, 0.60, 0.50), (0.34, 0.52, 0.56))
    lathe("bb", [(0.0, 0.0), (0.55, 0.0), (0.50, 0.10), (0.10, 0.20), (0.07, 1.90), (0.0, 1.95)], M["dark"], (0, 0.25, 0.03), 40)
    O["beam"] = join("beam", [box("be", (0, 0, 0), (2.3, 0.10, 0.10), mat("brass", (0.86, 0.62, 0.24), 0.3), 0.03), ball("bk", (0, 0, 0), 0.12, M["accent"], 24)])
    O["pan"] = []
    for i in range(2):
        q = [lathe("pn", [(0.0, 0.0), (0.46, 0.03), (0.50, 0.10), (0.47, 0.10), (0.43, 0.05), (0.0, 0.03)], mat("pan", (0.90, 0.80, 0.62), 0.3), (0, 0, -1.0), 44)]
        q += [tube("st", [(0, 0, 0), (0.48 * math.cos(a), 0.48 * math.sin(a), -0.90)], 0.010, M["dark"]) for a in (0.5, 2.6, 4.7)]
        q.append(put(slice_("bs", M, False), (0, 0, -0.90), (0, 0, 0.3), 0.62) if i == 0 else box("bc", (0, 0, -0.90), (0.17, 0.17, 0.13), gold, 0.02))
        O["pan"].append(join("pan%d" % i, q))
    # ---- a hundred slices
    st.set("cem", 5.2, 5.6, (0.44, 0.56, 0.62), (0.30, 0.40, 0.60))
    base = slice_("cb", M)
    O["cem"] = [copy(base) for _ in range(100)]
    O["base"] = base
    g = random.Random(4)
    down = [True] * 62 + [False] * 38
    g.shuffle(down)
    O["down"], O["jit"] = down, [(g.uniform(-0.3, 0.3), g.uniform(0, 1)) for _ in range(100)]
    # ---- a table three metres high
    st.set("alta", 5.6, 4.4, (0.60, 0.70, 0.52), (0.52, 0.72, 0.86))
    table(M, -1.75, 0.0, 2.45, 1.3)
    for k in range(7):
        box("ld", (-0.95, -0.72 - 0.04 * (6 - k), 0.30 + 0.32 * k), (0.42, 0.05, 0.05), M["accent"], 0.012)
    for x in (-1.16, -0.74):
        tube("lr", [(x, -0.98, 0.03), (x, -0.70, 2.42)], 0.030, M["accent"])
    O["pao2"] = slice_("pao2", M)
    O["you2"] = Boneco(M, you=True, s=1.3)
    return O


def splat(O, p, a):
    put(O["spl"], (p.x, p.y, 0.045), None, (pop(a, 0.0, 0.25) * 1.05,) * 2 + (1.0,) if a > 0 else 0.0)
    for i, o in enumerate(O["bit"]):
        b, r = i * 2 * PI / 9 + 0.3, 0.30 + 0.06 * (i % 3)
        u = min(1.0, a / 0.35)
        put(o, (p.x + (0.12 + r * u) * math.cos(b), p.y + (0.12 + r * u) * math.sin(b), 0.045 + 0.9 * u * (1 - u)), None, 1.0 if a > 0 else 0.0)


def pose(st, O, t):
    w = st.name
    S = math.sin
    if w == "mesa":
        t0, d = (0.0, 1.5) if t < T_SLOW else (T_SLOW + 0.4, 5.2)
        p, an, u = drop(t, t0, d, 1.0, 0.56, 0.5)
        put(O["pao"], p, (0, an, 0), 0.56)
        splat(O, p, t - t0 - d)
        a = t - t0 - d
        oh = a > 0
        O["you"].set((0.92, 0.62, 0.03), -0.45, armL=(2.3, 0.35) if oh else (1.2, 0.2), armR=(2.3, 0.35) if oh else (0.9, 0.2), look=(-0.30, -0.34), mouth="o" if u > 0.05 else "smile", brow=1.0 if u > 0.05 else 0.0, eyes=1.2 if oh else 1.0, t=t, arrow=t < 3.0)
        if t >= T_SLOW:
            O["you"].hide()
        return {"pts": {"p": tuple(p + V((0, -0.3, 0.45))), "s": (0.55, -0.4, 0.42)}, "deg": 180 * min(1.0, max(0.0, an / PI)), "a": a}
    if w == "balanca":
        a = t - T_WHY
        tl = 0.16 * smooth((a - 0.5) / 0.9) + 0.02 * S(6 * a) * math.exp(-1.2 * max(0.0, a - 1.4)) * (a > 1.4)
        put(O["beam"], (0, 0.25, 1.98), (0, -tl, 0))
        pts = {}
        for i, sx in enumerate((-1, 1)):
            q = V((sx * 1.08 * math.cos(tl), 0.25, 1.98 - (-sx) * 1.08 * math.sin(tl)))
            put(O["pan"][i], q, (0, 0.03 * S(2 * a + i), 0))
            pts["ab"[i]] = (q.x, q.y - 0.5, q.z - 0.55)
        return {"pts": pts, "a": a}
    if w == "cem":
        a = t - T_TEST
        n = 0
        for i, o in enumerate(O["cem"]):
            c, r = i % 10, i // 10
            dn, (rz, q) = O["down"][i], O["jit"][i]
            u = min(1.0, max(0.0, (a - 0.2 - 0.030 * i) / 0.5))
            n += dn and u >= 1
            z = lerp(2.6, 0.03 + TH * 0.27, u * u)
            put(o, ((c - 4.5) * 0.300, (4.5 - r) * 0.335 - 0.05, z), (0, (PI if dn else 2 * PI) * u, rz * 0.5), 0.27 if u > 0 else 0.0)
        show(O["base"], False)
        return {"pts": {}, "n": n, "a": a}
    if w == "alta":
        top = t > T_TOP
        p, an, u = drop(t, T_FALL, 2.6, 2.45, 0.52, 1.0)
        a = t - T_FALL - 2.6
        if top:
            q = t - T_TOP
            Y = O["you2"].set((-0.36, -0.56, 2.45 - 0.30 * 1.3 + 0.03), 0.25 + 0.05 * S(q * 1.3), legs=(0.85 + 0.22 * S(q * 3.4), 0.85 - 0.22 * S(q * 3.4)), armR=(1.55 + 0.15 * S(q * 2.6), -0.30), armL=(0.5, 0.3), look=(0.1 + 0.10 * S(q * 1.3), -0.06 + 0.09 * S(q * 2.6 + 0.5)), mouth="laugh" if (q * 1.6) % 1 < 0.5 else "smile", t=t, arrow=False)
            h = Y.hand(1, (0, 0, -0.40)).translation
            put(O["pao2"], (h.x + 0.02, h.y - 0.12, h.z + 0.10), (0.5, 0.1, 0.2), 0.40)
        else:
            put(O["pao2"], p, (0, an, 0), 0.52)
            ok = a > 0
            O["you2"].set((1.02, 0.55, 0.03), -0.45, armL=(2.5, 0.4) if ok else (0.4, 0.2), armR=(2.5, 0.4) if ok else (0.4, 0.2), look=(-0.35, 0.35 * (1 - u)), mouth="laugh" if ok else "o", brow=0.8, hop=0.16 * abs(S(a * 7)) * (0 < a < 1.4), t=t, arrow=False)
        return {"pts": {"p": tuple(p + V((0, -0.3, 0.45)))}, "deg": 360 * min(1.0, max(0.0, an / (2 * PI))), "a": a, "top": top}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "mesa":
        if t < T_VOTE:
            return ("PLAFT!", None, GOLD, INK) if row["a"] > 0 else ("OPA…", None)
        if t < T_SLOW:
            return ("AZAR OU FÍSICA?", None, TEAL, CREAM)
        return (f"GIROU {row['deg']:.0f}°", "MEIA VOLTA = 180°", GOLD if row["deg"] >= 180 else CREAM, INK)
    if w == "balanca":
        return ("A MANTEIGA PUXA?", None) if row["a"] < 2.4 else ("4 g NÃO GIRAM O PÃO", None, RED, CREAM, 56)
    if w == "cem":
        return (f"{row['n']} DE 100", "CAÍRAM COM A MANTEIGA PRA BAIXO", GOLD, INK)
    if row["top"]:
        return ("MESA DE 3 METROS", "ACEITA?", TEAL, CREAM)
    return (f"GIROU {row['deg']:.0f}°", "VOLTA INTEIRA = 360°", GOLD if row["deg"] >= 360 else CREAM, INK)


EP = dict(
    end=END, title=("POR QUE O PÃO CAI COM", "A MANTEIGA PRA BAIXO?"), counter=counter, fstop=3.4,
    shots=[(0, "mesa", (0.12, 0, 1.24), 4.9, -4, 14), (T_SLOW, "mesa", (0.20, 0, 1.20), 4.6, 4, 14), (T_SLOW, "mesa", (0.06, 0, 0.82), 3.2, -3, 9, "cut"), (T_WHY, "mesa", (0.24, 0, 0.74), 2.9, 4, 14),
           (T_WHY, "balanca", (0, 0, 1.45), 5.7, -4, 9, "cut"), (T_TEST, "balanca", (0, 0, 1.45), 5.5, 4, 9), (T_TEST, "cem", (0, 0, 0.55), 6.4, -3, 52, "cut"), (T_HIGH, "cem", (0, 0, 0.45), 6.0, 3, 56),
           (T_HIGH, "alta", (-0.10, 0, 1.95), 6.6, -4, 8, "cut"), (T_TOP, "alta", (0.0, 0, 1.80), 6.2, 3, 8), (T_TOP, "alta", (-0.42, 0, 2.95), 4.0, -4, 4, "cut"), (T_CARD - 0.1, "alta", (-0.42, 0, 2.95), 3.8, 4, 4), (T_CARD + 1.2, "alta", (-0.40, 0, 2.10), 7.8, 4, 4)],
    caps=[(0.0, "ELE SEMPRE CAI DO LADO ERRADO?"), (T_VOTE, "VOTE ANTES DE VER A RESPOSTA"), (T_SLOW, "EM CÂMERA LENTA…"), (T_SLOW + 2.6, "A QUEDA É CURTA DEMAIS"), (T_SLOW + 5.4, "SÓ DÁ TEMPO DE MEIA VOLTA", GOLD, INK), (T_WHY, "A CULPA É DA MANTEIGA?"), (T_WHY + 2.4, "NÃO! ELA É LEVE DEMAIS", RED, CREAM), (T_TEST, "100 PÃES DERRUBADOS DA MESA"), (T_TEST + 4.0, "NÃO É SEMPRE… MAS É MAIS", GOLD, INK), (T_HIGH, "E DE UMA MESA DE 3 METROS?"), (T_FALL + 2.7, "VOLTA INTEIRA: PÃO SALVO!", TEAL, CREAM), (T_TOP, "SOLUÇÃO: COMER AQUI EM CIMA"), (T_TOP + 2.2, "NA SUA CASA, CAI COMO?", GOLD, INK)],
    tags=[(1.6, T_VOTE, "s", "PLAFT!", GOLD, INK, 0, 40), (T_WHY + 0.9, T_TEST, "a", "PÃO: 35 g", CREAM, INK, 0, 36), (T_WHY + 0.9, T_TEST, "b", "MANTEIGA: 4 g", GOLD, INK, 0, 34)],
    card=(T_CARD, [(GOLD, "SÓ MEIA VOLTA", "é o que dá tempo, da mesa ao chão"), (RED, "NÃO É A MANTEIGA", "ela é leve demais pra puxar"), (TEAL, "62 DE CADA 100", "caíram com a manteiga pra baixo")], "PRÓXIMO: SANGUE DOCE EXISTE?"),
    cues=[(0.1, "zip-up.wav", 0.3), (0.55, "slide-down.wav", 0.35), (1.5, "splash.wav", 0.4), (1.55, "boing.wav", 0.35), (T_VOTE, "ding.wav", 0.35), (T_SLOW + 0.4, "slide-down.wav", 0.3), (T_SLOW + 5.6, "splash.wav", 0.4), (T_WHY, "puff.wav", 0.25), (T_WHY + 0.7, "clonk.wav", 0.45), (T_WHY + 2.4, "ding.wav", 0.4), *[(T_TEST + 0.7 + 0.30 * i, "clink.wav", 0.28) for i in range(10)], (T_TEST + 4.0, "ding.wav", 0.4), (T_HIGH, "zip-up.wav", 0.3), (T_FALL + 0.8, "slide-down.wav", 0.35), (T_FALL + 2.6, "clonk.wav", 0.4), (T_FALL + 2.8, "sparkle.wav", 0.4), (T_TOP, "boing.wav", 0.4), (T_TOP + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

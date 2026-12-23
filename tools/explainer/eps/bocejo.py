"""CuboLab EP63: "Você consegue não bocejar?" Facts and sources: docs/explainer/SLATE3.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, V, Boneco, ball, bez, blob, box, crowd, cyl, glass, join, lathe, lerp, mat, pop, put, ramp, show, smooth, text, tint, tube, yawning  # noqa: E402,F401

END = 41.5
T_ALL, T_AIR, T_COOL, T_KID, T_END, T_CARD = 4.8, 12.0, 18.4, 25.2, 31.0, 36.6
Y0 = -0.45                                                      # the first yawn
ROWS, COLS = 4, 6


def build(st):
    M = st.M
    O = {}
    # ---- you, close
    st.set("eu", 5.4, 4.2, (0.86, 0.74, 0.58), (0.20, 0.42, 0.47))
    O["you"] = Boneco(M, you=True, s=2.7)
    # ---- a small stand full of people
    st.set("todos", 5.8, 4.8, (0.86, 0.76, 0.60), (0.26, 0.34, 0.52))
    for j in range(ROWS):
        box("step", (0, -0.75 + 0.62 * j, 0.03 + 0.19 * j), (4.5, 0.62, 0.38 * j + 0.06), M["shelf"] if j % 2 else mat("step2", (0.70, 0.52, 0.36)), 0.03)
    O["ppl"] = []
    r = random.Random(11)
    you2 = Boneco(M, you=True, s=1.0)
    others = crowd(M, ROWS * COLS - 1, 5)
    for j in range(ROWS):
        for i in range(COLS):
            p = V(((i - 2.5) * 0.70, -0.78 + 0.62 * j, 0.06 + 0.38 * j))
            me = (i, j) == (2, 0)
            b = you2 if me else others.pop()
            d = math.hypot(i - 2, 1.3 * j)
            O["ppl"].append(dict(b=b, p=p, t0=T_ALL + 0.3 if me else T_ALL + 1.2 + 0.85 * d + r.uniform(0, 0.5), catch=me, me=me))
    pick = [q for q in O["ppl"] if not q["me"]]
    for q in sorted(pick, key=lambda q: r.random())[:11]:
        q["catch"] = True
    # ---- two domes: air and extra oxygen
    st.set("ar", 5.8, 4.4, (0.86, 0.76, 0.60), (0.22, 0.42, 0.40))
    gl = glass("dome", (0.85, 0.95, 1.0), 0.16)
    O["air"], O["tok"], O["bub"] = [], [], []
    for k, x in enumerate((-1.08, 1.08)):
        lathe("dbase", [(0, 0.03), (0.98, 0.03), (0.98, 0.20), (0.90, 0.26), (0, 0.26)], M["shelf"], (x, -0.3, 0))
        lathe("dome", [(0.86, 0.26), (0.86, 1.25)] + [(0.86 * math.cos(a), 1.25 + 0.86 * math.sin(a)) for a in [PI / 2 * i / 12 for i in range(1, 12)]] + [(0.001, 2.11)], gl, (x, -0.3, 0))
        ball("dknob", (x, -0.3, 2.18), 0.09, M["shelf"], 20)
        O["air"].append(Boneco(M, 2 + k, 1 + 2 * k, k, 0, s=1.12))
        for i in range(6):
            tk = lathe("tok", [(0, -0.07), (0.34, -0.07), (0.38, -0.03), (0.38, 0.03), (0.34, 0.07), (0, 0.07)], M["accent"] if k else mat("tokw", (0.93, 0.86, 0.70)))
            O["tok"].append((tk, k, i, V((x, 0.95, 2.62 + 0.165 * i))))
        cyl("tpost", (x, 0.95, 1.30), 0.10, 2.50, M["shelf"], 20)
        cyl("tplate", (x, 0.95, 2.52), 0.46, 0.05, M["shelf"], 40)
    bm = mat("o2", (0.35, 0.70, 0.95), 0.25)
    rr = random.Random(3)
    for i in range(26):
        O["bub"].append((ball("o2", (0, 0, 0), rr.uniform(0.035, 0.07), bm, 16), rr.uniform(0, 2 * PI), rr.uniform(0.45, 0.74), rr.uniform(0, 1), rr.uniform(0.20, 0.36)))
    # ---- the brain gets cooler
    st.set("cuca", 5.4, 4.2, (0.86, 0.76, 0.60), (0.62, 0.30, 0.22))
    b = O["big"] = Boneco(M, you=True, s=3.1)
    for h in b.hair:
        show(h, False)
        h.scale = (0, 0, 0)
    side = box("rimhair", (0, 0.02, 0.352), (0.462, 0.422, 0.050), M["hair"][0], 0.02)
    side.parent = b.head
    O["brainm"] = tint("brainm")
    parts = []
    for s in (-1, 1):
        parts.append(blob("hemi", (s * 0.095, 0.01, 0.415), (0.110, 0.185, 0.105), O["brainm"], 32))
        q = random.Random(4)
        for i in range(6):
            y = -0.150 + 0.060 * i
            w = math.sqrt(max(0.05, 1 - (y / 0.19) ** 2))
            pts = [(s * (0.095 + 0.108 * w * math.cos(a)), 0.01 + y + 0.018 * math.sin(3 * a + i), 0.415 + 0.103 * w * math.sin(a)) for a in [PI * (0.02 + 0.94 * k / 14) for k in range(15)]]
            parts.append(tube("fold", bez(pts, 28), 0.017, O["brainm"]))
    for o in parts:
        o.parent = b.head
    O["brain"] = parts
    air = mat("cool", (0.30, 0.66, 0.95), 0.3)
    O["cool"] = [ball("cool", (0, 0, 0), 0.075, air, 16) for _ in range(16)]
    steam = glass("steam", (1.0, 0.95, 0.92), 0.35)
    O["steam"] = [ball("steam", (0, 0, 0), 0.16, steam, 20) for _ in range(8)]
    tx = 1.42
    tube("th", [(tx, -0.9, 0.75), (tx, -0.9, 2.85)], 0.115, M["white"])
    ball("thb", (tx, -0.9, 0.62), 0.24, M["white"], 32)
    O["merc"] = cyl("merc", (tx, -1.0, 0.75), 0.062, 1.0, M["red"], 24)
    O["merc"].data.transform(cena.T((0, 0, 0.5)))
    ball("mercb", (tx, -1.0, 0.62), 0.185, M["red"], 32)
    # ---- four children
    st.set("kids", 5.6, 4.4, (0.86, 0.76, 0.60), (0.24, 0.36, 0.56))
    O["kid"] = []
    cols = [(0.93, 0.62, 0.20), (0.86, 0.36, 0.27), (0.35, 0.55, 0.80), (0.10, 0.62, 0.58)]
    for i in range(4):
        x = (i - 1.5) * 0.98
        h = 0.95 + 0.10 * i
        box("blk", (x, 0.45, h / 2), (0.90, 0.90, h), mat(f"blk{i}", cols[i]), 0.07)
        text(str(i + 1), (x, -0.02, h - 0.36), 0.52, M["white"])
        O["kid"].append((Boneco(M, i, (0, 2, 4, 1)[i], (1, 0, 2, 3)[i], 1, s=0.80 + 0.13 * i, long_hair=i in (1, 3)), V((x, 0.40, h))))
    O["dad"] = Boneco(M, you=True, s=1.05)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "eu":
        if t < T_ALL:
            y = yawning(t, Y0, 3.0)
            O["you"].set((0, 0, 0.03), 0.06 * S(t), armL=(0.25 + 1.7 * y, 0.25 + 0.5 * y), armR=(0.2, 0.12), yawn=y, look=(0.05 * S(t * 1.1), 0.0), mouth="flat", arrow=False, t=None if y else t)
            return {"pts": {}, "n": int(t > 0.30)}
        a = ramp(t, T_END + 0.5, T_END + 2.6)                    # he fights it, and loses
        y = yawning(t, T_END + 2.6, 2.9)
        shake = 0.03 * a * S(t * 42) if t < T_END + 2.7 else 0.0
        O["you"].set((shake, 0, 0.03), 0.0, armL=(0.2 + 2.2 * y, 0.15 + 0.55 * y), armR=(0.2 + 2.2 * y, 0.15 + 0.55 * y), yawn=y, look=(0, -0.10 * a), tilt=0.10 * a * S(t * 5), eyes=1 - 0.55 * a if t < T_END + 3 else 1.0, brow=-1.0 * a if t < T_END + 2.6 else 0.6, mouth="flat" if t < T_END + 2.6 else "smile", squash=1 - 0.06 * a if t < T_END + 2.6 else 1.0, arrow=False, t=t if t > T_END + 5.6 else None)
        return {"pts": {}, "n": 2, "lost": t > T_END + 3.1}
    if w == "todos":
        n = 0
        for q in O["ppl"]:
            y = yawning(t, q["t0"], 2.8) if q["catch"] else 0.0
            n += q["catch"] and t > q["t0"] + 0.4
            done = q["catch"] and t > q["t0"] + 2.8
            q["b"].set(q["p"], 0.10 * S(t * 0.8 + q["p"].x * 3), yawn=y, armL=(0.1 + (1.9 * y if q["b"].seed % 2 > 1 else 0), 0.1 + 0.2 * y), look=(0.25 * S(t * 0.9 + q["p"].x * 2) * (1 - y), 0), tilt=0.05 * S(t * 1.3 + q["p"].z * 5), mouth="flat" if done else "smile", t=t, arrow=q["me"])
        return {"pts": {}, "n": int(n)}
    if w == "ar":
        n = 0
        for i, tm in enumerate([T_AIR + 0.7 + 0.62 * k for k in range(6)]):
            n += t > tm
        for o, k, i, p in O["tok"]:
            u = (t - (T_AIR + 0.7 + 0.62 * i)) / 0.30
            put(o, p + V((0, 0, 0.9 * (1 - smooth(u)))), s=1.0 if u > 0 else 0.0)
        y = max([yawning(t, T_AIR + 0.2 + 1.9 * i, 1.8) for i in range(3)])
        for k, b in enumerate(O["air"]):
            b.set(((-1.08, 1.08)[k], -0.3, 0.26), (0.18, -0.18)[k], yawn=y, armL=(0.15 + 0.5 * y, 0.08), armR=(0.15 + 0.5 * y, 0.08), t=t)
        for o, a, r, u0, sp in O["bub"]:
            u = (u0 + sp * t) % 1.0
            z = 0.34 + 1.45 * u
            r2 = min(r, math.sqrt(max(0.0, 0.80 ** 2 - max(0.0, z - 1.25) ** 2)) - 0.05)
            put(o, (1.08 + r2 * C(a + 0.6 * t), -0.3 + r2 * S(a + 0.6 * t), z), s=min(1.0, 6 * u, 6 * (1 - u)))
        return {"pts": {"a": (-1.08, -1.2, 0.14), "b": (1.08, -1.2, 0.14)}, "n": int(n)}
    if w == "cuca":
        y = max(yawning(t, T_COOL + 1.3, 3.0), yawning(t, T_COOL + 4.5, 2.6))
        cold = 0.55 * ramp(t, T_COOL + 1.9, T_COOL + 4.0) + 0.45 * ramp(t, T_COOL + 5.0, T_COOL + 6.4)
        O["big"].set((-0.36, 0.1, 0.03 - 1.05), 0.10, yawn=y, armL=(0.1, 0.05), armR=(0.1, 0.05), brow=-0.5 * (1 - cold), mouth="flat" if cold < 0.6 else "smile", arrow=False, t=t if not y else None)
        c = V((0.86, 0.16, 0.10)).lerp(V((0.90, 0.52, 0.54)), cold)
        for o in O["brain"]:
            o.color = (*c, 1)
        m = V(O["big"].at((0, -0.22, 0.085)))
        up = V(O["big"].at((0, -0.05, 0.42)))
        for i, o in enumerate(O["cool"]):                      # in through the mouth
            u = (t * 0.95 + i / 16) % 1.0
            a = i * 2.4
            p = V((m.x + 1.35 * C(a) * (1 - u) ** 1.2, m.y - 1.5 * (1 - u), m.z + 0.9 * S(a) * (1 - u) ** 1.2 - 0.05))
            put(o, p, s=min(1.0, 5 * u, 5 * (1 - u)) * min(1.0, 2 * y) if y > 0.3 else 0.0)
        for i, o in enumerate(O["steam"]):                     # the heat goes
            u = (t * 0.55 + i / 8) % 1.0
            put(o, (up.x + 0.55 * C(i * 2.1), up.y + 0.3 * S(i * 1.7), up.z + 0.15 + 1.0 * u), s=(0.5 + 0.9 * u) * min(1.0, 4 * u, 3 * (1 - u)) if t < T_COOL + 5.8 else 0.0)
        O["merc"].scale = (1, 1, lerp(1.85, 0.85, cold))
        return {"pts": {"th": (1.62, -0.9, 2.95)}, "cold": cold}
    if w == "kids":
        y0 = yawning(t, T_KID + 0.3, 2.6)
        O["dad"].set((0, -1.15, 0.03), 0.0, yawn=y0, armL=(0.2 + 2.1 * y0, 0.1 + 0.4 * y0), mouth="flat", t=t)
        for i, (b, p) in enumerate(O["kid"]):
            y = yawning(t, T_KID + 2.5, 2.7) if i == 3 else 0.0
            b.set(p, 0.0 if i == 3 else 0.12 * S(t * 1.2 + i), yawn=y, look=((1.5 - i) * 0.12, -0.12 if t < T_KID + 2.4 or i < 3 else 0.0), tilt=0.13 * S(t * 1.7 + 2 * i) if i < 3 else 0.0, armL=(0.1 + 2.0 * y, 0.08 + 0.3 * y), mouth="smile", t=t, arrow=False)
        return {"pts": {}}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "eu":
        if t < T_ALL:
            return (f"BOCEJOS: {row['n']}",)
        return ("NÃO AGUENTOU", None, RED, CREAM) if row["lost"] else ("SEGURA…", None)
    if w == "todos":
        return (f"BOCEJOS: {row['n']}", "DE 24 PESSOAS") if t < T_AIR - 1.6 else ("CERCA DE METADE PEGA", "NOS TESTES COM ADULTOS", TEAL, CREAM)
    if w == "ar":
        return (f"BOCEJOS: {row['n']} E {row['n']}", None) if row["n"] < 6 else ("DEU NA MESMA", None, TEAL, CREAM)
    if w == "cuca":
        return ("CÉREBRO QUENTE", None, RED, CREAM) if row["cold"] < 0.55 else ("CÉREBRO MAIS FRESCO", "ESSA IDEIA AINDA É DISCUTIDA", TEAL, CREAM)
    return ("ANTES DOS 4 ANOS: QUASE NUNCA", None, CREAM, INK, 54) if t < T_KID + 3.0 else ("PEGA LÁ PELOS 4 ANOS", None, TEAL, CREAM)


EP = dict(
    end=END, title=("VOCÊ CONSEGUE", "NÃO BOCEJAR?"), counter=counter, fstop=3.2,
    shots=[(0, "eu", (0, 0, 2.05), 5.6, -6, 5), (T_ALL, "eu", (0, 0, 2.15), 4.8, 0, 5),
           (T_ALL, "todos", (0, 0, 1.45), 5.0, 0, 9, "cut"), (T_ALL + 1.4, "todos", (0, 0, 1.45), 5.2, 0, 9), (T_ALL + 3.4, "todos", (0, 0, 1.55), 7.8, 5, 11), (T_AIR, "todos", (0, 0, 1.55), 7.5, 0, 11),
           (T_AIR, "ar", (0, 0, 2.05), 7.9, -5, 8, "cut"), (T_COOL, "ar", (0, 0, 2.05), 7.6, 4, 8),
           (T_COOL, "cuca", (0.10, 0, 1.85), 6.6, -5, 7, "cut"), (T_KID, "cuca", (0.10, 0, 1.90), 6.2, 4, 7),
           (T_KID, "kids", (0, 0, 1.40), 7.7, 6, 9, "cut"), (T_END, "kids", (0, 0, 1.40), 7.3, -2, 9),
           (T_END, "eu", (0, 0, 2.15), 5.2, 0, 5, "cut"), (T_CARD - 0.1, "eu", (0, 0, 2.05), 5.8, 0, 5), (T_CARD + 1.2, "eu", (0, 0, 1.35), 7.8, 0, 5)],
    caps=[(0.0, "TENTA SEGURAR ATÉ O FINAL", GOLD, INK), (T_ALL, "UM BOCEJA…"), (T_ALL + 2.6, "…E O OUTRO PEGA"), (T_AIR - 1.7, "QUEM VÊ, BOCEJA", TEAL, CREAM),
          (T_AIR, "SERÁ QUE É FALTA DE AR?"), (T_AIR + 2.2, "NUM TESTE, DERAM MAIS OXIGÊNIO"), (T_AIR + 4.6, "NÃO MUDOU NADA", RED, CREAM),
          (T_COOL, "A IDEIA MAIS FORTE HOJE:", GOLD, INK), (T_COOL + 2.0, "BOCEJAR RESFRIA O CÉREBRO"), (T_KID, "E CRIANÇA PEQUENA?"), (T_KID + 1.8, "VÊ O BOCEJO E NEM LIGA"), (T_KID + 3.2, "ATÉ QUE UM DIA… PEGA", TEAL, CREAM),
          (T_END, "SEGURA… SEGURA…"), (T_END + 3.0, "E VOCÊ, AGUENTOU?", GOLD, INK)],
    tags=[(T_AIR + 0.4, T_COOL, "a", "AR NORMAL", CREAM, INK, 0, 34), (T_AIR + 0.4, T_COOL, "b", "MAIS OXIGÊNIO", NAVY, CREAM, 0, 34)],
    card=(T_CARD, [(TEAL, "CERCA DE METADE PEGA", "nos testes, quem vê boceja também"), (GOLD, "NÃO É FALTA DE AR", "com mais oxigênio, deu na mesma"), (NAVY, "SÓ LÁ PELOS 4 ANOS", "antes disso, quase não pega")], "PRÓXIMO: POR QUE VOCÊ NÃO SE FAZ CÓCEGAS?"),
    cues=[(0.0, "slide-down.wav", 0.5), (T_ALL, "puff.wav", 0.4), (T_ALL + 0.5, "slide-down.wav", 0.4), *[(T_ALL + 2.2 + 0.7 * i, "slide-down.wav", 0.16) for i in range(6)], (T_AIR - 1.7, "ding.wav", 0.55),
          (T_AIR, "puff.wav", 0.35), *[(T_AIR + 0.95 + 0.62 * i, "clonk.wav", 0.4) for i in range(6)], (T_AIR + 4.6, "ding.wav", 0.5), (T_COOL, "zip-up.wav", 0.35), (T_COOL + 1.5, "wind_mighty.wav", 0.16), (T_COOL + 2.0, "slide-down.wav", 0.35), (T_COOL + 4.6, "slide-down.wav", 0.3), (T_COOL + 5.6, "sparkle.wav", 0.45),
          (T_KID, "boing.wav", 0.35), (T_KID + 0.5, "slide-down.wav", 0.35), (T_KID + 1.8, "squeak.wav", 0.35), (T_KID + 2.7, "slide-down.wav", 0.3), (T_KID + 3.2, "ding.wav", 0.5), (T_END, "zip-up.wav", 0.3), (T_END + 0.8, "squeak.wav", 0.3), (T_END + 1.7, "squeak.wav", 0.35), (T_END + 2.7, "slide-down.wav", 0.55), (T_END + 3.0, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

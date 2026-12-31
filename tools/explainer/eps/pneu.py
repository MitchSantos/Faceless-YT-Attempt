"""CuboLab EP110: "Por que o pneu é preto?" (soot makes it last). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_WAS, T_TREE, T_SOOT, T_MIX, T_RACE, T_KM, T_PINK, T_CARD = 4.0, 7.2, 12.4, 15.2, 19.4, 21.4, 30.6, 36.8


def tyre(name, m, hub, r=0.42, w=0.26):
    """A wheel standing upright, its axle along y."""
    P = [(r * 0.58, -w * 0.42), (r * 0.80, -w * 0.52), (r * 0.94, -w * 0.46), (r, -w * 0.30), (r, w * 0.30), (r * 0.94, w * 0.46), (r * 0.80, w * 0.52), (r * 0.58, w * 0.42)]
    a = lathe("t0", P, m, seg=56)
    tr = [box("t1", (r * math.cos(b), r * math.sin(b), 0), (0.035 * r / 0.42, 0.085 * r / 0.42, w * 0.62), m, 0.008) for b in [2 * PI * k / 20 for k in range(20)]]
    for o, b in zip(tr, [2 * PI * k / 20 for k in range(20)]):
        o.rotation_euler = (0, 0, b)
    q = [lathe("t2", [(0.0, -w * 0.34), (r * 0.30, -w * 0.38), (r * 0.60, -w * 0.30), (r * 0.60, w * 0.30), (r * 0.30, w * 0.38), (0.0, w * 0.34)], hub, seg=40)]
    q += [cyl("t3", (r * 0.36 * math.cos(b), r * 0.36 * math.sin(b), 0), r * 0.055, w * 0.86, mat("nut", (0.40, 0.40, 0.46), 0.3), 12) for b in [2 * PI * k / 5 for k in range(5)]]
    t = merge(name + "t", [a] + tr)
    h = merge(name + "h", q)
    for o in (t, h):
        o.data.transform(R(PI / 2, 4, "X"))
    e = join(name, [t, h])
    e["t"] = 1
    return e, t


def car(M, name, body, tm, k=1.0):
    """A little car facing +x. Returns (root, wheels, tyres)."""
    c2 = mat("glassb", (0.62, 0.84, 0.92), 0.15)
    P = [(-1.22, 0.30), (-1.26, 0.62), (-1.10, 0.78), (-0.62, 0.84), (-0.42, 1.22), (0.32, 1.22), (0.62, 0.84), (1.12, 0.74), (1.28, 0.56), (1.26, 0.30)]
    q = [prism("c0", P, 0.98, body, bevel=0.10), prism("c1", [(-0.46, 0.86), (-0.32, 1.13), (-0.08, 1.13), (-0.08, 0.86)], 1.0, c2, bevel=0.03), prism("c2", [(0.02, 0.86), (0.02, 1.13), (0.24, 1.13), (0.46, 0.86)], 1.0, c2, bevel=0.03)]
    q += [blob("c3", (1.24, s * 0.32, 0.58), (0.06, 0.12, 0.10), mat("lamp", (1.0, 0.92, 0.62), 0.3, emit=(1, 0.9, 0.5), strength=0.6), 18) for s in (-1, 1)]
    q += [box("c4", (1.26, 0, 0.36), (0.10, 0.92, 0.12), M["white"], 0.03), box("c5", (-1.24, 0, 0.36), (0.10, 0.92, 0.12), M["white"], 0.03)]
    W, tt = [], []
    for x in (-0.74, 0.76):
        for y in (-0.52, 0.52):
            e, t = tyre(name + "w", tm, M["white"], 0.31, 0.22)
            e.location = (x, y, 0.31)
            W.append(e)
            tt.append(t)
    r = join(name, q + W)
    return r, W, tt


def build(st):
    M = st.M
    O = {}
    lat = (0.95, 0.92, 0.84)
    O["tm"] = tm = tint("tyre")
    red = mat("carred", (0.88, 0.24, 0.20), 0.3)
    st.set("carro", 7.5, 4.6, (0.56, 0.58, 0.62), (0.46, 0.68, 0.80))
    O["car"], O["W"], O["tt"] = car(M, "car", red, tm)
    O["you"] = Boneco(M, you=True, s=1.0)
    for x in (-2.8, -1.4, 0, 1.4, 2.8):
        box("ds", (x, -0.95, 0.036), (0.7, 0.12, 0.012), M["white"], 0.0)
    # ---- rubber comes out of a tree, white
    st.set("arvore", 5.8, 4.6, (0.46, 0.60, 0.34), (0.60, 0.78, 0.72))
    bark, cut = mat("rbark", (0.62, 0.48, 0.36), 0.8), mat("rcut", (0.86, 0.66, 0.44), 0.7)
    lathe("tr", [(0.86, 0.0), (0.66, 0.12), (0.58, 0.5), (0.55, 1.6), (0.54, 3.4), (0.54, 6.0)], bark, (-0.10, 0.45, 0.03), 40)
    milk = mat("milk", lat, 0.25)
    sp = [(-0.10 + 0.575 * math.sin(a), 0.45 - 0.575 * math.cos(a), 2.30 - 0.42 * (a + 0.9)) for a in [-0.9 + 1.5 * k / 24 for k in range(25)]]
    tube("ct", sp, 0.055, cut)
    O["mk"] = tube("mk", [V(p) + V((0.0, -0.035, 0.01)) for p in sp], 0.032, milk)
    e = sp[-1]
    box("sp", (e[0] + 0.06, e[1] - 0.10, e[2] - 0.06), (0.13, 0.26, 0.03), M["dark"], 0.008)
    O["tip"] = V((e[0] + 0.06, e[1] - 0.24, e[2] - 0.08))
    lathe("cp", [(0.0, 0.0), (0.16, 0.0), (0.26, 0.30), (0.24, 0.30), (0.145, 0.03), (0.0, 0.03)], mat("cupc", (0.52, 0.28, 0.18), 0.5), (O["tip"].x, O["tip"].y, 0.92), 36)
    O["lvl"] = cyl("lv", (O["tip"].x, O["tip"].y, 0.96), 0.20, 0.02, milk, 32)
    ring("cr", (-0.10, 0.45, 0.98), 0.60, 0.022, M["dark"])
    O["dr"] = [ball("md", (0, 0, 0), 0.040, milk, 14) for _ in range(4)]
    O["you1"] = Boneco(M, you=True, s=1.25)
    # ---- the black powder
    st.set("mistura", 5.6, 4.4, (0.86, 0.76, 0.60), (0.90, 0.56, 0.34))
    lathe("bw", [(0.0, 0.0), (0.42, 0.0), (0.95, 0.42), (1.10, 0.86), (1.05, 0.86), (0.90, 0.45), (0.40, 0.05), (0.0, 0.05)], glass("bowl", (0.88, 0.96, 1.0), 0.14), (0, 0, 0.03), 64)
    O["dm"] = dm = tint("dough")
    O["dough"] = blob("dg", (0, 0, 0), (1.0, 1.0, 0.72), dm, 48)
    bk = mat("soot", (0.045, 0.045, 0.055), 0.95)
    O["jar"] = join("jar", [lathe("j0", [(0.0, 0.0), (0.26, 0.0), (0.28, 0.04), (0.28, 0.56), (0.20, 0.66), (0.20, 0.72), (0.0, 0.72)], bk, seg=36), lathe("j1", [(0.285, 0.14), (0.290, 0.14), (0.290, 0.42), (0.285, 0.42)], M["white"], seg=36)])
    O["so"] = [ball("sg", (0, 0, 0), 0.034, bk, 10) for _ in range(60)]
    O["hands"] = Boneco(M, you=True, s=1.7)
    # ---- the test: two tyres on two rollers
    st.set("teste", 5.8, 4.6, (0.66, 0.62, 0.66), (0.34, 0.44, 0.60))
    ro = mat("roll", (0.72, 0.60, 0.44), 0.95)
    O["ty"], O["ro"] = [], []
    for i, x in enumerate((-0.80, 0.80)):
        rr = lathe("rl", [(0.0, -0.36), (0.40, -0.36), (0.42, -0.34), (0.42, 0.34), (0.40, 0.36), (0.0, 0.36)], ro, seg=48)
        rr.data.transform(R(PI / 2, 4, "X"))
        dts = [ball("rd", (0.42 * math.cos(a) * 0.995, -0.30 + 0.12 * (k % 6), 0.42 * math.sin(a) * 0.995), 0.016, M["dark"], 8) for k, a in enumerate([j * 0.31 for j in range(60)])]
        O["ro"].append(put(merge("roller%d" % i, [rr] + dts), (x, 0, 0.62)))
        for y in (-0.44, 0.44):
            box("st", (x, y, 0.33), (0.34, 0.07, 0.62), M["dark"], 0.02)
        e, tt = tyre("ty%d" % i, mat("lat", lat, 0.5) if i == 0 else mat("blk", (0.055, 0.055, 0.065), 0.55), M["accent"], 0.62, 0.40)
        O["ty"].append((e, tt))
    O["crumb"] = [ball("cu", (0, 0, 0), 0.026, mat("lat", lat, 0.5), 8) for _ in range(50)]
    # ---- and in colour?
    st.set("cores", 5.8, 4.6, (0.56, 0.58, 0.62), (0.92, 0.72, 0.40))
    cs = [(0.98, 0.42, 0.62), (0.24, 0.52, 0.92), (0.98, 0.80, 0.20)]
    O["cw"] = []
    for i, c in enumerate(cs):
        O["cw"].append(tyre("cw%d" % i, mat("cw%d" % i, c, 0.5), M["white"], 0.44, 0.28)[0])
    O["you2"] = Boneco(M, you=True, s=1.35)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    white, black = (0.95, 0.92, 0.84), (0.05, 0.05, 0.06)
    if w == "carro":
        x = lerp(-1.15, 0.0, 1 - (1 - min(1.0, t / 1.8)) ** 2)
        put(O["car"], (x, 0.25, 0.03 + 0.012 * abs(S(t * 18)) * (t < 1.7)))
        for e in O["W"]:
            e.rotation_euler = (0, x / 0.31, 0)
        for o in O["tt"]:
            o.color = (*white, 1)
        O["you"].set((x - 0.05, 0.02, 0.985 + 0.012 * abs(S(t * 18)) * (t < 1.7)), 0.0, legs=(1.45, 1.45), armL=(2.7, 0.3 + 0.25 * S(t * 9)) if t < 1.9 else (0.35, 0.35), armR=(0.35, 0.35), look=(0, 0.05) if t < 1.9 else (-0.35, -0.30), mouth="laugh" if t < 1.9 else "o", brow=0.9 * (t > 1.9), t=t, arrow=t < 3.0)
        return {"pts": {"w": (-0.74, -0.7, 0.98)}}
    if w == "arvore":
        a = t - T_TREE
        p = O["tip"]
        for i, o in enumerate(O["dr"]):
            u = (t * 0.85 + i / 4) % 1
            put(o, (p.x, p.y, lerp(p.z, 0.98, u * u)), None, (min(1.0, 6 * u),) * 2 + (min(1.0, 6 * u) * (1 + 0.5 * u),))
        put(O["lvl"], (p.x, p.y, 0.98 + 0.15 * smooth(a / 5)), None, (1.0 + 0.14 * smooth(a / 5),) * 2 + (1.0,))
        O["you1"].set((-0.92, -0.75, 0.03), 0.7, armL=(0.3, 0.2), armR=(1.5, 0.0), look=(0.45, 0.12), mouth="smile", t=t, arrow=False)
        return {"pts": {"l": (p.x + 0.10, -0.6, 1.62)}, "a": a}
    if w == "mistura":
        a, b = t - T_SOOT, t - T_MIX
        k = smooth(b / 2.6)
        O["dough"].color = (*(tuple(lerp(p, q, k) for p, q in zip(white, black))), 1)
        sq = 0.10 * S(t * 6) * (0 < b < 3.0)
        put(O["dough"], (0, 0, 0.62), (0, 0, 1.2 * max(0.0, b)), (0.88 * (1 + sq), 0.88 * (1 + sq), 0.78 * (1 - sq)))
        tl = smooth((a - 0.5) / 0.6) * (1 - smooth((b - 0.2) / 0.5))
        kn, kl, kr = 0.12 * S(t * 6), ramp(b, 0.0, 0.3), ramp(b, 0.95, 1.25)          # the right hand holds the jar first, then it kneads too
        Y = O["hands"].set((0, 1.24, 0.03), 0.0, armL=(lerp(0.8, 1.25 + kn, kl), lerp(0.2, 0.0, kl)), armR=(lerp(0.50, 1.25 - kn, kr), lerp(2.15 + 0.06 * S(t * 9) * tl, 0.0, kr)), look=(0.18 * (1 - kr), -0.25), mouth="smile", t=t, arrow=False)
        grip = Y.hand(1, (0, 0, -0.305)).translation + V((0, -0.33, 0.04))
        turn = R(-2.05 * tl, 3, "Y")
        jk = 0.88 * (1.0 - smooth((b - 0.7) / 0.3))
        put(O["jar"], grip - turn @ V((0, 0, 0.32 * jk)), (0, -2.05 * tl, 0), jk)
        mouth = grip + turn @ V((0, 0, 0.36))
        for i, o in enumerate(O["so"]):
            t0 = 1.0 + 0.030 * i
            u = (a - t0) / 0.42
            g = random.Random(i)
            ex, ey = g.uniform(-0.42, 0.42), g.uniform(-0.55, 0.05)
            ez = 0.62 + 0.70 * math.sqrt(max(0.05, 1 - (ex * ex + ey * ey) / 0.80))
            v = min(1.0, max(0.0, u))
            put(o, (lerp(mouth.x, ex, v), lerp(mouth.y, ey, v), lerp(mouth.z, ez, v * v)), None, 1.0 if u > 0 and b < 0.9 else 0.0)
        return {"pts": {"p": (0.86, -0.6, 2.42), "d": (0, -1.1, 0.95)}, "a": a, "b": b}
    if w == "teste":
        a = t - T_RACE
        b = max(0.0, t - T_KM)
        go = smooth((a - 0.4) / 0.6)
        km = 8000 * min(1.0, b / 3.2) if b < 4.2 else lerp(8000, 80000, min(1.0, (b - 4.2) / 3.6))
        wear = min(1.0, km / 8000)
        for i, x in enumerate((-0.80, 0.80)):
            e, tt = O["ty"][i]
            dead = i == 0 and wear >= 1
            k = (1 - 0.26 * wear) if i == 0 else 1 - 0.26 * km / 80000
            tt.scale = (k, 1, k)
            an = 11 * (a if not dead else min(a, T_KM - T_RACE + 3.2 + 0.25 * (1 - math.exp(-4 * max(0, b - 3.2)))))
            r = 0.62 * k
            put(e, (x, 0, 1.04 + r + 0.008 * S(t * 40) * go * (not dead)), (0, an * go, 0), pop(a, 0.05 + 0.2 * i, 0.3))
            O["ro"][i].rotation_euler = (0, -an * go * 1.4, 0)
        for i, o in enumerate(O["crumb"]):
            u = b - 0.065 * i
            g = random.Random(i)
            v = V((-0.80 + 0.35, g.uniform(-0.3, 0.05), 1.05)) + V((g.uniform(0.2, 0.9) * min(u, 0.55), g.uniform(-0.9, -0.2) * min(u, 0.55), 1.2 * u - 4.9 * u * u)) if u > 0 else V((0, 0, 0))
            if u > 0 and v.z < 0.055:
                v.z = 0.055
            put(o, v, None, 1.0 if u > 0 else 0.0)
        return {"pts": {"a": (-0.80, -0.6, 2.62), "b": (0.80, -0.6, 2.62)}, "km": km, "b": b, "a": a}
    if w == "cores":
        a = t - T_PINK
        for i, e in enumerate(O["cw"]):
            x = (-1.0, 0.0, 1.0)[i]
            put(e, (x, 0.55, 2.02 + 0.06 * S(t * 2.2 + i)), (0, 1.4 * t, 0), 0.95 * pop(a, 0.15 + 0.3 * i, 0.35))
        O["you2"].set((0, -0.25, 0.03), 0.0, armL=(2.0, 0.7), armR=(2.0, 0.7), look=(0.45 * S(t * 1.7), 0.20), mouth="smile", t=t, arrow=False)
        return {"pts": {"a": (-1.0, -0.2, 2.72), "b": (0.0, -0.2, 2.72), "c": (1.0, -0.2, 2.72)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "carro":
        return ("PNEU BRANCO?!", None, GOLD, INK)
    if w == "arvore":
        return ("BORRACHA É CLARINHA", None, CREAM, INK, 56)
    if w == "mistura":
        return ("PÓ PRETO: FULIGEM FINA", None, CREAM, INK, 52) if row["b"] < 1.6 else ("AGORA SIM, PRETO", None, NAVY, CREAM)
    if w == "teste":
        km = f"{round(row['km'] / 100) * 100:,.0f}".replace(",", ".")
        return (f"{km} km", "ATÉ GASTAR", (RED if 8000 <= row["km"] < 8400 else GOLD if row["km"] > 79000 else CREAM), (CREAM if 8000 <= row["km"] < 8400 else INK))
    return ("E SE FOSSE COLORIDO?", None, TEAL, CREAM, 56)


EP = dict(
    end=END, title=("POR QUE O PNEU", "É PRETO?"), counter=counter, fstop=3.2,
    shots=[(0, "carro", (0.0, 0, 1.22), 5.4, 10, 9), (T_TREE, "carro", (0.0, 0, 1.15), 4.9, -5, 9), (T_TREE, "arvore", (0.0, 0, 1.60), 4.9, -5, 8, "cut"), (T_SOOT, "arvore", (0.02, 0, 1.52), 4.6, 2, 8),
           (T_SOOT, "mistura", (0, 0, 1.40), 5.2, -5, 15, "cut"), (T_RACE, "mistura", (0, 0, 1.35), 4.8, 5, 18), (T_RACE, "teste", (0, 0, 1.45), 5.7, -6, 8, "cut"), (T_PINK, "teste", (0, 0, 1.45), 5.3, 6, 8),
           (T_PINK, "cores", (0, 0, 1.45), 5.9, -4, 6, "cut"), (T_CARD - 0.1, "cores", (0, 0, 1.42), 5.6, 4, 6), (T_CARD + 1.2, "cores", (0, 0, 0.85), 7.9, 4, 6)],
    caps=[(0.0, "OS PRIMEIROS PNEUS ERAM ASSIM"), (T_WAS, "ENTÃO POR QUE FICARAM PRETOS?"), (T_TREE, "A BORRACHA SAI DA ÁRVORE"), (T_TREE + 2.4, "E SAI BRANCA!", GOLD, INK), (T_SOOT, "AÍ ENTRA UM PÓ PRETO"), (T_MIX, "MISTURA NA BORRACHA…"), (T_MIX + 2.4, "MAS PRA QUE SUJAR TUDO?"), (T_RACE, "VAMOS GASTAR OS DOIS"), (T_KM + 3.2, "SEM O PÓ: ACABOU", RED, CREAM), (T_KM + 5.2, "COM O PÓ: AINDA RODANDO", TEAL, CREAM), (T_KM + 7.6, "DURA CERCA DE 10 VEZES MAIS", GOLD, INK), (T_PINK, "ELE É PRETO PRA DURAR"), (T_PINK + 2.6, "VOCÊ USARIA QUAL COR?", GOLD, INK)],
    tags=[(1.9, T_TREE, "w", "BRANCO", CREAM, INK, 0, 34), (T_TREE + 1.0, T_SOOT, "l", "LÁTEX", CREAM, INK, 0, 34), (T_SOOT + 0.8, T_MIX, "p", "FULIGEM", NAVY, CREAM, 0, 34), (T_RACE + 0.5, T_PINK, "a", "SEM O PÓ", CREAM, INK, 0, 32), (T_RACE + 0.8, T_PINK, "b", "COM O PÓ", NAVY, CREAM, 0, 32), (T_PINK + 2.6, T_CARD, "a", "1", CREAM, INK, 0, 40), (T_PINK + 2.8, T_CARD, "b", "2", CREAM, INK, 0, 40), (T_PINK + 3.0, T_CARD, "c", "3", CREAM, INK, 0, 40)],
    card=(T_CARD, [(RED, "A BORRACHA É CLARA", "o pneu já foi quase branco"), (GOLD, "O PRETO É FULIGEM", "um pó fininho misturado nela"), (TEAL, "DURA 10 VEZES MAIS", "por isso ninguém voltou atrás")], "PRÓXIMO: E SE UMA FORMIGA CAIR DE UM PRÉDIO?"),
    cues=[(0.1, "power-up.wav", 0.35), (1.6, "squeak.wav", 0.4), (T_WAS, "ding.wav", 0.35), (T_TREE, "puff.wav", 0.25), *[(T_TREE + 0.8 + 1.18 * i, "drip.wav", 0.4) for i in range(4)], (T_SOOT + 0.6, "zip-up.wav", 0.3), (T_SOOT + 1.2, "puff.wav", 0.4), (T_MIX, "squeak.wav", 0.25), (T_MIX + 1.1, "squeak.wav", 0.25), (T_MIX + 2.4, "ding.wav", 0.35), (T_RACE + 0.1, "boing.wav", 0.3), (T_RACE + 0.3, "boing.wav", 0.3), (T_RACE + 0.9, "power-up.wav", 0.4), (T_KM + 3.2, "clonk_big.wav", 0.5), (T_KM + 4.2, "power-up.wav", 0.35), (T_KM + 7.6, "sparkle.wav", 0.45), *[(T_PINK + 0.2 + 0.3 * i, "boing.wav", 0.3) for i in range(3)], (T_PINK + 2.6, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

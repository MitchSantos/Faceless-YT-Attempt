"""CuboLab EP125: "Por que a preguiça desce pra fazer cocô?" (the garden in its fur). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from bichos import Moth, Sloth, heap  # noqa: E402

END = 42.0
T_DOWN, T_BAL, T_LOSS, T_RISK, T_WHY, T_FUR, T_ALG, T_ASK, T_CARD = 3.6, 9.4, 12.0, 15.6, 19.8, 22.6, 27.4, 32.2, 36.8


def tree(M, h, r=0.24):
    b, g = mat("bark", (0.50, 0.36, 0.24), 0.95), [mat("lf%d" % i, c, 0.85) for i, c in enumerate(((0.34, 0.58, 0.28), (0.44, 0.68, 0.32), (0.28, 0.50, 0.26)))]
    q = [lathe("tr", [(r * 1.5, 0.0), (r * 1.12, 0.22), (r, 0.6), (r * 0.94, h), (0, h)], b, seg=28)]
    q += [ring("rg", (0, 0, 0.5 + 0.55 * k), r * 1.0, 0.016, mat("bark2", (0.40, 0.28, 0.19), 0.95), seg=28) for k in range(int((h - 0.6) / 0.55))]
    for k in range(9):
        a = 2.39 * k
        q.append(blob("lv", (0.62 * math.cos(a) * (0.5 + 0.06 * k), 0.30 * math.sin(a), h + 0.16 + 0.10 * (k % 4)), (0.46, 0.36, 0.30), g[k % 3], 20))
    return join("tree", q)


def build(st):
    M = st.M
    O = {}
    # ---- one tree, one sloth, seven days
    st.set("arvore", 5.8, 4.6, (0.46, 0.62, 0.34), (0.62, 0.80, 0.76))
    O["tr"] = tree(M, 3.55)
    O["sl"] = Sloth(M)
    O["hp"] = heap(M, "h1", 0.72)
    O["you"] = Boneco(M, you=True, s=0.80)
    # ---- on the scales
    st.set("balanca", 5.8, 4.6, (0.84, 0.72, 0.56), (0.30, 0.46, 0.52))
    met = mat("met", (0.80, 0.80, 0.82), 0.35)
    box("b0", (-0.30, 0, 0.16), (1.35, 1.0, 0.26), met, 0.06)
    box("b2", (-0.30, 0, 0.31), (0.95, 0.66, 0.12), M["dark"], 0.02)
    O["plate"] = box("b1", (-0.30, 0, 0.35), (1.25, 0.92, 0.08), mat("canr", (0.90, 0.30, 0.24), 0.4), 0.03)
    O["bar"] = [box("ba", (0, 0, 0), (0.42, 0.34, 0.215), mat("barm%d" % i, c, 0.5), 0.03) for i, c in enumerate(((0.96, 0.72, 0.24), (0.96, 0.72, 0.24), (0.92, 0.32, 0.26)))]
    O["sb"] = Sloth(M)
    O["hb"] = heap(M, "h2", 0.80)
    # ---- down on the ground
    st.set("chao", 5.8, 4.8, (0.30, 0.42, 0.28), (0.14, 0.22, 0.26), light=0.80)
    O["t2"] = tree(M, 4.6)
    O["t2"].location = (-0.72, 0.30, 0)
    O["s2"] = Sloth(M)
    bs = [mat("bs%d" % i, c, 0.9) for i, c in enumerate(((0.18, 0.34, 0.20), (0.24, 0.42, 0.22)))]
    for i in range(9):
        blob("bu", (0.62 + 0.24 * (i % 4), 0.75 + 0.10 * (i % 3), 0.22 + 0.26 * (i // 4)), (0.34, 0.26, 0.30), bs[i % 2], 18)
    O["eyes"] = [join("ey", [blob("e0", (0, 0, 0), (0.090, 0.03, 0.062), mat("jag", (1.0, 0.80, 0.20), 0.3, emit=(1.0, 0.72, 0.15), strength=1.5), 20), blob("e1", (0, -0.028, 0), (0.018, 0.010, 0.054), M["eye"], 12)]) for _ in (0, 1)]
    O["ear"] = [blob("er", (0, 0, 0), (0.10, 0.06, 0.10), mat("jagf", (0.72, 0.48, 0.22), 0.9), 18) for _ in (0, 1)]
    # ---- the garden in the fur
    st.set("pelo", 5.8, 5.0, (0.52, 0.43, 0.32), (0.86, 0.74, 0.54))
    fm = [mat("fr%d" % i, c, 0.95) for i, c in enumerate(((0.58, 0.48, 0.35), (0.50, 0.41, 0.30), (0.66, 0.56, 0.42)))]
    rr = random.Random(4)
    q = []
    for i in range(210):
        x, y = rr.uniform(-1.9, 1.9), rr.uniform(-1.7, 1.7)
        h, b = rr.uniform(0.42, 0.72), rr.uniform(-0.10, 0.24)
        q.append(tube("hr", bez([(x, y, 0.0), (x + b * 0.3, y - 0.04, h * 0.6), (x + b, y - 0.12, h)], 7), 0.050, fm[i % 3], taper=[1, 1, 0.95, 0.88, 0.76, 0.60, 0.42, 0.18]))
    merge("fur", q)
    O["alg"] = [merge("al", [blob("a%d" % j, (0.10 * math.cos(2.1 * j), 0.08 * math.sin(2.1 * j), 0.05 * j), (0.12, 0.10, 0.09), mat("algm", (0.40, 0.66, 0.28), 0.8), 14) for j in range(4)]) for _ in range(12)]
    O["asp"] = [(rr.uniform(-1.15, 1.15), rr.uniform(-0.7, 0.9), rr.uniform(0.46, 0.60), rr.uniform(0.7, 1.15)) for _ in range(12)]
    O["mo"] = [Moth(M, n="") for _ in range(6)]
    O["paw"] = tube("pw", [(0, 0, 0.05 * k) for k in range(13)], 0.20, mat("slf", (0.56, 0.47, 0.35), 0.95), taper=[1.2 - 0.02 * k for k in range(13)])
    O["pcl"] = [tube("pc", [(0, 0, 0.05 * k) for k in range(7)], 0.040, mat("slp", (0.88, 0.79, 0.62), 0.9), taper=[1, 1, 0.95, 0.9, 0.8, 0.6, 0.3]) for _ in range(3)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "arvore":
        y = t - T_ASK
        if y < 0:
            u = smooth((t - T_DOWN) / 5.4)
            z = lerp(2.52, 0.60, u) + 0.02 * S(t * 2)
            O["sl"].set((0, -0.44, z), t, climb=(2.52 - z), look=(0.30 * S(t * 0.9), -0.12 - 0.2 * u), tilt=0.05 * S(t * 1.3))
            put(O["hp"], None, None, 0.0)
            O["you"].set((0.96, -0.55, 0.03), -0.45, armL=(0.3, 0.2), armR=(0.3, 0.2), look=(-0.15, 0.55 - 0.65 * u), mouth="flat", yawn=cena.yawning(t, 6.4, 2.4), t=t)
        else:
            O["sl"].set((-0.10, -0.62, 0.44), t, look=(0.15 * S(t * 1.2), 0.05), tilt=0.10 * S(t * 1.5), free=[(-0.50, -0.10, 0.62 + 0.10 * S(t * 5)), (0.36, -0.12, -0.16), (-0.30, -0.36, -0.40), (0.30, -0.36, -0.40)])
            put(O["hp"], (0.62, -0.75, 0.03), None, pop(y, 0.2, 0.4))
            O["you"].set((1.10, -0.10, 0.03), -0.55, armL=(0.2, 0.1), armR=(1.7, -0.25), look=(-0.1, 0.0), mouth="o", brow=0.8, t=t, arrow=False)
        d = min(7, 1 + int(t / 0.42))
        return {"pts": {"s": (-0.75, -0.6, 3.05), "h": (0.62, -0.9, 0.62)}, "d": d, "y": y}
    if w == "balanca":
        a, b = t - T_BAL, t - T_LOSS
        k = smooth(b / 0.35)
        bounce = 0.05 * k * math.exp(-3 * max(0.0, b)) * C(b * 14) if b > 0 else 0
        O["plate"].location.z = 0.35 + 0.05 * k + bounce
        O["sb"].set((-0.30, -0.05, 0.815 + 0.05 * k + bounce), t, look=(0.2 * S(t), 0.05 + 0.10 * k), tilt=0.06 * S(t * 1.4), free=[(-0.42, -0.22, -0.24), (0.42, -0.22, -0.24), (-0.30, -0.36, -0.36), (0.30, -0.36, -0.36)])
        for i, o in enumerate(O["bar"]):
            up = pop(a, 0.6 + 0.35 * i, 0.3)
            if i < 2 or b < 0:
                put(o, (0.98, 0.1, 0.139 + 0.217 * i), None, up)
            else:                                                 # the third part falls off
                f = min(1.0, max(0.0, b) / 0.6)
                put(o, (0.98 + 0.10 * f, 0.1 - 0.60 * f, 0.139 + 0.434 * (1 - f * f) + 0.30 * f * (1 - f)), (0, 0.6 * f * (1 - f), 0.5 * f), 1.0)
        put(O["hb"], (0.56, -0.62, 0.03), None, pop(b, 0.15, 0.35))
        return {"pts": {"w": (0.98, -0.3, 1.10), "h": (0.55, -0.9, 0.66)}, "b": b}
    if w == "chao":
        a = t - T_RISK
        O["s2"].set((-0.72, -0.14, 0.62 + 0.012 * S(t * 2)), t, climb=0.05 * S(t * 0.6), look=(0.55 if a > 1.6 else 0.1, 0.0), tilt=0.04 * S(t * 2))
        bl = 0.08 if (t % 2.7) < 0.12 else 1.0
        on = pop(a, 1.2, 0.25)
        x = 0.78 + 0.05 * S(t * 0.8)
        for i, o in enumerate(O["eyes"]):
            put(o, (x + (0.13 if i else -0.13), 0.42, 0.86), (0, (0.25 if i else -0.25), 0), (max(0.001, on), max(0.001, on), max(0.001, on * bl)))
        for i, o in enumerate(O["ear"]):
            put(o, (x + (0.20 if i else -0.20), 0.62, 1.08), None, on)
        return {"pts": {"j": (0.78, 0.2, 1.24), "s": (-0.72, -0.5, 1.42)}, "a": a, "y": t - T_WHY}
    if w == "pelo":
        a, b = t - T_FUR, t - T_ALG
        P = [(-0.72, -0.25, 0.80), (0.62, 0.20, 0.84), (0.05, -0.75, 0.74), (-0.25, 0.75, 0.86), (0.95, -0.70, 0.76), (-1.0, 0.70, 0.82)]
        for i, m in enumerate(O["mo"]):
            u = smooth((a - 0.25 * i) / 1.0)
            p = V(P[i])
            g = p + V((0.9 * S(3 * u + i) * (1 - u), 0.3 * (1 - u), 1.7 * (1 - u)))
            m.set(T(g) @ R(0.7 * i + 0.4 * S(t * 0.6 + i), 4, "Z") @ R(-0.12, 4, "X"), 0.56, t + i * 0.13, still=u > 0.98 and (t * 0.7 + i * 0.31) % 1 > 0.25)
        for i, o in enumerate(O["alg"]):
            x, y, z, s = O["asp"][i]
            put(o, (x, y, z), (0, 0, i), s * pop(b, 0.12 * i, 0.4))
        c = b - 2.4
        if c > 0:                                                 # and now and then it takes a bite
            k = smooth(c / 0.7) * (1 - 0.25 * abs(S(max(0.0, c - 0.7) * 2.4)))
            e = V((0.62, -0.55, 0.70 + 0.55 * (1 - k)))
            retube(O["paw"], bez([(1.75, -0.95, 2.15), (1.35, -0.85, 1.55 + 0.4 * (1 - k)), tuple(e + V((0.10, -0.05, 0.22)))], 12))
            for j, q in enumerate(O["pcl"]):
                retube(q, [tuple(e + V((0.10 - 0.035 * n, 0.09 * (j - 1) - 0.05, 0.24 - 0.052 * n))) for n in range(7)])
        show([O["paw"], *O["pcl"]], c > 0)
        return {"pts": {"m": (-0.72, -0.5, 1.12), "g": (0.56, -0.9, 0.52)}, "b": b}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "arvore":
        if row["y"] > 0:
            return ("NOTA PRO BANHEIRO DELA?", None, GOLD, INK, 52)
        return (f"DIA {row['d']}", "SEM IR AO BANHEIRO", CREAM, INK) if t < T_DOWN else ("DESCENDO… DEVAGAR", None, TEAL, CREAM, 54)
    if w == "balanca":
        return ("PESO DA PREGUIÇA", None, CREAM, INK) if row["b"] < 0 else ("PERDE ATÉ 1/3 DO PESO", "DE UMA VEZ SÓ", RED, CREAM, 54)
    if w == "chao":
        return ("LÁ EMBAIXO É PERIGOSO", None, RED, CREAM, 52) if row["y"] < 0 else ("ENTÃO POR QUE DESCER?", None, GOLD, INK, 52)
    return ("MORADORAS DO PELO", None, CREAM, INK, 56) if row["b"] < 0 else ("UMA HORTA NAS COSTAS", None, GOLD, INK, 52)


EP = dict(
    end=END, title=("POR QUE A PREGUIÇA", "DESCE PRA FAZER COCÔ?"), counter=counter, fstop=3.3,
    shots=[(0, "arvore", (0.10, 0, 2.05), 6.0, -4, 6), (T_DOWN, "arvore", (0.10, 0, 1.95), 5.7, 0, 6), (T_BAL, "arvore", (0.10, 0, 1.45), 5.0, 4, 7), (T_BAL, "balanca", (0.15, 0, 1.05), 4.7, -5, 8, "cut"), (T_RISK, "balanca", (0.18, 0, 1.05), 4.4, 4, 8),
           (T_RISK, "chao", (0.05, 0, 1.15), 4.9, -4, 7, "cut"), (T_FUR, "chao", (0.05, 0, 1.12), 4.4, 4, 7), (T_FUR, "pelo", (0.05, 0, 0.95), 4.7, -4, 24, "cut"), (T_ASK, "pelo", (0.05, 0, 0.95), 4.3, 4, 24), (T_ASK, "arvore", (0.20, 0, 1.05), 4.4, -4, 8, "cut"), (T_CARD - 0.1, "arvore", (0.20, 0, 1.05), 4.2, 3, 8), (T_CARD + 1.2, "arvore", (0.10, 0, 0.62), 7.4, 3, 8)],
    caps=[(0.0, "ELA SÓ VAI AO BANHEIRO"), (1.6, "1 VEZ POR SEMANA", GOLD, INK), (T_DOWN, "E DESCE A ÁRVORE INTEIRA PRA ISSO"), (T_DOWN + 2.8, "PODE ESPERAR SENTADO…"), (T_BAL, "SÃO DIAS E DIAS GUARDANDO"), (T_LOSS, "ALÍVIO!", RED, CREAM), (T_LOSS + 1.4, "ATÉ 1 TERÇO DO PESO VAI EMBORA"), (T_RISK, "SÓ QUE NO CHÃO"), (T_RISK + 1.4, "ELA É PRESA FÁCIL", RED, CREAM), (T_WHY, "NÃO ERA MAIS FÁCIL LÁ DE CIMA?", GOLD, INK), (T_FUR, "NO PELO DELA MORAM MARIPOSAS"), (T_FUR + 2.4, "ELAS PÕEM OS OVOS NO COCÔ", RED, CREAM), (T_ALG, "E ADUBAM ALGAS NO PELO"), (T_ALG + 2.4, "QUE A PREGUIÇA COME DE LANCHE", GOLD, INK), (T_ASK, "É A IDEIA MAIS FAMOSA"), (T_ASK + 2.0, "OS CIENTISTAS AINDA DISCUTEM")],
    tags=[(0.5, T_DOWN, "s", "SEGURANDO", CREAM, INK, 0, 30), (T_LOSS + 0.4, T_RISK, "h", "TUDO ISSO", RED, CREAM, 0, 30), (T_RISK + 1.4, T_FUR, "j", "ONÇA", RED, CREAM, 0, 36), (T_FUR + 1.2, T_ALG, "m", "MARIPOSA", CREAM, INK, 0, 32), (T_ALG + 0.8, T_ASK, "g", "ALGAS", TEAL, CREAM, 0, 34)],
    card=(T_CARD, [(RED, "1 VEZ POR SEMANA", "ela desce a árvore inteira"), (GOLD, "ATÉ 1/3 DO PESO", "vai embora de uma vez"), (TEAL, "ELA CUIDA DA HORTA", "mariposas e algas moram no pelo")], "PRÓXIMO: POR QUE VOCÊ ARREPIA?"),
    cues=[(0.1, "squeak.wav", 0.2), *[(0.42 * i + 0.42, "clink.wav", 0.18) for i in range(6)], (1.6, "ding.wav", 0.35), (T_DOWN, "slide-down.wav", 0.3), (T_DOWN + 2.8, "squeak.wav", 0.25), (T_BAL, "clonk.wav", 0.3), *[(T_BAL + 0.6 + 0.35 * i, "clonk.wav", 0.25) for i in range(3)], (T_LOSS, "puff.wav", 0.4), (T_LOSS + 0.35, "splash.wav", 0.18), (T_LOSS + 0.55, "clonk_big.wav", 0.4), (T_LOSS + 1.4, "sparkle.wav", 0.3), (T_RISK, "clink.wav", 0.25), (T_RISK + 1.3, "clonk_big.wav", 0.4), (T_WHY, "ding.wav", 0.4), (T_FUR, "zip-up.wav", 0.3), *[(T_FUR + 0.6 + 0.25 * i, "clink.wav", 0.15) for i in range(6)], (T_ALG, "boing.wav", 0.3), *[(T_ALG + 0.15 * i, "drip.wav", 0.2) for i in range(6)], (T_ALG + 3.0, "squeak.wav", 0.35), (T_ASK, "boing.wav", 0.35), (T_ASK + 2.0, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

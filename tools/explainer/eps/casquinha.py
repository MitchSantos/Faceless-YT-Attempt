"""CuboLab EP181: "Por que a casquinha coça?" (the repair wakes the itch). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import arrow, cross  # noqa: E402

END = 42.0
T_GUESS, T_OBRA, T_COCA, T_PUXA, T_TIRA, T_ASK, T_CARD = 4.2, 7.8, 14.0, 20.4, 26.0, 32.4, 36.8


def patch(name, m, rx, rz, d=0.03, seed=0.0, wob=1.0):
    P = []
    for k in range(48):
        a = 2 * PI * k / 48
        q = 1 + wob * (0.11 * math.sin(3 * a + seed) + 0.07 * math.sin(5 * a + 2 * seed))
        P.append((rx * q * math.cos(a), rz * q * math.sin(a)))
    return prism(name, P, d, m, (0, 0, 0), min(0.01, d / 3))


def worker(M, name, helmet):
    """A tiny round builder with a hard hat."""
    e = empty(name)
    q = [ball("w0", (0, 0, 0.10), 0.105, mat("wcell", (0.96, 0.86, 0.74), 0.6), 22), blob("w1", (0, 0, 0.175), (0.105, 0.105, 0.065), helmet, 20), cyl("w2", (0, -0.03, 0.168), 0.125, 0.016, helmet, 24)]
    for s in (-1, 1):
        q += [ball("w3", (s * 0.036, -0.098, 0.115), 0.016, M["eye"], 10), blob("w4", (s * 0.05, -0.02, 0.0), (0.035, 0.05, 0.022), M["dark"], 12)]
    for o in q:
        o.parent = e
    return e


def build(st):
    M = st.M
    O = {}
    sk, sk2, sc = mat("skinx", (0.90, 0.66, 0.50), 0.8), mat("skiny", (0.96, 0.76, 0.62), 0.8), mat("scab", (0.42, 0.17, 0.11), 0.95)
    new = mat("sknew", (1.0, 0.66, 0.60), 0.7)
    # ---- the knee
    st.set("joelho", 6.0, 4.8, (0.80, 0.68, 0.52), (0.62, 0.80, 0.70))
    O["you"] = Boneco(M, you=True, s=1.7)
    for g in O["you"].leg:
        g.scale = (1e-4,) * 3
    O["lg"] = []
    for s in (-1, 1):
        q = [box("k0", (s * 0.17, -0.42, 0.56), (0.25, 0.86, 0.26), M["pants"][0], 0.06), box("k1", (s * 0.17, -0.80, 0.32), (0.22, 0.22, 0.56), sk, 0.06), box("k2", (s * 0.17, -0.86, 0.05), (0.24, 0.36, 0.12), M["dark"], 0.04)]
        O["lg"] += q
    O["sc"] = patch("sc", sc, 0.085, 0.075, 0.03, 1.0)
    O["sc"].location = (0.17, -0.925, 0.46)
    box("bch", (0, 0.1, 0.25), (1.5, 0.7, 0.40), mat("wood", (0.60, 0.42, 0.27), 0.8), 0.03)
    # ---- a building site under the scab
    st.set("obra", 6.0, 4.8, (0.80, 0.68, 0.52), (0.36, 0.48, 0.62))
    for s in (-1, 1):
        box("s0", (s * 1.02, 0.2, 0.52), (0.90, 0.7, 0.94), sk, 0.03), box("s1", (s * 1.02, 0.19, 1.03), (0.92, 0.74, 0.12), sk2, 0.04)
    box("s2", (0, 0.2, 0.15), (1.136, 0.69, 0.27), sk, 0.0)
    O["lid"] = prism("lid", [(-0.72, 0.0), (-0.55, 0.12), (-0.30, 0.17), (0.05, 0.15), (0.35, 0.19), (0.60, 0.10), (0.74, 0.0), (0.55, -0.05), (0.1, -0.02), (-0.3, -0.05)], 0.72, sc, (0, 0.18, 1.12), 0.02)
    O["wk"] = [worker(M, "wk%d" % i, mat("hat%d" % (i % 2), ((1.0, 0.76, 0.14), (0.16, 0.70, 0.68))[i % 2], 0.5)) for i in range(5)]
    O["br"] = [box("nb", (-0.45 + 0.225 * (i % 5), 0.05, 0.36 + 0.13 * (i // 5)), (0.215, 0.40, 0.12), new, 0.025) for i in range(20)]
    # ---- the itch
    st.set("coca", 6.0, 4.8, (0.80, 0.68, 0.52), (0.52, 0.34, 0.50))
    box("t0", (0, 0.2, 0.52), (2.6, 0.7, 0.94), sk, 0.03), box("t1", (0, 0.19, 1.03), (2.62, 0.74, 0.12), sk2, 0.04)
    O["lid2"] = prism("lid2", [(-0.62, 0.0), (-0.45, 0.11), (-0.20, 0.15), (0.15, 0.13), (0.45, 0.10), (0.64, 0.0)], 0.70, sc, (0, 0.18, 1.09), 0.02)
    ne = mat("nerv", (0.98, 0.84, 0.30), 0.5)
    O["ner"] = [tube("nv", [(0.10, -0.20, 0.10), (0.02, -0.20, 0.30), (0.10, -0.20, 0.52), (0.0, -0.20, 0.70), (-0.02, -0.20, 0.92)], 0.026, ne), tube("nv", [(0.10, -0.20, 0.52), (0.26, -0.20, 0.72), (0.30, -0.20, 0.92)], 0.020, ne), tube("nv", [(0.02, -0.20, 0.30), (-0.22, -0.20, 0.58), (-0.32, -0.20, 0.90)], 0.020, ne)]
    O["msg"] = [ball("ms", (0, 0, 0), 0.046, mat("msm", (0.98, 0.40, 0.70), 0.4, emit=(1, 0.2, 0.5), strength=0.2), 14) for _ in range(20)]
    O["spk"] = [ball("sp", (0, 0, 0), 0.050, mat("spm", (1.0, 0.95, 0.5), 0.3, emit=(1, 0.9, 0.3), strength=0.8), 14) for _ in range(9)]
    O["pull"] = [arrow("pl", mat("tealg", (0.10, 0.70, 0.66), 0.4, emit=(0.05, 0.6, 0.5), strength=0.2), 0.36, 0.11) for _ in range(2)]
    # ---- don't pull it off
    st.set("tira", 6.0, 4.8, (0.80, 0.68, 0.52), (0.94, 0.72, 0.48))
    for s in (-1, 1):
        box("s0", (s * 1.02, 0.2, 0.52), (0.90, 0.7, 0.94), sk, 0.03), box("s1", (s * 1.02, 0.19, 1.03), (0.92, 0.74, 0.12), sk2, 0.04)
    box("s2", (0, 0.2, 0.15), (1.136, 0.69, 0.27), sk, 0.0)
    O["br5"] = [box("nb", (-0.45 + 0.225 * (i % 5), 0.05, 0.36 + 0.13 * (i // 5)), (0.215, 0.40, 0.12), new, 0.025) for i in range(20)]
    O["lid5"] = prism("lid5", [(-0.72, 0.0), (-0.55, 0.12), (-0.30, 0.17), (0.05, 0.15), (0.35, 0.19), (0.60, 0.10), (0.74, 0.0), (0.55, -0.05), (0.1, -0.02), (-0.3, -0.05)], 0.72, sc, (0, 0, 0), 0.02)
    O["wk5"] = [worker(M, "wm%d" % i, mat("hat%d" % (i % 2), ((1.0, 0.76, 0.14), (0.16, 0.70, 0.68))[i % 2], 0.5)) for i in range(4)]
    O["new"] = box("new", (0, 0.19, 1.00), (1.16, 0.74, 0.12), new, 0.04)
    O["no"] = cross("no", mat("redg", (0.94, 0.30, 0.24), 0.4, emit=(1, 0.15, 0.08), strength=0.15), 0.24, 0.10)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "joelho":
        y = t - T_ASK
        q = t if y < 0 else y
        itch = smooth((q % 3.2 - 0.8) / 0.3) * (1 - smooth((q % 3.2 - 2.6) / 0.3))
        hold = y > 0
        O["you"].set((0.0, 0.05, 0.16), 0.0, armL=(0.75, 0.05), armR=(0.75 + 0.42 * itch, -0.10), lean=0.18 * itch, look=(-0.10 - 0.12 * itch, -0.35 * itch - 0.1), mouth="flat" if itch < 0.3 else "sad" if hold else "o", eyes=1 - 0.5 * itch * abs(S(t * 8)), brow=-0.5 * itch, t=t, arrow=False)
        for g in O["you"].leg:
            g.scale = (1e-4,) * 3
        put(O["sc"], (0.17 + 0.004 * S(t * 40) * itch, -0.925, 0.46), None, 1.0 + 0.10 * itch)
        return {"pts": {"s": (0.17, -1.0, 0.62)}, "g": t - T_GUESS, "y": y, "itch": itch}
    if w == "obra":
        a = t - T_OBRA
        n = 20 * smooth((a - 1.0) / 4.8)
        for i, o in enumerate(O["br"]):
            k = smooth((n - i) / 0.8)
            o.scale = (k, k, k) if k > 0.01 else (1e-4,) * 3
            show(o, k > 0.01)
        top = 0.30 + 0.13 * int(min(3, n / 5))
        for i, e in enumerate(O["wk"]):
            x = -0.42 + 0.21 * i + 0.06 * S(t * 1.6 + i * 1.7)
            z = min(0.72, top + (0.13 if (n % 5) > i else 0.0))
            e.matrix_basis = T((x, -0.24, z + 0.045 * abs(S(t * 6 + i * 1.3)))) @ R(0.15 * S(t * 6 + i), 4, "Y")
        return {"pts": {"c": (0.0, -0.3, 1.40)}, "a": a}
    if w == "coca":
        a, b = t - T_COCA, t - T_PUXA
        for i, o in enumerate(O["msg"]):
            r = random.Random(i)
            u = (a * 0.40 + i / 20) % 1
            e = ((-0.02, 0.92), (0.30, 0.92), (-0.32, 0.90))[i % 3]
            p = V((r.uniform(-1.05, 1.05), -0.20, 0.10 + 0.45 * r.random())).lerp(V((e[0], -0.24, e[1])), smooth(u))
            put(o, tuple(p), None, smooth(u / 0.15) * (1 - smooth((u - 0.85) / 0.15)) * smooth((a - 0.4) / 0.5))
        zap = smooth((a - 1.8) / 0.5)
        ways = [[(-0.02, 0.92), (0.0, 0.70), (0.10, 0.52), (0.02, 0.30), (0.10, 0.10)], [(0.30, 0.92), (0.26, 0.72), (0.10, 0.52), (0.02, 0.30), (0.10, 0.10)], [(-0.32, 0.90), (-0.22, 0.58), (0.02, 0.30), (0.06, 0.20), (0.10, 0.10)]]
        for i, o in enumerate(O["spk"]):
            W = ways[i % 3]
            u = (t * 1.1 + i / 9) % 1 * 4
            j = min(3, int(u))
            x, z = lerp(W[j][0], W[j + 1][0], u - j), lerp(W[j][1], W[j + 1][1], u - j)
            put(o, (x, -0.235, z), None, zap)
        k = smooth((b - 0.4) / 0.6) if b > 0 else 0.0
        O["lid2"].scale = (1 - 0.10 * k * (0.7 + 0.3 * S(t * 6)), 1, 1 + 0.10 * k)
        for i, o in enumerate(O["pull"]):                       # the dry scab shrinks and pulls at the skin
            s = -1 if i == 0 else 1
            put(o, (s * (1.06 - 0.06 * S(t * 6)), -0.30, 1.30), (0, PI if i else 0, 0), pop(b, 0.5, 0.3) if b > 0 else 0.0)
        return {"pts": {"n": (0.62, -0.4, 0.34), "s": (0.0, -0.4, 1.46)}, "a": a, "b": b}
    if w == "tira":
        a = t - T_TIRA
        # first half: pulled off, everything falls apart; second half: left alone, new skin
        bad = a < 3.0
        u = smooth((a - 0.5) / 0.6)
        if bad:
            put(O["lid5"], (0.0 + 0.5 * u, 0.18 - 0.3 * u, 1.12 + 0.62 * u), (0, -0.5 * u, 0), 1.0)
            for i, o in enumerate(O["br5"]):
                r = random.Random(i)
                v = max(0.0, a - 0.9 - 0.3 * r.random())
                up = i >= 10
                z0 = 0.36 + 0.13 * (i // 5)
                put(o, (-0.45 + 0.225 * (i % 5) + (0.10 * (r.random() - 0.5) * min(1, v * 3) if up else 0), 0.05 - ((0.07 + 0.013 * (i % 5) + 0.05 * (i // 5 - 2)) * min(1, v * 3) if up else 0), max(0.36 + 0.10 * r.random(), z0 - 1.6 * v * v) if up else z0), (0, (r.random() - 0.5) * 1.4 * min(1, v * 3) if up else 0, 0), 1.0)
        else:
            c = a - 3.0
            fall = smooth((c - 1.3) / 0.7)
            put(O["lid5"], (0.55 * fall, 0.18 - 0.55 * fall, 1.12 - 0.35 * fall * fall + 0.25 * S(PI * fall)), (0, 1.2 * fall, 0), 1.0 - smooth((c - 1.9) / 0.3))
            for i, o in enumerate(O["br5"]):
                put(o, (-0.45 + 0.225 * (i % 5), 0.05, 0.36 + 0.13 * (i // 5)), (0, 0, 0), 1.0)
        put(O["new"], None, None, (0.0 if bad else (1, 1, 1)))
        put(O["no"], (0, -0.5, 1.85), None, pop(a, 1.2, 0.3) if bad else 0.0)
        for i, e in enumerate(O["wk5"]):
            x = -0.36 + 0.24 * i
            z = (0.64 if bad else 1.06) + (0.10 * abs(S(t * 7 + i)) if not bad and a > 4.6 else 0.02 * abs(S(t * 14 + i)))
            ok = bad or a > 4.3
            e.matrix_basis = T((x, -0.26, z)) @ cena.Matrix.Scale(1.0 if ok else 1e-3, 4)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "joelho":
        if row["y"] > 0:
            return ("SEJA SINCERO…", None, GOLD, INK, 62)
        return ("NÃO COÇA… NÃO COÇA…", None, CREAM, INK, 52) if row["g"] < 0 else (["É SUJEIRA?", "TÁ INFLAMADO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 60)
    if w == "obra":
        return ("EMBAIXO TEM UMA OBRA!", None, GOLD, INK, 54)
    if w == "coca":
        return ("OS MESMOS RECADOS…", None, CREAM, INK, 56) if row["a"] < 2.0 else ("…ACORDAM A COCEIRA", None, RED, CREAM, 56) if row["b"] < 0.4 else ("E A CASCA SECA REPUXA", None, TEAL, CREAM, 52)
    return ("ARRANCOU? COMEÇA DE NOVO", None, RED, CREAM, 46) if row["a"] < 3.0 else ("ESPEROU? PELE NOVA!", None, TEAL, CREAM, 56)


EP = dict(
    end=END, title=("POR QUE A", "CASQUINHA COÇA?"), counter=counter, fstop=4.0,
    shots=[(0, "joelho", (0, 0, 1.22), 3.9, -6, 9), (T_GUESS, "joelho", (0, 0, 1.18), 3.7, 5, 9), (T_OBRA, "joelho", (0, 0, 1.18), 3.7, 2, 9), (T_OBRA, "obra", (0, 0, 1.02), 3.7, -3, 6, "cut"), (T_COCA, "obra", (0, 0, 1.02), 3.5, 3, 6), (T_COCA, "coca", (0, 0, 1.02), 3.8, -3, 6, "cut"), (T_PUXA, "coca", (0, 0, 1.04), 3.7, 1, 6), (T_TIRA, "coca", (0, 0, 1.06), 3.6, 3, 6),
           (T_TIRA, "tira", (0, 0, 1.12), 3.9, -3, 6, "cut"), (T_ASK, "tira", (0, 0, 1.10), 3.7, 3, 6), (T_ASK, "joelho", (0, 0, 1.20), 3.9, 4, 9, "cut"), (T_CARD - 0.1, "joelho", (0, 0, 1.20), 3.8, -3, 9), (T_CARD + 1.2, "joelho", (0, 0, 0.80), 7.2, -3, 8)],
    caps=[(0.0, "NEM DÓI MAIS"), (1.6, "MAS COÇA DEMAIS!", GOLD, INK), (T_GUESS, "POR QUÊ?"), (T_OBRA, "A CASCA É O TAPUME"), (T_OBRA + 3.0, "O CORPO FAZ PELE NOVA", TEAL, CREAM), (T_COCA, "O CORPO CHAMA AJUDA"), (T_COCA + 2.8, "E O NERVO ACHA QUE É COCEIRA", TEAL, CREAM), (T_PUXA + 0.4, "AINDA TEM MAIS ISSO"), (T_PUXA + 3.0, "OS CIENTISTAS AINDA ESTUDAM", GOLD, INK),
          (T_TIRA, "E SE ARRANCAR?"), (T_TIRA + 3.2, "ELA CAI SOZINHA", GOLD, INK), (T_ASK, "VOCÊ ARRANCA OU ESPERA?")],
    tags=[(T_OBRA + 0.5, T_COCA, "c", "CASQUINHA", CREAM, INK, 0, 28), (T_COCA + 1.8, T_PUXA + 0.4, "n", "NERVO", GOLD, INK, 0, 26)],
    card=(T_CARD, [(GOLD, "É UMA OBRA", "embaixo nasce pele nova"), (RED, "A OBRA ACORDA A COCEIRA", "e a casca seca repuxa"), (TEAL, "NÃO ARRANCA", "senão começa de novo")], "PRÓXIMO: POR QUE O DESERTO É FRIO DE NOITE?"),
    cues=[(0.9, "squeak.wav", 0.25), (1.6, "ding.wav", 0.3), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_OBRA + 0.5, "knock.wav", 0.25), (T_OBRA + 1.6, "dig.wav", 0.25), (T_OBRA + 2.8, "knock.wav", 0.25), (T_OBRA + 4.6, "knock.wav", 0.25), (T_COCA + 0.4, "sparkle.wav", 0.2), (T_COCA + 1.8, "power-up.wav", 0.3), (T_PUXA + 0.5, "squeak.wav", 0.3),
          (T_TIRA + 0.6, "zip-up.wav", 0.3), (T_TIRA + 1.2, "chains_fall.wav", 0.2), (T_TIRA + 4.4, "puff.wav", 0.3), (T_TIRA + 4.8, "ding.wav", 0.35), (T_ASK, "squeak.wav", 0.3), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

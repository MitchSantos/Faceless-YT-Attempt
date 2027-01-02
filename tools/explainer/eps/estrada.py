"""CuboLab EP124: "Por que a estrada parece molhada?" (hot air bends the light of the sky). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pneu import car  # noqa: E402

END = 42.0
T_GUESS, T_HOT, T_THIN, T_RAY, T_EYE, T_SKY, T_DES, T_ASK, T_CARD = 3.8, 7.4, 10.6, 13.6, 18.6, 23.6, 28.0, 32.4, 36.8
PATH = [(1.02, 0, 2.50), (0.86, 0, 1.32), (0.55, 0, 0.62), (0.16, 0, 0.42), (-0.25, 0, 0.62), (-0.60, 0, 0.93)]


def fluff(name, m, s=1.0):
    return merge(name, [blob("cl", (x * s, 0, z * s), (r * s, r * 0.55 * s, r * 0.8 * s), m, 20) for x, z, r in ((-0.34, 0, 0.24), (-0.08, 0.10, 0.32), (0.24, 0.03, 0.27), (0.46, -0.03, 0.18))])


def build(st):
    M = st.M
    O = {}
    asph, line, blue, wh = mat("asph", (0.24, 0.24, 0.27), 0.85), mat("ln", (0.98, 0.82, 0.30), 0.6), mat("poca", (0.36, 0.66, 0.90), 0.05), mat("cloudw", (0.98, 0.97, 0.95), 0.8)
    # ---- the road ahead of us, and a puddle that runs away
    st.set("estrada", 5.8, 6.4, (0.86, 0.70, 0.42), (0.56, 0.78, 0.92))
    box("rd", (0, 0, 0.02), (2.1, 6.4, 0.08), asph, 0.01)
    for s in (-1, 1):
        box("re", (s * 0.97, 0, 0.066), (0.05, 6.4, 0.012), M["white"], 0.0)
    O["dash"] = [box("da", (0, 0, 0.068), (0.09, 0.56, 0.012), line, 0.004) for _ in range(7)]
    O["pud"] = blob("pd", (0, 0, 0), (0.72, 0.42, 0.012), blue, 40)
    O["pud2"] = blob("pd2", (0, 0, 0), (0.40, 0.20, 0.012), blue, 32)
    O["car"], O["wh"], _ = car(M, "ca", mat("carr", (0.92, 0.34, 0.24), 0.3), mat("tyr", (0.12, 0.12, 0.13), 0.9))
    O["sun"] = ball("sun", (0, 0, 0), 0.34, mat("sunm", (1.0, 0.80, 0.26), 0.5, emit=(1.0, 0.72, 0.22), strength=1.6), 32)
    O["cac"] = [merge("cac", [cyl("k0", (0, 0, 0.36), 0.10, 0.72, mat("cact", (0.34, 0.58, 0.32), 0.8)), blob("k1", (0, 0, 0.72), (0.10, 0.10, 0.10), mat("cact", (0.34, 0.58, 0.32), 0.8), 16), tube("k2", bez([(0.06, 0, 0.36), (0.22, 0, 0.38), (0.24, 0, 0.60)], 8), 0.055, mat("cact", (0.34, 0.58, 0.32), 0.8)), tube("k3", bez([(-0.06, 0, 0.26), (-0.20, 0, 0.28), (-0.22, 0, 0.46)], 8), 0.05, mat("cact", (0.34, 0.58, 0.32), 0.8))]) for _ in range(3)]
    # ---- the air above the asphalt, from the side
    st.set("ar", 5.8, 4.6, (0.86, 0.70, 0.42), (0.80, 0.86, 0.88))
    box("r2", (0, 0, 0.04), (5.6, 2.0, 0.14), asph, 0.02)
    O["hot"] = [box("ht", (0, 0, 0), (2.5, 0.9, 0.20), glass("hot%d" % i, c, a), 0.02) for i, (c, a) in enumerate((((1.0, 0.36, 0.16), 0.42), ((1.0, 0.58, 0.24), 0.30), ((1.0, 0.78, 0.44), 0.18)))]
    O["wave"] = [tube("wv", [(0, 0, 0.05 * k) for k in range(12)], 0.022, mat("wvm", (0.98, 0.46, 0.22), 0.5)) for _ in range(7)]
    O["sky"] = merge("sky", [box("s0", (0, 0, 0), (1.0, 0.16, 0.62), mat("skyb", (0.36, 0.66, 0.92), 0.6), 0.05), *[blob("s1", (x, -0.10, z), (r, 0.05, r * 0.75), wh, 18) for x, z, r in ((-0.20, 0.0, 0.13), (0.0, 0.05, 0.17), (0.20, 0.0, 0.12))]])
    O["ray"] = tube("ray", [(0, 0, 0.01 * k) for k in range(49)], 0.030, mat("raym", (1.0, 0.86, 0.30), 0.4, emit=(1.0, 0.80, 0.25), strength=1.2))
    O["dot"] = ball("dot", (0, 0, 0), 0.075, mat("raym", (1.0, 0.86, 0.30), 0.4), 20)
    O["lin"] = [ball("li", (0, 0, 0), 0.030, mat("linm", (0.94, 0.30, 0.24), 0.5), 12) for _ in range(14)]
    O["p3"] = blob("p3", (0, 0, 0), (0.46, 0.34, 0.012), blue, 36)
    O["y2"] = Boneco(M, you=True, s=1.12)
    # ---- the puddle is a piece of sky
    st.set("ceu", 5.8, 4.8, (0.86, 0.70, 0.42), (0.56, 0.78, 0.92))
    box("r3", (0, 0, 0.04), (5.6, 2.6, 0.14), asph, 0.02)
    O["p4"] = blob("p4", (0, -0.25, 0.115), (1.15, 0.72, 0.014), blue, 48)
    O["c1"], O["c2"] = fluff("fl1", wh, 0.95), fluff("fl2", wh, 0.62)
    O["y4"] = Boneco(M, you=True, s=1.05)
    # ---- the desert
    st.set("deserto", 5.8, 5.0, (0.95, 0.78, 0.48), (0.98, 0.72, 0.46))
    sd = mat("sand", (0.95, 0.76, 0.46), 0.9)
    for x, y, r, h in ((-1.3, 1.5, 1.3, 0.62), (1.1, 1.7, 1.5, 0.50)):
        blob("dn", (x, y, 0.0), (r, 0.7, h), sd, 40)
    O["p5"] = blob("p5", (0.25, 0.55, 0.035), (0.95, 0.34, 0.012), blue, 40)
    O["y5"] = Boneco(M, you=True, s=1.10, cap=mat("capd", (0.98, 0.92, 0.80)))
    O["ph"] = merge("ph5", [box("ph", (0, 0, 0), (0.34, 0.035, 0.58), M["dark"], 0.03), box("ps", (0, 0.020, 0), (0.29, 0.008, 0.50), mat("sd2", (0.96, 0.76, 0.46), 0.6), 0.01), box("pq", (0, 0.025, 0.12), (0.29, 0.008, 0.26), mat("ori", (0.98, 0.66, 0.42), 0.6), 0.01), blob("pw", (0, 0.030, -0.06), (0.11, 0.006, 0.035), blue, 20)])
    O["fl"] = prism("fl", [((0.20 if k % 2 == 0 else 0.055) * math.cos(PI * k / 8), (0.20 if k % 2 == 0 else 0.055) * math.sin(PI * k / 8)) for k in range(16)], 0.02, mat("flash", (1.0, 1.0, 0.92), 0.4, emit=(1.0, 0.98, 0.85), strength=2.0), (0, 0, 0), 0.004)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "estrada":
        v = 1.9
        for i, o in enumerate(O["dash"]):
            y = 3.0 - ((v * t + i * 0.914) % 6.4)
            put(o, (0, y, 0.068), None, max(1e-4, min(1.0, (3.0 - y) * 3, (y + 3.4) * 3)))
        for i, o in enumerate(O["cac"]):
            y = 3.0 - ((v * t + (0.3, 2.6, 4.7)[i]) % 6.2)
            put(o, ((-1.36, 1.36, -1.38)[i], y, 0.03), (0, 0, i), 0.72 * min(1.0, (3.0 - y) * 3, (y + 3.1) * 3))
        u = ((t + 0.8) % 1.9) / 1.9                                       # it comes nearer … and jumps away again
        y = lerp(2.55, 1.35, smooth(u * 1.15))
        wob = 1 + 0.05 * S(t * 17)
        k = min(1.0, u * 9, (1 - u) * 14)
        put(O["pud"], (0.05 * S(t * 9), y, 0.070), None, (max(0.001, k) * wob, max(0.001, k) / wob, 1.0))
        put(O["pud2"], (0.30 + 0.03 * S(t * 11), y - 0.60, 0.070), None, (max(0.001, k) / wob, max(0.001, k) * wob, 1.0))
        put(O["car"], (0.03 * S(t * 2.0), -1.25, 0.06 + 0.008 * S(t * 23)), (0, 0, PI / 2), 0.62)
        for q in O["wh"]:
            q.rotation_euler = (0, t * 9.0, 0)
        put(O["sun"], (0.95, 3.1, 2.55), None, 1 + 0.03 * S(t * 3))
        return {"pts": {"p": (0.0, y, 0.35), "c": (0, -1.25, 1.0)}, "g": t - T_GUESS}
    if w == "ar":
        a, r, e = t - T_HOT, t - T_RAY, t - T_EYE
        for i, o in enumerate(O["hot"]):
            k = pop(a, 0.8 + 0.45 * i, 0.4)
            put(o, (0.80, 0.40, 0.215 + 0.205 * i + 0.006 * S(t * 6 + i)), None, (1, 1, max(0.001, k)))
            show(o, k > 0.01)
        for i, o in enumerate(O["wave"]):
            u = (t * 0.7 + i * 0.37) % 1
            retube(o, [(-0.32 + 0.27 * i + 0.045 * S(k * 0.9 + t * 7 + i), -0.55, 0.14 + 0.62 * u + 0.034 * k) for k in range(12)])
            o.data.bevel_depth = max(1e-4, 0.022 * smooth(min(u, 1 - u) / 0.25) * smooth((a - 0.5) / 0.3) * (1 - smooth(r / 0.2)))      # thin when it starts and when it is gone
            show(o, a > 0.5 and r < 0.2)
            put(o, None, None, 1.0 if (a > 0.5 and r < 0.2) else 0.0)
        P = bez(PATH, 48)
        go = smooth(r / 3.0)
        n = max(1, int(48 * go))
        q = P[:n + 1] + [P[n]] * (48 - n)
        retube(O["ray"], q)
        put(O["ray"], None, None, 1.0 if r > 0.6 else 0.0)
        put(O["dot"], P[n], None, (1.0 if go < 0.99 else 0.0) if r > 0.6 else 0.0)
        put(O["sky"], (0.92, 0.12, 2.50), (0, 0, 0), 1.0 * pop(r, 0.0, 0.4))
        d = (V(PATH[-2]) - V(PATH[-1])).normalized()
        for i, o in enumerate(O["lin"]):                          # the straight line the eye believes in
            put(o, tuple(V(PATH[-1]) + d * (0.13 * (i + 1)) + V((0, -0.10, 0))), None, pop(e, 0.5 + 0.09 * i, 0.2))
        put(O["p3"], (0.62, -0.52, 0.122), None, (max(0.001, pop(e, 2.0, 0.4)) * (1 + 0.04 * S(t * 15)), max(0.001, pop(e, 2.0, 0.4)), 1.0))
        show(O["p3"], e > 2.0)
        O["y2"].set((-0.98, 0.0, 0.11), 0.95 if r > 0 else 0.35, look=(0.0, -0.10), gaze=(0.3, 0.0), armR=(0.5, 0.2) if e < 2.0 else (1.5, 0.15), mouth="o" if e > 2.0 else "flat", brow=0.8 if e > 2 else 0.0, t=t, arrow=r < 0)
        return {"pts": {"h": (0.55, -0.8, 0.48), "s": (0.12, 0, 2.62), "l": (0.16, 0, 0.42), "p": (0.62, -0.6, 0.36)}, "a": a, "r": r, "e": e}
    if w == "ceu":
        x = 0.62 * S(t * 0.9)
        put(O["c1"], (x, 1.0, 2.33), None, 1.0)
        put(O["c2"], (x * 0.62, -0.32, 0.135), (PI / 2, 0, 0), (1.15, 0.03, 1.55))
        O["y4"].set((-0.98, 0.55, 0.11), 0.75, look=(0.0, -0.35), lean=0.10, armL=(0.5, 0.2), armR=(1.3, 0.1), mouth="o", brow=0.9, t=t, arrow=False)
        return {"pts": {"a": (0.35, 0.9, 3.0), "b": (0.15, -0.6, 0.55)}}
    if w == "deserto":
        a, y = t - T_DES, t - T_ASK
        k = 1 + 0.05 * S(t * 13)
        put(O["p5"], (0.25, 0.55, 0.035), None, (k, 1 / k, 1))
        B = O["y5"].set((-0.55, -0.35, 0.03), 2.45 if y < 0 else 0.15, armL=(1.85, 0.85) if y < 0 else (0.3, 0.2), armR=(0.3, 0.2) if y < 0 else (2.4, 0.3 + 0.2 * S(t * 7)), look=(0, 0.02), mouth="smile", t=t, arrow=y > 0)
        top = B.hand(0, (0, 0, -0.34)).translation + V((0.07, -0.02, 0.30))          # beside his head, so the picture on it can be seen
        put(O["ph"], tuple(top), (0.10, 0, PI - 0.12), 1.25 if y < 0 else 0.0)
        f = max(0.0, 1 - abs(a - 2.3) / 0.12)
        put(O["fl"], tuple(top + V((0.13, -0.10, 0.25))), None, f)
        return {"pts": {"p": (0.55, 0.2, 0.42)}, "y": y}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "estrada":
        return ("ELA SEMPRE FOGE", None, CREAM, INK, 56) if row["g"] < 0 else (["ÁGUA?", "ÓLEO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK)
    if w == "ar":
        if row["r"] < 0:
            return ("AR QUENTE É MAIS FINO", None, RED, CREAM, 54)
        return ("A LUZ FAZ CURVA", None, GOLD, INK) if row["e"] < 0 else ("O OLHO SÓ VÊ RETO", None, CREAM, INK, 56)
    if w == "ceu":
        return ("UM PEDAÇO DE CÉU", "NO MEIO DO ASFALTO", TEAL, CREAM)
    return ("O NOME DISSO É MIRAGEM", None, GOLD, INK, 52) if row["y"] < 0 else ("E VOCÊ, JÁ CAIU?", None, GOLD, INK, 56)


EP = dict(
    end=END, title=("POR QUE A ESTRADA", "PARECE MOLHADA?"), counter=counter, fstop=3.4,
    shots=[(0, "estrada", (0, 0.35, 0.80), 5.6, 0, 27), (T_HOT, "estrada", (0, 0.45, 0.80), 5.1, 3, 25), (T_HOT, "ar", (0, 0, 1.40), 5.4, -4, 7, "cut"), (T_RAY, "ar", (0, 0, 1.45), 5.2, 3, 7), (T_SKY, "ar", (0, 0, 1.45), 5.2, -3, 8),
           (T_SKY, "ceu", (0, 0, 1.45), 5.6, -4, 19, "cut"), (T_DES, "ceu", (0, 0, 1.40), 5.2, 4, 19), (T_DES, "deserto", (0, 0, 1.20), 5.0, -4, 11, "cut"), (T_CARD - 0.1, "deserto", (0, 0, 1.05), 4.6, 4, 11), (T_CARD + 1.2, "deserto", (0, 0, 0.70), 7.6, 4, 10)],
    caps=[(0.0, "ESSA POÇA NÃO EXISTE"), (1.9, "VOCÊ CHEGA PERTO… ELA FOGE", GOLD, INK), (T_HOT, "O SOL FERVE O ASFALTO"), (T_HOT + 1.8, "E ELE ESQUENTA O AR COLADO"), (T_THIN + 0.4, "SÓ UMA CAMADA, BEM NO CHÃO", RED, CREAM), (T_RAY, "A LUZ DO CÉU VEM DESCENDO"), (T_RAY + 2.2, "E O AR QUENTE A FAZ VIRAR", GOLD, INK), (T_EYE, "MAS O OLHO SÓ CONHECE LINHA RETA"), (T_EYE + 2.4, "ENTÃO VÊ O CÉU NO CHÃO", RED, CREAM), (T_SKY, "A POÇA É O CÉU, DE CABEÇA PRA BAIXO"), (T_SKY + 2.3, "E O CÉREBRO DIZ: ÁGUA!", GOLD, INK), (T_DES, "NO DESERTO É A MESMA COISA"), (T_DES + 2.1, "NÃO É SONHO: SAI ATÉ NA FOTO", RED, CREAM), (T_ASK, "JÁ CORREU ATRÁS DE UMA?"), (T_ASK + 2.0, "CONTA ONDE FOI", GOLD, INK)],
    tags=[(0.4, T_GUESS, "p", "POÇA?", RED, CREAM, 0, 36), (T_THIN - 0.4, T_RAY, "h", "MUITO QUENTE", RED, CREAM, 0, 32), (T_RAY + 0.4, T_EYE, "s", "CÉU", TEAL, CREAM, 0, 36), (T_EYE + 2.3, T_SKY, "p", "“ÁGUA”", CREAM, INK, 0, 34), (T_SKY + 0.4, T_DES, "a", "A NUVEM", CREAM, INK, 0, 32), (T_SKY + 1.0, T_DES, "b", "A MESMA NUVEM", CREAM, INK, 0, 32), (T_DES + 0.5, T_CARD, "p", "MIRAGEM", CREAM, INK, 0, 34)],
    card=(T_CARD, [(RED, "O ASFALTO ESQUENTA O AR", "só a camada colada no chão"), (GOLD, "O AR QUENTE VIRA A LUZ", "e ela sobe até o seu olho"), (TEAL, "A POÇA É O CÉU", "por isso ela foge de você")], "PRÓXIMO: POR QUE A PREGUIÇA DESCE PRA FAZER COCÔ?"),
    cues=[(0.1, "zip-up.wav", 0.25), (1.9, "slide-down.wav", 0.35), (3.8, "slide-down.wav", 0.30), (5.7, "slide-down.wav", 0.30), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_HOT, "fire_roar.wav", 0.16), *[(T_HOT + 0.8 + 0.45 * i, "boing.wav", 0.2) for i in range(3)], (T_THIN + 0.4, "ding.wav", 0.3), (T_RAY, "sparkle.wav", 0.35), (T_RAY + 2.2, "zip-up.wav", 0.35), (T_EYE + 0.5, "clink.wav", 0.35), (T_EYE + 2.0, "splash.wav", 0.35), (T_SKY, "puff.wav", 0.25), (T_SKY + 2.3, "ding.wav", 0.4), (T_DES + 2.2, "clink.wav", 0.5), (T_ASK, "boing.wav", 0.35), (T_ASK + 2.0, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

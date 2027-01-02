"""CuboLab EP120: "Por que a latinha tem o fundo pra dentro?" (an arch against the pressure). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_IN, T_SIX, T_THIN, T_FLAT, T_POP, T_ARCH, T_DOME, T_ASK, T_CARD = 3.6, 7.4, 10.0, 13.4, 16.8, 18.6, 22.4, 27.4, 31.8, 36.8
R0, H0 = 0.62, 2.05                                             # the can


def can(M, name, body, dome=0.26, cut=False, seg=72):
    """A drinks can standing on z 0, its bottom pushed in by `dome`. cut: only the back half, with a thick edge to look at."""
    al = mat("alu", (0.86, 0.87, 0.90), 0.22)
    out = [(R0 * 0.72, 0.0), (R0 * 0.80, 0.02), (R0 * 0.97, 0.20), (R0, 0.30), (R0, H0 - 0.30), (R0 * 0.88, H0 - 0.08), (R0 * 0.88, H0)]
    bot = [(R0 * 0.66 * math.cos(a), 0.03 + dome * math.sin(a)) for a in [PI / 2 * k / 10 for k in range(11)]]
    q = []
    if not cut:
        q.append(lathe("c0", [(R0 * 1.004, 0.32), (R0 * 1.004, H0 - 0.32)], body, seg=seg))
        q.append(lathe("c1", bot[::-1] + out + [(R0 * 0.80, H0 - 0.03), (0.0, H0 - 0.05)], al, seg=seg))
        q += [blob("c2", (0, -0.16, H0 - 0.02), (0.13, 0.20, 0.022), al, 20), ring("c3", (0, 0.12, H0 + 0.0), 0.11, 0.028, al, seg=24)]
        return merge(name, q)
    n = 40
    prof = bot[::-1] + out
    vs, fs = [], []
    for i in range(n + 1):
        a = PI * i / n
        for (r, z) in prof:
            vs.append((r * math.cos(a), r * math.sin(a), z))
    m = len(prof)
    for i in range(n):
        for j in range(m - 1):
            fs.append((i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j))
    q.append(mesh("c4", vs, fs, al))
    for sx in (-1, 1):
        q.append(tube("c5", [(sx * r, 0, z) for r, z in prof], 0.024, body, res=6))
    q.append(tube("c6", [(R0 * 0.88 * math.cos(a), R0 * 0.88 * math.sin(a), H0) for a in [PI * k / 24 for k in range(25)]], 0.026, al))
    return merge(name, q)


def build(st):
    M = st.M
    O = {}
    red, dark = mat("canr", (0.90, 0.28, 0.24), 0.3), M["dark"]
    # ---- look at the bottom
    st.set("lata", 5.8, 4.6, (0.62, 0.70, 0.74), (0.98, 0.76, 0.42))
    O["can"] = can(M, "can", red)
    O["star"] = prism("star", [((0.34 if k % 2 else 0.15) * math.sin(k * PI / 5), (0.34 if k % 2 else 0.15) * math.cos(k * PI / 5)) for k in range(10)], 0.02, M["white"], bevel=0.0)
    O["you"] = Boneco(M, you=True, s=1.15)
    # ---- cut open: what pushes from the inside
    st.set("corte", 5.8, 4.6, (0.74, 0.66, 0.60), (0.28, 0.42, 0.54))
    O["cut"] = can(M, "cut", red, cut=True)
    cyl("std", (0, 0.15, 0.215), 0.52, 0.37, M["dark"], 48)                  # the cut can stands on a base
    O["liq"] = lathe("lq", [(0.0, 0.33), (R0 * 0.30, 0.30), (R0 * 0.52, 0.20), (R0 * 0.70, 0.07), (R0 * 0.94, 0.24), (R0 * 0.965, 0.34), (R0 * 0.965, 1.55), (0.0, 1.55)], glass("cola", (0.52, 0.26, 0.12), 0.62), seg=64)
    O["bu"] = [ball("bu", (0, 0, 0), 0.036, mat("bubw", (1.0, 0.96, 0.86), 0.3), 12) for _ in range(36)]
    A = [(-0.05, 0.0), (0.05, 0.0), (0.05, 0.24), (0.14, 0.24), (0.0, 0.44), (-0.14, 0.24), (-0.05, 0.24)]
    gd = mat("arrg", (0.99, 0.76, 0.20), 0.35)
    O["ar"] = [prism("ar", A, 0.07, gd, bevel=0.01) for _ in range(8)]
    # ---- a flat bottom
    st.set("reta", 5.8, 4.6, (0.80, 0.72, 0.58), (0.42, 0.60, 0.56))
    O["fc"] = can(M, "fc", mat("canb", (0.30, 0.50, 0.78), 0.3), dome=0.0)
    O["bel"] = blob("bel", (0, 0, 0), (R0 * 0.70, R0 * 0.70, 1.0), mat("alu", (0.86, 0.87, 0.90), 0.22), 40)
    O["y3"] = Boneco(M, you=True, s=1.25)
    # ---- an arch of stones
    st.set("arco", 6.0, 4.6, (0.50, 0.66, 0.42), (0.56, 0.76, 0.90))
    O["stn"] = []
    cs = [mat("st%d" % i, c, 0.9) for i, c in enumerate(((0.80, 0.70, 0.56), (0.72, 0.62, 0.50), (0.86, 0.76, 0.60)))]
    n = 9
    for k in range(n):
        a0, a1 = PI * k / n + 0.012, PI * (k + 1) / n - 0.012
        r0, r1 = 0.80, 1.22
        am = (a0 + a1) / 2
        c = V((1.01 * math.cos(am), 0, 1.01 * math.sin(am)))
        P = [(r0 * math.cos(a0) - c.x, r0 * math.sin(a0) - c.z), (r1 * math.cos(a0) - c.x, r1 * math.sin(a0) - c.z), (r1 * math.cos(a1) - c.x, r1 * math.sin(a1) - c.z), (r0 * math.cos(a1) - c.x, r0 * math.sin(a1) - c.z)]
        O["stn"].append((prism("st", P, 0.80, cs[k % 3], bevel=0.03), c))
    wt = lathe("wt", [(0.0, 0.0), (0.30, 0.0), (0.33, 0.05), (0.33, 0.24), (0.25, 0.32), (0.0, 0.32)], dark, seg=36)
    O["wt"] = [copy(wt) for _ in range(3)]
    wt.location = (0, 0, -60)
    O["y4"] = Boneco(M, you=True, s=0.60)
    # ---- the can again, from below
    st.set("fundo", 5.8, 4.6, (0.62, 0.70, 0.74), (0.88, 0.56, 0.48))
    O["cn2"] = can(M, "cn2", red)
    O["ad"] = [prism("ad", A, 0.07, gd, bevel=0.01) for _ in range(5)]
    O["crush"] = [can(M, "cr%d" % i, m) for i, m in enumerate((red, mat("canb", (0.30, 0.50, 0.78), 0.3)))]
    O["y5"] = Boneco(M, you=True, s=1.35)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "lata":
        q = T((-0.34, -0.10, 1.15)) @ R(0.14 + 0.16 * S(t * 1.1), 4, "Z") @ R(-1.30 + 0.08 * S(t * 1.7), 4, "X") @ T((0, 0, -0.55))
        O["can"].matrix_basis = q @ cena.Matrix.Scale(1.06, 4)
        O["star"].matrix_basis = q @ T((0, -0.665, 1.05))
        O["you"].set((0.98, -0.62, 0.03), -0.62, armL=(0.3, 0.2), armR=(1.9, 0.1), look=(-0.25, 0.18), mouth="o" if t > 0.8 else "smile", brow=0.8, t=t, arrow=t < 3.0)
        return {"pts": {"c": (-0.20, -1.2, 0.34)}, "g": t - T_GUESS}
    if w == "corte":
        a, b = t - T_IN, t - T_SIX
        pr = 1 + 5 * smooth(b / 2.4)
        k = (pr - 1) / 5
        jit = 0.006 * S(t * 40) * k
        put(O["cut"], (jit, 0.15, 0.40), None, 1.10)
        put(O["liq"], (jit, 0.14, 0.40), None, 1.10)
        for i, o in enumerate(O["bu"]):
            u = (t * (0.35 + 0.5 * k) + i * 0.0277 * 5) % 1
            put(o, (0.50 * S(i * 2.39), -0.50 + 0.20 * abs(C(i * 1.3)) - 0.02, 0.75 + 1.30 * u), None, min(1.0, 6 * u, 6 * (1 - u)) * (0.6 + 0.6 * k))
        P = [(1, 0, 0.75), (1, 0, 1.25), (1, 0, 1.75), (-1, 0, 0.75), (-1, 0, 1.25), (-1, 0, 1.75), (0, 1, 2.28), (0, -1, 0.92)]
        for i, (o, (sx, sz, z)) in enumerate(zip(O["ar"], P)):
            s = pop(a, 1.0 + 0.10 * i, 0.3) * lerp(0.45, 1.05, k)
            ps = 0.05 * abs(S(t * 5))
            put(o, (sx * (0.18 + ps), -0.62, z + sz * ps), (0, sx * PI / 2 if sx else (0 if sz > 0 else PI), 0), s)
        return {"pts": {"w": (0.98, -0.3, 1.62)}, "p": pr, "thin": t > T_THIN}
    if w == "reta":
        a, b = t - T_FLAT, t - T_POP
        bl = smooth(b / 0.35)
        if b > 0:
            am = min(0.26, 0.06 + 0.10 * b)
            wob = am * S(5.2 * b) * (1 - smooth((b - 2.0) / 0.4))
        else:
            wob = 0.0
        fall = PI / 2 * smooth((b - 2.2) / 0.60) ** 1.6                # it tips over towards us
        m = R(fall, 4, "X") @ R(wob, 4, "Y")
        ux, uy, uz = m[2][0], m[2][1], m[2][2]                         # its lowest point always rests on the table
        fl, be = math.hypot(ux, uy), max(0.01, 0.20 * bl + 0.01)
        low = min([0.03 * uz - math.sqrt((0.70 * R0 * fl) ** 2 + (be * uz) ** 2 * (bl > 0))] + [z * uz - r_ * fl for r_, z in ((R0 * 0.72, 0.0), (R0 * 0.80, 0.02), (R0 * 0.97, 0.20), (R0, 0.30), (R0, H0 - 0.30))])
        q = T((-0.42, 0.05 + 0.45 * S(fall), 0.03 - low)) @ m
        O["fc"].matrix_basis = q
        O["bel"].matrix_basis = q @ T((0, 0, 0.03)) @ cena.Matrix.Diagonal((1, 1, max(0.01, 0.20 * bl + 0.01), 1))
        ex = b > 0.1
        O["y3"].set((1.02, -0.45, 0.03), -0.55, armL=(2.5, 0.4) if ex else (0.3, 0.2), armR=(2.5, 0.4) if ex else (0.3, 0.2), look=(-0.3, 0.10), mouth="o" if ex else "flat", brow=1.0 if ex else 0.3, hop=0.12 * S(PI * min(1.0, max(0.0, b) / 0.35)), t=t, arrow=False)
        return {"pts": {"b": (-0.42, -0.9, 0.62)}, "b": b}
    if w == "arco":
        a = t - T_ARCH
        for i, (o, c) in enumerate(O["stn"]):
            j = min(i, 8 - i)
            u = smooth((a - 0.05 - 0.16 * j) / 0.3)
            put(o, c + V((0, 0, 0.05 + 1.6 * (1 - u))), None, 1.0 if a > 0.05 + 0.16 * j else 0.0)
        for i, o in enumerate(O["wt"]):
            u = smooth((a - 1.5 - 0.5 * i) / 0.35)
            put(o, (0.0, 0, 1.27 + 0.33 * i + 1.5 * (1 - u * u)), None, 1.0 if a > 1.5 + 0.5 * i else 0.0)
        O["y4"].set((0, -0.10, 0.0), 0.0, armL=(2.6, 0.3 + 0.25 * S(t * 8)), armR=(2.6, 0.3), look=(0, 0.05), mouth="smile", t=t, arrow=False)
        return {"pts": {}, "n": max(0, min(3, int((a - 1.25) / 0.5)))}
    if w == "fundo":
        a, y = t - T_DOME, t - T_ASK
        if y < 0:
            q = T((0, 0.0, 1.50)) @ R(0.30 * S(t * 0.8), 4, "Z") @ R(-1.05, 4, "X") @ T((0, 0, -0.40))
            O["cn2"].matrix_basis = q @ cena.Matrix.Scale(1.30, 4)
            show(O["cn2"], True)
            for i, o in enumerate(O["ad"]):
                b = 2 * PI * i / 5 + 0.3
                p = q @ V((0.52 * C(b), 0.52 * S(b), -0.16 - 0.06 * abs(S(t * 4))))
                e = q @ V((1.05 * C(b), 1.05 * S(b), 0.02))
                an = math.atan2(e.x - p.x, e.z - p.z)
                put(o, (p.x, p.y - 0.1, p.z), (0, an, 0), 0.72 * pop(a, 1.2 + 0.1 * i, 0.3))
            for o in O["crush"]:
                put(o, None, None, 0.0)
            O["y5"].hide()
        else:
            show(O["cn2"], False)
            for o in O["ad"]:
                put(o, None, None, 0.0)
            k = smooth((y - 1.0) / 0.25)
            put(O["crush"][0], (-0.92, -0.2, 0.03), (0, 0, 0.3), (0.62 * (1 + 0.16 * k), 0.62 * (1 + 0.16 * k), 0.62 * (1 - 0.70 * k)))
            put(O["crush"][1], (0.92, -0.2, 0.03), (0, 0, -0.3), 0.62)
            O["y5"].set((0, 0.15, 0.03), 0.0, armL=(1.6, 0.6), armR=(1.6, 0.6), look=(0.45 * S(t * 1.8), -0.05), mouth="smile", t=t, arrow=False)
        return {"pts": {"a": (-0.92, -0.6, 0.66), "b": (0.92, -0.6, 1.52)}, "a": a, "y": y}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "lata":
        return ("UM BURACO NO FUNDO", None, CREAM, INK, 56) if row["g"] < 0 else (["PRA ECONOMIZAR?", "PRA EMPILHAR?"][min(1, int(row["g"] / 1.9))], None, CREAM, INK)
    if w == "corte":
        if row["thin"]:
            return ("PAREDE: MENOS DE 0,1 mm", None, TEAL, CREAM, 52)
        return (f"PRESSÃO: {row['p']:.0f}×", "A DO AR AQUI FORA", RED if row["p"] > 5 else CREAM, CREAM if row["p"] > 5 else INK)
    if w == "reta":
        return ("E SE FOSSE RETO?", None) if row["b"] < 0 else ("ESTUFOU E CAIU", None, RED, CREAM)
    if w == "arco":
        return ("UM ARCO DE PEDRA", None) if row["n"] < 1 else (f"AGUENTA {row['n']}, SEM COLA", None, GOLD, INK, 56)
    return ("O MESMO TRUQUE", None, GOLD, INK) if row["y"] < 0 else ("AMASSA OU NÃO AMASSA?", None, GOLD, INK, 54)


EP = dict(
    end=END, title=("POR QUE A LATINHA TEM", "O FUNDO PRA DENTRO?"), counter=counter, fstop=3.2,
    shots=[(0, "lata", (0.08, 0, 1.25), 5.3, -5, 8), (T_IN, "lata", (0.08, 0, 1.25), 4.9, 4, 7), (T_IN, "corte", (0, 0, 1.45), 5.3, -5, 8, "cut"), (T_THIN, "corte", (0, 0, 1.45), 4.8, 3, 8), (T_THIN + 1.0, "corte", (0.16, 0, 1.34), 4.3, 6, 8), (T_FLAT, "corte", (0.20, 0, 1.33), 4.1, 8, 8),
           (T_FLAT, "reta", (0.05, 0, 1.25), 5.4, -5, 7, "cut"), (T_ARCH, "reta", (0.05, 0, 1.22), 5.1, 4, 7), (T_ARCH, "arco", (0, 0, 1.28), 5.6, -5, 7, "cut"), (T_DOME, "arco", (0, 0, 1.28), 5.2, 4, 7),
           (T_DOME, "fundo", (0, 0, 1.50), 5.2, -4, 5, "cut"), (T_ASK, "fundo", (0, 0, 1.50), 4.8, 3, 5), (T_ASK, "fundo", (0, 0, 1.30), 5.6, -4, 8, "cut"), (T_CARD - 0.1, "fundo", (0, 0, 1.28), 5.3, 4, 8), (T_CARD + 1.2, "fundo", (0, 0, 0.85), 7.9, 4, 7)],
    caps=[(0.0, "JÁ OLHOU EMBAIXO DA LATINHA?"), (2.0, "POR QUE NÃO É RETO?", GOLD, INK), (T_IN, "LÁ DENTRO O GÁS EMPURRA TUDO"), (T_SIX, "ATÉ CERCA DE 6 VEZES MAIS FORTE", RED, CREAM), (T_THIN, "E A PAREDE É FININHA"), (T_FLAT, "COM O FUNDO RETO…"), (T_POP, "ELE ESTUFA E A LATA DANÇA!", GOLD, INK), (T_ARCH, "SOLUÇÃO: A MESMA DAS PONTES"), (T_ARCH + 2.4, "UM ARCO ESPALHA A FORÇA", GOLD, INK), (T_DOME, "O FUNDO É UM ARCO AO CONTRÁRIO"), (T_DOME + 2.2, "O GÁS EMPURRA E ELE SEGURA"), (T_ASK, "AGORA A DÚVIDA QUE DIVIDE TODOS"), (T_ASK + 2.0, "VOCÊ AMASSA A LATINHA?", GOLD, INK)],
    tags=[(0.8, T_IN, "c", "AQUI", RED, CREAM, 0, 34), (T_THIN + 0.8, T_FLAT, "w", "FININHA", CREAM, INK, 0, 28), (T_FLAT + 0.4, T_POP, "b", "RETO", CREAM, INK, 0, 34), (T_POP + 0.2, T_POP + 2.2, "b", "OPA!", RED, CREAM, 0, 36), (T_ASK + 1.2, T_CARD, "a", "AMASSO", RED, CREAM, 0, 30), (T_ASK + 1.4, T_CARD, "b", "NÃO", CREAM, INK, 0, 34)],
    card=(T_CARD, [(RED, "O GÁS EMPURRA FORTE", "até cerca de 6 vezes o ar"), (GOLD, "FUNDO RETO ESTUFA", "e a lata não para em pé"), (TEAL, "O ARCO SEGURA", "com parede de menos de 0,1 mm")], "PRÓXIMO: POR QUE A MAÇÃ FICA MARROM?"),
    cues=[(0.1, "clink.wav", 0.35), (2.0, "ding.wav", 0.35), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.9, "clonk.wav", 0.25), (T_IN, "zip-up.wav", 0.3), *[(T_IN + 1.0 + 0.1 * i, "boing.wav", 0.12) for i in range(8)], (T_SIX, "power-up.wav", 0.4), (T_THIN, "clink.wav", 0.4), (T_FLAT, "puff.wav", 0.25), (T_POP, "clonk_big.wav", 0.5), *[(T_POP + 0.4 + 0.6 * i, "clink.wav", 0.35) for i in range(3)], (T_POP + 2.7, "clonk_big.wav", 0.5), *[(T_ARCH + 0.3 + 0.16 * i, "clonk.wav", 0.35) for i in range(5)], *[(T_ARCH + 1.85 + 0.5 * i, "clonk_big.wav", 0.3) for i in range(3)], (T_ARCH + 3.4, "ding.wav", 0.3), (T_DOME, "sparkle.wav", 0.4), (T_DOME + 2.2, "boing.wav", 0.3), (T_ASK + 1.0, "squeak.wav", 0.5), (T_ASK + 1.05, "clonk.wav", 0.4), (T_ASK + 2.0, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

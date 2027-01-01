"""CuboLab EP131: "Por que o pé formiga?" (a squeezed nerve). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_NERVE, T_MSG, T_KNEE, T_MUTE, T_FREE, T_ANTS, T_TIP, T_ASK, T_CARD = 3.8, 7.4, 10.2, 13.8, 17.0, 20.8, 24.0, 28.2, 32.6, 36.8


def ant(M, s=1.0):
    b = mat("antm", (0.20, 0.11, 0.09), 0.4)
    q = [blob("a0", (0, 0.10 * s, 0), (0.050 * s, 0.070 * s, 0.046 * s), b, 14), ball("a1", (0, 0.0, 0), 0.034 * s, b, 12), ball("a2", (0, -0.070 * s, 0.006 * s), 0.044 * s, b, 12)]
    for sd in (-1, 1):
        for y in (-0.02, 0.01, 0.04):
            q.append(tube("a3", [(sd * 0.02 * s, y * s, 0), (sd * 0.085 * s, y * 1.8 * s, 0.028 * s), (sd * 0.115 * s, y * 2.6 * s, -0.045 * s)], 0.008 * s, b))
        q.append(tube("a4", [(sd * 0.018 * s, -0.10 * s, 0.02 * s), (sd * 0.05 * s, -0.16 * s, 0.05 * s)], 0.006 * s, b))
    return merge("ant", q)


def build(st):
    M = st.M
    O = {}
    # ---- the sofa
    st.set("sofa", 5.8, 4.6, (0.72, 0.52, 0.40), (0.42, 0.60, 0.60))
    sf = mat("sofa", (0.92, 0.62, 0.30), 0.85)
    merge("so", [box("s0", (0.0, 0.55, 0.29), (2.7, 1.05, 0.52), sf, 0.10), box("s1", (0.0, 1.02, 0.86), (2.7, 0.30, 0.95), sf, 0.12), box("s2", (-1.32, 0.55, 0.44), (0.30, 1.05, 0.82), sf, 0.11), box("s3", (1.32, 0.55, 0.44), (0.30, 1.05, 0.82), sf, 0.11)])
    for x in (-0.60, 0.60):
        box("cu", (x, 0.42, 0.60), (1.10, 0.85, 0.16), mat("sofa2", (0.98, 0.72, 0.40), 0.85), 0.07)
    O["you"] = Boneco(M, you=True, s=1.45)
    O["fly"] = [ant(M, 0.95) for _ in range(16)]
    O["star"] = [prism("zz", [(-0.04, 0.16), (0.05, 0.16), (0.01, 0.03), (0.07, 0.03), (-0.05, -0.17), (-0.01, -0.03), (-0.07, -0.03)], 0.03, mat("zapm", (0.98, 0.78, 0.22), 0.4), (0, 0, 0), 0.004) for _ in range(5)]
    # ---- the nerve: a cable from the foot to the head
    st.set("nervo", 5.8, 4.8, (0.82, 0.70, 0.56), (0.28, 0.40, 0.52))
    sk = M["skin"][1]
    O["leg"] = merge("lg", [box("l0", (-0.95, 0.42, 0.62), (0.62, 0.42, 0.95), sk, 0.16), box("l1", (-0.95, 0.24, 0.21), (0.66, 0.86, 0.36), sk, 0.14), *[ball("l2", (-1.18 + 0.115 * k, -0.20, 0.20 - 0.012 * k), 0.085 - 0.007 * k, sk, 16) for k in range(5)]])
    pk = mat("brain", (0.96, 0.62, 0.64), 0.6)
    q = [blob("b0", (s * 0.18, 0.35, 2.72), (0.34, 0.34, 0.34), pk, 28) for s in (-1, 1)]
    rr = random.Random(2)
    for s in (-1, 1):
        for k in range(7):
            a = rr.uniform(0, 2 * PI)
            q.append(tube("b1", bez([(s * 0.18 + 0.28 * math.cos(a + 0.5 * j) * (0.35 + 0.12 * j), 0.04 + 0.03 * j, 2.72 + 0.28 * math.sin(a + 0.5 * j) * (0.35 + 0.12 * j)) for j in range(5)], 14), 0.045, pk))
    O["br"] = join("brn", q)
    O["br"].location = (0.92, 0, 0)
    NP = [(-0.95, 0.05, 0.50), (-0.75, 0.0, 1.05), (-0.20, 0.0, 1.32), (0.25, 0.0, 1.45), (0.70, 0.0, 1.85), (0.92, 0.05, 2.42)]
    O["path"] = bez(NP, 48)
    O["nv"] = tube("nv", O["path"], 0.095, mat("nerve", (0.98, 0.84, 0.36), 0.45))
    O["ves"] = tube("vs", [(p[0], p[1] + 0.13, p[2] - 0.13) for p in O["path"]], 0.055, mat("vess", (0.86, 0.26, 0.24), 0.45))
    O["sig"] = [ball("sg", (0, 0, 0), 0.075, mat("sigm", (0.45, 0.95, 0.98), 0.3, emit=(0.3, 0.9, 1.0), strength=1.6), 16) for _ in range(18)]
    O["wgt"] = join("wg", [box("w0", (0, 0, 0.42), (0.86, 0.80, 0.84), M["accent"], 0.12), box("w1", (0, 0, -0.03), (0.52, 0.66, 0.12), M["accent"], 0.05)])
    O["an2"] = [ant(M, 1.15) for _ in range(18)]
    # ---- the foot, near, full of ants
    st.set("pe", 5.8, 4.6, (0.72, 0.52, 0.40), (0.98, 0.76, 0.44))
    so = mat("sock", (0.94, 0.93, 0.90), 0.9)
    O["ft"] = join("ft", [box("f0", (0, 0.42, 1.25), (0.72, 0.62, 2.1), M["pants"][0], 0.14), box("f1", (0, 0.36, 0.52), (0.62, 0.60, 0.62), so, 0.18), box("f2", (0, -0.06, 0.28), (0.72, 1.30, 0.46), so, 0.20), *[box("f3", (0, 0.36, 0.66 + 0.09 * k), (0.645, 0.625, 0.04), mat("sockr", (0.90, 0.32, 0.26), 0.9), 0.015) for k in range(2)]])
    O["an3"] = [ant(M, 1.0) for _ in range(34)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "sofa":
        tip, y = t - T_TIP, t - T_ASK
        up = smooth((t - 0.9) / 0.35) if tip < 0 else 1.0
        sh = 0.05 * S(t * 34) * (1 if 1.2 < t < T_GUESS + 1.5 and tip < 0 else 0)
        if tip < 0:
            B = O["you"].set((lerp(-0.10, 0.05, up), lerp(0.24, -0.52, up), lerp(0.30, 0.03, up)), 0.12, legs=(1.45 * (1 - up), 1.45 * (1 - up) + 0.75 * up + sh), armL=(0.3 + 0.9 * up, 0.2 + 0.7 * up), armR=(0.3 + 0.9 * up, 0.2 + 0.7 * up), lean=0.10 * up, side=0.10 * up * S(t * 5), look=(0.0, -0.35 * up), mouth="sad" if t > 1.0 else "smile", brow=-0.8 if t > 1.0 else 0.0, t=t)
        elif y < 0:
            k = tip * 1.0
            B = O["you"].set((0.55 * S(k * 1.3), -0.55, 0.03), 0.9 * C(k * 1.3), walk=k * 0.75, look=(0, -0.1), mouth="smile", t=t)
        else:
            B = O["you"].set((0.0, 0.24, 0.30), 0.10, legs=(1.45, 1.45), armL=(0.4, 0.1), armR=(2.5, 0.2 + 0.2 * S(t * 8)), mouth="laugh", t=t)
        f = B.M @ V((0.09, -0.24, 0.10)) if tip < 0 else V((0, 0, 0))
        for i, o in enumerate(O["fly"]):
            on = t > 1.4 + 0.08 * i and tip < 0
            a = t * (2.4 + 0.2 * (i % 4)) + 2.39 * i
            r = 0.20 + 0.05 * (i % 4)
            put(o, tuple(f + V((r * C(a), r * 0.8 * S(a) - 0.04, 0.02 + 0.035 * (i % 5) + 0.05 * S(t * 9 + i)))), (0, 0, a + PI), 1.0 if on else 0.0)
        for i, o in enumerate(O["star"]):
            on = 1.3 < t < T_NERVE and tip < 0 and int(t * 6 + i) % 2 == 0
            a = 0.4 + 0.62 * i
            put(o, tuple(f + V((0.52 * C(a), -0.10, 0.10 + 0.42 * S(a)))), (0, 0.6 - 0.5 * i, 0), 1.0 if on else 0.0)
        return {"pts": {"f": tuple(f + V((0.42, -0.1, 0.62)))}, "g": t - T_GUESS, "tip": tip, "y": y}
    if w == "nervo":
        m, k, q, fr = t - T_MSG, t - T_KNEE, t - T_MUTE, t - T_FREE
        P = O["path"]
        dn = 0.0 if k < 0.3 else min(1.0, ((k - 0.3) / 0.35) ** 2)
        sq = 1.0 if k > 0.62 else 0.0
        if fr > 0:
            dn = 1 - smooth(fr / 0.5)
            sq = 1 - smooth(fr / 0.4)
        z = lerp(3.4, 1.46, dn)
        if fr > 0:
            z = lerp(1.46, 4.6, smooth(fr / 0.8))
        put(O["wgt"], (0.03, 0.0, z), None, (1 + 0.06 * sq * math.exp(-6 * max(0, k - 0.62)), 1, 1 - 0.08 * sq * math.exp(-6 * max(0, k - 0.62))) if k > 0 and z < 4.4 else 0.0)
        tp = [1 - 0.62 * sq * math.exp(-((j - 20.5) / 4.5) ** 2) for j in range(49)]
        dz = [-0.05 * sq * math.exp(-((j - 20.5) / 5) ** 2) for j in range(49)]
        retube(O["nv"], [(p[0], p[1], p[2] + d) for p, d in zip(P, dz)], tp)
        retube(O["ves"], [(p[0], p[1] + 0.13, p[2] - 0.13 * min(1.0, j / 8) + d) for j, (p, d) in enumerate(zip(P, dz))], tp)
        for i, o in enumerate(O["sig"]):
            if fr > 0.5:                                          # all of them at once, wild
                u = (t * (0.9 + 0.13 * (i % 5)) + i * 0.29) % 1
                on = True
            else:
                u = (t * 0.55 + i / 6) % 1
                on = i < 6 and m > -2.2
                if k > 0.62:
                    stop = 0.36
                    on = on and u < stop
            j = min(47.99, u * 48)
            p = V(P[int(j)]).lerp(V(P[int(j) + 1]), j % 1)
            jit = V((0.05 * S(t * 31 + i), 0, 0.05 * S(t * 27 + 2 * i))) if fr > 0.5 else V((0, 0, 0))
            put(o, tuple(p + V((0, -0.085, 0.02)) + jit), None, (min(1.0, 12 * u, 12 * (1 - u)) * (1.0 if fr < 0.5 else 0.85)) if on else 0.0)
        for i, o in enumerate(O["an2"]):
            a = t * (1.5 + 0.2 * (i % 4)) + 2.39 * i
            r = 0.24 + 0.09 * (i % 5)
            put(o, (0.92 + 1.15 * r * C(a), -0.06 - 0.02 * (i % 3), 2.72 + r * S(a)), (PI / 2, 0, 0), pop(fr, 1.0 + 0.05 * i, 0.2) if fr > 1 else 0.0)
        pul = 1 + 0.03 * S(t * 6) + (0.05 * S(t * 25) if fr > 0.8 else 0.0)
        put(O["br"], (0.92, 0, 2.72 * (1 - pul)), None, pul)
        return {"pts": {"p": (-0.95, -0.4, 0.92) if m < 0 else (-1.0, -0.4, 0.86), "b": (0.40, -0.3, 2.62), "n": (-0.42, -0.3, 1.62), "s": (0.42, -0.4, 1.02), "k": (0.03, -0.6, z + 0.42)}, "m": m, "k": k, "q": q, "fr": fr}
    if w == "pe":
        a = t - T_ANTS
        O["ft"].matrix_basis = T((0.02 * S(t * 31), 0, 0.03)) @ R(-0.10 * smooth(a / 0.4) + 0.015 * S(t * 27), 4, "X")
        for i, o in enumerate(O["an3"]):
            u = i * 0.618 % 1
            if i % 3 == 0:                                        # on top of the foot
                x, yy = 0.28 * S(t * 1.3 + 2 * i), lerp(-0.55, 0.0, u) + 0.10 * C(t * 1.7 + i)
                p, rot = V((x, yy, 0.545 + 0.035)), (0, 0, t * 2 + i)
            elif i % 3 == 1:                                      # on its front
                x, z = 0.27 * S(t * 1.1 + 2 * i), lerp(0.16, 0.42, u)
                p, rot = V((x, -0.735, z + 0.03)), (PI / 2, t * 1.5 + i, 0)
            else:                                                 # up the leg
                v = (u + t * 0.16) % 1
                x, z = 0.24 * S(t * 0.9 + 1.7 * i), 0.66 + 0.95 * v
                p, rot = V((x, 0.035 if z < 0.80 else 0.075, z)), (PI / 2, 0.4 * S(t * 2 + i), 0)
            put(o, tuple(p), rot, pop(a, 0.05 * i, 0.2) * (smooth(min(v, 1 - v) / 0.09) if i % 3 == 2 else 1.0))
        return {"pts": {"a": (0.0, -0.9, 0.92)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "sofa":
        if row["y"] > 0:
            return ("QUAL FOI A PIOR HORA?", None, GOLD, INK, 52)
        if row["tip"] > 0:
            return ("ANDA QUE PASSA", None, TEAL, CREAM, 60)
        return ("AI, AI, AI, AI!", None, RED, CREAM, 60) if row["g"] < 0 else (["FALTOU SANGUE?", "TEM FORMIGA?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 60)
    if w == "nervo":
        if row["fr"] > 0:
            return ("SOLTOU: TUDO DE UMA VEZ", None, GOLD, INK, 48)
        if row["k"] < 0:
            return ("“PÉ CHAMANDO!”", None, TEAL, CREAM, 60)
        return ("SENTOU EM CIMA", None, RED, CREAM, 60) if row["q"] < 0 else ("SEM SINAL", None, RED, CREAM)
    return ("SÃO SÓ RECADOS LOUCOS", None, GOLD, INK, 50)


EP = dict(
    end=END, title=("POR QUE O PÉ", "FORMIGA?"), counter=counter, fstop=3.3,
    shots=[(0, "sofa", (0.05, 0, 1.15), 4.4, -5, 8), (T_NERVE, "sofa", (0.10, 0, 0.95), 3.6, 5, 9), (T_NERVE, "nervo", (0.10, 0, 1.68), 5.3, -4, 6, "cut"), (T_KNEE, "nervo", (0.10, 0, 1.68), 5.2, 3, 6), (T_ANTS, "nervo", (0.10, 0, 1.74), 5.1, -3, 6), (T_ANTS, "pe", (0, 0, 0.95), 3.6, -7, 15, "cut"), (T_TIP, "pe", (0, 0, 0.85), 3.1, 7, 16),
           (T_TIP, "sofa", (0, 0, 1.12), 4.4, -4, 8, "cut"), (T_ASK, "sofa", (0, 0, 1.11), 4.3, 1, 8), (T_ASK, "sofa", (0, 0, 1.20), 3.8, -9, 8, "cut"), (T_CARD - 0.1, "sofa", (0, 0, 1.10), 4.1, 4, 8), (T_CARD + 1.2, "sofa", (0, 0, 0.70), 7.2, 4, 8)],
    caps=[(0.0, "SENTOU EM CIMA DA PERNA?"), (1.8, "LEVANTOU… E VEM O FORMIGUEIRO", GOLD, INK), (T_NERVE, "O PÉ FALA COM O CÉREBRO"), (T_NERVE + 2.0, "POR UM CABO: O NERVO", GOLD, INK), (T_MSG + 0.8, "OS RECADOS NÃO PARAM NUNCA"), (T_KNEE, "AÍ VOCÊ SENTA EM CIMA DO CABO"), (T_KNEE + 2.0, "AMASSA O NERVO E O SANGUE DELE", RED, CREAM), (T_MUTE, "OS RECADOS NÃO PASSAM"), (T_MUTE + 2.0, "O PÉ FICA MUDO: DORMIU", GOLD, INK), (T_FREE, "QUANDO VOCÊ SOLTA…"), (T_FREE + 1.6, "OS NERVOS VOLTAM GRITANDO", RED, CREAM), (T_ANTS, "NÃO TEM FORMIGA NENHUMA"), (T_ANTS + 2.0, "O CÉREBRO É QUE NÃO ENTENDE NADA", GOLD, INK), (T_TIP, "MEXER O PÉ AJUDA A ACORDAR"), (T_TIP + 2.0, "SE VIVE ACONTECENDO, FALA COM UM MÉDICO"), (T_ASK, "NO CINEMA? NA ESCOLA? NO BANHEIRO?"), (T_ASK + 2.2, "CONTA A SUA!", GOLD, INK)],
    tags=[(T_NERVE + 0.4, T_KNEE, "p", "PÉ", CREAM, INK, 0, 38), (T_NERVE + 0.7, T_KNEE, "b", "CÉREBRO", CREAM, INK, 0, 32), (T_NERVE + 2.0, T_KNEE, "n", "NERVO", GOLD, INK, 0, 36), (T_KNEE + 0.9, T_FREE, "k", "VOCÊ", CREAM, INK, 0, 36), (T_ANTS + 0.6, T_TIP, "a", "0 FORMIGAS", RED, CREAM, 0, 32)],
    card=(T_CARD, [(RED, "VOCÊ AMASSA O NERVO", "e o sangue que cuida dele"), (GOLD, "O PÉ FICA SEM SINAL", "por isso parece dormindo"), (TEAL, "O FORMIGUEIRO É A VOLTA", "um monte de recado de uma vez")], "PRÓXIMO: POR QUE A BANANA É TORTA?"),
    cues=[(0.1, "clonk.wav", 0.25), (0.9, "boing.wav", 0.35), (1.4, "crowd_walk.wav", 0.18), (1.5, "squeak.wav", 0.3), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_NERVE, "zip-up.wav", 0.35), *[(T_MSG + 0.55 * i, "clink.wav", 0.16) for i in range(6)], (T_KNEE + 0.62, "clonk_big.wav", 0.5), (T_KNEE + 2.0, "squeak.wav", 0.3), (T_MUTE + 2.0, "ding.wav", 0.35), (T_FREE, "zip-up.wav", 0.35), (T_FREE + 0.6, "power-up.wav", 0.35), (T_FREE + 1.6, "sparkle.wav", 0.4), (T_ANTS, "crowd_walk.wav", 0.18), (T_ANTS + 2.0, "ding.wav", 0.35), (T_TIP, "stomp.wav", 0.25), (T_TIP + 1.0, "stomp.wav", 0.2), (T_ASK, "boing.wav", 0.35), (T_ASK + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP156: "Por que a Lua parece gigante?" (it happens in the head). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_SAME, T_RAIL, T_BRAIN, T_SPACE, T_ASK, T_CARD = 4.2, 7.8, 13.6, 20.2, 26.2, 32.4, 36.8


def moon(M, r=0.5):
    m, d = mat("moonm", (0.98, 0.93, 0.78), 0.7, emit=(1.0, 0.92, 0.70), strength=0.32), mat("moond", (0.86, 0.80, 0.64), 0.8, emit=(1.0, 0.92, 0.70), strength=0.16)
    q = [cyl("m0", (0, 0, 0), r, 0.06, m, 64, (PI / 2, 0, 0))]
    for x, z, k in ((-0.30, 0.25, 0.20), (0.22, 0.38, 0.13), (0.34, -0.10, 0.22), (-0.12, -0.32, 0.17), (-0.48, -0.20, 0.11), (0.02, 0.05, 0.09), (0.10, -0.62, 0.10)):
        q.append(cyl("m1", (x * r, -0.034, z * r), k * r, 0.012, d, 30, (PI / 2, 0, 0)))
    return join("moon", q)


def stars(M, n, x, z0, z1, y=2.16, seed=0):
    s = mat("starw", (1, 0.96, 0.8), 0.4, emit=(1, 0.95, 0.75), strength=0.6)
    for k in range(n):
        r = random.Random(k + seed)
        ball("sr", (r.uniform(-x, x), y, r.uniform(z0, z1)), r.choice((0.014, 0.020, 0.026)), s, 8)


def phone(M, pic):
    e = join("phn", [box("p0", (0, 0, 0), (0.62, 0.06, 1.16), M["dark"], 0.07), box("p1", (0, -0.034, 0.03), (0.54, 0.012, 0.98), mat("scrn", (0.09, 0.12, 0.24), 0.4), 0.02), box("p2", (0, -0.042, -0.36), (0.54, 0.012, 0.20), mat("scrc", (0.12, 0.10, 0.12), 0.5), 0.01), cyl("p3", (0, -0.042, -0.51), 0.045, 0.02, M["white"], 24, (PI / 2, 0, 0))])
    if pic:
        d = cyl("p4", (0.05, -0.045, 0.16), 0.030, 0.012, mat("moonm", (0.98, 0.93, 0.78), 0.7, emit=(1.0, 0.92, 0.70), strength=0.32), 24, (PI / 2, 0, 0))
        d.parent = e
    return e


def houses(M, y, z=0.03):
    for i, (x, w, h, c) in enumerate(((-1.75, 0.62, 0.70, (0.34, 0.36, 0.52)), (-1.10, 0.52, 0.52, (0.42, 0.36, 0.48)), (1.02, 0.56, 0.60, (0.36, 0.34, 0.50)), (1.62, 0.62, 0.78, (0.40, 0.38, 0.54)))):
        box("hb", (x, y, z + h / 2), (w, 0.40, h), mat("nh%d" % i, c, 0.8), 0.02)
        prism("hr", [(-w * 0.62, 0), (w * 0.62, 0), (0, 0.30)], 0.46, mat("nroof", (0.24, 0.20, 0.30), 0.8), (x, y, z + h), 0.02)
        for k in range(2):
            box("hw", (x - 0.13 + 0.26 * k, y - 0.205, z + h * 0.52), (0.11, 0.02, 0.15), mat("hwin", (1.0, 0.78, 0.34), 0.4, emit=(1, 0.65, 0.2), strength=0.5), 0.01)


def build(st):
    M = st.M
    O = {}
    # ---- the moon comes up behind the houses
    st.set("rua", 6.0, 4.6, (0.26, 0.34, 0.36), (0.12, 0.16, 0.32), light=0.95)
    stars(M, 26, 2.6, 1.4, 4.4)
    houses(M, 1.35)
    O["mo"] = moon(M, 0.86)
    O["you"] = Boneco(M, you=True, s=1.05)
    O["ph"] = phone(M, True)
    # ---- low and high: the same size
    st.set("regua", 5.8, 4.6, (0.26, 0.34, 0.36), (0.12, 0.16, 0.32), light=0.95)
    stars(M, 22, 2.4, 1.0, 4.2, seed=40)
    houses(M, 1.50)
    O["m2"] = [moon(M, 0.34) for _ in range(2)]
    O["fr"] = ring("frr", (0, 0, 0), 0.40, 0.026, mat("tealr", (0.10, 0.80, 0.72), 0.4, emit=(0.05, 0.75, 0.65), strength=0.35), (PI / 2, 0, 0), 48)
    # ---- the railway
    st.set("trilho", 5.8, 4.6, (0.80, 0.70, 0.56), (0.40, 0.58, 0.66))
    rail = mat("railm", (0.30, 0.28, 0.30), 0.5)
    box("bd", (0, 0.32, 1.52), (2.66, 0.08, 2.86), mat("bdm", (0.93, 0.89, 0.78), 0.8), 0.03)
    for s in (-1, 1):
        tube("rl", [(s * 1.05, 0.25, 0.18), (s * 0.14, 0.25, 2.80)], 0.036, rail)
    for k in range(9):
        u = 1 - (1 - k / 8.6) ** 1.0 * 1.0
        u = 1 - 0.80 ** (k * 1.05)
        z = lerp(0.24, 2.98, u)
        hw = lerp(1.05, 0.14, (z - 0.18) / 2.62) + 0.12 * (1 - u)
        box("sl", (0, 0.262, z), (2 * hw, 0.03, 0.10 * (1 - u) + 0.025), mat("slp", (0.62, 0.46, 0.32), 0.8), 0.008)
    O["bar"] = [box("bar%d" % i, (0, 0, 0), (0.72, 0.09, 0.15), mat("barm%d" % i, c, 0.4, emit=c, strength=0.12), 0.03) for i, c in enumerate(((0.92, 0.30, 0.22), (0.98, 0.72, 0.16)))]
    O["gd"] = [box("gd", (x, 0.12, 1.42), (0.022, 0.03, 2.1), mat("tealr", (0.10, 0.80, 0.72), 0.4, emit=(0.05, 0.75, 0.65), strength=0.35), 0.004) for x in (-0.36, 0.36)]
    # ---- what the brain does
    st.set("cerebro", 5.8, 4.6, (0.80, 0.70, 0.56), (0.24, 0.30, 0.48))
    pk = mat("brainm", (0.94, 0.60, 0.64), 0.6)
    O["br"] = empty("brn")
    q = [blob("b0", (0, 0, 0), (0.46, 0.34, 0.36), pk, 40)]

    def on(x, z):
        return (x, -0.345 * math.sqrt(max(0.0, 1 - (x / 0.46) ** 2 - (z / 0.36) ** 2)) - 0.004, z)

    for k in range(9):                                          # the folds, all over the top and the sides
        x = -0.36 + 0.09 * k
        top, low = 0.335 * math.sqrt(1 - (x / 0.46) ** 2), 0.155 if abs(x) < 0.25 else -0.10
        q.append(tube("b1", [on(x + 0.028 * (1 if j % 2 else -1), lerp(top, low, j / 5)) for j in range(6)], 0.022, mat("brainf", (0.80, 0.40, 0.46), 0.6)))
    q.append(tube("b5", [(0.16, 0.10, -0.26), (0.20, 0.12, -0.42), (0.19, 0.12, -0.52)], 0.075, mat("brainf", (0.80, 0.40, 0.46), 0.6)))
    for s in (-1, 1):
        q += [box("b2", (s * 0.14, -0.345, 0.02), (0.085, 0.03, 0.15), M["eye"], 0.02), tube("b4", [(s * 0.08, -0.355, 0.150), (s * 0.20, -0.335, 0.125)], 0.014, M["eye"])]
    q.append(tube("b3", [(-0.09, -0.335, -0.13), (0, -0.350, -0.165), (0.09, -0.335, -0.13)], 0.014, M["eye"]))
    for o in q:
        o.parent = O["br"]
    O["m4"] = moon(M, 0.42)
    O["cl"] = [blob("cl", (0, 0, 0), (0.30, 0.08, 0.12), M["white"], 26) for _ in range(5)]
    tube("hz", [(-2.4, 0.9, 0.55), (0, 0.9, 0.60), (2.4, 0.9, 0.55)], 0.05, mat("hill", (0.30, 0.50, 0.42), 0.8))
    box("hzb", (0, 1.0, 0.28), (4.9, 0.1, 0.56), mat("hill", (0.30, 0.50, 0.42), 0.8), 0.02)
    # ---- from space
    st.set("espaco", 5.8, 4.6, (0.30, 0.32, 0.40), (0.06, 0.08, 0.17))
    stars(M, 40, 2.6, 0.3, 4.3, seed=80)
    ear = blob("earth", (0, 2.6, -2.55), (4.1, 1.0, 4.1), mat("earthm", (0.22, 0.50, 0.74), 0.5), 72)
    for x, z, a_, b_ in ((-0.9, 1.22, 0.55, 0.16), (0.55, 1.36, 0.42, 0.10), (1.35, 0.98, 0.34, 0.12)):
        blob("ld", (x, 1.63, z - 0.05), (a_, 0.05, b_), mat("landm", (0.40, 0.64, 0.38), 0.7), 26)
    O["m5"] = moon(M, 0.46)
    O["as"] = Boneco(M, you=False, shirt=M["white"], pants=0, s=1.05)
    ball("helm", (0, 0, 0.245), 0.36, glass("helmg", (0.70, 0.88, 0.96), 0.07), 40).parent = O["as"].head
    ring("helr", (0, 0, -0.02), 0.20, 0.045, M["white"], (0, 0, 0), 32).parent = O["as"].head
    box("pack", (0, 0.20, 0.18), (0.34, 0.18, 0.40), mat("packm", (0.78, 0.80, 0.84), 0.5), 0.04).parent = O["as"].body
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "rua":
        y = t - T_ASK
        up = smooth(t / 1.6) if y < 0 else 1.0
        put(O["mo"], (-0.10, 1.80, lerp(0.7, 1.72, up)), None, 1.0)
        shot = (1.7 < t) if y < 0 else True
        p = pop(t, 1.9, 0.35) if y < 0 else 1.0
        O["you"].set((-0.62, -0.55, 0.03), 0.0 if shot and (y > 0 or t > 2.3) else 2.7, armR=(1.55, 0.05) if t > 1.2 else (0.2, 0.1), armL=(0.2, 0.1), look=(0.25, 0.0) if t > 2.3 else (0, 0.2), mouth=("laugh" if y > 0 and S(y * 3) > 0 else "flat") if t > 2.3 else "o", brow=0.6 if t < 2.3 else -0.5, t=t, arrow=True)
        put(O["ph"], (0.56, -1.0, 1.02 + 0.02 * S(t * 2)), (-0.05, 0.05 * S(t * 1.7), 0), max(1e-4, p) * 1.12)
        return {"pts": {"m": (0.60, -1.1, 1.36)}, "g": t - T_GUESS, "y": y}
    if w == "regua":
        a = t - T_SAME
        put(O["m2"][0], (-0.10, 1.05, 1.42), None, 1.0)
        put(O["m2"][1], (0.62, 1.05, 2.62), None, pop(a, 1.0, 0.35))
        u = smooth((a - 2.9) / 0.9)
        put(O["fr"], (lerp(-0.10, 0.62, u), 0.95, lerp(1.42, 2.62, u) - 0.25 * S(PI * u)), None, pop(a, 1.9, 0.3) * 0.94)
        return {"pts": {"l": (-0.10, 0.9, 0.92), "h": (0.62, 0.9, 2.14)}, "a": a}
    if w == "trilho":
        a = t - T_RAIL
        put(O["bar"][0], (0, 0.18, 2.12), None, pop(a, 0.2, 0.3))
        dn = smooth((a - 3.6) / 1.0) * (1 - smooth((a - 5.4) / 0.6))
        put(O["bar"][1], (0, 0.18, lerp(0.82, 1.95, dn)), None, pop(a, 0.5, 0.3))
        for o in O["gd"]:
            show(o, 3.0 < a)
        return {"pts": {"a": (0.86, -0.1, 2.12), "b": (0.74, -0.1, 0.82)}, "a": a}
    if w == "cerebro":
        a = t - T_BRAIN
        for i, o in enumerate(O["cl"]):                         # clouds shrink towards the horizon
            u = (0.10 * t + i / 5) % 1
            k = 1.35 * (1 - u) + 0.22
            put(o, ((-0.75 + 0.10 * i) * (1 - u) + 0.2 * u, 0.82, lerp(2.72, 0.86, u)), None, k * min(1.0, 8 * u, 8 * (1 - u)))
        g = 1 + 0.60 * smooth((a - 3.0) / 0.9)
        put(O["m4"], (0.52, 0.60, 1.46), None, g)
        O["br"].matrix_basis = T((-0.56, -0.45, 0.66 + 0.03 * S(t * 3))) @ R(0.10 * S(t * 2), 4, "Y") @ cena.Matrix.Scale(1.18 + 0.06 * smooth((a - 3.0) / 0.4) * abs(S(t * 8)), 4)
        return {"pts": {"b": (-0.56, -0.9, 0.12)}, "a": a}
    if w == "espaco":
        a = t - T_SPACE
        put(O["m5"], (0.52, 1.30, 1.92), None, 1.0)
        O["as"].set((-0.52 + 0.05 * S(t), -0.45, 0.72 + 0.08 * S(t * 1.3)), 0.25 * S(t * 0.7) + 0.2, armR=(1.9, 0.3), armL=(0.3, 0.6), legs=(0.25 * S(t * 1.2), -0.25 * S(t * 1.2)), look=(0.15, 0.1), mouth="o" if a < 2.4 else "laugh", tilt=0.10 * S(t * 0.8), t=t, arrow=False)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "rua":
        if row["y"] > 0:
            return ("CADÊ A LUA NA FOTO?", None, GOLD, INK, 54)
        return ("NO OLHO: LUONA!", None, GOLD, INK, 60) if t < 2.1 else ("NA FOTO: UM GRÃO", None, RED, CREAM, 58) if row["g"] < 0 else (["ELA CHEGOU PERTO?", "É LENTE DO AR?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 58)
    if w == "regua":
        return ("BAIXA × ALTA", None, CREAM, INK, 62) if row["a"] < 3.7 else ("IGUALZINHA!", None, TEAL, CREAM)
    if w == "trilho":
        a = row["a"]
        return ("QUAL É MAIOR?", None, GOLD, INK, 62) if a < 3.0 else ("MESMO TAMANHO!", None, TEAL, CREAM, 60)
    if w == "cerebro":
        return ("“LÁ LONGE? ENTÃO É GRANDE!”", None, GOLD, INK, 44) if row["a"] > 2.8 else ("O CÉREBRO CHUTA", None, CREAM, INK, 58)
    return ("ATÉ LÁ DE CIMA", "ASTRONAUTAS TAMBÉM VEEM", TEAL, CREAM, 60)


EP = dict(
    end=END, title=("POR QUE A LUA", "PARECE GIGANTE?"), counter=counter, fstop=4.0,
    shots=[(0, "rua", (0, 0, 1.18), 4.9, -3, 5), (T_GUESS, "rua", (0, 0, 1.18), 4.6, 3, 5), (T_SAME, "rua", (0, 0, 1.18), 4.5, -3, 5), (T_SAME, "regua", (0.10, 0, 1.55), 4.8, -3, 4, "cut"), (T_RAIL, "regua", (0.10, 0, 1.58), 4.5, 3, 4), (T_RAIL, "trilho", (0, 0, 1.45), 4.9, -3, 4, "cut"), (T_BRAIN, "trilho", (0, 0, 1.45), 4.7, 3, 4), (T_BRAIN, "cerebro", (0, 0, 1.32), 4.7, -3, 5, "cut"), (T_SPACE, "cerebro", (0, 0, 1.32), 4.5, 3, 5), (T_SPACE, "espaco", (0, 0, 1.30), 4.7, -3, 4, "cut"), (T_ASK, "espaco", (0, 0, 1.30), 4.5, 3, 4),
           (T_ASK, "rua", (0, 0, 1.18), 4.6, 4, 5, "cut"), (T_CARD - 0.1, "rua", (0, 0, 1.18), 4.5, -3, 5), (T_CARD + 1.2, "rua", (0, 0, 0.85), 7.4, -3, 6)],
    caps=[(0.0, "OLHA O TAMANHO DESSA LUA!"), (2.1, "NA FOTO, UM GRÃO DE ARROZ", RED, CREAM), (T_GUESS, "QUEM ESTÁ MENTINDO?"), (T_SAME, "BAIXINHA OU LÁ NO ALTO…"), (T_SAME + 1.9, "MEDINDO COM A MESMA ARGOLA:"), (T_SAME + 3.8, "ELA NÃO CRESCEU NADA", TEAL, CREAM), (T_RAIL, "QUAL BARRA É MAIOR?", GOLD, INK), (T_RAIL + 3.0, "NENHUMA. PODE MEDIR!", TEAL, CREAM), (T_RAIL + 4.8, "O DESENHO ENGANA O CÉREBRO"), (T_BRAIN, "PERTO DO CHÃO, TUDO ENCOLHE"), (T_BRAIN + 1.5, "NUVEM LONGE FICA PEQUENA"), (T_BRAIN + 3.0, "A LUA NÃO. ENTÃO ELE AUMENTA!", GOLD, INK), (T_BRAIN + 4.7, "É A IDEIA MAIS CONHECIDA"), (T_SPACE, "SÓ QUE NO ESPAÇO TAMBÉM ACONTECE"), (T_SPACE + 2.2, "A NASA AVISA: NÃO TÁ RESOLVIDO", RED, CREAM), (T_SPACE + 4.4, "TODO MUNDO VÊ, NINGUÉM FECHOU"), (T_ASK, "SUA FOTO DA LUA SAIU BOA?"), (T_ASK + 1.8, "OU VIROU UM PONTINHO?", GOLD, INK)],
    tags=[(2.6, T_GUESS, "m", "A LUA", GOLD, INK, 0, 28), (T_SAME + 0.3, T_RAIL, "l", "BAIXA", GOLD, INK, 0, 30), (T_SAME + 1.3, T_RAIL, "h", "ALTA", CREAM, INK, 0, 30)],
    card=(T_CARD, [(TEAL, "MESMO TAMANHO", "na foto, baixa e alta são iguais"), (GOLD, "O CÉREBRO AUMENTA", "acha que ela está mais longe"), (RED, "AINDA EM ABERTO", "ninguém explicou tudo até hoje")], "PRÓXIMO: TEM ÁGUA NA CORCOVA DO CAMELO?"),
    cues=[(0.1, "power-up.wav", 0.35), (1.9, "clink.wav", 0.45), (2.3, "clonk.wav", 0.35), (T_GUESS, "squeak.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_SAME + 1.0, "puff.wav", 0.3), (T_SAME + 1.9, "clink.wav", 0.35), (T_SAME + 3.8, "ding.wav", 0.45), (T_RAIL + 0.2, "clonk.wav", 0.35), (T_RAIL + 0.5, "clonk.wav", 0.35), (T_RAIL + 3.0, "ding.wav", 0.4), (T_RAIL + 3.7, "slide-down.wav", 0.25), (T_BRAIN + 1.5, "puff.wav", 0.25), (T_BRAIN + 3.0, "power-up.wav", 0.45), (T_SPACE, "wind_mighty.wav", 0.12), (T_SPACE + 2.2, "clonk.wav", 0.35), (T_ASK, "clink.wav", 0.4), (T_ASK + 1.8, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

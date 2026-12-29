"""CuboLab EP182: "Por que o deserto é frio de noite?" (no blanket of water in the air). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import arrow  # noqa: E402

END = 42.0
T_GUESS, T_DIA, T_COBERTOR, T_NOITE, T_CASA, T_ASK, T_CARD = 4.2, 7.8, 13.6, 20.2, 26.4, 32.4, 36.8


def dune(name, m, x, y, w, h):
    P = [(-w, 0.0)] + [(-w + 2 * w * k / 30, h * (0.5 + 0.5 * math.cos(PI * (k / 15 - 1))) ** 1.3) for k in range(31)] + [(w, 0.0)]
    return prism(name, P, 0.8, m, (x, y, 0.0), 0.02)


def cactus(M, x, y, s=1.0):
    g = mat("cact", (0.28, 0.54, 0.32), 0.8)
    e = empty("cc", (x, y, 0))
    q = [tube("c0", [(0, 0, 0), (0, 0, 0.5), (0, 0, 0.92)], 0.12, g), ball("c1", (0, 0, 0.92), 0.12, g, 20)]
    for sg, z in ((-1, 0.42), (1, 0.55)):
        q += [tube("c2", [(0, 0, z), (sg * 0.22, 0, z + 0.02), (sg * 0.27, 0, z + 0.12), (sg * 0.27, 0, z + 0.30)], 0.07, g), ball("c3", (sg * 0.27, 0, z + 0.30), 0.07, g, 16)]
    for o in q:
        o.parent = e
    e.scale = (s,) * 3
    return e


def thermo(M, x, y, z0):
    """A big thermometer; returns the column."""
    g = glass("thg", (0.92, 0.97, 1.0), 0.16)
    cyl("t0", (x, y, z0 + 0.72), 0.095, 1.35, g, 30), ball("t1", (x, y, z0), 0.17, mat("redk", (0.88, 0.16, 0.14), 0.4), 26)
    for i in range(9):
        box("t2", (x + 0.15, y - 0.02, z0 + 0.26 + 0.13 * i), (0.09 if i % 2 else 0.14, 0.02, 0.014), M["dark"], 0.0)
    return box("t3", (x, y - 0.0, z0 + 0.5), (0.085, 0.085, 1.0), mat("redk", (0.88, 0.16, 0.14), 0.4), 0.0)


def build(st):
    M = st.M
    O = {}
    sand, sand2 = mat("sand", (0.92, 0.70, 0.38), 0.95), mat("sand2", (0.82, 0.58, 0.30), 0.95)
    sun = mat("sunm", (1.0, 0.74, 0.16), 0.5, emit=(1, 0.65, 0.08), strength=0.35)
    # ---- day and night
    st.set("dia", 6.0, 4.8, (0.90, 0.68, 0.38), (0.58, 0.80, 0.92))
    dune("d0", sand2, -0.7, 1.3, 1.5, 0.75), dune("d1", sand, 0.9, 1.0, 1.4, 0.55), cactus(M, -1.10, 0.75, 0.85)
    O["sun"] = ball("sun", (0, 0, 0), 0.24, sun, 30)
    O["moon"] = ball("moon", (0, 0, 0), 0.19, mat("moonm", (0.90, 0.90, 0.82), 0.7, emit=(0.8, 0.85, 0.9), strength=0.2), 28)
    O["you"] = Boneco(M, you=True, s=1.05)
    O["sw"] = [ball("sw", (0, 0, 0), 0.026, mat("swm", (0.30, 0.68, 0.98), 0.2), 12) for _ in range(4)]
    O["bl"] = join("bl", [blob("b0", (0, 0.02, 0.36), (0.30, 0.23, 0.34), mat("blk", (0.86, 0.26, 0.30), 0.95), 26), ring("b1", (0, 0.0, 0.62), 0.15, 0.06, mat("blk2", (0.98, 0.84, 0.62), 0.95), (0.12, 0, 0), 30)])
    O["th"] = thermo(M, 0.92, -0.25, 0.42)
    # ---- a blanket of air, or none
    st.set("manta", 6.0, 4.8, (0.90, 0.68, 0.38), (0.16, 0.20, 0.36))
    box("mid", (0, 0.4, 1.0), (0.05, 2.0, 1.95), M["white"], 0.01)
    box("gr", (-0.66, 0.4, 0.06), (1.24, 2.0, 0.08), mat("grass", (0.38, 0.58, 0.30), 0.9), 0.01), box("gs", (0.66, 0.4, 0.06), (1.24, 2.0, 0.08), sand, 0.01)
    for x in (-1.0, -0.40):
        tube("tr", [(x, 0.7, 0.08), (x, 0.7, 0.55)], 0.05, mat("wood", (0.50, 0.34, 0.22), 0.8)), ball("tl", (x, 0.7, 0.70), 0.24, mat("leafg", (0.30, 0.52, 0.24), 0.8), 24)
    cactus(M, 0.95, 0.75, 0.75)
    O["cl"] = [join("cl", [blob("c", (dx, 0, dz), (r * 1.2, 0.14, r), mat("cldd", (0.70, 0.76, 0.84), 0.95), 18) for dx, dz, r in ((0, 0, 0.20), (0.24, -0.03, 0.15), (-0.25, -0.04, 0.14))]) for _ in range(2)]
    O["va"] = [ball("va", (0, 0, 0), 0.036, mat("vap", (0.62, 0.80, 0.96), 0.4), 12) for _ in range(26)]
    hot = mat("hotm", (1.0, 0.46, 0.14), 0.4, emit=(1, 0.3, 0.05), strength=0.3)
    O["hl"], O["hr"] = [arrow("ha", hot, 0.34, 0.11) for _ in range(5)], [arrow("ha", hot, 0.34, 0.11) for _ in range(5)]
    # ---- the sand gives everything back
    st.set("areia", 6.0, 4.8, (0.90, 0.68, 0.38), (0.12, 0.15, 0.30))
    O["bed"] = box("bed", (0, 0.35, 0.42), (2.4, 1.0, 0.76), tint("bedm", 0.0, True), 0.04)
    for i in range(26):
        r = random.Random(i)
        ball("gr", (r.uniform(-1.1, 1.1), r.uniform(-0.12, 0.7), 0.80), r.uniform(0.03, 0.06), sand2, 10)
    O["h3"] = [arrow("ha", hot, 0.40, 0.13) for _ in range(6)]
    O["th3"] = thermo(M, 0.92, -0.55, 0.42)
    # ---- who lives there
    st.set("toca", 6.0, 4.8, (0.90, 0.68, 0.38), (0.62, 0.80, 0.90))
    prism("cut", [(-1.45, 0.02), (1.45, 0.02), (1.45, 1.02), (0.92, 1.04), (0.80, 0.80), (0.58, 0.52), (0.30, 0.36), (-0.62, 0.34), (-0.70, 0.52), (-0.50, 0.70), (0.10, 0.70), (0.44, 0.84), (0.58, 1.05), (-1.45, 1.05)], 0.9, sand, (0, 0.45, 0), 0.02)
    box("bk", (0, 0.92, 0.55), (2.9, 0.05, 1.0), sand2, 0.0)
    fx, wh = mat("fox", (0.94, 0.78, 0.52), 0.85), mat("foxw", (0.98, 0.93, 0.82), 0.85)
    F = O["fx"] = empty("fx")
    H = O["fh"] = empty("fh", parent=F)
    q = [blob("f0", (0.05, 0, 0.13), (0.23, 0.12, 0.12), fx, 26), blob("f1", (0.33, 0, 0.10), (0.16, 0.06, 0.06), fx, 18), blob("f2", (0.47, 0, 0.12), (0.05, 0.045, 0.045), mat("foxd", (0.42, 0.26, 0.16), 0.9), 14)]
    for o in q:
        o.parent = F
    q = [blob("h0", (0, 0, 0), (0.135, 0.115, 0.115), fx, 26), blob("h1", (-0.10, -0.02, -0.035), (0.09, 0.055, 0.05), wh, 18), ball("h2", (-0.185, -0.03, -0.025), 0.021, M["dark"], 12)]
    for s in (-1, 1):
        q.append(prism("h3", [(-0.055, 0.0), (0.055, 0.0), (0.03 * s, 0.27)], 0.03, fx, (0.03 + 0.075 * s, 0.01, 0.075), 0.008, (0, 0.28 * s, 0)))
        q.append(prism("h4", [(-0.032, 0.02), (0.032, 0.02), (0.02 * s, 0.21)], 0.012, mat("foxp", (0.92, 0.60, 0.50), 0.85), (0.03 + 0.075 * s, -0.018, 0.075), 0.003, (0, 0.28 * s, 0)))
    O["fe"] = [ball("he", (dx, -0.108, 0.022), 0.022, M["eye"], 12) for dx in (-0.075, 0.035)]
    for o in q + O["fe"]:
        o.parent = H
    O["sun5"] = ball("sun", (0, 0, 0), 0.22, sun, 30)
    O["moon5"] = ball("moon", (0, 0, 0), 0.18, mat("moonm", (0.90, 0.90, 0.82), 0.7, emit=(0.8, 0.85, 0.9), strength=0.2), 28)
    return O


SKY_D, SKY_N = (0.58, 0.80, 0.92), (0.07, 0.10, 0.24)


def column(o, z0, k):
    """k 0..1 = how high the red stands."""
    h = 0.12 + 1.15 * k
    put(o, (o.location.x, o.location.y, z0 + 0.10 + h / 2), None, (1, 1, h))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "dia":
        y = t - T_ASK
        if y > 0:
            n = 0.5 - 0.5 * C(y * 1.6)
        else:
            n = smooth((t - 1.7) / 0.9) if t < T_DIA else 0.0
        st.sets["dia"]["wall"].color = tuple(lerp(a, b, n) for a, b in zip(SKY_D, SKY_N)) + (1,)
        put(O["sun"], (-0.55, 1.6, lerp(2.12, 0.1, n)), None, 1.0)
        put(O["moon"], (-0.30, 1.6, lerp(0.2, 2.14, n)), None, 1.0)
        cold = n > 0.6
        b = O["you"].set((-0.05 + 0.012 * S(t * 45) * cold, -0.1, 0.03), 0.0, armL=(0.7, -0.35) if cold else (0.25, 0.35), armR=(0.7, -0.35) if cold else (2.3 + 0.12 * S(t * 7), -0.1), look=(0.05, 0.0), mouth="sad" if cold else "o", brow=-0.4 if cold else 0.5, t=t, arrow=y > 0 or t > T_GUESS)
        for i, o in enumerate(O["sw"]):
            u = (t * 0.6 + i / 4) % 1
            p = b.at(((-0.235, 0.235)[i % 2], -0.05, 0.36 - 0.30 * u))
            put(o, tuple(p), None, 1.1 * S(PI * u) if not cold else 0.0)
        q = b.at((0, 0, 0))
        put(O["bl"], (q.x, -0.1, 0.10), None, 1.0 * smooth((n - 0.55) / 0.3))
        column(O["th"], 0.42, lerp(0.88, 0.10, n))
        return {"pts": {}, "g": t - T_GUESS, "y": y, "n": n}
    if w == "manta":
        a = t - T_COBERTOR
        for i, o in enumerate(O["cl"]):
            put(o, (-0.92 + 0.56 * i + 0.03 * S(t + i), 0.35, 1.66 + 0.05 * i), None, 1.0)
        for i, o in enumerate(O["va"]):
            r = random.Random(i)
            put(o, (r.uniform(-1.18, -0.12) + 0.03 * S(t * 1.3 + i), -0.1 + 0.6 * r.random(), 0.95 + 0.55 * r.random() + 0.03 * C(t * 1.1 + i)), None, 1.0)
        for i, o in enumerate(O["hl"]):                         # up, against the blanket, down again
            u = (a * 0.40 + i / 5) % 1
            x = -1.05 + 0.20 * i
            up = u < 0.5
            z = lerp(0.35, 1.30, u * 2) if up else lerp(1.30, 0.35, u * 2 - 1)
            f = smooth(min(u, 1 - u, abs(u - 0.5)) / 0.06)
            put(o, (x, -0.22, z), (0, -PI / 2 if up else PI / 2, 0), 0.75 * f)
        for i, o in enumerate(O["hr"]):                         # up and gone
            u = (a * 0.45 + i / 5) % 1
            put(o, (0.26 + 0.20 * i, -0.22, lerp(0.30, 2.05, u)), (0, -PI / 2, 0), 0.75 * smooth(u / 0.1) * (1 - smooth((u - 0.85) / 0.15)))
        return {"pts": {"l": (-0.64, -0.4, 0.20), "r": (0.64, -0.4, 0.20)}, "a": a}
    if w == "areia":
        a = t - T_NOITE
        k = 1 - smooth((a - 0.6) / 3.6)
        O["bed"].color = tuple(lerp(x, y, k) for x, y in zip((0.50, 0.50, 0.62), (0.98, 0.42, 0.14))) + (1,)
        for i, o in enumerate(O["h3"]):
            u = (a * 0.6 + i / 6) % 1
            put(o, (-1.0 + 0.28 * i, -0.25, lerp(1.0, 2.0, u)), (0, -PI / 2, 0), smooth(u / 0.1) * (1 - smooth((u - 0.8) / 0.2)) * (0.15 + 0.85 * k) * (k > 0.02))
        column(O["th3"], 0.42, lerp(0.10, 0.88, k))
        return {"pts": {"s": (-0.35, -0.6, 0.42)}, "a": a, "k": k}
    if w == "toca":
        a = t - T_CASA
        n = smooth((a - 2.6) / 0.8)
        st.sets["toca"]["wall"].color = tuple(lerp(x, y, n) for x, y in zip(SKY_D, SKY_N)) + (1,)
        put(O["sun5"], (-0.75, 1.7, lerp(1.95, 0.4, n)), None, 1.0)
        put(O["moon5"], (-0.62, 1.7, lerp(0.5, 1.98, n)), None, 1.0)
        out = smooth((a - 3.6) / 1.1)
        way = [V((-0.22, 0.0, 0.36)), V((0.42, 0.0, 0.44)), V((0.72, 0.0, 0.80)), V((0.55, 0.0, 1.06)), V((0.10, 0.0, 1.06))]
        f = out * 4
        j = min(3, int(f))
        p = way[j].lerp(way[j + 1], f - j)
        go = out > 0.02
        face = 0.0 if not go or out > 0.55 else PI
        tl = 0.0 if not go or out > 0.7 else -0.5
        O["fx"].matrix_basis = T((p.x, -0.12, p.z)) @ R(tl * (1 if face == 0 else -1), 4, "Y") @ R(face, 4, "Z") @ cena.Matrix.Scale(1.15, 4)
        lift = 0.13 * smooth(out / 0.2)
        O["fh"].matrix_basis = T((-0.19, 0, 0.13 + lift)) @ R(0.06 * S(t * 2) - 0.25 * (1 - smooth(out / 0.2)), 4, "Y")
        for o in O["fe"]:
            put(o, None, None, (1, 1, 0.16 if not go else 1.0))
        return {"pts": {"f": (0.0, -0.4, 0.22)}, "a": a, "n": n}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "dia":
        if row["y"] > 0:
            return ("CALOR OU FRIO?", None, GOLD, INK, 62)
        if row["g"] > 0 and t < T_DIA:
            return (["O SOL APAGA?", "O VENTO LEVA TUDO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 58)
        return ("DE DIA: CERCA DE 38 °C", None, RED, CREAM, 52) if row["n"] < 0.5 else ("DE NOITE: 4 °C ABAIXO DE ZERO", None, TEAL, CREAM, 42)
    if w == "manta":
        return ("COM VAPOR… E SEM", None, CREAM, INK, 58) if row["a"] < 2.8 else ("AR SECO = SEM COBERTOR", None, GOLD, INK, 50)
    if w == "areia":
        return ("O CALOR VAI EMBORA…", None, RED, CREAM, 56) if row["k"] > 0.3 else ("…E A AREIA ESFRIA", None, TEAL, CREAM, 56)
    return ("DE DIA: TODO MUNDO NA TOCA", None, CREAM, INK, 46) if row["n"] < 0.5 else ("DE NOITE: HORA DE SAIR", None, GOLD, INK, 50)


EP = dict(
    end=END, title=("POR QUE O DESERTO", "É FRIO DE NOITE?"), counter=counter, fstop=4.0,
    shots=[(0, "dia", (0, 0, 1.22), 4.2, -4, 6), (T_GUESS, "dia", (0, 0, 1.22), 4.0, 4, 6), (T_COBERTOR, "dia", (0, 0, 1.20), 3.9, -2, 6), (T_COBERTOR, "manta", (0, 0, 1.16), 4.1, -2, 6, "cut"), (T_NOITE, "manta", (0, 0, 1.14), 3.9, 2, 6), (T_NOITE, "areia", (0, 0, 1.16), 4.0, -4, 7, "cut"), (T_CASA, "areia", (0, 0, 1.14), 3.8, 3, 7),
           (T_CASA, "toca", (0, 0, 1.10), 3.9, -3, 5, "cut"), (T_ASK, "toca", (0, 0, 1.08), 3.7, 3, 5), (T_ASK, "dia", (0, 0, 1.22), 4.1, 4, 6, "cut"), (T_CARD - 0.1, "dia", (0, 0, 1.22), 4.0, -3, 6), (T_CARD + 1.2, "dia", (0, 0, 0.80), 7.2, -3, 6)],
    caps=[(0.0, "NO SAARA, DE DIA…"), (1.9, "E DE NOITE, ISSO!", GOLD, INK), (T_GUESS, "CADÊ O CALOR?"), (T_DIA, "O SOL ESQUENTA A AREIA RÁPIDO"), (T_DIA + 3.0, "MAS QUEM SEGURA ESSE CALOR?", GOLD, INK), (T_COBERTOR, "O VAPOR DO AR É UM COBERTOR"), (T_COBERTOR + 2.8, "NO DESERTO QUASE NÃO TEM", TEAL, CREAM), (T_NOITE, "O SOL SE PÔS"), (T_NOITE + 3.0, "NADA SEGURA O CALOR", GOLD, INK),
          (T_CASA, "OS BICHOS JÁ SABEM"), (T_CASA + 3.0, "A RAPOSINHA SAI NO FRESCO", GOLD, INK), (T_ASK, "O QUE VOCÊ AGUENTA MELHOR?")],
    tags=[(T_COBERTOR + 0.6, T_NOITE, "l", "FLORESTA", CREAM, INK, 0, 26), (T_COBERTOR + 0.6, T_NOITE, "r", "DESERTO", CREAM, INK, 0, 26), (T_NOITE + 0.5, T_CASA, "s", "AREIA", CREAM, INK, 0, 26), (T_CASA + 0.6, T_CASA + 3.4, "f", "RAPOSA DO DESERTO", CREAM, INK, 0, 24)],
    card=(T_CARD, [(RED, "DE DIA A AREIA FERVE", "sol direto, quase sem nuvem"), (TEAL, "O AR É SECO", "não tem cobertor"), (GOLD, "O CALOR SOBE E SOME", "de noite sobra o frio")], "PRÓXIMO: COMO A BORRACHA APAGA O LÁPIS?"),
    cues=[(0.2, "fire_roar.wav", 0.10), (1.8, "wind_mighty.wav", 0.14), (2.3, "squeak.wav", 0.25), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_DIA + 0.3, "power-up.wav", 0.3), (T_DIA + 3.0, "ding.wav", 0.3), (T_COBERTOR + 0.6, "puff.wav", 0.25), (T_COBERTOR + 2.8, "ding.wav", 0.3), (T_NOITE + 0.8, "slide-down.wav", 0.3), (T_NOITE + 3.0, "wind_mighty.wav", 0.12),
          (T_CASA + 2.7, "slide-down.wav", 0.15), (T_CASA + 3.7, "squeak.wav", 0.3), (T_CASA + 4.6, "ding.wav", 0.3), (T_ASK, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

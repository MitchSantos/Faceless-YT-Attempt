"""CuboLab EP136: "O golfinho dorme com meio cérebro" (one half at a time). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from bichos import Dolphin  # noqa: E402

END = 42.0
T_GUESS, T_BRAIN, T_LEFT, T_SWAP, T_WHY, T_AIR, T_EYE, T_DAYS, T_ASK, T_CARD = 3.8, 7.6, 10.6, 13.8, 17.4, 20.6, 24.2, 28.0, 32.8, 36.8


def waves(name, m, y, z, w=6.2, n=60):
    """A strip of water surface that moves (see swell)."""
    vs = [(-w / 2 + w * k / n, y, z) for k in range(n + 1)] + [(-w / 2 + w * k / n, y, -0.02) for k in range(n + 1)]
    fs = [(k, k + 1, n + 2 + k, n + 1 + k) for k in range(n)]
    o = mesh(name, vs, fs, m)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.03
    return o


def swell(o, t, z, ph, w=6.2, n=60, a=0.05):
    me = o.data
    for k in range(n + 1):
        x = -w / 2 + w * k / n
        me.vertices[k].co.z = z + a * math.sin(2.1 * x + 1.3 * t + ph) + 0.4 * a * math.sin(4.7 * x - 1.9 * t + ph)
    me.update()


def zed(M, s):
    return merge("z", [box("z0", (0, 0, 0.15 * s), (0.26 * s, 0.05, 0.06 * s), M["white"], 0.01), box("z1", (0, 0, -0.15 * s), (0.26 * s, 0.05, 0.06 * s), M["white"], 0.01), prism("z2", [(0.13 * s, 0.13 * s), (0.04 * s, 0.13 * s), (-0.13 * s, -0.13 * s), (-0.04 * s, -0.13 * s)], 0.05, M["white"], (0, 0, 0), 0.004)])


def build(st):
    M = st.M
    O = {}
    # ---- under water
    st.set("mar", 6.2, 4.8, (0.88, 0.78, 0.54), (0.16, 0.42, 0.60))
    rr = random.Random(3)
    co = [mat("cor%d" % i, c, 0.7) for i, c in enumerate(((0.96, 0.46, 0.40), (0.98, 0.72, 0.30), (0.66, 0.46, 0.80)))]
    for i in range(9):
        x = -2.5 + 0.62 * i
        y = 1.1 + 0.5 * math.sin(i * 2.2)
        merge("cr", [tube("c0", bez([(x, y, 0), (x + 0.12 * math.cos(a), y, 0.25), (x + 0.30 * math.cos(a), y, rr.uniform(0.42, 0.75))], 6), 0.055, co[i % 3], taper=[1.2, 1.1, 1, 0.95, 0.9, 0.85, 0.8]) for a in (0.4, 1.5, 2.7)])
    for i in range(7):
        x = -2.3 + 0.75 * i
        O.setdefault("alg", []).append((tube("al", [(x, 1.5, 0.12 * k) for k in range(13)], 0.045, mat("alga", (0.30, 0.62, 0.42), 0.7), taper=[1.2 - 0.07 * k for k in range(13)]), x))
    O["d"] = Dolphin(M)
    O["z"] = [zed(M, s) for s in (0.7, 0.9, 1.15)]
    O["bub"] = [ball("bb", (0, 0, 0), 0.045, glass("bubm", (0.86, 0.96, 1.0), 0.5), 12) for _ in range(18)]
    O["you"] = Boneco(M, you=True, s=0.85)
    O["mask"] = merge("ms", [box("m0", (0, -0.235, 0.19), (0.36, 0.06, 0.20), glass("mg", (0.60, 0.90, 0.96), 0.45), 0.03), box("m1", (0, -0.20, 0.19), (0.42, 0.05, 0.25), mat("mk", (0.98, 0.76, 0.24), 0.5), 0.04), tube("m2", [(0.25, -0.18, 0.06), (0.30, -0.14, 0.24), (0.30, -0.10, 0.62)], 0.035, mat("mk", (0.98, 0.76, 0.24), 0.5))])
    O["mask"].parent = O["you"].head
    # ---- the two halves, seen from above
    st.set("cerebro", 5.8, 4.8, (0.70, 0.60, 0.72), (0.20, 0.26, 0.42))
    O["h"], O["hm"] = [], []
    for i, s in enumerate((-1, 1)):
        m = mat("half%d" % i, (0.96, 0.62, 0.64), 0.55, emit=(1.0, 0.62, 0.40), strength=0.0)
        q = [blob("h0", (0, 0, 0), (0.52, 0.42, 0.74), m, 40)]
        r3 = random.Random(5)
        for k in range(12):
            a, z = r3.uniform(-1.3, 1.3), r3.uniform(-0.55, 0.50)
            P = []
            for j in range(6):
                an, zz = a + 0.28 * j * (1 if k % 2 else -1), z + 0.10 * math.sin(2.0 * j + k)
                an = 1.1 * math.tanh(an / 1.1)                     # the folds stay on the side we see
                c = math.sqrt(max(0.05, 1 - (zz / 0.74) ** 2))
                P.append((s * 0.52 * c * math.sin(an) * 1.0, -0.42 * c * abs(math.cos(an)), zz))
            q.append(tube("h1", bez(P, 16), 0.052, m))
        O["h"].append(join("hf", q))
        O["hm"].append(m)
    O["eye"] = []
    for s in (-1, 1):
        O["eye"].append((blob("e0", (0, 0, 0), (0.30, 0.10, 0.22), M["white"], 28), ball("e1", (0, 0, 0), 0.105, M["eye"], 20), blob("e2", (0, 0, 0), (0.33, 0.24, 0.245), mat("dolg", (0.42, 0.56, 0.68), 0.35), 28), tube("e3", [(0.24 * math.cos(math.pi + math.pi * k / 12), 0, 0.08 * math.sin(math.pi + math.pi * k / 12)) for k in range(13)], 0.020, M["eye"])))
    O["z2"] = [zed(M, s) for s in (0.7, 0.9, 1.15)]
    O["bolt"] = [ball("bo", (0, 0, 0), 0.050, mat("spk", (1.0, 0.86, 0.30), 0.4, emit=(1.0, 0.75, 0.2), strength=1.5), 10) for _ in range(12)]
    # ---- the surface
    st.set("tona", 6.2, 4.8, (0.22, 0.50, 0.66), (0.62, 0.82, 0.92))
    O["wv"] = [waves("w%d" % i, mat("sea%d" % i, c, 0.25), y, 1.4) for i, (c, y) in enumerate((((0.24, 0.56, 0.74), 0.55), ((0.18, 0.48, 0.68), -0.75)))]
    O["d2"] = Dolphin(M)
    O["spr"] = [ball("sp", (0, 0, 0), 0.050, M["white"], 10) for _ in range(34)]
    O["sun"] = ball("sun", (-0.72, 1.9, 2.46), 0.25, mat("sunm", (1.0, 0.80, 0.26), 0.5, emit=(1.0, 0.72, 0.22), strength=1.4), 32)
    # ---- fifteen days
    st.set("quinze", 5.8, 4.8, (0.86, 0.74, 0.56), (0.24, 0.42, 0.52))
    box("cal", (0, 0.62, 1.72), (2.75, 0.10, 2.0), M["white"], 0.03)
    box("ct", (0, 0.60, 2.78), (2.75, 0.14, 0.24), mat("band", (0.94, 0.42, 0.24), 0.5), 0.03)
    O["day"] = []
    for i in range(15):
        x, z = -1.04 + 0.52 * (i % 5), 2.36 - 0.58 * (i // 5)
        box("db", (x, 0.56, z), (0.45, 0.04, 0.49), mat("calb", (0.92, 0.90, 0.84), 0.8), 0.02)
        O["day"].append(join("ok", [tube("k0", [(-0.13, 0, 0.0), (-0.04, 0, -0.11), (0.15, 0, 0.13)], 0.034, mat("okm", (0.16, 0.62, 0.54), 0.5))]))
        O["day"][-1].location = (x, 0.50, z)
    O["d3"] = Dolphin(M)
    return O


def sleepers(zs, base, t, on=1.0):
    for i, o in enumerate(zs):
        u = (t * 0.40 + i / 3) % 1
        put(o, tuple(V(base) + V((0.10 * math.sin(6 * u + i) + 0.35 * u, -0.05, 1.0 * u))), (0, 0.2 * math.sin(4 * u), 0), 0.78 * on * min(1.0, 5 * u, 4 * (1 - u)) * (0.6 + 0.6 * u))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "mar":
        e, y = t - T_EYE, t - T_ASK
        x = 0.10 * S(t * 0.7)
        z = 1.95 + 0.10 * S(t * 0.9)
        sleep = smooth((t - 1.2) / 0.3)
        near = 1 - sleep * (1.0 if y < 0 else 0.0)
        far = 1.0
        if 0 < e and y < 0:                                       # he turns his head round: the other side is awake
            O["d"].set(T((x, 0, z)) @ R(PI * smooth((e - 1.0) / 1.0), 4, "Z") @ R(0.05 * S(t), 4, "Y"), 1.0, t, 0.6, (0.0, 1.0))
        else:
            O["d"].set(T((x, 0, z)) @ R(-0.16 if y < 0 else -0.22, 4, "Z") @ R(0.05 * S(t) - (0.0 if y < 0 else 0.08), 4, "Y"), 1.0, t, 0.6, (near, far))
        sleepers(O["z"], O["d"].at((0.30, -0.35, 0.36)) if (e < 0 or e < 1.0) else (0, 0, -9), t, (1.0 if (t > 1.4 and y < 0 and e < 1.0) else 0.0))
        for i, o in enumerate(O["bub"]):
            u = (t * 0.33 + i * 0.618) % 1
            put(o, (-1.6 + 3.2 * ((i * 0.37) % 1) + 0.06 * S(9 * u + i), 0.7, 0.2 + 3.4 * u), None, 0.5 + u)
        for i, (o, x0) in enumerate(O["alg"]):
            retube(o, [(x0 + 0.018 * k * S(t * 1.2 + 0.35 * k + i), 1.5, 0.12 * k) for k in range(13)])
        k = 1.0
        O["you"].set((-0.86, -0.65, 0.42 + 0.06 * S(t * 1.6)), 0.55 if y < 0 else 0.30, armL=(0.4, 0.8 + 0.3 * S(t * 3)), armR=(0.5, 0.8 - 0.3 * S(t * 3)) if y < 0 else (2.5, 0.2 + 0.2 * S(t * 8)), legs=(0.5 * S(t * 5), -0.5 * S(t * 5)), look=(0.15, 0.42) if y < 0 else (0, 0.08), mouth="o" if y < 0 else "smile", brow=0.6, t=t, arrow=True)
        return {"pts": {"e": tuple(O["d"].at((0.62, -0.3 if (e < 1.5 or y > 0) else 0.3, 0.30)))}, "g": t - T_GUESS, "e": e, "y": y}
    if w == "cerebro":
        a, l, s = t - T_BRAIN, t - T_LEFT, t - T_SWAP
        left = smooth((l - 0.3) / 0.4) * (1 - smooth((s - 0.8) / 0.4))      # how much each half sleeps
        right = smooth((s - 1.0) / 0.4)
        for i, (h, m, k) in enumerate(zip(O["h"], O["hm"], (left, right))):
            sd = -1 if i == 0 else 1
            gap = 0.56 + 0.05 * smooth(a / 0.6)
            put(h, (sd * gap, 0.25, 2.00 - 0.05 * k), None, 1.0 + 0.02 * S(t * (2 if k > 0.5 else 7) + i))
            n = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
            c = V((0.96, 0.62, 0.64)).lerp(V((0.34, 0.38, 0.58)), k)
            n.inputs["Base Color"].default_value = (c.x, c.y, c.z, 1)
            n.inputs["Emission Strength"].default_value = 0.35 * (1 - k)
        for i, (o, (wh, pu, lid, ln)) in enumerate(zip((0, 1), O["eye"])):
            k = (right, left)[i]                                  # crossed: the left half works for the right eye
            x = (-0.56, 0.56)[i]
            put(wh, (x, -0.35, 0.62), None, 1.0)
            put(pu, (x + 0.05 * S(t * 1.3), -0.43, 0.62), None, 1.0)
            put(lid, (x, -0.36, 0.62), None, (1.0, 1.0, max(0.001, k)) if k > 0.03 else 0.0)
            put(ln, (x, -0.60, 0.62), None, 1.0 if k > 0.9 else 0.0)
        who = -0.56 if left > 0.5 else 0.56
        sleepers(O["z2"], (who - 0.25, -0.35, 2.45), t, max(left, right) if max(left, right) > 0.5 else 0.0)
        aw = 0.61 if left > 0.5 else -0.61
        for i, o in enumerate(O["bolt"]):
            an = t * 3.1 + 2.39 * i
            qx = 0.44 * S(an) * C(i)                              # the sparks stay on the half that is awake
            put(o, (aw + qx, -0.32, 2.00 + 0.62 * math.sqrt(1 - (qx / 0.50) ** 2) * C(an * 0.8 + i)), None, 1.0 if max(left, right) > 0.5 and S(t * 9 + 2 * i) > -0.2 else 0.0)
        return {"pts": {"l": (-0.60, -0.6, 1.47), "r": (0.60, -0.6, 1.47)}, "a": a, "l": l, "s": s, "left": left, "right": right}
    if w == "tona":
        a, b = t - T_WHY, t - T_AIR
        swell(O["wv"][0], t, 1.55, 0.0)
        swell(O["wv"][1], t, 1.22, 1.8)
        # up … a puff … and down again, every 3.2 s
        c = 3.2
        u = ((t - T_WHY - 0.2) % c) / c
        z = 0.92 + 0.72 * S(PI * min(1.0, max(0.0, u))) ** 1.5 - 1.0 * (1 - smooth(min(u, 1 - u) / 0.15))      # under water while it turns round
        tilt = -0.45 * C(PI * u)
        O["d2"].set(T((-0.15 + 0.45 * (u - 0.5), 0.0, z)) @ R(-0.12, 4, "Z") @ R(tilt * 0.75, 4, "Y"), 1.0, t, 0.8, (0.0, 1.0))
        h = O["d2"].at((0.40, 0, 0.30))
        f = (u - 0.42) * c
        for i, o in enumerate(O["spr"]):
            v = f - 0.012 * i
            r3 = random.Random(i)
            p = h + V((r3.uniform(-0.28, 0.28) * v * 1.6, r3.uniform(-0.2, 0.2) * v, 1.75 * v * r3.uniform(0.7, 1.1) - 1.5 * v * v))
            put(o, tuple(p), None, (1.0 + 1.6 * v) * max(0.0, 1 - v / 1.05) if 0 < v < 1.05 else 0.0)
        return {"pts": {"h": tuple(h + V((0.55, -0.3, 0.75)))}, "a": a, "b": b}
    if w == "quinze":
        a = t - T_DAYS
        n = min(15, int(max(0.0, a - 0.3) / 0.16))
        for i, o in enumerate(O["day"]):
            put(o, None, None, pop(a, 0.3 + 0.16 * (i + 1), 0.18))
        O["d3"].set(T((0.05 + 0.08 * S(t), -0.55, 0.62 + 0.05 * S(t * 2))) @ R(-0.14, 4, "Z") @ R(-0.10, 4, "Y"), 0.92, t, 0.5, (1.0 if (t % 4) < 2 else 0.0, 1.0 if (t % 4) >= 2 else 0.0))
        return {"pts": {"d": (0.95, -0.5, 1.12)}, "a": a, "n": n}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "mar":
        if row["y"] > 0:
            return ("VOCÊ IA QUERER?", None, GOLD, INK, 60)
        if row["e"] > 0:
            return ("1 OLHO DE VIGIA", None, TEAL, CREAM, 60)
        return ("DORMINDO… E NADANDO", None, CREAM, INK, 52) if row["g"] < 0 else (["FINGINDO?", "PISCANDO?"][min(1, int(row["g"] / 1.9))], None, CREAM, INK)
    if w == "cerebro":
        if row["l"] < 0:
            return ("2 METADES", None, CREAM, INK)
        return ("METADE DORME", "CADA LADO CUIDA DO OLHO OPOSTO", GOLD, INK, 60) if row["s"] < 0.6 else ("DEPOIS TROCAM", "CADA LADO CUIDA DO OLHO OPOSTO", TEAL, CREAM, 60)
    if w == "tona":
        return ("PRECISA SUBIR SEMPRE", None, RED, CREAM, 52) if row["b"] < 0 else ("ELE RESPIRA AR, COMO NÓS", None, CREAM, INK, 48)
    return (f"{row['n']} DIAS ACERTANDO TUDO", "TESTE DE 2012", GOLD, INK, 48)


EP = dict(
    end=END, title=("O GOLFINHO DORME", "COM MEIO CÉREBRO"), counter=counter, fstop=3.3,
    shots=[(0, "mar", (0.0, 0, 1.55), 4.9, -4, 5), (T_BRAIN, "mar", (0.10, 0, 1.75), 4.2, 3, 5), (T_BRAIN, "cerebro", (0, 0, 1.65), 4.7, -4, 5, "cut"), (T_WHY, "cerebro", (0, 0, 1.65), 4.3, 4, 5), (T_WHY, "tona", (0, 0, 1.55), 4.9, -4, 7, "cut"), (T_EYE, "tona", (0, 0, 1.65), 4.4, 4, 8), (T_EYE, "mar", (0.0, 0, 1.65), 4.7, 3, 5, "cut"), (T_DAYS, "mar", (0.0, 0, 1.70), 4.4, -3, 5),
           (T_DAYS, "quinze", (0, 0, 1.50), 4.9, -3, 6, "cut"), (T_ASK, "quinze", (0, 0, 1.50), 4.6, 3, 6), (T_ASK, "mar", (0.0, 0, 1.55), 4.8, -3, 5, "cut"), (T_CARD - 0.1, "mar", (0.0, 0, 1.55), 4.5, 3, 5), (T_CARD + 1.2, "mar", (0, 0, 0.95), 7.6, 3, 6)],
    caps=[(0.0, "ELE ESTÁ DORMINDO"), (1.8, "MAS O OUTRO OLHO ESTÁ ABERTO", GOLD, INK), (T_BRAIN, "O CÉREBRO TEM DUAS METADES"), (T_LEFT, "UMA APAGA…"), (T_LEFT + 1.4, "E A OUTRA FICA DE PLANTÃO", GOLD, INK), (T_SWAP + 0.6, "DEPOIS É A VEZ DELA", RED, CREAM), (T_WHY, "SE DORMISSE INTEIRO…"), (T_WHY + 1.5, "QUEM IA LEMBRAR DE SUBIR?", GOLD, INK), (T_AIR, "GOLFINHO NÃO É PEIXE"), (T_AIR + 1.7, "ELE PRECISA BUSCAR AR LÁ EM CIMA", RED, CREAM), (T_EYE, "E O OLHO ABERTO VIGIA O MAR"), (T_EYE + 2.0, "TUBARÃO? AMIGOS? ELE VÊ", GOLD, INK), (T_DAYS, "NUM TESTE, 2 GOLFINHOS FICARAM"), (T_DAYS + 2.2, "15 DIAS ATENTOS, SEM PARAR", RED, CREAM), (T_ASK, "ESTUDAR COM MEIO CÉREBRO"), (T_ASK + 1.8, "E DORMIR COM O OUTRO. TOPA?", GOLD, INK)],
    tags=[(1.8, T_BRAIN, "e", "ZZZ", CREAM, INK, 0, 34), (T_LEFT + 0.8, T_SWAP + 0.6, "l", "DORME", CREAM, INK, 0, 34), (T_LEFT + 1.2, T_SWAP + 0.6, "r", "ACORDADA", GOLD, INK, 0, 32), (T_SWAP + 1.3, T_WHY, "r", "DORME", CREAM, INK, 0, 34), (T_SWAP + 1.3, T_WHY, "l", "ACORDADA", GOLD, INK, 0, 32), (T_AIR + 1.0, T_AIR + 2.8, "h", "AR!", TEAL, CREAM, 0, 38)],
    card=(T_CARD, [(RED, "METADE DORME, METADE NÃO", "e depois elas trocam"), (GOLD, "ELE PRECISA SUBIR", "golfinho respira ar, como nós"), (TEAL, "UM OLHO FICA ABERTO", "de vigia, a noite toda")], "PRÓXIMO: POR QUE O AVIÃO DEIXA RASTRO BRANCO?"),
    cues=[(0.1, "splash.wav", 0.25), (1.2, "slide-down.wav", 0.25), (1.8, "boing.wav", 0.35), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.9, "clonk.wav", 0.25), (T_BRAIN, "zip-up.wav", 0.35), (T_LEFT + 0.3, "slide-down.wav", 0.35), (T_LEFT + 1.4, "ding.wav", 0.35), (T_SWAP + 0.8, "boing.wav", 0.35), (T_WHY + 0.2, "splash.wav", 0.35), (T_WHY + 1.54, "puff.wav", 0.5), (T_WHY + 4.74, "puff.wav", 0.5), (T_EYE, "clink.wav", 0.3), (T_EYE + 1.0, "zip-up.wav", 0.3), *[(T_DAYS + 0.46 + 0.16 * i, "clink.wav", 0.2) for i in range(15)], (T_DAYS + 2.8, "ding.wav", 0.4), (T_ASK, "boing.wav", 0.35), (T_ASK + 1.8, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

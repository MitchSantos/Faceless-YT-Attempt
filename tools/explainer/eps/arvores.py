"""CuboLab EP66: "Tem mais árvores ou estrelas?" (trees on Earth against the stars of our own galaxy). Facts and sources: docs/explainer/SLATE3.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, pop, put, ramp, show, smooth, text, tint, tube  # noqa: E402,F401

END = 41.5
T_STAR, T_TREE, T_MINE, T_HALF, T_END, T_CARD = 5.6, 11.4, 18.6, 25.0, 31.6, 36.4
NX, NY = 21, 20                                                 # 420 trees


def tree(M, name, s=1.0, pine=False, g=0):
    trunk = mat("trunk", (0.46, 0.29, 0.17))
    leaf = [mat("leafa", (0.27, 0.50, 0.22)), mat("leafb", (0.38, 0.58, 0.24)), mat("leafc", (0.20, 0.42, 0.26))][g]
    p = [cyl("t", (0, 0, 0.13), 0.055, 0.28, trunk, 12)]
    if pine:
        for k, (r, z, h) in enumerate(((0.26, 0.22, 0.34), (0.21, 0.42, 0.30), (0.14, 0.60, 0.28))):
            p.append(lathe("c", [(0.001, z + h), (r * 0.5, z + h * 0.48), (r, z + 0.03), (r * 0.9, z), (0.001, z)], leaf, seg=16))
    else:
        p += [ball("c", (0, 0, 0.46), 0.24, leaf, 14), ball("c", (0.13, -0.05, 0.36), 0.15, leaf, 12), ball("c", (-0.12, 0.04, 0.38), 0.15, leaf, 12)]
    o = merge(name, p)
    o.scale = (s, s, s)
    return o


def build(st):
    M = st.M
    O = {}
    r = random.Random(8)
    star = mat("star", (1.0, 0.86, 0.45), emit=(1.0, 0.80, 0.35), strength=1.7, clay=0)
    star2 = mat("star2", (0.75, 0.86, 1.0), emit=(0.65, 0.80, 1.0), strength=1.6, clay=0)
    # ---- the vote
    st.set("voto", 5.8, 4.6, (0.70, 0.62, 0.54), (0.09, 0.12, 0.26), light=0.80)
    protos = [ball("s", (0, 0, 0), 0.034, star, 10), ball("s", (0, 0, 0), 0.034, star2, 10)]
    G = O["gal"] = empty("gal", (0, 0.6, 3.05))
    core = blob("core", (0, 0, 0), (0.34, 0.34, 0.17), mat("core", (1.0, 0.90, 0.62), emit=(1.0, 0.82, 0.45), strength=1.8, clay=0), 32)
    core.parent = G
    for i in range(620):
        arm = i % 2
        u = r.random() ** 0.8
        a = arm * PI + 0.6 + 4.6 * u + r.gauss(0, 0.20)
        d = 0.30 + 1.50 * u + r.gauss(0, 0.05)
        q = copy(protos[r.random() < 0.35], (d * math.cos(a), d * math.sin(a), r.gauss(0, 0.035)), s=r.uniform(0.5, 1.35))
        q.parent = G
    for p in protos:
        put(p, (0, 0, -50))
    kinds = [tree(M, "ta", 1, False, 0), tree(M, "tb", 1, True, 2), tree(M, "tc", 1, False, 1)]
    O["kinds"] = kinds
    F = O["wood"] = empty("wood", (0, 0.35, 0.03))
    box("soil", (0, 0.35, 0.10), (4.4, 1.9, 0.18), mat("soil", (0.40, 0.52, 0.26)), 0.07)
    for i in range(46):
        x, y = r.uniform(-2.0, 2.0), r.uniform(-0.75, 0.75)
        q = copy(kinds[r.randrange(3)], (x, y, 0.15), (0, 0, r.uniform(0, 6)), r.uniform(0.95, 1.5))
        q.parent = F
    for k in kinds:
        put(k, (0, 0, -50))
    O["you"] = Boneco(M, you=True, s=0.95)
    # ---- jars: one jar = 100 billion
    gl = glass("jar", (0.88, 0.95, 1.0), 0.20)
    lid = mat("lid", (0.62, 0.42, 0.26))

    def jar(kind):
        prof = [(0.0, 0.0), (0.27, 0.0), (0.30, 0.04), (0.30, 0.52), (0.24, 0.60), (0.24, 0.64)]
        p = [lathe("jarg", prof, gl, seg=28), cyl("jl", (0, 0, 0.67), 0.255, 0.075, lid, 28)]
        rr = random.Random(5)
        for i in range(26 if kind else 9):
            a, d = rr.uniform(0, 6.28), 0.20 * math.sqrt(rr.random())
            if kind:
                p.append(ball("js", (d * math.cos(a), d * math.sin(a), 0.06 + 0.42 * i / 26), rr.uniform(0.035, 0.055), star if i % 3 else star2, 10))
            else:
                t_ = copy(kinds[i % 3], (d * math.cos(a), d * math.sin(a), 0.03 + 0.16 * (i // 3)), (0, 0, a), 0.38)
                p.append(t_)
        return join("jar", p)
    st.set("potes", 6.0, 4.8, (0.86, 0.76, 0.60), (0.14, 0.18, 0.34))
    for z in range(5):
        box("shelf", (0, 0.9, 0.55 + 0.80 * z), (4.35, 0.75, 0.07), M["shelf"], 0.02)
    for x in (-2.14, 2.14):
        box("sside", (x, 0.9, 2.05), (0.09, 0.80, 4.05), M["shelf"], 0.02)
    O["sj"] = []
    for i in range(4):
        O["sj"].append((jar(True), V(((i - 1.5) * 0.92, -0.75, 0.05))))
    O["tj"] = []
    for i in range(30):
        O["tj"].append((jar(False), V((-1.77 + 0.708 * (i % 6), 0.86, 0.59 + 0.80 * (i // 6)))))
    # ---- your 420 trees
    st.set("seu", 9.6, 9.6, (0.44, 0.56, 0.28), (0.36, 0.58, 0.76), k=1.5)
    O["my"] = []
    for i in range(NX):
        for j in range(NY):
            x, y = (i - (NX - 1) / 2) * 0.42 + r.uniform(-0.06, 0.06), (j - (NY - 1) / 2) * 0.43 + r.uniform(-0.06, 0.06)
            if math.hypot(x, y + 1.2) < 0.45:
                x += 0.5 * (1 if x >= 0 else -1)
            q = copy(kinds[r.randrange(3)], (x, y, 0.03), (0, 0, r.uniform(0, 6)))
            O["my"].append((q, math.hypot(x, y + 1.2), r.uniform(0.62, 0.95)))
    O["you2"] = Boneco(M, you=True, s=0.95)
    # ---- one hundred trees: 46 are gone
    st.set("cem", 6.0, 5.6, (0.44, 0.56, 0.28), (0.72, 0.52, 0.32), k=1.0)
    O["cem"] = []
    order = list(range(100))
    random.Random(21).shuffle(order)
    sm, st2 = mat("stump", (0.52, 0.34, 0.20)), mat("stumpt", (0.86, 0.68, 0.46))
    for i in range(100):
        x, y = -2.03 + 0.451 * (i % 10), -1.75 + 0.42 * (i // 10)
        q = copy(kinds[(i * 7) % 3], (x, y, 0.03), (0, 0, i * 1.3))
        k = order.index(i)
        s_ = None
        if k < 46:
            s_ = join("stump", [cyl("st", (0, 0, 0.05), 0.075, 0.10, sm, 14), cyl("stt", (0, 0, 0.102), 0.062, 0.012, st2, 14)])
        O["cem"].append((q, V((x, y, 0.03)), k, s_))
    # ---- plant one more
    st.set("muda", 5.4, 4.2, (0.86, 0.74, 0.58), (0.20, 0.42, 0.47))
    blob("mound", (0.45, -0.3, 0.03), (0.62, 0.50, 0.20), mat("dirt", (0.40, 0.26, 0.16)), 32)
    O["new"] = copy(kinds[2], (0.45, -0.3, 0.18))
    O["you3"] = Boneco(M, you=True, s=1.5)
    O["can"] = join("can", [lathe("cb", [(0, 0), (0.22, 0), (0.24, 0.34), (0.20, 0.38), (0, 0.38)], mat("canm", (0.86, 0.36, 0.27)), seg=28), tube("cs", [(0.18, 0, 0.10), (0.42, 0, 0.36)], 0.045, mat("canm2", (0.80, 0.32, 0.24))), ball("cr", (0.44, 0, 0.38), 0.085, mat("canm3", (0.80, 0.32, 0.24)), 16)])
    O["drops"] = [ball("wd", (0, 0, 0), 0.035, mat("wd", (0.30, 0.62, 0.90), 0.2), 12) for _ in range(12)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "voto":
        O["gal"].rotation_euler = (T(V()) @ R(1.02, 4, "X") @ R(0.35 * t, 4, "Z")).to_euler()
        k = S(t * 2.4)
        O["you"].set((0, -1.45, 0.03), 0.0, armL=(0.4 + 2.2 * max(0, k), 0.25), armR=(0.4 + 0.8 * max(0, -k), 0.45), look=(0.0, 0.30 * k), mouth="o" if t < 3.6 else "smile", brow=0.8, t=t)
        return {"pts": {"g": (0, 0.6, 4.05), "f": (0, -0.65, 0.40)}, "left": max(0, 3 - int(max(0, (t - 2.2)) / 1.1))}
    if w == "potes":
        n = 0
        for i, (o, p) in enumerate(O["sj"]):
            t0 = T_STAR + 0.7 + 0.85 * i
            u = (t - t0) / 0.28
            n += t > t0 + 0.15
            put(o, p + V((0, 0, 1.3 * (1 - smooth(u)))), s=1.0 if u > 0 else 0.0)
        m = 0
        for i, (o, p) in enumerate(O["tj"]):
            t0 = T_TREE + 0.6 + 2.9 * (i / 30) ** 0.8
            u = (t - t0) / 0.24
            m += t > t0 + 0.12
            put(o, p + V((0, -0.8 * (1 - smooth(u)), 0)), s=1.0 if u > 0 else 0.0)
        return {"pts": {"s": (0, -1.05, 0.02)}, "n": n, "m": m}
    if w == "seu":
        a = t - T_MINE
        rad = 0.3 + 7.5 * smooth((a - 0.4) / 3.2)
        n = 0
        for o, d, s in O["my"]:
            k = max(0.0, min(1.0, (rad - d) / 0.35))
            n += k > 0.4
            put(o, s=s * k * (1 + 0.12 * S(PI * k)) if k > 0 else 0.0)
        O["you2"].set((0, -1.2, 0.03), 0.9 * S(a * 0.9), armL=(0.5, 1.9 + 0.2 * S(a * 6)), armR=(0.5, 1.9 - 0.2 * S(a * 6)), mouth="laugh", brow=0.8, look=(0, 0.1), t=t, hop=0.06 * abs(S(a * 6)))
        return {"pts": {"you": (0, -1.2, 1.35)}, "n": min(420, n)}
    if w == "cem":
        a = t - T_HALF
        gone = 46 * smooth((a - 1.0) / 3.0)
        n = 100
        for o, p, k, s_ in O["cem"]:
            u = max(0.0, min(1.0, gone - k)) if k < 46 else 0.0
            n -= u > 0.5
            put(o, p, (1.35 * u * u, 0, k * 1.3) if k < 46 else None, s=0.86 * (1 - smooth(max(0, u - 0.45) / 0.55)) if k < 46 else 0.86 * (1 + 0.02 * S(t * 2 + k)))
            if s_:
                put(s_, p, s=1.0 if u > 0.05 else 0.0)
        return {"pts": {}, "n": n}
    if w == "muda":
        a = t - T_END
        g = smooth((a - 1.5) / 2.6)
        put(O["new"], s=0.25 + 2.4 * g * (1 + 0.03 * S(t * 3)))
        pour = ramp(a, 0.2, 0.7) * (1 - ramp(a, 3.4, 3.9))
        O["you3"].set((-0.95, -0.35, 0.03), 0.75, armL=(1.20, 0.0), armR=(1.35 - 0.6 * (1 - pour), 0.02), mouth="smile", look=(-0.2 * pour, 0.25 * g - 0.12), brow=0.4 + 0.4 * g, t=t)
        h = O["you3"].hand(1).translation
        q = R(0.55, 4, "Y") if pour > 0.5 else R(0.55 * pour * 2, 4, "Y")
        O["can"].matrix_basis = T(V(h) + V((0.02, -0.02, -0.30))) @ q
        tip = O["can"].matrix_basis @ V((0.50, 0, 0.36))
        for i, o in enumerate(O["drops"]):
            u = (t * 1.8 + i / 12) % 1.0
            put(o, (tip.x + 0.22 * u + 0.05 * S(i * 2.1), tip.y + 0.05 * C(i * 3.3), tip.z - (tip.z - 0.2) * u * u), s=pour * min(1, 6 * u) if pour > 0.5 else 0.0)
        return {"pts": {}}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "voto":
        return (f"VOTE: {row['left']}", None, GOLD, INK) if t > 1.0 and row["left"] else ("QUAL TEM MAIS?", None)
    if w == "potes":
        if t < T_TREE:
            return (f"ESTRELAS: {max(1, row['n']) * 100} BILHÕES", "NA NOSSA GALÁXIA") if row["n"] < 4 else ("100 A 400 BILHÕES", "ESTRELAS NA NOSSA GALÁXIA", GOLD, INK)
        m = row["m"]
        return (f"ÁRVORES: {m * 100} BILHÕES", None) if m < 10 else (f"ÁRVORES: {m / 10:.1f}".replace(".", ",") + " TRILHÕES", None) if m < 30 else ("3 TRILHÕES DE ÁRVORES", "NA TERRA", TEAL, CREAM)
    if w == "seu":
        return (f"SUAS ÁRVORES: {row['n']}", None) if row["n"] < 420 else ("CERCA DE 420 SÓ PRA VOCÊ", None, TEAL, CREAM)
    if w == "cem":
        return (f"DE CADA 100, SOBRARAM {row['n']}", None, RED if row["n"] < 60 else CREAM, CREAM if row["n"] < 60 else INK, 56)
    return ("3 TRILHÕES + 1", None, TEAL, CREAM)


EP = dict(
    end=END, title=("TEM MAIS ÁRVORES", "OU ESTRELAS?"), counter=counter, fstop=3.2,
    shots=[(0, "voto", (0, 0, 2.15), 8.0, -4, 7), (T_STAR, "voto", (0, 0, 2.15), 7.5, 3, 7),
           (T_STAR, "potes", (0, 0, 0.55), 6.6, -4, 9, "cut"), (T_TREE - 0.2, "potes", (0, 0, 0.60), 6.9, 0, 9), (T_TREE + 1.2, "potes", (0, 0, 1.92), 9.3, 0, 7), (T_MINE, "potes", (0, 0, 1.92), 9.0, 3, 7),
           (T_MINE, "seu", (0, -1.2, 0.6), 4.6, -10, 16, "cut"), (T_MINE + 0.4, "seu", (0, -1.2, 0.6), 4.8, -10, 16), (T_MINE + 4.0, "seu", (0, -0.4, 0.2), 14.0, 10, 34), (T_HALF, "seu", (0, -0.4, 0.2), 13.2, 14, 35),
           (T_HALF, "cem", (0, 0, 0.35), 8.0, -10, 28, "cut"), (T_END, "cem", (0, 0, 0.35), 7.6, 6, 30),
           (T_END, "muda", (0, 0, 1.45), 5.8, -5, 7, "cut"), (T_CARD - 0.1, "muda", (0, 0, 1.45), 5.6, 0, 7), (T_CARD + 1.2, "muda", (0, 0, 0.95), 7.8, 0, 7)],
    caps=[(0.0, "ESTRELAS DA NOSSA GALÁXIA…"), (1.6, "…OU ÁRVORES DA TERRA?", GOLD, INK), (T_STAR, "1 POTE = 100 BILHÕES"), (T_STAR + 2.0, "ESTRELAS: DE 1 A 4 POTES"), (T_TREE, "E AS ÁRVORES?"), (T_TREE + 1.4, "POTE… POTE… POTE…"), (T_TREE + 3.8, "30 POTES!", TEAL, CREAM), (T_TREE + 5.4, "DE 7 A 30 VEZES MAIS", GOLD, INK),
          (T_MINE, "DIVIDINDO POR TODO MUNDO…"), (T_MINE + 3.8, "UMA FLORESTA SÓ SUA", TEAL, CREAM), (T_HALF, "MAS JÁ FORAM QUASE O DOBRO"), (T_HALF + 3.8, "46% A MENOS DESDE O COMEÇO", RED, CREAM), (T_END, "DÁ PRA AUMENTAR A CONTA", GOLD, INK), (T_END + 2.6, "QUAL VOCÊ PLANTARIA?")],
    tags=[(0.2, T_STAR, "g", "ESTRELAS", GOLD, INK, -10, 36), (0.2, T_STAR, "f", "ÁRVORES", TEAL, CREAM, 0, 36)],
    card=(T_CARD, [(TEAL, "3 TRILHÕES DE ÁRVORES", "na Terra, na conta de 2015"), (GOLD, "100 A 400 BILHÕES DE ESTRELAS", "na nossa galáxia"), (NAVY, "CERCA DE 420 PRA CADA PESSOA", "e já foram quase o dobro")], "PRÓXIMO: E SE RASGAR O QR CODE?"),
    cues=[(0.0, "sparkle.wav", 0.5), (1.6, "puff.wav", 0.4), *[(2.2 + 1.1 * i, "clonk.wav", 0.4) for i in range(3)], (T_STAR, "zip-up.wav", 0.3), *[(T_STAR + 0.95 + 0.85 * i, "clink.wav", 0.45) for i in range(4)], (T_TREE, "puff.wav", 0.3), *[(T_TREE + 0.75 + 2.9 * (i / 15) ** 0.8, "clink.wav", 0.22) for i in range(15)], (T_TREE + 3.8, "ding.wav", 0.6), (T_TREE + 5.4, "sparkle.wav", 0.4),
          (T_MINE + 0.5, "zip-up.wav", 0.45), (T_MINE + 3.8, "ding.wav", 0.5), (T_HALF, "puff.wav", 0.3), *[(T_HALF + 1.3 + 0.36 * i, "clonk.wav", 0.28) for i in range(8)], (T_HALF + 4.0, "clonk_big.wav", 0.35), (T_END + 0.6, "rain_short.wav", 0.25), (T_END + 1.7, "zip-up.wav", 0.4), (T_END + 4.0, "ding.wav", 0.45), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

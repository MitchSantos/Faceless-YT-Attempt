"""CuboLab EP79: "Por que a noite é escura?" (Olbers' paradox). Facts and sources: docs/explainer/SLATE3.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_MATA, T_CHEIO, T_PISTA, T_FIM, T_CARD = 6.4, 13.6, 20.6, 31.6, 37.0
GO = 1.6                                                         # the lights start to run, after T_PISTA
LANES = [(-1.26, 1.2, 0.20), (-0.42, 2.9, 0.50), (0.42, 4.6, 0.93), (1.26, 6.6, 1.55)]    # x, where the star is, when it arrives (1 = today)


def dots(name, pts, y, m):
    """Many little six-sided discs that look at us, as one mesh. pts: (x, z, r)."""
    vs, fs = [], []
    for x, z, r in pts:
        b = len(vs)
        vs += [(x + r * math.cos(PI * k / 3), y, z + r * math.sin(PI * k / 3)) for k in range(6)]
        fs.append(tuple(range(b, b + 6)))
    return mesh(name, vs, fs, m, smooth_shade=False)


def hill(name):
    return blob(name, (0, 0.2, -1.42), (3.2, 2.2, 1.95), mat("hilln", (0.20, 0.34, 0.24)), 56)


def build(st):
    M = st.M
    O = {}
    star = mat("star", (1, 1, 0.95), emit=(1.0, 0.95, 0.80), strength=1.6, clay=0)
    rr = random.Random(12)
    # ---- the night
    st.set("ceu", 6.0, 4.8, (0.24, 0.28, 0.40), (0.05, 0.07, 0.17), light=0.72)
    dots("s1", [(rr.uniform(-3, 3), rr.uniform(0.7, 5.4), rr.choice((0.010, 0.014, 0.022))) for _ in range(150)], 2.12, star)
    hill("h1")
    O["sun"] = ball("sun", (0, 0, 0), 0.34, mat("sunm", (1.0, 0.86, 0.40), emit=(1.0, 0.70, 0.20), strength=2.2, clay=0), 36)
    O["you"] = Boneco(M, you=True, s=1.35)
    # ---- the forest
    st.set("mata", 6.4, 5.0, (0.32, 0.44, 0.24), (0.66, 0.78, 0.74), light=0.95)
    O["tr"] = []
    cols = [(0.52, 0.35, 0.22), (0.44, 0.29, 0.19), (0.37, 0.25, 0.17), (0.30, 0.21, 0.15)]
    n, order = 24, list(range(24))
    rr.shuffle(order)
    for j, i in enumerate(order):
        row = min(3, j // 6)
        x, y = -2.35 + 4.7 * (i + 0.5) / n, 0.10 + 0.55 * row
        r = 0.125 + 0.012 * row
        o = lathe("tk", [(r * 1.7, 0), (r * 1.15, 0.22), (r, 0.7), (r * 0.94, 5.6), (0, 5.6)], mat(f"tk{row}", cols[row]), seg=20)
        o.location = (x, y, 0.03)
        O["tr"].append((o, j, x, y))
    for k in range(9):
        blob("bush", (rr.uniform(-2.2, 2.2), rr.uniform(-0.6, -0.1), 0.05), (0.22, 0.16, 0.14), mat("bush", (0.30, 0.48, 0.22)), 18)
    O["you2"] = Boneco(M, you=True, s=1.25)
    # ---- a sky full of stars
    st.set("cheio", 6.0, 4.8, (0.24, 0.28, 0.40), (0.05, 0.07, 0.17), light=0.72)
    O["batch"] = []
    for k in range(9):
        m = 60 + 60 * k
        O["batch"].append(dots(f"b{k}", [(rr.uniform(-2.9, 2.9), rr.uniform(0.4, 5.6), rr.uniform(0.02, 0.03) + 0.009 * k) for _ in range(m)], 2.12 - 0.012 * k, star))
    O["sheet"] = mesh("sheet", [(math.cos(PI * k / 60), 0, math.sin(PI * k / 60)) for k in range(120)], [tuple(range(120))], star, smooth_shade=False)     # the light opens as a circle behind the head
    hill("h3")
    O["you3"] = Boneco(M, you=True, s=1.35)
    gl = mat("shades", (0.05, 0.05, 0.07), 0.2)
    O["gl"] = join("gl", [box("g1", (-0.105, 0, 0), (0.165, 0.03, 0.115), gl, 0.02), box("g2", (0.105, 0, 0), (0.165, 0.03, 0.115), gl, 0.02), box("g3", (0, 0, 0.03), (0.08, 0.025, 0.025), gl, 0.004)])
    O["gl"].parent = O["you3"].head
    # ---- the race of the lights
    st.set("pista", 5.6, 11.0, (0.22, 0.25, 0.40), (0.05, 0.07, 0.17), light=0.85)
    for k in range(4):
        box("lane", (LANES[k][0], 0, 0.04), (0.74, 10.6, 0.03), mat("lane", (0.34, 0.38, 0.58)), 0.01)
    for i in range(10):
        box("fin", (-1.575 + 0.35 * i, -3.05, 0.062), (0.17, 0.17, 0.012), M["white"], 0.002), box("fin", (-1.75 + 0.35 * i, -3.22, 0.062), (0.17, 0.17, 0.012), M["white"], 0.002)
    O["ls"] = [ball("ls", (0, 0, 0), 0.30, star, 28) for _ in LANES]
    g = [tint(f"lz{k}", 0.75, False) for k in range(4)]
    O["run"] = []
    for k in range(4):
        b = Boneco(M, g[k], g[k], g[k], g[k], s=0.85)
        O["run"].append((b, [o for o in b.root.children_recursive if o.type == "MESH" and o.material_slots and o.material_slots[0].material == g[k]]))
    O["you4"] = Boneco(M, you=True, s=1.15)
    # ---- the end
    st.set("fim", 6.0, 4.8, (0.24, 0.28, 0.40), (0.05, 0.07, 0.17), light=0.72)
    dots("s5", [(rr.uniform(-3, 3), rr.uniform(0.7, 5.4), rr.choice((0.010, 0.014, 0.022))) for _ in range(150)], 2.12, star)
    hill("h5")
    O["you5"] = Boneco(M, you=True, s=1.5)
    O["fl"] = lathe("fl", [(0.05, 0), (0.05, 0.22), (0.085, 0.30), (0.085, 0.36), (0, 0.35)], mat("torch", (0.90, 0.30, 0.22)), seg=24)
    O["beam"] = lathe("beam", [(0.07, 0.36), (0.75, 3.4)], glass("beam", (1.0, 0.95, 0.70), 0.13), seg=40)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "ceu":
        d = smooth(t / 1.5)
        put(O["sun"], (1.05 + 0.45 * d, 1.9, lerp(1.35, 0.05, d)))
        O["you"].set((-0.15, -0.35, 0.50), 0.25 * S(t * 0.9) + 0.35 * (1 - d), armL=(0.2, 0.15), armR=(0.3, 0.2 + 0.8 * smooth((t - 3.0) / 0.3)), look=(0.35 * (1 - d), 0.30 * d), mouth="smile" if t < 3.0 else "o", brow=0.8 * (t > 3.0), t=t, arrow=True)
        return {"pts": {}, "a": t}
    if w == "mata":
        a = t - T_MATA
        n = 0
        for o, j, x, y in O["tr"]:
            t0 = 0.10 + 0.22 * j if j >= 3 else -1
            u = smooth((a - t0) / 0.35)
            n += u > 0.6
            put(o, (x, y, 0.03 - 5.8 * (1 - u)), s=1.0 if u > 0 else 0.0)
        O["you2"].set((0.15, -1.05, 0.03), 0.9 * S(a * 1.6), armL=(0.2, 0.15 + 0.2 * S(a * 2)), armR=(0.2, 0.15), look=(0.4 * S(a * 1.6), 0.1), mouth="flat" if a < 3.4 else "o", brow=0.7 * (a > 3.4), t=t, arrow=True)
        return {"pts": {}, "n": n, "a": a}
    if w == "cheio":
        a = t - T_CHEIO
        for k, o in enumerate(O["batch"]):
            put(o, s=1.0 if a > 0.1 + 0.42 * k else 0.0)
        full = smooth((a - 3.9) / 0.5)
        put(O["sheet"], (0, 2.0, 2.15) if full > 0.02 else (0, 9, -9), s=1.0 if full > 0.02 else 0.0)
        O["sheet"].scale = (max(0.001, 4.6 * full), 1, max(0.001, 4.6 * full))
        O["you3"].set((0, -0.35, 0.50), 0.10 * S(t), armL=(0.2, 0.15 + 0.9 * full), armR=(0.2, 0.15 + 0.9 * full), look=(0, 0.25 * (1 - full)), mouth="o" if a < 4.6 else "laugh", brow=0.8, t=t, arrow=a < 3.8)
        g = smooth((a - 4.2) / 0.35)
        O["gl"].location, O["gl"].scale = (0, -0.222, 0.20 + 0.55 * (1 - g)), ((1, 1, 1) if a > 4.2 else (0, 0, 0))
        return {"pts": {}, "n": int(sum((60 + 60 * k) for k in range(9) if a > 0.1 + 0.42 * k)), "full": full, "a": a}
    if w == "pista":
        a = t - T_PISTA
        clk = min(1.0, max(0.0, (a - GO) / 5.0))
        got = 0
        for k, (x, y0, ta) in enumerate(LANES):
            y0 = y0 - 1.6
            put(O["ls"][k], (x, y0 + 0.75, 1.02 + 0.03 * S(t * 3 + k)), s=1.0)
            b, ms = O["run"][k]
            f = clk / ta
            on = a > 0.7 + 0.12 * k
            y = lerp(y0, -2.75, min(1.0, f))
            here = f >= 1
            got += here
            dim = smooth((a - 7.6) / 1.2) if k == 3 else 0.0
            c = [lerp(p, q, dim) for p, q in zip((1.0, 0.66, 0.12), (0.42, 0.12, 0.10))]
            for o in ms:
                o.color = (*c, 1)
            run_ = 0 < clk < 1 and not here
            b.set((x, y, 0.06), 0.0, walk=(y0 - y) / 0.85 if run_ else None, armL=(0.3, 0.12) if not here else (0.2, 1.9 + 0.4 * abs(S(t * 7 + k))), armR=(0.3, 0.12) if not here else (0.2, 1.9 + 0.4 * abs(S(t * 7 + k + 1))), hop=0.10 * abs(S(t * 6 + k)) * here, mouth="laugh" if here else "smile" if k < 3 or a < 7 else "o", lean=0.16 * run_, t=t, arrow=False, s=pop(a, 0.7 + 0.12 * k, 0.35))
        O["you4"].set((0.0, -3.75, 0.03), PI + 0.0, armL=(0.2, 0.7 + 0.3 * S(t * 5) * (got > 0)), armR=(0.2, 0.7 - 0.3 * S(t * 5) * (got > 0)), t=t, arrow=True, s=0.0)
        y3 = lerp(LANES[3][1] - 1.6, -2.75, min(1.0, clk / LANES[3][2]))
        return {"pts": {"l3": (LANES[3][0] - 0.15, y3, 1.30), "e": (0, -3.0, 0.10)}, "g": 13.8 * clk, "a": a}
    if w == "fim":
        a = t - T_FIM
        on = a > 0.9
        O["you5"].set((-0.25, -0.35, 0.50), 0.15, armL=(0.2, 0.15), armR=(2.35, 0.34 + 0.10 * S(t * 1.1)), look=(0.10, 0.30 if a < 3.2 else 0.05), mouth="smile" if a > 1 else "flat", brow=0.4, t=t, arrow=a > 2.6)
        h = V(O["you5"].hand(1).translation)
        F = T(h + V((0, -0.05, 0.02))) @ R(0.30 + 0.16 * S(t * 1.1), 4, "Y") @ R(-0.12, 4, "X")
        O["fl"].matrix_basis = F @ T((0, 0, -0.08))
        O["beam"].matrix_basis = F @ T((0, 0, -0.08)) @ cena.Matrix.Scale(1.0 if on else 0.0001, 4)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "ceu":
        return ("O SOL SE PÔS", None, GOLD, INK) if t < 3.0 else ("E OS OUTROS SÓIS?", None)
    if w == "mata":
        return (f"TRONCOS: {row['n']}", None) if row["a"] < 5.3 else ("NÃO SOBRA NEM UM BURACO", None, GOLD, INK, 56)
    if w == "cheio":
        return (f"ESTRELAS: {row['n']:,}".replace(",", "."), None) if row["full"] < 0.5 else ("NOITE CLARA COMO O SOL?!", None, RED, CREAM, 56)
    if w == "pista":
        return ("LARGADA!", None, GOLD, INK) if row["a"] < GO else (f"{row['g']:.1f} BILHÕES DE ANOS".replace(".", ","), "O TEMPO QUE O UNIVERSO TEM" if row["g"] > 13.7 else "CORRENDO…", CREAM if row["g"] < 13.7 else RED, INK if row["g"] < 13.7 else CREAM, 58)
    return ("O UNIVERSO TEVE COMEÇO", None, TEAL, CREAM, 56)


EP = dict(
    end=END, title=("POR QUE A NOITE", "É ESCURA?"), counter=counter, fstop=3.4,
    shots=[(0, "ceu", (0.05, 0, 1.75), 6.0, -4, 4), (T_MATA, "ceu", (0.05, 0, 1.75), 5.6, 4, 4), (T_MATA, "mata", (0.05, 0, 1.75), 6.2, -6, 5, "cut"), (T_CHEIO, "mata", (0.05, 0, 1.75), 5.9, 6, 5),
           (T_CHEIO, "cheio", (0.05, 0, 1.75), 6.0, -4, 4, "cut"), (T_PISTA, "cheio", (0.05, 0, 1.75), 5.6, 4, 4), (T_PISTA, "pista", (0.0, -1.2, 0.85), 6.6, -3, 21, "cut"), (T_PISTA + 6.4, "pista", (0.0, -1.2, 0.85), 6.4, 3, 21), (T_FIM, "pista", (0.02, -0.9, 0.85), 6.1, 4, 21),
           (T_FIM, "fim", (0.05, 0, 1.80), 6.0, -4, 4, "cut"), (T_CARD - 0.1, "fim", (0.05, 0, 1.80), 5.8, 3, 4), (T_CARD + 1.2, "fim", (0.05, 0, 1.05), 8.4, 0, 4)],
    caps=[(0.0, "PORQUE O SOL SE PÔS, NÉ?"), (3.0, "MAS CADA ESTRELA É UM SOL!", GOLD, INK), (T_MATA, "PENSA NUMA FLORESTA SEM FIM"), (T_MATA + 3.4, "TODO LADO QUE VOCÊ OLHA TEM TRONCO", GOLD, INK), (T_CHEIO, "AGORA TROCA TRONCO POR ESTRELA"), (T_CHEIO + 4.0, "O CÉU DEVIA SER TODO CLARO!", RED, CREAM),
          (T_PISTA, "CADÊ ESSA LUZ TODA?"), (T_PISTA + GO, "A LUZ PRECISA DE TEMPO PRA CHEGAR"), (T_PISTA + 6.6, "A DE MAIS LONGE AINDA NÃO CHEGOU", GOLD, INK), (T_PISTA + 8.8, "E O ESPAÇO ESTICA E ENFRAQUECE ELA"), (T_FIM, "O ESCURO DA NOITE É UMA PISTA…"), (T_FIM + 2.8, "…DE QUE TUDO TEVE UM COMEÇO", GOLD, INK)],
    tags=[(T_PISTA + 6.7, T_FIM, "l3", "AINDA NO CAMINHO", RED, CREAM, 0, 32), (T_PISTA + 0.8, T_PISTA + 6.4, "e", "TERRA", TEAL, CREAM, 0, 32)],
    card=(T_CARD, [(GOLD, "CÉU SEM FIM = CÉU CLARO", "se houvesse estrela pra todo lado, sempre"), (RED, "MAS O UNIVERSO TEM IDADE", "cerca de 13,8 bilhões de anos"), (TEAL, "MUITA LUZ AINDA NÃO CHEGOU", "e o espaço que estica apaga o resto")], "PRÓXIMO: O FLAMINGO NASCE CINZA?"),
    cues=[(0.0, "slide-down.wav", 0.35), (3.0, "ding.wav", 0.5), *[(T_MATA + 0.8 + 0.44 * i, "stomp.wav", 0.25) for i in range(11)], (T_MATA + 5.4, "ding.wav", 0.45), *[(T_CHEIO + 0.1 + 0.42 * k, "sparkle.wav", 0.25) for k in range(9)], (T_CHEIO + 4.0, "power-up.wav", 0.45), (T_CHEIO + 4.6, "boing.wav", 0.4),
          (T_PISTA + 0.8, "puff.wav", 0.35), (T_PISTA + GO, "zip-up.wav", 0.5), (T_PISTA + GO + 1.0, "ding.wav", 0.4), (T_PISTA + GO + 2.5, "ding.wav", 0.4), (T_PISTA + GO + 4.65, "ding.wav", 0.4), (T_PISTA + 6.7, "slide-down.wav", 0.4), (T_FIM + 0.9, "clink.wav", 0.5), (T_FIM + 2.8, "ding.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

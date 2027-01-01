"""CuboLab EP109: "Por que a música gruda na cabeça?" (a loop of about 20 seconds). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_LOOP, T_COUNT, T_WHY, T_KNOW, T_GUM, T_FEW, T_YOU, T_CARD = 4.4, 8.6, 13.6, 18.4, 23.6, 27.6, 31.6, 36.8


def note(name, m, two=False):
    """A fat music note facing us, its head in the origin."""
    q = [blob("n0", (0, 0, 0), (0.125, 0.055, 0.095), m, 24), box("n1", (0.105, 0, 0.26), (0.036, 0.055, 0.52), m, 0.012)]
    q[0].rotation_euler = (0, -0.35, 0)
    if two:
        q += [blob("n2", (0.34, 0, 0.05), (0.125, 0.055, 0.095), m, 24), box("n3", (0.445, 0, 0.31), (0.036, 0.055, 0.52), m, 0.012), prism("n4", [(0.087, 0.44), (0.463, 0.49), (0.463, 0.59), (0.087, 0.54)], 0.068, m, bevel=0.012)]
        q[2].rotation_euler = (0, -0.35, 0)
    else:
        q.append(prism("n5", [(0.105, 0.52), (0.26, 0.36), (0.27, 0.24), (0.22, 0.31), (0.105, 0.38)], 0.05, m, bevel=0.012))
    return merge(name, q)


def build(st):
    M = st.M
    O = {}
    cols = [mat("nt%d" % i, c, 0.35) for i, c in enumerate(((0.96, 0.36, 0.28), (0.98, 0.76, 0.22), (0.22, 0.66, 0.66), (0.62, 0.42, 0.82)))]
    N = [note("note%d" % i, cols[i], i % 2 == 1) for i in range(4)]
    for o in N:
        o.location = (0, 0, -50)
    O["N"] = N
    # ---- three in the morning
    st.set("cama", 5.6, 4.4, (0.42, 0.40, 0.56), (0.16, 0.20, 0.42), light=0.85)
    wd, sh, bl = mat("bed", (0.58, 0.36, 0.22), 0.5), mat("sheet", (0.92, 0.90, 0.86), 0.9), mat("quilt", (0.30, 0.46, 0.76), 0.9)
    box("b0", (0, 0.35, 0.20), (1.75, 2.3, 0.34), wd, 0.04)
    box("b1", (0, 1.46, 0.78), (1.75, 0.14, 1.20), wd, 0.06)
    box("b2", (0, 0.32, 0.44), (1.62, 2.1, 0.20), sh, 0.08)
    O["pil"] = box("b3", (0, 1.05, 0.72), (1.10, 0.52, 0.34), sh, 0.12)
    O["pil"].rotation_euler = (0.45, 0, 0)
    box("b4", (0, -0.10, 0.66), (1.74, 1.45, 0.40), bl, 0.14)
    box("b5", (0, 0.55, 0.84), (1.76, 0.30, 0.10), sh, 0.04)
    O["you"] = Boneco(M, you=True, s=1.5)
    O["clk"] = join("clk", [box("k0", (0, 0, 0), (0.62, 0.26, 0.34), M["dark"], 0.05), box("k1", (0, -0.135, 0), (0.54, 0.01, 0.26), mat("kscr", (0.10, 0.06, 0.06)), 0.01)], (1.28, 0.55, 0.80))
    box("k2", (1.28, 0.62, 0.32), (0.66, 0.60, 0.60), wd, 0.04)
    x = text("3:07", (1.28, 0.405, 0.71), 0.22, mat("led", (1.0, 0.30, 0.18), emit=(1.0, 0.22, 0.12), strength=2.2, clay=0))
    x.rotation_euler = (PI / 2, 0, 0)
    O["n1"] = [copy(N[i % 4]) for i in range(6)]
    # ---- a record inside your head: the needle jumps back
    st.set("disco", 5.6, 4.6, (0.62, 0.44, 0.36), (0.94, 0.56, 0.42))
    vin = mat("vin", (0.07, 0.07, 0.09), 0.22)
    box("pl", (0, 0.0, 0.20), (2.9, 2.6, 0.34), mat("deck", (0.24, 0.52, 0.56), 0.5), 0.08)
    q = [lathe("d0", [(0.0, 0.0), (1.06, 0.0), (1.08, 0.02), (1.06, 0.04), (0.0, 0.04)], vin, seg=96)]
    q += [ring("d1", (0, 0, 0.042), 0.46 + 0.075 * k, 0.006, mat("grv", (0.24, 0.24, 0.28), 0.3), seg=72) for k in range(8)]
    q += [lathe("d2", [(0.0, 0.0), (0.36, 0.0), (0.36, 0.052), (0.0, 0.052)], cols[1], seg=48), cyl("d3", (0, 0, 0.07), 0.035, 0.10, M["white"], 16), box("d4", (0.20, 0, 0.055), (0.18, 0.07, 0.01), cols[0], 0.0)]
    O["hot"] = tube("hot", [(0.80 * math.cos(a), 0.80 * math.sin(a), 0.05) for a in [k * 1.25 / 30 for k in range(31)]], 0.030, mat("hotg", (1.0, 0.82, 0.24), 0.3, emit=(1.0, 0.72, 0.2), strength=1.0))
    O["rec"] = join("rec", q + [O["hot"]], (-0.18, 0.0, 0.40))
    arm = mat("armm", (0.88, 0.88, 0.90), 0.25)
    cyl("a0", (1.18, 0.86, 0.46), 0.13, 0.20, arm, 32)
    O["arm"] = join("arm", [tube("a1", [(0, 0, 0), (-0.62, -0.60, 0.02), (-0.82, -0.95, -0.02)], 0.030, arm), box("a2", (-0.86, -1.02, -0.05), (0.13, 0.20, 0.08), M["accent"], 0.02), ball("a3", (0, 0, 0), 0.09, arm, 24)], (1.18, 0.86, 0.62))
    O["n2"] = [copy(N[i % 4]) for i in range(6)]
    O["tiny"] = Boneco(M, you=True, s=0.72)
    # ---- why this one: it repeats, and you know it
    st.set("porque", 5.8, 4.6, (0.86, 0.74, 0.54), (0.34, 0.52, 0.62))
    cv = mat("belt", (0.30, 0.30, 0.36), 0.8)
    O["wheelring"] = join("wr", [ring("w0", (0, 0, 0), 1.02, 0.10, cv, (PI / 2, 0, 0), 80), *[tube("w1", [(0, 0.05, 0), (1.0 * math.cos(a), 0.05, 1.0 * math.sin(a))], 0.030, M["accent"]) for a in [k * PI / 3 for k in range(6)]], ball("w2", (0, 0, 0), 0.13, M["accent"], 24)], (0, 0.35, 1.72))
    for sx in (-1, 1):
        tube("w3", [(sx * 0.62, 0.42, 0.03), (0, 0.42, 1.72)], 0.05, mat("bed", (0.58, 0.36, 0.22), 0.5))
    O["n3"] = [copy(N[i % 4]) for i in range(8)]
    O["run"] = Boneco(M, you=True, s=0.95)
    # ---- the gum
    st.set("chiclete", 5.6, 4.4, (0.66, 0.62, 0.66), (0.94, 0.60, 0.66))
    O["you2"] = Boneco(M, you=True, s=1.9)
    O["gum"] = ball("gum", (0, 0, 0), 1.0, glass("gumm", (1.0, 0.46, 0.66), 0.82), 40)
    O["n4"] = [copy(N[i % 4]) for i in range(9)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    for o in O["N"]:
        show(o, False)
    if w == "cama":
        O["you"].set((0, 0.62, 0.42), 0.0, look=(0.25 * S(t * 1.7), 0.10), mouth="flat", brow=-0.6, eyes=1.1, gaze=(0.8 * S(t * 2.6), 0.4), legs=(1.45, 1.45), armL=(1.0, 0.15), armR=(1.0, 0.15), t=t)
        for i, o in enumerate(O["n1"]):
            a = t * 1.5 + i * PI / 3
            put(o, (1.08 * C(a) - 0.05, 0.62 + 0.55 * S(a), 2.34 + 0.10 * (-1) ** i - 0.16 * S(a)), (0, 0.25 * S(t * 5 + i), 0), 0.85 * pop(t, 0.05 * i - 0.2, 0.3))
        return {"pts": {"l": (0, -0.2, 2.95)}}
    if w == "disco":
        a = t - T_LOOP
        n = max(0, int(a / 1.05))
        f = (a / 1.05) % 1.0
        go = min(1.0, f / 0.80)
        ang = -2.05 - 0.4 + (1.25 * go if f < 0.80 else 1.25 * (1 - (f - 0.80) / 0.20))
        put(O["rec"], None, (0, 0, -ang - 4.0), None)
        jmp = S(PI * max(0.0, (f - 0.80) / 0.20))
        O["arm"].rotation_euler = (0, 0.0, 0.10 - 0.05 * go - 0.06 * jmp)
        O["arm"].location = (1.18, 0.86, 0.62 + 0.13 * jmp)
        for i, o in enumerate(O["n2"]):
            u = ((a / 1.05) + (0, 3, 1, 4, 2, 5)[i] / 6) % 1       # neighbours rise half a turn apart and stay clear of the arm
            put(o, (-0.95 + 0.27 * i + 0.06 * S(6 * u + i), -0.45 + 0.14 * i, 0.80 + 1.75 * u), (0, 0.3 * S(5 * u + i), 0), 0.95 * min(1.0, 5 * u, 5 * (1 - u)))
        O["tiny"].set((1.05, -0.95, 0.37), -0.35, armL=(2.6, 0.3 + 0.2 * S(t * 9)), armR=(2.6, 0.3 + 0.2 * S(t * 9)), look=(-0.2, 0.05), mouth="o", brow=-0.8, t=t, arrow=False)
        return {"pts": {"g": (-0.70, -1.0, 0.62)}, "n": n + 1, "a": a}
    if w == "porque":
        a = t - T_WHY
        kn = t > T_KNOW
        th = 1.25 * t
        put(O["wheelring"], None, (0, th, 0))
        for i, o in enumerate(O["n3"]):
            b = -th + i * PI / 4
            put(o, (1.02 * C(b) - 0.05, -0.30, 1.72 + 1.02 * S(b)), (0, 0.18 * S(t * 4 + i), 0), 0.80 * pop(a, 0.06 * i, 0.3))
        O["run"].set((0.0, 0.10, 0.80 + 0.03), PI / 2 - 0.5 if not kn else 0.0, walk=2.2 * a if not kn else None, armL=(0.2, 0.2) if not kn else (2.5, 0.35 + 0.2 * S(t * 8)), armR=(0.2, 0.2) if not kn else (2.5, 0.35 - 0.2 * S(t * 8)), mouth="smile" if not kn else ("laugh" if (t * 2) % 1 < 0.6 else "smile"), look=(0, 0.1), t=t, arrow=False)
        return {"pts": {"c": (0, -0.5, 3.25)}, "a": a, "kn": kn}
    if w == "chiclete":
        a, b, y = t - T_GUM, t - T_FEW, t - T_YOU
        ch = abs(S(t * 7)) if y < 0 else 0.0
        Y = O["you2"].set((0, 0.15, 0.03), 0.0, look=(0.08 * S(t * 2), 0.02), mouth=("o" if ch > 0.55 else "flat") if y < 0 else "smile", armL=(0.2, 0.15) if y < 0.4 else (1.5, 0.05), armR=(0.2, 0.15), t=t, arrow=False, brow=0.3)
        g = (0.05 + 0.29 * smooth((a - 1.0) / 2.4)) if y < 0 else 0.0
        if y < 0 and a > 0.4:
            m = Y.at((0.0, -0.215, 0.075))
            put(O["gum"], (m.x, m.y - g * 0.95, m.z), None, g * (1 + 0.03 * S(t * 6)))
        else:
            put(O["gum"], None, None, 0.0)
        for i, o in enumerate(O["n4"]):
            q = b - 0.35 * (i // 3) if i % 3 == 0 else -1.0        # one in three drops out, beside him
            c = (t - max(0.0, q)) * 1.0 + i * PI * 2 / 9
            p = V((1.20 * C(c), 0.20 + 0.45 * S(c), 2.66 + 0.13 * (-1) ** i + 0.06 * S(c * 2 + i)))
            s = 0.85
            if q > 0:
                p.x = lerp(p.x, 1.22 if C(c) > 0 else -1.22, smooth(q / 0.24))
                p.z -= 4.0 * q * q
                s = 0.85 if p.z > 0.25 else 0.0
            put(o, p, (0, 0.25 * S(t * 4 + i), 0), s * pop(a, 0.04 * i - 0.3, 0.3))
        return {"pts": {}, "a": a, "b": b, "y": y}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "cama":
        return ("LÁ LÁ LÁ LÁ LÁ…", None, GOLD, INK)
    if w == "disco":
        return (f"VOLTA {row['n']}", "UNS 20 SEGUNDOS DE MÚSICA", CREAM, INK)
    if w == "porque":
        return ("REPETE, REPETE, REPETE", None, RED, CREAM, 52) if not row["kn"] else ("VOCÊ SABE DE COR", None, TEAL, CREAM)
    if row["y"] > 0:
        return ("QUAL É A SUA HOJE?", None, GOLD, INK)
    return ("MASTIGANDO…", None) if row["b"] < 1.2 else ("1/3 A MENOS", "TESTE COM 98 PESSOAS", TEAL, CREAM)


EP = dict(
    end=END, title=("POR QUE A MÚSICA", "GRUDA NA CABEÇA?"), counter=counter, fstop=3.2,
    shots=[(0, "cama", (0.22, 0, 1.50), 5.2, -6, 13), (T_LOOP, "cama", (0.26, 0, 1.52), 4.9, 0, 12), (T_LOOP, "disco", (0.12, 0, 0.95), 5.2, -8, 30, "cut"), (T_WHY, "disco", (0.12, 0, 0.90), 4.9, 4, 34),
           (T_WHY, "porque", (0, 0, 1.55), 5.6, -5, 6, "cut"), (T_GUM, "porque", (0, 0, 1.55), 5.2, 4, 6), (T_GUM, "chiclete", (0, 0, 1.70), 5.4, -4, 5, "cut"), (T_YOU, "chiclete", (0, 0, 1.70), 5.0, 3, 5),
           (T_CARD - 0.1, "chiclete", (0, 0, 1.68), 4.9, 5, 5), (T_CARD + 1.2, "chiclete", (0, 0, 1.05), 8.0, 4, 5)],
    caps=[(0.0, "3 DA MANHÃ E ELA NÃO PARA"), (2.2, "VOCÊ NEM GOSTA DELA!", RED, CREAM), (T_LOOP, "SEU CÉREBRO VIROU UM DISCO RISCADO"), (T_LOOP + 2.4, "TOCA SEMPRE O MESMO PEDAÇO"), (T_COUNT, "CERCA DE 20 SEGUNDOS…", GOLD, INK), (T_COUNT + 2.2, "E VOLTA PRO COMEÇO"), (T_WHY, "QUE MÚSICA GRUDA MAIS?"), (T_WHY + 2.2, "A QUE REPETE MUITO", RED, CREAM), (T_KNOW, "E A QUE VOCÊ JÁ OUVIU MIL VEZES", TEAL, CREAM), (T_GUM, "DÁ PRA DESGRUDAR?"), (T_GUM + 2.0, "MASQUE CHICLETE. É SÉRIO", GOLD, INK), (T_FEW, "NO TESTE, A MÚSICA TOCOU MENOS"), (T_YOU, "PRONTO: AGORA PENSOU EM UMA"), (T_YOU + 2.2, "QUAL GRUDOU EM VOCÊ?", GOLD, INK)],
    tags=[(T_LOOP + 2.6, T_WHY, "g", "ESSE PEDAÇO", GOLD, INK, 0, 34)],
    card=(T_CARD, [(GOLD, "CERCA DE 20 SEGUNDOS", "um pedacinho que toca sozinho"), (RED, "REPETIDA E CONHECIDA", "é a que mais gruda"), (TEAL, "CHICLETE AJUDA", "a música tocou 1/3 a menos")], "PRÓXIMO: POR QUE O PNEU É PRETO?"),
    cues=[(0.1, "puff.wav", 0.2), (2.2, "clonk.wav", 0.35), (T_LOOP, "zip-up.wav", 0.3), *[(T_LOOP + 0.88 + 1.05 * i, "clink.wav", 0.40) for i in range(8)], (T_COUNT, "ding.wav", 0.3), (T_WHY, "power-up.wav", 0.3), (T_WHY + 2.2, "boing.wav", 0.35), (T_KNOW, "ding.wav", 0.35), (T_GUM + 0.4, "squeak.wav", 0.3), (T_GUM + 2.0, "ding.wav", 0.35), *[(T_FEW + 0.5 + 0.35 * i, "clonk.wav", 0.4) for i in range(4)], (T_FEW + 1.9, "sparkle.wav", 0.35), (T_YOU, "splash.wav", 0.35), (T_YOU + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP122: "Por que a semana tem 7 dias?" (seven moving lights in the sky). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_WHY, T_SKY, T_SEVEN, T_NAME, T_MART, T_ROME, T_EIGHT, T_ASK, T_CARD = 3.8, 6.6, 9.0, 15.0, 19.2, 23.0, 25.4, 31.0, 36.8
DAYS = ("DOM", "SEG", "TER", "QUA", "QUI", "SEX", "SÁB")


def tile(M, word, col, w=0.62, size=0.20, name="tile"):
    """A clay block with a word on its front, standing on its origin."""
    q = [box("t0", (0, 0, w * 0.42), (w, 0.34, w * 0.84), col, 0.06), box("t1", (0, -0.175, w * 0.42), (w * 0.84, 0.012, w * 0.62), M["white"], 0.02)]
    x = text(word, (0, -0.186, w * 0.42), size, M["dark"])
    x.rotation_euler = (PI / 2, 0, 0)
    return join(name, q + [x])


def build(st):
    M = st.M
    O = {}
    cs = [mat("dc%d" % i, c, 0.5) for i, c in enumerate(((0.96, 0.40, 0.30), (0.98, 0.74, 0.24), (0.46, 0.74, 0.42), (0.24, 0.66, 0.66), (0.30, 0.50, 0.84), (0.62, 0.44, 0.82), (0.96, 0.54, 0.66)))]
    # ---- seven blocks
    st.set("dias", 6.0, 4.6, (0.80, 0.70, 0.56), (0.40, 0.62, 0.76))
    O["d"] = [tile(M, DAYS[i], cs[i], 0.69, 0.22) for i in range(7)]
    O["you"] = Boneco(M, you=True, s=1.0)
    O["puf"] = [ball("pf", (0, 0, 0), 0.10, M["white"], 14) for _ in range(8)]
    # ---- Babylon, seven lights that move
    st.set("ceu", 6.4, 5.0, (0.66, 0.50, 0.34), (0.07, 0.09, 0.24), light=0.62)
    br = mat("mud", (0.78, 0.56, 0.36), 0.9)
    for k in range(5):
        s = 1.7 - 0.30 * k
        box("zg", (0, 1.05, 0.13 + 0.25 * k), (s, s * 0.62, 0.25), br, 0.02)
        for j in range(5 - k):
            box("zw", (-s / 2 + (j + 0.5) * s / (5 - k), 1.05 - s * 0.31 - 0.004, 0.13 + 0.25 * k), (0.07, 0.02, 0.13), mat("mudd", (0.40, 0.25, 0.18), 0.9), 0.0)
    prism("zr", [(-0.17, 0.0), (0.17, 0.0), (0.17, 1.27), (-0.17, 1.27)], 0.02, mat("mudl", (0.88, 0.68, 0.46), 0.9), (0, 0.42, 0.03), 0.0)
    g = random.Random(6)
    sm = mat("starm", (1, 1, 0.92), 0.5, emit=(1, 1, 0.9), strength=1.6)
    for _ in range(70):
        ball("st", (g.uniform(-3.2, 3.2), 3.6, g.uniform(1.6, 5.2)), g.uniform(0.010, 0.022), sm, 8)
    L = (((1.0, 0.78, 0.22), 0.27, "SOL"), ((0.92, 0.93, 0.98), 0.22, "LUA"), ((0.72, 0.66, 0.60), 0.085, "MERCÚRIO"), ((1.0, 0.93, 0.74), 0.125, "VÊNUS"), ((0.96, 0.38, 0.22), 0.105, "MARTE"), ((0.94, 0.72, 0.48), 0.17, "JÚPITER"), ((0.92, 0.80, 0.50), 0.14, "SATURNO"))
    O["pl"] = []
    for i, (c, r, _) in enumerate(L):
        m = mat("pl%d" % i, c, 0.6, emit=c, strength=0.22)
        q = [ball("pb", (0, 0, 0), r, m, 28)]
        if i == 0:
            q += [tube("pr", [(1.22 * r * math.cos(a), 0, 1.22 * r * math.sin(a)), (1.62 * r * math.cos(a), 0, 1.62 * r * math.sin(a))], 0.022, m) for a in [k * PI / 5 for k in range(10)]]
        if i == 6:
            q.append(ring("pr", (0, 0, 0), r * 1.7, 0.022, m, (0.35, 0.3, 0), 40))
        O["pl"].append(join("pl", q))
    O["bab"] = [Boneco(M, mat("robe%d" % i, c), 3 - i, 0, mat("robe%d" % i, c), s=0.95) for i, c in enumerate(((0.80, 0.36, 0.26), (0.26, 0.48, 0.60)))]
    for b in O["bab"]:
        q = lathe("rb", [(0.0, 0.42), (0.17, 0.40), (0.24, 0.0), (0.22, 0.0), (0.0, 0.02)], b.torso.material_slots[0].material, seg=28)
        q.parent = b.root
        q.location = (0, 0, 0.02)
        be = blob("beard", (0, -0.185, 0.035), (0.135, 0.055, 0.125), M["hair"][0], 20)
        be.parent = b.head
    # ---- the names stayed
    st.set("nomes", 5.8, 4.6, (0.72, 0.62, 0.70), (0.34, 0.28, 0.48))
    O["nm"] = []
    for i, (es, k) in enumerate((("LUNES", 1), ("MARTES", 4), ("VIERNES", 3))):
        c, r, _ = L[k]
        b = blob("nb", (0, 0, 0), (0.30, 0.30, 0.30), mat("pl%d" % k, c, 0.6, emit=c, strength=0.22), 32)
        O["nm"].append((tile(M, es, cs[(4, 0, 3)[i]], 0.88, 0.160), b, V(((-0.94, 0.0, 0.94)[i], 0.25, 0.80))))
    O["y3"] = Boneco(M, you=True, s=0.95)
    # ---- Rome had eight
    st.set("roma", 6.0, 4.8, (0.82, 0.74, 0.62), (0.94, 0.62, 0.40))
    wh = mat("marble", (0.95, 0.92, 0.86), 0.6)
    for x in (-1.15, 1.15):
        for z, r, h in ((0.10, 0.24, 0.14), (1.30, 0.15, 2.3), (2.50, 0.23, 0.14)):
            cyl("co", (x, 1.30, z), r, h, wh, 28)
    box("cb", (0, 1.30, 2.68), (3.1, 0.5, 0.24), wh, 0.02)
    box("stp", (0.42, 0.40, 0.14), (2.50, 0.70, 0.22), wh, 0.02)
    O["e"] = [tile(M, c, cs[i % 7] if i < 7 else mat("goldw", (0.96, 0.72, 0.22), 0.25), 0.56, 0.30) for i, c in enumerate("ABCDEFGH")]
    O["rom"] = Boneco(M, wh, 1, 0, wh, s=1.15)
    sh = tube("sash", [(-0.17, -0.125, 0.33), (-0.02, -0.150, 0.18), (0.14, -0.135, 0.02)], 0.045, mat("sashm", (0.80, 0.22, 0.24)))
    sh.parent = O["rom"].body
    for k in range(9):
        a = PI * (0.08 + 0.84 * k / 8)
        lf = blob("lau", (0.225 * math.cos(a), -0.20 + 0.0, 0.345 + 0.02 * math.sin(a)), (0.050, 0.020, 0.028), mat("leafa", (0.27, 0.50, 0.22)), 12)
        lf.parent = O["rom"].head
    O["bas"] = [join("bas", [lathe("b0", [(0.0, 0.0), (0.16, 0.0), (0.22, 0.20), (0.20, 0.20), (0.0, 0.05)], mat("bask", (0.72, 0.50, 0.28), 0.9), seg=24), *[ball("b1", (0.09 * math.cos(a), 0.09 * math.sin(a), 0.20), 0.075, cs[i % 3], 14) for a in [k * PI / 2.5 for k in range(5)]]]) for i in range(3)]
    return O


def spot(i, n=7):
    """Two rows of blocks: 4 behind on a step, 3 in front."""
    return V((-1.14 + 0.76 * i, 0.55, 0.93)) if i < 4 else V((-0.76 + 0.76 * (i - 4), -0.05, 0.03))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "dias":
        ask = t >= T_ASK - 0.02
        a = t - T_ASK if ask else t
        n = int(a / 0.62) % 7
        hopk = S(PI * ((a / 0.62) % 1))
        kick = a - 3.2 if ask else -1
        for i, o in enumerate(O["d"]):
            p = V((-0.97 + 0.72 * (i % 3), 0.62 - 0.06 * (i // 3), 0.03 + 0.60 * (2 - i // 3)))
            if i == 6:
                p = V((-0.25, 0.50, 0.03))
            z = 0.0
            r = 0.0
            if i == 1 and kick > 0:                             # goodbye Monday
                q = min(1.2, kick)
                p = p + V((-2.2 * q, -0.8 * q, 1.6 * q - 2.6 * q * q))
                r = -5 * q
            put(o, (p.x, p.y, p.z + z), (0, r, 0), 1.0 if not (i == 1 and kick > 1.1) else 0.0)
        for i, o in enumerate(O["puf"]):
            b = i * PI / 4
            put(o, (-0.31 + (0.2 + 0.8 * kick) * C(b), 0.20, 1.50 + (0.2 + 0.6 * kick) * S(b)), None, max(0.0, 1 - kick / 0.5) if kick > 0 else 0.0)
        O["you"].set((1.10, -0.75, 0.03), -0.55, armL=(0.3, 0.2) if not ask else (2.6, 0.3 + 0.2 * S(t * 9)), armR=(2.0, 0.1), look=(-0.22, 0.25), mouth="o" if not ask else ("laugh" if kick > 0 else "smile"), brow=0.8, hop=0.10 * abs(S(t * 7)) * (kick > 0), t=t, arrow=not ask and t < 3.0)
        return {"pts": {}, "ask": ask, "kick": kick, "n": n}
    if w == "ceu":
        a, b = t - T_SKY, t - T_SEVEN
        n = 0
        P = []
        for i, o in enumerate(O["pl"]):
            on = pop(b, 0.15 + 0.62 * i, 0.35)
            n += on > 0.5
            x, z = ((-0.84, 1.98), (-0.52, 2.70), (-0.10, 2.12), (0.14, 2.56), (0.42, 2.00), (0.72, 2.68), (1.02, 2.12))[i]
            x += 0.13 * S(0.55 * a + 1.3 * i)
            z += 0.05 * C(0.55 * a + 1.3 * i)
            P.append((x, z))
            put(o, (x, 1.9, z), None, on)
        for i, q in enumerate(O["bab"]):
            q.set(((-0.85, 0.85)[i], -0.55, 0.03), (0.6, -0.6)[i], armL=(2.5, 0.1) if i == 0 else (0.3, 0.2), armR=(2.5, 0.1) if i == 1 else (0.3, 0.2), look=(0, 0.40), mouth="none", brow=0.6, t=t + i, arrow=False)
        return {"pts": {}, "n": n, "a": a}
    if w == "nomes":
        a = t - T_NAME
        for i, (o, b, h) in enumerate(O["nm"]):
            k = pop(a, 0.2 + 0.45 * i, 0.35)
            hi = smooth((t - T_MART) / 0.25) if i == 1 else 0.0
            put(o, h + V((0, 0, 0.10 * abs(S((t - T_MART) * 5)) * hi)), (0, 0, 0), k * 0.96)
            put(b, h + V((0, 0, 1.18 + 0.05 * S(t * 2 + i) + 0.10 * abs(S((t - T_MART) * 5)) * hi)), None, k * (1 + 0.15 * hi))
        O["y3"].set((0, -0.80, 0.03), 0.0, armL=(2.5, 0.4), armR=(2.5, 0.4), look=(0.4 * S(t * 1.6), 0.30), mouth="smile", t=t, arrow=False, s=0.78)
        return {"pts": {"a": (-0.94, -0.3, 2.62), "b": (0.0, -0.3, 2.62), "c": (0.94, -0.3, 2.62)}, "a": a, "m": t > T_MART}
    if w == "roma":
        a, b = t - T_ROME, t - T_EIGHT
        for i, o in enumerate(O["e"]):
            k = pop(a, 0.6 + 0.22 * i, 0.3)
            x = -0.47 + 0.59 * (i % 4)
            z = 0.735 if i < 4 else 0.25
            y = 0.40
            hi = i == 7 and b > 0
            put(o, (x, y - 0.20 * hi, z + 0.0 * hi), None, k * (1.06 if hi else 1.0))
        O["rom"].set((-1.08, -0.30, 0.03), 0.30, armL=(1.9, 0.1), armR=(0.3, 0.2), look=(0.25, 0.12), mouth="smile", t=t, arrow=False, s=0.92)
        for i, o in enumerate(O["bas"]):
            put(o, (-0.18 + 0.52 * i, -0.62, 0.03), None, pop(b, 0.3 + 0.2 * i, 0.3))
        return {"pts": {"h": (1.0, 0.2, 1.52)}, "b": b, "n": max(0, min(8, int((a - 0.4) / 0.22)))}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "dias":
        if row["ask"]:
            return ("TCHAU, SEGUNDA!", None, TEAL, CREAM) if row["kick"] > 0 else ("QUAL DIA VOCÊ APAGAVA?", None, GOLD, INK, 52)
        return ("7 DIAS. MAS POR QUÊ?", None, CREAM, INK, 56)
    if w == "ceu":
        return ("CERCA DE 4.000 ANOS ATRÁS", None, CREAM, INK, 50) if row["n"] < 1 else (f"{row['n']} {'LUZ' if row['n'] == 1 else 'LUZES'}", "MUDANDO DE LUGAR NO CÉU", GOLD if row["n"] == 7 else CREAM, INK)
    if w == "nomes":
        return ("EM ESPANHOL AINDA DÁ PRA VER", None, CREAM, INK, 46) if not row["m"] else ("TERÇA = MARTES = MARTE", None, RED, CREAM, 52)
    return (f"ROMA: {max(1, row['n'])} DIAS", None, CREAM if row["n"] < 8 else RED, INK if row["n"] < 8 else CREAM)


EP = dict(
    end=END, title=("POR QUE A SEMANA", "TEM 7 DIAS?"), counter=counter, fstop=3.2,
    shots=[(0, "dias", (0.06, 0, 1.25), 5.4, -5, 8), (T_SKY, "dias", (0.06, 0, 1.22), 5.0, 4, 8), (T_SKY, "ceu", (0, 0, 1.60), 5.6, -4, 4, "cut"), (T_NAME, "ceu", (0, 0, 1.62), 5.3, 4, 4),
           (T_NAME, "nomes", (0, 0, 1.50), 5.7, -4, 6, "cut"), (T_ROME, "nomes", (0, 0, 1.52), 5.3, 4, 6), (T_ROME, "roma", (0.04, 0, 1.42), 6.5, -5, 8, "cut"), (T_ASK, "roma", (0.10, 0, 1.40), 6.2, 4, 8),
           (T_ASK, "dias", (0.06, 0, 1.25), 5.4, -5, 8, "cut"), (T_CARD - 0.1, "dias", (0.06, 0, 1.22), 5.2, 4, 8), (T_CARD + 1.2, "dias", (0.06, 0, 0.85), 7.9, 4, 8)],
    caps=[(0.0, "O ANO TEM 12, O DIA TEM 24"), (2.0, "DE ONDE SAIU O 7?", GOLD, INK), (T_SKY, "A HISTÓRIA MAIS ACEITA: BABILÔNIA"), (T_SEVEN, "7 LUZES MUDAVAM DE LUGAR"), (T_SEVEN + 4.4, "UM DIA PRA CADA UMA", GOLD, INK), (T_NAME, "OS NOMES GUARDARAM ISSO"), (T_MART, "TERÇA É O DIA DE MARTE", RED, CREAM), (T_ROME, "MAS NEM TODO MUNDO USAVA 7"), (T_EIGHT, "EM ROMA ERAM 8, COM FEIRA", GOLD, INK), (T_ASK, "SE VOCÊ MANDASSE NA SEMANA…"), (T_ASK + 2.0, "QUAL DIA IA EMBORA?", GOLD, INK)],
    tags=[(T_NAME + 0.8, T_ROME, "a", "LUA", CREAM, INK, 0, 32), (T_NAME + 1.2, T_ROME, "b", "MARTE", RED, CREAM, 0, 32), (T_NAME + 1.6, T_ROME, "c", "VÊNUS", GOLD, INK, 0, 32), (T_EIGHT + 0.3, T_ASK, "h", "FEIRA!", GOLD, INK, 0, 34)],
    card=(T_CARD, [(GOLD, "7 LUZES NO CÉU", "Sol, Lua e 5 planetas"), (RED, "MARTES = MARTE", "o espanhol guardou os nomes"), (TEAL, "ROMA JÁ USOU 8", "antes de mudar pra 7")], "PRÓXIMO: POR QUE FEVEREIRO TEM SÓ 28 DIAS?"),
    cues=[(0.1, "clonk.wav", 0.35), (2.0, "ding.wav", 0.35), (T_SKY, "puff.wav", 0.2), *[(T_SEVEN + 0.15 + 0.62 * i, "ding.wav", 0.24) for i in range(7)], (T_SEVEN + 4.5, "sparkle.wav", 0.4), *[(T_NAME + 0.2 + 0.45 * i, "boing.wav", 0.3) for i in range(3)], (T_MART, "ding.wav", 0.4), *[(T_ROME + 0.6 + 0.22 * i, "clonk.wav", 0.3) for i in range(8)], (T_EIGHT + 0.1, "sparkle.wav", 0.35), (T_ASK, "puff.wav", 0.25), (T_ASK + 2.0, "ding.wav", 0.35), (T_ASK + 3.2, "clonk_big.wav", 0.5), (T_ASK + 3.3, "slide-down.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

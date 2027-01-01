"""CuboLab EP111: "E se uma formiga cair de um prédio?" (the air holds it). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from lagartixa import ant  # noqa: E402

END = 42.0
T_JUMP, T_TOP, T_AIR, T_YOU, T_PARA, T_LAND, T_WHO, T_CARD = 4.2, 9.6, 14.4, 19.6, 25.0, 28.6, 32.2, 36.8


def cloud(name, m, k=0):
    g = random.Random(k)
    return merge(name, [ball("cl", (x, 0, z), r, m, 20) for x, z, r in ((-0.42, 0, 0.24), (-0.14, 0.10, 0.32), (0.18, 0.06, 0.29 + 0.03 * g.random()), (0.44, 0, 0.21), (0.0, -0.06, 0.28))])


def build(st):
    M = st.M
    O = {}
    wall, win, win2 = mat("bldg", (0.86, 0.60, 0.46), 0.7), mat("win", (0.40, 0.62, 0.74), 0.2), mat("win2", (1.0, 0.84, 0.46), 0.3, emit=(1.0, 0.76, 0.32), strength=0.6)
    white = mat("cloudw", (0.96, 0.96, 0.95), 0.9)
    # ---- the edge of the roof, with a big ant on it
    st.set("topo", 5.6, 4.4, (0.60, 0.62, 0.66), (0.46, 0.70, 0.88), floor=False)
    H = 24.0                                                    # a wall that goes on and on
    bld = [box("w", (-1.55, 0.4, 1.0 - H / 2), (2.7, 2.4, H), wall, 0.0)]
    bld.append(box("cor", (-1.50, 0.4, 1.02), (2.86, 2.6, 0.16), mat("corn", (0.94, 0.88, 0.78)), 0.03))
    q = []
    for j in range(34):
        for i in range(3):
            g = random.Random(i * 50 + j)
            q.append(((-2.35 + 0.78 * i, -0.81, 0.45 - 0.68 * j), g.random() < 0.25))
    base = [box("wi0", (0, 0, 0), (0.46, 0.05, 0.42), win, 0.02), box("wi1", (0, 0, 0), (0.46, 0.05, 0.42), win2, 0.02)]
    wins = []
    for (p, lit) in q:
        o = base[int(lit)].copy()
        o.data = base[int(lit)].data.copy()
        cena._add(o)
        o.location = p
        wins.append(o)
    side = [box("wi2", (-0.18, -0.35 + 0.72 * i, 0.45 - 0.68 * j), (0.05, 0.42, 0.42), win, 0.02) for j in range(34) for i in range(3)]
    O["bld"] = join("bld", bld + [merge("wins", wins + side)])
    for o in base:
        o.location = (0, 0, -80)
    O["ant"] = ant(M)
    O["c0"] = [cloud("cc%d" % i, white, i) for i in range(5)]
    # ---- the air holds it
    st.set("ar", 5.6, 4.4, (0.60, 0.62, 0.66), (0.40, 0.66, 0.84), floor=False)
    O["ant2"] = ant(M)
    O["str"] = [tube("sr", [(0, 0, 0)] * 21, 0.020, mat("airw", (0.94, 0.98, 1.0), 0.4, emit=(0.9, 0.97, 1.0), strength=0.35), taper=[0.25 + 0.75 * math.sin(PI * k / 20) for k in range(21)]) for _ in range(12)]
    ar = mat("arr", (0.98, 0.74, 0.20), 0.35)
    ag = mat("arg", (0.94, 0.30, 0.24), 0.35)
    A = [(-0.07, 0.0), (0.07, 0.0), (0.07, 0.42), (0.19, 0.42), (0.0, 0.68), (-0.19, 0.42), (-0.07, 0.42)]
    O["up"], O["dn"] = prism("up", A, 0.10, ar, bevel=0.02), prism("dn", [(x, -z) for x, z in A], 0.10, ag, bevel=0.02)
    # ---- a person, much faster (with a parachute, of course)
    st.set("ceu", 5.6, 4.4, (0.60, 0.62, 0.66), (0.42, 0.62, 0.90), floor=False)
    O["you"] = Boneco(M, you=True, s=1.5)
    O["cl"] = [cloud("cd%d" % i, white, 9 + i) for i in range(7)]
    O["line"] = [tube("sl", [(0, 0, -0.35), (0, 0, 0.35)], 0.014, mat("airw", (0.94, 0.98, 1.0), 0.4)) for _ in range(16)]
    cs = [mat("p0", (0.94, 0.34, 0.28), 0.7), mat("p1", (0.98, 0.94, 0.86), 0.7)]
    n, g = 12, []
    for k in range(n):
        vs, fs = [], []
        for i in range(5):
            a = 2 * PI * (k + i / 4) / n
            for j in range(9):
                b = PI / 2 * j / 8
                puff = 1 + 0.045 * math.sin(PI * i / 4) * math.cos(b)
                vs.append((1.25 * puff * math.cos(b) * math.cos(a), 1.25 * puff * math.cos(b) * math.sin(a), 0.86 * math.sin(b)))
        for i in range(4):
            for j in range(8):
                fs.append((i * 9 + j, (i + 1) * 9 + j, (i + 1) * 9 + j + 1, i * 9 + j + 1))
        g.append(mesh("pa", vs, fs, cs[k % 2]))
    O["par"] = join("par", g)
    O["cord"] = [tube("pl", [(0, 0, 0), (0, 0, 1)], 0.009, M["white"]) for k in range(n)]    # from the rim to his two hands
    O["pack"] = box("pack", (0, 0, 0), (0.30, 0.16, 0.36), M["dark"], 0.05)
    # ---- down on the pavement
    st.set("chao", 5.8, 4.6, (0.70, 0.68, 0.66), (0.94, 0.70, 0.44))
    for x in (-1.9, -0.6, 0.7, 2.0):
        box("jt", (x, 0, 0.034), (0.03, 4.4, 0.01), mat("joint", (0.46, 0.44, 0.44)), 0.0)
    O["ant3"] = ant(M)
    O["you3"] = Boneco(M, you=True, s=1.25)
    O["dst"] = [ball("ds", (0, 0, 0), 0.05, mat("dustm", (0.84, 0.80, 0.74), 0.9), 12) for _ in range(8)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "topo":
        j = max(0.0, t - T_JUMP)
        # it falls; the picture goes down with it, the windows run up
        v = 1 - math.exp(-1.3 * j)
        fall = 2.0 * (j - (1 - math.exp(-1.3 * j)) / 1.3) if j > 0 else 0.0
        fall = min(fall, 14.0)
        x = -0.40 + 0.98 * smooth(j / 0.7)
        hopz = 0.35 * S(PI * min(1.0, j / 0.45)) if j < 0.45 else 0.0
        z = 1.40 + hopz - 0.12 * smooth(j / 1.5)
        put(O["bld"], (0, 0, fall))
        O["ant"].matrix_basis = T((x, -0.45, z)) @ R(0.35 * S(t * 2) if j > 0 else 0.0, 4, "Y") @ R(PI + 0.5 * S(t * 1.1) * (j > 0), 4, "Z") @ cena.Matrix.Scale(1.45, 4)
        for i, o in enumerate(O["c0"]):
            put(o, ((2.5, 1.3, 3.0, 1.6, 2.6)[i], 7.0, (0.9, -2.6, -5.4, -8.6, -12.0)[i] + 1.5 * fall), None, 1.35)      # far back: they come up from behind the desk, not through it
        return {"pts": {"a": (x, -1.0, z + 0.50)}, "v": 6 * v if j > 0 else 0.0, "j": j}
    if w == "ar":
        a = t - T_TOP
        c = V((0, 0, 1.55 + 0.05 * S(t * 2.4)))
        O["ant2"].matrix_basis = T(c) @ R(0.18 * S(t * 1.7), 4, "Y") @ R(PI * 0.86, 4, "Z") @ R(0.15 * S(t * 1.3), 4, "X") @ cena.Matrix.Scale(2.7, 4)
        for i, o in enumerate(O["str"]):
            x0, y0 = -1.30 + 0.236 * i, 0.30 if i % 2 else -0.42
            ph = (t * 0.9 + i * 0.37) % 1
            P = []
            for k in range(21):
                z = -0.9 + 5.4 * (ph + 0.26 * (k / 20 - 0.5)) - 0.2
                near = math.exp(-((z - 1.7) / 0.62) ** 2)
                P.append((x0 + (0.42 if x0 > 0 else -0.42) * near * math.exp(-(x0 / 0.85) ** 2), y0, z))
            retube(o, P)
        put(O["up"], (-0.95, -0.70, 1.12), None, pop(a, 1.0, 0.35) * (1.25 + 0.05 * S(t * 6)))
        put(O["dn"], (0.95, -0.70, 1.80), None, pop(a, 0.4, 0.35) * 0.62)
        return {"pts": {"u": (-0.95, -0.8, 2.25), "d": (0.95, -0.8, 2.10)}, "a": a}
    if w == "ceu":
        a, p = t - T_YOU, t - T_PARA
        op = smooth((p + 0.02) / 0.6)
        up = smooth((p + 0.42) / 0.42)                          # the arms go up (around the outside of the face) before it opens
        sp = lerp(1.0, 0.13, smooth(p / 0.9))
        z0 = 1.05
        sit = op
        Y = O["you"].set((0, 0, z0 + 0.25 * op), 0.15 * S(t * 0.9), armL=(lerp(1.6, 2.75, up), lerp(1.2, 0.30, up) + 0.55 * S(PI * up)), armR=(lerp(1.6, 2.75, up), lerp(1.2, 0.30, up) + 0.55 * S(PI * up)), legs=(0.25 + 0.2 * S(t * 7) * (1 - op), 0.25 - 0.2 * S(t * 7) * (1 - op)), mouth="o" if p < 0.3 else "smile", eyes=1.2 if p < 0.3 else 1.0, brow=1.0 if p < 0.3 else 0.2, lean=0.25 * (1 - op), t=t, arrow=False)
        O["pack"].matrix_basis = Y.M @ Y.B @ T((0, 0.22, 0.44))
        show(O["pack"], True)
        put(O["par"], (0, 0.05, z0 + 0.25 + 2.30), (0.04 * S(t * 2), 0.05 * S(t * 1.6), 0), (lerp(0.38, 1.0, op), lerp(0.38, 1.0, op), lerp(0.3, 1.0, op)) if op > 0.02 else 0.0)
        cena.bpy.context.view_layer.update()
        for k, o in enumerate(O["cord"]):
            an = 2 * PI * (k + 0.5) / 12
            hand = Y.hand(1 if C(an) > 0 else 0).translation
            retube(o, [tuple(O["par"].matrix_basis @ V((1.245 * C(an), 1.245 * S(an), 0.0))), (hand.x, hand.y, hand.z + 0.02)])
            show(o, op > 0.02)
        tr = 7.5 * min(a, T_PARA - T_YOU) + (7.5 * 0.13 * max(0.0, p) + 7.5 * 0.35 * (1 - math.exp(-3 * max(0.0, p))))
        for i, o in enumerate(O["cl"]):
            z = (tr * 0.85 + i * 1.9) % 13.3 - 1.9
            put(o, ((-2.6, 2.3, -1.2, 3.0, -3.1, 1.2, 2.0)[i], 7.0, z), None, 1.55)
        for i, o in enumerate(O["line"]):
            z = (tr * 1.6 + i * 0.77) % 6.5 - 1.5
            put(o, ((1 if i % 2 else -1) * (0.50 + 0.125 * (i // 2)), -0.4 + 0.12 * (i % 5), z), None, (1, 1, 1.4 * (1 - smooth((p + 0.34) / 0.30))) if p < -0.05 else 0.0)
        return {"pts": {"y": (0.0, -0.5, 3.0)}, "v": 200 * smooth(a / 3.4) if p < 0 else lerp(200, 20, smooth(p / 0.9)), "p": p}
    if w == "chao":
        a = t - T_LAND
        u = min(1.0, a / 0.7)
        go = max(0.0, a - 1.5)
        x = -0.20 - 0.12 * go if t < T_WHO else -0.20 - 0.12 * (T_WHO - T_LAND - 1.5)
        z = lerp(2.9, 0.25, u) if u < 1 else 0.25 + 0.05 * abs(S(9 * (a - 0.7))) * math.exp(-4 * (a - 0.7))
        st_ = 0.02 * abs(S(t * 16)) * (go > 0 and t < T_WHO)
        O["ant3"].matrix_basis = T((x, -0.55, z + st_)) @ R(0.05 * S(t * 16) * (go > 0 and t < T_WHO), 4, "Y") @ R(0.0, 4, "Z") @ cena.Matrix.Scale(1.7, 4)
        for i, o in enumerate(O["dst"]):
            q = a - 0.7
            b = i * PI / 4
            put(o, (-0.25 + (0.35 + 0.7 * q) * C(b), -0.55 + (0.25 + 0.4 * q) * S(b), 0.08 + 0.1 * q), None, max(0.0, 1 - q / 0.6) if q > 0 else 0.0)
        O["you3"].set((0.86, 0.55, 0.03), -0.45, armL=(1.9, 0.1) if a < 3.2 else (0.3, 0.2), armR=(0.3, 0.2) if t < T_WHO else (2.5, 0.2), look=(-0.40, -0.28 if a > 0.6 else 0.15), mouth="o" if t < T_WHO else "smile", brow=0.9 * (t < T_WHO), t=t, arrow=t > T_WHO)
        return {"pts": {"a": (x, -1.0, 0.95)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "topo":
        return ("ELA VAI PULAR…", None) if row["j"] <= 0 else (f"{row['v']:.0f} km/h", "VELOCIDADE DA QUEDA", GOLD if row["v"] > 5.5 else CREAM, INK)
    if w == "ar":
        return ("6 km/h E NÃO PASSA DISSO", None, GOLD, INK, 50)
    if w == "ceu":
        return (f"{round(row['v'] / 5) * 5:.0f} km/h", "UMA PESSOA CAINDO", RED if row["v"] > 150 else CREAM, CREAM if row["v"] > 150 else INK)
    return ("ANDANDO COMO SE NADA…", None, TEAL, CREAM, 54) if t < T_WHO else ("QUEM MAIS SOBREVIVERIA?", None, GOLD, INK, 50)


EP = dict(
    end=END, title=("E SE UMA FORMIGA", "CAIR DE UM PRÉDIO?"), counter=counter, fstop=3.2,
    shots=[(0, "topo", (-0.20, -0.4, 1.35), 3.9, 10, 10), (T_JUMP, "topo", (0.0, -0.4, 1.35), 3.7, 4, 14), (T_JUMP + 0.8, "topo", (0.18, -0.4, 1.38), 4.2, 2, 10), (T_TOP, "topo", (0.22, -0.4, 1.42), 4.5, -5, 7),
           (T_TOP, "ar", (0, 0, 1.45), 4.6, -4, 5, "cut"), (T_YOU, "ar", (0, 0, 1.45), 4.3, 4, 5), (T_YOU, "ceu", (0, 0, 1.75), 5.2, -5, 4, "cut"), (T_PARA, "ceu", (0, 0, 1.80), 5.4, 3, 4), (T_PARA + 0.8, "ceu", (0, 0, 2.25), 6.8, 4, 4), (T_LAND, "ceu", (0, 0, 2.25), 6.6, 5, 4),
           (T_LAND, "chao", (0.05, 0, 1.05), 5.2, -5, 12, "cut"), (T_CARD - 0.1, "chao", (0.05, 0, 1.05), 5.0, 4, 12), (T_CARD + 1.2, "chao", (0.05, 0, 0.80), 7.6, 4, 9)],
    caps=[(0.0, "ELA VAI PULAR DO TERRAÇO"), (2.2, "SOBREVIVE OU NÃO? VOTE", GOLD, INK), (T_JUMP, "LÁ VAI ELA…"), (T_JUMP + 2.6, "REPARE NA VELOCIDADE"), (T_TOP, "ELA PARA DE ACELERAR!", GOLD, INK), (T_TOP + 2.2, "É LEVE: O AR CONSEGUE SEGURAR"), (T_YOU, "E UMA PESSOA?"), (T_YOU + 2.6, "CHEGA A CERCA DE 200 km/h", RED, CREAM), (T_PARA, "POR ISSO EXISTE PARAQUEDAS", TEAL, CREAM), (T_LAND, "E A FORMIGA?"), (T_LAND + 1.5, "NEM PERCEBEU", GOLD, INK), (T_WHO, "BICHO PEQUENO CAI DEVAGAR"), (T_WHO + 2.2, "QUAL MAIS CAIRIA ASSIM?", GOLD, INK)],
    tags=[(0.5, T_JUMP, "a", "EU?", CREAM, INK, 0, 36), (T_TOP + 0.6, T_YOU, "d", "PESO", RED, CREAM, 0, 32), (T_TOP + 1.2, T_YOU, "u", "AR", GOLD, INK, 0, 36), (T_LAND + 0.8, T_LAND + 2.6, "a", "TIC", CREAM, INK, 0, 34)],
    card=(T_CARD, [(GOLD, "SÓ 6 km/h", "ela para de acelerar bem cedo"), (TEAL, "O AR SEGURA", "porque ela é leve demais"), (RED, "VOCÊ: UNS 200 km/h", "só com paraquedas, combinado?")], "PRÓXIMO: POR QUE O RELÓGIO GIRA PRA ESSE LADO?"),
    cues=[(0.1, "wind_mighty.wav", 0.18), (2.2, "ding.wav", 0.35), (T_JUMP, "boing.wav", 0.4), (T_JUMP + 0.4, "slide-down.wav", 0.4), (T_TOP, "ding.wav", 0.4), (T_TOP + 0.4, "clonk.wav", 0.3), (T_TOP + 1.0, "zip-up.wav", 0.35), (T_YOU, "wind_mighty.wav", 0.25), (T_YOU + 0.2, "slide-down.wav", 0.35), (T_PARA, "clonk_big.wav", 0.4), (T_PARA + 0.1, "puff.wav", 0.5), (T_LAND + 0.7, "clink.wav", 0.4), *[(T_LAND + 1.6 + 0.25 * i, "clink.wav", 0.15) for i in range(8)], (T_WHO, "puff.wav", 0.25), (T_WHO + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

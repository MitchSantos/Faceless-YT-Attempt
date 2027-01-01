"""CuboLab EP106: "Por que a maçaneta dá choque?" (dry air lets the charge build up). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_WHY, T_RUB, T_FING, T_ZAP, T_AIR, T_DRY, T_PAIR, T_TOUCH, T_CARD = 3.8, 6.6, 13.0, 16.4, 20.6, 23.4, 30.4, 32.4, 36.8


def zig(o, a, b, t, wide=0.16, n=9):
    """A little lightning from a to b, another one every 1/16 s."""
    g = random.Random(int(t * 16) * 7 + 3)
    a, b = V(a), V(b)
    P = [a.lerp(b, k / n) + V((g.uniform(-1, 1), g.uniform(-0.4, 0.4), g.uniform(-1, 1))) * wide * math.sin(PI * k / n) for k in range(n + 1)]
    retube(o, P, [1.0 - 0.45 * abs(2 * k / n - 1) for k in range(n + 1)])


def door(M, x, y, z=2.7):
    w, d = mat("doorw", (0.86, 0.84, 0.78), 0.5), mat("doorp", (0.72, 0.36, 0.26), 0.5)
    box("df", (x, y, z / 2 + 0.05), (1.62, 0.14, z + 0.12), w, 0.02)
    box("dd", (x, y - 0.07, z / 2), (1.36, 0.10, z - 0.06), d, 0.02)
    for s, h in ((0.72, 0.98), (1.94, 1.10)):
        box("dp", (x, y - 0.125, s), (0.98, 0.03, h), mat("doorq", (0.80, 0.44, 0.32), 0.5), 0.02)


def knob(M, p, r=0.10):
    b = mat("brass", (0.95, 0.70, 0.26), 0.2)
    return join("knob", [cyl("k0", (0, 0.10, 0), r * 0.42, 0.16, b, 24, (PI / 2, 0, 0)), cyl("k1", (0, 0.16, 0), r * 0.95, 0.03, b, 32, (PI / 2, 0, 0)), ball("k2", (0, 0, 0), r, b, 32)], p)


def build(st):
    M = st.M
    O = {}
    hot, neg = mat("hot", (1.0, 0.95, 0.55), 0.3, emit=(1.0, 0.92, 0.45), strength=5.0), mat("neg", (1.0, 0.84, 0.22), 0.3, emit=(1.0, 0.80, 0.2), strength=0.5)
    rug, rug2 = mat("rug", (0.24, 0.40, 0.60), 0.95), mat("rug2", (0.94, 0.80, 0.56), 0.95)
    new = lambda n: tube(n, [(0, 0, 0.1 * k) for k in range(10)], 0.026, hot)  # noqa: E731
    # ---- the door
    st.set("porta", 5.8, 4.6, (0.66, 0.46, 0.32), (0.94, 0.70, 0.44))
    door(M, 0.62, 0.9)
    O["kn"] = knob(M, (0.10, 0.62, 1.30), 0.105)
    box("rg", (-0.55, 0.0, 0.05), (3.0, 1.5, 0.05), rug, 0.02)
    box("rg", (-0.55, 0.0, 0.062), (2.7, 1.22, 0.05), rug2, 0.01)
    box("rg", (-0.55, 0.0, 0.072), (2.4, 0.94, 0.05), rug, 0.01)
    O["you"], O["z0"] = Boneco(M, you=True, s=1.55), new("z0")
    # ---- walking charges you up
    st.set("tapete", 5.8, 4.6, (0.66, 0.46, 0.32), (0.36, 0.44, 0.66))
    box("rg", (0, 0.0, 0.05), (3.9, 2.0, 0.05), rug, 0.02)
    g = random.Random(2)
    pile = merge("pl", [cyl("pc", (g.uniform(-1.85, 1.85), g.uniform(-0.92, 0.92), 0.10), 0.030, 0.10, rug if g.random() < 0.6 else rug2, 6, (g.uniform(-0.3, 0.3), g.uniform(-0.3, 0.3), 0)) for _ in range(420)])
    pile.location = (0, 0, 0)
    O["you1"] = Boneco(M, you=True, s=1.7)
    O["q"] = [join("q%d" % i, [ball("qb", (0, 0, 0), 0.062, neg, 16), box("qm", (0, -0.058, 0), (0.062, 0.016, 0.016), M["dark"], 0.003)]) for i in range(40)]
    # ---- the finger and the knob
    st.set("dedo", 5.6, 4.4, (0.60, 0.42, 0.32), (0.16, 0.20, 0.40), light=0.95)
    sk = M["skin"][1]
    n = 26
    O["fin"] = join("fin", [lathe("f0", [(0.0, 0.62), (0.10, 0.60), (0.22, 0.52), (0.30, 0.38), (0.335, 0.18), (0.34, -0.10), (0.315, -0.40), (0.33, -0.75), (0.35, -1.2), (0.35, -3.0), (0, -3.0)], sk, seg=40), blob("f1", (0, 0, 0.30), (0.20, 0.10, 0.25), mat("nail", (0.98, 0.80, 0.72), 0.3), 24)])
    O["fin"].children[1].location = (0, -0.265, 0.26)
    b = mat("brass", (0.95, 0.70, 0.26), 0.2)
    O["big"] = join("big", [ball("b0", (0, 0, 0), 0.72, b, 48), cyl("b1", (0.86, 0, 0), 0.30, 0.6, b, 32, (0, PI / 2, 0)), cyl("b2", (1.14, 0, 0), 0.78, 0.12, b, 48, (0, PI / 2, 0))], (1.02, 0, 1.62))
    O["z1"] = [new("z1%d" % i) for i in range(3)]
    O["q2"] = [join("r%d" % i, [ball("qb", (0, 0, 0), 0.075, neg, 16), box("qm", (0, -0.070, 0), (0.075, 0.018, 0.018), M["dark"], 0.003)]) for i in range(18)]
    # ---- dry air, damp air
    st.set("ar", 5.8, 4.6, (0.70, 0.62, 0.54), (0.50, 0.58, 0.70))
    O["pd"], O["pw"] = Boneco(M, you=True, s=1.15), Boneco(M, shirt=2, skin=2, hair=1, s=1.15)
    box("wall", (0, 0.55, 1.15), (0.10, 2.4, 2.3), M["white"], 0.03)
    O["bar"] = [box("br", (0, 0, 0.5), (0.40, 0.40, 1.0), mat("br%d" % i, c), 0.03) for i, c in enumerate(((0.96, 0.42, 0.22), (0.26, 0.62, 0.86)))]
    dr = mat("drop", (0.42, 0.74, 0.98), 0.15)
    O["dr"] = [lathe("dw", [(0.0, -0.07), (0.045, -0.055), (0.062, -0.015), (0.045, 0.035), (0.0, 0.11)], dr, seg=16) for _ in range(26)]
    O["qd"] = [ball("qd", (0, 0, 0), 0.050, neg, 12) for _ in range(34)]
    O["qw"] = [ball("qw", (0, 0, 0), 0.050, neg, 12) for _ in range(5)]
    O["sun"] = join("sun", [ball("s0", (0, 0, 0), 0.20, mat("sun", (1.0, 0.78, 0.24), 0.4), 24)] + [box("s1", (0.32 * math.cos(a), 0, 0.32 * math.sin(a)), (0.13, 0.05, 0.05), mat("sun", (1.0, 0.78, 0.24), 0.4), 0.01, ) for a in [k * PI / 4 for k in range(8)]])
    for o, a in zip(O["sun"].children[1:], [k * PI / 4 for k in range(8)]):
        o.rotation_euler = (0, -math.atan2(o.location.z, o.location.x), 0)
    # ---- a handshake
    st.set("maos", 5.8, 4.6, (0.66, 0.46, 0.32), (0.92, 0.58, 0.40))
    box("rg", (0, 0.0, 0.05), (3.6, 1.7, 0.05), rug, 0.02)
    box("rg", (0, 0.0, 0.062), (3.2, 1.36, 0.05), rug2, 0.01)
    O["a"], O["b"], O["z2"] = Boneco(M, you=True, s=1.5), Boneco(M, shirt=3, skin=3, hair=0, s=1.5, long_hair=True), new("z2")
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "porta":
        u = smooth(t / 1.15)
        z = t - 1.25
        zap = 0 < z < 0.45
        back = smooth((z - 0.05) / 0.3)
        x = lerp(-1.25, -0.42, u) - 0.40 * back
        Y = O["you"].set((x, 0.10, 0.10), lerp(PI / 2 - 0.25, 0.35, back), armR=(0.3, 0.2) if back < 0.5 else (0.7, 0.9), armL=(lerp(0.2, 1.62, smooth(t / 0.9)) if back < 0.5 else 1.5 + 0.5 * S(t * 30) * math.exp(-1.6 * z), 0.12), walk=1.24 * u if u < 1 else None, look=(0.0, 0.0), mouth="smile" if z < 0 else "o", eyes=1.0 if z < 0 else 1.25, brow=0.0 if z < 0 else 1.0, hop=0.30 * S(PI * min(1.0, max(0.0, z) / 0.4)), t=t, arrow=z > 1.0)
        h = Y.hand(0, (0, 0, -0.40)).translation
        zig(O["z0"], h, (0.04, 0.55, 1.30), t, 0.10)
        put(O["z0"], None, None, 1.0 if zap and z < 0.2 else 0.0)
        return {"pts": {"k": (0.30, 0.2, 1.95)}, "z": z}
    if w == "tapete":
        a = t - T_RUB
        x = 0.62 * S(a * 1.35)
        f = PI / 2 if C(a * 1.35) > 0 else -PI / 2
        O["you1"].set((x, 0, 0.12), lerp(0.0, f, 0.85), walk=2.4 * a, mouth="smile", t=t, arrow=False)
        n = 0
        for i, o in enumerate(O["q"]):
            t0 = 0.5 + 0.12 * i
            u = min(1.0, max(0.0, (a - t0) / 0.7))
            n += u >= 1
            h, an = (i * 0.7549) % 1, i * 3.5802 + t * 0.9        # two unrelated steps: scattered, never a string of beads
            r = lerp(0.50, 0.72, smooth((0.30 + 1.60 * h - 0.95) / 0.25)) + 0.05 * S(i)      # round the body, wider round the head
            p = V((x + r * C(an), r * S(an), 0.30 + 1.60 * h))
            q = V((x + 0.2 * S(i), 0.1 * C(i), 0.14))
            put(o, q.lerp(p, smooth(u)), (0, 0, 0), min(1.0, 3 * u))
        return {"pts": {}, "v": 35000 * (n / 40) ** 1.1, "a": a}
    if w == "dedo":
        a, z = t - T_FING, t - T_ZAP
        near = smooth(a / 3.2)
        rec = smooth((z - 0.5) / 0.35)
        tip = V((lerp(-0.95, -0.12, near) - 0.42 * rec, 0, 1.62))
        O["fin"].matrix_basis = T(tip) @ R(PI / 2, 4, "Y") @ T((0, 0, -0.62))
        zap = 0 < z < 0.5
        for i, o in enumerate(O["z1"]):
            zig(o, tip + V((-0.02, 0, 0.10 * (i - 1))), (0.32, 0, 1.62 + 0.14 * (i - 1)), t + i * 0.37, 0.13)
            put(o, None, None, 1.0 if zap and i <= int(z * 16) % 3 else 0.0)
        for i, o in enumerate(O["q2"]):
            u = smooth((a - 0.10 * i) / 1.6)
            dz = 0.52 * (((i * 0.7549 + 0.3) % 1) - 0.5)              # scattered over the fingertip, on its skin
            p = V((tip.x - 0.20 - 0.72 * ((i * 0.5698) % 1), -math.sqrt(0.34 ** 2 - dz * dz) - 0.05, 1.62 + dz))
            q = p + V((-2.0, 0, 0.1 * S(i * 3)))
            go = smooth((z - 0.03 * i) / 0.22)
            pp = q.lerp(p, u).lerp(V((0.75 + 0.1 * S(i), -0.60, 1.62 + 0.2 * C(i))), go)
            put(o, pp + V((0.012 * S(t * 23 + i), 0, 0.012 * C(t * 19 + i))), None, (1 - smooth((z - 0.35) / 0.3)) * min(1.0, 2 * u + 0.01))
        return {"pts": {"f": (tip.x - 0.75, -0.4, 2.15), "k": (1.05, -0.4, 2.50)}, "z": z, "a": a}
    if w == "ar":
        a, b = t - T_AIR, t - T_DRY
        O["pd"].set((-0.80, -0.25, 0.03), 0.12, armL=(0.4, 0.5), armR=(0.4, 0.5), mouth="o" if b > 1.0 else "smile", brow=0.8 * (b > 1.0), t=t, arrow=False)
        O["pw"].set((0.80, -0.25, 0.03), -0.12, mouth="smile", t=t + 2, arrow=False)
        put(O["sun"], (-0.95, 0.35, 2.80), (0, 0.4 * t, 0), 1.15 * pop(a, 0.2, 0.4))
        for i, o in enumerate(O["dr"]):
            u = (t * 0.16 + i * 0.618) % 1
            put(o, (0.22 + 1.22 * ((i * 0.37) % 1), -0.75 + 1.3 * ((i * 0.71) % 1), 0.35 + 2.3 * u), None, min(1.0, 6 * u, 6 * (1 - u)) * pop(a, 0.4, 0.4))
        k = smooth(b / 2.6)
        for i, o in enumerate(O["qd"]):
            h, an = (i * 0.7549) % 1, i * 3.5802 + t * 0.8
            r = lerp(0.42, 0.50, smooth((0.18 + 1.35 * h - 0.62) / 0.2))
            put(o, (-0.80 + r * C(an), -0.25 + r * S(an), 0.18 + 1.35 * h), None, pop(b, 0.08 * i, 0.25))
        for i, o in enumerate(O["qw"]):
            an = i * 2.4 + t * 0.8
            put(o, (0.80 + 0.42 * C(an), -0.25 + 0.42 * S(an), 0.35 + 0.22 * i), None, pop(b, 0.4 * i, 0.25))
        for i, (x, v) in enumerate(((-1.42, 35000), (1.42, 1500))):
            put(O["bar"][i], (x, -0.55, 0.04), None, (0.62, 0.62, max(0.012, 1.95 * v / 35000 * k)))
        return {"pts": {"a": (-0.80, -0.7, 2.22), "b": (0.80, -0.7, 2.22), "c": (-1.18, -0.8, 0.20), "d": (1.18, -0.8, 0.20)}, "k": k, "b": b}
    if w == "maos":
        z = t - T_TOUCH
        zap = 0 < z < 0.4
        far = smooth(z / 0.3)
        late = smooth((z - 1.6) / 0.4)                          # after the fright they laugh and shake the hand
        wag = late * S((z - 1.6) * 8.0)
        sh = 0.25 * S(PI * min(1.0, max(0.0, z) / 0.4))
        near = smooth((t - T_PAIR) / 1.9)
        d = lerp(1.05, 0.60, near) + 0.26 * far
        A = O["a"].set((-d, 0, 0.10), PI / 2 - 0.35, armL=(lerp(0.3, 1.45, near) * (1 - 0.5 * far) + 0.28 * wag, 0.0), armR=(0.2, 0.2 + 0.6 * far * (1 - 0.7 * late)), mouth="laugh" if late > 0.5 else "o" if z > 0 else "smile", eyes=1.2 if z > 0 else 1.0, brow=1.0 * (z > 0), hop=sh, t=t, arrow=False)
        B = O["b"].set((d, 0, 0.10), -PI / 2 + 0.35, armR=(lerp(0.3, 1.45, near) * (1 - 0.5 * far) - 0.28 * wag, 0.0), armL=(0.2, 0.2 + 0.6 * far * (1 - 0.7 * late)), mouth="laugh" if late > 0.5 else "o" if z > 0 else "smile", eyes=1.2 if z > 0 else 1.0, brow=1.0 * (z > 0), hop=sh, t=t + 1, arrow=False)
        zig(O["z2"], A.hand(0, (0, 0, -0.42)).translation, B.hand(1, (0, 0, -0.42)).translation, t, 0.09)
        put(O["z2"], None, None, 1.0 if zap else 0.0)
        return {"pts": {"m": (0, -0.3, 1.75)}, "z": z}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "porta":
        return ("TZZZT!", None, GOLD, INK) if row["z"] > 0 else ("SÓ QUERIA SAIR…", None)
    if w == "tapete":
        return (f"{round(row['v'] / 500) * 500:,.0f} VOLTS".replace(",", "."), "ACUMULADOS EM VOCÊ", GOLD if row["v"] > 34000 else CREAM, INK)
    if w == "dedo":
        return ("3.000 VOLTS: VOCÊ SENTE", None, CREAM, INK, 52) if row["z"] < 0 else ("UM RAIO DE BOLSO", None, GOLD, INK, 56)
    if w == "ar":
        return ("AR SECO × AR ÚMIDO", None, CREAM, INK, 56) if row["b"] < 2.4 else ("FRIO E SECO: MAIS CHOQUE", None, TEAL, CREAM, 50)
    return ("UM APERTO DE MÃO…", None) if row["z"] < 0 else ("QUEM JÁ DEU CHOQUE EM VOCÊ?", None, GOLD, INK, 46)


EP = dict(
    end=END, title=("POR QUE A MAÇANETA", "DÁ CHOQUE?"), counter=counter, fstop=3.2,
    shots=[(0, "porta", (-0.10, 0, 1.50), 5.2, -5, 8), (T_RUB, "porta", (-0.05, 0, 1.50), 4.8, 4, 8), (T_RUB, "tapete", (0, 0, 1.25), 4.9, -5, 9, "cut"), (T_FING, "tapete", (0, 0, 1.25), 4.6, 5, 9),
           (T_FING, "dedo", (0.16, 0, 1.62), 5.0, -5, 5, "cut"), (T_AIR, "dedo", (0.16, 0, 1.62), 4.7, 4, 5), (T_AIR, "ar", (0, 0, 1.45), 5.9, -4, 8, "cut"), (T_PAIR, "ar", (0, 0, 1.42), 5.6, 4, 8),
           (T_PAIR, "maos", (0, 0, 1.40), 5.2, -4, 7, "cut"), (T_CARD - 0.1, "maos", (0, 0, 1.38), 4.9, 4, 7), (T_CARD + 1.2, "maos", (0, 0, 0.85), 7.8, 4, 7)],
    caps=[(0.0, "VOCÊ SÓ QUERIA ABRIR A PORTA"), (T_WHY - 1.6, "A PORTA NEM TEM FIO!", RED, CREAM), (T_WHY, "ENTÃO DE ONDE VEM O CHOQUE?"), (T_RUB, "DE VOCÊ!", GOLD, INK), (T_RUB + 1.8, "ANDAR NO TAPETE TE CARREGA"), (T_FING, "A CARGA VAI ATÉ A PONTA DO DEDO"), (T_ZAP, "E PULA PRO METAL", GOLD, INK), (T_ZAP + 2.0, "ARDE, MAS É POUQUINHA ENERGIA"), (T_AIR, "NEM TODO DIA É IGUAL"), (T_DRY, "NO AR SECO, A CARGA FICA PRESA", RED, CREAM), (T_DRY + 3.0, "NO AR ÚMIDO, ELA ESCAPA", TEAL, CREAM), (T_PAIR, "E SE O METAL FOR UM AMIGO?"), (T_TOUCH + 0.2, "TZZZT!", GOLD, INK), (T_TOUCH + 1.9, "QUEM LEVA MAIS CHOQUE AÍ?")],
    tags=[(1.25, 3.0, "k", "AI!", RED, CREAM, 0, 44), (T_FING + 0.7, T_ZAP + 0.6, "f", "SEU DEDO", CREAM, INK, 0, 34), (T_FING + 1.0, T_AIR, "k", "MAÇANETA", GOLD, INK, 0, 34), (T_AIR + 0.6, T_PAIR, "a", "SECO", RED, CREAM, 0, 38), (T_AIR + 0.9, T_PAIR, "b", "ÚMIDO", TEAL, CREAM, 0, 38), (T_DRY + 2.4, T_PAIR, "c", "35.000 V", CREAM, INK, 0, 32), (T_DRY + 2.8, T_PAIR, "d", "1.500 V", CREAM, INK, 0, 32)],
    card=(T_CARD, [(GOLD, "O CHOQUE VEM DE VOCÊ", "andar no tapete junta carga"), (RED, "NO AR SECO É PIOR", "a carga não tem por onde escapar"), (TEAL, "ATÉ 35.000 VOLTS", "mas com pouquíssima energia")], "PRÓXIMO: COMO O CAMALEÃO MUDA DE COR?"),
    cues=[(0.1, "puff.wav", 0.2), (1.25, "clonk_big.wav", 0.45), (1.27, "squeak.wav", 0.45), (T_WHY, "ding.wav", 0.35), (T_RUB, "power-up.wav", 0.4), *[(T_RUB + 0.8 + 0.6 * i, "clink.wav", 0.25) for i in range(9)], (T_FING, "zip-up.wav", 0.3), (T_ZAP, "clonk_big.wav", 0.5), (T_ZAP + 0.05, "sparkle.wav", 0.45), (T_AIR + 0.2, "puff.wav", 0.3), (T_AIR + 0.5, "drip.wav", 0.4), (T_DRY, "power-up.wav", 0.35), (T_DRY + 3.0, "slide-down.wav", 0.3), (T_PAIR, "puff.wav", 0.25), (T_TOUCH, "clonk_big.wav", 0.45), (T_TOUCH + 0.03, "squeak.wav", 0.45), (T_TOUCH + 1.9, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

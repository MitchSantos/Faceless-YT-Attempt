"""CuboLab EP132: "Por que a banana é torta?" (it grows away from the ground). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_PLANT, T_HANG, T_UP, T_JUICE, T_GROW, T_FLIP, T_BUNCH, T_ASK, T_CARD = 3.6, 7.2, 10.2, 13.8, 17.4, 21.0, 25.0, 28.6, 32.6, 36.8
GRN, YEL = (0.48, 0.66, 0.22), (0.98, 0.80, 0.22)


def arc(L, k, n=16):
    """The middle line of a fruit of length L, starting at the origin along +x, bent up by k radians in all (in the x-z plane)."""
    P, a = [(0.0, 0.0, 0.0)], 0.0
    for i in range(n):
        a = k * (i + 0.5) / n
        x, _, z = P[-1]
        P.append((x + L / n * math.cos(a), 0.0, z + L / n * math.sin(a)))
    return P


TAP = [0.42, 0.55, 0.80, 0.93, 1.0, 1.03, 1.05, 1.05, 1.05, 1.04, 1.02, 0.99, 0.94, 0.84, 0.66, 0.42, 0.30]


def build(st):
    M = st.M
    O = {}
    ye, gr, br = mat("ban", YEL, 0.45), mat("bang", GRN, 0.5), mat("tip", (0.30, 0.22, 0.12), 0.8)
    # ---- a banana as big as you
    st.set("mesa", 5.8, 4.6, (0.60, 0.74, 0.70), (0.94, 0.62, 0.46))
    O["big"] = tube("bg", arc(2.3, 1.25), 0.27, ye, taper=TAP)
    O["bt"] = [ball("bt", (0, 0, 0), 0.10, br, 16), cyl("bs", (0, 0, 0), 0.085, 0.34, mat("stemy", (0.78, 0.70, 0.28), 0.6), 16)]
    O["you"] = Boneco(M, you=True, s=1.15)
    O["rul"] = join("ru", [box("r0", (0, 0, 0), (2.4, 0.05, 0.20), mat("rulr", (0.96, 0.93, 0.84), 0.5), 0.01), *[box("r1", (-1.1 + 0.2 * k, -0.028, 0.06 if k % 2 else 0.045), (0.02, 0.01, 0.07 if k % 2 else 0.10), M["dark"], 0.0) for k in range(12)]])
    # ---- the plant
    st.set("pe", 5.8, 4.8, (0.52, 0.64, 0.34), (0.62, 0.82, 0.84))
    st_ = mat("pst", (0.66, 0.72, 0.38), 0.7)
    lathe("tk", [(0.0, 0.0), (0.36, 0.0), (0.30, 0.5), (0.26, 2.2), (0.20, 3.6), (0.0, 3.6)], st_, (-1.25, 0.9, 0.03), 32)
    lf = [mat("bl%d" % i, c, 0.8) for i, c in enumerate(((0.34, 0.62, 0.28), (0.42, 0.70, 0.32)))]
    for i, (dx, dz, r) in enumerate(((2.4, 0.15, 0.2), (1.8, 0.7, -0.4), (-1.0, 0.6, 0.3), (0.9, 1.1, 0.5))):
        P = bez([(-1.25, 0.9, 3.5), (-1.25 + dx * 0.5, 0.9 + r * 0.5, 3.75 + dz), (-1.25 + dx, 0.9 + r, 3.45 + dz * 0.7)], 16)
        o = tube("lf", P, 0.34, lf[i % 2], taper=[0.10 + 0.95 * math.sin(PI * min(1, (k + 1) / 17)) ** 0.6 for k in range(17)])
        o.scale = (1, 1, 1)
    O["stalk"] = tube("sk", bez([(-1.2, 0.7, 3.45), (-0.75, 0.45, 3.70), (-0.05, 0.2, 3.35), (0.0, 0.1, 2.4), (0.0, 0.1, 1.15)], 40), 0.085, st_)
    # the flower that hangs below: a drop of red leaves
    fl = [mat("fw%d" % i, c, 0.6) for i, c in enumerate(((0.62, 0.20, 0.34), (0.74, 0.28, 0.40)))]
    O["flo"] = join("fo", [lathe("f0", [(0.0, -0.58), (0.10, -0.44), (0.21, -0.20), (0.22, 0.0), (0.12, 0.16), (0.0, 0.20)], fl[0], (0, 0, 0), 28)])
    O["pet"] = [blob("f1", (0, 0, 0), (0.15, 0.035, 0.27), fl[1], 20) for _ in range(6)]
    O["fin"] = []
    for r in range(3):
        for i in range(8):
            O["fin"].append((r, i, tube("fn", arc(0.62, 0.3), 0.075, gr, taper=TAP), ball("ft", (0, 0, 0), 0.030, br, 10)))
    O["arr"] = merge("ar", [box("a0", (0, 0, 0.0), (0.13, 0.08, 0.62), M["accent"], 0.02), prism("a1", [(-0.20, -0.28), (0.0, -0.62), (0.20, -0.28)], 0.08, M["accent"], (0, 0, 0), 0.01)])
    # ---- one fruit, cut open
    st.set("dentro", 5.8, 4.8, (0.86, 0.76, 0.52), (0.30, 0.46, 0.40))
    O["one"] = tube("on", arc(2.3, 0.0), 0.34, gr, taper=TAP)
    O["flesh"] = tube("fs", arc(2.1, 0.0), 0.27, mat("flsh", (0.99, 0.95, 0.78), 0.6), taper=TAP)
    O["wall"] = cyl("wa", (-1.42, 0, 1.55), 0.17, 1.9, st_, 24)
    O["neck"] = tube("nk", [(-1.4, 0, 1.55), (-1.1, 0, 1.55)], 0.13, gr)
    O["au"] = [ball("au", (0, 0, 0), 0.050, mat("aux", (0.98, 0.52, 0.20), 0.3, emit=(1.0, 0.4, 0.1), strength=0.8), 12) for _ in range(26)]
    O["down"] = merge("dw", [box("a0", (0, 0, 0.12), (0.12, 0.08, 0.46), mat("dwn", (0.92, 0.30, 0.24), 0.4), 0.02), prism("a1", [(-0.20, -0.08), (0.0, -0.40), (0.20, -0.08)], 0.08, mat("dwn", (0.92, 0.30, 0.24), 0.4), (0, 0, 0), 0.01)])
    # ---- the bunch, the way we buy it
    st.set("feira", 5.8, 4.6, (0.74, 0.52, 0.34), (0.40, 0.62, 0.66))
    box("cr", (0, 0.35, 0.30), (2.9, 1.3, 0.55), mat("crate", (0.80, 0.60, 0.38), 0.8), 0.04)
    for z in (0.18, 0.42):
        box("cs", (0, -0.32, z), (3.0, 0.05, 0.16), mat("crate2", (0.88, 0.68, 0.44), 0.8), 0.02)
    O["bun"] = []
    for i in range(6):
        O["bun"].append((tube("bu", arc(1.15, 1.15), 0.135, ye, taper=TAP), ball("bt", (0, 0, 0), 0.052, br, 12)))
    O["cap"] = blob("cp", (0, 0, 0), (0.30, 0.16, 0.13), mat("stemy", (0.78, 0.70, 0.28), 0.6), 20)
    O["y2"] = Boneco(M, you=True, s=1.05)
    O["mk"] = Boneco(M, shirt=4, skin=3, hair=1, s=1.05, cap=mat("mcap", (0.94, 0.92, 0.86), 0.7))
    return O


def lay(o, tip, L, k, m, s=1.0, bow=0.0):
    """Lay a fruit along the matrix m, bent by k; and its dark tip."""
    P = [m @ V(p) for p in arc(L, k)]
    retube(o, [tuple(p) for p in P])
    if tip:
        put(tip, tuple(P[-1]), None, 1.0)
    return P


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "mesa":
        y = 0
        k = 1.25 if t > 0.0 else 0
        if t < 3.2:                                               # you try to pull it straight … it snaps back
            u = (t - 0.9) / 1.2
            k = 1.25 - 1.05 * smooth(u) if t < 2.4 else 0.20 + 1.05 * min(1.0, (t - 2.4) / 0.10) + 0.45 * math.exp(-5 * (t - 2.5)) * S((t - 2.4) * 26) * (1 if t > 2.5 else 0)
        L = 2.3
        P0 = arc(L, k)
        mid = V(P0[8])
        m = T(V((0.05, 0, 1.62)) - V((mid.x, 0, mid.z * 0.7))) @ R(k * 0.5 - 0.0, 4, "Y")
        grip = [p for p in (m @ V(p) for p in P0) if 0.35 < abs(p.x + 0.10) < 0.60]
        m = T((0, 0, 0.66 - sum(p.z for p in grip) / len(grip))) @ m                          # it hangs in your hands
        P = lay(O["big"], O["bt"][0], L, k, m)
        d = (P[0] - P[1]).normalized()
        O["bt"][1].matrix_basis = T(P[0] + d * 0.12) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        put(O["rul"], (0.0, 0.62, 2.62), (0, 0, 0), pop(t, 0.2, 0.3))
        pull = smooth((t - 0.9) / 1.2) if t < 2.4 else 0.0
        O["you"].set((-0.10, -0.35, 0.03), 0.0, armL=(2.75, -0.45 - 0.35 * pull), armR=(2.75, -0.45 - 0.35 * pull), look=(0, 0.35), mouth="flat" if t < 2.4 else "o", brow=-0.8 * pull if t < 2.4 else 0.9, squash=1.0 if t < 2.4 else 0.94 + 0.06 * smooth((t - 2.4) / 0.3), t=t, arrow=True)
        return {"pts": {"b": (0.0, -0.4, 2.4)}, "g": t - T_GUESS}
    if w == "pe":
        a, h, u, fp = t - T_PLANT, t - T_HANG, t - T_UP, t - T_FLIP
        g = pop(h, 0.0, 0.5) if fp < 0 else 1.0
        bend = smooth((u - 0.2) / 2.4) if fp < 0 else 1.0
        put(O["flo"], (0.0, 0.1, 1.12 - 0.02 * S(t * 2)), (0.05 * S(t * 1.6), 0, 0), 1.0)
        for i, o in enumerate(O["pet"]):
            an = 2 * PI * i / 6 + 0.4
            op = 0.35 + 0.75 * smooth(h / 0.8)
            m = T((0.0, 0.1, 1.30 + 0.30 * (i // 3))) @ R(an, 4, "Z") @ R(op, 4, "X") @ T((0, -0.10, 0.0 - 0.20))
            o.matrix_basis = m if i < 3 or h > 0.2 else m
            o.matrix_basis = o.matrix_basis @ cena.Matrix.Scale(1.0 if i < 3 else max(1e-4, 1 - smooth(h / 0.8)), 4)
        for r, i, o, tp in O["fin"]:
            an = 2 * PI * i / 8 + 0.38 * r
            down = lerp(-1.15, -0.25, bend)                       # the fruit first points at the ground, then lifts its end
            m = T((0.0, 0.1, 1.72 + 0.42 * r)) @ R(an, 4, "Z") @ T((0.09, 0, 0)) @ R(-down, 4, "Y")
            sz = 0.62 * g * (1.0 + 0.10 * r)
            lay(o, tp, max(0.01, sz), 2.05 * bend, m)
            show([o, tp], g > 0.05)
            tp.scale = (g, g, g)
        put(O["arr"], (1.02, -0.2, 1.85 + 0.06 * S(t * 6)), (0, 0 if u < 0.3 and fp < 0 else PI, 0), (pop(h, 0.6, 0.3) * smooth(abs(u - 0.3) / 0.16)) if fp < 0 else 1.0)
        return {"pts": {"f": (0.0, -0.4, 0.36), "b": (-0.62, -0.5, 1.60), "c": (1.02, -0.4, 1.02 if (u < 0.3 and fp < 0) else 2.70)}, "a": a, "h": h, "u": u, "fp": fp}
    if w == "dentro":
        a, b = t - T_JUICE, t - T_GROW
        k = 1.35 * smooth((b - 0.4) / 2.6)
        m = T((-1.15, 0, 1.55))
        P = lay(O["one"], None, 2.3, k, m)
        tf = [0.05, 0.28, *TAP[2:14], 0.50, 0.24, 0.05]              # the cut face follows the skin exactly and closes smoothly at both ends
        out = [-0.03, 0.005, 0.03, *[0.045] * 11, 0.03, 0.0, -0.03]
        retube(O["flesh"], [tuple(p + V((0, -(0.34 * a_ - 0.27 * b_ + c_), 0))) for p, a_, b_, c_ in zip(P, TAP, tf, out)], tf)
        for i, o in enumerate(O["au"]):
            u = (i * 0.618) % 1
            j = 1 + u * 13.5
            q = P[int(j)].lerp(P[int(j) + 1], j % 1)
            d = (P[int(j) + 1] - P[int(j)]).normalized()
            nrm = V((-d.z, 0, d.x))
            side0 = 0.20 * S(i * 2.1 + t * 1.1)
            side = lerp(side0, -0.17 - 0.03 * (i % 3) + 0.02 * S(t * 3 + i), smooth((a - 0.9 - 0.03 * i) / 1.1))
            put(o, tuple(q + nrm * side + V((0, -0.39, 0))), None, pop(a, 0.2 + 0.02 * i, 0.2))
        put(O["down"], (0.98, -0.3, 0.62 + 0.05 * S(t * 6)), None, 1.0)
        return {"pts": {"l": (0.0, -0.6, 1.08) if b < 0.6 else (0.30, -0.6, 1.02), "g": (0.98, -0.5, 1.05), "u": tuple(P[8] + V((-0.1, -0.5, 0.52)))}, "a": a, "b": b}
    if w == "feira":
        a, y = t - T_BUNCH, t - T_ASK
        rock = 0.05 * S(t * 2.0)
        base = T((-0.62, 0.15, 0.98)) @ R(rock, 4, "Y")
        LB = 0.98
        fr = [T((0.10, (i - 2.5) * 0.17 * 0.45, 0.03 * (i % 2))) @ R((i - 2.5) * 0.12, 4, "Z") @ R(0.62 - 0.03 * i, 4, "Y") @ R(0.10 * (i - 2.5), 4, "X") for i in range(6)]
        low = min((base @ q @ V(p)).z - 0.135 * r_ for q in fr for p, r_ in zip(arc(LB, 1.15), TAP))
        base = T((0, 0, 0.580 - low)) @ base                      # it rocks on its belly, on the crate
        put(O["cap"], tuple(base @ V((-0.02, 0, 0.0))), None, 1.0)
        for i, (o, tp) in enumerate(O["bun"]):
            lay(o, tp, LB, 1.15, base @ fr[i])
        O["y2"].set((-0.98, -0.95, 0.03), 0.35, armL=(0.2, 0.1), armR=(1.5, 0.05) if y < 0 else (2.5, 0.2 + 0.2 * S(t * 8)), look=(0.3 if y < 0 else 0.0, 0.1), mouth="smile" if y < 0 else "laugh", t=t, arrow=True)
        O["mk"].set((0.86, 1.25, 0.03), -0.15, s=1.15, armL=(1.3, 0.1), armR=(0.3, 0.2), look=(-0.25, 0.0), mouth="smile", t=t)
        return {"pts": {"b": (0.05, -0.2, 1.62)}, "a": a, "y": y}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "mesa":
        return ("NEM TENTANDO!", None, CREAM, INK) if row["g"] < 0 else (["FALTA DE ESPAÇO?", "NASCEU ASSIM?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 58)
    if w == "pe":
        if row["fp"] >= 0:
            return ("TORTA PRA FUGIR DO CHÃO", None, GOLD, INK, 48)
        if row["h"] < 0:
            return ("A FLOR DA BANANEIRA", None, CREAM, INK, 54)
        return ("NASCE OLHANDO PRO CHÃO", None, RED, CREAM, 48) if row["u"] < 0.3 else ("E VIRA PRA CIMA!", None, TEAL, CREAM, 58)
    if w == "dentro":
        return ("O SUCO QUE FAZ CRESCER", "ELE DESCE PRO LADO DE BAIXO", CREAM, INK, 50) if row["b"] < 0 else ("EMBAIXO CRESCE MAIS", None, GOLD, INK, 54)
    return ("O CACHO DA FEIRA", None, CREAM, INK, 58) if row["y"] < 0 else ("QUAL LADO VOCÊ ABRE?", None, GOLD, INK, 52)


EP = dict(
    end=END, title=("POR QUE A BANANA", "É TORTA?"), counter=counter, fstop=3.3,
    shots=[(0, "mesa", (0.0, 0, 1.45), 4.7, -4, 6), (T_PLANT, "mesa", (0.0, 0, 1.50), 4.3, 4, 6), (T_PLANT, "pe", (0.0, 0, 1.75), 5.0, -5, 4, "cut"), (T_UP, "pe", (0.10, 0, 1.72), 4.4, 3, 4), (T_JUICE, "pe", (0.10, 0, 1.75), 4.2, -3, 4), (T_JUICE, "dentro", (-0.12, 0, 1.55), 4.7, -3, 5, "cut"), (T_GROW, "dentro", (-0.12, 0, 1.58), 4.6, 3, 5), (T_FLIP, "dentro", (-0.12, 0, 1.70), 4.6, 0, 5),
           (T_FLIP, "pe", (0.10, 0, 1.75), 4.4, 5, 4, "cut"), (T_BUNCH, "pe", (0.10, 0, 1.75), 4.1, -3, 4), (T_BUNCH, "feira", (0.0, 0, 1.15), 4.3, -4, 9, "cut"), (T_CARD - 0.1, "feira", (0.0, 0, 1.12), 4.1, 4, 9), (T_CARD + 1.2, "feira", (0, 0, 0.72), 7.2, 4, 9)],
    caps=[(0.0, "TENTA DESENTORTAR UMA BANANA"), (2.4, "ELA NÃO DEIXA!", GOLD, INK), (T_PLANT, "TUDO COMEÇA NESTA FLOR"), (T_PLANT + 1.6, "PENDURADA DE CABEÇA PRA BAIXO"), (T_HANG, "AS BANANINHAS NASCEM ALI"), (T_HANG + 1.8, "APONTANDO PRO CHÃO", RED, CREAM), (T_UP, "SÓ QUE ELAS NÃO QUEREM IR PRA LÁ"), (T_UP + 1.8, "ENTÃO COMEÇAM A SUBIR", GOLD, INK), (T_JUICE, "DENTRO TEM UM HORMÔNIO"), (T_JUICE + 1.6, "ELE SE JUNTA NO LADO DE BAIXO", RED, CREAM), (T_GROW, "ESSE LADO CRESCE MAIS"), (T_GROW + 1.6, "E EMPURRA A PONTA PRA CIMA", GOLD, INK), (T_FLIP, "A PLANTA SENTE ONDE É O CHÃO"), (T_FLIP + 1.8, "E CRESCE PRO LADO CONTRÁRIO", GOLD, INK), (T_BUNCH, "POR ISSO VEM CURVADA NO CACHO"), (T_BUNCH + 2.0, "É UMA FRUTA QUE MUDOU DE IDEIA"), (T_ASK, "E VOCÊ ABRE PELO CABINHO"), (T_ASK + 2.0, "OU PELA PONTINHA?", GOLD, INK)],
    tags=[(T_PLANT + 0.4, T_HANG, "f", "FLOR", CREAM, INK, 0, 36), (T_HANG + 0.8, T_UP, "c", "CHÃO", RED, CREAM, 0, 34), (T_UP + 0.5, T_JUICE, "c", "PRA CIMA", TEAL, CREAM, 0, 32), (T_JUICE + 1.6, T_FLIP, "l", "HORMÔNIO", RED, CREAM, 0, 32), (T_FLIP + 0.3, T_BUNCH, "c", "PRA CIMA", TEAL, CREAM, 0, 32)],
    card=(T_CARD, [(RED, "ELA NASCE APONTANDO PRO CHÃO", "na flor pendurada"), (GOLD, "O LADO DE BAIXO CRESCE MAIS", "o hormônio se junta ali"), (TEAL, "A PONTA VIRA PRA CIMA", "e a banana fica torta")], "PRÓXIMO: PRA QUE SERVE O FURINHO DO CADEADO?"),
    cues=[(0.1, "squeak.wav", 0.2), (0.9, "power-up.wav", 0.3), (2.4, "boing.wav", 0.55), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_PLANT, "zip-up.wav", 0.35), (T_HANG, "sparkle.wav", 0.35), (T_HANG + 1.8, "slide-down.wav", 0.3), (T_UP + 0.3, "zip-up.wav", 0.35), (T_UP + 1.8, "ding.wav", 0.3), *[(T_JUICE + 0.9 + 0.25 * i, "drip.wav", 0.22) for i in range(6)], (T_GROW + 0.4, "power-up.wav", 0.35), (T_FLIP, "boing.wav", 0.35), (T_FLIP + 1.8, "ding.wav", 0.35), (T_BUNCH, "clonk.wav", 0.35), (T_ASK, "boing.wav", 0.35), (T_ASK + 2.0, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

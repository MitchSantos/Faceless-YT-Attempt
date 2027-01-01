"""CuboLab EP105: "Por que o bueiro é redondo?" (the lid cannot fall in). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_VOTE, T_SQ, T_FALL, T_RND, T_TRY, T_ROLL, T_TURN, T_SHAPE, T_CARD = 3.4, 6.8, 10.6, 15.2, 17.4, 23.0, 27.0, 31.2, 36.8


def lid(name, m, m2, sq=False, r=0.62):
    """A heavy lid lying flat, its centre in the origin."""
    if sq:
        q = [box("l0", (0, 0, 0), (2 * r, 2 * r, 0.13), m, 0.03)]
        q += [box("l1", (x, y, 0.07), (0.26, 0.26, 0.03), m2, 0.012) for x in (-0.38, 0, 0.38) for y in (-0.38, 0, 0.38)]
    else:
        q = [lathe("l0", [(0.0, -0.065), (r - 0.02, -0.065), (r, -0.045), (r, 0.045), (r - 0.02, 0.065), (0.0, 0.065)], m, seg=72)]
        q += [ring("l1", (0, 0, 0.066), r * 0.86, 0.018, m2, seg=60)]
        q += [box("l2", (0.36 * r * k * math.cos(a), 0.36 * r * k * math.sin(a), 0.07), (0.17, 0.11, 0.03), m2, 0.012) for k, n in ((1, 6), (2, 12)) for a in [2 * PI * i / n + 0.26 * k for i in range(n)]]
        for o, (k, a) in zip(q[2:], [(k, 2 * PI * i / n + 0.26 * k) for k, n in ((1, 6), (2, 12)) for i in range(n)]):
            o.rotation_euler = (0, 0, a)
    return merge(name, q)


def street(M, sq, r):
    """A piece of street with a shaft in it, cut open in front so that the shaft shows. Street level is z 1.5."""
    a, s, c = mat("asph", (0.30, 0.31, 0.35), 0.85), mat("soil", (0.52, 0.34, 0.22), 0.9), mat("conc", (0.70, 0.70, 0.68), 0.8)
    for m, z0, z1 in ((s, 0.03, 1.36), (a, 1.36, 1.5)):
        x = 1.95
        box("g0", (-(x + r) / 2, 0.35, (z0 + z1) / 2), (x - r, 2.3, z1 - z0), m, 0.02)
        box("g1", ((x + r) / 2, 0.35, (z0 + z1) / 2), (x - r, 2.3, z1 - z0), m, 0.02)
        box("g2", (0, 0.35 + 1.15 - (1.5 - r) / 2, (z0 + z1) / 2), (2 * r, 1.5 - r, z1 - z0), m, 0.02)
    if sq:
        box("w0", (0, r - 0.03, 0.76), (2 * r, 0.06, 1.46), c, 0.0)
        for x in (-r + 0.03, r - 0.03):
            box("w1", (x, -0.10, 0.76), (0.06, 2 * r - 0.1, 1.46), c, 0.0)
    else:
        n = 40
        P = [(r * math.cos(PI * k / n), r * math.sin(PI * k / n)) for k in range(n + 1)]
        mesh("w0", [(x, y, z) for z in (0.03, 1.49) for x, y in P], [(k, k + 1, k + n + 2, k + n + 1) for k in range(n)], c)
        for sx in (-1, 1):                                      # the corners between the round shaft and the straight cut
            Q = [(x, y) for x, y in P if sx * x >= -1e-6]
            Q = Q if sx > 0 else Q[::-1]
            for m, z0, z1 in ((s, 0.03, 1.36), (a, 1.36, 1.5)):
                pts = Q + [(0.0, r), (sx * r, r)]
                k = len(Q)
                co = Q + [(sx * r, r)]
                m0 = len(co)
                o = mesh("w1", [(x, y, z) for z in (z0, z1) for x, y in co], [tuple(range(m0)), tuple(range(2 * m0 - 1, m0 - 1, -1))] + [(i, (i + 1) % m0, (i + 1) % m0 + m0, i + m0) for i in range(m0)], m, False)
    box("dash", (-1.25, 0.95, 1.503), (0.55, 0.12, 0.012), M["white"], 0.0)
    box("dash", (1.25, 0.95, 1.503), (0.55, 0.12, 0.012), M["white"], 0.0)


def build(st):
    M = st.M
    O = {}
    iron, i2 = mat("iron", (0.42, 0.44, 0.50), 0.4), mat("iron2", (0.56, 0.58, 0.64), 0.4)
    st.set("rua", 5.8, 4.6, (0.30, 0.31, 0.35), (0.94, 0.70, 0.40))
    O["l0"] = lid("lid0", iron, i2, False, 0.80)
    O["you"] = Boneco(M, you=True, s=1.45)
    ring("rm", (0, -0.35, 0.04), 0.84, 0.035, mat("conc", (0.70, 0.70, 0.68)), seg=64)
    box("ds", (-1.95, 0.9, 0.036), (0.8, 0.14, 0.012), M["white"], 0.0)
    box("ds", (1.95, 0.9, 0.036), (0.8, 0.14, 0.012), M["white"], 0.0)
    st.set("quadrado", 5.8, 4.6, (0.80, 0.70, 0.58), (0.80, 0.42, 0.36))
    street(M, True, 0.66)
    O["ls"] = lid("lids", iron, i2, True, 0.64)
    O["you1"] = Boneco(M, you=True, s=1.15)
    st.set("redondo", 5.8, 4.6, (0.80, 0.70, 0.58), (0.34, 0.58, 0.60))
    street(M, False, 0.60)
    O["lr"] = lid("lidr", iron, i2, False, 0.66)
    O["you2"] = Boneco(M, you=True, s=1.15)
    st.set("rola", 9.0, 4.6, (0.40, 0.42, 0.46), (0.46, 0.66, 0.82))
    O["l3"] = lid("lid3", iron, i2, False, 0.70)
    O["you3"] = Boneco(M, you=True, s=1.3)
    for x in (-3.2, -1.6, 0, 1.6, 3.2):
        box("ds", (x, 1.0, 0.036), (0.8, 0.14, 0.012), M["white"], 0.0)
    # ---- lids from above: any other shape?
    st.set("forma", 5.6, 4.6, (0.50, 0.58, 0.54), (0.40, 0.46, 0.62))
    tri = []
    c = [(0.0, 0.62), (-0.537, -0.31), (0.537, -0.31)]          # the fat triangle: as wide in every direction
    for k in range(3):
        a, b, o = c[k], c[(k + 1) % 3], c[(k + 2) % 3]
        a0, a1 = math.atan2(a[1] - o[1], a[0] - o[0]), math.atan2(b[1] - o[1], b[0] - o[0])
        d = (a1 - a0 + PI) % (2 * PI) - PI
        tri += [(o[0] + 1.074 * math.cos(a0 + d * i / 12), o[1] + 1.074 * math.sin(a0 + d * i / 12)) for i in range(12)]
    gm = [mat("f0", (0.95, 0.36, 0.28)), mat("f1", (0.98, 0.74, 0.22)), mat("f2", (0.22, 0.62, 0.62))]
    O["f"] = [prism("fq", [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)], 0.16, gm[0], bevel=0.03), prism("ft", tri, 0.16, gm[1], bevel=0.02), lathe("fc", [(0, -0.08), (0.52, -0.08), (0.54, -0.06), (0.54, 0.06), (0.52, 0.08), (0, 0.08)], gm[2], seg=64)]
    O["f"][2].rotation_euler = (PI / 2, 0, 0)
    O["f"][2].data.transform(R(PI / 2, 4, "X"))
    O["you4"] = Boneco(M, you=True, s=1.2)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "rua":
        lift = 0.10 * abs(S(t * 2.4)) if t < T_VOTE else 0.0
        put(O["l0"], (0, -0.35, 0.085), None)
        O["you"].set((0.0, -0.30, 0.15), 0.0, armL=(0.2, 0.5 + 0.3 * S(t * 4)), armR=(2.5, 0.3) if t > T_VOTE else (0.2, 0.5 + 0.3 * S(t * 4)), look=(0.0, -0.35 if t < 2.2 else 0.0), mouth="o" if t < T_VOTE else "smile", hop=0.16 * abs(S(t * 4.2)) * (t < 2.2), t=t)
        return {"pts": {}}
    if w == "quadrado":
        a, b = t - T_SQ, t - T_FALL
        # lies in place; lifted, turned on its edge along the diagonal; drops
        up, dg = smooth((a - 0.9) / 1.1), smooth((a - 2.0) / 1.2)
        u = max(0.0, b) / 0.8
        z = lerp(1.51, 2.62, up) - (min(1.0, u * u) * 1.92 if b > 0 else 0.0)
        O["ls"].matrix_basis = T((0, 0.0 if up < 1e-3 else 0.02, z)) @ R(-PI / 4 * dg * 1.0, 4, "Z") @ R(PI / 2 * up, 4, "X") @ R(0.0, 4, "Z")
        fell = b > 0.8
        O["you1"].set((1.08, 0.10, 1.5), -0.5, armL=(2.4, 0.5) if fell else (1.4, 0.1), armR=(2.4, 0.5) if fell else (1.4, 0.1), look=(-0.4, -0.35 if fell else 0.2), mouth="o", brow=1.0, eyes=1.2 if fell else 1.0, t=t, hop=0.10 * abs(S(9 * b)) * (0.8 < b < 1.6), arrow=False)
        return {"pts": {"s": (0, -0.8, 0.55), "d": (0, -0.8, 1.20)}, "a": a, "b": b}
    if w == "redondo":
        a, b = t - T_RND, t - T_TRY
        up = smooth((a - 0.6) / 1.0)
        # stood on its edge and pushed down, turned this way and that: it always catches
        q, i = (max(0.0, b) % 1.3) / 1.3, min(3, int(max(0.0, b) / 1.3))
        k = lerp((0.0, 0.8, -0.6, 1.3)[i], (0.8, -0.6, 1.3, 1.3)[i], smooth((q - 0.64) / 0.34))         # lifted, it is turned for the next try
        dn = S(PI * min(1.0, q * 1.6)) if 0 < b < 5.0 else 0.0
        flat = smooth((b - 5.0) / 0.5)
        zup = 2.45 - 0.66 * dn
        z = lerp(lerp(1.565, zup, up), 1.565, flat)
        ang = PI / 2 * up * (1 - flat)
        O["lr"].matrix_basis = T((0, 0.0, z)) @ R(k * (1 - flat), 4, "Z") @ R(ang, 4, "X")
        O["you2"].set((1.08, 0.10, 1.5), -0.5, armL=(1.5 + 0.3 * dn, 0.1), armR=(1.5 + 0.3 * dn, 0.1), look=(-0.4, 0.15), mouth="flat" if flat < 0.5 else "smile", brow=-0.5 if flat < 0.5 else 0.5, t=t, arrow=False)
        return {"pts": {"e": (0, -0.9, 1.10)}, "a": a, "b": b, "n": min(4, 1 + int(max(0.0, b) / 1.3))}
    if w == "rola":
        a = t - T_ROLL
        if t < T_TURN:
            x = lerp(-0.80, 0.95, min(1.0, a / 4.0))
            O["l3"].matrix_basis = T((x + 0.10, -0.2, 0.735)) @ R(x / 0.70, 4, "Y") @ R(PI / 2, 4, "X")
            O["you3"].set((x - 0.98, -0.2, 0.03), PI / 2, armL=(1.45, 0.0), armR=(1.45, 0.0), walk=x * 1.0, lean=0.12, mouth="smile", t=t, arrow=False)
        else:
            b = t - T_TURN
            O["l3"].matrix_basis = T((0.0, -0.35, 0.11)) @ R(1.7 * smooth(b / 1.2) + 1.9 * smooth((b - 1.5) / 1.2), 4, "Z")
            O["you3"].set((0.76, 0.66, 0.03), -0.45, armL=(0.3, 0.2), armR=(2.5, 0.2), look=(-0.3, -0.3), mouth="laugh" if b > 2.0 else "smile", t=t, arrow=False)
        return {"pts": {}, "turn": t >= T_TURN}
    if w == "forma":
        a = t - T_SHAPE
        for i, o in enumerate(O["f"]):
            s = pop(a, 0.2 + 0.35 * i, 0.35)
            put(o, ((-0.98, 0.0, 0.98)[i], -0.2, 1.95 + (0.05 * S(t * 2 + i))), (0, 0.9 * (t - T_SHAPE) * (0.7 if i < 2 else 1.0), 0), 0.72 * s)          # small enough to turn without touching its neighbour
        O["you4"].set((0.0, -0.1, 0.03), 0.0, armL=(2.0, 0.6), armR=(2.0, 0.6), look=(0.35 * S(t * 1.6), 0.30), mouth="smile", t=t, arrow=False)
        return {"pts": {"a": (-0.98, -0.5, 1.28), "b": (0.0, -0.5, 1.28), "c": (0.98, -0.5, 1.28)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "rua":
        return ("TODA RUA TEM UM", None) if t < T_VOTE else ("ESTILO? CUSTO? OU…", None, TEAL, CREAM)
    if w == "quadrado":
        return ("LADO 60 cm, DIAGONAL 85", None, CREAM, INK, 50) if row["b"] < 0.8 else ("CAIU NO BURACO!", None, RED, CREAM)
    if w == "redondo":
        if row["b"] < 0:
            return ("AGORA A REDONDA", None)
        return (f"TENTATIVA {row['n']}: NÃO PASSA", None, TEAL, CREAM, 52) if row["b"] < 5.0 else ("NUNCA CAI", None, GOLD, INK)
    if w == "rola":
        return ("VAI ROLANDO", None, GOLD, INK) if not row["turn"] else ("ENCAIXA DE QUALQUER JEITO", None, TEAL, CREAM, 50)
    return ("QUAIS NÃO CAEM?", None) if row["a"] < 2.6 else ("SÓ O QUADRADO CAI", None, GOLD, INK, 56)


EP = dict(
    end=END, title=("POR QUE O BUEIRO", "É REDONDO?"), counter=counter, fstop=3.4,
    shots=[(0, "rua", (0, 0, 1.00), 5.0, -6, 30), (T_SQ, "rua", (0, 0, 1.05), 4.5, 5, 24), (T_SQ, "quadrado", (0.18, 0, 1.75), 5.6, -5, 14, "cut"), (T_RND, "quadrado", (0.18, 0, 1.55), 5.3, 4, 12),
           (T_RND, "redondo", (0.18, 0, 1.75), 5.6, -5, 14, "cut"), (T_ROLL, "redondo", (0.18, 0, 1.65), 5.2, 5, 14), (T_ROLL, "rola", (-0.35, 0, 0.98), 5.6, -4, 9, "cut"), (T_TURN, "rola", (0.10, 0, 0.98), 5.4, 4, 9), (T_TURN, "rola", (0.15, 0, 0.75), 4.6, -4, 28, "cut"), (T_SHAPE, "rola", (0.15, 0, 0.75), 4.4, 4, 30),
           (T_SHAPE, "forma", (0, 0, 1.35), 5.8, -4, 5, "cut"), (T_CARD - 0.1, "forma", (0, 0, 1.30), 5.5, 4, 5), (T_CARD + 1.2, "forma", (0, 0, 0.75), 7.8, 4, 5)],
    caps=[(0.0, "VOCÊ PISA NELE TODO DIA"), (T_VOTE, "MAS POR QUE NÃO QUADRADO?"), (T_SQ, "UMA TAMPA QUADRADA…"), (T_SQ + 2.0, "VIRADA NA DIAGONAL"), (T_FALL, "CABE NO PRÓPRIO BURACO!", RED, CREAM), (T_FALL + 2.2, "E ALGUÉM PODE ESTAR LÁ EMBAIXO"), (T_RND, "E A TAMPA REDONDA?"), (T_TRY, "DE QUALQUER ÂNGULO…"), (T_TRY + 2.6, "ELA É LARGA DEMAIS PRA PASSAR", TEAL, CREAM), (T_ROLL, "TEM MAIS: ELA É PESADA"), (T_ROLL + 2.0, "ENTÃO É SÓ ROLAR", GOLD, INK), (T_TURN, "E NEM PRECISA ACERTAR O LADO"), (T_SHAPE, "SÓ O CÍRCULO FAZ ISSO?"), (T_SHAPE + 2.6, "ESSE TRIÂNGULO GORDO TAMBÉM!", GOLD, INK)],
    tags=[(T_FALL + 0.8, T_RND, "s", "TCHIBUM!", RED, CREAM, 0, 40), (T_SHAPE + 2.6, T_CARD, "a", "CAI", RED, CREAM, 0, 36), (T_SHAPE + 2.9, T_CARD, "b", "NÃO CAI", TEAL, CREAM, 0, 36), (T_SHAPE + 3.2, T_CARD, "c", "NÃO CAI", TEAL, CREAM, 0, 36)],
    card=(T_CARD, [(TEAL, "NÃO CAI NO BURACO", "de nenhum ângulo ela passa"), (GOLD, "ROLA FÁCIL", "uma pessoa consegue levar"), (RED, "NÃO TEM LADO CERTO", "encaixa de qualquer jeito")], "PRÓXIMO: POR QUE A MAÇANETA DÁ CHOQUE?"),
    cues=[(0.1, "clonk.wav", 0.4), (0.8, "clonk.wav", 0.35), (1.55, "clonk.wav", 0.35), (T_VOTE, "ding.wav", 0.35), (T_SQ + 0.9, "zip-up.wav", 0.35), (T_SQ + 2.0, "squeak.wav", 0.3), (T_FALL, "slide-down.wav", 0.45), (T_FALL + 0.8, "splash.wav", 0.5), (T_RND + 0.6, "zip-up.wav", 0.35), *[(T_TRY + 0.35 + 1.3 * i, "clonk_big.wav", 0.42) for i in range(4)], (T_TRY + 5.4, "clonk.wav", 0.5), (T_ROLL, "power-up.wav", 0.25), (T_ROLL + 2.0, "ding.wav", 0.35), (T_TURN + 0.1, "squeak.wav", 0.3), (T_TURN + 1.6, "squeak.wav", 0.3), (T_TURN + 2.8, "clonk.wav", 0.45), *[(T_SHAPE + 0.2 + 0.35 * i, "boing.wav", 0.3) for i in range(3)], (T_SHAPE + 2.6, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

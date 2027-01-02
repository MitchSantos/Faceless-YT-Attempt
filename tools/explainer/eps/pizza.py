"""CuboLab EP143: "Por que a pizza é redonda e a caixa quadrada?" (one single sheet). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_FOLD, T_ROUND, T_STACK, T_CORNER, T_SAUCE, T_ASK, T_CARD = 4.4, 7.8, 13.0, 18.6, 24.2, 28.2, 32.4, 36.8
W = 1.46                                                       # the box, side to side


def slab(name, pts, z0, z1, m):
    """A flat piece with this outline (x, y), from z0 up to z1."""
    n = len(pts)
    return mesh(name, [(x, y, z) for z in (z0, z1) for x, y in pts], [tuple(range(n))[::-1], tuple(range(n, 2 * n)), *[(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]], m, smooth_shade=False)


def pizza(name, r=0.62, k=8):
    """k slices, each its own object, point in the middle."""
    cr, ch, to, pe, gr, ol = mat("crust", (0.86, 0.58, 0.30), 0.8), mat("cheese", (0.99, 0.80, 0.36), 0.5), mat("tom", (0.86, 0.26, 0.16), 0.6), mat("pepp", (0.78, 0.22, 0.18), 0.55), mat("basil", (0.28, 0.56, 0.26), 0.7), mat("olive", (0.20, 0.22, 0.20), 0.5)
    O = []
    for i in range(k):
        a0, a1 = 2 * PI * i / k + 0.012, 2 * PI * (i + 1) / k - 0.012
        A = [lerp(a0, a1, j / 8) for j in range(9)]
        arc = lambda q: [(q * math.cos(a), q * math.sin(a)) for a in A]    # noqa: E731
        am = (a0 + a1) / 2
        c = lambda q, d: (q * r * math.cos(am + d), q * r * math.sin(am + d))    # noqa: E731
        q = [slab("p0", [(0.01 * math.cos(am), 0.01 * math.sin(am)), *arc(r * 0.97)], 0.0, 0.040, cr), slab("p1", [(0.012 * math.cos(am), 0.012 * math.sin(am)), *arc(r * 0.88)], 0.038, 0.050, to), slab("p2", [(0.02 * math.cos(am), 0.02 * math.sin(am)), *arc(r * 0.84)], 0.048, 0.066, ch)]
        q.append(tube("p3", [(r * 0.945 * math.cos(a), r * 0.945 * math.sin(a), 0.050) for a in A], 0.052, cr))
        for d, e in ((0.62, 0.12 if i % 2 else -0.14), (0.36, -0.05)):
            x, y = c(d, e)
            q.append(cyl("p4", (x, y, 0.071), 0.070, 0.016, pe, 22))
        x, y = c(0.66, -0.20 if i % 2 else 0.20)
        q.append(blob("p5", (x, y, 0.072), (0.050, 0.028, 0.010), gr, 12))
        x, y = c(0.50, 0.22 if i % 2 else -0.24)
        q.append(ring("p6", (x, y, 0.074), 0.022, 0.018, ol, (0, 0, 0), 16))
        O.append(join(name, q))
    return O


class Box:
    """A pizza box folded from ONE sheet; .set(place, walls 0..1, lid 0..1)."""

    def __init__(self, n="", h=0.19):
        self.h = h
        o, i = mat("card", (0.80, 0.60, 0.40), 0.9), mat("card2", (0.90, 0.76, 0.58), 0.9)
        d = 0.020
        self.root = empty("bx" + n)
        w = W
        def pane(par, c, s, m=o):    # noqa: E306
            p = box("pn", c, s, m, 0.006)
            p.parent = par
            return p
        pane(self.root, (0, 0, 0), (w, w, d), i)
        self.e = {}
        for k, loc, c, s in (("f", (0, -w / 2, 0), (0, -h / 2, 0), (w - 0.01, h, d)), ("l", (-w / 2, 0, 0), (-h / 2, 0, 0), (h, w - 0.01, d)), ("r", (w / 2, 0, 0), (h / 2, 0, 0), (h, w - 0.01, d)), ("b", (0, w / 2, 0), (0, h / 2, 0), (w - 0.01, h, d))):
            self.e[k] = empty("eb" + k, loc, self.root)
            pane(self.e[k], c, s)
        self.e["t"] = empty("ebt", (0, h, 0), self.e["b"])
        pane(self.e["t"], (0, w / 2, 0), (w + 0.02, w, d))
        self.e["tf"] = empty("ebtf", (0, w, 0), self.e["t"])
        pane(self.e["tf"], (0, h * 0.42, 0), (w, h * 0.84, d))
        r = mat("stamp", (0.86, 0.26, 0.20), 0.7)
        s = cyl("st", (0, w / 2, -d / 2 - 0.004), 0.34, 0.006, r, 40)
        s.parent = self.e["t"]
        for a in range(4):
            q = box("s2", (0, w / 2, -d / 2 - 0.008 - 0.0008 * a), (0.64, 0.018, 0.005), i, 0.0, PI * a / 4 + 0.2)
            q.parent = self.e["t"]

    def set(self, M, walls=1.0, lid=1.0):
        self.root.matrix_basis = M
        a = PI / 2 * walls
        self.e["f"].rotation_euler = (-a, 0, 0)
        self.e["l"].rotation_euler = (0, a, 0)
        self.e["r"].rotation_euler = (0, -a, 0)
        self.e["b"].rotation_euler = (a, 0, 0)
        self.e["t"].rotation_euler = (PI / 2 * lid, 0, 0)
        self.e["tf"].rotation_euler = (PI / 2 * min(1.0, lid * 1.0), 0, 0)
        return self


def build(st):
    M = st.M
    O = {}
    # ---- the pizza in its box, from above
    st.set("mesa", 5.8, 4.8, (0.66, 0.30, 0.28), (0.94, 0.80, 0.56))
    for i in range(9):
        for j in range(8):
            if (i + j) % 2:
                box("ck", (-2.4 + 0.6 * i, -1.9 + 0.6 * j, 0.004), (0.6, 0.6, 0.008), mat("chk", (0.96, 0.92, 0.84), 0.9), 0.0)
    O["b"], O["p"] = Box("a"), pizza("pz")
    O["you"] = Boneco(M, you=True, s=1.05)
    # ---- one sheet, four folds
    st.set("dobra", 5.8, 5.2, (0.30, 0.52, 0.56), (0.94, 0.76, 0.50))
    O["b2"] = Box("b")
    # ---- the round one
    st.set("redonda", 5.8, 5.2, (0.30, 0.52, 0.56), (0.94, 0.76, 0.50))
    o, i_ = mat("card", (0.80, 0.60, 0.40), 0.9), mat("card2", (0.90, 0.76, 0.58), 0.9)
    O["d1"], O["d2"] = cyl("d1", (0, 0, 0), 0.73, 0.022, i_, 64), cyl("d2", (0, 0, 0), 0.76, 0.022, o, 64)
    hoop = lambda n, r, h, m: lathe(n, [(r, 0), (r + 0.02, 0), (r + 0.02, h), (r, h), (r, 0)], m, seg=72)    # noqa: E731
    O["h1"], O["h2"] = hoop("h1", 0.72, 0.18, o), hoop("h2", 0.745, 0.11, o)
    O["s1"] = [box("s1", (0, 0, 0), (0.20, 0.018, 0.17), o, 0.004) for _ in range(23)]
    O["tab"] = [box("tb", (0, 0, 0), (0.12, 0.10, 0.010), mat("glue", (0.98, 0.84, 0.40), 0.4), 0.01) for _ in range(10)]
    # ---- the pile
    st.set("pilha", 6.2, 4.8, (0.74, 0.66, 0.54), (0.32, 0.46, 0.54))
    O["fl"] = [slab("fl", [(-0.62, -0.62), (0.62, -0.62), (0.62, 0.62), (-0.62, 0.62)], 0, 0.020, mat("cardf%d" % (i % 2), (0.84 - 0.06 * (i % 2), 0.64 - 0.06 * (i % 2), 0.44 - 0.05 * (i % 2)), 0.9)) for i in range(16)]
    O["sq"] = [join("sq", [box("q0", (0, 0, 0.095), (1.10, 1.10, 0.19), mat("cardf%d" % (i % 2), (0.84 - 0.06 * (i % 2), 0.64 - 0.06 * (i % 2), 0.44 - 0.05 * (i % 2)), 0.9), 0.015), box("q1", (0, -0.553, 0.095), (0.34, 0.008, 0.10), mat("stamp", (0.86, 0.26, 0.20), 0.7), 0.0)]) for i in range(7)]
    O["ro"] = join("ro", [cyl("r0", (0, 0, 0), 0.52, 0.19, o, 60, (PI / 2, 0, 0)), cyl("r1", (0, -0.098, 0), 0.22, 0.008, mat("stamp", (0.86, 0.26, 0.20), 0.7), 40, (PI / 2, 0, 0)), box("r2", (0, -0.104, 0), (0.42, 0.006, 0.03), i_, 0.0)])
    O["cara"] = Boneco(M, shirt=1, skin=3, hair=2, s=0.95, cap=mat("stamp", (0.86, 0.26, 0.20), 0.7))
    # ---- the four corners
    st.set("canto", 5.8, 4.8, (0.66, 0.30, 0.28), (0.94, 0.80, 0.56))
    O["b3"], O["p3"] = Box("c"), pizza("pw")
    O["co"] = [slab("co", [(0, 0), (0.30, 0), (0.17, 0.05), (0.09, 0.09), (0.05, 0.17), (0, 0.30)], 0.0, 0.012, mat("hot", (0.16, 0.80, 0.62), 0.4, emit=(0.1, 0.7, 0.5), strength=0.4)) for _ in range(4)]
    O["cup"] = join("cup", [lathe("c0", [(0.0, 0.0), (0.085, 0.0), (0.110, 0.13), (0.100, 0.13), (0.078, 0.015), (0.0, 0.015)], M["white"], seg=36), cyl("c1", (0, 0, 0.095), 0.092, 0.02, mat("dip", (0.98, 0.90, 0.62), 0.4), 32)])
    sk = M["skin"][1]
    O["hand"] = join("hand", [box("hp", (0, 0.24, 0.05), (0.26, 0.30, 0.12), sk, 0.05), *[tube("hf", bez([(-0.09 + 0.06 * k, 0.12, 0.05), (-0.09 + 0.06 * k, 0.0, 0.04), (-0.085 + 0.057 * k, -0.10, -0.005)], 8), 0.030, sk) for k in range(4)], tube("ht", bez([(0.10, 0.26, 0.07), (0.15, 0.12, 0.13), (0.10, -0.01, 0.13)], 8), 0.034, sk), box("hs", (0, 0.62, 0.07), (0.30, 0.52, 0.20), M["accent"], 0.07)])
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "mesa":
        y = t - T_ASK
        lid = 1.0 - 1.18 * smooth((t - 0.15) / 0.8) if y < 0 else -0.18
        bx = -0.32                                                 # box to the left, so that he stays in view beside the open lid
        O["b"].set(T((bx, -0.55, 0.03)), 1.0, max(-0.18, lid))
        k = smooth((t - 2.5) / 0.6) if y < 0 else 0.5 + 0.5 * S((y - 0.8) * 2.6)
        if y < 0 and t > T_GUESS:
            k = 1.0
        for i, o in enumerate(O["p"]):
            a = 2 * PI * (i + 0.5) / 8
            if i == 5:                                                 # the slice that comes out towards us
                up, out = smooth(k / 0.5), smooth((k - 0.35) / 0.65)       # first up, then out over the wall
                o.matrix_basis = T((bx + 0.36 * out * C(a), -0.55 + 0.36 * out * S(a), 0.045 + 0.42 * up)) @ R(0.38 * out, 4, V((-S(a), C(a), 0)))
            else:
                put(o, (bx, -0.55, 0.045), None, 1.0)
        O["you"].set((0.84, 0.10, 0.03), -0.45, armL=(0.5 + 0.9 * smooth((t - 2.5) / 0.4), 0.3), armR=(0.5 + 0.9 * smooth((t - 2.5) / 0.4), 0.3), mouth="laugh" if t < T_GUESS or y > 0 else "flat", look=(-0.15, -0.30), tilt=0.06 * S(t * 2.6), brow=0.5, t=t, arrow=True)
        return {"pts": {"s": (-0.62, -1.5, 0.66), "p": (0.58, -0.2, 0.42), "b": (0.86, 0.10, 0.50)}, "g": t - T_GUESS, "y": y}
    if w == "dobra":
        a = t - T_FOLD
        f, l = smooth((a - 1.0) / 1.0), smooth((a - 2.3) / 1.0)
        O["b2"].set(T((0, -0.62 + 0.42 * l, 0.06)) @ R(0.12 * S(a * 0.8), 4, "Z"), f, l * 1.0)
        return {"pts": {"x": (0.0, -1.7, 0.2)}, "a": a}
    if w == "redonda":
        a = t - T_ROUND
        k = [smooth((a - 1.2 - 0.62 * i) / 0.5) for i in range(4)]
        put(O["d1"], (-0.0, -0.35, 0.06), None, pop(a, 0.0, 0.3))
        put(O["h1"], (0.0, -0.35, lerp(1.5, 0.07, k[0])), None, 1.0 if a > 0.9 else 0.0)
        put(O["d2"], (0.0, -0.35, lerp(2.4, 0.255, k[2])), None, pop(a, 0.45, 0.3))
        put(O["h2"], (0.0, -0.35, lerp(1.95, 0.150, k[1])), None, pop(a, 0.65, 0.3))
        for i, o in enumerate(O["s1"]):                               # the strip, still straight, bends into a hoop
            q = smooth((a - 0.35) / 0.6)
            an = 2 * PI * (i / 23)
            A = V((-1.2 + 2.4 * i / 22, -0.9, 1.5 + 0.08)) + V((0, 0, 0))
            B = V((0.73 * S(an - PI), -0.35 - 0.73 * C(an - PI), 1.5 + 0.08))
            put(o, tuple(A.lerp(B, q)), (0, 0, (an - PI) * q), pop(a, 0.2, 0.2) if a <= 0.95 else 0.0)
        for i, o in enumerate(O["tab"]):
            an = 2 * PI * i / 10
            put(o, (0.70 * S(an), -0.35 - 0.70 * C(an), 0.076), (0, 0, an), pop(a, 0.35 + 0.05 * i, 0.2) * (1 - k[0]))
        return {"pts": {"a": (0.80, -0.5, lerp(2.40, 0.255, k[2])), "b": (0.80, -0.5, lerp(1.98, 0.18, k[1])), "c": (0.80, -0.5, lerp(1.50, 0.07, k[0])), "d": (0.80, -0.9, 0.22)}, "a": a, "n": 1 + (a > 0.35) + (a > 0.45) + (a > 0.65), "k": k[2]}
    if w == "pilha":
        a = t - T_STACK
        for i, o in enumerate(O["fl"]):
            put(o, (0.62, 0.15, 0.03 + 0.024 * i + 1.6 * (1 - smooth((a - 0.1 - 0.05 * i) / 0.25))), (0, 0, 0.05 * S(i * 2.3)), 1.0 if a > 0.1 + 0.05 * i else 0.0)
        for i, o in enumerate(O["sq"]):
            u = a - 2.0 - 0.14 * i
            put(o, (-0.66, 0.10, 0.03 + 0.198 * i + 1.4 * (1 - smooth(u / 0.25))), (0, 0, 0.06 * S(i * 1.9)), 1.0 if u > 0 else 0.0)
        u = a - 3.6
        x = lerp(-2.3, 2.6, max(0.0, min(1.0, u / 2.0)))
        O["ro"].matrix_basis = T((x, -0.92, 0.55 + 0.03 * abs(S(x * 5)))) @ R(x / 0.52, 4, "Y")
        show(O["ro"], u > 0)
        xc = max(-2.6, x - 0.95)
        O["cara"].set((xc, -0.80, 0.03), PI / 2, walk=xc / 0.95 if u > 0 else 0.0, armL=(1.7, 0.1), armR=(1.7, 0.1), mouth="o", brow=0.9, t=t, arrow=False) if u > 0 else O["cara"].hide()
        return {"pts": {"f": (0.62, -0.7, 0.62), "q": (-0.66, -0.7, 1.72)}, "a": a}
    if w == "canto":
        a, s = t - T_CORNER, t - T_SAUCE
        O["b3"].set(T((0, -0.35, 0.03)), 1.0, -0.12)
        g = smooth((a - 1.8) / 0.6) * (1 - smooth((s - 0.0) / 0.5))
        up, lift = smooth((a - 2.5) / 0.4), smooth((a - 2.75) / 0.55)
        an = 2 * PI * (6 + 0.5) / 8 + 0.0
        for i, o in enumerate(O["p3"]):
            if i == 6:
                k = lift
                o.matrix_basis = T((0.30 * k * C(an), -0.35 + 0.30 * k * S(an), 0.045 + 0.40 * up)) @ R(0.28 * k, 4, V((-S(an), C(an), 0)))
            else:
                put(o, (0, -0.35, 0.045), None, 1.0)
        for i, o in enumerate(O["co"]):
            sx, sy = ((1, 1), (-1, 1), (-1, -1), (1, -1))[i]
            rz = (PI, -PI / 2, 0, PI / 2)[i]
            put(o, (sx * (W / 2 - 0.03), -0.35 + sy * (W / 2 - 0.03), 0.045), (0, 0, rz), pop(a, 0.25 + 0.16 * i, 0.25) * (1 + 0.06 * S(t * 6)))
        d = V((C(an), S(an), 0))
        tip = V((0.30 * lift * C(an), -0.35 + 0.30 * lift * S(an), 0.045 + 0.40 * up - 0.12 * lift)) + d * (0.60 + 0.55 * (1 - g)) + V((0, 0, 0.07 + 0.5 * (1 - g)))
        O["hand"].matrix_basis = T(tip) @ R(math.atan2(d.y, d.x) - PI / 2, 4, "Z")
        show(O["hand"], g > 0.02)
        c = smooth((s - 0.4) / 0.5)
        put(O["cup"], (-(W / 2 - 0.15), -0.35 - (W / 2 - 0.15), 0.05 + 1.2 * (1 - c)), None, 1.12 if s > 0.4 else 0.0)
        return {"pts": {"c": (-0.62, -1.5, 0.55), "h": (0.62, -1.15, 0.70)}, "a": a, "s": s}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "mesa":
        if row["y"] > 0:
            return ("COME OU DEIXA?", None, GOLD, INK, 60)
        if row["g"] > 0:
            return (["PRA CONFUNDIR?", "ERRARAM A CAIXA?"][min(1, int(row["g"] / 1.7))], None, CREAM, INK, 60)
        return ("REDONDA", None, CREAM, INK) if t < 1.3 else ("CAIXA QUADRADA", None, GOLD, INK, 60) if t < 2.6 else ("FATIA TRIÂNGULO!", None, RED, CREAM, 58)
    if w == "dobra":
        return ("1 FOLHA", None, CREAM, INK) if row["a"] < 3.3 else ("PRONTA!", None, TEAL, CREAM)
    if w == "redonda":
        return (f"{row['n']} PEÇA{'S' if row['n'] > 1 else ''}", "E AINDA PRECISA COLAR" if row["n"] > 3 else None, RED, CREAM)
    if w == "pilha":
        return ("ANTES: TUDO PLANO", None, CREAM, INK, 56) if row["a"] < 2.0 else ("EMPILHA RETINHO", None, TEAL, CREAM, 58) if row["a"] < 3.7 else ("A REDONDA FOGE!", None, RED, CREAM, 60)
    return ("4 CANTOS LIVRES", None, TEAL, CREAM, 60) if row["s"] < 0 else ("CANTO DO MOLHO", None, GOLD, INK, 60)


EP = dict(
    end=END, title=("POR QUE A PIZZA É REDONDA", "E A CAIXA QUADRADA?"), counter=counter, fstop=3.6,
    shots=[(0, "mesa", (0.04, -0.35, 0.70), 4.5, -4, 32), (T_GUESS, "mesa", (0.04, -0.35, 0.72), 4.3, 2, 34), (T_FOLD, "mesa", (0.04, -0.30, 0.75), 4.4, -4, 32), (T_FOLD, "dobra", (0, 0.05, 0.55), 4.9, -8, 40, "cut"), (T_FOLD + 2.4, "dobra", (0, 0.0, 0.60), 4.5, 0, 34), (T_ROUND, "dobra", (0, -0.1, 0.60), 3.9, 8, 28), (T_ROUND, "redonda", (0.05, -0.3, 1.22), 4.5, -6, 18, "cut"), (T_STACK, "redonda", (0.05, -0.3, 0.98), 4.0, 6, 20),
           (T_STACK, "pilha", (0, 0, 1.08), 5.0, -4, 12, "cut"), (T_CORNER, "pilha", (0, 0, 1.06), 4.9, 4, 11), (T_CORNER, "canto", (0, -0.40, 0.42), 3.5, -4, 44, "cut"), (T_SAUCE, "canto", (0, -0.42, 0.40), 3.3, 3, 42), (T_ASK, "canto", (-0.05, -0.45, 0.42), 3.1, -3, 40), (T_ASK, "mesa", (0.04, -0.35, 0.70), 4.5, 3, 32, "cut"), (T_CARD - 0.1, "mesa", (0.04, -0.35, 0.72), 4.4, -3, 31), (T_CARD + 1.2, "mesa", (0, -0.2, 0.30), 6.6, -3, 28)],
    caps=[(0.0, "A PIZZA É REDONDA"), (1.3, "A CAIXA É QUADRADA"), (2.6, "E A FATIA É UM TRIÂNGULO", GOLD, INK), (T_GUESS, "QUEM INVENTOU ISSO?"), (T_FOLD, "PEGA UMA FOLHA DE PAPELÃO"), (T_FOLD + 1.6, "DOBRA OS LADOS, FECHA A TAMPA"), (T_FOLD + 3.4, "UMA FOLHA SÓ, E PRONTO", GOLD, INK), (T_ROUND, "AGORA TENTA UMA REDONDA"), (T_ROUND + 1.6, "PRECISA DE VÁRIAS PEÇAS", RED, CREAM), (T_ROUND + 3.8, "MAIS TRABALHO, MAIS CARA", GOLD, INK), (T_STACK, "NA PIZZARIA, ELAS FICAM PLANAS"), (T_STACK + 2.0, "CHEIAS, EMPILHAM SEM CAIR"), (T_STACK + 3.7, "A REDONDA SAI ROLANDO", RED, CREAM), (T_CORNER, "E SOBRAM QUATRO CANTOS"), (T_CORNER + 2.0, "ESPAÇO PRA SUA MÃO ENTRAR", GOLD, INK), (T_SAUCE, "E PRO POTINHO DE MOLHO"), (T_SAUCE + 2.0, "CANTO TAMBÉM TEM TRABALHO", GOLD, INK), (T_ASK, "AGORA A PERGUNTA SÉRIA:"), (T_ASK + 1.8, "A BORDA, VOCÊ COME OU DEIXA?", GOLD, INK)],
    tags=[(T_ROUND + 0.7, T_ROUND + 2.6, "a", "TAMPA", CREAM, INK, 0, 32), (T_ROUND + 0.8, T_ROUND + 2.1, "b", "ARO", CREAM, INK, 0, 32), (T_ROUND + 0.6, T_ROUND + 1.5, "c", "OUTRO ARO", CREAM, INK, 0, 32), (T_ROUND + 0.6, T_ROUND + 2.6, "d", "FUNDO", CREAM, INK, 0, 32), (T_STACK + 0.9, T_STACK + 3.7, "f", "16 CAIXAS!", GOLD, INK, 0, 32), (T_SAUCE + 0.9, T_ASK, "c", "MOLHO", GOLD, INK, 0, 34)],
    card=(T_CARD, [(RED, "UMA FOLHA SÓ", "a quadrada é só dobrar"), (GOLD, "EMPILHA FÁCIL", "plana antes, firme depois"), (TEAL, "CANTO ÚTIL", "cabe a mão e cabe o molho")], "PRÓXIMO: POR QUE O PRATO DO MICRO-ONDAS GIRA?"),
    cues=[(0.2, "squeak.wav", 0.3), (1.3, "ding.wav", 0.35), (2.6, "boing.wav", 0.4), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.7, "clonk.wav", 0.25), (T_FOLD, "puff.wav", 0.35), (T_FOLD + 1.0, "zip-up.wav", 0.35), (T_FOLD + 2.3, "zip-up.wav", 0.35), (T_FOLD + 3.3, "clonk.wav", 0.4), (T_FOLD + 3.4, "sparkle.wav", 0.35), (T_ROUND, "puff.wav", 0.3), (T_ROUND + 0.35, "clink.wav", 0.3), (T_ROUND + 0.65, "clink.wav", 0.3), (T_ROUND + 1.6, "clonk.wav", 0.3), (T_ROUND + 2.2, "clonk.wav", 0.3), (T_ROUND + 2.9, "clonk.wav", 0.35), (T_STACK + 0.2, "slide-down.wav", 0.3), *[(T_STACK + 2.2 + 0.14 * i, "clonk.wav", 0.22) for i in range(7)], (T_STACK + 3.7, "boing.wav", 0.4), (T_STACK + 4.2, "crowd_walk.wav", 0.15), (T_CORNER + 0.3, "ding.wav", 0.35), (T_CORNER + 2.0, "squeak.wav", 0.3), (T_SAUCE + 0.8, "clonk.wav", 0.35), (T_ASK, "ding.wav", 0.3), (T_ASK + 1.8, "boing.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

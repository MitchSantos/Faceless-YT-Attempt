"""CuboLab EP76: "Quanto voa a abelha por 1 pote de mel?". Facts and sources: docs/explainer/SLATE3.md."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401
from nascer import globe  # noqa: E402

END = 41.5
T_FLOR, T_TERRA, T_COL, T_FIM, T_CARD = 6.4, 14.4, 23.0, 31.2, 36.6
LAPS = 2.2


class Bee:
    """A clay bee, about 1.1 long, that looks along +X."""

    def __init__(self, M, seed=0):
        self.seed = seed
        ye, dk = mat("beey", (0.98, 0.72, 0.16)), mat("beed", (0.13, 0.09, 0.07))
        fz, wg = mat("beef", (0.88, 0.60, 0.22), 0.9), glass("beew", (0.90, 0.96, 1.0), 0.45)
        self.root = empty("bee")

        def add(o, p=None):
            o.parent = p or self.root
            return o
        z = [0.0, 0.10, 0.22, 0.34, 0.46, 0.58, 0.66]           # stripes along the belly
        rad = lambda q: 0.235 * math.sqrt(max(0.0, 1 - ((q - 0.28) / 0.385) ** 2))    # noqa: E731
        for k in range(6):
            n = 7
            pr = [(max(0.001, rad(lerp(z[k], z[k + 1], i / (n - 1)))), lerp(z[k], z[k + 1], i / (n - 1))) for i in range(n)]
            o = add(lathe("bel", pr, dk if k % 2 else ye, seg=36))
            o.rotation_euler, o.location = (0, -PI / 2, 0), (0.12, 0, 0)
        o = add(lathe("sting", [(0.035, 0), (0.001, 0.12)], dk, seg=12))
        o.rotation_euler, o.location = (0, -PI / 2, 0), (-0.50, 0, 0)
        add(ball("tho", (0.24, 0, 0.02), 0.215, fz, 28))
        self.head = empty("bh", (0.50, 0, 0.05), self.root)
        add(ball("hd", (0, 0, 0), 0.185, dk, 28), self.head)
        self.eye = []
        for s in (-1, 1):
            e = empty("ey", (0.085, s * 0.125, 0.045), self.head)
            add(ball("ew", (0, 0, 0), 0.088, M["white"], 20), e)
            add(ball("ep", (0.045, s * 0.050, 0.0), 0.046, dk, 14), e)
            self.eye.append(e)
            add(tube("an", bez([(0.06, s * 0.07, 0.15), (0.13, s * 0.09, 0.32), (0.27, s * 0.12, 0.34)], 10), 0.016, dk), self.head)
            add(ball("at", (0.27, s * 0.12, 0.34), 0.032, dk, 10), self.head)
            for k in range(3):
                add(tube("lg", bez([(0.30 - 0.12 * k, s * 0.12, -0.12), (0.30 - 0.14 * k, s * 0.21, -0.18), (0.26 - 0.15 * k, s * 0.19, -0.33)], 8), 0.018, dk))
            add(ball("po", (-0.02, s * 0.20, -0.29), 0.070, mat("pollen", (0.98, 0.56, 0.14), 0.9), 14))
        self.wing = []
        for s in (-1, 1):
            for x, a, l in ((0.26, 0.35, 0.36), (0.14, -0.25, 0.27)):
                w = empty("wg", (x, s * 0.10, 0.20), self.root)
                o = add(blob("wi", (0, 0, 0), (0.135 * l / 0.36, l, 0.014), wg, 24), w)
                o.matrix_basis = R(s * a, 4, "Z") @ T((0, s * l * 0.95, 0))
                self.wing.append((w, s))

    def set(self, loc, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, t=0.0, flap=1.0, eyes=1.0, nod=0.0):
        if s <= 1e-3:
            show(self.root, False)
            return self
        show(self.root, True)
        self.root.matrix_basis = T(loc) @ R(yaw, 4, "Z") @ R(pitch, 4, "Y") @ R(roll, 4, "X") @ cena.Matrix.Scale(s, 4)
        self.head.rotation_euler = (0, nod, 0)
        q = 0.75 + 0.55 * math.sin(t * 57 + self.seed) if flap else -0.10
        for w, sd in self.wing:
            w.rotation_euler = (sd * q, 0, 0)
        for e in self.eye:
            e.scale = (1, 1, max(0.10, eyes))
        return self


def jar(M, s=1.0, label=True):
    """A jar of honey: 1.25 wide, 1.75 high with the lid."""
    p = [lathe("hon", [(0, 0.06), (0.52, 0.06), (0.56, 0.12), (0.56, 1.20), (0, 1.20)], mat("honey", (0.93, 0.52, 0.08), 0.18), seg=48),
         lathe("gl", [(0, 0), (0.56, 0), (0.62, 0.08), (0.62, 1.22), (0.50, 1.40), (0.50, 1.52)], glass("jarg", (0.96, 0.97, 0.98), 0.20), seg=48),
         lathe("lid", [(0, 1.76), (0.53, 1.76), (0.56, 1.72), (0.56, 1.52), (0.50, 1.50)], mat("lid", (0.82, 0.24, 0.20)), seg=48)]
    if label:
        p += [lathe("lab", [(0.626, 0.38), (0.632, 0.40), (0.632, 0.96), (0.626, 0.98)], mat("label", (0.97, 0.92, 0.80)), seg=64), text("MEL", (0, -0.645, 0.67), 0.40, mat("mel", (0.36, 0.20, 0.08)))]
    j = join("jar", p)
    j.scale = (s, s, s)
    return j


def spoon(M, s=1.0):
    st = mat("steel", (0.78, 0.79, 0.80), 0.25)
    pr = [(math.sin(q) * 0.5, -math.cos(q) * 0.26) for q in [0.001 + (PI / 2 - 0.001) * k / 14 for k in range(15)]]
    b = lathe("sb", pr + [(r * 0.90 if r > 0.01 else 0.001, z + 0.028) for r, z in reversed(pr)], st, seg=56)
    b.scale = (1.30, 0.85, 1)
    h = tube("sh", bez([(0.60, 0, -0.01), (0.95, 0, 0.06), (1.5, 0, 0.30), (2.5, 0, 0.42)], 20), 0.050, st, taper=[1.2 - 0.5 * math.sin(PI * k / 20) + 0.3 * (k / 20) for k in range(21)])
    return join("spoon", [b, h])


def build(st):
    M = st.M
    O = {}
    # ---- the jar
    st.set("pote", 5.8, 4.4, (0.86, 0.76, 0.60), (0.32, 0.52, 0.58))
    jar(M, 1.25).location = (-0.62, 0.1, 0.03)
    O["b1"] = Bee(M)
    O["you"] = Boneco(M, you=True, s=1.5)
    O["sp1"] = spoon(M)
    O["dr1"] = blob("dr", (0, 0, 0), (0.50, 0.33, 0.20), mat("honey", (0.93, 0.52, 0.08), 0.18), 28)
    # ---- flowers without end
    st.set("campo", 8.6, 4.6, (0.42, 0.58, 0.28), (0.52, 0.72, 0.86))
    O["fl"] = []
    cols = [(0.90, 0.38, 0.48), (0.96, 0.94, 0.90), (0.62, 0.44, 0.82), (0.96, 0.60, 0.24)]
    gr = mat("stem", (0.30, 0.50, 0.20))
    for k, c in enumerate(cols):
        pt = mat(f"petal{k}", c)
        p = [tube("fs", [(0, 0, 0), (0.03, 0, 0.55), (0, 0, 1.02)], 0.035, gr), blob("fc", (0, 0, 1.08), (0.15, 0.15, 0.07), mat("fcen", (0.95, 0.74, 0.20), 0.9), 20)]
        for i in range(8):
            a = 2 * PI * i / 8
            q = blob("fp", (0, 0, 0), (0.19, 0.115, 0.035), pt, 18)
            q.matrix_basis = T((0.27 * math.cos(a), 0.27 * math.sin(a), 1.06)) @ R(a, 4, "Z") @ R(-0.22, 4, "Y")
            p.append(q)
        for s in (-1, 1):
            q = blob("lf", (0, 0, 0), (0.20, 0.075, 0.02), gr, 14)
            q.matrix_basis = T((s * 0.17, 0, 0.42)) @ R(-s * 0.5, 4, "Y")
            p.append(q)
        f = merge(f"flower{k}", p)
        O["fl"] += [(f, k)] + [(copy(f), k + 4 * j) for j in range(1, 5)]
    O["fl"].sort(key=lambda q: q[1])
    O["b2"] = Bee(M)
    O["pals"] = [Bee(M, 3 + i) for i in range(4)]
    # ---- round the Earth
    st.set("terra", 6.0, 5.0, (0.40, 0.42, 0.58), (0.14, 0.24, 0.42), light=0.9)
    O["earth"] = globe("bearth", M, 1.12)
    tr = mat("btrail", (1.0, 0.76, 0.22), emit=(1.0, 0.62, 0.12), strength=1.1, clay=0)
    O["dots"] = [ball("bd", (0, 0, 0), 0.030, tr, 10) for _ in range(150)]
    O["b3"] = Bee(M)
    # ---- a teaspoon
    st.set("colher", 6.0, 4.6, (0.86, 0.76, 0.60), (0.56, 0.42, 0.24))
    O["sp2"] = spoon(M)
    O["sp2"].matrix_basis = T((-0.22, -0.2, 0.92)) @ cena.Matrix.Scale(1.25, 4)
    for x in (-0.22, 1.75):
        box("rest", (x, -0.2, 0.31 if x < 0 else 0.68), (0.42 if x < 0 else 0.30, 0.6, 0.56 if x < 0 else 1.30), M["shelf"], 0.05)
    O["fill"] = blob("fill", (-0.22, -0.2, 0.93), (0.56, 0.36, 0.20), mat("honey", (0.93, 0.52, 0.08), 0.18), 36)
    O["b12"] = [Bee(M, i * 1.7) for i in range(12)]
    O["d12"] = [blob("dd", (0, 0, 0), (0.075, 0.075, 0.095), mat("honey", (0.93, 0.52, 0.08), 0.18), 16) for _ in range(12)]
    # ---- the end
    st.set("fim", 5.8, 4.4, (0.86, 0.76, 0.60), (0.20, 0.42, 0.47))
    jar(M, 0.95).location = (-0.95, 0.35, 0.03)
    O["you5"] = Boneco(M, you=True, s=1.75)
    O["sp5"] = spoon(M)
    O["dr5"] = blob("dr", (0, 0, 0), (0.50, 0.33, 0.20), mat("honey", (0.93, 0.52, 0.08), 0.18), 28)
    O["b5"] = [Bee(M, i * 2.1) for i in range(3)]
    return O


def in_hand(o, honey, hand, s, tip, full=1.0):
    """The spoon in a hand: its bowl at `tip` from the hand, in the picture plane."""
    d = V(tip)
    an = math.atan2(-d.z, -d.x)                                 # the handle points from the bowl to the hand
    k = d.length / 2.3
    F = T(V(hand) + d) @ R(-an, 4, "Y") @ cena.Matrix.Scale(k * s, 4)
    o.matrix_basis = F
    honey.matrix_basis = F @ T((0, 0, 0.02)) @ cena.Matrix.Scale(max(0.001, full), 4)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "pote":
        land = smooth(t / 1.5)
        flop = smooth((t - 1.6) / 0.35)
        p = V((lerp(0.55, -0.62, land), -0.25, lerp(3.15, 2.62, land) + 0.55 * S(PI * land) * 0.4 + (1 - land) * 0.10 * S(t * 9)))
        O["b1"].set(p + V((0, 0, -0.10 * flop + 0.012 * S(t * 9) * flop)), yaw=PI * 0.0 + PI + 0.55, roll=0.12 * S(t * 7) * (1 - flop), pitch=0.05, s=0.92, t=t, flap=1 - flop > 0.5, eyes=lerp(0.75, 0.22 + 0.08 * S(t * 5), flop), nod=0.45 * flop)
        dip = smooth((t - 2.6) / 0.5) * (1 - smooth((t - 5.0) / 0.5))
        O["you"].set((1.02, -0.45, 0.03), -0.35 - 0.2 * dip, armL=(0.2, 0.1), armR=(0.2, 0.1), look=(-0.25, 0.30 * land), mouth="smile" if t < 1.8 else "o", brow=0.9 * (t > 1.8), t=t, arrow=True)
        show(O["sp1"], False), show(O["dr1"], False)
        return {"pts": {"z": (0.42, -0.4, 2.95)}, "a": t}
    if w == "campo":
        a = t - T_FLOR
        u = max(0.0, a - 0.2)
        x = 1.3 * u + 0.20 * u ** 2.2                           # how far we have flown: quicker and quicker
        sp, n = 0.98, len(O["fl"])
        for i, (o, k) in enumerate(O["fl"]):
            q = (i * sp - x + 0.45 * n * sp) % (n * sp) - 0.45 * n * sp
            row = i % 2
            put(o, (q, (0.55 if row else -0.45), 0.03), (0, 0.05 * S(t * 2 + i), i * 0.6), (1.18 if row else 1.0))
        ph = (x / (2 * sp)) % 1.0                               # down onto every front flower
        dn = 0.5 + 0.5 * C(2 * PI * ph)
        O["b2"].set((-0.1, -0.52, lerp(2.15, 1.62, dn ** 3) + 0.02 * S(t * 8)), yaw=-0.30, pitch=0.18 * dn, s=1.05, t=t, eyes=1.0)
        for i, b in enumerate(O["pals"]):
            e = smooth((a - 2.6 - 0.35 * i) / 0.7)
            b.set((lerp(-4.2, (-1.15, 1.10, -0.75, 0.85)[i], e) + 0.12 * S(t * 1.3 + i), 0.55 + 0.25 * (i % 2), (2.55, 2.75, 3.25, 3.40)[i] + 0.10 * S(t * 2.2 + 2 * i)), yaw=-0.2, s=0.60 if e > 0 else 0.0, t=t)
        return {"pts": {}, "n": 2_000_000 * smooth((a - 0.3) / 6.2) ** 1.7, "a": a}
    if w == "terra":
        a = t - T_TERRA
        c = V((0, 0, 2.05))
        put(O["earth"], c, (0.35, 0.15, 1.0 + 0.06 * a))
        f = smooth((a - 0.4) / 5.6)
        F = T(c) @ R(0.30, 4, "X") @ R(-0.22, 4, "Y")

        def at(q, r=1.34):
            an = -PI * 0.75 + 2 * PI * LAPS * q
            la = lerp(0.42, -0.42, q)
            return F @ V((r * C(an) * C(la), r * S(an) * C(la), r * S(la)))
        for i, o in enumerate(O["dots"]):
            q = i / 149
            put(o, at(q), s=1.0 if q < f - 0.012 else 0.0)
        p, p2 = at(f), at(f + 0.004)
        d = (p2 - p).normalized()
        O["b3"].set(at(f, 1.44) + V((0, 0, 0.02 * S(t * 9))), yaw=math.atan2(d.y, d.x), pitch=-math.asin(d.z), s=0.52, t=t, eyes=1.0 if f < 0.98 else 0.45)
        return {"pts": {}, "km": 88000 * f, "laps": LAPS * f, "a": a}
    if w == "colher":
        a = t - T_COL
        n = 0
        for i, (b, d) in enumerate(zip(O["b12"], O["d12"])):
            t0 = 1.0 + 0.30 * i if i else 0.9
            t0 = 1.0 if i == 0 else 3.0 + 0.27 * (i - 1)
            e = smooth((a - (0.0 if i == 0 else 2.3 + 0.10 * i)) / 0.6)
            r, k = i // 6, i % 6
            hx = 0.0 if i == 0 else 0.0
            q = [2, 3, 1, 4, 0, 5][k]
            x, z = -1.38 + 0.53 * q + 0.14 * r, 2.35 + 0.66 * r + 0.16 * (q % 2)
            if i == 0:
                x, z = lerp(-0.22, x, smooth((a - 2.3) / 0.6)), lerp(2.25, z, smooth((a - 2.3) / 0.6))
            hx = lerp(-3.4 if q < 3 else 3.4, x, e) if i else lerp(-3.0, x, max(e, 0.0001))
            sz = lerp(1.15, 0.37, smooth((a - 2.3) / 0.6)) if i == 0 else 0.37
            gave = a > t0
            n += a > t0 + 0.35
            b.set((hx, -0.30, z + 0.04 * S(t * 3 + i * 1.9)), yaw=-0.45 if i % 2 == 0 else PI + 0.45, pitch=0.0, s=sz if (e > 0 or i == 0) else 0.0, t=t, eyes=0.35 if gave else 1.0, nod=0.35 * gave)
            fz = (a - t0) / 0.38
            zz = lerp(z - 0.42 * sz, 1.02, fz * fz) if fz > 0 else 0
            put(d, (lerp(x, -0.22 + 0.25 * S(i * 2.0), min(1, max(0, fz)) * (0.0 if i == 0 else 1.0)), -0.26, zz), s=(1.0 if i else 1.2) if 0 < fz < 1 else 0.0)
        f = (n / 12) ** 0.45 if n else 0.0
        O["fill"].scale = (max(0.001, f), max(0.001, f), max(0.001, lerp(0.25, 0.75, f) if n else 0))
        O["fill"].location = (-0.22, -0.2, lerp(0.70, 0.88, f))
        return {"pts": {"s": (0.72, -0.9, 0.62)}, "n": n, "a": a}
    if w == "fim":
        a = t - T_FIM
        up = smooth((a - 2.7) / 0.5)
        b = O["you5"].set((0.42, -0.35, 0.03), -0.12, armL=(0.15, 0.10), armR=(1.15 + 0.55 * up, 0.05), look=(0.18, -0.12 if a < 2.7 else 0.0), mouth="flat" if a < 1.2 else "o" if a < 2.7 else "smile", brow=0.8 if a > 1.0 else 0.0, t=t, arrow=a > 2.6)
        h = V(b.hand(1).translation)
        in_hand(O["sp5"], O["dr5"], h + V((0, -0.08, 0.02)), 1.0, (-0.88, -0.12, 0.10))
        for i, q in enumerate(O["b5"]):
            q.set(((-0.95, -1.00, 1.10)[i] + (0.0 if i == 0 else 0.10 * S(t * 1.2 + i)), (0.25, -0.2, 0.1)[i], (1.92, 2.75, 3.05)[i] + (0 if i == 0 else 0.10 * S(t * 2 + i))), yaw=(-0.5, -0.4, PI + 0.4)[i], s=(0.72, 0.50, 0.50)[i], t=t, flap=i > 0, eyes=0.9 if i else 0.55, nod=0.2 * (i == 0))
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "pote":
        return ("1 POTE = 450 G", None, GOLD, INK)
    if w == "campo":
        n = row["n"]
        return (f"{n:,.0f}".replace(",", ".") if n < 1.99e6 else "2 MILHÕES", "FLORES VISITADAS", CREAM if n < 1.99e6 else RED, INK if n < 1.99e6 else CREAM, 76)
    if w == "terra":
        k = row["km"]
        return (f"{round(k, -2):,.0f} KM".replace(",", "."), f"{row['laps']:.1f}".replace(".", ",") + " VOLTAS NA TERRA", CREAM if k < 87900 else RED, INK if k < 87900 else CREAM, 76)
    if w == "colher":
        return ("1 ABELHA", "A VIDA INTEIRA DELA", CREAM, INK) if row["n"] < 2 else (f"{row['n']} ABELHAS", "= 1 COLHERZINHA DE CHÁ" if row["n"] == 12 else "A VIDA INTEIRA DE CADA UMA", GOLD if row["n"] == 12 else CREAM, INK)
    return ("1 COLHERZINHA = 12 VIDAS", None, GOLD, INK)


EP = dict(
    end=END, title=("QUANTO VOA A ABELHA", "POR 1 POTE DE MEL?"), counter=counter, fstop=3.2,
    shots=[(0, "pote", (0.05, 0, 1.65), 5.9, -5, 6), (T_FLOR, "pote", (0.0, 0, 1.75), 5.3, 4, 6), (T_FLOR, "campo", (0, 0, 1.75), 6.0, -6, 9, "cut"), (T_TERRA, "campo", (0, 0, 1.80), 6.6, 5, 9),
           (T_TERRA, "terra", (0, 0, 2.05), 6.9, -5, 5, "cut"), (T_COL, "terra", (0, 0, 2.05), 6.5, 5, 5), (T_COL, "colher", (0, 0, 1.75), 5.9, -4, 9, "cut"), (T_COL + 2.3, "colher", (0, 0, 1.80), 6.1, -2, 8), (T_FIM, "colher", (0, 0, 1.80), 6.3, 4, 8),
           (T_FIM, "fim", (0, 0, 1.55), 5.8, -4, 6, "cut"), (T_CARD - 0.1, "fim", (0, 0, 1.55), 5.6, 3, 6), (T_CARD + 1.2, "fim", (0, 0, 0.85), 8.4, 0, 6)],
    caps=[(0.0, "OLHA QUEM TROUXE O MEL…"), (1.8, "…E OLHA O ESTADO DELA", GOLD, INK), (4.0, "QUANTO ELAS VOARAM POR ISSO?"), (T_FLOR, "ELAS VÃO DE FLOR EM FLOR"), (T_FLOR + 2.8, "TODAS JUNTAS, SEM PARAR", GOLD, INK), (T_FLOR + 5.6, "ISSO PRA UM POTE SÓ!", RED, CREAM),
          (T_TERRA, "AGORA SOMA TODOS OS VOOS"), (T_TERRA + 3.4, "UMA VOLTA NA TERRA… DUAS…", GOLD, INK), (T_TERRA + 6.0, "CERCA DE 88.000 KM!", RED, CREAM), (T_COL, "E UMA ABELHA SOZINHA?"), (T_COL + 2.4, "FAZ 1/12 DE COLHERZINHA", GOLD, INK), (T_COL + 6.0, "NA VIDA TODA", RED, CREAM), (T_FIM, "ESSA AQUI LEVOU 12 VIDAS"), (T_FIM + 2.7, "VAI LAMBER ATÉ O FIM?", GOLD, INK)],
    tags=[(1.9, T_FLOR, "z", "UFA…", CREAM, INK, 0, 38)],
    card=(T_CARD, [(RED, "2 MILHÕES DE FLORES", "pra fazer cerca de 450 g de mel"), (GOLD, "88.000 KM DE VOO", "mais de 2 voltas na Terra, somando todas"), (TEAL, "12 ABELHAS POR COLHERZINHA", "é o trabalho da vida delas")], "PRÓXIMO: ESTALAR OS DEDOS FAZ MAL?"),
    cues=[(0.0, "zip-up.wav", 0.35), (1.65, "slide-down.wav", 0.45), (T_FLOR, "sparkle.wav", 0.4), *[(T_FLOR + 0.7 + 0.8 * i, "clink.wav", 0.28) for i in range(6)], (T_FLOR + 6.5, "ding.wav", 0.55), (T_TERRA + 0.4, "zip-up.wav", 0.45), (T_TERRA + 3.4, "ding.wav", 0.4), (T_TERRA + 6.0, "ding.wav", 0.6),
          (T_COL + 1.35, "drip.wav", 0.6), *[(T_COL + 3.38 + 0.27 * i, "drip.wav", 0.5) for i in range(11)], (T_COL + 6.5, "ding.wav", 0.55), (T_FIM, "puff.wav", 0.35), (T_FIM + 2.7, "boing.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

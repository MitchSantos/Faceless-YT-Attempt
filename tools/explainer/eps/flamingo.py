"""CuboLab EP80: "O flamingo nasce cinza?". Facts and sources: docs/explainer/SLATE3.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 41.5
T_COMO, T_COR, T_SEM, T_FIM, T_CARD = 6.6, 14.2, 23.6, 30.6, 36.6
GREY, PINK, WHITE = (0.60, 0.59, 0.58), (0.97, 0.42, 0.46), (0.94, 0.90, 0.88)


class Flamingo:
    """A clay flamingo, about 2.6 tall at s 1, that looks along -X (or +X with flip). chick=True: short neck and legs."""
    n = 0

    def __init__(self, M, chick=False):
        Flamingo.n += 1
        k = Flamingo.n
        self.chick = chick
        self.m = [tint(f"fl{k}{i}", 0.0, True) for i in range(5)]    # legs, belly, body, neck, head
        self.part = [[] for _ in range(5)]
        dk, bk = M["dark"], mat("beakw", (0.95, 0.90, 0.82))
        self.root = empty("fla")
        self.top = empty("flt", parent=self.root)               # everything above the legs

        def add(o, i=None, p=None):
            o.parent = p or self.top
            if i is not None:
                self.part[i].append(o)
            return o
        L = 0.50 if chick else 1.10
        self.L = L
        r = 0.030 if chick else 0.034
        for s in (-1, 1):
            e = empty("leg", (0.06 * s, 0.09 * s, L), self.root)
            add(tube("l1", [(0, 0, 0), (0.02, 0, -L * 0.5), (0, 0, -L + 0.02)], r, self.m[0]), 0, e)
            add(ball("kn", (0.02, 0, -L * 0.5), r * 1.7, self.m[0], 14), 0, e)
            add(prism("ft", [(0.03, 0), (-0.17, 0), (-0.15, 0.035), (0.0, 0.05)], 0.13, self.m[0], (0, 0, -L), 0.01), 0, e)
            if s > 0:
                self.lift = e
        z = L + (0.20 if chick else 0.24)
        b = 0.30 if chick else 0.42
        add(blob("be", (0.02, 0, z - 0.02), (b * 0.98, b * 0.66, b * 0.60), self.m[1], 36), 1)
        add(blob("bo", (0.05, 0, z + 0.05), (b * 1.04, b * 0.70, b * 0.60), self.m[2], 36), 2)
        for s in (-1, 1):
            q = add(blob("wi", (0.12, s * b * 0.62, z + 0.07), (b * 0.80, 0.07, b * 0.42), self.m[2], 28), 2)
            q.rotation_euler = (0, 0.18, 0)
        q = add(blob("ta", (b * 1.05, 0, z + 0.10), (b * 0.34, 0.10, 0.075), self.m[2], 18), 2)
        q.rotation_euler = (0, 0.30, 0)
        self.z, self.b = z, b
        self.nr = 0.075 if chick else 0.070
        self.nk = add(tube("nk", self.neck((0, 0)), self.nr, self.m[3], res=8), 3)
        self.head = empty("flh", parent=self.top)
        h = 0.155 if chick else 0.150
        add(blob("hd", (0, 0, 0), (h * 1.15, h * 0.92, h), self.m[4], 28), 4, self.head)
        bl = 0.75 if chick else 1.0
        add(tube("bk", bez([(-h * 0.9, 0, 0.0), (-h * 0.9 - 0.15 * bl, 0, 0.0), (-h * 0.9 - 0.17 * bl, 0, -0.13 * bl)], 12), 0.062, bk, taper=[1.0 - 0.35 * k / 12 for k in range(13)], res=8), None, self.head)
        add(ball("bt", (-h * 0.9 - 0.165 * bl, 0, -0.145 * bl), 0.052, dk, 16), None, self.head)
        self.eye = [add(ball("ey", (-h * 0.42, s * h * 0.76, 0.045), 0.036 if not chick else 0.044, dk, 16), None, self.head) for s in (-1, 1)]
        for s in (-1, 1):
            add(ball("eg", (-h * 0.42 - 0.014, s * h * (0.76 + 0.20), 0.062), 0.012, M["white"], 8), None, self.head)
        self.col = [GREY] * 5

    def neck(self, dip):
        """dip = (0..1 head down to the water, 0..1 look up)."""
        z, b = self.z, self.b
        if self.chick:
            self.hp = (-b * 1.12 - 0.05 * dip[0], 0, z + 0.36 - 0.34 * dip[0])
            return bez([(-b * 0.62, 0, z + 0.02), (-b * 1.25, 0, z + 0.05), (-b * 0.92, 0, z + 0.30 - 0.3 * dip[0]), self.hp], 18)
        d = dip[0]
        up, dn = (-b * 1.10, 0, z + 1.12), (-b * 2.05, 0, 0.42)
        self.hp = tuple(lerp(p, q, d) for p, q in zip(up, dn))
        a1 = tuple(lerp(p, q, d) for p, q in zip((-b * 2.15, 0, z + 0.02), (-b * 1.7, 0, z + 0.55)))
        a2 = tuple(lerp(p, q, d) for p, q in zip((-b * 0.10, 0, z + 0.80), (-b * 2.25, 0, z + 0.30)))
        return bez([(-b * 0.74, 0, z + 0.04), a1, a2, self.hp], 26)

    def set(self, loc, yaw=0.0, s=1.0, dip=0.0, lift=0.0, bob=0.0, nod=0.0, flip=False, t=0.0):
        self.root.matrix_basis = T(loc) @ R(yaw + (PI if flip else 0), 4, "Z") @ cena.Matrix.Scale(max(s, 1e-4), 4)
        self.top.location = (0, 0, bob)
        retube(self.nk, self.neck((dip, 0)))
        self.head.location = self.hp
        self.head.rotation_euler = (0, -0.95 * dip + nod if not self.chick else -0.5 * dip + nod, 0)
        self.lift.rotation_euler = (0, -0.9 * lift, 0)
        bl = 0.12 if (t * 0.37 + self.z) % 1.0 < 0.035 else 1.0
        for e in self.eye:
            e.scale = (1, 1, bl)
        return self

    def paint(self, cols):
        """One colour, or five: legs, belly, body, neck, head."""
        if not isinstance(cols[0], (tuple, list)):
            cols = [cols] * 5
        for os_, c in zip(self.part, cols):
            for o in os_:
                o.color = (*c, 1)
        return self


def mix(a, b, k):
    return tuple(lerp(p, q, min(1.0, max(0.0, k))) for p, q in zip(a, b))


def rise(a, b, k):
    """The colour climbs from the feet to the head: k 0..1."""
    return [mix(a, b, k * 2.2 - 0.30 * i) for i in range(5)]


def shrimp(M, name="shr"):
    c = mat("shrm", (0.98, 0.46, 0.30))
    p = [tube("s", [(0.11 * math.cos(q), 0, 0.11 * math.sin(q)) for q in [-0.5 + 3.6 * k / 14 for k in range(15)]], 0.050, c, taper=[1.15 - 0.70 * k / 14 for k in range(15)], res=6), blob("sf", (0.11 * math.cos(3.2), 0, 0.11 * math.sin(3.2) + 0.01), (0.06, 0.05, 0.02), c, 12)]
    p += [ball("se", (0.115, -0.040, -0.035), 0.015, M["dark"], 8), tube("sa", bez([(0.10, 0, -0.06), (0.20, 0, -0.09), (0.26, 0, 0.0)], 8), 0.008, c)]
    for k in range(3):
        a = 0.6 + 0.6 * k
        p.append(tube("sl", [(0.075 * math.cos(a), 0, 0.075 * math.sin(a)), (0.02 * math.cos(a), 0, 0.02 * math.sin(a) - 0.01)], 0.008, c))
    return merge(name, p)


def lagoon(st, name, wall=(0.92, 0.72, 0.56)):
    st.set(name, 6.2, 5.0, (0.86, 0.76, 0.60), wall)
    blob("wat", (0, 0.2, 0.02), (2.75, 2.2, 0.10), mat("lag", (0.36, 0.66, 0.72), 0.22), 64)
    rr = random.Random(len(name))
    for i in range(12):
        x = rr.choice((-1, 1)) * rr.uniform(1.5, 2.7)
        y = rr.uniform(1.1, 2.0)
        for k in range(3):
            tube("rd", bez([(x + 0.07 * k, y, 0.05), (x + 0.07 * k + 0.03, y, 0.6), (x + 0.10 * k + 0.06, y, 1.0 + 0.2 * (k % 2))], 8), 0.022, mat("reed", (0.42, 0.56, 0.28)))


def build(st):
    M = st.M
    O = {}
    lagoon(st, "lagoa")
    O["f1"], O["c1"] = Flamingo(M), Flamingo(M, chick=True)
    O["you"] = Boneco(M, you=True, s=1.05)
    # ---- the food
    st.set("agua", 5.8, 4.6, (0.86, 0.76, 0.60), (0.26, 0.50, 0.58))
    box("w1", (0, 0.35, 1.45), (4.4, 2.2, 2.85), glass("wg", (0.40, 0.74, 0.80), 0.16), 0.05)
    box("mud", (0, 0.35, 0.10), (4.4, 2.2, 0.20), mat("mud", (0.50, 0.40, 0.30)), 0.05)
    ag = mat("alga", (0.86, 0.36, 0.22), 0.8)
    rr = random.Random(3)
    for i in range(16):
        x, y = rr.uniform(-2.0, 2.0), rr.uniform(-0.3, 1.1)
        h = rr.uniform(0.4, 1.0)
        tube("al", bez([(x, y, 0.2), (x + 0.15, y, 0.2 + h * 0.4), (x - 0.15, y, 0.2 + h * 0.7), (x + 0.05, y, 0.2 + h)], 10), 0.040, ag, taper=[1.2 - 0.08 * k for k in range(11)])
    O["shr"] = [shrimp(M, f"shr{k}") for k in range(1)]
    O["shr"] += [copy(O["shr"][0]) for _ in range(13)]
    O["f2"] = Flamingo(M)
    O["pig"] = [ball("pg", (0, 0, 0), 0.050, mat("pigm", (1.0, 0.44, 0.28), emit=(1.0, 0.28, 0.12), strength=0.5), 12) for _ in range(18)]
    # ---- it turns pink
    lagoon(st, "cresce", (0.56, 0.74, 0.78))
    O["c3"], O["f3"] = Flamingo(M, chick=True), Flamingo(M)
    O["s3"] = [copy(O["shr"][0]) for _ in range(6)]
    # ---- without that food
    lagoon(st, "zoo", (0.56, 0.42, 0.60))
    O["f4"], O["f4b"] = Flamingo(M), Flamingo(M)
    O["bowl"] = join("bowl", [lathe("bw", [(0, 0), (0.22, 0), (0.34, 0.16), (0.30, 0.16), (0.20, 0.05), (0, 0.05)], mat("bowlg", (0.52, 0.56, 0.62)), seg=36), blob("gr", (0, 0, 0.12), (0.28, 0.28, 0.05), mat("grain", (0.86, 0.80, 0.66)), 24)])
    # ---- the end
    lagoon(st, "fim")
    O["f5"], O["you5"] = Flamingo(M), Boneco(M, you=True, s=1.35)
    O["s5"] = copy(O["shr"][0])
    return O


def swim(o, i, t, x, z, s=1.0):
    put(o, (x, -0.35 - 0.05 * (i % 3), z + 0.05 * math.sin(t * 4 + i)), (0, 0.4 * math.sin(t * 2.2 + i), 0), s)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "lagoa":
        O["f1"].set((0.42, 0.25, 0.08), 0.12, 1.18, nod=0.06 * S(t * 1.3) - 0.20 * smooth((t - 2.4) / 0.4), lift=smooth((t - 1.0) / 0.4), bob=0.01 * S(t * 2), t=t).paint([PINK] * 5)
        j = abs(S(t * 5)) * (0.4 < t % 2.4 < 1.7)
        O["c1"].set((-0.72, -0.55, 0.08 + 0.09 * j), -0.15 + 0.1 * S(t), 1.05, nod=0.25 * smooth((t - 2.4) / 0.4) + 0.08 * S(t * 6), flip=True, t=t + 1).paint([GREY] * 5)
        O["you"].set((9, 9, -9), s=0.0)
        return {"pts": {"a": (0.75, -0.2, 3.02), "f": (-0.78, -0.8, 1.32)}}
    if w == "agua":
        a = t - T_COMO
        d = 0.97 + 0.03 * S(a * 1.7)
        chew = 0.10 * S(a * 9)
        O["f2"].set((0.98, -0.10, 0.20), 0.0, 1.55, dip=d, nod=chew, t=t).paint([mix(GREY, PINK, 0.35)] * 5)
        hx = 0.98 + 1.55 * lerp(-0.42 * 1.10, -0.42 * 2.05 - 0.30, d)
        hz = 0.20 + 1.55 * 0.30
        for i, o in enumerate(O["shr"]):
            t0 = 0.5 + 0.42 * i
            u = smooth((a - t0) / 0.6)
            x0, z0 = -1.45 + 0.33 * (i % 5) + 0.1 * S(i * 3), 0.55 + 0.42 * (i % 5) * 0.9 + 0.35 * (i // 5) * 0.6
            x0 += 0.18 * S(t * 0.9 + i)
            swim(o, i, t, lerp(x0, hx, u), lerp(z0, hz, u), 1.25 * (1 - smooth((a - t0 - 0.45) / 0.15)))
        f = a - 4.2                                              # the pigment climbs the neck
        for i, o in enumerate(O["pig"]):
            q = ((f * 0.45 + i / 18) % 1.0)
            pts = O["f2"].neck((d, 0))
            p = pts[min(26, int((1 - q) * 26))]
            on = f > 0 and q < f * 0.45
            put(o, (0.98 + 1.55 * p[0], -0.10 - 0.16, 0.20 + 1.55 * p[2]), s=1.0 if on else 0.0)
        return {"pts": {"s": (-1.05, -0.7, 2.62), "p": (0.75, -0.7, 3.25)}, "n": sum(a > 1.05 + 0.42 * i for i in range(14)), "a": a}
    if w == "cresce":
        a = t - T_COR
        yr = 3.0 * min(1.0, max(0.0, (a - 0.6) / 6.0))
        g = smooth((yr - 0.55) / 0.5)
        c = rise(GREY, PINK, smooth((yr - 0.4) / 2.5))
        O["c3"].set((-0.10, 0.0, 0.08 + 0.05 * abs(S(a * 5)) * (g < 0.1)), 0.05, 1.15 * lerp(1.0, 1.35, smooth(yr / 0.8)) * (1 - g if g < 0.5 else 0.0), nod=0.08 * S(t * 4), t=t).paint(c)
        O["f3"].set((-0.02, 0.0, 0.08), 0.05, lerp(0.70, 1.32, smooth((yr - 0.55) / 1.8)) * (1.0 if g >= 0.5 else 0.0), nod=0.10 * S(a * 6) * (a < 7), lift=smooth((a - 7.0) / 0.4), bob=0.01 * S(t * 2), t=t).paint(c)
        for i, o in enumerate(O["s3"]):
            u = (a * 0.55 + i / 6) % 1.0
            hd = O["f3"] if g >= 0.5 else O["c3"]
            m = hd.root.matrix_basis @ hd.head.matrix_basis
            p = m @ V((-0.32, 0, -0.10))
            q = V((-1.75, -0.4, 2.0 + 0.25 * S(i * 2.0)))
            z = q.lerp(p, u)
            put(o, (z.x, z.y, z.z + 0.5 * S(PI * u)), (0, 5 * u, 0), 1.1 * min(1, 6 * u, 8 * (1 - u)) if 0.4 < a < 6.6 else 0.0)
        return {"pts": {}, "yr": yr, "a": a}
    if w == "zoo":
        a = t - T_SEM
        k = smooth((a - 1.4) / 3.0)
        O["f4"].set((-0.10, 0.0, 0.08), 0.08, 1.30, dip=0.30 * smooth((a - 0.5) / 0.6) * (1 - smooth((a - 1.9) / 0.6)), nod=0.10 * S(a * 7) * (a < 2) + 0.12 * k, bob=-0.02 * k, t=t).paint(list(reversed([mix(PINK, WHITE, k * 2.2 - 0.30 * i) for i in range(5)])))
        put(O["bowl"], (-1.15, -0.45, 0.10), s=1.25)
        O["f4b"].set((9, 9, -9), s=0.0)
        return {"pts": {"b": (-1.15, -0.8, 0.92)}, "k": k, "a": a}
    if w == "fim":
        a = t - T_FIM
        bite = 2.0
        k = smooth((a - bite - 0.3) / 1.8)
        O["f5"].set((0.62, 0.05, 0.08), 0.0, 1.18, dip=0.10 + 0.12 * smooth((a - 1.2) / 0.5) * (1 - smooth((a - 2.6) / 0.5)), nod=0.12 * S(a * 10) * (bite < a < bite + 1.2), lift=smooth((a - 4.0) / 0.4), t=t).paint([mix(WHITE, PINK, k * 2.2 - 0.30 * i) for i in (4, 3, 2, 1, 0)])
        O["you5"].set((-1.02, -0.45, 0.06), 0.55 - 0.45 * smooth((a - 3.4) / 0.4), armL=(0.2, 0.15), armR=(lerp(0.3, 2.35, smooth((a - 0.5) / 0.5)) - 1.9 * smooth((a - 3.2) / 0.4), 0.12), look=(0.10, 0.25), mouth="smile" if a < bite + 0.4 else "laugh", brow=0.7 * (a > bite), t=t, arrow=a > 3.2)
        h = V(O["you5"].hand(1).translation)
        m = O["f5"].root.matrix_basis @ O["f5"].head.matrix_basis
        p = m @ V((-0.30, 0, -0.12))
        u = smooth((a - 1.5) / 0.5)
        z = (h + V((0.02, -0.05, 0.12))).lerp(p, u)
        put(O["s5"], (z.x, z.y - 0.02, z.z + 0.35 * S(PI * u)), (0, 6 * u, 0), 1.25 if a < bite else 0.0)
        return {"pts": {}, "k": k, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "lagoa":
        return ("PAI E FILHOTE", None) if t < 3.4 else ("A MESMA AVE", None, GOLD, INK)
    if w == "agua":
        return (f"CAMARÕEZINHOS: {row['n']}", None) if row["a"] < 4.4 else ("PIGMENTO DA COMIDA", None, RED, CREAM, 58)
    if w == "cresce":
        y = row["yr"]
        return (f"{y:.1f} ANOS".replace(".", ","), "LEVA DE 2 A 3 ANOS PRA FICAR ROSA", CREAM if y < 2.95 else RED, INK if y < 2.95 else CREAM, 76)
    if w == "zoo":
        return ("SEM ESSA COMIDA…", None) if row["k"] < 0.75 else ("QUASE BRANCO", None, CREAM, INK)
    return ("VOLTOU A COMER…", None) if row["k"] < 0.3 else ("ROSA DE NOVO!", None, RED, CREAM)


EP = dict(
    end=END, title=("O FLAMINGO", "NASCE CINZA?"), counter=counter, fstop=3.4,
    shots=[(0, "lagoa", (0.02, 0, 1.70), 6.0, -4, 6), (T_COMO, "lagoa", (0.02, 0, 1.65), 5.6, 4, 6), (T_COMO, "agua", (0.0, 0, 1.80), 6.2, -5, 4, "cut"), (T_COR, "agua", (0.0, 0, 1.85), 5.9, 4, 4),
           (T_COR, "cresce", (-0.10, 0, 1.35), 4.8, -4, 6, "cut"), (T_COR + 3.0, "cresce", (-0.10, 0, 1.80), 6.2, 0, 5), (T_SEM, "cresce", (-0.10, 0, 1.85), 6.0, 4, 5), (T_SEM, "zoo", (-0.20, 0, 1.80), 6.2, 4, 5, "cut"), (T_FIM, "zoo", (-0.20, 0, 1.80), 5.9, -4, 5),
           (T_FIM, "fim", (0.0, 0, 1.70), 6.0, -4, 6, "cut"), (T_CARD - 0.1, "fim", (0.0, 0, 1.70), 5.8, 3, 6), (T_CARD + 1.2, "fim", (0.0, 0, 0.90), 8.6, 0, 6)],
    caps=[(0.0, "ESSE CINZINHA É FILHO DELE"), (3.4, "ENTÃO DE ONDE VEM O ROSA?", GOLD, INK), (T_COMO, "DO PRATO!"), (T_COMO + 1.6, "ALGAS E CAMARÕEZINHOS"), (T_COMO + 4.4, "A COR DELES VAI PRAS PENAS", GOLD, INK), (T_COR, "ELE COME… E COME… E COME…"), (T_COR + 4.0, "…E A COR VAI SUBINDO", GOLD, INK), (T_COR + 7.0, "PRONTO: ROSA!", RED, CREAM),
          (T_SEM, "E SE TIRAR ESSA COMIDA?"), (T_SEM + 3.2, "ELE DESBOTA, FICA QUASE BRANCO", GOLD, INK), (T_FIM, "MAS TEM VOLTA"), (T_FIM + 3.0, "QUE COR SERIA A SUA COMIDA?", GOLD, INK)],
    tags=[(0.5, T_COMO, "a", "ADULTO", RED, CREAM, 0, 34), (0.8, T_COMO, "f", "FILHOTE", CREAM, INK, 0, 34), (T_SEM + 0.5, T_FIM, "b", "OUTRA COMIDA", CREAM, INK, 0, 30)],
    card=(T_CARD, [(GOLD, "NASCE CINZA", "e leva de 2 a 3 anos pra ficar rosa"), (RED, "O ROSA VEM DA COMIDA", "pigmentos das algas e dos camarõezinhos"), (TEAL, "SEM ELA, DESBOTA", "fica pálido, quase branco")], "PRÓXIMO: A PLANTA QUE SABE CONTAR"),
    cues=[(0.5, "ding.wav", 0.4), (3.4, "boing.wav", 0.4), (T_COMO + 0.3, "splash.wav", 0.5), *[(T_COMO + 1.0 + 0.42 * i, "squeak.wav", 0.14) for i in range(10)], (T_COMO + 4.4, "sparkle.wav", 0.45), (T_COR + 0.6, "zip-up.wav", 0.35), (T_COR + 2.4, "puff.wav", 0.45), (T_COR + 7.0, "ding.wav", 0.6),
          (T_SEM + 1.4, "slide-down.wav", 0.5), (T_SEM + 4.6, "drip.wav", 0.4), (T_FIM + 1.5, "zip-up.wav", 0.4), (T_FIM + 2.0, "boing.wav", 0.45), (T_FIM + 2.4, "power-up.wav", 0.45), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

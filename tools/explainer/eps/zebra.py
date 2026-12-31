"""CuboLab EP87: "Pra que servem as listras da zebra?" (flies fail to land). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, mesh, pop, prism, put, ramp, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_NEAR, T_LAND, T_FLY, T_STR, T_COAT, T_CARD = 5.0, 9.6, 14.6, 20.0, 27.0, 36.8


def barrel(name, m0, m1, striped, L=1.24, step=0.005, seg=96):
    """The trunk along x, a little fuller behind; every polygon is black or white when striped."""
    vs, fs, mi = [], [], []
    n = int(L / step) if striped else 60
    for j in range(n + 1):
        u = j / n
        r = 0.30 * max(0.02, math.sin(PI * min(1.0, max(0.0, 0.5 * min(u, 1 - u) / 0.16))) if min(u, 1 - u) < 0.16 else 1.0) ** 0.6
        r *= 1.0 + 0.06 * math.cos((u - 0.2) * 7)
        for i in range(seg):
            a = 2 * PI * i / seg
            vs.append((L * (u - 0.5), r * 0.92 * math.cos(a), r * 1.05 * math.sin(a)))
    for j in range(n):
        for i in range(seg):
            fs.append((j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i))
            a = 2 * PI * (i + 0.5) / seg
            x = L * j / n
            q = x / 0.02 + 1.6 * math.sin(a) + 0.9 * math.sin(2 * a + 5 * x) + 0.5 * math.sin(3 * a - 9 * x)
            mi.append(1 if striped and q % 6.2 < 2.9 else 0)
    o = mesh(name, vs, fs, m0)
    o.data.materials.append(m1)
    for p, k in zip(o.data.polygons, mi):
        p.material_index = k
    return o


class Horse:
    """A stocky clay horse that looks to the left (-x) and turns its face to us. striped = a zebra."""

    def __init__(self, M, name, coat, dark, mane, nose, striped, s=1.0):
        self.k = s
        self.root = empty(name)
        self.coat = barrel(name + "b", coat, dark, striped)
        self.coat.location = (0, 0, 0.78)
        self.coat.parent = self.root
        self.leg = []
        for x, y in ((-0.40, -0.15), (-0.40, 0.15), (0.40, -0.15), (0.40, 0.15)):
            g = [cyl("lg", (0, 0, -0.29), 0.082, 0.64, coat, 24), cyl("hf", (0, 0, -0.639), 0.095, 0.12, dark, 24)]
            if striped:
                g += [cyl("ls", (0, 0, -0.10 - 0.13 * k), 0.0845, 0.055, dark, 24) for k in range(4)]
            j = join("leg", g, (x, y, 0.70))
            j.parent = self.root
            self.leg.append(j)
        self.neck = empty("nk", (-0.46, 0, 0.92), self.root)
        q = [tube("n0", bez([(0.06, 0, -0.10), (-0.10, 0, 0.14), (-0.20, 0, 0.40)], 16), 0.170, coat, taper=[1.12 - 0.022 * k for k in range(17)], res=10)]
        if striped:
            for k in range(4):
                u = (k + 0.7) / 4.6
                p = V((0.06, 0, -0.10)).lerp(V((-0.20, 0, 0.40)), u) + V((-0.03 * math.sin(PI * u), 0, 0))
                q.append(tube("ns", [p + V((-0.012 - 0.022 * 0, 0, 0)), p + V((-0.036, 0, 0.055))], 0.184 - 0.010 * k, dark, res=10))
        q += [box("mn", (0.10 - 0.075 * k, 0, 0.18 + 0.095 * k), (0.12, 0.07, 0.17), mane if k % 2 or not striped else coat, 0.03) for k in range(5)]
        for o in q:
            o.parent = self.neck
        self.h = empty("hd", (-0.24, 0, 0.47), self.neck)
        q = [blob("h0", (0, 0, 0.03), (0.185, 0.175, 0.185), coat, 32), tube("h1", bez([(0, -0.02, 0.0), (0, -0.20, -0.07), (0, -0.36, -0.15)], 12), 0.135, coat, taper=[1.05 - 0.018 * k for k in range(13)], res=10),
             blob("h2", (0, -0.385, -0.165), (0.135, 0.105, 0.115), nose, 28), *[ball("nn", (s_ * 0.052, -0.482, -0.150), 0.018, M["eye"], 12) for s_ in (-1, 1)], tube("sm", [(0.062 * math.cos(a), -0.470 - 0.012 * math.sin(-a), -0.205 + 0.032 * math.sin(a)) for a in [PI + PI * i / 10 for i in range(11)]], 0.008, M["eye"])]
        q += [prism("er", [(-0.055, 0), (0.055, 0), (0.0, 0.17)], 0.05, coat, (s_ * 0.105, 0.02, 0.185), 0.015, (0, s_ * 0.20, 0)) for s_ in (-1, 1)]
        q += [box("ff", (0, -0.05, 0.215), (0.09, 0.17, 0.08), mane, 0.025)]
        if striped:
            for k in range(3):
                a = [-0.115 - 0.085 * k, 0.045 - 0.032 * k]
                q += [tube("hs", bez([(s_ * 0.030, a[0] - 0.035, a[1] + 0.105), (s_ * 0.095, a[0], a[1] + 0.070), (s_ * 0.140, a[0] + 0.03, a[1] - 0.02)], 8), 0.017, dark) for s_ in (-1, 1)]
        for o in q:
            o.parent = self.h
        self.eye = []
        for s_ in (-1, 1):
            e = join("ey", [blob("e", (0, 0, 0), (0.032, 0.020, 0.046), M["eye"], 18), ball("g", (-0.010, -0.018, 0.016), 0.012, M["white"], 10)], (s_ * 0.108, -0.150, 0.085))
            e.parent = self.h
            self.eye.append(e)
        self.tail = join("tl", [tube("t0", bez([(0, 0, 0), (0.14, 0, -0.06), (0.17, 0, -0.36)], 10), 0.032, coat), blob("t1", (0.175, 0, -0.44), (0.055, 0.055, 0.14), mane, 18)], (0.60, 0, 0.92))
        self.tail.parent = self.root

    def set(self, loc, rz=0.0, s=1.0, look=(0.0, 0.0), t=0.0, swish=0.4, stomp=0.0, eyes=1.0, shiver=0.0):
        put(self.root, (loc[0] + shiver * 0.012 * math.sin(t * 55), loc[1], loc[2]), (0, 0, rz), self.k * s)
        self.h.rotation_euler = (-look[1], 0, look[0])
        q = (t + self.k * 9) % 2.7
        e = eyes * (1 - max(0.0, 1 - abs(q - 0.1) / 0.07))
        for o in self.eye:
            o.scale = (1, 1, max(0.1, e))
        self.tail.rotation_euler = (0, 0, swish * math.sin(t * 6))
        self.leg[0].rotation_euler = (0, 0.7 * stomp * max(0.0, math.sin(t * 9)), 0)
        self.neck.rotation_euler = (0, 0.03 * math.sin(t * 2), 0)
        return self


def fly(M, name="fly", s=1.0):
    body, eye, wing = mat("fbody", (0.24, 0.25, 0.28), 0.35), mat("feye", (0.72, 0.20, 0.16), 0.25), glass("fwing", (0.90, 0.96, 1.0), 0.55)
    o = join(name, [blob("f0", (0.05, 0, 0), (0.115, 0.080, 0.078), body, 24), blob("f1", (0.19, 0, -0.01), (0.105, 0.068, 0.062), mat("fbelly", (0.46, 0.42, 0.34), 0.4), 24), ball("f2", (-0.085, 0, 0.005), 0.070, body, 20), *[ball("f3", (-0.110, q * 0.050, 0.025), 0.045, eye, 18) for q in (-1, 1)], *[tube("f4", [(0.02 + 0.05 * k, q * 0.05, -0.05), (0.02 + 0.07 * k, q * 0.12, -0.13)], 0.010, body) for k in (-1, 0, 1) for q in (-1, 1)]])
    ws = []
    for q in (-1, 1):
        g = empty("fw", (0.03, q * 0.035, 0.065), o)
        w = blob("fw0", (0.10, q * 0.10, 0.0), (0.135, 0.065, 0.008), wing, 20)
        w.parent = g
        ws.append(g)
    o["k"] = s
    return o, ws


def buzz(f, p, rz, t, s=1.0, sit=False, tilt=0.0):
    o, ws = f
    put(o, p, (0, tilt, rz), s * o["k"])
    for w, q in zip(ws, (-1, 1)):
        w.rotation_euler = (q * (0.1 if sit else 0.35 + 0.6 * math.sin(t * 97 + q * 0)), 0, q * -0.5 if sit else q * 0.25)


def build(st):
    M = st.M
    O = {}
    white, black, brown, dk = mat("zw", (0.94, 0.92, 0.88)), mat("zb", (0.13, 0.12, 0.14)), mat("hb", (0.62, 0.38, 0.22)), mat("hd", (0.26, 0.16, 0.12))
    grey, pink = mat("zn", (0.28, 0.26, 0.28)), mat("hn", (0.82, 0.62, 0.50))
    O["coats"] = (white, black)

    def tufts(seed, n=9):
        r, g = random.Random(seed), mat("tuft", (0.52, 0.62, 0.26))
        for _ in range(n):
            x, y = r.uniform(-2.4, 2.4), r.choice((r.uniform(-1.9, -1.2), r.uniform(1.0, 1.9)))
            for k in (-1, 0, 1):
                tube("tf", [(x + 0.03 * k, y, 0.02), (x + 0.08 * k, y, r.uniform(0.14, 0.26))], 0.018, g, taper=[1, 0.35])
    # ---- the two of them
    st.set("campo", 5.8, 4.8, (0.74, 0.66, 0.36), (0.96, 0.74, 0.46))
    box("bank", (0.22, 1.16, 0.36), (3.0, 1.20, 0.72), mat("bank", (0.66, 0.60, 0.32), 0.9), 0.16)       # the zebra stands on it
    O["zb"] = Horse(M, "zebra", white, black, black, grey, True, 1.08)
    O["hs"] = Horse(M, "cavalo", brown, dk, dk, pink, False, 1.08)
    O["fl"] = [fly(M, "fl%d" % i, 0.62) for i in range(9)]
    tufts(1)
    # ---- close: one fly, one flank
    st.set("pouso", 5.8, 4.4, (0.74, 0.66, 0.36), (0.40, 0.60, 0.70))
    O["fa"] = barrel("fa", brown, dk, False, 3.6)
    O["fb"] = barrel("fb", white, black, True, 3.6)
    for k in ("fa", "fb"):
        O[k].scale = (1.0, 2.2, 2.35)
        O[k].location = (0, 0.75, 0.62)
    O["big"] = fly(M, "big", 2.6)
    O["star"] = [prism("st", [(0.0, 0.5), (0.10, 0.10), (0.0, -0.05), (-0.10, 0.10)], 0.05, mat("spark", (1.0, 0.86, 0.22), emit=(1.0, 0.78, 0.15), strength=1.0, clay=0), bevel=0.01) for _ in range(7)]
    O["skid"] = [box("sk", (0, 0, 0), (0.20, 0.03, 0.03), M["white"], 0.01) for _ in range(3)]
    # ---- the horse in pyjamas
    st.set("pijama", 5.8, 4.8, (0.74, 0.66, 0.36), (0.56, 0.72, 0.60))
    O["h2"] = Horse(M, "cavalo2", brown, dk, dk, pink, False, 1.35)
    c = barrel("coat", white, black, True, 1.30)
    c.scale = (0.985, 1.12, 1.10)
    O["coat"] = c
    O["f2"] = [fly(M, "f2%d" % i, 0.70) for i in range(9)]
    O["you"] = Boneco(M, you=True, s=1.20)
    O["ys"] = [box("ys", (0, 0, 0.02 + 0.075 * k), (0.372, 0.232, 0.036), black, 0.012) for k in range(5)]
    for o in O["ys"]:
        o.parent = O["you"].body
    O["ysa"] = []
    for a in O["you"].arm:
        for k in range(3):
            q = box("ya", (0, 0, -0.05 - 0.085 * k), (0.112, 0.152, 0.036), black, 0.010)
            q.parent = a
            O["ysa"].append(q)
    O["ye"] = None
    tufts(3)
    return O


def orbit(i, t, c, r=0.55):
    a = t * (1.5 + 0.13 * i) + i * 2.3
    return V((c[0] + r * (1.0 + 0.3 * math.sin(i)) * math.cos(a), c[1] - 0.42 + 0.20 * math.sin(a * 1.3), c[2] + 0.30 * math.sin(a * 1.7 + 1.9 * i * i))), a


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "campo":
        # the zebra stands at the back on the right, the horse in front on the left
        tl = ramp(t, T_LAND, T_LAND + 0.01)
        O["zb"].set((0.22, 0.95, 0.70 + 0.03), 0.10, look=(0.55 + 0.1 * S(t), 0.0), t=t, swish=0.25)
        O["hs"].set((-0.02, -0.45, 0.03), 0.10, look=(0.55 + 0.35 * S(t * 5) * tl, 0.0), t=t, swish=0.55 + 0.5 * tl, stomp=tl, shiver=tl, eyes=1.0 + 0.2 * tl)
        spots = [(-0.30, 1.20), (0.05, 1.24), (0.36, 1.16), (0.18, 0.98)]
        n = [0, 0]
        for i, f in enumerate(O["fl"]):
            zeb = i in (4, 5, 6, 7, 8)
            c = (0.25, 0.80, 1.95) if zeb else (0.0, -0.45, 1.30)
            p, a = orbit(i, t, c)
            s = pop(t, 0.2 + 0.1 * i, 0.3)
            if not zeb or i == 4:
                t0 = T_LAND + (0.3 + 0.55 * i if not zeb else 2.8)
                u = smooth((t - t0) / 0.45)
                if zeb:
                    q = V((0.42, 0.62, 1.86))
                else:
                    q = V((spots[i][0], -0.45 - 0.315, spots[i][1] - 0.30))
                p = p.lerp(q, u)
                n[1 if zeb else 0] += u > 0.95
                buzz(f, p, a + PI / 2 if u < 0.9 else 0.4 * i, t, s, sit=u > 0.95)
            else:
                buzz(f, p, a + PI / 2, t, s)
        return {"pts": {"z": (0.95, 0.4, 2.62), "h": (0.95, -0.9, 0.42)}, "n": n}
    if w == "pouso":
        str_ = t >= T_STR
        show(O["fa"], not str_)
        show(O["fb"], str_)
        top = 0.62 + 0.30 * 1.05 * 2.35
        if not str_:                                            # comes in, brakes, sits down
            a = t - T_FLY
            u = smooth((a - 0.5) / 2.2)
            p = V((lerp(1.55, -0.05, 1 - (1 - min(1, max(0, (a + 0.1) / 2.8))) ** 2.2), -0.20, lerp(2.75, top + 0.30, u)))
            sit = u > 0.99
            buzz(O["big"], p + V((0, 0, 0.02 * S(t * 23) * (not sit))), 0.10, t, sit=sit, tilt=-0.35 * S(PI * u))
            for i, o in enumerate(O["skid"]):
                put(o, p + V((0.62 + 0.12 * i, 0.0, -0.10 + 0.13 * i)), (0, -0.45, 0), (0.0, 1.0)[1.0 < a < 2.2])
            for o in O["star"]:
                put(o, s=0.0)
            return {"pts": {"f": (p.x, p.y, p.z + 0.42)}, "a": a, "hit": False}
        a = t - T_STR
        hits = (1.35, 3.65, 5.95)
        k = 0 if a < 2.5 else 1 if a < 4.8 else 2
        q = a - hits[k]
        if q < 0:                                               # full speed, no braking
            u = max(0.0, 1 + q / 1.1)
            p = V((lerp(2.2, 0.05, u), -0.20, lerp(2.80, top + 0.22, u)))
            rot = -0.25
        else:                                                   # bonk, off it goes, tumbling
            p = V((0.05 - 1.6 * q, -0.20 - 0.2 * q, top + 0.22 + 2.6 * q - 2.1 * q * q))
            rot = 9.0 * q
        buzz(O["big"], p, 0.10, t, s=1.0 if q < 1.35 else 0.0, tilt=rot)
        for o in O["skid"]:
            put(o, s=0.0)
        for i, o in enumerate(O["star"]):
            e = q / 0.5
            an = PI * (i + 0.5) / 7
            put(o, (0.0 + (0.30 + 0.5 * e) * C(an), -0.55, top + 0.05 + (0.15 + 0.5 * e) * S(an)), (0, PI / 2 - an, 0), max(0.0, 0.62 * (1 - e)) if 0 <= e < 1 else 0.0)
        return {"pts": {"f": (p.x, p.y, p.z + 0.42)}, "a": a, "hit": q > 0 or k > 0}
    if w == "pijama":
        a = t - T_COAT
        on = pop(a, 1.0, 0.4)
        O["h2"].set((0.12, 0.35, 0.03), 0.10, look=(0.55 + 0.12 * S(t * 1.3), 0.05), t=t, swish=0.3, stomp=float(a < 1.0), eyes=1.0)
        c = O["coat"]
        c.matrix_basis = O["h2"].root.matrix_basis @ T((0, 0, 0.78)) @ Matrix_d((0.985 * on, 1.12 * on, 1.10 * on)) if on > 0.01 else T((0, 0, -50))
        show(c, on > 0.01)
        head = O["h2"].root.matrix_basis @ V((-0.70, -0.12, 1.42))
        n = 0
        for i, f in enumerate(O["f2"]):
            p, b = orbit(i, t, (0.10, 0.30, 1.75), 0.75)
            if i < 4:                                           # they give up on the coat and go for the bare head
                u = smooth((a - 3.4 - 0.4 * i) / 0.6)
                q = head + V(((-0.15, 0.08, -0.05, 0.16)[i], (-0.10, -0.05, 0.0, 0.02)[i], (0.10, 0.24, 0.30, 0.10)[i]))
                p = p.lerp(q, u)
                n += u > 0.95
                buzz(f, p, b + PI / 2 if u < 0.9 else 0.5 * i, t, sit=u > 0.95)
            else:
                buzz(f, p, b + PI / 2, t)
        g = pop(t, T_COAT + 6.0, 0.35)
        O["you"].set((0.72, -0.95, 0.03), -0.1, s=g, armL=(2.4, 0.4) if S(t * 5) > 0 else (2.0, 0.6), armR=(0.3, 0.3), look=(0.3 * S(t * 2), 0.0), mouth="laugh", t=t, hop=0.06 * abs(S(t * 5)))
        for o in O["ys"] + O["ysa"]:
            show(o, g > 0.01)
        return {"pts": {"c": (0.45, -0.5, 1.95), "h": tuple(head + V((-0.02, -0.4, 0.72)))}, "a": a}
    return {}


def Matrix_d(s):
    return cena.Matrix.Diagonal((*s, 1.0))


def counter(t, row):
    w = row["set"]
    if w == "campo":
        a, b = row["n"]
        return (f"CAVALO {a}  X  {b} ZEBRA", "MOSCAS QUE POUSARAM", CREAM if a < 4 else GOLD, INK, 56) if t > T_LAND else ("OS DOIS TÊM MOSCA", "NA MESMA QUANTIDADE", CREAM, INK, 56) if t > T_NEAR else ("CAVALO  X  ZEBRA", None)
    if w == "pouso":
        if t < T_STR:
            return ("POUSO PERFEITO", None, TEAL, CREAM) if row["a"] > 2.7 else ("FREANDO…", None)
        return ("BATEU!", None, RED, CREAM) if row["hit"] else ("NEM FREOU…", None, RED, CREAM)
    a = row["a"]
    return ("CAVALO DE PIJAMA", None) if a < 3.4 else ("PIJAMA: QUASE NENHUMA", "NA CABEÇA, IGUAL A ANTES", GOLD, INK, 52) if a < 6.0 else ("VOCÊ USARIA?", None, GOLD, INK)


EP = dict(
    end=END, title=("PRA QUE SERVEM", "AS LISTRAS DA ZEBRA?"), counter=counter, fstop=3.4,
    shots=[(0, "campo", (0.0, 0, 1.55), 5.0, -5, 8), (T_LAND, "campo", (0.0, 0, 1.55), 4.7, 2, 8), (T_FLY, "campo", (0.0, 0, 1.50), 4.6, 5, 8), (T_FLY, "pouso", (0.05, 0, 1.75), 4.6, -4, 6, "cut"), (T_STR, "pouso", (0.0, 0, 1.75), 4.4, 3, 6), (T_STR, "pouso", (0.05, 0, 1.75), 4.6, -3, 6, "cut"), (T_COAT, "pouso", (0.0, 0, 1.75), 4.4, 4, 6),
           (T_COAT, "pijama", (0.0, 0, 1.45), 5.1, -5, 7, "cut"), (T_CARD - 0.1, "pijama", (0.05, 0, 1.45), 4.9, 4, 7), (T_CARD + 1.2, "pijama", (0.05, 0, 0.85), 7.8, 4, 7)],
    caps=[(0.0, "ESCONDER? ESFRIAR? ENFEITAR?"), (2.2, "OLHE PRAS MOSCAS", GOLD, INK), (T_NEAR, "ELAS CHEGAM PERTO DOS DOIS"), (T_LAND, "MAS QUASE SÓ POUSAM NO CAVALO", RED, CREAM), (T_LAND + 3.0, "NA ZEBRA: MENOS DE 1/4", GOLD, INK), (T_FLY, "NO CAVALO, A MOSCA FREIA…"), (T_FLY + 2.7, "…E POUSA", TEAL, CREAM), (T_STR, "NA LISTRA, ELA NÃO FREIA", RED, CREAM), (T_STR + 1.35, "BATE E VAI EMBORA", RED, CREAM), (T_STR + 3.65, "DE NOVO!"), (T_STR + 5.95, "E DE NOVO!"), (T_COAT, "A PROVA: UM CAVALO DE LISTRA", GOLD, INK), (T_COAT + 2.4, "NO PIJAMA, QUASE NENHUMA POUSA"), (T_COAT + 4.2, "NA CABEÇA SEM LISTRA, POUSAM", RED, CREAM), (T_COAT + 6.0, "E SE VOCÊ USASSE LISTRA?", GOLD, INK), (T_COAT + 8.0, "FUNCIONA EM GENTE?")],
    tags=[(0.4, T_LAND, "z", "ZEBRA", CREAM, INK, 0, 38), (0.7, T_LAND, "h", "CAVALO", (150, 92, 54), CREAM, 0, 38), (T_STR + 0.2, T_STR + 1.2, "f", "RÁPIDO DEMAIS", RED, CREAM, -10, 34)],
    card=(T_CARD, [(GOLD, "A MOSCA CHEGA PERTO IGUAL", "da zebra e do cavalo"), (RED, "NA LISTRA, ELA NÃO FREIA", "bate ou passa direto"), (TEAL, "CAVALO COM CAPA LISTRADA", "quase nenhuma mosca na capa")], "PRÓXIMO: POR QUE O ESPELHO TROCA OS LADOS?"),
    cues=[(0.1, "puff.wav", 0.25), (2.2, "ding.wav", 0.4), (T_NEAR, "zip-up.wav", 0.25), *[(T_LAND + 0.7 + 0.55 * i, "clink.wav", 0.35) for i in range(4)], (T_LAND + 3.0, "ding.wav", 0.4), (T_FLY, "puff.wav", 0.3), (T_FLY + 0.8, "slide-down.wav", 0.35), (T_FLY + 2.7, "ding.wav", 0.45), (T_STR + 0.3, "zip-up.wav", 0.4), (T_STR + 1.35, "clonk_big.wav", 0.6), (T_STR + 1.45, "boing.wav", 0.5), (T_STR + 2.7, "zip-up.wav", 0.4), (T_STR + 3.65, "clonk_big.wav", 0.6), (T_STR + 3.75, "boing.wav", 0.5), (T_STR + 5.0, "zip-up.wav", 0.4), (T_STR + 5.95, "clonk_big.wav", 0.6), (T_STR + 6.05, "boing.wav", 0.5), (T_COAT, "puff.wav", 0.3), (T_COAT + 1.0, "zip-up.wav", 0.45), (T_COAT + 2.4, "ding.wav", 0.4), *[(T_COAT + 3.9 + 0.4 * i, "clink.wav", 0.3) for i in range(4)], (T_COAT + 6.0, "boing.wav", 0.4), (T_COAT + 8.0, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

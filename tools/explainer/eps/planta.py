"""CuboLab EP81: "A planta que sabe contar" (the Venus flytrap). Facts and sources: docs/explainer/SLATE3.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_DOIS, T_POR, T_JANTAR, T_FIM, T_CARD = 11.0, 18.6, 25.2, 31.2, 37.0
H1 = 2.4                                                         # the first touch
S1, S2 = 2.0, 4.4                                                # the two touches of the second try, after T_DOIS


class Trap:
    """A clay flytrap: two lobes on a hinge that runs along Y, seen from the front. op 1 open .. 0 shut."""

    def __init__(self, M, s=1.0):
        self.root = empty("trap")
        self.root.scale = (s, s, s)
        gr, inn, tooth = mat("tgr", (0.42, 0.62, 0.26)), mat("tin", (0.90, 0.34, 0.32), 0.45), mat("tth", (0.62, 0.78, 0.36))
        self.hairm = [tint(f"hair{id(self) % 9999}{i}", 0.9, True) for i in range(6)]
        self.lobe, self.hair = [], []
        for s_ in (-1, 1):
            e = empty("lobe", (0, 0, 0), self.root)
            # a half disc, a little hollow: hinge on x = 0, bulging outwards along +X (for s_ = 1)
            nu, nv = 14, 28
            vs, fs = [], []
            for lay, off in ((0, 0.0), (1, -0.075)):
                for i in range(nu + 1):
                    u = i / nu
                    for j in range(nv + 1):
                        q = PI * (j / nv - 0.5)
                        x, y = u * math.cos(q) * 0.98, u * math.sin(q) * 0.92
                        z = -0.20 * (1 - u * u) * math.cos(q) ** 0.5 if abs(math.cos(q)) > 1e-6 else 0.0
                        vs.append((s_ * x, y, z + 0.05 + off * (1 - 0.6 * u)))
            n = nv + 1
            for i in range(nu):
                for j in range(nv):
                    a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
                    fs.append((a, d, c, b) if s_ > 0 else (a, b, c, d))
            top = mesh("lin", vs[: n * (nu + 1)], fs, inn)
            bot = mesh("lout", vs[n * (nu + 1):], [f[::-1] for f in fs], gr)
            for o in (top, bot):
                o.parent = e
            rim = tube("rim", [(s_ * 0.98 * math.cos(q), 0.92 * math.sin(q), 0.035) for q in [PI * (j / 28 - 0.5) for j in range(29)]], 0.050, gr, res=6)
            rim.parent = e
            for j in range(11):
                q = PI * ((j + 0.5 + (0.25 if s_ > 0 else -0.25)) / 11 - 0.5) * 0.92
                bx, by = 0.98 * math.cos(q), 0.92 * math.sin(q)
                o = tube("tt", bez([(s_ * bx, by, 0.04), (s_ * (bx + 0.20 * math.cos(q)), by + 0.14 * math.sin(q), 0.08), (s_ * (bx + 0.34 * math.cos(q)), by + 0.22 * math.sin(q), 0.22)], 8), 0.036, tooth, taper=[1.1 - 0.105 * k for k in range(9)], res=5)
                o.parent = e
            for k, (hx, hy) in enumerate(((0.30, -0.25), (0.58, 0.05), (0.32, 0.36))):
                h = empty("hr", (s_ * hx, hy, -0.20 * (1 - hx * hx - hy * hy) + 0.05), e)
                m = self.hairm[(0 if s_ < 0 else 3) + k]
                o = tube("hh", [(0, 0, 0), (0, 0, 0.14), (0, 0, 0.27)], 0.022, m, taper=[1.3, 0.9, 0.5], res=5)
                o.parent = h
                self.hair.append((h, o))
            self.lobe.append((e, s_))
        q = ball("hng", (0, 0, 0), 0.07, gr, 14)
        q.scale = (1, 12.5, 1)
        q.parent = self.root
        q.location = (0, 0, -0.17)

    def set(self, loc, op=1.0, rx=0.0, rz=0.0, bend=None, glow=(), t=0.0):
        self.root.matrix_basis = T(loc) @ R(rz, 4, "Z") @ R(rx, 4, "X") @ cena.Matrix.Scale(self.root.scale.x, 4)
        for e, s in self.lobe:
            e.rotation_euler = (0, -s * lerp(1.47, 0.42, op), 0)
        for i, (h, o) in enumerate(self.hair):
            b = 0.6 * bend[1] if bend and bend[0] == i else 0.0
            h.rotation_euler = (0.03 * math.sin(t * 2 + i), b, 0)
            o.color = (1.0, 0.78, 0.10, 1) if i in glow else (0.30, 0.10, 0.09, 1)
        return self

    def hp(self, i, up=0.27):
        h = self.hair[i][0]
        cena.bpy.context.view_layer.update()
        p, w = self.root.parent, h.matrix_world @ V((0, 0, up))
        return p.matrix_world.inverted() @ w if p else w        # in the set's own space


class Fly:
    """A round clay fly that looks along -Y when yaw = 0."""

    def __init__(self, M):
        self.root = empty("fly")
        bd, ey, wg = mat("flyb", (0.26, 0.30, 0.42), 0.5), mat("flye", (0.86, 0.26, 0.22), 0.3), glass("flyw", (0.90, 0.95, 1.0), 0.45)

        def add(o, p=None):
            o.parent = p or self.root
            return o
        add(blob("fb", (0, 0.13, 0.17), (0.125, 0.19, 0.115), bd, 24)), add(ball("ft", (0, -0.03, 0.19), 0.105, bd, 20)), add(ball("fh", (0, -0.16, 0.20), 0.085, bd, 20))
        for s in (-1, 1):
            add(ball("fe", (s * 0.062, -0.195, 0.235), 0.060, ey, 18))
            add(ball("fg", (s * 0.052, -0.248, 0.255), 0.014, M["white"], 8))
            for k in range(3):
                add(tube("fl", bez([(s * 0.06, -0.08 + 0.09 * k, 0.14), (s * 0.18, -0.10 + 0.10 * k, 0.17), (s * 0.23, -0.12 + 0.12 * k, 0.0)], 8), 0.013, bd, res=4))
        self.w = []
        for s in (-1, 1):
            e = add(empty("fwg", (s * 0.045, 0.0, 0.28)))
            o = add(blob("fw", (s * 0.10, 0.17, 0), (0.085, 0.20, 0.010), wg, 18), e)
            o.rotation_euler = (0, 0, -s * 0.35)
            self.w.append((e, s))

    def set(self, loc, yaw=0.0, s=1.0, t=0.0, fly=False, up=None):
        k = max(1e-4, s)
        self.root.matrix_basis = T(loc) @ (up.to_4x4() if up else cena.Matrix.Identity(4)) @ R(yaw, 4, "Z") @ cena.Matrix.Scale(k, 4)
        for e, sd in self.w:
            e.rotation_euler = (0, -sd * (0.35 + 0.6 * math.sin(t * 60)) if fly else 0.0, 0)
        return self


def pot(st, name, wall):
    M = st.M
    st.set(name, 5.8, 4.6, (0.86, 0.76, 0.60), wall)
    lathe("pt", [(0, 0), (0.52, 0), (0.68, 0.78), (0.76, 0.78), (0.76, 0.96), (0.64, 0.96), (0.62, 0.82), (0, 0.82)], mat("terra", (0.80, 0.44, 0.28)), (0, 0.25, 0.03), 48)
    blob("soil", (0, 0.25, 0.86), (0.62, 0.62, 0.07), mat("soil", (0.26, 0.17, 0.12), 0.9), 30)
    gr = mat("tgr", (0.42, 0.62, 0.26))
    tube("stm", bez([(0, 0.25, 0.86), (0.05, 0.40, 1.15), (0, 0.32, 1.42)], 12), 0.085, gr)
    small = []
    for k, a in enumerate((0.5, 1.25, 2.0, 2.75, -0.45, 3.6)):
        dx, dy = math.cos(a), math.sin(a) * 0.7
        tube("lf", bez([(0.1 * dx, 0.25 + 0.1 * dy, 0.88), (0.5 * dx, 0.25 + 0.5 * dy, 1.25), (0.95 * dx, 0.25 + 0.9 * dy, 1.12 + 0.12 * (k % 3))], 12), 0.075, gr, taper=[0.6 + 0.9 * math.sin(PI * j / 12) ** 0.7 for j in range(13)])
        p = [blob("sl", (s * 0.075, 0, 0.05), (0.055, 0.16, 0.13), mat("tin", (0.90, 0.34, 0.32), 0.45) if s < 0 else gr, 16) for s in (-1, 1)]
        q = join("sm", p)
        q.location = (1.02 * dx, 0.25 + 0.97 * dy, 1.16 + 0.12 * (k % 3))
        q.rotation_euler = (0, 0.4 * dx, a)
        small.append(q)


def build(st):
    M = st.M
    O = {}
    pot(st, "vaso", (0.30, 0.50, 0.52))
    O["tr"], O["fly"] = Trap(M, 1.12), Fly(M)
    pot(st, "vaso2", (0.52, 0.38, 0.28))
    O["tr2"], O["fly2"] = Trap(M, 1.12), Fly(M)
    pot(st, "vaso3", (0.36, 0.44, 0.60))
    O["tr3"] = Trap(M, 1.12)
    dr = mat("rain", (0.45, 0.74, 0.95), 0.15)
    O["rain"] = [lathe("rn", [(0, 0), (0.055, 0.03), (0.07, 0.08), (0.05, 0.15), (0, 0.26)], dr, seg=16) for _ in range(22)]
    O["cloud"] = join("cloud", [blob("cl", (x, 0, z), (r, r * 0.8, r * 0.72), mat("cloud", (0.90, 0.92, 0.95)), 24) for x, z, r in ((-0.6, 0, 0.42), (0, 0.12, 0.55), (0.6, 0.0, 0.42), (0.25, -0.08, 0.40))])
    O["spl"] = [ball("sp", (0, 0, 0), 0.032, dr, 10) for _ in range(8)]
    pot(st, "vaso4", (0.46, 0.30, 0.36))
    O["tr4"] = Trap(M, 1.12)
    O["sig"] = [ball("sg", (0, 0, 0), 0.055, mat("sigm", (1.0, 0.80, 0.20), emit=(1.0, 0.62, 0.08), strength=1.2, clay=0), 14) for _ in range(5)]
    O["juice"] = [ball("jc", (0, 0, 0), 0.050, mat("juice", (0.98, 0.72, 0.30), 0.15), 12) for _ in range(10)]
    pot(st, "vaso5", (0.30, 0.50, 0.52))
    O["tr5"] = Trap(M, 0.86)
    O["you"] = Boneco(M, you=True, s=1.6)
    box("stool", (0.98, -1.02, 0.32), (0.82, 0.62, 0.58), M["shelf"], 0.04)
    return O


TC = V((0, 0.05, 1.62))                                          # where the trap sits
TILT = 0.62                                                      # it leans towards us, so that we look into it


def land(tr, i, u=0.0):
    """A point next to hair i on the lobe."""
    return tr.hp(i, 0.02)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    up = R(TILT, 3, "X").to_3x3() if False else None
    if w == "vaso":
        hit = smooth((t - H1) / 0.12) * (1 - smooth((t - H1 - 0.35) / 0.4))
        left = max(0.0, 20 - 20 * max(0.0, t - H1 - 0.7) / 4.6) if t > H1 else 20.0
        live = H1 < t and left > 0
        tr = O["tr"].set(TC, 1.0 + 0.03 * S(t * 1.5), TILT, bend=(4, hit), glow=(4,) if live else (), t=t)
        p1 = tr.hp(4, 0.0)
        a0, a1 = V((-1.35, -1.0, 3.05)), p1 + V((-0.21, -0.17, -0.06))
        if t < 1.4:
            u = smooth(t / 1.4)
            p = a0.lerp(a1 + V((-0.12, -0.25, 0.05)), u) + V((0.10 * S(t * 7), 0, 0.10 * S(t * 9) * (1 - u) + 0.25 * S(PI * u)))
            fl = True
        elif t < 8.4:
            u = smooth((t - 1.6) / 0.7)
            p = (a1 + V((-0.12, -0.25, 0.05))).lerp(a1, u) + V((0.10 * S((t - 3) * 1.6) * smooth((t - 3) / 0.6) if t > 3 else 0, 0, 0))
            fl = False
        else:
            u = smooth((t - 8.4) / 1.3)
            p = a1.lerp(V((1.9, -1.0, 3.4)), u) + V((0, 0, 0.12 * S(t * 9)))
            fl = True
        O["fly"].set(p, yaw=0.95 + 0.25 * S(t * 2.3) * (3 < t < 8.4), s=1.0, t=t, fly=fl)
        return {"pts": {"one": tuple(p1 + V((-0.02, -0.2, 0.80)))}, "left": left, "n": 1 if live else 0, "a": t}
    if w == "vaso2":
        a = t - T_DOIS
        h1 = smooth((a - S1) / 0.12) * (1 - smooth((a - S1 - 0.35) / 0.4))
        h2 = smooth((a - S2) / 0.12)
        shut = smooth((a - S2 - 0.18) / 0.16)
        bnc = 0.10 * S((a - S2 - 0.3) * 18) * max(0.0, 1 - (a - S2 - 0.3) / 0.7) if a > S2 + 0.3 else 0.0
        O["tr2"].set(TC + V((0, 0, bnc * 0.5)), 1.0, TILT, t=t)
        q1, q4 = O["tr2"].hp(0, 0.0), O["tr2"].hp(4, 0.0)
        mid = O["tr2"].root.matrix_basis @ V((0, 0, 0.16))
        g = ((0,) if a > S1 else ()) + ((4,) if a > S2 else ())
        O["tr2"].set(TC + V((0, 0, bnc * 0.5)), 1 - shut, TILT, bend=(0, h1) if a < S2 else (4, h2), glow=g, t=t)
        b1, b2 = q1 + V((-0.21, -0.17, -0.06)), q4 + V((-0.21, -0.17, -0.06))
        if a < 1.5:
            u = smooth(a / 1.5)
            p = V((-1.4, -1.0, 3.0)).lerp(b1 + V((-0.1, -0.22, 0.05)), u) + V((0.1 * S(t * 7), 0, 0.10 * S(t * 9) * (1 - u) + 0.25 * S(PI * u)))
        elif a < S1 + 0.6:
            p = (b1 + V((-0.1, -0.22, 0.05))).lerp(b1, smooth((a - 1.55) / 0.4))
        else:
            p = b1.lerp(b2, smooth((a - S1 - 0.6) / (S2 - S1 - 0.65)))
        if shut > 0:
            p = p.lerp(mid, shut)
        O["fly2"].set(p, yaw=0.95 if a < S1 + 0.6 else 1.25 * (1 - shut), s=1.0 - 0.62 * shut, t=t, fly=a < 1.5)   # shut in: small and lengthwise, no wing through the lobe
        return {"pts": {"one": tuple(q1 + V((-0.45, -0.2, 0.72))), "two": tuple(q4 + V((-0.02, -0.2, 0.80)))}, "n": (a > S1) + (a > S2), "a": a}
    if w == "vaso3":
        a = t - T_POR
        hh = smooth((a - 1.5) / 0.10) * (1 - smooth((a - 1.8) / 0.4))
        tr = O["tr3"].set(TC, 1.0 + 0.03 * S(t * 1.5), TILT, bend=(4, hh), glow=(4,) if 1.5 < a < 5.2 else (), t=t)
        put(O["cloud"], (0.1 * S(t), 0.4, 3.85), s=0.85)
        rr = random.Random(2)
        q = tr.hp(4, 0.15)
        for i, o in enumerate(O["rain"]):
            x, y, ph = rr.uniform(-1.7, 1.7), rr.uniform(-1.0, -0.55), rr.random()
            if abs(x) < 1.35:
                x = math.copysign(1.35 + 0.35 * ph, x)          # the rain falls beside the trap; one drop hits a hair
            u = (a * 0.9 + ph) % 1.0
            z = lerp(3.55, 0.05, u * u * 0.4 + u * 0.6)
            if i == 0:
                f = (a - 0.8) / 0.7
                put(o, (q.x, q.y - 0.02, lerp(3.5, q.z, f * f)), s=1.5 if 0 < f < 1 else 0.0)
            else:
                put(o, (x, y, z), s=1.0)
        for i, o in enumerate(O["spl"]):
            f = a - 1.5
            an = i * PI / 4
            put(o, (q.x + 0.75 * C(an) * f, q.y - 0.05 + 0.3 * S(an) * f, q.z + 1.6 * f - 4.2 * f * f), s=1.0 if 0 < f < 0.45 else 0.0)
        return {"pts": {"one": tuple(q + V((0.42, -0.2, 0.55)))}, "n": 1 if a > 1.5 else 0, "a": a}
    if w == "vaso4":
        a = t - T_JANTAR
        n = 2 + sum(a > 0.8 + 0.75 * k for k in range(3))
        wob = max([0.0] + [S((a - 0.8 - 0.75 * k) * 26) * max(0.0, 1 - (a - 0.8 - 0.75 * k) / 0.35) for k in range(3) if a > 0.8 + 0.75 * k][-1:])
        O["tr4"].set(TC, 0.02 + 0.06 * abs(wob), TILT, rz=0.05 * wob, t=t)
        for k, o in enumerate(O["sig"]):
            t0 = -1 if k < 2 else 0.8 + 0.75 * (k - 2)
            put(o, (-0.72 + 0.36 * k, -0.7, 3.35 + 0.03 * S(t * 4 + k)), s=1.8 * pop(a, t0, 0.3))
        ju = smooth((a - 3.3) / 0.4)
        for i, o in enumerate(O["juice"]):
            u = (a * 0.7 + i / 10) % 1.0
            z = 2.15 - 1.05 * u * u                              # down the seam, on the outside, and off its lowest edge
            put(o, (-0.05 + 0.011 * i, 0.05 - math.sqrt(1.12 - (z - 1.62) ** 2) - 0.10, z), s=ju * min(1, 8 * u, 5 * (1 - u)) * 1.1)
        return {"pts": {}, "n": n, "a": a}
    if w == "vaso5":
        a = t - T_FIM
        tch = 1.9
        hh = smooth((a - tch) / 0.12) * (1 - smooth((a - 3.0) / 0.3))
        tr = O["tr5"].set(TC + V((-0.34, 0, 0.03)), 1.0 + 0.03 * S(t * 1.5), TILT, bend=(3, -hh), glow=(3,) if a > tch else (), t=t)
        q = tr.hp(3, 0.2)
        near = smooth((a - 0.6) / 1.2) * (1 - smooth((a - 3.0) / 0.25))
        O["you"].set((0.92 + 0.10 * (1 - near) + 0.06 * S(t * 30) * (a > 3.0) * max(0, 1 - (a - 3.0) / 0.6), -1.04, 0.61), -1.10 * near - 0.15, armL=(lerp(0.35, 1.66, near), -0.10 * near + 0.12), armR=(0.2, 0.15), look=(-0.35, 0.05), mouth="flat" if a < tch else "o" if a < 3.6 else "laugh", brow=0.9 * (a > tch), eyes=1.2 if tch < a < 3.4 else 1.0, t=t, arrow=False)
        return {"pts": {"one": tuple(q + V((-0.40, -0.2, 1.15)))}, "n": 1 if a > tch else 0, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "vaso":
        if t < H1:
            return ("TOQUES: 0", None)
        return (f"{math.ceil(row['left'])} SEGUNDOS", "PRO 2º TOQUE", CREAM, INK, 80) if row["left"] > 0 else ("ZEROU A CONTA", None, TEAL, CREAM)
    if w == "vaso2":
        n = row["n"]
        return (f"TOQUES: {n}", None) if n < 2 else ("2 TOQUES: FECHOU!", None, RED, CREAM)
    if w == "vaso3":
        return ("TOQUES: 0", None) if row["n"] == 0 else ("1 GOTA = 1 TOQUE", None) if row["a"] < 3.4 else ("NÃO FECHA À TOA", None, TEAL, CREAM)
    if w == "vaso4":
        n = row["n"]
        return (f"TOQUES: {n}", None) if row["a"] < 3.3 else ("COMEÇOU O JANTAR", None, GOLD, INK)
    return ("TOQUES: 0", None) if row["n"] == 0 else ("TOQUES: 1…", None, RED, CREAM)


EP = dict(
    end=END, title=("A PLANTA QUE", "SABE CONTAR"), counter=counter, fstop=3.6,
    shots=[(0, "vaso", (0.02, 0, 1.75), 4.9, -4, 14), (H1, "vaso", (0.02, 0, 1.85), 4.2, 0, 16), (T_DOIS, "vaso", (0.02, 0, 1.80), 4.6, 4, 14), (T_DOIS, "vaso2", (0.02, 0, 1.85), 4.4, 4, 16, "cut"), (T_POR, "vaso2", (0.02, 0, 1.80), 4.2, -3, 14),
           (T_POR, "vaso3", (0.02, 0, 1.95), 5.6, -4, 10, "cut"), (T_JANTAR, "vaso3", (0.02, 0, 1.90), 5.2, 4, 10), (T_JANTAR, "vaso4", (0.02, 0, 2.0), 5.7, 4, 10, "cut"), (T_FIM, "vaso4", (0.02, 0, 1.98), 5.5, -3, 10),
           (T_FIM, "vaso5", (-0.05, 0, 1.65), 5.8, -4, 10, "cut"), (T_CARD - 0.1, "vaso5", (-0.05, 0, 1.65), 5.6, 3, 10), (T_CARD + 1.2, "vaso5", (0.18, 0, 0.90), 7.8, 0, 8)],
    caps=[(0.0, "A MOSCA POUSOU NA ARMADILHA…"), (H1, "ENCOSTOU NUM PELINHO: UM!", GOLD, INK), (H1 + 2.4, "A PLANTA ESPERA UNS 20 SEGUNDOS"), (8.0, "NINGUÉM TOCOU? ELA ESQUECE", TEAL, CREAM), (T_DOIS, "MAIS UMA VISITA…"), (T_DOIS + S1, "UM…", GOLD, INK), (T_DOIS + S2, "…DOIS! FECHOU", RED, CREAM),
          (T_POR, "MAS POR QUE CONTAR ATÉ DOIS?"), (T_POR + 2.0, "PRA NÃO CAIR NA PEGADINHA DA CHUVA", GOLD, INK), (T_JANTAR, "E ELA CONTINUA CONTANDO…"), (T_JANTAR + 3.2, "PASSOU DE 3: SOLTA O SUCO DIGESTIVO", GOLD, INK), (T_FIM, "SÓ UMA ENCOSTADINHA…"), (T_FIM + 3.4, "VOCÊ ARRISCARIA O SEGUNDO TOQUE?", GOLD, INK)],
    tags=[(H1, 7.7, "one", "1", GOLD, INK, 0, 60), (T_DOIS + S1, T_DOIS + S2 + 0.4, "one", "1", GOLD, INK, 0, 60), (T_DOIS + S2, T_DOIS + S2 + 1.4, "two", "2", RED, CREAM, 0, 66), (T_POR + 1.5, T_POR + 5.2, "one", "1", GOLD, INK, 0, 60), (T_FIM + 1.9, T_CARD, "one", "1", GOLD, INK, 0, 60)],
    card=(T_CARD, [(GOLD, "1 TOQUE: ELA ESPERA", "uns 20 segundos pelo segundo"), (RED, "2 TOQUES: ELA FECHA", "assim uma gota de chuva não engana"), (TEAL, "MAIS DE 3: ELA DIGERE", "só gasta suco se valer a pena")], "PRÓXIMO: POR QUE A BOLA DE GOLFE TEM FURINHOS?"),
    cues=[(0.0, "zip-up.wav", 0.35), (H1, "ding.wav", 0.6), *[(H1 + 0.8 + 0.5 * i, "clink.wav", 0.24) for i in range(9)], (8.0, "slide-down.wav", 0.4), (T_DOIS, "zip-up.wav", 0.35), (T_DOIS + S1, "ding.wav", 0.6), (T_DOIS + S2, "ding.wav", 0.7), (T_DOIS + S2 + 0.2, "clonk_big.wav", 0.75), (T_POR, "rain_short.wav", 0.30), (T_POR + 1.5, "drip.wav", 0.6), (T_POR + 1.55, "ding.wav", 0.5),
          *[(T_JANTAR + 0.8 + 0.75 * k, "ding.wav", 0.5) for k in range(3)], (T_JANTAR + 3.3, "pour_oil.wav", 0.35), (T_FIM + 1.9, "ding.wav", 0.6), (T_FIM + 3.0, "boing.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP97: "Por que o teclado não é A-B-C?" (two stories, nobody is sure). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_ABC, T_SHUF, T_ONE, T_TWO, T_WHO, T_STD, T_NOW, T_CARD = 5.0, 9.6, 12.4, 18.2, 23.4, 27.2, 32.4, 36.8
ROWS = ("QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM")
KW = 0.285
TILT = 0.62


def qw(c):
    for j, row in enumerate(ROWS):
        if c in row:
            return (row.index(c) - (len(row) - 1) / 2) * KW + (0.0, -0.02, -0.12)[j], 1 - j
    raise KeyError(c)


def ab(c):
    k = ord(c) - 65
    n = (9, 9, 8)
    j = 0 if k < 9 else 1 if k < 18 else 2
    i = k - (0, 9, 18)[j]
    return (i - (n[j] - 1) / 2) * KW, 1 - j


def typewriter(name, col, M):
    """An old typewriter, about 1 wide; its keys look at us."""
    dk, cr = M["dark"], mat("keyc", (0.96, 0.92, 0.82), 0.4)
    body = mat("tw_" + name, col, 0.35)
    q = [prism("t0", [(-0.42, 0.0), (0.42, 0.0), (0.42, 0.56), (0.05, 0.56), (-0.10, 0.34), (-0.42, 0.20)], 0.92, body, bevel=0.03, rot=(0, 0, PI / 2))]
    q += [cyl("t1", (0, 0.22, 0.66), 0.095, 1.16, dk, 28, (0, PI / 2, 0)), cyl("t2", (-0.62, 0.22, 0.66), 0.07, 0.08, cr, 20, (0, PI / 2, 0)), cyl("t2", (0.62, 0.22, 0.66), 0.07, 0.08, cr, 20, (0, PI / 2, 0)), box("t3", (0, 0.30, 0.92), (0.66, 0.02, 0.56), M["white"], 0.0)]
    for j in range(3):
        for i in range(8 - j):
            q.append(cyl("t4", ((i - (7 - j) / 2) * 0.105, -0.17 - 0.095 * j, 0.36 - 0.052 * j), 0.040, 0.035, cr, 16))
    return merge(name, q)


def build(st):
    M = st.M
    O = {}
    cream, dark = mat("key", (0.96, 0.92, 0.84), 0.45), mat("board", (0.24, 0.28, 0.36), 0.5)
    steel = mat("steel", (0.62, 0.65, 0.70), 0.28)
    # ---- the big keyboard
    st.set("teclas", 5.8, 4.6, (0.66, 0.54, 0.46), (0.40, 0.60, 0.64))
    O["kb"] = empty("kb", (0, -0.30, 1.15))
    O["kb"].rotation_euler = (TILT, 0, 0)
    box("bd", (0, 0, -0.10), (3.02, 1.12, 0.16), dark, 0.08).parent = O["kb"]
    O["keys"] = {}
    cols = [mat("k%d" % i, c, 0.45) for i, c in enumerate(((0.96, 0.92, 0.84), (0.98, 0.78, 0.30), (0.46, 0.80, 0.78)))]
    for k in range(26):
        c = chr(65 + k)
        g = empty("key" + c, (0, 0, 0), O["kb"])
        b = box("kc", (0, 0, 0.06), (KW * 0.90, 0.30, 0.13), cols[0], 0.035)
        tx = text(c, (0, 0, 0.128), 0.20, M["eye"])
        tx.rotation_euler = (0, 0, 0)
        b.parent = tx.parent = g
        O["keys"][c] = (g, b, tx)
    for x in (-1.2, 1.2):
        box("leg", (x, 0.20, 0.55), (0.12, 0.30, 1.05), dark, 0.03)
    O["you"] = Boneco(M, you=True, s=0.95)
    # ---- story one: the arms get stuck
    st.set("haste", 5.8, 4.6, (0.66, 0.54, 0.46), (0.62, 0.44, 0.40))
    O["arm"] = []
    prism("bs", [(-1.42, 0.0), (1.42, 0.0), (1.42, 0.62), (1.05, 0.92), (-1.05, 0.92), (-1.42, 0.62)], 1.5, mat("twb", (0.20, 0.26, 0.32), 0.35), (0, 0.45, 0.03), bevel=0.05)
    cyl("rl", (0, 0.75, 2.75), 0.26, 2.9, M["dark"], 40, (0, PI / 2, 0))
    box("pp", (0, 0.52, 3.15), (1.7, 0.03, 1.5), M["white"], 0.0)
    O["ink"] = [text(c, (0, 0, 0), 0.34, M["eye"]) for c in "TH"]
    for i, c in enumerate("DSRTHEBNA"):
        g = empty("arm")
        q = [tube("a0", [(0, 0, 0), (0, 0, 1.45)], 0.030, steel), box("a1", (0, -0.02, 1.55), (0.24, 0.14, 0.26), steel, 0.03)]
        tx = text(c, (0, -0.10, 1.55), 0.20, M["eye"])
        tx.rotation_euler = (PI / 2, 0, 0)
        for o in q + [tx]:
            o.parent = g
        O["arm"].append((g, (i - 4) / 4))
    O["bang"] = [prism("bg", [(-0.03, 0.0), (0.03, 0.0), (0.0, 0.24)], 0.03, mat("bang", (1.0, 0.80, 0.24), 0.3, emit=(1.0, 0.7, 0.1), strength=0.5), bevel=0.004) for _ in range(9)]
    # ---- story two: the telegraph
    st.set("tele", 5.8, 4.6, (0.66, 0.54, 0.46), (0.34, 0.48, 0.60))
    box("stp", (-0.02, 0.62, 0.045), (0.95, 0.60, 0.08), M["shelf"], 0.02)                      # he stands on a low step
    box("tb", (0, -0.05, 0.52), (2.5, 0.9, 0.12), mat("tab", (0.58, 0.38, 0.24), 0.5), 0.03)
    for x in (-1.1, 1.1):
        for y in (-0.40, 0.30):
            box("tl", (x, y, 0.25), (0.11, 0.11, 0.46), mat("tab", (0.58, 0.38, 0.24), 0.5), 0.02)
    brass = mat("brass", (0.92, 0.70, 0.30), 0.25)
    box("k0", (0.50, 0.18, 0.61), (0.72, 0.34, 0.06), mat("tabd", (0.32, 0.20, 0.14), 0.4), 0.02)
    box("k1", (0.64, 0.18, 0.68), (0.08, 0.16, 0.12), brass, 0.02)
    O["lev"] = join("lev", [box("l0", (-0.04, 0, 0), (0.66, 0.06, 0.05), brass, 0.01), cyl("l1", (-0.34, 0, 0.07), 0.085, 0.08, M["dark"], 24)], (0.64, 0.18, 0.77))
    O["tel"] = Boneco(M, 4, 2, 0, 2, s=1.45)
    O["cap"] = join("cap", [lathe("c0", [(0.0, 0.13), (0.23, 0.12), (0.26, 0.05), (0.25, 0.0), (0.0, 0.0)], mat("capg", (0.22, 0.42, 0.36), 0.6), seg=36), box("c1", (0, -0.29, 0.01), (0.34, 0.16, 0.02), mat("capg", (0.22, 0.42, 0.36), 0.6), 0.01)])
    dotm = mat("dotm", (1.0, 0.82, 0.30), 0.3, emit=(1.0, 0.7, 0.15), strength=0.5)
    O["dit"] = [cyl("dt", (0, 0, 0), 0.075, 0.05, dotm, 24, (PI / 2, 0, 0)) if k in "0" else box("ds", (0, 0, 0), (0.34, 0.05, 0.12), dotm, 0.03) for k in "0110100110"]
    O["let"] = [text(c, (0, 0, 0), 0.42, M["white"]) for c in "QWE"]
    # ---- who is right?
    st.set("duvida", 5.8, 4.6, (0.66, 0.54, 0.46), (0.52, 0.42, 0.58))
    O["you2"] = Boneco(M, you=True, s=1.6)
    O["sg"] = [join("sg", [box("s0", (0, 0, 0), (1.02, 0.07, 0.74), m, 0.05), box("s1", (0, 0.05, -0.62), (0.08, 0.06, 0.62), M["dark"], 0.01), t_]) for m, t_ in ((mat("sr", (0.92, 0.36, 0.28), 0.4), text("1", (0, -0.05, 0), 0.52, M["white"])), (mat("sb", (0.26, 0.56, 0.80), 0.4), text("2", (0, -0.05, 0), 0.52, M["white"])))]
    for g in O["sg"]:
        for c in g.children:
            if c.type in ("FONT",) or c.name.startswith("text"):
                c.rotation_euler = (PI / 2, 0, 0)
    O["q"] = [text("?", (0, 0, 0), 0.46, mat("qm", (1.0, 0.84, 0.32), 0.4)) for _ in range(4)]
    # ---- the makers join: all the same
    st.set("fabrica", 5.8, 4.6, (0.66, 0.54, 0.46), (0.88, 0.66, 0.42))
    O["tw"] = [typewriter("tw%d" % i, c, M) for i, c in enumerate(((0.22, 0.24, 0.28), (0.62, 0.22, 0.20), (0.20, 0.42, 0.40), (0.26, 0.34, 0.56), (0.48, 0.34, 0.22)))]
    shelf = mat("degrau", (0.50, 0.34, 0.22), 0.5)                       # two wooden steps for the machines at the back
    box("dg1", (0, 0.13, 0.29), (2.90, 1.00, 0.52), shelf, 0.03)
    box("dg2", (0, 1.13, 0.765), (2.90, 1.00, 1.47), shelf, 0.03)
    O["wd"] = [text("QWERTY", (0, 0, 0), 0.15, M["eye"]) for _ in O["tw"]]
    # ---- now
    st.set("agora", 5.8, 4.6, (0.66, 0.54, 0.46), (0.40, 0.60, 0.64))
    O["you3"] = Boneco(M, you=True, s=1.45)
    ph = [box("p0", (0, 0, 0), (1.30, 0.12, 2.30), M["dark"], 0.10), box("p1", (0, -0.065, 0.02), (1.16, 0.02, 2.06), mat("scr", (0.90, 0.95, 0.98), 0.3), 0.0)]
    kc = mat("kc", (0.80, 0.86, 0.90), 0.4)
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        x, r = qw(c)
        k = 1.08 / (10 * KW)
        ph.append(box("p2", (x * k, -0.085, -0.62 + 0.21 * r), (0.095, 0.02, 0.17), kc, 0.008))
        tx = text(c, (x * k, -0.10, -0.62 + 0.21 * r), 0.115, M["eye"])
        tx.rotation_euler = (PI / 2, 0, 0)
        ph.append(tx)
    ph += [box("p3", (0.08, -0.085, 0.55), (0.86, 0.02, 0.24), mat("bub1", (0.36, 0.76, 0.72), 0.4), 0.02), box("p3", (-0.14, -0.085, 0.22), (0.74, 0.02, 0.24), M["white"], 0.02)]
    O["ph"] = join("ph", ph)
    return O


WALK = "HUMCASBE"


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "teclas":
        # where every key is: qwerty -> a b c -> qwerty
        press, on = None, None
        if t < T_ABC:
            step = 0.62
            i = int(t / step)
            on = WALK[i % len(WALK)]
            nx = WALK[(i + 1) % len(WALK)]
            f = min(1.0, max(0.0, (t - i * step - 0.24) / (step - 0.24)))
            press = on if f <= 0 else None
        for k, (c, (g, b, tx)) in enumerate(O["keys"].items()):
            q0, q1 = qw(c), ab(c)
            u = smooth((t - T_ABC - 0.025 * k) / 0.9)
            v = smooth((t - T_SHUF - 0.03 * ((k * 7) % 26)) / 1.1)
            x, r = lerp(q0[0], q1[0], u), lerp(q0[1], q1[1], u)
            x, r = lerp(x, q0[0], v), lerp(r, q0[1], v)
            up = S(PI * u) * 0.35 + S(PI * v) * (0.35 + 0.4 * ((k * 5) % 26) / 26)
            wv = 0.05 * max(0.0, 1 - abs((t - T_ABC - 1.8) * 12 - k) / 2.5) if T_ABC + 1.6 < t < T_SHUF else 0.0
            g.location = (x, 0.34 * r, (-0.055 if press == c else 0.0) + up + wv)
            g.rotation_euler = (0, 0, S(PI * v) * (0.8 if k % 2 else -0.8))
            show(tx, True)
        Mk = T((0, -0.30, 1.15)) @ R(TILT, 4, "X")
        if t < T_ABC:
            a, b = qw(on), qw(nx)
            p0, p1 = Mk @ V((a[0], 0.34 * a[1], 0.10)), Mk @ V((b[0], 0.34 * b[1], 0.13))
            p = p0.lerp(p1, smooth(f)) + V((0, 0, 0.42 * S(PI * f)))
            face = math.atan2(p1.x - p0.x, 0.6) if f > 0 else 0.25 * S(t * 9)
            O["you"].set(tuple(p), face * 0.7, armL=(0.4 + 1.6 * S(PI * f), 0.5), armR=(0.4 + 1.6 * S(PI * f), 0.5), look=(0.3 * S(t * 5), -0.25), mouth="o", brow=-0.6, legs=(0.5 * S(PI * f), -0.4 * S(PI * f)), t=t)
        else:
            k = smooth((t - T_ABC) / 0.5)
            j = t > T_SHUF
            O["you"].set((lerp(0.3, 1.02, k), lerp(-0.4, -1.15, k), lerp(1.3, 0.03, k) + 0.5 * S(PI * k)), -0.35, armL=(0.4, 0.3) if not j else (2.6, 0.5), armR=(0.4, 0.3) if not j else (2.6, 0.5), look=(0.35, 0.25), mouth="smile" if not j else "o", brow=0.0 if not j else 1.0, t=t)
        return {"pts": {}}
    if w == "haste":
        a = t - T_ONE
        c = a % 2.9
        # T goes up; H starts too early and they meet
        up = {3: smooth(c / 0.42) * (1 - smooth((c - 2.3) / 0.45)), 4: smooth((c - 0.12) / 0.42) * (1 - smooth((c - 2.18) / 0.45))}
        jam = 0.45 < c < 2.3
        for i, (g, u) in enumerate(O["arm"]):
            f = up.get(i, 0.0)
            lim = {3: 0.80, 4: 0.66}.get(i, 0.0)          # H stops in front of T, half over it: they touch, they never share a place
            f = min(f, lim) if lim else 0.0
            sh = 0.012 * S(t * 60 + i) if jam and i in up else 0.0
            fan = u * 0.95 * (1 - f)
            g.location = (0.95 * u * (1 - 0.0) * 0.9, lerp(-0.42, 0.10, 0.0), 0.98)
            g.matrix_basis = T((0.86 * u, -0.05, 0.98)) @ R(fan - 0.70 * f * u * 4 * 0.55 * (1 if i in up else 0) + sh, 4, "Y") @ R(lerp(1.12, 0.05, f), 4, "X")
            show(g, True)
        for i, o in enumerate(O["bang"]):
            e = (c - 0.45) / 0.5
            an = PI * (i / 8) - PI / 2
            put(o, (0.10 + (0.25 + 0.35 * e) * S(an), -0.45, 2.45 + (0.25 + 0.35 * e) * C(an)), (0, an, 0), 1.2 * (1 - e) if 0 < e < 1 else 0.0)
        for i, o in enumerate(O["ink"]):
            put(o, (-0.18 + 0.36 * i, 0.48, 3.12), (PI / 2, 0, 0), 0.0)
        return {"pts": {"j": (0.1, -0.6, 3.02)}, "jam": jam or a > 2.9}
    if w == "tele":
        a = t - T_TWO
        pat = "0110100110"
        c = a * 3.2
        i = int(c)
        dn = 1.0 if (c - i) < (0.35 if pat[i % 10] == "0" else 0.75) else 0.0
        O["lev"].rotation_euler = (0, -0.085 * dn, 0)
        Y = O["tel"].set((-0.02, 0.62, 0.10), 0.0, armL=(0.72, 0.0), armR=(1.50 - 0.066 * dn, -0.05), look=(0.12, -0.18), mouth="smile", t=t, arrow=False)
        O["cap"].matrix_basis = Y.M @ Y.B @ Y.H @ T((0, 0, 0.395)) @ cena.Matrix.Diagonal((1.0, 1.0, 1.0, 1))
        for k, o in enumerate(O["dit"]):
            u = (c - k) / 9.0
            u = u % (10 / 9.0) if u > 0 else -1
            put(o, (0.55 + 0.62 * S(PI * min(1.0, 0.95 * u)) - 0.5 * u * u, -0.40, 1.05 + 2.0 * u), None, 1.05 * min(1.0, 6 * u) * (1 - smooth((u - 0.75) / 0.25)) if 0 < u < 1 else 0.0)
        for k, o in enumerate(O["let"]):
            put(o, (-0.62 + 0.62 * k, -0.30, 3.02 + 0.05 * S(t * 3 + k)), (PI / 2, 0, 0), 1.1 * pop(a, 1.9 + 0.7 * k, 0.35))
        return {"pts": {}, "a": a}
    if w == "duvida":
        a = t - T_WHO
        sh = 0.10 * abs(S(a * 3.0))
        O["you2"].set((0, -0.05, 0.03 + 0.0), 0.0, armL=(1.35, 0.85), armR=(1.35, 0.85), squash=1 + 0.02 * S(t * 6), tilt=0.16 * S(a * 2.0), look=(0.45 * S(a * 2.0), 0.1), mouth="flat", brow=1.0, t=t, arrow=False)
        for i, o in enumerate(O["sg"]):
            put(o, ((-0.98, 0.98)[i], -0.30, 1.30 + 0.09 * S(a * 4 + PI * i)), (0, 0.08 * S(a * 4 + PI * i), 0), 0.82 * pop(a, 0.1 + 0.25 * i, 0.35))
        for i, o in enumerate(O["q"]):
            put(o, (-0.75 + 0.5 * i, -0.2, 2.42 + 0.12 * S(t * 3 + i * 1.4)), (PI / 2, 0.2 * S(t * 2 + i), 0), pop(a, 0.5 + 0.12 * i, 0.3))
        return {"pts": {"a": (-0.98, -0.5, 1.86), "b": (0.98, -0.5, 1.86)}, "sh": sh}
    if w == "fabrica":
        a = t - T_STD
        pos = ((0.0, -0.75, 0.03, 1.25), (-0.80, 0.15, 0.55, 1.05), (0.80, 0.15, 0.55, 1.05), (-0.78, 1.10, 1.50, 1.0), (0.78, 1.10, 1.50, 1.0))
        for i, (o, wd, (x, y, z, s)) in enumerate(zip(O["tw"], O["wd"], pos)):
            k = pop(a, 0.10 + 0.28 * i, 0.35)
            hop = 0.05 * abs(S(t * 5 + i))
            put(o, (x, y, z + hop), None, s * k)
            put(wd, (x, y + 0.18 * s, z + hop + 1.02 * s), (PI / 2, 0, 0), s * pop(a, 0.5 + 0.28 * i, 0.3))
        return {"pts": {}, "y": 1878 + 148 * smooth((a - 2.4) / 1.8), "a": a}
    if w == "agora":
        a = t - T_NOW
        put(O["ph"], (0.62, 0.15, 1.55 + 0.03 * S(t * 2)), (0, 0.03 * S(t * 1.5), -0.12), 0.98)
        tap = abs(S(t * 8)) if a < 2.0 else 0.0
        O["you3"].set((-0.62, -0.35, 0.03), 0.5 if a < 2.2 else 0.0, armR=(1.55 + 0.3 * tap, -0.05) if a < 2.2 else (1.35, 0.85), armL=(0.3, 0.2) if a < 2.2 else (1.35, 0.85), look=(0.1, 0.15), mouth="smile" if a < 2.2 else "o", brow=1.0 * (a > 2.2), tilt=0.10 * S(a * 2) * (a > 2.2), t=t)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "teclas":
        return ("CADÊ O A-B-C?", None, GOLD, INK) if t < T_ABC else ("QUASE EM ORDEM", "AS PRIMEIRAS MÁQUINAS", CREAM, INK) if t < T_SHUF else ("EMBARALHOU!", "PATENTE DE 1878", RED, CREAM)
    if w == "haste":
        return ("HISTÓRIA 1", None, RED, CREAM) if not row["jam"] else ("ENROSCOU!", "HISTÓRIA 1", RED, CREAM)
    if w == "tele":
        return ("HISTÓRIA 2", None, (62, 140, 214), CREAM)
    if w == "duvida":
        return ("NINGUÉM TEM CERTEZA", None, GOLD, INK, 56)
    if w == "fabrica":
        return ("ANO: 1893", "AS GRANDES FÁBRICAS SE JUNTAM", CREAM, INK) if row["a"] < 2.4 else (f"{row['y']:.0f}", "E CONTINUA IGUAL", GOLD, INK)
    return ("QUASE 150 ANOS", None) if row["a"] < 2.2 else ("SIM OU NÃO?", None, GOLD, INK)


EP = dict(
    end=END, title=("POR QUE O TECLADO", "NÃO É A-B-C?"), counter=counter, fstop=3.2,
    shots=[(0, "teclas", (0, -0.2, 1.45), 5.9, -5, 14), (T_ABC, "teclas", (0, -0.2, 1.45), 5.6, 3, 16), (T_ONE, "teclas", (0, -0.2, 1.42), 5.5, -3, 18), (T_ONE, "haste", (0, 0, 2.02), 5.3, -4, 5, "cut"), (T_TWO, "haste", (0, 0, 2.10), 4.7, 4, 5), (T_TWO, "tele", (0, 0, 1.72), 5.3, -5, 7, "cut"), (T_WHO, "tele", (0, 0, 1.72), 5.0, 4, 7),
           (T_WHO, "duvida", (0, 0, 1.45), 5.1, -3, 5, "cut"), (T_STD, "duvida", (0, 0, 1.45), 4.8, 3, 5), (T_STD, "fabrica", (0, 0, 1.45), 5.3, -4, 11, "cut"), (T_NOW, "fabrica", (0, 0, 1.45), 5.0, 4, 11), (T_NOW, "agora", (0, 0, 1.50), 4.9, -4, 5, "cut"), (T_CARD - 0.1, "agora", (0, 0, 1.50), 4.7, 3, 5), (T_CARD + 1.2, "agora", (0, 0, 0.95), 7.6, 3, 5)],
    caps=[(0.0, "QUEM FEZ ESSA BAGUNÇA?"), (2.4, "POR QUE NÃO EM ORDEM?", GOLD, INK), (T_ABC, "NO COMEÇO, ERA QUASE ASSIM"), (T_SHUF, "AÍ TROCARAM TUDO DE LUGAR", RED, CREAM), (T_ONE, "DIZEM: AS HASTES ENROSCAVAM"), (T_ONE + 3.0, "ENTÃO SEPARARAM AS LETRAS"), (T_TWO, "OU: FOI PRO TELÉGRAFO", (62, 140, 214), CREAM), (T_TWO + 2.6, "PEDIDO DE QUEM OUVIA MORSE"), (T_WHO, "QUAL É A VERDADEIRA?"), (T_WHO + 1.8, "ATÉ HOJE DISCUTEM ISSO", GOLD, INK), (T_STD, "DEPOIS, TODAS FICARAM IGUAIS"), (T_STD + 2.6, "E NINGUÉM MAIS MUDOU", GOLD, INK), (T_NOW, "ESTÁ AÍ NO SEU CELULAR"), (T_NOW + 2.2, "VOCÊ TROCARIA AGORA?", GOLD, INK)],
    tags=[(T_WHO + 0.4, T_STD, "a", "HASTES", RED, CREAM, 0, 38), (T_WHO + 0.7, T_STD, "b", "TELÉGRAFO", (62, 140, 214), CREAM, 0, 38)],
    card=(T_CARD, [(TEAL, "AS PRIMEIRAS ERAM QUASE A-B-C", "o QWERTY veio na patente de 1878"), (RED, "HASTES OU TELÉGRAFO?", "ninguém tem certeza do motivo"), (GOLD, "VIROU PADRÃO EM 1893", "e está no seu celular até hoje")], "PRÓXIMO: O BICHO QUE SOBREVIVE NO ESPAÇO"),
    cues=[(0.1, "puff.wav", 0.25), *[(0.62 * i, "clonk.wav", 0.32) for i in range(1, 8)], (2.4, "ding.wav", 0.3), (T_ABC, "zip-up.wav", 0.4), *[(T_ABC + 1.8 + 0.083 * i, "clink.wav", 0.12) for i in range(26)], (T_SHUF, "power-up.wav", 0.35), *[(T_SHUF + 0.2 * i, "clink.wav", 0.25) for i in range(6)], *[(T_ONE + 2.9 * i + 0.45, "clonk_big.wav", 0.45) for i in range(2)], *[(T_ONE + 2.9 * i + 0.5, "squeak.wav", 0.35) for i in range(2)], *[(T_TWO + i / 3.2, "clink.wav", 0.3) for i in range(16)], *[(T_TWO + 1.9 + 0.7 * i, "ding.wav", 0.25) for i in range(3)], (T_WHO + 0.1, "clonk.wav", 0.4), (T_WHO + 0.35, "clonk.wav", 0.4), (T_WHO + 1.8, "boing.wav", 0.35), *[(T_STD + 0.1 + 0.28 * i, "clonk.wav", 0.4) for i in range(5)], (T_STD + 2.4, "power-up.wav", 0.3), *[(T_NOW + 0.2 * i, "clink.wav", 0.2) for i in range(9)], (T_NOW + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

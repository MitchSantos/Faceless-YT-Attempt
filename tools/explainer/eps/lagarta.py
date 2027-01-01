"""CuboLab EP134: "A mariposa lembra de quando era lagarta?" (a smell learned before the change). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from bichos import Moth, Worm, crawl  # noqa: E402

END = 42.0
T_GUESS, T_SOUP, T_TEST, T_LEARN, T_WAIT, T_FLY, T_COUNT, T_LATE, T_ASK, T_CARD = 3.6, 7.4, 11.2, 14.4, 18.4, 21.4, 25.4, 29.2, 32.8, 36.8


def leaf(name, m, L=1.0, w=0.42):
    n = 14
    vs, fs = [], []
    for k in range(n + 1):
        u = k / n
        r = w * math.sin(PI * min(1, u ** 0.85)) ** 0.8 + 0.004
        z = 0.10 * math.sin(PI * u)
        vs += [(L * u, -r, z - 0.05 * r), (L * u, 0, z), (L * u, r, z - 0.05 * r)]
    for k in range(n):
        a = 3 * k
        fs += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
    o = mesh(name, vs, fs, m)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.022
    return o


def flask(name, m):
    """A Y of glass, seen from above-front: a stem and two arms, a little room at the end of each arm."""
    return join(name, [tube("y0", [(0, 0, 0.0), (0, 0, 1.0)], 0.24, m), tube("y1", bez([(0, 0, 0.95), (-0.20, 0, 1.25), (-0.78, 0, 1.78)], 10), 0.23, m), tube("y2", bez([(0, 0, 0.95), (0.20, 0, 1.25), (0.78, 0, 1.78)], 10), 0.23, m), ball("y3", (-0.88, 0, 1.95), 0.40, m, 32), ball("y4", (0.88, 0, 1.95), 0.40, m, 32)])


def build(st):
    M = st.M
    O = {}
    gl = [mat("lfm%d" % i, c, 0.75) for i, c in enumerate(((0.36, 0.62, 0.28), (0.46, 0.72, 0.34)))]
    tw = mat("twig", (0.48, 0.34, 0.22), 0.9)
    # ---- on the twig
    st.set("galho", 5.8, 4.6, (0.50, 0.64, 0.36), (0.66, 0.82, 0.80))
    tube("tg", bez([(-2.6, 0.3, 1.05), (-1.2, 0.2, 1.25), (0.2, 0.2, 1.22), (1.4, 0.3, 1.42), (2.6, 0.4, 1.40)], 30), 0.085, tw)
    for i, (x, z, a, s) in enumerate(((-1.2, 1.20, 2.3, 0.9), (-0.55, 1.26, 1.9, 0.75), (0.95, 1.36, 0.6, 1.0), (1.5, 1.44, -0.4, 0.9), (0.0, 1.20, -2.6, 0.8))):
        o = leaf("lf", gl[i % 2], 1.0 * s)
        o.location, o.rotation_euler = (x, 0.42, z), (0.5, -a, 0)
    O["w"] = Worm(M)
    O["pu"] = join("pupa", [lathe("p0", [(0.0, -0.46), (0.10, -0.40), (0.18, -0.20), (0.21, 0.02), (0.19, 0.22), (0.10, 0.36), (0.0, 0.40)], mat("pup", (0.62, 0.42, 0.22), 0.4), seg=32), *[ring("p1", (0, 0, z), r, 0.018, mat("pup2", (0.48, 0.31, 0.16), 0.5), seg=32) for z, r in ((-0.26, 0.165), (-0.14, 0.195), (-0.02, 0.212), (0.10, 0.210))], tube("p2", [(0, 0, 0.38), (0, 0, 0.56)], 0.022, M["white"])])
    O["m"] = Moth(M, (0.90, 0.72, 0.46), (0.62, 0.30, 0.18), n="l")
    # ---- what goes on inside
    st.set("sopa", 5.8, 4.6, (0.86, 0.70, 0.50), (0.38, 0.30, 0.44))
    O["cas"] = lathe("cs", [(0.68 * math.sin(math.pi * k / 24) ** 0.75, -1.35 + 2.63 * (1 - math.cos(math.pi * k / 24)) / 2) for k in range(25)], glass("casm", (0.86, 0.62, 0.34), 0.30), (0, 0, 1.75), 48)
    rr = random.Random(5)
    O["sp"] = [ball("sp", (0, 0, 0), rr.uniform(0.09, 0.17), mat("sp%d" % (i % 3), ((0.56, 0.78, 0.32), (0.98, 0.80, 0.28), (0.94, 0.66, 0.42))[i % 3], 0.4), 18) for i in range(40)]
    O["mb"] = join("mbr", [blob("m0", (s * 0.075, 0, 0), (0.12, 0.10, 0.13), mat("brain", (0.96, 0.62, 0.64), 0.6), 20) for s in (-1, 1)])
    O["m2"] = Moth(M, (0.90, 0.72, 0.46), (0.62, 0.30, 0.18), n="l")
    # ---- the test
    st.set("teste", 5.8, 4.8, (0.84, 0.84, 0.82), (0.36, 0.54, 0.58))
    O["ypl"] = flask("ypl", glass("yg", (0.78, 0.92, 0.95), 0.15))
    O["ypl"].location = (0, 0, 0.62)
    box("sd", (0, 0.10, 0.325), (0.9, 0.6, 0.59), mat("sdm", (0.94, 0.93, 0.90), 0.6), 0.05)
    O["sm"] = [blob("sm", (0, 0, 0), (0.10, 0.07, 0.09), mat("smell", (0.66, 0.38, 0.78), 0.6), 14) for _ in range(12)]
    O["w2"] = Worm(M, r=0.105)
    O["m3"] = Moth(M, (0.90, 0.72, 0.46), (0.62, 0.30, 0.18), n="l")
    no = mat("nor", (0.92, 0.22, 0.20), 0.4)
    O["x"] = [box("n0", (0, 0, 0), (0.10, 0.07, 0.62), no, 0.02) for _ in (0, 1)]
    # ---- eight out of ten
    st.set("dez", 5.8, 4.8, (0.90, 0.80, 0.62), (0.28, 0.42, 0.52))
    O["ten"] = [Moth(M, (0.90, 0.72, 0.46), (0.62, 0.30, 0.18), n="l") for _ in range(10)]
    O["puff"] = [blob("pf", (0, 0, 0), (0.26, 0.20, 0.22), mat("smell", (0.66, 0.38, 0.78), 0.6), 18) for _ in range(5)]
    O["wa"], O["wb"] = Worm(M, r=0.115), Worm(M, r=0.115)
    O["st"] = [tube("ts", bez([(x - w, 0.0, z - 0.02), (x - 0.3 * w, 0, z + 0.02), (x + 0.4 * w, 0, z - 0.01), (x + w, 0, z + 0.03)], 12), r, tw) for x, z, w, r in ((-0.62, 1.74, 0.50, 0.028), (0.25, 0.77, 0.85, 0.045))]
    O["you"] = Boneco(M, you=True, s=1.1)
    return O


STEM = [(0, 0, 0.70), (0, 0, 1.45), (0.0, 0, 1.62)]


def way(u, side):
    """From the foot of the Y into the room on one side (-1 the smell, +1 fresh air)."""
    P = bez([(0, 0, 0.68), (0, 0, 1.20), (0.0, 0, 1.62), (side * 0.32, 0, 1.98), (side * 0.80, 0, 2.42), (side * 0.90, 0, 2.52)], 40)
    j = max(0.0, min(39.99, u * 40))
    return V(P[int(j)]).lerp(V(P[int(j) + 1]), j % 1)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "galho":
        y = t - T_ASK
        wt = t - T_WAIT
        if y > 0 or (t > T_WAIT and t < T_FLY):
            wv = False
        else:
            wv = t < 4.2
        x = -0.10 + 0.20 * t
        P = [(p[0], 0.12, 1.36 + 0.03 * S(p[0] * 2) + p[2]) for p in crawl(t, x, 0.0)]
        O["w"].set(P, 0.35 + 0.2 * S(t * 2), 1.0, wv)
        k = pop(t, 4.2, 0.4) if t < T_SOUP else 1.0 if (0 < wt and t < T_FLY) else 0.0
        hatch = wt - 2.0 if 0 < wt else -1
        put(O["pu"], (0.25, 0.05, 0.72), (0, 0.10 * S(t * (9 if hatch > -1.0 and wt > 0 else 2)), 0), k)
        if y > 0:
            O["m"].set(T((0.10, -0.55, 1.72 + 0.10 * S(t * 2.4))) @ R(0.25 * S(t * 1.1), 4, "Z") @ R(-0.95, 4, "X"), 1.55, t * 0.55)
        elif hatch > 0:
            O["m"].set(T((0.25, -0.45, 0.80 + 0.75 * smooth(hatch / 0.9))) @ R(0.3 * S(t * 3), 4, "Z") @ R(-0.9, 4, "X"), 1.35 * smooth(hatch / 0.5), t * 0.7)
        else:
            O["m"].set((0, 0, -9), 0.0, t)
        return {"pts": {"l": (0.0, -0.4, 1.82), "p": (0.80, -0.3, 0.80), "m": (0.10, -0.6, 2.42)}, "g": t - T_GUESS, "wt": wt, "y": y}
    if w == "sopa":
        a = t - T_SOUP
        k = smooth((a - 0.2) / 1.4) * (1 - smooth((a - 2.6) / 1.0))
        for i, o in enumerate(O["sp"]):
            r3 = random.Random(i)
            an, rad, z = r3.uniform(0, 2 * PI), 0.42 * r3.random() ** 0.5, r3.uniform(-0.85, 0.80)
            row = V((0.20 * S(2.6 * i), 0.0, -0.95 + 1.85 * (i % 9) / 8))                       # first it is still a caterpillar
            soup = V((rad * C(an + 0.8 * t) * (1 - 0.35 * abs(z)), rad * 0.6 * S(an + 0.8 * t), z + 0.12 * S(t * 1.7 + i)))
            p = row.lerp(soup, smooth((a - 0.2) / 1.2))
            put(o, tuple(p + V((0, 0, 1.75))), None, 1 - 0.75 * smooth((a - 2.5) / 0.9))
        put(O["mb"], (0, -0.36, 2.28 + 0.05 * S(t * 2)), None, 1.5 * pop(a, 1.6, 0.4))
        O["m2"].set((0, 0, -9), 0.0, t)
        return {"pts": {"s": (0.0, -0.6, 0.92), "b": (0.66, -0.6, 2.62)}, "a": a}
    if w == "teste":
        a, l, f = t - T_TEST, t - T_LEARN, t - T_FLY
        moth = f > 0
        for i, o in enumerate(O["sm"]):
            r3 = random.Random(i)
            an = t * 0.9 + 2.39 * i
            on = pop(a, 0.8 + 0.06 * i, 0.3) if not moth else 1.0
            put(o, (-0.88 + 0.24 * C(an) * (0.4 + 0.6 * r3.random()), 0.02 + 0.12 * S(an), 2.57 + 0.24 * S(an * 1.1 + i)), None, on)
        if not moth:                                              # the caterpillar: tries the smell, does not like it, turns round, next time straight to the right
            if l < 0:
                u = 0.05 + 0.10 * smooth(a / 3)
                hd = [way(max(0.0, u - 0.030 * i), -1) for i in range(9)]
            elif l < 2.0:
                u = lerp(0.15, 0.62, smooth(l / 1.2)) - 0.42 * smooth((l - 1.4) / 0.5)
                hd = [way(max(0.0, u - 0.030 * i), -1) for i in range(9)]
            else:
                u = lerp(0.20, 0.93, smooth((l - 2.0) / 1.7))
                hd = [way(max(0.0, u - 0.030 * i), 1) for i in range(9)]
            hd = [tuple(p + V((0.03 * S(5 * t - 0.9 * i), -0.05, -0.035 * i * (1 - smooth((p.z - 0.68) / 0.40))))) for i, p in enumerate(hd)]
            O["w2"].set(hd, 0.0, 1.0, True)
            O["m3"].set((0, 0, -9), 0.0, t)
        else:
            O["w2"].set([(0, 0, -9)] * 9, 0.0, 1.0, False)
            if f < 1.9:
                u = lerp(0.0, 0.60, smooth(f / 1.3)) - 0.24 * smooth((f - 1.45) / 0.4)
                p = way(u, -1 if f > 0.6 else -1)
            else:
                p = way(lerp(0.36, 0.95, smooth((f - 1.9) / 1.2)), 1)
            O["m3"].set(T(tuple(p + V((0, -0.10, 0.04 * S(t * 7))))) @ R(0.3 * S(t * 2), 4, "Z") @ R(-1.0, 4, "X"), 0.62, t * 0.8)
        kx = (pop(l, 1.3, 0.25) if l < 3.9 else 0.0) if not moth else pop(f, 1.45, 0.25)
        for i, o in enumerate(O["x"]):
            put(o, (-0.88, -0.50 - 0.02 * i, 2.57), (0, PI / 4 if i else -PI / 4, 0), kx)
        return {"pts": {"s": (-0.98, -0.5, 2.02), "a": (0.98, -0.5, 2.02)}, "a": a, "l": l, "f": f}
    if w == "dez":
        c, l = t - T_COUNT, t - T_LATE
        for i, o in enumerate(O["puff"]):
            put(o, (-0.80 + 0.17 * C(2 * PI * i / 5 + t * 0.7), 0.10, 2.10 + 0.26 * S(2 * PI * i / 5 + t * 0.7)), None, 1.0 if l < 0 else 0.0)
        for i, m in enumerate(O["ten"]):
            g = smooth((c - 0.20 - (0.22 * (2 - i // 3) + 0.05 * (i % 3) if i < 8 else 0.75)) / 0.8)          # they come down from above, the lowest row first
            if i < 8:
                e = V((0.02 + 0.47 * (i % 3), -0.05 - 0.02 * i, 2.75 - 0.50 * (i // 3)))
            else:
                e = V((-0.80 + 0.40 * (i - 8.5), -0.40, 2.16 - 0.14 * (i - 8)))
            s0 = e + V((0.25 if i < 8 else -0.2, 0.0, 2.3))
            p = s0.lerp(e, g) + V((0, 0, 0.05 * S(t * 3 + i)))
            m.set(T(tuple(p)) @ R(0.3 * S(t * 1.3 + i), 4, "Z") @ R(-1.05, 4, "X"), 0.40 if l < 0 else 0.0, t * 0.7 + i * 0.1)
        on = l > 0
        O["wa"].set([(p[0], 0.0, 1.835 + p[2]) for p in crawl(t, -0.30, 0.0, 0.078, 0.025)], 0.3, 0.52, on)
        O["wb"].set([(p[0], 0.0, 1.30 + p[2] - 0.35) for p in crawl(t, 0.86, 0.0, 0.15, 0.05)], 0.3, 1.0, on)
        show(O["st"], on)
        O["you"].set((0.90, -0.75, 0.03), -0.35, s=1.0 if l < 0 else 0.0, armL=(1.6, 0.1), armR=(0.2, 0.1), look=(-0.2, 0.35), mouth="o", brow=0.7, t=t, arrow=True)
        n = max(0, min(8, int((c - 0.6) / 0.16)))
        return {"pts": {"y": (-0.60, -0.3, 2.18), "o": (0.30, -0.3, 1.40)}, "c": c, "l": l, "n": n}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "galho":
        if row["y"] > 0:
            return ("SUA 1ª LEMBRANÇA?", None, GOLD, INK, 58)
        if row["wt"] > 0:
            return ("SEMANAS DEPOIS…", None, CREAM, INK, 58)
        return ("LAGARTA", None, CREAM, INK) if t < 4.2 else ("FECHOU A PORTA", None, GOLD, INK, 58)
    if w == "sopa":
        return ("O CORPO SE DESMONTA", None, RED, CREAM, 54) if row["a"] < 1.8 else ("E A MEMÓRIA?", None, GOLD, INK, 60)
    if w == "teste":
        if row["f"] > 0:
            return ("MESMO CHEIRO, CORPO NOVO", None, GOLD, INK, 46)
        return ("O TESTE DE 2008", None, CREAM, INK, 58) if row["l"] < 0 else ("CHEIRO RUIM: FUGIU", None, RED, CREAM, 54)
    return (f"{row['n']} DE 10 FUGIRAM", "CERCA DE 77%", TEAL, CREAM, 58) if row["l"] < 0 else ("SÓ AS MAIS VELHAS", None, CREAM, INK, 58)


EP = dict(
    end=END, title=("A MARIPOSA LEMBRA", "DE QUANDO ERA LAGARTA?"), counter=counter, fstop=3.3,
    shots=[(0, "galho", (0.0, 0, 1.45), 4.3, -4, 8), (T_SOUP, "galho", (0.15, 0, 1.15), 3.6, 4, 7), (T_SOUP, "sopa", (0, 0, 1.75), 4.6, -4, 5, "cut"), (T_TEST, "sopa", (0, 0, 1.75), 4.1, 4, 5), (T_TEST, "teste", (0, 0, 1.72), 4.7, -4, 6, "cut"), (T_WAIT, "teste", (0, 0, 1.75), 4.4, 4, 6), (T_WAIT, "galho", (0.15, 0, 1.25), 3.9, -4, 7, "cut"), (T_FLY, "galho", (0.15, 0, 1.35), 3.8, 3, 7),
           (T_FLY, "teste", (0, 0, 1.75), 4.6, 4, 6, "cut"), (T_COUNT, "teste", (0, 0, 1.75), 4.4, -4, 6), (T_COUNT, "dez", (0, 0, 1.70), 4.7, -3, 6, "cut"), (T_LATE, "dez", (0, 0, 1.70), 4.5, 3, 6), (T_LATE, "dez", (0.05, 0, 1.45), 3.9, -3, 7, "cut"), (T_ASK, "dez", (0.05, 0, 1.45), 3.7, 3, 7), (T_ASK, "galho", (0.05, 0, 1.60), 4.3, -4, 7, "cut"), (T_CARD - 0.1, "galho", (0.05, 0, 1.60), 4.1, 4, 7), (T_CARD + 1.2, "galho", (0, 0, 0.95), 7.4, 4, 7)],
    caps=[(0.0, "ELA COME, CRESCE E SE FECHA"), (2.4, "DEPOIS SAI VOANDO", GOLD, INK), (T_SOUP, "LÁ DENTRO ELA QUASE VIRA SOPA"), (T_SOUP + 2.0, "SERÁ QUE SOBRA ALGUMA LEMBRANÇA?", GOLD, INK), (T_TEST, "CIENTISTAS FIZERAM UM TESTE"), (T_TEST + 1.6, "DE UM LADO, UM CHEIRO"), (T_LEARN, "A LAGARTA APRENDEU: É RUIM", RED, CREAM), (T_LEARN + 2.0, "E PASSOU A IR PRO OUTRO LADO"), (T_WAIT, "ELA SE FECHOU… E MUDOU TODA"), (T_WAIT + 2.0, "OLHA QUEM CHEGOU!", GOLD, INK), (T_FLY, "A MARIPOSA SENTIU O CHEIRO"), (T_FLY + 1.9, "E FUGIU TAMBÉM!", RED, CREAM), (T_COUNT, "QUASE 8 DE CADA 10"), (T_COUNT + 2.0, "ALGO DO CÉREBRO FICOU INTEIRO", GOLD, INK), (T_LATE, "MAS SÓ QUEM APRENDEU JÁ GRANDINHA"), (T_LATE + 1.9, "AS NOVINHAS ESQUECERAM", GOLD, INK), (T_ASK, "E VOCÊ, LEMBRA DE QUANDO?"), (T_ASK + 2.0, "QUAL É A SUA PRIMEIRA LEMBRANÇA?")],
    tags=[(T_SOUP + 1.9, T_TEST, "b", "CÉREBRO", CREAM, INK, 0, 32), (T_TEST + 1.2, T_WAIT, "s", "CHEIRO", RED, CREAM, 0, 34), (T_TEST + 1.6, T_WAIT, "a", "AR LIMPO", TEAL, CREAM, 0, 32), (T_FLY + 0.2, T_COUNT, "s", "CHEIRO", RED, CREAM, 0, 34), (T_LATE + 0.4, T_ASK, "y", "NOVINHA", CREAM, INK, 0, 32), (T_LATE + 0.8, T_ASK, "o", "GRANDINHA", GOLD, INK, 0, 32)],
    card=(T_CARD, [(RED, "O CORPO SE DESMONTA", "quase tudo muda lá dentro"), (GOLD, "MAS A LEMBRANÇA FICA", "cerca de 8 em 10 fugiram do cheiro"), (TEAL, "SÓ SE APRENDEU TARDE", "as bem novinhas esquecem")], "PRÓXIMO: POR QUE A BALA DE MENTA EXPLODE O REFRI?"),
    cues=[(0.1, "squeak.wav", 0.2), (1.2, "squeak.wav", 0.15), (4.2, "zip-up.wav", 0.35), (T_SOUP, "splash.wav", 0.25), (T_SOUP + 1.6, "boing.wav", 0.35), (T_TEST, "clink.wav", 0.35), (T_TEST + 0.8, "puff.wav", 0.3), (T_LEARN + 1.3, "clonk.wav", 0.45), (T_LEARN + 2.0, "slide-down.wav", 0.3), (T_WAIT, "clink.wav", 0.25), (T_WAIT + 1.4, "squeak.wav", 0.3), (T_WAIT + 2.0, "sparkle.wav", 0.45), (T_FLY, "zip-up.wav", 0.3), (T_FLY + 1.45, "clonk.wav", 0.45), (T_FLY + 1.9, "boing.wav", 0.35), *[(T_COUNT + 0.6 + 0.16 * i, "clink.wav", 0.22) for i in range(8)], (T_COUNT + 2.0, "ding.wav", 0.4), (T_LATE, "squeak.wav", 0.25), (T_LATE + 1.9, "slide-down.wav", 0.25), (T_ASK, "boing.wav", 0.35), (T_ASK + 2.0, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

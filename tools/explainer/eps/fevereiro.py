"""CuboLab EP123: "Por que fevereiro tem só 28 dias?" (even numbers were unlucky). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_KING, T_EVEN, T_SUM, T_BAD, T_FIX, T_CAES, T_GROW, T_ASK, T_CARD = 6.0, 9.2, 13.6, 17.4, 19.8, 24.0, 26.2, 31.2, 36.8
MON = ("JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ")
NOW = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
OLD = (29, 28, 31, 29, 31, 29, 31, 29, 29, 31, 29, 29)           # Numa's months: 355 days
assert sum(NOW) == 365 and sum(OLD) == 355


def leaf(M, i, vals, cols, w=0.62):
    """A calendar page for month i that can show several numbers. Returns (root, {number: text})."""
    c = cols[1 if i == 1 else 0]
    q = [box("l0", (0, 0, 0), (w, 0.10, w * 1.02), M["white"], 0.03), box("l1", (0, -0.012, w * 0.36), (w, 0.10, w * 0.30), c, 0.03)]
    x = text(MON[i], (0, -0.066, w * 0.36), w * 0.23, M["white"])
    x.rotation_euler = (PI / 2, 0, 0)
    n = {}
    for v in vals:
        y = text(str(v), (0, -0.056, -w * 0.14), w * 0.52, c if i == 1 else M["dark"])
        y.rotation_euler = (PI / 2, 0, 0)
        n[v] = y
    return join("leaf", q + [x] + list(n.values())), n


def crown(M, name):
    g = mat("goldw", (0.96, 0.72, 0.22), 0.25)
    return merge(name, [ring("r0", (0, 0, 0.03), 0.205, 0.030, g, seg=40), *[lathe("r1", [(0.05, 0.0), (0.03, 0.10), (0.0, 0.17)], g, (0.205 * math.cos(a), 0.205 * math.sin(a), 0.03), 14) for a in [k * PI / 4 for k in range(8)]]])


def build(st):
    M = st.M
    O = {}
    co = (mat("mblue", (0.26, 0.52, 0.72), 0.5), mat("mred", (0.92, 0.32, 0.28), 0.5))
    wh = mat("marble", (0.95, 0.92, 0.86), 0.6)
    # ---- twelve months, one of them short
    st.set("meses", 5.8, 4.4, (0.80, 0.70, 0.56), (0.62, 0.78, 0.74))
    O["m"] = [leaf(M, i, (NOW[i],), co) for i in range(12)]
    O["you"] = Boneco(M, you=True, s=1.0)
    # ---- a king who is afraid of even numbers
    st.set("rei", 5.8, 4.6, (0.72, 0.62, 0.54), (0.52, 0.34, 0.46))
    pu = mat("robek", (0.52, 0.26, 0.50), 0.8)
    box("th", (0, 0.75, 0.40), (1.05, 0.80, 0.74), wh, 0.05)
    box("th", (0, 1.12, 1.35), (1.05, 0.18, 1.9), wh, 0.08)
    for x in (-1, 1):
        ball("tk", (x * 0.46, 1.10, 2.36), 0.11, mat("goldw", (0.96, 0.72, 0.22), 0.25), 20)
    O["kg"] = Boneco(M, pu, 1, mat("greyh", (0.82, 0.80, 0.76)), pu, s=1.55)
    be = join("beard", [box("bdA", (0, -0.205, 0.045), (0.30, 0.055, 0.12), mat("beardg", (0.60, 0.57, 0.53)), 0.022), box("bdB", (0, -0.208, -0.045), (0.20, 0.050, 0.12), mat("beardg", (0.60, 0.57, 0.53)), 0.022), box("bdC", (0, -0.222, 0.108), (0.17, 0.035, 0.035), mat("beardg", (0.60, 0.57, 0.53)), 0.012)])
    be.parent = O["kg"].head
    cr = crown(M, "crn")
    cr.parent = O["kg"].head
    cr.location = (0, 0.01, 0.42)
    O["nu"] = []
    for i, v in enumerate((2, 4, 6, 8)):
        b = box("nb", (0, 0, 0.24), (0.46, 0.30, 0.46), co[1], 0.07)
        x = text(str(v), (0, -0.156, 0.24), 0.36, M["white"])
        x.rotation_euler = (PI / 2, 0, 0)
        ey = [blob("ne", (s * 0.09, -0.12, 0.52), (0.060, 0.045, 0.070), M["white"], 16) for s in (-1, 1)] + [blob("np", (s * 0.09, -0.162, 0.52), (0.026, 0.014, 0.034), M["eye"], 12) for s in (-1, 1)]
        ft = [blob("nf", (s * 0.11, -0.04, 0.0), (0.075, 0.10, 0.045), M["dark"], 14) for s in (-1, 1)]
        O["nu"].append(join("nu", [b, x] + ey + ft))
    # ---- his sums
    st.set("conta", 5.8, 4.4, (0.72, 0.62, 0.54), (0.34, 0.44, 0.60))
    O["o"] = [leaf(M, i, (OLD[i], 29) if i == 1 else (OLD[i],), co) for i in range(12)]
    O["k2"] = Boneco(M, pu, 1, mat("greyh", (0.82, 0.80, 0.76)), pu, s=0.95)
    b2 = join("beard", [box("bdA", (0, -0.205, 0.045), (0.30, 0.055, 0.12), mat("beardg", (0.60, 0.57, 0.53)), 0.022), box("bdB", (0, -0.208, -0.045), (0.20, 0.050, 0.12), mat("beardg", (0.60, 0.57, 0.53)), 0.022), box("bdC", (0, -0.222, 0.108), (0.17, 0.035, 0.035), mat("beardg", (0.60, 0.57, 0.53)), 0.012)])
    b2.parent = O["k2"].head
    c2 = crown(M, "crn2")
    c2.parent = O["k2"].head
    c2.location = (0, 0.01, 0.42)
    # ---- Rome changes the year
    st.set("cesar", 5.8, 4.4, (0.82, 0.74, 0.62), (0.94, 0.62, 0.40))
    O["n"] = [leaf(M, i, tuple(sorted({OLD[i], NOW[i]})), co) for i in range(12)]
    O["cz"] = Boneco(M, wh, 1, 0, wh, s=0.95)
    sh = tube("sash", [(-0.17, -0.125, 0.33), (-0.02, -0.150, 0.18), (0.14, -0.135, 0.02)], 0.045, mat("sashm", (0.80, 0.22, 0.24)))
    sh.parent = O["cz"].body
    for k in range(9):
        a = PI * (0.08 + 0.84 * k / 8)
        lf = blob("lau", (0.225 * math.cos(a), -0.20, 0.345 + 0.02 * math.sin(a)), (0.050, 0.020, 0.028), mat("leafa", (0.27, 0.50, 0.22)), 12)
        lf.parent = O["cz"].head
    # ---- born on the 29th
    st.set("festa", 5.8, 4.4, (0.80, 0.70, 0.56), (0.96, 0.70, 0.62))
    lathe("ca", [(0.0, 0.0), (0.46, 0.0), (0.46, 0.30), (0.0, 0.30)], mat("cake", (0.62, 0.38, 0.24)), (-0.72, -0.40, 0.03), 40)
    lathe("ca", [(0.0, 0.0), (0.48, 0.0), (0.49, 0.05), (0.46, 0.10), (0.0, 0.10)], M["white"], (-0.72, -0.40, 0.32), 40)
    O["fl"] = []
    for k in range(3):
        x = -0.90 + 0.18 * k
        cyl("cd", (x, -0.42, 0.52), 0.022, 0.24, co[k % 2], 12)
        O["fl"].append((blob("fl", (0, 0, 0), (0.030, 0.030, 0.055), mat("fla", (1.0, 0.80, 0.22), 0.4, emit=(1, 0.6, 0.1), strength=1.5), 14), V((x, -0.42, 0.69))))
    O["pg"], _ = leaf(M, 1, (29,), co, 1.05)
    O["y5"] = Boneco(M, you=True, s=1.40)
    ha = lathe("hat", [(0.0, 0.34), (0.150, 0.0), (0.135, 0.0), (0.0, 0.30)], mat("one", (0.24, 0.62, 0.66), 0.4), seg=28)
    ha.parent = O["y5"].head
    ha.location = (0, 0.02, 0.42)
    return O


def cell(i, x0=0.0, z0=2.82, dx=0.70, dz=0.72):
    return V((x0 - 1.5 * dx + dx * (i % 4), 0.7, z0 - dz * (i // 4)))


def flip(o, n, old, new, p, u, k=1.0):
    """A page that turns from one number to another (u 0..1)."""
    q = PI * smooth(u)
    a = math.sin(q)
    put(o, p, (0, 0, 0), (k * max(0.05, abs(math.cos(q))), k, k * (1 + 0.10 * a)))
    for v, x in n.items():
        show(x, v == (new if u > 0.5 else old))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "meses":
        hi = t > 1.6
        for i, (o, n) in enumerate(O["m"]):
            f = smooth((t - 1.6) / 0.25) if i == 1 else 0.0
            put(o, cell(i) + V((0, -0.25 * f, 0.05 * abs(S((t - 1.6) * 5)) * f)), (0, 0.05 * S((t - 1.6) * 9) * f, 0), 1 + 0.12 * f)
        O["you"].set((0.95, -0.75, 0.03), -0.45, armL=(0.3, 0.2), armR=(2.5, 0.1), look=(-0.20, 0.40), mouth="o" if hi else "smile", brow=0.8, t=t, arrow=False, s=0.80)
        return {"pts": {"f": (-0.35, -0.4, 2.30)}}
    if w == "rei":
        a, b = t - T_KING, t - T_EVEN
        fr = smooth(b / 0.3)
        O["kg"].set((0, 0.50, 0.34 + 0.03 * abs(S(t * 16)) * fr), 0.0, legs=(lerp(1.45, 1.2, fr),) * 2, armL=(lerp(1.0, 2.6, fr), lerp(0.1, 0.5 + 0.2 * S(t * 14), fr)), armR=(lerp(1.0, 2.6, fr), lerp(0.1, 0.5 - 0.2 * S(t * 14), fr)), look=(0.30 * S(t * 5) * fr, -0.10 * fr), mouth="none", eyes=1.0 + 0.3 * fr, brow=1.0 * fr, t=t, arrow=False)
        for i, o in enumerate(O["nu"]):
            x1 = (-0.98, -0.34, 0.34, 0.98)[i]
            u = smooth((b - (0.16, 0.0, 0.08, 0.24)[i]) / 0.8)          # the inner two come in first
            x = lerp((-3.6, -2.6, 2.6, 3.6)[i], x1, u)
            put(o, (x, -0.72 + 0.10 * (i % 2), 0.07 + 0.10 * abs(S(t * 7 + i))), (0, 0.12 * S(t * 7 + i), 0), 1.0 if b > 0 else 0.0)
        return {"pts": {"k": (0.78, -0.2, 2.55)}, "b": b}
    if w == "conta":
        a, b, f = t - T_SUM, t - T_BAD, t - T_FIX
        tot = 0
        for i, (o, n) in enumerate(O["o"]):
            k = pop(a, 0.3 + 0.24 * i, 0.25)
            p = cell(i)
            tot += (29 if i == 1 and f < 0.5 else OLD[i]) if a > 0.3 + 0.24 * i else 0
            if i == 1:
                q = 0.10 * S(t * 18) * (0 < b < 2.2)
                flip(o, n, 29, 28, p + V((0, -0.2 * (b > 0), 0)), min(1.0, max(0.0, f / 0.7)), k * (1.12 if b > 0 else 1.0))
                o.rotation_euler = (0, q, 0)
            else:
                put(o, p, None, k)
        bad = 0 < b and f < 0.4
        O["k2"].set((0.0, -0.80, 0.03), 0.0, armL=(2.5, 0.3) if f > 0.5 else (1.2, 0.1) if not bad else (2.6, 0.05), armR=(2.5, 0.3) if f > 0.5 else (0.3, 0.2) if not bad else (2.6, 0.05), look=(0.35 * S(t * 9) if bad else 0.2 * S(t * 2), 0.18), mouth="none", brow=1.0 if bad else 0.2, hop=0.10 * abs(S(t * 6)) * (0.5 < f < 2.6), t=t, arrow=False, s=0.74)
        return {"pts": {"f": (-0.35, -0.6, 2.30)}, "tot": tot, "b": b, "f": f}
    if w == "cesar":
        a, b = t - T_CAES, t - T_GROW
        tot = 0
        for i, (o, n) in enumerate(O["n"]):
            u = (b - 0.18 * i) / 0.6
            up = NOW[i] != OLD[i]
            tot += NOW[i] if up and u > 0.5 else OLD[i]
            flip(o, n, OLD[i], NOW[i], cell(i), min(1.0, max(0.0, u)) if up else 0.0, 1.0)
            if not up:
                show(n[NOW[i]], True)
            if i == 1 and b > 2.6:
                o.rotation_euler = (0, 0.05 * S(t * 9), 0)
                o.location.y -= 0.2
        O["cz"].set((0.0, -0.80, 0.03), 0.0, armL=(2.4, 0.3), armR=(1.0, 0.2), look=(0.2 * S(t * 2), 0.15), mouth="smile", t=t, arrow=False, s=0.74)
        return {"pts": {"f": (-0.35, -0.6, 2.30)}, "tot": tot, "b": b}
    if w == "festa":
        a = t - T_ASK
        for i, (o, p) in enumerate(O["fl"]):
            put(o, p, None, (1, 1, 1 + 0.18 * S(t * 14 + i)))
        put(O["pg"], (0.72, 0.65, 2.00 + 0.03 * S(t * 2)), (0, 0.04 * S(t * 1.6), 0), pop(a, 0.2, 0.35))
        O["y5"].set((0.30, -0.30, 0.03), -0.15, armL=(2.3, 0.3 + 0.2 * S(t * 7)), armR=(1.5, 0.3), look=(-0.10, 0.02), mouth="smile" if (t * 1.3) % 1 < 0.6 else "laugh", t=t, arrow=False)
        return {"pts": {"p": (0.72, 0.0, 2.70)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "meses":
        return ("30, 31, 30, 31… E 28?!", None, CREAM, INK, 54)
    if w == "rei":
        return ("CERCA DE 700 a.C.", "REI NUMA, DE ROMA", CREAM, INK) if row["b"] < 0 else ("PAR DAVA AZAR!", None, RED, CREAM)
    if w == "conta":
        if row["b"] < 0:
            return (f"SOMA: {row['tot']} DIAS", None, CREAM, INK)
        return ("356: PAR DE NOVO!", None, RED, CREAM, 56) if row["f"] < 0.4 else ("355: ÍMPAR. PERFEITO", None, TEAL, CREAM, 54)
    if w == "cesar":
        return (f"{row['tot']} DIAS NO ANO", None, GOLD if row["tot"] == 365 else CREAM, INK, 56)
    return ("CONHECE ALGUÉM DO DIA 29?", None, GOLD, INK, 50)


EP = dict(
    end=END, title=("POR QUE FEVEREIRO", "TEM SÓ 28 DIAS?"), counter=counter, fstop=3.2,
    shots=[(0, "meses", (0, 0, 1.78), 5.9, -4, 5), (T_KING, "meses", (0, 0, 1.76), 5.7, 3, 5), (T_KING, "rei", (0, 0, 1.42), 5.4, -5, 7, "cut"), (T_SUM, "rei", (0, 0, 1.42), 5.0, 4, 7),
           (T_SUM, "conta", (0, 0, 1.78), 5.9, -3, 5, "cut"), (T_CAES, "conta", (0, 0, 1.76), 5.7, 3, 5), (T_CAES, "cesar", (0, 0, 1.78), 5.9, 3, 5, "cut"), (T_ASK, "cesar", (0, 0, 1.76), 5.7, -3, 5),
           (T_ASK, "festa", (0, 0, 1.42), 5.3, -4, 7, "cut"), (T_CARD - 0.1, "festa", (0, 0, 1.40), 5.0, 4, 7), (T_CARD + 1.2, "festa", (0, 0, 0.90), 8.0, 4, 7)],
    caps=[(0.0, "TODO MÊS TEM 30 OU 31 DIAS"), (1.8, "MENOS UM. POR QUÊ?", GOLD, INK), (T_KING, "A HISTÓRIA MAIS CONHECIDA:"), (T_KING + 1.6, "UM REI MORRIA DE MEDO…"), (T_EVEN, "DE NÚMERO PAR!", RED, CREAM), (T_SUM, "ELE QUIS SÓ MESES ÍMPARES"), (T_BAD, "MAS 12 ÍMPARES DÃO SEMPRE PAR"), (T_FIX, "UM MÊS TINHA QUE SE SACRIFICAR", GOLD, INK), (T_FIX + 2.2, "O MÊS DOS MORTOS: FEVEREIRO"), (T_CAES, "DEPOIS VEIO JÚLIO CÉSAR"), (T_GROW, "ELE ESTICOU O ANO PRA 365"), (T_GROW + 2.8, "E FEVEREIRO? FICOU CURTO", RED, CREAM), (T_ASK, "E QUEM NASCE NO DIA 29?"), (T_ASK + 2.2, "FAZ FESTA QUANDO?", GOLD, INK)],
    tags=[(T_EVEN + 0.3, T_SUM, "k", "SOCORRO!", RED, CREAM, 0, 30), ],
    card=(T_CARD, [(RED, "PAR DAVA AZAR", "pro rei Numa, de Roma"), (GOLD, "UM MÊS FICOU PAR", "pra o ano dar 355 dias"), (TEAL, "CÉSAR MUDOU O RESTO", "fevereiro continuou curto")], "PRÓXIMO: POR QUE A ESTRADA PARECE MOLHADA?"),
    cues=[(0.1, "clonk.wav", 0.3), (1.8, "boing.wav", 0.4), (T_KING, "shofar_short.wav", 0.25), (T_EVEN, "clonk_big.wav", 0.4), *[(T_EVEN + 0.3 + 0.3 * i, "boing.wav", 0.22) for i in range(8)], *[(T_SUM + 0.3 + 0.24 * i, "clonk.wav", 0.26) for i in range(12)], (T_BAD, "slide-down.wav", 0.4), (T_FIX + 0.3, "zip-up.wav", 0.35), (T_FIX + 0.7, "sparkle.wav", 0.45), (T_CAES, "puff.wav", 0.25), *[(T_GROW + 0.3 + 0.18 * i, "clink.wav", 0.3) for i in range(12)], (T_GROW + 2.8, "slide-down.wav", 0.3), (T_ASK, "sparkle.wav", 0.3), (T_ASK + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

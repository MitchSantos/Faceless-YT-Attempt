"""CuboLab EP162: "Por que roupa molhada fica mais escura?" (the light does not come back). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import arrow  # noqa: E402

END = 42.0
T_GUESS, T_DRY, T_WET, T_BACK, T_SAND, T_ASK, T_CARD = 4.2, 7.8, 13.6, 19.8, 25.8, 32.4, 36.8


def patch(M, name, col, rx, rz, seed=0.0, d=0.016, wob=1.0):
    """A wet stain: one flat shape with a wavy edge in front of a cloth."""
    P = []
    for k in range(56):
        a = 2 * PI * k / 56
        q = 1 + wob * (0.13 * math.sin(3 * a + seed) + 0.08 * math.sin(5 * a + 2 * seed) + 0.05 * math.sin(8 * a))
        P.append((rx * q * math.cos(a), rz * q * math.sin(a)))
    return prism(name, P, d, col, (0, 0, 0), 0.003)


def path(ps, u):
    """The place at u = 0..1 along a line of points, at an even speed."""
    ls = [(b - a).length for a, b in zip(ps, ps[1:])]
    s = max(0.0, min(1.0, u)) * sum(ls)
    for a, b, l_ in zip(ps, ps[1:], ls):
        if s <= l_:
            return a.lerp(b, s / l_ if l_ else 0)
        s -= l_
    return ps[-1]


def shirt(M, col, name):
    q = [box("s0", (0, 0, 0), (0.92, 0.10, 1.05), col, 0.05)]
    for s in (-1, 1):
        o = box("s1", (s * 0.58, 0, 0.36), (0.44, 0.095, 0.34), col, 0.05)
        o.rotation_euler = (0, s * 0.55, 0)
        q.append(o)
    q.append(cyl("s2", (0, -0.045, 0.52), 0.17, 0.03, M["dark"], 30, (PI / 2, 0, 0)))
    return join(name, q)


def build(st):
    M = st.M
    O = {}
    gr, dk = mat("shg", (0.56, 0.60, 0.66), 0.85), mat("shd", (0.16, 0.18, 0.22), 0.7)
    wb = mat("watb", (0.34, 0.68, 0.94), 0.2)
    # ---- a glass of water goes over
    st.set("sala", 5.8, 4.6, (0.80, 0.70, 0.56), (0.94, 0.74, 0.48))
    O["you"] = Boneco(M, shirt=gr, you=True, s=1.50)
    O["st"] = patch(M, "stain", dk, 0.115, 0.120, 0.6)
    O["st"].parent = O["you"].body
    O["pal"] = Boneco(M, shirt=2, skin=3, hair=0, s=1.36)
    O["cup"] = lathe("cp", [(0.0, 0.0), (0.085, 0.0), (0.115, 0.26), (0.100, 0.26), (0.074, 0.02), (0.0, 0.02)], glass("cupg", (0.72, 0.90, 0.98), 0.35), (0, 0, 0), 30)
    O["dr"] = [ball("dp", (0, 0, 0), 0.045, wb, 14) for _ in range(16)]
    # ---- threads, close up
    st.set("fios", 5.8, 4.6, (0.80, 0.70, 0.56), (0.24, 0.32, 0.46))
    th, th2 = mat("thr", (0.66, 0.70, 0.76), 0.85), mat("thr2", (0.52, 0.56, 0.63), 0.85)
    O["pos"] = []
    for r_ in range(4):
        for k in range(5):
            x, z = -0.96 + 0.46 * k + (0.23 if r_ % 2 else 0.0), 1.42 - 0.34 * r_
            if x > 1.05:
                continue
            O["pos"].append((x, z))
            q = [cyl("tc", (x, 0.12, z), 0.145, 0.50, th if r_ % 2 else th2, 30, (PI / 2, 0, 0))]
            for j in range(6):                                  # the fibres of the thread
                a = j * PI / 3
                q.append(cyl("tf", (x + 0.078 * math.cos(a), -0.138, z + 0.078 * math.sin(a)), 0.030, 0.02, mat("thr3", (0.80, 0.83, 0.88), 0.8), 14, (PI / 2, 0, 0)))
    O["wat"] = box("wt", (0, 0.10, 0.90), (2.36, 0.62, 1.36), glass("watg", (0.16, 0.50, 0.78), 0.30), 0.0)
    ye = mat("lig", (1.0, 0.78, 0.14), 0.4, emit=(1, 0.65, 0.05), strength=0.45)
    O["ph"] = [ball("ph", (0, 0, 0), 0.062, ye, 16) for _ in range(30)]
    O["eye"] = join("eye", [blob("e0", (0, 0, 0), (0.27, 0.10, 0.17), M["white"], 30), blob("e1", (0.02, -0.085, 0), (0.095, 0.04, 0.095), mat("iris", (0.20, 0.50, 0.44), 0.4), 24), blob("e2", (0.02, -0.120, 0), (0.048, 0.02, 0.048), M["eye"], 18)])
    O["sun"] = cyl("sun", (0, 0, 0), 0.22, 0.06, mat("sunm", (1.0, 0.76, 0.20), 0.4, emit=(1, 0.7, 0.1), strength=0.4), 36, (PI / 2, 0, 0))
    # ---- on the line
    st.set("varal", 5.8, 4.6, (0.52, 0.70, 0.40), (0.60, 0.82, 0.92))
    for x in (-1.32, 1.32):
        cyl("pole", (x, 0.30, 1.10), 0.045, 2.2, mat("wood", (0.60, 0.42, 0.27), 0.8), 16)
    tube("line", [(-1.32, 0.30, 2.08), (0, 0.30, 2.00), (1.32, 0.30, 2.08)], 0.014, M["white"])
    O["ta"] = shirt(M, gr, "ta")
    O["tb"] = shirt(M, tint("shw"), "tb")
    O["ta"].location, O["tb"].location = (-0.60, 0.20, 1.45), (0.61, 0.20, 1.45)
    O["ta"].scale = O["tb"].scale = (0.74, 0.74, 0.74)
    for s in (-0.86, -0.34, 0.35, 0.87):
        box("peg", (s, 0.20, 1.94), (0.05, 0.13, 0.17), mat("pegm", (0.96, 0.72, 0.24), 0.6), 0.01)
    O["d2"] = [ball("dp", (0, 0, 0), 0.032, wb, 12) for _ in range(9)]
    O["s2"] = cyl("sun", (0.90, 1.6, 2.42), 0.20, 0.06, mat("sunm", (1.0, 0.76, 0.20), 0.4, emit=(1, 0.7, 0.1), strength=0.4), 36, (PI / 2, 0, 0))
    # ---- the beach does it too
    st.set("praia", 5.8, 4.6, (0.92, 0.78, 0.52), (0.60, 0.82, 0.92))
    box("sea", (0, 1.55, 0.09), (5.7, 1.5, 0.14), mat("seam", (0.22, 0.58, 0.72), 0.3), 0.0)
    box("sea2", (0, 2.32, 0.30), (6.4, 0.06, 0.62), mat("seam", (0.22, 0.58, 0.72), 0.3), 0.0)
    O["ws"] = tint("wsand")
    O["wet"] = box("wet", (0, 0, 0.032), (5.7, 1.0, 0.012), O["ws"], 0.0)
    O["foam"] = tube("foam", [(0, 0, 0)] * 41, 0.050, mat("foamm", (0.95, 0.98, 1.0), 0.6))
    O["wa"] = box("wa", (0, 0, 0.05), (5.7, 1.0, 0.035), glass("wag", (0.30, 0.70, 0.84), 0.55), 0.0)
    O["y2"] = Boneco(M, you=True, s=1.30)
    O["ft"] = [blob("fp", (0, 0, 0), (0.075, 0.115, 0.006), mat("foot", (0.50, 0.37, 0.20), 0.9), 16) for _ in range(6)]
    # ---- which shirt gives you away
    st.set("suor", 5.8, 4.6, (0.80, 0.70, 0.56), (0.36, 0.58, 0.60))
    O["tri"] = []
    for i, (c, w_) in enumerate((((0.93, 0.93, 0.90), (0.80, 0.81, 0.80)), ((0.56, 0.60, 0.66), (0.16, 0.18, 0.22)), ((0.12, 0.12, 0.14), (0.055, 0.055, 0.065)))):
        b = Boneco(M, shirt=mat("tr%d" % i, c, 0.85), skin=(2, 1, 4)[i], hair=(1, 0, 0)[i], s=1.12, you=i == 1)
        k = mat("trw%d" % i, w_, 0.7)
        q = [patch(M, "arm", k, 0.036, 0.085, j * 2.0, 0.012, 0.5) for j in (0, 1)] + [patch(M, "neck", k, 0.070, 0.085, 1.2, 0.012, 0.5)]
        for o, x, z in zip(q, (-0.132, 0.132, 0.0), (0.245, 0.245, 0.272)):
            o.parent = b.body
            o.location = (x, -0.113, z)
        O["tri"].append((b, q))
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "sala":
        k = smooth((t - 1.05) / 0.35)
        on = t > 1.0
        b = O["you"].set((-0.42, 0.10, 0.03), 0.10, armL=(0.25, 0.55 * k), armR=(0.25, 0.55 * k), look=(0.10, -0.45 * k), mouth="o" if on else "smile", brow=0.9 * k, t=t, arrow=False)
        put(O["st"], (0.02, -0.122, 0.20), None, k * (1.0 + 0.15 * smooth((t - 1.4) / 2.5)) * 1.12)
        lean = smooth((t - 0.45) / 0.35) * (1 - 0.55 * smooth((t - 1.9) / 0.5))
        p = O["pal"].set((0.72, -0.28, 0.03), -PI / 2 * 0.80, armL=(1.50, 0.0), armR=(0.2 + 1.5 * k, 0.1), look=(0.15, 0.05), lean=0.16 * lean, mouth="o" if on else "smile", brow=0.7 * k, t=t + 1, arrow=False)
        h = p.hand(0).translation
        O["cup"].matrix_basis = T((h.x - 0.05, h.y - 0.05, h.z - 0.02)) @ R(-1.35 * lean, 4, "Y") @ cena.Matrix.Scale(1.15, 4)
        for i, o in enumerate(O["dr"]):
            r = random.Random(i)
            u = (t - 0.75 - 0.022 * i) / 0.42
            q = V((h.x - 0.28, h.y - 0.08, h.z + 0.14))
            e = V((-0.40 + r.uniform(-0.14, 0.14), -0.14, 0.70 + r.uniform(-0.10, 0.10)))
            v = q.lerp(e, u) + V((0, 0, 0.55 * u * (1 - u)))
            u2 = (t - 1.2 - 0.03 * i) / 0.8
            if u > 1:
                v = e + V((r.uniform(-0.5, 0.5) * u2, -0.25 * u2, -1.0 * u2 * u2 * 0.9 + 0.2 * u2))
            put(o, tuple(v), None, 0.0 if u < 0 or v.z < 0.06 or u2 > 1 else 1.0)
        return {"pts": {}, "g": t - T_GUESS}
    if w == "fios":
        a = t - T_DRY
        wet = smooth((t - T_WET - 0.4) / 1.2)
        O["wat"].scale = (1, 1, max(1e-3, wet))
        O["wat"].location = (0, 0.10, 0.22 + 0.68 * wet)
        show(O["wat"], wet > 0.002)
        put(O["sun"], (0.92, -0.2, 2.60), None, 1.0 + 0.04 * S(t * 3))
        put(O["eye"], (-0.88, -0.2, 2.56), (0, 0.5, 0), 0.95)
        # light: from the sun into the cloth; dry it soon comes back to the eye, wet most of it stays inside
        back = 0
        for i, o in enumerate(O["ph"]):
            r = random.Random(i * 7 + 3)
            P = 2.1
            c = (a + P * i / 30) % P
            born = a + P * i / 30 - c                           # which pass this is: the ball decides at its start if it is a wet one
            isw = t - c > T_WET + 1.4
            x = r.uniform(-0.45, 0.85)
            s0, e0 = V((0.86, -0.32, 2.44)), V((-0.72, -0.32, 2.42))
            y = -0.32
            top = V((x, y, 1.60))
            if not isw:
                ps = [s0, top, V((x - 0.14, y, 1.60 - r.uniform(0.0, 0.32))), V((x - 0.26, y, 1.62)), e0]
                k = 1.0
            elif i % 5 == 0:
                ps = [s0, top, V((x - 0.14, y, 1.45)), V((x - 0.26, y, 1.62)), e0]
                k = 1.0
            else:
                ps = [s0, top, V((x - 0.10, y, 1.22)), V((x + 0.12, y, 0.92)), V((x - 0.06, y, 0.62)), V((x + 0.05, y, 0.38))]
                k = 1 - smooth((c / P - 0.55) / 0.40)
            o.name = "ph"
            put(o, tuple(path(ps, c / P)), None, k * min(1.0, c * 8) * min(1.0, (P - c) * 8) * (1.0 if born > -9 else 0.0))
        return {"pts": {"f": (0.98, -0.6, 0.98), "e": (-0.90, -0.6, 2.24)}, "a": a, "wet": wet}
    if w == "varal":
        a = t - T_BACK
        dry = smooth((a - 1.9) / 2.6)
        c = [lerp(p, q, dry) for p, q in zip((0.27, 0.30, 0.36), (0.56, 0.60, 0.66))]
        for o in O["tb"].children_recursive:
            if o.type == "MESH":
                o.color = (*c, 1)
        for o, s in ((O["ta"], 0), (O["tb"], 1)):
            o.rotation_euler = (0.05 * S(t * 2 + s), 0, 0.02 * S(t * 1.6 + s))
        for i, o in enumerate(O["d2"]):
            u = (t * 1.1 + i / 9) % 1
            put(o, (0.33 + 0.07 * i, 0.12, 1.02 - 0.92 * u * u), None, (1 - dry) * (1.0 if u < 0.98 else 0))
        put(O["s2"], None, None, 0.8 + 0.4 * dry + 0.03 * S(t * 4))
        return {"pts": {"a": (-0.60, -0.1, 0.86), "b": (0.61, -0.1, 0.86)}, "a": a, "dry": dry}
    if w == "praia":
        a = t - T_SAND
        c = (a + 0.6) % 3.3
        reach = smooth(c / 0.9) * (1 - smooth((c - 1.1) / 1.0))
        edge = 0.95 - 1.45 * reach
        far = -0.50 if a + 0.6 > 0.9 else 0.95 - 1.45 * smooth((a + 0.6) / 0.9)
        O["wa"].scale = (1, max(1e-3, 1.35 - edge + 0.0), 1)
        O["wa"].location = (0, (edge + 1.35) / 2, 0.05)
        O["wet"].scale = (1, max(1e-3, 1.35 - far), 1)
        O["wet"].location = (0, (far + 1.35) / 2, 0.032)
        O["wet"].color = (0.36, 0.235, 0.105, 1)
        retube(O["foam"], [(lerp(-2.8, 2.8, k / 40), edge + 0.05 * S(k * 0.7 + t), 0.065) for k in range(41)])
        O["y2"].set((0.20, -0.30, 0.03), -0.35, armL=(1.35, 0.3), armR=(0.2, 0.1), look=(-0.2, -0.40), mouth="o" if 0.5 < c < 1.6 else "smile", hop=0.10 * abs(S(a * 7)) if 0.6 < c < 1.5 else 0.0, t=t, arrow=True)
        for i, o in enumerate(O["ft"]):
            put(o, (-1.2 + 0.24 * i, -0.86 + (0.08 if i % 2 else -0.08), 0.034), (0, 0, -PI / 2), 1.0)
        return {"pts": {"s": (-0.88, -1.25, 0.10), "m": (-0.88, 0.30, 0.12)}, "a": a}
    if w == "suor":
        y = t - T_ASK
        for i, (b, q) in enumerate(O["tri"]):
            h = S(y * 2.2 + i * 2.1)
            b.set((-0.95 + 0.95 * i, 0.0 if i != 1 else -0.25, 0.03), 0.0, armL=(0.1, 2.1 + 0.2 * h) if i != 1 else (0.2, 0.75), armR=(0.1, 2.1 - 0.2 * h) if i != 1 else (0.2, 0.75), look=(0, -0.15 if i == 1 else 0), mouth="laugh" if i != 1 else "flat", brow=0.7 if i == 1 else 0, t=t + i, arrow=True)
            for o in q:
                put(o, None, None, smooth((y - 0.5) / 1.0) * 1.05)
        return {"pts": {"a": (-0.86, -0.6, 0.0), "b": (0, -0.6, 0.0), "c": (0.86, -0.6, 0.0)}, "y": y}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "sala":
        if row["g"] > 0:
            return (["A COR MUDOU?", "A ÁGUA É SUJA?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 60)
        return ("CUIDADO…", None, CREAM, INK) if t < 1.0 else ("SPLASH!", None, TEAL, CREAM)
    if w == "fios":
        return ("SECO: A LUZ VOLTA", None, GOLD, INK, 58) if row["wet"] < 0.5 else ("MOLHADO: ELA FICA", None, TEAL, CREAM, 58)
    if w == "varal":
        return ("A TINTA É A MESMA", None, GOLD, INK, 58) if row["dry"] < 0.05 else (f"SECANDO: {int(round(row['dry'] * 20) * 5)}%", None, CREAM, INK, 60)
    if w == "praia":
        return ("AREIA MOLHADA: IGUAL!", None, TEAL, CREAM, 52)
    return ("QUAL ENTREGA O SUOR?", None, GOLD, INK, 54)


EP = dict(
    end=END, title=("POR QUE ROUPA MOLHADA", "FICA MAIS ESCURA?"), counter=counter, fstop=3.8,
    shots=[(0, "sala", (0.02, 0, 1.10), 4.6, -4, 6), (T_GUESS, "sala", (-0.10, 0, 1.06), 4.2, 3, 6), (T_DRY, "sala", (-0.14, 0, 1.06), 4.0, -3, 6), (T_DRY, "fios", (0, 0, 1.52), 4.7, -3, 3, "cut"), (T_BACK, "fios", (0, 0, 1.52), 4.5, 3, 3), (T_BACK, "varal", (0, 0, 1.45), 4.8, -4, 6, "cut"), (T_SAND, "varal", (0, 0, 1.45), 4.6, 3, 6), (T_SAND, "praia", (0, 0, 1.02), 4.6, -4, 14, "cut"), (T_ASK, "praia", (0, 0, 1.02), 4.4, 3, 14),
           (T_ASK, "suor", (0, 0, 0.95), 4.6, 4, 7, "cut"), (T_CARD - 0.1, "suor", (0, 0, 0.95), 4.5, -3, 7), (T_CARD + 1.2, "suor", (0, 0, 0.60), 7.4, -3, 7)],
    caps=[(0.0, "ÁGUA NÃO TEM COR…"), (1.4, "MAS A MANCHA FICA ESCURA", GOLD, INK), (T_GUESS, "COMO PODE?"), (T_DRY, "PANO É FIO COM AR NO MEIO"), (T_DRY + 2.0, "A LUZ BATE E VOLTA PRO SEU OLHO", GOLD, INK), (T_WET, "A ÁGUA ENTRA NO LUGAR DO AR", TEAL, CREAM), (T_WET + 2.2, "A LUZ VAI MAIS FUNDO…"), (T_WET + 3.9, "E QUASE NÃO VOLTA", RED, CREAM), (T_BACK, "A COR DO PANO NÃO MUDOU"), (T_BACK + 1.9, "SECOU, O AR VOLTA", GOLD, INK), (T_BACK + 4.0, "E A COR CLARA TAMBÉM", TEAL, CREAM), (T_SAND, "NA PRAIA É A MESMA COISA"), (T_SAND + 2.2, "ÁGUA NO MEIO DOS GRÃOS", GOLD, INK), (T_SAND + 4.4, "MENOS LUZ VOLTANDO"), (T_ASK, "CINZA, BRANCA OU PRETA?"), (T_ASK + 1.8, "QUAL TE ENTREGA MAIS?", GOLD, INK)],
    tags=[(T_DRY + 0.4, T_DRY + 4.6, "f", "FIO", CREAM, INK, 0, 30), (T_DRY + 2.0, T_BACK, "e", "SEU OLHO", GOLD, INK, 0, 28), (T_BACK + 0.4, T_SAND, "a", "SECA", GOLD, INK, 0, 30), (T_BACK + 0.4, T_BACK + 4.2, "b", "MOLHADA", TEAL, CREAM, 0, 30), (T_BACK + 4.3, T_SAND, "b", "SECA", GOLD, INK, 0, 30), (T_SAND + 0.8, T_ASK, "s", "SECA", GOLD, INK, 0, 30), (T_SAND + 1.6, T_ASK, "m", "MOLHADA", TEAL, CREAM, 0, 30), (T_ASK + 0.3, T_CARD, "a", "BRANCA", CREAM, INK, 0, 28), (T_ASK + 0.3, T_CARD, "b", "CINZA", GOLD, INK, 0, 28), (T_ASK + 0.3, T_CARD, "c", "PRETA", TEAL, CREAM, 0, 28)],
    card=(T_CARD, [(GOLD, "SECO", "o ar entre os fios devolve a luz"), (TEAL, "MOLHADO", "a luz vai mais fundo e fica lá"), (RED, "A TINTA NÃO MUDA", "secou, clareou de novo")], "PRÓXIMO: POR QUE A GOTA DANÇA NA PANELA QUENTE?"),
    cues=[(1.0, "splash.wav", 0.5), (1.6, "drip.wav", 0.3), (T_GUESS, "ding.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_DRY + 0.3, "sparkle.wav", 0.2), (T_DRY + 2.0, "ding.wav", 0.35), (T_WET + 0.3, "pour_oil.wav", 0.35), (T_WET + 2.2, "slide-down.wav", 0.25), (T_WET + 3.9, "ding.wav", 0.35), (T_BACK + 0.2, "drip.wav", 0.35), (T_BACK + 0.9, "drip.wav", 0.3), (T_BACK + 1.9, "power-up.wav", 0.3), (T_BACK + 4.2, "ding.wav", 0.4), (T_SAND, "wind_mighty.wav", 0.10), (T_SAND + 0.3, "splash.wav", 0.3), (T_SAND + 3.3, "splash.wav", 0.25), (T_ASK + 0.5, "drip.wav", 0.35), (T_ASK + 1.8, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

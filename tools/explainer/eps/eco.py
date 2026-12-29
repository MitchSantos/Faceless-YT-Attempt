"""CuboLab EP180: "Por que o eco responde?" (17 metres). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import arrow, cross  # noqa: E402

END = 42.0
T_GUESS, T_VOLTA, T_PERTO, T_REGRA, T_SALA, T_ASK, T_CARD = 4.2, 7.8, 13.8, 20.0, 26.2, 32.4, 36.8


def arcs(M, name, col, n):
    """Rings of sound: bows that travel along x."""
    m = mat(name, col, 0.4, emit=col, strength=0.25)
    return [tube(name, [(0, 0, 0)] * 13, 0.024, m) for _ in range(n)]


def bow(o, x, z, r, sgn, k, y=-0.12, wide=0.85):
    """Lay one bow at x: it bulges the way it flies (sgn)."""
    P = [(x + sgn * r * (math.cos(wide * (j / 6 - 1)) - 1), y, z + r * math.sin(wide * (j / 6 - 1))) for j in range(13)]
    retube(o, P, [max(1e-3, k)] * 13)


def cliff(M, x, w, h, seed=1):
    """A wall of rock made of clay blocks."""
    rg = random.Random(seed)
    m = [mat("rk%d" % i, c, 0.95) for i, c in enumerate(((0.60, 0.44, 0.32), (0.52, 0.37, 0.27), (0.68, 0.51, 0.38)))]
    z = 0.0
    while z < h:
        d = rg.uniform(0.28, 0.42)
        y = -0.5
        while y < 1.2:
            q = rg.uniform(0.40, 0.65)
            box("ro", (x + rg.uniform(-0.05, 0.05), y + q / 2, z + d / 2), (w, q, d), rg.choice(m), 0.05)
            y += q
        z += d


def build(st):
    M = st.M
    O = {}
    ye, te = (1.0, 0.74, 0.14), (0.10, 0.72, 0.68)
    # ---- the canyon
    st.set("canion", 6.0, 4.8, (0.80, 0.62, 0.42), (0.62, 0.82, 0.92))
    cliff(M, 0.98, 0.55, 2.0, 3)
    O["you"] = Boneco(M, you=True, s=1.0)
    O["go"], O["bk"] = arcs(M, "wavg", ye, 3), arcs(M, "wavb", te, 3)
    # ---- the ball of sound and the stopwatch
    st.set("longe", 6.0, 4.8, (0.80, 0.62, 0.42), (0.36, 0.46, 0.62))
    cliff(M, 1.12, 0.42, 1.7, 5)
    O["y2"] = Boneco(M, you=True, s=0.72)
    O["g2"], O["b2"] = arcs(M, "wavg", ye, 1), arcs(M, "wavb", te, 1)
    O["dash"] = [box("da", (-0.62 + 0.14 * i, -0.3, 0.035), (0.08, 0.05, 0.012), M["white"], 0.0) for i in range(11)]
    cyl("sw", (0.05, 0.6, 2.02), 0.40, 0.07, M["white"], 48, (PI / 2, 0, 0)), ring("sw2", (0.05, 0.56, 2.02), 0.40, 0.05, M["dark"], (PI / 2, 0, 0), 48), box("sw3", (0.05, 0.6, 2.50), (0.12, 0.09, 0.11), M["dark"], 0.02)
    for k in range(12):
        a = k * PI / 6
        box("tk", (0.05 + 0.32 * math.sin(a), 0.55, 2.02 + 0.32 * math.cos(a)), (0.022, 0.02, 0.05), M["dark"], 0.0)
    O["hd"] = box("hd", (0, 0, 0), (0.035, 0.02, 0.30), mat("redk", (0.88, 0.16, 0.14), 0.5), 0.004)
    # ---- too near: both melt into one
    st.set("perto", 6.0, 4.8, (0.80, 0.68, 0.52), (0.94, 0.72, 0.44))
    box("wl", (0.62, 0.3, 0.95), (0.20, 1.4, 1.86), mat("brick", (0.74, 0.36, 0.26), 0.9), 0.03)
    for r_ in range(9):
        box("jt", (0.515, 0.3, 0.14 + 0.20 * r_), (0.012, 1.4, 0.018), mat("mort", (0.90, 0.82, 0.72), 0.9), 0.0)
        for k in range(5):
            box("jv", (0.515, -0.32 + 0.30 * k + (0.15 if r_ % 2 else 0), 0.24 + 0.20 * r_), (0.012, 0.018, 0.19), mat("mort", (0.90, 0.82, 0.72), 0.9), 0.0)
    O["y3"] = Boneco(M, you=True, s=1.25)
    O["g3"], O["b3"] = arcs(M, "wavg", ye, 2), arcs(M, "wavb", te, 2)
    # ---- an empty room, a full room
    st.set("sala", 6.0, 4.8, (0.80, 0.68, 0.52), (0.54, 0.64, 0.80))
    box("mid", (0, 0.4, 1.0), (0.07, 2.0, 1.95), M["white"], 0.01)
    so = mat("sofa", (0.72, 0.30, 0.42), 0.9)
    box("s0", (0.62, 0.95, 0.26), (0.86, 0.42, 0.36), so, 0.06), box("s1", (0.62, 1.18, 0.56), (0.86, 0.14, 0.56), so, 0.05)
    for x in (0.24, 1.00):
        box("s2", (x, 0.95, 0.42), (0.13, 0.44, 0.36), so, 0.05)
    box("rug", (0.62, 0.1, 0.035), (0.92, 0.80, 0.03), mat("rug", (0.94, 0.78, 0.44), 0.98), 0.01)
    box("cur", (0.62, 1.55, 1.45), (0.95, 0.08, 1.0), mat("curt", (0.98, 0.62, 0.30), 0.95), 0.03)
    O["y4"], O["y5"] = Boneco(M, you=True, s=0.80), Boneco(M, you=True, s=0.80)
    O["pi"] = [ball("pi", (0, 0, 0), 0.050, mat("wavg", ye, 0.4, emit=ye, strength=0.25), 16) for _ in range(6)]
    O["pj"] = [ball("pj", (0, 0, 0), 0.050, mat("wavg", ye, 0.4, emit=ye, strength=0.25), 16) for _ in range(6)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "canion":
        y = t - T_ASK
        q = t if y < 0 else y
        P = 3.4
        u = (q + 0.05) % P
        shout = u < 0.75
        listen = 1.5 < u < 2.7
        O["you"].set((-0.60, 0.0, 0.03), PI / 2 * 0.72, armL=(1.9, -0.25) if shout else (0.2, 0.2), armR=(1.9, -0.25) if shout else (2.5, 0.10) if listen else (0.2, 0.2), look=(0.0, 0.05), lean=0.10 if shout else 0.0, mouth="laugh" if shout else "o" if listen else "smile", brow=0.8, squash=1.04 if shout else 1.0, t=t, arrow=True)
        for i, o in enumerate(O["go"]):
            v = (u - 0.10 - 0.16 * i) / 1.15
            bow(o, lerp(-0.18, 0.66, v), 0.92, 0.26 + 0.16 * min(1, max(0, v)), 1, 1.0 if 0 < v < 1 else 0.0)
        for i, o in enumerate(O["bk"]):
            v = (u - 1.35 - 0.16 * i) / 1.15
            bow(o, lerp(0.62, -0.16, v), 0.92, 0.42 - 0.14 * min(1, max(0, v)), -1, 0.9 if 0 < v < 1 else 0.0)
        return {"pts": {}, "g": t - T_GUESS, "y": y, "u": u}
    if w == "longe":
        a = t - T_VOLTA
        P = 3.0
        u = min(1.0, (a % P) / 2.4)
        go = u < 0.5
        x = lerp(-0.60, 0.86, u * 2) if go else lerp(0.86, -0.60, u * 2 - 1)
        live = 0 < u < 1
        O["y2"].set((-0.88, 0.0, 0.03), PI / 2 * 0.72, armL=(0.2, 0.2), armR=(0.2, 0.2) if go else (2.5, 0.1), mouth="laugh" if u < 0.12 else "o", brow=0.7, t=t, arrow=False)
        bow(O["g2"][0], x, 0.72, 0.30, 1, 1.4 if go and live else 0.0)
        bow(O["b2"][0], x, 0.72, 0.30, -1, 1.4 if not go and live else 0.0)
        h = 2 * PI * 0.70 * u
        put(O["hd"], (0.05 + 0.13 * S(h), 0.545, 2.02 + 0.13 * C(h)), (0, h, 0), 1.0)
        return {"pts": {}, "a": a, "go": go}
    if w == "perto":
        a = t - T_PERTO
        r = t - T_REGRA
        far = smooth((r - 0.8) / 1.0)                           # step back until it works
        O["y3"].set((lerp(-0.02, -0.72, far), 0.0, 0.03), PI / 2 * 0.72, s=lerp(1.0, 0.72, far), armL=(0.2, 0.2), armR=(0.2, 0.2), walk=-0.9 * far if 0 < far < 1 else None, mouth="laugh" if (a % 1.6) < 0.7 else "o", brow=0.7, look=(0, 0), t=t, arrow=False)
        P = 1.6 if r < 1.8 else 2.6
        u = (a % P if r < 1.8 else (r - 1.8) % P)
        z = lerp(1.18, 0.85, far)
        x0 = lerp(0.34, -0.42, far)
        L = max(0.10, 0.48 - x0)
        for i, o in enumerate(O["g3"]):
            v = (u - 0.14 * i) / (0.35 + 0.8 * far)
            bow(o, x0 + L * v, z, 0.22, 1, 1.0 if 0 < v < 1 else 0.0, -0.35)
        for i, o in enumerate(O["b3"]):
            v = (u - 0.14 * i - (0.18 if far < 0.5 else 1.15)) / (0.35 + 0.8 * far)
            bow(o, 0.48 - L * v, z, 0.24, -1, 1.0 if 0 < v < 1 else 0.0, -0.40)
        return {"pts": {"w": (0.62, -0.5, 2.00), "m": (-0.05, -0.5, 0.42)}, "a": a, "r": r, "far": far}
    if w == "sala":
        a = t - T_SALA
        O["y4"].set((-0.62, 0.55, 0.03), 0.0, mouth="laugh" if a % 2.6 < 0.5 else "o", armL=(0.3, 0.8), armR=(0.3, 0.8), t=t, arrow=False)
        O["y5"].set((0.62, 0.40, 0.03), 0.0, mouth="laugh" if a % 2.6 < 0.5 else "smile", armL=(0.2, 0.2), armR=(0.2, 0.2), t=t + 1, arrow=False)

        def tri(v):
            v = v % 2
            return v if v < 1 else 2 - v
        for i, o in enumerate(O["pi"]):                         # bounces on and on
            r = random.Random(i)
            v = a * 1.05
            x = lerp(-1.08, -0.12, tri(v * (0.9 + 0.2 * r.random()) + r.random() * 2))
            z = lerp(0.12, 1.90, tri(v * (0.7 + 0.25 * r.random()) + r.random() * 2))
            put(o, (x, -0.25, z), None, smooth(a / 0.3))
        for i, o in enumerate(O["pj"]):                         # gets swallowed
            u = (a % 2.6) / 0.9 - 0.06 * i
            an = 0.5 + 0.42 * i
            p = V((0.62, -0.2, 0.72)) + V((0.62 * C(an) * u, 0.1 * u, (0.75 * S(an) - 0.35) * u))
            put(o, tuple(p), None, (1 - smooth((u - 0.55) / 0.4)) if 0 < u < 1 else 0.0)
        return {"pts": {"l": (-0.60, -0.4, 2.08), "r": (0.60, -0.4, 2.08)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "canion":
        if row["y"] < 0 and row["g"] > 0:
            return (["TEM ALGUÉM LÁ?", "A PEDRA FALA?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 60)
        u = row["u"]
        a, b = ("“OI!”", "“…oi! …oi!”") if row["y"] < 0 else ("SEU NOME!", "…seu nome!")
        return (a, None, GOLD, INK, 70) if u < 1.35 else (b, None, TEAL, CREAM, 60)
    if w == "longe":
        return ("O SOM VAI…", None, GOLD, INK, 62) if row["go"] else ("…BATE E VOLTA", None, TEAL, CREAM, 60)
    if w == "perto":
        if row["r"] < 0.8:
            return ("PERTO: VIRA UM SOM SÓ", None, RED, CREAM, 52)
        return ("CERCA DE 17 METROS", None, GOLD, INK, 56)
    return ("O SOFÁ ENGOLE O SOM", None, TEAL, CREAM, 54)


EP = dict(
    end=END, title=("POR QUE O ECO", "RESPONDE?"), counter=counter, fstop=4.0,
    shots=[(0, "canion", (0, 0, 1.12), 4.0, -4, 6), (T_GUESS, "canion", (0, 0, 1.12), 3.8, 4, 6), (T_VOLTA, "canion", (0, 0, 1.12), 3.8, 2, 6), (T_VOLTA, "longe", (0, 0, 1.28), 4.3, -3, 6, "cut"), (T_PERTO, "longe", (0, 0, 1.26), 4.1, 3, 6), (T_PERTO, "perto", (0, 0, 1.18), 4.0, -4, 6, "cut"), (T_REGRA, "perto", (0, 0, 1.16), 3.9, 1, 6), (T_SALA, "perto", (0, 0, 1.12), 3.9, 4, 6),
           (T_SALA, "sala", (0, 0, 1.16), 4.2, -3, 9, "cut"), (T_ASK, "sala", (0, 0, 1.14), 4.0, 3, 9), (T_ASK, "canion", (0, 0, 1.12), 4.0, 4, 6, "cut"), (T_CARD - 0.1, "canion", (0, 0, 1.12), 3.9, -3, 6), (T_CARD + 1.2, "canion", (0, 0, 0.75), 7.2, -3, 6)],
    caps=[(0.0, "VOCÊ GRITA…"), (1.5, "…E ALGUÉM RESPONDE!", GOLD, INK), (T_GUESS, "QUEM É?"), (T_VOLTA, "É A SUA PRÓPRIA VOZ"), (T_VOLTA + 3.0, "340 METROS POR SEGUNDO", GOLD, INK), (T_PERTO, "E NA PAREDE DO QUARTO?"), (T_PERTO + 2.8, "ELA VOLTA RÁPIDO DEMAIS", TEAL, CREAM), (T_REGRA + 0.8, "É PRECISO DISTÂNCIA"), (T_REGRA + 3.0, "AÍ O OUVIDO SEPARA OS DOIS", TEAL, CREAM),
          (T_SALA, "SALA VAZIA E SALA CHEIA"), (T_SALA + 2.8, "TUDO QUE É FOFO ABAFA", GOLD, INK), (T_ASK, "O QUE VOCÊ GRITARIA?")],
    tags=[(T_SALA + 0.5, T_ASK, "l", "VAZIA", CREAM, INK, 0, 28), (T_SALA + 0.5, T_ASK, "r", "CHEIA", CREAM, INK, 0, 28)],
    card=(T_CARD, [(GOLD, "O SOM BATE E VOLTA", "é a sua própria voz"), (TEAL, "PRECISA DE DISTÂNCIA", "cerca de 17 metros"), (RED, "SOFÁ E CORTINA ABAFAM", "por isso a sala vazia ecoa")], "PRÓXIMO: POR QUE A CASQUINHA COÇA?"),
    cues=[(0.1, "clonk.wav", 0.35), (1.45, "clonk.wav", 0.14), (3.5, "clonk.wav", 0.3), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_VOLTA + 0.1, "boing.wav", 0.3), (T_VOLTA + 1.2, "knock.wav", 0.3), (T_VOLTA + 2.4, "boing.wav", 0.15), (T_VOLTA + 3.1, "boing.wav", 0.3), (T_VOLTA + 4.2, "knock.wav", 0.3),
          (T_PERTO + 0.1, "clonk.wav", 0.3), (T_PERTO + 1.7, "clonk.wav", 0.3), (T_PERTO + 3.3, "clonk.wav", 0.3), (T_REGRA + 0.8, "slide-down.wav", 0.2), (T_REGRA + 1.9, "clonk.wav", 0.35), (T_REGRA + 3.1, "clonk.wav", 0.16), (T_SALA + 0.2, "boing.wav", 0.3), (T_SALA + 2.8, "ding.wav", 0.3), (T_ASK + 0.1, "clonk.wav", 0.35), (T_ASK + 1.45, "clonk.wav", 0.14), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

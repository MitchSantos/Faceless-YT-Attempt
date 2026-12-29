"""CuboLab EP177: "Pra que serve a sobrancelha?" (it is how we know you). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_SUOR, T_TESTE, T_QUEM, T_FALA, T_ASK, T_CARD = 4.2, 7.8, 13.6, 19.8, 25.4, 32.4, 36.8


def bare(b, brows=1.0, eyes=True):
    """Take the eyebrows (0..1) or the eyes off a face; call after .set()."""
    for o in b.brow:
        o.scale = (max(1e-4, brows),) * 3
    if not eyes:
        for o in b.eye:
            o.scale = (1e-4,) * 3


def build(st):
    M = st.M
    O = {}
    # ---- in front of the mirror
    st.set("rosto", 6.0, 4.8, (0.80, 0.68, 0.52), (0.56, 0.76, 0.82))
    O["you"] = Boneco(M, you=True, s=2.35)
    O["fly"] = [box("fb", (0, 0, 0), (0.24, 0.055, 0.055), M["hair"][0], 0.02) for _ in range(2)]
    # ---- the old idea: a little roof for the eyes
    st.set("suor", 6.0, 4.8, (0.80, 0.68, 0.52), (0.96, 0.68, 0.42))
    O["b2"] = Boneco(M, you=True, s=2.6)
    O["sw"] = [ball("sw", (0, 0, 0), 0.050, mat("swm", (0.30, 0.68, 0.98), 0.2), 16) for _ in range(10)]
    # ---- the test
    st.set("teste", 6.0, 4.8, (0.80, 0.68, 0.52), (0.44, 0.40, 0.62))
    O["b3"] = [Boneco(M, shirt=i, skin=2, hair=0, s=1.42) for i in (2, 2)]
    for x in (-0.60, 0.60):
        for a, b, c, d in ((0, 0.56, 1.06, 0.07), (0, -0.56, 1.06, 0.07), (0.50, 0, 0.07, 1.06), (-0.50, 0, 0.07, 1.06)):
            box("fr", (x + a, -0.10, 1.32 + b), (c, 0.08, d), mat("goldf", (0.92, 0.70, 0.30), 0.5), 0.02)
        box("fw", (x, 0.62, 1.32), (1.0, 0.03, 1.08), mat("fwall", (0.86, 0.90, 0.88), 0.9), 0.0)
    O["q"] = [text("?", (0, 0, 0), 0.40, mat("qm", (1.0, 0.78, 0.14), 0.4, emit=(1, 0.65, 0.05), strength=0.4)) for _ in range(2)]
    O["bar"] = [box("ba", (0, 0, 0), (0.16, 0.06, 1.0), m, 0.02) for m in (mat("goldg", (1.0, 0.74, 0.12), 0.5), mat("redk", (0.88, 0.16, 0.14), 0.5))]
    # ---- brows that talk
    st.set("fala", 6.0, 4.8, (0.80, 0.68, 0.52), (0.94, 0.78, 0.52))
    O["b5"] = Boneco(M, you=True, s=2.5)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "rosto":
        y = t - T_ASK
        if y < 0:
            # they hop off the face, circle and come back
            off = smooth((t - 1.7) / 0.35)
            b = O["you"].set((0.0, 0.2, 0.03), 0.05 * S(t), armL=(0.2, 0.15), armR=(0.2, 0.15), look=(0.10 * S(t * 1.3), 0.02), mouth="smile" if t < 1.7 else "o", brow=0.6 * S(t * 3) if t < 1.7 else 0.0, t=t, arrow=False)
            bare(b, 1.0 if t < 1.7 else 0.0)
            for i, o in enumerate(O["fly"]):
                s = (-1, 1)[i]
                p0 = b.at((s * 0.10, -0.215, 0.292))
                a = t * 2.6 + i * PI
                p1 = V((0.80 * C(a), -0.62, 2.02 + 0.18 * S(a)))
                p = p0.lerp(p1, off)
                put(o, tuple(p), (0, 0.35 * S(t * 14 + i) * off, 0), 1.0 if t >= 1.7 else 0.0)
        else:                                                   # one alone goes up
            u = smooth(((y % 2.0) - 0.3) / 0.2) * (1 - smooth(((y % 2.0) - 1.4) / 0.2))
            b = O["you"].set((0.0, 0.2, 0.03), 0.0, armL=(0.2, 0.15), armR=(0.2, 0.15), look=(0.12 * S(t * 1.1), 0.0), tilt=0.06 * u, mouth="flat" if u > 0.5 else "smile", brow=0.0, t=t, arrow=False)
            bare(b, 1.0)
            side = int(y / 2.0) % 2
            b.brow[side].location.z += 0.045 * u
            for o in O["fly"]:
                put(o, (0, 0, -5), None, 0.0)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "suor":
        a = t - T_SUOR
        b = O["b2"].set((0.0, 0.3, 0.03), 0.0, look=(0, 0), mouth="flat" if a < 3.0 else "smile", brow=0.0, eyes=1.0, t=None, arrow=False)
        bare(b, 1.45)
        for i, o in enumerate(O["sw"]):
            s = -1 if i % 2 else 1
            u = (a * 0.55 + i * 0.1) % 1
            x0 = s * (0.05 + 0.10 * ((i * 0.618) % 1))
            if u < 0.40:
                p = (x0, lerp(0.345, 0.318, u / 0.40))
            elif u < 0.65:
                q = (u - 0.40) / 0.25
                p = (lerp(x0, s * 0.185, q), 0.318 - 0.012 * q)
            else:
                q = (u - 0.65) / 0.35
                p = (s * (0.185 + 0.012 * q), 0.306 - 0.30 * q * q)
            v = b.at((p[0], -0.215, p[1]))
            put(o, tuple(v), None, smooth(u / 0.08) * smooth((1 - u) / 0.1))
        return {"pts": {"o": (0.0, -0.5, 0.60)}, "a": a}
    if w == "teste":
        a, c = t - T_TESTE, t - T_QUEM
        for i, b in enumerate(O["b3"]):
            x = (-0.60, 0.60)[i]
            b.set((x, 0.25, 0.29), 0.0, look=(0.04 * S(t + i), 0), mouth="smile", brow=0.2, t=None, arrow=False)
            off = a > 1.4
            for g in b.leg:
                g.scale = (1e-4,) * 3
            bare(b, 1.0 if i == 0 or not off else 0.0, not (i == 0 and off))
        for i, o in enumerate(O["q"]):
            put(o, ((-0.60, 0.60)[i], -0.25, 2.12 + 0.03 * S(t * 5)), None, pop(a, 2.4, 0.3) if c < 1.4 else 0.0)
        for i, (o, h) in enumerate(zip(O["bar"], (0.26, 0.56))):
            k = smooth((c - 1.2 - 0.3 * i) / 0.7)
            put(o, ((-0.60, 0.60)[i], -0.35, 0.06 + 0.5 * h * k), None, (1, 1, max(1e-3, h * k)) if k > 0.01 else 0.0)
        return {"pts": {"l": (-0.60, -0.4, 0.64), "r": (0.60, -0.4, 0.64)}, "a": a, "c": c}
    if w == "fala":
        a = t - T_FALA
        n = min(3, int(a / 1.75))
        u = a - 1.75 * n
        k = smooth(u / 0.15)
        b = O["b5"].set((0.0, 0.2, 0.03), 0.0, armL=(0.2, 0.15), armR=(2.4, 0.1 + 0.2 * S(t * 9)) if n == 0 else (0.2, 0.15), look=(0, 0), mouth=("smile", "flat", "o", "flat")[n], brow=0.0, eyes=(1.0, 0.75, 1.15, 0.8)[n], t=None, arrow=False)
        bare(b, 1.25)
        for i, q in enumerate((-1, 1)):
            z, r = b.brow[i].location.z, 0.0
            if n == 0:
                z += 0.040 * (S(PI * min(1, u / 0.35)) + S(PI * min(1, max(0, (u - 0.5) / 0.35))))
            elif n == 1:
                z -= 0.018 * k
                r = 0.45 * q * k
            elif n == 2:
                z += 0.040 * k
                r = -0.10 * q * k
            else:
                z += 0.048 * k if i == 1 else -0.010 * k
            b.brow[i].location.z = z
            b.brow[i].rotation_euler = (0, -r, 0)
        return {"pts": {}, "a": a, "n": n}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "rosto":
        if row["y"] > 0:
            return ("SÓ UMA DE CADA VEZ!", None, GOLD, INK, 56)
        return ("TÁ TUDO NORMAL…", None, CREAM, INK, 58) if t < 1.7 else ("EI! VOLTA AQUI!", None, RED, CREAM, 60) if row["g"] < 0 else (["É SÓ ENFEITE?", "É PRA FAZER SOMBRA?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 56)
    if w == "suor":
        return ("IDEIA ANTIGA: O SUOR", None, CREAM, INK, 54) if row["a"] < 2.8 else ("ELE DESVIA DO OLHO", None, TEAL, CREAM, 56)
    if w == "teste":
        if row["c"] > 1.2:
            return ("SEM SOBRANCELHA!", None, RED, CREAM, 60)
        return ("ROSTOS FAMOSOS", "TESTE DE 2003", CREAM, INK, 58) if row["a"] < 2.4 else ("QUAL É MAIS DIFÍCIL?", None, GOLD, INK, 54)
    return (("“OI!”", "“TÔ BRAVO!”", "“SÉRIO?!”", "“DUVIDO…”")[row["n"]], None, (GOLD, RED, TEAL, CREAM)[row["n"]], (INK, CREAM, CREAM, INK)[row["n"]], 66)


EP = dict(
    end=END, title=("PRA QUE SERVE", "A SOBRANCELHA?"), counter=counter, fstop=4.0,
    shots=[(0, "rosto", (0, 0, 1.62), 3.9, -5, 4), (T_GUESS, "rosto", (0, 0, 1.62), 3.7, 4, 4), (T_SUOR, "rosto", (0, 0, 1.62), 3.7, 2, 4), (T_SUOR, "suor", (0, 0, 1.78), 3.2, -4, 3, "cut"), (T_TESTE, "suor", (0, 0, 1.78), 3.0, 4, 3), (T_TESTE, "teste", (0, 0, 1.22), 4.2, -3, 4, "cut"), (T_QUEM, "teste", (0, 0, 1.20), 4.1, 1, 4), (T_FALA, "teste", (0, 0, 1.18), 4.0, 3, 4),
           (T_FALA, "fala", (0, 0, 1.68), 3.7, -4, 3, "cut"), (T_ASK, "fala", (0, 0, 1.70), 3.4, 4, 3), (T_ASK, "rosto", (0, 0, 1.62), 3.7, 3, 4, "cut"), (T_CARD - 0.1, "rosto", (0, 0, 1.62), 3.6, -3, 4), (T_CARD + 1.2, "rosto", (0, 0, 0.90), 7.4, -3, 6)],
    caps=[(0.0, "OLHA BEM PRO ROSTO"), (1.7, "E SE ELAS FUGISSEM?", GOLD, INK), (T_GUESS, "FAZ FALTA?"), (T_SUOR, "PARECE UM TELHADINHO"), (T_SUOR + 2.8, "MAS TEM COISA MELHOR", GOLD, INK), (T_TESTE, "TIRARAM OS OLHOS DE UM"), (T_TESTE + 2.4, "E AS SOBRANCELHAS DO OUTRO", TEAL, CREAM), (T_QUEM + 1.2, "ERRARAM MAIS ESSE AQUI", GOLD, INK),
          (T_FALA, "E ELAS FALAM SOZINHAS"), (T_FALA + 3.5, "SEM UMA PALAVRA", GOLD, INK), (T_ASK, "VOCÊ CONSEGUE?")],
    tags=[(T_TESTE + 1.5, T_QUEM + 1.2, "l", "SEM OLHOS", CREAM, INK, 0, 26), (T_TESTE + 1.5, T_QUEM + 1.2, "r", "SEM SOBRANCELHA", CREAM, INK, 0, 24)],
    card=(T_CARD, [(TEAL, "DESVIA O SUOR", "um telhadinho pro olho"), (RED, "DIZ QUEM É VOCÊ", "sem ela, erram mais"), (GOLD, "FALA SEM PALAVRAS", "oi, sério, duvido")], "PRÓXIMO: SUCO DEPOIS DA PASTA DE DENTE"),
    cues=[(0.3, "squeak.wav", 0.15), (1.7, "boing.wav", 0.35), (2.3, "slide-down.wav", 0.2), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_SUOR + 0.6, "drip.wav", 0.3), (T_SUOR + 1.8, "drip.wav", 0.3), (T_SUOR + 2.8, "ding.wav", 0.3), (T_TESTE + 1.4, "puff.wav", 0.35), (T_TESTE + 2.4, "ding.wav", 0.3), (T_QUEM + 1.5, "slide-down.wav", 0.2), (T_QUEM + 2.0, "power-up.wav", 0.3)]
    + [(T_FALA + 1.75 * i + 0.05, ("squeak.wav", "clonk.wav", "boing.wav", "squeak.wav")[i], 0.25) for i in range(4)] + [(T_ASK, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

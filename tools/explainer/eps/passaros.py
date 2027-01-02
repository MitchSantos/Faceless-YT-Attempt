"""CuboLab EP164: "Por que os pássaros voam em V?" (riding on the air of the one in front). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import arrow, cloud  # noqa: E402

END = 42.0
T_GUESS, T_TIP, T_RIDE, T_HEART, T_SWAP, T_ASK, T_CARD = 4.2, 7.8, 13.6, 19.6, 26.0, 32.4, 36.8


class Bird:
    """A clay goose seen from above: it lies in the picture plane, beak up (+z), back to the camera (-y)."""

    def __init__(self, M, col=(0.62, 0.50, 0.40), n="", neck=(0.22, 0.20, 0.20), bill=(0.98, 0.62, 0.20)):
        a, b, c = mat("bd" + n, col, 0.85), mat("bn" + n, neck, 0.8), mat("bw" + n, tuple(x * 0.72 for x in col), 0.85)
        self.root = empty("bird")
        q = [blob("b0", (0, 0, 0), (0.115, 0.095, 0.24), a, 28), tube("b1", [(0, -0.01, 0.17), (0, -0.02, 0.33), (0, -0.02, 0.47)], 0.045, b, taper=[1.35, 1.0, 0.95]), blob("b2", (0, -0.02, 0.51), (0.060, 0.056, 0.075), b, 22), prism("b3", [(-0.026, 0), (0.026, 0), (0, 0.10)], 0.03, mat("bk" + n, bill, 0.5), (0, -0.02, 0.57), 0.008), prism("b4", [(-0.095, -0.33), (0.095, -0.33), (0.045, -0.16), (-0.045, -0.16)], 0.045, mat("bt" + n, (0.95, 0.94, 0.90), 0.85), (0, 0.0, 0.0), 0.012)]
        for s in (-1, 1):
            q.append(ball("b5", (s * 0.046, -0.052, 0.535), 0.015, M["eye"], 10))
        for o in q:
            o.parent = self.root
        self.wing = []
        for s in (-1, 1):
            g = empty("wg", (s * 0.07, -0.02, 0.06), self.root)
            prism("w0", [(0, -0.12), (0, 0.12), (s * 0.26, 0.17), (s * 0.40, 0.13), (s * 0.40, -0.06), (s * 0.24, -0.11)], 0.045, a, (0, 0, 0), 0.015).parent = g
            h = empty("wh", (s * 0.38, 0, 0.03), g)
            prism("w1", [(0, -0.09), (0, 0.10), (s * 0.18, 0.05), (s * 0.36, -0.10), (s * 0.40, -0.19), (s * 0.24, -0.15)], 0.036, c, (0, 0, 0), 0.012).parent = h
            self.wing.append((g, h, s))

    def set(self, loc, s=1.0, a=0.0, flap=0.0, amp=0.55):
        """a: turn in the picture plane; flap: phase of the wing beat."""
        self.root.matrix_basis = T(V(loc)) @ R(a, 4, "Y") @ cena.Matrix.Scale(max(1e-4, s), 4)
        for g, h, sg in self.wing:
            g.rotation_euler = (0, 0, -sg * amp * math.sin(flap))
            h.rotation_euler = (0, 0, -sg * amp * 0.8 * math.sin(flap - 0.9))
        return self


def spiral(cx, cz, r0, r1, turns, ph, y, n=60, sg=1):
    return [(cx + sg * lerp(r0, r1, k / n) * math.cos(ph + 2 * PI * turns * k / n), y, cz + lerp(r0, r1, k / n) * math.sin(ph + 2 * PI * turns * k / n)) for k in range(n + 1)]


def heart(m, name):
    P = []
    for k in range(40):
        a = 2 * PI * k / 40
        P.append((0.16 * math.sin(a) ** 3, 0.01 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))))
    return prism(name, P, 0.09, m, (0, 0, 0), 0.02)


def sky(st, name, wall, n=5):
    st.set(name, 6.2, 4.8, (0.52, 0.70, 0.40), wall)
    return [cloud(mat("cldm", (0.97, 0.98, 1.0), 0.9), (0, 0, 0), 1.0, 0.10) for _ in range(n)]


def drift(cl, t, v, y=1.5, k=1.0, xs=(-1.0, 0.9, -0.3, 1.2, -1.3)):
    for i, o in enumerate(cl):
        z = 3.9 - ((t * v + i * 1.02) % 4.6)
        put(o, (xs[i % 5], y, z), None, k * (0.75 + 0.25 * (i % 2)) * smooth((z - 0.35) / 0.45) * smooth((3.9 - z) / 0.25))


def build(st):
    M = st.M
    O = {}
    # ---- the V
    O["c1"] = sky(st, "ceu", (0.56, 0.80, 0.94))
    O["b1"] = [Bird(M) for _ in range(5)]
    O["you"] = Boneco(M, you=True, s=0.90)
    # ---- one bird from the front: what its wingtips do
    O["c2"] = sky(st, "ponta", (0.30, 0.46, 0.66), 3)
    gs, ds = mat("gsb", (0.62, 0.50, 0.40), 0.85), mat("gsn", (0.22, 0.20, 0.20), 0.8)
    O["fr"] = []
    for k in range(2):
        e = empty("front")
        q = [blob("f0", (0, 0, 0), (0.17, 0.30, 0.15), gs, 28), blob("f1", (0, -0.30, 0.10), (0.085, 0.10, 0.085), ds, 24), prism("f2", [(-0.036, -0.02), (0.036, -0.02), (0.0, 0.035)], 0.13, mat("bk", (0.98, 0.62, 0.20), 0.5), (0, -0.42, 0.085), 0.01)]
        for s in (-1, 1):
            q += [ball("f3", (s * 0.050, -0.372, 0.135), 0.019, M["eye"], 12)]
        for o in q:
            o.parent = e
        ws = []
        for s in (-1, 1):
            o = tube("fw", [(0, 0, 0)] * 13, 0.052, gs, taper=[1.5, 1.4, 1.3, 1.2, 1.1, 1.0, 0.95, 0.85, 0.75, 0.65, 0.5, 0.4, 0.25])
            ws.append((o, s))
        O["fr"].append((e, ws))
    te, re = mat("tealg", (0.12, 0.78, 0.72), 0.4, emit=(0.05, 0.65, 0.55), strength=0.25), mat("redg", (0.94, 0.34, 0.26), 0.4, emit=(1, 0.15, 0.08), strength=0.15)
    O["sp"] = [tube("spr", [(0, 0, 0)] * 61, 0.024, M["white"], taper=[0.3 + 0.9 * k / 60 for k in range(61)]) for _ in (0, 1)]
    O["up"], O["dn"] = [arrow("up", te, 0.44, 0.11) for _ in range(4)], [arrow("dn", re, 0.36, 0.10) for _ in range(4)]
    # ---- hearts
    O["c4"] = sky(st, "coracao", (0.94, 0.72, 0.56), 4)
    pel = dict(col=(0.93, 0.90, 0.84), n="p", neck=(0.96, 0.94, 0.90), bill=(0.98, 0.70, 0.30))
    O["p1"] = Bird(M, **pel)
    O["p3"] = [Bird(M, **pel) for _ in range(3)]
    hm = mat("heartm", (0.90, 0.16, 0.18), 0.4, emit=(1, 0.05, 0.05), strength=0.15)
    O["h1"], O["h2"] = heart(hm, "h1"), heart(hm, "h2")
    box("div", (-0.36, 0.9, 1.6), (0.03, 0.04, 2.4), M["white"], 0.01)
    # ---- the leader gets tired
    O["c5"] = sky(st, "troca", (0.62, 0.62, 0.86))
    O["b5"] = [Bird(M, *(((0.90, 0.46, 0.30), "o") if i == 0 else ((0.30, 0.62, 0.66), "t") if i == 1 else ((0.62, 0.50, 0.40), ""))) for i in range(5)]
    O["zz"] = [ball("sw", (0, 0, 0), 0.030, mat("watb", (0.34, 0.68, 0.94), 0.2), 12) for _ in range(4)]
    return O


VPOS = [(0, 0), (-0.46, -0.52), (0.46, -0.52), (-0.90, -1.04), (0.90, -1.04)]
MESS = [(0.46, 0.42), (-0.82, 0.46), (-0.16, -0.12), (0.88, -0.36), (-0.70, -0.52)]


def front(O, k, x, z, t, s=1.0, amp=0.16, ph=0.0):
    e, ws = O["fr"][k]
    f = math.sin(t * 5 + ph)
    show(e, s > 0.01)
    e.matrix_basis = T((x, 0.0, z - 0.04 * f * s)) @ cena.Matrix.Scale(max(1e-4, s), 4)
    for o, sg in ws:
        show(o, s > 0.01)
        P = [(x + sg * s * (0.10 + 0.98 * u), 0.02, z + s * (0.05 + 0.10 * math.sin(u * 2.2) + amp * f * u ** 1.4)) for u in [j / 12 for j in range(13)]]
        retube(o, P, [q * s for q in (1.5, 1.4, 1.3, 1.2, 1.1, 1.0, 0.95, 0.85, 0.75, 0.65, 0.5, 0.4, 0.25)])


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "ceu":
        y = t - T_ASK
        drift(O["c1"], t, 0.75)
        k = smooth(t / 1.5) if y < 0 else 1.0
        for i, b in enumerate(O["b1"]):
            vx, vz = VPOS[i]
            m = MESS[i]                                         # first a mess, then a V
            p = V((m[0], 0, 1.92 + m[1])).lerp(V((vx, 0, 2.34 + vz)), k)
            b.set((p.x + 0.015 * S(t * 2 + i), 0.55 + 0.02 * i, p.z + 0.02 * S(t * 3 + i * 1.3)), 0.52, 0.45 * S(i * 3.1 + 1) * (1 - k), t * 8 - 0.7 * abs(vx) * 3)
        O["you"].set((0.02, 0.0, 0.03), PI if y < 0 else 0.0, armL=(0.2, 0.1) if y < 0 else (0.1, 2.0 + 0.4 * S(t * 7)), armR=(0.2 + 2.2 * (0.6 < t < 7.8), 0.3) if y < 0 else (0.1, 2.0 - 0.4 * S(t * 7)), look=(0, 0.35 if y < 0 else 0.1), mouth="laugh", t=t, arrow=True)
        return {"pts": {"a": (0.36, 0.2, 2.52), "b": (-0.90, 0.2, 0.94)}, "g": t - T_GUESS, "y": y}
    if w == "ponta":
        a = t - T_TIP
        b = t - T_RIDE
        for o, (x, z, k) in zip(O["c2"], ((0.62, 2.48, 0.80), (-0.30, 1.86, 0.60), (-1.0, 0.95, 0.70))):      # below the caption
            put(o, (x, 1.6, z), None, k)
        m = smooth(b / 1.0)                                     # the camera finds the wingtip, the second bird comes in
        x0, z0 = lerp(0.0, -0.74, m), lerp(1.55, 1.90, m)
        s = lerp(0.80, 0.74, m)
        front(O, 0, x0, z0, t, s)
        k = pop(a, 0.8, 0.4)
        for i, (o, sg) in enumerate(zip(O["sp"], (-1, 1))):
            tip = x0 + sg * s * 1.12
            r = 0.27 * s
            retube(o, spiral(tip, z0 + 0.10, 0.03, r, 1.8, -t * 5.0 + 1.0, -0.12, sg=-sg), [max(1e-3, k) * (0.3 + 0.9 * j / 60) for j in range(61)])
        for i, o in enumerate(O["up"]):
            sg = -1 if i < 2 else 1
            tip = x0 + sg * s * 1.12
            u = (t * 0.9 + i * 0.5) % 1
            only = 1.0 if m < 0.5 or sg > 0 else 0.0
            put(o, (tip + sg * s * (0.14 if i % 2 else 0.26) + (0.10 * m if i % 2 else 0.30 * m), -0.25 if m < 0.5 else 0.35, z0 - (0.62 + 0.10 * m) * s + 0.30 * u), (0, -PI / 2, 0), only * pop(a, 2.2, 0.3) * S(PI * u) * 0.95)
        for i, o in enumerate(O["dn"]):
            sg = -1 if i < 2 else 1
            u = (t * 0.9 + i * 0.5) % 1
            put(o, (x0 + sg * s * (0.36 if i % 2 else 0.62), -0.25, z0 - 0.22 * s - 0.30 * u), (0, PI / 2, 0), pop(a, 1.4, 0.3) * S(PI * u) * 0.80 * (1 - m))
        x2 = lerp(2.4, 0.86, smooth((b - 0.5) / 1.2))
        front(O, 1, x2, lerp(1.10, 1.42, smooth((b - 1.6) / 0.8)), t, 0.74 if b > 0.45 else 0.0, 0.11, 0.8)
        return {"pts": {"u": (1.02, -0.6, 0.84), "u2": (0.34, -0.6, 0.90)}, "a": a, "b": b}
    if w == "coracao":
        a = t - T_HEART
        drift(O["c4"], t, 0.6)
        O["p1"].set((-0.86, 0.45, 1.88 + 0.02 * S(t * 3)), 0.54, 0.0, t * 9.5)
        for i, b in enumerate(O["p3"]):
            vx, vz = ((0, 0), (-0.37, -0.46), (0.37, -0.46))[i]
            b.set((0.52 + vx, 0.45, 2.10 + vz + 0.02 * S(t * 3 + i)), 0.42, 0.0, t * 6.0 - i)
        beat = lambda f: 1 + 0.26 * max(0.0, S(t * 2 * PI * f)) ** 3    # noqa: E731
        put(O["h1"], (-0.86, -0.30, 0.98), None, 1.25 * beat(2.2))
        put(O["h2"], (0.52, -0.30, 0.98), None, 1.25 * beat(1.2))
        return {"pts": {"a": (-0.86, -0.6, 0.56), "b": (0.52, -0.6, 0.56)}, "a": a}
    if w == "troca":
        a = t - T_SWAP
        drift(O["c5"], t, 0.75)
        u = smooth((a - 2.0) / 1.7)
        base = lambda i: V((VPOS[i][0], 0.5, 2.24 + VPOS[i][1]))    # noqa: E731
        for i, b in enumerate(O["b5"]):
            p = base(i)
            f, am = 8.0, 0.55
            if i == 0:                                          # the leader falls back on the outside, number two moves up
                p = base(0).lerp(base(1), u) + V((-0.34 * S(PI * u), -0.10, 0.0))
                f = lerp(5.0, 7.0, u)
            elif i == 1:
                p = base(1).lerp(base(0), u) + V((0.10 * S(PI * u), 0.10, 0.10 * S(PI * u)))
            b.set((p.x, p.y, p.z + 0.02 * S(t * 3 + i) - (0.05 * abs(S(t * 2.4)) if i == 0 and u < 0.1 else 0)), 0.53, 0.0, t * f - i * 0.8, am)
        q = base(0)
        for i, o in enumerate(O["zz"]):
            v = (t * 1.2 + i / 4) % 1
            sg = -1 if i % 2 else 1
            put(o, (q.x + sg * (0.07 + 0.22 * v), 0.25, q.z + 0.32 - 0.35 * v * v), None, (1 - v) * 1.1 if a < 2.2 else 0.0)
        return {"pts": {"l": (0.40, 0.2, 2.44)}, "a": a, "u": u}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "ceu":
        if row["y"] > 0:
            return ("NA FRENTE OU ATRÁS?", None, GOLD, INK, 56)
        return ("BAGUNÇA… VIROU V!", None, CREAM, INK, 56) if row["g"] < 0 else (["É PRA FICAR BONITO?", "TÁ SEGUINDO O LÍDER?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 52)
    if w == "ponta":
        return ("REDEMOINHO NA PONTA", None, CREAM, INK, 54) if row["a"] < 2.2 else ("DO LADO, O AR SOBE", None, TEAL, CREAM, 56) if row["b"] < 0.4 else ("CARONA DE AR!", None, GOLD, INK, 62)
    if w == "coracao":
        return ("PELICANOS EM V", "O CORAÇÃO BATE MAIS CALMO", TEAL, CREAM, 60) if row["a"] < 3.4 else ("CERCA DE 11% MENOS", "NUM MODELO COM ÍBIS", GOLD, INK, 56)
    return ("O LÍDER NÃO TEM CARONA", None, RED, CREAM, 50) if row["a"] < 2.0 else ("TROCA!", None, GOLD, INK)


EP = dict(
    end=END, title=("POR QUE OS PÁSSAROS", "VOAM EM V?"), counter=counter, fstop=4.0,
    shots=[(0, "ceu", (0, 0, 1.55), 4.8, -3, 3), (T_GUESS, "ceu", (0, 0, 1.52), 4.6, 3, 3), (T_TIP, "ceu", (0, 0, 1.55), 4.5, -2, 3), (T_TIP, "ponta", (0, 0, 1.42), 4.7, -3, 3, "cut"), (T_RIDE, "ponta", (0, 0, 1.42), 4.6, 0, 3), (T_HEART, "ponta", (0, 0, 1.42), 4.5, 3, 3), (T_HEART, "coracao", (-0.05, 0, 1.45), 4.7, -3, 3, "cut"), (T_SWAP, "coracao", (-0.05, 0, 1.45), 4.5, 3, 3), (T_SWAP, "troca", (0, 0, 1.50), 4.7, -3, 3, "cut"), (T_ASK, "troca", (0, 0, 1.50), 4.5, 3, 3),
           (T_ASK, "ceu", (0, 0, 1.52), 4.7, 3, 3, "cut"), (T_CARD - 0.1, "ceu", (0, 0, 1.52), 4.6, -3, 3), (T_CARD + 1.2, "ceu", (0, 0, 0.90), 7.6, -3, 4)],
    caps=[(0.0, "ELES PODIAM IR DE QUALQUER JEITO"), (1.9, "MAS ESCOLHEM O V", GOLD, INK), (T_GUESS, "PRA QUÊ?"), (T_TIP, "A ASA EMPURRA O AR PRA BAIXO"), (T_TIP + 2.2, "NA PONTA, ELE SOBE DE VOLTA", TEAL, CREAM), (T_RIDE, "O DE TRÁS ENCAIXA A ASA ALI"), (T_RIDE + 2.6, "E GANHA UM EMPURRÃOZINHO", GOLD, INK), (T_HEART, "MEDIRAM O CORAÇÃO DE PELICANOS"), (T_HEART + 1.9, "EM V, ELE BATE MAIS DEVAGAR", TEAL, CREAM), (T_HEART + 3.6, "CONTA NOVA: MENOS ESFORÇO", GOLD, INK), (T_SWAP, "E O COITADO DA FRENTE?"), (T_SWAP + 2.0, "ELES TROCAM DE LUGAR", GOLD, INK), (T_SWAP + 4.2, "CADA UM PUXA UM POUCO", TEAL, CREAM), (T_ASK, "SE VOCÊ FOSSE UM DELES:"), (T_ASK + 1.6, "LÍDER OU CARONA?", GOLD, INK)],
    tags=[(T_TIP + 2.6, T_RIDE, "u", "SOBE", TEAL, CREAM, 0, 30), (T_RIDE + 1.8, T_HEART, "u2", "AR SUBINDO", TEAL, CREAM, 0, 28), (T_HEART + 0.4, T_SWAP, "a", "SOZINHO", RED, CREAM, 0, 30), (T_HEART + 0.4, T_SWAP, "b", "EM V", TEAL, CREAM, 0, 30), (T_SWAP + 0.4, T_SWAP + 1.9, "l", "LÍDER", RED, CREAM, 0, 30), (T_ASK + 0.4, T_CARD, "a", "LÍDER", RED, CREAM, 0, 30), (T_ASK + 0.4, T_CARD, "b", "CARONA", TEAL, CREAM, 0, 30)],
    card=(T_CARD, [(TEAL, "O AR SOBE DO LADO", "bem na ponta da asa da frente"), (GOLD, "QUEM VEM ATRÁS APROVEITA", "e gasta menos energia"), (RED, "O DA FRENTE CANSA", "por isso eles trocam de lugar")], "PRÓXIMO: PRA ONDE VAI A CERA DA VELA?"),
    cues=[(0.1, "wind_mighty.wav", 0.12), (1.5, "ding.wav", 0.35), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_TIP, "wind_mighty.wav", 0.10), (T_TIP + 1.4, "slide-down.wav", 0.25), (T_TIP + 2.2, "power-up.wav", 0.35), (T_RIDE + 0.5, "puff.wav", 0.3), (T_RIDE + 2.6, "ding.wav", 0.4), (T_HEART + 0.3, "knock.wav", 0.35), (T_HEART + 0.75, "knock.wav", 0.35), (T_HEART + 1.2, "knock.wav", 0.35), (T_HEART + 1.9, "ding.wav", 0.35), (T_HEART + 2.5, "knock.wav", 0.25), (T_HEART + 3.35, "knock.wav", 0.25), (T_SWAP + 0.3, "puff.wav", 0.3), (T_SWAP + 1.2, "puff.wav", 0.25), (T_SWAP + 2.0, "zip-up.wav", 0.3), (T_SWAP + 3.7, "ding.wav", 0.4), (T_ASK, "wind_mighty.wav", 0.10), (T_ASK + 1.6, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

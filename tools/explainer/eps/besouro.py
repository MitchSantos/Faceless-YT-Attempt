"""CuboLab EP71: "E se você tivesse força de besouro?" Facts and sources: docs/explainer/SLATE3.md."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_NORMAL, T_BUG, T_PULL, T_WHY, T_WEAK, T_SIZE, T_CARD = 6.0, 11.0, 16.4, 22.6, 27.0, 31.4, 36.8


def bus(name, body):
    """A double-decker as one mesh, 1.55 long, 0.95 high, wheels down, looking at us with its long side."""
    dk, gl, wh = mat("tyre", (0.10, 0.10, 0.11)), mat("bwin", (0.55, 0.74, 0.84), 0.2), mat("bwhite", (0.94, 0.92, 0.86))
    p = [box("b", (0, 0, 0.56), (1.55, 0.50, 0.78), body, 0.07), box("b", (0, 0, 0.555), (1.565, 0.515, 0.05), wh, 0.01)]
    for z in (0.375, 0.755):
        for i in range(5):
            for y in (-1, 1):
                p.append(box("w", (-0.58 + 0.29 * i, y * 0.252, z), (0.235, 0.02, 0.19), gl, 0.015))
    for x in (-0.50, 0.50):
        for y in (-1, 1):
            p += [cyl("y", (x, y * 0.20, 0.155), 0.150, 0.13, dk, 24, (PI / 2, 0, 0)), cyl("y", (x, y * 0.268, 0.155), 0.07, 0.02, wh, 16, (PI / 2, 0, 0))]
    p += [ball("l", (0.775, -0.16, 0.28), 0.04, wh, 12), ball("l", (0.775, 0.16, 0.28), 0.04, wh, 12)]
    return merge(name, p)


class Bug:
    """The horned dung beetle in clay: walks along x, the head at +x."""

    def __init__(self, name, M):
        sh, sh2, dk = mat("shell", (0.13, 0.12, 0.15), 0.22), mat("shell2", (0.24, 0.17, 0.20), 0.25), mat("bugd", (0.10, 0.08, 0.09), 0.4)
        self.g = empty(name)
        q = [blob("ab", (-0.20, 0, 0.36), (0.44, 0.36, 0.27), sh, 36), blob("th", (0.24, 0, 0.36), (0.25, 0.33, 0.235), sh2, 32), blob("hd", (0.50, 0, 0.27), (0.17, 0.19, 0.11), sh, 28), blob("fr", (0.60, 0, 0.235), (0.12, 0.17, 0.06), sh2, 24)]
        q.append(tube("sp", bez([(0.06, 0, 0.60), (-0.12, 0, 0.635), (-0.36, 0, 0.59), (-0.60, 0, 0.44)], 16), 0.012, dk))
        for s in (-1, 1):
            for k in (0.13, 0.24):
                q.append(tube("sp", bez([(0.02, s * k, 0.60 - 0.55 * k * k), (-0.20, s * k * 1.05, 0.625 - 0.9 * k * k), (-0.42, s * k * 0.95, 0.53 - 0.6 * k * k)], 12), 0.008, dk))
            q.append(tube("horn", bez([(0.47, s * 0.11, 0.35), (0.42, s * 0.27, 0.52), (0.24, s * 0.36, 0.70), (0.02, s * 0.29, 0.84)], 20), 0.045, sh2, taper=[1.15 - 0.045 * k for k in range(21)]))
            q += [ball("ey", (0.545, s * 0.145, 0.315), 0.048, M["white"], 16), ball("ep", (0.572, s * 0.168, 0.322), 0.026, M["eye"], 12)]
        for o in q:
            o.parent = self.g
        self.legs = []
        for s in (-1, 1):
            for x, a in ((0.34, 0.65), (0.08, 0.0), (-0.24, -0.6)):
                h = empty("lh", (x, s * 0.22, 0.25), self.g)
                l_ = tube("lg", bez([(0, 0, 0), (0.20 * math.sin(a), s * 0.24, 0.10), (0.34 * math.sin(a), s * 0.40, -0.12), (0.44 * math.sin(a), s * 0.44, -0.235)], 16), 0.036, dk, taper=[1.2 - 0.045 * k for k in range(17)])
                l_.parent = h
                self.legs.append((h, s, x))

    def set(self, loc, face=0.0, s=1.0, walk=None, t=0.0, strain=0.0, rx=0.0):
        self.g.matrix_basis = T(V(loc) + V((0, 0, 0.012 * s * abs(math.sin(2 * (walk or 0)))))) @ R(face, 4, "Z") @ R(-0.10 * strain + 0.02 * strain * math.sin(t * 40), 4, "Y") @ cena.Matrix.Scale(s, 4)
        for i, (h, sd, x) in enumerate(self.legs):
            ph = (walk or 0) + (0 if (i % 2) else PI)
            h.rotation_euler = (0.18 * max(0, math.sin(ph)) * sd, 0, 0.32 * math.cos(ph) * sd * -1 if walk is not None else 0.03 * math.sin(3 * t + i))


def build(st):
    M = st.M
    O = {}
    cols = [(0.86, 0.22, 0.18), (0.95, 0.68, 0.18), (0.24, 0.50, 0.80), (0.36, 0.62, 0.32), (0.88, 0.45, 0.20), (0.56, 0.38, 0.68)]
    st.set("onibus", 6.0, 4.6, (0.80, 0.76, 0.70), (0.36, 0.58, 0.76))
    O["bus"] = [bus(f"bus{i}", mat(f"busc{i}", c)) for i, c in enumerate(cols)]
    O["you"] = Boneco(M, you=True, s=1.5)
    O["slab"] = box("slab", (0, 0, 0), (2.95, 0.70, 0.10), M["shelf"], 0.03)
    O["rod"] = tube("rod", [(0, 0, 0)] * 2, 0.055, M["dark"])
    # ---- the ordinary day: one crate
    st.set("normal", 5.6, 4.2, (0.86, 0.74, 0.58), (0.62, 0.34, 0.28))
    O["you2"] = Boneco(M, you=True, s=1.7)
    cr = mat("crate", (0.74, 0.52, 0.30))
    cp = [box("cr", (0, 0, 0.30), (0.86, 0.60, 0.60), cr, 0.03)] + [box("cr", (0, -0.31, z), (0.88, 0.03, 0.09), M["shelf"], 0.01) for z in (0.09, 0.51)] + [text("70 KG", (0, -0.335, 0.30), 0.20, M["dark"])]
    O["crate"] = join("crate", cp)
    # ---- the beetle in its tunnel
    st.set("tunel", 6.0, 4.6, (0.56, 0.40, 0.26), (0.42, 0.28, 0.18))
    soil = mat("soil", (0.50, 0.34, 0.21))
    for z in (3.75,):
        box("roof", (0, 0.35, z), (5.6, 2.2, 2.1), soil, 0.35)
    box("floor", (0, 0.2, 0.20), (5.8, 2.6, 0.40), soil, 0.12)
    for i in range(16):
        ball("st", (-2.6 + 0.35 * i, -0.85 + 0.12 * (i % 3), 2.85 + 0.18 * (i % 4)), 0.06 + 0.03 * (i % 3), mat("peb", (0.66, 0.54, 0.40)), 12)
    O["bug"], O["riv"] = Bug("bug", M), Bug("riv", M)
    rope = mat("rope", (0.90, 0.84, 0.68))
    O["rope"] = tube("rope", [(0, 0, 0)] * 2, 0.022, rope)
    O["wt"] = []
    iron = mat("iron", (0.30, 0.32, 0.36), 0.3)
    wp = [lathe("iw", [(0, 0), (0.25, 0), (0.27, 0.03), (0.21, 0.38), (0.10, 0.42), (0.10, 0.48), (0, 0.48)], iron, seg=28), tube("ih", [(0.10 * math.cos(a), 0, 0.50 + 0.10 * math.sin(a)) for a in [2 * PI * k / 20 for k in range(20)]], 0.028, iron, closed=True)]
    w0 = merge("iw0", wp)
    O["wt"] = [w0] + [copy(w0) for _ in range(9)]
    O["cart"] = box("cart", (0, 0, 0), (2.0, 0.85, 0.09), M["shelf"], 0.02)
    # ---- well fed, badly fed
    st.set("fraco", 5.8, 4.4, (0.86, 0.76, 0.60), (0.26, 0.32, 0.50))
    box("shf", (0, 0.45, 1.96), (4.4, 1.0, 0.11), M["shelf"], 0.02)
    O["b1"], O["b2"] = Bug("b1", M), Bug("b2", M)
    O["w1"], O["w2"] = copy(w0), copy(w0)
    fd = mat("food", (0.46, 0.32, 0.18))
    O["food"] = [ball("fd", (0, 0, 0), 0.13, fd, 18) for _ in range(6)]
    O["r1"], O["r2"] = tube("rope1", [(0, 0, 0)] * 2, 0.018, rope), tube("rope2", [(0, 0, 0)] * 2, 0.018, rope)
    # ---- real size next to a coin
    st.set("moeda", 5.6, 4.2, (0.86, 0.74, 0.58), (0.20, 0.42, 0.47))
    gd, sv = mat("coing", (0.88, 0.64, 0.22), 0.25), mat("coins", (0.74, 0.76, 0.78), 0.25)
    cyl("coin", (0.0, 0.12, 0.10), 1.36, 0.16, gd, 72)
    cyl("coin2", (0.0, 0.12, 0.11), 1.02, 0.17, sv, 64)
    ring("coinr", (0.0, 0.12, 0.185), 1.29, 0.03, gd)
    O["b3"] = Bug("b3", M)
    O["you3"] = Boneco(M, you=True, s=1.0)
    return O


def line(o, a, b):
    cena.retube(o, [a, b])


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "onibus":
        a = t
        lift = smooth((a - 0.7) / 0.7)
        up = 0.05 * S(t * 3.1)
        n = 6 if t < T_NORMAL else 6
        zb = lerp(1.78, 1.98, lift) + up * lift
        put(O["slab"], (0, -0.25, zb), (0, 0.025 * S(t * 2.3), 0))
        for i, b in enumerate(O["bus"]):
            lv, sd = divmod(i, 2)
            put(b, ((sd - 0.5) * 1.42, -0.25, zb + 0.05 + 0.84 * lv), (0, 0.025 * S(t * 2.3) * (1 + 0.4 * lv), PI if i in (1, 2, 5) else 0), 0.86)
        O["you"].set((-0.38, -0.25, 0.03), 0.0, armL=(0.15, 0.05), armR=(lerp(2.75, 3.05, lift), 0.06), mouth="o" if a < 0.9 else "smile", brow=0.9 if a < 1.2 else 0.4, look=(0.12, 0.10 * (a < 1.2)), t=t, arrow=False, squash=1 - 0.05 * (1 - lift))
        h = O["you"].hand(1).translation
        line(O["rod"], V(h) + V((0, 0, -0.16)), (h.x * 0.5, -0.25, zb - 0.04))
        return {"pts": {}, "kg": lerp(70, 80000, smooth((a - 0.8) / 2.8))}
    if w == "normal":
        a = t - T_NORMAL
        up = smooth((a - 0.9) / 0.9) * (1 - smooth((a - 2.6) / 0.35))
        sh = 0.03 * S(t * 44) * (0.7 < a < 2.6)
        z = lerp(0.03, 0.78, up)
        O["you2"].set((sh * 0.5, 0.25, 0.03), 0.0, armL=(lerp(0.75, 1.15, up), -0.02), armR=(lerp(0.75, 1.15, up), -0.02), lean=0.25 * (1 - up), mouth="flat" if a < 0.7 else "o", eyes=1.0 if a < 0.7 or a > 2.9 else 0.4, brow=-0.6 if 0.7 < a < 2.9 else 0.5, look=(0, -0.10), t=1.0 if 0.7 < a < 2.9 else t, arrow=a < 0.6)
        put(O["crate"], (sh, -0.62, z), (0, 0.03 * S(t * 31) * up, 0))
        return {"pts": {}, "a": a}
    if w == "tunel":
        a = t - T_PULL
        pull = t > T_PULL
        go = 0.0 if not pull else 0.50 * smooth((a - 0.6) / 4.8)
        why = t >= T_WHY
        b = t - T_WHY
        wk = (t - T_BUG) * 5.0 if t < T_BUG + 1.6 else (a * 5 if pull and a > 0.5 else None)
        x = lerp(-2.6, 0.05, smooth((t - T_BUG) / 1.7)) if not pull else 0.60 + go
        sh = 2.9 * smooth((b - 1.7) / 1.7)
        if why:                                                 # the two meet, then ours shoves the other one out
            x = lerp(-1.75, -0.80, smooth(b / 0.9)) + sh * 0.62
            wk = t * 6 if b < 0.9 or b > 1.7 else t * 2
        O["bug"].set((x, -0.55, 0.40), -0.22 if not why else -0.10, 1.35 if not pull else 1.10, walk=wk, t=t, strain=1.0 if pull and a > 0.4 else 0.0)
        O["riv"].set((lerp(1.85, 0.86, smooth(b / 0.9)) + sh if why else 9, -0.55, 0.40), PI + 0.10, 1.10, walk=t * 7 if b < 0.9 or b > 1.7 else t * 2, t=t + 1, strain=1.0)
        kx = -1.35 + go if pull and not why else -9
        pull = pull and not why
        put(O["cart"], (kx, -0.55, 0.46), s=1.0 if pull else 0.0)
        for i, o in enumerate(O["wt"]):
            lv = 0 if i < 5 else 1 if i < 9 else 2
            q = (i, i - 5, i - 9)[lv]
            px = kx + (-0.72 + 0.36 * q, -0.54 + 0.36 * q, 0.0)[lv]
            put(o, (px, -0.55 + (0.12 if q % 2 else -0.12) * (lv < 2), 0.505 + 0.44 * lv), (0, 0, 0.3 * i), 0.78 * pop(a, 0.02 * i, 0.25) if pull else 0.0)
        show(O["rope"], pull)
        if pull:
            line(O["rope"], (kx + 0.98, -0.55, 0.50), (x - 0.62, -0.42, 0.72))
        return {"pts": {}, "pull": pull, "why": why, "a": a}
    if w == "fraco":
        a = t - T_WEAK
        weak = smooth((a - 1.2) / 1.0)
        ok = a > 0.4
        x1 = -0.10 + 0.32 * smooth((a - 0.6) / 3.4)
        O["b1"].set((x1, 0.45, 2.02), -0.2, 1.0, walk=a * 5 if 0.6 < a < 4 else None, t=t, strain=0.8)
        put(O["w1"], (x1 - 1.45, 0.45, 2.02), s=1.25)
        line(O["r1"], (x1 - 1.30, 0.45, 2.45), (x1 - 0.45, 0.55, 2.33))
        O["b2"].set((0.25 + 0.03 * S(t * 30) * (0.6 < a < 2.2), -0.55, 0.03 - 0.07 * weak), -0.2, 0.92, walk=a * 6 if 0.6 < a < 2.0 else None, t=t * (1 - weak), strain=0.5 * (1 - weak))
        put(O["w2"], (-1.20, -0.55, 0.03), s=1.25)
        line(O["r2"], (-1.05, -0.55, 0.46), (-0.18, -0.46, 0.32))
        for i, o in enumerate(O["food"]):
            put(o, (1.30 + 0.24 * (i % 3) + 0.12 * (i // 3), 0.62, 2.14 + 0.19 * (i // 3) if i < 5 else 2.50), s=pop(a, 0.2 + 0.05 * i, 0.25) * 0.90)
        return {"pts": {"a": (x1, -0.1, 3.02), "b": (0.25, -0.9, 1.05)}, "a": a}
    if w == "moeda":
        a = t - T_SIZE
        O["b3"].set((0.0, 0.10, 0.20), -0.35 + 0.25 * S(t * 0.7), 1.02, walk=t * 3, t=t)
        O["you3"].set((-1.42, -1.20, 0.03), 0.55, armL=(0.2, 0.1), armR=(1.9 if a > 2.2 else 1.0, 0.15), look=(0.1, -0.12), mouth="laugh" if a > 2.2 else "o", brow=0.8, t=t)
        return {"pts": {"b": (0.0, -0.3, 1.42), "c": (0.75, -1.15, 0.25)}, "a": a}
    return {}


def milhar(v):
    return f"{int(v):,}".replace(",", ".")


def counter(t, row):
    w = row["set"]
    if w == "onibus":
        k = row["kg"]
        return (f"{milhar(round(k, -2) if k > 200 else k)} KG", "COM UMA MÃO SÓ", CREAM if k < 79000 else TEAL, INK if k < 79000 else CREAM, 76)
    if w == "normal":
        return ("SEU PESO: 70 KG", None) if row["a"] < 2.6 else ("UFA…", None, RED, CREAM)
    if w == "tunel":
        return ("FORA DAQUI!", None, RED, CREAM) if row["why"] and row["a"] > T_WHY - T_PULL + 1.9 else ("DOIS NO MESMO TÚNEL", None) if row["why"] else ("1.141 VEZES O PRÓPRIO PESO", None, GOLD, INK, 54) if row["pull"] else ("BESOURO DE CHIFRE", None)
    if w == "fraco":
        return ("SEM COMIDA BOA, SEM FORÇA", None, RED, CREAM, 54) if row["a"] > 1.8 else ("MESMO BESOURO, OUTRA DIETA", None, CREAM, INK, 52)
    return ("CERCA DE 1 CENTÍMETRO", None, TEAL, CREAM)


# the real one pulls inside its tunnel: T_WHY shows why
EP = dict(
    end=END, title=("E SE VOCÊ TIVESSE", "FORÇA DE BESOURO?"), counter=counter, fstop=3.2,
    shots=[(0, "onibus", (0, 0, 2.45), 8.2, -5, 4), (1.4, "onibus", (0, 0, 2.45), 8.0, -2, 4), (T_NORMAL, "onibus", (0, 0, 2.45), 7.7, 5, 3),
           (T_NORMAL, "normal", (0, 0, 1.25), 5.6, -4, 6, "cut"), (T_BUG, "normal", (0, 0, 1.25), 5.2, 3, 6),
           (T_BUG, "tunel", (0, 0, 1.45), 6.2, -4, 5, "cut"), (T_PULL, "tunel", (0, 0, 1.45), 5.9, 3, 5), (T_PULL, "tunel", (0, 0, 1.55), 7.9, -4, 5, "cut"), (T_WHY, "tunel", (0, 0, 1.50), 7.5, 4, 5),
           (T_WHY, "tunel", (0, -0.4, 1.35), 6.8, 5, 6, "cut"), (T_WEAK, "tunel", (0, -0.4, 1.35), 6.6, -4, 6),
           (T_WEAK, "fraco", (0, 0, 1.75), 7.0, -4, 6, "cut"), (T_SIZE, "fraco", (0, 0, 1.75), 6.6, 3, 6),
           (T_SIZE, "moeda", (-0.12, 0, 1.0), 6.9, -4, 16, "cut"), (T_CARD - 0.1, "moeda", (-0.12, 0, 1.0), 6.6, 4, 16), (T_CARD + 1.2, "moeda", (0, 0, 0.25), 8.2, 0, 14)],
    caps=[(0.0, "6 ÔNIBUS DE DOIS ANDARES…"), (2.0, "…NUMA MÃO SÓ", GOLD, INK), (3.8, "80 TONELADAS!", TEAL, CREAM), (T_NORMAL, "NA VIDA REAL, SEU PRÓPRIO PESO JÁ…"), (T_NORMAL + 2.6, "…É DIFÍCIL", RED, CREAM), (T_BUG, "ESTE BICHINHO É O CAMPEÃO"), (T_BUG + 2.4, "UM BESOURO ROLA-BOSTA COM CHIFRES", GOLD, INK), (T_PULL, "ELE PUXA MAIS DE MIL VEZES…"), (T_PULL + 2.4, "…O PESO DO PRÓPRIO CORPO", TEAL, CREAM),
          (T_WHY, "PRA QUE TANTA FORÇA?"), (T_WHY + 1.9, "PRA EXPULSAR RIVAL DO TÚNEL", GOLD, INK), (T_WEAK, "E SE ELE COMER MAL?"), (T_WEAK + 1.8, "FICA FRACO EM POUCOS DIAS", RED, CREAM), (T_SIZE, "O TAMANHO DELE DE VERDADE"), (T_SIZE + 2.4, "O QUE VOCÊ LEVANTARIA PRIMEIRO?", GOLD, INK)],
    tags=[(T_WEAK + 0.4, T_SIZE, "a", "BEM ALIMENTADO", TEAL, CREAM, 0, 34), (T_WEAK + 1.6, T_SIZE, "b", "MAL ALIMENTADO", RED, CREAM, 0, 34), (T_SIZE + 0.4, T_CARD, "c", "MOEDA", CREAM, INK, 10, 34)],
    card=(T_CARD, [(TEAL, "PUXA 1.141 VEZES O PESO", "num estudo de 2010"), (GOLD, "EM VOCÊ: 80 TONELADAS", "uns 6 ônibus de dois andares"), (RED, "MAS TEM QUE COMER BEM", "mal alimentado, enfraquece em dias")], "PRÓXIMO: COMO O CELULAR SENTE SEU DEDO?"),
    cues=[(0.7, "zip-up.wav", 0.5), (1.4, "clonk_big.wav", 0.35), (3.8, "ding.wav", 0.55), (T_NORMAL, "puff.wav", 0.35), (T_NORMAL + 0.9, "squeak.wav", 0.4), (T_NORMAL + 2.9, "clonk_big.wav", 0.55), (T_BUG, "puff.wav", 0.35), *[(T_BUG + 0.2 * i, "clink.wav", 0.14) for i in range(8)], (T_BUG + 2.4, "ding.wav", 0.45), *[(T_PULL + 0.05 * i, "clonk.wav", 0.2) for i in range(6)], (T_PULL + 0.8, "chains_fall.wav", 0.25), (T_PULL + 2.4, "ding.wav", 0.5),
          (T_WHY, "puff.wav", 0.35), (T_WHY + 0.9, "clonk.wav", 0.5), (T_WHY + 1.8, "zip-up.wav", 0.45), (T_WEAK, "puff.wav", 0.3), (T_WEAK + 1.8, "slide-down.wav", 0.5), (T_SIZE, "clink.wav", 0.5), (T_SIZE + 2.4, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

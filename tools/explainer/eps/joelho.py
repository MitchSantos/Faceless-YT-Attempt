"""CuboLab EP158: "Por que a perna chuta sozinha?" (the brain is only told afterwards). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_TAP, T_WAY, T_LATE, T_WHY, T_ASK, T_CARD = 4.2, 7.8, 12.6, 19.2, 25.6, 32.4, 36.8


class Seated:
    """You on the edge of a table, seen from the side (looking to the right), with legs that have knees."""

    def __init__(self, M, s=1.5, pants=0, **kw):
        self.k = s
        self.b = Boneco(M, s=s, pants=pants, **kw)
        self.m = M["pants"][pants]
        self.leg = []
        for _ in (0, 1):
            th = box("th", (0, 0, 0), (0.40 * s, 0.155 * s, 0.165 * s), self.m, 0.05)
            e = empty("shin")
            for o in (box("sh", (0, 0, -0.17 * s), (0.135 * s, 0.140 * s, 0.38 * s), self.m, 0.04), box("so", (0.035 * s, 0, -0.365 * s), (0.235 * s, 0.150 * s, 0.080 * s), M["dark"], 0.03)):
                o.parent = e
            self.leg.append((th, e))

    def set(self, loc, kick=(0.0, 0.0), **kw):
        s = self.k
        x, y, z = loc
        self.b.set((x, y, z - 0.29 * s), PI / 2 * 0.86, **kw)
        for g in self.b.leg:
            g.scale = (1e-4, 1e-4, 1e-4)
        for i, (th, e) in enumerate(self.leg):
            dy = (-0.095, 0.095)[i] * s
            th.location = (x + 0.20 * s, y + dy, z + 0.075 * s)
            e.matrix_basis = T((x + 0.355 * s, y + dy, z + 0.055 * s)) @ R(-kick[i], 4, "Y")
        return self


def hammer(M):
    return join("ham", [cyl("h0", (0, 0, 0.30), 0.022, 0.62, mat("steelh", (0.78, 0.80, 0.83), 0.3), 18), prism("h1", [(-0.12, -0.08), (0.12, -0.08), (0.03, 0.10), (-0.03, 0.10)], 0.10, mat("rubb", (0.90, 0.42, 0.22), 0.6), (0, 0, 0.64), 0.02)])


def tapat(a, t0):
    """The hammer blow: 0 = drawn back, 1 = touches, at t0."""
    return smooth((a - t0 + 0.16) / 0.16) * (1 - smooth((a - t0 - 0.05) / 0.35))


def kick(a, t0):
    """The leg shoots up a moment after t0 and swings back."""
    u = a - t0 - 0.05
    return 0.0 if u < 0 else (smooth(u / 0.14) if u < 0.14 else math.exp(-2.6 * (u - 0.14)) * math.cos((u - 0.14) * 7.0))


def build(st):
    M = st.M
    O = {}
    # ---- at the doctor's
    st.set("consulta", 5.8, 4.6, (0.80, 0.84, 0.84), (0.56, 0.78, 0.78))
    join("tbl", [box("b0", (-0.62, 0.15, 0.78), (1.15, 1.0, 0.16), mat("cush", (0.26, 0.48, 0.58), 0.6), 0.05), box("b1", (-0.62, 0.15, 0.38), (1.02, 0.86, 0.66), M["white"], 0.04)])
    O["me"] = Seated(M, 1.25, you=True)
    O["doc"] = Boneco(M, shirt=M["white"], skin=3, hair=0, s=1.12, long_hair=True)
    O["ham"] = hammer(M)
    O["bam"] = [prism("star", [(0.16 * math.cos(PI / 2 + k * PI / 8) * (1 if k % 2 == 0 else 0.55), 0.16 * math.sin(PI / 2 + k * PI / 8) * (1 if k % 2 == 0 else 0.55)) for k in range(16)], 0.03, mat("starm", (1.0, 0.82, 0.22), 0.4, emit=(1, 0.7, 0.1), strength=0.3), (0, 0, 0), 0.005)]
    # ---- the message
    st.set("caminho", 5.8, 4.6, (0.80, 0.70, 0.56), (0.20, 0.28, 0.44))
    sk = glass("skg", (0.98, 0.80, 0.66), 0.20)
    skn = M["skin"][1]
    # the figure from the side, looking to the right: only an outline of clay, the inside shows
    box("bh", (-0.72, 0.435, 2.34), (0.86, 0.10, 0.80), mat("bodys", (0.44, 0.52, 0.66), 0.8), 0.10)
    box("bt", (-0.72, 0.42, 1.42), (0.70, 0.10, 1.12), mat("bodys", (0.44, 0.52, 0.66), 0.8), 0.08)
    box("bl", (0.02, 0.43, 1.02), (1.36, 0.10, 0.40), mat("bodys", (0.44, 0.52, 0.66), 0.8), 0.08)
    box("chr", (-0.62, 0.45, 0.42), (0.98, 0.30, 0.78), mat("chrm", (0.66, 0.46, 0.32), 0.7), 0.04)
    O["shin"] = empty("shn", (0.60, 0.40, 1.00))
    for o in (box("s0", (0, 0, -0.36), (0.32, 0.10, 0.80), mat("bodys", (0.44, 0.52, 0.66), 0.8), 0.07), box("s1", (0.10, 0, -0.74), (0.52, 0.12, 0.17), M["dark"], 0.05), box("s2", (0, -0.075, -0.34), (0.075, 0.05, 0.66), mat("boneg", (0.95, 0.93, 0.84), 0.5), 0.02)):
        o.parent = O["shin"]
    bo = mat("boneg", (0.95, 0.93, 0.84), 0.5)
    box("fem", (0.05, 0.345, 0.95), (1.02, 0.05, 0.085), bo, 0.02)
    cyl("kne", (0.60, 0.335, 1.02), 0.105, 0.07, bo, 30, (PI / 2, 0, 0))
    for k in range(13):
        box("vt", (-0.90 + 0.03 * math.sin(k * 0.5), 0.340, 0.96 + 0.093 * k), (0.13, 0.05, 0.070), bo, 0.02)
    blob("brn", (-0.72, 0.33, 2.44), (0.34, 0.07, 0.24), mat("brainm", (0.94, 0.60, 0.64), 0.6), 34)
    for k in range(5):
        tube("fold", [(-0.94 + 0.11 * k + 0.030 * (1 if j % 2 else -1), 0.262, 2.58 - 0.062 * j - 0.02 * abs(k - 2)) for j in range(5)], 0.016, mat("brainf", (0.80, 0.40, 0.46), 0.6))
    O["mus"] = tube("mus", [(0, 0, 0)] * 13, 0.10, mat("musm", (0.88, 0.32, 0.30), 0.5), taper=[0.3, 0.7, 1.0, 1.15, 1.2, 1.2, 1.15, 1.05, 0.9, 0.7, 0.5, 0.35, 0.30])
    nv = mat("nerve", (0.98, 0.90, 0.62), 0.5)
    O["go"] = [V(p) for p in bez([(0.66, 0.24, 1.02), (0.30, 0.22, 0.82), (-0.40, 0.22, 0.84), (-0.80, 0.24, 1.10), (-0.88, 0.26, 1.40)], 40)]
    O["bk"] = [V(p) for p in bez([(-0.88, 0.26, 1.40), (-0.66, 0.22, 1.30), (-0.30, 0.20, 1.24), (0.14, 0.18, 1.20)], 40)]
    O["up"] = [V(p) for p in bez([(-0.88, 0.26, 1.40), (-0.91, 0.27, 1.80), (-0.86, 0.26, 2.20), (-0.72, 0.22, 2.44)], 40)]
    for q, c in ((O["go"], nv), (O["bk"], mat("nerv2", (0.40, 0.86, 0.80), 0.5)), (O["up"], mat("nerv3", (0.62, 0.62, 0.68), 0.6))):
        tube("nv", [tuple(p) for p in q], 0.022, c)
    O["sw"] = ball("sw", (-0.88, 0.22, 1.40), 0.085, mat("swm", (1.0, 0.74, 0.10), 0.4, emit=(1, 0.6, 0.05), strength=0.25), 24)
    yel, tea = mat("bolt", (1.0, 0.74, 0.10), 0.4, emit=(1, 0.6, 0.05), strength=0.4), mat("boltt", (0.10, 0.80, 0.72), 0.4, emit=(0.05, 0.75, 0.65), strength=0.4)
    O["m1"], O["m2"], O["m3"] = ball("m1", (0, 0, 0), 0.080, yel, 20), ball("m2", (0, 0, 0), 0.080, tea, 20), ball("m3", (0, 0, 0), 0.080, yel, 20)
    O["h2"] = hammer(M)
    # ---- why we have it
    st.set("rua", 6.2, 4.6, (0.56, 0.72, 0.44), (0.60, 0.82, 0.92))
    box("pav", (0, -0.35, 0.05), (6.0, 1.5, 0.06), mat("pave", (0.84, 0.80, 0.72), 0.8), 0.02)
    O["w"] = Boneco(M, you=True, s=1.35)
    O["glow"] = mat("coxa", (0.88, 0.26, 0.24), 0.5, emit=(1, 0.1, 0.05), strength=0.15)
    O["lg"] = []
    for i in (0, 1):
        g, h = empty("hipj"), empty("kneej")
        h.parent = g
        for o, p in ((box("th", (0, 0, -0.18), (0.20, 0.19, 0.46), M["pants"][0], 0.05), g), (box("sh", (0, 0, -0.17), (0.175, 0.18, 0.42), M["pants"][0], 0.045), h), (box("so", (0.05, 0, -0.405), (0.32, 0.20, 0.10), M["dark"], 0.035), h)):
            o.parent = p
        mus = blob("mu", (0.10, 0, -0.18), (0.055, 0.080, 0.17), O["glow"], 20)
        mus.parent = g
        O["lg"].append((g, h, mus))
    O["ban"] = blob("stn", (0.10, -0.55, 0.10), (0.16, 0.13, 0.09), mat("stonem", (0.58, 0.56, 0.54), 0.8), 20)
    O["ban2"] = copy(O["ban"])
    O["tree"] = [join("tree", [cyl("t0", (0, 0, 0.40), 0.065, 0.8, mat("trunk", (0.46, 0.30, 0.18), 0.8), 14), blob("t1", (0, 0, 1.05), (0.40, 0.34, 0.42), mat("leafb", (0.34, 0.62, 0.34), 0.8), 24)]) for _ in range(3)]
    return O


def along(P, u):
    j = max(0.0, min(0.9999, u)) * (len(P) - 1)
    return P[int(j)].lerp(P[int(j) + 1], j - int(j))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "consulta":
        y = t - T_ASK
        a = t if t < T_TAP else t - T_TAP if y < 0 else y
        hits = (1.1, 2.9) if t < T_GUESS else (6.4,) if t < T_TAP else (1.0, 3.2) if y < 0 else (0.7, 2.5, 4.1)
        tp = max(tapat(a, h) for h in hits)
        kk = sum(kick(a, h) for h in hits)
        seen = any(h < a < h + 0.9 for h in hits)
        O["me"].set((-0.30, -0.02, 0.87), (1.05 * kk, 0.06 * S(t * 2)), armL=(0.15, 0.10), armR=(0.15, 0.10), look=(-0.55, -0.25 if seen else 0.0), mouth="o" if seen else "smile" if y < 0 else "laugh", brow=0.9 if seen else 0.1, t=t, arrow=t < T_TAP or y > 0)
        d = O["doc"].set((0.98, 0.35, 0.03), -0.65, armL=(1.3, 0.05), armR=(0.3, 0.1), look=(-0.1, -0.12), mouth="smile", t=t + 1, arrow=False)
        hit = V((0.17, -0.27, 0.80))
        b = d.hand(0).translation.copy()
        u = hit + V((0.05, 0, 0.0)) - b
        O["ham"].matrix_basis = T(b) @ R(0.75 * (1 - tp), 4, "Y") @ V((0, 0, 1)).rotation_difference(u.normalized()).to_matrix().to_4x4() @ cena.Matrix.Scale(u.length / 0.66, 4)
        put(O["bam"][0], (hit.x + 0.02, hit.y - 0.12, hit.z + 0.02), (0, t, 0), max(0.0, 1.15 * smooth((tp - 0.8) / 0.2)))
        return {"pts": {"h": (0.20, -0.5, 0.42)}, "g": t - T_GUESS, "a": a, "y": y, "tap": T_TAP <= t < T_ASK}
    if w == "caminho":
        slow = t < T_LATE                                       # slow motion: the whole way takes 4.4 seconds
        a = t - T_WAY if slow else t - T_LATE
        t0 = 0.9 if slow else 0.5
        d1, d2 = (1.9, 1.3) if slow else (1.1, 0.8)
        b = a - t0
        u1, u2 = b / d1, (b - d1) / d2
        u3 = (b - d1) / (d2 + 1.7)
        put(O["m1"], tuple(along(O["go"], u1) + V((0, -0.05, 0))), None, 1.0 if 0 <= u1 < 1 else 0.0)
        put(O["m2"], tuple(along(O["bk"], u2) + V((0, -0.05, 0))), None, 1.0 if 0 <= u2 < 1 else 0.0)
        put(O["m3"], tuple(along(O["up"], u3) + V((0, -0.05, 0))), None, (1.0 if 0 <= u3 < 1 else 0.0) * (0.0 if slow else 1.0))
        e = a - t0 - d1 - d2
        kk = 0.0 if e < 0 else smooth(e / 0.25) * math.exp(-0.5 * max(0.0, e - 0.25)) * (0.75 + 0.25 * C(e * 4)) * (1 - smooth((a - 6.15) / 0.35) * slow)
        O["shin"].rotation_euler = (0, -1.05 * kk, 0)
        retube(O["mus"], [tuple(p) for p in bez([(-0.42, 0.28, 1.16), (-0.05, 0.27, 1.20 + 0.05 * kk), (0.30, 0.27, 1.18 + 0.03 * kk), (0.62, 0.28, 1.08)], 12)], [k * (1 + 0.35 * kk) for k in (0.3, 0.7, 1.0, 1.15, 1.2, 1.2, 1.15, 1.05, 0.9, 0.7, 0.5, 0.35, 0.30)])
        put(O["sw"], None, None, 1 + 0.45 * math.exp(-4 * abs(b - d1)))
        tp = tapat(a, t0)
        out = max(smooth((a - 1.7) / 0.4), 0.0 if slow else 1 - smooth(a / 0.35))                 # the hammer comes from the side and leaves that way
        O["h2"].matrix_basis = T((1.30 + 1.5 * out, 0.20, 1.12)) @ R(lerp(-0.70, -1.45, tp), 4, "Y") @ cena.Matrix.Scale(0.80 if out < 0.999 else 1e-4, 4)
        return {"pts": {"k": (0.62, -0.2, 1.40), "m": (0.18, -0.2, 1.52), "s": (-0.40, -0.2, 1.58), "b": (0.02, -0.2, 2.42)}, "a": a, "slow": slow, "u1": u1, "u2": u2, "u3": u3, "e": e}
    if w == "rua":
        a = t - T_WHY
        d = a * 0.62
        c = (a % 3.2)
        st_ = smooth((c - 1.2) / 0.12) * (1 - smooth((c - 1.55) / 0.35))     # the foot meets the stone, the knee catches it
        for i, o in enumerate(O["tree"]):
            x = 3.4 - ((i * 2.3 + d * 1.35) % 6.9)
            put(o, (x, 1.45, 0.03), None, 1.0 if abs(x) < 2.75 else 0.0)
        x = 0.32 - ((c - 1.25) * 0.62 * 1.35)
        put(O["ban"], (x, -0.52, 0.12), None, 1.0)
        put(O["ban2"], (x + 3.2 * 0.62 * 1.35 * (-1 if c < 1.6 else 1), -0.52, 0.12), None, 1.0)               # the last stone and the next one
        # a walk with knees: q = where in the step; at the stone the front knee gives way and catches itself
        hip = 0.0
        q = a * 2 * PI / 1.6
        L = 0.36
        an = []
        for i in (0, 1):
            f = q + PI * i
            th, kn = 0.42 * S(f), 0.12 + 0.55 * max(0.0, C(f)) ** 2
            if i == 0:
                th, kn = lerp(th, 0.95, st_), lerp(kn, 1.55, st_)
            else:
                th, kn = lerp(th, -0.15, st_), lerp(kn, 0.95, st_)
            an.append((th, kn))
            hip = max(hip, L * C(th) + 0.45 * C(th - kn))
        z0 = 0.085 + hip
        O["w"].set((-0.10, -0.45, z0 - 0.29 * 1.35), PI / 2 * 0.86, lean=0.22 * st_, armL=(0.45 * S(q) * (1 - st_) + 1.1 * st_, 0.1 + 0.9 * st_), armR=(-0.45 * S(q) * (1 - st_) + 1.1 * st_, 0.1 + 0.9 * st_), look=(-0.5, -0.2 * st_), mouth="o" if st_ > 0.2 else "smile", brow=0.8 * st_, t=t, arrow=True)
        for g in O["w"].leg:
            g.scale = (1e-4, 1e-4, 1e-4)
        for i, (g, h, mus) in enumerate(O["lg"]):
            th, kn = an[i]
            g.matrix_basis = T((-0.10, -0.45 + (-0.115, 0.115)[i], z0 + 0.02)) @ R(-th, 4, "Y")
            h.matrix_basis = T((0, 0, -L)) @ R(kn, 4, "Y")
            u = smooth((c - 1.38) / 0.10) * (1 - smooth((c - 2.0) / 0.3)) if i == 0 else 0.0
            put(mus, None, None, u * 1.25)
        return {"pts": {"j": (0.72, -0.9, 0.62)}, "a": a, "st": st_, "c": c}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "consulta":
        if row["y"] > 0:
            return ("SUA PERNA CHUTOU?", None, GOLD, INK, 56)
        if row["tap"]:
            return ("BATEU AQUI", "LOGO ABAIXO DO JOELHO", CREAM, INK)
        return ("TOC!", None, CREAM, INK) if t < 1.3 else ("NÃO FUI EU!", None, RED, CREAM) if row["g"] < 0 else (["VOCÊ FINGIU?", "É COSQUINHA?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 60)
    if w == "caminho":
        if row["slow"]:
            return ("EM CÂMERA LENTA", None, CREAM, INK, 58) if row["u1"] < 0 else ("SUBINDO…", None, GOLD, INK) if row["u1"] < 1 else ("JÁ VOLTOU!", None, TEAL, CREAM) if row["u2"] < 1 else ("CHUTE!", None, RED, CREAM)
        return ("DE NOVO…", None, CREAM, INK) if row["e"] < 0 else ("PERNA: JÁ CHUTOU", "CÉREBRO: AINDA NEM SABE", RED, CREAM, 58) if row["u3"] < 1 else ("“UÉ! CHUTEI?”", None, GOLD, INK, 64)
    return ("ANDANDO…", None, CREAM, INK) if row["st"] < 0.1 and row["c"] < 1.4 else ("O JOELHO SEGUROU!", None, TEAL, CREAM, 58)


EP = dict(
    end=END, title=("POR QUE A PERNA", "CHUTA SOZINHA?"), counter=counter, fstop=3.8,
    shots=[(0, "consulta", (0.08, 0, 1.28), 4.7, -3, 6), (T_GUESS, "consulta", (0.08, 0, 1.28), 4.5, 3, 6), (T_TAP, "consulta", (0.08, 0, 1.28), 4.4, -2, 6), (T_TAP + 0.8, "consulta", (0.16, 0, 1.12), 3.9, 3, 5), (T_WAY, "consulta", (0.16, 0, 1.12), 3.8, -3, 5), (T_WAY, "caminho", (0, 0, 1.48), 4.8, -3, 3, "cut"), (T_WHY, "caminho", (0, 0, 1.48), 4.6, 3, 3), (T_WHY, "rua", (0, 0, 1.36), 4.9, -3, 7, "cut"), (T_ASK, "rua", (0, 0, 1.36), 4.8, 3, 7),
           (T_ASK, "consulta", (0.08, 0, 1.28), 4.7, 4, 6, "cut"), (T_CARD - 0.1, "consulta", (0.08, 0, 1.28), 4.6, -3, 6), (T_CARD + 1.2, "consulta", (0, 0, 0.90), 7.6, -3, 7)],
    caps=[(0.0, "UMA BATIDINHA NO JOELHO…"), (1.2, "E A PERNA CHUTA!", GOLD, INK), (2.9, "SEM VOCÊ MANDAR"), (T_GUESS, "QUEM DEU A ORDEM?"), (T_TAP, "O MARTELINHO ESTICA UM TENDÃO"), (T_TAP + 2.4, "O MÚSCULO DA COXA LEVA UM PUXÃO", GOLD, INK), (T_WAY, "UM AVISO SOBE PELA PERNA"), (T_WAY + 2.8, "CHEGA NA COLUNA E DÁ MEIA-VOLTA", GOLD, INK), (T_WAY + 4.6, "“MÚSCULO, ESTICA!”", TEAL, CREAM), (T_LATE, "E O CÉREBRO?"), (T_LATE + 1.8, "SÓ RECEBE UMA CÓPIA", GOLD, INK), (T_LATE + 3.2, "QUANDO ELA CHEGA, JÁ FOI!", RED, CREAM), (T_WHY, "PRA QUE SERVE ISSO?"), (T_WHY + 1.5, "SE O JOELHO DOBRA DO NADA…", RED, CREAM), (T_WHY + 3.1, "ELE ESTICA ANTES DE VOCÊ CAIR", TEAL, CREAM), (T_WHY + 5.0, "ACONTECE O DIA INTEIRO"), (T_ASK, "JÁ FIZERAM EM VOCÊ?"), (T_ASK + 1.6, "CHUTOU OU TENTOU SEGURAR?", GOLD, INK)],
    tags=[(T_WAY + 0.4, T_WAY + 2.6, "k", "JOELHO", CREAM, INK, 0, 30), (T_WAY + 2.6, T_LATE, "s", "COLUNA", GOLD, INK, 0, 30), (T_WAY + 4.0, T_LATE, "m", "COXA", RED, CREAM, 0, 30), (T_LATE + 0.3, T_WHY, "b", "CÉREBRO", CREAM, INK, 0, 30), (T_WHY + 1.4, T_WHY + 2.2, "j", "MÚSCULO!", RED, CREAM, 0, 30), (T_WHY + 4.6, T_WHY + 5.4, "j", "MÚSCULO!", RED, CREAM, 0, 30)],
    card=(T_CARD, [(GOLD, "O AVISO SOBE", "do joelho até a coluna"), (TEAL, "A ORDEM VOLTA DALI", "a coluna responde sozinha"), (RED, "O CÉREBRO SABE DEPOIS", "por isso parece que não foi você")], "PRÓXIMO: POR QUE O NAVIO NÃO AFUNDA?"),
    cues=[(1.1, "knock.wav", 0.5), (1.2, "boing.wav", 0.35), (2.9, "knock.wav", 0.45), (3.0, "boing.wav", 0.3), (T_GUESS + 1.8, "clonk.wav", 0.25), (6.4, "knock.wav", 0.35), (T_TAP + 1.0, "knock.wav", 0.5), (T_TAP + 1.1, "boing.wav", 0.35), (T_TAP + 3.2, "knock.wav", 0.45), (T_TAP + 3.3, "boing.wav", 0.3), (T_WAY + 0.9, "knock.wav", 0.4), (T_WAY + 1.0, "slide-down.wav", 0.2), (T_WAY + 2.8, "ding.wav", 0.45), (T_WAY + 4.1, "boing.wav", 0.5), (T_LATE + 0.5, "knock.wav", 0.4), (T_LATE + 1.6, "ding.wav", 0.35), (T_LATE + 2.4, "boing.wav", 0.45), (T_LATE + 4.1, "ding.wav", 0.3), (T_LATE + 4.3, "squeak.wav", 0.3), (T_WHY + 1.3, "clonk.wav", 0.35), (T_WHY + 1.6, "boing.wav", 0.3), (T_WHY + 4.5, "clonk.wav", 0.3), (T_ASK + 0.7, "knock.wav", 0.4), (T_ASK + 1.6, "ding.wav", 0.35), (T_ASK + 2.5, "knock.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

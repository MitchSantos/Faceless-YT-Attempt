"""CuboLab EP175: "Por que o foguete sobe torto?" (staying up means going sideways). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_RETO, T_BOLA, T_ORBITA, T_AR, T_ASK, T_CARD = 4.2, 7.8, 13.2, 19.4, 26.0, 32.4, 36.8


def rocket(M, k=1.0):
    """Origin at the nozzle, nose up; ~1.0 tall."""
    w, r, d = mat("rkw", (0.88, 0.89, 0.90), 0.4), mat("rkr", (0.88, 0.20, 0.16), 0.5), M["dark"]
    e = empty("rk")
    q = [lathe("r0", [(0.0, 0.08), (0.13, 0.08), (0.15, 0.20), (0.155, 0.55), (0.13, 0.76), (0.0, 0.76)], w, (0, 0, 0), 36), lathe("r1", [(0.131, 0.755), (0.09, 0.90), (0.03, 1.01), (0.0, 1.03)], r, (0, 0, 0), 32), lathe("r2", [(0.0, 0.09), (0.07, 0.09), (0.105, 0.0), (0.0, 0.0)], d, (0, 0, 0), 28), cyl("r3", (0, -0.150, 0.56), 0.062, 0.03, mat("rkg", (0.26, 0.56, 0.80), 0.2), 26, (PI / 2, 0, 0)), ring("r4", (0, -0.158, 0.56), 0.066, 0.015, d, (PI / 2, 0, 0), 26)]
    for a in (0, 2 * PI / 3, 4 * PI / 3):
        o = prism("r5", [(0.13, 0.10), (0.29, 0.0), (0.29, 0.10), (0.145, 0.34)], 0.03, r, (0, 0, 0), 0.006)
        o.rotation_euler = (0, 0, a + PI / 2 + PI)
        q.append(o)
    for o in q:
        o.parent = e
    fl = empty("fl", (0, 0, 0), e)
    a = lathe("f0", [(0.0, 0.02), (0.085, 0.0), (0.10, -0.12), (0.06, -0.34), (0.0, -0.52)], mat("flo", (1.0, 0.50, 0.10), 0.5, emit=(1, 0.35, 0.02), strength=0.6), (0, 0, 0), 26)
    b = lathe("f1", [(0.0, 0.0), (0.05, -0.02), (0.055, -0.10), (0.03, -0.22), (0.0, -0.30)], mat("fly", (1.0, 0.86, 0.30), 0.5, emit=(1, 0.75, 0.15), strength=0.7), (0, -0.07, 0), 22)
    a.parent, b.parent = fl, fl
    return e, fl


def place(rk, p, a, s=1.0, fire=1.0, t=0.0):
    e, fl = rk
    e.matrix_basis = T(p) @ R(a, 4, "Y") @ cena.Matrix.Scale(s, 4)
    f = max(1e-3, fire * (0.9 + 0.16 * math.sin(t * 41) + 0.08 * math.sin(t * 67)))
    fl.scale = (max(1e-3, min(1.0, fire * 1.2)), max(1e-3, min(1.0, fire * 1.2)), f)
    show(fl, fire > 0.02)


def earth(M, c, r):
    """A clay globe, half sunk in the picture plane."""
    q = [ball("ea", c, r, mat("sea", (0.16, 0.46, 0.72), 0.5), 60)]
    g = mat("land", (0.32, 0.62, 0.30), 0.8)
    rg = random.Random(12)
    for k in range(13):
        a, b = rg.uniform(0, 2 * PI), rg.uniform(-1.15, 1.15)
        d = V((math.cos(a) * math.cos(b), -abs(math.sin(a) * math.cos(b)) - 0.05, math.sin(b))).normalized()
        o = blob("la", (0, 0, 0), (rg.uniform(0.18, 0.34) * r, rg.uniform(0.15, 0.28) * r, 0.045 * r), g, 22)
        o.matrix_basis = T(V(c) + d * r * 0.985) @ V((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
        q.append(o)
    return q


def build(st):
    M = st.M
    O = {}
    # ---- the start
    st.set("base", 6.0, 4.8, (0.62, 0.64, 0.66), (0.52, 0.76, 0.92))
    box("pad", (-0.55, 0.3, 0.08), (1.1, 1.0, 0.14), mat("pad", (0.44, 0.46, 0.50), 0.9), 0.02)
    for x in (-1.02, -0.92):
        for y in (0.42, 0.52):
            box("tw", (x, y, 0.85), (0.030, 0.030, 1.5), mat("twr", (0.86, 0.34, 0.20), 0.6), 0.004)
    for k in range(8):
        o = box("tx", (-0.97, 0.41, 0.22 + 0.19 * k), (0.17, 0.02, 0.022), mat("twr", (0.86, 0.34, 0.20), 0.6), 0.003)
        o.rotation_euler = (0, 0.8 * (-1) ** k, 0)
    O["r1"] = rocket(M)
    O["smk"] = [ball("smk", (0, 0, 0), 0.20, mat("smoke", (0.90, 0.90, 0.90), 0.95), 22) for _ in range(26)]
    O["you"] = Boneco(M, you=True, s=0.92)
    # ---- straight up, and down again
    st.set("reto", 6.0, 4.8, (0.10, 0.12, 0.22), (0.07, 0.09, 0.20), light=0.9)
    O["e2"] = earth(M, (0, 0.6, -0.55), 1.25)
    O["r2"] = rocket(M)
    rg = random.Random(5)
    sr = mat("star", (1, 1, 0.92), 0.4, emit=(1, 1, 0.9), strength=0.8)
    for k in range(40):
        ball("s", (rg.uniform(-1.9, 1.9), 2.1, rg.uniform(0.6, 3.2)), rg.uniform(0.010, 0.022), sr, 8)
    O["d2"] = [ball("dt", (0, 0, 0), 0.020, M["white"], 8) for _ in range(26)]
    O["ar2"] = arrow("ar", mat("redg", (0.94, 0.30, 0.24), 0.4, emit=(1, 0.15, 0.08), strength=0.3), 0.55, 0.13)
    # ---- the cannon on the mountain
    st.set("bola", 6.0, 4.8, (0.10, 0.12, 0.22), (0.07, 0.09, 0.20), light=0.9)
    O["e3"] = earth(M, (0, 0.3, 1.22), 0.62)
    for k in range(40):
        ball("s", (rg.uniform(-1.9, 1.9), 2.1, rg.uniform(0.3, 3.2)), rg.uniform(0.010, 0.022), sr, 8)
    O["b3"] = [ball("cb", (0, 0, 0), 0.065, m, 20) for m in (mat("c0", (0.94, 0.36, 0.26), 0.4, emit=(1, 0.2, 0.1), strength=0.2), mat("c1", (1.0, 0.76, 0.18), 0.4, emit=(1, 0.6, 0.05), strength=0.2), mat("c2", (0.16, 0.84, 0.76), 0.4, emit=(0.05, 0.7, 0.6), strength=0.25))]
    O["tr"] = [[ball("td", (0, 0, 0), 0.016, o.data.materials[0], 8) for _ in range(44)] for o in O["b3"]]
    O["y3"] = Boneco(M, you=True, s=0.42)
    O["r3"] = rocket(M)
    # ---- first out of the thick air
    st.set("ar", 6.0, 4.8, (0.40, 0.62, 0.34), (0.08, 0.11, 0.26))
    for i, (c, h) in enumerate((((0.66, 0.84, 0.94), 0.62), ((0.42, 0.64, 0.86), 0.62), ((0.22, 0.38, 0.66), 0.62))):
        box("ly", (0, 1.2 - 0.0 * i, 0.32 + 0.62 * i), (3.6, 0.10, h), mat("ly%d" % i, c, 0.9), 0.0)
    for k in range(18):
        ball("s", (rg.uniform(-1.6, 1.6), 1.6, rg.uniform(2.0, 3.0)), rg.uniform(0.010, 0.020), sr, 8)
    O["ab"] = [ball("ab", (0, 0, 0), 0.036, mat("airb", (0.92, 0.97, 1.0), 0.5), 12) for _ in range(70)]
    O["r4"] = rocket(M)
    O["d4"] = [ball("dt", (0, 0, 0), 0.022, mat("goldg", (1.0, 0.74, 0.12), 0.4, emit=(1, 0.6, 0.05), strength=0.5), 8) for _ in range(34)]
    return O


CE = V((0, 0.0, 1.22))


def orbit(v, u, R0=0.86):
    """The way of a ball thrown sideways from the top at height R0 with speed v (1 = round and round), at time u; None once it has hit the ground."""
    p, q = V((0, 0, R0)), V((v * 0.93, 0, 0))
    gm = 0.86 * 0.93 * 0.93
    n = int(u / 0.02)
    for _ in range(n):
        a = -p * (gm / p.length ** 3)
        q = q + a * 0.02
        p = p + q * 0.02
        if p.length < 0.63:
            return CE + p, True
    return CE + p, False


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "base":
        y = t - T_ASK
        if y < 0:
            u = max(0.0, t - 0.5)
            z = 0.16 + 0.16 * u * u + 0.10 * u
            x = -0.55 + 0.05 * max(0, u - 0.7) ** 2.3
            a = 0.16 * max(0, u - 0.7)
            place(O["r1"], (min(x, 3), 0.2, min(z, 6)), min(1.2, a), 1.15, smooth((t - 0.1) / 0.3), t)
        else:
            place(O["r1"], (-0.55, 0.2, 0.16), 0.0, 1.15, 0.0, t)
        for i, o in enumerate(O["smk"]):
            r = random.Random(i)
            v = (t - 0.15 - 0.055 * i) / 2.6
            sg = 1 if i % 2 else -1
            put(o, (-0.55 + sg * (0.18 + 0.95 * v ** 0.6 * r.random()) if v > 0 else 0, 0.15 - 0.2 * r.random(), 0.16 + 0.35 * v * r.random()), None, S(PI * min(1, v)) * (0.6 + 0.6 * r.random()) if 0 < v < 1 and y < 0 else 0.0)
        up = min(1.0, max(0, t - 0.9) / 2.2) if y < 0 else 0
        O["you"].set((0.62, 0.0, 0.03), -0.55 if y < 0 else -0.2, armL=(0.2, 0.2) if y < 0 else (0.3, 0.2), armR=(2.5, -0.15) if y < 0 and t < T_GUESS else (0.2, 0.2) if y < 0 else (2.2, 0.35 + 0.25 * S(t * 7)), look=(0.10, 0.45 * up), mouth="o" if y < 0 else "smile", brow=0.8, t=t, arrow=True)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "reto":
        a = t - T_RETO
        P = 5.4
        u = max(0.0, min(1.0, (a - 0.3) / 4.7))
        h = 4 * u * (1 - u)
        z = 0.72 + 1.22 * h
        fall = smooth((u - 0.46) / 0.12)
        place(O["r2"], (0.0, 0.1, z), PI * fall, 0.62, 1 - smooth((u - 0.22) / 0.08), t)
        for i, o in enumerate(O["d2"]):
            zz = 0.80 + 0.052 * i
            put(o, (-0.28, 0.1, zz), None, 1.0 if zz < 0.72 + 1.22 * (h if u < 0.5 else 1) + 0.2 else 0.0)
        put(O["ar2"], (0.42, -0.1, 1.95 - 0.10 * S(t * 6)), (0, PI / 2, 0), pop(a, 2.6, 0.3))
        return {"pts": {}, "a": a}
    if w == "bola":
        a, b = t - T_BOLA, t - T_ORBITA
        O["y3"].set((-0.02, 0.0, 1.80), PI / 2 * 0.8, armL=(1.5, 0), armR=(1.5 * (1 - smooth((a % 2.0 - 0.2) / 0.2)) if b < 0 else 0.2, 0.0), look=(0, 0), mouth="o", t=t, arrow=False)
        for i, (o, v, t0) in enumerate(zip(O["b3"], (0.52, 0.80, 1.0), (0.3, 2.2, 4.3))):
            u = (a - t0) * 1.55
            show_ = u > 0
            p, hit = orbit(v, max(0.0, min(u, 5.95 if i < 2 else u % 5.81)))
            put(o, tuple(p + V((0, -0.05, 0))), None, 1.0 if show_ else 0.0)
            for j, d in enumerate(O["tr"][i]):
                uj = 0.14 * j
                if uj < u and show_:
                    q, h2 = orbit(v, uj)
                    put(d, tuple(q + V((0, 0.02, 0))), None, 0.0 if h2 and uj > 0.3 else 1.0)
                else:
                    put(d, (0, 0, -5), None, 0.0)
        # in the second half the last ball becomes the rocket
        k = smooth((b - 0.1) / 0.4) if b > 0 else 0.0
        q = O["b3"][2].location
        d = V((q.x, 0, q.z)) - CE
        ang = math.atan2(d.x, d.z) + PI / 2
        fwd = V((S(ang), 0, C(ang)))
        place(O["r3"], tuple(V((q.x, -0.10, q.z)) - fwd * 0.17 * k), ang, max(1e-3, 0.34 * k), 0.0, t)
        if k > 0.5:
            put(O["b3"][2], None, None, 0.0)
        return {"pts": {}, "a": a, "b": b}
    if w == "ar":
        a = t - T_AR
        u = smooth(a / 5.6) * 0.98
        P = [V((-0.80, 0, 0.12)), V((-0.80, 0, 1.15)), V((-0.55, 0, 2.02)), V((0.70, 0, 2.22))]

        def way(q):
            r = 1 - q
            return P[0] * r ** 3 + P[1] * 3 * r * r * q + P[2] * 3 * r * q * q + P[3] * q ** 3
        p = way(u)
        d = way(min(1, u + 0.02)) - way(max(0, u - 0.02))
        place(O["r4"], (p.x, -0.1, p.z), math.atan2(d.x, d.z), 0.55, 1.0, t)
        for i, o in enumerate(O["d4"]):
            q = i / 34
            c = way(q)
            put(o, (c.x, 0.0, c.z), None, 1.0 if q < u - 0.03 else 0.0)
        for i, o in enumerate(O["ab"]):
            r = random.Random(i)
            l_ = 0 if i < 46 else 1 if i < 63 else 2
            put(o, (r.uniform(-1.15, 1.15) + 0.03 * S(t * 2 + i), 0.55, 0.10 + 0.62 * (l_ + r.random()) + 0.02 * S(t * 3 + i)), None, 1.0)
        return {"pts": {"g": (0.62, 0.3, 0.42), "f": (0.62, 0.3, 1.62)}, "a": a, "u": u}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "base":
        if row["y"] > 0:
            return ("SIM OU NEM PENSAR?", None, GOLD, INK, 56)
        return ("3… 2… 1…", None, RED, CREAM, 66) if t < 0.7 else ("ELE ENTORTA!", None, CREAM, INK, 64) if row["g"] < 0 else (["O VENTO EMPURROU?", "ERRARAM A MIRA?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 56)
    if w == "reto":
        return ("SÓ SUBIR…", None, CREAM, INK, 64) if row["a"] < 2.5 else ("…E CAI DE VOLTA!", None, RED, CREAM, 60)
    if w == "bola":
        if row["b"] > 0:
            return ("CERCA DE 28.000 KM/H", "PRO LADO!", GOLD, INK, 58)
        return ("DEVAGAR: CAI PERTO", None, RED, CREAM, 56) if row["a"] < 2.2 else ("RÁPIDO: CAI LONGE", None, GOLD, INK, 58) if row["a"] < 4.3 else ("RAPIDÃO: DÁ A VOLTA!", None, TEAL, CREAM, 54)
    return ("PRIMEIRO, PRA CIMA", None, CREAM, INK, 58) if row["u"] < 0.45 else ("DEPOIS, DEITA", None, GOLD, INK, 62)


EP = dict(
    end=END, title=("POR QUE O FOGUETE", "SOBE TORTO?"), counter=counter, fstop=4.0,
    shots=[(0, "base", (0, 0, 1.24), 4.4, -4, 6), (2.6, "base", (0, 0, 1.75), 4.6, -1, 4), (T_GUESS, "base", (0, 0, 1.30), 4.3, 3, 6), (T_RETO, "base", (0, 0, 1.24), 4.2, 2, 6), (T_RETO, "reto", (0, 0, 1.34), 4.4, -3, 4, "cut"), (T_BOLA, "reto", (0, 0, 1.34), 4.2, 3, 4), (T_BOLA, "bola", (0, 0, 1.26), 4.2, -2, 4, "cut"), (T_AR, "bola", (0, 0, 1.26), 4.0, 2, 4),
           (T_AR, "ar", (0, 0, 1.32), 4.4, -2, 4, "cut"), (T_ASK, "ar", (0, 0, 1.32), 4.2, 2, 4), (T_ASK, "base", (0, 0, 1.12), 4.1, 4, 7, "cut"), (T_CARD - 0.1, "base", (0, 0, 1.12), 4.0, -3, 7), (T_CARD + 1.2, "base", (0, 0, 0.75), 7.2, -3, 7)],
    caps=[(0.0, "OLHA ESSE FOGUETE"), (1.8, "ELE NÃO VAI RETO", GOLD, INK), (T_GUESS, "SERÁ QUE DEU ERRADO?"), (T_RETO, "SE FOSSE SÓ PRA CIMA"), (T_RETO + 2.6, "A TERRA PUXA DE VOLTA", GOLD, INK), (T_BOLA, "JOGA UMA BOLA PRO LADO"), (T_BOLA + 4.3, "ELA CAI SEM NUNCA CHEGAR", TEAL, CREAM), (T_ORBITA + 1.2, "PRA FICAR LÁ, É PRECISO CORRER"), (T_ORBITA + 4.0, "CAINDO EM VOLTA DA TERRA", TEAL, CREAM),
          (T_AR, "E POR QUE NÃO DEITA LOGO?"), (T_AR + 3.0, "EMBAIXO O AR É GROSSO DEMAIS", TEAL, CREAM), (T_ASK, "VOCÊ IRIA NUM FOGUETE?")],
    tags=[(T_AR + 0.5, T_ASK, "g", "AR GROSSO", CREAM, INK, 0, 26), (T_AR + 0.5, T_ASK, "f", "AR FININHO", CREAM, INK, 0, 26)],
    card=(T_CARD, [(RED, "SÓ SUBIR NÃO BASTA", "ele cairia de volta"), (GOLD, "TEM QUE CORRER PRO LADO", "cerca de 28.000 km/h"), (TEAL, "SOBE RETO SÓ NO COMEÇO", "pra sair do ar grosso")], "PRÓXIMO: QUANTOS OSSOS TEM O PESCOÇO DA GIRAFA?"),
    cues=[(0.2, "quake.wav", 0.25), (0.6, "fire_roar.wav", 0.30), (1.8, "ding.wav", 0.25), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_RETO + 0.3, "fire_roar.wav", 0.2), (T_RETO + 2.6, "slide-down.wav", 0.35), (T_RETO + 5.0, "stomp.wav", 0.3), (T_BOLA + 0.3, "boing.wav", 0.25), (T_BOLA + 1.4, "clonk.wav", 0.25), (T_BOLA + 2.2, "boing.wav", 0.25),
          (T_BOLA + 4.3, "power-up.wav", 0.3), (T_ORBITA + 1.2, "ding.wav", 0.3), (T_AR + 0.2, "fire_roar.wav", 0.18), (T_AR + 3.0, "sparkle.wav", 0.25), (T_ASK, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

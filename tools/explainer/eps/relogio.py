"""CuboLab EP112: "Por que o relógio gira pra esse lado?" (it copies the sundial of the north). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from gps import Clock  # noqa: E402
from nascer import globe  # noqa: E402

END = 42.0
T_SUN, T_TURN, T_COPY, T_NORTH, T_SOUTH, T_BOL, T_ASK, T_CARD = 4.4, 6.8, 12.0, 17.0, 21.0, 26.6, 32.2, 36.8


def nums(c, r, back, m):
    """12, 3, 6 and 9 on a clock's face; on a backwards clock the 3 is on the left."""
    s = -1 if back else 1
    for w, x, y in (("12", 0, 0.52), ("3", 0.54 * s, 0), ("6", 0, -0.54), ("9", -0.54 * s, 0)):
        o = text(w, (x * r, y * r, 0.058), r * 0.30, m, (0, 0, 0))          # flat on the face, not standing on it
        o.parent = c.root
    return c


def dial(M, s, name):
    """A round stone plate with a stick, and the shadow of the stick. s 1: north, -1: south."""
    st_, dk = mat("stone", (0.86, 0.80, 0.68), 0.9), mat("stoned", (0.56, 0.48, 0.38), 0.9)
    q = [lathe("d0", [(0.0, 0.0), (1.42, 0.0), (1.46, 0.04), (1.42, 0.10), (1.24, 0.10), (1.22, 0.085), (0.0, 0.085)], st_, seg=72)]
    for k in range(13):
        a = PI * k / 12
        b = box("d1", (1.33 * math.cos(a), -1.33 * math.sin(a), 0.104), (0.13 if k % 3 == 0 else 0.07, 0.030, 0.012), dk, 0.002)
        b.rotation_euler = (0, 0, -a)
        q.append(b)
    P = [(1.00 * math.cos(a), -1.00 * math.sin(a), 0.115) for a in [PI * (0.24 + 0.52 * k / 24) for k in range(25)]][::s]
    go = mat("go", (0.98, 0.72, 0.16), 0.35)
    q.append(tube("d2", P, 0.032, go))
    e, d = V(P[-1]), (V(P[-1]) - V(P[-3])).normalized()
    n = V((-d.y, d.x, 0))
    q.append(mesh("d3", [tuple(e + d * 0.24), tuple(e + n * 0.13), tuple(e - n * 0.13), tuple(e + d * 0.24 + V((0, 0, 0.03))), tuple(e + n * 0.13 + V((0, 0, 0.03))), tuple(e - n * 0.13 + V((0, 0, 0.03)))], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], go))
    plate = join(name, q)
    stick = lathe(name + "s", [(0.055, 0.0), (0.045, 0.70), (0.0, 0.92)], mat("stick", (0.58, 0.34, 0.18), 0.7), seg=20)
    sh = mat("shad", (0.10, 0.09, 0.16), 0.9)
    shade = mesh(name + "h", [(0, -0.05, 0.0), (1.0, -0.026, 0.0), (1.0, 0.026, 0.0), (0, 0.05, 0.0), (0, -0.05, 0.014), (1.0, -0.026, 0.014), (1.0, 0.026, 0.014), (0, 0.05, 0.014)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], sh)
    return plate, stick, shade


def build(st):
    M = st.M
    O = {}
    sun = mat("sunm", (1.0, 0.80, 0.22), 0.4, emit=(1.0, 0.70, 0.12), strength=1.6)
    blue = mat("rimb", (0.22, 0.46, 0.72))
    # ---- two clocks: one of them runs backwards
    st.set("dois", 5.6, 4.4, (0.74, 0.60, 0.46), (0.94, 0.76, 0.52))
    O["c1"], O["c2"] = nums(Clock(M, 0.60), 0.60, False, M["dark"]), nums(Clock(M, 0.60, blue), 0.60, True, M["dark"])
    O["you"] = Boneco(M, you=True, s=1.25)
    # ---- a stick in the sun, in the north
    st.set("sombra", 6.0, 4.8, (0.52, 0.66, 0.36), (0.56, 0.78, 0.90))
    box("fld", (0, 5.0, -0.02), (9.0, 7.0, 0.09), mat("top_sombra", (0.52, 0.66, 0.36)), 0.0)
    O["d"] = dial(M, 1, "dn")
    O["sun"] = join("sun", [ball("s0", (0, 0, 0), 0.27, sun, 32), *[tube("s1", [(0.34 * math.cos(a), 0, 0.34 * math.sin(a)), (0.48 * math.cos(a), 0, 0.48 * math.sin(a))], 0.032, sun) for a in [k * PI / 5 for k in range(10)]]])
    # ---- the plate stands up and is a clock
    st.set("copia", 5.6, 4.6, (0.86, 0.74, 0.56), (0.30, 0.50, 0.56))
    O["pl"], O["ps"], O["ph"] = dial(M, 1, "dc")
    O["c3"] = nums(Clock(M, 1.05), 1.05, False, M["dark"])
    # ---- where the first clocks were made
    st.set("mundo", 5.6, 4.4, (0.60, 0.54, 0.62), (0.20, 0.24, 0.44))
    O["gl"] = globe("gl", M, 1.0)
    O["eq"] = ring("eq", (0, 0, 0), 1.06, 0.030, mat("go", (0.98, 0.72, 0.16), 0.35), seg=72)
    O["mc"] = [nums(Clock(M, 0.27, (None, blue, mat("rimg", (0.40, 0.64, 0.34)))[i % 3]), 0.27, False, M["dark"]) for i in range(5)]
    # ---- the same stick in the south
    st.set("sul", 6.0, 4.8, (0.40, 0.66, 0.42), (0.98, 0.84, 0.46))
    box("fld", (0, 5.0, -0.02), (9.0, 7.0, 0.09), mat("top_sul", (0.40, 0.66, 0.42)), 0.0)
    O["e"] = dial(M, -1, "ds")
    O["sun2"] = join("sun2", [ball("s0", (0, 0, 0), 0.27, sun, 32), *[tube("s1", [(0.34 * math.cos(a), 0, 0.34 * math.sin(a)), (0.48 * math.cos(a), 0, 0.48 * math.sin(a))], 0.032, sun) for a in [k * PI / 5 for k in range(10)]]])
    # ---- a public building whose clock runs backwards
    st.set("bolivia", 5.8, 4.6, (0.70, 0.64, 0.58), (0.52, 0.72, 0.88))
    wa, tr, wi = mat("fac", (0.94, 0.84, 0.66), 0.8), mat("trim", (0.98, 0.95, 0.88), 0.7), mat("wd", (0.34, 0.44, 0.56), 0.3)
    box("b0", (0, 0.95, 0.92), (3.0, 0.9, 1.80), wa, 0.02)
    box("b1", (0, 0.92, 1.86), (3.14, 1.0, 0.12), tr, 0.02)
    prism("b2", [(-1.05, 0), (1.05, 0), (1.05, 0.62), (0, 1.42), (-1.05, 0.62)], 0.55, wa, (0, 0.80, 1.92), 0.02)
    for sx in (-1, 1):
        b = box("b3", (sx * 0.53, 0.76, 2.98), (1.36, 0.66, 0.09), tr, 0.02)
        b.rotation_euler = (0, sx * 0.65, 0)
    for k in range(5):
        x = -1.2 + 0.6 * k
        cyl("b4", (x, 0.40, 0.96), 0.075, 1.72, tr, 24)
        box("b5", (x, 0.40, 0.08), (0.22, 0.22, 0.10), tr, 0.01)
        if k < 4:
            box("b6", (x + 0.3, 0.52, 0.92), (0.30, 0.08, 0.86), wi, 0.02)
    O["c4"] = nums(Clock(M, 0.44, blue), 0.44, True, M["dark"])
    O["you4"] = Boneco(M, you=True, s=0.95)
    O["ot"] = Boneco(M, 2, 3, 0, 1, s=0.95, long_hair=True)
    O["arr"] = join("arr", [tube("a0", [(0.66 * math.cos(a), 0, 0.66 * math.sin(a)) for a in [PI * (0.20 + 0.55 * k / 20) for k in range(21)]], 0.034, mat("arrr", (0.94, 0.30, 0.24), 0.35)), prism("a1", [(-0.13, 0.0), (0.13, 0.0), (0.0, 0.24)], 0.07, mat("arrr", (0.94, 0.30, 0.24), 0.35), (0.66 * math.cos(PI * 0.75), 0, 0.66 * math.sin(PI * 0.75)), 0.01, (0, -PI * 0.75, 0))])
    return O


def shine(D, S_, u, s, x0=0.0):
    """Sun and shadow at u (0 morning, 1 evening)."""
    a = PI * u
    put(S_, (-1.12 * s * math.cos(a), 1.3, 1.55 + 0.95 * math.sin(a)), (0, 0.6 * a, 0), 1.0)
    put(D[0], (0, -0.15, 0.03)), put(D[1], (0, -0.15, 0.11))
    L = 1.18 - 0.34 * math.sin(a)
    put(D[2], (0, -0.15, 0.121), (0, 0, -a if s > 0 else -(PI - a)), (L, 1.0, 1.0))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "dois":
        q = t if t < 10 else t - T_ASK
        O["c1"].set((-0.76, 0.75, 2.12), 0.02 + 0.32 * q)
        O["c2"].set((0.76, 0.75, 2.12), -(0.02 + 0.32 * q))
        lk = S(q * 2.1)
        end = t > T_ASK
        O["you"].set((0, -0.10, 0.03), 0.0, look=(0.55 * lk, 0.22), armL=(2.2, 0.5) if end else (0.3, 0.2), armR=(2.2, 0.5) if end else (0.3, 0.2), mouth="smile" if end else "flat", brow=0.5, t=t, arrow=not end and t < 3.4)
        return {"pts": {"a": (-0.76, -0.2, 1.36), "b": (0.76, -0.2, 1.36)}, "end": end}
    if w == "sombra":
        a = t - T_SUN
        u = lerp(0.08, 0.92, smooth((t - T_TURN + 0.8) / (T_COPY - T_TURN)))
        shine(O["d"], O["sun"], u, 1)
        return {"pts": {"s": (0.95 * C(PI * u), -0.55 - 0.80 * S(PI * u), 0.40)}, "h": 6 + 12 * u, "a": a}
    if w == "copia":
        a = t - T_COPY
        up = smooth((a - 0.6) / 1.1)
        go = smooth((a - 1.9) / 0.35)
        an = -0.5 - 0.9 * max(0.0, a - 0.3) * 0.6
        B = T((0, lerp(-0.1, 0.35, up), 0.03 + 1.46 * S(PI / 2 * up) + 0.13 * up)) @ R(PI / 2 * up, 4, "X")      # its edge stays on the table, never in it
        k = 1 - go
        for o, q in ((O["pl"], T((0, 0, 0))), (O["ps"], T((0, 0, 0.08)) @ cena.Matrix.Diagonal((1, 1, max(0.03, 1 - smooth((a - 1.1) / 0.6)), 1))), (O["ph"], T((0, 0, 0.095)) @ R(an, 4, "Z") @ cena.Matrix.Diagonal((0.95, 1.3, 1, 1)))):
            o.matrix_basis = B @ q @ cena.Matrix.Scale(max(1e-4, k), 4)
            show(o, k > 0.01)
        turn = 0.25 - (an / (2 * PI))
        O["c3"].set((0, 0.30, 1.62), turn, s=go * (1 + 0.10 * S(PI * go)))
        return {"pts": {}, "go": go}
    if w == "mundo":
        a = t - T_NORTH
        put(O["gl"], (0, 0.45, 1.52), (0.18, 0, 0.35 * t))
        put(O["eq"], (0, 0.45, 1.52), (0.18, 0, 0), pop(a, 0.5, 0.4))
        for i, c in enumerate(O["mc"]):
            b = PI * (0.13 + 0.185 * i)
            c.set((1.16 * C(b), -0.35, 1.72 + 0.88 * S(b)), 0.1 * i + 0.35 * t, s=pop(a, 0.9 + 0.18 * i, 0.35))
        return {"pts": {"n": (0.0, -1.0, 1.98)}, "a": a}
    if w == "sul":
        a = t - T_SOUTH
        u = lerp(0.08, 0.92, smooth((a - 0.3) / 4.4))
        shine(O["e"], O["sun2"], u, -1)
        return {"pts": {"s": (-0.95 * C(PI * u), -0.55 - 0.80 * S(PI * u), 0.40)}, "h": 6 + 12 * u, "a": a}
    if w == "bolivia":
        a = t - T_BOL
        O["c4"].set((0, 0.48, 2.52), 0.05 - 0.30 * a)
        put(O["arr"], (0, 0.42, 2.52), None, pop(a, 1.0, 0.35))
        O["you4"].set((-0.72, -0.55, 0.03), 0.35, look=(0.25, 0.45), mouth="o", brow=0.8, armL=(2.5, 0.2), armR=(0.3, 0.2), t=t, arrow=a < 1.5)
        O["ot"].set((0.72, -0.55, 0.03), -0.35, look=(-0.20, 0.30), mouth="smile", armL=(0.3, 0.2), armR=(2.0, 0.3), t=t + 1, arrow=False)
        return {"pts": {"c": (0.0, -0.1, 1.98)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "dois":
        return ("QUAL VOCÊ PENDURARIA?", None, GOLD, INK) if row["end"] else ("UM DELES ANDA PRA TRÁS", None, CREAM, INK, 54)
    if w in ("sombra", "sul"):
        h = min(17, max(7, int(row["h"])))
        return (f"{h}h", "A SOMBRA VAI GIRANDO", GOLD if w == "sul" else CREAM, INK)
    if w == "copia":
        return ("A SOMBRA…", None, CREAM, INK) if row["go"] < 0.5 else ("…VIROU PONTEIRO", None, TEAL, CREAM)
    if w == "mundo":
        return ("NASCEU NO NORTE", None, GOLD, INK)
    return ("DESDE 2014, AO CONTRÁRIO", None, RED, CREAM, 52)


EP = dict(
    end=END, title=("POR QUE O RELÓGIO", "GIRA PRA ESSE LADO?"), counter=counter, fstop=3.2,
    shots=[(0, "dois", (0, 0, 1.45), 5.6, -4, 6), (T_SUN, "dois", (0, 0, 1.48), 5.2, 4, 6), (T_SUN, "sombra", (0, 0, 1.02), 6.2, -5, 27, "cut"), (T_COPY, "sombra", (0, 0, 0.98), 5.9, 4, 30),
           (T_COPY, "copia", (0, 0, 0.95), 5.7, -4, 30, "cut"), (T_COPY + 1.6, "copia", (0, 0, 1.50), 5.2, 0, 8), (T_NORTH, "copia", (0, 0, 1.52), 4.9, 3, 5), (T_NORTH, "mundo", (0, 0, 1.55), 5.3, -4, 7, "cut"), (T_SOUTH, "mundo", (0, 0, 1.55), 5.0, 4, 7),
           (T_SOUTH, "sul", (0, 0, 1.02), 6.2, 5, 27, "cut"), (T_BOL, "sul", (0, 0, 0.98), 5.9, -4, 30), (T_BOL, "bolivia", (0, 0, 1.62), 6.0, -5, 5, "cut"), (T_ASK, "bolivia", (0, 0, 1.70), 5.6, 4, 5),
           (T_ASK, "dois", (0, 0, 1.45), 5.5, -4, 6, "cut"), (T_CARD - 0.1, "dois", (0, 0, 1.45), 5.2, 3, 6), (T_CARD + 1.2, "dois", (0, 0, 0.98), 7.8, 3, 6)],
    caps=[(0.0, "ISSO É ERRADO OU SÓ COSTUME?"), (2.4, "QUEM DECIDIU ESSE LADO?", GOLD, INK), (T_SUN, "ANTES DO RELÓGIO: UM PAU E O SOL"), (T_TURN, "OLHE O LADO QUE A SOMBRA GIRA"), (T_COPY, "O RELÓGIO SÓ COPIOU A SOMBRA", GOLD, INK), (T_NORTH, "MAS ISSO FOI LÁ NO NORTE"), (T_SOUTH, "E AQUI NO BRASIL?"), (T_SOUTH + 1.8, "A SOMBRA GIRA AO CONTRÁRIO!", RED, CREAM), (T_BOL, "NA BOLÍVIA LEVARAM A SÉRIO"), (T_BOL + 2.4, "O RELÓGIO DO CONGRESSO É ASSIM"), (T_ASK, "ENTÃO QUAL É O LADO CERTO?"), (T_ASK + 2.2, "1 OU 2? COMENTA", GOLD, INK)],
    tags=[(1.0, T_SUN, "a", "1", CREAM, INK, 0, 40), (1.2, T_SUN, "b", "2", CREAM, INK, 0, 40), (T_NORTH + 0.8, T_SOUTH, "n", "NORTE", GOLD, INK, 0, 36), (T_ASK + 0.3, T_CARD, "a", "1", GOLD, INK, 0, 40), (T_ASK + 0.5, T_CARD, "b", "2", GOLD, INK, 0, 40)],
    card=(T_CARD, [(GOLD, "O RELÓGIO COPIOU O SOL", "a sombra girava pra esse lado"), (TEAL, "ISSO NO NORTE", "foi lá que ele nasceu"), (RED, "NO BRASIL É AO CONTRÁRIO", "faça o teste com um palito")], "PRÓXIMO: POR QUE A ESPUMA É SEMPRE BRANCA?"),
    cues=[*[(0.3 + 0.5 * i, "clink.wav", 0.22) for i in range(8)], (2.4, "ding.wav", 0.35), (T_SUN, "puff.wav", 0.25), (T_TURN, "power-up.wav", 0.3), (T_COPY + 0.6, "zip-up.wav", 0.35), (T_COPY + 1.9, "sparkle.wav", 0.45), *[(T_COPY + 2.4 + 0.5 * i, "clink.wav", 0.22) for i in range(5)], (T_NORTH + 0.5, "boing.wav", 0.3), *[(T_NORTH + 0.9 + 0.18 * i, "clink.wav", 0.35) for i in range(5)], (T_SOUTH, "ding.wav", 0.35), (T_SOUTH + 1.8, "slide-down.wav", 0.35), (T_BOL + 1.0, "boing.wav", 0.35), (T_BOL + 2.4, "ding.wav", 0.35), *[(T_ASK + 0.3 + 0.5 * i, "clink.wav", 0.22) for i in range(8)], (T_ASK + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

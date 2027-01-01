"""CuboLab EP116: "Por que você enjoa no carro?" (eyes and ears disagree). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from arvores import tree  # noqa: E402
from picapau import brain  # noqa: E402
from tonto import bigear  # noqa: E402

END = 42.0
T_SICK, T_EYE, T_EAR, T_FIGHT, T_DRIVE, T_CURVE, T_WIN, T_ASK, T_CARD = 3.0, 6.4, 10.2, 13.8, 18.6, 21.0, 26.4, 32.6, 36.8
SKIN, GREEN = (0.88, 0.66, 0.47), (0.50, 0.68, 0.30)


def cabrio(M, name):
    """An open car seen from the side, nose to +x. Returns (root, wheels)."""
    red, dk, se = mat("cabr", (0.90, 0.30, 0.22), 0.3), M["dark"], mat("seat", (0.96, 0.88, 0.74), 0.7)
    q = [prism("c0", [(-1.42, 0.26), (-1.46, 0.66), (-1.30, 0.86), (0.72, 0.86), (1.40, 0.70), (1.52, 0.52), (1.50, 0.26)], 1.10, red, bevel=0.09),
         box("c1", (-0.26, 0.0, 0.875), (1.72, 0.84, 0.03), dk, 0.01),
         box("c2", (1.50, 0, 0.36), (0.12, 1.02, 0.13), M["white"], 0.03), box("c3", (-1.45, 0, 0.36), (0.12, 1.02, 0.13), M["white"], 0.03)]
    for x in (-1.02, 0.02):
        b = box("c4", (x, 0, 1.14), (0.16, 0.74, 0.62), se, 0.06)
        b.rotation_euler = (0, -0.16, 0)
        q.append(b)
    g = box("c5", (0.80, 0, 1.12), (0.03, 0.90, 0.56), glass("wind", (0.80, 0.94, 1.0), 0.28), 0.01)
    g.rotation_euler = (0, -0.42, 0)
    w0 = ring("c6", (0.577, -0.086, 1.12), 0.16, 0.022, dk, (0, PI / 2 - 0.5, -0.30), 32)
    q += [g, w0, blob("c7", (1.47, -0.36, 0.60), (0.06, 0.12, 0.10), mat("lamp", (1.0, 0.92, 0.62), 0.3, emit=(1, 0.9, 0.5), strength=0.6), 18)]
    W = []
    for x in (-0.86, 0.94):
        for y in (-0.52, 0.52):
            a = lathe("w", [(0.0, -0.12), (0.17, -0.12), (0.19, -0.13), (0.31, -0.11), (0.33, 0.0), (0.31, 0.11), (0.0, 0.11)], dk, seg=36)
            h = lathe("wh", [(0.0, -0.135), (0.16, -0.135), (0.17, -0.11), (0.0, -0.11)], M["white"], seg=24)
            bs = [box("wb", (0.09 * math.cos(k * PI / 2), 0.09 * math.sin(k * PI / 2), -0.138), (0.045, 0.045, 0.012), M["accent"], 0.004) for k in range(4)]
            m = merge("wheel", [a, h] + bs)
            m.data.transform(R(-PI / 2, 4, "X") if y < 0 else R(PI / 2, 4, "X"))
            m.location = (x, y, 0.33)
            W.append(m)
    return join(name, q + W), W


def build(st):
    M = st.M
    O = {}
    O["sk"] = sk = tint("skinx")
    # ---- a boy who reads on the back seat
    st.set("carro", 8.0, 5.0, (0.52, 0.66, 0.38), (0.54, 0.78, 0.90))
    box("rd", (0, -0.10, 0.032), (8.0, 1.75, 0.012), mat("road", (0.46, 0.47, 0.52)), 0.0)
    O["car"], O["W"] = cabrio(M, "cab")
    O["you"] = Boneco(M, you=True, s=1.15, skin=sk)
    O["drv"] = Boneco(M, 3, 3, 1, 1, s=1.15)
    O["bk"] = join("bk", [box("k0", (0, 0, 0), (0.30, 0.025, 0.22), M["white"], 0.01), box("k1", (0, 0.018, 0), (0.33, 0.02, 0.25), mat("cover", (0.96, 0.74, 0.22)), 0.01), *[box("k2", (0, -0.015, z), (0.22, 0.004, 0.014), M["dark"], 0.0) for z in (-0.05, 0.0, 0.05)]])
    O["tr"] = [tree(M, "tr%d" % i, 1.5 + 0.35 * (i % 3), i % 3 == 1, i % 3) for i in range(7)]
    O["ds"] = [box("dl", (0, -0.86, 0.042), (0.6, 0.07, 0.008), M["white"], 0.0) for _ in range(6)]
    # ---- the eye says one thing, the ear another
    st.set("briga", 5.8, 4.4, (0.62, 0.54, 0.62), (0.30, 0.34, 0.54))
    O["eye"] = join("eye", [ball("e0", (0, 0, 0), 0.50, M["white"], 40), blob("e1", (0, -0.44, 0), (0.24, 0.10, 0.24), mat("iris", (0.26, 0.56, 0.62), 0.3), 28), blob("e2", (0, -0.52, 0), (0.12, 0.05, 0.12), M["eye"], 20), blob("e3", (0.06, -0.56, 0.07), (0.035, 0.015, 0.035), M["white"], 12)])
    O["page"] = join("page", [box("g0", (0, 0, 0), (0.80, 0.05, 0.58), M["white"], 0.02), *[box("g1", (0, -0.03, 0.18 - 0.09 * k), (0.60 if k < 4 else 0.34, 0.01, 0.030), M["dark"], 0.0) for k in range(5)]])
    O["ear"] = bigear("ear", M["skin"][1], mat("eard", (0.62, 0.38, 0.28)))
    O["brn"] = brain("brn", mat("brn", (0.96, 0.62, 0.62), 0.5), mat("brnd", (0.76, 0.38, 0.42)))
    O["ew"] = [tube("ew", [(0.0, 0, -0.16), (0.09, 0, 0), (0.0, 0, 0.16)], 0.028, mat("wavy", (0.98, 0.78, 0.24), 0.4, emit=(1, 0.7, 0.2), strength=0.5)) for _ in range(4)]
    # ---- who holds the wheel
    st.set("frente", 6.0, 4.6, (0.46, 0.47, 0.52), (0.54, 0.78, 0.90))
    red = mat("cabr", (0.90, 0.30, 0.22), 0.3)
    prism("f0", [(-1.25, 0.26), (-1.30, 0.62), (-1.14, 0.92), (1.14, 0.92), (1.30, 0.62), (1.25, 0.26)], 0.9, red, (0, 0.10, 0.03), 0.08)
    for x in (-0.86, 0.86):
        O.setdefault("lp", []).append(cyl("f1", (x, -0.38, 0.66), 0.15, 0.06, mat("lamp", (1.0, 0.92, 0.62), 0.3, emit=(1, 0.9, 0.5), strength=0.6), 28, (PI / 2, 0, 0)))
        box("f2", (x, 0.1, 0.20), (0.26, 0.6, 0.36), M["dark"], 0.05)
    box("f3", (0, -0.38, 0.62), (0.96, 0.05, 0.16), M["dark"], 0.02)
    box("f4", (0, -0.42, 0.34), (2.4, 0.10, 0.12), M["white"], 0.03)
    for x in (-0.55, 0.55):
        box("f5", (x, 0.98, 1.22), (0.72, 0.16, 0.74), mat("seat", (0.96, 0.88, 0.74), 0.7), 0.06)
    O["whl"] = join("whl", [ring("v0", (0, 0, 0), 0.23, 0.030, M["dark"], (PI / 2, 0, 0), 36), box("v1", (0, 0, 0), (0.42, 0.03, 0.05), M["dark"], 0.01), box("v2", (0, 0, -0.10), (0.05, 0.038, 0.20), M["dark"], 0.01)])
    O["d2"] = Boneco(M, 3, 3, 1, 1, s=1.35)
    O["y2"] = Boneco(M, you=True, s=1.35, skin=sk)
    O["sig"] = join("sig", [prism("s0", [(0, -0.42), (0.42, 0), (0, 0.42), (-0.42, 0)], 0.05, mat("sigy", (0.98, 0.78, 0.16), 0.4), bevel=0.02), tube("s1", bez([(-0.10, -0.045, -0.22), (-0.10, -0.045, 0.06), (0.02, -0.045, 0.12), (0.14, -0.045, 0.12)], 14), 0.030, M["dark"]), prism("s2", [(0.12, 0.02), (0.26, 0.12), (0.12, 0.22)], 0.03, M["dark"], (0, -0.045, 0), 0.0), cyl("s3", (0, 0.03, -1.1), 0.03, 1.5, M["white"], 14)])
    O["t2"] = [tree(M, "tq%d" % i, 1.7, i % 2 == 1, i % 3) for i in range(6)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos

    def green(k):
        c = tuple(lerp(a, b, k) for a, b in zip(SKIN, GREEN))
        for y in (O["you"], O["y2"]):
            for o in cena.family(y.root):
                if o.type != "EMPTY":
                    o.color = (*c, 1)
    if w == "carro":
        out = smooth((t - T_WIN - 1.2) / 0.6)
        k = 0.92 * smooth((t - 1.6) / 1.6) if t < T_WIN else 0.92 * (1 - smooth((t - T_WIN - 1.8) / 2.0))
        green(k)
        bump = 0.030 * abs(S(t * 7.0)) + 0.012 * S(t * 11)
        rl = 0.018 * S(t * 3.1)
        x = 0.10
        B = T((x, 0, 0.03 + bump)) @ R(rl, 4, "Y")
        O["car"].matrix_basis = B
        for o in O["W"]:
            o.rotation_euler = (0, 9.0 * t, 0)
        sick = k > 0.4
        p = B @ V((-0.66, 0.0, 0.60))
        O["you"].set(tuple(p), PI / 2 - 0.30 - 0.95 * out, legs=(1.4, 1.4), armL=(lerp(1.22, 0.6, out), lerp(-0.30, 0.1, out)), armR=(lerp(1.22, 0.6, out), lerp(-0.30, 0.1, out)), look=(0.0, -0.28 * (1 - out) + 0.12 * out), side=0.10 * S(t * 3.1 + 0.8) * (0.5 + k), mouth=("sad" if sick else "smile"), brow=0.8 * sick, eyes=0.75 if sick else 1.0, t=t, arrow=t < 1.8)
        h = (O["you"].hand(0).translation + O["you"].hand(1).translation) / 2 + V((0, 0, 0.07))      # he holds it, the pages towards him
        put(O["bk"], (h.x, h.y, h.z - 0.20 * out), (-0.5, 0, PI / 2 - 0.30 - 0.95 * out + PI), 1.0 - out)
        q = B @ V((0.30, 0.0, 0.60))
        O["drv"].set(tuple(q), PI / 2 - 0.30, legs=(1.4, 1.4), armL=(1.06, -0.32), armR=(1.06, -0.32), look=(0, 0.04), mouth="smile", t=t + 1, arrow=False)
        for i, o in enumerate(O["tr"]):
            u = (i * 1.35 - 2.3 * t) % 9.45 - 4.7
            put(o, (u, 1.55 + 0.25 * (i % 2), 0.03))
        for i, o in enumerate(O["ds"]):
            put(o, ((i * 1.5 - 4.2 * t) % 9.0 - 4.5, -0.86, 0.042))
        return {"pts": {"y": (-0.60, -0.8, 2.45)}, "k": k, "out": out}
    if w == "briga":
        a, b, f = t - T_EYE, t - T_EAR, t - T_FIGHT
        sh = 0.05 * S(t * 26) * (f > 0)
        put(O["eye"], (-0.92, -0.2, 1.10), (0, 0, 0.0), pop(a, 0.1, 0.4))
        put(O["page"], (-0.92, -1.15, 0.42), (-0.5, 0, 0), pop(a, 0.6, 0.35) * 0.9)
        O["ear"].matrix_basis = T((0.86 + 0.05 * S(t * 9), -0.2, 1.12 + 0.05 * S(t * 12.5))) @ R(0.10 * S(t * 9), 4, "Y") @ cena.Matrix.Scale(max(1e-4, pop(b, 0.1, 0.4) * 0.82), 4)
        for i, o in enumerate(O["ew"]):
            sx = -1 if i < 2 else 1
            put(o, (0.92 + sx * (0.56 + 0.13 * (i % 2)), -0.3, 1.12), (0, 0, 0 if sx > 0 else PI), (0.6 + 0.6 * abs(S(t * 6 + i))) * pop(b, 0.5, 0.3))
        put(O["brn"], (0.0 + sh, 0.1, 2.38 + 0.02 * S(t * 3)), (0, 0.10 * S(t * 13) * (f > 0), 0.25 * S(t * 1.1)), 0.92 * pop(a, 0.2, 0.4))
        return {"pts": {"e": (-0.92, -0.9, 1.78), "o": (0.86, -0.9, 1.78), "b": (0.62, -0.6, 2.86)}, "a": a, "b": b, "f": f}
    if w == "frente":
        a = t - T_DRIVE
        green(0.75)
        cv = lambda x: smooth((x - 2.0) / 0.55) - smooth((x - 4.3) / 0.55) - smooth((x - 5.1) / 0.55) + smooth((x - 7.2) / 0.5)    # noqa: E731
        d, y = cv(a + 0.35), cv(a - 0.30)
        O["d2"].set((0.55, 0.62, 0.56), 0.0, legs=(1.4, 1.4), armL=(1.35, -0.16), armR=(1.35, -0.16), side=0.20 * d, look=(0.25 * d, 0.02), mouth="smile", t=t, arrow=False)
        O["y2"].set((-0.55, 0.62, 0.56), 0.0, legs=(1.4, 1.4), armL=(1.0, 0.1), armR=(1.0, 0.1), side=-(0.42 if y > 0 else 0.12) * y, tilt=-(0.25 if y > 0 else 0.10) * y, look=(0, -0.10), mouth="sad" if abs(y) < 0.5 else "o", brow=0.9, eyes=0.8, t=t + 1, arrow=False)
        put(O["whl"], (0.55, 0.06, 1.30), (0.35, 1.3 * d, 0))
        for i, o in enumerate(O["t2"]):
            u = ((i / 6) + 0.16 * t) % 1                         # they come out of the distance behind us and slide away
            sx = -1 if i % 2 else 1
            put(o, (sx * (3.9 - 2.3 * u) - 1.3 * cv(a), 1.75, 0.03), None, (1.1 - 0.7 * u) * smooth((1 - u) / 0.15))
        k = smooth((a - 1.2) / 0.4) * (1 - smooth((a - 3.2) / 0.4))
        put(O["sig"], (1.22, -0.55, 1.92 - 1.9 * (1 - k)), None, 0.9 if k > 0.01 else 0.0)
        return {"pts": {"d": (0.55, -0.3, 2.30), "y": (-0.55, -0.3, 2.30)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "carro":
        n = max(1, min(5, int(1 + 4.6 * row["k"])))
        if t > T_ASK:
            return ("VOCÊ ENJOA LENDO?", None, GOLD, INK)
        return (f"ENJOO: NÍVEL {n}", None, RED if n > 3 else CREAM if n > 1 else TEAL, CREAM if n > 3 or n == 1 else INK)
    if w == "briga":
        return ("OLHO: ESTÁ PARADO", None, CREAM, INK, 56) if row["b"] < 0 else ("OUVIDO: ESTÁ MEXENDO", None, GOLD, INK, 54) if row["f"] < 0 else ("E O CÉREBRO: HÃ?!", None, RED, CREAM, 56)
    return ("ELE JÁ SABE DA CURVA", None, TEAL, CREAM, 54) if row["a"] < 5.6 else ("VOCÊ SÓ DESCOBRE DEPOIS", None, RED, CREAM, 50)


EP = dict(
    end=END, title=("POR QUE VOCÊ", "ENJOA NO CARRO?"), counter=counter, fstop=3.2,
    shots=[(0, "carro", (0.05, 0, 1.30), 5.7, 14, 9), (T_EYE, "carro", (0.02, 0, 1.34), 5.5, 20, 9), (T_EYE, "briga", (0, 0, 1.55), 5.8, -3, 5, "cut"), (T_DRIVE, "briga", (0.02, 0, 1.55), 5.6, 3, 5),
           (T_DRIVE, "frente", (0, 0, 1.38), 6.0, -4, 8, "cut"), (T_WIN, "frente", (0, 0, 1.38), 5.7, 4, 8), (T_WIN, "carro", (0.0, 0, 1.36), 5.8, 16, 9, "cut"), (T_CARD - 0.1, "carro", (0.0, 0, 1.34), 5.6, 10, 9), (T_CARD + 1.2, "carro", (0.0, 0, 0.85), 8.0, 8, 9)],
    caps=[(0.0, "LER NO CARRO: BOA IDEIA?"), (T_SICK, "DOIS MINUTOS DEPOIS…", RED, CREAM), (T_EYE, "SEU OLHO SÓ VÊ A PÁGINA PARADA"), (T_EAR, "MAS O OUVIDO SENTE O BALANÇO"), (T_FIGHT, "OS DOIS BRIGAM NO CÉREBRO"), (T_FIGHT + 2.4, "E O ESTÔMAGO PAGA A CONTA", RED, CREAM), (T_DRIVE, "E POR QUE O MOTORISTA NÃO ENJOA?"), (T_CURVE, "ELE SABE O QUE VEM AÍ", GOLD, INK), (T_WIN, "ENTÃO FAÇA ISSO:"), (T_WIN + 1.4, "OLHE LONGE, PELA JANELA", GOLD, INK), (T_WIN + 3.8, "OLHO E OUVIDO FAZEM AS PAZES"), (T_ASK, "E VOCÊ? ONDE ENJOA MAIS?"), (T_ASK + 2.0, "CARRO, ÔNIBUS OU BARCO?", GOLD, INK)],
    tags=[(T_EYE + 0.6, T_DRIVE, "e", "PARADO", CREAM, INK, 0, 34), (T_EAR + 0.4, T_DRIVE, "o", "MEXENDO", GOLD, INK, 0, 34), (T_FIGHT + 0.3, T_DRIVE, "b", "?!", RED, CREAM, 0, 46), (T_DRIVE + 0.5, T_WIN, "d", "MOTORISTA", TEAL, CREAM, 0, 28), (T_DRIVE + 0.8, T_WIN, "y", "VOCÊ", CREAM, INK, 0, 30)],
    card=(T_CARD, [(RED, "OLHO × OUVIDO", "um diz parado, o outro mexendo"), (TEAL, "QUEM DIRIGE NÃO ENJOA", "já sabe a próxima curva"), (GOLD, "OLHE PELA JANELA", "os dois voltam a concordar")], "PRÓXIMO: PRA QUE SERVE ESSE BOLSINHO?"),
    cues=[(0.1, "power-up.wav", 0.3), (1.0, "boing.wav", 0.2), (T_SICK, "slide-down.wav", 0.4), (T_EYE + 0.1, "boing.wav", 0.3), (T_EAR + 0.1, "boing.wav", 0.3), *[(T_EAR + 0.6 + 0.5 * i, "squeak.wav", 0.14) for i in range(6)], (T_FIGHT, "clonk_big.wav", 0.4), (T_FIGHT + 0.6, "clonk.wav", 0.3), (T_FIGHT + 1.1, "clonk.wav", 0.3), (T_FIGHT + 2.4, "slide-down.wav", 0.35), (T_DRIVE, "power-up.wav", 0.25), (T_CURVE - 0.6, "ding.wav", 0.35), (T_CURVE + 0.1, "squeak.wav", 0.4), (T_CURVE + 2.6, "squeak.wav", 0.4), (T_WIN, "puff.wav", 0.25), (T_WIN + 1.4, "sparkle.wav", 0.4), (T_ASK, "ding.wav", 0.3), (T_ASK + 2.0, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

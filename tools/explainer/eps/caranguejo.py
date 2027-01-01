"""CuboLab EP149: "Por que o caranguejo anda de lado?" (the joints bend outwards). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import cross  # noqa: E402

END = 42.0
T_GUESS, T_TRY, T_JOINT, T_TWO, T_OLD, T_ASK, T_CARD = 4.2, 7.8, 13.6, 19.6, 25.6, 32.4, 36.8


class Crab:
    """A clay crab. It faces -y; its legs stand out to both sides (+x and -x)."""

    def __init__(self, M, shell=(0.94, 0.36, 0.20), leg=(0.98, 0.56, 0.32), n=""):
        a, b = mat("crs" + n, shell, 0.5), mat("crl" + n, leg, 0.55)
        self.root = empty("crab")
        q = [blob("c0", (0, 0, 0), (0.46, 0.32, 0.20), a, 34), blob("c1", (0, -0.02, -0.06), (0.42, 0.29, 0.14), mat("crb" + n, (0.99, 0.82, 0.62), 0.6), 28)]
        for s in (-1, 1):
            q += [blob("c2", (s * 0.20, 0.06, 0.155), (0.055, 0.045, 0.025), b, 14), tube("c3", [(s * 0.13, -0.24, 0.10), (s * 0.15, -0.28, 0.26)], 0.022, b), ball("c4", (s * 0.15, -0.285, 0.30), 0.070, M["white"], 20), ball("c5", (s * 0.145, -0.345, 0.305), 0.034, M["eye"], 14)]
        q.append(tube("c6", [(-0.07, -0.318, -0.02), (0, -0.330, -0.045), (0.07, -0.318, -0.02)], 0.011, M["eye"]))
        for o in q:
            o.parent = self.root
        self.leg = [(s, i, tube("cl", [(0, 0, 0)] * 13, 0.042, b, taper=[1.25, 1.25, 1.2, 1.15, 1.1, 1.05, 1.0, 0.95, 0.90, 0.82, 0.72, 0.60, 0.42])) for s in (-1, 1) for i in range(4)]
        for _, _, o in self.leg:
            o.parent = self.root
        self.claw = []
        for s in (-1, 1):
            e = empty("claw", parent=self.root)
            u = empty("clu", (0, -0.12, 0.0), e)
            blob("k0", (0, 0, 0), (0.12, 0.16, 0.105), a, 22).parent = e
            prism("k1", [(-0.055, 0), (0.055, 0), (0.0, 0.24)], 0.09, a, (0, 0, 0), 0.02, (PI / 2 + 0.05, 0, 0)).parent = u
            o = prism("k2", [(-0.04, 0), (0.04, 0), (0.0, 0.20)], 0.07, b, (s * -0.075, -0.10, -0.01), 0.02, (PI / 2 + 0.02, 0, s * 0.30))
            o.parent = e
            arm = tube("k3", [(0, 0, 0)] * 8, 0.050, b)
            arm.parent = self.root
            self.claw.append((s, e, u, arm))

    def set(self, loc, face=0.0, s=1.0, side=0.0, fwd=0.0, t=0.0, lift=0.27, tip=0.0, wave=0.0, fa=1.0, sa=1.0):
        """side: distance walked sideways; fwd: distance it tries to walk forwards (the legs swing into each other)."""
        self.root.matrix_basis = T(V(loc) + V((0, 0, lift * s + 0.012 * sa * s * abs(math.sin(side * 11))))) @ R(face, 4, "Z") @ R(tip, 4, "Y") @ cena.Matrix.Scale(s, 4)
        for sg, i, o in self.leg:
            ph = side * 11 + (PI if (i + (sg > 0)) % 2 else 0)
            up = 0.10 * sa * max(0.0, math.cos(ph)) if side else 0.0
            rx = -0.085 * sa * math.sin(ph) if side else 0.0
            ph2 = fwd * 14 + (PI if (i + (sg > 0)) % 2 else 0)
            ry = 0.13 * fa * math.sin(ph2) if fwd else 0.0
            up += 0.07 * fa * max(0.0, math.cos(ph2)) if fwd else 0.0
            y = -0.15 + 0.115 * i
            a = V((sg * 0.38, y, -0.02))
            k = V((sg * 0.70 + 0.4 * rx, y * 1.9 + 0.5 * ry, 0.20 + up))
            m = V((sg * 0.93 + 0.8 * rx, y * 2.3 + 0.9 * ry, 0.00 + up))
            f = V((sg * 1.02 + rx, y * 2.45 + ry, -lift - 0.015 + up))
            retube(o, [tuple(p) for p in bez([a, k, m, f], 12)])
        for sg, e, u, arm in self.claw:
            w = wave * (0.5 + 0.5 * math.sin(t * 7)) if sg > 0 else 0.0
            p = V((sg * (0.50 + 0.10 * w), -0.40, 0.02 + 0.42 * w + 0.015 * math.sin(t * 2 + sg)))
            e.matrix_basis = T(p) @ R(-0.9 * w, 4, "X") @ R(sg * 0.10, 4, "Z")
            u.rotation_euler = (-0.18 - 0.16 * math.sin(t * 5 + sg), 0, 0)
            retube(arm, [tuple(q) for q in bez([V((sg * 0.36, -0.14, -0.02)), V((sg * 0.55, -0.20, 0.06 + 0.1 * w)), p + V((0, 0.10, 0))], 7)])
        return self


def beach(st, name, W=6.0, D=4.6, wall=(0.56, 0.80, 0.90)):
    st.set(name, W, D, (0.93, 0.80, 0.56), wall)
    sea = mat("sea", (0.20, 0.58, 0.68), 0.35)
    box("sea", (0, D / 2 - 0.45, 0.045), (W - 0.1, 0.9, 0.05), sea, 0.02)
    tube("foam", [(-W / 2 + 0.05 + (W - 0.1) * k / 40, D / 2 - 0.90 + 0.05 * math.sin(k * 0.9), 0.06) for k in range(41)], 0.035, st.M["white"])
    for i in range(5):
        r = random.Random(i + 7)
        blob("peb", (r.uniform(-2.6, 2.6), r.uniform(-2.0, -1.5), 0.04), (0.09, 0.07, 0.04), mat("peb", (0.80, 0.66, 0.50), 0.8), 14)


def build(st):
    M = st.M
    O = {}
    beach(st, "praia")
    O["cr"] = Crab(M)
    O["you"] = Boneco(M, you=True, s=0.95)
    # ---- it tries to walk forwards
    beach(st, "teste", wall=(0.94, 0.74, 0.50))
    O["c2"] = Crab(M)
    O["st"] = [prism("star", [(0.10 * math.cos(PI / 2 + k * PI / 5) * (1 if k % 2 == 0 else 0.45), 0.10 * math.sin(PI / 2 + k * PI / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)], 0.03, mat("starm", (1.0, 0.82, 0.22), 0.4, emit=(1, 0.7, 0.1), strength=0.3), (0, 0, 0), 0.005) for _ in range(5)]
    O["fin"] = join("fin", [cyl("f0", (0, 0, 0.75), 0.03, 1.5, mat("polew", (0.94, 0.92, 0.86), 0.6), 14), *[box("f1", (0.10 + 0.12 * i, 0, 1.36 - 0.12 * j), (0.12, 0.02, 0.12), M["white"] if (i + j) % 2 else M["dark"], 0.0) for i in range(4) for j in range(3)]])
    # ---- your knee and its knee
    st.set("joelho", 5.8, 4.6, (0.80, 0.70, 0.56), (0.32, 0.52, 0.56))
    sk, jn = M["skin"][1], mat("jointm", (1.0, 0.76, 0.18), 0.4, emit=(1, 0.6, 0.1), strength=0.2)
    O["thigh"], O["shin"] = empty("thigh"), empty("shin")
    for o in (box("t0", (0, 0, -0.36), (0.25, 0.28, 0.76), M["pants"][0], 0.07),):
        o.parent = O["thigh"]
    for o in (box("t1", (0, 0, -0.36), (0.21, 0.23, 0.72), M["pants"][0], 0.06), box("t2", (0, -0.10, -0.78), (0.24, 0.42, 0.15), M["dark"], 0.05)):
        o.parent = O["shin"]
    O["kn"] = cyl("kn", (0, 0, 0), 0.15, 0.30, jn, 30, (0, PI / 2, 0))
    lg = mat("crl", (0.98, 0.56, 0.32), 0.55)
    O["sh"] = join("shp", [blob("sh0", (0, 0, 0), (0.36, 0.32, 0.24), mat("crs", (0.94, 0.36, 0.20), 0.5), 34), tube("sh1", [(-0.12, -0.28, -0.04), (-0.04, -0.31, -0.07), (0.04, -0.31, -0.07), (0.12, -0.28, -0.04)], 0.012, M["eye"])] + [o for s in (-1, 1) for o in (tube("sh2", [(s * 0.11, -0.18, 0.14), (s * 0.13, -0.22, 0.32)], 0.024, lg), ball("sh3", (s * 0.13, -0.225, 0.36), 0.075, M["white"], 20), ball("sh4", (s * 0.12, -0.290, 0.365), 0.036, M["eye"], 14))], (0.24, 0.0, 1.30))
    O["cl"] = [tube("cl", [(0, 0, 0)] * 7, 0.105, lg, taper=q) for q in ([1.0] * 7, [0.95, 0.9, 0.82, 0.72, 0.6, 0.42, 0.18])]
    O["cj"] = cyl("cj", (0, 0, 0), 0.13, 0.26, jn, 28, (PI / 2, 0, 0))
    # ---- long ago
    beach(st, "antigo", wall=(0.90, 0.62, 0.46))
    O["old"] = Crab(M, (0.52, 0.40, 0.56), (0.70, 0.56, 0.72), "o")
    cols = [((0.94, 0.36, 0.20), (0.98, 0.56, 0.32)), ((0.24, 0.48, 0.74), (0.46, 0.68, 0.88)), ((0.30, 0.60, 0.36), (0.54, 0.78, 0.48)), ((0.92, 0.66, 0.18), (0.98, 0.82, 0.42)), ((0.80, 0.34, 0.54), (0.94, 0.56, 0.70)), ((0.94, 0.36, 0.20), (0.98, 0.56, 0.32))]
    O["kids"] = [Crab(M, *c, n="k%d" % i) for i, c in enumerate(cols)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "praia":
        y = t - T_ASK
        if y < 0:
            x = 0.52 * S((t - 0.2) * 1.5)
            O["cr"].set((x, -0.75, 0.03), 0.0, 0.68, side=x + 5, t=t)
            O["you"].set((0.0, 0.55, 0.03), 0.0, look=(0.55 * x, -0.12), mouth="o" if t < T_GUESS else "flat", brow=0.6, armR=(2.0, 0.4) if t > T_GUESS else (0.2, 0.1), armL=(0.2, 0.1), t=t, arrow=True)
        else:                                                   # both run sideways
            x = 0.50 * S(y * 2.2)
            O["cr"].set((x, -0.85, 0.03), 0.0, 0.68, side=x + 5, t=t, wave=1.0)
            q = abs(S(y * 6.6))
            O["you"].set((x, 0.45, 0.03), 0.0, hop=0.07 * q, armL=(0.0, 0.9 + 0.5 * q), armR=(0.0, 0.9 + 0.5 * q), side=0.10 * C(y * 2.2), mouth="laugh", t=t, arrow=True)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "teste":
        a = t - T_TRY
        go = smooth((a - 0.6) / 0.2) * (1 - smooth((a - 2.4) / 0.2))
        if a < 3.4:
            f = max(0.0, min(a, 2.5) - 0.6) * 1.0
            tip = 0.16 * S(a * 17) * go + 0.16 * smooth((a - 2.4) / 0.2)
            m = smooth((a - 3.0) / 0.35)                        # up again
            O["c2"].set((0.0, lerp(0.35 - 0.10 * f, 0.25, m), 0.03), 0.0, 0.92, fwd=f + 0.02, fa=smooth((a - 0.6) / 0.15) * (1 - smooth((a - 2.6) / 0.3)), t=t, tip=tip * (1 - m), lift=0.27 - 0.10 * smooth((a - 2.4) / 0.2) * (1 - m))
        else:                                                   # sideways it is off like a shot
            x = 0.40 * S(max(0.0, a - 3.5) * 4.2)
            O["c2"].set((x, 0.25, 0.03), 0.0, 0.92, side=x + 5, sa=smooth((a - 3.4) / 0.25), t=t, wave=smooth((a - 3.6) / 0.4))
        for i, o in enumerate(O["st"]):
            on = pop(a, 2.45, 0.2) * (1 - smooth((a - 3.2) / 0.2))
            put(o, (0.42 * C(t * 4 + i * 1.257), 0.2, 1.02 + 0.10 * S(t * 4 + i * 1.257)), (0, t * 2 + i, 0), max(0.0, on))
        O["fin"].location = (-1.18, 1.05, 0.03)
        return {"pts": {"c": (0, -0.3, 1.25)}, "a": a}
    if w == "joelho":
        a, b = t - T_JOINT, t - T_TWO
        q = 0.5 - 0.5 * C(max(0.0, a - 0.3) * 3.2)
        O["thigh"].matrix_basis = T((-0.90, 0.15, 1.82)) @ R(PI / 2 - 0.0, 4, "Z") @ R(-0.55 * q, 4, "X")
        kn = O["thigh"].matrix_basis @ V((0, 0, -0.74))
        O["kn"].matrix_basis = T(kn) @ R(PI / 2, 4, "X")
        O["shin"].matrix_basis = T(kn) @ R(PI / 2, 4, "Z") @ R(0.75 * q, 4, "X")
        r = 0.5 - 0.5 * C(max(0.0, a - 2.2) * 3.2) if a > 2.2 else 0.0
        A = V((0.52, 0, 1.32))
        J = A + V((0.32, 0, 0.36 + 0.10 * r))
        F = J + V((0.04 + 0.26 * r, 0, -1.58 + 0.16 * r))
        on = a > 1.9
        for o, p0, p1, bw in ((O["cl"][0], A, J, 0.06), (O["cl"][1], J, F, 0.10)):
            m = (p0 + p1) / 2 + V((bw, 0, 0.03))
            retube(o, [tuple(v) for v in bez([p0, m, p1], 6)])
        O["cj"].location = J
        show([O["sh"], O["cl"][0], O["cl"][1], O["cj"]], on)
        return {"pts": {"a": (-0.80, -0.5, 0.28), "b": (0.24, -0.5, 0.86), "n": (0.75, -0.5, 2.06)}, "a": a, "b": b, "r": r}
    if w == "antigo":
        a = t - T_OLD
        x = 0.35 * S(a * 1.6)
        k0 = 1 - 0.30 * smooth((a - 2.6) / 0.6)
        O["old"].set((x * (1 - smooth((a - 2.4) / 0.5)), lerp(-0.35, 0.95, smooth((a - 2.6) / 0.7)), 0.03), 0.0, 1.10 * k0, side=x + 5, t=t)
        for i, c in enumerate(O["kids"]):
            kx, ky = ((-0.78, -0.95), (0.78, -0.95), (0.0, -1.35), (-0.95, -0.10), (0.95, -0.10), (0.0, -0.45))[i]
            d = 0.13 * S(t * 2.3 + i)
            k = pop(a, 3.0 + 0.22 * i, 0.3)
            c.set((kx + d, ky, 0.03 if k > 0 else -9), 0.0, 0.40 * max(0.01, k), side=d + 5, t=t + i)
        return {"pts": {"o": (0.0, -0.3, 1.42)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "praia":
        if row["y"] > 0:
            return ("CORRIDA DE LADO!", None, GOLD, INK, 60)
        return ("SÓ DE LADO…", None, CREAM, INK) if row["g"] < 0 else (["ELE É TÍMIDO?", "NÃO SABE O CAMINHO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 56)
    if w == "teste":
        return ("PRA FRENTE…", None, CREAM, INK) if row["a"] < 2.4 else ("TROPEÇOU!", None, RED, CREAM) if row["a"] < 3.5 else ("DE LADO: VOOU!", None, TEAL, CREAM, 60)
    if w == "joelho":
        if row["b"] > 2.0:
            return ("CERCA DE 90%", "DO TRABALHO EM 2 JUNTAS", GOLD, INK)
        return ("SEU JOELHO", "DOBRA PRA FRENTE E PRA TRÁS", CREAM, INK) if row["a"] < 2.2 else ("O DELE", "DOBRA PRO LADO", GOLD, INK)
    return ("200 MILHÕES", "DE ANOS ATRÁS (CERCA DE)", GOLD, INK) if row["a"] < 3.0 else ("DEU CERTO!", None, TEAL, CREAM)


EP = dict(
    end=END, title=("POR QUE O CARANGUEJO", "ANDA DE LADO?"), counter=counter, fstop=3.5,
    shots=[(0, "praia", (0, 0, 0.95), 4.6, -4, 14), (T_GUESS, "praia", (0, 0, 0.92), 4.3, 3, 14), (T_TRY, "praia", (0, 0, 0.92), 4.1, -3, 14), (T_TRY, "teste", (0, 0, 0.78), 4.4, -4, 17, "cut"), (T_JOINT, "teste", (0.12, 0, 0.78), 4.3, 3, 17), (T_JOINT, "joelho", (0.02, 0, 1.22), 4.5, -4, 5, "cut"), (T_TWO, "joelho", (0.02, 0, 1.22), 4.4, 3, 5), (T_OLD, "joelho", (0.04, 0, 1.22), 4.3, -2, 5),
           (T_OLD, "antigo", (0, 0, 0.62), 4.4, -4, 24, "cut"), (T_ASK, "antigo", (0, 0, 0.55), 4.6, 4, 26), (T_ASK, "praia", (0, 0, 0.95), 4.5, 4, 14, "cut"), (T_CARD - 0.1, "praia", (0, 0, 0.95), 4.5, -3, 14), (T_CARD + 1.2, "praia", (0, 0, 0.55), 7.4, -3, 14)],
    caps=[(0.0, "OLHA ELE FUGINDO"), (1.8, "POR QUE NÃO ANDA PRA FRENTE?", GOLD, INK), (T_GUESS, "SERÁ QUE ELE CONSEGUE?"), (T_TRY, "PRA FRENTE, 8 PERNAS JUNTINHAS…"), (T_TRY + 2.4, "UMA BATE NA OUTRA!", RED, CREAM), (T_TRY + 3.6, "DE LADO, NINGUÉM ATRAPALHA", TEAL, CREAM), (T_JOINT, "SEU JOELHO DOBRA ASSIM"), (T_JOINT + 2.2, "O DO CARANGUEJO, PRO LADO", GOLD, INK), (T_JOINT + 4.4, "A PERNA JÁ NASCE APONTANDO PRA LÁ"), (T_TWO, "É ATÉ MAIS FÁCIL DE COMANDAR"), (T_TWO + 2.0, "2 JUNTAS FAZEM QUASE TUDO", GOLD, INK), (T_OLD, "UM ANTEPASSADO COMEÇOU"), (T_OLD + 3.0, "E QUASE TODOS COPIARAM", GOLD, INK), (T_OLD + 4.8, "UNS POUCOS ANDAM PRA FRENTE"), (T_ASK, "AGORA VOCÊ:"), (T_ASK + 1.2, "CORRE DE LADO E CONTA QUEM GANHOU", GOLD, INK)],
    tags=[(T_JOINT + 0.5, T_TWO + 1.8, "a", "VOCÊ", CREAM, INK, 0, 32), (T_JOINT + 2.4, T_TWO + 1.8, "b", "ELE", GOLD, INK, 0, 32), (T_OLD + 0.5, T_OLD + 2.6, "o", "O PRIMEIRO", GOLD, INK, 0, 32)],
    card=(T_CARD, [(RED, "PRA FRENTE, TROPEÇA", "as pernas ficam coladas uma na outra"), (GOLD, "O JOELHO É DE LADO", "2 juntas fazem cerca de 90% do trabalho"), (TEAL, "COMEÇOU UMA VEZ SÓ", "há cerca de 200 milhões de anos")], "PRÓXIMO: POR QUE O SORVETE DÓI NA TESTA?"),
    cues=[(0.1, "clink.wav", 0.2), (0.5, "clink.wav", 0.2), (0.9, "clink.wav", 0.2), (1.8, "ding.wav", 0.3), (T_GUESS, "squeak.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_TRY + 0.7, "clonk.wav", 0.3), (T_TRY + 1.2, "clonk.wav", 0.3), (T_TRY + 1.7, "clonk.wav", 0.3), (T_TRY + 2.4, "wall_fall.wav", 0.2), (T_TRY + 2.5, "sparkle.wav", 0.25), (T_TRY + 3.7, "zip-up.wav", 0.4), (T_JOINT + 0.4, "squeak.wav", 0.3), (T_JOINT + 2.2, "ding.wav", 0.35), (T_TWO + 2.0, "ding.wav", 0.4), (T_OLD, "wind_mighty.wav", 0.15), (T_OLD + 3.0, "puff.wav", 0.25), (T_OLD + 3.3, "puff.wav", 0.25), (T_OLD + 3.6, "puff.wav", 0.25), (T_OLD + 3.9, "puff.wav", 0.25), (T_ASK, "boing.wav", 0.35), (T_ASK + 1.2, "ding.wav", 0.4), (T_ASK + 2.2, "boing.wav", 0.25), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

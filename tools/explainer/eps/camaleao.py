"""CuboLab EP107: "Como o camaleão muda de cor?" (crystals in the skin move apart). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_VOTE, T_BG, T_SKIN, T_FAR, T_WHO, T_WIN, T_YOU, T_CARD = 3.4, 6.2, 12.0, 17.2, 22.6, 26.6, 30.8, 36.8
GREEN, YEL, ORA, BLU = (0.26, 0.66, 0.26), (0.98, 0.80, 0.16), (0.96, 0.36, 0.14), (0.16, 0.46, 0.86)


def mix(a, b, u):
    return tuple(lerp(p, q, u) for p, q in zip(a, b))


class Cam:
    """A chameleon on a branch along x, about 2 units long, looking to -x; it can change its colour."""

    def __init__(self, M, n, ty=-0.25):
        self.root = empty("cam" + n)
        sk, st = tint("cs" + n), tint("ct" + n)
        self.skin, self.stripe, self.lids = [], [], []
        def A(o, l=None):  # noqa: E306
            o.parent = self.root
            if l is not None:
                l.append(o)
            return o
        A(blob("bd", (0.05, 0, 0.42), (0.62, 0.235, 0.36), sk, 48), self.skin)
        A(prism("cr", [(-0.42, 0.62)] + [(-0.42 + 0.105 * k, 0.70 + 0.10 * math.sin(PI * k / 8) + (0.055 if k % 2 else 0.0)) for k in range(9)] + [(0.42, 0.62)], 0.05, sk, bevel=0.012), self.skin)
        A(blob("nk", (-0.52, 0, 0.56), (0.30, 0.20, 0.25), sk, 32), self.skin)
        A(blob("hd", (-0.80, 0, 0.62), (0.32, 0.20, 0.215), sk, 40), self.skin)
        A(prism("cq", [(-0.86, 0.74), (-0.46, 1.10), (-0.40, 0.98), (-0.44, 0.60)], 0.14, sk, bevel=0.05), self.skin)
        A(blob("sn", (-1.05, 0, 0.555), (0.15, 0.125, 0.105), sk, 28), self.skin)
        for k in range(5):
            x = -0.36 + 0.20 * k
            h = 0.36 * math.sqrt(max(0.05, 1 - ((x - 0.05) / 0.62) ** 2))
            pts = [(x + 0.03 * math.sin(3 * u), -0.238 * math.sqrt(max(0.0, 1 - ((x - 0.05) / 0.62) ** 2 - (0.80 * math.cos(u)) ** 2 * 0.99)) - 0.006, 0.42 + 0.80 * h * math.cos(u) / 1.0) for u in [0.25 + (PI - 0.5) * i / 12 for i in range(13)]]
            A(tube("sp", pts, 0.030, st, taper=[0.35 + 0.65 * math.sin(PI * (i + 1) / 14) for i in range(13)]), self.stripe)
        self.eye = []
        for s in (-1, 1):
            e = empty("ee", (-0.82, s * 0.175, 0.68), self.root)
            c = lathe("ec", [(0.0, 0.0), (0.135, 0.0), (0.125, 0.05), (0.075, 0.105), (0.052, 0.110), (0.0, 0.100)], sk, seg=32)
            c.parent = e
            self.skin.append(c)
            p = ball("ep", (0, 0, 0.098), 0.045, M["dark"], 16)
            q = ball("eg", (-0.014, 0.012, 0.138), 0.012, M["white"], 10)
            p.parent = q.parent = e
            self.eye.append((e, s))
        A(tube("mo", bez([(-1.18, -0.075, 0.535), (-1.02, -0.150, 0.525), (-0.84, -0.190, 0.525), (-0.72, -0.185, 0.565)], 12), 0.010, M["dark"]))
        for x, k in ((-0.38, -1), (0.42, 1)):
            for s in (-1, 1):
                A(tube("lg", bez([(x, s * 0.17, 0.34), (x + 0.17 * k, s * 0.30, 0.22), (x + 0.03 * k, s * 0.19, 0.03)], 14), 0.062, sk, taper=[1.15 - 0.35 * i / 14 for i in range(15)]), self.skin)
                A(blob("ft", (x + 0.03 * k, s * 0.145, 0.0), (0.075, 0.075, 0.115), sk, 18), self.skin)
        P = [(0.55, 0, 0.42), (0.80, 0.30 * ty, 0.32), (0.98, 0.95 * ty, 0.08)]
        for k in range(30):                                    # the curl hangs beside the branch, never through it
            a, r = -0.2 - k * 0.36, 0.30 * (1 - k / 34)
            P.append((0.78 + r * math.cos(a) - 0.02, ty, (-0.34 if ty else -0.26) + r * math.sin(a)))
        A(tube("tl", bez(P, 90), 0.135, sk, taper=[max(0.16, 1 - 0.011 * k) for k in range(91)]), self.skin)

    def set(self, p, s=1.0, flip=False, col=GREEN, col2=None, t=0.0, puff=0.0, eye=(0.0, 0.0)):
        self.root.matrix_basis = T(p) @ R(PI if flip else 0.0, 4, "Z") @ cena.Matrix.Diagonal((s, s * (1 + 0.25 * puff), s * (1 + 0.16 * puff), 1.0))
        show(self.root, s > 1e-4)
        for o in self.skin:
            o.color = (*col, 1)
        for o in self.stripe:
            o.color = (*(col2 or mix(col, (0.05, 0.12, 0.05), 0.42)), 1)
        for i, (e, q) in enumerate(self.eye):
            e.rotation_euler = (q * -PI / 2 + 0.45 * eye[1] * math.sin(t * 1.3 + 2 * i), 0.55 * math.sin(t * (1.1 + 0.4 * i) + 2.6 * i) * (1 - abs(eye[0])) - 0.5 * eye[0], 0)
        return self


def branch(M, z, n=0):
    w = mat("bark", (0.46, 0.29, 0.18), 0.8)
    tube("br", bez([(-2.6, 0, z + 0.05), (-1.2, 0, z), (0.2, 0, z), (1.4, 0, z), (2.6, 0, z + 0.12)], 30), 0.095, w)
    lf = mat("leaf", (0.36, 0.62, 0.26), 0.6)
    for x, r, k in ((-1.62, 0.6, 1), (1.62, -0.7, -1), (1.30, 0.8, -1)):
        o = blob("lf", (x, -0.03, z - 0.26 * k * (1 if n else 1)), (0.10, 0.03, 0.22), lf, 20)
        o.rotation_euler = (0.2, r, 0)


def build(st):
    M = st.M
    O = {}
    st.set("galho", 5.6, 4.4, (0.62, 0.50, 0.36), (0.94, 0.66, 0.42))
    for x in (-1.55, 1.55):
        cyl("ps", (x, 0.05, 0.62), 0.075, 1.24, mat("bark", (0.46, 0.29, 0.18), 0.8), 20)
    branch(M, 1.26)
    O["c0"] = Cam(M, "0")
    # ---- does it copy the wall?
    st.set("fundo", 5.6, 4.4, (0.66, 0.62, 0.66), (0.60, 0.62, 0.70))
    for x in (-1.55, 1.55):
        cyl("ps", (x, 0.05, 0.52), 0.075, 1.04, mat("bark", (0.46, 0.29, 0.18), 0.8), 20)
    branch(M, 1.06)
    O["c1"] = Cam(M, "1")
    cs = [mat("q%d" % i, c, 0.6) for i, c in enumerate(((0.96, 0.92, 0.84), (0.90, 0.26, 0.24), (0.18, 0.40, 0.76), (0.98, 0.76, 0.22)))]
    n, sq = 7, 0.42
    chk = merge("chk", [box("cq", ((i - 3) * sq, 0, (j + 0.5) * sq), (sq, 0.08, sq), cs[0] if (i + j) % 2 else cs[1], 0.0) for i in range(n) for j in range(n)])
    dots = merge("dots", [box("dq", (0, 0, n * sq / 2), (n * sq, 0.06, n * sq), cs[2], 0.0)] + [cyl("dc", ((i - 2.5 + 0.5 * (j % 2)) * 0.50, -0.04, (j + 0.5) * 0.46), 0.13, 0.03, cs[3], 28, (PI / 2, 0, 0)) for i in range(6) for j in range(6)])
    strp = merge("strp", [box("sq", ((i - 5) * n * sq / 11, 0, n * sq / 2), (n * sq / 11, 0.08, n * sq), cs[(0, 2)[i % 2]], 0.0) for i in range(11)])
    O["bg"] = [chk, dots, strp]
    O["you"] = Boneco(M, you=True, s=1.0)
    # ---- a piece of skin under the lens: crystals
    st.set("pele", 5.6, 4.4, (0.24, 0.34, 0.24), (0.12, 0.20, 0.26), light=0.95)
    cm = tint("crys", 0.35)
    b = box("cb", (0, 0, 0), (0.20, 0.20, 0.20), cm, 0.035)
    O["cb"], O["cr"] = b, []
    for i in range(7):
        for j in range(6):
            for k in range(2):
                O["cr"].append((copy(b), i - 3, j - 2.5, k))
    O["rin"] = [tube("ri", [(0, 0, 0), (1, 0, 0)], 0.030, mat("white2", (1.0, 0.98, 0.9), 0.4, emit=(1, 1, 0.95), strength=1.4)) for _ in range(3)]
    rt = tint("rout", 1.2)
    O["rout"] = [tube("ro", [(0, 0, 0), (1, 0, 0)], 0.040, rt) for _ in range(3)]
    O["mini"] = Cam(M, "m", 0.0)
    tube("log", [(-0.42, -1.25, 0.085), (0.30, -1.25, 0.095), (1.00, -1.25, 0.08)], 0.075, mat("bark", (0.46, 0.29, 0.18), 0.8))
    # ---- two males, one branch
    st.set("duelo", 5.8, 4.6, (0.52, 0.44, 0.34), (0.40, 0.62, 0.72))
    for x in (-1.65, 1.65):
        cyl("ps", (x, 0.05, 0.62), 0.075, 1.24, mat("bark", (0.46, 0.29, 0.18), 0.8), 20)
    branch(M, 1.26, 1)
    O["a"], O["b"] = Cam(M, "a"), Cam(M, "b")
    # ---- and you?
    st.set("voce", 5.6, 4.4, (0.86, 0.74, 0.54), (0.42, 0.50, 0.66))
    sk = tint("yousk")
    M2 = dict(M)
    M2["skin"] = [sk] * len(M["skin"])
    O["y"] = Boneco(M2, you=True, s=1.75)
    O["yo"] = [o for o in family(O["y"].root) if o.type != "EMPTY" and any(s.material == sk for s in o.material_slots)]
    return O


family = cena.family


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "galho":
        k = (t / 1.15) % 4
        cs = [GREEN, YEL, ORA, (0.16, 0.62, 0.62)]
        i = int(k)
        c = mix(cs[i], cs[(i + 1) % 4], smooth((k - i - 0.45) / 0.45))
        O["c0"].set((0.12, 0, 1.36), 1.08, False, c, None, t)
        return {"pts": {}}
    if w == "fundo":
        a = t - T_BG
        i = min(2, int(a / 1.35))
        for j, o in enumerate(O["bg"]):
            q = a - 1.35 * j
            put(o, (0, 1.15, lerp(-3.4, 0.05, smooth(q / 0.45))), None, 1.0 if j <= i and q > 0 and (j == i or a - 1.35 * (j + 1) < 0.5) else 0.0)
        O["c1"].set((0.12, 0, 1.16), 1.0, False, GREEN, None, t)
        O["you"].set((-1.05, -0.95, 0.03), 0.75, armL=(0.3, 0.2), armR=(2.0, 0.2), look=(0.35, 0.25), mouth="o" if a < 4.0 else "flat", brow=0.6, t=t, arrow=False)
        return {"pts": {}, "a": a}
    if w == "pele":
        a = t - T_SKIN
        far = smooth((t - T_FAR - 0.5) / 2.2)
        d = lerp(0.255, 0.355, far)
        c = mix(BLU, YEL, smooth(far * 1.6)) if far < 0.625 else mix(YEL, ORA, smooth((far - 0.625) / 0.375))
        g = mix(GREEN, YEL, smooth(far * 1.6)) if far < 0.625 else mix(YEL, ORA, smooth((far - 0.625) / 0.375))
        for o, i, j, k in O["cr"]:
            u = pop(a, 0.03 * (i + 3) + 0.05 * (j + 2.5), 0.3)
            put(o, ((i + 0.5 * (j % 1 > 0 and int(j + 2.5) % 2)) * d - 0.05, 0.0 + k * d, 1.18 + 0.09 * far + j * d * lerp(0.92, 0.82, far) + 0.012 * S(t * 5 + i + j)), (0, 0, 0), u)
            o.color = (*c, 1)
        show(O["cb"], False)
        for i in range(3):
            y, x = -0.32, (i - 1) * 0.42
            h = 1.18 + 2.6 * d
            ph = smooth((a - 1.0 - 0.15 * i) / 0.5)
            q0, q1 = V((x - 1.05, y, h + 1.15)), V((x - 0.05, y, h + 0.02))
            retube(O["rin"][i], [q0, q0.lerp(q1, max(0.01, ph))])
            show(O["rin"][i], ph > 0.02)
            p2 = smooth((a - 1.5 - 0.15 * i) / 0.5)
            r0, r1 = V((x + 0.0, y, h + 0.02)), V((x + 1.0, y, h + 1.15))
            retube(O["rout"][i], [r0, r0.lerp(r1, max(0.01, p2))])
            show(O["rout"][i], p2 > 0.02)
            O["rout"][i].color = (*c, 1)
        O["mini"].set((0.30, -1.25, 0.205), 0.36, False, g, None, t)
        return {"pts": {"i": (-1.02, -0.4, 3.02), "o": (1.02, -0.4, 3.02)}, "a": a, "far": far}
    if w == "duelo":
        a = t - T_WHO
        ang = smooth((a - 1.2) / 1.6)
        lose = smooth((t - T_WIN - 1.0) / 0.8)
        ca = mix(GREEN, YEL, smooth(ang * 2)) if ang < 0.5 else mix(YEL, ORA, smooth(ang * 2 - 1))
        cb = mix(GREEN, (0.24, 0.28, 0.18), lose)
        O["a"].set((-0.86 + 0.04 * S(t * 14) * ang * (1 - lose), 0, 1.36), 0.70, True, ca, (0.72, 0.12, 0.10) if ang > 0.6 else None, t, ang, (0.6 * ang, 0))
        O["b"].set((0.92 + 0.10 * lose, 0, 1.36), 0.66, False, cb, None, t + 2, 0.35 * ang * (1 - lose), (0.6 * ang * (1 - lose), 0))
        return {"pts": {"a": (-0.80, -0.5, 2.35), "b": (0.95, -0.5, 2.25)}, "a": a, "lose": lose, "ang": ang}
    if w == "voce":
        a = t - T_YOU
        cs = [(0.90, 0.24, 0.18), (0.26, 0.52, 0.86), (0.98, 0.78, 0.24), (0.36, 0.72, 0.40)]
        k = min(3.999, max(0.0, a / 1.4))
        i = int(k)
        c = mix(cs[max(0, i - 1)], cs[i], smooth((k - i) / 0.3)) if i else cs[0]
        for o in O["yo"]:
            o.color = (*c, 1)
        m, b, l = [("flat", -1.0, 0.0), ("sad", 0.9, -0.15), ("laugh", 0.4, 0.05), ("smile", 0.0, 0.0)][i]
        O["y"].set((0, 0, 0.03), 0.18 * S(t), armL=(0.3, 0.5) if i != 2 else (2.4, 0.4), armR=(0.3, 0.5) if i != 2 else (2.4, 0.4), look=(0, l), mouth=m, brow=b, hop=0.12 * abs(S(t * 7)) * (i == 2), t=t)
        return {"pts": {}, "i": i}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "galho":
        return ("TROCA DE ROUPA SOZINHO", None, CREAM, INK, 52) if t < T_VOTE else ("PRA SE ESCONDER?", None, TEAL, CREAM)
    if w == "fundo":
        return ("FUNDO %d DE 3: VERDE" % min(3, 1 + int(row["a"] / 1.35)), None, CREAM, INK, 56) if row["a"] < 4.1 else ("NÃO COPIA O FUNDO", None, RED, CREAM, 56)
    if w == "pele":
        return ("JUNTOS = VERDE", None, TEAL, CREAM) if row["far"] < 0.2 else ("AFASTADOS = AMARELO", None, GOLD, INK, 52) if row["far"] < 0.75 else ("MAIS LONGE = VERMELHO", None, RED, CREAM, 50)
    if w == "duelo":
        return ("ENCONTROU UM RIVAL", None, CREAM, INK, 56) if row["ang"] < 0.6 else ("FICOU BRAVO!", None, RED, CREAM) if row["lose"] < 0.5 else ("O OUTRO DESISTIU", None, GOLD, INK, 56)
    return (["COM RAIVA", "TRISTE", "ANIMADO", "DE BOA"][row["i"]], None, [RED, NAVY, GOLD, TEAL][row["i"]], [CREAM, CREAM, INK, CREAM][row["i"]])


EP = dict(
    end=END, title=("COMO O CAMALEÃO", "MUDA DE COR?"), counter=counter, fstop=3.2,
    shots=[(0, "galho", (0.0, 0, 1.62), 4.7, -5, 6), (T_BG, "galho", (-0.05, 0, 1.62), 4.2, 5, 6), (T_BG, "fundo", (0.0, 0, 1.40), 4.9, -4, 6, "cut"), (T_SKIN, "fundo", (0.0, 0, 1.40), 4.6, 4, 6),
           (T_SKIN, "pele", (0.0, 0, 1.55), 5.2, -6, 9, "cut"), (T_WHO, "pele", (0.0, 0, 1.55), 4.9, 6, 9), (T_WHO, "duelo", (0.03, 0, 1.58), 6.1, -4, 6, "cut"), (T_YOU, "duelo", (0.06, 0, 1.58), 5.9, 4, 6),
           (T_YOU, "voce", (0, 0, 1.52), 5.6, -4, 6, "cut"), (T_CARD - 0.1, "voce", (0, 0, 1.50), 5.3, 4, 6), (T_CARD + 1.2, "voce", (0, 0, 0.90), 7.8, 4, 6)],
    caps=[(0.0, "ELE MUDA DE COR EM MINUTOS"), (T_VOTE, "SERÁ QUE ELE COPIA O FUNDO?"), (T_BG, "XADREZ? BOLINHAS? LISTRAS?"), (T_BG + 4.1, "NADA! ISSO É LENDA", RED, CREAM), (T_SKIN, "NA PELE DELE HÁ CRISTAIS"), (T_SKIN + 2.4, "JUNTINHOS, ELES DEVOLVEM AZUL"), (T_SKIN + 3.9, "COM O AMARELO DA PELE: VERDE", TEAL, CREAM), (T_FAR, "AÍ ELE ESTICA A PELE…"), (T_FAR + 2.2, "E A COR MUDA SEM TINTA!", GOLD, INK), (T_WHO, "E POR QUE ELE FAZ ISSO?"), (T_WHO + 2.0, "PRA MANDAR RECADO", GOLD, INK), (T_WIN, "“ESSE GALHO É MEU!”", RED, CREAM), (T_YOU, "E SE FOSSE COM VOCÊ?"), (T_YOU + 2.8, "DE QUE COR VOCÊ ESTÁ AGORA?", GOLD, INK)],
    tags=[(T_SKIN + 1.4, T_WHO, "i", "LUZ", CREAM, INK, 0, 34), (T_SKIN + 2.0, T_FAR + 0.6, "o", "AZUL", NAVY, CREAM, 0, 34), (T_FAR + 1.6, T_WHO, "o", "OUTRA COR", GOLD, INK, 0, 32), (T_WIN, T_YOU, "a", "GRRR", RED, CREAM, 0, 36)],
    card=(T_CARD, [(RED, "NÃO COPIA O FUNDO", "xadrez então, nem pensar"), (TEAL, "SÃO CRISTAIS NA PELE", "mais juntos ou mais afastados"), (GOLD, "É UM RECADO", "pra rivais e pra namoradas")], "PRÓXIMO: POR QUE A MOEDA TEM RISQUINHOS?"),
    cues=[(0.1, "puff.wav", 0.25), *[(0.75 + 1.15 * i, "zip-up.wav", 0.28) for i in range(3)], (T_VOTE, "ding.wav", 0.35), *[(T_BG + 0.1 + 1.35 * i, "clonk.wav", 0.4) for i in range(3)], (T_BG + 4.1, "ding.wav", 0.4), (T_SKIN + 0.1, "sparkle.wav", 0.35), (T_SKIN + 1.4, "clink.wav", 0.35), (T_FAR + 0.5, "zip-up.wav", 0.4), (T_FAR + 2.2, "sparkle.wav", 0.4), (T_WHO, "puff.wav", 0.25), (T_WHO + 1.3, "power-up.wav", 0.4), (T_WIN, "clonk_big.wav", 0.4), (T_WIN + 1.0, "slide-down.wav", 0.4), *[(T_YOU + 0.05 + 1.4 * i, "boing.wav", 0.32) for i in range(4)], (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP178: "Por que o suco fica horrível depois da pasta de dente?" (the foam switches sweet off). Facts and sources: docs/explainer/SLATE7.md."""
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
T_GUESS, T_LINGUA, T_ESPUMA, T_AZEDO, T_PASSA, T_ASK, T_CARD = 4.2, 7.8, 13.0, 19.4, 26.0, 32.4, 36.8


def bump(M, col, name):
    """A little taste bud: a stem with a cup on top; origin at its foot."""
    return lathe(name, [(0.0, 0.0), (0.13, 0.0), (0.12, 0.10), (0.15, 0.22), (0.19, 0.30), (0.17, 0.33), (0.12, 0.28), (0.0, 0.25)], mat(name, col, 0.6), (0, 0, 0), 28)


def build(st):
    M = st.M
    O = {}
    wood = mat("wood", (0.60, 0.42, 0.27), 0.8)
    ora, foam = mat("ora", (1.0, 0.56, 0.08), 0.35), mat("foam", (0.90, 0.94, 0.95), 0.5)
    # ---- in the bathroom
    st.set("pia", 6.0, 4.8, (0.62, 0.76, 0.78), (0.52, 0.78, 0.78))
    O["you"] = Boneco(M, you=True, s=1.40)
    O["br"] = join("br", [box("b0", (0, 0, 0), (0.60, 0.05, 0.07), mat("brh", (0.90, 0.28, 0.34), 0.5), 0.02), box("b1", (-0.24, -0.045, 0), (0.17, 0.06, 0.075), M["white"], 0.01), blob("b2", (-0.24, -0.090, 0.0), (0.085, 0.03, 0.035), mat("pst", (0.30, 0.76, 0.90), 0.4), 16)])
    O["gl"] = lathe("gl", [(0.0, 0.0), (0.12, 0.0), (0.15, 0.36), (0.14, 0.36), (0.11, 0.02), (0.0, 0.02)], glass("glg", (0.84, 0.94, 1.0), 0.10), (0, 0, 0), 32)
    O["ju"] = lathe("ju", [(0.0, 0.02), (0.108, 0.02), (0.133, 0.29), (0.0, 0.29)], ora, (0, 0, 0), 30)
    O["st"] = tube("stw", [(0.02, 0, 0.05), (0.07, 0, 0.44), (0.13, 0, 0.52)], 0.014, mat("redk", (0.88, 0.16, 0.14), 0.5))
    O["fo"] = [ball("fo", (0, 0, 0), 0.055, foam, 14) for _ in range(9)]
    # ---- the tongue with its sensors
    st.set("lingua", 6.0, 4.8, (0.62, 0.76, 0.78), (0.36, 0.22, 0.34))
    box("tong", (0, 0.35, 0.36), (2.6, 1.3, 0.66), mat("tong", (0.90, 0.46, 0.48), 0.7), 0.16)
    ye, gr = (1.0, 0.74, 0.14), (0.30, 0.60, 0.26)
    O["bu"] = [bump(M, ye, "sw%d" % i) for i in range(2)] + [bump(M, gr, "am%d" % i) for i in range(2)]
    O["bx"] = (-0.84, -0.28, 0.28, 0.84)
    O["su"] = [box("su", (0, 0, 0), (0.105, 0.105, 0.105), M["white"], 0.012) for _ in range(10)]
    O["az"] = [prism("az", [(0.085 * (1.0 if j % 2 else 0.45) * math.cos(j * PI / 6), 0.085 * (1.0 if j % 2 else 0.45) * math.sin(j * PI / 6)) for j in range(12)], 0.07, mat("azm", (0.52, 0.80, 0.20), 0.5), (0, 0, 0), 0.006) for _ in range(10)]
    O["f2"] = [ball("fo", (0, 0, 0), 0.085, foam, 16) for _ in range(46)]
    O["lt"] = [ball("lt", (0, 0, 0), 0.075, tint("ltm%d" % i, 0.9, False), 18) for i in range(4)]
    O["no"] = [cross("no", mat("redg", (0.94, 0.30, 0.24), 0.4, emit=(1, 0.15, 0.08), strength=0.15), 0.12, 0.055) for _ in range(2)]
    # ---- the face
    st.set("cara", 6.0, 4.8, (0.62, 0.76, 0.78), (0.96, 0.70, 0.38))
    O["b3"] = Boneco(M, you=True, s=2.0)
    O["g3"] = [lathe("gl", [(0.0, 0.0), (0.12, 0.0), (0.15, 0.36), (0.14, 0.36), (0.11, 0.02), (0.0, 0.02)], glass("glg", (0.84, 0.94, 1.0), 0.10), (0, 0, 0), 32), lathe("ju", [(0.0, 0.02), (0.108, 0.02), (0.133, 0.29), (0.0, 0.29)], ora, (0, 0, 0), 30)]
    # ---- wait a little
    st.set("espera", 6.0, 4.8, (0.62, 0.76, 0.78), (0.60, 0.52, 0.74))
    cyl("tb", (0.0, 0.15, 0.32), 1.0, 0.06, wood, 60), cyl("tl", (0.0, 0.15, 0.15), 0.08, 0.30, wood, 20)
    O["g4"] = [lathe("gl", [(0.0, 0.0), (0.12, 0.0), (0.15, 0.36), (0.14, 0.36), (0.11, 0.02), (0.0, 0.02)], glass("glg", (0.84, 0.94, 1.0), 0.10), (0, 0, 0), 32), lathe("ju", [(0.0, 0.02), (0.108, 0.02), (0.133, 0.29), (0.0, 0.29)], ora, (0, 0, 0), 30)]
    cyl("ck", (0.0, 0.45, 1.72), 0.46, 0.06, M["white"], 48, (PI / 2, 0, 0)), ring("ck2", (0, 0.42, 1.72), 0.46, 0.05, mat("redk", (0.88, 0.16, 0.14), 0.5), (PI / 2, 0, 0), 48)
    for k in range(12):
        a = k * PI / 6
        box("tk", (0.37 * math.sin(a), 0.405, 1.72 + 0.37 * math.cos(a)), (0.03, 0.02, 0.06), M["dark"], 0.0)
    O["hd"] = box("hd", (0, 0, 0), (0.04, 0.02, 0.34), M["dark"], 0.005)
    O["b4"] = Boneco(M, you=True, s=0.95)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "pia":
        y = t - T_ASK
        brush = 1 - smooth((t - 1.7) / 0.3) if y < 0 else 0.0
        drink = smooth((t - 2.0) / 0.5) if y < 0 else 1.0
        bad = t > 3.0 and y < 0
        b = O["you"].set((0.0, 0.1, 0.03), 0.0, armL=(0.2, 0.15) if y > 0 else (lerp(0.2, 1.70, drink), -0.22 * drink), armR=(lerp(0.2, 1.85, brush), -0.30 * brush) if y < 0 else (1.4, 0.2), look=(0.05 * S(t * 2), -0.05 if not bad else 0.0), mouth="flat" if y < 0 and t < 3.0 else "sad" if bad else "smile", eyes=0.12 if bad else 1.0, brow=-0.8 if bad else 0.5, tilt=0.10 * S(t * 14) * bad * (t < 4.4), t=t, arrow=y > 0)
        h = b.at((0.02 + 0.05 * S(t * 16), -0.245, 0.085))
        put(O["br"], (h.x + 0.22, h.y - 0.06, h.z), None, 1.15 * brush)
        for i, o in enumerate(O["fo"]):
            r = random.Random(i)
            p = b.at((r.uniform(-0.10, 0.10), -0.225, 0.075 + r.uniform(-0.04, 0.03)))
            put(o, tuple(p), None, (0.5 + 0.6 * r.random()) * smooth(t / 0.4 + 0.5) * (1 - smooth((t - 1.8) / 0.4)) if y < 0 else 0.0)
        q = b.hand(1 if y > 0 else 0).translation
        for o in (O["gl"], O["ju"], O["st"]):
            put(o, (q.x + 0.03, q.y - 0.14, q.z - 0.14), None, 1.25 * (drink if y < 0 else 1.0))
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "lingua":
        a, e = t - T_LINGUA, t - T_ESPUMA
        cover = smooth((e - 0.4) / 1.0)
        for i, o in enumerate(O["bu"]):
            put(o, (O["bx"][i], 0.0, 0.68), None, 1.35)
        sweet = (1 - cover) * smooth((a - 1.4) / 0.4)
        sour = smooth((e - 2.8) / 0.6) if e > 0 else 0.25 * smooth((a - 1.8) / 0.4)
        for i, o in enumerate(O["lt"]):
            k = (sweet if i < 2 else sour) * (0.85 + 0.15 * S(t * 9 + i))
            c = (1.0, 0.80, 0.20) if i < 2 else (0.55, 0.95, 0.25)
            o.color = tuple(lerp(0.16, x, k) for x in c) + (1,)
            put(o, (O["bx"][i], -0.05, 1.34), None, 1.0 + 0.6 * k)
        for i, o in enumerate(O["su"]):
            r = random.Random(i)
            u = ((a if e < 0 else e) * 0.55 + i / 10) % 1
            x = O["bx"][i % 2] + r.uniform(-0.12, 0.12)
            stop = 1.62 if e > 0.9 else 1.12
            z = lerp(2.35, stop, min(1, u * 1.35))
            sl = smooth((u - 0.74) / 0.26) if e > 0.9 else 0.0   # it slides off the foam
            put(o, (x + sl * 0.40 * (-1 if x < -0.56 else 1), -0.10, z - 0.45 * sl * sl), (0.2 * i, i, 0.3 * i), smooth(u / 0.1) * (1 - smooth((u - 0.9) / 0.1)))
        for i, o in enumerate(O["az"]):
            r = random.Random(i + 30)
            u = (a * 0.55 + i / 10 + 0.05) % 1
            x = O["bx"][2 + i % 2] + r.uniform(-0.12, 0.12)
            put(o, (x, -0.10, lerp(2.35, 1.12, min(1, u * 1.35))), (0, t * 2 + i, 0), smooth(u / 0.1) * (1 - smooth((u - 0.78) / 0.12)))
        for i, o in enumerate(O["f2"]):
            r = random.Random(i + 80)
            j = i % 2
            an, rr = r.uniform(0, 2 * PI), 0.26 * math.sqrt(r.random())
            p = (O["bx"][j] + rr * C(an), -0.02 - 0.20 * r.random(), 1.12 + 0.30 * r.random() + 0.012 * S(t * 3 + i))
            put(o, p, None, cover * (0.6 + 0.7 * r.random()))
        for i, o in enumerate(O["no"]):
            put(o, (O["bx"][i], -0.42, 1.30), None, pop(e, 1.6 + 0.2 * i, 0.3) if e > 0 else 0.0)
        return {"pts": {"d": (-0.56, -0.5, 0.52), "z": (0.56, -0.5, 0.52)}, "a": a, "e": e}
    if w == "cara":
        a = t - T_AZEDO
        u = a % 3.2
        sip = smooth(u / 0.4) * (1 - smooth((u - 1.0) / 0.4))
        bad = smooth((u - 1.1) / 0.25) * (1 - smooth((u - 2.8) / 0.3))
        b = O["b3"].set((0.0, 0.2, 0.03), 0.0, armL=(0.2, 0.15), armR=(1.0 + 0.95 * sip, -0.30 * sip), look=(0.10 * S(t * 16) * bad, 0.05 * sip), mouth="o" if sip > 0.5 else "sad" if bad > 0.4 else "smile", eyes=1 - 0.88 * bad, brow=-0.9 * bad, squash=1 - 0.05 * bad, t=t, arrow=False)
        q = b.hand(1).translation
        for o in O["g3"]:
            put(o, (q.x, q.y - 0.17, q.z - 0.10), (-0.35 * sip, 0, 0), 1.5)
        return {"pts": {}, "a": a, "bad": bad}
    if w == "espera":
        a = t - T_PASSA
        for o in O["g4"]:
            put(o, (0.40, -0.05, 0.36), None, 1.35)
        h = a * 1.5
        put(O["hd"], (0.15 * S(h), 0.395, 1.72 + 0.15 * C(h)), (0, h, 0), 1.0)
        O["b4"].set((-0.62, -0.30, 0.03), 0.35, armL=(0.2, 0.2), armR=(0.2, 0.2) if a < 3.2 else (1.7, 0.1), look=(0.1, 0.12), mouth="flat" if a < 3.2 else "smile", brow=0.4, t=t, arrow=True)
        return {"pts": {}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "pia":
        if row["y"] > 0:
            return ("ANTES OU DEPOIS?", None, GOLD, INK, 60)
        return ("ESCOVOU…", None, TEAL, CREAM, 62) if t < 1.9 else ("BLERGH!", None, RED, CREAM, 70) if row["g"] < 0 else (["O SUCO ESTRAGOU?", "É O GOSTO DE MENTA?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 54)
    if w == "lingua":
        if row["e"] < 0:
            return ("SENSORES DE GOSTO", None, CREAM, INK, 58)
        return ("CHEGOU A ESPUMA", None, TEAL, CREAM, 60) if row["e"] < 1.6 else ("DOCE: BLOQUEADO!", None, RED, CREAM, 58)
    if w == "cara":
        return ("SOBROU SÓ O AZEDO", None, RED, CREAM, 56)
    return ("ESPERA UM POUCO", None, CREAM, INK, 60) if row["a"] < 3.2 else ("O DOCE VOLTA!", None, GOLD, INK, 62)


EP = dict(
    end=END, title=("SUCO DEPOIS DA", "PASTA DE DENTE: ECA!"), counter=counter, fstop=4.0,
    shots=[(0, "pia", (0, 0, 1.18), 3.6, -5, 5), (T_GUESS, "pia", (0, 0, 1.18), 3.4, 4, 5), (T_LINGUA, "pia", (0, 0, 1.18), 3.4, 2, 5), (T_LINGUA, "lingua", (0, 0, 1.24), 4.2, -3, 7, "cut"), (T_ESPUMA, "lingua", (0, 0, 1.24), 4.1, 1, 7), (T_AZEDO, "lingua", (0, 0, 1.22), 3.9, 3, 7), (T_AZEDO, "cara", (0, 0, 1.50), 3.7, -4, 4, "cut"), (T_PASSA, "cara", (0, 0, 1.50), 3.4, 4, 4),
           (T_PASSA, "espera", (0, 0, 1.10), 4.0, -4, 8, "cut"), (T_ASK, "espera", (0, 0, 1.08), 3.8, 3, 8), (T_ASK, "pia", (0, 0, 1.24), 3.8, 3, 5, "cut"), (T_CARD - 0.1, "pia", (0, 0, 1.24), 3.7, -3, 5), (T_CARD + 1.2, "pia", (0, 0, 0.80), 7.2, -3, 6)],
    caps=[(0.0, "TODO DIA DE MANHÃ"), (2.0, "E AÍ VEM O SUCO…", GOLD, INK), (T_GUESS, "QUEM ESTRAGOU O SUCO?"), (T_LINGUA, "NA LÍNGUA, CADA UM SENTE UM GOSTO"), (T_LINGUA + 2.6, "UNS O DOCE, OUTROS O AZEDO", GOLD, INK), (T_ESPUMA, "O QUE FAZ ESPUMA NA PASTA…"), (T_ESPUMA + 2.8, "…TAPA QUEM SENTE O DOCE", TEAL, CREAM), (T_AZEDO, "O SUCO É O MESMO"), (T_AZEDO + 2.8, "SÓ O DOCE SUMIU", GOLD, INK),
          (T_PASSA, "NÃO ESTRAGA NADA"), (T_PASSA + 3.2, "PASSA SOZINHO", TEAL, CREAM), (T_ASK, "VOCÊ ESCOVA…")],
    tags=[(T_LINGUA + 0.6, T_AZEDO, "d", "DOCE", GOLD, INK, 0, 28), (T_LINGUA + 0.6, T_AZEDO, "z", "AZEDO", TEAL, CREAM, 0, 28)],
    card=(T_CARD, [(TEAL, "A ESPUMA TAPA O DOCE", "por um tempinho"), (RED, "SOBRA O AZEDO", "e o amargo também"), (GOLD, "DEPOIS VOLTA", "a língua fica normal")], "PRÓXIMO: POR QUE A ESTÁTUA FICOU VERDE?"),
    cues=[(0.2, "squeak.wav", 0.2), (0.7, "squeak.wav", 0.2), (2.3, "drip.wav", 0.3), (3.0, "clonk.wav", 0.35), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_LINGUA + 1.4, "ding.wav", 0.3), (T_LINGUA + 1.9, "clink.wav", 0.25), (T_ESPUMA + 0.4, "splash.wav", 0.18), (T_ESPUMA + 1.7, "clonk.wav", 0.35), (T_ESPUMA + 2.8, "power-up.wav", 0.2),
          (T_AZEDO + 0.2, "drip.wav", 0.25), (T_AZEDO + 1.2, "boing.wav", 0.35), (T_AZEDO + 4.4, "boing.wav", 0.3), (T_PASSA + 0.8, "clink.wav", 0.2), (T_PASSA + 3.2, "ding.wav", 0.35), (T_ASK, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

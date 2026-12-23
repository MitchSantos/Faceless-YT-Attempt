"""CuboLab EP83: "Por que sua voz gravada é estranha?" (the recording has no bone sound). Facts and sources: docs/explainer/SLATE4.md."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, join, lathe, lerp, mat, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 41.5
T_HEAD, T_BONE, T_EQ, T_OFF, T_FR, T_TEST, T_CARD = 4.8, 10.4, 17.4, 21.4, 26.0, 31.4, 36.6


def phone(M, s=1.0):
    o = join("phone", [box("ph", (0, 0, 0), (0.30, 0.05, 0.56), M["dark"], 0.05), box("ps", (0, -0.028, 0.01), (0.255, 0.01, 0.48), mat("pscr", (0.30, 0.78, 0.90), emit=(0.25, 0.70, 0.85), strength=0.6, clay=0), 0.02), prism("pp", [(-0.05, 0.08), (0.08, 0.0), (-0.05, -0.08)], 0.012, M["white"], (0, -0.038, 0.02), 0.004)])
    o.scale = (s, s, s)
    return o


def build(st):
    M = st.M
    O = {}
    blue, orange, bone = mat("airb", (0.32, 0.66, 0.94), 0.3), mat("boneo", (0.98, 0.58, 0.16), 0.3), mat("bonew", (0.95, 0.92, 0.84))
    # ---- the shock
    st.set("audio", 5.6, 4.2, (0.84, 0.66, 0.70), (0.36, 0.34, 0.58))
    O["you"] = Boneco(M, you=True, s=2.2)
    O["ph"] = phone(M, 1.35)
    O["wv"] = [ring("wv", (0, 0, 0), 0.30, 0.030, blue, (PI / 2, 0, 0)) for _ in range(5)]
    O["note"] = [join("nt", [blob("nb", (0, 0, 0), (0.10, 0.05, 0.075), blue, 18), tube("ns", [(0.085, 0, 0), (0.085, 0, 0.32), (0.22, 0, 0.22)], 0.02, blue)]) for _ in range(5)]
    # ---- the head, cut open from the side: mouth on the right, ear in the middle
    st.set("cabeca", 5.8, 4.4, (0.80, 0.74, 0.62), (0.24, 0.44, 0.52))
    skin, skin2 = M["skin"][1], mat("inside", (0.90, 0.62, 0.55))
    box("hd", (0, 0.30, 1.95), (2.10, 0.70, 1.90), skin, 0.26)
    box("bn", (0, -0.03, 1.98), (1.78, 0.12, 1.58), bone, 0.22)
    box("in", (0, -0.07, 2.02), (1.56, 0.12, 1.36), skin2, 0.18)
    box("hr", (-0.06, 0.28, 2.98), (2.18, 0.76, 0.34), M["hair"][0], 0.12)
    box("hb", (-1.02, 0.28, 2.35), (0.22, 0.74, 1.40), M["hair"][0], 0.09)
    box("ns", (1.13, 0.24, 1.98), (0.22, 0.26, 0.26), skin, 0.07)
    box("ey", (0.80, -0.145, 2.32), (0.10, 0.03, 0.26), M["eye"], 0.02)
    box("nk", (-0.18, 0.30, 0.62), (0.90, 0.60, 1.10), skin, 0.12)
    O["mouth"] = [blob("mt", (0.93, -0.10, 1.42), (0.20, 0.10, 0.10), M["eye"], 28), box("jw", (1.0, -0.06, 1.25), (0.30, 0.24, 0.10), skin, 0.04)]
    sp = []                                                     # the inner ear: a snail
    for k in range(70):
        a = k / 69 * 2.6 * 2 * PI
        r = 0.40 - 0.33 * k / 69
        sp.append((r * math.cos(a), -0.02 * k / 10, r * math.sin(a)))
    O["snail"] = join("snail", [tube("sn", sp, 0.075, mat("snail", (0.98, 0.80, 0.34), 0.3), taper=[1.25 - 0.75 * k / 69 for k in range(70)], res=8)], (-0.32, -0.24, 2.02))
    ps = [(1.12, -0.32, 1.42), (1.72, -0.42, 1.60), (1.62, -0.52, 2.62), (0.90, -0.56, 3.46), (-0.10, -0.56, 3.30), (-0.42, -0.50, 2.70), (-0.34, -0.40, 2.28)]
    pb = [(0.84, -0.20, 1.44), (0.55, -0.24, 1.26), (0.10, -0.26, 1.34), (-0.16, -0.28, 1.62), (-0.28, -0.32, 1.82)]
    O["road"] = [bez(ps, 80), bez(pb, 60)]
    O["rt"] = [tube("ra", O["road"][0], 0.026, blue), tube("rb", O["road"][1], 0.060, orange)]
    O["run"] = [[ball("rn", (0, 0, 0), 0.075, blue, 16) for _ in range(11)], [ball("rn", (0, 0, 0), 0.125, orange, 18) for _ in range(6)]]
    # ---- the sound as bars: low notes on the left
    st.set("barras", 5.8, 4.4, (0.50, 0.42, 0.56), (0.24, 0.22, 0.40))
    box("bs", (0, 0.05, 0.16), (2.55, 0.9, 0.30), M["dark"], 0.06)
    O["bar"] = []
    for i in range(7):
        x = -1.05 + 0.35 * i
        O["bar"].append((box("bb", (x, -0.02, 0), (0.27, 0.42, 1.0), blue, 0.04), box("bo", (x, -0.02, 0), (0.27, 0.42, 1.0), orange, 0.04), x))
    O["ears"] = Boneco(M, you=True, s=1.15)
    O["ph2"] = phone(M, 1.5)
    # ---- everybody else
    st.set("amigos", 5.8, 4.6, (0.86, 0.72, 0.52), (0.30, 0.58, 0.60))
    O["fr"] = [(Boneco(M, i, q, h, 1, s=1.45, long_hair=l), x, y) for i, q, h, l, x, y in ((1, 0, 1, True, -0.92, 0.55), (3, 3, 2, False, 0.92, 0.55), (4, 2, 0, False, 0.0, 1.30))]
    O["you2"] = Boneco(M, you=True, s=1.55)
    O["bub"] = join("bub", [box("bu", (0, 0, 0), (1.9, 0.10, 0.62), M["white"], 0.14), prism("bt", [(-0.12, -0.26), (0.10, -0.26), (-0.20, -0.52)], 0.09, M["white"], (0, 0, 0), 0.01), *[tube("bw", [(-0.70 + 0.14 * i, -0.07, -0.16 * (0.35 + 0.65 * abs(math.sin(i * 1.7)))), (-0.70 + 0.14 * i, -0.07, 0.16 * (0.35 + 0.65 * abs(math.sin(i * 1.7))))], 0.030, blue) for i in range(11)]])
    # ---- the test
    st.set("teste", 5.6, 4.2, (0.62, 0.72, 0.52), (0.88, 0.56, 0.36))
    O["you3"] = Boneco(M, you=True, s=2.2)
    O["ow"] = [ring("ow", (0, 0, 0), 0.34, 0.055, orange, (PI / 2, 0, 0)) for _ in range(4)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "audio":
        k = smooth((t - 0.55) / 0.22)
        Y = O["you"]
        Y.set((-0.42 - 0.22 * k, 0.2, 0.03), 0.30, armR=(lerp(1.25, 1.15, k), 0.12), armL=(lerp(0.3, 2.2, k), lerp(0.1, 0.45, k)), look=(0.12, -0.02), lean=0.10 * k, mouth="smile" if t < 0.55 else "o" if t < 2.6 else "sad", brow=k, eyes=1 + 0.25 * k, t=t if t > 1.4 else 1.0, hop=0.10 * S(PI * min(1, max(0, (t - 0.55) / 0.35))), arrow=False)
        h = Y.hand(1, (0.0, 0, -0.38)).translation
        p = V((h.x + 0.10, h.y - 0.10, h.z + 0.20 + 0.012 * S(t * 30)))
        put(O["ph"], p, (0, 0.12, 0.25))
        for i, o in enumerate(O["wv"]):
            u = (t * 0.9 + i / 5) % 1.0
            put(o, p + V((0.02, -0.12, 0.02)), s=(0.6 + 2.6 * u) if t > 0.25 and u > 0.05 else 0.0)
            o.data.bevel_depth = 0.030 * (1 - u) / (0.6 + 2.6 * u)
        for i, o in enumerate(O["note"]):
            u = (t * 0.5 + i / 5) % 1.0
            put(o, p + V((0.35 * S(i * 2.2 + 3 * u), -0.05, 0.40 + 1.5 * u)), (0, 0.3 * S(t * 4 + i), 0), s=1.2 * min(1, 5 * u, 5 * (1 - u)) * (t > 0.3))
        return {"pts": {"p": (p.x, p.y - 0.1, p.z - 0.52)}}
    if w == "cabeca":
        a = t - T_HEAD
        mo = 0.55 + 0.55 * abs(S(t * 8.3) * C(t * 3.1))
        O["mouth"][0].scale = (1, 1, mo)
        O["mouth"][1].location.z = 1.27 - 0.07 * mo
        show(O["rt"][0], a > 0.9)
        show(O["rt"][1], t > T_BONE)
        for r, (ds, p) in enumerate(zip(O["run"], O["road"])):
            t0 = T_HEAD + 0.9 if r == 0 else T_BONE
            for i, d in enumerate(ds):
                u = (t * (0.42, 0.55)[r] + i / len(ds)) % 1.0
                f = u * (len(p) - 1)
                n = min(int(f), len(p) - 2)
                c = p[n].lerp(p[n + 1], f - n)
                put(d, c + V((0, -0.05, 0.02 * S(t * 20 + i))), s=min(1.0, 9 * u, 9 * (1 - u)) * pop(t, t0, 0.4))
        O["snail"].scale = (1 + 0.05 * S(t * 9),) * 3
        return {"pts": {"a": (1.10, -0.6, 3.50), "b": (0.10, -0.5, 1.08), "e": (-0.42, -0.6, 2.55)}}
    if w == "barras":
        off = smooth((t - T_OFF) / 0.45)
        for i, (b, o, x) in enumerate(O["bar"]):
            q = 0.5 + 0.5 * S(t * (5.1 + 0.7 * i) + i * 1.9)
            hb = (0.25, 0.35, 0.55, 0.85, 1.05, 0.95, 0.70)[i] * (0.65 + 0.45 * q)
            ho = (1.75, 1.55, 1.05, 0.55, 0.25, 0.10, 0.05)[i] * (0.70 + 0.35 * (0.5 + 0.5 * S(t * 4.3 + i * 1.1))) * (1 - off)
            b.scale, b.location.z = (1, 1, hb), 0.31 + hb / 2
            put(o, (x, -0.02, 0.32 + hb + ho / 2), s=(1, 1, ho) if ho > 0.02 else 0.0)
        g = 1 - smooth((t - T_OFF) / 0.3)
        O["ears"].set((0, -1.15, 0.03), PI, s=g, armL=(0.3, 0.1), armR=(0.3, 0.1), t=t, look=(0, 0.2), hop=0.05 * abs(S(t * 4)))
        put(O["ph2"], (0, -1.2, 0.62 + 0.02 * S(t * 26)), (0, 0, 0.15), 1.5 * pop(t, T_OFF + 0.25, 0.35))
        return {"pts": {"g": (-0.75, -0.4, 2.98), "m": (0.0, -0.4, 2.9)}, "off": off}
    if w == "amigos":
        a = t - T_FR
        for i, (o, x, y) in enumerate(O["fr"]):
            o.set((x, y, 0.03), (0.35, -0.35, 0)[i], armL=(0.4 + 0.9 * (S(t * 3 + i) > 0) * (a > 1.8), 0.2), armR=(0.4 + 0.9 * (S(t * 3 + i) < 0) * (a > 1.8), 0.2), look=((0.3, -0.3, 0)[i], -0.10), mouth="laugh" if a > 1.8 else "smile", t=t + i, hop=0.05 * abs(S(t * 5 + i)) * (a > 1.8))
        O["you2"].set((0, -0.75, 0.03), 0.0, armL=(0.2, 0.2) if a < 1.8 else (2.5, 0.30), armR=(0.2, 0.2) if a < 1.8 else (2.5, 0.30), mouth="flat" if a < 1.8 else "o", brow=float(a > 1.8), look=(0.5 * S(a * 2.4) * (a < 1.8), 0.05), t=t, eyes=1.0 if a < 1.8 else 1.2)
        put(O["bub"], (0.0, 0.2, 3.02 + 0.03 * S(t * 3)), s=pop(a, 0.5, 0.35))
        return {"pts": {"b": (0, -0.3, 3.42)}}
    if w == "teste":
        a = t - T_TEST
        k = smooth((a - 0.6) / 0.35)
        O["you3"].set((0, 0.2, 0.03), 0.0, armL=(lerp(0.2, 2.86, k), lerp(0.1, 0.0, k)), armR=(lerp(0.2, 2.86, k), lerp(0.1, 0.0, k)), mouth="o" if a > 1.4 and S(t * 11) > -0.2 else "smile", look=(0.05 * S(t * 3), 0.04), eyes=1.0 if a < 1.4 else 1.15, t=t if a < 1.2 else None, arrow=False, squash=1 + 0.015 * S(t * 22) * (a > 1.4))
        for i, o in enumerate(O["ow"]):
            u = (t * 0.7 + i / 4) % 1.0
            put(o, (0, -0.55 - 0.1 * i, 2.02), s=(0.7 + 3.0 * u) if a > 1.4 and u > 0.04 else 0.0)
            o.data.bevel_depth = 0.055 * (1 - u) / (0.7 + 3.0 * u)
        return {"pts": {"h": (0, -0.4, 0.95)}}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "audio":
        return ("“ESSE SOU EU?!”", None, RED, CREAM) if t > 0.6 else ("OUVINDO O ÁUDIO…", None)
    if w == "cabeca":
        return ("CAMINHOS: 1", "PELO AR", (82, 160, 226), CREAM) if t < T_BONE else ("CAMINHOS: 2", "PELO AR + PELO OSSO", GOLD, INK)
    if w == "barras":
        return ("VOCÊ SE OUVE ASSIM", "AR + OSSO", GOLD, INK, 56) if row["off"] < 0.5 else ("O ÁUDIO SAI ASSIM", "SÓ O AR", (82, 160, 226), CREAM, 56)
    if w == "amigos":
        return ("A VERDADEIRA?", None) if t < T_FR + 1.8 else ("SÓ VOCÊ OUVE A OUTRA", None, TEAL, CREAM, 54)
    return ("FAÇA AGORA", None, GOLD, INK)


EP = dict(
    end=END, title=("POR QUE SUA VOZ", "GRAVADA É ESTRANHA?"), counter=counter, fstop=3.2,
    shots=[(0, "audio", (0.10, 0, 1.55), 4.9, -5, 5), (0.7, "audio", (0.05, 0, 1.60), 5.0, -3, 5), (T_HEAD, "audio", (0.05, 0, 1.60), 4.7, 4, 5), (T_HEAD, "cabeca", (0.36, 0, 2.22), 6.3, -4, 4, "cut"), (T_BONE, "cabeca", (0.36, 0, 2.22), 6.0, 2, 4), (T_BONE + 1.5, "cabeca", (0.30, 0, 2.05), 5.5, 3, 4), (T_EQ, "cabeca", (0.30, 0, 2.05), 5.3, -3, 4),
           (T_EQ, "barras", (0, 0, 1.55), 5.2, -5, 6, "cut"), (T_FR, "barras", (0, 0, 1.45), 5.0, 5, 6), (T_FR, "amigos", (0, 0, 1.70), 5.6, -4, 6, "cut"), (T_TEST, "amigos", (0, 0, 1.70), 5.3, 4, 6),
           (T_TEST, "teste", (0, 0, 1.62), 5.2, 4, 4, "cut"), (T_CARD - 0.1, "teste", (0, 0, 1.62), 5.0, -3, 4), (T_CARD + 1.2, "teste", (0, 0, 0.95), 7.8, -3, 4)],
    caps=[(0.0, "DÁ PLAY NO PRÓPRIO ÁUDIO…"), (0.65, "“ESSA NÃO É MINHA VOZ!”", RED, CREAM), (2.8, "QUAL É A VERDADEIRA?", GOLD, INK), (T_HEAD, "QUANDO VOCÊ FALA, SE OUVE 2 VEZES"), (T_HEAD + 2.6, "1: O SOM DÁ A VOLTA PELO AR"), (T_BONE, "2: ELE CORRE PELOS OSSOS DA CABEÇA", GOLD, INK), (T_BONE + 3.4, "O OSSO LEVA MELHOR O SOM GRAVE", GOLD, INK), (T_EQ, "SOMANDO, SUA VOZ FICA ENCORPADA"), (T_OFF, "O ÁUDIO NÃO TEM O SOM DO OSSO", RED, CREAM), (T_OFF + 2.3, "SOBRA UMA VOZ MAIS FINA"),
          (T_FR, "E COMO OS OUTROS TE OUVEM?"), (T_FR + 1.8, "SEMPRE FOI A DO ÁUDIO", TEAL, CREAM), (T_TEST, "TESTE: TAMPE OS OUVIDOS E FALE"), (T_TEST + 2.6, "FICOU MAIS GRAVE? É O OSSO", GOLD, INK)],
    tags=[(T_HEAD + 1.2, T_EQ, "a", "AR", (82, 160, 226), CREAM, 0, 40), (T_BONE + 0.3, T_EQ, "b", "OSSO", GOLD, INK, 0, 40), (T_EQ + 0.4, T_OFF, "g", "GRAVES", GOLD, INK, 0, 38)],
    card=(T_CARD, [(GOLD, "VOCÊ OUVE AR + OSSO", "o osso da cabeça reforça o grave"), ((82, 160, 226), "O ÁUDIO SÓ TEM O AR", "por isso ela soa mais fina"), (TEAL, "OS OUTROS OUVEM A DO ÁUDIO", "e sempre acharam normal")], "PRÓXIMO: POR QUE O PÁSSARO NÃO TOMA CHOQUE?"),
    cues=[(0.1, "clink.wav", 0.4), (0.55, "boing.wav", 0.5), (0.7, "squeak.wav", 0.4), (2.8, "ding.wav", 0.4), (T_HEAD, "puff.wav", 0.35), (T_HEAD + 1.0, "zip-up.wav", 0.35), (T_BONE, "clonk.wav", 0.5), (T_BONE + 0.2, "clonk.wav", 0.4), (T_BONE + 0.4, "clonk_big.wav", 0.4), (T_BONE + 3.4, "ding.wav", 0.4), (T_EQ, "puff.wav", 0.3), (T_EQ + 0.3, "power-up.wav", 0.35), (T_OFF, "slide-down.wav", 0.5), (T_OFF + 2.3, "squeak.wav", 0.4), (T_FR, "puff.wav", 0.3), (T_FR + 0.5, "boing.wav", 0.35), (T_FR + 1.8, "ding.wav", 0.5), (T_TEST, "puff.wav", 0.3), (T_TEST + 0.7, "clonk.wav", 0.4), (T_TEST + 1.5, "power-up.wav", 0.3), (T_TEST + 2.6, "ding.wav", 0.45), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

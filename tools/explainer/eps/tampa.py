"""CuboLab EP90: "Por que a tampa da caneta tem furo?" (air for whoever swallows it). Facts and sources: docs/explainer/SLATE4.md."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_HOLE, T_NOT, T_TUBE, T_NOHOLE, T_WITH, T_RULE, T_BIG, T_BITE, T_CARD = 3.0, 6.4, 9.6, 13.0, 17.6, 23.4, 27.4, 31.6, 36.8


def cap(name, m, hole=True, L=1.0, r=0.30, clip=True):
    """A pen cap standing on its open end, L tall; the hole is in the top."""
    h = 0.42 * r if hole else 0.0
    pr = [(h, L - 0.10), (h, L), (r * 0.72, L), (r * 0.84, L - 0.03), (r * 0.90, L - 0.12), (r, 0.04), (r, 0.0), (r * 0.84, 0.0), (r * 0.74, L - 0.12), (h, L - 0.10)]
    if not hole:
        pr = [(0.0, L)] + pr[2:-1] + [(0.0, L - 0.10)]
    q = [lathe("cp", pr, m, seg=48)]
    if clip:
        q.append(box("ck", (0, -r * 1.30, L * 0.58), (r * 0.34, r * 0.13, L * 0.86), m, 0.02))
        q.append(box("cj", (0, -r * 1.05, L * 0.95), (r * 0.34, r * 0.62, L * 0.10), m, 0.02))
        q.append(ball("ce", (0, -r * 1.22, L * 0.19), r * 0.13, m, 14))
    return join(name, q)


def wheel(M, cols):
    """A pinwheel facing us."""
    return join("wh", [prism("w%d" % k, [(0, 0), (0.10, 0.05), (0.40, 0.20), (0.44, 0.0)], 0.03, cols[k % 2], bevel=0.006, rot=(0, k * PI / 3, 0)) for k in range(6)] + [ball("wc", (0, -0.03, 0), 0.055, M["dark"], 16)])


def build(st):
    M = st.M
    O = {}
    blue, clear, inkm, tip = mat("blue", (0.16, 0.38, 0.84), 0.25), glass("clear", (0.92, 0.97, 1.0), 0.30), mat("inkb", (0.10, 0.20, 0.55), 0.3), mat("tip", (0.86, 0.68, 0.34), 0.25)
    cols = [mat("w0", (0.94, 0.34, 0.26)), mat("w1", (0.99, 0.80, 0.30))]
    # ---- the pen, bigger than you
    st.set("caneta", 5.8, 4.6, (0.86, 0.74, 0.54), (0.94, 0.62, 0.42))
    body = [cyl("b0", (0, 0, 1.15), 0.235, 1.75, clear, 6), cyl("b1", (0, 0, 1.12), 0.085, 1.85, inkm, 20), lathe("b2", [(0.0, 0.0), (0.03, 0.0), (0.075, 0.18), (0.16, 0.34), (0.0, 0.34)], tip, (0, 0, 0.0), 24)]
    c = cap("cap0", blue, True, 1.15, 0.30)
    c.location = (0, 0, 1.55)
    O["pen"] = join("pen", body + [c])
    O["you"] = Boneco(M, you=True, s=1.25)
    O["arw"] = prism("aw", [(-0.07, 0.42), (0.07, 0.42), (0.07, 0.16), (0.18, 0.16), (0.0, 0.0), (-0.18, 0.16), (-0.07, 0.16)], 0.08, mat("arw", (0.94, 0.26, 0.20), 0.3), bevel=0.02)
    O["dry"] = [blob("dr", (0, 0, 0), (0.06, 0.06, 0.09), inkm, 16) for _ in range(6)]
    # ---- looking through it
    st.set("olho", 5.8, 4.6, (0.86, 0.74, 0.54), (0.40, 0.62, 0.66))
    q = lathe("e0", [(0.50, 0.0), (0.50, 0.16), (0.54, 0.20), (1.16, 0.20), (1.26, 0.12), (1.30, -0.10), (1.34, -0.9), (1.22, -0.9), (1.18, 0.0), (0.50, 0.0)], blue, seg=80)
    e = join("end", [q, box("e1", (0, 1.50, -0.25), (0.42, 0.16, 1.1), blue, 0.04), box("e2", (0, 1.30, 0.13), (0.42, 0.55, 0.14), blue, 0.04)], (0, 0, 1.52))
    e.rotation_euler = (PI / 2, 0, 0)
    O["end"] = e
    O["you2"] = Boneco(M, you=True, s=1.87)
    # ---- a model of a windpipe: two clear tubes, two caps, two pinwheels
    st.set("tubo", 5.8, 4.6, (0.66, 0.62, 0.66), (0.30, 0.42, 0.60))
    O["cap"], O["wh"], O["air"], O["fan"] = [], [], [], []
    airm = mat("airb", (0.70, 0.90, 1.0), 0.2)
    for i, x in enumerate((-0.72, 0.72)):
        lathe("t0", [(0.46, 0.0), (0.46, 2.05), (0.42, 2.05), (0.42, 0.0)], glass("tube", (0.86, 0.96, 1.0), 0.09), (x, 0, 0.42), 56)
        for z in (0.42, 2.47):
            ring("tr", (x, 0, z), 0.445, 0.030, M["accent"])
        box("fb", (x, 0, 0.16), (1.02, 0.9, 0.28), M["dark"], 0.05)
        O["fan"].append(join("fan", [box("fa", (0, 0, 0), (0.66, 0.13, 0.02), M["white"], 0.005), box("fa", (0, 0, 0), (0.13, 0.66, 0.02), M["white"], 0.005)], (x, 0, 0.34)))
        O["cap"].append(cap("cap%d" % (i + 1), blue, i == 1, 0.95, 0.385, clip=False))
        O["wh"].append(wheel(M, cols))
        tube("ws", [(x, 0.10, 2.46), (x, 0.10, 3.02)], 0.022, M["dark"])
        O["air"].append([ball("ai", (0, 0, 0), 0.052, airm, 12) for _ in range(26)])
    # ---- the rule
    st.set("regra", 5.8, 4.6, (0.72, 0.56, 0.44), (0.50, 0.68, 0.56))
    O["row"] = [cap("rc%d" % i, mat("rc%d" % i, c), True, 0.92, 0.25) for i, c in enumerate(((0.16, 0.38, 0.84), (0.90, 0.24, 0.20), (0.18, 0.18, 0.22), (0.24, 0.64, 0.36)))]
    O["bigc"] = cap("bigc", mat("bigc", (0.98, 0.72, 0.18)), False, 1.35, 0.62)
    O["you3"] = Boneco(M, you=True, s=1.15)
    O["gau"] = join("gau", [box("g0", (0, 0, 0), (1.24, 0.05, 0.05), M["white"], 0.01), *[box("g1", (q * 0.62, 0, 0), (0.05, 0.06, 0.26), M["white"], 0.01) for q in (-1, 1)]])
    # ---- who bites it?
    st.set("morde", 5.8, 4.6, (0.86, 0.74, 0.54), (0.62, 0.46, 0.60))
    O["you4"] = Boneco(M, you=True, s=2.1)
    O["cap4"] = cap("cap4", blue, True, 0.50, 0.13)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "caneta":
        put(O["pen"], (0.52, 0, 0.03), (0, 0.04 * S(t * 1.3), 0.25 * S(t * 0.7)))
        O["you"].set((-0.58, -0.35, 0.03), 0.45, armR=(2.15 + 0.12 * S(t * 5), 0.0), armL=(0.3, 0.2), look=(0.25, 0.32), mouth="o", brow=1.0, t=t)
        put(O["arw"], (0.52, -0.05, 2.86 + 0.09 * abs(S(t * 4))), s=pop(t, 0.6, 0.3) * 1.1)
        for o in O["dry"]:
            put(o, s=0.0)
        return {"pts": {"h": (0.52, 0, 3.5)}}
    if w == "olho":
        a = t - T_HOLE
        no = t > T_NOT
        yaw = 0.42 * S((t - T_NOT) * 6.5) * (T_NOT < t < T_NOT + 2.0)
        O["end"].location.z = 1.62
        O["you2"].set((0.04 * S(t * 1.6), 0.55, 0.03), 0.0, look=(yaw if no else 0.12 * S(t * 2.2), 0.0), mouth="flat" if no else "o", eyes=1.0, gaze=(0.0, 0.0) if no else (0.6 * S(t * 2.2), 0.0), t=t, arrow=False, brow=-0.5 if no else 0.6)
        return {"pts": {}}
    if w == "tubo":
        a = t - T_TUBE
        for i, x in enumerate((-0.72, 0.72)):
            t0 = (T_NOHOLE, T_WITH)[i]
            f = min(1.0, max(0.0, (t - t0) / 0.45))
            zc = lerp(3.6, 1.02, f * f) + 0.05 * math.exp(-5 * max(0.0, t - t0 - 0.45)) * abs(S(16 * (t - t0))) * (f >= 1)
            put(O["cap"][i], (x, 0, zc), None, 1.0 if t >= t0 else 0.0)
            blocked = i == 0 and t > T_NOHOLE + 0.4
            slow = i == 1 and t > T_WITH + 0.4
            # the pinwheel: full speed, then stops (left) or goes on (right)
            wv = 9.0
            if i == 0 and t > t0 + 0.4:
                q = t - t0 - 0.4
                an = wv * (t0 + 0.4) + wv * (1 - math.exp(-2.6 * q)) / 2.6
            elif i == 1 and t > t0 + 0.4:
                an = wv * (t0 + 0.4) + 5.5 * (t - t0 - 0.4)
            else:
                an = wv * t
            put(O["wh"][i], (x, -0.06, 3.02), (0, an, 0), 1.0)
            O["fan"][i].rotation_euler = (0, 0, t * 23)
            for j, o in enumerate(O["air"][i]):
                u = (t * 0.62 + j / 26) % 1.0
                z = lerp(0.46, 2.95, u)
                rr, b = 0.27 * math.sqrt(((j * 7) % 26 + 0.5) / 26), j * 2.4 + t
                px, py = rr * C(b), rr * S(b)
                s = 1.0
                if blocked:
                    z = 0.46 + (0.50 * u if u < 0.8 else 0.40 - 0.4 * (u - 0.8) * 5)
                elif slow:
                    if z > 1.02:                                # squeeze through the hole in the cap
                        k = smooth((z - 1.02) / 0.75) * (1 - smooth((z - 2.05) / 0.4))
                        px, py = px * (1 - 0.62 * k), py * (1 - 0.62 * k)
                put(o, (x + px, py, z), s=s * min(1.0, 8 * u, 8 * (1 - u)))
        return {"pts": {"a": (-0.72, -0.6, 2.30), "b": (0.72, -0.6, 2.30), "g": (0, -0.6, 0.62)}, "l": 8 * smooth((t - T_WITH - 1.6) / 1.4)}
    if w == "regra":
        a = t - T_RULE
        b = t - T_BIG
        out = smooth(b / 0.5)
        for i, o in enumerate(O["row"]):
            put(o, (-1.05 + 0.70 * i - 3.4 * out, -0.1 + 0.12 * (i % 2), 0.03 + 0.12 * abs(S(t * 5 + i)) * (a > 0.4)), (0.30, 0, 0.15 * S(t * 2 + i)), 1.05 * pop(a, 0.1 + 0.13 * i, 0.3))
        put(O["bigc"], (0.52, 0.1, 0.03), (0.0, 0, 0.12 * S(t * 1.6)), pop(b, 0.35, 0.4))
        put(O["gau"], (0.52, -0.75, 1.62), None, pop(b, 1.0, 0.3))
        O["you3"].set((-0.72, -0.55, 0.03), 0.40, s=pop(b, 0.3, 0.35), armL=(0.3, 0.2), armR=(1.7, 0.0), look=(0.1, 0.12), mouth="smile", t=t)
        return {"pts": {"g": (0.52, -0.8, 1.98), "r": (0.0, -0.4, 1.60)}, "a": a, "b": b}
    if w == "morde":
        a = t - T_BITE
        out = smooth((a - 2.2) / 0.35)
        wag = min(1.0, max(0.0, (a - 2.8) / 0.4)) * S((a - 2.8) * 4.5)      # he shows the cap and keeps moving
        Y = O["you4"].set((0.10, 0.1, 0.03), 0.0, armR=(lerp(2.02, 1.15, out) + 0.16 * wag, lerp(-0.42, 0.25, out)), armL=(0.2, 0.15 + 0.10 * max(0.0, wag)), mouth="o" if a < 2.4 else "smile", look=(-0.10 * (a < 2.2), 0.07 * wag), gaze=(-0.8 * (1.1 < a < 2.4), 0.0), eyes=1.0 if a < 1.1 else 1.2 if a < 2.4 else 1.0, brow=float(1.1 < a < 2.6), t=t, hop=0.05 * S(PI * min(1, max(0, (a - 1.1) / 0.25))), arrow=False)
        m0 = Y.at((0.0, -0.215, 0.075))
        h = Y.hand(1, (0, 0, -0.40)).translation
        p = m0.lerp(V((h.x, h.y - 0.05, h.z)), out)
        # its closed end is in the mouth, its open end points at us
        put(O["cap4"], p + V((0, -0.46, -0.05)) * (1 - out), (lerp(-PI / 2 + 0.12, 0.0, out), 0, 0.0), 1.0)
        return {"pts": {"c": tuple(p + V((0.0, -0.5, 0.75)))}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "caneta":
        return ("O FURO DA TAMPA", None)
    if w == "olho":
        return ("PRA QUE SERVE?", None) if t < T_NOT else ("NÃO É PRA TINTA", None, RED, CREAM)
    if w == "tubo":
        if t < T_NOHOLE + 0.4:
            return ("O AR PASSANDO", "MODELO DA GARGANTA", CREAM, INK)
        if t < T_WITH + 0.4:
            return ("SEM FURO: AR PARADO", None, RED, CREAM, 56)
        n = round(row["l"])
        if n < 2:
            return ("O AR AINDA PASSA", None, TEAL, CREAM, 56)
        return (f"{n} LITROS DE AR/MINUTO", "O MÍNIMO QUE A REGRA PEDE" if n > 7 else None, TEAL, CREAM, 52)
    if w == "regra":
        return ("REGRA DESDE 1993", "NORMA ISO 11540", GOLD, INK, 56) if row["b"] < 0.4 else ("GRANDE DEMAIS PRA ENGOLIR", None, CREAM, INK, 48)
    return ("MORDER? MELHOR NÃO", None, GOLD, INK, 56) if row["a"] > 2.2 else ("FLAGRANTE!", None, RED, CREAM)


EP = dict(
    end=END, title=("POR QUE A TAMPA", "DA CANETA TEM FURO?"), counter=counter, fstop=3.2,
    shots=[(0, "caneta", (0.0, 0, 1.66), 6.0, -5, 17), (T_HOLE, "caneta", (0.05, 0, 1.80), 5.5, 4, 21), (T_HOLE, "olho", (0, 0, 1.62), 5.2, -4, 4, "cut"), (T_TUBE, "olho", (0, 0, 1.62), 4.6, 3, 4), (T_TUBE, "tubo", (0, 0, 1.98), 5.7, -4, 7, "cut"), (T_RULE, "tubo", (0, 0, 1.98), 5.4, 4, 7),
           (T_RULE, "regra", (0.0, 0, 0.95), 5.2, -5, 20, "cut"), (T_BIG, "regra", (0.0, 0, 0.95), 5.0, -1, 18), (T_BITE, "regra", (0.0, 0, 1.05), 4.8, 4, 14), (T_BITE, "morde", (0.05, 0, 1.55), 5.0, -4, 4, "cut"), (T_CARD - 0.1, "morde", (0.05, 0, 1.55), 4.8, 4, 4), (T_CARD + 1.2, "morde", (0.05, 0, 0.92), 7.6, 4, 4)],
    caps=[(0.0, "A TAMPA TEM UM FURINHO BEM AQUI"), (T_HOLE, "PRA TINTA NÃO SECAR?"), (T_NOT, "NÃO! É PRA VOCÊ RESPIRAR", RED, CREAM), (T_TUBE, "SE ALGUÉM ENGOLE A TAMPA…"), (T_NOHOLE, "SEM FURO, ELA TAPA A PASSAGEM", RED, CREAM), (T_WITH, "COM FURO, O AR CONTINUA", TEAL, CREAM), (T_WITH + 2.6, "DÁ TEMPO DE BUSCAR AJUDA", GOLD, INK), (T_RULE, "VIROU REGRA DE SEGURANÇA"), (T_BIG, "MAIS LARGA QUE 16 mm?"), (T_BIG + 1.8, "ENTÃO NEM PRECISA DE FURO", GOLD, INK), (T_BITE, "QUEM MORDE A TAMPA?"), (T_BITE + 2.4, "ALGUÉM AÍ DA SUA CASA?", GOLD, INK)],
    tags=[(T_TUBE + 0.5, T_NOHOLE, "g", "O AR SOBE", CREAM, INK, 0, 38), (T_NOHOLE + 0.7, T_RULE, "a", "SEM FURO", RED, CREAM, 0, 36), (T_WITH + 0.7, T_RULE, "b", "COM FURO", TEAL, CREAM, 0, 36), (T_BIG + 1.1, T_BITE, "g", "16 mm OU MAIS", CREAM, INK, 0, 38)],
    card=(T_CARD, [(RED, "NÃO É PRA TINTA", "o furo está ali por sua causa"), (TEAL, "ELE DEIXA O AR PASSAR", "se alguém engolir a tampa"), (GOLD, "É REGRA DESDE 1993", "pelo menos 8 litros de ar por minuto")], "PRÓXIMO: POR QUE A CHUVA TEM CHEIRO?"),
    cues=[(0.1, "puff.wav", 0.25), (0.6, "boing.wav", 0.35), (T_HOLE, "zip-up.wav", 0.35), (T_NOT, "clonk.wav", 0.5), (T_TUBE, "power-up.wav", 0.3), (T_NOHOLE, "slide-down.wav", 0.3), (T_NOHOLE + 0.45, "clonk_big.wav", 0.5), (T_NOHOLE + 1.0, "slide-down.wav", 0.35), (T_WITH, "slide-down.wav", 0.3), (T_WITH + 0.45, "clonk.wav", 0.45), (T_WITH + 0.9, "zip-up.wav", 0.35), (T_WITH + 2.6, "ding.wav", 0.45), *[(T_RULE + 0.1 + 0.13 * i, "clink.wav", 0.35) for i in range(4)], (T_BIG + 0.4, "clonk_big.wav", 0.4), (T_BIG + 1.8, "ding.wav", 0.4), (T_BITE, "puff.wav", 0.3), (T_BITE + 1.1, "squeak.wav", 0.5), (T_BITE + 2.4, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

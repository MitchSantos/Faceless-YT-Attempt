"""CuboLab EP127: "Pra que serve essa escova na escada rolante?" (keeps the foot off the gap). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_NO, T_GAP, T_DANG, T_TOUCH, T_RAIL, T_YEL, T_ASK, T_CARD = 3.8, 8.0, 11.4, 15.0, 19.6, 24.0, 28.2, 32.4, 36.8
RUN, RISE = 0.52, 0.34


def build(st):
    M = st.M
    O = {}
    met, dkm, yel, rub = mat("metl", (0.74, 0.76, 0.79), 0.35), mat("stp", (0.38, 0.39, 0.43), 0.45), mat("yel", (0.98, 0.78, 0.18), 0.5), mat("rub", (0.13, 0.13, 0.15), 0.6)
    br = mat("bris", (0.10, 0.10, 0.12), 0.8)
    glas = glass("gls", (0.62, 0.86, 0.90), 0.24)
    # ---- the whole escalator, seen from the side and the front
    st.set("escada", 5.8, 4.8, (0.80, 0.74, 0.66), (0.42, 0.60, 0.62))
    O["st"] = [merge("sp", [box("s0", (0, 0, -0.02), (RUN - 0.015, 1.02, 0.06), dkm, 0.008), box("s1", (0.0 + RUN / 2 - 0.03, 0, -0.19), (0.05, 1.02, 0.33), dkm, 0.008), *[box("s2", (-0.21 + 0.07 * k, 0, 0.014), (0.028, 1.0, 0.012), met, 0.002) for k in range(7)], box("s3", (-RUN / 2 + 0.03, 0, 0.017), (0.035, 1.0, 0.012), yel, 0.002)]) for _ in range(9)]
    an = math.atan2(RISE, RUN)
    for s in (-1, 1):
        q = [box("w0", (0, s * 0.60, 0.05), (5.2, 0.05, 0.60), met, 0.01), box("w1", (0, s * 0.60, 0.68), (5.2, 0.03, 0.72), glas, 0.01), tube("w2", [(-2.6, s * 0.60, 1.08), (2.6, s * 0.60, 1.08)], 0.062, rub)] if s > 0 else [box("w0", (0, -0.56, -0.40), (5.2, 0.05, 0.34), met, 0.01)]
        for o in q:
            o.matrix_basis = T((0, 0, 1.02)) @ R(-an, 4, "Y") @ o.matrix_basis
    b = box("w4", (0, 0.555, 0.18), (5.2, 0.05, 0.11), br, 0.004)
    b.matrix_basis = T((0, 0, 1.02)) @ R(-an, 4, "Y") @ b.matrix_basis
    O["you"], O["ot"] = Boneco(M, you=True, s=0.92), Boneco(M, shirt=1, skin=3, hair=2, s=0.92, long_hair=True)
    # ---- one step, very near: shoe, gap and brush
    st.set("perto", 5.8, 4.8, (0.66, 0.68, 0.72), (0.30, 0.42, 0.48))
    box("p0", (-0.72, 0, 0.55), (3.2, 2.4, 0.9), dkm, 0.03)
    for k in range(15):
        box("p1", (-2.16 + 0.20 * k, 0, 1.03), (0.10, 2.4, 0.08), met, 0.012)
    O["side"] = box("p2", (1.42, 0, 1.40), (0.80, 2.4, 2.7), met, 0.04)
    O["edge"] = box("p3", (0.84, 0, 1.032), (0.07, 2.4, 0.10), yel, 0.01)
    rr = random.Random(3)
    O["brush"] = merge("bru", [box("b0", (0.97, 0, 1.62), (0.14, 2.3, 0.20), rub, 0.02), *[tube("b1", bez([(0.92, -1.12 + 0.046 * k, 1.60 + 0.05 * (k % 3 - 1)), (0.72, -1.12 + 0.046 * k + rr.uniform(-0.01, 0.01), 1.585 + 0.05 * (k % 3 - 1)), (0.55 + rr.uniform(-0.03, 0.03), -1.12 + 0.046 * k + rr.uniform(-0.03, 0.03), 1.55 + 0.05 * (k % 3 - 1))], 5), 0.017, br, taper=[1, 1, 0.95, 0.9, 0.8, 0.6]) for k in range(50)]])
    sw, so = M["accent"], M["white"]
    O["shoe"] = join("sho", [box("h0", (0, 0.02, 0.06), (0.52, 1.18, 0.12), so, 0.05), blob("h1", (0, -0.30, 0.22), (0.25, 0.34, 0.20), sw, 28), box("h2", (0, 0.24, 0.32), (0.46, 0.62, 0.44), sw, 0.12), box("h3", (0, 0.24, 0.62), (0.40, 0.50, 0.22), M["white"], 0.09), *[tube("h4", bez([(-0.15, -0.10 - 0.13 * k, 0.43 - 0.055 * k), (0, -0.12 - 0.13 * k, 0.475 - 0.06 * k), (0.15, -0.10 - 0.13 * k, 0.43 - 0.055 * k)], 6), 0.022, M["white"]) for k in range(3)], box("h5", (0, 0.26, 1.25), (0.42, 0.46, 1.25), M["pants"][0], 0.10)])
    O["lace"] = tube("lc", [(0, 0, 0.05 * k) for k in range(17)], 0.024, M["white"])
    O["gapg"] = [ball("gg", (0, 0, 0), 0.030, mat("dust", (0.80, 0.66, 0.44), 0.9), 8) for _ in range(12)]
    O["arrow"] = merge("arw", [box("a0", (0.0, 0, 0), (0.52, 0.08, 0.13), M["accent"], 0.02), prism("a1", [(-0.26, 0.20), (-0.56, 0), (-0.26, -0.20)], 0.08, M["accent"], (0, 0, 0), 0.01)])
    O["bad"] = [box("n0", (0, 0, 0), (0.12, 0.08, 0.86), mat("nor", (0.92, 0.22, 0.20), 0.4), 0.02) for _ in range(2)]
    O["bad"][0].rotation_euler, O["bad"][1].rotation_euler = (0, PI / 4, 0), (0, -PI / 4, 0)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "escada":
        g, y = t - T_RAIL, t - T_ASK
        sp = 0.42
        for i, o in enumerate(O["st"]):
            u = ((i + t * sp / RUN) % 9) - 4.0
            x = u * RUN
            put(o, (x, 0, 1.02 + x * RISE / RUN), None, 1.0)
        i0 = 4.0 - ((t * sp / RUN) % 1.0)

        def ride(k):                                              # the middle of a step that stays near place k, and the step after it
            u = ((round(k - t * sp / RUN) + t * sp / RUN + 4.0) % 9) - 4.0
            return u * RUN
        f = (t * sp / RUN) % 1.0                                  # everybody rides, the camera rides along: the people stay, the steps slide up under them by one step at a time
        x = -0.40 + (f - 0.5) * RUN
        x2 = x + 2 * RUN
        cl = t < T_GUESS + 0.4
        if g < 0:
            rub = 0.10 * S(t * 9)
            O["you"].set((x, 0.24, 1.06 + x * RISE / RUN), 0.55, legs=(0.0, 0.55 + 0.25 * S(t * 9)), armL=(0.3, 0.3), armR=(0.3, 0.3), look=(-0.2, -0.45), lean=0.06, mouth="smile", t=t, arrow=True)
            O["ot"].set((x2, 0.06, 1.06 + x2 * RISE / RUN), 0.35 if t < 2.0 else -0.7, armL=(0.1, 0.1), armR=(0.1, 0.1), look=(-0.2, -0.1), mouth="flat" if t < 2 else "o", t=t)
        elif y < 0:
            k = smooth(g / 0.9)
            O["you"].set((x, lerp(0.30, -0.06, k), 1.06 + x * RISE / RUN), 0.75, armL=(0.15, 0.1), armR=(0.15, 0.1), look=(0.1, 0.05), mouth="smile", eyes=1.0, t=t)
            O["ot"].set((x2, -0.06, 1.06 + x2 * RISE / RUN), 0.85, armL=(0.1, 0.1), armR=(0.1, 0.1), mouth="smile", t=t)
        else:
            O["you"].set((x, -0.02, 1.06 + x * RISE / RUN), 0.15, armL=(0.4, 0.5), armR=(2.5, 0.25 + 0.2 * S(t * 8)), look=(0, 0.05), mouth="laugh", t=t)
            O["ot"].set((x2, -0.02, 1.06 + x2 * RISE / RUN), 0.25, armL=(0.1, 0.1), armR=(1.6, -0.2), look=(0.3, -0.1), mouth="smile", t=t)
        return {"pts": {"b": (0.55, 0.45, 1.55), "y": (-0.9, -0.6, 0.62)}, "g": t - T_GUESS, "r": g, "y": y}
    if w == "perto":
        n, a, d, c = t - T_NO, t - T_GAP, t - T_DANG, t - T_TOUCH
        near = lerp(-0.30, 0.18, smooth(n / 0.8))
        if a > 0:
            near = lerp(0.18, -0.55, smooth(a / 0.8))
        slide = smooth((d - 0.3) / 1.6)
        if d > 0:
            near = lerp(-0.55, 0.44, slide)
        if c > 0:
            near = lerp(0.44, -0.02 - 0.05 * S(c * 2), smooth((c - 1.5) / 0.35))
        shake = 0.02 * S(t * 30) if (d > 2.0 and c < 0) or (0.2 < c < 1.5) else 0.0
        rubb = 0.10 * S(t * 11) if 0 < n and a < 0 else 0.0
        put(O["shoe"], (near + shake, -0.10 + rubb, 1.07), (0, 0.0, 0), 1.0)
        with_brush = d < 0 or c > 0
        drop = 0.0 if a < 0.6 or c > 0 else smooth((a - 0.6) / 0.5)      # we take the brush away to see what is behind it
        back = smooth((c + 0.0) / 0.4) if c > 0 else 0.0
        put(O["brush"], (0.0, 0, (1.9 * drop) if c <= 0 else 1.9 * (1 - back)), None, 1.0)
        show(O["brush"], drop < 0.98 or c > 0)
        L0 = V((near + 0.05 + shake, -0.42, 1.36))
        k = smooth((d - 1.9) / 1.0) if d > 0 else 0.0
        if c > 0:
            k = 1 - smooth((c - 1.4) / 0.4)
        end = V((near + 0.12, -0.82, 1.09)).lerp(V((0.945, -0.62, 0.74)), k)
        mid = V((near + 0.20, -0.78, 1.42)).lerp(V((0.80, -0.62, 1.34)), k)
        retube(O["lace"], bez([L0, mid, end], 16))
        put(O["arrow"], (0.94, -1.05, 1.95 + 0.05 * S(t * 6)), (0, -PI / 2, 0), pop(a, 1.2, 0.3) if d < 1.9 else 0.0)
        for i, o in enumerate(O["gapg"]):
            u = (t * 1.1 + i / 12) % 1
            put(o, (lerp(0.55, 0.94, min(1, u * 1.6)), -0.95 + 0.14 * i, 1.12 - 0.7 * max(0.0, u - 0.6)), None, 1.0 if 1.4 < a and d < 1.9 and u < 0.95 else 0.0)
        ks = pop(n, 0.7, 0.3) if a < 0.2 else 0.0
        for i, o in enumerate(O["bad"]):
            o.location = (-0.42, -1.05 - 0.03 * i, 2.30)
            o.scale = (max(ks, 1e-4),) * 3
            show(o, ks > 0.01)
        return {"pts": {"g": (0.94, -1.1, 2.42), "s": (near, -0.9, 1.0), "b": (0.80, -1.0, 1.98)}, "n": n, "a": a, "d": d, "c": c}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "escada":
        if row["y"] > 0:
            return ("CONFESSA AÍ!", None, GOLD, INK)
        if row["r"] > 0:
            return ("PISA NO MEIO", "LONGE DA LINHA AMARELA", TEAL, CREAM)
        return ("PRA LIMPAR O SAPATO?", None, CREAM, INK, 52)
    if row["a"] < 0:
        return ("NÃO É ENGRAXATE", None, RED, CREAM, 58)
    if row["d"] < 0:
        return ("TEM UM VÃO AQUI", None, GOLD, INK, 58)
    return ("O VÃO PUXA", None, RED, CREAM) if row["c"] < 0 else ("CÓCEGA QUE AVISA", None, TEAL, CREAM, 56)


EP = dict(
    end=END, title=("PRA QUE SERVE ESSA ESCOVA", "NA ESCADA ROLANTE?"), counter=counter, fstop=3.4,
    shots=[(0, "escada", (0.10, 0, 1.55), 4.6, -16, 13), (T_NO, "escada", (0.0, 0, 1.50), 4.0, -20, 14), (T_NO, "perto", (0.15, 0, 1.62), 4.0, -10, 13, "cut"), (T_GAP, "perto", (0.18, 0, 1.55), 3.8, -4, 12), (T_DANG, "perto", (0.25, 0, 1.50), 3.7, -6, 14), (T_RAIL, "perto", (0.20, 0, 1.55), 3.9, -12, 13),
           (T_RAIL, "escada", (0.05, 0, 1.55), 4.7, -20, 13, "cut"), (T_ASK, "escada", (0.05, 0, 1.55), 4.3, -14, 12), (T_CARD - 0.1, "escada", (0.05, 0, 1.60), 4.2, -14, 11), (T_CARD + 1.2, "escada", (0, 0, 0.90), 7.6, -8, 9)],
    caps=[(0.0, "ESSA ESCOVINHA AQUI DO LADO"), (2.0, "TODO MUNDO LIMPA O SAPATO NELA", GOLD, INK), (T_GUESS + 1.2, "SÓ QUE ELA NÃO É PRA ISSO"), (T_NO, "NÃO TEM GRAXA, NÃO TEM NADA"), (T_NO + 1.8, "TIRA A ESCOVA PRA VER", GOLD, INK), (T_GAP + 0.8, "O DEGRAU ANDA, A PAREDE NÃO"), (T_DANG, "SE O PÉ ENCOSTA NA PAREDE"), (T_DANG + 2.0, "CADARÇO E SAPATO PODEM ENTRAR", RED, CREAM), (T_TOUCH, "A ESCOVA ENCOSTA ANTES"), (T_TOUCH + 1.6, "E VOCÊ AFASTA O PÉ SEM PENSAR", GOLD, INK), (T_RAIL, "ELA NÃO LIMPA. ELA AVISA"), (T_RAIL + 2.0, "“CHEGA MAIS PRO MEIO!”", GOLD, INK), (T_YEL, "A LINHA AMARELA DIZ O MESMO"), (T_YEL + 2.0, "E CADARÇO SEMPRE AMARRADO", RED, CREAM), (T_ASK, "VOCÊ JÁ LIMPOU O SAPATO NELA?"), (T_ASK + 2.0, "PODE CONFESSAR NOS COMENTÁRIOS")],
    tags=[(0.5, T_GUESS + 1.0, "b", "ESCOVA", RED, CREAM, 0, 34), (T_GAP + 1.4, T_DANG + 1.8, "g", "O VÃO", RED, CREAM, 0, 36), (T_TOUCH + 0.5, T_RAIL, "b", "OPA!", GOLD, INK, 0, 38)],
    card=(T_CARD, [(RED, "TEM UM VÃO AO LADO", "o degrau anda, a parede não"), (GOLD, "A ESCOVA TE CUTUCA", "e você afasta o pé"), (TEAL, "É SEGURANÇA", "não é pra limpar o sapato")], "PRÓXIMO: POR QUE O INSETO RODA NA LÂMPADA?"),
    cues=[(0.1, "slide-down.wav", 0.2), *[(0.5 + 0.7 * i, "squeak.wav", 0.16) for i in range(5)], (T_GUESS + 1.2, "clonk.wav", 0.35), (T_NO, "squeak.wav", 0.25), (T_NO + 0.7, "clonk_big.wav", 0.35), (T_NO + 1.8, "ding.wav", 0.35), (T_GAP + 0.6, "zip-up.wav", 0.35), (T_GAP + 1.2, "boing.wav", 0.3), (T_DANG + 0.3, "slide-down.wav", 0.3), (T_DANG + 2.0, "clonk_big.wav", 0.4), (T_TOUCH, "clink.wav", 0.35), (T_TOUCH + 0.4, "squeak.wav", 0.35), (T_TOUCH + 1.6, "boing.wav", 0.4), (T_RAIL, "ding.wav", 0.35), (T_YEL, "clink.wav", 0.35), (T_YEL + 2.0, "zip-up.wav", 0.3), (T_ASK, "boing.wav", 0.35), (T_ASK + 2.0, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

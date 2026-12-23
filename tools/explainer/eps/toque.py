"""CuboLab EP72: "Como o celular sente seu dedo?" The phone is a made-up one. Facts and sources: docs/explainer/SLATE3.md."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401
from enruga import finger, wr  # noqa: E402

END = 41.5
T_FORCE, T_GRID, T_TWO, T_GLOVE, T_END, T_CARD = 5.4, 11.2, 21.0, 26.4, 32.0, 36.4
TILT = 0.42                                                     # the phone lies on a stand, tilted towards us
PW, PH = 2.05, 3.30                                             # the glass
GX, GY = 5, 8


def build(st):
    M = st.M
    O = {}
    skin, nail = mat("fskin", (0.86, 0.60, 0.44)), mat("fnail", (0.95, 0.78, 0.70), 0.3)
    wool = mat("wool", (0.72, 0.24, 0.24), 0.95)
    tip = mat("ctip", (0.72, 0.74, 0.78), 0.3)
    st.set("cel", 5.8, 5.0, (0.86, 0.74, 0.58), (0.20, 0.42, 0.47))
    # the stand and the phone: everything of the phone lives in its own flat space, x right, y up the screen, z out of it
    P = O["ph"] = empty("ph", (0, 0.1, 0.92))
    P.rotation_euler = (TILT, 0, 0)

    def on(o):
        o.parent = P
        return o
    prism("stand", [(-1.15, 0), (1.15, 0), (1.0, 1.25), (-1.0, 1.25)], 0.30, M["shelf"], (0, 1.05, 0.03), 0.04)
    on(box("bod", (0, 0, -0.13), (PW + 0.20, PH + 0.20, 0.22), M["dark"], 0.10))
    O["scr"] = on(box("scr", (0, 0, 0.0), (PW, PH, 0.05), tint("scrc", 0.75, False), 0.06))
    icons = [(0.93, 0.36, 0.30), (0.95, 0.68, 0.18), (0.30, 0.58, 0.86), (0.40, 0.66, 0.32), (0.66, 0.44, 0.78), (0.20, 0.72, 0.68), (0.95, 0.95, 0.92), (0.93, 0.56, 0.62), (0.45, 0.50, 0.56)]
    O["ic"] = [(on(box("ic", (0, 0, 0), (0.42, 0.42, 0.05), mat(f"ic{i}", c, emit=c, strength=0.35, clay=0), 0.06)), V(((i % 3 - 1) * 0.62, 1.05 - 0.62 * (i // 3), 0.045))) for i, c in enumerate(icons)]
    O["rip"] = [on(ring("rip", (0, 0, 0), 0.30, 0.025, mat("ripm", (0.85, 1.0, 1.0), emit=(0.55, 0.95, 0.95), strength=1.6, clay=0))) for _ in range(3)]
    # the lifted glass and the grid under it
    O["gls"] = on(box("gls", (0, 0, 0), (PW, PH, 0.045), glass("gl", (0.75, 0.90, 0.95), 0.16), 0.05))
    O["lx"] = [on(box("lx", (0, 0, 0), (0.026, PH - 0.10, 0.02), tint(f"lx{i}", 1.4, False), 0.0)) for i in range(GX)]
    O["ly"] = [on(box("ly", (0, 0, 0), (PW - 0.08, 0.026, 0.02), tint(f"ly{i}", 1.4, False), 0.0)) for i in range(GY)]
    ch = mat("chg", (1.0, 0.86, 0.35), emit=(1.0, 0.78, 0.20), strength=1.5, clay=0)
    O["chg"] = [on(ball("chg", (0, 0, 0), 0.052, ch, 14)) for _ in range(GX * GY)]
    O["fly"] = [ball("fly", (0, 0, 0), 0.052, ch, 14) for _ in range(12)]
    # hands: a bare one, a second bare one, a woollen one, a woollen one with a conducting tip
    O["f1"] = finger(M, skin, nail, M["accent"])
    O["f2"] = finger(M, skin, nail, M["accent"])
    O["gv"] = finger(M, wool, wool, mat("wool2", (0.90, 0.84, 0.72), 0.95))
    for k in ("f1", "f2", "gv"):
        wr(O[k], 0.0)
    O["cap"] = lathe("cap", [(0.001, -0.02), (0.14, 0.0), (0.27, 0.06), (0.37, 0.16), (0.435, 0.30), (0.455, 0.45), (0.44, 0.46), (0.001, 0.46)], tip, seg=40)
    O["cap"].parent = O["gv"]
    iron = mat("iron", (0.30, 0.32, 0.36), 0.3)
    O["iron"] = join("iron", [lathe("iw", [(0, 0), (0.44, 0), (0.47, 0.05), (0.36, 0.62), (0.16, 0.70), (0.16, 0.80), (0, 0.80)], iron, seg=40), tube("ih", [(0.17 * math.cos(a), 0, 0.90 + 0.17 * math.sin(a)) for a in [2 * PI * k / 28 for k in range(28)]], 0.045, iron, closed=True), text("20 KG", (0, -0.425, 0.30), 0.17, M["white"])])
    O["pic"] = on(box("pic", (0, 0, 0), (0.50, 0.50, 0.05), mat("picm", (0.95, 0.68, 0.18), emit=(0.95, 0.60, 0.12), strength=0.35, clay=0), 0.05))
    O["pf"] = [on(o) for o in (box("pe", (0, 0, 0), (0.07, 0.12, 0.03), M["eye"], 0.01), box("pe", (0, 0, 0), (0.07, 0.12, 0.03), M["eye"], 0.01), box("pm", (0, 0, 0), (0.24, 0.05, 0.03), M["eye"], 0.01))]
    O["you"] = Boneco(M, you=True, s=1.0)
    return O


def tap(t, *ts, d=0.55):
    """0 = up, 1 = on the glass, for touches at the times ts."""
    k = 0.0
    for q in ts:
        k = max(k, smooth((t - q + 0.22) / 0.22) * (1 - smooth((t - q - d) / 0.25)))
    return k


def pose(st, O, t):
    S, C = math.sin, math.cos
    P = T(V((0, 0.1, 0.92))) @ R(TILT, 4, "X")

    def at(x, y, z=0.0):
        return P @ V((x, y, z))

    def hand(o, x, y, k, on=True, tw=0.0, gap=0.0, up=0.85, mir=False, s=0.80):
        """The fingertip over the point (x, y) of the glass; k = 1 touches it."""
        p = at(x, y, 0.03 + gap)
        o.matrix_basis = T(V((p.x + 0.35 * (1 - k), p.y - 0.12 * (1 - k) - 0.02, p.z + up * (1 - k)))) @ R(-0.10, 4, "X") @ R(tw, 4, "Z") @ cena.Matrix.Diagonal((-s if mir else s, s, s, 1)) if on else T(V((0, 0, -60)))
    grid = T_GRID + 0.4 < t < T_TWO or T_GLOVE <= t < T_END
    lift = smooth((t - T_GRID - 0.5) / 0.9) * (1 - smooth((t - T_TWO + 0.7) / 0.6)) if t < T_TWO else (1.0 if T_GLOVE <= t < T_END else 0.0)
    G = 0.62 * lift                                             # how far the glass floats above the grid
    lit, touch, hits, ripple = 0.0, 0.0, [], None
    f1, f2, gv, cap = (0, 0, 0, False), (0, 0, 0, False), (0, 0, 0, False), 0.0
    if t < T_FORCE:
        k = tap(t, 0.45, 1.15, d=0.22) if t < 2.0 else 0.0
        gv = (0.1, -0.25, k, t < 2.05)
        k2 = tap(t, 2.75, d=0.9)
        f1 = (0.1, -0.25, k2, t >= 2.05)
        lit = smooth((t - 2.8) / 0.25)
        ripple = (0.1, -0.25, t - 2.8)
        hits = [k > 0.95 and "no"]
    elif t < T_GRID:
        a = t - T_FORCE
        f1 = (0.45, -0.75, tap(a, 3.9, d=1.3), a > 3.0)
        lit = smooth((a - 3.95) / 0.2)
        ripple = (0.45, -0.75, a - 3.95)
    elif t < T_TWO:
        a = t - T_GRID
        k = tap(a, 4.9, d=3.6)
        f1 = (0.0, -0.205, k, a > 1.6)
        touch = smooth((a - 4.9) / 0.35) * (1 - smooth((a - 8.6) / 0.4))
        hits = [(2, 3)]
        lit = 1.0 if a < 0.4 or a > 9.3 else 0.0
    elif t < T_GLOVE:
        a = t - T_TWO
        z = 0.5 - 0.5 * C(2.1 * max(0, a - 1.0))
        d = lerp(0.42, 0.80, z)
        k = smooth((a - 0.2) / 0.5) * (1 - smooth((a - 4.9) / 0.3))
        f1, f2 = (d, d * 0.9 - 0.35, k, True), (-d, -d * 0.9 - 0.35, k, True)
        lit = 1.0
    elif t < T_END:
        a = t - T_GLOVE
        k = tap(a, 0.8, 1.6, d=0.35) if a < 2.8 else tap(a, 3.6, d=1.5)
        gv = (0.0, -0.205, k, True)
        cap = pop(a, 2.7, 0.35)
        touch = smooth((a - 3.6) / 0.3) * (1 - smooth((a - 5.1) / 0.3))
        hits = [(2, 3)]
    else:
        lit = 1.0
        ripple = (-0.58, -1.22, (t - T_END - 0.6) % 1.2 if t > T_END + 0.6 else -1)
    ps = 0.50 if T_TWO <= t < T_GLOVE else 0.80
    hand(O["f1"], *f1, tw=-0.10, gap=G, mir=False, s=ps)
    hand(O["f2"], *f2, tw=0.10, gap=G, mir=True, s=ps)
    hand(O["gv"], *gv, tw=-0.10, gap=G)
    put(O["cap"], (0, 0, 0), s=cap)
    # the iron weight: it lands, nothing happens
    a = t - T_FORCE
    zi = 2.6 * (1 - min(1.0, max(0.0, (a - 0.4) / 0.45)) ** 2)
    ip = at(0.0, -0.35, 0.03)
    gone = smooth((a - 2.7) / 0.35)
    show(O["iron"], 0 <= a < 3.1)
    O["iron"].matrix_basis = T(V((ip.x + 2.6 * gone, ip.y, ip.z + zi + 1.2 * gone))) @ R(TILT * (1 if zi < 0.05 else 0.4), 4, "X")
    # the screen
    O["scr"].color = (*[lerp(c0, c1, lit) for c0, c1 in zip((0.03, 0.035, 0.045), (0.20, 0.34, 0.50))], 1)
    two = T_TWO <= t < T_GLOVE
    for i, (o, p) in enumerate(O["ic"]):
        put(o, p, s=lit * (1 if t < T_TWO or t >= T_END else 0.0) * (1 + (0.04 if t < T_END else 0.0) * S(t * 3 + i) + (0.16 * max(0.0, S(5.236 * (t - T_END - 0.6) - 0.45 * (i % 3) - 0.45 * (2 - i // 3))) if t > T_END + 0.6 else 0.0)) * (0.0 if grid and lift > 0.02 else 1.0))
    if two:
        a = t - T_TWO
        z = 0.5 - 0.5 * C(2.1 * max(0, a - 1.0))
        k = lerp(1.1, 2.7, z)
        put(O["pic"], (0, -0.35, 0.045), (0, 0, 0), k)
        for o, (x, y) in zip(O["pf"], ((-0.11, 0.07), (0.11, 0.07), (0, -0.10))):
            put(o, (x * k, -0.35 + y * k, 0.045 + 0.030 * k), s=k)
    else:
        put(O["pic"], (0, 0, -9), s=0)
        for o in O["pf"]:
            put(o, (0, 0, -9), s=0)
    for i, o in enumerate(O["rip"]):
        u = (ripple[2] - 0.18 * i) / 0.8 if ripple else -1
        put(o, (ripple[0], ripple[1], 0.06) if ripple else (0, 0, -9), s=(0.6 + (2.6 if t < T_END else 0.75) * u, 0.6 + (2.6 if t < T_END else 0.75) * u, 1) if 0 < u < 1 else 0.0)
    # glass, grid, charges
    show(O["gls"], lift > 0.02)
    O["gls"].location = (0, 0, 0.04 + G)
    vis = min(1.0, lift * 1.4)
    xs = [(i - (GX - 1) / 2) * 0.42 for i in range(GX)]
    ys = [(j - (GY - 1) / 2) * 0.41 for j in range(GY)]
    hx, hy = hits[0] if hits and isinstance(hits[0], tuple) else (-1, -1)
    base, hot = (0.10, 0.42, 0.55), (1.0, 0.70, 0.15)
    for i, o in enumerate(O["lx"]):
        k = touch if i == hx else 0.0
        put(o, (xs[i], 0, 0.045), s=(1 + 1.2 * k, 1, 1) if vis > 0.3 else 0.0)
        o.color = (*[lerp(b, h, k) for b, h in zip(base, hot)], 1)
    for j, o in enumerate(O["ly"]):
        k = touch if j == hy else 0.0
        put(o, (0, ys[j], 0.048), s=(1, 1 + 1.2 * k, 1) if vis > 0.3 else 0.0)
        o.color = (*[lerp(b, h, k) for b, h in zip(base, hot)], 1)
    for n, o in enumerate(O["chg"]):
        i, j = n % GX, n // GX
        near = touch * max(0.0, 1 - math.hypot(i - hx, j - hy) / 1.3)
        put(o, (xs[i], ys[j], 0.09 + 0.02 * S(t * 4 + n)), s=vis * (1 - near) * (1 + 0.15 * S(t * 5 + 2 * n)))
    tipf = at(0.0, -0.205, 0.04 + G)
    src = at(0.0, -0.205, 0.10)
    for i, o in enumerate(O["fly"]):                            # charge going up into the fingertip
        u = (t * 1.5 + i / 12) % 1.0
        q = src.lerp(tipf, u) + V((0.20 * (1 - u) * C(i * 2.4), -0.05, 0.16 * (1 - u) * S(i * 2.4)))
        put(o, q, s=touch * min(1, 5 * u, 5 * (1 - u)) * 1.1)
    end = t >= T_END
    O["you"].set((-1.42 if not end else -1.28, -1.62, 0.03), 0.55 if not end else 1.65, armL=((1.25 - 0.45 * C(5.236 * (t - T_END - 0.6))) if end else 0.2, 0.1), armR=(0.3 if end else 0.4 if t < T_FORCE or not two else 1.8, 0.15), look=(0.15, 0.10), mouth="o" if (T_FORCE + 0.8 < t < T_FORCE + 2.7) or 0.3 < t < 2.0 else "smile", brow=0.8, t=t)
    return {"pts": {"g": tuple(at(-0.95, 1.2, 0.04 + G) + V((0, 0, 0.15))), "r": tuple(at(0.98, 0.9, 0.05) + V((0.0, 0, -0.10))), "c": tuple(tipf + V((0.62, -0.3, -0.05)))}, "lit": lit, "touch": touch}


def counter(t, row):
    if t < T_FORCE:
        return ("LUVA: NADA", None, RED, CREAM) if t < 2.1 else ("DEDO: LIGOU!", None, TEAL, CREAM) if row["lit"] > 0.5 else ("AGORA O DEDO…", None)
    if t < T_GRID:
        return ("20 KG: NADA", None, RED, CREAM) if t < T_FORCE + 3.0 else ("ENCOSTOU DE LEVE: LIGOU", None, TEAL, CREAM) if row["lit"] > 0.5 else ("E BEM DE LEVE?", None)
    if t < T_TWO:
        return ("LINHA 4 · COLUNA 3", "O PONTO EXATO", GOLD, INK) if row["touch"] > 0.5 else ("UMA GRADE INVISÍVEL", None)
    if t < T_GLOVE:
        return ("2 DEDOS = 2 PONTOS", None, TEAL, CREAM)
    if t < T_END:
        return ("A CARGA PASSOU", None, TEAL, CREAM) if row["touch"] > 0.5 else ("A LÃ BLOQUEIA", None, RED, CREAM) if t < T_GLOVE + 2.7 else ("PONTA CONDUTORA", None, GOLD, INK)
    return ("SEU CORPO FAZ PARTE", None, TEAL, CREAM)


EP = dict(
    end=END, title=("COMO O CELULAR", "SENTE SEU DEDO?"), counter=counter, fstop=3.2,
    shots=[(0, "cel", (0, 0, 1.55), 7.0, -6, 24), (T_FORCE, "cel", (0, 0, 1.55), 6.6, 2, 24), (T_FORCE, "cel", (0, 0, 1.55), 6.9, 8, 22, "cut"), (T_GRID, "cel", (0, 0, 1.55), 6.6, -2, 24),
           (T_GRID + 1.4, "cel", (0, 0, 1.50), 6.6, -14, 14), (T_GRID + 4.6, "cel", (0, 0, 1.50), 6.0, -10, 15), (T_GRID + 6.2, "cel", (0, -0.2, 1.35), 5.0, -6, 18), (T_TWO - 0.8, "cel", (0, -0.2, 1.35), 5.0, 2, 20),
           (T_TWO, "cel", (0, 0, 1.55), 7.0, 0, 24, "cut"), (T_GLOVE, "cel", (0, 0, 1.55), 6.7, 5, 24), (T_GLOVE, "cel", (0, 0, 1.50), 6.0, -10, 15, "cut"), (T_END, "cel", (0, 0, 1.45), 5.6, 4, 17),
           (T_END, "cel", (0, 0, 1.45), 6.4, -6, 22, "cut"), (T_CARD - 0.1, "cel", (0, 0, 1.45), 6.2, 0, 22), (T_CARD + 1.2, "cel", (0, 0, 0.45), 9.0, 0, 20)],
    caps=[(0.0, "LUVA DE LÃ? NADA"), (2.2, "DEDO? NA HORA", GOLD, INK), (T_FORCE, "ENTÃO É A FORÇA?"), (T_FORCE + 0.9, "20 KG EM CIMA… E NADA", RED, CREAM), (T_FORCE + 3.4, "NÃO É FORÇA, É ELETRICIDADE", GOLD, INK), (T_GRID, "EMBAIXO DO VIDRO…"), (T_GRID + 1.6, "…UMA GRADE TRANSPARENTE"), (T_GRID + 3.0, "COM UM TIQUINHO DE CARGA", GOLD, INK), (T_GRID + 4.9, "SEU DEDO CONDUZ E PUXA UM POUCO", TEAL, CREAM), (T_GRID + 7.2, "ONDE FALTOU CARGA, VOCÊ TOCOU", GOLD, INK),
          (T_TWO, "DOIS DEDOS?"), (T_TWO + 1.4, "FALTA EM DOIS LUGARES: É O ZOOM", TEAL, CREAM), (T_GLOVE, "A LUVA COMUM NÃO CONDUZ"), (T_GLOVE + 2.7, "COM UMA PONTA QUE CONDUZ…"), (T_GLOVE + 3.8, "…FUNCIONA!", TEAL, CREAM), (T_END, "JÁ TENTOU COM O NARIZ?", GOLD, INK)],
    tags=[(T_GRID + 1.4, T_TWO - 0.8, "g", "VIDRO", CREAM, INK, 0, 34), (T_GRID + 1.8, T_TWO - 0.8, "r", "GRADE", TEAL, CREAM, 0, 34)],
    card=(T_CARD, [(TEAL, "UMA GRADE COM CARGA", "transparente, embaixo do vidro"), (GOLD, "O DEDO PUXA UM POUCO", "linha + coluna = o ponto do toque"), (RED, "FORÇA NÃO CONTA", "por isso peso e luva comum não ligam")], "PRÓXIMO: POR QUE A CEBOLA FAZ CHORAR?"),
    cues=[(0.45, "clonk.wav", 0.35), (1.15, "clonk.wav", 0.35), (2.78, "ding.wav", 0.6), (2.85, "power-up.wav", 0.3), (T_FORCE + 0.85, "clonk_big.wav", 0.65), (T_FORCE + 2.7, "zip-up.wav", 0.3), (T_FORCE + 3.95, "ding.wav", 0.6), (T_GRID + 0.5, "zip-up.wav", 0.45), (T_GRID + 1.6, "sparkle.wav", 0.35), (T_GRID + 4.9, "clink.wav", 0.45), (T_GRID + 5.1, "sparkle.wav", 0.4), (T_GRID + 7.2, "ding.wav", 0.5),
          (T_TWO + 0.6, "clink.wav", 0.4), (T_TWO + 1.2, "zip-up.wav", 0.35), (T_TWO + 2.7, "slide-down.wav", 0.35), (T_TWO + 4.2, "zip-up.wav", 0.3), (T_GLOVE + 0.8, "clonk.wav", 0.35), (T_GLOVE + 1.6, "clonk.wav", 0.35), (T_GLOVE + 2.7, "boing.wav", 0.4), (T_GLOVE + 3.6, "ding.wav", 0.6), (T_END, "puff.wav", 0.3), (T_END + 0.5, "boing.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

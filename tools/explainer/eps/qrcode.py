"""CuboLab EP67: "E se rasgar o QR code?" The pattern is invented and cannot be scanned. Facts and sources: docs/explainer/SLATE3.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, V, Boneco, ball, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, mesh, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 41.0
T_DMG, T_HOW, T_EYES, T_LOGO, T_CARD = 4.8, 14.6, 24.0, 30.6, 35.8
N = 25                                                          # modules on a side (an invented picture, not a real code)
U = 0.142
X0, Z0 = -U * (N - 1) / 2, 0.62
TEAR = [(0.0, 0.0), (T_DMG + 0.6, 0.07), (T_DMG + 2.3, 0.15), (T_DMG + 4.0, 0.25), (T_DMG + 5.7, 0.30), (T_DMG + 7.6, 0.36)]


def eye_zone(i, j):
    return (i < 8 and j < 8) or (i > N - 9 and j > N - 9 and False) or (i < 8 and j > N - 9) or (i > N - 9 and j > N - 9)


def build(st):
    M = st.M
    O = {}
    r = random.Random(67)
    dark, dark2 = mat("qd", (0.05, 0.05, 0.06), 0.6), mat("qteal", (0.03, 0.42, 0.40), 0.6)
    paper = mat("paper", (0.95, 0.93, 0.88), 0.7)
    st.set("qr", 5.8, 4.4, (0.86, 0.74, 0.58), (0.20, 0.42, 0.47))
    cx, cz = 0.0, Z0 + U * (N - 1) / 2
    box("board", (0, 0.16, cz), (U * N + 0.46, 0.16, U * N + 0.46), M["shelf"], 0.05)
    base = box("mod", (0, 0, 0), (U * 1.0, 0.10, U * 1.0), dark, 0.006)
    put(base, (0, 0, -60))
    pb = box("pap", (0, 0, 0), (U * 1.0, 0.06, U * 1.0), paper, 0.0)
    put(pb, (0, 0, -60))
    # every module: a paper tile and, sometimes, a dark one on it. The torn part is a growing patch near the middle right
    O["mods"] = []
    ctr = (15.5, 11.0)
    cells = []
    for i in range(N):
        for j in range(N):
            if eye_zone(i, j):
                continue
            d = math.hypot((i - ctr[0]) * 1.0, (j - ctr[1]) * 1.12) + 1.5 * math.sin(i * 1.3 + j * 0.7) * 0.6 + r.uniform(-0.4, 0.4)
            cells.append((d, i, j))
    cells.sort()
    total = N * N
    for k, (d, i, j) in enumerate(cells):
        p = V((X0 + U * i, 0.03, Z0 + U * j))
        a = copy(pb, p)
        b = copy(base, p + V((0, -0.055, 0))) if r.random() < 0.50 else None
        O["mods"].append(dict(a=a, b=b, p=p, f=k / total, spin=r.uniform(-4, 4), vx=r.uniform(-0.6, 0.6)))
    O["eyes"] = []
    for (i0, j0) in ((0, 0), (0, N - 7), (N - 7, N - 7)):
        c = V((X0 + U * (i0 + 3), 0.0, Z0 + U * (j0 + 3)))
        g = empty("eyeg", c)
        for s, y, m in ((8.0, 0.03, paper), (7.0, -0.02, dark), (5.0, -0.045, paper), (3.0, -0.075, dark)):
            q = box("eq", (0, y, 0), (U * s, 0.07, U * s), m, 0.02)
            q.parent = g
        if i0 == 0 and j0 == 0:
            q.name = "e0"
        # pupils that look round when they are "the eyes of the code"
        wh = [ball("ew", (0, -0.10, 0), 0.24, mat("ew", (0.97, 0.96, 0.92), 0.3), 28), ball("ep", (0, -0.30, 0), 0.10, dark, 20)]
        for o in wh:
            o.parent = g
        O["eyes"].append((g, wh, c))
    # the phone on a stand: a frame in front of the code
    ph = [box("pf", (0, 0, 0), (0.98, 0.10, 1.80), M["dark"], 0.10)]
    O["scr"] = box("ps", (0, -0.055, 0), (0.86, 0.02, 1.62), tint("scrm", 0.9, False), 0.05)
    O["ok"] = join("ok", [tube("okt", [(-0.24, 0, 0.0), (-0.06, 0, -0.20), (0.28, 0, 0.24)], 0.065, M["white"])])
    O["no"] = join("no", [tube("n1", [(-0.2, 0, -0.2), (0.2, 0, 0.2)], 0.065, M["white"]), tube("n2", [(-0.2, 0, 0.2), (0.2, 0, -0.2)], 0.065, M["white"])])
    O["phone"] = join("phone", ph + [O["scr"], O["ok"], O["no"]])
    O["beam"] = box("beam", (0, -0.12, 0), (U * N + 0.2, 0.03, 0.05), mat("beam", (0.2, 1.0, 0.9), emit=(0.1, 0.95, 0.85), strength=3, clay=0), 0.01)
    O["you"] = Boneco(M, you=True, s=1.0)
    # logo
    lg = [box("lb", (0, 0, 0), (0.98, 0.14, 0.98), paper, 0.10), box("lc", (0, -0.06, 0), (0.80, 0.12, 0.80), M["accent"], 0.10)]
    for q in (-1, 1):
        lg.append(box("le", (q * 0.16, -0.13, 0.08), (0.11, 0.03, 0.18), M["eye"], 0.02))
    lg.append(tube("lm", [(0.14 * math.cos(a), -0.135, -0.12 + 0.07 * math.sin(a)) for a in [PI + PI * i / 12 for i in range(13)]], 0.018, M["eye"]))
    O["logo"] = join("logo", lg)
    # ---- how: every block of data has spare blocks behind it
    st.set("reserva", 5.8, 4.6, (0.86, 0.76, 0.60), (0.26, 0.32, 0.50))
    cols = [(0.93, 0.36, 0.30), (0.95, 0.68, 0.18), (0.30, 0.58, 0.86), (0.40, 0.66, 0.32), (0.66, 0.44, 0.78)]
    O["row"], O["sp"] = [], []
    box("rail", (0, -0.3, 1.05), (4.1, 0.9, 0.20), M["shelf"], 0.05)
    box("shelf2", (0, 1.0, 2.62), (4.1, 0.9, 0.14), M["shelf"], 0.05)
    L = "CUBOS"
    for i in range(5):
        x = (i - 2) * 0.78
        g = join("blk", [box("bk", (0, 0, 0), (0.70, 0.60, 0.70), mat(f"bk{i}", cols[i]), 0.07), text(L[i], (0, -0.33, 0.0), 0.50, M["white"])])
        O["row"].append((g, V((x, -0.3, 1.51))))
    for i in range(3):
        g = join("spb", [box("sb", (0, 0, 0), (0.70, 0.60, 0.70), M["accent"], 0.07), text("+", (0, -0.33, 0.0), 0.58, M["white"])])
        O["sp"].append((g, V(((i - 1) * 0.98, 1.0, 3.06))))
    O["rec"] = join("rec", [box("rb", (0, 0, 0), (0.70, 0.60, 0.70), mat("bk2", cols[2]), 0.07), text("B", (0, -0.33, 0.0), 0.50, M["white"])])
    O["shards"] = [box("shd", (0, 0, 0), (0.16, 0.16, 0.16), mat("bk2", cols[2]), 0.02) for _ in range(12)]
    O["work"] = Boneco(M, 3, 2, 1, 2, s=0.86, cap=mat("wcap", (0.93, 0.62, 0.20)))
    return O


def damage(t):
    v = 0.0
    for (t0, d) in TEAR:
        if t >= t0:
            v = lerp(v, d, smooth((t - t0) / 0.5))
    if t > T_EYES:
        v = 0.0
    return v


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "qr":
        a = t - T_DMG
        d = damage(t) if t < T_EYES else 0.0
        hook = t < T_DMG
        if hook:                                                # the hook: a bite goes at once
            d = 0.12 * smooth((t - 1.1) / 0.4)
        elif t < T_EYES:
            d = max(d, 0.0)
        logo = t > T_LOGO
        for q in O["mods"]:
            u = max(0.0, min(1.0, (d - q["f"]) / 0.02 + 0.0)) if d > q["f"] else 0.0
            fall = 0.0
            if u > 0:                                           # since when it is gone
                if hook:
                    t1 = 1.1 + 0.5 * q["f"] / 0.12
                else:
                    t1 = next(t0 + 0.4 * max(0.0, (q["f"] - pd)) / max(1e-3, nd - pd) for (t0, nd), pd in zip(TEAR[1:], [0.0] + [z for _, z in TEAR[1:]]) if q["f"] <= nd)
                fall = max(0.0, t - t1)
            for o, dy in ((q["a"], 0.0), (q["b"], -0.055)):
                if o is None:
                    continue
                if u == 0:
                    put(o, q["p"] + V((0, dy, 0)), (0, 0, 0), 1.0)
                else:
                    p = q["p"] + V((q["vx"] * fall, dy - 0.9 * fall, 0.5 * fall - 4.4 * fall * fall))
                    put(o, p, (q["spin"] * fall, q["spin"] * 0.7 * fall, 0), 1.0 if p.z > 0.05 else 0.0)
        eye = ramp(t, T_EYES + 0.5, T_EYES + 0.9) * (1 - ramp(t, T_LOGO - 0.5, T_LOGO - 0.2))
        for k, (g, wh, c) in enumerate(O["eyes"]):
            lx, lz = 0.12 * S(t * 2.0), 0.08 * C(t * 1.6)
            put(wh[0], (0, -0.10, 0), s=eye)
            put(wh[1], (lx, -0.31, lz), s=eye)
            g.scale = (1 + 0.07 * eye * S(t * 6 + k), 1, 1 + 0.07 * eye * S(t * 6 + k))
        # the phone
        bad = (not hook) and t < T_EYES and t > TEAR[5][0] + 0.5
        sc = t % 1.7
        scan = (hook and t > 1.9) or (not hook and t < T_EYES and a > 1.0) or t > T_LOGO + 1.5
        show(O["beam"], scan and not bad)
        O["beam"].location.z = Z0 - 0.1 + (U * N) * (0.5 + 0.5 * S(t * 3.4))
        px = 1.42
        put(O["phone"], (px, -1.05, 1.15 + 0.02 * S(t * 2)), (-0.08, 0, -0.18), 1.0 if t < T_EYES or t > T_LOGO else 0.0)
        good = scan and not bad and (t > 2.9 if hook else True) and (t > T_LOGO + 2.0 if logo else True)
        O["scr"].color = (*((0.85, 0.16, 0.14) if bad else (0.10, 0.62, 0.50) if good else (0.30, 0.42, 0.55)), 1)
        for o, on in ((O["ok"], good), (O["no"], bad)):
            put(o, (0, -0.12, 0.05), s=1.0 + 0.10 * S(t * 7) if on else 0.0)
        O["you"].set((-1.62, -1.25, 0.03), 0.45, armL=(0.2, 0.1), armR=(0.3 + (1.7 if hook and t > 1.0 else 0.6 if not bad else 0.1), 0.15), look=(0.2, 0.25), mouth="o" if hook and t > 1.2 and t < 2.9 or bad else "smile", brow=0.8 if hook or bad else 0.2, t=t, arrow=t < T_EYES or t > T_LOGO)
        lt = ramp(t, T_LOGO + 0.4, T_LOGO + 0.9)
        cz = Z0 + U * (N - 1) / 2
        put(O["logo"], (0, lerp(-2.4, -0.10, lt), cz + 0.5 * S(PI * lt)), (0, 0.6 * (1 - lt), 0), 1.0 if t > T_LOGO + 0.4 else 0.0)
        return {"pts": {"e0": tuple(O["eyes"][0][2] + V((0, -0.2, 0.62))), "e1": tuple(O["eyes"][1][2] + V((0, -0.2, 0.62))), "e2": tuple(O["eyes"][2][2] + V((0, -0.2, 0.62)))}, "d": d, "bad": bad, "hook": hook, "good": good}
    if w == "reserva":
        a = t - T_HOW
        br = a > 2.6                                            # the block with the B breaks
        for i, (g, p) in enumerate(O["row"]):
            gone = br and i == 2
            put(g, p + V((0.02 * S(40 * t) if i == 2 and 2.1 < a < 2.6 else 0, 0, 0)), s=pop(a, 0.10 + 0.10 * i, 0.3) if not gone else 0.0)
        for k, o in enumerate(O["shards"]):
            f = a - 2.6
            ang = k * 2.4
            p = V((0.0 + 1.1 * C(ang) * f, -0.5 - 0.9 * f, 1.0 + 0.5 + (1.2 + 0.8 * S(ang)) * f - 4.6 * f * f))
            put(o, p, (3 * f * S(ang), 4 * f, 0), 1.0 if 0 < f and p.z > 0.12 else 0.0)
        go = smooth((a - 5.0) / 1.1)
        full = go >= 1.0
        for i, (g, p) in enumerate(O["sp"]):
            q = V(((i - 1) * 0.16, -0.3, 1.51))
            mid = p.lerp(q, go) + V((0, -0.8 * S(PI * go), 0.35 * S(PI * go)))
            put(g, mid, s=lerp(1.0, 0.45, go) * pop(a, 0.7 + 0.12 * i, 0.3) if not full else 0.0)
        put(O["rec"], (0, -0.3, 1.51), s=pop(a, 6.05, 0.35) if full else 0.0)
        O["work"].set((1.55 if a < 4.6 else lerp(1.55, 0.95, smooth((a - 4.6) / 0.8)), -1.25, 0.03), -0.55 if a < 6.3 else 0.0, armL=(2.2 if 5.0 < a < 6.2 else 0.4, 0.2), armR=(2.6 if a > 6.3 else 0.3, 0.3), mouth="o" if 2.6 < a < 4.4 else "smile", brow=0.8, look=(-0.2, 0.2), t=t)
        return {"pts": {"sp": (0, 0.6, 3.60), "row": (0, -0.8, 1.02)}, "a": a, "full": full}
    return {}


def counter(t, row):
    if row["set"] == "reserva":
        if row["a"] < 2.6:
            return ("DADOS + RESERVA", None)
        return ("FALTA UM PEDAÇO", None, RED, CREAM) if not row["full"] else ("PEDAÇO RECALCULADO", None, TEAL, CREAM)
    if row["hook"]:
        return ("RASGOU!", None, RED, CREAM) if 1.2 < t < 2.9 else ("FUNCIONA!", None, TEAL, CREAM) if t >= 2.9 else ("QR CODE INTEIRO", None)
    if t < T_EYES:
        d = [v for t0, v in TEAR if t >= t0 + 0.2][-1]
        return (f"DANO: {round(100 * d)}%", "AINDA LÊ" if not row["bad"] else "NÃO LÊ MAIS", CREAM if not row["bad"] else RED, INK if not row["bad"] else CREAM)
    if t < T_LOGO:
        return ("OS 3 OLHOS DO CÓDIGO", None, GOLD, INK)
    return ("LOGO NO MEIO: AINDA LÊ", None, TEAL, CREAM) if row["good"] else ("LOGO NO MEIO?", None)


Q = (0.0, 0, 2.05)
EP = dict(
    end=END, title=("E SE RASGAR", "O QR CODE?"), counter=counter, fstop=3.2, note="DESENHO INVENTADO, NÃO É UM CÓDIGO REAL",
    shots=[(0, "qr", (0.05, 0, 2.0), 7.8, -4, 6), (T_DMG, "qr", (0.05, 0, 2.0), 7.4, 2, 6), (T_DMG, "qr", (0.05, 0, 2.0), 7.5, 5, 6, "cut"), (T_HOW, "qr", (0.05, 0, 2.0), 7.2, -4, 6),
           (T_HOW, "reserva", (0, 0, 1.90), 7.8, -5, 8, "cut"), (T_EYES, "reserva", (0, 0, 1.85), 7.4, 4, 8),
           (T_EYES, "qr", (0, 0, 2.25), 7.6, -6, 5, "cut"), (T_LOGO, "qr", (0, 0, 2.25), 7.2, 6, 5), (T_LOGO + 0.01, "qr", (0.05, 0, 2.0), 7.4, 3, 6, "cut"), (T_CARD - 0.1, "qr", (0.05, 0, 2.0), 7.3, 0, 6), (T_CARD + 1.2, "qr", (0.05, 0, 0.90), 9.4, 0, 6)],
    caps=[(0.0, "ARRANCA UM PEDAÇO…"), (2.9, "E AINDA FUNCIONA?!", GOLD, INK), (T_DMG, "ATÉ ONDE AGUENTA?"), (T_DMG + 2.3, "CÓDIGO COMUM: ATÉ 15%"), (T_DMG + 4.0, "OS MAIS FORTES: ATÉ 30%", GOLD, INK), (T_DMG + 7.6, "PASSOU DISSO, JÁ ERA", RED, CREAM),
          (T_HOW, "O SEGREDO: ELE LEVA RESERVA"), (T_HOW + 2.6, "UM PEDAÇO SUMIU…"), (T_HOW + 5.0, "A RESERVA REFAZ A CONTA…"), (T_HOW + 6.5, "…E O PEDAÇO VOLTA", TEAL, CREAM),
          (T_EYES, "E ESSES 3 QUADRADÕES?"), (T_EYES + 2.0, "MOSTRAM ONDE ELE ESTÁ E PRA QUE LADO"), (T_LOGO, "POR ISSO DÁ PRA PÔR UM LOGO"), (T_LOGO + 2.2, "TAMPOU, MAS A RESERVA SALVA", TEAL, CREAM)],
    tags=[(T_HOW + 1.0, T_HOW + 5.0, "sp", "RESERVA", TEAL, CREAM, -10, 36), (T_HOW + 0.6, T_EYES, "row", "SEUS DADOS", CREAM, INK, 10, 36)],
    card=(T_CARD, [(TEAL, "ELE LEVA RESERVA", "dá pra refazer de 7% a 30% do código"), (GOLD, "OS 3 QUADRADÕES", "mostram a posição e o lado certo"), (NAVY, "LOGO NO MEIO PODE", "a reserva cobre o buraco")], "PRÓXIMO: POR QUE O GATO CAI DE PÉ?"),
    cues=[(1.1, "clonk_big.wav", 0.5), (1.3, "chains_fall.wav", 0.2), (2.9, "ding.wav", 0.55), *[(t0, "clonk.wav", 0.5) for t0, _ in TEAR[1:]], *[(t0 + 0.9, "ding.wav", 0.35) for t0, _ in TEAR[1:5]], (TEAR[5][0] + 0.5, "slide-down.wav", 0.55),
          (T_HOW, "puff.wav", 0.35), (T_HOW + 0.7, "zip-up.wav", 0.35), (T_HOW + 2.6, "clonk_big.wav", 0.5), (T_HOW + 5.0, "zip-up.wav", 0.45), (T_HOW + 6.1, "power-up.wav", 0.5), (T_EYES, "puff.wav", 0.35), (T_EYES + 0.5, "boing.wav", 0.5), (T_EYES + 2.0, "squeak.wav", 0.35), (T_LOGO + 0.4, "slide-down.wav", 0.3), (T_LOGO + 0.9, "clonk.wav", 0.5), (T_LOGO + 2.0, "ding.wav", 0.55), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

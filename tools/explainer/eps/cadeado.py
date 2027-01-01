"""CuboLab EP133: "Pra que serve o furinho do cadeado?" (the water has to get out). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_RAIN, T_FILL, T_NOH, T_RUST, T_ICE, T_HOLE, T_OIL, T_ASK, T_CARD = 3.8, 7.6, 11.0, 14.4, 17.6, 20.8, 24.2, 28.4, 32.8, 36.8


def lock(M, col, name="lk", cut=False, hole=True):
    """A padlock 1.2 wide, its bottom at z 0. cut: only the back half, so that we look inside."""
    b, s, d = mat("lkb" + name, col, 0.32), mat("shk", (0.80, 0.82, 0.85), 0.22), mat("lkin", (0.26, 0.22, 0.18), 0.8)
    e = empty(name)
    if not cut:
        q = [box("k0", (0, 0, 0.55), (1.25, 0.52, 1.10), b, 0.13), box("k1", (0, -0.262, 0.55), (0.95, 0.02, 0.80), mat("lkp" + name, tuple(min(1, 1.12 * c) for c in col), 0.35), 0.06)]
    else:                                                         # a tray: back, two sides, floor with or without the little hole, roof
        q = [box("k0", (0, 0.20, 0.55), (1.22, 0.10, 1.07), b, 0.012), box("k1", (0, 0.13, 0.55), (1.05, 0.03, 0.92), d, 0.01), box("k2", (-0.565, 0, 0.55), (0.12, 0.40, 1.06), b, 0.012), box("k3", (0.565, 0, 0.55), (0.12, 0.40, 1.06), b, 0.012), box("k4", (0, 0, 1.045), (1.25, 0.44, 0.11), b, 0.02)]
        q += [box("k5", (-0.24, 0, 0.055), (0.77, 0.44, 0.11), b, 0.02), box("k6", (0.44, 0, 0.055), (0.37, 0.44, 0.11), b, 0.02)] if hole else [box("k5", (0, 0, 0.055), (1.25, 0.44, 0.11), b, 0.02)]
        q += [box("k7", (-0.20, 0.03, 0.46), (0.20, 0.24, 0.56), mat("cyl", (0.94, 0.80, 0.42), 0.3), 0.03), *[cyl("k8", (-0.34 + 0.09 * k, 0.03, 0.86), 0.022, 0.16, s, 12) for k in range(4)]]
    g = merge(name + "b", q)
    g.parent = e
    sh = tube(name + "s", [(-0.36, 0, 0.62), (-0.36, 0, 1.25)] + [(-0.36 * math.cos(PI * k / 16), 0, 1.35 + 0.40 * math.sin(PI * k / 16)) for k in range(17)] + [(0.36, 0, 1.25), (0.36, 0, 0.98)], 0.095, s)
    sh.parent = e
    return e, sh, g


def key(M, name="key"):
    y = mat("keym", (0.96, 0.76, 0.28), 0.25)
    return merge(name, [ring("y0", (0, 0, -0.42), 0.17, 0.055, y, (PI / 2, 0, 0), 32), box("y1", (0, 0, 0.02), (0.10, 0.045, 0.60), y, 0.012), *[box("y2", (0.065, 0, 0.08 + 0.085 * k), (0.06 + 0.03 * (k % 2), 0.045, 0.045), y, 0.006) for k in range(3)]])


def build(st):
    M = st.M
    O = {}
    gold, iron = (0.90, 0.70, 0.28), mat("iron", (0.30, 0.32, 0.36), 0.5)
    # ---- on the gate: it lifts its bottom towards us
    st.set("portao", 5.8, 4.6, (0.66, 0.68, 0.64), (0.46, 0.56, 0.64))
    for x in (-1.9, -1.3, 1.3, 1.9):
        cyl("bar", (x, 0.62, 1.8), 0.065, 3.6, iron, 20)
    for z in (0.35, 3.05):
        box("brh", (0, 0.62, z), (5.0, 0.10, 0.13), iron, 0.02)
    O["ch"] = merge("chn", [ring("cn", (0.12, 0.40, 2.52), 0.175, 0.036, iron, (0, PI / 2, 0), 28), *[ring("cn", (0.12, 0.40, 2.74 + 0.135 * k), 0.10, 0.032, iron, (PI / 2, 0, 0) if k % 2 == 0 else (0, PI / 2, 0), 24) for k in range(12)]])
    O["lk"], O["sh"], _ = lock(M, gold, "lka")
    # what is on its underside
    hd = mat("dark2", (0.10, 0.08, 0.07), 0.9)
    O["un"] = merge("und", [cyl("u0", (-0.16, 0, -0.004), 0.19, 0.03, mat("cyl", (0.94, 0.80, 0.42), 0.3), 32), box("u1", (-0.16, 0, -0.022), (0.05, 0.22, 0.012), hd, 0.004), cyl("u2", (-0.16, 0.05, -0.022), 0.050, 0.012, hd, 20), cyl("u3", (0.26, 0, 0.0), 0.075, 0.03, mat("cyl2", (0.70, 0.52, 0.20), 0.4), 24), cyl("u4", (0.26, 0, -0.014), 0.052, 0.014, hd, 24)])
    O["un"].parent = O["lk"]
    O["you"] = Boneco(M, you=True, s=0.95)
    O["ar"] = merge("ar", [box("a0", (0.36, 0, 0), (0.44, 0.07, 0.11), M["accent"], 0.02), prism("a1", [(0.18, 0.17), (0.18, -0.17), (-0.06, 0.0)], 0.07, M["accent"], (0, 0, 0), 0.01)])
    O["rn"] = [tube("rn", [(0, 0, 0), (0, 0, 0.17)], 0.013, mat("rain", (0.62, 0.82, 0.96), 0.2)) for _ in range(46)]
    # ---- two locks, cut open: without and with the hole
    st.set("corte", 5.8, 4.6, (0.84, 0.74, 0.58), (0.30, 0.44, 0.50))
    O["a"], _, O["ab"] = lock(M, gold, "lkb", True, False)
    O["b"], _, O["bb"] = lock(M, gold, "lkc", True, True)
    wt = glass("wat", (0.24, 0.60, 0.92), 0.62)
    O["wa"], O["wb"] = box("wa", (0, 0, 0), (1.0, 0.22, 1.0), wt, 0.01), box("wb", (0, 0, 0), (1.0, 0.22, 1.0), wt, 0.01)
    O["dr"] = [blob("dr", (0, 0, 0), (0.045, 0.045, 0.065), mat("drop", (0.30, 0.64, 0.94), 0.15), 14) for _ in range(20)]
    O["ru"] = [blob("ru", (0, 0, 0), (0.085, 0.018, 0.06), mat("rust%d" % (i % 2), ((0.60, 0.25, 0.09), (0.44, 0.18, 0.07))[i % 2], 0.95), 12) for i in range(26)]
    O["pud"] = blob("pd", (0, 0, 0), (0.40, 0.28, 0.02), mat("drop", (0.30, 0.64, 0.94), 0.15), 30)
    O["ice"] = [prism("ic", [(0.0, 0.30), (0.10, 0.05), (0.06, -0.25), (-0.07, -0.22), (-0.11, 0.08)], 0.10, glass("icem", (0.62, 0.86, 1.0), 0.55), (0, 0, 0), 0.02) for _ in range(9)]
    O["k1"], O["k2"] = key(M, "k1"), key(M, "k2")
    O["sn"] = [ball("sn", (0, 0, 0), 0.032, M["white"], 8) for _ in range(34)]
    # ---- a drop of oil
    O["can"] = join("oil", [lathe("o0", [(0.0, 0.0), (0.30, 0.0), (0.32, 0.06), (0.32, 0.42), (0.10, 0.60), (0.045, 0.66), (0.030, 1.18), (0.0, 1.20)], mat("oilc", (0.24, 0.52, 0.42), 0.35), seg=36), box("o1", (0, -0.31, 0.24), (0.34, 0.03, 0.20), M["white"], 0.01)])
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "portao":
        r, y = t - T_RAIN, t - T_ASK
        tip = smooth((t - 1.0) / 0.9) if y < 0 else smooth((y - 0.2) / 0.7)
        if 0 < r and y < 0:
            tip = 1 - smooth(r / 0.7)
        sw = 0.04 * S(t * 2.3) + (0.05 * S(t * 7) if 0 < r and y < 0 else 0)
        O["lk"].matrix_basis = T((0.12, 0.40, 2.42)) @ R(sw, 4, "Y") @ R(-1.02 * tip, 4, "X") @ T((0, 0, -1.62))
        h = O["lk"].matrix_basis @ V((0.26, 0, -0.05))
        k = pop(t, 2.2, 0.3) * tip if y < 0 else pop(y, 1.1, 0.3) * tip
        put(O["ar"], tuple(h + V((0.13 + 0.05 * S(t * 7), -0.12, 0.0))), (0, 0, 0), k)
        O["you"].set((-0.86, -0.75, 0.03), 0.62 if y < 0 or y > 9 else 0.35, armL=(0.2, 0.1), armR=(1.9, 0.05) if y < 0 else (2.5, 0.2 + 0.2 * S(t * 8)), look=(0.15, 0.35) if y < 0 else (0, 0.05), mouth="o" if t < T_GUESS + 3 else "flat" if y < 0 else "smile", brow=0.7, t=t, arrow=True)
        for i, o in enumerate(O["rn"]):
            u = (t * 1.7 + i * 0.137) % 1
            put(o, (-1.7 + 3.4 * ((i * 0.618) % 1), -1.1 + 1.5 * ((i * 0.381) % 1), 3.9 - 3.9 * u), None, 1.0 if 0 < r and y < 0 else 0.0)
        return {"pts": {"h": tuple(h + V((0.42, -0.2, -0.36)))}, "g": t - T_GUESS, "r": r, "y": y, "k": k}
    if w == "corte":
        f, n, ru, ic, ho, oi = t - T_FILL, t - T_NOH, t - T_RUST, t - T_ICE, t - T_HOLE, t - T_OIL
        Z = 0.85                                              # how high the locks hang: room for a key below them
        oil = oi > 0
        ax, bx = -0.70, 0.70
        if oil:
            bx = lerp(0.70, 0.0, smooth(oi / 0.6))
            ax = lerp(-0.70, -3.4, smooth(oi / 0.6))
        shake = 0.02 * S(t * 34) if 1.2 < ic < 2.6 else 0.0
        put(O["a"], (ax + shake, 0, Z), None, 1.0)
        put(O["b"], (bx, 0, Z), None, 1.0)
        # the water level in each
        la = 0.62 * smooth(f / 3.0) if ru < 0 else 0.62
        lb = 0.20 * smooth(f / 1.2) * (0.7 + 0.3 * S(t * 5)) * (1 - smooth((n - 1.0) / 1.2))
        frozen = smooth((ic - 0.2) / 0.8)
        for o, x, l in ((O["wa"], ax + shake, la), (O["wb"], bx, lb)):
            put(o, (x, -0.02, Z + 0.11 + l / 2), None, (1, 1, max(0.001, l)) if l > 0.012 else 0.0)
        for i, o in enumerate(O["dr"]):
            u = (t * 1.25 + i * 0.217) % 1
            if i < 10:                                            # rain running in along the shackle
                on = n < 0.6 and f > -0.3
                x = (ax if i % 2 else bx) + (0.36 if i % 4 < 2 else -0.36)
                p = (x, -0.10, lerp(3.3, Z + 0.45, u * u))
            else:                                                 # and out of the hole
                on = 0.3 < f and n < 2.2
                p = (bx + 0.20, -0.02, lerp(Z + 0.05, 0.05, u * u))
            put(o, p, None, 1.0 + 0.012 * (i % 10) if on else 0.0)
        put(O["pud"], (bx + 0.20, -0.05, 0.045), None, max(1e-4, smooth(f / 2.0) * (1 - smooth((oi) / 0.4))))
        rr = random.Random(3)
        for i, o in enumerate(O["ru"]):
            x, z = rr.uniform(-0.42, 0.44), rr.uniform(0.10, 0.80)
            put(o, (ax + shake + x, -0.145 if abs(x + 0.2) < 0.12 else 0.09, Z + z), (0, rr.uniform(0, 3), 0), pop(ru, 0.05 * i, 0.25) * (0.0 if oi > 0.6 else 1.0))
        for i, o in enumerate(O["ice"]):
            put(o, (ax + shake - 0.32 + 0.08 * i, -0.10 - 0.006 * i, Z + 0.37 + 0.09 * (i % 3)), (0, 0.45 * S(2.4 * i), 0), 0.80 * frozen if oi < 0.6 else 0.0)
        for i, o in enumerate(O["sn"]):
            u = (t * 0.30 + i / 34) % 1
            put(o, (-1.6 + 3.2 * ((i * 0.618) % 1) + 0.2 * S(3 * u + i), -0.8 + 1.4 * ((i * 0.381) % 1), 3.7 - 3.7 * u), None, max(0.0, smooth(ic / 0.3) * (1 - smooth(ho / 0.4))))
        # the keys wait under the locks, clear of the table, and go in
        ka = smooth((ic - 0.9) / 0.4)
        k = smooth((ic - 0.5) / 0.3) * (1 - smooth(ho / 0.35))
        put(O["k1"], (ax - 0.20 + shake * 2, -0.02, Z + lerp(-0.28, -0.13, ka)), (0, 0, 0), 0.80 * k)
        kb = smooth((ho - 0.65) / 0.4) if not oil else max(1 - smooth((oi - 0.1) / 0.22), smooth((oi - 2.5) / 0.35))
        tw = smooth((ho - 1.2) / 0.4) if not oil else max(1 - smooth(oi / 0.15), smooth((oi - 2.9) / 0.35))
        k = smooth((ho - 0.3) / 0.3) if not oil else max(1 - smooth((oi - 0.25) / 0.2), smooth((oi - 2.25) / 0.25))
        put(O["k2"], (bx - 0.20, -0.02, Z + lerp(-0.28, -0.04, kb)), (0, 0, 1.3 * tw), 0.80 * k)
        up = 0.34 * smooth((ho - 1.6) / 0.15) if not oil else 0.34 * max(1 - smooth(oi / 0.2), smooth((oi - 3.25) / 0.15))
        bpy.data.objects["lkcs"].location = (0, 0, up)
        # upside down for the oil: the can comes to the hole
        fl = smooth((oi - 0.5) / 0.5) * (1 - smooth((oi - 2.0) / 0.4)) if oil else 0.0
        if oil:
            O["b"].matrix_basis = T((bx, 0, Z + 0.40 * fl)) @ R(PI * fl, 4, "Y") @ T((0, 0, -1.10 * fl)) if fl > 0 else T((bx, 0, Z))
        c = smooth((oi - 0.9) / 0.35) * (1 - smooth((oi - 1.9) / 0.35))
        put(O["can"], (0.72 + 1.8 * (1 - c), -0.05, 2.80), (0, -2.05, 0), 0.72 if c > 0.01 else 0.0)
        return {"pts": {"a": (ax, -0.3, 0.42), "b": (bx, -0.3, 0.42), "h": (bx + 0.42, -0.3, 0.38)}, "f": f, "n": n, "ru": ru, "ic": ic, "ho": ho, "oi": oi}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "portao":
        if row["y"] > 0:
            return ("O SEU TEM FURINHO?", None, GOLD, INK, 56)
        if row["r"] > 0:
            return ("CHUVA, CHUVA, CHUVA", None, TEAL, CREAM, 54)
        return ("OLHA EMBAIXO", None, CREAM, INK, 60) if row["g"] < 0 else (["OUTRA CHAVE?", "DEFEITO?"][min(1, int(row["g"] / 1.9))], None, CREAM, INK, 60)
    if row["oi"] > 0:
        return ("E DÁ PRA PÔR ÓLEO", None, GOLD, INK, 56)
    if row["ho"] > 0:
        return ("SECO = ABRE!", None, TEAL, CREAM, 60)
    if row["ic"] > 0:
        return ("ÁGUA VIRA GELO: TRAVOU", None, RED, CREAM, 48)
    if row["ru"] > 0:
        return ("ENFERRUJOU", None, RED, CREAM, 60)
    return ("SEM FURO × COM FURO", None, CREAM, INK, 52)


EP = dict(
    end=END, title=("PRA QUE SERVE O FURINHO", "DO CADEADO?"), counter=counter, fstop=3.3,
    shots=[(0, "portao", (0.0, 0, 1.70), 4.5, -4, 5), (T_GUESS, "portao", (0.05, 0, 1.70), 3.7, 3, 4), (T_RAIN, "portao", (0.0, 0, 1.65), 4.4, -3, 5), (T_FILL, "portao", (0.0, 0, 1.65), 4.1, 3, 5), (T_FILL, "corte", (0, 0, 1.66), 5.2, -3, 6, "cut"), (T_RUST, "corte", (0.0, 0, 1.66), 5.1, 3, 6), (T_HOLE, "corte", (0.0, 0, 1.68), 5.15, -3, 6), (T_OIL, "corte", (0.0, 0, 1.68), 5.1, 3, 6),
           (T_OIL + 0.6, "corte", (0.0, 0, 1.72), 4.8, 0, 6), (T_ASK, "corte", (0.0, 0, 1.68), 4.6, -3, 6), (T_ASK, "portao", (0.0, 0, 1.70), 4.4, 3, 5, "cut"), (T_CARD - 0.1, "portao", (0.0, 0, 1.68), 4.2, -3, 5), (T_CARD + 1.2, "portao", (0, 0, 1.00), 7.4, -3, 6)],
    caps=[(0.0, "TODO CADEADO TEM O BURACO DA CHAVE"), (2.0, "MAS E ESSE OUTRO, PEQUENININHO?", GOLD, INK), (T_RAIN, "CADEADO MORA NA CHUVA"), (T_RAIN + 1.8, "E A ÁGUA ENTRA PELA ARGOLA", RED, CREAM), (T_FILL, "OLHA DENTRO DOS DOIS"), (T_NOH, "NUM, A ÁGUA FICA PRESA"), (T_NOH + 1.7, "NO OUTRO, ELA PINGA PRA FORA", GOLD, INK), (T_RUST, "ÁGUA PARADA ENFERRUJA TUDO", RED, CREAM), (T_ICE, "E NO FRIO ELA CONGELA LÁ DENTRO"), (T_ICE + 2.0, "A CHAVE NEM GIRA", RED, CREAM), (T_HOLE, "COM O FURINHO: SEQUINHO"), (T_HOLE + 1.6, "CLIC!", GOLD, INK), (T_OIL, "MUITA GENTE PINGA ÓLEO POR ALI"), (T_OIL + 2.2, "E ELE VOLTA A ABRIR MACIO", GOLD, INK), (T_ASK, "VAI LÁ VER O DA SUA CASA"), (T_ASK + 2.0, "E CONTA: TEM OU NÃO TEM?")],
    tags=[(2.4, T_RAIN, "h", "ESSE AQUI", RED, CREAM, 0, 32), (T_FILL + 0.4, T_ICE + 0.4, "a", "SEM FURO", RED, CREAM, 0, 32), (T_FILL + 0.7, T_ICE + 0.4, "b", "COM FURO", TEAL, CREAM, 0, 32)],
    card=(T_CARD, [(RED, "A CHUVA ENTRA PELA ARGOLA", "e ficaria presa lá dentro"), (GOLD, "O FURINHO DEIXA A ÁGUA SAIR", "sem ferrugem e sem gelo"), (TEAL, "E SERVE PRA PÔR ÓLEO", "uma gota e ele abre macio")], "PRÓXIMO: A MARIPOSA LEMBRA DE QUANDO ERA LAGARTA?"),
    cues=[(0.1, "chains_fall.wav", 0.3), (1.0, "squeak.wav", 0.3), (2.2, "ding.wav", 0.4), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.9, "clonk.wav", 0.25), (T_RAIN, "rain_short.wav", 0.35), (T_FILL, "drip.wav", 0.35), *[(T_FILL + 0.5 + 0.45 * i, "drip.wav", 0.22) for i in range(8)], (T_NOH + 1.7, "ding.wav", 0.35), (T_RUST, "squeak.wav", 0.35), (T_ICE, "sparkle.wav", 0.35), (T_ICE + 1.2, "clonk.wav", 0.4), (T_ICE + 1.7, "clonk.wav", 0.4), (T_HOLE, "boing.wav", 0.3), (T_HOLE + 1.6, "clink.wav", 0.7), (T_OIL + 1.3, "drip.wav", 0.4), (T_OIL + 1.6, "drip.wav", 0.4), (T_OIL + 3.25, "clink.wav", 0.7), (T_ASK, "chains_fall.wav", 0.25), (T_ASK + 2.0, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

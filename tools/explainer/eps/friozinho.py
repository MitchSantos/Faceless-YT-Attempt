"""CuboLab EP141: "De onde vem o friozinho na barriga?" (the stomach floats). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_SEAT, T_FALL, T_TOWER, T_BACK, T_ASK, T_CARD = 4.2, 7.8, 12.6, 18.4, 25.4, 32.4, 36.8
TRACK = bez([(-2.9, 0, 0.55), (-1.9, 0, 0.60), (-1.35, 0, 1.15), (-0.82, 0, 1.92), (-0.30, 0, 2.22), (0.20, 0, 1.86), (0.58, 0, 1.10), (1.02, 0, 0.60), (1.60, 0, 0.72), (2.2, 0, 0.55), (3.1, 0, 0.55)], 120)


def on_track(u):
    """u 0..1 along the rail -> (place, slope)."""
    j = max(0.0, min(0.9999, u)) * (len(TRACK) - 1)
    i = int(j)
    a, b = V(TRACK[i]), V(TRACK[min(len(TRACK) - 1, i + 1)])
    d = b - a
    return a.lerp(b, j - i), math.atan2(d.z, d.x)


def on_wheels(u, half=0.20):
    """Both pairs of wheels on the rail: the middle between them and the slope."""
    c = on_track(u)[0]
    q = []
    for s in (-1, 1):
        lo, hi = 0.0, 0.2
        for _ in range(24):
            k = (lo + hi) / 2
            lo, hi = (k, hi) if (on_track(u + s * k)[0] - c).length < half else (lo, k)
        q.append(on_track(u + s * lo)[0])
    a = math.atan2(q[1].z - q[0].z, q[1].x - q[0].x)
    return (q[0] + q[1]) / 2 + V((-math.sin(a), 0, math.cos(a))) * 0.020, a


def arrow_up(name, m, s=1.0):
    return prism(name, [(-0.09 * s, 0), (0.09 * s, 0), (0.09 * s, 0.42 * s), (0.22 * s, 0.42 * s), (0, 0.72 * s), (-0.22 * s, 0.42 * s), (-0.09 * s, 0.42 * s)], 0.08, m, (0, 0, 0), 0.02)


def build(st):
    M = st.M
    O = {}
    # ---- the big dipper
    st.set("montanha", 6.4, 4.6, (0.52, 0.66, 0.46), (0.54, 0.76, 0.88))
    r, w = mat("railr", (0.90, 0.34, 0.30), 0.4), mat("post", (0.92, 0.90, 0.84), 0.6)
    for s in (-1, 1):
        tube("rl", [tuple(V(p) + V((0, 0.17 * s, 0))) for p in TRACK], 0.035, r)
    q = []
    for i in range(2, 119, 5):
        p, a = on_track(i / 120)
        q.append(box("tie", tuple(p + V((0, 0, -0.03))), (0.05, 0.44, 0.035), w, 0.008))
        q[-1].rotation_euler = (0, -a, 0)
    for i in range(6, 118, 10):
        p, a = on_track(i / 120)
        q += [cyl("pl", (p.x, s * 0.17, (p.z - 0.05) / 2), 0.030, p.z - 0.05, w, 12) for s in (-1, 1)]
    merge("ties", q)
    for i, (x, z, k) in enumerate(((-0.95, 3.05, 0.8), (0.95, 2.75, 1.0))):
        for dx, dz, rr in ((0, 0, 0.22), (0.24, -0.03, 0.17), (-0.25, -0.04, 0.16)):
            blob("cl", (x + dx * k, 1.8, z + dz * k), (rr * k * 1.25, 0.12, rr * k), M["white"], 16)
    c = mat("cart", (0.98, 0.76, 0.24), 0.4)
    O["cart"] = join("cart", [box("c0", (0, 0, 0.20), (0.86, 0.36, 0.20), c, 0.06), box("c1", (-0.40, 0, 0.36), (0.07, 0.34, 0.26), c, 0.03), box("c2", (0.02, 0, 0.36), (0.06, 0.34, 0.22), c, 0.03), blob("c3", (0.42, 0, 0.22), (0.14, 0.17, 0.10), r, 18), *[cyl("cw", (x, s * 0.17, 0.075), 0.06, 0.05, M["dark"], 18, (PI / 2, 0, 0)) for x in (-0.20, 0.20) for s in (-1, 1)]])
    O["a"], O["b"] = Boneco(M, you=True, s=0.46), Boneco(M, shirt=2, skin=3, hair=2, s=0.46, long_hair=True)
    for p in (O["a"], O["b"]):
        p.root.parent = O["cart"]
    # ---- inside your belly
    st.set("dentro", 5.8, 4.6, (0.84, 0.70, 0.54), (0.20, 0.42, 0.48))
    se = mat("seat", (0.98, 0.76, 0.24), 0.45)
    O["seat"] = join("seat", [box("s0", (0, -0.12, 0.20), (1.50, 1.15, 0.44), se, 0.08), box("s1", (0, 0.52, 1.10), (1.50, 0.20, 1.70), se, 0.08)])
    O["me"] = you = Boneco(M, you=True, s=2.45)
    g = box("gb", (0, 0, 0.185), (0.40, 0.26, 0.40), glass("belly", (0.40, 0.92, 0.90), 0.10), 0.05)
    g.parent = you.body
    pk, gu = mat("stom", (0.80, 0.14, 0.18), 0.4), mat("gut", (0.94, 0.40, 0.30), 0.4)
    O["st"] = join("stm", [blob("m0", (0.035, 0, 0), (0.085, 0.060, 0.058), pk, 26), blob("m1", (-0.035, 0, -0.022), (0.060, 0.050, 0.040), pk, 22), tube("m2", [(0.07, 0, 0.04), (0.055, 0, 0.085), (0.03, 0, 0.12)], 0.020, pk)])
    O["st"].parent = you.body
    G = []
    for k in range(5):
        z = 0.062 - 0.031 * k
        a, b = (-0.105, 0.105) if k % 2 == 0 else (0.105, -0.105)
        G += [(a, 0, z), (0.4 * a, -0.012, z), (0.4 * b, 0.012, z), (b, 0, z)]
    O["gut"] = tube("gt", bez(G, 90), 0.0175, gu)
    O["gut"].parent = you.body
    O["thr"] = []
    for x in (-0.09, 0.0, 0.09):
        o = tube("th", [(x, 0.05, 0.34 - 0.03 * j) for j in range(7)], 0.0045, mat("thr", (0.98, 0.94, 0.86), 0.6))
        o.parent = you.body
        O["thr"].append((o, x))
    O["up"] = [arrow_up("ar", mat("push", (0.16, 0.78, 0.62), 0.4), 0.9) for _ in (0, 1)]
    O["wind"] = [box("wd", (0, 0, 0), (0.028, 0.02, 0.62), mat("windm", (0.86, 0.96, 0.98), 0.5), 0.008) for _ in range(16)]
    # ---- the drop tower, with a scale on the seat
    st.set("torre", 5.8, 4.6, (0.52, 0.66, 0.46), (0.94, 0.72, 0.50))
    box("tw", (0.62, 0.45, 1.9), (0.34, 0.30, 3.8), mat("tower", (0.42, 0.50, 0.66), 0.6), 0.02)
    merge("tws", [box("tx", (0.62, 0.285, 0.25 + 0.30 * k), (0.36, 0.03, 0.06), mat("towerl", (0.98, 0.84, 0.44), 0.5), 0.008) for k in range(12)])
    O["ride"] = join("ride", [box("r0", (0, 0.10, 0.10), (0.92, 0.66, 0.16), mat("railr", (0.90, 0.34, 0.30), 0.4), 0.05), box("r1", (0, 0.36, 0.62), (0.92, 0.12, 0.92), mat("railr", (0.90, 0.34, 0.30), 0.4), 0.05), box("r2", (0, -0.02, 0.235), (0.54, 0.46, 0.10), M["white"], 0.03), cyl("r3", (0, -0.255, 0.235), 0.075, 0.02, mat("dial", (0.16, 0.20, 0.26), 0.4), 28, (PI / 2, 0, 0))])
    O["t"] = Boneco(M, you=True, s=1.02)
    O["t"].root.parent = O["ride"]
    O["w2"] = [box("wd", (0, 0, 0), (0.028, 0.02, 0.50), mat("windm", (0.86, 0.96, 0.98), 0.5), 0.008) for _ in range(12)]
    box("brk", (0.02, 0.10, 0.09), (1.05, 0.62, 0.14), mat("push", (0.16, 0.78, 0.62), 0.4), 0.04)
    return O


def loose(t, t0, dur):
    """How far the insides float up, 0..1, when the seat falls away at t0 for dur seconds, then a soft landing."""
    a = t - t0
    if a < 0:
        return 0.0
    if a < dur:
        return smooth(a / 0.7) * (1 + 0.10 * math.sin(a * 5))
    b = a - dur
    return math.exp(-3.2 * b) * math.cos(9 * b)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "montanha":
        y = t - T_ASK
        c = t if y < 0 else 0.6 + 0.55 * y if y < 3.4545 else y - 0.9545      # a slow climb, so that the drop comes just before the card
        TOP, low = 0.412, 0.17
        if y > 4.72:                                      # out of the picture on the right: the next ride comes in from the left
            r = (y - 4.72) % 4.78
            c, low = (1.9 * r / 2.6 if r < 2.6 else r - 0.7), 0.06 if y < 9.4 else 0.0
        if y < 0 and t >= T_GUESS:                       # hanging over the edge, thinking it over
            u = TOP + 0.012 + 0.006 * S(t * 2.6)
        elif c < 1.9:
            u = lerp(low, TOP, c / 1.9)
        elif c < 2.5:
            u = TOP + 0.012 * smooth((c - 1.9) / 0.6)
        else:
            k = c - 2.5
            u = TOP + 0.012 + 0.196 * min(1.0, k / 0.62) ** 2 + (0.36 * (k - 0.62) if k > 0.62 else 0.0)
        p, a = on_wheels(min(0.965, u))
        O["cart"].matrix_basis = T(p + V((0, 0, 0.0))) @ R(-a, 4, "Y")
        fall = 2.5 < c < 3.5 and not (y < 0 and t >= T_GUESS)
        hang = y < 0 and t >= T_GUESS
        for i, q in enumerate((O["a"], O["b"])):
            v = 2.7 + 0.2 * S(t * 23 + i) if fall else 0.35
            q.set((0.20 - 0.42 * i, 0, 0.16), PI / 2 - (0.75 if not fall else 0.45), sit=0.0, legs=(0.0, 0.0), armL=(v, 0.25), armR=(v, 0.25), mouth="o" if fall and i == 0 else "laugh" if fall else "flat" if hang else "smile", brow=0.8 if (hang or fall) else 0.2, t=t, arrow=(i == 0), look=(0.0, -0.25 if hang else 0.0))
        return {"pts": {"p": (-0.2, -0.5, 2.9)}, "g": t - T_GUESS, "y": y}
    if w == "dentro":
        a, f, b = t - T_SEAT, t - T_FALL, t - T_BACK
        k = loose(t, T_FALL + 0.4, 9.0) if b < 0 else loose(t, T_BACK - 3.0, 4.6)
        falling = (0.4 < f and b < 0) or (0 <= b < 1.6)
        z0 = 0.05
        O["seat"].location = (0, 0, z0 - (0.10 * smooth((f - 0.3) / 0.5) if b < 0 else 0.10 * (1 - smooth((b - 1.5) / 0.15))))
        sh = 0.012 * S(t * 31) if falling else 0.0
        me = O["me"]
        me.set((sh, 0.05, z0 - 0.02 + 0.05 * max(0.0, k) - 0.03 * max(0.0, -k)), 0.0, sit=1.0, armL=(0.0, 2.5) if falling else (0.25, 0.25), armR=(0.0, 2.5) if falling else (0.25, 0.25), mouth="o" if falling else "smile", brow=0.9 if falling else 0.1, t=t, arrow=False)
        show(me.torso, False)
        zs, zg = 0.245 + 0.050 * k, 0.090 + 0.062 * k + 0.004 * S(t * 6) * abs(k)
        put(O["st"], (0.0, -0.02, zs), (0, 0.22 * k * S(t * 3.1), 0), 1.0)
        O["gut"].location = (0, -0.02, zg)
        O["gut"].rotation_euler = (0, 0.10 * k * S(t * 2.3), 0)
        for i, (o, x) in enumerate(O["thr"]):
            zb = zg + 0.06
            bow = 0.045 * max(0.0, k)
            retube(o, [(x + bow * S(PI * j / 6) * (1 if i != 1 else -1), 0.05, lerp(0.35, zb, j / 6)) for j in range(7)])
        for i, o in enumerate(O["up"]):
            on = pop(a, 1.6 + 0.12 * i, 0.3) if f < 0.4 else max(0.0, 1 - (f - 0.4) / 0.25)
            if b >= 0:
                on = pop(b, 1.6, 0.25)
            put(o, ((-1 if i == 0 else 1) * 0.86, -0.72, 0.44 + 0.05 * S(t * 5)), None, on)
        for i, o in enumerate(O["wind"]):
            r = random.Random(i)
            put(o, (r.uniform(-1.5, 1.5), 1.2, 0.2 + 4.2 * ((r.random() + 1.3 * t) % 1)), None, 1.0 if falling else 0.0)
        return {"pts": {"s": (0.98, -0.6, 0.36), "v": (0.92, -0.6, 1.62)}, "a": a, "f": f, "b": b, "falling": falling}
    if w == "torre":
        a = t - T_TOWER
        c = a - 1.7
        H = 1.85
        if c < 0:
            z, kg = H, 45
        elif c < 2.0:
            z, kg = H - 1.45 * (c / 2.0) ** 2, 0
        elif c < 2.8:
            q = (c - 2.0) / 0.8
            z, kg = 0.40 - 0.24 * (1 - (1 - q) ** 2), 80
        else:
            z, kg = 0.16, 45
        O["ride"].location = (0.02, 0.0, z)
        fl = 0.0 < c < 2.0
        O["t"].set((0, -0.02, 0.075 + (0.05 * smooth(c / 0.5) if fl else 0.0)), 0.0, sit=1.0, armL=(2.6, 0.3) if fl else (0.3, 0.2), armR=(2.6, 0.3) if fl else (0.3, 0.2), mouth="o" if fl else "flat" if 2.0 <= c < 2.8 else "smile", brow=0.8 if fl else 0.0, t=t, arrow=False, squash=0.92 if 2.0 <= c < 2.8 else 1.0)
        for i, o in enumerate(O["w2"]):
            r = random.Random(50 + i)
            put(o, (r.uniform(-1.4, 1.4), 0.9, 0.2 + 3.6 * ((r.random() + 1.1 * t) % 1)), None, 1.0 if fl else 0.0)
        return {"pts": {"b": (-0.80, -0.5, z + 0.26)}, "kg": kg, "c": c}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "montanha":
        if row["y"] > 0:
            return ("ONDE FOI O SEU?", None, GOLD, INK, 60)
        if row["g"] > 0:
            return (["SÃO BORBOLETAS?", "É SÓ MEDO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 60)
        return ("SUBINDO…", None, CREAM, INK) if t < 2.5 else ("AAAAAH!", None, RED, CREAM)
    if w == "dentro":
        return ("TUDO SOLTO!", None, RED, CREAM, 64) if row["falling"] else ("TUDO NO LUGAR", None, TEAL, CREAM, 60)
    return (f"{row['kg']} KG", "NA BALANÇA DO BANCO", RED if row["kg"] != 45 else CREAM, CREAM if row["kg"] != 45 else INK)


EP = dict(
    end=END, title=("DE ONDE VEM O", "FRIOZINHO NA BARRIGA?"), counter=counter, fstop=3.3,
    shots=[(0, "montanha", (-0.55, 0, 1.60), 4.5, -6, 8), (2.4, "montanha", (0.0, 0, 1.65), 4.6, 0, 8), (T_GUESS, "montanha", (0.15, 0, 1.60), 4.6, 4, 8), (T_GUESS, "montanha", (0.10, 0, 2.12), 3.2, 8, 6, "cut"), (T_SEAT, "montanha", (0.10, 0, 2.12), 2.9, -4, 6), (T_SEAT, "dentro", (0, 0, 1.58), 4.9, -4, 5, "cut"), (T_FALL, "dentro", (0, 0, 1.52), 4.5, 3, 5), (T_FALL + 1.0, "dentro", (0, 0, 1.58), 4.7, 0, 4), (T_TOWER, "dentro", (0, 0, 1.52), 4.4, -4, 5),
           (T_TOWER, "torre", (0.05, 0, 1.75), 4.6, -5, 5, "cut"), (T_BACK, "torre", (0.05, 0, 1.45), 4.2, 4, 7), (T_BACK, "dentro", (0, 0, 1.54), 4.6, 4, 5, "cut"), (T_ASK, "dentro", (0, 0, 1.58), 4.8, -3, 5), (T_ASK, "montanha", (-0.30, 0, 1.60), 4.6, 5, 8, "cut"), (T_CARD - 0.1, "montanha", (0.15, 0, 1.60), 4.6, -3, 8), (T_CARD + 1.2, "montanha", (0, 0, 1.0), 7.6, -3, 8)],
    caps=[(0.0, "LÁ NO ALTO… E DE REPENTE:"), (2.5, "A BARRIGA FICOU PRA TRÁS", GOLD, INK), (T_GUESS, "O QUE É ESSE FRIOZINHO?"), (T_SEAT, "OLHA A SUA BARRIGA POR DENTRO"), (T_SEAT + 1.7, "O BANCO TE EMPURRA PRA CIMA", GOLD, INK), (T_SEAT + 3.4, "E TUDO FICA APOIADO"), (T_FALL, "NA DESCIDA, O BANCO FOGE", RED, CREAM), (T_FALL + 1.9, "ESTÔMAGO E INTESTINO BOIAM"), (T_FALL + 3.8, "POR UM INSTANTE, NADA OS SEGURA", GOLD, INK), (T_TOWER, "PÕE UMA BALANÇA NO BANCO…"), (T_TOWER + 1.8, "CAINDO, ELA MARCA ZERO!", RED, CREAM), (T_TOWER + 3.9, "NA FREADA, MARCA A MAIS", GOLD, INK), (T_TOWER + 5.2, "O SEU PESO VOLTOU"), (T_BACK, "O CORPO SENTE ISSO TUDO SOLTO"), (T_BACK + 1.7, "PLOFT. CADA UM NO SEU LUGAR", GOLD, INK), (T_BACK + 3.6, "OS DETALHES? AINDA SE ESTUDA"), (T_ASK, "MONTANHA-RUSSA? LOMBADA? AVIÃO?"), (T_ASK + 1.9, "ONDE FOI O SEU PIOR FRIOZINHO?", GOLD, INK)],
    tags=[(T_SEAT + 1.8, T_FALL + 0.4, "s", "BANCO", TEAL, CREAM, 0, 34), (T_FALL + 2.0, T_TOWER, "v", "BOIANDO!", RED, CREAM, 0, 34)],
    card=(T_CARD, [(RED, "O BANCO FOGE", "e nada te segura por um instante"), (GOLD, "A BARRIGA BOIA", "estômago e intestino ficam soltos"), (TEAL, "BALANÇA: ZERO", "caindo, você não pesa no banco")], "PRÓXIMO: POR QUE A ARANHA NÃO GRUDA NA TEIA?"),
    cues=[(0.1, "clink.wav", 0.25), (0.5, "clink.wav", 0.25), (0.9, "clink.wav", 0.25), (1.3, "clink.wav", 0.25), (1.7, "clink.wav", 0.25), (2.5, "slide-down.wav", 0.5), (2.7, "crowd_shout.wav", 0.25), (T_GUESS, "squeak.wav", 0.3), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_SEAT + 1.7, "ding.wav", 0.35), (T_FALL + 0.4, "slide-down.wav", 0.45), (T_FALL + 1.9, "boing.wav", 0.3), (T_FALL + 3.8, "sparkle.wav", 0.3), (T_TOWER + 1.7, "slide-down.wav", 0.45), (T_TOWER + 1.9, "ding.wav", 0.35), (T_TOWER + 3.7, "squeak.wav", 0.4), (T_TOWER + 4.5, "clonk.wav", 0.4), (T_BACK + 1.6, "splash.wav", 0.25), (T_BACK + 1.65, "clonk.wav", 0.4), (T_ASK, "clink.wav", 0.25), (T_ASK + 1.9, "slide-down.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

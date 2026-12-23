"""CuboLab EP77: "Estalar os dedos faz mal?". The doctor is a made-up cube person, not a likeness. Facts and sources: docs/explainer/SLATE3.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 41.5
T_DEN, T_MED, T_215, T_FIM, T_CARD = 6.6, 17.2, 26.6, 31.4, 36.6
CR = [0.35, 0.95, 1.55, 4.6, 5.2]                                # the cracks of the first shot
MCR = [1.2 + 0.40 * i for i in range(13)]                        # the doctor's left hand
POP = 5.0                                                        # the pop inside the finger, after T_DEN


def hit(t, ts, d=0.22):
    k = 0.0
    for q in ts:
        if q <= t < q + d:
            k = max(k, math.sin(PI * (t - q) / d))
    return k


class Vovo:
    def __init__(self, M, s):
        g = mat("greyh", (0.84, 0.83, 0.80))
        self.b = b = Boneco(M, mat("vsh", (0.62, 0.42, 0.66)), 1, g, mat("vpt", (0.40, 0.30, 0.46)), s=s, long_hair=False)
        gl = mat("vgl", (0.24, 0.18, 0.16), 0.3)
        for o in (ball("bun", (0, 0.06, 0.52), 0.135, g, 24), ring("g1", (-0.10, -0.222, 0.19), 0.082, 0.013, gl, (PI / 2, 0, 0)), ring("g2", (0.10, -0.222, 0.19), 0.082, 0.013, gl, (PI / 2, 0, 0)), box("g3", (0, -0.226, 0.20), (0.04, 0.012, 0.014), gl, 0.003)):
            o.parent = b.head
        o = lathe("skirt", [(0.16, 0.10), (0.21, 0.02), (0.27, -0.20), (0.25, -0.20)], mat("vsk", (0.40, 0.30, 0.46)), (0, 0, -0.02), 32)
        o.parent = b.body


def bone(name, m):
    """A finger bone 1.5 long, standing on z = 0, its lower head at 0."""
    return lathe(name, [(0, 0), (0.17, 0.015), (0.27, 0.07), (0.30, 0.16), (0.25, 0.28), (0.165, 0.42), (0.15, 0.75), (0.17, 1.08), (0.26, 1.24), (0.29, 1.36), (0.24, 1.46), (0.12, 1.50), (0, 1.50)], m, seg=44)


def build(st):
    M = st.M
    O = {}
    # ---- the sofa
    st.set("sala", 5.8, 4.4, (0.86, 0.76, 0.60), (0.24, 0.45, 0.50))
    so = mat("sofa", (0.82, 0.46, 0.30))
    box("s1", (0, 0.55, 0.42), (3.0, 1.0, 0.55), so, 0.10), box("s2", (0, 1.05, 1.05), (3.0, 0.32, 1.35), so, 0.12)
    for x in (-1.5, 1.5):
        box("s3", (x, 0.50, 0.66), (0.32, 1.10, 0.95), so, 0.12)
    O["you"] = Boneco(M, you=True, s=1.65)
    O["vo"] = Vovo(M, 1.55)
    O["st"] = [prism("crk", [(math.cos(k * PI / 8) * (0.20 if k % 2 else 0.34), math.sin(k * PI / 8) * (0.20 if k % 2 else 0.34)) for k in range(16)], 0.04, mat("crkm", (0.98, 0.76, 0.22), emit=(0.9, 0.55, 0.05), strength=0.35), bevel=0.008) for _ in range(2)]
    # ---- inside the finger
    st.set("dentro", 5.8, 4.4, (0.90, 0.72, 0.62), (0.26, 0.34, 0.50))
    sk, inn = mat("fskin", (0.88, 0.62, 0.47)), mat("finn", (0.78, 0.40, 0.38))

    def slab(name, w, h, d, m, y):
        pr = [(-w, 0), (w, 0), (w, h - w)] + [(w * math.cos(a), h - w + w * math.sin(a)) for a in [PI * k / 20 for k in range(1, 20)]] + [(-w, h - w)]
        return prism(name, pr, d, m, (0, y, 0), 0.05)
    O["fing"] = join("fing", [slab("fo", 0.98, 4.05, 0.62, sk, 0.42), slab("fi", 0.80, 3.86, 0.10, inn, 0.08)])
    O["fing"].location = (0, 0, 0.03)
    bn, cart = mat("bone", (0.95, 0.91, 0.82)), mat("cart", (0.62, 0.80, 0.88), 0.35)
    O["lo"] = join("lo", [bone("lob", bn), lathe("lc", [(0.292, 1.33), (0.315, 1.38), (0.265, 1.485), (0.13, 1.53), (0, 1.53), (0, 1.49)], cart, seg=44)])
    O["up"] = join("up", [bone("upb", bn), lathe("uc", [(0.305, 0.17), (0.315, 0.11), (0.285, 0.045), (0.175, -0.02), (0, -0.03), (0, 0.01)], cart, seg=44)])
    O["liq"] = blob("liq", (0, 0, 0), (0.50, 0.30, 0.34), glass("liqg", (0.42, 0.72, 0.94), 0.30), 40)
    O["bub"] = blob("bub", (0, 0, 0), (0.22, 0.20, 0.075), mat("bubm", (0.99, 0.97, 0.90), emit=(1, 0.92, 0.70), strength=0.55), 32)
    O["star"] = prism("cs", [(math.cos(k * PI / 9) * (0.62 if k % 2 else 0.95), math.sin(k * PI / 9) * (0.62 if k % 2 else 0.95)) for k in range(18)], 0.03, mat("crkm", (0.98, 0.76, 0.22), emit=(0.9, 0.55, 0.05), strength=0.35), bevel=0.008)
    ar = mat("arrm", (0.93, 0.36, 0.26))
    O["arr"] = prism("ar", [(-0.07, 0), (0.07, 0), (0.07, 0.42), (0.18, 0.42), (0, 0.68), (-0.18, 0.42), (-0.07, 0.42)], 0.10, ar, bevel=0.02)
    # ---- the doctor who tried it on himself
    st.set("medico", 5.8, 4.4, (0.80, 0.82, 0.84), (0.30, 0.54, 0.52))
    O["dh"] = tint("dhair", 0.0, True)
    wh = mat("coat", (0.95, 0.95, 0.94))
    O["doc"] = Boneco(M, wh, 0, O["dh"], mat("dpt", (0.30, 0.34, 0.44)), s=1.75)
    for o in (box("tie", (0, -0.116, 0.20), (0.07, 0.03, 0.26), mat("tie", (0.78, 0.24, 0.22)), 0.01), box("ct", (0, 0.0, -0.10), (0.40, 0.26, 0.22), wh, 0.04), box("pk", (0.10, -0.117, 0.22), (0.09, 0.02, 0.07), mat("pk", (0.80, 0.82, 0.84)), 0.008)):
        o.parent = O["doc"].body
    O["mst"] = copy(O["st"][0])
    # two plates with the bones of a hand
    pl, hb = mat("plate", (0.10, 0.17, 0.26), 0.35), mat("handb", (0.88, 0.94, 0.98), emit=(0.55, 0.72, 0.85), strength=0.45)
    O["xr"] = []
    for s in (-1, 1):
        p = [box("xp", (0, 0, 0), (1.06, 0.06, 1.42), pl, 0.04)]
        for k in range(4):                                      # four fingers: three little bones and a long one
            x, h = -0.27 + 0.18 * k, (0.40, 0.50, 0.48, 0.36)[k]
            z = -0.36
            for l in (0.34, 0.42 * h + 0.06, 0.28 * h + 0.05, 0.18 * h + 0.05):
                p.append(blob("xb", (x * s * (1 + 0.12 * (z + 0.36)), -0.045, z + l / 2), (0.040, 0.022, l / 2 * 0.94), hb, 14))
                z += l + 0.012
        q = blob("xt", (-0.42 * s, -0.045, -0.14), (0.042, 0.022, 0.20), hb, 14)
        q.rotation_euler = (0, -0.55 * s, 0)
        p.append(q)
        for k in range(5):
            p.append(ball("xw", ((-0.20 + 0.10 * k) * s, -0.04, -0.46 - 0.05 * (k % 2)), 0.055, hb, 12))
        O["xr"].append(join("xr", p))
    ok = mat("okm", (0.24, 0.66, 0.42), emit=(0.08, 0.40, 0.18), strength=0.4)
    O["ok"] = [prism("ok", [(-0.20, 0.02), (-0.13, 0.09), (-0.05, 0.01), (0.15, 0.21), (0.22, 0.14), (-0.05, -0.13)], 0.07, ok, bevel=0.012) for _ in (0, 1)]
    # ---- 215 people
    st.set("gente", 6.4, 5.4, (0.86, 0.74, 0.58), (0.56, 0.36, 0.30))
    rr = random.Random(5)
    kinds = []
    for k in range(6):
        sh = mat(f"g{k}", [(0.30, 0.58, 0.86), (0.93, 0.62, 0.26), (0.46, 0.68, 0.40), (0.86, 0.40, 0.40), (0.66, 0.52, 0.80), (0.92, 0.88, 0.78)][k])
        kinds.append(merge(f"gk{k}", [box("b", (0, 0, 0.30), (0.26, 0.16, 0.28), sh, 0.03), box("l", (0, 0, 0.08), (0.24, 0.14, 0.18), mat("gpt", (0.28, 0.32, 0.42)), 0.02), box("h", (0, 0, 0.58), (0.27, 0.25, 0.25), M["skin"][k % 4], 0.05), box("hr", (0, 0.01, 0.71), (0.285, 0.265, 0.08), M["hair"][k % 4], 0.025),
                                      box("e1", (-0.06, -0.125, 0.585), (0.045, 0.012, 0.07), M["eye"], 0.004), box("e2", (0.06, -0.125, 0.585), (0.045, 0.012, 0.07), M["eye"], 0.004)]))
    for r in range(18):
        box("stp", (0, -2.02 + 0.235 * r + 0.06, 0.03 + 0.095 * r), (4.5, 0.30, 0.19 * r + 0.06), mat("step", (0.80, 0.62, 0.42)), 0.01)
    O["ppl"] = []
    n = 0
    for r in range(18):
        for c in range(12):
            if n >= 215:
                break
            o = copy(kinds[rr.randrange(6)])
            O["ppl"].append((o, (c - 5.5) * 0.335 + 0.10 * (r % 2) + rr.uniform(-0.03, 0.03), -2.02 + 0.235 * r, r, rr.uniform(0, 6)))
            n += 1
    for o in kinds:
        o.location = (0, 0, -20)
    O["kinds"] = kinds
    # ---- the end
    st.set("fim", 5.8, 4.4, (0.86, 0.76, 0.60), (0.24, 0.45, 0.50))
    O["you5"] = Boneco(M, you=True, s=1.75)
    O["vo5"] = Vovo(M, 1.65)
    O["s5"] = [copy(O["st"][0]) for _ in range(2)]
    return O


def hands(a, k):
    """The pose of cracking your knuckles: both fists in front of the chest, a push at every crack."""
    return dict(armL=(1.45 + 0.22 * k, -0.42), armR=(1.45 + 0.22 * k, -0.42))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "sala":
        k = hit(t, CR)
        O["you"].set((-0.62, -0.50, 0.03), 0.12, **hands(t, k), mouth="laugh" if t > 0.3 else "smile", brow=0.6 * k, tilt=0.10 * k, t=t, arrow=True)
        sc = smooth((t - 0.9) / 0.4)
        ang = smooth((t - 2.3) / 0.3)
        O["vo"].b.set((0.72, -0.45, 0.03), -0.35 - 0.35 * ang, armL=(0.2 + 1.0 * ang * (0.7 + 0.3 * S(t * 11)), 0.15 + 0.25 * ang), armR=(0.2, 0.15 + 0.7 * ang), mouth="flat" if t < 0.9 else "o" if t < 2.3 or int(t * 5) % 2 else "sad", brow=0.8 * sc - 1.5 * ang, lean=0.10 * ang, tilt=-0.12 * k, eyes=1 - 0.8 * k, t=t if k < 0.05 else None, arrow=False)
        for i, o in enumerate(O["st"]):
            h = O["you"].hand(i).translation
            put(o, (h.x, h.y + 0.10, h.z + 0.02), (0, 0.5 * i, 0), (0.55 + 0.45 * k) * (k > 0.02) * 0.85)
        return {"pts": {"cr": (0.02, -0.9, 2.35), "v": (0.62, -0.6, 2.52)}, "n": sum(q <= t for q in CR), "a": t}
    if w == "dentro":
        a = t - T_DEN
        pull = smooth((a - 2.6) / 2.2) * 0.55
        snap = smooth((a - POP) / 0.10)
        gap = 0.10 * pull + 0.21 * snap - 0.10 * smooth((a - 8.6) / 1.2) * snap
        sh = 0.03 * S(a * 60) * snap * max(0.0, 1 - (a - POP) / 0.5)
        lo = 0.42
        put(O["lo"], (sh, -0.12, lo))
        put(O["up"], (sh, -0.12, lo + 1.56 + gap))
        O["fing"].scale = (1 - 0.015 * pull, 1, 1 + 0.30 * gap)
        zc = lo + 1.545 + gap / 2
        O["liq"].location, O["liq"].scale = (sh, -0.12, zc), (1 - 0.10 * snap, 1, 1 + 0.9 * gap)
        b = snap * (1 - 0.55 * smooth((a - 8.6) / 1.4))
        put(O["bub"], (sh, -0.16, zc), s=(b, b, b * (0.8 + 1.0 * gap / 0.25)) if b > 0.01 else 0.0)
        put(O["star"], (0, 0.70, zc), (0, 0.1 * S(a * 20), 0), 1.55 * snap * max(0.0, 1 - (a - POP) / 1.0))
        put(O["arr"], (1.22, -0.2, 2.55 + 0.16 * abs(S(a * 4))), s=1.25 if 2.4 < a < POP + 0.1 else 0.0)
        return {"pts": {"o": (0.52, -0.4, 1.25), "j": (-0.88, -0.4, zc), "b": (0.86, -0.4, zc), "hic": (0, -0.4, zc + 0.95)}, "a": a, "snap": snap}
    if w == "medico":
        a = t - T_MED
        k = hit(a, MCR)
        yr = min(60.0, 60 * max(0.0, (a - 1.2) / 5.0))
        gr = smooth(yr / 55)
        for o in O["doc"].hair + O["doc"].brow:
            o.color = (*[lerp(p, q, gr) for p, q in zip((0.22, 0.12, 0.07), (0.88, 0.87, 0.84))], 1)
        show_ = smooth((a - 6.4) / 0.5)
        O["doc"].set((0, -0.15 + 0.25 * show_, 0.03), 0.0, armL=(0.25, 0.55 + 0.45 * show_), armR=(1.30 * (1 - show_) + 0.25 * show_ + 0.25 * k, lerp(0.35, 1.0, show_)), mouth="smile" if a > 6.4 else "flat" if k < 0.1 else "o", brow=0.7 if a > 6.4 else 0.3 * k, look=(0.22 * (1 - show_) * (a > 1), -0.05), t=t, arrow=False)
        h = O["doc"].hand(1).translation
        put(O["mst"], (h.x + 0.05, h.y - 0.35, h.z + 0.12), (0, a, 0), 0.85 * k if a < 6.4 else 0.0)
        for i, (o, c) in enumerate(zip(O["xr"], O["ok"])):
            s = 1 if i else -1
            p = pop(a, 6.6 + 0.35 * i, 0.4)
            put(o, (s * 1.10, -0.55, 1.05), (0, 0, -s * 0.12), 0.92 * p)
            put(c, (s * 1.10, -0.72, 0.38), s=1.25 * pop(a, 7.7 + 0.3 * i, 0.3))
        return {"pts": {"l": (1.02, -0.6, 2.28 if a < 6.4 else 1.98), "r": (-1.02, -0.6, 2.28 if a < 6.4 else 1.98)}, "yr": yr, "a": a}
    if w == "gente":
        a = t - T_215
        for o in O["kinds"]:
            put(o, (0, 0, -20))
        n = 0
        for i, (o, x, y, r, ph) in enumerate(O["ppl"]):
            t0 = 0.05 + 0.0085 * i
            u = min(1.0, max(0.0, (a - t0) / 0.25))
            n += u > 0.5
            put(o, (x, y, 0.06 + 0.19 * r + 0.8 * (1 - u) + 0.05 * abs(S(a * 5 + ph)) * (a > 2.4)), (0, 0, 0.25 * S(ph + a)), 1.0 if u > 0 else 0.0)
        return {"pts": {}, "n": n, "a": a}
    if w == "fim":
        a = t - T_FIM
        k1, k2 = hit(a, [0.5, 1.0]), hit(a, [2.5, 3.1, 3.6], 0.25)
        O["you5"].set((-0.62, -0.45, 0.03), 0.25, **(hands(a, k1) if a < 1.7 else dict(armL=(0.3, 0.2), armR=(0.3, 0.2))), mouth="laugh" if a < 1.9 else "o", brow=0.9 * (a > 1.9), look=(0.35 * (a > 1.7), 0.0), t=t, arrow=True)
        O["vo5"].b.set((0.72, -0.45, 0.03), -0.25, **(hands(a, k2) if a > 1.9 else dict(armL=(0.2, 0.7), armR=(0.2, 0.7))), mouth="flat" if a < 1.9 else "laugh", brow=-0.5 if a < 1.5 else 0.6, eyes=1.0 if k2 < 0.1 else 0.3, t=t, arrow=False)
        for o, b, k in ((O["s5"][0], O["you5"], k1), (O["s5"][1], O["vo5"].b, k2)):
            h = (b.hand(0).translation + b.hand(1).translation) / 2
            put(o, (h.x, h.y - 0.02, h.z), (0, a, 0), 0.8 * k)
        return {"pts": {"a": (0.05, -0.9, 2.45), "b2": (0.72, -0.9, 2.62)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "sala":
        return (f"ESTALOS: {row['n']}", None, GOLD, INK)
    if w == "dentro":
        a = row["a"]
        if a < 2.4:
            return ("NÃO É OSSO QUEBRANDO", None, RED, CREAM, 58) if a > 1.1 else ("DENTRO DO DEDO", None)
        if a < POP:
            return ("PUXANDO…", None)
        return ("CREC!", "EM MENOS DE 0,31 SEGUNDO", GOLD, INK, 80)
    if w == "medico":
        return (f"{row['yr']:.0f} ANO" + ("" if round(row['yr']) == 1 else "S"), "ESTALANDO SÓ A MÃO ESQUERDA", CREAM, INK, 80) if row["a"] < 6.4 else ("ARTRITE: NENHUMA", "NEM NA ESQUERDA, NEM NA DIREITA", TEAL, CREAM)
    if w == "gente":
        return (f"{row['n']} PESSOAS", None) if row["a"] < 2.4 else ("215 PESSOAS: NADA", None, TEAL, CREAM)
    return ("SEM SINAL DE ARTRITE", None, TEAL, CREAM, 56) if row["a"] < 2.0 else ("VOVÓ?!", None, GOLD, INK)


EP = dict(
    end=END, title=("ESTALAR OS DEDOS", "FAZ MAL?"), counter=counter, fstop=3.2,
    shots=[(0, "sala", (0.05, 0, 1.50), 5.6, -4, 6), (T_DEN, "sala", (0.05, 0, 1.50), 5.2, 4, 6), (T_DEN, "dentro", (0, 0, 2.30), 7.0, -6, 4, "cut"), (T_DEN + 3.8, "dentro", (0, 0, 2.15), 5.2, 0, 4), (T_MED, "dentro", (0, 0, 2.15), 4.9, 6, 4),
           (T_MED, "medico", (0.05, 0, 1.50), 5.7, 4, 6, "cut"), (T_MED + 6.3, "medico", (0.02, 0, 1.50), 5.5, 0, 6), (T_215, "medico", (0.0, 0, 1.45), 6.1, -3, 6), (T_215, "gente", (0.02, 0, 2.15), 7.6, -4, 9, "cut"), (T_FIM, "gente", (0.02, 0, 2.15), 7.2, 4, 9),
           (T_FIM, "fim", (0.05, 0, 1.50), 5.7, -4, 6, "cut"), (T_CARD - 0.1, "fim", (0.05, 0, 1.50), 5.5, 3, 6), (T_CARD + 1.2, "fim", (0.05, 0, 0.75), 8.4, 0, 6)],
    caps=[(0.0, "CREC, CREC, CREC…"), (2.3, "\"PARA! ISSO DÁ ARTRITE!\"", RED, CREAM), (4.5, "SERÁ QUE DÁ MESMO?"), (T_DEN, "O QUE É QUE FAZ CREC?"), (T_DEN + 2.5, "OS OSSOS SE AFASTAM UM POUCO"), (T_DEN + POP, "…E ABRE UM VAZIO COM GÁS DENTRO", GOLD, INK), (T_DEN + 8.4, "VISTO POR RESSONÂNCIA, EM 2015"), (T_MED, "E A ARTRITE? UM MÉDICO TESTOU"), (T_MED + 2.6, "TODO DIA. SÓ A MÃO ESQUERDA", GOLD, INK), (T_MED + 6.4, "UNS 60 ANOS DEPOIS: MÃOS IGUAIS", TEAL, CREAM),
          (T_215, "MAS É UMA PESSOA SÓ, NÉ?"), (T_215 + 2.4, "EM 2011 OLHARAM 215. NADA TAMBÉM", TEAL, CREAM), (T_FIM, "VIU, VÓ?"), (T_FIM + 2.4, "MANDA PRA QUEM ESTALA TUDO", GOLD, INK)],
    tags=[*[(q, q + 0.34, "cr", "CREC!", RED, CREAM, 0, 46) for q in CR], (T_DEN + 0.6, T_DEN + POP, "o", "OSSO", CREAM, INK, 0, 34), (T_DEN + 0.9, T_DEN + POP, "j", "LÍQUIDO", TEAL, CREAM, 0, 32), (T_DEN + POP + 0.5, T_MED, "b", "GÁS", GOLD, INK, 0, 36), (T_DEN + POP, T_DEN + POP + 1.0, "hic", "CREC!", RED, CREAM, 0, 64),
          (T_MED + 0.6, T_215, "l", "ESQUERDA", GOLD, INK, 0, 32), (T_MED + 0.6, T_215, "r", "DIREITA", CREAM, INK, 0, 32), *[(T_FIM + q, T_FIM + q + 0.36, "a", "CREC!", RED, CREAM, 0, 42) for q in (0.5, 1.0)], *[(T_FIM + q, T_FIM + q + 0.36, "b2", "CREC!", RED, CREAM, 0, 42) for q in (2.5, 3.1, 3.6)]],
    card=(T_CARD, [(GOLD, "É UM VAZIO COM GÁS SE ABRINDO", "no líquido da junta, não é o osso"), (TEAL, "60 ANOS NUMA MÃO SÓ", "o médico Donald Unger: nenhuma artrite"), (RED, "215 PESSOAS EM 2011", "também não acharam ligação")], "PRÓXIMO: O TEMPO PASSA MAIS RÁPIDO LÁ EM CIMA?"),
    cues=[*[(q, "clonk.wav", 0.6) for q in CR], (2.35, "boing.wav", 0.4), (T_DEN, "zip-up.wav", 0.35), (T_DEN + 2.6, "squeak.wav", 0.28), (T_DEN + POP, "clonk_big.wav", 0.7), (T_DEN + 8.4, "ding.wav", 0.4), *[(T_MED + q, "clonk.wav", 0.32) for q in MCR], (T_MED + 6.6, "puff.wav", 0.35), (T_MED + 6.95, "puff.wav", 0.35), (T_MED + 7.7, "ding.wav", 0.5), (T_MED + 8.0, "ding.wav", 0.5),
          (T_215, "crowd_walk.wav", 0.35), (T_215 + 2.4, "ding.wav", 0.55), *[(T_FIM + q, "clonk.wav", 0.55) for q in (0.5, 1.0, 2.5, 3.1, 3.6)], (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

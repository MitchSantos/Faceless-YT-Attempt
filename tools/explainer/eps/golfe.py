"""CuboLab EP82: "Por que a bola de golfe tem furinhos?" (they halve the drag). Facts and sources: docs/explainer/SLATE4.md."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, join, lathe, lerp, mat, pop, prism, put, ramp, show, smooth, text, tint, tube  # noqa: E402,F401

END = 41.5
T_HIT, T_WHY, T_TWO, T_DIM, T_END, T_CARD = 4.4, 10.8, 17.6, 25.8, 31.6, 36.6


def golf(name, m, n=0, depth=0.05, sub=6):
    """A ball of radius 1; n dimples spread evenly over it (0 = smooth)."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1.0)
    o = bpy.context.object
    o.name, me = name, o.data
    if n:
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        k = np.arange(n) + 0.5
        ph, th = np.arccos(1 - 2 * k / n), PI * (1 + 5 ** 0.5) * k
        P = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
        near = np.concatenate([(q @ P.T).max(1) for q in np.array_split(co, 40)])
        d = np.arccos(np.clip(near, -1, 1)) / (1.52 / math.sqrt(n))
        co *= (1 - depth * np.maximum(0, 1 - d * d) ** 0.7)[:, None]
        me.vertices.foreach_set("co", co.ravel())
        me.update()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    return o


def stream(j, up, late, n=44):
    """One ribbon of air round a ball of radius 0.55 at the origin. late: it lets go behind the ball, not at the top."""
    r = 0.60 + 0.115 * j
    end = math.radians(128 if late else 84)
    pts = [(-1.62, up * (0.10 + 0.17 * j)), (-1.05, up * (0.12 + 0.18 * j))]
    pts += [(-r * math.cos(a), up * r * math.sin(a)) for a in [math.radians(38) + (end - math.radians(38)) * k / 5 for k in range(6)]]
    x, z = pts[-1]
    if late:
        pts += [(x + 0.32, up * (0.20 + 0.15 * j)), (x + 0.75, up * (0.16 + 0.15 * j)), (1.62, up * (0.16 + 0.15 * j))]
    else:
        pts += [(x + 0.40, z * 1.06), (x + 0.9, z * 1.05), (1.62, z * 1.03)]
    return bez([(a, 0.0, b) for a, b in pts], n)


def build(st):
    M = st.M
    O = {}
    white, tee = mat("gball", (0.94, 0.94, 0.92), 0.28), mat("tee", (0.80, 0.50, 0.24))
    # ---- the course: two lanes, two balls, one hit
    st.set("campo", 4.6, 17.0, (0.36, 0.56, 0.26), (0.46, 0.68, 0.82))
    lane = mat("lane", (0.47, 0.67, 0.33))
    for x in (-0.95, 0.95):
        box("lane", (x, 0.2, 0.012), (1.15, 15.6, 0.02), lane, 0.01)
    for k in range(7):
        box("stripe", (0, -5.2 + 2.0 * k, 0.026), (4.0, 0.05, 0.01), M["white"], 0.004)
    O["ball"] = [golf("b0", white), golf("b1", white, 180, 0.075)]
    for x in (-0.95, 0.95):
        lathe("tee", [(0.0, 0.0), (0.05, 0.0), (0.05, 0.22), (0.17, 0.34), (0.001, 0.30)], tee, (x, -6.6, 0), seg=24)
    O["club"] = []
    steel, wood = mat("steel", (0.62, 0.64, 0.68), 0.25), mat("clubm", (0.16, 0.17, 0.22), 0.25)
    for x in (-0.95, 0.95):
        O["club"].append(join("club", [tube("cs", [(0, 0, 0), (0, 0, -3.35)], 0.045, steel), blob("ch", (0, 0.02, -3.42), (0.30, 0.19, 0.20), wood, 28), box("cf", (0, 0.17, -3.42), (0.34, 0.06, 0.26), steel, 0.02)], (x, -6.86, 3.98)))
    O["you"] = Boneco(M, you=True, s=1.45)
    O["flag"] = []
    for x, y, c, s in ((-0.95, 0.0, mat("fl0", (0.90, 0.32, 0.22)), "METADE"), (0.95, 6.6, mat("fl1", (0.98, 0.76, 0.22)), "2X")):
        O["flag"].append((join("flag", [tube("fp", [(0, 0, 0), (0, 0, 1.5)], 0.035, M["white"]), prism("fc", [(0.03, 1.48), (0.80, 1.24), (0.03, 0.98)], 0.04, c)], (x, y + 0.55, 0)), x, y))
    O["dots"] = [[ball("dt", (0, 0, 0), 0.055, mat(f"dt{k}", ((0.90, 0.32, 0.22), (0.98, 0.76, 0.22))[k]), 10) for _ in range(22)] for k in (0, 1)]
    O["dust"] = [ball("du", (0, 0, 0), 0.12, mat("dust", (0.80, 0.86, 0.66)), 12) for _ in range(12)]
    # ---- the wind: two balls, six ribbons each
    st.set("vento", 5.6, 4.4, (0.30, 0.38, 0.56), (0.20, 0.32, 0.52))
    O["wb"], O["rib"], O["run"], O["wake"], O["arw"] = [], [], [], [], []
    air, dot = mat("air", (0.50, 0.74, 0.94), 0.3), mat("adot", (0.92, 0.97, 1.0))
    wk, red = mat("wake", (0.72, 0.78, 0.88)), mat("arw", (0.92, 0.26, 0.20), 0.3)
    for k, z in ((0, 2.72), (1, 0.98)):
        O["wb"].append(join("wb", [golf("w%d" % k, white, 0 if k == 0 else 180, 0.075)], (0, 0, z)))
        paths = [stream(j, up, k) for j in range(3) for up in (1, -1)]
        O["rib"].append(join("rib", [tube("ri", p, 0.018, air) for p in paths], (0, -0.10, z)))
        O["run"].append(([[ball("rd", (0, 0, 0), 0.042, dot, 10) for _ in range(5)] for _ in paths], paths))
        O["wake"].append([ball("wk", (0, 0, 0), 0.115, wk, 14) for _ in range(13)])
        O["arw"].append(prism("arw", [(0, 0.075), (0.62, 0.075), (0.62, 0.19), (1.0, 0), (0.62, -0.19), (0.62, -0.075), (0, -0.075)], 0.12, red, (0, 0, 0), 0.025))
    # ---- how many
    st.set("conta", 5.6, 4.4, (0.42, 0.60, 0.30), (0.88, 0.62, 0.30))
    O["big"] = golf("big", white, 336, 0.030, 7)
    O["mini"] = Boneco(M, you=True, s=1.05)
    O["lens"] = join("lens", [cena.ring("lr", (0, 0, 0), 0.23, 0.035, M["dark"], (PI / 2, 0, 0)), tube("lh", [(0.16, 0, -0.17), (0.40, 0, -0.42)], 0.045, M["dark"])])
    # ---- the joke car
    st.set("carro", 5.8, 4.4, (0.50, 0.50, 0.54), (0.42, 0.62, 0.78))
    cr, dk = mat("carr", (0.86, 0.24, 0.18), 0.25), mat("dent", (0.60, 0.13, 0.10), 0.4)
    car = [prism("cb", [(-1.25, 0.28), (-1.25, 0.72), (-0.95, 0.82), (-0.62, 1.28), (0.42, 1.28), (0.78, 0.84), (1.22, 0.74), (1.25, 0.28)], 0.95, cr, bevel=0.09), prism("cw", [(-0.80, 0.85), (-0.54, 1.18), (-0.06, 1.18), (-0.06, 0.85)], 0.02, mat("cwin", (0.70, 0.86, 0.94), 0.15), (0, -0.485, 0), 0.005), prism("cw", [(0.02, 0.85), (0.02, 1.18), (0.37, 1.18), (0.61, 0.85)], 0.02, mat("cwin", (0.70, 0.86, 0.94), 0.15), (0, -0.485, 0), 0.005)]
    for x in range(-7, 8):
        for z in range(3):
            q = (x * 0.155 + 0.078 * (z % 2), 0.40 + 0.145 * z)
            if abs(q[0]) < 1.14 and min(math.hypot(q[0] - w, q[1] - 0.27) for w in (-0.76, 0.76)) > 0.36:
                car.append(blob("dn", (q[0], -0.473, q[1]), (0.052, 0.012, 0.052), dk, 14))
    car.append(ball("cl", (1.20, -0.36, 0.58), 0.08, mat("cl", (1.0, 0.92, 0.62), 0.2), 14))
    O["wh"] = []
    for x in (-0.76, 0.76):
        for y in (-0.44, 0.44):
            w = join("wh", [cyl("wt", (0, 0, 0), 0.27, 0.18, M["dark"], rot=(PI / 2, 0, 0)), *[box("ws", (0.12 * math.cos(a), -0.095, 0.12 * math.sin(a)), (0.05, 0.02, 0.05), M["white"], 0.008) for a in (0.3, 1.9, 3.4, 5.0)]])
            w.parent = None
            w.location = (x, y, 0.27)
            car.append(w)
            O["wh"].append(w)
    O["car"] = join("car", car)
    O["drv"] = Boneco(M, you=True, s=1.55)
    O["puf"] = [ball("pf", (0, 0, 0), 0.10, M["white"], 12) for _ in range(8)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "campo":
        a = t - T_HIT
        pts = {}
        for k in (0, 1):
            x = (-0.95, 0.95)[k]
            dur, y1, pk = ((2.3, 0.0, 1.9), (3.9, 6.6, 3.0))[k]
            u = min(1.0, max(0.0, a / dur))
            y = lerp(-6.6, y1, u)
            z = 0.34 + 0.27 - 0.32 * u + pk * 4 * u * (1 - u)
            b = 0.10 * abs(S(9 * (a - dur))) * math.exp(-3 * (a - dur)) * 3 if a > dur else 0.0
            sq = 1.0 if a < 0 or a > 0.12 else 0.75
            put(O["ball"][k], (x, y, z + b), (-7 * max(0, min(a, dur)), 0, 0.5), (0.27, 0.27 * sq, 0.27))
            pts["b%d" % k] = (x, y, z + b + 0.42)
            for i, d in enumerate(O["dots"][k]):
                v = (i + 1) / 23
                put(d, (x, lerp(-6.6, y1, v), 0.61 - 0.32 * v + pk * 4 * v * (1 - v)), s=1.0 if u > v else 0.0)
            f, fx, fy = O["flag"][k]
            put(f, None, None, pop(a, dur + 0.05, 0.35))
            pts["f%d" % k] = (fx, fy + 0.55, 1.95)
            sw = -2.05 + 0.25 * S(t * 2.2 + 0.3 * k) * (a < -0.5) if a < -0.35 else lerp(-2.05, 0.0, ((a + 0.35) / 0.35) ** 2) if a < 0 else lerp(0.0, 1.15, smooth(a / 0.4))
            put(O["club"][k], None, (sw, 0, 0), 1.0 if a < 1.0 else 0.0)
        for i, d in enumerate(O["dust"]):
            k = i % 2
            dur, y1 = ((2.3, 0.0), (3.9, 6.6))[k]
            q = (a - dur) / 0.6
            put(d, ((-0.95, 0.95)[k] + 0.5 * q * C(i * 1.05), y1 + 0.5 * q * S(i * 1.05), 0.1 + 0.35 * q), s=max(0.0, 1.3 * S(PI * q)) if 0 < q < 1 else 0.0)
        lk = 0.55 * S(t * 2.1) if a < -0.4 else (-0.35 if a < 2.5 else 0.35) * 0.6
        O["you"].set((0, -5.6, 0.03), PI * smooth((a - 0.25) / 0.4), armL=(0.2 if a < 0 else 1.9, 0.5), armR=(0.2 if a < 0 else 1.9, 0.5), look=(lk, 0), mouth="smile" if a < 0 else "o", t=t, hop=0.10 * abs(S(t * 7)) * (2.3 < a < 3.0 or 3.9 < a < 4.8))
        return {"pts": pts, "a": a}
    if w == "vento":
        two = smooth((t - T_TWO + 0.1) / 0.5)
        pts = {}
        for k in (0, 1):
            z = (2.72, 0.98)[k]
            g = 1.0 if k == 0 else two
            put(O["wb"][k], (0.02 * S(t * 17 + k) * (1.6 - k), 0, z + 0.012 * S(t * 23)), (0, 0, 0.2), 0.55 * g)
            put(O["rib"][k], None, None, g if g > 0.02 else 0.0)
            lanes, paths = O["run"][k]
            for q, (ds, p) in enumerate(zip(lanes, paths)):
                for i, d in enumerate(ds):
                    u = (t * 0.55 + i / 5 + 0.13 * q) % 1.0
                    f = u * (len(p) - 1)
                    n = min(int(f), len(p) - 2)
                    c = p[n].lerp(p[n + 1], f - n)
                    put(d, (c.x, -0.14, z + c.z), s=g * min(1.0, 7 * u, 7 * (1 - u)) if g > 0.5 else 0.0)
            late = ramp(t, T_WHY + 2.0, T_WHY + 2.8) if k == 0 else ramp(t, T_TWO + 2.4, T_TWO + 3.0)
            wide = (0.42, 0.13)[k]
            for i, d in enumerate(O["wake"][k]):
                u = (t * 0.32 + i / 13) % 1.0
                an = t * (5 if i % 2 else -5) + i * 2.1
                put(d, (0.55 + 1.0 * u + 0.10 * C(an), 0.02, z + wide * S(i * 2.399) + (0.12, 0.05)[k] * S(an)), s=late * min(1.0, 6 * u, 6 * (1 - u)) * ((0.75, 1.0, 1.25)[i % 3] if k == 0 else 0.55))
            ga = pop(t, (T_WHY + 4.6, T_TWO + 5.0)[k], 0.35)
            q = 1 + 0.08 * S(t * 6)
            put(O["arw"][k], (0.60, -0.42, z), s=((0.86, 0.43)[k] * ga * q, ga, ga * (1.0, 0.8)[k]))
            pts["d%d" % k] = (0.95 if k == 0 else 0.86, -0.5, z)
            pts["n%d" % k] = (0, -0.5, z + 1.0)
        return {"pts": pts}
    if w == "conta":
        a = t - T_DIM
        put(O["big"], (0.0, 0.2, 1.62), (0.35, 0.0, 0.55 * a), 1.18 * pop(a, 0.0, 0.35))
        Y = O["mini"]
        Y.set((-0.92, -1.05, 0.03), 0.9, armR=(1.75, 0.0), armL=(0.3, 0.3), look=(0.15, 0.25), mouth="o" if a < 3 else "smile", t=t, arrow=True)
        h = Y.hand(1).translation
        put(O["lens"], (h.x + 0.12, h.y - 0.05, h.z + 0.18), (0, 0, 0.9))
        return {"pts": {"b": (0.0, -1.2, 2.95)}, "n": int(lerp(0, 500, smooth(a / 2.6))), "a": a}
    if w == "carro":
        a = t - T_END
        x = lerp(-3.4, 0.10, smooth(a / 0.9))
        O["car"].location = (x, 0, 0.02 + 0.012 * S(t * 31))
        O["car"].rotation_euler = (0, 0.05 * S(PI * min(1, max(0, (a - 0.7) / 0.5))), 0)
        for o in O["wh"]:
            o.rotation_euler = (0, (x + 3.4) / 0.27, 0)
        O["drv"].set((0.15, 1.05, 0.03), 0.0, armL=(2.6, 0.35), armR=(2.6, 0.35), mouth="laugh", look=(0.0, -0.1), t=t, hop=0.12 * abs(S(t * 6)) * (a > 1.0))
        for i, o in enumerate(O["puf"]):
            u = (t * 1.3 + i / 8) % 1.0
            put(o, (x - 1.35 - 0.7 * u, 0.1 * S(i * 3), 0.32 + 0.25 * u), s=(0.4 + u) * min(1, 6 * (1 - u)) * (a < 1.4))
        return {"pts": {"c": (0.1, -0.6, 1.62)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "campo":
        a = row["a"]
        if a < 0:
            return ("LISA  X  FURINHOS", None)
        return ("VOO…", None) if a < 2.3 else ("LISA: METADE", None, RED, CREAM) if a < 3.9 else ("FURINHOS: O DOBRO", None, GOLD, INK)
    if w == "vento":
        return ("FREIO DO AR: 100%", "BOLA LISA", RED, CREAM, 56) if t < T_TWO + 5.0 else ("CERCA DE METADE", "FREIO COM FURINHOS", TEAL, CREAM, 56)
    if w == "conta":
        n = row["n"]
        return (f"{n} FURINHOS" if n < 300 else "300 A 500 FURINHOS", None, CREAM if n < 300 else GOLD, INK, 56)
    return ("FURINHO EM TUDO?", None)


EP = dict(
    end=END, title=("POR QUE A BOLA DE", "GOLFE TEM FURINHOS?"), counter=counter, fstop=3.2,
    shots=[(0, "campo", (0, -6.3, 1.45), 4.6, -4, 9), (T_HIT - 0.6, "campo", (0, -6.3, 1.45), 4.4, 3, 9), (T_HIT + 1.1, "campo", (0, -1.6, 1.9), 9.6, 4, 27), (T_HIT + 3.4, "campo", (0, 1.2, 2.3), 11.4, 2, 29), (T_WHY, "campo", (0, 1.0, 2.3), 11.0, -3, 29),
           (T_WHY, "vento", (0.22, 0, 2.62), 4.9, -4, 4, "cut"), (T_TWO - 0.3, "vento", (0.22, 0, 2.62), 4.7, 3, 4), (T_TWO + 0.7, "vento", (0.10, 0, 2.02), 6.7, 2, 4), (T_DIM, "vento", (0.10, 0, 2.02), 6.5, -3, 4), (T_DIM, "conta", (0, 0, 1.62), 5.3, -4, 5, "cut"), (T_END, "conta", (0, 0, 1.62), 5.0, 5, 5),
           (T_END, "carro", (0, 0, 1.20), 5.6, -4, 6, "cut"), (T_CARD - 0.1, "carro", (0, 0, 1.20), 5.4, 3, 6), (T_CARD + 1.2, "carro", (0, 0, 0.55), 8.2, 3, 6)],
    caps=[(0.0, "MESMA TACADA, MESMA FORÇA"), (1.9, "QUAL VAI MAIS LONGE?", GOLD, INK), (T_HIT, "VAI!"), (T_HIT + 2.3, "A LISA CAI NA METADE", RED, CREAM), (T_HIT + 3.9, "A DE FURINHOS VAI O DOBRO", GOLD, INK), (T_WHY, "O AR PASSA GRUDADO NA BOLA"), (T_WHY + 2.0, "NA LISA, ELE SE SOLTA CEDO"), (T_WHY + 4.6, "O VAZIO ATRÁS PUXA A BOLA", RED, CREAM), (T_TWO, "OS FURINHOS AGITAM O AR"), (T_TWO + 2.4, "AÍ ELE GRUDA POR MAIS TEMPO"), (T_TWO + 5.0, "RASTRO MENOR, FREIO MENOR", TEAL, CREAM),
          (T_DIM, "QUANTOS FURINHOS?"), (T_DIM + 2.8, "CADA UM COM 0,25 mm DE FUNDURA", GOLD, INK), (T_END, "E SE O SEU CARRO TIVESSE FURINHOS?"), (T_END + 2.5, "VOCÊ ANDARIA NELE?", GOLD, INK)],
    tags=[(0.3, T_HIT, "b0", "LISA", RED, CREAM, -6, 40), (0.6, T_HIT, "b1", "FURINHOS", GOLD, INK, -6, 40), (T_HIT + 2.4, T_WHY, "f0", "METADE", RED, CREAM, 0, 38), (T_HIT + 4.0, T_WHY, "f1", "DOBRO", GOLD, INK, 0, 38), (T_WHY + 0.3, T_DIM, "n0", "LISA", RED, CREAM, 0, 36), (T_TWO + 0.6, T_DIM, "n1", "FURINHOS", GOLD, INK, 0, 36)],
    card=(T_CARD, [(RED, "BOLA LISA: METADE", "o ar se solta cedo e puxa pra trás"), (TEAL, "FURINHOS AGITAM O AR", "ele gruda mais e freia menos"), (GOLD, "300 A 500 POR BOLA", "cada um com cerca de 0,25 mm")], "PRÓXIMO: POR QUE SUA VOZ GRAVADA É ESTRANHA?"),
    cues=[(0.1, "puff.wav", 0.25), (1.9, "ding.wav", 0.4), (T_HIT - 0.35, "zip-up.wav", 0.35), (T_HIT, "clonk_big.wav", 0.6), (T_HIT + 0.2, "slide-down.wav", 0.25), (T_HIT + 2.3, "clonk.wav", 0.5), (T_HIT + 2.45, "boing.wav", 0.3), (T_HIT + 3.9, "clonk.wav", 0.5), (T_HIT + 4.0, "sparkle.wav", 0.5), (T_WHY, "puff.wav", 0.35), (T_WHY + 2.1, "puff.wav", 0.35), (T_WHY + 4.7, "slide-down.wav", 0.4), (T_TWO, "boing.wav", 0.35), (T_TWO + 2.5, "zip-up.wav", 0.35), (T_TWO + 5.1, "ding.wav", 0.5), (T_DIM, "puff.wav", 0.3), *[(T_DIM + 0.3 + 0.18 * i, "clink.wav", 0.2) for i in range(12)], (T_DIM + 2.8, "ding.wav", 0.45), (T_END + 0.1, "zip-up.wav", 0.35), (T_END + 0.85, "squeak.wav", 0.4), (T_END + 2.5, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

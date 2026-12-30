"""CuboLab EP69: "Por que a pimenta arde?" (nothing is hot: it trips the heat alarm). Facts and sources: docs/explainer/SLATE3.md."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, mesh, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_TEMP, T_LOCK, T_SCALE, T_BIRD, T_END, T_CARD = 4.6, 9.4, 18.4, 27.4, 32.4, 36.8
T_DROP, PS = 0.42, 1.0                                          # the pepper leaves his hand; its size


def pepper(name, m, stem, s=1.0, kind="long"):
    """A pepper standing on its tip side down, stem up, centred on its middle."""
    if kind == "long":
        pts = [(0.02, 0, 0.42), (0.03, 0, 0.20), (0.0, 0, -0.05), (-0.09, 0, -0.30), (-0.24, 0, -0.50)]
        b = tube("p", bez(pts, 27), 0.125, m, taper=[min(1.0, 0.72 + 0.10 * k) if k < 4 else 1.03 - 0.95 * (k / 27) ** 2.2 for k in range(28)], res=10)
        q = [b, ball("pt", (0.02, 0, 0.42), 0.092, m, 16), blob("pc", (0.02, 0, 0.455), (0.10, 0.10, 0.035), stem, 20), tube("ps", [(0.02, 0, 0.46), (0.04, 0, 0.58), (0.12, 0, 0.68)], 0.028, stem)]
    elif kind == "bell":
        q = [blob("p", (0.17 * math.cos(a), 0.17 * math.sin(a), 0), (0.22, 0.22, 0.36), m, 24) for a in (0.4, 0.4 + PI / 2, 0.4 + PI, 0.4 + 3 * PI / 2)]
        q += [blob("pc", (0, 0, 0.30), (0.12, 0.12, 0.05), stem, 20), tube("ps", [(0, 0, 0.30), (0.01, 0, 0.42), (0.07, 0, 0.52)], 0.04, stem)]
    else:                                                       # the little wrinkled monster
        q = [blob("p", (0, 0, 0.05), (0.25, 0.24, 0.30), m, 28)]
        for k in range(16):
            a, z = k * 2.4, 0.26 - 0.45 * k / 15
            r = 0.235 * math.sqrt(max(0.05, 1 - ((z - 0.05) / 0.33) ** 2))
            q.append(ball("pb", (r * math.cos(a), r * math.sin(a), z), 0.075, m, 14))
        q += [tube("pt", bez([(0, 0, -0.18), (0.02, 0, -0.34), (0.10, 0, -0.47)], 9), 0.07, m, taper=[1 - 0.085 * k for k in range(10)]), blob("pc", (0, 0, 0.34), (0.11, 0.11, 0.04), stem, 20), tube("ps", [(0, 0, 0.34), (0.02, 0, 0.45), (0.10, 0, 0.53)], 0.03, stem)]
    o = join(name, q)
    o.scale = (s, s, s)
    return o


def build(st):
    M = st.M
    O = {}
    red, green, stem = mat("pr", (0.84, 0.10, 0.07), 0.25), mat("pg", (0.24, 0.52, 0.16), 0.3), mat("pstem", (0.30, 0.46, 0.18))
    # ---- the bite
    st.set("morde", 5.6, 4.2, (0.86, 0.74, 0.58), (0.20, 0.42, 0.47))
    O["you"] = Boneco(M, you=True, s=2.35)
    O["pep"] = pepper("pep", red, stem, 1.55)
    st_ = mat("steam", (0.95, 0.95, 0.96))
    O["steam"] = [ball("stm", (0, 0, 0), 0.14, st_, 16) for _ in range(16)]
    O["sweat"] = [blob("sw", (0, 0, 0), (0.035, 0.03, 0.055), mat("sweat", (0.35, 0.66, 0.92), 0.15), 14) for _ in range(4)]
    # the thermometer: glass tube, red column, bulb in the mouth
    th = [tube("tg", [(0, 0, 0), (1.05, 0, 0)], 0.085, mat("tglass", (0.94, 0.95, 0.96), 0.2)), ball("tb", (0, 0, 0), 0.12, mat("tred", (0.85, 0.12, 0.10), 0.2), 20), box("tw", (0.60, -0.075, 0), (0.80, 0.03, 0.055), M["dark"], 0.01)]
    O["col"] = box("tc", (0.20, -0.095, 0), (0.40, 0.02, 0.05), mat("tred", (0.85, 0.12, 0.10), 0.2), 0.008)
    O["ther"] = join("ther", th + [O["col"]])
    # ---- the lock (a heat sensor) and the key (what is inside the pepper)
    st.set("trava", 5.6, 4.4, (0.84, 0.52, 0.48), (0.42, 0.24, 0.36))
    mem = mat("mem", (0.93, 0.66, 0.60))
    for x in range(-7, 8):
        for z, up in ((1.62, 1), (1.18, -1)):
            if abs(x) > 1:
                ball("lip", (x * 0.31, 0.1, z), 0.155, mem, 18)
        if abs(x) > 1:
            tube("lt", [(x * 0.31, 0.1, 1.60), (x * 0.31 + 0.03, 0.1, 1.40), (x * 0.31, 0.1, 1.20)], 0.035, mat("mem2", (0.80, 0.48, 0.46)))
    sen, sen2 = mat("sen", (0.95, 0.68, 0.18)), M["dark"]
    O["gate"] = []
    for sx in (-1, 1):
        g = join("gate", [box("ga", (sx * 0.24, 0, 0), (0.44, 0.62, 0.95), sen, 0.12)])
        O["gate"].append((g, sx))
    O["seat"] = join("seat", [box("se", (-0.33, 0, 0), (0.22, 0.60, 0.42), sen, 0.07), box("se", (0.33, 0, 0), (0.22, 0.60, 0.42), sen, 0.07)])
    kp = [ball("k", (0, 0, 0.12), 0.20, red, 24), box("k", (0, 0, -0.20), (0.22, 0.24, 0.46), red, 0.05), tube("k", bez([(0, 0, 0.26), (0.10, 0, 0.45), (-0.06, 0, 0.62), (0.08, 0, 0.80)], 20), 0.045, red)]
    for sx in (-1, 1):
        kp.append(ball("k", (sx * 0.075, -0.17, 0.16), 0.030, M["eye"], 12))
    kp.append(tube("k", [(-0.055, -0.19, 0.075), (0, -0.20, 0.052), (0.055, -0.19, 0.075)], 0.011, M["eye"]))
    O["key"] = join("key", kp)
    O["heat"] = join("heat", [lathe("fl", [(0.001, -0.24), (0.16, -0.18), (0.22, -0.02), (0.16, 0.14), (0.07, 0.30), (0.001, 0.46)], mat("fl", (0.98, 0.52, 0.12), emit=(1.0, 0.42, 0.06), strength=1.0, clay=0), seg=24), lathe("fl2", [(0.001, -0.20), (0.09, -0.15), (0.12, -0.04), (0.07, 0.09), (0.001, 0.20)], mat("fl2", (1.0, 0.86, 0.35), emit=(1.0, 0.80, 0.25), strength=1.4, clay=0), (0, -0.12, -0.02), seg=20)])
    O["bell"] = join("bell", [lathe("be", [(0.001, 0.30), (0.14, 0.28), (0.20, 0.10), (0.30, -0.10), (0.33, -0.14), (0.0, -0.14)], mat("bellm", (0.95, 0.70, 0.20), 0.25), seg=28), ball("bc", (0, 0, -0.19), 0.075, M["dark"], 16)])
    O["ion"] = [ball("ion", (0, 0, 0), 0.075, mat("ion", (0.36, 0.74, 0.95)), 16) for _ in range(16)]
    # ---- the scale of heat: four peppers on steps
    st.set("escala", 5.8, 4.8, (0.86, 0.76, 0.60), (0.26, 0.30, 0.48))
    O["pil"] = []
    for i, (x, kind, m, s) in enumerate(((-1.38, "bell", mat("pbell", (0.93, 0.62, 0.14), 0.25), 0.92), (0.0, "long", green, 1.05), (1.38, "x", mat("px", (0.70, 0.46, 0.10), 0.3), 1.05))):
        c = lathe("pil", [(0, 0), (0.52, 0), (0.52, 0.94), (0.46, 1.0), (0, 1.0)], (M["shelf"], M["shelf"], M["shelf"])[i], (x, 0, 0), seg=36)
        O["pil"].append((c, x, pepper("p%d" % i, m, stem, s, kind)))
    # ---- the bird
    st.set("ave", 5.6, 4.4, (0.52, 0.62, 0.34), (0.42, 0.64, 0.80))
    fe, fe2, be = mat("fe", (0.26, 0.50, 0.80)), mat("fe2", (0.95, 0.90, 0.78)), mat("beak", (0.95, 0.62, 0.16))
    bush = mat("bush", (0.28, 0.46, 0.22))
    tube("br", bez([(-2.4, 0.2, 1.10), (-1.0, 0.1, 1.18), (0.5, 0.1, 1.05), (2.6, 0.2, 1.22)], 30), 0.075, mat("bark", (0.42, 0.28, 0.17)))
    for i, (x, z) in enumerate(((-1.75, 1.36), (-0.75, 1.0), (1.62, 1.38), (0.95, 0.90), (1.95, 0.98), (-2.0, 0.92))):
        for q in (-1, 1):
            blob("lf", (x + 0.16 * q, 0.12, z), (0.22, 0.07, 0.11), bush, 20).rotation_euler = (0, 0.4 * q, 0)
    O["bp"] = [(pepper("bp", red, stem, 0.85), V((x, -0.05, 0.72))) for x in (0.62, 1.30, -1.45)]
    O["bird"] = join("bird", [blob("bb", (0, 0, 0), (0.36, 0.30, 0.34), fe, 32), blob("bt", (0.04, -0.12, -0.07), (0.27, 0.22, 0.25), fe2, 28), prism("bta", [(-0.30, 0.02), (-0.86, 0.16), (-0.84, -0.02), (-0.30, -0.12)], 0.12, fe, (0, 0, 0), 0.03)])
    O["bh"] = join("bh", [ball("bh", (0, 0, 0), 0.25, fe, 28), blob("bf", (0.09, -0.12, -0.03), (0.155, 0.14, 0.15), fe2, 24), ball("bey", (0.10, -0.232, 0.06), 0.042, M["eye"], 16), ball("beg", (0.09, -0.268, 0.078), 0.014, M["white"], 10)])
    O["bk"] = [lathe("bk", [(0.001, 0.0), (0.085, 0.0), (0.05, 0.13), (0.001, 0.22)], be, seg=20) for _ in range(2)]
    O["feet"] = join("feet", [tube("ft", [(x, 0, 0.0), (x, -0.02, -0.16)], 0.025, be) for x in (-0.09, 0.09)])
    O["seed"] = [blob("sd", (0, 0, 0), (0.05, 0.035, 0.06), mat("seed", (0.96, 0.86, 0.60)), 12) for _ in range(6)]
    O["spr"] = [join("spr", [tube("sp", [(0, 0, 0), (0, 0, 0.22)], 0.022, bush), blob("sl", (-0.09, 0, 0.25), (0.10, 0.04, 0.05), bush, 14), blob("sl", (0.09, 0, 0.25), (0.10, 0.04, 0.05), bush, 14)]) for _ in range(6)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "morde":
        end = t > T_END
        a = t - T_END if end else t
        hot = 0.0 if t < 0.5 else ramp(t, 0.5, 0.9) if t < T_TEMP else 1.0 if not end else 1 - ramp(a, 0.4, 1.4)
        temp = T_TEMP <= t < T_LOCK
        sh = 0.03 * hot * S(t * 47)
        bite = t < 0.45
        Y = O["you"]
        Y.set((sh, 0.1, 0.03), 0.10 * S(t * 23) * hot * (0.4 if temp else 1.0), armL=(0.35 + 1.5 * hot * (not temp), 0.35 * hot), armR=(1.55 if end else 0.3 if temp else 1.9, 0.35 * hot if end or temp else 0.30), mouth="o" if hot > 0.3 or bite else "smile", eyes=1.25 if hot > 0.3 else 1.0, brow=1.0 * hot, look=(0, 0.06 * hot), t=t if hot < 0.3 else 1.0, arrow=False)
        c = V((sh, 0.1, 0.03 + 0.85 * 2.35))
        if t < T_TEMP or temp:                                  # held to his mouth, then it falls out of his hand and lies on the table
            h, m_ = V(Y.hand(1).translation) + V((0, -0.24, 0.02)), V(Y.at((0.02, -0.27, 0.085)))
            ax = (h - m_).normalized()                          # from the tip to the stem
            xx = V((0, -1, 0)).cross(ax).normalized()
            Mh = cena.Matrix((xx, ax.cross(xx).normalized(), ax)).transposed().to_4x4()
            Mh.translation = m_ - Mh.to_3x3() @ V((-0.21, 0, -0.44)) * PS
            u = min(1.0, max(0.0, (t - T_DROP) / 0.36))
            lie = T((0.98, -0.62, 0.115 * PS + 0.02)) @ R(1.15, 4, "Z") @ R(PI / 2, 4, "X")
            q = Mh.to_quaternion().slerp(lie.to_quaternion(), smooth(u))
            a_, b_ = Mh.translation, lie.translation
            hop_ = 0.10 * S(PI * min(1.0, max(0.0, (t - T_DROP - 0.36) / 0.20)))
            show(O["pep"], True)
            O["pep"].matrix_basis = T((lerp(a_.x, b_.x, u), lerp(a_.y, b_.y, u), lerp(a_.z, b_.z, u * u) + hop_)) @ q.to_matrix().to_4x4() @ cena.Matrix.Scale(PS, 4)
        elif end:
            put(O["pep"], (0.50, -0.86, 0.80), (0, 0.10 * S(t * 2), 0), pop(a, 0.7, 0.35))
        for i, o in enumerate(O["steam"]):                      # steam out of both ears
            u = (t * 1.7 + i / 16 * 2) % 1.0
            sx = -1 if i % 2 else 1
            put(o, c + V((sx * (0.62 + 0.95 * u), 0.05 * S(i * 4), 0.10 + 0.55 * u * u + 0.10 * S(i * 2.3 + 6 * u))), s=(0.45 + 1.5 * u) * min(1, 6 * (1 - u)) * hot * (0.55 if temp else 1.0))
        for i, o in enumerate(O["sweat"]):
            u = (t * 0.7 + i * 0.31) % 1.0
            put(o, c + V(((-0.42, 0.40, -0.22, 0.30)[i], -0.60, 0.32 - 0.55 * u)), s=hot * min(1, 5 * u, 5 * (1 - u)) * 1.3)
        g = pop(t, T_TEMP + 0.3, 0.3) if temp else 0.0
        put(O["ther"], c + V((0.05, -0.64, -0.37)), (0, 0.22, 0.10), 1.25 * g)
        k = ramp(t, T_TEMP + 0.7, T_TEMP + 1.7)
        O["col"].scale = (0.2 + 0.8 * k, 1, 1)
        O["col"].location.x = 0.40 * (0.2 + 0.8 * k) / 2
        return {"pts": {"t": tuple(c + V((0.95, -0.7, -0.35)))}, "k": k, "temp": temp, "hot": hot}
    if w == "trava":
        a = t - T_LOCK
        fire = a < 3.8                                          # first real heat, then the trick
        op1 = smooth((a - 1.4) / 0.3) * (1 - smooth((a - 3.2) / 0.3))
        kk = smooth((a - 4.6) / 1.0)
        op2 = smooth((a - 5.7) / 0.25)
        op = max(op1, op2)
        for g, sx in O["gate"]:
            put(g, (sx * 0.17 * op, 0.05, 1.38))
        put(O["seat"], (0, 0.05, 2.02), s=1.0)
        put(O["heat"], (0.0, -0.05, lerp(3.35, 2.42, smooth((a - 0.5) / 0.9)) + 0.03 * S(t * 9)), s=(1.15 + 0.06 * S(t * 13)) * pop(a, 0.3, 0.3) * (1 - smooth((a - 3.0) / 0.4)))
        put(O["key"], (lerp(1.5, 0, kk), -0.03, lerp(3.2, 2.20, kk) + 0.25 * S(PI * kk) + 0.02 * S(t * 20) * op2), (0, 0.5 * (1 - kk), 0), pop(a, 3.9, 0.35))
        ring_ = max(op1 * (a > 1.6), op2)
        put(O["bell"], (-1.20, -0.2, 2.75), (0, 0.5 * S(t * 26) * ring_, 0), 1.0 + 0.12 * ring_)
        for i, o in enumerate(O["ion"]):
            u = (t * 0.9 + i / 16) % 1.0
            put(o, (0.05 * S(i * 3), -0.05, 2.0 - 1.75 * u) if op > 0.5 else (-1.2 + 0.16 * i, -0.2 + 0.1 * (i % 3), 2.05), s=min(1, 6 * u, 6 * (1 - u)) * (op > 0.5))
        return {"pts": {"g": (0, -0.3, 0.86), "b": (-1.20, -0.3, 3.22), "k": (0.0, -0.3, 3.12), "h": (0, -0.3, 3.05)}, "op1": op1, "op2": op2, "a": a}
    if w == "escala":
        a = t - T_SCALE
        H = []
        for i, (c, x, p) in enumerate(O["pil"]):
            k = smooth((a - (0.3, 1.9, 4.4)[i]) / (0.4, 0.6, 1.5)[i])
            h = (0.16, 0.24, 2.55)[i] * k + 0.05
            c.scale = (1, 1, h)
            c.location = (x, 0, 0.02)
            put(p, (x, 0, h + (0.40, 0.58, 0.47)[i] + 0.02 * S(t * 3 + i)), (0, 0, 0.5 * S(t * 0.8 + i)), pop(a, (0.1, 1.7, 4.0)[i], 0.35))
            H.append(h)
        v = 8000 * smooth((a - 1.9) / 0.8) if a < 4.2 else lerp(8000, 2693000, smooth((a - 4.4) / 1.9))
        return {"pts": {f"p{i}": (O["pil"][i][1], -0.45, H[i] + (0.98, 1.36, 1.10)[i]) for i in range(3)}, "v": int(v), "a": a}
    if w == "ave":
        a = t - T_BIRD
        pk = max(0.0, S(2 * PI * (a - 0.5) / 0.75)) if 0.5 < a < 2.75 else 0.0
        eaten = a > 2.6
        O["feet"].location = (0.02, -0.02, 1.32)
        put(O["bird"], (0, -0.02, 1.62), (0, 0.45 * pk, 0))
        hx, hz = 0.30 + 0.12 * pk, 1.98 - 0.38 * pk
        put(O["bh"], (hx, -0.06, hz), (0, 0.55 * pk, 0.10 * S(t * 1.7)))
        op = 0.35 * max(0.0, S(a * 9)) if 2.6 < a < 3.6 else 0.10
        for k, o in enumerate(O["bk"]):
            put(o, (hx + 0.20 * C(0.55 * pk), -0.10, hz - 0.02 - 0.14 * S(0.55 * pk)), (0, PI / 2 + 0.55 * pk + (op if k else -op), 0), 1.0)
        for i, (p, q) in enumerate(O["bp"]):
            put(p, q + V((0.02 * S(t * 2 + i), 0, 0.02 * S(t * 26) * (pk > 0.2 and i == 0))), (0, 0.06 * S(t * 2 + i), 0), 1.0 if i or not eaten else 0.0)
        for i, o in enumerate(O["seed"]):
            f = a - 3.0 - 0.09 * i
            x = -1.6 + 0.62 * i
            z = max(0.06, 1.35 - 4.0 * max(0, f) ** 2)
            fly = min(1.0, max(0.0, f / 0.58))
            put(o, (lerp(-0.2, x, fly), lerp(-0.1, -0.85, fly), z), s=1.0 if f > 0 and a < 4.0 + 0.06 * i else 0.0)
            put(O["spr"][i], (x, -0.85, 0.02), s=1.35 * pop(a, 4.0 + 0.06 * i, 0.35))
        return {"pts": {"b": (0.1, -0.3, 2.42)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "morde":
        if t < T_TEMP:
            return ("AAAAAI!", None, RED, CREAM) if t > 0.7 else ("SÓ UMA MORDIDA…", None)
        if row["temp"]:
            return (f"{lerp(25.0, 36.5, row['k']):.1f}".replace(".", ",") + " °C", "BOCA NORMAL" if row["k"] >= 1 else "MEDINDO…", TEAL if row["k"] >= 1 else CREAM, CREAM if row["k"] >= 1 else INK, 76)
        return ("ALARME FALSO", None, TEAL, CREAM)
    if w == "trava":
        return ("ALARME: QUENTE!", None, RED, CREAM) if max(row["op1"], row["op2"]) > 0.5 else ("SENSOR DE CALOR", None)
    if w == "escala":
        return (f"{row['v']:,}".replace(",", ".") + " SHU", "MEDIDA DE ARDOR", RED if row["v"] > 2000000 else CREAM, CREAM if row["v"] > 2000000 else INK, 70)
    return ("PRO PASSARINHO: 0 ARDOR", None, TEAL, CREAM)


EP = dict(
    end=END, title=("POR QUE A", "PIMENTA ARDE?"), counter=counter, fstop=3.2,
    shots=[(0, "morde", (0, 0, 1.70), 5.0, -5, 5), (0.7, "morde", (0, 0, 1.72), 4.9, -4, 5), (T_TEMP, "morde", (0, 0, 1.78), 6.2, 3, 5), (T_TEMP, "morde", (0.25, 0, 1.75), 4.9, 4, 4, "cut"), (T_LOCK, "morde", (0.25, 0, 1.75), 4.5, -2, 4),
           (T_LOCK, "trava", (0, 0, 1.95), 6.6, -5, 5, "cut"), (T_LOCK + 3.8, "trava", (0, 0, 1.95), 6.2, 2, 5), (T_SCALE, "trava", (0, 0, 1.95), 5.9, 6, 5), (T_SCALE, "escala", (0, 0, 1.35), 7.2, -4, 7, "cut"), (T_SCALE + 4.2, "escala", (0, 0, 1.45), 7.2, 0, 7), (T_SCALE + 6.0, "escala", (0, 0, 1.95), 8.0, 3, 7), (T_BIRD, "escala", (0, 0, 1.95), 7.8, 5, 7),
           (T_BIRD, "ave", (0.05, 0, 1.45), 6.0, -5, 6, "cut"), (T_END, "ave", (0, 0, 1.40), 5.9, 4, 6), (T_END, "morde", (0.1, 0, 1.75), 5.9, -4, 5, "cut"), (T_CARD - 0.1, "morde", (0.1, 0, 1.75), 5.7, 0, 5), (T_CARD + 1.2, "morde", (0.1, 0, 1.05), 8.6, 0, 5)],
    caps=[(0.0, "UMA MORDIDA…"), (0.7, "PEGANDO FOGO?!", RED, CREAM), (2.6, "SERÁ QUE ESTÁ QUENTE MESMO?"), (T_TEMP, "VAMOS MEDIR"), (T_TEMP + 1.8, "NÃO ESQUENTOU NADA", GOLD, INK), (T_LOCK, "A LÍNGUA TEM UM ALARME DE CALOR"), (T_LOCK + 1.6, "ELE DISPARA A UNS 43 °C", RED, CREAM), (T_LOCK + 3.8, "A PIMENTA TEM UMA CHAVE FALSA"), (T_LOCK + 5.8, "ENCAIXOU: O CÉREBRO LÊ “FOGO!”", RED, CREAM),
          (T_SCALE, "PIMENTÃO: ZERO"), (T_SCALE + 1.8, "JALAPEÑO: ATÉ 8 MIL"), (T_SCALE + 4.2, "RECORDE MUNDIAL, A PEPPER X", RED, CREAM), (T_SCALE + 7.0, "CERCA DE 340 VEZES O JALAPEÑO", GOLD, INK), (T_BIRD, "E O PASSARINHO? NEM SENTE"), (T_BIRD + 2.8, "ELE COME E ESPALHA A SEMENTE", TEAL, CREAM), (T_END, "ENTÃO NÃO É FOGO, É ALARME FALSO", TEAL, CREAM), (T_END + 2.4, "VOCÊ ENCARA PIMENTA?", GOLD, INK)],
    tags=[(T_LOCK + 0.4, T_LOCK + 3.2, "h", "43 °C", RED, CREAM, -14, 40), (T_LOCK + 4.2, T_SCALE, "k", "CAPSAICINA", GOLD, INK, -26, 34), (T_LOCK + 0.3, T_SCALE, "g", "SENSOR", CREAM, INK, 6, 34), (T_SCALE + 0.5, T_BIRD, "p0", "PIMENTÃO", CREAM, INK, 0, 32), (T_SCALE + 2.0, T_BIRD, "p1", "JALAPEÑO", CREAM, INK, 0, 32), (T_SCALE + 4.4, T_BIRD, "p2", "PEPPER X", RED, CREAM, 0, 32)],
    card=(T_CARD, [(RED, "É UM ALARME FALSO", "nada queima: a boca segue a 36,5 °C"), (GOLD, "O SENSOR DE 43 °C", "é enganado pela capsaicina"), (TEAL, "PASSARINHO NÃO SENTE", "e espalha as sementes por aí")], "PRÓXIMO: QUANTO DE VOCÊ É VAZIO?"),
    cues=[(0.35, "clonk.wav", 0.45), (0.75, "fire_roar.wav", 0.35), (0.9, "power-up.wav", 0.3), (2.6, "puff.wav", 0.35), (T_TEMP + 0.3, "squeak.wav", 0.4), (T_TEMP + 0.7, "zip-up.wav", 0.35), (T_TEMP + 1.8, "ding.wav", 0.5), (T_LOCK, "puff.wav", 0.35), (T_LOCK + 0.5, "slide-down.wav", 0.3), (T_LOCK + 1.5, "ding.wav", 0.6), (T_LOCK + 1.8, "ding.wav", 0.5), (T_LOCK + 2.1, "ding.wav", 0.4), (T_LOCK + 3.9, "boing.wav", 0.35), (T_LOCK + 5.6, "clonk.wav", 0.55), *[(T_LOCK + 5.8 + 0.3 * i, "ding.wav", 0.5 - 0.06 * i) for i in range(5)],
          (T_SCALE + 0.2, "boing.wav", 0.35), (T_SCALE + 1.8, "boing.wav", 0.4), (T_SCALE + 4.1, "boing.wav", 0.4), (T_SCALE + 4.4, "zip-up.wav", 0.5), (T_SCALE + 6.3, "clonk_big.wav", 0.5), (T_BIRD, "puff.wav", 0.3), *[(T_BIRD + 0.7 + 0.75 * i, "clonk.wav", 0.3) for i in range(3)], (T_BIRD + 2.8, "squeak.wav", 0.35), *[(T_BIRD + 4.0 + 0.09 * i, "clink.wav", 0.25) for i in range(6)], (T_END + 0.4, "puff.wav", 0.45), (T_END + 1.4, "sparkle.wav", 0.45), (T_END + 2.4, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

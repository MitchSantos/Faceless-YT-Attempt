"""CuboLab EP74: "16 amanheceres no mesmo dia?" (life on the space station). Facts and sources: docs/explainer/SLATE3.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_ORB, T_FALL, T_BALL, T_END, T_CARD = 6.4, 15.0, 20.6, 31.0, 36.8
LAP = 1.45                                                      # seconds of video for one lap in the first shot


def globe(name, M, r=1.0):
    """The Earth as a globe on nothing: sea, soft blobs of land, ice caps. Its own axis is z."""
    sea, land, ice = mat("sea", (0.16, 0.42, 0.66), 0.35), mat("land", (0.38, 0.58, 0.26)), mat("icecap", (0.94, 0.96, 0.97))
    rr = random.Random(4)
    p = [ball("g", (0, 0, 0), r, sea, 64)]
    for lat, lon, s, k in ((0.75, -1.7, 0.42, 1.2), (0.25, -1.45, 0.20, 0.8), (-0.25, -1.05, 0.36, 0.9), (0.15, 0.30, 0.40, 1.1), (-0.30, 0.45, 0.26, 0.8), (0.85, 0.35, 0.30, 1.1), (0.80, 1.25, 0.55, 1.4), (0.40, 1.40, 0.24, 0.8), (-0.42, 2.35, 0.27, 1.2)):
        for _ in range(4):
            la, lo = lat + rr.uniform(-0.13, 0.13), lon + rr.uniform(-0.2, 0.2) * k
            d = V((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)))
            q = blob("l", (0, 0, 0), (s * r * 0.62 * k, s * r * 0.62, 0.05 * r), land, 24)
            q.matrix_basis = T(d * r * 0.985) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
            p.append(q)
    for z in (1, -1):
        p.append(blob("i", (0, 0, z * r * 0.97), (0.34 * r, 0.34 * r, 0.05 * r), ice, 28))
    return join(name, p)


def station(M, s=1.0):
    wh, gold, pan = mat("stw", (0.90, 0.90, 0.88)), mat("stg", (0.86, 0.62, 0.24), 0.3), mat("stp", (0.16, 0.22, 0.44), 0.3)
    p = [cyl("m", (0, 0, 0), 0.10, 0.62, wh, 24, (0, PI / 2, 0)), cyl("m", (0, 0, 0), 0.085, 0.40, wh, 24, (PI / 2, 0, 0)), box("t", (0, 0, 0.13), (0.06, 1.70, 0.05), gold, 0.01), ball("m", (0.34, 0, 0), 0.10, wh, 20)]
    for y in (-0.72, -0.46, 0.46, 0.72):
        for x in (-0.30, 0.30):
            p.append(box("p", (x, y, 0.13), (0.46, 0.20, 0.014), pan, 0.004))
    o = join("station", p)
    return o


def build(st):
    M = st.M
    O = {}
    rr = random.Random(9)
    star = mat("star", (1, 1, 0.95), emit=(1.0, 0.95, 0.80), strength=1.6, clay=0)
    sunm = mat("sunm", (1.0, 0.86, 0.40), emit=(1.0, 0.74, 0.22), strength=2.4, clay=0)
    # ---- the window
    st.set("janela", 5.8, 4.4, (0.70, 0.72, 0.76), (0.50, 0.54, 0.60))
    O["sky"] = lathe("sky", [(0.001, 0), (1.42, 0)], tint("skyc", 0.9, False), (0, 0.80, 2.20), 72)
    O["sky"].rotation_euler = (PI / 2, 0, 0)
    O["fr"] = [ring("fr", (0, 0.20, 2.20), 1.42, 0.16, mat("frm", (0.90, 0.90, 0.88)), (PI / 2, 0, 0), 72)]
    for k in range(12):
        a = 2 * PI * k / 12
        ball("rv", (1.42 * math.cos(a), 0.05, 2.20 + 1.42 * math.sin(a)), 0.045, M["dark"], 14)
    # the wall round the window: a plate with a hole, made of a flat ring and corners
    cab = mat("cab", (0.80, 0.81, 0.82))
    n = 72
    vs, fs = [], []
    for k in range(n):
        a = 2 * PI * k / n
        c, s = math.cos(a), math.sin(a)
        q = 3.4 / max(abs(c), abs(s))
        vs += [(1.46 * c, 0.34, 2.2 + 1.46 * s), (q * c, 0.34, 2.2 + q * s)]
    for k in range(n):
        i, j = 2 * k, 2 * ((k + 1) % n)
        fs.append((i, j, j + 1, i + 1))
    mesh("plate", vs, fs, cab, smooth_shade=False)
    O["sun"] = ball("sun", (0, 0, 0), 0.23, sunm, 36)
    O["limb"] = lathe("limb", [(0.001, 0), (3.0, 0)], tint("limbc", 0.8, False), (0, 0.74, 0), 96)
    O["limb"].rotation_euler = (PI / 2, 0, 0)
    O["glow"] = lathe("glow", [(3.0, 0), (3.07, 0)], tint("glowc", 2.2, False), (0, 0.73, 0), 96)
    O["glow"].rotation_euler = (PI / 2, 0, 0)
    O["st1"] = []
    while len(O["st1"]) < 34:
        x, z = rr.uniform(-1.3, 1.3), rr.uniform(-1.3, 1.3)
        if math.hypot(x, z) < 1.3:
            O["st1"].append((ball("s1", (x, 0.77, 2.2 + z), rr.uniform(0.012, 0.024), star, 8), x, z))
    O["you"] = Boneco(M, you=True, s=1.15)
    # ---- the orbit
    st.set("orbita", 6.0, 5.0, (0.40, 0.42, 0.58), (0.07, 0.09, 0.20), light=0.75)
    O["earth"] = globe("earth", M, 1.0)
    O["shade"] = lathe("shade", [(1.075 * math.sin(q), 1.075 * math.cos(q)) for q in [0.0001 + (PI / 2) * k / 20 for k in range(21)]], glass("night", (0.02, 0.03, 0.10), 0.62), seg=64)
    O["orb"] = tube("orb", [(1.62 * math.cos(2 * PI * k / 96), 1.62 * math.sin(2 * PI * k / 96), 0) for k in range(96)], 0.011, mat("orbl", (0.70, 0.75, 0.95), emit=(0.35, 0.40, 0.62), strength=0.7, clay=0), closed=True)
    O["iss"] = station(M)
    O["sun2"] = ball("sun2", (0, 0, 0), 0.40, sunm, 40)
    for _ in range(60):
        ball("s2", (rr.uniform(-3.2, 3.2), 1.9, rr.uniform(0.8, 5.2)), rr.uniform(0.010, 0.022), star, 8)
    # ---- floating inside
    st.set("dentro", 5.6, 4.4, (0.72, 0.74, 0.78), (0.42, 0.50, 0.60))
    for x in (-1.55, 0, 1.55):
        box("rk", (x, 0.75, 1.9), (1.42, 0.5, 3.4), cab, 0.08)
        for z in (0.9, 1.75, 2.6):
            box("rd", (x, 0.49, z), (1.10, 0.05, 0.62), mat("rackd", (0.62, 0.66, 0.72)), 0.05)
            box("rh", (x, 0.44, z - 0.2), (0.34, 0.05, 0.05), mat("rackh", (0.95, 0.68, 0.18)), 0.02)
    O["you2"] = Boneco(M, you=True, s=1.55)
    O["bow"] = join("bow", [lathe("bw", [(0, 0), (0.12, 0), (0.24, 0.12), (0.26, 0.20), (0.22, 0.20), (0.18, 0.12), (0, 0.06)], M["accent"], seg=32), blob("sp", (0, 0, 0.16), (0.20, 0.20, 0.05), mat("cereal", (0.90, 0.70, 0.40)), 20)])
    O["ball"] = ball("bl", (0, 0, 0), 0.13, M["red"] if "red" in M else mat("redb", (0.86, 0.22, 0.18)), 24)
    O["pen"] = join("pen", [cyl("pn", (0, 0, 0), 0.030, 0.42, mat("penm", (0.95, 0.68, 0.18)), 14), lathe("pt", [(0.030, 0), (0.001, 0.09)], M["dark"], (0, 0, 0.21), 14)])
    # ---- the throw: a tall mountain on a small Earth
    st.set("tiro", 6.0, 5.0, (0.40, 0.42, 0.58), (0.10, 0.14, 0.30), light=0.85)
    O["earth3"] = globe("earth3", M, 1.05)
    O["mtn"] = lathe("mtn", [(0.17, 0), (0.09, 0.16), (0.045, 0.28), (0.04, 0.30), (0, 0.30)], mat("rock", (0.60, 0.50, 0.42)), seg=24)
    O["man"] = Boneco(M, you=True, s=0.40)
    O["shot"] = ball("shot", (0, 0, 0), 0.060, mat("shotm", (0.98, 0.42, 0.20), emit=(1.0, 0.30, 0.10), strength=0.7, clay=0), 20)
    tr = mat("trail", (1.0, 0.80, 0.35), emit=(1.0, 0.70, 0.22), strength=1.3, clay=0)
    O["dots"] = [ball("dt", (0, 0, 0), 0.022, tr, 10) for _ in range(60)]
    O["paths"] = [fly(v) for v in (0.62, 0.90, 1.0)]
    for _ in range(50):
        ball("s3", (rr.uniform(-3.2, 3.2), 1.9, rr.uniform(0.8, 5.2)), rr.uniform(0.010, 0.022), star, 8)
    # ---- sixteen breakfasts
    st.set("cafe", 5.8, 4.4, (0.86, 0.76, 0.60), (0.20, 0.42, 0.47))
    O["you4"] = Boneco(M, you=True, s=1.55)
    O["bowls"] = [copy_bowl(M, k) for k in range(16)]
    return O


def copy_bowl(M, k):
    c = [(0.93, 0.36, 0.30), (0.95, 0.68, 0.18), (0.30, 0.58, 0.86), (0.40, 0.66, 0.32)][k % 4]
    return join("bk", [lathe("bw", [(0, 0), (0.12, 0), (0.24, 0.12), (0.26, 0.20), (0.22, 0.20), (0.18, 0.12), (0, 0.06)], mat(f"bowl{k % 4}", c), seg=28), blob("sp", (0, 0, 0.16), (0.20, 0.20, 0.05), mat("cereal", (0.90, 0.70, 0.40)), 18)])


def fly(v):
    """The path of a ball thrown sideways from the mountain top with v = 1 for a round orbit."""
    R0, r = 1.05, 1.42
    x, z, vx, vz = 0.0, r, v, 0.0
    gm = r                                                      # so that v = 1 goes round
    out, dt = [(x, z)], 0.004
    for _ in range(2300):
        d = math.hypot(x, z)
        vx -= gm * x / d ** 3 * dt
        vz -= gm * z / d ** 3 * dt
        x += vx * dt
        z += vz * dt
        out.append((x, z))
        if math.hypot(x, z) < R0 + 0.05:
            break
    return out


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "janela":
        lap = t / LAP + 0.10                                    # the sun: up over the edge, over the top, down, dark
        u = lap % 1.0
        n = int(lap) + 1 if u > 0.16 else int(lap)
        day = smooth((u - 0.10) / 0.10) * (1 - smooth((u - 0.72) / 0.12))
        edge = smooth((u - 0.04) / 0.10) * (1 - smooth((u - 0.86) / 0.08))
        ang = lerp(-0.25, PI + 0.25, u / 0.84) if u < 0.84 else -1
        sx, sz = -1.15 * C(ang), 1.65 + 1.25 * S(ang)
        vis = u < 0.84 and math.hypot(sx, sz - 2.2) < 1.55
        put(O["sun"], (sx, 0.78, sz) if vis else (0, 0.78, -9), s=1.0)
        O["sky"].color = (*[lerp(a, b, day) for a, b in zip((0.02, 0.03, 0.09), (0.16, 0.30, 0.58))], 1)
        put(O["limb"], (0, 0.74, 1.55 - 3.0))
        O["limb"].color = (*[lerp(a, b, day) for a, b in zip((0.02, 0.05, 0.12), (0.16, 0.42, 0.66))], 1)
        put(O["glow"], (0, 0.73, 1.55 - 3.0))
        O["glow"].color = (*[lerp(a, b, edge) for a, b in zip((0.04, 0.08, 0.20), (0.62, 0.86, 1.0))], 1)
        for o, x, z in O["st1"]:
            put(o, s=(1 - day) if 2.2 + z > 1.62 - 0.17 * x * x else 0.0)
        O["you"].set((0.62, -0.95, 0.03 + 0.45 + 0.10 * S(t * 1.7)), PI - 0.65, roll=0.10 * S(t * 1.1), armL=(0.6, 0.9 + 0.2 * S(t * 2)), armR=(0.9, 0.9), look=(-0.2, 0.25), mouth="o", brow=0.8, t=t, arrow=True)
        return {"pts": {}, "n": max(1, n)}
    if w == "orbita":
        a = t - T_ORB
        c = V((0, 0, 2.05))
        sd = V((-1, -0.45, 0.15)).normalized()                 # towards the sun
        put(O["earth"], c, (0.35, 0.15, 0.25 * a + 1.0))
        O["shade"].matrix_basis = T(c) @ (-sd).to_track_quat("Z", "Y").to_matrix().to_4x4()
        put(O["sun2"], (-1.72, -0.35, 3.40), s=1.0 + 0.03 * S(t * 4))
        F = T(c) @ R(0.42, 4, "X") @ R(-0.20, 4, "Y")
        O["orb"].matrix_basis = F
        an = PI + 1.25 * a
        O["iss"].matrix_basis = F @ R(an, 4, "Z") @ T((1.62, 0, 0)) @ R(PI / 2, 4, "Z") @ cena.Matrix.Scale(0.55, 4)
        p = F @ V((1.62 * C(an), 1.62 * S(an), 0))
        lit = (p - c).normalized().dot(sd) > -0.05
        return {"pts": {"s": tuple(p + V((0, -0.2, 0.28)))}, "min": min(92, 92 * (1.25 * a) / (2 * PI)), "lit": lit, "a": a}
    if w == "dentro":
        a = t - T_FALL
        O["you2"].set((0.08 * S(t * 0.8), -0.45, 0.95 + 0.14 * S(t * 1.1)), 0.35 * S(t * 0.6), roll=0.35 * S(t * 0.7), pitch=-0.15, armL=(0.5 + 0.3 * S(t * 1.3), 1.0), armR=(0.6 + 0.3 * C(t * 1.2), 1.0), legs=(0.25 * S(t * 1.1), -0.25 * S(t * 1.1)), mouth="laugh" if a < 2.2 else "o", brow=0.7, t=t, arrow=False)
        put(O["bow"], (-1.05, -0.75, 2.55 + 0.12 * S(t * 0.9)), (0.4 * S(t * 0.5), 0.5 * S(t * 0.7), t * 0.5), 1.0)
        put(O["ball"], (1.15 + 0.1 * S(t), -0.75, 2.30 + 0.16 * C(t * 0.8)), s=1.0)
        put(O["pen"], (1.05, -0.80, 1.05 + 0.10 * S(t * 1.2)), (t * 0.9, 0.6, 0.3 * t), 1.0)
        return {"pts": {}, "a": a}
    if w == "tiro":
        a = t - T_BALL
        c = V((0, 0, 1.95))
        put(O["earth3"], c, (0.35, 0.15, 0.6 + 0.10 * a))
        put(O["mtn"], c + V((0, -0.05, 1.02)))
        O["man"].set(tuple(c + V((-0.02, -0.05, 1.315))), PI / 2 - 0.5, armL=(0.3, 0.1), armR=(1.6 + 1.0 * max(0.0, S(a * 2.0)), 0.1), mouth="smile", brow=0.5, t=t, arrow=False)
        k = 0 if a < 2.9 else 1 if a < 5.7 else 2
        t0 = (0.7, 3.4, 6.2)[k]
        path = O["paths"][k]
        i = int(max(0.0, a - t0) * 520 * (1.0 if k < 2 else 1.15))
        i = min(i, len(path) - 1) if k < 2 else i % len(path[:2232])
        go = a > t0
        x, z = path[i]
        put(O["shot"], c + V((x, -0.05, z)), s=1.0 if go else 0.0)
        for j, o in enumerate(O["dots"]):
            q = j * 38
            ok = go and q < (i if k < 2 or a - t0 < len(path) / 600 else 10 ** 6) and q < len(path)
            put(o, c + V((path[min(q, len(path) - 1)][0], -0.05, path[min(q, len(path) - 1)][1])), s=1.0 if ok else 0.0)
        return {"pts": {}, "k": k, "go": go, "hit": k < 2 and i >= len(path) - 1, "a": a}
    if w == "cafe":
        a = t - T_END
        n = 0
        for i, o in enumerate(O["bowls"]):
            t0 = 0.5 + 0.13 * i
            n += a > t0 + 0.1
            sd = -1 if i % 2 else 1
            z = 0.03 + 0.225 * (i // 2)
            u = min(1.0, max(0.0, (a - t0) / 0.18))
            put(o, (sd * 1.28 + 0.025 * S(a * 2 + i) * (i // 2), -0.35, z + 1.1 * (1 - u)), (0, 0, i), 1.0 if u > 0 else 0.0)
        O["you4"].set((0, -0.2, 0.03), 0.18 * S(t * 0.9), armL=(0.5, 1.75 + 0.2 * S(t * 8) if a > 3.0 else 0.3), armR=(0.5, 1.75 - 0.2 * S(t * 8) if a > 3.0 else 0.3), mouth="o" if a < 3.0 else "laugh", brow=0.9, look=(0.3 * S(t * 2), 0.05), t=t, arrow=a > 2.9)
        return {"pts": {}, "n": n}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "janela":
        return (f"AMANHECER Nº {row['n']}", None, GOLD, INK)
    if w == "orbita":
        if row["a"] < 5.2:
            return (f"{row['min']:.0f} MINUTOS", "1 VOLTA NA TERRA" if row["min"] >= 92 else "DANDO A VOLTA", CREAM, INK, 72)
        return ("CERCA DE 28.000 KM/H", None, RED, CREAM)
    if w == "dentro":
        return ("SEM GRAVIDADE?", None) if row["a"] < 2.4 else ("GRAVIDADE: CERCA DE 90%", None, RED, CREAM)
    if w == "tiro":
        k = row["k"]
        return ("LANÇOU", None) if not row["go"] and k == 0 else ("CAIU", None, RED, CREAM) if row["hit"] else (("DEVAGAR", "MAIS RÁPIDO", "28.000 KM/H")[k], None) if k < 2 else ("CAINDO SEM NUNCA CHEGAR", None, TEAL, CREAM, 56)
    return (f"CAFÉS DA MANHÃ: {row['n']}", None, GOLD, INK)


EP = dict(
    end=END, title=("16 AMANHECERES", "NO MESMO DIA?"), counter=counter, fstop=3.2,
    shots=[(0, "janela", (0, 0, 1.95), 6.4, -4, 4), (T_ORB, "janela", (0, 0, 1.95), 5.9, 4, 4), (T_ORB, "orbita", (0, 0, 2.0), 7.8, -6, 5, "cut"), (T_FALL, "orbita", (0, 0, 2.0), 7.2, 6, 5),
           (T_FALL, "dentro", (0, 0, 1.75), 5.8, -5, 4, "cut"), (T_BALL, "dentro", (0, 0, 1.75), 5.4, 5, 4), (T_BALL, "tiro", (0, 0, 2.05), 6.8, -3, 4, "cut"), (T_END, "tiro", (0, 0, 2.05), 6.6, 3, 4),
           (T_END, "cafe", (0, 0, 1.30), 6.3, -5, 7, "cut"), (T_CARD - 0.1, "cafe", (0, 0, 1.30), 6.1, 3, 7), (T_CARD + 1.2, "cafe", (0, 0, 0.55), 8.2, 0, 7)],
    caps=[(0.0, "ACORDOU NA ESTAÇÃO ESPACIAL"), (2.0, "SOL SUBINDO… DE NOVO", GOLD, INK), (4.2, "…E DE NOVO?!"), (T_ORB, "ELA DÁ A VOLTA NA TERRA…"), (T_ORB + 2.2, "…EM CERCA DE 92 MINUTOS", GOLD, INK), (T_ORB + 5.2, "15 OU 16 AMANHECERES POR DIA", TEAL, CREAM),
          (T_FALL, "ENTÃO LÁ NÃO TEM GRAVIDADE?"), (T_FALL + 2.4, "TEM! QUASE IGUAL À DAQUI", RED, CREAM), (T_BALL, "JOGA UMA BOLA: ELA CAI"), (T_BALL + 3.2, "MAIS FORTE: CAI MAIS LONGE"), (T_BALL + 6.2, "RÁPIDA DEMAIS, ELA ERRA O CHÃO", GOLD, INK), (T_BALL + 8.2, "A ESTAÇÃO ESTÁ SEMPRE CAINDO", TEAL, CREAM), (T_END, "UM CAFÉ PRA CADA AMANHECER?"), (T_END + 3.0, "QUANTOS VOCÊ TOMARIA?", GOLD, INK)],
    tags=[(T_ORB + 0.4, T_FALL, "s", "ESTAÇÃO", CREAM, INK, -6, 32)],
    card=(T_CARD, [(GOLD, "UMA VOLTA A CADA 92 MINUTOS", "dá 15 ou 16 amanheceres por dia"), (RED, "TEM GRAVIDADE LÁ EM CIMA", "cerca de 90% da nossa"), (TEAL, "ELES ESTÃO SEMPRE CAINDO", "só que rápido demais pra chegar")], "PRÓXIMO: O SOLUÇO QUE DUROU 68 ANOS"),
    cues=[*[(max(0.0, (k + 0.06) * LAP), "ding.wav" if k else "sparkle.wav", 0.5) for k in range(5)], (T_ORB, "zip-up.wav", 0.35), (T_ORB + 5.0, "ding.wav", 0.55), (T_FALL, "puff.wav", 0.35), (T_FALL + 2.4, "clonk.wav", 0.5), (T_BALL + 0.7, "boing.wav", 0.45), (T_BALL + 1.9, "clonk.wav", 0.4), (T_BALL + 3.4, "boing.wav", 0.5), (T_BALL + 5.3, "clonk.wav", 0.4), (T_BALL + 6.2, "zip-up.wav", 0.55), (T_BALL + 8.2, "ding.wav", 0.5),
          *[(T_END + 0.6 + 0.26 * i, "clink.wav", 0.3) for i in range(8)], (T_END + 3.0, "ding.wav", 0.45), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

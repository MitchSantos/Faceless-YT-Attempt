"""CuboLab EP65: "Por que o dedo enruga na água?" Facts and sources: docs/explainer/SLATE3.md."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import bpy  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, mesh, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_CUT, T_TYRE, T_RACE, T_END, T_CARD = 5.2, 16.6, 21.2, 32.0, 36.8
FL = 1.75                                                       # length of the big finger


def finger(M, skin, nail, sleeve):
    """A big finger, tip down at the origin, with a shape key that wrinkles the pad (towards us)."""
    na, nz = 220, 200
    R = 0.43
    us = np.linspace(0, 1, nz)
    z = np.where(us < 0.35, R * (1 - np.cos(us / 0.35 * PI / 2)), R + (us - 0.35) / 0.65 * (FL + 0.45 - R))
    r = np.where(z < R, np.sqrt(np.clip(R * R - (R - z) ** 2, 1e-6, None)), R)
    r = r * (1 + 0.05 * np.exp(-((z - 1.30) / 0.22) ** 2) - 0.04 * np.exp(-((z - 0.98) / 0.16) ** 2))
    a = np.linspace(0, 2 * PI, na, endpoint=False)
    A, Z = np.meshgrid(a, z)
    Rr = np.repeat(r[:, None], na, 1)
    d = np.angle(np.exp(1j * (A + PI / 2)))                      # 0 at the front
    pad = np.exp(-(d / 1.05) ** 4) * np.clip((1.06 - Z) / 0.26, 0, 1) * np.clip(Z / 0.10, 0, 1)
    w = d * 9.0 + 1.1 * np.sin(Z * 5.0 + 1.0) + 0.7 * np.sin(Z * 11 + d * 3)
    groove = np.exp(-((np.abs(((w / (2 * PI)) + 0.5) % 1 - 0.5)) / 0.105) ** 2)
    W = Rr * (1 - 0.150 * pad * groove + 0.030 * pad * (1 - groove))

    def co(Q):
        return np.stack([Q * np.cos(A), Q * np.sin(A) * 0.94, Z], -1).reshape(-1, 3)
    vs = co(Rr)
    fs = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nz - 1) for i in range(na)]
    o = mesh("finger", vs, fs, skin)
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="wr")
    k.data.foreach_set("co", co(W).astype(np.float32).ravel())
    kids = [blob("nail", (0, 0.32, 0.52), (0.27, 0.13, 0.36), nail, 32)]
    cr = mat("crease", (0.66, 0.40, 0.30))
    kids.append(tube("crease", [(0.418 * math.cos(q), 0.418 * math.sin(q) * 0.94, 1.02 + 0.02 * math.sin(3 * q)) for q in [PI + PI * (0.14 + 0.72 * i / 20) for i in range(21)]], 0.017, cr))
    # the rest of the hand: palm to us, the other fingers folded, a teal sleeve
    kids.append(box("palm", (0.62, 0.10, FL + 0.52), (2.00, 0.74, 1.24), skin, 0.30))
    for x in (0.80, 1.36):
        kids.append(tube("fold", bez([(x, 0.16, FL + 0.30), (x, 0.14, FL - 0.18), (x, -0.16, FL - 0.36), (x, -0.40, FL - 0.10), (x, -0.42, FL + 0.32)], 26), 0.265, skin, res=8))
    kids.append(tube("thumb", bez([(-0.30, -0.08, FL + 0.95), (-0.28, -0.40, FL + 0.72), (0.12, -0.60, FL + 0.46), (0.72, -0.72, FL + 0.36)], 26), 0.245, skin, taper=[1 - 0.18 * i / 26 for i in range(27)], res=8))
    for x, y, z in ((0.80, -0.42, FL + 0.32), (1.36, -0.42, FL + 0.32), (0.72, -0.72, FL + 0.36)):
        kids.append(ball("tip", (x, y, z), 0.262 if y > -0.5 else 0.200, skin, 28))
    kids.append(box("wrist", (0.62, 0.10, FL + 1.32), (1.34, 0.72, 0.70), skin, 0.28))
    kids.append(box("cuff", (0.62, 0.10, FL + 1.98), (1.66, 1.06, 0.80), sleeve, 0.16))
    for k in kids:
        k.parent = o
    return o


def wr(o, k):
    o.data.shape_keys.key_blocks["wr"].value = k


def build(st):
    M = st.M
    O = {}
    skin, nail = mat("fskin", (0.86, 0.60, 0.44)), mat("fnail", (0.95, 0.78, 0.70), 0.3)
    water = mat("water", (0.25, 0.62, 0.85), 0.12)
    # ---- the finger and the bowl
    st.set("bacia", 5.6, 4.4, (0.86, 0.74, 0.58), (0.62, 0.30, 0.22))
    lathe("bowl", [(0, 0.04), (0.60, 0.04), (0.95, 0.30), (1.18, 0.72), (1.26, 1.02), (1.16, 1.02), (1.06, 0.74), (0.85, 0.40), (0, 0.22)], mat("bowlm", (0.20, 0.42, 0.47)), (0, 0, 0), 72)
    O["wat"] = lathe("wat", [(1.13, 0.0), (1.10, 0.0), (0, 0.0)], water, (0, 0, 0.90), 64)
    O["f"] = finger(M, skin, nail, M["accent"])
    O["drip"] = [ball("drip", (0, 0, 0), 0.055, water, 16) for _ in range(6)]
    O["rip"] = [ring("rip", (0, 0, 0.91), 0.60, 0.022, mat("rip", (0.72, 0.90, 0.98)), (0, 0, 0), 64) for _ in range(2)]
    O["you"] = Boneco(M, you=True, s=1.05)
    # ---- a slice through the skin
    st.set("corte", 5.6, 4.4, (0.86, 0.76, 0.60), (0.22, 0.42, 0.40))
    N, D = 121, 9
    O["cg"] = (N, D)
    vs = [(-1.95 + 3.9 * i / (N - 1), -0.55 + 1.1 * j / (D - 1), 0) for j in range(D) for i in range(N)]
    top = [(j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i) for j in range(D - 1) for i in range(N - 1)]
    m0 = len(vs)
    vs += [(-1.95 + 3.9 * i / (N - 1), -0.55, -1) for i in range(N)]
    fr = [(i, m0 + i, m0 + i + 1, i + 1) for i in range(N - 1)]
    O["skin"] = mesh("cskin", vs, top + fr, skin)
    O["skin"].location = (0, 0, 0)
    vs2 = [(x, -0.50, z) for z in (0, 1) for x in [-1.95 + 3.9 * i / (N - 1) for i in range(N)]]
    O["flesh"] = mesh("cflesh", vs2, [(i, i + 1, N + i + 1, N + i) for i in range(N - 1)], mat("flesh", (0.90, 0.48, 0.44)))
    box("cback", (0, 0.10, 1.20), (3.86, 0.95, 1.1), mat("flesh2", (0.84, 0.42, 0.40)), 0.03)
    box("cbase", (0, 0, 0.34), (4.05, 1.25, 0.62), M["shelf"], 0.06)
    O["ves"] = tube("ves", [(-1.95 + 3.9 * i / 40, -0.52, 1.52 + 0.05 * math.sin(i * 0.5)) for i in range(41)], 0.20, M["red"])
    O["lum"] = [ball("cell", (0, 0, 0), 0.07, mat("cellr", (0.62, 0.05, 0.06)), 16) for _ in range(12)]
    O["ner"] = tube("ner", bez([(-1.95, -0.54, 0.98), (-1.0, -0.56, 0.90), (0, -0.54, 1.00), (1.0, -0.56, 0.92), (1.95, -0.54, 1.0)], 40), 0.075, mat("ner", (0.95, 0.76, 0.22)))
    O["sig"] = [ball("sig", (0, 0, 0), 0.115, mat("sig", (1.0, 0.95, 0.55), emit=(1.0, 0.90, 0.35), strength=1.6), 20) for _ in range(5)]
    O["cutx"] = join("cutx", [box("x1", (0, 0, 0), (0.62, 0.08, 0.13), M["red"], 0.03), box("x2", (0, 0, 0), (0.62, 0.09, 0.13), M["red"], 0.03)])
    O["cutx"].children[0].rotation_euler.y, O["cutx"].children[1].rotation_euler.y = PI / 4, -PI / 4
    O["wtop"] = blob("wtop", (0, -0.1, 2.75), (1.0, 0.35, 0.28), water, 40)
    # ---- a tyre
    st.set("pneu", 5.8, 4.4, (0.86, 0.76, 0.60), (0.24, 0.34, 0.52))
    rub = mat("rubber", (0.07, 0.07, 0.08), 0.8)
    prof = [(0.62, -0.34), (0.95, -0.40), (1.16, -0.36), (1.20, -0.26)]
    for c in (-0.17, 0.0, 0.17):
        prof += [(1.22, c - 0.045), (1.12, c - 0.030), (1.12, c + 0.030), (1.22, c + 0.045)]
    prof += [(1.20, 0.26), (1.16, 0.36), (0.95, 0.40), (0.62, 0.34)]
    parts = [lathe("tyre", prof, rub, (0, 0, 0), 96), lathe("rim", [(0, -0.12), (0.30, -0.16), (0.64, -0.30), (0.64, 0.30), (0.30, 0.16), (0, 0.12)], mat("rimm", (0.78, 0.80, 0.84), 0.35), (0, 0, 0), 48)]
    for i in range(30):
        a = 2 * PI * i / 30
        for s in (-1, 1):
            b = box("tread", (1.205 * math.cos(a), 1.205 * math.sin(a), s * 0.275), (0.05, 0.05, 0.13), M["dark"], 0.0)
            b.rotation_euler = (0, 0, a)
            parts.append(b)
    O["tyre"] = join("tyreg", parts)
    O["f2"] = copy(O["f"])
    O["f2"].data = O["f"].data
    for c in [x for x in bpy.data.objects if x.parent == O["f"]]:
        q = copy(c, c.location, c.rotation_euler)
        q.parent = O["f2"]
    O["drop2"] = [ball("dr", (0, 0, 0), 0.05, water, 14) for _ in range(14)]
    # ---- the marble race
    st.set("corrida", 6.0, 4.6, (0.86, 0.76, 0.60), (0.20, 0.42, 0.47))
    O["r"] = []
    cols = [(0.86, 0.22, 0.20), (0.95, 0.70, 0.15), (0.25, 0.55, 0.85), (0.35, 0.62, 0.30)]
    mm = [mat(f"marb{i}", c, 0.12) for i, c in enumerate(cols)]
    for k, x in enumerate((-1.08, 1.08)):
        box("tb", (x, -0.80, 0.62), (1.90, 0.80, 0.10), M["shelf"], 0.04)
        for sx in (-0.82, 0.82):
            box("tl", (x + sx, -0.80, 0.31), (0.10, 0.6, 0.60), M["shelf"], 0.03)
        for s, m in ((-1, water), (1, mat("dish", (0.93, 0.88, 0.76)))):
            lathe("dish", [(0, 0.0), (0.30, 0.0), (0.42, 0.20), (0.38, 0.20), (0.28, 0.05), (0, 0.05)], mat("dishm", (0.93, 0.88, 0.76)), (x + s * 0.48, -0.83, 0.67), 40)
        O[f"w{k}"] = lathe("dw", [(0.375, 0), (0, 0)], water, (x - 0.48, -0.83, 0.83), 40)
        O["r"].append((Boneco(M, you=True, s=1.45) if k == 0 else Boneco(M, 3, 0, 2, 0, s=1.45), [ball("mb", (0, 0, 0), 0.085, mm[i % 4], 18) for i in range(22)]))
    return O


def groove(x):
    return sum(math.exp(-((x - c) / 0.115) ** 2) for c in (-1.45, -0.86, -0.28, 0.30, 0.88, 1.46))


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "bacia":
        end = t >= T_END - 0.02
        if not end:
            z = 1.55 if t < 0.35 else lerp(1.55, 0.42, smooth((t - 0.35) / 0.55)) if t < 2.6 else lerp(0.42, 1.62, smooth((t - 2.6) / 0.6))
            k = 0.0 if t < 2.2 else 1.0
        else:
            z, k = 1.62 + 0.03 * S(t * 2), 1.0
        O["f"].location = (-0.12 + 0.05 * S(t * 2.0) * (t < 2.6), 0, z)
        O["f"].rotation_euler = (0.0, 0.04 * S(t * 1.6), 0.12 * S(t * 1.1))
        wr(O["f"], k)
        O["wat"].location.z = 0.90 + 0.05 * (1.62 - z)
        for i, o in enumerate(O["drip"]):
            u = (t * 1.1 + i / 6) % 1.0
            put(o, (0.16 * C(i * 2.4), -0.1 * S(i), z - 0.02 - (z - 0.92) * u * u), s=min(1, 6 * u) if t > 3.0 and not end else 0.0)
        for i, o in enumerate(O["rip"]):
            u = ((t - 0.7) * 0.8 + 0.5 * i) % 1.0
            put(o, (0, 0, 0.915 + 0.05 * (1.62 - z)), s=(0.85 + 0.85 * u, 0.85 + 0.85 * u, 1 - u) if 0.7 < t and u < 0.95 and not end else 0.0)
        shrug = smooth((t - T_END - 0.9) / 0.4) if end else 0.0
        O["you"].set((1.42, -1.25, 0.03), -0.35 if not end else 0.0, armL=(0.2 + (1.5 * (t > 2.8 and not end)), 0.1 + 0.7 * shrug), armR=(0.2, 0.1 + 0.7 * shrug), mouth="o" if 2.9 < t < T_CUT else "flat" if end else "smile", brow=0.7, look=(-0.3 * (not end), 0.25 * (not end)), tilt=0.14 * shrug, t=t)
        return {"pts": {}}
    if w == "corte":
        a = t - T_CUT
        puff_ = ramp(a, 0.4, 1.4) * (1 - ramp(a, 2.3, 2.9))      # the wrong idea: it swells
        dead = 3.0 < a < 5.9
        k = ramp(a, 7.1, 9.6) if a > 6 else 0.0                  # the real thing
        N, D = O["cg"]
        z = np.array([1.98 + 0.20 * puff_ * (1 - (abs(-1.95 + 3.9 * i / (N - 1)) / 2.1) ** 2) - 0.24 * k * groove(-1.95 + 3.9 * i / (N - 1)) for i in range(N)])
        me = O["skin"].data
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        for j in range(D):
            co[j * N:(j + 1) * N, 2] = z
        co[D * N:, 2] = z - 0.17
        me.vertices.foreach_set("co", co.ravel())
        me.update()
        me = O["flesh"].data
        c2 = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", c2)
        c2 = c2.reshape(-1, 3)
        c2[:N, 2], c2[N:, 2] = 0.66, z - 0.15
        me.vertices.foreach_set("co", c2.ravel())
        me.update()
        r = 1.0 - 0.52 * k
        O["ves"].data.bevel_depth = 0.20 * r
        for i, o in enumerate(O["lum"]):
            u = (t * (0.13 + 0.10 * (1 - k)) + i / 12) % 1.0
            put(o, (-1.9 + 3.8 * u, -0.52 - 0.20 * r + 0.01, 1.52 + 0.06 * S(i * 2.2) * r), s=min(1.0, 10 * u, 10 * (1 - u)) * r)
        for i, o in enumerate(O["sig"]):
            on = a > 6.0
            u = (a * 0.55 + i / 5) % 1.0
            x = -1.9 + 3.8 * u
            put(o, (x, -0.60, 0.95 + 0.045 * S(3 * x)), s=min(1.0, 8 * u, 8 * (1 - u)) if on else 0.0)
        put(O["cutx"], (0.0, -0.75, 0.96), s=pop(a, 3.1, 0.3) if dead else 0.0)
        put(O["wtop"], s=(1.35, 1, 1 - 0.35 * puff_) if a < 2.6 else 0.0)
        O["wtop"].location.z = 2.55 + 0.05 * S(t * 3)
        return {"pts": {"ves": (1.25, -0.8, 1.52), "ner": (-1.25, -0.8, 0.90), "skin": (-1.1, -0.6, 2.02)}, "a": a, "k": k}
    if w == "pneu":
        O["tyre"].location = (-1.02, 0.10, 1.28)
        O["tyre"].rotation_euler = (PI / 2, 0, 0)
        O["tyre"].rotation_euler = (cena.R(-1.10, 3, "Z") @ cena.R(PI / 2, 3, "X") @ cena.R(1.4 * (t - T_TYRE), 3, "Z")).to_euler()
        put(O["f2"], (0.70, 0, 0.55 + 0.03 * S(t * 2)), (0, 0, -0.10 + 0.10 * S(t * 1.2)), 0.82)
        for i, o in enumerate(O["drop2"]):
            u = (t * 0.8 + i / 14) % 1.0
            put(o, (0.70 + 0.26 * S(i * 2.4) * (1 + 0.8 * u), -0.40 - 0.35 * u, 1.30 - 0.85 * u - 0.35 * u * u), s=min(1, 6 * u, 5 * (1 - u)))
        return {"pts": {"t": (-0.82, -0.6, 2.62), "f": (1.10, -0.6, 2.62)}}
    if w == "corrida":
        a = t - T_RACE
        n = []
        dry = a > 5.6
        a2 = a - 5.6 if dry else a
        for k, (b, mb) in enumerate(O["r"]):
            per = 0.50 if k == 0 or dry else 0.56
            q = max(0.0, min((a2 - 0.5) / per, 9.0 if k == 0 or dry else 9.0 * 0.50 / 0.56) if not dry else min((a2 - 0.5) / per, 7.0))
            m = int(q)
            fr = q - m
            x = (-1.08, 1.08)[k]
            sw = S(2 * PI * q)
            b.set((x, -0.02, 0.03), 0.0, armL=(1.0 + 0.10 * C(2 * PI * q), 0.05 - 0.28 * (-sw)), armR=(1.0 + 0.10 * C(2 * PI * q), 0.05 + 0.28 * sw), look=(0.25 * sw, -0.12), lean=0.06, mouth="smile" if k == 0 else "flat", brow=0.3 if k == 0 else -0.5, t=t)
            for i, o in enumerate(mb):
                rr = random.Random(i)
                sx = V((x - 0.48 + rr.uniform(-0.20, 0.20), -0.83 + rr.uniform(-0.18, 0.18), 0.82 + 0.05 * (i % 3)))
                dx = V((x + 0.48 + rr.uniform(-0.18, 0.18), -0.83 + rr.uniform(-0.16, 0.16), 0.80 + 0.07 * (i // 5)))
                if i < m:
                    put(o, dx, s=1.0)
                elif i == m and fr > 0:
                    p = sx.lerp(dx, smooth(fr))
                    p.z += 0.34 * S(PI * smooth(fr))
                    put(o, p, s=1.0)
                elif i < 12:
                    put(o, sx, s=1.0)
                else:
                    put(o, s=0.0)
            show(O[f"w{k}"], not dry)
            n.append(m)
        return {"pts": {"a": (-1.08, -1.25, 0.50), "b": (1.08, -1.25, 0.50)}, "n": n, "a": a, "dry": dry}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "bacia":
        if t >= T_END - 0.03:
            return ("A CIÊNCIA AINDA DISCUTE", None, TEAL, CREAM)
        return ("DEDO LISO", None) if t < 2.6 else ("DEDO ENRUGADO", None, GOLD, INK)
    if w == "corte":
        a = row["a"]
        if a < 3.0:
            return ("A PELE INCHOU?", None) if a < 2.3 else ("NÃO É ISSO", None, RED, CREAM)
        if a < 5.9:
            return ("SEM NERVO: NÃO ENRUGA", None, RED, CREAM)
        return ("VASO SE FECHANDO" if row["k"] < 0.98 else "PELE PUXADA PRA DENTRO", None, CREAM if row["k"] < 0.98 else TEAL, INK if row["k"] < 0.98 else CREAM)
    if w == "pneu":
        return ("SULCO ESCOA ÁGUA", "ESSA É A IDEIA")
    n = row["n"]
    if row["dry"]:
        return ("BOLINHA SECA: EMPATE", None)
    return (f"{n[0]} × {n[1]}", "BOLINHAS MOLHADAS") if row["a"] < 4.4 else ("12% MAIS RÁPIDO", "TESTE DE 2013", TEAL, CREAM)


EP = dict(
    end=END, title=("POR QUE O DEDO", "ENRUGA NA ÁGUA?"), counter=counter, fstop=3.2,
    shots=[(0, "bacia", (0.12, 0, 1.75), 6.6, -4, 7), (2.6, "bacia", (0.12, 0, 1.75), 6.4, 0, 7), (3.6, "bacia", (0.10, 0, 1.95), 5.4, 2, 5), (T_CUT, "bacia", (0.10, 0, 1.95), 5.2, 4, 5),
           (T_CUT, "corte", (0, 0, 1.55), 7.6, -5, 8, "cut"), (T_CUT + 6.0, "corte", (0, 0, 1.55), 7.4, 0, 8), (T_CUT + 8.0, "corte", (0, 0, 1.60), 7.0, 3, 9), (T_TYRE, "corte", (0, 0, 1.60), 6.8, 5, 9),
           (T_TYRE, "pneu", (0.10, 0, 1.75), 7.6, -4, 7, "cut"), (T_RACE, "pneu", (0.10, 0, 1.75), 7.2, 3, 7),
           (T_RACE, "corrida", (0, 0, 1.40), 7.6, -4, 12, "cut"), (T_END, "corrida", (0, 0, 1.40), 7.4, 4, 12),
           (T_END, "bacia", (0.15, 0, 1.75), 6.4, 0, 6, "cut"), (T_CARD - 0.1, "bacia", (0.15, 0, 1.75), 6.2, 2, 6), (T_CARD + 1.2, "bacia", (0.15, 0, 0.75), 8.2, 0, 6)],
    caps=[(0.0, "UM TEMPO NA ÁGUA…"), (2.7, "…E OLHA ISSO", GOLD, INK), (T_CUT, "PARECE QUE A PELE INCHOU"), (T_CUT + 2.3, "MAS NÃO É ISSO", RED, CREAM), (T_CUT + 3.1, "DEDO COM NERVO MACHUCADO NÃO ENRUGA"), (T_CUT + 6.0, "É O SEU CORPO QUE MANDA", TEAL, CREAM), (T_CUT + 7.4, "OS VASOS SE APERTAM…"), (T_CUT + 9.3, "…E PUXAM A PELE PRA DENTRO", GOLD, INK),
          (T_TYRE, "PRA QUE SERVE?"), (T_TYRE + 1.6, "TALVEZ PRA NÃO ESCORREGAR"), (T_RACE, "ENTÃO TESTARAM"), (T_RACE + 1.6, "QUEM PASSA MAIS BOLINHAS?"), (T_RACE + 4.4, "O DEDO ENRUGADO GANHOU!", TEAL, CREAM), (T_RACE + 5.8, "COM BOLINHA SECA, TANTO FAZ"), (T_RACE + 8.6, "E OUTRO TESTE NÃO VIU DIFERENÇA", RED, CREAM),
          (T_END, "ENTÃO, PRA QUE SERVE?"), (T_END + 2.2, "O QUE VOCÊ ACHA?", GOLD, INK)],
    tags=[(T_CUT + 0.3, T_CUT + 2.8, "skin", "PELE", CREAM, INK, 0, 34), (T_CUT + 3.0, T_TYRE, "ner", "NERVO", GOLD, INK, 12, 34), (T_CUT + 6.2, T_TYRE, "ves", "VASO", RED, CREAM, 0, 34), (T_RACE + 0.3, T_END, "a", "ENRUGADO", TEAL, CREAM, 0, 34), (T_RACE + 0.3, T_END, "b", "LISO", CREAM, INK, 0, 34)],
    card=(T_CARD, [(TEAL, "NÃO É A PELE INCHANDO", "é o nervo que manda enrugar"), (GOLD, "OS VASOS SE APERTAM", "e puxam a pele pra dentro"), (RED, "PRA QUE SERVE? NÃO SE SABE", "um teste viu vantagem, outro não")], "PRÓXIMO: TEM MAIS ÁRVORES OU ESTRELAS?"),
    cues=[(0.75, "splash.wav", 0.5), (2.6, "drip.wav", 0.5), (2.9, "boing.wav", 0.45), (T_CUT, "zip-up.wav", 0.35), (T_CUT + 0.5, "puff.wav", 0.35), (T_CUT + 2.3, "clonk.wav", 0.5), (T_CUT + 3.1, "clonk_big.wav", 0.4), (T_CUT + 6.0, "power-up.wav", 0.4), (T_CUT + 7.4, "squeak.wav", 0.4), (T_CUT + 9.3, "slide-down.wav", 0.45),
          (T_TYRE, "puff.wav", 0.35), (T_TYRE + 1.6, "rain_short.wav", 0.25), (T_RACE, "zip-up.wav", 0.35), *[(T_RACE + 0.9 + 0.5 * i, "clink.wav", 0.28) for i in range(8)], (T_RACE + 4.4, "ding.wav", 0.55), *[(T_RACE + 6.5 + 0.5 * i, "clink.wav", 0.25) for i in range(6)], (T_RACE + 8.6, "clonk.wav", 0.45), (T_END, "puff.wav", 0.35), (T_END + 2.2, "ding.wav", 0.45), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

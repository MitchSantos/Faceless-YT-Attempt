"""CuboLab EP73: "Por que a cebola faz chorar?" Facts and sources: docs/explainer/SLATE3.md."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 41.5
T_CELL, T_BREAK, T_EYE, T_TIPS, T_END, T_CARD = 5.4, 9.4, 15.6, 24.6, 31.8, 36.4
CUT = [0.55, 1.25, 1.95, 2.65, 3.35, 4.05, 4.75]                # when the knife lands


def half_onion(name, sx, skin, rings, root):
    """Half an onion lying with its cut face to us: the face shows the rings. sx -1 / +1 = which half."""
    prof = [(0.001, -0.60), (0.20, -0.56), (0.46, -0.40), (0.62, -0.10), (0.60, 0.16), (0.42, 0.40), (0.20, 0.55), (0.10, 0.74), (0.06, 0.90)]

    def outline(k):
        return [(r * k, z * (0.55 + 0.45 * k) if z < 0.5 else 0.5 * (0.55 + 0.45 * k) + (z - 0.5) * k) for r, z in prof]
    p = []
    n = 7
    for i in range(n):                                          # flat rings, each a little in front of the one outside it
        k = 1 - 0.135 * i
        o = outline(k)
        poly = [(r, z) for r, z in o] + [(-r, z) for r, z in reversed(o)]
        p.append(prism("on", poly, 0.10, rings[i % 2] if i else skin, (0, -0.012 * i, 0), 0.012))
    back = lathe("ob", [(r, z) for r, z in prof], skin, seg=40)
    for v in back.data.vertices:                                # only the half behind the cut
        v.co.y = max(0.0, v.co.y) * 0.75
    back.location = (0, 0.03, 0)
    p.append(back)
    for a in (-0.5, -0.2, 0.15, 0.45):
        p.append(tube("ro", [(0.02 * a, 0, -0.58), (0.16 * a, -0.01, -0.70)], 0.014, root))
    return join(name, p)


def build(st):
    M = st.M
    O = {}
    skin = mat("oskin", (0.70, 0.38, 0.20), 0.45)
    r1, r2 = mat("or1", (0.96, 0.94, 0.86), 0.35), mat("or2", (0.82, 0.86, 0.66), 0.35)
    root = mat("oroot", (0.80, 0.70, 0.52))
    tear = mat("tear", (0.30, 0.64, 0.95), 0.12)
    gas = mat("gas", (0.62, 0.80, 0.36))
    steel, wood = mat("steel", (0.78, 0.80, 0.83), 0.25), mat("wood", (0.42, 0.27, 0.17))
    # ---- the kitchen
    st.set("cozinha", 5.6, 4.2, (0.86, 0.74, 0.58), (0.20, 0.42, 0.47))
    O["you"] = Boneco(M, you=True, s=2.25)
    box("table", (0, -0.75, 0.52), (3.6, 1.10, 0.14), M["shelf"], 0.03)
    for x in (-1.6, 1.6):
        box("tl", (x, -0.75, 0.24), (0.16, 0.9, 0.44), M["shelf"], 0.02)
    box("board", (0.05, -0.80, 0.625), (2.3, 0.80, 0.07), mat("board", (0.84, 0.66, 0.42)), 0.03)
    O["h1"], O["h2"] = half_onion("h1", -1, skin, (r1, r2), root), half_onion("h2", 1, skin, (r1, r2), root)
    O["whole"] = lathe("whole", [(0.001, -0.60), (0.20, -0.56), (0.46, -0.40), (0.62, -0.10), (0.60, 0.16), (0.42, 0.40), (0.20, 0.55), (0.10, 0.74), (0.06, 0.90), (0.001, 0.92)], skin, seg=48, sub=1)
    O["knife"] = join("knife", [prism("kb", [(-0.10, 0), (0.95, 0), (0.95, 0.10), (0.70, 0.30), (-0.10, 0.34)], 0.028, steel, (0, 0, 0), 0.006), box("kh", (-0.40, 0, 0.20), (0.62, 0.10, 0.15), wood, 0.04)])
    O["tears"] = [blob("tr", (0, 0, 0), (0.060, 0.055, 0.085), tear, 16) for _ in range(26)]
    O["puf"] = [ball("pf", (0, 0, 0), 0.12, gas, 16) for _ in range(12)]
    blk = M["dark"]
    O["gog"] = join("gog", [tube("gs", [(q * 0.50, 0.12, 0), (q * 0.50, -0.42, 0), (q * 0.455, -0.525, 0)], 0.035, blk) for q in (-1, 1)] + [o for sx in (-1, 1) for o in (ring("gr", (sx * 0.24, -0.53, 0), 0.215, 0.045, mat("gogr", (0.95, 0.68, 0.18)), (PI / 2, 0, 0)), cyl("gl", (sx * 0.24, -0.53, 0), 0.20, 0.02, glass("ggl", (0.60, 0.90, 0.98), 0.07), 32, (PI / 2, 0, 0)))])
    # ---- one cell, two little rooms
    st.set("sala", 5.8, 4.6, (0.88, 0.84, 0.70), (0.38, 0.50, 0.32))
    wall, w2 = mat("cwall", (0.93, 0.90, 0.72)), mat("cwall2", (0.80, 0.82, 0.55))
    box("cb", (0, 0.62, 1.75), (3.9, 0.12, 2.5), w2, 0.06)
    for x in (-1.98, 1.98):
        box("cs", (x, 0.05, 1.75), (0.16, 1.25, 2.6), wall, 0.07)
    box("cf", (0, 0.05, 0.46), (4.1, 1.25, 0.16), wall, 0.07)
    for x in (-1.23, 1.23):
        box("cf", (x, 0.05, 3.04), (1.64, 1.25, 0.16), wall, 0.05)
    O["mid"] = [box("cm", (0, 0, 0), (0.16, 1.10, 0.38), wall, 0.03) for _ in range(6)]
    O["top"] = [box("ct", (0, 0, 0), (0.40, 1.15, 0.14), wall, 0.03) for _ in range(2)]
    a_, e_ = mat("ingr", (0.95, 0.58, 0.18)), mat("enz", (0.42, 0.40, 0.78))
    O["ing"] = [ball("in", (0, 0, 0), 0.125, a_, 18) for _ in range(12)]
    O["enz"] = []
    for i in range(7):                                          # the enzyme: a ball with a wedge mouth and two eyes
        prof = [(0.21 * math.cos(q), 0.21 * math.sin(q)) for q in [0.55 + (2 * PI - 1.10) * k / 26 for k in range(27)]] + [(0.0, 0.0)]
        O["enz"].append(join("ez", [prism("eb", prof, 0.24, e_, (0, 0, 0), 0.04), ball("ey", (0.0, -0.135, 0.12), 0.040, M["white"], 12), ball("ep", (0.012, -0.168, 0.12), 0.020, M["eye"], 10)]))
    O["blade"] = prism("bl", [(-0.05, 0), (0.05, 0), (0.34, 1.0), (0.34, 3.2), (-0.34, 3.2), (-0.34, 1.0)], 1.0, steel, (0, 0, 0), 0.02)
    O["g2"] = [ball("g2", (0, 0, 0), 0.20, gas, 18) for _ in range(26)]
    # ---- the eye
    st.set("olho", 5.8, 4.8, (0.90, 0.70, 0.58), (0.62, 0.36, 0.30))
    sk = mat("esk", (0.86, 0.60, 0.44))
    O["ball"] = ball("eb", (0, 0.10, 2.05), 1.20, tint("eyew", 0.0, True), 56)
    O["iris"] = join("iris", [blob("ir", (0, 0, 0), (0.50, 0.10, 0.50), mat("iris", (0.36, 0.22, 0.12)), 36), blob("pu", (0, -0.05, 0), (0.25, 0.08, 0.25), M["eye"], 28), blob("gl", (-0.14, -0.12, 0.16), (0.09, 0.03, 0.11), M["white"], 16)])
    lid = [(1.30 * math.cos(q), 1.30 * math.sin(q)) for q in [0.0 + (PI / 2) * k / 14 for k in range(15)]]
    O["lidu"] = lathe("lidu", [(x, z) for x, z in lid], sk, seg=56)
    O["lidd"] = lathe("lidd", [(x, z) for x, z in lid], sk, seg=56)
    O["lash"] = [tube("la", [(1.28 * math.cos(q), 1.28 * math.sin(q), 0.02), (1.52 * math.cos(q), 1.52 * math.sin(q), 0.14)], 0.035, M["eye"]) for q in [-PI / 2 + 0.33 * (k - 3) for k in range(7)]]
    for o in O["lash"]:
        o.parent = O["lidu"]
    O["g3"] = [ball("g3", (0, 0, 0), 0.17, gas, 18) for _ in range(18)]
    O["wash"] = [blob("wa", (0, 0, 0), (0.13, 0.11, 0.17), tear, 18) for _ in range(44)]
    O["pool"] = blob("pool", (0, -0.6, 0.05), (1.0, 0.65, 0.06), tear, 40)
    O["sir"] = join("sir", [lathe("sd", [(0, 0), (0.24, 0), (0.24, 0.10), (0.19, 0.32), (0.09, 0.42), (0, 0.44)], mat("sirm", (0.93, 0.20, 0.16), emit=(0.95, 0.12, 0.08), strength=0.9, clay=0), seg=28), cyl("sb", (0, 0, -0.04), 0.30, 0.10, blk, 28)])
    # ---- the tricks
    st.set("truque", 5.8, 4.4, (0.86, 0.76, 0.60), (0.26, 0.32, 0.50))
    ice = mat("ice", (0.62, 0.84, 0.95), 0.2)
    O["raw"] = half_onion("raw", 1, skin, (r1, r2), root)
    O["cold"] = half_onion("cold", 1, mat("oskc", (0.52, 0.46, 0.50), 0.4), (mat("orc1", (0.80, 0.90, 0.95), 0.3), mat("orc2", (0.62, 0.78, 0.84), 0.3)), root)
    for (x, y, z) in ((-0.62, -0.45, 0.13), (0.55, -0.50, 0.12), (0.10, -0.62, 0.11)):
        q = box("ic", (x, y, z), (0.24, 0.24, 0.22), ice, 0.05, rot=(0, 0, x)) if False else box("ic", (x, y, z), (0.24, 0.24, 0.22), ice, 0.05)
        q.parent = O["cold"]
        q.location = (x, y, z - 0.70)
    O["pot"] = join("pot", [lathe("pt", [(0, 0), (0.62, 0), (0.70, 0.08), (0.70, 0.62), (0.75, 0.66), (0.68, 0.68), (0.62, 0.62), (0.62, 0.40), (0, 0.40)], mat("potm", (0.78, 0.24, 0.20), 0.3), seg=44)] + [tube("ph", [(s * 0.70, 0, 0.48), (s * 0.94, 0, 0.52), (s * 0.94, 0, 0.42), (s * 0.70, 0, 0.36)], 0.045, blk) for s in (-1, 1)])
    O["cook"] = [copy(o, (0, 0, -30)) for o in [merge("ck", [tube("c", [(0.17 * math.cos(q), 0.17 * math.sin(q), 0) for q in [PI * k / 12 for k in range(13)]], 0.045, mat("ckm", (0.86, 0.62, 0.28), 0.35))])] for _ in range(8)]
    O["stm"] = [ball("sm", (0, 0, 0), 0.10, mat("steam", (0.95, 0.95, 0.96)), 16) for _ in range(8)]
    O["pt"] = [ball("pt", (0, 0, 0), 0.115, gas, 16) for _ in range(22)]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "cozinha":
        end = t > T_END
        a = t - T_END if end else t
        n = sum(1 for c in CUT if t >= c) if not end else 7
        kn = 0.0                                                # the knife: up between the cuts, down at each one
        for c in ([c for c in CUT] if not end else [0.9 + 0.7 * i for i in range(8)]):
            kn = max(kn, smooth((a - c + 0.16) / 0.16) * (1 - smooth((a - c - 0.10) / 0.22)))
        cry = smooth((t - 0.75) / 0.6) if not end else 0.0
        sob = 0.02 * S(t * 19) * cry
        Y = O["you"]
        Y.set((sob, 0.12, 0.03), 0.0, armL=(0.95, -0.02), armR=(1.95 - 1.0 * kn, -0.36), look=(0.05, -0.10 if not cry else 0.02), mouth="smile" if (n == 0 or end) else "o" if S(t * 5) > 0 else "sad", brow=0.0 if n == 0 else -0.7 if not end else 0.4, eyes=1.0 if cry < 0.5 else 0.55, tilt=0.06 * S(t * 3) * cry, t=t if cry < 0.5 or end else 1.0, arrow=False)
        h = V((sob, 0.12, 0.03 + 0.85 * 2.25))
        z0 = 0.66 + 0.60 * 0.82
        cutn = n > 0 or end
        put(O["whole"], (0.10, -0.86, z0), s=0.82 if not cutn else 0.0)
        g = 0.30 if end else 0.30 * smooth((t - CUT[0]) / 0.2)
        for o, sx in ((O["h1"], -1), (O["h2"], 1)):
            put(o, (0.10 + sx * (0.32 + g), -0.86, z0 - 0.10), (0, sx * 0.12, 0), 0.72 if cutn else 0.0)
        k_ = V(Y.hand(1).translation)
        Q = R(-1.87, 4, "Z") @ R(-0.30 * (1 - kn), 4, "Y")
        O["knife"].matrix_basis = T(k_) @ Q @ T((0.36, 0, -0.20))
        for i, o in enumerate(O["tears"]):                      # two streams that arc out of the eyes
            u = (t * 1.35 + i / 14) % 1.0
            sx = -1 if i % 2 else 1
            u = (u + 0.13 * S(i * 5.1)) % 1.0
            put(o, h + V((sx * (0.24 + 0.85 * u), -0.50 - 0.30 * u, 0.02 + 0.55 * u - 1.65 * u * u)), (0, sx * 0.9 * u, 0), (i < 14) * cry * min(1, 7 * u) * (0.8 + 0.4 * abs(S(i * 3.3))) * (1.0 if h.z + 0.02 + 0.55 * u - 1.65 * u * u > 0.7 else 0.0) * 1.25)
        for i, o in enumerate(O["puf"]):
            u = (t * 0.6 + i / 12) % 1.0
            on = (0.6 < t) if not end else a > 0.9
            put(o, (0.10 + (1 if i % 2 else -1) * (0.62 + 0.18 * S(i * 2.1 + 3 * u)), -0.95, z0 + 0.30 + 0.95 * u), s=(0.35 + 0.65 * u) * min(1, 6 * u, 4 * (1 - u)) if on and i < 8 else 0.0)
        O["gog"].matrix_basis = Y.M @ Y.B @ Y.H @ T((0, 0, 0.185)) @ cena.Matrix.Scale(1.02 / 2.25 if end else 0.0, 4)      # on the head, so it turns with it
        return {"pts": {}, "n": n, "end": end}
    if w == "sala":
        a = t - T_BREAK                                         # the wall breaks at 0
        fall = max(0.0, a)
        for i, o in enumerate(O["mid"]):
            f = max(0.0, fall - 0.03 * (5 - i))
            z = 0.74 + 0.40 * i
            sx = 1 if i % 2 else -1
            put(o, (sx * min(0.38 + 0.52 * (i // 2), 1.9 * f), 0.05, max(0.625, z + 0.6 * f - 5.0 * f * f)), (0, sx * PI / 2 * min(1.0, 2.2 * f), 0), 1.0)
        for i, o in enumerate(O["top"]):
            f = max(0.0, a + 0.10)
            sx = 1 if i else -1
            put(o, (sx * (0.205 + min(1.36, 2.6 * f)), 0.02, max(0.79, 3.04 + 0.9 * f - 5.0 * f * f)), (0, sx * PI * min(1.0, 1.4 * f), 0), 1.0)
        bz = lerp(4.6, 0.60, smooth((a + 0.35) / 0.35)) if a < 0.5 else lerp(0.60, 4.6, smooth((a - 0.5) / 0.5))
        put(O["blade"], (0, 0.05, bz), s=1.0 if -0.6 < a < 1.1 else 0.0)
        mix = smooth((a - 0.5) / 1.4)
        for i, o in enumerate(O["ing"]):
            x, z = -1.55 + 0.42 * (i % 4), 0.95 + 0.62 * (i // 4)
            tx = lerp(x, -x * 0.9 + 0.4 * S(i), 0.5 * mix + 0.35 * mix * S(1.6 * a + i))
            eaten = smooth((a - 2.2 - 0.16 * i) / 0.2)
            put(o, (tx + 0.05 * S(t * 2 + i), -0.12, z + 0.06 * S(t * 2.4 + 2 * i)), s=1 - eaten)
        for i, o in enumerate(O["enz"]):
            x, z = 0.45 + 0.48 * (i % 3) + 0.2 * (i // 3 % 2), 0.98 + 0.66 * (i // 3)
            tx = lerp(x, x - 1.7 + 0.5 * S(1.9 * a + i), mix)
            put(o, (tx + 0.05 * S(t * 2 + i * 2), -0.20, z + 0.08 * C(t * 2.2 + i)), (0, PI + 0.4 * S(t * 3 + i), 0), 1 + 0.10 * S(t * 11 + i) * mix)
        gz = max(0.0, a - 2.4)
        for i, o in enumerate(O["g2"]):
            u = (gz - 0.13 * i) / 3.4
            if u > 0:
                u = u % 1.0
            put(o, (1.5 * S(i * 2.4) * (0.5 + 0.5 * u), -0.55 + 0.1 * C(i), 1.0 + 2.9 * u), s=(0.45 + 0.9 * u) * min(1, 6 * u, 5 * (1 - u)) if u > 0 else 0.0)
        return {"pts": {"i": (-1.0, -0.6, 2.98), "e": (1.0, -0.6, 2.98)}, "a": a}
    if w == "olho":
        a = t - T_EYE
        irr = smooth((a - 1.6) / 1.0) * (1 - smooth((a - 6.2) / 1.2))
        clean = smooth((a - 6.2) / 1.0)
        c = V((0, 0.10, 2.05))
        O["ball"].color = (*[lerp(p, q, irr) for p, q in zip((0.96, 0.95, 0.91), (0.96, 0.62, 0.58))], 1)
        lx, lz = 0.16 * S(t * 1.7) * (1 - irr), -0.28 * (1 - smooth((a - 1.4) / 0.4)) + 0.02 * S(t * 31) * irr
        d = V((S(lx), -C(lx) * C(lz), S(lz)))
        O["iris"].matrix_basis = T(c + d * 1.165) @ R(lx, 4, "Z") @ R(lz, 4, "X")
        bl = max(0.0, 1 - abs((a - 1.55) / 0.16)) if a < 2 else max(0.0, S((a - 2) * 5.5)) ** 8 * irr
        op = lerp(0.95, 0.52, irr) * (1 - 0.95 * bl)
        O["lidu"].matrix_basis = T(c) @ R(-op * 0.95, 4, "X")
        O["lidd"].matrix_basis = T(c) @ R(PI + op * 0.70, 4, "X")
        for i, o in enumerate(O["g3"]):
            u = ((a + 2) * 0.42 + i / 18) % 1.0
            push = smooth((a - 4.6) / 1.0)
            keep = 1 - smooth((a - 4.8 - 0.05 * i) / 0.4)
            put(o, (1.4 * S(i * 2.2) * (1.0 - 0.55 * u) * (1 + push), -1.45 - 0.5 * push, 0.3 + 2.0 * u - 1.0 * push * u), s=(0.7 + 0.6 * u) * min(1, 6 * u, 6 * (1 - u)) * keep)
        flow = smooth((a - 3.4) / 0.5) * (1 - smooth((a - 7.4) / 0.6))
        for i, o in enumerate(O["wash"]):
            u = (t * 0.95 + i / 44 * 3) % 1.0
            q = 1.05 * S(i * 1.9)
            zt = 2.05 + 0.55 - 2.55 * u * u - 0.10 * u
            y = -math.sqrt(max(0.04, 1.42 ** 2 - q * q - max(-1.0, min(1.0, zt - 2.05)) ** 2)) + 0.10 if zt > 1.0 else -1.0 + 0.3 * S(i)
            put(o, (q, y - 0.05, zt), s=flow * min(1, 6 * u) * (1.0 if zt > 0.12 else 0.0) * (0.8 + 0.4 * abs(S(i))))
        put(O["pool"], (0, -0.75, 0.05), s=(0.2 + 1.2 * smooth((a - 3.9) / 3.0),) * 2 + (1.0,) if a > 3.9 else 0.0)
        al = 1.6 < a < 5.6
        put(O["sir"], (-1.22, -0.3, 3.05), (0, 0, 0), 1.0 + 0.14 * max(0.0, S(t * 13)) * al)
        return {"pts": {"g": (0.95, -1.7, 0.95)}, "irr": irr, "clean": clean, "a": a}
    if w == "truque":
        a = t - T_TIPS
        cook = a > 4.0
        put(O["raw"], (-0.98, 0, 0.72), (0, -0.10, 0), 1.0 if not cook else 0.0)
        put(O["cold"], (0.98 if not cook else 9, 0, 0.72), (0, 0.10, 0), pop(a, 0.5, 0.35) if not cook else 0.0)
        put(O["pot"], (0, 0, 0.03), s=1.45 * pop(a, 4.0, 0.35) if cook else 0.0)
        for i, o in enumerate(O["cook"]):
            q = 2 * PI * i / 8 + 0.8 * t
            put(o, ((0.25 + 0.30 * (i % 2)) * C(q), (0.25 + 0.30 * (i % 2)) * S(q), 0.66 + 0.04 * S(t * 5 + i)), (0.3 * S(t * 3 + i), 0, q), 1.25 if cook and a > 4.2 else 0.0)
        for i, o in enumerate(O["stm"]):
            u = (t * 0.55 + i / 8) % 1.0
            put(o, (0.5 * S(i * 2.3 + u), 0, 1.05 + 1.5 * u), s=(0.7 + 1.2 * u) * min(1, 6 * u, 4 * (1 - u)) if a > 4.4 else 0.0)
        for i, o in enumerate(O["pt"]):                         # raw: a lot; chilled: a little
            raw = i < 17
            u = (t * 0.55 + i / (17 if raw else 5)) % 1.0
            x = (-0.98 if raw else 0.98) + 0.55 * S(i * 2.4) * (0.4 + u)
            put(o, (x, -0.40, 0.9 + 1.7 * u), s=(0.5 + 1.0 * u) * min(1, 6 * u, 4 * (1 - u)) * (1.0 if raw else 0.75) if not cook and (raw or a > 0.8) else 0.0)
        return {"pts": {"r": (-0.98, -0.6, 0.10), "c": (0.98, -0.6, 0.10)}, "cook": cook, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "cozinha":
        if row["end"]:
            return ("ZERO LÁGRIMAS", None, TEAL, CREAM)
        n = row["n"]
        return (f"CORTES: {n}", None) if n < 2 else (f"CORTES: {n}", "LÁGRIMAS: PERDI A CONTA", RED, CREAM)
    if w == "sala":
        return ("SEPARADOS: TUDO CALMO", None) if row["a"] < 0 else ("MISTUROU…", None, GOLD, INK) if row["a"] < 2.6 else ("GÁS!", None, RED, CREAM)
    if w == "olho":
        a = row["a"]
        return ("O GÁS CHEGOU", None) if a < 1.6 else ("OLHO EM ALERTA!", None, RED, CREAM) if a < 3.6 else ("LAVANDO…", None, GOLD, INK) if a < 6.6 else ("OLHO LIMPO", None, TEAL, CREAM)
    if not row["cook"]:
        return ("GELADA: MENOS GÁS", None, TEAL, CREAM) if row["a"] > 1.0 else ("CRUA: MUITO GÁS", None)
    return ("COZIDA: ACABOU O PROBLEMA", None, TEAL, CREAM, 54)


EP = dict(
    end=END, title=("POR QUE A CEBOLA", "FAZ CHORAR?"), counter=counter, fstop=3.2,
    shots=[(0, "cozinha", (0, 0, 1.55), 5.6, -5, 7), (T_CELL - 0.7, "cozinha", (0, 0, 1.55), 5.2, 3, 7), (T_CELL, "cozinha", (0.3, -0.8, 1.1), 1.8, 3, 5),
           (T_CELL, "sala", (0, 0, 1.70), 7.2, -4, 5, "cut"), (T_BREAK, "sala", (0, 0, 1.70), 6.9, 0, 5), (T_EYE, "sala", (0, 0, 1.80), 6.7, 5, 5),
           (T_EYE, "olho", (0, 0, 1.85), 6.6, -6, 5, "cut"), (T_EYE + 3.4, "olho", (0, 0, 1.85), 6.0, 0, 5), (T_TIPS, "olho", (0, 0, 1.75), 6.4, 6, 6),
           (T_TIPS, "truque", (0, 0, 1.35), 6.8, -4, 8, "cut"), (T_TIPS + 3.9, "truque", (0, 0, 1.35), 6.5, 2, 8), (T_TIPS + 4.0, "truque", (0, 0, 1.25), 5.8, 2, 20, "cut"), (T_END, "truque", (0, 0, 1.20), 5.5, -3, 22),
           (T_END, "cozinha", (0, 0, 1.55), 5.5, 4, 7, "cut"), (T_CARD - 0.1, "cozinha", (0, 0, 1.55), 5.3, 0, 7), (T_CARD + 1.2, "cozinha", (0, 0, 0.85), 8.4, 0, 7)],
    caps=[(0.0, "CORTOU…"), (1.25, "…CHOROU", GOLD, INK), (3.0, "MAS NINGUÉM ESTÁ TRISTE. ENTÃO?"), (T_CELL, "CADA PEDACINHO TEM DUAS SALAS"), (T_CELL + 2.2, "O QUE TEM NELAS NÃO SE ENCONTRA", GOLD, INK), (T_BREAK, "A FACA QUEBRA A PAREDE", RED, CREAM), (T_BREAK + 1.6, "AS DUAS PARTES SE MISTURAM…"), (T_BREAK + 3.2, "…E VIRAM UM GÁS", RED, CREAM),
          (T_EYE, "O GÁS SOBE ATÉ O OLHO"), (T_EYE + 1.8, "ELE ARDE, E O OLHO SE DEFENDE", RED, CREAM), (T_EYE + 3.8, "A LÁGRIMA VEM LAVAR", TEAL, CREAM), (T_EYE + 6.4, "CHORAR É A FAXINA DO OLHO", GOLD, INK), (T_TIPS, "GELAR ANTES AJUDA?"), (T_TIPS + 1.6, "SAI MENOS GÁS, MAS HÁ QUEM DISCORDE"), (T_TIPS + 4.0, "COZINHAR DESFAZ A ENZIMA", TEAL, CREAM), (T_TIPS + 5.8, "E A CEBOLA PARA DE ATACAR", GOLD, INK), (T_END, "TEM GENTE QUE VAI DE ÓCULOS"), (T_END + 2.2, "QUAL É O SEU TRUQUE?", GOLD, INK)],
    tags=[(T_CELL + 0.5, T_BREAK, "i", "INGREDIENTE", GOLD, INK, 0, 34), (T_CELL + 0.9, T_BREAK, "e", "ENZIMA", NAVY, CREAM, 0, 34), (T_EYE + 0.3, T_EYE + 4.4, "g", "GÁS", TEAL, CREAM, 0, 34), (T_TIPS + 0.3, T_TIPS + 4.0, "r", "CRUA", CREAM, INK, 10, 34), (T_TIPS + 0.8, T_TIPS + 4.0, "c", "GELADA", NAVY, CREAM, 10, 34)],
    card=(T_CARD, [(RED, "A FACA QUEBRA AS SALINHAS", "duas partes se misturam e viram gás"), (TEAL, "A LÁGRIMA LAVA O OLHO", "é defesa, não tristeza"), (GOLD, "COZINHAR DESFAZ A ENZIMA", "gelar antes também pode ajudar")], "PRÓXIMO: 16 AMANHECERES NO MESMO DIA?"),
    cues=[*[(c, "clonk.wav", 0.45) for c in CUT], (1.3, "squeak.wav", 0.3), (2.0, "splash.wav", 0.22), (T_CELL - 0.3, "puff.wav", 0.4), (T_CELL + 0.6, "clink.wav", 0.3), (T_CELL + 0.95, "clink.wav", 0.3), (T_BREAK, "wall_fall.wav", 0.4), (T_BREAK, "clonk_big.wav", 0.5), (T_BREAK + 1.6, "boing.wav", 0.35), (T_BREAK + 2.6, "puff.wav", 0.5), (T_BREAK + 3.2, "puff.wav", 0.45),
          (T_EYE, "zip-up.wav", 0.3), *[(T_EYE + 1.7 + 0.4 * i, "ding.wav", 0.45) for i in range(4)], (T_EYE + 3.5, "splash.wav", 0.4), (T_EYE + 3.7, "rain_short.wav", 0.3), (T_EYE + 6.5, "sparkle.wav", 0.5), (T_TIPS, "puff.wav", 0.3), (T_TIPS + 0.5, "clink.wav", 0.5), (T_TIPS + 4.0, "clonk_big.wav", 0.35), (T_TIPS + 4.4, "sparkle.wav", 0.35), *[(T_END + 0.9 + 0.7 * i, "clonk.wav", 0.3) for i in range(6)], (T_END + 2.2, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

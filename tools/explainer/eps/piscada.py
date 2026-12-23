"""CuboLab EP61: "Quanto da sua vida você passa piscando?" Facts and sources: docs/explainer/SLATE3.md.
15 blinks a minute x 60 x 16 h = 14.400 a day; x 0,15 s = 36 minutes a day; x 365 x 80 = 2,0 years with the eyes shut."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, V, Boneco, ball, blob, box, copy, cyl, empty, glass, join, lathe, lerp, mat, mesh, pop, prism, put, ramp, ring, show, smooth, tint, tube  # noqa: E402,F401

END = 41.5
T_ONE, T_DAY, T_SAND, T_YEAR, T_READ, T_END, T_CARD = 4.6, 10.4, 16.2, 22.0, 27.6, 33.4, 36.4
BL = [0.55, 2.2, 3.6]                                           # the blinks of the big eye in the hook
SLOW = T_ONE + 0.7                                              # one blink, stretched: 0,15 s take 3,6 s here
READ = [T_READ + 0.7, T_READ + 1.7, T_READ + 2.7, T_READ + 3.7, T_READ + 4.7]


def lidk(t):
    """How far the big eye is shut, 0 to 1."""
    k = 0.0
    for b in BL + [T_END + 0.5, T_END + 1.6]:
        d = t - b
        k = max(k, smooth(d / 0.09 + 1) if d < 0 else smooth(1 - (d - 0.05) / 0.16))
    u = (t - SLOW) / 3.6
    if 0 < u < 1:
        k = max(k, smooth(u / 0.36) if u < 0.36 else 1.0 if u < 0.52 else smooth((1 - u) / 0.48))
    return k


def build(st):
    M = st.M
    skin = mat("eskin", (0.86, 0.60, 0.44))
    skin2 = mat("eskin2", (0.72, 0.44, 0.33))
    white, iris, dark = mat("ewhite", (0.95, 0.93, 0.89), 0.25, clay=0.03), mat("iris", (0.05, 0.50, 0.48), 0.25, clay=0.10), mat("pupil", (0.01, 0.01, 0.012), 0.15, clay=0)
    shine = mat("shine", (1, 1, 1), emit=(1, 1, 1), strength=1.3, clay=0)
    O = {}
    # ---- the big eye on its stand
    st.set("eye", 5.8, 4.4, (0.86, 0.74, 0.58), (0.20, 0.42, 0.47))
    lathe("foot", [(0, 0.03), (0.95, 0.03), (0.95, 0.15), (0.40, 0.25), (0.22, 0.5), (0.22, 1.0), (0, 1.0)], M["shelf"])
    O["ball"] = ball("eyeball", (0, 0, 2.25), 1.25, white, 64)
    P = []
    for r, y, m in ((0.56, -1.135, dark), (0.52, -1.150, iris), (0.25, -1.215, dark)):
        d = lathe("irisd", [(0, 0.10), (r * 0.7, 0.085), (r, 0.0), (r * 0.98, -0.05), (0, -0.05)], m, seg=48)
        d.rotation_euler.x = PI / 2
        d.location = (0, y, 0)
        P.append(d)
    for x, z, r in ((-0.17, 0.20, 0.085), (0.14, -0.15, 0.045)):
        P.append(blob("shine", (x, -1.285, z), (r, 0.03, r), shine, 16))
    O["iris"] = join("irisg", P, (0, 0, 2.25))

    def lid(sgn):
        """Half a shell that turns round the x axis."""
        vs, fs, n, m_ = [], [], 40, 14
        for rr in (1.40, 1.27):
            for j in range(m_ + 1):
                b = PI / 2 * j / m_
                for i in range(n + 1):
                    a = PI * i / n
                    vs.append((-rr * math.cos(a), -rr * math.sin(a) * math.cos(b), sgn * rr * math.sin(a) * math.sin(b)))
        w = n + 1
        k = w * (m_ + 1)
        for j in range(m_):
            for i in range(n):
                p = j * w + i
                fs += [(p, p + 1, p + w + 1, p + w), (k + p, k + p + w, k + p + w + 1, k + p + 1)]
        for i in range(n):
            fs += [(i, k + i, k + i + 1, i + 1), (m_ * w + i, m_ * w + i + 1, k + m_ * w + i + 1, k + m_ * w + i)]
        o = mesh("lid", vs, fs, skin)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data)
        bm.free()
        g = empty("lidg", (0, 0, 2.25))
        o.parent = g
        rim = tube("rim", [(-1.35 * math.cos(PI * i / 40), -1.35 * math.sin(PI * i / 40), 0) for i in range(41)], 0.075, skin2)
        rim.parent = g
        if sgn > 0:
            for i in range(9):                                  # lashes
                a = PI * (0.16 + 0.68 * i / 8)
                p, d = V((-1.36 * math.cos(a), -1.36 * math.sin(a), 0)), V((-math.cos(a), -math.sin(a), 0))
                q = tube("lash", [p, p + d * 0.20 + V((0, 0, 0.03)), p + d * 0.36 + V((0, 0, 0.16))], 0.042, M["dark"], taper=[1, 0.8, 0.25])
                q.parent = g
        return g
    O["up"], O["lo"] = lid(1), lid(-1)
    back = lathe("socket", [(1.30, 0), (1.62, 0.02), (1.72, 0.14), (1.62, 0.30), (1.30, 0.32)], skin2, (0, 0.28, 2.25), 64)
    back.rotation_euler.x = PI / 2
    brow = tube("brow", cena.bez([(-1.25, -0.55, 3.78), (-0.5, -0.80, 4.14), (0.4, -0.80, 4.16), (1.25, -0.50, 3.80)], 20), 0.15, M["hair"][0], taper=[0.5 + 0.5 * math.sin(PI * (0.1 + 0.8 * i / 20)) for i in range(21)])
    O["brow"] = brow
    O["you"] = Boneco(M, you=True, s=1.0)
    # ---- a day: the wall of blinks
    st.set("day", 6.2, 4.6, (0.80, 0.70, 0.56), (0.26, 0.34, 0.52))
    O["you2"] = Boneco(M, you=True, s=1.9)
    O["sun"] = ball("sun", (0, 0, 0), 0.42, mat("sunm", (1.0, 0.72, 0.15), emit=(1.0, 0.62, 0.10), strength=0.9))
    O["moon"] = ball("moon", (0, 0, 0), 0.36, mat("moonm", (0.85, 0.86, 0.92), emit=(0.7, 0.75, 0.95), strength=0.5))
    box("beam", (0, 1.4, 0.9), (4.6, 0.3, 1.7), mat("hill", (0.40, 0.56, 0.32)), 0.12)
    for x, s in ((-1.7, 1.0), (1.5, 1.25), (2.0, 0.8)):
        box("trunk", (x, 1.35, 1.95), (0.14, 0.14, 0.5), M["shelf"], 0.03)
        ball("tree", (x, 1.35, 2.35), 0.36 * s, M["leaf"], 24)
    # ---- minutes: a clock face, 36 minutes of it filled
    st.set("clock", 5.8, 4.4, (0.86, 0.76, 0.60), (0.62, 0.30, 0.22))
    c = [cyl("cl", (0, 0, 0), 1.55, 0.35, M["white"], 72, (PI / 2, 0, 0)), ring("clr", (0, -0.15, 0), 1.55, 0.12, M["dark"], (PI / 2, 0, 0), 72)]
    for i in range(12):
        a = PI / 2 - 2 * PI * i / 12
        b = box("tick", (1.28 * math.cos(a), -0.19, 1.28 * math.sin(a)), (0.05, 0.03, 0.22 if i % 3 == 0 else 0.13), M["dark"], 0.01)
        b.rotation_euler.y = PI / 2 - a
        c.append(b)
    O["wedge"] = []
    for i in range(36):
        a0, a1 = PI / 2 - 2 * PI * i / 60, PI / 2 - 2 * PI * (i + 1) / 60
        O["wedge"].append(prism("wedge", [(0, 0), (1.08 * math.cos(a0), 1.08 * math.sin(a0)), (1.08 * math.cos(a1), 1.08 * math.sin(a1))][::-1], 0.05, M["accent"], (0, -0.20, 0), 0.0))
        c.append(O["wedge"][-1])
    O["hand"] = box("chand", (0, 0, 0), (0.075, 0.04, 1.25), M["red"], 0.015)
    O["hand"].data.transform(cena.T((0, 0, 0.50)))
    O["hand"].location = (0, -0.27, 0)
    c += [O["hand"], cyl("hub", (0, -0.28, 0), 0.10, 0.10, M["dark"], 24, (PI / 2, 0, 0))]
    join("clock", c, (0, 0.2, 2.35))
    for x in (-0.9, 0.9):
        box("leg", (x, 0.2, 0.55), (0.22, 0.30, 1.1), M["shelf"], 0.05)
    O["you3"] = Boneco(M, you=True, s=1.0)
    # ---- eighty years: a ruler of life
    st.set("life", 6.0, 4.8, (0.86, 0.76, 0.60), (0.20, 0.42, 0.47))
    O["yr"] = []
    for i in range(80):
        b = box("yr", (0, 0, 0), (0.40, 0.40, 0.34), tint(f"yr{i}") if i == 0 else None or bpy_tint(st), 0.07)
        x, y, z = -1.62 + 0.46 * (i % 8), 0.55, 0.25 + 0.385 * (i // 8)
        b.location = (x, y, z)
        O["yr"].append((b, V((x, y, z))))
    O["you4"] = Boneco(M, you=True, s=1.15)
    # ---- reading on a screen
    st.set("read", 5.8, 4.6, (0.55, 0.42, 0.34), (0.13, 0.17, 0.30), light=0.55)
    box("bed", (0.0, 0.6, 0.30), (3.6, 1.6, 0.5), mat("sofa", (0.62, 0.32, 0.25)), 0.16)
    box("bedb", (0.0, 1.35, 1.05), (3.6, 0.4, 1.4), mat("sofa2", (0.56, 0.28, 0.22)), 0.16)
    for x in (-1.75, 1.75):
        box("beda", (x, 0.6, 0.62), (0.36, 1.6, 0.95), mat("sofa3", (0.56, 0.28, 0.22)), 0.14)
    O["you5"] = Boneco(M, you=True, s=2.0)
    ph = [box("ph", (0, 0, 0), (0.34, 0.045, 0.56), M["dark"], 0.03), box("phs", (0, 0.026, 0), (0.29, 0.01, 0.49), mat("screen", (0.6, 0.85, 1.0), emit=(0.55, 0.80, 1.0), strength=3.0, clay=0), 0.008)]
    O["ph"] = join("phone", ph)
    li = cena.bpy.data.lights.new("scr", "AREA")
    li.energy, li.color, li.size = 8, (0.55, 0.80, 1.0), 0.6
    O["scr"] = cena._add(cena.bpy.data.objects.new("scr", li))
    O["scr"].visible_camera = False
    return O


_tint = {}


def bpy_tint(st):
    if "m" not in _tint:
        _tint["m"] = tint("yrm")
    return _tint["m"]


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "eye":
        k = lidk(t)
        gx, gz = 0.22 * S(t * 0.9), 0.05 + 0.08 * S(t * 1.3)
        if t > T_END:
            gx, gz = 0.0, 0.0
        O["iris"].rotation_euler = (-gz, 0, gx)
        O["up"].rotation_euler.x = math.radians(lerp(-52, 6, k))
        O["lo"].rotation_euler.x = math.radians(lerp(38, 4, k))
        O["brow"].location.z = -0.16 * k + 0.12 * (t > T_END) * (1 - k)
        n = sum(t >= b for b in BL)
        jump = max([max(0.0, 1 - abs((t - b - 0.12) / 0.16)) for b in BL + [T_END + 0.5, T_END + 1.6]] + [0.0])
        O["you"].set((1.52, -1.35, 0.03 + 0.14 * jump), -0.35 if t < T_END else 0.0, armL=(0.2 + 2.0 * jump, 0.2 + 0.4 * jump), armR=(0.2 + 2.0 * jump, 0.2 + 0.4 * jump) if t < T_END else (1.45, 0.1), look=(-0.25 if t < T_END else 0.0, 0.25 if t < T_END else 0.0), mouth="o" if jump > 0.1 else "smile", brow=0.5, t=t)
        ms = 150 * min(1.0, max(0.0, (t - SLOW) / 3.6))
        return {"pts": {"you": O["you"].top(1.0)}, "n": n, "ms": ms}
    if w == "day":
        u = ramp(t, T_DAY, T_SAND - 1.0) * 0.5 + 0.5 * min(1, max(0, (t - T_DAY) / (T_SAND - 1.0 - T_DAY)))
        a = PI * (1.05 - 1.10 * u)
        O["sun"].location = (1.75 * C(a), 1.9, 1.35 + 2.60 * S(a))
        nt = ramp(u, 0.80, 0.95)
        put(O["moon"], (-0.95, 1.9, 1.0 + 2.6 * nt), s=1.0)
        sky = [(0.0, (0.80, 0.50, 0.36)), (0.22, (0.36, 0.58, 0.76)), (0.62, (0.36, 0.58, 0.76)), (0.80, (0.80, 0.40, 0.26)), (0.93, (0.07, 0.09, 0.20)), (1.01, (0.05, 0.07, 0.17))]
        i = max(j for j, q in enumerate(sky[:-1]) if q[0] <= u)
        st.sets["day"]["wall"].color = (*V(sky[i][1]).lerp(V(sky[i + 1][1]), (u - sky[i][0]) / (sky[i + 1][0] - sky[i][0])), 1)
        for o, p, size, e, col in st.lights:
            o.data.energy *= 0.55 + 0.45 * max(0.0, S(a))
        fast = abs(S(t * 11.0)) ** 6
        O["you2"].set((0, -0.55, 0.03), 0.10 * S(t * 0.7), armL=(0.15, 0.1), armR=(0.15, 0.1), eyes=1.0 - 0.9 * fast, look=(0.35 * S(t * 0.8), 0.08), mouth="flat" if u > 0.8 else "smile", tilt=0.05 * S(t))
        return {"pts": {"you": O["you2"].top(0.9)}, "blinks": 14400 * u, "h": 7 + 16 * u}
    if w == "clock":
        u = min(1.0, max(0.0, (t - T_SAND - 0.7) / 3.0))
        n = 36 * smooth(u)
        for i, o in enumerate(O["wedge"]):
            show(o, n > i + 0.3)
        O["hand"].rotation_euler.y = 2 * PI * n / 60
        k = u >= 1.0
        O["you3"].set((1.55, -1.2, 0.03 + 0.08 * max(0, S(t * 9)) * k), -0.25, armR=(0.3, 0.2), armL=(1.9, 0.5) if not k else (2.7, 0.3), look=(-0.2, 0.3), mouth="o" if k else "smile", brow=0.7, t=t)
        return {"pts": {}, "min": n}
    if w == "life":
        grow = (t - T_YEAR - 0.1) / 1.7
        hot = ramp(t, T_YEAR + 2.3, T_YEAR + 2.7)
        for i, (b, p) in enumerate(O["yr"]):
            k = pop(grow, i / 80, 0.18)
            two = i in (4 * 8 + 3, 4 * 8 + 4)
            out = hot * two * (0.75 + 0.05 * S(t * 5))
            put(b, p + V((0, -out, 0)), s=max(1e-3, k) * (1 + 0.30 * hot * two))
            c = V((0.90, 0.82, 0.66)).lerp(V((0.80, 0.68, 0.50)), (i % 8 + i // 8) % 2)
            c = c.lerp(V((0.02, 0.62, 0.58)), hot) if two else c * (1 - 0.35 * hot)
            b.color = (*c, 1)
        O["you4"].set((1.45, -1.5, 0.03), -0.30, armL=(2.2 * hot, 0.35), look=(-0.25, 0.25), mouth="o" if hot > 0.5 else "smile", brow=0.8 * hot, t=t)
        return {"pts": {"two": (0.0, -0.4, 0.25 + 0.385 * 4 + 0.32)}, "yrs": min(80, max(0, int(grow * 80)))}
    if w == "read":
        k = max([max(0.0, 1 - abs(t - READ[4] - 0.4) / 0.10), 0.0])
        dry = ramp(t, T_READ + 2.6, T_READ + 4.4)
        O["you5"].set((0, 0.42, 0.13), 0.0, armL=(1.05, -0.10), armR=(1.05, -0.10), look=(0.02 * S(t), -0.16), eyes=(1.12 - 0.20 * dry) * (1 - 0.95 * k), sit=1.0, mouth="flat", brow=0.3 - 0.8 * dry, lean=0.10, arrow=False)
        h0, h1 = O["you5"].hand(0).translation, O["you5"].hand(1).translation
        c = (h0 + h1) / 2
        x = st.sets["read"]["x"]
        O["ph"].location = (c.x, c.y - 0.12, c.z + 0.30)
        O["ph"].rotation_euler = (-0.35, 0, 0)
        O["scr"].location = (c.x, c.y - 0.02, c.z + 0.42)
        O["scr"].rotation_euler = (V((c.x, 0.1, 2.25)) - O["scr"].location).to_track_quat("-Z", "Y").to_euler()
        return {"pts": {"eye": (0.0, -0.5, 2.55)}}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "eye":
        if t < T_ONE:
            return (f"PISCADAS: {row['n']}",)
        if t < T_DAY:
            return (f"{row['ms'] / 1000:.2f}".replace(".", ",") + " SEGUNDO", "CÂMERA LENTA")
        return ("VOCÊ PISCOU AGORA?", None, TEAL, CREAM)
    if w == "day":
        n = int(row["blinks"]) // 10 * 10
        return (f"PISCADAS HOJE: {cena.hud.num(n)}", f"{int(row['h']):02d}:{int(row['h'] % 1 * 60):02d}") if row["blinks"] < 14390 else ("CERCA DE 14 MIL PISCADAS", "SÓ HOJE", TEAL, CREAM)
    if w == "clock":
        return (f"OLHOS FECHADOS: {row['min']:.0f} MIN", "POR DIA, ACORDADO", TEAL if row["min"] > 35.5 else CREAM, CREAM if row["min"] > 35.5 else INK)
    if w == "life":
        return ("2 ANOS DE OLHOS FECHADOS", "SÓ PISCANDO", TEAL, CREAM) if t > T_YEAR + 2.5 else (f"SUA VIDA: {row['yrs']} ANOS", None)
    return ("SÓ 3 OU 4 PISCADAS POR MINUTO", "LENDO", RED, CREAM, 54)


EP = dict(
    end=END, title=("QUANTO DA SUA VIDA", "VOCÊ PASSA PISCANDO?"), counter=counter, fstop=3.2,
    shots=[(0, "eye", (0.15, 0, 2.15), 7.0, -8, 6), (T_ONE, "eye", (0.15, 0, 2.15), 6.6, 0, 6), (T_ONE + 0.9, "eye", (0.28, 0, 2.15), 6.2, 4, 6), (T_DAY, "eye", (0.28, 0, 2.15), 6.0, 7, 6),
           (T_DAY, "day", (0, 0, 2.20), 7.6, -4, 9, "cut"), (T_SAND, "day", (0, 0, 2.20), 7.2, 4, 9),
           (T_SAND, "clock", (0.1, 0, 2.10), 7.0, 6, 8, "cut"), (T_YEAR, "clock", (0.1, 0, 2.15), 6.5, 0, 8),
           (T_YEAR, "life", (0.05, 0, 1.95), 7.4, 12, 11, "cut"), (T_READ, "life", (0.05, 0, 1.95), 6.8, 4, 11),
           (T_READ, "read", (0, 0, 1.95), 6.6, -14, 10, "cut"), (T_END, "read", (0, 0, 2.15), 4.6, -4, 8),
           (T_END, "eye", (0.15, 0, 2.15), 6.8, 0, 6, "cut"), (T_CARD - 0.1, "eye", (0.15, 0, 2.15), 6.6, 0, 6), (T_CARD + 1.3, "eye", (0.15, 0, 1.05), 8.2, 0, 6)],
    caps=[(0.0, "PISCOU!", GOLD, INK), (1.3, "VOCÊ NEM PERCEBE…"), (T_ONE, "UMA PISCADA, BEM DEVAGAR"), (SLOW + 1.4, "NESSA HORA VOCÊ NÃO VÊ NADA", RED, CREAM), (SLOW + 3.7, "CERCA DE 15 POR MINUTO"),
          (T_DAY, "DO CAFÉ DA MANHÃ ATÉ DORMIR…"), (T_SAND - 1.1, "CERCA DE 14 MIL!", TEAL, CREAM), (T_SAND, "SOMANDO TODAS AS DE HOJE…"), (T_SAND + 3.6, "36 MINUTOS NO ESCURO", TEAL, CREAM),
          (T_YEAR, "E EM 80 ANOS?", GOLD, INK), (T_YEAR + 2.4, "2 ANOS INTEIROS!", TEAL, CREAM), (T_READ, "MAS OLHA O QUE A TELA FAZ…"), (T_READ + 2.4, "LENDO, VOCÊ QUASE NÃO PISCA", RED, CREAM), (T_READ + 4.3, "AÍ O OLHO RESSECA"), (T_END, "E AGORA?", GOLD, INK)],
    tags=[(T_YEAR + 2.7, T_READ, "two", "2 ANOS", TEAL, CREAM, -36, 40)],
    card=(T_CARD, [(TEAL, "CERCA DE 14 MIL POR DIA", "15 por minuto, 16 horas acordado"), (GOLD, "36 MINUTOS POR DIA NO ESCURO", "cerca de 0,15 segundo cada piscada"), (NAVY, "2 ANOS EM 80", "só de olhos fechados, piscando")], "PRÓXIMO: POR QUE A PIPOCA ESTOURA?"),
    cues=[(BL[0], "clonk.wav", 0.55), (BL[1], "clonk.wav", 0.5), (BL[2], "clonk.wav", 0.5), (1.3, "puff.wav", 0.3), (T_ONE, "slide-down.wav", 0.45), (SLOW + 1.35, "stomp.wav", 0.4), (SLOW + 3.7, "ding.wav", 0.45), (T_DAY, "zip-up.wav", 0.4),
          *[(T_DAY + 0.5 + 0.40 * i, "squeak.wav", 0.10) for i in range(10)], (T_SAND - 1.1, "ding.wav", 0.6), (T_SAND, "puff.wav", 0.4), (T_SAND + 0.7, "zip-up.wav", 0.35), (T_SAND + 3.6, "sparkle.wav", 0.5), (T_YEAR, "boing.wav", 0.35), (T_YEAR + 0.2, "zip-up.wav", 0.35), (T_YEAR + 2.4, "power-up.wav", 0.5),
          (T_READ, "slide-down.wav", 0.35), (T_READ + 2.4, "squeak.wav", 0.4), (T_READ + 4.3, "puff.wav", 0.4), (T_END, "ding.wav", 0.45), (T_END + 0.5, "clonk.wav", 0.5), (T_END + 1.6, "clonk.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

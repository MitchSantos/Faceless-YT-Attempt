"""CuboLab EP64: "Por que você não se faz cócegas?" Facts and sources: docs/explainer/SLATE3.md."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, cyl, empty, glass, join, lathe, lerp, mat, pop, prism, put, ramp, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_ME, T_IN, T_OUT, T_ROB, T_END, T_CARD = 4.6, 9.6, 17.0, 22.6, 32.4, 36.8
SUN_A, SUN_B = (0.93, 0.36, 0.44), (0.10, 0.62, 0.58)


def feather(name, m, m2, L=0.8):
    """A clay feather: handle at the origin, tip along +Z."""
    n = 14
    side = [(0.095 * math.sin(PI * (i / n) ** 0.75) + 0.004, L * (0.30 + 0.70 * i / n)) for i in range(n + 1)]
    poly = side + [(-x, z) for x, z in side[::-1]]
    vane = prism(name + "_v", poly, 0.026, m, bevel=0.010)
    tip = prism(name + "_t", [(x * 1.05, z) for x, z in side[-6:]] + [(-x * 1.05, z) for x, z in side[-6:][::-1]], 0.032, m2, bevel=0.010)
    sh = tube(name + "_s", [(0, 0, -0.06), (0, 0, L * 0.92)], 0.017, m2)
    return join(name, [vane, tip, sh])


def aim(o, a, b, spin=0.0):
    """Handle at a, pointing to b."""
    d = V(b) - V(a)
    o.matrix_basis = T(V(a)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ R(spin, 4, "Z")


def barefoot(b, skin):
    for g in b.leg:
        for o in g.children:
            if o.name.startswith("shoe"):
                o.data.materials[0] = skin


def build(st):
    M = st.M
    O = {}
    skin = M["skin"][1]
    fm, ft = mat("fea", (0.96, 0.93, 0.86)), mat("feat", SUN_A)
    # ---- the foot and the feather
    st.set("pe", 5.6, 4.4, (0.86, 0.74, 0.58), (0.20, 0.42, 0.47))
    cyl("stool", (-0.72, 0.15, 0.40), 0.52, 0.74, M["shelf"], 48)
    cyl("cush", (-0.72, 0.15, 0.80), 0.55, 0.12, mat("cush", (0.86, 0.36, 0.27)), 48)
    O["you"] = Boneco(M, you=True, s=1.95)
    barefoot(O["you"], skin)
    O["pal"] = Boneco(M, 3, 3, 2, 1, s=1.55, long_hair=True)
    O["f1"] = feather("f1", fm, ft, 0.85)
    # ---- inside the head
    st.set("cuca", 5.6, 4.4, (0.93, 0.62, 0.52), (0.20, 0.42, 0.47))
    W, H, z0 = 1.86, 1.72, 2.15
    pts = [((abs(math.cos(a)) ** 0.42) * math.copysign(W, math.cos(a)), 0.0, z0 + (abs(math.sin(a)) ** 0.42) * math.copysign(H, math.sin(a))) for a in [2 * PI * i / 72 for i in range(72)]]
    tube("skull", pts, 0.20, skin, True)
    prism("inside", [(x * 0.99, z) for x, _, z in pts], 0.10, mat("inside", (0.80, 0.42, 0.42)), (0, 1.10, 0), 0.0)
    hair = [((abs(math.cos(a)) ** 0.42) * math.copysign(W + 0.06, math.cos(a)), 0.0, z0 + 0.10 + (abs(math.sin(a)) ** 0.42) * (H + 0.10)) for a in [PI * (0.10 + 0.80 * i / 40) for i in range(41)]]
    tube("hairt", hair, 0.27, M["hair"][0], taper=[0.6 + 0.4 * math.sin(PI * i / 40) for i in range(41)])
    box("fl", (0, 0.45, 0.62), (3.3, 1.5, 0.12), mat("flb", (0.90, 0.56, 0.50)), 0.05)
    ko = [lathe("kn", [(0, 0.0), (0.62, 0.0), (0.62, 0.16), (0.52, 0.24), (0, 0.24)], M["white"], seg=56), box("kp", (0, 0.34, 0.24), (0.10, 0.42, 0.08), M["red"], 0.03)]
    O["knob"] = empty("knobt", (0, 0.92, 2.92))
    O["knob"].rotation_euler = (PI / 2, 0, 0)
    O["kn"] = join("kng", ko)
    O["kn"].parent = O["knob"]
    for i in range(11):
        a = math.radians(225 - 27 * i)
        d = ball("kd", (0.80 * math.cos(a), 0.92, 2.92 + 0.80 * math.sin(a)), 0.045 + 0.004 * i, tint("kdm"), 16)
        O.setdefault("dots", []).append(d)
    O["op"] = Boneco(M, 4, 2, 3, 2, s=1.05, cap=mat("opcap", (0.93, 0.62, 0.20)))
    for s, m in ((-1, mat("pa", SUN_B)), (1, mat("pb", SUN_A))):     # the two pipes
        tube("pipe", bez([(s * 2.35, 0.30, 1.70), (s * 1.75, 0.30, 1.70), (s * 1.42, 0.30, 1.62), (s * 1.32, 0.30, 1.40)], 20), 0.165, m)
        ring("pipel", (s * 1.32, 0.30, 1.36), 0.17, 0.045, m)
    box("desk", (0, -0.42, 0.90), (1.5, 0.30, 0.46), M["shelf"], 0.05)
    O["lamp"] = ball("lamp", (0, -0.45, 1.20), 0.13, tint("lampm", 0.8, False), 28)
    O["msg"] = join("msg", [box("env", (0, 0, 0), (0.46, 0.10, 0.32), mat("env", (0.80, 0.95, 0.92)), 0.03), prism("envf", [(-0.20, 0.13), (0.20, 0.13), (0, -0.03)], 0.03, mat("pa2", SUN_B), (0, -0.06, 0), 0.006)])
    O["touch"] = join("touch", [ball("tb", (0, 0, 0), 0.17, mat("pb2", SUN_A), 28)] + [ball("tb2", (0.17 * math.cos(a), 0, 0.17 * math.sin(a)), 0.055, mat("pb3", (0.98, 0.70, 0.72)), 16) for a in [2 * PI * i / 7 for i in range(7)]])
    # ---- the robot of the experiment
    st.set("robo", 5.8, 4.4, (0.86, 0.76, 0.60), (0.24, 0.32, 0.50))
    O["you3"] = Boneco(M, you=True, s=1.5)
    metal, joint = mat("metal", (0.80, 0.82, 0.86), 0.35), mat("joint", (0.93, 0.62, 0.20))
    box("cons", (-1.12, -0.66, 0.29), (0.86, 0.46, 0.52), M["shelf"], 0.06)
    O["lev"] = empty("lev", (-1.02, -0.56, 0.54))
    for o in (cyl("lst", (0, 0, 0.13), 0.042, 0.28, metal, 20), ball("lkn", (0, 0, 0.30), 0.10, M["red"], 24)):
        o.parent = O["lev"]
    lathe("rb", [(0, 0.03), (0.46, 0.03), (0.46, 0.20), (0.30, 0.32), (0.26, 0.62), (0, 0.62)], metal, (1.38, 0.10, 0))
    ball("rs", (1.38, 0.10, 0.72), 0.24, joint, 32)
    O["l1"] = tube("l1", [(0, 0, 0), (0, 0, 1.0)], 0.125, metal)
    O["l2"] = tube("l2", [(0, 0, 0), (0, 0, 1.0)], 0.10, metal)
    O["je"], O["jw"] = ball("je", (0, 0, 0), 0.19, joint, 28), ball("jw", (0, 0, 0), 0.13, joint, 24)
    O["f2"] = feather("f2", fm, ft, 0.62)
    box("mt", (0.10, 1.35, 3.30), (3.3, 0.16, 0.46), M["dark"], 0.08)
    O["bar"] = []
    for i in range(12):
        b = box("seg", (0.10 - 1.49 + 0.27 * i, 1.24, 3.30), (0.225, 0.08, 0.30), tint("segm", 0.35, False), 0.03)
        O["bar"].append(b)
    for x in (-1.2, 1.4):
        cyl("mtl", (x, 1.40, 1.55), 0.05, 3.1, M["dark"], 16)
    return O


def bone(o, a, b):
    d = V(b) - V(a)
    o.matrix_basis = T(V(a)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ cena.Matrix.Diagonal((1, 1, d.length, 1))


STEPS = [(T_ROB + 1.0, 0.0), (T_ROB + 4.0, 0.1), (T_ROB + 5.9, 0.2), (T_ROB + 7.7, 0.3)]


def delay(t):
    return max([d for a, d in STEPS if t >= a] or [0.0])


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "pe":
        me = T_ME <= t < T_IN or t > T_END                       # who holds the feather
        end = t > T_END
        lol = 0.0 if me else ramp(t, 0.0, 0.25)
        f = 0.80
        shake = lol * S(t * 26)
        O["you"].set((-0.72, 0.15, 0.31), f + 0.03 * shake, sit=1.0, armL=(0.35 + 0.9 * lol + 0.12 * shake, 0.35 + 0.35 * lol) if not me else (1.18 + 0.05 * S(t * 7), -0.10), armR=(0.5 + 0.9 * lol - 0.12 * shake, 0.45 + 0.35 * lol) if not me else (0.25, 0.22),
                     mouth="laugh" if not me else "smile" if end and t > T_END + 2.2 else "flat", eyes=0.18 if not me else 1.0, brow=0.8 * lol if not me else 0.5 * (t > T_ME + 1.6), lean=0.22 * lol + 0.05 * shake if not me else -0.10,
                     arrow=False, look=(0.0, 0.18 * lol) if not me else (-0.10, -0.20 if t < T_ME + 2.4 or end else 0.05), tilt=0.12 * S(t * 9) * lol + (0.12 if me and T_ME + 2.6 < t < T_IN else 0.0), t=t if me else None)
        d = V((S(f), -C(f), 0))
        k = 1.95
        sole = V((-0.72, 0.15, 0.31 + 0.30 * k)) + d * (0.31 * k + 0.02) + V((0, 0, 0.02)) + V((0.085 * k * C(f) * -1, 0.085 * k * S(f) * -1, 0))
        wig = V((0.03 * S(t * 13), 0.02 * C(t * 13), 0.07 * S(t * 13)))
        if not me:
            O["pal"].set((1.28, -0.62, 0.03), -PI / 2 + 0.45, armL=(1.38 + 0.06 * S(t * 13), 0.0), armR=(1.30 + 0.06 * S(t * 13), 0.12), mouth="laugh" if t % 2 < 1.1 else "smile", brow=0.6, look=(0.05, -0.05), t=t)
            h = O["pal"].hand(0).translation
            aim(O["f1"], h, sole + wig + d * 0.02 + V((0, 0, 0.05)), 0.6)
        else:
            O["pal"].set((1.28, -0.10, 0.03), -PI / 2 + 0.55, armL=(0.1, 0.05), armR=(0.1, 0.05), mouth="o" if t < T_IN - 1 else "flat", brow=0.6, look=(0.0, -0.08), t=t)
            h = O["you"].hand(0).translation
            aim(O["f1"], h, sole + wig * 0.8 + V((0, 0, 0.10)) + d * 0.03, 0.6)
        return {"pts": {"foot": tuple(sole)}, "me": me}
    if w == "cuca":
        B = t >= T_OUT
        t0 = T_OUT if B else T_IN
        a_msg, a_t = t0 + 0.9, t0 + (1.3 if B else 3.9)
        vol = 1.0 if B else 1.0 - 0.9 * smooth((t - a_msg - 1.3) / 0.9)

        def fall(o, s, t1, x1):
            u = t - t1
            if u < 0 or u > 3.0:
                put(o, s=0.0)
                return
            z = max(0.92, 1.36 - 4.0 * max(0.0, u - 0.05) ** 2)
            q = smooth((u - 0.30) / 0.55)
            put(o, (s * lerp(1.32, x1, q), 0.30 - 0.62 * q, z + 0.22 * q), s=smooth(u / 0.15) * smooth((3.0 - u) / 0.3))
            o.rotation_euler = (0, -s * 3.0 * (1 - q) * 0, 0)
        fall(O["msg"], -1, a_msg, 0.95) if not B else put(O["msg"], s=0.0)
        fall(O["touch"], 1, a_t, 0.95)
        hit = t > a_t + 0.5
        big = B and hit
        a = math.radians(225 - 270 * vol) - PI / 2
        O["kn"].rotation_euler.z = a + (0.05 * S(t * 40) if big else 0.0)
        for i, o in enumerate(O["dots"]):
            on = i <= 10 * vol + 0.01
            o.color = (*((V(SUN_A) if vol > 0.4 else V(SUN_B)) if on else V((0.45, 0.26, 0.27))), 1)
        O["lamp"].color = (*(V((1.0, 0.18, 0.12)) if big and S(t * 14) > -0.2 else V((0.12, 0.60, 0.50)) if not B and t > a_msg + 0.8 else V((0.35, 0.30, 0.28))), 1)
        reach = ramp(t, a_msg + 0.9, a_msg + 1.4) * (1 - ramp(t, a_msg + 2.3, a_msg + 2.8)) if not B else 0.0
        O["op"].set((0.0, 0.30 + 0.12 * reach, 0.68), PI * reach * 0.92, armL=(2.9 * reach + (2.7 + 0.2 * S(t * 22) if big else 0.15), 0.1 + 0.3 * big), armR=(2.9 * reach + (2.7 - 0.2 * S(t * 22) if big else 0.15), 0.1 + 0.3 * big), mouth="laugh" if big else "smile" if not B else "flat",
                    brow=0.9 if big else 0.2, look=((0.5 if B or t > a_t - 0.2 else -0.5) * (1 - reach) * (0 if big else 1), 0.0), hop=0.10 * abs(S(t * 13)) if big else 0.0, t=t)
        return {"pts": {"msg": tuple(O["msg"].location + V((0, 0, 0.34))) if not B and a_msg + 0.4 < t < a_msg + 2.9 else (99, 0, 0), "touch": tuple(O["touch"].location + V((0, 0, 0.36))) if a_t + 0.4 < t < a_t + 2.9 else (99, 0, 0)}, "vol": vol, "B": B, "hit": hit}
    if w == "robo":
        dl = delay(t)
        go = ramp(t, T_ROB + 0.5, T_ROB + 1.0)
        mv = lambda q: S(2 * PI * q / 1.25)    # noqa: E731
        m0, m1 = mv(t) * go, mv(t - dl) * go
        lol = ramp(t, STEPS[1][0] + 0.5, STEPS[1][0] + 1.0) * 0.35 + ramp(t, STEPS[2][0] + 0.4, STEPS[2][0] + 0.9) * 0.30 + ramp(t, STEPS[3][0] + 0.4, STEPS[3][0] + 0.9) * 0.35
        O["lev"].rotation_euler = (0, 0.42 * m0, 0)
        shake = lol * S(t * 27)
        O["you3"].set((-0.62, 0.05, 0.03), 0.12 + 0.02 * shake, armL=(1.33, 0.05 - 0.24 * m0), armR=(1.25 + 0.05 * shake, 0.55), mouth="laugh" if lol > 0.5 else "smile" if lol > 0.2 else "flat", eyes=lerp(1, 0.2, max(0, 2 * lol - 1)), lean=0.12 * lol + 0.03 * shake, brow=0.8 * lol, look=(0.30 * (1 - lol), 0.12 * lol - 0.05), t=t if lol < 0.3 else None)
        h = O["you3"].hand(1, (0, 0.03, -0.32)).translation
        tip = V(h) + V((0.06, -0.03, 0.08)) + V((0.10 * m1, 0, 0.03 * abs(m1)))
        wr = tip + V((0.42, -0.02, 0.42))
        sh = V((1.38, 0.10, 0.72))
        d = wr - sh
        L1, L2 = 0.92, 0.92
        D = min(d.length, L1 + L2 - 0.01)
        q = math.acos(max(-1, min(1, (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D))))
        u = d.normalized()
        side = V((1, 0, 0.25))
        side = (side - u * side.dot(u)).normalized()
        el = sh + (u * C(q) + side * S(q)) * L1
        bone(O["l1"], sh, el), bone(O["l2"], el, wr)
        O["je"].location, O["jw"].location = el, wr
        aim(O["f2"], wr, tip, 0.5)
        n = 12 * (0.04 + 0.96 * lol)
        for i, b in enumerate(O["bar"]):
            on = i < n
            b.color = (*((V((0.10, 0.62, 0.58)) if i < 4 else V((0.95, 0.62, 0.12)) if i < 8 else V((0.95, 0.25, 0.25))) if on else V((0.10, 0.09, 0.09))), 1)
        return {"pts": {"bar": (0.10, 1.2, 3.72), "arm": (1.38, 0.1, 2.2)}, "dl": dl, "lol": lol}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "pe":
        return ("CÓCEGAS: MUITAS", None, RED, CREAM) if not row["me"] else ("CÓCEGAS: ZERO", None, TEAL, CREAM)
    if w == "cuca":
        v = round(10 * row["vol"])
        return (f"VOLUME DO TOQUE: {v}", None, TEAL if v <= 2 else CREAM if not (row["B"] and row["hit"]) else RED, CREAM if v <= 2 or (row["B"] and row["hit"]) else INK)
    d = row["dl"]
    return (f"ATRASO: {d:.1f}".replace(".", ",") + " SEGUNDO", None, CREAM if d < 0.05 else GOLD, INK)


EP = dict(
    end=END, title=("POR QUE VOCÊ NÃO SE", "FAZ CÓCEGAS?"), counter=counter, fstop=3.2,
    shots=[(0, "pe", (0.10, 0, 1.30), 6.2, -4, 8), (T_ME, "pe", (0.10, 0, 1.30), 5.9, 2, 8), (T_ME, "pe", (-0.10, 0, 1.40), 5.4, 8, 8, "cut"), (T_IN, "pe", (-0.10, 0, 1.40), 5.1, 4, 8),
           (T_IN, "cuca", (0, 0, 2.05), 7.6, -4, 6, "cut"), (T_OUT, "cuca", (0, 0, 2.05), 7.2, 3, 6), (T_OUT, "cuca", (0, 0, 2.05), 7.4, 4, 6, "cut"), (T_ROB, "cuca", (0, 0, 2.05), 7.0, -2, 6),
           (T_ROB, "robo", (0, 0, 1.85), 7.2, -5, 8, "cut"), (T_END, "robo", (0, 0, 1.90), 6.9, 5, 8),
           (T_END, "pe", (-0.05, 0, 1.45), 5.6, 6, 8, "cut"), (T_CARD - 0.1, "pe", (-0.05, 0, 1.45), 5.4, 2, 8), (T_CARD + 1.2, "pe", (0.10, 0, 0.75), 7.6, 0, 8)],
    caps=[(0.0, "OUTRA PESSOA: IMPOSSÍVEL AGUENTAR"), (T_ME, "VOCÊ MESMO: NADA", GOLD, INK), (T_ME + 2.6, "MESMA PENA, MESMO PÉ…"), (T_IN, "DENTRO DO SEU CÉREBRO"), (T_IN + 1.4, "CHEGA UM AVISO ANTES: “SOU EU!”", TEAL, CREAM), (T_IN + 3.0, "ELE ABAIXA O VOLUME"), (T_IN + 4.7, "O TOQUE CHEGA… E NEM TEM GRAÇA"),
          (T_OUT, "SE É OUTRA PESSOA…"), (T_OUT + 1.7, "NÃO CHEGA AVISO NENHUM!", RED, CREAM), (T_ROB, "ENTÃO TESTARAM COM UM ROBÔ"), (T_ROB + 2.0, "VOCÊ MEXE, ELE TE TOCA"), (T_ROB + 4.0, "SÓ QUE UM POUQUINHO ATRASADO…", GOLD, INK), (T_ROB + 7.4, "AS CÓCEGAS VOLTARAM!", RED, CREAM),
          (T_END, "SEU CÉREBRO JÁ SABIA", TEAL, CREAM), (T_END + 2.4, "SEM SURPRESA, SEM CÓCEGAS", GOLD, INK)],
    tags=[(T_IN, T_OUT, "msg", "AVISO", TEAL, CREAM, -20, 34), (T_IN, T_ROB, "touch", "TOQUE", RED, CREAM, -20, 34), (T_ROB + 0.5, T_END, "bar", "CÓCEGAS", CREAM, INK, -6, 34)],
    card=(T_CARD, [(TEAL, "O CÉREBRO AVISA ANTES", "e abaixa o volume do seu próprio toque"), (RED, "OUTRA PESSOA: SEM AVISO", "a surpresa vira cócegas"), (GOLD, "O ROBÔ ENGANOU O CÉREBRO", "0,1 a 0,3 segundo de atraso já bastou")], "PRÓXIMO: POR QUE O DEDO ENRUGA NA ÁGUA?"),
    cues=[*[(0.1 + 0.42 * i, "squeak.wav", 0.28) for i in range(10)], (0.0, "boing.wav", 0.5), (T_ME, "puff.wav", 0.4), (T_ME + 0.8, "squeak.wav", 0.15), (T_ME + 2.6, "clonk.wav", 0.3), (T_IN, "zip-up.wav", 0.4), (T_IN + 0.95, "ding.wav", 0.5), (T_IN + 2.2, "slide-down.wav", 0.5), (T_IN + 4.4, "clonk.wav", 0.3),
          (T_OUT, "puff.wav", 0.35), (T_OUT + 1.7, "boing.wav", 0.55), *[(T_OUT + 2.0 + 0.4 * i, "squeak.wav", 0.28) for i in range(7)], (T_ROB, "zip-up.wav", 0.35), *[(T_ROB + 1.0 + 1.25 * i, "clink.wav", 0.16) for i in range(7)], (T_ROB + 4.0, "ding.wav", 0.4), (T_ROB + 5.9, "ding.wav", 0.4), (T_ROB + 7.7, "ding.wav", 0.45), (T_ROB + 8.1, "boing.wav", 0.5), *[(T_ROB + 8.2 + 0.4 * i, "squeak.wav", 0.28) for i in range(4)],
          (T_END, "puff.wav", 0.4), (T_END + 2.4, "ding.wav", 0.45), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

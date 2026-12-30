"""CuboLab EP86: "Por que o queijo tem buraco?" (bits of hay, gas from bacteria). Facts and sources: docs/explainer/SLATE4.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, pop, prism, put, ramp, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_IN, T_BUG, T_GROW, T_CLEAN, T_NONE, T_VOTE, T_CARD = 5.4, 9.4, 13.4, 21.4, 25.6, 30.6, 36.8


class Mouse:
    """A clay mouse on its hind legs; the origin is on the floor, it looks at us."""

    def __init__(self, M, s=1.0):
        fur, pink, light = mat("mfur", (0.62, 0.62, 0.68)), mat("mpink", (0.94, 0.62, 0.62)), mat("mlight", (0.88, 0.87, 0.88))
        self.k = s
        self.root = empty("mouse")
        for o in (blob("mb", (0, 0.03, 0.27), (0.215, 0.20, 0.27), fur, 32), blob("ml", (0, -0.085, 0.24), (0.150, 0.115, 0.195), light, 28), *[blob("mf", (q * 0.11, -0.13, 0.03), (0.075, 0.13, 0.035), pink, 18) for q in (-1, 1)],
                  tube("mt", bez([(0, 0.18, 0.08), (0.18, 0.34, 0.06), (0.42, 0.30, 0.12), (0.50, 0.18, 0.34), (0.42, 0.12, 0.50)], 22), 0.026, pink, taper=[1 - 0.028 * k for k in range(23)])):
            o.parent = self.root
        self.h = empty("mh", (0, -0.02, 0.62), self.root)
        for o in (blob("hh", (0, 0, 0), (0.185, 0.175, 0.165), fur, 32), blob("hs", (0, -0.15, -0.045), (0.095, 0.125, 0.075), light, 24), ball("hn", (0, -0.275, -0.025), 0.034, pink, 16), *[blob("he", (q * 0.175, 0.03, 0.155), (0.125, 0.030, 0.125), fur, 24) for q in (-1, 1)], *[blob("hi", (q * 0.175, 0.002, 0.152), (0.090, 0.020, 0.090), pink, 24) for q in (-1, 1)],
                  *[tube("hw", [(q * 0.07, -0.20, -0.05 + 0.02 * j), (q * 0.27, -0.16, -0.06 + 0.06 * j)], 0.005, M["dark"]) for q in (-1, 1) for j in (-1, 0, 1)], box("ht", (0, -0.235, -0.105), (0.050, 0.02, 0.055), M["white"], 0.008)):
            o.parent = self.h
        self.eye = []
        for q in (-1, 1):
            e = join("mey", [blob("e", (0, 0, 0), (0.028, 0.016, 0.040), M["eye"], 18), ball("g", (-0.009, -0.014, 0.014), 0.010, M["white"], 10)], (q * 0.080, -0.150, 0.045))
            e.parent = self.h
            self.eye.append(e)
        self.arm = []
        for q in (-1, 1):
            a = join("ma", [blob("a1", (0, 0, -0.10), (0.050, 0.055, 0.125), fur, 18), ball("a2", (0, 0, -0.215), 0.045, pink, 14)], (q * 0.175, -0.05, 0.42))
            a.parent = self.root
            self.arm.append(a)

    def set(self, loc, rz=0.0, s=1.0, look=(0.0, 0.0), armL=(0.5, 0.2), armR=(0.5, 0.2), eyes=1.0, hop=0.0, t=None, tilt=0.0):
        put(self.root, (loc[0], loc[1], loc[2] + hop), (0, 0, rz), self.k * s)
        if t is not None:
            q = t % 3.1
            eyes *= 1 - max(0.0, 1 - abs(q - 0.1) / 0.07)
        self.h.rotation_euler = (-look[1], tilt, look[0])
        for e in self.eye:
            e.scale = (1, 1, max(0.1, eyes))
        for o, q, a in zip(self.arm, (-1, 1), (armL, armR)):
            o.matrix_basis = T((q * 0.175, -0.05, 0.42)) @ R(-q * a[1], 4, "Y") @ R(-a[0], 4, "X")
        return self


def holes(o, balls):
    """Cut a few balls out of a solid shape."""
    cut = []
    for p, r in balls:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=r, location=p)
        cut.append(bpy.context.object)
    for c in cut:
        m = o.modifiers.new("cut", "BOOLEAN")
        m.object, m.operation, m.solver = c, "DIFFERENCE", "EXACT"
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    for c in cut:
        bpy.data.objects.remove(c, do_unlink=True)
    return o


def wedge(name, M, m, rind, holed, seed=1, s=1.0):
    """A slice of cheese: pointed at the left, thick on the right."""
    r = random.Random(seed)
    o = prism("w", [(-1.05, 0), (1.05, 0), (1.05, 0.98), (-1.05, 0.98)], 1.0, m, (0, 0, 0), 0.0)
    for v in o.data.vertices:                                   # the plan is a wedge
        if v.co.x < 0:
            v.co.y *= 0.06
    if holed:
        bs = []
        for x, z, q in ((-0.45, 0.62, 0.15), (-0.12, 0.30, 0.20), (0.22, 0.68, 0.22), (0.55, 0.26, 0.17), (0.80, 0.68, 0.14), (-0.66, 0.26, 0.10), (0.34, 0.16, 0.09), (0.05, 0.86, 0.08), (0.72, 0.95, 0.13), (0.10, 0.98, 0.15)):
            y = -(0.5 * (0.06 + 0.94 * (x + 1.05) / 2.1))
            bs.append(((x, y - 0.25 * q + (0.35 if z > 0.9 else 0), z), q))
        holes(o, bs)
    b = box("rd", (1.06, 0, 0.49), (0.07, 1.02, 1.0), rind, 0.02)
    j = join(name, [o, b])
    j.scale = (s, s, s)
    return j


def bucket(m, band, name="bk"):
    return join(name, [lathe("b1", [(0.0, 0.03), (0.36, 0.03), (0.50, 0.86), (0.54, 0.88), (0.54, 0.92), (0.47, 0.92), (0.34, 0.08), (0.0, 0.08)], m, seg=48), *[cena.ring("b2", (0, 0, z), r, 0.022, band) for z, r in ((0.20, 0.395), (0.68, 0.478))]])


def build(st):
    M = st.M
    O = {}
    ch, rind, hol = mat("cheese", (0.98, 0.78, 0.30), 0.45), mat("rind", (0.86, 0.52, 0.18)), mat("hole", (0.80, 0.55, 0.16), 0.6)
    hay = mat("hay", (0.42, 0.30, 0.12))
    # ---- who did it?
    st.set("mesa", 5.8, 4.4, (0.62, 0.40, 0.34), (0.42, 0.62, 0.60))
    put(wedge("w1", M, ch, rind, True, s=1.12), (0.05, 0.35, 0.03), (0, 0, -0.10))
    O["ms"] = Mouse(M, 1.45)
    O["you"] = Boneco(M, you=True, s=1.25)
    # ---- inside the wheel
    st.set("dentro", 5.8, 4.4, (0.62, 0.40, 0.34), (0.30, 0.40, 0.56))
    box("sl", (0, 0.35, 1.72), (2.55, 0.7, 2.70), ch, 0.10)
    for z in (0.40, 3.04):
        box("sr", (0, 0.32, z), (2.62, 0.74, 0.10), rind, 0.04)
    r = random.Random(7)
    O["cell"] = []
    for x, z, q in ((-0.68, 2.42, 0.36), (0.42, 2.20, 0.46), (-0.30, 1.42, 0.42), (0.78, 1.30, 0.32), (-0.88, 0.86, 0.26), (0.30, 0.76, 0.24), (-0.05, 2.74, 0.17), (-0.98, 1.66, 0.18)):
        disc = join("ce", [blob("c0", (0, 0.0, 0), (1.0, 0.06, 1.0), mat("rim", (0.50, 0.30, 0.07), 0.6), 48), blob("c1", (0.060, -0.030, -0.075), (0.895, 0.05, 0.895), mat("hol2", (0.68, 0.44, 0.11), 0.6), 48), blob("c2", (0.125, -0.055, -0.155), (0.72, 0.04, 0.72), hol, 48)])
        put(disc, (x, -0.01, z), s=0.0)
        h = join("hy", [box("h1", (0, 0, 0), (0.17, 0.05, 0.032), hay, 0.006), box("h2", (0.015, -0.01, 0.02), (0.10, 0.04, 0.025), hay, 0.005, )])
        h.children[1].rotation_euler = (0, 0.9, 0)
        O["cell"].append((disc, h, x, z, q, r.uniform(0, 3)))
    bug = mat("bug", (0.42, 0.72, 0.44), 0.35)
    O["bug"] = []
    for i in range(16):
        b = join("bg", [tube("b", [(-0.05, 0, 0), (0.05, 0, 0)], 0.045, bug, res=8), ball("l", (-0.05, 0, 0), 0.045, bug, 14), ball("r", (0.05, 0, 0), 0.045, bug, 14), *[ball("e", (0.045, -0.040, q * 0.018 + 0.005), 0.010, M["eye"], 8) for q in (-1, 1)]])
        O["bug"].append((b, r.uniform(-1.1, 1.1), r.uniform(0.62, 2.8), r.uniform(0, 6)))
    O["gas"] = [(ball("gs", (0, 0, 0), 0.052, mat("gas", (0.93, 0.97, 1.0), 0.15), 14), i % 8, i) for i in range(40)]
    # ---- the bucket and the tank
    st.set("balde", 5.8, 4.4, (0.72, 0.66, 0.56), (0.56, 0.66, 0.44))
    wood, steel = mat("bwood", (0.62, 0.42, 0.24)), mat("bsteel", (0.70, 0.74, 0.78), 0.2)
    O["old"] = bucket(wood, M["dark"])
    O["milk"] = cyl("mk", (0, 0, 0), 0.44, 0.03, mat("milk", (0.98, 0.97, 0.94), 0.3), 48)
    O["new"] = join("tk", [lathe("t1", [(0.0, 0.02), (0.44, 0.02), (0.48, 0.07), (0.48, 0.98), (0.42, 1.08), (0.15, 1.16), (0.15, 1.24), (0.001, 1.24)], steel, seg=48), tube("t2", [(0.40, 0, 1.02), (0.62, 0, 1.12), (0.62, 0, 1.6)], 0.045, steel), box("t3", (0, -0.475, 0.55), (0.30, 0.03, 0.30), M["accent"], 0.02)])
    O["hs"] = [(box("hs", (0, 0, 0), (0.13, 0.03, 0.025), hay, 0.005), r.uniform(-0.34, 0.34), r.uniform(-0.3, 0.3), r.uniform(0, 3)) for _ in range(12)]
    O["wa"], O["wb"] = wedge("wa", M, ch, rind, True, s=0.55), wedge("wb", M, ch, rind, False, s=0.55)
    box("shf", (0, 0.86, 1.49), (3.0, 0.50, 0.07), wood, 0.02)                                # a shelf at the back for the two pieces of cheese
    for q in (-1, 1):
        box("shp", (q * 1.30, 0.94, 0.74), (0.09, 0.09, 1.46), wood, 0.02)
    # ---- the vote
    st.set("voto", 5.8, 4.4, (0.62, 0.40, 0.34), (0.34, 0.56, 0.62))
    O["va"], O["vb"] = wedge("va", M, ch, rind, True, s=0.60), wedge("vb", M, ch, rind, False, s=0.60)
    for x, m in ((-0.78, M["accent"]), (0.78, mat("ped", (0.98, 0.78, 0.28)))):
        cyl("pd", (x, 0.35, 0.55), 0.56, 1.05, m, 48)
    O["m2"] = Mouse(M, 1.15)
    O["you2"] = Boneco(M, you=True, s=1.05)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "mesa":
        no = t > 2.3
        O["ms"].set((-0.62, -0.75, 0.03), 0.25, look=(0.35 * S(t * 7) if 2.3 < t < 3.6 else 0.15 * S(t * 1.6), 0.10), armL=(0.6, 0.3) if not no else (1.5, 0.5), armR=(1.7 + 0.1 * S(t * 8), 0.2) if not no else (1.5, 0.5), eyes=1.0 if t < 1.0 else 1.2, hop=0.06 * abs(S(t * 8)) * (1.0 < t < 2.0), t=t)
        O["you"].set((0.85, -0.70, 0.03), -0.45, armL=(0.3, 0.2), armR=(1.0, 0.5) if t < 3.6 else (2.1, 0.0), look=(-0.2, -0.10), mouth="flat" if t < 3.4 else "o", brow=-0.6 if t < 3.4 else 1.0, t=t)
        return {"pts": {"m": (-0.62, -1.0, 1.42), "y": (0.85, -1.0, 1.95)}}
    if w == "dentro":
        a = t - T_IN
        day = 130 * smooth(ramp(t, T_GROW, T_CLEAN - 1.6))
        for i, (disc, h, x, z, q, ph) in enumerate(O["cell"]):
            g = ramp(day, 14 + 5 * i, 100 + 4 * i)
            put(disc, None, None, max(0.0, q * g ** 0.55) if g > 0.004 else 0.0)
            put(h, (x, -0.055 if g < 0.01 else -0.10, z - 0.45 * max(0.0, q * g ** 0.55) * (g > 0.01)), (0, ph, 0), 1.35 * pop(a, 0.4 + 0.16 * i, 0.3))
        for i, (b, x, z, ph) in enumerate(O["bug"]):
            put(b, (x + 0.12 * S(t * 0.8 + ph), -0.09, z + 0.10 * C(t * 0.9 + 2 * ph)), (0, 0.6 * S(t * 0.7 + ph), 0), 1.25 * pop(t, T_BUG + 0.05 * i, 0.3) * (1 + 0.06 * S(t * 9 + i)))
        for o, j, i in O["gas"]:
            disc, h, x, z, q, ph = O["cell"][j]
            u = (t * 0.55 + i * 0.137) % 1.0
            an = i * 2.4
            rad = lerp(0.75, 0.10, u)
            on = pop(t, T_BUG + 1.6, 0.4) * (1 - ramp(t, T_CLEAN - 1.4, T_CLEAN - 0.9))
            px, pz = x + rad * C(an), z + rad * S(an)
            put(o, (px, -0.16, pz), s=on * min(1.0, 5 * u, 5 * (1 - u)) if abs(px) < 1.2 and 0.5 < pz < 2.95 else 0.0)
        return {"pts": {"h": (0.42, -0.4, 2.46), "g": (-0.30, -0.4, 1.86)}, "d": day}
    if w == "balde":
        a = t - T_CLEAN
        b = t - T_NONE
        put(O["old"], (-0.72, 0.1, 0.03), None, 1.05)
        put(O["milk"], (-0.72, 0.1, 0.80), None, 1.05)
        put(O["new"], (0.72, 0.1, 0.03), None, 1.05 * pop(a, 1.7, 0.35))
        for i, (o, x, y, ph) in enumerate(O["hs"]):
            f = max(0.0, a - 0.35 - 0.09 * i)
            z = max(0.84, 2.6 - 2.6 * f)
            put(o, (-0.72 + x + 0.06 * S(t * 5 + ph) * (z > 0.85), 0.1 + y, z), (0.3 * (z > 0.85), 0.2 * (z > 0.85), ph + 2 * f * (z > 0.85)), 1.15 if f > 0 else 0.0)
        put(O["wa"], (-0.72, 0.84, 1.525), None, pop(b, 0.0, 0.35) * 0.56)
        put(O["wb"], (0.72, 0.84, 1.525), None, pop(b, 1.0, 0.35) * 0.56)
        return {"pts": {"o": (-0.72, -0.6, 0.18), "n": (0.72, -0.6, 0.18)}, "b": b}
    if w == "voto":
        a = t - T_VOTE
        put(O["va"], (-0.78, 0.35, 1.10 + 0.06 * abs(S(t * 4))), (0, 0, 0.12 * S(t * 2)), 0.52)
        put(O["vb"], (0.78, 0.35, 1.10 + 0.06 * abs(C(t * 4))), (0, 0, 0.12 * S(t * 2 + 1)), 0.52)
        O["m2"].set((-0.52, -0.95, 0.03), 0.0, look=(0.35 * S(t * 2.0), 0.15), armL=(2.3, 0.35), armR=(0.5, 0.2), hop=0.08 * abs(S(t * 6)), t=t)
        O["you2"].set((0.55, -0.85, 0.03), 0.0, look=(0.4 * S(t * 1.7 + 1), 0.15), armL=(0.3, 0.2), armR=(2.2, 0.2), mouth="smile", t=t)
        return {"pts": {"a": (-0.78, -0.4, 1.92), "b": (0.78, -0.4, 1.92)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "mesa":
        return ("SUSPEITO Nº 1", None, RED, CREAM) if t < 2.4 else ("INOCENTE", None, TEAL, CREAM)
    if w == "dentro":
        return (f"DIA {row['d']:.0f}", "DENTRO DO QUEIJO", CREAM if row["d"] < 129 else GOLD, INK)
    if w == "balde":
        return ("BALDE  X  TANQUE", None, CREAM, INK) if row["b"] < 1.0 else ("LIMPO = SEM FURO", None, GOLD, INK)
    return ("COM OU SEM FURO?", None, GOLD, INK)


EP = dict(
    end=END, title=("POR QUE O QUEIJO", "TEM BURACO?"), counter=counter, fstop=3.2,
    shots=[(0, "mesa", (0.02, 0, 1.25), 4.6, -5, 7), (T_IN, "mesa", (0.02, 0, 1.25), 4.3, 5, 7), (T_IN, "dentro", (0, 0, 1.72), 5.0, -4, 3, "cut"), (T_BUG, "dentro", (0, 0, 1.78), 4.7, 0, 3), (T_CLEAN, "dentro", (0, 0, 1.72), 4.9, 4, 3), (T_CLEAN, "balde", (0, 0, 1.45), 5.4, -5, 11, "cut"), (T_VOTE, "balde", (0, 0, 1.45), 5.1, 5, 11),
           (T_VOTE, "voto", (0, 0, 1.35), 5.2, -4, 6, "cut"), (T_CARD - 0.1, "voto", (0, 0, 1.35), 4.9, 4, 6), (T_CARD + 1.2, "voto", (0, 0, 0.72), 7.8, 4, 6)],
    caps=[(0.0, "QUEM FUROU ESSE QUEIJO?"), (1.0, "“EU NÃO FUI!”", RED, CREAM), (2.4, "E É VERDADE"), (3.6, "O CULPADO É UM CISCO", GOLD, INK), (T_IN, "NO LEITE CAI UM FIAPO DE FENO"), (T_BUG, "BACTÉRIAS DO QUEIJO SOLTAM GÁS", (74, 150, 86), CREAM), (T_BUG + 2.0, "O GÁS SE JUNTA NO FIAPO"), (T_GROW, "E INCHA UMA BOLHA…"), (T_GROW + 3.4, "O BURACO É ONDE HAVIA GÁS", GOLD, INK), (T_CLEAN, "ANTES: BALDE ABERTO, COM FENO"), (T_CLEAN + 1.8, "HOJE: TUDO FECHADO E LIMPO", TEAL, CREAM), (T_NONE, "BALDE ABERTO: COM FUROS"), (T_NONE + 1.0, "LIMPO DEMAIS: QUASE SEM FUROS", RED, CREAM), (T_NONE + 3.0, "OS FUROS ESTAVAM SUMINDO"), (T_VOTE, "E VOCÊ, COMERIA QUAL?", GOLD, INK), (T_VOTE + 2.6, "COM FURO OU SEM FURO?")],
    tags=[(T_IN + 1.6, T_BUG, "h", "FENO", (150, 108, 44), CREAM, 0, 40), (T_BUG + 2.2, T_GROW, "g", "GÁS", CREAM, INK, 0, 40), (T_CLEAN + 0.4, T_NONE, "o", "ANTES", (150, 108, 44), CREAM, 0, 38), (T_CLEAN + 2.0, T_NONE, "n", "HOJE", TEAL, CREAM, 0, 38), (T_VOTE + 0.5, T_CARD, "a", "COM", TEAL, CREAM, 0, 40), (T_VOTE + 0.9, T_CARD, "b", "SEM", GOLD, INK, 0, 40)],
    card=(T_CARD, [((150, 108, 44), "UM FIAPO DE FENO", "cai no leite e fica no queijo"), ((74, 150, 86), "BACTÉRIAS SOLTAM GÁS", "o gás incha em volta do fiapo"), (TEAL, "LEITE LIMPO DEMAIS", "os furos começaram a sumir")], "PRÓXIMO: PRA QUE SERVEM AS LISTRAS DA ZEBRA?"),
    cues=[(0.1, "puff.wav", 0.25), (1.0, "squeak.wav", 0.5), (2.4, "ding.wav", 0.4), (3.6, "boing.wav", 0.35), (T_IN, "puff.wav", 0.35), *[(T_IN + 0.4 + 0.16 * i, "clink.wav", 0.18) for i in range(8)], (T_BUG, "squeak.wav", 0.35), (T_BUG + 0.4, "squeak.wav", 0.25), (T_BUG + 1.7, "puff.wav", 0.4), (T_GROW, "zip-up.wav", 0.35), *[(T_GROW + 1.0 + 0.55 * i, "boing.wav", 0.14) for i in range(7)], (T_GROW + 3.4, "ding.wav", 0.4), (T_CLEAN, "puff.wav", 0.3), (T_CLEAN + 1.8, "clonk.wav", 0.45), (T_NONE, "boing.wav", 0.35), (T_NONE + 1.0, "boing.wav", 0.35), (T_NONE + 3.0, "slide-down.wav", 0.35), (T_VOTE, "puff.wav", 0.3), (T_VOTE + 0.5, "clonk.wav", 0.3), (T_VOTE + 0.9, "clonk.wav", 0.3), (T_VOTE + 2.6, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

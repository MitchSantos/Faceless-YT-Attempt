"""CuboLab EP174: "Como o vaga-lume acende?" (light with almost no heat). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_BARRIGA, T_FRIO, T_CEM, T_CONTA, T_ASK, T_CARD = 4.2, 7.8, 14.6, 20.6, 26.6, 32.4, 36.8


def soft(o, strength):
    """Turn a glass ball into a glow that fades out towards its edge; returns the socket for how strong it is."""
    nt = o.data.materials[0].node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (0.75, 1.0, 0.15, 1)
    b.inputs["Emission Strength"].default_value = strength
    lw, sub, pw, mu = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")
    lw.inputs["Blend"].default_value = 0.5
    sub.operation, pw.operation, mu.operation = "SUBTRACT", "POWER", "MULTIPLY"
    sub.inputs[0].default_value, pw.inputs[1].default_value = 1.0, 2.6
    nt.links.new(lw.outputs["Facing"], sub.inputs[1])
    nt.links.new(sub.outputs[0], pw.inputs[0])
    nt.links.new(pw.outputs[0], mu.inputs[0])
    nt.links.new(mu.outputs[0], b.inputs["Alpha"])
    o.visible_shadow = False
    return mu.inputs[1]


class Bug:
    """A firefly that looks to +x; its tail end is a lamp (0..1)."""
    n = 0

    def __init__(self, M):
        Bug.n += 1
        d, r, w = mat("bugd", (0.17, 0.12, 0.12), 0.5), mat("bugr", (0.86, 0.34, 0.20), 0.6), mat("bugw", (0.36, 0.24, 0.18), 0.5)
        self.root = empty("bug")
        q = [blob("g0", (-0.02, 0, 0), (0.24, 0.10, 0.085), d, 28), blob("g1", (0.20, 0, 0.025), (0.095, 0.105, 0.080), r, 24), blob("g2", (0.285, 0, 0.005), (0.055, 0.065, 0.055), d, 20)]
        for s in (-1, 1):
            q += [ball("g3", (0.305, s * 0.045, 0.030), 0.027, M["white"], 14), ball("g4", (0.322, s * 0.056, 0.034), 0.014, M["eye"], 10), tube("g5", [(0.32, s * 0.02, 0.045), (0.38, s * 0.05, 0.12), (0.45, s * 0.06, 0.13)], 0.009, d)]
            for x in (0.12, 0.0, -0.10):
                q.append(tube("g6", [(x, s * 0.06, -0.05), (x + 0.02, s * 0.14, -0.09), (x + 0.03, s * 0.16, -0.16)], 0.010, d))
        self.lamp = blob("g7", (-0.24, 0, -0.018), (0.115, 0.088, 0.080), tint("bugl%d" % Bug.n, 0.9, False), 26)
        q.append(self.lamp)
        for o in q:
            o.parent = self.root
        self.wing = []
        for s in (-1, 1):
            e = empty("gw", (0.13, s * 0.03, 0.075), self.root)
            blob("g8", (-0.17, s * 0.045, 0.0), (0.18, 0.060, 0.022), w, 22).parent = e
            f = empty("gw2", (0.11, s * 0.03, 0.060), self.root)
            blob("g9", (-0.16, s * 0.10, 0.0), (0.17, 0.080, 0.006), glass("bugwg", (0.86, 0.94, 1.0), 0.35), 20).parent = f
            self.wing.append((e, f, s))
        self.halo = ball("ghalo", (0, 0, 0), 0.42, glass("bugh%d" % Bug.n, (0.86, 1.0, 0.30), 0.0), 32)
        self.hm = soft(self.halo, 0.9)

    def set(self, loc, on=0.0, s=1.0, face=0.0, pitch=0.0, t=0.0, fly=True):
        m = T(loc) @ R(face, 4, "Z") @ R(-pitch, 4, "Y") @ cena.Matrix.Scale(s, 4)
        self.root.matrix_basis = m
        f = 0.5 + 0.5 * math.sin(t * 60) if fly else 0.0
        for e, g, sg in self.wing:
            e.rotation_euler = (sg * (0.85 if fly else 0.0), 0.35 if fly else 0.0, -sg * (0.75 if fly else 0.0))
            g.rotation_euler = (sg * (-0.5 + 1.1 * f if fly else 0.0), 0, -sg * (0.55 if fly else 0.0))
            show(g, fly)
        self.lamp.color = (lerp(0.50, 0.82, on), lerp(0.52, 1.0, on), lerp(0.24, 0.16, on), 1)
        put(self.halo, tuple(m @ V((-0.25, 0, -0.02))), None, s * (0.6 + 0.5 * on) if on > 0.03 else 0.0)
        self.hm.default_value = 0.42 * on
        return self


def blink(t, every=1.7, long=0.8, ph=0.0):
    u = ((t + ph) % every) / long
    return math.sin(PI * u) ** 0.7 if u < 1 else 0.0


def build(st):
    M = st.M
    O = {}
    gr = mat("leafg", (0.16, 0.36, 0.22), 0.85)
    # ---- a summer night
    st.set("noite", 6.0, 4.8, (0.22, 0.40, 0.26), (0.10, 0.15, 0.30), light=0.62)
    rg = random.Random(3)
    for k in range(22):
        x = rg.uniform(-2.3, 2.3)
        prism("gr", [(-0.045, 0), (0.045, 0), (rg.uniform(-0.12, 0.12), rg.uniform(0.35, 0.95))], 0.03, gr, (x, rg.uniform(0.9, 1.9), 0.02))
    for k in range(18):
        ball("str", (rg.uniform(-1.7, 1.7), 2.2, rg.uniform(1.5, 3.1)), rg.uniform(0.010, 0.020), mat("star", (1, 1, 0.9), 0.4, emit=(1, 1, 0.9), strength=0.8), 8)
    O["b"] = [Bug(M) for _ in range(5)]
    O["you"] = Boneco(M, you=True, s=1.06)
    # ---- inside the lamp
    st.set("barriga", 6.0, 4.8, (0.22, 0.40, 0.26), (0.13, 0.18, 0.34), light=0.8)
    O["big"] = blob("big", (0.05, 0.75, 1.22), (1.25, 0.30, 0.95), mat("belly", (0.30, 0.34, 0.16), 0.8), 46)
    O["lu"] = [ball("lu", (0, 0, 0), 0.115, mat("luc", (1.0, 0.74, 0.14), 0.45), 24) for _ in range(5)]
    tl = mat("enz", (0.10, 0.62, 0.62), 0.5)
    O["en"] = []
    for _ in range(3):                                          # the helper: a clamp that holds the two together
        e = empty("enz")
        for sg in (-1, 1):
            p = prism("ez", [(-0.24, 0.0), (0.20, 0.0), (0.24, 0.10), (0.14, 0.10), (0.10, 0.055), (-0.16, 0.055), (-0.18, 0.16), (-0.26, 0.16)], 0.16, tl, (0, 0, 0), 0.02)
            p.rotation_euler = (0, 0 if sg < 0 else PI, 0)
            p.scale = (1, 1, 1)
            p.parent = e
            p["sg"] = sg
        O["en"].append(e)
    O["ox"] = [join("ox", [ball("o0", (-0.05, 0, 0), 0.066, mat("oxy", (0.30, 0.64, 0.98), 0.4), 18), ball("o1", (0.05, 0, 0), 0.066, mat("oxy", (0.30, 0.64, 0.98), 0.4), 18)]) for _ in range(6)]
    gl = mat("glow", (0.86, 1.0, 0.30), 0.4, emit=(0.75, 1.0, 0.15), strength=1.0)
    O["ph"] = [ball("ph", (0, 0, 0), 0.040, gl, 12) for _ in range(36)]
    O["fla"] = [ball("fla", (0, 0, 0), 0.52, glass("fla%d" % i, (0.86, 1.0, 0.30), 0.3), 32) for i in range(3)]
    for o in O["fla"]:
        soft(o, 1.0).default_value = 0.55
    # ---- hot lamp, cold lamp
    st.set("frio", 6.0, 4.8, (0.22, 0.40, 0.26), (0.20, 0.20, 0.36), light=0.85)
    for x in (-0.58, 0.58):
        cyl("bs", (x, 0.05, 0.24), 0.36, 0.46, mat("wood", (0.60, 0.42, 0.27), 0.8), 44)
    lathe("bu", [(0.0, 0.0), (0.09, 0.0), (0.10, 0.12), (0.22, 0.30), (0.245, 0.44), (0.19, 0.60), (0.08, 0.68), (0.0, 0.69)], mat("bulb", (1.0, 0.86, 0.45), 0.3, emit=(1.0, 0.75, 0.25), strength=0.8), (-0.58, 0.05, 0.62), 40)
    lathe("bc", [(0.0, 0.0), (0.09, 0.0), (0.105, 0.03), (0.105, 0.17), (0.0, 0.17)], mat("steel", (0.62, 0.66, 0.72), 0.35), (-0.58, 0.05, 0.46), 30)
    O["b2"] = Bug(M)
    O["ht"] = [tube("hw", [(0, 0, 0)] * 9, 0.022, mat("heat", (1.0, 0.42, 0.14), 0.4, emit=(1, 0.3, 0.05), strength=0.5)) for _ in range(5)]
    O["mt"] = [tube("mt", [(0, 0, 0)] * 9, 0.016, mat("heat", (1.0, 0.42, 0.14), 0.4, emit=(1, 0.3, 0.05), strength=0.5)) for _ in range(1)]
    # ---- a hundred
    st.set("cem", 6.0, 4.8, (0.22, 0.40, 0.26), (0.12, 0.17, 0.32), light=0.8)
    O["hu"] = []
    order = list(range(100))
    random.Random(8).shuffle(order)
    for i in range(100):
        o = ball("hu", (-0.90 + 0.20 * (i % 10), 0.1, 2.24 - 0.20 * (i // 10)), 0.076, tint("cem%d" % i, 0.75, False), 16)
        O["hu"].append((o, order[i]))
    # ---- they talk with light
    st.set("conta", 6.0, 4.8, (0.22, 0.40, 0.26), (0.12, 0.17, 0.32), light=0.7)
    tube("br", [(-1.7, 0.2, 1.02), (-0.6, 0.15, 1.10), (0.5, 0.1, 1.00), (1.7, 0.2, 1.12)], 0.055, mat("wood", (0.44, 0.30, 0.19), 0.8))
    for x, z, a in ((-1.0, 1.22, 0.6), (0.15, 1.18, -0.5), (1.0, 1.20, 0.4)):
        o = blob("lf", (x, 0.15, z), (0.24, 0.03, 0.10), gr, 20)
        o.rotation_euler = (0, a, 0)
    O["c1"], O["c2"] = Bug(M), Bug(M)
    O["y2"] = Boneco(M, you=True, s=0.80)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "noite":
        y = t - T_ASK
        for i, b in enumerate(O["b"]):
            if i == 0:
                p = (-0.42 + 0.10 * S(t * 0.9), -0.45, 1.34 + 0.06 * S(t * 1.7)) if y < 0 else (0.40, -0.46, 0.70 + 0.02 * S(t * 2))
                b.set(p, blink(t, 1.7, 1.15, 0.55), 1.55 if y < 0 else 0.85, 0.15, 0.32 if y < 0 else 0.1, t, y < 0)
            else:
                a = t * 0.35 + i * 1.6
                b.set((1.0 * C(a + i), 0.5 + 0.5 * S(a), 1.45 + 0.20 * i + 0.1 * S(t + i)), blink(t, 2.0 + 0.2 * i, 0.9, i * 0.7), 0.50, a + i + PI / 2, 0.2, t)
        O["you"].set((0.56, 0.05, 0.03), -0.40 if y < 0 else -0.1, armL=(0.2, 0.2) if y < 0 else (1.30, -0.10), armR=(0.2, 0.2) if y < 0 else (1.30, -0.10), look=(-0.10, 0.12) if y < 0 else (0.15, -0.12), mouth="o" if y < 0 else "smile", brow=0.8, t=t, arrow=True)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "barriga":
        a = t - T_BARRIGA
        P = 2.6
        for j, e in enumerate(O["en"]):
            c = V((-0.55, 0.40, 1.62)) if j == 0 else V((0.55, 0.40, 1.30)) if j == 1 else V((-0.40, 0.40, 0.72))
            u = (a - 3.0 - 0.75 * j) % P if a > 3.0 + 0.75 * j else -1
            come = smooth((a - 0.5 - 0.3 * j) / 0.8)
            bite = smooth(u / 0.3) * (1 - smooth((u - 1.5) / 0.4)) if u >= 0 else 0.0
            c = c + V((0, 0, 0.03 * S(t * 2 + j)))
            e.location = c
            e.scale = (come,) * 3 if come > 0.01 else (1e-4,) * 3
            for p in e.children:
                p.location = (0, 0, p["sg"] * (0.23 - 0.05 * bite))
            put(O["lu"][j], tuple(V((-1.5, 0.35, 0.9 + 0.4 * j)).lerp(c + V((-0.03, 0, 0)), smooth((a - 0.9 - 0.3 * j) / 0.9))), None, 1.0)
            ox = smooth(u / 0.35 + 0.0) if u >= 0 else 0.0
            far = V((1.5, 0.30, c.z + 0.4))
            put(O["ox"][j], tuple(far.lerp(c + V((0.15, -0.05, 0)), smooth((a - 2.1 - 0.75 * j) / 0.9) if a < 5.6 + 0.75 * j else 1.0)), (0, t, 0), 1 - 0.0 * ox)
            on = smooth((u - 0.25) / 0.15) * (1 - smooth((u - 1.1) / 0.6)) if u >= 0 else 0.0
            put(O["fla"][j], tuple(c), None, on)
            for i in range(12):
                o = O["ph"][j * 12 + i]
                q = 2 * PI * i / 12 + j
                v = (u - 0.3) / 1.2
                d = 0.22 + 0.62 * v
                put(o, (c.x + d * C(q), c.y - 0.25, c.z + d * S(q)), None, (1 - v) if 0 < v < 1 and u >= 0 else 0.0)
        for i in (3, 4):
            put(O["lu"][i], (0, 0, -5), None, 0.0)
        for i in (3, 4, 5):
            put(O["ox"][i], (0, 0, -5), None, 0.0)
        return {"pts": {"l": (-0.55, 0.1, 1.94), "o": (0.90, 0.1, 1.94)}, "a": a}
    if w == "frio":
        a = t - T_FRIO
        O["b2"].set((0.52, -0.02, 0.70), blink(t, 1.7, 1.3), 1.35, 0.0, 0.0, t, False)
        for i, o in enumerate(O["ht"]):
            x0 = -0.82 + 0.12 * i
            q = pop(a, 0.8 + 0.12 * i, 0.4)
            retube(o, [(x0 + 0.030 * S(j * 1.1 + t * 5 + i), 0.02, 1.42 + 0.066 * j + 0.05 * (2 - abs(i - 2))) for j in range(9)], [max(1e-3, q * (1.1 - 0.08 * j)) for j in range(9)])
        for o in O["mt"]:
            q = pop(a, 2.6, 0.4)
            retube(o, [(0.36 + 0.012 * S(j * 1.1 + t * 5), 0.02, 1.02 + 0.024 * j) for j in range(9)], [max(1e-3, q * (1.0 - 0.08 * j)) for j in range(9)])
        return {"pts": {"l": (-0.58, -0.3, 2.24), "r": (0.56, -0.3, 1.52)}, "a": a}
    if w == "cem":
        a = t - T_CEM
        n = 41 * smooth((a - 1.0) / 2.0)
        for o, k in O["hu"]:
            on = smooth(n - k + 0.5) if k < 41 else 0.0
            f = on * (0.88 + 0.12 * S(t * 6 + k))
            o.color = (lerp(0.13, 0.86, f), lerp(0.14, 1.0, f), lerp(0.20, 0.22, f), 1)
        return {"pts": {}, "a": a, "n": int(round(n))}
    if w == "conta":
        a = t - T_CONTA
        u = a % 2.6
        on1 = S(PI * min(1, u / 0.8)) if u < 0.8 else 0.0
        on2 = S(PI * min(1, max(0, (u - 1.2) / 0.8))) if 1.2 < u < 2.0 else 0.0
        O["c1"].set((-0.55, -0.10, 1.40 + 0.02 * S(t * 2)), on1, 1.10, 0.15, 0.15, t)
        O["c2"].set((0.60, -0.10, 1.62 + 0.02 * S(t * 2 + 1)), on2, 1.10, PI - 0.15, 0.15, t)
        O["y2"].set((0.0, -0.75, 0.03), PI, armL=(0.2, 0.2), armR=(0.2, 0.2), look=(0.35 * S(t * 2.4), 0.25), mouth="o", t=t, arrow=False)
        return {"pts": {"a": (-0.55, -0.4, 1.86), "b": (0.60, -0.4, 2.08)}, "a": a, "u": u}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "noite":
        if row["y"] > 0:
            return ("JÁ VIU UM DE PERTO?", None, GOLD, INK, 56)
        return ("UMA LUZ QUE VOA", None, CREAM, INK, 60) if row["g"] < 0 else (["TEM PILHA?", "TEM FOGO LÁ DENTRO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 56)
    if w == "barriga":
        return ("1: UMA SUBSTÂNCIA", None, GOLD, INK, 58) if row["a"] < 1.9 else ("2: O OXIGÊNIO DO AR", None, TEAL, CREAM, 56) if row["a"] < 3.2 else ("JUNTOU, ACENDEU!", None, GOLD, INK, 58)
    if w == "frio":
        return ("LÂMPADA VELHA: QUEIMA!", None, RED, CREAM, 50) if row["a"] < 2.6 else ("VAGA-LUME: LUZ FRIA", None, TEAL, CREAM, 56)
    if w == "cem":
        return ("CERCA DE %d EM CADA 100" % row["n"], None, GOLD, INK, 52)
    return ("OI!", None, GOLD, INK, 70) if row["u"] < 1.1 else ("OI! TÔ AQUI!", None, TEAL, CREAM, 60)


EP = dict(
    end=END, title=("COMO O VAGA-LUME", "ACENDE?"), counter=counter, fstop=4.0,
    shots=[(0, "noite", (0, 0, 1.18), 4.2, -4, 6), (T_GUESS, "noite", (0, 0, 1.18), 4.0, 4, 6), (T_BARRIGA, "noite", (0, 0, 1.18), 4.0, 2, 6), (T_BARRIGA, "barriga", (0, 0, 1.24), 4.2, -3, 4, "cut"), (T_FRIO, "barriga", (0, 0, 1.24), 4.0, 3, 4), (T_FRIO, "frio", (0, 0, 1.24), 4.2, -3, 6, "cut"), (T_CEM, "frio", (0, 0, 1.22), 4.0, 3, 6),
           (T_CEM, "cem", (0, 0, 1.36), 4.2, -3, 4, "cut"), (T_CONTA, "cem", (0, 0, 1.36), 4.0, 3, 4), (T_CONTA, "conta", (0, 0, 1.24), 4.1, -3, 5, "cut"), (T_ASK, "conta", (0, 0, 1.24), 3.9, 3, 5),
           (T_ASK, "noite", (0, 0, 1.14), 4.0, 4, 6, "cut"), (T_CARD - 0.1, "noite", (0, 0, 1.14), 3.9, -3, 6), (T_CARD + 1.2, "noite", (0, 0, 0.75), 7.2, -3, 6)],
    caps=[(0.0, "NÃO TEM FIO, NÃO TEM TOMADA"), (2.0, "E ACENDE SOZINHO", GOLD, INK), (T_GUESS, "COMO?"), (T_BARRIGA, "DENTRO DA BARRIGA DELE"), (T_BARRIGA + 3.4, "UM AJUDANTE JUNTA OS DOIS", TEAL, CREAM), (T_FRIO, "E NÃO QUEIMA?"), (T_FRIO + 2.8, "QUASE NÃO FAZ CALOR", GOLD, INK), (T_CEM, "MEDIRAM EM 2008"), (T_CEM + 3.0, "CADA BOLINHA ACESA É LUZ", TEAL, CREAM),
          (T_CONTA, "E PRA QUE SERVE?"), (T_CONTA + 2.8, "É ASSIM QUE ELES SE ACHAM", GOLD, INK), (T_ASK, "TEM VAGA-LUME ONDE VOCÊ MORA?")],
    tags=[(T_FRIO + 1.0, T_CEM, "l", "MUITO CALOR", RED, CREAM, 0, 26), (T_FRIO + 2.8, T_CEM, "r", "QUASE NADA", TEAL, CREAM, 0, 26)],
    card=(T_CARD, [(GOLD, "UMA MISTURA NA BARRIGA", "mais o oxigênio do ar"), (TEAL, "É LUZ FRIA", "quase não faz calor"), (RED, "É PRA SE ENCONTRAR", "pisca um, responde o outro")], "PRÓXIMO: POR QUE O FOGUETE SOBE TORTO?"),
    cues=[(0.3, "sparkle.wav", 0.25), (2.0, "ding.wav", 0.3), (T_GUESS, "squeak.wav", 0.2), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_BARRIGA + 1.0, "slide-down.wav", 0.2), (T_BARRIGA + 2.2, "boing.wav", 0.2), (T_BARRIGA + 3.2, "power-up.wav", 0.35), (T_BARRIGA + 5.8, "sparkle.wav", 0.25), (T_FRIO + 0.8, "fire_roar.wav", 0.12), (T_FRIO + 2.8, "ding.wav", 0.3),
          (T_CEM + 1.0, "zip-up.wav", 0.25), (T_CEM + 3.0, "sparkle.wav", 0.3), (T_CONTA + 0.2, "ding.wav", 0.25), (T_CONTA + 1.4, "clink.wav", 0.3), (T_CONTA + 2.8, "ding.wav", 0.25), (T_CONTA + 4.0, "clink.wav", 0.3), (T_ASK, "sparkle.wav", 0.3), (T_CARD, "sparkle.wav", 0.4)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

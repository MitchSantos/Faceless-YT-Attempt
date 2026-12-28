"""CuboLab EP148: "Por que a roda gira pra trás no vídeo?" (24 pictures a second). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from pecas import arrow  # noqa: E402

END = 42.0
T_GUESS, T_CAM, T_SHORT, T_STILL, T_HERE, T_ASK, T_CARD = 4.2, 7.8, 13.4, 20.4, 25.6, 32.6, 36.8
K = 5                                                            # spokes: the wheel looks the same every 72 degrees


def wheel(name, m, hub, tyre_, r=0.9, k=K, mark=None, w=0.10):
    """A wheel that stands upright and shows its face; turn it round y (positive = to the right)."""
    q = [ring("w0", (0, 0, 0), r, 0.13 * r, tyre_, (PI / 2, 0, 0), 72), ring("w1", (0, 0, 0), r * 0.82, 0.035 * r, hub, (PI / 2, 0, 0), 60), cyl("w2", (0, 0, 0), 0.17 * r, w * 1.5, hub, 36, (PI / 2, 0, 0))]
    for i in range(k):
        a = 2 * PI * i / k
        o = box("w3", (0.46 * r * math.sin(a), 0, 0.46 * r * math.cos(a)), (0.13 * r, w, 0.76 * r), mark if (mark and i == 0) else m, 0.03 * r)
        o.rotation_euler = (0, a, 0)
        q.append(o)
    return join(name, q)


def camera(M, loc, s=1.0):
    q = [box("k0", (0, 0, 0), (0.34, 0.60, 0.40), M["dark"], 0.05), cyl("k1", (0, -0.40, 0), 0.13, 0.24, mat("lens", (0.24, 0.27, 0.32), 0.3), 32, (PI / 2, 0, 0)), cyl("k2", (0, 0.10, 0.30), 0.16, 0.10, mat("reel", (0.44, 0.47, 0.52), 0.4), 30, (0, PI / 2, 0)), cyl("k3", (0, -0.18, 0.28), 0.13, 0.10, mat("reel", (0.44, 0.47, 0.52), 0.4), 30, (0, PI / 2, 0))]
    q += [tube("k4", [(0, 0, -0.2), (x, y, -0.95)], 0.025, mat("reel", (0.44, 0.47, 0.52), 0.4)) for x, y in ((-0.28, -0.2), (0.28, -0.2), (0, 0.30))]
    e = join("kam", q, loc)
    e.scale = (s, s, s)
    return e


def build(st):
    M = st.M
    O = {}
    ty, hub, sp = mat("tyr", (0.13, 0.13, 0.16), 0.8), mat("hub", (0.78, 0.80, 0.82), 0.35), mat("spk", (0.16, 0.66, 0.68), 0.45)
    gold = mat("gold", (1.0, 0.76, 0.16), 0.4, emit=(1, 0.65, 0.1), strength=0.25)
    red = mat("redg", (0.92, 0.18, 0.12), 0.4, emit=(1, 0.1, 0.05), strength=0.2)
    grn = mat("teag", (0.08, 0.64, 0.56), 0.4, emit=(0.02, 0.6, 0.5), strength=0.15)
    # ---- a film on the telly
    st.set("tela", 5.8, 4.6, (0.70, 0.54, 0.38), (0.36, 0.50, 0.62))
    box("tv", (0, 0.40, 1.66), (2.62, 0.22, 2.02), M["dark"], 0.07)
    box("tvs", (0, 0.26, 1.66), (2.40, 0.04, 1.80), mat("sky", (0.55, 0.78, 0.90), 0.8), 0.02)
    box("tvg", (0, 0.235, 0.98), (2.40, 0.03, 0.42), mat("road", (0.46, 0.46, 0.48), 0.8), 0.01)
    box("tvt", (0, 0.40, 0.34), (1.9, 0.62, 0.60), mat("rack", (0.46, 0.30, 0.20), 0.7), 0.04)
    O["dash"] = [box("ds", (0, 0, 0), (0.30, 0.012, 0.035), M["white"], 0.004) for _ in range(6)]
    P = [(-1.02, 0.18), (-1.05, 0.44), (-0.92, 0.58), (-0.55, 0.62), (-0.36, 0.96), (0.30, 0.96), (0.56, 0.62), (0.94, 0.54), (1.06, 0.42), (1.04, 0.18)]
    join("fc", [prism("f0", P, 0.10, mat("fcar", (0.94, 0.34, 0.24), 0.4), bevel=0.03), prism("f1", [(-0.40, 0.64), (-0.26, 0.88), (-0.05, 0.88), (-0.05, 0.64)], 0.12, mat("glassb", (0.72, 0.90, 0.96), 0.2), bevel=0.01), prism("f2", [(0.03, 0.64), (0.03, 0.88), (0.24, 0.88), (0.42, 0.64)], 0.12, mat("glassb", (0.72, 0.90, 0.96), 0.2), bevel=0.01)], (0, 0.17, 1.02))
    O["fw"] = [wheel("fw", sp, hub, ty, 0.27, w=0.06) for _ in (0, 1)]
    for o, x in zip(O["fw"], (-0.60, 0.62)):
        o.location = (x, 0.08, 1.20)
    O["you"] = Boneco(M, you=True, s=0.80)
    # ---- the camera takes one picture after the other
    st.set("fotos", 5.8, 4.6, (0.80, 0.70, 0.56), (0.94, 0.72, 0.46))
    O["cw"] = wheel("cw", sp, hub, ty, 0.62)
    O["cw"].location = (0.62, 0.55, 0.78)
    box("st", (0.62, 0.62, 0.10), (0.9, 0.5, 0.14), mat("rack", (0.46, 0.30, 0.20), 0.7), 0.04)
    O["cam"] = camera(M, (-0.72, -0.10, 1.02), 1.0)
    O["cam"].rotation_euler = (0, 0, PI - 1.05)
    O["fl"] = ball("fl", (0, 0, 0), 0.10, mat("flash", (1, 1, 0.95), 0.4, emit=(1, 1, 0.9), strength=3.0), 18)
    O["ph"] = []
    for i in range(4):
        e = join("ph", [box("p0", (0, 0, 0), (0.57, 0.05, 0.70), M["white"], 0.015), box("p1", (0, -0.028, 0.035), (0.50, 0.012, 0.53), mat("sky", (0.55, 0.78, 0.90), 0.8), 0.004)])
        q = wheel("pw", sp, hub, ty, 0.185, w=0.03)
        q.parent = e
        q.location = (0, -0.05, 0.035)
        O["ph"].append((e, q))
    # ---- two pictures one after the other: the long way and the short way
    st.set("curto", 5.8, 4.6, (0.74, 0.70, 0.62), (0.24, 0.34, 0.48))
    O["big"] = wheel("big", sp, hub, ty, 0.95, mark=gold)
    O["big"].location = (0, 0.1, 1.42)
    gh = box("gh", (0.46 * 0.95 * math.sin(math.radians(72)), 0.13, 0.46 * 0.95 * math.cos(math.radians(72))), (0.10, 0.05, 0.70), mat("ghost", (0.86, 0.88, 0.90), 0.8), 0.02)
    gh.rotation_euler = (0, math.radians(72), 0)
    O["gh"] = empty("ghe", (0, 0.1, 1.42))
    gh.parent = O["gh"]
    O["arc"] = [tube("arc", [(0, 0, 0)] * 41, 0.040, m) for m in (red, grn)]
    O["tip"] = [prism("tp", [(0, -0.13), (0.24, 0), (0, 0.13)], 0.08, m, (0, 0, 0), 0.01) for m in (red, grn)]
    # ---- this very video
    st.set("aqui", 5.8, 4.6, (0.80, 0.70, 0.56), (0.30, 0.52, 0.54))
    O["you2"] = Boneco(M, you=True, s=0.92)
    O["re"] = wheel("re", mat("spk2", (0.98, 0.60, 0.16), 0.45), hub, ty, 0.86)
    O["re"].location = (0.0, 0.35, 1.36)
    box("st2", (0, 0.40, 0.22), (0.30, 0.34, 0.40), mat("rack", (0.46, 0.30, 0.20), 0.7), 0.04)
    O["al"] = arrow("al", gold, 0.8, 0.14)
    return O


def curve(o, tip, c, r, a0, a1, y):
    """An arrow bent round the point c, from the angle a0 to a1 (clockwise from the top)."""
    a1b = a0 + (a1 - a0) * 0.82
    P = [(c[0] + r * math.sin(lerp(a0, a1b, k / 40)), y, c[1] + r * math.cos(lerp(a0, a1b, k / 40))) for k in range(41)]
    retube(o, P)
    s = 1 if a1 > a0 else -1
    tip.location = P[-1]
    tip.rotation_euler = (0, a1b + (0 if s > 0 else PI), 0)


# how far the wheel turns between two pictures of this video (degrees); it only ever turns to the right
def turned(b):
    """b seconds after the wheel of the last set starts: the angle, in radians."""
    n = int(round(max(0.0, b) * 24))
    a = 0.0
    for i in range(n):
        u = i / 24
        v = lerp(6, 30, u / 1.2) if u < 1.2 else lerp(30, 58, (u - 1.2) / 0.4) if u < 1.6 else lerp(58, 66, smooth((u - 1.6) / 0.6)) if u < 3.6 else lerp(66, 72, smooth((u - 3.6) / 0.4))
        a += v
    return math.radians(a % 360)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "tela":
        y = t - T_ASK
        a = math.radians(-5.0) * t * 24
        for o in O["fw"]:
            o.rotation_euler = (0, a, 0)
        for i, o in enumerate(O["dash"]):
            o.location = (1.35 - (i * 0.46 + t * 1.9) % 2.7, 0.21, 0.92)
            show(o, abs(o.location.x) < 1.04)
        O["you"].set((-0.98, -1.05, 0.03), 0.0 if y > 0 or t > T_GUESS else 2.6, look=(0.25, 0.1) if y > 0 or t > T_GUESS else (0, 0.15), mouth="smile" if y > 0 else "o" if t < T_GUESS else "flat", brow=0.6, armR=(2.0, 0.5) if y > 0 or t > T_GUESS else (0.2, 0.1), armL=(0.1, 0.1), t=t, arrow=True)
        return {"pts": {"w": (0.62, -0.2, 0.74)}, "g": t - T_GUESS, "y": y}
    if w == "fotos":
        a = t - T_CAM
        O["cw"].rotation_euler = (0, math.radians(3.2) * t * 24, 0)
        fl = 0.0
        for i, (e, q) in enumerate(O["ph"]):
            t0 = 1.6 + 0.65 * i
            put(e, (-0.93 + 0.62 * i, -0.15, 2.36), (0, 0.04 * (-1) ** i, 0), max(1e-4, pop(a, t0 + 0.08, 0.3)))
            q.rotation_euler = (0, math.radians(62 * i), 0)
            fl = max(fl, 1 - abs(a - t0) / 0.09)
        put(O["fl"], (-0.36, -0.34, 1.22), None, max(0.0, fl))
        return {"pts": {"c": (-0.72, -0.8, 0.40)}, "a": a}
    if w == "curto":
        a, s = t - T_SHORT, t - T_STILL
        c = (0.0, 1.42)
        if s < 0:
            real = 54.0
            hop = 1 if a > 1.2 else 0
            O["big"].rotation_euler = (0, math.radians(real * hop), 0)
            k0, k1 = smooth((a - 1.6) / 1.2), smooth((a - 3.9) / 0.6)
            curve(O["arc"][0], O["tip"][0], c, 0.56, 0.0, math.radians(max(6.0, (real - 6) * k0)), -0.12)
            curve(O["arc"][1], O["tip"][1], c, 1.18, math.radians(74), math.radians(74 - max(4.0, 24 * k1)), -0.10)
            on = (a > 1.6, a > 3.9)
            put(O["gh"], None, None, pop(a, 3.5, 0.3))
        else:
            O["big"].rotation_euler = (0, math.radians(72.0 * int(max(0.0, s - 0.6) / 0.9)), 0)
            on = (s > 0.6, False)
            put(O["gh"], None, None, 0.0)
            curve(O["arc"][0], O["tip"][0], c, 0.56, 0.0, math.radians(72.0 * max(0.08, min(1.0, ((s - 0.6) % 0.9) / 0.4))), -0.10)
        for i in (0, 1):
            show([O["arc"][i], O["tip"][i]], on[i])
        return {"pts": {"r": (0.0, -0.5, 0.98), "s": (0.98, -0.5, 1.28), "g": (0, -0.5, 0.60)}, "a": a, "s": s}
    if w == "aqui":
        b = t - T_HERE
        O["re"].rotation_euler = (0, turned(b - 1.4), 0)
        put(O["al"], (-0.40, 0.0, 2.50), None, max(1e-4, pop(b, 0.7, 0.3)))
        O["you2"].set((-0.88, -0.95, 0.03), 0.35, armR=(1.9, 0.3), armL=(0.2, 0.1), look=(0.1, 0.15), mouth="o" if b > 4.4 else "smile", brow=0.8 if b > 4.4 else 0.2, t=t, arrow=True)
        return {"pts": {}, "b": b}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "tela":
        if row["y"] > 0:
            return ("CARRO? HÉLICE? VENTILADOR?", None, GOLD, INK, 46)
        return ("RODA DE RÉ?!", None, RED, CREAM, 62) if row["g"] < 0 else (["DEFEITO DO CARRO?", "É EFEITO ESPECIAL?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK, 54)
    if w == "fotos":
        return ("24 FOTOS", "EM CADA SEGUNDO", GOLD, INK)
    if w == "curto":
        if row["s"] > 0:
            return ("PARADA?!", "MAS ELA ANDOU UM RAIO INTEIRO", RED, CREAM)
        return ("FOTO 1", None, CREAM, INK) if row["a"] < 1.2 else ("FOTO 2", None, CREAM, INK) if row["a"] < 3.9 else ("O CÉREBRO ESCOLHE O CURTO", None, TEAL, CREAM, 48)
    b = row["b"]
    return ("GIRANDO PRA DIREITA", None, GOLD, INK, 54) if b < 3.5 else ("“VOLTOU”?!", None, RED, CREAM) if b < 5.2 else ("“PAROU”?!", None, RED, CREAM)


EP = dict(
    end=END, title=("POR QUE A RODA", "GIRA PRA TRÁS?"), counter=counter, fstop=3.6,
    shots=[(0, "tela", (0, 0, 1.48), 4.9, -4, 5), (T_GUESS, "tela", (0.0, 0, 1.45), 4.8, 3, 5), (T_CAM, "tela", (0.0, 0, 1.44), 4.8, -3, 5), (T_CAM, "fotos", (0, 0, 1.42), 4.9, -4, 6, "cut"), (T_SHORT, "fotos", (0, 0, 1.45), 4.7, 3, 6), (T_SHORT, "curto", (0, 0, 1.42), 4.9, -3, 4, "cut"), (T_STILL, "curto", (0.05, 0, 1.42), 4.7, 3, 4), (T_HERE, "curto", (0, 0, 1.42), 4.6, -2, 4),
           (T_HERE, "aqui", (0, 0, 1.42), 4.9, -3, 4, "cut"), (T_ASK, "aqui", (0, 0, 1.45), 4.7, 3, 4), (T_ASK, "tela", (0, 0, 1.45), 4.9, 4, 5, "cut"), (T_CARD - 0.1, "tela", (0, 0, 1.45), 4.8, -3, 5), (T_CARD + 1.2, "tela", (0, 0, 0.95), 7.6, -3, 6)],
    caps=[(0.0, "O CARRO VAI PRA FRENTE"), (1.8, "E A RODA GIRA PRA TRÁS?", RED, CREAM), (T_GUESS, "VOCÊ JÁ VIU ISSO NA TV"), (T_CAM, "A CÂMERA NÃO FILMA: FOTOGRAFA"), (T_CAM + 1.7, "24 FOTOS POR SEGUNDO", GOLD, INK), (T_CAM + 3.8, "ENTRE UMA E OUTRA, NINGUÉM VÊ"), (T_SHORT, "DUAS FOTOS. OLHA O RAIO AMARELO"), (T_SHORT + 1.6, "ELE ANDOU QUASE ATÉ O PRÓXIMO", RED, CREAM), (T_SHORT + 3.9, "MAS PARECE QUE VOLTOU UM POUCO", TEAL, CREAM), (T_SHORT + 5.6, "O CÉREBRO LIGA O MAIS PERTO"), (T_STILL, "E SE ANDAR UM RAIO CERTINHO?"), (T_STILL + 1.9, "PARECE QUE NÃO SAIU DO LUGAR", GOLD, INK), (T_HERE, "ESTE VÍDEO TAMBÉM TEM 24 FOTOS"), (T_HERE + 1.6, "ELA SÓ ACELERA PRA DIREITA:", GOLD, INK), (T_HERE + 3.6, "VOLTOU?"), (T_HERE + 5.2, "PAROU? NÃO. É O TRUQUE!", TEAL, CREAM), (T_ASK, "ONDE VOCÊ JÁ VIU ISSO?"), (T_ASK + 1.8, "CONTA AÍ NOS COMENTÁRIOS", GOLD, INK)],
    tags=[(1.0, T_GUESS, "w", "OLHA!", GOLD, INK, 0, 32), (T_SHORT + 2.2, T_STILL, "r", "ANDOU ISTO", RED, CREAM, 0, 30), (T_SHORT + 4.3, T_STILL, "s", "PARECE ISTO", TEAL, CREAM, 0, 30)],
    card=(T_CARD, [(GOLD, "24 FOTOS POR SEGUNDO", "vídeo é foto atrás de foto"), (TEAL, "O CAMINHO MAIS CURTO", "o cérebro liga o raio mais perto"), (RED, "QUASE UM RAIO = RÉ", "um raio inteiro = parada")], "PRÓXIMO: POR QUE O CARANGUEJO ANDA DE LADO?"),
    cues=[(0.1, "crowd_walk.wav", 0.12), (1.8, "squeak.wav", 0.35), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_CAM + 1.6, "clink.wav", 0.4), (T_CAM + 2.25, "clink.wav", 0.4), (T_CAM + 2.9, "clink.wav", 0.4), (T_CAM + 3.55, "clink.wav", 0.4), (T_SHORT + 1.2, "clink.wav", 0.4), (T_SHORT + 1.7, "slide-down.wav", 0.25), (T_SHORT + 3.9, "ding.wav", 0.4), (T_STILL + 0.6, "clonk.wav", 0.3), (T_STILL + 1.5, "clonk.wav", 0.3), (T_STILL + 2.4, "clonk.wav", 0.3), (T_STILL + 3.3, "clonk.wav", 0.3), (T_HERE + 1.4, "power-up.wav", 0.4), (T_HERE + 4.0, "ding.wav", 0.35), (T_HERE + 5.0, "boing.wav", 0.4), (T_ASK, "squeak.wav", 0.25), (T_ASK + 1.8, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

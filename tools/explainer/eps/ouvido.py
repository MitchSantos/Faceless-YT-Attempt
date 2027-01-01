"""CuboLab EP129: "Por que o ouvido estala no avião?" (the little tube to the throat). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_IN, T_UP, T_TUBE, T_SWAL, T_POP, T_DOWN, T_TIP, T_ASK, T_CARD = 3.6, 7.2, 10.8, 14.8, 18.6, 21.4, 24.2, 28.2, 32.6, 36.8


def build(st):
    M = st.M
    O = {}
    sk = M["skin"][1]
    shell, blu, seat = mat("shell", (0.92, 0.91, 0.88), 0.6), mat("skyw", (0.40, 0.68, 0.92), 0.5), mat("seat", (0.24, 0.40, 0.62), 0.7)
    wh = mat("cloudw", (0.98, 0.97, 0.95), 0.8)
    # ---- the cabin
    st.set("cabine", 5.8, 4.6, (0.40, 0.48, 0.58), (0.74, 0.78, 0.80))
    box("wl", (0, 1.05, 1.75), (5.4, 0.12, 3.5), shell, 0.03)
    O["cl"] = []
    for i, x in enumerate((-1.05, 0.35, 1.75)):
        blob("wf", (x, 0.985, 1.85), (0.46, 0.06, 0.62), mat("frame", (0.80, 0.79, 0.76), 0.6), 40)
        blob("wn", (x, 0.955, 1.85), (0.37, 0.05, 0.52), blu, 40)
        O["cl"].append([blob("wc", (0, 0, 0), (0.16, 0.02, 0.07), wh, 16) for _ in range(3)])
    for x in (-0.95, 0.75):
        merge("st", [box("s0", (x, 0.45, 0.42), (0.78, 0.72, 0.30), seat, 0.09), box("s1", (x, 0.80, 1.05), (0.78, 0.22, 1.25), seat, 0.10), box("s2", (x - 0.42, 0.45, 0.66), (0.09, 0.62, 0.10), M["dark"], 0.03), box("s3", (x + 0.42, 0.45, 0.66), (0.09, 0.62, 0.10), M["dark"], 0.03), box("s4", (x, 0.45, 0.16), (0.5, 0.5, 0.26), M["dark"], 0.03)])
    O["you"], O["ot"] = Boneco(M, you=True, s=1.22), Boneco(M, shirt=2, skin=3, hair=2, s=1.18, long_hair=True)
    O["gum"] = ball("gum", (0, 0, 0), 0.10, mat("gumm", (0.98, 0.56, 0.68), 0.25), 24)
    O["zap"] = [prism("zp", [(-0.04, 0.16), (0.05, 0.16), (0.01, 0.03), (0.07, 0.03), (-0.05, -0.17), (-0.01, -0.03), (-0.07, -0.03)], 0.03, mat("zapm", (0.98, 0.78, 0.22), 0.4), (0, 0, 0), 0.004) for _ in range(4)]
    # ---- inside the ear, cut open like a cake: outside air on the left, the little room, and the tube down to the throat
    st.set("orelha", 5.8, 4.6, (0.80, 0.66, 0.54), (0.30, 0.44, 0.52))
    fl, pk = mat("flesh", (0.93, 0.66, 0.58), 0.75), mat("flesh2", (0.82, 0.42, 0.40), 0.7)
    box("h0", (0.25, 0.62, 1.55), (3.0, 0.5, 2.9), fl, 0.10)
    box("h1", (0.25, 0.62, 1.53), (3.06, 0.42, 3.00), sk, 0.10)
    # rooms: dark hollows laid on the front of the block
    hol = mat("hollow", (0.36, 0.17, 0.17), 0.9)
    O["canal"] = merge("cn", [tube("c0", [(-1.32, 0.40, 1.95), (-0.42, 0.40, 1.95)], 0.27, hol), tube("c1", [(-1.36, 0.36, 1.95), (-1.24, 0.36, 1.95)], 0.30, sk)])
    O["room"] = blob("rm", (0.12, 0.40, 1.98), (0.52, 0.12, 0.44), hol, 40)
    O["ear"] = merge("ear", [tube("e0", bez([(-1.38, 0.36, 1.42), (-1.62, 0.32, 1.62), (-1.76, 0.30, 2.10), (-1.62, 0.30, 2.52), (-1.38, 0.34, 2.50)], 16), 0.11, sk), blob("e1", (-1.46, 0.36, 1.50), (0.15, 0.12, 0.17), sk, 20)])
    O["tube"] = tube("tb", [(0.42, 0.33, 1.74 - 0.05 * k) for k in range(25)], 0.09, pk)
    O["bore"] = tube("tbi", [(0.42, 0.33, 1.74 - 0.05 * k) for k in range(25)], 0.05, hol)
    O["thr"] = merge("tr", [tube("t0", [(1.22, 0.40, 1.15), (1.22, 0.40, 0.12)], 0.30, pk), tube("t1", [(1.22, 0.26, 1.165), (1.22, 0.26, 0.12)], 0.20, hol)])
    O["mem"] = tube("mem", [(-0.42, 0.085, 1.68 + 0.54 * k / 16) for k in range(17)], 0.034, mat("drm", (0.99, 0.88, 0.70), 0.35), res=8)
    am, ao = mat("airin", (0.98, 0.76, 0.24), 0.4), mat("airout", (0.42, 0.78, 0.92), 0.4)
    O["ai"] = [ball("ai", (0, 0, 0), 0.048, am, 14) for _ in range(20)]
    O["ao"] = [ball("ao", (0, 0, 0), 0.046, ao, 14) for _ in range(16)]
    O["ln"] = [prism("ln", [(0.0, 0.035), (0.30, 0.012), (0.30, -0.012), (0.0, -0.035)], 0.05, mat("popm", (0.98, 0.78, 0.22), 0.4), (0, 0, 0), 0.006) for _ in range(9)]
    return O


def sway(x, z, t, k=1.0):
    """One slow current for all the balls, so neighbours move together and never run into each other."""
    return x + 0.035 * k * math.sin(3.1 * t + 2.2 * z) + 0.016 * k * math.sin(7.3 * t + 3 * x), 0.19, z + 0.030 * k * math.sin(3.7 * t + 2.4 * x + 1) + 0.014 * k * math.sin(8.1 * t + 3 * z)


def inside(i, t, cx, cz, rx, rz):
    """A place for a ball of air in the round room: a sunflower that turns to and fro."""
    j = (i * 7) % 20
    r, a = 0.90 * math.sqrt((j + 0.5) / 20), 2.39996 * j + 0.9 * math.sin(0.8 * t)
    return sway(cx + rx * r * math.cos(a), cz + rz * r * math.sin(a), t)


def outside(i, t, cx, cz, rx, rz):
    """A place for a ball of air in the ear canal."""
    j = (i * 5) % 16
    c, q = j // 3, j % 3
    return sway(cx + rx * (-0.86 + 0.30 * c + 0.15 * (q % 2)), cz + rz * (-0.52 + 0.52 * q), t, 0.8)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "cabine":
        tip, y = t - T_TIP, t - T_ASK
        for i, q in enumerate(O["cl"]):
            x0 = (-1.05, 0.35, 1.75)[i]
            for j, o in enumerate(q):
                u = (t * (0.55 + 0.1 * j) + 0.37 * j + 0.2 * i) % 1
                dx, dz = lerp(0.40, -0.40, u), (-0.22, 0.05, 0.26)[j] + (lerp(0.2, -0.2, u) if tip < 0 else 0)
                k = max(0.0, 1 - (abs(dx) / 0.30) ** 4) * max(0.0, 1 - (abs(dz) / 0.44) ** 4)
                put(o, (x0 + dx, 0.905, 1.85 + dz), None, max(0.0, k))
        if tip < 0:                                               # it hurts a little
            p = smooth((t - 0.5) / 0.5)
            O["you"].set((-0.95, 0.30, 0.22), 0.18 + 0.06 * S(t * 2), armL=(2.25 * p, -0.30), armR=(2.25 * p, -0.30), sit=1.0, tilt=0.16 * S(t * 2.2), mouth="sad" if t > 0.6 else "smile", brow=-0.9, eyes=0.35 if t > 0.6 else 1.0, t=t)
            O["ot"].set((0.75, 0.30, 0.22), -0.10, armL=(0.4, 0.05), armR=(0.4, 0.05), sit=1.0, look=(-0.7, 0) if t > 1.2 else (0.2, 0.1), mouth="flat", t=t)
        elif y < 0:
            chew = 0.5 + 0.5 * S(t * 11)
            O["you"].set((-0.95, 0.30, 0.22), 0.25, armL=(0.4, 0.05), armR=(0.4, 0.05), sit=1.0, mouth="o" if chew > 0.5 else "flat", squash=1 + 0.015 * chew, t=t)
            O["ot"].set((0.75, 0.30, 0.22), -0.15, armL=(0.4, 0.05), armR=(0.4, 0.05), sit=1.0, yawn=cena.yawning(t, T_TIP + 1.0, 2.6), mouth="smile", t=t)
        else:
            O["you"].set((-0.95, 0.30, 0.22), 0.10, armL=(0.4, 0.05), armR=(2.5, 0.2 + 0.2 * S(t * 8)), sit=1.0, mouth="laugh", t=t)
            O["ot"].set((0.75, 0.30, 0.22), -0.2, armL=(0.4, 0.05), armR=(0.4, 0.05), sit=1.0, look=(-0.5, 0.05), mouth="smile", t=t)
        put(O["gum"], tuple(O["you"].at((0.05, -0.24, 0.085))), None, (0.35 + 0.95 * smooth(((tip + 0.3) % 2.0) / 1.4) * (1 if (tip + 0.3) % 2.0 < 1.7 else 0)) if 0 < tip and y < 0 else 0.0)
        for i, o in enumerate(O["zap"]):
            on = 0.6 < t < T_IN and int(t * 5 + i) % 2 == 0
            sd = -1 if i % 2 == 0 else 1
            q = O["you"].at((sd * (0.36 + 0.10 * (i // 2)), -0.05, 0.30 + 0.16 * (i // 2)))
            put(o, tuple(q), (0, sd * 0.5, 0), 1.0 if on else 0.0)
        return {"pts": {"g": tuple(O["you"].at((0.0, -0.3, 0.62))), "y": tuple(O["ot"].at((0, -0.3, 0.62)))}, "g": t - T_GUESS, "tip": tip, "y": y}
    if w == "orelha":
        a, sw, pp, dn = t - T_UP, t - T_SWAL, t - T_POP, t - T_DOWN
        # how far the drum bulges: + = to the left (outwards, going up), - = inwards (coming down)
        b = 0.85 * smooth(a / 2.0)
        if pp > 0:
            b *= max(0.0, 1 - pp / 0.12)
            b += 0.10 * math.exp(-5 * pp) * S(pp * 40)
        if dn > 0:
            b = -0.85 * smooth(dn / 1.6)
            if dn > 2.8:
                b *= max(0.0, 1 - (dn - 2.8) / 0.12)
        D = V((-0.42, 0.085, 1.95))

        def skin(z):                                              # where the drum stands at height z: a thin skin that bows out or in
            return D.x - 0.25 * b * max(0.0, 1 - ((z - D.z) / 0.27) ** 2)
        retube(O["mem"], [(skin(D.z - 0.27 + 0.54 * k / 16), D.y, D.z - 0.27 + 0.54 * k / 16) for k in range(17)], [1.0 - 0.22 * abs(b)] * 17)
        # the tube: shut (thin) and open (wide)
        op = 0.0
        if sw > 0 and dn < 0:
            op = smooth((sw - 2.4) / 0.25) * (1 - smooth((sw - 4.4) / 0.4))
        if dn > 0:
            op = smooth((dn - 2.6) / 0.2) * (1 - smooth((dn - 3.6) / 0.3))
        path = bez([(0.42, 0.33, 1.72), (0.66, 0.32, 1.42), (0.92, 0.32, 1.12), (1.20, 0.33, 0.92)], 24)
        pinch = [1 - (0.55 * (1 - op)) * math.exp(-((k - 15) / 5) ** 2) for k in range(25)]
        retube(O["tube"], path, [1.15 * q for q in pinch])
        retube(O["bore"], [tuple(V(p) + V((0, -0.062, 0))) for p in path], [max(0.02, 1.15 * (1 - (0.98 * (1 - op)) * math.exp(-((k - 15) / 6) ** 2))) for k in range(25)])
        # air outside: many balls down here, few up there
        few = smooth(a / 2.4) if dn < 0 else 1 - smooth(dn / 1.6)
        for i, o in enumerate(O["ao"]):
            p = outside(i, t, -1.02, 1.95, 0.46, 0.20)
            p = (min(p[0], skin(p[2]) - 0.085), 0.07, p[2])
            put(o, p, None, 1.0 if i < 5 else min(1.0, max(0.0, 1 - few * 1.6 + 0.04 * i * (1 - few))) if few < 0.98 else 0.0)
        # air inside: it stays, until the tube opens
        for i, o in enumerate(O["ai"]):
            c = (0.12, 1.98)
            p = V(inside(i, t, c[0] - 0.10 * max(0.0, b), c[1], 0.44, 0.36))
            p.x, p.y = max(p.x, skin(p.z) + 0.095), 0.10
            k = 1.0
            if i >= 7:                                            # the ones that leave
                if dn < 0:
                    u = (sw - 2.5 - 0.09 * (i - 7)) / 0.7 if sw > 0 else -1
                    if u > 0:
                        j = min(23.99, u * 24)
                        q = V(path[int(j)]).lerp(V(path[int(j) + 1]), j % 1) + V((0, -0.16, 0))
                        p = p.lerp(q, min(1.0, u * 5))
                        k = 1.0 if u < 0.97 else 0.0
                else:
                    u = (dn - 2.7 - 0.05 * (i - 7)) / 0.6         # and they come back when we go down
                    if u <= 0:
                        k = 0.0
                    elif u < 1:
                        j = 24 - min(23.99, u * 24)
                        q = V(path[int(j)]) + V((0, -0.16, 0))
                        p = q.lerp(p, max(0.0, u * 5 - 4))
            put(o, tuple(p), None, k)
        f = pp if dn < 0 else dn - 2.8
        for i, o in enumerate(O["ln"]):                          # little rays: poc!
            an = 2 * PI * i / 9
            r = 0.36 + 0.34 * smooth(f / 0.3)
            put(o, (-0.42 + r * C(an), 0.05, 1.95 + r * S(an)), (0, -an, 0), (1.0 if f < 0.3 else max(0.0, 1 - (f - 0.3) / 0.25)) if 0 < f < 0.55 else 0.0)
        return {"pts": {"o": (-1.05, 0.0, 2.36), "i": (0.20, 0.0, 2.58), "d": (-0.42, -0.1, 1.42), "t": (0.62, -0.1, 0.98)}, "a": a, "sw": sw, "pp": pp, "dn": dn}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "cabine":
        if row["y"] > 0:
            return ("QUAL É O SEU TRUQUE?", None, GOLD, INK, 54)
        if row["tip"] > 0:
            return ("AJUDA O TUBINHO", None, TEAL, CREAM, 58)
        return ("AI, MEU OUVIDO!", None, RED, CREAM, 58) if row["g"] < 0 else (["ALTURA?", "BARULHO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK)
    if row["a"] < 0:
        return ("DENTRO DO OUVIDO", None, CREAM, INK, 58)
    if row["dn"] > 0:
        return ("DESCENDO: AO CONTRÁRIO", None, TEAL, CREAM, 50) if row["dn"] < 2.8 else ("POC!", None, GOLD, INK)
    if row["pp"] > 0:
        return ("POC!", None, GOLD, INK)
    return ("SUBINDO: ESTUFOU", None, RED, CREAM, 58) if row["sw"] < 0 else ("ENGOLE!", None, TEAL, CREAM)


EP = dict(
    end=END, title=("POR QUE O OUVIDO", "ESTALA NO AVIÃO?"), counter=counter, fstop=3.4,
    shots=[(0, "cabine", (-0.12, 0, 1.45), 4.5, -5, 6), (T_IN, "cabine", (-0.35, 0, 1.45), 3.9, 4, 6), (T_IN, "orelha", (-0.12, 0, 1.55), 5.2, -4, 5, "cut"), (T_TUBE, "orelha", (-0.10, 0, 1.70), 4.6, 3, 5), (T_SWAL, "orelha", (0.05, 0, 1.55), 4.6, -3, 5), (T_TIP, "orelha", (-0.05, 0, 1.62), 4.4, 3, 5),
           (T_TIP, "cabine", (-0.10, 0, 1.42), 4.5, -4, 6, "cut"), (T_CARD - 0.1, "cabine", (-0.10, 0, 1.40), 4.2, 4, 6), (T_CARD + 1.2, "cabine", (0, 0, 0.85), 7.4, 3, 7)],
    caps=[(0.0, "O AVIÃO SOBE… E O OUVIDO ENTOPE"), (2.0, "DEPOIS: POC!", GOLD, INK), (T_IN, "ATRÁS DO TÍMPANO TEM UMA SALINHA"), (T_IN + 2.0, "CHEIA DE AR"), (T_UP, "LÁ EM CIMA, SOBRA MENOS AR FORA"), (T_UP + 2.2, "O AR DE DENTRO EMPURRA", RED, CREAM), (T_TUBE, "A SAÍDA É ESTE TUBINHO"), (T_TUBE + 2.0, "QUE VIVE FECHADO", RED, CREAM), (T_SWAL, "QUANDO VOCÊ ENGOLE"), (T_SWAL + 1.6, "ELE ABRE UM INSTANTE", GOLD, INK), (T_POP, "O AR SAI E O TÍMPANO VOLTA"), (T_DOWN, "NA DESCIDA, ELE É SUGADO"), (T_DOWN + 2.3, "ENGOLE DE NOVO…", GOLD, INK), (T_TIP, "MASCAR CHICLETE AJUDA"), (T_TIP + 2.0, "BOCEJAR TAMBÉM", GOLD, INK), (T_ASK, "E VOCÊ, FAZ O QUÊ?"), (T_ASK + 2.0, "CONTA AQUI NOS COMENTÁRIOS")],
    tags=[(T_IN + 0.5, T_UP + 2.0, "o", "FORA", TEAL, CREAM, 0, 34), (T_IN + 0.9, T_TUBE, "i", "SALINHA", GOLD, INK, 0, 34), (T_IN + 1.3, T_TUBE + 0.2, "d", "TÍMPANO", CREAM, INK, 0, 32), (T_TUBE + 0.3, T_POP, "t", "TUBINHO", RED, CREAM, 0, 34), (T_TIP + 0.4, T_ASK, "g", "CHICLETE", CREAM, INK, 0, 30), (T_TIP + 1.6, T_ASK, "y", "BOCEJO", CREAM, INK, 0, 30)],
    card=(T_CARD, [(RED, "O AR DE FORA MUDA RÁPIDO", "e o de dentro fica preso"), (GOLD, "ENGOLIR ABRE O TUBINHO", "o ar passa: poc!"), (TEAL, "CHICLETE E BOCEJO AJUDAM", "na subida e na descida")], "PRÓXIMO: POR QUE O BUMERANGUE VOLTA?"),
    cues=[(0.1, "wind_mighty.wav", 0.10), (0.6, "squeak.wav", 0.3), (2.0, "clink.wav", 0.45), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_IN, "zip-up.wav", 0.35), (T_IN + 0.9, "ding.wav", 0.3), (T_UP, "power-up.wav", 0.3), (T_UP + 1.0, "squeak.wav", 0.35), (T_TUBE, "clink.wav", 0.35), (T_TUBE + 2.0, "clonk.wav", 0.35), (T_SWAL + 0.6, "drip.wav", 0.4), (T_SWAL + 2.4, "slide-down.wav", 0.3), (T_POP, "boing.wav", 0.4), (T_POP + 0.02, "clonk.wav", 0.55), (T_DOWN, "slide-down.wav", 0.3), (T_DOWN + 2.8, "clonk.wav", 0.55), (T_TIP, "ding.wav", 0.35), (T_TIP + 1.4, "puff.wav", 0.35), (T_ASK, "boing.wav", 0.35), (T_ASK + 2.0, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

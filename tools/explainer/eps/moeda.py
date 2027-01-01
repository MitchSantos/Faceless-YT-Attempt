"""CuboLab EP108: "Por que a moeda tem risquinhos?" (against people who shaved the gold off). Facts and sources: docs/explainer/SLATE5.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_ZOOM, T_OLD, T_CLIP, T_RICH, T_RIDGE, T_CATCH, T_NEWT, T_NOW, T_CARD = 3.2, 6.4, 8.6, 13.6, 17.0, 20.4, 25.2, 30.4, 36.8


def coin(name, m, r=1.0, h=0.16, ridges=0, face=None, m2=None, gap=None):
    """A coin standing on its edge, facing us; ridges on the rim; gap: (from, to) angle where the rim was filed flat."""
    n = max(96, ridges * 4)
    P = []
    for i in range(n):
        a = 2 * PI * i / n
        rr = r
        if ridges:
            rr = r - (0.030 * r if (i % 4) in (2, 3) else 0.0)
        if gap and gap[0] <= a <= gap[1]:
            c, half = (gap[0] + gap[1]) / 2, (gap[1] - gap[0]) / 2
            rr = min(rr, r * 0.965 * math.cos(half) / math.cos(a - c))
        P.append((rr * math.cos(a), rr * math.sin(a)))
    q = [prism("c0", P, h, m, bevel=0.0)]
    for s in (-1, 1):
        q.append(ring("c1", (0, s * h / 2, 0), r * 0.86, 0.022 * r, m2 or m, (PI / 2, 0, 0), 72))
    if face == "1":
        q += [prism("c2", [(-0.10, -0.42), (0.16, -0.42), (0.16, 0.44), (0.02, 0.44), (-0.22, 0.24), (-0.14, 0.14), (-0.10, 0.18)], h + 0.07, m2 or m, bevel=0.02)]
    elif face == "head":
        q += [blob("c3", (0, -h / 2, 0.10), (0.34 * r, 0.05, 0.42 * r), m2 or m, 28), blob("c4", (0, -h / 2, -0.46 * r), (0.46 * r, 0.05, 0.22 * r), m2 or m, 28)]
        q += [prism("c5", [(-0.32 * r, 0.40 * r), (-0.32 * r, 0.62 * r), (-0.16 * r, 0.50 * r), (0, 0.68 * r), (0.16 * r, 0.50 * r), (0.32 * r, 0.62 * r), (0.32 * r, 0.40 * r)], h + 0.07, m2 or m, bevel=0.01)]
    return merge(name, q)


def build(st):
    M = st.M
    O = {}
    sil, sil2 = mat("silv", (0.78, 0.80, 0.84), 0.28), mat("silv2", (0.90, 0.92, 0.95), 0.25)
    au, au2 = mat("gold", (0.96, 0.68, 0.18), 0.28), mat("gold2", (1.0, 0.80, 0.34), 0.25)
    st.set("hoje", 5.8, 4.6, (0.80, 0.68, 0.54), (0.40, 0.58, 0.68))
    O["c0"] = coin("coin0", sil, 1.0, 0.24, 90, "1", sil2)
    O["you"] = Boneco(M, you=True, s=1.15)
    # ---- long ago: gold coins and a man with shears
    st.set("antes", 5.8, 4.6, (0.52, 0.36, 0.24), (0.70, 0.44, 0.30))
    wd = mat("bench", (0.48, 0.29, 0.17), 0.6)
    box("tb", (0, 0.05, 0.66), (2.75, 1.15, 0.12), wd, 0.03)
    for x in (-1.2, 1.2):
        box("tl", (x, 0.05, 0.32), (0.16, 0.9, 0.58), wd, 0.02)
    O["thief"] = Boneco(M, shirt=3, skin=1, hair=2, s=1.5)
    box("stool", (0, 1.00, 0.18), (0.95, 0.62, 0.30), wd, 0.03)          # he stands on a step: face and hands above the coin
    hat = mat("cap", (0.34, 0.22, 0.30), 0.8)
    O["hat"] = join("hat", [lathe("h0", [(0.0, 0.22), (0.14, 0.20), (0.24, 0.10), (0.27, 0.0), (0.0, 0.0)], hat, seg=32), ring("h1", (0, 0, 0.01), 0.265, 0.035, hat, seg=32)])
    O["c1"] = [coin("cc%d" % i, au, 0.36, 0.07, 0, "head", au2) for i in range(1)]
    O["c1"] += [copy(O["c1"][0]) for _ in range(5)]
    st_ = mat("steel", (0.70, 0.72, 0.78), 0.25)
    O["sh"] = [join("sh%d" % i, [prism("s0", [(0.0, -0.045), (0.46, -0.012), (0.46, 0.012), (0.0, 0.045)], 0.03, st_, bevel=0.006), tube("s1", bez([(0, 0, 0), (-0.16, 0, -0.05 * k), (-0.34, 0, -0.12 * k)], 8), 0.026, st_)]) for i, k in enumerate((1, -1))]
    O["heap"] = [blob("gh", (0, 0, 0), (0.030, 0.012, 0.016), au2, 10) for _ in range(70)]
    # ---- the ridges give it away
    st.set("flagra", 5.8, 4.6, (0.80, 0.68, 0.54), (0.78, 0.38, 0.34))
    O["ok"] = coin("cok", au, 0.86, 0.22, 84, "head", au2)
    O["bad"] = coin("cbad", au, 0.86, 0.22, 84, "head", au2, gap=(0.35, 1.35))
    O["lens"] = join("lens", [ring("l0", (0, 0, 0), 0.40, 0.045, M["dark"], (PI / 2, 0, 0)), cyl("l1", (0, 0.0, 0), 0.38, 0.02, glass("lg", (0.86, 0.96, 1.0), 0.18), 40, (PI / 2, 0, 0)), tube("l2", [(0.30, 0, -0.30), (0.72, 0, -0.72)], 0.055, mat("hand", (0.60, 0.36, 0.20)))])
    # ---- a famous boss at the mint
    st.set("newton", 5.8, 4.6, (0.52, 0.40, 0.32), (0.30, 0.42, 0.54))
    O["nw"] = Boneco(M, shirt=1, skin=0, hair=3, s=1.75)
    wig = mat("wig", (0.90, 0.88, 0.84), 0.9)
    O["wig"] = join("wig", [blob("w0", (0, 0.03, 0.34), (0.25, 0.22, 0.13), wig, 28)] + [ball("w1", (s * (0.235 + 0.012 * (k % 2)), 0.02 - 0.05 * (k % 2), 0.30 - 0.10 * k), 0.082, wig, 18) for s in (-1, 1) for k in range(5)] + [ball("w2", (0.10 * j, 0.20, 0.28 - 0.12 * k), 0.10, wig, 16) for j in (-1, 0, 1) for k in range(4)])
    O["c2"] = coin("cn", au, 0.46, 0.10, 72, "head", au2)
    ap = mat("apple", (0.86, 0.16, 0.14), 0.35)
    O["ap"] = join("ap", [lathe("a0", [(0.0, 0.05), (0.05, 0.02), (0.13, 0.03), (0.165, 0.12), (0.15, 0.22), (0.08, 0.275), (0.0, 0.24)], ap, seg=28), tube("a1", [(0, 0, 0.24), (0.02, 0, 0.33)], 0.012, M["dark"])])
    # ---- today: fingers can read it
    st.set("dedos", 5.8, 4.6, (0.66, 0.62, 0.66), (0.34, 0.56, 0.58))
    O["bl"] = Boneco(M, shirt=2, skin=3, hair=0, s=1.6)
    gl = M["dark"]
    O["gls"] = join("gls", [blob("g0", (s * 0.105, 0, 0), (0.088, 0.022, 0.070), gl, 24) for s in (-1, 1)] + [box("g1", (0, 0, 0.01), (0.08, 0.016, 0.02), gl, 0.004)])
    O["two"] = [coin("r0", sil, 0.34, 0.11, 60, None, sil2), coin("r1", au, 0.40, 0.11, 0, None, au2)]
    O["you3"] = Boneco(M, you=True, s=1.2)
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "hoje":
        u = smooth(t / 1.6)
        x = lerp(-1.10, 0.30, u)
        O["c0"].matrix_basis = T((x, 0.0, 1.03)) @ R(lerp(0.0, 0.85, smooth((t - 1.4) / 0.9)) + 0.10 * S(t * 1.2) * (t > 2.3), 4, "Z") @ R((x - 0.30) / 1.0, 4, "Y")
        O["you"].set((-0.95, -0.75, 0.03), 0.6, armR=(1.9, 0.1) if t > 1.5 else (2.4, 0.5), armL=(0.3, 0.2) if t > 1.5 else (2.4, 0.5), look=(0.3, 0.12), mouth="o", brow=0.8, t=t, arrow=t > 1.8)
        return {"pts": {"r": (0.95, -0.7, 2.00)}}
    if w == "antes":
        a, b = t - T_OLD, t - T_CLIP
        rich = t > T_RICH
        cut = b > 0 and not rich
        Y = O["thief"].set((0, 0.96, 0.33), 0.0, armL=(1.30 + 0.03 * S(t * 7) * cut, 0.12), armR=(1.30 + 0.05 * S(t * 14) * cut, 0.72), look=(0.55 * S(t * 0.9) * (a < 2.2), -0.30 if cut else -0.10), mouth="laugh" if rich and (t * 1.8) % 1 < 0.55 else "smile", brow=-0.6, gaze=(0.6 * S(t * 2.0), 0.0) if not cut else (0, 0), t=t, arrow=False)
        O["hat"].matrix_basis = Y.M @ Y.B @ Y.H @ T((0, 0.0, 0.35))
        show(O["hat"], True)
        n = min(6, max(0, int(b / 0.80) + 1)) if b > 0 else 0
        for i, o in enumerate(O["c1"]):
            q = b - 0.80 * i
            flat = (0.98 + 0.015 * S(i * 2.1), 0.02 + 0.015 * C(i * 1.7), 0.765 + 0.078 * i)      # the finished ones lie in a stack
            if q < 0 and not rich:                               # waiting in a row on the left
                put(o, (-1.12, -0.35 + 0.10 * i, 0.72 + 0.36), (0, 0, 0.5), 1.0)
            elif q < 0.80 and not rich:                          # his left hand turns it under the shears
                k = q / 0.80
                put(o, (-0.26, 0.38, 1.10), (0, 5.6 * k, 0.0), lerp(1.0, 0.86, k))
                if k < 0.25:                                    # it comes over from the pile
                    m = smooth(k / 0.25)
                    put(o, (lerp(-1.12, -0.26, m), lerp(-0.35 + 0.10 * i, 0.38, m) - 0.25 * S(PI * m), lerp(1.08, 1.10, m) + 0.10 * S(PI * m)), (0, 5.6 * k, 0.5 * (1 - m)), lerp(1.0, 0.86, k))
            else:                                               # shaved, on the right
                m = smooth((q - 0.80) / 0.22) if not rich else 1.0
                put(o, (lerp(-0.26, flat[0], m), lerp(0.38, flat[1], m) - 0.40 * S(PI * m), lerp(1.10, flat[2], m) + 0.16 * S(PI * m)), (-PI / 2 * m, lerp(5.6 - 2 * PI, 0.0, m), 0.0), 0.86)
        op = 0.30 * abs(S(t * 13)) if cut else 0.16
        h = Y.hand(1, (0, 0, -0.34)).translation                   # the shears sit in his right hand
        d = V((0.14, 0.36, 1.17)) - h
        yaw, pitch = math.atan2(d.y, d.x), math.atan2(d.z, math.hypot(d.x, d.y))
        piv = h + d.normalized() * 0.27
        for i, o in enumerate(O["sh"]):
            put(o, piv, (0, -pitch + (op if i else -op), yaw), 0.9)
        got = 0
        for i, o in enumerate(O["heap"]):
            t0 = 0.10 + 0.066 * i
            u = min(1.0, max(0.0, (b - t0) / 0.35))
            got += u >= 1
            g = random.Random(i)
            r, an = 0.22 * math.sqrt(g.random()), g.uniform(0, 6.28)
            end = V((0.24 + r * C(an), -0.14 + 0.6 * r * S(an), 0.735 + 0.16 * (1 - r / 0.22) * (0.3 + 0.7 * min(1.0, i / 40))))
            st0 = V((0.13, 0.30, 1.14))
            put(o, st0.lerp(end, u) + V((0, -0.05, 0.10 * 4 * u * (1 - u))), (i, 2 * i, 3 * i + 4 * (1 - u)), 1.0 if u > 0 else 0.0)
        return {"pts": {"h": (0.24, -0.62, 0.56), "c": (1.0, -0.8, 1.62)}, "n": n, "a": a, "rich": rich}
    if w == "flagra":
        a, b = t - T_RIDGE, t - T_CATCH
        rl = 0.7 * t
        put(O["ok"], (-0.82, 0, 1.60), (0, 0.6 * S(t * 0.8), 0.25 * S(t)), 0.90 * pop(a + 0.45, 0.1, 0.35))
        put(O["bad"], (0.82, 0, 1.60), (0, 0.10 * S(t * 0.9), 0.20 * S(t + 1)), 0.90 * pop(b, -1.6, 0.35))
        k = smooth((b - 0.2) / 0.7)
        put(O["lens"], (lerp(2.4, 1.22, k), -0.75, lerp(0.6, 2.12, k)), None, 1.0 if b > 0.1 else 0.0)
        return {"pts": {"a": (-0.82, -0.5, 0.50), "b": (0.82, -0.5, 0.50)}, "a": a, "b": b}
    if w == "newton":
        a = t - T_NEWT
        Y = O["nw"].set((-0.25, 0.1, 0.03), 0.12, armR=(1.20, 0.62), armL=(0.3, 0.2), look=(0.40, -0.06), mouth="smile", brow=0.3, t=t, arrow=False)
        O["wig"].matrix_basis = Y.M @ Y.B @ Y.H
        show(O["wig"], True)
        h = Y.hand(1, (0, 0, -0.40)).translation
        put(O["c2"], (h.x + 0.08, h.y - 0.12, h.z + 0.34), (0, 0, 0.9 * S(t * 1.6)), 0.95)
        q = a - 2.6
        z0 = Y.top(0.62).z if hasattr(Y.top(0.62), "z") else 2.0
        f = min(1.0, max(0.0, q / 0.45))
        zz = lerp(4.2, z0 - 0.02, f * f)
        xx, an = -0.25, 0.0
        if q > 0.45:
            r = q - 0.45
            xx, zz, an = -0.25 - 1.0 * r, z0 + 1.9 * r - 4.9 * r * r, -6 * r
            if zz < 0.05:
                zz, xx, an = 0.05, min(xx, -1.05), 0.3
        put(O["ap"], (max(-1.35, xx), -0.30 if q > 0.45 else 0.02, zz), (0, an, 0), 1.0 if q > 0 else 0.0)
        return {"pts": {"n": (-0.25, -0.6, 2.55)}, "a": a}
    if w == "dedos":
        a = t - T_NOW
        Y = O["bl"].set((0.33, 0.25, 0.03), -0.05, armL=(1.20, 0.50), armR=(1.20, 0.50), look=(0.12 * S(t * 1.4), 0.05), mouth="smile", t=t, arrow=False)
        O["gls"].matrix_basis = Y.M @ Y.B @ Y.H @ T((0, -0.252, 0.19))
        show(O["gls"], True)
        for i in range(2):
            h = Y.hand(i, (0, 0, -0.40)).translation
            put(O["two"][i], (h.x + (0.04 if i else -0.04), h.y - 0.08, h.z + 0.20), (0, 0.8 * S(t * 2.4 + i), 0.75 * (1 if i else -1)), 0.95)
        O["you3"].set((-1.08, -0.75, 0.03), 0.55, armR=(1.4, 0.0) if a > 2.6 else (0.3, 0.2), armL=(0.3, 0.2), look=(0.4, 0.1) if a < 2.6 else (0.0, 0.0), mouth="o" if a < 2.6 else "smile", t=t, arrow=True)
        return {"pts": {"a": (-0.28, -0.6, 0.38), "b": (0.94, -0.6, 0.38)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "hoje":
        return ("OLHA DE LADO", None) if t < T_ZOOM else ("PRA NÃO ESCORREGAR?", None, TEAL, CREAM, 56)
    if w == "antes":
        if row["rich"]:
            return ("OURO DE GRAÇA", None, GOLD, INK)
        return ("ERA OURO DE VERDADE", None, GOLD, INK, 56) if row["n"] == 0 else (f"MOEDAS RASPADAS: {row['n']}", None, RED, CREAM, 56)
    if w == "flagra":
        return ("COM RISQUINHOS", None, TEAL, CREAM) if row["b"] < 0.9 else ("FLAGRANTE!", None, RED, CREAM)
    if w == "newton":
        return ("ANO 1696", "CASA DA MOEDA DA INGLATERRA", CREAM, INK)
    return ("DÁ PRA LER COM O DEDO", None, TEAL, CREAM, 54) if row["a"] < 2.8 else ("A SUA TEM RISQUINHO?", None, GOLD, INK, 54)


EP = dict(
    end=END, title=("POR QUE A MOEDA", "TEM RISQUINHOS?"), counter=counter, fstop=3.2,
    shots=[(0, "hoje", (0.0, 0, 1.25), 4.9, -4, 9), (T_ZOOM, "hoje", (0.10, 0, 1.25), 4.5, 6, 9), (T_ZOOM, "hoje", (0.55, 0, 1.15), 3.3, 16, 9), (T_OLD, "hoje", (0.55, 0, 1.15), 3.1, 22, 9), (T_OLD, "antes", (0.05, 0, 1.32), 4.8, -5, 10, "cut"), (T_RICH, "antes", (0.05, 0, 1.25), 4.2, 4, 14), (T_RIDGE, "antes", (-0.05, 0, 1.25), 4.0, 6, 14),
           (T_RIDGE, "flagra", (0, 0, 1.52), 6.3, -5, 5, "cut"), (T_NEWT, "flagra", (0.06, 0, 1.52), 6.0, 5, 5), (T_NEWT, "newton", (-0.05, 0, 1.55), 5.2, -5, 6, "cut"), (T_NOW, "newton", (-0.05, 0, 1.55), 4.8, 4, 6),
           (T_NOW, "dedos", (-0.08, 0, 1.30), 5.4, -4, 7, "cut"), (T_CARD - 0.1, "dedos", (-0.08, 0, 1.28), 5.2, 4, 7), (T_CARD + 1.2, "dedos", (-0.05, 0, 0.85), 7.8, 4, 7)],
    caps=[(0.0, "PRA QUE SERVEM ESSES RISQUINHOS?"), (T_ZOOM, "ENFEITE? ADERÊNCIA?"), (T_OLD, "A CULPA É DOS ESPERTINHOS", GOLD, INK), (T_CLIP, "ELES RASPAVAM A BORDA DA MOEDA"), (T_CLIP + 2.6, "E GASTAVAM COMO SE FOSSE INTEIRA", RED, CREAM), (T_RICH, "O PÓ DE OURO FICAVA COM ELES"), (T_RIDGE, "AÍ VIERAM OS RISQUINHOS"), (T_CATCH, "RASPOU? A BORDA ENTREGA!", RED, CREAM), (T_CATCH + 2.4, "MOEDA LISA ALI? NINGUÉM ACEITA"), (T_NEWT, "QUEM CUIDAVA DISSO NA INGLATERRA?"), (T_NEWT + 2.4, "ISAAC NEWTON, O DA MAÇÃ!", GOLD, INK), (T_NOW, "HOJE ELES AJUDAM QUEM NÃO VÊ"), (T_NOW + 2.8, "PEGA UMA MOEDA E CONFERE", GOLD, INK)],
    tags=[(1.9, T_OLD, "r", "ISSO AQUI", GOLD, INK, 0, 36), (T_CLIP + 1.2, T_RIDGE, "h", "PÓ DE OURO", GOLD, INK, 0, 32), (T_RIDGE + 0.5, T_NEWT, "a", "INTEIRA", TEAL, CREAM, 0, 34), (T_CATCH + 1.0, T_NEWT, "b", "RASPADA", RED, CREAM, 0, 34), (T_NOW + 0.8, T_CARD, "a", "COM", CREAM, INK, 0, 32), (T_NOW + 1.1, T_CARD, "b", "SEM", CREAM, INK, 0, 32)],
    card=(T_CARD, [(RED, "CONTRA ESPERTINHOS", "eles raspavam o ouro da borda"), (GOLD, "A BORDA ENTREGA", "sem risquinho, a moeda foi raspada"), (TEAL, "HOJE AJUDA QUEM NÃO VÊ", "o dedo reconhece a moeda")], "PRÓXIMO: POR QUE A MÚSICA GRUDA NA CABEÇA?"),
    cues=[(0.1, "zip-up.wav", 0.25), (1.55, "clonk_big.wav", 0.4), (T_ZOOM, "ding.wav", 0.35), (T_OLD, "puff.wav", 0.25), *[(T_CLIP + 0.05 + 0.4 * i, "squeak.wav", 0.22) for i in range(12)], *[(T_CLIP + 0.75 + 0.8 * i, "clink.wav", 0.35) for i in range(6)], (T_RICH, "sparkle.wav", 0.4), (T_RIDGE, "boing.wav", 0.3), (T_CATCH - 1.6, "boing.wav", 0.3), (T_CATCH + 0.9, "ding.wav", 0.5), (T_NEWT, "puff.wav", 0.25), (T_NEWT + 3.05, "clonk.wav", 0.5), (T_NEWT + 3.1, "squeak.wav", 0.4), (T_NOW, "zip-up.wav", 0.25), (T_NOW + 2.8, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

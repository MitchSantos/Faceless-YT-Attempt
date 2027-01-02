"""CuboLab EP126: "Por que você arrepia?" (a muscle for every hair). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_MUS, T_PULL, T_FUR, T_WARM, T_NOW, T_SONG, T_ASK, T_CARD = 3.8, 7.4, 10.4, 14.6, 18.0, 22.6, 27.0, 32.2, 36.8


def note(M, k):
    m = mat("nt%d" % (k % 3), ((0.94, 0.34, 0.26), (0.98, 0.76, 0.24), (0.24, 0.62, 0.62))[k % 3], 0.4)
    q = [blob("n0", (0, 0, 0), (0.095, 0.05, 0.070), m, 18), box("n1", (0.080, 0, 0.19), (0.030, 0.035, 0.38), m, 0.008)]
    if k % 2:
        q += [blob("n2", (0.30, 0, 0.0), (0.095, 0.05, 0.070), m, 18), box("n3", (0.380, 0, 0.19), (0.030, 0.035, 0.38), m, 0.008), box("n4", (0.23, 0, 0.375), (0.345, 0.046, 0.075), m, 0.008)]
    else:
        q.append(tube("n5", bez([(0.09, 0, 0.37), (0.19, 0, 0.30), (0.17, 0, 0.18)], 8), 0.024, m))
    return merge("note", q)


def build(st):
    M = st.M
    O = {}
    sk = M["skin"][1]
    dk = mat("hairm", (0.24, 0.15, 0.10), 0.7)
    # ---- your arm, very near
    st.set("braco", 5.8, 4.6, (0.60, 0.72, 0.76), (0.30, 0.42, 0.56))
    lathe("arm", [(0.0, -2.6), (0.60, -2.6), (0.62, -0.4), (0.55, 1.0), (0.50, 2.6), (0.0, 2.6)], sk, seg=64).rotation_euler = (0, PI / 2, 0)
    O["h"], O["hp"] = [], []
    base = tube("hr", bez([(0, 0, 0), (0, -0.01, 0.17), (0.0, -0.05, 0.34)], 7), 0.0135, dk, taper=[1.2, 1.15, 1.05, 0.95, 0.8, 0.6, 0.4, 0.15])
    bump = blob("gb", (0, 0, 0), (0.060, 0.060, 0.034), sk, 14)
    rr = random.Random(9)
    for i in range(96):
        x, th = -1.62 + 3.3 * ((i * 0.618) % 1), lerp(-1.35, 0.95, (i + 0.5) / 96)
        O["hp"].append((x + rr.uniform(-0.05, 0.05), th, rr.uniform(0.8, 1.15)))
        O["h"].append((copy(base), copy(bump)))
    base.location = bump.location = (0, 0, -60)
    O["sl"] = lathe("slv", [(0.70, 0.0), (0.76, 0.05), (0.78, 1.6), (0.70, 1.6)], M["accent"], seg=48)
    O["fl"] = [ball("fk", (0, 0, 0), 0.030, M["white"], 8) for _ in range(26)]
    # ---- one hair, cut open
    st.set("corte", 5.8, 4.6, (0.80, 0.68, 0.54), (0.30, 0.44, 0.50))
    box("k0", (0, 0.42, 0.62), (3.3, 0.5, 1.15), mat("derm", (0.95, 0.72, 0.62), 0.7), 0.05)
    box("k1", (0, 0.40, 1.27), (3.3, 0.56, 0.17), sk, 0.05)
    box("k2", (0, 0.42, 0.16), (3.32, 0.54, 0.26), mat("fat", (0.98, 0.84, 0.52), 0.7), 0.06)
    for i in range(9):
        ball("ft", (-1.40 + 0.35 * i, 0.16, 0.17 + 0.03 * (i % 2)), 0.10, mat("fat2", (1.0, 0.90, 0.62), 0.6), 16)
    O["mound"] = blob("md", (0, 0.34, 1.34), (0.46, 0.30, 0.24), sk, 32)
    O["piv"] = empty("pv", (0.10, 0.08, 0.36))
    for o in (blob("fo", (0, 0, 0.02), (0.15, 0.11, 0.17), mat("foll", (0.72, 0.36, 0.34), 0.7), 24), tube("sh", [(0, 0, 0.0), (0, 0, 0.5), (0, -0.01, 1.2), (0, -0.02, 2.0)], 0.052, dk, taper=[1.2, 1.1, 0.95, 0.35]), tube("fs", [(0, 0.03, 0.1), (0, 0.03, 0.86)], 0.095, mat("foll2", (0.86, 0.52, 0.46), 0.7))):
        o.parent = O["piv"]
    O["mus"] = tube("ms", [(0, 0, 0.1 * k) for k in range(9)], 0.072, mat("musc", (0.88, 0.22, 0.22), 0.45), taper=[0.5, 0.8, 1.0, 1.15, 1.2, 1.15, 1.0, 0.8, 0.5])
    # ---- when we still had fur
    st.set("pelo", 5.8, 4.6, (0.90, 0.92, 0.94), (0.34, 0.46, 0.62))
    O["me"] = Boneco(M, shirt=mat("furb", (0.44, 0.29, 0.18), 0.95), skin=mat("furb", (0.44, 0.29, 0.18), 0.95), hair=3, pants=mat("furb", (0.44, 0.29, 0.18), 0.95), s=1.75)
    face = lathe("fc", [(0.0, 0.0), (0.150, 0.0), (0.164, 0.003), (0.172, 0.010), (0.172, 0.030)], M["skin"][2], seg=56)          # a flat disc, so eyes and mouth stay in front of it
    face.location, face.rotation_euler = (0, -0.2075, 0.165), (-PI / 2, 0, 0)
    face.parent = O["me"].head
    fm = [mat("fur%d" % i, c, 0.95) for i, c in enumerate(((0.50, 0.33, 0.20), (0.38, 0.25, 0.16)))]
    tf = [tube("tf", [(0, 0, 0.0), (0, 0, 0.05), (0, 0, 0.10)], 0.017, m, taper=[1, 0.8, 0.15]) for m in fm]
    O["tuft"] = []
    for i in range(170):
        r3 = random.Random(i)
        if i < 90:                                                # round the body
            z = 0.02 + 0.34 * r3.random()
            s = r3.randrange(4)
            x3 = r3.uniform(-0.17, 0.17)
            p, d = [((-0.18, r3.uniform(-0.1, 0.1), z), (-1, 0, 0)), ((0.18, r3.uniform(-0.1, 0.1), z), (1, 0, 0)), ((x3, -0.11, z), (5 * x3, -0.55, 4 * (z - 0.17))), ((x3, -0.11, z), (5 * x3, -0.55, 4 * (z - 0.17)))][s]
            par = O["me"].body
        else:                                                     # round the head
            a = r3.uniform(0, PI)
            x, z = 0.215 * math.cos(a), 0.20 + 0.185 * math.sin(a)
            p, d, par = (x, r3.uniform(-0.18, 0.12), z), (math.cos(a), -0.15, math.sin(a)), O["me"].head
        o = copy(tf[i % 2])
        o.parent = par
        O["tuft"].append((o, V(p), V(d).normalized(), r3.uniform(0.8, 1.3)))
    for o in tf:
        o.location = (0, 0, -60)
    O["warm"] = blob("wa", (0, 0, 0), (0.80, 0.55, 1.10), glass("warm", (1.0, 0.56, 0.22), 0.26), 40)
    O["sn"] = [ball("sn", (0, 0, 0), 0.030, M["white"], 8) for _ in range(46)]
    # ---- a song
    st.set("musica", 5.8, 4.6, (0.86, 0.62, 0.52), (0.42, 0.26, 0.44))
    O["you"] = Boneco(M, you=True, s=1.65)
    for arm in O["you"].arm:                                          # a T-shirt: bare arms, so the hairs stand on skin
        sl = next(c for c in arm.children if "sleeve" in c.name)
        shirt = sl.material_slots[0].material
        sl.material_slots[0].material = next(c for c in arm.children if "hand" in c.name).material_slots[0].material
        q = box("tee", (0, 0, -0.045), (0.116, 0.156, 0.125), shirt, 0.03)
        q.parent = arm
    hp = mat("hpm", (0.16, 0.16, 0.20), 0.4)
    O["phones"] = join("phn", [tube("p0", [(0.258 * math.copysign(abs(math.cos(a)) ** 0.35, math.cos(a)), 0, 0.20 + 0.268 * math.sin(a) ** 0.35 if math.sin(a) > 1e-6 else 0.20) for a in [PI * k / 40 for k in range(41)]], 0.022, hp), *[cyl("p1", (s * 0.250, 0, 0.18), 0.095, 0.075, hp, rot=(0, PI / 2, 0)) for s in (-1, 1)], *[cyl("p2", (s * 0.292, 0, 0.18), 0.060, 0.012, M["accent"], rot=(0, PI / 2, 0)) for s in (-1, 1)]])
    O["phones"].parent = O["you"].head
    O["nt"] = [note(M, k) for k in range(6)]
    th = tube("th", [(0, 0, 0.0), (0, 0, 0.022), (0, 0, 0.045)], 0.0050, dk, taper=[1, 0.8, 0.2])
    O["ah"] = []
    for i in range(44):
        o = copy(th)
        o.parent = O["you"].arm[i % 2]
        O["ah"].append((o, V((random.Random(i).uniform(-0.045, 0.045), -0.065, -0.125 - 0.18 * ((i * 0.618) % 1)))))
    th.location = (0, 0, -60)
    return O


def turn_to(d):
    return V((0, 0, 1)).rotation_difference(V(d).normalized()).to_matrix().to_4x4()


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "braco":
        now = t > T_NOW - 0.05
        k = smooth((t - 0.9) / 0.9) if not now else 0.5 + 0.5 * S((t - T_NOW) * 1.7 - 1.2)
        jit = 0.010 * S(t * 38) * k
        bpy.data.objects["arm"].location = (0, 0, 1.35 + jit)
        for (o, b), (x, th, s) in zip(O["h"], O["hp"]):
            r = 0.590 - 0.024 * x
            n = V((0, S(th) * 1.0, C(th)))                       # th 0 = on top, negative = towards us
            p = V((x, r * n.y, 1.35 + jit + r * n.z))
            lie = V((0.93, 0.0, 0.0)) + n * 0.30
            wv = smooth((k * 1.6 - 0.6 * (x + 1.6) / 3.3))
            d = lie.lerp(n * 1.0 + V((0.06, 0, 0)), wv)
            o.matrix_basis = T(p - n * 0.01) @ turn_to(d) @ cena.Matrix.Scale(s * (0.72 if now else 1.0), 4)
            b.matrix_basis = T(p - n * 0.006) @ turn_to(n) @ cena.Matrix.Diagonal((1, 1, 0.05 + 1.25 * wv, 1))
        O["sl"].matrix_basis = T((-1.30, 0, 1.35 + jit)) @ R(-PI / 2, 4, "Y")
        for i, o in enumerate(O["fl"]):
            u = (t * 0.28 + i / 26) % 1
            put(o, (-1.6 + 3.2 * ((i * 0.618) % 1) + 0.5 * u, -0.9 + 0.3 * ((i * 0.37) % 1), 3.3 - 3.2 * u), None, 0.0 if now else 1.0)
        return {"pts": {"a": (0.35, -0.6, 2.12)}, "g": t - T_GUESS, "n": t - T_NOW}
    if w == "corte":
        b = t - T_PULL
        k = smooth(b / 0.7) * (0.92 + 0.08 * C(max(0.0, b - 0.7) * 3)) if b > 0 else 0.0
        an = lerp(-0.62, -0.02, k)                                # lying over to the left, then upright
        O["piv"].matrix_basis = T((0.10, 0.08, 0.36)) @ R(an, 4, "Y")
        put(O["mound"], (0.10, 0.34, 1.33 + 0.02 * k), None, (1, 1, 0.12 + 1.0 * k))
        a0 = O["piv"].matrix_basis @ V((0.09, 0.0, 0.18))
        a1 = V((1.18, 0.10, 1.18))
        th = 1.0 + 0.75 * k
        n = [a0.lerp(a1, j / 8) + V((0, -0.02, -0.07 * S(PI * j / 8) * (1 - k))) for j in range(9)]
        retube(O["mus"], [tuple(p) for p in n], [q * th for q in (0.5, 0.8, 1.0, 1.15, 1.2, 1.15, 1.0, 0.8, 0.5)])
        top = O["piv"].matrix_basis @ V((0, -0.1, 1.95))
        return {"pts": {"m": (0.78, -0.2, 0.62), "h": tuple(top)}, "b": b}
    if w == "pelo":
        a, b = t - T_FUR, t - T_WARM
        k = smooth((a - 1.4) / 0.6)
        B = O["me"].set((0, 0.10, 0.03), 0.10 * S(t * 0.9), armL=(0.55 - 0.45 * k, 0.05 + 0.10 * k), armR=(0.55 - 0.45 * k, 0.05 + 0.10 * k), look=(0.15 * S(t * 1.1), 0.0), mouth="sad" if b < 0.8 else "smile", brow=-0.8 if b < 0.8 else 0.3, t=t, squash=1 + 0.012 * S(t * 40) * (1 - smooth(b / 1.0)))
        for o, p, d, s in O["tuft"]:
            q = (d * lerp(0.35, 1.0, k) + V((0, 0, -1)) * lerp(1.0, 0.05, k))
            o.matrix_basis = T(p) @ turn_to(q) @ cena.Matrix.Scale(max(1e-4, s * (lerp(0.9, 1.25, k) if d.z < 0.5 else 1.25 * smooth((k - 0.45) / 0.45))), 4)      # on top of the head they grow out
        put(O["warm"], (0, 0.05, 1.05), None, (1 + 0.02 * S(t * 3)) * pop(b, 0.2, 0.7))
        for i, o in enumerate(O["sn"]):
            u = (t * 0.30 + i / 46) % 1
            x = -1.7 + 3.4 * ((i * 0.618) % 1) + 0.9 * u
            put(o, (x, -1.0 + 1.9 * ((i * 0.37) % 1), 3.6 - 3.6 * u), None, 1.0)
        return {"pts": {"w": (0.92, -0.5, 1.45)}, "a": a, "b": b}
    if w == "musica":
        a, y = t - T_SONG, t - T_ASK
        beat = abs(S(t * PI * 1.1))
        k = smooth((a - 1.6) / 0.6)
        O["you"].set((0, 0.0, 0.03), 0.05 * S(t * 1.7), armL=(1.25, 0.10), armR=(1.25, 0.10) if y < 0 else (2.6, 0.2 + 0.15 * S(t * 8)), look=(0.10 * S(t * 1.7), -0.25 * k if y < 0 else 0.05), tilt=0.10 * S(t * PI * 0.55), mouth="o" if 1.6 < a < 3.6 else "smile", eyes=1.0 if a > 1.5 else 0.12, brow=0.7 * k, hop=0.02 * beat, t=t, arrow=y > 0)
        for i, (o, p) in enumerate(O["ah"]):
            o.matrix_basis = T(p) @ turn_to(V((0, -1, 0)) * lerp(0.25, 1.0, k) + V((0, 0, -1)) * lerp(1.0, 0.05, k)) @ cena.Matrix.Scale(lerp(0.7, 1.2, k), 4)
        for i, o in enumerate(O["nt"]):
            u = (t * 0.26 + i / 6) % 1
            sd = -1 if i % 2 else 1
            put(o, (sd * (0.86 + 0.28 * u) + 0.06 * S(5 * u + i) - 0.06, -0.3, 1.15 + 2.0 * u), (0, 0.25 * S(t * 3 + i), 0), 0.86 * min(1.0, 6 * u, 5 * (1 - u)))
        return {"pts": {"a": (0.0, -0.9, 0.42)}, "a": a, "y": y}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "braco":
        if row["n"] > -0.06:
            return ("SOBROU SÓ O SUSTO", "O MÚSCULO CONTINUA AÍ", TEAL, CREAM, 56)
        return ("OLHA ISSO…", None, CREAM, INK) if row["g"] < 0 else (["FRIO?", "MEDO?"][min(1, int(row["g"] / 1.8))], None, CREAM, INK)
    if w == "corte":
        return ("1 PELO, 1 MÚSCULO", None, CREAM, INK, 56) if row["b"] < 0 else ("PUXOU!", None, RED, CREAM)
    if w == "pelo":
        return ("QUANDO A GENTE ERA PELUDO", None, CREAM, INK, 46) if row["b"] < 0 else ("CASACO DE AR QUENTE", None, GOLD, INK, 52)
    return ("O MESMO ALARME", None, RED, CREAM, 58) if row["y"] < 0 else ("QUAL MÚSICA TE ARREPIA?", None, GOLD, INK, 50)


EP = dict(
    end=END, title=("POR QUE", "VOCÊ ARREPIA?"), counter=counter, fstop=3.2,
    shots=[(0, "braco", (0.10, 0, 1.45), 4.2, -5, 16), (T_MUS, "braco", (0.20, 0, 1.45), 3.6, 5, 15), (T_MUS, "corte", (0.05, 0, 1.40), 4.9, -4, 6, "cut"), (T_FUR, "corte", (0.05, 0, 1.38), 4.5, 4, 6),
           (T_FUR, "pelo", (0, 0, 1.30), 4.9, -5, 7, "cut"), (T_NOW, "pelo", (0, 0, 1.28), 4.5, 5, 7), (T_NOW, "braco", (0.15, 0, 1.45), 4.0, -4, 15, "cut"), (T_SONG, "braco", (0.15, 0, 1.45), 3.6, 4, 15), (T_SONG, "musica", (0, 0, 1.38), 4.9, -4, 7, "cut"), (T_CARD - 0.1, "musica", (0, 0, 1.35), 4.6, 4, 7), (T_CARD + 1.2, "musica", (0, 0, 0.85), 7.6, 4, 7)],
    caps=[(0.0, "SEUS PELOS FICAM EM PÉ SOZINHOS"), (2.2, "QUEM MANDOU?", GOLD, INK), (T_MUS, "CADA PELO TEM UM MÚSCULO SÓ DELE"), (T_PULL, "QUANDO ELE PUXA"), (T_PULL + 1.6, "O PELO LEVANTA E NASCE A BOLINHA", RED, CREAM), (T_FUR, "NOSSOS ANCESTRAIS TINHAM MUITO PELO"), (T_FUR + 2.0, "NO FRIO, ELE FICAVA EM PÉ"), (T_WARM, "E PRENDIA AR QUENTE NO CORPO", GOLD, INK), (T_NOW, "O PELO QUASE SUMIU"), (T_NOW + 2.0, "O MÚSCULO AINDA TENTA", RED, CREAM), (T_SONG, "E COM MÚSICA?"), (T_SONG + 1.6, "EMOÇÃO FORTE LIGA O MESMO ALARME", GOLD, INK), (T_ASK, "FRIO, SUSTO, EMOÇÃO…"), (T_ASK + 2.0, "ESCREVE A SUA AQUI EMBAIXO")],
    tags=[(1.6, T_MUS, "a", "ARREPIO", RED, CREAM, 0, 36), (T_MUS + 0.6, T_FUR, "m", "MÚSCULO", RED, CREAM, 0, 34), (T_WARM + 0.6, T_NOW, "w", "AR QUENTE", GOLD, INK, 0, 34)],
    card=(T_CARD, [(RED, "CADA PELO TEM UM MÚSCULO", "ele puxa e o pelo levanta"), (GOLD, "ERA O NOSSO CASACO", "pelo em pé prende ar quente"), (TEAL, "EMOÇÃO TAMBÉM LIGA", "é o mesmo alarme do corpo")], "PRÓXIMO: PRA QUE SERVE A ESCOVA DA ESCADA ROLANTE?"),
    cues=[(0.1, "wind_mighty.wav", 0.12), (0.9, "zip-up.wav", 0.4), (2.2, "ding.wav", 0.35), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.8, "clonk.wav", 0.25), (T_MUS, "clink.wav", 0.35), (T_PULL, "squeak.wav", 0.4), (T_PULL + 0.5, "boing.wav", 0.4), (T_FUR, "wind_mighty.wav", 0.14), (T_FUR + 1.4, "zip-up.wav", 0.4), (T_WARM + 0.2, "power-up.wav", 0.35), (T_NOW, "zip-up.wav", 0.3), (T_NOW + 2.0, "squeak.wav", 0.35), (T_SONG, "sparkle.wav", 0.4), (T_SONG + 1.6, "zip-up.wav", 0.4), (T_ASK, "boing.wav", 0.35), (T_ASK + 2.0, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

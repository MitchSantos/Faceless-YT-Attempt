"""CuboLab EP147: "Como o zíper consegue fechar?" (a wedge on the way back). Facts and sources: docs/explainer/SLATE7.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_GUESS, T_TOOTH, T_SLIDE, T_OPEN, T_BOOT, T_ASK, T_CARD = 4.2, 7.8, 13.4, 20.4, 26.6, 32.4, 36.8
N, DZ = 26, 0.118                                                # teeth on each side, distance along the zip


def gap(z, zs):
    """How far a tooth at height z is pushed out of the middle when the slider stands at zs."""
    u = max(0.0, (z - zs + 0.10) / 1.9)
    return 0.62 * u ** 1.35


def tooth(name, s, m, k=1.0):
    """One tooth that reaches from the tape (side s) to the middle, with a bump on top and a hollow below."""
    P = [(s * 0.20, -0.036), (s * 0.20, 0.036), (-s * 0.005, 0.036), (-s * 0.055, 0.018), (-s * 0.055, -0.018), (-s * 0.005, -0.036)]
    o = prism(name, [(x * k, z * k) for x, z in (P if s < 0 else P[::-1])], 0.10 * k, m, (0, 0, 0), 0.010 * k)
    b = ball("bmp", (-s * 0.028 * k, 0, 0.034 * k), 0.020 * k, m, 14)
    return join(name, [o, b])


def zipper(M, tape, brass, n=N):
    """Two bands with teeth; returns what zip_pose needs."""
    L = []
    for s in (-1, 1):
        for i in range(n):
            L.append((s, i, tooth("tt", s, brass)))
    B = []
    for s in (-1, 1):
        o = mesh("tape", [(0, 0, 0)] * (4 * 41), [(4 * k + a, 4 * k + (a + 1) % 4, 4 * k + 4 + (a + 1) % 4, 4 * k + 4 + a) for k in range(40) for a in range(4)], tape, False)
        B.append((s, o))
    sl = mat("slid", (0.98, 0.72, 0.20), 0.35)
    P = [(-0.17, -0.20), (0.17, -0.20), (0.25, 0.02), (0.29, 0.22), (0.10, 0.25), (0.0, 0.14), (-0.10, 0.25), (-0.29, 0.22), (-0.25, 0.02)]
    top = prism("sl0", P, 0.05, sl, (0, -0.095, 0), 0.015)
    bot = prism("sl1", P, 0.05, sl, (0, 0.095, 0), 0.015)
    wed = prism("sl2", [(0, -0.02), (0.075, 0.22), (-0.075, 0.22)], 0.17, mat("wedge", (0.90, 0.26, 0.18), 0.4), (0, 0, 0), 0.010)
    brg = join("brg", [tube("sl3", [(0, -0.10, 0.14), (0, -0.18, 0.12), (0, -0.19, 0.02), (0, -0.11, -0.08)], 0.026, sl), box("sl4", (0, -0.215, -0.25), (0.15, 0.035, 0.50), sl, 0.03), cyl("sl5", (0, -0.236, -0.42), 0.035, 0.02, mat("dkz", (0.20, 0.16, 0.12), 0.6), 20, (PI / 2, 0, 0))])
    r = join("slider", [top, bot, wed, brg])
    return dict(t=L, b=B, sl=r, top=[top, brg], wed=wed)


def zip_pose(Z, zs, base=0.0, dx=0.0, y=0.0, wide=0.46, lid=True):
    for s, i, o in Z["t"]:
        z = i * DZ + (0.5 * DZ if s > 0 else 0.0)
        g = gap(z, zs)
        dg = (gap(z + 0.02, zs) - g) / 0.02
        o.location = (dx + s * (g + 0.012), y, base + z)
        o.rotation_euler = (0, s * math.atan(dg) * 0.95, 0)
    H = N * DZ
    for s, o in Z["b"]:
        for k in range(41):
            z = -0.05 + (H + 0.10) * k / 40
            x = s * (gap(z, zs) + 0.13)
            x2 = x + s * wide
            for j, p in enumerate(((x, y - 0.018), (x2, y - 0.018), (x2, y + 0.018), (x, y + 0.018))):
                o.data.vertices[4 * k + j].co = (dx + p[0], p[1], base + z)
        o.data.update()
    Z["sl"].location = (dx, y, base + zs)
    show(Z["top"], lid)


def build(st):
    M = st.M
    O = {}
    br = mat("brassz", (0.86, 0.62, 0.24), 0.35)
    # ---- a jacket
    st.set("casaco", 5.8, 4.6, (0.80, 0.68, 0.52), (0.52, 0.72, 0.82))
    O["you"] = Boneco(M, you=True, s=2.25)
    b = O["you"].body
    for q in [box("zt", (0, -0.113, 0.18), (0.075, 0.012, 0.37), mat("tpz", (0.14, 0.30, 0.34), 0.8), 0.003)] + [box("zz", (0.010 * (1 if k % 2 else -1), -0.122, 0.015 + 0.0148 * k), (0.030, 0.010, 0.009), br, 0.002) for k in range(23)]:
        q.parent = b
    O["zs"] = join("zs", [box("z0", (0, 0, 0), (0.052, 0.018, 0.042), mat("slid", (0.98, 0.72, 0.20), 0.35), 0.006), box("z1", (0, -0.012, -0.040), (0.022, 0.010, 0.062), mat("slid", (0.98, 0.72, 0.20), 0.35), 0.005)])
    O["zs"].parent = b
    O["snow"] = [ball("sn", (0, 0, 0), 0.035, M["white"], 10) for _ in range(26)]
    # ---- the big zip
    st.set("ziper", 5.8, 4.6, (0.80, 0.68, 0.52), (0.94, 0.72, 0.48))
    O["Z"] = zipper(M, mat("tape", (0.12, 0.44, 0.52), 0.85), br)
    # ---- a few teeth, very large
    st.set("dente", 5.8, 4.6, (0.80, 0.68, 0.52), (0.30, 0.44, 0.52))
    O["big"] = [(s, i, tooth("bt", s, mat(("brassz", "brass2")[s > 0], ((0.86, 0.62, 0.24), (0.72, 0.76, 0.80))[s > 0], 0.35), 5.4)) for s in (-1, 1) for i in range(3)]
    # ---- the rubber boot
    st.set("bota", 5.8, 4.6, (0.60, 0.64, 0.68), (0.36, 0.50, 0.66))
    rb = mat("rub", (0.22, 0.24, 0.28), 0.45)
    lathe("b0", [(0.0, 0.40), (0.42, 0.40), (0.44, 0.9), (0.47, 1.5), (0.50, 2.06), (0.455, 2.07), (0.42, 1.5), (0.0, 1.4)], rb, (0.18, 0, 0), 48)
    blob("b1", (-0.12, 0, 0.36), (0.74, 0.40, 0.33), rb, 36)
    box("b2", (-0.08, 0, 0.085), (1.42, 0.76, 0.12), mat("sole", (0.92, 0.86, 0.74), 0.7), 0.05)
    O["bz"] = [box("bz", (0.18 + 0.012 * (1 if k % 2 else -1), -0.465 - 0.030 * (k / 27), 0.72 + 0.050 * k), (0.10, 0.03, 0.028), br, 0.006) for k in range(27)]
    O["bs"] = join("bs", [box("c0", (0, 0, 0), (0.18, 0.06, 0.15), mat("slid", (0.98, 0.72, 0.20), 0.35), 0.02), box("c1", (0, -0.04, -0.16), (0.075, 0.03, 0.26), mat("slid", (0.98, 0.72, 0.20), 0.35), 0.015)])
    O["pd"] = [blob("pd", (x, y, 0.035), (r, r * 0.6, 0.012), mat("pudm", (0.50, 0.68, 0.80), 0.2), 28) for x, y, r in ((0.9, -0.9, 0.5), (-1.3, -0.7, 0.36))]
    return O


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "casaco":
        y = t - T_ASK
        u = 0.5 - 0.5 * C(t * 2.6) if y < 0 else 0.55 + 0.03 * S(t * 26) * (1 if y < 2.2 else 0) + 0.45 * smooth((y - 2.4) / 0.4)
        O["zs"].location = (0, -0.134, 0.055 + 0.275 * u)
        O["you"].set((0, 0.0, 0.03), 0.0, armR=(0.9 + 0.35 * u, -0.35), armL=(0.25, 0.10), look=(0.05, -0.18), mouth="flat" if y > 0 and y < 2.4 else "smile", brow=-0.8 if 0 < y < 2.4 else 0.3, t=t, arrow=False)
        for i, o in enumerate(O["snow"]):
            r = random.Random(i)
            put(o, (r.uniform(-1.6, 1.6) + 0.1 * S(t + i), r.uniform(0.6, 1.6), 3.6 * (1 - (r.random() + 0.22 * t) % 1)), None, 1.0)
        return {"pts": {}, "g": t - T_GUESS, "y": y}
    if w == "ziper":
        a, b = t - T_SLIDE, t - T_OPEN
        lid = True
        if a < 0:
            zs = lerp(0.35, 2.35, 0.5 - 0.5 * C((t - T_GUESS) * 1.7))
        elif b < 0:                                             # closing: the lid comes off, the teeth are set one by one
            zs = lerp(0.45, 2.25, smooth((a - 0.6) / 6.0))
            lid = a < 1.5
        else:                                                   # and back: the wedge
            zs = lerp(2.35, 0.50, smooth((b - 0.8) / 4.6))
            lid = False
        zip_pose(O["Z"], zs, 0.06, 0.0, 0.0, 0.42, lid)
        return {"pts": {"s": (0.62, -0.3, 0.06 + zs - 0.10), "w": (0.62, -0.3, 0.06 + zs - 0.12), "d": (0.60, -0.3, 0.30)}, "a": a, "b": b, "zs": zs}
    if w == "dente":
        a = t - T_TOOTH
        k = smooth((a - 2.6) / 1.4)
        for s, i, o in O["big"]:
            z = 0.62 + 0.64 * i + (0.32 if s > 0 else 0.0)
            put(o, (s * lerp(0.62, 0.12, k), 0, z), (0, s * lerp(0.34, 0.0, k), 0), pop(a, 0.10 * i + (0.35 if s > 0 else 0.0), 0.3))
        return {"pts": {"b": (-0.52, -0.6, 2.30), "h": (0.52, -0.6, 0.60)}, "a": a, "k": k}
    if w == "bota":
        a = t - T_BOOT
        u = 0.5 - 0.5 * C(max(0.0, a - 0.4) * 3.4)
        kk = 26 * u
        O["bs"].location = (0.18, -0.50 - 0.030 * u, 0.72 + 0.050 * kk)
        for k, o in enumerate(O["bz"]):
            o.scale = (1.0 if k <= kk + 0.5 else 1.9, 1, 1)
        return {"pts": {"z": (0.18, -0.8, 2.36)}, "a": a}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "casaco":
        return ("TRAVOU NO PANO…", None, RED, CREAM, 60) if 0 < row["y"] < 2.4 else ("ZIIIP!", None, GOLD, INK)
    if w == "ziper":
        if row["a"] < 0:
            return (["É COLA?", "É ÍMÃ?"][min(1, int(max(0.0, t - T_GUESS) / 1.8))], None, CREAM, INK)
        if row["b"] < 0:
            n = int(max(0.0, (row["zs"] + 0.1) / DZ) * 2)
            return (f"{n} DENTES PRESOS", None, TEAL, CREAM, 60)
        return ("A CUNHA SEPARA", None, RED, CREAM, 62)
    if w == "dente":
        return ("CALOMBO + BURACO", None, GOLD, INK, 58) if row["k"] < 0.9 else ("ENCAIXOU!", None, TEAL, CREAM)
    return ("“ZIPPER”", "O NOME É O BARULHO", GOLD, INK)


EP = dict(
    end=END, title=("COMO O ZÍPER", "CONSEGUE FECHAR?"), counter=counter, fstop=3.6,
    shots=[(0, "casaco", (0, 0, 1.40), 4.3, -4, 4), (T_GUESS, "casaco", (0, 0, 1.40), 4.0, 3, 4), (T_GUESS, "ziper", (0, 0, 1.50), 4.6, -5, 4, "cut"), (T_TOOTH, "ziper", (0, 0, 1.50), 4.3, 3, 4), (T_TOOTH, "dente", (0, 0, 1.42), 4.3, -4, 5, "cut"), (T_SLIDE, "dente", (0, 0, 1.42), 3.9, 3, 5), (T_SLIDE, "ziper", (0, 0, 0.92), 3.0, -4, 3, "cut"), (T_SLIDE + 3.4, "ziper", (0, 0, 1.42), 2.6, 2, 3), (T_OPEN, "ziper", (0, 0, 2.15), 2.9, 4, 3),
           (T_OPEN, "ziper", (0, 0, 2.15), 2.9, -4, 3, "cut"), (T_OPEN + 3.0, "ziper", (0, 0, 1.45), 2.7, 0, 3), (T_BOOT, "ziper", (0, 0, 0.95), 3.2, 4, 3), (T_BOOT, "bota", (0.0, 0, 1.12), 4.2, -6, 7, "cut"), (T_ASK, "bota", (0.0, 0, 1.15), 3.9, 4, 7), (T_ASK, "casaco", (0, 0, 1.42), 4.2, 4, 4, "cut"), (T_CARD - 0.1, "casaco", (0, 0, 1.42), 4.2, -3, 4), (T_CARD + 1.2, "casaco", (0, 0, 0.95), 7.2, -3, 6)],
    caps=[(0.0, "ZIIIP. FECHOU"), (1.8, "MAS O QUE SEGURA ISSO?", GOLD, INK), (T_GUESS, "SEM COLA, SEM ÍMÃ, SEM NÓ"), (T_TOOTH, "CADA DENTE TEM UM CALOMBO"), (T_TOOTH + 1.6, "E EMBAIXO, UM BURACO", GOLD, INK), (T_TOOTH + 3.0, "UM SENTA NO OUTRO. FIM", TEAL, CREAM), (T_SLIDE, "ABRINDO O CARRINHO…"), (T_SLIDE + 1.6, "DENTRO TEM UM CAMINHO EM Y", GOLD, INK), (T_SLIDE + 3.6, "ELE DEITA CADA DENTE NO LUGAR"), (T_SLIDE + 5.2, "UM DE CÁ, UM DE LÁ, UM DE CÁ…", TEAL, CREAM), (T_OPEN, "E PRA ABRIR?"), (T_OPEN + 1.3, "NO MEIO TEM UMA CUNHA", RED, CREAM), (T_OPEN + 3.2, "NA VOLTA, ELA EMPURRA PROS LADOS", GOLD, INK), (T_OPEN + 4.9, "UM CARRINHO, DOIS TRABALHOS"), (T_BOOT, "O NOME VEIO DE UMA BOTA"), (T_BOOT + 1.9, "“ZIPPER”: O BARULHO QUE ELA FAZIA", GOLD, INK), (T_BOOT + 4.0, "A PATENTE É DE 1913"), (T_ASK, "QUANDO ELE MORDE O PANO…"), (T_ASK + 1.7, "VOCÊ PUXA OU CHAMA ALGUÉM?", GOLD, INK)],
    tags=[(T_TOOTH + 0.4, T_TOOTH + 2.6, "b", "CALOMBO", GOLD, INK, 0, 32), (T_TOOTH + 1.6, T_TOOTH + 3.0, "h", "BURACO", CREAM, INK, 0, 32), (T_OPEN + 1.3, T_BOOT, "w", "CUNHA", RED, CREAM, 0, 32)],
    card=(T_CARD, [(GOLD, "CALOMBO NO BURACO", "cada dente prende o vizinho"), (TEAL, "SUBINDO: ELE ENCAIXA", "o caminho em Y deita os dentes"), (RED, "DESCENDO: A CUNHA", "empurra um lado pra cada lado")], "PRÓXIMO: POR QUE A RODA GIRA PRA TRÁS?"),
    cues=[(0.2, "zip-up.wav", 0.5), (2.6, "zip-up.wav", 0.4), (T_GUESS, "clonk.wav", 0.25), (T_GUESS + 1.8, "clink.wav", 0.3), (T_TOOTH + 0.1, "clink.wav", 0.3), (T_TOOTH + 1.6, "ding.wav", 0.35), (T_TOOTH + 3.9, "clonk.wav", 0.45), (T_SLIDE + 1.5, "puff.wav", 0.35), (T_SLIDE + 3.0, "clink.wav", 0.25), (T_SLIDE + 3.6, "clink.wav", 0.25), (T_SLIDE + 4.2, "clink.wav", 0.25), (T_SLIDE + 4.8, "clink.wav", 0.25), (T_OPEN + 1.3, "ding.wav", 0.35), (T_OPEN + 2.4, "slide-down.wav", 0.35), (T_BOOT, "splash.wav", 0.3), (T_BOOT + 1.0, "zip-up.wav", 0.45), (T_BOOT + 1.9, "ding.wav", 0.35), (T_ASK, "squeak.wav", 0.4), (T_ASK + 1.0, "squeak.wav", 0.35), (T_ASK + 1.7, "ding.wav", 0.35), (T_ASK + 2.5, "zip-up.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP88: "Por que o espelho troca os lados?" (it swaps front and back). Facts and sources: docs/explainer/SLATE4.md."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, blob, box, bpy, copy, cyl, empty, join, lathe, lerp, mat, pop, prism, put, ramp, show, smooth, text, tint, tube  # noqa: E402,F401

END = 42.0
T_ARR, T_A2, T_A3, T_ONLY, T_SHEET, T_TURN, T_GLASS, T_FLOOR, T_SELF, T_CARD = 6.0, 8.4, 10.8, 13.4, 16.2, 18.4, 21.8, 26.6, 31.2, 36.8
YM = 0.75                                                      # where the glass of the mirror is
ARW = [(-0.42, 0.07), (0.10, 0.07), (0.10, 0.19), (0.46, 0), (0.10, -0.19), (0.10, -0.07), (-0.42, -0.07)]


def mirror_mat():
    m = mat("mirror", (0.90, 0.95, 0.97), 0.0, clay=0)
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value = (0.95, 0.98, 1.0, 1)
    b["Metallic"].default_value, b["Roughness"].default_value = 1.0, 0.0
    return m


def frame(M, w, h, x=0.0, y=YM):
    """A standing mirror; its glass faces us."""
    wd = mat("mframe", (0.86, 0.58, 0.28), 0.4)
    box("mg", (x, y + 0.03, 0.16 + h / 2), (w, 0.06, h), mirror_mat(), 0.0)
    for q in (-1, 1):
        box("mf", (x + q * (w / 2 + 0.05), y + 0.02, 0.16 + h / 2), (0.12, 0.16, h + 0.22), wd, 0.03)
        box("ft", (x + q * (w / 2 + 0.05), y + 0.05, 0.05), (0.16, 0.60, 0.10), wd, 0.03)
    for z in (0.11, 0.21 + h):
        box("mf", (x, y + 0.02, z), (w + 0.06, 0.125, 0.10), wd, 0.02)


def behind(st, col):
    """What the mirror sees behind the camera's back: a wall of colour only the mirror knows about."""
    p = box("behind", (0, -7.5, 6), (30, 0.2, 26), mat("behind_%.2f" % col[0], col, emit=col, strength=0.55, clay=0), 0.0)
    p.visible_camera = p.visible_shadow = p.visible_diffuse = False
    return p


def you(M, s, glove):
    b = Boneco(M, you=True, s=s)
    g = join("glove", [box("g0", (0, 0, -0.315), (0.135, 0.165, 0.125), glove, 0.035), box("g1", (0, 0, -0.235), (0.145, 0.175, 0.045), mat("cuff", (0.98, 0.90, 0.78)), 0.015)])
    g.parent = b.arm[0]                                         # the person's own right hand
    return b


def build(st):
    M = st.M
    O = {}
    for q in st.lights:
        q[0].visible_glossy = False
    red = mat("glove", (0.90, 0.20, 0.16), 0.4)
    cols = [mat("a%d" % i, c, 0.35) for i, c in enumerate(((0.92, 0.28, 0.22), (0.98, 0.76, 0.20), (0.22, 0.58, 0.92)))]
    # ---- in front of the mirror
    st.set("espelho", 6.4, 5.4, (0.78, 0.66, 0.52), (0.30, 0.48, 0.56))
    frame(M, 2.05, 2.75, 0.62)
    behind(st, (0.86, 0.62, 0.42))
    O["you"] = you(M, 1.55, red)
    O["arr"] = [prism("ar", ARW, 0.14, c, bevel=0.03) for c in cols]
    # ---- a sheet of paper, a sheet of glass
    st.set("folha", 6.4, 5.4, (0.62, 0.70, 0.56), (0.90, 0.68, 0.42))
    frame(M, 2.05, 2.75, 0.62)
    behind(st, (0.40, 0.60, 0.68))
    O["you2"] = you(M, 1.55, red)
    pap, ink = mat("paper", (0.97, 0.96, 0.92)), mat("ink", (0.12, 0.14, 0.24))
    O["sheet"] = join("sheet", [box("sh", (0, 0, 0), (0.86, 0.03, 0.62), pap, 0.01), text("OI!", (0, -0.03, 0), 0.40, ink)])
    gm = cena.glass("pane", (0.74, 0.92, 1.0), 0.28)
    O["pane"] = join("pane", [box("pn", (0, 0, 0), (0.92, 0.025, 0.66), gm, 0.01), text("OI!", (0, 0, 0), 0.42, ink), *[box("pe", (q * 0.47, 0, 0), (0.035, 0.05, 0.70), cols[2], 0.01) for q in (-1, 1)], *[box("pe", (0, 0, q * 0.34), (0.96, 0.05, 0.035), cols[2], 0.01) for q in (-1, 1)]])
    # ---- the mirror on the floor
    st.set("chao", 6.4, 9.0, (0.78, 0.66, 0.52), (0.42, 0.44, 0.66))
    box("fl", (0, -0.6, 0.04), (3.3, 6.4, 0.06), mirror_mat(), 0.0)
    wd = mat("mframe", (0.86, 0.58, 0.28), 0.4)
    for q in (-1, 1):
        box("ff", (q * 1.70, -0.6, 0.05), (0.14, 6.6, 0.12), wd, 0.03)
        box("ff", (0, -0.6 + q * 3.25, 0.05), (3.5, 0.14, 0.12), wd, 0.03)
    O["you3"] = you(M, 1.30, red)
    # ---- the end
    st.set("fim", 6.4, 5.4, (0.78, 0.66, 0.52), (0.58, 0.40, 0.46))
    frame(M, 2.05, 2.75, 0.62)
    behind(st, (0.44, 0.62, 0.58))
    O["you4"] = you(M, 1.55, red)
    O["ph"] = join("ph", [box("p0", (0, 0, 0), (0.24, 0.045, 0.44), M["dark"], 0.03), box("p1", (0, -0.025, 0.01), (0.20, 0.01, 0.37), mat("pscr", (0.30, 0.78, 0.90), emit=(0.25, 0.70, 0.85), strength=0.6, clay=0), 0.015)])
    return O


P0 = (-0.30, -0.70)                                            # where the person stands


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    mir = lambda p: (p[0], 2 * YM - p[1], p[2])                 # noqa: E731
    if w == "espelho":
        up = smooth((t - 0.35) / 0.45) * (1 - smooth((t - T_ARR + 0.3) / 0.4))
        wv = 0.18 * S(t * 7) * up
        a = t - T_ARR
        Y = O["you"].set((P0[0], P0[1], 0.03), PI, armL=(0.15 + 2.62 * up, 0.10 + 0.50 * up + 0.7 * wv), armR=(0.15, 0.10), look=(0.0, 0.05), mouth="o" if 2.4 < t < T_ARR else "smile", brow=float(2.4 < t < T_ARR), t=t, tilt=0.12 * S(t * 2.4) * (t < T_ARR))
        h = Y.hand(0)
        pts = {"h": tuple(h.translation + V((0, 0, 0.42))), "m": mir(tuple(h.translation + V((0, 0, 0.42))))}
        show_ = [pop(t, T, 0.35) for T in (T_ARR, T_A2, T_A3)]
        # three arrows float beside the person: to the side, up, and at the mirror
        k = 1 + 0.05 * S(t * 6)
        x, y = 0.62, -0.62
        put(O["arr"][0], (x + 0.05 * S(t * 5), y, 0.62), (0, 0, 0), 0.92 * show_[0] * k)
        put(O["arr"][1], (x, y, 1.42 + 0.05 * S(t * 5)), (0, -PI / 2, 0), 0.92 * show_[1] * k)
        put(O["arr"][2], (x, y + 0.05 * S(t * 5), 2.25), (0, 0, PI / 2), 0.92 * show_[2] * k)
        for i, z in enumerate((0.62, 1.42, 2.25)):
            pts["a%d" % i] = (x, y, z + 0.40)
            pts["b%d" % i] = mir((x, y, z + 0.40))
        return {"pts": pts}
    if w == "folha":
        a = t - T_SHEET
        turn = smooth((t - T_TURN) / 0.9)
        sw = smooth((t - T_GLASS) / 0.35)
        show_ = t < T_GLASS + 0.15
        up = smooth((a - 0.2) / 0.4)
        # the sheet: first towards us (we can read it), then he turns it to the mirror
        O["you2"].set((P0[0], P0[1], 0.03), PI, armL=(0.2 + 1.35 * up, -0.05), armR=(0.2 + 1.35 * up, -0.05), look=(0.0, 0.0), t=t, mouth="smile" if t < T_TURN + 1.0 or t > T_GLASS + 1.2 else "o")
        z = 1.50
        put(O["sheet"], (P0[0] + 0.98, P0[1] + 0.15, z), (0, 0, PI * turn), 1.0 * up if show_ else 0.0)
        put(O["pane"], (P0[0] + 0.98, P0[1] + 0.15, z), (0, 0, 0.10 * S(t * 1.8) * (t > T_GLASS + 2.4)), pop(t, T_GLASS + 0.15, 0.35))
        c = (P0[0] + 0.98, P0[1] + 0.15, z + 0.55)
        return {"pts": {"s": c, "m": mir(c)}}
    if w == "chao":
        a = t - T_FLOOR
        O["you3"].set((0, 0.35, 0.07), 0.0, armL=(0.15 + 2.6 * smooth((a - 1.4) / 0.4), 0.2 + 0.32 * smooth((a - 1.4) / 0.4) + 0.12 * S(t * 7)), armR=(0.2, 0.15), look=(0.0, -0.30 * (0.3 < a < 2.4)), mouth="o" if a < 2.6 else "laugh", brow=float(a < 2.6), t=t, hop=0.22 * abs(S(PI * (a - 2.8) / 0.55)) * (a > 2.8))
        return {"pts": {"u": (0.72, 0.35, 1.3), "d": (0.72, 0.35, -1.0)}}
    if w == "fim":
        a = t - T_SELF
        sf = smooth((a - 2.6) / 0.4)
        pt = smooth((a - 0.3) / 0.35) * (1 - sf)
        Y = O["you4"].set((P0[0], P0[1], 0.03), PI, armL=(0.15 + 1.40 * pt + 1.35 * sf, 0.05 + 0.10 * S(t * 9) * pt), armR=(0.15, 0.10), look=(0.0, 0.04), mouth="flat" if a < 1.5 else "smile", brow=-0.6 if a < 1.5 else 0.0, t=t)
        h = Y.hand(0).translation
        put(O["ph"], (h.x, h.y + 0.10, h.z + 0.22), (0.05, 0, PI), pop(a, 2.8, 0.3))
        return {"pts": {"h": (h.x, h.y, h.z + 0.6), "m": mir((h.x, h.y, h.z + 0.6))}}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "espelho":
        if t < T_ARR:
            return ("DIREITA OU ESQUERDA?", None, CREAM, INK, 56)
        return ("LADO: IGUAL", None) if t < T_A2 else ("CIMA: IGUAL", None) if t < T_A3 else ("FRENTE: TROCOU!", None, (56, 146, 226), CREAM)
    if w == "folha":
        return ("PAPEL: AO CONTRÁRIO", None, RED, CREAM, 56) if T_TURN + 0.9 < t < T_GLASS + 0.3 else ("PAPEL", None) if t < T_TURN + 0.9 else ("VIDRO: DÁ PRA LER", None, TEAL, CREAM, 56)
    if w == "chao":
        return ("AGORA TROCOU CIMA E BAIXO", None, GOLD, INK, 50)
    return ("FOI VOCÊ!", None, GOLD, INK) if t < T_SELF + 2.6 else ("SELFIE: QUAL LADO?", None, CREAM, INK, 56)


AZ = 25
EP = dict(
    end=END, title=("POR QUE O ESPELHO", "TROCA OS LADOS?"), counter=counter, fstop=3.6,
    shots=[(0, "espelho", (0.50, 0, 1.72), 5.7, AZ, 6), (T_ARR, "espelho", (0.50, 0, 1.72), 5.5, AZ + 2, 6), (T_ONLY, "espelho", (0.56, 0, 1.74), 5.4, AZ + 3, 7), (T_SHEET, "espelho", (0.56, 0, 1.74), 5.3, AZ + 1, 7), (T_SHEET, "folha", (0.60, 0, 1.72), 5.5, AZ + 2, 6, "cut"), (T_FLOOR, "folha", (0.62, 0, 1.72), 5.3, AZ + 4, 6),
           (T_FLOOR, "chao", (0, 0.35, 0.42), 6.6, -5, 20, "cut"), (T_SELF, "chao", (0, 0.35, 0.42), 6.3, 5, 20), (T_SELF, "fim", (0.50, 0, 1.72), 5.6, AZ, 6, "cut"), (T_CARD - 0.1, "fim", (0.52, 0, 1.72), 5.4, AZ + 3, 6), (T_CARD + 1.2, "fim", (0.52, 0, 1.0), 8.0, AZ + 3, 6)],
    caps=[(0.0, "VOCÊ LEVANTA A MÃO DIREITA"), (1.5, "ELE LEVANTA A ESQUERDA?!", RED, CREAM), (3.4, "E POR QUE NÃO TROCA CIMA E BAIXO?", GOLD, INK), (T_ARR, "SETA PRO LADO: CONTINUA IGUAL"), (T_A2, "SETA PRA CIMA: CONTINUA IGUAL"), (T_A3, "SETA PRO ESPELHO: ELA VOLTA!", (56, 146, 226), CREAM), (T_ONLY, "ELE SÓ TROCA FRENTE E FUNDO", GOLD, INK), (T_SHEET, "E AS LETRAS AO CONTRÁRIO?"), (T_TURN, "VOCÊ VIROU A FOLHA PRA MOSTRAR", RED, CREAM), (T_GLASS, "ESCREVA NO VIDRO E NÃO VIRE…"), (T_GLASS + 2.2, "NO ESPELHO, O “OI!” SAI CERTO", TEAL, CREAM), (T_FLOOR, "ESPELHO NO CHÃO?"), (T_FLOOR + 2.6, "VOCÊ FICA DE PONTA-CABEÇA", GOLD, INK), (T_SELF, "ENTÃO QUEM TROCOU OS LADOS?"), (T_SELF + 2.8, "NA SELFIE, QUAL LADO É O CERTO?", GOLD, INK)],
    tags=[(0.9, 5.7, "h", "VOCÊ", TEAL, CREAM, 0, 36), (1.5, 5.7, "m", "ELE", RED, CREAM, 0, 36), (T_SHEET + 0.6, T_FLOOR, "m", "NO ESPELHO", CREAM, INK, 0, 34), (T_SHEET + 0.6, T_FLOOR, "s", "NA MÃO", CREAM, INK, 0, 34)],
    card=(T_CARD, [(TEAL, "LADO E ALTURA: IGUAIS", "o espelho não mexe neles"), ((56, 146, 226), "ELE TROCA FRENTE E FUNDO", "o que aponta pra ele volta"), (RED, "QUEM VIRA A FOLHA É VOCÊ", "por isso a letra sai ao contrário")], "PRÓXIMO: COMO A LAGARTIXA ANDA NO TETO?"),
    cues=[(0.35, "zip-up.wav", 0.35), (1.5, "boing.wav", 0.4), (3.4, "ding.wav", 0.4), (T_ARR, "clonk.wav", 0.4), (T_A2, "clonk.wav", 0.4), (T_A3, "clonk.wav", 0.4), (T_A3 + 0.3, "boing.wav", 0.45), (T_ONLY, "ding.wav", 0.45), (T_SHEET, "puff.wav", 0.3), (T_TURN, "zip-up.wav", 0.35), (T_TURN + 0.9, "squeak.wav", 0.4), (T_GLASS + 0.15, "clink.wav", 0.45), (T_GLASS + 2.2, "ding.wav", 0.45), (T_FLOOR, "puff.wav", 0.35), (T_FLOOR + 1.4, "zip-up.wav", 0.3), *[(T_FLOOR + 3.35 + 0.55 * i, "clonk.wav", 0.25) for i in range(3)], (T_SELF, "puff.wav", 0.3), (T_SELF + 0.4, "boing.wav", 0.4), (T_SELF + 2.8, "ding.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

"""CuboLab EP128: "Por que o inseto roda na lâmpada?" (it keeps its back to the light). Facts and sources: docs/explainer/SLATE6.md."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import cena  # noqa: E402
from cena import CREAM, GOLD, INK, NAVY, PI, RED, TEAL, R, T, V, Boneco, ball, bez, blob, box, bpy, copy, cyl, empty, glass, join, lathe, lerp, mat, merge, mesh, pop, prism, put, ramp, retube, ring, show, smooth, text, tint, tube  # noqa: E402,F401

from bichos import Moth  # noqa: E402

END = 42.0
T_GUESS, T_CAM, T_SKY, T_BACK, T_LAMP, T_TURN, T_FLIP, T_TIP, T_ASK, T_CARD = 3.6, 7.6, 11.0, 14.6, 18.0, 21.6, 25.6, 29.2, 32.6, 36.8


def lamp(M, glow, name="lamp"):
    """A bulb that hangs from a wire, its middle at the origin."""
    g = mat("bulb" + name, (1.0, 0.86, 0.46), 0.3, emit=(1.0, 0.76, 0.32), strength=glow)
    return join(name, [ball("u0", (0, 0, 0), 0.27, g, 32), cyl("u1", (0, 0, 0.30), 0.13, 0.20, mat("soc", (0.70, 0.55, 0.30), 0.35)), cyl("u2", (0, 0, 0.44), 0.10, 0.10, M["dark"]), tube("u3", [(0, 0, 0.45), (0, 0, 3.2)], 0.022, M["dark"])])


def orient(fw, up):
    """A matrix for a moth that flies along fw with its back towards up."""
    f = V(fw).normalized()
    u = (V(up) - f * V(up).dot(f)).normalized()
    x = u.cross(f) * -1.0
    m = cena.Matrix((x, -f, u)).transposed()
    if m.determinant() < 0:
        m = cena.Matrix((-x, -f, u)).transposed()
    return m.to_4x4()


def moon(M, name="moon"):
    return merge(name, [ball("m0", (0, 0, 0), 0.42, mat("moonm", (0.96, 0.95, 0.86), 0.6, emit=(0.96, 0.94, 0.80), strength=0.9), 32), *[blob("m1", (x, -0.375 - y, z), (r, 0.05, r), mat("moond", (0.84, 0.82, 0.72), 0.7), 16) for x, z, r, y in ((-0.12, 0.10, 0.075, 0.0), (0.14, -0.05, 0.055, 0.01), (-0.02, -0.17, 0.045, 0.0))]])


def build(st):
    M = st.M
    O = {}
    # ---- the lamp at night
    st.set("noite", 5.8, 4.8, (0.40, 0.44, 0.40), (0.12, 0.16, 0.28), light=0.62)
    O["la"] = lamp(M, 5.0)
    O["la"].location = (0, 0, 2.05)
    O["mo"] = [Moth(M, n="") for _ in range(4)]
    O["mb"] = [Moth(M, (0.62, 0.70, 0.52), (0.34, 0.42, 0.28), n="g") for _ in range(2)]
    O["you"] = Boneco(M, you=True, s=1.0)
    O["cam"] = join("camera", [box("c0", (0, 0, 0), (0.62, 0.42, 0.40), M["dark"], 0.05), cyl("c1", (0, -0.30, 0), 0.155, 0.26, mat("lens", (0.24, 0.24, 0.28), 0.3), rot=(PI / 2, 0, 0)), cyl("c2", (0, -0.435, 0), 0.12, 0.02, mat("lglass", (0.35, 0.55, 0.80), 0.05), rot=(PI / 2, 0, 0)), ball("c3", (0.22, -0.22, 0.14), 0.035, mat("rec", (0.95, 0.2, 0.2), 0.4, emit=(1, 0.1, 0.1), strength=2.0), 12), *[tube("c4", [(0, 0, -0.20), (0.34 * math.cos(a), 0.34 * math.sin(a), -1.05)], 0.030, M["dark"]) for a in (0.4, 2.5, 4.7)]])
    # ---- the open sky
    st.set("campo", 5.8, 4.8, (0.24, 0.34, 0.28), (0.16, 0.22, 0.42), light=0.70)
    O["mn"] = moon(M)
    rr = random.Random(6)
    merge("stars", [ball("s", (rr.uniform(-2.4, 2.4), 2.2, rr.uniform(1.4, 4.2)), rr.choice((0.016, 0.022, 0.030)), mat("starm", (1, 1, 0.9), 0.5, emit=(1, 1, 0.88), strength=2.0), 8) for _ in range(60)])
    for i in range(16):
        x = -2.6 + 0.35 * i
        blob("gr", (x, 0.9 + 0.3 * math.sin(i * 2.1), 0.02), (0.36, 0.30, 0.20 + 0.10 * (i % 3)), mat("hed%d" % (i % 2), ((0.20, 0.36, 0.24), (0.26, 0.44, 0.28))[i % 2], 0.9), 16)
    O["mc"] = Moth(M, n="")
    O["beam"] = [ball("bm", (0, 0, 0), 0.030, mat("beamm", (1.0, 0.95, 0.70), 0.4, emit=(1.0, 0.92, 0.6), strength=1.5), 10) for _ in range(12)]
    # ---- the lamp, near
    st.set("volta", 5.8, 4.8, (0.36, 0.40, 0.42), (0.14, 0.17, 0.30), light=0.62)
    O["l2"] = lamp(M, 5.0, "lamp2")
    O["l2"].location = (0, 0, 1.55)
    O["m2"] = Moth(M, n="")
    O["ar"] = [merge("ar", [tube("a0", [(0, 0, 0), (0, 0, 0.30)], 0.022, M["accent"]), lathe("a1", [(0.0, 0.42), (0.062, 0.29), (0.0, 0.29)], M["accent"], seg=16)])]
    O["trail"] = [ball("tr", (0, 0, 0), 0.026, mat("trm", (0.98, 0.76, 0.26), 0.5, emit=(1.0, 0.7, 0.2), strength=0.8), 8) for _ in range(46)]
    # ---- a light that shines from below
    st.set("baixo", 5.8, 4.8, (0.34, 0.38, 0.40), (0.14, 0.17, 0.30), light=0.62)
    cyl("d0", (0, 0, 0.12), 0.62, 0.22, M["dark"], 40)
    cyl("d1", (0, 0, 0.245), 0.52, 0.05, mat("bulblow", (1.0, 0.90, 0.56), 0.3, emit=(1.0, 0.82, 0.42), strength=5.0), 40)
    O["cone"] = lathe("co", [(0.50, 0.27), (1.05, 2.9), (0, 2.9), (0, 0.27)], glass("cone", (1.0, 0.86, 0.46), 0.14), seg=48)
    O["m3"] = Moth(M, n="")
    O["star"] = [prism("st", [(r * math.sin(PI * k / 5), r * math.cos(PI * k / 5)) for k in range(10) for r in [0.10 if k % 2 == 0 else 0.045]], 0.03, mat("starg", (1.0, 0.82, 0.24), 0.4, emit=(1, 0.75, 0.2), strength=0.8), (0, 0, 0), 0.004) for _ in range(5)]
    return O


def orbit(t, r, sp, ph, tilt, h):
    """A place on a wobbly circle round the lamp, and the way it flies."""
    def p(u):
        a = sp * u + ph
        rr = r * (1 + 0.10 * math.sin(2.3 * u + ph))
        return V((rr * math.cos(a), rr * 0.75 * math.sin(a), h + tilt * math.sin(a + 0.7) + 0.10 * math.sin(5 * u + ph)))
    return p(t), p(t + 0.02) - p(t)


def pose(st, O, t):
    w = st.name
    S, C = math.sin, math.cos
    if w == "noite":
        c, tip, y = t - T_CAM, t - T_TIP, t - T_ASK
        slow = 1.0
        tt = t if c < 0 or tip > -0.1 else T_CAM + c * 0.28       # slow motion for the camera
        off = tip > 1.2 and y < 0
        L = V((0, 0, 2.05))
        g = bpy.data.materials.get("bulblamp")
        lit = 0.0 if off else 1.0
        if g:
            n = next(q for q in g.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
            n.inputs["Emission Strength"].default_value = 5.0 * lit
        for i, m in enumerate(O["mo"] + O["mb"]):
            P, d = orbit(tt, (0.64, 0.92, 0.70, 0.98, 0.60, 0.86)[i], 3.4, PI / 3 * i + 0.16 * S(1.1 * tt + 2 * i), (0.22, -0.16, 0.20, -0.20, 0.16, -0.22)[i], 0.02 * i)          # one speed for all: nobody flies through another
            P = P + L
            up = P - L
            if off:                                               # the lamp is out: away they go
                k = smooth((tip - 1.2 - 0.12 * i) / 1.4)
                P = P + V(((1 if i % 2 else -1) * 2.4 * k, 0.4 * k, 1.9 * k + 0.2 * S(3 * k)))
                d = d.lerp(V(((1 if i % 2 else -1) * 0.1, 0, 0.05)), k)
                up = up.lerp(V((0, 0, 1)), k)
            m.set(T(P) @ orient(d, L - P if not off else V((0, 0, 1))), 0.46, tt + 0.1 * i)
        put(O["cam"], (-0.95, -0.55, 1.10), (0.42, 0, 2.55), 1.0 if 0 < c and tip < 0 else 0.0)
        if tip < 0:
            O["you"].set((0.98, -0.25, 0.03), -0.45, armL=(0.2, 0.15), armR=(0.2, 0.15) if c < 0 else (1.3, 0.1), look=(-0.1 + 0.2 * S(t * 3.0), 0.42), mouth="o" if c < 0 else "smile", t=t)
        else:
            O["you"].set((0.98, -0.25, 0.03), -0.35 if y < 0 else -0.05, armL=(0.2, 0.15), armR=(2.0 - 0.6 * smooth((tip - 1.0) / 0.3), 0.1) if y < 0 else (2.5, 0.25 + 0.2 * S(t * 8)), look=(-0.1, 0.42) if y < 0 else (0, 0.05), mouth="smile", t=t)
        return {"pts": {"m": (0.0, -0.8, 2.62), "c": (-0.95, -0.7, 1.55)}, "g": t - T_GUESS, "c": c, "tip": tip, "off": off, "y": y}
    if w == "campo":
        a, b = t - T_SKY, t - T_BACK
        put(O["mn"], (0.72, 1.6, 2.54), None, 0.86)
        x = -0.25 + 0.55 * S(a * 0.9)
        P = V((x, 0, 1.42 + 0.07 * S(a * 3.1)))
        roll = 0.75 * S((a - 1.0) * 2.4) * math.exp(-1.2 * max(0.0, (a - 1.0) % 2.4)) if a > 1.0 else 0.0
        fw = V((0.75, -1.0, 0.0))
        up = R(roll, 4, fw.normalized()) @ V((0, 0, 1))
        O["mc"].set(T(P) @ orient(fw, up), 1.15, t * 0.8)
        for i, o in enumerate(O["beam"]):
            u = (i + (t * 1.6) % 1) / 12
            put(o, tuple(V((0.62, 1.3, 2.28)).lerp(P + V((0.0, 0.1, 0.12)), u)), None, pop(b, 0.05 * i, 0.2) * (1 if u < 0.96 else 0))
        return {"pts": {"s": (0.72, 1.2, 2.03), "b": (x + 0.05, -0.4, 1.95)}, "b": b}
    if w == "volta":
        a, b = t - T_LAMP, t - T_TURN
        L = V((0, 0, 1.55))
        sp = 1.5 if b < 0 else 2.6

        def path(q):                                              # it comes straight from the left and is caught
            s = q * 1.15 - 1.75
            if s < 0:
                return V((s - 0.0, -0.55, 1.55 + 0.72))
            an = PI / 2 - s / 0.80
            return V((0.80 * C(an), -0.55 + 0.42 * (1 - C(s * 1.2)) * 0.5, 1.55 + 0.72 * S(an)))
        P = path(a)
        d = path(a + 0.03) - P
        Mt = O["m2"].set(T(P) @ orient(d, V((L.x, P.y, L.z)) - P), 0.95, t * 0.9)
        dr = (V((L.x, P.y, L.z)) - P).normalized()
        put(O["ar"][0], None, None, 1.0)
        O["ar"][0].matrix_basis = T(P + dr * 0.20) @ dr.to_track_quat("Z", "Y").to_matrix().to_4x4() @ cena.Matrix.Scale(max(1e-4, pop(a, 1.6, 0.3)) * 0.85, 4)
        show(O["ar"][0], a > 1.6)
        for i, o in enumerate(O["trail"]):
            q = a - 0.10 * (i + 2)
            put(o, tuple(path(q)) if q > 0 else (0, 0, -9), None, (1 - i / 46) if q > 0 else 0.0)
        return {"pts": {"l": (0.0, -0.6, 1.53)}, "a": a, "b": b}
    if w == "baixo":
        a = t - T_FLIP
        k = smooth((a - 0.9) / 0.45)
        f = max(0.0, a - 1.30)
        z = 2.05 - min(1.0, (f / 0.62) ** 2) * 1.66
        land = f > 0.62
        x = lerp(-1.5, 0.0, smooth(a / 1.0)) + 0.10 * min(1.0, f)
        if land:
            z += 0.18 * abs(S((f - 0.62) * 7)) * math.exp(-4 * (f - 0.62))
        fw = V((1.0, -0.55, 0))
        up = R(PI * k, 4, fw.normalized()) @ V((0, 0, 1))
        O["m3"].set(T((x, -0.28 if land else 0, z)) @ orient(fw, up), 1.05, t)
        wing = -0.12 - 0.30 * max(0.0, S(t * 5)) * (0.5 + 0.5 * S(t * 30)) if land else 0.25 + 0.75 * S(t * 34)
        O["m3"].flap(lerp(wing, min(wing, max(0.0, (z - 0.36) / 0.60)), k))      # on its back the wings must stay above the glass
        for i, o in enumerate(O["star"]):
            an = t * 4 + 2 * PI * i / 5
            put(o, (x + 0.44 * C(an), -0.28 + 0.24 * S(an), z + 0.44 + 0.13 * S(an)), (0, 0, 0), 0.9 if land else 0.0)
        return {"pts": {"u": (0.15, -0.6, 1.20)}, "a": a, "k": k}
    return {}


def counter(t, row):
    w = row["set"]
    if w == "noite":
        if row["y"] > 0:
            return ("QUAL BICHO TE VISITA?", None, GOLD, INK, 54)
        if row["tip"] > 0:
            return ("QUER AJUDAR?", "APAGA A LUZ DE FORA", TEAL, CREAM) if not row["off"] else ("LIVRES!", None, TEAL, CREAM)
        if row["c"] > 0:
            return ("CÂMERA LENTA", None, CREAM, INK)
        return ("VOLTA… VOLTA… VOLTA…", None, CREAM, INK, 52) if row["g"] < 0 else ("PAIXÃO PELA LUZ?", None, CREAM, INK, 56)
    if w == "campo":
        return ("CLARO = PRA CIMA", None, TEAL, CREAM, 58)
    if w == "volta":
        return ("COSTAS PRA LÂMPADA", None, RED, CREAM, 54) if row["b"] < 0 else ("PRESO NA CURVA", None, RED, CREAM, 58)
    return ("LUZ NO CHÃO?", None, CREAM, INK) if row["k"] < 0.5 else ("ELE VIRA E CAI", None, RED, CREAM, 58)


EP = dict(
    end=END, title=("POR QUE O INSETO", "RODA NA LÂMPADA?"), counter=counter, fstop=3.3,
    shots=[(0, "noite", (0.10, 0, 1.75), 4.9, -4, 6), (T_CAM, "noite", (0.05, 0, 1.80), 4.4, 4, 6), (T_SKY, "noite", (0.0, 0, 1.75), 4.3, -4, 6), (T_SKY, "campo", (0.05, 0, 1.65), 4.9, -4, 5, "cut"), (T_LAMP, "campo", (0.05, 0, 1.65), 4.5, 4, 5),
           (T_LAMP, "volta", (0, 0, 1.55), 4.7, -3, 5, "cut"), (T_FLIP, "volta", (0, 0, 1.55), 4.2, 3, 5), (T_FLIP, "baixo", (0, 0, 1.25), 4.7, -4, 8, "cut"), (T_TIP, "baixo", (0, 0, 1.05), 4.2, 4, 9), (T_TIP, "noite", (0.10, 0, 1.75), 5.0, -4, 6, "cut"), (T_ASK, "noite", (0.10, 0, 1.73), 4.9, 1, 6), (T_ASK, "noite", (0.12, 0, 1.75), 4.3, 9, 8, "cut"), (T_CARD - 0.1, "noite", (0.12, 0, 1.72), 4.5, 4, 7), (T_CARD + 1.2, "noite", (0.05, 0, 0.95), 7.6, 4, 7)],
    caps=[(0.0, "ELES RODAM, RODAM E NÃO SAEM"), (T_GUESS, "SERÁ QUE ACHAM QUE É A LUA?", GOLD, INK), (T_GUESS + 2.2, "NÃO É BEM ISSO"), (T_CAM, "EM 2024 FILMARAM EM CÂMERA LENTA"), (T_CAM + 1.9, "E A SURPRESA ESTAVA NAS COSTAS", RED, CREAM), (T_SKY, "DE NOITE, O LADO CLARO É O CÉU"), (T_BACK, "O INSETO VOA COM AS COSTAS PRA LUZ"), (T_BACK + 2.0, "ASSIM ELE SABE O QUE É EM CIMA", GOLD, INK), (T_LAMP, "AÍ APARECE UMA LÂMPADA…"), (T_LAMP + 1.6, "ELE VIRA AS COSTAS PRA ELA", RED, CREAM), (T_TURN, "E VAI VIRANDO, VIRANDO…"), (T_TURN + 2.0, "ELE NÃO AMA A LUZ: SE PERDEU", GOLD, INK), (T_FLIP, "SE A LUZ VEM DE BAIXO"), (T_FLIP + 1.2, "ELE VOA DE CABEÇA PRA BAIXO!", RED, CREAM), (T_TIP, "UM CLIQUE RESOLVE"), (T_TIP + 1.4, "E ELES ACHAM O CÉU DE NOVO", GOLD, INK), (T_ASK, "NA SUA CASA, QUEM APARECE MAIS?"), (T_ASK + 2.2, "MARIPOSA, BESOURO, CUPIM…")],
    tags=[(0.6, T_GUESS, "m", "DE NOVO!", RED, CREAM, 0, 34), (T_BACK + 0.2, T_LAMP, "b", "COSTAS", RED, CREAM, 0, 36), (T_SKY + 0.4, T_LAMP, "s", "CÉU CLARO", CREAM, INK, 0, 30), (T_LAMP + 1.8, T_FLIP, "l", "“CÉU”", TEAL, CREAM, 0, 36)],
    card=(T_CARD, [(RED, "COSTAS PRA LUZ", "é assim que ele sabe o que é em cima"), (GOLD, "A LÂMPADA CONFUNDE", "ele vira, vira e fica preso"), (TEAL, "APAGA QUE ELE VAI", "não é amor: é engano")], "PRÓXIMO: POR QUE O OUVIDO ESTALA NO AVIÃO?"),
    cues=[(0.1, "squeak.wav", 0.2), (1.0, "clink.wav", 0.25), (2.2, "clink.wav", 0.25), (T_GUESS, "ding.wav", 0.35), (T_GUESS + 2.2, "clonk.wav", 0.35), (T_CAM, "power-up.wav", 0.25), (T_CAM + 1.9, "ding.wav", 0.35), (T_SKY, "sparkle.wav", 0.4), (T_BACK, "zip-up.wav", 0.3), (T_LAMP, "power-up.wav", 0.35), (T_LAMP + 1.6, "boing.wav", 0.35), (T_TURN, "slide-down.wav", 0.3), (T_TURN + 1.5, "slide-down.wav", 0.3), (T_FLIP + 0.9, "zip-up.wav", 0.35), (T_FLIP + 1.4, "slide-down.wav", 0.4), (T_FLIP + 1.95, "clonk.wav", 0.5), (T_TIP + 1.2, "clink.wav", 0.6), (T_TIP + 1.4, "puff.wav", 0.3), (T_ASK, "boing.wav", 0.35), (T_ASK + 2.2, "ding.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)],
)

if __name__ == "__main__":
    cena.main(EP, build, pose)

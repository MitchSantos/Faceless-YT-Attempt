"""Nightmare Minutes EP62, told: Every Morning There's a Gold Coin Under My Pillow (after the munaciello of Naples). No gore."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

BX, SX, VX, WX = 40.0, 80.0, 120.0, 170.0                       # bedroom, stair, alley, shaft (the kitchen stands at 0)


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            k = ease(t, a, b)
            return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return keys[-1][1]


SHOTS = (("0", "a2-0.15", "hook"), ("a2-0.15", "b1-0.15", "shine"), ("b1-0.15", "wife-0.15", "alley"), ("wife-0.15", "b2-0.15", "family"), ("b2-0.15", "l1-0.15", "well"),
         ("l1-0.15", "dont-0.15", "latch"), ("dont-0.15", "c1-0.15", "pay"), ("c1-0.15", "walk-0.15", "night"), ("walk-0.15", "c2-0.15", "feet"), ("c2-0.15", "c3-0.15", "one"),
         ("c3-0.15", "nodog-0.30", "bowl"), ("nodog-0.30", "d1-0.15", "lead"), ("d1-0.15", "d2-0.15", "two"), ("d2-0.15", "whose-0.30", "stair"), ("whose-0.30", "e1-0.15", "palm"),
         ("e1-0.15", "e2-0.15", "three"), ("e2-0.15", "alone-0.30", "table"), ("alone-0.30", "f1-0.15", "hooks"), ("f1-0.15", "thats-0.15", "photo"), ("thats-0.15", "g1-0.15", "push"),
         ("g1-0.15", "climb-0.10", "peek"), ("climb-0.10", "climb+1.35", "shaft"), ("climb+1.35", "g2-0.15", "sill"), ("g2-0.15", "m1-0.15", "ask"), ("m1-0.15", "last-0.15", "hood"),
         ("last-0.15", "h1-0.15", "drop"), ("h1-0.15", "h2-0.15", "tenant"), ("h2-0.15", "tip-0.15", "key"), ("tip-0.15", "tip+1.75", "slip"), ("tip+1.75", "end", "dawn"))
HOOK0 = ((BX + 0.68, 0.98, 1.00), (BX + 0.615, 1.62, 0.665), 30)  # the first picture is also the last


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T("end")


# ---------------------------------------------------------------- the cameras
def _camera():
    A = {
        "hook": (HOOK0, ((BX + 0.86, 1.08, 1.17), (BX + 1.20, 2.09, 1.255), 35)),
        "shine": (((BX + 1.02, 0.98, 1.26), (BX + 1.21, 2.10, 1.215), 42), ((BX + 1.06, 1.04, 1.26), (BX + 1.225, 2.10, 1.220), 46)),
        "alley": (((VX + 0.35, -2.4, 1.9), (VX - 0.10, 12.0, 4.4), 25), ((VX + 0.62, 0.7, 3.5), (VX - 1.65, 6.4, 4.75), 29)),
        "family": (((0.02, -2.85, 1.55), (0.10, 0.40, 0.66), 25), ((0.05, -2.74, 1.52), (0.12, 0.40, 0.68), 25)),
        "well": (((-0.18, -0.35, 1.46), (-0.60, 1.80, 1.20), 32), ((-0.42, 0.50, 1.36), (-0.62, 1.80, 1.21), 34)),
        "latch": (((0.52, 0.02, 1.50), (-0.22, 1.50, 1.27), 33), ((0.44, 0.16, 1.50), (-0.18, 1.45, 1.31), 34)),
        "pay": (((0.36, 0.42, 1.52), (-0.03, 1.25, 1.42), 41), ((0.30, 0.54, 1.52), (-0.01, 1.25, 1.44), 45)),
        "night": (((BX + 0.44, 1.62, 1.02), (BX + 0.52, -2.45, 0.86), 25), ((BX + 0.46, 1.50, 1.02), (BX + 0.52, -2.45, 0.90), 27)),
        "feet": (((BX + 1.62, 0.46, 0.085), (BX + 1.17, -0.12, 0.066), 50), ((BX + 1.64, 1.16, 0.085), (BX + 1.17, 0.56, 0.066), 52)),
        "one": (((BX + 1.10, 1.30, 1.00), (BX + 1.165, 1.70, 0.62), 38), ((BX + 1.13, 1.48, 0.80), (BX + 1.172, 1.69, 0.62), 46)),
        "bowl": (((0.92, -0.72, 1.52), (1.56, 0.42, 0.42), 28), ((0.98, -0.62, 1.52), (1.62, 0.48, 0.30), 29)),
        "lead": (((0.98, -0.42, 1.30), (1.80, 0.56, 0.20), 34), ((0.96, -0.28, 1.36), (2.06, 0.13, 1.16), 36)),
        "two": (((BX + 1.02, 1.36, 0.92), (BX + 1.165, 1.70, 0.62), 40), ((BX + 1.05, 1.40, 0.88), (BX + 1.168, 1.70, 0.62), 42)),
        "stair": (((SX - 0.10, -1.05, 1.06), (SX - 0.04, 0.95, 0.70), 30), ((SX - 0.12, -0.12, 0.94), (SX - 0.06, 0.76, 0.54), 36)),
        "palm": (((0.20, -0.62, 1.50), (0.70, 0.86, 1.18), 34), ((0.24, -0.52, 1.50), (0.72, 0.86, 1.19), 36)),
        "three": (((BX + 0.30, 0.78, 1.52), (BX - 0.02, 1.66, 0.66), 29), ((BX + 0.12, 0.84, 1.48), (BX - 0.16, 1.68, 0.64), 31)),
        "table": (((0.20, -1.34, 1.50), (0.18, -0.52, 0.78), 31), ((0.16, -1.24, 1.44), (0.16, -0.10, 0.80), 33)),
        "hooks": (((0.86, -0.42, 1.45), (2.08, -0.10, 1.42), 32), ((0.86, 0.62, 1.45), (2.08, 0.76, 1.42), 32)),
        "photo": (((BX + 0.86, 0.96, 1.18), (BX + 1.20, 2.10, 1.22), 38), ((BX + 0.98, 1.22, 1.24), (BX + 1.225, 2.10, 1.265), 42)),
        "push": (((BX + 1.18, 1.30, 1.28), (BX + 1.232, 2.09, 1.272), 48), ((BX + 1.205, 1.60, 1.30), (BX + 1.216, 2.09, 1.298), 58)),
        "peek": (((2.78, -1.74, 1.50), (-0.42, 1.60, 1.20), 36), ((2.62, -1.62, 1.48), (-0.46, 1.64, 1.20), 39)),
        "shaft": (((WX + 0.13, -0.30, 0.42), (WX + 0.0, 0.02, -2.6), 30), ((WX + 0.12, -0.28, 0.34), (WX + 0.0, 0.02, -2.6), 32)),
        "sill": (((-0.30, 0.42, 1.36), (-0.62, 1.82, 1.14), 33), ((-0.34, 0.56, 1.34), (-0.62, 1.82, 1.15), 34)),
        "ask": (((-0.24, -0.30, 1.44), (-0.60, 1.76, 1.20), 33), ((-0.38, 0.34, 1.40), (-0.61, 1.74, 1.22), 36)),
        "hood": (((-0.545, 1.02, 1.500), (-0.612, 1.70, 1.375), 40), ((-0.590, 1.235, 1.490), (-0.615, 1.74, 1.440), 40)),
        "drop": (((-0.12, 0.58, 1.40), (-0.29, 1.03, 0.98), 32), ((-0.18, 0.74, 0.40), (-0.250, 1.01, 0.01), 44)),
        "tenant": (((BX + 0.86, -0.86, 1.40), (BX + 1.10, 1.90, 1.04), 27), ((BX + 0.90, -0.62, 1.41), (BX + 1.14, 1.90, 1.08), 28)),
        "key": (((BX + 1.02, 0.02, 1.46), (BX + 1.40, 1.36, 1.36), 36), ((BX + 1.04, 0.14, 1.46), (BX + 1.40, 1.36, 1.37), 38)),
        "slip": (((BX + 0.22, 0.92, 0.92), (BX + 0.87, 1.45, 0.665), 25), ((BX + 0.25, 0.95, 0.89), (BX + 0.85, 1.46, 0.655), 26)),
        "dawn": (HOOK0, HOOK0),
    }
    out = []
    for a, b, n in SHOTS:
        p, q = A[n]
        if n == "drop":                                         # the eyes follow the coin down
            out += [(a, *look(*p, "cut")), ("last+0.62", *look((-0.12, 0.58, 1.39), (-0.29, 1.03, 0.96), 32)), ("last+1.10", *look((-0.15, 0.66, 0.78), (-0.250, 1.01, 0.04), 34)), (b, *look(*q))]
        elif n == "lead":
            out += [(a, *look(*p, "cut")), ("nodog+0.55", *look((0.98, -0.40, 1.31), (1.82, 0.52, 0.26), 34)), ("nodog+1.45", *look((0.97, -0.32, 1.35), (2.05, 0.15, 1.10), 36)), (b, *look(*q))]
        elif n == "hook":                                       # the coin first, then the photograph
            out += [(a, *look(*p, "cut")), ("coin+0.05", *look((BX + 0.65, 1.12, 0.84), (BX + 0.603, 1.58, 0.615), 40)), ("a1_e-0.45", *look((BX + 0.82, 1.05, 1.13), (BX + 1.17, 2.09, 1.225), 35)), (b, *look(*q))]
        else:
            out += [(a, *look(*p, "cut")), (b, *look(*q))]
    return out


def build(st):
    import bpy
    import birch as BI
    import basso as M
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 5000
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives
    lp, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got, st.make = {}, dict(                                 # rooms and people are only made when a shot shows them
        kitchen=lambda: M.Cucina(m, sc), bed=lambda: M.Stanza(m, sc), stair=lambda: M.Scala(m), alley=lambda: M.Vico(m), shaft=lambda: M.Pozzo(m),
        wife=lambda: M.Moglie(m), girl=lambda: M.child(m, "sofi", 0.62, "jumper", "dk", "girl", m["red_"]), dog=lambda: M.dog(sc), donna=lambda: M.Donna(m), mu=lambda: M.Munaciello(m),
        hr=lambda: M.Braccio("hr", m, 1), hl=lambda: M.Braccio("hl", m, -1), coins=lambda: [M.Coin(m, f"n_coin{k}") for k in range(5)], shoe=lambda: M.shoe(m, None, "n_mine"), bowl=lambda: M.ciotola(m),
        cup=lambda: M.lathe("n_cup", [(0.0, 0.006), (0.030, 0.006), (0.040, 0.060), (0.043, 0.061), (0.034, 0.0), (0.0, 0.0)], m["white_"], None, (0, 0, 0), n=36, cap=False),
        glass=lambda: M.glass_(m, None, (0, 0, 0)), key=lambda: M.chiave(m), wet=lambda: M.Orme(m))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.says = {k: BI.words(EP["slug"], (k,)) for k in ("l1", "h1", "h2")}
    st.hero = V3((0, 0, 1.5))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transparent_max_bounces = 24
    calm()
    return sc


def calm():
    import bpy
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


SUNNY, PALE, GREY, MOON, WARM, WELL = (1.0, 0.90, 0.74), (0.90, 0.96, 1.0), (0.78, 0.86, 0.94), (0.52, 0.68, 1.0), (1.0, 0.86, 0.70), (0.26, 0.95, 0.82)


def animate(st, f):
    import bpy
    import birch as BI
    import basso as M
    import gloam as Z
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u, M4 = t - t0, f["cam"]
    k1 = u / (t1 - t0)
    CM, cam = M4.to_3x3(), M4.translation.copy()
    L, Dv = (lambda x, y, z: M4 @ V3((x, y, z))), (lambda x, y, z: CM @ V3((x, y, z)))    # noqa: E731
    at = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    blink = 1 - max(0.0, 1 - abs((t % 3.7) - 1.9) / 0.09)
    away = dict(kitchen=lambda q: q.set(False), bed=lambda q: q.set(False), stair=lambda q: q.set(False), alley=lambda q: q.set(False), shaft=lambda q: q.set(False), wife=lambda q: q.hide(), girl=lambda q: q.hide(),
                dog=lambda q: q.pose(0, -500, 0, eyes=0.0), donna=lambda q: q.hide(), mu=lambda q: q.hide(), hr=lambda q: q.place(), hl=lambda q: q.place(), coins=lambda q: [c.place() for c in q],
                wet=lambda q: q.set(), **{k: (lambda q: setattr(q, "matrix_world", M.FAR)) for k in ("shoe", "bowl", "cup", "glass", "key")})
    for k, q in st.got.items():
        away[k](q)

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            away[k](st.got[k])
            calm()
        return st.got[k]
    for a in st.area:
        a.data.energy = 0
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731

    def light(sun, col, d, amb, exp, lo=(0.62, 0.70, 0.72), hi=(0.20, 0.34, 0.52)):
        st.sky(lo, hi, 1.0), BI.mist(lo)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = sun, col, 0.012
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, st.sc.view_settings.exposure = amb, exp

    def day(g, room, exp=0.30):
        """A morning. g 0: sun on the wall; g 1: a grey one. room 0 kitchen, BX bedroom."""
        light(5.6 * (1 - g) ** 1.5, SUNNY, (0.80, -0.10, -0.52) if room == 0 else (0.80, 0.42, -0.50), 1.0, exp)
        c = tuple(a + (b - a) * g for a, b in zip((0.96, 0.96, 0.94), GREY))
        F(0, (room - 1.95, -0.05 if room == 0 else 0.20, 1.65), (room + 0.8, -0.1 if room == 0 else 1.2, 0.6), 1.0, 50 - 6 * g, c)
        F(1, (room + 0.3, -2.4 if room == 0 else -1.4, 2.55), (room + 0.3, 0.4 if room == 0 else 1.4, 0.8), 1.5, 26 - 8 * g, tuple(a + (b - a) * g for a, b in zip((1.0, 0.94, 0.86), PALE)))
        return dict(air=1.0 - 0.35 * g)

    def dark(room, exp=0.95):
        light(0.95, MOON, (0.80, -0.10, -0.52) if room == 0 else (0.80, 0.42, -0.50), 0.9, exp, (0.045, 0.072, 0.115), (0.012, 0.020, 0.045))
        return dict(air=0.10)
    hero = V3((0, 0, 1))
    mu = None

    def pinch(h, p, Fd, n, gap=0.0030, sh=(0.26, -0.42, -0.10), hint=None, k=1.0, LL=0.30):
        """My hand holds something thin between finger and thumb at p."""
        q = h.h
        Z.pinch(q, p, Fd, n, gap)
        key = (q.name if hasattr(q, "name") else id(q), round(gap, 4))
        R = G(V3((0, 0, 0)), V3(Fd), V3(n))
        h.place(G(V3(p) - R.to_3x3() @ Z._PIN[key][3], V3(Fd), V3(n)), L(*sh), hint or tuple(Dv(0.6 * h.s, -0.7, 0.2)), LL)

    if w in ("hook", "dawn", "shine", "night", "feet", "one", "two", "three", "photo", "push", "tenant", "key", "slip"):
        b = need("bed")
    if w in ("hook", "dawn"):
        if w == "hook":
            a = day(0.0, BX)
        else:                                                   # the light comes back
            k = ease(t, T("tip+1.85"), T("end-0.25"))
            a = day(0.0, BX)
            n = dark(BX)
            day(0.0, BX)
            for li in st.area[:2]:
                li.data.energy *= 0.05 + 0.95 * k
            st.sun.data.energy, st.sun.data.color = 0.95 + (5.6 - 0.95) * k, tuple(p + (q - p) * k for p, q in zip(MOON, SUNNY))
            st.amb.default_value, st.sc.view_settings.exposure = 0.35 + 0.65 * k, 0.75 + (0.30 - 0.75) * k
            a = dict(air=n["air"] + (a["air"] - n["air"]) * k)
        lf = path(t, (0.10, 0.0), (0.75, 1.0), (2.45, 1.0), (2.94, 0.96)) if w == "hook" else 0.0
        b.set(True, photo=5, lift=lf, dent=0.9, back=1.0, **a)
        c = need("coins")
        cp = V3((BX + 0.600, 1.545, b.TOP_ + 0.0145))
        c[0].place(tr(cp) @ rot(0.6, 4, "Z"))
        if w == "hook" or t > T("end-0.45"):                     # the end runs into the beginning
            h, tl = need("hr"), t if w == "hook" else t - T("end")
            h.set((0.30, 0.34, 0.38, 0.44), 0.62)
            q = V3((BX + 0.42 + 0.315 - 0.10 * lf, b.PY - 0.205 + 0.05 * lf, b.TOP_ + 0.046 + 0.20 * lf))
            come = path(tl, (-0.42, 0.0), (0.12, 1.0))
            p = q + V3((0.105, -0.035, -0.030)) + V3((0.30, -0.16, 0.08)) * (1 - come)
            Fd = V3((-0.92, 0.36, 0.10))
            h.place(G(p, Fd, V3((0.10, 0.02, 0.99))), V3((BX + 1.18, 0.98, 0.98)), (0.5, -0.3, -0.8), 0.32)
        hero = cp + V3((0, 0, 0.01))
        if w == "hook":
            k = ease(t, T("coin+0.15"), T("coin+0.62"))           # from the coin to the photograph
            q = V3((BX + b.FX, 2.09, 1.27))
            hero = cam + Dv(0, 0, -1) * (1 / ((1 - k) / max(0.2, -(M4.inverted() @ hero).z) + k / max(0.2, -(M4.inverted() @ q).z)))
            F(2, tuple(cam + V3((0.2, 0.3, 0.5))), tuple(cp), 0.4, 3.2 * lf, SUNNY)
    elif w == "shine":
        a = day(0.0, BX)
        b.set(True, photo=4, lift=0.0, dent=0.7, **a)
        c, h = need("coins"), need("hr")
        p = L(-0.026 + 0.003 * S(1.1 * t), -0.050 + 0.003 * S(0.9 * t), -0.30)
        tw = 0.55 * S(1.15 * (t - t0) - 0.5)
        n = Dv(S(tw), 0.10, C(tw))                              # the face of the coin turns to and fro
        cq = V3(n).to_track_quat("Z", "Y").to_matrix().to_4x4()
        c[0].place(tr(p) @ cq)
        h.set((0.45, 0.72, 0.82, 0.90), 0.8)
        pinch(h, p + Dv(0.0045, -0.0145, 0.0), Dv(-0.40, 0.86, -0.32), Dv(-0.38 + 0.4 * S(tw), 0.12, 0.92), 0.0030, (0.20, -0.42, -0.10))
        q = b.foto.root.matrix_world.translation.copy() if False else V3((BX + b.FX, 2.09, 1.27))
        k = ease(t, T("quiet-0.55"), T("quiet+0.10"))
        d0, d1 = 0.30, (q - cam).length
        hero = cam + Dv(0, 0, -1) * (1 / ((1 - k) / d0 + k / d1))
        F(2, tuple(cam + Dv(-0.25, 0.25, 0.15)), tuple(p), 0.25, 0.9, SUNNY)
    elif w == "alley":
        light(0.6, (1.0, 0.62, 0.40), (-0.75, -0.55, -0.22), 6.0, 0.55, (0.44, 0.38, 0.36), (0.12, 0.20, 0.31))
        need("alley").set(True, 1.0)
        hero = V3((VX - 1.7, 6.0, 4.6))
    elif w in ("family", "well", "latch", "pay", "bowl", "lead", "palm", "table", "hooks", "peek", "sill", "ask", "hood", "drop"):
        k = need("kitchen")
        if w == "family":
            a = day(0.05, 0)
            k.set(True, (0, 0), 0.0, t, dogbowl=False, **a)
            y, g, d = need("wife"), need("girl"), need("dog")
            ty = ease(t, T("wife-0.15"), T("wife+0.45"))
            y.pose(at(0.86, 0.78, 2.30 - 2.05 * ty), yaw=-0.25 * (1 - ty) - 0.05, nod=0.05, smile=0.10 + 0.34 * ty, lids=0.9 * blink, hands=(None, None))
            jp = abs(S(2 * PI * (t - T("girl")) / 0.62)) if t > T("girl-0.25") else 0.0
            g.stand(-0.34, -1.16, 0.30 + 0.10 * S(3 * t), z=0.075 * jp, head=0.12, nod=-0.05, face=dict(smile=0.62, lids=0.95 * blink, jaw=0.18 * jp), step=0.0)
            wag = S(2 * PI * 2.6 * t)
            d.pose(0.16, -1.22, -24 + 3 * wag, sit=1.0, s=0.50, look=(10 + 14 * ease(t, T("dog"), T("dog+0.3")), 24), eyes=0.0, jaw=0.30 + 0.16 * wag, t=t)
            c, h = need("cup"), need("hr")
            k_ = ease(t, T("me-0.30"), T("me+0.25"))
            p = L(0.085, -0.50 + 0.335 * k_, -0.46)
            up = Dv(0.02, 0.98, 0.18).normalized()
            Ms = V3(up).to_track_quat("Z", "Y").to_matrix().to_4x4()
            c.matrix_world = tr(p) @ Ms
            h.set((0.62, 0.66, 0.70, 0.74), 0.5)
            Fd, n = Dv(-0.88, 0.10, -0.46), Dv(-0.45, 0.02, 0.89)
            h.place(G(p + up * 0.032 - V3(Fd) * 0.085 - V3(n) * 0.040 + Dv(0, 0, 0.0), Fd, n) if k_ > 0 else None, L(0.30, -0.52, -0.10), tuple(Dv(0.5, -0.8, 0.1)), 0.30)
            hero = V3((0.2, -0.2, 1.0))
            F(2, tuple(cam + V3((0.0, 0.2, 0.5))), (0.0, -0.9, 0.7), 0.7, 9, WARM)
        elif w == "well":
            a = day(0.10, 0)
            br = max(0.0, S(2 * PI * (t - T("well-0.15")) / 1.35)) ** 0.7 if t > T("well-0.15") else 0.0
            k.set(True, (0.030 * br, 0.055 * br), 0.55 + 0.6 * br, t, dogbowl=True, **a)
            k.lo.data.energy *= 0.4
            hero = V3((-0.62, 1.76, 1.22))
        elif w in ("latch", "pay"):
            a = day(0.35, 0, 0.26)
            sh = 1 - ease(t, T("l1+0.05"), T("l1+0.85"))
            k.set(True, (0.0, 0.30 * sh if w == "latch" else 0.0), 0.7, t, dogbowl=True, **a)
            o = need("donna")
            jaw = BI.talk(st.says["l1"], t)
            X = at(0.02, 1.30, 0.36)
            if w == "latch":
                an = 1.95 * 0.30 * sh                             # her hand on the leaf she pushes shut
                hinge = V3((-0.294, 1.772, 0))
                q = hinge + V3((-C(an), -S(an), 0)) * 0.20 + V3((0, -0.060, 1.18))
                hd = G(q + V3((0.085, -0.085, -0.02)), V3((-0.72, 0.66, 0.22)), V3((0.45, 0.88, 0.0)))
                tn = ease(t, T("l1+0.55"), T("l1+1.10"))
                o.pose(X, yaw=-0.55 * (1 - tn), nod=0.06 - 0.04 * tn, lids=0.85 * blink, jaw=0.65 * jaw, smile=0.10, hands=(hd, None))
                hero = X @ V3((0, -0.10, 1.52))
            else:
                lookaway = path(t, (T("dont+0.35"), 0.0), (T("dont+0.75"), 1.0), (T("pay-0.95"), 1.0), (T("pay-0.55"), 0.0))
                sm = 0.32 * ease(t, T("pay-0.1"), T("pay+0.5"))
                o.pose(X, yaw=-0.18 * lookaway + 0.05, nod=0.03, lids=0.84 * blink, jaw=0.65 * jaw, smile=0.06 + sm, gaze=(-26 * lookaway, -4 * lookaway), hands=(None, None))
                hero = X @ V3((0, -0.10, 1.53))
            F(2, tuple(cam + V3((-0.55, 0.1, 0.35))), (0.0, 1.2, 1.45), 0.5, 7, PALE)
        elif w == "bowl":
            a = day(0.45, 0)
            k.set(True, dogbowl=False, **a)
            c = need("bowl")
            p = L(0.0, -0.118 + 0.004 * S(1.3 * t), -0.400)
            up = Dv(0.0, 0.80, 0.60).normalized()
            c.matrix_world = tr(p) @ V3(up).to_track_quat("Z", "Y").to_matrix().to_4x4()
            for s, nm in ((-1, "hl"), (1, "hr")):
                h = need(nm)
                h.set((0.50, 0.54, 0.58, 0.62), 0.30)
                Fd, n = Dv(-s * 0.42, 0.52, -0.74), Dv(-s * 0.86, 0.10, 0.42)
                h.place(G(p + Dv(s * 0.128, -0.030, 0.062), Fd, n), L(s * 0.27, -0.42, 0.02), tuple(Dv(s * 0.9, -0.5, 0.1)), 0.30)
            hero = p + up * 0.05 if t < T("nodog-0.80") else V3((1.7, 0.55, 0.05))
            q = ease(t, T("bowl+0.55"), T("bowl+1.10"))
            hero = cam + Dv(0, 0, -1) * (1 / ((1 - q) / 0.40 + q / 1.75))
            F(2, tuple(cam + V3((-0.25, 0.0, 0.35))), tuple(p), 0.4, 2.0, PALE)
        elif w == "lead":
            a = day(0.50, 0)
            k.set(True, dogbowl=True, **a)
            amp = 0.20 * math.exp(-max(0.0, t - T("nodog")) * 0.55)
            k.lead.rotation_euler = (amp * S(2 * PI * (t - T("nodog")) / 1.35), 0.0, 0.0)
            q = ease(t, T("nodog+0.55"), T("nodog+1.45"))
            hero = V3((1.78, 0.55, 0.05)).lerp(V3((2.05, 0.10, 1.2)), q)
            F(2, (0.9, 0.0, 2.1), (2.0, 0.2, 0.9), 0.8, 12, PALE)
        elif w == "palm":
            a = day(0.62, 0)
            k.set(True, dogbowl=True, **a)
            y = need("wife")
            sk = S(2 * PI * (t - T("whose+0.35")) / 0.85) * ease(t, T("whose+0.30"), T("whose+0.60")) * (1 - ease(t, T("whose+1.60"), T("whose+2.0")))
            y.pose(at(0.92, 0.86, -0.32), yaw=0.05 + 0.24 * sk, nod=0.10, smile=0.0, lids=0.8 * blink, hands=(None, None))
            h, s = need("hl"), need("shoe")
            p = L(-0.035, -0.075 + 0.004 * S(1.2 * t), -0.36)
            Fd, n = Dv(0.42, 0.44, -0.78), Dv(-0.06, 0.88, 0.46)
            R = G(V3((0, 0, 0)), Fd, n)
            h.set((0.20, 0.24, 0.28, 0.34), 0.20)
            Fn, nn = V3(Fd).normalized(), R.to_3x3() @ V3((0, -1, 0))
            h.place(G(p - Fn * 0.090 - nn * 0.032, Fd, n), L(-0.26, -0.46, 0.0), tuple(Dv(-0.6, -0.7, 0.2)), 0.30)
            Zs = nn
            Ys = (Dv(-0.78, 0.0, 0.62) - Zs * Dv(-0.78, 0.0, 0.62).dot(Zs)).normalized()
            Ms = Matrix((Ys.cross(Zs), Ys, Zs)).transposed().to_4x4()
            s.matrix_world = tr(p + nn * 0.004) @ Ms
            hero = p + nn * 0.03
            F(2, tuple(cam + V3((-0.45, 0.1, 0.45))), tuple(p), 0.45, 3.4, PALE)
        elif w == "table":
            a = day(0.80, 0)
            k.set(True, table="two", dogbowl=True, **a)
            g, h = need("glass"), need("hr")
            tab = V3((0.15 + 0.02, -0.42 - 0.24, 0.772))
            end = tab + V3((0.115, 0.135, 0.0))
            dn = path(t, (T("e2-0.15"), 0.0), (T("two+0.10"), 1.0))
            off = ease(t, T("two+0.25"), T("two+0.95"))
            p = end + V3((0.05, -0.12, 0.16)) * (1 - dn)
            g.matrix_world = tr(p)
            bpy.context.view_layer.update()
            for o in k.sets["two"].children_recursive:
                if o.name.startswith("n_glass") and (o.matrix_world.translation - end).length < 0.3 and o is st.__dict__.setdefault("tw", o):
                    o.hide_render = True
            h.set((0.58, 0.62, 0.66, 0.70), 0.62)
            Fd, n = V3((-0.62, 0.62, -0.34)), V3((-0.62, -0.40, 0.40))
            hd = p + V3((0, 0, 0.055)) + V3((0.10, -0.26, 0.10)) * off
            R = G(V3((0, 0, 0)), Fd, n)
            Fn, nn = Fd.normalized(), R.to_3x3() @ V3((0, -1, 0))
            h.place(G(hd - Fn * 0.088 - nn * 0.034, Fd, n) if off < 0.99 else None, L(0.30, -0.46, 0.0), (0.7, -0.2, -0.7), 0.32)
            hero = V3((0.17, -0.55, 0.78))
            F(2, (0.1, -1.2, 2.2), (0.15, -0.4, 0.8), 0.9, 10, PALE)
        elif w == "hooks":
            a = day(0.85, 0)
            k.set(True, table="two", dogbowl=True, **a)
            k.lead.rotation_euler = (0.02 * S(2 * t), 0, 0)
            hero = V3((2.06, 0.2, 1.4))
            F(2, (0.8, 0.2, 2.2), (2.1, 0.3, 1.3), 0.9, 15, PALE)
        elif w == "peek":
            a = dark(0, 1.0)
            br = 0.5 + 0.5 * S(2 * PI * (t - t0) / 1.3 - 1.2)
            k.set(True, (0.36 + 0.10 * br, 0.015), 2.2 + 1.2 * br, t, table="two", dogbowl=True, bar=False, **a)
            h = need("hr")
            h.set((0.22, 0.26, 0.30, 0.36), 0.30)
            g = V3((2.17, -0.700, 1.34))
            h.place(G(g + V3((0.10, -0.045, -0.04)), V3((-0.86, 0.10, 0.42)), V3((0.10, 0.98, 0.05))), L(0.34, -0.40, 0.15), (0.3, -0.5, -0.7), 0.30)
            hero = V3((-0.5, 1.7, 1.2))
            k.lo.data.energy = 5.0 + 5.0 * br
            F(0, (-2.0, -0.05, 1.7), (0.2, 0.4, 0.8), 1.0, 26, MOON), F(1, (1.0, -2.2, 2.6), (0.0, 0.6, 0.9), 1.4, 7, (0.45, 0.62, 0.95)), F(2, tuple(cam + V3((0.0, -0.1, 0.4))), tuple(g), 0.3, 1.3, MOON)
        elif w in ("sill", "ask", "hood"):
            a = dark(0, 0.95)
            op = path(t, (T("climb+1.30"), 0.05), (T("climb+1.95"), 1.0)) if w == "sill" else 1.0
            k.set(True, (op, op * 0.96), 1.7, t, table="two", dogbowl=True, bar=False, **a)
            mu = need("mu")
            if w == "sill":                                     # a hand on the marble, then the hood
                up = ease(t, T("climb+1.50"), T("g2-0.30"))
                X = at(-0.62, 2.21 - 0.06 * up, 0.0, 0.16 + 0.40 * up) @ Matrix.Scale(0.94, 4)
                I = X.inverted()
                hs = []
                for s, d in ((-1, 0.0), (1, 0.22)):
                    kk = ease(t, T("climb+1.50") + d, T("climb+1.80") + d)
                    p = V3((-0.62 + s * 0.155, 1.945 + 0.10 * (1 - kk), 0.876 - 0.18 * (1 - kk)))
                    hs.append((I @ p, (0.0, -0.98, 0.10 - 0.3 * kk), (0.0, -0.1, -1.0), ((0.30, 0.34, 0.38, 0.44), 0.2)))
                mu.pose(X, hands=tuple(hs), nod=0.30 - 0.10 * up, t=t, glow=1.0, lean=0.08)
                hero = V3((-0.62, 1.78, 1.02))
            elif w == "ask":
                tn = ease(t, T("g2+0.35"), T("g2+1.35"))
                X = at(-0.62, 1.745, 0.95 * (1 - tn) + 0.10 * tn, WZ0 := 0.842) @ Matrix.Scale(0.93, 4)
                mu.pose(X, nod=0.16, turn=0.30 * (1 - tn), t=t, glow=1.0, hands=(None, None), lean=0.05, sway=0.006 * S(2 * t))
                hero = mu.eye.copy()
            else:
                X = at(-0.62, 1.745, 0.10, 0.842) @ Matrix.Scale(0.93, 4)
                gv = ease(t, T("m1+0.05"), T("m1+0.95")) * (1 - ease(t, T("mine+0.45"), T("mine+1.25")))
                hd = ((-0.075, -0.150 - 0.075 * gv, 0.395 + 0.070 * gv), (0.16, -0.96, 0.10), (0.0, 0.10, 0.99), ((0.16, 0.20, 0.26, 0.34), 0.22))
                mu.pose(X, nod=0.17 - 0.10 * ease(t, T("mine-0.2"), T("mine+0.8")), t=t, glow=1.0 + 0.25 * ease(t, T("mine"), T("mine+0.5")), hands=(hd, None), lean=0.05, tilt=0.05 * S(0.9 * t))
                HM = mu.arm[0][0].root.matrix_world
                c = need("coins")
                c[0].place(HM @ tr((0.004, -0.0185, 0.052)) @ rot(PI / 2, 4, "X") @ rot(0.3, 4, "Z"))
                hero = mu.eye.lerp(HM.translation, 0.15)
            k.li.data.energy *= 0.85
            F(0, (-2.0, -0.05, 1.8), (-0.4, 1.4, 1.0), 1.0, 24, MOON), F(1, (0.9, -1.4, 2.4), (-0.6, 1.5, 1.0), 1.2, 11, (0.50, 0.66, 0.95))
            F(2, tuple(cam + V3((-0.55, 0.15, 0.30))), (-0.62, 1.70, 1.15), 0.4, 3.0 if w == "hood" else 5.0, MOON)
        else:                                                   # my hand is gone, the coin is not
            a = dark(0, 1.0)
            k.set(True, (0.0, 0.0), 0.0, t, table="none", dogbowl=True, **a)
            c = need("coins")[0]
            tg = T("last+0.52")
            q0 = V3((-0.285, 1.02, 0.985))
            if t < tg:
                h = need("hr")
                Fd, n = V3((-0.38, 0.86, -0.20)), V3((0.0, 0.22, 0.97))
                R = G(V3((0, 0, 0)), Fd, n)
                Fn, nn = Fd.normalized(), R.to_3x3() @ V3((0, -1, 0))
                h.set((0.22, 0.26, 0.30, 0.36), 0.22)
                h.place(G(q0 - Fn * 0.055 - nn * 0.024, Fd, n), L(0.26, -0.46, 0.02), tuple(Dv(0.7, -0.6, 0.1)), 0.30)
                c.place(tr(q0) @ V3(nn).to_track_quat("Z", "Y").to_matrix().to_4x4())
                pos = q0
            else:
                s = t - tg - 0.09
                R0, fall = M.Coin.R, 0.44
                if s < 0:
                    pos, Ro = q0, Matrix()
                elif s < fall:
                    pos, Ro = V3((q0.x, q0.y, q0.z + (0.02 - q0.z) * (s / fall) ** 2)), rot(9.0 * s, 4, "X")
                elif s < fall + 0.24:
                    v = (s - fall) / 0.24
                    pos, Ro = V3((q0.x + 0.035 * v, q0.y - 0.02 * v, 0.02 + 0.075 * 4 * v * (1 - v))), rot(9.0 * fall + 11 * (s - fall), 4, "X")
                else:                                           # it spins on its edge and lies down
                    v = s - fall - 0.24
                    ti = PI / 2 * (1 - min(1.0, v / 0.62) ** 1.4)
                    pos = V3((q0.x + 0.035, q0.y - 0.02, max(0.0022, S(ti) * R0)))
                    Ro = rot(20 * v ** 0.9 + 1.2, 4, "Z") @ rot(ti, 4, "X")
                    if v >= 0.62:
                        Ro = rot(20 * 0.62 ** 0.9 + 1.2, 4, "Z")
                c.place(tr(pos) @ Ro)
            hero = V3(pos)
            F(0, (-1.6, 0.4, 1.9), tuple(pos), 0.6, 20, MOON), F(1, tuple(cam + V3((0.35, -0.1, 0.45))), tuple(pos), 0.4, 6.5, (0.92, 0.88, 0.82))
    elif w == "night":
        a = dark(BX, 1.05)
        b.set(True, photo=4, door=0.30 + 0.25 * ease(t, T("c1+0.35"), T("c1+1.5")), me=1.0, her=1.0, back=0.0, dent=1.0, **a)
        F(0, (BX - 1.95, 0.2, 1.7), (BX + 0.4, -0.6, 0.6), 1.0, 34, MOON), F(1, (BX + 0.2, -3.6, 1.6), (BX + 0.55, -2.4, 0.5), 0.6, 5 + 14 * ease(t, T("c1+0.5"), T("c1+1.6")), WELL), F(2, (BX + 1.2, 1.5, 2.4), (BX + 0.4, 0.0, 0.7), 1.0, 5, MOON)
        hero = V3((BX + 0.54, -2.4, 1.0))
    elif w == "feet":
        a = dark(BX, 1.0)
        b.set(True, photo=4, door=0.6, me=1.0, her=1.0, back=0.0, dent=1.0, **a)
        mu = need("mu")
        y = -0.24 + 0.40 * (t - t0)
        mu.pose(at(BX + 1.18, y, PI), step=0.40 * (t - t0) + 0.02, t=t, nod=0.05, hem=0.085, sway=0.012 * S(2 * PI * (t - t0) * 0.40 / 0.26))
        spots = []
        for i in range(12):                                     # what he leaves behind on the tiles
            yy = -0.60 + 0.13 * i
            if yy < y - 0.10:
                spots.append((BX + 1.18 + (0.060 if i % 2 else -0.060), yy, PI + (0.12 if i % 2 else -0.12)))
        need("wet").set(spots)
        hero = V3((BX + 1.16, y - 0.06, 0.05))
        F(0, (BX + 1.95, 0.9, 0.9), (BX + 1.1, 0.2, 0.05), 0.5, 9, MOON), F(1, (BX + 1.50, y + 0.70, 0.40), (BX + 1.18, y - 0.05, 0.05), 0.25, 3.0, (0.80, 0.90, 1.0)), F(2, (BX - 1.95, 0.2, 1.7), (BX + 1.4, 0.2, 0.0), 1.0, 22, MOON)
    elif w in ("one", "two"):
        g = 0.12 if w == "one" else 0.50
        a = day(g, BX)
        b.set(True, photo=3 if w == "one" else 2, dent=0.8, dent2=0.7, **a)
        c, h = need("coins"), need("hr")
        z = b.tz + 0.0015
        rest = [(1.150, 1.690, 0.0, 0.4), (1.182, 1.676, 0.0, 1.9), (1.166, 1.708, 0.0026, 3.0)]
        n = 1 if w == "one" else 2                              # one more than he counts
        for i in range(n):
            x, y, dz, r = rest[i]
            c[i].place(tr((BX + x, y, z + dz)) @ rot(r, 4, "Z"))
        x, y, dz, r = rest[n]
        end = V3((BX + x, y, z + dz))
        td = T("one") if w == "one" else T("d1+0.55")
        dn, off = path(t, (td - 0.75, 0.0), (td, 1.0)), ease(t, td + 0.10, td + 0.75)
        p = end + V3((0.05, -0.13, 0.12)) * (1 - dn)
        tl = 0.5 * (1 - dn)
        c[n].place(tr(p) @ rot(tl, 4, "X") @ rot(r, 4, "Z"))
        hp = p + V3((0.0095, -0.0095, 0.002)) + V3((0.09, -0.17, 0.10)) * off
        h.set((0.45, 0.60, 0.70, 0.78), 0.8)
        if off < 0.98:
            pinch(h, hp, (-0.52, 0.52, -0.68), (-0.42, 0.50, -0.70), 0.0040 + 0.010 * ease(t, td, td + 0.12), (0.24, -0.34, 0.0))
        hero = end
        F(2, tuple(cam + V3((-0.35, 0.2, 0.35))), tuple(end), 0.35, 1.6 if w == "one" else 1.2, SUNNY if w == "one" else PALE)
    elif w == "stair":
        light(0.0, PALE, (0.2, -0.6, -0.7), 1.0, 0.30)
        need("stair").set(True)
        F(0, (SX, 3.9, 3.3), (SX, 0.3, 0.4), 1.0, 110, GREY), F(1, (SX - 0.3, -1.6, 2.1), (SX, 0.8, 0.5), 0.8, 17, (1.0, 0.95, 0.90))
        hero = V3((SX - 0.06, 0.76, 0.54))
    elif w == "three":
        a = day(0.80, BX)
        b.set(True, photo=2, dent=0.9, dent2=0.0, me=0.0, her=0.0, back=1.0, **a)
        c, h = need("coins"), need("hr")
        p = L(0.030, -0.030 + 0.003 * S(1.1 * t), -0.31)
        n = Dv(0.15 * S(1.3 * t), 0.35, 0.93)
        c[0].place(tr(p) @ V3(n).to_track_quat("Z", "Y").to_matrix().to_4x4())
        h.set((0.45, 0.66, 0.76, 0.84), 0.8)
        pinch(h, p + Dv(0.0045, -0.0145, 0.0), Dv(-0.40, 0.86, -0.32), Dv(-0.30, 0.12, 0.94), 0.0030, (0.24, -0.44, -0.10))
        k = ease(t, T("e1+0.55"), T("e1+1.05"))
        q = V3((BX - 0.42, 1.60, 0.62))
        hero = cam + Dv(0, 0, -1) * (1 / ((1 - k) / 0.30 + k / (-(M4.inverted() @ q).z)))
        F(2, tuple(cam + Dv(-0.25, 0.3, 0.2)), tuple(p), 0.25, 0.9, PALE)
    elif w in ("photo", "push"):
        a = day(0.85, BX, 0.34)
        b.set(True, photo=1, dent=0.9, back=1.0, **a)
        c = need("coins")
        for i, (x, y, dz, r) in enumerate(((1.150, 1.690, 0.0, 0.4), (1.182, 1.676, 0.0, 1.9), (1.166, 1.708, 0.0026, 3.0), (1.176, 1.690, 0.0052, 0.9))):
            c[i].place(tr((BX + x, y, b.tz + 0.0015 + dz)) @ rot(r, 4, "Z"))
        hero = V3((BX + b.FX, 2.09, 1.27))
        F(2, (BX + 0.35, 0.9, 1.9), tuple(hero), 0.7, 7, PALE)
    elif w == "shaft":
        light(0.0, MOON, (0, 0, -1), 0.7, 0.85, (0.02, 0.03, 0.04), (0.01, 0.015, 0.02))
        need("shaft").set(True, t, 1.0)
        mu = need("mu")
        r = 0.62 * (t - t0)
        ph = 2 * PI * (t - t0) / 0.90
        z = -2.35 + r + 0.035 * S(2 * ph)
        X = tr((WX + 0.02 + 0.03 * S(ph), 0.02, z)) @ rot(0.10 * S(ph), 4, "Y")
        hs = []
        for s, p in ((-1, 0.0), (1, PI)):
            q = 0.5 + 0.5 * S(ph + p)
            hs.append(((s * 0.335, -0.02, 0.50 + 0.26 * q), (s * 0.80, 0.0, 0.60), (s * 0.55, 0.1, -0.83), ((0.55, 0.6, 0.65, 0.7), 0.3)))
        mu.pose(X, nod=-0.95, lean=0.0, step=0.13 * ph / PI + 0.03, hands=tuple(hs), t=t, glow=1.0)
        hero = X @ V3((0, 0, 0.62))
        F(0, (WX - 0.2, -0.35, 0.8), (WX, 0, -1.6), 0.4, 11.0, MOON), F(1, (WX + 0.38, -0.38, -1.2), (WX, 0, -1.7), 0.15, 2.4, WELL)
    elif w in ("tenant", "key"):
        a = day(0.22, BX, 0.30)
        b.set(True, photo=0, bare=True, crate=True, **a)
        o = need("donna")
        jaw = BI.talk(st.says["h1"] + st.says["h2"], t)
        X = at(BX + 1.50, 1.36, -0.26 if w == "tenant" else -0.32)
        if w == "tenant":                                       # she dusts the frame with a cloth, turns round
            tn = ease(t, T("h1+0.55"), T("h1+1.25"))
            wp = 0.03 * S(2 * PI * t / 0.7) * (1 - tn)
            q = V3((BX + 1.385 + wp, 1.945, 1.375)).lerp(V3((BX + 1.33, 1.20, 1.02)), tn)
            o.pose(at(BX + 1.52, 1.42, -0.26 - 1.75 * (1 - tn)), yaw=0.05 + 0.10 * S(2 * PI * (t - T("was")) / 1.1) * ease(t, T("was"), T("was+0.2")) * (1 - ease(t, T("was+0.9"), T("was+1.2"))), nod=0.02, lids=0.85 * blink, jaw=0.65 * jaw, smile=0.05, hands=(None, None))
            hero = V3((BX + 1.46, 1.33, 1.52))
        else:
            gv = ease(t, T("likes+0.10"), T("likes+0.95"))
            I = X
            hd = X @ G(V3((-0.22 - 0.09 * gv, -0.24 - 0.12 * gv, 0.98 + 0.30 * gv)), V3((0.16, -0.90, 0.40)), V3((0.50, 0.42, -0.76)))
            o.g.hands[0].set((0.62, 1.10, 1.15, 1.18), 0.75)
            o.pose(X, yaw=0.06, nod=0.02 + 0.05 * gv, lids=0.85 * blink, jaw=0.65 * jaw, smile=0.05 + 0.36 * ease(t, T("leaves"), T("leaves+0.8")), hands=(hd, None))
            y_ = need("key")
            sw = 0.16 * math.exp(-max(0.0, t - T("likes+0.9")) * 0.5) * S(2 * PI * (t - T("likes+0.9")) / 0.95)
            y_.matrix_world = tr(hd @ V3((0.012, -0.040, 0.086))) @ rot(-0.32 + 0.3 * sw, 4, "Z") @ rot(sw, 4, "Y") @ Matrix.Scale(1.4, 4)
            hero = (X @ V3((0, -0.10, 1.53))).lerp(hd.translation, 0.35 * gv)
        F(2, tuple(cam + V3((-0.5, 0.35, 0.35))), (BX + 1.45, 1.35, 1.45), 0.5, 7.5, PALE)
    else:                                                       # slip: how it comes there
        a = dark(BX, 0.92)
        go = path(t, (T("tip-0.15"), 0.0), (T("tip+0.70"), 1.0), (T("tip+0.95"), 1.0), (T("tip+1.75"), 0.05))
        b.set(True, photo=0, lift=0.34 * ease(go, 0.25, 0.95), dent=0.9, dent2=0.0, back=1.0, **a)
        mu = need("mu")
        X = at(BX + 1.17, 1.30, -2.05)
        I = X.inverted()
        p = V3((BX + 0.885 - 0.203 * go, 1.400 + 0.113 * go, b.TOP_ + 0.056 - 0.022 * go))
        Fd, n = V3((-0.93, 0.36, -0.06)), V3((0.02, -0.10, -0.99))
        rI = I.to_3x3()
        mu.pose(X, hands=((I @ p, tuple(rI @ Fd), tuple(rI @ n), ((0.24, 0.40, 0.46, 0.52), 0.55)), None), nod=0.30, turn=0.30, lean=0.16, t=t, glow=1.15)
        c = need("coins")[0]
        put = V3((BX + 0.600, 1.545, b.TOP_ + 0.0145))
        q = p + Fd.normalized() * 0.088 + V3((0, 0, -0.012))
        c.place(tr(q if t < T("tip+0.82") else put) @ rot(0.6, 4, "Z"))
        hero = V3((BX + 0.86, 1.42, 0.62))
        F(0, (BX - 1.95, 0.2, 1.75), (BX + 0.6, 1.5, 0.6), 1.0, 30, MOON), F(1, tuple(mu.eye + V3((-0.05, 0.0, 0.02))), (BX + 0.66, 1.5, 0.56), 0.12, 0.7, WELL), F(2, (BX + 0.35, 0.75, 1.55), (BX + 1.10, 1.30, 0.65), 0.35, 6.0, MOON)
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * {"shine": 2.6, "alley": 4.0, "family": 1.6, "feet": 1.6, "one": 2.2, "two": 2.2, "bowl": 1.8, "palm": 1.7, "three": 2.0, "push": 2.0, "hood": 1.5, "slip": 1.5, "drop": 1.4, "stair": 1.3}.get(w, 1.0)
    bpy.context.view_layer.update()
    d.focus_distance = focus(st, f)


def focus(st, f):
    from mathutils import Vector as V3
    return max(0.12, -(f["cam"].inverted() @ V3(st.hero)).z)


def movers(st):
    import basso as M
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    g = st.got
    d = dict(monk=g["mu"].objs(), wife=g["wife"].parts(), girl=[o for o in M.fam(g["girl"].g.root) if o.type != "EMPTY"], hound=[g["dog"].ob], landlady=g["donna"].parts(), my=g["hr"].objs() + g["hl"].objs(),
             coin=[c.o for c in g["coins"]], shoe=mesh(g["shoe"]), bowl=mesh(g["bowl"]), key=mesh(g["key"]))
    return d, ("n_ch", "n_seat", "n_plate", "n_glass")


PAIRS = [("wife", "girl"), ("wife", "hound"), ("girl", "hound"), ("my", "shoe"), ("my", "bowl")]
BLACK = []

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
CAPS = [("a2-0.15", "b1-0.15", 1660), ("wife-0.15", "b2-0.15", 420), ("c3-0.15", "nodog-0.30", 640), ("whose-0.30", "e1-0.15", 1590), ("e2-0.15", "alone-0.30", 1650), ("g2-0.15", "m1-0.15", 1640), ("h1-0.15", "h2-0.15", 420), ("h2-0.15", "tip-0.15", 1660)]


def one(name, at, long, vol, hit=0.0, **k):
    """One sound; `hit` is where in the file its first strike lies, so that `at` is what the eye sees."""
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(name, at, to, vol, **k):
    return (name, at, to, vol, dict(dict(loop=False, fade=0.5, fadein=0.002), **k))


MIX = [
    # the coin: a full house next door, the whole tune
    ("vico_day", "0", "b1-0.15", 0.13, LOOP), tune("mando5", "0", "quiet-0.10", 0.24, fade=0.35), ("dog_home", "0", "quiet-0.15", 0.07, dict(fade=0.2, fadein=0.03, lp=1500)),
    one("sheet_throw", "0.20", 1.1, 0.20, fade=0.4), one("coin_slide", "a2-0.12", 0.8, 0.34), ("kitchen_clock", "quiet-0.05", "b1-0.15", 0.20, LOOP),
    # who lives here
    ("vico_day", "b1-0.15", "wife-0.15", 0.30, dict(fade=0.05, fadein=0.03, start=4.4)), tune("mando4", "b1-0.10", "well-0.30", 0.22, fade=0.6),
    ("vico_day", "wife-0.15", "l1-0.15", 0.11, LOOP), ("wife_hum", "wife-0.10", "b2+0.10", 0.20, dict(loop=False, fade=0.3, fadein=0.05, start=0.35)), ("dog_home", "wife-0.10", "b2-0.15", 0.17, dict(fade=0.10, fadein=0.03)),
    ("girl_giggle", "girl-0.20", "girl+1.75", 0.20, dict(loop=False, fade=0.3, fadein=0.03, start=0.72)), one("cup_down", "b2-0.35", 0.4, 0.0),
    ("well_breath", "well-0.45", "l1-0.15", 0.34, dict(loop=False, fade=0.2, fadein=0.3)),
    # the landlady
    ("well_breath", "l1-0.15", "l1+0.85", 0.24, dict(loop=False, fade=0.12, fadein=0.02, start=2.2)), one("hatch_shut", "l1+0.05", 1.8, 0.46, 0.04), ("vico_day", "l1-0.15", "c1-0.15", 0.09, LOOP), ("slow_drips", "l1+0.95", "c1-0.15", 0.10, LOOP),
    # the first night
    ("well_breath", "c1-0.15", "c2-0.15", 0.24, LOOP), ("buckle_hall", "c1-0.05", "walk-0.12", 0.44, dict(loop=False, fade=0.06, fadein=0.01)), ("buckle_walk", "walk-0.15", "c2-0.15", 0.58, dict(loop=False, fade=0.05, fadein=0.002, start=0.10)),
    # one coin
    ("vico_day", "c2-0.15", "c3-0.15", 0.10, LOOP), one("coin_wood", "one", 1.0, 0.56, 0.02), tune("mando3", "one+0.35", "c3+0.40", 0.21), ("wife_hum", "c2-0.10", "c3-0.20", 0.07, dict(loop=False, fade=0.4, fadein=0.2, lp=1300)),
    # the bowl; the lead
    ("vico_day", "c3-0.15", "d1-0.15", 0.08, LOOP), one("kibble", "bowl-0.35", 1.5, 0.34), ("wife_hum", "c3-0.15", "nodog-0.55", 0.10, dict(loop=False, fade=0.5, fadein=0.05, start=2.6, lp=2400)),
    one("lead_swing", "nodog+0.42", 2.6, 0.40, 0.05, fade=0.4), ("kitchen_clock", "nodog-0.30", "d1-0.15", 0.17, LOOP),
    # the second coin; the shoe
    one("coin_pile", "d1+0.55", 1.1, 0.56, 0.02), tune("mando2", "d1-0.10", "shoe+0.15", 0.21, fade=0.6), ("slow_drips", "d2-0.15", "whose-0.30", 0.14, LOOP), one("wet_steps", "d2-0.05", 1.6, 0.10, fade=0.5, lp=1400),
    ("kitchen_clock", "whose-0.30", "e1-0.15", 0.17, LOOP), ("vico_day", "whose-0.30", "e1-0.15", 0.06, LOOP),
    # the third; a table for two; five hooks
    tune("mando1", "e1-0.10", "alone+0.30", 0.22, fade=1.2), one("coin_slide", "e1+0.05", 0.8, 0.22), ("kitchen_clock", "e1-0.15", "g1-0.15", 0.22, LOOP), one("cup_down", "two+0.10", 0.9, 0.34),
    # the photograph
    ("well_breath", "f1-0.15", "g1-0.15", 0.13, LOOP), one("breath_in", "arm-0.75", 1.8, 0.10, fadein=0.3),
    # the night he looked
    ("well_breath", "g1-0.15", "climb-0.10", 0.36, dict(loop=False, fade=0.06, fadein=0.05, start=2.1)), one("latch_door", "g1-0.10", 1.2, 0.0), ("climb_well", "climb-0.10", "climb+1.35", 0.62, dict(loop=False, fade=0.06, fadein=0.005)), ("well_breath", "climb-0.10", "climb+1.35", 0.30, LOOP),
    ("hatch_open", "climb+1.25", "g2+0.50", 0.50, dict(loop=False, fade=0.4, fadein=0.03, start=0.20)), one("buckle_walk", "climb+1.80", 0.30, 0.36, 0.02, fade=0.05), one("buckle_walk", "climb+2.15", 0.30, 0.30, 0.02, fade=0.05, start=0.65),
    ("well_breath", "climb+1.35", "last-0.15", 0.30, LOOP), one("wool_coat", "g2+0.35", 1.3, 0.20), one("coin_slide", "m1+0.45", 0.8, 0.20),
    # the hand
    ("kitchen_clock", "last-0.15", "h1-0.15", 0.15, LOOP), one("hand_gone", "last+0.52", 1.1, 0.62, 0.30, fade=0.3), one("coin_tiles", "last+1.05", 0.98, 0.70, 0.02, fade=0.10),
    # to let
    ("vico_day", "h1-0.15", "tip-0.15", 0.17, LOOP), ("coin_tiles", "h1-0.15", "h1+0.60", 0.10, dict(loop=False, fade=0.4, fadein=0.05, start=1.10, lp=2500)), one("lead_swing", "likes+0.80", 2.4, 0.26, 0.05, fade=0.5), tune("mando1", "h2-0.05", "tip-0.10", 0.10, fade=0.6),
    # how it comes there; and it is morning
    ("well_breath", "tip-0.15", "tip+1.75", 0.26, dict(fade=0.15, fadein=0.03)), one("slip_linen", "tip-0.05", 1.85, 0.42, 0.05), ("vico_day", "tip+1.75", "end", 0.13, dict(fade=0.05, fadein=0.5, start=12.4)), ("dog_home", "tip+2.0", "end", 0.07, dict(fade=0.03, fadein=0.4, lp=1500)),
]
MIX = [q for q in MIX if q[3] > 0]
SOUND = dict(drone=[("0", 0.03), ("quiet", 0.22), ("b1-0.15", 0.03), ("well-0.4", 0.26), ("l1", 0.20), ("pay", 0.26), ("c1-0.15", 0.40), ("c2-0.15", 0.06), ("nodog-0.3", 0.30), ("d1", 0.14), ("d2-0.15", 0.26), ("whose-0.3", 0.32), ("e1", 0.20),
                    ("alone-0.3", 0.34), ("f1", 0.30), ("arm", 0.46), ("g1-0.15", 0.42), ("climb", 0.52), ("g2", 0.40), ("mine", 0.52), ("last-0.15", 0.30), ("last+0.52", 0.44), ("h1-0.15", 0.14), ("likes", 0.24), ("tip-0.15", 0.38), ("tip+1.75", 0.03)],
             booms=[("walk-0.15", 0.30), ("nodog-0.25", 0.20), ("nobody-0.05", 0.34), ("climb+1.35", 0.36), ("mine-0.05", 0.42), ("tip-0.12", 0.24)], heart=[("g1-0.15", "climb+1.30")], sting=[])
EP = dict(
    slug="coin", look="vico", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=[],
    spoken={},
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="Every morning, there's a gold coin under my pillow.", pre=0.50, post=0.45, marks={"coin": "gold"}),
        dict(id="a2", text="And every morning, my house gets a little quieter.", post=0.75, marks={"quiet": "quieter"}),
        dict(id="b1", text="It's an old apartment in Naples. ... There's my wife, my daughter, the dog, and me.", post=0.45, marks={"wife": "wife", "girl": "daughter", "dog": "dog", "me": "me"}),
        dict(id="b2", text="And there's a well in the kitchen wall.", post=0.45, marks={"well": "well"}),
        dict(id="l1", voice="donna", text="At night, you'll hear little buckles. ... Don't look. ... He only comes to pay.", post=0.60, marks={"buckles": "buckles", "dont": "Don't", "pay": "pay"}),
        dict(id="c1", text="The first night, I heard them.", post=0.10),
        dict(id="walk", hold=2.3),
        dict(id="c2", text="In the morning, one coin. ... Real gold.", post=0.55, marks={"one": "one", "real": "Real"}),
        dict(id="c3", text="I was standing in the kitchen with a bowl of dog food. ... We don't have a dog.", post=0.85, marks={"bowl": "bowl", "nodog": "We"}),
        dict(id="d1", text="The second coin.", post=0.45),
        dict(id="d2", text="There was a red shoe on the stairs. A small one. ... I don't know whose it is.", post=0.85, marks={"shoe": "red", "whose": "I"}),
        dict(id="e1", text="The third coin.", post=0.45, gain=0.80),
        dict(id="e2", text="I'd set the table for two. ... I don't know why. ... I've always lived alone.", post=0.90, marks={"two": "two", "why": "I", "alone": "I've"}),
        dict(id="f1", text="Then I saw the photo next to my bed. ... That's me, at the beach. ... With my arm around nobody.", post=1.00, marks={"photo": "photo", "thats": "That's", "arm": "arm", "nobody": "nobody"}),
        dict(id="g1", text="So the next night, I looked.", post=0.10, marks={"looked": "looked"}),
        dict(id="climb", hold=2.6),
        dict(id="g2", text="I asked him what he was buying.", post=0.55),
        dict(id="m1", voice="monk", text="If you have to ask ... it's already mine.", post=1.00, marks={"mine": "it's"}),
        dict(id="last", hold=2.0),
        dict(id="h1", voice="donna", text="The last tenant? ... There was no last tenant.", post=0.65, marks={"was": "There"}),
        dict(id="h2", voice="donna", text="But if he likes you ... he leaves you a little something.", post=0.70, marks={"likes": "likes", "leaves": "leaves"}),
        dict(id="tip", hold=3.0),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

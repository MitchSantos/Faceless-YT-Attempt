"""Nightmare Minutes EP68, told: Once a Year My City Wears Masks (after the Nain Rouge of Detroit). No gore.
Clue for the eyes: my brother has yellow boots, one blue and one green mitten and a string that holds his mask. The hand I bring home has none of that."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

RX, GX = 160.0, 80.0                                            # the front room, the field
PACE = 1.08                                                     # metres a second behind the drums
BEAT = 0.537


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


SHOTS = (("0", "b1-0.35", "hook"), ("b1-0.35", "b2-0.30", "grow"), ("b2-0.30", "b3-0.30", "lamps"), ("b3-0.30", "b4-0.45", "ice"), ("b4-0.45", "masks2-0.62", "drums"), ("masks2-0.62", "m1-0.42", "masks"),
         ("m1-0.42", "m2-0.35", "owl"), ("m2-0.35", "k1-0.20", "bro"), ("k1-0.20", "s1-0.25", "raah"), ("s1-0.25", "p1-0.35", "fan"), ("p1-0.35", "lost-0.95", "fill"), ("lost-0.95", "p2-0.30", "slip"),
         ("p2-0.30", "reached-0.40", "ten"), ("reached-0.40", "w1-0.35", "grab"), ("w1-0.35", "s2-0.25", "walk"), ("s2-0.25", "w2-0.35", "best"), ("w2-0.35", "h1-0.40", "word"), ("h1-0.40", "h2-0.25", "lock"),
         ("h2-0.25", "h3-0.35", "okay"), ("h3-0.35", "with-0.30", "window"), ("with-0.30", "r1-0.75", "dad"), ("r1-0.75", "end", "end"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T("end")


# ---------------------------------------------------------------- the cameras
def _camera():
    import dstage
    T = dstage.Clock(dict(slug="parade"))
    X = RX
    face = lambda x, y, z: ((x + 0.02, y - 0.74, z + 0.035), (x + 0.004, y, z - 0.012), 37)    # noqa: E731  a red face, the same in the first and the last picture
    h0 = T("w2") - 0.35
    wy = lambda t: 6.0 + PACE * (t - h0)    # noqa: E731  how far the two of them have come
    A = {
        "hook": (("0", *face(0, -0.06, 0.888)), ("0+0.70", *face(0, -0.06, 0.888)), ("masks+0.45", (0.24, -2.95, 1.46), (0.02, 0.6, 1.14), 27), ("1", (0.36, -3.85, 1.62), (0.03, 0.6, 1.24), 27)),
        "grow": (("0", (GX + 0.70, -4.35, 1.62), (GX + 0.05, 5.0, 2.05), 24), ("1", (GX + 0.52, -3.55, 1.50), (GX + 0.03, 5.0, 1.80), 25)),
        "lamps": (("0", (1.2, -4.2, 3.7), (-0.95, 5.2, 1.35), 26), ("1", (0.6, -2.6, 2.9), (-1.40, 3.0, 0.92), 36)),
        "ice": (("0", (-1.05, -2.15, 1.75), (-2.62, 1.2, 4.62), 36), ("sitting-0.35", (-1.25, -1.35, 2.75), (-2.62, 1.2, 4.80), 42), ("1", (-1.32, -1.05, 3.10), (-2.62, 1.2, 4.88), 45)),
        "drums": (("0", (0.55, -2.95, 0.62), (0.05, 0.6, 1.36), 24), ("1", (-0.30, -2.75, 0.60), (0.02, 0.6, 1.40), 24)),
        "masks": (("0", (2.75, 1.0, 1.80), (0.2, 1.45, 1.70), 30), ("1", (2.60, 1.5, 1.80), (0.2, 1.30, 1.70), 31)),
        "owl": (("0", (-0.05, -1.62, 1.30), (0.0, 0, 1.16), 36), ("1", (-0.02, -1.42, 1.30), (0.0, 0, 1.18), 36)),
        "bro": (("0", (0.30, -3.10, 1.16), (0.18, 0, 0.80), 36), ("be-0.30", (0.32, -2.95, 1.10), (0.22, 0, 0.77), 36), ("1", (0.45, -2.75, 0.95), (0.34, 0, 0.72), 34)),
        "raah": (("0", (0.10, -1.95, 0.46), (0.0, 0, 0.72), 29), ("1", (0.16, -1.72, 0.50), (0.0, 0, 0.74), 29)),
        "fan": (("0", (-1.55, -2.55, 0.98), (0.02, 0.05, 0.92), 31), ("1", (-1.40, -2.45, 0.96), (0.02, 0.05, 0.94), 32)),
        "fill": (("0", (1.55, -5.1, 3.15), (0.0, 0.2, 0.90), 28), ("1", (1.10, -4.4, 2.75), (0.02, 0.2, 0.88), 30)),
        "slip": (("0", (0.55, -1.62, 0.86), (0.26, -0.10, 0.64), 36), ("1", (0.50, -1.50, 0.84), (0.26, -0.10, 0.64), 37)),
        "ten": (("0", (0.10, -1.62, 1.36), (0.0, 0, 1.18), 33), ("1", (0.04, -1.42, 1.34), (0.0, 0, 1.19), 33)),
        "grab": (("0", (0.52, -1.50, 0.84), (0.26, -0.10, 0.64), 37), ("there-0.25", (0.48, -1.36, 0.80), (0.26, -0.10, 0.62), 44), ("1", (0.40, -1.05, 0.76), (0.25, -0.10, 0.615), 48)),
        "walk": (("0", (0.55, 0.6, 0.98), (0.05, 5.0, 1.02), 27), ("1", (0.45, 2.6, 0.94), (0.05, 7.6, 1.02), 27)),
        "best": (("0", (1.50, 3.10, 1.36), (-1.30, 7.6, 1.26), 33), ("1", (1.42, 3.80, 1.30), (-1.30, 7.9, 1.26), 35)),
        "word": (("0", (0.32, wy(h0) + 2.35, 0.94), (0.0, wy(h0), 0.86), 31), ("always-0.4", (0.18, wy(T("always") - 0.4) + 2.05, 0.90), (0.04, wy(T("always") - 0.4), 0.86), 33), ("1", (0.12, wy(T("h1") - 0.40) + 1.75, 0.88), (0.07, wy(T("h1") - 0.40), 0.85), 34)),
        "lock": (("0", (X + 0.05, -1.95, 1.22), (X - 0.92, 1.3, 1.04), 27), ("1", (X - 0.10, -1.70, 1.20), (X - 0.90, 1.3, 1.06), 28)),
        "okay": (("0", (X - 0.55, -0.62, 0.98), (X - 0.72, 0.62, 1.14), 34), ("1", (X - 0.57, -0.46, 0.98), (X - 0.72, 0.62, 1.15), 35)),
        "window": (("0", (X + 0.55, -1.75, 1.42), (X + 0.60, 2.4, 1.38), 26), ("1", (X + 0.60, -1.15, 1.44), (X + 0.64, 2.4, 1.36), 27)),
        "dad": (("0", (X + 0.64, 1.34, 1.42), (X + 0.60, 5.0, 1.36), 27), ("1", (X + 0.62, 1.66, 1.44), (X + 0.56, 5.0, 1.44), 31)),
        "end": (("0", (X + 0.10, 0.62, 1.20), (X - 0.02, -0.95, 0.80), 30), ("take-0.05", (X + 0.08, 0.36, 1.12), (X - 0.02, -0.95, 0.82), 31), ("tip+0.55", (X + 0.02 + 0.02, -0.95 - 0.045 + 0.74, 0.888 + 0.035), (X + 0.004, -0.95 - 0.045, 0.888 - 0.012), 37), ("1", (X + 0.02 + 0.02, -0.95 - 0.045 + 0.74, 0.888 + 0.035), (X + 0.004, -0.95 - 0.045, 0.888 - 0.012), 37)),
    }
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        for j, (s, p, q, ln) in enumerate(A[w]):
            s = t0 if s == "0" else t1 if s == "1" else t0 + float(s[2:]) if s.startswith("0+") else t0 + (t1 - t0) * float(s) if s[:2] == "0." else T(s)
            out.append((round(s, 4), *look(p, q, ln, *(("cut",) if j == 0 else ()))))
    return out


# ---------------------------------------------------------------- building
def build(st):
    import bpy
    import birch as BI
    import marche as M
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 1400
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives
    lp, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.all_mats()
    st.got = {}
    st.make = dict(street=lambda: M.Street(m, random.Random(3)), before=lambda: M.Before(m, random.Random(4)), home=lambda: M.Home(m, random.Random(4)), crowd=lambda: M.Crowd(m, 44), june=lambda: M.june(m), ol=lambda: M.Hooded(m, "ol", True, 0.62),
                   hi=lambda: M.Hooded(m, "hi", False, 0.62), flakes=lambda: M.CN.Snow(700, 4), breath=lambda: M.E.Puffs("br", 10, 0.5))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.glow = [M.BZ.lamp(f"glow{k}", "POINT", (1.0, 0.70, 0.36), 0.0, 0.14) for k in range(4)]
    st.says = {k: BI.words(EP["slug"], v) for k, v in dict(sis=("h2",), him=("r1",)).items()}
    st.hero = V3((0, 0, 1.0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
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


WARM, PALE, BLUE, LAMP, GOLD = (1.0, 0.86, 0.70), (0.88, 0.94, 1.0), (0.55, 0.72, 1.0), (1.0, 0.68, 0.36), (1.0, 0.70, 0.42)


def animate(st, f):
    import bpy
    import birch as BI
    import marche as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = f["cam"].translation.copy()
    at = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.9) - 2.1) / 0.10)    # noqa: E731  1 = shut
    away = dict(street=lambda q: q.set(False), before=lambda q: q.set(False), home=lambda q: q.set(False), crowd=lambda q: q.hide(), june=lambda q: q.hide(), ol=lambda q: q.hide(), hi=lambda q: q.hide(), flakes=lambda q: q.set(0.0), breath=lambda q: q.hide())
    for k, q in st.got.items():
        away[k](q)

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            away[k](st.got[k])
            calm()
        return st.got[k]
    for a in st.area + st.glow:
        a.data.energy = 0
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731

    def light(sun, col, d, amb, exp, lo, hi, mist, soft=0.03):
        st.sky(lo, hi, 1.0), BI.mist(mist)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = sun, col, soft
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, st.sc.view_settings.exposure = amb, exp
    day = lambda exp=0.25, amb=1.35, d=(0.24, 0.74, -0.62), sun=4.6: light(sun, (1.0, 0.88, 0.70), d, amb, exp, (0.60, 0.60, 0.55), (0.25, 0.36, 0.48), (0.56, 0.57, 0.54))    # noqa: E731
    late = lambda exp=0.22, amb=1.10, d=(0.10, -0.93, -0.30), sun=4.8: light(sun, (1.0, 0.62, 0.34), d, amb, exp, (0.86, 0.56, 0.32), (0.30, 0.34, 0.44), (0.66, 0.50, 0.38))    # noqa: E731
    dusk = lambda exp=0.55, amb=1.8, d=(0.42, 0.50, -0.66), sun=0.9: light(sun, (0.62, 0.74, 1.0), d, amb, exp, (0.130, 0.130, 0.170), (0.030, 0.045, 0.085), (0.085, 0.092, 0.125))    # noqa: E731
    night = lambda exp=0.85, amb=1.7, d=(0.42, 0.50, -0.66), sun=1.2: light(sun, (0.60, 0.74, 1.0), d, amb, exp, (0.050, 0.070, 0.105), (0.012, 0.019, 0.040), (0.045, 0.062, 0.090))    # noqa: E731
    hero, wide = V3((0, 0, 1)), 1.0

    def clasp(p, side, back=0.0, her=0.84, small=0.62):
        """Her hand and a small one in it. p: where they meet; side: from her to the small one (unit, in the plane); returns (hers, his)."""
        sd = V3(side).normalized()
        up = V3((0, 0, 1))
        fw = up.cross(sd)
        n = (sd * 0.55 + fw * 0.83).normalized()                # her palm looks back and towards him
        a = G(V3(p) - n * 0.017 + up * 0.082, (-up + sd * 0.22).normalized(), n)
        b = G(V3(p) + n * 0.014 + sd * 0.050 - up * 0.028, (-sd * 0.82 + up * 0.55).normalized(), (-n * 0.9 - up * 0.1).normalized())
        return a, b

    def grip(q, i, k=1.0, th=0.7):
        q.g.hands[i].set((0.55 * k, 0.62 * k, 0.70 * k, 0.78 * k), th * k)

    def people(rows, x, y, speed=PACE, first=0, gap=1.30, drums=0, a=0.0, skip=None):
        """A piece of the parade, coming towards -Y. x: the lanes."""
        c = need("crowd")
        n = len(x)
        for r in range(rows):
            for j in range(n):
                i = first + r * n + j
                if i >= c.many:
                    return c
                px, py = x[j] + 0.10 * S(2.3 * i), y + r * gap + 0.42 * (j % 2) + 0.10 * S(3.1 * i)
                if skip and skip(px, py - speed * u, i):
                    continue
                c.walk(i, at(px, py - speed * u, a), PACE * t if speed else 0.0, drum=r == 0 and j < drums)
        return c

    if w in ("hook", "lamps", "ice", "drums", "masks", "owl", "bro", "raah", "fan", "fill", "slip", "ten", "grab", "walk", "best", "word"):
        s_ = need("street")
        s_.set(True, w not in ("lamps", "ice"), 0.0, 0.0, 0.0)
        day()
    jf = lambda **k: dict(dict(lids=0.95 - 0.9 * blink(0.7), smile=0.30), **k)    # noqa: E731
    bob = lambda s, k=0.012: k * abs(S(PI * s / 0.31))    # noqa: E731
    # ------------------------------------------------------------ a red paper face, and then all the others
    if w == "hook":
        day(0.30, 1.4)
        q = need("ol")
        a = ease(t, T("masks") - 0.55, T("masks") + 0.15)
        q.stand(0, 0, 0, head=0.0, tilt=0.12 * ease(t, T("follow") - 0.1, T("follow") + 0.5), nod=0.0, face=dict(lids=0.95 - 0.95 * blink(1.55), gaze=(0, 1)), mask=True)
        j = need("june")
        j.stand(-0.62, 0.22, 0.05, head=0.5 * (1 - a), tilt=-0.10 * ease(t, T("follow"), T("follow") + 0.5), face=jf(), mask=True)
        c = need("crowd")
        spots = ((-1.36, 0.95, 0.10), (-0.40, 1.30, 0.05), (1.42, 0.90, -0.12), (-2.05, 1.85, 0.12), (-1.05, 2.25, 0.05), (0.02, 2.30, 0.0), (0.98, 2.10, -0.05), (1.95, 1.90, -0.12), (-1.65, 3.15, 0.0), (-0.55, 3.30, 0.0), (0.50, 3.20, 0.0), (1.50, 3.15, 0.0), (-2.4, 4.2, 0), (-1.2, 4.3, 0), (0.0, 4.25, 0), (1.15, 4.2, 0), (2.3, 4.1, 0))
        for i, (x, y, r) in enumerate(spots):
            z = 0.09 * ((i * 7) % 5)
            b = ease(t, T("masks") - 0.10 + z, T("masks") + 0.22 + z)         # one after the other they turn to us
            g = ease(t, T("follow") - 0.05 + 0.5 * z, T("follow") + 0.55 + 0.5 * z)
            c.one(i, at(x, y, r), "s1" if i % 3 == 1 else "s0", turn=(1 - b) * (0.95 if i % 2 else -0.95) - r * b, tilt=0.13 * g * (1 if i % 2 else -1), nod=0.10 * (1 - b))
        c.one(20, at(0.60, 1.02, -0.05), "s0", turn=0.05, tilt=0.10 * ease(t, T("follow"), T("follow") + 0.6), head="bear", col=(0.120, 0.075, 0.045), s=1.03)
        k = 1 - ease(t, 0.7, 2.2)
        F(0, (-1.0, -2.2, 1.7), (0, 0, 0.9), 0.7, 9 + 9 * k, WARM), F(1, (1.5, -2.6, 2.2), (0, 0.8, 1.4), 1.0, 20, PALE)
        hero, wide = q.eye.lerp(V3((0, 0.2, 1)), 1 - k), 1.0 + 4.0 * (1 - k)
    # ------------------------------------------------------------ he was here before the streets were
    elif w == "grow":
        day(0.22, 1.25, (-0.55, 0.48, -0.60), 4.2)
        b = need("before")
        b.set(True, 1 - ease(t, T("before") - 0.42, T("streets") + 0.42) if t < T("streets") + 0.42 else 0.0)
        q = need("hi")
        q.stand(0, 0, 0, M=tr(b.seat - V3((0, 0, 0.405))) @ rot(PI, 4, "Z"), sit=1.0, head=0.10 * S(0.9 * t), nod=0.05, tilt=0.05 * S(0.7 * t + 1))
        for i, lg in enumerate(q.g.legs):
            lg.rotation_euler.x += 0.16 * S(2.4 * t + PI * i)
        hero, wide = b.seat + V3((0, 0, 0.35)), 5.0
    # ------------------------------------------------------------ and one by one the lights go out behind him
    elif w == "lamps":
        dusk(1.15, 2.1)
        L_ = []
        for i, (x, y, s) in enumerate(M.LAMPS):
            off = T("wrong") + (9, 1.10, 0.35, -0.35, -0.95)[i]
            tired = 0.75 + 0.25 * S(23 * t + i) if 0 < off - t < 0.45 else 1.0
            L_.append(2.3 * (1 - ease(t, off - 0.10, off)) * tired)
        s_.set(True, False, L_, 0.85, 0.0)
        for k, i in enumerate((0, 1, 2, 3)):
            x, y, s = M.LAMPS[i]
            st.glow[k].location, st.glow[k].data.energy = (x + s * 1.45, y, 4.12), (150 if i else 105) * L_[i] / 2.3
        q = need("hi")
        go = path(t, (t0, 0.0), (T("sees") - 0.35, 1.9))        # he comes along the middle of the road and stops under the last light
        se = ease(t, T("sees") - 0.15, T("sees") + 0.45)
        q.stand(-1.75, 3.5 - go, 0.05, step=go * 1.2, nod=-0.52 * se, head=0.42 * se, face=dict(lids=0.95, smile=0.35 + 0.4 * se, gaze=(4 * se, 8 * se)))
        F(0, (0.1, -1.6, 2.6), (-1.75, 3.5 - go, 0.7), 0.5, 46, LAMP)
        hero, wide = V3((-1.75, 3.5 - go, 0.7)), 2.0
    # ------------------------------------------------------------ the night before the big ice
    elif w == "ice":
        night()
        s_.set(True, False, [2.4, 2.2, 2.2, 2.2, 2.2], 0.8, path(t, (t0, 0.35), (t1, 1.0)), 0.0)
        x, y, s = M.LAMPS[0]
        st.glow[0].location, st.glow[0].data.energy = (x + 1.45, y, 4.12), 60
        st.glow[1].location, st.glow[1].data.energy = (M.LAMPS[1][0] - 1.45, M.LAMPS[1][1], 4.12), 60
        q = need("hi")
        k = ease(t, T("sitting") - 0.25, T("sitting") + 0.25)
        W_ = tr((x + 0.92, y - 0.035, 4.65 + 0.045 - 0.42)) @ rot(0.42, 4, "Z")
        wv = 0.26 * S(2 * PI * 1.25 * (t - T("sitting"))) * k
        sh = W_ @ V3((-0.095, 0, 0.775))
        rest = G(W_ @ V3((-0.150, -0.080, 0.450)), V3((-0.1, -0.5, -0.8)), V3((0.2, 0.3, -0.9)))
        wave = G(W_ @ V3((-0.250, -0.130, 0.985)), W_.to_3x3() @ V3((-0.15 + wv, -0.15, 0.97)), W_.to_3x3() @ V3((-0.05, -0.98, -0.15)))
        q.stand(0, 0, 0, M=W_, sit=1.0, nod=0.16 + 0.34 * k, head=-0.10 + 0.05 * S(0.8 * t), tilt=0.10 * k, hands=(rest.lerp(wave, k), G(W_ @ V3((0.150, -0.080, 0.450)), V3((0.1, -0.5, -0.8)), V3((-0.2, 0.3, -0.9)))), face=dict(lids=0.92 - 0.9 * blink(1.2), smile=0.35 + 0.35 * k, gaze=(0, -10 * k)))
        for i, lg in enumerate(q.g.legs):
            lg.rotation_euler.x += 0.55 + 0.20 * S(2.2 * t + PI * i)
        need("flakes").set(t, cam, (0.6, 0.2, -3.2), (7, 8, 8), 1.5)
        F(0, (-1.5, -0.9, 3.9), tuple(q.eye), 0.5, 40, LAMP), F(1, (-4.0, -0.7, 5.5), tuple(q.eye), 0.6, 30, BLUE)
        hero, wide = q.eye.copy(), 1.4
    # ------------------------------------------------------------ we chase him out
    elif w == "drums":
        day(0.28, 1.35, (0.10, -0.80, -0.52), 4.4)
        c = people(6, (-1.0, 0.0, 1.0, -2.0, 2.0), 0.55, 0.0, 0, 1.30, 3)
        for j in range(3):
            c.f[j]["h"].hide_render = c.f[j]["b"].hide_render = True
        ks = ("sun", "moon", "hare")
        for j, x in enumerate((-1.10, 0.0, 1.10)):              # three big drums in step
            y = 0.0 if j == 1 else 0.42
            c.walk(40 + j, at(x, y), 1.16 * (t / (2 * BEAT)), drum=True, turn=0.10 * S(1.4 * t + j), tilt=0.07 * S(PI * t / BEAT), head=ks[j], s=1.0)
        F(0, (-1.6, -3.2, 2.4), (0, 0.2, 1.4), 1.2, 74, WARM), F(1, (1.8, -2.8, 1.0), (0, 0.2, 1.2), 1.0, 40, PALE)
        hero, wide = V3((0, 0.0, 1.4)), 3.0
    elif w == "masks":
        day(0.42, 1.6, (0.05, 0.78, -0.62), 4.6)
        c = need("crowd")
        for i in range(14):                                     # they pass, and every one of them has a look at us
            lane = i % 2
            y = 0.35 + 0.86 * i * 0.62 - PACE * 1.15 * u + (0.0 if lane == 0 else 0.0)
            x = (0.95, -0.25)[lane]
            k = math.exp(-((y - 1.15) / 0.75) ** 2)
            c.walk(i + 3, at(x, y), PACE * 1.15 * t, turn=1.05 * k, tilt=0.10 * k * (1 if i % 3 else -1))
        for i in range(12):
            c.walk(18 + i, at(-1.75 - 0.9 * (i % 2), -2.0 + 0.85 * i - PACE * u), PACE * t)
        F(0, (3.4, -0.4, 2.6), (0.6, 1.2, 1.6), 1.2, 170, WARM), F(1, (3.2, 3.4, 2.0), (0.6, 1.2, 1.5), 1.0, 70, PALE)
        hero, wide = V3((0.95, 1.2, 1.75)), 1.8
    # ------------------------------------------------------------ an owl
    elif w == "owl":
        j = need("june")
        k = ease(t, T("owl") - 0.62, T("owl") - 0.06)
        people(4, (-2.2, -1.2, 1.2, 2.2), 1.7, PACE, 0, 1.4)
        j.stand(0, 0, 0, head=0.0, tilt=0.26 * ease(t, T("owl") + 0.12, T("owl") + 0.42), nod=0.10 * (1 - k) * 1.0, face=jf(smile=0.45, gaze=(0, -6 * (1 - k))), mask=True)
        N = j.owl.matrix_world.copy()
        P0 = tr((0.0, -0.262, 0.905)) @ rot(-0.55, 4, "X") @ Matrix.Scale(0.588, 4)
        O_ = P0.lerp(N, k)
        O_.translation = P0.translation.lerp(N.translation, k) + V3((0, -0.09 * S(PI * k), 0))
        hs = []
        dn = ease(t, T("owl") + 0.10, T("owl") + 0.55)
        for s in (-1, 1):
            e = O_ @ V3((s * 0.158, -0.015, -0.035))
            R_ = O_.to_3x3().normalized()
            hold = G(e + R_ @ V3((s * 0.022, 0.020, -0.105)), R_ @ V3((-s * 0.12, -0.20, 0.97)), R_ @ V3((-s * 0.96, -0.10, -0.15)))
            hs.append(hold.lerp(G(V3((s * 0.265, -0.03, 0.655)), V3((s * 0.05, -0.12, -1)), V3((-s, 0.1, 0))), dn))
        j.stand(0, 0, 0, head=0.0, tilt=0.26 * ease(t, T("owl") + 0.12, T("owl") + 0.42), nod=0.10 * (1 - k), hands=tuple(hs), hint=(0.85, 0.30, -0.50), face=jf(smile=0.45, gaze=(0, -6 * (1 - k))), mask=O_ if k < 1 else True)
        for h in j.g.hands:
            h.set((0.22, 0.26, 0.30, 0.34), 0.45)
        F(0, (-1.2, -1.7, 1.8), (0, 0, 1.15), 0.7, 17, WARM), F(1, (1.3, -1.5, 1.5), (0, 0, 1.1), 0.7, 9, PALE)
        hero, wide = j.eye.copy(), 1.3
    # ------------------------------------------------------------ and my brother
    elif w == "bro":
        people(4, (-2.3, -1.5, 1.7, 2.5), 1.9, PACE, 0, 1.4)
        a, b = T("hide"), T("be")
        jump = ease(t, b - 0.16, b + 0.20)
        peek = path(t, (T("brother") + 0.3, 0.0), (T("brother") + 0.75, 1.0), (a - 0.1, 1.0), (a + 0.25, 0.25), (b - 0.42, 0.25), (b - 0.17, 0.0))
        j = need("june")
        j.stand(0, 0, 0, head=path(t, (T("brother"), 0.0), (T("brother") + 0.45, 0.42), (b - 0.1, 0.42), (b + 0.3, 0.62)), nod=0.12, tilt=0.06, face=jf(), mask=True)
        q = need("ol")
        x, y = 0.10 + 0.13 * peek + 0.55 * jump, 0.52 - 0.72 * jump
        z = 0.17 * S(PI * min(1, max(0, (t - b + 0.16) / 0.36)))
        up = ease(t, b + 0.02, b + 0.22)
        hs = []
        for s in (-1, 1):
            lo = G(V3((x + s * 0.165, y - 0.05, 0.50 + z)), V3((s * 0.05, -0.15, -1)), V3((-s, 0.1, 0)))
            hi = G(V3((x + s * 0.270, y - 0.090, 1.00 + z + 0.012 * S(20 * t + s))), V3((s * 0.10, -0.40, 0.90)), V3((0, -0.92, -0.35)))
            hs.append(lo.lerp(hi, up))
        q.stand(x, y, 0.05 - 0.15 * jump, z=z, tilt=0.30 * peek, head=-0.05, hands=tuple(hs), hint=(0.9, 0.2, -0.3), face=dict(lids=0.95 - 0.9 * blink(0.2)), mask=True)
        F(0, (-1.3, -2.4, 1.8), (0.2, 0, 0.9), 0.8, 26, WARM), F(1, (1.8, -2.2, 1.6), (0.3, 0, 0.8), 0.8, 14, PALE)
        hero, wide = V3((0.2, y, 0.9)), 2.2
    elif w == "raah":
        people(5, (-2.3, -1.5, 1.5, 2.3), 1.6, PACE, 4, 1.35)
        q = need("ol")
        r1, r2 = T("raah"), T("scare")
        ro = ease(t, r1 - 0.05, r1 + 0.12) * (1 - ease(t, r1 + 0.62, r1 + 0.92))
        z = 0.0
        for h in (r1 - 0.02, r2 + 0.55, r2 + 1.10):             # one jump for the roar, one for every "did I?"
            z += (0.15 if h < r1 else 0.075) * S(PI * min(1, max(0, (t - h) / 0.30)))
        hs = []
        for s in (-1, 1):
            hi = G(V3((s * 0.265, -0.150, 0.99 + z + 0.02 * S(26 * t + s))), V3((s * 0.10, -0.60, 0.78)), V3((0, -0.80, -0.60)))
            hip = G(V3((s * 0.215, -0.120, 0.60 + z)), V3((-s * 0.35, -0.55, -0.75)), V3((-s * 0.60, 0.2, -0.6)))
            hs.append(hip.lerp(hi, ro))
        q.stand(0, -0.12 * ro, 0.0, z=z, lean=0.10 * ro, tilt=0.22 * ease(t, r2 - 0.05, r2 + 0.25) * C(3.6 * (t - r2)), head=0.10 * S(5 * t) * ro, nod=-0.10, hands=tuple(hs), hint=(0.9, 0.35, -0.3), face=dict(lids=1.05 - 0.9 * blink(0.6), gaze=(0, 2)), mask=True)
        F(0, (-0.9, -1.8, 1.4), (0, 0, 0.8), 0.6, 14, WARM), F(1, (1.2, -1.6, 0.9), (0, 0, 0.8), 0.6, 8, PALE)
        hero, wide = q.eye.copy(), 1.4
    elif w == "fan":
        people(4, (-2.4, 2.4, -3.0), 1.5, PACE, 6, 1.5)
        q = need("ol")
        q.stand(-0.34, 0.0, 1.25, nod=-0.28, head=0.0, hands=tuple(G(at(-0.34, 0, 1.25) @ V3((s * 0.175, -0.05, 0.545)), at(0, 0, 1.25).to_3x3() @ V3((-s * 0.55, -0.45, -0.62)), at(0, 0, 1.25).to_3x3() @ V3((-s * 0.5, 0.7, -0.3))) for s in (-1, 1)), hint=(0.95, 0.35, -0.1), face=dict(lids=0.95), mask=True)
        c = need("crowd")
        k = ease(t, t0 - 0.2, T("great") + 0.18)
        c.one(30, at(0.62, -0.06, -PI / 2 + 0.10), "bow", nod=-0.12 + 0.05 * S(8 * t) * k, tilt=0.08 * S(6 * t) * k, head="fish", s=0.98, col=(0.165, 0.140, 0.105))
        j = need("june")
        j.stand(-0.78, 0.52, 0.55, head=0.25, tilt=0.05, face=jf(), mask=True)
        F(0, (-1.2, -2.0, 1.9), (0, 0, 0.9), 0.7, 24, WARM), F(1, (1.6, -2.0, 1.6), (0.1, 0, 0.9), 0.7, 14, PALE)
        hero, wide = V3((-0.1, 0, 0.95)), 2.0
    # ------------------------------------------------------------ the street fills up
    elif w == "fill":
        j, q = need("june"), need("ol")
        a, b = clasp((0.05, -0.02, 0.60), (1, 0, 0))
        j.stand(-0.24, 0, 0.0, head=path(t, (t0, 0.0), (T("came") + 0.3, -0.6), (T("filled"), 0.5), (t1, 0.1)), hands=(None, a), face=jf(), mask=True)
        q.stand(0.31, 0.0, 0.0, head=0.3 * S(1.7 * t), nod=-0.12, hands=(b, None), face=dict(lids=0.95), mask=True)
        grip(j, 1), grip(q, 0)
        c = need("crowd")
        v = PACE * 1.10
        for i in range(36):                                     # on both sides and in front, with room for two in the middle
            lane = (-1.0, 1.15, -1.95, 2.10, -2.85, 3.0)[i % 6]
            r = i // 6
            y = 1.6 + 1.32 * r + 0.55 * (i % 2) - v * u + 0.12 * S(2.7 * i)
            close = math.exp(-((y - 0.0) / 1.3) ** 2) * 0.0
            c.walk(i, at(lane * (1 - close), y), v * t, drum=i % 6 in (0, 1) and r in (0, 2))
        F(0, (-1.6, -3.8, 3.4), (0, 0, 1.0), 1.0, 60, WARM)
        hero, wide = V3((0, 0, 1.0)), 3.0
    elif w in ("slip", "grab"):
        # her hand, held out behind her
        c = need("crowd")
        for i in range(8):                                      # coats, coats, coats
            c.walk(i + (0 if w == "slip" else 9), at((-1.05, 1.25, -1.9, 2.2)[i % 4], 0.9 + 1.0 * (i // 2) - 0.9 * u, 0.0), PACE * t)
        j = need("june")
        p = V3((0.235, -0.115, 0.655))
        if w == "slip":
            q = need("ol")
            k = ease(t, T("lost") - 0.10, T("lost") + 0.42)
            sx = 0.60 * k + 0.02 * S(9 * t) * (1 - k)
            a, b = clasp(p, (1, -0.10, 0))
            op = ease(t, T("lost") + 0.02, T("lost") + 0.25)
            reach = tr((0.05 * op * (1 - ease(t, T("lost") + 0.6, T("lost") + 0.9)), -0.02 * op, 0.02 * op))
            j.stand(-0.13, 0.05, PI - 0.25, head=-0.7 * op, hands=(reach @ a, None), hint=(0.6, 0.6, -0.4), face=jf(), mask=True)
            q.stand(0.60 + sx * 1.3, -0.12 + 0.10 * k, -PI / 2 + 0.35 * k, hands=(None, tr((sx, 0.02 * k, -0.03 * k)) @ b), hint=(0.6, 0.5, -0.5), face=dict(lids=0.95), mask=True)
            fist = path(t, (T("lost") + 0.02, 0.85), (T("lost") + 0.22, 0.05), (T("lost") + 0.60, 0.10), (T("lost") + 0.95, 0.75))
            grip(j, 0, fist, 0.6), grip(q, 1)
            x = path(t, (T("lost") + 0.18, 1.55), (T("lost") + 1.15, -1.75))       # and a coat goes by between us
            c.one(30, at(x, -0.78, -PI / 2), "w%d" % (int(t * 16 / 1.07) % 16), col=(0.050, 0.075, 0.110))
        else:
            q = need("hi")
            k = 1 - ease(t, T("there") - 0.36, T("there") - 0.02)
            a, b = clasp(p, (1, -0.10, 0))
            srch = 1 - ease(t, T("there") - 0.25, T("there"))
            g_ = tr((0.02 * srch * S(6.5 * t), 0.02 * srch * C(5 * t), 0.012 * srch * S(4.1 * t))) @ a
            j.stand(-0.13, 0.05, PI - 0.25, hands=(g_, None), hint=(0.6, 0.6, -0.4), face=jf(), mask=True)
            q.stand(0.60 + 0.42 * k, -0.12, -PI / 2, head=-0.55, nod=0.10, hands=(None, tr((0.40 * k, -0.02 * k, -0.02 * k)) @ b), hint=(0.6, 0.5, -0.5), face=dict(lids=0.9, smile=0.4))
            grip(j, 0, path(t, (T("there") - 0.08, 0.10), (T("there") + 0.22, 0.85)), 0.6), grip(q, 1, path(t, (T("there") - 0.15, 0.25), (T("there") + 0.16, 0.95)), 0.7)
        F(0, (0.9, -1.5, 1.5), tuple(p), 0.5, 11, WARM), F(1, (-0.5, -1.4, 0.7), tuple(p), 0.5, 5, PALE)
        hero, wide = p, 1.3
    elif w == "ten":
        j = need("june")
        n = (t - t0)
        hd = path(t, (t0, 0.0), (t0 + 0.35, -1.05), (t0 + 0.80, -1.05), (t0 + 1.15, 1.10), (t0 + 1.55, 1.10), (t0 + 1.90, -0.45), (t1, -0.55))
        j.stand(0.0, 0.0, 0.0, head=hd, nod=0.12, z=0.02 * S(PI * min(1, max(0, (n - 0.9) / 0.5))), face=jf(lids=1.05, smile=0.0, gaze=(12 * (1 if hd > 0 else -1) * min(1, abs(hd)), -4)), mask=True)
        c = need("crowd")
        for i in range(24):
            lane = (-0.88, 0.92, -1.75, 1.85)[i % 4]
            c.walk(i, at(lane, 0.7 + 1.05 * (i // 4) + 0.4 * (i % 2) - 1.0 * u), PACE * t)
        for i, (a_, x0, x1) in enumerate(((0.10, 1.35, -1.55), (1.20, -1.35, 1.55))):    # and two of them right in front
            k = (t - t0 - a_) / 0.95
            if -0.05 < k < 1.05:
                x = x0 + (x1 - x0) * k
                c.one(30 + i, at(x, -0.72, -PI / 2 if x1 < x0 else PI / 2), "w%d" % (int(t * 16 / 1.07) % 16), head=("cat", "house")[i], s=1.0)
        F(0, (-1.1, -1.7, 1.9), (0, 0, 1.15), 0.7, 14, WARM), F(1, (1.3, -1.5, 1.5), (0, 0, 1.1), 0.7, 8, PALE)
        hero, wide = j.eye.copy(), 1.4
    # ------------------------------------------------------------ home, hand in hand
    elif w in ("walk", "best", "word"):
        late(0.72, 1.7) if w == "walk" else late(0.85, 1.9) if w == "best" else late(0.55, 1.6, (0.24, -0.86, -0.44), 4.2)
        v = PACE
        y = {"walk": 3.9, "best": 5.35, "word": 6.0}[w] + (v if w != "best" else 0.92) * u
        stp = v * t * 0.62
        j, q = need("june"), need("hi")
        b1, b2 = bob(stp), bob(stp * 1.35, 0.010)
        a, b = clasp((-0.02, y - 0.02, 0.60), (1, 0, 0))
        if w == "word":
            up = path(t, (T("word") - 0.1, 0.0), (T("word") + 0.4, 0.55), (T("five") - 0.2, 0.55), (T("five") + 0.2, 0.0), (T("always") - 0.1, 0.0), (T("always") + 0.35, 1.0))
        else:
            up = 0.0
        # they walk towards +y; her left hand is his right one
        a, b = clasp((0.02, y, 0.60), (1, 0, 0))
        jx, hx = -0.28, 0.29
        j.stand(jx, y, PI, z=b1, step=stp, head=0.0 if w != "best" else 0.75 * ease(t, T("best") - 0.1, T("best") + 0.35), nod=0.02, hands=(a, None), face=jf(), mask=True)
        q.stand(hx, y, PI, z=b2, step=stp * 1.0, head=(0.80 * up) if w == "word" else (0.55 * ease(t, t0 + 0.4, t0 + 1.0) if w == "walk" else 0.55 * ease(t, T("best") + 0.35, T("best") + 0.9)), nod=-0.28 * up, tilt=0.10 * up, hands=(None, b),
                face=dict(lids=0.92 - 0.9 * blink(2.35 if w == "word" else 1.0), smile=0.45 + 0.25 * up, gaze=(8 * up, 5 * up)))
        grip(j, 0), grip(q, 1)
        c = need("crowd")
        if w == "walk":
            for i, (x, yy) in enumerate(((-2.2, 11.5), (-1.3, 12.4), (1.9, 10.2), (2.6, 13.8), (-2.7, 15.5), (0.9, 16.5), (-0.6, 18.4), (1.7, 19.5))):
                c.walk(i + 8, at(x, yy + 0.95 * u, PI), 0.95 * t, turn=0.0)
            F(0, (1.2, y - 1.9, 1.7), (0, y, 0.8), 0.8, 24, WARM)
            hero, wide = V3((0, y, 0.9)), 2.0
        elif w == "best":
            c.one(33, at(-0.55, 8.75, 0.10 + 0.06 * S(7 * t)), "c0", turn=0.05 + 0.15 * S(5 * t), nod=-0.05, tilt=0.12 * S(6.2 * t), head="crow", s=0.97, col=(0.105, 0.080, 0.110))
            c.one(34, at(-2.45, 9.4, 0.45), "s1", turn=0.1, head="moon", s=1.0)
            F(0, (0.4, 6.4, 2.5), (-0.7, 8.7, 1.5), 0.9, 80, WARM), F(1, (1.6, y - 1.2, 1.8), (0.1, y, 0.9), 0.6, 26, PALE)
            hero, wide = V3((-1.22, 8.5, 1.6)).lerp(V3((0.2, y, 1.0)), 0.25), 2.6
        else:
            for i, (x, yy) in enumerate(((-2.0, 1.2), (1.8, -0.5), (-1.5, -2.6), (2.4, -4.0))):
                c.walk(i + 8, at(x, yy - 0.7 * u, 0.0), 0.7 * t)
            br = need("breath")                                 # it is cold. A paper mask does not breathe
            e = q.eye + V3((0, 0.10, -0.045))
            for i in range(8):
                age = ((t * 0.55 + i / 8 * 0.32) % 1.0)
                k = S(PI * min(1, age * 1.15)) if age < 0.87 else 0
                p = e + V3((0.10 + 0.24 * age + 0.03 * S(i * 2.1), 0.06 + 0.22 * age, -0.015 + 0.10 * age + 0.012 * S(i)))
                br.set(i, tuple(p), cam, 0.026 + 0.070 * age, 0.075 * k, (1.0, 0.86, 0.72), 0.3 * i)
            F(0, (-0.9, y + 2.2, 1.6), (0, y, 0.9), 0.7, 34, WARM), F(1, (1.5, y + 1.8, 1.1), (0.2, y, 0.8), 0.7, 20, PALE)
            hero, wide = V3((hx - 0.10, y + 0.08, 0.92)), 1.6
    # ------------------------------------------------------------ the front room
    else:
        X = RX
        hm = need("home")
        light(3.4, (1.0, 0.74, 0.50), (0.30, 0.66, -0.40), 1.0, 0.80, (0.62, 0.46, 0.34), (0.24, 0.27, 0.36), (0.48, 0.40, 0.34))
        lk = path(t, (T("locked") - 0.05, 0.0), (T("locked") + 0.28, 1.0)) if w == "lock" else 1.0
        hm.set(True, lk, 1.6)
        st.glow[0].location, st.glow[0].data.energy = tuple(hm.lamp), 40
        c, j, q = need("crowd"), need("june"), need("hi")

        def passing(y0, n=16, x0=-6.0, gap=0.92, first=0, skip=()):
            for i in range(n):
                if i + first in skip:
                    continue
                c.walk(i + first, at(X + x0 + gap * i + PACE * (t - T("h3")), y0 + 1.05 * (i % 2) + 0.1 * S(i), PI / 2, hm.LOW - 0.12), PACE * t, drum=i % 5 == 2, turn=-0.25 + 0.3 * S(i * 1.9 + t))
        if w == "lock":
            dx = X + hm.DX
            lo = T("locked")
            tn = ease(t, T("took") - 0.55, T("took") - 0.10)    # she turns round
            up = ease(t, T("took") + 0.02, T("took") + 0.50)
            a = PI - PI * 0.90 * tn if False else PI * (1 - tn) + 0.45 * tn
            kn = V3((dx + 0.385, hm.Y - 0.055, 1.24))
            tw = -PI / 2 * lk
            H1 = G(kn + V3((0.030, -0.165, -0.030)), V3((-0.12, 0.97, 0.18)), V3((-0.80 * C(tw) - 0.2, 0.10, -0.60 * S(tw) - 0.2)))
            rest = lambda B_, s: G(B_ @ V3((s * 0.265, -0.03, 0.655)), B_.to_3x3() @ V3((s * 0.05, -0.12, -1)), B_.to_3x3() @ V3((-s, 0.1, 0)))    # noqa: E731
            B_ = at(dx + 0.16, 1.20, a)
            j.stand(dx + 0.16, 1.20, a, face=jf(smile=0.35), mask=up)
            N = j.owl.matrix_world
            hs = []
            for s in (-1, 1):
                e = N @ V3((s * 0.158, -0.015, -0.035))
                R_ = N.to_3x3().normalized()
                hold = G(e + R_ @ V3((s * 0.022, 0.030, -0.100)), R_ @ V3((-s * 0.12, -0.20, 0.97)), R_ @ V3((-s * 0.96, -0.10, -0.15)))
                k = ease(t, T("took") - 0.32, T("took") - 0.02) * (1 - ease(t, T("took") + 0.55, T("took") + 1.0))
                hs.append(rest(B_, s).lerp(hold, k))
            if tn < 1:
                hs[1] = H1.lerp(hs[1], ease(t, lo + 0.45, lo + 0.80)) if t < T("took") - 0.45 else hs[1]
            j.stand(dx + 0.16, 1.20, a, head=0.0, nod=0.08 * tn, hands=tuple(hs), hint=(0.85, 0.30, -0.50), face=jf(smile=0.35), mask=up)
            for h in j.g.hands:
                h.set((0.22, 0.26, 0.30, 0.34), 0.45)
            if tn < 0.02:
                j.g.hands[1].set((0.55, 0.80, 0.92, 1.0), 0.62)
            q.stand(X + 0.02, -0.72, PI - 0.55, tilt=0.03 * S(1.1 * t), face=dict(lids=0.9, smile=0.4))
            F(0, (X + 0.8, -0.6, 2.2), (dx + 0.2, 1.2, 1.1), 0.7, 44, WARM), F(1, (X - 2.0, -0.4, 1.7), (dx + 0.2, 1.2, 1.1), 0.6, 14, PALE), F(2, (X + 0.9, -2.2, 1.9), (X, -0.7, 0.9), 0.5, 16, GOLD)
            hero, wide = j.eye.copy(), 1.3
        elif w == "okay":
            jaw = BI.talk(st.says["sis"], t)
            j.stand(X - 0.72, 0.62, 0.10, nod=0.20 + 0.03 * S(2.0 * t), head=0.0, tilt=0.08 * ease(t, T("off1") - 0.3, T("off1") + 0.2), face=jf(smile=0.62, jaw=1.1 * jaw, gaze=(4, -10)), mask=1.0)
            q.stand(X - 0.42, -0.62 + 0.30, PI, face=dict(lids=0.9))
            q.hide()
            F(0, (X + 0.35, -0.55, 1.75), (X - 0.72, 0.6, 1.15), 0.6, 19, WARM), F(1, (X - 1.9, -0.3, 1.4), (X - 0.72, 0.6, 1.15), 0.6, 9, PALE)
            hero, wide = j.eye.copy(), 1.1
        elif w == "window":
            passing(5.7, 18, -7.2, 0.92, 0)
            k = ease(t, t0 + 0.0, t0 + 0.7)
            j.stand(X + 0.28 + 0.06 * k, 0.98, PI - 0.18, head=0.25 - 0.35 * ease(t, T("window") - 0.2, T("window") + 0.5), nod=0.02, face=jf(smile=0.3), mask=1.0)
            F(0, (X - 0.6, -0.8, 2.2), (X + 0.4, 1.0, 1.2), 0.7, 30, WARM), F(1, (X + 0.6, 3.4, 3.4), (X + 0.6, 6.4, 1.0), 1.4, 190, PALE)
            hero, wide = V3((X + 0.6, 4.4, 1.2)).lerp(V3((X + 0.6, 6.0, 1.2)), k), 2.4
        elif w == "dad":
            # there he is: on his father's shoulder, with his own face
            px = X + 0.26 + 0.12 * (t - T("with"))
            passing(6.6, 16, -7.4, 1.0, 0)
            sw = 0.012 * S(2 * PI * (t - T("with")) / (2 * BEAT))
            D_ = at(px, 4.55, 0.10, hm.LOW + abs(sw)) @ rot(sw * 2, 4, "Y")
            c.one(40, D_, "dad", head="bear", col=(0.120, 0.075, 0.045), s=1.06)
            hd = c.f[40]["h"]
            hd.matrix_world = tr(D_.to_3x3() @ V3((-0.070, 0, -0.010))) @ hd.matrix_world @ rot(0.16, 4, "Y") @ rot(0.12, 4, "X")
            ol = need("ol")
            W_ = D_ @ tr((0.262, -0.015, 1.560 - 0.405)) @ rot(-0.03, 4, "Z")
            wv = 0.34 * S(2 * PI * 1.7 * (t - T("with")))
            R_ = W_.to_3x3()
            hi = G(W_ @ V3((0.255, -0.100, 1.010)), R_ @ V3((0.15 + wv, -0.12, 0.97)), R_ @ V3((0.05, -0.98, -0.12)))
            ho = G(W_ @ V3((-0.205, -0.085, 0.700)), R_ @ V3((-0.80, -0.20, 0.45)), R_ @ V3((-0.35, 0.2, -0.85)))
            ol.stand(0, 0, 0, M=W_, sit=1.0, head=0.02, tilt=0.10 * S(5 * t), nod=0.02, hands=(ho, hi), hint=(0.9, 0.2, -0.4), face=dict(lids=0.92 - 0.9 * blink(0.4), smile=0.9, jaw=0.45), mask="up")
            for lg in ol.g.legs:
                lg.rotation_euler.x += 0.62
            F(0, (X - 0.3, 2.6, 2.7), tuple(ol.eye), 0.8, 74, WARM), F(1, (X + 1.9, 2.9, 1.9), tuple(ol.eye), 0.8, 40, PALE)
            hero, wide = ol.eye.copy(), 1.8
        else:
            jaw = BI.talk(st.says["him"], t)
            k = ease(t, T("take") - 0.35, T("take") + 0.15)
            pull = ease(t, T("what") - 0.05, T("what") + 0.35) * (1 - ease(t, T("tip") - 0.1, T("tip") + 0.45))
            hx, hy = X, -0.95
            W_ = at(hx, hy, PI)
            tl = 0.24 * k * (1 - ease(t, T("tip") + 0.05, T("tip") + 0.6))
            ck = W_ @ V3((0.075, -0.115, 0.862))
            lo = G(W_ @ V3((0.165, -0.040, 0.500)), V3((0, 0.12, -1)), V3((1, 0, 0)))
            hi = G(ck + W_.to_3x3() @ V3((0.034, -0.030, -0.078)), W_.to_3x3() @ V3((-0.42, 0.10, 0.90)), W_.to_3x3() @ V3((-0.70, 0.66, -0.25)))
            q.stand(hx, hy, PI, tilt=tl, nod=-0.16 * (1 - ease(t, T("take"), T("tip") + 0.4)), head=0.0, hands=(None, lo.lerp(hi, pull)), hint=(0.45, -0.25, -0.86),
                    face=dict(lids=0.98 - 0.95 * blink(3.0) , smile=0.42 + 0.30 * ease(t, T("tip") - 0.05, T("tip") + 0.7), jaw=1.3 * jaw, gaze=(0, 5 * (1 - ease(t, T("tip"), T("tip") + 0.6)))))
            F(0, (X - 0.75, 0.15, 1.55), tuple(q.eye), 0.45, 18, GOLD), F(1, (X + 0.95, -0.05, 1.0), tuple(q.eye), 0.45, 9, BLUE), F(2, (X + 0.6, -2.4, 1.9), (X, -0.95, 0.9), 0.4, 22, WARM)
            hero, wide = q.eye.copy(), 1.0
    st.hero = hero
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide
    bpy.context.view_layer.update()
    d.focus_distance = focus(st, f)


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


def movers(st):
    import bpy
    import marche as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    g = st.got
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(june=[o for o in g["june"].objs()], ol=g["ol"].objs(), hi=g["hi"].objs(), crowd=g["crowd"].objs(), street=mesh(g["street"].root), home=mesh(g["home"].root)), \
        ("cw_", "june", "ol", "hi", "h_", "st_", "rw_", "sl_", "bt_", "hm_", "ho_", "bf_")


PAIRS = (("june", "crowd"), ("ol", "crowd"), ("hi", "crowd"), ("june", "ol"), ("june", "hi"), ("june", "home"), ("hi", "home"), ("crowd", "home"), ("ol", "home"), ("hi", "street"), ("crowd", "street"))
BLACK = []
CAPS = []

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
CAPS = [("0", "b3-0.30", 1560)]


def one(name, at, long, vol, hit=0.0, **k):
    """One sound; `hit` is where in the file its first strike lies, so that `at` is what the eye sees."""
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def band_(name, a, b, vol, fade=0.12, fadein=0.03, **k):
    """The parade's music never stops: wherever we cut in, it is at the same beat as the sticks we see."""
    import dstage
    T = dstage.Clock(dict(slug="parade"))
    t, t1, L, out = T(a), T(b), 32 * BEAT, []
    first = True
    while t < t1 - 0.02:
        s = t % L
        n = min(t1 - t, L - s)
        last = t + n >= t1 - 0.02
        out.append((name, f"{t:.3f}", f"{t + n + (0.0 if last else 0.12):.3f}", vol, dict(loop=False, fade=fade if last else 0.12, fadein=fadein if first else 0.03, start=round(s, 3), **k)))
        t, first = t + n, False
    return out


MIX = [
    # masks
    *band_("march_drums", "0", "b1-0.35", 0.34, fadein=0.002), *band_("march_pipe", "0", "b1-0.35", 0.13), ("street_day", "0", "b1-0.35", 0.18, LOOP), one("mask_cloth", "masks-0.10", 1.0, 0.24, 0.02, fade=0.3),
    # it was here before the streets were
    ("street_day", "b1-0.35", "before-0.30", 0.30, dict(fade=0.4, fadein=0.03, start=4.0)), one("streets_down", "before-0.40", 2.5, 0.62, 0.05), ("bare_field", "before+0.20", "b2-0.30", 0.40, dict(fade=0.05, fadein=0.7)),
    # one light after another
    ("smoke_night", "b2-0.30", "b3-0.30", 0.22, LOOP), one("globe_out", "wrong-0.95", 1.0, 0.24, 0.02, lp=1800), one("globe_out", "wrong-0.35", 1.0, 0.34, 0.02, lp=2800), one("globe_out", "wrong+0.35", 1.0, 0.46, 0.02), one("globe_out", "wrong+1.10", 1.0, 0.60, 0.02),
    # the night before the big ice
    ("snow_night", "b3-0.30", "b4-0.45", 0.24, LOOP), one("ice_tick", "b3-0.10", 3.3, 0.42, 0.02), ("lamp_buzz", "b3-0.30", "b4-0.45", 0.10, dict(fade=0.05, fadein=0.03)),
    # with drums
    *band_("march_drums", "b4-0.45", "m1-0.42", 0.50, fadein=0.002), *band_("march_pipe", "b4-0.45", "m1-0.42", 0.20), ("many_steps", "b4-0.45", "m1-0.42", 0.20, LOOP), one("coat_by", "masks2+0.15", 1.2, 0.26), one("coat_by", "masks2+1.20", 1.2, 0.24),
    # an owl, and him
    *band_("march_drums", "m1-0.42", "raah-0.10", 0.20, lp=1500), *band_("march_pipe", "m1-0.42", "raah-0.10", 0.08, lp=2600), ("street_day", "m1-0.42", "p1-0.35", 0.18, dict(fade=0.05, fadein=0.03, start=6.0)), one("mask_cloth", "owl-0.62", 1.0, 0.42, 0.02, fade=0.3),
    one("satin_slip", "brother+0.25", 0.8, 0.16, fade=0.3), one("hop_down", "be+0.16", 0.65, 0.56, 0.01), one("hop_down", "raah+0.26", 0.65, 0.60, 0.01), one("hop_down", "scare+0.84", 0.65, 0.42, 0.01), one("hop_down", "scare+1.39", 0.65, 0.42, 0.01),
    *band_("march_drums", "raah-0.10", "p1-0.35", 0.17, lp=1500), *band_("march_pipe", "raah-0.10", "p1-0.35", 0.07, lp=2600), one("all_laugh", "raah+0.35", 2.6, 0.18, 0.05, fade=0.8, lp=2400), one("wool_coat", "great-0.35", 1.2, 0.26, fade=0.3), one("hand_pats", "great+0.55", 1.2, 0.20, fade=0.4),
    # the street fills up
    *band_("march_drums", "p1-0.35", "lost+0.20", 0.50), *band_("march_pipe", "p1-0.35", "lost+0.20", 0.20), ("many_steps", "p1-0.35", "lost+0.30", 0.34, dict(fade=0.4, fadein=0.03, start=3.0)), ("crowd_low", "p1-0.35", "lost+0.20", 0.18, dict(fade=0.3, fadein=0.1)),
    one("mitt_out", "lost-0.04", 0.85, 0.62, 0.02), one("coat_by", "lost+0.10", 1.2, 0.50),
    # ten seconds: as if under water
    *band_("march_drums", "lost+0.20", "there-0.10", 0.30, fade=0.3, lp=260), ("many_steps", "lost+0.30", "there-0.05", 0.22, dict(fade=0.2, fadein=0.3, lp=420, start=1.0)), one("coat_by", "p2-0.10", 1.2, 0.44), one("coat_by", "p2+1.00", 1.2, 0.44), one("breath_in", "p2+0.95", 1.4, 0.26, fade=0.4),
    # and there it was
    one("hand_in", "there-0.13", 0.78, 0.72, 0.0), *band_("march_drums", "there+0.10", "w1-0.35", 0.34, fadein=0.25), *band_("march_pipe", "there+0.10", "w1-0.35", 0.13, fadein=0.35), ("street_day", "there", "w1-0.35", 0.16, dict(fade=0.05, fadein=0.2)),
    # home
    ("two_home", "w1-0.35", "h1-0.40", 0.40, LOOP), ("street_day", "w1-0.35", "h1-0.40", 0.24, dict(fade=0.05, fadein=0.03, start=2.0)), *band_("march_drums", "w1-0.35", "h1-0.40", 0.13, lp=520), *band_("march_pipe", "w1-0.35", "h1-0.40", 0.045, lp=1300), one("hand_pats", "best+0.35", 1.6, 0.16, fade=0.4),
    one("breath_cold", "word+0.35", 2.0, 0.16, fade=0.6),
    # the front room
    ("room_wood", "h1-0.40", "take-0.55", 0.24, LOOP), *band_("march_drums", "h1-0.40", "past-0.40", 0.10, fadein=0.03, lp=260), one("bolt_mine", "locked-0.02", 1.15, 0.60, 0.05), one("mask_cloth", "took-0.05", 1.0, 0.40, 0.02, fade=0.3),
    *band_("march_drums", "past-0.40", "with-0.30", 0.32, fadein=0.6, lp=620), *band_("march_pipe", "past-0.40", "with-0.30", 0.12, fadein=0.6, lp=1500), *band_("march_drums", "with-0.30", "r1-0.75", 0.36, lp=1300), *band_("march_pipe", "with-0.30", "r1-0.75", 0.14, lp=2600), ("many_steps", "with-0.30", "r1-0.75", 0.14, dict(fade=0.05, fadein=0.03, lp=1600)),
    # what?
    *band_("march_drums", "r1-0.75", "end", 0.15, fade=0.03, lp=300), ("room_wood", "r1-0.75", "end", 0.20, dict(fade=0.05, fadein=0.03, start=4.0)), one("satin_slip", "what-0.02", 0.7, 0.14, fade=0.3),
]
SOUND = dict(drone=[("0", 0.10), ("follow", 0.26), ("b1", 0.16), ("red", 0.24), ("before", 0.42), ("b2-0.3", 0.34), ("wrong", 0.46), ("sees", 0.48), ("b3", 0.36), ("sitting", 0.46), ("b4-0.45", 0.06), ("who", 0.16), ("m1", 0.05), ("be", 0.10), ("raah", 0.04), ("p1", 0.06), ("lost", 0.44),
                    ("p2", 0.52), ("reached", 0.50), ("there", 0.22), ("w1-0.35", 0.12), ("s2", 0.16), ("word", 0.36), ("always", 0.40), ("h1-0.4", 0.14), ("locked", 0.24), ("h2", 0.14), ("past", 0.10), ("with", 0.30), ("shoulders", 0.52), ("r1-0.75", 0.56), ("take", 0.50), ("tip", 0.44), ("end", 0.12)],
             booms=[("follow", 0.16), ("before-0.35", 0.26), ("wrong+1.10", 0.26), ("sitting", 0.22), ("lost+0.10", 0.34), ("there", 0.22), ("always+0.10", 0.20), ("with-0.28", 0.18), ("shoulders+0.55", 0.34), ("tip+0.55", 0.26)], heart=[("p2-0.3", "there"), ("shoulders+0.5", "take-0.1")], sting=[])
EP = dict(
    slug="parade", look="marche", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=[],
    spoken={},
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", voice="june", text="Once a year, my whole city wears masks. ... So he can't follow us home.", pre=0.40, post=0.70, marks={"year": "year", "masks": "masks", "follow": "follow", "home1": "home"}),
        dict(id="b1", voice="june", text="There's something small and red in our city. ... It was here before the streets were.", post=0.60, marks={"small": "small", "red": "red", "before": "before", "streets": "streets"}),
        dict(id="b2", voice="june", text="And right before something goes wrong, somebody always sees him.", post=0.40, marks={"right": "right", "wrong": "wrong", "sees": "sees"}),
        dict(id="b3", voice="june", text="The night before the big ice, he was sitting on a streetlight.", post=0.65, marks={"ice": "ice", "sitting": "sitting"}),
        dict(id="b4", voice="june", text="So every spring, we chase him out. With drums. ... And masks, so he can't remember who did it.", post=0.60, marks={"spring": "spring", "drums": "drums", "masks2": "masks", "who": "who"}),
        dict(id="m1", voice="june", text="I was an owl.", post=0.55, marks={"owl": "owl"}),
        dict(id="m2", voice="june", text="My brother is five. He didn't want to hide from him. ... He wanted to be him.", post=0.40, marks={"brother": "brother", "hide": "hide", "be": "be"}),
        dict(id="k1", voice="ollie", text="Raaah! ... Did I scare you? Did I? Did I?", post=0.40, marks={"raah": "Raaah", "scare": "scare"}),
        dict(id="s1", voice="walter", text="Great costume!", post=0.55, marks={"great": "Great"}),
        dict(id="p1", voice="june", text="Then the drums came through, and the street filled up. ... And I lost his hand.", post=0.70, marks={"came": "came", "filled": "filled", "lost": "lost"}),
        dict(id="p2", voice="june", text="For maybe ten seconds. ... Then I reached back, and there it was.", post=0.65, marks={"ten": "ten", "reached": "reached", "there": "there"}),
        dict(id="w1", voice="june", text="I didn't let go until we were home.", post=0.35, marks={"letgo": "let"}),
        dict(id="s2", voice="agnes", text="Best costume in the whole parade!", post=0.55, marks={"best": "Best"}),
        dict(id="w2", voice="june", text="He didn't say a word. ... He's five. He always says a word.", post=0.75, marks={"word": "word", "five": "five", "always": "always"}),
        dict(id="h1", voice="june", text="I locked the door. I took off my owl.", post=0.35, marks={"locked": "locked", "took": "took"}),
        dict(id="h2", voice="june", text="Okay. You can take it off now.", post=0.75, marks={"okay": "Okay", "off1": "off"}),
        dict(id="h3", voice="june", text="And then the parade came past our window. ... With my brother on Dad's shoulders.", post=1.20, marks={"past": "past", "window": "window", "with": "With", "shoulders": "shoulders"}),
        dict(id="r1", voice="rouge", text="Take what off?", post=0.45, marks={"take": "Take", "what": "what"}),
        dict(id="tip", hold=2.0),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

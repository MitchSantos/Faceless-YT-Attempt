"""Nightmare Minutes EP45, decision: Two Dogs Are Following You Home (El Cadejo, Guatemala and El Salvador). No gore.
Folklore (docs/horror/SLATE.md, story 45): two dogs with the hooves of a goat, a white one that sees people home at night and a black one that hunts them.
That each of them wears the other's colour, the two plates and the hooves under the skirt are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

GX, KX = 100.0, 200.0                                           # as in antigua.py
WARM, MOONL, COALS = (1.0, 0.70, 0.42), (0.42, 0.62, 1.0), (1.0, 0.52, 0.24)
WHITE, BLACK = (0.84, 0.86, 0.90), (0.015, 0.015, 0.018)
CALM, RED = (0.10, 0.42, 1.0), (1.0, 0.045, 0.02)
HER = (GX - 0.06, 6.98, 0.18)                                   # where she stands in her door


def CL(s, side=0.0):
    """The middle of the left lane, s metres up it."""
    return (-1.3 - 0.5 * s + 0.866 * side, 12.25 + 0.866 * s + 0.5 * side)


def CR(s, side=0.0):
    return (1.3 + 0.5 * s + 0.866 * side, 12.25 + 0.866 * s - 0.5 * side)


def look(p, q, ln, *cut, roll=0):
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            return p + (q - p) * ease(t, a, b)
    return keys[-1][1]


SHOTS = (("0", "a2-0.25", "hook"), ("a2-0.25", "a3-0.20", "hear"), ("a3-0.20", "a4-0.25", "hoof"), ("a4-0.25", "white-0.15", "both"), ("white-0.15", "black-0.15", "white"), ("black-0.15", "a5-0.25", "black"),
         ("a5-0.25", "a6-0.25", "plate"), ("a6-0.25", "some-0.15", "church"), ("some-0.15", "a7-0.25", "bucket"), ("a7-0.25", "w1-0.10", "ask1"), ("w1-0.10", "rw1", "left"), ("rw1", "b1-0.10", "ask1"),
         ("b1-0.10", "b2-0.10", "right"), ("b2-0.10", "b3-0.25", "wash"), ("b3-0.25", "b4-0.25", "stove"), ("b4-0.25", "b5-0.25", "paint"),
         ("b5-0.25", "lies-0.20", "lane"), ("lies-0.20", "b6-0.20", "lie"), ("b6-0.20", "arms", "door"), ("arms", "w2-0.10", "ask2"), ("w2-0.10", "click-0.10", "step"), ("click-0.10", "got2-0.10", "down"), ("got2-0.10", "rw2", "jaw"), ("rw2", "b7-0.10", "ask2"),
         ("b7-0.10", "feet-0.15", "ask2"), ("feet-0.15", "b8-0.25", "feet"), ("b8-0.25", "b9-0.25", "face"), ("b9-0.25", "d1-0.25", "away"), ("d1-0.25", "g2-0.25", "back"), ("g2-0.25", "d2-0.25", "met"),
         ("d2-0.25", "d3-0.25", "soot"), ("d3-0.25", "g3-0.25", "second"), ("g3-0.25", "d4-0.25", "tells"), ("d4-0.25", "d5-0.35", "full"), ("d5-0.35", "end+9", "gap"))
TOWN, LANE = ("hook", "hear", "hoof", "both", "white", "black", "church", "bucket", "ask1", "left", "right", "wash", "paint"), ("lane", "lie", "door", "ask2", "step", "down", "jaw", "feet", "face", "away", "back", "met")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def trail(y):
    """The line the white one walks on: there are prints on it, and they are white."""
    return 0.60 - 0.0995 * (y + 9.15)


def build(st):
    import bpy
    import antigua as Y
    import birch as BI
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 900
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = Y.mats()
    rng = random.Random(4)
    st.town, st.lane, st.kit = Y.Town(m, rng, sc), Y.Lane(m, rng, sc), Y.Kitchen(m, rng, sc)
    st.good, st.bad = Y.Dog(sc, m, "dgood", WHITE, BLACK, 4), Y.Dog(sc, m, "dbad", BLACK, WHITE, 9)      # his own colour, and what is on it
    st.gran, st.devil = Y.Abuela(m, "ab", False), Y.Abuela(m, "an", True)
    st.ink, st.milk = Y.Runoff(m, "r_ink", "beadb", "ink", "inkv", 3), Y.Runoff(m, "r_milk", "limewet", "milk", "milkv", 4)
    st.rain = Y.Rain()
    st.glint = Y.V.emit("r_glint", RED, 0.0)
    st.dot = [Y.lathe("r_eye", ((0.0, -0.0040), (0.0028, -0.0028), (0.0040, 0.0), (0.0028, 0.0028), (0.0, 0.0040)), st.glint[0], None, (0, 0, 0), 12) for _ in range(2)]
    st.says, st.saysn = BI.words(EP["slug"], ("g2", "g3")), BI.words(EP["slug"], ("g1",))
    st.area = [Y.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.back = Y.BZ.lamp("r_back", "SPOT", WARM, 0.0, 0.05, False)
    st.back.data.spot_size = 1.5
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def sparks(st, k):
    """Two red points in the eyes of whatever is wearing her face."""
    import bpy
    from mathutils import Vector as V3
    bpy.context.view_layer.update()
    for e, o in zip(st.devil.h.eyes, st.dot):
        o.location = tuple(e.matrix_world @ V3((0, -0.0150, 0))) if k > 0 else (0, 0, -50)


def animate(st, f):
    import antigua as Y
    import birch as BI
    from mathutils import Matrix, Vector as V3
    T, t, m = st.T, f["t"], st.m
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    grip = Y.X.B.grip
    w, t0, t1 = shot(T, t)
    u = (t - t0) / (t1 - t0)
    cam = f["cam"].translation
    fwd = f["cam"].to_3x3() @ V3((0, 0, -1))
    blink = 1 - max(0.0, 1 - abs((t % 3.7) - 1.9) / 0.09)
    F = lambda k, p, q, s, e, c: fill(st, k, p, q, s, e, c)      # noqa: E731
    for k in range(4):
        F(k, (0, 0, 80), (0, 0, 0), 1, 0, (1, 1, 1))
    st.back.data.energy = 0.0
    st.good.hide(), st.bad.hide(), st.gran.hide(), st.devil.hide(), st.ink.set(), st.milk.set()
    for o in st.dot:
        o.location = (0, 0, -50)
    st.glint[1].inputs["Emission Strength"].default_value = 0.0
    # ---- is it raining
    wet = 0.0
    if w == "left":
        wet = ease(t, T("rain-0.1"), T("rain+0.5"))
    elif w == "wash":
        wet = ease(t, T("rain2-0.1"), T("rain2+0.5"))
    elif w in ("paint",) + LANE:
        wet = 1.0
    st.town.set(t, (125, 125, 100, 80, 120) if w != "hear" else (20, 18, 40, 45, 20), wet)
    out = 1 - ease(t, T("out-0.02"), T("out+0.05")) if w == "face" else (0.0 if w == "away" else (path(t, (t0 + 0.30, 0.0), (t0 + 0.36, 0.8), (t0 + 0.44, 0.1), (t0 + 0.62, 0.1), (t0 + 0.70, 1.0)) if w == "back" else 1.0))
    st.lane.lamp.data.energy, st.lane.far.data.energy = 70 * out, 62 if w == "away" else 34
    m["glowh"].inputs["Emission Strength"].default_value = 5.0 * (out if w in ("face", "back") else 1.0)
    st.lane.hinge.rotation_euler = (0, 0, math.radians(102) * (ease(t, T("b6"), T("b6+1.1")) if w == "door" else float(w in ("ask2", "step", "down", "jaw", "feet", "face", "away", "back", "met"))))
    for o in st.town.wp:
        o.hide_render = False
    # ---- the sky and the moon
    if w in ("plate", "stove", "soot", "second", "tells", "full", "gap"):
        st.sky((0.030, 0.050, 0.090), (0.010, 0.018, 0.040), 0.5), BI.mist((0.03, 0.05, 0.09))
        st.sun.data.energy = 0.0
        st.sc.view_settings.exposure = 0.62
    else:
        k = 1 - 0.45 * wet
        st.sky((0.050 * k, 0.120 * k, 0.175 * k), (0.012, 0.026, 0.062), 1.0), BI.mist((0.045, 0.090, 0.130))
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 1.9 * k, (0.52, 0.72, 1.0), 0.02
        d = V3((0.35, 0.45, -0.75)) if w in TOWN else V3((-0.30, 0.42, -0.80))
        st.sun.matrix_world = d.to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.sc.view_settings.exposure = 0.55
    # ---- the rain
    lamps = [(tuple(p), 0.55) for p in [o.location for o in st.town.lamps]] if w in TOWN else [(tuple(st.lane.lamp.location), 0.60 * out), (tuple(st.lane.far.location), 0.5)]
    if wet > 0:
        st.rain.o.hide_render = False
        roof = None if w in TOWN else (lambda P: P[:, 1] > 6.9)
        st.rain.fall(tuple(cam), tuple(fwd), t, wet, lamps, 0.13, roof, 0.0 if w in TOWN else GX)
    else:
        st.rain.o.hide_render = True
    G, B_ = st.good, st.bad

    # ---------------------------------------------------------------- the street
    def bad(x, y, h, **k):
        B_.pose(x, y, h, t=t, **{**dict(gait="walk", eyes=0.0, eye=RED, wet=wet), **k})

    def good(x, y, h, **k):
        G.pose(x, y, h, t=t + 1.3, **{**dict(gait="walk", eyes=1.0, eye=CALM, wet=wet), **k})

    def prints(y):
        for o in st.town.wp:
            o.hide_render = o.matrix_world.translation.y > y
    if w == "hook":
        y = cam.y - 2.55
        bad(trail(y) - 0.18, y, 178, dist=y + 60, look=(3 * S(t), 2)), good(0.80, y - 0.22, 181, dist=y + 60.31, look=(-5 + 3 * S(0.8 * t), 0))
        prints(y - 0.4)
        F(0, (0.1, y + 2.2, 2.6), (0.3, y, 0.4), 0.8, 26, WARM), F(1, (1.6, y - 1.6, 2.3), (0.6, y, 0.5), 0.7, 40, MOONL)
    if w == "hear":                                             # I only see what the lantern behind them throws ahead of me
        y = cam.y - 1.55
        bad(-0.42, y, 180, dist=y + 60, eyes=0), good(0.52, y - 0.25, 180, dist=y + 60.4, eyes=0)
        st.back.data.energy = 8000
        st.sun.data.energy = 0.25
        st.back.matrix_world = tr((0.05, y - 4.8, 2.10)) @ V3((0.0, 1.0, -0.24)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        prints(-90)
    if w == "hoof":
        y = cam.y - 0.52
        bad(trail(y), y, 180, dist=y + 60)
        good(trail(y) - 0.95, y - 0.5, 180, dist=y + 60.31)
        prints(y - 0.45)
        F(0, (1.5, y + 0.9, 1.1), (0.1, y, 0.12), 0.4, 13, WARM), F(1, (-0.9, y - 1.6, 1.3), (0.1, y, 0.2), 0.5, 26, MOONL)
    if w == "both":
        y = -1.85 + 0.70 * (t - t0)
        bad(trail(y) - 0.12, y, 178, dist=y + 60), good(0.86, y - 0.2, 183, dist=y + 60.31)
        prints(y - 0.4)
        F(0, (0.4, 3.0, 2.4), (0.3, y, 0.5), 0.8, 32, WARM), F(1, (-1.4, y - 1.8, 2.3), (0.3, y, 0.6), 0.7, 40, MOONL)
    if w == "white":
        y = cam.y - 1.45
        bad(trail(y) - 0.10, y, 180, dist=y + 60, look=(4 * S(1.2 * t), 4), eyes=0.06)
        prints(y - 0.4)
        F(0, (0.6, y + 1.3, 1.7), (0.1, y + 0.5, 0.8), 0.5, 11, WARM), F(1, (-1.5, y - 1.2, 2.0), (0.0, y, 0.7), 0.6, 30, MOONL)
    if w == "black":
        y = cam.y - 1.80
        good(1.15, y, 184, dist=y + 60, look=(-8, 2))
        F(0, (0.1, y + 1.1, 1.5), (1.1, y + 0.5, 0.8), 0.5, 13, WARM), F(1, (2.0, y - 1.0, 2.1), (1.1, y, 0.8), 0.6, 60, MOONL)
    if w == "church":
        y = -0.4 + 0.8 * (t - t0)
        bad(trail(y), y, 180, dist=y + 60), good(1.15, y - 0.3, 181, dist=y + 60.31)
        prints(y - 0.4)
        F(0, (0.4, y + 2.4, 2.4), (0.3, y, 0.5), 0.8, 22, WARM), F(1, (0.4, -9.0, 6.0), (0.4, -15.0, 3.0), 2.0, 420, (0.70, 0.82, 1.0))
    if w == "bucket":
        F(0, (-0.8, -8.0, 2.2), (0.8, -9.5, 0.1), 0.6, 26, WARM), F(1, (2.0, -11.5, 2.0), (0.6, -9.2, 0.1), 0.6, 26, MOONL)
    if w == "ask1":                                             # they walk past me, one on each side, and wait at the two corners
        a = T("a7-0.25")
        g = ease(t, a + 0.05, T("back-0.35"))
        s_ = ease(t, T("back-0.15"), T("back+0.55"))
        gait = "walk" if g < 0.999 else "stand"
        d = 2.9 * g
        bad(-0.66 - 0.20 * g, 8.35 + 2.75 * g, 180 + 78 * ease(g, 0.60, 1.0), dist=d, gait=gait, look=(108 * s_, -4 * s_), eyes=0.22 * s_)
        good(0.66 + 0.20 * g, 8.15 + 2.95 * g, 180 - 78 * ease(g, 0.60, 1.0), dist=d + 0.3, gait=gait, look=(-108 * s_, -4 * s_))
        F(0, (0.0, 8.2, 3.2), (0.0, 11.3, 0.5), 1.2, 60, WARM), F(1, (-2.0, 12.6, 2.4), (-1.1, 11.3, 0.6), 0.6, 30, MOONL), F(2, (2.0, 12.6, 2.4), (1.1, 11.3, 0.6), 0.6, 42, MOONL)
    if w == "left":                                             # wrong: the rain takes off what he painted himself with
        r = T("rain")
        s_ = 2.30 + 0.62 * min(t, r + 0.6) - 0.62 * T("w1-0.10")
        turn = ease(t, r + 1.5, r + 2.6)
        go = min(1.0, max(0.0, (t - T("got1+0.50")) / 1.12)) ** 2
        x, y = CL(s_ - (s_ - 2.40) * go)
        bad(x, y, 210 + 175 * turn, z=0.10 * S(PI * turn), dist=s_ + 3 * turn + 4 * go, gait="walk" if t < r + 0.6 or 0.02 < turn < 0.98 else ("run" if go > 0 else "stand"), wash=ease(t, r + 0.5, r + 3.0), eyes=2.2 * ease(t, r + 1.9, r + 2.5), low=0.35 * turn, jaw=0.45 * ease(t, T("got1"), T("got1+0.5")), look=(0, 0))
        k = ease(t, r + 0.4, r + 1.2)
        st.milk.set((x, y, 0.0), 210, t, 0.9 * k * (1 - go), 0.75 * ease(t, r + 0.7, r + 3.4) * (1 - go))
        c = CL(s_ - 1.5, 0.5)
        F(0, (c[0], c[1], 2.5), (x, y, 0.6), 0.7, 34, WARM)
        c = CL(s_ + 1.6, -0.4)
        F(1, (c[0], c[1], 2.6), (x, y, 0.6), 0.7, 60, MOONL)
    if w == "right":
        s_ = 2.30 + 0.62 * (t - t0)
        good(*CR(s_), 150, dist=s_)
        c, x = CR(s_ - 1.6, -0.4), CR(s_)
        F(0, (c[0], c[1], 2.4), (*x, 0.6), 0.7, 36, WARM)
        c = CR(s_ + 1.7, 0.5)
        F(1, (c[0], c[1], 2.6), (*x, 0.6), 0.7, 140, MOONL)
    if w == "wash":
        r = T("ink")
        x, y = CR(4.0)
        k = ease(t, r - 0.5, r + 2.3)
        shake = ease(t, r + 1.5, r + 1.7) * (1 - ease(t, r + 2.2, r + 2.5))
        good(x, y, 150 + 4 * shake * S(46 * t), gait="stand", wash=0.98 * k, look=(-20 + 8 * S(0.9 * t) + 14 * shake * S(46 * t), 4))
        st.ink.set((x, y, 0.0), 150, t, 0.95 * ease(t, r - 0.4, r + 0.4), 0.95 * ease(t, r, t1))
        c = CR(5.6, 0.75)
        F(0, (c[0], c[1], 2.0), (x, y, 0.6), 0.6, 30, WARM)
        c = CR(3.0, -0.6)
        F(1, (c[0], c[1], 2.4), (x, y, 0.6), 0.6, 60, MOONL)
    if w == "paint":
        r = t0
        x, y = CR(0.35, -0.15)
        bad(x, y, 152, gait="stand", low=0.55, wash=0.96 * ease(t, r - 0.4, r + 3.2), eyes=2.0, look=(3 * S(t), 4), jaw=0.10 * ease(t, t1 - 1.4, t1 - 0.6))
        st.milk.set((x, y, 0.0), 152, t, 0.95, 0.35 + 0.6 * u)
        c = CR(2.2, 0.4)
        F(0, (c[0], c[1], 2.0), (x, y, 0.6), 0.6, 22, MOONL), F(1, (0.6, 10.9, 2.6), (x, y, 0.6), 0.6, 70, WARM)

    # ---------------------------------------------------------------- her lane
    LX, LY = GX + 0.10, 4.55                                    # where he lies down
    if w == "lane":
        y = cam.y + 2.75
        good(GX + 0.12 + 0.06 * S(0.8 * y), y, 180, dist=y + 60, wash=1.0)
        F(0, (GX - 0.5, y - 1.8, 2.5), (GX, y, 0.5), 0.8, 24, WARM), F(1, (GX + 0.9, y + 1.6, 2.6), (GX, y, 0.6), 0.7, 44, MOONL)
    if w in ("lie", "door", "ask2", "step", "feet"):
        g = ease(t, T("lies"), T("lies+1.5")) if w == "lie" else 1.0
        gr = ease(t, T("growl-0.2"), T("growl+0.4")) if w == "lie" else 1.0
        good(LX, LY, 118, gait="stand", wash=1.0, lie=0.80 * g, look=(28 + 3 * S(1.1 * t), 10 + 12 * gr), jaw=0.10 * gr * (0.6 + 0.4 * S(23 * t)), eyes=1.0)
        F(3, (GX - 1.1, 3.0, 2.0), (LX, LY, 0.3), 0.6, 24 if w == "lie" else 9, WARM)
    if w == "lie":
        F(1, (GX + 1.0, 5.9, 2.4), (LX, LY, 0.3), 0.6, 34, MOONL)
    if w in ("door", "ask2", "step", "down", "jaw", "feet", "face"):
        M = tr(HER)
        a = ease(t, T("arms-0.4"), T("arms+0.5")) if w == "door" else 1.0
        z = 0.0
        say = BI.talk(st.saysn, t)
        kw = dict(yaw=0.03 * S(0.9 * t), nod=0.04 + 0.05 * S(2.6 * t) * say, tilt=0.05 * S(0.6 * t), gaze=(0, 2), lids=blink * 0.96, jaw=0.55 * say, smile=0.75)
        s0 = s1 = 0.0
        if w == "step":
            z = ease(t, t0, t0 + 0.9)
            kw.update(smile=0.9)
        if w == "down":                                         # three steps, three clicks
            z = 1.0
            go = [ease(t, T(n) - 0.36, T(n) + 0.02) for n in ("click", "ck2", "ck3")]
            M = tr((HER[0], HER[1] - 0.05 * sum(go), HER[2]))
            e = [0.16 * S(PI * g) for g in go]
            s0, s1 = max(e[0], e[2]), e[1]
        if w == "jaw":
            z = 1.0
            g = ease(t, T("got2"), T("got2+1.1"))
            kw.update(jaw=1.25 * g, smile=0.9 + 0.5 * g, lids=1.0 + 0.06 * g, nod=0.02 - 0.12 * g, tilt=0.22 * g, yaw=0.0)
            M = tr((HER[0], HER[1] - 0.22 * g, HER[2]))
        if w == "face":
            g = ease(t, T("b8+0.1"), T("b8+1.1"))
            kw.update(smile=0.75 - 0.78 * g, nod=0.04 + 0.05 * g, gaze=(0, -3 * g), lids=0.96 - 0.10 * g, yaw=0.0, tilt=0.0)
        st.devil.step(s0, s1)
        ha = []
        for s_ in (-1, 1):                                      # her hands: folded, then held out to me
            p0, p1 = M @ V3((s_ * 0.055, -0.235, 1.02)), M @ V3((s_ * (0.27 + 0.07 * z), -0.34 - 0.05 * z, 1.04 + 0.06 * z))
            P = p0.lerp(p1, a)
            d0, d1 = V3((-s_ * 0.90, -0.40, -0.05)), V3((s_ * 0.18, -0.94, 0.18))
            n0, n1 = V3((0.0, 0.95, -0.2)), V3((-s_ * 0.62, 0.05, 0.78))
            ha.append(grip(P, d0.lerp(d1, a).normalized(), n0.lerp(n1, a).normalized()))
        for h_ in st.devil.g.hands:
            h_.set([0.22 + 0.10 * k for k in range(4)], 0.25)
        st.devil.pose(M, tuple(ha), (0.72, 0.35, -0.60), **kw)
        g = ease(t, T("b6+0.2"), T("b6+1.0")) if w == "door" else 1.0
        F(0, (GX - 0.85, 5.7, 2.15), (HER[0], HER[1], 1.35), 0.5, 9 * g * out, WARM), F(1, (GX + 0.25, 8.4, 2.4), (HER[0], HER[1], 1.5), 0.4, 30 * g * out, WARM)
        F(2, (GX + 0.2, 6.0, 0.32), (HER[0], HER[1] - 0.1, 0.30), 0.35, dict(ask2=4.5, feet=5.0, down=5.0).get(w, 1.2) * g, WARM)
        if w == "face" and out < 0.5:                           # and in the dark, two small points
            k = ease(t, T("out+0.35"), T("out+0.8"))
            st.glint[1].inputs["Emission Strength"].default_value = 1.15 * k
            sparks(st, k)
        if w == "jaw":
            k = ease(t, T("got2+0.1"), T("got2+0.6"))
            st.glint[1].inputs["Emission Strength"].default_value = 1.15 * k
            sparks(st, k)
    if w == "away":
        y = 1.75 - 0.62 * (t - t0)
        b = ease(t, t1 - 1.5, t1 - 0.8)
        bad(GX + 0.25 + 0.12 * S(y), y, 2, dist=60 - y, wash=1.0, look=(-88 * b, -4 * b), eyes=2.2 * b)
        F(0, (GX + 1.2, y - 1.4, 2.5), (GX + 0.2, y, 0.5), 0.6, 95, WARM), F(1, (GX - 1.1, y + 1.0, 2.2), (GX + 0.2, y, 0.6), 0.6, 110, MOONL)
    if w in ("back", "met"):
        say = BI.talk(st.says, t)
        M = tr(HER)
        st.gran.step(0.0, 0.0)
        ha = []
        for s_ in (-1, 1):
            ha.append(grip(M @ V3((s_ * 0.050, -0.245, 1.00)), V3((-s_ * 0.88, -0.42, -0.10)), V3((0.0, 0.95, -0.2))))
        for h_ in st.gran.g.hands:
            h_.set([0.35] * 4, 0.3)
        st.gran.pose(M, tuple(ha), (0.72, 0.35, -0.60), yaw=0.04 * S(0.8 * t), nod=0.05 + 0.05 * S(2.4 * t) * say, tilt=0.07 * S(0.7 * t), gaze=(0, 0), lids=blink * 0.86, jaw=0.52 * say, smile=1.0)
        good(GX - 0.56, 5.45, 55, gait="stand", sit=1.0, wash=1.0, look=(-20 + 3 * S(t), 14))
        F(0, (GX - 0.70, 5.6, 2.1), (HER[0], HER[1], 1.35), 0.5, 9 * out, WARM), F(1, (GX + 0.25, 8.4, 2.4), (HER[0], HER[1], 1.5), 0.4, 34 * out, WARM)
        F(2, (GX + 0.3, 5.9, 0.36), (HER[0], HER[1] - 0.1, 0.30), 0.35, 3.0 * out, WARM)

    # ---------------------------------------------------------------- her kitchen
    st.kit.set(t, 1.0 if w != "gap" else 0.5)
    show = w in ("second", "tells", "full")
    Y.show([o for o in Y.fam(st.kit.p2) if o.type != "EMPTY"], show)
    for o in st.kit.bp:
        o.hide_render = w in ("soot", "second", "tells", "full", "gap")
    for e in st.kit.shoe:
        e.location = (2.10, -3.0, 0.0)
    m["sootv"].outputs[0].default_value = 0.10
    if w == "plate":
        F(0, (KX - 0.6, -0.9, 2.2), (KX + 0.4, 0.5, 0.2), 0.8, 26, (1.0, 0.78, 0.55)), F(1, (KX + 1.4, -1.3, 2.3), (KX, 0.9, 0.7), 0.9, 26, (0.50, 0.66, 1.0))
    if w in ("stove", "soot"):
        wash = 0.10 if w == "stove" else path(t, (t0, 0.98), (T("black2-0.2"), 0.90), (t1, 0.62))
        g = 1.0 if w == "stove" else ease(t, t0 + 0.1, T("lie2+0.9"))
        good(KX + 0.04, 0.12, -74, gait="stand", lie=g, wash=wash, look=(6 * (1 - g), 8 * (1 - g)), eyes=0.0 if w == "stove" else 1.0 - ease(t, T("black2"), T("black2+0.6")), wet=0.0)
        F(0, (KX - 0.9, -1.0, 2.0), (KX, 0.4, 0.3), 0.8, 58 if w == "stove" else 24, (1.0, 0.78, 0.55)), F(1, (KX + 1.4, -1.0, 1.9), (KX, 0.5, 0.4), 0.9, 75 if w == "stove" else 22, (0.50, 0.66, 1.0))
    if w in ("second", "full"):
        F(0, (KX - 0.2, -0.7, 1.7), (KX - 0.98, 0.3, 0.05), 0.6, 11, (1.0, 0.78, 0.55)), F(1, (KX - 1.7, -0.9, 1.9), (KX - 0.9, 0.4, 0.2), 0.7, 13, (0.50, 0.66, 1.0))
        if w == "second":
            good(KX + 0.04, 0.12, -74, gait="stand", lie=1.0, wash=0.62, eyes=0.0, wet=0.0)
    if w == "tells":
        say = BI.talk(st.says, t)
        M = tr((KX + 1.20, 0.08, 0.0)) @ rot(-0.52, 4, "Z")
        R = M.to_3x3()
        ha = tuple(grip(M @ V3((s_ * 0.050, -0.245, 1.00)), R @ V3((-s_ * 0.88, -0.42, -0.10)), R @ V3((0.0, 0.95, -0.2))) for s_ in (-1, 1))
        g = ease(t, T("eats-0.2"), T("eats+0.6"))
        st.gran.step(0.0, 0.0)
        st.gran.pose(M, ha, (0.72, 0.35, -0.60), yaw=-0.10 - 0.28 * (1 - g), nod=0.24 - 0.18 * g + 0.04 * S(2.4 * t) * say, tilt=0.04 * S(0.7 * t), gaze=(-6 * (1 - g), 4 * (1 - g)), lids=blink * 0.90, jaw=0.52 * say, smile=0.10)
        F(0, (KX - 0.1, -0.55, 1.55), (KX + 1.20, 0.08, 1.40), 0.5, 13, COALS), F(1, (KX + 1.5, -1.3, 2.3), (KX + 1.20, 0.08, 1.5), 0.6, 26, (0.50, 0.66, 1.0))
    if w == "gap":
        F(0, (KX + 0.5, -0.9, 1.6), (KX + 1.9, 0.2, 0.3), 0.7, 13, (0.50, 0.66, 1.0)), F(1, (KX + 0.2, 0.2, 0.7), (KX + 1.9, 0.2, 0.2), 0.4, 5.0, COALS)
        # one leg after the other comes to a stop behind the door
        marks = [T("k1"), T("k2"), T("k3"), T("k3") + 0.34]
        for k, (e, y1) in enumerate(zip(st.kit.shoe, (0.36, 0.20, -0.02, -0.16))):
            g = ease(t, marks[k] - 0.34, marks[k])
            e.location = (2.10 + (0.03 if k % 2 else 0.0), y1 + 1.0 * (1 - g), 0.07 * S(PI * g) if g < 1 else 0.0)
            e.rotation_euler = (0, 0, PI / 2 * -1 + PI)
    st.cam_o.data.dof.focus_distance = focus(st, f)


FOCUS = dict(hear=(0.1, -3.0, 0.0), church=(0.3, -8.0, 1.0), bucket=(0.7, -9.3, 0.0), plate=(KX + 0.78, 0.34, 0.03), stove=(KX, 0.12, 0.25), soot=(KX, 0.12, 0.25), second=(KX - 0.98, 0.3, 0.02), full=(KX - 0.98, 0.3, 0.02), tells=(KX + 1.16, 0.0, 1.5), gap=(KX + 1.98, 0.2, 0.05),
             door=(HER[0], 6.85, 1.4), ask2=(HER[0], 6.85, 0.6), step=(HER[0], 6.85, 1.4), down=(HER[0], 6.80, 0.3), feet=(HER[0], 6.82, 0.28), face=(HER[0], 6.86, 1.68), met=(HER[0], 6.86, 1.68), back=(HER[0], 6.85, 1.0), lie=(GX + 0.1, 4.4, 0.4), ask1=(0.0, 11.3, 0.8))


def focus(st, f):
    from mathutils import Vector as V3
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    z = lambda p: max(0.12, -(f["cam"].inverted() @ V3(p)).z)    # noqa: E731
    if w == "jaw":
        return z((HER[0], 6.86 - 0.22 * ease(t, T("got2"), T("got2+1.1")), 1.68))
    if w in FOCUS:
        return z(FOCUS[w])
    dog = st.good if w in ("black", "right", "wash", "lane") else st.bad
    return z(dog.head) if hasattr(dog, "head") else 2.5


def movers(st):
    import antigua as Y
    mesh = lambda *r: [o for q in r for o in Y.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    d = dict(good=mesh(st.good.root), bad=mesh(st.bad.root), gran=[o for o in st.gran.parts() if o.type in ("MESH", "CURVE")], devil=[o for o in st.devil.parts() if o.type in ("MESH", "CURVE")])
    return d, ("r_ink", "r_milk", "r_eye", "rain", "q_flag", "q_paper", "q_shoe", "q_ground", "q_lground", "q_soot", "q_pool", "q_print", "q_hot", "q_cold", "q_mfloor")


K2 = lambda s, side, z: (*CR(s, side), z)                       # noqa: E731
K1 = lambda s, side, z: (*CL(s, side), z)                       # noqa: E731
CAMERA = [
    ("0.0", *look((0.36, -0.60, 1.06), (0.32, -3.10, 0.62), 25)), ("a2-0.25", *look((0.16, 2.90, 1.02), (0.13, 0.40, 0.66), 26)),
    ("a2-0.25", *look((0.08, -5.60, 1.55), (0.06, -3.05, 0.10), 23, "cut")), ("a3-0.20", *look((0.08, -2.60, 1.55), (0.06, 0.10, 0.12), 24)),
    ("a3-0.20", *look((1.12, 0.52, 0.15), (0.0, 0.28, 0.13), 34, "cut")), ("a4-0.25", *look((1.06, 2.22, 0.14), (-0.1, 1.98, 0.13), 38)),
    ("a4-0.25", *look((0.30, 2.40, 0.42), (0.26, -1.60, 0.74), 25, "cut")), ("white-0.15", *look((0.22, 2.30, 0.44), (0.20, -1.20, 0.74), 25)),
    ("white-0.15", *look((0.62, 1.90, 1.00), (-0.42, 1.12, 0.86), 32, "cut")), ("black-0.15", *look((0.52, 3.60, 0.98), (-0.60, 2.86, 0.88), 34)),
    ("black-0.15", *look((0.46, 3.30, 0.92), (1.10, 2.22, 0.88), 36, "cut")), ("a5-0.25", *look((0.50, 4.60, 0.92), (1.11, 3.52, 0.89), 40)),
    ("a5-0.25", *look((KX + 0.72, -0.42, 0.74), (KX + 0.76, 0.36, 0.02), 30, "cut")), ("a6-0.25", *look((KX + 0.58, -1.35, 1.22), (KX + 0.32, 0.72, 0.30), 26)),
    ("a6-0.25", *look((0.42, 5.40, 1.45), (0.36, -15.0, 2.10), 33, "cut")), ("some-0.15", *look((0.42, 5.60, 1.45), (0.36, -15.0, 2.10), 35)),
    ("some-0.15", *look((-0.05, -6.90, 1.30), (0.62, -9.50, 0.02), 28, "cut")), ("a7-0.25", *look((0.10, -7.30, 1.20), (0.74, -9.60, 0.02), 30)),
    ("a7-0.25", *look((0.0, 6.30, 1.45), (0.0, 12.0, 1.20), 20, "cut")), ("back+0.2", *look((0.0, 7.35, 1.38), (0.0, 11.2, 0.84), 21)), ("c1", *look((0.0, 7.45, 1.36), (0.0, 11.2, 0.82), 21)), ("w1-0.10", *look((0.0, 7.52, 1.36), (0.0, 11.2, 0.82), 21)),
    ("w1-0.10", *look(K1(0.35, 0.10, 1.40), K1(2.9, 0, 0.62), 25, "cut")), ("rain+0.6", *look(K1(1.50, 0.10, 1.34), K1(4.4, 0, 0.60), 26)), ("rw1", *look(K1(1.75, 0.08, 1.24), K1(4.4, 0, 0.66), 28)),
    ("rw1", *look((0.0, 7.45, 1.36), (0.0, 11.2, 0.82), 21, "cut")), ("b1-0.10", *look((0.0, 7.52, 1.36), (0.0, 11.2, 0.82), 21)),
    ("b1-0.10", *look(K2(0.35, 0.05, 1.40), K2(2.9, 0, 0.62), 25, "cut")), ("b2-0.10", *look(K2(1.50, 0.05, 1.36), K2(4.4, 0, 0.60), 26)),
    ("b2-0.10", *look(K2(5.55, 0.98, 1.05), K2(3.95, 0.02, 0.50), 25, "cut")), ("b3-0.25", *look(K2(5.40, 0.90, 0.98), K2(3.95, 0.02, 0.50), 27)),
    ("b3-0.25", *look((KX + 0.28, -1.62, 1.10), (KX - 0.02, 0.70, 0.40), 25, "cut")), ("b4-0.25", *look((KX + 0.24, -1.46, 1.04), (KX - 0.02, 0.70, 0.38), 27)),
    ("b4-0.25", *look(K2(3.00, 0.12, 1.12), K2(0.4, -0.1, 0.58), 32, "cut")), ("b5-0.25", *look(K2(2.40, 0.10, 1.04), K2(0.4, -0.1, 0.60), 36)),
    ("b5-0.25", *look((GX, -5.60, 1.50), (GX, 5.0, 1.10), 24, "cut")), ("lies-0.20", *look((GX, -2.10, 1.50), (GX, 6.0, 1.00), 24)),
    ("lies-0.20", *look((GX - 0.15, 2.10, 1.28), (GX + 0.10, 4.60, 0.42), 26, "cut")), ("b6-0.20", *look((GX - 0.12, 2.30, 1.20), (GX + 0.10, 4.60, 0.42), 28)),
    ("b6-0.20", *look((GX + 0.05, 2.55, 1.42), (GX - 0.05, 7.0, 0.90), 28, "cut")), ("arms", *look((GX + 0.05, 2.95, 1.38), (GX - 0.05, 7.0, 0.80), 31)), ("c2", *look((GX + 0.05, 3.25, 1.30), (GX - 0.05, 7.0, 0.60), 34)), ("w2-0.10", *look((GX + 0.05, 3.32, 1.30), (GX - 0.05, 7.0, 0.60), 34)),
    ("w2-0.10", *look((GX + 0.02, 3.60, 1.52), (GX - 0.05, 7.0, 1.30), 28, "cut")), ("click-0.10", *look((GX - 0.03, 5.45, 1.54), (GX - 0.06, 7.0, 1.42), 27)),
    ("click-0.10", *look((GX + 0.10, 5.62, 0.78), (GX - 0.06, 6.80, 0.26), 34, "cut")), ("got2-0.10", *look((GX + 0.08, 5.60, 0.74), (GX - 0.06, 6.72, 0.25), 36)),
    ("got2-0.10", *look((GX - 0.04, 5.94, 1.58), (GX - 0.06, 6.95, 1.67), 38, "cut")), ("rw2", *look((GX - 0.05, 6.10, 1.60), (GX - 0.06, 6.95, 1.68), 42)),
    ("rw2", *look((GX + 0.05, 3.25, 1.30), (GX - 0.05, 7.0, 0.60), 34, "cut")), ("b7-0.10", *look((GX + 0.05, 3.32, 1.30), (GX - 0.05, 7.0, 0.60), 34)), ("feet-0.15", *look((GX + 0.05, 3.52, 1.24), (GX - 0.05, 7.0, 0.54), 36)),
    ("feet-0.15", *look((GX + 0.14, 5.45, 0.46), (GX - 0.06, 6.86, 0.30), 44, "cut")), ("b8-0.25", *look((GX + 0.10, 5.75, 0.42), (GX - 0.06, 6.86, 0.29), 50)),
    ("b8-0.25", *look((GX - 0.02, 5.86, 1.56), (GX - 0.06, 6.95, 1.67), 44, "cut")), ("b9-0.25", *look((GX - 0.03, 5.98, 1.58), (GX - 0.06, 6.95, 1.68), 48)),
    ("b9-0.25", *look((GX + 0.05, 4.10, 1.45), (GX + 0.35, -3.2, 0.72), 27, "cut")), ("d1-0.25", *look((GX + 0.05, 3.50, 1.42), (GX + 0.35, -3.2, 0.80), 32)),
    ("d1-0.25", *look((GX + 0.05, 4.05, 1.48), (GX - 0.10, 6.95, 1.22), 28, "cut")), ("slip-0.35", *look((GX + 0.05, 4.20, 1.42), (GX - 0.10, 6.95, 1.18), 29)), ("slip+0.45", *look((GX + 0.08, 4.85, 1.00), (GX - 0.06, 6.86, 0.34), 34)), ("g2-0.25", *look((GX + 0.08, 4.95, 0.96), (GX - 0.06, 6.86, 0.33), 35)),
    ("g2-0.25", *look((GX - 0.02, 5.80, 1.56), (GX - 0.06, 6.95, 1.63), 40, "cut")), ("d2-0.25", *look((GX - 0.03, 5.90, 1.57), (GX - 0.06, 6.95, 1.64), 43)),
    ("d2-0.25", *look((KX + 0.34, -1.70, 1.16), (KX - 0.02, 0.70, 0.40), 24, "cut")), ("d3-0.25", *look((KX + 0.24, -1.40, 1.02), (KX - 0.02, 0.60, 0.36), 27)),
    ("d3-0.25", *look((KX - 0.30, -1.30, 1.16), (KX - 0.52, 0.50, 0.22), 27, "cut")), ("sec-0.3", *look((KX - 0.42, -1.10, 1.06), (KX - 0.70, 0.45, 0.14), 28)), ("g3-0.25", *look((KX - 0.66, -0.72, 0.90), (KX - 0.96, 0.34, 0.04), 32)),
    ("g3-0.25", *look((KX + 0.34, -1.02, 1.48), (KX + 1.17, 0.06, 1.45), 38, "cut")), ("d4-0.25", *look((KX + 0.42, -0.92, 1.50), (KX + 1.17, 0.06, 1.47), 42)),
    ("d4-0.25", *look((KX - 0.76, -0.44, 0.74), (KX - 0.98, 0.30, 0.01), 36, "cut")), ("d5-0.35", *look((KX - 0.82, -0.24, 0.62), (KX - 0.98, 0.30, 0.01), 42)),
    ("d5-0.35", *look((KX + 0.92, -0.16, 0.42), (KX + 1.97, 0.14, 0.10), 27, "cut")), ("end+0.1", *look((KX + 1.22, -0.04, 0.27), (KX + 1.97, 0.10, 0.075), 33)),
]

EP = dict(
    slug="cadejo", look="farol", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    spoken={"Cadejo": "Kah-deh-ho", "mi amor": "mee ah-mor"}, cap_y=[],
    black=[("got1+1.60", "rw1"), ("got2+1.60", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.75", "rw2")],
    choices=[dict(id="c1", title="WHO DO YOU FOLLOW?", a="THE WHITE DOG", b="THE BLACK DOG", wrong="a", rewind="rw1", again="b1-0.15"),
             dict(id="c2", title="WHAT DO YOU DO?", a="GO INSIDE", b="STAY BEHIND THE DOG", wrong="a", rewind="rw2", again="b7-0.15")],
    pairs=[("good", "bad"), ("good", "gran"), ("good", "devil")],
    mix=[
        ("hollow_night", "0", "rain-0.1", 0.16, dict(fade=0.3, fadein=0.05)),
        ("hoof_walk", "0.10", "a2-0.25", 0.32, dict(fade=0.12, fadein=0.05, start=0)),
        ("hoof_walk", "a2-0.25", "a3-0.20", 0.3, dict(fade=0.12, fadein=0.05, start=1.3)),
        ("hoof_walk", "a3-0.20", "a5-0.25", 0.28, dict(fade=0.12, fadein=0.05, start=0.6)),
        ("hoof_walk", "a6-0.25", "some-0.15", 0.22, dict(fade=0.12, fadein=0.05, start=2.0)),
        ("hoof_walk", "a7-0.25", "back-0.35", 0.34, dict(fade=0.12, fadein=0.05, start=0.2)),
        ("hearth", "a5-0.25", "a6-0.25", 0.3, dict(fade=0.05, fadein=0.03)),
        ("hoof_click", "k0+0.36", "k0+0.90", 0.62, dict(loop=False, fade=0.15, fadein=0.002)),
        ("hoof_click", "k01+0.36", "k01+0.90", 0.62, dict(loop=False, fade=0.15, fadein=0.002)),
        ("hoof_click", "k02+0.36", "k02+0.90", 0.62, dict(loop=False, fade=0.15, fadein=0.002)),
        ("church_bell", "a6+0.1", "some+0.6", 0.26, dict(loop=False, fade=0.6, fadein=0.01)),
        ("cloth_tilt", "some-0.15", "a7-0.25", 0.2, dict(loop=False, fade=0.15, fadein=0.002)),
        ("lamp_buzz", "back", "w1-0.10", 0.14, dict(fade=0.05, fadein=0.03)),
        ("hoof_one", "w1-0.10", "rain+0.6", 0.36, dict(fade=0.12, fadein=0.05, start=0)),
        ("rain_yard", "rain-0.1", "rw1", 0.4, dict(fade=0.05, fadein=0.5)),
        ("wolf_growl", "rain+1.6", "got1+0.4", 0.42, dict(loop=False, fade=0.2, fadein=0.1)),
        ("hoof_rush", "got1+0.10", "got1+1.62", 0.7, dict(loop=False, fade=0.15, fadein=0.002)),
        ("wolf_lunge", "got1+0.55", "got1+1.75", 0.75, dict(loop=False, fade=0.15, fadein=0.002)),
        ("vhs_rewind", "rw1", "rw1+1.6", 0.5, dict(loop=False, fade=0.15, fadein=0.002)),
        ("hollow_night", "rw1+1.6", "rain2-0.1", 0.16, dict(fade=0.2, fadein=0.2)),
        ("hoof_one", "b1-0.10", "b2-0.10", 0.36, dict(fade=0.12, fadein=0.05, start=0.7)),
        ("rain_yard", "rain2-0.1", "b3-0.25", 0.4, dict(fade=0.06, fadein=0.5)),
        ("water_out", "ink-0.2", "b3-0.25", 0.26, dict(loop=False, fade=0.4, fadein=0.2)),
        ("hearth", "b3-0.25", "b4-0.25", 0.36, dict(fade=0.05, fadein=0.03)),
        ("dog_sleep", "b3-0.2", "b4-0.25", 0.36, dict(loop=False, fade=0.3, fadein=0.05)),
        ("rain_yard", "b4-0.25", "b5-0.25", 0.4, dict(fade=0.05, fadein=0.03, start=3.0)),
        ("wolf_growl", "pt-0.1", "b5-0.25", 0.55, dict(loop=False, fade=0.3, fadein=0.05)),
        ("rain_yard", "b5-0.25", "g1", 0.34, dict(fade=0.05, fadein=0.03, start=1.0)),
        ("rain_yard", "g1", "rw2", 0.24, dict(fade=0.05, fadein=0.03, start=5.0)),
        ("hoof_one", "b5-0.25", "lies-0.20", 0.4, dict(fade=0.12, fadein=0.05, start=0.4)),
        ("wolf_growl", "growl+0.1", "b6+0.3", 0.62, dict(loop=False, fade=0.4, fadein=0.05)),
        ("home_door", "b6+0.1", "g1+0.1", 0.46, dict(loop=False, fade=0.4, fadein=0.01)),
        ("wolf_growl", "arms+0.2", "c2+0.4", 0.4, dict(loop=False, fade=0.4, fadein=0.05)),
        ("wet_steps", "w2-0.05", "click-0.12", 0.26, dict(loop=False, fade=0.2, fadein=0.02)),
        ("hoof_click", "click+0.02", "click+0.70", 0.72, dict(loop=False, fade=0.15, fadein=0.002)),
        ("hoof_click", "ck2+0.02", "ck2+0.70", 0.72, dict(loop=False, fade=0.15, fadein=0.002)),
        ("hoof_click", "ck3+0.02", "ck3+0.70", 0.72, dict(loop=False, fade=0.15, fadein=0.002)),
        ("keen_near", "got2+0.15", "got2+1.75", 0.62, dict(loop=False, fade=0.15, fadein=0.002)),
        ("vhs_rewind", "rw2", "rw2+1.6", 0.5, dict(loop=False, fade=0.15, fadein=0.002)),
        ("rain_yard", "rw2+1.6", "out-0.05", 0.26, dict(fade=0.05, fadein=0.2, start=2.0)),
        ("lamp_out", "out-0.03", "out+0.95", 0.55, dict(loop=False, fade=0.15, fadein=0.002)),
        ("rain_yard", "out-0.05", "d1-0.25", 0.34, dict(fade=0.05, fadein=0.03, start=6.0)),
        ("hoof_click", "p1+0.02", "p1+0.62", 0.78, dict(loop=False, fade=0.15, fadein=0.002)),
        ("hoof_click", "p2+0.02", "p2+0.62", 0.78, dict(loop=False, fade=0.15, fadein=0.002)),
        ("hoof_click", "p3+0.02", "p3+0.62", 0.78, dict(loop=False, fade=0.15, fadein=0.002)),
        ("hoof_one", "p3+0.55", "d1-0.45", 0.34, dict(fade=0.8, fadein=0.05, lp=2600)),
        ("lamp_on", "d1+0.02", "d1+0.6", 0.5, dict(loop=False, fade=0.15, fadein=0.002)),
        ("rain_yard", "d1-0.25", "d2-0.25", 0.24, dict(fade=0.05, fadein=0.03, start=4.0)),
        ("hearth", "d2-0.25", "d5-0.35", 0.36, dict(fade=0.05, fadein=0.03)),
        ("rain_yard", "d2-0.25", "d5-0.35", 0.12, dict(fade=0.05, fadein=0.03, lp=900, start=2.0)),
        ("dog_sleep", "lie2+1.0", "d3+0.6", 0.34, dict(loop=False, fade=0.3, fadein=0.05)),
        ("rain_yard", "d5-0.35", "end", 0.2, dict(fade=0.3, fadein=0.03, lp=1400, start=2.0)),
        ("hoof_click", "k1", "k1+0.5", 0.8, dict(loop=False, fade=0.15, fadein=0.002)),
        ("hoof_click", "k2", "k2+0.4", 0.8, dict(loop=False, fade=0.15, fadein=0.002)),
        ("hoof_click", "k3", "k3+0.33", 0.8, dict(loop=False, fade=0.15, fadein=0.002)),
        ("hoof_click", "k3+0.34", "k3+0.95", 0.8, dict(loop=False, fade=0.15, fadein=0.002)),
    ],
    sound=dict(drone=[("0", 0.42), ("a7", 0.50), ("c1", 0.62), ("w1", 0.45), ("rain+1.5", 0.75), ("rw1", 0.35), ("b2", 0.30), ("pt", 0.62), ("b5", 0.35), ("growl", 0.62), ("c2", 0.66), ("w2", 0.55), ("got2", 0.85), ("rw2", 0.35), ("feet", 0.62), ("out", 0.80), ("d1", 0.30), ("d3", 0.32), ("d4", 0.55), ("end", 0.62)],
               booms=[("w1-0.10", 0.5), ("feet-0.15", 0.30), ("out", 0.45), ("d4_e", 0.22), ("k3+0.34", 0.25)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[]),
    say=[
        dict(id="a1", text="Two dogs are following you home. One of them wants to keep you alive.", pre=0.35, post=0.40),
        dict(id="a2", text="You can hear them. Click. ... Click. ... Click.", post=0.40, marks={"k0": "Click", "k01": "Click@2", "k02": "Click@3"}),
        dict(id="a3", text="Dogs don't have hooves.", post=0.50, marks={"hooves": "hooves"}),
        dict(id="a4", text="El Cadejo, your grandma calls them. The white one guards you. The black one hunts you.", post=0.50, marks={"white": "The", "black": "The@2"}),
        dict(id="a5", text="She leaves a plate for the white one. Every night, next to the stove.", post=0.50, marks={"stove1": "stove"}),
        dict(id="a6", text="They painted the church today. Somebody knocked the bucket over.", post=0.50, marks={"some": "Somebody"}),
        dict(id="a7", text="Then the street splits. The white one goes left. The black one goes right. And both look back at you.", post=0.35, marks={"back": "And"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You follow the white one. Of course you do. And then it starts to rain.", pre=0.1, post=1.15, marks={"rain": "starts"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="You follow the black one.", pre=1.7, post=0.35),
        dict(id="b2", text="Then it starts to rain. And the black runs off him like ink.", post=0.70, marks={"rain2": "starts", "ink": "runs"}),
        dict(id="b3", text="That was coal. He sleeps next to a stove.", post=0.40),
        dict(id="b4", text="And the other one? ... Paint.", post=0.90, marks={"pt": "Paint"}),
        dict(id="b5", text="He takes you to grandma's door. Then he lies down in front of you, and growls.", post=0.55, marks={"lies": "lies", "growl": "growls"}),
        dict(id="b6", text="The door opens.", post=0.45),
        dict(id="g1", text="There you are. Come in, mi amor. You're soaked.", voice="abuelo", post=0.45, marks={"arms": "You're"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You step over him. She opens her arms. Click. ... Click. ... Click.", pre=0.1, post=0.25, marks={"click": "Click", "ck2": "Click@2", "ck3": "Click@3"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="b7", text="You stay behind him. And you look at her feet.", pre=1.7, post=0.95, marks={"feet": "look"}),
        dict(id="b8", text="She stops smiling. And the light goes out.", post=0.95, marks={"out": "goes"}),
        dict(id="b9", text="Click. ... Click. ... Click. Right past you.", post=0.85, marks={"p1": "Click", "p2": "Click@2", "p3": "Click@3"}),
        dict(id="d1", text="When the light comes back, she's wearing slippers.", post=0.65, marks={"slip": "wearing"}),
        dict(id="g2", text="Ay. You met the other one.", voice="abuela", post=0.50),
        dict(id="d2", text="The white dog lies down in the soot. By morning, he'll be black again.", post=0.50, marks={"lie2": "lies", "black2": "By"}),
        dict(id="d3", text="And that's when you see the second plate.", post=0.45, marks={"sec": "second"}),
        dict(id="g3", text="That's for the other one. As long as he eats, he leaves us alone.", voice="abuela", post=0.50, marks={"eats": "As"}),
        dict(id="d4", text="You look down. It's still full.", post=0.60),
        dict(id="d5", text="Click. ... Click. ... Click.", post=0.65, marks={"k1": "Click", "k2": "Click@2", "k3": "Click@3"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

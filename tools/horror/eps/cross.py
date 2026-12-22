"""Nightmare Minutes EP10: The Crossroads on New Year's Eve. Decision video, no gore.
Folklore (docs/horror/SLATE.md, story 10): Iceland's hidden people move house on the last night of the year; whoever sits where the roads
cross is in their way and is offered everything; no taking, no answering; at first light the right words make them vanish and leave it all.
The breath that isn't there, and the door at the end, are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

XH = 300.0                                # the farmhouse
EYE = (0.0, -0.75, 1.02)                  # you, sitting where the roads cross
GY = 0.62                                 # the gifts are laid in the snow in front of you
CHX, CHY = 20.0, 40.0                     # the church
FX = 0.12                                 # where your father stops
FY = 2.35


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def build(st):
    import bpy
    from mathutils import Vector
    import hag as H
    import hollow as HO
    import hunan as U
    import iceland as I
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    U.fist(None, (0, 0, 0))                                    # the hand is modelled while the scene is still empty
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_end = 2000
    st.sky = I.sky(sc)
    rng = random.Random(41)
    sn, wd, rocks = I.land(rng, sc)
    I.church(sn, rng)
    import arctic as A
    A.stars(random.Random(6), 1100)
    st.stars, st.star_m = bpy.data.objects["stars"], bpy.data.materials["star"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    m = st.m = I.mats()
    st.giver = I.Elf(sc, m, (0.036, 0.055, 0.175), 3, "offer")
    st.lamp = I.Elf(sc, m, (0.125, 0.030, 0.048), 5, "lamp")
    st.near = [st.lamp] + [st.lamp.copy() for _ in range(5)]
    st.dad = I.Dad(sc, m)
    st.dadlamp = I.lantern(None, m)
    st.crowd = I.Crowd(m, 18)
    # gifts
    st.cups = [I.cup(m, None) for _ in range(2)]
    st.silks = [I.cloth("gift_silk%d" % k, m["silk%d" % (k + 1)], (0, -400, 0), 0) for k in range(3)]
    st.toy = I.horse(m, None)
    st.loose = [I.coin(m, None, (0, -400, 0), (0, 0, 0)) for _ in range(16)]
    rr = random.Random(17)
    st.coins = [(-0.30 + rr.gauss(0, 0.10), GY + 0.02 + rr.gauss(0, 0.07), rr.uniform(-0.25, 0.25), rr.uniform(-0.25, 0.25)) for _ in st.loose]
    st.mitt = H.empty("my_mitt")
    wool = bpy.data.materials["d_knit"]
    g = A.mitten("my_m", wool, bpy.data.materials["d_mfur"], None, random.Random(2), s=1, size=1.15)
    g.parent = st.mitt
    import detail as D
    D.tube("my_sleeve", [Vector((0, 0, 0.0)), Vector((0.0, 0.01, 0.20)), Vector((0.0, 0.02, 0.55))], 0.052, D.mat("my_wool", (0.055, 0.070, 0.105), 0.95, (0.034, 0.042, 0.066), 30, 0.5), st.mitt)
    st.breath = I.Breath()
    st.puffs = [I._puff("puff%d" % k, k + 20) for k in range(21)]
    st.snow = HO.Snowfall(random.Random(3))
    st.hinge, st.homelight = I.farm(sn, rocks, random.Random(9), sc)
    st.pl = []
    for k in range(7):
        li = bpy.data.lights.new("lan%d" % k, "POINT")
        li.color, li.shadow_soft_size, li.energy = (1.0, 0.56, 0.20), 0.05, 0
        o = bpy.data.objects.new("lan%d" % k, li)
        sc.collection.objects.link(o)
        st.pl.append(o)
    li = bpy.data.lights.new("fillr", "AREA")
    li.size, li.energy = 0.9, 0
    st.fill = bpy.data.objects.new("fillr", li)
    st.fill.visible_camera = st.fill.visible_glossy = False
    sc.collection.objects.link(st.fill)
    st.halos = [U.halo("halo%d" % k, (1.0, 0.50, 0.16)) for k in range(6)]
    sc.view_settings.exposure = 0.6
    st.cam_o.data.dof.use_dof = True
    st.cam_o.data.dof.aperture_fstop = 3.4
    st.sc = sc
    return sc


# (from, until, name of the shot)
SHOTS = (("0", "a2-0.30", "hook"), ("a2-0.30", "a3-0.25", "crane"), ("a3-0.25", "blocking-0.35", "march"), ("blocking-0.35", "a4-0.20", "stopped"), ("a4-0.20", "a5-0.20", "face"),
         ("a5-0.20", "b1-0.25", "church"), ("b1-0.25", "b2-0.30", "come"), ("b2-0.30", "silk-0.18", "gold"), ("silk-0.18", "little-0.45", "silk"), ("little-0.45", "q1-0.35", "horse"),
         ("q1-0.35", "come-0.35", "father"), ("come-0.35", "got1", "talk"), ("got1", "rw1", "dark1"), ("rw1", "now-0.25", "talk"), ("now-0.25", "b5-0.35", "nobreath"),
         ("b5-0.35", "b6-0.35", "leaves"), ("b6-0.35", "w3-0.25", "glow"), ("w3-0.25", "got2", "out"), ("got2", "rw2", "dark2"), ("rw2", "that-0.25", "glow"), ("that-0.25", "d2-0.12", "ridge"), ("d2-0.12", "d3-0.35", "slope"),
         ("d3-0.35", "then-0.25", "wait"), ("then-0.25", "d4-0.45", "sunrise"), ("d4-0.45", "d5-0.35", "vanish"), ("d5-0.35", "grab-0.40", "gifts"), ("grab-0.40", "run-0.25", "take"),
         ("run-0.25", "d6-0.45", "home"), ("d6-0.45", "end+9", "door"))
OUT = "goesout-0.05"                      # the lanterns go out
GONE = "d4_e+0.30"                        # they vanish


def shot(T, t):
    return next(n for a, b, n in SHOTS if T(a) <= t < T(b))


# where the seven stand round you: x, y, heading (0 looks at you from ahead)
RING = [(-1.55, 3.10, 22), (1.75, 3.35, -24), (-2.55, 4.55, 28), (2.75, 4.70, -30), (-0.75, 5.60, 6), (1.25, 6.10, -10)]
GIVER = (0.50, 2.70, -9)


def crowd_line(st, T, t, w):
    """The far ones: (x, y, heading, steps) for each."""
    import iceland as I
    P = []
    n = len(st.crowd.f)
    if w == "march":                                           # across, right to left, along the other road
        u = t - T("a3-0.25")
        for i in range(n):
            x = 1.9 + 1.30 * i + 0.13 * math.sin(i * 5) - 1.02 * u
            P.append((x, I.RD + 0.4 * math.sin(x * 0.11) + 0.62, -90, 1.02 * u + i))
    elif w in ("crane", "come"):
        u = t - T("a2-0.30") if w == "crane" else t - T("b1-0.25")
        y0 = 46 if w == "crane" else 13.5
        for i in range(n):
            y = y0 + (1.75 if w == "come" else 2.3) * (i // 3) + 0.62 * ((i * 2) % 3) - 1.15 * u
            x = float(I.rx(y)) + (-1.05, 0.10, 1.15)[i % 3] + 0.22 * math.sin(i * 3.1)
            P.append((x, y, -6 * math.cos((y - 4) * 0.075), 1.15 * u + i))
    elif w == "ridge":                                         # over the hill, lamp after lamp
        u = t - T("that-0.25")
        for i in range(n):
            a = i / (n - 1)
            y = 14 + 42 * a + 1.3 * math.sin(i * 4.1)
            x = -34.5 + 2.4 * math.sin(i * 2.3) + 0.62 * max(0.0, u - 0.4 * (i % 4))
            P.append((x, y, 90, 0.62 * u + i))
    elif w == "slope":                                         # and down this side, toward you
        u = t - T("d2-0.12")
        hx, hy = 0.656, -0.754                                  # which way is down
        for i in range(n):
            a, b = 1.9 * (i // 3) + 0.65 * ((i * 2) % 3), (i % 3 - 1) * 1.55 + 0.5 * math.sin(i * 2.9)
            d = 3.2 - a + 0.95 * u
            x, y = -13.5 + hx * d - hy * b, 17.6 + hy * d + hx * b
            P.append((x, y, 41, 0.95 * u + i))
    elif w in ("glow", "out", "wait", "sunrise", "vanish", "stopped", "father", "talk", "nobreath", "leaves", "dark1", "dark2"):   # they wait along the road behind the near ones
        for i in range(n):
            y = 8.4 + 1.35 * (i // 2) + 0.5 * (i % 2)
            x = float(I.rx(y)) + (-1 if i % 2 else 1) * (1.15 + 0.30 * math.sin(i * 3.1))
            P.append((x, y, 14 if i % 2 else -14, 0))
    return P


def animate(st, f):
    from mathutils import Matrix, Vector
    import iceland as I
    import hag as H
    T, t = st.T, f["t"]
    tr, rot = Matrix.Translation, Matrix.Rotation
    w = shot(T, t)
    cam = f["cam"]
    on = lambda a, b: T(a) <= t < T(b)    # noqa: E731
    gz = lambda x, y: I.bz(I.height(x, y))    # noqa: E731
    tb = t - T("b3-0.15") + T("c1") if on("rw1", "b5") else t - T("d1-0.15") + T("c2") if on("rw2", "d3") else t     # flames and breath go on from the frozen picture
    flick = lambda k: 1 + 0.10 * math.sin(tb * 9.1 + k * 2) * math.sin(tb * 5.3 + 1 + k) + 0.05 * math.sin(tb * 17.0 + 2 * k)    # noqa: E731
    day = w in ("gifts", "take", "home", "door")
    # ---- the sky
    glow = 0.0
    if w == "glow":
        glow = ease(t, T("then6-0.3"), T("q2_e")) if t < T("rw2_e") or t < T("d1") else 1.0
        if t >= T("d1-0.15"):
            glow = 1.0
    elif w in ("ridge", "slope"):
        glow = 1.25
    elif w == "out":
        glow = 0.0
    dawn = {"sunrise": 0.10 + 0.90 * ease(t, T("then-0.1"), T("d4-0.45")), "vanish": 1.0}.get(w, 1.0 if day else 0.0)
    st.sky[0].default_value = 0.62 + 0.55 * dawn
    st.sky[1].default_value = 1.5 * glow * (1 + 0.05 * math.sin(t * 3.1) + 0.03 * math.sin(t * 7.7))
    st.sky[2].default_value = 1.75 * dawn
    st.star_m.default_value = 2.0 * (1 - dawn) * (1 - 0.35 * glow)
    st.stars.rotation_euler = (0, 0, 0.0)
    if w == "glow" and t < T("then6-0.3"):                      # hours go by
        st.stars.rotation_euler = (0.10 * ease(t, T("b6-0.35"), T("then6")), 0.16 * ease(t, T("b6-0.35"), T("then6")), 0.20 * ease(t, T("b6-0.35"), T("then6")))
    elif w == "glow":
        st.stars.rotation_euler = (0.10, 0.16, 0.20)
    if dawn > 0.05:                                             # the sun, low, from behind the church
        st.sun.rotation_euler = Vector((-CHX, -CHY, -9.0 if not day else -13.0)).to_track_quat("-Z", "Y").to_euler()
        st.sun.data.energy, st.sun.data.angle, st.sun.data.color = 2.6 * dawn, 0.04, (1.0, 0.60, 0.42)
        if w in ("home", "door"):
            st.sun.rotation_euler = Vector((-0.75, 0.62, -0.30)).to_track_quat("-Z", "Y").to_euler()
            st.sun.data.energy = 2.0
    else:
        st.sun.rotation_euler = Vector((0.62, 0.30, -0.85)).to_track_quat("-Z", "Y").to_euler()
        st.sun.data.energy, st.sun.data.angle, st.sun.data.color = 0.62, 0.05, (0.50, 0.64, 1.0)
    st.sc.view_settings.exposure = {"church": 0.95, "crane": 0.8, "glow": 0.75, "dark1": 0.4, "dark2": 0.9}.get(w, 0.40 if day else 0.65)
    # ---- the lanterns: all of them share one flame material
    lit = 1.0
    if w == "out":
        lit = 1.0 if t < T(OUT) else 0.0
    elif w == "dark2":
        lit = 0.0
    elif w == "dark1":
        lit = max(0.0, 1 - ease(t, T("got1+0.35"), T("got1+0.55")))
    elif w in ("vanish", "sunrise"):
        lit = 0.6
    st.m["pane_b"].inputs["Emission Strength"].default_value = (4.0 if w in ("ridge", "crane") else 1.7) * lit * flick(0)
    # ---- the near ones
    lamps = []                                                  # (place, watts, halo)
    gone = lambda k: w == "vanish" and t >= T(GONE) + 0.07 * k    # noqa: E731

    def lamp_at(e, k, p=95.0):
        q = e.root.matrix_world @ Vector((0.292, -0.398, 0.905))
        lamps.append((q, p * lit * flick(k), 0.20))
    ring_on = w in ("stopped", "talk", "nobreath", "leaves", "father", "out", "wait", "vanish", "dark1", "dark2", "glow", "sunrise")
    smile_all = 1.0 if w == "dark1" else 0.0
    for k, e in enumerate(st.near):
        x, y, h = RING[k]
        if w == "march":
            u = 1.02 * (t - T("a3-0.25"))
            x = 1.25 + 1.30 * k - u
            y = I.RD + 0.4 * math.sin(x * 0.11) - 0.30
            e.pose(x, y, -90, gz(x, y) - 0.01, 0.03, 0.04, 0.0, 0.0, smile=0.3 if k == 0 else None, s=1.05 + 0.03 * math.sin(k * 3.3), step=u + 0.31 * k, swing=0.10 * math.sin(u * math.pi / 0.66 + k))
            lamp_at(e, k, 60.0)
            continue
        if not ring_on or gone(k + 1) or day or w in ("glow", "sunrise") and x > 0.5:
            e.pose()
            continue
        lean = 0.0
        if w == "dark2":                                        # nobody walked, and still they are nearer
            c = Vector((EYE[0], EYE[1]))
            q = c + (Vector((x, y)) - c) * 0.62
            x, y = q.x, q.y
        if w == "dark1":
            c = Vector((EYE[0], EYE[1]))
            q = c + (Vector((x, y)) - c) * 0.86
            x, y = q.x, q.y
        if k == 4 and w in ("father", "talk", "nobreath", "leaves", "dark1"):     # out of your father's way
            x = -1.75
        if k == 5 and w in ("father", "talk", "nobreath", "leaves", "dark1"):
            x = 2.05
        sw = 0.012 * math.sin(t * 0.7 + k * 2)
        e.pose(x, y, h + 1.2 * math.sin(t * 0.31 + k), gz(x, y) - 0.01, lean, 0.05 + sw, 0.0, 0.05 * math.sin(k * 2.4), smile=(0.30 + 0.75 * smile_all) if k == 0 else None, s=1.05 + 0.03 * math.sin(k * 3.3), swing=0.02 * math.sin(t * 1.7 + k))
        lamp_at(e, k)
    # ---- the one who offers
    G = st.giver
    gift = None
    if w == "hook":
        u = ease(t, 0.0, T("offer+0.35"))
        G.pose(0.0, 2.02, 0, gz(0, 2.02), 0.10 + 0.05 * u, 0.02, 0.0, 0.10 * ease(t, T("dont"), T("a1_e")), smile=0.18 + 0.42 * ease(t, T("dont-0.2"), T("a1_e+0.3")), s=1.06)
        gift = "cup"
    elif w == "face":
        G.pose(0.03, 2.35, 0, gz(0, 2.35), 0.07, 0.04, 0.02 * math.sin(t * 0.6), 0.11 * ease(t, T("a4+0.3"), T("word")), smile=0.22 + 0.26 * ease(t, T("a4+0.6"), T("word")), s=1.06)
    elif w in ("gold", "silk", "horse"):
        G.pose(0.22 if w != "horse" else -0.06, {"gold": 1.86, "silk": 1.92, "horse": 1.95}[w], 0, gz(0, 1.9), 0.46 if w != "horse" else 0.12, 0.10, 0, 0, smile=0.2, s=1.06)
        gift = {"horse": "toy"}.get(w)
    elif w in ("stopped", "out", "wait", "vanish", "dark2") and not gone(0):
        x, y, h = GIVER
        if w == "dark2":
            x, y, h = 0.02, 1.18, 0
        G.pose(x, y, h, gz(x, y), 0.02 if w != "dark2" else 0.16, 0.06, 0.0, 0.03 * math.sin(t * 0.4), smile=0.30 if w != "dark2" else 1.0, s=1.06)
    else:
        G.pose()
    # ---- a turn of loose snow where each of them stood
    who = [GIVER] + RING
    for j, (o, sg, col, off) in enumerate(st.puffs):
        k, i = j % 7, j // 7
        u = (t - T(GONE) - 0.07 * k + 0.05) / 1.15 if w == "vanish" else -1
        if not 0 <= u < 1:
            o.location = (0, -400, 0)
            o.hide_render = True
            continue
        o.hide_render = False
        x, y, _ = who[k]
        p = Vector((x + 0.30 * u * (1 + 0.4 * i) + 0.08 * math.sin(j * 2.1), y - 0.38, gz(x, y) + 0.42 + 0.58 * i - 0.25 * u))
        o.matrix_world = tr(p) @ (cam.translation - p).to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(j * 1.3 + 0.7 * u, 4, "Z") @ Matrix.Scale(0.46 + 0.42 * u ** 0.6, 4)
        sg.default_value = 1.15 * min(1, u / 0.06) * (1 - u) ** 1.6
        col.default_value = (1.0, 0.72, 0.74, 1)
        off.default_value[2] = j * 1.9 + 0.7 * u
    # ---- what they lay down
    palm = G.root.matrix_world @ G.hand.matrix_basis @ tr((0, -0.070, 0.010))    # matrix_world of a child is only right after an update
    far = tr((0, -400, 0))
    laid = lambda q: t >= T(q) or day    # noqa: E731
    down = {"cup": laid("b2-0.30"), "silk": laid("silk-0.18"), "toy": laid("q1-0.35")}
    if on("w3-0.25", "rw2"):
        pass
    c0 = (-0.30, GY)
    zc = lambda x, y: float(I.height(x, y)[0]) + 0.012    # noqa: E731
    hands_z = 0.0
    if gift == "cup":
        st.cups[0].matrix_world = palm @ rot(math.radians(0), 4, "X") @ tr((0, -0.012, 0.010))
    elif w == "gold":                                           # set down in the snow, slowly
        u = ease(t, T("b2-0.30"), T("b2+0.42"))
        st.cups[0].matrix_world = tr((c0[0], c0[1], zc(*c0) + 0.10 * (1 - u)))
    elif down["cup"]:
        st.cups[0].matrix_world = tr((c0[0], c0[1], zc(*c0))) @ rot(0.4, 4, "Z")
    else:
        st.cups[0].matrix_world = far
    st.cups[1].matrix_world = tr((-0.16, GY + 0.17, zc(-0.16, GY + 0.17) + 0.030)) @ rot(0.9, 4, "Z") @ rot(1.50, 4, "Y") if down["silk"] else far
    for k, o in enumerate(st.loose):
        x, y, a, b = st.coins[k]
        o.location, o.rotation_euler = ((x, y, zc(x, y) - 0.004) if t >= T("b2+0.30") or day else (0, -400, 0)), (a, b, 0)
    SP = [(0.34, GY + 0.10, 0.35), (0.62, GY + 0.34, -0.25), (0.04, GY + 0.42, 0.10)]
    for k, o in enumerate(st.silks):
        x, y, a = SP[k]
        z = zc(x, y)
        if not down["silk"]:
            y, z = -400, 0
        elif w == "silk" and k == 0:
            z += 0.13 * (1 - ease(t, T("silk-0.18"), T("silk+0.50")))
        o.location, o.rotation_euler = (x, y, z), (0, 0, a)
    HP = (0.045, GY - 0.10)
    taken = w == "take" and t >= T("grab+0.20") or w in ("home", "door")
    if gift == "toy":
        st.toy.matrix_world = palm @ rot(math.radians(-90), 4, "Z") @ rot(math.radians(90), 4, "Z") @ tr((0.0, 0.0, 0.008)) @ rot(0.25, 4, "Z") @ Matrix.Scale(1.0, 4)
    elif down["toy"] and not taken:
        st.toy.matrix_world = tr((HP[0], HP[1], zc(*HP))) @ rot(2.75, 4, "Z")
    elif not taken:
        st.toy.matrix_world = far
    # ---- your mitten
    MT = far
    if w == "take":                                             # reaches in, closes, lifts
        a, b = ease(t, T("grab-0.35"), T("grab+0.18")), ease(t, T("grab+0.28"), T("run-0.25"))
        p = Vector((HP[0] + 0.02, HP[1] - 0.10, zc(*HP) + 0.165)) + Vector((0.10, -0.30, 0.22)) * (1 - a) + Vector((0.02, -0.10, 0.14)) * b
        MT = tr(p) @ rot(math.radians(38), 4, "X") @ rot(-0.12, 4, "Y")
        if taken:
            st.toy.matrix_world = tr(Vector((HP[0], HP[1], zc(*HP))) + Vector((0.02, -0.10, 0.14)) * b) @ rot(2.75, 4, "Z")
    elif w in ("home", "door"):                                 # held up in front of you
        bob = 0.012 * math.sin(t * 9.0) if w == "home" else 0.0
        MT = cam @ tr((0.062, -0.205 + bob, -0.40)) @ rot(math.radians(13), 4, "X") @ rot(math.radians(16), 4, "Y")
        st.toy.matrix_world = MT @ tr((-0.004, 0.037, -0.088)) @ rot(math.radians(-90), 4, "X") @ rot(math.radians(158), 4, "Z") @ Matrix.Scale(0.95, 4)
    st.mitt.matrix_world = MT
    # ---- your father
    D = st.dad
    dl = None
    sm, lids = 0.10, 1.0
    if w in ("father", "talk", "nobreath", "leaves", "dark1"):
        walk = 0.0
        x, y, h, nod, lean = FX, FY, 0.0, 0.05, 0.06
        if w == "father":
            u = t - T("q1-0.35")
            y = 9.2 - 1.42 * u
            x, walk, lean, nod = FX + 0.35 * math.sin((y - FY) * 0.18), 1.42 * u + 0.1, 0.03, 0.02
        elif w == "leaves":
            a = ease(t, T("b5-0.35"), T("goes+0.25"))
            u = max(0.0, t - T("goes-0.15"))
            y = FY + 1.05 * u * min(1, u / 0.9)
            h, walk, lean, nod = 180 * ease(t, T("b5+0.35"), T("goes+0.15")), (1.05 * u if u else 0), 0.05 * (1 - a), 0.03
        elif w == "talk" and t >= T("w1") and t < T("rw1"):
            sm = 0.10 + 0.42 * ease(t, T("smiles-0.1"), T("smiles+0.9")) + 0.66 * ease(t, T("too-0.35"), T("w1_e+0.1"))
            lean += 0.03 * ease(t, T("smiles"), T("got1"))
        elif w == "dark1":
            sm, lean, y = 1.25, 0.20, FY - 0.62
            nod = -0.02
        blink = min([1.0] + [abs(t - T(q)) / 0.11 for q in ("freeze-0.6", "q1_e-0.1", "b3+0.9")])
        lids = max(0.0, min(1.0, blink)) if w != "dark1" else 1.12
        bob = 0.016 * abs(math.sin(walk * math.pi / 0.72)) if walk else 0.0
        z = gz(x, y) - 0.005 + bob
        M = tr((x, y, z)) @ rot(math.radians(h), 4, "Z") @ rot(lean, 4, "X")
        sw = 0.05 * math.sin(walk * math.pi / 0.72)
        L = M @ Vector((-0.36, -0.30 - 0.3 * sw, 1.16))         # the lantern hand
        come = ease(t, T("come-0.35"), T("come+0.35")) if w in ("talk", "nobreath") else 1.0 if w == "dark1" else 0.0
        R_ = M @ (Vector((0.30, -0.06 + sw, 0.80)) * (1 - come) + Vector((0.215, -0.485, 1.075 + 0.01 * math.sin(t * 1.1))) * come)
        D.pose("stand", (x, y, z), h, nod, 0.0, hands=(L, R_), palm=None if come < 0.5 else M.to_3x3() @ Vector((-0.3, 0, 1)), lean=lean)
        D.face(sm, lids)
        dl = tr(L + M.to_3x3() @ Vector((0, -0.045, -0.085))) @ rot(math.radians(h), 4, "Z") @ rot(0.10 * sw, 4, "Y")
        lamps.append((dl @ Vector((0, 0, -0.20)), 62 * lit * flick(9), 0.17))
    elif w == "door":
        u = ease(t, T("breath-0.2"), T("breath_e+0.4")) if False else ease(t, T("d6_e+0.45"), T("end-1.0"))
        look_ = -0.02
        blink = min([1.0] + [abs(t - T(q)) / 0.11 for q in ("opens+1.05", "breath+0.05")])
        D.pose("stand", (XH + 0.02, 0.36, 0.105), 0, look_, 0.0, hands=(None, Vector((XH + 0.40, 0.18, 1.22)) if False else None), lean=0.03)
        D.face(0.12 + 0.92 * u, max(0.0, min(1.0, blink)))
    else:
        D.pose(None)
    st.dadlamp.matrix_world = dl if dl is not None else far
    # ---- the far ones
    P = [] if w in ("vanish",) and t >= T(GONE) + 0.55 or day else crowd_line(st, T, t, w)
    st.crowd.hide()
    for i, (x, y, h, q) in enumerate(P):
        st.crowd.pose(i, x, y, h, gz(x, y) - 0.02, q, 1.0 + 0.07 * math.sin(i * 2.9))
    if w in ("march", "crane", "come", "ridge", "slope"):
        for i in ((2, 3, 4, 5, 6) if w == "march" else (0, 1, 2, 4, 6)):
            if w == "march":
                break
            q = st.crowd.f[i].matrix_world @ Vector((0.33, -0.34, 0.90))
            lamps.append((q, (70 if w == "march" else 95 if w in ("come", "slope") else 150) * flick(i), 0.24 if w != "crane" else 0.5))
    # ---- lights
    if w == "march":                                            # carried lights on this side of them
        lamps += [(Vector((-0.9 + 1.5 * k, 0.55, 1.15)), 34 * flick(k), 0) for k in range(2)]
    if w == "hook":
        lamps += [(Vector((-0.62, 1.42, 1.62)), 26 * flick(1), 0), (Vector((0.85, 2.75, 1.75)), 60 * flick(2), 0)]
    elif w == "face":
        lamps += [(Vector((-0.75, 1.55, 1.52)), 34 * flick(1), 0), (Vector((0.95, 3.1, 1.85)), 70 * flick(2), 0)]
    elif w in ("gold", "silk", "horse"):
        lamps += [(Vector((-0.62, GY + 0.35, 0.72)), 15 * flick(1), 0), (Vector((0.95, 2.4, 1.35)), 42 * flick(2), 0)]
        if w == "horse":
            lamps[0] = (Vector((-0.55, 1.05, 1.52)), 13 * flick(1), 0)
    for k, o in enumerate(st.pl):
        if k < len(lamps):
            o.location, o.data.energy = lamps[k][0], lamps[k][1]
        else:
            o.location, o.data.energy = (0, -400, 0), 0
    cp = cam.translation
    hl = [q for q in lamps if q[2]]
    for k, put in enumerate(st.halos):
        if k < len(hl) and lit > 0.05:
            put(hl[k][0], cp, hl[k][2] * 1.7, 0.16 * lit)
        else:
            put((0, -400, 0), cp, 0.1, 0.0)
    # a soft cool or warm fill for faces in the dark
    st.fill.data.energy = 0
    if w in ("talk", "nobreath"):
        st.fill.data.energy, st.fill.data.color = 13, (0.60, 0.68, 1.0)
        st.fill.matrix_world = tr((1.15, 0.55, 1.75)) @ Vector((-1.0, 1.7, -0.15)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    elif w in ("dark1", "dark2"):
        st.fill.data.energy, st.fill.data.color = 11, (0.45, 0.60, 1.0)
        st.fill.matrix_world = tr((-0.9, -0.1, 0.55)) @ Vector((0.9, 1.6, 1.05)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    elif w in ("gifts", "take"):
        st.fill.data.energy, st.fill.data.color = 9, (0.80, 0.72, 1.0)
        st.fill.matrix_world = tr((-0.75, -0.75, 1.35)) @ Vector((0.85, 1.30, -1.25)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    elif w == "door":
        st.fill.data.energy, st.fill.data.color = 16, (1.0, 0.66, 0.58)
        st.fill.matrix_world = tr((XH + 0.9, -1.6, 1.9)) @ Vector((-0.8, 1.9, -0.25)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    # ---- the farmhouse door
    op = ease(t, T("opens-0.15"), T("opens+0.95")) if w == "door" else 0.0
    st.hinge.rotation_euler = (0, 0, math.radians(98) * op)
    st.homelight.energy = 60 * op * flick(3) if w == "door" else 10 if w == "home" else 0
    # ---- breath and snow
    you = w in ("hook", "stopped", "face", "church", "come", "father", "talk", "leaves", "glow", "out", "wait", "sunrise", "vanish", "home", "door", "horse")
    quiet = 1.0
    if w in ("face", "horse", "hook"):
        quiet = 0.50
    if w in ("church", "come", "stopped", "wait", "out", "father"):
        quiet = 0.60
    if w in ("church", "sunrise", "glow"):
        quiet = 0.30
    if w in ("talk", "home", "door"):
        quiet = 1.9
    warm = 1.0 if w in ("vanish", "home", "door") else 0.35 if w in ("talk", "hook", "glow") else 0.0
    st.breath.set(cam, tb, quiet if you else 0.0, warm, 1.0 if w in ("talk", "father", "door", "home", "leaves") else 0.0)
    st.snow.set(t, w not in ("home", "door", "gifts", "take", "gold", "silk", "vanish", "sunrise"))
    st.snow.o.location.y += -0.6 if w not in ("hook",) else 0.2


def focus(st, f):
    T, t = st.T, f["t"]
    w = shot(T, t)
    if w == "hook":
        return 2.05 if t < T("dont-0.1") else 2.35
    return {"crane": 14, "march": 4.2, "stopped": 3.9, "face": 1.55, "church": 40, "come": 8, "gold": 0.95, "silk": 0.95, "horse": 0.92, "father": max(2.6, 9.2 - 1.42 * (t - T("q1-0.35"))), "talk": 2.35, "nobreath": 1.15, "dark1": 1.75,
            "leaves": 3.6, "glow": 25, "out": 4.0, "dark2": 1.75, "ridge": 40, "slope": 8, "wait": 4.0, "sunrise": 30, "vanish": 4.5, "gifts": 1.05, "take": 0.75, "home": 9, "door": 1.9}[w]


def movers(st):
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    mesh = lambda r, skip=(): [o for o in fam(r) if o.type in ("MESH", "CURVE") and o.name.split(".")[0] not in skip]    # noqa: E731
    return {"giver": mesh(st.giver.root), **{f"near{k}": mesh(e.root) for k, e in enumerate(st.near)}, "dad": [o for o in st.dad.parts() if o.type in ("MESH", "CURVE") and "fur" not in o.name and "cuff" not in o.name], "dadlamp": mesh(st.dadlamp),
            "toy": mesh(st.toy), "mitt": mesh(st.mitt), "door": mesh(st.hinge)}, \
        ("i_snow", "i_road", "w_flakes", "breath", "puff", "halo", "stars", "coin", "fk_", "gift_silk")


VIEW = look(EYE, (0.10, 5.0, 1.30), 25)
TALK = look((0.0, -0.10, 1.34), (FX - 0.02, FY, 1.56), 33)
GLOW = look((0.0, -0.75, 1.30), (-26.0, 22.0, 7.2), 24)
CHURCH = look((0.0, -0.75, 1.30), (CHX - 0.5, CHY, 6.2), 36)

EP = dict(
    slug="cross", look="frost", build=build, animate=animate, focus=focus, movers=movers, black_from="end-0.80",
    black=[("got1+1.15", "rw1"), ("got2+1.25", "rw2")], mute=[("got1+1.35", "rw1"), ("got2+1.50", "rw2")],
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="ANSWER HIM", b="SAY NOTHING", wrong="a", rewind="rw1", again="b3-0.15"),
             dict(id="c2", title="IS IT MORNING?", a="SAY THE WORDS", b="WAIT", wrong="a", rewind="rw2", again="d1-0.15")],
    camera=[
        (0, *look((0.03, 0.36, 1.26), (0.10, 1.62, 1.34), 26)), ("offer", *look((0.02, 0.44, 1.35), (0.08, 1.62, 1.43), 27)), ("dont+0.1", *look((0.01, 0.52, 1.50), (0.04, 1.90, 1.68), 31)), ("a2-0.30", *look((0.01, 0.62, 1.55), (0.03, 1.90, 1.74), 34)),
        ("a2-0.30", *look((-1.6, -9.5, 8.2), (0.2, 7.0, 0.0), 23, "cut")), ("roads+0.4", *look((-0.3, -3.6, 3.1), (0.5, 12.0, 1.0), 24)), ("a3-0.25", *look((0.0, -1.6, 1.7), (0.9, 14.0, 1.6), 25)),
        ("a3-0.25", *look((-0.55, -2.35, 0.86), (0.62, 1.7, 1.02), 25, "cut")), ("blocking-0.35", *look((-0.35, -2.05, 0.90), (-0.05, 1.7, 1.08), 26)),
        ("blocking-0.35", *look((0.0, -0.95, 1.00), (0.10, 5.0, 1.38), 23, "cut")), ("a4-0.20", *look((0.0, -0.75, 1.02), (0.10, 5.0, 1.44), 25)),
        ("a4-0.20", *look((0.0, 0.62, 1.52), (0.03, 2.30, 1.72), 34, "cut")), ("a5-0.20", *look((0.0, 0.78, 1.55), (0.03, 2.30, 1.75), 38)),
        ("a5-0.20", *look((0.0, -0.75, 1.30), (CHX - 3.0, CHY, 6.8), 33, "cut")), ("b1-0.25", *look((0.0, -0.75, 1.30), (CHX - 0.6, CHY, 7.0), 50)),
        ("b1-0.25", *look((0.0, -0.95, 1.10), (0.45, 13.0, 1.25), 27, "cut")), ("b2-0.30", *look((0.0, -0.75, 1.06), (0.40, 12.0, 1.35), 31)),
        ("b2-0.30", *look((-0.30, GY - 0.80, 0.52), (-0.26, GY + 0.02, 0.10), 29, "cut")), ("silk-0.18", *look((-0.30, GY - 0.72, 0.47), (-0.26, GY + 0.02, 0.10), 30)),
        ("silk-0.18", *look((0.26, GY - 0.74, 0.60), (0.36, GY + 0.12, 0.08), 28, "cut")), ("little-0.45", *look((0.28, GY - 0.66, 0.55), (0.37, GY + 0.12, 0.08), 29)),
        ("little-0.45", *look((0.05, 0.52, 1.36), (0.07, 1.42, 1.13), 31, "cut")), ("q1-0.35", *look((0.06, 0.76, 1.29), (0.07, 1.42, 1.14), 40)),
        ("q1-0.35", *look(EYE, (0.18, 9.0, 1.30), 27, "cut")), ("come-0.35", *look((0.0, -0.55, 1.10), (0.16, 6.0, 1.38), 28)),
        ("come-0.35", *look((0.0, -0.22, 1.30), (FX - 0.02, FY, 1.50), 30, "cut")), ("c1", *TALK), ("w1", *TALK), ("got1", *look((0.0, 0.05, 1.38), (FX - 0.02, FY, 1.60), 40)),
        ("got1", *look((0.02, 0.10, 1.40), (FX, FY - 0.6, 1.60), 30, "cut")), ("rw1", *look((0.02, 0.02, 1.38), (FX, FY - 0.6, 1.62), 30)),
        ("rw1", "@c1", "cut"), ("b3-0.15", "@c1"), ("now-0.25", *look((0.0, -0.02, 1.36), (FX - 0.02, FY, 1.57), 35)),
        ("now-0.25", *look((0.10, 1.02, 1.55), (FX, FY - 0.10, 1.575), 38, "cut")), ("b5-0.35", *look((0.11, 1.18, 1.555), (FX, FY - 0.10, 1.575), 46)),
        ("b5-0.35", *look((-0.25, -0.40, 0.72), (0.12, 4.0, 1.10), 25, "cut")), ("goes+0.6", *look((-0.22, -0.30, 0.68), (0.12, 4.0, 1.02), 26)), ("single-0.1", *look((-0.15, 0.15, 0.72), (0.12, 3.2, 0.40), 27)), ("b6-0.35", *look((-0.05, 0.55, 0.80), (0.10, 2.9, 0.12), 28)),
        ("b6-0.35", *CHURCH, "cut"), ("then6-0.55", *CHURCH), ("glow+0.35", *GLOW), ("c2", *look((0.0, -0.75, 1.30), (-26.0, 22.0, 7.0), 27)), ("w2", *look((0.0, -0.75, 1.30), (-26.0, 22.0, 7.0), 27)), ("w3-0.25", *look((0.0, -0.75, 1.30), (-26.0, 22.0, 7.0), 29)),
        ("w3-0.25", *VIEW, "cut"), ("got2", *look((0.0, -0.70, 1.03), (0.10, 5.0, 1.36), 27)),
        ("got2", *look((0.0, -0.60, 1.06), (0.05, 1.2, 1.56), 25, "cut")), ("rw2", *look((0.0, -0.66, 1.05), (0.05, 1.2, 1.58), 25)),
        ("rw2", "@c2", "cut"), ("d1-0.15", "@c2"), ("d1+0.55", *CHURCH), ("that-0.25", *look((0.0, -0.75, 1.30), (CHX - 0.5, CHY, 6.4), 44)),
        ("that-0.25", *look((0.0, -0.75, 1.30), (-27.0, 24.0, 6.2), 40, "cut")), ("d2-0.12", *look((0.0, -0.75, 1.30), (-27.0, 25.0, 6.0), 56)),
        ("d2-0.12", *look((-6.0, 9.0, 2.3), (-16.0, 20.5, 2.6), 27, "cut")), ("d3-0.35", *look((-6.2, 9.3, 2.2), (-16.0, 20.5, 2.5), 30)),
        ("d3-0.35", *VIEW, "cut"), ("then-0.25", *look((0.0, -0.72, 1.03), (0.10, 5.0, 1.38), 26)),
        ("then-0.25", *look((0.0, -0.75, 1.30), (CHX - 0.5, CHY, 6.6), 38, "cut")), ("d4-0.45", *look((0.0, -0.75, 1.30), (CHX - 0.2, CHY, 6.4), 46)),
        ("d4-0.45", *look((-0.65, -1.05, 1.12), (0.95, 5.0, 1.42), 23, "cut")), ("d5-0.35", *look((-0.60, -0.95, 1.12), (1.10, 5.0, 1.42), 24)),
        ("d5-0.35", *look((0.02, GY - 1.00, 0.78), (0.10, GY + 0.16, 0.10), 26, "cut")), ("grab-0.40", *look((0.05, GY - 0.90, 0.66), (0.12, GY + 0.16, 0.10), 27)),
        ("grab-0.40", *look((-0.16, GY - 0.72, 0.46), (0.05, GY - 0.08, 0.10), 30, "cut")), ("run-0.25", *look((-0.14, GY - 0.72, 0.50), (0.06, GY - 0.12, 0.16), 30)),
        ("run-0.25", *look((XH + 0.9, -14.5, 1.62), (XH + 0.3, 0.0, 1.70), 24, "cut")), ("d6-0.45", *look((XH + 0.35, -10.4, 1.62), (XH + 0.15, 0.0, 1.72), 26)),
        ("d6-0.45", *look((XH + 0.02, -1.95, 1.56), (XH + 0.0, 0.4, 1.36), 25, "cut")), ("look-0.1", *look((XH + 0.02, -1.62, 1.60), (XH + 0.01, 0.4, 1.56), 29)), ("d6_e+0.2", *look((XH + 0.02, -1.22, 1.62), (XH + 0.02, 0.3, 1.62), 36)), ("end", *look((XH + 0.02, -1.05, 1.62), (XH + 0.02, 0.3, 1.635), 40)),
    ],
    mix=[
        ("snow_night", 0, "d4-0.45", 0.50, dict(fade=0.4)), ("breath_cold", 0.15, 2.6, 0.55, dict(loop=False, fadein=0.05)), ("gold_down", "offer-0.05", "a1_e", 0.35, dict(loop=False, fadein=0.02)),
        ("many_steps", "a3-0.25", "blocking-0.25", 0.75, dict(fade=0.25)), ("breath_cold", "blocking+0.6", "a4+0.6", 0.5, dict(loop=False, fadein=0.05)),
        ("many_steps", "b1-0.25", "b2-0.30", 0.65, dict(fade=0.12, start=3.0)), ("gold_down", "b2+0.05", "silk-0.2", 0.95, dict(loop=False, fadein=0.003)), ("cloth_tilt", "silk-0.1", "little-0.4", 0.55, dict(loop=False, fadein=0.02)),
        ("snow_steps", "q1-0.35", "come-0.35", 0.60, dict(fade=0.12)), ("breath_cold", "freeze+0.5", "c1", 0.65, dict(loop=False, fadein=0.05)),
        ("lanterns_out", "got1+0.30", "rw1", 0.9, dict(loop=False, fadein=0.004)),
        ("breath_cold", "b3-0.1", "now-0.1", 1.0, dict(loop=False, fadein=0.03)),
        ("lanterns_out", OUT + "-0.05", "got2", 1.0, dict(loop=False, fadein=0.004)), ("breath_in", "got2+0.25", "rw2", 0.6, dict(loop=False, fadein=0.03)),
        ("many_steps", "that-0.25", "d3-0.35", 0.45, dict(fade=0.3, start=1.0)), ("breath_cold", "d3+0.7", "then-0.2", 0.6, dict(loop=False, fadein=0.05)),
        ("dawn", "then-0.1", "end-0.9", 0.45, dict(fade=0.5, fadein=1.2)), ("church_bell", "there-0.1", "d5-0.4", 0.38, dict(loop=False, fadein=0.05)),
        ("curtain_wind", GONE + "-0.15", "d5+0.2", 0.55, dict(loop=False, fadein=0.05)), ("mitt_knock", "grab+0.12", "run-0.2", 0.35, dict(loop=False, fadein=0.01)),
        ("snow_run", "run-0.25", "d6-0.45", 0.75, dict(fade=0.1)), ("latch_door", "opens-0.45", "breath+0.3", 0.85, dict(loop=False, fadein=0.02)), ("breath_cold", "d6_e+0.1", "end-0.8", 0.95, dict(loop=False, fadein=0.05)),
    ],
    sound=dict(drone=[(0, 0.7), ("a2", 0.3), ("a3", 0.5), ("blocking", 0.8), ("a4", 0.6), ("a5", 0.25), ("b1", 0.7), ("b2", 0.4), ("q1", 0.3), ("freeze", 0.6), ("c1", 0.9), ("smiles", 0.8), ("too", 1.3), ("got1", 1.6), ("rw1", 0.1), ("b3", 0.35), ("now", 0.8), ("b4", 1.1), ("b5", 0.5), ("b6", 0.2),
                      ("q2", 0.3), ("c2", 0.8), ("w3", 0.3), (OUT, 1.5), ("rw2", 0.1), ("d1", 0.3), ("that", 0.8), ("d2", 1.1), ("d3", 0.4), ("then", 0.1), ("d6", 0.1), ("look", 0.5), ("end-0.9", 1.5)],
               booms=[("blocking-0.30", 0.35), ("too+0.1", 0.40), ("now-0.20", 0.35), (OUT, 0.50), ("d2+0.1", 0.40), ("end-0.85", 0.50)], heart=[("c1", "c1_e"), ("c2", "c2_e"), ("d6_e", "end-0.9")], sting=[("got1+0.02", 0.08), ("got2+0.02", 0.08)]),
    say=[
        dict(id="a1", text="Tonight is New Year's Eve. And whatever they offer you... don't take it.", pre=0.5, post=0.6, marks={"offer": "offer", "dont": "don't"}),
        dict(id="a2", text="You're in Iceland, sitting in the snow, where two roads cross.", post=0.45, marks={"roads": "roads"}),
        dict(id="a3", text="They say the hidden people, the elves, move house tonight. And you're blocking the road.", post=0.4, marks={"hidden": "hidden", "blocking": "blocking"}),
        dict(id="a4", text="So they'll offer you anything to make you move. Don't say a word.", post=0.4, marks={"word": "word"}),
        dict(id="a5", text="When the sun comes up behind the church, say: thank God, it's morning. And it's all yours.", post=0.5, marks={"church": "church", "thank": "thank", "yours": "yours"}),
        dict(id="b1", text="Here they come.", post=1.2),
        dict(id="b2", text="Gold. Silk. And a little wooden horse... the one you lost when you were five.", post=0.8, marks={"silk": "silk", "little": "little", "lost": "lost"}),
        dict(id="q1", text="Then your father comes down the road. Come home, he says. You'll freeze out here.", post=0.2, marks={"father": "father", "come": "home", "freeze": "freeze"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You answer him. And he smiles... just a little too wide.", post=0.2, marks={"smiles": "smiles", "too": "too"}),
        dict(id="got1", hold=1.7),
        dict(id="rw1", hold=1.7),
        dict(id="b3", text="Look at your breath, in the cold. Now look at his.", pre=1.7, post=1.1, marks={"now": "now"}),
        dict(id="b4", text="There isn't any.", post=0.8),
        dict(id="b5", text="So you say nothing. And he goes... without leaving a single footprint.", post=0.9, marks={"goes": "goes", "single": "single"}),
        dict(id="b6", text="Hours go by. Then the sky starts to glow.", post=0.6, marks={"then6": "then", "glow": "glow"}),
        dict(id="q2", text="It has to be morning. Quick.", post=0.1),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="Thank God, it's morning.", post=0.9),
        dict(id="w3", text="And every lantern... goes out.", post=0.1, marks={"goesout": "goes"}),
        dict(id="got2", hold=2.0),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="The sun comes up behind the church. That light... is on the other side.", pre=1.7, post=0.7, marks={"that": "that", "other": "other"}),
        dict(id="d2", text="It's just more of them.", post=0.9),
        dict(id="d3", text="So you wait. And then... there it is.", post=1.0, marks={"then": "then", "there": "there"}),
        dict(id="d4", text="Thank God. It's morning.", post=1.3),
        dict(id="d5", text="They're gone. It's all yours. But you just grab the little horse, and run home.", post=0.6, marks={"yours5": "yours", "grab": "grab", "run": "run"}),
        dict(id="d6", text="Your father opens the door. And you look... for his breath.", post=3.6, marks={"opens": "opens", "look": "look", "breath": "breath"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

"""Nightmare Minutes EP13: The Girl at the Bend. Told story, nobody is hurt on screen.
The vanishing hitchhiker (Beardsley and Hankey collected 79 of them in 1942): the ride, the coat, the gravestone, the same night every year.
Ours is the other way round, and everything you need is in the car from the first ride on."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

import math  # noqa: E402
import random  # noqa: E402

DARK, GREY = (0.036, 0.025, 0.019), (0.46, 0.455, 0.45)
#        dress, cardigan (None: short sleeves), hair, style, old
YEARS = {1: ((0.62, 0.60, 0.53), None, DARK, "long", False), 2: ((0.15, 0.27, 0.40), None, DARK, "waves", False), 3: ((0.44, 0.17, 0.07), (0.50, 0.46, 0.36), (0.062, 0.036, 0.022), "waves", False),
         4: ((0.09, 0.20, 0.13), (0.30, 0.24, 0.16), (0.115, 0.082, 0.060), "waves", False), 5: ((0.20, 0.13, 0.20), (0.24, 0.24, 0.27), None, "waves", True), 6: ((0.060, 0.075, 0.130), (0.30, 0.29, 0.33), GREY, "bun", True)}
# from, what we see, which year, metres along the road at the start and at the end, how the car moves
SHOTS = (("0", "bend", 1, 55.0, 65.0, "brake"), ("a2-0.18", "bend", 1, 65.0, 65.8, "roll"), ("ride-0.25", "seat", 1, 96.0, 118.0, "go"), ("coat-0.35", "coat", 1, 100.0, 112.0, "go"), ("morning-0.35", "dawn", 0, 0, 0, None),
         ("a3-0.25", "bend", 1, 44.0, 66.5, "go"), ("pouring-0.45", "window", 1, 71.6, 71.6, None), ("b1-0.22", "seat", 1, 98.0, 146.0, "go"), ("v1-0.18", "lap", 1, 100.0, 126.0, "go"), ("v1_e-0.10", "bridge", 1, 131.0, 143.0, "go"),
         ("cemetery-0.30", "gate", 1, 0, 0, None), ("b3-0.25", "bend", 2, 47.0, 65.0, "brake"), ("flowers3-0.30", "lap", 2, 100.0, 146.0, "go"), ("b4-0.22", "seat", 3, 100.0, 126.0, "go"), ("one4-0.62", "seat", 4, 100.0, 134.0, "go"),
         ("c1-0.22", "clock", 5, 100.0, 124.0, "go"), ("c2-0.18", "grey", 5, 98.0, 146.0, "go"), ("c3-0.25", "seat", 6, 100.0, 120.0, "go"), ("hands-0.32", "lap", 6, 100.0, 126.0, "go"), ("give-0.22", "coat", 6, 100.0, 118.0, "go"),
         ("this-0.25", "walk", 6, 0, 0, None), ("d1-0.18", "stone", 6, 0, 0, None), ("lays-0.42", "lay", 6, 0, 0, None), ("hangs-0.55", "hang", 6, 0, 0, None), ("d2-0.30", "name", 6, 0, 0, None), ("v3-0.32", "you", 6, 0, 0, None), ("e1-0.10", "ahead", 1, 38.0, 55.0, "steady"), ("end", "", 0, 0, 0, None))
YARD = ("dawn", "gate", "walk", "stone", "lay", "hang", "name", "you")
NOCAR = ("dawn", "walk", "stone", "lay", "hang", "name", "you")
RIDE = ("seat", "coat", "lap", "grey", "clock")


def shot(T, t):
    t = min(t, T("end") - 1e-3)
    q = [s for s in SHOTS if T(s[0]) <= t + 1e-6][-1]
    n = SHOTS[SHOTS.index(q) + 1]
    a, b = T(q[0]), T(n[0])
    return q, a, b


def where(T, t):
    """Metres along the road and speed (m/s)."""
    q, a, b = shot(T, t)
    s0, s1, how = q[3:]
    if how is None:
        return s0, 0.0
    u, D_ = min(1.0, (t - a) / (b - a)), b - a
    if how == "brake":
        k = 2.0
        return s0 + (s1 - s0) * (1 - (1 - u) ** k), (s1 - s0) * k * (1 - u) ** (k - 1) / D_
    if how == "roll":
        return s0 + (s1 - s0) * (1 - (1 - u) ** 2), (s1 - s0) * 2 * (1 - u) / D_
    return s0 + (s1 - s0) * u, (s1 - s0) / D_


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    if d[1] < 0 and y < 0:
        y += 360                              # so that a view back never spins round between two keys
    return (p, y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def build(st):
    import bpy
    import bengal as B
    import birch as BI
    import car as K
    import hag as H
    import hunan as HU
    import nstage
    import rider as R
    from mathutils import Matrix, Vector
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 600
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = R.mats(K.mats())
    st.road, st.yard = K.road(random.Random(11), m), R.yard(random.Random(4), m, sc)
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    st.sets = {k: [o for o in fam(r) if o.type != "EMPTY" and not o.name.endswith("_one") and not o.name.startswith("y_tufts") and not o.name.startswith("r_tufts")] for k, r in (("road", st.road), ("yard", st.yard))}
    st.tuft = {k: [o for o in fam(r) if o.name.startswith(p)] for k, r, p in (("road", st.road, "r_tufts"), ("yard", st.yard, "y_tufts"))}
    st.car = K.Car(sc)
    st.rain = K.Rain()
    st.g = {"sy": R.Girl(m, "gsy", True, False, dict(long=5200, waves=5600), 2), "so": R.Girl(m, "gso", True, True, dict(waves=5600, bun=5200), 5),
            "wy": R.Girl(m, "gwy", False, False, dict(long=4200, waves=4400), 2, 0.0018), "wo": R.Girl(m, "gwo", False, True, dict(bun=5600), 5, 0.0018)}
    st.ring = None
    st.fl = R.bouquet("fl", m, random.Random(3))
    st.kseat, st.kwalk, st.kstone = R.coat("k_seat", m, **R.SEATCOAT, seed=3, folds=0.6), R.coat("k_walk", m, **R.WALKCOAT, seed=5), R.coat("k_stone", m, **R.STONECOAT, seed=8, folds=0.8)
    st.halo = [HU.halo(f"y_halo{k}", (1.0, 0.86, 0.62)) for k in range(2)] + [HU.halo("y_beam", (0.55, 0.75, 0.85))]
    st.core = [HU.halo(f"y_core{k}", (1.0, 0.94, 0.80)) for k in range(2)]
    li = bpy.data.lights.new("fillb", "AREA")
    li.size, li.energy = 0.9, 0
    st.fill = bpy.data.objects.new("fillb", li)
    st.fill.visible_camera = st.fill.visible_glossy = False
    sc.collection.objects.link(st.fill)
    st.sc, st.was, st.year = sc, None, None
    sc.view_settings.exposure = 0.3
    return sc


def hold(g, M, i, G, A, side, back=0.066, off=0.027, hint=(0.55, 0.45, -0.60), bend=0.55, start=(0, -1, 0)):
    """The hand of arm i (0 right, 1 left) in a fist round stems that run along A through G. side: which way the palm looks (local). The hand
    follows the forearm, so the wrist never kinks. Returns its matrix."""
    import bengal as B
    from mathutils import Vector
    R3 = M.to_3x3().normalized()
    A = Vector(A).normalized()
    sd = (-1, 1)[i]
    sh = M @ Vector((sd * 0.146, 0.004, g.zs - 0.034))
    F = R3 @ Vector(start)
    q = R3 @ Vector((sd * hint[0], hint[1], hint[2]))
    pn = R3 @ Vector(side)
    for _ in range(12):
        Fp = (F - A * F.dot(A) * (1 - bend)).normalized()
        n = (pn - Fp * pn.dot(Fp)).normalized()
        w = Vector(G) - Fp * back - n * off
        v = w - sh
        L = min(v.length, 2 * g.A - 0.003)
        v = v.normalized()
        hp = q - v * q.dot(v)
        el = sh + v * L / 2 + hp.normalized() * math.sqrt(max(1e-6, g.A ** 2 - L * L / 4))
        F = (F * 0.5 + (sh + v * L - el).normalized() * 0.5).normalized()
    return B.grip(w, Fp, n)


def area(st, p, q, size, e, col):
    from mathutils import Matrix, Vector
    st.fill.data.energy, st.fill.data.color, st.fill.data.size = e, col, size
    st.fill.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import bengal as B
    import birch as BI
    import car as K
    import rider as R
    from mathutils import Matrix, Vector
    T, t = st.T, f["t"]
    tr, rot = Matrix.Translation, Matrix.Rotation
    (_, w, yr, *_r), t0, t1 = shot(T, t)
    s, v = where(T, t)
    u = (t - t0) / (t1 - t0)
    yard, car = w in YARD, w not in NOCAR
    key = (yard, car, w == "dawn")
    if key != st.was:
        st.was = key
        for k, on in (("road", not yard), ("yard", yard)):
            for o in st.sets[k]:
                o.hide_render = not on
            for o in st.tuft[k]:
                o.hide_render = not on
        st.car.show(car)
        st.road.matrix_world = tr((0, 0, 0 if not yard else -300))
        st.rain.o.hide_render = w == "dawn"
    if not yard:
        st.road.matrix_world = K.car(s).inverted()
    # ---- what year is it
    if yr and yr != st.year:
        st.year = yr
        dress, knit, hc, style, old = YEARS[yr]
        R.tint(st.m["dress"], dress), R.tint(st.m["knit"], knit or (0.3, 0.3, 0.3))
        if hc:
            R.tint(st.m["hair"], hc)
        for k, g in st.g.items():
            g.wear(style, knit is not None)
    if w in ("grey", "clock"):                                    # half a life goes by
        k = ease(t, T("c2+0.15"), T("c2_e+0.65"))
        R.tint(st.m["hair"], [a + (b - a) * k for a, b in zip((0.120, 0.082, 0.058), GREY)])
    old = YEARS[yr][4] if yr else False
    for g in st.g.values():
        g.hide()
        g.look(0, 4, 0.80)
    for e in (st.fl, st.kseat, st.kwalk, st.kstone):
        e.matrix_world = B.FAR
    shake = (0.0016 * math.sin(t * 41) + 0.0012 * math.sin(t * 53 + 1)) if yr == 6 else 0.0
    # ---- she rides
    if w in RIDE and w != "clock" or w in ("bridge",):
        g = st.g["so" if old else "sy"]
        jog = 0.003 * math.sin(t * 11) + 0.002 * math.sin(t * 17 + 1)
        M = tr((0.375, -0.150, 0.552 + 0.5 * jog)) @ rot(math.pi - 0.10, 4, "Z") @ rot(0.012 * math.sin(t * 1.9), 4, "Y")
        G, A = M @ Vector((0.020, -0.255, 0.222 + shake)), M.to_3x3() @ Vector((-0.34, -0.42, 0.80))
        turn, nod = -0.78 + 0.05 * math.sin(t * 0.8), 0.10
        if w == "seat" and yr == 1 and t > T("b1"):               # one look at the road before she says it
            k = ease(t, T("one1+0.10"), T("one1+0.95"))
            turn, nod = turn + 0.62 * k, nod - 0.03 * k
        if w == "coat":
            turn, nod = -0.50, 0.24
        if w == "grey":
            turn = -0.80 + 0.18 * u
        if yr == 6 and w == "seat":
            turn, nod = -0.62, 0.20
        hl, hr = hold(g, M, 1, G + A.normalized() * 0.006, A, (-1, 0, 0)), hold(g, M, 0, G - A.normalized() * 0.076, A, (1, 0, 0))
        for h, c in ((g.hands[1], 0.70), (g.hands[0], 0.72)):
            h.set((c, c + 0.02, c + 0.03, c + 0.04), 0.62)
        g.pose(M, nod=nod, turn=turn, tilt=0.0, hands=(hr, hl))
        st.fl.matrix_world = tr(G) @ A.to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(0.6 + 2 * shake, 4, "Z")
        if w == "coat":
            st.kseat.matrix_world = M
    # ---- she stands at the bend
    if w in ("bend", "ahead", "window"):
        import numpy as np
        g = st.g["wo" if old else "wy"]
        x, y = K.at(K.GIRL, K.OUT)
        P = st.road.matrix_world @ Vector((float(x), float(y), 0.0))
        face = math.atan2(P.x, P.y)                               # she looks at the car
        M = tr(P) @ rot(-face * 0.9 + 0.12, 4, "Z") @ rot(0.010 * math.sin(t * 1.3), 4, "Y")
        if w == "window":                                         # and now she is right outside
            M = tr((1.62, 0.34, -0.02)) @ rot(math.radians(-92), 4, "Z")
        stand(g, M, st.fl, t, nod=0.30 if w != "window" else 0.24, turn=0.06 * math.sin(t * 0.7))
    # ---- she walks in with her flowers
    if w == "gate" and t > T("flowers1-0.40"):
        g = st.g["wy"]
        d = 1.18 * (t - T("flowers1-0.40"))
        x, y = 1.30 - 1.05 * ease(d, 0.3, 3.6), 6.1 + d
        M = tr((x, y, 0)) @ rot(math.pi + 0.28 * (1 - ease(d, 1.6, 3.6)), 4, "Z")
        stand(g, M, st.fl, t, step=d, nod=0.10, turn=0.0)
    if w == "walk":
        g = st.g["wo"]
        d = 0.92 * (t - t0)
        M = tr((0.32 + 0.03 * math.sin(d * 2), 8.7 + d, 0)) @ rot(math.pi, 4, "Z")
        stand(g, M, st.fl, t, step=d, nod=0.16, turn=0.05 * math.sin(t), hint=(0.12, 0.10, -1.0))
        st.kwalk.matrix_world = g.root.matrix_world
    X, Y = K.DX, K.DY
    if w == "stone":
        g = st.g["wo"]
        d = 0.80 * (min(t, T("stops+0.35")) - t0)
        M = tr((X - 0.10, Y - 1.62 + d, 0)) @ rot(math.pi, 4, "Z")
        stand(g, M, st.fl, t, step=d if t < T("stops+0.35") else None, nod=0.10 + 0.34 * ease(t, T("stops"), T("stops+0.9")), turn=0, hint=(0.12, 0.10, -1.0))
        st.kwalk.matrix_world = g.root.matrix_world
    LAY = tr((X + 0.02, Y - 0.215, 0.105)) @ rot(math.pi / 2, 4, "Y") @ rot(0.5, 4, "Z")
    if w == "lay":                                                # the flowers come down, two old hands let go
        k = ease(t, t0, T("lays+0.75"))
        go = ease(t, T("lays+0.95"), T("lays+1.55"))
        G = Vector((X + 0.02, Y - 0.215, 0.105)) + Vector((-0.02, -0.08, 0.24)) * (1 - k)
        st.fl.matrix_world = tr(G) @ rot(math.pi / 2 - 0.55 * (1 - k), 4, "Y") @ rot(0.5, 4, "Z") @ tr((0, 0, 2 * shake))
        g = st.g["wo"]
        M = tr((X - 0.02, Y - 1.15, -0.48)) @ rot(math.pi, 4, "Z") @ rot(0.62, 4, "X")
        A = (st.fl.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
        up = Vector((0, -0.25, 1)) * 0.16 * go
        hl = hold(g, M, 0, G + A * 0.012 + up, A, (0, 0, -1), 0.070, 0.030, hint=(0.8, 0.5, 0.2)) if (M.to_3x3() @ Vector((-1, 0, 0))).dot(A) > 0 else hold(g, M, 0, G + A * -0.075 + up, A, (0, 0, -1), 0.070, 0.030, hint=(0.8, 0.5, 0.2))
        hr = hold(g, M, 1, G + A * -0.075 + up, A, (0, 0, -1), 0.070, 0.030, hint=(0.8, 0.5, 0.2)) if (M.to_3x3() @ Vector((-1, 0, 0))).dot(A) > 0 else hold(g, M, 1, G + A * 0.012 + up, A, (0, 0, -1), 0.070, 0.030, hint=(0.8, 0.5, 0.2))
        for h in g.hands:
            h.set((0.62 - 0.45 * go,) * 4, 0.55 - 0.45 * go)
        g.pose(M, nod=0.35, hands=(hl, hr), hint=(0.8, 0.5, 0.2))
        st.kwalk.matrix_world = g.root.matrix_world
    if w in ("hang", "name", "you"):
        st.fl.matrix_world = LAY
        g = st.g["wo"]
        k = ease(t, t0, T("hangs+0.95"))
        st.kstone.matrix_world = tr((X, Y, 0.30 * (1 - k)))
        if w == "hang":
            out = ease(t, T("gently-0.10"), T("gently+1.25"))     # smooths the shoulders, then the collar
            back = ease(t, T("tucking-0.15"), T("tucking+0.55"))
            M = tr((X - 0.02, Y - 0.60, 0)) @ rot(math.pi, 4, "Z") @ rot(0.17, 4, "X")
            o = 0.135 + 0.105 * out - 0.135 * back
            z = R.SH + 0.028 - 0.055 * out + 0.055 * back + 0.30 * (1 - k)
            yy = Y - 0.085
            pat = 0.006 * math.sin(t * 9) * back
            hs = [B.grip((X - q * o, yy - 0.03, z + 0.030 + pat), (q * -0.12, 0.96, -0.22 - 0.22 * out * (1 - back)), (0.10 * q, -0.15, -1)) for q in (-1, 1)]
            for h in g.hands:
                h.set((0.20 + 0.25 * (1 - k),) * 4, 0.25)
            g.pose(M, nod=0.42, hands=hs, hint=(0.8, 0.3, -0.5))
            g.look(0, 12, 0.60, 0.10 * back)
        elif w == "name":                                         # she steps out of the light
            d = 1.05 * ease(t, T("name-0.15"), T("d3-0.15"))
            M = tr((X - 0.02 - d, Y - 2.75, 0)) @ rot(math.pi + 0.10 * math.sin(3 * d), 4, "Z")
            g.pose(M, nod=0.10, step=d if 0.01 < d < 1.04 else None)
        else:
            M = tr((X - 0.16, Y - 0.92, 0)) @ rot(math.pi + 0.05, 4, "Z") @ rot(0.03 + 0.006 * math.sin(t * 1.4), 4, "X")
            g.pose(M, nod=0.12 + 0.10 * ease(t, T("slow-0.3"), T("slow+0.4")), turn=0.05, tilt=0.07 * ease(t, T("danny-0.3"), T("danny+0.5")))
            g.look(-3, 3, 0.66, 0.12)
    if w == "dawn":
        st.kstone.matrix_world = tr((X, Y, 0))
    for o in st.kwalk.children:                                   # kneeling, the empty sleeves hang behind her
        if o.name.startswith("k_sleeve"):
            o.hide_render = w == "lay"
    # ---- the car
    steer = 0.0
    if not yard:
        a = [float(K.path(s + q)[2]) for q in (1.0, 4.0)]
        steer = -(a[1] - a[0]) * 7.0 + 0.03 * math.sin(t * 1.7)
    wt = t + (0.51 if w == "ahead" else 0.0)
    if car:
        st.car.pose(wt, steer=steer, mph=2.3 * v * 1.15, wipe=True, tune=0.030 + 0.004 * math.sin(t * 0.6))
    li, amb = st.car.li, 0.028
    dash = {"seat": 1.0, "coat": 1.0, "lap": 1.0, "grey": 0.8, "clock": 0.8}.get(w, 0.45) if car else 0.0
    li["dashl"].energy, li["dashr"].energy = 0.55 * dash, 1.15 * dash if w in RIDE else 0.9 * dash
    trees = 0.72 + 0.28 * math.sin(s * 0.9) * math.sin(s * 0.37 + 1) if w in RIDE else 1.0     # what goes by outside
    li["window"].energy = (75.0 * trees if w in RIDE else 0) if car else 0
    li["front"].energy = (20.0 if w in RIDE else 2.5) if car else 0
    on = 1.0
    if w == "you":                                                # the lamps behind her go out
        on = 1 - ease(t, T("slow+0.35"), T("v3_e+0.35"))
    for l_ in st.car.head:
        l_.energy = 0 if w == "dawn" else {"walk": 3300, "name": 7000, "hang": 4000, "stone": 2600}.get(w, 1700) * on
    st.car.pool.energy = 15000.0 if car and w not in RIDE else 0.0
    # ---- the weather
    st.sun.data.energy = 0.0
    MIST = (0.0150, 0.0290, 0.0345)
    st.sky((0.0200, 0.0375, 0.0440), (0.0042, 0.0084, 0.0112), 1.0)
    st.fill.data.energy = 0
    if w == "dawn":
        MIST = (0.30, 0.37, 0.43)
        st.sky((0.46, 0.50, 0.53), (0.16, 0.23, 0.33), 1.0)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 1.5, (1.0, 0.72, 0.50), 0.12
        st.sun.rotation_euler = Vector((-0.85, 0.35, -0.30)).to_track_quat("-Z", "Y").to_euler()
    BI.mist(MIST)
    cam = f["cam"].translation
    fwd = f["cam"].to_3x3() @ Vector((0, 0, -1))
    back = w in ("stone", "hang", "you")
    if w == "window":
        area(st, (0.9, 1.9, 1.9), (1.62, 0.34, 1.2), 0.8, 16.0, (0.60, 0.82, 1.0))
    if w in ("bend", "ahead"):                                    # the lamps find her
        P = g.root.matrix_world.translation
        d = max(P.length, 5.0)
        area(st, P * (1 - 4.0 / d) + Vector((0, 0, 2.0)), P + Vector((0, 0, 1.0)), 0.6, 26.0 * min(1.0, max(0.0, (d - 9) / 8)), (1.0, 0.92, 0.76))
    if back:                                                      # the lamps draw a line of light round her
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = (2.6 if w != "lay" else 1.6) * on, (1.0, 0.86, 0.62), 0.03
        st.sun.rotation_euler = Vector((0.10, 1.0, -0.16)).to_track_quat("-Z", "Y").to_euler()
    if back:                                                      # a breath of sky on what the lamps leave dark
        area(st, (X + 1.6, Y + 1.9, 2.6), (X - 0.1, Y - 0.5, 0.95), 1.6, {"stone": 26.0, "hang": 34.0, "you": 60.0 * (0.25 + 0.75 * on)}[w], (0.62, 0.78, 0.95))
        amb = 0.05
    if w == "lay":
        area(st, (X + 1.5, Y + 0.3, 1.5), (X, Y - 0.25, 0.15), 0.8, 20.0, (0.60, 0.80, 1.0))
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 1.8, (1.0, 0.86, 0.62), 0.03
        st.sun.rotation_euler = Vector((0.10, 1.0, -0.16)).to_track_quat("-Z", "Y").to_euler()
    for k in range(2):
        L = Vector(K.LAMPS[k]) if yard else Vector((0, 0, 0))
        st.halo[k](L, cam, 1.7, (0.55 * on) if back else 0.0), st.core[k](L + Vector((0, 0.05, 0)), cam, 0.34, (7.0 * on) if back else 0.0)
    st.halo[2](Vector((0.25, 15.0, 0.9)), cam, 6.5, 0.026 if (car and w not in RIDE) or w in ("walk",) else 0.0)
    if w != "dawn":
        gone = s if not yard else 0.0
        st.rain.pose(cam, fwd, t, gone, v, k={"stone": 1.1, "hang": 0.9, "you": 1.0 if on > 0.02 else 0.5, "lay": 0.8, "name": 0.9, "walk": 0.9}.get(w, 0.85) * (0.15 + 0.85 * on), ambient=amb if w not in RIDE else 0.10, inside=car)
    st.sc.view_settings.exposure = {"dawn": 0.0, "seat": 0.85, "coat": 0.85, "lap": 0.7, "grey": 0.85, "clock": 0.5, "window": 1.0, "you": 0.8, "hang": 0.8, "stone": 0.75, "lay": 0.6, "name": -0.1}.get(w, 0.5)
    st.cam_o.data.dof.aperture_fstop = {"bend": 4.0, "seat": 2.8, "coat": 2.8, "grey": 2.8, "lap": 2.8, "clock": 2.8, "window": 2.4, "you": 2.8, "name": 4.0, "hang": 3.5, "lay": 3.5}.get(w, 3.5)


def stand(g, M, fl, t, nod=0.2, turn=0.0, step=None, hint=(0.55, 0.45, -0.60)):
    """On her feet, both hands round the stems."""
    from mathutils import Matrix, Vector
    R3 = M.to_3x3()
    A = R3 @ Vector((0.12, -0.30, 0.95))
    G = M @ Vector((0.0, -0.225, 1.035 + 0.003 * math.sin(t * 2.1)))
    An = A.normalized()
    hl, hr = hold(g, M, 1, G + An * 0.004, A, (-0.5, 0.7, 0), hint=hint), hold(g, M, 0, G - An * 0.078, A, (0.5, 0.7, 0), hint=hint)
    for h in g.hands:
        h.set((0.70, 0.72, 0.73, 0.74), 0.6)
    g.pose(M, nod=nod, turn=turn, hands=(hr, hl), step=step, hint=hint)
    fl.matrix_world = Matrix.Translation(G) @ A.to_track_quat("Z", "Y").to_matrix().to_4x4()


def focus(st, f):
    from mathutils import Vector
    import car as K
    (_, w, *_r), *_q = shot(st.T, f["t"])
    c = f["cam"].translation
    P = {"seat": (0.33, -0.12, 1.12), "coat": (0.30, -0.12, 1.05), "grey": (0.33, -0.12, 1.16), "lap": (0.30, 0.14, 0.82), "clock": (0.215, 0.53, 0.917), "window": (1.60, 0.34, 1.25), "gate": (0.3, 10.0, 1.2), "bridge": (3.5, 22, 1),
         "walk": (0.3, c.y + 2.3, 1.2), "stone": (K.DX - 0.1, K.DY - 0.9, 1.2), "lay": (K.DX, K.DY - 0.22, 0.15), "hang": (K.DX, K.DY - 0.05, 0.85), "name": (K.DX, K.DY - 0.06, 0.6), "you": (K.DX - 0.16, K.DY - 0.95, 1.4), "dawn": (K.DX, K.DY, 0.6)}.get(w)
    if P is None:
        x, y = K.at(K.GIRL, K.OUT)
        P = K.car(where(st.T, f["t"])[0]).inverted() @ Vector((float(x), float(y), 1.2))
    return max(0.25, (Vector(P) - c).length)


def movers(st):
    out = {k: [o for o in g.parts() if not o.name.startswith("h_hair")] for k, g in st.g.items()}
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    out["lilies"] = [o for o in fam(st.fl) if o.type == "MESH"]
    return out, ("rain", "c_drop", "y_halo", "y_core", "y_beam", "h_", "gs", "gw", "fl", "k_", "y_ground", "y_path", "r_bank", "r_shoulder", "r_asphalt", "r_line", "y_tufts", "r_tufts", "c_bench", "c_wiper", "c_w")


E_ = (-0.36, 0.13, 1.215)
SEAT = look((-0.38, 0.06, 1.23), (0.36, -0.06, 1.00), 25)
LAP = look((0.02, 0.04, 1.20), (0.34, 0.13, 0.84), 35)
X, Y = 1.55, 24.0

EP = dict(
    slug="bend", look="dashlight", live=True, sheets=(("c_dashb", "c_door", "c_floor", "c_fire", "c_backrest", "c_roof", "c_head"), (0.30, 0.05, 0.90)), choices=[], spoken={}, build=build, animate=animate, focus=focus, movers=movers,
    black=[("v3_e+0.42", "e1-0.10")],
    camera=[
        (0, *look(E_, (1.00, 9.0, 1.10), 40)), ("a2-0.18", *look(E_, (1.95, 9.0, 1.10), 38)),
        ("a2-0.18", *look((-0.30, 0.10, 1.22), (3.4, 9.0, 1.02), 62, "cut")), ("ride-0.25", *look((-0.30, 0.10, 1.22), (3.7, 9.0, 1.05), 70)),
        ("ride-0.25", *SEAT, "cut"), ("coat-0.35", *look((-0.35, 0.06, 1.23), (0.36, -0.06, 1.00), 27)),
        ("coat-0.35", *look((-0.30, 0.20, 1.24), (0.36, -0.08, 0.98), 27, "cut")), ("morning-0.35", *look((-0.28, 0.18, 1.24), (0.36, -0.08, 0.98), 29)),
        ("morning-0.35", *look((X + 1.45, Y + 1.75, 0.80), (X - 0.05, Y - 0.1, 0.60), 34, "cut")), ("a3-0.25", *look((X + 1.20, Y + 1.50, 0.80), (X - 0.05, Y - 0.1, 0.58), 37)),
        ("a3-0.25", *look(E_, (0.9, 9.0, 0.92), 27, "cut")), ("almost", *look(E_, (1.6, 9.0, 0.95), 27)), ("pouring-0.45", *look(E_, (5.2, 9.0, 1.0), 28)),
        ("pouring-0.45", *look((-0.30, 0.05, 1.20), (1.62, 0.34, 1.16), 36, "cut")), ("b1-0.22", *look((-0.22, 0.06, 1.20), (1.62, 0.34, 1.18), 40)),
        ("b1-0.22", *SEAT, "cut"), ("v1-0.18", *look((-0.30, 0.07, 1.23), (0.36, -0.07, 1.03), 30)),
        ("v1-0.18", *LAP, "cut"), ("v1_e-0.10", *look((0.03, 0.04, 1.17), (0.34, 0.13, 0.84), 37)),
        ("v1_e-0.10", *look(E_, (1.0, 9.0, 0.92), 30, "cut")), ("cemetery-0.30", *look(E_, (1.5, 9.0, 0.92), 33)),
        ("cemetery-0.30", *look(E_, (0.25, 11.0, 1.55), 30, "cut")), ("b3-0.25", *look(E_, (0.25, 11.0, 1.45), 38)),
        ("b3-0.25", *look(E_, (0.8, 9.0, 0.95), 28, "cut")), ("flowers3-0.30", *look(E_, (1.6, 9.0, 0.98), 32)),
        ("flowers3-0.30", *LAP, "cut"), ("b4-0.22", *look((0.03, 0.04, 1.17), (0.34, 0.13, 0.84), 38)),
        ("b4-0.22", *SEAT, "cut"), ("one4-0.62", *look((-0.36, 0.06, 1.23), (0.36, -0.06, 1.00), 26)),
        ("one4-0.62", *SEAT, "cut"), ("c1-0.22", *look((-0.34, 0.06, 1.23), (0.36, -0.06, 1.01), 27)),
        ("c1-0.22", *look((-0.16, 0.05, 1.16), (0.17, 0.53, 0.925), 48, "cut")), ("c2-0.18", *look((-0.08, 0.12, 1.12), (0.20, 0.53, 0.920), 58)),
        ("c2-0.18", *look((-0.34, 0.00, 1.26), (0.36, -0.13, 1.14), 31, "cut")), ("c3-0.25", *look((-0.24, -0.02, 1.26), (0.36, -0.14, 1.18), 36)),
        ("c3-0.25", *SEAT, "cut"), ("hands-0.32", *look((-0.35, 0.06, 1.23), (0.36, -0.06, 1.01), 27)),
        ("hands-0.32", *LAP, "cut"), ("give-0.22", *look((0.04, 0.04, 1.15), (0.34, 0.13, 0.84), 40)),
        ("give-0.22", *look((-0.30, 0.20, 1.24), (0.36, -0.08, 0.98), 27, "cut")), ("this-0.25", *look((-0.28, 0.18, 1.24), (0.36, -0.08, 0.98), 29)),
        ("this-0.25", *look((-0.10, 5.7, 1.55), (0.35, 13.0, 1.05), 27, "cut")), ("d1-0.18", *look((0.05, 9.4, 1.55), (0.45, 17.0, 1.05), 27)),
        ("d1-0.18", *look((X - 0.62, Y + 1.75, 0.98), (X - 0.10, Y - 1.2, 1.00), 30, "cut")), ("lays-0.42", *look((X - 0.55, Y + 1.60, 0.98), (X - 0.08, Y - 1.2, 1.00), 32)),
        ("lays-0.42", *look((X + 0.95, Y - 0.12, 0.60), (X + 0.03, Y - 0.27, 0.17), 34, "cut")), ("hangs-0.55", *look((X + 0.90, Y - 0.12, 0.55), (X + 0.03, Y - 0.26, 0.15), 36)),
        ("hangs-0.55", *look((X + 0.85, Y + 1.25, 1.24), (X - 0.02, Y - 0.10, 0.95), 37, "cut")), ("d2-0.30", *look((X + 0.62, Y + 1.10, 1.18), (X - 0.02, Y - 0.10, 0.92), 41)),
        ("d2-0.30", *look((X + 0.16, Y - 2.10, 1.18), (X, Y, 0.62), 40, "cut")), ("d3", *look((X + 0.05, Y - 1.70, 0.92), (X, Y, 0.57), 45)), ("v3-0.32", *look((X, Y - 1.50, 0.82), (X, Y, 0.56), 48)),
        ("v3-0.32", *look((X + 0.12, Y + 0.42, 1.30), (X - 0.14, Y - 0.95, 1.36), 40, "cut")), ("e1-0.10", *look((X + 0.10, Y + 0.32, 1.30), (X - 0.14, Y - 0.95, 1.37), 44)),
        ("e1-0.10", *look(E_, (0.55, 9.0, 0.98), 32, "cut")), ("end", *look(E_, (1.00, 9.0, 1.10), 40)),
    ],
    mix=[
        # in the car: rain on the roof, wipers, the engine, a radio that always plays the same bars
        ("car_rain", 0, "morning-0.35", 0.42, dict(fade=0.05)), ("wipers", 0, "morning-0.35", 0.26, dict(fade=0.05)), ("car_idle", 0, "morning-0.35", 0.20, dict(fade=0.05)), ("old_radio", 0, "morning-0.35", 0.10, dict(fade=0.05)),
        ("car_door", "ride-0.32", "ride+1.4", 0.42, dict(loop=False, fadein=0.01)), ("wool_coat", "coat-0.30", "coat+1.1", 0.42, dict(loop=False, fadein=0.02)),
        ("dawn", "morning-0.35", "a3-0.25", 0.42, dict(fade=0.10)),
        ("car_rain", "a3-0.25", "pouring-0.45", 0.42, dict(fade=0.05, start=2.0)), ("wipers", "a3-0.25", "b2-0.10", 0.26, dict(fade=0.05)), ("car_idle", "a3-0.25", "b2-0.10", 0.24, dict(fade=0.05)),
        ("car_brake", "almost+0.75", "pouring", 0.40, dict(loop=False, fadein=0.03)), ("rain_yard", "pouring-0.45", "b1-0.22", 0.55, dict(fade=0.05)), ("thunder_far", "pouring+0.2", "b1+3.0", 0.30, dict(loop=False, fadein=0.4, fade=1.0)),
        ("car_door", "gotin-0.10", "gotin+1.4", 0.45, dict(loop=False, fadein=0.01)), ("car_rain", "b1-0.22", "v1_e-0.10", 0.34, dict(fade=0.05, start=4.0)), ("old_radio", "b1+0.8", "b2-0.10", 0.12, dict(fade=0.3)),
        ("car_rain", "v1_e-0.10", "b2-0.10", 0.50, dict(fade=0.05, start=1.0)), ("car_rain", "b2-0.10", "b3-0.25", 0.36, dict(fade=0.05, start=6.0)), ("car_idle", "b2-0.10", "b3-0.25", 0.26, dict(fade=0.05)), ("wipers", "b2-0.10", "b3-0.25", 0.18, dict(fade=0.05)),
        ("car_door", "flowers1-0.75", "flowers1+0.7", 0.34, dict(loop=False, fadein=0.01)), ("gravel_walk", "flowers1-0.20", "b3-0.6", 0.42, dict(fadein=0.1, fade=0.8)), ("iron_gate", "walked-0.15", "walked+2.0", 0.36, dict(loop=False, fadein=0.03)),
        ("car_rain", "b3-0.25", "c1-0.22", 0.40, dict(fade=0.05, start=3.0)), ("wipers", "b3-0.25", "c1-0.22", 0.24, dict(fade=0.05)), ("car_idle", "b3-0.25", "c1-0.22", 0.20, dict(fade=0.05)), ("old_radio", "b3-0.25", "c1-0.22", 0.12, dict(fade=0.04)),
        ("car_door", "again+0.75", "flowers3-0.3", 0.30, dict(loop=False, fadein=0.01)),
        # the radio stops; only the rain is left, further away than it was
        ("car_rain", "c1-0.22", "c3-0.25", 0.30, dict(fade=0.10, lp=700)), ("wipers", "c1-0.22", "c3-0.25", 0.12, dict(fade=0.10, lp=900)),
        ("car_rain", "c3-0.25", "this-0.25", 0.36, dict(fade=0.05, start=7.0)), ("wipers", "c3-0.25", "this-0.25", 0.20, dict(fade=0.05)), ("car_idle", "c3-0.25", "this-0.25", 0.20, dict(fade=0.05)), ("wool_coat", "give-0.10", "give+1.5", 0.45, dict(loop=False, fadein=0.02)),
        ("car_door", "this-0.42", "this+0.9", 0.45, dict(loop=False, fadein=0.01)), ("rain_yard", "this-0.25", "d2-0.30", 0.46, dict(fade=0.05)), ("gravel_walk", "this-0.15", "stops+0.30", 0.50, dict(fadein=0.05, fade=0.15)),
        ("wool_coat", "lays-0.30", "lays+0.9", 0.16, dict(loop=False)), ("wool_coat", "hangs-0.35", "hangs+1.3", 0.46, dict(loop=False, fadein=0.02)), ("wool_coat", "gently+0.1", "gently+1.6", 0.20, dict(loop=False, start=0.6)),
        ("rain_yard", "d2-0.30", "d3-0.10", 0.24, dict(fade=0.5, start=5.0)), ("rain_yard", "d3-0.10", "v3-0.32", 0.07, dict(fade=0.1, lp=1200)),
        ("rain_yard", "v3-0.32", "v3_e+0.42", 0.30, dict(fade=0.3, start=2.0)), ("car_idle", "v3-0.32", "slow+0.9", 0.12, dict(fade=0.7)),
        # and round again
        ("car_rain", "e1-0.10", "end", 0.42, dict(fade=0.03, fadein=0.5)), ("wipers", "driving-0.2", "end", 0.26, dict(fade=0.03)), ("car_idle", "driving-0.3", "end", 0.20, dict(fade=0.03, fadein=0.5)), ("old_radio", "driving", "end", 0.10, dict(fade=0.03, fadein=0.6, start=4.0))],
    sound=dict(drone=[(0, 0.7), ("a2", 0.6), ("morning-0.3", 0.25), ("a3", 0.45), ("pouring", 0.8), ("b1", 0.45), ("v1", 0.9), ("b2", 0.5), ("walked", 0.8), ("b3", 0.5), ("v2", 0.9), ("b4", 0.5), ("c1", 0.8), ("c2", 0.9), ("older", 1.4), ("c3", 0.5), ("this", 0.7), ("d1", 0.6),
                      ("lays", 0.35), ("gently", 0.25), ("d2", 0.8), ("d3-0.2", 1.2), ("d3+0.1", 1.3), ("v3", 0.35), ("slow", 0.45), ("e1", 0.6), ("end", 0.7)],
               booms=[("c2_e+0.05", 0.34), ("d3-0.06", 0.46), ("v3_e+0.42", 0.30)], heart=[("d2-0.2", "d3-0.3")], sting=[]),
    say=[
        dict(id="a1", text="There's a girl on this road. Same bend. Same night. Every single year.", post=0.5, marks={"girl": "girl", "bend": "bend", "night": "night", "every": "every"}),
        dict(id="a2", text="And you know how this story goes. You give her a ride. She's cold, so you lend her your coat. And in the morning... it's hanging on a gravestone.", post=0.5, marks={"ride": "ride", "cold": "cold", "coat": "coat", "morning": "morning", "hanging": "hanging", "grave": "gravestone"}),
        dict(id="a3", text="So the first year, I almost drove right past. But it was pouring.", post=0.45, marks={"almost": "almost", "pouring": "pouring"}),
        dict(id="b1", text="She got in. She barely said a word. Just one thing.", post=0.4, marks={"gotin": "got", "word": "word", "one1": "one"}),
        dict(id="v1", text="Slow down... before the bridge.", voice="girl", post=0.7),
        dict(id="b2", text="At the old cemetery, she asked me to pull over. She took her flowers, said thank you... and walked in through the gate.", post=0.55, marks={"cemetery": "cemetery", "flowers1": "flowers", "thank": "thank", "walked": "walked", "gate": "gate"}),
        dict(id="b3", text="Next year, there she was again. Same bend. Same flowers.", post=0.35, marks={"again": "again", "same3": "same", "flowers3": "flowers"}),
        dict(id="v2", text="Slow down... before the bridge.", voice="girl2", post=0.5),
        dict(id="b4", text="And the year after that. And the one after that.", post=0.7, marks={"one4": "one"}),
        dict(id="c1", text="But there's one thing I never understood.", post=0.35),
        dict(id="c2", text="Ghosts... don't get older.", post=1.0, marks={"older": "older"}),
        dict(id="c3", text="Tonight, her hair is gray. Her hands are shaking. So I give her my coat. And this time... I walk in with her.", post=0.5, marks={"hair": "hair", "hands": "hands", "give": "give", "mycoat": "coat", "this": "this", "walk": "walk"}),
        dict(id="d1", text="She stops at a small white stone. She lays down the flowers. And then she hangs my coat on it. Gently. Like she's tucking somebody in.", post=0.5, marks={"stops": "stops", "lays": "lays", "hangs": "hangs", "gently": "gently", "tucking": "tucking"}),
        dict(id="d2", text="So I look at the name.", post=1.2, marks={"name": "name"}),
        dict(id="d3", text="It's mine.", post=0.9),
        dict(id="v3", text="Same time next year, Danny. Just... slow down.", voice="girl3", post=1.0, marks={"danny": "Danny", "slow": "slow"}),
        dict(id="e1", text="And then it's raining. And I'm driving. And up ahead...", post=0.35, marks={"raining": "raining", "driving": "driving", "ahead": "ahead"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

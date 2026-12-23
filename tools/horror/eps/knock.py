"""Nightmare Minutes EP16: Come In, We're Open (the black-eyed kids). Decision video, no gore.
Folklore (docs/horror/SLATE.md, story 16): two children at a door or a car window at night, polite, with eyes that are black all the way across, who
cannot come in until somebody says they may. The gas station, the dry clothes, the sign and the doormat are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

G, Y = (0.215, 0.50), (-0.235, 0.52)       # where the girl and the boy stand, outside the door
KG, KY = (0.76, 1.34), (0.62, 1.46)        # how big they are, and how big their heads
HM = 60.0                                  # the front door at home


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if d[1] < 0 and y < 0 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# (from, until, name of the shot)
SHOTS = (("0", "a2-0.25", "hook"), ("a2-0.25", "three-0.20", "night"), ("three-0.20", "a3-0.20", "out"), ("a3-0.20", "butthey-0.20", "come"), ("butthey-0.20", "k1-0.25", "knuckles"), ("k1-0.25", "got1", "ask1"),
         ("got1", "rw1", "in1"), ("rw1", "raining-0.40", "ask1"), ("raining-0.40", "completely-0.20", "side"), ("completely-0.20", "b2-0.30", "shoes"), ("b2-0.30", "k2-0.30", "eyes"), ("k2-0.30", "b3-0.25", "say"),
         ("b3-0.25", "shake-0.75", "step"), ("shake-0.75", "k3-0.25", "shake"), ("k3-0.25", "b4-0.20", "already"), ("b4-0.20", "sign-0.12", "points"), ("sign-0.12", "b4_e+0.72", "sign"), ("b4_e+0.72", "w2", "ajar"),
         ("w2", "wont-0.55", "lock"), ("wont-0.55", "w2_e-0.55", "stare"), ("w2_e-0.55", "got2", "unlock"), ("got2", "rw2", "in2"), ("rw2", "d1-0.15", "ajar"), ("d1-0.15", "d1_e+0.35", "flip"), ("d1_e+0.35", "stand-0.55", "stops"),
         ("stand-0.55", "allthey-0.20", "sunrise"), ("allthey-0.20", "d4-0.35", "prints"), ("d4-0.35", "end+9", "home"))
OUTSIDE = ("out", "side", "shoes", "step", "sign", "flip", "prints")
GONE = "gone-0.10"                         # the frame in which they are not there any more


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import eire as E
    import nstage
    import station as Q
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 400
    st.cam_o.data.dof.use_dof = True
    st.sky, st.sc = BI.sky(sc), sc
    m = st.m = Q.mats()
    have = set(bpy.data.objects)
    new = lambda: [o for o in bpy.data.objects if o not in have and o.type != "EMPTY"]    # noqa: E731
    st.shop, st.yard = Q.Shop(m, random.Random(7), sc), Q.Yard(m, random.Random(4), sc)
    st.there = new()
    have = set(bpy.data.objects)
    st.home = Q.Home(m, random.Random(6), sc)
    st.here = new()
    st.girl, st.boy = Q.Kid(m, "kg", *KG, False, 3), Q.Kid(m, "kb", *KY, True, 5)
    import rider as R
    R.tint(m["dress"], (0.58, 0.55, 0.45), 0.93), R.tint(m["knit"], (0.050, 0.095, 0.110)), R.tint(m["hair"], (0.030, 0.020, 0.015))
    st.me = E.myhand("me", m, m["mine"], m["nail"], m["shirt"])
    st.rain = Q.Rain(5200, 1700)
    st.drops = Q.K.Drops("s_drops", 700, 0.79, 1.835, (Q.Vector((0, 0.002, 0.23)), Q.Vector((1, 0, 0)), Q.Vector((0, 0, 1)), Q.Vector((0, 1, 0))), Q.K.glassmat(), 4, (0.0012, 0.0042))
    st.area = []
    for k in range(3):
        li = bpy.data.lights.new(f"fill{k}", "AREA")
        o = bpy.data.objects.new(f"fill{k}", li)
        o.visible_camera = o.visible_glossy = False
        sc.collection.objects.link(o)
        st.area.append(o)
    st.was = None
    st.W = BI.words("knock", ("k1", "k2", "k3", "k4"))
    sc.view_settings.exposure = 0.35
    sc.cycles.transparent_max_bounces = 32
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def knocks(T, t):
    """0 away from the glass, 1 on it: three knocks at each of these times."""
    k = 0.0
    for a in (T("a1") - 0.85, T("a3") - 1.18, T("butthey") + 0.02, T("a3_e") + 0.22):
        for j in range(3):
            u = t - a - 0.30 * j
            k = max(k, math.exp(-(u / 0.060) ** 2))
    return k


def door(T, t, w):
    """How far the shop door stands open, in degrees."""
    if w == "in1":
        return 88 * ease(t, T("got1-0.40"), T("got1+0.80"))
    if w == "ask1" and t < T("rw1"):
        return 88 * ease(t, T("got1-0.40"), T("got1+0.80"))
    if w == "ajar" or w == "points":
        return 13 * ease(t, T("b4_e+0.80"), T("b4_e+1.50"))
    if w in ("flip", "stops", "sunrise"):
        return (13 + 27 * ease(t, T("d1_e+0.10"), T("stops+0.05")) - 40 * ease(t, T("gone-0.10"), T("gone-0.05")))
    return 0.0


def sign(T, t):
    """(0 the street reads OPEN, 1 CLOSED; metres off the glass; sway)"""
    a, b = T("flip-0.12"), T("over+0.12")
    if t < T("d1-0.2"):
        return 0.0, 0.0, 0.0
    s = max(0.0, t - b)
    return ease(t, a, b) + 0.10 * math.exp(-4.5 * s) * math.sin(11 * s) * (s > 0), 0.13 * ease(t, T("grab-0.05"), T("flip-0.10")) * (1 - ease(t, b, b + 0.45)), 0.05 * math.exp(-3 * s) * math.sin(9 * s) * (s > 0)


def animate(st, f):
    import bengal as B
    import birch as BI
    import station as Q
    from mathutils import Matrix, Vector
    T, t, m = st.T, f["t"], st.m
    tr, rot = Matrix.Translation, Matrix.Rotation
    S, C, PI, V3 = math.sin, math.cos, math.pi, Vector
    w, t0, t1 = shot(T, t)
    u = (t - t0) / (t1 - t0)
    cam = f["cam"].translation
    fwd = -(f["cam"].to_3x3() @ V3((0, 0, 1)))
    home = w == "home"
    if home != st.was:
        st.was = home
        for o in st.there:
            o.hide_render = home
        for o in st.here:
            o.hide_render = not home
        for o in (*st.shop.bank, *st.yard.can, *st.yard.red):
            o.energy = 0
    for g in (st.girl, st.boy):
        g.hide()
    # ---- the light
    dw = ease(t, T("sun-0.35"), T("gone-0.25")) if w == "sunrise" else 1.0 if w in ("prints", "home") else 0.0
    mix = lambda a, b: tuple(p * (1 - dw) + q * dw for p, q in zip(a, b))    # noqa: E731
    st.sky(mix((0.018, 0.030, 0.040), (0.98, 0.56, 0.36)), mix((0.004, 0.007, 0.011), (0.20, 0.30, 0.50)), 1.0 - 0.20 * dw)
    st.sun.data.energy, st.sun.data.color = 1.6 * dw, (1.0, 0.70, 0.46)
    d = V3((-0.45, 0.85, -0.30)) if home else V3((0.35, -0.85, -0.24))
    st.sun.matrix_world = d.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sun.data.angle = 0.05
    L = [1.0, 1.0, 1.0]
    neon, fl = 1.0, 1.0 + 0.03 * S(t * 31) * S(t * 7.3)
    if w == "in1":
        q = T("got1")
        L = [1 - (t > q + 0.86), 1 - (t > q + 0.58), 1 - (t > q + 0.30)]
        neon = 1.0
    if w == "in2":
        q = T("got2")
        L = [1 - (t > q + 0.62), 1 - (t > q + 0.98) * (0.55 + 0.45 * (S(t * 71) > -0.2)), 1 - (t > q + 0.30)]
        if t > q + 1.12:
            L[1] = 0.10
    if w in ("sign", "flip"):
        L = [0.8, 0.8, 0.8]
    if not home:
        st.shop.lights([x * fl for x in L], 62)
        st.m["neonk"].inputs["Emission Strength"].default_value = 9.0 * neon
        for li in st.yard.red:
            li.energy = 13 * neon * (1 - 0.6 * dw)
        for li in st.yard.can:
            li.energy = 150 * (1 - 0.9 * dw)
        st.m["canlk"].inputs["Emission Strength"].default_value = 8.0 * (1 - 0.8 * dw)
        st.shop.clock(3.03 + 3.35 * ease(t, T("sun-0.45"), T("gone-0.15")) if w == "sunrise" else 3.03 if t < T("d3") else 6.38)
        st.shop.door.rotation_euler.z = math.radians(door(T, t, w))
        st.shop.bell.rotation_euler.x = 0.5 * sum(math.exp(-3 * (t - b)) * S(17 * (t - b)) for b in (T("got1-0.25"), T("b4_e+0.86")) if t > b)
        st.shop.flip(*sign(T, t))
        turn = ease(t, T("lock+0.02"), T("lock+0.30")) - ease(t, T("w2_e-0.16"), T("w2_e-0.02")) if w in ("lock", "stare", "unlock") else 0.0
        st.shop.turn.rotation_euler.y = PI / 2 * turn
        st.m["mirror"].default_value = 0.62 if w == "in2" and t < T("got2+1.12") else 0.04 if w in ("sign", "flip") else 0.012 if w in ("stops", "sunrise") else 0.075    # half open, the door would mirror a shelf into the forest
    for k in range(3):
        st.area[k].data.energy = 0
    # ---- where they are
    gone = t >= T(GONE) or w == "night"
    kid = lambda g, x, y, **k: g.stand(x, y, **k)    # noqa: E731
    br = 0.004 * S(t * 1.5)
    smile = dict(ask1=0.0 if t > T("rw1") else 0.85 * ease(t, T("comeon"), T("got1-0.2")), in1=1.0, already=0.75 * ease(t, T("already"), T("k3_e+0.2")), points=0.75, ajar=0.9, stare=0.9, in2=1.0, stops=0.9 * (1 - ease(t, T("stops+0.05"), T("stops+0.75"))), home=0.95).get(w, 0.0)
    up = {"hook": 0, "come": 0, "knuckles": 0, "out": 0, "side": 0, "shoes": 0, "step": 1, "eyes": ease(t, T("looksup-0.10"), T("looksup+0.85")), "ask1": 0 if t > T("rw1") else ease(t, T("sure+0.2"), T("comeon+0.7"))}.get(w, 1.0)
    nodg, nody = 0.42 * (1 - up) - 0.10 * up, 0.40 * (1 - up) - 0.20 * up
    lids = 0.30 + 1.15 * up
    kn = knocks(T, t)
    hr = None
    gx, gy, bx_, by = *G, *Y
    if w in ("hook", "come", "knuckles", "out") or w == "ask1" and t < T("k1+0.5"):       # her right hand on the glass
        q = 1 - ease(t, T("a3_e+0.95"), T("k1+0.4"))
        lift = V3((gx - 0.105, 0.165 - 0.045 * kn, 0.985 - 0.008 * kn))
        hr = B.grip(lift * q + V3((gx - 0.155, 0.45, 0.60)) * (1 - q), V3((0.10, -0.50 - 0.45 * (1 - q) * 0, 0.86 * q - 0.8 * (1 - q))), V3((0.35, -0.75, -0.30)))
    hl = None
    if w == "sign":
        gx, gy, bx_ = 0.57, 0.40, 0.10
    if w in ("points", "sign", "ajar"):                # her left hand: at the sign
        q = ease(t, T("points-0.15"), T("points+0.55")) if w == "points" else 1.0 if w == "sign" else 1 - ease(t, T("b4_e+0.75"), T("b4_e+1.3"))
        aim = (Q.SIGN + V3((0, 0.05, -0.02)) - V3((gx + 0.11, gy, 0.95))).normalized()
        a, b = V3((gx + 0.155, 0.45, 0.60)), V3((gx + 0.11, gy, 0.95)) + aim * 0.36
        hl = B.grip(a * (1 - q) + b * q + V3((0, -0.05 * S(PI * q), 0)), V3((0.05, -0.15, -1)) * (1 - q) + aim * q, V3((0.2, 0.2, -1)))
    A = dict(z=0.0, nod=nodg, head=0.0, hands=(hr, hl))
    Bk = dict(z=0.0, nod=nody, head=0.0)
    for h, i in ((st.girl.hands[0], 0), (st.girl.hands[1], 1), (st.boy.hands[0], 2), (st.boy.hands[1], 3)):
        c = [0.72, 0.76, 0.80, 0.84] if i == 0 and hr and w != "ask1" else [0.02, 0.86, 0.90, 0.92] if i == 1 and hl else [0.22, 0.26, 0.30, 0.34]
        h.set([round(x, 3) for x in c], 0.75 if c[1] > 0.5 else 0.25)
    look_ = (0.0, 0.0)
    if home:
        gx, gy, bx_, by = HM + G[0], 0.62, HM + Y[0], 0.66
        A["z"] = Bk["z"] = 0.0
    elif w == "in1":                                           # inside, in the dark
        q = ease(t, T("got1+0.10"), T("got1+0.80"))
        gy, by = 0.50 - 0.85 * q, 0.52 - 0.80 * q
        if t > T("got1+0.98"):
            gx, gy, bx_, by = 0.085, -0.62, -0.115, -0.94
    elif w == "in2":
        if t < T("got2+1.12"):                                 # behind you: only the glass shows them
            gx, gy, bx_, by, A["turn"], Bk["turn"] = 0.26, -2.35, -0.20, -2.30, PI, PI
        else:
            gx, gy, bx_, by, A["turn"], Bk["turn"] = -0.085, -2.12, 0.115, -1.80, PI, PI
    elif w == "sign":
        pass
    elif w == "stops":
        gy, by = 0.46, 0.48
    elif w == "step":
        gy, by = 0.300, 0.285
    jaw = min(1.0, 1.7 * BI.talk(st.W, t))
    if not gone or home:
        A["hint"] = (0.55, 0.45, -0.60)
        kid(st.girl, gx, gy + br, **A), kid(st.boy, bx_, by - br, **Bk)
        for g, k in ((st.girl, 1.0), (st.boy, 0.8)):
            g.look(*look_, lids=lids, mouth=smile * k * (1 - 0.35 * jaw * (g is st.girl)), jaw=jaw if g is st.girl else 0.0)
    # ---- your hand
    me = None
    curl, thumb = [0.55, 0.60, 0.66, 0.70], 0.72
    if w == "lock":
        q = ease(t, T("lock-0.55"), T("lock-0.05")) - ease(t, T("lock+0.55"), T("lock+1.1"))
        at = V3((-0.398, -0.175, 1.170))
        me = tr(at + V3((0.10, -0.40, -0.22)) * (1 - q)) @ rot(-PI / 2 * turn * 0.75, 4, "Y") @ B.grip(V3((0, 0, 0)), V3((-0.10, 0.97, 0.16)), V3((-1, -0.05, 0.1)))
        curl, thumb = [0.42, 0.52, 0.66, 0.72], 0.62
    elif w == "flip":
        q = ease(t, T("grab-0.45"), T("grab-0.02")) - ease(t, T("flip+0.02"), T("flip+0.55"))
        a, o, sw = sign(T, t)
        at = Q.SIGN + V3((0.115, -0.050 - 0.13 * ease(t, T("grab-0.05"), T("flip-0.10")), -0.215))
        me = B.grip(at + V3((0.03, -0.30, -0.42)) * (1 - q), V3((-0.12, 0.30, 0.95)), V3((-0.25, 0.95, -0.2)))
        curl, thumb = [0.50, 0.54, 0.58, 0.62], 0.35
    st.me.set(curl, thumb), st.me.place(me)
    # ---- rain, drops on the door
    wet = 1 - ease(t, T("sun-0.35"), T("sun+0.55")) if w == "sunrise" else 0.0 if w in ("prints", "home") else 1.0
    st.rain.o.hide_render = wet <= 0
    if wet > 0:
        st.rain.fall(cam, fwd, t, (2.4 if w in OUTSIDE else 1.25) * wet, keep=() if w == "night" else ((*G, 0.27), (*Y, 0.24)), edge=0.12)
    if not home:
        P = st.shop.door.matrix_basis
        st.drops.frame = [P @ V3((-0.475, 0.003, 0.23)), P.to_3x3() @ V3((1, 0, 0)), V3((0, 0, 1)), P.to_3x3() @ V3((0, 1, 0))]
        st.drops.pose(t, wipe=False, run=1.0 if wet > 0 else 0.0)
    st.drops.o.hide_render = home
    for i, (e, p, (x, y), k) in enumerate(zip(st.yard.dry, st.yard.patch, (G, Y), (KG[0], KY[0]))):      # dry under their shoes
        e.matrix_world = tr((x, y, 0.0026)) @ Matrix.Diagonal((1, -1, 1, 1)) @ Matrix.Scale(k * 1.14, 4) if w == "prints" else Q.FAR
        p.matrix_world = tr((x, y - 0.02, 0.0022 + 0.0008 * i)) if w in ("side", "shoes", "hook", "ask1") else Q.FAR
    # ---- a little help from the side
    if w in ("hook", "ask1", "come", "knuckles", "eyes", "say", "shake", "already", "points", "ajar", "stare", "stops") and not gone:
        fill(st, 0, (0.0, -0.30 if w == "eyes" else -0.55, 2.05), (0.0, 0.55, 1.05), 0.7, 5.0 if w != "eyes" else 4.0, (0.80, 1.0, 0.88))
        fill(st, 1, (1.3, 1.5, 1.7), (0.0, 0.5, 1.0), 0.5, 9.0, (1.0, 0.10, 0.10))
    elif w == "in1" and t > T("got1+0.86"):
        fill(st, 0, (0.55, -1.35, 0.75), (0.0, -0.72, 1.15), 0.30, 2.6, (0.72, 1.0, 0.86))
        fill(st, 1, (-0.8, -0.2, 1.7), (0, -0.7, 1.1), 0.4, 10.0, (1.0, 0.08, 0.08))
    elif w == "in2" and t > T("got2+1.12"):
        fill(st, 0, (0.55, -1.38, 0.75), (0.0, -2.0, 1.15), 0.30, 2.6, (0.72, 1.0, 0.86))
        fill(st, 1, (-0.8, -2.5, 1.7), (0, -2.0, 1.1), 0.4, 10.0, (1.0, 0.08, 0.08))
    elif w == "in2":
        fill(st, 0, (0.0, -1.75, 2.1), (0.0, -2.3, 1.0), 0.5, 10.0, (0.80, 1.0, 0.88))
    elif w in ("sign", "flip"):
        fill(st, 0, (1.7, 1.5, 2.1), (0.93, 0, 1.4), 0.6, 13.0, (0.90, 1.0, 0.95))
    elif w in ("side", "shoes", "step"):
        fill(st, 0, (1.4, 2.4, 1.9), (0.0, 0.5, 0.3), 0.8, 16.0, (0.85, 1.0, 0.95))
        fill(st, 1, (-1.4, 0.5, 1.5), (0.0, 0.5, 0.5), 0.5, 9.0, (1.0, 0.10, 0.10))
    elif home:
        fill(st, 0, (HM + 0.3, -1.6, 1.9), (HM, 0.6, 1.0), 0.8, 9.0, (1.0, 0.86, 0.74))
        fill(st, 1, (HM - 0.25, -0.35, 1.75), (HM, 0.62, 0.95), 0.4, 11.0 * ease(t, T("d5_e+0.55"), T("k4-0.05")), (1.0, 0.80, 0.62))
    # ---- home
    if home:
        op = 78 * ease(t, T("d5_e+0.55"), T("k4-0.05"))
        st.home.door.rotation_euler.z = math.radians(op)
        st.home.lampk.inputs["Emission Strength"].default_value = 4.0
        s0 = ease(t, T("nosign-0.3"), T("nosign+0.7"))
        for s, e in zip((-1, 1), st.home.boots):
            back = 0.75 * ease(t, T("d5_e+0.75"), T("d5_e+1.35"))
            e.matrix_world = tr((HM + s * 0.115, -0.735 - back - 1.6 * (1 - s0), 0.018 if back < 0.02 and s0 > 0.98 else 0.0)) @ rot(-s * 0.10, 4, "Z")


def focus(st, f):
    from mathutils import Vector
    w, *_ = shot(st.T, f["t"])
    c, T, t = f["cam"].translation, st.T, f["t"]
    P = {"night": (0, 0, 1.4), "knuckles": (0.10, 0.10, 1.10), "shoes": (0.0, 0.42, 0.05), "step": (0.05, 0.16, 0.05), "sign": (0.93, 0, 1.40), "flip": (0.93, 0, 1.40), "lock": (-0.43, 0, 1.2), "unlock": (-0.43, 0, 1.2), "prints": (0, 0.42, 0), "eyes": (0.21, 0.42, 1.2), "already": (0.21, 0.42, 1.2),
         "sunrise": (0, 0.3, 1.2)}.get(w, (0, 0.45, 1.1))
    if w == "in1" and t > T("got1+0.98"):
        P = (0.1, -0.80, 1.15)
    if w == "in2":
        P = (0, 2.4, 1.1) if t < T("got2+1.12") else (0.0, -1.95, 1.15)
    if w == "home":
        P = (HM, 0.0, 1.2) if t < T("down-0.1") else (HM, -0.42, 0.02) if t < T("d5_e+0.75") else (HM, 0.55, 1.1)
    return max(0.2, (Vector(P) - c).length)


def movers(st):
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    mesh = lambda *r: [o for q in r for o in fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    out = {"girl": [o for o in st.girl.parts() if not o.name.startswith("h_hair")], "boy": st.boy.parts(), "me": mesh(st.me.root), "sign": mesh(st.shop.sign), "door": mesh(st.shop.door), "hdoor": mesh(st.home.door), "bootl": mesh(st.home.boots[0]), "bootr": mesh(st.home.boots[1])}
    return out, ("rain", "s_drops", "h_hair", "shop_string", "yard_foot", "shop_neon", "yard_asph", "yard_walk", "shop_floor", "shop_pane", "home_mat", "home_plank", "home_welcome")


HOOK = look((0.0, -1.80, 1.36), (0.0, 0.5, 0.92), 37)
LAST = look((HM, -1.72, 1.36), (HM, 0.62, 0.92), 37)
ASK = look((0.0, -1.16, 1.33), (0.0, 0.5, 1.03), 40)
AJAR = look((0.02, -1.60, 1.40), (0.0, 0.4, 1.02), 37)
SGN = look((1.16, 1.18, 1.44), (0.90, 0.0, 1.375), 52)


def raps(a, g):
    """Three knocks, on the frames where her knuckles touch the glass."""
    return [("knock_glass", f"{a}+{0.30 * j:.2f}", f"{a}+{0.30 * j + 0.28:.2f}", g, dict(loop=False, fadein=0.002, fade=0.05, start=1.10)) for j in range(3)]


def clunk(a, g):
    return ("lights_out", a, a[:4] + f"+{float(a[5:]) + 1.2:.2f}", g, dict(loop=False, fadein=0.002, fade=0.4))


EP = dict(
    slug="knock", look="fluoro", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True,
    pairs=[("girl", "boy"), ("boy", "girl"), ("door", "girl"), ("door", "boy"), ("girl", "door"), ("boy", "door"), ("me", "sign"), ("me", "door"), ("sign", "girl"), ("bootl", "bootr"), ("hdoor", "girl"), ("hdoor", "boy"), ("hdoor", "bootl")],
    black=[("got1+1.60", "rw1"), ("got2+1.62", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.78", "rw2")],
    camera=[
        (0, *HOOK), ("a2-0.25", *look((0.0, -1.62, 1.35), (0.0, 0.5, 0.95), 38)),
        ("a2-0.25", *look((0.20, -6.25, 1.62), (0.02, 0, 1.36), 25, "cut")), ("three-0.20", *look((0.17, -5.95, 1.60), (0.02, 0, 1.38), 26)),
        ("three-0.20", *look((-1.55, 5.90, 1.55), (0.12, 0, 1.36), 27, "cut")), ("a3-0.20", *look((-1.30, 5.35, 1.55), (0.12, 0, 1.36), 28)),
        ("a3-0.20", *look((0.05, -3.30, 1.52), (0.0, 0.5, 1.02), 31, "cut")), ("butthey-0.20", *look((0.0, -2.00, 1.46), (0.0, 0.5, 1.00), 35)),
        ("butthey-0.20", *look((-0.20, -0.72, 1.22), (0.12, 0.30, 1.02), 38, "cut")), ("k1-0.25", *look((-0.18, -0.68, 1.22), (0.12, 0.30, 1.03), 39)),
        ("k1-0.25", *look((0.0, -1.28, 1.35), (0.0, 0.5, 1.02), 39, "cut")), ("c1", *ASK), ("w1", *ASK), ("sure", *ASK), ("got1", *look((0.0, -1.30, 1.34), (0.0, 0.5, 1.03), 39)),
        ("got1", *look((0.0, -1.36, 1.34), (0.0, 0.3, 1.04), 36, "cut")), ("got1+0.96", *look((0.0, -1.50, 1.33), (0.0, 0.0, 1.10), 34)), ("got1+0.98", *look((0.0, -1.62, 1.26), (0.0, -0.75, 0.98), 34, "cut")), ("rw1", *look((0.0, -1.46, 1.24), (0.0, -0.75, 0.99), 35)),
        ("rw1", "@c1", "cut"), ("b1", "@c1"), ("raining-0.40", *look((0.0, -1.00, 1.31), (0.0, 0.5, 1.04), 41)),
        ("raining-0.40", *look((-1.72, 2.05, 0.95), (0.02, 0.42, 0.78), 33, "cut")), ("completely-0.20", *look((-1.60, 2.10, 0.92), (0.02, 0.42, 0.74), 34)),
        ("completely-0.20", *look((-0.75, 1.62, 0.78), (0.0, 0.46, 0.13), 33, "cut")), ("b2-0.30", *look((-0.62, 1.46, 0.70), (0.0, 0.46, 0.13), 34)),
        ("b2-0.30", *look((0.10, -0.62, 1.30), (0.205, 0.45, 1.16), 44, "cut")), ("eyes", *look((0.13, -0.50, 1.28), (0.21, 0.45, 1.185), 48)), ("k2-0.30", *look((0.16, -0.36, 1.25), (0.215, 0.45, 1.20), 54)),
        ("k2-0.30", *look((0.0, -1.02, 1.30), (0.0, 0.5, 1.05), 41, "cut")), ("b3-0.25", *look((0.0, -0.92, 1.29), (0.0, 0.5, 1.06), 42)),
        ("b3-0.25", *look((-0.92, 0.46, 0.13), (0.0, 0.175, 0.085), 30, "cut")), ("shake-0.75", *look((-0.84, 0.43, 0.12), (0.0, 0.175, 0.080), 31)),
        ("shake-0.75", *look((0.0, -1.00, 1.30), (0.0, 0.5, 1.05), 40, "cut")), ("shake-0.10", *look((0.0, -0.99, 1.30), (0.0, 0.5, 1.05), 40)), ("shake+0.16", *look((0.0, -0.99, 1.30), (-0.17, 0.5, 1.05), 40)), ("shake+0.44", *look((0.0, -0.98, 1.30), (0.17, 0.5, 1.05), 40)),
        ("shake+0.72", *look((0.0, -0.98, 1.30), (-0.13, 0.5, 1.05), 40)), ("shake+0.98", *look((0.0, -0.97, 1.30), (0.0, 0.5, 1.05), 40)), ("k3-0.25", *look((0.0, -0.96, 1.30), (0.0, 0.5, 1.05), 40)),
        ("k3-0.25", *look((0.12, -0.46, 1.27), (0.21, 0.45, 1.185), 48, "cut")), ("b4-0.20", *look((0.14, -0.38, 1.26), (0.212, 0.45, 1.195), 51)),
        ("b4-0.20", *look((0.06, -1.34, 1.36), (0.10, 0.5, 1.06), 37, "cut")), ("points+0.1", *look((0.08, -1.34, 1.36), (0.16, 0.5, 1.08), 37)), ("sign-0.12", *look((0.70, -1.36, 1.37), (0.52, 0.3, 1.13), 35)),
        ("sign-0.12", *look((1.24, 1.30, 1.46), (0.88, 0.0, 1.365), 48, "cut")), ("b4_e+0.72", *SGN),
        ("b4_e+0.72", *look((0.02, -1.66, 1.40), (0.0, 0.4, 1.02), 36, "cut")), ("c2", *AJAR), ("w2", *AJAR),
        ("w2", *look((-0.10, -0.86, 1.36), (-0.40, 0.0, 1.17), 38, "cut")), ("wont-0.55", *look((-0.12, -0.80, 1.35), (-0.41, 0.0, 1.17), 40)),
        ("wont-0.55", *look((0.0, -1.12, 1.32), (0.0, 0.5, 1.04), 39, "cut")), ("w2_e-0.55", *look((0.0, -1.02, 1.31), (0.0, 0.5, 1.05), 40)),
        ("w2_e-0.55", *look((-0.22, -0.52, 1.28), (-0.42, 0.0, 1.19), 44, "cut")), ("got2", *look((-0.23, -0.48, 1.27), (-0.42, 0.0, 1.19), 46)),
        ("got2", *look((0.0, -1.28, 1.42), (0.0, 1.0, 1.24), 36, "cut")), ("got2+1.10", *look((0.0, -1.22, 1.42), (0.0, 1.0, 1.24), 37)), ("got2+1.12", *look((0.0, -1.12, 1.26), (0.0, -2.0, 0.98), 34, "cut")), ("rw2", *look((0.0, -1.27, 1.24), (0.0, -2.0, 0.99), 35)),
        ("rw2", "@c2", "cut"), ("d1-0.15", "@c2"),
        ("d1-0.15", *SGN, "cut"), ("d1_e+0.35", *look((1.12, 1.10, 1.43), (0.91, 0.0, 1.375), 54)),
        ("d1_e+0.35", *look((-0.04, -1.86, 1.42), (0.0, 0.3, 1.02), 35, "cut")), ("stops+0.05", *look((-0.04, -1.98, 1.42), (0.0, 0.3, 1.02), 35)), ("stand-0.55", *look((-0.04, -1.92, 1.42), (0.0, 0.3, 1.03), 36)),
        ("stand-0.55", *look((0.10, -4.35, 1.55), (0.0, 0.2, 1.36), 33, "cut")), ("allthey-0.20", *look((0.08, -4.05, 1.55), (0.0, 0.2, 1.36), 34)),
        ("allthey-0.20", *look((0.06, 1.95, 1.46), (0.0, 0.44, 0.0), 34, "cut")), ("d4-0.35", *look((0.02, 1.55, 1.10), (0.0, 0.43, 0.0), 35)),
        ("d4-0.35", *look((HM + 0.30, -3.70, 1.60), (HM, 0.0, 1.22), 30, "cut")), ("check", *look((HM + 0.16, -2.55, 1.58), (HM, 0.0, 1.30), 31)), ("nosign-0.2", *look((HM + 0.06, -1.55, 1.57), (HM + 0.02, 0.0, 1.62), 31)),
        ("nosign+0.7", *look((HM, -1.02, 1.56), (HM, 0.0, 1.42), 31)), ("down-0.30", *look((HM, -0.98, 1.56), (HM, 0.0, 1.36), 31)), ("down+0.30", *look((HM, -0.94, 1.52), (HM, -0.34, 0.0), 31)), ("d5_e+0.62", *look((HM, -0.94, 1.51), (HM, -0.335, 0.0), 32)),
        ("d5_e+1.40", *look((HM, -1.62, 1.40), (HM, 0.62, 0.95), 36)), ("k4+0.3", *LAST), ("end", *LAST),
    ],
    choices=[dict(id="c1", title="WHAT DO YOU SAY?", a="SURE, COME IN", b="SAY NOTHING", wrong="a", rewind="rw1", again="b1-0.15"),
             dict(id="c2", title="WHAT DO YOU DO?", a="LOCK THE DOOR", b="FLIP THE SIGN", wrong="a", rewind="rw2", again="d1-0.15")],
    mix=[
        *raps("a1-0.85", 1.00), *raps("a3-1.18", 0.55), *raps("butthey+0.02", 1.10), *raps("a3_e+0.22", 0.95),
        ("rain_shop", 0, "three-0.20", 0.42, dict(fade=0.05, fadein=0.02)), ("shop_hum", 0, "three-0.20", 0.26, dict(fade=0.05, fadein=0.02)),
        ("rain_out", "three-0.20", "a3-0.20", 0.55, dict(fade=0.05, fadein=0.05)), ("thunder_far", "three-0.10", "a3+2.0", 0.35, dict(loop=False, fade=0.6)),
        ("rain_shop", "a3-0.20", "got1", 0.38, dict(fade=0.05, fadein=0.05, start=3.0)), ("shop_hum", "a3-0.20", "got1+0.30", 0.28, dict(fade=0.02, fadein=0.05, start=2.0)),
        ("shop_bell", "got1-0.27", "got1+1.6", 0.62, dict(loop=False, fadein=0.004, start=0.10)), ("door_glass", "got1-0.40", "got1+1.2", 0.55, dict(loop=False, fadein=0.02, start=0.85)), ("rain_out", "got1-0.30", "rw1", 0.50, dict(fade=0.05, fadein=0.5)),
        clunk("got1+0.30", 0.85), clunk("got1+0.58", 1.05), clunk("got1+0.86", 1.35), ("snicker", "got1+0.98", "rw1", 0.55, dict(loop=False, fadein=0.02)),
        ("rain_shop", "b1-0.15", "raining-0.40", 0.36, dict(fade=0.05)), ("shop_hum", "b1-0.15", "raining-0.40", 0.26, dict(fade=0.05)), ("rain_out", "raining-0.40", "b2-0.30", 0.60, dict(fade=0.05, fadein=0.05, start=2.0)),
        ("rain_shop", "b2-0.30", "b3-0.25", 0.30, dict(fade=0.05, start=5.0)), ("shop_hum", "b2-0.30", "b3-0.25", 0.30, dict(fade=0.05, start=1.0)),
        ("rain_out", "b3-0.25", "shake-0.75", 0.55, dict(fade=0.05, fadein=0.05, start=4.0)), ("rain_shop", "shake-0.75", "sign-0.12", 0.30, dict(fade=0.05, start=1.0)), ("shop_hum", "shake-0.75", "sign-0.12", 0.30, dict(fade=0.05, start=4.0)),
        ("rain_out", "sign-0.12", "b4_e+0.72", 0.60, dict(fade=0.05, fadein=0.03, start=6.0)), ("rain_shop", "b4_e+0.72", "got2", 0.34, dict(fade=0.05, start=2.0)), ("shop_hum", "b4_e+0.72", "got2+0.30", 0.28, dict(fade=0.02, start=2.0)),
        ("shop_bell", "b4_e+0.84", "c2+0.6", 0.40, dict(loop=False, fadein=0.004, start=0.10)), ("door_glass", "b4_e+0.80", "c2+0.8", 0.40, dict(loop=False, fadein=0.02, start=1.05)),
        ("lock_snap", "lock+0.06", "lock+0.9", 0.90, dict(loop=False, fadein=0.004)), ("lock_snap", "w2_e-0.19", "w2_e+0.6", 1.15, dict(loop=False, fadein=0.004, rate=0.88)),
        clunk("got2+0.30", 0.95), clunk("got2+0.62", 1.15), clunk("got2+0.98", 1.40), ("rain_shop", "got2", "rw2", 0.30, dict(fade=0.05)), ("snicker", "got2+1.10", "rw2", 0.60, dict(loop=False, fadein=0.02, rate=0.94)),
        ("rain_out", "d1-0.15", "d1_e+0.35", 0.55, dict(fade=0.05, fadein=0.05, start=3.0)), ("sign_flip", "grab-0.05", "grab+0.35", 0.70, dict(loop=False, fadein=0.004, start=0.04)), ("sign_flip", "over+0.08", "over+0.7", 1.10, dict(loop=False, fadein=0.004, start=0.94)),
        ("door_glass", "d1_e+0.12", "stops+0.06", 0.65, dict(loop=False, fade=0.03, fadein=0.02, start=0.95)), ("rain_shop", "d1_e+0.35", "sun+0.5", 0.32, dict(fade=1.1, start=6.0)), ("shop_hum", "d1_e+0.35", "allthey-0.20", 0.22, dict(fade=0.1, start=5.0)),
        ("dawn", "sun-0.2", "d5_e+0.55", 0.40, dict(fade=0.3, fadein=1.2)), ("slow_drips", "allthey-0.20", "d4-0.35", 0.45, dict(fade=0.05, fadein=0.05)),
        ("porch_steps", "d4-0.30", "nosign+0.55", 0.42, dict(fade=0.2)), ("home_door", "d5_e+0.50", "k4+0.7", 0.85, dict(loop=False, fadein=0.02, start=1.20)), ("rain_shop", "k4-0.3", "end", 0.24, dict(fade=0.02, fadein=1.0)),
    ],
    sound=dict(drone=[(0, 0.7), ("a2", 0.4), ("three", 0.5), ("a3", 0.7), ("k1", 0.9), ("c1", 0.9), ("w1", 0.5), ("got1", 1.0), ("got1+0.98", 1.9), ("rw1", 0.1), ("b1", 0.5), ("completely", 0.8), ("b2", 0.7), ("eyes", 1.5), ("k2", 0.9), ("b3", 0.6), ("k3", 1.1), ("b4", 0.8), ("sign", 1.3),
                      ("c2", 0.9), ("w2", 0.6), ("w2_e-0.3", 0.15), ("got2", 1.0), ("got2+1.12", 1.9), ("rw2", 0.1), ("d1", 0.8), ("over", 0.9), ("stops", 0.10), ("stand", 0.4), ("sun", 0.2), ("allthey", 0.3), ("dryones", 0.7), ("d4", 0.2), ("nosign", 0.15), ("down+0.3", 1.0), ("d5_e+0.6", 0.5), ("k4", 1.4), ("end", 0.8)],
               booms=[("completely-0.20", 0.30), ("eyes-0.02", 0.62), ("k3_e-0.05", 0.34), ("sign-0.10", 0.55), ("stops+0.02", 0.40), ("dryones-0.05", 0.34), ("down+0.24", 0.55)], heart=[("c1", "c1_e"), ("c2", "c2_e"), ("w2_e-0.5", "got2")], sting=[]),
    say=[
        dict(id="a1", text="If two kids knock on a door that isn't even locked... don't tell them to come in.", pre=1.05, post=0.6, marks={"kids": "kids", "locked": "locked", "dont": "don't"}),
        dict(id="a2", text="You work nights, at a gas station off the highway. It's three A.M., and it's pouring.", post=0.55, marks={"nights": "nights", "highway": "highway", "three": "three", "pouring": "pouring"}),
        dict(id="a3", text="There are two kids at the door. They could just walk in. But they knock.", post=1.15, marks={"door": "door", "walk": "walk", "butthey": "but"}),
        dict(id="k1", text="Can we come in? We need to call our mom.", voice="kid", post=0.8, marks={"call": "call"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You say... sure. Come on in.", post=0.5, marks={"sure": "sure", "comeon": "come"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="So you say nothing. You just look. It's been raining all night... and they're completely dry.", pre=1.7, post=0.8, marks={"look1": "look", "raining": "raining", "completely": "completely", "dry": "dry"}),
        dict(id="b2", text="Then the girl looks up. And her eyes are black. All the way across.", post=0.8, marks={"looksup": "looks", "eyes": "eyes", "black1": "black"}),
        dict(id="k2", text="You have to say it's okay.", voice="kid", post=0.7),
        dict(id="b3", text="They can't come in unless you invite them. So you shake your head.", post=0.6, marks={"rule": "can't", "invite": "invite", "shake": "shake"}),
        dict(id="k3", text="But you already did.", voice="kid", post=0.5, marks={"already": "already"}),
        dict(id="b4", text="And she points... at the sign.", post=1.9, marks={"points": "points", "sign": "sign"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You lock the door. But a lock won't stop somebody you've already invited.", post=0.6, marks={"lock": "lock", "wont": "won't", "invited": "invited"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="So you grab the sign... and you flip it over.", pre=1.7, post=1.3, marks={"grab": "grab", "flip": "flip", "over": "over"}),
        dict(id="d2", text="And the door stops. They just stand there, till the sun comes up.", post=0.7, marks={"stops": "stops", "stand": "stand", "sun": "sun"}),
        dict(id="d3", text="And then they're gone. All they leave is four little footprints on the wet ground. Dry ones.", post=0.8, marks={"gone": "gone", "allthey": "all", "four": "four", "dryones": "dry"}),
        dict(id="d4", text="So you drive home. And you check your own front door. No sign.", post=0.9, marks={"home": "home", "check": "check", "nosign": "no"}),
        dict(id="d5", text="And then... you look down.", post=1.9, marks={"down": "down"}),
        dict(id="k4", text="Thank you for having us.", voice="kid", pre=0.2, post=1.0),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

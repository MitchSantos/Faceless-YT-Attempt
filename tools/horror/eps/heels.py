"""Nightmare Minutes EP49, decision: As Long as You Can Hear Her Heels (Madam Koi Koi, the ghost of Nigerian boarding schools). No gore.
Folklore (docs/horror/SLATE.md, story 49): a teacher in red high heels walks the dormitories at night; you know her by the sound of her shoes, koi, koi, koi.
Amaka, Ify, the greeting, the way to the gate and the last rung of the ladder are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

MOON, LAMP, SOFT = (0.72, 0.80, 1.0), (1.0, 0.80, 0.54), (1.0, 0.92, 0.80)
YX, GY, BLX, MY = 60.0, -14.0, 120.0, 9.0                       # as in koi.py
AM = (-0.34, 8.97)                                              # where she stands, at my bed
PACE = 0.56


def look(p, q, ln, *cut, roll=0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            return p + (q - p) * ease(t, a, b)
    return keys[-1][1]


SHOTS = (("0", "b1-0.25", "hook"), ("b1-0.25", "first-0.12", "yard"), ("first-0.12", "rules-0.10", "aisle"), ("rules-0.10", "hid-0.15", "ify1"), ("hid-0.15", "left-0.12", "hide"), ("left-0.12", "i2-0.20", "gone"),
         ("i2-0.20", "hear-0.10", "clock"), ("hear-0.10", "b3-0.20", "ify2"), ("b3-0.20", "i4-0.20", "name"), ("i4-0.20", "d1-0.25", "ify3"), ("d1-0.25", "d2-0.15", "clock2"), ("d2-0.15", "stop-0.10", "nets"),
         ("stop-0.10", "w1-0.10", "ask1"), ("w1-0.10", "rw1", "under"), ("rw1", "e1-0.10", "ask1"), ("e1-0.10", "e2-0.20", "sit"), ("e2-0.20", "big-0.10", "girl"), ("big-0.10", "m1-0.20", "big"), ("m1-0.20", "e3-0.20", "plea"),
         ("e3-0.20", "e4-0.15", "prints"), ("e4-0.15", "w2-0.10", "ask2"), ("w2-0.10", "cant-0.10", "pull"), ("cant-0.10", "rw2", "yours"), ("rw2", "f1-0.10", "ask2"), ("f1-0.10", "take-0.12", "whose"), ("take-0.12", "f2-0.20", "hand"),
         ("f2-0.20", "f3-0.20", "walk"), ("f3-0.20", "steps-0.05", "gate"), ("steps-0.05", "f4-0.20", "out"), ("f4-0.20", "m3-0.25", "stepin"), ("m3-0.25", "g1-0.25", "away"), ("g1-0.25", "none-0.10", "clock3"),
         ("none-0.10", "g2-0.20", "empty"), ("g2-0.20", "g3-0.25", "down"), ("g3-0.25", "end+9", "last"))
LIT = ("aisle", "ify1", "hide")                                 # before lights out
BED = ("ify1", "ify2", "ify3", "ask1", "sit")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import car as K
    import koi as Y
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 900
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = Y.mats()
    rng = random.Random(12)
    st.dorm, st.yard, st.un = Y.Dorm(m, rng, sc), Y.Yard(m, rng), Y.Under(m)
    st.am, st.me2, st.ma = Y.Walker(m, "am", "girl"), Y.Walker(m, "mg", "girl", "gown2"), Y.Walker(m, "ma", "madam")
    st.ify = Y.Ify(m)
    st.pair = [Y.pump(f"pair{j}", m, s) for j, s in enumerate((-1, 1))]
    st.my = {k: Y.sleeve("me_" + k, m, s, "gown2") for k, s in (("l", -1), ("r", 1))}
    st.other, st.hers = Y.sleeve("ot_r", m, 1), Y.sleeve("ma_h", m, 1, "blouse", "skin3", "rednail")
    # what she leaves on the floor: shoe and bare foot, side by side
    it, it2 = [], []
    for k in range(20):
        y, j = AM[1] + 0.55 + 0.34 * k, k % 2
        s = (-1, 1)[j]
        it.append(("shoe", -0.30 + s * 0.052, y + 0.012 * math.sin(5.0 * k), 0.05 * math.sin(3.0 * k), s, 0.86))
        it2.append(("bare", -0.02 + s * 0.080, y + 0.10 + 0.015 * math.sin(4.0 * k), 0.05 * math.sin(2.0 * k + 1), s, 1.10))
    st.prints = [Y.prints("o_prints", it, m["print"]), Y.prints("o_printb", it2, m["print"])]
    for o in st.prints:
        o.location.z = 0.0012
    st.track = Y.prints("o_track", [("bare", YX + (-1, 1)[k % 2] * 0.075, -7.4 - 0.40 * k, 0.04 * math.sin(3 * k), (-1, 1)[k % 2], 1.10) for k in range(12)], m["track"])
    st.track.location.z = 0.012
    font = str(HERE.parents[1] / "assets/fonts/HomemadeApple.ttf")
    st.name = K.text("o_name", "Amaka", 0.115, m["pencil"], (-3.046, 9.02, 1.86), (math.pi / 2, 0, math.pi / 2), None, 0.0004, font)
    w = sc.world.node_tree
    bg = next(n for n in w.nodes if n.type == "BACKGROUND")
    ray, mr = w.nodes.new("ShaderNodeLightPath"), w.nodes.new("ShaderNodeMapRange")
    w.links.new(ray.outputs["Is Camera Ray"], mr.inputs["Value"])
    w.links.new(mr.outputs["Result"], bg.inputs["Strength"])
    mr.inputs["To Max"].default_value = 1.0
    st.amb = mr.inputs["To Min"]
    st.saysi, st.saysa = BI.words(EP["slug"], ("i1", "i2", "i3", "i4")), BI.words(EP["slug"], ("m1", "m2", "m3"))
    st.area = [Y.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.spot = Y.BZ.lamp("torchl", "SPOT", (1.0, 0.88, 0.68), 0.0, 0.03)
    st.spot.data.spot_size, st.spot.data.spot_blend = 1.25, 0.7
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transparent_max_bounces = 32
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import birch as BI
    import koi as Y
    from mathutils import Matrix, Vector as V3
    T, t, m = st.T, f["t"], st.m
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    grip = Y.B.grip
    w, t0, t1 = shot(T, t)
    u = (t - t0) / (t1 - t0)
    F = lambda k, p, q, s, e, c: fill(st, k, p, q, s, e, c)      # noqa: E731
    cam = f["cam"]
    L = lambda x, y, z: cam @ V3((x, y, z))                      # a place in front of the lens  # noqa: E731
    Dv = lambda x, y, z: cam.to_3x3() @ V3((x, y, z))            # noqa: E731
    dorm, am, me2, ma, ify = st.dorm, st.am, st.me2, st.ma, st.ify
    for k in range(4):
        F(k, (0, 0, 80), (0, 0, 0), 1, 0, (1, 1, 1))
    for q in (am, me2, ma, ify):
        q.hide()
    for h in (*st.my.values(), st.other, st.hers):
        h.place()
    for e in st.pair:
        e.matrix_world = Y.FAR
    st.spot.data.energy = 0.0
    st.lens = 0.0
    m["lensh"].inputs["Emission Strength"].default_value = 0.0
    st.prints[0].hide_render = st.prints[1].hide_render = w not in ("prints", "ask2", "whose")
    st.track.hide_render = w != "gone"
    blink = 1 - max(0.0, 1 - abs((t % 3.7) - 1.9) / 0.09)
    out = w in ("yard", "gone", "walk", "gate", "out", "stepin", "away")
    # ---- the light of the hour
    if w in ("yard", "gone"):
        st.sky((0.62, 0.44, 0.27), (0.13, 0.18, 0.24), 1.0), BI.mist((0.40, 0.31, 0.22))
        e, col, ang, d, ex, amb = 4.6, (1.0, 0.66, 0.38), 0.04, (0.30, 0.86, -0.36) if w == "gone" else (0.86, 0.34, -0.34), 0.45, 1.8
    elif out:
        st.sky((0.120, 0.135, 0.165), (0.022, 0.032, 0.062), 1.0), BI.mist((0.10, 0.115, 0.14))
        e, col, ang, d, ex, amb = 3.4, MOON, 0.02, (-0.52, 0.40, -0.52) if w != "away" else (-0.40, 0.62, -0.50), 0.70, 1.9
    elif w in LIT:
        st.sky((0.060, 0.070, 0.090), (0.020, 0.026, 0.045), 1.0), BI.mist((0.05, 0.055, 0.07))
        e, col, ang, d, ex, amb = 0.5, MOON, 0.03, (0.80, 0.14, -0.52), 0.45, 1.2
    elif w == "under":
        st.sky((0.20, 0.20, 0.21), (0.05, 0.06, 0.09), 1.0), BI.mist((0.05, 0.055, 0.07))
        e, col, ang, d, ex, amb = 1.0, (0.80, 0.86, 1.0), 0.05, (0.35, 0.25, -0.75), 0.75, 0.9
    else:
        st.sky((0.170, 0.180, 0.205), (0.030, 0.038, 0.065), 1.0), BI.mist((0.10, 0.11, 0.13))
        e, col, ang, d, ex, amb = 9.0, MOON, 0.02, (0.80, 0.14, -0.52), 0.85, 3.0
        if w in ("ask1", "sit"):
            st.sky((0.075, 0.085, 0.110), (0.030, 0.038, 0.065), 1.0), BI.mist((0.05, 0.055, 0.07))
            ex, amb = 0.95, 2.2
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle, st.amb.default_value = e, col, ang, amb
    st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = ex
    kw = dict(door=0.0, lamps=70.0 if w in LIT else 0.0, clock=(9, 40), t=t, wind=1.0, low=w not in ("ify1", "ify2", "ify3"))
    knee = 0.35
    if w in ("clock", "clock2", "clock3"):
        kw["clock"] = (2, 0) if w == "clock" else (1, 59) if t < T("d1" if w == "clock2" else "two2") + 0.10 else (2, 0)
    if w in ("nets", "empty"):
        kw["door"] = 0.0
    if w == "nets":
        kw["gust"] = path(t, (t0 - 0.2, 15.5), (t1, 9.6))
    if w == "ask1":
        a = T("stop")
        g = ease(t, a + 0.75, a + 1.35)
        kw["dent"] = (MY - 0.105 + 0.02 * S(0.9 * t), 1.855 + 0.012 * S(1.3 * t), 0.13 * g + 0.010 * S(2.1 * t) * g)
    if w == "sit":
        kw["dent"] = (MY - 0.105, 1.855, 0.13 * (1 - ease(t, T("e1") + 0.35, T("e1") + 1.0)))
    if w in ("ify1", "ify2", "ify3", "girl", "plea", "ask2", "down"):
        kw["net"] = w not in ("girl", "plea", "ask2", "down", "ify1", "ify2", "ify3")
    if not out and w != "under":
        dorm.set(**kw)
        dorm.blanket(knee, 0.0, S(1.5 * t))
    A = lambda s_, a=0.05: ((0.02, a), (0.02, a))                # arms hanging  # noqa: E731

    def shoes(x, y, turn=0.0, gap=0.050, z=0.0, k=0.86, one=(0, 0)):
        for j, (q, s) in enumerate(zip(st.pair, (-1, 1))):
            q.matrix_world = tr((x, y, z)) @ rot(turn + (0.05, -0.04)[j], 4, "Z") @ tr((s * gap, 0.006 * s, 0)) @ Matrix.Scale(k * 1.12, 4)

    # ---------------------------------------------------- the shoes walk
    if w == "hook":
        s = 2.35 + t / PACE                                      # she is walking already
        am.pose(-0.36, 9.28, 0, s=s, N=14, L=0.33, t=t)
        F(0, (0.9, 6.9, 1.0), (-0.3, 8.0, 0.15), 0.7, 13, SOFT), F(1, (-0.4, 10.6, 1.6), (-0.36, 8.6, 0.3), 0.7, 22, MOON)
    if w == "nets":
        s = 13 - (T("stop") - t) / PACE
        am.pose(-0.18, 13.9, 0, s=s, N=12, L=0.33, t=t, upper=True)
        F(0, (0.6, 8.0, 0.9), (-0.1, 10.5, 0.2), 0.8, 14, SOFT)
    if w == "aisle":
        F(0, (0.0, 2.0, 2.9), (0, 5, 0.4), 1.6, 26, LAMP)

    # ---------------------------------------------------- Ify, with a torch
    if w in ("ify1", "ify2", "ify3"):
        off = w == "ify3" and t > T("i4_e") + 0.25
        k = BI.talk(st.saysi, t)
        near = 1.0 if w == "ify2" else 0.0
        M = tr((-0.79 - 0.03 * near, 9.05 + 0.008 * S(0.8 * t), 1.735 + 0.004 * S(1.7 * t))) @ rot(-PI / 2, 4, "Z") @ rot(0.17 + 0.05 * near, 4, "X")
        to = M @ tr((0.034, -0.112, 0.036)) @ rot(-0.16, 4, "X")
        hd = []
        h = ify.hand[1]
        h.set((0.72, 0.76, 0.80, 0.84), 0.62)
        R3 = M.to_3x3()
        hd = grip(to @ V3((0.036, 0.072, -0.055)), R3 @ V3((-0.12, -0.98, 0.10)), R3 @ V3((-1.0, -0.12, 0.0)))
        nod, yaw = 0.05 + 0.02 * S(1.1 * t), 0.06 * S(0.5 * t)
        sm = 0.35
        if w == "ify2":
            nod, sm = 0.04 + 0.05 * S(PI * ease(t, T("i3") + 0.1, T("i3") + 0.7)), 0.55
        if w == "ify3":
            nod, sm = 0.12, 0.0
        g0 = ify.hand[0]
        g0.set((0.50, 0.52, 0.55, 0.60), 0.30)
        ify.pose(M, (grip(V3((-0.880, 9.05 + 0.150, 1.7125)), (-1.0, 0.10, -0.12), (-0.12, 0.0, -1.0)), hd), to, yaw=yaw, nod=nod, tilt=0.05 * S(0.6 * t), gaze=(0, 4), lids=(1.0 if w != "ify3" else 0.9) * blink, jaw=0.62 * k, smile=sm)
        fl = 0.0 if off else 1.0 - 0.25 * (S(31 * t) > 0.93)
        m["lensh"].inputs["Emission Strength"].default_value = 5.0 * fl
        st.spot.data.energy = 3.4 * fl
        st.spot.matrix_world = to @ tr((0, 0, 0.046)) @ rot(PI, 4, "X")
        F(0, (-1.55, 8.55, 2.15), (-0.85, 9.05, 1.85), 0.35, 1.5 if not off else 0.35, SOFT if w == "ify1" else MOON), F(1, (-0.35, 9.75, 2.1), (-0.8, 9.05, 1.85), 0.4, 6.0 if not off else 4.0, LAMP if w == "ify1" else MOON)
    if w == "hide":
        g = ease(t, T("hid") + 0.15, T("hid") + 1.15)
        x = 0.70 + 0.44 * g
        shoes(x, 10.66, -PI / 2, 0.062, k=0.98)
        a = ease(t, T("hid") + 1.15, T("hid") + 1.6)
        h = st.other
        h.set((0.12, 0.14, 0.17, 0.20), 0.30)
        h.place(grip(V3((x - 0.345 - 0.30 * a - 0.10 * (1 - ease(t, t0 - 0.2, T("hid") + 0.15)), 10.66, 0.070 + 0.05 * a)), (0.98, 0.0, -0.16), (0.16, 0.0, -0.98)))
        F(0, (0.1, 10.2, 1.0), (0.95, 10.7, 0.05), 0.5, 12, LAMP)
    if w == "gone":
        s = 0.4 + (t - t0) / 0.62
        ma.pose(YX, -9.8, 0, s=s, N=12, L=0.46, shoes=False, t=t)
        st.yard.ring(0.0, None)
        F(0, (YX + 1.5, -8.0, 1.6), (YX, -11.0, 0.6), 0.9, 24, (1.0, 0.84, 0.66))
    if w == "yard":
        st.yard.ring(0.16 * S(9 * (t - t0)) * math.exp(-1.2 * (t - t0)), 1.0 - ease(t, t0 + 0.05, t0 + 0.35))
    if w in ("clock", "clock2", "clock3"):
        F(0, (0.7, 17.4, 2.5), (0, 19, 2.8), 0.6, 12 if w == "clock" else 10, SOFT if w == "clock" else MOON)
    if w == "name":
        g = ease(t, t0 - 0.1, t0 + 0.6)
        q = V3((-3.030, 8.86 + 0.30 * ease(t, t0 + 0.5, t1 - 0.2), 1.848 + 0.012 * S(9 * t)))
        h = st.my["r"]
        h.set((0.04, 0.72, 0.82, 0.88), 0.62)
        G = grip(V3((0, 0, 0)), (-0.86, -0.30, 0.42), (-0.30, 0.10, -0.94))
        h.place(G)
        import bpy
        bpy.context.view_layer.update()
        tip = Y.X.Z.on_finger(h, 0, (0.04, 0.72, 0.82, 0.88), 0.98)[0].translation if hasattr(Y.X, "Z") else G @ V3((0.02, 0, 0.15))
        h.place(tr(q - tip + V3((0.10, -0.02, -0.05)) * (1 - g)) @ G)
        F(0, (-2.15, 8.55, 2.25), (-3.0, 9.0, 1.85), 0.4, 5.0, MOON), F(1, (-2.3, 9.4, 1.6), (-3.0, 9.0, 1.85), 0.3, 2.0, SOFT)

    # ---------------------------------------------------- at my bed
    if w in ("ask1", "sit"):
        g = ease(t, T("stop") - 0.9, T("stop") + 0.3) if w == "ask1" else 1.0
        duck = ease(t, T("e1") + 0.9, T("e1") + 2.0) if w == "sit" else 0.0      # I sit up, and the tall one ducks
        am.pose(-0.50, MY + 0.55 * (1 - g) - 0.14, -PI / 2, t=t, sway=1.0)
        ma.pose(-0.62 + 0.02 * S(0.7 * t), MY + 0.13 + 0.9 * (1 - g), -PI / 2, z=0.37 - 0.95 * duck, shoes=False, t=t)          # only what shows over the rail counts
        if duck < 0.9:                                           # a hand, flat on the net
            a = T("stop")
            p = ease(t, a + 0.60, a + 1.35) if w == "ask1" else 1 - ease(t, T("e1") + 0.35, T("e1") + 1.0)
            h = st.hers
            h.set((0.03, 0.02, 0.03, 0.06), 0.02)
            h.place(grip(V3((-0.92 + 0.030 + 0.12 * (1 - p) - (0.150 + 0.012 * S(2.1 * t)) * p, MY - 0.105 + 0.02 * S(0.9 * t), 1.765 + 0.012 * S(1.3 * t) - 0.10 * (1 - p) - 0.50 * ease(t, T("e1") + 0.7, T("e1") + 1.5) * (w == "sit"))), (-0.10, 0.03, 1.0), (-1.0, 0.0, -0.10)) @ Matrix.Scale(1.10, 4))
        F(0, (1.5, 8.7, 2.6), (-0.6, 9.0, 1.75), 0.5, 17, MOON), F(1, (-2.2, 9.35, 2.25), (-1.7, 9.0, 1.5), 0.3, 1.4, MOON)
        if duck > 0.999:
            ma.hide()
    if w == "under":
        st.un.set(t, 0.35 * ease(t, T("got1"), T("got1") + 0.5))
        X0 = BLX
        h = st.my["r"]
        h.set((0.22 + 0.10 * ease(t, T("alone"), T("alone") + 0.4), 0.27, 0.32, 0.38), 0.25)
        h.place(grip(V3((X0 + 0.135, -0.03 - 0.05 * ease(t, T("alone") + 0.6, T("alone") + 1.0), 0.045)), (-0.16, 0.97, -0.02), (0, 0.05, -1)))
        g = path(t, (T("alone") - 0.3, 0.0), (T("alone") + 0.5, 0.42), (T("alone") + 0.8, 0.45), (T("got1") + 0.15, 0.75), (T("got1") + 0.50, 0.80))
        go = min(1.0, max(0.0, (t - T("got1") - 0.62) / 0.75)) ** 2
        q = st.hers
        c = 0.20 + 0.22 * abs(S(7 * g))
        q.set((c, c + 0.04, c + 0.08, c + 0.12), 0.25)
        P = V3((X0 - 0.075 + 0.015 * S(8 * g), 1.02 - 0.62 * g, 0.052 + 0.012 * abs(S(12 * g))))
        e = L(0.015, -0.02, -0.10)
        P = P.lerp(e, go)
        fi, pa = V3((0.07, -0.98, -0.04)).lerp(V3((0.0, -0.90, 0.42)), go), V3((0, -0.05, -1)).lerp(V3((0, -0.45, -0.89)), go)
        q.place(grip(P, fi, pa) @ Matrix.Scale(1.22, 4))
        F(0, (X0 + 0.4, 0.5, 1.3), (X0, 0.45, 0.1), 0.6, 7, (0.90, 0.94, 1.0)), F(1, (X0 + 0.03, -0.42, 0.33), (X0, 0.4, 0.04), 0.12, 0.10, SOFT)
    if w in ("girl", "plea", "ask2", "big"):
        k = BI.talk(st.saysa, t)
        tired = 0.72 if w != "ask2" else 0.85
        nod = -0.50 + 0.03 * S(0.9 * t)
        head = dict(yaw=0.04 * S(0.6 * t), nod=nod, tilt=0.06 + 0.02 * S(0.7 * t), gaze=(0, 9), lids=tired * blink, jaw=0.55 * k, smile=0.0)
        if w == "ask2":                                          # she knows who is behind her
            head.update(gaze=(-10 * ease(t, T("hand1"), T("hand1") + 0.4), 5), yaw=0.04)
        slip = (0.0, 0.0)
        if w == "big":
            slip = (0.0, 0.34 * S(PI * ease(t, t0 + 0.25, t0 + 1.7)))
        am.pose(AM[0], AM[1], -PI / 2, t=t, head=head, slip=slip, wide=0.95)
        if w == "ask2":
            ma.pose(AM[0] + 0.42, AM[1] + 0.02, -PI / 2, shoes=False, t=t)
            Y.show([ma.arm[1]], False)
            g = ease(t, T("hand1") - 0.15, T("hand1") + 0.55) if t < T("c2") else 1.0
            h = st.hers
            h.set((0.16, 0.18, 0.20, 0.24), 0.20)
            h.place(grip(V3((AM[0] + 0.070 + 0.12 * (1 - g), AM[1] + 0.112, 1.156 + 0.10 * (1 - g))), (-0.95, 0.03, -0.10 - 0.22 * g), (-0.24, -0.05, -0.97)) @ Matrix.Scale(1.18, 4))
        if w == "big":
            F(0, (-0.75, 8.1, 0.8), (-0.35, 8.95, 0.05), 0.5, 8, SOFT), F(1, (0.6, 9.6, 1.0), (-0.3, 9.0, 0.1), 0.5, 9, MOON)
        else:
            F(0, (-1.15, 8.45, 2.35), (-0.36, 8.97, 1.20), 0.4, 7.0, SOFT), F(1, (0.5, 9.9, 2.0), (-0.3, 9.0, 1.1), 0.5, 13 if w != "ask2" else 8, MOON)
        if w == "ask2":
            F(2, (-0.62, 9.55, 1.75), (AM[0], AM[1] + 0.11, 1.12), 0.25, 3.2, SOFT)
    if w == "prints":
        am.pose(AM[0], AM[1], -PI / 2, t=t, wide=0.95)
        ma.pose(AM[0] + 0.40, AM[1] + 0.03, -PI / 2, shoes=False, t=t, wide=1.1)
        F(0, (0.75, 11.9, 1.3), (-0.2, 11.2, 0.0), 0.7, 17, SOFT), F(1, (0.62, 10.2, 1.0), (-0.1, 9.0, 0.10), 0.5, 13, SOFT)
    # ---------------------------------------------------- the wrong way: they come off
    if w == "pull":
        a = T("runs")
        run = max(0.0, (t - a) / 0.23)
        am.pose(0.02, 9.55, PI * ease(t, a - 0.35, a + 0.05), s=run, N=14, L=0.55, shoes=False, t=t)
        for k, s in (("l", -1), ("r", 1)):
            j = 0 if s < 0 else 1
            b = L(s * 0.068, -0.085 + 0.010 * S(2.2 * t + s) - 0.06 * (1 - ease(t, t0 - 0.2, t0 + 0.35)), -0.500)
            Rm = Matrix((Dv(1, 0, 0), -Dv(0, 0.18, -0.98), Dv(0, 0.98, 0.18))).transposed().to_4x4()      # toes away from me
            st.pair[j].matrix_world = tr(b) @ Rm @ rot(s * -0.10, 4, "Z") @ Matrix.Scale(0.98, 4)
            h = st.my[k]
            h.set((0.44, 0.48, 0.52, 0.56), 0.42)
            h.place(grip(b + Dv(s * 0.062, -0.020, 0.165), Dv(-s * 0.16, 0.22, -0.96), Dv(-s * 0.97, 0.10, 0.14)) @ Matrix.Scale(1.0, 4))
        F(0, (0.7, 8.1, 1.0), (0.0, 8.3, 0.4), 0.4, 6, SOFT), F(1, (-0.7, 8.3, 1.2), (0.0, 9.4, 0.2), 0.6, 13, MOON)
    if w == "yours":
        a = T("got2") + 0.10
        s = max(0.0, (t - a) / 0.50)
        me2.pose(0.0, 9.30, 0, s=s, N=8, L=0.33, t=t, upper=True)
        ma.pose(0.03, 9.72, 0, s=max(0.0, (t - a - 0.25) / 0.50), N=8, L=0.33, shoes=False, t=t, wide=1.3)
        F(0, (0.7, 7.4, 1.0), (0.0, 9.0, 0.1), 0.6, 13, SOFT), F(1, (0.6, 10.6, 1.3), (0.0, 9.6, 0.2), 0.5, 13, MOON)
    # ---------------------------------------------------- the right way: to the gate
    if w == "whose":
        am.pose(-0.10, 9.70, 0, t=t)
        ma.pose(-0.06, 10.12, 0, shoes=False, t=t, wide=1.35)
        F(0, (0.5, 8.6, 0.9), (0.0, 9.7, 0.05), 0.5, 9, SOFT), F(1, (0.5, 10.9, 1.1), (0.0, 10.1, 0.1), 0.5, 11, MOON)
    if w in ("hand", "walk"):
        if w == "hand":
            g = ease(t, T("take") + 0.10, T("take") + 0.70)
            x, y, s = 0.0, 9.95, max(0.0, (t - T("take") - 1.05) / PACE)
            yy = y - 0.33 * s
            F(0, (0.8, yy - 1.45, 1.5), (0.0, yy, 0.7), 0.6, 15, SOFT), F(1, (0.0, yy + 1.25, 1.9), (0.0, yy + 0.05, 0.9), 0.6, 18, MOON)
        else:
            g, x, y, s = 1.0, YX, -2.0, 0.5 + (t - t0) / PACE
            F(0, (YX + 1.2, -2.0 - 0.33 * s - 2.0, 1.2), (YX, -2.0 - 0.33 * s, 0.3), 0.8, 22, SOFT)
        am.pose(x + 0.215, y, 0, s=s, N=14, L=0.33, t=t, arms=((0.0, 0.10 + 0.06 * g), (0.0, 0.05)))
        me2.pose(x - 0.215, y, 0, s=s, N=14, L=0.33, t=t + 1, shoes=False, arms=((0.0, 0.05), (0.30 * S(PI * g) * (g < 1), 0.02 + 0.14 * g)))
        if w == "walk":
            ma.pose(x + 0.02, y + 0.95, 0, s=s - 0.45, N=14, L=0.33, shoes=False, t=t)
    if w in ("gate", "out", "stepin"):
        st.yard.ring(0.0, None)
        if w == "gate":
            am.pose(YX + 0.02, GY + 0.80, 0, s=3.0 - (T("f3") + 0.35 - t) / PACE, N=2, L=0.33, t=t)
        else:
            shoes(YX + 0.02, GY + 0.14, 0.0, 0.052, 0.0, 0.86)
        if w == "out":
            am.pose(YX + 0.02, GY + 0.26 + 0.42 * ease(t, t0 + 0.25, t0 + 1.6), 0, shoes=False, t=t, s=0, feet=[tr((YX + 0.02 + s_ * 0.055, GY + 0.26 + 0.42 * ease(t, t0 + 0.15 + 0.55 * j, t0 + 0.75 + 0.55 * j), 0.05 * S(PI * ease(t, t0 + 0.15 + 0.55 * j, t0 + 0.75 + 0.55 * j)))) @ Matrix.Scale(0.86, 4) for j, s_ in enumerate((-1, 1))])
        if w == "stepin":
            g = [ease(t, t0 + 0.1 + 0.55 * j, t0 + 0.75 + 0.55 * j) for j in (0, 1)]
            ma.pose(YX + 0.02, GY + 0.75 - 0.28 * sum(g) / 2, 0, shoes=False, t=t, feet=[tr((YX + 0.02 + s_ * 0.070, GY + 0.78 - 0.40 * g[j], 0.05 * S(PI * g[j]))) @ Matrix.Scale(1.10, 4) for j, s_ in enumerate((-1, 1))])
        F(0, (YX + 0.9, GY - 1.4, 0.9), (YX, GY + 0.2, 0.05), 0.5, 13, SOFT), F(1, (YX - 0.6, GY + 1.5, 1.2), (YX, GY + 0.3, 0.1), 0.5, 13, MOON)
    if w == "away":
        s = 0.55 + (t - t0) / 0.60
        ma.pose(YX - 0.30, GY - 0.55, 0, s=s, N=16, L=0.44, t=t)
        am.pose(YX + 0.50, GY + 1.35, 0, shoes=False, t=t, arms=((0.0, 0.16), (0.0, 0.05)))
        me2.pose(YX + 0.07, GY + 1.35, 0, shoes=False, t=t + 1, arms=((0.0, 0.05), (0.0, 0.16)))
        F(0, (YX + 1.6, GY + 3.2, 2.3), (YX, GY + 1.2, 1.0), 0.8, 16, MOON), F(1, (YX - 1.3, GY - 3.4, 1.8), (YX, GY - 2.4, 0.5), 0.8, 26, MOON)
    # ---------------------------------------------------- the next night
    if w == "empty":
        F(0, (0.6, 8.0, 0.9), (-0.1, 10.5, 0.2), 0.8, 14, SOFT)
    if w in ("down", "last"):
        shoes(-0.36, 8.90, 0.0, 0.050, 0.0, 0.86)
        if w == "down":
            F(0, (-0.95, 8.2, 1.6), (-0.4, 8.95, 0.0), 0.4, 12, SOFT)
        else:
            a = T("g3")
            up = ease(t, a + 0.85, a + 1.65)                     # one foot is on the rung already, the other one leaves the floor
            P = [V3((-0.885, MY + 0.36, 0.316)), V3((-0.60, MY + 0.21, 0.0)).lerp(V3((-0.885, MY + 0.19, 0.636)), up) + V3((0.10, 0, 0.0)) * S(PI * up)]
            Q = [tr(p) @ rot(-PI / 2, 4, "Z") @ tr((0, 0.085, 0)) @ Matrix.Scale(1.10, 4) for p in P]
            ma.pose(-0.72, MY + 0.27, -PI / 2, z=0.02 + 0.29 * up, shoes=False, t=t, feet=Q, arms=((2.35 - 0.25 * up, 0.02), (2.05 + 0.30 * up, 0.02)))
            F(0, (0.9, 7.0, 1.0), (-0.4, 8.9, 0.2), 0.7, 14, SOFT), F(1, (0.2, 10.4, 1.4), (-0.8, 9.2, 0.4), 0.6, 15, MOON)
    st.cam_o.data.dof.focus_distance = focus(st, f)


FOCUS = dict(hook=(-0.36, 8.4, 0.1), yard=(YX - 1.0, -4, 1.5), aisle=(0, 6.5, 1.0), ify1=(-0.90, 9.05, 1.88), ify2=(-0.92, 9.05, 1.88), ify3=(-0.90, 9.05, 1.88), hide=(0.95, 10.66, 0.06), gone=(YX, -11.0, 0.6), clock=(0, 18.95, 2.8), clock2=(0, 18.95, 2.8), clock3=(0, 18.95, 2.8),
             name=(-3.04, 9.0, 1.86), nets=(-0.18, 10.8, 0.2), ask1=(-0.95, 9.02, 1.8), under=(BLX, 0.35, 0.05), sit=(-0.95, 9.02, 1.8), girl=(-0.42, 8.97, 1.18), big=(-0.36, 8.95, 0.06), plea=(-0.42, 8.97, 1.18), ask2=(-0.40, 8.97, 1.15), yours=(0, 9.2, 0.08),
             gate=(YX, GY + 0.2, 0.05), out=(YX, GY + 0.1, 0.05), stepin=(YX, GY + 0.2, 0.05), away=(YX, GY - 1.5, 0.8), empty=(-0.1, 10.8, 0.1), down=(-0.36, 8.9, 0.05), last=(-0.50, 9.0, 0.15))


def focus(st, f):
    from mathutils import Vector as V3
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    z = lambda p: max(0.12, -(f["cam"].inverted() @ V3(p)).z)    # noqa: E731
    if w in ("hook", "nets"):
        return z(st.am.mid)
    if w in ("walk", "yours"):
        return z((st.am if w == "walk" else st.me2).mid)
    if w == "hand":
        return z((0, st.am.mid.y - 0.05, 0.75))
    if w == "gone":
        return z(st.ma.mid)
    if w == "whose":                                             # from the shoes to who is behind them
        return z((-0.08, 9.62 + 0.42 * ease(t, T("f1") + 1.9, T("f1") + 2.8), 0.05))
    if w == "pull":
        return 0.50 + 0.65 * ease(t, T("runs") - 0.45, T("runs") - 0.10)
    if w == "prints":
        k = ease(t, T("bare") + 0.5, T("bare") + 1.6)
        return z((-0.15, 11.4 - 1.2 * k, 0)) * (1 - k) + z((-0.12, 8.97, 0.05)) * k
    return z(FOCUS[w])


def movers(st):
    import koi as Y
    mesh = lambda *r: [o for q in r for o in Y.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    d = dict(amaka=st.am.parts(), me=st.me2.parts(), madam=st.ma.parts(), ify=st.ify.obs + st.ify.sl, torch=st.ify.tobs, myl=mesh(st.my["l"].root), myr=mesh(st.my["r"].root), hers=mesh(st.hers.root), other=mesh(st.other.root), pair=mesh(*st.pair))
    return d, ("o_print", "o_track", "d_net", "d_my", "d_jt", "o_name", "y_leaves", "u_bl")


HK = ((-0.02, 7.05, 0.17), (-0.40, 9.0, 0.27), 38)               # the last picture is the first
BEDCAM = ((-2.18, 8.98, 1.84), (-0.92, 9.03, 1.745))
CAMERA = [
    ("0.0", *look(*HK)), ("b1-0.25", *look((0.04, 5.36, 0.17), (-0.30, 6.70, 0.20), 40)),
    ("b1-0.25", *look((YX + 0.75, -16.2, 1.45), (YX - 0.9, -3.0, 1.65), 25, "cut")), ("first-0.12", *look((YX + 0.65, -15.7, 1.45), (YX - 0.9, -3.0, 1.65), 25)),
    ("first-0.12", *look((0.10, 0.6, 1.95), (0.0, 10.0, 1.05), 24, "cut")), ("rules-0.10", *look((0.06, 2.6, 1.80), (-0.10, 11.0, 1.10), 25)),
    ("rules-0.10", *look((-1.72, 8.94, 1.95), (-0.88, 9.05, 1.835), 38, "cut")), ("hid-0.15", *look((-1.64, 8.95, 1.94), (-0.88, 9.05, 1.835), 39)),
    ("hid-0.15", *look((-0.10, 10.30, 0.46), (0.92, 10.68, 0.09), 33, "cut")), ("left-0.12", *look((-0.02, 10.34, 0.42), (0.96, 10.68, 0.08), 34)),
    ("left-0.12", *look((YX + 0.75, -7.6, 0.42), (YX + 0.02, -12.0, 0.86), 36, "cut")), ("i2-0.20", *look((YX + 0.70, -8.0, 0.42), (YX + 0.02, -13.0, 0.92), 38)),
    ("i2-0.20", *look((0.26, 17.1, 2.15), (0.0, 19.0, 2.72), 58, "cut")), ("hear-0.10", *look((0.24, 17.2, 2.15), (0.0, 19.0, 2.72), 60)),
    ("hear-0.10", *look((-1.60, 9.12, 1.94), (-0.90, 9.05, 1.845), 40, "cut")), ("b3-0.20", *look((-1.52, 9.11, 1.94), (-0.90, 9.05, 1.845), 41)),
    ("b3-0.20", *look((-2.34, 8.80, 1.98), (-3.03, 9.02, 1.83), 30, "cut")), ("i4-0.20", *look((-2.42, 8.84, 1.96), (-3.03, 9.04, 1.83), 31)),
    ("i4-0.20", *look((-1.70, 8.96, 1.95), (-0.88, 9.05, 1.835), 40, "cut")), ("d1-0.25", *look((-1.60, 8.97, 1.94), (-0.88, 9.05, 1.835), 41)),
    ("d1-0.25", *look((-0.22, 17.0, 2.15), (0.0, 19.0, 2.72), 60, "cut")), ("d2-0.15", *look((-0.20, 17.15, 2.15), (0.0, 19.0, 2.72), 62)),
    ("d2-0.15", *look((0.30, 7.6, 0.62), (-0.10, 12.0, 0.42), 42, "cut")), ("stop-0.10", *look((0.26, 7.9, 0.60), (-0.12, 11.6, 0.36), 44)),
    ("stop-0.10", *look(*BEDCAM, 33, "cut")), ("c1-0.10", *look((-2.12, 8.98, 1.84), (-0.92, 9.03, 1.745), 34)), ("w1-0.10", *look((-2.115, 8.98, 1.84), (-0.92, 9.03, 1.745), 34)),
    ("w1-0.10", *look((BLX + 0.03, -0.38, 0.29), (BLX - 0.01, 0.38, 0.045), 25, "cut")), ("rw1", *look((BLX + 0.03, -0.36, 0.28), (BLX - 0.01, 0.38, 0.050), 26)),
    ("rw1", *look((-2.12, 8.98, 1.84), (-0.92, 9.03, 1.745), 34, "cut")), ("e1-0.10", *look((-2.115, 8.98, 1.84), (-0.92, 9.03, 1.745), 34)),
    ("e1-0.10", *look((-2.115, 8.98, 1.84), (-0.92, 9.03, 1.745), 34, "cut")), ("e2-0.20", *look((-1.72, 9.00, 2.06), (-0.92, 9.03, 1.76), 30)),
    ("e2-0.20", *look((-1.02, 8.99, 2.05), (-0.46, 8.97, 1.13), 30, "cut")), ("big-0.10", *look((-1.00, 8.99, 2.00), (-0.45, 8.97, 1.13), 32)),
    ("big-0.10", *look((-0.94, 8.18, 0.20), (-0.36, 8.95, 0.095), 46, "cut")), ("m1-0.20", *look((-0.90, 8.24, 0.19), (-0.36, 8.95, 0.095), 47)),
    ("m1-0.20", *look((-0.98, 8.98, 1.90), (-0.42, 8.97, 1.17), 42, "cut")), ("e3-0.20", *look((-0.94, 8.98, 1.82), (-0.42, 8.97, 1.17), 45)),
    ("e3-0.20", *look((0.28, 13.6, 1.25), (-0.23, 12.3, 0.0), 32, "cut")), ("bare+0.2", *look((0.30, 12.0, 1.10), (-0.23, 10.8, 0.0), 33)), ("e4-0.15", *look((0.42, 10.18, 0.80), (-0.15, 9.02, 0.10), 33)),
    ("e4-0.15", *look((-1.02, 8.97, 1.98), (-0.40, 8.98, 1.055), 30, "cut")), ("c2-0.10", *look((-0.99, 8.97, 1.95), (-0.40, 8.98, 1.055), 31)), ("w2-0.10", *look((-0.985, 8.97, 1.945), (-0.40, 8.98, 1.055), 31)),
    ("w2-0.10", *look((0.0, 8.25, 0.66), (0.0, 9.45, 0.20), 30, "cut")), ("cant-0.10", *look((0.0, 8.27, 0.68), (0.0, 9.60, 0.24), 30)),
    ("cant-0.10", *look((0.42, 7.55, 0.24), (0.0, 9.30, 0.26), 40, "cut")), ("got2+0.10", *look((0.38, 7.75, 0.23), (0.0, 9.30, 0.20), 42)), ("rw2", *look((0.34, 7.15, 0.21), (0.0, 8.55, 0.16), 42)),
    ("rw2", *look((-0.99, 8.97, 1.95), (-0.40, 8.98, 1.055), 31, "cut")), ("f1-0.10", *look((-0.985, 8.97, 1.945), (-0.40, 8.98, 1.055), 31)),
    ("f1-0.10", *look((0.50, 8.00, 0.30), (-0.08, 9.72, 0.14), 44, "cut")), ("take-0.12", *look((0.16, 8.66, 0.16), (-0.06, 9.85, 0.11), 47)),
    ("take-0.12", *look((0.05, 8.35, 0.86), (0.0, 9.95, 0.66), 46, "cut")), ("take+1.05", *look((0.05, 8.20, 0.85), (0.0, 9.90, 0.65), 46)), ("f2-0.20", *look((0.05, 6.05, 0.80), (0.0, 7.75, 0.60), 46)),
    ("f2-0.20", *look((YX + 0.30, -5.0, 0.46), (YX, -2.3, 0.40), 62, "cut")), ("f3-0.20", *look((YX + 0.26, -7.6, 0.44), (YX, -4.9, 0.40), 62)),
    ("f3-0.20", *look((YX + 0.62, GY - 1.35, 0.26), (YX + 0.02, GY + 0.25, 0.16), 44, "cut")), ("steps-0.05", *look((YX + 0.58, GY - 1.28, 0.25), (YX + 0.02, GY + 0.22, 0.15), 45)),
    ("steps-0.05", *look((YX + 0.58, GY - 1.10, 0.34), (YX + 0.02, GY + 0.24, 0.13), 44, "cut")), ("f4-0.20", *look((YX + 0.55, GY - 1.04, 0.33), (YX + 0.02, GY + 0.24, 0.13), 45)),
    ("f4-0.20", *look((YX - 0.62, GY - 0.75, 0.24), (YX + 0.02, GY + 0.24, 0.10), 46, "cut")), ("m3-0.25", *look((YX - 0.58, GY - 0.70, 0.23), (YX + 0.02, GY + 0.24, 0.10), 47)),
    ("m3-0.25", *look((YX + 0.10, GY + 3.9, 1.42), (YX + 0.03, GY - 1.0, 0.98), 33, "cut")), ("g1-0.25", *look((YX + 0.08, GY + 3.5, 1.42), (YX + 0.03, GY - 2.0, 1.00), 34)),
    ("g1-0.25", *look((0.26, 17.1, 2.15), (0.0, 19.0, 2.72), 58, "cut")), ("none-0.10", *look((0.24, 17.2, 2.15), (0.0, 19.0, 2.72), 60)),
    ("none-0.10", *look((0.30, 7.6, 0.62), (-0.10, 12.0, 0.42), 42, "cut")), ("g2-0.20", *look((0.28, 7.75, 0.61), (-0.11, 11.8, 0.39), 43)),
    ("g2-0.20", *look((-1.55, 8.98, 2.02), (-0.90, 8.96, 1.50), 30, "cut")), ("there-0.10", *look((-0.98, 8.94, 2.00), (-0.40, 8.92, 0.60), 32)), ("g3-0.25", *look((-0.96, 8.94, 1.90), (-0.40, 8.91, 0.0), 40)),
    ("g3-0.25", *look((0.10, 6.75, 0.20), (-0.50, 9.05, 0.33), 40, "cut")), ("end+0.1", *look(*HK)),
]

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
KOI, DUST = ("heel_one", "heel_two"), ("heel_dust", "heel_dust2")
EP = dict(
    slug="heels", look="koikoi", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    spoken={"Ify": "Eefee", "ma.": "mah.", "Amaka": "Amahka"},
    black=[("got1+1.60", "rw1"), ("got2+1.70", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.85", "rw2")],
    choices=[dict(id="c1", title="SHE'S AT YOUR BED", a="HIDE UNDER THE BLANKET", b="SIT UP AND GREET HER", wrong="a", rewind="rw1", again="e1-0.15"),
             dict(id="c2", title="SHE CAN'T STOP", a="WALK HER TO THE GATE", b="PULL THE HEELS OFF", wrong="b", rewind="rw2", again="f1-0.15")],
    pairs=[("amaka", "hers"), ("amaka", "madam"), ("amaka", "me"), ("me", "madam"), ("myl", "pair"), ("myr", "pair"), ("other", "pair"), ("ify", "torch"), ("myr", "hers"), ("madam", "pair")],
    mix=[
        # her heels: every sound sits on a step in the picture
        *[(KOI[k % 2], f"{0.364 + PACE * k:.3f}", f"{1.60 + PACE * k:.3f}", 0.74, ONE) for k in range(6)],
        *[(KOI[k % 2], f"stop-{PACE * k:.2f}", f"stop+{1.25 - PACE * k:.2f}" if PACE * k < 1.25 else f"stop-{PACE * k - 1.25:.2f}", 0.80 - 0.065 * k, dict(ONE, lp=5200 - 620 * k)) for k in range(5)],
        *[(KOI[k % 2], f"got2+{0.10 + 0.50 * k:.2f}", f"got2+{1.30 + 0.50 * k:.2f}" if k < 3 else "rw2", 0.70, ONE) for k in range(1, 5)],
        *[(KOI[k % 2], f"take+{1.05 + PACE * k:.2f}", f"take+{2.25 + PACE * k:.2f}", 0.55, ONE) for k in range(1, 7)],
        *[(DUST[k % 2], f"f2+{0.08 + PACE * k:.2f}", f"f2+{0.90 + PACE * k:.2f}", 0.44, ONE) for k in range(0, 11)],
        ("heel_dust", "f3-0.21", "f3+0.60", 0.50, ONE), ("heel_dust2", "f3+0.35", "f3+1.15", 0.50, ONE),
        *[(DUST[k % 2], f"m3+{0.02 + 0.60 * k:.2f}", f"m3+{0.85 + 0.60 * k:.2f}", 0.58 - 0.07 * k, dict(ONE, lp=5600 - 650 * k)) for k in range(0, 7)],
        # the place and the hour
        ("dorm_night", "0", "b1-0.25", 0.17, dict(fade=0.05, fadein=0.05)),
        ("dusk_yard", "b1-0.25", "first-0.12", 0.36, LOOP), ("rim_bell", "b1-0.20", "b1+3.30", 0.52, dict(loop=False, fade=1.2, fadein=0.002)),
        ("dusk_yard", "first-0.12", "left-0.12", 0.14, dict(fade=0.05, fadein=0.03, lp=1700, start=3.0)), ("lamp_buzz", "first-0.12", "hid-0.15", 0.12, LOOP), ("bed_creak", "rules-0.10", "rules+2.4", 0.30, dict(loop=False, fade=0.4, fadein=0.02)),
        ("shoe_slide", "hid+0.12", "left-0.12", 0.50, dict(loop=False, fade=0.1, fadein=0.005)), ("dusk_yard", "left-0.12", "i2-0.20", 0.34, dict(fade=0.05, fadein=0.03, start=5.0)), ("bare_pats", "left-0.05", "i2-0.20", 0.30, dict(loop=False, fade=0.1, fadein=0.02)),
        ("iron_gate", "left+0.2", "i2-0.20", 0.22, dict(loop=False, fade=0.3, fadein=0.1)),
        ("kitchen_clock", "i2-0.20", "hear-0.10", 0.22, LOOP), ("dorm_night", "i2-0.20", "d2-0.15", 0.17, dict(fade=0.05, fadein=0.03, start=1.0)), ("lamp_off", "i4_e+0.20", "i4_e+1.10", 0.55, ONE),
        ("kitchen_clock", "d1-0.25", "d2-0.15", 0.24, LOOP), ("dorm_night", "d2-0.15", "w1-0.10", 0.13, dict(fade=0.05, fadein=0.03, start=3.0)), ("curtain_wind", "d2-0.15", "stop+0.4", 0.22, dict(fade=0.4, fadein=0.3)),
        ("net_press", "stop+0.62", "stop+3.0", 0.46, dict(loop=False, fade=0.3, fadein=0.03)), ("bed_creak", "stop+1.5", "c1+0.4", 0.22, dict(loop=False, fade=0.4, fadein=0.05)),
        # under the blanket
        ("sheet_throw", "w1-0.08", "w1+1.60", 0.50, dict(loop=False, fade=0.2, fadein=0.01)), ("breath_cold", "w1+1.5", "alone+0.3", 0.26, dict(loop=False, fade=0.3, fadein=0.1)), ("hand_pats2", "alone+0.55", "got1+0.02", 0.46, dict(loop=False, fade=0.1, fadein=0.01)),
        ("hand_pats2", "got1+0.02", "got1+0.70", 0.58, dict(loop=False, fade=0.1, fadein=0.01, rate=1.25)), ("bed_slide", "got1+0.58", "got1+1.74", 0.80, dict(loop=False, fade=0.1, fadein=0.002)), ("sheet_throw", "got1+0.60", "got1+1.74", 0.70, dict(loop=False, fade=0.1, fadein=0.002)),
        ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE), ("dorm_night", "rw1+1.6", "w2-0.10", 0.16, dict(fade=0.05, fadein=0.2, start=6.0)),
        ("bed_creak", "e1+1.6", "e1+4.4", 0.36, dict(loop=False, fade=0.4, fadein=0.03)), ("sari_move", "e2-0.30", "e2+1.6", 0.42, dict(loop=False, fade=0.4, fadein=0.03)), ("heel_two", "big+1.62", "big+2.80", 0.34, ONE),
        ("mask_cloth", "hand1-0.10", "hand1+0.90", 0.50, dict(loop=False, fade=0.2, fadein=0.02)), ("breath_cold", "hand1+0.5", "c2+0.6", 0.26, dict(loop=False, fade=0.4, fadein=0.1)),
        # they come off
        ("satin_slip", "w2-0.05", "runs-0.05", 0.48, dict(loop=False, fade=0.2, fadein=0.02)), ("dorm_night", "w2-0.10", "rw2", 0.12, dict(fade=0.05, fadein=0.03, start=2.0)), ("bare_steps", "runs+0.12", "cant-0.05", 0.40, dict(loop=False, fade=0.3, fadein=0.01, rate=1.35)),
        ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE), ("dorm_night", "rw2+1.6", "f2-0.20", 0.15, dict(fade=0.05, fadein=0.2, start=4.0)),
        ("hand_pats2", "take+0.62", "take+1.02", 0.30, dict(loop=False, fade=0.1, fadein=0.01)), ("iron_bolt", "f2-0.62", "f2+0.6", 0.24, dict(loop=False, fade=0.3, fadein=0.01)),
        # the yard at two in the morning
        ("hollow_night", "f2-0.20", "g1-0.25", 0.20, dict(fade=0.05, fadein=0.05)), ("bare_pats", "f2+0.31", "f2+4.85", 0.30, dict(loop=False, fade=0.1, fadein=0.01)), ("iron_gate", "f3-0.20", "f3+1.5", 0.26, dict(loop=False, fade=0.4, fadein=0.1)),
        ("satin_slip", "steps+0.05", "steps+1.6", 0.36, dict(loop=False, fade=0.3, fadein=0.02)), ("satin_slip", "f4+0.05", "f4+1.7", 0.44, dict(loop=False, fade=0.3, fadein=0.02)), ("breath_cold", "f4+0.9", "m3-0.05", 0.26, dict(loop=False, fade=0.3, fadein=0.1)),
        # and the next night
        ("kitchen_clock", "g1-0.25", "none-0.10", 0.24, LOOP), ("dorm_night", "g1-0.25", "end", 0.18, dict(fade=0.05, fadein=0.03, start=5.0)), ("bed_creak", "g2-0.10", "g2+2.0", 0.30, dict(loop=False, fade=0.4, fadein=0.03)),
        ("bare_pats", "g3+0.20", "g3+0.42", 0.40, dict(loop=False, fade=0.05, fadein=0.005)), ("bed_creak", "g3+0.75", "end", 0.52, dict(loop=False, fade=0.2, fadein=0.02)),
    ],
    sound=dict(drone=[("0", 0.42), ("b1", 0.16), ("i1", 0.22), ("left", 0.32), ("i2", 0.36), ("b3", 0.30), ("i4", 0.42), ("d1", 0.40), ("d2", 0.50), ("c1", 0.60), ("w1", 0.45), ("alone", 0.70), ("got1", 0.85), ("rw1", 0.30), ("e1", 0.34), ("e2", 0.26), ("m1", 0.24),
                      ("e3", 0.40), ("e4", 0.62), ("c2", 0.60), ("w2", 0.36), ("cant", 0.60), ("got2", 0.85), ("rw2", 0.30), ("f1", 0.30), ("f2", 0.50), ("f3", 0.32), ("f4", 0.52), ("m3", 0.20), ("g1", 0.20), ("none", 0.32), ("g2", 0.42), ("there", 0.55), ("end", 0.42)],
               booms=[("i4_e+0.25", 0.28), ("stop+0.05", 0.40), ("got1+0.60", 0.55), ("hand1", 0.36), ("cant-0.10", 0.42), ("got2+1.55", 0.45), ("f4+0.5", 0.30), ("there", 0.34)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[]),
    say=[
        dict(id="a1", text="As long as you can hear her heels, you're safe.", pre=0.45, post=0.50, gain=1.45),
        dict(id="b1", text="Nigeria. Your first night at boarding school. Ify, in the bunk below, knows the rules.", post=0.40, marks={"first": "Your", "rules": "Ify"}),
        dict(id="i1", text="Madam Koi Koi. She taught here. ... The girls hid her red heels, so she walked out of that gate barefoot.", voice="ify", post=0.45, marks={"hid": "The", "left": "so"}),
        dict(id="i2", text="She still comes at two. You'll hear her. Koi. Koi. Koi.", voice="ify", post=0.40, marks={"hear": "You'll"}),
        dict(id="b2", text="So you hide?", post=0.25),
        dict(id="i3", text="From a teacher? They always pick the one who's hiding.", voice="ify", post=0.45),
        dict(id="b3", text="And who had this bed before you?", post=0.45),
        dict(id="i4", text="Amaka. ... She found the shoes.", voice="ify", post=1.10),
        dict(id="d1", text="Two o'clock.", post=0.90),
        dict(id="d2", text="One by one, the nets start to move. Then the heels stop. At your bed.", post=0.90, marks={"stop": "stop"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="It's warm under here. It's dark. And you're not alone.", pre=0.1, post=0.40, gain=1.45, marks={"alone": "And"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="Teachers pick the one who's hiding. So you sit up. Good evening, ma.", pre=1.7, post=0.90),
        dict(id="e2", text="It's a girl. Your age. And those shoes are much too big for her.", post=0.60, marks={"big": "And"}),
        dict(id="m1", text="I'm not ma. I'm Amaka. ... I can't stop walking.", voice="amaka", post=0.45),
        dict(id="m2", text="Please. Pull them off.", voice="amaka", post=0.50),
        dict(id="e3", text="But look at the floor. Next to every heel, there's a bare foot.", post=1.20, marks={"bare": "Next"}),
        dict(id="e4", text="Somebody is right behind her.", post=0.40, marks={"hand1": "right"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="They come off easily. And Amaka runs. ... You can't.", pre=0.1, post=0.90, marks={"runs": "And", "cant": "You"}),
        dict(id="k1", text="Walk.", voice="madam", post=0.15),
        dict(id="got2", hold=2.2),
        dict(id="rw2", hold=1.7),
        dict(id="f1", text="They're not Amaka's shoes. They're not yours, either. So you take her hand, and you walk her to the gate.", pre=1.7, post=0.50, marks={"take": "So"}),
        dict(id="f2", text="Behind you, somebody follows. Barefoot. You don't turn around.", post=1.30),
        dict(id="f3", text="At the gate, Amaka steps out of the shoes.", post=0.70, marks={"steps": "steps"}),
        dict(id="f4", text="And somebody else steps in.", post=0.90),
        dict(id="m3", text="Good night, ma.", voice="amaka", post=2.40),
        dict(id="g1", text="The next night. Two o'clock. You listen. No heels.", post=0.80, marks={"two2": "Two", "none": "You"}),
        dict(id="g2", text="Then you look down from your bunk. And there they are.", post=0.55, marks={"there": "And"}),
        dict(id="g3", text="She took them off.", post=1.70, gain=3.6),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

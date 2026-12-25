"""Nightmare Minutes EP51, decision: I Said It Twice. My Reflection Said It Three Times (Bloody Mary, the mirror game). No gore.
Folklore (docs/horror/SLATE.md, story 51): a dark bathroom, a mirror, and her name three times. And a real experiment (Caputo, 2010) about faces that change in a mirror.
That the one who finishes the third trades places, the poster and Maya's shirt are ours. From the third finger on, everything on my side is the wrong way round."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

WARM, TEAL, HALL, SOFT = (1.0, 0.82, 0.60), (0.40, 0.86, 0.82), (1.0, 0.70, 0.40), (1.0, 0.92, 0.80)


def look(p, q, ln, *cut, roll=0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def back(p, q, ln, *cut, roll=0):
    """The same, standing behind the glass: my own coordinates, turned half round."""
    return look((-p[0], -p[1], p[2]), (-q[0], -q[1], q[2]), ln, *cut, roll=roll)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            return p + (q - p) * ease(t, a, b)
    return keys[-1][1]


SHOTS = (("0", "b1-0.25", "hook"), ("b1-0.25", "b2-0.20", "game"), ("b2-0.20", "b3-0.20", "dare"), ("b3-0.20", "b4-0.20", "lab"), ("b4-0.20", "b5-0.15", "two"), ("b5-0.15", "b6-0.15", "smile"),
         ("b6-0.15", "w1-0.10", "ask1"), ("w1-0.10", "rw1", "touch"), ("rw1", "d1-0.10", "ask1"), ("d1-0.10", "d3-0.15", "light"), ("d3-0.15", "d5-0.12", "poster"), ("d5-0.12", "e1-0.20", "turn"),
         ("e1-0.20", "e3-0.20", "in"), ("e3-0.20", "w2-0.10", "ask2"), ("w2-0.10", "look2-0.15", "bang"), ("look2-0.15", "gone-0.10", "friends"), ("gone-0.10", "rw2", "fall"), ("rw2", "f1-0.10", "ask2"), ("f1-0.10", "f2-0.15", "count"),
         ("f2-0.15", "f3-0.15", "third"), ("f3-0.15", "g1-0.20", "words"), ("g1-0.20", "g2-0.20", "tell"), ("g2-0.20", "g3-0.15", "hall"), ("g3-0.15", "h1-0.20", "out"), ("h1-0.20", "end+9", "shirt"))
INSIDE = ("smile", "ask1", "touch", "light", "poster", "turn", "ask2", "bang", "friends", "count", "third", "fall")     # behind the glass
DARK = ("hook", "lab", "two", "smile", "ask1", "touch")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import nstage
    import vanity as Y
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 100
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = Y.mats()
    st.R = Y.Rooms(m, sc)
    st.he, st.me, st.maya, st.theo = Y.boy(m, "he"), Y.boy(m, "myself"), Y.maya(m), Y.theo(m)
    st.my = {k: Y.myhand("me_" + k, m, s) for k, s in (("l", -1), ("r", 1))}
    m["slit"], m["slith"] = Y.V.emit("v_slit", (1.0, 0.80, 0.52), 0.0)
    st.slit = Y.bx("v_slitb", ((Y.DX0 + Y.DX1) / 2, Y.YB - 0.012, 0.0045), (Y.DX1 - Y.DX0 - 0.01, 0.006, 0.007), m["slit"], None, 0.0)
    x, a, b, q = Y.GX + 0.045, Y.GZ0 - 0.045, Y.GZ1 + 0.045, 60.0    # nothing at all, with a window in it
    st.void = Y.E.solid("v_void", [(sx * s, 0.075, sz) for s in (1,) for sx, sz in ((-q, -q), (q, -q), (q, q), (-q, q), (-x, a), (x, a), (x, b), (-x, b))],
                        [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], Y.V.emit("v_voidm", (0, 0, 0), 0.0)[0], None, False)
    st.says = {k: BI.words(EP["slug"], v) for k, v in (("sly", ("v1",)), ("maya", ("m1", "m2", "m3")))}
    st.area = [Y.M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(5)]
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transparent_max_bounces = 24
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import birch as BI
    import vanity as Y
    from mathutils import Matrix, Vector as V3
    T, t, R = st.T, f["t"], st.R
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    u = (t - t0) / (t1 - t0)
    side = -1 if w in INSIDE else 1
    fr = Y.frame(side)
    f3 = fr.to_3x3()
    cam = f["cam"]
    L = lambda x, y, z: cam @ V3((x, y, z))                      # a place in front of the lens  # noqa: E731
    Dv = lambda x, y, z: cam.to_3x3() @ V3((x, y, z))            # noqa: E731
    P = lambda x, y, z: fr @ V3((x, y, z))                       # noqa: E731
    F = lambda k, p, q, s, e, c: fill(st, k, P(*p), P(*q), s, e, c)      # noqa: E731
    G = lambda p, a, n: Y.B.grip(P(*p), f3 @ V3(a), f3 @ V3(n))  # noqa: E731
    at = lambda x, y, turn=0.0, z=0.0: fr @ tr((x, y, Y.SH + z)) @ rot(turn, 4, "Z")    # noqa: E731
    he, me, maya, theo, my = st.he, st.me, st.maya, st.theo, st.my
    for k in range(5):
        F(k, (0, 0, 80), (0, 0, 0), 1, 0, (1, 1, 1))
    for q in (he, me, maya, theo):
        q.hide()
    for h in my.values():
        h.place()
    st.void.hide_render = w != "fall"
    st.sky((0.02, 0.03, 0.04), (0.01, 0.01, 0.02), 0.0 if w == "fall" else 1.0), BI.mist((0.02, 0.03, 0.03))
    st.sun.data.energy = 0.0
    st.m["slith"].inputs["Emission Strength"].default_value = 0.0
    for o in maya.says:                                          # after her turn her shirt is the wrong way round
        o.scale = (-1, 1, 1) if t > T("g3") - 0.5 else (1, 1, 1)
    bl = lambda a, p=3.9: 1 - max(0.0, 1 - abs(((t + a) % p) - 1.9) / 0.09)      # noqa: E731
    br = 0.0025 * S(1.6 * t)
    # ---- lamps
    ex, glob, hall, beam, door, doori = 0.50, 0.0, 0.0, 0.0, 0.0, 0.0
    clock = {"hook": 11.2, "lab": 11.2}.get(w, 11.2) + (0.2 * max(0.0, t - T("ten")) if w == "lab" else 0)
    turn = 1.0
    if w in DARK:
        ex, beam = 0.85, 10.0
        if w in ("hook", "two"):                                 # at the third one the torch goes out for a blink
            a = T("a2_e") + 0.18 if w == "hook" else T("b4_e") + 0.10
            beam *= 1 - 0.96 * ease(t, a, a + 0.03) * (1 - ease(t, a + 0.10, a + 0.14)) - 0.90 * ease(t, a + 0.20, a + 0.22) * (1 - ease(t, a + 0.34, a + 0.36))
        F(0, (0.55, 1.80, 2.20), (0.0, 0.70, 1.2), 1.0, 2.2, TEAL), F(1, (-0.80, 1.30, 1.85), (0.0, 0.60, 1.35), 0.35, 5.0, TEAL), F(2, (0.55, -1.2, 2.1), (0.0, 0.0, 1.2), 0.9, 1.6, TEAL)
        F(3, (0.10, 0.95, 1.55), (0.62 * side, 2.38, 1.55), 0.6, 1.3, TEAL)
        if w == "hook":                                          # my own two fingers
            F(4, (0.42, -0.86, 1.62), (0.13, -0.33, 1.14), 0.25, 1.1, SOFT)
        if w in ("ask1", "touch"):                               # the hand is what this is about
            F(4, (0.36, -0.30, 1.42), (0.12, 0.02, 1.12), 0.22, 1.5, SOFT)
    elif w == "game":
        on = 1 - ease(t, T("dark") + 0.05, T("dark") + 0.12)
        glob, ex = 26.0 * on, 0.50 + 0.35 * (1 - on)
        beam = 11.0 * ease(t, T("mir") - 0.10, T("mir") - 0.05)
        F(0, (0.75, -1.9, 2.2), (0.0, -0.4, 1.2), 1.0, 9.5 * (1 - on), TEAL), F(1, (-0.55, -0.35, 2.15), (0.1, 0.0, 1.2), 0.7, 2.4 * (1 - on), TEAL)
    elif w == "dare":
        door, hall, ex = 1 - 0.99 * ease(t, t1 - 1.05, t1 - 0.12), 70.0, 0.55
        F(0, (0.2, -1.3, 1.9), (0.0, -2.8, 1.2), 0.6, 4.5, SOFT)
    elif w in ("light", "poster", "turn", "in", "ask2", "count", "third", "bang", "friends", "fall"):
        glob, ex = 23.0, 0.50
        if w == "light":
            a = T("d1") + 0.75
            glob *= ease(t, a, a + 0.05) * (1 - 0.7 * ease(t, a + 0.10, a + 0.12) * (1 - ease(t, a + 0.18, a + 0.20)))
            beam = 10.0 * (1 - ease(t, a, a + 0.05))
            F(0, (0.55, 1.80, 2.20), (0.0, 0.70, 1.2), 1.0, 2.2, TEAL)
        F(1, (0.10, -0.10, 1.60), (0.0, 0.70, 1.35), 0.40, 3.4, SOFT)
        if w in ("friends", "fall"):
            glob *= 1 - ease(t, T("off") + 0.55, T("off") + 0.60)
            ex += 0.25 * ease(t, T("off") + 0.55, T("off") + 0.60)
            on = 1 - ease(t, T("off") + 0.55, T("off") + 0.60)
            F(1, (0.10, -0.10, 1.60), (0.0, 0.70, 1.35), 0.40, 3.4 * on, SOFT)
            F(4, (0.35, 0.02, 1.80), (0.0, 0.80, 1.35), 0.4, 2.2 * (1 - on), TEAL), F(3, (0.80, 1.95, 2.2), (0.0, 0.9, 1.3), 0.6, 6.0 * (1 - on), HALL)
        if w in ("bang", "friends", "fall"):
            door, hall = ease(t, T("w2") + 0.25, T("w2") + 0.95), 70.0
        if w == "fall":
            F(3, (0.75, 1.9, 2.2), (0.0, 0.9, 1.3), 0.6, 7.0, HALL), F(4, (0.35, 0.10, 1.75), (0.0, 0.50, 1.35), 0.4, 2.4, TEAL)
        if w == "third":
            a = T("f2_e") + 0.12
            glob *= 1 - 0.97 * ease(t, a, a + 0.03) * (1 - ease(t, a + 0.09, a + 0.12)) - 0.97 * ease(t, a + 0.18, a + 0.20)
    elif w == "words":
        glob, ex = 26.0, 0.55
        F(1, (0.30, -1.10, 1.9), (0.72, -2.4, 1.5), 0.5, 4.0, SOFT)
        turn = lambda i: 2 * ease(t, T("turn") - 0.25 + 0.045 * i, T("turn") + 0.25 + 0.045 * i) - 1    # noqa: E731
    elif w == "tell":
        glob, hall, door, ex = 24.0, 70.0, 1.0, 0.50
        F(0, (0.2, -1.3, 1.9), (0.0, -2.8, 1.2), 0.6, 5.5, SOFT)
    elif w == "hall":
        door, hall, ex = 1 - ease(t, T("g2") - 0.10, T("g2") + 0.85), 40.0, 0.45
        glob = 24.0 * (1 - ease(t, T("dark2") + 0.45, T("dark2") + 0.50))
        st.m["slith"].inputs["Emission Strength"].default_value = 2.2 * glob / 24.0
    elif w in ("out", "shirt"):
        door, hall, ex = ease(t, t0 + 0.05, t0 + 0.75) if w == "out" else 1.0, 58.0, 0.50
        F(0, (-0.25, -3.35, 1.75), (0.0, -2.5, 1.2), 0.45, 5.0 * door, SOFT)
        hall *= 0.35 + 0.65 * door
    room = dict(clock=clock, sec=(t * 1.0) % 60)
    torch = tr((-0.105, -0.085, 0.968 + 0.150)) @ rot(0.16, 4, "X")
    show_t = beam > 0.01 or w in ("light", "poster", "turn", "in", "ask2", "bang", "friends", "count", "third", "game", "dare", "words", "tell")
    R.s[1].set(door=door, torch=torch if show_t else None, turn=turn, **room), R.s[-1].set(door=doori, torch=torch if show_t else None, turn=1.0, **room)
    R.s[-1].hide(w == "fall")
    for o in R.glob[-1]:
        o.hide_render = w == "fall"
    if w != "fall":
        R.s[-1].set(door=doori, torch=torch if show_t else None, turn=1.0, **room)
    st.m["lensvh"].inputs["Emission Strength"].default_value = 5.0 * min(1, beam / 8.0)
    for k in (1, -1):
        R.light(k, glob, hall if k > 0 else 0.0, beam, (-0.09, -k * 0.105, 1.165), (0.01, -k * 0.62, 1.40))
    st.sc.view_settings.exposure = ex
    sly, mt = BI.talk(st.says["sly"], t), BI.talk(st.says["maya"], t)

    # ---------------------------------------------------- hands
    def mine(k, wrist, a, n, curl):
        h = my[k]
        h.set(*curl)
        h.place(Y.B.grip(L(*wrist), Dv(*a), Dv(*n)))

    def his(x, y, z, a=(-0.06, -0.10, 1), n=(0.05, -1, -0.10)):
        return G((x, y, z), a, n)
    FLAT, FIST, SOFTC = ((0.02, 0.0, 0.02, 0.06), 0.05), ((1.15, 1.2, 1.2, 1.2), 0.95), ((0.30, 0.36, 0.42, 0.50), 0.25)
    sw = 0.004 * S(0.9 * t)

    # ---------------------------------------------------- two fingers, and three
    if w in ("hook", "two"):
        a, b = (T("v1") - 0.10, T("v1") + 0.45) if w == "hook" else (T("but") - 0.05, T("but") + 0.60)
        k = ease(t, a, b)
        he.pose(at(0.0, 0.60 + sw, 0.0, br), (None, his(0.176, 0.345, 1.158 + br)), curl=(None, Y.fingers(k)), lids=0.98 * bl(0.3) if w == "two" else 0.98, jaw=0.62 * sly, smile=0.05, nod=0.03, gaze=(0, 1))
        if w == "hook":
            mine("r", (0.104, -0.204 + 0.002 * S(1.3 * t), -0.385), (-0.06, 1, -0.16), (0.06, -0.16, -1), Y.TWO)
    if w == "game":
        he.pose(at(0.0, 0.63 + sw, 0.0, br), lids=bl(0.0), smile=0.10, nod=0.02)
        me.pose(at(0.0, -0.63 - sw, PI, br), lids=bl(0.0), smile=0.10, nod=0.02)
    if w == "lab":
        k = path(t, (T("ten") - 0.2, 0.0), (T("change") - 0.25, 0.55), (T("change") + 0.30, 1.0), (T("b3_e") + 0.6, 0.85)) * (1 + 0.10 * S(23 * t) * ease(t, T("ten"), T("change")))
        he.warp(k)
        he.pose(at(0.0, 0.60 + sw, 0.0, br), lids=1.0 + 0.06 * k, smile=0.02, jaw=0.10 * k, nod=0.02, tilt=0.05 * k)
    else:
        he.warp(0.45 * ease(t, T("f2") + 0.60, T("f2") + 0.85) if w == "third" else 0.0)
    if w == "smile":
        k = ease(t, T("smile") - 0.05, T("smile") + 0.75)
        he.pose(at(0.0, 0.60 - 0.05 * k + sw, 0.0, br), lids=(1 - 0.10 * k) * (bl(0.3) if k < 0.1 else 1), smile=0.05 + 1.05 * k, nod=0.03 + 0.07 * k, gaze=(0, 3 * k), jaw=0.05 * k)
    if w in ("ask1", "touch"):
        k = ease(t, T("palm") - 0.35, T("palm") + 0.35)
        hold = ease(t, T("held") + 0.10, T("held") + 0.35) if w == "touch" else 0.0
        # his hand comes up and lies flat on the glass
        y = 0.30 - 0.280 * k
        curl = tuple(a + (b - a) * hold for a, b in zip(FLAT[0], (0.62, 0.66, 0.70, 0.72))), 0.05 + 0.45 * hold
        he.pose(at(-0.045, 0.46 + sw - 0.10 * hold, 0.0, br), (None, his(0.125, y - 0.012 * hold, 1.045 + 0.095 * k, (-0.03, -0.02 - 0.10 * (1 - k), 1), (0.0, -1, -0.02))), curl=(None, curl),
                lids=0.92 + 0.08 * hold, smile=0.85 + 0.25 * hold, nod=0.08, gaze=(0, 2), jaw=0.05 + 0.12 * hold)
        if w == "touch":
            r = ease(t, T("w1") - 0.05, T("w1") + 0.75)
            y = -0.17 + 0.128 * r + 0.010 * hold * S(19 * t) + 0.022 * hold
            h = my["r"]
            h.set((-0.42 * r, -0.42 * r, -0.40 * r, -0.36 * r), 0.05)
            h.place(G((0.128 + 0.10 * (1 - r), y, 1.128 - 0.10 * (1 - r)), (-0.10, 0.52, 0.85), (0.0, 0.85, -0.52)))
    if w == "light":
        a = T("d1") + 0.75
        k = ease(t, a + 0.08, a + 0.5)
        la = ease(t, T("laugh"), T("laugh") + 0.3)
        he.pose(at(0.0, 0.60 + sw, 0.0, br + 0.006 * la * abs(S(7.5 * t))), lids=(0.60 + 0.38 * k - 0.22 * la) * bl(0.0), smile=0.45 * (1 - k) + 0.75 * la, jaw=0.32 * la * (0.6 + 0.4 * S(15 * t)), nod=0.03 - 0.05 * la, tilt=0.03 * la * S(3 * t))
        if t < a + 0.25:                                         # my hand goes for the switch, out of the picture
            mine("r", (0.15 + 0.10 * ease(t, t0, a), -0.13 + 0.05 * ease(t, t0, a), -0.36), (0.55, 0.62, -0.56), (-0.2, -0.62, -0.75), SOFTC)
    if w == "poster":
        he.pose(at(0.14, 0.52 + sw, 0.0, br), lids=bl(1.0), smile=0.30, nod=0.02, yaw=0.10)
    if w == "in":                                                # seen from the real room: he stands there, and I am the one in the frame
        he.pose(at(-0.10, -0.60 - sw, PI + 0.15, br), smile=0.35 + 0.65 * ease(t, T("e2") + 0.2, T("e2") + 1.1), nod=0.03, yaw=-0.85 * ease(t, T("e1") + 0.9, T("e1") + 1.8), gaze=(-14 * ease(t, T("e1") + 0.8, T("e1") + 1.6), 0))
        k = 0.004 * S(9 * t)
        j = ease(t, T("e2") - 0.1, T("e2") + 0.4)
        me.pose(at(0.0, 0.40 - 0.06 * j, 0.0, br), (G((-0.165, 0.022 + k, 1.125), (0.05, -0.03, 1), (0, -1, -0.03)), G((0.165, 0.022 - k, 1.150), (-0.05, -0.03, 1), (0, -1, -0.03))), curl=(FLAT, FLAT),
                lids=1.12, smile=-0.35, jaw=0.18 + 0.25 * j, nod=0.02, yaw=0.10 * S(2.1 * t), gaze=(3 * S(3.0 * t), 0))
    if w in ("ask2", "count", "bang"):
        a = T("e3")
        g = ease(t, T("m1") + 0.10, T("m1") + 1.0) if w == "ask2" else 1.0       # he turns round and goes to the door
        s_ = ease(t, T("m1") + 0.85, T("e4") + 0.75) if w == "ask2" else 1.0
        y, x = 0.58 + 1.28 * s_, -0.17 * s_
        kn = ease(t, T("e4") + 0.35, T("e4") + 1.15) if w == "ask2" else 1.0
        stp = 0.34 * S(PI * 4 * s_) * min(1, 6 * s_, 6 * (1 - s_))
        hd = 0.75 * ease(t, a + 0.10, a + 0.45) * (1 - g)
        k = None
        if kn > 0.01:
            p0, p1 = V3((x - 0.19, y + 0.02, 0.80)), V3((-0.262, 2.40 - 0.125, 0.965))
            q = p0.lerp(p1, kn)
            k = G(tuple(q), (0.02, 1, 0.10), (0.0, 0.10, -1))
        if w == "bang":
            d_, e_ = ease(t, T("w2") - 0.10, T("w2") + 0.40), ease(t, T("w2") + 0.35, T("w2") + 0.95)       # out of the way of the door
            he.pose(at(-0.17 + 0.17 * d_ + 0.34 * e_, 1.86 - 0.40 * d_ - 0.10 * e_, PI - 0.9 * e_, br), smile=0.5, yaw=0.3 * e_, step=0.22 * S(PI * 2 * (d_ + e_)))
        else:
            he.pose(at(x, y, PI * g, br + 0.012 * abs(S(PI * 4 * s_)) * (0 < s_ < 1)), (None, k), step=stp, lids=bl(0.8), smile=0.55, yaw=hd, curl=(None, SOFTC), nod=0.02)
    if w == "bang":                                              # my fists on the glass
        for j, (h, s) in enumerate(((my["l"], -1), (my["r"], 1))):
            v = (t - T("w2") + 0.05 - 0.21 * j) / 0.42
            q = abs(C(PI * v)) if v > 0 else 1.0                 # 0 = on the glass: every 0.21 s from w2+0.16
            h.set(*FIST)
            h.place(G((s * 0.122, -0.135 - 0.075 * q, 1.165 + 0.030 * q), (-s * 0.08, 0.62, 0.78), (0.0, 0.78, -0.62)))
    if w in ("bang", "friends"):
        walk = ease(t, T("w2") + 0.75, T("look2") + 0.55)
        yb = 2.95 - 2.33 * walk
        stp = 0.34 * S(PI * 5 * walk) * min(1, 6 * walk, 6 * (1 - walk))
        hop = 0.014 * abs(S(PI * 5 * walk)) * (0 < walk < 1)
        ha = ease(t, T("hair") - 0.05, T("hair") + 0.55) if w == "friends" else 0.0
        z = Y.SH + br
        xm = -0.150
        fx = 0.012 * S(5.5 * t)
        maya.pose(at(xm, yb, 0.0, hop), (G((xm - 0.150, yb - 0.075, z + 0.030 + fx), (0.45, -0.10, 0.85), (0.90, 0.10, -0.40)) if ha > 0.02 else None, None), hint=((-0.6, -0.1, -0.7), None), curl=(((0.5, 0.55, 0.6, 0.65), 0.4), None), step=stp,
                  lids=bl(0.2), smile=0.30 + 0.3 * ha, nod=0.03, tilt=-0.10 * ha, gaze=(0, -2))
        xt, yt = 0.175, yb + 0.12
        theo.pose(at(xt, yt, 0.0, hop + 0.03), (None, G((xt + 0.105, yt - 0.035, z + 0.225 + fx), (-0.75, -0.05, 0.62), (-0.55, 0.05, -0.80)) if ha > 0.02 else None), hint=(None, (0.8, -0.1, -0.3)), curl=(None, ((0.35, 0.38, 0.42, 0.46), 0.3)), step=-stp,
                  lids=bl(1.5), smile=0.45, nod=0.04, gaze=(0, 0))
        if w == "friends":                                       # and he, between them, is the only one who looks at me
            he.pose(at(0.015, yb + 0.54, 0.0, 0.055 * walk), lids=0.94, smile=1.0, nod=0.06, gaze=(0, 2))
    if w == "fall":
        wv = 0.10 * S(6.0 * t)
        he.pose(at(0.0, 0.42, 0.0, 0.02), (None, G((0.170 + wv * 0.3, 0.30, 1.235), (wv * 1.5, -0.05, 1), (0.05, -1, -0.05))), curl=(None, FLAT), lids=0.94, smile=1.0, nod=0.05)
        maya.pose(at(-0.27, 0.78, 0.20), lids=bl(0.2), smile=0.5, nod=0.03)
        theo.pose(at(0.30, 0.86, -0.15, 0.03), lids=bl(1.5), smile=0.5, nod=0.04)
    if w == "count":
        mine("r", (0.050, -0.130 + 0.003 * S(1.3 * t), -0.345), (-0.05, 1, -0.10), (0.05, -0.10, -1), Y.TWO)
    if w == "third":
        k = ease(t, T("f2") - 0.05, T("f2") + 0.45)
        mine("r", (0.105, -0.150 + 0.003 * S(1.3 * t), -0.345), (-0.05, 1, -0.10), (0.05, -0.10, -1), Y.fingers(k))
        j = ease(t, T("f2") + 0.22, T("f2") + 0.50)
        near = ease(t, T("f2") + 0.62, T("f2") + 0.72)
        he.pose(at(-0.17 * (1 - near) - 0.03 * near, 1.86 - 1.46 * near, PI * (1 - j), br), (G((-0.19, 0.02, 1.14), (0.05, -0.03, 1), (0, -1, -0.03)), None) if near > 0.5 else (None, None), curl=(FLAT, None),
                lids=1.10, smile=0.5 - 1.1 * near, jaw=0.35 * near, nod=0.02)
    if w in ("dare", "tell"):
        k = ease(t, t0, t0 + 0.8)
        up = ease(t, T("m2") - 0.15, T("m2") + 0.25) if w == "tell" else 0.0
        mx, my_ = -0.13, -2.72 + 0.20 * ease(t, T("m2"), T("m2_e") + 0.5) if w == "tell" else -2.80
        lau = 0.5 + 0.5 * S(13 * t)
        maya.pose(at(mx, my_, PI, br + 0.004 * lau), (None, G((mx - 0.215, my_ + 0.10, Y.SH + 0.05 + 0.10 * up), (-0.05, 0.10, 1), (0.0, 1, -0.1))) if up > 0.02 else (None, None), hint=(None, (-0.5, 0.2, -0.6)), curl=(None, ((0.05, 0.05, 0.08, 0.12), 0.1)),
                  lids=bl(0.4), smile=0.75, jaw=max(0.10 * lau if w == "dare" else 0.0, 0.62 * mt), nod=0.03, tilt=0.05 * S(1.1 * t))
        theo.pose(at(0.17, -3.00, PI + 0.10, 0.03 + 0.006 * lau), lids=0.72 * bl(1.2), smile=0.85, jaw=0.35 * lau, nod=-0.03 + 0.03 * lau, tilt=-0.05)
    if w == "hall":
        maya.pose(at(0.10, -1.42, 0.0, br), (None, G((0.30, -1.55, 1.10 + 0.012 * S(11 * t)), (0.1, -0.1, 1), (0, -1, 0))), curl=(None, ((0.05, 0.05, 0.08, 0.12), 0.1)), hint=(None, (0.6, 0.1, -0.6)), lids=bl(0.4), smile=0.8, nod=0.02)
        k = ease(t, T("dark2") + 0.4, T("dark2") + 0.9)
        theo.pose(at(0.44, -2.86, -0.75 - 0.75 * k, 0.03 + br), lids=bl(1.2), smile=0.55 - 0.4 * k, yaw=0.15 + 0.35 * k, nod=0.02)
    if w in ("out", "shirt"):
        k = ease(t, T("g3") + 0.45, T("g3") + 1.7) if w == "out" else 1.0
        maya.pose(at(0.02, -1.50 - 0.98 * k, 0.0, br + 0.010 * abs(S(PI * 3 * k)) * (0 < k < 1)), step=0.30 * S(PI * 3 * k) * (w == "out"), lids=0.98 if w == "shirt" else bl(0.4, 9.0), smile=0.95 - 0.1 * mt, jaw=0.60 * mt, nod=0.04, gaze=(0, 1))
    import bpy
    bpy.context.view_layer.update()
    st.cam_o.data.dof.focus_distance = focus(st, f)
    st.cam_o.data.dof.aperture_fstop = {"hook": 3.6, "poster": 3.2, "count": 2.8, "third": 5.0, "lab": 4.0, "in": 5.6, "ask2": 5.6, "bang": 5.0}.get(w, 4.0)


def focus(st, f):
    from mathutils import Vector as V3
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    z = lambda p: max(0.12, -(f["cam"].inverted() @ V3(p)).z)    # noqa: E731
    if w in ("hook", "lab", "smile", "ask1", "touch", "light"):
        return z(st.he.head())
    if w == "two":
        return z(st.he.hand[1].root.matrix_world.translation)
    if w == "poster":
        k = ease(t, T("post") - 0.35, T("post") + 0.35)
        return z(st.he.head()) * (1 - k) + z((0.735, -2.38, 1.5)) * k
    if w == "in":
        return z(st.me.head())
    if w in ("ask2", "third", "fall"):
        return z(st.he.head())
    if w == "count":
        return z(st.my["r"].root.matrix_world.translation) + 0.02
    if w in ("friends", "dare", "tell", "hall", "out"):
        return z(st.maya.head())
    if w == "shirt":
        return z((0.02, -2.60, 1.02))
    return {"game": z((0, -0.5, 1.35)), "turn": max(0.6, z((0.735, 2.38, 1.5))), "bang": 1.5, "words": z((0.735, -2.38, 1.5))}[w]


def movers(st):
    import vanity as Y
    mesh = lambda *r: [o for q in r for o in Y.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    one = lambda q: q.obs + q.sl + mesh(*[h.root for h in q.hand])    # noqa: E731
    return dict(he=one(st.he), me=one(st.me), maya=one(st.maya), theo=one(st.theo), myl=mesh(st.my["l"].root), myr=mesh(st.my["r"].root)), ("v_specks", "v_slit", "v_globe")


HK = ((0.0, -0.720, 1.345), (0.034, 0.0, 1.335), 31)
CAMERA = [
    ("0.0", *look(*HK)), ("b1-0.25", *look((0.006, -0.660, 1.345), (0.036, 0.0, 1.330), 32)),
    ("b1-0.25", *look((-0.34, -2.20, 1.62), (0.02, 0.0, 1.26), 25, "cut")), ("b2-0.20", *look((-0.30, -1.62, 1.58), (0.015, 0.0, 1.34), 30)),
    ("b2-0.20", *look((-0.02, -1.15, 1.42), (0.01, -2.8, 1.25), 31, "cut")), ("b3-0.20", *look((-0.02, -1.05, 1.42), (0.01, -2.8, 1.25), 31)),
    ("b3-0.20", *look((0.02, -0.40, 1.375), (0.0, 0.60, 1.375), 42, "cut")), ("b4-0.20", *look((0.0, -0.20, 1.375), (0.0, 0.60, 1.375), 47)),
    ("b4-0.20", *look((0.02, -0.46, 1.34), (0.085, 0.45, 1.285), 40, "cut")), ("b5-0.15", *look((0.04, -0.36, 1.33), (0.100, 0.45, 1.275), 42)),
    ("b5-0.15", *back((0.0, -0.42, 1.375), (0.0, 0.60, 1.370), 42, "cut")), ("b6-0.15", *back((0.0, -0.28, 1.370), (0.0, 0.56, 1.365), 45)),
    ("b6-0.15", *back((0.0, -0.560, 1.345), (0.018, 0.0, 1.300), 27, "cut")), ("c1-0.10", *back((0.0, -0.520, 1.345), (0.018, 0.0, 1.300), 27)), ("w1-0.10", *back((0.0, -0.515, 1.345), (0.018, 0.0, 1.300), 27)),
    ("w1-0.10", *back((-0.015, -0.540, 1.390), (0.040, 0.0, 1.265), 28, "cut")), ("held", *back((-0.015, -0.500, 1.385), (0.045, 0.0, 1.260), 29)), ("got1+0.35", *back((-0.010, -0.400, 1.370), (0.045, 0.0, 1.290), 29)), ("rw1", *back((-0.010, -0.120, 1.350), (0.020, 0.40, 1.360), 29)),
    ("rw1", *back((0.0, -0.520, 1.345), (0.018, 0.0, 1.300), 27, "cut")), ("d1-0.10", *back((0.0, -0.515, 1.345), (0.018, 0.0, 1.300), 27)),
    ("d1-0.10", *back((0.0, -0.640, 1.360), (0.0, 0.0, 1.365), 29, "cut")), ("d3-0.15", *back((0.0, -0.600, 1.360), (0.0, 0.0, 1.365), 30)),
    ("d3-0.15", *back((0.10, -0.42, 1.44), (-0.30, 1.40, 1.48), 40, "cut")), ("d5-0.12", *back((0.02, -0.12, 1.46), (-0.60, 2.40, 1.48), 50)),
    ("d5-0.12", *back((0.10, -0.55, 1.46), (0.02, 0.60, 1.42), 34, "cut")), ("d5+0.95", *back((0.05, -0.62, 1.46), (-0.62, -2.40, 1.50), 34)), ("e1-0.20", *back((0.0, -0.95, 1.47), (-0.66, -2.40, 1.50), 38)),
    ("e1-0.20", *look((0.60, -1.72, 1.58), (-0.06, 0.05, 1.37), 29, "cut")), ("e3-0.20", *look((0.52, -1.50, 1.54), (-0.05, 0.10, 1.38), 31)),
    ("e3-0.20", *back((0.02, -0.52, 1.36), (-0.04, 1.0, 1.29), 28, "cut")), ("c2-0.10", *back((0.0, -0.44, 1.37), (-0.10, 1.4, 1.26), 30)), ("w2-0.10", *back((0.0, -0.435, 1.37), (-0.10, 1.4, 1.26), 30)),
    ("w2-0.10", *back((0.0, -0.50, 1.40), (0.0, 1.0, 1.26), 26, "cut")), ("look2-0.15", *back((0.0, -0.46, 1.40), (0.0, 1.0, 1.26), 27)),
    ("look2-0.15", *back((0.0, -0.40, 1.37), (0.0, 0.62, 1.34), 29, "cut")), ("gone-0.10", *back((0.0, -0.32, 1.37), (0.0, 0.70, 1.35), 31)),
    ("gone-0.10", *back((0.0, -0.36, 1.37), (0.0, 0.50, 1.36), 30, "cut")), ("gone+0.9", *back((0.02, -0.55, 1.33), (0.0, 0.50, 1.38), 30)), ("got2+0.4", *back((0.10, -2.60, 0.25), (0.0, 0.50, 1.60), 30, roll=7)), ("rw2", *back((0.25, -7.5, -2.6), (0.0, 0.50, 1.75), 30, roll=18)),
    ("rw2", *back((0.0, -0.44, 1.37), (-0.10, 1.4, 1.26), 30, "cut")), ("f1-0.10", *back((0.0, -0.435, 1.37), (-0.10, 1.4, 1.26), 30)),
    ("f1-0.10", *back((0.03, -0.50, 1.37), (-0.06, 1.4, 1.30), 34, "cut")), ("f2-0.15", *back((0.02, -0.46, 1.37), (-0.06, 1.4, 1.30), 35)),
    ("f2-0.15", *back((0.0, -0.50, 1.37), (0.0, 0.8, 1.34), 29, "cut")), ("f3-0.15", *back((0.0, -0.46, 1.37), (0.0, 0.8, 1.34), 30)),
    ("f3-0.15", *look((0.42, -1.10, 1.50), (0.70, -2.40, 1.50), 38, "cut")), ("g1-0.20", *look((0.50, -1.32, 1.51), (0.72, -2.40, 1.52), 40)),
    ("g1-0.20", *look((-0.02, -1.20, 1.42), (0.01, -2.8, 1.27), 31, "cut")), ("g2-0.20", *look((-0.02, -1.24, 1.42), (0.00, -2.8, 1.27), 32)),
    ("g2-0.20", *look((-0.10, -3.92, 1.36), (0.13, -2.40, 1.04), 25, "cut")), ("g3-0.15", *look((-0.08, -3.80, 1.30), (0.10, -2.40, 0.98), 26)),
    ("g3-0.15", *look((0.04, -3.42, 1.44), (0.02, -2.40, 1.425), 48, "cut")), ("h1-0.20", *look((0.04, -3.36, 1.44), (0.02, -2.40, 1.425), 50)),
    ("h1-0.20", *look((0.04, -3.36, 1.44), (0.02, -2.40, 1.425), 50, "cut")), ("shirt-0.10", *look((0.03, -3.34, 1.34), (0.02, -2.55, 1.13), 48)), ("end+0.1", *look((0.02, -3.22, 1.26), (0.02, -2.55, 1.08), 48)),
]

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
EP = dict(
    slug="thrice", look="vanity", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    cap_y=[("e1-0.20", "e3-0.20", 1640), ("look2-0.15", "gone-0.10", 300), ("f3-0.15", "g1-0.20", 1690), ("g1-0.20", "g2-0.20", 1610), ("g3-0.15", "end", 1665)],
    black=[("got1+1.60", "rw1"), ("got2+1.70", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.85", "rw2")],
    choices=[dict(id="c1", title="HE WANTS YOUR HAND", a="TOUCH THE GLASS", b="TURN ON THE LIGHT", wrong="a", rewind="rw1", again="d1-0.15"),
             dict(id="c2", title="HE'S LEAVING", a="SAY IT ONE MORE TIME", b="BANG ON THE GLASS", wrong="b", rewind="rw2", again="f1-0.15")],
    pairs=[("he", "me"), ("he", "maya"), ("he", "theo"), ("maya", "theo"), ("he", "myr"), ("he", "myl"), ("maya", "myl"), ("theo", "myr")],
    mix=[
        # a dark bathroom
        ("tub_drip", "0", "b1-0.25", 0.26, dict(fade=0.05, fadein=0.02)), ("mirror_turn", "a2_e-0.82", "b1-0.10", 0.62, dict(loop=False, fade=0.25, fadein=0.05)),
        ("fan_hum", "b1-0.25", "dark+0.06", 0.22, dict(fade=0.03, fadein=0.03)), ("lamp_off", "dark+0.04", "dark+0.97", 0.60, ONE), ("tub_drip", "dark+0.1", "b2-0.20", 0.26, dict(fade=0.05, fadein=0.05, start=2.0)), ("lamp_on", "mir-0.10", "mir+0.83", 0.42, ONE),
        ("clock_room", "b2-0.20", "b3-0.25", 0.16, LOOP), ("snicker", "b2+1.4", "b2+3.0", 0.34, ONE), ("latch_shut", "b3-0.40", "b3+0.6", 0.55, ONE),
        ("tub_drip", "b3-0.20", "ten-0.2", 0.22, dict(fade=0.05, fadein=0.03, start=5.0)), ("clock_run", "ten-0.15", "ten+2.85", 0.42, dict(loop=False, fade=0.4, fadein=0.03)), ("mirror_turn", "change-1.00", "b4-0.10", 0.40, dict(loop=False, fade=0.4, fadein=0.05)),
        ("tub_drip", "b4-0.20", "d1+0.73", 0.24, dict(fade=0.05, fadein=0.03, start=1.0)), ("mirror_turn", "b4_e-0.90", "b5+1.6", 0.66, dict(loop=False, fade=0.6, fadein=0.05)), ("breath_cold", "smile+0.3", "b6-0.1", 0.24, dict(loop=False, fade=0.4, fadein=0.1)),
        ("palm_glass", "palm+0.33", "palm+1.37", 0.50, ONE), ("palm_glass", "w1+0.68", "w1+1.72", 0.46, ONE), ("glass_grip", "held+0.10", "held+1.60", 0.62, dict(loop=False, fade=0.1, fadein=0.005)),
        ("glass_grip", "got1+0.20", "got1+1.70", 0.62, dict(loop=False, fade=0.05, fadein=0.01, rate=0.82)), ("mirror_turn", "got1+0.60", "got1+1.74", 0.85, dict(loop=False, fade=0.05, fadein=0.05)), ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE),
        # the light
        ("lamp_on", "d1+0.73", "d1+1.66", 0.62, ONE), ("fan_hum", "d1+0.76", "e1-0.20", 0.20, dict(fade=0.05, fadein=0.10)), ("snicker", "laugh+0.45", "laugh+2.05", 0.26, ONE), ("mirror_turn", "d4-0.95", "d4+1.3", 0.36, dict(loop=False, fade=0.5, fadein=0.05)),
        ("wool_coat", "d5+0.05", "d5+1.3", 0.34, dict(loop=False, fade=0.3, fadein=0.02)), ("mirror_turn", "d6-0.95", "e1-0.20", 0.44, dict(loop=False, fade=0.4, fadein=0.05)),
        ("fan_hum", "e1-0.20", "e3-0.20", 0.24, dict(fade=0.05, fadein=0.05, start=2.0)), ("hand_pats2", "e2+0.10", "e2+1.70", 0.24, dict(loop=False, fade=0.2, fadein=0.01, lp=1500)), ("door_three", "e3-0.60", "e3+1.4", 0.66, ONE),
        # everything over there comes through the glass
        ("fan_hum", "e3-0.20", "w2-0.10", 0.20, dict(fade=0.05, fadein=0.05, lp=900, start=4.0)), ("bare_pats", "m1+0.90", "e4+0.80", 0.34, dict(loop=False, fade=0.1, fadein=0.01, lp=1700)),
        ("fan_hum", "w2-0.10", "off+0.56", 0.18, dict(fade=0.05, fadein=0.05, lp=900, start=1.0)), ("latch_open", "w2+0.12", "w2+1.16", 0.42, dict(ONE, lp=2200)), ("glass_bang", "w2+0.156", "w2+2.80", 0.62, dict(loop=False, fade=0.5, fadein=0.002)),
        ("bare_steps", "w2+0.80", "look2+0.60", 0.30, dict(loop=False, fade=0.3, fadein=0.02, lp=1700)), ("lamp_off", "off+0.54", "off+1.47", 0.62, ONE), ("fall_away", "gone-0.10", "rw2", 0.62, dict(loop=False, fade=0.05, fadein=0.05)),
        ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE), ("fan_hum", "rw2+1.6", "f3-0.15", 0.16, dict(fade=0.05, fadein=0.2, lp=900, start=3.0)),
        ("mirror_turn", "f2_e-0.86", "turn+0.3", 0.72, dict(loop=False, fade=0.5, fadein=0.05)), ("letters_flip", "turn-0.02", "g1-0.20", 0.62, dict(loop=False, fade=0.15, fadein=0.002)), ("fan_hum", "f3-0.15", "g1-0.20", 0.18, LOOP),
        # and out in the hall
        ("clock_room", "g1-0.20", "g3-0.15", 0.17, LOOP), ("snicker", "g1+1.5", "g1+3.1", 0.36, ONE), ("latch_shut", "g2+0.76", "g2+1.70", 0.55, ONE), ("lamp_off", "dark2+0.44", "dark2+1.37", 0.42, dict(ONE, lp=2600)), ("kitchen_clock", "dark2+1.0", "g3-0.15", 0.30, LOOP),
        ("latch_open", "g3-0.18", "g3+0.86", 0.56, ONE), ("tub_drip", "g3-0.10", "end", 0.24, dict(fade=0.05, fadein=0.10, start=3.0)), ("mirror_turn", "shirt-0.62", "end", 0.50, dict(loop=False, fade=0.3, fadein=0.05)),
    ],
    sound=dict(drone=[("0", 0.46), ("b1", 0.20), ("mir", 0.34), ("b2", 0.12), ("b3", 0.30), ("change", 0.55), ("b4", 0.34), ("but", 0.50), ("b5", 0.62), ("b6", 0.50), ("c1", 0.62), ("w1", 0.55), ("held", 0.75), ("got1", 0.88), ("rw1", 0.30), ("d1", 0.34), ("laugh", 0.12), ("post", 0.30),
                      ("d4", 0.55), ("d5", 0.48), ("d6", 0.66), ("e1", 0.44), ("e3", 0.40), ("c2", 0.60), ("w2", 0.50), ("off", 0.40), ("gone", 0.70), ("got2", 0.80), ("rw2", 0.30), ("f1", 0.44), ("f2", 0.55), ("f3", 0.26), ("g1", 0.12), ("g2", 0.24), ("dark2", 0.44), ("g3", 0.34), ("h1", 0.46), ("end", 0.46)],
               booms=[("change", 0.22), ("smile+0.45", 0.26), ("got1+1.58", 0.55), ("d4+0.05", 0.34), ("d6+0.05", 0.38), ("e2+0.1", 0.24), ("off+0.56", 0.28), ("shirt+0.38", 0.24)], heart=[("c1", "c1_e"), ("c2", "c2_e"), ("f1", "f2")], sting=[]),
    say=[
        dict(id="a1", text="I said her name twice.", pre=0.45, post=0.30),
        dict(id="v1", text="Bloody Mary.", voice="sly", post=0.25),
        dict(id="a2", text="My reflection said it three times.", post=0.80),
        dict(id="b1", text="You know the game. Dark bathroom. A mirror. Say Bloody Mary three times.", post=0.40, marks={"dark": "Dark", "mir": "A"}),
        dict(id="b2", text="My friends dared me. They were right outside the door.", post=0.50),
        dict(id="b3", text="There was a real experiment. Fifty people, a mirror, a dim room. After ten minutes, two out of three saw their own face change.", post=0.60, marks={"ten": "After", "change": "change"}),
        dict(id="b4", text="So I stopped at two. Two is safe. ... But he didn't stop.", post=0.70, marks={"but": "But"}),
        dict(id="b5", text="And then he smiled. I wasn't smiling.", post=0.45, marks={"smile": "smiled"}),
        dict(id="b6", text="He put his hand on the glass. And he waited.", post=0.60, marks={"palm": "hand"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="I put my hand on his. The glass was warm. And then it held on.", pre=0.1, post=0.30, marks={"warm": "The", "held": "held"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="d1", text="I turned on the light.", pre=1.7, post=0.55),
        dict(id="d2", text="And he was just me again. I laughed. He laughed.", post=0.60, marks={"laugh": "I"}),
        dict(id="d3", text="Then I saw the poster behind him. In a mirror, words are backwards.", post=0.35, marks={"post": "poster"}),
        dict(id="d4", text="His weren't.", post=0.80),
        dict(id="d5", text="So I turned around.", post=0.45),
        dict(id="d6", text="Mine were.", post=1.10),
        dict(id="e1", text="I wasn't looking into the mirror.", post=0.35),
        dict(id="e2", text="I was looking out of it.", post=1.00),
        dict(id="e3", text="Somebody knocked. On his side.", post=0.40),
        dict(id="m1", text="Are you done in there?", voice="maya", post=0.55, gain=0.8),
        dict(id="e4", text="And he went to open the door.", post=0.60),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="I banged on the glass. My friends looked right at me. And they fixed their hair.", pre=0.1, post=0.45, marks={"look2": "My", "hair": "And"}),
        dict(id="w3", text="Then he turned off the light. And there was nothing left to stand on.", post=0.10, marks={"off": "Then", "gone": "And"}),
        dict(id="got2", hold=2.2),
        dict(id="rw2", hold=1.7),
        dict(id="f1", text="It takes three. He said three. I only said two.", pre=1.7, post=0.55),
        dict(id="f2", text="Bloody Mary.", post=0.75),
        dict(id="f3", text="And all the words turned around.", post=0.75, marks={"turn": "turned"}),
        dict(id="g1", text="I told them, don't play it. It's real.", post=0.30),
        dict(id="m2", text="My turn!", voice="maya", post=0.55),
        dict(id="g2", text="The door closed. The light went out. I counted to sixty.", post=0.70, marks={"dark2": "The@2"}),
        dict(id="g3", text="And she came out smiling.", post=0.45),
        dict(id="m3", text="Relax. I stopped at two.", voice="maya", post=0.70),
        dict(id="h1", text="Then I read her shirt.", post=2.30, marks={"shirt": "shirt"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

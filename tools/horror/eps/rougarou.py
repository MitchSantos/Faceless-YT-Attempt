"""Nightmare Minutes EP47, decision: It Can Only Count to Twelve (the Rougarou of Louisiana). No gore.
Folklore (docs/horror/SLATE.md, story 47): the swamp werewolf of Cajun country can't count past twelve, so people leave thirteen small things at the door and it counts till sunrise.
The window sill, the button, the question it asks and uncle Remy with his eggs are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

WARM, MOSS, GOLD = (1.0, 0.72, 0.46), (0.55, 0.95, 0.78), (1.0, 0.62, 0.30)
AMBER = (1.0, 0.42, 0.05)
TX, TY, TZ = 0.62, -1.75, 0.76                                  # as in bayou.py
HY = 0.80                                                       # where it stands, behind the glass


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


SHOTS = (("0", "n10-0.30", "hook"), ("n10-0.30", "a2-0.25", "count"), ("a2-0.25", "b1-0.25", "face"), ("b1-0.25", "m1-0.25", "house"), ("m1-0.25", "beans-0.15", "lay"), ("beans-0.15", "he-0.15", "close"),
         ("he-0.15", "loses-0.15", "porch"), ("loses-0.15", "b2-0.30", "swamp"), ("b2-0.30", "u1-0.20", "door"), ("u1-0.20", "b3-0.25", "eggs"), ("b3-0.25", "bump+0.33", "bump"), ("bump+0.33", "b4-0.35", "fall"),
         ("b4-0.35", "again-0.20", "night"), ("again-0.20", "w1-0.10", "ask1"), ("w1-0.10", "rw1", "mud"), ("rw1", "d1-0.10", "ask1"), ("d1-0.10", "d1_e+0.62", "cuff"), ("d1_e+0.62", "r1-0.30", "set"),
         ("r1-0.30", "r2-0.25", "count2"), ("r2-0.25", "d2-0.25", "over"), ("d2-0.25", "d3-0.20", "clock"), ("d3-0.20", "w2-0.10", "ask2"), ("w2-0.10", "w3-0.15", "teen"), ("w3-0.15", "rw2", "sash"),
         ("rw2", "e1-0.10", "ask2"), ("e1-0.10", "r5-0.25", "think"), ("r5-0.25", "e2-0.30", "all"), ("e2-0.30", "e3-0.30", "dawn"), ("e3-0.30", "tired-0.15", "boots"), ("tired-0.15", "u2-0.25", "guest"),
         ("u2-0.25", "e4-0.30", "tap"), ("e4-0.30", "end+9", "last"))
SUNSET, DUSK, MORN = ("house", "door", "eggs", "bump", "fall"), ("lay", "close", "porch", "swamp"), ("dawn", "boots", "guest", "tap", "last")
OPEN = ("lay", "close", "set")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import bayou as Y
    import birch as BI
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
    st.cab, st.sw, st.row = Y.Cabin(m, rng, sc), Y.Swamp(m, rng, sc), Y.Row(m)
    st.cab.lamp.matrix_world = Y.tr((TX, TY - 0.16, 1.74))
    st.beast, st.remy, st.box, st.ph, st.pr = Y.Beast(sc, m), Y.remy(m), Y.Carton(m), Y.phone(m), Y.prints(m)
    st.me = {k: Y.Cuff("me_" + k, m, s, q) for k, s, q in (("l", -1, 0.0), ("r", 1, 0.0), ("m", 1, 0.45))}
    w = sc.world.node_tree
    bg = next(n for n in w.nodes if n.type == "BACKGROUND")
    ray, mr = w.nodes.new("ShaderNodeLightPath"), w.nodes.new("ShaderNodeMapRange")
    w.links.new(ray.outputs["Is Camera Ray"], mr.inputs["Value"])
    w.links.new(mr.outputs["Result"], bg.inputs["Strength"])
    mr.inputs["To Max"].default_value = 1.0
    st.amb = mr.inputs["To Min"]
    st.loose = Y.penny("n_loose", m)
    st.glint = Y.V.emit("r_glint", AMBER, 0.0)
    st.dot = [Y.lathe("r_eye", ((0.0, -0.0040), (0.0028, -0.0028), (0.0040, 0.0), (0.0028, 0.0028), (0.0, 0.0040)), st.glint[0], None, (0, 0, 0), 12) for _ in range(2)]
    st.boots = [o for g in st.remy.leg for e in g for o in Y.fam(e) if o.name.startswith(("l_boot", "l_foot", "l_sole"))]
    st.clean = [o.data.materials[0] for o in st.boots]
    st.saysb, st.saysr = BI.words(EP["slug"], ("r0", "r1", "r2", "r3", "r4", "r5")), BI.words(EP["slug"], ("u1", "u2", "u3", "u4"))
    st.area = [Y.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for o in bpy.data.objects:                                   # the lamp does not show in the window panes
        if o.name.startswith(("j_shade", "j_globe")):
            o.visible_glossy = False
        if o.name.startswith(("j_shade", "j_globe", "j_cord")):  # and hangs clear of a hat
            o.location.y -= 0.16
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


def hold(h, at, F, n, gap, k=1.0, rest=(0.62, 0.74, 0.84)):
    """Finger and thumb of a hand (scaled by k) on something small. Returns the matrix of its wrist."""
    import bengal as B
    import gloam as Z
    from mathutils import Vector as V3
    Z.pinch(h, at, F, n, gap, rest)
    key = (h.name if hasattr(h, "name") else id(h), round(gap, 4))
    R = B.grip(V3((0, 0, 0)), V3(F), V3(n))
    return B.grip(V3(at) - R.to_3x3() @ Z._PIN[key][3] * k, V3(F), V3(n))


def tally(st, t, events, base=0.0):
    """Which thing the claw is on. events: (time, which, how far it goes). Returns the slid list and the place of the claw."""
    from mathutils import Vector as V3
    s = [base] * 13 if not isinstance(base, (list, tuple)) else list(base)
    was = {}
    for tm, k, to in events:
        was[tm] = s[k]
        if t > tm - 0.03:
            s[k] = s[k] + (to - s[k]) * ease(t, tm - 0.03, tm + 0.34)
    P = lambda i, v: st.row.at(events[i][1], v) + V3((0, 0.010, 0.0042))    # noqa: E731
    i = max([0] + [j for j, e in enumerate(events) if t > e[0] - 0.10])
    tm, k, to = events[i]
    q = P(i, s[k])
    if t < tm - 0.10:
        q = q + V3((0, 0.02, 0.05)) * ease(tm - t, 0.10, 0.55)
    if i + 1 < len(events) and t > tm + 0.38:
        g = ease(t, tm + 0.38, events[i + 1][0] - 0.10)
        q = q.lerp(P(i + 1, was[events[i + 1][0]]), g) + V3((0, 0.012, 0.045)) * math.sin(math.pi * g)
    elif t > tm + 0.38:
        g = ease(t, tm + 0.38, tm + 1.0)
        q = q + V3((0.03, 0.02, 0.05)) * g
    return s, q


def animate(st, f):
    import bpy
    import bayou as Y
    import birch as BI
    from mathutils import Matrix, Vector as V3
    T, t, m = st.T, f["t"], st.m
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    grip = Y.B.grip
    w, t0, t1 = shot(T, t)
    u = (t - t0) / (t1 - t0)
    F = lambda k, p, q, s, e, c: fill(st, k, p, q, s, e, c)      # noqa: E731
    L = lambda x, y, z: f["cam"] @ V3((x, y, z))                 # a place in front of the lens  # noqa: E731
    B_, R_, row, box = st.beast, st.remy, st.row, st.box
    for k in range(4):
        F(k, (0, 0, 80), (0, 0, 0), 1, 0, (1, 1, 1))
    for h in st.me.values():
        h.place()
    for o in (st.ph, st.loose, *st.dot):
        o.matrix_world = Y.FAR
    st.glint[1].inputs["Emission Strength"].default_value = 0.0
    B_.gone(), R_.hide(), row.hide(), box.set(None, 0)
    st.pr.hide_render = w not in ("dawn",)
    blink = 1 - max(0.0, 1 - abs((t % 3.9) - 2.1) / 0.09)
    # ---- the light of the hour
    fly = 1.0
    if w in SUNSET:
        st.sky((0.90, 0.42, 0.16), (0.10, 0.17, 0.24), 0.9), BI.mist((0.42, 0.24, 0.13))
        e, col, ang, d, ex, fly, amb = 5.0, (1.0, 0.56, 0.26), 0.05, (-0.34, -0.88, -0.24), 0.70, 0.0, 2.2
    elif w in DUSK:
        st.sky((0.22, 0.20, 0.19), (0.030, 0.062, 0.090), 0.9), BI.mist((0.11, 0.12, 0.115))
        e, col, ang, d, ex, fly, amb = 0.8, (0.70, 0.80, 0.90), 0.2, (0.2, -0.5, -0.7), 0.90, 0.7, 3.0
    elif w in MORN:
        st.sky((0.86, 0.66, 0.40), (0.20, 0.32, 0.38), 0.9), BI.mist((0.48, 0.42, 0.30))
        e, col, ang, d, ex, fly, amb = 5.5, (1.0, 0.78, 0.50), 0.04, (0.52, -0.80, -0.33), 0.70, 0.0, 2.2
    else:
        st.sky((0.060, 0.100, 0.082), (0.010, 0.022, 0.022), 1.0), BI.mist((0.050, 0.082, 0.066))
        e, col, ang, d, ex, amb = 3.4, (0.62, 0.88, 0.76), 0.02, (0.30, -0.55, -0.62), 0.95, 2.6
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle, st.amb.default_value = e, col, ang, amb
    st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = ex
    st.sw.set(t, fly)
    hours, door, sash = 1.2, 0.0, 1.0 if w in OPEN else 0.0
    lamp = 0.0 if w in MORN else (14.0 if w in SUNSET else 22.0)
    if w == "clock":
        hours = path(t, (t0, 1.93), (T("two"), 2.0), (T("two") + 0.35, 2.0), (T("three"), 3.0), (T("three") + 0.30, 3.0), (T("four"), 4.0))
    elif w in ("ask2", "teen", "sash", "think", "all"):
        hours = 4.2
    elif w in MORN:
        hours = 7.1
    elif w in SUNSET:
        hours = 5.3
    if w == "door":
        door = 1.0
    if w == "boots":
        door = ease(t, t0 - 0.6, t0 + 0.5)
    if w == "sash":
        sash = 0.96 * path(t, (T("w3") + 0.10, 0.0), (T("w3") + 0.55, 0.30), (T("w3_e") + 0.05, 0.42), (T("got2") + 0.35, 1.0))
    st.cab.set(hours, door, sash, lamp)
    night = w in ("hook", "count", "face", "night", "ask1", "mud", "cuff", "set", "count2", "over", "clock", "ask2", "teen", "sash", "think", "all")

    # ---------------------------------------------------- what lies on the sill
    left = B_.hand["l"]
    btn = None

    def claw(events, base=0.0, tilt=0.0, hover=None):
        s, q = tally(st, t, events, base)
        if hover:
            q = q.lerp(V3(hover[0]), hover[1])
        left.set((0.30, 0.74, 0.80, 0.86), 0.55)
        Y.point(left, q, (-0.10 + tilt, -0.70, -0.70), (0.0, 0.70, -0.70))
        return s, q

    if w == "hook":
        s, q = claw([(0.30, 5, 1.0), (1.25, 6, 1.0), (2.20, 7, 1.0), (3.15, 8, 1.0), (4.10, 9, 1.0) if T("n10") > 9 else (T("n10") - 0.6, 8, 1.0)], [1.0] * 5 + [0.0] * 8)
        row.set(12, s, "button")
        B_.stand(0.16 + 0.10 * (q.x - 0.1) + 0.012 * S(0.8 * t), HY, 0, t, 62, (3 * S(0.7 * t), -17 + 2 * S(0.5 * t)), 0.10 + 0.05 * S(1.4 * t), 0.62, z=-0.17)
        F(0, (0.55, -0.75, 1.75), (0.10, 0.30, 1.20), 0.5, 5.5, WARM), F(1, (-0.95, 1.2, 2.0), (0.1, 0.7, 1.5), 0.5, 48, MOSS), F(2, (1.15, 0.55, 1.75), (0.2, 0.6, 1.5), 0.4, 20, MOSS)
    if w in ("count", "count2", "teen"):
        if w == "count":
            ev = [(T("n10"), 9, 1.0), (T("n11"), 10, 1.0), (T("n12"), 11, 1.0)]
            s, q = claw(ev, [1.0] * 9 + [0.0] * 4)
        elif w == "count2":
            ev = [(T("n9"), 8, 1.0), (T("m10"), 9, 1.0), (T("m11"), 10, 1.0), (T("m12"), 11, 1.0)]
            g = ease(t, T("m12") + 0.45, T("m12") + 0.95) * (1 - ease(t, T("r1_e") + 1.15, T("r1_e") + 1.5))
            s, q = claw(ev, [1.0] * 8 + [0.0] * 5, 0.0, (row.at(12) + V3((0.0015 * S(23 * t), 0.010, 0.016 + 0.004 * S(7 * t))), g))
        else:
            s, q = claw([(T("teen2"), 12, 1.0)], [1.0] * 12 + [0.0], 0.0)
            s[12] = 0.45 * ease(t, T("r4"), T("r4") + 0.5) + 0.75 * ease(t, T("teen2"), T("teen2") + 0.7)
            q = row.at(12, s[12]) + V3((0, 0.010, 0.0042)) + V3((0, 0.02, 0.05)) * (1 - ease(t, t0 + 0.1, T("r4") - 0.05))
            Y.point(left, q, (-0.10, -0.70, -0.70), (0.0, 0.70, -0.70))
        row.set(12, s, "button")
        F(0, (0.55, -0.45, 1.65), (0.28, 0.12, 0.96), 0.35, 2.6, WARM), F(1, (-0.7, 1.0, 1.9), (0.25, 0.2, 1.0), 0.5, 9, MOSS), F(2, (1.1, 0.7, 1.5), (0.3, 0.2, 1.0), 0.4, 4.5, MOSS)
    if w in ("over", "all"):
        if w == "over":
            s, q = claw([(T("one"), 0, 0.0), (T("two1"), 1, 0.0)], [1.0] * 12 + [0.0], 0.05)
        else:
            s, q = claw([(T("o1"), 12, 1.0), (T("o2"), 0, 0.0), (T("o3"), 1, 0.0), (T("o4"), 2, 0.0)], [1.0] * 12 + [0.0], 0.0)
        row.set(12, s, "button")
        k = BI.talk(st.saysb, t)
        x = 0.55 * q.x + (0.05 if w == "over" else 0.0)
        B_.stand(x, HY, 0, t, 62, (-8 * q.x, -24 + 2 * S(0.9 * t)), 0.05 + 0.30 * k, 0.62, z=-0.17)
        F(0, (q.x + 0.4, -0.65, 1.75), (q.x, 0.30, 1.20), 0.5, 5.0, WARM), F(1, (x - 1.0, 1.2, 2.0), (x, 0.7, 1.5), 0.5, 48, MOSS), F(2, (x + 1.05, 0.55, 1.75), (x, 0.6, 1.5), 0.4, 20, MOSS)
    if w in ("face", "ask2", "think"):
        k = BI.talk(st.saysb, t)
        up = 1.0 if w != "ask2" else ease(t, T("d3") + 0.05, T("looks") + 0.45) if t < T("c2") else 1.0
        tl = 0.0 if w != "think" else -5 * ease(t, T("e1") + 0.35, T("e1") + 1.0)
        B_.stand(0.21 + 0.006 * S(0.7 * t), HY - 0.05 * up, 0, t, 62, (2.0 * S(0.6 * t) + tl, -26 + 20 * up + 1.2 * S(0.9 * t)), 0.06 + 0.32 * k + 0.02 * S(1.8 * t), 0.36 + 0.30 * up, z=-0.17)
        row.set(12, [1.0] * 5 + [0.0] * 8, "button")
        left.set((0.30, 0.55, 0.60, 0.66), 0.45)
        Y.point(left, row.at(5) + V3((0.02, 0.05, 0.004)), (-0.10, -0.70, -0.70), (0.0, 0.70, -0.70))
        F(0, (0.62, -0.60, 1.55), (0.21, 0.42, 1.58), 0.45, 5.0, WARM), F(1, (-0.80, 1.1, 2.0), (0.2, 0.6, 1.6), 0.5, 48, MOSS), F(2, (1.20, 0.50, 1.75), (0.2, 0.5, 1.6), 0.4, 20, MOSS)
    if w == "clock":
        ph = (t - t0) * 2.1
        x = -0.02 + 0.13 * S(ph * PI)
        B_.stand(x, HY, 0, t * 3, 62, (4 * S(5 * t), -24 + 3 * S(7 * t)), 0.10, 0.75, z=-0.17)
        left.set((0.30, 0.74, 0.80, 0.86), 0.55)
        Y.point(left, V3((x + 0.10, 0.16, 0.965 + 0.03 * abs(S(ph * 6)))), (-0.10, -0.70, -0.70), (0.0, 0.70, -0.70))
        row.set(12, None, "button")
        F(0, (1.0, -1.1, 2.0), (0.7, 0.0, 1.6), 0.5, 7.0, WARM), F(1, (-0.9, 1.5, 2.1), (0.1, 0.6, 1.6), 0.6, 40, MOSS)
    if w == "sash":
        g = ease(t, T("got2") + 0.35, T("got2") + 0.80)
        go = min(1.0, max(0.0, (t - T("got2") - 0.80) / 0.80))
        a = f["cam"].translation
        go = go ** 2
        args = (0, t, 62 - 40 * g, (0, -14 + 14 * g), 0.10 + 0.55 * ease(t, T("got2") + 0.5, T("got2") + 1.2), 0.70 + 0.20 * g)
        B_.stand(0.08, HY - 0.10 * g, *args, z=-0.17 - 0.20 * g)
        n = V3(B_.head)
        e = a + V3((0.0, 0.40, -0.06))
        B_.stand(0.08 + (e.x - n.x) * go, HY - 0.10 * g + (e.y - n.y) * go, *args, z=-0.17 - 0.20 * g + (e.z - n.z) * go)
        row.set(12, [1.0] * 13, "button" if t < T("got2") + 0.6 else None)
        for k, s_ in (("l", 1), ("r", -1)):
            h = B_.hand[k]
            h.set((0.42, 0.44, 0.46, 0.50), 0.25)
            z = 0.985 + 0.385 * sash
            h.place(grip(V3((s_ * 0.24, 0.27, z - 0.02 - 0.04 * g)), (-s_ * 0.10, -0.94, 0.26), (0, 0.26, 0.96)))
        F(0, (0.55, -0.75, 1.65), (0.05, 0.25, 1.30), 0.5, 7.0, WARM), F(1, (-1.0, 1.5, 2.1), (0.1, 0.6, 1.5), 0.6, 36, MOSS), F(2, (1.3, 1.2, 1.9), (0.1, 0.5, 1.5), 0.5, 18, MOSS)

    # ---------------------------------------------------- thirteen things: my own hands
    def put(k, tm, kind="penny"):
        """My right hand puts the k-th thing down at a time."""
        P = row.at(k) + V3((0, 0, 0.010))
        g, away = ease(t, tm - 0.60, tm), ease(t, tm + 0.10, tm + 0.55)
        q = P + V3((0.14, -0.10, 0.12)) * (1 - g) + V3((0.15, -0.10, 0.09)) * away
        h = st.me["r"]
        h.place(hold(h.h, q, V3((-0.62, 0.42, -0.66)), V3((-0.62, -0.30, -0.72)), 0.0300 if kind == "penny" else 0.0260), kind == "penny")
        return g < 1, q

    if w == "lay":
        ts = [T("m1") + 0.42, T("m1") + 1.42]
        k = 0 if t < ts[0] + 0.55 else 1
        air, q = put(10 + k, ts[k])
        row.set(10 + k + (not air))
        if air:
            st.loose.matrix_world = tr(q - V3((0, 0, 0.002))) @ rot(0.3, 4, "Z")
        st.ph.matrix_world = tr((-0.020, -0.062, Y.SZ + 0.0062)) @ rot(0.06, 4, "Z")
        F(0, (0.45, -0.75, 1.85), (0.1, 0.1, 1.0), 0.5, 7.0, WARM), F(1, (-0.8, 1.3, 1.7), (0.0, 0.1, 1.0), 0.8, 16, (0.75, 0.85, 1.0))
    if w == "close":
        air, q = put(12, T("beans") + 0.95)
        row.set(12 + (not air))
        if air:
            st.loose.matrix_world = tr(q - V3((0, 0, 0.002))) @ rot(0.3, 4, "Z")
        F(0, (0.75, -0.55, 1.65), (0.3, 0.05, 1.0), 0.4, 4.2, WARM), F(1, (-0.6, 1.0, 1.7), (0.3, 0.1, 1.0), 0.8, 14, (0.75, 0.85, 1.0))
    if w == "cuff":
        A = grip(V3((-0.075, -0.40, 1.150)), (0.86, 0.50, 0.02), (0.0, 0.05, -1.0))
        a, r = st.me["l"], st.me["r"]
        g, off = ease(t, t0 - 0.1, t0 + 0.55), ease(t, T("pull") + 0.22, T("pull") + 0.75)
        a.h.set((0.42, 0.46, 0.50, 0.54), 0.35)
        tug = 0.006 * S(PI * ease(t, T("pull") - 0.35, T("pull") + 0.24))
        a.place(A @ tr((0, tug, 0)), off <= 0)
        P = a.h.root.matrix_world @ V3((0.012, 0.0400, -0.080))
        q = P + V3((0.10, -0.10, 0.10)) * (1 - g) + V3((0.09, -0.05, 0.115)) * off
        r.place(hold(r.h, q, V3((-0.70, 0.50, -0.50)), V3((-0.45, -0.25, -0.86)), 0.0260), True)
        if off > 0:
            row.b.matrix_world = tr(q - V3((0, 0, 0.003))) @ rot(0.5 * off, 4, "X")
        row.set(12) if off <= 0 else [setattr(e, "matrix_world", tr(row.at(k))) for k, e in enumerate(row.p[:12])]
        F(0, (0.35, -0.95, 1.85), (0.0, -0.4, 1.15), 0.45, 5.5, WARM), F(1, (-0.8, -0.3, 1.8), (0.0, -0.4, 1.15), 0.5, 4.0, MOSS)
    if w == "set":
        air, q = put(12, t0 + 0.42, "button")
        row.set(12, None, None if air else "button")
        if air:
            row.b.matrix_world = tr(q - V3((0, 0, 0.002)))
        F(0, (0.75, -0.55, 1.65), (0.3, 0.05, 1.0), 0.4, 4.0, WARM), F(1, (-0.6, 1.0, 1.7), (0.3, 0.1, 1.0), 0.8, 9, MOSS)
    if w == "ask1":
        row.set(12), row.mark(True)
        F(0, (0.60, -0.60, 1.75), (0.1, 0.05, 1.0), 0.4, 4.6, WARM), F(1, (-0.8, 1.2, 1.8), (0.1, 0.1, 1.0), 0.8, 14, MOSS)
    if w == "night":
        row.set(12)
        g = ease(t, T("creak") - 0.3, T("creak") + 1.6)
        B_.stand(-1.5 + 2.6 * g, 1.10, 60, t, 58, (20, -6), 0.0, 0.0, z=-0.17 + 0.03 * S(9 * t))
        F(0, (1.2, -2.7, 2.2), (0.3, 0, 1.3), 1.0, 16, WARM), F(1, (0.0, 1.35, 2.05), (0.0, 2.6, 0.9), 1.2, 110, MOSS), F(2, (0.0, 2.3, 2.6), (0.0, 7.0, 0.5), 2.0, 260, MOSS)
    if w == "porch":
        row.set(13)
        F(0, (0.9, -0.5, 1.7), (0.0, 0.15, 1.0), 0.5, 10, WARM), F(1, (-0.9, 1.9, 2.0), (0.0, 0.1, 1.0), 1.2, 42, (0.75, 0.88, 1.0))
    if w == "swamp":
        k = ease(t, t0 + 1.0, t0 + 1.8) * (1 - ease(t, t1 - 0.45, t1 - 0.30)) * (0.0 if abs(t - t0 - 3.0) < 0.07 else 1.0)
        st.glint[1].inputs["Emission Strength"].default_value = 3.0 * k
        for i, o in enumerate(st.dot):
            o.matrix_world = tr((0.62 + 0.19 * i, 12.6, -0.42 + 0.01 * i)) @ Matrix.Scale(9.0, 4) if k > 0 else Y.FAR

    # ---------------------------------------------------- uncle Remy
    old = w in MORN
    for o, c in zip(st.boots, st.clean):
        o.data.materials[0] = m["bootm"] if old else c
    say = BI.talk(st.saysr, t)
    if w == "house":
        row.set(12)
        F(0, (3.4, 9.0, 2.6), (0.0, 0.0, 1.2), 1.6, 420, GOLD), F(1, (0.3, -1.6, 1.9), (0.0, 0.0, 1.4), 0.6, 60, WARM)
    if w == "door":
        d_ = 0.62 * ease(t, t0 - 0.5, t0 + 1.7)
        M = tr((-1.20, 0.55 - d_, 0.0)) @ rot(0.10, 4, "Z")
        c = M @ tr((0.0, -0.36, 1.045 + 0.006 * S(5 * t))) @ rot(0.10, 4, "X")
        ha = tuple(grip(c @ V3((s_ * 0.205, 0.035, 0.008)), c.to_3x3() @ V3((-s_ * 0.45, -0.88, -0.10)), c.to_3x3() @ V3((-s_ * 0.85, 0.35, 0.38))) for s_ in (-1, 1))
        for h in R_.hands:
            h.set((0.42, 0.44, 0.46, 0.48), 0.30)
        R_.walk(M, d_ + 0.3, None, 0.04, 0.10, 0.4, ha)
        R_.look(8, -2, blink, 0.6)
        box.set(c, 12, None, True)
        F(0, (-0.15, -1.7, 2.0), (-1.2, -0.05, 1.45), 0.7, 26, WARM), F(1, (-0.7, 1.5, 2.0), (-1.2, 0.2, 1.4), 0.7, 45, GOLD)
    if w in ("eggs", "tap"):
        morn = w == "tap"
        M = tr((TX + 0.02, TY + 0.60, 0.0))
        C0 = tr((TX + 0.045, TY + 0.02, TZ)) @ rot(0.05, 4, "Z")
        E0 = V3((TX - 0.215, TY - 0.13, TZ))
        hr, hl = R_.hands
        if not morn:
            g, up = ease(t, T("more") - 0.55, T("more") + 0.15), ease(t, T("more") + 0.28, T("more") + 0.9)
            q = E0 + V3((0, 0, 0.0225)) + V3((0.07, 0.14, 0.15)) * (1 - g)
            wr = hold(hr, q + V3((0.03, 0.10, 0.10)) * up, V3((0.10, -0.66, -0.74)), V3((0.42, 0.55, -0.50)), 0.0400, R_.k, (0.44, 0.52, 0.60))
            hand = {12: Y.lying(q.x, q.y, q.z - 0.0225, 0.9)}
        else:
            k = 0 if t < T("e10") + 0.45 else 1 if t < T("e11") + 0.45 else 2
            ts = (T("e10"), T("e11"), T("e12"))
            top = C0 @ box.seat(9 + k) @ V3((0, 0, 0.060))
            pick = ease(t, T("e12") + 0.55, T("u3") - 0.25)
            lift = ease(t, T("u3") - 0.10, T("u3") + 0.75)
            tap = 0.050 * (1 - ease(t, ts[k] - 0.22, ts[k])) + 0.035 * ease(t, ts[k] + 0.10, ts[k] + 0.45)
            q = E0 + V3((0, 0, 0.0225)) + V3((0.10, 0.10, 0.17)) * lift
            hand = {12: Y.lying(q.x, q.y, q.z - 0.0225, 0.9 + 0.3 * lift)}
            if pick < 0.5:
                hr.set((0.22, 0.80, 0.84, 0.88), 0.80)
                fw = V3((0.18, -0.55, -0.81))
                tip = (hr.root.matrix_world.inverted() @ Y.Z.on_finger(hr, 0, (0.22, 0.80, 0.84, 0.88), 0.97)[0].translation) * R_.k
                Rm = grip(V3((0, 0, 0)), fw, V3((0.25, 0.80, -0.55)))
                wr = tr(top + V3((0, 0, 0.012 + tap)) + V3((-0.02, 0.05, 0.05)) * pick * 2 - Rm.to_3x3() @ tip) @ Rm
            else:
                wr = hold(hr, q + V3((0.03, 0.10, 0.10)) * (1 - ease(pick, 0.5, 1.0)), V3((0.10, -0.66, -0.74)), V3((0.42, 0.55, -0.50)), 0.0400, R_.k, (0.44, 0.52, 0.60))
        hl.set((0.30, 0.33, 0.36, 0.40), 0.25)
        wl = grip(C0 @ V3((0.215, 0.085, 0.060)), (-0.22, -0.90, -0.34), (-0.60, 0.15, -0.78))
        R_.pose(M, lean=0.14, nod=0.42, hands=(wr, wl), hint=(0.85, 0.45, -0.35))
        R_.look(0, -12, 0.7 * blink, 0.0)
        box.set(C0, 12, hand)
        if morn:
            F(0, (0.0, -2.7, 1.9), (TX, TY, 0.85), 0.8, 15, (1.0, 0.90, 0.76)), F(1, (1.7, -1.2, 1.7), (TX, TY + 0.3, 1.0), 0.6, 26, GOLD)
        else:
            F(0, (0.1, -2.6, 1.9), (TX, TY, 0.85), 0.7, 9, WARM), F(1, (1.7, -1.1, 1.7), (TX, TY + 0.3, 1.0), 0.6, 18, GOLD)
    if w in ("bump", "fall"):
        b = T("bump")
        x = 0.24 - 0.95 * (b - t) if t < b + 0.12 else 0.35 + 1.05 * (t - b - 0.12)
        hit = math.exp(-((t - b - 0.05) / 0.16) ** 2)
        y = 0.485 + 0.10 * ease(t, b, b + 0.8)
        M = tr((x, y, 0.0)) @ rot(PI / 2 + 0.10 * hit, 4, "Z") @ rot(0.05 * hit, 4, "Y")
        R_.walk(M, x + 2.0, None, 0.12, -0.55 * ease(t, b - 1.0, b - 0.2) * (1 - ease(t, b + 0.4, b + 0.9)), 0.6)
        R_.look(0, 0, blink, 0.0)
        row.set(13)
        if t > b:
            for k, e in enumerate(row.p[:12]):
                z = 0.022 * abs(S(PI * min(1.0, (t - b - 0.02 * abs(k - 9)) / (0.20 + 0.02 * (k % 4))))) if t > b + 0.02 * abs(k - 9) else 0.0
                e.matrix_world = tr(row.at(k) + V3((0, 0, z))) @ rot(row.r[k][0] + 0.5 * (t > b), 4, "Z") @ rot(9 * z, 4, "X")
            row.p[12].matrix_world = drop(t - b, row)
        if w == "bump":
            F(0, (1.6, 2.2, 2.0), (0.2, 0.3, 1.2), 0.9, 60, GOLD), F(1, (-1.0, 1.9, 1.9), (0.2, 0.4, 1.3), 0.6, 26, (0.75, 0.88, 1.0))
        else:
            F(0, (1.5, 1.5, 0.75), (0.6, 0.4, 0.0), 0.5, 34, GOLD), F(1, (-0.5, 1.2, 1.2), (0.5, 0.4, 0.0), 0.6, 12, (0.75, 0.88, 1.0))
    if w == "mud":
        z = Y.bank(0.40, 0.52)
        a = T("puts")
        g, back = ease(t, t0 - 0.2, t0 + 1.1), 0.02 * S(3.1 * t) * (1 - ease(t, a - 0.6, a))
        me = st.me["m"]
        me.h.set((0.34, 0.36, 0.38, 0.42), 0.30 + 0.10 * S(2.0 * t))
        turn = ease(t, a - 0.75, a - 0.10)                       # it feels in the mud, then stops, palm up
        P = V3((0.40 + back, 0.66 + 0.30 * (1 - g), z + 0.050 + 0.10 * (1 - g) + 0.055 * turn))
        me.place(grip(P, (-0.06, -0.94, -0.34 + 0.24 * turn), (0.25 * (1 - turn), -0.34 * (1 - turn), -0.94 + 1.90 * turn)), True)
        palm = me.h.root.matrix_world @ V3((0, -0.026, 0.070))
        k = ease(t, a - 0.10, a + 0.55)
        r = B_.hand["r"]
        r.set((0.34, 0.42, 0.52, 0.62), 0.62)
        if t > a - 0.35:
            c = palm + V3((0.0, -0.42, 0.24)) * (1 - k) + V3((0, -0.10, 0.10)) * ease(t, a + 0.75, a + 1.2) + V3((0, 0, 0.012))
            Y.point(r, c, (0.10, 0.72, -0.68), (0.0, -0.68, -0.72))
            st.loose.matrix_world = tr(c - V3((0, 0, 0.010)) if t < a + 0.62 else palm + V3((0, 0, 0.001))) @ rot(0.4, 4, "Z")
        eye = ease(t, a + 0.95, a + 1.15)
        go = min(1.0, max(0.0, (t - T("got1") - 0.55) / 1.05))
        args = dict(gait="stand", crouch=0.12, low=0.45 - 0.35 * go, look=(0, -4 + 4 * go), jaw=0.06 + 0.55 * ease(t, T("got1") + 0.6, T("got1") + 1.3), eyes=0.85 * eye, s=1.35, t=t)
        P0 = V3((0.16, -1.55, Y.bank(0.4, -0.6) - 0.05))
        B_.pose(P0.x, P0.y, 180, z=P0.z, **args)
        P0 = P0 + (L(0.0, -0.015, -0.40) - V3(B_.head)) * go ** 2
        B_.pose(P0.x, P0.y, 180, z=P0.z, **args)
        B_.eye_b.inputs["Emission Color"].default_value = (*AMBER, 1)
        F(0, (1.05, 1.5, -0.30), (0.40, 0.45, -1.35), 0.4, 20.0, (0.95, 0.85, 0.65)), F(1, (-0.9, 0.1, -0.35), (0.4, -0.2, -1.1), 0.5, 7.0 + 30 * eye, MOSS), F(2, (1.8, -0.6, -0.4), (0.4, -0.6, -1.0), 0.5, 3.0 + 18 * eye, MOSS)
    if w == "dawn":
        row.set(12, [0.5] * 13, "button", 1.0)
        F(0, (0.9, 3.6, 1.9), (0.0, 0.2, 0.8), 0.30, 520, (1.0, 0.74, 0.42)), F(1, (-1.2, 1.9, 2.1), (0.0, 0.2, 0.9), 1.0, 30, (0.80, 0.92, 1.0))
    if w == "boots":
        d_ = 0.80 * u
        M = tr((-1.20, 0.52 - d_, 0.0)) @ rot(0.04, 4, "Z")
        R_.walk(M, d_ + 0.12, None, 0.2, 0.0, 0.5)
        F(0, (-0.3, -1.7, 1.0), (-1.2, -0.1, 0.2), 0.7, 24, (1.0, 0.88, 0.70)), F(1, (-0.8, 1.5, 1.3), (-1.2, 0.0, 0.2), 0.5, 70, GOLD)
    if w in ("guest", "last"):
        M = tr((TX + 0.02, TY + 0.60, 0.0))
        C0 = tr((TX + 0.045, TY + 0.02, TZ)) @ rot(0.05, 4, "Z")
        hr, hl = R_.hands
        hl.set((0.30, 0.33, 0.36, 0.40), 0.25)
        wl = grip(C0 @ V3((0.215, 0.085, 0.060)), (-0.22, -0.90, -0.34), (-0.60, 0.15, -0.78))
        if w == "guest":
            hr.set((0.26, 0.30, 0.33, 0.36), 0.25)
            wr = grip(V3((TX - 0.26, TY + 0.13, TZ + 0.030)), (0.25, -0.95, -0.05), (0.05, 0.0, -1.0))
            R_.pose(M, lean=0.10, nod=0.20 + 0.05 * S(0.9 * t), turn=0.10 * S(0.5 * t), tilt=0.05, hands=(wr, wl), hint=(0.85, 0.45, -0.35))
            R_.look(4, -6, 0.42 * blink, 0.0)
            hand = {12: Y.lying(TX - 0.215, TY - 0.13, TZ, 0.9)}
        else:
            g, k = ease(t, T("e4") + 0.10, T("e4") + 1.0), ease(t, T("e4") + 0.75, T("e4") + 1.25)
            q = V3((TX - 0.060, TY + 0.300, 1.330 + 0.004 * S(1.3 * t)))
            wr = hold(hr, q, V3((0.52, -0.30, 0.80)), V3((0.62, -0.62, -0.10)), 0.0400, R_.k, (0.44, 0.52, 0.60))
            hand = {12: tr(q - V3((0, 0, 0.029))) @ rot(0.12, 4, "Y")}
            R_.pose(M, lean=0.05, nod=0.40 - 0.42 * g + 0.030 * S(9 * t) * say, turn=0.03 * S(0.6 * t), tilt=-0.10 * ease(t, T("u4"), T("u4") + 0.6), hands=(wr, wl), hint=(0.85, 0.45, -0.35))
            R_.look(0, -16 * (1 - g), (0.55 + 0.45 * g) * (blink if t < T("e4") + 0.4 else 1.0), 0.5 * ease(t, T("u4") - 0.2, T("u4") + 0.5))
            bpy.context.view_layer.update()
            st.glint[1].inputs["Emission Strength"].default_value = 0.95 * k
            for e, o in zip(R_.gaze, st.dot):
                o.matrix_world = e.matrix_world @ tr((0, -0.0140, 0)) @ Matrix.Diagonal((1.7, 0.35, 1.7, 1.0)) if k > 0 else Y.FAR
        box.set(C0, 12, hand)
        F(0, (0.05, -2.6, 1.75), (TX, TY + 0.55, 1.50), 0.7, 13 if w == "guest" else 11, (1.0, 0.90, 0.76)), F(1, (1.7, -0.6, 1.9), (TX, TY + 0.6, 1.5), 0.6, 34, GOLD), F(2, (-0.6, -0.4, 1.9), (TX, TY + 0.6, 1.5), 0.6, 18, (0.75, 0.90, 1.0))
    st.cam_o.data.dof.focus_distance = focus(st, f)


def drop(s, row):
    """The thirteenth penny, s seconds after the bump: off the sill, three bounces, a curve on its edge, and down between two boards."""
    from mathutils import Matrix, Vector as V3
    tr, rot = Matrix.Translation, Matrix.Rotation
    R, yg = 0.0215, 0.155 + 0.069 * 4 + 0.0345
    a = row.at(12)
    B0 = V3((0.44, 0.40, R))
    if s < 0.42:
        g = s / 0.42
        p = a.lerp(B0, g)
        p.z = a.z + 0.02 + (B0.z - a.z - 0.02) * g * g
        return tr(p) @ rot(9 * g, 4, "X") @ rot(5 * g, 4, "Y")
    at, dt = 0.42, 0.26
    x = 0.44
    while dt > 0.05 and s > at + dt:
        at, dt, x = at + dt, dt * 0.62, x + 0.05 * dt / 0.26
    spin = -16 * (min(s, 1.87) - 0.42)
    g = min(1.0, max(0.0, (s - 0.95) / 0.92))
    if dt > 0.05:
        v = (s - at) / dt
        p = V3((x + 0.05 * dt / 0.26 * v, 0.40 + 0.02 * v * dt, R + 1.23 * dt * dt * 4 * v * (1 - v)))
        return tr(p) @ rot(0.5 * dt / 0.26, 4, "Z") @ rot(math.pi / 2 + 0.6 * dt / 0.26 * math.sin(20 * s), 4, "X") @ rot(spin, 4, "Z")
    X = 0.515 + 0.30 * (1 - (1 - g) ** 1.5)
    Y_ = 0.41 + (yg - 0.41) * math.sin(math.pi / 2 * g) + 0.10 * g * (1 - g) ** 2 * 1.6
    z = R - 0.0 if s < 1.87 else R - 4.9 * (s - 1.87) ** 2 - 0.35 * (s - 1.87)
    return tr((X, Y_, z)) @ rot(0.55 * (1 - g) ** 1.4 - 0.25 * g * (1 - g), 4, "Z") @ rot(math.pi / 2 + 0.16 * (1 - g) * math.sin(11 * s), 4, "X") @ rot(spin, 4, "Z")


FOCUS = dict(count=(0.26, 0.13, 0.96), count2=(0.26, 0.13, 0.96), teen=(0.36, 0.13, 0.96), lay=(0.14, 0.10, 0.97), close=(0.36, 0.10, 0.97), porch=(0.0, 0.2, 0.95), swamp=(0.6, 12.6, -0.4), door=(-1.2, -0.05, 1.5), bump=(0.2, 0.35, 1.0), night=(0.0, 0.1, 1.3),
             ask1=(0.22, 0.12, 0.96), mud=(0.40, 0.52, -1.33), cuff=(0.0, -0.42, 1.18), set=(0.36, 0.12, 0.97), over=(-0.30, 0.20, 0.98), all=(0.0, 0.20, 1.1), clock=(0.86, -0.05, 1.62), dawn=(0.0, 0.18, 0.96), boots=(-1.2, -0.1, 0.15), tap=(TX, TY, 0.80), eggs=(TX, TY, 0.80),
             guest=(TX, TY + 0.45, 1.55), last=(TX, TY + 0.44, 1.58), house=(0.0, 1.5, 0.8), hook=(0.10, 0.34, 1.2))


def focus(st, f):
    from mathutils import Vector as V3
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    z = lambda p: max(0.12, -(f["cam"].inverted() @ V3(p)).z)    # noqa: E731
    if w == "fall":
        return z(tuple(drop(min(t - T("bump"), 1.9), st.row).translation))
    if w == "mud" and t > T("got1") + 0.2 or w in ("face", "ask2", "think", "sash"):
        return z(st.beast.head) if hasattr(st.beast, "head") else 1.0
    return z(FOCUS[w])


def movers(st):
    import bayou as Y
    mesh = lambda *r: [o for q in r for o in Y.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    d = dict(beast=mesh(st.beast.root), pawl=mesh(st.beast.hand["l"].root), pawr=mesh(st.beast.hand["r"].root), remy=st.remy.parts(), mel=mesh(st.me["l"].h.root), mer=mesh(st.me["r"].h.root), box=mesh(st.box.root, *st.box.eggs))
    return d, ("r_eye", "n_", "j_fly", "j_glass", "j_duckw", "water", "j_bank", "j_prints")


CAMERA = [
    ("0.0", *look((0.17, -0.70, 1.46), (0.05, 0.30, 1.13), 24)), ("n10-0.30", *look((0.13, -0.60, 1.45), (0.05, 0.30, 1.11), 24)),
    ("n10-0.30", *look((0.00, 0.72, 1.52), (0.22, 0.12, 0.96), 34, "cut")), ("a2-0.25", *look((0.10, 0.70, 1.50), (0.30, 0.12, 0.96), 36)),
    ("a2-0.25", *look((0.10, -0.50, 1.60), (0.20, 0.45, 1.60), 34, "cut")), ("b1-0.25", *look((0.12, -0.34, 1.60), (0.20, 0.45, 1.60), 36)),
    ("b1-0.25", *look((2.30, 12.6, -0.75), (-0.2, 0.0, 1.10), 27, "cut")), ("m1-0.25", *look((1.90, 9.8, -0.85), (-0.2, 0.0, 1.05), 27)),
    ("m1-0.25", *look((0.07, -0.52, 1.60), (0.12, 0.10, 0.99), 25, "cut")), ("beans-0.15", *look((0.09, -0.48, 1.56), (0.15, 0.10, 0.99), 26)),
    ("beans-0.15", *look((0.05, -0.34, 1.40), (0.30, 0.09, 0.99), 30, "cut")), ("he-0.15", *look((0.08, -0.28, 1.36), (0.31, 0.10, 0.99), 32)),
    ("he-0.15", *look((-1.25, 1.30, 1.42), (0.02, 0.08, 1.08), 25, "cut")), ("loses-0.15", *look((-0.88, 1.02, 1.40), (0.02, 0.10, 1.04), 27)),
    ("loses-0.15", *look((-0.10, 1.78, 1.18), (0.45, 13.0, 0.05), 27, "cut")), ("b2-0.30", *look((-0.06, 2.00, 1.12), (0.55, 13.0, -0.05), 30)),
    ("b2-0.30", *look((-0.42, -2.30, 1.42), (-1.15, 0.0, 1.30), 26, "cut")), ("u1-0.20", *look((-0.52, -2.00, 1.44), (-1.16, 0.0, 1.34), 27)),
    ("u1-0.20", *look((0.60, -2.66, 1.40), (0.62, -1.68, 0.88), 29, "cut")), ("b3-0.25", *look((0.56, -2.56, 1.32), (0.58, -1.72, 0.85), 31)),
    ("b3-0.25", *look((1.95, 1.62, 1.42), (0.10, 0.36, 1.22), 27, "cut")), ("bump+0.33", *look((1.80, 1.48, 1.40), (0.24, 0.32, 1.10), 29)),
    ("bump+0.33", *look((0.22, 0.98, 0.34), (0.54, 0.42, 0.05), 28, "cut")), ("b4-0.35", *look((0.44, 0.94, 0.30), (0.77, 0.45, 0.01), 30)),
    ("b4-0.35", *look((0.22, -1.62, 1.50), (0.0, 0.0, 1.36), 25, "cut")), ("again-0.20", *look((0.12, -1.30, 1.50), (0.0, 0.0, 1.34), 26)),
    ("again-0.20", *look((-0.24, -0.38, 1.48), (-0.24, 0.10, 0.955), 27, "cut")), ("c1-0.10", *look((0.19, -0.40, 1.50), (0.21, 0.10, 0.955), 27)), ("w1-0.10", *look((0.20, -0.39, 1.49), (0.22, 0.10, 0.955), 27)),
    ("w1-0.10", *look((0.52, 1.36, -0.72), (0.40, 0.40, -1.26), 23, "cut")), ("rw1", *look((0.47, 1.24, -0.78), (0.40, 0.20, -1.12), 24)),
    ("rw1", *look((0.19, -0.40, 1.50), (0.21, 0.10, 0.955), 27, "cut")), ("d1-0.10", *look((0.20, -0.39, 1.49), (0.22, 0.10, 0.955), 27)),
    ("d1-0.10", *look((-0.03, -0.92, 1.60), (-0.05, -0.40, 1.16), 28, "cut")), ("d1_e+0.62", *look((-0.03, -0.86, 1.56), (-0.05, -0.40, 1.18), 30)),
    ("d1_e+0.62", *look((0.06, -0.32, 1.38), (0.30, 0.09, 0.98), 31, "cut")), ("r1-0.30", *look((0.07, -0.30, 1.37), (0.30, 0.09, 0.98), 32)),
    ("r1-0.30", *look((0.02, 0.72, 1.50), (0.24, 0.12, 0.96), 35, "cut")), ("r2-0.25", *look((0.12, 0.66, 1.42), (0.33, 0.12, 0.96), 38)),
    ("r2-0.25", *look((-0.58, -0.56, 1.42), (-0.20, 0.26, 1.09), 25, "cut")), ("d2-0.25", *look((-0.54, -0.50, 1.41), (-0.20, 0.26, 1.08), 25)),
    ("d2-0.25", *look((0.40, -1.62, 1.52), (0.40, 0.0, 1.46), 23, "cut")), ("d3-0.20", *look((0.42, -1.46, 1.52), (0.42, 0.0, 1.48), 23)),
    ("d3-0.20", *look((0.10, -0.66, 1.58), (0.15, 0.30, 1.48), 29, "cut")), ("c2-0.10", *look((0.12, -0.54, 1.58), (0.16, 0.30, 1.48), 30)), ("w2-0.10", *look((0.12, -0.53, 1.58), (0.16, 0.30, 1.48), 30)),
    ("w2-0.10", *look((0.10, 0.70, 1.46), (0.34, 0.13, 0.96), 38, "cut")), ("w3-0.15", *look((0.16, 0.62, 1.38), (0.36, 0.14, 0.96), 42)),
    ("w3-0.15", *look((0.08, -0.98, 1.40), (0.03, 0.20, 1.28), 26, "cut")), ("rw2", *look((0.06, -0.86, 1.36), (0.03, 0.20, 1.26), 27)),
    ("rw2", *look((0.12, -0.54, 1.58), (0.16, 0.30, 1.48), 30, "cut")), ("e1-0.10", *look((0.12, -0.53, 1.58), (0.16, 0.30, 1.48), 30)),
    ("e1-0.10", *look((0.11, -0.42, 1.60), (0.20, 0.45, 1.59), 35, "cut")), ("r5-0.25", *look((0.12, -0.36, 1.60), (0.20, 0.45, 1.59), 36)),
    ("r5-0.25", *look((0.02, -0.92, 1.50), (0.0, 0.22, 1.20), 23, "cut")), ("e2-0.30", *look((0.01, -0.82, 1.48), (0.0, 0.22, 1.18), 23)),
    ("e2-0.30", *look((-1.20, 1.75, 1.45), (0.05, 0.42, 0.62), 23, "cut")), ("e3-0.30", *look((-0.70, 1.15, 1.42), (0.05, 0.16, 0.92), 26)),
    ("e3-0.30", *look((-0.70, -1.45, 0.30), (-1.20, -0.02, 0.24), 32, "cut")), ("tired-0.15", *look((-0.74, -1.72, 0.30), (-1.20, -0.25, 0.24), 32)),
    ("tired-0.15", *look((0.42, -2.62, 1.44), (0.62, -1.15, 1.42), 29, "cut")), ("u2-0.25", *look((0.46, -2.46, 1.44), (0.62, -1.15, 1.44), 30)),
    ("u2-0.25", *look((0.60, -2.62, 1.38), (0.62, -1.70, 0.86), 30, "cut")), ("e4-0.30", *look((0.56, -2.50, 1.30), (0.58, -1.72, 0.88), 32)),
    ("e4-0.30", *look((0.60, -2.36, 1.46), (0.62, -1.15, 1.50), 32, "cut")), ("end+0.1", *look((0.60, -2.02, 1.50), (0.62, -1.15, 1.535), 36)),
]

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
EP = dict(
    slug="rougarou", look="bayou", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    spoken={"cher": "sha", "Remy": "Ray-mee"}, cap_y=[("e4-0.30", "end+9", 1285)],
    black=[("got1+1.60", "rw1"), ("got2+1.60", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.75", "rw2")],
    choices=[dict(id="c1", title="YOU'RE ONE SHORT", a="GET THE PENNY BACK", b="USE A BUTTON", wrong="a", rewind="rw1", again="d1-0.15"),
             dict(id="c2", title="WHAT DO YOU SAY?", a="THIRTEEN", b="ONE", wrong="a", rewind="rw2", again="e1-0.15")],
    pairs=[("beast", "pawl"), ("beast", "pawr"), ("pawr", "mer"), ("mel", "mer"), ("remy", "box")],
    mix=[
        ("marsh_night", "0", "b1-0.25", 0.20, dict(fade=0.1, fadein=0.05, lp=2600)),
        *[("coin_slide", x - 0.03, x + 0.72, 0.52, ONE) for x in (0.30, 1.25, 2.20, 3.15)],
        *[("coin_slide", f"{x}-0.03", f"{x}+0.72", 0.62, ONE) for x in ("n10", "n11", "n12")],
        ("wolf_growl", "n12+0.7", "a2+0.6", 0.30, dict(loop=False, fade=0.3, fadein=0.1)),
        ("marsh_dawn", "b1-0.25", "m1-0.25", 0.32, LOOP), ("frog_pond", "b1-0.25", "m1-0.25", 0.14, LOOP),
        ("frog_pond", "m1-0.25", "he-0.15", 0.13, dict(fade=0.05, fadein=0.03, lp=3200)),
        ("coin_set", "m1+0.42", "m1+0.98", 0.60, ONE), ("coin_set", "m1+1.42", "m1+1.98", 0.60, ONE), ("coin_set", "beans+0.95", "beans+1.50", 0.70, ONE),
        ("frog_pond", "he-0.15", "b2-0.30", 0.24, dict(fade=0.05, fadein=0.03, start=4.0)), ("bow_drops", "loses+0.7", "loses+3.2", 0.34, dict(loop=False, fade=0.3, fadein=0.01)),
        ("home_door", "b2-0.30", "b2+1.9", 0.42, dict(loop=False, fade=0.3, fadein=0.005)), ("marsh_dawn", "b2-0.30", "u1-0.20", 0.24, dict(fade=0.05, fadein=0.03, start=2.0)),
        ("marsh_dawn", "u1-0.20", "b3-0.25", 0.12, dict(fade=0.05, fadein=0.03, lp=2400, start=3.0)), ("egg_tap", "more+0.13", "more+0.80", 0.62, ONE),
        ("marsh_dawn", "b3-0.25", "b4-0.35", 0.24, dict(fade=0.06, fadein=0.03, start=1.0)), ("walkway_steps", "b3-0.25", "bump-0.02", 0.36, dict(fade=0.06, fadein=0.03)),
        ("coins_hop", "bump-0.01", "bump+1.10", 0.72, ONE), ("coin_fall", "bump", "bump+2.85", 0.80, ONE), ("walkway_steps", "bump+0.35", "b4-0.35", 0.20, dict(fade=0.6, fadein=0.1, lp=1500, start=2.0)),
        ("marsh_night", "b4-0.35", "w1-0.10", 0.17, dict(fade=0.05, fadein=0.03, lp=2200)), ("porch_steps", "creak-0.25", "creak+2.3", 0.42, dict(loop=False, fade=0.4, fadein=0.02, lp=2400)),
        ("kitchen_clock", "b4-0.35", "w1-0.10", 0.10, LOOP),
        ("frog_pond", "w1-0.10", "puts+0.4", 0.15, dict(fade=0.4, fadein=0.03, lp=2600)), ("wet_steps", "w1", "w1+2.6", 0.30, dict(loop=False, fade=0.3, fadein=0.02)),
        ("coin_set", "puts+0.62", "puts+1.18", 0.34, ONE), ("breath_cold", "puts+0.9", "got1+0.6", 0.42, dict(loop=False, fade=0.2, fadein=0.05)),
        ("wolf_growl", "puts+1.3", "got1+0.9", 0.46, dict(loop=False, fade=0.2, fadein=0.1)), ("wolf_lunge", "got1+0.55", "got1+1.75", 0.75, ONE),
        ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE), ("marsh_night", "rw1+1.6", "d2-0.25", 0.17, dict(fade=0.05, fadein=0.2, lp=2200, start=3.0)),
        ("wool_coat", "d1-0.10", "pull", 0.26, dict(loop=False, fade=0.2, fadein=0.05)), ("button_rip", "pull-0.23", "pull+0.62", 0.66, ONE), ("coin_set", "d1_e+1.04", "d1_e+1.42", 0.46, dict(loop=False, fade=0.1, fadein=0.002, lp=2600)),
        *[("coin_slide", f"{x}-0.03", f"{x}+0.72", 0.62, ONE) for x in ("n9", "m10", "m11", "m12", "one", "two1")],
        ("wolf_growl", "m12+0.75", "r2-0.05", 0.46, dict(loop=False, fade=0.3, fadein=0.08)),
        ("clock_run", "d2-0.05", "d2+2.90", 0.27, dict(loop=False, fade=0.2, fadein=0.01)), ("marsh_night", "d2-0.25", "d3-0.20", 0.16, dict(fade=0.05, fadein=0.03, lp=2000, start=6.0)),
        *[("coin_slide", f"d2+{x}", f"d2+{x + 0.6:.2f}", 0.24, dict(loop=False, fade=0.1, fadein=0.002, lp=2600)) for x in (0.5, 1.1, 1.7, 2.3, 2.9, 3.5)],
        ("kitchen_clock", "d3-0.20", "w2-0.10", 0.13, LOOP), ("breath_cold", "looks+0.1", "looks+1.6", 0.28, dict(loop=False, fade=0.3, fadein=0.1)),
        ("coin_slide", "teen2-0.03", "teen2+0.72", 0.70, ONE), ("window_open", "w3+0.10", "w3+1.80", 0.60, dict(loop=False, fade=0.2, fadein=0.01)),
        ("wolf_growl", "w3+0.6", "got2+0.8", 0.48, dict(loop=False, fade=0.2, fadein=0.1)), ("wolf_lunge", "got2+0.60", "got2+1.75", 0.75, ONE),
        ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE), ("kitchen_clock", "rw2+1.6", "r5-0.25", 0.13, dict(fade=0.05, fadein=0.2)),
        ("marsh_night", "r5-0.25", "e2-0.30", 0.16, dict(fade=0.05, fadein=0.03, lp=2200, start=1.0)),
        *[("coin_slide", f"{x}-0.03", f"{x}+0.72", 0.60, ONE) for x in ("o1", "o2", "o3", "o4")],
        ("marsh_dawn", "e2-0.30", "e3-0.30", 0.42, LOOP), ("marsh_dawn", "e3-0.30", "end", 0.17, dict(fade=0.3, fadein=0.03, lp=2600, start=3.5)),
        ("porch_steps", "e3-0.30", "tired-0.15", 0.50, dict(loop=False, fade=0.2, fadein=0.02)), ("home_door", "e3-0.30", "e3+1.6", 0.26, dict(loop=False, fade=0.3, fadein=0.005)),
        *[("egg_tap", f"{x}-0.01", f"{x}+0.62", 0.52, ONE) for x in ("e10", "e11", "e12")],
        ("kitchen_clock", "tired-0.15", "end", 0.12, LOOP), ("wolf_growl", "u4_e+0.10", "end", 0.26, dict(loop=False, fade=0.3, fadein=0.15)),
    ],
    sound=dict(drone=[("0", 0.55), ("b1", 0.22), ("loses", 0.45), ("b2", 0.18), ("bump+0.3", 0.35), ("b4", 0.45), ("c1", 0.62), ("w1", 0.45), ("puts", 0.70), ("got1", 0.85), ("rw1", 0.30), ("d1", 0.32), ("m12+0.6", 0.66), ("d2", 0.45), ("looks", 0.70), ("c2", 0.66), ("w2", 0.60), ("w3", 0.75), ("got2", 0.88), ("rw2", 0.35), ("e1", 0.55), ("r5", 0.40), ("e2", 0.12), ("e12", 0.25), ("e4", 0.50), ("u4", 0.66), ("end", 0.70)],
               booms=[("n10-0.30", 0.30), ("w1-0.10", 0.40), ("puts+1.0", 0.40), ("w3-0.15", 0.40), ("d3-0.20", 0.30), ("e4+0.8", 0.28)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[]),
    say=[
        dict(id="a1", text="Something is at your window. It's counting the pennies you left there.", pre=0.35, post=0.45),
        dict(id="r0", text="Ten. ... Eleven. ... Twelve.", voice="rouga", post=0.55, marks={"n10": "Ten", "n11": "Eleven", "n12": "Twelve"}),
        dict(id="a2", text="It can only count to twelve. That's the only reason you're still alive.", post=0.50),
        dict(id="b1", text="Your grandmother lives way out on the bayou. She's in the hospital tonight, so you're watching the house.", post=0.45),
        dict(id="m1", text="Thirteen on the sill, cher. Pennies, beans, buttons, it don't matter. He's got to count them.", voice="mawmaw", post=0.30, marks={"beans": "Pennies", "he": "He's"}),
        dict(id="m2", text="But he only knows up to twelve. So he loses his place, and he starts all over. All night long.", voice="mawmaw", post=0.55, marks={"loses": "So"}),
        dict(id="b2", text="At sundown, your uncle Remy drops off some eggs.", post=0.40),
        dict(id="u1", text="That's a dozen. ... And one more.", voice="remy", post=0.60, marks={"more": "And"}),
        dict(id="b3", text="On his way out, he bumps into the window sill.", post=2.10, marks={"bump": "bumps"}),
        dict(id="b4", text="Late that night, the porch creaks. So you count them again. ... Twelve.", post=0.55, marks={"creak": "creaks", "again": "So"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You reach down into the mud. And something puts it in your hand.", pre=0.1, post=0.55, marks={"puts": "something"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="d1", text="Buttons count, too. So you pull one off your sleeve.", pre=1.7, post=1.75, marks={"pull": "pull"}),
        dict(id="r1", text="Nine. ... Ten. ... Eleven. ... Twelve.", voice="rouga", post=1.60, marks={"n9": "Nine", "m10": "Ten", "m11": "Eleven", "m12": "Twelve"}),
        dict(id="r2", text="One. ... Two.", voice="rouga", post=0.55, marks={"one": "One", "two1": "Two"}),
        dict(id="d2", text="Two o'clock. Three o'clock. Four. It keeps starting over.", post=0.50, marks={"two": "Two", "three": "Three", "four": "Four"}),
        dict(id="d3", text="And then, it stops. And it looks at you.", post=0.55, marks={"looks": "looks"}),
        dict(id="r3", text="What comes after twelve?", voice="rouga", post=0.35),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="Thirteen, you say.", pre=0.1, post=0.45),
        dict(id="r4", text="Thir... teen.", voice="rouga", post=0.55, marks={"teen2": "teen"}),
        dict(id="w3", text="Now it can finish.", post=0.40),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="e1", text="One, you say.", pre=1.7, post=0.90),
        dict(id="r5", text="One. ... One. ... Two. ... Three.", voice="rouga", post=0.70, marks={"o1": "One", "o2": "One@2", "o3": "Two", "o4": "Three"}),
        dict(id="e2", text="When the sun comes up, it's gone.", post=1.00),
        dict(id="e3", text="Uncle Remy stops by for breakfast. He looks like he hasn't slept.", post=0.45, marks={"tired": "He"}),
        dict(id="u2", text="Ten. ... Eleven. ... Twelve.", voice="remy", post=1.10, marks={"e10": "Ten", "e11": "Eleven", "e12": "Twelve"}),
        dict(id="u3", text="And one more.", voice="remy", post=0.80),
        dict(id="e4", text="Then he looks up at you.", post=0.55),
        dict(id="u4", text="Say, cher. ... What comes after twelve?", voice="remy", post=1.20),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

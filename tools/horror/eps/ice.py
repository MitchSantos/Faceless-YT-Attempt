"""Nightmare Minutes EP07: Under the Ice. Told story, no gore, nobody is taken on screen.
Folklore: the Qalupalik of the Inuit: it lives under the sea ice, hums to draw children to thin ice, and carries them off in the
back of its parka; the knocking is part of several tellings. The fishing hole in the floor is ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

IX, IY = 0.6, 27.0                        # the clear ice
X = 450.0                                 # the inside of the cabin is built far away from the outside
HX, HYY = X + 0.30, 0.30                  # the hole in the floor
KN = ("kn1+0.10", "kn1+0.80", "kn1+1.42")
MK = ("kn2+0.10", "kn2+0.62", "kn2+1.14")
LK = ("kn3+0.10", "kn3+0.78", "kn3+1.40", "d1-0.05")


def build(st):
    import bpy
    from mathutils import Vector
    import arctic as A
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    sc.cycles.transparent_max_bounces = 28
    st.sun.visible_glossy = False                               # no disc mirrored in the ice
    st.cam_o.data.clip_end = 2000
    nt = sc.world.node_tree
    bg = nt.nodes["Background"]
    tc, sx, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sx.inputs[0]), nt.links.new(sx.outputs["Z"], rp.inputs[0]), nt.links.new(rp.outputs[0], bg.inputs["Color"])
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.050, 0.115, 0.150, 1)
    e[1].position, e[1].color = 1.0, (0.008, 0.016, 0.040, 1)
    rp.color_ramp.elements.new(0.25).color = (0.020, 0.048, 0.085, 1)
    st.bg = bg.inputs["Strength"]
    st.wave, st.aur = A.aurora()
    A.stars(random.Random(2))
    A.snow(random.Random(4))
    A.clear_ice(random.Random(12))
    st.win = A.cabin(random.Random(6), sc)
    st.room = A.inside(X, random.Random(7), sc)
    st.below = A.Below(sc)
    st.father = A.Father(sc)
    st.boots, st.hand = A.child(random.Random(9))

    def area(name, size, col):
        li = bpy.data.lights.new(name, "AREA")
        li.size, li.color, li.energy = size, col, 0
        o = bpy.data.objects.new(name, li)
        o.visible_camera = o.visible_glossy = False
        sc.collection.objects.link(o)
        return o
    st.icefill, st.roomfill = area("icefill", 0.9, (0.55, 1.0, 0.80)), area("roomfill", 1.1, (1.0, 0.66, 0.42))
    sc.view_settings.exposure = 0.6
    st.cam_o.data.dof.use_dof = True
    st.sc = sc
    return sc


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def inside_at(T, t):
    return T("a3-0.2") <= t < T("a5-0.25") or t >= T("bolted-0.80")


def green(T, t):
    """How bright the northern lights are."""
    if t < T("a2-0.25"):
        return 0.85
    if t < T("b1-0.3"):
        return 0.10 if t < T("a4") else 0.42
    return 0.12 + 0.88 * ease(t, T("b1+0.1"), T("b1+2.3"))


def hit(T, t, ks, k=9.0):
    """1 right at a knock, gone a moment later."""
    return max([math.exp(-(t - T(x)) * k) for x in ks if t >= T(x)] or [0.0])


def lid_open(T, t):
    return 0.030 * ease(t, T("d1_e+0.15"), T("d1_e+0.45")) * (1 - ease(t, T("d1_e+0.50"), T("d1_e+0.70"))) + 0.42 * ease(t, T("d1_e+0.80"), T("d1_e+2.0"))


def animate(st, f):
    from mathutils import Matrix, Vector
    T, t = st.T, f["t"]
    import hag as H
    far = Matrix.Translation((0, -400, 0))
    ind = inside_at(T, t)
    g = green(T, t)
    flick = 1 + 0.10 * math.sin(t * 9.1) * math.sin(t * 5.3 + 1) + 0.06 * math.sin(t * 17.0 + 2)
    # sky and light
    st.wave.default_value, st.aur.default_value = 3.0 + 0.16 * t, 1.55 * g * (0.90 + 0.10 * math.sin(t * 1.7))
    st.sun.rotation_euler = Vector((0.25, 0.30, -1.0)).to_track_quat("-Z", "Y").to_euler()
    st.sun.data.energy, st.sun.data.angle = 0.0 if ind else 0.42 + 0.78 * g, 0.7
    st.sun.data.color = (0.55 - 0.30 * g, 0.72 + 0.28 * g, 1.0 - 0.32 * g)
    st.bg.default_value = 0.0 if ind else 0.85
    st.win.energy = 0 if ind else 26 * flick
    st.sc.view_settings.exposure = 0.85 if ind else 0.75
    # the room
    R = st.room
    R["k_lampl"].energy, R["k_firel"].energy = (38 * flick, 24 * flick * (1.05 - 0.05 * math.sin(t * 23))) if ind else (0, 0)
    R["lamp"].rotation_euler = (0.020 * math.sin(t * 1.9), 0.030 * math.sin(t * 1.5 + 1) + 0.05 * hit(T, t, LK, 2.0) * math.sin((t - T("kn3")) * 9), 0)
    st.roomfill.data.energy = 20 + 14 * ease(t, T("c3_e"), T("d1+0.5")) if ind else 0
    st.roomfill.matrix_world = Matrix.Translation((X + 0.05, -1.45, 1.90)) @ Vector((0.05, 0.8, -0.8)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    late = t >= T("bolted-0.80")
    R["bolt"].location.x = R.setdefault("bx", R["bolt"].location.x) + 0.0 - 0.165 * (ease(t, T("bolted-0.10"), T("bolted+0.22")) if late else 0)
    R["water"]["r0"].value, R["water"]["r1"].value = 0.45 * math.cos(t * 5.0), 0.45 * math.sin(t * 5.0)
    tug = 0.012 * hit(T, t, ("lives+2.1", "lives+2.9"), 5.0)
    R["stick"].location.z, R["line"].location.z = (0.045 - 0.2 * tug, 0.045 - tug) if not late else (-50, -50)
    lid = Matrix.Translation((HX, HYY, 0.0305))
    if late:
        a = lid_open(T, t) + 0.030 * hit(T, t, LK, 14.0)
        lid = lid @ Matrix.Translation((0, 0.375, 0)) @ Matrix.Rotation(-a, 4, "X") @ Matrix.Translation((0, -0.375, 0))
    R["lid"].matrix_world = lid if late else far
    # the one below
    B = st.below
    B.pose()
    B.grip(0), B.grip(1)
    st.icefill.data.energy = 0
    if t < T("a2-0.25"):                                        # it drifts by, right under you
        u = t / T("a2-0.25")
        B.pose(IX + 0.62 - 1.05 * u, IY + 0.10 + 0.28 * u, -0.62 + 0.24 * math.sin(math.pi * min(1, u * 1.1)), 38 - 16 * u, t=t, hands=None)
        st.icefill.data.energy, st.icefill.location, st.icefill.rotation_euler = 52, (IX + 0.2, IY - 0.2, 2.2), (0, 0, 0)
    elif T("a5-0.25") <= t < T("b1-0.3"):                       # passing below, the coat trailing
        u = (t - T("a5-0.25")) / (T("b1-0.3") - T("a5-0.25"))
        B.pose(IX - 0.20 + 0.40 * u, IY - 1.10 + 2.2 * u, -0.36 + 0.07 * math.sin(u * 4), -12 + 6 * math.sin(u * 5), t=t)
        st.icefill.data.energy, st.icefill.location, st.icefill.rotation_euler = 150, (IX, IY + 0.1, 2.6), (0, 0, 0)
    elif T("b4-0.1") <= t < T("c1-0.15"):                       # the hand, then the face
        k = ease(t, T("hand-0.34"), T("hand+0.06"))
        k2 = ease(t, T("hand+1.15"), T("hand+1.70"))
        r = ease(t, T("hand+0.30"), T("hand+2.6"))
        hs = [(IX - 0.215 + 0.05 * (1 - k2), IY + 0.235 - 0.10 * (1 - k2), -0.006 - 1.2 * (1 - k2), 14), (IX + 0.155 - 0.03 * (1 - k), IY + 0.170 - 0.12 * (1 - k), -0.006 - 1.4 * (1 - k), -8)]
        B.pose(IX - 0.030, IY + 0.40 - 0.04 * r, -1.75 + 1.52 * r if t >= T("hand-0.4") else -60, 0 + 3 * math.sin(t * 0.8), hands=hs if t >= T("hand-0.4") else None, t=t)
        st.icefill.data.energy, st.icefill.location, st.icefill.rotation_euler = 15, (IX - 0.35, IY + 0.55, 1.25), (0.25, -0.22, 0)
    elif T("right-0.15") <= t < T("b4-0.1"):
        st.icefill.data.energy, st.icefill.location, st.icefill.rotation_euler = 14, (IX - 0.4, IY + 0.7, 1.9), (0.2, -0.1, 0)
    if t >= T("d1_e+1.2"):                                      # fingers over the edge
        for i, (x, d, tr) in enumerate(((HX - 0.135, 0.0, 0.10), (HX + 0.085, 0.42, -0.08))):
            k = ease(t, T("d1_e+1.30") + d, T("d1_e+1.95") + d)
            q = ease(t, T("d1_e+1.62") + d, T("d1_e+2.15") + d)
            B.grip(i, (x, 0.235 - 0.202 * q, -0.40 + 0.46 * k - 0.026 * q), 0.55 * (1 - q), tr)
    # you
    for i, b in enumerate(st.boots):
        b.matrix_world = Matrix.Translation((IX + (-0.105, 0.105)[i], IY + (0.0, 0.035)[i], 0.0)) @ Matrix.Rotation((0.10, -0.12)[i], 4, "Z") if T("right-0.15") <= t < T("b4-0.1") else far
    if T("b4-0.1") <= t < T("c1-0.15"):
        up = ease(t, T("so-0.1"), T("kn2")) * (1 - ease(t, T("hand-0.28"), T("hand+0.05")))
        dn = max([math.exp(-((t - T(x)) / 0.075) ** 2) for x in MK])
        tip = Vector((IX + 0.075, IY + 0.150, 0.012 + 0.085 * (1 - dn))) + Vector((0.14, -0.55, 0.14)) * (1 - up)
        d = Vector((-0.14, 0.80, -0.56)).normalized()
        st.hand.matrix_world = H.Arm._frame(tip - d * 0.128, d, Vector((0.2, -1, -0.4)))
    else:
        st.hand.matrix_world = far
    # father
    F = st.father
    if T("a2-0.25") <= t < T("a3-0.2"):
        F.pose("stand", (-3.45, 2.35, 0.045), 172, nod=0.10, turn=0.06 * math.sin(t))
    elif T("a4-0.25") <= t < T("lives+1.6"):
        k = 0.5 + 0.5 * math.sin(t * 1.1)
        F.pose("kneel", (X + 0.22, 1.10, 0.0), 0, nod=0.16 + 0.10 * k, turn=0.10 * math.sin(t * 0.7), hands=[Vector((X - 0.06, 0.78, 0.36)), Vector((X + 0.52, 0.78, 0.36))], palm=Vector((0, 0, -1)))
    elif T("bolted-0.80") <= t < T("bolted+0.85"):
        k = ease(t, T("bolted-0.10"), T("bolted+0.22"))
        F.pose("stand", (X + 0.70, 1.13, 0.0), 180, nod=0.12, hands=[None, Vector((X + 0.62 - 0.165 * k, 1.455, 1.085))], palm=Vector((0, 0, -1)))
    elif t >= T("bolted+0.85"):
        k = ease(t, T("c2_e-0.7"), T("c2_e"))                   # he hears it too
        n = ease(t, T("c3_e"), T("d1"))                   # and looks down
        z = 0.035
        F.pose("kneel", (X - 0.17, -0.70, 0.0), 4, nod=0.10 + z * math.sin(t * 1.3) * (1 - k) + 0.10 * n, turn=-0.75 - 0.75 * k + 0.35 * n, hands=[Vector((X - 0.34, -1.30, 0.74)), Vector((X + 0.14 - 0.20 * n, -1.28 + 0.26 * n, 0.76 - 0.34 * n))], palm=Vector((0, -0.3, -1)))
    else:
        F.pose()
    # every knock goes through the ice and into you
    j = hit(T, t, KN) * 0.7 + 0.25 * hit(T, t, ("hand-0.02",), 6.0) + 0.35 * hit(T, t, LK)
    if j > 0.02:
        st.cam_o.matrix_world = st.cam_o.matrix_world @ Matrix.Rotation(0.013 * j * math.sin(t * 71), 4, "X") @ Matrix.Rotation(0.009 * j * math.sin(t * 57), 4, "Y")


def focus(st, f):
    T, t = st.T, f["t"]
    for a, b, v in (("0", "a2-0.25", 1.55), ("a2-0.25", "a3-0.2", 7.0), ("a3-0.2", "beds-0.25", 1.9), ("beds-0.25", "hole-0.35", 2.6), ("hole-0.35", "a4-0.25", 1.35), ("a4-0.25", "lives+1.6", 2.0), ("lives+1.6", "a5-0.25", 0.85),
                    ("a5-0.25", "b1-0.3", 2.2), ("b1-0.3", "heard-0.4", 14.0), ("heard-0.4", "b2-0.3", 9.0), ("b2-0.3", "clear-0.4", 6.0), ("clear-0.4", "right-0.15", 2.6), ("right-0.15", "b4-0.1", 1.15), ("b4-0.1", "c1-0.15", 0.72),
                    ("c1-0.15", "bolted-0.80", 9.0), ("bolted-0.80", "bolted+0.85", 1.35), ("bolted+0.85", "c3_e", 2.7)):
        if T(a) <= t < T(b):
            return v
    return 2.7 - 1.35 * ease(t, T("c3_e"), T("d1+0.5")) - 0.30 * ease(t, T("d1+0.5"), T("d1_e+1.5"))


def movers(st):
    import bpy
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    me = [o for r in (*st.boots, st.hand) for o in fam(r) if o.type != "EMPTY"]
    hair = ("f_nap", "f_ruffo", "f_hem", "m_cuff", "m_bfur", "q_hairo")
    body = lambda obs: [o for o in obs if not o.name.startswith(hair)]    # noqa: E731
    return {"father": body(st.father.parts()), "below": body(st.below.parts()), "you": body(me), "lid": [o for o in fam(st.room["lid"]) if o.type != "EMPTY"]}, \
        ("f_", "q_", "m_", "snow", "footprint", "stars", "aurora", "bubble", "fracture", "hairline", "deepsea", "clearice", "k_waters", "k_line", "k_lid", "s_hide", "k_blank", "Plane", "Cube")


EP = dict(
    slug="ice", look="aurora", choices=[], spoken={"Qalupalik.": "Kah-loo-pah-lick."}, build=build, animate=animate, focus=focus, movers=movers, black_from="end-0.60",
    camera=[
        # the hook: something passes right under the ice
        (0, *look((IX + 0.10, IY - 1.02, 1.28), (IX + 0.10, IY + 0.16, -0.10), 27)), ("a2-0.25", *look((IX + 0.04, IY - 0.86, 1.14), (IX - 0.06, IY + 0.24, -0.12), 31)),
        ("a2-0.25", *look((-4.5, 9.2, 1.45), (-1.35, 0.6, 1.62), 27, "cut")), ("a3-0.2", *look((-4.3, 8.0, 1.40), (-1.35, 0.6, 1.55), 28)),
        # inside
        ("a3-0.2", *look((X + 0.10, -0.55, 0.98), (X - 0.95, 0.98, 0.62), 30, "cut")), ("beds-0.25", *look((X + 0.02, -0.42, 0.98), (X - 0.95, 0.98, 0.62), 32)),
        ("beds-0.25", *look((X + 0.98, 1.38, 1.56), (X - 0.16, -1.15, 0.34), 18, "cut")), ("hole-0.35", *look((X + 0.92, 1.26, 1.52), (X - 0.16, -1.15, 0.36), 18.5)),
        ("hole-0.35", *look((X + 0.12, -0.72, 1.06), (HX, HYY + 0.02, 0.0), 27, "cut")), ("a4-0.25", *look((X + 0.16, -0.52, 0.98), (HX, HYY + 0.02, -0.05), 30)),
        ("a4-0.25", *look((X + 0.36, -1.08, 0.94), (X + 0.24, 0.95, 0.66), 26, "cut")), ("lives+1.6", *look((X + 0.36, -0.92, 0.92), (X + 0.24, 0.95, 0.70), 29)),
        ("lives+1.6", *look((X + 0.14, -0.16, 0.66), (HX, HYY + 0.04, -0.10), 27, "cut")), ("a5-0.25", *look((X + 0.18, -0.04, 0.55), (HX, HYY + 0.04, -0.12), 31)),
        ("a5-0.25", *look((IX + 0.25, IY - 1.10, 1.75), (IX - 0.08, IY - 0.40, -0.30), 27, "cut")), ("b1-0.3", *look((IX + 0.20, IY - 0.10, 1.95), (IX + 0.08, IY + 0.62, -0.30), 27)),
        # the green sky
        ("b1-0.3", *look((2.6, 13.8, 0.95), (0.2, 0.0, 3.9), 19, "cut")), ("heard-0.4", *look((2.4, 13.4, 0.95), (0.2, 0.0, 4.7), 19)),
        ("heard-0.4", *look((0.10, 4.2, 1.14), (0.5, 24.0, 2.0), 24, "cut")), ("b2-0.3", *look((0.12, 6.8, 1.14), (0.6, 26.0, 1.7), 26)),
        ("b2-0.3", *look((0.15, 17.6, 1.14), (IX, IY, 0.35), 24, "cut")), ("clear-0.4", *look((0.30, 20.2, 1.10), (IX, IY + 0.4, 0.15), 25)),
        ("clear-0.4", *look((IX - 1.5, IY - 2.5, 0.52), (IX + 0.3, IY + 1.2, 0.06), 23, "cut")), ("right-0.15", *look((IX - 0.6, IY - 2.1, 0.62), (IX + 0.2, IY + 1.0, -0.02), 25)),
        ("right-0.15", *look((IX + 0.02, IY - 0.20, 1.14), (IX, IY + 0.20, 0.0), 27, "cut")), ("kn1_e", *look((IX + 0.02, IY - 0.16, 1.02), (IX, IY + 0.22, 0.0), 28)), ("b4-0.1", *look((IX + 0.02, IY - 0.16, 1.00), (IX, IY + 0.22, 0.0), 28)),
        ("b4-0.1", *look((IX - 0.02, IY - 0.34, 0.70), (IX + 0.00, IY + 0.18, 0.0), 27, "cut")), ("hand-0.4", *look((IX - 0.02, IY - 0.28, 0.62), (IX + 0.02, IY + 0.19, 0.0), 28)),
        ("hand+0.5", *look((IX - 0.02, IY - 0.32, 0.70), (IX + 0.01, IY + 0.21, 0.0), 28)), ("c1-0.15", *look((IX - 0.02, IY - 0.10, 0.60), (IX - 0.02, IY + 0.28, -0.05), 34)),
        # run
        ("c1-0.15", *look((0.35, 16.5, 1.12), (0.1, 0.0, 1.35), 23, "cut")), ("bolted-0.80", *look((0.12, 10.4, 1.12), (0.1, 0.0, 1.30), 23)),
        ("bolted-0.80", *look((X + 0.10, -0.30, 1.12), (X + 0.60, 1.60, 1.12), 25, "cut")), ("bolted+0.85", *look((X + 0.10, -0.22, 1.12), (X + 0.60, 1.60, 1.10), 27)),
        # held tight: his hood beside you, the door behind him; then the eyes go down to the floor
        ("bolted+0.85", *look((X + 0.03, -1.40, 1.09), (X + 0.24, 1.0, 1.12), 26, "cut")), ("c2_e-0.4", *look((X + 0.04, -1.37, 1.09), (X + 0.30, 1.0, 1.10), 28)), ("kn3", *look((X + 0.05, -1.36, 1.10), (X + 0.44, 1.2, 1.08), 29)),
        ("c3_e-0.1", *look((X + 0.10, -1.33, 1.10), (X + 0.62, 1.6, 1.02), 31)), ("d1+0.35", *look((X + 0.36, -1.18, 1.06), (X + 0.42, 0.9, 0.30), 29)),
        ("d1_e+0.15", *look((X + 0.39, -1.00, 0.92), (HX, HYY - 0.04, 0.03), 28)), ("d1_e+1.2", *look((X + 0.38, -0.86, 0.78), (HX, HYY - 0.06, 0.05), 28)), ("end", *look((X + 0.35, -0.72, 0.62), (HX - 0.02, HYY - 0.16, 0.10), 32))],
    mix=[
        ("arctic_wind", 0, "a3-0.2", 0.50, dict(fade=0.1)), ("ice_groan", 0.25, "a2", 0.45, dict(loop=False, fadein=0.05)),
        ("stove_fire", "a3-0.2", "a5-0.25", 0.55, dict(fade=0.08)), ("line_plop", "hole-0.1", "a4", 0.55, dict(loop=False, fadein=0.02)), ("line_plop", "lives+2.05", "a5-0.1", 0.85, dict(loop=False, fadein=0.01)),
        ("ice_hum", "a5-0.1", "b1-0.35", 0.62, dict(fade=0.5, fadein=0.5, lp=900)), ("arctic_wind", "a5-0.25", "b1-0.3", 0.30, dict(fade=0.1, start=4.0)),
        ("arctic_wind", "b1-0.3", "right-0.15", 0.52, dict(fade=0.1, start=2.0)), ("ice_hum", "heard-0.35", "right+0.6", 0.70, dict(fade=0.25, fadein=0.8, start=2.0, lp=2600)), ("snow_steps", "heard-0.3", "clear-0.4", 0.50, dict(fade=0.15)),
        ("ice_groan", "clear-0.2", "b3+0.4", 0.55, dict(loop=False, fadein=0.05)), ("arctic_wind", "right-0.15", "c1-0.15", 0.22, dict(fade=0.05, start=7.0)),
        *[("ice_knock", k, k + "+0.95", 1.0, dict(loop=False, fadein=0.003)) for k in KN], *[("mitt_knock", k, k + "+0.7", 0.75, dict(loop=False, fadein=0.003)) for k in MK],
        ("hand_ice", "hand-0.05", "c1-0.2", 1.0, dict(loop=False, fadein=0.003)),
        ("snow_run", "c1-0.15", "bolted-0.80", 0.75, dict(fade=0.05, fadein=0.03)), ("arctic_wind", "c1-0.15", "bolted-0.80", 0.60, dict(fade=0.05)), ("iron_bolt", "bolted-0.10", "bolted+1.2", 0.80, dict(loop=False, fadein=0.005)),
        ("stove_fire", "bolted-0.80", "kn3-0.1", 0.50, dict(fade=0.1, start=3.0)), ("stove_fire", "kn3-0.1", "end-0.6", 0.24, dict(fade=0.1, start=1.0)),
        *[("lid_knock", k, k + "+0.95", 1.0, dict(loop=False, fadein=0.003)) for k in LK], ("lid_lift", "d1_e+0.10", "end-0.55", 0.95, dict(loop=False, fadein=0.02)), ("ice_hum", "d1_e+0.9", "end-0.1", 0.55, dict(fade=0.5, fadein=0.5, start=1.0, lp=2200))],
    sound=dict(drone=[(0, 0.8), ("a2", 0.35), ("a3", 0.15), ("a4", 0.35), ("a5", 0.7), ("b1", 0.35), ("b2", 0.55), ("right", 0.8), ("kn1", 0.25), ("b4", 0.5), ("kn2", 0.15), ("b5", 1.3), ("c1", 0.9), ("bolted", 0.25), ("c2", 0.4), ("kn3", 0.05), ("c3", 0.5), ("d1", 0.8),
                      ("d1_e", 1.0), ("end", 1.6)],
               booms=[("hand-0.02", 0.50), ("c3+0.75", 0.30), ("d1_e+0.82", 0.38)], heart=[("hand+0.3", "bolted-0.8")], sting=[("hand", 0.10)]),
    say=[
        dict(id="a1", text="If something knocks under the ice... never knock back.", pre=0.9, post=0.7, marks={"never": "never"}),
        dict(id="a2", text="My father told me that, the first winter he took me fishing. We had a little cabin, out on the frozen sea.", post=0.35, marks={"cabin": "cabin"}),
        dict(id="a3", text="A stove. Two beds. And a hole in the floor, to fish through.", post=0.6, marks={"beds": "beds", "hole": "hole"}),
        dict(id="a4", text="He said something lives down there. The elders call it Qalupalik.", post=0.45, marks={"lives": "lives"}),
        dict(id="a5", text="It hums, so children will come close. And then it carries them away.", post=0.7, marks={"close": "close"}),
        dict(id="b1", text="That night, the sky turned green. And I heard humming.", post=1.0, marks={"heard": "heard"}),
        dict(id="b2", text="I followed it, out to where the ice was clear as glass.", post=0.7, marks={"clear": "clear"}),
        dict(id="b3", text="And right under my boots... something knocked.", post=0.1, marks={"right": "right"}),
        dict(id="kn1", hold=2.2),
        dict(id="b4", text="I was six years old. So I knocked back.", post=0.1, marks={"so": "so"}),
        dict(id="kn2", hold=1.9),
        dict(id="b5", text="And a hand pressed up against the ice.", post=1.5, marks={"hand": "hand"}),
        dict(id="c1", text="I ran. My father bolted the door, and he held me. He said, the ice is thick here. It can't get through.", post=0.8, marks={"bolted": "bolted", "thick": "thick"}),
        dict(id="c2", text="And then it knocked again.", post=0.1),
        dict(id="kn3", hold=2.0),
        dict(id="c3", text="Not on the door.", post=1.3),
        dict(id="d1", text="We forgot... about the hole in the floor.", post=3.4, marks={"about": "about"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

"""Nightmare Minutes EP06: Count the Straws. Decision video, no gore.
Folklore: the boo hag of the Gullah Lowcountry. Blue paint on doors and windows keeps such things out; a broom by the bed stops her,
because she has to count every straw; she sits on a sleeper's chest, and the sleeper wakes worn out. The bare broom is ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

X = 200.0                                 # the bedroom; the marsh and the cabin stand at the origin
HY = 26.0                                 # the cabin's front wall
WX, WY, SILL = X - 0.85, 2.5, 0.86        # the window
BX, BY = X - 0.10, 0.70                   # where the broom lies: straws to the left, handle to the right
GX, GY = X - 0.40, 1.27                   # where she counts


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def build(st):
    import bpy
    import numpy as np
    from mathutils import Vector
    import hag
    import marsh as M
    import nstage
    import plains as P
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    nt = sc.world.node_tree
    bg = nt.nodes["Background"]
    tc, sx, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sx.inputs[0]), nt.links.new(sx.outputs["Z"], rp.inputs[0]), nt.links.new(rp.outputs[0], bg.inputs["Color"])
    e = rp.color_ramp.elements
    e[0].position, e[1].position = 0.0, 0.55
    e.new(0.14)
    st.sky, st.bg = rp.color_ramp.elements, bg.inputs["Strength"]
    st.glare = M.glare("moondisc")
    st.hag = hag.Hag(sc)
    r = random.Random(12)
    mats = M.land(r, sc)
    M.bottle_tree(-2.3, 8.5, -0.42, random.Random(3), mats["bark"], sc)
    st.cabin = M.house(HY, random.Random(4), sc)
    st.room = M.room(X, random.Random(7), sc, mats)
    st.note = M.note(X + 0.03, -1.02, 0.690, (0.10, 0.0, 0.07))
    sm = M.strawmats()
    st.full = M.broom("broom_full", random.Random(9), sm)
    st.bare = M.broom("broom_bare", random.Random(9), sm, full=False)
    # the row: one straw after another, from the broom across the floor and up over the quilt
    ms = [M.straw_mesh(random.Random(70 + k), sm[k % 3], bow=0.004) for k in range(8)]
    st.row = []
    q = random.Random(11)
    yy = 0.52
    while yy > -1.52:
        if not -0.40 < yy < -0.24:
            on = yy <= -0.40
            z = 0.0055
            if on:
                v = 1 - (-0.29 - yy) / 1.42
                z = float(np.max(st.room["quilt"](np.linspace(0.36, 0.64, 15), np.full(15, v))[2])) + 0.010
            o = bpy.data.objects.new("row_straw", ms[len(st.row) % 8])
            o.location, o.rotation_euler = (X - 0.18 - (0.0 if on else 0.12 * ease(yy, -0.2, 0.5)) + q.uniform(-0.002, 0.002), yy, z), (0, 0, q.uniform(-0.008, 0.008))
            sc.collection.objects.link(o)
            st.row.append(o)
        yy -= 0.043
    g = bpy.data.objects.new("grip", None)
    sc.collection.objects.link(g)
    st.grip = g
    P.fist(g)
    li = bpy.data.lights.new("lowfill", "AREA")                  # what the floor gives back under the bed
    li.size, li.color, li.energy = 0.7, (0.45, 0.66, 0.90), 0
    lo = bpy.data.objects.new("lowfill", li)
    lo.location, lo.rotation_euler = (X + 0.45, -1.15, 0.10), Vector((-0.45, 1.0, 0.12)).to_track_quat("-Z", "Y").to_euler()
    lo.visible_camera = False
    sc.collection.objects.link(lo)
    st.low, st.lowo = li, lo
    st.loose = []
    for k in range(9):
        o = bpy.data.objects.new("loose_straw", ms[k % 8])
        sc.collection.objects.link(o)
        st.loose.append((o, q.uniform(-1, 1), q.uniform(0.3, 1.0), q.uniform(0.7, 1.5), q.uniform(-6, 6)))
    sc.view_settings.exposure = 1.0
    st.cam_o.data.dof.use_dof = True
    st.cam_o.data.dof.aperture_fstop = 3.2
    st.sc = sc
    return sc


NIGHT = ((0.034, 0.066, 0.090), (0.018, 0.040, 0.066), (0.006, 0.014, 0.030))
PRE = ((0.300, 0.150, 0.120), (0.130, 0.095, 0.130), (0.030, 0.045, 0.085))
DAY = ((1.000, 0.560, 0.260), (0.620, 0.470, 0.400), (0.200, 0.300, 0.400))


def light(T, t):
    """0 night, 1 before sunrise, 2 sunrise."""
    if t < T("b4-0.1") or t < T("rw1_e"):
        return 0.0
    if t < T("d2-0.2"):
        return 0.92 * min(1, max(0, (t - T("b4-0.1")) / (T("b5+0.2") - T("b4-0.1"))))
    return 0.92 + 1.08 * ease(t, T("d2-0.2"), T("sun+0.9"))


def counting(st, t, speed=1.0, hold=None):
    """Her hands over the straws: the left one steadies, the right one lifts a straw and lays it down."""
    from mathutils import Vector
    u = (t * 1.05 * speed) % 1.0
    if hold is not None:
        u = hold
    k = math.sin(math.pi * min(1, u * 1.6)) ** 2 if u < 0.625 else 0.0
    a = Vector((BX - 0.30, BY + 0.10, 0.165))
    b = Vector((BX - 0.30 - 0.20 * ease(u, 0.05, 0.6) + 0.20 * ease(u, 0.7, 1.0) + 0.16, BY + 0.045 - 0.10 * ease(u, 0.05, 0.6) + 0.10 * ease(u, 0.7, 1.0), 0.160 + 0.075 * k))
    return [a, b]


def hag_at(st, t):
    from mathutils import Vector
    T = st.T
    down = Vector((0, 0.35, -1))
    if t < T("a4_e+0.45"):
        return None
    if t < T("w1+1.0") or T("rw1_e") <= t < T("b1+0.75"):       # over the sill
        t = min(t, T("c1")) if t < T("rw1_e") and t >= T("c1") else t
        k = ease(t, T("a4_e+0.45"), T("c1+0.3")) if t < T("rw1_e") else 1.0
        j = ease(t, T("a4_e+0.45"), T("a4_e+1.0")) if t < T("rw1_e") else 1.0
        at = (WX + 0.02, WY + 0.55 - 0.66 * k, SILL + 0.05 - 0.30 * (1 - k))
        return dict(body="climb", at=at, head="in", hands=[Vector((WX - 0.33, WY - 0.10 + 0.12 * (1 - j), SILL + 0.035 - 0.06 * (1 - j))), Vector((WX + 0.30, WY - 0.30 + 0.38 * (1 - k), SILL - 0.10 + 0.08 * (1 - k)))],
                    palm=down, nod=0.05 - 0.10 * k, turn=0.12 * math.sin(t * 1.3), eyes=k)
    if T("w1+1.0") <= t < T("rw1"):
        u = min(1.0, max(0.0, (t - T("w1+0.9")) / 2.5))
        x, y = X - 0.52 + 0.40 * u, 1.75 - 1.72 * u
        if t < T("got1_e-0.25"):
            return dict(body="stand", at=(x, y, 0), heading=8, head="down", step=1.77 * u if u < 1 else None)
        k = ease(t, T("got1_e-0.25"), T("got1_e+0.35"))
        return dict(body="under", at=(X - 0.02, -0.10, 0.36 + 0.36 * (1 - k)), head="flip", feet=(X - 0.12, 0.03, 0, 8), eyes=1.6, turn=0.0, tilt=0.10 * math.sin(t * 2) * k)
    if t < T("b3+1.75"):                                        # in front of the broom
        u = min(1.0, max(0.0, (t - T("b1+0.75")) / (T("b2+0.30") - T("b1+0.75"))))
        return dict(body="stand", at=(X - 0.72 + 0.32 * u, 1.95 - 0.94 * u, 0), heading=-4, head="down", step=1.0 * u if u < 1 else None)
    if t < T("d2-0.1") or t < T("gone-0.25"):
        c = dict(body="crouch", at=(GX, GY, 0), heading=0, head="count", palm=down)
        if t < T("b4-0.1"):
            return dict(c, hands=counting(st, t - T("h1") + 0.35, 1.0), turn=0.10 * math.sin(t * 0.9))
        if t < T("b5-0.2"):                                     # the night runs past
            f = int(t * 12)
            r = random.Random(f)
            return dict(c, hands=counting(st, r.random()), turn=r.uniform(-0.22, 0.22), nod=r.uniform(-0.06, 0.08))
        if T("w2+0.95") <= t < T("rw2"):                        # you made her lose count
            k = ease(t, T("got2-0.45"), T("got2+0.25"))
            if t < T("got2-0.45"):
                return dict(c, hands=counting(st, 0, hold=0.30))
            v = ease(t, T("got2_e-0.1"), T("got2_e+0.7"))
            return dict(body="crouch", at=(GX + 0.10 * v, GY - 0.05 * v, 0.16 * v), heading=20 + 34 * k, head="up", eyes=1.5, turn=0.0, tilt=0.16 * k,
                        hands=[Vector((GX + 0.10, GY - 0.52, 0.11)), Vector((GX + 0.46 + 0.10 * v, GY - 0.10 - 0.16 * v, 0.11 + 0.45 * v))], palm=down)
        if t < T("rw2"):
            sl = ease(t, T("b5"), T("slows+0.6"))
            if sl < 1:
                u = t - T("b5")
                return dict(c, hands=counting(st, u * (1 - 0.45 * sl)), turn=0.06 * math.sin(t * 0.6))
            return dict(c, hands=counting(st, 0, hold=0.22), turn=0.05 * math.sin(t * 0.6))
        if t >= T("d1+1.55"):                                   # she is looking at you
            return dict(c, head="up", hands=counting(st, 0, hold=0.22), eyes=1.3, turn=0.05, tilt=0.05 + 0.10 * ease(t, T("d1+1.8"), T("d2")))
        return dict(c, hands=counting(st, 0, hold=0.22))
    if t >= T("d6_e+0.30"):                                     # on your chest
        k = ease(t, T("d6_e+0.45"), T("end-0.8"))
        return dict(body="lean", at=(X, -0.93, 0.66), head="face", eyes=1.5, nod=0.10 * k, tilt=0.10 * k, lean=0.07 * k,
                    hands=[Vector((X - 0.235, -1.50, 0.76)), Vector((X + 0.235, -1.50, 0.76))], palm=down)
    return None


def animate(st, f):
    from mathutils import Matrix, Vector
    T, t, tau = st.T, f["t"], f["tau"]
    out = t < T("a2-0.25")
    L = light(T, t)
    A, B, k = (NIGHT, PRE, L) if L <= 1 else (PRE, DAY, L - 1)
    for e, a, b in zip(sorted(st.sky, key=lambda e: e.position), A, B):
        e.color = tuple(p + (q - p) * k for p, q in zip(a, b)) + (1,)
    st.bg.default_value = 1.0
    # moon, then sun, through the window
    p = min(1.0, max(0.0, (t - T("b4-0.1")) / (T("b5+0.2") - T("b4-0.1")))) if t >= T("b4-0.1") else 0.0
    if out:
        d, c, en = Vector((0.55, 0.80, -0.75)), (0.62, 0.80, 1.0), 2.3
    elif L <= 1:
        d, c, en = Vector((0.40 + 0.75 * p, -1.95, -1.40 + 0.25 * p)), (0.55, 0.76, 1.0), 3.2 * (1 - 0.88 * p)
    else:
        q = L - 1
        d, c, en = Vector((0.62, -2.4, -0.62 - 0.28 * q)), (1.0, 0.62, 0.32), 12.0 * q
    d.normalize()
    st.sun.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = en, c, 0.012
    md = Vector((-0.30, 1.0, 0.30)) if out else Vector((-0.190, 1.0, 0.070))
    warm = max(0.0, L - 1)
    st.glare(Vector(f["pos"]), md if L < 0.6 else Vector((-0.245, 1.0, 0.085)), on=(1.0 if L < 0.3 else warm), warm=warm)
    st.cabin["light"].energy = 26 if out else 0
    # the lamp burns until the window is seen
    r = random.Random(int(t * 24))
    lit = T("a2-0.3") <= t < T("a4_e+0.32")
    gust = ease(t, T("a4-0.2"), T("a4_e+0.3"))
    lv = (1 - 0.75 * gust * r.random()) if lit else 0.0
    st.room["lamp"].energy = 62 * lv
    st.room["flame"].scale = (0.0085 * lv, 0.0085 * lv, 0.024 * lv * (1 - 0.3 * gust * r.random())) if lit else (0, 0, 0)
    st.room["fill"].energy = 0 if out else (34.0 if not lit else 12.0) + 70 * warm + 14.0 * min(1, L)
    st.room["sky"].energy, st.room["sky"].color = 0 if out else 22 + 14 * min(1, L) + 90 * warm, (0.42 + 0.58 * warm + 0.30 * min(1, L) * (1 - warm), 0.68, 1.0 - 0.45 * warm - 0.20 * min(1, L) * (1 - warm))
    st.room["fill"].color = (0.36 + 0.60 * warm, 0.56 + 0.20 * warm, 0.80 - 0.25 * warm)
    w = 0.30 + 0.70 * ease(t, T("a3"), T("a4_e")) * (t < T("b2")) - 0.12 * min(1, L)
    for i, kb in enumerate(st.room["curtains"]):
        kb["a"].value, kb["b"].value = w * (0.5 + 0.5 * math.sin(tau * 1.7 + i)), w * (0.5 + 0.5 * math.sin(tau * 1.1 + 2 + 1.4 * i))
    h = hag_at(st, t)
    st.hag.pose(**h) if h else st.hag.pose()
    # the broom: in your hand, falling, lying, kicked, bare
    away = Matrix.Translation((0, -300, 0))
    rest = Matrix.Translation((BX, BY, 0.030)) @ Matrix.Rotation(math.radians(184), 4, "Z")
    st.bare.matrix_world = rest if t >= T("gone-0.25") else away
    st.grip.matrix_world = away
    lean = Matrix.Translation((X + 0.93, -1.02, 1.10)) @ Matrix.Rotation(math.radians(-90), 4, "Z") @ Matrix.Rotation(math.radians(-81), 4, "Y")
    B_ = lean
    if T("rw1_e") <= t:
        a, b = T("b1+0.55"), T("b1+1.10")
        up = Matrix.Translation((X + 0.42, -0.62, 1.02)) @ Matrix.Rotation(math.radians(150), 4, "Z") @ Matrix.Rotation(math.radians(-20), 4, "Y")
        if t < b:
            B_ = lean.lerp(up, ease(t, a - 0.45, b))
            if t > a - 0.45:
                st.grip.matrix_world = B_ @ Matrix.Translation((-0.52, 0, 0)) @ Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0))).to_4x4()
        elif t < T("broom+1.35"):
            u = min(1.0, (t - b) / 0.42)
            B_ = up.lerp(rest, u)
            B_.translation.z = 1.02 + (0.030 - 1.02) * u * u + (0.05 * abs(math.sin((t - b - 0.42) * 16)) * math.exp(-(t - b - 0.42) * 9) if u >= 1 else 0)
            dz = B_.to_3x3().col[0].z                           # neither end goes through the boards
            B_.translation.z = max(B_.translation.z, 0.030 - min(-1.12 * dz, 0.42 * dz))
            if t < b + 0.10:
                st.grip.matrix_world = up @ Matrix.Translation((-0.52, 0, 0)) @ Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0))).to_4x4()
        else:
            B_ = rest
    if T("foot") <= t < T("rw2"):                               # kicked: it skids and turns
        u = 1 - math.exp(-(t - T("foot")) * 4.2)
        B_ = Matrix.Translation((BX - 0.02 * u, BY + 0.05 * u, 0.030)) @ Matrix.Rotation(math.radians(184 + 24 * u), 4, "Z")
    st.full.matrix_world = away if t >= T("gone-0.25") else B_
    for o, a, b, c, w in st.loose:
        if T("foot") <= t < T("rw2"):
            u = t - T("foot")
            v = min(u, 0.42 * c)
            o.location = (BX - 0.35 + 0.75 * a * v, BY - 0.05 - 0.55 * b * v, max(0.006, 0.05 + 1.9 * c * v - 4.9 * v * v))
            o.rotation_euler = (0, 0.5 * a * max(0, 1 - u / (0.42 * c)), w * v)
        else:
            o.location = (0, -300, 0)
    # the row she lays, a straw at a time
    n = len(st.row)
    if t < T("b3+1.75") or T("w1") <= t < T("rw1_e"):
        m = 0
    elif t < T("b4-0.1"):
        m = max(0, int((t - T("h1") + 0.4) * 1.05) + 1)
    elif t < T("gone-0.25"):
        m = 3 + int((14 - 3) * min(1, (t - T("b4-0.1")) / (T("slows") - T("b4-0.1"))))
    else:
        m = n if t >= T("d4-0.3") else sum(o.location.y > -0.3 for o in st.row)      # you have not looked at the bed yet
    for i, o in enumerate(st.row):
        o.hide_render = o.hide_viewport = i >= m
    blast = math.exp(-((t - T("gone-0.22")) / 0.16) ** 2)
    st.sc.view_settings.exposure = (1.0 if out else 1.05 if lit else 1.40) + 2.6 * blast - 0.55 * warm
    st.note.location.y = -300 if t >= T("b1+0.4") or T("w1+0.7") <= t < T("rw1") else -1.02
    end = t >= T("d6_e+0.30")                                   # the same small light finds her face at the end
    st.low.energy = 1.5 if T("w1+0.7") <= t < T("rw1") else 1.1 if end else 0.0
    p0, p1 = (Vector((X + 0.22, -2.0, 0.92)), Vector((X, -1.30, 1.36))) if end else (Vector((X + 0.45, -1.15, 0.10)), Vector((X, 0.0, 0.23)))
    st.lowo.matrix_world = Matrix.Translation(p0) @ (p1 - p0).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def focus(st, f):
    T, t = st.T, f["t"]
    if t < T("door-0.1"):
        return 14.0
    if t < T("a2-0.25"):
        return 2.6
    if t < T("a3+0.2"):
        return 0.80
    if t < T("w1+0.75"):
        return 0.8 + 3.4 * ease(t, T("a3+0.2"), T("a3+0.9"))
    if t < T("rw1"):
        return 2.4 - 1.25 * ease(t, T("got1_e-0.3"), T("got1_e+0.2"))
    if t < T("b1+0.2"):
        return 4.2
    if t < T("b2-0.3"):
        return 1.8
    if t < T("b3-0.2"):
        return 2.7
    if t < T("b3+1.75"):
        return 0.85
    if t < T("h1-0.2"):
        return 0.62
    if t < T("b4-0.1"):
        return 1.35
    if t < T("foot-0.2"):
        return 3.1
    if t < T("got2-0.5"):
        return 1.1
    if t < T("rw2"):
        return 1.35 - 0.35 * ease(t, T("got2"), T("got2_e+0.6"))
    if t < T("d4-0.3"):
        return 3.1
    if t < T("every-0.15"):
        return 0.80
    if t < T("d5-0.35"):
        return 0.72
    return 1.0 if t < T("d6_e+0.15") else 0.62


def movers(st):
    import bpy
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    return {"hag": [o for o in st.hag.parts() if "hair" not in o.name], "broom": [o for o in fam(st.full) if o.type != "EMPTY"]}, \
        ("g_", "b_", "row_straw", "loose_straw", "marshgrass", "moss", "oakleaf", "mudbank", "water", "i_curt", "n_", "fist", "sleeve", "moondisc", "Plane", "Cube", "i_flameo", "smoss")


EP = dict(
    slug="boohag", look="haint", build=build, animate=animate, focus=focus, movers=movers, black_from="end-0.75",
    black=[("got1_e+1.25", "rw1"), ("got2_e+0.75", "rw2"), ("d6_e+0.16", "d6_e+0.42")], mute=[("got1_e+1.3", "rw1"), ("got2_e+0.8", "rw2")],
    camera=[
        (0, *look((0.02, 1.6, 1.62), (0.0, HY, 2.15), 25)), ("door-0.1", *look((0.0, 6.6, 1.62), (0.0, HY, 2.15), 26)),
        ("door-0.1", *look((0.30, HY - 2.75, 2.10), (0.02, HY, 1.78), 30, "cut")), ("window-0.1", *look((0.24, HY - 2.35, 2.12), (0.02, HY, 1.82), 31)),
        ("window-0.1", *look((-1.05, HY - 2.10, 2.12), (-1.62, HY, 2.06), 32, "cut")), ("a2-0.25", *look((-1.15, HY - 1.80, 2.12), (-1.62, HY, 2.06), 33)),
        # the note, then the window
        ("a2-0.25", *look((X + 0.05, -1.66, 1.16), (X + 0.03, -1.02, 0.70), 30, "cut")), ("never", *look((X + 0.05, -1.55, 1.12), (X + 0.03, -1.03, 0.70), 37)), ("a3+0.1", *look((X + 0.05, -1.55, 1.12), (X + 0.03, -1.03, 0.70), 38)),
        ("a3+0.95", *look((X + 0.05, -1.72, 1.16), (WX + 0.06, WY, 1.42), 30)), ("q1-0.4", *look((X + 0.04, -1.62, 1.15), (WX + 0.04, WY, 1.40), 34)), ("c1", *look((X - 0.04, -1.00, 1.24), (WX + 0.05, WY - 0.2, 1.22), 50)),
        # wrong: under the bed
        ("w1+0.25", *look((X + 0.30, -1.30, 1.06), (X + 0.10, 2.5, 0.60), 32)), ("w1+0.70", *look((X + 0.92, -1.40, 0.50), (X + 0.5, 1.5, 0.05), 26)),
        ("w1+0.70", *look((X + 0.12, -1.30, 0.17), (X - 0.12, 1.2, 0.16), 21, "cut")), ("hold", *look((X + 0.04, -1.24, 0.135), (X - 0.14, 1.2, 0.20), 21)), ("got1_e-0.3", *look((X + 0.03, -1.22, 0.132), (X - 0.10, 0.6, 0.19), 22)),
        ("got1_e+0.3", *look((X + 0.03, -1.22, 0.135), (X - 0.02, -0.10, 0.225), 25)), ("rw1", *look((X + 0.02, -1.12, 0.140), (X - 0.02, -0.10, 0.235), 29)),
        # right: the broom
        ("rw1_e+1.5", "@c1"), ("b1+0.45", *look((X + 0.10, -1.60, 1.16), (X + 0.80, -0.85, 0.85), 27)), ("b1+1.15", *look((X + 0.08, -1.56, 1.18), (X + 0.20, 0.55, 0.45), 26)),
        ("broom+1.35", *look((X + 0.06, -1.52, 1.18), (X + 0.10, 0.70, 0.12), 26)), ("b2+0.10", *look((X + 0.05, -1.56, 1.14), (X - 0.36, 1.05, 0.82), 27)), ("b3-0.2", *look((X + 0.04, -1.54, 1.12), (X - 0.40, 1.02, 0.86), 31)),
        ("b3-0.2", *look((X + 0.10, -0.12, 0.17), (X - 0.36, 0.85, 0.12), 30, "cut")), ("b3+1.75", *look((X + 0.06, -0.06, 0.15), (X - 0.36, 0.85, 0.14), 32)),
        ("b3+1.75", *look((X - 0.86, 0.32, 0.36), (X - 0.36, 0.75, 0.10), 32, "cut")), ("h1-0.2", *look((X - 0.82, 0.36, 0.33), (X - 0.36, 0.75, 0.09), 35)),
        ("h1-0.2", *look((X - 0.02, -0.16, 0.50), (GX + 0.02, 0.98, 0.52), 31, "cut")), ("b4-0.1", *look((X - 0.06, -0.06, 0.48), (GX + 0.02, 0.98, 0.52), 34)),
        ("b4-0.1", *look((X + 0.04, -1.60, 1.42), (X - 0.36, 1.10, 0.62), 25, "cut")), ("b5", *look((X + 0.04, -1.58, 1.41), (X - 0.36, 1.10, 0.62), 27)), ("b5_e", *look((X + 0.04, -1.54, 1.40), (X - 0.34, 1.10, 0.60), 32)),
        ("c2", *look((X + 0.05, -1.60, 1.41), (X + 0.34, 1.70, 0.78), 24)),
        # wrong: run
        ("w2+0.35", *look((X + 0.55, -1.40, 1.40), (X + 1.0, 2.2, 1.05), 25)), ("w2+0.75", *look((X + 0.98, -0.80, 1.46), (X + 1.12, 2.4, 1.10), 24)), ("foot", *look((X + 0.92, 0.10, 1.46), (X + 0.80, 1.2, 0.30), 24)),
        ("foot+0.45", *look((X + 0.80, 0.16, 1.28), (X + 0.35, 0.72, 0.03), 25)), ("got2-0.45", *look((X + 0.72, 0.10, 1.16), (X + 0.10, 0.75, 0.05), 26)), ("got2+0.25", *look((X + 0.66, 0.12, 1.05), (GX + 0.06, GY - 0.12, 0.86), 30)),
        ("got2_e", *look((X + 0.60, 0.20, 1.00), (GX + 0.08, GY - 0.14, 0.89), 40)), ("rw2", *look((X + 0.58, 0.22, 1.02), (GX + 0.16, GY - 0.18, 1.02), 40)),
        # right: lie still
        ("rw2_e+1.5", "@c2"), ("d1+0.9", *look((X + 0.03, -2.02, 0.98), (X - 0.30, 1.20, 0.74), 25)), ("d1+1.55", *look((X + 0.03, -2.02, 0.97), (X - 0.32, 1.20, 0.74), 25)),
        ("d1+1.55", *look((X + 0.02, -1.98, 0.98), (GX, GY - 0.2, 0.80), 58, "cut")), ("d2-0.15", *look((X + 0.02, -1.97, 0.98), (GX, GY - 0.2, 0.84), 64)),
        ("d2-0.15", *look((X + 0.03, -2.02, 0.97), (X - 0.24, 1.40, 0.90), 24, "cut")), ("d3-0.1", *look((X + 0.03, -2.00, 0.98), (X - 0.24, 1.40, 0.95), 25)), ("d3+0.8", *look((X + 0.04, -1.70, 1.20), (X - 0.10, 1.80, 1.02), 25)), ("d4-0.3", *look((X + 0.04, -1.66, 1.22), (X - 0.04, 1.80, 1.00), 25)),
        ("d4-0.3", *look((X + 0.42, 0.10, 0.52), (X - 0.02, 0.70, 0.03), 30, "cut")), ("every-0.15", *look((X + 0.30, 0.12, 0.47), (X - 0.12, 0.70, 0.03), 33)),
        ("every-0.15", *look((X - 0.72, 0.78, 0.42), (X - 0.10, 0.40, 0.0), 30, "cut")), ("row-0.6", *look((X - 0.62, 0.44, 0.46), (X - 0.02, -0.06, 0.02), 28)), ("d5-0.35", *look((X - 0.52, 0.34, 0.66), (X - 0.0, -0.50, 0.46), 27)),
        # and on you
        ("d5-0.35", *look((X + 0.0, -2.02, 1.06), (X + 0.0, -0.85, 0.62), 26, "cut")), ("d5_e+0.3", *look((X + 0.0, -2.01, 1.05), (X + 0.0, -0.90, 0.64), 28)),
        ("d6+0.45", *look((X + 0.0, -2.00, 1.085), (X + 0.01, -0.85, 0.74), 28)), ("d6+0.75", *look((X + 0.0, -2.01, 1.045), (X + 0.0, -0.88, 0.64), 28)), ("d6+1.15", *look((X + 0.02, -2.00, 1.08), (X - 0.03, -0.80, 0.78), 28)),
        ("d6_e+0.12", *look((X + 0.0, -2.01, 1.04), (X + 0.0, -0.88, 0.66), 28)),
        ("d6_e+0.30", *look((X + 0.0, -2.02, 1.00), (X + 0.0, -1.28, 1.36), 25, "cut")), ("end", *look((X + 0.0, -2.01, 1.01), (X + 0.0, -1.30, 1.37), 31))],
    mix=[
        ("marsh_night", 0, "a2-0.25", 0.55, dict(fade=0.1)), ("walkway_steps", 0.05, "door-0.1", 0.45, dict(fade=0.05, fadein=0.05)), ("marsh_night", "a2-0.25", "a3", 0.16, dict(fade=0.6, lp=900)), ("marsh_night", "a3+0.2", "b4", 0.34, dict(fade=0.5, fadein=0.6, start=5.0)),
        ("curtain_wind", "a3+0.2", "b2", 0.55, dict(fade=0.5, fadein=0.4)), ("lamp_out", "a4_e-0.25", "q1+0.3", 0.55, dict(loop=False, fadein=0.05)), ("sill_climb", "a4_e+0.35", "c1", 0.85, dict(loop=False, fadein=0.05)),
        ("bed_slide", "w1+0.10", "w1+1.8", 0.70, dict(loop=False, fadein=0.02)), ("bare_steps", "w1+0.95", "got1", 0.85, dict(loop=False, fadein=0.05)), ("bed_creak", "got1_e-0.45", "got1_e+1.3", 0.55, dict(loop=False, fadein=0.05)),
        ("sill_climb", "rw1_e+1.5", "b1+1.2", 0.55, dict(fade=0.2, start=1.0)), ("broom_drop", "b1+1.45", "b2+0.6", 0.95, dict(loop=False, fadein=0.005)), ("bare_steps", "b1+0.9", "b2+0.25", 0.55, dict(fade=0.08, start=0.5)),
        ("straw_pick", "b3+1.75", "b4", 0.80, dict(fade=0.2)), ("straw_pick", "b4", "b5", 0.45, dict(fade=0.1, start=2.0)), ("straw_pick", "b5", "slows+0.7", 0.65, dict(fade=0.4)), ("marsh_night", "b5", "d2", 0.12, dict(fade=0.8, lp=1500, start=8.0)),
        ("bed_slide", "w2+0.05", "w2+0.8", 0.45, dict(loop=False, fadein=0.02)), ("child_run", "w2+0.30", "foot", 0.35, dict(loop=False, fadein=0.03)), ("broom_kick", "foot-0.03", "foot+1.4", 0.95, dict(loop=False, fadein=0.005)),
        ("straw_pick", "got2_e", "got2_e+0.7", 0.9, dict(fade=0.05)),
        ("marsh_dawn", "sun-0.5", "d6_e+0.16", 0.60, dict(fade=0.04, fadein=1.2)), ("bed_creak", "d6+0.3", "end-0.6", 0.60, dict(loop=False, fadein=0.05)), ("bed_creak", "d6_e+0.2", "end-0.6", 0.85, dict(loop=False, fadein=0.03, start=0.6))],
    sound=dict(drone=[(0, 0.45), ("a2", 0.30), ("a3", 0.5), ("a4", 0.85), ("q1", 1.0), ("c1_e", 1.0), ("got1", 0.35), ("got1_e", 1.1), ("rw1_e+1.5", 0.7), ("b2", 0.45), ("b3", 0.55), ("h1", 0.75), ("b4", 0.8), ("b5", 0.5), ("c2_e", 0.9), ("foot", 1.0), ("got2", 1.2),
                      ("rw2_e+1.5", 0.55), ("d1+1.5", 0.95), ("d2", 0.5), ("sun", 0.05), ("d4", 0.15), ("row", 0.5), ("d5", 0.7), ("d6", 0.9), ("d6_e+0.4", 1.5), ("end", 1.5)],
               booms=[("a4+0.05", 0.40), ("got1_e-0.05", 0.60), ("b2+0.25", 0.30), ("foot+0.02", 0.45), ("got2+0.05", 0.35), ("got2_e+0.15", 0.55), ("d1+1.55", 0.40), ("bare", 0.25), ("d6_e+0.40", 0.65)],
               heart=[("w1+0.8", "got1_e+1.2"), ("d1", "sun"), ("d6", "end-0.8")], sting=[("got1_e-0.05", 0.12), ("d6_e+0.42", 0.20)]),
    choices=[dict(id="c1", title="SHE'S COMING IN!", a="HIDE UNDER THE BED", b="GRAB THE BROOM", wrong="a", rewind="rw1", again="rw1_e+1.5"),
             dict(id="c2", title="WHAT DO YOU DO?", a="RUN FOR THE DOOR", b="LIE STILL", wrong="a", rewind="rw2", again="rw2_e+1.5")],
    say=[
        dict(id="a1", text="You rent an old house, deep in the marsh. Every door is painted blue. Every window, too.", pre=0.4, post=0.5, marks={"door": "door", "window": "window"}),
        dict(id="a2", text="There's a note on your bed. It says, the blue keeps her out. Never leave a window open.", post=0.6, marks={"note": "note", "says": "says", "never": "never"}),
        dict(id="a3", text="You look up.", post=0.5),
        dict(id="a4", text="The window is open.", post=1.0),
        dict(id="q1", text="And something is climbing through it.", post=0.35),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You slide under the bed. You hold your breath.", pre=0.2, post=0.7, marks={"hold": "hold"}),
        dict(id="got1", text="She always looks there first.", post=1.9),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="You drop the broom across the floor.", pre=1.7, post=0.4, marks={"broom": "broom"}),
        dict(id="b2", text="And she stops.", post=0.6),
        dict(id="b3", text="A boo hag can't step over a broom. Not until she has counted every straw.", post=0.4, marks={"counted": "counted"}),
        dict(id="h1", voice="hag", text="One... two... three...", post=0.6),
        dict(id="b4", text="She counts all night long.", post=0.7),
        dict(id="b5", text="And right before sunrise... she slows down.", post=0.5, marks={"slows": "slows"}),
        dict(id="q2", text="The door is right there.", post=0.35),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You run. And your foot hits the broom.", pre=0.2, post=0.6, marks={"foot": "foot"}),
        dict(id="got2", voice="hag", text="You made me lose count.", post=1.5),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="You lie still. You don't even blink.", pre=1.7, post=0.6),
        dict(id="d2", text="And then... the sun comes up. And she's gone.", post=0.7, marks={"sun": "sun", "gone": "gone"}),
        dict(id="d3", text="You made it.", post=0.9),
        dict(id="d4", text="But the broom on the floor is bare. And every straw is lying next to it. In one neat row.", post=0.7, marks={"bare": "bare", "every": "every", "row": "row"}),
        dict(id="d5", text="She finished counting.", post=1.0),
        dict(id="d6", text="So why can't you move?", post=2.8),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

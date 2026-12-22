"""Nightmare Minutes EP09: Tailypo. Told story, no blood, nobody is hurt on screen.
Folklore of the Appalachians: the hermit, the thing with yellow eyes that comes in between the logs, its tail left behind, the dogs that
do not come back, the voice that wants its tailypo, the foot of the bed. What became of the tail is ours, and only hinted at."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

X = 500.0                                 # the room is built far away from the outside
XF = 900.0                                # and old Amos by his fire further still
GX, GZ, Y1 = X - 1.55, 0.676, 2.6         # the gap between the logs
SX, SY = X + 0.62, 0.95                   # where the hatchet lands
BY1, FB = -0.30, 0.90                     # the foot of the bed


def build(st):
    import bpy
    from mathutils import Vector
    import detail as D
    import hollow as H
    import nstage
    import wolf as WF
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_end = 2000
    nt = sc.world.node_tree
    bg = nt.nodes["Background"]
    tc, sx, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sx.inputs[0]), nt.links.new(sx.outputs["Z"], rp.inputs[0]), nt.links.new(rp.outputs[0], bg.inputs["Color"])
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.090, 0.125, 0.190, 1)
    e[1].position, e[1].color = 1.0, (0.010, 0.016, 0.034, 1)
    rp.color_ramp.elements.new(0.22).color = (0.040, 0.062, 0.110, 1)
    st.bg = bg.inputs["Strength"]
    M = H.mats()
    st.room = H.room(X, random.Random(7), sc, M)
    H.ground(random.Random(4))
    st.out = H.cabin(random.Random(6), sc, M)
    H.woods(random.Random(12), bpy.data.materials.get("bark") or sf.bark())
    st.tracks = H.tracks(random.Random(8))
    st.snow = H.Snowfall(random.Random(3))
    st.amos = H.amos(XF, 0.0, 0.0, random.Random(9))
    st.head_y = st.amos["head"].rotation_euler.copy()
    fm = H.furmats()
    st.thing = H.Thing(sc, fm)
    st.tail = st.thing.tail
    st.axe, st.grip = H.hatchet(M)
    st.grip_l = st.grip.location.copy()
    coat = (((0.085, 0.046, 0.024), (0.19, 0.112, 0.058), (0.34, 0.24, 0.14)), ((0.030, 0.026, 0.024), (0.080, 0.062, 0.048), (0.22, 0.16, 0.10)), ((0.120, 0.080, 0.045), (0.27, 0.185, 0.105), (0.46, 0.36, 0.23)))
    st.dogs = [WF.Wolf(sc, fur=20000, seed=3 + k, coat=coat[k], hair=0.30) for k in range(3)]
    st.parked = [False] * 3
    for nm, k in (("peatflame", 1.5), ("ember", 1.0)):          # they glow; their own firelight must not bleach them
        q = bpy.data.materials[nm].node_tree.nodes["Principled BSDF"].inputs
        q["Emission Strength"].default_value, q["Base Color"].default_value = k, (0, 0, 0, 1)
    li = bpy.data.lights.new("fillr", "AREA")
    li.size, li.energy = 0.9, 0
    st.fill = bpy.data.objects.new("fillr", li)
    st.fill.visible_camera = st.fill.visible_glossy = False
    sc.collection.objects.link(st.fill)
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


# (from, until, where)
PLACES = (("0", "a2-0.30", "room"), ("a2-0.30", "fire-0.20", "out"), ("fire-0.20", "a3-0.25", "hearth"), ("a3-0.25", "b1-0.30", "room"), ("b1-0.30", "b3-0.50", "out"),
          ("b3-0.50", "c1-0.40", "room"), ("c1-0.40", "still-0.30", "hearth"), ("still-0.30", "c2-0.25", "out"), ("c2-0.25", "h1", "hearth"), ("h1", "end+9", "room"))
HIT = "swung+0.42"                        # the hatchet lands


def place(T, t):
    return next(w for a, b, w in PLACES if T(a) <= t < T(b))


def blink(T, t, ks, d=0.11):
    """Eyelids: 1 open, 0 shut, a quick blink at each of the times."""
    return min([1.0] + [abs(t - T(k)) / d for k in ks])


def animate(st, f):
    from mathutils import Matrix, Vector
    import hollow as H
    T, t = st.T, f["t"]
    tr, rot = Matrix.Translation, Matrix.Rotation
    w = place(T, t)
    flick = 1 + 0.10 * math.sin(t * 9.1) * math.sin(t * 5.3 + 1) + 0.06 * math.sin(t * 17.0 + 2)
    on = lambda a, b: T(a) <= t < T(b)    # noqa: E731
    R, A, B = st.room, st.amos, st.thing
    # ---- light
    out = w == "out"
    st.bg.default_value = 0.55 if out else 0.0
    st.sun.rotation_euler = Vector((0.55, -0.45, -1.0) if not on("b1-0.30", "b3-0.50") else (0.55, -0.30, -1.0)).to_track_quat("-Z", "Y").to_euler()
    st.sun.data.energy, st.sun.data.angle, st.sun.data.color = 1.05 if out else 0.0, 0.05, (0.52, 0.68, 1.0)
    st.out["win"].data.energy, st.out["door"].data.energy = (30 * flick, 0) if out else (0, 0)
    if on("b1-0.30", "b3-0.50"):                                # the door stands open behind us
        st.out["door"].data.energy = 34 * flick
    low = 0.40 if on("b3-0.50", "c1-0.40") else 1.0             # the fire has burned down by the third night
    in_room = w == "room"
    gap = on("0", "a2-0.30") or t >= T("h1")
    dim = 0.40 if gap else 0.26 if on("a4-0.30", "black-0.30") else 1.0      # the thing itself: mostly eyes
    R["fire"].data.energy = (190 * low * flick * dim) if in_room else 0
    R["glow"].data.energy = (42 * low * flick * dim) if in_room else 0
    R["moon"].data.energy = 26 if in_room else 0
    R["slit"].inputs["Emission Strength"].default_value = 0.32 if in_room else 0
    A["fire"].data.energy, A["room"].data.energy, A["cool"].data.energy = (50 * flick, 70 * flick, 30) if w == "hearth" else (0, 0, 0)
    st.fill.data.energy = 0
    if on("b3-0.50", "c1-0.40"):                                # a breath of ember light on whatever stands at the foot of the bed
        st.fill.data.energy, st.fill.data.color = 26 * flick, (1.0, 0.50, 0.20)
        st.fill.matrix_world = tr((X - 1.05, -1.35, 1.55)) @ Vector((0.95, 1.2, -0.45)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    elif on("that-0.20", "black-0.30"):
        st.fill.data.energy, st.fill.data.color = (14 if t < T("a4-0.30") else 2.2) * flick, (1.0, 0.50, 0.20)
        st.fill.matrix_world = tr((X - 0.55, 1.10, 1.25)) @ Vector((-1.0, 1.2, -0.5)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    elif on("black-0.30", "a5-0.40"):                           # what the fire throws over the boards
        st.fill.data.energy, st.fill.data.color = 24 * flick, (1.0, 0.56, 0.25)
        st.fill.matrix_world = tr((SX - 0.75, SY - 0.85, 1.15)) @ Vector((0.85, 0.80, -1.10)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = {"out": 0.55, "room": 0.75, "hearth": 0.65}[w]
    # ---- the fire
    if w == "hearth":
        for e, ph in A["flames"]:
            q = 1 + 0.22 * math.sin(t * 8.3 + ph) + 0.12 * math.sin(t * 19 + 2 * ph)
            e.scale = (1.0, 1.0, q)
            e.rotation_euler = (0, 0.10 * math.sin(t * 6 + ph), 0)
        for o, ph, r in A["bubbles"]:
            u = (t * 0.75 + ph) % 1.0
            k = r * math.sin(math.pi * u) ** 0.7
            o.scale = (k, k, 0.62 * k)
        look_pot = ease(t, T("looked-0.25"), T("looked+0.9")) if t >= T("c1-0.4") else 0.0
        hears = ease(t, T("why"), T("why+0.8")) * (1 - look_pot) if t >= T("c1-0.4") else 0.0
        A["head"].rotation_euler = (st.head_y.x + 0.05 * math.sin(t * 0.9) + 0.20 * look_pot, st.head_y.y, st.head_y.z + 0.05 * math.sin(t * 0.6) - 0.42 * hears + 0.10 * look_pot)
    # ---- the snow
    st.snow.set(t, out)
    st.tracks.matrix_world = tr((0, 0, 0)) if on("b2-0.40", "b3-0.50") or on("only-0.30", "b2-0.40") else H.FAR
    # ---- the hounds
    D = [None] * 3
    if on("fire-0.20", "a3-0.25"):
        D = [(XF + 0.80, -1.02, 0.0, 205, 0, "stand", dict(lie=1.0, look=(0, 0))), (XF - 1.02, -1.10, 0.0, 150, 0, "stand", dict(lie=1.0, look=(6, 0))), (XF + 0.02, -2.42, 0.0, 98, 0, "stand", dict(lie=1.0, look=(-4 + 6 * ease(t, T("dogs-0.1"), T("dogs+0.6")), 10 * ease(t, T("dogs-0.1"), T("dogs+0.6")))))]
    elif on("b1-0.30", "only-0.30") or on("so-0.30", "nothing-0.30"):
        first = t < T("only-0.30")
        t0 = T("b1-0.30") if first else T("so-0.30")
        for k in range(3 if first else 2):
            d = 0.95 + (3.5 - 0.2 * k) * (t - t0) + (1.0, 0.0, 0.5)[k]
            y = 0.95 + d
            x = (-0.42, 0.50, 0.05)[k] + 0.25 * math.sin(y * 0.35)
            D[k] = (x, y, float(H.snowz(x, y)[0]) + 0.0, 180 - math.degrees(math.atan(0.0875 * math.cos(y * 0.35))), d, "run", dict(look=(0, 0)))
    elif on("only-0.30", "b2-0.40"):
        for k in range(2):
            d = 0.85 * (t - T("only-0.30"))
            y = (6.2, 7.3)[k] - d
            x = (-0.42, 0.42)[k] + 0.25 * math.sin(y * 0.35)
            D[k] = (x, y, float(H.snowz(x, y)[0]), math.degrees(math.atan(0.0875 * math.cos(y * 0.35))) * -1, d, "walk", dict(low=0.75, look=((14, -10)[k] * math.sin(t * 1.1 + k), -6)))
    for k, q in enumerate(D):
        if q:
            x, y, z, h, dist, gait, kw = q
            st.dogs[k].pose(x, y, h, dist=dist, gait=gait, z=z, t=t + 1.7 * k, eyes=0.0, **kw)
            st.parked[k] = False
        elif not st.parked[k]:
            st.dogs[k].pose(0, -400 - 3 * k, 0, gait="stand", t=0.0, eyes=0.0)
            st.parked[k] = True
    # ---- the thing that wants its tail
    B.pose(), B.paw(0), B.paw(1)
    st.tail.pose()
    atgap = lambda dy=0.0, dz=0.0, turn=0.0: tr((GX + 0.0, Y1 + 0.385 + dy, GZ - 0.016 + dz)) @ rot(turn, 4, "Z")    # noqa: E731
    if t < T("a2-0.30"):
        B.pose(atgap(), blink(T, t, ("a1+0.35", "tail+0.55")), (3 * math.sin(t * 1.3), 0), 1.25)
    elif t >= T("h1"):
        op = ease(t, T("h1+1.35"), T("h1+1.55"))
        B.pose(atgap(dy=0.0), op, (3 * math.sin((t - T("end")) * 1.3), 0), 1.25)
    elif on("that-0.20", "a4-0.30"):                            # it reaches in, then looks in
        for i, d in ((1, 0.0), (0, 0.55)):
            k = ease(t, T("crawled-0.55") + d, T("crawled+0.10") + d)
            g = ease(t, T("crawled+0.05") + d, T("crawled+0.30") + d)
            B.paw(i, tr((GX + (-0.135, 0.135)[i], Y1 + 0.33 - 0.335 * k, GZ + 0.020 - 0.010 * g)) @ rot(math.radians(20 + 38 * g), 4, "X"))
        k = ease(t, T("crawled+0.7"), T("logs+0.3"))
        B.pose(atgap(dy=0.30 * (1 - k)), k * blink(T, t, ("logs+0.85",)), (0, 0), 0.4 + 0.8 * k)
    elif on("a4-0.30", "black-0.30"):                           # inside now, low by the wall
        k = ease(t, T("a4-0.30"), T("eyes+0.2"))
        hx, hy, hz = GX + 0.05, Y1 - 0.62 - 0.10 * k, 0.50 + 0.05 * k
        B.pose(tr((hx, hy, hz)) @ rot(math.radians(16), 4, "Z") @ rot(math.radians(4 * math.sin(t * 1.2)), 4, "Y"), blink(T, t, ("eyes+0.75",)), (0, 0), 1.0)
        s = math.sin(t * 2.1)
        st.tail.pose([Vector((hx + 0.05, hy + 0.36, 0.22)), Vector((hx + 0.24, hy + 0.40, 0.18)), Vector((hx + 0.40 + 0.02 * s, hy + 0.40, 0.34)), Vector((hx + 0.40 + 0.07 * s, hy + 0.38, 0.58)), Vector((hx + 0.52 + 0.14 * s, hy + 0.36, 0.74))])
    elif on("black-0.30", HIT):                                 # the tail slides away over the boards
        u = (t - T("black-0.30")) / (T(HIT) - T("black-0.30"))
        go = 0.95 * (1 - u) ** 1.0
        P = []
        for j in range(8):
            q = j / 7
            P.append(Vector((SX - 0.62 + 0.98 * q + go * 0.72, SY + 0.34 - 0.52 * q - go * 0.36 + 0.070 * math.sin(6.5 * q + t * 3.4) * (0.3 + q), 0.055 + 0.13 * (1 - q) ** 3)))
        st.tail.pose(P)
    elif on(HIT, "a5-0.40"):                                    # it lies where it fell
        k = ease(t, T(HIT), T(HIT) + 0.14)
        tw = math.exp(-max(0, t - T("stayed+0.10")) * 2.6) * (t >= T("stayed+0.10")) * math.sin((t - T("stayed+0.10")) * 21) + 0.5 * math.exp(-(t - T(HIT)) * 4.0) * math.sin((t - T(HIT)) * 26)
        P = []
        for j in range(8):
            q = j / 7
            a = Vector((SX - 0.62 + 0.98 * q, SY + 0.34 - 0.52 * q + 0.070 * math.sin(6.5 * q + T(HIT) * 3.4) * (0.3 + q), 0.055 + 0.13 * (1 - q) ** 3))
            b = Vector((SX + 0.045 + 0.62 * q, SY - 0.02 - 0.16 * q - 0.16 * math.sin(3.6 * q) + 0.05 * tw * q * q, 0.050 + 0.055 * abs(tw) * q ** 3))
            P.append(a.lerp(b, k))
        st.tail.pose(P)
    elif on("scratching+0.0", "v1-0.50"):
        pass
    elif on("v1+2.75", "b1-0.30"):
        k = ease(t, T("v1+2.95"), T("v1+3.25"))
        B.pose(atgap(), k * blink(T, t, ("v1+5.3",)), (4 * math.sin(t * 0.9), 0), 1.25)
    elif on("b2-0.40", "so-0.30"):                              # between the trees, nearer than before
        x, y = -0.32, 8.4
        B.pose(tr((x, y, float(H.snowz(x, y)[0]) + 0.50)) @ rot(math.radians(3 * math.sin(t * 1.4)), 4, "Y"), blink(T, t, ("b2+0.95",)), (0, 0), 3.0)
    elif on("foot-0.30", "c1-0.40"):                            # up over the foot of the bed
        t0 = T("foot-0.10")
        for i, d in ((1, 0.0), (0, 0.50)):
            k, over = ease(t, t0 + d - 0.12, t0 + d + 0.18), ease(t, t0 + d + 0.12, t0 + d + 0.32)      # up behind the board, then over it
            g = 0.012 * math.sin(t * 2.3 + i) * (t > t0 + 1.4)
            B.paw(i, tr((X + (-0.235, 0.235)[i], BY1 + 0.17 * (1 - over) - 0.004, FB + 0.022 + 0.055 * k * (1 - over) - 0.34 * (1 - k))) @ rot(math.radians(6), 4, "X") @ rot(g, 4, "Z"))
        k = ease(t, T("v2-0.75"), T("v2+0.55"))
        k2 = ease(t, T("v2+2.2"), T("v2_e"))
        tilt = math.radians(13 * math.sin((t - T("v2")) * 0.95) * ease(t, T("v2"), T("v2+1.5")))
        B.pose(tr((X, BY1 + 0.215 - 0.02 * k2, 0.70 + 0.335 * k + 0.115 * k2)) @ rot(tilt, 4, "Y") @ rot(math.radians(8 * (1 - k2)), 4, "X"), blink(T, t, ("v2+1.7", "v2+4.2")), (0, -3), 1.1 + 0.3 * k2)
    elif on("still-0.30", "c2-0.25"):                           # from behind: it watches the lit window
        x, y = 0.30, 4.9
        B.pose(tr((x, y, float(H.snowz(x, y)[0]) + 0.47)) @ rot(math.radians(-10 + 7 * math.sin(t * 1.1)), 4, "Z"), 1.0)
    # ---- the hatchet
    if on("swung-0.25", "a5-0.40"):
        k = ease(t, T(HIT) - 0.20, T(HIT))
        k = k * k
        shake = 0.02 * math.exp(-max(0, t - T(HIT)) * 14) * math.sin((t - T(HIT)) * 60) * (t >= T(HIT))
        st.axe.matrix_world = tr((SX + 0.02 + 0.10 * (1 - k), SY - 0.30 * (1 - k), -0.010 + 1.05 * (1 - k))) @ rot(math.radians(-24), 4, "Z") @ rot(math.radians(-62 * (1 - k)) + shake, 4, "Y")
        hand = t < T("but-0.20")
        st.grip.location = st.grip_l if hand else (0, -400, 0)
    else:
        st.axe.matrix_world = H.FAR
        st.grip.location = st.grip_l
    # ---- feet in the light under the door
    fe = on("a5-0.40", "v1+2.75")
    p = 0.30 * math.sin((t - T("a5")) * 0.8)
    for i, o in enumerate(R["feet"]):
        o.location.x = X + 1.02 + p + (-0.10, 0.10)[i] + 0.03 * math.sin(t * 2.6 + 3 * i) if fe else X + 30
    # the blow goes through the floor and into you
    j = math.exp(-(t - T(HIT)) * 9) if t >= T(HIT) and t < T("but-0.20") else 0
    if j > 0.02:
        st.cam_o.matrix_world = st.cam_o.matrix_world @ rot(0.016 * j * math.sin(t * 71), 4, "X") @ rot(0.010 * j * math.sin(t * 57), 4, "Y")


def focus(st, f):
    T, t = st.T, f["t"]
    for a, b, v in (("0", "a2-0.30", 1.42), ("a2-0.30", "fire-0.20", 9.0), ("fire-0.20", "a3-0.25", 2.3), ("a3-0.25", "that-0.20", 0.95), ("that-0.20", "a4-0.30", 1.15), ("a4-0.30", "black-0.30", 1.15), ("black-0.30", "but-0.20", 1.25),
                    ("but-0.20", "a5-0.40", 0.80), ("a5-0.40", "v1+2.75", 2.9), ("v1+2.75", "b1-0.30", 1.25), ("b1-0.30", "only-0.30", 6.0), ("only-0.30", "b2-0.40", 5.0), ("b2-0.40", "so-0.30", 7.6), ("so-0.30", "nothing-0.30", 6.0), ("nothing-0.30", "b3-0.50", 5.0),
                    ("b3-0.50", "c1-0.40", 1.75), ("c1-0.40", "still-0.30", 2.0), ("still-0.30", "c2-0.25", 2.3), ("c2-0.25", "c3-0.40", 1.25), ("c3-0.40", "c4-0.40", 1.55), ("c4-0.40", "h1", 0.95), ("h1", "end+9", 1.42)):
        if T(a) <= t < T(b):
            return v
    return 2.0


def movers(st):
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    fuzz = ("t_headfur", "t_pawfur", "t_eartuft", "w_flakes")
    mesh = lambda r: [o for o in fam(r) if o.type != "EMPTY" and o.name.split(".")[0] not in fuzz]    # noqa: E731
    return {"thing": [o for r in (st.thing.head, *st.thing.paws) for o in mesh(r)], "hatchet": mesh(st.axe)}, \
        ("t_", "w_flakes", "w_prints", "w_snowg", "wolf", "h_slit", "h_shade", "fist", "sleeve", "a_", "stew", "pot_", "Plane", "Cube")


GAP = look((GX + 0.12, Y1 - 1.02, GZ + 0.075), (GX, Y1 + 0.05, GZ + 0.005), 30)
EP = dict(
    slug="tailypo", look="amber", choices=[], spoken={"Tailypo": "Taily-poe", "tailypo": "taily-poe"}, build=build, animate=animate, focus=focus, movers=movers,
    camera=[
        # the hook: eyes in the wall
        (0, *GAP), ("a2-0.30", *look((GX + 0.08, Y1 - 0.80, GZ + 0.060), (GX, Y1 + 0.05, GZ + 0.005), 33)),
        ("a2-0.30", *look((0.62, 11.2, 1.55), (-0.25, 0.0, 2.05), 23, "cut")), ("fire-0.20", *look((0.42, 9.3, 1.50), (-0.25, 0.0, 1.95), 24)),
        ("fire-0.20", *look((XF + 0.12, -4.05, 1.36), (XF - 0.02, -0.4, 0.78), 25, "cut")), ("a3-0.25", *look((XF + 0.10, -3.70, 1.30), (XF - 0.02, -0.4, 0.80), 26)),
        # the winter the food ran out
        ("a3-0.25", *look((X - 0.42, 0.78, 1.12), (X - 0.44, 1.56, 0.71), 29, "cut")), ("that-0.20", *look((X - 0.43, 0.88, 1.06), (X - 0.45, 1.56, 0.71), 31)),
        ("that-0.20", *look((GX + 0.26, Y1 - 1.02, GZ + 0.22), (GX, Y1, GZ + 0.01), 26, "cut")), ("a4-0.30", *look((GX + 0.20, Y1 - 0.86, GZ + 0.18), (GX, Y1, GZ + 0.01), 28)),
        ("a4-0.30", *look((GX + 0.28, Y1 - 1.92, 0.66), (GX + 0.20, Y1 - 0.60, 0.50), 28, "cut")), ("black-0.30", *look((GX + 0.27, Y1 - 1.80, 0.65), (GX + 0.20, Y1 - 0.60, 0.51), 30)),
        ("black-0.30", *look((SX + 0.02, SY - 0.50, 1.02), (SX + 0.05, SY - 0.02, 0.02), 25, "cut")), ("but-0.20", *look((SX + 0.02, SY - 0.46, 0.96), (SX + 0.07, SY - 0.04, 0.03), 26)),
        ("but-0.20", *look((SX - 0.34, SY - 0.86, 0.36), (SX + 0.17, SY - 0.06, 0.06), 27, "cut")), ("a5-0.40", *look((SX - 0.24, SY - 0.72, 0.29), (SX + 0.18, SY - 0.07, 0.055), 29)),
        # it comes back
        ("a5-0.40", *look((X + 0.20, -0.10, 0.95), (X + 0.92, 2.5, 0.62), 25, "cut")), ("v1+2.75", *look((X + 0.36, 0.36, 0.78), (X + 0.96, 2.5, 0.42), 28)),
        ("v1+2.75", *look((GX + 0.30, Y1 - 1.25, GZ + 0.16), (GX, Y1 + 0.05, GZ + 0.005), 27, "cut")), ("b1-0.30", *look((GX + 0.14, Y1 - 0.88, GZ + 0.085), (GX, Y1 + 0.05, GZ + 0.005), 32)),
        ("b1-0.30", *look((0.05, 0.62, 1.48), (0.10, 12.0, 0.95), 23, "cut")), ("only-0.30", *look((0.05, 0.95, 1.46), (0.10, 12.0, 1.10), 24)),
        ("only-0.30", *look((0.10, 1.10, 1.02), (0.05, 7.0, 0.62), 25, "cut")), ("b2-0.40", *look((0.10, 1.10, 1.02), (0.05, 7.0, 0.60), 26)),
        ("b2-0.40", *look((0.00, 0.85, 1.32), (-0.20, 8.4, 0.95), 29, "cut")), ("so-0.30", *look((0.00, 1.25, 1.28), (-0.24, 8.4, 0.85), 33)),
        ("so-0.30", *look((0.05, 0.62, 1.48), (0.10, 12.0, 0.95), 23, "cut")), ("nothing-0.30", *look((0.05, 0.78, 1.47), (0.10, 12.0, 1.05), 23)),
        ("nothing-0.30", *look((0.05, 1.0, 1.42), (0.0, 7.5, 0.20), 24, "cut")), ("b3-0.50", *look((0.05, 1.3, 1.44), (0.0, 9.0, 0.70), 25)),
        # at the foot of the bed
        ("b3-0.50", *look((X - 0.02, -2.12, 1.10), (X + 0.02, 0.2, 0.92), 23, "cut")), ("foot-0.30", *look((X - 0.02, -2.08, 1.11), (X + 0.02, 0.2, 0.90), 24)), ("v2+1.0", *look((X - 0.01, -1.98, 1.13), (X + 0.01, 0.0, 0.98), 26)),
        ("c1-0.40", *look((X - 0.0, -1.62, 1.15), (X + 0.0, 0.0, 1.08), 30)),
        # by his fire, now
        ("c1-0.40", *look((XF + 0.50, -3.05, 1.34), (XF - 0.10, -0.7, 0.98), 28, "cut")), ("still-0.30", *look((XF + 0.46, -2.85, 1.32), (XF - 0.10, -0.7, 0.98), 29)),
        ("still-0.30", *look((0.62, 6.75, 0.98), (0.10, 0.0, 1.28), 25, "cut")), ("c2-0.25", *look((0.56, 6.35, 0.95), (0.12, 0.0, 1.28), 26)),
        ("c2-0.25", *look((XF + 0.66, -2.26, 1.40), (XF - 0.14, -1.10, 1.10), 29, "cut")), ("c3-0.40", *look((XF + 0.62, -2.18, 1.40), (XF - 0.14, -1.10, 1.10), 31)),
        ("c3-0.40", *look((XF + 0.42, -2.40, 1.38), (XF - 0.14, -0.9, 1.05), 29, "cut")), ("c4-0.40", *look((XF + 0.36, -1.72, 1.24), (XF - 0.09, 0.20, 0.72), 29)),
        ("c4-0.40", *look((XF + 0.10, -0.70, 1.02), (XF - 0.09, 0.22, 0.58), 29, "cut")), ("h1", *look((XF + 0.07, -0.58, 0.96), (XF - 0.09, 0.22, 0.58), 31)),
        # and the wall again
        ("h1", *look((GX + 0.24, Y1 - 1.45, GZ + 0.14), (GX, Y1 + 0.05, GZ + 0.005), 27, "cut")), ("end", *GAP)],
    mix=[
        ("hollow_night", 0, "a2-0.1", 0.40, dict(fade=0.2)), ("log_scratch", 0.05, "a2-0.4", 0.55, dict(loop=False, fadein=0.02)),
        ("hollow_night", "a2-0.30", "fire-0.20", 0.60, dict(fade=0.1, start=3.0)), ("hearth", "fire-0.20", "a3-0.25", 0.60, dict(fade=0.1)), ("dog_sleep", "fire-0.1", "a3-0.25", 0.40, dict(loop=False, fadein=0.1)),
        ("hearth", "a3-0.25", "but-0.20", 0.30, dict(fade=0.1, start=4.0)), ("log_scratch", "crawled-0.6", "a4-0.25", 0.75, dict(loop=False, fadein=0.03)), ("hatchet_floor", HIT + "-0.03", HIT + "+1.9", 1.0, dict(loop=False, fadein=0.003)),
        ("hearth", "but-0.20", "a5-0.40", 0.28, dict(fade=0.1, start=1.0)),
        ("hollow_night", "a5-0.40", "b1-0.30", 0.34, dict(fade=0.1, start=6.0)), ("log_scratch", "scratching-0.15", "v1-0.1", 0.95, dict(loop=False, fadein=0.02)), ("log_scratch", "v1+2.7", "v1+5.6", 0.40, dict(loop=False, fadein=0.05)),
        ("hollow_night", "b1-0.30", "b3-0.50", 0.62, dict(fade=0.1, start=1.0)), ("hounds_out", "b1+0.2", "only+0.1", 0.70, dict(loop=False, fadein=0.05)), ("paws", "only-0.30", "b2-0.40", 0.40, dict(fade=0.1)), ("hounds_out", "so-0.2", "nothing-0.05", 0.60, dict(loop=False, fadein=0.05)),
        ("hearth", "b3-0.50", "foot-0.30", 0.18, dict(fade=0.4, start=2.0)), ("claw_bed", "inside-0.1", "foot+0.2", 0.55, dict(loop=False, fadein=0.03)), ("claw_bed", "foot-0.12", "v2-0.6", 1.0, dict(loop=False, fadein=0.01)), ("bed_creak", "v2-0.85", "v2+1.4", 0.60, dict(loop=False, fadein=0.05)),
        ("breath_in", "v2_e+0.05", "c1-0.42", 0.60, dict(loop=False, fadein=0.03)),
        ("hearth", "c1-0.40", "still-0.30", 0.60, dict(fade=0.1)), ("hollow_night", "still-0.30", "c2-0.25", 0.65, dict(fade=0.1, start=8.0)), ("hearth", "c2-0.25", "h1", 0.55, dict(fade=0.1, start=3.0)),
        ("pot_simmer", "c3-0.1", "h1", 0.60, dict(fade=0.1, fadein=1.2)), ("log_scratch", "h1-0.35", "end", 0.95, dict(loop=False, fadein=0.02)), ("hollow_night", "h1", "end", 0.40, dict(fade=0.05))],
    sound=dict(drone=[(0, 0.8), ("a2", 0.35), ("a3", 0.30), ("that", 0.7), ("a4", 0.9), ("swung", 1.2), (HIT, 0.10), ("but", 0.35), ("a5", 0.5), ("v1", 0.9), ("b1", 0.5), ("only", 0.35), ("b2", 0.7), ("nothing", 0.15), ("b3", 0.4), ("foot", 0.9), ("v2", 1.2),
                      ("v2_e", 1.6), ("c1", 0.20), ("still", 0.5), ("c2", 0.15), ("c3", 0.45), ("c4", 0.7), ("h1", 0.2), ("end", 1.2)],
               booms=[(HIT, 0.45), ("logs+0.3", 0.30), ("v2-0.10", 0.40), ("h1+1.40", 0.42)], heart=[("inside", "v2_e")], sting=[("v2-0.05", 0.08)]),
    say=[
        dict(id="a1", text="Something out there... wants its tail back.", pre=1.0, post=0.7, marks={"tail": "tail"}),
        dict(id="a2", text="Old Amos lived way up a hollow, in the Appalachian mountains. Just him, a fire, and three good dogs.", post=0.55, marks={"fire": "fire", "dogs": "dogs"}),
        dict(id="a3", text="One winter, the food ran out. And that same night... something crawled in, between the logs.", post=0.5, marks={"that": "that", "crawled": "crawled", "logs": "logs"}),
        dict(id="a4", text="All he saw was two yellow eyes, and a long, black tail. He swung his hatchet, and it ran. But the tail... stayed.", post=1.0, marks={"eyes": "eyes", "black": "black", "swung": "swung", "ran": "ran", "but": "but", "stayed": "stayed"}),
        dict(id="a5", text="The next night, he heard scratching. And a voice.", post=0.9, marks={"scratching": "scratching"}),
        dict(id="v1", text="Tailypo... Tailypo... All I want... is my tailypo.", voice="tailypo", post=0.8),
        dict(id="b1", text="He sent the dogs out. Three ran into the trees. Only two came back.", post=0.8, marks={"three": "three", "only": "only"}),
        dict(id="b2", text="The night after that, it was closer. So he sent those two. And nothing came back.", post=1.0, marks={"so": "so", "nothing": "nothing"}),
        dict(id="b3", text="On the third night, the scratching was inside. At the foot of his bed.", post=1.0, marks={"inside": "inside", "foot": "foot"}),
        dict(id="v2", text="You know... and I know... all I want... is my tailypo.", voice="tailypo", post=1.0),
        dict(id="c1", text="Amos told me this himself, by his fire. He says it still comes, every winter.", post=0.5, marks={"still": "still"}),
        dict(id="c2", text="So I asked him. Why don't you just... give it back?", post=1.0, marks={"why": "why"}),
        dict(id="c3", text="And he looked at the cooking pot... for a long time.", post=1.3, marks={"looked": "looked", "pot": "pot"}),
        dict(id="c4", text="It was a hungry winter, he said.", post=1.2),
        dict(id="h1", hold=2.6),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

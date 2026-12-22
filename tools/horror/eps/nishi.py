"""Nightmare Minutes EP11: The Third Call. Told story, nobody is hurt.
Folklore of Bengal: the Nishi calls from the dark in the voice of someone you love, but it can only call twice, so nobody answers before the
third call; like other ghosts of Bengal its feet point backwards (seen, never said). The mother at the door, and what it has learned, are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

X = 500.0                                 # the room is built far away from the village
Y1 = 2.2                                  # its far wall: window and door
WX, DX, BZ = X - 0.75, X + 1.05, 0.98     # window centre, door centre, height of the bolt
MOON = (0.24, -1.0, 0.40)                 # where the moon stands over the pond


def build(st):
    import bpy
    from mathutils import Vector
    import bengal as B
    import hunan as HU
    import nstage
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
    e[0].position, e[0].color = 0.0, (*B.MIST, 1)
    e[1].position, e[1].color = 1.0, (0.006, 0.019, 0.022, 1)
    rp.color_ramp.elements.new(0.10).color = (0.058, 0.110, 0.094, 1)
    rp.color_ramp.elements.new(0.45).color = (0.017, 0.042, 0.042, 1)
    st.bg = bg.inputs["Strength"]
    M = st.M = B.mats()
    st.out = B.village(M, random.Random(4), sc)
    st.room = B.room(X, random.Random(7), sc, M)
    st.it, st.ma = B.Woman(M, "it"), B.Woman(M, "ma")
    st.boy = B.Hand("boy", M["boy"], M["nail"], s=1, size=0.70, thin=1.04, knob=0.02, arm=0.62)
    st.old = B.Hand("old", M["old"], M["nail"], s=1, size=0.90, thin=0.88, knob=0.20, arm=0.46)
    B.torus("o_bangle", 0.0255, 0.0024, -0.046, M["brass"], st.old.root)
    st.frog, st.throat = B.frog(M)
    st.flies = B.fireflies(22, random.Random(11))
    st.rings, st.mist = B.ring_wave(), B.mistcards(random.Random(13))
    st.moth, st.wings = B.moth(M)
    mm, _ = B.V.emit("moondisc", (0.86, 1.0, 0.86), 5.0)
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=11.5, fill_type="NGON")
    o = bpy.context.object
    o.name = "b_moon"
    d = Vector(MOON).normalized()
    o.location, o.rotation_euler = d * 400, (-d).to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(mm)
    o.visible_shadow = o.visible_diffuse = False
    st.moonat = d * 398
    st.glow, st.lglow = HU.halo("moonglow", (0.55, 0.95, 0.74)), HU.halo("lampglow", (1.0, 0.55, 0.20))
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


OUT = (("a2-0.30", "a3-0.30"), ("out-0.20", "b2-0.30"), ("v2-0.40", "b3-0.30"), ("all-0.30", "v3-0.35"), ("d1-0.40", "h1-0.30"))      # everything else happens in the room
S3, S4, OLD, BED, DOOR = "stands-0.25", "voice-0.30", "a3-0.30", "lie-0.30", "third+1.35"


def animate(st, f):
    from mathutils import Matrix, Vector
    import bengal as B
    T, t = st.T, f["t"]
    on = lambda a, b: T(a) <= t < T(b)    # noqa: E731
    out = any(on(a, b) for a, b in OUT)
    flick = 1 + 0.07 * math.sin(t * 9.1) * math.sin(t * 5.3 + 1) + 0.04 * math.sin(t * 17.0 + 2)
    R, V_ = st.room, st.out
    cam = f["cam"].translation
    # ---- light
    st.bg.default_value = 0.85 if out else 0.0
    st.sun.rotation_euler = (Vector((-MOON[0], -MOON[1], -MOON[2] * 1.25)) if out else Vector((0.08, -1.0, -0.30))).to_track_quat("-Z", "Y").to_euler()
    st.sun.data.energy, st.sun.data.angle, st.sun.data.color = (2.8 if on("all-0.30", "v3-0.35") else 2.4 if on("a2-0.30", S3) else 1.7) if out else 3.0 if on("b1-0.35", "out-0.70") else 7.0, 0.03 if out else 0.010, (0.62, 1.0, 0.82)
    st.sc.view_settings.exposure = 0.70 if out else 0.75
    V_["lamp"][1].energy = (16 if on("a2-0.30", S3) else 22 if on("d1-0.40", "h1-0.30") else 230) * flick if out else 0
    V_["w4"].default_value = t * 0.22
    for q, v, k_, s0 in st.mist:
        q.default_value[0], k_.default_value = t * v, (s0 * 0.35 if on("a2-0.30", S3) else s0) if out else 0
    st.glow(st.moonat, cam, 62, 0.42 if out else 0)
    st.lglow(V_["lamp"][0].matrix_world.translation + Vector((0, 0, 0.12)), cam, 0.62, 0.30 * flick if out else 0)
    lamp = R["lamp"]
    low = 0.95 if on(OLD, BED) else 0.42 if on("c1-0.35", "c2-0.30") else 0.16 if on("c2-0.30", "d1-0.40") else 1.0 if on("b6-0.25", "b7-0.30") else 0.50 if on("b1-0.35", "out-0.20") or on("b7-0.30", "c1-0.35") or on(DOOR, "b1-0.35") else 0.30
    lat = (X + 0.02, 0.92, 0.0)
    if on("dark-0.25", "d1-0.40"):                             # it stands by the door while they do
        lat = (X + 0.42, 1.28, 0.0)
    lamp[0].location = lat
    lamp[1].energy = 0 if out else 42 * low * flick
    lamp[2].scale.z = 0.024 * (0.6 + 0.4 * low) * (1 + 0.6 * (flick - 1))
    R["fill"].data.energy = 0 if out else 13
    R["slit"].data.energy = 0
    if on(BED, DOOR) or on("b2-0.30", "v2-0.40") or on("b3-0.30", "b4-0.30") or on("b5-0.30", "b6-0.25"):      # enough to see his fingers
        R["slit"].data.energy, R["slit"].data.size, R["slit"].data.color = 0.55, 0.25, (1.0, 0.74, 0.46)
        R["slit"].matrix_world = Matrix.Translation((X - 1.32, -1.42, 1.10)) @ Vector((0.42, 0.34, -0.24)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    if on("b6-0.25", "b7-0.30"):                               # lamplight on an empty bed
        R["slit"].data.energy, R["slit"].data.size, R["slit"].data.color = 7.0 * flick, 0.35, (1.0, 0.62, 0.30)
        R["slit"].matrix_world = Matrix.Translation((X + 0.02, 0.35, 1.05)) @ Vector((1.05, -1.60, -0.45)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    if on("b1-0.35", "out-0.20"):                              # somebody asleep in the other bed
        R["slit"].data.energy, R["slit"].data.size, R["slit"].data.color = 3.0, 0.5, (0.50, 0.85, 0.70)
        R["slit"].matrix_world = Matrix.Translation((X + 1.10, -0.55, 1.70)) @ Vector((0.05, -0.55, -1.0)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    if on("c1-0.35", "d1-0.40"):                               # moonlight through the gap between the planks, on her face
        close = on("c2-0.30", "d1-0.40")
        p0 = (X + 0.80, 1.72, 1.80) if close else (X + 0.72, 1.86, 1.72)
        R["slit"].data.energy, R["slit"].data.size, R["slit"].data.color = (4.2 if close else 3.4), 0.30, (0.92, 0.86, 0.60)
        R["slit"].matrix_world = Matrix.Translation(p0) @ (Vector((X + 1.42, 1.755, 1.36)) - Vector(p0)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    # ---- the beds
    empty = t >= T("b5-0.30")                                  # by then she is up, and standing by the door
    R["hers"]["w"].hide_render, R["bunch"].hide_render = empty, not empty
    R["blankets"][0].hide_render, R["blankets"][1].hide_render = empty, not empty
    # ---- the thing outside
    it, ma = st.it, st.ma
    it.pose(), ma.pose()
    wob = 0.012 * math.sin(t * 0.7)
    if on("0", "a2-0.30") or t >= T("h1-0.30"):                # at the bars
        k = ease(t, T("dont-0.1"), T("dont+0.9")) if t < 10 else 0.0
        it.pose((X - 0.70, Y1 + 0.98 - 0.12 * k, -0.30), 4, nod=0.04, tilt=0.20 * k + wob, s=1.2)
    elif on(S3, S4):
        it.pose((0.10, -8.31, -0.355), 6, tilt=wob, s=1.2)
    elif on(S4, "a3-0.30"):
        it.pose((0.10, -6.10, 0.0), 2, tilt=wob, s=1.2)
    elif on("out-0.20", "b2-0.30"):
        x, y = -1.05, -24.15
        it.pose((x, y, float(B.ground(x, y)) - 0.02), 8, tilt=wob, s=1.2)
    elif on("v2-0.40", "b3-0.30"):
        it.pose((-0.05, -5.70, 0.0), 4, tilt=wob + 0.10 * ease(t, T("v2"), T("v2+0.8")), s=1.2)
    elif on("stopped+0.55", "v3-0.35"):                        # up the steps, past the leaf the frog has left
        u = (t - T("stopped+0.55")) / (T("v3-0.35") - T("stopped+0.55"))
        y = -9.35 + 1.75 * u
        q = (y + 6.95) / -0.34
        k0 = math.floor(q + 0.5)
        z = 0.1075 - 0.115 * (k0 - ease(-(q + 0.5 - k0), -0.85, -0.30))
        it.pose((0.50, y, z), 180, step=1.75 * u, s=1.2)
    elif on("v3-0.35", "b6-0.25"):
        k = ease(t, T("v3+0.2"), T("v3+1.3"))
        it.pose((X - 0.72, Y1 + 0.62, -0.30), 2, nod=0.10 * k, tilt=-0.22 * k + wob, s=1.2)
    elif on("d1-0.40", "h1-0.30"):                             # and it counts
        h = B.grip((-0.600, -0.960, 1.700), (0.16, -0.08, 1), (0.1, -1, 0.05))
        it.pose((-1.02, -0.72, 0.30), 180, tilt=0.08 + wob, s=1.2, hands=(h, None))
        n = sum(ease(t, T("d1") + d, T("d1") + d + 0.28) for d in (0.15, 0.75, 1.35)) + ease(t, T("rule-0.10"), T("rule+0.25"))
        it.hands[0].count(n)
    if not on("d1-0.40", "h1-0.30"):
        it.hands[0].set((0.12, 0.10, 0.12, 0.16), 0.15)
    it.hands[1].set((0.12, 0.10, 0.12, 0.16), 0.15)
    # ---- the grandmother's hand
    if on(OLD, BED):
        st.old.place(B.grip((X - 0.17, 0.88, 0.520 + 0.006 * math.sin(t * 1.3)), (0.05 + 0.02 * math.sin(t * 0.9), 0.02, 1), (0.10, -1, 0)))
        st.old.count(ease(t, T("only-0.05"), T("only+0.28")) + ease(t, T("twice-0.05"), T("twice+0.25")))
    else:
        st.old.place()
    # ---- his own
    b, shake = None, 0.0
    if on(BED, DOOR):
        n = ease(t, T("count-0.05"), T("count+0.25")) + ease(t, T("count+0.70"), T("count+0.98")) + ease(t, T("third-0.05"), T("third+0.25"))
    elif on("b2-0.30", "v2-0.40"):
        n = ease(t, T("b2-0.02"), T("b2+0.28"))
    elif on("b3-0.30", "b4-0.30"):
        n = 1 + ease(t, T("b3-0.02"), T("b3+0.28"))
    elif on("b5-0.30", "b6-0.25"):
        n, shake = 2 + ease(t, T("b5-0.02"), T("b5+0.28")), 1.0
    else:
        n = None
    if n is not None:
        j = shake * 0.0016
        b = B.grip((X - 0.885 + j * math.sin(t * 47), -1.10, 0.815 + 0.004 * math.sin(t * 1.4) + j * math.sin(t * 61)), (-0.10, 0.06, 1), (-0.12, -1, 0.05))
        st.boy.count(n)
    elif on("b7-0.30", "c2-0.30"):
        k = ease(t, T("hand-0.35"), T("hand+0.05"))
        b = B.grip((X + 1.055 + 0.05 * (1 - k), 2.112 - 0.34 * (1 - k), 0.925 - 0.16 * (1 - k)), (-0.02, 0.24, 1), (0.02, 1, -0.1))
        g = 0.10 + 0.34 * ease(t, T("hand-0.05"), T("hand+0.22"))
        st.boy.set((g, g + 0.02, g + 0.03, g + 0.02), 0.25)
        b = b if t > T("hand-0.38") else None
    st.boy.place(b)
    # ---- his mother
    if on("dark-0.25", "d1-0.40"):
        k = ease(t, T("closed-0.75"), T("closed+0.12"))
        g = ease(t, T("closed-0.10"), T("closed+0.30"))
        hr = B.grip((X + 1.150 + 0.24 * (1 - k), 2.058 - 0.10 * (1 - k), 0.972 + 0.12 * (1 - k)), (-0.90, 0.10, 0.42), (0.02, 1, -0.05))
        lip = ease(t, T("finger-0.55"), T("finger+0.25")) if t > T("c2-0.6") else 0.0
        turn = ease(t, T("stood+1.5"), T("stood+2.3"))
        away = ease(t, T("v4_e+0.10"), T("v4_e+0.50"))
        P = (X + 1.500, 1.790, 0.0)
        head = 0.10 - 0.32 * (1 - turn) - 0.26 * away           # to the door, to him, back to the door
        ma.pose(P, -58, nod=0.10, turn=head, s=1.0, hands=(hr, None))
        if lip > 0:
            m0 = ma.M @ Matrix.Translation(ma.head.location) @ Matrix.Rotation(head, 4, "Z") @ Matrix.Rotation(0.10, 4, "X")
            mouth, fr = m0 @ (ma.hc + Vector((0.002, -0.1125, -0.058))), m0.to_3x3()
            up = (fr @ Vector((-0.16, 0.10, 1))).normalized()
            w1 = mouth - up * 0.142 + fr @ Vector((-0.032, -0.012, 0))
            w0 = ma.M @ Vector((0.21, -0.17, 0.86))
            hm = B.grip(w0.lerp(w1, lip) + fr @ Vector((0, -0.06, 0)) * math.sin(math.pi * lip), (fr @ Vector((0.5, -0.6, 0.5))).lerp(up, lip), fr @ Vector((-0.55, 0.85, 0.0)))
            ma.pose(P, -58, nod=0.10, turn=head, s=1.0, hands=(hr, hm))
        ma.hands[0].set((0.22 + 0.16 * g, 0.24 + 0.16 * g, 0.26 + 0.16 * g, 0.28 + 0.16 * g), 0.20 + 0.30 * g)
        ma.hands[1].set((0.05, 0.10 + 0.85 * lip, 0.12 + 0.85 * lip, 0.14 + 0.82 * lip), 0.25 + 0.70 * lip)
        bl = min([1.0] + [abs(t - T(q)) / 0.10 for q in ("stood+0.2", "stood+1.62", "finger-0.45", "v4_e+0.12")])
        ma.look(-30 * (1 - turn) + 4 * turn * (1 - away) - 34 * away, 9 * turn * (1 - away), min(1.0, bl))
        ma.key.value = ma.fac.default_value = 0.10
    # ---- small lives
    for k, (o, em, p, ph, sp) in enumerate(st.flies):
        o.hide_render = not out
        if out:
            q = Vector((p[0] + 0.7 * math.sin(t * 0.31 * sp + ph), p[1] + 0.6 * math.sin(t * 0.23 * sp + 2 * ph), max(p[2], float(B.ground(p[0], p[1])) + 0.3) + 0.25 * math.sin(t * 0.5 * sp + ph)))
            o.location = q if (q - cam).length > 1.6 else (0, -400, 0)
            em.default_value = 16 * max(0.0, math.sin(t * 1.5 * sp + 3 * ph)) ** 3
    fr_ = on("all-0.30", "v3-0.35")
    u = (t - T("stopped-0.05")) / 0.42
    if fr_ and u < 1:
        j = max(0.0, u)
        st.frog.matrix_world = Matrix.Translation((1.62 - 0.02 + 0.46 * j, -9.75 - 0.10 * j, B.WATER + 0.010 + 0.62 * j * (1 - j) - 0.14 * j)) @ Matrix.Rotation(math.radians(38 + 50 * min(1, j * 4)), 4, "Z") @ Matrix.Rotation(-0.5 + 1.5 * j if j else 0, 4, "X") @ Matrix.Scale(1.35, 4)
        q = 1 + 0.50 * max(0.0, math.sin(t * 11)) * (t < T("stopped-0.45"))
        st.throat.scale = (0.017 * q, 0.014 * q, 0.011 * q)
    else:
        st.frog.matrix_world = B.FAR
    for k, o in enumerate(st.rings):
        a = c = None
        if fr_:
            a, c = t - T("stopped+0.34") - 0.22 * k, (2.06, -9.85)
        elif on("out-0.20", "b2-0.30"):
            a, c = t - T("v1-0.1") - 0.45 * k, (-1.0, -22.4)
        if a is None or a <= 0.02:
            o.location = (0, -400, 0)
        else:
            r = 0.05 + 0.34 * a ** 0.8
            o.location, o.scale = (*c, B.WATER + 0.002), (r, r, 0.45 * math.exp(-a * 0.7))
    if on("waited-0.35", "all-0.30"):
        a = t * 5.2
        st.moth.matrix_world = Matrix.Translation(Vector(lat) + Vector((math.cos(a) * (0.115 + 0.02 * math.sin(t * 7)), math.sin(a) * 0.105, 0.150 + 0.045 * math.sin(t * 6.1)))) @ Matrix.Rotation(a + math.pi, 4, "Z") @ Matrix.Rotation(0.3, 4, "X")
        for s, w in zip((-1, 1), st.wings):
            w.rotation_euler = (0, -s * 1.0 * math.sin(t * 75), 0)
    else:
        st.moth.matrix_world = B.FAR


def focus(st, f):
    T, t = st.T, f["t"]
    for a, b, v in (("0", "a2-0.30", 3.9), ("a2-0.30", S3, 19.0), (S3, S4, 4.6), (S4, S4 + "+0.9", 0.82), (S4 + "+0.9", "a3-0.30", 1.5), (OLD, BED, 0.80), (BED, DOOR, 0.46), (DOOR, "b1-0.35", 1.9), ("b1-0.35", "out-0.20", 2.4), ("out-0.20", "b2-0.30", 22.0), ("b2-0.30", "v2-0.40", 0.46),
                    ("v2-0.40", "b3-0.30", 4.9), ("b3-0.30", "b4-0.30", 0.46), ("b4-0.30", "waited-0.35", 3.4), ("waited-0.35", "all-0.30", 0.62), ("all-0.30", "v3-0.35", 0.62), ("v3-0.35", "b5-0.30", 3.6), ("b5-0.30", "b6-0.25", 0.46), ("b6-0.25", "b7-0.30", 1.6),
                    ("b7-0.30", "dark-0.25", 0.95), ("dark-0.25", "c1-0.35", 0.62), ("c1-0.35", "c2-0.30", 0.80), ("c2-0.30", "d1-0.40", 0.62), ("d1-0.40", "h1-0.30", 2.4), ("h1-0.30", "end+9", 3.9)):
        if T(a) <= t < T(b):
            return v
    return 2.0


def movers(st):
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    solid = lambda r: [o for o in fam(r) if o.type != "EMPTY"]    # noqa: E731
    return {"it": st.it.parts(), "ma": st.ma.parts(), "boy": solid(st.boy.root), "old": solid(st.old.root), "frog": solid(st.frog)}, \
        ("w_", "it_", "ma_", "boy", "old", "o_b", "f_", "fly", "m_", "b_ring", "b_mist", "moonglow", "lampglow", "b_moon", "r_net", "r_bunch", "pondwater", "b_ground", "b_grassf", "l_glow", "Plane", "Cube")


HOOK = look((X - 0.96, -1.42, 0.92), (X - 0.76, Y1, 1.17), 43)
MINE = ((X - 0.985, -1.56, 0.955), (X - 0.88, -0.3, 0.965))
PORCH = ((0.62, -0.95, 1.52), (-0.35, -12.0, 0.85))
EP = dict(
    slug="nishi", look="jade", choices=[], spoken={"Nishi": "Nee-shee", "Robi": "Roh-bee", "Bengal": "Ben-gahl"}, build=build, animate=animate, focus=focus, movers=movers,
    camera=[
        # the hook: somebody at the bars
        (0, *HOOK), ("a2-0.30", *look((X - 0.94, -1.05, 0.96), (X - 0.75, Y1, 1.19), 45)),
        ("a2-0.30", *look((3.7, -21.2, 0.22), (-0.3, 0.0, 2.35), 33, "cut")), (S3, *look((3.1, -18.6, 0.16), (-0.3, 0.0, 2.15), 35)),
        (S3, *look((0.55, -3.4, 1.42), (0.05, -9.2, 0.72), 34, "cut")), (S4, *look((0.48, -4.0, 1.36), (0.05, -9.2, 0.70), 36)),
        (S4, *look((0.34, -5.30, 0.13), (0.10, -6.10, 0.10), 36, "cut")), (S4 + "+0.85", *look((0.34, -5.28, 0.14), (0.10, -6.10, 0.12), 36)), ("a3-0.30", *look((0.44, -4.55, 0.62), (0.09, -6.10, 1.12), 30)),
        # what his grandmother taught him
        (OLD, *look((X - 0.06, 0.08, 0.72), (X - 0.12, 0.90, 0.615), 40, "cut")), (BED, *look((X - 0.07, 0.13, 0.70), (X - 0.13, 0.90, 0.615), 41)),
        (BED, *look(*MINE, 31, "cut")), (DOOR, *look((X - 0.98, -1.53, 0.925), MINE[1], 32)),
        (DOOR, *look((X + 0.72, -0.55, 1.18), (DX, Y1, 0.96), 30, "cut")), ("b1-0.35", *look((X + 0.98, 0.72, 1.06), (DX, Y1, 0.96), 33)),
        # the night it came
        ("b1-0.35", *look((X - 0.96, -1.60, 0.95), (X + 1.05, -0.62, 0.62), 25, "cut")), ("heard-0.1", *look((X - 0.96, -1.60, 0.96), (X + 1.05, -0.50, 0.64), 25)), ("out-0.20", *look((X - 0.96, -1.58, 0.98), (X - 0.62, Y1, 1.20), 28)),
        ("out-0.20", *look(*PORCH, 40, "cut")), ("b2-0.30", *look((0.60, -1.10, 1.50), (-0.40, -12.0, 0.75), 42)),
        ("b2-0.30", *look(*MINE, 31, "cut")), ("v2-0.40", *look((X - 0.983, -1.55, 0.925), MINE[1], 31)),
        ("v2-0.40", *look(*PORCH, 40, "cut")), ("b3-0.30", *look((0.60, -1.10, 1.50), (-0.30, -12.0, 0.80), 42)),
        ("b3-0.30", *look(*MINE, 31, "cut")), ("b4-0.30", *look((X - 0.983, -1.55, 0.925), MINE[1], 31)),
        ("b4-0.30", *look((X - 0.96, -1.42, 0.92), (X - 0.76, Y1, 1.17), 43, "cut")), ("waited-0.35", *look((X - 0.94, -1.05, 0.96), (X - 0.75, Y1, 1.19), 45)),
        ("waited-0.35", *look((X - 0.20, 0.36, 0.30), (X + 0.02, 0.92, 0.135), 38, "cut")), ("all-0.30", *look((X - 0.18, 0.40, 0.29), (X + 0.02, 0.92, 0.135), 40)),
        ("all-0.30", *look((2.00, -10.26, -0.375), (1.50, -9.55, -0.455), 38, "cut")), ("stopped+0.5", *look((1.98, -10.22, -0.375), (1.46, -9.50, -0.440), 38)), ("v3-0.35", *look((1.96, -10.19, -0.370), (0.92, -9.00, -0.14), 34)),
        ("v3-0.35", *look((X - 0.93, -1.00, 0.97), (X - 0.73, Y1, 1.25), 46, "cut")), ("b5-0.30", *look((X - 0.92, -0.86, 0.99), (X - 0.73, Y1, 1.26), 48)),
        ("b5-0.30", *look(*MINE, 31, "cut")), ("b6-0.25", *look((X - 0.983, -1.55, 0.925), MINE[1], 31)),
        ("b6-0.25", *look((X - 0.22, 0.16, 1.26), (X + 1.16, -1.36, 0.66), 27, "cut")), ("b7-0.30", *look((X - 0.04, -0.06, 1.22), (X + 1.18, -1.40, 0.64), 29)),
        # the door
        ("b7-0.30", *look((X + 0.10, -0.10, 1.12), (DX, Y1, 0.98), 27, "cut")), ("hand-0.15", *look((X + 0.86, 1.32, 1.15), (DX + 0.01, Y1, 0.96), 29)), ("dark-0.25", *look((X + 0.88, 1.40, 1.15), (DX + 0.01, Y1, 0.96), 30)),
        ("dark-0.25", *look((X + 0.86, 1.58, 1.17), (DX + 0.03, Y1 - 0.06, 0.985), 33, "cut")), ("c1-0.35", *look((X + 0.87, 1.62, 1.16), (DX + 0.045, Y1 - 0.06, 0.99), 35)),
        ("c1-0.35", *look((X + 0.72, 1.40, 1.17), (X + 1.20, 2.00, 1.03), 32, "cut")), ("c1+0.55", *look((X + 0.72, 1.40, 1.18), (X + 1.42, 1.80, 1.37), 32)), ("c2-0.30", *look((X + 0.76, 1.42, 1.20), (X + 1.42, 1.78, 1.38), 34)),
        ("c2-0.30", *look((X + 0.86, 1.46, 1.27), (X + 1.42, 1.755, 1.415), 34, "cut")), ("d1-0.40", *look((X + 0.90, 1.48, 1.29), (X + 1.42, 1.755, 1.42), 35)),
        # and outside, all this time
        ("d1-0.40", *look((-0.66, -3.75, 1.16), (-0.82, -0.9, 1.66), 42, "cut")), ("h1-0.30", *look((-0.66, -3.25, 1.17), (-0.79, -0.9, 1.72), 44)),
        ("h1-0.30", *look((X - 0.96, -1.50, 0.91), (X - 0.76, Y1, 1.17), 43, "cut")), ("end", *HOOK)],
    mix=[
        ("nishi_call", 0.02, "a1+0.4", 0.55, dict(loop=False, fadein=0.02)), ("net_hush", 0, "a2-0.30", 0.45, dict(fade=0.1)), ("frog_pond", 0, "a2-0.30", 0.16, dict(fade=0.1, lp=1400)),
        ("frog_pond", "a2-0.30", "a3-0.30", 0.55, dict(fade=0.1, start=1.0)), ("sari_move", S4, "a3-0.3", 0.30, dict(loop=False)),
        ("net_hush", OLD, "out-0.20", 0.50, dict(fade=0.1, start=2.0)), ("frog_pond", OLD, "out-0.20", 0.15, dict(fade=0.1, lp=1400, start=3.0)),
        ("frog_pond", "out-0.20", "b2-0.30", 0.55, dict(fade=0.1, start=5.0)), ("frog_pond", "b2-0.30", "v2-0.40", 0.16, dict(fade=0.1, lp=1400)), ("frog_pond", "v2-0.40", "b3-0.30", 0.55, dict(fade=0.1, start=2.0)),
        ("frog_pond", "b3-0.30", "all-0.30", 0.18, dict(fade=0.1, lp=1400, start=4.0)), ("net_hush", "b2-0.30", "all-0.30", 0.40, dict(fade=0.1, start=1.0)),
        ("frog_pond", "all-0.30", "stopped-0.02", 0.75, dict(fade=0.04, fadein=0.1, start=6.0)), ("frog_jump", "stopped+0.05", "stopped+1.4", 0.70, dict(loop=False, fadein=0.01)),
        ("wet_steps", "stopped+0.55", "v3-0.35", 0.80, dict(loop=False, fadein=0.05)), ("breath_in", "v3_e+0.05", "b5-0.05", 0.45, dict(loop=False, fadein=0.05)),
        ("sari_move", "b6-0.1", "b7-0.3", 0.18, dict(loop=False)), ("bare_steps", "b7-0.25", "hand-0.1", 0.70, dict(loop=False, fadein=0.02)), ("wood_bolt", "hand-0.02", "hand+1.5", 0.70, dict(loop=False, fadein=0.01)),
        ("bangles", "closed-0.08", "closed+1.1", 0.75, dict(loop=False, fadein=0.01)), ("bangles", "finger-0.35", "finger+0.7", 0.30, dict(loop=False, fadein=0.01)),
        ("sari_move", "d1-0.2", "h1-0.3", 0.25, dict(loop=False)), ("net_hush", "h1-0.30", "end", 0.45, dict(fade=0.03)), ("frog_pond", "d1+0.2", "end", 0.05, dict(fade=0.03, fadein=1.0, lp=1400))],
    sound=dict(drone=[(0, 0.9), ("a2", 0.4), (S3, 0.7), (S4, 0.9), ("a3", 0.25), (DOOR, 0.35), ("b1", 0.35), ("v1", 0.8), ("b2", 0.5), ("v2", 1.0), ("b3", 0.6), ("b4", 0.35), ("waited", 0.5), ("all", 0.3), ("stopped", 0.05), ("stopped+0.6", 0.7), ("v3-0.1", 1.1), ("b5", 1.2),
                      ("empty", 0.7), ("b7", 0.9), ("dark", 0.25), ("another", 0.9), ("closed", 1.5), ("c1", 0.35), ("c2", 0.25), ("v4", 0.10), ("v4_e+0.3", 0.9), ("d1", 1.0), ("rule", 1.4), ("h1-0.3", 0.9), ("end", 0.9)],
               booms=[("v3-0.30", 0.34), ("closed", 0.45), ("d1-0.40", 0.34), ("rule", 0.40)], heart=[("b5", "b6"), ("b7+0.4", "closed-0.1")], sting=[("closed+0.02", 0.07)]),
    say=[
        dict(id="a1", text="If someone calls your name at night... don't answer.", pre=1.15, post=0.6, marks={"dont": "don't"}),
        dict(id="a2", text="In my grandmother's village, in Bengal, they call it the Nishi. It stands out in the dark... and it uses the voice of someone you love.", post=0.55, marks={"stands": "stands", "voice": "voice"}),
        dict(id="a3", text="But it has one weakness. It can only call you twice. So you lie still, and you count. If there's a third call... it's a real person. You can open the door.", post=0.8,
             marks={"only": "only", "twice": "twice", "lie": "lie", "count": "count", "third": "third", "open": "open"}),
        dict(id="b1", text="One night, when I was eight, I heard my mother. Out by the pond.", post=0.7, marks={"heard": "heard", "out": "out"}),
        dict(id="v1", text="Robi...", voice="nishi", post=1.0),
        dict(id="b2", text="One.", post=1.3),
        dict(id="v2", text="Robi...", voice="nishi", post=1.0),
        dict(id="b3", text="Two.", post=0.9),
        dict(id="b4", text="And then... nothing. I lay there, and I waited. And all at once... the frogs stopped.", post=1.7, marks={"nothing": "nothing", "waited": "waited", "all": "all", "stopped": "stopped"}),
        dict(id="v3", text="Robi.", voice="nishi3", post=0.9),
        dict(id="b5", text="Three.", post=0.7),
        dict(id="b6", text="I looked at her bed. It was empty. So it had to be her.", post=0.45, marks={"empty": "empty", "so": "so"}),
        dict(id="b7", text="I ran to the door, and put my hand on the bolt. And in the dark... another hand... closed over mine.", post=1.1, marks={"hand": "hand", "dark": "dark", "another": "another", "closed": "closed"}),
        dict(id="c1", text="It was my mother. She'd been standing there... the whole time.", post=0.6, marks={"stood": "standing"}),
        dict(id="c2", text="She put one finger to her lips. And she whispered...", post=0.5, marks={"finger": "finger", "whispered": "whispered"}),
        dict(id="v4", text="It's learned... to count.", voice="ma", post=1.5),
        dict(id="d1", text="So now, in our village, we only have one rule.", post=0.35, marks={"rule": "rule"}),
        dict(id="h1", hold=0.6),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

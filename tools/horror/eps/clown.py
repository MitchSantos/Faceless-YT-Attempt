"""Nightmare Minutes EP19: The Clown in the Corner. Decision video, no gore.
The legend (USA, told since the early 2000s): a babysitter phones the parents to ask whether she may cover up the clown statue, and they do not
have one. That it has to keep still while it is watched, and the other one, are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

HL, KT, KD, OU = 30.0, 60.0, 90.0, 140.0    # where the sets stand (den.py)
A0, A1 = (-1.42, 3.12), (-0.62, 1.95)       # in the corner; and where it is the next time you look
AW = (1.00, 1.42)                           # behind you, while you are on the phone
TRAIL = ((-0.38, 1.72, 1.05, 1), (-0.08, 1.66, 1.10, 0), (0.18, 1.36, 1.10, 1), (0.46, 1.30, 1.10, 0))    # single steps from there: x, y, yaw, which foot
HB = (HL + 1.12, 4.00)                      # next to the front door


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if d[1] < 0 and y < 0 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# (from, until, name of the shot)
SHOTS = (("0", "swear-0.35", "far"), ("swear-0.35", "wasnt-0.22", "tv"), ("wasnt-0.22", "a2-0.25", "near"), ("a2-0.25", "kids-0.20", "wide"), ("kids-0.20", "thing-0.45", "asleep"), ("thing-0.45", "c1-0.15", "face"),
         ("c1-0.15", "throw-0.10", "ask1"), ("throw-0.10", "now-0.15", "throw"), ("now-0.15", "got1", "under"), ("got1", "rw1", "lunge"), ("rw1", "b1-0.10", "ask1"),
         ("b1-0.10", "quiet-0.75", "phone"), ("quiet-0.75", "turn-0.30", "shadow"), ("turn-0.30", "corner+0.30", "turn"), ("corner+0.30", "b3-0.15", "dents"), ("b3-0.15", "bottom-0.55", "wake"),
         ("bottom-0.55", "c2-0.15", "stairs"), ("c2-0.15", "run-0.30", "ask2"), ("run-0.30", "eyes-0.55", "kitchen"), ("eyes-0.55", "got2", "knob"), ("got2", "rw2", "caught"), ("rw2", "d1-0.10", "ask2"),
         ("d1-0.10", "looking-0.75", "sweat"), ("looking-0.75", "d2-0.15", "hold"), ("d2-0.15", "d3-0.20", "past"), ("d3-0.20", "looks-0.60", "outside"), ("looks-0.60", "k1-0.10", "back"), ("k1-0.10", "end+9", "window"))
DEN = ("far", "tv", "near", "wide", "face", "ask1", "throw", "under", "lunge", "phone", "shadow", "turn", "dents")
HALL = ("stairs", "ask2", "sweat", "hold", "past")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import den as N
    import eire as E
    import nstage
    from mathutils import Vector
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 400
    st.cam_o.data.dof.use_dof = True
    st.sky, st.sc = BI.sky(sc), sc
    m = st.m = N.mats()
    st.sets, seen = {}, set(bpy.data.objects)
    for k, f in (("den", N.Den), ("hall", N.Hall), ("kitchen", N.Kitchen), ("kids", N.KidsRoom), ("street", N.Street)):
        setattr(st, k, f(m, random.Random(7), sc))
        st.sets[k] = [o for o in bpy.data.objects if o not in seen and o.type != "EMPTY"]
        seen = set(bpy.data.objects)
    st.cl = N.Clown(m)
    st.hat = [o for o in N.fam(next(c for c in st.cl.head.children if c.name.startswith("c_hat"))) if o.type == "MESH"]
    st.girl, st.boy = N.children(m)
    st.sheet = N.Sheet(m)
    st.me = E.myhand("me", m, m["mine"], m["nail"], m["shirt"])
    st.den.dents([(A1[0], A1[1], yaw_to(A1, (0.55, -0.6)))], TRAIL)
    drop = bpy.data.materials.new("cl_sweat")
    drop.use_nodes = True
    q = drop.node_tree.nodes["Principled BSDF"].inputs
    q["Roughness"].default_value, q["Base Color"].default_value, q["Specular IOR Level"].default_value = 0.02, (0.34, 0.27, 0.22, 1), 1.0
    q["Coat Weight"].default_value, q["Coat Roughness"].default_value = 1.0, 0.01
    # a drop is a dark edge, a clear middle and one bright point, so it is painted as that
    N_ = drop.node_tree.nodes
    tc = N_.new("ShaderNodeTexCoord")
    def spot(way, a, b, va, vb):
        d, r = N_.new("ShaderNodeVectorMath"), N_.new("ShaderNodeMapRange")
        d.operation, r.interpolation_type = "DOT_PRODUCT", "SMOOTHSTEP"
        d.inputs[1].default_value = [c / math.hypot(*way) for c in way]
        for i, v in zip((1, 2, 3, 4), (a, b, va, vb)):
            r.inputs[i].default_value = v
        drop.node_tree.links.new(tc.outputs["Normal"], d.inputs[0])
        drop.node_tree.links.new(d.outputs["Value"], r.inputs[0])
        return r.outputs[0]
    drop.node_tree.links.new(spot((0, -1, 0.35), 0.35, 0.92, 0.62, 0.05), q["Alpha"])
    q["Emission Color"].default_value = (1.0, 0.93, 0.82, 1)
    lit = spot((-0.45, -0.80, 0.55), 0.950, 0.975, 0.0, 1.0)
    drop.node_tree.links.new(lit, q["Emission Strength"])
    top = N_.new("ShaderNodeMath")                             # the bright point itself is not see-through
    top.operation, top.use_clamp = "ADD", True
    drop.node_tree.links.new(q["Alpha"].links[0].from_socket, top.inputs[0])
    drop.node_tree.links.new(lit, top.inputs[1])
    drop.node_tree.links.new(top.outputs[0], q["Alpha"])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=20, radius=0.0046)
    st.bead = bpy.context.object
    st.bead.name = "c_bead"
    st.bead.data.materials.append(drop)
    st.bead.data.polygons.foreach_set("use_smooth", [True] * len(st.bead.data.polygons))
    st.side = [o for o in st.sets["den"] if o.name.startswith(("dn_table", "dn_tel", "dn_rec", "dn_cord"))]
    st.under = [(o, o.hide_render) for g in (st.girl, st.boy) for e in (g.root, *[x for a in g.arms for x in a], *[h.root for h in g.hands]) for o in N.fam(e)
                if o.type == "MESH" and o not in N.fam(g.head) and "neck" not in o.name]
    st.area = []
    for k in range(3):
        li = bpy.data.lights.new(f"fill{k}", "AREA")
        o = bpy.data.objects.new(f"fill{k}", li)
        o.visible_camera = o.visible_glossy = False
        sc.collection.objects.link(o)
        st.area.append(o)
    st.key = N.light(sc, "keyl", (0, 0, -400), (1.0, 0.60, 0.28), 0, 0.02)
    st.was, st.V = None, Vector
    st.W = BI.words("clown", ("k1",))
    sc.view_settings.exposure = 0.35
    sc.cycles.transparent_max_bounces = 32
    for q in bpy.data.materials:
        if q.name not in ("dn_shade", "dn_night", "dn_globe"):
            q.cycles.emission_sampling = "NONE"
    return sc


def yaw_to(a, b):
    """The yaw with which something at a looks at b."""
    return math.atan2(b[0] - a[0], -(b[1] - a[1]))


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def gaze(cl, to, lids=1.0, mouth=0.0, off=(0, 0)):
    """Its eyes go to a point in the world, wherever its head is turned."""
    H = cl.T @ cl.head.matrix_basis
    d = H.inverted() @ to - cl.hc
    y, p = math.degrees(math.atan2(d.x, -d.y)), -math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
    cl.look(max(-38, min(38, y)) + off[0], max(-24, min(24, p)) + off[1], lids, mouth)


def animate(st, f):
    import bengal as B
    import birch as BI
    import den as N
    from mathutils import Matrix, Vector
    T, t, m, cl = st.T, f["t"], st.m, st.cl
    tr, rot = Matrix.Translation, Matrix.Rotation
    S, C, PI, V3 = math.sin, math.cos, math.pi, Vector
    w, t0, t1 = shot(T, t)
    u = (t - t0) / (t1 - t0)
    CM = f["cam"]
    cam = CM.translation.copy()
    R3 = CM.to_3x3()
    place = "den" if w in DEN else "hall" if w in HALL else {"kitchen": "kitchen", "knob": "kitchen", "caught": "kitchen", "asleep": "kids", "wake": "kids"}.get(w, "street")
    if place != st.was:
        st.was = place
        for k, obs in st.sets.items():
            for o in obs:
                o.hide_render = k != place
        for k, tm in (("den", "den"), ("hall", "den")):
            pass
    for o in st.side:                                          # out of its way when it comes at you
        o.hide_render = w == "lunge" or place != "den"
    cl.colours(w in ("window", "back", "asleep"))
    for g in (st.girl, st.boy):
        g.hide()
    st.sheet.hide()
    st.bead.matrix_world = N.FAR
    st.den.pressed(w in ("turn", "dents"))
    for k in range(3):
        st.area[k].data.energy = 0
    st.key.data.energy = 0
    st.cam_o.data.dof.aperture_fstop = {"phone": 2.6, "back": 2.4, "knob": 4.0, "caught": 6.3, "shadow": 5.0, "asleep": 5.0, "outside": 4.0, "window": 4.0}.get(w, 3.2)
    # ---- the light
    out = place == "street"
    st.sky((0.050, 0.070, 0.135) if out else (0.010, 0.010, 0.016), (0.010, 0.016, 0.045) if out else (0.004, 0.004, 0.008), 1.0)
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 1.5 * out, (0.62, 0.74, 1.0), 0.03
    st.sun.matrix_world = V3((0.42, 0.72, -0.62)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    if place == "den":
        st.den.flicker(t, f["i"])
    # ---- where it stands
    k_ = cl.k
    br = 0.0
    pos, face_, kw, eye, mouth, lids = (0, 0, -400), None, {}, cam, 0.0, 1.16
    wall = V3((0.7, 0.2, 0))
    if w in ("far", "tv"):
        pos, face_, kw = (*A0, 0), (0.5, -1.0), dict(turn=0.0, nod=0.03)
    elif w in ("near", "wide", "face", "ask1", "throw", "phone"):
        pos, face_, kw = (*A1, 0), (0.55, -0.6), dict(nod=0.05)
        if w == "face":
            mouth = 0.45 * ease(t, T("staring+0.2"), T("c1-0.2"))
    elif w == "shadow":
        g = ease(t, T("we+0.30"), T("turn-0.45"))
        dn = 1 - ease(t, T("we-0.10"), T("we+0.65"))
        pos, face_ = (AW[0] - 0.75 * g, AW[1] + 2.0 * g, 0), (2.7, 0.3 + 3.0 * g)
        ph = 7.5 * g
        M0 = tr(V3(pos)) @ rot(yaw_to(pos, face_), 4, "Z")
        a, b = V3((0.265 * k_, -0.130 * k_, 1.405 * k_)), V3((0.300 * k_, -0.110 * k_, 0.800 * k_))
        up = B.grip(M0 @ b.lerp(a, dn), M0.to_3x3() @ V3((0.10, -0.25 * (1 - dn), -1 + 2.0 * dn)), M0.to_3x3() @ V3((-0.10, -1.0, 0.0)))
        kw = dict(hands=(None, up), sway=0.05 * S(ph * 2) * (0 < g < 1), feet=((-0.115, -0.010 + 0.16 * S(ph), 0.05 * max(0, C(ph)) * (g > 0), 0), (0.115, 0.010 - 0.16 * S(ph), 0.05 * max(0, -C(ph)) * (g > 0), 0)))
    elif place == "hall":
        pos, face_, kw = (*HB, 0), (HL + 0.10, 1.6), dict(nod=0.06)
        if w == "past":
            mouth = 0.55 * ease(t, T("blink-0.2"), T("d3-0.6"))
        if w == "hold":
            kw["tilt"] = 0.012 * S(t * 9) * ease(t, T("keep-0.2"), T("keep+0.5"))
    elif w == "knob":
        pos = (0, 0, -400)
    elif w == "caught":
        q = t - T("got2")
        rush = ease(q, 0.55, 1.45)
        pos, face_ = (KT + 0.03, 3.42 + 0.33 * rush, 0), (KT + 0.02, 5.5)
        kw, mouth = dict(lean=0.10 + 0.20 * rush, nod=-0.05 - 0.16 * rush, tilt=0.30 * ease(q, 0.30, 0.75)), 1.0
        M0 = tr(V3(pos)) @ rot(yaw_to(pos, face_), 4, "Z")
        hs = []
        for i, sd in enumerate((-1, 1)):
            a = (M0 @ V3((sd * 0.42, -0.30, 1.20))).lerp(cam + R3 @ V3((sd * 0.128, -0.170, -0.470)), rush)      # his right hand is on your left
            hs.append(B.grip(a, R3 @ V3((-sd * 0.12, 1.0, 0.20 + 0.30 * rush)), R3 @ V3((-0.25 * sd, -0.45, 1.0))))
        kw["hands"] = (hs[0], hs[1])
        kw["open_"] = 0.30
    elif w == "outside":
        pos, face_, kw = (OU + 0.09, 0.92, 0.30), (OU, -9), dict(nod=0.05, hands=(None, B.grip(V3((OU + 0.09 + 0.24 * k_, 0.92 - 0.17 * k_, 0.30 + 1.37 * k_)), V3((0.05, -0.05, 1.0)), V3((0, -1, 0)))))
    elif w in ("window", "back"):
        x, _, z = st.street.WIN
        pos, face_ = (OU + x - 0.13, 0.50, z - 1.02), (OU + 0.5, -9)
        wv = ease(t, T("k1_e+0.95"), T("k1_e+1.20")) * (w == "window")
        M0 = tr(V3(pos)) @ rot(yaw_to(pos, face_), 4, "Z")
        a = M0 @ V3((0.315, -0.20, 1.40))
        sw = 0.42 * S((t - T("k1_e+0.95")) * 6.2) * wv
        up = B.grip(a, M0.to_3x3() @ V3((0.05 + sw, -0.05, 1.0)), M0.to_3x3() @ V3((0, -1, 0)))
        kw = dict(nod=0.16, tilt=0.16 * ease(t, T("k1_e+0.60"), T("k1_e+1.5")), hands=(None, up))
    if w == "asleep":                                          # only the tip of a shoe, in the closet
        pos, face_, kw = (KD + 2.45, 1.20, 0), (KD - 1.0, 1.20), dict(hands=(None, None))
    covered = w in ("under", "lunge") or w == "throw" and t > T("throw+0.74")
    if pos[2] > -100:
        cl.stand(pos[0], pos[1], yaw_to(pos, face_), z=pos[2], **kw)
        gaze(cl, V3((*wall.xy, 1.4)) if w == "shadow" else V3(eye), lids, mouth)
    else:
        cl.stand(0, 0, z=-400)
    st.bead_on = None
    if w == "sweat":                                           # it is hard to stand this still
        q = ease(t, T("pretending-0.1"), T("looking-0.8"))
        z = 0.066 - 0.110 * q ** 1.5
        x = -0.060 - 0.004 * q
        F = cl.face.matrix_basis
        ok, p, n, _ = cl.face.closest_point_on_mesh(F.inverted() @ (cl.hc + V3((x, -0.090, z))))
        st.bead.matrix_world = cl.T @ cl.head.matrix_basis @ tr(F @ p + V3((0, -0.0012, 0))) @ Matrix.Diagonal((1, 0.75, 1.25 + 0.5 * q, 1))
    # ---- the sheet: one piece of cloth from the moment it leaves your hands
    if w in ("throw", "under", "lunge") and t > T("throw+0.10"):
        fr = (t - T("throw+0.10")) * 24
        if w == "lunge":
            fr = 104 + (t - T("got1")) * 24
        elif w == "under":
            fr = min(72, fr) if t < T("doing-0.30") else 72 + (t - T("doing-0.30")) * 24
            fr = min(103, fr)
        yw = yaw_to(A1, (0.55, -0.6))
        M0 = tr(V3((*A1, 0))) @ rot(yw, 4, "Z")
        st.sheet.set(M0, fr)
        if covered:                                            # only his shoes stay outside
            g = ease(fr, 107, 141)
            q = M0 @ V3((0, -1.40 * g, 0))
            ph = 9.0 * g
            cl.stand(q.x, q.y, yw, feet=N.FEET if g in (0, 1) else ((-0.115, -0.010 + 0.20 * S(ph), 0.09 * max(0, C(ph)), 0), (0.115, 0.010 - 0.20 * S(ph), 0.09 * max(0, -C(ph)), 0)))
    cl.only_shoes(w in ("throw", "under", "lunge") and covered)
    for o in st.hat:                                           # the cone would come through the cloth
        o.hide_render = w in ("under", "lunge") or w == "throw" and t > T("throw+0.44")
    # ---- the children
    for o, h in st.under:                                      # under a quilt there is no need for the rest of them
        o.hide_render = h or w == "asleep"
    if w == "asleep":
        for g, x, h in ((st.girl, 0.92, 0.10), (st.boy, -0.92, -0.35)):
            N.kid_pose(g, tr((KD + x, 3.00 - (g.head.location.z + 0.12 * g.big * 0.93) * g.k, 0.600)) @ rot(-PI / 2, 4, "X"), nod=0.04, head=h)
            N.kid_face(g, 0, 0, 0.0, 0.10)
    if w == "wake":
        a, b = V3((KD - 0.17, 1.16, 0)), V3((KD + 0.20, 1.20, 0))
        rub = S(t * 7.0) * 0.012
        ey = B.grip(b + V3((-0.095, -0.155, 0.80)) + V3((rub, 0, 0)), V3((0.62, -0.10, 0.75)), V3((0.1, 1, 0.1)))
        N.kid_pose(st.girl, tr(b) @ rot(-0.10, 4, "Z"), nod=0.02, tilt=0.08, hands=(ey, None))
        N.kid_pose(st.boy, tr(a) @ rot(0.12, 4, "Z"), nod=-0.18)
        N.kid_face(st.girl, 0, -4, 0.45, 0.0), N.kid_face(st.boy, 0, -8, 0.85, 0.0)
        st.girl.hands[0].set((0.8, 0.85, 0.9, 0.9), 0.5)
    if w == "outside":
        d = (t - t0) * 1.15
        for g, x, y, ph in ((st.girl, 0.24, -3.05, 0.0), (st.boy, -0.24, -3.35, 0.4)):
            N.kid_pose(g, tr((OU + x, y - d, 0.0 + 0.02)), nod=0.05, step=(d + ph) / g.k * 0.62)
            N.kid_face(g, 0, 0, 1.15, 0.0)
    if w == "back":
        q = ease(t, T("looks-0.25"), T("looks+0.55"))
        N.kid_pose(st.girl, tr((OU + 0.36, -6.75, 0.02)) @ rot(0.25 + 1.25 * q, 4, "Z"), nod=-0.10 * q, head=0.72 * q)
        N.kid_pose(st.boy, tr((OU - 0.10, -6.30, 0.02)) @ rot(0.10, 4, "Z"), nod=-0.06)
        N.kid_face(st.girl, 14 * q, -10 * q, 1.12, 0.0), N.kid_face(st.boy, 0, -4, 1.1, 0.0)
    # ---- your hand, and the receiver
    me, curl, thumb = None, [0.72, 0.76, 0.80, 0.84], 0.72
    if w in ("phone", "shadow", "turn"):
        lift = ease(t, T("b1-0.10"), T("call+0.05")) if w == "phone" else 1.0
        dn = ease(t, T("turn+0.05"), T("turn+0.9")) if w == "turn" else 0.0
        p = V3((0.105, -0.055 - 0.30 * (1 - lift) - 0.42 * dn, -0.40))
        X = tr(cam) @ R3.to_4x4() @ tr(p) @ rot(-0.35, 4, "Y") @ rot(-0.16, 4, "Z") @ Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).to_4x4()
        st.den.hang(X, t)
        me = X @ B.grip(V3((-0.070, -0.034, -0.030)), V3((0.92, -0.10, 0.30)), V3((0.12, 1.0, 0.0)))
        curl, thumb = [0.60, 0.64, 0.68, 0.72], 0.62
    elif place == "den":
        st.den.hang(None, t)
    if w == "knob":
        q = ease(t, t0 - 0.2, t0 + 0.35)
        at = V3((KT + 0.39, 4.935, 0.98))
        me = B.grip(at + V3((0.045, -0.100, -0.010)) + V3((0.05, -0.35, -0.20)) * (1 - q), V3((-0.42, 0.86, 0.22)), V3((-0.55, 0.45, -0.75)))
        curl, thumb = [0.60, 0.64, 0.68, 0.74], 0.55
        g = ease(t, T("eyes+0.30"), T("eyes+1.05"))            # and a white glove, over your shoulder
        cl.stand(KT - 0.53, 4.34, PI + 0.12, hands=(B.grip(V3((KT - 0.045 - 0.16 * (1 - g), 4.945 - 0.16 * (1 - g), 1.30 - 0.10 * (1 - g))), V3((0.16, 0.25 * (1 - g), 1.0)), V3((0, 1, 0.05))), None), nod=0.1, open_=0.12)
        gaze(cl, V3((KT + 0.3, 5.0, 1.2)), 1.0, 0.8)
    if me is None:
        st.me.root.matrix_world = N.FAR
    else:
        st.me.place(me)
        st.me.set(curl, thumb)
    # ---- fills
    if w in ("far", "near", "wide", "face", "ask1", "throw", "under", "lunge", "phone"):
        x, y = pos[:2] if pos[2] > -100 else A1
        fill(st, 0, (2.2, 0.3, 1.75), (x, y, 1.45), 0.7, 58 if w == "far" else 40, (0.66, 0.74, 1.0))
        fill(st, 1, (x - 0.9, y - 1.5, 2.2), (x, y, 1.5), 0.6, 15, (1.0, 0.70, 0.42))
        if w == "phone":
            fill(st, 2, tuple(cam + R3 @ V3((0.45, 0.35, 0.10))), tuple(cam + R3 @ V3((0.10, -0.05, -0.40))), 0.3, 4.0, (1.0, 0.72, 0.42))
    if w in ("turn", "dents"):
        fill(st, 0, (-1.7, 3.1, 0.62), (0.0, 1.4, 0.0), 0.25, 85, (1.0, 0.62, 0.30))
    if w == "shadow":
        st.key.location, st.key.data.energy = (-2.20, 3.46, 1.52), 620
    if place == "hall":
        fill(st, 0, (HL - 0.3, 2.2, 2.2), (*HB, 1.6), 0.7, 10, (0.80, 0.80, 1.0))
        if w == "stairs":
            fill(st, 1, (HL + 0.2, -1.6, 4.4), (HL, 0.8, 1.0), 0.6, 34, (0.62, 0.56, 1.0))
    st.kitchen.moonl.data.energy = 5 if w == "caught" else 26
    if w == "caught":
        fill(st, 0, (KT + 0.5, 4.8, 0.9), (KT, 3.6, 1.6), 0.4, 1.6, (0.50, 0.62, 1.0))
    if w in ("kitchen", "knob"):
        fill(st, 0, (KT + 1.1, 3.4, 2.2), (KT, 5.0, 1.0), 0.6, 13, (1.0, 0.70, 0.42))
    if place == "kids":
        fill(st, 0, (KD - 1.2, -0.6, 2.1), (KD + 0.6, 2.4, 0.5), 1.2, 46 if w == "asleep" else 9, (0.42, 0.50, 1.0))
        if w == "wake":
            fill(st, 1, (KD + 0.5, -0.7, 1.6), (KD, 1.2, 0.8), 0.7, 20, (1.0, 0.68, 0.42))
    if w == "back":
        fill(st, 0, (OU + 1.6, -8.6, 1.9), (OU, -6.6, 0.95), 1.0, 26, (0.62, 0.74, 1.0))
    if w == "window":
        x, _, z = st.street.WIN
        fill(st, 0, (OU + 0.9, -2.6, 4.2), (OU + x, 0.5, 4.5), 0.6, 26, (0.66, 0.74, 1.0))
        fill(st, 1, (OU + x + 0.02, 0.16, z + 0.30), (OU + x - 0.13, 0.50, z + 0.60), 0.12, 0.7, (0.92, 0.84, 1.0))


def focus(st, f):
    from mathutils import Vector
    T, t = st.T, f["t"]
    w, *_ = shot(T, t)
    c = f["cam"].translation
    D = lambda x, y, z: (Vector((x, y, z)) - c).length    # noqa: E731
    if w in ("far", "tv"):
        return D(*A0, 1.6)
    if w in ("near", "face", "ask1", "throw", "under"):
        return D(*A1, 1.65)
    if w == "wide":
        return D(*A1, 1.6)
    if w == "lunge":
        return max(0.7, D(*st.sheet.o.matrix_world.translation.xy, 1.4))
    if w == "phone":
        k = ease(t, T("cover+0.3"), T("cover+1.0"))
        return 0.42 * (1 - k) + D(*A1, 1.6) * k
    if w == "shadow":
        return 1.80
    if w in ("turn", "dents"):
        return D(*A1, 0.1)
    if w in HALL:
        return D(*HB, 1.68) - 0.08
    if w == "knob":
        return D(KT + 0.2, 4.93, 1.1)
    st.kitchen.moonl.data.energy = 5 if w == "caught" else 26
    if w == "caught":
        return max(0.35, D(KT + 0.02, 3.65, 1.62) - 0.05)
    if w == "asleep":
        return D(KD, 2.9, 0.6)
    if w == "wake":
        return D(KD, 1.1, 0.85)
    if w == "outside":
        return D(OU, -3.6, 0.9)
    if w == "back":
        return D(OU + 0.34, -6.5, 0.95)
    return D(OU + 1.6, 0.4, 4.3)


def movers(st):
    from den import fam
    mesh = lambda es: [o for e in es for o in fam(e) if o.type == "MESH" and not o.hide_render]    # noqa: E731
    cl = st.cl
    d = dict(clown=mesh([cl.root, *[x for a in cl.arms for x in a], *[x for g in cl.leg for x in g], *[h.root for h in cl.hands]]), me=mesh([st.me.root]), rec=mesh([st.den.rec]), sheet=[st.sheet.o])
    for k, g in (("girl", st.girl), ("boy", st.boy)):
        d[k] = mesh([g.root, *[x for a in g.arms for x in a], *[h.root for h in g.hands]])
    return d, ("dn_pile", "hl_pile", "st_grass", "dn_cord", "c_bead")


def bells(a, vol, last=3.4, rate=1.0):
    """His shoes, heard for so many seconds."""
    k = max(a.find("+"), a.find("-"))
    b, off = (a[:k], float(a[k:])) if k > 0 else (a, 0.0)
    return ("shoe_bells", a, f"{b}{off + last:+.2f}", vol, dict(loop=False, fade=0.25, fadein=0.01, rate=rate))


FAR_, NEAR = look((0.52, -0.66, 1.42), (-1.24, 3.1, 1.22), 40), look((0.55, -0.42, 1.42), (-0.58, 1.95, 1.42), 36)
ASK, DOOR = look((0.55, -0.62, 1.40), (-0.50, 1.95, 1.30), 34), look((HL + 0.02, 1.52, 1.72), (HL + 0.80, 4.1, 1.18), 30)
PH = (0.78, -0.35, 1.40)
EP = dict(
    slug="clown", look="den", build=build, animate=animate, focus=focus, movers=movers,
    pairs=[("girl", "boy"), ("boy", "girl"), ("me", "rec"), ("me", "clown"), ("clown", "me")],
    black=[("got1+1.60", "rw1"), ("got2+1.62", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.78", "rw2")],
    camera=[
        (0, *FAR_), ("swear-0.35", *look((0.40, -0.35, 1.44), (-1.26, 3.1, 1.36), 45)),
        ("swear-0.35", *look((0.52, -0.50, 1.34), (1.45, 3.2, 0.72), 34, "cut")), ("wasnt-0.22", *look((0.54, -0.40, 1.33), (1.45, 3.2, 0.70), 35)),
        ("wasnt-0.22", *NEAR, "cut"), ("a2-0.25", *look((0.47, -0.12, 1.45), (-0.60, 1.95, 1.52), 38)),
        ("a2-0.25", *look((1.55, -1.10, 1.22), (-0.05, 1.80, 1.06), 25, "cut")), ("kids-0.20", *look((1.45, -1.02, 1.22), (-0.05, 1.80, 1.06), 26)),
        ("kids-0.20", *look((KD - 0.66, -0.05, 1.58), (KD + 1.12, 1.62, 0.60), 20, "cut")), ("thing-0.45", *look((KD - 0.54, 0.06, 1.54), (KD + 1.16, 1.60, 0.60), 20)),
        ("thing-0.45", *look((-0.16, 0.98, 1.60), (-0.60, 1.90, 1.68), 46, "cut")), ("c1-0.15", *look((-0.27, 1.20, 1.63), (-0.60, 1.90, 1.70), 52)),
        ("c1-0.15", *ASK, "cut"), ("w1", *ASK), ("throw-0.10", *ASK),
        ("throw-0.10", *look((0.62, -0.75, 1.42), (-0.55, 1.95, 1.22), 31, "cut")), ("now-0.15", *look((0.60, -0.68, 1.42), (-0.55, 1.95, 1.22), 31)),
        ("now-0.15", *look((0.42, 0.10, 1.50), (-0.58, 1.95, 1.46), 38, "cut")), ("got1", *look((0.32, 0.26, 1.52), (-0.58, 1.95, 1.52), 41)),
        ("got1", *look((0.48, -0.55, 1.48), (-0.55, 1.95, 1.36), 32, "cut")), ("rw1", *look((0.50, -0.62, 1.48), (-0.55, 1.95, 1.42), 32)),
        ("rw1", "@c1", "cut"), ("b1-0.10", "@c1"),
        ("b1-0.10", *look(PH, (-0.10, 1.95, 1.34), 31, "cut")), ("quiet-0.75", *look((0.74, -0.27, 1.40), (-0.12, 1.95, 1.38), 33)),
        ("quiet-0.75", *look((0.62, 0.10, 1.42), (2.75, 0.30, 1.42), 27, "cut")), ("turn-0.30", *look((0.66, 0.10, 1.42), (2.75, 0.32, 1.44), 28)),
        ("turn-0.30", *look((0.66, 0.10, 1.42), (2.75, 0.32, 1.44), 28, "cut")), ("turn+0.05", *look((0.66, 0.10, 1.42), (2.70, 0.60, 1.40), 28)), ("turn+0.95", *look((0.60, -0.10, 1.42), (-0.62, 2.05, 1.10), 28)), ("corner+0.30", *look((0.52, 0.05, 1.42), (-0.62, 2.05, 1.05), 29)),
        ("corner+0.30", *look((0.92, 0.98, 1.42), (-0.46, 1.84, 0.02), 27, "cut")), ("b3-0.15", *look((0.90, 0.99, 1.40), (0.10, 1.48, 0.02), 27)),
        ("b3-0.15", *look((KD + 0.05, -0.62, 1.22), (KD + 0.03, 1.2, 0.80), 33, "cut")), ("bottom-0.55", *look((KD + 0.04, -0.50, 1.20), (KD + 0.03, 1.2, 0.80), 34)),
        ("bottom-0.55", *look((HL - 0.05, -0.75, 3.42), (HL + 0.12, 2.6, 0.55), 27, "cut")), ("there-0.30", *look((HL - 0.05, 0.35, 2.66), (HL + 0.45, 3.7, 0.75), 28)), ("right-0.10", *look((HL - 0.04, 0.85, 2.30), (HL + 0.72, 4.05, 1.22), 30)), ("c2-0.15", *look((HL - 0.03, 1.10, 2.12), (HL + 0.72, 4.05, 1.25), 31)),
        ("c2-0.15", *DOOR, "cut"), ("c2", *DOOR), ("w2", *DOOR), ("run-0.30", *DOOR),
        ("run-0.30", *look((KT + 0.02, -2.10, 1.42), (KT + 0.05, 5.0, 1.20), 23, "cut")), ("eyes-0.55", *look((KT + 0.05, 3.30, 1.42), (KT + 0.10, 5.0, 1.20), 25)),
        ("eyes-0.55", *look((KT + 0.20, 4.14, 1.42), (KT + 0.21, 5.0, 1.14), 23, "cut")), ("got2", *look((KT + 0.18, 4.17, 1.42), (KT + 0.18, 5.0, 1.15), 23)),
        ("got2", *look((KT + 0.10, 4.52, 1.52), (KT + 0.9, 4.2, 1.5), 31, "cut")), ("got2+0.32", *look((KT + 0.08, 4.55, 1.53), (KT + 0.02, 3.5, 1.60), 31)), ("rw2", *look((KT + 0.08, 4.62, 1.54), (KT + 0.02, 3.6, 1.60), 32)),
        ("rw2", "@c2", "cut"), ("d1-0.10", "@c2"),
        ("d1-0.10", *look((HL + 0.86, 3.38, 1.68), (HB[0] - 0.01, 4.0, 1.69), 50, "cut")), ("looking-0.75", *look((HL + 0.89, 3.46, 1.68), (HB[0] - 0.01, 4.0, 1.69), 54)),
        ("looking-0.75", *look((HL + 0.30, 2.15, 1.58), (HB[0] - 0.06, 4.0, 1.36), 36, "cut")), ("d2-0.15", *look((HL + 0.36, 2.35, 1.58), (HB[0] - 0.06, 4.0, 1.42), 37)),
        ("d2-0.15", *look((HL + 0.52, 3.02, 1.60), (HB[0], 4.0, 1.66), 36, "cut")), ("walk+0.9", *look((HL + 0.42, 3.30, 1.61), (HB[0], 4.0, 1.67), 38)), ("blink", *look((HL + 0.36, 3.56, 1.62), (HB[0], 4.0, 1.69), 42)), ("d3-0.20", *look((HL + 0.36, 3.74, 1.63), (HB[0], 4.0, 1.69), 46)),
        ("d3-0.20", *look((OU + 0.30, -9.6, 1.35), (OU + 0.25, 0, 2.75), 25, "cut")), ("looks-0.60", *look((OU + 0.28, -9.3, 1.32), (OU + 0.25, 0, 2.70), 25)),
        ("looks-0.60", *look((OU - 0.05, -8.15, 1.02), (OU + 0.42, -5.5, 1.22), 31, "cut")), ("k1-0.10", *look((OU - 0.02, -8.00, 1.00), (OU + 0.48, -5.5, 1.34), 32)),
        ("k1-0.10", *look((OU + 0.55, -7.2, 1.45), (OU + 1.50, 0, 3.85), 40, "cut")), ("k1_e+0.8", *look((OU + 0.62, -6.4, 1.55), (OU + 1.54, 0, 4.22), 66)), ("end", *look((OU + 0.72, -5.0, 1.80), (OU + 1.535, 0, 4.42), 128)),
    ],
    # a bell means it has moved
    mix=[
        ("tv_static", 0, "a2-0.25", 0.22, dict(fade=0.05, fadein=0.02)), ("tv_static", "swear-0.35", "wasnt-0.22", 0.26, dict(fade=0.04, fadein=0.04, start=2.0)), bells("swear+0.42", 0.50, 1.25),
        ("tv_static", "a2-0.25", "kids-0.20", 0.18, dict(fade=0.05, fadein=0.05, start=1.0)), ("suburb_night", "kids-0.20", "thing-0.45", 0.30, dict(fade=0.05, fadein=0.05)), bells("kids+0.95", 0.16, 0.6, 1.10),
        ("tv_static", "thing-0.45", "got1", 0.20, dict(fade=0.05, fadein=0.05, start=3.0)), ("sheet_throw", "throw-0.02", "throw+1.7", 0.95, dict(loop=False, fadein=0.01)), bells("doing-0.10", 0.55, 0.75),
        ("sheet_throw", "got1+0.28", "rw1", 0.80, dict(loop=False, fadein=0.01, rate=1.2)), ("shoe_bells", "got1+0.42", "got1+1.72", 1.15, dict(loop=False, fadein=0.01, rate=2.1)),
        ("tv_static", "b1-0.15", "quiet-0.75", 0.16, dict(fade=0.05, start=1.0)), ("phone_dial", "b1-0.05", "cover-0.1", 0.42, dict(loop=False, fade=0.5, fadein=0.02)), ("tv_static", "quiet-0.75", "turn-0.30", 0.11, dict(fade=0.05, fadein=0.05, start=2.0)),
        bells("we+0.45", 0.62, 1.6, 0.95), ("tv_static", "turn-0.30", "b3-0.15", 0.17, dict(fade=0.05, fadein=0.05, start=4.0)),
        ("suburb_night", "b3-0.15", "bottom-0.55", 0.30, dict(fade=0.05, fadein=0.05, start=2.0)), ("bare_steps", "bottom-0.55", "there-0.25", 0.55, dict(loop=False, fade=0.10, fadein=0.05)), ("kitchen_clock", "bottom-0.55", "run-0.30", 0.34, dict(fade=0.05, fadein=0.1)),
        ("child_run", "run-0.30", "eyes-0.55", 0.62, dict(loop=False, fade=0.10, fadein=0.03, rate=1.1)), ("latch_door", "eyes-0.50", "eyes+0.55", 0.55, dict(loop=False, fade=0.10, fadein=0.02, start=0.3)), bells("eyes+0.20", 0.60, 1.1),
        ("shoe_bells", "got2+0.40", "got2+1.72", 1.00, dict(loop=False, fadein=0.01, rate=1.8)),
        ("kitchen_clock", "d1-0.15", "d3-0.20", 0.36, dict(fade=0.05, start=3.0)), ("bare_steps", "walk+0.05", "d3-0.5", 0.38, dict(loop=False, fade=0.3, fadein=0.05, start=0.4)), ("home_door", "d2_e+0.55", "outside-0.1", 0.60, dict(loop=False, fade=0.2, fadein=0.03)),
        ("suburb_night", "d3-0.20", "end", 0.55, dict(fade=0.05, fadein=0.05)), ("porch_steps", "d3-0.15", "looks-0.70", 0.42, dict(loop=False, fade=0.3, fadein=0.05)), bells("k1_e+0.98", 0.42, 1.3, 0.90),
    ],
    sound=dict(drone=[(0, 0.8), ("swear", 0.3), ("wasnt-0.2", 1.3), ("a2", 0.4), ("kids", 0.35), ("thing", 0.9), ("staring", 1.4), ("c1", 0.9), ("w1", 0.4), ("now", 0.8), ("doing", 1.3), ("got1", 1.0), ("got1+0.4", 1.9), ("rw1", 0.1), ("b1", 0.4), ("cover", 0.6), ("quiet", 0.9),
                      ("p1", 0.6), ("we", 1.5), ("turn", 0.5), ("corner", 1.0), ("b3", 0.35), ("bottom", 0.7), ("there-0.2", 1.6), ("right", 1.1), ("c2", 0.9), ("w2", 0.8), ("eyes", 0.5), ("got2", 1.0), ("got2+0.3", 1.9), ("rw2", 0.1), ("d1", 0.8), ("looking", 0.6),
                      ("walk", 1.0), ("blink", 1.4), ("d3", 0.25), ("outside", 0.3), ("looks", 0.6), ("k1", 0.5), ("k1_e+0.8", 1.5), ("end", 1.2)],
               booms=[("wasnt-0.22", 0.55), ("doing+0.1", 0.34), ("we+0.10", 0.60), ("corner-0.1", 0.40), ("there-0.10", 0.62), ("eyes+0.95", 0.45), ("blink+0.1", 0.30), ("k1_e+0.75", 0.55)], heart=[("c1", "c1_e"), ("c2", "c2_e"), ("walk", "d2_e+1.1")], sting=[]),
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="COVER IT UP", b="CALL THE PARENTS", wrong="a", rewind="rw1", again="b1-0.15"),
             dict(id="c2", title="WHAT DO YOU DO?", a="RUN OUT THE BACK", b="WALK RIGHT PAST IT", wrong="a", rewind="rw2", again="d1-0.15")],
    say=[
        dict(id="a1", text="There's a life-size clown statue in this house. And you could swear... it wasn't that close before.", pre=0.35, post=0.55, marks={"clown": "clown", "swear": "swear", "wasnt": "wasn't", "close": "close"}),
        dict(id="a2", text="You're babysitting. The kids are asleep upstairs. And that thing won't stop staring.", post=1.0, marks={"kids": "kids", "thing": "thing", "staring": "staring"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You throw a sheet over it. And now... you can't see what it's doing.", post=0.6, marks={"throw": "throw", "now": "now", "doing": "doing"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="So you call their dad, and you ask if you can cover up the clown. He goes very quiet.", pre=1.7, post=0.9, marks={"call": "call", "cover": "cover", "quiet": "quiet"}),
        dict(id="p1", text="Get the kids, and get out. We don't have a clown.", voice="dad", post=0.9, marks={"out": "out", "we": "we"}),
        dict(id="b2", text="You turn around. And the corner is empty.", post=0.9, marks={"turn": "turn", "corner": "corner"}),
        dict(id="b3", text="You get the kids out of bed. But at the bottom of the stairs... there it is. Right next to the front door.", post=1.3, marks={"bed": "bed", "bottom": "bottom", "there": "there", "right": "right"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You run for the back door. And you take your eyes off it.", post=0.5, marks={"run": "run", "eyes": "eyes"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="It's pretending to be a statue. So as long as you're looking... it has to keep pretending.", pre=1.7, post=0.7, marks={"pretending": "pretending", "looking": "looking", "keep": "keep"}),
        dict(id="d2", text="You walk right past it. And you don't blink.", post=1.6, marks={"walk": "walk", "blink": "blink"}),
        dict(id="d3", text="You all make it outside. And then the little one looks back at the house.", post=0.7, marks={"outside": "outside", "looks": "looks"}),
        dict(id="k1", text="What about the other one?", voice="kid", post=3.0, marks={"other": "other"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

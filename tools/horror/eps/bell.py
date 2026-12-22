"""Nightmare Minutes EP08: The Bell on the Mountain. Decision video, no gore.
Folklore (docs/horror/SLATE.md, story 08): the dead led home at night, in a line, with a warning bell; the inn where the one who holds
his breath lives; the board at the door that keeps them out. Seven on the road, six at the inn: ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

X, X2 = 200.0, 220.0                      # your room, the room next door; the mountain road stands at the origin
VY, LANE = 2.2, -0.35                     # where you stand on the road; the line's lane, left of the middle
G = 0.62                                  # one hop
AIR = 0.42                                # seconds off the ground
P = 1.06
MIST = (0.062, 0.021, 0.015)

# when every pair of feet hits the ground. The sound uses the same list.
A_ = [f"a1-{0.90 - 0.45 - P * k:.2f}" if 0.45 + P * k < 0.9 else f"a1+{0.45 + P * k - 0.90:.2f}" for k in range(5)]
C_ = [f"a3+{0.55 + P * k:.2f}" for k in range(5)]
D_ = ["hop", f"hop+{P}"]
E_ = [f"q1+{0.50 + P * k:.2f}" for k in range(4)] + [f"b1+{0.30 + P * k:.2f}" for k in range(3)]
F_ = ["w1+0.35", "last", "back-0.02"]
G_ = [f"n5-{0.15 + P * k:.2f}" for k in (4, 3, 2, 1, 0)] + ["n6-0.15", "n7-0.15", f"n7+{P - 0.15:.2f}"]
# the one in your room: (landing, x, y, heading); heading 0 looks at the bed's wall, 90 to the right
ROOM = [("b3", 0.90, 3.15, 0), ("b4+0.25", 0.90, 2.36, 0), ("b4+1.10", 0.70, 1.50, -20), ("q2+0.15", 0.0, 0.86, -10), ("q2+1.05", -0.80, 0.16, 23)]
RUN = [("w2+0.45", -0.10, 0.92, 95), ("got2+0.10", 0.76, 1.62, 0), ("got2+1.05", 0.76, 1.08, 0)]
STAY = [("d1+0.30", -1.24, -0.22, 40), ("d1+0.98", -1.34, -1.20, 61)]
AWAY = [("d2+0.60", -1.30, -0.22, 178), ("d2+1.35", -1.27, 0.72, 180), ("d2+2.10", -1.33, 1.45, 180), ("d2+2.85", -1.46, 2.02, 21)]
LAST = [("end-1.20", -0.30, 0.18, 10)]


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def hops(t, land):
    """(hops done, how far off the ground 0..1, seconds since the last landing)"""
    i = sum(q <= t for q in land)
    age = t - land[i - 1] if i else 9.0
    if i < len(land) and t > land[i] - AIR:
        u = (t - land[i] + AIR) / AIR
        return i + u, 4 * u * (1 - u), age
    return float(i), 0.0, age


def shake(air, age, k=1.0):
    """What a stiff body does when it lands: it rocks once and stands. (tilt in degrees, swing of the paper)"""
    r = math.exp(-age * 6.5)
    return k * (3.4 * r * math.cos(age * 15) + 2.5 * air), -(0.05 + 0.20 * air + 0.22 * math.exp(-age * 3.6) * abs(math.cos(age * 7.5)))


def rock(deg):
    """A stiff body tips over its toes or its heels, never through the ground."""
    from mathutils import Matrix
    y = -0.175 if deg > 0 else 0.085
    return Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.radians(deg), 4, "X") @ Matrix.Translation((0, -y, 0))


def build(st):
    import bpy
    from mathutils import Matrix, Vector
    import hunan as U
    import marsh as M
    import nstage
    import village as V
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    U.fist(None, None)
    nt = sc.world.node_tree
    bg = nt.nodes["Background"]
    tc, sx, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sx.inputs[0]), nt.links.new(sx.outputs["Z"], rp.inputs[0]), nt.links.new(rp.outputs[0], bg.inputs["Color"])
    e = rp.color_ramp.elements
    e[0].position, e[1].position = 0.02, 0.75
    e[0].color, e[1].color = (*MIST, 1), (0.013, 0.007, 0.010, 1)
    st.bg = bg.inputs["Strength"]
    st.glare = M.glare("moondisc", 0.021, 0.26)
    U.land(random.Random(31), sc, MIST)
    m = U.mats()
    st.w7 = U.Walker(sc, m, torn=True, live=True)
    st.w1 = U.Walker(sc, m)
    st.w1.pose(Matrix(), arms=0.10)
    st.w7.pose(Matrix.Translation((0, -300, 0)))
    r = random.Random(8)
    st.line = [st.w1] + [U.Copy(st.w1, r.uniform(0.94, 1.05)) for _ in range(5)]
    st.priest = U.Priest(sc, m)
    st.ch = V.Chochin(sc)
    st.ch.b.inputs["Emission Color"].default_value = (1.0, 0.085, 0.018, 1)
    st.ch.b.inputs["Base Color"].default_value = (0.30, 0.030, 0.018, 1)
    for o in st.ch.parts:
        o.visible_shadow = False
    for o in list(bpy.data.objects):                            # the stick of the other story
        if o.name.startswith(("ch_stick", "stick")):
            o.location.y = -300
    li = bpy.data.lights.new("lantern", "POINT")
    li.color, li.shadow_soft_size, li.energy = (1.0, 0.150, 0.040), 0.07, 0
    st.ln, st.lno = li, bpy.data.objects.new("lantern", li)
    sc.collection.objects.link(st.lno)
    st.halo = U.halo("halo", (1.0, 0.115, 0.035))
    st.room = U.rooms(X, X2, random.Random(4), sc)
    fi = bpy.data.lights.new("facefill", "AREA")                # a little of the candle or the moon that finds a face
    fi.size, fi.energy = 0.6, 0
    st.fi, st.fio = fi, bpy.data.objects.new("facefill", fi)
    st.fio.visible_camera = False
    sc.collection.objects.link(st.fio)
    st.hands = []
    for q in (-1, 1):
        g = U.H.empty("myfist")
        U.fist(g, (0.33, 0.215, 0.15), sleeve=True)
        st.hands.append((q, g))
    sc.view_settings.exposure = 1.0
    st.cam_o.data.dof.use_dof = True
    st.cam_o.data.dof.aperture_fstop = 3.2
    return sc


def segment(T, t):
    """Which stretch of the walk we are in: (name, landings, where the first one stands before the first landing)."""
    if t < T("way-0.35"):
        return "A", A_, 7.9
    if t < T("a3-0.10"):
        return "B", [], 17.6
    if t < T("legs-0.35"):
        return "C", C_, 5.2
    if t < T("q1-0.15"):
        return "D", D_, 4.3
    if t < T("w1") or T("rw1_e") <= t < T("rock"):
        return "E", E_, 15.9
    if t < T("rw1"):
        return "F", F_, VY - 0.36 + 2 * G - 6 * G
    if t < T("b2-0.20"):
        return "G", G_, VY + G
    return "R", [], 0


def step(st, t, path, start):
    """The one in the room, hop by hop: place, heading, height, seconds since landing."""
    T = st.T
    x, y, h = start
    age = 9.0
    for q, a, b, c in path:
        L = T(q)
        if t >= L:
            x, y, h, age = a, b, c, t - L
            continue
        if t > L - AIR:
            u = (t - L + AIR) / AIR
            return x + (a - x) * u, y + (b - y) * u, h + (c - h) * ease(u, 0, 1), 4 * u * (1 - u), age
        break
    return x, y, h, 0.0, age


def animate(st, f):
    from mathutils import Matrix, Vector
    T, t, tau = st.T, f["t"], f["tau"]
    R4 = Matrix.Rotation
    away = Matrix.Translation((0, -300, 0))
    seg, land, s0 = segment(T, t)
    out = seg != "R"
    cam = Vector(f["pos"])
    st.bg.default_value = 1.0 if out else 0.0
    import hunan as U
    # ---- moon
    d = Vector((1.0, -0.10, -0.215)) if seg in ("F", "G") else Vector((1.0, -0.42, -0.42))
    st.sun.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = ((3.0 if seg == "G" else 1.5) if out else 0), (1.0, 0.80, 0.68), 0.010
    st.glare(cam, Vector((-1.0, 0.95, 0.44)), on=0.5 if out else 0.0, warm=0.55)
    # ---- the line on the road
    lamp = None
    fl = 0.90 + 0.06 * math.sin(tau * 11) + 0.05 * math.sin(tau * 7.3 + 1)
    w7 = None
    if out:
        L = [T(q) for q in land]
        n, air, age = hops(t, L)
        tilt, sw = shake(air, age)
        for j, w in enumerate(st.line):
            s = s0 + (j - n) * G
            x, y, h = U.on_road(s, LANE + (0.42 if seg == "A" else 0))
            e = 0.92 + 0.08 * math.sin(j * 5.1)
            w.pose(Matrix.Translation((x, y, U.ROAD + 0.010 + 0.150 * air * e)) @ R4(math.radians(h), 4, "Z") @ rock(tilt * e), nod=0.03 * math.sin(j * 2.2), turn=0.05 * math.sin(j * 3.7), swing=sw * e, **({"arms": 0.10} if j == 0 else {}))
        # the seventh: always last, and once it does not follow
        n7, a7, g7 = n, air, age
        if seg in ("F", "G"):
            n7, a7, g7 = hops(t, L[:2] if seg == "F" else L[:7])
        x, y, h = U.on_road(s0 + (6 - n7) * G, LANE + (0.42 if seg == "A" else 0))
        tl, sw = shake(a7, g7)
        k7 = dict(turn=0.0, nod=0.0, arms=0.10, swing=sw, yaw=0.0)
        z = 0.150 * a7
        if seg == "F":
            k7["turn"] = math.radians(108) * ease(t, T("back-0.30"), T("back+0.55"))
            k7["yaw"] = 0.45 * ease(t, T("back"), T("back+0.7"))
            u = min(1.0, max(0.0, (t - T("got1+0.25")) / 0.34))
            q = ease(t, T("got1+0.20"), T("got1+0.50"))
            x, y, h = x + (0.30 - x) * u, y + (VY - 0.04 - y) * u, h + 100 * q
            k7["turn"] *= 1 - 0.93 * q
            z += 0.10 * 4 * u * (1 - u)
            k7["arms"], k7["swing"], k7["lift"] = 0.10 + 0.90 * q, sw - 0.10 * q, 0.25 * q
            tl += 5 * q
        elif seg == "G":                                        # it waits behind you: its shadow turns its head
            k7["turn"] = 1.5 * ease(t, T("n7+0.55"), T("n7+1.35"))
        w7 = (Matrix.Translation((x, y, U.ROAD + 0.010 + z)) @ R4(math.radians(h), 4, "Z") @ rock(tl), k7)
        # the priest walks, he does not hop
        if seg == "D":
            pm = None
        else:
            pr = (t - (L[0] if L else 0)) / P + 0.6
            if seg == "E":                                       # frozen at the choice, then on
                pr = (min(t, T("c1")) - L[0]) / P + 0.6 + (max(0, t - T("rw1_e+1.5")) / P if t > T("rw1_e") else 0)
            if seg == "B":
                pr = 0.0
            s = s0 - 1.15 - G * pr
            x, y, h = U.on_road(s, LANE + (-0.20 if seg == "A" else 0.02))
            pm = Matrix.Translation((x, y, U.ROAD + 0.012 + 0.012 * abs(math.sin(pr * G / 0.42 * math.pi)))) @ R4(math.radians(h), 4, "Z")
            ph = pr * G
    else:
        for w in st.line:
            w.pose(away)
        pm, ph = None, 0
        if T("next-0.15") <= t < T("b3-0.35") or T("d4-0.15") <= t < T("d5-0.35"):
            for j, w in enumerate(st.line):
                w.pose(Matrix.Translation((X2 - 1.52 + 0.605 * j, 2.15, 0)) @ R4(math.radians(2.5 * math.sin(j * 4.0)), 4, "Z"), nod=0.10 + 0.05 * math.sin(j * 2.2), turn=0.10 * math.sin(j * 3.7), swing=-0.02 - 0.02 * math.sin(tau * 1.3 + j), **({"arms": 0.0} if j == 0 else {}))
            if t < T("b3-0.35"):
                px, py, h = X2 + 1.15 - 0.25 * ease(t, T("next"), T("b2_e+0.5")), 0.45, 195
                ph = 0
            else:                                               # he stops in front of each one
                q = [("d4-0.2", 2.2), ("four-0.45", 3.0), ("six-1.05", 4.0), ("six-0.35", 5.0)]
                v = q[0][1]
                for a, b in q[1:]:
                    v += (b - v) * ease(t, T(a), T(a) + 0.42)
                px, py, h = X2 - 1.52 + 0.605 * v - 0.74, 0.78, 172
                ph = v * 0.605
            pm = Matrix.Translation((px, py, 0.0)) @ R4(math.radians(h), 4, "Z")
    if pm is not None:
        b = 0.0
        for q in BELLS:
            a = t - T(q)
            if 0 <= a < 2.2:
                b += math.sin(a * 13) * math.exp(-a * 2.6)
        tip = st.priest.pose(pm, step=ph if out else ph * 0.7, ring_=b, turn=0.0, nod=0.12 if not out else 0.0)
        sq = 0.06 * math.sin(tau * 2.6) + 0.03 * math.sin(tau * 4.1)
        st.ch.o.matrix_world = Matrix.Translation(tip) @ R4(sq, 4, "X") @ R4(0.6 * sq, 4, "Y") @ Matrix.Scale(1.25, 4)
        lamp = st.ch.o.matrix_world @ Vector((0, 0, -0.17))
        lamp = Vector(lamp)
    else:
        st.priest.pose(away)
        st.ch.o.matrix_world = away
    st.ch.k.inputs[1].default_value = (5.0 if out else 3.2) * fl
    if lamp is not None:
        far = (lamp - cam).length
        near = ease(t, T("rock"), T("rock+0.9")) if seg == "G" else 1.0
        st.ln.energy = (48 if seg == "A" else 62 if out else 38) * fl * near * (1.5 if seg in ("B", "E") else 0.75 if seg == "G" else 1.0)
        st.lno.location = lamp
        st.halo(lamp, cam, 2.6 if out else 1.0, (0.10 + 0.022 * min(far, 14)) * fl if out else 0.07 * fl)
    else:
        st.ln.energy = 0
        st.halo(Vector((0, -300, 0)), cam, 1.0, 0.0)
        if seg == "D":                                          # the lantern is just out of the picture
            st.ln.energy, st.lno.location = 60 * fl, Vector((0.35, 3.55, 1.25))
    # ---- the inn
    rm = st.room
    green = 0.0
    if not out:
        green = ease(t, T("green-0.10"), T("green+0.35"))
        if t >= T("d2"):
            green = 1 - 0.60 * ease(t, T("d2+0.3"), T("d2+2.6"))
        if t >= T("d5-0.35"):
            green = 0.40 + 0.60 * ease(t, T("seven-0.05"), T("seven+0.55"))
    r = random.Random(int(t * 24))
    jit = (0.93 + 0.07 * r.random()) * (1 + 0.05 * math.sin(tau * 9) + 0.04 * math.sin(tau * 5.3))
    calm = T("now") <= t < T("d2")                              # nobody breathes: the flame stands straight
    if green > 0.6 and not calm and not out:
        jit *= 0.86 + 0.18 * r.random()
    col = lambda a, b: tuple(p + (q - p) * green for p, q in zip(a, b))    # noqa: E731
    on = 0.0 if out or T("next-0.15") <= t < T("b3-0.35") or T("d4-0.15") <= t < T("d5-0.35") else 1.0
    flare = math.exp(-((t - T("green+0.12")) / 0.16) ** 2) if not out else 0
    rm["candle"].energy, rm["candle"].color = (17 + 9 * flare) * on * jit, col((1.0, 0.55, 0.22), (0.20, 1.0, 0.42))
    c = (*col((1.0, 0.55, 0.18), (0.16, 1.0, 0.40)), 1)
    rm["flamem"].inputs["Emission Color"].default_value = c
    h = 1.0 + 0.55 * green + 0.8 * flare
    rm["flame"].scale = (1, 1, h * (1 if calm else 0.94 + 0.10 * r.random()))
    rm["flame"].rotation_euler = (0, 0, 0) if calm else (0.10 * math.sin(tau * 6.1) * (0.4 + green), 0.12 * math.sin(tau * 4.3) * (0.4 + green), 0)
    rm["win"].energy = 7.0 * on
    rm["fill"].energy, rm["fill"].color = 15.0 * on, col((0.90, 0.60, 0.45), (0.40, 0.70, 0.50))
    rm["fill2"].energy = 0.0 if out or on else 40.0
    op = 0.0
    if not out and T("one-0.35") <= t < T("d3-0.40"):
        op = ease(t, T("one-0.25"), T("one+1.35"))
    rm["corr"].energy = 26.0 * op if on else 0.0
    rm["door"].rotation_euler.z = math.radians(87) * op
    # the board: against the wall, then in its slots
    lean = Matrix.Translation((X + 0.02, 2.355, 0.585)) @ R4(math.radians(-6), 4, "X") @ R4(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -0.215))
    drop = T("wedge+0.55")
    if out or t < T("d3-0.40"):
        rm["board"].matrix_world = lean
    else:
        u = max(0.0, min(1.0, (t - drop + 0.26) / 0.26))
        z = 0.52 * (1 - u * u) if t < drop else 0.012 * math.exp(-(t - drop) * 14) * abs(math.sin((t - drop) * 30))
        z += 0.05 * (1 - ease(t, T("d3-0.4"), T("wedge+0.25")))
        rm["board"].matrix_world = Matrix.Translation((X + 0.90, 2.385, z))
    for q, g in st.hands:
        if not out and T("d3-0.40") <= t < T("wedge+2.0"):
            back = ease(t, drop + 0.12, drop + 0.75)
            F = Matrix(((q, 0, 0), (0, -0.52, 0.85), (0, -0.85, -0.52))).to_4x4()
            g.matrix_world = Matrix.Translation((X + 0.90 + q * 0.27, 2.385 - 0.55 * back, rm["board"].matrix_world.translation.z + 0.452 + 0.50 * back)) @ F
        else:
            g.matrix_world = away
    if not out:
        at = None
        k7 = dict(arms=0.08, turn=0.0, nod=0.05)
        ln_ = 0.0
        if T("b3") <= t < T("w2"):
            at = step(st, t, ROOM, (0.90, 3.15, 0))
        elif T("w2") <= t < T("rw2"):
            at = step(st, t, RUN, (-0.80, 0.16, 23))
            q = ease(t, T("got2-0.25"), T("got2+0.55"))
            k7.update(arms=0.08 + 0.92 * q, lift=0.35 * q)
            ln_ = 6 * q
        elif T("rw2_e") <= t < T("d2"):
            at = step(st, t, STAY, (-0.80, 0.16, 23))
            q = ease(t, T("d1+1.05"), T("now")) - ease(t, T("still_e-0.75"), T("still_e-0.05"))
            q += 0.17 * ease(t, T("still+2.0"), T("still+3.6")) * (1 - ease(t, T("still_e-0.75"), T("still_e-0.05")))
            ln_ = 27 * q
            br = max(0.0, math.sin((t - T("d1")) * 2.9)) * (1 - ease(t, T("now-0.05"), T("now+0.35")))    # your breath moves the paper
            k7.update(nod=0.05 + 0.22 * q, lift=0.75 * br * q, wave=0.7 * br * math.sin(t * 23) * q, yaw=0.12 * q, turn=0.10 * q)
        elif T("d2") <= t:
            at = step(st, t, AWAY + LAST, (-1.34, -1.20, 61))
            if t >= T("d5"):
                k7.update(nod=0.02, arms=0.08 + 0.92 * ease(t, T("end-1.60"), T("end-1.20")), swing=-0.05 - 0.05 * math.sin(tau * 1.5), yaw=0.30 * ease(t, T("seven"), T("seven+1.2")))
        if at and on:
            x, y, h, air, age = at
            tl, sw = shake(air, age)
            k7.setdefault("swing", sw * (0.35 if ln_ > 3 else 1))
            w7 = (Matrix.Translation((X + x, y, 0.004 + 0.125 * air)) @ R4(math.radians(h), 4, "Z") @ rock(tl + ln_), k7)
    if w7:
        st.w7.pose(w7[0], **w7[1])
    else:
        st.w7.pose(away)
    # ---- the small light that finds a face
    st.fi.energy = 0
    if w7 and (seg == "F" or not out and (T("b4") <= t < T("d2") or t >= T("seven-0.3"))):
        head = w7[0] @ Vector((0, -0.05, 1.55))
        p = cam + Vector((0.10, 0, 0.35)) if seg == "F" else Vector((X + 0.85, -0.95, 1.10))
        if not out and t >= T("seven-0.3"):
            p = Vector((X - 0.30, 0.30, 0.90)).lerp(Vector((X + 0.60, -1.00, 1.25)), ease(t, T("end-1.62"), T("end-1.45")))
        st.fi.energy = (9.0 if seg == "F" else 5.0 if t < T("d1") else 3.6 if t < T("d2") else 8.0 * ease(t, T("seven-0.05"), T("seven+0.6")))
        st.fi.color = (1.0, 0.62, 0.45) if out else col((1.0, 0.60, 0.32), (0.30, 1.0, 0.52))
        st.fio.matrix_world = Matrix.Translation(p) @ (head - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    if not out and T("d3-0.40") <= t < T("d4-0.15"):             # enough to see your hands and the board
        p, head = Vector((X + 0.10, 0.55, 1.75)), Vector((X + 0.90, 2.40, 0.55))
        st.fi.energy, st.fi.color = 11.0, col((1.0, 0.62, 0.32), (0.40, 1.0, 0.55))
        st.fio.matrix_world = Matrix.Translation(p) @ (head - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    if seg == "A":                                              # the moon side of the ones who follow
        p, head = Vector((1.05, 3.2, 2.3)), Vector((0.2, 8.0, 1.3))
        st.fi.energy, st.fi.color = 34.0, (1.0, 0.66, 0.52)
        st.fio.matrix_world = Matrix.Translation(p) @ (head - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = (1.7 if T("a2-0.15") <= t < T("a3-0.10") else 0.9) if out else 1.25


def focus(st, f):
    T, t = st.T, f["t"]
    from mathutils import Vector
    c = Vector(f["pos"])
    if t < T("way-0.35"):
        return 3.6
    if t < T("a3-0.10"):
        return 14.0
    if t < T("legs-0.35"):
        return 1.9
    if t < T("q1-0.15"):
        return 1.9
    if t < T("w1") or T("rw1_e") <= t < T("b1+1.2"):
        return 11.0
    if t < T("rw1"):
        return 1.15 - 0.45 * ease(t, T("got1+0.2"), T("got1+0.5"))
    if t < T("b2-0.2"):
        return 0.75
    if t < T("next-0.15"):
        return 3.2
    if t < T("b3-0.35"):
        return 2.4
    if t < T("one-0.15"):
        return 1.15
    if t < T("w2"):
        return 3.6 - 1.4 * ease(t, T("b4+1"), T("q2+1"))
    if t < T("rw2"):
        return 1.4
    if t < T("d1+1.0"):
        return 2.1
    if t < T("d2"):
        return 0.95
    if t < T("stop-0.6"):
        return 1.3
    if t < T("d3-0.40"):
        return 4.2
    if t < T("d4-0.15"):
        return 1.6
    if t < T("d5-0.35"):
        return 2.9
    return 4.4 - 0.2 * ease(t, T("road"), T("seven")) - 1.9 * ease(t, T("end-1.62"), T("end-1.2"))


def movers(st):
    import bpy
    d = {f"line{j + 1}": [o for o in (w.all() if j == 0 else w.parts)] for j, w in enumerate(st.line)}
    d["seventh"] = st.w7.all()
    d["priest"] = st.priest.all()
    return d, ("j_", "p_", "g_", "ch_", "halo", "fist", "sleeve", "myfist", "moondisc", "cliffgrass", "clifffern", "gorgebamboo", "karst", "i_flameo", "Plane", "Cube", "slope", "i_door", "i_board")


BELLS = ["a1-0.80", "a1+1.70", "a1+3.90", "a2+1.0", "a3+0.9", "a3+3.2", "hop-0.75", "q1+0.3", "q1+2.45", "w1+0.2", "b1+0.1", "b1+2.2", "count-0.1", "n5-1.5", "n5+0.9", "n6+1.2"]
W, Q = X + 0.0, X2
EP = dict(
    slug="bell", look="cinnabar", build=build, animate=animate, focus=focus, movers=movers, black_from="end-0.85",
    black=[("got1+0.66", "rw1"), ("got2+1.06", "rw2")], mute=[("got1+0.9", "rw1"), ("got2+1.35", "rw2")],
    camera=[
        # they come
        (0, *look((0.98, 2.75, 2.12), (0.02, 7.0, 1.34), 31)), ("way-0.35", *look((0.98, 1.90, 2.05), (0.02, 5.4, 1.36), 31)),
        ("way-0.35", *look((0.55, 1.2, 1.62), (0.75, 12.0, 1.75), 30, "cut")), ("a2-0.15", *look((0.55, 1.7, 1.62), (0.75, 12.0, 1.80), 32)),
        ("a2-0.15", *look((-0.10, 3.0, 1.70), (-9.0, 13.0, 5.2), 21, "cut")), ("a3-0.10", *look((-0.32, 3.5, 1.72), (-10.5, 11.6, 5.8), 22)),
        ("a3-0.10", *look((-2.15, 2.9, 1.42), (-0.15, 3.3, 1.36), 24, "cut")), ("legs-0.35", *look((-2.05, 4.9, 1.46), (-0.15, 5.5, 1.44), 26)),
        ("legs-0.35", *look((0.66, 2.45, 0.34), (-0.15, 4.65, 0.27), 50, "cut")), ("q1-0.15", *look((0.62, 2.30, 0.32), (-0.15, 4.10, 0.25), 48)),
        ("q1-0.15", *look((0.62, VY - 0.4, 1.62), (0.45, 13.0, 1.45), 44, "cut")), ("c1", *look((0.66, VY, 1.62), (0.34, 13.0, 1.30), 56)),
        # wrong: look
        ("w1", *look((1.02, VY + 0.05, 1.52), (-0.15, VY + 0.55, 1.45), 23, "cut")), ("last", *look((1.03, VY + 0.05, 1.52), (-0.15, VY - 0.10, 1.48), 24)), ("back+0.5", *look((1.02, VY + 0.05, 1.53), (-0.15, VY - 0.40, 1.54), 29)),
        ("got1+0.25", *look((1.00, VY + 0.05, 1.53), (-0.15, VY - 0.40, 1.55), 32)), ("got1+0.55", *look((1.10, VY + 0.06, 1.50), (0.30, VY - 0.05, 1.52), 24)), ("rw1", *look((1.11, VY + 0.06, 1.50), (0.30, VY - 0.05, 1.52), 24)),
        # right: face the rock
        ("rw1_e+1.5", "@c1"), ("b1+1.5", *look((0.66, VY, 1.60), (0.34, 13.0, 1.30), 40)), ("rock-0.10", *look((0.50, VY - 0.10, 1.50), (1.50, VY + 0.16, 1.40), 19)),
        ("n5", *look((0.48, VY - 0.10, 1.50), (1.50, VY + 0.02, 1.41), 19)), ("n7", *look((0.49, VY - 0.10, 1.50), (1.50, VY - 0.10, 1.41), 19)), ("b2-0.20", *look((0.51, VY - 0.10, 1.50), (1.50, VY - 0.12, 1.42), 20)),
        # the inn
        ("b2-0.20", *look((W + 1.30, 1.75, 1.62), (W + 0.10, -1.45, 0.62), 22, "cut")), ("next-0.15", *look((W + 1.10, 1.45, 1.58), (W + 0.15, -1.45, 0.66), 23)),
        ("next-0.15", *look((Q - 1.70, -0.75, 1.50), (Q - 0.22, 2.15, 1.22), 18, "cut")), ("b3-0.35", *look((Q - 1.48, -1.25, 1.52), (Q - 0.10, 2.15, 1.24), 19)),
        ("b3-0.35", *look((W + 0.25, -1.62, 1.06), (W + 1.12, -1.12, 0.84), 32, "cut")), ("green+0.5", *look((W + 0.28, -1.62, 1.05), (W + 1.12, -1.12, 0.85), 37)), ("one-0.15", *look((W + 0.24, -1.66, 1.06), (W + 1.10, -1.0, 0.86), 34)),
        ("one+0.55", *look((W + 0.10, -1.72, 1.14), (W + 0.82, 2.4, 1.10), 27)), ("b4+0.9", *look((W + 0.06, -1.72, 1.15), (W + 0.74, 2.0, 1.12), 28)), ("q2+0.2", *look((W + 0.05, -1.75, 1.15), (W + 0.12, 1.2, 1.06), 24)),
        ("q2+1.15", *look((W + 0.06, -1.80, 1.14), (W - 0.34, 1.0, 1.06), 19)), ("c2", *look((W + 0.07, -1.84, 1.13), (W - 0.32, 1.0, 1.06), 19)),
        # wrong: run
        ("w2+0.30", *look((W + 0.40, -1.15, 1.35), (W + 0.80, 2.4, 1.12), 22)), ("got2-0.10", *look((W + 0.78, 0.10, 1.48), (W + 0.86, 2.4, 1.30), 22)), ("got2+0.75", *look((W + 0.78, 0.06, 1.50), (W + 0.76, 1.6, 1.52), 25)),
        ("got2+1.05", *look((W + 0.78, 0.02, 1.50), (W + 0.76, 1.1, 1.52), 24)), ("rw2", *look((W + 0.78, 0.02, 1.50), (W + 0.76, 1.1, 1.52), 24)),
        # right: hold your breath
        ("rw2_e+1.5", "@c2"), ("d1+0.95", *look((W + 0.12, -2.00, 0.98), (W - 1.10, -1.20, 1.25), 21)), ("now", *look((W + 0.15, -2.03, 0.92), (W - 0.62, -1.58, 1.38), 27)),
        ("still+3.6", *look((W + 0.16, -2.04, 0.90), (W - 0.56, -1.62, 1.34), 34)), ("still_e", *look((W + 0.15, -2.03, 0.91), (W - 0.72, -1.50, 1.40), 28)),
        ("d2+0.15", *look((W + 0.12, -2.00, 0.93), (W - 0.30, -0.6, 1.15), 24)), ("d2+0.95", *look((W + 0.10, -1.92, 1.00), (W + 1.12, -1.12, 0.88), 27)), ("stop-0.75", *look((W + 0.12, -1.86, 1.02), (W + 1.12, -1.10, 0.88), 31)),
        ("stop+0.15", *look((W + 0.06, -1.80, 1.12), (W + 1.00, 2.4, 1.10), 28)), ("d3-0.40", *look((W + 0.06, -1.78, 1.12), (W + 1.00, 2.4, 1.10), 31)),
        ("d3-0.40", *look((W + 0.80, 1.20, 1.55), (W + 0.90, 2.40, 0.62), 22, "cut")), ("wedge+0.55", *look((W + 0.80, 1.22, 1.50), (W + 0.90, 2.40, 0.42), 23)), ("wedge+2.0", *look((W + 0.78, 1.05, 1.46), (W + 0.90, 2.40, 0.60), 22)),
        ("d4-0.15", *look((W + 0.80, 0.55, 1.42), (W + 0.90, 2.40, 0.98), 23)),
        ("d4-0.15", *look((Q - 0.05, -0.55, 1.50), (Q - 0.25, 2.15, 1.30), 24, "cut")), ("four", *look((Q + 0.45, -0.50, 1.50), (Q + 0.15, 2.15, 1.32), 25)), ("six", *look((Q + 1.35, -0.42, 1.50), (Q + 1.15, 2.15, 1.34), 26)), ("d5-0.35", *look((Q + 1.38, -0.34, 1.50), (Q + 1.18, 2.15, 1.36), 28)),
        ("d5-0.35", *look((W + 0.05, -1.80, 1.13), (W + 0.95, 2.4, 0.80), 27, "cut")), ("road+0.35", *look((W + 0.05, -1.80, 1.13), (W + 0.80, 2.4, 0.90), 28)), ("seven+0.25", *look((W + 0.04, -1.80, 1.14), (W - 1.38, 2.05, 1.30), 28)),
        ("end-1.62", *look((W + 0.02, -1.76, 1.15), (W - 1.40, 2.05, 1.44), 47)), ("end-1.20", *look((W + 0.03, -1.74, 1.18), (W - 0.30, 0.22, 1.42), 31)), ("end", *look((W + 0.03, -1.70, 1.20), (W - 0.30, 0.22, 1.46), 33))],
    mix=[
        ("mountain_night", 0, "b2-0.2", 0.50, dict(fade=0.15, fadein=0.05)), ("inn_night", "b2-0.2", "now", 0.42, dict(fade=0.8, fadein=0.1)), ("inn_night", "d2", "end-0.85", 0.42, dict(fade=0.05, fadein=0.8, start=3.0)),
        ("cloth_tilt", "back-0.25", "got1+0.6", 0.85, dict(loop=False, fadein=0.1)), ("cloth_tilt", "n7+0.45", "b2-0.2", 0.65, dict(loop=False, fadein=0.1, pan=0.35)),
        ("candle_flare", "green-0.12", "one", 0.90, dict(loop=False, fadein=0.01)), ("door_bar", "one-0.25", "b4+0.2", 0.45, dict(loop=False, fadein=0.05)),
        ("bed_slide", "w2+0.02", "w2+0.7", 0.45, dict(loop=False, fadein=0.02)), ("child_run", "w2+0.20", "got2-0.1", 0.35, dict(loop=False, fadein=0.03)),
        ("cloth_tilt", "d1+1.05", "now+0.9", 0.80, dict(loop=False, fadein=0.1, pan=0.3)), ("paper_flutter", "d1+1.2", "now+0.2", 0.75, dict(loop=False, fadein=0.1, pan=0.4)), ("breath_in", "still+0.9", "still+3.6", 0.85, dict(loop=False, fadein=0.1, pan=0.4)),
        ("cloth_tilt", "still_e-0.8", "d2+0.4", 0.55, dict(loop=False, fadein=0.1, pan=0.3)), ("board_drop", "wedge+0.51", "wedge+2.0", 0.95, dict(loop=False, fadein=0.004)),
        ("paper_flutter", "seven+0.3", "end-1.3", 0.45, dict(loop=False, fadein=0.2, pan=0.35))],
    sound=dict(drone=[(0, 0.55), ("a2", 0.35), ("a3", 0.45), ("q1", 0.8), ("c1", 1.0), ("w1", 0.7), ("back", 1.0), ("got1", 1.2), ("rw1_e+1.5", 0.7), ("rock", 0.6), ("n5", 0.8), ("n7", 1.0), ("b2-0.2", 0.35), ("next", 0.45), ("b3", 0.4), ("green", 0.8), ("b4", 0.9),
                      ("c2_e", 1.0), ("got2", 1.2), ("rw2_e+1.5", 0.7), ("now", 0.85), ("still_e", 0.9), ("d2+2", 0.35), ("stop", 0.25), ("d3", 0.15), ("d4", 0.2), ("d5", 0.45), ("seven", 1.1), ("end", 1.5)],
               booms=[("back", 0.45), ("got1+0.58", 0.60), ("n7+0.5", 0.35), ("green+0.05", 0.35), ("got2+0.10", 0.50), ("got2+1.02", 0.55), ("seven+0.15", 0.50), ("end-1.20", 0.65)],
               heart=[("rock", "n7"), ("now", "d2"), ("seven+0.4", "end-1.3")], sting=[("got1+0.55", 0.12), ("end-1.20", 0.20)]),
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="WATCH THEM PASS", b="FACE THE ROCK", wrong="a", rewind="rw1", again="rw1_e+1.5"),
             dict(id="c2", title="IT'S BY YOUR BED!", a="RUN FOR THE DOOR", b="HOLD YOUR BREATH", wrong="a", rewind="rw2", again="rw2_e+1.5")],
    say=[
        dict(id="a1", text="Hear that bell? Someone's walking the dead home. And you're in the way.", pre=0.9, post=0.45, marks={"walking": "walking", "way": "way"}),
        dict(id="a2", text="You're on a mountain road in Hunan, in old China.", post=0.35),
        dict(id="a3", text="They died far away, so a priest brings them back to be buried. Always at night. Their legs are too stiff to walk... so they hop.", post=0.8,
             marks={"priest": "priest", "night": "night", "legs": "legs", "hop": "hop"}),
        dict(id="q1", text="They're coming around the bend. What do you do?", post=0.1, marks={"bend": "bend"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You look. And the last one... looks back.", post=0.2, marks={"last": "last", "back": "back"}),
        dict(id="got1", hold=1.3),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="The bell means don't look. So you face the rock, and count them as they pass.", pre=1.7, post=0.1, marks={"rock": "rock", "count": "count"}),
        dict(id="pass", hold=2.2),
        dict(id="n5", text="Five.", post=0.45),
        dict(id="n6", text="Six.", post=0.75),
        dict(id="n7", text="Seven.", post=1.3),
        dict(id="b2", text="At the inn, there's one room left. Next door, the priest has his dead lined up against the wall.", post=1.0, marks={"next": "next", "lined": "lined"}),
        dict(id="b3", text="At midnight, your candle turns green. One of them is close.", post=0.7, marks={"green": "green", "one": "one"}),
        dict(id="b4", hold=1.7),
        dict(id="q2", text="It's right by your bed. Quick.", post=0.1),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You run.", post=0.1),
        dict(id="got2", hold=1.8),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="It hunts by breath. So hold yours. With me. Now.", pre=1.7, post=0.0, marks={"hold": "hold", "now": "now"}),
        dict(id="still", hold=6.2),
        dict(id="d2", text="Okay... breathe.", post=0.5),
        dict(id="stop", text="The hopping stopped.", pre=1.5, post=0.6),
        dict(id="d3", text="You wedge the old board across the door. They can't hop over it. Nothing's getting in.", post=0.8, marks={"wedge": "wedge", "nothing": "nothing's"}),
        dict(id="d4", text="Next door, the priest counts his dead. Four. Five. Six. All here.", post=0.9, marks={"four": "four", "six": "six"}),
        dict(id="d5", text="But on the road... you counted seven.", post=3.4, marks={"road": "road", "seven": "seven"}),
    ],
)

def _hop_sounds():
    """Every landing gets its thud, every swing of the bell its ring: from the same lists that move the pictures."""
    far = {"A": 0.80, "C": 0.85, "D": 1.0, "E": 0.42, "F": 0.95, "G": 1.0}
    out = []
    add = lambda n, q, g, **k: out.append((n, q, f"{q}+0.95" if "+" not in q and "-" not in q else _plus(q, 0.95), g, dict(loop=False, fadein=0.003, fade=0.3, **k)))    # noqa: E731
    for k, L in (("A", A_), ("C", C_), ("D", D_), ("E", E_[:4] + E_[4:]), ("F", F_), ("G", G_)):
        for q in L:
            add("hop_line", q, far[k] * (0.6 if q == G_[-1] else 1.0))
    for path, g in ((ROOM[1:], 0.9), (RUN, 1.0), (STAY, 0.95), (AWAY, 0.8), (LAST, 1.0)):
        for i, q in enumerate(path):
            add("hop_wood", q[0], g * (1 - 0.13 * i if path is AWAY else 1), pan=0.5 + 0.22 * max(-1, min(1, q[1])))
    for i, q in enumerate(BELLS):
        out.append(("hand_bell", q, _plus(q, 3.4), (0.95, 0.75, 0.55, 0.35, 0.8, 0.7, 0.7, 0.5, 0.6, 0.65, 0.6, 0.75, 0.95, 0.80, 0.60, 0.38)[i], dict(loop=False, fadein=0.004, fade=0.9)))
    return out


def _plus(q, d):
    """The time expression q, d seconds later."""
    import re
    m = re.match(r"^([a-z0-9_]+?)([+-][0-9.]+)?$", q)
    return f"{m[1]}{float(m[2] or 0) + d:+.2f}"


EP["mix"] += _hop_sounds()

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

"""Nightmare Minutes EP31: If She Gets On at the Fifth Floor, Don't Look at Her. Decision video, no gore.
Internet legend (docs/horror/SLATE.md, story 31): the elevator game, best known from Korea: ten floors, alone, 4-2-6-2-10-5, a woman may get on at the
fifth. Her question, her oranges, the boy and the ending are ours. The end is the beginning, seen from the other side of the doors."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

FX = 60.0                                                       # as in lift.py
HX, HYY = -0.36, 0.24                                           # where she stands in the cabin


def look(p, q, ln, *cut):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -90 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


SHOTS = (("0", "a2-0.25", "hook"), ("a2-0.25", "a3-0.95", "house"), ("a3-0.95", "four-0.10", "p4"), ("four-0.10", "two-0.10", "f4"), ("two-0.10", "six-0.10", "f2"), ("six-0.10", "two2-0.10", "f6"), ("two2-0.10", "ten-0.10", "f2"), ("ten-0.10", "ifn-0.20", "f10"),
         ("ifn-0.20", "a4-0.25", "p5"), ("a4-0.25", "gets-0.20", "open5"), ("gets-0.20", "q1-0.25", "feet"), ("q1-0.25", "one1-0.15", "ask"), ("one1-0.15", "w1b_e+0.30", "face"), ("w1b_e+0.30", "rw1", "gone"),
         ("rw1", "b1-0.15", "ask"), ("b1-0.15", "q2-0.25", "ask2"), ("q2-0.25", "gives-0.25", "near"), ("gives-0.25", "a5-0.25", "turns"), ("a5-0.25", "but-0.20", "p1"), ("but-0.20", "doors10-0.15", "count"), ("doors10-0.15", "lookw-0.20", "ten"), ("lookw-0.20", "w2-0.12", "win"),
         ("w2-0.12", "doors2-0.20", "step"), ("doors2-0.20", "nobtn+0.10", "shutin"), ("nobtn+0.10", "got2", "blank"), ("got2", "rw2", "dark"), ("rw2", "d1-0.15", "win"), ("d1-0.15", "shut-0.15", "many"), ("shut-0.15", "q4-0.25", "shut10"),
         ("q4-0.25", "d4-0.25", "roll"), ("d4-0.25", "street-0.45", "down"), ("street-0.45", "people-0.20", "lobby"), ("people-0.20", "made-0.10", "street"), ("made-0.10", "d5-0.25", "back"), ("d5-0.25", "since-0.35", "fifth"), ("since-0.35", "d6-0.25", "hello"),
         ("d6-0.25", "kidm-0.35", "call"), ("kidm-0.35", "ask7-0.15", "kid"), ("ask7-0.15", "end+9", "mirror"))
TENTH = ("ten", "win", "step", "shutin", "blank", "dark", "many", "shut10")
GROUND = ("lobby", "street", "back", "hello")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import eire as E
    import lift as L
    import nstage
    import wolf as WF
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 600
    st.cam_o.data.dof.use_dof = True
    st.cam_o.data.dof.aperture_fstop = 5.6
    st.sky, st.sc = BI.sky(sc), sc
    m = st.m = L.mats()
    st.cb, st.ha, st.lo, st.ho = L.Cabin(m, sc), L.Hall(m, sc, random.Random(3)), L.Lobby(m, sc, random.Random(2)), L.House(m, random.Random(6))
    st.ci = L.City(m, random.Random(4))
    st.her, st.bag, st.me, st.fallen = L.Her(m), L.Bag(m), L.feet(m), L.ball(m)
    L.Q.blacken = lambda *a: None                               # this boy has ordinary eyes
    st.kid = L.Q.Kid(dict(m, hood=m["khood"]), "kid", 0.76, 1.18, True, 3)
    st.nb, st.tall = L.W.Logger(m, "nb", 1.10, "wool3", "pants2", "cap", "wool6", "black", 0.5, 5, 4200), L.W.Logger(m, "pt", 1.19, "tcoat", "pants", "felt", "tfelt", "white", 1.0, 9, 6500)
    st.old = L.ME.Lady(m, "pos", False, True, "ocoat", "oskirt", "silver", dict(bun=5200), 5)
    st.dog, st.leash = WF.Wolf(sc, fur=26000, seed=5, coat=((0.16, 0.12, 0.085), (0.36, 0.29, 0.21), (0.56, 0.49, 0.40)), hair=0.34), L.Rod(m["ink"])
    st.r = E.myhand("me", m, m["skinm"], m["nail"], m["mineg"], 1, 0.080, 0.62, size=0.92)
    st.l = E.myhand("hl", m, m["pale"], m["nail"], m["coat"], -1, 0.080, 0.62, size=0.84)
    st.rt, st.lt = L.Tip(st.r), L.Tip(st.l)
    st.area = []
    for k in range(3):
        o = bpy.data.objects.new(f"fill{k}", bpy.data.lights.new(f"fill{k}", "AREA"))
        o.visible_camera = o.visible_glossy = False
        sc.collection.objects.link(o)
        st.area.append(o)
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    sc.view_settings.exposure = 0.35
    st.said = BI.words("lift", ("q1", "w1b", "q2", "q4", "q3"))
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def tired(n):
    """The lamp on the tenth floor: n frames after it starts to fail. Steady before and after, soft dips in between."""
    v = (1.0, 0.80, 0.58, 0.52, 0.66, 0.88, 0.92, 0.74, 0.60, 0.70, 0.90, 0.98, 1.0)
    if n <= 0 or n >= len(v) - 1:
        return 1.0
    i = int(n)
    return v[i] + (v[i + 1] - v[i]) * (n - i)


def animate(st, f):
    import birch as BI
    import lift as L
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    cam = f["cam"].translation
    cb, ha, her, bag, B = st.cb, st.ha, st.her, st.bag, L.B
    for a in st.area:
        a.data.energy = 0
    for g in (her, st.nb, st.tall, st.old, st.kid, st.me):
        g.hide()
    bag.put(), st.leash.put(), st.r.place(), st.l.place()
    st.fallen.matrix_world = L.FAR
    st.dog.pose(0, 0, 0, z=-400)
    st.sun.data.energy = 0
    st.sky((0.050, 0.070, 0.120), (0.015, 0.022, 0.045), 1.0 if w not in TENTH else 0.40)
    BI.mist((0.03, 0.04, 0.06))
    for o in her.parts() + bag.objs():
        o.visible_camera = w != "mirror"
    said = BI.talk(st.said, t)
    blink = lambda *ks: min([1.0] + [abs(t - T(a)) / 0.10 for a in ks])    # noqa: E731
    floor, arrow, lit, lk, dr, press = 5, 0, (), 1.0, 0.0, None
    hall, hk, tubes, btn, ring = 5, 1.0, (1, 1), False, False
    city, ck, red, at, size = True, 1.0, False, None, 1.0

    def stand(x, y, face, turn=0.0, nod=0.04, tilt=0.0, step=None, sway=0.4, lids=1.0, smile=0.0, jaw=0.0, yaw=0.0, pitch=0.0):
        """She stands or walks, the bag in her right hand."""
        M = tr((x, y, 0)) @ rot(face, 4, "Z")
        h = her.hold(M, -1)
        her.pose(M, nod=nod, turn=turn, tilt=tilt, hands=(h, None), step=step)
        her.hands[0].set((0.95, 0.95, 0.95, 0.95), 0.7)
        her.look(yaw=yaw, pitch=pitch, lids=lids, mouth=smile, jaw=jaw)
        bag.put(h.translation + V3((0, 0, -0.085)), t, sway, face)

    def finger(n, a, b=0.10, away=0.14):
        """My finger comes from below, lies on button n at time a and leaves it after b seconds."""
        q = ease(t, a - 0.30, a) * (1 - ease(t, a + b, a + b + 0.35))
        push = ease(t, a - 0.04, a + 0.03) * (1 - ease(t, a + b - 0.02, a + b + 0.05))
        x, z = L.BTN[n]
        st.rt.put((x + 0.02 * (1 - q), L.PY - 0.0095 + 0.0045 * push - away * (1 - q), z - 0.10 * (1 - q)), (-0.10, 0.80, 0.52), (-0.25, 0.45, -0.85))
        return (n, push)

    if w == "hook":
        dr = 0.10 + 0.90 * ease(t, -0.10, 0.75)
        q = ease(t, T("look-0.15"), T("look+0.45"))
        stand(0.02, 1.62 - 0.34 * ease(t, T("fifth-0.2"), T("look+0.6")), 0.0, nod=0.16 - 0.14 * q, step=0.34 * ease(t, T("fifth-0.2"), T("look+0.6")), lids=0.80 + 0.2 * q, smile=0.15 + 0.15 * q)
        fill(st, 0, (0.10, 0.10, 1.9), (0.02, 1.5, 1.35), 0.5, 7, (0.95, 1.0, 0.94))
    elif w == "house":
        st.ho.set(True, 1.0 + 9.0 * ease(t, t0 + 0.1, t1 + 0.5))
        hall, city = None, False
        fill(st, 0, (FX - 14, -16, 14), (FX, 0, 12), 4.0, 2600, (0.60, 0.75, 1.0))
    elif w == "fifth":                                          # the same house, the evening after
        st.ho.set(True, 5.0)
        hall, city = None, False
        fill(st, 0, (FX - 14, -16, 14), (FX, 0, 12), 4.0, 2600, (0.60, 0.75, 1.0))
    elif w == "p4":
        floor, press = 1, finger(4, T("four-0.36"))
        lit, hall = (4,) if t > T("four-0.36") else (), None
    elif w in ("f4", "f2", "f6", "f10"):
        floor = hall = int(w[1:])
        dr = 0.25 + 0.75 * ease(t, t0, t0 + 0.38)
        if w == "f10":
            dr *= 1 - ease(t, t1 - 0.55, t1 + 0.15)
    elif w == "p5":
        floor, hall, press = 10, None, finger(5, T("five-0.05"), 0.22)
        lit = (5,) if t > T("five-0.05") else ()
    elif w == "open5":
        dr = ease(t, T("open-0.25"), T("open+0.55"))
        lit = (5,) if t < T("open-0.3") else ()
    elif w == "feet":
        dr = 1.0 - ease(t, T("q1-1.0"), T("q1-0.35"))
        u = min(1.0, (t - t0) / max(0.4, T("a4_e+0.15") - t0))
        y = 1.95 + (HYY - 1.95) * u
        tu = ease(t, T("a4_e+0.0"), T("a4_e+0.75"))
        stand(HX + 0.22 * (1 - u), y, 0.12 * (1 - u) * (1 - tu) + PI * tu, step=1.71 * u + 0.25 * tu, sway=1.4)
        st.me.stand(0.24, -0.60, PI)
    elif w in ("ask", "ask2", "near", "turns"):
        look1 = ease(t, T("q1-0.20"), T("q1+0.30")) if w == "ask" else 0.55 + 0.45 * ease(t, T("asks-0.2"), T("asks+0.5"))
        if w in ("near", "turns"):
            look1 = 1 - ease(t, T("gives+0.1"), T("turns+0.6"))
        stand(HX, HYY, PI, turn=-1.30 * look1, nod=0.03 + 0.17 * (ease(t, T("gives"), T("turns+0.8")) if w == "turns" else 0), lids=blink("q1+0.9", "c1-0.2", "q2+0.8", "q2_e+0.5") * (0.95 if w != "turns" else 0.95 - 0.35 * ease(t, T("gives"), T("turns"))), smile=0.28 * look1, jaw=said, yaw=-16 * look1)
        fill(st, 0, (0.40, 0.30, 1.72), (HX, HYY, 1.38), 0.25, 1.8, (0.95, 1.0, 0.94))
    elif w == "face":
        q = ease(t, T("one1+0.10"), T("one1+0.95"))
        a = math.atan2(0.22 - HX, 0.46 + HYY)
        sm = ease(t, T("finally-0.3"), T("finally+0.4"))
        stand(HX + 0.10 * sm, HYY - 0.06 * sm, PI + (a - PI) * q, turn=0.0, nod=-0.02, tilt=0.10 * ease(t, T("some"), T("some+0.8")), step=0.22 * q, lids=1.0 * blink("finally-0.45"), smile=0.35 + 0.55 * sm, jaw=said)
        fill(st, 0, (0.10, -0.42, 1.70), (HX, HYY, 1.42), 0.3, 2.6, (0.95, 1.0, 0.94))
    elif w == "gone":                                           # the light goes, and comes back
        a = t - t0
        lk = 0.0 if a < 0.75 else 0.7 if a < 0.80 else 0.0 if a < 0.95 else 1.0
        floor = 1
        P = V3((0.31, -0.13, 1.115))
        st.r.set((0.92, 0.94, 0.95, 0.95), 0.7), st.r.place(B.grip(P, V3((-0.05, 0.32, -0.95)), V3((-1, 0.0, 0.05))))
        bag.put(P + V3((-0.022, 0.026, -0.086)), t, 0.8)
    elif w == "p1":
        press, hall = finger(1, T("pone-0.02"), 0.25), None
        lit = (1,) if t > T("pone-0.02") else ()
        stand(HX, HYY, PI, nod=0.18)
    elif w in ("count", "down"):
        if w == "count":
            up = [T("up-0.10") + (T("a6-0.05") - T("up-0.10")) * k / 4 for k in range(5)]
            floor, arrow = 5 + sum(t >= a for a in up), 1 if t > T("up-0.55") else 0
        else:
            ks = [(t0 - 9, 10), (T("nine-0.10"), 9)] + [(T("nine-0.10") + (T("fived-0.10") - T("nine-0.10")) * k / 4, 9 - k) for k in (1, 2, 3)] + [(T("fived-0.10"), 5)] + [(T("fived-0.10") + (T("oned-0.10") - T("fived-0.10")) * k / 4, 5 - k) for k in (1, 2, 3)] + [(T("oned-0.10"), 1)]
            floor, arrow = [n for a, n in ks if t >= a][-1], -1 if t < T("oned") else 0
        lit, hall = (1,) if floor > 1 else (), None
        stand(HX, HYY, PI, nod=0.14)
    elif w in TENTH:
        floor = hall = 10
        hk, ck, red, dr = 0.55 * tired(24 * (t - 66.10)) * tired(24 * (t - 79.55)), 0.0, True, 1.0
        lit = (1,) if w in ("ten", "win", "many", "shut10") else ()
        if w == "ten":
            dr = ease(t, t0 + 0.05, t0 + 0.85)
        if w in ("ten", "shut10"):
            stand(HX, HYY, PI, nod=0.12, turn=-0.5 * ease(t, t0 + 0.4, t0 + 1.4) if w == "ten" else 0.0, lids=0.9)
        if w == "shutin":
            dr = 1 - ease(t, T("doors2-0.05"), T("doors2+0.95"))
            stand(-0.16, 0.16, PI, nod=0.03, lids=1.0, smile=0.25, sway=0.2)
            fill(st, 0, (0.0, 0.62, 1.9), (-0.16, 0.16, 1.42), 0.3, 1.6, (0.95, 1.0, 0.94))
        if w in ("blank", "dark"):
            dr = 0.0
        if w == "blank":                                        # my finger looks for a button
            q = t - t0
            st.rt.put((0.80 + 0.012 * S(5.2 * q), L.LY + 0.016 + 0.05 * (1 - ease(q, 0.0, 0.25)), 1.115 + 0.030 * S(3.1 * q + 0.6)), (0.22, -0.82, 0.52), (0.30, -0.45, -0.84))
        if w == "dark":
            a = t - t0
            tubes = (1 if a < 0.20 else 0, 1 if a < 0.80 and not 0.62 < a < 0.68 else 0)
            q = ease(a, 0.95, 1.05)
            at, size = ((1.05, 5.6, 1.62), 0.40) if q > 0.5 else (None, 1.0)
            fill(st, 0, (1.0, 5.2, 1.65), (0.2, 1.6, 1.1), 0.3, 110 * q, (1.0, 0.03, 0.02))
        if w == "many":
            q = (t - T("d1-0.02")) % 0.24
            press = (1, ease(q, 0.0, 0.06) * (1 - ease(q, 0.10, 0.17)))
            x, z = L.BTN[1]
            st.rt.put((x, L.PY - 0.0095 + 0.0045 * press[1] - 0.020 * (1 - press[1]), z - 0.004 * (1 - press[1])), (-0.10, 0.80, 0.52), (-0.25, 0.45, -0.85))
        if w == "shut10":
            dr = 1 - ease(t, T("shut+0.20"), T("shut+1.25"))
            hk = 0.55 if t < T("shut+0.75") else 0.0
            tubes = (1, 1) if t < T("shut+0.75") else (0, 0)
    elif w == "roll":
        floor, arrow, lit, hall = 10, -1, (1,), None
        stand(HX, HYY, PI, nod=0.12, turn=-0.3, jaw=said, sway=0.5)
        st.me.stand(0.24, -0.60, PI)
        a = t - T("orange-0.16")
        A, Z = V3((-0.085, 0.170, 0.040)), V3((0.150, -0.352, 0.040))
        if a > 0:
            if a < 0.18:
                p, s = V3((A.x, A.y + 0.05, 0.36 - 0.32 * (a / 0.18) ** 2)), 0.0
            else:
                u = min(1.0, (a - 0.18) / 1.52)
                k = 1 - (1 - u) ** 1.7
                p, s = A.lerp(Z, k) + V3((0, 0.05 * (1 - k), 0.05 * max(0.0, 1 - ((a - 0.285) / 0.105) ** 2))), k * (Z - A).length
            ax = V3((0, 0, 1)).cross(Z - A).normalized()
            st.fallen.matrix_world = tr(p) @ rot(s / 0.040, 4, ax) @ rot(0.7, 4, "X")
    if w in GROUND:
        hall, city, floor, dr = None, False, 1, 1.0
        st.lo.set(True)
        if w == "lobby":
            dr = ease(t, t0 + 0.05, t0 + 0.70)
        if w == "back":
            dr = 1 - ease(t, t0 + 0.55, t0 + 1.30)
            st.fallen.matrix_world = tr((0.150, -0.352, 0.040)) @ rot(0.7, 4, "X")
        if w in ("lobby", "street"):
            s = t - T("street-0.45")
            st.tall.walk(tr((2.6 - 1.15 * s, 5.2, -0.03)) @ rot(-PI / 2, 4, "Z"), 1.15 * s, nod=0.10)
            st.old.walk(tr((-1.9 + 0.85 * s, 6.0, -0.03)) @ rot(PI / 2, 4, "Z"), 0.85 * s, nod=0.10)
        if w == "hello":
            s = 0.66 * (t - t0)
            x, y = 1.75 - s, 5.62
            st.nb.walk(tr((x, y, -0.03)) @ rot(-PI / 2, 4, "Z"), s + 0.2, nod=0.06)
            dx, dy = x - 0.20, 5.02
            yaw = 1.15 * math.degrees(math.atan2(dy - cam.y, dx - 0.45 - cam.x))
            q = ease(t, T("since+0.7"), T("since+1.5"))
            st.dog.pose(dx, dy, -90, dist=s / 0.66, gait="walk", look=(min(78, yaw) * q, 20 * q), s=0.66, t=t, eyes=0.0, z=-0.03)
            hnd = st.nb.hands[0].root.matrix_world.translation if hasattr(st.nb, "hands") else V3((x - 0.3, y, 0.8))
            st.leash.put(hnd + V3((0, 0, -0.06)), (dx - 0.27, dy, 0.545))
            fill(st, 0, (-0.6, 4.3, 3.0), (0.8, 5.4, 0.8), 0.8, 46, (1.0, 0.90, 0.72))
    elif w == "call":
        btn, a = True, T("call-0.05")
        ring = t > a
        q = ease(t, a - 0.45, a) * (1 - ease(t, a + 0.35, a + 0.85))
        push = ease(t, a - 0.04, a + 0.03) * (1 - ease(t, a + 0.25, a + 0.33))
        st.lt.put((0.80 - 0.02 * (1 - q), L.LY + 0.0215 - 0.0045 * push + 0.16 * (1 - q), 1.12 - 0.10 * (1 - q)), (0.10, -0.82, 0.52), (0.25, -0.45, -0.85))
    elif w in ("kid", "mirror"):
        dr, btn = ease(t, T("kidm-0.30"), T("kidm+0.45")) if w == "kid" else 1 - ease(t, T("answer+0.45"), T("answer+1.30")), True
        st.kid.stand(0.27, -0.22, PI, nod=0.44 + 0.01 * S(1.3 * t), tilt=0.0)
        st.kid.look(lids=0.55 * blink("stares+0.4", "nice+0.3"), mouth=0.0)
        if w == "mirror":
            sad = ease(t, T("d8-0.05"), T("answer+0.4"))
            stand(cam.x, cam.y + 0.085, 0.0, nod=0.02 + 0.10 * sad, lids=blink("q3+0.9", "d8-0.3") * (1 - 0.20 * sad), smile=0.32 * (1 - sad), jaw=said, sway=0.2)
            fill(st, 0, (cam.x - 0.35, cam.y - 0.55, 1.95), (cam.x, cam.y + 0.09, 1.42), 0.4, 3.2, (0.95, 1.0, 0.94))
    if w not in ("house", "fifth"):
        st.ho.set(False)
    if w not in GROUND:
        st.lo.set(False)
    ha.set(hall, hk, btn, ring, tubes)
    st.ci.set(city and hall is not None, ck, red, at, size)
    cb.set(floor, arrow, lit, lk, dr, press)


def focus(st, f):
    from mathutils import Vector
    import lift as L
    T, t = st.T, f["t"]
    w, t0, _ = shot(T, t)
    c = f["cam"].translation
    if w == "mirror":                                           # first the boy, then what the mirror shows
        q = ease(t, T("ask7+0.2"), T("q3-0.1"))
        a, b = (Vector((0.27, -0.22, 0.95)) - c).length, 2 * (c.y + L.CY) + 0.02
        return a + (b - a) * q
    q = ease(t, T("look+0.0"), T("look+0.6"))
    P = dict(hook=(0.02, 1.35, 1.40 * (1 - q) + 0.2 * q), house=(FX, 0, 14), fifth=(FX, 0, 13), p4=(0.64, 0.79, 1.03), p5=(0.64, 0.79, 1.12), p1=(0.64, 0.79, 0.95), many=(0.64, 0.79, 0.95), f4=(0, 3.3, 1.4), f2=(0, 3.3, 1.4), f6=(0, 3.3, 1.4), f10=(0, 3.3, 1.4), open5=(0, 2.4, 1.4),
             feet=(HX + 0.2, 0.4, 0.2), roll=(0.1, -0.2, 0.1), ask=(HX + 0.1, HYY, 1.4), ask2=(HX + 0.1, HYY, 1.4), near=(HX + 0.08, HYY, 1.38), turns=(HX + 0.1, HYY, 1.4), face=(HX + 0.05, HYY - 0.1, 1.42), gone=(0.29, -0.10, 0.85), count=(0, 0.8, 2.2), down=(0, 0.8, 2.2), ten=(0.2, 3.2, 1.4), win=(0.6, 3.3, 1.5),
             step=(0.6, 3.3, 1.5), shutin=(-0.1, 0.3, 1.4), blank=(0.8, 1.02, 1.12), dark=(0.66, 3.35, 1.5), shut10=(0, 0.9, 1.4), lobby=(0, 3.6, 1.3), street=(0.2, 5.4, 1.2), back=(0, 0.5, 0.8), hello=(1.2 - 0.5 * (t - t0), 5.3, 1.0), call=(0.8, 1.03, 1.12), kid=(0.27, -0.22, 0.95))[w]
    return max(0.12, (Vector(P) - c).length)


def movers(st):
    import timber as W
    mesh = lambda q, *a: [o for o in W.fam(q) if o.type == "MESH" and (not a or o.name.startswith(a))]    # noqa: E731
    noh = lambda g: [o for o in g.parts() if not o.name.startswith(("l_beard", "h_hair", "h_brow", "h_lash"))]    # noqa: E731
    out = dict(her=noh(st.her), kid=noh(st.kid), nb=noh(st.nb), tall=noh(st.tall), old=noh(st.old), dog=[st.dog.ob], bag=mesh(st.bag.root, "o_orange"), ball=mesh(st.fallen), rh=mesh(st.r.root), lh=mesh(st.l.root),
               cab=mesh(st.cb.root, "cb_side", "cb_ret", "cb_mir", "cb_back", "cb_leaf", "cb_rail", "cb_plate", "cb_kick"), btn=[o for o in mesh(st.cb.root, "cb_btn")])
    return out, ("cb_", "ha_", "lo_", "fx_", "ci_", "h_hair", "o_net")


EYE = (0.20, -0.52, 1.50)
CAMERA = [
    (0, *look((0.05, -0.62, 1.50), (0.02, 1.6, 1.26), 19)), ("look-0.05", *look((0.04, -0.50, 1.50), (0.02, 1.5, 1.28), 22)), ("look+0.55", *look((0.04, -0.46, 1.47), (0.00, 1.25, 0.24), 27)), ("a2-0.25", *look((0.04, -0.44, 1.46), (0.00, 1.25, 0.20), 28)),
    ("a2-0.25", *look((FX - 3.5, -24, 1.6), (FX, 0, 9.5), 24, "cut")), ("a3-0.95", *look((FX - 3.3, -22.5, 1.6), (FX, 0, 17.5), 24)),
    ("a3-0.95", *look((0.36, 0.14, 1.26), (0.64, 0.80, 1.05), 25, "cut")), ("four-0.10", *look((0.38, 0.18, 1.25), (0.64, 0.80, 1.05), 26)),
    ("four-0.10", *look((0.02, -0.60, 1.50), (-0.05, 3.3, 1.38), 20, "cut")), ("two-0.10", *look((0.02, -0.55, 1.50), (-0.05, 3.3, 1.38), 20)),
    ("two-0.10", *look((0.02, -0.46, 1.50), (-0.10, 3.3, 1.40), 21, "cut")), ("six-0.10", *look((0.02, -0.41, 1.50), (-0.10, 3.3, 1.40), 21)),
    ("six-0.10", *look((0.02, -0.32, 1.50), (-0.15, 3.3, 1.40), 22, "cut")), ("two2-0.10", *look((0.02, -0.27, 1.50), (-0.15, 3.3, 1.40), 22)),
    ("two2-0.10", *look((0.02, -0.18, 1.50), (-0.20, 3.3, 1.42), 23, "cut")), ("ten-0.10", *look((0.02, -0.13, 1.50), (-0.20, 3.3, 1.42), 23)),
    ("ten-0.10", *look((0.02, -0.04, 1.50), (-0.15, 3.3, 1.44), 23, "cut")), ("ifn-0.20", *look((0.02, 0.04, 1.50), (-0.10, 3.3, 1.44), 23)),
    ("ifn-0.20", *look((0.36, 0.12, 1.32), (0.64, 0.80, 1.13), 25, "cut")), ("a4-0.25", *look((0.40, 0.22, 1.30), (0.62, 0.80, 1.13), 28)),
    ("a4-0.25", *look((0.18, -0.60, 1.50), (0.00, 1.6, 1.32), 19, "cut")), ("gets-0.20", *look((0.18, -0.58, 1.50), (-0.02, 1.6, 1.28), 20)),
    ("gets-0.20", *look((0.24, -0.50, 1.50), (0.02, 0.50, 0.06), 26, "cut")), ("q1-0.25", *look((0.24, -0.50, 1.50), (-0.02, 0.44, 0.06), 26)),
    ("q1-0.25", *look((0.34, -0.42, 1.50), (-0.16, 0.66, 1.32), 19, "cut")), ("c1", *look((0.33, -0.36, 1.50), (-0.18, 0.62, 1.34), 20)), ("one1-0.15", *look((0.32, -0.34, 1.50), (-0.18, 0.62, 1.35), 20)),
    ("one1-0.15", *look((0.22, -0.52, 1.50), (-0.28, 0.24, 1.38), 27, "cut")), ("w1b_e+0.30", *look((0.20, -0.46, 1.49), (-0.27, 0.20, 1.41), 36)),
    ("w1b_e+0.30", *look((0.20, -0.52, 1.50), (0.02, 0.80, 0.92), 20, "cut")), ("rw1", *look((0.20, -0.52, 1.50), (0.06, 0.60, 0.84), 21)),
    ("rw1", "@c1", "cut"), ("b1-0.15", "@c1"),
    ("b1-0.15", *look((0.30, -0.46, 1.50), (-0.10, 0.62, 0.62), 21, "cut")), ("q2-0.25", *look((0.30, -0.44, 1.50), (-0.10, 0.62, 0.70), 21)),
    ("q2-0.25", *look((0.42, 0.14, 1.42), (-0.30, 0.27, 1.268), 78, "cut")), ("gives-0.25", *look((0.41, 0.15, 1.42), (-0.30, 0.27, 1.268), 80)),
    ("gives-0.25", *look((0.33, -0.36, 1.50), (-0.18, 0.62, 1.32), 21, "cut")), ("a5-0.25", *look((0.31, -0.40, 1.50), (-0.18, 0.62, 1.32), 21)),
    ("a5-0.25", *look((0.34, 0.12, 1.24), (0.62, 0.80, 0.99), 25, "cut")), ("but-0.20", *look((0.37, 0.18, 1.20), (0.61, 0.80, 0.97), 27)),
    ("but-0.20", *look((0.16, -0.50, 1.46), (-0.04, 0.8, 1.98), 25, "cut")), ("doors10-0.15", *look((0.14, -0.40, 1.46), (-0.02, 0.8, 2.04), 28)),
    ("doors10-0.15", *look((0.18, -0.60, 1.50), (0.02, 1.6, 1.30), 19, "cut")), ("lookw-0.20", *look((0.19, -0.42, 1.50), (0.12, 1.8, 1.32), 20)),
    ("lookw-0.20", *look((0.20, 0.42, 1.50), (0.46, 3.3, 1.42), 21, "cut")), ("c2", *look((0.20, 0.66, 1.50), (0.50, 3.3, 1.44), 23)), ("w2-0.12", *look((0.20, 0.70, 1.50), (0.50, 3.3, 1.44), 23)),
    ("w2-0.12", *look((0.18, 0.85, 1.50), (0.56, 3.3, 1.48), 22, "cut")), ("doors2-0.20", *look((0.30, 2.00, 1.50), (0.64, 3.35, 1.50), 23)),
    ("doors2-0.20", *look((0.34, 2.95, 1.50), (0.0, 0.8, 1.22), 21, "cut")), ("nobtn+0.10", *look((0.34, 2.75, 1.50), (0.02, 0.8, 1.24), 22)),
    ("nobtn+0.10", *look((0.52, 1.92, 1.38), (0.78, 1.02, 1.13), 27, "cut")), ("got2", *look((0.55, 1.82, 1.36), (0.79, 1.02, 1.13), 30)),
    ("got2", *look((0.10, 1.40, 1.50), (0.56, 3.35, 1.52), 22, "cut")), ("rw2", *look((0.16, 1.60, 1.50), (0.62, 3.35, 1.52), 25)),
    ("rw2", "@c2", "cut"), ("d1-0.15", "@c2"),
    ("d1-0.15", *look((0.36, 0.16, 1.22), (0.61, 0.80, 0.97), 26, "cut")), ("shut-0.15", *look((0.38, 0.22, 1.18), (0.60, 0.80, 0.96), 29)),
    ("shut-0.15", *look((0.24, -0.58, 1.50), (0.00, 1.6, 1.30), 19, "cut")), ("q4-0.25", *look((0.24, -0.56, 1.50), (0.00, 1.6, 1.32), 19)),
    ("q4-0.25", *look((0.24, -0.50, 1.50), (0.00, 0.30, 0.06), 26, "cut")), ("d4-0.25", *look((0.24, -0.50, 1.49), (0.04, 0.20, 0.06), 28)),
    ("d4-0.25", *look((0.16, -0.48, 1.46), (-0.04, 0.8, 1.98), 25, "cut")), ("street-0.45", *look((0.14, -0.42, 1.46), (-0.02, 0.8, 2.02), 27)),
    ("street-0.45", *look((0.10, -0.55, 1.50), (0.05, 3.6, 1.26), 19, "cut")), ("people-0.20", *look((0.10, 0.60, 1.50), (0.08, 3.6, 1.28), 21)),
    ("people-0.20", *look((0.10, 1.70, 1.50), (0.25, 5.6, 1.26), 24, "cut")), ("made-0.10", *look((0.12, 2.20, 1.50), (0.25, 5.6, 1.26), 24)),
    ("made-0.10", *look((0.25, 3.15, 1.50), (0.05, 0.4, 0.90), 23, "cut")), ("d5-0.25", *look((0.24, 3.05, 1.50), (0.07, 0.2, 0.80), 27)),
    ("d5-0.25", *look((FX + 4.6, -22, 1.6), (FX + 0.6, 0, 9.0), 27, "cut")), ("since-0.35", *look((FX + 4.3, -20.5, 1.6), (FX + 0.8, 0, 12.6), 32)),
    ("since-0.35", *look((-2.30, 4.35, 1.45), (1.6, 5.45, 1.02), 24, "cut")), ("hello-0.2", *look((-2.32, 4.35, 1.42), (0.35, 5.36, 0.84), 25)), ("d6-0.25", *look((-2.36, 4.28, 1.30), (-1.60, 5.10, 0.60), 25)),
    ("d6-0.25", *look((0.50, 1.98, 1.42), (0.76, 1.02, 1.15), 27, "cut")), ("kidm-0.35", *look((0.48, 1.95, 1.42), (0.70, 1.02, 1.17), 27)),
    ("kidm-0.35", *look((0.05, 2.05, 1.32), (0.20, -0.2, 0.78), 34, "cut")), ("ask7-0.15", *look((0.05, 1.86, 1.34), (0.22, -0.2, 0.78), 44)),
    ("ask7-0.15", *look((0.04, 1.84, 1.34), (0.22, -0.2, 0.80), 44, "cut")), ("q3-0.15", *look((0.03, 1.32, 1.455), (0.04, -0.8, 1.355), 56)), ("answer+0.4", *look((0.03, 1.27, 1.455), (0.04, -0.8, 1.435), 80)), ("end", *look((0.03, 1.27, 1.455), (0.04, -0.8, 1.435), 78)),
]

EP = dict(
    slug="lift", look="stainless", build=build, animate=animate, focus=focus, movers=movers, black=[], black_from=None, live=True, camera=CAMERA,
    choices=[dict(id="c1", title="SHE ASKED YOU A QUESTION", a="ANSWER HER", b="SAY NOTHING", wrong="a", rewind="rw1", again="b1-0.15"), dict(id="c2", title="THE TENTH FLOOR", a="STEP OUT", b="PRESS ONE", wrong="a", rewind="rw2", again="d1-0.15")],
    pairs=[("her", "cab"), ("kid", "cab"), ("nb", "dog"), ("tall", "old"), ("rh", "cab"), ("rh", "btn"), ("lh", "cab"), ("ball", "cab"), ("ball", "her"), ("her", "kid"), ("bag", "cab"), ("bag", "her")],
    mix=[
        ("doors_open", "0", "0+1.4", 0.80, dict(loop=False, start=0.12)), ("lift_ding", "0+0.02", "0+2.0", 0.42, dict(loop=False)), ("mine_air", 0, "a2-0.25", 0.16, dict(fade=0.05, fadein=0.01)), ("lamp_buzz", 0, "a2-0.25", 0.14, dict(fade=0.05, fadein=0.01)),
        ("bare_steps", "fifth-0.2", "look+0.4", 0.30, dict(fade=0.1, fadein=0.05)), ("suburb_night", "a2-0.25", "a3-0.95", 0.40, dict(fade=0.05, fadein=0.05)), ("lift_ride", "a2-0.25", "a3-0.95", 0.10, dict(fade=0.05, fadein=0.3)),
        ("lift_btn", "four-0.38", "four+0.1", 0.95, dict(loop=False)), *[("lift_ding", f"{q}-0.10", f"{q}+1.2", 0.30, dict(loop=False, fade=0.2)) for q in ("four", "two", "six", "two2", "ten")], *[("doors_open", f"{q}-0.12", f"{q}+0.55", 0.55, dict(loop=False, fade=0.08)) for q in ("four", "two", "six", "two2")],
        ("doors_open", "ten-0.12", "ten+0.7", 0.60, dict(loop=False, fade=0.1)), ("lamp_buzz", "four-0.10", "ifn-0.20", 0.16, dict(fade=0.05, fadein=0.05)), ("doors_shut", "ifn-0.75", "ifn+0.5", 0.70, dict(loop=False, fade=0.1)), ("lift_btn", "five-0.07", "five+0.4", 0.95, dict(loop=False)),
        ("lift_ride", "five+0.25", "open-0.35", 0.50, dict(fade=0.25, fadein=0.25)), ("lift_ding", "open-0.40", "open+1.6", 0.55, dict(loop=False)), ("doors_open", "open-0.27", "open+1.1", 0.85, dict(loop=False)), ("lamp_buzz", "a4-0.25", "a5-0.25", 0.13, dict(fade=0.1, fadein=0.1)), ("mine_air", "open-0.2", "q1-0.35", 0.18, dict(fade=0.3, fadein=0.3)),
        ("bare_steps", "gets-0.20", "a4_e+0.55", 0.62, dict(fade=0.1, fadein=0.03)), ("wool_coat", "a4_e-0.05", "a4_e+0.9", 0.45, dict(loop=False)), ("doors_shut", "q1-1.02", "q1+0.4", 0.80, dict(loop=False)),
        # answer her
        ("wool_coat", "one1+0.05", "one1+1.1", 0.50, dict(loop=False)), ("tube_out", "w1b_e+0.22", "w1b_e+1.0", 0.75, dict(loop=False, fade=0.05)), ("wool_coat", "w1b_e+0.45", "w1b_e+1.0", 0.45, dict(loop=False)), ("lamp_on", "got1+0.90", "got1+1.7", 0.55, dict(loop=False)), ("lamp_buzz", "got1+0.9", "rw1", 0.20, dict(fade=0.03, fadein=0.05)),
        # say nothing
        ("wool_coat", "turns-0.2", "turns+0.7", 0.35, dict(loop=False)), ("lift_btn", "pone-0.04", "pone+0.45", 0.95, dict(loop=False)), ("lift_ride", "but-0.05", "a6-0.10", 0.60, dict(fade=0.2, fadein=0.4)), ("lift_ding", "a6-0.10", "a6+1.7", 0.55, dict(loop=False)),
        ("doors_open", "doors10-0.12", "doors10+1.2", 0.80, dict(loop=False)), ("mine_air", "doors10-0.1", "w2-0.12", 0.32, dict(fade=0.05, fadein=0.4)), ("lamp_buzz", "doors10+0.0", "w2-0.12", 0.24, dict(fade=0.05, fadein=0.3)),
        # step out
        ("mine_air", "w2-0.12", "rw2", 0.32, dict(fade=0.04, fadein=0.05, start=5.0)), ("bare_steps", "w2-0.05", "doors2-0.20", 0.55, dict(fade=0.05, fadein=0.03)), ("doors_shut", "doors2-0.07", "doors2+1.4", 0.90, dict(loop=False)), ("tin_tap", "nobtn+0.35", "nobtn+1.5", 0.40, dict(loop=False)),
        ("tube_out", "got2+0.12", "got2+0.8", 0.75, dict(loop=False, fade=0.05)), ("tube_out", "got2+0.68", "got2+1.6", 0.62, dict(loop=False, fade=0.05)),
        # press one
        ("btn_many", "d1-0.04", "shut-0.15", 0.85, dict(fade=0.04)), ("mine_air", "d1-0.15", "shut+1.2", 0.28, dict(fade=0.3, fadein=0.05)), ("doors_shut", "shut+0.18", "shut+1.6", 0.95, dict(loop=False)), ("tube_out", "shut+0.68", "shut+1.3", 0.55, dict(loop=False, fade=0.05)),
        ("lift_ride", "shut+1.3", "oned-0.15", 0.52, dict(fade=0.25, fadein=0.4)), ("orange_roll", "orange-0.18", "orange+2.4", 0.95, dict(loop=False)), ("lift_ding", "street-0.55", "street+1.3", 0.55, dict(loop=False)), ("doors_open", "street-0.42", "street+0.9", 0.80, dict(loop=False)),
        ("suburb_night", "street-0.2", "d6-0.25", 0.50, dict(fade=0.05, fadein=0.5, start=3.0)), ("walkway_steps", "people-0.20", "made-0.10", 0.30, dict(fade=0.1, fadein=0.05)), ("doors_shut", "made+0.43", "d5-0.05", 0.60, dict(loop=False, fade=0.2)),
        ("bare_steps", "since-0.35", "d6-0.25", 0.42, dict(fade=0.05, fadein=0.05, start=1.0)), ("paws", "since-0.35", "d6-0.25", 0.40, dict(fade=0.05, fadein=0.05)),
        # the next evening
        ("lift_btn", "call-0.07", "call+0.4", 0.95, dict(loop=False)), ("lift_ride", "call+0.35", "kidm-0.45", 0.16, dict(fade=0.2, fadein=0.3)), ("lift_ding", "kidm-0.45", "kidm+1.4", 0.50, dict(loop=False)), ("doors_open", "kidm-0.32", "kidm+1.0", 0.80, dict(loop=False)), ("lamp_buzz", "d6-0.25", "end", 0.14, dict(fade=0.05, fadein=0.05)),
        ("mine_air", "kidm-0.1", "end", 0.18, dict(fade=0.05, fadein=0.4)), ("doors_shut", "answer+0.42", "end", 0.92, dict(loop=False, fade=0.03)),
    ],
    sound=dict(drone=[(0, 0.8), ("look", 1.1), ("a2", 0.4), ("four", 0.6), ("ten", 0.9), ("ifn", 0.8), ("a4", 0.7), ("gets", 1.3), ("q1", 0.9), ("c1", 1.0), ("w1", 0.7), ("finally", 1.2), ("got1", 1.7), ("rw1", 0.1), ("b1", 0.7), ("q2", 0.9), ("gives", 0.4), ("a5", 0.3), ("but", 0.9), ("up", 1.3), ("doors10", 0.8), ("lookw", 1.2),
                      ("c2", 0.9), ("w2", 0.8), ("nobtn", 1.3), ("got2", 1.8), ("rw2", 0.1), ("d1", 1.1), ("q4", 1.0), ("d3", 0.7), ("d4", 0.5), ("street", 0.1), ("d5", 0.15), ("since", 0.5), ("d6", 0.3), ("kidm", 0.5), ("ask7", 0.9), ("q3", 0.95), ("answer", 1.2), ("end", 1.0)],
               booms=[("look+0.10", 0.36), ("gets-0.18", 0.40), ("finally-0.02", 0.42), ("w1b_e+0.32", 0.48), ("up-0.08", 0.36), ("nolight-0.05", 0.44), ("nobtn+0.12", 0.40), ("got2+0.98", 0.48), ("shut+1.12", 0.42), ("since+0.05", 0.26), ("q3-0.05", 0.36), ("answer+1.22", 0.55)],
               heart=[("c1", "c1_e"), ("c2", "c2_e"), ("got2", "got2+1.9")], sting=[]),
    say=[
        dict(id="a1", text="If a woman gets on at the fifth floor... don't look at her.", pre=0.70, post=0.95, marks={"fifth": "fifth", "look": "don't"}),
        dict(id="a2", text="It's called the elevator game. You play it alone. At night. Ten floors.", post=1.15, marks={"alone": "alone", "tenf": "ten"}),
        dict(id="a3", text="Four. Two. Six. Two. Ten. If nobody gets on... you press five.", post=0.95, marks={"four": "four", "two": "two", "six": "six", "two2": "two@2", "ten": "ten", "ifn": "if", "press": "press", "five": "five"}),
        dict(id="a4", text="The doors open. And somebody gets on.", pre=0.25, post=1.95, marks={"open": "open", "gets": "and"}),
        dict(id="q1", voice="lift", text="Which floor are you going to?", post=0.45, marks={}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You tell her. One.", post=0.95, marks={"tell": "tell", "one1": "one"}),
        dict(id="w1b", voice="lift", text="Finally. Somebody answers.", post=0.35, marks={"finally": "finally", "some": "somebody"}),
        dict(id="got1", hold=2.3),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="Say nothing. She asks once more.", pre=1.7, post=0.55, marks={"asks": "asks"}),
        dict(id="q2", voice="lift", text="Which floor... are you going to?", post=0.8, marks={}),
        dict(id="b2", text="Then she gives up, and turns to the doors.", post=0.8, marks={"gives": "gives", "turns": "turns"}),
        dict(id="a5", text="You press one. That's home. But the elevator... goes up.", post=1.35, marks={"pone": "one", "takes": "that's", "but": "but", "up": "up"}),
        dict(id="a6", text="Ten. The doors open. Just a hallway. But look at the window. No light. In the whole city.", post=0.7, marks={"doors10": "doors", "lookw": "but", "nolight": "no", "whole": "in"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You step out. The doors close behind you. And there's no button on this side.", post=0.35, marks={"out": "out", "doors2": "doors", "nobtn": "and"}),
        dict(id="got2", hold=2.2),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="Press one. Keep pressing, until the doors shut.", pre=1.7, post=1.05, marks={"keep": "keep", "shut": "until"}),
        dict(id="q4", voice="lift", text="I dropped an orange. Could you... pick it up for me?", post=0.75, marks={"orange": "orange", "could": "could"}),
        dict(id="d3", text="Leave it.", post=0.95, marks={"leave": "leave"}),
        dict(id="d4", text="Nine. Five. One. Street lights. People. You made it.", post=1.1, marks={"nine": "nine", "fived": "five", "oned": "one", "street": "street", "people": "people", "made": "you"}),
        dict(id="d5", text="You live in that building. Fifth floor. And since that night... nobody says hello to you.", post=0.9, marks={"live": "live", "since": "and", "hello": "nobody"}),
        dict(id="d6", text="The next evening, you call the elevator. There's a kid inside. He stares at the floor.", post=0.8, marks={"call": "call", "kidm": "there's", "stares": "stares"}),
        dict(id="d7", text="You want to be nice. So you ask him...", post=0.35, marks={"nice": "nice", "ask7": "so"}),
        dict(id="q3", voice="lift", text="Which floor are you going to?", post=0.95, marks={}),
        dict(id="d8", text="He doesn't answer.", post=1.25, marks={"answer": "answer"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

"""Nightmare Minutes EP43, decision: He Can't Say My Name (Djakninn a Myrka, the deacon of Dark River, Iceland). No gore.
Folklore (docs/horror/SLATE.md, story 43): a young man rides home over a frozen river, the ice breaks, and nobody can get through to tell the girl he
promised to fetch. He comes anyway. The dead cannot say God, and God is in her name. She has only one arm in her coat, and that is what saves her.
That the coat is a choice, answered at the very end, and the wooden tag are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

FX, YX, RV = 300.0, 600.0, 62.0                                 # as in myrka.py
GX, GY = YX - 0.95, 6.9
MOONL, WARM, BLUE, DAY = (0.62, 0.77, 1.0), (1.0, 0.76, 0.52), (0.34, 0.50, 0.90), (1.0, 0.93, 0.84)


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


SHOTS = (("0", "a2-0.30", "hook"), ("a2-0.30", "b1-0.30", "tag"), ("b1-0.30", "m0-0.25", "leave"), ("m0-0.25", "b2-0.30", "vow"), ("b2-0.30", "broke-0.20", "storm"), ("broke-0.20", "b3-0.30", "river"),
         ("b3-0.30", "b4-0.25", "knock"), ("b4-0.25", "b5-0.10", "ask1"), ("b5-0.10", "e1-0.25", "take"), ("e1-0.25", "talk-0.15", "ride"), ("talk-0.15", "e2-0.25", "wide"), ("e2-0.25", "e3-0.25", "breath"), ("e3-0.25", "e4-0.25", "ears"),
         ("e4-0.25", "slip-0.35", "bank"), ("slip-0.35", "f2-0.25", "spot"), ("f2-0.25", "dead-0.20", "name"), ("dead-0.20", "f3-0.25", "side"), ("f3-0.25", "one-0.15", "gate"), ("one-0.15", "m3-0.25", "grave"),
         ("m3-0.25", "w1-0.10", "ask2"), ("w1-0.10", "rw1", "run"), ("rw1", "g1-0.10", "ask2"),
         ("g1-0.10", "g2-0.25", "ring"), ("g2-0.25", "g3-0.25", "charge"), ("g3-0.25", "g4-0.25", "edge"), ("g4-0.25", "off", "tug"), ("off", "h1-0.25", "fall"),
         ("h1-0.25", "h2-0.25", "morn"), ("h2-0.25", "h3-0.25", "cut"), ("h3-0.25", "end+9", "door"))
FARM, VALLEY, YARD = ("hook", "tag", "vow", "storm", "knock", "ask1", "take", "name", "door"), ("leave", "river", "ride", "wide", "breath", "ears", "bank", "spot", "side", "cut"), ("gate", "grave", "ask2", "run", "ring", "charge", "edge", "tug", "fall", "morn")
SUNNY = ("leave", "vow", "morn", "cut")
RIDE = ("ride", "breath", "ears", "bank", "spot", "side")          # he stays where he is and the land goes by
Y0 = dict(leave=RV + 4.0, ride=8.0, wide=16.0, breath=24.0, ears=38.0, bank=RV - 6.4, spot=RV + 1.5, side=RV + 12.0)    # where the horse is when the shot begins
SPEED = dict(leave=1.7, ride=1.7, wide=1.7, breath=1.6, ears=1.5, bank=1.5, spot=0.9, side=1.3)


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def going(T, w, t):
    """Where the horse is on the trail."""
    a = next(T(p) for p, q, n in SHOTS if n == w)
    return Y0[w] + SPEED[w] * (t - a)


def build(st):
    import bpy
    import birch as BI
    import myrka as Y
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 1600
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = Y.mats()
    rng = random.Random(4)
    st.land = Y.Land(m, rng)
    st.river = Y.River(m, st.land.root)
    st.yard = Y.Yard(sc, m, rng)
    n0 = set(bpy.data.objects)
    rocks = [Y.D.rock_mesh(random.Random(40 + k), m["stone"], 0.8) for k in range(5)]
    st.hinge, st.lamp = Y.I.farm(m["ground"], rocks, rng, sc)
    Y.bx("fh_peg", (FX - 0.575, 1.05, 1.80), (0.05, 0.36, 0.09), m["oak"] if "oak" in m else m["pend"], None, 0.006)
    for q in (-0.10, 0.10):
        Y.D.tube("fh_peg", [Y.Vector((FX - 0.56, 1.05 + q, 1.80)), Y.Vector((FX - 0.50, 1.05 + q, 1.80)), Y.Vector((FX - 0.485, 1.05 + q, 1.83))], 0.009, m["iron"], None)
    st.farm = [o for o in bpy.data.objects if o not in n0 and o.type != "LIGHT"]
    g = bpy.data.objects["i_snowhome"].data                     # no snow through the floor of the passage
    for v in g.vertices:
        if abs(v.co.x - FX) < 0.72 and -0.02 < v.co.y < 3.4:
            v.co.z -= 0.35
    st.shade = Y.Shade(st.m["coat"])
    st.horse, st.man = Y.Horse(sc, m), Y.Deacon(m)
    st.her = Y.fam(Y.rider(m))
    st.tag, st.coat, st.bit = Y.Tag(m), Y.Coat(m), Y.Coat(m, "y_coat2")
    st.hand = {k: Y.myhand("me" + k, m, s, red) for k, s, red in (("l", -1, False), ("r", 1, True))}
    st.br, st.puff = Y.I.Breath(), Y.E.Puffs("y_puff", 10, True)
    st.moon, st.stars, st.snow = Y.CN.Moon(m), Y.CN.stars(2, 520), Y.CN.Snow()
    st.W = BI.words(EP["slug"], ("m0", "m1", "m2", "m3"))
    st.area = [Y.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def hold(h, at, F, n, gap, k=0.90, rest=(0.62, 0.74, 0.84)):
    """Finger and thumb of a hand (scaled by k) on something small. Returns the matrix of its wrist."""
    import bengal as B
    import gloam as Z
    from mathutils import Vector as V3
    Z.pinch(h, at, F, n, gap, rest)
    key = (h.name if hasattr(h, "name") else id(h), round(gap, 4))
    R = B.grip(V3((0, 0, 0)), V3(F), V3(n))
    return B.grip(V3(at) - R.to_3x3() @ Z._PIN[key][3] * k, V3(F), V3(n))


def animate(st, f):
    import bpy
    import bengal as B
    import birch as BI
    import myrka as Y
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    CM = f["cam"]
    cam = tuple(CM.translation)
    R3 = CM.to_3x3().normalized()
    aim = lambda d: V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()    # noqa: E731
    talk = BI.talk(st.W, t) if w in ("hook", "vow", "spot", "ask2") else 0.0
    day = w in SUNNY
    # ---- sky and light from it
    if day:
        st.sky((0.78, 0.46, 0.34), (0.13, 0.26, 0.52), 0.62)
        BI.mist((0.40, 0.33, 0.36))
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 4.0, (1.0, 0.76, 0.54), 0.03
        d = dict(leave=(0.80, 0.18, -0.34), vow=(0.62, 0.52, -0.42), morn=(-0.60, 0.42, -0.36), cut=(0.78, -0.10, -0.32))[w]
        ex = -0.30
    else:
        st.sky((0.075, 0.110, 0.190), (0.012, 0.022, 0.050), 1.0)
        BI.mist((0.075, 0.105, 0.170))
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 3.0, (0.72, 0.83, 1.0), 0.02
        d = (0.35, 0.55, -0.50) if w in FARM else (0.30, -0.72, -0.44) if w in VALLEY else (0.42, 0.62, -0.50)
        ex = 0.45
    if w in ("spot", "side"):
        st.sun.data.energy = 0.35 + 1.55 * ease(t, T("moon-0.25"), T("moon+0.45"))
        st.sun.data.energy *= 0.80 if w == "side" else 1.0
        d = (-0.34, 0.66, -0.52) if w == "spot" else (0.55, 0.30, -0.45)
    if w == "run":                                              # the moon is behind me, so my shadow runs ahead
        d = (-0.13, -0.80, -0.40)
    if w in ("charge", "edge", "tug", "fall", "ring"):
        d = (-0.62, -0.40, -0.55) if w != "ring" else d
    if w == "storm" or w == "river":
        st.sun.data.energy = 1.1
        st.sky((0.050, 0.066, 0.105), (0.020, 0.030, 0.052), 1.0), BI.mist((0.055, 0.070, 0.108))
    st.sun.matrix_world = aim(d)
    st.sc.view_settings.exposure = ex
    st.cam_o.data.dof.aperture_fstop = 5.6
    for a in st.area:
        a.data.energy = 0.0
    st.lamp.energy = 0.0
    night = not day and w not in ("storm", "river")
    st.moon.set(cam, *(((0.10, 1, 0.30),) if w in ("ride", "wide", "breath", "ears", "bank") else ((-0.32, 1, 0.42),) if w in ("gate", "ask2") else (None,)))
    st.stars.hide_render = st.stars.hide_viewport = not night
    st.stars.location = cam
    wind = (3.6, -1.5, -1.6) if w in ("storm", "river") else (0.25, -0.35 - SPEED.get(w, 0) * (w in RIDE), -0.55)
    st.snow.set(t, cam if w not in SUNNY + ("knock", "door", "tag", "name") else None, wind, (9.0, 14.0, 9.0) if w not in ("storm", "river") else (4.6, 5.4, 4.6), 1.5 if w in ("storm", "river") else 1.7 if w not in ("hook", "ask1", "take") else 3.6)
    # ---- the places
    Y.show(st.farm, w in FARM)
    gone = going(T, w, t) if w in RIDE else 0.0
    down = max(float(Y.height([0.0], [gone + 0.10])[0]), -Y.DROP - 0.02) if w in RIDE else 0.0
    st.land.set(w in VALLEY, cam, gone, down)
    st.river.set(w in ("leave", "river", "wide", "ears", "bank", "spot", "side", "cut", "breath", "ride"), dict(river=ease(t, t0 - 0.2, t0 + 1.8), cut=0.85).get(w, 0.0), t, 0.5 * (t - t0) if w == "river" else 0.0)
    gr = 0.0
    if w == "fall":
        gr = 0.998 * ease(t, T("off+1.15"), T("off+2.2"))
    st.yard.set(w in YARD, 0.998 if w == "morn" else gr, t - T("off+0.95") if w == "fall" and t > T("off+0.95") else None)
    if w in YARD:
        pull = 0.0
        if w == "ring":
            a = T("ring-0.30")
            q = max(0.0, t - a)
            pull = min(1.0, q / 0.25) * (0.5 - 0.5 * C(2 * PI * q / 1.15))
            st.yard.ring(0.62 * S(2 * PI * q / 1.15 - 0.5) * min(1, q / 0.4), (YX + 0.30, -0.27, 1.64 - 0.26 * pull), t)
        elif w in ("charge", "edge", "tug"):
            st.yard.ring(0.40 * math.exp(-0.25 * (t - t0)) * S(5.4 * t), None, t)
        else:
            st.yard.ring(0.0, None, t)
    # ---- away with everything that has no part in this shot
    st.man.hide(), st.tag.set(), st.coat.set(), st.bit.set(), Y.show(st.her, False), Y.show(st.horse.objs(), False)
    for h in st.hand.values():
        h.place()
    for i in range(10):
        st.puff.set(i, (0, 0, -300), (0, 0, 0), 0.1, 0.0, (1, 1, 1))
    st.br.set(CM, t, 0.0)
    H_, D_ = st.horse, st.man
    # ---- the door of the farm
    if w in FARM:
        op = 100.0
        if w in ("knock", "door"):
            op = 0.0
            for k in ("late_",) if w == "door" else ("knock",):
                for j in range(3):
                    q = t - T(k) - 0.04 - 0.31 * j
                    op += 0.5 * math.exp(-max(0, q) * 16) * S(60 * q) * (q > 0)
            if w == "door":
                op += 7.0 * ease(t, T("right-0.05"), T("end"))
        if w == "storm":
            op = 0.0
        st.hinge.rotation_euler = (0, 0, math.radians(op))
        inside = w not in ("vow", "storm")
        st.lamp.energy = (0.0 if w in ("storm", "vow") else 9.0 if w in ("tag", "name", "ask1", "take") else 20.0) * (1 + 0.05 * S(7 * t) * S(3.1 * t))
        if w in ("knock", "door"):
            fill(st, 0, (FX + 0.35, 2.7, 1.95), (FX - 0.1, 0, 1.1), 0.4, 17, WARM)
        elif inside:
            fill(st, 0, (FX + 0.30, 1.6, 1.9), (FX, -0.9, 1.3), 0.4, 7, WARM), fill(st, 1, (FX - 1.6, -2.4, 2.6), (FX, -0.9, 1.5), 0.6, 50, MOONL)
        if w in ("knock", "door"):                              # somebody stands before the gaps in the door
            D_.stand(tr((FX + 0.03, -0.62, 0.0)) @ rot(PI, 4, "Z"), slip=-0.10, nod=0.05)
        if w == "knock":                                        # her coat, on its peg
            st.coat.set((FX - 0.500, 1.15, 1.80), (FX - 0.475, 1.02, 0.66), 0.055, 0.17, (1, 0, 0), 0.02, 0.0)
    if w in ("hook", "ask1", "take"):
        M = tr((FX, -0.95 if w != "take" else -0.78, 0.0)) @ rot(PI, 4, "Z")
        Rm = M.to_3x3()
        k = 1.0 if w != "hook" else 0.75 + 0.25 * ease(t, 0.3, T("a1"))
        p = M @ V3((-0.33, -0.36 + 0.06 * (1 - k), 1.13 + 0.01 * S(0.9 * t)))
        if w == "ask1":
            q = ease(t, T("hand-0.45"), T("hand+0.25"))
            p = M @ V3((-0.24 - 0.09 * q, -0.10 - 0.28 * q, 0.86 + 0.29 * q))
        fw, pn = Rm @ V3((0.05, -0.95, 0.28)), Rm @ V3((-0.15, -0.25, 0.95))
        if w == "take":
            g = ease(t, t0 + 0.05, t0 + 0.65)
            p = V3((FX + 0.105, -0.24 - 0.12 * (1 - g), 1.165))
            fw, pn = V3((-0.30, 0.94, 0.06)), V3((-0.20, -0.02, 0.97))
        D_.stand(M, hands=(B.grip(p, fw, pn), None), hint=(0.6, 0.4, -0.7), nod=0.10 if w != "take" else 0.20, tilt=0.05 * ease(t, 0.5, 2.5) if w == "hook" else 0.0, jaw=0.7 * talk, slip=-0.10, lids=0.95)
        g = ease(t, t0 + 0.35, t0 + 1.0) if w == "take" else 0.0
        D_.g.hands[0].set((0.14 + 0.62 * g, 0.10 + 0.70 * g, 0.14 + 0.72 * g, 0.22 + 0.72 * g), 0.2 + 0.35 * g)
    if w == "ask1":                                             # one arm in; the other sleeve still hangs
        gr_ = ease(t, T("arm-0.35"), T("arm+0.20"))
        h = st.hand["r"]
        h.set((0.30, 0.34, 0.40, 0.46), 0.30)
        at = CM @ V3((0.126, -0.135 - 0.15 * (1 - gr_), -0.53 + 0.08 * (1 - gr_)))
        h.place(B.grip(at, R3 @ V3((-0.34, 0.62, -0.70)), R3 @ V3((-0.72, -0.62, -0.20))))
        l_ = st.hand["l"]
        q = CM @ V3((-0.108, -0.100 + 0.006 * S(1.7 * t), -0.50))
        l_.place(hold(l_, q, R3 @ V3((0.50, 0.60, -0.62)).normalized(), R3 @ V3((0.62, -0.62, 0.20)).normalized(), 0.016))
        st.coat.set(tuple(q + R3 @ V3((0.0, 0.010, 0.0))), tuple(CM @ V3((-0.085, -0.62, -0.42))), 0.030, 0.090, tuple(R3 @ V3((0, 0, 1))), 0.02, t, 0.12)
    if w == "take":
        g = ease(t, t0 - 0.1, t0 + 0.60)
        h = st.hand["r"]
        h.set((0.42, 0.46, 0.50, 0.55), 0.35)
        h.place(B.grip(V3((FX + 0.020, 0.10 - 0.14 * g, 1.262 - 0.030 * g)), V3((0.30, -0.93, -0.14)), V3((0.18, 0.02, -0.98))))
    if w in ("tag", "name"):                                    # the little thing he carved, in my left hand
        P = CM @ tr((0.004, -0.012, -0.300)) @ rot(-0.12, 4, "X") @ rot(0.05 + 0.02 * S(1.1 * t), 4, "Z")
        st.tag.set(P)
        l_ = st.hand["l"]
        k = ease(t, T("gud-0.10"), T("gud+0.55")) if w == "name" else 0.0
        Rp = P.to_3x3().normalized()
        q = P @ V3((-0.047 + 0.0385 * k, -0.016 + 0.0145 * k, 0.0))
        l_.place(hold(l_, q, (Rp @ V3((0.86, 0.42, -0.10))).normalized(), (Rp @ V3((0.12, 0.10, 0.98))).normalized(), 0.0085, 0.90, (0.02, 0.16, 0.34)))
        D_.stand(tr((FX, -0.95, 0.0)) @ rot(PI, 4, "Z"), hands=(B.grip(V3((FX + 0.17, -0.50, 1.16)), V3((-0.05, 0.95, 0.28)), V3((0.15, 0.25, 0.95))), None), hint=(0.6, 0.4, -0.7), nod=0.10, slip=-0.10)
        D_.g.hands[0].set((0.14, 0.10, 0.14, 0.22), 0.2)
        fill(st, 2, tuple(CM @ V3((-0.25, 0.30, 0.05))), tuple(P.translation), 0.15, 0.30, (1.0, 0.88, 0.74))
    # ---- on the horse
    if w in ("leave", "ride", "wide", "breath", "ears", "bank", "spot", "side", "vow"):
        Y.show(H_.objs(), True)
        if w == "vow":
            H_.ride(FX - 0.1, -3.4, 62.0, 0.0, 0.0, 0.0, nod=3 + 2 * S(0.9 * t), t=t)
            k = f["cam"].translation
            D_.ride(H_, t, alive=True, yaw=-0.52, nod=0.22, tilt=0.06, gaze=(-0.04, 0.04), jaw=0.8 * talk, smile=0.75, slip=-0.12)
            fill(st, 0, (FX + 1.4, -5.6, 2.6), (FX, -3.4, 1.9), 0.8, 60, DAY)
            for i in range(4):                                  # he breathes, and so does the horse
                q = (t * 0.45 + i * 0.5) % 1.0
                a = D_.eye + V3((0.02, -0.03, -0.10)) if i < 2 else H_.bits[1] + V3((0, 0, -0.02))
                dr = V3((0.10, -0.30, 0.03))
                st.puff.set(i, tuple(a + dr * q), cam, 0.03 + 0.12 * q, 0.34 * S(PI * min(1, q * 1.4)) * (q < 0.71), (0.86, 0.82, 0.80), 0.4 * t)
        else:
            far = going(T, w, t)
            x, y, z = 0.0, 0.0 if w in RIDE else far, 0.0
            if w == "leave":
                z = max(float(Y.height([x], [y + 0.10])[0]), -Y.DROP - 0.02)
            hr = ("rein", "rein")
            H_.ride(x, y, 180.0, far, 0.0, 1.0 if w != "spot" else 0.8, nod=2 * S(1.3 * t), t=t, z=z)
            kw = dict(slip=-0.42)
            if w == "leave":
                k = ease(t, t0 + 0.4, t0 + 1.0)
                Rm = H_.saddle.to_3x3()
                p = H_.saddle @ V3((0.36 + 0.10 * S(7 * t), 0.02, 1.70 + 0.62 * k))
                D_.g.hands[1].set((0.10, 0.08, 0.10, 0.14), 0.1)
                hr = ("rein", B.grip(p, Rm @ V3((0.15 * S(7 * t), 0.0, 1.0)), Rm @ V3((0, 1.0, 0))))
                kw = dict(alive=True, slip=0.0, yaw=0.5)
            if w == "ears":
                k = ease(t, T("lets-0.05"), T("lets+0.55"))
                if k > 0.02:
                    D_.ride(H_, t, hands=(None, None), **kw)
                    bpy.context.view_layer.update()
                    hr = (D_.ear(0, k), D_.ear(1, k))
                kw["nod"] = 0.12 * k
            if w in ("bank", "spot"):
                kw["slip"] = -0.42 + 1.42 * path(t, (T("slip+0.10"), 0.0), (T("slip+0.62"), 0.62), (T("slip+1.2"), 0.55), (T("moon"), 0.60), (T("moon+0.6"), 1.0)) if w == "spot" else -0.42
                kw["nod"] = 0.30 * ease(t, T("slip+0.0"), T("slip+0.6")) if w == "spot" else 0.05
                if w == "spot":
                    kw["yaw"] = 0.34 * ease(t, T("ga2-0.15"), T("ga2+0.8"))
                    kw["jaw"] = 0.6 * talk
            if w == "side":
                kw = dict(slip=-0.20, yaw=1.22 * ease(t, t0 - 0.2, T("f2_e")), nod=0.05, gaze=(0.35, 0.0), lids=0.95)
            D_.ride(H_, t, hands=hr, **kw)
            if w == "ears":
                for i in (0, 1):
                    D_.g.hands[i].set((0.20, 0.16, 0.18, 0.26), 0.15)
            k = 0.62 + 0.32 * ease(t, T("moon-0.25"), T("moon+0.45")) if w == "spot" else 0.0
            st.m["bonek"].default_value = 0.03 * k * (0.3 + 0.7 * ease(t, T("moon-0.25"), T("moon+0.45"))) if w == "spot" else 0.0
            if w == "wide":
                Y.show(st.her, True)
                st.her[0].matrix_world = H_.saddle
            if w in ("ride", "breath", "ears", "bank"):         # my right arm round him
                h = st.hand["r"]
                h.set((0.62, 0.66, 0.72, 0.78), 0.45)
                p = H_.saddle @ V3((-0.235, 0.04, 1.690))
                Rs = H_.saddle.to_3x3()
                h.place(B.grip(p, Rs @ V3((0.30, -0.95, 0.02)), Rs @ V3((0.95, 0.30, -0.05))))
                st.br.set(CM, t, 1.35 if w == "breath" else 0.8, 0.0, 0.6)
            if w in ("ride", "breath", "ears", "bank"):
                fill(st, 0, (-1.1, y - 1.7, z + 3.3), (0, y, z + 1.9), 0.6, 17, MOONL)
            if w == "spot":
                q = ease(t, T("moon-0.25"), T("moon+0.45"))
                fill(st, 0, (0.9, y - 1.6, z + 3.0), (0, y, z + 2.0), 0.4, 2 + 2.5 * q, MOONL)
            if w == "side":
                fill(st, 0, (-1.6, y + 0.5, z + 2.5), (0, y, z + 2.0), 0.5, 5, MOONL)
            if w == "wide":
                fill(st, 0, (-7, y - 9, 7), (0, y, 1.4), 2.0, 700, MOONL)
    # ---- between the crosses
    if w == "ask2":
        Y.show(H_.objs(), True)
        H_.ride(YX + 0.90, 4.3, 24.0, 0.0, 0.0, 0.0, nod=4 + 2 * S(0.8 * t), t=t)
        M = tr((YX - 0.10, 3.5, -0.02)) @ rot(0.04, 4, "Z")
        rein = H_.bits[0] + V3((-0.10, -0.12, -0.16))
        q = (V3((YX + 0.30, 3.98, 1.28)) - M.translation)
        D_.stand(M, hands=(None, B.grip(V3((YX + 0.20, 3.38, 1.22)), V3((0.55, 0.25, 0.45)).normalized(), V3((-0.5, 0.2, 0.6)))), hint=(0.75, 0.45, -0.6), nod=0.12, tilt=0.05, jaw=0.7 * talk, slip=-0.10, gaze=(0, 0.05))
        D_.g.hands[1].set((1.0, 1.03, 1.06, 1.1), 0.85)
        fill(st, 0, (YX - 1.6, 1.6, 2.8), (YX, 4.2, 1.5), 0.8, 70, MOONL)
        st.br.set(CM, t, 0.9, 0.0, 0.9)
    st.shade.set(w == "run", CM.translation.x, CM.translation.y + 0.10, 0.0, 9.4 * t, 1 - 0.92 * ease(t, T("horse+0.35"), T("horse+0.85")))
    if w == "run":
        a, b = T("horse-0.45"), T("horse+0.75")
        k = min(1.0, max(0.0, (t - a) / (b - a)))
        e = 1 - (1 - k) ** 1.6
        X0, Y1 = YX + 9.0, -15.0
        hx, hy = X0 + (YX + 0.25 - X0) * e, -12.2 - 1.6 * S(PI * 0.5 * e)
        hd = 270 - 58 * ease(e, 0.62, 1.0)
        dist = 9.2 * e
        Y.show(H_.objs(), t > a - 0.1)
        H_.ride(hx, hy, hd, 6 * k + dist, 1.0 - ease(k, 0.75, 1.0), 1.0 - ease(k, 0.85, 1.0), brace=0.7 * ease(k, 0.72, 0.95) * (1 - ease(t, b, b + 0.4)), t=t, wind=0.7 * (1 - ease(k, 0.6, 1.0)))
        if t > a - 0.1:
            r = ease(t, T("got1+0.1"), T("got1+1.2"))
            Rs = H_.saddle.to_3x3()
            hd_ = (None if r < 0.02 else B.grip(H_.saddle @ V3((-0.22 - 0.36 * r, -0.30 - 0.06 * r, 1.58 + 0.08 * r)), (Rs @ V3((-0.90, -0.42, -0.10))).normalized(), Rs @ V3((-0.10, 0.0, 0.99))))
            D_.ride(H_, t, hands=(hd_ if hd_ is not None else "rein", "rein"), lean=0.06 * r, slip=-0.05, nod=0.16 * r, lids=0.95, yaw=-0.80 * ease(t, b - 0.3, b + 0.4))
            if r >= 0.02:
                D_.g.hands[0].set((0.14, 0.10, 0.14, 0.22), 0.2)
            fill(st, 0, (YX - 1.8, -9.6, 3.6), (YX + 0.2, -12.5, 1.8), 0.8, 22 * ease(t, a, b), MOONL)
        st.br.set(CM, t * 1.6, 1.2, 0.0, 0.7)
    if w == "ring":
        h = st.hand["r"]
        h.set((1.00, 1.03, 1.06, 1.10), 0.85)
        q = max(0.0, t - T("ring-0.30"))
        z = 1.64 - 0.26 * min(1.0, q / 0.25) * (0.5 - 0.5 * C(2 * PI * q / 1.15))
        c = V3((YX + 0.30, -0.27, z))
        fw, pn = V3((-0.30, 0.62, 0.45)).normalized(), V3((-0.88, -0.40, -0.05)).normalized()
        h.place(B.grip(c - fw * 0.066 - pn * 0.026, fw, pn))
        fill(st, 0, (YX - 0.7, -1.5, 2.0), (YX + 0.3, -0.2, 1.9), 0.4, 11, MOONL), fill(st, 1, (YX + 1.3, -1.4, 1.2), (YX + 0.3, 0, 2.1), 0.4, 5, WARM)
        st.br.set(CM, t, 1.0, 0.0, 0.9)
    if w == "charge":                                           # he comes
        a, b = T("runs-0.25"), T("grab+0.05")
        k = min(1.0, max(0.0, (t - a) / (b - a)))
        y = 5.0 - 4.15 * k ** 1.15
        Y.show(H_.objs(), True)
        H_.ride(YX + 0.95 + 1.1 * (t - t0), 5.4 + 1.6 * (t - t0), 150.0, 1.7 * (t - t0), 0.0, 1.0, yaw=0, t=t)
        M = tr((YX - 0.04, y, -0.02))
        g = ease(t, T("grab-0.55"), T("grab+0.05"))
        c = ease(t, a + 0.05, a + 0.35)
        if c < 1:                                               # first his hands are still on his ears
            D_.stand(M, nod=0.25)
            bpy.context.view_layer.update()
            hh = [D_.ear(0, 1.0), D_.ear(1, 1.0)]
        reach = [B.grip(M @ V3((s * (0.24 - 0.02 * g), -0.40 - 0.16 * g, 1.28 + 0.08 * g + 0.03 * S(9 * t + s))), V3((-s * 0.10, -0.95, 0.12)), V3((-s * 0.62, 0.0, -0.75))) for s in (-1, 1)]
        if c < 1:
            hh = [Matrix.LocRotScale(p.to_translation().lerp(q.to_translation(), c), p.to_quaternion().slerp(q.to_quaternion(), c), None) for p, q in zip(hh, reach)]
        else:
            hh = reach
        D_.stand(M, walk=(5.0 - y) if k < 1 else None, hands=tuple(hh), hint=(0.75, 0.35, -0.55), nod=0.16, slip=-0.10, jaw=0.25 * c, lids=1.0, feet=((-0.12, -0.16, 0, 0), (0.12, 0.10, 0.1, 0)))
        for h in D_.g.hands:
            h.set((0.22 + 0.70 * g, 0.18 + 0.78 * g, 0.22 + 0.78 * g, 0.30 + 0.74 * g), 0.15 + 0.6 * g)
        fill(st, 0, (YX - 1.3, -0.9, 2.7), (YX, 2.2, 1.5), 0.7, 34, MOONL)
        if g > 0.35:
            c_ = M @ V3((0, -0.60, 1.36))
            st.coat.set(tuple(c_), tuple(CM @ V3((0.0, -0.44, -0.20))), 0.22, 0.30, (0, 0, 1), 0.05, t, 0.05)
    if w in ("edge", "tug", "fall"):                            # the grave lies behind him, along the path
        ex_ = GX + 0.44 + 0.20
        sway = S(3.1 * t) + 0.8 * max(0.0, S(4.3 * t)) ** 3
        M0 = tr((ex_ + 0.55 * (1 - ease(t, t0 - 0.2, T("g3_e"))) if w == "edge" else ex_, GY - 0.05, -0.02)) @ rot(PI / 2, 4, "Z")
        u = 0.62 * max(0.0, t - T("off") - 0.10) if w == "fall" else 0.0
        fa = path(u, (0.0, 0.30), (0.30, 0.66), (0.72, 0.22)) if w == "fall" else 0.20 + 0.03 * sway + (0.08 * ease(t, T("g4"), T("g5")) if w == "tug" else 0.0)
        drop = 12.0 * max(0.0, u - 0.28) ** 2
        M = M0 @ tr((0, 0.0, -min(drop, 2.6))) @ rot(-fa, 4, "X") @ tr((0, -0.55 * min(1, u * 0) if w == "fall" else 0, 0)) if drop < 6 else None
        if w == "fall" and M is not None:                       # backwards over the edge, then straight down
            M = tr((-0.56 * ease(u, 0.06, 0.46), 0, 0)) @ M
        if gr > 0.97:
            M = None
        if M is not None:
            hs = []
            for s in (-1, 1):
                p = M @ V3((s * 0.165, -0.53 + 0.035 * sway, 1.345 + 0.18 * min(1, u * 2)))
                fw = (M.to_3x3() @ V3((-s * 0.30, -0.92, -0.10 + 0.5 * min(1, u * 2)))).normalized()
                hs.append(B.grip(p, fw, (M.to_3x3() @ V3((-s * 0.45, 0.0, -0.88))).normalized()))
            D_.stand(M, hands=tuple(hs), hint=(0.75, 0.35, -0.55), nod=0.24 + 0.2 * min(1, u), jaw=0.15 + 0.5 * min(1, u * 3), slip=-0.10 if w != "fall" else 0.0, lids=1.0, feet=((-0.13, -0.10, 0, 0), (0.13, 0.12, 0.1, 0)))
            for h in D_.g.hands:
                h.set((0.95, 1.0, 1.03, 1.06), 0.8)
            c = M @ V3((0, -0.585 + 0.035 * sway * (w != "fall"), 1.335 + 0.18 * min(1, u * 2)))
            if w != "fall":
                st.coat.set(tuple(c), tuple(CM @ V3((0.02 * sway, -0.40, -0.16))), 0.17, 0.30, (0, 0, 1), 0.045 - 0.03 * ease(t, T("g4"), T("g5")), t, 0.05)
            else:
                e = CM @ V3((0.0, -0.40, -0.16))
                d_ = (e - c)
                k = ease(u, -0.05, 0.40)
                c.x = max(c.x, GX - 0.22)
                e2 = c + V3((0.62 - 0.52 * ease(u, 0.22, 0.52), 0.10 * S(7 * t), 0.42 + 0.30 * ease(u, 0.30, 0.55)))
                st.coat.set(tuple(c), tuple(e.lerp(e2, k)), 0.17, 0.30, (0, 0.25, 1), 0.03 - 0.10 * k, t, 0.30 * k)
        fill(st, 0, (GX + 1.9, GY - 1.6, 2.9), (GX + 0.6, GY, 1.4), 0.7, 30, MOONL)
        if w != "fall" or u < 0.1:
            st.br.set(CM, t * 1.3, 0.8, 0.0, 1.0)
    if w == "morn":                                             # what is left of it
        st.bit.set((GX + 0.20, GY - 0.42, -0.02), (GX + 0.54, GY - 0.80, 0.10 + 0.02 * S(1.7 * t)), 0.045, 0.16, (0, 0, 1), -0.07, t, 0.12)
        fill(st, 0, (GX + 2.2, GY - 3.0, 2.8), (GX, GY, 0.2), 1.2, 40, DAY)
    if w == "vow" or w == "leave":
        pass


FOCUS = dict(hook=(FX, -0.95, 1.6), leave=(0, RV + 6, 0.2), vow=(FX, -3.3, 2.0), storm=(FX, 0, 1.6), river=(0, RV + 6, -1.7), knock=(FX, 0.1, 1.2), ask1=(FX, -0.7, 1.4), take=(FX + 0.1, 0.1, 1.2),
             gate=(YX, 0, 1.6), grave=(GX, GY, 0), ask2=(YX, 4.0, 1.5), run=(YX + 0.2, -12.0, 1.9), ring=(YX + 0.3, -0.25, 1.8), charge=None, edge=(GX + 0.6, GY, 1.5), tug=(GX + 0.6, GY, 1.5), fall=(GX + 0.4, GY, 0.6), morn=(GX + 0.4, GY - 0.6, 0.1), cut=(0, RV + 8, -1.7), door=(FX, 0.1, 1.2))


def focus(st, f):
    from mathutils import Vector as V3
    T, t = st.T, f["t"]
    w, a, _ = shot(T, t)
    if w in ("tag", "name"):
        return 0.30
    if w == "charge":
        k = min(1.0, max(0.0, (t - T("runs-0.25")) / (T("grab+0.05") - T("runs-0.25"))))
        p = (YX, 5.0 - 4.15 * k ** 1.15, 1.5)
    elif w in Y0 and w != "leave":
        y = 0.0 if w in RIDE else going(T, w, t)
        p = dict(ride=(0, y - 0.1, 1.9), breath=(0, y, 1.9), ears=(0, y, 1.95), bank=(0, y, 1.9), spot=(0, y - 0.1, 0.3), side=(0, y, 0.3), wide=(0, y, 1.5))[w]
    else:
        p = FOCUS[w]
    return max(0.12, -(f["cam"].inverted() @ V3(p)).z)


def movers(st):
    import myrka as Y
    mesh = lambda *r: [o for q in r for o in Y.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    d = dict(man=[o for o in st.man.parts() if o.type == "MESH" and not o.name.startswith(("y_rein",))], horse=[o for o in st.horse.objs() if o.type in ("MESH", "CURVE")], handl=mesh(st.hand["l"].root), handr=mesh(st.hand["r"].root), tag=mesh(st.tag.root), coat=[st.coat.o])
    return d, ("y_rein", "y_puff", "c_flake", "c_moon", "y_snow", "y_land", "y_yard", "y_coat", "y_cord", "breath", "i_snowhome", "y_her", "y_far", "y_fill", "y_clod")


CAMERA = [
    ("0.0", *look((FX + 0.05, 1.85, 1.52), (FX + 0.02, -1.2, 1.36), 27)), ("a2-0.30", *look((FX + 0.04, 0.95, 1.56), (FX + 0.02, -1.0, 1.46), 33)),
    ("a2-0.30", *look((FX + 0.10, 0.62, 1.50), (FX + 0.02, -1.0, 1.20), 38, "cut")), ("b1-0.30", *look((FX + 0.09, 0.58, 1.50), (FX + 0.02, -1.0, 1.21), 40)),
    ("b1-0.30", *look((1.9, RV - 7.0, 1.75), (0.3, RV + 9.0, 0.10), 30, "cut")), ("m0-0.25", *look((1.8, RV - 6.7, 1.85), (0.2, RV + 11.0, 0.10), 33)),
    ("m0-0.25", *look((FX + 1.05, -5.35, 1.62), (FX + 0.02, -3.55, 1.98), 38, "cut")), ("b2-0.30", *look((FX + 0.98, -5.15, 1.64), (FX + 0.02, -3.55, 2.02), 42)),
    ("b2-0.30", *look((FX - 2.6, -11.0, 1.7), (FX + 0.7, 0.0, 2.0), 27, "cut")), ("broke-0.20", *look((FX - 2.4, -10.4, 1.7), (FX + 0.7, 0.0, 2.0), 28)),
    ("broke-0.20", *look((1.2, RV - 7.0, 3.2), (-0.8, RV + 9.0, -2.0), 25, "cut")), ("b3-0.30", *look((1.0, RV - 6.0, 3.0), (-0.9, RV + 9.0, -2.0), 27)),
    ("b3-0.30", *look((FX + 0.22, 2.85, 1.50), (FX - 0.08, 0.0, 1.16), 23, "cut")), ("b4-0.25", *look((FX + 0.18, 2.55, 1.50), (FX - 0.08, 0.0, 1.16), 25)),
    ("b4-0.25", *look((FX + 0.04, 0.82, 1.56), (FX + 0.01, -1.0, 1.34), 24, "cut")), ("c1-0.35", *look((FX + 0.04, 0.74, 1.56), (FX + 0.01, -1.0, 1.36), 25)), ("b5-0.10", *look((FX + 0.03, 0.66, 1.56), (FX + 0.01, -1.0, 1.36), 26)),
    ("b5-0.10", *look((FX + 0.02, 0.52, 1.60), (FX + 0.05, -0.12, 1.24), 32, "cut")), ("e1-0.25", *look((FX + 0.03, 0.44, 1.58), (FX + 0.05, -0.14, 1.23), 36)),
    ("e1-0.25", *look((0.20, -0.80, 2.28), (0.12, 5.0, 1.62), 21, "cut")), ("talk-0.15", *look((0.18, -0.74, 2.28), (0.12, 5.0, 1.68), 22)),
    ("talk-0.15", *look((-7.5, 2.0, 4.6), (0.4, 20.0, 1.3), 30, "cut")), ("e2-0.25", *look((-7.3, 2.6, 4.5), (0.4, 22.0, 1.3), 34)),
    ("e2-0.25", *look((0.30, -0.66, 2.18), (-0.18, 4.0, 1.92), 25, "cut")), ("e3-0.25", *look((0.28, -0.60, 2.18), (-0.18, 4.0, 1.94), 27)),
    ("e3-0.25", *look((0.04, -0.86, 2.26), (-0.12, 5.0, 1.98), 25, "cut")), ("e4-0.25", *look((0.04, -0.76, 2.24), (-0.10, 5.0, 2.02), 28)),
    ("e4-0.25", *look((0.24, -0.78, 2.34), (0.16, 5.0, 0.90), 21, "cut")), ("slip-0.35", *look((0.22, -0.72, 2.34), (0.16, 5.0, 1.00), 22)),
    ("slip-0.35", *look((0.06, -0.78, 2.18), (0.0, 0.05, 2.02), 32, "cut")), ("m2_e", *look((0.04, -0.66, 2.18), (0.0, 0.05, 2.07), 37)), ("f2-0.25", *look((0.03, -0.58, 2.20), (0.0, 0.05, 2.12), 42)),
    ("f2-0.25", *look((FX + 0.10, 0.62, 1.50), (FX + 0.02, -1.0, 1.20), 40, "cut")), ("dead-0.20", *look((FX + 0.09, 0.56, 1.50), (FX + 0.02, -1.0, 1.21), 44)),
    ("dead-0.20", *look((-0.74, -0.34, 2.06), (-0.02, -0.02, 2.02), 40, "cut")), ("f3-0.25", *look((-0.72, -0.28, 2.05), (-0.03, -0.02, 2.01), 46)),
    ("f3-0.25", *look((YX + 0.10, -3.40, 1.58), (YX + 0.02, 6.0, 1.36), 23, "cut")), ("one-0.15", *look((YX + 0.10, -2.60, 1.58), (YX + 0.02, 6.0, 1.36), 24)),
    ("one-0.15", *look((YX + 0.34, 3.90, 1.64), (GX + 0.06, GY - 0.10, -0.25), 25, "cut")), ("m3-0.25", *look((YX + 0.12, 4.60, 1.64), (GX + 0.06, GY, -0.60), 27)),
    ("m3-0.25", *look((YX + 0.06, -1.45, 1.56), (YX + 0.10, 4.0, 1.34), 27, "cut")), ("c2-0.35", *look((YX + 0.06, -1.30, 1.56), (YX + 0.10, 4.0, 1.34), 28)), ("c2_e", *look((YX + 0.06, -1.20, 1.56), (YX + 0.10, 4.0, 1.34), 29)),
    ("w1-0.10", *look((YX, -2.2, 1.58), (YX + 0.10, -12.0, 1.10), 24, "cut")), ("horse+0.60", *look((YX + 0.05, -8.2, 1.56), (YX + 0.25, -13.5, 1.70), 25)), ("rw1", *look((YX + 0.08, -9.3, 1.58), (YX + 0.20, -13.5, 1.86), 34)),
    ("rw1", "@c2_e", "cut"), ("g1-0.10", *look((YX + 0.06, -1.18, 1.56), (YX + 0.10, 4.0, 1.34), 29)),
    ("g1-0.10", *look((YX + 0.02, -1.00, 1.48), (YX + 0.28, -0.05, 1.92), 25, "cut")), ("g2-0.25", *look((YX + 0.03, -0.96, 1.48), (YX + 0.28, -0.05, 1.96), 27)),
    ("g2-0.25", *look((YX + 0.02, -1.20, 1.58), (YX - 0.03, 3.0, 1.42), 26, "cut")), ("grab+0.05", *look((YX, -0.80, 1.56), (YX - 0.03, 1.6, 1.44), 27)), ("g3-0.25", *look((YX, -0.62, 1.54), (YX - 0.03, 1.6, 1.46), 28)),
    ("g3-0.25", *look((GX + 2.35, GY - 0.10, 1.56), (GX + 0.5, GY - 0.05, 1.10), 24, "cut")), ("g4-0.25", *look((GX + 1.84, GY - 0.08, 1.55), (GX + 0.5, GY - 0.05, 1.12), 25)),
    ("g4-0.25", *look((GX + 1.74, GY - 0.10, 1.55), (GX + 0.5, GY - 0.06, 1.34), 28, "cut")), ("off", *look((GX + 1.64, GY - 0.10, 1.54), (GX + 0.5, GY - 0.06, 1.34), 31)),
    ("off", *look((GX + 1.80, GY - 0.10, 1.58), (GX + 0.5, GY - 0.05, 1.16), 24, "cut")), ("off+0.95", *look((GX + 1.36, GY - 0.10, 1.62), (GX + 0.10, GY - 0.05, -0.10), 23)), ("h1-0.25", *look((GX + 1.30, GY - 0.10, 1.62), (GX + 0.12, GY - 0.05, 0.05), 25)),
    ("h1-0.25", *look((GX + 1.55, GY - 2.05, 0.92), (GX + 0.26, GY - 0.10, 0.28), 30, "cut")), ("h2-0.25", *look((GX + 1.42, GY - 1.88, 0.84), (GX + 0.30, GY - 0.25, 0.24), 34)),
    ("h2-0.25", *look((4.2, RV - 13.0, 8.0), (-3.0, RV + 24.0, 0.0), 26, "cut")), ("h3-0.25", *look((3.6, RV - 12.4, 7.8), (-3.0, RV + 24.0, 0.0), 28)),
    ("h3-0.25", *look((FX + 0.14, 2.90, 1.50), (FX - 0.12, 0.0, 1.20), 23, "cut")), ("h4", *look((FX + 0.12, 2.70, 1.50), (FX - 0.10, 0.0, 1.20), 24)), ("end+0.1", *look((FX + 0.06, 2.35, 1.51), (FX - 0.04, 0.0, 1.26), 26)),
]

EP = dict(
    slug="deacon", look="myrka", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    spoken={"Garun": "Gah-roon", "Gudrun": "Good-roon"}, cap_y=[("g4-0.10", "off", 1120)],
    black=[("got1+1.60", "rw1")], mute=[("got1+1.75", "rw1")],
    choices=[dict(id="c1", title="YOUR COAT?", a="PUT ON THE OTHER SLEEVE", b="NO TIME. JUST GO.", wrong="a", rewind="rl1", again="rl1", late=("g4-0.10", "off-0.05", "down-0.05", "empty-0.05")),
             dict(id="c2", title="WHAT DO YOU DO?", a="RUN", b="RING THE BELL", wrong="a", rewind="rw1", again="g1-0.15")],
    pairs=[("man", "horse"), ("man", "handl"), ("man", "handr"), ("handl", "handr"), ("handl", "tag"), ("man", "tag"), ("horse", "handr")],
    mix=[
        # a dead man in the open door
        ("arctic_wind", 0, "a2-0.30", 0.26, dict(fade=0.05, fadein=0.02)), ("wool_coat", "a1+0.1", "a1+1.1", 0.14, dict(loop=False, fade=0.4, fadein=0.05, rate=0.8)),
        ("arctic_wind", "a2-0.30", "b1-0.30", 0.17, dict(fade=0.05, fadein=0.05, lp=1400)), ("thread_pull", "a2+0.05", "a2+0.7", 0.16, dict(loop=False, fade=0.3, fadein=0.01)),
        # a week ago, in the last sun
        ("larch_day", "b1-0.30", "b2-0.30", 0.13, dict(fade=0.05, fadein=0.05, lp=2200)), ("hooves_slow", "b1-0.30", "m0-0.25", 0.40, dict(fade=0.05, fadein=0.03, lp=1500)),
        ("horse_breath", "m0-0.20", "m0+1.6", 0.24, dict(loop=False, fade=0.5, fadein=0.03)), ("wool_coat", "m0+2.3", "m0+3.3", 0.12, dict(loop=False, fade=0.4, fadein=0.05)),
        # the storm, and the river goes
        ("arctic_wind", "b2-0.30", "b3-0.30", 0.58, dict(fade=0.06, fadein=0.05)), ("flag_gale", "b2-0.30", "b3-0.30", 0.26, dict(fade=0.06, fadein=0.2, lp=1200)),
        ("ice_groan", "broke-0.75", "b3-0.35", 0.62, dict(loop=False, fade=0.3, fadein=0.05, start=0.9)), ("cave_in", "broke+0.10", "b3-0.35", 0.44, dict(loop=False, fade=0.5, fadein=0.03, start=0.8, lp=2600)),
        *[("ice_knock", f"broke+{0.35 + 0.62 * k:.2f}", f"broke+{1.30 + 0.62 * k:.2f}", 0.40 - 0.05 * k, dict(loop=False, fade=0.3, fadein=0.002, rate=(0.72, 0.86, 0.66, 0.95)[k])) for k in range(4)],
        # and still somebody knocks
        ("hearth", "b3-0.30", "b4-0.25", 0.20, dict(fade=0.05, fadein=0.05)), ("arctic_wind", "b3-0.30", "b4-0.25", 0.13, dict(fade=0.05, fadein=0.05, lp=500)),
        ("door_three", "knock+0.02", "knock+2.0", 0.78, dict(loop=False, fade=0.4, fadein=0.001)), ("latch_door", "b4-0.55", "b4+1.2", 0.34, dict(loop=False, fade=0.5, fadein=0.01)),
        ("arctic_wind", "b4-0.25", "b5-0.10", 0.25, dict(fade=0.05, fadein=0.05)), ("wool_coat", "b4+0.15", "b4+1.3", 0.36, dict(loop=False, fade=0.4, fadein=0.02)), ("wool_coat", "arm-0.35", "arm+0.8", 0.36, dict(loop=False, fade=0.4, fadein=0.02, rate=1.15)),
        ("arctic_wind", "b5-0.10", "e1-0.25", 0.20, dict(fade=0.05, fadein=0.05)), ("hand_ice", "b5+0.30", "e1-0.27", 0.42, dict(loop=False, fade=0.2, fadein=0.005)),
        # the ride
        ("snow_night", "e1-0.25", "e4-0.25", 0.18, dict(fade=0.05, fadein=0.05)), ("hooves_slow", "e1-0.25", "talk-0.15", 0.58, dict(fade=0.05, fadein=0.02, lp=2400)), ("hooves_slow", "talk-0.15", "e2-0.25", 0.26, dict(fade=0.05, fadein=0.02, lp=1000)),
        ("hooves_slow", "e2-0.25", "e3-0.25", 0.50, dict(fade=0.05, fadein=0.02, lp=2200)), ("breath_cold", "e2+0.10", "e2+2.6", 0.34, dict(loop=False, fade=0.4, fadein=0.05)), ("breath_cold", "e2+2.9", "e3-0.27", 0.38, dict(loop=False, fade=0.2, fadein=0.05, rate=1.06)),
        ("hooves_slow", "e3-0.25", "lets+0.2", 0.44, dict(fade=0.4, fadein=0.02, lp=2000)), ("hooves_slow", "lets+0.1", "e4-0.25", 0.22, dict(fade=0.05, fadein=0.3, lp=1200)),
        ("church_bell", "bell-0.30", "e4-0.27", 0.30, dict(loop=False, fade=0.8, fadein=0.02, lp=1300)), ("church_bell", "bell+1.75", "e4+1.2", 0.26, dict(loop=False, fade=0.9, fadein=0.02, lp=1300)),
        ("wool_coat", "lets+0.7", "lets+2.1", 0.50, dict(loop=False, fade=0.4, fadein=0.02, rate=0.9)), ("breath_cold", "lets+1.3", "e4-0.27", 0.28, dict(loop=False, fade=0.2, fadein=0.05, rate=1.2)),
        # over the river, the moon comes out
        ("arctic_wind", "e4-0.25", "f2-0.25", 0.13, dict(fade=0.05, fadein=0.05, lp=1100)), ("ice_hum", "e4-0.25", "f2-0.25", 0.24, dict(fade=0.05, fadein=0.1)), ("hooves_slow", "e4-0.25", "slip-0.35", 0.46, dict(fade=0.05, fadein=0.02)),
        ("hooves_slow", "slip-0.35", "m2_e+0.1", 0.26, dict(fade=0.6, fadein=0.02, rate=0.82)), ("satin_slip", "slip+0.10", "slip+1.9", 0.34, dict(loop=False, fade=0.5, fadein=0.02, rate=0.8)), ("ice_groan", "m2+2.0", "m2+6.0", 0.30, dict(loop=False, fade=0.6, fadein=0.1, rate=0.86)),
        ("breath_in", "bone+0.55", "f2-0.27", 0.36, dict(loop=False, fade=0.1, fadein=0.01)),
        ("arctic_wind", "f2-0.25", "f3-0.25", 0.12, dict(fade=0.05, fadein=0.05, lp=900)), ("thread_pull", "gud-0.05", "gud+0.7", 0.16, dict(loop=False, fade=0.3, fadein=0.01, rate=0.85)), ("satin_slip", "dead-0.15", "dead+1.5", 0.18, dict(loop=False, fade=0.5, fadein=0.02, rate=0.7)),
        # the churchyard
        ("arctic_wind", "f3-0.25", "w1-0.10", 0.17, dict(fade=0.05, fadein=0.05, lp=1500)), ("trunk_creak", "f3-0.10", "one-0.17", 0.38, dict(loop=False, fade=0.2, fadein=0.03)), ("hooves_slow", "f3-0.25", "one-0.17", 0.34, dict(fade=0.08, fadein=0.02, lp=1500)),
        ("flakes_melt", "one", "m3-0.25", 0.16, dict(loop=False, fade=0.2, fadein=0.05, lp=2000)), ("horse_breath", "m3+0.2", "m3+2.2", 0.22, dict(loop=False, fade=0.5, fadein=0.05, rate=0.85)),
        # you run
        ("arctic_wind", "w1-0.10", "rw1", 0.20, dict(fade=0.05, fadein=0.05, lp=1800)), ("snow_run", "w1-0.10", "horse+0.55", 0.72, dict(fade=0.2, fadein=0.02)), ("breath_cold", "w1+0.2", "horse+0.6", 0.40, dict(fade=0.2, fadein=0.05, rate=1.7)),
        ("hooves_run", "horse-2.0", "horse+0.70", 0.86, dict(fade=0.18, fadein=1.3, start=1.3)), ("horse_breath", "horse+0.75", "horse+2.2", 0.54, dict(loop=False, fade=0.4, fadein=0.02, rate=1.15)), ("wool_coat", "got1+0.05", "got1+1.3", 0.30, dict(loop=False, fade=0.4, fadein=0.03, rate=0.8)),
        ("arctic_wind", "rw1_e", "g1-0.10", 0.17, dict(fade=0.05, fadein=0.05, lp=1500)),
        # the bell
        ("arctic_wind", "g1-0.10", "off", 0.16, dict(fade=0.05, fadein=0.05, lp=1500)), ("snow_run", "g1-0.05", "g1+0.55", 0.34, dict(loop=False, fade=0.15, fadein=0.01)), ("trunk_creak", "ring-0.55", "ring+0.9", 0.30, dict(loop=False, fade=0.4, fadein=0.02)),
        *[("church_bell", f"ring+{-0.22 + 1.62 * k:.2f}", f"ring+{4.2 + 1.62 * k:.2f}", (0.50, 0.42, 0.34, 0.30, 0.28, 0.27, 0.26)[k], dict(loop=False, fade=2.4, fadein=0.002)) for k in range(7)],
        ("snow_run", "g2-0.10", "grab+0.1", 0.48, dict(loop=False, fade=0.12, fadein=0.15, rate=0.86)), ("wool_coat", "grab-0.05", "grab+1.1", 0.40, dict(loop=False, fade=0.4, fadein=0.005, rate=0.9)), ("flag_gale", "grab+0.1", "off+0.9", 0.20, dict(fade=0.4, fadein=0.3, lp=1600)),
        ("drift_run", "g3-0.25", "g4-0.25", 0.26, dict(fade=0.1, fadein=0.03, rate=0.7)), *[("wool_coat", f"g4+{-0.10 + 1.45 * k:.2f}", f"g4+{1.10 + 1.45 * k:.2f}", 0.24, dict(loop=False, fade=0.3, fadein=0.03, rate=0.85 + 0.09 * k)) for k in range(4)],
        # the empty sleeve
        ("wall_rip", "off-0.62", "off+0.7", 0.50, dict(loop=False, fade=0.4, fadein=0.01, start=0.5)), ("cloth_tilt", "off+0.0", "off+1.2", 0.44, dict(loop=False, fade=0.4, fadein=0.01, start=0.45)),
        ("body_fall", "off+1.00", "off+2.4", 0.66, dict(loop=False, fade=0.5, fadein=0.002, rate=0.86)), ("roof_fall", "off+1.15", "off_e-0.2", 0.56, dict(loop=False, fade=0.4, fadein=0.03, lp=2400)),
        # the morning
        ("dawn", "h1-0.25", "h3-0.25", 0.22, dict(fade=0.05, fadein=0.05)), ("larch_day", "h1-0.25", "h3-0.25", 0.10, dict(fade=0.05, fadein=0.1, lp=1800)), ("ice_groan", "h2+0.4", "h2+3.8", 0.22, dict(loop=False, fade=0.6, fadein=0.1, rate=0.8)),
        # and tonight
        ("hearth", "h3-0.25", "end", 0.20, dict(fade=0.05, fadein=0.05)), ("arctic_wind", "h3-0.25", "end", 0.14, dict(fade=0.05, fadein=0.05, lp=500)),
        ("door_three", "late_+0.02", "late_+1.6", 0.84, dict(loop=False, fade=0.3, fadein=0.001)), ("home_door", "right+0.35", "end", 0.24, dict(loop=False, fade=0.1, fadein=0.05)),
    ],
    sound=dict(drone=[(0, 0.8), ("a1", 0.5), ("a2", 0.3), ("b1-0.30", 0.12), ("m0", 0.10), ("b2-0.30", 0.5), ("broke", 0.8), ("b3", 0.4), ("knock", 0.7), ("b4", 0.6), ("c1", 0.8), ("b5", 0.7), ("e1", 0.4), ("e2", 0.6), ("e3", 0.7), ("lets", 0.9), ("e4", 0.5), ("m2", 0.9), ("f1", 0.8), ("bone", 1.1), ("f2", 0.5),
                      ("dead", 0.8), ("f3", 0.5), ("one", 0.8), ("m3", 0.8), ("c2", 0.9), ("w1", 0.8), ("got1", 1.1), ("rw1", 0.1), ("g1", 0.4), ("g2", 0.9), ("g4", 1.0), ("off", 0.5), ("off_e", 0.1), ("h1", 0.15), ("h2", 0.25), ("h3", 0.4), ("late_", 0.9), ("end", 0.5)],
               booms=[("m1+0.10", 0.22), ("knock", 0.20), ("lets+0.9", 0.18), ("white+0.2", 0.26), ("bone", 0.36), ("dead", 0.24), ("one", 0.24), ("horse+0.78", 0.38), ("grab", 0.20), ("off+1.00", 0.30), ("late_", 0.26)],
               heart=[("c1", "c1_e"), ("c2", "c2_e"), ("g4-0.2", "off")], sting=[]),
    say=[
        dict(id="m1", text="Garun. ... Garun.", voice="draug", pre=0.35, post=0.45),
        dict(id="a1", text="That's not your name.", post=0.40),
        dict(id="a2", text="Your name is Gudrun. And he should know. He's going to marry you.", post=0.60, marks={"should": "And"}),
        dict(id="b1", text="A week ago, he rode home across the frozen river.", post=0.40),
        dict(id="m0", text="The night of the dance, I'll come and get you. I promise, Gudrun.", voice="jon", post=0.55),
        dict(id="b2", text="Then the storm came. ... The river broke open. No mail. No news.", post=0.60, marks={"broke": "The@2"}),
        dict(id="b3", text="But tonight, there's a knock. Right on time.", post=0.50, marks={"knock": "there's"}),
        dict(id="b4", text="You grab your coat. One arm is in, and he's already holding out his hand.", post=0.35, marks={"arm": "One", "hand": "holding"}),
        dict(id="c1", hold=6.0),
        dict(id="rl1", hold=0.0),
        dict(id="b5", text="Remember what you picked.", pre=0.35, post=0.50),
        dict(id="e1", text="You ride. He doesn't talk. He doesn't turn around.", post=0.55, marks={"talk": "He@2"}),
        dict(id="e2", text="And why is your breath the only one you can see?", post=0.65),
        dict(id="e3", text="Far away, a church bell rings. He drops the reins, and covers his ears.", post=0.60, marks={"bell": "church", "lets": "He"}),
        dict(id="e4", text="Down at the river, his hat slips. ... And the moon comes out.", post=0.60, marks={"slip": "his", "moon": "And"}),
        dict(id="m2", text="The moon is gliding. Death is riding. Do you see the white spot on the back of my head? ... Garun?", voice="draug", post=0.45, marks={"white": "white", "ga2": "Garun"}),
        dict(id="f1", text="That's not snow. ... That's bone.", post=0.60, marks={"bone": "That's@2"}),
        dict(id="f2", text="Now you know why he can't say your name. Gud means God. The dead can't say it.", post=0.65, marks={"gud": "Gud", "dead": "The"}),
        dict(id="f3", text="He stops at the church. One grave is open.", post=0.55, marks={"one": "One"}),
        dict(id="m3", text="Wait here, Garun. I'll just put the horse away.", voice="draug", post=0.40),
        dict(id="c2", hold=6.0),
        dict(id="w1", text="You run. In a long dress. In deep snow. And he has a horse.", pre=0.1, post=0.35, marks={"horse": "And"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="g1", text="You grab the rope, and ring.", pre=1.7, post=0.85, marks={"ring": "ring"}),
        dict(id="g2", text="He runs at you, and grabs your coat.", post=0.45, marks={"runs": "runs", "grab": "grabs"}),
        dict(id="g3", text="He pulls you to the edge.", post=0.40),
        dict(id="g4", text="If you put both arms in, you're going down with him.", post=0.40, marks={"down": "down"}),
        dict(id="g5", text="But if you left one sleeve empty...", post=0.30, marks={"empty": "empty"}),
        dict(id="off", hold=2.6),
        dict(id="h1", text="In the morning, they tell you. He drowned a week ago, on his way home.", post=0.55),
        dict(id="h2", text="They buried him in the storm. Nobody could get through to tell you.", post=0.60),
        dict(id="h3", text="He kept his promise anyway.", post=0.70),
        dict(id="h4", text="And tonight... there's a knock. Right on time.", pre=0.2, post=0.55, marks={"late_": "there's", "right": "Right"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

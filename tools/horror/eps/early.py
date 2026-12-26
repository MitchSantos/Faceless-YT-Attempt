"""EP61 The Early One (Norway, the vardøger), decision video.

You hear somebody come home before he comes home. A boy, his dad who drives the snowplow, a porch, ten minutes.
Clue for the eyes: the plow's orange light sweeps through the house only when the plow is really there.
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

PI, S, C = math.pi, math.sin, math.cos
END = 116.66
BEAT = END / 61                                                 # one turn of the orange light; the end runs into the beginning


def look(p, q, ln, *cut, roll=0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))                     # -Y 180, -X 270, +Y 360, +X 450: the pans here run through these
    return (p, y + 360 if y < 100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


SHOTS = (("0", "b1-0.15", "hook"), ("b1-0.15", "ten-0.20", "plow"), ("ten-0.20", "b2-0.10", "home"), ("b2-0.10", "engine-0.15", "nine"), ("engine-0.15", "keys-0.15", "road"), ("keys-0.15", "stomps-0.14", "lock"),
         ("stomps-0.14", "b3-0.12", "mat"), ("b3-0.12", "b4-0.10", "nobody"), ("b4-0.10", "then-0.20", "mom"), ("then-0.20", "b5-0.10", "then"), ("b5-0.10", "b6-0.10", "rule"), ("b6-0.10", "clock-0.17", "alone"),
         ("clock-0.17", "p1-0.26", "fifty"), ("p1-0.26", "w1-0.10", "ask1"), ("w1-0.10", "got1-0.70", "reach"), ("got1-0.70", "got1+0.72", "open1"), ("got1+0.72", "rw1", "sink"), ("rw1", "d1-0.15", "ask1"),
         ("d1-0.15", "d2-0.15", "hands"), ("d2-0.15", "orange-0.10", "tenc"), ("orange-0.10", "keys2-0.15", "ceil"), ("keys2-0.15", "p2-0.31", "lock2"), ("p2-0.31", "e1-0.10", "home2"), ("e1-0.10", "e2-0.10", "early"),
         ("e2-0.10", "jacket-0.15", "sits"), ("jacket-0.15", "boots-0.15", "jacket"), ("boots-0.15", "e3-0.10", "boots"), ("e3-0.10", "e3_e+0.05", "clock10"), ("e3_e+0.05", "p3-0.25", "hear2"),
         ("p3-0.25", "p4-0.15", "dont"), ("p4-0.15", "w2-0.10", "ask2"), ("w2-0.10", "p5-0.20", "stay"), ("p5-0.20", "rw2", "good"), ("rw2", "f1-0.15", "ask2"), ("f1-0.15", "run-0.20", "rise"), ("run-0.20", "f2-0.10", "run"),
         ("f2-0.10", "couch-0.30", "porch2"), ("couch-0.30", "p6-0.20", "gone"), ("p6-0.20", "g1-0.10", "boots2"), ("g1-0.10", "g2-0.10", "ten1"), ("g2-0.10", "tip-0.10", "melt"), ("tip-0.10", "end+9", "tip"))
OUTSIDE = ("plow", "road", "mat", "nobody", "then")
OPEN = ("home", "home2", "early", "reach", "open1", "sink", "run", "porch2", "gone", "boots2")
COUCH = ("hook", "hear2", "ask2", "rise", "ten1", "tip", "sits", "dont", "good", "jacket", "boots")
CLOCK = dict(hook="10:10", home="10:00", nine="9:50", mom="9:51", rule="9:52", alone="9:50", fifty="9:50", ask1="9:50", reach="9:50", open1="9:50", sink="9:50", hands="9:59", ceil="10:00", home2="10:00", early="9:50", sits="9:51",
             jacket="9:52", boots="9:52", hear2="10:00", dont="10:00", ask2="10:00", stay="10:00", good="10:01", rise="10:01", run="10:01", porch2="10:01", gone="10:01", boots2="10:01", ten1="10:10", melt="10:10", tip="10:10")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import varde as M
    import birch as BI
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 1400
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    nt.links.new(mx.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.room = M.Stue(m, sc)
    st.legs = M.Bein(m)
    st.make = dict(dad=lambda: M.Far(m), mom=lambda: M.Mor(m), gard=lambda: M.Gard(m, random.Random(4)), plow=lambda: M.Plog(m, sc), snow=lambda: M.CN.Snow(1100, 6),
                   hr=lambda: M.Arm("vhr", m, 1), hl=lambda: M.Arm("vhl", m, -1), kl=lambda: M.Klumper(m, (-3.13, M.DY, 0.013)), puff=lambda: M.E.Specks("v_puff", 150, m["sno"], 0.0050, 5, 0.8))
    st.got = {}
    st.says = {k: BI.words(EP["slug"], v) for k, v in dict(real=("p2",), early=("p3", "p5"), out=("p1", "p4")).items()}
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.hero = V3((0, 0, 0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transparent_max_bounces = 40
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import bpy
    import birch as BI
    import varde as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, G = Matrix.Translation, Matrix.Rotation, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    M4 = f["cam"]
    CM, cam = M4.to_3x3(), M4.translation.copy()
    Dv = lambda x, y, z: CM @ V3((x, y, z))                     # noqa: E731
    m, R = st.m, st.room
    ice, pale, tvc, org = (0.40, 0.62, 1.0), (0.70, 0.84, 1.0), (0.46, 0.68, 1.0), (1.0, 0.36, 0.03)
    out, op = w in OUTSIDE, w in OPEN

    away = dict(dad=lambda q: q.hide(), mom=lambda q: q.hide(), gard=lambda q: q.set(False), plow=lambda q: q.set(), snow=lambda q: q.set(t), hr=lambda q: q.place(), hl=lambda q: q.place(), kl=lambda q: q.set(False), puff=lambda q: q.set(None))

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            for q in bpy.data.materials:
                q.cycles.emission_sampling = "NONE"
            away[k](st.got[k])
        return st.got[k]
    # ------------------------------------------------ light
    st.sky((0.075, 0.120, 0.200), (0.016, 0.030, 0.066), 1.0), BI.mist((0.055, 0.085, 0.140))
    en, exp, amb = (0.55, 0.78, 1.6) if out else (0.55, 0.75, 1.0) if op else (0.0, 0.75, 0.6)
    st.amb.default_value = amb
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = en, (0.58, 0.72, 1.0), 0.06
    st.sun.matrix_world = V3((0.35, 0.30, -0.85)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = exp
    for q in range(4):
        fill(st, q, (0, 0, -300), (0, 0, -301), 1.0, 0.0, (1, 1, 1))
    for k in st.got:
        away[k](st.got[k])
    for q in m["tape"]:
        q.default_value = 0.0
    st.legs.set(w in ("alone", "hands", "boots", "ceil"), w != "boots")
    # ------------------------------------------------ what the room does
    door = handle = 0.0
    turn = (t / BEAT) % 1.0                                     # the light on Dad's truck
    orange, tv, dents, clock = None, 1.0, [(0, 0, 0), (0.05, 0.42, 0.06)], CLOCK.get(w, "9:50")
    sit = (0.055, -0.44, 0.03)
    if w == "hook" or (w == "tip" and t > T("tip") + 1.05):
        orange = turn
    if w == "ceil":
        orange = turn if u > 0.02 else None
    if w == "tenc":
        clock = "10:00" if t > T("d2") + 0.12 else "9:59"
    if w == "clock10":
        clock = "10:00" if t > T("at") - 0.05 else "9:59"
    if w == "lock":
        a = T("keys")
        handle = 0.30 * max(0.0, S((t - a - 0.25) * 15)) * ease(t, a + 0.22, a + 0.30) * (1 - ease(t, a + 0.62, a + 0.70))
    if w == "lock2":
        handle = ease(t, t1 - 0.50, t1 - 0.28)
        door = 0.10 * ease(t, t1 - 0.22, t1 + 0.10)
    if w in ("home", "home2", "early"):
        a = t0 + (0.10 if w != "early" else 0.34)
        handle, door = ease(t, a - 0.25, a) * (1 - ease(t, a + 0.35, a + 0.6)), 1.36 * ease(t, a, a + 0.72)
    if w == "ask1":
        a = T("open")
        k = lambda x: ease(t, x, x + 0.10) * (1 - ease(t, x + 0.16, x + 0.34))    # noqa: E731
        handle = 0.75 * k(a + 0.05) + 0.85 * k(a + 0.48) + (0.5 * k(T("c1") + 1.7) + 0.7 * k(T("c1") + 3.9) if T("c1") < t < T("w1") else 0)
    if w == "reach":
        handle, door = ease(t, T("w1") + 0.48, T("w1") + 0.68), 0.32 * ease(t, T("w1") + 0.72, t1 + 0.25)
    if w in ("open1", "sink"):
        handle, door = 1 - ease(t, T("got1") - 0.5, T("got1") - 0.2), 0.32 * ease(t, T("w1") + 0.72, T("got1") - 0.45) + 1.10 * ease(t, T("got1") - 0.75, T("got1") + 0.10)
    if w == "run":
        a = T("f2") - 0.62
        handle, door = ease(t, a - 0.18, a), 0.34 * ease(t, a, t1 + 0.12)
    if w in ("porch2", "gone", "boots2"):
        handle, door = 1 - ease(t, T("f2"), T("f2") + 0.2), 0.34 * ease(t, T("f2") - 0.62, T("f2") + 0.02) + 1.08 * ease(t, T("f2") - 0.12, T("f2") + 0.55)
    if w in COUCH and w not in ("sits", "rise"):
        dents[0] = sit
    if w == "rise":
        dents[0] = sit
    down = 1.0
    if w == "sits":
        down = ease(t, t0 + 0.05, t0 + 1.05)
        dents[0] = (sit[0] * ease(t, t0 + 0.72, t0 + 1.12), *sit[1:])
    if w == "sink":
        a = T("got1") + 0.98
        dents[0] = (0.118 * ease(t, a, a + 0.34) - 0.016 * ease(t, a + 0.32, a + 0.54), *sit[1:])
    if w == "gone":
        dents[0] = (0.092 * (1 - 0.80 * ease(t, t0 + 0.42, t1 + 0.1)), *sit[1:])
    if w == "good":
        tv = 1 - ease(t, T("got2") + 0.42, T("got2") + 0.52)
    R.set(clock, door, handle, 1.0, orange, tv, t, dents)
    # ------------------------------------------------ the shape behind the pane
    R.shape.set()
    says = BI.talk(st.says["out"], t)
    if w == "hook":
        k = ease(t, T("a2_e") - 0.10, T("a2_e") + 0.35)
        R.shape.set(0.96 * k, 0.10 * (1 - k), 0.55 + 0.45 * k, t)
    if w == "fifty":
        k = ease(t, t1 - 0.75, t1 - 0.30)
        R.shape.set(0.96 * k, 0.12 * (1 - k), 0.5 + 0.5 * k, t)
    if w == "ask1":
        R.shape.set(0.98, 0.012 * S(0.8 * u), 1.0, t, nod=0.5 * says)
    if w == "hear2":
        k = ease(t, t1 - 0.62, t1 - 0.22)
        R.shape.set(0.96 * k, 0.12 * (1 - k), 0.5 + 0.5 * k, t)
    if w in ("ask2", "rise"):
        R.shape.set(0.98, 0.010 * S(0.8 * u), 1.0, t, nod=0.5 * says)
    if w == "stay":
        k = ease(t, t0 + 0.55, t1 - 0.12)
        R.shape.set(0.98 * (1 - k), -0.16 * k, 1 - 0.7 * k, t)
    if w == "run":
        R.shape.set(0.98 * (1 - 0.45 * ease(t, T("f2") - 0.40, T("f2") - 0.08)), 0, 1.0, t)
    bpy.context.view_layer.update()
    # ------------------------------------------------ outside
    if out or op:
        need("gard").set(True)
        wind = (0.35, -0.25, -1.05)
        need("snow").set(t, tuple(cam), wind, (8.0, 10.0, 7.0), (2.6 if w == "plow" else 1.6) if out else max(1.6, cam.x - M.XO + 0.5)) if w not in ("sink", "gone") else None
        gd = st.got["gard"]
        steps = []
        if w in ("then", "home", "home2"):
            steps = [(-5.20, M.DY - 0.12, 0.10), (-4.78, M.DY + 0.13, -0.08), (-4.42, M.DY - 0.11, 0.06)]
        if w in ("porch2", "boots2", "gone", "open1", "sink"):
            steps = [(-4.42, M.DY - 0.11, 0.06), (-4.40, M.DY + 0.12, -0.05)]    # they begin at the door
        if getattr(st, "trod", None) != tuple(steps):
            gd.tread(steps)
            st.trod = tuple(steps)
    if w == "plow":
        s = (t - t0) / (t1 - t0)
        need("plow").set(-13.5 + 17.5 * s, t, tuple(cam))
        st.hero = V3((M.RX + 0.8, -10.5 + 17.5 * s, 0.6))
    if w == "road":
        st.hero = V3((M.RX, 4.0, 0.3))
    if w in ("home", "home2", "then"):
        p = need("plow")
        p.set({"then": 7.5}.get(w, -1.75), t, tuple(cam), spray=0.0)
        p.fl.hide(), p.sk.set(None)
    # ------------------------------------------------ Dad
    fl = M.tvlight(t) * tv
    bk = 1 - max(0.0, 1 - abs((t % 4.3) - 2.2) / 0.09)

    def reflect(k):                                             # the tape answers light: only the one who comes with the truck
        q = max(0.0, S(PI * 2 * turn)) ** 3
        for a, b in zip(m["tape"], m["tapeC"]):
            a.default_value = k * (0.75 + 0.9 * q)
            b.default_value = (1.0, 0.72 - 0.30 * q, 0.44 - 0.38 * q, 1)
    if w in COUCH:
        d = need("dad")
        face = dict(yaw=0.05, nod=0.04, lids=0.88 * bk, smile=0.12, gaze=(0, -3))
        kw, snow, y = {}, w in ("hook", "ten1", "tip"), 0.04
        late = BI.talk(st.says["early"], t - 0.45)              # his voice comes before his lips move
        if w == "hook":
            k = ease(t, T("hear"), T("hear") + 0.3) * (1 - ease(t, T("a2_e") + 0.45, T("a2_e") + 0.75))
            face.update(gaze=(-16 * k, -2), smile=0.12 + 0.10 * ease(t, 0.6, 2.0))
        if w == "tip":
            k = ease(t, T("tip") + 1.3, T("tip") + 1.7) * (1 - ease(t, t1 - 9.6, t1 - 9.2))
            face.update(gaze=(-16 * k, -2))
        if w == "hear2":
            k = ease(t, t0 + 0.35, t0 + 0.65)
            face.update(gaze=(-18 * k, -2), yaw=0.05 - 0.12 * k)
        if w in ("dont", "ask2", "good", "rise"):
            k = ease(t, T("p3") - 0.22, T("p3") + 0.38)
            z = 0.012 * S(0.7 * t)
            face.update(yaw=0.05 + 1.17 * k + z, nod=0.03, gaze=(6 * k, -1), jaw=0.62 * late, smile=0.14 + 0.18 * k, lids=0.90 * (bk if w == "dont" else 1.0))
            kw.update(twist=0.26 * k)
        if w == "ask2" and t > T("p4") and t < T("rw2"):       # at the voice outside only his eyes move
            k = ease(t, T("p4") + 0.12, T("p4") + 0.30) * (1 - ease(t, T("who") + 0.55, T("who") + 0.85))
            face.update(gaze=(6 - 34 * k, -1))
        if w == "good":
            a = T("p5_e")
            k, z = ease(t, a - 0.05, a + 0.60), ease(t, T("got2") + 0.55, T("got2") + 1.62)
            face.update(smile=0.30 + 1.00 * k, lids=0.90 + 0.16 * z, yaw=1.22 - 0.10 * z)
            kw.update(twist=0.26 + 0.30 * z, lean=0.10 + 0.04 * z, roll=0.30 * z)
        if w == "sits":
            face.update(yaw=0.15, smile=0.10)
        d.sit(y=y, face=face, snow=snow, k=down, **kw)
        c = d.eye
        st.hero = c
        if w == "rise":
            st.hero = c.lerp(V3((-3.6, M.DY, 1.45)), ease(t, t0 + 0.30 * (t1 - t0), t0 + 0.66 * (t1 - t0)))
        fill(st, 0, (0.10, -1.55, 1.55), c, 0.8, (16 if w in ("hook", "ten1", "tip", "hear2") else 11) * fl, tvc), fill(st, 1, (-2.4, -0.4, 2.15), (-3.4, -0.7, 1.2), 0.9, 12, ice)
        if w in ("dont", "ask2", "good", "rise"):
            fill(st, 2, (0.62, -0.70, 1.55), c, 0.5, 4.2 * fl + 0.10, pale)
        if w == "good":
            fill(st, 3, (-1.6, 0.9, 1.9), c, 0.6, 5.0, ice)
        if w == "jacket":
            st.hero = d.g.T @ V3((0.05, -0.14, 1.05))
            k = 0.5 + 0.5 * S(2.2 * u - 0.6)
            fill(st, 2, (0.55 - 1.1 * k, -1.15, 1.30), tuple(st.hero), 0.35, 11, pale)
        if w == "boots":
            st.hero = V3((-0.30, -0.42, 0.10))
            fill(st, 2, (0.5, -1.5, 0.9), (-0.2, -0.4, 0.1), 0.6, 13 * fl, pale)
    if w in ("home", "home2", "early", "porch2"):
        d = need("dad")
        real = w in ("home", "home2")
        X = tr((-4.13, M.DY + 0.01, 0.004)) @ rot(PI / 2 + 0.03, 4, "Z")
        talk = BI.talk(st.says["real"], t) if w == "home2" else 0.0
        face = dict(yaw=0.0, nod=0.16, gaze=(0, -6), lids=0.90 * bk, jaw=0.62 * talk, smile={"home": 0.55, "home2": 0.50, "early": 0.10 + 0.32 * ease(t, t0 + 1.7, t0 + 2.3), "porch2": 0.12 + 0.36 * ease(t, t0 + 0.8, t0 + 1.6)}[w])
        if real:                                                # the real one moves: a wave; a hand against the frame
            v = 0.16 * S(11.0 * u)
            wave = X @ G(V3((-0.335 + 0.02 * v, -0.215, 1.375)), V3((-0.10 + v, -0.14, 0.98)), V3((-0.05, -0.99, -0.12)))
            jamb = G(V3((-3.90, M.DY + M.DW / 2 - 0.045, 1.30)), V3((0.45, 0.10, 0.88)), V3((0.0, 0.99, -0.10)))
            d.g.hands[0].set((0.10, 0.06, 0.08, 0.14), 0.10), d.g.hands[1].set((0.14, 0.12, 0.14, 0.20), 0.20)
            d.pose(X, dict(face, tilt=0.10), True, hands=(wave, ("swing", 0.03)) if w == "home" else (("swing", 0.05), jamb), lean=0.02 if w == "home" else 0.05, tilt=0.0, hint=(0.70, 0.25, -0.70))
        else:
            d.g.hands[0].set((0.18, 0.20, 0.24, 0.30), 0.25), d.g.hands[1].set((0.18, 0.20, 0.24, 0.30), 0.25)
            d.pose(X, face, w == "porch2", hands=(("swing", 0.02), ("swing", -0.02)), tilt=0.0)
        if real:
            reflect(1.5)
        c = d.eye
        st.hero = c
        q = max(0.0, S(PI * 2 * turn)) ** 2
        fill(st, 0, (-2.3, -1.7, 1.75), c, 0.7, 30 if real else 22, pale), fill(st, 1, (-1.9, 0.2, 1.7), (-3.5, -0.7, 1.4), 0.8, 9, tvc)
        fill(st, 2, (-5.1, -2.35, 2.05), c, 0.5, (16 + 75 * q) if real else 22, org if real else ice)
    if w == "then":
        d = need("dad")
        a, b = T("then") + 0.52, T("then") + 0.84
        up = [0.15 * S(PI * min(1, max(0, (t - q + 0.24) / 0.24))) for q in (a, b)]
        X = tr((-4.24, M.DY, 0.004)) @ rot(PI / 2, 4, "Z")
        d.pose(X, dict(nod=0.10 * ease(t, a - 0.5, a - 0.2) * (1 - ease(t, b + 0.1, b + 0.5)), lids=0.9), True, feet=((-0.095, 0.01, up[0], 0), (0.095, -0.02, up[1], 0)), hands=(("swing", 0.03), ("swing", -0.03)), drop=0.012 * (up[0] + up[1]) / 0.15)
        reflect(1.7)
        st.hero = d.g.T @ V3((0, 0, 1.1))
    if w == "boots2":                                           # he comes in; the snow falls off his boots
        d = need("dad")
        a = t0
        k1, k2 = ease(t, a - 0.10, a + 0.42), ease(t, a + 0.52, a + 1.02)
        xr, xl = -4.02 + 0.94 * k1, -4.10 + 0.92 * k2
        xb = (xr + xl) / 2 + 0.05
        z1, z2 = 0.13 * S(PI * k1), 0.13 * S(PI * k2)
        d.pose(tr((xb, M.DY, 0.012)) @ rot(PI / 2, 4, "Z"), dict(nod=0.1), True, feet=((-0.105, xb - xr, z1, 0.3 * S(PI * k1)), (0.105, xb - xl, z2, 0.3 * S(PI * k2))), hands=(("swing", 0.1), ("swing", -0.1)))
        kl = need("kl")
        kl.set(False)
        for i, o in enumerate(kl.crumbs):
            q = min(1.0, max(0.0, (t - a - (0.30 if i % 2 else 0.90)) / 0.22))
            o.hide_render = o.hide_viewport = q <= 0
            o.location.z = 0.075 * (1 - q * q)
        st.hero = V3((-3.15, M.DY, 0.15))
        fill(st, 0, (-1.8, -1.9, 1.3), (-3.2, -0.9, 0.2), 0.8, 78, pale)
    elif "kl" in st.got:
        for o in st.got["kl"].crumbs:
            o.location.z = 0.0
    # ------------------------------------------------ Mom listens at the door
    if w == "mom":
        q = need("mom")
        X = tr((-3.10, -0.62, 0.0)) @ rot(-PI / 2 - 0.12, 4, "Z")
        h = G(V3((-3.560, -0.90, 1.24)), V3((-0.06, -0.14, 0.98)), V3((-1.0, 0.02, -0.05)))
        q.g.hands[1].set((0.05, 0.06, 0.08, 0.12), 0.15)
        q.pose(X, dict(yaw=0.62 + 0.05 * S(0.9 * u), nod=0.05, tilt=-0.10, gaze=(8, -4), lids=0.82 * bk), hands=(("swing", 0.02), h), lean=0.10, hint=(0.60, 0.20, -0.75))
        st.hero = q.eye
        fill(st, 0, (-1.7, -1.9, 1.75), q.eye, 0.8, 15, pale), fill(st, 1, (-2.2, 0.3, 2.0), (-3.4, -0.6, 1.2), 0.8, 9, ice)
    # ------------------------------------------------ pictures without people
    if w in ("nine", "tenc", "clock10"):
        st.hero = R.clock.matrix_world.translation
        fill(st, 0, (-2.0, -1.6, 1.9), (-3.6, -0.92, 1.9), 0.8, 9, ice)
    if w in ("fifty", "ask1", "stay"):
        st.hero = V3((-3.62, M.DY, 1.50))
        fill(st, 0, (-1.7, -1.9, 2.0), (-3.6, -0.92, 1.3), 0.9, 15, ice), fill(st, 1, (-0.6, -1.9, 1.3), (-3.4, 0.0, 0.9), 0.9, 10 * fl, tvc)
    if w in ("lock", "lock2"):
        st.hero = R.handle.matrix_world.translation + V3((0.07, -0.03, 0))
        fill(st, 0, (-2.7, -1.25, 1.7), st.hero, 0.5, 8, pale)
    if w == "rule":
        k = ease(t, t0 + 1.9, t0 + 3.4)
        st.hero = (R.note.matrix_world @ V3((0.04, 0.31, 0.80))).lerp(V3((-3.6, M.DY, 1.5)), k)
        fill(st, 0, (-2.3, -1.9, 1.6), (-3.62, -1.0, 1.0 + 0.4 * k), 0.8, 9 + 7 * k, pale)
    if w == "mat":
        a = [T("stomps") + 0.92, T("stomps") + 1.24]
        P, r = [], random.Random(8)
        for i in range(150):
            q = i % 2
            x, y, v, c, s = r.uniform(-0.15, 0.15), r.uniform(-0.05, 0.05), r.uniform(0.35, 1.25), r.uniform(0, 6.28), r.uniform(0.05, 0.38)
            g = t - a[q]
            z = v * g - 4.9 * g * g
            P.append((-4.42 + x + s * C(c) * max(0, g), M.DY + (-0.11, 0.12)[q] + y + s * S(c) * max(0, g), 0.035 + z) if g > 0 and z > -0.01 else (0, 0, -300))
        import numpy as np
        need("puff").set(np.array(P), 0.0)
        steps = [q for q, b in zip(((-4.42, M.DY - 0.11, 0.06), (-4.42, M.DY + 0.12, -0.05)), a) if t >= b]    # prints with nobody in them
        if tuple(steps) != st.trod:
            st.got["gard"].tread(steps)
            st.trod = tuple(steps)
        st.hero = V3((-4.42, M.DY, 0.03))
        fill(st, 0, (-5.6, -2.2, 1.3), (-4.4, -0.9, 0), 0.7, 14, pale)
    if w == "nobody":
        st.hero = V3((-4.2, M.DY, 1.1))
        st.got["gard"].tread(((-4.42, M.DY - 0.11, 0.06), (-4.42, M.DY + 0.12, -0.05))) if st.trod != "two" else None
        st.trod = "two"
    if w == "alone":
        st.hero = V3((0.3, -2.0, 0.9))
        fill(st, 0, (0.0, -1.9, 1.0), (0.42, -0.3, 0.5), 0.9, 10 * fl, tvc)
    if w == "ceil":
        st.hero = V3((-2.6, 0.6, 1.6))
        fill(st, 0, (-1.2, -1.2, 1.6), (-3.4, 0.6, 1.4), 0.9, 9, ice)
    if w == "open1":
        st.hero = V3((-4.5, M.DY, 0.3))
        fill(st, 0, (-2.0, -1.9, 1.9), (-3.4, -0.9, 1.0), 0.8, 9, ice), fill(st, 1, (-5.6, -2.2, 2.0), (-4.4, -0.9, 0), 0.8, 26, pale)
    if w in ("sink", "gone"):
        st.hero = V3((-0.44, -0.05, 0.50))
        fill(st, 0, (0.95, -0.95, 0.86), (-0.45, 0.0, 0.48), 0.35, 13 * fl, tvc), fill(st, 1, (-2.4, 0.8, 1.9), (-0.4, 0.2, 0.6), 0.8, 7, ice), fill(st, 2, (-0.9, -1.9, 1.7), (-0.4, 0.2, 0.7), 0.9, 4.5, tvc)
    if w == "melt":
        need("kl").set(True)
        st.hero = V3((-3.13, M.DY, 0.02))
        fill(st, 0, (-2.2, -1.9, 1.1), (-3.1, -0.9, 0), 0.7, 13, pale)
    # ------------------------------------------------ my hands
    if w in ("reach", "open1", "run"):
        h = need("hr")
        a, b = {"reach": (T("w1") + 0.02, T("w1") + 0.42), "open1": (0, 1), "run": (T("f2") - 1.35, T("f2") - 0.84)}[w]
        k = ease(t, a, b)
        z = ease(t, T("got1") - 0.60, T("got1") - 0.28) if w == "open1" else 0.0
        H4 = R.handle.matrix_world
        g = H4 @ V3((0.076, -0.066, 0.0))
        A = (H4.to_3x3() @ V3((0, -1, 0))).normalized()
        g = g.lerp(M4 @ V3((0.20, -0.42, -0.30)), 1 - k * (1 - z))
        c = 0.35 + 0.65 * ease(t, b - 0.10, b + 0.05) * (1 - ease(z, 0.0, 0.25))
        O = (H4.to_3x3() @ V3((-0.93, 0.06, 0.16))).normalized()
        h.set(tuple(q * c for q in (0.98, 1.0, 1.03, 1.08)), 0.70)
        F = (O - A * O.dot(A)).normalized()
        n = A.cross(F)
        h.place(G(g - F * 0.066 - n * 0.022, F, n) if z < 0.80 else None, M4 @ V3((0.30 + 0.22 * z, -0.36 - 0.34 * z, 0.06)))
        if w != "open1":
            fill(st, 2, M4 @ V3((-0.35, 0.35, 0.05)), g, 0.4, 3.2, pale)
            fill(st, 0, (-1.7, -1.9, 2.0), (-3.6, -0.92, 1.3), 0.9, 13, ice)
        if w == "reach":
            st.hero = g if t > T("w1") + 0.2 else V3((-3.6, -0.7, 1.2))
        if w == "run":
            st.hero = V3((-3.62, M.DY, 1.45)).lerp(g, k)
    if w == "hands":
        k = ease(t, t0 + 0.10, t0 + 0.95)
        for s, n_ in ((1, "hr"), (-1, "hl")):
            h = need(n_)
            wob = 0.003 * S(5.1 * t + s) * ease(t, t0 + 1.0, t0 + 1.4)
            p = V3((0.42 + s * 0.120, -0.175, 0.645)).lerp(V3((0.42 + s * 0.262, -0.045, 0.545)), ease(k, 0, 0.55)).lerp(V3((0.42 + s * 0.212 + wob, -0.080, 0.462)), ease(k, 0.45, 1.0))
            F = V3((-s * 0.05, -0.95, -0.25)).lerp(V3((-s * 0.72, -0.66, -0.16)), k).normalized()
            h.set((0.14, 0.16, 0.18, 0.22), 0.25)
            h.place(G(p, F, V3((-s * 0.06, 0.10, -1.0))), (0.42 + s * 0.20, 0.30, 1.02), (s * 0.9, 0.35, -0.3))
        st.hero = V3((0.42, -0.10, 0.55))
        fill(st, 0, (0.0, -1.5, 1.4), (0.42, -0.1, 0.5), 0.8, 9 * fl, tvc), fill(st, 1, (1.2, 0.1, 1.7), (0.42, -0.1, 0.5), 0.5, 3.0, ice)
    # ------------------------------------------------ the lens
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * {"plow": 2.0, "road": 2.0, "nobody": 2.0, "then": 2.0, "hook": 2.6, "ask2": 3.2, "tip": 2.6, "ten1": 2.6, "hear2": 2.6, "ceil": 2.5, "home": 1.8, "home2": 1.8, "early": 1.8, "rule": 2.2, "alone": 1.6, "open1": 2.2, "porch2": 1.8, "melt": 1.3, "boots2": 1.8, "boots": 1.6, "mat": 1.4}.get(w, 1.6)
    bpy.context.view_layer.update()
    st.cam_o.data.dof.focus_distance = focus(st, f)


def focus(st, f):
    from mathutils import Vector as V3
    return max(0.12, -(f["cam"].inverted() @ V3(st.hero)).z)


def movers(st):
    import varde as M
    for k in ("dad", "mom", "hr", "hl", "gard", "kl"):
        if k not in st.got:
            st.got[k] = st.make[k]()
    g = st.got
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(dad=g["dad"].objs(), mom=g["mom"].objs(), hand=g["hr"].objs(), hand2=g["hl"].objs(), legs=list(st.legs.all), door=mesh(st.room.leaf)), ("dad_", "l_", "mom_", "me_", "vh", "v_seat", "v_kl", "g_lie", "g_mat", "v_mat")


def _camera():
    K0 = ((0.46, -0.30, 1.20), (-1.54, -0.06, 1.22))
    HOME = [((-1.05, -1.00, 1.32), (-3.6, -0.93, 1.40), 25), ((-1.20, -0.99, 1.33), (-3.6, -0.93, 1.42), 26)]
    P0 = ((-10.4, -3.1, 0.95), (-3.9, -0.85, 1.05), 33)
    P1 = ((-9.3, -2.7, 1.0), (-3.9, -0.87, 1.05), 33)
    P2 = ((-8.6, -2.45, 1.05), (-3.9, -0.88, 1.07), 33)
    keys = dict(
        hook=[(0, *K0, 26), (1, (0.42, -0.29, 1.20), (-1.54, -0.08, 1.23), 27)],
        plow=[(0, (-12.1, 6.2, 0.62), (-16.2, -6.0, 0.85), 26), (0.55, (-12.1, 6.2, 0.62), (-16.2, -2.0, 0.85), 26), (1, (-12.1, 6.3, 0.64), (-16.3, 4.2, 0.95), 26)],
        home=[(0, *HOME[0]), (1, *HOME[1])],
        nine=[(0, (-2.45, -0.90, 1.98), (-3.6, -0.92, 2.26), 44), (0.42, (-2.40, -0.90, 1.94), (-3.6, -0.92, 2.22), 43), (1, (-1.70, -0.92, 1.45), (-3.6, -0.92, 1.58), 31)],
        road=[(0, (M_RX, -8.0, 0.75), (M_RX - 0.3, 20, 1.6), 28), (1, (M_RX, -7.6, 0.75), (M_RX - 0.3, 20, 1.6), 28)],
        lock=[(0, (-2.98, -0.20, 1.17), (-3.60, -0.55, 1.03), 50), (1, (-3.00, -0.22, 1.16), (-3.60, -0.55, 1.03), 52)],
        mat=[(0, (-5.55, -0.20, 0.86), (-4.25, -0.95, 0.10), 31), (1, (-5.44, -0.28, 0.78), (-4.27, -0.94, 0.08), 32)],
        nobody=[(0, *P0), (1, *P1)],
        mom=[(0, (-1.60, -2.05, 1.38), (-3.30, -0.78, 1.36), 34), (1, (-1.75, -1.94, 1.38), (-3.30, -0.78, 1.37), 35)],
        then=[(0, *P1), (1, *P2)],
        rule=[(0, (-3.02, -1.02, 0.86), (-3.62, -1.08, 0.80), 38), (0.40, (-3.00, -1.02, 0.87), (-3.62, -1.08, 0.81), 38), (0.80, (-1.75, -0.96, 1.30), (-3.6, -0.92, 1.42), 28), (1, (-1.68, -0.96, 1.31), (-3.6, -0.92, 1.43), 28)],
        alone=[(0, (0.42, 0.26, 1.30), (0.20, -2.6, -0.02), 21), (1, (0.42, 0.25, 1.30), (0.19, -2.6, 0.02), 21.5)],
        fifty=[(0, (0.30, -0.25, 1.20), (-1.7, -2.6, 1.10), 28), (0.24, (0.26, -0.30, 1.21), (-3.6, -1.00, 1.62), 28), (1, (-0.55, -0.62, 1.30), (-3.6, -0.92, 1.56), 29)],
        ask1=[("p1-0.26", (-0.95, -0.78, 1.32), (-3.6, -0.92, 1.45), 30), ("c1-0.1", (-1.72, -0.88, 1.33), (-3.6, -0.92, 1.37), 31), ("w1-0.11", (-1.95, -0.89, 1.33), (-3.6, -0.92, 1.37), 31)],
        reach=[(0, (-2.66, -0.86, 1.42), (-3.62, -0.66, 1.10), 26), (1, (-2.54, -0.84, 1.42), (-3.64, -0.70, 1.07), 26)],
        open1=[(0, (-2.32, -0.72, 1.32), (-3.9, -0.86, 1.02), 24), (0.55, (-2.35, -0.74, 1.32), (-4.6, -0.93, 0.62), 24), (1, (-2.40, -0.74, 1.32), (-4.6, -0.95, 0.64), 25)],
        sink=[(0, (-2.40, -0.74, 1.32), (-4.0, 0.6, 0.90), 27), (0.12, (-2.36, -0.72, 1.30), (-1.4, 1.2, 0.80), 28), (0.22, (-1.72, -0.86, 1.14), (-0.42, 0.04, 0.58), 31), (1, (-1.52, -0.92, 1.08), (-0.42, 0.04, 0.54), 34)],
        hands=[(0, (0.42, 0.16, 1.24), (0.42, -0.24, 0.45), 26), (1, (0.42, 0.14, 1.22), (0.42, -0.23, 0.45), 27)],
        tenc=[(0, (-2.45, -0.90, 1.98), (-3.6, -0.92, 2.26), 44), (1, (-2.52, -0.90, 2.00), (-3.6, -0.92, 2.26), 45)],
        ceil=[(0, (0.40, -0.05, 1.14), (-2.7, 0.10, 1.92), 21), (1, (0.38, -0.05, 1.14), (-2.7, 0.02, 1.86), 21)],
        lock2=[(0, (-2.98, -0.20, 1.17), (-3.60, -0.55, 1.03), 50), (1, (-2.92, -0.18, 1.18), (-3.60, -0.55, 1.03), 48)],
        home2=[(0, *HOME[0]), (1, (-1.55, -0.98, 1.38), (-3.6, -0.93, 1.50), 27)],
        early=[(0, *HOME[0]), (1, (-1.55, -0.98, 1.38), (-3.6, -0.93, 1.50), 27)],
        sits=[(0, (0.44, -0.62, 1.24), (-0.60, -0.02, 1.26), 24), (1, (0.46, -0.52, 1.22), (-0.60, -0.02, 1.16), 25)],
        jacket=[(0, (0.16, -0.76, 1.14), (-0.44, -0.10, 0.99), 40), (1, (0.12, -0.74, 1.12), (-0.44, -0.10, 0.98), 41)],
        boots=[(0, (0.06, -1.62, 0.52), (0.00, -0.42, 0.13), 23), (1, (0.00, -1.50, 0.44), (-0.03, -0.42, 0.12), 23.5)],
        clock10=[(0, (-2.45, -0.90, 1.98), (-3.6, -0.92, 2.26), 44), (1, (-2.55, -0.90, 2.01), (-3.6, -0.92, 2.26), 46)],
        hear2=[(0, *K0, 26), (1, (0.42, -0.29, 1.20), (-1.54, -0.08, 1.23), 27)],
        dont=[(0, (0.42, -0.40, 1.22), (-0.70, 0.00, 1.24), 32), (1, (0.36, -0.38, 1.22), (-0.70, -0.01, 1.25), 34)],
        ask2=[("p4-0.15", *K0, 26), ("c2", (0.42, -0.29, 1.20), (-1.54, -0.08, 1.18), 26.5), ("w2-0.11", (0.40, -0.29, 1.20), (-1.54, -0.08, 1.18), 27)],
        stay=[(0, (0.20, -0.55, 1.22), (-3.6, -0.90, 1.45), 32), (1, (0.14, -0.56, 1.22), (-3.6, -0.90, 1.45), 34)],
        good=[(0, (0.40, -0.38, 1.22), (-0.70, 0.00, 1.24), 35), (0.45, (0.38, -0.37, 1.22), (-0.70, 0.00, 1.24), 37), (1, (0.40, -0.38, 1.21), (-0.70, 0.00, 1.23), 38)],
        rise=[(0, *K0, 26.5), (0.30, (0.45, -0.32, 1.20), (-1.54, -0.10, 1.22), 26.5), (1, (0.10, -1.05, 1.44), (-3.6, -0.95, 1.42), 27)],
        run=[(0, (0.00, -1.05, 1.44), (-3.6, -0.92, 1.42), 27), (0.62, (-2.30, -0.86, 1.36), (-3.62, -0.78, 1.24), 26), (1, (-2.48, -0.80, 1.32), (-3.64, -0.72, 1.16), 26)],
        porch2=[(0, (-2.35, -0.86, 1.34), (-4.0, -0.92, 1.36), 24), (0.4, (-2.40, -0.90, 1.34), (-4.13, -0.92, 1.44), 26), (1, (-2.48, -0.90, 1.35), (-4.13, -0.92, 1.47), 28)],
        gone=[(0, (-2.48, -0.88, 1.34), (-3.6, 0.9, 1.0), 27), (0.10, (-2.42, -0.84, 1.32), (-1.2, 1.2, 0.8), 28), (0.20, (-1.86, -0.92, 1.18), (-0.42, 0.04, 0.58), 30), (1, (-1.62, -0.98, 1.10), (-0.42, 0.04, 0.54), 34)],
        boots2=[(0, (-1.98, -0.24, 0.52), (-3.28, -0.93, 0.16), 33), (1, (-2.10, -0.32, 0.46), (-3.20, -0.92, 0.10), 35)],
        ten1=[(0, *K0, 26), (1, (0.43, -0.29, 1.20), (-1.54, -0.07, 1.22), 26.5)],
        melt=[(0, (-2.30, -0.30, 0.62), (-3.08, -0.90, 0.04), 34), (1, (-2.56, -0.46, 0.40), (-3.12, -0.91, 0.03), 38)],
        tip=[(0, (0.50, -0.31, 1.20), (-1.54, -0.05, 1.21), 25.4), (1, *K0, 26)],
    )
    out = []
    for a, b, n in SHOTS:
        for i, k in enumerate(keys[n]):
            s = k[0]
            if isinstance(s, str):
                if n in ("ask1", "ask2") and a.startswith("rw"):    # back at the question the picture stands still
                    if i < len(keys[n]) - 1:
                        continue
                    out += [(a, *look(*k[1:4], "cut")), (_at(b, -0.01), *look(*k[1:4]))]
                    continue
                out.append((s, *look(*k[1:4], *(("cut",) if i == 0 else ()))))
                continue
            out.append(((a, b, s), *look(*k[1:4], *(("cut",) if i == 0 else ()))))
    return out


M_RX = -16.5


def _at(a, d):
    """A mark a little earlier or later: "b1-0.15", -0.01 -> "b1-0.16"."""
    import re
    q = re.match(r"^(.*?)([+-]\d+\.?\d*)?$", a)
    return f"{q.group(1)}{float(q.group(2) or 0) + d:+.3f}"


def _timed(K):
    """Keys given as a part of a shot get their time in seconds (the narration is recorded, the marks stand)."""
    import dstage
    T = dstage.Clock(dict(slug="early"))
    out = []
    for q in K:
        if isinstance(q[0], tuple):
            a, b, s = q[0]
            a = T(a)
            b = END if b.startswith("end") else T(b)
            q = (f"{a + (b - a - 0.012) * s:.3f}", *q[1:])
        out.append(q)
    return out

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
CAPS = [("ten-0.20", "b2-0.10", 1570), ("keys-0.15", "stomps-0.14", 1590), ("b5-0.10", "b6-0.10", 1590), ("p1-0.26", "w1-0.10", 1570), ("p6-0.20", "g1-0.10", 1690), ("g2-0.10", "tip-0.10", 1610)]


def one(name, at, long, vol, hit=0.0, **k):
    """One sound; `hit` is where in the file its first strike lies, so that `at` is what the eye sees."""
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


IN, OUT = 0.17, 0.26
MIX = [
    # hook: the engine, the switch, two stomps. The orange light passes over the ceiling
    ("house_snow", "0", "b1-0.15", IN, LOOP), ("tv_low", "0", "b1-0.15", 0.12, LOOP), ("beacon", "0", "b1-0.15", 0.17, dict(loop=False, fade=0.05, fadein=0.002)),
    ("plow_far", "0", "hear-0.05", 0.20, dict(fade=0.4, fadein=0.05)), one("plow_stop", "hear-0.10", 2.4, 0.30, lp=1100), one("stomp_far", "a2_e+0.12", 1.4, 0.50, 0.02),
    # Dad's work, Dad at the door
    ("snow_night", "b1-0.15", "ten-0.20", 0.16, LOOP), ("plow_pass", "b1-0.15", "ten-0.20", 0.42, dict(loop=False, fade=0.10, fadein=0.05, start=0.90)),
    ("house_snow", "ten-0.20", "engine-0.15", IN, LOOP), one("cold_door", "ten-0.12", 1.5, 0.34, 0.02, fade=0.15), ("tv_low", "b2-0.10", "engine-0.15", 0.12, LOOP),
    # nine fifty: engine, keys, two stomps, nobody
    ("snow_night", "engine-0.15", "keys-0.15", 0.16, LOOP), ("plow_far", "engine-0.15", "keys-0.15", 0.40, dict(fade=0.08, fadein=0.03)),
    ("house_snow", "keys-0.15", "stomps-0.14", IN, LOOP), one("key_lock", "keys+0.12", 1.0, 0.46),
    ("snow_night", "stomps-0.14", "b4-0.10", OUT, LOOP), one("stomp_two", "stomps+0.92", 1.4, 0.62, 0.02),
    # Mom; then Dad
    ("house_snow", "b4-0.10", "then-0.20", IN, LOOP), one("wool_coat", "b4+0.10", 1.6, 0.12), one("breath_in", "b4+1.55", 1.9, 0.14, fadein=0.2),
    ("snow_night", "then-0.20", "b5-0.10", 0.20, LOOP), ("plow_far", "then-0.20", "b5-0.10", 0.22, LOOP), one("stomp_two", "then+0.52", 1.3, 0.60, 0.02),
    ("house_snow", "b5-0.10", "p1-0.26", IN, LOOP), one("paper_flutter", "b5+0.20", 1.4, 0.10, fade=0.5), ("clock_room", "b5-0.10", "b6-0.10", 0.16, LOOP),
    ("tv_low", "b6-0.10", "p1-0.26", 0.17, LOOP), one("stomp_far", "p1-0.95", 1.2, 0.46, 0.02),
    # question one
    ("house_snow", "p1-0.26", "w1-0.10", 0.20, LOOP), one("knock_glass", "p1+0.95", 1.2, 0.0), one("latch_shut", "open+0.05", 0.9, 0.42), one("latch_shut", "open+0.48", 0.9, 0.46), one("latch_shut", "c1+1.70", 0.9, 0.30), one("latch_shut", "c1+3.90", 0.9, 0.36),
    ("house_snow", "w1-0.10", "got1-0.70", IN, LOOP), one("bare_pats", "w1-0.10", 0.62, 0.16), one("latch_open", "w1+0.56", 0.9, 0.40),
    ("snow_night", "got1-0.70", "got1+1.60", OUT, LOOP), one("cold_door", "got1-0.72", 2.3, 0.44, 0.20, start=0.10), one("cushion", "got1+0.98", 0.90, 0.72, 0.20, fade=0.05), one("breath_cold", "got1-0.05", 0.80, 0.20, fade=0.2),
    ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE),
    # wait
    ("house_snow", "rw1", "p2-0.31", IN, LOOP), ("clock_room", "d1-0.15", "orange-0.10", 0.20, LOOP), ("tv_low", "d1-0.15", "d2-0.15", 0.12, LOOP), one("bed_creak", "d1+0.05", 1.4, 0.12),
    ("plow_far", "d2+0.10", "orange+0.60", 0.18, dict(fade=0.3, fadein=0.5)), ("beacon", "orange-0.10", "p2-0.31", 0.26, dict(loop=False, fade=0.10, fadein=0.03, start=1.51)), one("plow_stop", "orange+0.35", 2.4, 0.36, lp=1300), one("key_lock", "keys2-0.02", 1.3, 0.46),
    ("house_snow", "p2-0.31", "e1-0.10", IN, LOOP), one("cold_door", "p2-0.21", 2.4, 0.36, 0.02, fade=0.4), ("beacon", "p2-0.31", "e1-0.10", 0.10, dict(loop=False, fade=0.10, fadein=0.05, start=1.53)),
    # the next night
    ("snow_night", "e1-0.10", "e2-0.10", 0.15, LOOP), one("cold_door", "e1+0.24", 2.6, 0.38, 0.02, fade=0.4),
    ("house_snow", "e2-0.10", "p3-0.25", IN, LOOP), ("tv_low", "e2-0.10", "e3-0.10", 0.14, LOOP), one("cushion", "e2+0.55", 1.6, 0.30, 0.42), one("wool_coat", "jacket-0.10", 1.5, 0.22),
    ("clock_room", "e3-0.10", "e3_e+0.05", 0.24, LOOP), one("plow_stop", "e3_e+0.05", 1.25, 0.46, start=0.55, lp=1500, fade=0.3), one("key_lock", "e3_e+0.78", 0.80, 0.48, fade=0.1), one("stomp_far", "e3_e+1.52", 0.75, 0.66, 0.02),
    ("house_snow", "p3-0.25", "p5-0.20", 0.19, LOOP), ("tv_low", "p3-0.25", "got2+0.42", 0.09, LOOP), one("wool_coat", "p3-0.20", 1.2, 0.14),
    # question two: he stays; the shape goes away; the picture goes out
    one("wool_coat", "w2-0.05", 1.0, 0.12), one("steps_shingle", "w2+0.55", 1.2, 0.0), ("snow_steps", "w2+0.55", "p5-0.10", 0.16, dict(loop=False, fade=0.4, fadein=0.05, lp=900)),
    ("house_snow", "p5-0.20", "got2+1.60", 0.19, LOOP), one("tv_off", "got2+0.42", 1.1, 0.62, 0.02), one("wool_coat", "got2+0.75", 0.80, 0.32, fade=0.04), one("breath_cold", "got2+0.95", 0.62, 0.30, fade=0.03),
    ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE),
    # he runs to the door
    ("house_snow", "rw2", "f2-0.10", IN, LOOP), ("tv_low", "rw2", "run-0.20", 0.09, LOOP), one("cushion", "run-0.55", 0.9, 0.22), ("bare_pats", "run-0.15", "f2-0.55", 0.26, dict(loop=False, fade=0.2, fadein=0.002, rate=1.5)), one("cold_door", "f2-0.62", 2.6, 0.44, 0.02, fade=0.5),
    ("snow_night", "f2-0.10", "couch-0.30", OUT, LOOP), ("house_snow", "couch-0.30", "p6-0.20", 0.14, LOOP), one("cushion", "couch+0.45", 1.3, 0.16, lp=1200),
    ("snow_night", "p6-0.20", "g1-0.10", 0.20, LOOP), one("boots_in", "p6-0.20", 2.3, 0.56),
    # ten minutes ago
    ("house_snow", "g1-0.10", "end", IN, LOOP), ("tv_low", "g1-0.10", "end", 0.12, LOOP), one("wool_coat", "g1+0.15", 1.2, 0.12), ("clock_room", "g2-0.10", "tip-0.10", 0.20, LOOP),
    ("plow_far", "tip+0.55", "end", 0.20, dict(fade=0.05, fadein=0.9)), ("beacon", "tip+1.105", "end", 0.17, dict(loop=False, fade=0.05, fadein=0.25, start=1.33)),
]
MIX = [q for q in MIX if q[3] > 0]
SOUND = dict(drone=[("0", 0.30), ("b1-0.15", 0.08), ("b2-0.10", 0.16), ("b3-0.12", 0.36), ("then-0.20", 0.08), ("b5-0.10", 0.16), ("clock-0.17", 0.30), ("c1", 0.40), ("w1", 0.30), ("got1", 0.52), ("rw1", 0.18), ("orange-0.10", 0.05), ("e1-0.10", 0.24),
                    ("jacket", 0.34), ("boots", 0.42), ("e3", 0.30), ("p3-0.10", 0.46), ("c2", 0.44), ("w2", 0.30), ("p5", 0.50), ("rw2", 0.18), ("run", 0.24), ("f2", 0.34), ("couch-0.30", 0.46), ("p6", 0.26), ("g1", 0.42), ("tip", 0.34)],
             booms=[("b3-0.10", 0.30), ("got1+1.02", 0.55), ("p3-0.20", 0.40), ("got2+0.44", 0.45), ("couch-0.05", 0.40), ("g2-0.05", 0.11)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[])

SAY = [
    dict(id="a1", text="My dad is sitting right next to me.", pre=0.55, post=0.55),
    dict(id="a2", text="And I can hear him coming home.", post=0.95, marks={"hear": "hear"}),
    dict(id="b1", text="Dad drives the snowplow. Every night, he's home at ten.", post=0.55, marks={"ten": "ten"}),
    dict(id="b2", text="But at nine fifty, we hear him. ... The engine. ... The keys. ... Two stomps on the mat.", post=0.60, marks={"nine": "nine", "engine": "engine", "keys": "keys", "stomps": "Two"}),
    dict(id="b3", text="And there's nobody there.", gain=1.6, post=0.75, marks={"nobody": "nobody"}),
    dict(id="b4", text="Mom calls it the early one. ... It comes first. Then Dad comes.", post=0.55, marks={"then": "Then"}),
    dict(id="b5", text="So we have one rule. Nobody opens the door before ten.", post=0.80, marks={"rule": "rule"}),
    dict(id="b6", text="Tonight I'm home alone. ... It's nine fifty.", post=0.70, marks={"clock": "nine"}),
    dict(id="p1", text="It's freezing, buddy. I lost my key. ... Open up.", voice="edad", pre=1.10, post=0.45, marks={"open": "Open"}),
    dict(id="c1", hold=6.0),
    dict(id="w1", text="Coming, Dad!", gain=0.70, pre=0.1, post=0.40),
    dict(id="got1", hold=2.1),
    dict(id="rw1", hold=1.7),
    dict(id="d1", text="I sit on my hands. ... I wait.", pre=1.7, post=0.75),
    dict(id="d2", text="Ten o'clock. ... Orange light, all over the ceiling. ... Then the keys.", post=0.60, marks={"orange": "Orange", "keys2": "keys"}),
    dict(id="p2", text="Hey, buddy. ... You're still up?", voice="edad3", gain=1.35, post=0.80),
    dict(id="e1", text="The next night he's home early. Nine fifty.", post=0.55, marks={"early": "early"}),
    dict(id="e2", text="He sits down next to me. He doesn't take his jacket off. ... His boots are dry.", post=0.65, marks={"jacket": "jacket", "boots": "boots"}),
    dict(id="e3", text="And at ten ...", post=2.30, marks={"at": "at"}),
    dict(id="p3", text="Don't open it. ... That's only the early one.", voice="edad2", gain=0.80, post=0.60),
    dict(id="p4", text="Buddy? ... Who are you talking to?", voice="edad", post=0.40, marks={"who": "Who"}),
    dict(id="c2", hold=6.0),
    dict(id="w2", text="I stay on the couch.", pre=0.1, post=0.35),
    dict(id="p5", text="Good boy.", voice="edad2", gain=0.68, post=0.30),
    dict(id="got2", hold=2.1),
    dict(id="rw2", hold=1.7),
    dict(id="f1", text="The early one always comes first. ... So I run to the door.", pre=1.7, post=0.70, marks={"run": "run"}),
    dict(id="f2", text="Snow on his shoulders. ... And nobody on the couch.", post=0.75, marks={"couch": "nobody"}),
    dict(id="p6", text="Come on. Let's watch the end.", voice="edad3", gain=1.45, post=0.90),
    dict(id="g1", text="That was ten minutes ago.", post=0.85),
    dict(id="g2", text="The snow on the mat still hasn't melted.", post=1.10, marks={"melted": "melted"}),
    dict(id="tip", hold=3.6),
]

EP = dict(
    slug="early", look="plog", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_timed(_camera()), cap_y=CAPS,
    spoken={},
    black=[("got1+1.60", "rw1"), ("got2+1.60", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.75", "rw2")],
    choices=[dict(id="c1", title="DO YOU OPEN THE DOOR?", a="OPEN", b="WAIT TEN MINUTES", wrong="a", rewind="rw1", again="d1-0.15"),
             dict(id="c2", title="WHO IS YOUR DAD?", a="THE ONE NEXT TO ME", b="THE ONE OUTSIDE", wrong="a", rewind="rw2", again="f1-0.15")],
    pairs=[("dad", "hand"), ("dad", "hand2"), ("dad", "legs"), ("dad", "door"), ("mom", "door"), ("legs", "hand"), ("legs", "hand2"), ("hand", "door")],
    mix=MIX, sound=SOUND,
    say=SAY,
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

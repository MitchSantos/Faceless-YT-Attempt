"""Nightmare Minutes EP53, decision: My Wife Dropped a Lime. She Didn't Get Up (after Mae Nak of Phra Khanong, Thailand). No gore.
Folklore (docs/horror/SLATE.md, story 53): a soldier comes home, the neighbours warn him, his wife drops a lime and her arm reaches from the porch to the
ground; he hides behind a bush with sticky leaves and then in the temple. The water jar, the ferryman, the missing reflection and the ending are ours.
She never stands up in this film. She has no reflection. Green is only the lime and the leaves."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

FZ, WZ, TY, TZ = 2.35, -0.38, -20.0, 1.70                       # as in khlong.py
NX, NY = 0.05, 1.62                                             # where she sits, always
GX, GY = 0.49, 1.42                                             # the gap
WARM, TEAL, BACK = (1.0, 0.66, 0.36), (0.42, 0.72, 0.90), (0.62, 0.80, 1.0)


def look(p, q, ln, *cut, roll=0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            return p + (q - p) * ease(t, a, b)
    return keys[-1][1]


SHOTS = (("0", "b1-0.20", "hook"), ("b1-0.20", "home-0.10", "canal"), ("home-0.10", "o1-0.20", "shut"), ("o1-0.20", "b2-0.15", "ferry"), ("b2-0.15", "smile-0.12", "porch"), ("smile-0.12", "b3-0.15", "smiling"), ("b3-0.15", "stick-0.10", "sleeve"),
         ("stick-0.10", "b4-0.15", "bushtop"), ("b4-0.15", "b5-0.15", "dinner"), ("b5-0.15", "b6-0.15", "drop"), ("b6-0.15", "n1-0.15", "peek"), ("n1-0.15", "w1-0.10", "ask1"), ("w1-0.10", "rw1", "truth"), ("rw1", "d1-0.10", "ask1"),
         ("d1-0.10", "d2-0.15", "back"), ("d2-0.15", "wash-0.10", "eat"), ("wash-0.10", "d3-0.15", "stairs"), ("d3-0.15", "run-0.10", "jar"), ("run-0.10", "d4-0.15", "listen"), ("d4-0.15", "n4-0.15", "dry"), ("n4-0.15", "n4_e+0.25", "edge"),
         ("n4_e+0.25", "w2-0.10", "ask2"), ("w2-0.10", "rw2", "boat"), ("rw2", "e1-0.10", "ask2"), ("e1-0.10", "e2-0.15", "bush"), ("e2-0.15", "f1-0.15", "dawn"), ("f1-0.15", "f2-0.15", "temple"), ("f2-0.15", "f3-0.20", "drop2"),
         ("f3-0.20", "f4-0.15", "handed"), ("f4-0.15", "end+9", "last"))
DUSK = ("canal", "shut", "ferry", "porch", "smiling", "sleeve", "bushtop")
PORCH = ("smiling", "sleeve", "dinner", "drop", "peek", "ask1", "truth", "back", "eat", "listen")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import eire as E
    import khlong as M
    import nstage
    from mathutils import Matrix, Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 1200
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = M.mats()
    rng = random.Random(4)
    st.house, st.canal, st.nak, st.temple, st.boat, st.jar = M.House(m), M.Canal(m, rng), M.Nak(m), M.Temple(m), M.Boat(m), M.Jar(m)
    st.nak.unmirrored()
    for o in bpy.data.objects:                                  # the lamp is in the water, and she is not
        if o.name.startswith("hsl"):
            o.visible_glossy = True
    st.bush = M.Bush(m, (-1.45, -2.15, 0), EYE, EYE2)
    st.dinner, st.ferry = M.Dinner(m, (0.0, 0.85, FZ)), M.Ferryman(m)
    st.huts = [M.Hut(m, x, 0.4, s) for x, s in ((-16.5, 51), (-11.0, 52), (9.5, 53), (14.5, 54))]
    st.lime, _ = M.lime(m)
    st.my = {k: M.myhand("me_" + k, m, s) for k, s in (("l", -1), ("r", 1))}
    st.stuck = M.Stuck(m)
    st.hero = bpy.data.objects.new("hero", M.leaf_mesh(m["green"], 0.23, 0.040, 77))
    st.pack = M.D.loft("pack", [[(math.cos(a) * r * (1 + 0.06 * math.sin(7 * a + 14 * z) + 0.03 * math.sin(11 * a)), math.sin(a) * r * 0.8 * (1 + 0.05 * math.sin(6 * a + 20 * z)), z) for a in [2 * math.pi * i / 40 for i in range(40)]] for r, z in ((0.02, 0), (0.17, 0.01), (0.21, 0.08), (0.20, 0.17), (0.13, 0.25), (0.04, 0.27), (0.05, 0.31), (0.01, 0.315))], m["blouse"], None)
    sc.collection.objects.link(st.hero)
    st.dust = E.Puffs("dust", 8, 0.9)
    # inside the bush: leaves all round the edge of what I can see
    fr = Matrix.Translation(EYE) @ (V3(EYE2) - V3(EYE)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.frame = []
    for k in range(26):
        an = 2 * math.pi * k / 26 + rng.uniform(-0.10, 0.10)
        d = rng.uniform(0.40, 0.72)
        if 0.02 < an % (2 * math.pi) < 1.30:                    # here comes the hand
            continue
        x, y = 0.40 * d * math.copysign(abs(math.cos(an)) ** 0.7, math.cos(an)), 0.70 * d * math.copysign(abs(math.sin(an)) ** 0.7, math.sin(an))
        o = bpy.data.objects.new("inleaf", M.leaf_mesh(m["green"], rng.uniform(0.15, 0.22), rng.uniform(0.024, 0.034), 200 + k))
        sc.collection.objects.link(o)
        turn = math.atan2(-y, -x) - math.pi / 2 + rng.uniform(-0.7, 0.7)    # they point to the middle
        o.matrix_world = fr @ Matrix.Translation((x * 1.10, y * 1.10, -d)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(rng.uniform(-0.7, 0.7), 4, "Y") @ Matrix.Rotation(rng.uniform(-0.5, 0.3), 4, "X")
        st.frame.append((o, o.matrix_world.copy()))
    w = sc.world.node_tree
    bg = next(n for n in w.nodes if n.type == "BACKGROUND")
    ray, gl, mx, mr = w.nodes.new("ShaderNodeLightPath"), None, w.nodes.new("ShaderNodeMath"), w.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    w.links.new(ray.outputs["Is Camera Ray"], mx.inputs[0]), w.links.new(ray.outputs["Is Glossy Ray"], mx.inputs[1])
    w.links.new(mx.outputs[0], mr.inputs["Value"]), w.links.new(mr.outputs["Result"], bg.inputs["Strength"])
    mr.inputs["To Max"].default_value = 1.0
    st.amb = mr.inputs["To Min"]
    st.says = BI.words(EP["slug"], ("n1", "n2", "n3", "n4", "n5"))
    st.saysf = BI.words(EP["slug"], ("o1",))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.shaft = M.BZ.lamp("shaft", "SPOT", (1.0, 0.62, 0.30), 0.0, 0.02)
    st.shaft.data.spot_size, st.shaft.data.spot_blend = 0.62, 0.55
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transparent_max_bounces = 48
    return sc


EYE, EYE2 = (-1.42, -2.42, 0.88), (-0.62, 0.0, 1.75)            # inside the bush


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector as V3
    o = st.area[k]
    o.data.energy, o.data.size, o.data.color = e, size, col
    o.matrix_world = Matrix.Translation(p) @ (V3(q) - V3(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import bpy
    import birch as BI
    import khlong as M
    from mathutils import Matrix, Vector as V3
    T, t, cam = st.T, f["t"], f["cam"]
    name, a, b = shot(T, t)
    c = cam.translation.copy()
    S, C, PI, tr, rot, B = math.sin, math.cos, math.pi, M.tr, M.rot, M.B
    L = lambda *p: cam @ V3(p)    # noqa: E731
    Dv = lambda *p: cam.to_3x3() @ V3(p)    # noqa: E731
    sun = lambda d, e, col, ang=0.05: (setattr(st.sun.data, "energy", e), setattr(st.sun.data, "color", col), setattr(st.sun.data, "angle", ang), setattr(st.sun, "matrix_world", V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()))    # noqa: E731
    nk, view = st.nak, st.sc.view_settings
    for k in range(4):
        st.area[k].data.energy = 0.0
    st.shaft.data.energy = 0.0
    st.boat.set(), st.ferry.hide(), st.stuck.set(), nk.hide(), st.jar.set()
    for i, (o, q) in enumerate(st.frame):
        o.matrix_world = q @ rot(0.05 * S(0.9 * t + i), 4, "X") if name in ("bush", "dawn") else M.FAR
    st.lime.matrix_world = st.hero.matrix_world = st.pack.matrix_world = M.FAR
    for h in st.my.values():
        h.place()
    for i in range(8):
        st.dust.set(i, (0, 0, -300), c, 0.1, 0.0, (1, 1, 1), 0.0)
    blink = 1 - max(0.0, 1 - abs((t % 4.3) - 2.2) / 0.09)
    jaw = BI.talk(st.says, t)

    def mine(k, w, a_, n_, curl):
        st.my[k].set(*curl)
        st.my[k].place(B.grip(L(*w), Dv(*a_), Dv(*n_)))
        return st.my[k]

    def she(**k):
        q = dict(sit=True, lean=0.04, lids=blink, jaw=jaw, smile=0.55)
        q.update(k)
        q["smile"] = min(0.46, 0.66 * q["smile"])                # a wide smile spoils her
        nk.pose(tr((NX, NY, FZ)), **q)

    # ---- hour of the day
    lamp, inn, mist, mk, rip, stars, hutl = 30.0, 26.0, (0.050, 0.082, 0.100), 0.5, 0.030, True, 1.0
    if name in DUSK:
        st.sky((0.46, 0.235, 0.140), (0.060, 0.100, 0.175), 1.0), BI.mist((0.165, 0.135, 0.140))
        sun((-0.75, 0.25, -0.35), 1.1, (1.0, 0.62, 0.40), 0.2)
        view.exposure, st.amb.default_value, mist, stars = 0.62, 1.5, (0.300, 0.190, 0.150), False
        lamp, inn = 34.0, 30.0
    elif name == "dawn":
        st.sky((1.05, 0.60, 0.28), (0.40, 0.48, 0.60), 1.0), BI.mist((0.78, 0.47, 0.25))
        sun((0.60, -0.62, -0.42), 5.0, (1.0, 0.80, 0.56), 0.04)
        view.exposure, st.amb.default_value, mist, stars, lamp, inn, hutl = 0.30, 1.1, (0.95, 0.62, 0.36), False, 0.0, 0.0, 0.0
    else:
        st.sky((0.085, 0.120, 0.150), (0.014, 0.026, 0.055), 1.0), BI.mist((0.046, 0.076, 0.094))
        sun((0.45, 0.35, -0.80), 1.5, (0.58, 0.76, 1.0), 0.05)
        view.exposure, st.amb.default_value = 0.85, 1.7
    if name in PORCH and name not in DUSK:
        view.exposure = 0.88

    # ---- what is where
    if name in DUSK and name not in ("sleeve", "bushtop", "smiling"):
        X = path(t, (T("b1-0.20"), -27.0), (T("home-0.10"), -21.5)) if name == "canal" else (-18.6 + 1.25 * (t - T("home-0.10")) if name == "shut" else (-9.0 + 0.55 * (t - a) if name == "ferry" else 0.0))
        MB = tr((X, -8.6, WZ + 0.012 * S(1.7 * t))) @ rot(PI / 2, 4, "Z") @ rot(0.012 * S(1.3 * t), 4, "Y")
        if name in ("canal", "ferry"):
            st.boat.set(MB)
            st.pack.matrix_world = MB @ tr((0.06, -0.62, -0.06)) @ rot(0.5, 4, "Z")
    elif name in ("bushtop", "ask2", "stairs", "edge", "listen"):
        st.boat.set(tr((1.10, -4.35, WZ + 0.010 * S(1.4 * t))) @ rot(0.24 + 0.015 * S(0.7 * t), 4, "Z") @ rot(0.012 * S(1.1 * t), 4, "Y"))
    home = T("home")
    for i, h in enumerate(st.huts):
        k = ease(t, home + 0.75 + 1.45 * i, home + 1.10 + 1.45 * i) if name in ("shut", "ferry", "canal") else 1.0
        h.set(k, hutl, ease(t, home + 0.20 + 1.45 * i, home + 0.68 + 1.45 * i))
    st.dinner.root.location = (0.0, 0.85, FZ) if name in PORCH and name not in ("sleeve", "peek", "smiling") else (0, -400, 0)
    if st.dinner.root.location.y > -300:
        st.dinner.set(t, c, 1.0 if name in ("dinner", "drop") else 0.45)
    else:
        for i in range(7):
            st.dinner.steam.set(i, (0, 0, -300), c, 0.1, 0.0, (1, 1, 1), 0.0)
    if name in ("porch",):
        st.dinner.root.location = (0.0, 0.85, FZ)
    st.house.set(t, c, lamp, inn, 0.34)
    st.temple.set(t, c, (46.0 if name in ("drop2", "handed") else 22.0) if name in ("temple", "drop2", "handed", "last") else 0.0)
    st.canal.moon.set(c, (0.36, -0.86, 0.42) if name == "temple" else None, 0.040, 0.30)
    dl = tuple(st.canal.moon.o.matrix_world.translation)
    del dl

    gz = lambda x, y: M.ground_z(x, y)    # noqa: E731
    sh = V3((NX + 0.112, NY + 0.05, FZ + 0.50))                 # her left shoulder, roughly
    over = [(0.36, 1.53, FZ + 0.44), (0.485, 1.44, FZ + 0.27), (GX, GY, FZ + 0.02)]      # over her knee and into the gap

    if name == "hook":
        t2 = T("a2")
        z0 = gz(GX, GY)
        lm = V3((0.50, 2.02, gz(0.50, 2.02) + 0.021))
        down = B.grip(V3((GX, GY, 1.52)), V3((0.02, 0.10, -1)), V3((-0.25, -0.95, -0.1)))
        low = B.grip(V3((GX - 0.02, GY + 0.06, 0.38)), V3((0.05, 0.35, -1)), V3((-0.25, -0.90, -0.30)))
        flat = lambda x, y, z, az: B.grip(V3((x, y, z0 + z)), V3((S(az), C(az), -0.22)), V3((0, 0.22, -1)))    # noqa: E731
        pat = lambda q: 0.050 * abs(S(PI * q)) if 0 < q < 1 else 0.0    # noqa: E731
        ups = sum(pat((t - x) / 0.32) for x in (1.90, 2.32, 2.80))
        H = M.keyed(t, (0.0, down), (1.25, low), (1.72, flat(0.40, 1.60, 0.085, -0.35)), (2.30, flat(0.31, 1.70, 0.085, -0.15)), (2.80, flat(0.36, 1.80, 0.085, 0.25)), (t2 + 0.30, flat(0.455, 1.875, 0.090, 0.18)), (t2 + 0.85, flat(0.472, 1.902, 0.078, 0.18)),
                    (T("a2_e") + 0.10, flat(0.472, 1.902, 0.080, 0.18)), (T("a2_e") + 1.0, B.grip(V3((GX, GY + 0.04, 0.95)), V3((0.02, 0.15, -1)), V3((-0.25, -0.95, -0.1)))))
        H = tr((0, 0, ups)) @ H
        g = ease(t, t2 + 0.62, t2 + 0.95)
        cu = 0.18 + 0.10 * S(9 * t) * (1.8 < t < t2 + 0.3)
        nk.arms[1].h.set((cu + (0.66 - cu) * g,) * 2 + (cu + 0.06 + (0.74 - cu) * g,) * 2, 0.20 + 0.40 * g)
        w = H.translation
        she(hands=(None, (over + [tuple(V3((GX, GY, FZ)).lerp(w, q) + V3((0.03 * S(3 * PI * q), 0.03 * S(2 * PI * q), 0))) for q in (0.2, 0.4, 0.6, 0.8)], H)))
        st.lime.matrix_world = tr(lm) @ rot(1.3, 4, "X") if g < 0.98 else H @ tr((0.004, -0.040, 0.085)) @ rot(0.6, 4, "X")
        for i, x in enumerate((1.74, 2.22, 2.64, 3.12)):
            q = (t - x) / 0.9
            if 0 < q < 1:
                p = (0.38, 0.30, 0.38, 0.47)[i], (1.74, 1.84, 1.93, 2.00)[i]
                for j in range(2):
                    st.dust.set(2 * i + j, (p[0] + (j - 0.5) * 0.16 * (1 + q), p[1] - 0.05, z0 + 0.03 + 0.07 * q), c, 0.10 + 0.20 * q, float(0.085 * min(1, 8 * q) * (1 - q) ** 1.5), (1.0, 0.70, 0.42), 0.4 * j + 0.2 * q)
        st.shaft.data.energy = 520.0
        st.shaft.matrix_world = tr((GX - 0.03, 1.14, FZ + 1.10)) @ V3((-0.02, 0.70, -3.45)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        fill(st, 0, (0.9, -1.0, 1.3), (0.45, 1.5, 0.7), 1.2, 44, TEAL), fill(st, 1, (-0.75, 2.35, 0.75), (0.45, 1.6, 0.55), 0.6, 7.5, WARM), fill(st, 2, (1.2, 2.2, 1.9), (0.49, 1.42, 1.5), 0.6, 6.0, WARM)
    elif name == "canal":
        fill(st, 0, tuple(c + V3((-0.6, 0.4, 1.2))), tuple(c + V3((1.6, 0, -0.7))), 1.2, 9, (1.0, 0.70, 0.52))
    elif name == "ferry":
        G = MB @ tr((0.0, 1.72, -0.075)) @ rot(-0.10, 4, "Z")
        ph = 2.1 * (t - a)
        T_ = G
        g = st.ferry.g
        lean = 0.10 + 0.07 * S(ph)
        A_ = V3((0.12 + 0.03 * S(ph), -0.37 - 0.03 * C(ph), 0.98 + 0.03 * C(ph)))               # the middle of the oar, local
        ax = V3((-0.62, 0.16 * S(ph), 0.80)).normalized()
        look_ = ease(t, a + 0.35, a + 1.1) - ease(t, T("o1_e") + 0.05, T("o1_e") + 0.75)
        g.pose(T_, lean=lean, nod=0.14 - 0.05 * look_, turn=-0.75 + 0.75 * look_, hands=(None, None), feet=((-0.10, -0.03, 0.0, 0.0), (0.12, 0.08, 0.0, 0.0)))
        hs = []
        for i, q in ((0, 0.20), (1, -0.16)):
            hs.append(g.clasp(g.T, i, (G @ (A_ + ax * q)), (G.to_3x3() @ ax), (0.3, 0.9, 0.2) if i == 0 else (-0.3, 0.9, 0.2)))
        g.pose(T_, lean=lean, nod=0.14 - 0.05 * look_, turn=-0.75 + 0.75 * look_, hands=tuple(hs), feet=((-0.10, -0.03, 0.0, 0.0), (0.12, 0.08, 0.0, 0.0)))
        for h in g.hands:
            h.set((0.95, 0.98, 1.0, 1.04), 0.75)
        g.look(14 * (1 - look_), 2, 0.92 * blink, 0.55 * BI.talk(st.saysf, t))
        st.ferry.oar.matrix_world = tr(G @ A_) @ (G.to_3x3() @ ax).to_track_quat("Z", "Y").to_matrix().to_4x4()
        p = G @ V3((0, 0, 1.45))
        fill(st, 0, tuple(p + V3((1.2, -1.3, -0.55))), tuple(p + V3((0, 0, 0.1))), 0.9, 34, (1.0, 0.68, 0.48)), fill(st, 1, tuple(p + V3((-1.0, 1.4, 0.8))), tuple(p), 1.0, 18, (0.55, 0.70, 1.0)), fill(st, 2, tuple(p + V3((-0.5, -1.2, -0.7))), tuple(p + V3((0, 0, 0.12))), 0.5, 9, (1.0, 0.78, 0.62))
    elif name == "porch":
        she(yaw=0.10, smile=0.35 + 0.35 * ease(t, T("smile"), T("smile") + 0.6), lids=1.0)
        fill(st, 0, (-0.2, -0.2, FZ + 1.5), (NX, NY, FZ + 0.6), 0.5, 20, WARM)
    elif name == "smiling":
        she(lean=0.02, yaw=0.10 - 0.10 * ease(t, a, a + 0.8), nod=0.03, tilt=0.05, lids=1.0, gaze=(0, 0), smile=0.25 + 0.60 * ease(t, a + 0.10, a + 0.95))
        fill(st, 0, (-0.75, 0.62, FZ + 0.86), (NX, NY, FZ + 0.76), 0.55, 12, (1.0, 0.72, 0.48)), fill(st, 1, (0.9, 0.5, FZ + 0.72), (NX, NY, FZ + 0.76), 0.7, 4.5, (0.95, 0.60, 0.50))
    elif name == "sleeve":
        k = ease(t, T("pick") - 0.15, T("pick") + 0.35)
        she(lean=-0.10 + 0.13 * ease(t, T("pick") + 0.6, b), yaw=0.0, nod=0.05, gaze=(4, -14), smile=0.30 + 0.35 * ease(t, T("pick") + 0.6, b),
            hands=tuple(B.grip(V3((NX + s * 0.115, NY - 0.135, FZ + 0.385)), V3((-s * 0.55, 0.10, 0.80)), V3((-s * 0.3, 0.9, 0.1))) for s in (-1, 1)))
        for h in nk.arms:
            h.h.set((0.55, 0.60, 0.66, 0.72), 0.35)
        W_ = (0.070, -0.100 + 0.004 * S(1.7 * t), -0.620)
        h = mine("l", W_, (0.94, 0.16, -0.24), (-0.10, -0.55, -0.80), ((0.25, 0.30, 0.36, 0.42), 0.30))
        M0 = h.root.matrix_world.copy()
        st.stuck.set(M0, (0,) if t > T("pick") + 0.10 else ())
        up = ease(t, T("pick") + 0.10, T("pick") + 0.60)
        fr = ease(t, a, T("pick") - 0.05)
        p1 = cam.inverted() @ (M0 @ V3((0.0, 0.052, -0.165)))
        F2, N2 = V3((-0.58, 0.62, -0.52)).normalized(), V3((-0.42, -0.02, -0.90)).normalized()
        w = p1 - F2 * 0.108 - N2 * 0.034
        w = V3((0.24, -0.46, -0.34)).lerp(w, fr).lerp(w + V3((0.115, -0.035, 0.060)), up)
        tip = w + F2 * 0.112 + N2 * 0.040
        h2 = mine("r", tuple(w), tuple(F2), tuple(N2), ((0.62 + 0.12 * k, 0.70, 0.82, 0.92), 0.42 + 0.14 * k))
        if up > 0:
            y_, z_ = Dv(-0.62, 0.74, 0.24).normalized(), Dv(0.20, -0.14, 0.97)
            x_ = y_.cross(z_).normalized()
            st.hero.matrix_world = tr(L(*tip)) @ Matrix((x_, y_, x_.cross(y_))).transposed().to_4x4() @ rot(0.10 * S(5 * t), 4, "Y") @ Matrix.Scale(0.55, 4) @ tr((0, -0.03, 0))
        fill(st, 0, (-0.55, 0.05, FZ + 1.55), tuple(L(0, -0.08, -0.55)), 0.4, 2.6, WARM), fill(st, 1, (0.5, 0.3, FZ + 1.4), (NX, NY, FZ + 0.6), 0.5, 20, WARM)
    elif name == "bushtop":
        fill(st, 0, (-0.6, -0.9, FZ + 0.3), (-1.45, -2.15, 0.6), 0.8, 30, WARM)
    elif name in ("dinner", "drop"):
        td = T("dropped")
        p0 = V3((0.275, 1.235, FZ + 0.300))
        grab = B.grip(V3((0.240, 1.268, FZ + 0.330)), V3((0.16, -0.90, -0.24)), V3((-0.10, -0.20, -1)))
        op = ease(t, td - 0.06, td + 0.08) if name == "drop" else 0.0
        go = max(0.0, t - (td + 1.10)) if name == "drop" else 0.0
        a1 = nk.arms[1]
        a1.h.set(tuple((0.62, 0.66, 0.70, 0.78)[i] * (1 - op) + (0.10, 0.12, 0.16, 0.20)[i] * op for i in range(4)), 0.55 - 0.40 * op)
        q = ease(t, a + 0.1, a + 0.9) if name == "dinner" else 1.0
        look2 = dict(yaw=-0.06, nod=0.04, smile=0.60 + 0.15 * op, gaze=(0, 0))
        if go <= 0:
            she(hands=(None, grab), **look2)
        else:
            z = path(go, (0.0, FZ + 0.30), (0.45, FZ + 0.16), (2.6, 0.55), (9.0, 0.40))
            k = ease(go, 0.0, 0.45)
            H = M.blend(grab, B.grip(V3((GX, GY, z)), V3((0, -0.04, -1)), V3((-0.8, -0.5, 0))), k)
            H.translation.z = max(H.translation.z, FZ + 0.20) if H.translation.x < 0.44 else z
            w = H.translation
            if z > FZ - 0.05:
                she(hands=(None, ([tuple(V3((0.36, 1.53, FZ + 0.44)).lerp(V3((GX, GY, max(z + 0.22, FZ + 0.30))), q_)) for q_ in (0.0, 0.7)], H)), **look2)
            else:
                she(hands=(None, (over + [tuple(V3((GX, GY, FZ)).lerp(w, q_)) for q_ in (0.3, 0.7)], H)), **look2)
        # the lime: in her fingers, falls, hops, rolls to the gap and is gone
        if name == "dinner" or t < td:
            st.lime.matrix_world = tr(grab @ V3((0.012, -0.046, 0.108))) @ rot(0.7, 4, "X")
        else:
            u = t - td
            s0 = grab @ V3((0.012, -0.046, 0.108))
            zf = FZ + 0.0215
            tf = math.sqrt(2 * (s0.z - zf) / 9.8)
            if u < tf:
                p = V3((s0.x, s0.y, s0.z - 4.9 * u * u))
            else:
                r_ = min(1.0, (u - tf) / 0.78)
                x = s0.x + (GX - s0.x) * r_
                p = V3((x, s0.y + 0.05 * r_, zf + 0.045 * abs(S(PI * min(1, (u - tf) / 0.24))) * (u - tf < 0.24)))
                if r_ >= 1:
                    v = u - tf - 0.78
                    p.z -= 4.9 * v * v
            st.lime.matrix_world = tr(p) @ rot(-9.0 * (p.x - s0.x) / 0.21 * 1.0, 4, "Y") @ rot(0.7, 4, "X") if p.z > 0 else M.FAR
        fill(st, 0, (-0.75, 0.05, FZ + 1.02), (0.05, 1.4, FZ + 0.5), 0.7, 25, (1.0, 0.72, 0.46)), fill(st, 1, (1.3, 0.5, FZ + 1.0), (0.05, 1.5, FZ + 0.6), 0.8, 6.0, TEAL)
    elif name == "peek":
        z = path(t, (a, 0.62), (a + 0.9, 0.13), (b, 0.13))
        pat = sum(0.06 * abs(S(PI * q)) if 0 < q < 1 else 0.0 for q in [(t - a - x) / 0.34 for x in (1.0, 1.42, 1.90, 2.4)])
        x = GX - 0.05 + 0.05 * S(2.6 * t)
        H = B.grip(V3((x, GY + 0.16, gz(GX, GY) + z + pat)), V3((0.10 + 0.3 * S(2.6 * t), -1, -0.25)), V3((0, -0.25, -1)))
        nk.arms[1].h.set((0.15, 0.18, 0.2, 0.25), 0.2)
        she(hands=(None, ([(0.36, 1.60, FZ + 0.44), (0.485, 1.60, FZ + 0.27), (GX, GY + 0.20, FZ + 0.02)] + [tuple(V3((GX, GY + 0.20, FZ)).lerp(H.translation, q) + V3((0.022 * S(7 * q), 0, 0))) for q in (0.25, 0.5, 0.75)], H)))
        st.shaft.data.energy = 230.0
        st.shaft.matrix_world = tr((GX + 0.02, GY - 0.52, FZ - 0.10)) @ V3((0.0, 0.62, -2.3)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        fill(st, 0, (GX - 0.9, 0.6, 1.4), (GX, GY, 0.1), 0.9, 12, WARM), fill(st, 1, (GX - 0.75, 0.6, FZ + 0.8), (GX - 0.1, GY, FZ), 0.6, 7, WARM)
        st.lime.matrix_world = tr((GX + 0.055, GY - 0.10, gz(GX, GY) + 0.021))
    elif name in ("ask1", "truth"):
        low = B.grip(V3((GX, GY, 1.2)), V3((0, -0.04, -1)), V3((-0.8, -0.5, 0)))
        arm = (over + [(GX, GY, 2.0), (GX, GY, 1.6)], low)
        if name == "ask1":
            k = ease(t, T("n1") - 0.1, T("n1") + 0.5)
            she(yaw=-0.03, tilt=0.16 * k, nod=0.03, smile=0.62, lids=1.0, hands=(None, arm))
        else:
            sad = ease(t, T("w1_e") - 0.9, T("n2") - 0.1)
            gr = t - T("got1") + 0.10
            fc = dict(yaw=-0.03, tilt=0.16 * (1 - sad), nod=0.03 + 0.05 * sad, smile=0.62 - 0.72 * sad + 0.9 * ease(t, T("got1") - 0.25, T("got1") + 0.3), lids=1.0)
            if gr <= 0:
                she(hands=(None, arm), **fc)
            else:                                               # both arms go round me, again and again
                hs = []
                for i, s in ((0, -1), (1, 1)):
                    pts = [(NX + s * 0.112, NY + 0.05, FZ + 0.50), (NX + s * 0.40, 1.25, FZ + 0.62), (c.x + s * 0.44, c.y + 0.55, c.z - 0.20)]
                    for j in range(26):
                        an = s * (PI / 2) - s * 0.52 * (j + 1)
                        rr = 0.40 - 0.004 * j
                        pts.append((c.x + S(an) * rr * 0.92, c.y + 0.02 + C(an) * rr, c.z - 0.21 + s * 0.045 + 0.0155 * j))
                    hs.append(M.grown(pts, 0.6 + 7.4 * (gr / 1.7) ** 1.25, (-s * 0.2, -0.4, -1)))
                    nk.arms[i].h.set((0.25, 0.3, 0.35, 0.4), 0.3)
                she(hands=tuple(hs), **fc)
        fill(st, 0, (-0.75, 0.10, FZ + 0.98), (0.05, 1.5, FZ + 0.65), 0.7, 24 - (19 * ease(t, T("got1") - 0.05, T("got1") + 0.5) if name == "truth" else 0), (1.0, 0.72, 0.46)), fill(st, 1, (1.3, 0.6, FZ + 1.0), (0.05, 1.5, FZ + 0.6), 0.8, 6.0, TEAL)
    elif name == "back":
        up = ease(t, a + 0.15, a + 1.15)
        pl = ease(t, a + 1.15, a + 1.75)
        aw = ease(t, a + 1.95, a + 2.6)
        H0, H1 = B.grip(V3((GX, GY, 1.75)), V3((0, -0.04, -1)), V3((-0.8, -0.5, 0))), B.grip(V3((GX, GY, FZ + 0.27)), V3((0, -0.06, -1)), V3((-0.8, -0.5, 0)))
        H2 = B.grip(V3((0.240, 1.027, FZ + 0.170)), V3((-0.35, -0.80, -0.48)), V3((0.10, 0.35, -0.95)))
        H3 = B.grip(V3((0.20, 1.36, FZ + 0.255)), V3((-0.70, -0.62, -0.20)), V3((-0.1, 0.05, -1)))
        H = M.blend(M.blend(H0, H1, up), H2, pl) if aw <= 0 else tr(V3((0.060, 0.0, 0.085)) * S(PI * aw ** 0.6)) @ M.blend(H2, H3, aw)    # over the rim of the bowl
        cu = 1 - ease(t, a + 1.72, a + 1.95)
        nk.arms[1].h.set((0.20 + 0.44 * cu, 0.24 + 0.44 * cu, 0.28 + 0.46 * cu, 0.32 + 0.50 * cu), 0.22 + 0.36 * cu)
        fc = dict(yaw=-0.03, tilt=0.16 * (1 - ease(t, a, a + 0.6)), nod=0.03, smile=0.62 + 0.15 * ease(t, T("n3"), T("n3") + 0.4), lids=blink)
        z = H.translation.z
        if pl <= 0 and z < FZ + 0.10:
            she(hands=(None, (over + [tuple(V3((GX, GY, FZ)).lerp(H.translation, 0.5))], H)), **fc)
        elif pl < 0.5:
            she(hands=(None, ([(0.36, 1.53, FZ + 0.46), tuple(H.translation + V3((-0.02, 0.05, 0.16)))], H)), **fc)
        else:
            she(hands=(None, H), **fc)
        hold = H @ tr((0.004, -0.044, 0.100))
        st.lime.matrix_world = hold if cu > 0.5 else tr((0.215, 0.965, FZ + 0.0775)) @ rot(1.4, 4, "X")
        fill(st, 0, (-0.75, 0.10, FZ + 0.98), (0.05, 1.5, FZ + 0.65), 0.7, 24 - (19 * ease(t, T("got1") - 0.05, T("got1") + 0.5) if name == "truth" else 0), (1.0, 0.72, 0.46)), fill(st, 1, (1.3, 0.6, FZ + 1.0), (0.05, 1.5, FZ + 0.6), 0.8, 6.0, TEAL)
    elif name == "eat":
        she(yaw=-0.03, nod=0.05, gaze=(0, -6), smile=0.70)
        st.lime.matrix_world = tr((0.215, 0.965, FZ + 0.0775)) @ rot(1.4, 4, "X")
        u = t - a
        dn, up = ease(u, 0.05, 0.75), ease(u, 1.05, 1.95)
        bw = cam.inverted() @ V3((-0.045 + 0.045, 0.685 - 0.115, FZ + 0.265))
        w = V3((0.22, -0.42, -0.30)).lerp(bw, dn).lerp(V3((0.075, -0.235, -0.300)), up)
        cl = ease(u, 0.75, 1.05)
        h = mine("r", tuple(w), tuple(V3((-0.32, 0.05, -0.95)).lerp(V3((-0.62, 0.62, -0.48)), up)), tuple(V3((-0.50, -0.80, 0.10)).lerp(V3((-0.42, -0.10, 0.90)), up)), ((0.42 + 0.24 * cl, 0.46 + 0.24 * cl, 0.52 + 0.22 * cl, 0.62 + 0.2 * cl), 0.30 + 0.25 * cl))
        fill(st, 0, (-0.85, 0.30, FZ + 1.02), (0.0, 1.3, FZ + 0.4), 0.7, 21, (1.0, 0.72, 0.46))
    elif name == "stairs":
        fill(st, 0, (0.5, 0.4, FZ + 1.3), (1.6, -1.6, 0.3), 0.6, 26, WARM)
    elif name in ("jar", "dry"):
        J, d = st.jar, st.jar.M.to_3x3() @ V3((0, -1, 0))
        if name == "jar":
            tp = T("plug")
            pu = ease(t, tp + 0.02, tp + 0.28)
            base = J.M @ tr((0, -0.338, 0.205)) @ rot(PI / 2, 4, "X")
            fl = ease(t, tp + 0.18, tp + 0.55)
            away = ease(t, tp + 0.55, tp + 1.25)
            wob = 0.05 * S(26 * t) * ease(t, tp - 0.45, tp - 0.2) * (1 - pu)
            K_ = tr(d * (0.13 * pu) + V3((-0.10 * away, -0.16 * away, 0.02 * pu + 0.10 * away))) @ base @ rot(wob, 4, "Z")
            J.set(0, fl, t, wet=0.75 * ease(t, tp + 0.4, tp + 2.2), hold=K_)
            fr = ease(t, a, tp - 0.50)
            kp = K_ @ V3((0, 0, 0.040))
            side = V3((d.y, -d.x, 0))
            w = kp + d * 0.085 + V3((0, 0, 0.050)) + (d * 0.25 + V3((0, 0, -0.10))) * (1 - fr)
            h = st.my["r"]
            h.set((0.62, 0.66, 0.72, 0.80), 0.50)
            h.place(B.grip(w, -d * 0.80 + V3((0, 0, -0.42)) + side * 0.12, V3((0, 0, -1)) + d * -0.30))
        else:
            q = path(t, (a, 0.52), (a + 0.9, 0.26), (T("d4_e"), 0.10), (b, 0.02))
            J.set(1, q, t, wet=0.95, hold=M.FAR)
        fill(st, 0, (1.0, -1.5, 1.6), (2.4, -1.15, 0.3), 0.6, 11, WARM), fill(st, 1, (3.4, -2.4, 0.9), (2.4, -1.1, 0.2), 0.8, 9, BACK)
    elif name == "listen":
        k = ease(t, a + 0.3, a + 1.5)
        she(yaw=-0.42 * k, tilt=0.20 * k, nod=0.02, gaze=(-10 * k, 0), smile=0.55, lids=1.0)
        st.lime.matrix_world = tr((0.215, 0.965, FZ + 0.0775)) @ rot(1.4, 4, "X")
        fill(st, 0, (-0.75, 0.10, FZ + 0.98), (0.05, 1.5, FZ + 0.6), 0.7, 24, (1.0, 0.72, 0.46)), fill(st, 1, (1.3, 0.6, FZ + 1.0), (0.05, 1.5, FZ + 0.6), 0.8, 6.0, TEAL)
    elif name == "edge":
        st.jar.set(1, 0.02, t, wet=0.95, hold=M.FAR)
        hs = []
        for i, s in ((0, -1), (1, 1)):
            u = ease(t, a - 0.10 + 0.22 * i, a + 0.75 + 0.22 * i)
            x = 0.52 + s * 0.17
            y = 0.62 - 0.56 * u
            Hn = B.grip(V3((x, y + 0.02, FZ + 0.050)), V3((0.06 * s, -1, -0.10 - 0.25 * u)), V3((0, -0.15 - 0.2 * u, -1)))
            nk.arms[i].h.set((0.10 + 0.62 * u, 0.12 + 0.62 * u, 0.14 + 0.64 * u, 0.18 + 0.66 * u), 0.10)
            hs.append(([(NX + s * 0.25, 1.40, FZ + 0.40), (x - 0.03, 1.05, FZ + 0.10), (x, y + 0.30, FZ + 0.055)], Hn))
        she(hands=tuple(hs))
        fill(st, 0, (0.9, -1.3, FZ + 0.9), (0.5, 0.1, FZ), 0.6, 9, WARM), fill(st, 1, (1.8, -2.2, 1.2), (0.5, 0.0, FZ), 1.0, 10, BACK)
    elif name == "ask2":
        st.jar.set(1, 0.0, t, wet=0.95, hold=M.FAR)
        fill(st, 0, (-0.9, -0.5, 2.3), (-1.4, -2.3, 0.8), 0.7, 14, WARM), fill(st, 1, (1.2, -1.0, 2.6), (1.4, -4.2, 0.0), 0.9, 26, BACK)
    elif name == "boat":
        g2 = T("got2")
        tg = g2 + 0.30
        y = path(t, (a - 0.6, -4.6), (tg, -9.2)) + 0.10 * ease(t, tg, tg + 0.10) + 2.4 * ease(t, tg + 0.75, tg + 1.9)
        MB = tr((0.75, y, WZ + 0.012 * S(1.9 * t) + 0.05 * ease(t, tg, tg + 0.12) * 0 - 0.03 * ease(t, tg, tg + 0.15))) @ rot(-0.10, 4, "Z") @ rot(0.035 * S(14 * (t - tg)) * math.exp(-3 * max(0, t - tg)) * (t > tg), 4, "Y") @ rot(0.05 * ease(t, tg, tg + 0.2), 4, "X")
        st.boat.set(MB)
        hs = []
        st_ = V3(MB @ V3((0, 2.36, 0.47)))
        for i, s in ((1, 1), (0, -1)):
            tr_ = tg + (0.0 if i == 1 else 0.42)
            edge = MB @ V3((0.085 * s, 2.20, 0.485))
            pts = [(NX + s * 0.25, 1.45, FZ + 0.45), (0.30 + s * 0.16, 0.55, FZ + 0.10), (0.34 + s * 0.17, -0.10, FZ + 0.02), (0.36 + s * 0.17, -0.42, 1.55), (0.40 + s * 0.18, -1.30, 0.55), (0.46 + s * 0.2, -2.7, 0.02), (0.55 + s * 0.24, -4.2, WZ + 0.05), (0.72 + s * 0.30, -5.4 if y < -7.9 else y + 2.9, WZ + 0.05), (edge.x + s * 0.10, edge.y + 0.55, WZ + 0.12), (edge.x + 0.02 * s, edge.y + 0.16, edge.z + 0.10)]
            pts = [pts[0]] + [p for p in pts[1:-2] if p[1] > edge.y + 0.9] + pts[-2:]
            grab = B.grip(edge + V3((0.0, 0.085, 0.052)), V3((0, -0.90, -0.42)), V3((0, 0.30, -1)))
            full = M.length(pts)
            k = ease(t, a + 0.7, tr_)
            if k < 1:
                P_, H = M.grown(pts, 0.8 + (full - 0.85) * k ** 1.15, (0, 0, -1))
                H = M.blend(H, grab, ease(k, 0.93, 1.0))
            else:
                P_, H = [tuple(p) for p in M.D.bez([V3(p) for p in pts], 40)[2:-1]], grab
            cu = ease(t, tr_ - 0.05, tr_ + 0.14)
            nk.arms[i].h.set((0.10 + 0.75 * cu, 0.12 + 0.75 * cu, 0.15 + 0.75 * cu, 0.2 + 0.74 * cu), 0.15)
            hs.append((i, (P_, H)))
        hs = dict(hs)
        she(hands=(hs[0], hs[1]), smile=0.5)
        p = MB @ V3((0, 2.0, 0.5))
        fill(st, 0, tuple(p + V3((-0.9, -1.0, 1.3))), tuple(p), 0.8, 5, BACK), fill(st, 1, tuple(p + V3((0.7, 1.0, 0.8))), tuple(p), 0.7, 13, WARM), fill(st, 2, (-0.4, -0.4, FZ + 1.5), (NX, NY, FZ + 0.6), 0.5, 22, WARM)
    elif name in ("bush", "dawn"):
        hp = L(0.016, -0.012, -0.43)
        st.hero.matrix_world = Matrix.LocRotScale(L(-0.115, 0.098, -0.455), None, None) @ (B.grip(V3((0, 0, 0)), Dv(0.72, -0.66, 0.10), Dv(0, -0.2, -1)) @ rot(PI / 2, 4, "X") @ rot(0.10 * S(1.1 * t), 4, "Z"))
        if name == "bush":
            ts = T("stopleaf")
            k = ease(t, a - 0.2, ts)
            rec = ease(t, ts + 0.42, ts + 0.75)
            aw = ease(t, T("n5_e") - 0.7, T("n5_e") + 0.75)
            w = V3((0.42, 0.70, -2.3)).lerp(V3((0.078, 0.058, -0.625)), k)
            w = w.lerp(V3((0.098, 0.100, -0.74)), rec).lerp(V3((0.50, 0.80, -2.4)), aw)
            w += V3((0.010 * S(2.3 * t), 0.008 * S(3.1 * t), 0))
            H = B.grip(L(*w), Dv(-0.18 + 0.1 * S(1.9 * t) * (1 - k), -0.24, 1), Dv(-0.25, -1, -0.24))
            fl = 0.10 * S(8.0 * t) * (1 - rec)
            nk.arms[1].h.set((0.12 + fl + 0.62 * rec, 0.14 - fl + 0.64 * rec, 0.16 + 0.5 * fl + 0.68 * rec, 0.22 - fl + 0.70 * rec), 0.10 + 0.35 * rec)
            back = H.translation - H.to_3x3() @ V3((0, 0, 1)) * 0.35
            she(hands=(None, ([(0.36, 1.35, FZ + 0.44), (0.22, 0.6, FZ + 0.18), (0.05, -0.02, FZ + 0.06), (-0.15, -0.55, FZ - 0.25), tuple(V3((-0.15, -0.55, FZ - 0.25)).lerp(back, 0.55) + V3((0, 0, 0.10))), tuple(back)], H)), smile=0.6)
            fill(st, 0, tuple(L(-0.5, 0.45, -0.25)), tuple(hp), 0.35, 1.5, (0.72, 0.90, 1.0)), fill(st, 1, (-0.5, -0.4, FZ + 1.0), tuple(hp), 0.4, 14, WARM)
    elif name == "temple":
        pass
    elif name in ("drop2", "handed"):
        gx, gy, zf = 0.17, TY - 0.05, TZ + 0.0215
        if name == "drop2":
            td = T("drop2")
            F_, N_ = V3((0.42, -0.62, -0.66)).normalized(), V3((-0.37, 0.55, -0.75))
            w0 = V3((-0.215, TY + 0.235, TZ + 0.300))
            G0 = B.grip(w0, F_, N_)
            s0 = G0 @ V3((0.012, -0.046, 0.108))
            u = t - td
            h = st.my["r"]
            op = ease(t, td - 0.08, td + 0.10)
            h.set((0.60 - 0.35 * op, 0.64 - 0.36 * op, 0.70 - 0.36 * op, 0.78 - 0.4 * op), 0.52 - 0.30 * op)
            lift = ease(t, td + 0.14, td + 0.85)
            h.place(B.grip(w0 - F_ * 0.46 * lift + V3((-0.12, 0.10, 0.06)) * lift, F_, N_))
            tf = math.sqrt(2 * (s0.z - zf) / 9.8)
            if u < 0:
                p = s0
            elif u < tf:
                p = V3((s0.x, s0.y, s0.z - 4.9 * u * u))
            else:
                r_ = min(1.0, (u - tf) / 0.95)
                p = V3((s0.x + (gx - s0.x) * r_, s0.y + (gy - s0.y) * r_, zf + 0.022 * abs(S(PI * min(1, (u - tf) / 0.17))) * (u - tf < 0.17)))
                if r_ >= 1:
                    p.z -= 4.9 * (u - tf - 0.95) ** 2
            st.lime.matrix_world = tr(p) @ rot(-(p.x - s0.x) / 0.0215, 4, "Y") @ rot(0.7, 4, "X") if p.z > 0.02 else M.FAR
            fill(st, 0, (1.0, TY + 0.75, TZ + 1.15), (0.0, TY, TZ), 0.6, 13, WARM), fill(st, 1, (0.4, TY - 1.2, TZ + 1.0), (0.1, TY, TZ), 0.8, 7, BACK)
        else:
            k = ease(t, a + 0.10, a + 1.25)
            of = ease(t, a + 1.45, a + 1.95)
            H = B.grip(V3((gx, gy, TZ - 0.34 + 0.40 * k)), V3((-0.02, 0.10 + 0.30 * of, 1)), V3((-0.22, 1, -0.05 - 0.2 * of)))
            nk.arms[1].h.set((0.62 - 0.30 * of, 0.66 - 0.26 * of, 0.72 - 0.20 * of, 0.80 - 0.18 * of), 0.56 - 0.24 * of)
            she(hands=(None, ([(0.36, 1.35, FZ + 0.44), (0.3, -0.5, 1.0), (0.2, -8.0, 0.1), (0.17, -17.0, 0.2), (gx, gy + 0.6, 0.12), (gx, gy + 0.05, 0.5)], H)))
            st.lime.matrix_world = H @ tr((0.006, -0.048 - 0.004 * of, 0.104)) @ rot(0.5, 4, "X")
            fill(st, 0, (-0.7, TY + 0.4, TZ + 0.85), (gx, gy, TZ + 0.15), 0.5, 11, WARM), fill(st, 1, (0.8, TY - 0.9, TZ + 0.8), (gx, gy, TZ + 0.15), 0.6, 8, BACK)
    elif name == "last":
        gx, gy = 0.17, TY - 0.05
        H = B.grip(V3((gx, gy, TZ + 0.05)), V3((-0.02, 0.35, 1)), V3((-0.22, 1, -0.25)))
        nk.arms[1].h.set((0.32, 0.40, 0.52, 0.62), 0.32)
        st.lime.matrix_world = H @ tr((0.006, -0.052, 0.104)) @ rot(0.5, 4, "X")
        G_ = lambda x, y, z: (x, y, max(gz(x, y), WZ) + z)    # noqa: E731
        pts = [(0.36, 1.40, FZ + 0.42), (0.40, 0.55, FZ + 0.09), (0.42, -0.06, FZ + 0.05), (0.42, -0.40, 1.60), (0.40, -1.10, 0.75), G_(0.34, -2.1, 0.10), G_(0.20, -3.4, 0.05), G_(0.42, -6.0, 0.045), G_(0.10, -9.0, 0.045), G_(0.30, -12.0, 0.045), G_(0.12, -13.9, 0.05), G_(0.22, -15.4, 0.05), G_(0.10, -17.0, 0.05), G_(0.30, -18.6, 0.05), G_(0.24, -19.6, 0.06), (0.19, -20.0, 0.32), (gx, gy, 0.95)]
        she(hands=(None, (pts, H)), yaw=0.02, smile=0.55 + 0.25 * ease(t, T("f4_e"), T("f4_e") + 0.8), lids=1.0, nod=0.02)
        fill(st, 0, (-1.0, -21.6, 0.9), (0.2, -20.0, 0.6), 0.7, 5.5, WARM), fill(st, 1, (1.6, -17.2, 2.2), (0.2, -18.0, 0.1), 1.0, 12, BACK), fill(st, 2, (-0.3, -0.5, FZ + 1.4), (NX, NY, FZ + 0.6), 0.5, 26, WARM), fill(st, 3, (2.0, -9.0, 3.0), (0.3, -8.5, WZ), 2.0, 40, BACK)

    # who is in the house when nobody looks at her
    if name in ("bushtop", "canal", "shut", "ferry", "temple", "stairs"):
        pass
    st.canal.set(t, c, mist, mk, rip, stars)
    bpy.context.view_layer.update()
    st.cam_o.data.dof.focus_distance = focus(st, f)


FOCUS = dict(canal=(-20.0, -7.9, 0.2), shut=(-11.0, 0.4, 2.0), porch=(NX, 1.5, FZ + 0.5), bushtop=(-1.0, -2.3, 0.7), dinner=(0.05, 1.35, FZ + 0.45), peek=(GX, GY, 0.35), listen=(NX, 1.5, FZ + 0.6), eat=(0.0, 0.8, FZ + 0.15), stairs=(1.6, -2.6, 0.2), jar=(2.40, -1.17, 0.22), dry=(2.40, -1.17, 0.12),
             edge=(0.52, 0.05, FZ), ask2=(0.2, -3.6, 0.2), temple=(0, -16.0, 2.0), drop2=(0.0, TY, TZ + 0.05), handed=(0.17, TY - 0.05, TZ + 0.12))


def focus(st, f):
    from mathutils import Vector as V3
    T, t = st.T, f["t"]
    name, a, b = shot(T, t)
    if name in ("smiling", "ask1", "truth", "back", "drop"):
        P = st.nak.eye
        if name == "drop" and t < T("dropped") + 1.0:
            P = V3((0.36, 1.32, FZ + 0.12))
    elif name == "hook":
        P = st.nak.arms[1].h.root.matrix_world.translation if t > 0.05 else V3((GX, GY, 0.9))
    elif name == "ferry":
        P = f["cam"] @ V3((0, 0, -1.75))
    elif name == "sleeve":
        P = f["cam"] @ V3((0, 0, -(0.46 + 1.2 * ease(t, T("pick") + 0.7, T("pick") + 1.2))))
    elif name == "boat":
        P = f["cam"] @ V3((0, 0, -(3.0 + 6.0 * (1 - ease(t, T("got2") - 0.5, T("got2") + 0.1)))))
    elif name in ("bush", "dawn"):
        P = f["cam"] @ V3((0, 0, -0.52))
    elif name == "last":
        P = f["cam"] @ V3((0, 0, -path(t, (a, 4.0), (T("f4_e") + 0.2, 6.0), (T("f4_e") + 1.5, 25.0))))
    else:
        P = V3(FOCUS[name])
    if P.y < -300:
        P = f["cam"] @ V3((0, 0, -1.6))
    return max(0.12, -(f["cam"].inverted() @ V3(P)).z)


def movers(st):
    import khlong as M
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    k = st.nak
    d = dict(nak=[o for o in mesh(k.root)], arml=k.arms[1].objs(), armr=k.arms[0].objs(), lime=mesh(st.lime), myl=mesh(st.my["l"].root), myr=mesh(st.my["r"].root), boat=mesh(st.boat.root), man=mesh(st.ferry.g.root) + [o for h in st.ferry.g.hands for o in mesh(h.root)], oar=mesh(st.ferry.oar))
    return d, ("water", "gr_", "reed", "gm", "gl", "hs_f", "th_f", "c_", "k_", "dust", "dn_s")


P0 = (-0.10, 0.02, FZ + 0.92)
CAMERA = [
    ("0", *look((0.12, 2.66, 0.17), (0.48, 1.42, 1.10), 19, "cut")), ("1.45", *look((0.13, 2.64, 0.17), (0.46, 1.46, 0.52), 19)), ("b1-0.20", *look((0.15, 2.60, 0.17), (0.45, 1.52, 0.40), 20.5)),
    ("b1-0.20", *look((-28.1, -8.6, 0.45), (-20.0, -7.7, 0.62), 24, "cut")), ("home-0.10", *look((-22.6, -8.6, 0.45), (-14.5, -7.2, 0.66), 24)),
    ("home-0.10", *look((-18.8, -8.6, 0.55), (-13.6, 0.4, 1.45), 27, "cut")), ("o1-0.20", *look((-13.6, -8.6, 0.55), (-10.2, 0.4, 1.55), 27)),
    ("o1-0.20", *look((-8.85, -8.70, 0.42), (-10.66, -8.55, 0.92), 27, "cut")), ("b2-0.15", *look((-6.95, -8.70, 0.42), (-8.80, -8.55, 0.92), 27)),
    ("b2-0.15", *look((0.95, -8.6, 0.42), (0.10, 0.6, -0.16), 31, "cut")), ("smile-0.12", *look((0.75, -7.8, 0.42), (0.05, 0.6, -0.14), 35)),
    ("smile-0.12", *look((-0.14, 0.62, FZ + 0.86), (NX + 0.01, 1.55, FZ + 0.80), 40, "cut")), ("b3-0.15", *look((-0.12, 0.70, FZ + 0.86), (NX + 0.01, 1.55, FZ + 0.80), 42)),
    ("b3-0.15", *look(P0, (0.05, 1.50, FZ + 0.62), 27, "cut")), ("stick-0.10", *look((-0.09, 0.04, FZ + 0.92), (0.05, 1.50, FZ + 0.64), 28)),
    ("stick-0.10", *look((-0.10, -0.95, 1.62), (-1.28, -2.45, 0.62), 25, "cut")), ("b4-0.15", *look((-0.30, -1.15, 1.42), (-1.36, -2.35, 0.66), 27)),
    ("b4-0.15", *look(P0, (0.05, 1.32, FZ + 0.40), 24, "cut")), ("b5-0.15", *look((-0.08, 0.10, FZ + 0.88), (0.06, 1.36, FZ + 0.42), 25)),
    ("b5-0.15", *look((-0.02, 0.10, FZ + 0.82), (0.22, 1.40, FZ + 0.36), 26, "cut")), ("b6-0.15", *look((-0.02, 0.14, FZ + 0.80), (0.20, 1.40, FZ + 0.40), 27)),
    ("b6-0.15", *look((GX, 0.86, FZ + 0.66), (GX, 1.40, FZ - 0.60), 26, "cut")), ("n1-0.15", *look((GX, 0.96, FZ + 0.50), (GX, 1.42, FZ - 0.80), 27)),
    ("n1-0.15", *look((-0.08, 0.12, FZ + 0.88), (0.09, 1.50, FZ + 0.67), 32, "cut")), ("c1_e", *look((-0.07, 0.16, FZ + 0.88), (0.09, 1.50, FZ + 0.67), 33)),
    ("w1-0.10", *look((-0.07, 0.16, FZ + 0.88), (0.09, 1.50, FZ + 0.67), 33, "cut")), ("rw1", *look((-0.05, 0.22, FZ + 0.86), (0.08, 1.50, FZ + 0.70), 34)),
    ("rw1", *look((-0.07, 0.16, FZ + 0.88), (0.09, 1.50, FZ + 0.67), 33, "cut")), ("d1-0.10", *look((-0.07, 0.16, FZ + 0.88), (0.09, 1.50, FZ + 0.67), 33)),
    ("d1-0.10", *look((-0.06, 0.06, FZ + 0.90), (0.14, 1.46, FZ + 0.48), 26, "cut")), ("d2-0.15", *look((-0.06, 0.08, FZ + 0.90), (0.12, 1.46, FZ + 0.48), 27)),
    ("d2-0.15", *look((-0.06, 0.12, FZ + 0.82), (0.02, 1.08, FZ + 0.24), 25, "cut")), ("wash-0.10", *look((-0.06, 0.12, FZ + 0.82), (0.03, 1.12, FZ + 0.30), 25)),
    ("wash-0.10", *look((1.45, 0.10, FZ + 1.42), (1.42, -2.2, 0.75), 23, "cut")), ("d3-0.15", *look((1.45, -1.25, 1.95), (1.42, -3.2, 0.10), 23)),
    ("d3-0.15", *look((1.62, -2.30, 0.92), (2.40, -1.12, 0.30), 28, "cut")), ("run-0.10", *look((1.66, -2.22, 0.88), (2.40, -1.12, 0.27), 29)),
    ("run-0.10", *look((-0.10, 0.02, FZ + 0.92), (0.05, 1.45, FZ + 0.54), 28, "cut")), ("d4-0.15", *look((-0.08, 0.12, FZ + 0.88), (0.05, 1.46, FZ + 0.58), 31)),
    ("d4-0.15", *look((1.85, -2.05, 0.42), (2.38, -1.20, 0.16), 34, "cut")), ("n4-0.15", *look((1.87, -2.02, 0.41), (2.38, -1.20, 0.15), 35)),
    ("n4-0.15", *look((1.30, -2.10, 1.62), (0.50, 0.05, FZ + 0.02), 32, "cut")), ("n4_e+0.25", *look((1.27, -2.00, 1.64), (0.50, 0.05, FZ + 0.02), 33)),
    ("n4_e+0.25", *look((0.10, -0.12, 1.86), (0.02, -3.5, 0.34), 19, "cut")), ("c2_e", *look((0.10, -0.18, 1.84), (0.02, -3.5, 0.34), 19)),
    ("w2-0.10", *look((0.68, -4.35, 0.72), (0.45, 0.2, 1.15), 25, "cut")), ("got2+0.30", *look((0.70, -8.95, 0.72), (0.50, 0.2, 0.50), 25)), ("got2+1.05", *look((0.71, -8.75, 0.74), (0.50, 0.2, 0.52), 25)), ("rw2", *look((0.68, -6.75, 0.80), (0.42, 0.2, 1.20), 25)),
    ("rw2", *look((0.10, -0.18, 1.84), (0.02, -3.5, 0.34), 19, "cut")), ("e1-0.10", *look((0.10, -0.18, 1.84), (0.02, -3.5, 0.34), 19)),
    ("e1-0.10", *look(EYE, EYE2, 27, "cut")), ("e2-0.15", *look((EYE[0] - 0.01, EYE[1] - 0.03, EYE[2]), EYE2, 28)),
    ("e2-0.15", *look((EYE[0] - 0.01, EYE[1] - 0.03, EYE[2]), EYE2, 26, "cut")), ("f1-0.15", *look((EYE[0] - 0.01, EYE[1] - 0.05, EYE[2] - 0.01), EYE2, 25)),
    ("f1-0.15", *look((0.35, -7.2, 0.95), (0.05, -16.5, 2.05), 27, "cut")), ("f2-0.15", *look((0.25, -9.6, 1.05), (0.05, -16.5, 2.15), 28)),
    ("f2-0.15", *look((-0.26, TY + 0.74, TZ + 0.98), (0.03, TY - 0.10, TZ + 0.0), 24, "cut")), ("f3-0.20", *look((-0.22, TY + 0.70, TZ + 0.92), (0.07, TY - 0.10, TZ + 0.0), 25)),
    ("f3-0.20", *look((-0.05, TY + 0.66, TZ + 0.50), (0.17, TY - 0.05, TZ + 0.09), 28, "cut")), ("f4-0.15", *look((-0.02, TY + 0.58, TZ + 0.46), (0.17, TY - 0.05, TZ + 0.12), 30)),
    ("f4-0.15", *look((-0.62, -23.7, 0.52), (0.12, -10.0, 1.25), 32, "cut")), ("f4_e+0.15", *look((-0.60, -23.5, 0.52), (0.10, -5.0, 1.60), 36)), ("end", *look((-0.40, -22.6, 0.55), (0.10, 1.0, 2.75), 120)),
]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)

EP = dict(
    slug="lime", look="khlong", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA, cap_y=[("b2-0.15", "smile-0.12", 1010), ("b5-0.10", "b6-0.15", 330)],
    spoken={},
    black=[("got1+1.60", "rw1"), ("got2+1.75", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.90", "rw2")],
    choices=[dict(id="c1", title="WHAT DO YOU SAY?", a="I SAW YOUR ARM", b="NOTHING. I'M HUNGRY", wrong="a", rewind="rw1", again="d1-0.15"),
             dict(id="c2", title="WHERE DO YOU HIDE?", a="IN THE BOAT", b="IN THE BUSH", wrong="a", rewind="rw2", again="e1-0.15")],
    pairs=[("lime", "arml"), ("lime", "myr"), ("nak", "arml"), ("nak", "armr"), ("arml", "armr"), ("man", "oar"), ("man", "boat"), ("oar", "boat"), ("boat", "arml"), ("boat", "armr"), ("myl", "myr")],
    mix=[
        # the arm under the house
        ("canal_night", "0", "b1-0.20", 0.20, LOOP), ("arm_slide", "0.05", "1.70", 0.46, dict(loop=False, fade=0.3, fadein=0.03)), *[("dust_pat", f"{x:.2f}", f"{x + 0.55:.2f}", g, ONE) for x, g in ((1.72, 0.40), (2.22, 0.46), (2.64, 0.50), (3.12, 0.50))],
        ("hand_pats2", "a2+0.66", "a2+1.06", 0.26, dict(loop=False, fade=0.1, fadein=0.01)), ("arm_slide", "a2_e+0.20", "b1-0.20", 0.36, dict(loop=False, fade=0.1, fadein=0.05, start=0.6)),
        # coming home
        ("canal_dusk", "b1-0.20", "smile-0.12", 0.26, LOOP), ("oar_row", "b1-0.20", "b2-0.15", 0.30, LOOP), ("shutter_shut", "home+0.74", "home+2.00", 0.62, ONE), ("shutter_shut", "home+2.19", "home+3.45", 0.62, ONE), ("shutter_shut", "home+3.64", "home+4.90", 0.24, dict(ONE, lp=1500)),
        ("canal_dusk", "smile-0.12", "b4-0.15", 0.15, dict(fade=0.05, fadein=0.03, lp=1800, start=4.0)), ("leaf_peel", "pick+0.06", "pick+0.62", 0.50, ONE), ("mask_cloth", "b3-0.05", "b3+0.90", 0.26, ONE),
        # dinner
        ("canal_night", "b4-0.15", "c1_e", 0.13, dict(fade=0.05, fadein=0.05, lp=3000)), ("bangles", "b4+0.10", "b4+1.2", 0.20, dict(loop=False, fade=0.3, fadein=0.02)), ("lime_fall", "dropped+0.24", "dropped+2.40", 0.66, ONE),
        ("arm_slide", "dropped+1.12", "b6-0.15", 0.46, dict(loop=False, fade=0.1, fadein=0.05)), ("arm_slide", "b6-0.15", "b6+1.10", 0.40, dict(loop=False, fade=0.3, fadein=0.02, start=1.2, lp=2400)), *[("dust_pat", f"b6+{x:.2f}", f"b6+{x + 0.5:.2f}", 0.46, dict(ONE, lp=1500)) for x in (1.19, 1.61, 2.09, 2.59)],
        # the truth
        ("canal_night", "w1-0.10", "rw1", 0.12, dict(fade=0.05, fadein=0.05, lp=2400, start=3.0)), ("arm_slide", "got1-0.10", "got1+1.70", 0.78, dict(loop=False, fade=0.05, fadein=0.01, rate=1.35)), ("sari_move", "got1+0.02", "got1+1.70", 0.50, dict(loop=False, fade=0.05, fadein=0.01)), ("satin_slip", "got1+0.55", "got1+1.74", 0.60, dict(loop=False, fade=0.05, fadein=0.01)),
        ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE), ("canal_night", "rw1+1.6", "wash-0.10", 0.13, dict(fade=0.05, fadein=0.2, lp=3000, start=5.0)), ("arm_slide", "d1-0.05", "d1+1.30", 0.36, dict(loop=False, fade=0.3, fadein=0.03, start=0.8)), ("egg_tap", "d1+1.62", "d1+2.30", 0.32, ONE), ("bangles", "d1+1.95", "d1+2.9", 0.22, dict(loop=False, fade=0.3, fadein=0.02)),
        # the jar
        ("canal_night", "wash-0.10", "run-0.10", 0.22, dict(fade=0.05, fadein=0.05, start=7.0)), ("porch_steps", "wash+0.05", "d3+0.10", 0.40, dict(loop=False, fade=0.3, fadein=0.02)), ("plug_pop", "plug-0.16", "plug+0.52", 0.62, ONE), ("jar_run", "plug+0.20", "run-0.10", 0.44, dict(fade=0.05, fadein=0.12)),
        ("jar_run", "run-0.10", "d4-0.15", 0.30, dict(fade=0.05, fadein=0.03, lp=1100)), ("canal_night", "run-0.10", "d4-0.15", 0.13, dict(fade=0.05, fadein=0.05, lp=3000, start=2.0)), ("jar_dry", "d4-0.15", "n4+0.60", 0.52, dict(loop=False, fade=0.4, fadein=0.02)), ("canal_night", "d4-0.15", "w2-0.10", 0.20, dict(fade=0.05, fadein=0.05, start=9.0)),
        ("arm_slide", "n4-0.12", "n4_e+0.25", 0.44, dict(loop=False, fade=0.1, fadein=0.02, start=0.4)), ("slow_drips", "n4_e+0.25", "c2_e", 0.16, LOOP),
        # the boat
        ("canal_night", "w2-0.10", "rw2", 0.18, dict(fade=0.05, fadein=0.05, start=4.0)), ("oar_row", "w2-0.10", "got2+0.30", 0.44, dict(fade=0.05, fadein=0.03, rate=1.2)), ("water_glide", "got2-3.10", "got2+0.45", 0.46, dict(loop=False, fade=0.1, fadein=0.3)), ("boat_grab", "got2+0.28", "got2+2.20", 0.80, dict(loop=False, fade=0.1, fadein=0.002)),
        ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE),
        # the bush
        ("canal_night", "rw2+1.6", "e2-0.15", 0.19, dict(fade=0.05, fadein=0.2, start=6.0)), ("walk_leaves", "e1-0.10", "e1+1.10", 0.34, dict(loop=False, fade=0.4, fadein=0.02)), ("arm_slide", "e1+0.60", "stopleaf+0.10", 0.30, dict(loop=False, fade=0.3, fadein=0.3, lp=2600)), ("bangles", "stopleaf+0.42", "stopleaf+1.40", 0.36, dict(loop=False, fade=0.3, fadein=0.01)),
        ("arm_slide", "n5_e-0.60", "e2-0.15", 0.26, dict(loop=False, fade=0.2, fadein=0.2, lp=2200, start=1.0)), ("dawn", "e2-0.15", "f1-0.15", 0.36, dict(loop=False, fade=0.05, fadein=0.05)),
        # the temple
        ("canal_night", "f1-0.15", "end", 0.19, dict(fade=0.05, fadein=0.05)), ("eave_bells", "f1-0.15", "f2-0.15", 0.32, LOOP), ("eave_bells", "f2-0.15", "f4-0.15", 0.15, dict(fade=0.05, fadein=0.03, lp=2600, start=3.0)), ("lime_fall2", "drop2+0.14", "drop2+2.30", 0.62, ONE),
        ("arm_slide", "f3-0.15", "f3+1.20", 0.40, dict(loop=False, fade=0.3, fadein=0.03, start=0.5)), ("bangles", "f3+1.25", "f3+2.2", 0.26, dict(loop=False, fade=0.3, fadein=0.02)), ("eave_bells", "f4-0.15", "end", 0.24, dict(fade=0.05, fadein=0.03, start=5.0)), ("arm_slide", "f4_e+0.30", "f4_e+2.2", 0.22, dict(loop=False, fade=0.6, fadein=0.4, lp=1600)),
    ],
    sound=dict(drone=[("0", 0.42), ("a2", 0.55), ("b1", 0.12), ("home", 0.22), ("o1", 0.30), ("b2", 0.24), ("smile", 0.32), ("b3", 0.20), ("b4", 0.24), ("dropped", 0.30), ("b6", 0.62), ("n1", 0.60), ("c1", 0.60), ("w1", 0.40), ("n2", 0.62), ("got1", 0.85), ("rw1", 0.30), ("d1", 0.40), ("n3", 0.45), ("d2", 0.36),
                      ("d3", 0.28), ("run", 0.36), ("d4", 0.42), ("n4", 0.62), ("c2", 0.60), ("w2", 0.34), ("got2", 0.80), ("rw2", 0.30), ("e1", 0.52), ("stopleaf", 0.66), ("n5", 0.50), ("e2", 0.12), ("f1", 0.20), ("f2", 0.24), ("f3", 0.50), ("f4", 0.56), ("end", 0.40)],
               booms=[("2.22", 0.30), ("b6+0.05", 0.42), ("got1+0.05", 0.55), ("n4", 0.40), ("got2+0.30", 0.50), ("stopleaf", 0.36), ("f3+0.10", 0.34), ("f4+0.05", 0.34)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[]),
    say=[
        dict(id="a1", text="My wife dropped a lime through the floor.", pre=0.45, post=0.55),
        dict(id="a2", text="She didn't get up to fetch it.", post=1.10),
        dict(id="b1", text="I'd been away at war for a year. When I came home, nobody on the canal would look at me.", post=0.55, marks={"home": "When"}),
        dict(id="o1", text="Your wife is dead, soldier. ... Since the spring.", voice="ferry", post=0.60),
        dict(id="b2", text="But there she was. On our porch. Smiling.", post=0.80, marks={"smile": "Smiling"}),
        dict(id="b3", text="She wouldn't hug me. Not until I'd picked the leaves off my sleeve. Sticky leaves, from the bush by our steps.", post=0.45, marks={"pick": "picked", "stick": "Sticky"}),
        dict(id="b4", text="She'd kept my dinner warm.", post=0.40),
        dict(id="b5", text="Then she dropped the lime.", post=2.60, marks={"dropped": "dropped"}),
        dict(id="b6", text="And I looked down through the gap.", post=1.20),
        dict(id="n1", text="What are you looking at?", voice="nak", post=0.60),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="So I told her the truth.", pre=0.1, post=0.60),
        dict(id="n2", text="Oh. ... Then you know.", voice="nak", post=0.10),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="d1", text="Nothing, I said. I'm just hungry.", pre=1.7, post=0.45),
        dict(id="n3", text="Good. ... Eat.", voice="nak", post=0.50),
        dict(id="d2", text="So I ate. I smiled. And I said I'd go down and wash.", post=0.45, marks={"wash": "And"}),
        dict(id="d3", text="I pulled the plug from the water jar. As long as she heard it run, she'd think it was me.", post=0.60, marks={"plug": "plug", "run": "As"}),
        dict(id="d4", text="Then it ran dry.", post=1.10),
        dict(id="n4", text="Husband?", voice="nak", gain=0.55, post=1.20),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="I took the boat. It's a wide canal.", pre=0.1, post=0.70),
        dict(id="got2", hold=2.3),
        dict(id="rw2", hold=1.7),
        dict(id="e1", text="The leaves. She wouldn't touch me with the leaves on.", pre=1.7, post=0.90, marks={"stopleaf": "leaves@2"}),
        dict(id="n5", text="Your rice is getting cold.", voice="nak", gain=0.70, post=1.10),
        dict(id="e2", text="I sat in that bush until the sun came up.", post=0.60),
        dict(id="f1", text="I live at the temple now. Across the water. She can't come in.", post=0.70),
        dict(id="f2", text="But tonight, I dropped a lime. Right through the floor.", post=0.85, marks={"drop2": "dropped"}),
        dict(id="f3", text="And somebody handed it back.", post=1.10),
        dict(id="f4", text="She still hasn't gotten up.", post=2.60),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

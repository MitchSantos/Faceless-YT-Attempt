"""Nightmare Minutes EP72, told: On the Last Day of School, Nobody Runs for the Door (after the Black School of Icelandic folklore, where the last one out had to stay). No gore.
Clue for the eyes: in the very first picture six children throw seven shadows. The seventh has braids. There is a seventh hook with her name on it."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

XS = (-1.32, -0.88, -0.44, 0.0, 0.44, 0.88, 1.32)               # where we stand in the line; the last place is hers
YL, YG = 0.62, -0.17                                            # how far inside the door; how high the playground is


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            k = ease(t, a, b)
            return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return keys[-1][1]


SHOTS = (("0", "lastone-0.25", "hook"), ("lastone-0.25", "b1-0.35", "hooks"), ("b1-0.35", "six-0.20", "hold"), ("six-0.20", "three-0.25", "faces"), ("three-0.25", "onestep-0.30", "clock"), ("onestep-0.30", "b2-0.35", "step"),
         ("b2-0.35", "sothe-0.25", "sun"), ("sothe-0.25", "b3-0.40", "shad"), ("b3-0.40", "c1-0.45", "keeps"), ("c1-0.45", "grow-0.35", "june"), ("grow-0.35", "d1-0.40", "grow"), ("d1-0.40", "d2-0.40", "rain"),
         ("d2-0.40", "wants-0.30", "grey"), ("wants-0.30", "thatwas-0.30", "line"), ("thatwas-0.30", "e1-0.40", "me"), ("e1-0.40", "e2-0.40", "lamps"), ("e2-0.40", "counted-0.30", "wall"), ("counted-0.30", "e3-0.50", "count"),
         ("e3-0.50", "myhand-0.12", "both"), ("myhand-0.12", "m1-0.45", "mine"), ("m1-0.45", "f1-0.40", "nora"), ("f1-0.40", "kept-0.30", "out"), ("kept-0.30", "g1-0.45", "kept"), ("g1-0.45", "isnt-0.30", "only"),
         ("isnt-0.30", "braids-0.30", "isnt"), ("braids-0.30", "g2-0.40", "braids"), ("g2-0.40", "every+0.10", "year1"), ("every+0.10", "nobody2+0.60", "year2"), ("nobody2+0.60", "g3-0.40", "year3"), ("g3-0.40", "end", "end"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T("end")


# ---------------------------------------------------------------- the cameras
def _camera():
    import dstage
    T = dstage.Clock(dict(slug="lastout"))
    hall = lambda k: ((0.34 - 0.10 * k, 5.35 - 0.55 * k, 2.62 - 0.10 * k), (0.02, 1.30 - 0.02 * k, 0.42), 24.5 + 0.8 * k)    # noqa: E731  the first and the last picture
    yr = lambda k: ((1.75 - 0.10 * k, 3.45 - 0.16 * k, 1.75), (0.98, 1.28, 0.34), 34)    # noqa: E731
    A = {
        "hook": (("0", *hall(0)), ("1", *hall(1))),
        "hooks": (("0", (1.30, 2.92, 1.50), (2.99, 2.82, 1.40), 30), ("1-0.45", (1.46, 1.62, 1.40), (2.99, 1.52, 1.28), 33), ("1", (1.50, 1.58, 1.39), (2.99, 1.50, 1.27), 33.5)),
        "hold": (("0", (-1.02, -1.02, 0.74), (-0.98, YL, 0.55), 34), ("1", (0.36, -0.98, 0.72), (0.40, YL, 0.55), 34)),
        "faces": (("0", (-0.30, -1.52, 1.02), (-0.50, YL, 0.80), 39), ("1", (-0.24, -1.42, 1.02), (-0.44, YL, 0.80), 39)),
        "clock": (("0", (0.32, 2.45, 2.15), (0.0, 0, 3.12), 46), ("1", (0.29, 2.30, 2.18), (0.0, 0, 3.13), 47)),
        "step": (("0", (1.30, -1.98, 0.13), (0.24, 0.0, 0.40), 31), ("1", (1.24, -2.12, 0.14), (0.20, -0.10, 0.40), 31)),
        "sun": (("0", (-0.30, 5.35, 0.62), (0.02, 0, 1.12), 22), ("1", (-0.22, 4.75, 0.66), (0.02, 0, 1.06), 22.5)),
        "shad": (("0", (0.95, 4.75, 1.72), (0.10, 1.10, 0.18), 25), ("1", (0.82, 4.20, 1.52), (0.06, 0.20, 0.22), 26)),
        "keeps": (("0", (-0.30, 5.75, 2.30), (0.02, 1.10, 0.40), 24), ("1", (-0.24, 6.05, 2.10), (0.02, 1.40, 0.45), 23)),
        "june": (("0", (0.20, -2.70, 3.10), (-0.42, -7.3, 0.25), 28), ("1", (-0.20, -2.95, 2.85), (-0.45, -7.4, 0.25), 29)),
        "grow": (("0", (-1.30, -7.50, 0.52), (-0.80, -5.98, -0.02), 34), ("1", (-1.16, -7.40, 0.50), (-0.70, -5.96, -0.03), 34)),
        "rain": (("0", (0.20, 3.95, 1.42), (0.0, -1.0, 1.12), 24), ("1", (0.14, 3.45, 1.40), (0.0, -1.0, 1.12), 24.5)),
        "grey": (("0", *hall(0.1)), ("1", *hall(1.2))),
        "line": (("0", (-1.02, -1.18, 1.02), (-0.95, YL, 0.90), 30), ("1-0.55", (0.42, -1.12, 1.00), (0.52, YL, 0.90), 31), ("1", (0.46, -1.10, 1.00), (0.56, YL, 0.90), 31)),
        "me": (("0", (-0.62, -0.88, 1.06), (1.16, YL, 0.86), 31), ("1", (-0.48, -0.78, 1.04), (1.16, YL, 0.86), 32)),
        "lamps": (("0", (0.55, 2.30, 1.52), (0.20, -4.0, 0.98), 27), ("1", (0.50, 2.05, 1.48), (0.20, -4.0, 0.95), 28)),
        "wall": (("0", (0.10, 1.95, 1.30), (-0.10, 9.4, 1.22), 24), ("1", (0.02, 2.60, 1.28), (-0.12, 9.4, 1.16), 24.5)),
        "count": (("0", (-1.55, 4.70, 1.18), (-1.62, 9.4, 1.10), 30), ("seven-0.10", (1.30, 4.70, 1.18), (1.38, 9.4, 1.10), 30), ("1", (1.42, 4.95, 1.18), (1.56, 9.4, 1.12), 31)),
        "both": (("0", (1.62, 6.75, 0.92), (1.72, 9.4, 0.94), 31), ("1", (1.66, 7.15, 0.86), (1.76, 9.4, 0.84), 31)),
        "mine": (("0", (1.62, -0.28, 0.74), (1.08, 0.60, 0.50), 56), ("1", (1.56, -0.16, 0.71), (1.08, 0.60, 0.485), 60)),
        "nora": (("0", (-1.42, 3.44, 1.45), (-2.33, 2.36, 1.43), 46), ("1", (-1.49, 3.36, 1.46), (-2.33, 2.36, 1.44), 48)),
        "out": (("0", (0.72, -5.9, 1.12), (0.05, -0.6, 0.74), 35), ("1", (0.62, -5.5, 1.08), (0.05, -0.9, 0.62), 34)),
        "kept": (("0", (1.55, -5.55, 1.10), (0.62, -0.9, 0.72), 36), ("1", (1.62, -4.55, 1.06), (0.98, -0.9, 0.64), 39)),
        "only": (("0", (0.85, -3.75, 2.75), (0.05, -7.0, 0.36), 30), ("1", (0.55, -4.15, 2.35), (0.03, -6.8, 0.30), 31)),
        "isnt": (("0", (0.62, -4.05, 2.10), (0.04, -6.35, 0.16), 31), ("1", (0.52, -3.95, 2.02), (0.02, -6.25, 0.14), 32)),
        "braids": (("0", (0.34, -4.42, 1.62), (0.02, -5.80, 0.0), 34), ("1", (0.26, -4.52, 1.36), (0.02, -5.72, 0.0), 36)),
        "year1": (("0", *yr(0)), ("1", *yr(1))),
        "year2": (("0", *yr(0.9)), ("1", *yr(1.9))),
        "year3": (("0", *yr(1.8)), ("1", *yr(2.8))),
        "end": (("0", *hall(2.6)), ("tip+0.3", *hall(0.02)), ("1", *hall(0))),
    }
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        for i, (u, p, q, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(u) if u in ("0", "1") else t1 - float(u[2:]) if u.startswith("1-") else t0 + float(u[2:]) if u.startswith("0+") else T(u)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
    return out


# ---------------------------------------------------------------- the world
KIDS = ("ben", "rosie", "toby", "ivy", "sam", "eli")            # from the first to the last this year; eli is me


def build(st):
    import bpy
    import birch as BI
    import school as M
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
    lp, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got, st.flag = {}, {}
    st.make = dict(hall=lambda: M.Hall(m), door=lambda: M.Door(m), yard=lambda: M.Yard(m, random.Random(4)), cars=lambda: M.Cars(m, sc), rain=lambda: M.Regen(), nora=lambda: M.Nora(m), miss=lambda: M.Miss(m), dog=lambda: M.dog72(sc), ball=lambda: M.ball72(m),
                   leaves=lambda: M.leaves72(m), **{k: (lambda k=k: M.child(m, k)) for k in KIDS})
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    li = bpy.data.lights.new("beam", "SPOT")
    st.beam = bpy.data.objects.new("beam", li)
    li.spot_size, li.spot_blend, li.shadow_soft_size, li.color = math.radians(38), 0.35, 0.035, (1.0, 0.88, 0.68)
    sc.collection.objects.link(st.beam)
    st.beam2 = bpy.data.objects.new("beam2", li.copy())
    sc.collection.objects.link(st.beam2)
    st.says = BI.words(EP["slug"], ("m1",))
    st.hero = V3((0, 0, 1.0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 40
    calm()
    return sc


def calm():
    import bpy
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


WARM, PALE, BLUE, GOLD = (1.0, 0.80, 0.56), (0.88, 0.94, 1.0), (0.55, 0.72, 1.0), (1.0, 0.84, 0.60)
HALL = ("hook", "hooks", "clock", "sun", "shad", "keeps", "rain", "grey", "line", "me", "lamps", "wall", "count", "both", "mine", "nora", "hold", "faces", "step", "year1", "year2", "year3", "end", "out")
OPEN = ("june", "grow", "only", "isnt", "braids", "kept")
WET = ("rain", "grey", "line", "me", "lamps", "wall", "count", "both", "mine", "nora", "out", "kept")


def animate(st, f):
    import bpy
    import birch as BI
    import school as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = f["cam"].translation.copy()
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.9) - 2.1) / 0.10)    # noqa: E731  1 = shut
    away = dict(hall=lambda q: q.set(False), door=lambda q: q.set(1.0, False), yard=lambda q: q.set(False), cars=lambda q: q.set(False), rain=lambda q: q.set(), nora=lambda q: (q.hide(), q.swing(0.0, 0.0), [setattr(o, "visible_shadow", True) for o in M.fam(q.g.hands[0].root)]), miss=lambda q: q.hide(), dog=lambda q: q.pose(0, -500, 0, eyes=0.0), ball=lambda q: setattr(q, "matrix_world", M.FAR),
                leaves=lambda q: q.set(), **{k: (lambda q: q.g.hide()) for k in KIDS})
    for k, q in st.got.items():
        away[k](q)

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            away[k](st.got[k])
            calm()
        return st.got[k]
    for a in st.area:
        a.data.energy = 0
    st.beam.data.energy = 0
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731

    def light(sun, el, az, col, amb, exp, lo, hi, mist, soft=0.012):
        st.sky(lo, hi, 1.0), BI.mist(mist)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = sun, col, soft
        e, a = math.radians(el), math.radians(az)
        st.sun.matrix_world = V3((S(a) * C(e), C(a) * C(e), -S(e))).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, st.sc.view_settings.exposure = amb, exp
    sunny = lambda e=5.4, el=36, az=8, exp=0.22, amb=1.5: light(e, el, az, (1.0, 0.86, 0.62), amb, exp, (0.80, 0.72, 0.52), (0.26, 0.42, 0.56), (0.66, 0.62, 0.50))    # noqa: E731
    june = lambda e=5.0, el=42, az=12, exp=0.0, amb=1.15: light(e, el, az, (1.0, 0.92, 0.76), amb, exp, (0.60, 0.72, 0.74), (0.18, 0.38, 0.62), (0.52, 0.62, 0.62))    # noqa: E731
    grey = lambda exp=0.55, amb=1.35: light(0.0, 60, 0, (1, 1, 1), amb, exp, (0.235, 0.285, 0.325), (0.120, 0.155, 0.195), (0.175, 0.215, 0.250))    # noqa: E731

    def beam(k=1.0, x=0.20, y=-11.8, z=0.49, to=(0.0, 9.4, 1.0)):
        st.beam.data.energy = 34000 * k
        st.beam.matrix_world = tr((x, y, z)) @ (V3(to) - V3((x, y, z))).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def apart(on):
        """Two lamps in one place: the first lights everything but us, the second only us, and she does not stand in its way."""
        b2 = st.beam2
        b2.data.energy = st.beam.data.energy if on else 0.0
        b2.matrix_world = st.beam.matrix_world
        if on and "us" not in bpy.data.collections:
            us, not_us, clear = (bpy.data.collections.new(k) for k in ("us", "not_us", "clear"))
            for k in KIDS:
                for o in {o.name: o for o in need(k).objs()}.values():
                    us.objects.link(o), not_us.objects.link(o)
            for o in {o.name: o for o in need("nora").objs()}.values():
                clear.objects.link(o)
            for c, how in ((us, "INCLUDE"), (not_us, "EXCLUDE"), (clear, "EXCLUDE")):
                for q in c.collection_objects:
                    q.light_linking.link_state = how
        st.beam.light_linking.receiver_collection = bpy.data.collections["not_us"] if on else None
        b2.light_linking.receiver_collection = bpy.data.collections["us"] if on else None
        b2.light_linking.blocker_collection = bpy.data.collections["clear"] if on else None

    apart(False)

    def tell(q, ghost=False, bare=False):
        """ghost: only the light sees them; bare: they stand in the light and throw no shadow."""
        k = (q.nm, bool(ghost), bool(bare))
        if st.flag.get(q.nm) != k:
            st.flag[q.nm] = k
            for o in q.objs():
                o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = not ghost
                o.visible_shadow = not bare

    def clasp(p):
        """Two hands that hold each other at p, in a line along X: (the one on the -X side, the one on the +X side)."""
        sd, up, fw = V3((1, 0, 0)), V3((0, 0, 1)), V3((0, 1, 0))
        n = (sd * 0.55 + fw * 0.83).normalized()
        return G(V3(p) - n * 0.014 + up * 0.066, (-up + sd * 0.22).normalized(), n), G(V3(p) + n * 0.012 + sd * 0.034 - up * 0.022, (-sd * 0.82 + up * 0.55).normalized(), (-n * 0.9 - up * 0.1).normalized())

    def squeeze(q, i, k=1.0):
        q.g.hands[i].set((0.55 * k, 0.62 * k, 0.70 * k, 0.78 * k), 0.70 * k)

    def line(names, y=YL, step=None, z=0.0, face=None, nora=True, ghost=False, bare=False, move=None, tight=0.0, only=None):
        """Hand in hand, facing the door. face(i, name) -> keywords for one of them. She stands at the end, whether they know it or not."""
        ks = [need(n) for n in names] + ([need("nora")] if nora else [])
        ys = [y + (move(i) if move else 0.0) for i in range(len(ks))]
        hs = [[None, None] for _ in ks]
        for i in range(len(ks) - 1):
            pull = 0.010 * S(1.9 * t + 1.3 * i)
            a, b = clasp(((XS[i] + XS[i + 1]) / 2, (ys[i] + ys[i + 1]) / 2 - 0.02, z + 0.500 + pull + 0.02 * tight))
            hs[i][1], hs[i + 1][0] = a, b
        for i, q in enumerate(ks):
            kw = dict(nod=0.03 * S(1.1 * t + i), head=0.06 * S(0.7 * t + 2.1 * i), tilt=0.02 * S(0.9 * t + i), face=dict(lids=0.92 * (1 - blink(0.63 * i)), smile=0.10))
            if face and i < len(names):
                kw.update(face(i, names[i]))
            q.stand(XS[i] + 0.006 * S(0.8 * t + i), ys[i], 0.0, z, hands=tuple(hs[i]), hint=(0.6, 0.5, -0.4), step=step, **kw)
            for j in (0, 1):
                if hs[i][j] is not None:                        # the hand goes on where the forearm points
                    h_ = hs[i][j]
                    fw = q.g.arms[j][1].matrix_world
                    d_ = (h_.translation - fw.translation).normalized()
                    F_, n_ = h_.to_3x3() @ V3((0, 0, 1)), h_.to_3x3() @ V3((0, -1, 0))
                    q.g.hands[j].place(G(h_.translation, F_.lerp(d_, 0.92 if w == "mine" else 0.6).normalized(), n_))
                    squeeze(q, j)
                else:
                    q.g.hands[j].set((0.30, 0.34, 0.40, 0.46), 0.35)
            tell(q, ghost or q.nm == "nora", bare and q.nm != "nora")
        return ks
    hero, wide = V3((0, 0, 1.0)), 1.0
    m = st.m
    wet = 1.0 if w in WET else 0.0
    # where we are
    if w in HALL:
        need("hall").set(True, 0.62 if wet else 1.9, (0.50, 0.60, 0.68) if wet else (0.72, 0.80, 0.82))
        need("yard").set(True, wet, front=w in ("hold", "faces", "step", "out"))
        need("door").set(1.0)
    if w in OPEN:
        need("yard").set(True, wet)
        need("door").set(0.0)
        need("hall").set(False)
    if w in WET:
        grey(*{"rain": (0.95, 1.6), "grey": (1.15, 1.7), "line": (1.05, 1.6), "me": (1.10, 1.6), "lamps": (0.75, 1.5)}.get(w, (0.55, 1.35)))

    def hall_light(k=1.0):
        F(0, (-2.75, 4.6, 2.5), (0.5, 2.6, 0.5), 1.5, 62 * k, (0.74, 0.88, 1.0))
        F(1, (0.2, 3.0, 0.20), (0.0, 0.7, 0.95), 1.3, 13 * k, WARM)
    # ------------------------------------------------------------ the first and the last picture: six children, seven shadows
    if w in ("hook", "end"):
        sunny()
        line(("ben", "eli", "toby", "ivy", "rosie", "sam"), step=None)
        hall_light()
        hero, wide = V3((0, 1.6, 0.4)), 0.7
    elif w == "hooks":
        sunny(exp=0.45)
        F(0, (-0.6, 2.4, 2.7), (3.0, 2.2, 1.3), 0.9, 46, GOLD)
        F(1, (1.2, 0.5, 1.9), (3.0, 1.5, 1.2), 0.4, 7, PALE)
        hero, wide = V3((2.95, cam.y, 1.35)), 1.0
    elif w == "hold":
        sunny(exp=-0.10)
        line(KIDS, tight=ease(t, T("hold") - 0.1, T("hold") + 0.25))
        F(0, (cam.x - 0.5, -1.6, 1.0), (cam.x, YL, 0.5), 0.7, 7, WARM)
        hero, wide = V3((cam.x, YL - 0.04, 0.5)), 1.2
    elif w == "faces":
        sunny(exp=-0.12, az=14)
        line(KIDS, face=lambda i, n: dict(nod=0.04, head=(0.10, -0.12, 0.05, -0.05, 0.12, 0.0)[i], face=dict(lids=0.62, smile=0.0, gaze=(0, 4))))
        F(0, (0.6, -1.9, 1.7), (-0.5, YL, 0.9), 0.9, 9, WARM)
        hero, wide = V3((-0.5, YL - 0.08, 0.95)), 1.0
    elif w == "clock":
        sunny(exp=0.35)
        need("hall").set(True, 1.9, (0.72, 0.80, 0.82), 3.0 - (0.0 if t >= T("three") + 0.04 else (1.0 - math.floor((t - t0) * 4) / 4 * 0.0) / 60 * (0.25 + 0.0)))
        F(0, (1.2, 2.4, 3.3), (0, 0, 3.1), 0.6, 44, GOLD)
        hero, wide = V3((0, 0, 3.15)), 1.2
    elif w == "step":
        sunny(exp=-0.08, el=38, az=-14)
        a = ease(t, T("onestep") - 0.16, T("onestep") + 0.34)
        line(KIDS, y=0.36 - 0.62 * a, step=0.62 * a, face=lambda i, n: dict(nod=0.25))
        F(0, (1.4, -2.4, 0.9), (0.2, -0.1, 0.2), 0.8, 9, WARM)
        hero, wide = V3((0.60, 0.36 - 0.62 * a, 0.10)), 0.8
    elif w == "sun":
        # the doors open and the light comes all the way in
        a = ease(t, t0 + 0.10, t0 + 1.35)
        sunny(exp=0.30 - 0.10 * a, amb=1.5)
        need("door").set(a)
        line(KIDS, y=0.80, face=lambda i, n: dict(nod=-0.05 + 0.12 * a))
        hall_light(0.55 + 0.45 * a)
        hero, wide = V3((0, 0.8, 0.8)), 0.8
    elif w == "shad":
        sunny()
        a = ease(t, t0 + 0.20, t1 - 0.45)
        line(KIDS, y=YL - 1.66 * a, step=1.66 * a)
        hall_light()
        hero, wide = V3((0, 1.4 - 0.8 * a, 0.2)), 0.8
    elif w == "keeps":
        # shut: the children are gone, what they threw is not. Then it is pulled in
        g = ease(t, T("keeps") - 0.10, t1 - 0.10)
        off = ease(t, t1 - 1.05, t1 - 0.10)
        sunny(e=5.4 * (1 - 0.93 * off), el=36 - 28.0 * g ** 1.35, exp=0.22, amb=1.5 - 1.0 * off)
        q = math.exp(-9 * u) * 0.012 * S(70 * u)
        need("door").set(q, True, False)
        need("yard").set(False)                                 # the big trees would stand in the way of the low sun
        line(KIDS, ghost=True, face=lambda i, n: dict(head=0.95 * (1 if i % 2 else -1) * ease(t, t0 + 0.25 + 0.05 * i, t0 + 0.75 + 0.05 * i)))
        hall_light(1 - 0.75 * off)
        need("hall").set(True, 1.9 - 1.3 * off, (0.72, 0.80, 0.82))
        hero, wide = V3((0, 1.8, 0.2)), 0.7
    # ------------------------------------------------------------ June
    elif w == "june":
        june(el=44, az=10)
        gl = YG
        x0 = 1.05 * C(0)
        k = (t - 20.0)
        # two throw a ball to each other
        A_, B_ = V3((-1.62, -6.2, gl)), V3((0.62, -6.75, gl))
        ph = (k * 0.80) % 2.0
        way = ph if ph < 1 else 2 - ph
        p = A_.lerp(B_, 0.16 + 0.68 * way) + V3((0, 0, 0.72 + 2.6 * way * (1 - way)))
        need("ball").matrix_world = tr(p) @ rot(5 * k, 4, "Y")
        for n, at, to, g in (("ben", A_, B_, 1 - way), ("ivy", B_, A_, way)):
            q = need(n)
            a = math.atan2(to.x - at.x, at.y - to.y)
            MM = tr(at) @ rot(a, 4, "Z")
            up = 0.62 + 0.26 * g ** 2
            q.stand(at.x, at.y, a, gl, nod=0.10, hands=(MM @ G((-0.12, -0.30, up), (0.05, -0.75, 0.62), (0.90, 0.0, 0.2)), MM @ G((0.12, -0.30, up), (-0.05, -0.75, 0.62), (-0.90, 0.0, 0.2))), hint=(0.6, 0.4, -0.5), face=dict(lids=0.95, smile=0.6))
            for h in q.g.hands:
                h.set((0.30, 0.34, 0.38, 0.42), 0.20)
            tell(q, bare=True)
        q = need("rosie")                                       # hopscotch
        v = min(5.0, max(0.0, (t - t0) * 1.35))
        n_, fr = math.floor(v), v % 1.0
        q.stand(3.05, -9.40 + 0.46 * (n_ + ease(fr, 0.15, 0.8)), PI, gl + 0.20 * S(PI * max(0, min(1, (fr - 0.1) / 0.75))), nod=0.2, step=0.10, face=dict(lids=0.9, smile=0.6))
        tell(q, bare=True)
        q = need("toby")                                        # one runs after the dog
        al = 0.95 * (t - t0) - 0.55
        run = lambda a, r=1.55: V3((-1.2 + 1.9 * r * 0.55 * C(a) * 1.0, -9.0 + r * 0.72 * S(a), gl))    # noqa: E731
        p, d = run(al), run(al + 0.05) - run(al)
        q.stand(p.x, p.y, math.atan2(d.x, -d.y), gl + 0.03 * abs(S(9 * t)), step=2.4 * (t - t0), lean=0.10, face=dict(lids=0.95, smile=0.7))
        tell(q, bare=True)
        p, d = run(al + 0.95), run(al + 1.0) - run(al + 0.95)
        need("dog").pose(p.x, p.y, math.degrees(math.atan2(d.x, -d.y)), 1.7 * (t - t0), gait="trot", look=(0, 0.1), s=0.58, t=t, z=gl, eyes=0.0)
        F(0, (1.5, -3.2, 3.6), (-0.4, -7, 0.4), 2.0, 40, PALE)
        hero, wide = V3((-0.4, -6.8, 0.4)), 0.7
    elif w == "grow":
        # his shoes, and what grows out of them
        k = ease(t, T("grow") - 0.05, t1 - 0.25)
        light(4.6, 40, 62, (1.0, 0.80, 0.52), 1.15, 0.02, (0.62, 0.64, 0.58), (0.24, 0.38, 0.50), (0.56, 0.56, 0.48))
        x, y = -1.0, -6.0
        q = need("sam")
        q.stand(x, y, 0.25, YG, nod=0.35, step=0.06 * S(1.2 * u), face=dict(lids=0.8))
        tell(q, bare=True)
        g = need("ben")
        was, g.k = g.k, 0.05 + 0.30 * k
        g.stand(x, y, 0.25, YG)
        g.k = was
        tell(g, ghost=True)
        need("leaves").set(t, (x, y, YG), u)
        F(0, (-2.0, -8.0, 1.2), (-0.8, -6, 0.1), 0.9, 10, WARM)
        hero, wide = V3((x + 0.05, y - 0.05, 0.0)), 1.0
    # ------------------------------------------------------------ this year
    elif w in ("rain", "grey"):
        line(KIDS, nora=False, bare=True, face=lambda i, n: dict(nod=0.16 if w == "grey" else 0.0, head=0.10 * S(1.3 * t + 2 * i)))
        need("rain").set(t, cam, 0.62)
        F(0, (-2.75, 4.6, 2.5), (0.5, 2.6, 0.5), 1.5, 40, (0.66, 0.82, 1.0))
        hero, wide = V3((0, YL, 0.8)), 0.8
    elif w == "line":
        # nobody wants the last place: they lean away from it, one after the other
        go = lambda i: ease(t, t0 + 0.25 + 0.28 * i, t0 + 0.65 + 0.28 * i)    # noqa: E731
        line(KIDS, nora=False, bare=True, tight=1.0, face=lambda i, n: dict(head=(0.62 if i < 5 else -0.55) * go(i), nod=0.05, tilt=0.05 * go(i), face=dict(lids=0.98 * (1 - blink(0.5 * i)), smile=-0.12, gaze=(10 * go(i) * (1 if i < 5 else -1), 0))))
        need("rain").set()
        F(0, (cam.x + 0.4, -2.3, 1.9), (cam.x + 0.05, YL, 0.9), 1.0, 38, (0.80, 0.90, 1.0))
        hero, wide = V3((cam.x, YL - 0.08, 0.95)), 1.2
    elif w == "me":
        a = ease(t, T("thatwas") - 0.05, T("thatwas") + 0.45)
        b = ease(t, T("d2_e") - 0.10, t1 - 0.25)

        def mine(i, n):
            if n != "eli":
                return dict(head=0.0)
            return dict(head=0.62 * a + 0.35 * b, nod=0.42 * a - 0.40 * b, face=dict(lids=0.95 * (1 - blink(1.1)), smile=-0.10, gaze=(12 * a + 10 * b, 12 * a * (1 - b))))
        line(KIDS, nora=False, bare=True, face=mine)
        e = need("eli")
        e.g.hands[1].set(tuple(0.10 + 0.05 * i + 0.16 * S(2.6 * t + i) ** 2 for i in range(4)), 0.2)
        F(0, (-0.8, -2.0, 1.9), (0.9, YL, 0.9), 0.9, 25, (0.80, 0.90, 1.0))
        F(1, (1.2, 1.4, 2.5), (3.0, 1.6, 1.2), 0.5, 12, BLUE)
        hero, wide = V3((0.88, YL - 0.08, 0.95)), 1.1
    # ------------------------------------------------------------ the headlights
    elif w == "lamps":
        a = ease(t, T("turned") + 0.02, T("turned") + 0.10)
        b = ease(t, T("lights") + 0.02, T("lights") + 0.10)
        need("cars").set(True, 0.55 * a + 0.45 * b, cam)
        line(KIDS, bare=False, nora=True, face=lambda i, n: dict(nod=0.02, tilt=0.10 * a * (1 if i % 2 else -1), head=0.16 * a * (1 if i % 2 else -1)))
        beam((0.55 * a + 0.45 * b) * 0.55)
        need("rain").set(t, cam, 0.62 + 0.25 * a, 1.3 * (a + b), M_lamps(st)[:4])
        F(0, (-2.75, 4.6, 2.5), (0.5, 2.6, 0.5), 1.5, 18, (0.66, 0.82, 1.0))
        hero, wide = V3((0, 0.2, 0.9)), 0.7
    elif w in ("wall", "count", "both"):
        k = 1.0
        if w == "wall":                                         # the lamps settle; the shadows find their size
            k = 0.35 + 0.65 * ease(t, t0, t0 + 0.30)
        line(KIDS, face=lambda i, n: dict(head=0.10 * S(0.9 * t + 2 * i), nod=0.0))
        sw = 0.55 * (1 - ease(t, t0, t0 + 0.9)) if w == "wall" else 0.0
        beam(k, 0.20 + sw)
        q = need("nora")
        q.swing(0.05 * S(1.7 * t), 0.05 * S(1.7 * t + 0.6))
        if w == "both":                                         # she looks round at me
            pass
        F(0, (0.0, 3.6, 3.2), (0.0, 9.0, 1.2), 1.6, 5, BLUE)
        hero, wide = V3((cam.x, 9.4, 1.1)), 1.0
    elif w == "mine":
        line(KIDS, face=lambda i, n: dict(nod=0.0))
        for o in M.fam(need("nora").g.hands[0].root):           # what holds mine throws nothing on it
            o.visible_shadow = False
        beam(0.30)
        e = need("eli")                                         # fingers round something that is not there; it squeezes back
        sq = 0.10 * max(0.0, S(PI * min(1.0, max(0.0, (u - 0.35) / 0.55))))
        e.g.hands[1].set((0.52 + sq, 0.58 + sq, 0.66 + sq, 0.74 + sq), 0.62 + sq)
        F(0, (2.5, -0.9, 1.5), (1.1, YL, 0.5), 0.5, 4.5, WARM)
        F(1, (0.6, 2.6, 1.4), (1.1, YL, 0.5), 0.6, 4.0, BLUE)
        hero, wide = V3((1.10, YL, 0.50)), 1.6
    elif w == "nora":
        line(KIDS)
        beam(1.0)
        q = need("miss")
        q.pose(tr((-2.36, 2.36, 0.0)) @ rot(math.atan2(0.80, -0.60), 4, "Z"), dict(nod=0.02, yaw=0.0, lids=1.0 - 0.9 * blink(2.35), smile=-0.05, jaw=0.75 * BI.talk(st.says, t), gaze=(-6, -2)), hands=(None, None))
        F(0, (-0.7, 2.3, 1.30), (-2.35, 2.4, 1.45), 0.35, 17, GOLD)
        F(1, (-2.6, 3.9, 2.2), (-2.35, 2.4, 1.5), 0.6, 9, BLUE)
        hero, wide = V3(q.eye), 1.3
    elif w == "out":
        a = ease(t, T("stepped") - 0.30, T("stepped") + 1.00)
        line(KIDS, y=0.45 - 1.65 * a, step=1.65 * a, bare=True, nora=False, face=lambda i, n: dict(nod=0.10, head=0.10 * S(1.4 * i), face=dict(lids=0.50, smile=0.0)))
        beam(0.22, -1.6, -12.4, 0.75, (0.0, 0.0, 0.7))
        need("rain").set(t, cam, 0.75, 1.0, [V3((-1.6, -12.4, 0.7))])
        hero, wide = V3((0.1, -0.7, 0.85)), 0.8
    elif w == "kept":
        # it shuts behind us. One shadow on it. (The lamp that lights us does not know her; the lamp that lights the door knows nobody else.)
        a = 0.20 * (1 - ease(t, t0, t0 + 0.14)) + math.exp(-10 * max(0.0, u - 0.14)) * 0.010 * abs(S(40 * max(0.0, u - 0.14)))
        need("door").set(a)
        j = math.exp(-5 * max(0.0, u - 0.14)) * (u > 0.14)
        line(KIDS, y=-1.20, bare=True, nora=False, face=lambda i, n: dict(nod=0.10 + 0.20 * j, tilt=0.03 * S(2 * i), head=0.0 if n != "eli" else 0.75 * ease(t, T("kept") + 0.55, T("kept") + 1.15), face=dict(lids=0.85 * (1 - 0.8 * j), smile=0.0)))
        q = need("nora")
        q.stand(0.90, -1.20, 0.0, 0.0, head=0.25 * S(1.3 * t), hands=(None, None))
        q.swing(0.10 * S(2.1 * t), 0.10 * S(2.1 * t + 0.5))
        tell(q, True)
        beam(0.24, -2.9, -11.2, 0.95, (0.9, 0.0, 0.7))
        apart(True)
        need("rain").set(t, cam, 0.75, 0.9, [V3((-2.9, -11.2, 0.9))])
        hero, wide = V3((0.95, -0.9, 0.8)), 0.9
    # ------------------------------------------------------------ the only one with a shadow
    elif w in ("only", "isnt", "braids"):
        june(el=40, az=-4 if w != "only" else -4)
        x, y = 0.0, -7.0
        q = need("eli")
        look_ = ease(t, T("only") + 0.2, T("only") + 0.9)
        q.stand(x, y, PI, YG, nod=0.10 + 0.42 * look_, face=dict(lids=0.85 * (1 - blink(0.4)), smile=-0.05, gaze=(0, 12)))
        tell(q, bare=True)
        g = need("nora")
        a = ease(t, T("isnt") - 0.05, T("isnt") + 0.35) * (w != "only")
        MM = tr((x, y, YG)) @ rot(PI, 4, "Z") @ Matrix.Scale(0.72, 4)
        a *= 1 - ease(t, T("braids") - 0.62, T("braids") - 0.30)
        wv = 0.22 * S(8.5 * (t - T("isnt"))) * a
        rest = MM @ G((0.235, -0.03, 0.74), (0.05, -0.10, -0.99), (-0.98, 0.05, 0.0))
        high = MM @ G((0.360 + 0.22 * wv, -0.06, 1.700), (0.20 + 1.4 * wv, -0.05, 0.97), (0.05, -0.99, 0.0))
        g.stand(x, y, PI, YG, tilt=-0.16 * (w == "braids") * S(1.6 * (t - T("braids")) + 0.4), head=0.10 * a * S(1.1 * t), hands=(None, rest.lerp(high, a)), hint=(0.8, 0.4, -0.3))
        g.g.hands[1].set((0.05, 0.03, 0.04, 0.08), 0.05)
        b = ease(t, T("braids") - 0.30, T("braids") + 0.10)
        g.swing(0.10 * S(2.3 * t) - 0.42 * b * S(5.2 * (t - T("braids"))) * math.exp(-0.7 * max(0, t - T("braids"))), 0.10 * S(2.3 * t + 0.4) - 0.42 * b * S(5.2 * (t - T("braids")) - 0.5) * math.exp(-0.7 * max(0, t - T("braids"))))
        tell(g, True)
        for i, (n, p, turn) in enumerate((("ben", (-1.55, -9.9), 0.6), ("ivy", (-0.55, -10.5), -0.7), ("toby", (1.35, -9.6), 1.9), ("rosie", (2.2, -10.3), -1.3))):
            q = need(n)
            q.stand(p[0], p[1], PI + turn, YG + 0.05 * abs(S(5 * t + i)), head=0.2 * S(t + i), step=0.10 * S(5 * t + i), face=dict(lids=0.95, smile=0.5))
            tell(q, bare=True)
        F(0, (0.9, -4.2, 2.4), (0, -7, 0.6), 1.2, 16, PALE)
        hero, wide = V3((0, -6.2 if w != "only" else -6.8, 0.2)), 0.8
    elif w in ("year1", "year2", "year3"):
        i = int(w[-1]) - 1
        sunny(el=(36, 33, 39)[i], az=(8, 4, 11)[i])
        L_ = (("ben", "eli", "toby", "ivy", "sam", "rosie"), ("rosie", "sam", "ben", "eli", "ivy", "toby"), ("toby", "ivy", "eli", "sam", "rosie", "ben"))[i]
        line(L_)
        need("nora").swing(0.08 * S(2 * t), 0.08 * S(2 * t + 0.5))
        hall_light()
        F(2, (2.6, 2.6, 1.8), (1.0, 0.8, 0.5), 0.6, 7, WARM)
        hero, wide = V3((1.0, 1.3, 0.2)), 0.9
    d = st.cam_o.data.dof
    if st.f0 is None:
        st.f0 = d.aperture_fstop
    d.aperture_fstop = st.f0 / wide
    st.hero = hero
    d.focus_distance = focus(st, f)


def M_lamps(st):
    return st.got["cars"].lamp


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


def movers(st):
    import bpy
    import school as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(**{k: g[k].objs() for k in KIDS}, miss=g["miss"].objs(), hall=mesh(g["hall"].root), door=mesh(g["door"].root), ball=mesh(g["ball"]), cars=g["cars"].obs), \
        ("sk_", "mom", "miss", "h_", "l_", *KIDS)


PAIRS = tuple((a, b) for i, a in enumerate(KIDS) for b in KIDS[i + 1:]) + tuple((a, "door") for a in KIDS) + tuple((a, "hall") for a in KIDS) + (("miss", "hall"), ("ball", "ben"), ("ball", "ivy"))
BLACK = []

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    """One sound; `hit` is where in the file its first strike lies, so that `at` is what the eye sees."""
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, start=0.0, fade=0.8, fadein=0.05, name="rhyme72", **k):
    """The counting rhyme on the school's little bells."""
    return (name, at, to, vol, dict(loop=False, fade=fade, fadein=fadein, start=start, **k))


SUNNY = lambda a, b, vol=0.30, s=0.0, **k: ("hall_sun", a, b, vol, dict(LOOP, start=s, **k))    # noqa: E731
JUNE = lambda a, b, vol=0.36, s=0.0, **k: ("june_yard", a, b, vol, dict(LOOP, start=s, **k))    # noqa: E731
WETH = lambda a, b, vol=0.34, s=0.0, **k: ("rain_hall", a, b, vol, dict(LOOP, start=s, **k))    # noqa: E731
CAPS = []
MIX = [
    # six children in a doorway
    SUNNY("0", "lastone-0.25", 0.32), JUNE("0", "lastone-0.25", 0.13, 2.0, lp=1500), tune("0", "lastone+0.20", 0.24, 0.0, 0.9),
    SUNNY("lastone-0.25", "b1-0.35", 0.26, 3.5), one("coat_road", "stays-0.55", 1.6, 0.14, fade=0.6),
    # hand in hand
    SUNNY("b1-0.35", "six-0.20", 0.28, 5.0), one("squeeze72", "hold-0.10", 0.85, 0.48, 0.10), SUNNY("six-0.20", "three-0.25", 0.16, 1.0), JUNE("six-0.20", "three-0.25", 0.26, 6.0),
    ("clock_room", "three-0.25", "onestep-0.30", 0.34, LOOP), one("school_bell", "three+0.10", 2.6, 0.22, 0.1, fade=1.2, lp=3600), SUNNY("onestep-0.30", "b2-0.35", 0.22, 7.0), one("six_steps", "onestep+0.04", 1.0, 0.70, 0.05, fade=0.2),
    # the sun comes straight in
    SUNNY("b2-0.35", "b3-0.40", 0.24, 8.0), one("big_doors", "b2-0.30", 2.7, 0.30, 0.04, fade=0.5), JUNE("b2+0.30", "sothe-0.25", 0.24, 8.0), JUNE("sothe-0.25", "b3-0.40", 0.18, 10.0), one("six_steps", "sothe+0.10", 1.0, 0.34, 0.05), one("shade_slide", "shadows1-0.90", 2.3, 0.42, 0.40, fade=0.5),
    # it keeps those
    one("doors_slam72", "b3-0.40", 3.0, 0.60, 0.06, fade=0.8), ("under_room", "b3-0.20", "c1-0.45", 0.24, LOOP), one("shades_drawn", "c1-0.52", 3.1, 0.52, 2.70, fade=0.1),
    # June
    JUNE("c1-0.45", "grow-0.35", 0.44, 0.0), ("yard_steps", "c1-0.45", "grow-0.35", 0.26, LOOP), tune("c1-0.45", "d1-0.40", 0.20, 4.82, 0.5), one("ball72", "c1+0.32", 0.9, 0.40, 0.03), one("ball72", "c1+1.56", 0.9, 0.34, 0.03), one("ball72", "c1+2.80", 0.9, 0.40, 0.03),
    JUNE("grow-0.35", "d1-0.40", 0.20, 7.0, lp=2200), one("leaves72", "grow-0.20", 2.5, 0.46, fade=0.5),
    # it rained
    WETH("d1-0.40", "d2-0.40", 0.44, 0.0), WETH("d2-0.40", "wants-0.30", 0.36, 3.0), ("rain_out", "d1-0.40", "d2-0.40", 0.20, LOOP),
    WETH("wants-0.30", "thatwas-0.30", 0.28, 6.4), one("wool_coat", "wants+0.05", 1.2, 0.18, fade=0.4), WETH("thatwas-0.30", "e1-0.40", 0.24, 1.0), one("breath_in", "d2_e-0.05", 0.9, 0.16, fade=0.4),
    # headlights
    WETH("e1-0.40", "e2-0.40", 0.34, 8.0), ("ute_idle", "e1-0.40", "e2-0.40", 0.14, dict(LOOP, lp=900)), one("lamps_on72", "turned+0.02", 2.3, 0.56, 0.04, fade=0.5),
    # seven
    WETH("e2-0.40", "e3-0.50", 0.20, 2.0, lp=2200), ("ute_idle", "e2-0.40", "e3-0.50", 0.10, dict(LOOP, lp=600, start=3.0)), one("seven_notes", "counted-0.30", 3.6, 0.27, 0.0, fade=0.9),
    WETH("e3-0.50", "myhand-0.12", 0.12, 4.0, lp=1200), ("under_room", "e3-0.50", "m1-0.45", 0.22, LOOP), one("squeeze72", "myhand+0.18", 0.85, 0.62, 0.42),
    # Nora?
    WETH("m1-0.45", "f1-0.40", 0.16, 5.0, lp=2000), one("breath_in", "nora-0.62", 0.75, 0.15, fade=0.3),
    # the door kept six
    ("rain_yard", "f1-0.40", "kept-0.30", 0.34, LOOP), one("many_steps", "stepped-0.25", 1.5, 0.20, fade=0.4), ("rain_yard", "kept-0.30", "g1-0.45", 0.30, dict(LOOP, start=5.0)), one("doors_slam72", "kept-0.16", 2.4, 0.66, 0.06, fade=0.7),
    # braids
    JUNE("g1-0.45", "isnt-0.30", 0.40, 4.0), ("yard_steps", "g1-0.45", "isnt-0.30", 0.20, dict(LOOP, start=2.0)), tune("g1-0.45", "g2-0.40", 0.21, 0.0, 0.6, name="rhyme72b"),
    JUNE("isnt-0.30", "braids-0.30", 0.20, 9.0, lp=1800), one("shade_slide", "isnt-0.10", 1.6, 0.36, 0.30, fade=0.4), JUNE("braids-0.30", "g2-0.40", 0.14, 1.0, lp=1200), one("curtain_wind", "braids-0.20", 2.0, 0.16, fade=0.6),
    # every year
    SUNNY("g2-0.40", "g3-0.40", 0.26, 1.0), one("squeeze72", "g2-0.30", 0.8, 0.34, 0.10), one("squeeze72", "every+0.16", 0.8, 0.34, 0.10), one("squeeze72", "nobody2+0.66", 0.8, 0.40, 0.10), ("under_room", "g2-0.40", "g3-0.40", 0.16, LOOP),
    # count them
    SUNNY("g3-0.40", "end", 0.32, 8.4), JUNE("g3-0.40", "end", 0.13, 9.4, lp=1500), one("seven_notes", "goback+0.10", 2.9, 0.26, 0.0, fade=0.3),
]
SOUND = dict(drone=[("0", 0.10), ("lastone-0.2", 0.24), ("stays", 0.34), ("b1-0.35", 0.06), ("three", 0.16), ("b2-0.35", 0.10), ("sothe", 0.22), ("b3-0.4", 0.46), ("c1-0.45", 0.02), ("grow", 0.08), ("d1-0.4", 0.16), ("d2", 0.20), ("wants", 0.30), ("thatwas", 0.36),
                    ("e1-0.4", 0.18), ("e2-0.4", 0.34), ("counted", 0.44), ("seven", 0.56), ("e3-0.5", 0.44), ("myhand", 0.56), ("m1", 0.20), ("f1-0.4", 0.12), ("kept", 0.34), ("g1-0.45", 0.04), ("isnt", 0.34), ("braids", 0.46), ("g2-0.4", 0.30), ("g3-0.4", 0.22), ("end", 0.10)],
             booms=[("b3-0.40", 0.20), ("turned+0.02", 0.18), ("seven", 0.28), ("myhand+0.18", 0.20), ("kept-0.16", 0.22), ("braids", 0.20)], heart=[("seven+0.3", "e3-0.5")], sting=[])
EP = dict(
    slug="lastout", look="junedoor", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=[],
    spoken={},
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="On the last day of school, nobody runs for the door. ... The last one out, stays.", pre=0.30, post=0.70, marks={"nobody": "nobody", "door1": "door", "lastone": "last@2", "stays": "stays"}),
        dict(id="b1", text="So we hold hands. Six kids. ... Three o'clock. ... One step.", post=0.65, marks={"hold": "hold", "six": "Six", "three": "Three", "onestep": "One"}),
        dict(id="b2", text="At three, the sun comes straight in. So the last thing out that door ... is our shadows.", post=0.60, marks={"sun1": "sun", "sothe": "So", "shadows1": "shadows"}),
        dict(id="b3", text="It keeps those.", post=1.10, marks={"keeps": "keeps"}),
        dict(id="c1", text="That's why nobody in our town has a shadow in June. ... They grow back by September.", post=0.70, marks={"why": "why", "june": "June", "grow": "grow"}),
        dict(id="d1", text="This year ... it rained.", post=0.70, marks={"rained": "rained"}),
        dict(id="d2", text="No sun. No shadows. And nobody wants to be at the end of the line. ... That was me.", post=0.80, marks={"nosun": "sun", "wants": "wants", "thatwas": "That"}),
        dict(id="e1", text="Then the parents turned on their headlights.", post=0.70, marks={"turned": "turned", "lights": "headlights"}),
        dict(id="e2", text="And there we were, on the back wall. I counted. ... Seven.", post=1.00, marks={"there": "there", "counted": "counted", "seven": "Seven"}),
        dict(id="e3", text="The last one was holding my hand.", post=1.10, marks={"holding": "holding", "myhand": "hand"}),
        dict(id="m1", voice="miss", text="... Nora?", post=0.95, marks={"nora": "Nora"}),
        dict(id="f1", text="We stepped out. ... The door kept six.", post=1.20, marks={"stepped": "stepped", "kept": "kept"}),
        dict(id="g1", text="So now I'm the only kid in town with a shadow in June. ... It isn't mine. ... It has braids.", post=0.80, marks={"only": "only", "isnt": "isn't", "braids": "braids"}),
        dict(id="g2", text="She was there every year. Nobody ever counted.", post=0.80, marks={"every": "every", "nobody2": "Nobody"}),
        dict(id="g3", text="Go back. ... Count them.", post=0.10, marks={"goback": "back", "count": "Count"}),
        dict(id="tip", hold=0.9),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

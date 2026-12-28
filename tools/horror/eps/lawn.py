"""Nightmare Minutes EP103, a decision story: somebody crawls across the lawn in an old picture of our house, but only while nobody is looking. We never see him move either. No gore, nobody is taken, and he is never seen clearly.
Rule for the pictures: the picture is gray ink on gray paper. Yellow belongs to the pencil, and to whatever is drawn with it. Nothing else is yellow."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


# He is never seen moving: in the picture he only ever changes across a cut, or while my head is in front of him.
SHOTS = (("0", "crawl1-0.35", "hook"), ("crawl1-0.35", "b1-0.25", "crawl"), ("b1-0.25", "spot1-0.30", "mon"), ("spot1-0.30", "wednesday-0.25", "spotc"), ("wednesday-0.25", "knees-0.35", "wed"),
         ("knees-0.35", "b2-0.25", "kneesc"), ("b2-0.25", "teeth-0.95", "stare"), ("teeth-0.95", "back1-0.35", "brush"), ("back1-0.35", "apple-0.35", "past"), ("apple-0.35", "c1-0.28", "applec"),
         ("c1-0.28", "w1-0.10", "ask1"), ("w1-0.10", "nobody1-0.35", "turn"), ("nobody1-0.35", "back2-0.35", "brown"), ("back2-0.35", "empty1-0.30", "turnb"), ("empty1-0.30", "open1-0.05", "emptyc"),
         ("open1-0.05", "got1-0.10", "reald"), ("got1-0.10", "rw1", "got1"), ("rw1", "e1-0.10", "ask1b"),
         ("e1-0.10", "hours-0.30", "keep"), ("hours-0.30", "finger-0.35", "clock"), ("finger-0.35", "e2-0.25", "fingerc"), ("e2-0.25", "e3-0.25", "sneeze"), ("e3-0.25", "pencil-0.95", "doorc"),
         ("pencil-0.95", "c2-0.28", "pencilc"), ("c2-0.28", "w2-0.10", "ask2"),
         ("w2-0.10", "worked-0.30", "rub"), ("worked-0.30", "see1-0.90", "blow"), ("see1-0.90", "hear1-0.45", "clean"), ("hear1-0.45", "got2-0.15", "hear"), ("got2-0.15", "rw2", "got2"), ("rw2", "f1-0.10", "ask2b"),
         ("f1-0.10", "hardest-0.30", "draw"), ("hardest-0.30", "f2-0.25", "hard"), ("f2-0.25", "never1-0.30", "gatec"), ("never1-0.30", "fast-0.30", "never"), ("fast-0.30", "f3-0.25", "grin"),
         ("f3-0.25", "cant-0.30", "prob"), ("cant-0.30", "g1-0.25", "cantd"), ("g1-0.25", "m1-0.20", "morn"), ("m1-0.20", "lawn2-0.20", "honey"), ("lawn2-0.20", "m1_e+0.62", "win"), ("m1_e+0.62", "end-0.70", "near"), ("end-0.70", "end", "loop"))
START = ((-0.95, -3.00, 1.78), (0.10, 0.0, 1.22), 23)
A1, A2 = ((-0.38, -1.36, 1.49), (0.02, 0.0, 1.33), 33), ((0.10, -0.95, 1.40), (-0.02, 0.0, 1.40), 36)      # where we stand when we have to decide


def shot(T, t):
    for a, b, w in SHOTS:
        if t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T(SHOTS[-1][1])


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="lawn"))
    A = dict(
        hook=[("0", *START), ("1", (-0.42, -1.75, 1.60), (0.02, 0.0, 1.34), 30)],
        crawl=[("0", (0.02, -0.62, 1.28), (-0.02, 0.0, 1.235), 36), ("1", (-0.01, -0.42, 1.24), (-0.03, 0.0, 1.225), 40)],
        mon=[("0", (0.0, -1.55, 1.21), (0.0, 0.0, 1.32), 42), ("1", (0.0, -1.52, 1.21), (0.0, 0.0, 1.32), 42)],
        spotc=[("0", (-0.14, -0.62, 1.17), (-0.165, 0.0, 1.14), 38), ("1", (-0.16, -0.42, 1.14), (-0.172, 0.0, 1.13), 42)],
        wed=[("0", (0.0, -1.55, 1.21), (0.0, 0.0, 1.32), 42), ("1", (0.0, -1.52, 1.21), (0.0, 0.0, 1.32), 42)],
        kneesc=[("0", (-0.07, -0.60, 1.25), (-0.11, 0.0, 1.195), 38), ("1", (-0.09, -0.40, 1.21), (-0.115, 0.0, 1.190), 42)],
        stare=[("0", (-0.10, -0.12, 1.30), (0.02, -0.80, 1.12), 26), ("1", (-0.07, -0.16, 1.27), (0.02, -0.80, 1.12), 29)],
        brush=[("0", (0.28, -1.35, 1.35), (0.70, -3.20, 1.02), 40), ("1", (0.32, -1.50, 1.33), (0.70, -3.20, 1.03), 43)],
        past=[("0", (-0.24, -0.12, 1.34), (0.14, -1.05, 1.06), 24), ("1", (-0.20, -0.12, 1.32), (0.06, -0.86, 1.10), 26)],
        applec=[("0", (0.24, -0.74, 1.37), (0.04, 0.0, 1.315), 36), ("1", (0.09, -0.40, 1.33), (0.04, 0.0, 1.31), 41)],
        ask1=[("0", (-0.42, -1.42, 1.50), *A1[1:]), ("1", *A1)],
        ask1b=[("0", *A1), ("1", *A1)],
        turn=[("0", (-1.02, -1.80, 1.52), (-0.02, -0.35, 1.26), 29), ("1", (-0.92, -1.72, 1.50), (0.0, -0.35, 1.27), 30)],
        brown=[("0", (0.0, -1.30, 1.36), (0.0, 0.0, 1.36), 40), ("1", (0.0, -0.96, 1.36), (0.0, 0.0, 1.36), 40)],
        turnb=[("0", (0.92, -1.80, 1.52), (0.02, -0.35, 1.26), 29), ("1", (0.84, -1.72, 1.50), (0.0, -0.30, 1.29), 31)],
        emptyc=[("0", (-0.05, -0.56, 1.19), (-0.06, 0.0, 1.18), 40), ("door1-0.45", (-0.05, -0.52, 1.21), (-0.06, 0.0, 1.20), 40), ("door1+0.25", (-0.05, -0.36, 1.43), (-0.062, 0.0, 1.435), 44), ("1", (-0.052, -0.33, 1.432), (-0.062, 0.0, 1.437), 44)],
        reald=[("0", (0.95, -1.78, 1.42), (-1.50, -0.92, 1.08), 28), ("1", (0.82, -1.72, 1.41), (-1.50, -0.92, 1.08), 29)],
        got1=[("0", (0.55, -1.28, 0.52), (-1.50, -0.95, 0.40), 24), ("1", (0.68, -1.30, 0.50), (-1.50, -0.95, 0.38), 24)],
        keep=[("0", (-1.16, -1.80, 1.26), (0.06, -0.55, 1.12), 27), ("1", (-1.04, -1.66, 1.26), (0.06, -0.55, 1.13), 28)],
        clock=[("0", (0.78, -0.86, 1.83), (0.92, 0.0, 1.855), 52), ("1", (0.84, -0.70, 1.84), (0.92, 0.0, 1.858), 52)],
        fingerc=[("0", (0.09, -0.32, 1.31), (0.062, 0.0, 1.302), 44), ("1", (0.08, -0.23, 1.306), (0.066, 0.0, 1.300), 46)],
        sneeze=[("0", (0.06, -0.14, 1.20), (0.0, -1.00, 1.00), 36), ("1", (0.04, -0.20, 1.18), (0.0, -1.00, 1.00), 39)],
        doorc=[("0", (0.0, -0.60, 1.42), (-0.055, 0.0, 1.43), 39), ("1", (-0.04, -0.36, 1.42), (-0.060, 0.0, 1.430), 44)],
        pencilc=[("0", (0.17, -0.09, 1.27), (0.08, -0.72, 1.14), 27), ("1", (0.14, -0.11, 1.26), (0.06, -0.72, 1.14), 29)],
        ask2=[("0", (0.11, -0.98, 1.40), *A2[1:]), ("1", *A2)],
        ask2b=[("0", *A2), ("1", *A2)],
        rub=[("0", (0.06, -0.60, 1.47), (-0.045, 0.0, 1.42), 38), ("1", (0.03, -0.50, 1.46), (-0.050, 0.0, 1.42), 41)],
        blow=[("0", (0.12, -0.12, 1.27), (0.0, -0.70, 1.12), 28), ("1", (0.10, -0.15, 1.26), (0.0, -0.70, 1.12), 30)],
        clean=[("0", (0.0, -0.62, 1.44), (-0.050, 0.0, 1.42), 39), ("1", (-0.03, -0.36, 1.43), (-0.058, 0.0, 1.425), 43)],
        hear=[("0", (-0.22, -0.13, 1.26), (0.02, -0.78, 1.11), 28), ("1", (-0.16, -0.24, 1.22), (0.02, -0.78, 1.12), 33)],
        got2=[("0", (0.20, -0.17, 0.80), (-0.05, -1.10, 1.85), 19), ("1", (0.18, -0.19, 0.82), (-0.04, -1.10, 1.86), 20)],
        draw=[("0", (0.13, -0.44, 1.33), (0.02, 0.0, 1.300), 40), ("1", (0.09, -0.56, 1.35), (0.0, 0.0, 1.335), 38)],
        hard=[("0", (0.12, -2.00, 1.26), (0.08, -0.55, 1.20), 43), ("1", (0.10, -1.82, 1.25), (0.10, -0.55, 1.19), 45)],
        gatec=[("0", (0.0, -0.44, 1.40), (-0.055, 0.0, 1.41), 42), ("gate2-0.30", (0.0, -0.42, 1.38), (-0.04, 0.0, 1.38), 41), ("gate2+0.45", (-0.12, -0.46, 1.18), (-0.13, 0.0, 1.175), 40), ("1", (-0.13, -0.42, 1.18), (-0.14, 0.0, 1.175), 41)],
        never=[("0", (-0.13, -0.33, 1.185), (-0.165, 0.0, 1.175), 41), ("1", (-0.14, -0.26, 1.180), (-0.170, 0.0, 1.172), 42)],
        grin=[("0", (0.07, -0.12, 1.27), (0.02, -0.70, 1.12), 28), ("1", (0.06, -0.14, 1.26), (0.02, -0.70, 1.12), 30)],
        prob=[("0", (-0.18, -0.13, 1.26), (0.03, -0.72, 1.12), 30), ("1", (-0.15, -0.17, 1.24), (0.03, -0.72, 1.12), 33)],
        cantd=[("0", (-0.05, -0.30, 1.165), (-0.075, 0.0, 1.160), 44), ("cant+0.35", (-0.06, -0.30, 1.165), (-0.085, 0.0, 1.162), 44), ("dogs+0.30", (-0.165, -0.21, 1.235), (-0.182, 0.0, 1.230), 46), ("1", (-0.17, -0.19, 1.236), (-0.184, 0.0, 1.231), 46)],
        morn=[("0", (-0.58, -2.00, 1.56), (0.02, 0.0, 1.32), 31), ("1", (-0.16, -1.00, 1.42), (0.0, 0.0, 1.32), 35)],
        honey=[("0", (0.18, -0.16, 1.26), (0.02, -0.85, 1.11), 30), ("1", (0.15, -0.22, 1.24), (0.02, -0.85, 1.11), 33)],
        win=[("0", (-0.26, -2.00, 1.46), (-1.65, -2.22, 1.14), 25), ("1", (-0.40, -2.03, 1.44), (-1.65, -2.22, 1.14), 26)],
        near=[("0", (-0.66, -2.12, 1.32), (-1.65, -2.21, 1.17), 23), ("1", (-0.76, -2.13, 1.31), (-1.65, -2.21, 1.17), 23)],
        loop=[("0", (-1.08, -3.18, 1.88), (0.10, 0.0, 1.22), 22), ("1", *START)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        n0 = len(out)
        for i, (k, p, q_, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
        for i in range(n0 + 1, len(out)):                       # inside a shot the camera turns the short way round
            k, p, y, *z = out[i]
            out[i] = (k, p, y - 360 * round((y - out[i - 1][2]) / 360), *z)
    return out


def build(st):
    import bpy
    import birch as BI
    import nstage
    import mezzo as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 200
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}
    st.make = dict(room=lambda: M.Room(m, sc), yard=lambda: M.Yard(m), pic=lambda: M.Picture(m), me=lambda: M.me_(m), pen=lambda: M.Pencil(m), brush=lambda: M.Brush(m), arm=lambda: M.sleeve(m, "mz_arm", 1),
                   marks=lambda: M.Marks(m), wipe=lambda: M.Wipe(m), dust=lambda: M.BZL.Flocks("mz_dust", 90, m["mz_crumb"], 0.0019, 3), big=lambda: M.Lines(m, "mz_bigdog", "mz_big", "stand", 0.0100), rag=lambda: M.Cloth(m, "mz_bigrag", "stand"))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.3))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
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


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


ROSE, PALE, COLD, SUNNY = (1.0, 0.84, 0.74), (1.0, 0.92, 0.85), (0.62, 0.76, 1.0), (1.0, 0.95, 0.87)


def animate(st, f):
    import birch as BI
    import gloam as GM
    import mezzo as M
    import numpy as np
    from mathutils import Matrix, Vector as V3
    PI, S, C = math.pi, math.sin, math.cos
    tr, rot, B, TG = Matrix.Translation, Matrix.Rotation, M.B, M.TG
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    if w in ("ask1", "ask1b"):
        t = min(t, T("c1")) if w == "ask1" else T("c1")         # the picture stands still while we think
    if w in ("ask2", "ask2b"):
        t = min(t, T("c2")) if w == "ask2" else T("c2")
    if w == "loop":                                             # the last picture is the one before the first
        t, w = t - T("end"), "hook"
    u = t - t0
    cam = V3(f["cam"].translation)
    sc, m = st.sc, st.m
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
        calm()
    g = st.got
    rm, pic, me = g["room"], g["pic"], g["me"]
    me.hide(), g["pen"].set(), g["brush"].set(), g["arm"].place(), g["marks"].set(), g["wipe"].set(), g["dust"].set(), g["big"].set(), g["rag"].set()
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.1) - 1.6) / 0.085)    # noqa: E731
    before = t < T("e1") - 0.2 or w in ("ask1b",)
    taken = T("pencil") - 0.95 <= t < T("g1") - 0.25 and w != "ask1b"     # the pencil is not behind my ear any more
    M.show(me.foam, w in ("brush", "past")), M.show(me.pen.o, not taken)
    g["yard"].set(w in ("hook", "stare", "brush", "past", "ask1", "ask1b", "turn", "turnb", "reald", "got1", "keep", "sneeze", "pencilc", "blow", "hear", "got2", "hard", "grin", "prob", "morn", "honey", "win", "near"))

    # ---- light
    def night(lamp=1.0, x=0.95, door=0.0, bath=0.0, hour=None, stool=False, key=1.0):
        rm.set(True, lamp, door, bath, (20.5 if before else 22.55) if hour is None else hour, stool)
        st.sky((0.050, 0.075, 0.130), (0.010, 0.016, 0.040), 1.0)
        st.amb.default_value = 0.16
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 2.6, (0.55, 0.68, 1.0), 0.03
        st.sun.matrix_world = V3((0.58, 0.24, -0.62)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        F(0, (-0.9, -2.6, 2.25), (0, -0.5, 1.0), 1.2, 34 * key, ROSE), F(1, (-1.2, -1.6, 2.2), (-0.4, 0, 1.2), 0.8, 14 * key, COLD)
        sc.view_settings.exposure = x
        haze((0.04, 0.06, 0.10))

    def morning(x=0.30):
        rm.set(True, 0.0, 0.0, 0.0, 7.35, False)
        st.sky((0.66, 0.74, 0.78), (0.26, 0.42, 0.62), 1.0)
        st.amb.default_value = 0.62
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 5.2, (1.0, 0.94, 0.84), 0.02
        st.sun.matrix_world = V3((-0.55, 0.40, -0.62)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        F(0, (-1.42, -2.2, 1.45), (0.4, -0.7, 1.1), 0.9, 42, SUNNY), F(1, (0.9, -2.9, 2.2), (0, -0.4, 1.0), 1.2, 30, PALE)
        sc.view_settings.exposure = x
        haze((0.62, 0.70, 0.74))

    def haze(c):
        if st.__dict__.get("fog") != c:
            st.fog = c
            BI.mist(c)

    # ---- me, and what I hold
    def hand(Mk, p, F_, n):
        R = Mk.to_3x3().normalized()
        return B.grip(Mk @ V3(p), (R @ V3(F_)).normalized(), (R @ V3(n)).normalized())

    def kid(x, y, a, z=0.0, hands=None, signs=("rest", "rest"), lean=0.0, sit=False, **kw):
        for h, q in zip(me.g.hands, signs):
            h.sign(q)
        off = me.off if sit else 0.0
        Mk = tr((x, y, z + off)) @ rot(a, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(me.k, 4)
        H_ = tuple(None if q is None else q if isinstance(q, Matrix) else hand(Mk, *q) for q in (hands or (None, None)))
        fc = dict(lids=1 - blink(), smile=0.05, jaw=0.0, gaze=(0, 0))
        fc.update(kw.pop("face", {}))
        if sit:
            me.sit(x, y, a, z=z, hands=H_, face=fc, lean=lean, **kw)
        else:
            me.stand(x, y, a, z=z, hands=H_, face=fc, lean=lean, **kw)
        return Mk

    def axis(P, d, k=0.0):
        """A pencil whose point is at P - d*k, its rubber toward d."""
        d = V3(d).normalized()
        return tr(V3(P) - d * k) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()

    def penhand(h, at, d, thumb, roll=0.0):
        """The way a hand holds a pencil: d from its point to its end, thumb: where the thumb's side looks, roll: turned between finger and thumb."""
        a = rot(roll, 3, V3((0.70, 0.33, -0.64)).normalized()) @ V3((-0.10, -0.465, -0.88)).normalized()
        b = (V3((1, 0, 0)) - a * a.x).normalized()
        A_ = Matrix((a, b, a.cross(b)))                         # rows: hand frame -> pencil frame
        d = V3(d).normalized()
        e = V3(thumb)
        e = (e - d * e.dot(d)).normalized()
        R = Matrix((d, e, d.cross(e))).transposed() @ A_
        F_, n = R @ V3((0, 0, 1)), R @ V3((0, -1, 0))
        return B.grip(GM.pinch(h, V3(at), F_, n, 0.008), F_, n)

    def myhand(at, d, thumb=(-0.55, 0.10, 0.83), sh=(0.30, -0.42, -0.36), hint=(0.8, -0.45, -0.3), L=0.27, roll=0.0):
        """My own right hand, as I see it."""
        h = g["arm"].h
        X = penhand(h, at, d, thumb, roll)
        g["arm"].place(X, cam + V3(sh), hint, L)

    paper = lambda a, b, lift=0.0: M.Picture.HOME @ M.on_paper(a, b, lift)    # noqa: E731
    state, dog, drawn, PM = "tree", None, 1.0, None
    hero, wide = (0.0, -0.04, 1.33), 1.0
    ME = (0.02, -0.80)

    def turning(q, off0=0.32):
        """The frame leaves the wall, turns round once by half, goes back. q: 0 on the wall as it was, 1 on the wall the other way round. -> its matrix, me"""
        out = ease(q, 0.0, 0.24) - ease(q, 0.76, 1.0)
        th = PI * ease(q, 0.20, 0.80)
        c = V3((0.0, -0.030 - 0.40 * out, M.PZ + 0.015 * out))
        X = tr(c) @ rot(-th, 4, "Z")
        y = c.y - off0 - 0.30 * S(PI * ease(q, 0.10, 0.90))
        hs = []
        for i, sx in enumerate((-1, 1)):                        # my right hand takes the right side and brings it round to the left; there my left hand has it
            hs.append(None)
            del sx, i
        r, zb = 0.366, -0.250
        e1, e2 = X @ V3((r, 0.0, zb)), X @ V3((-r, 0.0, zb))
        return X, y, (e1, e2), th

    def hold(p, y, s):
        """A child's hand flat against the edge of the frame, fingers behind it. s: -1 my left side in the picture (x < 0), 1 the right one."""
        return B.grip(V3(p) + V3((s * 0.020, -0.075, -0.045)), V3((-s * 0.18, 0.93, 0.32)).normalized(), V3((-s, -0.10, 0.05)).normalized())

    if w == "hook":
        night()
        q = ease(t, 1.6, 3.2)
        kid(*ME, PI, head=0.10 * S(0.8 * t + 0.4) * (1 - q), nod=-0.16 - 0.05 * q, tilt=0.10 * q, lean=0.03 + 0.09 * q)
        hero, wide = (0.0, -0.10, 1.33), 1.3
    elif w == "crawl":
        night()
        hero = tuple(paper(0.46, 0.89))
    elif w in ("mon", "wed"):                                   # every evening I walk past it
        night(hour=20.45)
        s = 1 if w == "mon" else -1
        tm = T("tuesday") + 0.42 if w == "mon" else T("wednesday") + 0.62
        x = -0.08 + s * 0.98 * (t - tm)
        kid(x, -0.76, s * PI / 2, step=0.98 * (t - tm), head=0.35 * S(2 * PI * 0.5 * (t - tm)) * 0.3 + (0.55 if s > 0 else -0.55) * ease(abs(t - tm), 0.10, 0.55) * (1 if t > tm else 0) * s,
            hands=((-0.262, -0.03 - 0.10 * S(PI * (t - tm) * 1.58), 0.80), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)) and None)
        a, b = ("empty", "spot") if s > 0 else ("spot", "knees")
        state = a if t < tm else b
        hero, wide = (0.0, -0.05, 1.30), 0.75
    elif w == "spotc":
        night(hour=20.45)
        state, hero = "spot", tuple(paper(0.205, 1.05))
    elif w == "kneesc":
        night(hour=20.45)
        state, hero = "knees", tuple(paper(0.30, 0.95))
    elif w == "stare":                                          # what the picture sees
        night()
        q = ease(t, t1 - 0.55, t1 - 0.05)
        kid(0.02, -0.80, PI - 0.9 * q, head=0.55 * q, nod=0.02, lean=0.10 * (1 - q), face=dict(lids=1.16, gaze=(0.12 * S(1.3 * t) * (1 - q) - 0.6 * q, -0.10), smile=-0.10))
        F(2, (-0.55, -0.12, 1.85), (0.02, -0.80, 1.10), 0.45, 5.5, PALE)
        state, hero, wide = "knees", (0.0, -0.70, 1.15), 0.8
    elif w in ("brush", "past"):
        night(bath=1.0, lamp=1.0)
        if w == "brush":
            go = ease(t, t1 - 0.36, t1 + 0.25)
            x, y, s = 0.70, -3.14 + 0.85 * go, 1.6 * go
            le, hd = 0.12 * go, 0.05
        else:                                                   # and back, as fast as I can
            q = ease(t, t0 - 0.35, t0 + 0.62)
            x, y, s = 0.62 - 0.60 * q, -2.55 + 1.75 * q, 1.75 * q
            le, hd = 0.10 * S(PI * q), 0.0
        Mk = tr((x, y, 0)) @ rot(PI, 4, "Z") @ rot(le, 4, "X") @ Matrix.Scale(me.k, 4)
        R = Mk.to_3x3().normalized()
        sw = 0.013 * S(2 * PI * 4.6 * t) if w == "brush" else 0.0
        z = R @ V3((0.88, 0.42, 0.20)).normalized()
        yb = (R @ V3((0, -1, 0)))
        yb = (yb - z * yb.dot(z)).normalized()
        X = Matrix((yb.cross(z), yb, z)).transposed().to_4x4()
        mouth = Mk @ V3((-0.004, -0.112, 1.380)) + R @ V3((sw, 0, 0))
        X = tr(mouth - X.to_3x3() @ V3((0, -0.0125, 0.066))) @ X
        g["brush"].set(X)
        fist = TG.fist(0, X @ V3((0, 0, -0.040)), z, R @ V3((0.30, -0.70, 0.62)), 1.0)
        kid(x, y, PI, lean=le, step=s, hands=(fist, None), signs=("fist", "rest"), head=hd, face=dict(lids=1.12, jaw=0.32, smile=0.30, gaze=(-0.15 if w == "brush" else 0.05, -0.10 if w == "brush" else -0.15)))
        if w == "past":
            F(2, (-0.55, -0.12, 1.85), (0.05, -0.85, 1.10), 0.45, 5.5, PALE)
        else:
            F(2, (0.35, -2.0, 1.9), (0.70, -3.1, 1.05), 0.5, 7, PALE)
        state = "apple"
        hero, wide = (x, y + 0.08, 1.12), 0.8
    elif w == "applec":
        night()
        state, hero = "apple", tuple(paper(0.56, 0.74))
    elif w in ("ask1", "ask1b"):
        night(hour=20.6)
        kid(0.10, -0.66, PI, nod=-0.18, lean=0.04, face=dict(lids=1.1))
        state, hero, wide = "apple", (0.0, -0.05, 1.33), 1.2
    elif w in ("turn", "turnb"):
        night(hour=20.65)
        if w == "turn":
            q = min(1.0, max(0.0, (t - T("turned1") + 0.10) / 1.55))
            back = ease(t, T("turned1") + 1.50, t1)
        else:
            q = 1 - min(1.0, max(0.0, (t - t0 + 0.12) / 1.02))
            back = 0.0
        PM, y, (e1, e2), th = turning(q)
        k1, k2 = (e1, e2)
        # which edge is on the right just now
        ri, le_ = (k1, k2) if k1.x > k2.x else (k2, k1)
        edge = abs(k1.x - k2.x) / 0.732                         # 1 flat to me, 0 edge on
        hr = hl = None
        if edge > 0.35 and back < 0.3:
            hr, hl = hold(ri, y, 1), hold(le_, y, -1)
        elif back < 0.3:                                        # edge on: one hand on each side of the near edge
            nr = k1 if k1.y < k2.y else k2
            hr, hl = hold(nr + V3((0.012, 0.03, 0)), y, 1), hold(nr + V3((-0.012, 0.03, 0)), y, -1)
        st.lh = None
        kid(0.0, y - 0.35 * back, PI + 0.35 * back, hands=(hr, hl), signs=("open", "open") if hr else ("rest", "rest"), nod=-0.16, lean=0.05 * (1 - back), step=0.6 * (y + 0.35), face=dict(lids=1.0, smile=0.25))
        state = "apple" if w == "turn" else "open"
        hero, wide = (0.0, PM.translation.y, 1.30), 0.9
    elif w == "brown":                                          # its back; and I go, quite content
        night(hour=20.7)
        k = ease(t, T("nobody1") + 0.70, T("nobody1") + 0.76) * (1 - ease(t, T("nobody1") + 0.95, T("nobody1") + 1.25))
        PM = tr((0, -0.030, M.PZ)) @ rot(PI, 4, "Z") @ rot(0.012 * k * S(46 * t), 4, "Y")
        q = ease(t, t0 + 0.10, t0 + 1.35)
        kid(0.10 + 0.75 * q, -0.60 - 0.15 * q, PI - 1.15 * q, step=0.8 * q, face=dict(smile=0.4))
        state, hero, wide = "open", (0.0, -0.05, 1.36), 0.9
    elif w == "emptyc":
        night(hour=20.75)
        q = ease(t, T("door1") - 0.45, T("door1") + 0.25)
        state, hero = "open", tuple(paper(0.40, 0.95).lerp(paper(0.40, 0.53), q))
    elif w in ("reald", "got1"):                                # and that is our front door
        night(hour=20.75, door=0.62 + 0.10 * ease(t, t0, t0 + 1.8), lamp=0.85, x=1.0)
        F(2, (-2.1, -0.95, 1.8), (-0.6, -1.0, 0.0), 0.5, 16, COLD)
        state = "open"
        if w == "reald":
            kid(0.05, -0.72, -PI / 2 + 0.1, head=0.0, face=dict(lids=1.1, jaw=0.2))
            hero, wide = (-1.45, -0.92, 1.05), 0.9
        else:
            L = []
            for i in range(9):                                  # one after the other, and always nearer
                if t > t0 + 0.10 + 0.155 * i:
                    L.append((tr((-1.22 + 0.205 * i, -0.98 - 0.022 * i + (0.105 if i % 2 else -0.105), 0.0095)) @ rot(-PI / 2 + (0.12 if i % 2 else -0.12), 4, "Z"), 0.165))
            g["marks"].set(L, "pale")
            hero, wide = (-0.45, -1.05, 0.05), 1.3
    elif w == "keep":
        night(hour=20.6, stool=True)
        Mk = kid(0.0, -1.02, PI, sit=True, nod=-0.24, face=dict(lids=1.15), hands=(((-0.085, -0.330, 0.765), (0.10, -0.93, -0.30), (0.0, 0.30, -0.95)), ((0.085, -0.330, 0.765), (-0.10, -0.93, -0.30), (0.0, 0.30, -0.95))))
        del Mk
        state, hero, wide = "apple", (0.0, -0.60, 1.15), 1.2
    elif w == "clock":
        q = ease(t, t0 + 0.12, t1 - 0.12)
        night(hour=20.6 + 1.95 * q)
        state, hero = "apple", (0.92, -0.06, 1.86)
    elif w == "fingerc":
        night(hour=22.5)
        state, hero = "apple", tuple(paper(0.61, 0.75))
    elif w == "sneeze":
        night(hour=22.55, stool=True)
        a = T("e2_e") + 0.02                                    # aaah ... choo
        up_ = ease(t, a - 0.75, a - 0.12) * (1 - ease(t, a - 0.05, a + 0.05))
        dn = ease(t, a - 0.05, a + 0.05) * (1 - ease(t, a + 0.35, a + 0.75))
        shut = max(ease(t, a - 0.45, a - 0.15) * (1 - ease(t, a + 0.60, a + 0.78)), 0.0)
        kid(0.0, -1.02 + 0.06 * dn, PI, sit=True, nod=-0.10 - 0.24 * up_ + 0.42 * dn, lean=0.12 * dn - 0.04 * up_, face=dict(lids=(1.14 - 0.25 * up_) * (1 - shut) + 0.22 * ease(t, a + 0.78, a + 0.95), jaw=0.55 * up_ + 0.45 * dn, smile=-0.25 * up_ - 0.2 * dn, gaze=(0, -0.12)),
            hands=(((-0.085, -0.330, 0.765), (0.10, -0.93, -0.30), (0.0, 0.30, -0.95)), ((0.085, -0.330, 0.765), (-0.10, -0.93, -0.30), (0.0, 0.30, -0.95))))
        F(2, (-0.55, -0.12, 1.80), (0.0, -1.0, 1.0), 0.45, 7, PALE)
        state, hero, wide = "door", (0.0, -0.90, 1.02), 0.8
    elif w == "doorc":
        night()
        state, hero = "door", tuple(paper(0.39, 0.55))
    elif w == "pencilc":                                        # it has been behind my ear all the time
        night()
        q = ease(t, T("pencil") - 0.70, T("pencil") - 0.05)
        Mk = tr((0.04, -0.74, 0)) @ rot(PI, 4, "Z") @ Matrix.Scale(me.k, 4)
        P_ = (Mk @ V3((-0.165, -0.020, 1.450))).lerp(Mk @ V3((-0.060, -0.255, 1.275)), q)
        d = V3((0.10, 0.95, 0.10)).lerp(V3((-0.25, 0.12, -0.95)), q).normalized()
        d = -d if d.z > 0 else d                                # the point looks up, the rubber down
        X = axis(P_, -d, 0.0)
        along = -d
        g["pen"].set(axis(P_, d, 0.105))
        out_ = (Mk.to_3x3().normalized() @ V3((0.20, -0.55, 0.80))).normalized()
        del X
        kid(0.04, -0.74, PI, hands=(TG.fist(0, P_, along, out_, 1.0), None), signs=("fist", "rest"), nod=0.02, face=dict(lids=1.12, gaze=(-0.25 * q, 0.05 - 0.10 * (1 - q)), smile=-0.15))
        F(2, (0.45, -0.12, 1.85), (0.02, -0.74, 1.10), 0.45, 6, PALE)
        state, hero, wide = "door", tuple(P_.lerp(V3((0.02, -0.68, 1.15)), 0.5)), 0.7
    elif w in ("ask2", "ask2b"):                                # two ends
        night()
        d = V3((0.34, -0.22, -0.91)).normalized()               # the point looks up, the rubber down
        P_ = V3((0.052, -0.450, 1.478))
        g["pen"].set(axis(P_, d))
        myhand(P_ + d * 0.078, d, thumb=(-0.90, -0.30, -0.25), sh=(0.30, -0.10, -0.42), hint=(0.8, -0.3, -0.5), roll=-0.7)
        state, hero, wide = "door", (0.03, -0.20, 1.40), 3.0
    elif w == "rub":
        night()
        k = max(0.0, min(1.0, (t - T("rubbed") + 0.20) / (t1 - 0.12 - T("rubbed") + 0.20)))
        a, b = g["wipe"].where(k)
        g["wipe"].set(M.Picture.HOME, k)
        E_ = paper(a, b, 0.001)
        d = V3((0.42, -0.80, -0.42)).normalized()               # from the rubber to the point
        g["pen"].set(axis(E_ + d * M.Pencil.LONG, -d))
        myhand(E_ + d * 0.050, d, sh=(0.24, -0.20, -0.36))
        N = 90
        r = np.random.default_rng(8)
        bt, vx, vy = r.random(N), r.normal(0, 0.030, N), -0.012 - 0.050 * r.random(N)
        P = np.zeros((N, 3))
        T0, T1 = T("rubbed") - 0.20, t1 - 0.12
        for i in range(N):
            tb = T0 + (T1 - T0) * bt[i]
            dt = t - tb
            if dt < 0:
                P[i] = (0, 0, -300)
                continue
            q = paper(*g["wipe"].where(bt[i]), 0.004)
            P[i] = (q.x + vx[i] * dt * 2, q.y + vy[i] * min(1, 3 * dt), q.z - 0.5 * 3.2 * dt * dt)
        g["dust"].set(P)
        state, hero, wide = "door", tuple(E_), 1.3
    elif w == "blow":                                           # that was easy
        night()
        q = ease(t, t0 + 0.20, t0 + 0.42) * (1 - ease(t, t0 + 0.62, t0 + 0.80))
        Mk = tr((0.0, -0.72, 0)) @ rot(PI, 4, "Z") @ Matrix.Scale(me.k, 4)
        P_ = Mk @ V3((-0.075, -0.290, 1.290))
        d = V3((0.55, 0.20, -0.80)).normalized()
        g["pen"].set(axis(P_, d, 0.090) if False else axis(P_, -d, 0.120))
        kid(0.0, -0.72, PI, hands=(TG.fist(0, P_, d, Mk.to_3x3().normalized() @ V3((0.30, -0.60, 0.74)), 1.0), None), signs=("fist", "rest"), nod=0.10 * q, head=0.10, face=dict(lids=1.0 - 0.35 * q, jaw=0.10 * q, smile=-0.35 * q + 0.95 * ease(t, t0 + 0.70, t0 + 0.90), gaze=(-0.2, 0.2 * (1 - ease(t, t0 + 0.8, t0 + 1.0)))))
        F(2, (0.45, -0.12, 1.85), (0.0, -0.72, 1.10), 0.45, 6, PALE)
        state, hero, wide = "smudge", (0.0, -0.66, 1.14), 0.8
    elif w == "clean":
        night()
        state, hero = "smudge", tuple(paper(0.40, 0.56))
    elif w == "hear":                                           # one of the boards in the hall behind me
        q = ease(t, T("hear1") - 0.10, T("hear1") + 0.9)
        night(lamp=1.0 - 0.55 * q, key=1.0 - 0.55 * q)
        kid(0.02, -0.80, PI, nod=0.0, face=dict(lids=1.0 + 0.16 * q, smile=0.35 * (1 - q) - 0.15 * q, jaw=0.10 * q, gaze=(0.75 * ease(t, T("hear1") + 0.25, T("hear1") + 0.50) - 1.35 * ease(t, T("hear1") + 0.95, T("hear1") + 1.20), 0.0)))
        F(2, (-0.55, -0.12, 1.85), (0.02, -0.80, 1.10), 0.45, 5.0, PALE)
        state, hero, wide = "smudge", (0.02, -0.70, 1.14), 0.7
    elif w == "got2":                                           # above me
        night(lamp=0.45, key=0.8, x=1.05)
        kid(0.02, -0.82, PI, nod=-0.10 - 0.16 * ease(t, t0 + 1.15, t0 + 1.55), face=dict(lids=1.18, smile=-0.2, jaw=0.15, gaze=(0.0, -0.9 * ease(t, t0 + 1.0, t0 + 1.3))))
        F(2, (0.35, -0.12, 0.75), (0.0, -1.0, 1.5), 0.5, 7, PALE), F(3, (0.0, -1.7, 1.2), (0.0, -1.9, 2.5), 0.9, 10, COLD)
        L = []
        for i in range(9):
            if t > t0 + 0.12 + 0.150 * i:
                L.append((tr((-0.16 + 0.016 * i + (0.11 if i % 2 else -0.11), -3.10 + 0.245 * i, M.RH - 0.006)) @ rot(PI, 4, "Y") @ rot(0.12 if i % 2 else -0.12, 4, "Z"), 0.175))
        g["marks"].set(L, "ink")
        state, hero, wide = "smudge", (0.02, -0.90, 1.35), 1.6
    elif w == "draw":
        night()
        drawn = max(0.0, min(1.0, (t - T("drew") + 0.18) / (t1 - 0.10 - T("drew") + 0.18)))
        dog, state = "stand", "door"
        tip = M.Picture.HOME @ pic.dogM("stand") @ (pic.dog["stand"].at(drawn) + V3((0, -0.010, 0)))
        d = V3((0.46, -0.74, -0.46)).normalized()
        g["pen"].set(axis(tip, d))
        myhand(tip + d * 0.042, d, sh=(0.24, -0.20, -0.38))
        hero, wide = tuple(tip.lerp(paper(0.52, 0.72), 0.6)), 1.2
    elif w == "hard":
        night(x=0.95)
        q = ease(t, T("away1") - 0.42, T("away1") + 0.30)
        kid(0.27, -0.62, PI + PI * q, nod=-0.12 * (1 - q) + 0.04, lean=0.02, head=0.0, signs=("fist", "fist"), face=dict(lids=(1.0 - blink()) * (1 - ease(t, T("away1") + 0.05, T("away1") + 0.25)), smile=-0.30 * q, jaw=0.0),
            hands=None if q < 0.02 else (((-0.105, -0.235, 1.185), (0.25, -0.25, 0.93), (0.75, 0.62, -0.05)), ((0.105, -0.235, 1.185), (-0.25, -0.25, 0.93), (-0.75, 0.62, -0.05))) if q > 0.6 else None)
        F(2, (0.75, -1.9, 1.75), (0.27, -0.6, 1.1), 0.5, 9, PALE)
        dog, state = "stand", "door"
        hero, wide = (0.24, -0.70, 1.15), 0.55
    elif w in ("gatec", "never", "cantd"):
        night()
        dog, state = "run", "gate"
        q = ease(t, T("gate2") - 0.30, T("gate2") + 0.45) if w == "gatec" else 1.0
        hero = tuple(paper(0.42, 0.62).lerp(paper(0.24, 0.97), q))
    elif w in ("grin", "prob"):
        night()
        q = 1.0 if w == "grin" else 1 - ease(t, T("problem") - 0.05, T("problem") + 0.45)
        Mk = tr((0.02, -0.74, 0)) @ rot(PI, 4, "Z") @ Matrix.Scale(me.k, 4)
        P_ = Mk @ V3((-0.110, -0.265, 1.225 - 0.05 * (1 - q) + (0.012 * abs(S(9 * t)) if w == "grin" else 0)))
        d = V3((-0.18, 0.10, 0.97)).normalized()
        g["pen"].set(axis(P_, -d, 0.120))
        kid(0.02, -0.74, PI, hands=(TG.fist(0, P_, d, Mk.to_3x3().normalized() @ V3((0.25, -0.70, 0.66)), 1.0), None), signs=("fist", "rest"), tilt=0.16 * (1 - q), nod=0.02 + 0.05 * (1 - q),
            face=dict(lids=1.0 - blink(0.9), smile=0.92 * q - 0.18 * (1 - q), jaw=0.35 * q * (0.6 + 0.4 * S(11 * t)) if w == "grin" else 0.06, gaze=(0.05, 0.10)))
        F(2, (0.45, -0.12, 1.85), (0.02, -0.74, 1.10), 0.45, 6, PALE)
        dog, state = "run", "gate"
        hero, wide = (0.02, -0.68, 1.14), 0.8
    elif w == "morn":
        morning()
        kid(0.16, -0.78, PI, nod=-0.14, head=-0.08, lean=0.03)
        state, hero, wide = "morn", (0.0, -0.06, 1.33), 1.2
    elif w == "honey":
        morning()
        q = ease(t, T("honey") + 0.35, T("honey") + 0.75)
        kid(0.02, -0.86, PI, head=0.62 * q, nod=-0.04, face=dict(lids=1.0 + 0.12 * q - blink(1.2), gaze=(0.55 * q, 0.0), smile=0.08 - 0.15 * q))
        F(2, (0.40, -0.12, 1.85), (0.02, -0.86, 1.10), 0.5, 9, PALE)
        state, hero, wide = "morn", (0.02, -0.78, 1.14), 0.8
    elif w in ("win", "near"):                                  # and nobody has seen it move
        morning(0.22)
        F(1, (0.6, -3.0, 2.2), (-1.3, -2.2, 1.1), 1.0, 46, PALE)
        x, y = (-5.6, -1.55) if w == "win" else (-2.55, -1.05)
        X = tr((x, y, M.GZ + (0.02 if w == "win" else 0.10))) @ rot(PI / 2 + (0.10 if w == "win" else 0.0), 4, "Z") @ Matrix.Scale(1.9, 4) @ tr((-0.75, 0, 0))
        g["big"].set(X), g["rag"].set(X @ tr((0, -0.012, 0)))
        if w == "win":
            kid(-1.02, -2.34, -PI / 2, nod=-0.04, head=-0.05, face=dict(lids=1.1))
            hero, wide = (-3.6, -2.1, 1.0), 2.4
        else:
            kid(-1.20, -2.40, -PI / 2 + 0.04, nod=-0.06, lean=-0.05 * ease(t, t0 + 0.15, t0 + 0.5), face=dict(lids=1.2, jaw=0.4))
            hero, wide = (-1.95, -2.15, 1.10), 1.6
        state = "morn"
    pic.set(PM, state, dog, drawn)
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * 1.5 / wide
    d.focus_distance = focus(st, f)


def movers(st):
    """Who may not go through whom."""
    import bpy
    for k in st.make:                                           # everything has to be there before the test looks round
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    q = st.got
    import mezzo as M
    mesh = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(me=mesh(q["me"].objs()), pic=mesh(q["pic"].o), arm=mesh(M.fam(q["arm"].h.root)) + [q["arm"].o]), ("fill", "mz_mark", "mz_dust", "mz_wipe", "mz_line", "mz_pen", "mzk_pen", "mz_tb", "mzk_foam", "mz_dog", "mz_rag", "mz_big", "mz_tuft", "mz_tf", "mz_crown", "mz_trs", "mz_hd", "mz_sheet")

CAPS, RIDE = [], []
CHOICES = [dict(id="c1", title="WHAT DO YOU DO?", a="TURN IT TO THE WALL", b="KEEP LOOKING", wrong="a", rewind="rw1", again="e1-0.10"),
           dict(id="c2", title="WHAT DO YOU DO?", a="RUB HIM OUT", b="DRAW A DOG", wrong="a", rewind="rw2", again="f1-0.10")]
BLACK = [("got1+1.60", "rw1"), ("got2+1.60", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+1.75", "rw2")]
PAIRS = [("me", "pic"), ("arm", "pic")]

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.5, fadein=0.01, **k):
    """The felt piano that creeps, bars 0..7 of 1.8 s."""
    return ("tune103", at, to, vol, dict(loop=False, start=0.02 + 1.8 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.9, fadein=0.05, **k):
    """The same at the bottom of the piano, bars 0..3 of 3.6 s."""
    return ("low103", at, to, vol, dict(loop=False, start=0.02 + 3.6 * bar, fade=fade, fadein=fadein, **k))


NIGHT = lambda a, b, v=0.24, start=0.0, **k: ("hall103", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MORN = lambda a, b, v=0.28, start=0.0, **k: ("morn103", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731

MIX = [
    # there's a picture of our house
    NIGHT("0", "b1-0.25", 0.26, 0.0), tune("0", "crawl1-0.30", 0.22, 0, 0.3), one("shift103", "crawl1-0.33", 0.9, 0.46, 0.02), low("crawl1-0.20", "b1-0.20", 0.22, 0, 0.4),
    # a little further every evening
    NIGHT("b1-0.25", "b2-0.25", 0.20, 4.0), tune("b1-0.10", "spot1-0.30", 0.17, 1, 0.3), one("pass103", "tuesday-0.35", 1.9, 0.44), one("shift103", "spot1-0.28", 0.9, 0.52, 0.02), low("spot1-0.10", "wednesday-0.30", 0.17, 1, 0.3),
    tune("wednesday-0.25", "knees-0.35", 0.16, 4, 0.3), one("pass103", "wednesday-0.15", 1.8, 0.44), one("shift103", "knees-0.33", 0.9, 0.60, 0.02), low("knees-0.10", "b2-0.20", 0.19, 2, 0.4),
    # only when nobody's looking
    NIGHT("b2-0.25", "teeth-0.95", 0.18, 7.0), low("only1-0.10", "teeth-0.95", 0.15, 3, 0.3), one("run103", "teeth-0.93", 0.9, 0.36, 0.0), ("brush103", "teeth-0.70", "back1-0.30", 0.42, dict(ONE, fade=0.1, start=0.1)), one("run103", "back1-0.40", 1.3, 0.62),
    NIGHT("back1-0.35", "c1-0.28", 0.18, 1.0), one("shift103", "apple-0.33", 0.9, 0.66, 0.02), low("apple-0.10", "c1-0.28", 0.18, 0, 0.3),
    # what do you do?
    NIGHT("c1-0.28", "w1-0.10", 0.16, 3.0), tune("c1-0.28", "w1-0.10", 0.24, 2, 0.2),
    # to the wall
    NIGHT("w1-0.10", "open1-0.05", 0.20, 2.0), one("turn103", "turned1-0.08", 1.9, 0.72, 0.04), one("rattle103", "nobody1+0.68", 1.0, 0.72, 0.02), tune("nobody1-0.20", "nobody1+0.60", 0.14, 5, 0.1), low("nobody1+1.20", "back2-0.30", 0.16, 2, 0.3),
    one("turn103", "back2-0.42", 1.4, 0.50, 0.0, start=0.35, fade=0.4), low("empty1-0.20", "door1-0.20", 0.17, 3, 0.3), one("shift103", "open1-0.30", 0.9, 0.50, 0.02, rate=0.84),
    one("door103", "open1-0.02", 2.4, 0.66, 0.05), NIGHT("open1-0.05", "got1+1.60", 0.16, 6.0), one("hands103", "got1-0.02", 1.65, 1.00, 0.0, fade=0.03),
    ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE),
    # I kept looking
    NIGHT("e1-0.10", "hours-0.30", 0.22, 8.0), tune("e1-0.05", "hours-0.35", 0.15, 0, 0.2), one("clock103", "hours-0.30", 1.68, 0.42, 0.0, fade=0.08), low("finger-0.35", "e2-0.25", 0.15, 1, 0.3), NIGHT("finger-0.35", "e3-0.25", 0.18, 5.0),
    ("girl_sneeze", "e2_e-0.38", "e2_e+0.75", 0.95, dict(ONE, start=0.70, fade=0.3)),
    one("shift103", "e3-0.23", 0.9, 0.72, 0.02), low("e3-0.10", "pencil-0.90", 0.20, 3, 0.3), NIGHT("e3-0.25", "c2-0.28", 0.18, 3.0), one("pen103", "pencil-0.72", 0.7, 0.50, 0.0),
    # a pencil has two ends
    NIGHT("c2-0.28", "w2-0.10", 0.16, 7.0), tune("c2-0.28", "w2-0.10", 0.24, 5, 0.2),
    # I rubbed him out
    NIGHT("w2-0.10", "hear1-0.45", 0.20, 4.0), ("rub103", "rubbed-0.20", "worked-0.30", 0.62, dict(ONE, fade=0.05)), one("blow103", "worked-0.12", 0.8, 0.50, 0.0), tune("worked+0.55", "see1-0.10", 0.16, 0, 0.3), low("see1-0.05", "hear1-0.45", 0.15, 0, 0.3),
    NIGHT("hear1-0.45", "got2+1.60", 0.12, 9.0), ("creak99", "hear1+0.25", "hear1+1.30", 0.34, ONE), one("ceil103", "got2+0.10", 1.50, 0.95, 0.0, fade=0.03),
    ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE),
    # I drew a dog
    NIGHT("f1-0.10", "f2-0.25", 0.18, 0.0), ("draw103", "drew-0.18", "hardest-0.32", 0.64, dict(ONE, fade=0.05)), low("hardest-0.20", "away1+0.05", 0.17, 1, 0.3), one("yap103", "away1+0.34", 0.9, 0.66, 0.0), one("rip103", "away1+0.95", 0.7, 0.56, 0.0, fade=0.1),
    # nobody ever crawled so fast
    ("dog103", "f2-0.25", "f3-0.22", 0.36, dict(loop=False, start=0.0, fade=0.12, fadein=0.005)), NIGHT("f2-0.25", "g1-0.25", 0.16, 2.0),
    # just one problem
    low("problem+0.20", "cant-0.30", 0.12, 2, 0.3), one("yap103", "dogs+0.42", 0.9, 0.52, 0.0),
    # this morning
    MORN("g1-0.30", "end-0.70", 0.34, 0.0, fade=0.5), tune("g1-0.10", "m1-0.20", 0.13, 0, 0.3), low("lawn2-0.15", "end-0.72", 0.17, 1, 0.1), one("scrape103", "m1_e+0.64", 1.9, 0.66, 0.0, fade=0.3),
    NIGHT("end-0.70", "end", 0.26, 11.0, fadein=0.3),
]
SOUND = dict(drone=[("0", 0.0), ("crawl1-0.3", 0.07), ("b1", 0.03), ("spot1", 0.06), ("knees", 0.09), ("b2", 0.06), ("teeth-0.9", 0.0), ("apple", 0.09), ("c1", 0.10), ("w1", 0.04), ("nobody1", 0.08), ("back2", 0.04), ("empty1", 0.09), ("got1", 0.14), ("rw1", 0.0), ("e1", 0.05),
                    ("hours", 0.03), ("finger", 0.08), ("e2", 0.04), ("e3", 0.12), ("pencil", 0.06), ("c2", 0.10), ("w2", 0.03), ("worked", 0.0), ("see1", 0.06), ("hear1", 0.12), ("got2", 0.14), ("rw2", 0.0), ("f1", 0.03), ("hardest", 0.09), ("f2-0.3", 0.0), ("problem", 0.05), ("g1", 0.0), ("lawn2", 0.10), ("end", 0.05)],
             booms=[("open1", 0.24), ("e3-0.23", 0.26), ("hear1", 0.14), ("m1_e+0.64", 0.26)], heart=[("c1", "w1-0.10"), ("c2", "w2-0.10")], sting=[])
EP = dict(
    slug="lawn", look="mezzotint", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=CHOICES,
    gap=0.66,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="There's a picture of our house in the hall. ... And somebody is crawling across the lawn.", pre=0.40, post=0.50, marks={"pict1": "picture", "house1": "house", "hall1": "hall", "crawl1": "crawling", "lawn1": "lawn"}),
        dict(id="b1", text="He wasn't there on Monday. ... On Tuesday, there was a spot by the gate. ... On Wednesday, the spot had knees.", post=0.50, marks={"monday": "Monday", "tuesday": "Tuesday", "spot1": "spot", "gate1": "gate", "wednesday": "Wednesday", "knees": "knees"}),
        dict(id="b2", text="He only moves when nobody's looking. ... I went to brush my teeth. ... When I came back, he was past the apple tree.", post=0.55, marks={"only1": "only", "looking1": "looking", "teeth": "teeth", "back1": "back", "apple": "apple"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="I turned it to the wall. ... So now nobody was looking. ... When I turned it back, the lawn was empty. ... And our front door was open.", pre=0.10, post=0.45, marks={"turned1": "turned", "wall1": "wall", "nobody1": "nobody", "back2": "back", "empty1": "empty", "door1": "door", "open1": "open"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="I kept looking. ... For two whole hours, he didn't move a finger.", post=0.75, marks={"kept": "kept", "hours": "hours", "finger": "finger"}),
        dict(id="e2", text="Then I sneezed.", post=1.30, marks={"sneezed": "sneezed"}),
        dict(id="e3", text="He was at the door. ... And all I had was a pencil.", post=0.40, marks={"atdoor": "door", "pencil": "pencil"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", gain=1.35, text="I rubbed him out. ... And it worked. ... I can't see him anymore. ... I can only hear him.", pre=0.10, post=0.70, marks={"rubbed": "rubbed", "worked": "worked", "see1": "see", "hear1": "hear"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="f1", text="I drew a dog. ... And then I did the hardest part. ... I looked away.", post=0.95, marks={"drew": "drew", "dog1": "dog", "hardest": "hardest", "away1": "away"}),
        dict(id="f2", text="When I looked back, he was at the gate. ... I've never seen anybody crawl so fast.", post=0.55, marks={"back3": "back", "gate2": "gate", "never1": "never", "fast": "fast"}),
        dict(id="f3", text="There's just one problem. ... I can't draw dogs.", post=0.75, marks={"problem": "problem", "cant": "can't", "dogs": "dogs"}),
        dict(id="g1", text="This morning, the lawn in the picture was empty.", post=0.65, marks={"morning": "morning", "empty2": "empty"}),
        dict(id="m1", voice="mom103", text="Honey? ... What is that on our lawn?", post=2.60, marks={"honey": "Honey", "what1": "What", "lawn2": "lawn"}),
        dict(id="tip", hold=0.08),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

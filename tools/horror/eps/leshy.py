"""Nightmare Minutes EP35, decision: You've Passed This Tree Three Times (the Leshy). No gore, nobody is hurt.
Folklore (docs/horror/SLATE.md, story 35): the Leshy, lord of the forest in the old Slavic stories: he leads people in circles, he can look like
anybody and be as tall as the trees, his shoes are on the wrong feet, and clothes turned inside out are the way out. The scarf, the brother's
voice, the two men at the fire and the ending are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

FX, VX, LANE = 120.0, 240.0, 15.0                               # as in bor.py
BRO = (-4.6, 14.6)                                              # where your brother waves


def trail(y):
    return 0.42 * math.sin((y - 3.0) * 0.16) - 0.18


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(t, *keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t < b:
            u = (t - a) / (b - a)
            return x + (y - x) * u * u * (3 - 2 * u)
    return keys[-1][1]


SHOTS = (("0", "a2-0.25", "hook", "gold"), ("a2-0.25", "straight-0.45", "tie", "gold"), ("straight-0.45", "again-0.20", "walk", "gold"), ("again-0.20", "a3-0.30", "again", "gold"), ("a3-0.30", "somebody-0.40", "ring", "gold"),
         ("somebody-0.40", "a4-0.25", "legs", "gold"), ("a4-0.25", "but-0.25", "any", "gold"), ("but-0.25", "v1-0.20", "shoes", "gold"), ("v1-0.20", "w1-0.10", "ask1", "gold"),
         ("w1-0.10", "back-0.30", "follow", "late"), ("back-0.30", "yours-0.30", "tree2", "late"), ("yours-0.30", "v2-0.25", "olds", "late"), ("v2-0.25", "rw1", "up", "late"),
         ("rw1", "inside-0.70", "ask1", "gold"), ("inside-0.70", "now-0.30", "turn", "gold"), ("now-0.30", "b2-0.30", "pass", "gold"), ("b2-0.30", "both-0.30", "open", "fire"), ("both-0.30", "b3-0.25", "say", "fire"), ("b3-0.25", "w2-0.10", "ask2", "fire"),
         ("w2-0.10", "step-0.35", "heel", "late"), ("step-0.35", "got2-0.04", "grow", "late"), ("got2-0.04", "rw2", "bend", "late"),
         ("rw2", "shoes2-0.45", "ask2", "fire"), ("shoes2-0.45", "there-0.45", "right", "late"), ("there-0.45", "d2-0.30", "village", "blue"), ("d2-0.30", "d3-0.35", "unturn", "blue"), ("d3-0.35", "end+9", "last", "gold"))
# low sky, high sky, strength, mist, sun strength, sun colour, exposure
LIGHT = dict(gold=((1.00, 0.70, 0.34), (0.36, 0.46, 0.44), 0.62, (0.52, 0.40, 0.19), 8.5, (1.0, 0.66, 0.30), 0.10),
             late=((0.46, 0.30, 0.30), (0.090, 0.130, 0.190), 0.62, (0.155, 0.135, 0.165), 2.4, (1.0, 0.44, 0.22), 0.55),
             fire=((0.105, 0.120, 0.165), (0.030, 0.046, 0.075), 0.80, (0.034, 0.045, 0.062), 0.5, (0.50, 0.66, 1.0), 0.55),
             blue=((0.62, 0.34, 0.26), (0.050, 0.095, 0.205), 0.62, (0.070, 0.090, 0.145), 1.3, (0.70, 0.74, 1.0), 0.45))
SUN = dict(hook=(0.55, -0.74, -0.40), tie=(0.62, -0.60, -0.42), walk=(0.60, -0.70, -0.40), again=(0.55, -0.74, -0.40), ring=(0.62, -0.50, -0.55), legs=(0.70, -0.62, -0.34), any=(0.66, -0.55, -0.42), shoes=(0.80, -0.30, -0.50), ask1=(0.55, -0.74, -0.40),
           follow=(0.55, -0.74, -0.30), tree2=(0.60, -0.70, -0.30), olds=(0.70, -0.55, -0.34), up=(0.50, -0.70, -0.35), turn=(0.55, -0.60, -0.55), open=(0.3, 0.4, -0.8), say=(0.3, 0.4, -0.8), ask2=(0.3, 0.4, -0.8), heel=(0.60, -0.68, -0.32), grow=(0.55, -0.74, -0.30),
           bend=(0.50, -0.60, -0.40), right=(0.60, 0.50, -0.40), village=(0.4, -0.6, -0.5), unturn=(0.4, -0.6, -0.5), last=(0.55, -0.74, -0.40))
SUN["pass"] = (0.62, -0.66, -0.36)
RAYS = dict(gold=0.10, late=0.045, fire=0.0, blue=0.0)
HERE_A = ("hook", "tie", "walk", "again", "ring", "legs", "any", "shoes", "ask1", "follow", "tree2", "olds", "up", "turn", "pass", "heel", "grow", "bend", "right", "last")


def shot(T, t):
    return next(((n, T(a), T(b), k) for a, b, n, k in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import bor as W
    import nstage
    import timber as TI
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 400
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = W.mats()
    st.sets = W.wood(random.Random(11), m, sc)
    st.scarf = W.tied("b_scarfo", m, W.stub(0.36), W.STUB, 0.040, "scarf", w=0.17, L=(0.56, 0.43), band=(24, 25, 27, 28), seed=5)
    st.others = W.others(m)
    st.prints = W.prints(m)
    st.him = W.Woodsman(m, "him", 1.12, True, pants="legbark", hair="bearded", skin="old_", hairs=12000)
    st.left = W.Woodsman(m, "left", 1.12, True)
    st.right = W.Woodsman(m, "right", 1.12, False)
    st.left.shadowless()
    st.bro = W.Woodsman(m, "bro", 1.10, True, coat="jacket", pants="pants2", hat="toque", hatm="knitg", hair="brown", beard=0.5, hairs=3000)
    st.you = W.Woodsman(m, "you", 1.10, False, coat="lining", pants="pants2", hat="toque", hatm="knitg", hair="brown", beard=0.5, hairs=3000)
    st.arm = [W.Sleeve(m, "armL", -1), W.Sleeve(m, "armR", 1)]
    st.fire = W.Fire(m, 9, sc)
    rng = random.Random(9)
    st.rays = W.Rays([(rng.uniform(-9, 7), rng.uniform(-2, 34), rng.choice((0.10, 0.16, 0.28, 0.45))) for _ in range(46)])
    st.fall = TI.Fall(dict(m, gold=m["litter"]), 90)
    st.motes = W.E.Specks("b_motes", 150, V_mote(W), 0.0030, 8, 1.0)
    st.mist = TI.Mist(random.Random(2), [(0.5, 11.0, 7, 1.6, 0.22), (-4.0, 17.5, 9, 2.4, 0.26), (4.5, 24.0, 9, 3.0, 0.26), (0.0, 40.0, 14, 5.0, 0.30), (-9.0, 9.0, 6, 1.8, 0.22), (FX, 10.0, 7, 1.8, 0.16), (FX + 3, 16.0, 9, 2.6, 0.20), (FX - 5, 14.0, 7, 2.2, 0.20),
                                             (VX - 6, 23.0, 14, 1.8, 0.16), (VX + 14, 36.0, 20, 3.0, 0.22), (VX - 16, 52.0, 30, 5.0, 0.30)])
    st.area = [_lamp(sc, f"fill{k}") for k in range(4)]
    for q in bpy.data.materials:                                # what glows is not a lamp
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    st.was = None
    return sc


def V_mote(W):
    return W.V.emit("b_mote", (1.0, 0.80, 0.46), 2.2)[0]


def _lamp(sc, name):
    import bpy
    o = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
    o.visible_camera = o.visible_glossy = False
    sc.collection.objects.link(o)
    return o


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


WARM, COOL, GREEN = (1.0, 0.78, 0.52), (0.60, 0.74, 1.0), (0.72, 1.0, 0.66)
STEP = 1.0361                                                   # how far one stride carries him, in his own size


def growth(T, t):
    """The man you follow: (size, strides, y) at this moment. Every step makes him a little taller."""
    t0, t1 = T("step-0.35"), T("got2-0.04")
    k, ph, y, dt = 1.12, 0.05, 20.6, 0.02
    s = t0
    while s < min(t, t1):
        u = (s - t0) / (t1 - t0)
        stairs = u * 7
        g = (math.floor(stairs) + ease(stairs % 1.0, 0.15, 0.85)) / 7   # he grows while the foot is in the air
        k = 1.12 * (7.6 / 1.12) ** (g ** 1.15)
        r = 0.88 - 0.50 * u
        ph += r * dt
        y += STEP * k * r * dt * (1.0 if k < 3 else 0.86)
        s += dt
    return k, ph, y


def animate(st, f):
    import birch as BI
    import bor as W
    from mathutils import Matrix, Vector as V3
    import numpy as np
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1, lk = shot(T, t)
    cam = f["cam"].translation
    B = W.TI.B
    # ---- which place, which light
    place = "a" if w in HERE_A else "b" if w in ("open", "say", "ask2") else "v"
    if st.was != place:
        for k, obs in st.sets.items():
            for o in obs:
                if o.name.startswith("b_berry") and not o.name.endswith("_one") and "_one" not in o.name:
                    o.hide_viewport = o.hide_render = k != place
                elif o.instance_type == "NONE":
                    o.hide_render = k != place
        st.was = place
    lo, hi, k, mi, se, scol, ex = LIGHT[lk]
    st.sky(lo, hi, k), BI.mist(tuple(q * 0.30 for q in mi) if w == "ring" else tuple(q * 0.5 for q in mi) if w in ("up", "bend") else mi)
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = se, scol, 0.016
    st.sun.matrix_world = V3(SUN[w]).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = ex
    st.rays.set(SUN[w], cam, tuple(min(1.0, q * 1.15) for q in scol), 0.0 if w in ("tie", "turn", "shoes", "ring", "up", "bend") else RAYS[lk])
    st.mist.set(t, cam, tuple(min(1.0, q * 1.35) for q in mi), 0.0 if w in ("ring", "up", "bend") else 0.8)
    st.fall.set(t, cam, 0.5 if place == "a" and lk == "gold" else 0.0)
    r = getattr(st, "_mr", None)
    if r is None:
        r = st._mr = np.random.default_rng(4).random((150, 6))
    if lk == "gold":
        P = np.stack([cam.x + (r[:, 0] - 0.5) * 4.4 + 0.10 * np.sin(t * (0.3 + r[:, 3]) + 6 * r[:, 4]), cam.y + 0.7 + r[:, 1] * 5.0, cam.z - 1.3 + r[:, 2] * 3.0 + 0.10 * np.sin(t * (0.2 + 0.5 * r[:, 4]) + 6 * r[:, 5])], 1)
        st.motes.set(P, 0.0)
    else:
        st.motes.set(None)
    for a in st.area:
        a.data.energy = 0
    for g in (st.him, st.left, st.right, st.bro, st.you):
        g.hide()
    for a in st.arm:
        a.place()
    st.fire.set([], t, cam)
    scarf = w in ("hook", "tie", "again", "ring", "ask1", "tree2", "olds", "up", "last", "legs", "pass", "turn")
    st.scarf.show(scarf)
    for o in st.others:
        o.show(w in ("tree2", "olds", "up"))
    for o in st.prints:
        o.hide_render = o.hide_viewport = w != "ring"
    if scarf:
        st.scarf.set(t, 0.16 if w not in ("again",) else 0.16 + 0.5 * math.exp(-1.6 * (t - t0)))
    at = lambda x, y, h=0.0, z=0.0: tr((x, y, z)) @ rot(h, 4, "Z")    # noqa: E731
    br = 0.004 * S(t * 1.6)
    blink = lambda *ks: min([1.0] + [abs(t - T(a)) / 0.09 for a in ks])    # noqa: E731
    L = lambda *p: f["cam"] @ V3(p)    # noqa: E731 - a place seen from the camera: right, up, towards you
    LV = lambda *p: f["cam"].to_3x3() @ V3(p)    # noqa: E731

    def giant(x, y, h, ph, k=9.0, **kw):
        st.him.k = k
        st.him.stride(at(x, y, h), ph, **kw)

    def stand(x, y, h=PI / 2, k=12.5):
        st.him.k = k
        st.him.pose(at(x, y, h), feet=((-0.085, 0.10, 0, 0), (0.085, -0.10, 0, 0)))

    def sleeves(q, grab=True):
        """The left arm lies across the picture, the right hand takes the edge of the cloth and pulls it to the elbow."""
        fd = V3((0.86, 0.36, -0.36)).normalized()
        wr = V3((0.085, -0.010 + 0.004 * S(t * 2.1), -0.50))
        a = st.arm[0]
        a.h.set([0.30, 0.34, 0.40, 0.46], 0.25)
        a.place(B.grip(f["cam"] @ wr, LV(*fd), LV(-0.28, -0.90, -0.33)))
        a.turn(q)
        p = wr - fd * (a.edge(q) - 0.012)
        b = st.arm[1]
        fd2 = V3((-0.70, 0.42, -0.50)).normalized()
        p2 = p + V3((0.010, 0.046, 0.010)) - fd2 * 0.118
        b.h.set([0.52, 0.58, 0.64, 0.70], 0.62)
        b.place(B.grip(f["cam"] @ p2, LV(*fd2), LV(-0.45, -0.72, -0.10)))
        b.turn(0.0)
    # ---- shot by shot
    if w in ("hook", "again", "last"):
        stand(-3.9, LANE + 4.4)                                  # look between the trunks: two of them are not trees
        fill(st, 0, (-1.6, 0.2, 2.2), (0.1, 3.0, 1.5), 1.2, 60, WARM)
        if w == "last":
            q = ease(t, T("front-0.20"), T("tree3-0.15"))
            if q < 0.999:
                for i, a in enumerate(st.arm):
                    s = (-1, 1)[i]
                    a.h.set([0.30, 0.34, 0.38, 0.42], 0.25)
                    a.place(B.grip(L(s * 0.11, -0.12 - 0.45 * q, -0.46 + 0.1 * q), LV(-s * 0.36, 0.62, -0.62), LV(-s * 0.5, -0.7, 0.2)))
                    a.turn(0.0)
            fill(st, 1, L(-0.4, 0.5, 0.3), L(0, -0.1, -0.5), 0.6, 3.0, WARM)
    elif w == "tie":
        q = ease(t, T("tied-0.05"), T("tied+0.55"))
        sh = 0.010 * S(16 * t) * (1 - q)
        k0 = st.scarf.k
        hp = [k0 + V3((-0.085 - 0.075 * q, -0.09 - 0.03 * q, -0.065 - 0.015 * q + sh)), k0 + V3((0.085 + 0.075 * q, -0.09 - 0.03 * q, -0.065 - 0.015 * q - sh))]
        st.scarf.set(t, 0.05, pull=(hp[1], hp[0]) if st.scarf.side[0].x > 0 else (hp[0], hp[1]))
        for i, a in enumerate(st.arm):
            s = (-1, 1)[i]
            fd = V3((-s * 0.62, 0.40, 0.68)).normalized()
            a.h.set([0.72, 0.77, 0.82, 0.86], 0.66)
            a.place(B.grip(hp[i] - fd * 0.080 + V3((s * 0.006, -0.040, 0.0)), fd, V3((-s * 0.10, 0.92, -0.45))))
            a.turn(0.0)
        fill(st, 0, (-0.9, 1.7, 2.1), (0.05, 2.95, 1.55), 0.7, 22, WARM)
    elif w == "ring":
        fill(st, 0, (-3.0, 1.0, 8.4), (-2.5, 3.0, 0.0), 4.0, 420, WARM)
    elif w == "legs":
        q = ease(t, T("owns-0.10"), T("a4-0.25"))
        ph = 0.30 + 0.46 * q
        giant(-3.6 + STEP * 9.0 * 0.46 * q, LANE + 0.4, PI / 2, ph)
        fill(st, 0, (-3.0, 5.0, 3.0), (-1.0, 15.0, 2.0), 3.0, 260, WARM)
    elif w in ("any", "shoes"):
        y = 7.7
        st.him.k = 1.12
        tl = 0.10 * ease(t, T("sound"), T("sound+0.5"))
        st.him.pose(at(trail(y), y, 0.0), nod=0.10 - 0.04 * tl, tilt=1.6 * tl, turn=0.0, feet=((-0.092, 0.0, 0.0, 0.0), (0.092, 0.0, 0.0, 0.0)), lean=br)
        st.him.look(yaw=0, pitch=0, lids=blink("look+0.7", "sound+0.4"), mouth=0.75)
        x = trail(y)
        if w == "any":
            fill(st, 0, (x - 1.4, y - 2.6, 2.0), (x, y, 1.45), 0.7, 105, WARM)
        else:
            fill(st, 0, (x - 0.9, y - 1.3, 0.9), (x, y - 0.1, 0.05), 0.5, 13, WARM), fill(st, 1, (x + 0.9, y + 0.3, 0.7), (x, y, 0.1), 0.4, 6, WARM)
    elif w == "ask1":
        g = st.bro
        q = 0.32 * S(t * 7.5) * (1.0 if not T("c1") + 0.1 < t < T("c1_e") - 0.1 else 1.0)
        M = at(BRO[0], BRO[1], 0.30, W.height(*BRO))
        g.pose(M, lean=0.01)
        sh = g.shoulder(g.T, 0)
        g.pose(M, lean=0.01, hands=(B.grip(sh + V3((-0.24 + 0.22 * q, -0.10, 0.46 - 0.05 * abs(q))), V3((-0.05 + 0.6 * q, -0.05, 1)), V3((0, -1, 0))), None))
        fill(st, 0, (-1.6, 0.6, 2.3), (0.1, 3.0, 1.5), 1.2, 50, WARM), fill(st, 1, (BRO[0] + 1.6, BRO[1] - 3.0, 2.2), (BRO[0], BRO[1], 1.0), 1.0, 90, WARM)
    elif w == "follow":
        s = 1.75 * (t - t0)
        x0, y0, x1, y1 = -2.2, 7.4, -4.9, 15.8
        ln = math.hypot(x1 - x0, y1 - y0)
        u = min(1.0, s / ln)
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        st.bro.walk(at(x, y, PI + math.atan2(-(x1 - x0), y1 - y0) * 1.0, W.height(x, y)), s, nod=0.02)
        fill(st, 0, (cam.x - 0.5, cam.y, 2.4), (x, y, 1.0), 1.0, 60, COOL)
    elif w in ("tree2", "olds"):
        fill(st, 0, (-1.5, 0.4, 2.6), (0.1, 3.0, 2.0), 1.0, 60, COOL), fill(st, 1, (1.9, 1.6, 1.4), (0.3, 3.0, 2.0), 0.8, 26, WARM)
        if w == "tree2":
            stand(-3.9, LANE + 4.4)
        for o in st.others[::3]:
            o.set(t, 0.10)
    elif w == "up":
        e = ease(t, T("v2+0.15"), T("got1+0.10"))
        d = ease(t, T("got1-0.05"), T("rw1"))
        st.him.k = 9.0
        lean, nod = 0.62 + 0.62 * e, 0.40 - 0.42 * e
        M = at(-1.4, 9.6, 0.0)
        st.him.pose(M, lean=lean, nod=nod, turn=0.05 * S(t), feet=((-0.13, 0.03, 0, 0), (0.13, 0.03, 0, 0)))
        shs = [st.him.shoulder(st.him.T, i) for i in (0, 1)]
        hd = (B.grip(shs[0] + V3((-0.6, -0.2, -4.0)), V3((0.05, -0.1, -1)), V3((1, 0, 0.1))), B.grip(shs[1] + V3((1.0, 0.7, -3.6)), V3((-0.05, 0.1, -1)), V3((-1, 0, 0.1))))
        st.him.hands[1].set([0.10, 0.14, 0.18, 0.24], 0.10)
        st.him.pose(M, lean=lean, nod=nod, turn=0.05 * S(t), feet=((-0.13, 0.03, 0, 0), (0.13, 0.03, 0, 0)), hands=hd)
        st.him.look(yaw=0, pitch=0, lids=1.0, mouth=0.9 * d)
        fill(st, 0, (-1.8, 1.4, 4.2), (-1.4, 3.6, 9.0), 1.6, 150 * e, COOL), fill(st, 1, (1.8, 1.0, 5.0), (-1.2, 3.6, 9.0), 1.2, 60 * e, WARM)
    elif w in ("turn", "unturn"):
        if w == "turn":
            q = ease(t, T("inside-0.45"), T("old+0.35"))
        else:
            q = 1.0 - ease(t, T("so-0.05"), T("backr+0.45"))
        sleeves(q)
        fill(st, 0, L(-0.5, 0.7, 0.2), L(0.0, 0.0, -0.5), 0.6, 5.0 if w == "turn" else 3.4, WARM if w == "turn" else COOL), fill(st, 1, L(0.7, 0.3, -0.3), L(0.0, 0.0, -0.5), 0.4, 2.2, WARM)
    elif w == "pass":
        s = 1.05 * (t - t0)
        y = 7.0 + s
        st.you.walk(at(trail(y), y, PI), s, nod=0.05)
        q = ease(t, t0 + 0.5, t1 + 0.2)
        giant(-8.2 + STEP * 9.0 * 1.35 * q, LANE + 1.0, PI / 2, 0.10 + 1.35 * q)
        fill(st, 0, (-1.4, 4.0, 2.4), (0.0, 9.0, 1.1), 1.2, 90, WARM), fill(st, 1, (-3.0, 7.0, 3.0), (-1.0, 16.0, 2.0), 3.0, 260, WARM)
    elif place == "b":
        n = [(0.0, 0.0, 1.15, 1.0), (-0.10, 0.05, 0.95, 1.0), (0.11, 0.03, 0.90, 1.0), (0.03, -0.10, 0.80, 1.0), (-0.05, 0.12, 0.78, 1.0), (0.16, -0.05, 0.62, 1.0), (-0.17, -0.03, 0.60, 1.0)]
        st.fire.set([(FX + x * 0.86, 3.84 + y * 0.86, 0.10, 0.84 * s, on) for x, y, s, on in n], t, cam, 5.0)
        up = ease(t, T("way-0.35"), T("way+0.10"))
        dn = 0.0
        for g, s in ((st.left, -1), (st.right, 1)):
            M = at(FX + s * 0.565, 4.50, -s * 0.10)
            nd = 0.03 + 0.03 * S(t * 1.3)                        # both of them nod at the same time
            kw = dict(lean=br, nod=nd, turn=s * 0.10 * up, feet=((-0.092, 0.0, 0.0, 0.0), (0.092, 0.0, 0.0, 0.0)))
            g.pose(M, **kw)
            i = 0 if s < 0 else 1
            sh = g.shoulder(g.T, i)
            rest, pt = sh + V3((s * 0.07, -0.03, -0.55)), sh + V3((s * 0.36, -0.30, -0.10))
            hp = rest.lerp(pt, up) + V3((0, -0.16, 0)) * S(PI * up)
            fd = (V3((s * 0.1, -0.1, -1)) * (1 - up) + V3((s * 1.0, -0.62, 0.05)) * up).normalized()
            h = B.grip(hp, fd, V3((0.0, -0.5, -0.8)) * up + V3((-s, 0.15, 0)) * (1 - up))
            g.hands[i].set([0.18 - 0.16 * up, 0.22 + 0.62 * up, 0.28 + 0.62 * up, 0.34 + 0.60 * up], 0.25 + 0.4 * up)
            g.pose(M, hands=(h, None) if i == 0 else (None, h), **kw)
            g.look(yaw=0, pitch=0, lids=blink("two+0.5", "both+0.3", "b3+0.6"), mouth=0.75)
        fill(st, 0, (FX, 1.2, 1.5), (FX, 4.4, 0.6), 1.2, 46, WARM), fill(st, 3, (FX, 2.3, 0.75), (FX, 4.3, 0.05), 0.8, 13, WARM), fill(st, 1, (FX - 3.0, 6.5, 3.4), (FX - 0.7, 4.3, 1.2), 1.0, 60, COOL), fill(st, 2, (FX + 3.0, 6.5, 3.4), (FX + 0.7, 4.3, 1.2), 1.0, 60, COOL)
    elif w == "heel":
        s = 1.05 * (t - t0)
        y = 24.0 + s
        st.him.k = 1.12
        st.him.walk(at(trail(y), y, PI), s)
        fill(st, 0, (cam.x - 0.6, cam.y, 1.3), (trail(y), y, 0.1), 0.7, 20, COOL)
    elif w == "grow":
        k, ph, y = growth(T, t)
        giant(trail(20.6) * 0.5, y, PI, ph, k)
        fill(st, 0, (cam.x - 1.4, cam.y + 0.4, 3.0), (0.0, y, 0.9 * k), 1.5, 90 * k, COOL)
    elif w == "bend":
        k, ph, y = growth(T, T("got2-0.05"))
        e = ease(t, T("got2-0.04"), T("got2+0.95"))
        st.him.k = k
        lean = 0.75 + 0.62 * e
        x = trail(20.6) * 0.5
        kw = dict(lean=lean, drop=0.10 + 0.17 * e, nod=0.42 - 0.66 * e, turn=-0.05 + 0.05 * e, feet=((-0.17, 0.10, 0, 0), (0.17, 0.10, 0, 0)), knees=(0.35, 0.35))
        M = at(x, y, 0.0)
        st.him.pose(M, **kw)
        shs = [st.him.shoulder(st.him.T, i) for i in (0, 1)]
        kn = [V3((x + s * 1.35, y - 2.2, 3.1)) for s in (-1, 1)]
        st.him.pose(M, hands=[B.grip(kn[i], V3((0.1 * (1 - 2 * i), -0.55, -0.8)), V3((0, 0.6, -0.6))) for i in (0, 1)], **kw)
        st.him.look(yaw=0, pitch=0, lids=1.0, mouth=0.9 * ease(t, T("got2+0.55"), T("got2+1.25")))
        fill(st, 0, (cam.x - 1.6, cam.y + 1.2, 2.4), (x, cam.y + 6.0, 5.0), 1.4, 110, COOL), fill(st, 1, (cam.x + 1.8, cam.y + 1.6, 1.6), (x, cam.y + 6.0, 5.0), 1.0, 45, WARM)
    elif w == "right":
        s = 1.05 * (t - t0)
        y = 27.0 - s
        st.right.walk(at(trail(y), y, 0.0), s)
        fill(st, 0, (trail(y) - 0.8, cam.y + 0.2, 1.2), (trail(y), y, 0.1), 0.7, 34, WARM)
    elif w == "village":
        g = st.right
        s = min(1.6, 0.9 * (t - t0))
        g.walk(at(VX + 0.62, 5.6 + s, PI, W.edge(0.62, 5.6 + s) + 0.02), s, nod=0.0)
        fill(st, 0, (VX - 0.8, 3.0, 2.6), (VX + 0.6, 7.0, 1.2), 1.0, 40, COOL)


def focus(st, f):
    from mathutils import Vector
    import bor as W
    T, t = st.T, f["t"]
    w, t0, t1, _ = shot(T, t)
    c = f["cam"].translation
    y = growth(T, t)[2] if w == "grow" else 0.0
    P = {"hook": (0.05, 2.95, 1.55), "tie": (0.05, 2.80, 1.5), "walk": (0.0, c.y + 5.0, 1.0), "again": (0.05, 2.95, 1.55), "ring": (-2.0, 3.0, 0.0), "legs": (-1.0, 15.0, 1.6), "any": (trail(7.7), 7.6, 1.6), "shoes": (trail(7.7), 7.55, 0.05),
         "ask1": (-0.4, 4.6, 1.5), "follow": (c.x - 1.4, c.y + 4.6, 1.2), "tree2": (0.05, 2.95, 1.55), "olds": (0.25, 2.8, c.z + 0.1), "up": (-1.4, 3.4, 9.2), "turn": f["cam"] @ Vector((0.0, 0.0, -0.50)), "unturn": f["cam"] @ Vector((0.0, 0.0, -0.50)),
         "pass": (0.0, 9.5, 1.1), "open": (FX, 4.3, 1.2), "say": (FX, 4.3, 1.5), "ask2": (FX, 4.3, 0.8), "heel": (trail(24.5), 24.0 + 1.05 * (t - t0), 0.1), "grow": (0.0, y, 1.5), "bend": (0.0, 26.0, 5.0), "right": (trail(26), 26.9 - 1.05 * (t - t0), 0.05),
         "village": (VX + 0.6, 12.0, 1.0), "last": (0.05, 2.95, 1.55)}[w]
    if w == "last" and t < T("front+0.1"):
        P = f["cam"] @ Vector((0.0, -0.10, -0.55))
    return max(0.15, (Vector(P) - c).length)


def movers(st):
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    return dict(him=st.him.parts(), left=st.left.parts(), right=st.right.parts(), bro=st.bro.parts(), you=st.you.parts(), armL=[o for o in fam(st.arm[0].h.root) if o.type == "MESH"], armR=[o for o in fam(st.arm[1].h.root) if o.type == "MESH"]), \
        ("b_mist", "b_ray", "b_motes", "t_fall", "b_mossy", "b_tall", "b_berry", "b_fernm", "b_litterm", "b_cones", "f_", "b_scarfo", "l_beard", "b_print")


HOOK = look((-0.44, -1.95, 1.56), (0.02, 3.0, 1.50), 30)
ASK1 = look((-0.12, 0.35, 1.60), (-0.62, 5.0, 1.62), 25)
ASK2 = look((FX, 1.20, 1.52), (FX, 4.42, 0.585), 29)
CAMERA = [
    (0, *HOOK), ("three-0.10", *look((-0.36, -0.55, 1.57), (0.04, 3.0, 1.53), 32)), ("a2-0.25", *look((-0.33, -0.05, 1.57), (0.05, 3.0, 1.54), 33)),
    ("a2-0.25", *look((-0.04, 2.02, 1.72), (0.05, 2.95, 1.50), 30, "cut")), ("straight-0.45", *look((-0.03, 2.10, 1.69), (0.05, 2.95, 1.49), 31)),
    ("straight-0.45", *look((trail(3.6), 3.6, 1.60), (trail(10.0), 10.0, 1.15), 25, "cut")), ("again-0.20", *look((trail(8.2), 8.2, 1.62), (trail(14.0), 14.0, 1.25), 25)),
    ("again-0.20", *look((-0.40, -0.90, 1.58), (0.06, 3.0, 1.53), 33, "cut")), ("a3-0.30", *look((-0.28, 0.75, 1.58), (0.08, 3.0, 1.55), 33)),
    ("a3-0.30", *look((-2.15, 2.35, 8.9), (-2.15, 3.05, 0.0), 23, "cut")), ("somebody-0.40", *look((-2.05, 2.40, 8.2), (-2.05, 3.05, 0.0), 23)),
    ("somebody-0.40", *look((-0.30, 0.9, 1.60), (-1.75, 15.0, 3.2), 34, "cut")), ("owns", *look((-0.34, 1.2, 1.60), (-1.55, 15.0, 3.0), 35)), ("a4-0.25", *look((-0.30, 1.45, 1.60), (-0.35, 15.0, 3.0), 35)),
    ("a4-0.25", *look((trail(7.7) + 0.32, 4.35, 1.42), (trail(7.7), 7.7, 1.22), 34, "cut")), ("but-0.25", *look((trail(7.7) + 0.20, 5.05, 1.46), (trail(7.7), 7.7, 1.36), 36)),
    ("but-0.25", *look((trail(7.7) + 0.20, 6.45, 0.80), (trail(7.7), 7.58, 0.16), 38, "cut")), ("v1-0.20", *look((trail(7.7) + 0.10, 6.62, 0.72), (trail(7.7), 7.60, 0.10), 42)),
    ("v1-0.20", *ASK1, "cut"), ("c1", *ASK1), ("w1-0.10", *ASK1),
    ("w1-0.10", *look((-0.9, 3.9, 1.58), (-3.1, 11.0, 1.15), 27, "cut")), ("back-0.30", *look((-2.7, 9.0, 1.62), (-4.8, 16.0, 1.20), 27)),
    ("back-0.30", *look((-0.40, -1.10, 1.58), (0.08, 3.0, 1.75), 30, "cut")), ("yours-0.30", *look((-0.32, 0.45, 1.58), (0.10, 3.0, 1.85), 30)),
    ("yours-0.30", *look((-0.72, 1.05, 1.62), (0.18, 3.05, 1.70), 30, "cut")), ("v2-0.25", *look((-0.60, 1.00, 1.82), (0.16, 3.05, 2.62), 29)),
    ("v2-0.25", *look((-0.60, 0.75, 1.62), (0.10, 3.10, 3.4), 27, "cut")), ("got1+0.05", *look((-0.70, 0.55, 1.62), (-1.25, 3.55, 8.4), 30)), ("rw1", *look((-0.72, 0.55, 1.66), (-1.30, 3.45, 8.5), 37)),
    ("rw1", "@c1", "cut"), ("b1-0.15", "@c1"), ("inside-0.70", *look((-0.12, 0.40, 1.60), (-0.50, 5.0, 1.45), 25)),
    ("inside-0.70", *look((-0.30, 0.30, 1.62), (-0.20, 1.60, 0.72), 24, "cut")), ("now-0.30", *look((-0.30, 0.42, 1.62), (-0.20, 1.72, 0.74), 25)),
    ("now-0.30", *look((-0.75, 3.15, 1.62), (-0.35, 12.0, 2.5), 27, "cut")), ("b2-0.30", *look((-0.62, 4.6, 1.60), (-0.15, 13.5, 2.7), 27)),
    ("b2-0.30", *look((FX + 0.15, -5.6, 1.62), (FX, 4.0, 1.05), 27, "cut")), ("both-0.30", *look((FX + 0.02, -1.3, 1.60), (FX, 4.2, 1.02), 28)),
    ("both-0.30", *look((FX, 2.02, 0.92), (FX, 4.42, 0.28), 27, "cut")), ("both+0.40", *look((FX, 1.98, 0.94), (FX, 4.42, 0.32), 27)), ("way+0.05", *look((FX, 1.40, 1.52), (FX, 4.42, 1.18), 27)), ("b3-0.25", *look((FX, 1.30, 1.54), (FX, 4.42, 1.16), 27)),
    ("b3-0.25", *ASK2, "cut"), ("c2", *ASK2), ("w2-0.10", *ASK2),
    ("w2-0.10", *look((trail(23.0) + 0.42, 22.70, 0.50), (trail(24.2), 24.2, 0.16), 34, "cut")), ("step-0.35", *look((trail(24.0) + 0.34, 24.6, 0.46), (trail(26.2), 26.2, 0.16), 34)),
    ("step-0.35", *look((-0.10, 17.6, 1.60), (0.0, 21.0, 1.25), 25, "cut")), ("gets-0.2", *look((0.02, 18.6, 1.60), (0.0, 24.0, 2.6), 24)), ("got2-0.04", *look((0.08, 19.8, 1.62), (0.0, 32.0, 7.4), 22)),
    ("got2-0.04", *look((0.05, 23.4, 1.62), (0.0, 25.95, 7.7), 24, "cut")), ("got2+0.45", *look((0.05, 23.4, 1.62), (0.0, 25.15, 5.8), 25)), ("got2+0.95", *look((0.05, 23.4, 1.62), (0.0, 24.8, 4.25), 26)), ("rw2", *look((0.05, 23.46, 1.64), (0.0, 24.8, 4.25), 31)),
    ("rw2", "@c2", "cut"), ("d1-0.15", "@c2"), ("shoes2-0.45", *look((FX + 0.14, 1.62, 1.45), (FX + 0.26, 4.42, 0.55), 30)),
    ("shoes2-0.45", *look((trail(25.4) + 0.30, 25.55, 0.42), (trail(27), 26.95, 0.16), 36, "cut")), ("there-0.45", *look((trail(22.7) + 0.24, 22.75, 0.44), (trail(24.5), 24.45, 0.18), 36)),
    ("there-0.45", *look((VX - 0.25, 1.6, 1.64), (VX + 0.2, 30.0, -1.0), 30, "cut")), ("d2-0.30", *look((VX - 0.22, 3.0, 1.64), (VX + 0.2, 32.0, -1.4), 31)),
    ("d2-0.30", *look((VX - 0.22, 4.6, 1.62), (VX - 0.12, 5.90, 0.72), 24, "cut")), ("d3-0.35", *look((VX - 0.22, 4.7, 1.62), (VX - 0.12, 6.0, 0.74), 25)),
    ("d3-0.35", *look((-0.44, -1.95, 1.56), (-0.30, -0.70, 0.62), 28, "cut")), ("front-0.10", *look((-0.44, -1.95, 1.56), (-0.30, -0.70, 0.66), 28)), ("tree3-0.05", *HOOK), ("end", *HOOK),
]

EP = dict(
    slug="leshy", look="bor", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    black=[("got1+1.60", "rw1"), ("got2+1.60", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.75", "rw2")],
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="FOLLOW HIS VOICE", b="TURN YOUR COAT INSIDE OUT", wrong="a", rewind="rw1", again="b1-0.15"),
             dict(id="c2", title="WHO DO YOU FOLLOW?", a="THE MAN ON THE LEFT", b="THE MAN ON THE RIGHT", wrong="a", rewind="rw2", again="d1-0.15")],
    pairs=[("armL", "armR"), ("left", "right")], sheets=((), (0, 0, 0)), trunks=(),
    mix=[
        # the wood itself: birds high up. They stop when he is near
        ("larch_day", 0, "somebody-0.45", 0.34, dict(fade=0.05, fadein=0.02)), ("larch_day", "a4-0.25", "sound-0.10", 0.22, dict(fade=0.5, fadein=0.3, start=3.0)), ("larch_day", "a5-0.10", "c1_e", 0.20, dict(fade=0.05, fadein=0.6, start=1.0)),
        ("larch_day", "b1-0.15", "now-0.30", 0.30, dict(fade=0.4, start=2.0)), ("hollow_night", "somebody-0.45", "a4-0.25", 0.24, dict(fade=0.3, fadein=0.05)), ("hollow_night", "c1_e", "got1", 0.30, dict(fade=0.05, fadein=0.05)), ("hollow_night", "now-0.30", "b2-0.30", 0.22, dict(fade=0.3, fadein=0.05)),
        # your own steps
        ("walk_leaves", 0, "a2-0.30", 0.34, dict(fade=0.3, fadein=0.02)), ("wool_coat", "a2-0.20", "tied+0.75", 0.44, dict(loop=False, fade=0.2, fadein=0.03)), ("walk_leaves", "straight-0.45", "again-0.25", 0.42, dict(fade=0.05, fadein=0.03)), ("walk_leaves", "again-0.15", "a3-0.50", 0.28, dict(fade=0.4, fadein=0.03, start=1.0)),
        ("twig_drum", "circles-0.60", "somebody-0.55", 0.24, dict(loop=False, fade=0.4, fadein=0.05, rate=0.80)),
        # one of the trees puts its foot down
        ("trunk_creak", "somebody-0.35", "leshy+0.20", 0.40, dict(loop=False, fade=0.4, fadein=0.1, rate=0.72)), ("trunk_creak", "owns-0.15", "a4-0.35", 0.50, dict(loop=False, fade=0.3, fadein=0.05, rate=0.62)), ("tall_steps", "owns+1.20", "a4-0.10", 0.62, dict(loop=False, fade=0.3, rate=0.66)),
        ("trunk_creak", "shoes-0.10", "wrong+0.8", 0.22, dict(loop=False, fade=0.3, rate=1.12)), ("whistle_far", "brother+0.35", "c1+2.6", 0.24, dict(loop=False, fade=0.4)),
        ("run_leaves", "w1-0.10", "back-0.35", 0.44, dict(fade=0.10, fadein=0.03)), ("breath_cold", "always-0.10", "back-0.40", 0.22, dict(loop=False, fade=0.3)), ("curtain_wind", "back-0.30", "v2-0.20", 0.30, dict(fade=0.10, fadein=0.2, rate=0.80)), ("comb_hair", "yours-0.30", "v2-0.30", 0.22, dict(loop=False, fade=0.3, rate=0.62)),
        ("trunk_creak", "v2-0.20", "got1+0.10", 0.46, dict(loop=False, fade=0.1, rate=0.66)), ("trunk_creak", "got1-0.02", "got1+1.62", 0.70, dict(loop=False, fade=0.03, rate=0.90, start=0.4)), ("breath_cold", "got1+0.15", "got1+1.62", 0.75, dict(loop=False, fade=0.03, rate=0.66)),
        # the coat, inside out
        ("wool_coat", "inside-0.65", "old+0.45", 0.52, dict(loop=False, fade=0.2, fadein=0.04)), ("walk_leaves", "now-0.25", "b2-0.35", 0.36, dict(fade=0.2, fadein=0.05)), ("tall_steps", "now+0.90", "b2-0.45", 0.34, dict(loop=False, fade=0.4, rate=0.62)), ("trunk_creak", "dont-0.10", "door", 0.28, dict(loop=False, fade=0.4, rate=0.60)),
        # the fire
        ("hearth", "b2-0.28", "c2_e", 0.48, dict(fade=0.05, fadein=0.10)), ("night_plains", "b2-0.28", "c2_e", 0.20, dict(fade=0.05, fadein=0.20)), ("walk_leaves", "b2-0.25", "two-0.2", 0.30, dict(fade=0.6, fadein=0.05, start=2.0)), ("cloth_tilt", "way-0.40", "way+0.35", 0.34, dict(loop=False, fade=0.1)),
        # the man on the left: his steps get slower and heavier
        ("walk_leaves", "c2_e", "step+0.30", 0.46, dict(fade=0.3, fadein=0.03)), ("tall_steps", "step+0.10", "got2-0.05", 0.60, dict(fade=0.05, fadein=0.5, rate=0.80)), ("trunk_creak", "takes", "got2+0.05", 0.46, dict(loop=False, fade=0.1, fadein=0.3, rate=0.64)),
        ("trunk_creak", "got2-0.02", "got2+1.62", 0.72, dict(loop=False, fade=0.03, rate=0.80, start=0.4)), ("breath_cold", "got2+0.25", "got2+1.62", 0.78, dict(loop=False, fade=0.03, rate=0.62)),
        ("hearth", "d1-0.15", "shoes2-0.45", 0.44, dict(fade=0.05, fadein=0.05, start=3.0)), ("night_plains", "d1-0.15", "d3-0.40", 0.24, dict(fade=0.05, fadein=0.05, start=4.0)), ("walk_leaves", "shoes2-0.45", "lights+0.40", 0.40, dict(fade=0.5, fadein=0.03, start=1.0)), ("dog_bark", "lights-0.60", "d2-0.30", 0.13, dict(loop=False, fade=0.3, lp=2200)),
        ("wool_coat", "so-0.10", "d3-0.40", 0.50, dict(loop=False, fade=0.05, fadein=0.05)),
        # and the birds are back, as if nothing had happened
        ("larch_day", "d3-0.35", "end", 0.36, dict(fade=0.02, fadein=0.02)), ("walk_leaves", "scarf3+0.70", "end", 0.28, dict(fade=0.05, fadein=0.3)),
    ],
    sound=dict(drone=[(0, 0.55), ("three", 0.80), ("a2", 0.30), ("again", 0.70), ("a3", 0.40), ("somebody", 0.60), ("leshy", 0.85), ("a4", 0.45), ("but", 0.70), ("v1", 0.30), ("a5", 0.60), ("c1", 0.68), ("w1", 0.45), ("back", 0.60), ("yours", 0.85), ("v2-0.25", 0.12), ("got1", 1.20), ("rw1", 0.08), ("b1", 0.30), ("now", 0.62), ("b2", 0.25), ("two", 0.45), ("b3", 0.55),
                      ("c2", 0.68), ("w2", 0.38), ("step", 0.60), ("taller", 0.90), ("got2-0.10", 0.15), ("got2", 1.27), ("rw2", 0.08), ("d1", 0.40), ("there", 0.12), ("d2", 0.12), ("so", 0.40), ("d3-0.35", 0.10), ("tree3", 0.60), ("scarf3", 0.85), ("end", 0.55)],
               booms=[("three-0.04", 0.34), ("again-0.20", 0.40), ("leshy-0.04", 0.48), ("wrong-0.04", 0.42), ("yours-0.30", 0.45), ("got1", 0.62), ("got2", 0.62), ("tree3-0.05", 0.58)],
               heart=[("c1", "c1_e"), ("c2", "c2_e"), ("gets", "got2")], sting=[]),
    say=[
        dict(id="a1", text="You've passed this tree before. Three times.", pre=0.35, post=0.6, marks={"tree1": "tree", "three": "Three"}),
        dict(id="a2", text="You tied your own scarf to it. You walked straight ahead. And here it is again.", post=0.6, marks={"tied": "tied", "straight": "walked", "again": "And"}),
        dict(id="a3", text="In the old Slavic stories, when the forest walks you in circles, somebody's doing it. The Leshy. He owns every tree in here.", post=0.6, marks={"circles": "circles", "somebody": "somebody's", "leshy": "Leshy", "owns": "He"}),
        dict(id="a4", text="He can look like anyone. He can sound like anyone. But he always puts his shoes on the wrong feet.", post=0.6, marks={"look": "look", "sound": "sound", "but": "But", "shoes": "shoes", "wrong": "wrong"}),
        dict(id="v1", text="Hey! I'm over here!", voice="bro", post=0.35, marks={"over": "over"}),
        dict(id="a5", text="That's your brother's voice.", post=0.35, marks={"brother": "brother's"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You follow the voice. It's always just ahead of you. And then you're back at the tree. But yours isn't the only scarf.", pre=0.1, post=0.8, marks={"always": "always", "back": "And", "yours": "But", "only": "only"}),
        dict(id="v2", text="Up here.", voice="bro2", post=0.35),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="So you turn your coat inside out. It's an old trick. Now you look like one of his. Just don't turn it back until you're through your own door.", pre=1.7, post=0.7, marks={"inside": "inside", "old": "old", "now": "Now", "dont": "Just", "door": "door"}),
        dict(id="b2", text="And it works. The trees open up. There's a fire. And two men. They both say: this way.", post=0.5, marks={"works": "works", "open": "trees", "fire": "fire", "two": "two", "both": "They", "way": "way"}),
        dict(id="b3", text="One points left. One points right.", post=0.45, marks={"left": "left", "right": "right"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You follow the man on the left. And with every step he takes... he gets a little taller.", pre=0.1, post=0.8, marks={"step": "And", "takes": "takes", "gets": "gets", "taller": "taller"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="So you follow the other one. His shoes are on the right feet. And there they are. The lights of your village.", pre=1.7, post=0.7, marks={"other": "other", "shoes2": "His", "there": "And", "lights": "lights"}),
        dict(id="d2", text="You're cold. You're almost home. So you turn your coat back round.", post=0.9, marks={"cold": "cold", "so": "So", "backr": "back"}),
        dict(id="d3", text="And right in front of you... there's a tree. With a red scarf on it.", post=1.5, marks={"front": "front", "tree3": "tree", "scarf3": "scarf"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

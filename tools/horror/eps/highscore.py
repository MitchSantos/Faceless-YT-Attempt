"""Nightmare Minutes EP101, a decision story: a game with no name, at which everybody was just about to start. The levels are the two choices, and the player is whoever is watching. No gore, nobody is hurt, no real game, and the screen never flashes.
Rule for the pictures: green light belongs to the game, and to whoever it is playing with. Nothing else is green."""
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


SHOTS = (("0", "nobody1-0.30", "hook"), ("nobody1-0.30", "b1-0.25", "face"), ("b1-0.25", "slot-0.35", "name"), ("slot-0.35", "always1-0.35", "coin"), ("always1-0.35", "b2-0.25", "line"),
         ("b2-0.25", "same-0.30", "ask"), ("same-0.30", "k1-0.15", "same"), ("k1-0.15", "b3-0.25", "kidsay"), ("b3-0.25", "opens-0.30", "week"), ("opens-0.30", "money-0.35", "opens"),
         ("money-0.35", "writes-0.30", "money"), ("writes-0.30", "b4-0.25", "writes"), ("b4-0.25", "said1-0.35", "fri"), ("said1-0.35", "c1-0.28", "said"), ("c1-0.28", "w1-0.10", "ask1"),
         ("w1-0.10", "morning-0.30", "press"), ("morning-0.30", "got1-0.15", "morning"), ("got1-0.15", "rw1", "got1"), ("rw1", "e1-0.10", "ask1b"),
         ("e1-0.10", "behind1-0.25", "walk"), ("behind1-0.25", "m2-0.15", "behind"), ("m2-0.15", "e2-0.25", "lvl"), ("e2-0.25", "kid1-0.30", "scr"), ("kid1-0.30", "machine1-0.35", "pix1"),
         ("machine1-0.35", "e3-0.25", "real1"), ("e3-0.25", "stop2-0.25", "stop1"), ("stop2-0.25", "hand1-0.30", "pix2"), ("hand1-0.30", "sodid-0.25", "hand"), ("sodid-0.25", "e4-0.25", "pix3"),
         ("e4-0.25", "somebody1-0.30", "nobody"), ("somebody1-0.30", "c2-0.28", "us"), ("c2-0.28", "w2-0.10", "ask2"),
         ("w2-0.10", "tried-0.25", "pull"), ("tried-0.25", "never1-0.30", "tried"), ("never1-0.30", "got2-0.15", "sock"), ("got2-0.15", "rw2", "got2"), ("rw2", "f1-0.10", "ask2b"),
         ("f1-0.10", "f2-0.25", "turn"), ("f2-0.25", "noticed-0.30", "back"), ("noticed-0.30", "f3-0.25", "notic"), ("f3-0.25", "wrote-0.35", "pick"), ("wrote-0.35", "m3-0.25", "wrote"),
         ("m3-0.25", "g1-0.25", "score"), ("g1-0.25", "forget-0.35", "please"), ("forget-0.35", "over1-0.55", "forget"), ("over1-0.55", "end", "loop"))
GY = -5.35                                                      # where the game stands; whoever plays stands at GY + 0.80
SIDE_Y = -4.22                                                  # the middle of the picture from the side, on the screen and in the room
HIM = (-0.95, -3.30, math.pi - 0.30, 1.03)                      # where the man stands when he writes
SAME = ("hook", "loop", "face", "name", "line")


def shot(T, t):
    for a, b, w in SHOTS:
        if t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T(SHOTS[-1][1])


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="highscore"))
    G = lambda x, y, z: (x, GY + y, z)    # noqa: E731

    def scr(d, x=0.0):
        """Straight in front of the glass of the game, d metres away."""
        return (x, GY + 0.150 + 0.9435 * d, 1.262 + 0.331 * d), (0.35 * x, GY + 0.150, 1.262)

    def his(x, y, z):
        """A place as he sees it."""
        a, k = HIM[2], HIM[3]
        return (HIM[0] + k * (x * math.cos(a) - y * math.sin(a)), HIM[1] + k * (x * math.sin(a) + y * math.cos(a)), k * z)
    START = ((1.00, 2.30, 1.52), (0.0, GY + 0.2, 1.12), 26)
    SIDE = ((2.95, SIDE_Y, 1.24), (0.0, SIDE_Y, 1.04), 20)
    SIDE2 = ((2.92, SIDE_Y, 1.24), (0.0, SIDE_Y, 1.04), 20.3)
    ASK1, ASK1B = ((1.42, GY + 1.22, 1.36), (0.02, GY + 0.50, 1.17), 30), ((1.36, GY + 1.19, 1.35), (0.02, GY + 0.50, 1.17), 30.5)
    ASK2, ASK2B = ((0.62, -2.30, 1.44), (0.0, GY + 0.60, 1.12), 30), ((0.58, -2.38, 1.43), (0.0, GY + 0.60, 1.12), 30.5)
    A = dict(
        hook=[("0", *START), ("1", (0.66, -1.05, 1.46), (0.0, GY + 0.3, 1.14), 29)],
        face=[("0", G(0.56, 0.36, 1.37), G(0.0, 0.82, 1.19), 33), ("1", G(0.50, 0.39, 1.35), G(0.0, 0.82, 1.20), 35)],
        name=[("0", G(0.66, 1.62, 1.20), G(0.0, 0.34, 1.60), 29), ("1", G(0.54, 1.46, 1.26), G(0.0, 0.34, 1.52), 31)],
        coin=[("0", G(0.20, 0.98, 1.02), G(-0.03, 0.33, 0.70), 31), ("1", G(0.15, 0.90, 0.96), G(-0.035, 0.33, 0.68), 32)],
        line=[("0", G(1.08, 2.60, 1.46), G(0.0, 0.50, 1.08), 30), ("1", G(1.00, 2.42, 1.44), G(0.0, 0.50, 1.10), 31)],
        ask=[("0", G(1.26, 0.10, 1.44), G(0.05, 0.93, 1.13), 29), ("1", G(1.14, 0.16, 1.40), G(0.05, 0.92, 1.16), 31)],
        same=[("0", (0.10, 2.00, 1.18), (0.0, -0.60, 1.04), 32), ("1", (0.06, 1.62, 1.17), (0.0, -0.60, 1.06), 32)],
        kidsay=[("0", (0.05, 0.66, 1.20), (0.0, -0.60, 1.12), 33), ("1", (0.02, 0.36, 1.19), (0.0, -0.60, 1.13), 34)],
        week=[("0", (0.92, -1.60, 1.24), (0.0, 4.2, 1.10), 30), ("1", (0.80, -1.30, 1.24), (0.0, 3.6, 1.12), 31)],
        opens=[("0", (1.46, -6.45, 1.46), (-0.02, -5.84, 1.10), 23), ("1", (1.30, -6.46, 1.44), (-0.04, -5.80, 1.14), 23.5)],
        money=[("0", G(1.00, 1.72, 1.46), G(-0.26, 0.52, 1.20), 30), ("1", G(0.86, 1.56, 1.42), G(-0.24, 0.50, 1.17), 32)],
        writes=[("0", (-0.30, -1.72, 1.40), (-0.93, -3.40, 1.30), 32), ("1", (-0.42, -1.98, 1.42), (-0.93, -3.40, 1.34), 35)],
        fri=[("0", (0.92, 4.10, 1.62), (0.0, -3.4, 1.00), 27), ("1", (0.72, 1.60, 1.50), (0.0, -4.0, 1.05), 28)],
        said=[("0", *scr(1.42, 0.30), 46), ("1", *scr(1.12, 0.16), 48)],
        ask1=[("0", *ASK1), ("1", *ASK1B)], ask1b=[("0", *ASK1B), ("1", *ASK1B)],
        press=[("0", G(0.36, 0.92, 1.28), G(-0.07, 0.37, 1.00), 38), ("1", G(0.28, 0.84, 1.23), G(-0.075, 0.37, 0.995), 42)],
        morning=[("0", *ASK1), ("1", *ASK1B)],
        got1=[("0", *scr(1.30), 50), ("1", *scr(1.02), 50)],
        walk=[("0", (0.62, -1.62, 1.20), (0.0, -4.1, 1.12), 33), ("1", (0.56, -1.16, 1.22), (0.0, -3.4, 1.14), 34)],
        behind=[("0", (0.42, -1.62, 1.24), (0.04, -2.72, 1.17), 36), ("1", (0.38, -1.70, 1.24), (0.05, -2.72, 1.18), 38)],
        lvl=[("0", *scr(1.40, 0.10), 50), ("1", *scr(1.05, 0.02), 50)],
        scr=[("0", *scr(1.75, 0.24), 48), ("1", *scr(0.96), 50)],
        pix1=[("0", *scr(0.94), 50), ("1", *scr(0.90), 50)],
        real1=[("0", *SIDE), ("1", *SIDE2)], stop1=[("0", *SIDE), ("1", *SIDE2)],
        pix2=[("0", *scr(0.90), 50), ("1", *scr(0.88), 50)],
        hand=[("0", *SIDE), ("1", *SIDE2)],
        pix3=[("0", *scr(0.90), 50), ("1", *scr(0.84), 50)],
        nobody=[("0", G(0.16, 0.42, 1.40), (0.0, -3.62, 1.16), 33), ("1", G(0.10, 0.60, 1.36), (0.0, -3.62, 1.18), 36)],
        us=[("0", (0.86, -5.34, 2.66), (0.0, -2.55, 0.86), 21), ("1", (0.62, -5.12, 2.70), (0.0, -2.35, 0.90), 21)],
        ask2=[("0", *ASK2), ("1", *ASK2B)], ask2b=[("0", *ASK2B), ("1", *ASK2B)],
        pull=[("0", (2.00, -4.36, 1.24), (0.76, -5.90, 0.84), 24), ("1", (1.92, -4.44, 1.20), (0.80, -5.90, 0.84), 25.5)],
        tried=[("0", (1.22, -4.62, 1.30), (1.05, -5.75, 1.16), 38), ("1", (1.18, -4.74, 1.28), (1.05, -5.75, 1.15), 42)],
        sock=[("0", (1.22, -5.30, 0.86), (0.66, -6.55, 0.27), 34), ("1", (0.98, -5.66, 0.62), (0.64, -6.58, 0.28), 36)],
        got2=[("0", *scr(1.30), 50), ("1", *scr(1.02), 50)],
        turn=[("0", *ASK2B), ("turned+0.55", (0.42, -2.62, 1.36), (0.0, -4.30, 1.12), 32), ("saw+0.15", (0.12, -3.02, 1.28), (0.0, -4.30, 1.17), 35), ("1", (0.06, -3.14, 1.27), (0.0, -4.30, 1.18), 37)],
        back=[("0", (0.62, -4.96, 1.40), (0.0, -2.9, 1.06), 26), ("1", (0.46, -4.82, 1.38), (0.02, -2.9, 1.08), 27)],
        notic=[("0", (0.16, -3.30, 1.25), (0.0, -4.30, 1.18), 36), ("1", (0.08, -3.42, 1.25), (0.0, -4.30, 1.19), 38)],
        pick=[("0", (0.10, -3.02, 1.27), (0.0, -4.30, 1.15), 33), ("1", (0.08, -3.10, 1.27), (0.0, -4.30, 1.16), 34)],
        wrote=[("0", his(0.02, -0.18, 1.58), his(0.03, -0.330, 1.135), 40), ("1", his(0.03, -0.20, 1.54), his(0.03, -0.330, 1.125), 46)],
        score=[("0", *scr(1.30), 50), ("1", *scr(1.00), 50)],
        please=[("0", (0.06, -3.38, 1.24), (0.0, -4.30, 1.17), 33), ("1", (0.03, -3.46, 1.24), (0.0, -4.30, 1.18), 34)],
        forget=[("0", (0.03, -3.40, 1.24), (0.0, -4.30, 1.18), 34), ("1", (0.10, -3.05, 1.26), (0.0, -4.30, 1.16), 33)],
        loop=[("0", (1.30, 3.60, 1.60), (0.0, GY + 0.2, 1.12), 26), ("1", *START)],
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
    import arcade as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 200
    st.cam_o.data.dof.use_dof = True
    st.f0 = st.right = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}

    def kid(i):
        if "trio" not in st.__dict__:
            st.trio = M.kids_(m)
        return st.trio[i]
    st.make = dict(room=lambda: M.Room(m), game=lambda: M.Game(m), me=lambda: M.me_(m), ka=lambda: kid(0), kb=lambda: kid(1), kc=lambda: kid(2), man=lambda: M.gray_(m), book=lambda: M.Notes(m),
                   coin=lambda: M.Coin(m), plug=lambda: M.Plug(m), arm=lambda: M.sleeve(m, "ar_arm", 1), front=lambda: M.Front(m))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.sun.data.energy = 0.0
    st.sky((0.02, 0.03, 0.06), (0.01, 0.015, 0.03), 0.4)
    BI.mist((0.05, 0.05, 0.09))
    st.hero = V3((0, 0, 1.0))
    st.says = {k: BI.words("highscore", (k,)) for k in ("k1", "w1", "f1", "f2", "f3", "g1")}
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


WARM, PALE, PINK, GREEN, DAY = (1.0, 0.78, 0.56), (1.0, 0.92, 0.84), (1.0, 0.42, 0.52), (0.16, 1.0, 0.30), (1.0, 0.92, 0.78)


def animate(st, f):
    import arcade as M
    import birch as BI
    import boto as BT
    import gloam as GM
    from mathutils import Matrix, Vector as V3
    PI, S, C = math.pi, math.sin, math.cos
    tr, rot, B = Matrix.Translation, Matrix.Rotation, M.B
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    if w in ("ask1", "ask1b"):
        t = min(t, T("c1")) if w == "ask1" else T("c1")         # the picture stands still while we think
    if w in ("ask2", "ask2b"):
        t = min(t, T("c2")) if w == "ask2" else T("c2")
    if w == "loop":                                             # the last picture is the one before the first
        t, w = t - T("end"), "hook"
    u = t - t0
    cam, CM = V3(f["cam"].translation), f["cam"]
    sc, m = st.sc, st.m

    def gone(q):
        q.pose(tr((0, 0, -300)), dict(lids=1.0), None)
    away = dict(room=lambda q: None, game=lambda q: None, me=lambda q: q.hide(), ka=lambda q: q.hide(), kb=lambda q: q.hide(), kc=lambda q: q.hide(), man=gone, book=lambda q: q.set(), coin=lambda q: q.set(),
                plug=lambda q: q.set(), arm=lambda q: q.place(), front=lambda q: q.off())
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
            calm()
    g = st.got
    for k, q in g.items():
        away[k](q)
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e * (0.62 if col is PALE else 1.0), col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.4) - 1.7) / 0.085)    # noqa: E731
    lips = lambda k: BI.talk(st.says[k], t)    # noqa: E731
    rm, gm, me = g["room"], g["game"], g["me"]
    GMX = tr((0, GY, 0)) @ rot(PI, 4, "Z")
    side = w in ("real1", "stop1", "hand")                      # the camera stands where three of the other games are
    if rm.was is None:                                          # the room's first set() shows everything there is: before anything is hidden
        rm.set(True)
    if st.right != side:
        for c in rm.cab[9:13]:
            M.show([o for o in M.fam(c) if o.type != "EMPTY"], not side)
        st.right = side

    def light(x=0.62, day=0.0, lamps=1.0, neon=1.0):
        rm.set(True, day, neon, lamps)
        st.amb.default_value = 0.3
        st.sun.data.energy = 0.0
        sc.view_settings.exposure = x

    # ---- people
    def hand(Mk, p, F_, n):
        R = Mk.to_3x3().normalized()
        return B.grip(Mk @ V3(p), (R @ V3(F_)).normalized(), (R @ V3(n)).normalized())

    def kid(p, x, y, a, z=0.0, hands=None, signs=("rest", "rest"), lean=0.0, blank=False, **kw):
        Mk = tr((x, y, z)) @ rot(a, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)
        for h, q in zip(p.g.hands, signs):
            h.sign(q)
        H_ = tuple(None if q is None else q if isinstance(q, Matrix) else hand(Mk, *q) for q in (hands or (None, None)))
        fc = dict(lids=1.0 if blank else 1 - blink(0.4 + 3.1 * p.k), smile=0.0 if blank else 0.10, jaw=0.0, gaze=(0, 0))
        fc.update(kw.pop("face", {}))
        p.stand(x, y, a, z=z, hands=H_, face=fc, lean=lean, **kw)
        return Mk

    def pinch(h, at, F_, n, gap=0.003):
        """A hand that holds something small at a point, between thumb and first finger; returns its matrix."""
        F_ = V3(F_).normalized()
        n = V3(n)
        n = (n - F_ * n.dot(F_)).normalized()
        return B.grip(GM.pinch(h, V3(at), F_, n, gap), F_, n)

    def turned(a, b):
        """The angle that looks from a place to another one."""
        return math.atan2(b[0] - a[0], a[1] - b[1])

    def writing(Mg, u_, end=False):
        """He holds the notebook, and he writes."""
        X = Mg @ tr((0.03, -0.330, 1.130)) @ rot(0.75, 4, "X") @ rot(PI, 4, "Z")
        q = (u_ * 0.55) % 1.0
        ln = int(u_ * 0.55) % 2
        tip = V3((-0.030 + 0.062 * q, -0.0074 - 0.004 * (q > 0.92), -0.018 - 0.020 * ln + 0.0028 * S(31 * u_)))
        if end:                                                 # under the last word
            tip = V3((0.018 + 0.010 * S(5.0 * u_), -0.0074, -0.0290 + 0.0012 * S(23 * u_)))
        d = V3((0.46, -0.66, -0.60)).normalized()
        g["book"].set(X, X @ tr(tip) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
        P_ = X @ (tip + d * 0.040)
        man = g["man"]
        man.g.hands[1].set((0.42, 0.46, 0.50, 0.55), 0.20)
        R = Mg.to_3x3().normalized()
        return pinch(man.g.hands[0], P_, R @ V3((0.52, -0.62, -0.40)), R @ V3((0.55, 0.10, -0.80)), 0.008), hand(Mg, (0.125, -0.215, 1.035), (-0.42, -0.86, 0.22), (-0.10, 0.22, 0.96))

    # ---- the picture on the glass
    glow = 0.86 + 0.14 * S(2 * PI * 0.35 * t)
    P = M.blank()

    def two(a, b, y=(36, 56), ka=1.0, kb=1.0):
        for s, yy, k in ((a, y[0], ka), (b, y[1], kb)):
            if s and k > 0.01:
                M.write(P, s, yy, k, k=2)
        M.frame(P, 0.45)
    kw = {}
    if w == "said":
        two("PRESS", "START", ka=ease(t, T("press1"), T("press1") + 0.20), kb=ease(t, T("start1"), T("start1") + 0.20))
    elif w == "press":
        q = ease(t, T("pressed") + 0.22, T("pressed") + 0.80)
        two("PRESS", "START", ka=1 - 0.8 * q, kb=1 - 0.8 * q)
        kw = dict(press=ease(t, T("pressed") + 0.10, T("pressed") + 0.18) * (1 - 0.8 * ease(t, T("pressed") + 0.55, T("pressed") + 0.75)))
    elif w in ("got1", "got2"):
        q = ease(t, t0 + 0.10, t0 + 0.45)
        two(*(("GAME", "OVER") if w == "got1" else ("NICE", "TRY")), ka=q, kb=ease(t, t0 + 0.35, t0 + 0.70))
    elif w in ("lvl", "behind"):
        q = ease(t, T("level2") - 0.18, T("level2") + 0.02)
        a = ease(t, T("good"), T("good") + 0.20)
        if q < 0.5:
            two("GOOD", "", y=(44, 0), ka=a * (1 - 2 * q))
        else:
            two("LEVEL", "2", y=(32, 54), ka=2 * q - 1, kb=2 * q - 1)
    elif w in ("scr", "pix1", "pix2", "pix3"):
        if w == "scr":
            x_, ps = 0.10, "stand"
        elif w == "pix1":
            q = max(0.0, t - T("kid1"))
            x_, ps = 0.10 + 0.24 * q, "walk" if t > T("kid1") else "stand"
        else:
            q = min(t, T("stop2") + 0.06) - t0
            x_, ps = (0.45 + 0.24 * q, "walk" if t < T("stop2") + 0.06 else "stand") if w == "pix2" else (0.525, "hand" if t > T("sodid") + 0.25 else "stand")
        P = M.arcade(t, x_, ps, hud="LEVEL 2")
    elif w == "score":
        q = lambda a: ease(t, T(a), T(a) + 0.22)    # noqa: E731
        M.write(P, "NEW", 12, ease(t, T("m3"), T("m3") + 0.2), k=2), M.write(P, "HIGH SCORE", 32, q("score"), k=1)
        M.write(P, "1 YOU", 48, ease(t, T("score") + 0.40, T("score") + 0.60), k=2), M.write(P, "2 YOU", 70, 0.72 * ease(t, T("score") + 0.65, T("score") + 0.85)), M.write(P, "3 YOU", 81, 0.56 * ease(t, T("score") + 0.85, T("score") + 1.05))
        M.frame(P, 0.45)
    elif w in ("real1", "stop1", "hand", "nobody", "us"):       # the same thing, one inside the other
        P = M.arcade(t, 0.52, "stand", hud="LEVEL 2")
    else:
        two("PRESS", "START", ka=glow, kb=glow)
    inside = 0.0
    if w == "opens":
        q = ease(t, T("opens") - 0.05, T("opens") + 0.75)
        kw, inside = dict(door=q), q
    gm.set(GMX, P, inside=inside, **kw)

    ME = (0.0, GY + 0.80)
    Mg = tr(HIM[:2] + (0,)) @ rot(HIM[2], 4, "Z") @ Matrix.Scale(HIM[3], 4)
    MG = tr(HIM[:2] + (0,)) @ rot(HIM[2], 4, "Z")
    film = None                                                 # green on the glass between us
    hero, wide = (0.0, GY + 0.80, 1.18), 1.0

    def queue():
        """Me at the game, and three who wait."""
        sw = lambda i: 0.012 * S(0.9 * t + 1.7 * i)    # noqa: E731
        kid(me, *ME, 0.0, blank=True, hands=(None, None))
        for i, (k, x, y) in enumerate((("kb", 0.05, 1.52), ("ka", -0.05, 2.20), ("kc", 0.06, 2.90))):
            kid(g[k], x + sw(i), GY + y, 0.03 * (-1) ** i, blank=True, head=2 * sw(i + 2))

    if w == "hook":
        light(0.70)
        queue()
        F(0, (0.6, -0.3, 2.5), (0.0, -3.6, 1.0), 1.4, 46, PINK)
        F(1, (1.3, 3.4, 2.4), (0.0, 0.0, 0.2), 1.6, 40, WARM)
        hero, wide = (0.0, GY + 0.9, 1.15), 0.5
    elif w == "face":
        light(0.66)
        kid(me, *ME, 0.0, blank=True, face=dict(lids=1.0 - 0.9 * blink(-T("playing1") + 1.7 - 0.45)))
        F(0, (-1.5, GY + 2.3, 2.1), (0.0, GY + 0.9, 1.2), 0.9, 26, PINK)
        hero, wide = (0.0, GY + 0.75, 1.23), 0.7
    elif w == "name":
        light(0.80)
        kid(g["kb"], *ME, 0.0, blank=True)
        F(0, (1.6, GY + 2.2, 2.5), (0.0, GY + 0.3, 1.6), 0.8, 26, PINK)
        F(1, (-1.4, GY + 1.9, 1.5), (0.0, GY + 0.4, 1.4), 0.8, 14, WARM)
        hero, wide = (0.0, GY + 0.35, 1.62), 0.6
    elif w == "coin":                                           # there is nothing to put it in
        light(0.95)
        K = ((T("slot") - 0.35, 0.085, 0.655), (T("slot") + 0.10, 0.060, 0.650), (T("slot") + 0.75, -0.105, 0.632), (T("slot") + 0.95, -0.085, 0.560), (T("slot") + 1.45, 0.060, 0.548), (T("slot") + 1.65, 0.030, 0.600), (T("slot") + 9, 0.030, 0.600))
        i = max(i for i in range(len(K) - 1) if t >= K[i][0]) if t >= K[0][0] else 0
        q = ease(t, K[i][0], K[i + 1][0])
        x, z = K[i][1] + (K[i + 1][1] - K[i][1]) * q, K[i][2] + (K[i + 1][2] - K[i][2]) * q
        off = 0.0
        for a in (T("slot") + 1.72, T("slot") + 1.98):
            off = max(off, 0.018 * max(0.0, 1 - abs(t - a) / 0.09))
        c = V3((x, GY + 0.3205 + 0.0220 + off, z))
        s = g["arm"]                                            # the coin lies flat between finger and thumb, its face to us
        F_ = V3((0.62, -0.76, 0.10)).normalized()
        n = V3((0.50, 0.52, -0.68))
        n = (n - F_ * n.dot(F_)).normalized()
        W_ = pinch(s.h, c, F_, n, 0.004)
        A_ = (B.grip(V3((0, 0, 0)), F_, n).to_3x3() @ V3((0.70, 0.33, -0.64))).normalized()
        g["coin"].set(tr(c + (F_ - A_ * F_.dot(A_)).normalized() * 0.014) @ A_.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(1.7, 4))
        s.place(W_, V3((-0.42, GY + 1.16, 0.96)), V3((-0.5, 0.2, -0.8)), 0.27)
        F(0, (0.9, GY + 1.3, 1.3), (0.0, GY + 0.3, 0.6), 0.5, 30, PINK)
        F(1, (-0.8, GY + 1.3, 1.1), (0.0, GY + 0.3, 0.6), 0.5, 26, PALE)
        F(2, (0.55, GY + 0.62, 0.95), (0.0, GY + 0.34, 0.62), 0.25, 9, WARM)
        hero, wide = c, 0.9
    elif w == "line":                                           # by day, by night, always one
        i = int((t - t0) / 0.62)
        d = (0.0, 0.55, 0.0, 0.55, 0.0)[i % 5]
        light(0.72, d, 1.0 - 0.75 * d, 1.0 - 0.5 * d)
        kid(g[("ka", "kc", "kb", "me", "ka")[i % 5]], *ME, 0.0, blank=True)
        F(0, (1.6, -1.2, 2.3), (0.0, GY + 0.7, 1.1), 1.2, 42, PALE if d else PINK)
        hero, wide = (0.0, GY + 0.7, 1.15), 0.6
    elif w == "ask":
        light(0.66)
        q = ease(t, T("ask0") + 1.15, T("ask0") + 1.55)
        kid(g["ka"], *ME, 0.0, blank=True, head=0.95 * q)
        tap = min(1.0, min(abs(t - T("ask0") - a) for a in (0.30, 0.62)) / 0.12) if t < T("ask0") + 0.95 else 1.0
        e = V3((0.150, GY + 0.86, 1.262 + 0.034 * tap))
        lo = ease(t, T("ask0") + 1.30, T("ask0") + 1.80)
        e = e + V3((0.10, 0.20, -0.16)) * lo
        kid(me, 0.26, GY + 1.27, -0.12, signs=("rest", "open"), hands=(None, B.grip(e, V3((-0.28, -0.92, -0.12)), V3((0.0, -0.12, -0.99)))), hint=(0.55, 0.30, -0.70), head=-0.10, nod=-0.08, face=dict(jaw=0.12 * abs(S(7.0 * t)) * (t < T("ask0") + 1.1), smile=0.15))
        F(0, (1.4, GY - 0.05, 1.9), (0.1, GY + 1.1, 1.2), 0.6, 13, PALE)
        F(1, (-1.4, GY + 2.6, 2.2), (0.2, GY + 1.2, 1.2), 0.9, 26, PINK)
        hero, wide = (0.10, GY + 0.95, 1.22), 0.7
    elif w in ("same", "kidsay"):
        light(0.62)
        j = lips("k1") if w == "kidsay" else 0.0
        for i, (k, x) in enumerate((("ka", 0.54), ("kc", 0.0), ("kb", -0.52))):
            q = ease(t, T("same") - 0.05 + 0.22 * i, T("same") + 0.20 + 0.22 * i)
            kid(g[k], x, -0.60, PI, blank=True, head=(0.95, -0.9, -0.95)[i] * (1 - q), nod=0.12 * (1 - q), face=dict(jaw=j, gaze=(0, 0)))
        F(0, (0.3, 2.3, 1.9), (0.0, -0.6, 1.1), 1.0, 34, PALE)
        F(1, (-1.8, -1.9, 2.2), (0.0, -0.6, 1.2), 0.8, 30, PINK)
        hero, wide = (0.0, -0.70 + 0.12, 1.12), 0.8

    # ================================================================ the man in the gray coat
    elif w == "week":
        light(0.60)
        s = 0.85 * (t - t0) + 0.2
        g["man"].pose(tr((0.10, 5.55 - s, 0.0)), dict(lids=0.92 - 0.9 * blink(0.6), smile=0.22), None, **BT.stride(s, 1.03, 0.92, 0.7))
        F(0, (1.5, 1.2, 2.3), (0.1, 4.4, 1.2), 1.0, 70, WARM)
        F(1, (-1.6, 5.9, 2.4), (0.1, 4.4, 1.3), 0.7, 60, (0.55, 0.70, 1.0))
        hero, wide = (0.10, 5.45 - s, 1.30), 0.6
    elif w == "opens":                                          # there is a light in there, and it is awake
        light(0.72)
        q = kw["door"]
        E_ = V3((-0.324 + 0.600 * C(1.85 * q), GY - 0.352 - 0.600 * S(1.85 * q), 1.06))
        X = tr((0.02, -6.20, 0)) @ rot(PI, 4, "Z")
        a = ease(q, 0.35, 0.80)
        rest = X @ V3((0.27, -0.06, 0.84))
        wr = (E_ + V3((0.040, -0.070, 0.0))).lerp(rest, a)
        g["man"].g.hands[1].set((0.45, 0.50, 0.55, 0.62), 0.30)
        g["man"].pose(X, dict(lids=0.92 - 0.9 * blink(1.0), smile=0.15, nod=0.24 * q, yaw=0.0), None, hands=(None, B.grip(wr, V3((-0.55, 0.80, 0.10)).lerp(V3((0.0, 0.1, -1.0)), a), V3((-0.60, -0.45, 0.0)).lerp(V3((0.95, 0.0, 0.0)), a))), lean=0.03 + 0.07 * q, hint=(0.75, 0.30, -0.6))
        F(0, (1.5, -5.9, 2.4), (0.1, -6.1, 1.2), 0.6, 11, PINK)
        F(1, (1.5, -6.45, 1.9), (0.1, -6.0, 1.2), 0.5, 7, PALE)
        F(2, (0.0, -5.72, 1.05), (0.02, -6.12, 1.45), 0.5, 7 * q, GREEN)
        hero, wide = (0.02, -6.02, 1.35), 0.6
    elif w == "money":                                          # somebody forgot a coin; he puts it where one sees it
        light(0.66)
        X = tr((-0.60, GY + 0.70, 0)) @ rot(1.12, 4, "Z")
        q = ease(t, T("money") - 0.10, T("money") + 0.45)
        b = ease(t, T("money") + 0.62, T("money") + 1.00)
        X0, X1 = V3((-0.26, GY + 0.66, 1.26)), V3((-0.185, GY + 0.392, 0.985))
        c = X0.lerp(X1, q) + V3((0, 0, 0.05 * S(PI * q)))
        lay = GMX @ tr((0.185, -0.392, 0.963)) @ rot(math.atan2(0.076, 0.194), 4, "X")
        if q < 0.98:
            g["coin"].set(tr(c) @ rot(0.5 + 1.0 * (1 - q), 4, "Y") @ rot(0.4, 4, "X"))
        else:
            g["coin"].set(lay)
        F_ = V3((0.80, -0.42, -0.30)).lerp(V3((0.62, -0.30, -0.72)), q)
        at = c + V3((-0.16, 0.12, 0.13)) * b
        g["man"].pose(X, dict(lids=0.92 - 0.9 * blink(2.2), smile=0.25, nod=0.20 + 0.06 * q, yaw=-0.10), None, hands=(pinch(g["man"].g.hands[0], at, F_, (0.10, 0.25, -0.95)), None), lean=0.10 + 0.05 * q, hint=(0.70, 0.35, -0.6))
        F(0, (1.4, GY + 1.9, 2.2), (-0.4, GY + 0.6, 1.3), 0.8, 17, PALE)
        F(1, (-1.7, GY + 1.9, 2.2), (-0.6, GY + 0.7, 1.4), 0.7, 22, PINK)
        hero, wide = (-0.30, GY + 0.58, 1.20), 0.7
    elif w in ("writes", "wrote"):
        light(0.66 if w == "writes" else 0.56)
        up = ease(t, t1 - 0.75, t1 - 0.45) if w == "writes" else 0.0      # and then he looks at you, for a moment
        hh = writing(Mg, t - t0 if up < 0.4 else t1 - 0.6 - t0, w == "wrote")
        nd = dict(lids=0.86 - 0.86 * blink(0.9) * (up < 0.1), smile=0.22, nod=0.40 - 0.38 * up, yaw=0.0, gaze=(0, -0.25 * (1 - up)))
        g["man"].pose(MG, nd, None, hands=hh, lean=0.03, hint=(0.80, 0.25, -0.55))
        if w == "writes":
            F(0, (0.6, -1.5, 2.0), (-0.95, -3.4, 1.3), 0.8, 9, PALE)
            F(1, (-2.2, -2.4, 2.1), (-0.95, -3.3, 1.4), 0.7, 14, PINK)
            hero, wide = Mg @ V3((0.0, -0.20, 1.40)), 0.6
        else:
            X = Mg @ V3((0.03, -0.330, 1.130))
            F(0, X + V3((0.7, -0.3, 0.9)), X, 0.5, 3.2, PALE)
            F(1, X + V3((-0.6, 0.5, 0.8)), X, 0.5, 1.0, WARM)
            hero, wide = X, 0.7
    elif w == "fri":
        light(0.70)
        s = 0.95 * (t - t0)
        kid(me, 0.0, 1.75 - s, 0.0, step=s, nod=0.02)
        F(0, (0.9, 3.8, 2.5), (0.0, 0.8, 1.0), 1.0, 50, WARM)
        F(1, (0.8, -1.6, 2.5), (0.0, -4.2, 0.9), 1.2, 40, PINK)
        hero, wide = (0.0, 1.70 - s, 1.10), 0.5
    elif w in ("said", "got1", "got2", "lvl", "scr", "pix1", "pix2", "pix3", "score"):
        light(0.55)
        if w == "said":
            kid(me, 0.0, GY + 0.88, 0.0)
        F(0, (1.4, GY + 1.9, 2.4), (0.0, GY + 0.2, 1.2), 0.8, 12, PINK)
        hero, wide = M.on_screen(GMX) @ V3((0, 0, 0)), 0.6

    # ================================================================ press start
    elif w in ("ask1", "ask1b", "press", "morning"):
        d = 1.0 if w == "morning" else 0.0
        light(0.64 if not d else 0.52, d, 1.0 - d, 1.0 - d)
        but = V3((-0.085, GY + 0.365, 0.982))
        if w == "press":
            q = ease(t, T("pressed") - 0.12, T("pressed") + 0.14)
            hv = 1 - q + 0.6 * ease(t, T("pressed") + 0.55, T("pressed") + 0.85)
        elif w == "morning":                                    # my hand has sunk; now it goes up again, as if for the first time
            hv = None if t < T("about2") - 0.70 else 1.0
        else:
            hv = 1.0
        q = 1.0 if w != "morning" else ease(t, T("about2") - 0.70, T("about2") + 0.10)
        tip = but + V3((-0.005, 0.055, 0.075)) * (hv if hv is not None else 1.0) + V3((0, 0, 0.004))
        wr = tip + V3((-0.010, 0.128, 0.052))
        F_, n = V3((0.03, -0.92, -0.34)), V3((0.05, 0.34, -0.93))
        hh, sg = None, ("rest", "rest")
        if hv is not None:
            low_ = V3((-0.23, ME[1] - 0.10, 0.74))
            hh = (B.grip(low_.lerp(wr, q) + V3((0, -0.10 * S(PI * q), 0)), V3((0.0, -0.15, -0.99)).lerp(F_, q), V3((0.95, 0.0, 0.0)).lerp(n, q)), None)
            sg = ("point" if q > 0.45 else "rest", "rest")
        j = BI.talk(st.says["w1"], t) if w == "morning" and t > T("about2") - 0.55 else 0.0
        kid(me, *ME, 0.0, hands=hh, signs=sg, hint=(0.60, 0.30, -0.70), nod=0.10 * (w != "morning") + 0.10 * q * (w == "morning"), blank=w == "morning", face=dict(jaw=j, gaze=(0, -0.10 * q)))
        if d:
            st.sun.data.energy, st.sun.data.angle, st.sun.data.color = 6.0, 0.012, (1.0, 0.74, 0.44)      # it comes in at the street door, along the floor
            st.sun.matrix_world = V3((0.05, -1.0, -0.112)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
            F(0, (0.3, -3.3, 2.80), (-0.1, -6.6, 1.2), 1.0, 230, DAY)
            F(1, (2.2, GY + 2.0, 2.2), (0.0, GY + 0.6, 1.1), 1.2, 8, (0.80, 0.88, 1.0))
            F(2, (2.5, -4.3, 2.5), (0.6, -6.6, 1.3), 0.8, 120, DAY)
        else:
            F(0, (1.9, GY + 1.9, 2.2), (0.0, GY + 0.7, 1.1), 0.8, 20 if w != "press" else 9, PALE)
            F(1, (-1.5, GY + 2.4, 2.2), (0.0, GY + 0.8, 1.2), 0.8, 26, PINK)
        hero, wide = ((0.0, GY + 0.72, 1.18), 0.6) if w != "press" else (but, 0.8)

    # ================================================================ walk away
    elif w in ("walk", "behind"):
        light(0.66)
        if w == "walk":
            s = 0.95 * (t - t0)
            kid(me, 0.0, GY + 1.15 + s, PI, step=s, face=dict(smile=0.12))
            hero, wide = (0.0, GY + 1.05 + s, 1.16), 0.6
        else:
            s0 = T("behind1") + 0.55 - t0
            s = min(0.55 * (t - t0), 0.55 * s0)
            q = ease(t, T("behind1") + 0.50, T("behind1") + 0.85)
            kid(me, 0.0, -2.72 - 0.55 * s0 + s, PI, step=s if t < T("behind1") + 0.55 else None, head=0.42 * q, face=dict(gaze=(0.45 * q, 0.0), lids=1.0 + 0.12 * q - blink(1.2) * (q < 0.1), smile=0.10 - 0.20 * q))
            hero, wide = (0.0, -2.62, 1.20), 0.9
        F(0, (1.2, 0.2, 2.1), (0.0, -2.9, 1.1), 0.9, 40, PALE)
        F(1, (-1.7, -3.6, 2.2), (0.0, -2.8, 1.2), 0.7, 26, PINK)
    elif side:
        light(0.62)
        if w == "real1":
            s = 0.62 * (t - t0)
            y, st_ = GY + 1.02 + s, s
        elif w == "stop1":
            s = 0.62 * (min(t, T("stop1") + 0.12) - t0)
            y, st_ = GY + 1.50 + s, s if t < T("stop1") + 0.12 else None
        else:
            y, st_ = GY + 1.50 + 0.62 * (T("stop1") + 0.12 - T("e3") + 0.25), None
        q = ease(t, T("hand1") - 0.05, T("hand1") + 0.30) if w == "hand" else 0.0
        hh = ((( -0.262 + (-0.300 + 0.262) * q, -0.03 - 0.17 * q, 0.80 + 0.62 * q), (0.05 - 0.07 * q, -0.12, -0.99 + 1.98 * q + 0.001), (0.98 * (1 - q) + 0.05 * q, 0.05 - q, -0.05)), None) if q > 0 else None
        kid(me, 0.0, y, PI, step=st_, hands=hh, signs=("open" if q > 0.3 else "rest", "rest"), hint=(0.70, 0.25, -0.70), head=0.0 if w == "real1" else 0.15 * ease(t, T("stop1") + 0.2, T("stop1") + 0.6) if w == "stop1" else 0.15)
        F(0, (2.8, -3.0, 2.4), (0.0, -4.1, 1.0), 0.9, 40, PALE)
        F(1, (2.6, GY + 0.1, 2.3), (0.2, GY + 0.1, 1.0), 0.7, 34, PINK)
        F(2, (0.75, GY - 0.75, 1.6), (0.34, GY, 1.0), 0.4, 10, WARM)
        hero, wide = (0.0, y, 1.10), 0.5
    elif w == "nobody":
        light(0.62)
        q = ease(t, t0 + 0.10, t0 + 0.75)
        kid(me, 0.0, -3.62, 0.0, signs=("open" if q < 0.6 else "rest", "rest"), hands=((-0.300 + 0.038 * q, -0.20 + 0.17 * q, 1.42 - 0.62 * q), (-0.02 + 0.07 * q, -0.10, 0.99 - 1.98 * q + 0.001), (0.05 + 0.93 * q, -1 + 1.05 * q, -0.1)) and (((-0.300 + 0.038 * q, -0.20 + 0.17 * q, 1.42 - 0.62 * q), (-0.02 + 0.07 * q, -0.10, 0.99 - 1.98 * q + 0.001), (0.05 + 0.93 * q, -1 + 1.05 * q, -0.1)), None),
            hint=(0.70, 0.25, -0.70), face=dict(lids=1.10 - blink(0.9), smile=-0.12, gaze=(0, 0.04)))
        F(0, (0.5, GY + 0.5, 1.6), (0.0, -3.6, 1.2), 0.5, 4, GREEN)
        F(1, (0.9, GY + 0.6, 1.8), (0.0, -3.6, 1.2), 0.8, 26, PALE)
        F(2, (-1.4, -2.2, 2.2), (0.0, -3.5, 1.2), 0.7, 24, PINK)
        kid(g["ka"], -1.72, -1.92, -PI / 2, blank=True), kid(g["kc"], 1.72, -1.06, PI / 2, blank=True)
        hero, wide = (0.0, -3.72, 1.20), 0.8
    elif w == "us":                                             # one after another they look up
        light(0.66)
        L = (("me", 0.0, -3.55, 0.35), ("ka", -1.72, -1.92, -PI / 2), ("kc", 1.72, -1.06, PI / 2), ("kb", -0.35, -0.55, -0.25))
        for i, (k, x, y, a) in enumerate(L):
            q = ease(t, T("somebody1") + 0.05 + 0.24 * i, T("somebody1") + 0.75 + 0.24 * i)
            dr = 0.5 * S(1.1 * (t - T("somebody1")) + 2.2 * i) * q
            kid(g[k], x, y, a, head=dr + (0, 0.55, -0.5, 0.2)[i] * q, nod=-0.46 * q, face=dict(lids=1.0 + 0.1 * q - blink(0.7 * i) * (q < 0.05), smile=-0.10 * q, gaze=(0, 0.30 * q)))
        F(0, (0.3, -4.9, 2.7), (0.0, -2.6, 1.0), 1.4, 60, PALE)
        F(1, (0.0, 1.8, 2.7), (0.0, -1.2, 0.8), 1.6, 60, PINK)
        hero, wide = (0.0, -3.2, 1.1), 0.4

    # ================================================================ pull the plug
    elif w in ("ask2", "ask2b"):
        light(0.66)
        kid(me, 0.0, -4.30, 0.0, nod=0.03, hands=(None, ((0.215, -0.32, 1.02), (-0.10, -0.95, 0.12), (-0.90, 0.05, -0.30))), signs=("rest", "open"), hint=(0.70, 0.35, -0.60))
        F(0, (1.4, -1.6, 2.4), (0.0, -4.3, 1.1), 1.0, 44, PALE)
        F(1, (-1.7, -3.0, 2.3), (0.0, -4.4, 1.2), 0.8, 26, PINK)
        hero, wide = (0.0, -4.35, 1.15), 0.5
    elif w == "pull":
        light(0.74)
        v = max(0.0, t - T("pulled") + 0.10)
        ph = v * 1.55                                           # hand over hand
        X = (1.18, -5.98)
        a = -PI / 2 + 0.10
        ln = -0.05 - 0.10 * abs(S(PI * ph)) * (v > 0)
        Mk = tr((*X, 0)) @ rot(a, 4, "Z") @ rot(ln, 4, "X") @ Matrix.Scale(me.k, 4)
        H = []
        for i, s in enumerate((-1, 1)):
            q = (ph + 0.5 * i) % 1.0
            r = q / 0.6 if q < 0.6 else 1 - (q - 0.6) / 0.4     # pull, and reach again
            r = r * r * (3 - 2 * r)
            H.append(((s * 0.030, -0.440 + 0.180 * r, 0.955 + 0.060 * r + (0.035 * S(PI * (q - 0.6) / 0.4) if q > 0.6 else 0)), (-s * 0.86, -0.42, 0.10), (0.0, 0.25, -0.95)))
        kid(me, *X, a, lean=ln, hands=tuple(((x + s * 0.075, y + 0.035, z + 0.035), F_, n) for (x, y, z), F_, n, s in ((*q, s) for q, s in zip(H, (-1, 1)))), signs=("fist", "fist"), hint=(0.75, 0.35, -0.55), nod=0.12, face=dict(smile=-0.15, lids=0.85 - 0.8 * blink(0.3)))
        A_, B_ = Mk @ V3((0.0, -0.46, 0.965)), Mk @ V3((0.0, -0.24, 1.000))
        g["plug"].set([V3((0.10, GY - 0.33, 0.10)), V3((0.12, GY - 0.42, 0.04)), V3((0.22, GY - 0.55, 0.02 + 0.10 * (v > 0))), A_, A_.lerp(B_, 0.5), B_, B_ + V3((0.10, 0.10, -0.30)), V3((X[0] + 0.15, X[1] + 0.42, 0.25)), V3((X[0] + 0.10, X[1] + 0.55 + 0.10 * min(v, 3), 0.012)), V3((X[0] + 0.60 - 0.12 * min(v, 3), X[1] + 0.72, 0.012))])
        F(0, (2.2, -4.2, 2.2), (0.8, -5.9, 1.0), 0.8, 26, PALE)
        F(1, (0.7, -4.7, 2.5), (0.9, -6.0, 0.8), 0.7, 20, PINK)
        hero, wide = (0.92, -5.98, 1.02), 0.5
    elif w == "tried":
        light(0.70)
        X = (1.05, -5.86)
        q = ease(t, t0, T("tried") + 0.30)
        Mk = tr((*X, 0)) @ rot(PI, 4, "Z") @ Matrix.Scale(me.k, 4)
        c = Mk @ V3((-0.02, -0.335, 1.085 + 0.075 * q))
        tw = 0.5 * S(1.4 * (t - t0))
        d = V3((0.22 * S(tw), 0.22 * C(tw), 0.95)).normalized()
        kid(me, *X, PI, signs=("fist", "rest"), hands=(B.grip(c + V3((0.085, -0.030, -0.045)), V3((-0.96, 0.12, 0.20)), V3((0.10, 0.90, 0.30))), None), hint=(0.60, 0.25, -0.75), nod=0.16, face=dict(gaze=(0.0, -0.25), smile=-0.12, lids=1.0 - blink(1.4)))
        g["plug"].set([V3((0.55, -6.2, 0.02)), V3((0.75, -5.6, 0.05)), c + V3((0.02, 0.05, -0.50)), c + V3((0.0, 0.0, -0.20)), c - d * 0.10, c - d * 0.05, c, c + d * 0.035])
        F(0, (1.9, -4.5, 2.0), (1.0, -5.8, 1.2), 0.7, 20, PALE)
        F(1, (0.2, -4.6, 2.2), (1.0, -5.8, 1.2), 0.6, 14, PINK)
        hero, wide = c + d * 0.07, 0.9
    elif w == "sock":
        light(0.80)
        s = V3((0.62, -6.588, 0.34))
        dr = 0.010 * S(2.2 * (t - t0)) * math.exp(-0.8 * (t - t0))
        g["plug"].set([V3((0.10, GY - 0.33, 0.10)), V3((0.20, -5.95, 0.01)), V3((0.55, -5.85, 0.007)), V3((1.00, -6.05, 0.007)), V3((0.95, -6.35, 0.007)), V3((0.80 + dr, -6.40, 0.009)), V3((0.70 + dr, -6.42, 0.019)), V3((0.665 + dr, -6.43, 0.019))])
        F(0, (1.6, -5.2, 1.5), s, 0.6, 15, PALE)
        F(1, (0.2, -5.6, 1.6), s, 0.5, 8, PINK)
        hero, wide = s, 0.8

    # ================================================================ turn around
    elif w in ("turn", "notic", "pick", "please", "forget"):
        light(0.64)
        X, a = (0.0, -4.30), PI
        lk = turned(X, cam)
        lk = lk if lk > 0 else lk + 2 * PI
        kw = dict(face=dict(smile=0.0, gaze=(0, 0), lids=1.0 - blink(0.8)))
        hh, sg, e = None, ("rest", "rest"), 9.0
        if w == "turn":
            a = PI * ease(t, T("turned") - 0.05, T("turned") + 0.85)
            q = ease(t, T("saw") - 0.15, T("saw") + 0.15)
            j = lips("f1") * q
            wd = 0.9 * S(3.4 * (t - T("turned"))) * (1 - q) * ease(t, T("turned") + 0.5, T("turned") + 0.8)
            kw = dict(head=(0.55 * ease(t, T("turned") - 0.15, T("turned") + 0.25) * (1 - ease(t, T("turned") + 0.5, T("turned") + 0.95))) + 0.35 * wd, face=dict(smile=-0.08 * q, lids=1.0 + 0.16 * q - blink(0.8) * (q < 0.05), jaw=j, gaze=(0.35 * wd, 0.0)))
            film, e = 0.55 * ease(t, T("saw") - 0.10, T("you1") + 0.30), 9.0 * ease(t, T("turned") + 0.4, T("saw"))
        elif w == "notic":
            q = ease(t, T("noticed") + 0.10, T("noticed") + 0.45)
            kw = dict(head=0.30 * (1 - q), lean=0.05 * q, face=dict(gaze=(0.4 * (1 - q), 0), lids=1.05 - blink(2.0), jaw=lips("f2"), smile=0.05))
            film = 0.55
        elif w == "pick":
            q = ease(t, T("f3") - 0.10, T("f3") + 0.22)
            hh = (((-0.262 + 0.152 * q, -0.03 - 0.350 * q, 0.80 + 0.375 * q), (0.05, -0.12 - 0.86 * q, -0.99 + 1.05 * q), (0.98 - 0.70 * q, 0.05, -0.05 - 0.90 * q)), None)
            sg = ("point" if q > 0.3 else "rest", "rest")
            kw = dict(hint=(0.60, 0.25, -0.75), face=dict(jaw=lips("f3"), lids=1.05 - blink(2.4), smile=-0.05), nod=0.05)
            film = 0.55
        elif w == "please":
            q = ease(t, T("please") - 0.20, T("please") + 0.20)
            hh = (((-0.262 + 0.120 * q, -0.03 - 0.330 * q, 0.80 + 0.420 * q), (0.05 - 0.05 * q, -0.12, -0.99 + 1.97 * q + 0.001), (0.98 * (1 - q), -1.0 * q + 0.02, -0.05)), None)
            sg = ("open" if q > 0.3 else "rest", "rest")
            kw = dict(hint=(0.60, 0.25, -0.75), lean=0.06, nod=-0.02, face=dict(jaw=lips("g1"), lids=1.08 - blink(0.3), smile=-0.30))
            film = 0.55
        else:                                                   # it goes out of the face, and then the kid turns back
            q = ease(t, T("forget") + 0.05, T("forget") + 0.75)
            b = ease(t, T("forget") + 0.95, t1 - 0.05)
            a = PI * (1 - b)
            if q < 0.999:
                hh = (((-0.142 - 0.120 * q, -0.36 + 0.330 * q, 1.220 - 0.420 * q), (0.05 * q, -0.12, 0.981 - 1.97 * q), (0.98 * q, -0.98 * (1 - q) + 0.02, -0.05)), None)
            sg = ("open" if q < 0.6 else "rest", "rest")
            kw = dict(hint=(0.60, 0.25, -0.75), lean=0.06 * (1 - q), blank=q > 0.5, face=dict(jaw=lips("g1") * (1 - q), lids=1.05 - 0.05 * q - (blink(0) * 0 + max(0.0, 1 - abs(q - 0.5) / 0.35)) * 0.9, smile=-0.30 * (1 - q)))
            film = 0.55 * (1 - b)
        if w != "turn":
            a = a if w == "forget" else lk
        kid(me, *X, a, hands=hh, signs=sg, **kw)
        F(0, cam + V3((0.10, 0.10, 0.12)), (0.0, -4.3, 1.18), 0.5, e, GREEN)
        F(1, (1.5, -2.7, 2.2), (0.0, -4.3, 1.1), 0.8, 22, PALE)
        F(2, (-1.6, -4.7, 2.2), (0.0, -4.3, 1.2), 0.6, 24, PINK)
        hero, wide = (0.0, -4.21, 1.22), 0.7
    elif w == "back":                                           # the others go on, and then they go back
        light(0.66)
        tb = T("backwards") - 0.12
        s = 0.62 * (min(t, tb) - t0) - 1.05 * max(0.0, t - tb)
        kid(g["ka"], -1.02, -1.55 - s, 0.05, step=s, blank=True), kid(g["kb"], 0.92, -1.75 + s, PI, step=s, blank=True), kid(g["kc"], 0.42, 0.10 - s, -0.03, step=s, blank=True)
        X = (0.0, -3.30)
        kid(me, *X, turned(X, cam), face=dict(lids=1.06 - blink(1.0), smile=-0.05, jaw=lips("f2")))
        F(0, cam + V3((0.10, -0.10, 0.12)), (0.0, -3.3, 1.18), 0.5, 5, GREEN)
        F(1, (0.9, -4.9, 1.7), (0.0, -3.1, 1.1), 0.9, 30, PALE)
        F(2, (0.0, 1.6, 2.6), (0.0, -1.4, 0.9), 1.4, 60, PINK)
        film = 0.55
        hero, wide = (0.0, -3.38, 1.20), 0.45

    if film and film > 0.01:                                    # we are the glass: what stands on it, from behind
        Q_ = M.blank(0.02)
        M.write(Q_, "LEVEL 2", 5, 0.85)
        M.frame(Q_, 0.5)
        g["front"].set(CM, f["lens"], Q_[::-1, ::-1], 0.34 * film)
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
    import arcade as M
    mesh = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    man = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.name.startswith("dgray")] + mesh(M.fam(q["man"].g.root)) + mesh(M.fam(q["man"].h.root))
    return dict(me=mesh(q["me"].objs()), ka=mesh(q["ka"].objs()), kb=mesh(q["kb"].objs()), kc=mesh(q["kc"].objs()), man=list({o.name: o for o in man}.values()), arm=mesh(M.fam(q["arm"].h.root)) + [q["arm"].o],
                game=mesh(q["game"].p)), ("fill", "ar_front", "ar_screen", "ar_coin", "ar_pg", "ar_cable", "ar_pn", "ar_pt", "ar_pe")

CAPS, RIDE = [("5.10", "6.80", 1690)], []
CHOICES = [dict(id="c1", title="WHAT DO YOU DO?", a="PRESS START", b="WALK AWAY", wrong="a", rewind="rw1", again="e1-0.10"),
           dict(id="c2", title="WHAT DO YOU DO?", a="PULL THE PLUG", b="TURN AROUND", wrong="a", rewind="rw2", again="f1-0.10")]
BLACK = [("got1+1.60", "rw1"), ("got2+1.60", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+1.75", "rw2")]
PAIRS = [("me", "ka"), ("me", "kb"), ("me", "kc"), ("ka", "kb"), ("ka", "kc"), ("kb", "kc"), ("me", "game"), ("man", "game"), ("arm", "game"), ("ka", "game"), ("kb", "game"), ("kc", "game")]

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.5, fadein=0.01, **k):
    """What the arcade hums to itself, bars 0..7 of 1.92 s."""
    return ("tune101", at, to, vol, dict(loop=False, start=0.02 + 1.92 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.9, fadein=0.05, **k):
    """The same chip at night, bars 0..3 of 3.84 s."""
    return ("low101", at, to, vol, dict(loop=False, start=0.02 + 3.84 * bar, fade=fade, fadein=fadein, **k))


ROOM = lambda a, b, v=0.22, start=0.0, **k: ("room101", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
HUM = lambda a, b, v=0.16, start=0.0, **k: ("hum101", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MORN = lambda a, b, v=0.26, start=0.0, **k: ("day101", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
STEP = lambda a, b, v=0.34, start=0.0, **k: ("walk101", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731

MIX = [
    # there's a new game
    ROOM("0", "b1-0.25", 0.24, 0.5), HUM("0", "nobody1-0.30", 0.08, 0.0, fadein=0.5), HUM("nobody1-0.30", "b1-0.25", 0.18, 2.0), tune("0", "nobody1-0.35", 0.20, 0, 0.3), low("nobody1-0.30", "b1-0.20", 0.20, 0, 0.3),
    # no name, no slot, always one
    ROOM("b1-0.25", "b2-0.25", 0.18, 4.0), HUM("b1-0.25", "slot-0.35", 0.18, 5.0), tune("b1-0.10", "slot-0.40", 0.14, 4, 0.3), one("slide101", "slot-0.02", 1.1, 0.50, 0.0), one("tick101", "slot+0.98", 0.5, 0.30, 0.02), one("tick101", "slot+1.72", 0.5, 0.62, 0.02), one("tick101", "slot+1.98", 0.5, 0.52, 0.02),
    *[one("night101", f"always1{0.27 + 0.62 * i:+.2f}", 1.5, 0.20, 1.3, start=0.0) for i in range(4)], low("always1-0.30", "b2-0.30", 0.14, 1, 0.3),
    # ask them how it was
    ROOM("b2-0.25", "b3-0.25", 0.20, 1.0), one("tap101", "ask0+0.30", 0.6, 0.60, 0.03), low("ask0+1.10", "same-0.35", 0.12, 2, 0.4), *[one("halt101", f"same{0.02 + 0.22 * i:+.2f}", 0.7, 0.22, 0.02, rate=(1.0, 1.122, 1.26)[i]) for i in range(3)], low("k1-0.15", "b3-0.20", 0.20, 0, 0.4),
    # the man in the gray coat
    ROOM("b3-0.25", "b4-0.25", 0.16, 6.0), one("home_door", "b3-0.10", 2.2, 0.22), ("man101", "week-0.10", "opens-0.30", 0.42, dict(LOOP, start=0.0)), one("back101", "opens-0.12", 2.5, 0.60, 0.06), HUM("opens+0.40", "money-0.35", 0.26, 3.0, fadein=0.3),
    one("lay101", "money+0.42", 1.4, 0.46, 0.03), low("money-0.30", "writes-0.30", 0.12, 1, 0.3), one("pen101", "writes-0.10", 1.35, 0.56, 0.0, fade=0.1), low("writes+0.70", "b4-0.20", 0.18, 3, 0.4),
    # nobody in line
    ROOM("b4-0.25", "c1-0.28", 0.15, 8.0), STEP("b4-0.20", "said1-0.35", 0.42, 0.0), HUM("b4-0.25", "said1-0.35", 0.10, 0.0, fadein=0.5), HUM("said1-0.35", "c1-0.28", 0.24, 4.0), one("press101", "press1-0.05", 1.0, 0.36, 0.02), one("start101", "start1-0.05", 1.4, 0.40, 0.02, fade=0.4),
    # what do you do?
    ROOM("c1-0.28", "w1-0.10", 0.12, 2.0), HUM("c1-0.28", "w1-0.10", 0.20, 6.0), low("c1-0.28", "w1-0.10", 0.24, 0, 0.2),
    # and then it was morning
    HUM("w1-0.10", "morning-0.30", 0.22, 1.0), one("button101", "pressed+0.17", 0.6, 0.85, 0.03), one("night101", "morning-0.30", 1.5, 0.46, 1.3), MORN("morning-0.32", "got1-0.15", 0.34, 3.0), HUM("got1-0.15", "got1+1.60", 0.26, 2.0), one("over101", "got1+0.05", 1.55, 0.66, 0.02, fade=0.1),
    ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE),
    # I walked away
    ROOM("e1-0.10", "m2-0.15", 0.20, 3.0), STEP("e1-0.10", "behind1+0.48", 0.27, 0.0), tune("e1", "behind1-0.10", 0.15, 2, 0.4), HUM("behind1+0.20", "m2-0.15", 0.16, 0.0, fadein=0.4), low("behind1+0.35", "m2-0.10", 0.14, 2, 0.2),
    HUM("m2-0.15", "e2-0.25", 0.22, 2.0), one("good101", "good-0.02", 1.4, 0.30, 0.02, fade=0.4), one("level101", "level2-0.10", 1.75, 0.34, 0.02, fade=0.4),
    # on the screen
    HUM("e2-0.25", "machine1-0.35", 0.22, 4.0), low("e2-0.15", "machine1-0.35", 0.16, 0, 0.3), ("pix101", "kid1", "machine1-0.35", 0.38, dict(ONE, fade=0.05)), ROOM("machine1-0.35", "stop2-0.25", 0.20, 5.0), STEP("machine1-0.35", "stop1+0.10", 0.44, 0.0),
    HUM("stop2-0.25", "hand1-0.30", 0.22, 1.0), ("pix101", "stop2-0.25", "stop2+0.04", 0.38, dict(ONE, fade=0.03)), one("halt101", "stop2+0.06", 0.7, 0.56, 0.02), ROOM("hand1-0.30", "sodid-0.25", 0.18, 7.0), one("cloth101", "hand1-0.05", 0.6, 0.46), HUM("sodid-0.25", "e4-0.25", 0.22, 6.0),
    one("halt101", "sodid+0.25", 0.7, 0.60, 0.02, rate=1.122), low("stop1+0.10", "e4-0.25", 0.15, 1, 0.3),
    # somebody was playing us
    ROOM("e4-0.25", "somebody1-0.30", 0.14, 2.0), low("e4-0.20", "somebody1-0.20", 0.14, 2, 0.4), ROOM("somebody1-0.30", "c2-0.28", 0.18, 9.0), one("up101", "somebody1-0.05", 2.4, 0.42, 0.0, fade=0.3),
    ROOM("c2-0.28", "w2-0.10", 0.10, 1.0), HUM("c2-0.28", "w2-0.10", 0.20, 3.0), low("c2-0.28", "w2-0.10", 0.24, 1, 0.2),
    # never plugged in
    ROOM("w2-0.10", "never1-0.30", 0.12, 4.0), HUM("w2-0.10", "never1-0.30", 0.16, 0.0), ("pull101", "pulled-0.10", "tried-0.25", 0.66, dict(ONE, fade=0.08)), one("plug101", "tried+0.10", 0.9, 0.40, 0.03, rate=1.1), low("tried-0.10", "never1-0.30", 0.14, 3, 0.2), HUM("never1-0.30", "got2+1.60", 0.30, 5.0),
    one("plug101", "never1-0.24", 0.9, 0.50, 0.03), one("nice101", "got2+0.05", 1.55, 0.66, 0.02, fade=0.1), ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE),
    # and I saw you
    ROOM("f1-0.10", "saw", 0.18, 2.0), one("cloth101", "turned+0.02", 0.7, 0.34), HUM("saw-0.40", "f2-0.25", 0.18, 3.0, fadein=0.4), one("see101", "saw+0.02", 3.1, 0.58, 1.3, fade=0.5), low("you1+0.35", "f2-0.10", 0.13, 0, 0.3),
    # everything ran backwards
    ROOM("f2-0.25", "backwards-0.12", 0.18, 5.0), one("rew101", "backwards-0.12", 1.85, 0.46, fade=0.15), HUM("noticed-0.30", "f3-0.25", 0.18, 1.0), low("noticed-0.10", "f3-0.20", 0.15, 2, 0.3),
    # you picked. he wrote it down
    ROOM("f3-0.25", "m3-0.25", 0.13, 7.0), one("cloth101", "f3-0.10", 0.7, 0.40), low("picked-0.20", "wrote-0.30", 0.16, 3, 0.3), one("pen101", "wrote-0.25", 1.4, 0.62, 0.0, fade=0.1, start=0.4),
    HUM("m3-0.25", "g1-0.25", 0.22, 2.0), one("high101", "score-0.28", 2.0, 0.40, 0.02, fade=0.3),
    # please don't play again
    HUM("g1-0.25", "forget-0.05", 0.20, 4.0), one("palm101", "please-0.02", 0.8, 0.66, 0.03), low("g1-0.20", "forget-0.10", 0.17, 0, 0.3), one("off101", "forget+0.10", 2.3, 0.50, 0.0, fade=0.4), ROOM("forget+1.0", "over1-0.55", 0.14, 0.0, fadein=0.5),
    ROOM("over1-0.55", "end", 0.24, 10.0), tune("over1-0.45", "end", 0.20, 7, 0.05), HUM("over1-0.55", "end", 0.08, 0.0),
]
SOUND = dict(drone=[("0", 0.0), ("nobody1", 0.05), ("b1", 0.03), ("b2-0.25", 0.0), ("same", 0.05), ("b3", 0.02), ("opens", 0.06), ("b4", 0.02), ("said1", 0.08), ("c1", 0.10), ("w1", 0.05), ("morning", 0.0), ("got1", 0.14), ("rw1", 0.0), ("e1", 0.03), ("behind1", 0.08), ("e2", 0.06), ("stop1", 0.08),
                    ("e4", 0.09), ("somebody1", 0.12), ("c2", 0.10), ("w2", 0.05), ("never1", 0.12), ("got2", 0.14), ("rw2", 0.0), ("f1", 0.04), ("saw", 0.10), ("f2", 0.06), ("noticed", 0.08), ("f3", 0.06), ("m3", 0.08), ("g1", 0.08), ("forget", 0.05), ("over1", 0.0), ("end", 0.0)],
             booms=[("sodid+0.25", 0.16), ("us1", 0.24), ("never1", 0.18), ("saw", 0.30), ("score", 0.12)], heart=[("c1", "w1-0.10"), ("c2", "w2-0.10")], sting=[])
EP = dict(
    slug="highscore", look="kineskop", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=CHOICES,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    gap=0.66,
    say=[
        dict(id="a1", text="There's a new game at our arcade. ... Nobody remembers playing it.", pre=0.40, post=0.50, marks={"game1": "game", "arcade1": "arcade", "nobody1": "Nobody", "playing1": "playing"}),
        dict(id="b1", text="It has no name. It has no slot for the coins. ... And there's always somebody standing there.", post=0.40, marks={"name1": "name", "slot": "slot", "always1": "always", "standing": "standing"}),
        dict(id="b2", text="Ask them how it was. ... They all say the same thing.", post=0.30, marks={"ask0": "Ask", "same": "same"}),
        dict(id="k1", voice="kid101", text="I was just about to start.", post=0.60, marks={"about1": "about"}),
        dict(id="b3", text="Once a week, a man in a gray coat opens the back. ... He doesn't take any money. ... He just writes something down.", post=0.55,
             marks={"week": "week", "coat": "coat", "opens": "opens", "money": "money", "writes": "writes"}),
        dict(id="b4", text="On Friday, there was nobody in line. ... And it said,", post=0.35, marks={"friday": "Friday", "line1": "line", "said1": "said"}),
        dict(id="m1", voice="mach101", text="Press start.", post=0.45, marks={"press1": "Press", "start1": "start"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="I pressed it. ... And then it was morning. ... And I was just about to start.", pre=0.10, post=0.35, marks={"pressed": "pressed", "morning": "morning", "about2": "about"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="I walked away. ... And behind me, it said,", post=0.30, marks={"walked": "walked", "behind1": "behind"}),
        dict(id="m2", voice="mach101", text="Good. ... Level two.", post=0.55, marks={"good": "Good", "level2": "Level"}),
        dict(id="e2", text="On the screen, there was an arcade. ... And a kid, walking away from a machine.", post=0.40, marks={"screen1": "screen", "arcade2": "arcade", "kid1": "kid", "machine1": "machine"}),
        dict(id="e3", text="I stopped. ... The kid stopped. ... I put my hand up. ... So did the kid.", post=0.60, marks={"stop1": "stopped", "stop2": "stopped@2", "hand1": "hand", "sodid": "So"}),
        dict(id="e4", text="Nobody ever played that game. ... Somebody was playing us.", post=0.55, marks={"nobody2": "Nobody", "somebody1": "Somebody", "us1": "us"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="I pulled the plug. ... I mean, I tried. ... It was never plugged in.", pre=0.10, post=0.45, marks={"pulled": "pulled", "tried": "tried", "never1": "never"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="f1", text="I turned around. ... And I saw you.", post=0.90, marks={"turned": "turned", "saw": "saw", "you1": "you"}),
        dict(id="f2", text="Twice tonight, everything ran backwards. ... Nobody noticed but me.", post=0.40, marks={"twice": "Twice", "backwards": "backwards", "noticed": "noticed"}),
        dict(id="f3", text="You picked. ... And he wrote it down.", post=0.60, marks={"picked": "picked", "wrote": "wrote"}),
        dict(id="m3", voice="mach101", text="New high score.", post=0.50, marks={"score": "score"}),
        dict(id="g1", text="Please don't play again. ... Every time you do, I forget everything. ... And I have to start over.", post=0.45, marks={"please": "Please", "again1": "again", "forget": "forget", "over1": "over"}),
        dict(id="tip", hold=0.08),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

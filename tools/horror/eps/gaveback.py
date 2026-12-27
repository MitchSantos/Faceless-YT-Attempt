"""Nightmare Minutes EP90, told: The Hook, Given Back (after "The Hook", the oldest story there is about a parked car). No gore; the man with the hook is the nicest person in it.
Rule for the pictures: red belongs to people (the car, a cap, a mug). Whatever was out there is only ever dark, wet and in the way of the light."""
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -150 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            k = ease(t, a, b)
            return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return keys[-1][1]


def line(t, *keys):
    """Straight from one to the next."""
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            return p + (q - p) * max(0.0, (t - a) / (b - a))
    return keys[-1][1]


SHOTS = (("0", "back1-0.30", "hook"), ("back1-0.30", "b1-0.25", "return"), ("b1-0.25", "shooting-0.45", "lake"), ("shooting-0.45", "b2-0.25", "stars"), ("b2-0.25", "walks-0.40", "told"), ("walks-0.40", "tries-0.35", "walks"),
         ("tries-0.35", "b3-0.30", "tries"), ("b3-0.30", "all1-0.25", "dark"), ("all1-0.25", "b4-0.20", "front"), ("b4-0.20", "home1-1.05", "calm"), ("home1-1.05", "home1-0.08", "race"), ("home1-0.08", "c1-0.15", "home"),
         ("c1-0.15", "handle-0.25", "there"), ("handle-0.25", "c2-0.35", "swing"), ("c2-0.35", "k1-0.15", "mom"), ("k1-0.15", "d1-0.30", "coffee"), ("d1-0.30", "walt1-0.35", "drive"), ("walt1-0.35", "d2-0.35", "boats"),
         ("d2-0.35", "d3-0.30", "holding"), ("d3-0.30", "ours-0.35", "his"), ("ours-0.35", "k2-0.20", "ours"), ("k2-0.20", "d4-0.20", "mine"), ("d4-0.20", "one2-0.25", "walked"), ("one2-0.25", "had-0.25", "one"),
         ("had-0.25", "d5-0.35", "five"), ("d5-0.35", "k3-0.40", "tap"), ("k3-0.40", "e1-0.35", "amber"), ("e1-0.35", "from2-0.15", "wall"), ("from2-0.15", "four2-0.30", "rip"), ("four2-0.30", "e2-0.25", "four"),
         ("e2-0.25", "hung-0.45", "door"), ("hung-0.45", "k4-0.25", "hang"), ("k4-0.25", "e3-0.75", "dropped"), ("e3-0.75", "f1-0.35", "took"), ("f1-0.35", "lets-0.30", "people"), ("lets-0.30", "nobody-0.35", "lets"),
         ("nobody-0.35", "g1-0.35", "nobody"), ("g1-0.35", "got-0.35", "drove"), ("got-0.35", "closed+0.32", "got"), ("closed+0.32", "end", "good"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b) or w == "good":
            return w, T(a), T(b)


LX, WX, RX = 1000.0, 2000.0, 3000.0                             # the lake, the boathouse, the road (tackle.py); our driveway is at 0
FIRST = ((2.02, 0.46, 0.99), (0.93, 0.055, 0.745), 60)          # the first picture, and the last one
SLAM = 0.45                                                     # after "closed" the door shuts
V1, V2 = 8.5, 6.6                                               # metres a second: back to return it, to the boathouse


def swing(T, t):
    """It swings since the door was shut; the first picture goes on where the last one stops."""
    s = t - T("closed") - SLAM if t > T("g1") else t + T("end") - T("closed") - SLAM
    return 0.0 if s < 0 else 0.50 * math.exp(-0.26 * s) * math.sin(2 * math.pi * 1.02 * s) * min(1.0, s / 0.08)


def claws(T, t):
    """How far along the wall the four claws are (the wall runs from y = 0 to 6)."""
    return line(t, (T("from2") - 0.05, 0.45), (T("all2") - 0.15, 2.10), (T("front2") + 0.55, 5.35))


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="gaveback"))
    r0 = T("back1") - 0.30
    A = dict(
        hook=[("0", *FIRST), ("1", (2.52, 0.80, 1.13), (0.92, -0.02, 0.76), 46)],
        lake=[("0", (LX + 1.5, -9.4, 1.9), (LX - 0.2, 5.0, 1.75), 27), ("1", (LX + 1.2, -8.9, 2.4), (LX - 0.1, 8.0, 3.6), 26)],
        stars=[("0", (LX - 2.7, -4.3, 0.95), (LX + 0.7, 5.0, 4.6), 22), ("1", (LX - 2.7, -4.2, 1.00), (LX + 0.7, 5.0, 5.2), 22)],
        told=[("0", (LX + 0.40, 0.20, 1.17), (LX - 0.36, 0.0, 1.15), 27), ("1", (LX + 0.30, 0.18, 1.18), (LX - 0.36, 0.0, 1.17), 28)],
        walks=[("0", (LX + 8.6, -5.4, 1.75), (LX - 0.2, 0.3, 1.05), 38), ("1", (LX + 7.3, -4.4, 1.62), (LX - 0.1, 0.2, 1.05), 38)],
        tries=[("0", (LX + 0.22, 0.60, 1.20), (LX + 0.56, -0.10, 1.03), 25), ("1", (LX + 0.26, 0.54, 1.19), (LX + 0.58, -0.10, 1.01), 26.5)],
        dark=[("0", (LX - 0.46, 0.44, 1.21), (LX + 0.74, -1.10, 1.06), 20), ("from1-0.10", (LX - 0.44, 0.38, 1.20), (LX + 0.74, -1.05, 1.06), 20.5), ("1", (LX - 0.42, 0.34, 1.20), (LX + 0.74, -0.80, 1.06), 21)],
        front=[("0", (LX - 0.24, 0.26, 1.13), (LX + 0.50, -0.09, 1.07), 29), ("1", (LX - 0.18, 0.24, 1.12), (LX + 0.50, -0.09, 1.08), 32)],
        calm=[("0", (LX - 0.20, 0.62, 1.22), (LX - 0.38, -0.06, 1.14), 30), ("1", (LX - 0.22, 0.56, 1.21), (LX - 0.38, -0.06, 1.15), 32)],
        race=[("0", (LX + 4.4, -7.6, 0.72), (LX + 0.2, 0.5, 0.95), 26), ("1", (LX + 4.5, -7.6, 0.72), (LX + 0.3, -8.6, 0.95), 24)],
        home=[("0", (-1.55, 5.35, 0.62), (0.30, -2.0, 0.85), 25), ("1", (-1.60, 5.40, 0.66), (0.30, -0.6, 0.90), 26)],
        there=[("0", (3.60, 2.70, 1.92), (1.12, -0.28, 1.08), 37), ("1", (3.40, 2.52, 1.86), (1.14, -0.30, 1.06), 39)],
        swing=[("0", (1.52, 1.30, 0.96), (1.13, -0.55, 1.02), 31), ("1", (1.50, 1.22, 0.96), (1.13, -0.55, 1.03), 33)],
        mom=[("0", (2.02, -1.75, 1.50), (1.92, 0.30, 1.44), 40), ("1", (2.00, -1.60, 1.50), (1.92, 0.30, 1.46), 43)],
        coffee=[("0", (2.02, -1.35, 1.33), (1.86, 0.20, 1.30), 40), ("coffee1-0.2", (2.01, -1.28, 1.31), (1.85, 0.16, 1.27), 41), ("1", (2.01, -1.25, 1.31), (1.85, 0.14, 1.27), 41)],
        drive=[("0", (RX + 2.5, 15.5, 1.05), (RX - 0.1, 0.0, 1.45), 33), ("1", (RX + 2.6, 15.2, 1.05), (RX + 0.1, 3.0, 1.20), 33)],
        boats=[("0", (WX + 2.0, 14.6, 1.75), (WX - 0.40, 6.0, 1.80), 32), ("1", (WX + 1.1, 13.3, 1.70), (WX - 0.70, 6.0, 1.70), 33)],
        holding=[("0", (WX + 0.20, 3.18, 1.32), (WX + 0.40, 2.20, 1.20), 47), ("coffee2+0.05", (WX + 0.20, 3.16, 1.34), (WX + 0.40, 2.18, 1.22), 48), ("coffee2+1.00", (WX + 0.22, 3.14, 1.52), (WX + 0.36, 1.98, 1.60), 44), ("1", (WX + 0.22, 3.12, 1.53), (WX + 0.36, 1.98, 1.61), 45)],
        his=[("0", (WX + 0.02, 2.00, 1.36), (WX - 0.29, 3.62, 1.20), 31), ("1", (WX - 0.02, 2.08, 1.34), (WX - 0.30, 3.62, 1.18), 33)],
        ours=[("0", (WX + 0.31, 3.12, 1.40), (WX + 0.30, 2.42, 0.93), 38), ("1", (WX + 0.31, 3.08, 1.38), (WX + 0.30, 2.42, 0.93), 41)],
        mine=[("0", (WX + 0.22, 3.05, 1.56), (WX + 0.35, 1.96, 1.50), 52), ("1", (WX + 0.23, 2.98, 1.56), (WX + 0.35, 1.96, 1.51), 55)],
        walked=[("0", (WX + 10.0, 4.4, 1.55), (WX + 6.8, 0.2, 1.00), 34), ("1", (WX + 9.8, 4.1, 1.50), (WX + 6.8, 0.8, 1.00), 35)],
        one=[("0", (WX + 7.66, 1.72, 0.98), (WX + 6.76, 0.83, 0.70), 44), ("1", (WX + 7.62, 2.00, 0.96), (WX + 6.76, 1.12, 0.70), 46)],
        five=[("0", (WX + 7.62, 0.80, 0.84), (WX + 6.72, 0.06, 0.66), 52), ("1", (WX + 7.72, 0.90, 0.88), (WX + 6.72, 0.06, 0.66), 42)],
        tap=[("0", (WX + 0.70, 3.30, 1.26), (WX + 0.15, 2.20, 1.17), 35), ("1", (WX + 0.66, 3.22, 1.26), (WX + 0.17, 2.18, 1.19), 36.5)],
        amber=[("0", (WX + 0.03, 1.60, 1.50), (WX + 0.12, 3.10, 1.72), 25), ("1", (WX + 0.03, 1.66, 1.50), (WX + 0.13, 3.10, 1.73), 26)],
        wall=[("0", (WX + 1.75, 3.10, 1.70), (WX - 2.6, 3.02, 1.30), 19), ("1", (WX + 1.60, 3.06, 1.68), (WX - 2.6, 2.95, 1.30), 20)],
        four=[("0", (WX - 0.72, 2.30, 1.42), (WX - 2.20, 3.72, 1.32), 26), ("1", (WX - 0.78, 2.36, 1.42), (WX - 2.20, 3.80, 1.33), 27)],
        door=[("0", (WX - 0.45, 3.05, 1.54), (WX - 1.72, 5.70, 1.34), 28), ("1", (WX - 0.55, 3.25, 1.54), (WX - 1.74, 5.70, 1.36), 30)],
        hang=[("0", (WX - 1.42, 7.55, 1.60), (WX - 1.76, 5.78, 1.47), 40), ("1", (WX - 1.44, 7.42, 1.58), (WX - 1.76, 5.78, 1.45), 42)],
        dropped=[("0", (WX - 1.36, 7.85, 2.50), (WX - 1.84, 5.62, 1.47), 42), ("1", (WX - 1.38, 7.72, 2.45), (WX - 1.84, 5.62, 1.47), 44)],
        took=[("0", (WX - 1.46, 7.62, 1.52), (WX - 1.74, 5.78, 1.52), 38), ("gently", (WX - 1.46, 7.66, 1.52), (WX - 1.76, 5.82, 1.58), 37), ("1", (WX - 1.46, 7.70, 1.50), (WX - 1.80, 5.90, 1.68), 36)],
        people=[("0", (LX - 0.5, -6.0, 1.15), (LX + 0.05, 1.0, 1.36), 52), ("1", (LX - 0.4, -5.2, 1.18), (LX + 0.05, 1.0, 1.34), 52)],
        lets=[("0", (LX - 0.25, -1.55, 1.52), (LX + 0.0, 1.0, 1.42), 38), ("1", (LX - 0.22, -1.35, 1.52), (LX + 0.0, 1.0, 1.44), 40)],
        nobody=[("0", (LX + 2.9, -4.4, 1.25), (LX - 0.3, 3.5, 1.85), 30), ("1", (LX + 2.7, -4.7, 1.30), (LX - 0.3, 3.5, 1.95), 30)],
        got=[("0", (3.55, -2.95, 1.42), (1.10, 0.10, 1.28), 33), ("1", (3.45, -2.86, 1.42), (1.12, 0.06, 1.28), 34)],
        good=[("0", (1.98, 0.42, 0.985), (0.94, 0.06, 0.755), 58), ("1", *FIRST)],
    )
    del r0
    MOVE = {"return": lambda t, t0: ((RX + 0.04, 2.02 + V1 * (t - t0), 1.36), (RX + 0.0, 0.0 + V1 * (t - t0), 1.055), 35 + 1.2 * (t - t0)),
            "rip": lambda t, t0: ((WX - 1.42 + 0.14 * ease(t, t0, t0 + 2.5), max(0.35, claws(T, t) - 1.32), 1.58), (WX - 2.56, claws(T, t) - 0.10, 1.44), 27),
            "drove": lambda t, t0: ((RX + 1.25, -7.6 + 1.7 * (t - t0), 1.62), (RX - 0.05, 0.0 + 2.2 * (t - t0), 1.72), 33)}
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        if w in MOVE:
            n = max(2, int((t1 - t0) / 0.2) + 1)
            for i in range(n):
                t = t0 + (t1 - 0.002 - t0) * i / (n - 1)
                p, q_, ln = MOVE[w](t, t0)
                out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 else ()))))
            continue
        for i, (k, p, q_, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
    return out


def build(st):
    import bpy
    import birch as BI
    import canot as CN
    import nstage
    import tackle as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 2400
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as it is seen, and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    M.crook()
    st.got = {}
    st.make = dict(
        car=lambda: M.Wagon(m, sc), claw=lambda: M.Claw(m), home=lambda: M.Home(m), look=lambda: M.Lookout(m), shorel=lambda: M.Shore(m, LX), shorew=lambda: M.Shore(m, WX, 6.6, -0.5, 2, "hk_lakb"), road=lambda: M.Road(m),
        shed=lambda: M.Shed(m), rip=lambda: M.Rip(m), me=lambda: M.me_(m), dee=lambda: M.dee_(m), mom=lambda: M.mom_(m), walt=lambda: M.Walt(m), cup=lambda: M.mug(m, "hk_cup2", "hk_hullb"), pour=lambda: M.Pour(m), paw=lambda: M.Paw(m), hump=lambda: M.Hump(m),
        torch=lambda: M.torch_(m), streak=lambda: M.Streak(m), stars=lambda: CN.stars(7, 1500), puf=lambda: M.E.Puffs("hk_puf", 26, True))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(5)]
    st.pts = [M.BZ.lamp(f"lamp{k}", "POINT", (1, 1, 1), 0.0, 0.05) for k in range(2)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.0))
    st.says, st.saym = BI.words("gaveback", ("k2", "k3", "k4")), BI.words("gaveback", ("k1",))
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


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


def animate(st, f):
    import birch as BI
    import boto as BT
    import tackle as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = f["cam"].translation.copy()
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.9) - 2.1) / 0.10)    # noqa: E731
    P = lambda x, y, z: V3((x, y, z))    # noqa: E731
    off_ = lambda q: q.set(False)    # noqa: E731
    none = lambda q: q.set()    # noqa: E731
    hide = lambda q: q.hide()    # noqa: E731

    def far(q):
        q.matrix_world = M.FAR

    def kid_off(q):
        q.hide()
        M.BC.legs(q, True)
    away = dict(car=none, claw=none, home=lambda q: (off_(q), [setattr(o, "matrix_world", M.FAR) for o in q.fly]), look=off_, shorel=off_, shorew=off_, road=off_, shed=none, rip=none, me=kid_off, dee=kid_off, mom=hide, walt=hide, cup=far, pour=none, paw=none, hump=none, torch=far, streak=hide,
                stars=lambda q: setattr(q, "hide_render", True), puf=hide)
    for k, q in st.got.items():
        away[k](q)

    def need(k):
        if k not in st.got:
            q = st.make[k]()
            st.got[k] = q
            away[k](q)
            calm()
        return st.got[k]

    for a in st.area + st.pts:
        a.data.energy, a.visible_glossy = 0, False
    st.sun.data.energy = 0.0
    m = st.m
    m["hk_wink"].default_value, m["hk_porchk"].default_value, m["hk_bulbk"].default_value, m["hk_torchlk"].default_value, m["hk_stark"].default_value, m["hk_flyk"].default_value = 1.6, 9.0, 14.0, 30.0, 6.0, 0.0
    for k, v in dict(fog=1.0, e=1.0, y=-90.0, z=1.35, ry=0.75, rz=1.7).items():
        m["hk_duskk"][k].default_value = v
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731
    WARM, ICE, PALE, COLD, AMB = (1.0, 0.70, 0.40), (0.50, 0.68, 1.0), (1.0, 0.92, 0.80), (0.34, 0.56, 1.0), (1.0, 0.58, 0.24)

    def PT(i, p, e, size=0.05, col=(1.0, 0.66, 0.32)):
        o = st.pts[i]
        o.location, o.data.energy, o.data.color, o.data.shadow_soft_size = p, e, col, size

    def w_(p, d, n):
        """A hand in the world: wrist, where the fingers point, where the palm looks."""
        d = V3(d).normalized()
        n = V3(n)
        return G(V3(p), d, (n - d * n.dot(d)).normalized())

    def own(M0, k, p, d, n):
        """The same in somebody's own frame."""
        R = M0.to_3x3().normalized()
        return w_(M0 @ (V3(p) * k), R @ V3(d), R @ V3(n))

    def fist(i, at, along, out, k=1.0):
        """Hand i round something that runs along `along` through `at` (the world); the knuckles look to `out`."""
        A_ = V3(along).normalized()
        F_ = V3(out)
        F_ = (F_ - A_ * F_.dot(A_)).normalized()
        n_ = A_.cross(F_) * (1, -1)[i]
        return G(tuple(V3(at) - F_ * 0.066 * k - n_ * 0.022 * k), tuple(F_), tuple(n_))
    GRIP = ((1.02, 1.05, 1.08, 1.12), 0.85)

    def light(e, col, p, q, size=0.02):
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, col, size
        st.sun.matrix_world = tr(p) @ (V3(q) - V3(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def night(ex=0.55, moon=0.9, amb=0.10, stars=True, d=(0.35, 0.30, -0.85), k=1.0):
        st.sky(tuple(k * c for c in (0.050, 0.075, 0.130)), tuple(k * c for c in (0.010, 0.016, 0.040)), 1.0), BI.mist((0.04 * k, 0.06 * k, 0.10 * k))
        st.sc.view_settings.exposure, st.amb.default_value = ex, amb
        light(moon, ICE, (0, 0, 0), d)
        need("stars").hide_render = not stars
        need("stars").location = (cam.x, cam.y, 0)

    def dusk(ex=0.45, k=1.0, amb=0.30):
        """Half an hour after the sun has gone."""
        st.sky(tuple(k * c for c in (0.68, 0.36, 0.30)), tuple(k * c for c in (0.060, 0.115, 0.260)), 1.0), BI.mist((0.27 * k, 0.22 * k, 0.27 * k))
        st.sc.view_settings.exposure, st.amb.default_value = ex, amb
        light(0.9 * k, (0.62, 0.66, 1.0), (0, 0, 0), (0.30, 0.20, -0.90), 0.3)

    KM, KD = 0.80, 1.02
    HANG = ((0.225, -0.02, 0.80), (0.05, -0.12, -0.99), (-0.98, 0.05, -0.05))

    def kid(who, x, y, a, z=0.0, hands=(None, None), sign=("hang", "hang"), legs=True, **kw):
        """me or dee: hands: None hangs; else a matrix in the world, or (wrist, fingers, palm) in its own frame."""
        q, k = need(who), dict(me=KM, dee=KD)[who]
        M0 = tr((x, y, z)) @ rot(a, 4, "Z")
        H_ = []
        for i, s in ((0, -1), (1, 1)):
            h = hands[i]
            if h is None:
                h = own(M0, k, (s * HANG[0][0], HANG[0][1], HANG[0][2]), (s * HANG[1][0], *HANG[1][1:]), (s * HANG[2][0], *HANG[2][1:]))
            elif isinstance(h, tuple):
                h = own(M0, k, *h)
            H_.append(h)
            q.g.hands[i].sign(sign[i])
        Mk = q.stand(x, y, a, z=z, hands=tuple(H_), **kw)
        M.BC.legs(q, legs)
        return Mk

    ZM, ZD = 0.510 - 0.78 * KM, 0.462 - 0.80 * KD              # how deep we sit
    says, saym = BI.talk(st.says, t), BI.talk(st.saym, t)
    KW = 1.06

    def walt(x, y, a, face=None, hook=None, left=None, lshape=None, mug=True, **kw):
        q = need("walt")
        M0 = tr((x, y, 0)) @ rot(a, 4, "Z")
        rest = lambda s: own(M0, KW, (s * 0.262, -0.03, 0.80), (s * -0.05, -0.12, -0.99), (s * -0.98, 0.05, -0.05))    # noqa: E731
        o_ = lambda h, s: rest(s) if h is None else own(M0, KW, *h) if isinstance(h, tuple) else h    # noqa: E731
        q.p.g.hands[1].set(*(lshape or ((0.22, 0.26, 0.30, 0.34), 0.15)))
        q.pose(M0, face, hands=(o_(hook, -1), o_(left, 1)), mug=mug, **kw)
        return M0

    def car(M_=None, **kw):
        q = need("car")
        q.set(M_ if M_ is not None else Matrix(), **kw)
        return q

    def home(ex=0.55, amb=0.10, porch=70, garage=60):
        night(ex, 0.9, amb)
        need("home").set(True)
        need("home").flies(t)
        PT(0, M.Home.PORCH, porch, 0.06), PT(1, M.Home.GARAGE, garage, 0.05)

    def lake(ex=0.60, moon=0.9, amb=0.12, d=(0.35, 0.30, -0.85)):
        night(ex, moon, amb, True, d)
        need("look").set(True), need("shorel").set(True)

    def shed(inside=True, outside=False, door=0.0, lamp=95, k=1.0, ex=0.45, amb=0.30, swg=(0.0, 0.0)):
        """The boathouse at dusk; k: how much of the day is left."""
        dusk(ex, k, amb)
        q = need("shed")
        q.set(inside, outside, door, swg)
        m["hk_duskk"]["e"].default_value = 1.25 * k
        if inside:
            PT(0, q.bulb(), lamp, 0.04)
        if outside:
            need("shorew").set(True)
            PT(1, (WX - 0.72, 6.34, 1.96), 26, 0.05)
        return q
    MX, MY, DX_, DY = WX - 0.50, 3.55, WX + 0.02, 3.66          # where we stand at the bench
    BX, BY = WX + 0.35, 1.84                                    # where he stands
    CAR = tr((WX + 5.8, 1.0, 0))
    hero, wide = P(0.95, 0.03, 0.75), 6.0

    if w in ("hook", "good"):
        home(0.52, 0.12)
        a = 0.36 * (1 - ease(t, T("closed") + SLAM - 0.16, T("closed") + SLAM)) + 0.012 * math.exp(-9 * max(0, t - T("closed") - SLAM)) * abs(S(26 * max(0, t - T("closed") - SLAM))) if w == "good" else 0.0
        c = car(door=(a, 0, 0, 0))
        need("claw").set(c.post(a), swing(T, t))
        F(2, (2.6, -0.5, 1.7), (0.95, 0.05, 0.75), 0.5, 20, PALE), F(3, (2.3, -0.75, 0.30), (0.95, 0.05, 0.70), 0.35, 7, ICE)
        st.area[3].visible_glossy = True
        hero, wide = P(0.97, 0.03, 0.75), 5.0
    elif w == "return":
        dusk(0.42, 0.75, 0.30)
        need("road").set(True)
        y = V1 * u
        c = car(tr((RX, y, 0)), run=y, lamp=1.0, dash=1.0, heave=0.006 * S(13 * t) + 0.004 * S(21 * t), steer=0.05 * S(1.7 * t))
        k = ease(t, T("return") - 0.15, T("return") + 0.25)
        ga = P(RX + 0.15, y + 0.24, 1.005 + 0.02 * k)
        PT(0, (RX - 0.12, y + 0.52, 1.24), 1.6, 0.05, WARM)
        Mc = M.clawM(ga, (0.10 * S(2 * t), -0.10, 1), (-1, 0.2, 0))
        need("claw").set(free=Mc)
        kid("me", RX + 0.38, y - 0.04, PI, ZM, hands=(own(tr((RX + 0.38, y - 0.04, ZM)) @ rot(PI, 4, "Z"), KM, (-0.18, -0.20, 1.03), (0.75, -0.55, -0.1), (0, 0.5, -0.9)), fist(1, ga, (0, 0, 1), (-0.75, 0.55, 0.0), KM)), sign=("rest", "fist"), legs=False,
            head=0.42 - 0.40 * k, nod=0.10 - 0.05 * k, face=dict(lids=1.04 - blink(0.6), smile=0.10 - 0.18 * k, gaze=(10 * (1 - k), 4)))
        wh = lambda a_: c.body.matrix_world @ c.wm @ V3((0.19 * C(a_), 0.19 * S(a_), 0))    # noqa: E731
        ax = lambda a_: (c.body.matrix_world @ c.wm).to_3x3() @ V3((-S(a_), C(a_), 0))    # noqa: E731
        sit = lambda head=0.0, nod=0.05, face=None, **kw: kid("dee", c.root.matrix_world.translation.x - 0.38, c.root.matrix_world.translation.y - 0.05, PI, ZD, hands=(fist(0, wh(0.35), ax(0.35), (0, 0.8, 0.5), KD), fist(1, wh(PI - 0.35), ax(PI - 0.35), (0, 0.8, 0.5), KD)), sign=("fist", "fist"), legs=False, head=head, nod=nod, face=face, **kw)    # noqa: E731
        sit(0.0, 0.04, dict(lids=0.95 - blink(1.9), smile=-0.02, gaze=(0, 0)))
        F(2, (RX + 1.2, y + 2.4, 2.4), (RX, y, 1.05), 0.8, 46, (0.80, 0.80, 1.0)), F(3, (RX - 1.8, y + 1.6, 1.5), (RX, y, 1.1), 0.5, 20, (1.0, 0.66, 0.52))
        hero, wide = P(RX + 0.1, y + 0.05, 1.08), 6.0
    elif w in ("lake", "stars"):
        lake(0.66, 1.0, 0.14)
        car(tr((LX, 0, 0)), dash=1.0)
        F(0, (LX, 0.35, 1.30), (LX, -0.6, 1.0), 0.4, 2.6, WARM)
        kid("me", LX + 0.38, -0.04, PI, ZM, legs=False, nod=-0.18), kid("dee", LX - 0.38, -0.05, PI, ZD, legs=False, nod=-0.16)
        F(2, (LX + 5.0, -9.0, 5.5), (LX, 0, 0.6), 2.2, 210, ICE)
        q = need("streak")
        for i, (at, a, d, L, W_) in enumerate(((T("shooting") - 0.05, (-0.02, 1.0, 0.86), (0.62, 0.0, -0.40), 0.62, 0.0032), (T("shooting") + 0.62, (0.42, 1.0, 1.10), (-0.42, 0.0, -0.34), 0.42, 0.0020), (T("shooting") + 1.12, (-0.30, 1.0, 1.05), (0.50, 0, -0.24), 0.40, 0.0017))):
            s = (t - at) / 0.55
            if 0 < s < 1.25 and w == "stars":
                h, b = min(1.0, s), max(0.0, s * 1.15 - 0.30)
                e = 1 - max(0, s - 0.9) / 0.35
                q.set(i, cam + (V3(a) + V3(d) * L * h) * 600, cam + (V3(a) + V3(d) * L * min(b, h - 0.02)) * 600, 600 * W_ * max(0.05, e), cam)
        m["hk_stark"].default_value = 9.0
        hero, wide = P(LX, -1.5, 1.2), 12.0
    elif w == "told":
        lake(0.42, 0.7, 0.10)
        c = car(tr((LX, 0, 0)), dash=1.0, night=0.10, fog=0.25)
        a = PI / 2 + 0.30
        hk = ease(t, T("man1") - 0.10, T("man1") + 0.35)
        wg = 0.10 * S(5.5 * t) * ease(t, T("man1") + 0.3, T("man1") + 0.6)
        x, y = LX - 0.40, -0.02
        M0 = tr((x, y, ZD)) @ rot(a, 4, "Z")
        tp = P(LX - 0.225, 0.085, 0.985)
        td = (P(LX - 0.345, 0.0, 1.20) - tp).normalized()
        need("torch").matrix_world = tr(tp) @ td.to_track_quat("Z", "Y").to_matrix().to_4x4()
        kid("dee", x, y, a, ZD, hands=(own(M0, KD, (-0.150 + 0.02 * hk, -0.255, 1.20 + 0.16 * hk), (0.10 + wg, -0.15, 0.98), (0.35, -0.93, 0.05)), fist(1, tp - td * 0.105, td, (0.75, -0.60, 0.1), KD)), sign=("fist", "fist"), legs=False,
            head=0.18, nod=0.02, tilt=0.06 * S(1.3 * t), face=dict(lids=1.02 + 0.06 * hk - blink(1.2), smile=0.20 + 0.18 * hk, jaw=0.18 + 0.14 * S(11 * t) * (T("told") < t < T("man1") + 0.8), gaze=(0, 0)))
        need("dee").g.hands[0].sign("fist", "crook", hk)
        F(0, tuple(tp + td * 0.02), (LX - 0.345, -0.01, 1.22), 0.045, 0.80, (1.0, 0.86, 0.62)), F(2, (LX + 0.45, 0.45, 1.28), (LX - 0.38, 0, 1.15), 0.25, 1.9, WARM), F(3, (LX - 0.10, -0.55, 1.32), (LX - 0.42, -0.10, 1.25), 0.2, 1.6, ICE)
        hero, wide = P(LX - 0.31, 0.02, 1.20), 5.0
    elif w == "walks":
        lake(0.60, 0.9, 0.12)
        car(tr((LX, 0, 0)), dash=1.0, night=0.16, fog=0.12)
        kid("me", LX + 0.38, -0.04, PI, ZM, legs=False, head=0.55), kid("dee", LX - 0.38, -0.05, PI - 0.9, ZD, legs=False)
        PT(0, (LX - 0.1, 0.25, 1.20), 7, 0.05, (1.0, 0.74, 0.42)), F(2, (LX + 4.0, -8.0, 5.5), (LX, 0, 0.6), 2.0, 120, ICE)
        hero, wide = P(LX + 0.5, 0, 1.1), 9.0
    elif w == "tries":
        lake(0.40, 0.7, 0.10)
        k = ease(t, T("tries") + 1.42, T("tries") + 1.55)
        c = car(tr((LX, 0, 0)), dash=1.0, night=0.55, fog=0.70, lock=k)
        r = ease(t, T("tries") + 0.55, T("tries") + 1.25)
        z = 0.948 + 0.038 * (1 - k) + 0.050 - 0.012 * k + 0.05 * (1 - r) + 0.10 * ease(t, T("tries") + 1.95, T("tries") + 2.4)
        d = V3((0.88, 0.10, -0.46)).normalized()
        A0 = own(tr((LX + 0.38, -0.05, ZM)) @ rot(PI, 4, "Z"), KM, (-0.12, -0.20, 0.95), (0.4, -0.7, 0.3), (0.2, 0.6, -0.7))
        tip = P(LX + 0.806, -0.095, z)
        B0 = w_(tip - d * 0.176 * KM, d, (-0.45, -0.15, -0.88))
        h = A0.lerp(B0, r)
        kid("me", LX + 0.38, -0.05, PI, ZM, hands=(h, None), sign=("point", "hang"), legs=False, hint=(0.35, 0.45, -0.85), head=-0.10 - 0.62 * r, nod=0.06 + 0.10 * r, face=dict(lids=1.10 - blink(0.9), smile=-0.18, gaze=(-4 - 8 * r, -4 - 8 * r)))
        F(0, (LX + 0.15, 0.52, 1.32), (LX + 0.45, -0.05, 1.05), 0.20, 2.7, WARM), F(2, (LX + 0.68, 0.30, 1.30), (LX + 0.72, -0.1, 1.0), 0.15, 0.9, ICE)
        hero, wide = P(LX + 0.52, 0.0, 1.06), 6.0
    elif w in ("dark", "front"):
        lake(0.36, 0.7, 0.10)
        y = line(t, (T("some1") - 0.10, -3.6), (T("some1") + 1.3, -2.55), (T("from1"), -2.05), (T("all1"), -0.95), (T("front1") + 0.55, 0.10), (T("b4") - 0.2, 0.55))
        car(tr((LX, 0, 0)), dash=1.0, night=0.95, fog=0.93, at=(y, 1.22, 0.52, 0.95), heave=0.003 * S(40 * t) * ease(t, T("some1"), T("some1") + 0.3))
        near = ease(t, T("all1") + 0.2, T("front1") + 0.2)
        if w == "dark":
            b = ease(t, T("some1") + 0.10, T("some1") + 0.45)
            kid("me", LX + 0.38, -0.04, PI - 0.55 * b, ZM, legs=False, head=-0.75 * b, nod=0.02, face=dict(lids=1.10 - blink(0.2), smile=-0.12, gaze=(-14 * b, 0)))
            F(0, (LX - 0.10, 0.50, 1.32), (LX + 0.40, -0.2, 1.05), 0.2, 2.2, WARM), F(2, (LX - 0.55, -1.0, 1.33), (LX + 0.6, -1.4, 0.7), 0.3, 3.2, ICE)
            hero, wide = P(LX + 0.70, -1.2, 1.1), 8.0
        else:
            kid("me", LX + 0.38, -0.05, PI, ZM, legs=False, head=0.30, nod=0.04, face=dict(lids=1.16 - blink(0.1) * (1 - near), smile=-0.20, gaze=(16 - 36 * near, 0)))
            F(0, (LX - 0.10, 0.52, 1.30), (LX + 0.40, -0.05, 1.07), 0.18, 2.5 - 0.7 * near, WARM), F(2, (LX + 0.72, -0.45, 1.22), (LX + 0.40, -0.05, 1.08), 0.2, 2.6 * (1 - 0.92 * near), ICE)
            hero, wide = P(LX + 0.36, 0.02, 1.08), 3.6
    elif w == "calm":
        lake(0.38, 0.7, 0.10)
        go = T("home1") - 1.62
        a, b = ease(t, go, go + 0.12), ease(t, go + 0.22, go + 0.40)
        c = car(tr((LX, 0, 0)), dash=1.0, night=0.80, fog=0.80, heave=0.004 * S(70 * t) * a)
        wh = lambda a_: c.body.matrix_world @ c.wm @ V3((0.19 * C(a_), 0.19 * S(a_), 0))    # noqa: E731
        ax = lambda a_: (c.body.matrix_world @ c.wm).to_3x3() @ V3((-S(a_), C(a_), 0))    # noqa: E731
        kid("dee", LX - 0.38, -0.05, PI, ZD, hands=(fist(0, wh(0.35), ax(0.35), (0, 0.8, 0.5), KD), fist(1, wh(PI - 0.35), ax(PI - 0.35), (0, 0.8, 0.5), KD)), sign=("fist", "fist"), legs=False, head=-0.55 * b, nod=0.03,
            face=dict(lids=0.96 + 0.22 * a - blink(3.2) * (1 - a), smile=0.12 - 0.30 * a, gaze=(-10 * b, 0)))
        F(0, (LX - 0.10, 0.56, 1.32), (LX - 0.38, -0.05, 1.15), 0.18, 2.4, WARM), F(2, (LX - 0.74, 0.25, 1.28), (LX - 0.38, -0.05, 1.18), 0.15, 1.5, ICE)
        hero, wide = P(LX - 0.38, 0.06, 1.17), 3.4
    elif w == "race":
        lake(0.62, 1.0, 0.14)
        y = -0.6 - 1.2 * u - 9.5 * u * u
        car(tr((LX + 0.3 * u * u, y, 0)) @ rot(0.05 * S(6 * u), 4, "Z"), dash=1.0, lamp=1.0, run=3 * y, squat=-1.6, heave=0.02 * S(23 * t), night=0.3, fog=0.5)
        q = need("puf")
        for i in range(16):
            s0 = 0.055 * i
            s = u - s0
            if s > 0:
                yy = -0.6 - 1.2 * s0 - 9.5 * s0 * s0 + 1.6
                q.set(i, P(LX + (-0.8, 0.8)[i % 2] + 0.2 * S(3 * i), yy + 0.4 * s, 0.25 + 0.5 * s), cam, 0.35 + 1.0 * s, 0.16 * max(0, 1 - s / 1.1), (0.30, 0.28, 0.26), 0.0)
        F(2, (LX + 5.0, -10.0, 5.5), (LX, -3, 0.6), 2.2, 260, ICE)
        hero, wide = P(LX + 0.4, y - 1.5, 0.9), 12.0
    elif w == "home":
        home(0.52, 0.12)
        TS = 1.02
        s = max(0.0, TS - u)
        y = -8.8 * s * s
        g = max(0.0, u - TS)
        car(tr((0.10 * S(3 * s) * s, y, 0)) @ rot(-0.03 * s, 4, "Z"), lamp=1.0, dash=1.0, tail=1.0, run=0.35 * y, squat=-2.6 * ease(u, 0, 0.3) * (u < TS) + 2.2 * math.exp(-3.2 * g) * S(9.5 * g) * (u >= TS) - 2.6 * (u >= TS) * max(0, 1 - g / 0.16), gain=0.55)
        kid("me", 0.38, y - 0.04, PI, ZM, legs=False, nod=0.05, face=dict(lids=1.15, smile=-0.3)), kid("dee", -0.38, y - 0.05, PI, ZD, legs=False, face=dict(lids=1.1))
        q = need("puf")
        for i in range(12):
            s = u - 0.07 * i
            if s > 0:
                q.set(i, P((-0.8, 0.8)[i % 2], -8.8 * max(0, TS - 0.07 * i) ** 2 + 1.3, 0.16 + 0.35 * s), cam, 0.22 + 0.7 * s, 0.13 * max(0, 1 - s / 1.2), (0.42, 0.42, 0.44), 0.0)
        F(2, (-2.6, 4.6, 2.6), (0.2, 0.0, 0.8), 0.8, 60, PALE)
        hero, wide = P(0.2, y + 1.6, 0.9), 10.0
    elif w == "there":
        home(0.52, 0.13)
        c = car(dash=0.4)
        need("claw").set(c.post(), 0.42 * S(2 * PI * 1.02 * t) * math.exp(-0.10 * u))
        b = ease(t, T("there2") - 0.10, T("there2") + 0.18)
        d = ease(t, T("there2") + 0.55, T("there2") + 1.1)
        kid("me", 1.72 + 0.10 * b, -0.48 - 0.03 * b, -2.09, hands=(((-0.20, -0.20 - 0.06 * b, 0.98 + 0.12 * b), (0.1, -0.55, 0.8), (0.1, -0.85, -0.5)), ((0.20, -0.20 - 0.06 * b, 0.98 + 0.12 * b), (-0.1, -0.55, 0.8), (-0.1, -0.85, -0.5))), sign=("open", "open"),
            head=0.05, nod=0.32, face=dict(lids=0.98 + 0.20 * b, smile=-0.10 - 0.1 * b, jaw=0.22 * b, gaze=(0, -10)))
        kid("dee", -1.16, -1.50, PI / 2 + 0.45, hands=(None, None), nod=0.10 + 0.05 * d, lean=0.08 * d, head=-0.12, face=dict(lids=1.0 + 0.10 * d - blink(2.0), smile=-0.05, gaze=(0, -8)))
        F(2, (3.6, 0.6, 2.5), (1.4, -0.3, 0.9), 0.6, 44, PALE), F(3, (0.7, -0.2, 2.5), (-1.1, -1.5, 1.45), 0.5, 26, WARM)
        hero, wide = P(1.5, -0.2, 0.95), 9.0
    elif w == "swing":
        home(0.50, 0.13)
        c = car()
        ph = 0.46 * S(2 * PI * 0.86 * u + 0.6) * math.exp(-0.06 * u)
        need("claw").set(c.post(), ph)
        e = 0.46 * S(2 * PI * 0.86 * (u - 0.10) + 0.6)
        kid("me", 1.24, -0.66, PI - 0.04, hands=(((-0.10, -0.22, 0.92), (0.25, -0.6, -0.6), (0.3, 0.6, -0.7)), ((0.10, -0.22, 0.92), (-0.25, -0.6, -0.6), (-0.3, 0.6, -0.7))), sign=("rest", "rest"), lean=0.16, head=0.12 + 0.30 * e, nod=0.16, face=dict(lids=1.08 - blink(1.5), smile=-0.14, gaze=(10 * e, -9)))
        kid("dee", 1.47, -1.36, PI - 0.10, lean=0.16, head=0.12 + 0.30 * e, nod=0.05, face=dict(lids=1.02 - blink(3.1), smile=-0.06, gaze=(10 * e, -9)))
        F(2, (2.3, 1.2, 1.7), (1.3, -0.6, 1.0), 0.5, 17, PALE), F(3, (1.9, 0.9, 0.35), (0.95, 0.0, 0.72), 0.3, 9, PALE)
        st.area[3].visible_glossy = True
        hero, wide = P(1.2, -0.50, 0.98), 9.0
    elif w in ("mom", "coffee"):
        home(0.50, 0.14)
        car()
        q = need("mom")
        x, y, a = 1.92, 0.34, 0.06
        M0 = tr((x, y, 0)) @ rot(a, 4, "Z")
        q.g.hands[0].set(*GRIP), q.g.hands[1].set(*GRIP)
        cup = need("cup")
        if w == "mom":
            b = ease(t, T("worried") - 0.15, T("worried") + 0.25)
            ga = M0 @ P(-0.150, -0.300, 1.215 + 0.02 * b)
            Mc = M.clawM(ga, (-0.12, -0.10, 1), (-1, -0.3, 0))
            need("claw").set(free=Mc)
            h1 = M0 @ P(0.125, -0.235, 1.12)
            cup.matrix_world = tr(h1) @ rot(a + 0.35, 4, "Z") @ tr((-0.060, 0, -0.050))
            q.pose(M0, dict(smile=0.02 - 0.22 * b, lids=0.86 - blink(2.2) + 0.06 * b, yaw=-0.24 * (1 - 0.6 * b), nod=0.16 - 0.06 * b, tilt=0.12 * b, gaze=(-8 * (1 - b), -4 * (1 - b)), jaw=0.0), hands=(fist(0, ga, (-0.12, -0.10, 1), (0.25, -1, 0)), fist(1, h1, (0, 0, 1), (-0.35, -1, 0))), hint=(0.75, 0.55, -0.55))
        else:
            k = ease(t, T("coffee1") + 0.10, T("coffee1") + 0.34)   # she lets go of it
            wob = 0.16 * S(8.5 * (t - T("coffee1") - 0.34)) * math.exp(-2.0 * max(0, t - T("coffee1") - 0.34)) * (t > T("coffee1") + 0.34)
            hp = M0 @ P(-0.105, -0.350, 1.105)                      # where the handle hangs
            Mc = tr(hp) @ rot(a + 0.5 * PI + 0.35, 4, "Z") @ rot(PI, 4, "X")
            need("claw").set(free=Mc)
            gp = Mc @ M._pts()[2]
            al = (Mc.to_3x3() @ (M._pts()[1] - M._pts()[2])).normalized()
            tl = 0.92 * k + wob
            R = rot(a + PI - 0.05, 4, "Z") @ rot(-tl, 4, "Y")
            cup.matrix_world = tr(hp + P(0, 0, -0.006)) @ R @ tr((-0.053, 0, -0.062))
            low_ = M0 @ P(0.235, -0.330, 0.990)
            h1 = own(M0, 1.0, (0.150 + 0.10 * k, -0.300 - 0.03 * k, 0.995 + 0.10 * k), (-0.75 + 0.55 * k, -0.62, 0.05 + 0.35 * k), (-0.15, 0.1 + 0.2 * k, 0.98))
            del low_
            q.g.hands[1].set((0.30 - 0.2 * k,) * 4, 0.15)
            q.pose(M0, dict(smile=-0.10, lids=0.95 - blink(0.5) + 0.12 * k, yaw=0.02 - 0.10 * k, nod=0.05 + 0.20 * k, tilt=0.06, gaze=(0, -4 - 8 * k), jaw=saym), hands=(fist(0, gp, al, (0.3, -1, 0)), h1), hint=(0.75, 0.55, -0.55))
            if t > T("coffee1") + 0.22 and t < T("coffee1") + 0.95:
                rim = cup.matrix_world @ P(-0.038, 0, 0.083)
                s = t - T("coffee1") - 0.22
                need("pour").set(P(rim.x, rim.y, max(0.0, rim.z - max(0, 4.9 * (s - 0.42)) * (s > 0.42) * s)), P(rim.x, rim.y, max(0.0, rim.z - 4.9 * s * s)))
        F(2, (3.1, -1.6, 2.1), (x, y, 1.4), 0.6, 30, PALE), F(3, (0.9, -1.4, 1.3), (x, y, 1.2), 0.5, 6, ICE), F(4, (2.9, 1.7, 2.3), (x, y, 1.5), 0.5, 26, ICE)
        hero, wide = P(x - 0.05, y - 0.14, 1.45), 4.5
    elif w == "drive":
        dusk(0.42, 0.85, 0.30)
        need("road").set(True)
        y = -14.5 + V2 * u
        car(tr((RX, y, 0)), run=y, lamp=1.0, dash=0.6, heave=0.008 * S(9 * t), roll=0.006 * S(3 * t), gain=0.6)
        kid("me", RX + 0.38, y - 0.04, PI, ZM, legs=False), kid("dee", RX - 0.38, y - 0.05, PI, ZD, legs=False)
        hero, wide = P(RX, y + 2, 1.0), 14.0
    elif w == "boats":
        s = shed(True, True, 0.95 * ease(t, T("boats") - 0.45, T("boats") + 0.35), 80, 0.80, 0.46)
        del s
        car(CAR)
        st_ = min(u, 1.5) * 0.95
        kid("dee", WX - 1.20, 8.75 - st_, 0.0, step=st_, nod=0.0), kid("me", WX - 1.72, 9.10 - st_, 0.05, step=st_ * 1.15 + 0.3)
        walt(WX - 1.42, 4.70, PI, dict(lids=0.9, smile=0.05), hook=((-0.150, -0.33, 1.13), (0.45, -0.85, 0.12), (0.88, 0.42, 0)))
        F(2, (WX - 1.0, 12.5, 4.0), (WX - 1.3, 7, 0.9), 1.5, 90, (0.62, 0.66, 1.0))
        hero, wide = P(WX - 1.0, 7.0, 1.4), 14.0
    elif w in ("holding", "mine", "tap"):
        shed(k=0.75, ex=0.42, lamp=95 if w == "tap" else 62)
        SIP = ease(t, T("coffee2") + 1.05, T("coffee2") + 1.55) if w == "holding" else 0.0
        hk = ((-0.095 + 0.03 * SIP, -0.330 + 0.02 * SIP, 1.12 + 0.17 * SIP), (0.52, -0.80, 0.16), (0.85, 0.50, 0))
        if w == "holding":
            up_ = ease(t, t0 - 0.1, t0 + 0.55)
            hk = ((hk[0][0], hk[0][1], hk[0][2] - 0.10 * (1 - up_)), *hk[1:])
            walt(BX, BY, PI, dict(lids=0.86 - blink(0.3), smile=0.16, gaze=(0, 0), nod=0.03 - 0.03 * SIP), hook=hk, tip=-0.20 * SIP)
            hero, wide = P(BX - 0.02, BY + 0.30, 1.35).lerp(P(BX, BY + 0.14, 1.62), ease(t, T("coffee2"), T("coffee2") + 0.9)), 4.0
        elif w == "mine":
            a = ease(t, t0 + 0.05, t0 + 0.30)
            n_ = 0.10 * S(2 * PI * 0.9 * (t - T("mine") - 0.4)) * ease(t, T("mine") + 0.35, T("mine") + 0.5) * (1 - ease(t, T("mine") + 1.2, T("mine") + 1.6))
            walt(BX, BY, PI, dict(lids=0.70 + 0.20 * a - blink(2.6), smile=0.04, gaze=(4 * (1 - a), -14 * (1 - a)), nod=0.26 - 0.22 * a, yaw=0.10 * (1 - a) + n_, jaw=says), hook=((-0.150, -0.30, 0.98), (0.52, -0.80, 0.0), (0.85, 0.50, 0)))
            hero, wide = P(BX, BY + 0.14, 1.62), 3.4
        else:
            k = 0.0                                                 # tock, tock
            for at in (T("tapped") + 0.12, T("tapped") + 0.47, T("tapped") + 0.82):
                k = max(k, 1 - abs(t - at) / 0.16)
            k = max(0.0, k)
            ls = ease(t, T("tapped") + 1.05, T("tapped") + 1.5)
            tip = P(BX - 0.13, BY + 0.62, 0.865 + 0.075 * (1 - k * k * (3 - 2 * k)))
            Mc = M.clawM(tip, (0.10, 0.06, -1), (-1, 0.0, 0), "tip")
            need("claw").set(free=Mc)
            gp = Mc @ M._pts()[2]
            walt(BX, BY, PI, dict(lids=0.80 - blink(1.6) * (1 - ls) - 0.10 * ls, smile=0.02, gaze=(4, -16 + 6 * ls), nod=0.34, yaw=-0.12 - 0.22 * ls, tilt=0.20 * ls), hook=((-0.170, -0.30, 1.00), (0.52, -0.80, 0.0), (0.85, 0.50, 0)), left=fist(1, gp, (0, 0.1, 1), (0.35, 1, 0.0), KW), lshape=GRIP, lean=0.12)
            hero, wide = P(BX - 0.06, BY + 0.40, 1.15), 6.0
        F(2, (WX - 0.5, 3.6, 2.0), (BX, BY, 1.5), 0.6, 8.5 if w == "tap" else 5.0, PALE), F(3, (WX + 1.3, 2.6, 1.5), (BX, BY, 1.3), 0.4, 6, (0.72, 0.80, 1.0)), F(4, (WX + 0.9, 0.6, 2.4), (BX, BY, 1.5), 0.5, 15, ICE)
        st.area[3].visible_glossy = True
    elif w == "ours":
        shed(k=0.75, ex=0.42)
        a = ease(t, t0 - 0.05, t0 + 0.40)
        need("claw").set(free=tr((WX + 0.185, 2.44, M.TAB[4] + 0.0225)) @ rot(-0.35, 4, "Z") @ rot(PI / 2, 4, "Y") @ tr((0, 0, 0.09)))
        q = need("walt")
        need("cup").matrix_world = tr((WX + 0.66, 2.62, M.TAB[4])) @ rot(-0.6, 4, "Z")
        walt(BX + 0.06, BY + 0.12, PI, dict(lids=0.7, gaze=(0, -14), nod=0.4), hook=w_((WX + 0.425 + 0.02 * (1 - a), 2.335 - 0.10 * (1 - a), M.TAB[4] + 0.105 + 0.05 * (1 - a)), (-0.18, 1.0, -0.34), (-1, -0.2, 0.0)), left=((0.262, 0.02, 0.80), (0.05, 0.05, -0.99), (-0.98, 0.05, -0.05)), mug=None, lean=0.24)
        del q
        F(2, (WX - 0.5, 3.2, 1.9), (WX + 0.3, 2.4, 0.9), 0.35, 6, PALE), F(3, (WX + 1.1, 2.9, 1.3), (WX + 0.3, 2.4, 0.9), 0.3, 2.2, (0.72, 0.80, 1.0))
        st.area[2].visible_glossy = True
        hero, wide = P(WX + 0.30, 2.44, 0.92), 6.0
    elif w == "his":
        shed(k=0.80, ex=0.44)
        a = ease(t, T("his1") + 0.55, T("his1") + 0.95)
        ga = P(MX + 0.27, MY - 0.27, 0.985)
        kid("me", MX, MY, -0.05, hands=(((-0.11, -0.25, 1.115), (0.55, -0.55, 0.1), (0.1, 0.2, 0.97)), ((0.11, -0.25, 1.115), (-0.55, -0.55, 0.1), (-0.1, 0.2, 0.97))), sign=("rest", "rest"), head=0.20 * (1 - a), nod=-0.10 + 0.34 * a, face=dict(lids=1.08 - blink(1.1) - 0.10 * a, smile=-0.05, gaze=(6 * (1 - a), 4 - 12 * a)))
        kid("dee", DX_, DY, -0.02, head=0.06 - 0.22 * a, nod=0.0 + 0.24 * a, face=dict(lids=1.02 - blink(1.1) - 0.05 * a, smile=-0.05, gaze=(4 - 8 * a, 2 - 10 * a)))
        need("claw").set(free=tr((MX + 0.01, MY - 0.265, 0.938)) @ rot(PI / 2, 4, "Z") @ rot(PI / 2, 4, "Y") @ tr((0, 0, 0.09)))
        del ga
        F(2, (WX + 0.9, 2.2, 2.0), (WX - 0.25, 3.6, 1.2), 0.5, 11, PALE), F(3, (WX - 1.3, 2.4, 1.5), (WX - 0.25, 3.6, 1.1), 0.4, 5, ICE)
        hero, wide = P(WX - 0.25, 3.48, 1.25), 6.0
    elif w in ("walked", "one", "five"):
        shed(False, True, 0.0, k=0.78, ex=0.46)
        car(CAR)
        X = WX + 5.8 + 0.925
        if w == "walked":
            s = 0.2 + 0.95 * u
            y = -0.55 + s
            K = BT.stride(s, KW, 1.10, 0.0)
            K.pop("hands")
            walt(X + 0.62, y, PI, dict(lids=0.80 - blink(0.9), smile=0.0, yaw=0.62, nod=0.24, gaze=(8, -8)), hook=((-0.150, -0.33, 1.10), (0.45, -0.85, 0.12), (0.88, 0.42, 0)), **K)
            kid("dee", X + 1.05, y - 1.45, PI, step=s, head=0.10, nod=0.05, face=dict(lids=1.0 - blink(0.4), smile=-0.08)), kid("me", X + 0.62, y - 0.98, PI, step=1.2 * s + 0.4, head=0.05, nod=0.0, face=dict(lids=1.05 - blink(2.4), smile=-0.08))
            F(2, (X + 3.4, 2.4, 2.6), (X + 0.4, 0.4, 1.0), 1.0, 135, (0.86, 0.84, 1.0))
            hero, wide = P(X + 0.4, y + 0.1, 1.2), 9.0
        elif w == "one":
            y = 1.0 - 0.10 + 0.32 * ease(t, t0 + 0.15, t1)
            z = M.SCR[2] + 0.010 * S(2.1 * (y - 1.0) + 2) + 0.004
            d, n_ = V3((-0.86, 0.30, -0.40)).normalized(), V3((-0.30, 0.10, -0.95))
            n_ = (n_ - d * n_.dot(d)).normalized()
            tipl = V3((0, -0.061, 0.099))                            # the end of the steel, in the frame of the hand
            xa = d.cross(n_ * -1)
            wr = P(X - 0.006, y, z) - (d * tipl.z + (n_ * -1) * tipl.y)
            del xa
            walt(X + 0.62, y - 0.30, PI + 0.75, dict(lids=0.75, nod=0.5, gaze=(0, -10)), hook=w_(wr, d, n_), left=None, mug=None, lean=0.42, drop=0.16)
            F(2, (X + 1.6, 2.2, 1.7), (X, y, 0.7), 0.4, 26, PALE), F(3, (X + 0.9, -0.4, 0.5), (X, y, 0.65), 0.3, 7, ICE)
            st.area[2].visible_glossy = True
            hero, wide = P(X, y, 0.68), 5.0
        else:
            k = ease(t, t0 + 0.05, t0 + 0.42)
            y = 0.05
            d, n_ = (-0.10, 0.20, 0.97), (-0.98, 0.0, -0.10)
            wr = P(X + 0.026 + 0.14 * (1 - k), y - 0.02, 0.535 - 0.03 * (1 - k))
            kid("me", X + 0.41, y - 0.16, -PI / 2 + 0.10, z=-0.44, hands=(w_(wr, d, n_), None), sign=("open", "hang"), nod=0.2, head=0.2, legs=False)
            F(2, (X + 1.4, 1.2, 1.7), (X, y, 0.65), 0.4, 24, PALE), F(3, (X + 1.0, -1.2, 0.6), (X, y, 0.65), 0.3, 6, ICE)
            hero, wide = P(X, y, 0.64), 5.0
    elif w == "amber":
        q = shed(k=0.60, ex=0.40, lamp=70, amb=0.22)
        b = q.bulb()
        a = ease(t, t0 - 0.05, t0 + 0.45)
        cd = (V3(b) - cam)
        ce = cam + cd * 0.47 + P(0, 0, -0.030 - 0.10 * (1 - a))
        tw = 0.10 * S(1.3 * u)
        Mc = M.clawM(ce + P(0, 0, -0.105), (0.10 + tw, 0.05, 1), (-0.98, 0.20, 0))
        need("claw").set(free=Mc, lamp=1.0 * a)
        gp = Mc @ M._pts()[2]
        F(4, (WX - 0.10, 1.35, 1.55), tuple(gp), 0.2, 2.8, WARM)
        walt(WX + 0.60, 1.56, PI, dict(lids=0.8), hook=((-0.170, -0.25, 0.95), (0.52, -0.80, 0.0), (0.85, 0.50, 0)), left=fist(1, gp, (0.05, 0.1, 1), (-0.62, 0.72, 0.1), KW), lshape=GRIP, mug=None, lean=0.10)
        g = ease(t, t0 + 0.25, t0 + 0.8)
        kid("me", MX + 0.14, MY - 0.06, 0.24, head=0.04, nod=-0.30, face=dict(lids=1.10 - blink(0.4), smile=-0.05, jaw=0.20 * g, gaze=(0, 8)))
        kid("dee", DX_ + 0.12, DY + 0.05, 0.02, head=-0.02, nod=-0.18, face=dict(lids=1.06 - blink(1.9), smile=-0.05, jaw=0.10 * g, gaze=(0, 8)))
        F(2, (WX + 0.1, 2.6, 1.85), (WX - 0.2, 3.6, 1.2), 0.25, 5.0 * a + 1.5, AMB), F(3, (WX - 1.6, 2.7, 1.8), (WX - 0.2, 3.6, 1.2), 0.4, 3.5, ICE)
        hero, wide = P(ce.x, ce.y, ce.z), 5.5
    elif w in ("wall", "rip", "four"):
        y = claws(T, t)
        c_ = path(t, (t0 + 0.1, -1.2), (T("some2") + 0.75, 0.35), (T("from2") - 0.15, 2.0)) if w == "wall" else y + 0.10
        if w == "four":
            c_ = y + 0.10 + 1.6 * ease(t, T("four2") - 0.2, T("four2") + 1.4)
        jl = 0.010 * S(26 * t) * ease(t, T("some2"), T("some2") + 0.3) * (1 - ease(t, T("four2"), T("four2") + 1.0))
        q = shed(k=0.75, ex=0.44, lamp=80, swg=(0.4 * jl, 1.2 * jl + 0.05 * S(3.1 * t)))
        del q
        m["hk_duskk"]["y"].default_value, m["hk_duskk"]["ry"].default_value, m["hk_duskk"]["e"].default_value = c_, 0.62 if w == "rip" else 0.95, 1.4
        if w != "wall":
            need("rip").set(0.45, min(y, 5.35), t, (lambda yy: T("from2") - 0.05 + (yy - 0.45) / 1.65 * (T("all2") - T("from2") - 0.10) if yy < 2.1 else T("all2") - 0.15 + (yy - 2.1) / 3.25 * (T("front2") + 0.70 - T("all2"))) if w == "rip" else None)
        if w == "wall":
            b = ease(t, T("some2") + 0.15, T("some2") + 0.50)
            fc = lambda s, k=1.0: dict(lids=0.96 + 0.16 * b - blink(s) * (1 - b), smile=-0.06 - 0.08 * b, gaze=(-12 * b * k, 0))    # noqa: E731
            kid("me", MX, MY, -0.30 - 0.75 * b, head=-0.45 * b, nod=0.18 * (1 - b), face=fc(0.3)), kid("dee", DX_, DY, -0.05 - 0.75 * b, head=-0.55 * b, nod=0.10 * (1 - b), face=fc(1.4))
            need("claw").set(free=tr((WX + 0.10, 2.52, M.TAB[4] + 0.0225)) @ rot(-0.35, 4, "Z") @ rot(PI / 2, 4, "Y") @ tr((0, 0, 0.09)))
            walt(BX, BY - 0.02, PI + 0.20 * b, dict(lids=0.85, smile=0.0, yaw=0.55 * b, nod=0.12 * (1 - b)), hook=((-0.150, -0.33, 1.06), (0.45, -0.85, 0.12), (0.88, 0.42, 0)))
            F(2, (WX + 1.4, 4.4, 2.3), (WX - 0.3, 3.0, 1.2), 0.6, 22, PALE), F(3, (WX - 1.9, 3.4, 1.7), (WX - 0.4, 3.4, 1.2), 0.5, 10, ICE)
            hero, wide = P(WX - 0.45, 3.4, 1.25), 8.0
        elif w == "rip":
            F(2, (WX - 0.9, y - 0.4, 2.2), (WX - 2.6, y, 1.4), 0.5, 30, WARM), F(3, (WX - 1.7, y - 0.9, 1.7), (WX - 2.6, y, 1.4), 0.3, 5.0, ICE)
            st.area[3].visible_glossy = True
            hero, wide = P(WX - 2.55, y, 1.42), 6.0
        else:
            k = ease(t, T("four2") + 0.15, T("four2") + 0.55)
            Mk = tr((WX - 1.86, 3.62, 0)) @ rot(-PI / 2 + 0.62, 4, "Z")
            h0 = own(Mk, KM, (-0.155 - 0.02 * k, -0.27, 1.16 + 0.22 * k), (-0.05, -0.10, 1.0), (0.45, 0.88, 0.05))
            kid("me", WX - 1.86, 3.62, -PI / 2 + 0.62, hands=(h0, None), sign=("B", "hang"), head=0.10 - 0.12 * k, nod=-0.10, face=dict(lids=1.12 - blink(2.2), smile=-0.10, jaw=0.16 * k, gaze=(-6, 4)))
            F(2, (WX - 0.9, 2.2, 1.9), (WX - 1.9, 3.7, 1.2), 0.4, 11, WARM), F(3, (WX - 2.45, 3.0, 1.45), (WX - 1.9, 3.7, 1.15), 0.3, 3.2, ICE)
            hero, wide = P(WX - 1.95, 3.55, 1.20), 5.0
    elif w == "door":
        a = 0.56 * ease(t, T("opened") - 0.05, T("little") + 0.10)
        q = shed(True, False, a, 80, 0.55, 0.46, 0.24)
        del q
        need("shorew").set(True)
        m["hk_duskk"]["y"].default_value, m["hk_duskk"]["e"].default_value = 7.4, 1.0
        r = ease(t, T("opened") - 0.75, T("opened") - 0.25)
        hd = P(WX - 1.05, 6.0, 0) + rot(a, 3, "Z") @ P(-0.86, -0.085, 1.035)
        Mw = P(WX - 1.93 + 0.05 * a, 5.06 - 0.06 * a, 0)
        Ml = own(tr(Mw) @ rot(PI - 0.35, 4, "Z"), KW, (0.262, -0.03, 0.80), (-0.05, -0.12, -0.99), (-0.98, 0.05, -0.05))
        ln = V3((0.9, 0.4, 0.0))
        lh = fist(1, hd, (0, 0, 1), ln, KW)
        lh = Ml.lerp(lh, r)
        M0 = walt(Mw.x, Mw.y, PI - 0.35, dict(lids=0.9 - blink(1.2), smile=0.0, yaw=0.05, nod=0.02), hook=((-0.170, -0.30, 1.06), (0.35, -0.90, 0.10), (0.88, 0.42, 0)), left=lh, lshape=(tuple(0.25 + r * (c - 0.25) for c in GRIP[0]), 0.15 + 0.70 * r), mug=None)
        del M0
        need("claw").set(need("walt").st.root.matrix_world @ tr(M.Stump.IN) @ rot(-PI / 2, 4, "X"), 0.10 * S(4 * t))
        st.got["claw"].o.matrix_world = tr(need("walt").bend() + P(0, 0, 0.004)) @ rot(PI - 0.35, 4, "Z") @ rot(0.10 * S(4 * t), 4, "X")
        F(2, (WX + 0.4, 3.8, 2.2), (WX - 1.7, 5.5, 1.3), 0.5, 62, WARM), F(3, (WX - 2.15, 6.7, 2.1), (WX - 1.8, 5.2, 1.3), 0.4, 34 * a / 0.56, COLD)
        st.area[2].visible_glossy = True
        q = need("puf")
        for i in range(8):
            q.set(i, P(WX - 1.95 + 0.14 * S(2.1 * i + 0.4 * t), 5.95 - 0.35 * ((0.35 * t + 0.31 * i) % 1.0), 0.15 + 0.30 * i * 0.6 + 0.05 * S(t + i)), cam, 0.34, 0.10 * a / 0.56, (0.30, 0.42, 0.60), 0.0)
        hero, wide = P(WX - 1.85, 5.2, 1.4), 6.5
    elif w in ("hang", "dropped", "took"):
        DA = 0.56
        dim = 0.0
        if w == "took":
            dim = ease(t, T("took") - 0.75, T("took") - 0.10) * (1 - 0.75 * ease(t, T("gently") + 0.25, T("gently") + 0.95))
        q = shed(True, True, DA, 45, 0.30, 0.62, 0.20)
        m["hk_porchk"].default_value = 9.0 * (1 - 0.85 * dim)
        PT(1, (WX - 0.72, 6.34, 1.96), 34 * (1 - 0.72 * dim), 0.05)
        N = q.nail()
        N0 = N.translation.copy()
        pw = lambda dx=0.0, dy=0.0, dz=0.0: P(WX - 2.15 + dx, 5.10 + dy, dz)    # noqa: E731
        FW = dict(lids=0.92 - blink(0.6), smile=0.0)
        if w == "hang":
            k, b = ease(t, t0 - 0.10, T("hung") + 0.20), ease(t, T("hung") + 0.62, T("hung") + 1.15)
            hp = path(t, (t0 - 0.35, (WX - 2.02, 5.62, 1.46)), (T("hung") - 0.22, (WX - 1.96, 5.88, 1.56)), (T("hung") + 0.20, tuple(N0 + P(-0.01, 0.055, 0.055))), (T("hung") + 0.48, tuple(N0 + P(0, 0, 0.0))))
            hv = V3(hp)
            on = t < T("hung") + 0.50
            sw = 0.20 * math.exp(-2.4 * max(0, t - T("hung") - 0.5)) * S(7.0 * (t - T("hung") - 0.5)) if not on else 0.10 * S(5 * t)
            need("claw").set(N if not on else tr(hv) @ N.to_quaternion().to_matrix().to_4x4(), sw)
            hh = hv + P(-0.005, 0.030, 0.012) if on else N0.lerp(P(WX - 2.02, 5.66, 1.42), b) + P(-0.005, 0.030 * (1 - b), 0.012)
            d = V3((0.80, 0.42 - 0.2 * k, -0.05)).normalized()
            n_ = V3((0.42, -0.80, 0.02))
            n_ = (n_ - d * n_.dot(d)).normalized()
            wr = hh - (d * M.Stump.IN.z + n_ * -M.Stump.IN.y)
            walt(pw().x, pw().y, PI - 0.15, dict(FW, yaw=-0.34, nod=0.08), hook=w_(wr, d, n_), mug=None, hint=(0.75, 0.10, -0.65))
            F(3, (WX - 2.4, 7.3, 2.0), (WX - 1.85, 5.75, 1.5), 0.35, 26, PALE), F(4, (WX - 1.3, 7.8, 1.5), (WX - 2.15, 5.1, 1.5), 0.3, 26, PALE)
            st.area[3].visible_glossy = True
            hero, wide = P(N0.x - 0.02, N0.y, N0.z - 0.02), 6.0
        elif w == "dropped":
            need("claw").set(N, 0.03 * S(2.5 * t))
            a = ease(t, t0 - 0.1, t0 + 0.35)
            walt(WX - 2.13, 5.20, PI - 0.25, dict(lids=1.0 - blink(3.0), smile=0.10 + 0.10 * ease(t, T("dropped") + 0.5, T("dropped") + 0.9), nod=0.10 - 0.38 * a, yaw=-0.05, gaze=(0, 6 * a), jaw=says), hook=((-0.20, -0.10, 0.92), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)), mug=None)
            F(3, (WX - 1.70, 7.3, 1.75), (WX - 2.13, 5.2, 1.60), 0.4, 15.0, PALE), F(4, (WX - 2.9, 7.6, 2.2), (WX - 1.7, 5.7, 1.5), 0.5, 16, ICE)
            F(2, (WX - 1.46, 7.7, 1.70), (WX - 2.13, 5.2, 1.62), 0.3, 42, PALE)
            hero, wide = P(WX - 1.98, 5.5, 1.60), 7.0
        else:
            a = ease(t, T("took") - 0.95, T("took") - 0.10)             # it comes from above, very slowly
            c1 = ease(t, T("took") - 0.05, T("took") + 0.45)            # two points close
            up = ease(t, T("took") + 0.55, T("gently") + 2.55)
            at = N0 + P(0, 0.004, -0.045)
            pp = at + P(-0.20, 0.45, 0.75) * (1 - a) + P(-0.16, 0.42, 0.95) * up + P(0.003 * S(2.2 * t), 0, 0.004 * S(1.7 * t))
            ax_ = V3((-0.30, 0.46, 0.84)).normalized()
            x_ = V3((N.to_3x3() @ V3((1, 0, 0))))                       # across the door: the two points close on it sideways
            x_ = (x_ - ax_ * x_.dot(ax_)).normalized()
            Mp = Matrix((x_, ax_.cross(x_), ax_)).transposed().to_4x4()
            need("paw").set(tr(pp) @ Mp, c1)
            lf = ease(t, T("took") + 0.55, T("took") + 0.85)
            free = tr(P(0.0, 0.0, 0.0)) @ N
            free.translation = N0 + (pp - at) * (1.0 if up > 0 else 0.0) + P(0, 0.05 * lf * (1 - up), 0)
            need("claw").set(free, 0.05 * S(3 * t) * up)
            F(3, (WX - 3.0, 7.6, 0.9), (WX - 1.7, 5.9, 1.6), 0.5, 11, ICE), F(4, (WX - 0.4, 7.0, 2.7), (WX - 1.75, 6.0, 1.7), 0.4, 44, ICE)
            st.area[4].visible_glossy = True
            hero, wide = P(N0.x, N0.y + 0.03, N0.z), 6.0
        if w != "dropped":
            F(2, (WX - 1.9, 7.9, 1.9), (WX - 1.8, 5.6, 1.45), 0.5, 34.0 * (1 - 0.55 * dim), PALE)
    elif w in ("people", "lets", "nobody"):
        lake(0.62, 0.7, 0.13)
        BI.mist((0.060, 0.085, 0.125))
        q = need("puf")
        n_ = 26
        for i in range(n_):
            x, y = LX - 5.5 + 11.0 * ((i * 0.381) % 1.0) + 0.5 * S(0.23 * t + i), (2.6 if w != "nobody" else 3.0) + 5.4 * ((i * 0.618) % 1.0)
            z = 0.6 + 2.3 * ((i * 0.27) % 1.0)
            q.set(i, P(x, y, z), cam, 2.3 + 0.8 * S(i), 0.075, (0.115, 0.170, 0.250), 0.0)
        wx, wy = LX + 0.05, 1.0
        if w == "people":
            a = ease(t, t0 + 0.15, t0 + 1.5)
            walt(wx, wy, 0.10, dict(lids=0.9), hook=((-0.330 - 0.02 * a, -0.10, 1.18 + 0.36 * a), (-0.10, -0.10, 1.0), (0.55, -0.80, 0.0)), left=((0.262, -0.03, 0.80), (0.05, -0.12, -0.99), (-0.98, 0.05, -0.05)), mug=None)
            F(2, (LX + 0.4, 6.5, 3.4), (wx, wy, 1.3), 1.6, 160, ICE)
            hero, wide = P(wx, wy, 1.3), 8.0
        elif w == "lets":
            wv = ease(t, T("lets") + 0.35, T("lets") + 0.75)
            sm = ease(t, T("lets") + 0.15, T("lets") + 0.60)
            walt(wx, wy, -0.10, dict(lids=0.92 - blink(1.0) - 0.16 * sm, smile=0.10 + 0.55 * sm, gaze=(0, 0), nod=0.02, tilt=0.05 * sm), hook=((-0.305 + 0.045 * S(7.5 * t) * wv, -0.15, 1.40), (-0.05 + 0.22 * S(7.5 * t) * wv, -0.10, 1.0), (0.25, -0.95, 0.0)), left=None, lshape=GRIP, mug=None)
            Mw = tr((wx, wy, 0)) @ rot(-0.10, 4, "Z")
            hp = Mw @ (P(0.135, -0.290, 1.125) * KW)
            walt(wx, wy, -0.10, dict(lids=0.92 - blink(1.0) - 0.16 * sm, smile=0.10 + 0.55 * sm, gaze=(0, 0), nod=0.02, tilt=0.05 * sm), hook=((-0.305 + 0.045 * S(7.5 * t) * wv, -0.15, 1.40), (-0.05 + 0.22 * S(7.5 * t) * wv, -0.10, 1.0), (0.25, -0.95, 0.0)),
                 left=fist(1, hp, (0, 0, 1), (-0.45, -1, 0), KW), lshape=GRIP, mug=tr(hp) @ rot(0.45, 4, "Z") @ tr((-0.060, 0, -0.050)))
            F(2, (LX + 0.7, -1.3, 1.52), (wx, wy, 1.50), 0.5, 24, WARM), F(3, (LX - 1.5, -0.6, 1.4), (wx, wy, 1.3), 0.5, 8, ICE), F(4, (LX + 0.6, 4.0, 3.0), (wx, wy, 1.5), 0.9, 90, ICE)
            hero, wide = P(wx, wy - 0.15, 1.55), 4.5
        else:
            k = ease(t, T("nobody") + 0.55, T("nobody") + 1.05)
            Mw = tr((wx, wy, 0)) @ rot(0.28, 4, "Z")
            hp = Mw @ (P(0.135, -0.290, 1.10 + 0.12 * k) * KW)
            walt(wx, wy, 0.28, dict(lids=0.9 - blink(0.2), smile=0.20, gaze=(0, 0), nod=0.05), left=fist(1, hp, (0, 0, 1), (-0.45, -1, 0), KW), lshape=GRIP, mug=tr(hp) @ rot(0.80, 4, "Z") @ tr((-0.060, 0, -0.050)))
            hx = LX - 4.4 + 1.75 * u
            need("hump").set(tr((hx, 10.4, -1.35 + 0.10 * S(2.6 * t))) @ rot(0.04 * S(2.6 * t), 4, "Y") @ Matrix.Scale(1.22, 4))
            F(2, (LX + 2.6, -2.4, 2.4), (wx, wy, 1.2), 0.7, 44, WARM), F(3, (LX - 1.0, 4.5, 2.8), (wx, wy, 1.4), 0.8, 60, ICE)
            hero, wide = P(wx, wy, 1.4), 12.0
    elif w == "drove":
        night(0.62, 0.8, 0.12)
        need("road").set(True)
        y = 2.2 * u
        car(tr((RX, y, 0)), run=y, lamp=0.9, tail=0.9, dash=0.6, squat=1.0 + 0.10 * S(2.1 * t), heave=0.004 * S(5 * t), roll=0.012 * S(1.5 * t), gain=0.8)
        need("hump").set(tr((RX - 0.02, y - 0.85, 1.580 + 0.012 * S(1.9 * t))) @ Matrix.Diagonal((0.58, 0.46, 0.215 + 0.006 * S(1.9 * t), 1)) @ rot(PI / 2, 4, "Z"))
        kid("me", RX + 0.38, y - 0.04, PI, ZM, legs=False), kid("dee", RX - 0.38, y - 0.05, PI, ZD, legs=False)
        F(2, (RX - 2.6, y - 6.0, 4.2), (RX, y, 1.4), 1.2, 75, ICE)
        hero, wide = P(RX, y - 2.4, 1.2), 12.0
    elif w == "got":
        home(0.52, 0.12)
        sh = ease(t, T("closed") - 0.10, T("closed") + 0.36)
        a = 1.02 - 0.64 * sh
        car(door=(a, 0, 0, 0), dash=0.7, squat=1.0)
        need("hump").set(tr((-0.02, -0.85, 1.580)) @ Matrix.Diagonal((0.58, 0.46, 0.215 + 0.006 * S(1.9 * t), 1)) @ rot(PI / 2, 4, "Z"))
        lift_ = 0.10 * abs(S(2.3 * t))
        need("paw").set(tr((0.86, 0.16, 1.300 + 0.02 * S(1.9 * t))) @ rot(-1.12, 4, "Y") @ Matrix.Scale(0.62, 4), 0.25 + lift_)
        ed = P(0.90 + 1.14 * S(a), 1.0 - 1.14 * C(a), 0.965)
        y = ease(t, t0, T("got") + 0.25)
        kid("me", 1.66 + 0.10 * y, -0.52 - 0.12 * y, 0.62, hands=(None, w_(ed + P(0.0, -0.075, 0.035), (0.10, 0.85, -0.25), (0.05, -0.25, -0.95))), sign=("hang", "rest"), head=0.05, nod=0.02, face=dict(lids=0.86 - blink(1.0) * 0.8, smile=0.26, gaze=(0, 0)))
        F(2, (3.9, -1.5, 2.3), (1.6, -0.5, 1.0), 0.6, 40, PALE), F(3, (-1.5, -3.5, 3.0), (0.3, -0.5, 1.9), 0.7, 40, ICE), F(4, (1.7, -0.9, 2.1), (0.86, 0.16, 1.36), 0.3, 26, ICE)
        st.area[4].visible_glossy = True
        hero, wide = P(1.66, -0.5, 1.05), 6.5
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide * 1.5
    d.focus_distance = focus(st, f)


def movers(st):
    import bpy
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    import tackle as M
    g = st.got
    ok = lambda obs: [o for o in obs if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(me=ok(g["me"].objs()), dee=ok(g["dee"].objs()), mom=ok(g["mom"].objs()), walt=ok(g["walt"].objs()), claw=[g["claw"].o], cup=ok(M.fam(g["cup"])), paw=ok(g["paw"].objs()), hump=[g["hump"].o], door=ok(M.fam(g["shed"].door)),
                car=ok(g["car"].parts), torch=ok(M.fam(g["torch"]))), ("fill", "lamp", "hk_puf", "hk_spl", "hk_rip", "hk_fly", "c_stars", "hk_streak", "hk_pour", "hk_sglow")

import json

CAPS = [("38.68", "45.575", 1640), ("55.30", "57.168", 1640), ("66.535", "69.72", 1640), ("69.73", "71.95", 1700)]
RIDE = [("back1-0.30", "b1-0.25", 0.10), ("walks-0.40", "tries-0.35", 1.0), ("from2-0.15", "four2-0.30", 0.25), ("g1-0.35", "got-0.35", 0.35)]
BLACK = []
PAIRS = (("me", "claw"), ("me", "car"), ("dee", "car"), ("mom", "claw"), ("mom", "cup"), ("walt", "claw"), ("walt", "cup"), ("walt", "car"), ("walt", "door"), ("claw", "car"), ("claw", "door"), ("paw", "door"), ("paw", "claw"), ("paw", "car"), ("hump", "car"), ("me", "dee"), ("me", "walt"), ("dee", "walt"), ("dee", "torch"), ("paw", "walt"), ("me", "paw"))
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
_VO = json.loads((Path(__file__).resolve().parents[3] / "assets/horror/gaveback_vo.json").read_text())["marks"]


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def surf(at, to, vol, bar=0, fade=0.6, fadein=0.01, **k):
    """The guitar at the drive-in; bar: 0..7, 2.12 s each."""
    return ("surf90", at, to, vol, dict(loop=False, start=0.02 + 2.12 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.9, fadein=0.05, **k):
    """The same, out over the water; bar: 0..7, 4.24 s each."""
    return ("low90", at, to, vol, dict(loop=False, start=0.02 + 4.24 * bar, fade=fade, fadein=fadein, **k))


NIGHT = lambda a, b, v=0.16, start=0.0, **k: ("lake90", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
SHED = lambda a, b, v=0.18, start=0.0, **k: ("shed90", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
CAR = lambda a, b, v=0.20, start=0.0, **k: ("drive90", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731

MIX = [
    # there was a hook on our car door
    NIGHT("0", "back1-0.30", 0.14, 0.5, lp=5000), one("swing90", "0+0.08", 3.1, 0.34, 0.05, start=0.30), surf("0+0.05", "b1-0.35", 0.26, 0, 0.8),
    # we went back to return it
    CAR("back1-0.30", "b1-0.25", 0.22, 1.0),
    # the lake, the stars
    NIGHT("b1-0.25", "b2-0.25", 0.26, 3.0), low("b1-0.10", "b2-0.30", 0.22, 0, 0.7), one("star90", "shooting-0.05", 2.4, 0.34, 0.05),
    # the man with the hook
    NIGHT("b2-0.25", "walks-0.40", 0.13, 8.0, lp=1600), one("torch90", "b2-0.10", 0.4, 0.40, 0.04), low("man1-0.10", "tries-0.40", 0.24, 4, 0.5),
    NIGHT("walks-0.40", "tries-0.35", 0.28, 10.0), one("walk_leaves", "walks-0.15", 2.3, 0.26, 0, fade=0.4),
    # he tries every car door: click
    NIGHT("tries-0.35", "b3-0.30", 0.12, 1.0, lp=1400), one("pin90", "tries+1.42", 0.4, 0.62, 0.05),
    # something scratched along our car
    NIGHT("b3-0.30", "b4-0.20", 0.10, 4.0, lp=1000), one("scratch90", "some1-0.10", 6.15, 0.62, 0.0, fade=0.06), low("from1-0.10", "b4-0.25", 0.18, 5, 0.3),
    # my sister isn't scared of anything
    NIGHT("b4-0.20", "home1-1.05", 0.14, 6.0, lp=1400), one("breath_in", "b4+0.10", 1.4, 0.10), one("away90", "home1-1.70", 2.55, 0.80, 0.05, fade=0.3), NIGHT("home1-1.05", "home1-0.08", 0.14, 9.0),
    one("skid90", "home1-0.08", 2.4, 0.74), NIGHT("home1-0.08", "c1-0.15", 0.14, 2.0),
    # still swinging
    NIGHT("c1-0.15", "c2-0.35", 0.18, 5.0), low("c1-0.05", "handle-0.30", 0.20, 6, 0.5), one("swing90", "there2+0.10", 2.0, 0.30, 0.05), one("swing90", "handle-0.10", 3.0, 0.40, 0.05), low("handle+0.10", "c2-0.35", 0.22, 7, 0.4),
    # Mom
    NIGHT("c2-0.35", "d1-0.30", 0.15, 8.0), one("home_door", "c2-0.35", 1.2, 0.20), surf("k1-0.05", "coffee1+0.05", 0.20, 4, 0.10), one("ting90", "k1-0.02", 1.2, 0.26, 0.03, lp=5000), one("tip90", "coffee1+0.28", 1.7, 0.66, 0.05),
    # there's only one man at the lake with a hook
    one("pass90", "d1-0.30", 4.0, 0.44, 0, fade=0.12), surf("d1-0.10", "d2-0.40", 0.20, 0, 0.5),
    NIGHT("walt1-0.35", "d2-0.35", 0.18, 11.0), one("door90", "boats-0.42", 1.9, 0.30, 0.05), one("grav90", "walt1-0.10", 2.3, 0.26),
    # he was holding his coffee
    SHED("d2-0.35", "d3-0.30", 0.22, 0.5), one("ting90", "holding+0.02", 1.9, 0.42, 0.03),
    SHED("d3-0.30", "k2-0.20", 0.22, 3.0), one("ting90", "ours-0.30", 1.4, 0.34, 0.03, lp=4200), one("tock90", "ours+0.32", 0.30, 0.40, 0.05, fade=0.06),
    SHED("k2-0.20", "d4-0.20", 0.22, 6.0),
    # one hook makes one scratch; we had five
    NIGHT("d4-0.20", "d5-0.35", 0.18, 1.5), one("grav90", "d4-0.15", 1.7, 0.38), low("walked-0.10", "d5-0.40", 0.20, 0, 0.5), one("trace90", "one2-0.05", 1.6, 0.52), one("pat90", "five-0.02", 0.55, 0.52, 0.05),
    # it didn't ring
    SHED("d5-0.35", "e1-0.35", 0.18, 8.0), one("tock90", "tapped+0.12", 1.4, 0.78, 0.05),
    # that's not a hook
    one("glow90", "k3-0.38", 2.9, 0.48, 0, fade=0.5), low("nota-0.05", "e1-0.40", 0.18, 3, 0.4),
    # something scratched along the wall outside
    SHED("e1-0.35", "e2-0.25", 0.18, 2.0), one("wall90", "some2-0.10", 2.75, 0.74, 0, fade=0.15), one("rip90", "from2-0.05", 3.65, 0.82, 0.10, fade=0.2), one("chips90", "four2-0.32", 1.6, 0.50), low("four2-0.10", "e2-0.30", 0.24, 6, 0.6),
    # Walt opened the door, just a little
    SHED("e2-0.25", "hung-0.45", 0.17, 7.0), one("door90", "opened-0.22", 2.5, 0.58, 0.05), low("opened+0.40", "k4-0.25", 0.22, 7, 0.5),
    NIGHT("hung-0.45", "e3-0.75", 0.20, 5.0, lp=3000), one("nail90", "hung+0.36", 1.2, 0.62, 0.05), ("breath88", "k4-0.25", "e3-0.75", 0.22, dict(LOOP, start=0.4, fadein=0.3, fade=0.3)),
    # something took it, very gently
    NIGHT("e3-0.75", "f1-0.35", 0.12, 9.0, lp=1500), one("paw90", "took-1.00", 3.0, 0.72), one("thanks90", "gently-0.30", 2.3, 0.40, fade=0.4), low("took-0.60", "f1-0.35", 0.18, 4, 0.5),
    # people say it's him
    NIGHT("f1-0.35", "lets-0.30", 0.26, 2.0), low("f1-0.25", "lets-0.35", 0.26, 0, 0.4), NIGHT("lets-0.30", "nobody-0.35", 0.22, 6.0), surf("lets-0.25", "nobody-0.40", 0.24, 4, 0.4),
    NIGHT("nobody-0.35", "g1-0.35", 0.22, 9.0), one("wade90", "nobody-0.20", 3.0, 0.62, 0, fade=0.4), low("nobody-0.10", "g1-0.35", 0.18, 6, 0.4),
    # slowly
    CAR("g1-0.35", "got-0.35", 0.24, 4.0), one("roof90", "drove-0.10", 2.6, 0.56), surf("g1-0.20", "closed+0.38", 0.22, 6, 0.10),
    # and I closed my door
    NIGHT("got-0.35", "end", 0.16, 11.0, lp=5000, fade=0.1), one("car_latch90x", "got-0.10", 0.9, 0.0), one("slam90", "closed+0.45", 1.3, 0.95, 0.10), one("swing90", "closed+0.62", 1.35, 0.36, 0.05, fade=0.02),
]
MIX = [q for q in MIX if q[0] != "car_latch90x"]
SOUND = dict(drone=[("0", 0.0), ("some1-0.2", 0.10), ("from1", 0.22), ("b4-0.2", 0.0), ("handle", 0.12), ("c2-0.35", 0.0), ("some2", 0.14), ("from2", 0.26), ("four2", 0.14), ("opened", 0.18), ("took", 0.22), ("f1-0.35", 0.0), ("nobody", 0.14), ("g1", 0.05), ("got", 0.0)],
             booms=[("from2-0.02", 0.60), ("closed+0.45", 0.30)], heart=[("from1-0.2", "b4-0.25"), ("opened+0.4", "hung-0.45")], sting=[])
EP = dict(
    slug="gaveback", look="drivein", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[],
    spoken={}, gap=0.66,
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="There was a hook hanging from our car door. ... So we went back to return it.", pre=0.40, post=0.60, marks={"there1": "There", "hook1": "hook", "door1": "door", "back1": "back", "return": "return"}),
        dict(id="b1", text="The night before, my sister drove me out to the lake, ... to look for shooting stars.", post=0.50, marks={"night": "night", "lake1": "lake", "shooting": "shooting"}),
        dict(id="b2", text="She told me about the man with the hook. ... He walks around out there at night, she said. ... And he tries every car door.", post=0.90, gain=1.25, marks={"told": "told", "man1": "man", "walks": "walks", "tries": "tries"}),
        dict(id="b3", text="Then something scratched along our car. ... From the back, ... all the way to the front.", post=0.55, marks={"some1": "something", "from1": "From", "all1": "all", "front1": "front"}),
        dict(id="b4", text="My sister isn't scared of anything. ... We were home in four minutes.", post=0.55, marks={"scared1": "scared", "home1": "home", "four1": "four"}),
        dict(id="c1", text="And there it was. ... On our door handle. ... Still swinging.", post=0.60, marks={"there2": "there", "handle": "handle", "swing": "swinging"}),
        dict(id="c2", text="Mom wasn't scared. ... She was worried.", post=0.30, marks={"mom": "Mom", "worried": "worried"}),
        dict(id="k1", voice="mom90", text="That poor man! ... How is he supposed to hold his coffee?", post=0.65, gain=1.75, marks={"poor": "poor", "coffee1": "coffee"}),
        dict(id="d1", text="There's only one man at the lake with a hook. ... His name is Walt. ... He fixes boats.", post=0.50, marks={"one1": "one", "walt1": "Walt", "boats": "boats"}),
        dict(id="d2", text="He was holding his coffee.", post=1.00, marks={"holding": "holding", "coffee2": "coffee"}),
        dict(id="d3", text="We looked at his hook. ... We looked at ours.", post=0.70, marks={"his1": "his", "ours": "ours"}),
        dict(id="k2", voice="walt90", text="That's not mine.", post=0.70, gain=2.1, marks={"mine": "mine"}),
        dict(id="d4", text="He walked around our car. ... One hook makes one scratch, he said. ... We had five.", post=0.75, marks={"walked": "walked", "one2": "One", "had": "had", "five": "five"}),
        dict(id="d5", text="Then he tapped it on the table. ... It didn't ring.", post=0.80, marks={"tapped": "tapped", "ring": "ring"}),
        dict(id="k3", voice="walt90", text="That's not a hook.", post=1.05, gain=2.1, marks={"nota": "hook"}),
        dict(id="e1", text="And something scratched along the wall outside. ... From the back, ... all the way to the front. ... Four scratches, this time.", post=0.65, marks={"some2": "something", "wall": "wall", "from2": "From", "all2": "all", "front2": "front", "four2": "Four"}),
        dict(id="e2", text="Walt opened the door. ... Just a little. ... And he hung it on the outside.", post=0.45, gain=1.12, marks={"opened": "opened", "little": "little", "hung": "hung", "outside": "outside"}),
        dict(id="k4", voice="walt90", text="You dropped this.", post=1.30, gain=2.2, marks={"dropped": "dropped"}),
        dict(id="e3", text="Something took it. ... Very gently.", post=0.80, marks={"took": "took", "gently": "gently"}),
        dict(id="f1", text="People say it's him out there at night. ... He lets them. ... That way, nobody goes looking.", post=0.75, gain=1.35, marks={"people": "People", "lets": "lets", "nobody": "nobody", "looking": "looking"}),
        dict(id="g1", text="We drove home. ... Slowly. ... I got out, ... and I closed my door.", post=0.70, gain=1.15, marks={"drove": "drove", "slowly": "Slowly", "got": "got", "closed": "closed"}),
        dict(id="tip", hold=0.15),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

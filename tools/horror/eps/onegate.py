"""Nightmare Minutes EP105, decision: a field with one gate, and nobody can find it, except the one who never touched the ground. No gore, nobody is hurt.
Rule for the pictures: red is the way out: the gate, and my sister's shoes. Nothing else is red."""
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


# She always points to the gate, also when there isn't one. The gate is in the wall towards -Y, the kitchen light beyond the wall towards +Y.
SHOTS = (("0", "cant1-0.42", "hook"), ("cant1-0.42", "b1-0.25", "above"), ("b1-0.25", "thats1-0.30", "day"), ("thats1-0.30", "b2-0.25", "window"), ("b2-0.25", "shoes1-0.30", "carry"),
         ("shoes1-0.30", "b3-0.25", "shoes"), ("b3-0.25", "back1-0.35", "along"), ("back1-0.35", "s1-0.20", "back"), ("s1-0.20", "grandma1-0.25", "point"), ("grandma1-0.25", "stepped1-0.25", "sod"),
         ("stepped1-0.25", "keeps1-0.35", "step"), ("keeps1-0.35", "unless1-0.20", "keep"), ("unless1-0.20", "c1-0.30", "feet"), ("c1-0.30", "w1-0.10", "ask1"),
         ("w1-0.10", "field1-0.45", "climb"), ("field1-0.45", "other1-0.30", "field1"), ("other1-0.30", "got1-0.10", "other"), ("got1-0.10", "rw1", "got1"), ("rw1", "e1-0.10", "ask1b"),
         ("e1-0.10", "left1+0.10", "socks"), ("left1+0.10", "stuck1-0.45", "swap"), ("stuck1-0.45", "e2-0.25", "stuck"), ("e2-0.25", "ran1-0.35", "gate"), ("ran1-0.35", "into1-0.15", "run"),
         ("into1-0.15", "s2-0.20", "into"), ("s2-0.20", "c2-0.25", "there2"), ("c2-0.25", "w2-0.10", "ask2"),
         ("w2-0.10", "never1-0.25", "run2"), ("never1-0.25", "path1-0.45", "never"), ("path1-0.45", "mine1-0.45", "path"), ("mine1-0.45", "got2-0.12", "mine"), ("got2-0.12", "rw2", "got2"), ("rw2", "f1-0.10", "ask2b"),
         ("f1-0.10", "f2-0.25", "where"), ("f2-0.25", "touch1-1.10", "shoes2"), ("touch1-1.10", "f3-0.25", "soles"), ("f3-0.25", "s4-0.15", "eyes"),
         ("s4-0.15", "l2-0.15", "st1"), ("l2-0.15", "no1-0.15", "st2"), ("no1-0.15", "g1-0.15", "st3"), ("g1-0.15", "soup1-0.55", "warm"), ("soup1-0.55", "g2-0.20", "soup"),
         ("g2-0.20", "took1-0.20", "bed"), ("took1-0.20", "still2-0.35", "took"), ("still2-0.35", "h1-0.25", "grass"), ("h1-0.25", "h2-0.25", "room"), ("h2-0.25", "end-0.55", "asleep"), ("end-0.55", "end", "loop"))
SX, PX, KX, QX = 800.0, 400.0, 1200.0, 2400.0
AX, AY, RC, GX = 6.6, 10.5, 2.2, 1.2                            # as in lea.py
START = ((-0.02, -3.05, 1.28), (0.06, 0.0, 1.13), 36)
A1, A2 = ((0.02, -3.10, 1.30), (0.10, -1.0, 1.22), 37), ((0.36, -0.75, 1.32), (0.56, 1.5, 1.24), 37)     # where we stand when we have to decide
SWAP = (5.62, -1.50)                                            # beside the wall
LIT = ((KX - 0.86, 1.86, 1.52), (KX + 0.36, -1.9, 0.99), 21)    # the kitchen, always from the same place


def shot(T, t):
    for a, b, w in SHOTS:
        if t < T(b):
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T(SHOTS[-1][1])


def track(s, d=1.10):
    """s metres along the wall from the gate, d metres from it: x, y, and the way we face when s grows."""
    a, b = AX - RC, AY - RC
    s = s + GX + a
    n = 4 * a + 4 * b + 2 * math.pi * RC
    s %= n
    for k in range(4):
        ln = 2 * a if k % 2 == 0 else 2 * b
        if s < ln:
            t = s - ln / 2
            x, y, nx, ny = ((t, -AY, 0, 1), (AX, t, -1, 0), (-t, AY, 0, -1), (-AX, -t, 1, 0))[k]
            break
        s -= ln
        if s < RC * math.pi / 2:
            q = s / RC - math.pi / 2 + k * math.pi / 2
            cx, cy = ((a, -b), (a, b), (-a, b), (-a, -b))[k]
            x, y, nx, ny = cx + RC * math.cos(q), cy + RC * math.sin(q), -math.cos(q), -math.sin(q)
            break
        s -= RC * math.pi / 2
    return x + nx * d, y + ny * d, math.atan2(ny, nx)


def t3(s, d, z):
    x, y, _ = track(s, d)
    return (x, y, z)


def steer(u):
    """With my eyes closed: where I am u seconds after the first "Left" (x, y, the way I face)."""
    a0, a1 = 0.10, 0.95
    x, y, a, n = 0.95, 2.0, a0, 40
    for i in range(n):
        q = u * (i + 0.5) / n
        a = a0 + (a1 - a0) * ease(q, 0.35, 1.15) + 0.75 * ease(q, 2.0, 2.8)
        x, y = x + 0.95 * math.sin(a) * u / n, y - 0.95 * math.cos(a) * u / n
    return x, y, a0 + (a1 - a0) * ease(u, 0.35, 1.15) + 0.75 * ease(u, 2.0, 2.8)


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="onegate"))

    def ride(w, f, n=9):
        """A camera that goes along: f(seconds since the shot began, 0..1) -> (place, target, lens)."""
        a, b = next((T(a), T(b)) for a, b, k in SHOTS if k == w)
        return [("0" if i == 0 else "1" if i == n - 1 else f"{a + (b - a) * i / (n - 1):.3f}", *f((b - a) * i / (n - 1), i / (n - 1))) for i in range(n)]

    def front(u, _):
        x, y, a = steer(u)
        a = 0.10 + 0.6 * (a - 0.10)
        return (x + 2.0 * math.sin(a) - 0.25, y - 2.0 * math.cos(a), 1.36), (x + 0.02, y, 1.24), 38

    def up(u, _):
        x, y, a = steer(u + 1.55)
        return (x - 0.5, y - 3.1, 5.0), (x + 0.2, y - 0.4, 0.5), 38
    A = dict(
        hook=[("0", *START), ("1", (0.00, -3.45, 1.30), (0.06, 0.0, 1.13), 36)],
        above=[("0", (0.0, -13.5, 21.0), (0.0, -0.8, 0.0), 35), ("1", (0.0, -14.8, 24.0), (0.0, -0.8, 0.0), 35)],
        day=[("0", (2.95, -6.0, 1.22), (1.20, -10.3, 0.82), 30), ("1", (3.00, -6.05, 1.22), (1.52, -9.6, 0.84), 31)],
        window=[("0", (0.02, -2.95, 1.64), (0.14, 0.4, 1.46), 33), ("1", (0.04, -2.72, 1.62), (0.12, 0.4, 1.47), 35)],
        carry=[("0", (-1.05, -2.35, 1.02), (0.12, 0.9, 0.88), 36), ("1", (-0.95, -2.15, 1.04), (0.10, 0.3, 0.90), 36)],
        shoes=[("0", (0.62, -1.02, 0.60), (0.20, -0.10, 0.55), 48), ("1", (0.54, -0.82, 0.58), (0.20, -0.10, 0.545), 50)],
        along=[("0", t3(20.8, 2.6, 1.18), t3(16.6, 0.92, 0.84), 30), ("1", t3(20.6, 2.5, 1.16), t3(16.8, 0.92, 0.82), 31)],
        back=[("0", t3(50.6, 2.5, 1.12), t3(46.6, 0.95, 0.84), 30), ("1", t3(50.5, 2.4, 1.10), t3(46.9, 0.95, 0.82), 31)],
        point=[("0", (-0.35, 1.45, 1.36), (2.2, 1.72, 1.27), 37), ("points1-0.20", (-0.28, 1.45, 1.36), (2.2, 1.72, 1.28), 38), ("1", (0.02, 1.50, 1.36), (2.2, 1.78, 1.31), 41)],
        sod=[("0", (SX + 0.52, -1.02, 0.62), (SX + 0.02, 0.06, 0.10), 40), ("1", (SX + 0.30, -0.62, 0.46), (SX, 0.0, 0.07), 43)],
        step=[("0", (SX + 0.22, -0.92, 0.46), (SX + 0.04, 0.04, 0.14), 40), ("1", (SX + 0.16, -0.72, 0.40), (SX + 0.03, 0.02, 0.10), 43)],
        keep=[("0", (0.15, -6.7, 1.22), (1.15, -10.5, 0.66), 32), ("1", (0.22, -6.9, 1.20), (1.15, -10.5, 0.66), 33)],
        feet=[("0", (0.30, -1.32, 0.34), (0.03, -0.05, 0.32), 42), ("1", (0.26, -1.18, 0.32), (0.03, -0.05, 0.31), 44)],
        ask1=[("0", (0.02, -3.30, 1.31), *A1[1:]), ("1", *A1)],
        ask1b=[("0", *A1), ("1", *A1)],
        climb=[("0", (1.10, 13.2, 1.62), (1.62, 10.5, 1.42), 36), ("1", (1.18, 12.9, 1.72), (1.62, 10.5, 1.58), 37)],
        field1=[("0", (0.95, -12.3, 2.35), (-0.55, -2.0, 0.55), 25), ("1", (0.85, -11.9, 2.45), (-0.55, -2.0, 0.60), 25)],
        other=[("0", (0.92, 1.15, 1.66), (1.10, 10.3, 1.42), 38), ("some1-0.35", (0.92, 1.25, 1.66), (1.14, 10.3, 1.42), 39), ("some1+0.75", (1.12, 1.9, 1.68), (1.55, 10.3, 1.42), 78), ("1", (1.12, 1.9, 1.68), (1.56, 10.3, 1.45), 84)],
        got1=ride("got1", lambda u, k: ((QX + 0.6 - 0.6 * k, 2.6 - 40.0 * k ** 1.7, 3.6 + 54.0 * k ** 1.6), (QX + 1.6 - 1.6 * k, 12.5 + 1.0 * k, 1.2 - 1.2 * k), 30 - 2 * k), 9),
        socks=[("0", (2.95, -1.70, 1.22), (6.0, -1.28, 0.84), 34), ("1", (3.10, -1.68, 1.18), (6.0, -1.28, 0.84), 35)],
        swap=[("0", (4.18, -1.66, 0.42), (5.58, -1.50, 0.20), 46), ("1", (4.26, -1.62, 0.40), (5.58, -1.50, 0.19), 47)],
        stuck=[("0", (4.42, -1.86, 0.20), (5.30, -1.585, 0.17), 50), ("1", (4.58, -1.80, 0.20), (5.30, -1.590, 0.165), 56)],
        gate=[("0", (0.35, -4.9, 1.62), (1.15, -10.5, 0.92), 31), ("1", (0.42, -5.4, 1.58), (1.18, -10.5, 0.90), 32)],
        run=[("0", (2.25, -14.0, 1.02), (1.15, -10.4, 0.92), 32), ("1", (2.35, -14.4, 1.02), (1.20, -11.0, 0.88), 32)],
        into=[("0", (0.10, -5.1, 1.40), (1.02, -9.2, 1.02), 32), ("1", (0.18, -5.5, 1.38), (1.05, -9.2, 1.00), 33)],
        there2=[("0", (0.80, -6.35, 1.50), (1.26, -8.3, 1.36), 42), ("1", (0.84, -6.45, 1.50), (1.26, -8.3, 1.36), 43)],
        ask2=[("0", (0.34, -0.95, 1.33), *A2[1:]), ("1", *A2)],
        ask2b=[("0", *A2), ("1", *A2)],
        run2=ride("run2", lambda u, k: ((0.55, -9.4 + 2.5 * u, 1.55), (-0.30, -3.0 + 2.5 * u, 1.30), 30), 7),
        never=ride("never", lambda u, k: ((0.55, -8.0 + 2.5 * u, 1.62), (-0.42, 1.0 + 2.5 * u, 1.62), 40), 9),
        path=[("0", (PX - 1.55, 0.20, 0.92), (PX + 0.14, 4.0, 0.34), 32), ("1", (PX - 1.40, -0.20, 0.96), (PX + 0.12, 3.2, 0.26), 32)],
        mine=[("0", (PX + 0.04, -1.02, 0.34), (PX + 0.20, -0.02, -0.52), 40), ("1", (PX + 0.06, -0.88, 0.20), (PX + 0.21, -0.03, -0.55), 44)],
        got2=[("0", (2.95, 1.10, 1.22), (6.05, 3.00, 0.50), 35), ("1", (3.10, 1.22, 1.18), (6.05, 3.05, 0.50), 37)],
        where=[("0", (-0.35, 1.45, 1.36), (2.2, 1.72, 1.27), 38), ("1", (-0.20, 1.45, 1.36), (2.2, 1.74, 1.29), 40)],
        shoes2=[("0", (0.70, -1.30, 0.96), (0.14, -0.02, 0.84), 40), ("looked1+0.55", (0.68, -1.18, 0.78), (0.18, -0.08, 0.64), 43), ("1", (0.56, -0.74, 0.60), (0.215, -0.10, 0.545), 52)],
        soles=[("0", (0.14, -1.70, 0.30), (0.02, -0.10, 0.40), 38), ("touch1-0.35", (0.12, -1.66, 0.56), (0.0, -0.30, 0.70), 46), ("1", (0.10, -1.60, 0.60), (0.0, -0.30, 0.72), 50)],
        eyes=[("0", (0.68, -0.20, 1.38), (0.93, 1.5, 1.34), 44), ("1", (0.72, -0.02, 1.38), (0.93, 1.5, 1.34), 47)],
        st1=ride("st1", front, 9),
        st2=ride("st2", up, 9),
        st3=[("0", (3.75, -7.05, 1.52), (1.55, -10.0, 0.86), 30), ("1", (3.60, -7.15, 1.50), (1.45, -10.0, 0.84), 30)],
        warm=[("0", (KX + 0.32, -0.10, 1.34), (KX + 0.52, -1.45, 1.32), 42), ("1", (KX + 0.36, -0.18, 1.34), (KX + 0.52, -1.45, 1.31), 44)],
        soup=[("0", *LIT), ("1", *LIT)],
        bed=[("0", *LIT), ("1", *LIT)],
        took=[("0", (KX - 0.42, -0.12, 0.90), (KX - 0.90, -1.95, 0.58), 30), ("1", (KX - 0.45, -0.20, 0.86), (KX - 0.90, -1.95, 0.56), 31)],
        grass=[("0", (KX - 0.40, -0.76, 0.40), (KX - 0.80, -1.40, 0.07), 38), ("1", (KX - 0.44, -0.92, 0.30), (KX - 0.79, -1.40, 0.055), 42)],
        room=[("0", *LIT), ("1", *LIT)],
        asleep=[("0", (KX, -0.03, 5.5), (KX, 0.0, 0.0), 31), ("1", (KX, -0.03, 6.6), (KX, 0.0, 0.0), 31)],
        loop=[("0", (-0.04, -2.85, 1.27), (0.06, 0.0, 1.13), 36), ("1", *START)],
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
    import lea as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 260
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

    def quilt():
        g = st.got
        q = M.Quilt(m, g["field"])
        q.people(g["over"], M.FAR)
        return q
    st.make = dict(field=lambda: M.Field(m), humps=lambda: M.Humps(m), me=lambda: M.me_(m), sis=lambda: M.sis_(m), pair=lambda: M.Pair(st.got["me"], st.got["sis"]),
                   over=lambda: M.bake_pair(st.got["pair"], "le_over", z=0.42, lean=0.16, nod=0.1, nod_=0.1, hands=tuple(M.B.grip(V3((s * 0.24, -0.40, 1.20)), V3((0, -1, -0.2)), V3((0, 0.2, -1))) for s in (-1, 1))),
                   behind=lambda: M.bake_pair(st.got["pair"], "le_behind", nod_=0.02, yaw=-0.2), ours=lambda: M.MC.put("le_ours", st.got["behind"], M.FAR),
                   quilt=quilt, patch=lambda: M.Patch(m), rut=lambda: M.Rut(m), kit=lambda: M.Kitchen(m), mom=lambda: M.mom_(m), steam=lambda: M.Steam(), tuft=lambda: M.tuft(m), spr=lambda: M.sprout(m),
                   seat=lambda: M.seat(m), ladle=lambda: M.ladle(m), al=lambda: M.sleeve(m, "le_al", -1), ar=lambda: M.sleeve(m, "le_ar", 1), glint=lambda: M.SA.Glint(m), puff=lambda: M.E.Puffs("le_puff", 6, 1.2))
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


WARM, PALE, COLD, MOON, HONEY = (1.0, 0.78, 0.52), (1.0, 0.92, 0.82), (0.62, 0.76, 1.0), (0.50, 0.62, 1.0), (1.0, 0.62, 0.28)


def animate(st, f):
    import birch as BI
    import lea as M
    from mathutils import Matrix, Vector as V3
    PI, S, C, G2 = math.pi, math.sin, math.cos, math.pi / 2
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
    cam = V3(f["cam"].translation)
    sc, m = st.sc, st.m
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
        calm()
    if not hasattr(st, "says"):
        st.says = {k: BI.words("onegate", [k]) for k in ("s1", "s2", "s3", "s4")}
    g = st.got
    me, si, two, fl, hu, kit, mo = g["me"], g["sis"], g["pair"], g["field"], g["humps"], g["kit"], g["mom"]
    # ---- everything away, everything as it was made
    two.alone(), me.hide(), si.hide()
    mo.pose(M.FAR, dict(lids=1, smile=0, jaw=0, gaze=(0, 0)))
    for q in ("tuft", "spr", "glint", "steam"):
        g[q].set()
    g["puff"].hide(), g["al"].place(), g["ar"].place()
    g["ours"].matrix_world = g["seat"].matrix_world = g["ladle"].matrix_world = M.FAR
    kitchen = w in ("warm", "soup", "bed", "took", "grass", "room", "asleep")
    fl.set(not kitchen and w not in ("sod", "step", "path", "mine", "got1")), hu.set(), g["quilt"].set(w == "got1"), g["patch"].set(w in ("sod", "step")), g["rut"].set(w in ("path", "mine")), kit.set(kitchen)
    me.wear("right" if t < T("e1") else "swapped")
    si.wear()
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.3) - 1.7) / 0.085)    # noqa: E731
    lips = lambda k: BI.talk(st.says[k], t) if T(k) - 0.05 <= t <= T(k + "_e") + 0.10 else 0.0    # noqa: E731

    # ---- light
    def haze(c):
        if st.__dict__.get("fog") != c:
            st.fog = c
            BI.mist(c)

    def sun(e, col, d, big=0.12):
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, col, big
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def dusk(n, x=0.62, d=(-0.40, 0.45, -0.70), e=1.0):
        """n 0: the sun has just gone. 1: the first stars."""
        mix = lambda a, b: tuple(p + (q - p) * n for p, q in zip(a, b))    # noqa: E731
        st.sky(mix((0.52, 0.215, 0.150), (0.098, 0.066, 0.135)), mix((0.066, 0.078, 0.225), (0.006, 0.011, 0.046)), 1.0)
        st.amb.default_value = 1.10 + 0.25 * n
        sun((1.7 - 0.7 * n) * e, mix((1.0, 0.74, 0.62), (0.58, 0.68, 1.0)), d, 0.12)
        sc.view_settings.exposure = x + 0.22 * n
        haze(tuple(round(q, 3) for q in mix((0.225, 0.130, 0.150), (0.054, 0.046, 0.098))))

    def day():
        st.sky((0.72, 0.80, 0.84), (0.22, 0.42, 0.74), 1.0)
        st.amb.default_value = 0.85
        sun(4.6, (1.0, 0.93, 0.80), (-0.55, -0.42, -0.66), 0.02)
        sc.view_settings.exposure = 0.05
        haze((0.55, 0.66, 0.72))

    def indoors(k=1.0, x=0.62, door=None, lid=True, fire=1.0):
        kit.set(True, door, k, fire, lid)
        st.sky((0.016, 0.017, 0.040), (0.006, 0.008, 0.022), 1.0)
        st.amb.default_value = 0.9
        sun(0.0, (1, 1, 1), (0, 0, -1))
        sc.view_settings.exposure = x + 0.16
        haze((0.054, 0.046, 0.098))

    def key(k, q, e, side=0.7, up=0.7, dist=1.9, size=0.7, col=PALE):
        """A lamp beside the camera: side in radians (+ to the camera's right)."""
        q = V3(q)
        d = V3((cam.x - q.x, cam.y - q.y, 0)).normalized()
        s = V3((-d.y, d.x, 0))
        F(k, q + (d * C(side) + s * S(side)) * dist + V3((0, 0, up)), q, size, e, col)

    def rim(k, q, e, col=HONEY):
        """The light from home on their backs."""
        F(k, V3(q) + V3((-0.7, 2.3, 0.75)), q, 0.5, e, col)

    # ---- the two of us
    def fc(**kw):
        d = dict(lids=1 - blink(), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        d.update(kw)
        return d

    def pose(x, y, a, z=None, lean=0.08, step=None, sway=None, mine=None, hers=None, stick=True, **kw):
        z = M.gz1(x, y) if z is None else z
        if step is not None:
            z += 0.018 * abs(S(step / 0.31 * G2))
        X = two.set(x, y, a, z, step=step, lean=lean, face=fc(**(mine or {})), face_=dict(lids=1 - blink(1.3), smile=0.45, jaw=0.0, gaze=(0, 0), **{}) | (hers or {}), sway=S(2.6 * t) * 0.5 if sway is None else sway, **kw)
        if stick:
            stuck()
        return X

    def stuck(to=(0.0, 0.0), k=0.0):
        me.g.root.id_data  # noqa: B018
        M.bpy.context.view_layer.update()
        g["tuft"].set(M.on_shoe(me.shoe[0]), to, k, 0.0, t)

    def hand(X, p, F_, n):
        R = X.to_3x3().normalized()
        return B.grip(X @ V3(p), (R @ V3(F_)).normalized(), (R @ V3(n)).normalized())

    def gate_dir(x, y, up=-0.06):
        return V3((GX - x, -AY - y, 0)).normalized() + V3((0, 0, up))
    hero, wide = (0.2, -1.0, 1.25), 1.0
    west = (0.62, 0.20, -0.55)

    # ================================================================ this field has one gate
    if w == "hook":
        dusk(0.55)
        q = ease(t, T("came1") - 0.3, T("came1") + 0.1)
        hd = 0.55 * S(1.55 * (t + 0.35)) * (1 - 0.4 * q)
        pose(0.2, -1.0, 0.0, head=hd, nod=-0.04, mine=dict(gaze=(0.5 * S(1.55 * (t + 0.6)), 0.0), smile=-0.30, lids=1.08 - blink()), yaw=0.10, nod_=0.02, point=(0.42, -0.90, 0.06), hers=dict(smile=0.35, gaze=(0.2, 0)))
        key(0, (0.25, -1.0, 1.25), 34, 0.75, 0.75), rim(1, (0.2, -1.0, 1.35), 26), hu.set(True, t=t)
        hero, wide = (0.22, -1.14, 1.28), 1.3
    elif w == "above":
        dusk(0.55, 0.95, e=1.4)
        pose(0.2, -1.0, 0.0, head=0.7 * S(1.8 * t), point=(0.42, -0.90, 0.06)), hu.set(True, t=t)
        F(0, (0.2, -4.0, 5.0), (0.2, -1.0, 0.8), 1.5, 260, PALE)
        hero, wide = (0.2, -1.0, 1.0), 4.0

    # ================================================================ our own field
    elif w == "day":
        day()
        fl.set(True, 1.32)
        y = -12.4 + 0.80 * u
        a = PI + 0.10
        me.g.hands[0].sign("rest"), me.g.hands[1].sign("rest")
        me.stand(1.45 - 0.07 * u, y, a, z=M.gz1(1.4, y) + 0.018 * abs(S(0.80 * u / 0.31 * G2)), step=0.80 * u, nod=-0.05, head=0.12 * S(1.3 * u), face=fc(smile=0.6))
        F(0, (3.4, -7.0, 2.4), (1.4, -9.5, 1.0), 1.2, 60, PALE)
        hero, wide = (1.35, y + 0.1, 1.1), 1.6
    elif w == "window":
        dusk(0.45)
        q = ease(t, T("light1") - 0.55, T("light1") - 0.05)
        pose(0.50, -0.40, PI, side=-1, head=0.10, nod=-0.10 * q, yaw=-1.20, nod_=0.0, point=(0.74, -0.67, 0.06), hers=dict(smile=0.55, gaze=(-0.3, 0)))
        key(0, (0.45, -0.4, 1.3), 30, 0.7, 0.8), rim(1, (0.45, -0.4, 1.35), 20)
        hero, wide = (0.42, -0.55, 1.4), 2.2
    elif w == "carry":
        dusk(0.45)
        s_ = 0.95 * u
        pose(0.12 + 0.02 * u, 2.1 - s_, 0.0, step=s_, head=-0.10, mine=dict(smile=0.05), yaw=0.35 * S(1.7 * t), nod_=-0.05, tilt_=0.12 * S(2.3 * t), hers=dict(smile=0.75, jaw=0.15), sway=1.6 * S(6.5 * t))
        key(0, (0.15, 2.1 - s_, 1.1), 40, 0.7, 0.8), rim(1, (0.15, 2.1 - s_, 1.3), 26)
        hero, wide = (0.12, 1.95 - s_, 1.2), 1.4
    elif w == "shoes":
        dusk(0.45)
        pose(0.0, 0.0, 0.0, sway=1.3 * S(5.0 * t), stick=False)
        key(0, (0.21, -0.1, 0.52), 9, 0.8, 0.5, 1.0, 0.4), rim(1, (0.2, -0.1, 0.6), 14)
        q = t - T("shoes1") - 0.35
        if 0 < q < 0.7:
            g["glint"].set((0.262, -0.222, 0.565), cam, 0.040 * S(PI * q / 0.7), 0.8 * q)
        hero, wide = (0.21, -0.14, 0.54), 0.8
    elif w in ("along", "back"):
        n = 0.50 if w == "along" else 0.62
        dusk(n, d=west if w == "along" else (-0.62, 0.20, -0.55))
        s_ = (13.2 if w == "along" else 43.0) + 1.10 * u
        x, y, dr = track(s_, 1.12)
        a = math.atan2(C(dr), -S(dr))
        tired = 0.0 if w == "along" else 1.0
        pose(x, y, a, step=1.10 * u, side=1 if w == "along" else -1, nod=0.05 + 0.22 * tired, head=(0.35 if w == "along" else 0.0) * S(1.4 * u), mine=dict(smile=-0.25 - 0.3 * tired, lids=1 - 0.28 * tired - blink()), yaw=0.0, hers=dict(smile=0.4),
             **(dict(point=tuple(gate_dir(x, y, 0.12)), ph=1) if w == "back" else {}))
        F(0, (cam.x, cam.y + 0.3, 2.2), (x, y, 1.0), 0.9, 105, PALE), F(1, (cam.x * 0.85, y + 1.0, 2.5), t3(17.9 if w == "along" else 47.6, 0.4, 0.4), 0.9, 80, COLD)
        hu.set(True, (((2, -0.35, 0.3),) if w == "along" else ((6, 0.35, 0.35),)), t=t)
        hero, wide = (x, y, 1.1), 2.2
    elif w in ("point", "where"):
        dusk(0.60 if w == "point" else 0.80, d=west)
        if w == "point":
            q = ease(t, T("s1") - 0.10, T("s1") + 0.12)
            k = ease(t, T("s1") + 0.55, T("s1") + 0.95) * (1 - ease(t, T("points1") - 0.15, T("points1") + 0.3))
            r = ease(t, T("every1") - 0.1, T("every1") + 0.25)
            mine = dict(gaze=(0.75 * k, 0.55 * r), smile=-0.12 - 0.25 * r, lids=1.0 + 0.1 * k - 0.30 * r * (1 - ease(t, T("b4_e") + 0.1, T("b4_e") + 0.4)) - blink(0.4))
            hd, nd, jw = 0.75 * k, -0.16 * r, lips("s1")
        else:
            q = ease(t, T("s3") - 0.10, T("s3") + 0.10)
            v = t - T("f1")
            hd = 0.62 * S(3.4 * v) * (1 - ease(t, T("s3") - 0.05, T("s3") + 0.15)) + 0.72 * ease(t, T("s3") + 0.15, T("s3") + 0.45)
            mine, nd, jw = dict(gaze=(0.5 * S(3.4 * v + 0.4) * (1 - q), 0.0), smile=-0.05, lids=1.12 - blink(0.9), jaw=0.55 * S(PI * ease(t, T("f1") - 0.02, T("f1") + 0.42))), -0.04, lips("s3")
        x, y = 2.2, 2.0
        d = gate_dir(x, y, 0.05)
        d = V3((-0.45, 0.35, -0.62)).lerp(d, 0.25 + 0.75 * q)
        pose(x, y, -G2, side=1, head=hd, nod=nd, mine=mine, yaw=0.62 * q, nod_=0.02, point=tuple(d), hers=dict(smile=0.30 if w == "point" else 0.55, jaw=jw, lids=1.05 - blink(1.3)))
        key(0, (2.2, 1.95, 1.3), 46, 0.6, 0.7), F(1, (3.7, 3.4, 1.9), (2.2, 1.9, 1.35), 0.5, 40, HONEY), hu.set(True, t=t)
        hero, wide = (2.02, 1.90, 1.35), 1.2

    # ================================================================ one piece of grass
    elif w in ("sod", "step"):
        dusk(0.30, 0.55, e=1.1)
        pt = g["patch"]
        if w == "sod":
            q = ease(t, T("piece1") + 0.55, T("piece1") + 1.35)
            pt.set(True, (0.34, -0.56), q, 0.0, t)              # they all turn towards us
        else:
            on = T("stepped1") + 0.42
            press = ease(t, on - 0.06, on + 0.05)
            grow = 0.25 + 0.75 * ease(t, on + 0.45, on + 1.45)
            pt.set(True, (0.34, -0.56), 1 - press, ease(t, on + 0.55, on + 1.75), t, press, grow)
            q = 1 - ease(t, on - 0.50, on)
            me.g.hands[0].sign("rest"), me.g.hands[1].sign("rest")
            me.stand(SX + 0.080, 0.055, 0.0, z=0.004, face=fc())
            me.g.legs[0].location.z += 0.16 * q                 # one foot stands, the other comes down
            me.g.legs[0].rotation_euler.x = 0.30 * q
            me.g.legs[1].rotation_euler.x = 0.20
        F(0, (SX - 0.7, -1.3, 0.62), (SX, 0, 0.05), 0.4, 15, PALE), F(1, (SX + 0.9, 0.9, 0.8), (SX, 0, 0.1), 0.4, 11, HONEY)
        hero, wide = (SX, -0.02, 0.07), 0.8
    elif w == "keep":
        dusk(0.55)
        q = ease(t, T("keeps1") - 0.05, T("keeps1") + 0.75)
        jit = 0.010 * S(70 * t) * S(PI * q)
        fl.set(True, 0.0, max(0.0, min(1.0, q + jit)))
        F(0, (0.4, -7.6, 2.6), (1.2, -10.5, 0.6), 1.0, 130, PALE), hu.set(True, t=t)
        hero, wide = (1.2, -10.4, 0.6), 1.8
    elif w == "feet":
        dusk(0.55)
        q = [0.10 * max(0.0, S(7.5 * (t - T("unless1")) + PI * i)) for i in (0, 1)]
        for i in (0, 1):
            me.shoe[i].e.matrix_basis = me.shoe[i].e.matrix_basis @ tr((0, 0.078, 0)) @ rot(-1.8 * q[i], 4, "X") @ tr((0, -0.078, 0))
        pose(0.0, 0.0, 0.0, sway=0.6 * S(3.0 * t))
        key(0, (0.0, -0.1, 0.2), 15, 0.8, 0.8, 1.3, 0.5), rim(1, (0, 0, 0.3), 12)
        hero, wide = (0.0, -0.12, 0.12), 1.0
    elif w in ("ask1", "ask1b"):
        dusk(0.60)
        v = t - T("c1")
        pose(0.2, -1.0, 0.0, head=0.40 + 0.2 * v, nod=0.10, mine=dict(gaze=(0.3, -0.2), smile=-0.25), yaw=0.10, point=(0.42, -0.90, 0.06), hers=dict(smile=0.35))
        key(0, (0.25, -1.0, 1.25), 36, 0.75, 0.75), rim(1, (0.2, -1.0, 1.35), 26), hu.set(True, t=t)
        hero, wide = (0.22, -1.14, 1.28), 1.5

    # ================================================================ over the wall
    elif w in ("climb", "other"):
        dusk(0.68, d=(0.35, 0.50, -0.70) if w == "other" else (0.40, -0.45, -0.70))
        x = 1.62
        if w == "climb":
            q = 0.5 * ease(t, t0 + 0.10, t0 + 0.75) + 0.5 * ease(t, t0 + 1.05, t0 + 1.75)
        else:
            q = 0.25 + 0.30 * ease(t, T("some1") - 0.2, T("some1") + 0.5) + 0.25 * ease(t, T("some1") + 1.5, T("some1") + 2.2)
        z = 0.02 + 0.66 * q
        hs = tuple(B.grip(V3((x - s * 0.25, 10.40, 1.245 + 0.04 * S(9 * q + s))), V3((0, 1, -0.18)), V3((0, -0.18, -1))) for s in (-1, 1))
        for h in me.g.hands:
            h.sign("hang")
        back = ease(t, T("some1") + 0.95, T("some1") + 1.35) if w == "other" else 0.0
        pose(x, 10.02, PI, z=z, lean=0.14, hands=hs, side=1 if w == "climb" else -1, nod=-0.12, head=0.25 * S(1.8 * u) * (w == "climb"), mine=dict(smile=-0.1, lids=1.1 - blink()), yaw=0.0 - 1.30 * back, nod_=0.05,
             **(dict(point=tuple(V3((0.25, 0.75, 0.30)).lerp(V3((0.80, -0.60, 0.16)), back)), ph=0) if back > 0.02 else {}), hers=dict(smile=0.6, lids=1.05 - blink(1.3)))
        if w == "climb":
            key(0, (1.6, 10.1, 1.6), 62, 0.6, 0.8, 2.2), F(1, (0.4, 7.4, 2.6), (1.6, 10.1, 1.6), 0.6, 60, COLD)
        else:
            F(0, (0.6, 7.2, 2.9), (1.62, 10.1, 1.3), 0.7, 120, PALE)
            g["ours"].matrix_world = tr((0.52, 3.35, M.gz1(0.52, 3.35))) @ rot(PI + 0.05 * S(1.2 * u), 4, "Z")
            F(1, (0.9, 0.9, 2.6), (0.5, 3.3, 1.2), 0.7, 40, PALE), hu.set(True, t=t)
        hero, wide = (x, 10.0, 1.5), (1.3 if w == "climb" else 1.6)
    elif w == "field1":
        dusk(0.68, 0.72)
        pose(0.35, -8.35, PI, side=1, head=0.45 * S(2.2 * u + 0.4), nod=-0.02, yaw=0.7, mine=dict(smile=-0.3))
        F(0, (1.6, -11.4, 3.2), (0.3, -8.2, 1.0), 1.0, 110, PALE), rim(1, (0.35, -8.35, 1.3), 30), hu.set(True, t=t)
        hero, wide = (0.35, -8.3, 1.2), 4.0
    elif w == "got1":
        dusk(0.60, 1.05, e=1.8)
        z = 0.20 * abs(S(3.0 * u))
        g["quilt"].move(lambda i, j: tr((1.62, 10.02, z)) @ rot(PI, 4, "Z"))
        F(0, (QX, -6, 16), (QX, 7, 0), 4.0, 1500, PALE)
        hero, wide = (QX, 8.0, 0.0), 6.0

    # ================================================================ the left one on the right
    elif w in ("socks", "swap", "stuck"):
        dusk(0.62, d=west)
        x, y = SWAP
        a, z = -G2, M.gz1(x, y)
        X0 = tr((x, y, z)) @ rot(a, 4, "Z") @ Matrix.Scale(me.k, 4)
        si.g.head.scale = (1.0,) * 3
        for h in si.g.hands:
            h.sign("rest")
        kick = S(4.2 * t)
        si.sit(6.50, -0.78, a, z=0.835, lean=0.05, head=-0.45, nod=0.16, face=dict(lids=1 - blink(1.3), smile=0.55, jaw=0.0, gaze=(-0.2, -0.3)))
        si.g.head.scale = (1.13,) * 3
        for lg in si.g.legs:                                    # they do not reach the ground
            lg.location.z += 0.835 / si.k
        for h in me.g.hands:
            h.sign("rest")
        up_, wear = [0.0, 0.0], ["g", "g"]
        L1, R1 = T("left1") + 0.18, T("left1") + 1.55
        if w == "socks":
            wear = ["g", "g"]
        elif w == "stuck":
            wear = ["f", "f"]
        place = {}
        for i, a0 in ((1, L1), (0, R1)):                        # shoe 1 is the left one: it goes on the right foot (0). Then the other way round
            to = 1 - i
            gl = ease(t, a0 + 0.10, a0 + 0.62) if w == "swap" else 0.0 if w == "socks" else 1.0
            up_[to] = max(0.0, ease(t, a0, a0 + 0.18) - ease(t, a0 + 0.62, a0 + 0.76)) if w == "swap" else 0.0
            p0, p1 = V3(((-1, 1)[i] * 0.115, -0.47, 0.0)), V3(((-1, 1)[to] * 0.090, 0.0, 0.0))
            p = p0.lerp(p1, gl) + V3((0, 0, 0.05 * S(PI * gl)))
            place[i] = X0 @ tr(p) @ rot(0.30 * (1, -1)[i] * S(PI * gl), 4, "Z")
            wear[to] = i if (w == "stuck" or (w == "swap" and t >= a0 + 0.70)) else None
            if w == "swap" and a0 - 0.12 < t < a0 + 1.0:        # my hand brings it
                j = 1 if i == 0 else 0
                arm = g[("ar", "al")[1 - j]] if False else g["al" if i == 1 else "ar"]
                away = ease(t, a0 + 0.66, a0 + 0.98) + 1 - ease(t, a0 - 0.12, a0 + 0.08)
                P = place[i] @ V3((0, -0.020, 0.135))
                s_ = -1 if i == 1 else 1
                at = P + V3((-0.098, 0, 0.112)) + V3((-0.10, s_ * 0.12, 0.46)) * away
                arm.h.set((0.55, 0.60, 0.65, 0.70), 0.35)       # the arm stays in front of both legs, all the way over
                arm.place(B.grip(at, V3((0.62, 0, -0.78)), V3((0.78, 0, 0.62))), V3((x - 0.215, y + s_ * 0.15, 0.86)), (-0.75, s_ * 0.65, 0.1), 0.335)
        me.wear(tuple(wear) if w != "socks" else "none")
        busy = w == "swap"
        hs = tuple(hand(X0, (s * 0.17, -0.24, 1.10), (-s * 0.5, -0.5, 0.7), (-s * 0.6, 0.75, 0.2)) for s in (-1, 1)) if busy else (None, None)
        me.stand(x, y, a, z=z, lean=0.10 if w == "socks" else 0.0, nod=0.35 if w != "stuck" else 0.0, face=fc(smile=-0.05, gaze=(0, -0.3)), hands=hs)
        for i in (0, 1):
            if up_[i]:
                me.g.legs[i].location.z += 0.17 * up_[i]
                me.g.legs[i].rotation_euler.x += 0.10 * up_[i]
            if me.worn[i] is None and i in (0, 1):
                pass
        for i in (0, 1):
            if i not in me.worn:
                me.shoe[i].set(place[i])
        if w == "stuck":
            q = ease(t, t0 + 0.12, t0 + 0.50) * (1 - ease(t, T("think1") + 0.35, T("think1") + 0.75))
            me.g.legs[1].rotation_euler.x = -0.52 * q
            k = ease(t, T("stuck1") + 0.55, T("stuck1") + 1.35)
            stuck((0.75, -0.55), k)
            v = t - T("stuck1") - 0.35
            if 0 < v < 0.6:
                g["glint"].set(M.on_shoe(me.shoe[0]) @ V3((0, 0, 0.085)), cam, 0.030 * S(PI * v / 0.6), 0.9 * v)
        else:
            stuck()
        F(0, (3.2, -2.6, 1.9), (5.7, -1.4, 0.5), 0.8, 74 if w == "socks" else 58, PALE), F(1, (5.3, 0.9, 1.5), (5.8, -1.2, 0.6), 0.5, 26, HONEY)
        if w == "stuck":
            F(0, (4.3, -2.5, 0.75), (5.30, -1.58, 0.16), 0.4, 12, PALE)
        hero, wide = ((5.75, -1.3, 0.9), 1.6) if w == "socks" else ((5.45, -1.5, 0.10), 1.0) if w == "swap" else ((5.24, -1.60, 0.16), 0.8)

    # ================================================================ and there was the gate
    elif w in ("gate", "run"):
        dusk(0.62, 0.66)
        v = 1.25 * u if w == "gate" else 0.0
        if w == "gate":
            q = ease(t, T("gate2") + 0.05, T("gate2") + 0.75)
            y = -7.0 - 0.75 * ease(t, t0 + 0.2, t0 + 2.3)
            fl.set(True, -1.25 * q)
            pose(0.78, y, 0.02, step=-7.0 - y, side=1, nod=-0.05, yaw=0.0, point=tuple(gate_dir(0.9, y, 0.02)), ph=0, hers=dict(smile=0.7))
            F(0, (0.0, -5.2, 2.6), (0.9, y, 1.1), 0.8, 60, PALE), F(1, (0.3, -8.0, 2.8), (1.2, -10.5, 0.7), 0.9, 120, PALE)
            hero, wide = (1.1, -9.6, 0.9), 2.4
        else:
            fl.set(True, -1.25)
            y = -8.6 - 2.35 * u
            pose(1.30, y, 0.05, step=2.35 * u, lean=0.16, side=1, nod=-0.14, mine=dict(smile=0.85, jaw=0.6, lids=1.05 - blink()), hers=dict(smile=1.0, jaw=0.75), sway=1.8 * S(9 * t), yaw=0.12 * S(5 * t))
            F(0, (3.0, -14.4, 2.1), (1.3, y, 1.1), 0.9, 95, PALE), F(1, (0.6, y + 2.2, 2.0), (1.3, y, 1.2), 0.5, 40, HONEY)
            hero, wide = (1.3, y - 0.15, 1.15), 1.8
        hu.set(True, t=t)
    elif w in ("into", "there2"):
        dusk(0.75, 0.68, d=(0.30, -0.50, -0.70))
        c = ease(t, T("one2") + 0.35, T("one2") + 1.15) if w == "into" else 1.0
        fl.set(True, -1.25 * (1 - ease(t, T("one2") - 0.75, T("one2") - 0.1)) if c < 1 else None, c)
        x, y = 1.18, -8.3
        if w == "into":
            q = ease(t, t0 + 0.0, t0 + 0.55)
            r = ease(t, T("one2") + 0.55, T("one2") + 0.85)
            y0 = y - 0.75 * (1 - q)
            pose(x, y0, PI, step=0.75 * q, side=1, head=-0.95 * r + 0.25 * S(2.0 * u) * (1 - r), nod=0.0, mine=dict(smile=0.55 - 0.95 * ease(t, t0 + 0.7, t0 + 1.2), lids=1.1 - blink(), jaw=0.25 * r), yaw=0.0, hers=dict(smile=0.5))
        else:
            q = ease(t, T("s2") - 0.12, T("s2") + 0.10)
            pose(x, y, PI, side=1, head=-0.30 * ease(t, T("s2") + 0.35, T("s2") + 0.7), nod=0.10, mine=dict(smile=-0.45, lids=0.72 - blink(0.7), gaze=(0, 0.3 * q)), yaw=0.75 * q, point=tuple(V3((-0.55, -0.10, -0.55)).lerp(V3((-0.80, -0.60, 0.10)), q)), ph=1,
                 hers=dict(smile=0.35, jaw=lips("s2"), lids=1.05 - blink(1.3)))
        key(0, (x, y, 1.25), 60, 0.65, 0.8, 2.0), F(1, (x + 1.0, y - 1.9, 2.0), (x, y, 1.3), 0.5, 34, COLD), F(2, (0.6, -6.8, 2.8), (1.2, -10.5, 0.6), 0.9, 70, PALE), hu.set(True, t=t)
        hero, wide = (x, y + 0.1, 1.28), (2.0 if w == "into" else 1.1)
    elif w in ("ask2", "ask2b"):
        dusk(0.80, 0.70)
        pose(0.72, 1.5, 0.0, head=-0.30, nod=-0.04, mine=dict(gaze=(-0.2, 0.0), smile=-0.3), yaw=0.08, point=(0.42, -0.90, 0.06), hers=dict(smile=0.35))
        key(0, (0.75, 1.5, 1.25), 36, 0.75, 0.75), rim(1, (0.72, 1.5, 1.35), 34), hu.set(True, t=t)
        hero, wide = (0.75, 1.36, 1.28), 1.6

    # ================================================================ to the light
    elif w in ("run2", "never"):
        dusk(0.85, 0.72)
        y = (-6.7 if w == "run2" else -5.0) + 2.5 * u
        x = 0.05 if w == "run2" else -0.20
        tired = 0.0 if w == "run2" else ease(u, 0.6, 2.0)
        pose(x, y, PI, step=2.5 * u, lean=0.17, side=-1, nod=-0.05 + 0.2 * tired, yaw=-1.15 * (w == "never"), sway=1.5 * S(8 * t), hers=dict(smile=0.1), **(dict(point=(0.74, -0.67, 0.06), ph=0) if w == "never" else {}))
        F(0, (cam.x + 0.8, cam.y + 0.4, 2.7), (x, y, 1.1), 0.8, 64, PALE), rim(1, (x, y, 1.3), 40)
        hu.set(True, t=t)
        hero, wide = (x, y, 1.3), 3.0
    elif w == "path":
        dusk(0.82, 0.74, e=1.2)
        s_ = 0.72 * u
        y = 4.3 - s_
        wx = lambda q: 0.34 * S(0.75 * q + 0.4)    # noqa: E731
        a = math.atan2(-(wx(y + 0.05) - wx(y - 0.05)) / 0.1, 1.0)
        pose(PX + wx(y), y, a, z=-0.622, step=s_, side=1, nod=0.30, mine=dict(smile=-0.35, gaze=(0, -0.35), lids=1.05 - blink()), yaw=0.35, nod_=0.10, hers=dict(smile=0.05, gaze=(0.2, -0.2)), stick=False)
        F(0, (PX - 1.9, 1.2, 1.9), (PX, y, 0.4), 0.8, 78, PALE), F(1, (PX + 1.2, 6.4, 1.6), (PX, y, 0.6), 0.5, 40, HONEY), F(2, (PX + 0.3, 0.2, 1.4), (PX + 0.2, 2.2, -0.6), 0.6, 40, COLD)
        hero, wide = (PX + 0.1, y - 0.2, 0.5), 2.2
    elif w == "mine":
        dusk(0.82, 0.74, e=1.2)
        q = ease(t, T("mine1") - 0.25, T("mine1") + 0.10)
        cx = 0.34 * S(0.75 * -0.018 + 0.4) + 0.085
        z = -0.634 + 0.15 * (1 - q)
        pose(PX + cx - 0.0774, -0.018 + 0.05 * (1 - q), 0.0, z=z, lean=0.0, sway=0.2)
        F(0, (PX - 0.1, -1.7, 0.7), (PX + 0.2, 0, -0.6), 0.4, 24, PALE), F(1, (PX + 0.1, 1.9, 0.9), (PX + 0.1, -0.3, -0.6), 0.2, 60, HONEY)
        v = t - T("mine1") - 0.08
        for i in range(6):
            b = i * PI / 3 + 0.3
            r = 0.09 + 0.10 * min(1, max(0, v) * 1.6)
            g["puff"].set(i, (PX + cx + r * C(b), -0.07 + 1.3 * r * S(b), -0.60 + 0.03 * max(0, v)), cam, 0.045 + 0.05 * max(0, v), 0.10 * max(0.0, 1 - v / 0.8) if v > 0 else 0.0, (0.40, 0.28, 0.20), i)
        hero, wide = (PX + cx, -0.18, -0.58), 1.5
    elif w == "got2":
        dusk(0.88, 0.80, d=west)
        v = t - T("got2")
        lk = ease(v, 0.10, 0.45)
        mv = 0.52 * (0.5 * ease(v, 0.55, 0.95) + 0.5 * ease(v, 1.05, 1.40))
        pt_ = ease(v, 1.35, 1.55) * (0.55 + 0.45 * C(2 * PI * 2.6 * max(0.0, v - 1.55))) if v > 1.3 else None
        hu.set(True, ((3, 0.62 * lk, 1 - 0.85 * lk), (2, -0.20 * lk, 1 - 0.35 * lk)), mv, t, 3, None, pt_)
        F(0, (2.7, 0.4, 2.5), (6.0, 3.1, 0.4), 0.8, 210, COLD), F(1, (4.2, 5.0, 1.5), (6.1, 3.2, 0.4), 0.5, 60, HONEY)
        hero, wide = (6.0, 3.0, 0.45), 1.3

    # ================================================================ she had never touched the ground
    elif w in ("shoes2", "soles"):
        dusk(0.82, 0.70)
        if w == "shoes2":
            q = ease(t, T("looked1") - 0.35, T("looked1") + 0.25)
            pose(0.0, 0.0, 0.0, side=1, head=0.55 * q, nod=0.42 * q, lean=0.06, mine=dict(gaze=(0.4 * q, -0.5 * q), smile=-0.05, lids=1 - blink(1.0)), yaw=0.15, nod_=0.10, hers=dict(smile=0.6), sway=0.8 * S(3.4 * t))
            v = t - T("still1") - 0.02
            if 0 < v < 0.8:
                g["glint"].set((0.262, -0.222, 0.565), cam, 0.042 * S(PI * v / 0.8), 0.8 * v)
            key(0, (0.15, -0.05, 0.75), 24, 0.75, 0.6, 1.5, 0.5), rim(1, (0.1, 0, 0.8), 24)
            hero, wide = (0.20, -0.14, 0.60 + 0.35 * (1 - ease(t, T("looked1"), T("looked1") + 0.55))), 1.1
        else:
            k = 0.60 + 0.14 * S(5.2 * t)
            pose(0.0, 0.0, 0.0, side=1, lean=0.04, kick=(k + 0.72, 1.20 - k + 0.72), sway=0.0)
            key(0, (0.0, -0.2, 0.45), 19, 0.7, 0.25, 1.3, 0.45), rim(1, (0, 0, 0.5), 18)
            hero, wide = (0.10, -0.32, 0.55), 1.3

    # ================================================================ and she steered
    elif w == "eyes":
        dusk(0.88, 0.72)
        q = ease(t, T("closed1") - 0.15, T("closed1") + 0.15)
        r = ease(t, T("steer1") - 0.15, T("steer1") + 0.25)
        pose(0.92, 1.5, 0.0, side=1, head=0.55 * r, nod=0.02, mine=dict(lids=(1 - blink(0.2)) * (1 - q), smile=0.05 + 0.10 * q), yaw=0.30 * r, nod_=0.12, hold="ears" if t > T("closed1") + 0.35 else "neck", hers=dict(smile=0.35, lids=1.1 - blink(1.3)))
        key(0, (0.95, 1.5, 1.35), 30, 0.7, 0.5, 1.6), rim(1, (0.92, 1.5, 1.4), 34)
        hero, wide = (0.92, 1.38, 1.30), 0.9
    elif w in ("st1", "st2"):
        dusk(0.92, 0.80, e=1.3 if w == "st1" else 2.0)
        v = u + (1.55 if w == "st2" else 0.0)
        x, y, a = steer(v)
        pull = ease(t, T("l1") - 0.05, T("l1") + 0.2) if w == "st1" else ease(t, T("l2") - 0.05, T("l2") + 0.2)
        pose(x, y, a, side=1, step=0.95 * v, head=0.55 * pull, nod=0.0, tilt=0.06 * pull, mine=dict(lids=0.0, smile=0.0), yaw=0.45 * pull, nod_=0.06, hold="ears", hers=dict(smile=0.1, jaw=lips("s4"), lids=1.12 - blink(1.3)))
        if w == "st1":
            key(0, (x, y, 1.3), 36, 0.7, 0.6, 1.8), rim(1, (x, y, 1.4), 34)
        else:
            F(0, (x - 1.0, y - 2.4, 4.2), (x, y, 1.0), 1.2, 190, PALE)
        hu.set(True, t=t)
        hero, wide = (x, y - 0.1, 1.3), (1.2 if w == "st1" else 4.0)
    elif w == "st3":
        dusk(0.92, 0.80, d=(0.40, -0.30, -0.70), e=1.3)
        stop = T("no1") + 0.18
        x = 1.18 + 1.05 * max(0.0, stop - t) - 0.0
        q = ease(t, T("l3") + 0.02, T("l3") + 0.42)
        up = ease(t, T("no1") + 0.20, T("no1") + 0.72)
        op = ease(t, T("l3") + 0.42, T("l3") + 1.05)
        fl.set(True, -1.30 * op if up > 0 else None, 1 - up)
        a = -G2 + G2 * q
        go = 0.55 * ease(t, T("l3") + 0.60, t1 + 0.4)
        pose(x, -9.25 - go, a, side=1, step=1.05 * max(0.0, stop - t) + go, head=0.55 * ease(t, T("l3") - 0.05, T("l3") + 0.12) * (1 - ease(t, T("l3") + 0.3, T("l3") + 0.6)) - 0.12 * ease(t, stop - 0.1, stop), lean=0.08 - 0.10 * S(PI * ease(t, stop - 0.05, stop + 0.4)), mine=dict(lids=0.0, smile=0.0), hold="ears",
             yaw=0.75 * ease(t, stop, stop + 0.2) * (1 - q), nod_=0.05, **(dict(point=tuple(gate_dir(x, -9.25, 0.0)), ph=1) if t > stop + 0.1 else {}), hers=dict(smile=0.4 * up, jaw=lips("s4"), lids=1.12 - blink(1.3)))
        F(0, (3.4, -6.9, 2.4), (1.4, -9.6, 1.0), 0.9, 120, PALE), F(1, (0.6, -7.9, 2.7), (1.2, -10.5, 0.6), 0.8, 70, PALE), hu.set(True, t=t)
        hero, wide = (1.3, -9.7, 1.1), 2.4

    # ================================================================ warm
    elif w == "warm":
        k = ease(t, T("warm1") - 0.25, T("warm1") + 0.45)
        indoors(0.02 + 0.98 * k, 0.70, 1.30, fire=k)
        op = ease(t, T("warm1") + 0.80, T("warm1") + 1.0)
        pose(KX + 0.52, -1.45, PI, z=0.0, side=1, nod=-0.05 * k, mine=dict(lids=op * (1 - blink()), smile=0.05 + 0.45 * ease(t, T("warm1") + 0.2, T("warm1") + 0.7)), hold="ears", hers=dict(smile=0.5 + 0.4 * k, lids=1 - blink(1.3)), yaw=0.0)
        key(0, (KX + 0.52, -1.45, 1.35), 20 * k + 0.5, -0.6, 0.5, 1.35, 0.6, WARM), F(1, (KX + 0.2, -2.6, 1.9), (KX + 0.52, -1.45, 1.35), 0.4, 14 * (1 - 0.6 * k), MOON)
        hero, wide = (KX + 0.50, -1.30, 1.32), 1.0
    elif w == "soup":
        indoors(1.0, 0.66, 1.30)
        q = ease(t, T("soup1") + 0.1, T("soup1") + 0.6)
        pose(KX + 0.40, -1.28, PI, z=0.0, side=1, nod=-0.12 * q, head=-0.30 * q, mine=dict(lids=1.05 - blink(), smile=0.75, jaw=0.15 * q), hers=dict(smile=0.9, jaw=0.2), yaw=-0.45 * q, sway=S(5 * t))
        X = tr((KX + 1.02, -0.50 + 0.0, 0.0)) @ rot(-0.72 + 0.03 * S(1.5 * t), 4, "Z")
        rh = hand(X, (0.215, -0.300, 1.170), (-0.30, -0.62, 0.72), (-0.75, 0.05, -0.30))
        mo.pose(X, dict(lids=1 - blink(0.8), smile=0.7, jaw=0.0, gaze=(0, 0)), hands=(None, rh), hint=(0.55, 0.45, -0.70))
        mo.g.hands[1].set((1.05, 1.08, 1.12, 1.15), 0.85)
        g["ladle"].matrix_world = tr(rh @ V3((0, -0.030, 0.075))) @ rot(-0.72, 4, "Z") @ rot(0.35, 4, "X") @ tr((0, 0, -0.10)) @ rot(PI, 4, "X") @ tr((0, 0, -0.20))
        key(0, (KX + 0.5, -1.1, 1.2), 30, 0.35, 0.6, 1.9, 0.8, WARM), F(1, (KX + 1.5, -1.7, 1.9), (KX + 0.5, -1.2, 1.0), 0.6, 12, WARM)
        g["steam"].set((KX + 1.53, 0.39, 1.09), t, cam)
        hero, wide = (KX + 0.5, -1.2, 1.2), 3.0
    elif w == "bed":
        indoors(1.0, 0.66, 1.30)
        y = -1.30 - 1.05 * u
        k = S(2 * PI * u / 0.9)
        X = tr((KX + 0.55, y, 0.012 * abs(k))) @ rot(0.0, 4, "Z")
        hs = (hand(X, (-0.12, -0.36, 0.98), (0.95, -0.1, 0.05), (0, 0.1, 1)), hand(X, (0.14, -0.34, 1.06), (-0.95, -0.1, 0.05), (0, 0.1, 1)))
        mo.pose(X, dict(lids=1, smile=0.4, jaw=0, gaze=(0, 0)), hands=hs, hint=(0.75, 0.55, -0.6), feet=((-0.085, 0.13 * k, 0.05 * max(0, C(2 * PI * u / 0.9)), 0), (0.085, -0.13 * k, 0.05 * max(0, -C(2 * PI * u / 0.9)), 0)))
        for h in si.g.hands:
            h.sign("hang")
        P = V3((KX + 0.55 - 0.215, y - 0.270, 0.68))
        nk = tuple(B.grip(V3((KX + 0.55 + dx, y + 0.070, 1.40)), V3((sx * 0.80, 0.35, -0.45)), V3((0.0, -1, 0.1))) for dx, sx in ((-0.02, -1), (-0.20, 1)))
        si.stand(P.x, P.y, PI, z=P.z, lean=0.10, nod=0.22, head=0.10, tilt=0.30, hands=nk, hint=(0.75, 0.2, -0.5), face=dict(lids=0.55 * (1 - ease(t, t0 + 0.5, t0 + 1.0)), smile=0.45, jaw=0, gaze=(0, 0)))
        si.g.head.scale = (1.13,) * 3
        me.wear("swapped")
        for h, q in zip(me.g.hands, ("open", "rest")):
            h.sign(q)
        Y = tr((KX - 0.30, -1.00, 0)) @ rot(0.72, 4, "Z") @ Matrix.Scale(me.k, 4)
        me.stand(KX - 0.30, -1.00, 0.72, z=0.0, nod=-0.08, head=0.15, face=fc(smile=0.5), hands=(hand(Y, (-0.250 + 0.03 * S(9 * t), -0.250, 1.33), (-0.05 + 0.25 * S(9 * t), -0.10, 1.0), (0, -1, -0.1)), None))
        stuck()
        key(0, (KX + 0.2, -1.2, 1.2), 30, 0.35, 0.6, 1.9, 0.8, WARM), F(1, (KX + 0.55, -2.55, 2.2), (KX + 0.6, y - 0.2, 1.3), 0.4, 9, WARM)
        g["steam"].set((KX + 1.53, 0.39, 1.09), t, cam)
        hero, wide = (KX + 0.4, -1.4, 1.2), 3.0
    elif w in ("took", "grass"):
        indoors(1.0, 0.66, None)
        me.wear("none")
        X = [tr((KX - 0.80, -1.42, 0.004)) @ rot(PI - 0.14, 4, "Z") @ Matrix.Scale(me.k, 4), tr((KX - 0.965, -1.44, 0.004)) @ rot(PI + 0.12, 4, "Z") @ Matrix.Scale(me.k, 4)]
        if w == "took":
            Y = tr((KX - 0.92, -1.93, me.off)) @ rot(PI, 4, "Z") @ Matrix.Scale(me.k, 4)
            q = 0.012 * S(2.2 * t)                              # it lies on my knees, I hold it by its sides
            me.shoe[1].set(Y @ tr((0.0, -0.285, 0.800 + q)) @ rot(-0.10 + 2 * q, 4, "X")), me.shoe[0].set(X[0])
            for h in me.g.hands:
                h.sign("hang")
            hs = tuple(hand(Y, (s * 0.118, -0.205, 0.905 + q), (-s * 0.34, -0.90, -0.28), (-s * 0.86, 0.32, -0.38)) for s in (-1, 1))
            me.sit(KX - 0.92, -1.93, PI, z=0.0, lean=0.10, nod=0.40, head=0.05, hands=hs, hint=(0.92, 0.25, -0.35), face=fc(smile=0.15, gaze=(0, -0.4)))
            key(0, (KX - 0.9, -1.8, 0.8), 24, 0.6, 0.7, 1.7, 0.7, WARM)
            hero, wide = (KX - 0.9, -1.7, 0.8), 1.3
        else:
            me.shoe[0].set(X[0]), me.shoe[1].set(X[1])
            F(0, (KX - 0.95, -0.62, 0.85), (KX - 0.82, -1.42, 0.05), 0.4, 11.0, WARM), F(1, (KX + 0.2, -1.5, 0.6), (KX - 0.82, -1.42, 0.05), 0.3, 6.0, PALE)
            hero, wide = (KX - 0.84, -1.34, 0.05), 0.9
        k = ease(t, T("grass2") + 0.10, T("grass2") + 0.75) if w == "grass" else 0.0
        stuck((0.75, 0.55), k)
        gr = ease(t, T("grass2") + 0.65, t1 + 0.2)
        if w == "grass" and gr > 0:
            g["spr"].set(tr((KX, 0, -0.004)), (0, 0), 0.0, 0.0, t, gr)
    elif w in ("room", "asleep"):
        indoors(1.0, 0.66, None, lid=w == "room")
        me.wear("none")
        me.shoe[0].set(tr((KX - 0.80, -1.42, 0.004)) @ rot(PI - 0.14, 4, "Z") @ Matrix.Scale(me.k, 4)), me.shoe[1].set(tr((KX - 0.965, -1.44, 0.004)) @ rot(PI + 0.12, 4, "Z") @ Matrix.Scale(me.k, 4))
        g["spr"].set(tr((KX, 0, -0.004)), (0, 0), 0.0, 0.0, t, 1.0)
        for h in me.g.hands:
            h.sign("rest")
        if w == "room":
            q = ease(t, T("came2") + 0.05, T("came2") + 0.55)
            a = 0.0 + (PI - 0.35) * q
            hd = 0.55 * S(3.0 * (t - T("door1"))) * (1 - q) * ease(t, T("door1") - 0.3, T("door1"))
            me.stand(KX + 0.36, -1.12, a, z=0.0, head=hd, nod=-0.04, step=0.5 * q if 0 < q < 1 else None, face=fc(smile=-0.35, lids=1.15 - blink(), gaze=(0.0, 0.0)))
            key(0, (KX + 0.3, -1.1, 1.2), 30, 0.35, 0.6, 1.9, 0.8, WARM)
            hero, wide = (KX + 0.36, -1.0, 1.15), 2.6
        else:
            me.stand(KX + 0.36, -1.12, PI - 0.35 + 0.5 * S(1.6 * u), z=0.0, head=0.5 * S(2.1 * u), nod=-0.45 * ease(u, 1.3, 1.9), face=fc(smile=-0.35, lids=1.15 - blink()))
            F(0, (KX, -0.9, 4.6), (KX, 0, 0), 1.6, 130, WARM)
            hero, wide = (KX, 0, 0.6), 6.0
        g["steam"].set((KX + 1.53, 0.39, 1.09), t, cam, 1.0 if w == "room" else 0.5)
        stuck((0.75, 0.55), 1.0)
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * 1.7 / wide
    d.focus_distance = focus(st, f)


def movers(st):
    """Who may not go through whom."""
    import bpy
    for k in st.make:                                           # everything has to be there before the test looks round
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    q = st.got
    import lea as M
    mesh = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(me=mesh(q["me"].objs()) + [o for s in q["me"].shoe for o in s.obs], sis=mesh(q["sis"].objs()) + [o for s in q["sis"].shoe for o in s.obs], legs=mesh(q["sis"].robs), leaf=mesh(M.fam(q["field"].leaf)), al=mesh(M.fam(q["al"].h.root)) + [q["al"].o], ar=mesh(M.fam(q["ar"].h.root)) + [q["ar"].o]), (
        "fill", "le_gr", "le_pg", "le_rg", "le_sod", "le_tuft", "le_spr", "le_steam", "le_puff", "sa_glint", "le_qg", "le_us", "le_ours", "le_root")

CAPS, RIDE = [("stepped1-0.12", "c1-0.20", 1700), ("left1+0.10", "e2-0.25", 1715), ("still2-0.35", "h1-0.25", 1680)], []
CHOICES = [dict(id="c1", title="WHAT DO YOU DO?", a="CLIMB THE WALL", b="SWAP YOUR SHOES", wrong="a", rewind="rw1", again="e1-0.10"),
           dict(id="c2", title="WHAT DO YOU DO?", a="RUN TO THE LIGHT", b="ASK YOUR SISTER", wrong="a", rewind="rw2", again="f1-0.10")]
BLACK = [("got1+1.60", "rw1"), ("got2+2.10", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+2.25", "rw2")]
PAIRS = [("me", "sis"), ("me", "leaf")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.5, fadein=0.01, **k):
    return ("tune105", at, to, vol, dict(loop=False, start=0.02 + 1.8 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.9, fadein=0.05, **k):
    return ("low105", at, to, vol, dict(loop=False, start=0.02 + 3.6 * bar, fade=fade, fadein=fadein, **k))


DUSK = lambda a, b, v=0.24, start=0.0, **k: ("dusk105", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
FEET = lambda n, a, b, v, start=0.0, **k: (n, a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MIX = [
    # this field has one gate
    DUSK("0", "b1-0.25", 0.26), low("0", "b1-0.25", 0.24), one("blade105", "0.10", 0.8, 0.30),
    # our own field
    tune("b1-0.22", "thats1-0.30", 0.26, 0), DUSK("b1-0.25", "b2-0.25", 0.20, 3.0), FEET("walk105", "b1-0.20", "thats1-0.32", 0.34), one("open105", "b1-0.10", 0.7, 0.24, start=0.20), tune("thats1-0.28", "b3-0.25", 0.20, 2, fade=0.6),
    DUSK("b2-0.25", "s1-0.10", 0.22, 6.0), FEET("walk105", "b2-0.22", "shoes1-0.32", 0.40, 0.4), one("kick105", "three1-0.05", 1.0, 0.24), one("new105", "shoes1+0.33", 1.3, 0.46), one("kick105", "shoes1-0.25", 0.5, 0.18, start=0.82),
    FEET("walk105", "b3-0.22", "s1-0.25", 0.42, 0.2), low("b3-0.22", "s1-0.15", 0.22, 1, fade=0.3),
    # there
    DUSK("s1-0.10", "grandma1-0.25", 0.24, 1.0), tune("points1-0.10", "grandma1-0.25", 0.18, 3, fade=0.4),
    # the piece of grass
    low("grandma1-0.25", "stepped1+0.42", 0.24, 2, fade=0.12), DUSK("grandma1-0.25", "c1-0.30", 0.15, 5.0), one("turn105", "piece1+0.40", 1.5, 0.62), one("sod105", "stepped1+0.42", 0.9, 0.80), one("curl105", "stepped1+0.92", 2.0, 0.62), one("close105", "keeps1-0.12", 1.9, 0.72),
    one("toes105", "unless1+0.02", 1.45, 0.46), low("unless1-0.10", "c1-0.28", 0.18, 3, fade=0.3),
    DUSK("c1-0.30", "w1-0.10", 0.16, 2.0), tune("c1-0.28", "w1-0.10", 0.24, 0),
    # over the wall
    one("climb105", "w1+0.00", 2.0, 0.60), DUSK("w1-0.10", "got1-0.10", 0.20, 7.0), low("w1-0.05", "got1+0.05", 0.26, 0, fade=0.1), one("climb105", "some1-0.15", 1.2, 0.26, lp=1600), one("climb105", "some1+1.20", 1.0, 0.26, start=0.9, lp=1600),
    one("many105", "got1-0.12", 1.85, 0.80), low("got1-0.10", "rw1", 0.34, 2, fade=0.1), ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE),
    # the left one on the right
    DUSK("e1-0.10", "into1-0.15", 0.20, 4.0), tune("e1-0.05", "stuck1-0.45", 0.24, 4, fade=0.4), one("shoe105", "left1+0.44", 1.0, 0.62), one("shoe105", "left1+1.81", 1.0, 0.62), low("stuck1-0.42", "e2-0.25", 0.20, 1, fade=0.3), one("blade105", "stuck1+0.52", 0.8, 0.54),
    FEET("walk105", "e2-0.20", "e2+1.55", 0.30), one("open105", "gate2-0.05", 1.7, 0.72), tune("e2-0.20", "into1-0.12", 0.28, 0, fade=0.15), FEET("run105", "ran1-0.32", "into1-0.15", 0.50),
    # with one gate
    DUSK("into1-0.15", "c2-0.25", 0.24, 8.0), one("close105", "one2-0.50", 1.9, 0.74), low("one2+0.10", "s2-0.10", 0.26, 2, fade=0.2),
    DUSK("c2-0.25", "w2-0.10", 0.16, 2.0), tune("c2-0.23", "w2-0.10", 0.24, 2),
    # to the light
    FEET("run105", "w2-0.05", "path1-0.50", 0.46), DUSK("w2-0.10", "got2-0.10", 0.18, 3.0), ("far105", "w2+0.10", "w2+3.00", 0.26, dict(ONE, fade=0.3)), ("far105", "never1+0.75", "path1-0.45", 0.32, dict(ONE, fade=0.15, start=0.2)),
    FEET("deep105", "path1-0.42", "mine1-0.45", 0.54), low("path1-0.40", "mine1+0.05", 0.28, 3, fade=0.1), one("step105", "mine1+0.08", 1.2, 0.86),
    one("sit105", "got2-0.02", 2.10, 0.74), one("pat105", "got2+1.52", 0.62, 0.72), low("got2-0.05", "rw2", 0.22, 0, fade=0.1), ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE),
    # there!
    DUSK("f1-0.10", "f3-0.20", 0.22, 6.0), low("f1-0.05", "f2-0.20", 0.18, 1, fade=0.3), tune("looked1-0.30", "f3-0.25", 0.20, 3, fade=0.5), one("new105", "still1-0.02", 1.3, 0.50), one("kick105", "touch1-1.05", 2.4, 0.30),
    # and she steered
    DUSK("f3-0.25", "g1-0.15", 0.24, 1.0), one("ears105", "closed1+0.32", 0.9, 0.56), low("steer1-0.10", "no1-0.05", 0.22, 2, fade=0.3), FEET("walk105", "s4-0.12", "no1+0.18", 0.50), one("ears105", "l1-0.10", 0.5, 0.26), one("ears105", "l2-0.10", 0.5, 0.26),
    one("rise105", "no1+0.14", 1.2, 0.66), one("open105", "l3+0.42", 1.7, 0.62), FEET("walk105", "l3+0.62", "g1-0.15", 0.36),
    # warm
    ("kitchen105", "g1-0.15", "h1+0.05", 0.30, dict(LOOP, start=0.0)), tune("g1-0.12", "took1-0.10", 0.26, 4, fade=0.8), one("soup105", "soup1-0.35", 1.6, 0.34), one("lift105", "g2-0.10", 1.6, 0.36), one("down105", "took1+1.38", 0.7, 0.30, hit=0.02),
    low("still2-0.30", "came2-0.05", 0.20, 1, fade=0.3), one("blade105", "grass2-0.02", 0.8, 0.50), one("grow105", "grass2+0.55", 2.4, 0.46),
    ("kitchen105", "h1+0.05", "came2+0.05", 0.22, dict(LOOP, start=2.0, fade=0.08)), one("none105", "came2+0.05", 3.2, 0.74), low("h2-0.20", "end", 0.22, 3, fade=0.4), DUSK("asleep1+0.10", "end", 0.16, 9.0, fadein=0.8),
]
SOUND = dict(drone=[("0", 0.06), ("b1-0.25", 0.0), ("b3", 0.04), ("stepped1", 0.09), ("c1", 0.05), ("w1", 0.08), ("rw1", 0.0), ("one2", 0.08), ("c2", 0.05), ("never1", 0.09), ("rw2", 0.0), ("f3", 0.05), ("g1", 0.0), ("grass2", 0.07), ("came2", 0.10), ("end", 0.05)],
             booms=[("stepped1+0.42", 0.30), ("keeps1+0.74", 0.24), ("got1-0.05", 0.30), ("one2+0.36", 0.24), ("mine1+0.08", 0.34), ("came2+0.05", 0.30)], heart=[("c1", "w1-0.10"), ("c2", "w2-0.10")], sting=[])
EP = dict(
    slug="onegate", look="clover", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=CHOICES,
    gap=0.66,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="This field has one gate. I came in through it. ... And I can't find it.", pre=0.40, post=0.60, marks={"one1": "one", "gate1": "gate", "came1": "came", "cant1": "can't"}),
        dict(id="b1", text="It's our own field. I walk home through it every day. ... That's our kitchen light, right there.", post=0.45, marks={"own1": "own", "walk1": "walk", "thats1": "That's", "light1": "light"}),
        dict(id="b2", text="I was carrying my sister. ... She's three. And her shoes are new.", post=0.45, marks={"carry1": "carrying", "three1": "three", "shoes1": "shoes"}),
        dict(id="b3", text="We went all the way along the wall. ... And all the way back.", post=0.55, marks={"along1": "along", "back1": "back"}),
        dict(id="s1", voice="sis105", text="There.", post=0.35, marks={"there1": "There"}),
        dict(id="b4", text="My sister points at everything.", post=0.55, marks={"points1": "points", "every1": "everything"}),
        dict(id="b5", text="Grandma says that every field has one piece of grass that doesn't like to be stepped on. ... And if you do, the field keeps you.", post=0.50, marks={"grandma1": "Grandma", "piece1": "piece", "stepped1": "stepped", "keeps1": "keeps"}),
        dict(id="b6", text="Unless you swap your shoes.", post=0.45, marks={"unless1": "Unless", "swap1": "swap"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="So we climbed over the wall. ... And there was a field. And on the other side of it, somebody was climbing over the wall.", pre=0.10, marks={"climb1": "climbed", "field1": "field", "other1": "other", "some1": "somebody"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="So I put the left one on the right, and the right one on the left. ... There was some grass stuck to one of them. I didn't think about it.", post=0.45, marks={"left1": "left", "stuck1": "stuck", "think1": "think"}),
        dict(id="e2", text="And there was the gate! ... We ran right through it.", post=0.55, marks={"gate2": "gate", "ran1": "ran"}),
        dict(id="e3", text="Into a field. ... With one gate.", post=0.60, marks={"into1": "Into", "one2": "one"}),
        dict(id="s2", voice="sis105", text="There.", post=0.45, marks={"there2": "There"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="So I ran to the light. And it never got any closer. ... And then I found a path. It was very deep. ... It was mine.", pre=0.10, marks={"ran2": "ran", "never1": "never", "path1": "path", "deep1": "deep", "mine1": "mine"}),
        dict(id="got2", hold=2.6),
        dict(id="rw2", hold=1.7),
        dict(id="f1", text="Where? I said.", gain=1.5, post=0.30, marks={"where1": "Where"}),
        dict(id="s3", voice="sis105", text="There!", post=0.45, marks={"there3": "There"}),
        dict(id="f2", text="And then I looked at her shoes. ... They were still new. She had never touched the ground.", post=0.60, marks={"looked1": "looked", "still1": "still", "touch1": "touched"}),
        dict(id="f3", text="So I closed my eyes. And she steered.", post=0.40, marks={"closed1": "closed", "steer1": "steered"}),
        dict(id="s4", voice="sis105", text="Left. ... Left. ... No! Left!", gain=1.15, post=0.60, marks={"l1": "Left", "l2": "Left@2", "no1": "No", "l3": "Left@3"}),
        dict(id="g1", text="And then it was warm. And it smelled like soup.", post=0.60, marks={"warm1": "warm", "soup1": "soup"}),
        dict(id="g2", text="Mom put her to bed. And I took off my shoes. ... There was still some grass stuck to one of them.", post=0.75, marks={"bed1": "bed", "took1": "took", "still2": "still", "grass2": "grass"}),
        dict(id="h1", text="Our kitchen has one door. I came in through it.", post=0.80, marks={"kitchen1": "kitchen", "door1": "door", "came2": "came"}),
        dict(id="h2", text="And my sister's asleep.", gain=1.9, post=0.95, marks={"sister2": "sister's", "asleep1": "asleep"}),
        dict(id="tip", hold=0.08),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

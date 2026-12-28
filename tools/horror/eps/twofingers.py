"""Nightmare Minutes EP86, told: Two Fingers (after the basilisk in the cellar of old Warsaw, 1587, and the man who went down to it dressed in mirrors). No gore.
Rule for the pictures: sulphur yellow belongs to eyes that are not ours. Whoever counts the yellow points in the photograph knows it before he does."""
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


SHOTS = (("0", "a2-0.15", "hook"), ("a2-0.15", "looks-1.10", "door"), ("looks-1.10", "b1-0.15", "mouse"), ("b1-0.15", "ball-0.10", "stairs"), ("ball-0.10", "b2-0.15", "claw"), ("b2-0.15", "picture+0.20", "string"),
         ("picture+0.20", "typical-0.35", "photo"), ("typical-0.35", "c1-0.15", "typical"), ("c1-0.15", "forty-0.30", "sew"), ("forty-0.30", "back1-0.55", "arms"), ("back1-0.55", "c2-0.15", "back"), ("c2-0.15", "g1-0.12", "ask"),
         ("g1-0.12", "d1-0.18", "case"), ("d1-0.18", "feathers-0.85", "down"), ("feathers-0.85", "d2-0.15", "smell"), ("d2-0.15", "heard2-0.25", "claws"), ("heard2-0.25", "mirror2+1.05", "eyes"), ("mirror2+1.05", "e1-0.10", "stone"),
         ("e1-0.10", "ugliest-0.45", "open"), ("ugliest-0.45", "e2-0.15", "ugly"), ("e2-0.15", "looked-0.30", "laugh"), ("looked-0.30", "e3-0.15", "look"), ("e3-0.15", "wasnt-0.30", "face"), ("wasnt-0.30", "f1-0.15", "vee"),
         ("f1-0.15", "neck+0.65", "breath"), ("neck+0.65", "g2-0.12", "backm"), ("g2-0.12", "h1-0.15", "stone2"), ("h1-0.15", "finished-0.40", "turn"), ("finished-0.40", "two3+0.62", "shout"), ("two3+0.62", "i1-0.12", "dead"),
         ("i1-0.12", "people-0.30", "street"), ("people-0.30", "everybody-0.15", "pose"), ("everybody-0.15", "i2-0.15", "row"), ("i2-0.15", "warm2-0.62", "egg"), ("warm2-0.62", "so-0.32", "touch"), ("so-0.32", "end", "so"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b) or w == "so":
            return w, T(a), T(b)


X, Z = 1000.0, 2000.0                                           # the bakery and the street (bazyl.py); the cellar is at 0
FIRST = ((X + 0.03, -2.50, 1.14), (X + 0.0, -0.45, 0.98), 45)   # the first picture, and the last one
M_K = 0.80                                                      # how big I am
ME, B1, B2 = (0.05, 1.02, math.pi + 0.50), (-0.50, 1.90, 0.55), (0.30, 0.10, math.pi + 0.22)


def ydown(T, t):
    """How far down the stairs I am."""
    return -3.95 + 0.86 * (t - T("d1") + 0.18)


def zdown(y):
    return max(0.0, min(2.0, (-1.62 - y) / 0.28 * 0.20 + 0.10)) if y < -1.70 else 0.0


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="twofingers"))
    A = dict(
        hook=[("0", *FIRST), ("1", (X + 0.03, -2.12, 1.12), (X + 0.0, -0.45, 1.00), 45)],
        door=[("0", (X + 0.10, -2.30, 1.35), (X + 0.80, 1.60, 1.05), 27), ("1", (X + 0.72, -0.10, 1.25), (X + 0.95, 2.60, 0.62), 27)],
        mouse=[("0", (-1.10, 0.36, 0.60), (-1.45, 1.00, 0.462), 46), ("stone1-0.10", (-1.22, 0.42, 0.53), (-1.45, 0.98, 0.466), 58), ("1", (-1.24, 0.44, 0.52), (-1.45, 0.98, 0.466), 62)],
        stairs=[("0", (0.30, 1.30, 0.34), (0.0, -2.2, 0.95), 25), ("1", (0.36, 1.05, 0.30), (0.05, -1.9, 0.72), 25)],
        claw=[("0", (0.05, 1.05, 0.26), (-0.05, 2.40, 0.16), 34), ("1", (0.00, 1.45, 0.24), (-0.10, 2.60, 0.18), 40)],
        string=[("0", (0.34, 0.40, 0.86), (0.05, -1.08, 1.38), 36), ("1", (0.26, 0.02, 1.00), (0.03, -1.08, 1.19), 45)],
        photo=[("0", (X + 0.02, -0.80, 1.25), (X + 0.005, -0.35, 1.20), 76), ("boy1-0.10", (X + 0.015, -0.76, 1.24), (X + 0.004, -0.35, 1.205), 92), ("peace1+0.25", (X + 0.014, -0.70, 1.23), (X + 0.016, -0.35, 1.214), 150), ("1", (X + 0.014, -0.70, 1.23), (X + 0.016, -0.35, 1.214), 158)],
        typical=[("0", (X + 0.02, -1.95, 1.44), (X + 0.0, -0.30, 1.45), 47), ("1", (X + 0.02, -1.86, 1.44), (X + 0.0, -0.30, 1.46), 49)],
        sew=[("0", (X + 0.18, -1.46, 1.12), (X - 0.11, -0.62, 0.955), 49), ("1", (X + 0.14, -1.38, 1.09), (X - 0.11, -0.62, 0.95), 53)],
        arms=[("0", (X + 0.0, -2.55, 0.95), (X, -0.45, 0.74), 44), ("1", (X + 0.0, -2.30, 0.98), (X, -0.45, 0.78), 46)],
        back=[("0", (X + 0.54, -2.10, 1.02), (X - 0.05, -0.60, 1.00), 42), ("1", (X + 0.45, -1.66, 0.87), (X - 0.05, -0.60, 0.93), 47)],
        ask=[("0", (X + 0.42, -1.42, 0.94), (X - 0.07, -0.42, 1.15), 47), ("1", (X + 0.38, -1.34, 0.94), (X - 0.07, -0.42, 1.15), 49)],
        case=[("0", (X - 0.22, -1.32, 1.34), (X - 0.42, -0.30, 1.47), 60), ("1", (X - 0.24, -1.20, 1.36), (X - 0.42, -0.30, 1.48), 63)],
        down=[("0", (0.35, 1.35, 0.72), (0.0, -2.6, 1.75), 32), ("1", (0.22, 1.10, 0.86), (0.0, -1.7, 0.95), 34)],
        smell=[("0", (-0.40, 1.92, 1.02), (0.05, 1.02, 1.00), 58), ("1", (-0.36, 1.84, 1.02), (0.05, 1.02, 1.01), 60)],
        claws=[("0", (-0.40, -0.18, 0.17), (-0.10, 1.95, 0.30), 28), ("1", (-0.38, -0.10, 0.17), (-0.13, 1.85, 0.34), 29)],
        eyes=[("0", (-0.40, 1.80, 0.92), (0.05, 1.02, 0.74), 40), ("mirror2+0.05", (-0.37, 1.74, 0.90), (0.05, 1.02, 0.75), 42), ("1", (-0.27, 1.57, 0.85), (0.05, 1.02, 0.76), 46)],
        stone=[("0", (-0.72, 0.62, 1.20), (-0.27, 1.62, 1.00), 34), ("1", (-0.62, 0.74, 1.17), (-0.29, 1.62, 1.02), 37)],
        open=[("0", (-0.24, 1.60, 1.00), (0.05, 1.02, 1.03), 47), ("1", (-0.22, 1.56, 1.00), (0.05, 1.02, 1.035), 49)],
        ugly=[("0", (0.05, 1.02, 1.05), (-0.34, 1.64, 1.10), 42), ("chicken+0.10", (0.08, 0.95, 1.04), (-0.34, 1.66, 1.07), 38), ("1", (0.34, 0.60, 0.92), (-0.38, 1.76, 0.80), 28)],
        laugh=[("0", (-0.55, 2.35, 0.86), (0.05, 1.02, 0.78), 42), ("1", (-0.48, 2.20, 0.88), (0.05, 1.02, 0.82), 44)],
        look=[("0", (-0.74, 0.22, 1.36), (-0.36, 1.70, 0.98), 36), ("boy2-0.35", (-0.72, 0.24, 1.36), (-0.32, 1.72, 0.98), 36), ("boy2+0.25", (-0.70, 0.28, 1.42), (0.46, 2.20, 1.00), 40), ("1", (-0.66, 0.36, 1.42), (0.44, 2.25, 1.02), 43)],
        face=[("0", (0.34, 1.62, 1.12), (0.40, 2.50, 1.11), 40), ("1", (0.40, 1.86, 1.13), (0.46, 2.50, 1.125), 48)],
        vee=[("0", (0.297, 2.92, 1.405), (0.05, 1.02, 1.055), 37), ("1", (0.287, 2.85, 1.392), (0.05, 1.02, 1.055), 38.5)],
        breath=[("0", (0.32, 1.98, 1.10), (0.11, 0.95, 1.08), 42), ("1", (0.30, 1.88, 1.10), (0.11, 0.95, 1.09), 44)],
        backm=[("0", (1.05, 0.22, 1.22), (0.12, 0.68, 0.98), 42), ("1", (0.95, 0.28, 1.18), (0.11, 0.70, 0.96), 46)],
        stone2=[("0", (-0.86, 0.36, 1.12), (0.16, 0.50, 1.00), 46), ("1", (-0.78, 0.38, 1.10), (0.16, 0.50, 1.02), 50)],
        turn=[("0", (0.00, 0.80, 0.46), (0.02, 2.75, 0.50), 23), ("1", (0.02, 0.86, 0.86), (0.03, 2.75, 0.74), 23.5)],
        shout=[("0", (0.22, 1.24, 1.08), (0.37, 2.50, 1.10), 40), ("1", (0.24, 1.34, 1.08), (0.37, 2.50, 1.10), 41)],
        dead=[("0", (-1.42, 0.27, 1.12), (0.03, 1.02, 0.90), 21), ("1", (-1.34, 0.31, 1.11), (0.03, 1.02, 0.91), 21.5)],
        street=[("0", (Z - 1.05, -5.60, 1.15), (Z + 0.0, -0.40, 1.62), 30), ("1", (Z + 0.35, -4.10, 1.20), (Z + 0.0, -0.45, 1.12), 31)],
        pose=[("0", (Z - 0.10, -5.40, 1.35), (Z + 0.0, -1.30, 1.10), 40), ("1", (Z + 0.0, -4.90, 1.35), (Z + 0.0, -1.30, 1.12), 40)],
        row=[("0", (Z + 0.08, -4.75, 1.10), (Z + 0.0, -1.40, 0.98), 36), ("peace3-0.10", (Z + 0.05, -4.60, 1.10), (Z + 0.0, -1.40, 0.98), 36.5), ("1", (Z + 0.02, -3.60, 1.06), (Z + 0.0, -1.50, 0.98), 42)],
        egg=[("0", (Z + 0.04, -4.55, 1.30), (Z + 0.0, -0.45, 0.98), 33), ("i2+0.95", (Z + 0.06, -4.20, 1.24), (Z + 0.0, -0.45, 0.94), 34), ("1", (Z + 0.14, -1.85, 0.72), (Z + 0.02, -0.26, 0.31), 40)],
        touch=[("0", (Z - 0.10, -1.12, 0.56), (Z + 0.03, -0.25, 0.245), 47), ("1", (Z - 0.08, -1.04, 0.54), (Z + 0.03, -0.25, 0.25), 49)],
        so=[("0", (X + 0.03, -2.62, 1.14), (X + 0.0, -0.45, 0.97), 45), ("1", *FIRST)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        for i, (k, p, q_, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") else t1 - float(k[2:]) if k.startswith("1-") else t0 + float(k[2:]) if k.startswith("0+") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
    return out


def build(st):
    import bpy
    import birch as BI
    import nstage
    import bazyl as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 400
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
    st.got = {}
    st.make = dict(
        cel=lambda: M.Cellar(m, random.Random(3)), bak=lambda: M.Bakery(m, random.Random(3)), str=lambda: M.Street(m, random.Random(3)), me=lambda: M.me_(m), ole=lambda: M.olek(m), zos=lambda: M.zosia(m),
        b1=lambda: M.Basil(m, "bza", 5, ""), b2=lambda: M.Basil(m, "bzb", 6, "2"), bak_=lambda: M.Baker(m), gla=lambda: M.Glazier(m), mou=lambda: M.Mouse(m), ball=lambda: M.ball(m), egg=lambda: M.Egg(m), ph=lambda: M.Phone(m),
        line=lambda: M.SA.Line(dict(m, sa_rope=m["bz_ballw"]), "bz_line", 60, 0.0026), thr=lambda: M.SA.Line(dict(m, sa_rope=m["bz_thread"]), "bz_thr", 60, 0.0013), shv=lambda: M.Shovel(m), ndl=lambda: M.needle(m), fth=lambda: M.Feather(m), eye=lambda: M.Eyelets(m, "bz_em", 40),
        eyb=lambda: M.Eyelets(m, "bz_eb", 1, 0.046), dots=lambda: M.Dots(), puf=lambda: M.E.Puffs("bz_puf", 6, True), arm=lambda: M.sleeve(m, "bz_arm", 1), tou=lambda: M.tourist(m, "tou", 1.06, (0.470, 0.300, 0.215), "bz_red", "bz_jean", "bz_hair2", "deacon", (), 41),
        lad=lambda: M.lady(m))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.0))
    st.says = BI.words("twofingers", ("g1", "o1"))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 40
    calm()
    return sc


def need_(st, k):
    if k not in st.got:
        st.got[k] = st.make[k]()
    return st.got[k]


def calm():
    import bpy
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"


def fill(st, k, p, q, size, e, col):
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    from mathutils import Matrix
    li.matrix_world = Matrix.Translation(p) @ (q - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


def animate(st, f):
    import birch as BI
    import numpy as np
    import bazyl as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = f["cam"].translation.copy()
    c3 = f["cam"].to_3x3()
    L = lambda x, y, z: f["cam"] @ V3((x, y, z))    # noqa: E731
    Dv = lambda x, y, z: c3 @ V3((x, y, z))    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.9) - 2.1) / 0.10)    # noqa: E731
    off_ = lambda q: q.set(False)    # noqa: E731
    none = lambda q: q.set()    # noqa: E731
    hide = lambda q: q.hide()    # noqa: E731
    gone = lambda q: setattr(q, "matrix_world", M.FAR)    # noqa: E731

    def bird_off(q):
        for o in getattr(q, "only", ()):
            o.hide_render = o.hide_viewport = False
        q.only = ()
        q.hide()
        q.stone.set(None)

    def kid_off(q):
        q.hide()
        q.stone.set(None)

    def mouse_off(q):
        q.set()
        q.stone.set(None)
    away = dict(cel=off_, bak=off_, str=off_, me=hide, ole=kid_off, zos=kid_off, b1=bird_off, b2=bird_off, bak_=hide, gla=hide, mou=mouse_off, ball=gone, egg=none, ph=none, line=none, thr=none, shv=none, ndl=gone, fth=none, eye=none, eyb=none,
                dots=none, puf=hide, arm=lambda q: q.place(), tou=hide, lad=hide)
    for k, q in st.got.items():
        away[k](q)

    def need(k):
        if k not in st.got:
            q = st.make[k]()
            st.got[k] = q
            away[k](q)
            calm()
        return st.got[k]

    for a in st.area:
        a.data.energy, a.visible_glossy = 0, False
    st.sun.data.energy = 0.0
    st.m["bz_eyek"].default_value = st.m["bz_eyek2"].default_value = 0.0
    st.m["bz_ledk"].default_value = 0.0
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731
    P = lambda x, y, z: V3((x, y, z))    # noqa: E731
    GOLD, ICE, WARM, YEL = (1.0, 0.74, 0.44), (0.58, 0.76, 1.0), (1.0, 0.86, 0.68), (1.0, 0.78, 0.10)

    def w_(p, d, n):
        """A hand in the world: wrist, where the fingers point, where the palm looks."""
        d = V3(d).normalized()
        n = V3(n)
        return G(V3(p), d, (n - d * n.dot(d)).normalized())

    def own(M0, k, p, d, n):
        """The same in somebody's own frame."""
        R = M0.to_3x3().normalized()
        return w_(M0 @ (V3(p) * k), R @ V3(d), R @ V3(n))

    def room(ex=0.30, amb=1.0, e=62.0, door=1.25):
        """The bakery in the evening."""
        need("bak").set(True, e, door)
        st.sky((0.02, 0.02, 0.03), (0.01, 0.01, 0.02), 1.0), BI.mist((0.02, 0.02, 0.03))
        st.sc.view_settings.exposure, st.amb.default_value = ex, amb

    def cellar(ex=0.95, amb=2.0, stair=430.0, moon=70.0, up=1.0, win=1.0):
        need("cel").set(True, stair, moon, up, win)
        st.sky((0.010, 0.012, 0.020), (0.004, 0.005, 0.010), 1.0), BI.mist((0.01, 0.012, 0.02))
        st.sc.view_settings.exposure, st.amb.default_value = ex, amb

    def town(ex=0.35, amb=1.7, morning=0.0, snow=1.0, glow=26.0, win=1.0, eye=None, lane=None):
        need("str").set(True, glow, 60.0, win, t, snow, eye, lane)
        a, b = (0.24, 0.32, 0.48), (0.62, 0.60, 0.62)
        st.sky(tuple(x + (y - x) * morning for x, y in zip(a, b)), tuple(0.72 * (x + (y - x) * morning) for x, y in zip(a, b)), 1.0), BI.mist((0.30, 0.36, 0.48))
        st.sc.view_settings.exposure, st.amb.default_value = ex, amb

    def spots(at, turn, e, col=(1.0, 0.84, 0.62)):
        """What forty mirrors do with one lamp."""
        q = need("dots")
        if not hasattr(q, "told"):                              # never across a face
            p = need("me")
            q.told = True
            q.spare([o for o in M.fam(p.h.root) if o.type != "EMPTY"])
        q.o.data.color = col
        q.set(at, turn, e)

    def me(x, y, a, face=None, z=0.0, **kw):
        fc = dict(lids=1.0 - 0.95 * blink(), smile=0.05, gaze=(0, 0), jaw=0.0)
        fc.update(face or {})
        kw.setdefault("hint", (0.62, 0.35, -0.60))
        return need("me").stand(x, y, a, z=z, face=fc, **kw)

    def bird(k, at, s=1.0, z=0.0, **kw):
        q = need(k)
        M0 = tr((at[0], at[1], z)) @ rot(at[2], 4, "Z") @ Matrix.Scale(s, 4)
        kw.setdefault("side", -1 if k == "b1" else 1), kw.setdefault("tuck", 0.6)
        q.set(M0, t, **kw)
        return q

    def rock1(aim=None):
        """The first one, after it has met itself: beak open, eyes wide."""
        q = need("b1")
        q.set(tr((B1[0], B1[1], 0)) @ rot(B1[2], 4, "Z"), T("stone1"), jaw=0.80, lids=1.25, pupil=0.5, slit=0.30, still=1.0, aim=aim or (0.05, 1.02, 0.88), side=-1, tuck=0.6, eyes=0.0, head=(0.0, -0.43, 1.12))
        q.stone.set(99)
        return q

    def kids(stone=True):
        o, z = need("ole"), need("zos")
        M.petrify(o, z)
        if stone:
            o.stone.set(99), z.stone.set(99)
        return o, z

    def baker(x, y, a, face=None, z=0.0, **kw):
        q = need("bak_")
        M0 = tr((x, y, z)) @ rot(a, 4, "Z")
        q.pose(M0, dict(dict(lids=1.0 - 0.95 * blink(1.3), smile=0.05), **(face or {})), **kw)
        return q, M0

    def glazier(x, y, a, face=None, **kw):
        q = need("gla")
        M0 = tr((x, y, 0)) @ rot(a, 4, "Z")
        q.pose(M0, dict(dict(lids=0.90 - 0.85 * blink(2.2), smile=0.10), **(face or {})), **kw)
        return q, M0

    def curl(q, i, c, th=0.3):
        h = need(q).g.hands[i]
        if hasattr(h, "sign") and isinstance(c, str):
            h.sign(c)
        else:
            h.set(c if isinstance(c, tuple) else (c, c + 0.04, c + 0.08, c + 0.12), th)

    hero, wide = P(0, 0, 1.0), 3.0
    if w in ("hook", "so"):
        tau = t if w == "hook" else t - T("end")
        room(0.34, 1.0, 60)
        a_eye = T("eyes1") if w == "hook" else 99.0
        peek = M.sm((tau - T("told") - 0.05) / 0.22) * (1 - M.sm((tau - a_eye - 0.05) / 0.15)) if w == "hook" else 0.0
        lid = 0.0 if w == "hook" else 0.62 * (1 - M.sm((tau + 0.42) / 0.30))
        face = dict(lids=max(0.85 * peek, lid - 0.6 * blink(0.7) * (tau < -0.6)), smile=0.02 - 0.10 * (w == "so") + 0.10 * peek, gaze=(7 * peek, 3 * peek))
        M0 = me(X, -0.45, 0.10 * S(0.9 * tau + 0.3), face, nod=0.02, head=0.10 * peek, z=0.0)
        cover = M.sm((tau - a_eye + 0.18) / 0.26) if w == "hook" else 0.0
        e = P(X, -0.45, 1.075)
        # the baker's floury hand comes down over my eyes
        p0, p1 = P(X + 0.27, -0.46, 0.80), P(X + 0.085, -0.606, 1.158)
        p = p0.lerp(p1, cover) + P(0.04, -0.10, 0.10) * 4 * cover * (1 - cover)
        d = P(0.25, -0.35, -0.9).lerp(P(-1.0, 0.10, 0.06), cover)
        n = P(-0.9, 0.2, -0.2).lerp(P(-0.08, 0.99, 0.0), cover)
        nod = 0.22
        q, _ = baker(X + 0.38, -0.16, -0.42, dict(smile=0.10, gaze=(4, -9)), nod=nod, lean=0.10, turn=-0.10, hands=(w_(p, d, n), None), hint=(0.60, 0.15, -0.75))
        curl("bak_", 0, 0.10 + 0.35 * (1 - cover), 0.12), curl("bak_", 1, 0.35)
        # the glazier straightens the last mirror
        k = 0.5 + 0.5 * S(5.2 * tau)
        gl, _ = glazier(X - 0.40, -0.20, 0.55, dict(gaze=(6, -10)), nod=0.26, lean=0.12, turn=0.10, hands=(None, w_((X - 0.235 + 0.008 * k, -0.565, 0.965), (0.82, -0.05, -0.42 + 0.10 * k), (0.42, 0.80, 0.42))), hint=(0.70, 0.20, -0.70))
        curl("gla", 1, (0.42, 0.50, 0.62, 0.75), 0.45), curl("gla", 0, 0.35)
        F(0, (X - 1.3, -2.6, 2.1), (X, -0.4, 1.0), 1.1, 30, WARM), F(1, (X + 1.5, -2.2, 1.3), (X, -0.4, 1.0), 0.9, 13, ICE), F(2, (X + 0.2, 1.2, 2.5), (X, -0.4, 1.1), 0.7, 16, GOLD)
        spots((X, -0.75, 0.86), (0.2 * tau, 0.15 * S(tau), 0.25 * tau), 26)
        del e, M0
        hero, wide = P(X, -0.55, 1.0), 4.0
    elif w == "door":
        room(0.36, 0.9, 56)
        k = M.sm((t - T("cellar1") - 0.35) / 0.12) * (1 - M.sm((t - T("cellar1") - 1.15) / 0.10))
        b = max(0.0, 1 - abs(t - T("cellar1") - 0.78) / 0.07)
        q = bird("b1", (X + 0.96, 3.40, 0.0), 3.6, -3.05, eyes=3.2 * (k > 0.01), jaw=0.05, lids=max(0.02, k * (1 - b)), aim=tuple(cam + P(0.5, 0, -0.5)), still=1.0)
        q.only = [o for o in q.objs() if not any(x in o.name for x in ("_eyeb", "_pup", "_lidm"))]
        for o in q.only:
            o.hide_render = o.hide_viewport = True              # nothing but the eyes
        F(0, (X + 0.2, -1.2, 2.3), (X + 0.9, 1.6, 1.0), 0.8, 12, GOLD)
        hero, wide = P(X + 0.95, 1.7, 1.0), 6.0
    elif w == "mouse":
        cellar(0.90, 2.2, 340, 70)
        q = need("mou")
        a = T("stone1") - 0.12
        see = M.sm((t - a + 0.75) / 0.18)                       # it looks up
        nib = S(2 * PI * 5.0 * t) * (1 - see)
        Mm = tr((-1.45, 0.97, 0.388)) @ rot(0.42 + 0.30 * see, 4, "Z") @ Matrix.Scale(1.25, 4)
        q.set(Mm, nib)
        q.crust.location.z = 0.066 + 0.0012 * nib
        k = M.sm((t - a) / 0.42)
        q.stone.set(None if t < a else -0.05 + 0.34 * k, tuple(Mm @ P(0, -0.05, 0.115)))
        y = M.sm((t - a + 0.80) / 0.35) * (1 - M.sm((t - a - 0.55) / 0.40))
        F(0, (-1.02, 0.10, 0.95), (-1.45, 0.97, 0.47), 0.30, 5.2, WARM), F(1, (-1.95, 0.35, 0.75), (-1.45, 0.97, 0.47), 0.25, 9.0 * y, YEL), F(2, (-1.0, 1.7, 1.1), (-1.45, 0.97, 0.47), 0.4, 5.0, ICE)
        hero, wide = P(-1.45, 0.93, 0.48), 2.0
    elif w == "stairs":
        cellar(0.85, 2.0, 520, 60, 1.0)
        # the ball: down the steps, one at a time, and past me
        B_ = [(0.0, -4.9, 2.0)] + [(0.02 * (-1) ** i, -4.05 + 0.56 * i, 1.80 - 0.40 * i) for i in range(5)] + [(-0.02, -0.75, 0.0), (-0.10, 0.35, 0.0), (-0.20, 1.6, 0.0)]
        s = (t - T("b1") + 0.10) / 0.27
        i = int(max(0, min(len(B_) - 2, math.floor(s))))
        v = max(0.0, min(1.0, s - i))
        p = V3(B_[i]).lerp(V3(B_[i + 1]), v) + P(0, 0, 0.115 + (0.30 if i < 6 else 0.14) * 4 * v * (1 - v))
        if s < len(B_) - 1:
            need("ball").matrix_world = tr(p) @ rot(-7.5 * (t - T("b1")), 4, "X") @ rot(0.6, 4, "Y")
        for k, (dt, x0, sp) in enumerate(((0.95, 0.20, 2.45), (1.42, -0.20, 2.25))):       # and two children after it
            q = need("ole" if k == 0 else "zos")
            s = (t - T("b1") - dt) * sp
            y = max(-5.10, -4.75 + s)
            en = t - T("b1") - dt + 0.35 / sp                     # they run in from the side of the door, they do not appear in it
            if en > -0.42 and y < 1.9:
                side, away_ = 1 if k == 0 else -1, 1 - ease(en, -0.42, 0.16)
                x = x0 + (0.34 if k == 0 else -0.52) * M.sm((y + 1.5) / 2.2) + side * 1.05 * away_
                a_ = PI + side * 0.5 * PI * away_ ** 0.6
                z = max(0.0, min(2.0, (-1.62 - y) / 0.28 * 0.20 + 0.06)) if y < -1.56 else 0.0
                hop = 0.030 * abs(S(PI * s / 0.30))
                M0 = tr((x, y, z + hop)) @ rot(a_, 4, "Z")
                ph = S(PI * s / 0.30)
                hs = tuple(own(M0, q.k, (sd * 0.225, -0.10 - 0.15 * ph * sd, 0.98 + 0.10 * ph * sd), (-sd * 0.12, -0.70, 0.60 + 0.30 * ph * sd), (-sd * 0.95, 0.05, -0.20)) for sd in (-1, 1))
                q.stand(x, y, a_, z=z + hop, step=s, lean=0.12, hands=hs, hint=(0.18, 0.80, -0.55), face=dict(lids=1.0, smile=0.75, jaw=0.45), nod=0.12 if y < -1.6 else 0.0)
                if k == 0:
                    q.g.hands[0].sign("fist")
        F(0, (0.8, 1.0, 1.6), (0.0, -1.2, 0.8), 0.8, 26, ICE)
        hero, wide = P(0.0, -1.6, 0.7), 9.0
    elif w == "claw":
        cellar(0.95, 2.0, 360, 90)
        a = T("ball") + 0.55
        k = 1 - (1 - min(1.0, max(0.0, (t - t0 + 0.25) / (a - t0 + 0.25)))) ** 1.7
        y = 0.65 + 1.62 * k - 0.05 * M.sm((t - a) / 0.5)
        need("ball").matrix_world = tr((-0.02 - 0.06 * k, y, 0.115)) @ rot(-(y - 0.65) / 0.115, 4, "X") @ rot(0.6, 4, "Y")
        b = T("ball") + 1.05                                    # the foot closes on it
        q = bird("b1", (-0.02, 2.74, 0.0), 1.0, still=1.0 - 0.0 * b, jaw=0.0, eyes=0.0, full=0.42)
        F(0, (0.9, 1.6, 0.9), (-0.05, 2.4, 0.15), 0.5, 7.0, WARM), F(1, (-1.0, 3.6, 1.2), (-0.05, 2.5, 0.2), 0.6, 16, ICE)
        hero, wide = P(-0.06, 2.35, 0.13), 3.0
    elif w == "string":
        cellar(0.85, 2.0, 520, 60, 1.0)
        k = M.sm(u / (t1 - t0 - 0.35))
        sw = 0.10 * S(2.1 * t) * (1 - 0.6 * k)
        hand, tip = P(0.10, -4.45, 2.92), P(0.02, -1.18, 1.74 + 0.008 * S(5 * t))
        need("shv").set(tuple(hand), tuple(tip))
        end = tip - (tip - hand).normalized() * 0.12
        c = P(end.x + 0.12 * sw, end.y + 0.10, 1.62 - 0.46 * k)
        need("line").set([end + P(0, 0, -0.01), end.lerp(c, 0.5) + P(0.01 * sw, 0, 0), c + P(0, 0, 0.080)])
        Mp = tr(c) @ rot(0.9 * S(1.4 * t + 0.4) * (1 - 0.75 * k), 4, "Z") @ rot(0.25 * sw, 4, "Y")
        need("ph").set(Mp, 0.0)
        fl = max(0.0, 1 - abs(t - T("picture") - 0.10) / 0.09)
        pre = 0.5 * (0.5 < u < 0.62) + 0.5 * (t > T("picture") - 0.35)
        st.m["bz_ledk"].default_value = 4.0 * pre + 60.0 * fl
        F(0, tuple(c + P(0, 0.25, 0.05)), (0.1, 2.0, 1.0), 0.05, 320 * fl, (1, 1, 1)), F(1, (0.7, 0.3, 1.5), tuple(c), 0.4, 6.5, WARM), F(2, tuple(c + P(0.25, 0.5, 0.05)), tuple(c), 0.10, 60 * fl, (1, 1, 1))
        st.sc.view_settings.exposure = 0.85 + 1.8 * fl
        baker(0.0, -4.92, PI, dict(smile=0.0, gaze=(0, -10), lids=0.75), z=2.0, nod=0.30, lean=0.16, hands=(w_((0.17, -4.55, 2.96), (-0.4, 0.55, -0.35), (-0.45, -0.2, -0.85)), w_((-0.06, -4.42, 2.86), (0.6, 0.45, -0.3), (0.4, -0.2, -0.9))), hint=(0.75, 0.2, -0.6))
        curl("bak_", 0, 1.0, 0.7), curl("bak_", 1, 1.0, 0.7)
        hero, wide = c, 3.0
    elif w == "photo":
        room(0.10, 0.6, 26)
        c = P(X + 0.004, -0.35, 1.215)
        need("ph").set(tr(c), 0.85 * M.sm((t - t0 + 0.05) / 0.25))
        d = P(-0.16, 0.02, 0.98)
        baker(X + 0.24, 0.10, 0.10, dict(gaze=(-4, -8)), nod=0.30, hands=(w_(c + P(-0.075, 0.034, -0.165), (0.24, 0.0, 0.97), (0.10, -0.99, 0.0)), None), hint=(0.80, 0.1, -0.6))
        curl("bak_", 0, (0.16, 0.22, 0.30, 0.42), 0.30)
        del d
        F(0, (X - 0.7, -1.4, 1.9), tuple(c), 0.5, 3.2, WARM)
        hero, wide = c, 3.0
    elif w == "typical":
        room(0.34, 0.9, 60)
        a = T("typical")
        sh = 0.16 * S(2 * PI * 1.35 * (t - a + 0.45)) * ease(t, a - 0.45, a - 0.30) * (1 - ease(t, a + 0.75, a + 1.05))
        up = ease(t, a + 0.10, a + 0.35) * (1 - ease(t, a + 1.0, a + 1.3))
        c = P(X + 0.03, -0.57, 1.23)
        need("ph").set(tr(c) @ rot(PI, 4, "Z") @ rot(-0.95, 4, "X"), 0.55)
        Mp = tr(c) @ rot(PI, 4, "Z") @ rot(-0.95, 4, "X")
        Rp = Mp.to_3x3()
        baker(X + 0.20, -0.18, -0.12, dict(smile=-0.12, lids=0.55 - 0.5 * blink(1.3), gaze=(-3, -12)), nod=0.24, turn=sh, z=0.012 * up, tilt=0.05 * up,
              hands=(w_(Mp @ P(0.012, 0.030, -0.150), Rp @ P(-0.10, -0.04, 0.99), Rp @ P(0, -1, 0)), None), hint=(0.75, 0.2, -0.65))
        curl("bak_", 0, (0.10, 0.14, 0.20, 0.28), 0.35), curl("bak_", 1, 0.35)
        glazier(X - 0.25, -0.06, 0.34, dict(gaze=(8, -10), lids=1.05 - 0.9 * blink(2.2), smile=0.0), nod=0.18, lean=0.14, turn=0.12, hands=(None, None))
        F(0, (X - 1.1, -2.1, 2.2), (X, -0.3, 1.45), 0.9, 21, WARM), F(1, (X + 1.4, -1.6, 1.4), (X, -0.3, 1.45), 0.8, 9, ICE), F(2, tuple(c + P(0, 0.05, 0.02)), (X + 0.1, -0.2, 1.5), 0.08, 0.35, ICE)
        hero, wide = P(X, -0.35, 1.45), 4.0
    elif w == "sew":
        room(0.30, 0.95, 58)
        k = 0.5 - 0.5 * C(2 * PI * (t - t0) / 1.28)             # through, and pull
        me(X, -0.45, 0.12, dict(lids=0.72 - 0.6 * blink(), gaze=(-6, -14), smile=-0.05), nod=0.24, head=-0.10)
        bpy_ = __import__("bpy")
        bpy_.context.view_layer.update()
        a = min((q @ P(-0.026, -0.006, 0.026) for q in M.tileframes(need("me"))[:28]), key=lambda q: (q - P(X - 0.09, -0.61, 0.93)).length)
        tip = a.lerp(P(a.x - 0.05, a.y - 0.15, a.z + 0.10), k)
        dn = (a + P(0, 0.05, -0.05) - tip + P(0.02, 0.10, -0.08)).normalized()                     # the way the needle points
        W = w_((0, 0, 0), (0.80, 0.20, -0.42), (0.10, 0.85, 0.35))
        W = tr(tip - dn * 0.012 - W.to_3x3() @ P(0.033, -0.046, 0.104)) @ W                          # held between thumb and finger
        need("ndl").matrix_world = tr(tip - dn * 0.030) @ dn.to_track_quat("Z", "Y").to_matrix().to_4x4()
        need("thr").set([a, a.lerp(tip, 0.45) + P(0, 0, -0.035 * (1 - k) - 0.012), tip - dn * 0.028])
        glazier(X - 0.50, -0.50, 1.02, dict(gaze=(0, -10), lids=0.55), nod=0.36, lean=0.26, drop=0.10, hands=(W, None), hint=(0.80, 0.25, -0.50))
        curl("gla", 0, (0.55, 0.72, 0.90, 1.00), 0.72), curl("gla", 1, (0.30, 0.35, 0.45, 0.55), 0.35)
        F(0, (X - 0.4, -2.0, 1.9), (X, -0.5, 0.95), 0.8, 13, WARM), F(1, (X + 1.2, -1.5, 1.2), (X, -0.5, 0.95), 0.7, 8, ICE)
        hero, wide = P(X - 0.05, -0.6, 0.92), 2.5
    elif w == "arms":
        room(0.34, 1.0, 62)
        a = 0.62 * S(2 * PI * (t - T("forty") + 0.15) / 2.6)
        M0 = tr((X, -0.45, 0)) @ rot(a, 4, "Z")
        up = ease(t, t0 + 0.02, t0 + 0.45)
        me(X, -0.45, a, dict(smile=0.35), nod=0.03, head=-0.4 * a, hands=tuple(own(M0, M_K, (sd * (0.30 + 0.25 * up), -0.10 * up, 0.80 + 0.40 * up), (sd * (0.2 + 0.78 * up), -0.12, -0.98 + 0.96 * up), (0.0, -0.25 * up - 0.02, -1.0 * up - 0.02 + 0.0) if up > 0.3 else (-sd, 0, 0)) for sd in (-1, 1)), hint=(0.2, 0.55, -0.75))
        spots((X, -0.80, 0.86), (0.3 * a, 0.2 * a, 1.5 * a), 46)
        F(0, (X - 1.2, -2.6, 2.1), (X, -0.4, 0.9), 1.1, 30, WARM), F(1, (X + 1.5, -2.2, 1.3), (X, -0.4, 0.9), 0.9, 14, ICE)
        hero, wide = P(X, -0.55, 0.85), 4.0
    elif w == "back":
        room(0.42, 1.0, 62)
        me(X, -0.45, PI, dict(smile=0.0, lids=1.0 - 0.95 * blink(1.6)), head=-0.75 * ease(t, t0 + 0.2, t0 + 0.7))
        q = need("me")
        c = q.M @ q.backm.translation
        a = T("back1")
        tap = max(0.0, 1 - abs(t - a - 0.12) / 0.10, 1 - abs(t - a - 0.46) / 0.10)
        glazier(X - 0.46, -0.44, 0.80, dict(gaze=(5, -8), lids=0.70), nod=0.26, lean=0.12, hands=(None, w_(c + P(-0.115, -0.150 + 0.026 * tap, 0.010), (0.62, 0.72, -0.05), (0.72, -0.62, -0.25))), hint=(0.75, -0.25, -0.60))
        curl("gla", 1, (0.12, 0.98, 1.05, 1.10), 0.72)
        baker(X + 0.52, 0.42, -0.35, dict(gaze=(-6, -6)), hands=(None, None))
        F(0, (X + 0.9, -2.2, 2.0), tuple(c), 0.7, 17, WARM), F(1, (X - 1.4, -1.9, 1.3), tuple(c), 0.7, 8, ICE)
        hero, wide = c, 3.0
    elif w == "ask":
        room(0.34, 0.95, 60)
        k = ease(t, t0 + 0.10, t0 + 0.55)
        me(X, -0.45, -0.10, dict(lids=1.05 - 0.95 * blink(1.6), gaze=(-16 * k, 12 * k), smile=0.0, jaw=0.0), nod=-0.16 * k, head=-0.45 * k)
        glazier(X - 0.42, -0.22, 0.45, dict(gaze=(4, -12)), nod=0.24, lean=0.05, hands=(None, None))
        F(0, (X - 0.7, -1.9, 1.8), (X, -0.45, 1.05), 0.7, 11, WARM), F(1, (X + 1.2, -1.2, 1.2), (X, -0.45, 1.05), 0.6, 6, ICE)
        hero, wide = P(X, -0.53, 1.06), 2.5
    elif w == "case":
        room(0.34, 0.95, 60)
        jaw = BI.talk(st.says, t) if hasattr(st, "says") else 0.0
        brow = ease(t, T("g1_e") - 0.10, T("g1_e") + 0.15)
        glazier(X - 0.42, -0.24, 0.10, dict(jaw=0.40 * jaw, smile=0.05 + 0.42 * brow, lids=0.92 + 0.22 * brow - 0.85 * blink(2.7), gaze=(5, -11)), nod=0.15 - 0.03 * brow, tilt=0.07 * brow, turn=0.10, hands=(None, None))
        F(0, (X - 1.2, -1.6, 2.0), (X - 0.42, -0.35, 1.5), 0.6, 10, WARM), F(1, (X + 0.7, -1.3, 1.5), (X - 0.42, -0.35, 1.5), 0.6, 5, ICE)
        hero, wide = P(X - 0.42, -0.36, 1.50), 2.5
    elif w == "down":
        cellar(0.72, 1.8, 560, 50, 1.25)
        y = ydown(T, t)
        z = zdown(y)
        s = 0.86 * (t - t0)
        q = ease(t, T("shut") - 0.15, T("shut") + 0.05)
        M0 = tr((0.0, y, z)) @ rot(PI, 4, "Z")
        me(0.0, y, PI, dict(lids=1.0 * (1 - q), smile=-0.10, gaze=(0, -8)), z=z + 0.010 * abs(S(PI * s / 0.28)), step=s, nod=0.10, lean=0.04,
           hands=(own(M0, M_K, (-0.40, -0.26, 1.02 + 0.02 * S(3 * t)), (-0.35, -0.80, 0.10), (-0.2, 0.0, -0.98)), own(M0, M_K, (0.40, -0.30, 1.00 - 0.02 * S(3 * t)), (0.30, -0.85, 0.10), (0.2, 0.0, -0.98))), hint=(0.60, 0.45, -0.60))
        spots((0.0, y + 0.35, z + 0.75), (0.4 * S(1.9 * t), 0.35 * t, 0.5 * S(1.3 * t)), 120)
        F(0, (0.7, 0.9, 1.5), (0.0, y, z + 0.8), 0.6, 9, ICE)
        hero, wide = P(0.0, y, z + 0.8), 5.0
    elif w == "smell":
        cellar(0.72, 1.9, 380, 80)
        k = max(0.0, S(2 * PI * 1.35 * (t - T("feathers") + 0.55))) * ease(t, T("feathers") - 0.55, T("feathers") - 0.40) * (1 - ease(t, T("feathers") + 0.55, T("feathers") + 0.75))
        me(ME[0], ME[1], ME[2], dict(lids=0.0, smile=-0.22 - 0.20 * k, jaw=0.0), nod=-0.05 - 0.07 * k, head=0.10 * S(1.1 * t))
        v = u / (t1 - t0)
        x = 0.150 + 0.045 * S(3.4 * u + 0.4)                    # it rocks down past my cheek
        need("fth").set(tr((-0.055 + 0.87 * x, 1.24 + 0.42 * x, 1.26 - 0.34 * v + 0.012 * C(6.8 * u))) @ rot(0.46, 4, "Z") @ rot(1.57 + 0.75 * C(3.4 * u + 0.4), 4, "Y") @ rot(PI / 2 - 0.35, 4, "X") @ Matrix.Scale(1.25, 4))
        F(0, (-0.9, 2.0, 1.7), (0.05, 1.02, 1.05), 0.5, 5.0, WARM), F(1, (0.9, 1.7, 1.2), (0.05, 1.02, 1.05), 0.5, 4.0, ICE)
        hero, wide = P(0.03, 1.10, 1.05), 2.5
    elif w == "claws":
        cellar(0.95, 2.0, 400, 100)
        me(ME[0], ME[1], ME[2], dict(lids=0.0))
        Q_ = (P(0.02, 4.35, 0.0), P(-0.04, 3.55, -0.05), P(-0.12, 2.80, 0.10), P(B1[0], B1[1], B1[2]))
        hits = (T("claws") + 0.05, T("close1") + 0.05, T("closer") + 0.05)
        p, wk = Q_[0].copy(), 0.0
        for a, b, h in zip(Q_, Q_[1:], hits):
            k = ease(t, h - 0.10, h + 0.42)
            p += (b - a) * k
            wk += 0.80 * k
        mv = max(S(PI * max(0.0, min(1.0, (t - h + 0.10) / 0.52))) for h in hits)
        bird("b1", (p.x, p.y, p.z), 1.0, walk=wk, still=1 - min(1.0, 1.6 * mv), jaw=0.05, eyes=0.7, lids=0.9, aim=(0.05, 1.0, 0.85))
        F(0, (1.0, 1.0, 0.9), (-0.10, 2.0, 0.2), 0.6, 7.0, WARM), F(1, (-1.2, 3.4, 1.3), (-0.1, 2.2, 0.3), 0.6, 20, ICE)
        hero, wide = P(-0.15, 2.1, 0.15), 4.0
    elif w == "eyes":
        cellar(0.62, 1.9, 340, 80)
        me(ME[0], ME[1], ME[2], dict(lids=0.0, smile=-0.25), nod=-0.03)
        a = T("mirror2")
        op = ease(t, a - 0.12, a + 0.02) * (1 - 0.95 * max(0.0, 1 - abs(t - a - 0.42) / 0.07))
        sc_ = ease(t, a + 0.48, a + 0.80)
        need("eye").set(M.tileframes(need("me")), op, 0.20 * S(2 * PI * 1.4 * (t - a)) * (1 - sc_), 0.0, 0.42 - 0.30 * sc_)
        st.m["bz_eyek"].default_value = 0.36
        F(0, (-0.9, 1.9, 1.5), (0.05, 1.02, 0.8), 0.5, 4.6, WARM), F(1, (0.9, 1.7, 1.2), (0.05, 1.02, 0.9), 0.5, 3.0, ICE)
        hero, wide = P(0.02, 1.16, 0.75), 3.0
    elif w == "stone":
        cellar(0.72, 1.9, 420, 110)
        me(ME[0], ME[1], ME[2], dict(lids=0.0))
        a = t0 + 0.12
        q = bird("b1", B1, 1.0, still=1.0, jaw=0.80 * ease(t, t0 - 0.2, t0 + 0.25), lids=1.0 + 0.25 * ease(t, t0 - 0.1, t0 + 0.1), pupil=0.5, eyes=0.8 * (1 - ease(t, a, a + 0.12)), head=(0.0, -0.43, 1.12), aim=(0.05, 1.02, 0.88))
        q.stone.set(-0.05 + 1.75 * M.sm((t - a) / 1.05) ** 1.3, tuple(q.eye))
        F(0, (-1.25, 0.75, 1.75), (-0.3, 1.65, 1.0), 0.6, 11, WARM), F(1, (0.9, 2.3, 1.6), (-0.4, 1.8, 1.0), 0.6, 18, ICE)
        hero, wide = P(-0.32, 1.63, 1.06), 3.0
    elif w == "open":
        cellar(0.85, 2.0, 380, 80)
        a, b = ease(t, T("opened") - 0.12, T("opened") + 0.10), ease(t, T("opened") + 0.42, T("opened") + 0.60)
        me(ME[0], ME[1], ME[2], dict(lids=0.55 * a + 0.55 * b - 0.9 * max(0.0, 1 - abs(t - T("opened") - 0.95) / 0.08), smile=-0.12, gaze=(0, 4)), nod=-0.02, head=0.06 * b)
        F(0, (-0.9, 2.0, 1.7), (0.05, 1.02, 1.05), 0.5, 4.4, WARM), F(1, (0.9, 1.7, 1.2), (0.05, 1.02, 1.05), 0.5, 3.4, ICE)
        hero, wide = P(0.02, 1.10, 1.05), 2.5
    elif w == "ugly":
        cellar(0.95, 2.1, 460, 100)
        rock1()
        if t > T("chicken") + 0.3:
            kids()
        F(0, (0.75, 0.9, 1.8), (-0.35, 1.7, 1.0), 0.6, 11, WARM), F(1, (-1.4, 1.4, 1.5), (-0.4, 1.8, 1.0), 0.6, 9, ICE)
        hero, wide = P(-0.34, 1.62, 1.08), 5.0
    elif w == "laugh":
        cellar(0.72, 1.9, 420, 80)
        q = abs(S(2 * PI * 2.6 * t))
        M0 = tr((ME[0], ME[1], 0)) @ rot(ME[2], 4, "Z")
        me(ME[0], ME[1], ME[2] + 0.10 * S(3.1 * t), dict(lids=0.12 + 0.10 * q, smile=0.85, jaw=0.75 + 0.45 * q), z=0.010 * q, lean=0.10 + 0.07 * q, nod=-0.10 + 0.10 * q, tilt=0.10 * S(4.0 * t),
           hands=tuple(own(M0, M_K, (sd * 0.115, -0.235, 0.90 + 0.02 * q), (-sd * 0.92, -0.10, -0.20), (0.0, 0.98, -0.05)) for sd in (-1, 1)), hint=(0.85, 0.35, -0.40))
        spots((0.0, 1.35, 0.80), (0.10 * q + 0.3 * S(3.1 * t), 0.14 * q, 0.12 * S(9 * t)), 95)
        F(0, (-1.0, 2.3, 1.8), (0.05, 1.02, 0.9), 0.7, 9, WARM), F(1, (1.0, 1.9, 1.2), (0.05, 1.02, 0.9), 0.6, 6, ICE)
        hero, wide = P(0.03, 1.15, 0.85), 4.0
    elif w == "look":
        cellar(0.78, 2.0, 460, 100)
        k = ease(t, T("boy2") - 0.40, T("boy2") + 0.20)
        me(ME[0], ME[1], ME[2], dict(lids=1.0), head=0.95 * k)
        rock1(), kids()
        spots((0.0, 1.35, 0.80), (0.2 * S(1.3 * t), 0.1, 0.3 * S(1.1 * t)), 40)
        F(0, (0.9, 1.2, 1.9), (0.2, 2.3, 1.0), 0.7, 13, WARM), F(1, (-1.4, 1.9, 1.6), (0.1, 2.3, 1.0), 0.6, 12, ICE)
        hero, wide = P(-0.32, 1.65, 1.0).lerp(P(0.46, 2.45, 1.05), k), 4.0
    elif w == "face":
        cellar(0.74, 1.9, 420, 100)
        kids(), rock1()
        F(0, (-0.35, 1.45, 1.75), (0.48, 2.5, 1.12), 0.5, 9, WARM), F(1, (1.35, 1.9, 1.3), (0.48, 2.5, 1.12), 0.5, 8, ICE)
        hero, wide = P(0.48, 2.43, 1.13), 3.0
    elif w == "vee":
        cellar(0.80, 2.0, 330, 90)
        kids()
        a = T("two1")
        fr = ease(t, a - 0.9, a + 0.5)
        me(ME[0], ME[1], math.pi - 0.10, dict(lids=1.0 - 0.95 * blink(0.4) + 0.25 * fr, smile=-0.10 * fr, gaze=(-3, 6)), nod=-0.08)
        op = ease(t, a + 0.45, a + 0.62)
        if op > 0:
            b = max(0.0, 1 - abs(t - a - 1.35) / 0.08)
            bird("b2", (0.40, -0.62, PI + 0.12), 1.12, still=1.0, jaw=0.05, eyes=2.4, lids=max(0.02, op * (1 - b)), pupil=1.0, aim=(0.10, 1.0, 1.05), head=(0.0, -0.36, 1.24))
        F(0, (-0.7, 2.7, 1.8), (0.05, 1.05, 1.0), 0.6, 9, WARM), F(1, (0.9, 3.1, 1.6), (0.25, 2.4, 1.3), 0.3, 1.6, ICE)
        k = ease(t, T("wasnt") + 0.35, T("wasnt") + 0.95)
        hero, wide = P(0.24, 2.42, 1.31).lerp(P(0.05, 1.10, 1.05), k), 1.4 + 1.6 * k
    elif w == "breath":
        cellar(0.76, 1.9, 300, 80)
        k = ease(t, T("warm") - 0.35, T("neck") + 0.25)
        q = max(0.0, S(PI * min(1.0, max(0.0, (t - T("breathed") + 0.05) / 0.9))))
        me(ME[0], ME[1], math.pi + 0.18, dict(lids=1.22 - 0.95 * max(0.0, 1 - abs(t - T("warm") - 0.10) / 0.09), smile=-0.35, jaw=0.18, gaze=(10 * k, 0)), nod=0.05 * q, tilt=-0.03 * q)
        bird("b2", (B2[0] + 0.08 * (1 - k), B2[1] - 0.52 * (1 - k), B2[2]), 1.0, still=1.0, jaw=0.05 + 0.20 * q, eyes=0.85, lids=0.95, pupil=1.0, aim=(0.05, 1.9, 0.95), head=(0.0, -0.44, 1.26))
        pf = need("puf")
        if q > 0:
            for i in range(5):
                s = ((t - T("breathed")) * 0.9 + i / 5) % 1.0
                pf.set(i, P(0.14 - 0.10 * s, 0.86 + 0.16 * s, 1.12 - 0.05 * s + 0.02 * i), cam, 0.05 + 0.09 * s, 0.10 * q * S(PI * s), (0.75, 0.72, 0.66), 0.0)
        F(0, (-0.9, 1.9, 1.7), (0.05, 1.02, 1.05), 0.5, 4.6, WARM), F(1, (1.0, 1.4, 1.5), (0.2, 0.7, 1.15), 0.5, 4.5, ICE)
        hero, wide = P(0.03, 1.10, 1.05), 3.0
    elif w in ("backm", "stone2"):
        cellar(0.80, 2.0, 420, 100)
        me(ME[0], ME[1], math.pi - 0.05, dict(lids=1.2, smile=-0.35))
        mq = need("me")
        Mb = mq.M @ mq.backm
        c = Mb.translation.copy()
        down = ease(t, T("neck") + 0.45, T("neck") + 1.05)
        a = T("case2") - 0.05
        rk = t > a
        q = bird("b2", B2, 1.0, still=1.0, jaw=0.10 + 0.55 * ease(t, a - 0.45, a - 0.10), eyes=0.85 * (1 - ease(t, a + 0.55, a + 0.72)), lids=0.95 + 0.30 * ease(t, a - 0.45, a - 0.2), pupil=1.0 - 0.5 * ease(t, a - 0.4, a),
                 aim=tuple(P(0.05, 1.9, 0.95).lerp(c, down)), head=(0.0, -0.40, 1.24 - 0.10 * down))
        if rk:
            q.stone.set(-0.05 + 1.9 * M.sm((t - a) / 1.15) ** 1.4, tuple(q.head.matrix_world @ P(0, -0.12, -0.02)))
        if w == "backm":
            need("eyb").set([Mb @ tr((0, -0.0045, 0))], ease(t, T("neck") + 0.95, T("neck") + 1.15), 0.10 * S(5 * t), 0.0, 0.34)
            st.m["bz_eyek"].default_value = 0.55
        F(0, (1.1, 0.1, 1.9) if w == "backm" else (-0.9, -0.2, 1.8), (0.12, 0.6, 1.0), 0.6, 8.5, WARM), F(1, (-1.0, 0.2, 1.4) if w == "backm" else (-0.6, 1.3, 1.5), (0.12, 0.6, 1.0), 0.6, 7.0, ICE)
        hero, wide = c if w == "backm" else P(0.20, 0.52, 1.08), 3.0
    elif w in ("turn", "shout"):
        cellar(0.80, 2.0, 480, 110)
        a = T("turned") - 0.10
        o, z = need("ole"), need("zos")
        k = M.sm((t - a) / 1.25)
        fin = T("finished") - 0.02
        if w == "turn":
            M.petrify(o, z)
            g = M.sm((t - a) / 0.9)
            o.stone.set(1.60 * (1 - k) + 0.13 * k, tuple(M.stood(o, M.BOY) @ P(0, -0.09, 1.44)))
            z.stone.set(1.55 * (1 - g) - 0.05, tuple(M.stood(z, M.GIRL) @ P(0, -0.09, 1.44)))
            if t > a + 1.05:
                q = blink(0.0) * 0
                z.stand(*M.GIRL, face=dict(lids=1.0 - 0.95 * max(0.0, 1 - abs(t - a - 1.25) / 0.09) - q, smile=-0.1, jaw=0.2), hands=M.ballhands(z))
        else:
            jaw = BI.talk(st.says, t) if hasattr(st, "says") else 0.0
            free = M.sm((t - fin) / 0.30)
            sk = 0.05 * S(2 * PI * 3.0 * (t - T("two2"))) * (T("two2") < t < T("two2") + 0.5)
            M_ = M.stood(o, M.BOY)
            pt = ease(t, T("two2") - 0.05, T("two2") + 0.18)
            o.g.hands[0].sign("V")
            o.stand(*M.BOY, z=0.010 * abs(S(2 * PI * 2.2 * t)) * (t > T("two2")), face=dict(lids=1.30, smile=-0.45, jaw=1.45 if t < fin else 0.35 + 1.15 * jaw), head=sk,
                    hands=(M._own(M_, (-0.30, -0.20 - 0.14 * pt, 1.42 - 0.02 * pt), (-0.02, -0.10 - 0.25 * pt, 1), (0.05, -1, -0.1)), None), hint=(0.7, 0.2, -0.7), lean=0.08 * pt)
            o.stone.set(0.13 * (1 - free) - 0.05 * free if t < fin + 0.35 else None, tuple(M_ @ P(0, -0.09, 1.44)))
            z.stand(*M.GIRL, face=dict(lids=1.1, smile=-0.1, jaw=0.2), head=0.35, hands=M.ballhands(z))
            z.ball.matrix_world = M.stood(z, M.GIRL) @ tr((0, -0.215, 0.96)) @ rot(0.5, 4, "X") @ Matrix.Scale(1 / z.k, 4)
        F(0, (-0.7, 1.35, 1.8), (0.1, 2.6, 0.9), 0.8, 14, WARM), F(1, (1.5, 2.0, 1.5), (0.1, 2.6, 0.9), 0.6, 11, ICE)
        hero, wide = P(-0.05, 2.7, 0.8) if w == "turn" else P(0.46, 2.45, 1.10), 5.0
    elif w == "dead":
        cellar(0.80, 2.0, 460, 100)
        q = need("b1")
        rock1()
        q = need("b2")
        q.set(tr((B2[0], B2[1], 0)) @ rot(B2[2], 4, "Z"), T("case2"), jaw=0.65, lids=1.25, pupil=0.5, still=1.0, aim=(0.05, 0.9, 0.86), side=1, tuck=0.6, eyes=0.0, head=(0.0, -0.40, 1.14))
        q.stone.set(99)
        a = T("two3") + 0.85
        me(ME[0], ME[1], -1.10, dict(lids=0.62 - 0.55 * max(0.0, 1 - abs(t - a) / 0.10), smile=-0.10, gaze=(0, 0)), nod=0.10 * ease(t, a + 0.12, a + 0.32) * (1 - ease(t, a + 0.40, a + 0.60)))
        F(0, (-1.3, 1.2, 1.9), (0.0, 1.0, 0.9), 0.7, 14, WARM), F(1, (-0.6, -0.7, 1.6), (0.0, 0.8, 0.9), 0.6, 9, ICE)
        hero, wide = P(0.03, 1.10, 1.0), 6.0
    elif w in ("street", "pose", "row", "egg", "touch"):
        morning = 1.0 if w in ("egg", "touch") else 0.0
        town(0.55 if morning else 0.45, 1.45 if morning else 1.05, 0.55 * morning, 0.45 if morning else 1.0, 14.0 if morning else 42.0, 0.5, cam, (-1.0, 1.0, -1.35, (t0 + t1) / 2) if w in ("pose", "row") else None)
        PH, PX_ = need("str").PH, need("str").PX
        for i, s in enumerate((-1, 1)):
            q = need("b%d" % (i + 1))
            base = tr((Z + s * PX_, -0.60, PH)) @ rot(-s * 0.12, 4, "Z")
            if not morning:
                q.set(base, T("stone1"), jaw=0.80 if i == 0 else 0.62, lids=1.25, pupil=0.5, still=1.0, side=s, tuck=0.22, eyes=0.0, head=(0.0, -0.43, 1.12))
            else:                                               # somebody has turned their heads
                q.set(base, T("stone1"), jaw=0.10, lids=0.70, pupil=0.5, still=1.0, side=s, tuck=0.22, eyes=0.0, head=(-s * 0.06, -0.43, 0.98), aim=(Z + 0.02, -0.24, 0.20))
            q.stone.set(99)
        if w == "street":
            F(0, (Z - 2.6, -4.6, 3.0), (Z, -0.6, 1.1), 1.6, 120, WARM), F(1, (Z + 3.0, -4.0, 2.2), (Z, -0.6, 1.1), 1.4, 70, ICE)
            hero, wide = P(Z, -0.7, 1.3), 12.0
        elif w == "pose":
            hits = (T("people") + 0.55, T("people") + 1.55)
            fl = max(max(0.0, 1 - abs(t - h) / 0.07) for h in hits)
            sw = 0.03 * S(2.2 * t)
            for k, (q, x, a) in enumerate(((need("tou"), -0.30, 0.12), (need("lad"), 0.32, -0.12))):
                M0 = tr((Z + x, -1.55, 0)) @ rot(a, 4, "Z")
                kk = 1.06 if k == 0 else 1.0
                fc = dict(lids=1.0 - 0.95 * blink(0.8 * k), smile=0.85 if k == 0 else 0.45)
                if k == 0:
                    q.g.hands[0].sign("V")
                    q.pose(M0, fc, None, tilt=sw + 0.06, hands=(own(M0, kk, (-0.300, -0.200, 1.40), (-0.05, -0.10, 1.0), (0.05, -1.0, -0.1)), None), hint=(0.7, 0.2, -0.7))
                else:
                    hh = q.g.hands[1]
                    hh.set((0.02, 0.02, 1.35, 1.40), 1.0)
                    q.pose(M0, fc, tilt=-sw - 0.06, hands=(None, own(M0, kk, (0.290, -0.200, 1.36), (0.05, -0.10, 1.0), (-0.05, -1.0, -0.1))), hint=(0.7, 0.2, -0.7))
            F(0, (Z - 1.8, -4.8, 2.6), (Z, -1.4, 1.2), 1.2, 85, WARM), F(1, (Z + 2.4, -4.0, 1.9), (Z, -1.4, 1.2), 1.0, 34, ICE), F(2, (Z + 0.1, -5.0, 1.5), (Z, -1.2, 1.1), 0.12, 480 * fl, (1, 1, 1))
            hero, wide = P(Z, -1.55, 1.2), 7.0
        elif w == "row":
            h = T("peace3") + 0.75
            fl = max(0.0, 1 - abs(t - h) / 0.07)
            o, z = need("ole"), need("zos")
            up = lambda d: ease(t, T("everybody") + d, T("everybody") + d + 0.30)    # noqa: E731
            sigh = ease(t, h - 0.35, h - 0.05)
            for q, x, a, d, fc in ((z, -0.46, 0.14, 0.10, dict(smile=0.5)), (need("me"), 0.46, -0.14, 0.30, dict(smile=0.25))):
                M0 = tr((Z + x, -1.55, 0)) @ rot(a, 4, "Z")
                k = up(d)
                if hasattr(q.g.hands[0], "sign"):
                    q.g.hands[0].sign("hang", "V", k)
                hs = (own(M0, q.k, (-0.25 - 0.05 * k, -0.04 - 0.16 * k, 0.86 + 0.54 * k), (-0.02, -0.10 - 0.3 * k * (1 - k), -1 + 2 * k + 0.02), (0.95 - 0.90 * k, 0.05 - 1.05 * k, -0.1)), None)
                q.stand(Z + x, -1.55, a, face=dict(dict(lids=1.0 - 0.95 * blink(3 * x)), **fc), hands=hs if k > 0.02 else (None, None), hint=(0.7, 0.2, -0.7), tilt=0.06 * k * (1 if x > 0 else -1))
            o.stand(Z, -1.62, 0.0, face=dict(lids=0.80 - 0.45 * sigh, smile=-0.35, gaze=(0, 0), jaw=0.0), nod=0.03 + 0.05 * sigh)
            o.stone.set(None), z.stone.set(None)
            for q, name, sd, x, kk, d in ((baker, "bak_", 1, 0.30, 1.10, 0.42), (glazier, "gla", -1, -0.30, 1.0, 0.55)):     # yes, them too
                k = up(d)
                M0 = tr((Z + x, -1.02, 0)) @ rot(-0.06 * sd, 4, "Z")
                h_ = own(M0, kk, (sd * (0.262 + 0.03 * k), -0.03 - 0.19 * k, 0.80 + 0.56 * k), (0.05 * sd, -0.12 - 0.3 * k * (1 - k), -0.99 + 1.99 * k), (-0.98 * sd * (1 - k) - 0.05 * sd * k, 0.05 - 1.05 * k, -0.05 - 0.05 * k))
                q(Z + x, -1.02, -0.06 * sd, dict(smile=0.45), hands=((h_, None) if sd < 0 else (None, h_)) if k > 0.02 else (None, None), hint=(0.7, 0.2, -0.7))
                need(name).g.hands[0 if sd < 0 else 1].set((0.35 - 0.33 * k, 0.35 - 0.33 * k, 0.40 + 0.95 * k, 0.45 + 0.95 * k), 0.3 + 0.7 * k)
            F(0, (Z - 1.8, -4.6, 2.6), (Z, -1.4, 1.1), 1.2, 85, WARM), F(1, (Z + 2.4, -4.0, 1.9), (Z, -1.4, 1.1), 1.0, 34, ICE), F(2, (Z + 0.1, -4.6, 1.4), (Z, -1.2, 1.0), 0.12, 420 * fl, (1, 1, 1))
            hero, wide = P(Z, -1.68, 1.05), 7.0
        else:
            kn = sum(max(0.0, 1 - abs(t - T("warm2") - d) / 0.05) for d in (0.62, 0.80))
            need("egg").set(tr((Z + 0.02, -0.245, 0.126)) @ rot(0.05 * kn, 4, "X"), 0.07 * S(26 * t) * min(1.0, kn))
            pf = need("puf")
            for i in range(5):                                  # it steams a little
                s = (t * 0.34 + i / 5) % 1.0
                pf.set(i, P(Z + 0.02 + 0.03 * S(2 * t + 2 * i), -0.245, 0.33 + 0.30 * s), cam, 0.05 + 0.10 * s, 0.050 * S(PI * s), (0.80, 0.84, 0.92), 0.0)
            F(0, (Z - 1.2, -2.2, 1.7), (Z, -0.25, 0.3), 0.8, 17, WARM), F(1, (Z + 1.8, -2.4, 2.2), (Z, -0.4, 0.8), 1.2, 30, ICE)
            hero, wide = P(Z + 0.02, -0.29, 0.25), 6.0 if w == "egg" else 2.5
            if w == "touch":
                k = ease(t, t0 + 0.05, T("warm2") + 0.02)
                jerk = ease(t, T("warm2") + 0.66, T("warm2") + 0.76)
                top = P(Z + 0.02, -0.255, 0.345 + 0.05 * jerk)
                d = P(-0.80, 0.42, -0.34).normalized()
                n = P(-0.30, 0.05, -0.95)
                p = top - d * (0.125 + 0.20 * (1 - k) + 0.05 * jerk) + P(0.02, 0, 0.055 + 0.10 * (1 - k))
                q = need("arm")
                q.h.set((0.24 - 0.12 * jerk, 0.26 - 0.12 * jerk, 0.30 - 0.12 * jerk, 0.36 - 0.12 * jerk), 0.20)
                q.place(w_(p, d, n), L(0.52, -0.22, -0.42), Dv(0.5, -0.75, 0.1), 0.34)
    del np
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
    import bazyl as M
    g = st.got
    ok = lambda obs: [o for o in obs if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(me=ok(g["me"].objs()), ole=ok(g["ole"].objs()), zos=ok(g["zos"].objs()), b1=ok(g["b1"].objs()), b2=ok(g["b2"].objs()), baker=ok(g["bak_"].objs()), glaz=ok(g["gla"].objs()), ball=[g["ball"]], egg=ok(M.fam(g["egg"].root)),
                ph=ok(M.fam(g["ph"].root)), arm=[g["arm"].h.ob], tou=ok(g["tou"].objs()), lad=ok(g["lad"].objs()), mou=ok(M.fam(g["mou"].root)), shv=ok(M.fam(g["shv"].root))), ("fill", "bz_puf", "bz_f", "bs_f")

PAIRS = (("me", "b1"), ("me", "b2"), ("me", "baker"), ("me", "glaz"), ("ole", "b1"), ("zos", "b1"), ("ole", "me"), ("zos", "me"), ("ole", "zos"), ("arm", "egg"), ("tou", "lad"), ("ole", "baker"), ("zos", "glaz"), ("ole", "glaz"), ("baker", "glaz"), ("ph", "baker"))
BLACK = []
CAPS = [("typical-0.03", "c1-0.03", 1660)]
RIDE = [("d1-0.18", "feathers-0.85", 0.4)]

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.5, fadein=0.01, **k):
    """The dance on glass; bar: 0..11, 1.23 s each."""
    return ("shard86", at, to, vol, dict(loop=False, start=0.02 + 1.23 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.9, fadein=0.05, **k):
    """The same, down in the cellar; bar: 0..10, 2.706 s each."""
    return ("low86", at, to, vol, dict(loop=False, start=0.02 + 2.706 * bar, fade=fade, fadein=fadein, **k))


OVEN = lambda a, b, v=0.20, start=0.0, **k: ("oven86", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
CELL = lambda a, b, v=0.26, start=0.0, **k: ("cell86", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
SNOW = lambda a, b, v=0.22, start=0.0, **k: ("snow_hush", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731

MIX = [
    # they gave me a coat made of mirrors
    OVEN("0", "a2-0.15", 0.20, 0.5, fadein=0.12), tune("0+0.20", "a2-0.10", 0.27, 0, 0.6), one("coat86", "0+0.25", 1.8, 0.24), one("coat86b", "told-0.05", 1.5, 0.18), one("wool_coat", "eyes1-0.35", 1.0, 0.14),
    # something lives in the cellar
    OVEN("a2-0.15", "looks-1.10", 0.18, 4.0), CELL("cellar1-0.40", "looks-1.10", 0.26, 1.0), one("cluck86", "cellar1+1.10", 1.3, 0.36, 0.05), low("a2-0.05", "b1-0.20", 0.20, 0, 0.9),
    # you turn to stone
    CELL("looks-1.10", "b1-0.15", 0.28, 3.0), ("crust_bite", "looks-0.85", "looks+0.75", 0.20, ONE), one("claw86a", "stone1-1.00", 1.2, 0.34), one("stone86", "stone1-0.12", 2.0, 0.50, 0.0, fade=0.5),
    # two kids went to get their ball
    CELL("b1-0.15", "b2-0.15", 0.22, 6.0), one("ball86", "b1-0.10", 2.75, 0.56, 0.03, fade=0.6), one("kids86", "b1+0.85", 1.95, 0.26, 0.0), one("roll86", "ball-0.10", 1.75, 0.46, 0.0), tune("b1-0.10", "ball-0.15", 0.22, 4, 0.25),
    # a telephone on a string
    CELL("b2-0.15", "picture+0.20", 0.24, 8.5), one("cord86", "b2+0.05", 2.4, 0.36), tune("b2-0.05", "picture-0.05", 0.22, 6, 0.3), one("flash86", "picture+0.10", 0.9, 0.62, 0.05, fade=0.3),
    OVEN("picture+0.20", "c1-0.15", 0.17, 7.0), low("picture+0.35", "typical-0.40", 0.20, 4, 0.5),
    # typical
    one("wool_coat", "typical-0.10", 1.3, 0.14),
    # the glazier
    OVEN("c1-0.15", "d1-0.18", 0.18, 2.0), tune("c1-0.05", "back1-0.60", 0.25, 0, 0.5), one("needle86", "c1+0.35", 1.1, 0.30), one("needle86", "c1+1.63", 1.1, 0.26), one("coat86", "forty-0.15", 1.8, 0.28), one("coat86b", "front+0.35", 1.6, 0.24),
    one("tap86", "back1+0.12", 0.95, 0.42, 0.05), tune("c2-0.10", "case1+0.90", 0.20, 8, 0.6), one("breath_in", "asked+0.90", 1.0, 0.10),
    # so I went down
    CELL("d1-0.18", "e1-0.10", 0.30, 0.2), low("d1-0.05", "claws-0.30", 0.22, 6, 0.7), one("coat86b", "went+0.10", 1.5, 0.18), one("coat86b", "shut-0.05", 1.5, 0.20), one("sniff85", "feathers-0.60", 1.2, 0.24),
    # claws
    one("claw86a", "claws+0.05", 1.2, 0.46), one("claw86b", "close1+0.05", 1.2, 0.60), one("claw86c", "closer+0.05", 1.35, 0.80), one("cluck86b", "closer+0.55", 1.2, 0.34, 0.05),
    # it looked in the mirror
    one("eyes86", "mirror2-0.12", 1.5, 0.75, 0.12, fade=0.3), one("cluck86", "mirror2+0.62", 0.55, 0.40, 0.05, fade=0.1), one("stone86", "mirror2+1.17", 1.75, 0.75, 0.0, fade=0.5),
    # the ugliest chicken I have ever seen
    CELL("e1-0.10", "e2-0.15", 0.24, 5.5), tune("ugliest-0.45", "e2-0.20", 0.24, 8, 0.6), one("coat86b", "opened+0.30", 1.4, 0.12),
    # I laughed so hard, my coat rang
    CELL("e2-0.15", "looked-0.30", 0.18, 9.0), one("laugh86", "e2-0.10", 2.85, 0.50, 0.0, fade=0.5),
    # and then I looked at the boy
    CELL("looked-0.30", "f1-0.15", 0.28, 1.5), low("looked-0.10", "wasnt-0.35", 0.24, 4, 0.8), one("coat86b", "boy2-0.45", 1.4, 0.16),
    # it was two
    low("wasnt-0.20", "f1-0.30", 0.26, 7, 0.8), one("cluck86b", "two1+0.62", 1.3, 0.42, 0.05),
    # something warm breathed on my neck
    CELL("f1-0.15", "h1-0.15", 0.26, 4.5), one("claw86a", "f1+0.02", 1.0, 0.26), one("neck86", "breathed-0.05", 1.9, 0.60), one("eyes86", "neck+0.93", 1.4, 0.34, 0.12, fade=0.4), one("cluck86", "case2-0.42", 0.5, 0.36, 0.05, fade=0.1),
    one("stone86b", "case2-0.05", 1.75, 0.70, 0.0, fade=0.4),
    # the children turned back
    CELL("h1-0.15", "i1-0.12", 0.20, 7.5), one("thaw86", "turned-0.15", 2.3, 0.46), tune("turned+0.10", "finished-0.45", 0.24, 0, 0.4), one("coat86b", "two3+0.70", 0.75, 0.20, fade=0.3),
    # one on each side of the door
    SNOW("i1-0.12", "i2-0.15", 0.24, 1.0), ("crowd_low", "each+0.40", "i2-0.20", 0.10, dict(LOOP, fadein=0.8, fade=0.5)), tune("i1-0.05", "i2-0.35", 0.27, 0, 0.7),
    one("flash86", "people+0.55", 0.9, 0.40, 0.05), one("flash86", "people+1.55", 0.9, 0.40, 0.05), one("flash86", "peace3+0.75", 0.9, 0.46, 0.05), one("coat86b", "everybody+0.35", 1.5, 0.16),
    # an egg
    SNOW("i2-0.15", "so-0.32", 0.28, 6.0), low("i2-0.05", "so-0.40", 0.24, 0, 0.5), one("egg86", "warm2+0.62", 1.2, 0.62, 0.05),
    # so
    OVEN("so-0.32", "end", 0.20, 9.0), tune("so-0.28", "end", 0.22, 11, 0.12),
]
SOUND = dict(drone=[("0", 0.0), ("a2", 0.0), ("cellar1", 0.24), ("stone1", 0.34), ("b1", 0.06), ("ball+0.5", 0.24), ("b2", 0.08), ("picture+0.3", 0.20), ("typical-0.4", 0.0), ("c1", 0.0), ("d1", 0.14), ("claws", 0.34), ("mirror2+1.0", 0.40), ("e1", 0.10), ("ugliest", 0.0),
                    ("looked", 0.10), ("wasnt", 0.28), ("two1+0.5", 0.42), ("neck", 0.44), ("case2", 0.36), ("h1", 0.06), ("finished", 0.0), ("i1", 0.0), ("i2", 0.08), ("warm2", 0.20), ("so-0.3", 0.0), ("end", 0.0)],
             booms=[("mirror2-0.02", 0.24), ("two1+0.48", 0.20)], heart=[("closer+0.3", "mirror2-0.3"), ("neck-0.3", "case2-0.2")], sting=[])
EP = dict(
    slug="twofingers", look="bazyl", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[],
    spoken={},
    pairs=PAIRS, black=BLACK, steady=60.0,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="They gave me a coat made of mirrors, and told me not to open my eyes.", pre=0.40, post=0.45, marks={"gave": "gave", "mirrors1": "mirrors", "told": "told", "eyes1": "eyes"}),
        dict(id="a2", text="Something lives in the cellar under our bakery. ... If it looks you in the eye, you turn to stone.", post=0.50, marks={"something": "Something", "cellar1": "cellar", "looks": "looks", "stone1": "stone"}),
        dict(id="b1", text="We know, because two kids went down there to get their ball.", post=0.45, marks={"know": "know", "twokids": "two", "ball": "ball"}),
        dict(id="b2", text="So the baker lowered his phone on a string, and took a picture. ... The boy was making a peace sign. ... Typical.", post=0.65, marks={"lowered": "lowered", "picture": "picture", "boy1": "boy", "peace1": "peace", "typical": "Typical"}),
        dict(id="c1", text="That's why the glazier sewed me the coat. ... Forty mirrors on the front. ... And one on the back.", post=0.35, marks={"sewed": "sewed", "forty": "Forty", "front": "front", "back1": "back"}),
        dict(id="c2", text="I asked him what that one was for.", post=0.30, marks={"asked": "asked"}),
        dict(id="g1", voice="glaz", text="Just in case.", post=0.70, marks={"case1": "case"}),
        dict(id="d1", text="So I went down. ... Eyes shut. ... It smelled like wet feathers.", post=0.55, marks={"went": "went", "shut": "shut", "feathers": "feathers"}),
        dict(id="d2", text="I heard claws. ... Close. ... Closer. ... Then I heard it look in the mirror.", post=1.90, marks={"claws": "claws", "close1": "Close", "closer": "Closer", "heard2": "heard@2", "mirror2": "mirror"}),
        dict(id="e1", text="I opened my eyes. ... It was the ugliest chicken I've ever seen.", post=0.80, marks={"opened": "opened", "ugliest": "ugliest", "chicken": "chicken"}),
        dict(id="e2", text="I laughed so hard, my coat rang. ... And then I looked at the boy.", post=0.55, marks={"laughed": "laughed", "rang": "rang", "looked": "looked", "boy2": "boy"}),
        dict(id="e3", text="Nobody makes a peace sign with a face like that. ... It wasn't peace. ... It was two.", post=1.05, gain=1.18, marks={"nobody": "Nobody", "face1": "face", "wasnt": "wasn't", "two1": "two"}),
        dict(id="f1", text="Something warm breathed on my neck.", post=1.75, marks={"warm": "warm", "breathed": "breathed", "neck": "neck"}),
        dict(id="g2", voice="glaz2", text="Just in case.", post=0.85, marks={"case2": "case"}),
        dict(id="h1", text="The kids turned back that same second. ... And the boy finished his sentence.", post=0.10, marks={"turned": "turned", "second": "second", "finished": "finished"}),
        dict(id="o1", voice="olek", text="Two of them! ... There's two of them!", post=0.55, marks={"two2": "Two", "two3": "two@2"}),
        dict(id="i1", text="Now there's one on each side of the bakery door. ... People take pictures with them. ... Everybody makes the peace sign.", post=0.65, marks={"each": "each", "people": "People", "everybody": "Everybody", "peace3": "peace"}),
        dict(id="i2", text="This morning, there was an egg between them. ... It's warm. ... So,", post=0.0, marks={"egg": "egg", "warm2": "warm", "so": "So"}),
        dict(id="tip", hold=0.25),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

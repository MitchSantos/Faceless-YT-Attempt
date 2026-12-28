"""Nightmare Minutes EP102, told: somebody opens an umbrella over my bed every night. The one with pictures is a dream, the empty one is no night at all. The best day of my life has eight lines in the sky. No gore, nobody is hurt.
Rule for the pictures: vermilion belongs to him: the handles, the tips of the ribs, his socks. In the best day a tall red pole stands in the square."""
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
    return (p, y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


SHOTS = (("0", "hope-0.25", "hook"), ("hope-0.25", "b1-0.25", "peek"), ("b1-0.25", "two1-0.60", "socks"), ("two1-0.60", "b2-0.20", "two"), ("b2-0.20", "whatever-0.25", "pics"), ("whatever-0.25", "b3-0.20", "into"),
         ("b3-0.20", "asks1-0.45", "empty"), ("asks1-0.45", "k1-0.25", "asks"), ("k1-0.25", "b4-0.20", "k1"), ("b4-0.20", "held1-0.45", "yes"), ("held1-0.45", "b5-0.20", "jug"), ("b5-0.20", "friday-0.62", "down"),
         ("friday-0.62", "b6-0.20", "friday"), ("b6-0.20", "peas1-0.45", "every"), ("peas1-0.45", "thank1-0.30", "peas"), ("thank1-0.30", "mom2-0.25", "thank"), ("mom2-0.25", "c1-0.30", "mom"), ("c1-0.30", "opened2-0.45", "told"),
         ("opened2-0.45", "pics2+0.40", "open2"), ("pics2+0.40", "d1-0.25", "fly"), ("d1-0.25", "jug2-0.50", "best"), ("jug2-0.50", "school1-0.25", "whole"), ("school1-0.25", "dog1-0.80", "school"), ("dog1-0.80", "e1-0.25", "dog"),
         ("e1-0.25", "sky1-0.30", "looked"), ("sky1-0.30", "meet1-0.20", "sky"), ("meet1-0.20", "e2-0.20", "middle"), ("e2-0.20", "f1-0.25", "handle"), ("f1-0.25", "ever1-0.45", "rim"), ("ever1-0.45", "f2-0.25", "rim2"),
         ("f2-0.25", "saying-0.50", "home"), ("saying-0.50", "tip-0.62", "sox"), ("tip-0.62", "end", "loop"))
SX, KX, WX = 400.0, 800.0, 1200.0
R_ = lambda x, y, z: (SX + x, y, z)    # noqa: E731
K_ = lambda x, y, z: (KX + x, y, z)    # noqa: E731
W_ = lambda x, y, z: (WX + x, y, z)    # noqa: E731
HOOK = ((1.24, -0.42, 1.00), (-0.02, 1.12, 1.40), 20)
HOOK2 = ((1.18, -0.34, 1.02), (-0.02, 1.12, 1.42), 21)
UNDER = ((0.20, 1.80, 0.98), (0.10, 1.16, 2.02), 18)
A5, A9 = math.pi / 2 + 2 * math.pi * 5.5 / 15, math.pi / 2 + 2 * math.pi * 9.5 / 15      # where our house stands on the ring, and the school


def at_house(a, x, y, z, R=15.6):
    """A place in front of a house on the ring: x along its front, y < 0 toward the square."""
    r, c, s = a - math.pi / 2, math.cos(a - math.pi / 2), math.sin(a - math.pi / 2)
    del r
    return (WX + R * math.cos(a) + x * c - y * s, R * math.sin(a) + x * s + y * c, z)


O_ = lambda x, y, z: at_house(A5, x, y, z)    # noqa: E731
C_ = lambda x, y, z: at_house(A9, x, y, z)    # noqa: E731


def shot(T, t):
    for a, b, w in SHOTS:
        if t < T(b) - 1e-6:
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T(SHOTS[-1][1])


def _camera():
    from dstage import Clock
    T = Clock(dict(slug="ribs"))
    A = dict(
        hook=[("0", *HOOK), ("1", *HOOK2)],
        peek=[("0", (0.66, 1.06, 1.12), (0.22, 1.68, 0.95), 40), ("1", (0.60, 1.12, 1.11), (0.23, 1.68, 0.96), 45)],
        socks=[("0", R_(-0.20, -0.62, 0.62), R_(0.02, 0.90, 0.72), 27), ("1", R_(-0.17, -0.10, 1.02), R_(0.02, 1.42, 1.12), 29)],
        two=[("0", (-0.05, 1.30, 1.18), (0.74, -2.2, 0.86), 27), ("1", (0.04, 1.10, 1.14), (0.70, -2.0, 0.90), 31)],
        pics=[("0", *UNDER), ("1", (0.20, 1.78, 1.00), (0.12, 1.18, 2.02), 18.5)],
        into=[("0", (0.20, 1.72, 1.04), (0.22, 1.26, 2.05), 24), ("1", (0.22, 1.55, 1.20), (0.36, 1.42, 2.02), 27)],
        empty=[("0", *UNDER), ("1", (0.18, 1.70, 1.14), (0.13, 1.20, 2.02), 18.5)],
        asks=[("0", (0.20, 1.72, 1.10), (-0.20, 0.92, 1.58), 27), ("1", (0.16, 1.64, 1.14), (-0.20, 0.92, 1.60), 32)],
        k1=[("0", (0.02, 1.62, 1.36), (-0.22, 0.92, 1.60), 43), ("1", (0.00, 1.58, 1.38), (-0.22, 0.92, 1.61), 50)],
        yes=[("0", (0.02, 1.17, 1.34), (0.23, 1.70, 0.96), 30), ("1", (0.04, 1.20, 1.31), (0.23, 1.70, 0.97), 33)],
        jug=[("0", (0.28, 1.74, 1.10), (0.02, 1.10, 1.34), 40), ("1", (0.26, 1.68, 1.12), (0.02, 1.10, 1.35), 45)],
        down=[("0", *UNDER), ("1", (0.20, 1.80, 0.96), (0.14, 1.20, 2.02), 18)],
        friday=[("0", K_(1.42, -0.30, 1.42), K_(1.61, 0.84, 1.37), 37), ("1", K_(1.46, -0.40, 1.42), K_(1.61, 0.84, 1.36), 36)],
        every=[("0", K_(1.55, -2.45, 0.92), K_(-0.10, -0.62, 0.66), 26), ("1", K_(1.35, -2.40, 0.92), K_(-0.10, -0.62, 0.67), 27.5)],
        peas=[("0", K_(0.42, -1.55, 1.02), K_(-0.02, -0.56, 0.88), 37), ("1", K_(0.40, -1.48, 1.01), K_(-0.02, -0.56, 0.90), 40)],
        thank=[("0", K_(0.10, -2.05, 1.22), K_(0.04, 0.22, 0.98), 27), ("1", K_(0.08, -1.92, 1.20), K_(0.02, 0.22, 0.98), 29)],
        mom=[("0", K_(0.20, -1.95, 1.36), K_(0.00, 0.10, 1.26), 32), ("1", K_(0.14, -1.72, 1.36), K_(-0.04, 0.10, 1.26), 35)],
        told=[("0", (1.22, 0.30, 1.26), (0.10, 1.18, 1.16), 21), ("1", (1.12, 0.42, 1.24), (0.12, 1.22, 1.14), 23.5)],
        open2=[("0", (0.98, 0.18, 0.96), (0.06, 1.26, 1.36), 21), ("1", (0.92, 0.26, 0.98), (0.08, 1.28, 1.42), 22)],
        fly=[("0", *UNDER), ("1", (0.32, 1.52, 1.62), (0.50, 1.50, 1.98), 27)],
        best=[("0", O_(1.7, -6.6, 1.05), O_(-0.1, 0.0, 2.05), 25), ("1", O_(1.35, -6.0, 1.05), O_(-0.1, 0.0, 1.95), 26)],
        whole=[("0", O_(2.02, -1.72, 1.16), O_(0.92, -0.34, 0.99), 33), ("1", O_(1.95, -1.60, 1.15), O_(0.95, -0.32, 0.99), 36)],
        school=[("0", C_(1.25, -5.4, 1.05), C_(-0.1, 0.0, 1.95), 26), ("1", C_(1.05, -4.9, 1.08), C_(-0.1, 0.0, 1.88), 27)],
        dog=[("0", W_(-0.75, -2.75, 0.78), W_(-2.35, -5.1, 0.60), 27), ("1", W_(-0.95, -3.00, 0.74), W_(-2.35, -5.1, 0.58), 30)],
        looked=[("0", W_(-1.55, -3.55, 0.42), W_(-2.36, -5.0, 1.14), 23), ("1", W_(-1.62, -3.68, 0.40), W_(-2.36, -5.0, 1.20), 25)],
        sky=[("0", W_(-2.4, -5.0, 1.10), W_(-6.8, -2.0, 10.5), 17), ("1", W_(-2.4, -5.0, 1.10), W_(-2.4, -0.2, 15.5), 16)],
        middle=[("0", W_(-2.4, -5.0, 1.10), W_(-0.4, -0.4, 17.4), 21), ("1", W_(-2.2, -4.6, 1.30), W_(0.0, 0.0, 18.0), 44)],
        handle=[("0", W_(4.6, 7.4, 1.9), W_(-0.2, -0.4, 15.5), 22), ("handle1-0.30", W_(4.6, 7.4, 1.9), W_(-0.4, -1.0, 11.0), 22), ("handle1+0.32", W_(4.6, 7.4, 1.9), W_(-0.8, -3.0, 2.75), 22), ("1", W_(4.9, 8.0, 1.9), W_(-0.8, -3.0, 2.85), 22)],
        rim=[("0", W_(1.7, 16.6, 1.5), W_(-0.1, 25.0, 1.75), 24), ("1", W_(1.35, 18.2, 1.45), W_(-0.1, 26.5, 1.70), 25)],
        rim2=[("0", W_(0.95, 23.35, 1.22), W_(0.0, 40.0, 1.35), 23), ("1", W_(0.80, 23.85, 1.18), W_(0.0, 40.0, 1.40), 25)],
        home=[("0", K_(0.62, -2.05, 1.06), K_(-0.03, -0.55, 0.86), 30), ("1", K_(0.52, -1.75, 1.03), K_(-0.03, -0.55, 0.88), 34)],
        sox=[("0", K_(1.28, -1.22, 0.98), K_(0.0, -0.56, 0.90), 33), ("saying+0.42", K_(1.28, -1.22, 0.96), K_(0.0, -0.56, 0.88), 34), ("saying+1.05", K_(1.12, -1.24, 0.34), K_(0.0, -0.72, 0.17), 36), ("1", K_(1.06, -1.21, 0.32), K_(0.0, -0.73, 0.16), 38)],
        loop=[("0", HOOK[0], HOOK[1], HOOK[2] - 0.3), ("1", *HOOK)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        n0 = len(out)
        for i, (k, p, q_, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") or k.startswith("0.") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
        for i in range(n0 + 1, len(out)):                       # inside a shot the camera turns the short way round
            k, p, y, *z = out[i]
            y0 = out[i - 1][2]
            while y - y0 > 180:
                y -= 360
            while y - y0 < -180:
                y += 360
            out[i] = (k, p, y, *z)
    return out


def build(st):
    import bpy
    import gamp as M
    import birch as BI
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 900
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
    st.make = dict(attic=lambda: M.Attic(m, sc), stairs=lambda: M.Stairs(m), kit=lambda: M.Kitchen(m), day=lambda: M.Day(m), bed=lambda: M.bed_(m), me=lambda: M.me_(m), him=lambda: M.him_(m), eat=lambda: M.eater_(m), mom=lambda: M.mom_(m),
                   big=lambda: M.Asleep(m), pup=lambda: M.BC.Pup(m), g1=lambda: M.Gamp(m, "gm_u1", "gm_pics"), g2=lambda: M.Gamp(m, "gm_u2", "gm_none"), soc=lambda: M.Socks(m), cal=lambda: M.Cal(m), jug=lambda: M.Jug(m, "gm_jug"), shard=lambda: M.shard(m),
                   arm=lambda: M.sleeve(m, "gm_arm", 1), glint=lambda: M.SA.Glint(m))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.0))
    st.says = {k: BI.words("ribs", (k,)) for k in ("k1", "c1", "f2")}
    st.make_all = lambda: [st.got.setdefault(k, st.make[k]()) for k in st.make if k not in st.got]
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    BI.mist((0.10, 0.12, 0.18))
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


WARM, PALE, COLD, MOON, SKY = (1.0, 0.70, 0.40), (1.0, 0.92, 0.82), (0.62, 0.76, 1.0), (0.42, 0.58, 1.0), (0.66, 0.86, 1.0)
BED = (-0.24, 0.72, 0.60)                                       # where he stands on my bed


def animate(st, f):
    import gloam as GM
    import birch as BI
    import numpy as np
    import gamp as M
    from mathutils import Matrix, Vector as V3
    PI, S, C = math.pi, math.sin, math.cos
    tr, rot = Matrix.Translation, Matrix.Rotation
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    if w == "loop":                                             # the last pictures run into the first one
        t, w = t - T("end"), "hook"
    u = t - t0
    cam = V3(f["cam"].translation)
    sc, m, B, TG = st.sc, st.m, M.B, M.TG
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
        calm()
    g = st.got
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    where = "day" if w in ("best", "whole", "school", "dog", "looked", "sky", "middle", "handle", "rim", "rim2") else "kit" if w in ("friday", "every", "peas", "thank", "mom", "home", "sox") else "stairs" if w == "socks" else "attic"

    # ---- everything back into its box
    for k in ("me", "him", "eat"):
        g[k].hide()
    g["mom"].pose(M.FAR, dict(lids=1, smile=0, jaw=0, gaze=(0, 0)))
    g["pup"].pose(M.FAR)
    g["big"].set()
    for k in ("g1", "g2", "soc", "cal", "jug", "glint"):
        g[k].set()
    g["shard"].matrix_world = M.FAR
    g["arm"].place()
    g["arm"].h.set((0.35, 0.40, 0.46, 0.52), 0.25)
    for q in st.area:
        q.data.energy = 0.0
    m["_pics"].default_value = 0.0
    g["attic"].set(where == "attic")
    g["stairs"].set(where == "stairs")
    g["kit"].set(where == "kit")
    g["kit"].fork.matrix_world = M.FAR
    g["kit"].jug.set()
    g["day"].set(where == "day")
    if where == "attic":
        g["bed"].put(0.0, 1.0, 1.40)
    else:
        g["bed"].off()
    blink = lambda s=0.0, per=3.3: max(0.0, 1 - abs(((t + s) % per) - 1.6) / 0.085)    # noqa: E731
    lips = lambda k: BI.talk(st.says[k], t)    # noqa: E731
    r_ = lambda x, y, z: V3((SX + x, y, z))    # noqa: E731
    k_ = lambda x, y, z: V3((KX + x, y, z))    # noqa: E731
    w_ = lambda x, y, z: V3((WX + x, y, z))    # noqa: E731
    o_ = lambda x, y, z: V3(O_(x, y, z))    # noqa: E731
    c_ = lambda x, y, z: V3(C_(x, y, z))    # noqa: E731

    # ---- the light
    def light(top, low, sun, col, d, amb, x, ang=0.03):
        st.sky(low, top, 1.0)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = sun, col, ang
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, sc.view_settings.exposure = amb, x

    def attic(lamp=0.0, x=0.62, amb=0.10, moon=1.0, door=0.0):
        light((0.010, 0.016, 0.040), (0.050, 0.075, 0.130), 0.0, (1, 1, 1), (0, 0, -1), amb, x)
        g["attic"].set(True, lamp, 0.5, door, 3.0)
        F(3, (0.0, 2.36, 1.98), (0.0, 0.4, 0.5), 0.55, 9.0 * moon, MOON)

    def kitchen(kind="day", x=0.30):
        light((0.30, 0.46, 0.66), (0.70, 0.70, 0.66), 0.0, (1, 1, 1), (0, 0, -1), 0.26 if kind == "day" else 0.14, x)
        m["bi_mornk"].default_value = 2.0 if kind == "day" else 0.25

    def day(x=0.0, sky=0.85, rib=0.85, sign=0.0):
        light((0.012, 0.018, 0.034), (0.012, 0.018, 0.034), 3.0, (1.0, 0.95, 0.86), (0.25, 0.35, -0.90), 0.0, x)
        g["day"].set(True, sky, rib, sign)
        F(3, (WX, 0, 15.0), (WX, 0, 0), 14.0, 5200, (1.0, 0.97, 0.90))

    # ---- people
    def hand(Mk, p, F_, n):
        R = Mk.to_3x3().normalized()
        return B.grip(Mk @ V3(p), (R @ V3(F_)).normalized(), (R @ V3(n)).normalized())

    def grip(p, F_, n):
        return B.grip(V3(p), V3(F_).normalized(), V3(n).normalized())

    def kid(p, x, y, a, z=0.0, hands=None, signs=("rest", "rest"), lean=0.0, how="stand", **kw):
        off = p.off if how == "sit" else -0.248 * p.k if how == "kneel" else 0.0
        Mk = tr((x, y, z + off)) @ rot(a, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)
        for h, q in zip(p.g.hands, signs):
            h.sign(q)
        H_ = tuple(None if q is None else q if isinstance(q, Matrix) else hand(Mk, *q) for q in (hands or (None, None)))
        fc = dict(lids=1 - blink(0.4), smile=0.15, jaw=0.0, gaze=(0, 0))
        fc.update(kw.pop("face", {}))
        getattr(p, how)(x, y, a, z=z, hands=H_, face=fc, lean=lean, **kw)
        return Mk

    # me in my bed
    top = lambda x, y: float(M.BC.cover(np.array(x), np.array(y)))    # noqa: E731
    QU = (grip((0.045, 1.165, top(0.045, 1.165) + 0.034), (0.42, -0.90, -0.06), (0.05, -0.05, -1)), grip((0.425, 1.185, top(0.425, 1.185) + 0.034), (-0.42, -0.90, -0.06), (-0.05, -0.05, -1)))

    def lie(face=None, nod=0.45, yaw=0.0, tilt=0.0, hands=QU, signs=("hang", "hang"), up=0.0, **kw):
        p = g["me"]
        for h, q in zip(p.g.hands, signs):
            h.sign(q)
        fc = dict(lids=1 - blink(0.4), smile=0.2, jaw=0.0, gaze=(0, 0))
        fc.update(face or {})
        M.BC.lie(p, 0.0, fc, nod, yaw, tilt, hands, up, **kw)

    # an umbrella, held at P; the stick runs along `ax`, the crook points to `to`
    def stick(k, P, ax, o, to=(1, 0, 0), spin=0.0):
        z = V3(ax).normalized()
        x = V3(to)
        x = (x - z * x.dot(z)).normalized()
        R = Matrix((x, z.cross(x), z)).transposed().to_4x4()
        X = tr(V3(P)) @ R @ tr((0, 0, 0.745))
        g[k].set(X, o, spin)
        return X

    def him(x, y, a, z, right=None, left=None, face=None, **kw):
        """right/left = (umbrella, place of the grip, axis, open, crook, knuckles)."""
        p, H_, X = g["him"], [None, None], [None, None]
        for i, q in enumerate((right, left)):
            if q:
                k, P, ax, o, to, out = q
                X[i] = stick(k, P, ax, o, to)
                H_[i] = TG.fist(i, P, V3(ax), V3(out), p.k)
        fc = dict(lids=0.0, smile=0.32, jaw=0.0, gaze=(0, 0))
        fc.update(face or {})
        return kid(p, x, y, a, z, hands=H_, signs=("fist" if right else "hang", "fist" if left else "hang"), face=fc, **kw), X

    def over(o, k="g1", sway=0.0):
        """He holds one of them open over me; the other one hangs from his left hand."""
        x, y, z = BED
        P = V3((-0.045, 0.985, 1.425))
        ax = V3((0.17 + 0.02 * sway, 0.30, 0.94))
        return him(x, y, PI, z, right=(k, P, ax, o, (0.8, -0.6, 0), (0.45, 0.85, 0.1)), left=("g2" if k == "g1" else "g1", (-0.365, 0.665, 1.185), (-0.06, -0.74, -0.67), 0.0, (0, 0.6, -0.8), (-0.25, 0.4, -0.88)),
                   nod=0.16, head=-0.30, face=dict(smile=0.35))

    def both(x, y, a, z, lift=0.0, **kw):
        """Both of them rolled up, one in each fist, like candles."""
        k = g["him"].k
        Mk = tr((x, y, z)) @ rot(a, 4, "Z") @ rot(kw.get("lean", 0.0), 4, "X") @ Matrix.Scale(k, 4)
        A_, B_ = Mk @ V3((-0.215, -0.300, 0.985 + lift)), Mk @ V3((0.215, -0.300, 0.985 + lift))
        R = rot(a, 3, "Z")
        return him(x, y, a, z, right=("g1", A_, R @ V3((-0.10, -0.05, 1)), 0.0, R @ V3((0.3, -1, 0)), R @ V3((0.1, -1, 0.1))), left=("g2", B_, R @ V3((0.10, -0.05, 1)), 0.0, R @ V3((-0.3, -1, 0)), R @ V3((-0.1, -1, 0.1))), **kw)

    def glow(o, X, e=7.0, col=(1.0, 0.92, 0.80)):
        """What the picture throws down on me."""
        m["_pics"].default_value = 0.10 + 1.05 * o
        q = X @ V3((0, 0, -0.30))
        F(2, q, X @ V3((0.05, 0.02, -1.4)), 0.75, e * o, col)

    # whoever sits at our table
    SY, TX = M.SITY, M.TBL

    def eat(q=None, fed=0.0, eaten=0.0, nod=0.05, head=0.0, jaw=0.0, smile=0.35):
        """q: the fork, 0 at the plate, 1 at the mouth; None: hands on the table."""
        p = g["eat"]
        L = grip((KX + 0.175, -0.735, 0.655), (-0.35, -0.90, -0.10), (0.05, -0.08, -1))
        if q is None:
            R, sg = grip((KX - 0.175, -0.735, 0.655), (0.35, -0.90, -0.10), (-0.05, -0.08, -1)), "rest"
        else:
            A_, B_ = k_(-0.010, TX[1] + 0.330, TX[2] + 0.026), k_(0.0, SY - 0.094, 0.952)
            c = A_.lerp(B_, q) + V3((0.0, -0.035, 0.03)) * S(PI * q)
            d = V3((-0.62, 0.20, 0.72)).lerp(V3((-0.66, -0.70, -0.10)), q).normalized()
            up = (V3((0, 0, 1)) - d * d.z).normalized()
            X = Matrix((d.cross(up), d, up)).transposed().to_4x4()
            g["kit"].fork.matrix_world = tr(c) @ X
            G = c + d * 0.128
            R, sg = TG.fist(0, G, -d, (G - k_(-0.120, SY, 0.80)), p.k), "fist"
        g["kit"].set(True, eaten)
        g["kit"].on3.o.hide_render = fed < 0.5
        return kid(p, KX, SY, 0.0, hands=(R, L), signs=(sg, "rest"), how="sit", nod=nod, head=head, face=dict(lids=0.0, smile=smile, jaw=jaw))

    def bite(a, per=1.5):
        """One mouthful after another: (where the fork is, are there peas on it, jaw)."""
        s = ((t - a) % per) / per
        q = ease(s, 0.10, 0.42) - ease(s, 0.56, 0.86)
        return q, 1.0 if 0.04 < s < 0.50 else 0.0, 0.42 * ease(s, 0.26, 0.40) * (1 - ease(s, 0.48, 0.58)) + 0.10 * max(0.0, S(16 * s)) * (s > 0.60)

    def mom(x, y, a, face=None, hands=(None, None), curls=((0.25, 0.28, 0.33, 0.40), 0.25), **kw):
        p = g["mom"]
        Mk = tr((x, y, 0)) @ rot(a, 4, "Z")
        fc = dict(lids=1 - blink(2.1), smile=0.5, jaw=0.0, gaze=(0, 0))
        fc.update(face or {})
        for h in p.g.hands:
            h.set(*curls)
        p.pose(Mk, fc, hands=tuple(None if q is None else hand(Mk, *q) for q in hands), **kw)
        return Mk

    def pup(x, y, a, how="stand", z=0.0, **k):
        g["pup"].pose(tr((x, y, z)) @ rot(a, 4, "Z"), how, k=1.12, breath=S(5.0 * t), **k)
    WAG = 0.75 * S(17 * t)
    hero, wide = (0.0, 0.0, 1.0), 1.0

    # ================================================================ every night
    if w == "hook":
        attic(0.35, 0.62)
        s = t - (T("opens1") - 0.42)
        o = 0.0 if s < 0 else ease(s, 0.0, 0.34) * (1 + 0.05 * math.exp(-5 * s) * S(16 * s)) if s < 1.6 else 1.0
        o = min(1.0, max(0.0, o))
        Mk, X = over(o, "g1", S(1.1 * t))
        glow(o, X[0], 8.0)
        lie(dict(gaze=(-0.1, 0.5), smile=0.12 + 0.35 * o), 0.42, -0.25 + 0.10 * o)
        F(0, (1.35, -1.25, 1.55), (-0.1, 1.0, 1.1), 0.9, 15, COLD)
        F(1, (-1.35, -0.9, 1.35), (-0.2, 0.8, 1.3), 0.7, 9, MOON)
        hero, wide = (0.0, 1.05, 1.30), 0.6
    elif w == "peek":
        attic(0.25, 0.62)
        Mk, X = over(1.0, "g1")
        g["g1"].set(X[0], 1.0, 0.25 * u)
        k = 0.5 + 0.5 * S(1.9 * t)
        glow(1.0, X[0], 9.0, (1.0, 0.80 + 0.14 * k, 0.55 + 0.42 * k))
        lie(dict(gaze=(-0.05 - 0.25 * S(1.3 * t), 0.6), smile=0.55, lids=1.06 - blink(1.2)), 0.42, -0.12)
        F(0, (1.0, 0.6, 1.7), (0.24, 1.68, 0.95), 0.6, 4.5, COLD)
        hero, wide = (0.24, 1.60, 0.96), 0.9
    elif w == "socks":
        light((0.010, 0.016, 0.040), (0.050, 0.075, 0.130), 0.0, (1, 1, 1), (0, 0, -1), 0.10, 0.60)
        per = 0.56
        s = (t - t0) / per + 0.35
        n, q = int(s), s - int(s)
        ft = []
        for j, sd in ((0, -1), (1, 1)):
            mv = n % 2 == j
            i0 = n if mv else n + 1                             # the tread it leaves, or the one it stands on
            a_, b_ = M.tread(i0), M.tread(i0 + 2 if mv else i0)
            e = ease(q, 0.05, 0.80) if mv else 0.0
            p = a_.lerp(b_, e)
            p.z = a_.z + (b_.z - a_.z) * ease(q, 0.02, 0.55) * (1 if mv else 0) + (0.085 * S(PI * e) if mv else 0.0)
            ft.append((p + V3((sd * 0.078, -0.060, 0.002)), 0.42 * S(PI * min(1.0, e * 1.2)) if mv else 0.0))
        c = (ft[0][0] + ft[1][0]) * 0.5
        g["soc"].set(ft, V3((SX, c.y + 0.05, c.z + 0.335)))
        F(0, r_(-0.36, -0.9, 2.1), r_(0, 1.0, 0.7), 0.5, 13, (1.0, 0.76, 0.50))
        F(1, r_(0.34, 2.6, 3.4), r_(0, 1.0, 0.9), 0.5, 9, MOON)
        F(2, r_(0.30, -0.5, 0.75), c, 0.4, 2.2, (1.0, 0.84, 0.66))
        hero, wide = c, 0.7
    elif w == "two":
        d = ease(t, t0 + 0.05, t0 + 0.75)
        attic(0.55, 0.62, door=d)
        q = ease(t, t0 + 0.55, t1 + 0.3)
        x, y = 0.80 - 0.05 * q, -2.72 + 0.62 * q
        k = g["him"].k
        step = 0.55 * q
        him(x, y, PI + 0.10, 0.012 * abs(S(PI * step / 0.31)), right=("g1", V3((x + 0.158, y + 0.20, 0.735)), (0.13, -0.60, 0.79), 0.0, (0, 1, 0.3), (0.0, 1, 0.1)), left=("g2", V3((x - 0.158, y + 0.20, 0.735)), (-0.13, -0.60, 0.79), 0.0, (0, 1, 0.3), (0.0, 1, 0.1)),
            step=step, nod=0.06, face=dict(smile=0.38))
        lie(dict(gaze=(0, -0.2)), 0.30, 0.0)
        F(0, (0.9, -3.55, 2.2), (0.8, -2.2, 0.8), 0.6, 26 * d, WARM)
        F(1, (0.2, -0.3, 2.0), (0.8, -2.3, 0.9), 0.7, 13, PALE)
        F(2, (-1.3, -0.8, 1.4), (0.7, -2.0, 0.8), 0.7, 7, MOON)
        hero, wide = (x, y + 0.1, 0.9), 0.7

    # ================================================================ one is full, one is empty
    elif w in ("pics", "into", "fly"):
        attic(0.45, 0.62)
        a = T("full1") - 0.46 if w == "pics" else -9
        s = t - a
        o = 0.0 if s < 0 else min(1.0, ease(s, 0.0, 0.40) * (1 + 0.05 * math.exp(-5 * s) * S(16 * s))) if s < 1.6 else 1.0
        Mk, X = over(o, "g1", S(1.1 * t))
        sp = 0.0 if w == "pics" else 0.42 * u if w == "into" else -0.30
        g["g1"].set(X[0], o, sp)
        glow(o, X[0], 6.0)
        m["_pics"].default_value = 0.05 + 0.80 * o
        F(0, (0.9, 0.2, 1.5), (-0.1, 1.0, 1.9), 0.8, 8, COLD)
        hero, wide = X[0] @ V3((0, 0, -0.2)), 0.5
    elif w in ("empty", "down"):
        attic(0.75, 0.70, moon=1.6)
        if w == "empty":
            s = t - (T("empty1") - 0.62)
            o = 0.0 if s < 0 else min(1.0, ease(s, 0.0, 0.42) * (1 + 0.05 * math.exp(-5 * s) * S(16 * s))) if s < 1.6 else 1.0
            q = 0.0
        else:
            o, q = 1.0, ease(t, T("closed1") + 0.10, t1 - 0.25)
        x, y, z = BED
        P = V3((-0.045, 0.985, 1.425)).lerp(V3((0.10, 1.42, 0.60)), q)
        ax = V3((0.17, 0.30, 0.94)).lerp(V3((0.10, 0.22, 0.97)), q)
        him(x, y, PI, z, right=("g2", P, ax, o, (0.8, -0.6, 0), (0.45, 0.85, 0.1)) if q < 0.12 else None, left=("g1", (-0.365, 0.665, 1.185), (-0.06, -0.74, -0.67), 0.0, (0, 0.6, -0.8), (-0.25, 0.4, -0.88)), nod=0.16, head=-0.30)
        if q >= 0.12:
            stick("g2", P, ax, o, (0.8, -0.6, 0))
        F(0, (1.0, 0.4, 1.5), (0.0, 1.0, 2.5), 0.9, 12 * (1 - q), COLD)
        F(1, (-1.2, 1.8, 1.3), (0.2, 1.1, 2.4), 0.7, 9 * (1 - q), PALE)
        hero, wide = P + ax.normalized() * 0.5, 0.5
    elif w in ("asks", "k1"):
        attic(0.55, 0.60)
        s = ease(t, t0, t0 + 1.5) if w == "asks" else 1.0
        both(-0.24, 0.80, PI - 0.22, 0.60, lift=0.03 * S(1.3 * t), lean=0.06 + 0.13 * s, nod=0.12 + 0.08 * s, tilt=0.10 * s if w == "asks" else 0.10 + 0.10 * ease(t, T("good1") - 0.2, T("good1") + 0.4), head=0.0, face=dict(smile=0.30, jaw=0.75 * lips("k1") if w == "k1" else 0.0))
        lie(dict(gaze=(-0.3, 0.2)), 0.40, -0.3)
        F(0, (0.75, 1.75, 1.75), (-0.22, 0.9, 1.55), 0.6, 7.5, PALE)
        F(1, (-1.15, 1.15, 1.35), (-0.24, 0.85, 1.5), 0.5, 7, MOON)
        F(2, (0.1, -0.3, 2.1), (-0.2, 0.8, 1.6), 0.5, 7, COLD)
        hero, wide = (-0.20, 0.93, 1.60), 0.9
    elif w == "yes":
        attic(0.80, 0.62)
        s = t - (T("yes1") - 0.10)
        n_ = 0.20 * S(PI * min(1.0, max(0.0, s) / 0.62) * 2) ** 2 if 0 < s < 0.62 else 0.0
        a = ease(t, T("yes1") + 0.75, T("yes1") + 1.05)
        lie(dict(gaze=(-0.12 + 0.75 * a, 0.12 - 0.10 * a), smile=0.70 - 0.45 * a, lids=1.05 - blink(2.3), jaw=0.25 * ease(t, T("yes1") - 0.05, T("yes1") + 0.05) * (1 - ease(t, T("yes1") + 0.18, T("yes1") + 0.34))), 0.40 + n_, -0.22, 0.05)
        both(-0.24, 0.80, PI - 0.22, 0.60, lean=0.19, nod=0.2)
        F(0, (-0.75, 0.85, 1.65), (0.24, 1.7, 0.95), 0.6, 8.0, PALE)
        F(1, (1.2, 0.9, 1.4), (0.24, 1.7, 0.95), 0.6, 6, MOON)
        hero, wide = (0.24, 1.62, 0.97), 0.9
    elif w == "jug":
        attic(0.60, 0.62)
        q = ease(t, T("held1") - 0.35, T("held1") + 0.40)
        X = V3((0.050, 1.170, 1.12 + 0.215 * q)) + V3((0.004 * S(2.1 * t), 0, 0.004 * S(1.7 * t)))
        both(-0.24, 0.80, PI - 0.22, 0.60, lean=0.17, nod=0.10, tilt=0.12)
        h = g["arm"].h
        F_, n = V3((0.52, 0.34, 0.78)), V3((0.62, 0.40, -0.68))
        wr = GM.pinch(h, X + V3((-0.030, -0.006, -0.030)), F_.normalized(), n.normalized(), 0.007, (0.95, 1.05, 1.12))
        g["arm"].place(h.root.matrix_world.copy(), V3((-0.10, 0.92, 0.98 + 0.10 * q)), (-0.3, -0.4, -0.8), 0.25)
        a = 0.35 * S(1.6 * t)
        d = (cam - X).normalized()
        g["shard"].matrix_world = tr(X) @ rot(math.atan2(d.x, -d.y) * -1 + 0.22 + a, 4, "Z") @ rot(-0.12, 4, "X") @ rot(0.25, 4, "Y") @ Matrix.Scale(1.15, 4)
        s = (t - T("jug1")) / 0.55
        if 0 < s < 1:
            g["glint"].set(X + d * 0.03 + V3((0.030, 0, 0.030)), cam, 0.060 * S(PI * s), 0.6 * s)
        F(0, (0.80, 1.80, 1.75), X, 0.4, 4.2, PALE)
        F(1, (-0.9, 1.6, 1.5), (-0.1, 1.0, 1.4), 0.5, 5, MOON)
        F(2, (0.1, 0.2, 2.0), X, 0.4, 5, COLD)
        hero, wide = X, 0.9

    # ================================================================ a week goes by without me
    elif w == "friday":
        kitchen("day", 0.30)
        s = t - (T("friday") - 0.50)
        n_ = 0 if s < 0 else min(4, int(s / 0.12) + 1)
        g["cal"].set(tr(k_(1.63, 0.846, 1.38)), n_, [s - 0.12 * i for i in range(4)])
        g["kit"].set(True, 0.0)
        g["kit"].jug.set()
        F(0, k_(-0.4, -1.6, 2.2), k_(1.6, 0.9, 1.35), 1.0, 42, PALE)
        F(1, k_(2.2, -1.2, 1.9), k_(1.6, 0.9, 1.35), 0.8, 14, SKY)
        hero, wide = k_(1.62, 0.84, 1.38), 0.8
    elif w in ("every", "peas"):
        kitchen("day", 0.26)
        if w == "every":
            eat(None, 0, 0.0, nod=0.02, head=0.0, smile=0.48)
            mom(KX - 0.72, -0.30, 0.62, dict(gaze=(0.2, -0.2), smile=0.55), hands=(((-0.115, -0.265, 1.120), (0.90, -0.20, 0.10), (0.10, 0.98, -0.1)), ((0.115, -0.300, 1.105), (-0.90, -0.20, 0.10), (-0.10, 0.98, -0.1))), nod=0.16, hint=(0.75, 0.45, -0.60))
        else:
            s = ease(t, t0 - 0.10, t0 + 0.42)
            eat(s, 1.0 if t < t0 + 0.62 else 0.0, 0.35, nod=0.05, jaw=0.45 * ease(t, t0 + 0.12, t0 + 0.38) * (1 - ease(t, t0 + 0.55, t0 + 0.72)), smile=0.30)
        F(0, k_(1.2, -2.6, 2.2), k_(-0.1, -0.6, 0.7), 1.2, 46, PALE)
        F(1, k_(-2.0, -2.0, 2.0), k_(-0.2, -0.6, 0.7), 1.0, 26, WARM)
        F(2, k_(-0.14, 1.45, 1.75), k_(0, -0.4, 0.9), 0.5, 12, SKY)
        hero, wide = k_(0.0, -0.56, 0.90), 0.6
    elif w in ("thank", "mom"):
        kitchen("day", 0.26)
        g["kit"].set(True, 1.0)
        p = g["eat"]
        if w == "thank":
            b = ease(t, T("thank1") - 0.10, T("thank1") + 0.30) * (1 - ease(t, T("thank1") + 0.65, T("thank1") + 1.05))
            fold = (((-0.115, -0.262, 1.075), (0.90, -0.20, 0.10), (0.10, 0.98, -0.1)), ((0.115, -0.300, 1.060), (-0.90, -0.20, 0.10), (-0.10, 0.98, -0.1)))
            kid(p, KX - 0.46, 0.20, PI / 2 - 0.35, hands=fold, signs=("hang", "hang"), lean=0.20 * b, nod=0.02 + 0.34 * b, face=dict(lids=0.0, smile=0.45, jaw=0.30 * (0 < t - T("thank1") < 0.55) * abs(S(11 * (t - T("thank1"))))))
            mom(KX + 0.52, 0.26, -PI / 2 + 0.35, dict(gaze=(0, -0.45), smile=0.62, nod=0.24))
            hero = k_(-0.3, 0.2, 1.0)
        else:                                                   # she is so happy; and nobody looks at me
            q = ease(t, T("nicest") - 0.35, T("nicest") + 0.15)
            up = lambda s: ((s * 0.060, -0.300, 1.085 + 0.050 * q), (-s * 0.42, -0.30, 0.86), (-s * 0.86, 0.10, -0.38))    # noqa: E731
            mom(KX + 0.22, -0.02, 0.05, dict(gaze=(0.0, 0.0), smile=0.55 + 0.20 * q, jaw=0.10 * q, tilt=0.12 * q, lids=1.0 - 0.45 * q - blink(2.1) * (q < 0.2)), hands=(up(-1), up(1)), hint=(0.80, 0.10, -0.60), curls=((0.75, 0.80, 0.86, 0.92), 0.35))
            kid(p, KX - 0.50, 0.62, 0.10, hands=None, signs=("hang", "hang"), nod=0.0, face=dict(lids=0.0, smile=0.50))
            hero = k_(0.20, -0.10, 1.40)
        F(0, k_(1.0, -1.9, 2.3), k_(0.0, 0.2, 1.1), 1.1, 44, PALE)
        F(1, k_(-1.9, -1.6, 2.0), k_(-0.2, 0.3, 1.0), 0.9, 24, WARM)
        F(2, k_(-0.14, 1.45, 1.75), k_(0, 0.0, 1.1), 0.5, 10, SKY)
        wide = 0.6

    # ================================================================ so I told him everything
    elif w == "told":
        attic(0.75, 0.62)
        j = lips("c1") if t < T("every2") + 0.8 else 0.25 * max(0.0, S(13 * t)) * (t < T("opened2") - 0.55)
        a = t < T("opened2") - 0.45
        v = 0.05 * S(7.5 * t) * a
        R = grip((0.075, 1.300, 1.135 + v), (-0.10, -0.42, 0.90), (0.42, -0.86, -0.20))
        L = grip((0.420, 1.330, 1.090 - v), (0.16, -0.50, 0.85), (-0.42, -0.84, -0.22))
        lie(dict(gaze=(-0.10, 0.25), smile=-0.10, jaw=0.9 * j), 0.30, -0.06, hands=(R, L), signs=("open", "open"), up=0.42)
        n_ = 0.10 * S(PI * min(1.0, max(0.0, t - T("every2") - 0.5) / 0.9)) ** 2
        both(0.02, 0.60, PI - 0.20, 0.60, lean=0.08, nod=0.16 + n_, tilt=0.14, head=-0.02)
        F(0, (1.3, 0.2, 1.65), (0.0, 1.2, 1.2), 0.8, 13, PALE)
        F(1, (-1.35, 0.1, 1.45), (-0.2, 0.9, 1.3), 0.6, 9, MOON)
        hero, wide = (0.05, 1.20, 1.15), 0.6
    elif w == "open2":
        attic(0.45, 0.62)
        s = t - (T("opened2") - 0.12)
        o = 0.0 if s < 0 else min(1.0, ease(s, 0.0, 0.40) * (1 + 0.05 * math.exp(-5 * s) * S(16 * s))) if s < 1.6 else 1.0
        Mk, X = over(o, "g1", S(1.1 * t))
        glow(o, X[0], 10.0)
        lie(dict(gaze=(-0.1, 0.6), smile=0.10 + 0.75 * o, jaw=0.30 * o, lids=1.08), 0.38, -0.25, up=0.42 * (1 - ease(t, t0, t0 + 1.2)))
        F(0, (1.3, 0.0, 1.55), (0.0, 1.1, 1.2), 0.8, 9, COLD)
        F(1, (-1.35, -0.4, 1.35), (-0.2, 0.8, 1.3), 0.7, 8, MOON)
        hero, wide = (0.10, 1.25, 1.30), 0.6

    # ================================================================ the best day of my life
    elif w == "best":                                           # out of our door, down the path, in my pyjamas
        s = (t - t0) / (t1 - t0)
        y = -0.9 - 3.1 * ease(t, t0 - 0.5, t1 + 0.4)
        k = g["me"].k
        st_ = -(y + 0.9)
        P_ = o_(-0.10, y, 0.045 * abs(S(PI * st_ / 0.62)))
        kid(g["me"], P_.x, P_.y, A5 - PI / 2, P_.z, hands=(((-0.300, -0.170, 1.330 + 0.05 * S(9 * t)), (-0.42, -0.15, 0.90), (0.15, -0.98, 0.0)), ((0.300, -0.170, 1.330 - 0.05 * S(9 * t)), (0.42, -0.15, 0.90), (-0.15, -0.98, 0.0))), signs=("open", "open"),
            step=st_ * 1.05, head=0.25 * S(1.8 * u), nod=-0.12, hint=(0.70, 0.25, -0.70), face=dict(smile=0.92, jaw=0.35, lids=1.05 - blink(0.9), gaze=(0.3 * S(1.8 * u), -0.1)))
        day(0.02)
        F(0, o_(1.6, -7.0, 2.6), o_(-0.1, -2.0, 1.0), 1.6, 105, PALE)
        F(1, o_(-3.2, -5.0, 2.4), o_(-0.1, -2.0, 1.0), 1.4, 60, SKY)
        hero, wide = P_ + V3((0, 0, 1.0)), 0.5
        del s, k
    elif w == "whole":                                          # and on the sill: Mom's blue jug, in one piece
        day(0.02)
        J = o_(0.92, -0.30, 0.0)
        X = g["day"].sill.copy()
        g["jug"].set(X)
        J = X.translation
        P_ = o_(0.40, -0.92, 0.0)
        a = A5 - PI / 2 + PI - 0.75
        tip = J + V3((0, 0, 0.10))
        d = (tip - (P_ + V3((0, 0, 0.98)))).normalized()
        q = ease(t, t0 - 0.2, t0 + 0.55)
        wr = tip - d * (0.215 + 0.10 * (1 - q))
        kid(g["me"], P_.x, P_.y, a, 0.0, hands=(None, B.grip(wr, d, V3((0.0, 0.0, -1.0)) - d * -d.z)), signs=("rest", "point"), nod=0.05, head=0.0, face=dict(smile=0.80, jaw=0.22, lids=1.08 - blink(1.7), gaze=(0.0, 0.0)))
        s = (t - T("jug2") - 0.10) / 0.55
        if 0 < s < 1:
            dd = (cam - J).normalized()
            g["glint"].set(J + dd * 0.11 + V3((0, 0, 0.17)), cam, 0.085 * S(PI * s), 0.6 * s)
        F(0, o_(2.6, -2.6, 2.2), J, 0.9, 40, PALE)
        F(1, o_(-0.8, -2.6, 2.0), P_ + V3((0, 0, 0.9)), 0.9, 26, SKY)
        hero, wide = J.lerp(P_, 0.3) + V3((0, 0, 0.1)), 0.8
        hero = J
    elif w == "school":
        sg = 0.30 * math.exp(-0.9 * u) * S(5.2 * u)
        day(0.02, sign=sg)
        P_ = c_(-0.95, -2.25, 0.0)
        s = t - (T("school1") + 0.62)
        h_ = 0.26 * max(0.0, S(PI * s / 0.46)) if 0 < s < 0.46 else 0.22 * max(0.0, S(PI * (s - 0.52) / 0.44)) if 0.52 < s < 0.96 else 0.0
        k = ease(s, -0.18, 0.10)
        arm_ = lambda sd: ((sd * (0.30 - 0.06 * k), -0.10, 1.10 + 0.42 * k), (sd * 0.25, -0.12, 0.96), (-sd * 0.2, -0.95, 0.1))    # noqa: E731
        kid(g["me"], P_.x, P_.y, A9 - PI / 2 + 0.42, h_, hands=(arm_(-1), arm_(1)), signs=("open", "open"), hint=(0.70, 0.25, -0.70), nod=-0.10, face=dict(smile=0.95, jaw=0.55 * k, lids=1.0 - 0.35 * k))
        F(0, c_(2.2, -5.6, 2.6), c_(-0.4, -1.2, 1.2), 1.4, 95, PALE)
        F(1, c_(-3.4, -4.4, 2.4), c_(-0.6, -1.6, 1.2), 1.2, 52, SKY)
        hero, wide = c_(-0.3, -0.6, 1.5), 0.5
    elif w in ("dog", "looked"):
        day(0.02)
        if w == "dog":                                          # he gallops up, and I am down on my knees
            q = ease(t, t0 - 0.35, T("dog1") + 0.05)
            ph = 13.0 * (t - t0)
            x, y = -5.6 + 2.62 * q, -4.55 - 0.50 * q
            b = 1 - ease(t, T("dog1") - 0.10, T("dog1") + 0.12)
            hop = 0.10 * max(0.0, S(ph)) * b
            a = math.atan2(-2.35 - x, -(-5.10 - y)) if q < 0.97 else math.atan2(0.62, 0.05)
            pup(WX + x, y, a, "stand", hop, to=("sit", 0.0), head=(0.0, -0.25 - 0.1 * S(ph) * b, 0.10 * S(5 * t) * (1 - b)), ears=0.9 * b + 0.3, tail=(1.15, WAG), jaw=0.45, lids=1.0,
                fore=((-0.060, -0.130 - 0.10 * S(ph) * b, 0.024 + 0.05 * max(0.0, C(ph)) * b), (0.060, -0.130 - 0.10 * S(ph + 0.5) * b, 0.024 + 0.05 * max(0.0, C(ph + 0.5)) * b)),
                hind=((-0.062, 0.175 + 0.10 * S(ph) * b, 0.024 + 0.05 * max(0.0, -C(ph)) * b), (0.062, 0.175 + 0.10 * S(ph + 0.5) * b, 0.024 + 0.05 * max(0.0, -C(ph + 0.5)) * b)))
            e = ease(t, T("dog1") - 0.45, T("dog1") + 0.20)
            Hd = V3((WX + x + 0.26 * S(a), y - 0.26 * C(a), 0.53))
            R_h, L_h = Hd + V3((0.045, -0.155, -0.02)), Hd + V3((0.045, 0.155, -0.02))
            ps = (WX - 2.35, -5.10)
            aim = -PI / 2 + 0.10
            open_ = [((sd * 0.330, -0.330, 1.080), (sd * 0.30, -0.80, 0.52), (-sd * 0.70, 0.10, 0.70)) for sd in (-1, 1)]
            Mk = tr((*ps, -0.248 * g["me"].k)) @ rot(aim, 4, "Z") @ rot(0.12, 4, "X") @ Matrix.Scale(g["me"].k, 4)
            own = [hand(Mk, *z) for z in open_]
            tgt = [B.grip(R_h, V3((-0.86, 0.25, 0.42)).normalized(), V3((0.10, 0.95, 0.25)).normalized()), B.grip(L_h, V3((-0.86, -0.25, 0.42)).normalized(), V3((0.10, -0.95, 0.25)).normalized())]
            H_ = tuple(A.lerp(Z, e) for A, Z in zip(own, tgt)) if e < 1 else tuple(tgt)
            kid(g["me"], *ps, aim, 0.0, hands=H_, signs=("open", "open"), lean=0.12, how="kneel", nod=0.18 * e, face=dict(smile=1.0, jaw=0.50 + 0.15 * S(9 * t) * e, lids=1.0 - 0.55 * e, gaze=(0.0, -0.1)))
            F(0, w_(0.2, -2.6, 2.4), w_(-2.4, -5.0, 0.7), 1.3, 78, PALE)
            F(1, w_(-1.0, -7.6, 2.2), w_(-2.6, -5.0, 0.7), 1.2, 48, SKY)
            hero, wide = w_(-2.62, -5.0, 0.72), 0.7
        else:                                                   # then I looked up
            q = ease(t, T("looked") - 0.12, T("looked") + 0.55)
            pup(WX - 3.02, -5.05, PI / 2 - 0.35, "sit", 0.0, head=(0.35 * (1 - q), -0.30 - 0.35 * q, 0.10), ears=0.4 + 0.5 * q, tail=(0.4, 0.25 * WAG * (1 - q)), jaw=0.10 * (1 - q))
            kid(g["me"], WX - 2.36, -5.0, 0.42, 0.0, hands=(None, None), nod=0.30 - 0.86 * q, head=0.0, face=dict(smile=0.75 - 0.75 * q, jaw=0.05 + 0.28 * q, lids=1.0 + 0.14 * q - blink(0.6) * (1 - q), gaze=(0.0, 0.55 * q)))
            F(0, w_(-0.6, -5.6, 1.0), w_(-2.36, -5.0, 1.0), 1.0, 26, PALE)
            F(1, w_(-3.8, -6.8, 2.4), w_(-2.4, -5.0, 1.0), 1.2, 34, SKY)
            hero, wide = w_(-2.36, -5.05, 1.08), 0.8

    # ================================================================ the sky has eight lines in it
    elif w in ("sky", "middle"):
        q = ease(t, T("eight1") - 0.10, T("eight1") + 0.55) if w == "sky" else 1.0
        day(0.0, 0.85, 0.85 - 0.55 * q)
        hero, wide = w_(0, 0, 16.0), 0.5
    elif w == "handle":
        day(0.02)
        kid(g["me"], WX - 2.36, -5.0, PI - 0.55, 0.0, hands=(None, None), nod=-0.42, face=dict(smile=0.0, jaw=0.3, lids=1.12, gaze=(0, 0.5)))
        pup(WX - 3.02, -5.05, PI - 0.5, "sit", 0.0, head=(0.0, -0.6, 0.0), ears=0.8, tail=(0.4, 0.0))
        F(0, w_(4.0, 6.5, 6.5), w_(-0.4, -1.5, 3.0), 3.0, 420, PALE)
        hero, wide = w_(-0.6, -2.0, 4.0), 0.4

    # ================================================================ three weeks, and nobody closed it
    elif w in ("rim", "rim2"):
        day(0.05, 0.60)
        br = S(2 * PI * (t - T("f1")) / 4.2)
        g["big"].set((WX - 1.5, 176.0, -14.0), br)
        F(3, (WX - 60, 92.0, 78.0), (WX, 172, -8), 40.0, 210000, (0.62, 0.74, 1.0))
        if w == "rim":
            q = ease(t, t0 - 0.4, t1 + 0.6)
            y = 21.4 + 2.6 * q
            kid(g["me"], WX - 0.12, y, PI, 0.0, step=2.6 * q, nod=-0.06, face=dict(smile=0.0))
            pup(WX - 0.86, y - 0.55, PI, "stand", 0.02 * abs(S(9 * t)), tail=(0.5, 0.3 * WAG), ears=0.3,
                fore=((-0.060, -0.130 - 0.05 * S(9 * t), 0.024), (0.060, -0.130 + 0.05 * S(9 * t), 0.024)), hind=((-0.062, 0.175 + 0.05 * S(9 * t), 0.024), (0.062, 0.175 - 0.05 * S(9 * t), 0.024)))
            hero = w_(-0.12, y, 1.0)
        else:
            kid(g["me"], WX - 0.12, 24.85, PI, 0.0, hands=(((-0.150, -0.150, 0.86), (0.1, -0.5, -0.85), (0.9, 0.2, 0.1)), None), nod=-0.04, tilt=0.06 * ease(t, T("ever1"), T("ever1") + 0.8), face=dict(smile=0.0))
            pup(WX - 0.62, 24.60, PI + 0.1, "sit", 0.0, head=(0.0, -0.20, 0.10), ears=0.5, tail=(0.3, 0.0))
            hero = w_(-0.12, 24.9, 1.1)
        F(0, w_(2.4, 17.5, 3.2), w_(-0.2, 24.5, 0.8), 1.8, 150, (1.0, 0.93, 0.82))
        F(1, w_(-1.8, 27.8, 2.2), w_(-0.2, 24.6, 1.0), 1.0, 34, MOON)
        wide = 0.4

    # ================================================================ and at home, somebody is eating my peas
    elif w in ("home", "sox"):
        kitchen("night", 0.42)
        if w == "home":
            q, fed, j = bite(T("home1") - 0.55)
            eat(q, fed, 0.35 + 0.30 * ease(t, t0, t1), nod=0.06, jaw=j, smile=0.42)
            k = 0.0
        else:
            j = lips("f2")
            eat(None, 0, 1.0, nod=0.02 + 0.16 * ease(t, T("saying") + 0.20, T("saying") + 0.45), head=0.0, jaw=0.85 * j, smile=0.62)
            k = ease(t, T("saying") + 0.40, T("saying") + 1.05)
        F(0, k_(0.0, -1.10, 2.25), k_(0, -1.0, 0.6), 0.40, 24, WARM)
        F(1, k_(1.6, -2.4, 1.5), k_(0, -0.5, 0.9), 0.8, 10 * (1 - 0.4 * k), PALE)
        F(2, k_(0.9, -1.9, 0.55), k_(0, -0.75, 0.15), 0.4, 6.5 * k, (1.0, 0.86, 0.70))
        hero, wide = (k_(0.0, -0.56, 0.92), 0.8) if k < 0.5 else (k_(0.0, -0.78, 0.16), 0.8)
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * 1.5 / wide
    d.focus_distance = focus(st, f)


def movers(st):
    import bpy
    import gamp as M
    import belfry as BE
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    ok = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    fam = lambda q: ok(M.fam(q))    # noqa: E731
    return dict(me=ok(g["me"].objs()), him=ok(g["him"].objs()), eat=ok(g["eat"].objs()), mom=ok(BE.objs_(g["mom"])), pup=ok(g["pup"].objs()) if hasattr(g["pup"], "objs") else fam(g["pup"].root), u1=ok(g["g1"].obs), u2=ok(g["g2"].obs),
                fork=fam(g["kit"].fork), arm=fam(g["arm"].h.root) + [g["arm"].o], shard=fam(g["shard"])), ("fill", "gm_peas", "gm_on3", "gm_cloth", "gm_night", "gib", "gm_bpl", "gm_grass", "gm_tuft", "gm_pics", "sa_glint")

CAPS = []
RIDE = []
BLACK = []
PAIRS = (("me", "him"), ("me", "u1"), ("me", "u2"), ("him", "u1"), ("him", "u2"), ("me", "pup"), ("mom", "eat"), ("me", "shard"))

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.5, fadein=0.01, **k):
    """The lullaby on a celesta, bars 0..7 of 1.8 s."""
    return ("tune102", at, to, vol, dict(loop=False, start=0.02 + 1.8 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.9, fadein=0.05, **k):
    """The lullaby from in there, bars 0..3 of 3.6 s."""
    return ("low102", at, to, vol, dict(loop=False, start=0.02 + 3.6 * bar, fade=fade, fadein=fadein, **k))


ATTIC = lambda a, b, v=0.20, start=0.0, **k: ("attic102", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
NOON = lambda a, b, v=0.22, start=0.0, **k: ("noon102", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
HUGE = lambda a, b, v=0.30, start=0.0, **k: ("giant102", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
FRIDGE = lambda a, b, v=0.12, start=0.0, **k: ("kitch102", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
STEP = ("sock102", "sockb102")

MIX = [
    # somebody opens an umbrella over my bed
    ATTIC("0", "b1-0.25", 0.22, 1.0), one("pop102", "opens1-0.42", 1.6, 0.80, 0.0), tune("opens1+0.10", "b1-0.15", 0.24, 0, 0.5), one("glow102", "opens1-0.05", 2.3, 0.26, 0.05), one("glow102", "hope-0.30", 2.3, 0.20, 0.05),
    # up the stairs, in his socks
    ATTIC("b1-0.25", "two1-0.60", 0.18, 4.0), *[one(STEP[i % 2], f"b1{-0.25 + 0.56 * (i + 0.80) - 0.196:+.3f}", 0.58, 0.62, 0.04) for i in range(7)], low("b1-0.10", "b2-0.30", 0.17, 0, 0.5),
    one("creak99", "two1-0.52", 0.9, 0.24, 0.05), ATTIC("two1-0.60", "b3-0.20", 0.18, 7.0), *[one(STEP[i % 2], f"two1{-0.05 + 0.52 * i:+.3f}", 0.58, 0.44, 0.04) for i in range(3)],
    # one is full of pictures
    one("pop102", "full1-0.46", 1.6, 0.78, 0.0), one("glow102", "full1-0.10", 2.3, 0.26, 0.05), tune("full1+0.05", "b3-0.10", 0.24, 0, 0.5), one("glow102", "dream1-0.20", 1.4, 0.18, 0.05),
    # the other one is empty
    ATTIC("b3-0.20", "b4-0.20", 0.24, 2.0), one("pop102", "empty1-0.62", 1.6, 0.74, 0.0, rate=0.90), low("empty1-0.10", "k1-0.20", 0.18, 2, 0.6), one("bed_creak", "asks1-0.30", 1.4, 0.18, 0.05),
    # I said yes; and he had a piece of the blue jug
    ATTIC("b4-0.20", "b5-0.20", 0.20, 5.0), one("shard102", "held1-0.10", 1.5, 0.46, 0.0), one("shard102", "jug1+0.05", 1.5, 0.60, 0.0, rate=1.12), low("held1-0.30", "b5-0.10", 0.15, 1, 0.5),
    # I closed my eyes, and it was Friday
    ATTIC("b5-0.20", "friday-0.62", 0.22, 8.0), one("fold102", "closed1+0.10", 2.1, 0.80, 0.0, fade=0.3), *[one("leaf102", f"friday{-0.50 + 0.12 * i:+.2f}", 0.5, 0.56 + 0.05 * i, 0.02, rate=1.0 + 0.05 * i) for i in range(4)],
    # my nicest week
    FRIDGE("friday-0.62", "c1-0.30", 0.12, 1.0), tune("b6-0.10", "c1-0.30", 0.17, 4, 0.5, lp=2600), one("peas102", "peas1-0.35", 1.2, 0.50, 0.0), one("wool_coat", "thank1-0.10", 0.9, 0.16, 0.0),
    # so I told him everything
    ATTIC("c1-0.30", "d1-0.25", 0.20, 0.5), low("c1-0.10", "opened2-0.20", 0.15, 0, 0.3), one("pop102", "opened2-0.12", 1.6, 0.85, 0.0), one("glow102", "opened2+0.15", 2.4, 0.32, 0.05), tune("opened2+0.30", "d1-0.20", 0.24, 0, 0.3),
    # the best day of my life
    NOON("d1-0.25", "looked-0.05", 0.26, 0.2), ("day102", "d1-0.20", "e1-0.30", 0.30, dict(loop=False, start=0.02, fade=0.35, fadein=0.02)), one("glint100", "jug2+0.10", 1.4, 0.40, 0.05), one("sign102", "school1-0.20", 2.0, 0.42, 0.0),
    one("dog102", "dog1-0.92", 2.4, 0.56, 0.0, fade=0.4), one("yip102", "dog1-0.30", 0.7, 0.50, 0.0),
    # then I looked up
    NOON("looked-0.05", "e2-0.20", 0.24, 2.4, lp=900), one("lines102", "eight1-0.10", 4.4, 0.50, 0.0, fade=1.0), one("hook102", "handle1+0.02", 3.6, 0.95, 0.0, fade=1.2), NOON("e2-0.20", "f1-0.25", 0.12, 5.0, lp=500),
    # three weeks
    HUGE("f1-0.60", "f2-0.25", 0.50, 0.9), low("f1-0.05", "f2-0.30", 0.18, 2, 0.5),
    # and at home, somebody is eating my peas
    FRIDGE("f2-0.25", "tip-0.62", 0.13, 1.0), one("peas102", "home1-0.55", 1.2, 0.40, 0.0), one("peas102", "home1+0.93", 1.2, 0.46, 0.0), tune("f2-0.10", "tip-0.10", 0.15, 6, 0.3, lp=2400), ATTIC("tip-0.62", "end", 0.22, 0.0),
]
SOUND = dict(drone=[("0", 0.06), ("b1", 0.09), ("b2", 0.05), ("b3", 0.09), ("k1", 0.11), ("b4", 0.08), ("b5", 0.12), ("friday-0.62", 0.03), ("c1-0.30", 0.08), ("opened2", 0.04), ("d1-0.25", 0.0), ("looked", 0.05), ("sky1", 0.09), ("e2", 0.13), ("f1", 0.10), ("f2-0.25", 0.05), ("end", 0.06)],
             booms=[("empty1-0.35", 0.18), ("held1-0.05", 0.18), ("closed2+0.05", 0.22), ("handle1+0.04", 0.34), ("saying+0.95", 0.26)], heart=[], sting=[])
EP = dict(
    slug="ribs", look="parapluie", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[],
    gap=0.66,
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="Every night, somebody opens an umbrella over my bed. ... I hope it's the one with pictures.", pre=0.40, post=0.55, marks={"night1": "night", "opens1": "opens", "bed1": "bed", "hope": "hope", "pics1": "pictures"}),
        dict(id="b1", text="He comes up the stairs in his socks. ... And he always brings two.", post=0.45, marks={"stairs1": "stairs", "socks": "socks", "two1": "two"}),
        dict(id="b2", text="One is full of pictures. ... Whatever's in there, that's your dream.", post=0.45, marks={"full1": "full", "whatever": "Whatever's", "dream1": "dream"}),
        dict(id="b3", text="The other one is empty. ... But first, he asks you something.", post=0.55, marks={"other1": "other", "empty1": "empty", "asks1": "asks"}),
        dict(id="k1", voice="umb102", text="Were you good today?", post=0.60, marks={"good1": "good"}),
        dict(id="b4", text="On Monday, I said yes. ... And he held up a piece of Mom's blue jug.", post=0.65, marks={"monday": "Monday", "yes1": "yes", "held1": "held", "jug1": "jug"}),
        dict(id="b5", text="I closed my eyes. ... And it was Friday.", post=0.55, marks={"closed1": "closed", "friday": "Friday"}),
        dict(id="b6", text="Everybody said I'd been there. ... I'd eaten my peas. I'd said thank you. ... Mom said it was her nicest week ever.", post=0.60,
             marks={"everybody": "Everybody", "peas1": "peas", "thank1": "thank", "mom2": "Mom", "nicest": "nicest"}),
        dict(id="c1", text="So that night, I told him everything. ... And he opened the one with the pictures.", post=0.70, marks={"told": "told", "every2": "everything", "opened2": "opened", "pics2": "pictures"}),
        dict(id="d1", text="The next day was the best day of my life. ... The jug wasn't broken. School was closed. ... And we had a dog.", post=0.75,
             marks={"next1": "next", "best1": "best", "jug2": "jug", "school1": "School", "dog1": "dog"}),
        dict(id="e1", text="Then I looked up. ... The sky has eight lines in it. ... And they all meet in the middle.", post=0.60, marks={"looked": "looked", "sky1": "sky", "eight1": "eight", "meet1": "meet", "middle1": "middle"}),
        dict(id="e2", text="And it has a handle.", post=0.95, marks={"handle1": "handle"}),
        dict(id="f1", text="I've been here for three weeks now. ... I don't think he ever closed it.", post=0.65, marks={"three1": "three", "ever1": "ever", "closed2": "closed"}),
        dict(id="f2", text="And at home, somebody's eating my peas. ... And saying thank you.", post=0.95, marks={"home1": "home", "peas2": "peas", "saying": "saying"}),
        dict(id="tip", hold=0.08),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

"""Nightmare Minutes EP94, told: the babysitter and the whisper on the phone, in an A-frame cabin in the snow. No gore, nobody is touched, nobody is hurt.
Rule for the pictures: yellow belongs to the real children (the telephone, its cord, their pyjamas). Grey belongs to the two in their beds."""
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
    return (p, y + 360 if y < -60 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            k = ease(t, a, b)
            return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return keys[-1][1]


SHOTS = (("0", "a1-0.25", "hook"), ("a1-0.25", "know-0.25", "sitter"), ("know-0.25", "checked1-0.30", "cabin"), ("checked1-0.30", "a2-0.22", "headup"), ("a2-0.22", "blankets-0.25", "both"), ("blankets-0.25", "snoring-0.20", "ears"),
         ("snoring-0.20", "b1-0.30", "snore"), ("b1-0.30", "k2-0.22", "nine"), ("k2-0.22", "b2-0.22", "ear"), ("b2-0.22", "hung-0.28", "twice"), ("hung-0.28", "b3-0.25", "hung"), ("b3-0.25", "traced-0.30", "dial"), ("traced-0.30", "o1-0.25", "trace"),
         ("o1-0.25", "b4-0.22", "inside"), ("b4-0.22", "always-0.15", "course"), ("always-0.15", "b5-0.22", "always"), ("b5-0.22", "cord-0.30", "other"), ("cord-0.30", "closet-0.15", "cord"), ("closet-0.15", "k3-0.25", "closet"),
         ("k3-0.25", "c1-0.12", "third"), ("c1-0.12", "k4-0.30", "shout"), ("k4-0.30", "c2-0.22", "faces"), ("c2-0.22", "k5-0.25", "our"), ("k5-0.25", "somebody-0.22", "kids"), ("somebody-0.22", "still-0.10", "slats"),
         ("still-0.10", "still+0.95", "behind"), ("still+0.95", "d1-0.20", "rise"), ("d1-0.20", "went-0.20", "wage"), ("went-0.20", "d2-0.25", "stairs"), ("d2-0.25", "window-0.25", "empty"), ("window-0.25", "prints-0.60", "window"), ("prints-0.60", "front-0.25", "roof"),
         ("front-0.25", "e1-0.30", "front"), ("e1-0.30", "cocoa-0.25", "fine"), ("cocoa-0.25", "why-0.25", "cocoa"), ("why-0.25", "k6-0.25", "couch"), ("k6-0.25", "f1-0.35", "kept"), ("f1-0.35", "opened-0.25", "eleven"),
         ("opened-0.25", "parents-0.25", "opened"), ("parents-0.25", "f2-0.22", "parents"), ("f2-0.22", "scarves-0.20", "hats"), ("scarves-0.20", "word-0.90", "scarves"), ("word-0.90", "f3-0.25", "word"),
         ("f3-0.25", "into-0.22", "up"), ("into-0.22", "pulled-0.22", "beds"), ("pulled-0.22", "g1-0.35", "pulled"), ("g1-0.35", "m1-0.35", "ring"), ("m1-0.35", "late-0.10", "mom"), ("late-0.10", "end", "last"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b) or w == "last":
            return w, T(a), T(b)


ME = (-0.37, -0.44, math.pi)                                    # where I stand at the telephone
FIRST = ((-0.62, 1.30, 1.40), (-0.55, -0.50, 1.25), 43)         # the first picture, and the last one
OVER = ((-0.84, 0.16, 4.40), (-0.85, -2.62, 3.10), 25)          # the two of them, from above the railing


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="checked"))
    A = dict(
        hook=[("0", *FIRST), ("child1-0.62", (-0.62, 1.26, 1.40), (-0.55, -0.50, 1.26), 44), ("child1+0.55", *OVER), ("1", (-0.84, 0.02, 4.38), (-0.85, -2.62, 3.11), 26)],
        sitter=[("0", (0.62, 3.62, 1.62), (-0.80, 0.95, 1.18), 30), ("1", (0.52, 3.42, 1.58), (-0.80, 0.95, 1.12), 31)],
        cabin=[("0", (3.0, 20.5, 1.9), (0.0, 0.0, 3.35), 40), ("1", (2.7, 18.8, 1.85), (0.0, 0.0, 3.35), 41)],
        headup=[("0", (0.42, -2.35, 3.02), (1.12, 0.10, 2.98), 30), ("1", (0.44, -2.42, 3.05), (1.10, 0.10, 3.02), 31)],
        both=[("0", (-0.85, -0.40, 4.42), (-0.85, -2.90, 3.10), 24), ("1", (-0.85, -0.55, 4.34), (-0.85, -2.92, 3.13), 25)],
        ears=[("0", (0.32, -2.42, 3.92), (-0.26, -3.30, 3.34), 36), ("1", (0.26, -2.50, 3.86), (-0.27, -3.32, 3.35), 38)],
        snore=[("0", (-1.02, -0.92, 3.62), (-1.42, -2.35, 3.24), 32), ("1", (-1.06, -1.00, 3.58), (-1.43, -2.35, 3.25), 33)],
        nine=[("0", (-0.70, 0.72, 1.62), (-0.86, -0.92, 1.80), 38), ("1", (-0.72, 0.60, 1.60), (-0.85, -0.92, 1.78), 39)],
        ear=[("0", (-0.86, 0.62, 1.40), (-0.42, -0.48, 1.45), 50), ("1", (-0.82, 0.52, 1.38), (-0.41, -0.48, 1.46), 53)],
        twice=[("0", (0.10, 0.92, 1.42), (-0.42, -0.50, 1.40), 46), ("1", (0.06, 0.82, 1.42), (-0.42, -0.50, 1.41), 48)],
        hung=[("0", (-1.02, -0.12, 1.52), (-0.84, -0.92, 1.47), 38), ("1", (-1.00, -0.16, 1.50), (-0.84, -0.92, 1.46), 40)],
        dial=[("0", (-0.94, -0.46, 1.47), (-0.87, -0.98, 1.37), 34), ("1", (-0.93, -0.48, 1.46), (-0.87, -0.98, 1.37), 36)],
        trace=[("0", (-1.55, 1.15, 1.30), (-0.52, -0.55, 1.22), 34), ("1", (-1.42, 1.02, 1.30), (-0.52, -0.55, 1.24), 35)],
        inside=[("0", (-0.30, 4.30, 1.75), (-0.62, -0.95, 2.22), 25), ("1", (-0.36, 3.50, 1.80), (-0.64, -0.95, 2.32), 26)],
        course=[("0", (-0.06, 0.95, 1.48), (-0.40, -0.50, 1.42), 46), ("1", (-0.10, 0.86, 1.48), (-0.40, -0.50, 1.43), 48)],
        always=[("0", (-0.40, 0.52, 1.48), (-0.385, -0.50, 1.45), 48), ("1", (-0.40, 0.44, 1.48), (-0.385, -0.50, 1.46), 51)],
        other=[("0", (0.60, -2.12, 3.62), (0.33, -1.14, 2.96), 38), ("1", (0.64, -2.08, 3.56), (0.36, -1.14, 2.93), 40)],
        cord=[("0", (0.62, -1.10, 3.72), (0.60, -2.05, 2.62), 30), ("1", (0.74, -2.05, 3.52), (1.00, -3.65, 2.86), 30)],
        closet=[("0", (0.62, -1.95, 3.22), (1.09, -3.75, 3.22), 28), ("1", (0.68, -2.25, 3.22), (1.09, -3.75, 3.24), 29)],
        third=[("0", (-0.66, 0.40, 0.98), (-0.42, -0.62, 1.60), 34), ("1", (-0.64, 0.34, 0.96), (-0.42, -0.62, 1.62), 35)],
        shout=[("0", (0.22, 0.66, 1.36), (-0.42, -0.48, 1.40), 46), ("1", (0.18, 0.58, 1.36), (-0.42, -0.48, 1.41), 48)],
        faces=[("0", (-0.44, 0.92, 1.44), (-0.385, -0.50, 1.43), 44), ("1", (-0.42, 0.52, 1.45), (-0.385, -0.50, 1.45), 50)],
        our=[("0", (-0.41, 0.34, 1.46), (-0.38, -0.50, 1.46), 54), ("1", (-0.41, 0.28, 1.46), (-0.38, -0.50, 1.46), 57)],
        kids=[("0", (1.00, -2.72, 3.62), (1.10, -4.10, 3.50), 42), ("1", (1.01, -2.84, 3.62), (1.10, -4.10, 3.51), 44)],
        slats=[("0", (0.84, -3.60, 3.60), (-0.50, -3.34, 3.24), 30), ("1", (0.72, -3.58, 3.58), (-0.50, -3.34, 3.25), 31)],
        behind=[("0", (-0.52, 2.30, 1.95), (-0.76, -1.40, 2.62), 28), ("1", (-0.54, 2.12, 2.00), (-0.76, -1.40, 2.72), 29)],
        rise=[("0", (-0.86, -0.62, 3.82), (-0.85, -2.90, 3.42), 24), ("1", (-0.86, -0.74, 3.80), (-0.85, -2.90, 3.46), 25)],
        wage=[("0", (-0.05, 0.86, 1.45), (-0.40, -0.45, 1.41), 44), ("1", (-0.08, 0.76, 1.45), (-0.40, -0.45, 1.42), 46)],
        stairs=[("0", (0.92, -1.42, 3.72), (1.12, 0.95, 1.98), 40), ("1", (0.92, -1.52, 3.92), (1.12, 0.35, 2.58), 40)],
        empty=[("0", (-0.80, -0.38, 4.30), (-0.86, -2.85, 3.05), 24), ("1", (-0.76, -0.55, 4.24), (-0.95, -2.85, 3.12), 25)],
        window=[("0", (-0.10, -1.55, 3.42), (-2.05, -2.75, 3.62), 28), ("1", (-0.45, -1.78, 3.44), (-2.05, -2.75, 3.64), 30)],
        roof=[("0", (-7.6, -4.6, 6.4), (-2.45, -2.68, 3.55), 34), ("prints+0.10", (-7.7, -4.2, 6.2), (-2.75, -2.68, 3.05), 33), ("1", (-8.3, -0.6, 5.2), (-4.55, -1.6, 0.10), 30)],
        front=[("0", (-3.2, 12.6, 3.6), (-1.6, 6.2, 0.25), 30), ("1", (-0.6, 13.0, 3.1), (1.35, 5.4, 0.75), 32)],
        fine=[("0", (0.98, -2.10, 3.52), (1.10, -4.05, 3.36), 34), ("1", (1.00, -2.22, 3.50), (1.10, -4.05, 3.38), 36)],
        cocoa=[("0", (-0.10, 2.92, 0.98), (-0.86, 2.24, 0.44), 38), ("1", (-0.18, 2.84, 0.94), (-0.86, 2.24, 0.45), 40)],
        couch=[("0", (-0.76, 3.98, 1.24), (-0.84, 1.10, 0.98), 29), ("1", (-0.78, 3.80, 1.22), (-0.84, 1.10, 0.98), 30)],
        kept=[("0", (-0.52, 2.22, 0.98), (-0.13, 1.20, 0.95), 44), ("1", (-0.50, 2.12, 0.98), (-0.13, 1.20, 0.96), 47)],
        eleven=[("0", (-0.74, 0.45, 1.80), (-0.86, -0.92, 2.10), 46), ("1", (-0.76, 0.32, 1.80), (-0.86, -0.92, 2.14), 49)],
        opened=[("0", (0.72, 1.85, 1.36), (1.86, 4.62, 1.16), 27), ("1", (0.78, 1.98, 1.36), (1.86, 4.62, 1.18), 28)],
        parents=[("0", (-2.35, 0.15, 1.58), (0.75, 3.25, 1.05), 26), ("1", (-2.28, 0.22, 1.56), (0.80, 3.25, 1.06), 27)],
        hats=[("0", (0.82, 1.98, 1.44), (1.78, 3.66, 1.58), 36), ("1", (0.88, 2.08, 1.44), (1.78, 3.66, 1.59), 38)],
        scarves=[("0", (1.16, 2.36, 1.50), (1.73, 3.42, 1.46), 46), ("1", (1.24, 2.50, 1.50), (1.73, 3.42, 1.48), 50)],
        word=[("0", (2.28, 4.22, 1.58), (-0.42, 1.42, 1.06), 30), ("1", (2.16, 4.12, 1.56), (-0.40, 1.42, 1.07), 31)],
        up=[("0", (-0.45, 2.60, 1.05), (1.12, 0.55, 2.10), 27), ("1", (-0.42, 2.52, 1.10), (1.12, 0.05, 2.75), 28)],
        beds=[("0", (-0.85, -0.30, 4.20), (-0.85, -2.70, 3.10), 24), ("1", (-0.85, -0.42, 4.16), (-0.85, -2.72, 3.12), 25)],
        pulled=[("0", (-0.85, -0.40, 4.42), (-0.85, -2.90, 3.10), 24), ("1", (-0.85, -0.55, 4.34), (-0.85, -2.92, 3.13), 25)],
        ring=[("0", (-0.78, 4.10, 1.42), (-0.85, 0.10, 1.62), 25), ("1", (-0.78, 3.95, 1.42), (-0.85, 0.10, 1.66), 26)],
        mom=[("0", (-0.12, 1.02, 1.42), (-0.44, -0.50, 1.41), 42), ("1", (-0.20, 0.90, 1.42), (-0.44, -0.50, 1.42), 44)],
        last=[("0", (-0.84, -0.04, 4.36), (-0.85, -2.62, 3.12), 26), ("have4+0.55", *OVER), ("m1_e+0.05", (-0.62, 1.32, 1.40), (-0.55, -0.50, 1.25), 43), ("1", *FIRST)],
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
    import numpy as np
    import aframe as M
    import allee as AL
    import birch as BI
    import nstage
    from mathutils import Matrix, Vector as V3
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
    st.got = {}

    def cots():
        return [M.Cot(m, 0), M.Cot(m, 1)]

    def cocoa():
        return [M.mug_(m, f"mug{i}") for i in range(3)]
    st.make = dict(
        house=lambda: M.House(m, sc), cots=cots, tel=lambda: M.Phone(m, "tel"), tel2=lambda: M.Phone(m, "ext", False), clock=lambda: M.Clock(m), stand=lambda: M.Stand(m), me=lambda: M.me_(m), sis=lambda: M.sis_(m), bro=lambda: M.bro_(m),
        dad=lambda: M.Grey(m, "dad94", 1.02), mum=lambda: M.Grey(m, "mum94", 0.93), mugs=cocoa, tracks=lambda: M.Tracks(m), torch=lambda: AL.Torch(sc, m), snow=lambda: M.BA.Flocks("af_flk", 420, m["af_flake"], 0.013, 6), steam=lambda: M.E.Puffs("af_stm", 9, True), puddle=lambda: M.Puddle(m))
    st.trail = M.trail()
    st.rng = np.random.default_rng(12).random((420, 3))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.0))
    st.says = {k: BI.words("checked", (k,)) for k in ("b2", "c1", "c2", "k5", "k6")}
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


WARM, ICE, FIRE = (1.0, 0.76, 0.52), (0.55, 0.72, 1.0), (1.0, 0.46, 0.18)
LOFT = ("both", "ears", "snore", "other", "cord", "closet", "empty", "window", "fine", "beds", "pulled", "headup", "stairs", "rise")
PHONE = ("hook", "ear", "twice", "trace", "inside", "course", "always", "third", "shout", "faces", "our", "behind", "wage", "mom", "last")
SEATS = dict(sis=(-0.13, 1.225), me=(-0.85, 1.175), bro=(-1.56, 1.250))


def animate(st, f):
    import bpy
    import aframe as M
    import birch as BI
    import boto as BT
    import numpy as np
    import tangren as TG
    from mathutils import Matrix, Vector as V3
    PI, S, C = math.pi, math.sin, math.cos
    tr, rot = Matrix.Translation, Matrix.Rotation
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = V3(f["cam"].translation)
    P = lambda *q: V3(q)    # noqa: E731
    sc = st.sc

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            calm()
        return st.got[k]
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    away = dict(house=lambda q: q.set(), cots=lambda q: [c.set(True, 1.0, 0.0) for c in q], tel=lambda q: q.set(), tel2=lambda q: q.set(), clock=lambda q: q.set(), stand=lambda q: q.set(), me=lambda q: q.hide(), sis=lambda q: q.hide(), bro=lambda q: q.hide(),
                dad=lambda q: q.hide(), mum=lambda q: q.hide(), mugs=lambda q: [setattr(c, "matrix_world", M.FAR) for c in q], tracks=lambda q: q.set(), torch=lambda q: q.set(), snow=lambda q: q.set(), steam=lambda q: q.hide(), puddle=lambda q: q.set())
    for k in ("house", "cots", "stand"):                        # the furniture is always there, whichever machine draws the picture
        need(k)
    for k, q in st.got.items():
        away[k](q)
    st.got["house"].bowl.matrix_world = tr((-0.62, 2.24, 0.402))
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.3) - 1.6) / 0.085)    # noqa: E731
    lips = lambda k: BI.talk(st.says[k], t)    # noqa: E731
    AT = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    H_ = need("house")

    # ---- the light
    def sky(e=0.55, amb=1.0, x=0.55):
        st.sky((0.055, 0.095, 0.170), (0.010, 0.022, 0.060), 1.0), BI.mist((0.045, 0.075, 0.125))
        st.amb.default_value, sc.view_settings.exposure = amb, x
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, (0.52, 0.68, 1.0), 0.03
        st.sun.matrix_world = V3((0.55, -0.45, -0.75)).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def room(g=1.0, x=0.42, sash=0.0, door=0.0, closet=0.0, moon=1.0, fire=1.0, night=1.0, up=1.0, out=True):
        """The evening indoors. g: the round lamp; up: the soft light in the loft."""
        sky(0.30, 0.55, x)
        H_.set(True, globe=300 * g, fire=190 * fire, kit=78 * min(1, g + 0.3), night=15 * night, clo=0.0, moon=130 * moon, sash=sash, door=door, closet=closet, t=t, out=out)
        F(3, (0.1, -1.0, 5.4), (-0.9, -3.0, 3.0), 1.6, 30 * up, (0.72, 0.80, 1.0))

    # ---- things that are always there
    hour = np.interp(t, (0, T("b1") - 0.31, T("b1") - 0.30, T("k3"), T("f1") - 0.36, T("f1") - 0.35, T("end")), (8.2, 8.25, 9.0, 9.25, 9.9, 11.0, 11.2))
    need("clock").set(hour)
    ringing = [(T("b1") - 0.05, T("nine") + 1.45), (T("rang") - 0.10, T("m1") - 0.36)]
    rg = 0.0
    for a, b in ringing:
        if a < t < b and ((t - a) % 1.9) < 1.15:
            rg = t
    MP = tr(M.POST + V3((0, 0.02, 0))) @ rot(PI, 4, "Z")

    def tel(hand=None, dial=0.0, ring=0.0, sag=0.30):
        need("tel").set(MP, hand, dial, sag, ring)

    # ---- how a telephone is held to an ear
    def ear(p, Mk, i, off=0.0, lift=0.0):
        """The handset at the right (0) or left (1) ear of p, who has just been posed: (matrix of the handset, matrix of the hand). off: metres away from the head."""
        sd = (-1, 1)[i]
        hd = p.h.head.matrix_world
        hd = tr(hd.translation) @ hd.to_3x3().normalized().to_4x4()
        k = max(0.86, p.k)
        a, b = hd @ (V3((sd * 0.104, 0.026, 0.006 + lift)) * k), hd @ (V3((sd * 0.066, -0.128, -0.064 + lift * 0.4)) * k)
        o = (hd.to_3x3() @ V3((sd * 1.0, -0.25, 0)))
        a, b = a + o * off, b + o * off
        x = (b - a).normalized()
        z = o - x * o.dot(x)
        z.normalize()
        y = z.cross(x)
        X = tr((a + b) / 2 + z * 0.012) @ Matrix((x, y, z)).transposed().to_4x4()
        g = X @ V3((-0.004, 0, 0.040))
        n_ = -z                                                 # the palm looks at the head
        F_ = (-x).cross(n_) * (1 if i else -1) * -1
        F_ = F_ if F_.z > 0 else -F_
        return X, M.B.grip(tuple(g - F_ * 0.066 * p.k - n_ * 0.024 * p.k), tuple(F_), tuple(n_))

    def world(Mk, k, p, f_, n):
        return TG.world(Mk, k, p, f_, n)
    HANG = lambda Mk, k, i: world(Mk, k, ((-1, 1)[i] * 0.262, -0.03, 0.80), ((-1, 1)[i] * -0.05, -0.12, -0.99), ((-1, 1)[i] * -0.98, 0.05, -0.05))    # noqa: E731

    def kid(k, x, y, a, z=0.0, sit=False, face=None, signs=("hang", "hang"), hands=None, on_ear=None, off=0.0, lift=0.0, hint=(0.55, 0.45, -0.60), **kw):
        """Me or one of the two children. on_ear: which hand holds the telephone (0 right, 1 left): returns (who, frame, handset)."""
        p = need(k)
        go = p.sit if sit else p.stand
        zz = p.off if sit else 0.0
        Mk = AT(x, y, a, z + zz)
        hs = list(hands(Mk, p.k)) if hands else [HANG(Mk, p.k, 0), HANG(Mk, p.k, 1)]
        if sit:
            kw.setdefault("z", z)
        else:
            kw["z"] = z
        X = None
        for i in (0, 1):
            p.g.hands[i].sign("fist" if on_ear == i else signs[i])
        if on_ear is not None:
            go(x, y, a, hands=tuple(hs), hint=hint, face=face, **kw)
            X, hs[on_ear] = ear(p, Mk, on_ear, off, lift)
        go(x, y, a, hands=tuple(hs), hint=hint, face=face, **kw)
        return p, Mk, X

    # ---- the two in the beds
    br = [S(2 * PI * t / 3.1), S(2 * PI * t / 3.1 + 2.1)]
    snore = [max(0.0, q) ** 0.7 * 1.0 - max(0.0, -q) * 0.7 for q in br]

    def lumps(boots=False, hats=True, still=0.0, sit=0.0, top=1.46, clutch=False):
        """Two children asleep. Or so one thinks."""
        L = need("cots")
        for i, k in ((0, "dad"), (1, "mum")):
            tp = top if not isinstance(top, tuple) else top[i]
            L[i].set(True, 1.0, snore[i] * (1 - still), tp, sit if not isinstance(sit, tuple) else sit[i], False, 0.30 if boots and i == 0 else 0.02)
            if hats and not sit:
                q = need(k)
                M0 = L[i].lie(q.k)
                hs = [None, None]
                if clutch:                                      # they pull the blanket up themselves
                    for j, sd in ((0, -1), (1, 1)):
                        e_ = L[i].at + V3((-sd * 0.135, -tp + 0.004, L[i].MT + 0.275))
                        hs[j] = M.B.grip(tuple(e_ + V3((sd * 0.02, 0.060, -0.030))), (0.0, -0.96, 0.24), (0.0, 0.24, 0.96))
                        q.g.hands[j].set((0.95, 1.00, 1.05, 1.10), 0.5)
                else:
                    for j, sd in ((0, -1), (1, 1)):
                        hs[j] = world(M0, q.k, (sd * 0.170, -0.02, 0.80), (0.0, -0.06, -1.0), (-sd, 0.05, 0.0))
                q.set(M0, hands=tuple(hs), ends=False, hint=(0.95, 0.35, -0.95) if clutch else (0.85, 0.20, -0.45), nod=0.36 + 0.02 * snore[i], feet=((-0.075, 0.0, 0.0, 0.30), (0.075, 0.0, 0.0, 0.22)))

    def walkers(sd_, sm_, still=1.0):
        """They come in by the door and go to the stairs: metres walked, his and hers."""
        for k, s, lane in (("dad", sd_, 0.0), ("mum", sm_, 1.0)):
            q = need(k)
            way = [V3(p_) for p_ in ((1.92 + 0.10 * lane, 5.60, 0), (1.90, 4.60, 0), (1.80 + 0.06 * lane, 3.70, 0), (1.40, 3.05, 0), (1.14, 2.75, 0), (M.STX, 2.30, 0))]
            l = [0.0]
            for a, b in zip(way, way[1:]):
                l.append(l[-1] + (b - a).length)
            s = max(0.0, min(l[-1] - 0.002, s))
            j = max(i for i in range(len(l) - 1) if l[i] <= s)
            r_ = (s - l[j]) / (l[j + 1] - l[j])
            p = way[j].lerp(way[j + 1], r_)
            da = [(b - a).normalized() for a, b in zip(way, way[1:])]
            d = da[j].lerp(da[min(len(da) - 1, j + 1)], ease(r_, 0.5, 1.0) * 0.5)
            d = da[max(0, j - 1)].lerp(d, 0.5 + 0.5 * ease(r_, 0.0, 0.5))
            a = math.atan2(d.x, -d.y)
            kw = BT.stride(s + 0.3 * lane, q.k, 0.92, 0.5) if still < 0.5 else dict(feet=((-0.085, 0, 0, 0), (0.085, 0.02, 0, 0)))
            z = M.GZ * (1 - ease(-p.y, -5.2, -4.9))
            q.set(AT(p.x, p.y, a, z), **kw)
        return need("dad"), need("mum")

    def climb(q, s, lane=0.0):
        """Up the stairs: s in steps."""
        ft = []
        for j in (0, 1):
            v = (s + j) / 2
            c = math.floor(v)
            fr = v - c
            i_ = 2 * c - j + 2 * ease(fr, 0.42, 0.98)
            ft.append((i_, 0.10 * S(PI * max(0, min(1, (fr - 0.42) / 0.56))) if fr > 0.42 else 0.0, fr))
        mi = (ft[0][0] + ft[1][0]) / 2
        yb, zb = M.STY - (mi - 0.5) * M.RUN, max(0.0, M.RISE * mi)
        feet = []
        for j, (i_, up_, fr) in enumerate(ft):
            zz = M.RISE * (2 * math.floor((s + j) / 2) - j + 2 * ease(fr, 0.42, 0.74))
            y_ = M.STY - (i_ - 0.5) * M.RUN
            feet.append(((-0.085, 0.085)[j], (y_ - yb) / q.k, (max(0.0, zz) - zb + up_ * 0.6 + 0.012) / q.k, 0.0))
        q.set(AT(M.STX + lane, yb, 0.0, zb), drop=0.055, lean=0.12, feet=tuple(feet), hands=(("swing", 0.08 * S(PI * s)), ("swing", -0.08 * S(PI * s))))

    def flakes(c, half, wind=(0.5, -0.1, -0.9), many=420):
        c, h, v = np.array(c), np.array(half), np.array(wind)
        p = (st.rng + v[None] * t * (0.75 + 0.5 * st.rng[:, :1]) / (2 * h[None])) % 1.0
        p = c + (p * 2 - 1) * h
        if many < 420:
            p[many:] = -500
        need("snow").set(p)

    def prints(m0=1e9):
        L = [(a, b) for s, a, b in st.trail if s < m0]
        need("tracks").set(L)

    def mugs(L):
        for q, M_ in zip(need("mugs"), L):
            q.matrix_world = M_

    def steam(at, k=1.0):
        q = need("steam")
        for i in range(9):
            a = (t * 0.45 + i / 9) % 1.0
            q.set(i, P(at[0] + 0.03 * S(5 * a + i), at[1] + 0.02 * C(4 * a + 2 * i), at[2] + 0.02 + 0.20 * a), cam, 0.030 + 0.075 * a, 0.16 * k * S(PI * a), (0.75, 0.70, 0.62), 0.0)

    hero, wide = P(0, 0, 1), 6.0
    calmf = dict(lids=1.0 - blink(), smile=0.05)

    # ================================================================ at the telephone
    if w in PHONE:
        loft = w in ("hook", "last", "inside", "behind")
        room(1.0, 0.42, up=1.0 if loft else 0.5)
        X, sag = None, 0.30
        g, fc, nod, hd, tl, off, lift = (0.0, 0.0), dict(lids=1.0 - blink(), smile=0.0), 0.0, 0.0, 0.0, 0.0, 0.0
        right = None
        if w in ("hook", "last"):
            if w == "hook":
                k = ease(t, T("child1") - 0.45, T("child1") - 0.05)
            else:
                k = 0.0
            fc.update(gaze=(3 - 3 * k, 2 + 12 * k), smile=0.0)
            nod, hd = -0.02 - 0.16 * k, 0.10
        elif w == "ear":
            k = ease(t, T("have2") + 1.05, T("have2") + 1.5)
            fc.update(gaze=(10 - 14 * k, 4 + 12 * k), lids=0.96 + 0.06 * k - blink(), smile=-0.05)
            nod, hd = -0.10 * k, 0.12 - 0.10 * k
        elif w == "twice":
            fc.update(gaze=(-5, 2), lids=0.78 - blink(0.6), jaw=lips("b2"), smile=-0.10)
            nod, hd = 0.03 + 0.05 * S(PI * ease(t, T("twice"), T("twice") + 0.4)), -0.22
            right = "two"
        elif w == "trace":
            fc.update(gaze=(6 * S(0.8 * u), 6), lids=0.80 - blink(), smile=-0.05)
            nod, hd, tl = 0.02, 0.20, 0.10
            right = "twirl"
        elif w == "inside":
            fc.update(gaze=(0, 3), smile=0.0)
            hd = 0.0
        elif w == "course":
            k = S(PI * ease(t, T("course") - 0.10, T("course") + 0.75))
            fc.update(gaze=(-4 + 6 * k, 1 + 17 * k), lids=0.70 + 0.20 * k - blink(1.0), smile=-0.12)
            nod, hd, tl = 0.04 - 0.14 * k, -0.18 + 0.10 * k, 0.06
        elif w == "always":
            fc.update(gaze=(0, 0), lids=0.74 - blink(0.9), smile=-0.10)
            hd, tl = 0.0, 0.05
        elif w == "third":
            k = ease(t, T("have3") + 0.95, T("have3") + 1.5)
            fc.update(gaze=(3, 2 - 6 * k), lids=0.92 - 0.12 * k - blink(), smile=-0.15 - 0.10 * k)
            nod, hd = 0.02 + 0.06 * k, 0.06
        elif w == "shout":
            k = ease(t, T("c1") - 0.10, T("c1") + 0.10) * (1 - ease(t, T("c1_e") + 0.05, T("c1_e") + 0.55))
            fc.update(gaze=(2, -2), lids=1.0 - 0.25 * k - blink(2.2) * (1 - k), jaw=1.5 * lips("c1"), smile=-0.30 * k - 0.05)
            nod, hd, tl = 0.10 * k + 0.03 * S(19 * t) * k, -0.12, 0.0
            right = "wave"
        elif w == "faces":
            k = ease(t, T("our1") + 0.05, T("our1") + 0.75)
            fc.update(gaze=(0, 2 * k), lids=0.80 + 0.32 * k - blink(0.35) * (1 - k), smile=-0.05 - 0.15 * k, jaw=0.10 * k)
            hd = -0.10 * (1 - k)
        elif w == "our":
            fc.update(gaze=(0, 0), lids=1.12, smile=-0.18, jaw=0.05 + lips("c2"))
        elif w == "behind":
            k = ease(t, T("still") + 0.35, T("still") + 0.75)
            fc.update(gaze=(0, 14 * k), lids=1.10, smile=-0.20, jaw=0.06)
            nod = -0.20 * k
        elif w == "wage":
            fc.update(gaze=(0, 0), lids=0.86 - blink(1.2), smile=-0.10)
            off = 0.10 * ease(t, T("dollars") + 0.2, T("dollars") + 1.0)
            hd = -0.10
        elif w == "mom":
            k = ease(t, T("late") - 0.75, T("late") - 0.15)
            j = ease(t, T("hi") - 0.10, T("hi") + 0.4)
            fc.update(gaze=(-2 + 2 * k, 1 + 5 * k), lids=0.95 + 0.17 * k - blink(1.0) * (1 - k), smile=0.55 * j * (1 - ease(t, T("stuck") - 0.05, T("late") - 0.3)) - 0.10 * k)
            nod, hd = -0.02 - 0.04 * k, -0.14 + 0.10 * k

        def hands(Mk, k_):
            a = HANG(Mk, k_, 0)
            if right == "two":                                  # two fingers: twice
                j = ease(t, T("twice") - 0.15, T("twice") + 0.20)
                a = world(Mk, k_, (-0.262 + 0.03 * j, -0.03 - 0.23 * j, 0.80 + 0.46 * j), (-0.05 * j, -0.12, -0.99 + 1.98 * j), (0.98 * (1 - j) + 0.10 * j, 0.05 - 1.0 * j, -0.05))
            elif right == "twirl":
                a = world(Mk, k_, (0.06 + 0.02 * S(4.2 * t), -0.215 + 0.015 * C(4.2 * t), 1.015), (0.80, -0.30, 0.42 + 0.12 * S(4.2 * t)), (0.10, 0.80, 0.50))
            elif right == "wave":
                j = ease(t, T("c1") - 0.10, T("c1") + 0.15)
                a = world(Mk, k_, (-0.300, -0.20 - 0.05 * j, 0.90 + 0.30 * j + 0.03 * S(17 * t) * j), (-0.25, -0.50, 0.80), (0.60, -0.55, -0.45))
            return a, HANG(Mk, k_, 1)
        sg = {"two": "V" if t > T("twice") - 0.10 else "hang", "twirl": "point", "wave": "open"}.get(right, "hang")
        zb = 0.0
        p, Mk, X = kid("me", *ME, face=fc, signs=(sg, "hang"), hands=hands, on_ear=1, off=off, lift=lift, nod=nod, head=hd, tilt=tl, lean=0.03 if w == "shout" else 0.0)
        tel(X, sag=0.26)
        # her side of the light
        F(0, (0.95, 1.35, 2.15), (ME[0], ME[1], 1.35), 0.8, 34, WARM), F(1, (-1.7, 0.6, 1.9), (ME[0], ME[1], 1.4), 0.5, 12, (1.0, 0.62, 0.36))
        hero, wide = P(ME[0], ME[1] + 0.10, 1.45), 5.0
        if w in ("hook", "last"):
            lumps()
            g_ = ease(t, T("child1") - 0.55, T("child1") + 0.3) if w == "hook" else 1 - ease(t, T("have4") + 0.75, T("m1_e") - 0.2)
            hero, wide = P(ME[0], ME[1] + 0.10, 1.45).lerp(P(-0.85, -2.9, 3.35), g_), 5.0 + 8.0 * g_
        elif w == "inside":
            st_ = ease(t, T("inside") + 0.05, T("inside") + 0.35)
            lumps(hats=False, still=st_)
            hero, wide = P(ME[0], ME[1], 1.6), 16.0
        elif w == "behind":
            lumps(hats=False, still=ease(t, T("still"), T("still") + 0.15))
            hero, wide = P(ME[0], ME[1], 1.45), 11.0
        elif w == "third":
            lumps(hats=False)
        elif w in ("trace",):
            lumps(hats=False)
    # ================================================================ outside
    elif w in ("cabin", "roof", "front"):
        sky(0.85, 1.05, 0.70)
        H_.set(True, globe=300, fire=190, kit=78, night=15, clo=0, moon=0.0 if w != "roof" else 40, sash=1.0 if w == "roof" else 0.0, t=t)
        tel()
        lumps(hats=False) if w == "cabin" else [q.set(True, heap=True) for q in need("cots")]
        if w == "cabin":
            F(0, (3.0, 9.0, 3.0), (0.5, 4.8, 0.2), 2.5, 110, WARM)
            flakes((1.4, 13.0, 3.0), (4.5, 5.0, 4.0), (0.35, 0.0, -0.75))
            kid("me", -0.62, 0.9, PI + 0.3, face=calmf)
            hero, wide = P(0, 4.6, 2.5), 30.0
        elif w == "roof":
            prints()
            F(0, (-9.0, 1.5, 9.5), (-3.2, -2.4, 2.0), 1.5, 170, ICE)
            hero, wide = P(-3.0, -2.6, 2.6).lerp(P(-4.6, -1.6, 0.0), ease(t, T("prints"), T("roof") + 0.8)), 30.0
        else:
            prints()
            F(0, (2.6, 8.6, 3.4), (1.2, 5.6, 0.0), 1.2, 60, WARM), F(1, (-8.0, 9.5, 5.0), (-1.5, 6.6, 0.0), 1.2, 110, ICE)
            hero, wide = P(-1.4, 6.6, 0.1).lerp(P(1.8, 5.0, 0.8), ease(t, t0, t1)), 30.0
    # ================================================================ the couch
    elif w in ("sitter", "couch", "kept", "ring", "cocoa", "word"):
        room(1.0, 0.42, up=0.8)
        tel(ring=rg)
        F(0, (-0.7, 4.0, 2.5), (-0.85, 1.2, 0.9), 1.0, 30 if w == "sitter" else 19, WARM), F(1, (-2.35, 2.4, 0.9), (-0.9, 1.3, 0.8), 0.5, 7, FIRE)
        T_ = P(-0.85, 2.30, 0.402)
        if w == "sitter":
            lumps(hats=False)
            c = (t * 0.42 + 0.25) % 1.0                         # popcorn
            up_ = ease(c, 0.30, 0.55) * (1 - ease(c, 0.68, 0.95))
            BW = P(-0.85, 1.175 + 0.330, 0.700)
            H_.bowl.matrix_world = tr(BW)

            def hands(Mk, k_):
                a, b = P(-0.075, -0.330, 1.045), P(-0.045, -0.165, 1.330)
                p_ = a.lerp(b, up_) + P(-0.05 * S(PI * up_), -0.05 * S(PI * up_), 0)
                return (world(Mk, k_, tuple(p_), (0.45 + 0.25 * up_, -0.45 + 0.65 * up_, -0.75 + 1.35 * up_), (0.45, 0.55, -0.45 + 0.1 * up_)), world(Mk, k_, (0.185, -0.250, 0.955), (-0.40, -0.85, 0.12), (-0.86, 0.30, 0.25)))
            kid("me", *SEATS["me"], PI, sit=True, hands=hands, signs=("crook" if False else "hang", "hang"), hint=(0.70, 0.35, -0.55), face=dict(lids=0.86 - blink(), smile=0.05, jaw=0.25 * ease(c, 0.45, 0.55) * (1 - ease(c, 0.60, 0.72)) + 0.07 * max(0, S(12 * t)) * (1 - up_), gaze=(0, 1)), head=0.05)
            hero, wide = P(-0.85, 1.1, 1.0), 9.0
        elif w == "cocoa":
            [q.set(True, heap=True) for q in need("cots")]
            H_.bowl.matrix_world = tr((-1.13, 2.36, 0.402))
            spots = [T_ + P(0.20, -0.02, 0), T_ + P(0.02, -0.20, 0), T_ + P(-0.05, 0.10, 0)]
            dn = ease(t, T("cocoa") - 0.45, T("cocoa") + 0.12)
            q2 = spots[2] + P(0.0, -0.05, 0.16) * (1 - dn)
            mugs([tr(spots[0]) @ rot(0.4, 4, "Z"), tr(spots[1]) @ rot(-1.1, 4, "Z"), tr(q2) @ rot(2.2, 4, "Z")])
            steam(spots[0] + P(0, 0, 0.08)),
            back = ease(t, T("cocoa") + 0.45, T("cocoa") + 1.05)

            def hands(Mk, k_):                                  # my right hand puts the last one down
                g_ = q2 + P(0, 0, 0.048) + P(0.03, -0.25, 0.16) * back
                a = TG.fist(0, tuple(g_), (0, 0, 1), (0.15, 0.98, -0.10), 1.0)
                return a, HANG(Mk, k_, 1)
            kid("me", -1.02, 1.62, PI, hands=hands, signs=("mug" if False else "hang", "hang"), face=calmf, lean=0.42, hint=(0.6, 0.45, -0.6))
            need("me").g.hands[0].sign("hang", "fist", 0.45)
            hero, wide = spots[0] + P(0, 0, 0.06), 5.0
        else:
            if w != "word":
                pass
            if w == "ring":
                lumps(hats=False)
            else:
                [q.set(True, heap=True) for q in need("cots")]
            H_.bowl.matrix_world = tr((-0.62, 2.24, 0.402))
            M_ = []
            turn_ = ease(t, T("rang") + 0.05, T("rang") + 0.55) if w == "ring" else 0.0

            def mug_at(k_, dy=0.0, dz=0.0):
                x, y = SEATS[k_]
                p_ = need(k_)
                return AT(x, y, PI, p_.off) @ (P(0, -0.250 + dy, 1.015 + dz) * p_.k)

            def holding(k_, dy=0.0, dz=0.0):
                r_ = 0.046 / need(k_).k

                def hands(Mk, kk):
                    c = P(0, -0.250 + dy, 1.015 + dz) + P(0, 0, 0.045 / kk)
                    return tuple(world(Mk, kk, (c.x + sd * (r_ + 0.020), c.y + 0.066, c.z - 0.012), (sd * 0.02, -0.98, 0.10), (-sd, 0.02, 0.0)) for sd in (-1, 1))
                return hands
            sip = 0.0
            if w == "couch":
                look_ = ease(t, T("why") - 0.15, T("why") + 0.35)
                kid("me", *SEATS["me"], PI, sit=True, hands=holding("me"), hint=(0.75, 0.35, -0.50), head=-0.55 * look_, face=dict(lids=1 - blink(0.7), smile=0.05, gaze=(-6 * look_, -3), jaw=0.0), tilt=-0.04 * look_)
                sip = S(PI * ease(t, t0 - 0.2, T("why") + 1.0))
                kid("sis", *SEATS["sis"], PI, sit=True, hands=holding("sis", 0.035 * sip, 0.205 * sip), hint=(0.75, 0.35, -0.50), nod=-0.06 * sip, head=0.18 * ease(t, T("why") + 0.9, T("why") + 1.5), face=dict(lids=1 - 0.45 * sip - blink(1.9), smile=0.15, gaze=(5, 2)))
                kid("bro", *SEATS["bro"], PI, sit=True, hands=holding("bro"), hint=(0.75, 0.35, -0.50), head=-0.35, face=dict(lids=1 - blink(0.2), smile=0.35, gaze=(-5, 0)))
                M_ = [tr(mug_at("me")) @ rot(-PI / 2, 4, "Z"), tr(mug_at("sis", 0.035 * sip, 0.205 * sip)) @ rot(-0.35 * sip, 4, "X") @ rot(-PI / 2, 4, "Z"), tr(mug_at("bro")) @ rot(-PI / 2, 4, "Z")]
                hero, wide = P(-0.84, 1.2, 1.0), 7.0
            elif w == "kept":
                kid("sis", *SEATS["sis"], PI, sit=True, hands=holding("sis"), hint=(0.75, 0.35, -0.50), head=0.45, face=dict(lids=1 - blink(1.0), smile=0.10 + 0.30 * ease(t, T("k6_e"), T("k6_e") + 0.4), gaze=(6, 5), jaw=lips("k6")))
                kid("me", *SEATS["me"], PI, sit=True, hands=holding("me"), hint=(0.75, 0.35, -0.50), head=-0.50, face=dict(lids=1 - blink(0.7), smile=0.0, gaze=(-6, -3)))
                M_ = [tr(mug_at("me")) @ rot(-PI / 2, 4, "Z"), tr(mug_at("sis")) @ rot(-PI / 2, 4, "Z"), M.FAR]
                steam(mug_at("sis") + P(0, 0, 0.08), 0.8)
                hero, wide = P(-0.13, 1.28, 0.98), 4.5
            elif w == "ring":                                   # behind us it rings; above it they breathe
                for k_, s_, d_ in (("me", 1.0, 0.0), ("sis", 1.0, 0.12), ("bro", -1.0, 0.18)):
                    v = ease(t, T("rang") + 0.05 + d_, T("rang") + 0.55 + d_)
                    kid(k_, *SEATS[k_], PI, sit=True, hands=holding(k_), hint=(0.75, 0.35, -0.50), head=s_ * 0.75 * v * (1.0 if k_ != "bro" else 0.9), face=dict(lids=1.0 + 0.08 * v - blink(0.7) * (1 - v), smile=0.25 * (1 - v), gaze=(s_ * 9 * v, 2 * v)))
                    M_.append(tr(mug_at(k_)) @ rot(-PI / 2, 4, "Z"))
                hero, wide = P(-0.85, 1.2, 1.1), 14.0
            else:                                               # they go past us, and we look after them
                s_ = 2.80 + 0.42 * u
                walkers(s_, s_ - 0.80, 0.0)
                for k_, y_, g_ in (("me", 0.72, 0.0), ("sis", 0.66, 0.4), ("bro", 0.78, 0.8)):
                    yaw = -y_ - 0.22 * ease(t, t0, t1 + 0.4)
                    kid(k_, *SEATS[k_], PI, sit=True, hands=holding(k_), hint=(0.75, 0.35, -0.50), head=yaw, face=dict(lids=1.0 - blink(g_), smile=0.50 * (1 - ease(t, T("word"), T("word") + 0.8)), gaze=(-4, 4)))
                    M_.append(tr(mug_at(k_)) @ rot(-PI / 2, 4, "Z"))
                hero, wide = P(-0.6, 1.25, 1.05), 12.0
            mugs(M_)
    # ================================================================ the telephone alone
    elif w in ("nine", "hung", "dial", "eleven"):
        room(1.0, 0.42, up=0.3)
        F(0, (-0.35, 0.9, 2.3), (-0.86, -0.92, 1.5), 0.6, 19, WARM)
        hero, wide = P(-0.86, -0.84, 1.45), 4.0
        if w == "nine":
            tel(ring=rg)
        elif w == "eleven":
            tel()
            hero = P(-0.86, -0.90, 2.19)
        elif w == "hung":                                       # and I hung up
            k = ease(t, T("hung") - 0.34, T("hung") + 0.10)
            hk = MP @ need("tel").HK
            X = tr(hk.translation + V3((0.16, 0.20, 0.13)) * (1 - k) ** 1.0 + V3((0, 0.012 * (k < 1), 0))) @ hk.to_3x3().to_4x4() @ rot(0.5 * (1 - k), 4, "Y") @ rot(0.25 * (1 - k), 4, "X")
            shk = 0.004 * math.exp(-9 * max(0, t - T("hung") - 0.10)) * S(70 * t) if k >= 1 else 0.0
            X = tr((0, 0, shk)) @ X
            go = ease(t, T("hung") + 0.42, T("hung") + 0.95)

            def hands(Mk, k_):
                b = X @ V3((0, 0, 0.040)) + V3((0.05, 0.10, -0.32)) * go
                return HANG(Mk, k_, 0), TG.fist(1, tuple(b), tuple(-(X.to_3x3() @ V3((1, 0, 0)))), (0.10, -1.0, 0.10), 1.0)
            kid("me", -0.55, -0.50, PI / 2 + 0.75 - PI, hands=hands, signs=("hang", "fist"), face=calmf, head=0.3)
            need("me").g.hands[1].sign("hang", "fist", 1 - go)
            tel(X if k < 1 else X, sag=0.22)
            hero, wide = P(-0.80, -0.80, 1.48), 4.5
        else:                                                   # nought, for the operator
            a, b, c = T("operator") - 0.45, T("operator") + 0.62, T("operator") + 1.55
            d = 5.05 * ease(t, a, b) * (1 - ease(t, b + 0.08, c))
            X0 = MP @ tr((0, -0.35, -0.55))
            wh = MP @ need("tel").MD
            an = math.radians(62 + 28.5 * 9) - 5.05 * min(1.0, ease(t, a, b))
            fin = wh @ V3((0.051 * C(an), -0.010, 0.051 * S(an)))
            away_ = ease(t, b + 0.02, b + 0.40)
            fin = fin + (wh.to_3x3() @ V3((0.02, -0.075, -0.05))) * away_ + (wh.to_3x3() @ V3((0, -0.05, 0))) * (1 - ease(t, a - 0.30, a - 0.02))

            def hands(Mk, k_):
                q = V3((0.45, -0.74, 0.35)).normalized()        # which way the finger points
                n = V3((-0.45, -0.52, -0.70))
                n = (n - q * n.dot(q)).normalized()
                w_ = fin - q * 0.176 - q.cross(n) * 0.0285
                return M.B.grip(tuple(w_), tuple(q), tuple(n)), HANG(Mk, k_, 1)
            kid("me", -0.98, -0.30, 0.0, hands=hands, signs=("point", "hang"), face=calmf, head=0.0)
            tel(tr(MP.translation + V3((0.36, 0.42, 0.06))) @ rot(1.2, 4, "Y") @ rot(0.6, 4, "Z"), dial=-d, sag=0.12)
            hero, wide = P(-0.86, -0.86, 1.40), 4.5
    # ================================================================ the loft
    elif w in LOFT:
        dim = 0.55
        room(dim, 0.62, up=0.9, sash=1.0 if w in ("empty", "window", "fine") else 0.0, night=1.0)
        tel()
        if w == "headup":                                       # so I checked
            s_ = 5.9 + 2.5 * ease(t, t0 - 0.35, T("checked1") + 0.35) - 0.15 * ease(t, T("checked1") + 0.5, t1)
            y, z = M.STY - (s_ - 0.5) * M.RUN, M.RISE * s_

            def hands(Mk, k_):
                g_ = P(M.STX - 0.28, M.LY + 0.02, M.LZ + 0.03)
                return HANG(Mk, k_, 0), HANG(Mk, k_, 1)
            kid("me", M.STX, y, 0.0, z=z, hands=hands, head=0.62 * ease(t, T("checked1") - 0.05, T("checked1") + 0.45), nod=0.02, face=dict(lids=1.0 - blink(0.9), smile=0.10, gaze=(8 * ease(t, T("checked1") - 0.1, T("checked1") + 0.3), 0)))
            lumps()
            F(0, (0.2, -1.6, 4.4), (1.12, 0.2, 3.0), 0.7, 26, WARM)
            hero, wide = P(M.STX, y - 0.1, z + 1.45), 6.0
        elif w == "stairs":                                     # I went up anyway
            s_ = 2.4 + 4.4 * ease(t, t0 - 0.9, t1 + 0.5)
            y, z = M.STY - (s_ - 0.5) * M.RUN, M.RISE * s_
            bob = 0.030 * abs(S(PI * s_))

            def hands(Mk, k_):
                yy = y - 0.36
                g_ = P(M.STX + 0.40, yy, 0.92 + (M.STY + 0.02 - yy) * (M.LZ - 0.02) / (M.STY + 0.02 - M.LY) + 0.0)
                return world(Mk, k_, (-0.16, -0.34, 1.10), (0.10, -0.98, 0.18), (0.95, 0.10, -0.10)), TG.fist(1, tuple(g_), (0, -0.78, 0.62), (-0.55, -0.45, -0.60), 1.0)
            kid("me", M.STX, y, 0.0, z=z + bob, hands=hands, signs=("fist", "fist"), head=0.05, nod=-0.18, face=dict(lids=1.08, smile=-0.12, gaze=(0, 8), jaw=0.04), lean=0.05, step=0.5 * s_, hint=(0.6, 0.4, -0.6))
            [q.set(True, heap=True) for q in need("cots")]
            q = need("me")
            a = q.g.hands[0].root.matrix_world.translation
            need("torch").set(a + P(0.035, -0.10, 0.03), a + P(-0.1, -2.0, 0.9), 70, 50, True)
            F(0, (0.4, -1.5, 4.5), (M.STX, y, z + 1.2), 0.7, 30, ICE), F(1, (1.0, 2.6, 3.0), (M.STX, y, z + 1.2), 0.6, 22, WARM)
            hero, wide = P(M.STX, y - 0.1, z + 1.45), 5.0
        elif w == "rise":                                       # they stop snoring, and sit up
            a = t0 + 0.12
            lumps(hats=False, still=1.0, sit=(max(1e-4, ease(t, a, a + 1.05)), max(1e-4, ease(t, a + 0.22, a + 1.32))), top=1.62)
            hero, wide = P(-0.85, -2.8, 3.4), 11.0
        elif w in ("both", "ears", "snore"):
            lumps(boots=w == "snore")
            if w == "snore":
                need("puddle").set(tr(P(M.BEDX[0] + 0.10, M.FOOT + 0.15, M.LZ + 0.003)))
            hero, wide = {"both": (P(-0.85, -2.9, 3.35), 12.0), "ears": (P(-0.25, -3.30, 3.42), 5.0), "snore": (P(-1.35, -1.95, 3.30), 8.0)}[w]
            if w == "snore":
                F(0, (-0.6, -0.95, 4.1), (-1.4, -2.0, 3.2), 0.6, 12, WARM)
        elif w in ("other", "cord", "closet"):
            lumps(hats=False)
            need("stand").set(True)
            if w == "closet":                                   # a light in there goes out
                k = 1 - ease(t, T("closet") + 0.75, T("closet") + 0.80)
                k *= 1.0 if (t * 7.3) % 1.0 > 0.12 else 0.55
                H_.L["clo"].data.energy = 26 * k
                hero, wide = P(1.09, -3.72, 3.2), 9.0
            else:
                hero, wide = (P(0.28, -1.22, 3.06), 7.0) if w == "other" else (P(0.55, -1.75, 2.62).lerp(P(1.0, -3.5, 2.62), ease(t, t0, t1)), 9.0)
            F(0, (0.0, -1.6, 4.3), (0.6, -2.2, 2.7), 0.6, 13, WARM)
        elif w in ("empty", "window"):
            [q.set(True, heap=True) for q in need("cots")]
            need("puddle").set(tr(P(M.BEDX[0] - 0.05, M.FOOT + 0.20, M.LZ + 0.003)))
            flakes((-1.75, -2.65, 3.55), (0.75, 0.75, 0.75), (0.55, 0.05, -0.35), 150 if w == "empty" else 260)
            F(1, (-1.95, -2.68, 4.35), (-1.0, -2.4, 3.0), 0.5, 16, ICE)
            hero, wide = (P(-0.85, -2.5, 3.3), 12.0) if w == "empty" else (P(-1.9, -2.7, 3.6), 9.0)
        elif w == "fine":                                       # the closet opens
            k = ease(t, t0 - 0.05, T("fine") - 0.02)
            H_.clo.rotation_euler.z = -2.05 * k
            closet_(kid, need, world, T, t, blink, dict(lids=1.0 - 0.6 * S(PI * ease(t, T("fine") - 0.35, T("fine") + 0.25)) - blink(1.5), smile=0.25, gaze=(0, 4)), dict(lids=1.0 - 0.7 * S(PI * ease(t, T("fine") - 0.30, T("fine") + 0.40)) - blink(0.4), smile=0.45, gaze=(0, 5)), M, P, TG, tr, rot)
            [q.set(True, heap=True) for q in need("cots")]
            F(0, (0.75, -2.0, 4.1), (1.1, -4.0, 3.3), 0.6, 24, WARM)
            hero, wide = P(1.1, -4.0, 3.55), 6.0
        elif w in ("beds", "pulled"):
            L = need("cots")
            if w == "beds":                                     # coats, boots and all
                for i, k_ in ((0, "dad"), (1, "mum")):
                    q = need(k_)
                    v = ease(t, t0 - 0.35 + 0.18 * i, T("into") + 1.05 + 0.25 * i)
                    M0 = L[i].lie(q.k)
                    q.set(M0, lean=1.05 * (1 - v), feet=((-0.075, 0.0, 0.0, 0.30), (0.075, 0.0, 0.0, 0.22)), hands=(None, None))
                    L[i].set(True, heap=True)
                hero, wide = P(-0.85, -2.7, 3.35), 12.0
            else:
                v = ease(t, T("pulled") - 0.10, T("pulled") + 1.05)
                lumps(top=(0.90 + 0.56 * v, 0.90 + 0.56 * ease(t, T("pulled") + 0.02, T("pulled") + 1.20)), clutch=True, still=1 - ease(t, T("blankets2"), T("blankets2") + 1.0))
                hero, wide = P(-0.85, -2.9, 3.35), 12.0
            H_.mat_.hide_render = H_.mat_.hide_viewport = False
    # ================================================================ in the closet
    elif w in ("kids", "slats"):
        sky(0.2, 0.30, 0.72)
        H_.set(True, globe=0.0 if w == "kids" else 70, fire=0.0, kit=0.0, night=0.0 if w == "kids" else 26, clo=0.0, moon=0.0 if w == "kids" else 130, closet=0.62 if w == "slats" else 0.0, t=t)
        if w == "kids":
            M.show([o for o in H_.all if o.name.startswith(("af_part", "af_cfr", "af_clod", "af_cknob", "af_raft"))], False)
            k5 = lips("k5")
            closet_(kid, need, world, T, t, blink, dict(lids=1.08 - blink(0.6), smile=-0.10, jaw=0.9 * k5, gaze=(4 * S(1.3 * t), 1)), dict(lids=1.10 - blink(1.9), smile=-0.15, gaze=(-6, 4), jaw=0.05), M, P, TG, tr, rot, True)
            F(0, (1.02, -3.40, 2.95), (1.10, -4.05, 3.55), 0.12, 3.6, (1.0, 0.84, 0.58)), F(1, (0.4, -2.9, 4.4), (1.1, -4.1, 3.4), 0.5, 1.6, ICE)
            hero, wide = P(1.12, -4.0, 3.62), 5.0
        else:
            lumps(hats=True)
            F(0, (-0.6, -1.2, 4.5), (-0.4, -2.8, 3.2), 0.6, 26, WARM)
            hero, wide = P(-0.15, -2.75, 3.3), 8.0
    # ================================================================ at eleven
    else:
        op = 1.42 * ease(t, T("opened") - 0.12, T("opened") + 0.85) * (1.0 if w == "opened" else 1 - ease(t, T("parents") + 0.1, T("parents") + 0.9) if w == "parents" else 0.0)
        room(1.0, 0.42, up=0.5, door=op)
        tel()
        F(0, (0.4, 2.6, 2.6), (1.8, 4.0, 1.2), 0.7, 38, WARM)
        H_.bowl.matrix_world = tr((-0.62, 2.24, 0.402))
        if w == "opened":
            [q.set(True, heap=True) for q in need("cots")]
            v = ease(t, T("finally") - 0.10, T("parents") + 0.15)
            walkers(0.12 + 1.35 * v, -0.0 + 0.95 * v, 0.0 if 0.0 < v < 1.0 else 1.0)
            need("mum").set(AT(1.80 - 0.22 * (1 - v), 5.75 - 0.85 * v, 0.0, M.GZ), **(BT.stride(0.85 * v, 0.93, 0.92, 0.5) if 0 < v < 1 else {}))
            F(1, (2.6, 8.0, 3.2), (1.85, 5.2, 1.3), 1.2, 190, ICE)
            flakes((1.85, 5.6, 1.3), (1.4, 1.5, 1.5), (-0.10, -0.55, -0.55), 330)
            hero, wide = P(1.88, 5.0, 1.45), 9.0
        elif w == "up":
            s_ = 3.0 + 1.55 * u * 1.35
            climb(need("dad"), s_ + 3.6), climb(need("mum"), s_)
            [q.set(True, heap=True) for q in need("cots")]
            F(0, (0.2, 2.4, 1.5), (1.12, 0.5, 2.0), 0.6, 30, WARM)
            hero, wide = P(1.12, 0.6, 2.4), 12.0
        else:
            [q.set(True, heap=True) for q in need("cots")]
            walkers(2.32, 1.72, 1.0)
            sway = 0.0
            if w == "parents":
                for k_, y_, g_ in (("me", -1.05, 0.0), ("sis", -0.85, 0.4), ("bro", -1.05, 0.8)):
                    c = lambda Mk, kk: tuple(world(Mk, kk, (sd * 0.075, -0.190, 1.045), (sd * 0.02, -0.98, 0.10), (-sd, 0.02, 0.0)) for sd in (-1, 1))    # noqa: E731
                    kid(k_, *SEATS[k_], PI, sit=True, hands=c, hint=(0.75, 0.35, -0.50), head=y_ * ease(t, t0 - 0.6, t0 + 0.2), face=dict(lids=1, smile=0.5, gaze=(-5, 0)))
                    q = need("mugs")[("me", "sis", "bro").index(k_)]
                    q.matrix_world = tr(AT(*SEATS[k_], PI, need(k_).off) @ (P(0, -0.250, 1.0) * need(k_).k))
                hero, wide = P(1.7, 3.9, 1.3), 14.0
            else:
                hero, wide = (P(1.72, 3.40, 1.58), 6.0) if w == "hats" else (P(1.70, 3.32, 1.46), 5.0)
                F(0, (0.5, 1.7, 2.3), (1.72, 3.5, 1.5), 0.6, 26, WARM)
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide * 1.5
    d.focus_distance = focus(st, f)


def closet_(kid, need, world, T, t, blink, fs, fb, M, P, TG, tr, rot, whisper=False):
    """The two real children between the coats: she has the telephone, he has the torch."""
    PI, S = math.pi, math.sin
    x1, x2, y, z = 1.26, 0.92, -4.03, M.LZ

    def hs(Mk, k_):
        return (world(Mk, k_, (-0.10, -0.255, 0.985), (0.55, -0.70, 0.42), (0.55, 0.62, 0.35)), world(Mk, k_, (0.262, -0.03, 0.80), (-0.05, -0.12, -0.99), (-0.98, 0.05, -0.05)))
    p, Mk, X = kid("sis", x1, y, PI, z=z, hands=hs, on_ear=0, face=fs, head=0.12, nod=0.02, hint=(0.60, 0.40, -0.60))
    base = tr((1.10, -3.86, z + 0.004)) @ rot(PI + 0.15, 4, "Z")
    need("tel2").set(base, X, 0.0, 0.05)
    g = P(x2 - 0.02, y + 0.205, z + 0.72)
    d = P(0.10, -0.10, 0.98).normalized()

    def hb(Mk, k_):                                             # both fists round the torch: it shines up
        return TG.fist(0, tuple(g - d * 0.022), tuple(d), (0.25, 0.95, 0.10), k_), TG.fist(1, tuple(g + d * 0.030), tuple(d), (-0.25, 0.95, 0.10), k_)
    kid("bro", x2, y, PI, z=z, hands=hb, signs=("fist", "fist"), face=fb, head=-0.20, nod=0.02, hint=(0.65, 0.40, -0.55))
    need("torch").set(g + d * 0.105, g + d * 2.0, 2.2 if whisper else 2.0, 74, True)


def movers(st):
    import bpy
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    ok = lambda obs: [o for o in obs if o.type in ("MESH", "CURVE")]    # noqa: E731
    import aframe as M
    H_ = g["house"]
    return dict(me=ok(g["me"].objs()), sis=ok(g["sis"].objs()), bro=ok(g["bro"].objs()), dad=ok(g["dad"].objs()), mum=ok(g["mum"].objs()), tel=ok(g["tel"].all), ext=ok(g["tel2"].all), mugs=[o for q in g["mugs"] for o in M.fam(q) if o.type != "EMPTY"],
                door=[o for o in M.fam(H_.door) if o.type != "EMPTY"], clo=[o for o in M.fam(H_.clo) if o.type != "EMPTY"], bowl=[o for o in M.fam(H_.bowl) if o.type != "EMPTY"]), ("fill", "lamp", "af_l_", "af_stm", "af_flk", "af_tracks", "af_puddle", "al_torch")

CAPS = [("14.64", "17.675", 1010), ("24.35", "26.30", 1580), ("47.34", "50.57", 1640), ("101.68", "103.10", 1600)]
RIDE = []
BLACK = []
PAIRS = (("me", "tel"), ("sis", "ext"), ("bro", "ext"), ("me", "mugs"), ("sis", "mugs"), ("bro", "mugs"), ("me", "bowl"), ("dad", "mum"), ("dad", "door"), ("mum", "door"), ("sis", "clo"), ("bro", "clo"), ("me", "sis"), ("me", "bro"), ("sis", "bro"))

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
import dstage as _DS    # noqa: E402
_CK = _DS.Clock(dict(slug="checked"))
_T = lambda s: _CK(s)    # noqa: E731


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def sec(name, t, long, vol, hit=0.0, **k):
    """The same, at a second of the film."""
    return (name, f"{t - hit:.3f}", f"{t - hit + long:.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.6, fadein=0.01, **k):
    """The electric piano; bar 0..7, 2.4 s each."""
    return ("rhod94", at, to, vol, dict(loop=False, start=0.02 + 2.4 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.9, fadein=0.05, **k):
    """The same with the lamp out; bar 0..3, 4.8 s each."""
    return ("low94", at, to, vol, dict(loop=False, start=0.02 + 4.8 * bar, fade=fade, fadein=fadein, **k))


def SNORE(at, to, vol, **k):
    """Two sleepers; always in time with the blankets."""
    return ("snore94", at, to, vol, dict(dict(LOOP, fade=0.10, fadein=0.12, start=round(_T(at) % 3.1, 4)), **k))


ROOM = lambda a, b, v=0.20, start=0.0, **k: ("room94", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
UPST = lambda a, b, v=0.20, start=0.0, **k: ("loft94", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
OUT = lambda a, b, v=0.24, start=0.0, **k: ("wind94", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
LINE = lambda a, b, v=0.13, start=0.0, **k: ("line94", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731


def rings(a, b, vol):
    out, t = [], _T(a)
    while t < _T(b) - 0.2:
        out.append(sec("bell94", t, min(2.4, _T(b) - t + 0.4), vol, 0.0, fade=0.25))
        t += 1.9
    return out


def crossings(f, a, b, off=0.0):
    """The seconds at which f(t) + off passes a whole number."""
    out, n = [], int((b - a) * 100)
    for i in range(n):
        u, v = a + i / 100, a + (i + 1) / 100
        if math.floor(f(u) + off) != math.floor(f(v) + off):
            out.append(v)
    return out


_st = crossings(lambda t: 2.4 + 4.4 * ease(t, _T("went-1.10"), _T("d2+0.25")), _T("went-0.20"), _T("d2-0.25"), 0.3)
_hd = crossings(lambda t: 5.9 + 2.5 * ease(t, _T("checked1-0.65"), _T("checked1+0.35")), _T("checked1-0.30"), _T("a2-0.22"), 0.3)
_u0 = _T("f3-0.25")
_up = [(t, 1.0) for t in crossings(lambda t: 3.0 + 1.55 * 1.35 * (t - _u0), _u0, _T("into-0.22"), 0.4)] + [(t, 0.8) for t in crossings(lambda t: 3.0 + 1.55 * 1.35 * (t - _u0), _u0, _T("into-0.22"), 0.8)]

MIX = [
    # have you checked the children?
    ROOM("0", "a1-0.25", 0.16, 1.0), LINE("0", "a1-0.10", 0.17, 0.5), SNORE("child1-0.50", "a1-0.25", 0.30), low("0", "a1-0.10", 0.20, 0, 0.4), one("quilt94", "child1-0.35", 1.2, 0.16, 0.48),
    # I'm the babysitter
    ROOM("a1-0.25", "know-0.25", 0.20, 3.0), one("pop94", "a1-0.15", 1.4, 0.24, 0.06), one("pop94", "sitter+0.75", 1.0, 0.18, 0.06, fade=0.3), tune("a1-0.20", "checked1-0.25", 0.26, 0, 0.5), OUT("know-0.25", "checked1-0.30", 0.26, 2.0),
    UPST("checked1-0.30", "a2-0.22", 0.16, 1.0), *[sec("step94", t, 0.6, 0.42, 0.03) for t in _hd], tune("checked1-0.10", "b1-0.35", 0.20, 2, 0.6),
    # both asleep
    UPST("a2-0.22", "b1-0.30", 0.17, 3.0), SNORE("checked1-0.30", "snoring-0.20", 0.40), SNORE("snoring-0.20", "b1-0.30", 0.62), one("quilt94", "blankets-0.10", 1.1, 0.18, 0.48),
    # at nine
    ROOM("b1-0.30", "b3-0.25", 0.18, 5.0), *rings("b1-0.05", "nine+1.45", 0.50), one("lift94", "k2-0.22", 0.8, 0.44, 0.03), LINE("k2-0.20", "hung-0.10", 0.17, 1.0), low("k2-0.20", "b2-0.10", 0.20, 1, 0.4), SNORE("k2+0.60", "hung-0.28", 0.07, lp=1400),
    one("hang94", "hung+0.08", 1.6, 0.86, 0.05), tune("hung+0.30", "o1-0.30", 0.22, 4, 0.5),
    # the operator
    ROOM("b3-0.25", "b4-0.22", 0.17, 9.0), one("dial94", "operator-0.45", 2.5, 0.62), LINE("traced-0.30", "b4-0.22", 0.12, 4.0), SNORE("o1-0.25", "inside+0.05", 0.09, lp=1400), one("our94", "inside+0.05", 1.45, 0.34, 1.10, fade=0.25), low("inside-0.10", "b4-0.05", 0.22, 2, 0.4),
    # of course they are
    ROOM("b4-0.22", "b5-0.22", 0.17, 1.0), LINE("b4-0.22", "b5-0.22", 0.10, 2.0), tune("b4+0.95", "b5-0.10", 0.17, 6, 0.4),
    # the other telephone
    UPST("b5-0.22", "k3-0.25", 0.20, 5.0), SNORE("b5-0.22", "k3-0.25", 0.22), low("b5-0.10", "k3+0.05", 0.22, 0, 0.5), one("torch94", "closet+0.77", 0.45, 0.46, 0.02), one("step94", "cord+0.05", 0.6, 0.10, 0.03),
    # they're asleep!
    ROOM("k3-0.25", "k4-0.30", 0.16, 6.0), LINE("k3-0.25", "still-0.10", 0.17, 3.0), SNORE("k3-0.25", "k4-0.30", 0.13, lp=2200), low("k3-0.20", "c1-0.10", 0.18, 2, 0.3),
    # our faces
    ROOM("k4-0.30", "k5-0.25", 0.08, 11.0), low("k4-0.20", "k5-0.10", 0.26, 1, 0.5), one("our94", "our1+0.10", 3.0, 0.52, 1.10, fade=0.5), SNORE("k4-0.30", "k5-0.25", 0.10, lp=1200),
    # in the closet
    UPST("k5-0.25", "still-0.10", 0.10, 8.0, lp=900), SNORE("k5-0.25", "somebody-0.22", 0.16, lp=900), SNORE("somebody-0.22", "still-0.10", 0.58), low("somebody-0.30", "still-0.05", 0.20, 3, 0.10),
    # and it stops
    ROOM("still-0.10", "d1-0.20", 0.10, 4.0), one("sit94", "still+1.00", 2.0, 0.80, 0.0, fade=0.35), one("quilt94", "still+1.20", 1.3, 0.40, 0.30),
    # two dollars an hour
    ROOM("d1-0.20", "went-0.20", 0.18, 2.0), LINE("d1-0.20", "dollars+0.80", 0.09, 1.0), tune("d1-0.05", "went-0.10", 0.20, 0, 0.3), UPST("went-0.20", "d2-0.25", 0.18, 1.0), *[sec("step94", t, 0.6, 0.52, 0.03) for t in _st],
    # the beds were empty
    UPST("d2-0.25", "window-0.25", 0.18, 2.0), OUT("d2-0.25", "window-0.25", 0.09, 1.0, lp=1400), low("d2-0.20", "e1-0.45", 0.25, 0, 0.6), one("win94", "window-0.20", 2.1, 0.52, fade=0.4), OUT("window-0.25", "prints-0.60", 0.20, 4.0), OUT("prints-0.60", "e1-0.30", 0.30, 6.0),
    # the kids were fine
    UPST("e1-0.30", "cocoa-0.25", 0.18, 6.0), one("closet94", "e1-0.33", 1.5, 0.56, 0.02), one("torch94", "fine+0.85", 0.4, 0.30, 0.02), ROOM("cocoa-0.25", "opened-0.25", 0.19, 7.0), one("mug94", "cocoa+0.10", 0.9, 0.62, 0.05), tune("e1-0.10", "k6-0.10", 0.23, 0, 0.6), one("sip94", "why+0.45", 1.2, 0.34, 0.34),
    tune("k6-0.10", "f1-0.40", 0.20, 3, 0.4),
    # at eleven
    one("torch94", "f1-0.10", 0.4, 0.12, 0.02), low("f1-0.35", "opened+0.05", 0.18, 3, 0.4), one("front94", "opened-0.17", 4.5, 0.74, 0.05, fade=1.0), OUT("opened-0.25", "parents-0.25", 0.30, 3.0), ROOM("opened-0.25", "f2-0.22", 0.10, 3.0),
    *[one("boot94", f"finally{d:+.2f}", 0.8, v, 0.03, lp=1500) for d, v in ((0.10, .34), (0.55, .40), (1.00, .44), (1.40, .46))], one("shut94", "parents+0.86", 1.4, 0.72, 0.40), tune("finally-0.10", "parents-0.10", 0.13, 6, 0.4),
    # they didn't say a word
    ROOM("f2-0.22", "f3-0.25", 0.13, 9.0), low("parents+0.10", "f3-0.10", 0.24, 0, 0.6), one("drip94", "hats-0.10", 3.0, 0.44), *[one("boot94", f"word{d:+.2f}", 0.8, 0.50, 0.03) for d in (-0.62, 0.05, 0.62)],
    # they walked upstairs
    UPST("f3-0.25", "into-0.22", 0.13, 1.0), low("f3-0.10", "g1-0.30", 0.23, 2, 0.6), *[sec("boot94", t, 0.8, 0.52 * g, 0.03) for t, g in _up], UPST("into-0.22", "g1-0.35", 0.18, 4.0), one("sit94", "into-0.15", 1.3, 0.22, 0.0, fade=0.3, lp=700), one("bed_creak", "into+0.50", 1.6, 0.40), one("quilt94", "pulled+0.35", 1.35, 0.60, 0.48),
    SNORE("blankets2+0.35", "g1-0.35", 0.46, fadein=0.5),
    # then the phone rang
    ROOM("g1-0.35", "end", 0.16, 2.0), SNORE("g1-0.35", "late-0.10", 0.14, lp=1800), *rings("rang-0.10", "m1-0.36", 0.50), one("lift94", "m1-0.33", 0.8, 0.40, 0.03), LINE("m1-0.30", "end", 0.14, 0.0), tune("hi-0.10", "late-0.30", 0.16, 4, 0.7),
    low("late-0.30", "end", 0.22, 3, 0.4), SNORE("late-0.10", "m1_e+0.05", 0.34, fade=0.4),
]
SOUND = dict(drone=[("0", 0.05), ("a1-0.20", 0.0), ("k2", 0.05), ("b2", 0.0), ("inside", 0.08), ("b4", 0.0), ("cord", 0.06), ("k4", 0.10), ("k5", 0.07), ("still-0.05", 0.0), ("still+0.90", 0.10), ("d1-0.15", 0.0), ("empty", 0.07), ("e1-0.30", 0.0), ("opened", 0.07), ("walked", 0.08), ("g1-0.30", 0.0), ("late", 0.06), ("end", 0.05)],
             booms=[("inside+0.05", 0.26), ("our1+0.10", 0.34), ("still+1.95", 0.36), ("scarves+0.10", 0.12)], heart=[("k5", "still-0.20")], sting=[])
EP = dict(
    slug="checked", look="aspen", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[],
    gap=0.70,
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="k1", voice="hush94", text="Have you checked... the children?", pre=0.55, post=0.65, marks={"have1": "Have", "child1": "children"}),
        dict(id="a1", text="I'm the babysitter. ... I know how this story goes. ... So I checked.", post=0.45, marks={"sitter": "babysitter", "know": "know", "checked1": "checked"}),
        dict(id="a2", text="Both asleep. ... Blankets up to their ears. ... Snoring like my grandpa.", post=0.80, marks={"both": "Both", "blankets": "Blankets", "snoring": "Snoring"}),
        dict(id="b1", text="At nine, it called again.", post=0.45, marks={"nine": "nine"}),
        dict(id="k2", voice="hush94", text="Have you checked... the children?", post=0.35, marks={"have2": "Have"}),
        dict(id="b2", text="Twice, I said. ... And I hung up.", post=0.60, marks={"twice": "Twice", "hung": "hung"}),
        dict(id="b3", text="So I called the operator. ... She traced it.", post=0.45, marks={"operator": "operator", "traced": "traced"}),
        dict(id="o1", voice="op94", text="Honey, those calls are coming from inside the house.", post=0.60, marks={"honey": "Honey", "inside": "inside"}),
        dict(id="b4", text="Of course they are. ... They always are.", post=0.55, marks={"course": "course", "always": "always"}),
        dict(id="b5", text="But there's only one other phone in here. ... And the cord goes under the closet door.", post=0.85, marks={"other": "other", "cord": "cord", "closet": "closet"}),
        dict(id="k3", voice="hush94", text="Have you checked... the children?", post=0.20, marks={"have3": "Have"}),
        dict(id="c1", text="Three times! They're asleep!", post=0.95, marks={"three": "Three", "asleep": "asleep"}),
        dict(id="k4", voice="hush94", text="Did you see... our faces?", post=0.85, marks={"did": "Did", "our1": "our", "faces": "faces"}),
        dict(id="c2", text="Our?", post=0.70, marks={"our2": "Our"}),
        dict(id="k5", voice="kid94w", text="We're in the closet. ... There's somebody in our beds.", post=0.30, marks={"were": "We're", "somebody": "somebody", "beds1": "beds"}),
        dict(id="still", hold=2.60),
        dict(id="d1", text="I get two dollars an hour. ... I went up anyway.", post=0.60, marks={"dollars": "dollars", "went": "went", "anyway": "anyway"}),
        dict(id="d2", text="The beds were empty. ... The window was open. ... Two sets of footprints went down the roof, ... and around to the front.", post=0.80,
             marks={"empty": "empty", "window": "window", "prints": "footprints", "roof": "roof", "front": "front"}),
        dict(id="e1", text="The kids were fine. ... I made cocoa. ... Why didn't you just say it was you?", post=0.35, marks={"fine": "fine", "cocoa": "cocoa", "why": "Why"}),
        dict(id="k6", voice="kid94", text="You kept hanging up.", post=0.85, marks={"kept": "kept"}),
        dict(id="f1", text="At eleven, the front door opened. ... Finally. ... Their parents.", post=0.50, marks={"eleven": "eleven", "opened": "opened", "finally": "Finally", "parents": "parents"}),
        dict(id="f2", text="Hats down. ... Scarves up to their ears. ... They didn't say a word.", post=0.55, marks={"hats": "Hats", "scarves": "Scarves", "word": "word"}),
        dict(id="f3", text="They walked upstairs. ... They got into the kids' beds. ... And they pulled up the blankets.", post=0.95,
             marks={"walked": "walked", "into": "got", "pulled": "pulled", "blankets2": "blankets"}),
        dict(id="g1", text="Then the phone rang.", post=0.95, marks={"rang": "rang"}),
        dict(id="m1", voice="mom94", text="Hi, honey! We're stuck in the snow, so we'll be late. ... Have you checked the children?", post=0.55, marks={"hi": "Hi", "stuck": "stuck", "late": "late", "have4": "Have"}),
        dict(id="tip", hold=0.15),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

"""Nightmare Minutes EP117, decision video: our sun is a keyhole, and every night something looks in. No gore, nobody is hurt.
Rule for the pictures: EMERALD belongs only to whoever looks in: her eye, her sleeve, and what is painted on the outside of the box."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))


def look(p, q, ln, roll=0.0, *cut):
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


SHOTS = (("0", "night1-0.10", "sun"), ("night1-0.10", "a2-0.20", "leans"), ("a2-0.20", "b1-0.20", "dark"),
         ("b1-0.20", "letters1-0.35", "nobody"), ("letters1-0.35", "b2-0.20", "letters"), ("b2-0.20", "mirror1-0.62", "backwards"), ("mirror1-0.62", "b3-0.20", "mirror"),
         ("b3-0.20", "lid1-0.20", "notsky"), ("lid1-0.20", "o1-0.20", "lid"),
         ("o1-0.20", "back1-0.55", "climb"), ("back1-0.55", "what1-0.75", "back"), ("what1-0.75", "c1-0.26", "what"), ("c1-0.26", "w1-0.10", "ask1"),
         ("w1-0.10", "w2-0.10", "knock"), ("w2-0.10", "shake1-0.12", "outside"), ("shake1-0.12", "got1-0.10", "shake"), ("got1-0.10", "rw1", "got1"), ("rw1", "e1-0.10", "ask1b"),
         ("e1-0.10", "field1-0.35", "wrote"), ("field1-0.35", "big1-0.45", "field"), ("big1-0.45", "e2-0.20", "big"), ("e2-0.20", "c2-0.26", "enough"), ("c2-0.26", "w3-0.10", "ask2"),
         ("w3-0.10", "stopped1-0.30", "letus"), ("stopped1-0.30", "w4-0.15", "stopped"), ("w4-0.15", "got2-0.10", "others"), ("got2-0.10", "rw2", "got2"), ("rw2", "g1-0.10", "ask2b"),
         ("g1-0.10", "asked1-0.85", "okay"), ("asked1-0.85", "g2-0.20", "asked"), ("g2-0.20", "salty1-0.75", "rained"), ("salty1-0.75", "h1-0.20", "salty"),
         ("h1-0.20", "bad1-0.80", "opened"), ("bad1-0.80", "gotout1-0.60", "bad"), ("gotout1-0.60", "h2-0.20", "gotout"), ("h2-0.20", "thing1-0.80", "slammed"), ("thing1-0.80", "h3-0.20", "inside"),
         ("h3-0.20", "still1-0.55", "every"), ("still1-0.55", "i1-0.20", "still"),
         ("i1-0.20", "whole1-0.55", "morning"), ("whole1-0.55", "s1-0.30", "whole"), ("s1-0.30", "need1-0.30", "hand"), ("need1-0.30", "j1-0.20", "need"),
         ("j1-0.20", "name1-0.35", "look"), ("name1-0.35", "j1_e+0.10", "name"), ("j1_e+0.10", "end", "loop"))
OX = 300.0                                                      # the room outside
KH = (0.0, 35.0, 27.0)                                          # the keyhole, in the town
RM = (7.3, -8.2, 6.56)                                          # where I stand on our roof
MIR = (0.0, 1.5)                                                # where the mirror lies
A1 = ((7.98, -10.76, 7.15), (6.36, -1.20, 10.39), 40)           # the eye over my head, while we think
A2 = ((0.80, -2.00, 0.35), (0.50, 6.00, 4.78), 20)
PALM = (0.0, 96.0, 26.0)                                        # her hand, when it has lifted me out
ROOMS = ("outside", "shake", "opened", "bad", "gotout", "slammed", "inside")
BIG = ("look", "name", "loop")                                  # outside too, but as large as it is for me


def shot(T, t):
    for a, b, k in SHOTS:
        if t < T(b) or k == SHOTS[-1][2]:
            return k, T(a), T(b)


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="keyhole"))
    o = lambda x, y, z: (OX + x, y, z)    # noqa: E731
    A = dict(
        sun=[("0", (0.0, 21.0, 22.0), (0.0, 35.0, 25.6), 40), ("0.12", (0.0, 20.0, 21.6), (0.0, 35.0, 25.6), 40), ("0.74", (0.45, -27.0, 2.6), (0.0, 32.0, 20.8), 20), ("1", (0.50, -31.0, 2.1), (0.0, 32.0, 20.4), 19.5)],
        leans=[("0", (0.5, 4.0, 8.2), (0.0, 35.0, 25.6), 44), ("1", (0.4, 8.0, 10.4), (0.0, 35.0, 25.6), 48)],
        dark=[("0", (-19.0, -31.5, 15.5), (4.0, 20.0, 15.5), 19), ("1", (-17.5, -29.0, 14.5), (4.0, 20.0, 16.0), 20)],
        nobody=[("0", (-0.30, -19.9, 1.22), (0.15, -15.2, 1.02), 25), ("1", (-0.05, -19.4, 1.22), (0.12, -15.2, 1.04), 26)],
        letters=[("0", (1.5, -20.5, 1.4), (0.0, 0.0, 41.9), 19), ("1", (1.0, -19.0, 1.4), (0.0, 1.2, 41.9), 22)],
        backwards=[("0", (-0.62, -17.95, 0.42), (0.30, -13.0, 5.4), 17), ("1", (-0.50, -17.75, 0.40), (0.26, -13.0, 5.6), 17.5)],
        mirror=[("0", (0.0, MIR[1] + 0.050, 1.42), (0.0, MIR[1] - 0.09, 0.05), 19), ("1", (0.0, MIR[1] + 0.045, 1.24), (0.0, MIR[1] - 0.06, 0.05), 20)],
        notsky=[("0", (0.42, 2.75, 0.34), (0.02, 0.45, 1.34), 25), ("1", (0.36, 2.60, 0.32), (0.02, 0.45, 1.40), 27)],
        lid=[("0", (37.0, -30.0, 38.4), (-4.0, 12.0, 8.0), 18), ("1", (34.5, -28.5, 37.0), (-4.0, 12.0, 8.0), 18)],
        climb=[("0", (9.45, -9.00, 7.72), (5.62, -10.80, 7.05), 35), ("1", (9.25, -9.15, 7.80), (5.62, -10.80, 7.30), 37)],
        back=[("0", (8.02, -10.95, 7.30), (6.36, -1.20, 9.95), 33), ("1", (7.92, -10.40, 7.20), (6.36, -1.20, 10.15), 44)],
        what=[("0", (7.50, -6.98, 7.60), (7.31, -8.2, 7.66), 40), ("1", (7.47, -7.10, 7.62), (7.31, -8.2, 7.68), 43)],
        ask1=[("0", *A1), ("1", *A1)], ask1b=[("0", *A1), ("1", *A1)],
        knock=[("0", (-12.55, -4.65, 41.55), (-15.0, -1.95, 41.36), 33), ("1", (-12.85, -4.35, 41.52), (-15.0, -1.95, 41.42), 37)],
        outside=[("0", o(0.62, -1.98, 1.42), o(0.0, 0.0, 0.90), 23), ("1", o(0.50, -1.90, 1.36), o(0.0, 0.0, 0.91), 24)],
        shake=[("0", o(0.50, -1.90, 1.36), o(0.0, 0.0, 0.91), 24), ("1", o(0.46, -1.86, 1.34), o(0.0, 0.0, 0.91), 24.5)],
        got1=[("0", (0.7, -24.6, 1.6), (0.1, -12.0, 5.2), 21, -4.0), ("0.22", (0.7, -24.5, 1.7), (0.1, -12.0, 5.2), 21, 17.0), ("0.45", (0.6, -24.4, 1.8), (0.1, -12.0, 5.3), 21, -13.0), ("0.70", (0.6, -24.3, 1.9), (0.1, -12.0, 5.3), 21, 9.0), ("1", (0.6, -24.2, 1.9), (0.1, -12.0, 5.3), 21, 2.0)],
        wrote=[("0", (-0.95, 19.75, 0.62), (-2.25, 22.35, 0.56), 32), ("1", (-1.05, 19.95, 0.60), (-2.25, 22.35, 0.54), 35)],
        field=[("0", (1.7, 1.2, 3.1), (-0.7, 12.5, 0.4), 23), ("1", (1.5, -1.6, 9.0), (-0.5, 17.0, 0.2), 23)],
        big=[("0", (0.0, 32.6, 25.6), (0.0, 20.2, 0.0), 18), ("1", (0.0, 32.9, 26.6), (0.0, 20.6, 0.0), 18)],
        enough=[("0", (1.05, 7.15, 1.05), (-0.10, 10.4, 0.92), 29), ("1", (0.90, 7.45, 1.05), (-0.10, 10.4, 0.96), 32)],
        ask2=[("0", *A2), ("1", *A2)], ask2b=[("0", *A2), ("1", *A2)],
        letus=[("0", (0.0, 33.0, 26.8), (0.0, 17.6, 0.0), 21.5), ("1", (0.0, 33.0, 26.4), (0.0, 17.7, 0.0), 22)],
        stopped=[("0", (0.0, 17.0, 22.6), (0.0, 35.0, 26.2), 44), ("1", (0.0, 19.0, 23.4), (0.0, 35.0, 26.3), 48)],
        others=[("0", (0.6, 8.0, 12.0), (0.0, 35.0, 25.4), 40), ("1", (0.5, 9.0, 12.6), (0.0, 35.0, 25.4), 42)],
        got2=[("0", (1.0, 1.2, 1.15), (0.0, 22.0, 9.2), 21), ("0.75", (0.8, 0.4, 1.35), (0.0, 22.0, 9.2), 21), ("1", (0.8, 0.4, 1.35), (0.0, 22.0, 9.2), 21)],
        okay=[("0", (0.0, 33.0, 26.8), (0.0, 17.6, 0.0), 21.5), ("1", (0.0, 33.0, 26.0), (0.0, 17.8, 0.0), 22)],
        asked=[("0", (0.0, 18.0, 23.2), (0.0, 35.0, 26.2), 44), ("1", (0.0, 21.5, 24.4), (0.0, 35.0, 26.6), 52)],
        rained=[("0", (1.9, 9.6, 0.92), (-0.1, 15.6, 2.10), 25), ("1", (1.7, 10.2, 0.90), (-0.1, 15.6, 1.95), 26)],
        salty=[("0", (0.46, 13.75, 1.02), (0.06, 15.55, 1.16), 40), ("1", (0.36, 13.95, 1.03), (0.04, 15.55, 1.17), 45)],
        opened=[("0", o(0.10, 1.62, 1.72), o(0.0, 0.05, 0.98), 25), ("1", o(0.06, 1.42, 1.80), o(0.0, 0.00, 0.98), 26)],
        bad=[("0", o(0.10, 1.02, 1.90), o(0.0, -0.02, 0.86), 29), ("1", o(0.02, 0.82, 1.80), o(0.0, -0.02, 0.88), 32)],
        gotout=[("0", o(1.55, 1.95, 1.30), o(-0.55, -0.05, 1.22), 24), ("1", o(1.35, 1.95, 1.42), o(-0.85, -0.05, 1.36), 24)],
        slammed=[("0", o(0.72, 1.78, 1.32), o(0.0, 0.08, 0.96), 29), ("1", o(0.60, 1.66, 1.20), o(0.0, 0.12, 0.92), 32)],
        inside=[("0", o(0.20, 1.55, 0.98), o(0.0, 0.37, 0.88), 34), ("1", o(0.05, 1.02, 0.92), o(0.0, 0.37, 0.88), 40)],
        every=[("0", (-3.4, 14.5, 18.6), (0.0, 35.0, 26.2), 42), ("1", (-2.8, 16.0, 19.4), (0.0, 35.0, 26.3), 45)],
        still=[("0", (8.05, -11.10, 7.36), (6.36, -1.20, 9.75), 32), ("1", (8.00, -10.80, 7.32), (6.36, -1.20, 9.90), 35)],
        morning=[("0", (0.55, -20.4, 1.45), (0.0, -8.0, 4.6), 25), ("1", (0.50, -20.0, 1.42), (0.0, -8.0, 4.8), 25)],
        whole=[("0", (0.50, -21.4, 1.35), (0.0, 12.0, 17.0), 19), ("1", (0.45, -22.4, 1.25), (0.0, 12.0, 20.0), 18.5)],
        hand=[("0", (1.4, -8.5, 1.8), (0.0, 20.0, 14.5), 19), ("1", (1.2, -7.0, 1.7), (0.0, 20.0, 10.0), 20)],
        need=[("0", (1.45, 7.0, 1.20), (0.0, 15.0, 2.9), 20), ("1", (1.25, 7.9, 1.15), (0.0, 15.0, 2.8), 21)],
        look=[("0", (1.35, 100.6, 27.25), (0.0, 40.0, 34.0), 22), ("1", (1.25, 100.1, 27.20), (0.0, 40.0, 32.5), 23)],
        name=[("0", (1.25, 99.4, 27.2), (0.0, 40.0, 30.0), 23), ("hope1-0.78", (1.15, 97.6, 27.25), (0.0, 39.0, 28.0), 24.5), ("hope1-0.05", (0.3, 87.5, 25.8), (-0.3, 37.0, 15.4), 28.5), ("1", (0.2, 85.5, 25.0), (-0.3, 37.0, 15.0), 29.5)],
        loop=[("0", (0.2, 85.5, 25.0), (-0.3, 37.0, 15.0), 29.5), ("0.30", (0.2, 82.5, 25.0), (0.0, 37.0, 17.0), 32), ("1", (0.0, 58.0, 26.4), (0.0, 37.0, 25.6), 40)],
    )
    out = []
    for a, b_, w in SHOTS:
        t0, t1 = T(a), T(b_)
        n0 = len(out)
        for i, (k, p, q_, ln, *r) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k[0] in "01" else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(r or (0.0,)), *(("cut",) if i == 0 and t0 > 0 else ()))))
        for i in range(n0 + 1, len(out)):                       # inside a shot the camera turns the short way round
            k, p, y, *z = out[i]
            out[i] = (k, p, y - 360 * round((y - out[i - 1][2]) / 360), *z)
    return out


def build(st):
    import bpy
    import birch as BI
    import coffer as M
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 1200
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
    st.make = dict(ch=lambda: M.Chest(m), tn=lambda: M.Town(m), ey=lambda: M.Eye(m), hr=lambda: M.Giant(m, "cf_gr", 1), hl=lambda: M.Giant(m, "cf_gl_", -1), la=lambda: M.Lamps(m), mi=lambda: M.mirror_(m), tp=lambda: M.Tape(m),
                   te=lambda: M.Tears(m), rm=lambda: M.Outside(m), mo=lambda: M.Moths(m), me=lambda: M.me_(m), fk=lambda: M.folk_(m), sl=lambda: M.slot_(m), sh=lambda: M.shaft_(m), tt=lambda: M.bigtable_(m))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(5)]
    st.lamps = [M.BZ.lamp(f"post{k}", "POINT", (1.0, 0.66, 0.32), 0.0, 0.2) for k in range(4)]
    for q in st.area + st.lamps:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.3))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 32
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


WARM, PALE, COOL, GREEN = (1.0, 0.72, 0.42), (1.0, 0.92, 0.80), (0.72, 0.80, 1.0), (0.42, 1.0, 0.66)


def animate(st, f):
    import birch as BI
    import coffer as M
    from mathutils import Matrix, Vector as V3
    PI, S, C, G2 = math.pi, math.sin, math.cos, math.pi / 2
    tr, rot, B, TG, FAR, IN = Matrix.Translation, Matrix.Rotation, M.B, M.TG, M.FAR, M.IN
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    if w in ("ask1", "ask1b"):
        t = min(t, T("c1")) if w == "ask1" else T("c1")         # the picture stands still while we think
    if w in ("ask2", "ask2b"):
        t = min(t, T("c2")) if w == "ask2" else T("c2")
    e_ = 1.0 if w in ("ask1b", "ask2b") else max(0.0, min(1.0, (t - t0) / (t1 - t0)))
    CM = f["cam"]
    cam = V3(CM.translation)
    sc, m = st.sc, st.m
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
        calm()
    g = st.got
    ch, tn, ey, hr, hl, la, mi, tp, te, rm, mo, me, fk, sl, sh, tt = (g[k] for k in ("ch", "tn", "ey", "hr", "hl", "la", "mi", "tp", "te", "rm", "mo", "me", "fk", "sl", "sh", "tt"))
    # ---- everything away
    for q in (me, fk["k0"], fk["k1"]):
        q.hide()
    fk["man"].pose(FAR, {}, None), fk["old"].pose(FAR, {}, None), fk["mum"].pose(FAR, {})
    for q in (ey, hr, hl, la, tp, te, mo):
        q.set()
    for q in (mi, sl, sh, tt):
        q.matrix_world = FAR
    tn.set(w not in ROOMS and w not in BIG), rm.set(w in ROOMS, 1.0)
    for q in st.area + st.lamps:
        q.data.energy = 0.0
    for k, v in dict(_nail=0.10, _word=1.6, _sun=3.0, _paint=0.10, _shaft=0.0, _win=0.05, _lamp=2.2, _silk=0.06).items():
        m[k].default_value = v
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.3) - 1.7) / 0.085)    # noqa: E731
    wink = lambda at, d=0.09: max(0.0, 1 - abs(t - at) / d)    # noqa: E731  (her eye closes once, round this moment)
    mix = lambda a, b, k: a + (b - a) * k    # noqa: E731
    mix3 = lambda a, b, k: tuple(mix(p, q, k) for p, q in zip(a, b))    # noqa: E731
    X4 = lambda k: Matrix.Scale(k, 4)    # noqa: E731

    # ---- light: a day in the box, a night in it, and a day without a lid
    DAY = ((0.38, 0.33, 0.25), (0.40, 0.32, 0.21), 9.0, (1.0, 0.86, 0.62), 0.50, 1.15)
    NIGHT = ((0.052, 0.060, 0.098), (0.040, 0.046, 0.084), 0.0, (1.0, 0.80, 0.60), 0.80, 1.05)
    OPEN = ((0.98, 0.95, 0.90), (0.72, 0.80, 0.86), 7.0, (1.0, 0.95, 0.86), 0.10, 1.00)
    ROOM = ((0.30, 0.27, 0.24), (0.22, 0.20, 0.19), 0.0, (1.0, 0.9, 0.8), 0.35, 0.75)

    def light(a, b=None, k=0.0, d=(0.0, -0.82, -0.57), big=0.02, x=0.0):
        b = b or a
        lo, hi, s_, col, ex, am = (mix3(p, q, k) if isinstance(p, tuple) else mix(p, q, k) for p, q in zip(a, b))
        st.sky(lo, hi, 1.0)
        if st.__dict__.get("fog") != 1:
            st.fog = 1
            BI.mist((0.30, 0.25, 0.18))
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = s_, col, big
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        sc.view_settings.exposure, st.amb.default_value = ex + x, am

    def town(n=0.0, day=None, lid=0.0, x=0.0, posts=True):
        """The box from inside; n: how much of a night it is."""
        light(DAY, NIGHT, n, x=x)
        ch.set(IN, lid, True, day=n < 0.9 if day is None else day)
        m["_sun"].default_value, m["_win"].default_value = 3.0 * (1 - n), mix(0.05, 2.4, ease(n, 0.35, 0.8))
        m["_word"].default_value, m["_nail"].default_value = mix(1.6, 0.85, n), mix(0.10, 5.0, n)
        if n < 0.95:
            sh.matrix_world = Matrix.Identity(4)
            m["_shaft"].default_value = 0.10 * (1 - n)
        if n > 0.05 and posts:
            for q, p in zip(st.lamps, tn.lp):
                q.location, q.data.energy = (p[0], p[1], p[2] - 0.25), 60 * n
            F(0, (0, 24, 20), (0, 36, 26.5), 4, 900 * n, (0.80, 1.0, 0.88))      # the wall round the hole

    def key(k, q, e, side=0.7, up=0.5, dist=1.4, size=0.6, col=PALE):
        """A lamp beside the camera: side in radians (+ to the camera's right)."""
        q = V3(q)
        d = V3((cam.x - q.x, cam.y - q.y, 0)).normalized()
        s_ = V3((-d.y, d.x, 0))
        F(k, q + (d * C(side) + s_ * S(side)) * dist + V3((0, 0, up)), q, size, e, col)

    # ---- hands and people
    def own(L):
        """Hands in somebody's own frame, own right first: (wrist, fingers, palm)."""
        def put(X):
            R = X.to_3x3().normalized()
            return tuple(None if q is None else q if isinstance(q, Matrix) else B.grip(X @ V3(q[0]), (R @ V3(q[1])).normalized(), (R @ V3(q[2])).normalized()) for q in L)
        return put

    mir = lambda q: tuple((-p[0], p[1], p[2]) for p in q)    # noqa: E731
    both = lambda q: (q, mir(q))    # noqa: E731
    mixh = lambda A_, B_, k: tuple(tuple(tuple(V3(p).lerp(V3(q), k)) for p, q in zip(a, b)) for a, b in zip(A_, B_))    # noqa: E731
    face_ = lambda dx, dy: math.atan2(dx, -dy)    # noqa: E731
    HANG = both(((-0.262, -0.03, 0.800), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)))
    OUTW = both(((-0.430, -0.090, 1.020), (-0.86, -0.16, 0.10), (0.05, -0.12, -0.99)))
    UP = both(((-0.250, -0.060, 1.620), (-0.10, -0.05, 0.99), (0.10, -0.98, 0.0)))
    FOLD = (((-0.105, -0.262, 1.055), (0.92, -0.22, 0.06), (0.10, 0.98, -0.10)), ((0.115, -0.300, 1.085), (-0.92, -0.18, 0.08), (-0.10, 0.98, -0.10)))

    def kid(p, x, y, turn=0.0, z=0.0, hands=HANG, signs=("rest", "rest"), how="stand", face=None, lean=0.0, blinks=0.0, **kw):
        for h, q in zip(p.g.hands, signs):
            h.sign(*(q if isinstance(q, tuple) else (q,)))
        kw.setdefault("hint", (0.55, 0.35, -0.60))
        X = tr((x, y, z - (0.248 * p.k if how == "kneel" else 0.0))) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ X4(p.k)
        kw["hands"] = own(hands(X) if callable(hands) else hands)(X)
        fc = dict(lids=1 - blink(blinks), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(face or {})
        getattr(p, how)(x, y, turn, z=z, face=fc, lean=lean, **kw)
        return X

    def grown(p, x, y, turn=0.0, z=0.0, hands=HANG, lean=0.0, face=None, curls=None, M_=None, **kw):
        k = getattr(p, "k", 1.0)
        X = M_ if M_ is not None else tr((x, y, z)) @ rot(turn, 4, "Z")
        fc = dict(lids=1 - blink(1.1), smile=0.0, jaw=0.0, nod=0.0, yaw=0.0)
        fc.update(face or {})
        for h in p.g.hands:
            h.set(*(curls or ((0.20, 0.22, 0.26, 0.30), 0.35)))
        kw.update(hands=own(hands)(X @ rot(lean, 4, "X") @ X4(k)), lean=lean)
        p.pose(X, fc, **kw) if p is fk["mum"] else p.pose(X, fc, None, **kw)
        return X

    lant = lambda x, y, z=0.03, a=0.0, k=1.0: tr((x, y, z)) @ rot(a, 4, "Z") @ X4(k)    # noqa: E731
    STOCK = [lant(-3.2 + 0.52 * i, 6.35 + 0.52 * j, a=0.10 * S(7 * i + 3 * j)) for i in range(13) for j in range(2) if (i, j) != (6, 0)]
    CORN = [lant(sx * 11.4, y) for sx in (-1, 1) for y in (8.1, 33.9)]
    hero, wide = (0, 0, 1), 1.0
    gz = (0.35 * S(0.9 * t) + 0.12 * S(2.3 * t), -0.35 + 0.18 * S(1.3 * t + 1))                 # where she looks, when she just looks
    # ================================================================ our sun
    if w == "sun":
        town(0.0)
        m["_shaft"].default_value = 0.10 * ease(t, 0.35, 1.5)
        a = 0.50 * t
        kid(me, 0.55, -26.6 + 0.4 * t, PI, step=a, nod=-0.10)
        key(2, (0.55, -26.4, 0.9), 16, 0.7, 1.4, 2.6, 1.0, PALE)
        hero, wide = mix3((0, 35, 26), (0, 10, 12), ease(t, 0.5, 1.8)), 4.0
    elif w == "leans":
        k = ease(t, T("leans1") - 0.22, T("leans1") + 0.62)
        town(0.92 * k, day=True)
        m["_sun"].default_value, m["_shaft"].default_value = 3.0 * (1 - 0.94 * k), 0.035 * (1 - k)
        op = ease(t, T("looks1") - 0.10, T("looks1") + 0.16)
        ey.set(IN @ tr((0.0, 0.10 * (1 - k), 0.175 * (1 - k))), lids=op * (1 - wink(T("looks1") + 0.62)), gaze=mix3((0.0, 0.1), (gz[0], gz[1]), op), wide=0.3)
        hero, wide = (0, 35, 26), 4.0
    elif w == "dark":
        k = ease(t, t0 - 0.2, T("dark1") + 0.35)
        town(mix(0.45, 1.0, k), day=False, x=0.30)
        ey.set(IN, lids=1 - wink(t1 - 0.5), gaze=gz)
        hero, wide = (0, 0, 8), 5.0
    elif w == "nobody":
        town(0.0, x=0.10)
        q = 0.10 * S(1.4 * t)
        kid(me, -0.52, -16.1, 0.10, nod=mix(-0.36, 0.0, ease(t, T("nobody1") + 0.5, T("nobody1") + 0.9)), head=mix(0.0, -0.55, ease(t, T("nobody1") + 0.6, T("nobody1") + 1.0)), face=dict(gaze=(0.0, 0.4 * (1 - e_)), smile=-0.05), blinks=0.7)
        dn = dict(nod=0.62, gaze=(0.0, -0.5), lids=0.62)
        kid(fk["k0"], 0.33, -15.7, -0.05, nod=0.55 + 0.04 * q, face=dict(gaze=(0.0, -0.6), lids=0.72))
        kid(fk["k1"], 1.15, -15.9, -0.22, nod=0.52, head=0.10, face=dict(gaze=(0.0, -0.6), lids=0.72))
        grown(fk["mum"], 0.46, -14.45, 0.02, hands=FOLD, face=dn), grown(fk["man"], 1.45, -14.6, -0.18, face=dn), grown(fk["old"], -1.42, -14.2, 0.18, face=dn)
        key(2, (0.1, -15.6, 1.0), 40, 0.6, 0.7, 2.9, 1.2, PALE)
        hero, wide = (-0.3, -16.0, 1.0), 1.2
    elif w == "letters":
        town(0.0, x=0.10)
        m["_word"].default_value = 1.6 + 0.9 * ease(t, T("letters1") - 0.05, T("letters1") + 0.25)
        hero, wide = (0, 0, 40), 5.0
    elif w == "backwards":
        town(0.0, x=0.10)
        k = ease(t, T("backwards1") - 0.05, T("backwards1") + 0.55)
        kid(me, 0.32, -15.85, PI + 0.05, nod=-0.52, tilt=0.55 * k - 0.95 * ease(t, T("backwards1") + 1.0, T("backwards1") + 1.5), head=0.08)
        key(2, (0.32, -15.85, 0.9), 12, 0.7, 0.4, 1.8, 0.8, PALE)
        hero, wide = (0.32, -15.85, 1.1), 1.4
    elif w in ("mirror", "notsky"):
        town(0.0, x=-0.55 if w == "mirror" else -0.30)
        mi.matrix_world = tr((MIR[0], MIR[1], 0.060))
        if w == "mirror":
            kid(me, 0.0, MIR[1] - 1.20, PI, how="kneel", lean=0.30, nod=0.30, hands=both(((-0.215, -0.440, 0.450), (0.10, -0.96, -0.20), (0.05, 0.22, -0.97))), signs=("hang", "hang"))
            F(2, (0.9, MIR[1] - 0.3, 1.7), (0.0, MIR[1] - 0.6, 0.2), 0.6, 9, PALE)
            hero, wide = (0, MIR[1], -6.0), 3.0
        else:
            k = ease(t, T("notsky1") - 0.10, T("notsky1") + 0.25)
            kid(me, 0.0, 0.32, PI + 0.06, nod=mix(0.30, -0.42, k), head=0.05, face=dict(gaze=(0.0, mix(-0.4, 0.35, k)), jaw=0.10 * k, smile=-0.04), blinks=1.0)
            key(2, (0.0, 0.42, 1.10), 11, -0.7, 0.5, 1.4, 0.6, PALE)
            hero, wide = (0.02, 0.45, 1.10), 1.0
    elif w == "lid":
        town(0.0, x=0.15)
        m["_shaft"].default_value = 0.13
        kid(me, 0.0, 0.32, PI, nod=-0.4)
        hero, wide = (0, 5, 8), 6.0
    # ================================================================ tonight, on our roof
    elif w == "climb":
        town(1.0)
        ey.set(IN, lids=1.0, gaze=(-0.25, -0.3))
        u = (t - t0) / 0.62
        z = min(5.56 + 0.27 * (int(u) + ease(u - int(u), 0.15, 0.85)), 6.42)
        x, y = 5.36, -10.90

        def zr(s):                                              # one hand after the other goes up a rung
            q = (u + s) / 2
            return min(7.24, 5.56 + 1.10 + 0.27 * (2 * (int(q) + ease(q - int(q), 0.0, 0.42)) - s + 0.5))      # the ladder ends at 7.30
        X = kid(me, x, y, G2, z=z, hands=lambda X_: (TG.fist(0, V3((5.835, y - 0.24, zr(0))), V3((0.08, 0, 1)).normalized(), V3((0.96, 0.10, 0.10)).normalized()), TG.fist(1, V3((5.840, y + 0.24, zr(1))), V3((0.08, 0, 1)).normalized(), V3((0.96, -0.10, 0.10)).normalized())),
                signs=("fist", "fist"), nod=0.05, head=-0.25 * ease(t, t0 + 1.2, t0 + 1.8), face=dict(gaze=(-0.2, 0.1)), hint=(0.60, 0.45, -0.50))
        for i, lg in enumerate(me.g.legs):
            lg.rotation_euler.x = -0.50 * max(0.0, S(PI * u + PI * i))
        key(2, (5.4, y, z + 1.0), 24, 0.6, 0.5, 1.7, 0.7, WARM)
        F(3, (3.2, -7.5, 9.0), (5.4, y, z + 0.9), 1.0, 40, COOL)
        hero, wide = (5.45, y, z + 1.1), 1.0
    elif w in ("back", "ask1", "ask1b", "still"):
        town(1.0)
        a = face_(KH[0] - RM[0], KH[1] - RM[1])
        if w == "still":
            q = ease(t, t0 + 0.25, t0 + 0.65)
            v = 0.16 * S(9.5 * t) * q
            W_ = ((-0.335, -0.215, 1.375), (-0.10 + v, -0.14, 0.98), (-0.05, -0.99, -0.12))
            kid(me, *RM[:2], a, z=RM[2], nod=-0.30, hands=(tuple(tuple(V3(p).lerp(V3(r), q)) for p, r in zip(HANG[0], W_)), HANG[1]), signs=(("rest", "open", q), "rest"), hint=(0.70, 0.25, -0.70))
            k = ease(t, T("still1") + 0.30, T("still1") + 0.55) * (1 - ease(t, T("still1") + 0.85, T("still1") + 1.15))
            ey.set(IN, lids=mix(0.92, 0.0, k), gaze=(-0.30, -0.42), sad=0.25)
        else:
            kid(me, *RM[:2], a, z=RM[2], nod=mix(-0.12, -0.32, ease(t, T("back1") - 0.2, T("back1") + 0.2)), head=mix(1.1, 0.0, ease(t, T("back1") - 0.25, T("back1") + 0.20)))
            tb = T("blinked1") + 0.02
            ey.set(IN, lids=1 - max(0.0, min(1.0, 1.25 - abs(t - tb) / 0.13)), gaze=mix3((0.25, -0.15), (-0.32, -0.42), ease(t, T("back1") + 0.55, T("back1") + 0.75)), wide=0.35)
        key(2, (RM[0], RM[1], RM[2] + 0.9), 26, 0.9, 1.2, 1.8, 0.8, COOL)
        F(3, (RM[0] - 1.3, RM[1] + 1.7, RM[2] + 2.3), (RM[0], RM[1], RM[2] + 1.0), 0.7, 34, GREEN)
        hero, wide = mix3((RM[0], RM[1], RM[2] + 1.0), (6.7, 0.0, 11.0), 0.75), 0.8
    elif w == "what":
        town(1.0)
        ey.set(IN, lids=1.0, gaze=(-0.32, -0.42))
        a = face_(KH[0] - RM[0], KH[1] - RM[1])
        k = wink(T("what1") + 0.12, 0.10)
        kid(me, *RM[:2], a, z=RM[2], nod=-0.10, face=dict(lids=1.05 * (1 - k), gaze=(0.0, 0.42), jaw=0.08, smile=-0.06), hands=mixh(HANG, FOLD, 0.0))
        F(2, (RM[0] - 1.0, RM[1] + 2.2, RM[2] + 2.2), (RM[0], RM[1], RM[2] + 1.18), 0.7, 40, (0.72, 1.0, 0.80))
        F(3, (RM[0] + 1.4, RM[1] + 0.9, RM[2] + 1.6), (RM[0], RM[1], RM[2] + 1.15), 0.5, 20, WARM)
        hero, wide = (RM[0] - 0.02, RM[1] + 0.10, RM[2] + 1.18), 0.9
    # ================================================================ knock
    elif w == "knock":
        town(1.0)
        ey.set(IN, lids=1.0, gaze=(0.3, 0.2))
        x, y = M.TOWER
        up = ease(t, t0 - 0.1, T("knocked1") + 0.25)
        d = 0.0
        for i in range(3):
            a0 = T("three1") + 0.02 + 0.33 * i
            d = max(d, 1 - abs(t - (a0 - 0.13)) / 0.13)
        W_ = ((-0.150, -0.075, 1.690 - 0.115 * max(0.0, d)), (0.02, -0.06, 0.998), (0.10, -0.99, -0.06))
        kid(me, x, y, 0.62, z=M.DECK, hands=(tuple(tuple(V3(p).lerp(V3(r), up)) for p, r in zip(HANG[0], W_)), HANG[1]), signs=(("rest", "fist", up), "rest"), nod=-0.26, head=0.10, face=dict(gaze=(0.0, 0.5), smile=0.10), hint=(0.75, -0.35, -0.40))
        key(2, (x, y, M.DECK + 1.0), 26, 0.6, 0.0, 1.7, 0.7, WARM)
        hero, wide = (x, y - 0.1, M.DECK + 1.1), 1.1
    elif w in ("outside", "shake"):
        light(ROOM, x=0.45)
        rm.set(True, 0.55, candle=True)
        kn = 0.0
        for i in range(3):
            q = t - (T("knocks1") + 0.00 + 0.24 * i)
            kn += 0.0045 * abs(S(PI * q / 0.12)) if 0 <= q < 0.12 else 0.0
        X = rm.AT @ tr((0, 0, kn))
        k = ease(t, T("box1") + 0.05, T("knocks1") + 0.95)
        if w == "shake":
            u = t - t0
            a = 2 * PI * 3.1 * u
            X = rm.AT @ tr((0.055 * S(a), 0.0, 0.10 * ease(u, 0, 0.18) + 0.030 * S(2 * a))) @ rot(0.30 * S(a) * ease(u, 0.0, 0.12), 4, "Y")
            k = 1.0
        ch.set(X, 0.0, name=False)
        for h, s in ((hr, -1), (hl, 1)):                        # her right hand is at -x
            Fd, n_ = V3((-s * 0.02, -0.985, -0.17)).normalized(), V3((-s * 0.999, 0.02, 0.0)).normalized()      # round the two corners that we see
            at_ = V3((s * (0.502 + 0.16 * (1 - k)), -0.292 + 0.42 * (1 - k), 0.300 + 0.55 * (1 - k)))
            c_ = ease(k, 0.70, 1.0)
            h.set(X @ B.grip(at_, Fd, n_), (0.10 + 1.30 * c_, 0.10 + 1.34 * c_, 0.12 + 1.36 * c_, 0.14 + 1.38 * c_), 0.20, sleeve=X @ B.grip(at_, V3((-s * 0.10, -0.52, -0.85)).normalized(), V3((-s * 0.99, 0.02, 0.10)).normalized()))
        F(1, (OX - 2.85, 0, 1.75), (OX + 0.4, 0.2, 0.6), 1.3, 70, PALE), F(2, (OX + 1.5, -1.7, 1.9), (OX, 0, 0.9), 0.8, 13, WARM)
        hero, wide = (OX, -0.33, 0.9), 0.9
    elif w == "got1":
        town(1.0)
        ey.set(IN, lids=1.0, gaze=(0.0, -0.5), wide=0.5)
        u = min(t - t0, 1.72)
        for i, (p, x, y, z, a, b) in enumerate(((me, -0.75, -20.6, 1.05, 2.9, 0.2), (fk["k0"], 0.95, -20.0, 2.15, -2.3, 1.7), (fk["k1"], -1.30, -18.8, 3.10, 2.1, 3.6), (fk["mum"], 0.60, -17.4, 4.3, -1.8, 5.0), (fk["man"], -1.0, -16.4, 5.9, 1.6, 0.7), (fk["old"], 1.9, -15.6, 3.1, 2.4, 4.1))):
            zz = z + 0.75 * S(6.2 * u + b) + 0.5 * S(2.5 * u)
            xx = x + 0.55 * S(5.1 * u + 1.7 * b)
            if i < 3:
                kid(p, xx, y, b, z=max(0.4, zz), lean=a * u + b, hands=mixh(OUTW, UP, 0.5 + 0.5 * S(9 * u + b)), signs=("open", "open"), face=dict(lids=1.05, jaw=0.45, smile=0.1), hint=(0.6, 0.2, -0.4))
            else:
                grown(p, 0, 0, M_=tr((xx, y, zz)) @ rot(b, 4, "Z") @ rot(a * u + b, 4, "X"), hands=OUTW, face=dict(lids=1.0, jaw=0.4), curls=((0.1, 0.1, 0.12, 0.15), 0.1))
        F(1, (1.8, -24.0, 3.2), (0.0, -18.5, 2.6), 1.6, 150, WARM), F(2, (-3.0, -22.0, 6.0), (0.0, -17.0, 4.0), 1.6, 120, COOL)
        hero, wide = (-0.3, -20.0, 1.9), 2.0
    # ================================================================ a letter as large as a football field
    elif w == "wrote":
        town(1.0)
        ey.set(IN, lids=1.0, gaze=(0.0, -0.4))
        x, y = -2.25, 22.85
        z = 0.03 + 0.26 * (1 - ease(t, T("wrote1") - 0.05, T("wrote1") + 0.45))
        q = ease(t, T("wrote1") + 0.62, T("wrote1") + 1.0)
        L = (y - 22.20) / me.k
        zo = lambda h: (h + 0.248 * me.k) / me.k    # noqa: E731
        A_ = ((-0.262 - 0.05 * q, -L + 0.16 + 0.10 * q, zo(z + 0.30 + 0.12 * q)), (0.06, -0.97, -0.22), (0.99, 0.06, 0.05))
        kid(me, x, y, 0.12, how="kneel", hands=both(A_), signs=("hang", "hang"), nod=mix(0.42, 0.05, q), lean=0.10, face=dict(gaze=(0.0, mix(-0.4, 0.2, q)), smile=0.15), blinks=0.9)
        la.set(extra=[tr((x + 0.02, 22.20, z)) @ rot(0.12, 4, "Z")] + [lant(x - 1.0 * i, 22.2 + 0.05 * i, a=0.3 * i) for i in (1, 2, 3)] + [lant(x - 3.0, 22.2 + 1.02 * i, a=0.2 * i) for i in (1, 2, 3, 4)])
        F(2, (x + 0.05, 21.75, z + 0.30), (x, y - 0.1, 0.85), 0.35, 7.5, WARM), F(3, (x - 1.6, 23.6, 2.4), (x, y, 0.9), 0.8, 14, COOL)
        hero, wide = (x, y - 0.15, 0.75), 0.9
    elif w in ("field", "big"):
        town(1.0)
        ey.set(IN, lids=1.0 - blink(0.4), gaze=(0.0, -0.45))
        d = 1.35 * (t - T("field1") + 0.35)
        x, y = -1.6 + 0.55 * d, 8.4 + 1.35 * d
        a = face_(0.55, 1.35)
        X = kid(me, x, y, a, step=2.0 * d, lean=0.08, hands=both(((-0.262, -0.330, 0.930), (0.06, -0.97, 0.10), (0.99, 0.06, 0.05))), signs=("hang", "hang"))
        c = X @ V3((0, -0.45, 0.80))
        la.set(extra=STOCK + CORN[:2 if w == "field" else 4] + [tr(c - V3((0, 0, 0.25))) @ rot(a, 4, "Z")])
        F(1, (c.x + 0.6, c.y - 0.6, 2.2), (x, y, 0.7), 0.6, 26, WARM), F(2, (0.0, 4.6, 2.4), (0, 6.4, 0.0), 2.4, 60, WARM)
        F(3, (0, 20, 15), (0, 21, 0), 14, 260, (0.75, 0.86, 1.0))
        hero, wide = (x, y, 1.0), 4.0
    elif w == "enough":
        town(1.0)
        ey.set(IN, lids=1.0, gaze=(0.0, -0.45))
        k = ease(t, T("words1") - 0.45, T("words1") - 0.10)
        P_ = ((-0.300, -0.215, 1.400), (-0.02, -0.10, 0.99), (0.05, -0.99, -0.10))
        kid(me, -0.10, 10.4, 0.34, hands=(tuple(tuple(V3(p).lerp(V3(r), k)) for p, r in zip(HANG[0], P_)), HANG[1]), signs=(("rest", "W", k), "rest"), nod=mix(0.22, 0.02, k), head=mix(-0.5, 0.0, ease(t, T("enough1"), T("enough1") + 0.35)), face=dict(smile=-0.05 + 0.10 * k, gaze=(0.0, 0.0)), hint=(0.70, 0.25, -0.70))
        la.set(extra=[lant(-1.35 + 0.55 * i, 11.5 + 0.55 * j, a=0.15 * S(5 * i + j)) for i in range(6) for j in range(3)] + CORN[1:])
        key(2, (-0.1, 10.4, 1.0), 12, 0.6, 0.4, 1.7, 0.7, WARM), F(3, (0.0, 11.5, 0.9), (-0.1, 10.5, 1.0), 1.2, 12, WARM)
        hero, wide = (-0.08, 10.25, 1.05), 0.9
    elif w in ("ask2", "ask2b"):
        town(1.0)
        ey.set(IN, lids=1.0, gaze=(0.0, -0.35), wide=0.2)
        kid(me, 0.10, 0.85, PI, nod=-0.36)
        la.set(extra=[lant(0.72, 0.95, a=0.3)] + STOCK + CORN)
        F(2, (1.6, -0.6, 1.9), (0.1, 0.85, 0.8), 0.8, 12, WARM), F(3, (-1.2, 3.8, 3.2), (0.1, 0.85, 1.0), 0.9, 16, GREEN)
        hero, wide = (0.1, 6.0, 4.0), 1.2
    elif w in ("letus", "okay", "got2", "rained", "salty"):
        fine = w not in ("letus", "got2")
        town(1.0, posts=w not in ("got2",) or True)
        W_ = ("ARE", "YOU", "OKAY") if fine else ("LET", "US", "OUT")
        k = 1.0
        if w == "letus":
            k = mix(0.42, 1.0, ease(t, t0 + 0.1, T("out1") + 0.25))
        if w == "okay":
            k = mix(0.36, 1.0, ease(t, t0 + 0.2, T("okay1") + 0.20))
        P = la.set(W_, k)
        F(1, (0, 21, 9), (0, 21, 0), 14, 480 * (0.35 + 0.65 * k), (1.0, 0.72, 0.36))
        if w in ("letus", "okay"):
            x, y = P[-1]
            kid(me, x + (0.62 if x < 8 else -0.62), y - 0.10, PI if k > 0.98 else -G2, nod=-0.4 if k > 0.98 else 0.4, step=3 * k)
            u = 1.0 + 3.2 * ease(t, t0 + 0.05, t0 + 0.65)
            if u < 4.1:
                sl.matrix_world = CM @ tr((0, 0, -1.0)) @ rot(-G2, 4, "X") @ X4(u)
            hero, wide = (0, 21, 0), 5.0
        elif w == "got2":
            tp.set(IN, 3)
            q = ease(t, t0 + 0.3, t0 + 1.7)
            m["_lamp"].default_value, m["_win"].default_value, m["_word"].default_value = 2.2 * (1 - 0.72 * q), 2.4 * (1 - 0.95 * q), 0.85 * (1 - 0.9 * q)
            for q_ in st.lamps:
                q_.data.energy *= 1 - 0.9 * q
            kid(me, 0.25, 4.4, PI, nod=-0.25)
            F(1, (0, 21, 9), (0, 21, 0), 14, 480 * (1 - 0.72 * q), (1.0, 0.72, 0.36)), F(0, (0, 24, 20), (0, 36, 26.5), 4, 420 * (1 - 0.6 * q), (0.80, 0.9, 1.0))
            F(2, (1.5, 2.6, 2.0), (0.25, 4.4, 0.9), 0.8, 12, COOL)
            hero, wide = (0.2, 6.0, 1.5), 1.6
        else:
            ey.set(IN, lids=0.55 - 0.45 * wink(T("rained1") + 0.35, 0.2), gaze=(0.0, -0.5), wet=1.0, sad=1.0)
            x, y = 0.0, 16.62
            tt_ = t - T("rained1") + 1.52
            keep = lambda a, b: math.hypot(a - x, b - y) > (0.62 if w == "rained" else 0.95) and math.hypot(a - cam.x, b - cam.y) > 1.3    # noqa: E731
            te.set(max(0.0, tt_), 0.75 * ease(tt_, -0.05, 0.6), (-5.0, 5.0, 11.0, 24.0), 26.0, keep=keep)
            if w == "rained":
                kid(me, x, y, 0.25, nod=mix(0.0, -0.40, ease(t, T("rained1") + 0.05, T("rained1") + 0.45)), hands=mixh(HANG, both(((-0.300, -0.330, 1.020), (-0.28, -0.92, 0.10), (0.05, 0.10, 0.99))), ease(t, T("rained1") + 0.3, T("rained1") + 0.8)), signs=("open", "open"), face=dict(gaze=(0.0, 0.4), jaw=0.10))
                key(2, (x, y, 1.0), 22, 0.6, 0.5, 2.0, 0.9, WARM)
                hero, wide = (x, y, 1.05), 1.4
            else:
                k = ease(t, T("salty1") - 0.42, T("salty1") - 0.12) * (1 - ease(t, T("salty1") + 0.55, T("salty1") + 0.85))
                L_ = ((-0.030, -0.205, 1.215), (0.14, 0.02, 0.99), (0.98, 0.10, -0.12))
                kid(me, x, y, 0.13, hands=(tuple(tuple(V3(p).lerp(V3(r), k)) for p, r in zip(HANG[0], L_)), HANG[1]), signs=(("rest", "point", k), "rest"), nod=mix(-0.18, 0.02, k), face=dict(gaze=(0.0, mix(0.3, -0.05, k)), smile=-0.10, lids=1.05 - blink(0.2)), hint=(0.45, 0.10, -0.90))
                key(2, (x, y, 1.12), 10, 0.6, 0.35, 1.4, 0.5, WARM)
                hero, wide = (x, y - 0.12, 1.18), 0.9
    elif w in ("stopped", "asked", "every"):
        town(1.0)
        if w == "stopped":
            k = ease(t, T("stopped1") - 0.25, T("stopped1") + 0.10)
            ey.set(IN, lids=mix(1.0 - 0.9 * wink(t0 + 0.12), 0.90, k) - 0.12 * ease(t, T("stopped1") + 0.5, t1), gaze=mix3((0.10, -0.42), (0.0, -0.34), k), wide=-0.6 * k)
        elif w == "asked":
            k = ease(t, T("asked1") - 0.30, T("asked1") + 0.15)
            q = ease(t, T("asked1") + 0.45, T("asked1") + 1.15)
            ey.set(IN, lids=1.0 - 0.9 * wink(t0 + 0.30) - 0.10 * q + 0.02 * S(30 * t) * q, gaze=(0.06 * S(2.1 * t), -0.40), wide=0.9 * k, wet=q, sad=0.8 * q, tear=max(0.02, q * mix(0.35, 1.25, ease(t, T("her1") - 0.2, t1))) if q > 0.05 else None)
        else:
            ey.set(IN, lids=0.90 - 0.9 * wink(T("every3") + 1.05, 0.16), gaze=(0.45 * S(1.5 * (t - t0)) - 0.1, -0.42 + 0.10 * S(2.6 * t)), sad=0.45, wide=0.2)
        hero, wide = (0, 36, 26.4), 3.0
    elif w == "others":
        town(1.0)
        k = ease(t, T("others1") - 0.45, T("others1") + 0.10)
        if k < 1:
            ey.set(IN @ tr((0.0, 0.0, 0.10 * k)), lids=0.80 * (1 - k), gaze=(0.0, -0.3), wide=-0.5, back=0.16 * k)
        n = ease(t, T("others1") + 0.05, T("others1") + 0.27) + ease(t, T("others1") + 0.50, T("others1") + 0.72) + ease(t, T("others1") + 0.95, T("others1") + 1.17)
        tp.set(IN, n)
        P = la.set(("LET", "US", "OUT"))
        hero, wide = (0, 35, 26), 4.0
    # ================================================================ once before
    elif w in ("opened", "bad", "gotout", "slammed", "inside"):
        light(ROOM, x=0.60)
        rm.set(True, 1.0 if w in ("opened", "bad", "inside") else mix(1.0, 0.45, ease(t, t0, t0 + 1.4)) if w == "gotout" else mix(0.45, 0.8, e_))
        a = dict(opened=1.32 * ease(t, T("opened1") - 0.05, T("opened1") + 1.00), bad=1.55, gotout=1.62, inside=0.0).get(w)
        if w == "slammed":
            a = 1.55 * (1 - ease(t, T("slammed1") - 0.12, T("shut1") - 0.10) ** 1.6)
        j = 0.0
        if w == "slammed" and t > T("shut1") - 0.10:
            q = t - T("shut1") + 0.10
            j = 0.006 * math.exp(-9 * q) * S(60 * q)
        X = rm.AT @ tr((0, 0, j))
        ch.set(X, a, name=False, glow=w == "inside" or (w == "slammed" and t > T("shut1") - 0.10))
        hin = X @ tr((0, -M.CD - M.WALL, M.CH))
        d, n_ = V3((0, C(a), S(a))), V3((0, -S(a), C(a)))
        for h, s in ((hr, -1), (hl, 1)):
            if w == "opened":
                k = ease(t, t0 - 0.1, T("opened1") - 0.08)
                go = ease(t, T("opened1") + 1.15, T("opened1") + 1.5)
                at_ = d * (0.925 - 0.125 * ease(a, 0.05, 0.42) + 0.14 * (1 - k) + 0.50 * go) + n_ * (-0.032 - 0.05 * (1 - k)) + V3((s * 0.215, 0, 0))
                Fd, p_ = (d * -0.995 + n_ * -0.03 + V3((-s * 0.10, 0, 0))).normalized(), (n_ * 0.995 + d * -0.03).normalized()      # the fingers hook under the edge of the lid
                h.set(hin @ B.grip(at_, Fd, p_), (0.03, 0.03, 0.04, 0.06), 0.25, sleeve=hin @ B.grip(at_, V3((-s * 0.34, -0.80, -0.36 - 0.10 * a)).normalized(), V3((0, -0.41, 0.91)).normalized()))
            if w == "slammed":
                k = ease(t, T("shut1") + 0.55, T("shut1") + 1.0)
                at_ = d * 0.700 + n_ * (0.050 + 0.10 * k) + V3((s * (0.19 + 0.10 * k), 0, 0)) + V3((0, 0.18 * k, 0.05 * k))
                Fd, p_ = (d * -0.62 + n_ * -0.05 + V3((-s * 0.78, 0, 0))).normalized(), (n_ * -0.99 + d * 0.03).normalized()        # elbows out, all her weight on it
                h.set(hin @ B.grip(at_, Fd, p_), (0.06, 0.06, 0.08, 0.12), 0.10, sleeve=hin @ B.grip(at_, V3((-s * 0.80, -0.26, -0.54)).normalized(), V3((-s * 0.50, 0.0, 0.86)).normalized() * -1))
        if w == "bad":
            u = mo.u
            L = []
            rise = ease(t, t0 + 0.6, t1 + 0.3)
            for i in range(420):
                x, y, z = -0.40 + 0.80 * u[i][0], -0.30 + 0.60 * u[i][1], 0.05 + 0.33 * u[i][2] + (0.55 * rise * u[i][5] if u[i][4] > 0.45 else 0.0)
                p = V3((x + 0.03 * S(7 * t + 9 * u[i][3]), y + 0.03 * S(8 * t + 6 * u[i][4]), z + 0.03 * S(6 * t + 5 * u[i][5])))
                L.append((X @ M.RI.place(p, (S(5 * t + 9 * u[i][3]), C(4 * t + 7 * u[i][4]), 0.8), (C(3 * t + i), S(3 * t + i), 0.1), 0.045 * (0.6 + 0.7 * u[i][5])), t * 26 + 4 * u[i][0]))
            mo.set(L)
        if w == "gotout":
            mo.stream(t - t0 + 0.9, lambda u: (OX - 2.9 * u ** 1.3, 0.30 * S(5 * u), 0.95 + 0.95 * min(1, 2.2 * u) - 0.15 * u), 0.85)
        if w == "slammed":
            mo.stream(t - t0 + 2.6, lambda u: (OX - 2.9 * u ** 1.3, 0.30 * S(5 * u), 0.95 + 0.95 * min(1, 2.2 * u) - 0.15 * u), 0.85)
        dk = dict(gotout=mix(1.0, 0.55, e_), slammed=mix(0.55, 0.8, e_)).get(w, 1.0)
        F(1, (OX - 2.85, 0, 1.75), (OX + 0.4, 0.2, 0.6), 1.3, 95 * dk, PALE), F(2, (OX + 1.4, 2.3, 2.2), (OX, 0, 0.9), 1.0, 20 * dk, WARM)
        if w == "bad":
            F(3, (OX - 0.35, 0.75, 2.45), (OX, 0.0, 0.85), 0.5, 42, PALE)
        if w == "inside":
            m["_sun"].default_value = 2.6
            F(1, (OX - 2.85, 0, 1.75), (OX + 0.4, 0.2, 0.6), 1.3, 34, COOL), F(2, (OX + 0.35, 1.5, 1.4), (OX, 0.37, 0.88), 0.5, 3.0, PALE)
        hero, wide = (OX, dict(bad=0.0, gotout=-0.05).get(w, 0.30), 0.95), 1.0
    # ================================================================ this morning
    elif w in ("morning", "whole", "hand", "need"):
        a = 0.0 if w == "morning" else 0.62 * ease(t, T("whole1") + 0.05, T("whole1") + 3.0) if w == "whole" else 0.95
        n = ease(a, 0.0, 0.32)
        light(NIGHT, OPEN, n, d=mix3((0.0, -0.82, -0.57), (0.12, -0.52, -0.84), n), big=0.05, x=0.10 * (1 - n))
        ch.set(IN, a, True, day=False)
        M.show([ch.block], a < 0.02)
        st.lit = a >= 0.02
        m["_win"].default_value, m["_word"].default_value, m["_nail"].default_value = mix(1.6, 0.05, n), mix(0.85, 1.6, n), mix(2.0, 0.1, n)
        for q, p in zip(st.lamps, tn.lp):
            q.location, q.data.energy = (p[0], p[1], p[2] - 0.25), 60 * (1 - n)
        if w in ("morning", "whole"):
            up = dict(nod=-0.22 - 0.16 * n)
            kid(me, 0.10, -16.9, PI + 0.05, nod=-0.18 - 0.26 * n, head=0.10 * S(0.9 * t), hands=(HANG[0], HANG[1]))
            kid(fk["k0"], -0.78, -15.8, PI - 0.05, nod=-0.18 - 0.22 * n), kid(fk["k1"], 1.10, -15.4, PI + 0.06, nod=-0.18 - 0.22 * n)
            grown(fk["mum"], -1.15, -14.4, PI - 0.04, face=up), grown(fk["man"], 0.55, -13.8, PI + 0.02, face=up), grown(fk["old"], 1.95, -14.1, PI + 0.10, face=up)
            key(2, (0.1, -16.4, 1.0), 30 * (1 - 0.6 * n), 0.7, 1.0, 2.8, 1.2, COOL)
            hero, wide = mix3((0.1, -16.6, 1.1), (0, 5, 14), 0.25 + 0.6 * n), 2.0
        else:
            k = ease(t, t0 - 0.2, T("out3") + 0.35) if w == "hand" else 1.0
            W_ = V3((0.0, 29.5, 4.4 + 46.0 * (1 - k) + 0.12 * S(1.3 * t)))
            Fd, n_ = V3((0.0, -0.985, -0.17)).normalized(), V3((0.0, -0.17, 0.985)).normalized()
            c_ = 0.16 + 0.04 * S(1.7 * t)
            hr.set(B.grip(W_, Fd, n_) @ X4(K_), (c_, c_ + 0.03, c_ + 0.08, c_ + 0.14), 0.16, sleeve=B.grip(W_, V3((0.0, -0.10, -0.995)).normalized(), V3((0.0, -0.995, 0.10)).normalized()) @ X4(K_))
            if w == "hand":
                kid(me, 0.35, -2.2, PI + 0.03, nod=-0.28, hands=mixh(HANG, OUTW, 0.25 * (1 - k)))
                key(2, (0.35, -2.2, 0.9), 10, 0.7, 0.8, 2.0, 1.0, PALE)
                hero, wide = (0.3, 6.0, 3.0), 2.4
            else:
                d = 1.05 * (t - t0) * 0.8
                y = min(11.55, 10.1 + d)
                go = ease(y, 10.9, 11.55)
                kid(me, 0.30, y, PI, step=d if y < 11.54 else 0.0, nod=-0.12, hands=(HANG[0], tuple(tuple(V3(p).lerp(V3(r), go)) for p, r in zip(HANG[1], ((0.150, -0.420, 1.240), (0.02, -0.55, 0.83), (-0.05, -0.83, -0.55))))), signs=("rest", ("rest", "open", go)))
                key(2, (0.30, y, 0.9), 9, 0.7, 0.7, 1.8, 0.8, PALE)
                hero, wide = (0.2, 11.8, 1.3), 1.5
    else:                                                       # out of the box
        light(((0.34, 0.31, 0.28), (0.25, 0.24, 0.24), 2.2, (1.0, 0.93, 0.80), 0.10, 1.0), d=(0.42, -0.62, -0.66), big=0.06)
        ch.set(IN, 1.15, False, name=True, glow=True)
        m["_paint"].default_value, m["_sun"].default_value = 0.10, 3.0
        tt.matrix_world = tr((0, 0, -3.02))
        x, y, z = PALM
        W_ = V3((x - 5.6, y, z - PZ))                           # her left hand: the wrist to the right of the picture, the fingers to the left
        hl.set(B.grip(W_, V3((1, 0, 0.03)).normalized(), V3((-0.03, 0, 1)).normalized()) @ X4(K_), (0.22, 0.24, 0.30, 0.38), 0.10)
        kid(me, x + 0.10, y + 0.10, 0.06, z=z, nod=-0.10, head=-0.15 * (1 - e_) if w == "look" else 0.0)
        key(2, (x, y, z + 0.9), 10, 0.7, 0.8, 2.0, 1.0, PALE)
        F(3, (30, 120, 60), (0, 37, 15), 20, 26000, PALE)
        hero, wide = mix3((x, y, z + 1.0), (0, 38, 15), 0.10 if w == "look" else ease(t, t0, T("hope1") - 0.2) if w == "name" else 1.0), 2.0 if w == "look" else 4.0
    if w not in ("morning", "whole", "hand", "need") and st.__dict__.get("lit"):
        st.lit = False
        M.show([ch.block], ch.mode)
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * 1.7 / wide
    d.focus_distance = focus(st, f)


K_ = 100.0
PZ = 1.63                                                       # how high her palm is over her wrist where I stand


def movers(st):
    import bpy
    import coffer as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    fam = lambda o: [q for q in M.fam(o) if q.type != "EMPTY"]    # noqa: E731
    d = dict(me=list(g["me"].objs()), handr=[g["hr"].h.ob] + fam(g["hr"].sl), handl=[g["hl"].h.ob] + fam(g["hl"].sl), eye=fam(g["ey"].e), mirror=fam(g["mi"]))
    for k in ("man", "old"):
        d[k] = list(g["fk"][k].objs())
    d["mum"] = M_objs(g["fk"]["mum"])
    d["k0"], d["k1"] = list(g["fk"]["k0"].objs()), list(g["fk"]["k1"].objs())
    return d, ("cf_shaft", "cf_slot", "cf_block", "cf_day", "cf_inn", "cf_mo", "cf_td", "cf_tp", "cf_tc")


def M_objs(p):
    import belfry
    return [o for o in belfry.objs_(p) if o.type != "EMPTY"]

CAPS = [("0+12.15", "0+17.49", 1660), ("0+48.20", "0+49.71", 1660), ("0+60.17", "0+62.95", 380), ("0+71.33", "0+74.67", 380), ("0+108.08", "end", 1660)]
RIDE = [("0", "night1-0.10", 0.0)]
CHOICES = [dict(id="c1", title="WHAT DO YOU DO?", a="KNOCK ON THE LID", b="WRITE IT A LETTER", wrong="a", rewind="rw1", again="e1-0.10"),
           dict(id="c2", title="WHAT DO YOU WRITE?", a="LET US OUT", b="ARE YOU OKAY?", wrong="a", rewind="rw2", again="g1-0.10")]
BLACK = [("got1+1.60", "rw1"), ("got2+1.60", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+1.75", "rw2")]
PAIRS = [("me", "k0"), ("me", "k1"), ("me", "mum"), ("me", "man"), ("me", "old"), ("k0", "k1"), ("k0", "mum"), ("k1", "man"), ("k0", "man"), ("k1", "mum"), ("mum", "man"), ("man", "old"), ("me", "handr"), ("me", "handl"), ("me", "mirror")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.4, fadein=0.01, **k):
    """Our sun is a keyhole: bars 0..11 of 1.5 s; 8 to 11 have the light in them."""
    return ("tune117", at, to, vol, dict(loop=False, start=0.02 + 1.5 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.6, fadein=0.05, **k):
    """The size of the box, bars 0..3 of 3.8 s."""
    return ("low117", at, to, vol, dict(loop=False, start=0.02 + 3.8 * bar, fade=fade, fadein=fadein, **k))


AIR = lambda n, a, b, v, start=0.0, **k: (n, a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MIX = [
    # the sun, and what looks in
    AIR("town117", "0", "leans1+0.40", 0.24), tune("0", "leans1-0.10", 0.21, 0, 0.5), one("lean117", "leans1+0.62", 2.5, 0.62, 1.00, fade=0.6), AIR("night117", "leans1+0.40", "0+7.79", 0.20, 3.0),
    low("leans1+0.30", "b1-0.20", 0.24, 0, 0.5, 0.4), one("blink117", "looks1+0.64", 0.95, 0.46, 0.06), one("blink117", "0+7.32", 0.95, 0.26, 0.06),
    # nobody talks about it
    AIR("town117", "0+7.79", "0+20.97", 0.23, 4.0), tune("b1-0.15", "letters1-0.30", 0.17, 0, 0.4), low("letters1-0.35", "b2-0.10", 0.19, 1, 0.4, 0.3), tune("b2-0.10", "mirror1-0.75", 0.17, 4, 0.3),
    one("mirror117", "0+15.12", 1.5, 0.62, 0.05), low("mirror1-0.30", "notsky1-0.12", 0.18, 2, 0.3, 0.4), low("notsky1-0.05", "o1-0.20", 0.27, 3, 0.4, 0.1),
    # tonight, on our roof
    AIR("night117", "0+20.97", "0+29.21", 0.20, 1.0), one("rungs117", "0+21.02", 2.3, 0.44, 0.05, fade=0.4), tune("o1-0.10", "back1-0.40", 0.13, 4, 0.3), low("back1-0.30", "c1-0.30", 0.23, 0, 0.3, 0.3),
    one("blink117", "blinked1+0.04", 0.95, 0.72, 0.06),
    AIR("night117", "c1-0.26", "w1-0.10", 0.15, 6.0), tune("c1-0.28", "w1-0.10", 0.24, 4, 0.1), low("c1-0.10", "w1-0.20", 0.12, 1, 0.3, 0.4),
    # knock, knock, knock
    AIR("night117", "w1-0.10", "0+38.71", 0.18, 2.0), low("w1-0.05", "three1-0.10", 0.17, 1, 0.3, 0.2), one("knock117", "three1+0.03", 1.80, 0.92, 0.04, fade=0.3),
    AIR("room117", "0+38.71", "0+41.42", 0.26, 1.0), one("tiny117", "knocks1+0.02", 1.2, 0.62, 0.04), low("w2-0.05", "0+41.40", 0.15, 2, 0.1, 0.3), one("grab117", "knocks1+0.78", 0.72, 0.60, 0.30, fade=0.1),
    one("shake117", "0+41.42", 3.05, 0.90, 0.02, fade=0.1), low("got1-0.08", "rw1", 0.34, 3, 0.1), one("vhs_rewind", "rw1", 1.6, 0.5),
    # a letter as large as a football field
    AIR("night117", "rw1", "c2-0.26", 0.19, 4.0), one("lamp117", "wrote1+0.42", 1.2, 0.66, 0.05), tune("wrote1+0.20", "e2-0.10", 0.20, 6, 0.5, 0.2), one("walk_leaves", "0+48.22", 1.45, 0.11, 0.0, fade=0.2),
    tune("e2-0.05", "c2-0.28", 0.15, 4, 0.2),
    AIR("night117", "c2-0.26", "w3-0.10", 0.15, 9.0), tune("c2-0.28", "w3-0.10", 0.24, 4, 0.1), low("c2-0.10", "w3-0.20", 0.12, 3, 0.3, 0.4),
    # LET US OUT
    AIR("night117", "w3-0.10", "rw2", 0.18, 2.0), one("words117", "wrote3-0.25", 2.4, 0.50, 0.04, fade=0.5), low("stopped1-0.35", "w4-0.10", 0.26, 2, 0.3, 0.2), one("tape117", "others1+0.06", 2.1, 0.80, 0.05, fade=0.4),
    low("got2-0.08", "rw2", 0.36, 3, 0.1), one("lanterns_out", "got2+0.25", 1.3, 0.34, 0.0, fade=0.1), one("vhs_rewind", "rw2", 1.6, 0.5),
    # ARE YOU OKAY
    AIR("night117", "rw2", "0+81.58", 0.18, 5.0), one("words117", "wrote4-0.05", 2.5, 0.50, 0.04, fade=0.5), tune("okay1+0.75", "asked1-0.40", 0.18, 8, 0.3, 0.05), low("asked1-0.35", "her1+0.60", 0.15, 1, 0.5, 0.4),
    one("tear117", "0+77.52", 2.4, 0.56, 1.30, fade=0.5), one("drop117", "rained1+0.02", 1.5, 0.62, 0.04), AIR("rain117", "rained1+0.05", "0+81.58", 0.36, 1.0), tune("rained1+0.60", "salty1+1.55", 0.17, 8, 0.4, 0.1),
    # once before
    AIR("room117", "0+81.58", "0+91.57", 0.22, 5.0), low("h1-0.10", "bad1-0.50", 0.17, 1, 0.4, 0.2), one("lid117", "opened1-0.02", 2.3, 0.62, 0.05, fade=0.4), AIR("moths117", "0+84.03", "0+87.10", 0.38, 1.0),
    low("bad1-0.45", "slammed1-0.25", 0.27, 3, 0.4, 0.2), one("burst117", "0+87.06", 3.0, 0.70, 0.0, fade=0.5), one("slam117", "shut1-0.09", 2.6, 1.00, 0.05, fade=0.6),
    AIR("room117", "0+91.57", "0+93.78", 0.12, 2.0), tune("thing1-0.30", "every3-0.30", 0.18, 8, 0.4, 0.05),
    # she only came to see
    AIR("night117", "0+93.78", "0+98.38", 0.19, 7.0), tune("every3-0.15", "i1-0.40", 0.17, 0, 0.6), one("blink117", "every3+1.03", 0.95, 0.30, 0.06), one("blink117", "still1+0.46", 0.95, 0.50, 0.06),
    # this morning
    AIR("town117", "0+98.38", "whole1+0.20", 0.17, 2.0), low("i1-0.10", "whole1-0.05", 0.21, 0, 0.3, 0.3), one("sky117", "whole1+0.10", 5.2, 0.98, 0.10, fade=1.4), AIR("room117", "whole1+0.60", "end", 0.17, 6.0, fadein=1.2),
    one("hand117", "out3+0.28", 2.9, 0.50, 1.30, fade=0.6), tune("s1_e+0.15", "hope1-0.35", 0.28, 8, 0.3, 0.05), one("hope117", "hope1+0.03", 1.82, 0.95, 0.04, fade=0.12),
]
SOUND = dict(drone=[("0", 0.02), ("leans1", 0.07), ("b1", 0.02), ("letters1", 0.05), ("notsky1", 0.09), ("o1", 0.03), ("back1", 0.07), ("w1", 0.05), ("got1", 0.10), ("e1", 0.0), ("w3", 0.03), ("stopped1", 0.10), ("g1", 0.0), ("opened1", 0.05), ("bad1", 0.10),
                     ("slammed1", 0.06), ("shut1", 0.0), ("morning1", 0.05), ("whole1", 0.0)],
             booms=[("leans1+0.62", 0.24), ("lid1+0.02", 0.24), ("blinked1+0.04", 0.20), ("three1+0.70", 0.24), ("0+41.44", 0.30), ("shut1-0.09", 0.36), ("whole1+0.10", 0.34), ("out3+0.28", 0.20)], heart=[("c1", "w1-0.10"), ("c2", "w3-0.10")], sting=[])
EP = dict(
    slug="keyhole", look="serrure", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=CHOICES,
    gap=0.55,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="Our sun is a keyhole. ... And every night, something leans down, and looks in.", pre=0.30, post=0.45, marks={"sun1": "sun", "keyhole1": "keyhole", "night1": "night", "leans1": "leans", "looks1": "looks"}),
        dict(id="a2", text="That's why it gets dark.", post=0.60, marks={"dark1": "dark"}),
        dict(id="b1", text="Nobody in my town talks about it. And nobody talks about the letters in the sky.", post=0.45, marks={"nobody1": "Nobody", "letters1": "letters", "sky1": "sky"}),
        dict(id="b2", text="They're backwards. ... So I brought a mirror.", post=1.30, marks={"backwards1": "backwards", "mirror1": "mirror"}),
        dict(id="b3", text="That's not a sky. ... It's a lid.", post=0.55, marks={"notsky1": "not", "lid1": "lid"}),
        dict(id="o1", text="So tonight, I climbed up on our roof. And I looked back. ... And it blinked. ... So, what would you do?", post=0.45, marks={"climbed1": "climbed", "back1": "back", "blinked1": "blinked", "what1": "what"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="So I knocked. ... Three times.", pre=0.1, post=0.55, marks={"knocked1": "knocked", "three1": "Three"}),
        dict(id="w2", text="You know what you do with a box that knocks? ... You shake it.", post=0.30, marks={"box1": "box", "knocks1": "knocks", "shake1": "shake"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="So I wrote it a letter. On the football field, in lanterns. As big as I could.", post=0.45, marks={"wrote1": "wrote", "field1": "field", "lanterns1": "lanterns", "big1": "big"}),
        dict(id="e2", text="But I only had enough for three words.", post=0.50, marks={"enough1": "enough", "words1": "words"}),
        dict(id="c2", hold=6.0),
        dict(id="w3", text="So I wrote, LET US OUT. ... And it stopped blinking.", pre=0.1, post=0.55, marks={"wrote3": "wrote", "out1": "out", "stopped1": "stopped"}),
        dict(id="w4", text="That's what the others had said.", post=0.35, marks={"others1": "others", "said1": "said"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="g1", text="So I wrote, ARE YOU OKAY. ... Nobody had ever asked her that.", post=0.60, marks={"wrote4": "wrote", "okay1": "okay", "asked1": "asked", "her1": "her"}),
        dict(id="g2", text="And it rained. ... And the rain was salty.", post=0.65, marks={"rained1": "rained", "salty1": "salty"}),
        dict(id="h1", text="She had opened this box once before. Everything bad in the world was in it. And everything bad got out.", post=0.50, marks={"opened1": "opened", "bad1": "bad", "gotout1": "got"}),
        dict(id="h2", text="She slammed it shut, just in time. So that one thing would stay inside.", post=0.55, marks={"slammed1": "slammed", "shut1": "shut", "thing1": "thing", "inside1": "inside"}),
        dict(id="h3", text="And every night, she only came to see if we were still here.", post=0.75, marks={"every3": "every", "still1": "still"}),
        dict(id="i1", text="This morning, the sun didn't come up. ... The whole sky did.", post=1.00, marks={"morning1": "morning", "didnt1": "didn't", "whole1": "whole"}),
        dict(id="s1", voice="pan117", text="It's bad out here. ... I need you now.", post=0.80, marks={"out3": "out", "need1": "need"}),
        dict(id="j1", text="I looked back at the box. There's a name on it. ... It says, HOPE.", post=1.10, marks={"look3": "looked", "name1": "name", "hope1": "HOPE"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

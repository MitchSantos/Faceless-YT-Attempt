"""Nightmare Minutes EP109, decision video: never pull a loose thread. No gore, nobody is hurt, and whatever is at the other end is only ever seen by its sleeves.
Rule for the pictures: MUSTARD YELLOW is the wool of my sweater, wherever it goes."""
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


SHOTS = (("0", "b1-0.20", "hook"), ("b1-0.20", "stairs1-0.28", "room"), ("stairs1-0.28", "slot1-0.81", "stairs"), ("slot1-0.81", "b2-0.14", "slot"), ("b2-0.14", "one1-0.18", "short"),
         ("one1-0.18", "b3-0.10", "one"), ("b3-0.10", "o1-0.28", "two"),
         ("o1-0.28", "fall1-0.56", "old"), ("fall1-0.56", "foot1-0.77", "spider"), ("foot1-0.77", "o2-0.19", "foot"), ("o2-0.19", "cute1-0.82", "again"), ("cute1-0.82", "c1-0.26", "cute"),
         ("c1-0.26", "w1-0.10", "ask1"), ("w1-0.10", "quiet1-0.47", "cut"), ("quiet1-0.47", "breaks1-1.14", "quiet"), ("breaks1-1.14", "fix1-0.46", "breaks"), ("fix1-0.46", "got1-0.10", "fix"),
         ("got1-0.10", "rw1", "got1"), ("rw1", "e1-0.10", "ask1b"), ("e1-0.10", "bye1-0.22", "tied"), ("bye1-0.22", "e2-0.13", "bye"),
         ("e2-0.13", "stump1-0.11", "did"), ("stump1-0.11", "down1-1.20", "stump"), ("down1-1.20", "v1-0.13", "down"), ("v1-0.13", "e3-0.22", "clever"),
         ("e3-0.22", "slot2-0.59", "wasnt"), ("slot2-0.59", "e4-0.21", "slot2"), ("e4-0.21", "lamp1-0.26", "more"), ("lamp1-0.26", "fridge1-0.21", "lamp"), ("fridge1-0.21", "bro1-0.20", "fridge"), ("bro1-0.20", "c2-0.29", "bro"),
         ("c2-0.29", "w2-0.10", "ask2"), ("w2-0.10", "four1-0.15", "held"), ("four1-0.15", "won1-0.26", "pulled"), ("won1-0.26", "here1-0.28", "won"), ("here1-0.28", "got2-0.01", "here"),
         ("got2-0.01", "rw2", "got2"), ("rw2", "f1-0.10", "ask2b"), ("f1-0.10", "end1-0.23", "tied2"), ("end1-0.23", "when1-0.28", "end"), ("when1-0.28", "itself1-0.16", "when"), ("itself1-0.16", "v2-0.10", "itself"),
         ("v2-0.10", "g1-0.25", "clever2"), ("g1-0.25", "g2-0.34", "week"), ("g2-0.34", "loose1-0.28", "new"), ("loose1-0.28", "end", "loose"))
RX, OX, SX = 40.0, 80.0, 120.0                                  # as in skein.py
SLZ = 0.90                                                      # the mail slot
A1 = ((-0.25, -0.05, 1.42), (0.35, 2.60, 0.98), 25)
A2 = ((0.05, -0.30, 1.45), (0.02, 2.60, 1.00), 25)
ME = (0.0, 1.20)                                                # where I stand in my room


def shot(T, t):
    for a, b, k in SHOTS:
        if t < T(b) or k == SHOTS[-1][2]:
            return k, T(a), T(b)


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="loosethread"))
    A = dict(
        hook=[("0", (RX + 0.02, -0.55, 1.24), (RX + 0.12, 1.2, 0.92), 41), ("back1-0.10", (RX + 0.02, -0.40, 1.23), (RX + 0.12, 1.2, 0.94), 42), ("back1+0.25", (RX + 0.03, -0.62, 1.24), (RX + 0.26, 1.2, 0.94), 37), ("1", (RX + 0.03, -0.62, 1.24), (RX + 0.28, 1.2, 0.94), 37)],
        room=[("0", (RX + 0.16, 0.30, 0.42), (RX + 0.86, 3.0, 0.34), 25), ("1", (RX + 0.52, 1.35, 0.30), (RX + 0.95, 3.4, 0.36), 25)],
        stairs=[("0", (-1.70, 5.30, 1.55), (-2.12, 2.2, 2.20), 22), ("1", (-1.62, 5.32, 1.35), (-1.98, 4.10, 0.42), 22)],
        slot=[("0", (-0.95, 3.35, 0.95), (-0.35, 5.6, 0.72), 27), ("slot1-0.15", (-0.10, 4.35, 1.05), (0.0, 5.6, 0.86), 33), ("1", (0.05, 4.62, 1.02), (0.0, 5.6, 0.89), 38)],
        short=[("0", (RX + 0.10, -0.35, 1.25), (RX + 0.12, 1.2, 0.97), 34), ("1", (RX + 0.12, -0.18, 1.25), (RX + 0.13, 1.2, 1.00), 36)],
        one=[("0", (RX + 0.05, 0.00, 1.22), (RX + 0.03, 1.2, 1.09), 42), ("1", (RX + 0.05, 0.05, 1.22), (RX + 0.03, 1.2, 1.09), 42)],
        two=[("0", (RX + 0.0, -0.45, 1.20), (RX + 0.0, 1.2, 0.95), 32), ("1", (RX + 0.0, -0.36, 1.20), (RX + 0.0, 1.2, 0.95), 32)],
        old=[("0", (SX + 0.30, -4.50, 1.40), (SX - 0.15, 0.3, 0.88), 26), ("1", (SX - 0.10, -3.05, 1.00), (SX - 0.42, 0.2, 0.62), 28)],
        spider=[("0", (SX + 0.05, -1.95, 0.78), (SX - 0.62, -0.25, 0.36), 31), ("spider1-0.35", (SX + 0.02, -1.80, 0.60), (SX - 0.52, -0.30, 0.22), 33), ("1", (SX - 0.12, -1.40, 0.42), (SX - 0.68, -0.32, 0.22), 36)],
        foot=[("0", (SX - 0.38, -1.12, 0.40), (SX - 0.72, -0.33, 0.215), 42), ("in1-0.10", (SX - 0.38, -1.08, 0.40), (SX - 0.72, -0.33, 0.220), 43), ("1", (SX - 0.30, -1.22, 0.42), (SX - 0.62, -0.36, 0.170), 41)],
        again=[("0", (SX + 0.15, -1.60, 0.78), (SX - 0.68, -0.28, 0.36), 33), ("1", (SX + 0.10, -1.48, 0.74), (SX - 0.70, -0.28, 0.38), 34)],
        cute=[("0", (SX - 0.02, -0.98, 0.70), (SX - 0.93, -0.27, 0.62), 40), ("1", (SX - 0.06, -0.93, 0.70), (SX - 0.93, -0.27, 0.62), 41)],
        ask1=[("0", (-0.25, -0.12, 1.42), *A1[1:]), ("1", *A1)],
        ask1b=[("0", *A1), ("1", *A1)],
        cut=[("0", (0.02, 1.22, 1.16), (0.30, 2.32, 0.94), 40), ("cut1+0.20", (0.02, 1.24, 1.16), (0.30, 2.32, 0.94), 40), ("1", (0.02, 1.16, 1.18), (0.30, 2.36, 0.98), 37)],
        quiet=[("0", (0.55, 0.55, 1.45), (-0.10, 5.6, 0.92), 26), ("1", (0.45, 1.05, 1.40), (-0.06, 5.6, 0.92), 27)],
        breaks=[("0", (0.22, 4.25, 0.98), (0.0, 5.6, 0.92), 36), ("1", (0.12, 4.72, 0.94), (0.0, 5.6, 0.90), 40)],
        fix=[("0", (0.38, 4.05, 0.98), (0.02, 5.6, 0.82), 32), ("1", (0.42, 3.85, 0.96), (0.02, 5.45, 0.74), 31)],
        got1=[("0", (-0.10, 2.85, 1.12), (0.02, 5.6, 0.90), 27), ("got1+1.45", (-0.10, 2.55, 1.14), (0.0, 5.6, 0.95), 27), ("1", (-0.10, 2.50, 1.14), (0.0, 5.6, 0.95), 27)],
        tied=[("0", (-1.05, 2.15, 1.28), (1.05, 3.55, 0.62), 26), ("1", (-0.90, 2.25, 1.20), (1.10, 3.55, 0.62), 27)],
        bye=[("0", (-1.35, 0.85, 1.55), (0.45, 4.6, 0.78), 23), ("1", (-1.25, 1.05, 1.50), (0.15, 4.9, 0.80), 24)],
        did=[("0", (SX - 1.10, -2.60, 0.88), (SX - 1.47, -1.12, 0.38), 42), ("1", (SX - 1.12, -2.42, 0.82), (SX - 1.46, -1.12, 0.38), 42)],
        stump=[("0", (SX + 0.05, -3.35, 1.30), (SX - 0.82, -0.70, 0.36), 26), ("1", (SX + 0.10, -3.15, 1.22), (SX - 0.60, -0.60, 0.32), 26)],
        down=[("0", (SX + 0.55, -1.55, 0.72), (SX - 0.68, -0.24, 0.42), 40), ("1", (SX + 0.48, -1.42, 0.74), (SX - 0.70, -0.24, 0.42), 42)],
        clever=[("0", (SX + 0.12, -1.15, 2.05), (SX + 0.10, -0.22, -0.05), 32), ("1", (SX + 0.12, -1.02, 1.82), (SX + 0.10, -0.22, -0.05), 32)],
        wasnt=[("0", (0.48, 1.15, 1.30), (0.42, 2.60, 1.10), 34), ("1", (0.46, 1.32, 1.28), (0.42, 2.60, 1.13), 36)],
        slot2=[("0", (0.10, 4.35, 0.98), (0.0, 5.6, 0.88), 37), ("1", (0.08, 4.55, 0.96), (0.0, 5.6, 0.88), 38)],
        more=[("0", (0.55, 3.15, 0.34), (-0.02, 5.6, 0.72), 25), ("1", (0.60, 2.75, 0.40), (-0.05, 5.6, 0.70), 24)],
        lamp=[("0", (0.75, 2.75, 1.12), (2.18, 4.55, 1.16), 29), ("1", (0.80, 2.85, 1.12), (2.10, 4.60, 1.14), 29)],
        fridge=[("0", (0.55, 0.55, 1.30), (1.66, -1.80, 1.02), 27), ("1", (0.62, 0.40, 1.28), (1.62, -1.70, 1.02), 28)],
        bro=[("0", (0.35, 0.35, 1.30), (0.05, 2.60, 0.98), 27), ("1", (0.33, 0.55, 1.28), (0.02, 3.40, 0.96), 28)],
        ask2=[("0", (0.05, -0.40, 1.45), *A2[1:]), ("1", *A2)],
        ask2b=[("0", *A2), ("1", *A2)],
        held=[("0", (0.62, 5.22, 1.42), (-0.05, 2.90, 0.96), 21), ("1", (0.56, 5.30, 1.38), (-0.05, 2.90, 0.98), 21)],
        pulled=[("0", (-1.42, 0.20, 1.72), (0.15, 4.05, 0.84), 22), ("1", (-1.36, 0.02, 1.70), (0.10, 4.05, 0.84), 22)],
        won=[("0", (0.10, 4.70, 1.22), (0.0, 2.70, 1.12), 19), ("won1+0.90", (0.09, 4.62, 1.24), (0.0, 2.70, 1.14), 19), ("1", (0.08, 4.50, 1.26), (0.0, 2.70, 1.16), 20)],
        here=[("0", (0.52, 1.75, 1.42), (0.05, 5.8, 1.08), 25), ("1", (0.44, 2.05, 1.38), (0.05, 5.8, 1.10), 26)],
        got2=[("0", (0.05, 3.15, 1.30), (0.0, 5.8, 1.22), 25), ("got2+1.55", (0.05, 2.80, 1.32), (0.0, 5.8, 1.25), 25), ("1", (0.05, 2.76, 1.32), (0.0, 5.8, 1.25), 25)],
        tied2=[("0", (0.55, 1.10, 1.28), (0.05, 2.60, 0.98), 31), ("1", (0.50, 1.22, 1.24), (0.05, 2.60, 0.98), 32)],
        end=[("0", (0.12, 1.40, 1.18), (0.05, 2.30, 0.98), 37), ("when1-1.30", (0.12, 1.50, 1.17), (0.05, 2.30, 0.98), 38), ("1", (0.12, 1.42, 1.18), (0.05, 2.30, 0.92), 36)],
        when=[("0", (0.62, 3.05, 1.12), (-0.42, 5.45, 0.66), 26), ("1", (0.60, 3.15, 1.10), (-0.42, 5.45, 0.66), 26)],
        itself=[("0", (OX - 0.62, -0.30, 1.72), (OX - 0.02, -2.9, 0.98), 21), ("1", (OX - 0.50, -0.42, 1.66), (OX - 0.02, -2.9, 0.98), 22)],
        clever2=[("0", (0.24, 4.55, 0.98), (0.0, 5.6, 0.89), 38), ("1", (0.12, 4.85, 0.95), (0.0, 5.6, 0.89), 42)],
        week=[("0", (0.10, -0.55, 1.32), (0.12, 2.9, 0.86), 24), ("1", (0.12, -0.30, 1.30), (0.12, 2.9, 0.86), 24)],
        new=[("0", (RX + 0.02, -0.55, 1.24), (RX + 0.0, 1.2, 0.95), 32), ("1", (RX + 0.03, -0.42, 1.24), (RX + 0.02, 1.2, 0.97), 33)],
        loose=[("0", (RX + 0.06, 0.02, 1.08), (RX + 0.13, 0.98, 0.84), 44), ("but1-0.10", (RX + 0.06, 0.16, 1.05), (RX + 0.13, 0.98, 0.84), 48), ("1", (RX + 0.06, 0.13, 1.06), (RX + 0.13, 0.98, 0.84), 47)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        n0 = len(out)
        for i, (k, p, q_, ln, *r) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(r or (0.0,)), *(("cut",) if i == 0 and t0 > 0 else ()))))
        for i in range(n0 + 1, len(out)):                       # inside a shot the camera turns the short way round
            k, p, y, *z = out[i]
            out[i] = (k, p, y - 360 * round((y - out[i - 1][2]) / 360), *z)
    return out


def build(st):
    import bpy
    import birch as BI
    import nstage
    import skein as M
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
    st.make = dict(liv=lambda: M.Living(m), couch=lambda: M.Couch(m), lamp=lambda: M.Lamp(m), fr=lambda: M.Fridge(m), room=lambda: M.Room(m), out=lambda: M.Out(m), tale=lambda: M.Tale(m), man=lambda: M.Man(m), sp=lambda: M.Spider(m),
                   guest=lambda: M.Guest(m), me=lambda: M.me_(m), bro=lambda: M.bro_(m), dad=lambda: M.dad_(m), mom=lambda: M.mom_(m), sci=lambda: M.Scissors(m), cer=lambda: M.cereal(m), knot=lambda: M.knot(m, "yn_knot", 1.5),
                   ty=lambda: [M.Thread(f"yn_ty{i}", m["yn_yarn"]) for i in range(8)], tw=lambda: [M.Thread(f"yn_tw{i}", m["yn_white"]) for i in range(4)], tie=lambda: M.Tie(m), stw=lambda: M.StumpTie(m),
                   ch=lambda: [M.BS_.chair(m, None, (0, 0, -300), 0.0) for _ in range(2)])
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


WARM, PALE, COLD, ICE = (1.0, 0.80, 0.58), (1.0, 0.93, 0.85), (0.60, 0.76, 1.0), (0.74, 0.88, 1.0)


def animate(st, f):
    import birch as BI
    import skein as M
    from mathutils import Matrix, Vector as V3
    PI, S, C, G2 = math.pi, math.sin, math.cos, math.pi / 2
    tr, rot, B, TG = Matrix.Translation, Matrix.Rotation, M.B, M.TG
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    if w in ("ask1", "ask1b"):
        t = min(t, T("c1")) if w == "ask1" else T("c1")         # the picture stands still while we think
    if w in ("ask2", "ask2b"):
        t = min(t, T("c2")) if w == "ask2" else T("c2")
    u = t - t0 if t >= 0 else t
    cam = V3(f["cam"].translation)
    sc = st.sc
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
        calm()
    g = st.got
    lv, co, la, fr, rm, ou, tl, mn, sp, gu, me, br, da, mo, sci, ty, tw, tie, stw = (g[k] for k in ("liv", "couch", "lamp", "fr", "room", "out", "tale", "man", "sp", "guest", "me", "bro", "dad", "mom", "sci", "ty", "tw", "tie", "stw"))
    bowl, spoon = g["cer"]
    # ---- everything away
    me.wear(1, 1, 1), me.hide(), br.hide(), br.tied(False)
    da.pose(M.FAR, dict(lids=1, smile=0, jaw=0), None), mo.pose(M.FAR, dict(lids=1, smile=0, jaw=0, gaze=(0, 0)))
    co.set(), la.set(), fr.set(False), gu.set(), sci.set(), tie.set(), stw.set(), mn.set(), sp.set()
    for q in (*ty, *tw):
        q.lay()
    bowl.matrix_world = spoon.matrix_world = g["knot"].matrix_world = M.FAR
    for q in g["ch"]:
        q.location = (0, 0, -300)
    room_ = w in ("hook", "room", "short", "one", "two", "new", "loose")
    tale_ = w in ("old", "spider", "foot", "again", "cute", "did", "stump", "down", "clever")
    rm.set(room_), ou.set(w == "itself")
    if not (room_ or tale_ or w == "itself"):
        lv.set(True)
    else:
        lv.set(False)
    if not tale_:
        tl.set(False)
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.3) - 1.7) / 0.085)    # noqa: E731

    # ---- light
    def haze(c):
        if st.__dict__.get("fog") != c:
            st.fog = c
            BI.mist(c)

    def sun(e, col, d, big=0.05):
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, col, big
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def evening(x=0.35, b=0.95):
        """Indoors after dark: what is outside is outside."""
        st.sky((0.050, 0.085, 0.135), (0.020, 0.036, 0.080), 1.0)
        st.amb.default_value = b * 5.0
        sun(0.0, (1, 1, 1), (0, 0, -1))
        sc.view_settings.exposure = x
        haze((0.16, 0.22, 0.30))

    def wool(x=0.75):
        """The old story: a pale morning in a world that somebody has knitted."""
        st.sky((0.24, 0.34, 0.44), (0.16, 0.24, 0.36), 1.0)
        st.amb.default_value = 1.1
        sun(2.6, (1.0, 0.93, 0.84), (0.55, 0.55, -0.62), 0.20)
        sc.view_settings.exposure = x
        haze((0.20, 0.30, 0.42))

    def night(x=0.55):
        st.sky((0.075, 0.120, 0.200), (0.020, 0.036, 0.085), 1.0)
        st.amb.default_value = 1.75
        sun(0.7, (0.60, 0.72, 1.0), (0.35, 0.55, -0.75), 0.06)
        sc.view_settings.exposure = x
        haze((0.12, 0.18, 0.30))

    def key(k, q, e, side=0.7, up=0.7, dist=1.9, size=0.7, col=PALE):
        """A lamp beside the camera: side in radians (+ to the camera's right)."""
        q = V3(q)
        d = V3((cam.x - q.x, cam.y - q.y, 0)).normalized()
        s = V3((-d.y, d.x, 0))
        F(k, q + (d * C(side) + s * S(side)) * dist + V3((0, 0, up)), q, size, e, col)

    # ---- hands and people
    def own(L):
        """Hands in somebody's own frame, own right first: (wrist, fingers, palm) or a matrix."""
        def put(X):
            R = X.to_3x3().normalized()
            return tuple(None if q is None else X @ q if isinstance(q, Matrix) else B.grip(X @ V3(q[0]), (R @ V3(q[1])).normalized(), (R @ V3(q[2])).normalized()) for q in L)
        return put

    mix3 = lambda a, b, k: tuple(tuple(V3(p).lerp(V3(q), k)) for p, q in zip(a, b))    # noqa: E731
    fist = lambda i, at, along, out: TG.fist(i, tuple(at), tuple(along), tuple(out), 1.0)    # noqa: E731
    HANG = (((-0.235, -0.060, 0.80), (0.05, -0.16, -0.98), (0.98, 0.05, 0.05)), ((0.235, -0.060, 0.80), (-0.05, -0.16, -0.98), (-0.98, 0.05, 0.05)))

    def frame(p, x, y, turn, z, lean=0.0, how="stand"):
        return tr((x, y, z - (0.248 * p.k if how == "kneel" else 0.0))) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)

    def kid(p, x, y, turn=0.0, z=0.0, hands=None, signs=("rest", "rest"), how="stand", **kw):
        fc = dict(lids=1 - blink(0.0 if p is me else 1.3), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(kw.pop("face", {}))
        fc["lids"] += 0.09 if p is me and fc["lids"] > 0.5 else 0.0
        for h, q in zip(p.g.hands, signs):
            h.sign(*(q if isinstance(q, tuple) else (q,)))
        kw.setdefault("hint", (0.55, 0.35, -0.60))
        if hands:
            kw["hands"] = own(hands)(frame(p, x, y, turn, z, kw.get("lean", 0.0), how))
        (p.kneel if how == "kneel" else p.stand)(x, y, turn, z=z, face=fc, **kw)
        if p is br:
            br.M = frame(p, x, y, turn, z, kw.get("lean", 0.0), how)
        return frame(p, x, y, turn, z, kw.get("lean", 0.0), how)

    def big(who, x, y, turn=0.0, z=0.0, hands=None, walk=None, **kw):
        X = tr((x, y, z)) @ rot(turn, 4, "Z")
        fc = dict(lids=1 - blink(1.1 if who is da else 2.2), smile=0.1, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(kw.pop("face", {}))
        if walk is not None:
            kw = dict(M.BT.stride(walk, 1.0), **kw)
        kw["hands"] = own(hands)(X @ Matrix.Scale(1.02 if who is da else 1.0, 4)) if hands else kw.get("hands", (None, None))
        for h, c in zip(who.g.hands if hasattr(who, "g") else who.hands, kw.pop("curl", (None, None))):
            h.set(*(c or ((0.22, 0.26, 0.30, 0.36), 0.25)))
        who.pose(X, fc, None, **kw) if who is da else who.pose(X, fc, **kw)
        return X

    GRIP = ((1.02, 1.05, 1.08, 1.12), 0.85)
    dn = V3((0, 0, -1))
    SLOT, STX, CN = M.SLOT, M.STX, tr((1.55, 2.75, 0)) @ rot(-G2, 4, "Z")
    LAMP = tr((2.30, 4.55, 0))
    into = lambda x=0.0: [(x, SLOT.y - 0.02, SLOT.z - 0.004), (x * 0.9, SLOT.y + 0.14, SLOT.z - 0.012)]    # noqa: E731

    def wire(i, P, run=0.0, u0=0.0, u1=1.0, r=0.0040):
        ty[i].lay(P, r, run, u0, u1, 420)

    def hang(a, b, sag, n=7):
        """A line from a to b that hangs by `sag`."""
        a, b = V3(a), V3(b)
        return [tuple(a.lerp(b, i / n) - V3((0, 0, sag * 4 * (i / n) * (1 - i / n)))) for i in range(n + 1)]

    def rim(p, i, r=0.044, side=(0, 0, -1)):
        """Where the thread leaves sleeve i."""
        a, b = p.g.arms[i][1].matrix_world.translation, p.g.hands[i].root.matrix_world.translation
        d, v = (b - a).normalized(), V3(side)
        c = p.cut[i] if p.left_[1 + i] < 0.98 else b - d * 0.010
        return c + (v - d * d.dot(v)).normalized() * r

    def edge(p, a, b):
        """Where the thread leaves the body: a = round from the front, b = how much of the sweater is left."""
        q = M.VI._round(M.SK.JUMP, a, p.hem_at(b))
        return p.M @ V3((q.x * 1.045, q.y * 1.045, q.z))

    def stairs(sw=0.0):
        """From the upper floor down the stairs, along the floor, up to the slot."""
        P = [(STX + 0.10, 0.60, M.UP + 0.006), (STX + 0.12, 0.92, M.UP + 0.006)]
        for i in range(13, -1, -1):
            y, z = M.step(i)
            x = STX + 0.10 + 0.05 * S(1.3 * i)
            P.append((x, y + 0.030, z + 0.005))
            if i:
                P.append((x + 0.01 + sw * S(23 * t + i), y + 0.155, z - 0.110 + 0.4 * sw * C(19 * t + 2 * i)))
        return P + [(STX + 0.16, 4.80, 0.006), (-1.62, 4.98, 0.006), (-1.05, 5.06, 0.006), (-0.50, 5.10, 0.007), (-0.26, 5.20, 0.020), (-0.10, 5.42, 0.36)] + into()

    def house(open_=0.0, flap=0.0, couch=True, lamp=1.0, tied=0, fopen=0.0, kit=1.0):
        """The room downstairs. tied: how many things already hang on a thread (lamp, fridge)."""
        lv.set(True, open_, flap, lamp, kit)
        if couch:
            co.set(CN)
        la.set(LAMP, 24 * lamp, tied > 0)
        fr.set(True, fopen, tied > 1)

    hero, wide = (0.0, 0.0, 1.3), 1.0

    # ================================================================ never pull a loose thread
    def pulling(h):
        """I pull the thread; it pulls me. h: seconds since the film began (before 0: about to)."""
        q1, q2 = ease(h, 0.34, 1.30), ease(h, T("back1") - 0.03, T("back1") + 0.11)
        q0 = ease(h, -1.15, -0.45)                              # finger and thumb go to it
        z2 = max(0.0, h - T("back1") - 0.11)
        jolt = 0.05 * math.exp(-5 * z2) * S(26 * z2) if q2 >= 1 else 0.0
        me.wear(1, 1, 1 - 0.105 * q1 - 0.075 * q2)
        L0 = ((0.185, -0.255, 1.010), (-0.20, -0.93, 0.30), (-0.96, 0.20, 0.0))
        L1 = ((0.395 + jolt, -0.030 + jolt, 1.015), (0.86, 0.22, -0.38), (-0.35, 0.10, -0.93))
        a = V3((-0.235, -0.060, 0.80)).lerp(V3((0.060, -0.305, 0.950)), q0)
        a = a.lerp(V3((-0.165, -0.350, 1.035)), q1)
        G0 = fist(0, a, (0.30, -0.15, 0.94), (0.62, -0.74, -0.05))
        R1 = ((-0.215, -0.235, 1.085), (-0.10, -0.55, 0.82), (0.30, -0.85, -0.40))
        if q2 > 0:
            k = frame(me, 0, 0, 0, 0)
            N = B.grip(*(V3(q) for q in R1))
            G0 = tr(G0.translation.lerp(N.translation, q2)) @ G0.to_quaternion().slerp(N.to_quaternion(), q2).to_matrix().to_4x4()
        elif q0 < 1:
            N = B.grip(*(V3(q) for q in HANG[0]))
            G0 = tr(N.translation.lerp(G0.translation, q0) + V3((0, -0.05 * S(PI * q0), 0))) @ N.to_quaternion().slerp(G0.to_quaternion(), q0).to_matrix().to_4x4()
        lo = 1 - q2
        kid(me, M.RX + 0.05 * q2, ME[1] + 0.03 * q2, 0.05 + 0.24 * q2 + 0.3 * jolt, hands=(G0, mix3(L0, L1, q2)), signs=(("rest", "fist", q0) if q0 < 1 else ("fist", "open", q2), ("rest", "open", q2)), hint=(0.55, 0.30, -0.62),
            lean=0.05 * lo - 0.06 * q2, head=0.16 * lo + 0.42 * q2 * (1 - ease(h, T("back1") + 0.62, T("back1") + 0.86)), nod=0.20 * lo - 0.02 * q2 - 0.10 * q1 * lo, tilt=0.05 * q1 * lo - 0.06 * q2,
            face=dict(gaze=(0.30 * lo + 0.35 * q2 * (1 - ease(h, T("back1") + 0.55, T("back1") + 0.70)), -0.55 * lo), lids=(0.92 + 0.30 * q2) - blink(0.95) * lo, smile=0.18 * q1 * lo - 0.25 * q2, jaw=0.30 * q2 * (1 - 0.6 * ease(h, T("back1") + 0.5, T("back1") + 0.9))))
        c = rim(me, 1)
        A = me.M @ a
        X = M.RX
        q3 = ease(h, T("back1") - 0.16, T("back1") + 0.03)      # it goes tight
        slack = [c, c.lerp(A, 0.5) - V3((0, 0, 0.018 + 0.05 * q1 * (1 - q1))), A, A + V3((-0.010, -0.018, -0.16)), A + V3((0.010, -0.010, -0.50)), (X - 0.02, 0.905, 0.024), (X + 0.16, 0.86, 0.018), (X + 0.44, 1.10, 0.018), (X + 0.62, 1.75, 0.018),
                 (X + 0.84, 2.45, 0.018), (X + 0.92, 3.05, 0.008), (X + 0.98, 3.80, 0.008), (X + 1.05, 4.60, 0.008)]
        e = V3((X + 0.98, 3.80, 0.52))
        tight = [c.lerp(e, i / 11) for i in range(12)] + [V3((X + 1.05, 4.60, 0.40))]
        wire(0, [V3(p).lerp(q, q3) for p, q in zip(slack, tight)], 0.35 * q1 + 0.5 * q2 + 0.05 * max(0.0, h - T("back1")))
        return c

    if w in ("hook", "loose", "new"):
        evening()
        h = t if w == "hook" else t - T("end") if w == "loose" else -2.0
        if w == "new":
            q = ease(t, t0 + 0.25, T("new1") + 0.10) * (1 - ease(t, t1 - 0.50, t1 - 0.05))
            me.wear(1, 1, 1)
            L_ = ((0.300, -0.225, 0.990), (0.40, -0.80, 0.30), (-0.10, 0.25, 0.96))
            L0 = ((0.185, -0.255, 1.010), (-0.20, -0.93, 0.30), (-0.96, 0.20, 0.0))
            R_ = ((-0.300, -0.225, 0.990), (-0.40, -0.80, 0.30), (0.10, 0.25, 0.96))
            v = ease(t, t1 - 0.50, t1 - 0.05)
            kid(me, M.RX, ME[1], 0.05, hands=(mix3(HANG[0], R_, q), mix3(mix3(HANG[1], L_, q), L0, v)), signs=(("rest", "open", q), ("rest", "open", q)), lean=0.05 * v, head=0.16 * v, nod=0.24 * q + 0.20 * v,
                face=dict(gaze=(0.30 * v, -0.45 * q - 0.55 * v), lids=0.95 - blink(1.9), smile=0.55 * q + 0.10 * v))
            X = M.RX
            c = rim(me, 1)
            wire(0, [c, c + V3((0.004, -0.006, -0.12)), c + V3((-0.015, -0.010, -0.42)), (X + 0.12, 0.90, 0.024), (X + 0.24, 0.88, 0.018), (X + 0.44, 1.10, 0.018), (X + 0.62, 1.75, 0.018), (X + 0.84, 2.45, 0.018), (X + 0.92, 3.05, 0.008), (X + 0.98, 3.80, 0.008), (X + 1.05, 4.60, 0.008)])
        else:
            pulling(h)
        key(0, (M.RX + 0.05, 1.15, 1.05), 30, 0.55, 0.65, 1.7, 0.8)
        hero, wide = ((M.RX + 0.05, 1.08, 1.12), 2.0) if w != "loose" else ((M.RX + 0.14, 0.98, 0.90), 1.0)
    elif w == "room":
        evening(0.45)
        X, j = M.RX, 0.5 + 0.5 * S(7.0 * t)
        r_ = 0.75 * u
        hop = lambda i: 0.020 * max(0.0, S(6.0 * t - 1.3 * i)) ** 3    # noqa: E731
        wire(0, [(X + 0.36, 0.60, 0.018), (X + 0.38, 0.95, 0.018), (X + 0.42 + 0.03 * j, 1.35, 0.020), (X + 0.60 - 0.03 * j, 1.80, 0.018 + hop(1)), (X + 0.72 + 0.02 * j, 2.25, 0.018 + hop(2)), (X + 0.88, 2.70, 0.012 + hop(3)), (X + 0.93, 3.15, 0.008 + hop(4)), (X + 0.98, 3.80, 0.008), (X + 1.05, 4.60, 0.008)], r_)
        F(0, (X - 0.4, 0.6, 1.9), (X + 0.7, 2.4, 0.0), 0.7, 14, PALE)
        hero, wide = (X + 0.80, 2.50, 0.02), 1.6
    elif w == "stairs":
        evening(0.40)
        house()
        wire(0, stairs(0.006), 0.75 * u)
        F(0, (-1.2, 5.2, 2.4), (-2.1, 3.4, 1.0), 0.8, 26, PALE)
        hero, wide = (-2.05, 3.7, 1.0), 3.0
    elif w == "slot":
        evening(0.40)
        house(0.0, 0.40 + 0.10 * S(17 * t) * S(5 * t))
        wire(0, stairs(0.002), 0.75 * u)
        F(0, (0.7, 3.9, 2.0), (0.0, 5.6, 0.7), 0.7, 14, PALE)
        hero, wide = (0.0, 5.55, 0.90), 1.6
    elif w in ("short", "one", "two"):
        evening()
        X = M.RX
        if w == "two":
            q = ease(t, t0 + 0.02, T("two1") + 0.42)
            v = ease(t, T("two1") + 0.35, T("two1") + 0.75)     # so
            me.wear(1, 0.62 * (1 - q), 0)
            sh = tuple(((s * (0.300 - 0.02 * v), -0.245, 1.035 - 0.02 * v), (s * 0.38, -0.84, 0.20), (-s * 0.12, 0.18, 0.97)) for s in (-1, 1))
            kid(me, X, ME[1], 0.03, hands=sh, signs=("open", "open"), head=-0.40 * (1 - v), nod=0.16 * (1 - v), face=dict(gaze=(-0.35 * (1 - v), -0.35 * (1 - v)), lids=1.05 - 0.18 * v - blink(1.62), smile=-0.12 - 0.15 * v))
            c = rim(me, 0, 0.044, (0, 0.8, -0.2)) if me.left_[1] > 0.02 else me.M @ V3((-0.150, 0.045, 1.215))
        else:
            q = ease(t, T("b2") - 0.10, T("one1") + 0.32)
            q = 0.62 * (1 - ease(t, t0, t1 + 0.15) * 0.62) if w == "short" else 0.24 * (1 - ease(t, t0 - 0.05, T("one1") + 0.34))
            me.wear(1, 1, q)
            v = ease(t, T("one1") + 0.30, T("one1") + 0.62) if w == "one" else 0.0
            L_ = ((0.335, -0.215, 1.130 + 0.008 * S(9 * t)), (0.30, -0.42, 0.86), (-0.45, 0.80, 0.30))
            kid(me, X, ME[1], 0.18, hands=(mix3(HANG[0], ((-0.215, -0.235, 1.085), (-0.10, -0.55, 0.82), (0.30, -0.85, -0.40)), 1.0), L_), signs=("open", "open"), head=0.42 * (1 - v) - 0.16 * v, nod=0.10 * (1 - v),
                face=dict(gaze=(0.45 * (1 - v), -0.20 * (1 - v)), lids=1.14 - blink(0.2), smile=-0.15, jaw=0.14 * (1 - v)))
            c = rim(me, 1, 0.044, (0.8, 0.6, -0.1)) if q > 0.02 else me.M @ V3((0.150, 0.045, 1.215))
        e = V3((X + 0.96, 3.60, 0.55))
        wire(0, [c.lerp(e, i / 8) + V3((0, 0, 0.006 * S(31 * t) * S(PI * i / 8))) for i in range(9)] + [V3((X + 1.05, 4.60, 0.42))], 0.95 * u)
        key(0, (X + 0.05, 1.15, 1.10), 28 if w != "one" else 20, 0.5, 0.6, 1.6, 0.8)
        hero, wide = (X + 0.06, 1.08, 1.12), 1.8

    # ================================================================ an old story from Japan
    elif tale_:
        wool()
        X = tr((M.SX, 0, 0))
        SIT, STUMP = tl.SIT, tl.STUMP
        ank = V3((SIT.x + 0.215, SIT.y - 0.045, SIT.z - 0.165))    # his right ankle
        top = lambda x, y: 0.02 + 0.125 * math.sqrt(max(0.0, 1 - ((x + 0.70) / 0.22) ** 2 - ((y + 0.36) / 0.20) ** 2))    # noqa: E731   the stone beside his foot
        WAT = V3((0.16, -0.30, -0.115))
        ROUND = ank + V3((0.024, -0.006, 0.030))

        def walk(k, out=False):
            """The spider's way: 0 in the water, 1 at his foot."""
            x = -0.30 - 0.355 * k
            y = -0.50 + 0.13 * k
            e = ease(x, -0.50, -0.38)
            z = top(min(x, -0.505), y) * (1 - e) - 0.16 * e
            return V3((x, y, z)), 0.9 * e * (-1 if out else 1)

        def spider(k, out=0.0, wave=0.0, up=0.0, step=None):
            p, pit = walk(k)
            a = PI * (1 - out) - 0.10
            q = X @ tr(p) @ rot(a, 4, "Z") @ rot(pit * C(PI * out), 4, "Y") @ Matrix.Scale(1.15, 4)
            sp.set(q, 9.0 * k if step is None else step, wave, up)
            return q @ V3((-0.085, 0, 0.060))

        def line(i, a, b, sag=0.10, **k):
            tw[i].lay([X @ V3(p) for p in hang(a, b, sag, 9)], 0.0034, **k)
        BACK = [V3((0.16 + 0.10 * i, -0.30 + 0.13 * i, -0.115)) for i in range(4)]
        if w == "old":
            tl.set(True, t)
            q = ease(t, T("man1") - 0.25, T("man1") + 0.10)     # he sits down
            hop = 0.065 * (1 - q) + 0.018 * S(PI * max(0.0, min(1.0, (t - T("man1") - 0.10) / 0.22)))
            mn.set(X @ tr(SIT + V3((0, 0, hop))), foot=((0.215, -0.045, -0.165, 0.25 * S(2.1 * t)), (0.200, 0.055, -0.150, 0.25 * S(2.1 * t + 1.5))), head=(-0.15 + 0.35 * S(0.8 * t), 0.02))
            hero, wide = (M.SX - 0.6, -0.1, 0.6), 3.0
        elif w == "spider":
            tl.set(True, t, ring=max(0.0, min(1.0, (t - T("spider1") + 0.25) / 1.6)), at=(-0.32, -0.50))
            mn.set(X @ tr(SIT), foot=((0.215, -0.045, -0.165, 0.25 * S(2.1 * t)), (0.200, 0.055, -0.150, 0.25 * S(2.1 * t + 1.5))), head=(-0.5 * ease(t, T("spider1") + 0.6, T("spider1") + 1.0), 0.10 + 0.25 * ease(t, T("spider1") + 0.6, T("spider1") + 1.0)))
            k = ease(t, T("spider1") - 0.15, t1 - 0.15)
            if t > T("spider1") - 0.20:
                b = spider(k)
                line(0, X.inverted() @ b, BACK[0], 0.05 * k)
            hero, wide = (M.SX - 0.55, -0.44, 0.15), 1.4
        elif w == "foot":
            tl.set(True, t)
            n = 9 * ease(t, t0 + 0.10, T("in1") - 0.40)
            on = t < T("in1") - 0.35
            mn.set(X @ tr(SIT), head=(-0.5, 0.35), turns=int(n * 3 / 9 + 0.999) if on else 3)
            o = ease(t, T("in1") - 0.35, T("in1") - 0.05)
            k = 1 - ease(t, T("in1") - 0.05, t1 - 0.05)
            sw = 0.075 * S(9.5 * (t - t0)) if on else 0.0
            p, pit = walk(k)
            q = X @ tr(p + V3((0, sw + 0.02, top(p.x, p.y + sw + 0.02) - top(p.x, p.y) if on else 0))) @ rot(PI * (1 - o) - 0.10 + 2.2 * sw, 4, "Z") @ rot(pit * C(PI * o), 4, "Y") @ Matrix.Scale(1.15, 4)
            sp.set(q, 3.0 * (t - t0) if on else 9.0 * k, 1.0 if on else 0.0, 0.012 if on else 0.0)
            if on:
                c = X.inverted() @ (q @ V3((0.060, 0.050, 0.120)))
                line(1, ROUND, c, 0.004), line(0, c, BACK[0], 0.10)
            else:
                line(0, ROUND, BACK[0], 0.16)
            hero, wide = (M.SX + ank.x + 0.04, ank.y - 0.03, ank.z), 1.0
        elif w == "again":
            tl.set(True, t)
            d = (t1 - t0 + 0.10) / 3
            i = min(2, int((t - t0) / d))
            v = (t - t0 - i * d) / d
            k = ease(v, 0.02, 0.36) * (1 - ease(v, 0.62, 0.98))
            o = ease(v, 0.54, 0.64)
            n = i + (1 if v > 0.48 else 0)
            mn.set(X @ tr(SIT), head=(-0.5 + 0.05 * S(3 * t), 0.35 - 0.10 * abs(S(4.4 * t))), turns=3 + 2 * n)
            b = X.inverted() @ spider(k, o, 1.0 if 0.40 < v < 0.52 else 0.0, 0.010 if 0.40 < v < 0.52 else 0.0, 9.0 * k + 0.3 * i)
            for j in range(n + 1):
                line(j, ROUND + V3((0, 0, 0.006 * j)), BACK[j], 0.16 - 0.02 * j)
            if n < i + 1:
                line(n + 1, b, BACK[n + 1], 0.05)
            hero, wide = (M.SX + ank.x + 0.10, ank.y - 0.05, ank.z), 1.5
        elif w == "cute":
            tl.set(True, t)
            mn.set(X @ tr(SIT), foot=((0.215, -0.045, -0.165, 0.18 * S(5 * t)), (0.200, 0.055, -0.150, 0.18 * S(5 * t + 1.5))), head=(-0.55, 0.30 - 0.06 * S(5 * t)), turns=9, hands=((0.150, -0.110, 0.075 + 0.012 * S(5 * t)), (0.095, 0.085, 0.035)))
            spider(0.98, 0.0, ease(t, t0, t0 + 0.2), 0.004, 0.4 * t)
            for j in range(4):
                line(j, ROUND + V3((0, 0, 0.006 * j)), BACK[j], 0.16 - 0.02 * j)
            hero, wide = (M.SX + SIT.x + 0.05, SIT.y - 0.06, SIT.z + 0.38), 1.2
        elif w in ("did", "stump"):
            G = tr((-1.695, -1.150, M.ground(-1.695, -1.150) + 0.004))
            legs = ((0.165, -0.150, 0.036, 0.0), (0.165, 0.150, 0.036, 0.0))
            v = max(0.0, min(1.0, (t - T("whole1") + 0.10) / 1.10)) if w == "stump" else 0.0
            tre = 0.020 * S(47 * t) * ease(t, T("stump1") - 0.05, T("whole1") - 0.15) if w == "stump" and v <= 0 else 0.0
            K = [(STUMP.x, STUMP.y, STUMP.z), (-1.12, -1.02, 0.40), (-0.74, -0.78, 0.36), (-0.40, -0.55, 0.22), (-0.08, -0.36, 0.02), (0.06, -0.28, -0.80)]
            p = V3(M.D.bez([V3(q) for q in K], 100)[int(round(100 * v ** 1.25))])
            a = 1.05 * ease(v, 0.02, 0.45)
            ax = V3((-0.60, 0.80, 0)).normalized()              # it falls towards the water
            Q = tr(p) @ rot(a, 4, ax) @ rot(tre, 4, "X") @ rot(0.7 * tre, 4, "Y")
            wet = t - T("whole1") + 0.10 - 0.93
            tl.set(True, t, Q, max(0.0, min(1.0, wet / 1.5)) if w == "stump" else 0.0, (0.0, -0.32), wet if w == "stump" else 0.0)
            tre_ = ease(t, T("stump1") - 0.05, T("whole1") - 0.10) if w == "stump" else 0.0
            stw.set(X @ Q, 1.0)
            for j in range(4):
                a_ = Q @ V3((0.165, 0.030 * (j - 1.5), 0.222 + 0.0085 * j))
                line(j, a_, BACK[j], (0.13 - 0.02 * j) * (1 - tre_))
            if w == "did":
                q = ease(t, T("did1") - 0.15, T("did1") + 0.25)
                hd = tuple((0.205 + 0.020 * S(8 * t + 2 * s) * (1 - q), s * (0.045 + 0.030 * q), 0.200 + 0.016 * C(8 * t + 2 * s) * (1 - q)) for s in (-1, 1))
                pat = ease(t, T("did1") + 0.75, T("did1") + 0.95) * (0.5 + 0.5 * abs(S(9 * (t - T("did1")))))
                mn.set(X @ G, legs, head=(-0.30 + 0.25 * pat, 0.22 - 0.10 * pat), hands=hd, lean=0.10 * (1 - q))
            else:
                up = ease(t, T("whole1") - 0.12, T("whole1") + 0.12)
                mn.set(X @ G, legs, head=(0.45 * ease(v, 0.1, 0.8), 0.20 - 0.18 * up), hands=((0.10, -0.185, 0.20 + 0.10 * up), (0.10, 0.185, 0.20 + 0.10 * up)), smile=up < 0.4, lean=-0.10 * up)
            hero, wide = ((M.SX - 1.50, -1.18, 0.45), 1.6) if w == "did" else ((M.SX - 0.75, -0.75, 0.35), 3.0)
        elif w == "down":
            tl.set(True, t, tr((0, 0, -9)))
            q = ease(t, t0 + 0.1, t0 + 1.0)
            mn.set(X @ tr(SIT), head=(-0.10, 0.30 + 0.12 * q), hands=((0.150, -0.080, 0.045), (0.150, 0.080, 0.045)), smile=False, lean=0.10 + 0.16 * q)
            hero, wide = (M.SX + SIT.x + 0.08, SIT.y, SIT.z + 0.36), 1.8
        else:                                                   # clever: something down there breathes out
            v = t - T("clever1") + 0.10
            k = 0 if v < 0.50 else 1
            tl.set(True, t, tr((0, 0, -9)), max(0.0, min(1.0, (v - 0.50 * k) / 1.15)), (0.10, -0.25))
            hero, wide = (M.SX + 0.10, -0.25, -0.05), 1.6

    # ================================================================ cut it, or tie it to the couch
    elif w in ("ask1", "ask1b", "cut"):
        evening()
        house(0.0, 0.16)
        me.wear(0.80, 0, 0)
        cu = ease(t, T("cut1") - 0.10, T("cut1") + 0.02)
        fly = max(0.0, t - T("cut1") - 0.02) if w == "cut" else 0.0
        H0 = V3((-0.250, -0.365, 1.120))
        E0 = M.VI._round(M.SK.JUMP, -0.50, me.hem_at(0.80)) + V3((-0.005, -0.008, 0.0))
        c = E0.lerp(H0, 0.55)                                   # here
        d = V3((-0.955, -0.13, 0.10)).normalized()
        n = (H0 - E0).normalized()
        y_ = (n - d * n.dot(d)).normalized()                    # across the blades
        q_ = 1.0 if w != "cut" else 1 - 0.0 * fly
        sc_ = 1.12
        Ys = (Matrix.Rotation(-0.85, 4, d) @ y_).normalized()
        Xs = Ys.cross(d).normalized()
        P0 = c - d * 0.040 * sc_ + d * 0.0
        o = ease(fly, 0.18, 0.60)
        R1 = ((-0.250, -0.300, 1.120), (-0.25, -0.60, 0.72), (0.25, -0.90, -0.25))
        G0 = fist(0, H0, (-0.12, -0.20, 0.97), (-0.28, -0.94, -0.12))
        if fly > 0.02:
            N, k = B.grip(*(V3(q) for q in R1)), ease(fly, 0.02, 0.22)
            G0 = tr(G0.translation.lerp(N.translation, k)) @ G0.to_quaternion().slerp(N.to_quaternion(), k).to_matrix().to_4x4()
        back = d * -0.055 * o
        G1 = fist(1, P0 - d * 0.052 * sc_ + back, Ys, d)
        mp = (0.42, 2.50, -0.20)
        kid(me, *mp, hands=(G0, G1), signs=(("fist", "open", ease(fly, 0.02, 0.16)), "fist"), hint=(0.22, 0.25, -0.90), nod=0.20 - 0.22 * o, head=-0.10 + 0.62 * 0 * o, face=dict(gaze=(-0.25 * (1 - o), -0.45 * (1 - o)), lids=1.02 + 0.10 * o - blink(1.2), smile=-0.10))
        Y_ = me.M
        R3 = Y_.to_3x3().normalized()
        Z = Matrix((R3 @ Xs, R3 @ Ys, R3 @ d)).transposed().to_4x4()
        sci.set(tr(Y_ @ (P0 + back)) @ Z @ Matrix.Scale(sc_ * 0.92, 4), 0.62 * (1 - cu) + 0.06)
        A, D_ = Y_ @ E0, Y_ @ H0
        if fly <= 0:
            wire(1, [A, A.lerp(D_, 0.5), D_], 0.0)
            wire(0, hang(D_, V3((0, SLOT.y - 0.02, SLOT.z)), 0.0, 6) + into()[1:], 0.0)
        else:
            e = Y_ @ c
            j = min(1.0, fly / 0.35)
            wire(1, [A, A.lerp(e, 0.5) + R3 @ V3((0.004, -0.02 * j, -0.03 * j)), e + R3 @ V3((0.050 * j, -0.030 * j, -0.150 * j))], 0.0)
            k = (fly / 0.30) ** 1.6
            if k < 1:                                           # and off it goes
                L = hang(D_, V3((0, SLOT.y - 0.02, SLOT.z)), 0.0, 6)
                wire(0, [e, *L[1:], *into()[1:]], 0.0, u0=k)
        key(0, tuple(Y_ @ V3((0, -0.1, 1.15))), 30 if w != "cut" else 12, -0.6, 0.6, 1.8 if w != "cut" else 1.2, 0.8), F(1, (0.3, 3.4, 2.4), (0.2, 5.4, 0.8), 0.7, 16, PALE)
        hero, wide = tuple(Y_ @ V3((-0.05, -0.18, 1.18))) if w != "cut" else tuple(Y_ @ c), 2.2 if w != "cut" else 1.1
    elif w == "quiet":
        evening()
        v = t - t0
        house(0.0, 0.62 * math.exp(-2.6 * v) * abs(C(9.5 * v)) if v < 1.2 else 0.0)
        me.wear(0.80, 0, 0)
        kid(me, 0.42, 2.55, PI - 0.22, head=-0.06, signs=("rest", "rest"))
        a = edge(me, 0.6, 0.80)
        wire(1, [a, a + V3((0.012, 0.012, -0.07)), a + V3((0.004, 0.016, -0.14))])
        F(0, (1.0, 1.4, 2.2), (0.3, 2.6, 1.0), 0.8, 22, PALE), F(1, (0.4, 3.6, 2.4), (0.1, 5.5, 0.8), 0.7, 14, PALE)
        hero, wide = (0.0, 5.4, 0.95), 3.0
    elif w in ("breaks", "fix", "got1"):
        evening(0.35 if w != "got1" else 0.25)
        q = ease(t, T("breaks1") - 0.55, T("breaks1") + 1.15)
        house(0.0, 0.95 * q + 0.02 * S(13 * t) * q if w == "breaks" else 1.05 + 0.03 * S(11 * t))

        def arm(i, x, L, lift, sway):
            """A sleeve that comes in through the slot: L metres of it. lift 0: it hangs down and feels about; 1: it comes straight at us."""
            P, n = [(0.6 * x, SLOT.y + 0.10, SLOT.z), (0.8 * x, SLOT.y, SLOT.z)], 9
            for k in range(1, n + 1):
                s = L * k / n
                a = min(1.45, s / 0.40) * (1 - lift)
                y = 0.40 * S(a) + (s if lift >= 1 else 0.0) if lift < 1 else s
                z = 0.40 * (1 - C(a)) + max(0.0, s - 0.40 * 1.45) * (1 - lift)
                if lift > 0:
                    y = (0.40 * S(min(1.45, s / 0.40)) + max(0.0, s - 0.58) * 0.12) * (1 - lift) + s * lift
                    z = (0.40 * (1 - C(min(1.45, s / 0.40))) + max(0.0, s - 0.58)) * (1 - lift) - 0.18 * lift * (s / 2.4) ** 1.5
                P.append((x + sway * (s / 0.9) ** 1.5 * S(2.4 * t + 0.9 * i), SLOT.y - y, SLOT.z - z))
            tot = 0.10 + L
            R = [min(0.054 - 0.004 * v / 15, 0.0325 + max(0.0, tot * v / 15 - 0.17) * 0.16) for v in range(16)]
            r = min(1.0, 0.70 + max(0.0, L - 0.08) * 1.6)
            gu.sleeve(i, P, r, 1.0, 1.0, [v / r for v in R])
        if w == "fix":
            k = ease(t, t0 + 0.02, t0 + 1.15)
            arm(0, -0.045, 0.06 + 0.86 * k, 0.0, 0.10)
        elif w == "got1":
            v = ease(t, T("got1") - 0.05, T("got1") + 0.95)
            z = max(0.0, min(1.0, (t - T("got1") - 0.55) / 1.0))
            arm(0, -0.070, 0.92 + 0.35 * v + 1.25 * z * z, ease(t, T("got1") + 0.15, T("got1") + 0.95), 0.10 * (1 - z))
            arm(4, 0.070, 0.06 + 0.85 * v + 1.45 * z * z, ease(t, T("got1") + 0.35, T("got1") + 1.0), 0.09 * (1 - z))
        F(0, (0.8, 3.7, 2.0), (0.0, 5.5, 0.7), 0.7, 14, PALE)
        hero, wide = (0.0, 5.45, 0.88) if w != "got1" else (0.0, 5.3 - 1.9 * max(0.0, min(1.0, (t - T("got1") - 0.4) / 1.0)), 0.92), 1.7

    # ================================================================ goodbye, couch
    elif w in ("tied", "bye"):
        evening()
        house(0.0, 0.30 + 0.5 * ease(t, T("bye1") - 0.2, T("bye1") + 0.3) if w == "bye" else 0.22, couch=False)
        a0 = T("bye1") - 0.12
        mv = ease(t, a0, a0 + 0.62) if w == "bye" else 0.0
        pull = 4.45 * max(0.0, min(1.0, (t - a0 - 0.05) / 1.22)) ** 1.7 if w == "bye" else 0.0
        tre = 0.010 * S(43 * t) * (1 if w == "bye" and t < a0 + 0.1 else 0)
        Q = tr((1.55 * (1 - mv) + tre, 2.75, 0)) @ rot(-G2, 4, "Z")
        if pull < 4.40:
            co.set(Q, pull), tie.set(Q, pull)
            e = tie.end()
            if e.y < SLOT.y - 0.06:
                wire(0, hang(e, V3((0, SLOT.y - 0.02, SLOT.z)), 0.10 * (1 - ease(t, T("couch1") + 0.2, T("couch1") + 0.6)) if w == "tied" else 0.0, 6) + into()[1:], 0.0)
        me.wear(0.80, 0, 0)
        if w == "tied":
            k = ease(t, T("couch1") + 0.10, T("couch1") + 0.45)
            i_ = 1 - k
            wob = 0.020 * S(11 * t) * i_
            hd = [((s * (0.055 + 0.10 * k), -0.355 - 0.03 * k + 0.4 * wob, 1.045 + 0.05 * k + s * wob), (-s * 0.34, -0.90, -0.10), (-s * 0.55, 0.10, -0.80)) for s in (-1, 1)]
            kid(me, 0.755, 3.715, G2, hands=hd, signs=("rest", "rest") if k > 0.5 else ("hang", "hang"), how="kneel", hint=(0.60, 0.25, -0.60), nod=0.22 * i_ + 0.05, head=-0.55 * k, face=dict(gaze=(-0.3 * k, -0.4 * i_), smile=0.15 + 0.25 * k, lids=1 - blink(0.6)))
            key(0, (0.8, 3.6, 0.95), 30, 0.4, 0.8, 1.9, 0.9)
            hero, wide = (1.05, 3.65, 0.80), 2.0
        else:
            ls = ease(t, a0 + 0.10, a0 + 1.1)
            kid(me, -0.55, 3.35, PI - 0.75 - 0.55 * 0, hands=(HANG[0], mix3(HANG[1], ((0.235, -0.230, 1.420), (0.12, -0.10, 0.98), (-0.10, -0.98, -0.10)), ease(t, T("bye1") + 0.10, T("bye1") + 0.45))), signs=("rest", "open"),
                head=0.50 - 0.75 * ls, hint=(0.70, 0.25, -0.65), face=dict(lids=1.05 - blink(), smile=-0.1))
            F(0, (-0.9, 1.6, 2.2), (0.4, 4.2, 0.7), 0.9, 34, PALE)
            hero, wide = (0.5, 4.1, 0.7), 3.4
        F(1, (0.4, 3.6, 2.4), (0.1, 5.5, 0.8), 0.7, 12, PALE)

    # ================================================================ that wasn't the story
    elif w == "wasnt":
        evening()
        house(0.0, 0.8, couch=False)
        me.wear(0.80, 0, 0)
        q = ease(t, T("wasnt1") + 0.75, T("wasnt1") + 1.35)
        kid(me, 0.42, 2.60, -0.02, head=0.62 * q, nod=0.0, face=dict(gaze=(0.75 * q, 0.0), lids=1.12 - blink(1.32), smile=-0.12))
        key(0, (0.42, 2.5, 1.15), 22, -0.55, 0.55, 1.5, 0.7), F(1, (0.3, 3.6, 2.4), (0.0, 5.5, 0.8), 0.7, 14, PALE)
        hero, wide = (0.42, 2.52, 1.22), 1.6
    elif w == "slot2":
        evening()
        v = t - T("slot2") - 0.10
        house(0.0, 0.85 * (1 - ease(t, T("slot2") - 0.35, T("slot2") + 0.10)) + (0.16 * math.exp(-5 * v) * abs(S(16 * v)) if v > 0 else 0.0), couch=False)
        F(0, (0.8, 3.9, 2.0), (0.0, 5.6, 0.7), 0.7, 12, PALE)
        hero, wide = (0.0, 5.58, 0.90), 1.5
    elif w in ("more", "lamp", "fridge", "bro"):
        evening()
        fo = ease(t, T("fridge1") + 0.16, T("fridge1") + 0.42) if w == "fridge" else 1.0 if w == "bro" else 0.0
        tug = lambda k: 0.5 + 0.5 * S(5.2 * t + 2.1 * k)    # noqa: E731
        house(0.0, 1.10 + 0.05 * S(15 * t), couch=False, tied=dict(more=0, lamp=1, fridge=2, bro=2)[w], fopen=0.55 * fo * (0.86 + 0.14 * tug(1)))
        if w == "lamp":                                         # it bows to the door
            a = 0.17 * ease(t, T("lamp1") + 0.10, T("lamp1") + 0.34) * (0.80 + 0.20 * tug(0))
            la.set(LAMP @ tr((-0.12, 0.05, 0)) @ rot(-a, 4, V3((-0.5, -0.9, 0)).normalized()) @ tr((0.12, -0.05, 0)), 24, True)
        x_, y_ = 0.0, 0.0
        if w == "bro":
            v = max(0.0, t - T("bro1") - 0.12)
            y_ = 0.42 * ease(v, 0, 0.28) + 0.40 * ease(v, 0.45, 0.72)
        bx_, by_ = -0.05, 2.72 + y_
        if w in ("bro", "more", "lamp"):
            ph = (t * 0.9) % 1.0
            eat = ease(ph, 0.10, 0.42) * (1 - ease(ph, 0.55, 0.90)) if w == "bro" else 0.0
            by_ = by_ if w == "bro" else -9.0
        if w == "bro":
            Bw = V3((0.070, -0.285, 1.020))
            Sp = V3((-0.010, -0.285, 1.085)).lerp(V3((-0.012, -0.135, 1.378)), eat)
            G1 = ((0.150, -0.235, 0.985), (-0.62, -0.42, 0.18), (-0.15, 0.10, 0.98))
            dS = V3((-0.80, -0.42, 0.10 - 0.30 * eat)).normalized()
            G0 = fist(0, Sp + dS * 0.112, (0.72, 0.36, 0.50), (0.42, -0.86, 0.20))
            br.tied(True)
            Xb = kid(br, bx_, by_, 0.05, hands=(G0, G1), signs=("fist", "hang"), hint=(0.55, 0.20, -0.70), lean=0.03 - 0.10 * S(PI * min(1.0, max(0.0, t - T("bro1") - 0.12) / 0.75)), nod=0.10 - 0.05 * eat, face=dict(lids=0.78 - 0.7 * blink(1.3), jaw=0.42 * ease(eat, 0.5, 0.95), smile=-0.05, gaze=(0, -0.25 * (1 - eat))))
            R3 = Xb.to_3x3().normalized()
            bowl.matrix_world = tr(Xb @ (Bw - V3((0, 0, 0.030)))) @ rot(0.05, 4, "Z")
            zz = (R3 @ dS)
            up = (V3((0, 0, 1)) - zz * zz.z).normalized()
            spoon.matrix_world = tr(Xb @ Sp) @ Matrix((zz.cross(up) * -1 * -1, zz, up)).transposed().to_4x4()
        # the threads: from the slot to whatever they want
        LT = la.tie()
        FT = fr.tie()
        ends = [LT, FT, V3((bx_, by_ + 0.16, 0.93)) if w == "bro" else V3((-0.35, 2.2, 0.75)), V3((-1.95, 3.0, 1.55)), V3((0.95, 5.35, 1.60))]
        fl = (0.0, 0.18, 0.34, 0.50, 0.66)
        for i, e in enumerate(ends):
            if w == "bro" and i == 2:
                e = br.bow.matrix_world.translation + V3((0, 0.012, 0))
            if w != "more" and i > dict(lamp=0, fridge=1, bro=2)[w]:
                continue
            s0 = V3((-0.10 + 0.05 * i, SLOT.y - 0.02, SLOT.z))
            k = ease(t, t0 + 0.10 + fl[i], t0 + 0.50 + fl[i]) if w == "more" else 1.0
            if k <= 0.004:
                continue
            wave = 0.10 * (1 - k)
            L = [s0.lerp(e, j / 9) + V3((wave * S(9 * j / 9 + 14 * t + i), 0, wave * C(8 * j / 9 + 11 * t) + 0.30 * S(PI * j / 9) * (1 - k) * 0.5)) * min(1.0, j / 2) for j in range(10)]
            wire(i, [V3((s0.x * 0.9, SLOT.y + 0.12, SLOT.z)), *L], -4.0 * k, 0.0, max(0.03, k))
        if w == "more":
            F(0, (1.0, 3.6, 2.1), (0.1, 5.4, 0.8), 0.8, 20, PALE)
            hero, wide = (0.0, 5.3, 0.85), 2.4
        elif w == "lamp":
            F(0, (0.8, 2.9, 2.2), (2.2, 4.5, 1.0), 0.8, 16, PALE)
            hero, wide = (2.25, 4.5, 1.1), 2.0
        elif w == "fridge":
            F(0, (0.2, 0.4, 2.2), (1.7, -1.8, 1.1), 0.8, 24, PALE)
            hero, wide = (1.6, -1.65, 1.1), 2.4
        else:
            key(0, (bx_, by_, 1.2), 28, -0.5, 0.7, 1.9, 0.8), F(1, (0.4, 4.2, 2.4), (0.1, 5.5, 0.8), 0.7, 12, PALE)
            hero, wide = (bx_, by_ - 0.1, 1.15), 2.0

    # ================================================================ hold on tight, or tie the ends together
    elif w in ("ask2", "ask2b", "tied2", "end"):
        evening()
        ending = w in ("tied2", "end")
        house(0.0, 0.9 if not ending else 0.35, couch=False, tied=2)
        me.wear(0.78, 0, 0)
        mx, my, ma = 0.05, 2.60, (0.0 if w != "tied2" else 0.18)
        if not ending:
            j = 0.012 * S(17 * t)
            at = [V3((s * 0.275, -0.300 + s * j, 1.120 + j)) for s in (-1, 1)]
            G = [fist(i, at[i], (0.0, -0.98, 0.10), (s * 0.35, -0.20, -0.90)) for i, s in enumerate((-1, 1))]
            kid(me, mx, my, ma, hands=G, signs=("fist", "fist"), hint=(0.70, 0.25, -0.60), nod=0.02, face=dict(lids=1.12 - blink(0.5), smile=-0.15, gaze=(0, 0)))
            for i in range(2):
                P = me.M @ at[i]
                L = hang(P, V3(((-0.09, 0.09)[i], SLOT.y - 0.02, SLOT.z)), 0.0, 6)
                wire(i, [P + V3((0.0, 0.01, -0.34)), P + V3((0.006, -0.055, -0.12)), P + V3((0, -0.040, 0.0)), *L, *into((-0.09, 0.09)[i])[1:]])
            # and what the others hold on to
            wire(2, hang(la.tie(), V3((0.05, SLOT.y - 0.02, SLOT.z)), 0.0, 6) + into(0.05)[1:]), wire(3, hang(fr.tie(), V3((0.12, SLOT.y - 0.02, SLOT.z)), 0.0, 6) + into(0.12)[1:])
            br.tied(True)
            kid(br, -0.82, 3.70, 0.35, hands=(((-0.110, -0.265, 1.02), (0.55, -0.62, 0.10), (0.10, 0.10, 0.98)), ((0.110, -0.265, 1.02), (-0.55, -0.62, 0.10), (-0.10, 0.10, 0.98))), signs=("hang", "hang"), lean=-0.05, face=dict(lids=0.85, smile=-0.1, gaze=(0.2, 0)))
            bowl.matrix_world = tr(br.M @ V3((0, -0.325, 1.055))) @ rot(0.35, 4, "Z")
            e = br.bow.matrix_world.translation + V3((0, 0.012, 0))
            wire(4, hang(e, V3((-0.04, SLOT.y - 0.02, SLOT.z)), 0.0, 6) + into(-0.04)[1:])
        else:
            q = ease(t, T("tied2") - 0.10, T("tied2") + 0.55)   # the two ends meet
            v = ease(t, T("end1") + 1.45, T("end1") + 1.95) if w == "end" else 0.0          # and tight
            z = ease(t, T("when1") - 1.25, T("when1") - 0.95) if w == "end" else 0.0          # it is taken out of my hands
            wob = 0.022 * (1 - v) * q
            c = V3((0.0, -0.355, 1.075))
            gap = 0.200 * (1 - q) + 0.036 + 0.085 * v
            at = [c + V3((s * gap, wob * S(7.5 * t + (1.6 if s > 0 else 0)), wob * C(7.5 * t + (1.6 if s > 0 else 0)))) for s in (-1, 1)]
            G = [fist(i, at[i], (-s * 0.97, -0.10, 0.12), (0.10 * s, -0.90, 0.36)) for i, s in enumerate((-1, 1))]
            kid(me, mx, my, ma, hands=G, signs=(("fist", "open", z), ("fist", "open", z)), hint=(0.70, 0.20, -0.62), nod=0.22, lean=0.03, face=dict(lids=1.0 - blink(0.5) + 0.15 * z, smile=0.05 + 0.3 * v - 0.3 * z, gaze=(0, -0.55)))
            K = me.M @ c
            K = K.lerp(V3((mx + 0.02, my - 0.62, 0.35)), z * z) if z > 0 else K
            for i, s in enumerate((-1, 1)):
                P = me.M @ at[i]
                W_ = P.lerp(K + V3((s * 0.05, 0, -0.02)), z)
                fl = [V3((mx + s * 0.40, my - 0.36, 0.018)), V3((mx + s * 0.62, my + 0.30, 0.018)), V3((mx + s * 0.50, my + 1.40, 0.018)), V3((s * 0.26, 5.10, 0.022)), V3((s * 0.09, 5.42, 0.36)), *(V3(p) for p in into(s * 0.06))]
                wire(i, [K, K.lerp(W_, 0.5), W_, W_ + V3((s * 0.055, -0.015, -0.10)), W_ + V3((s * 0.12, -0.02, -0.40 * W_.z)), *fl], 0.9 * max(0.0, t - T("when1") + 1.25) if w == "end" else 0.0)
            if w == "end" and t > T("end1") + 0.75:
                g["knot"].matrix_world = tr(K) @ rot(0.25 * S(3 * t) * (1 - v), 4, "Y") @ Matrix.Scale(0.85 + 0.35 * (1 - v), 4)
        key(0, (mx, my - 0.1, 1.15), 28 if w != "end" else 12, 0.5, 0.6, 1.8 if w != "end" else 1.1, 0.8), F(1, (0.4, 3.9, 2.4), (0.1, 5.5, 0.8), 0.7, 14, PALE)
        hero, wide = ((mx, my - 0.1, 1.15), 2.4) if w != "end" else (tuple(me.M @ V3((0, -0.355, 1.075))), 1.0)
    elif w in ("held", "pulled"):
        evening()
        cyc = (t - T("pulled2")) / 1.12
        hv = max(0.0, S(PI * min(1.0, max(0.0, (cyc % 1.0) / 0.75)))) if t > T("pulled2") - 0.02 else 0.15 * S(5 * t)
        stp = 0.10 * hv
        house(0.006 * S(40 * t) * hv + 0.004, 0.7, couch=False, tied=2)
        rz = 0.90
        rope = lambda y: V3((0.004 * S(3 * y + 20 * t) * hv, y, rz))    # noqa: E731
        ys = dict(me=4.02, bro=3.22, mom=2.40, dad=1.52)
        sx = -0.225

        def tug(p, X, k, z_sh, sd):
            """Both hands on the rope at my right side; X: his frame."""
            I = X.inverted()
            R_ = I.to_3x3()
            out = []
            for i, dy in ((0, 0.40 * k), (1, 0.19 * k)):
                a = I @ rope(X.translation.y + dy)
                al = (R_ @ V3((0, 1, 0))).normalized()
                o = a - V3(((-1, 1)[i] * sd, 0, z_sh))
                out.append(fist(i, a, al, o))
            return out
        me.wear(0.78, 0, 0)
        br.tied(True)
        for p, nm, ln in ((me, "me", -0.13), (br, "bro", -0.12)):
            x, y, l_ = sx, ys[nm] - stp, ln - 0.13 * hv
            X = frame(p, x, y, PI, 0.0, l_)
            kid(p, x, y, PI, hands=tug(p, X, p.k, 1.25, 0.146), signs=("fist", "fist"), lean=l_, hint=(0.75, 0.35, -0.50), nod=0.06 + 0.08 * hv, face=dict(lids=(1.05 if p is me else 0.85) - 0.45 * hv, smile=-0.25 - 0.25 * hv, jaw=0.12 * hv))
        for p, nm in ((mo, "mom"), (da, "dad")):
            y, l_ = ys[nm] - stp, -0.10 - 0.12 * hv
            k = 1.02 if p is da else 1.0
            X = tr((sx - 0.02, y, 0)) @ rot(PI, 4, "Z") @ Matrix.Scale(k, 4)
            big(p, sx - 0.02, y, PI, hands=tug(p, X, 1.0, 1.36, 0.19), curl=(GRIP, GRIP), lean=l_, drop=0.05 + 0.05 * hv, feet=((-0.12, -0.20, 0, 0), (0.12, 0.16, 0, 0)), hint=(0.75, 0.35, -0.50), face=dict(smile=-0.2 - 0.2 * hv, lids=1.0 - 0.5 * hv, nod=0.05, jaw=0.10 * hv))
        for i in range(5):
            o = V3((0.0065 * C(1.26 * i), 0, 0.0065 * S(1.26 * i)))
            L = [V3(((-0.08 + 0.04 * i) * 0.9, SLOT.y + 0.12, SLOT.z)), V3((-0.08 + 0.04 * i, SLOT.y - 0.02, SLOT.z)), rope(5.0) + 1.6 * o, rope(4.6) + o]
            L += [rope(y) + o for y in (4.0, 3.2, 2.4, 1.70)] + [rope(1.50) + o + V3((0.004, -0.02, -0.10)), V3((0.02 + 0.02 * i, 1.36, 0.30)), V3((0.03 + 0.04 * i, 1.20 - 0.03 * i, 0.012)), V3((0.12 - 0.09 * i, 0.98 + 0.05 * i, 0.012))]
            wire(i, L, 0.0)
        if w == "held":
            key(0, (-0.1, 3.6, 1.2), 46, 0.45, 0.8, 1.7, 0.9), F(1, (0.9, 2.4, 2.4), (-0.2, 2.0, 1.2), 0.8, 22, PALE)
            hero, wide = (-0.2, 3.7, 1.15), 3.2
        else:
            F(0, (-0.9, 1.6, 2.4), (-0.1, 3.2, 1.0), 0.9, 34, PALE), F(1, (0.7, 3.9, 2.4), (0.0, 5.4, 0.9), 0.8, 18, PALE)
            hero, wide = (0.0, 3.4, 1.0), 4.0
    elif w == "won":
        evening()
        v = t - T("won1") + 0.18
        house(1.75 * ease(v, -0.02, 0.22), 0.0, couch=False, tied=2)
        me.wear(0.78, 0, 0)
        jump = lambda k, h: h * abs(S(5.6 * max(0.0, v - 0.05) + 0.9 * k)) * ease(v, 0.0, 0.2)    # noqa: E731
        ar = ease(v, 0.0, 0.30)
        for p, x, y, k in ((me, 0.02, 3.35, 0), (br, -0.52, 2.70, 1)):
            up = [((s * 0.245, -0.075, 1.600), (s * 0.10, -0.05, 0.99), (-s * 0.10, -0.98, 0.0)) for s in (-1, 1)]
            lo = [((s * 0.20, -0.33, 1.02), (0, -0.90, 0.30), (-s * 0.95, 0.10, 0.0)) for s in (-1, 1)]
            kid(p, x, y, PI + (0.10, -0.12)[k], z=jump(k, 0.13), hands=[mix3(a, b, ar) for a, b in zip(lo, up)], signs=("fist", "fist"), hint=(0.90, 0.10, -0.40), lean=-0.05, nod=-0.06, face=dict(smile=0.85 * ar, jaw=0.45 * ar, lids=1 - 0.25 * ar))
        for p, x, y, k in ((mo, 0.50, 2.45, 2), (da, -0.05, 2.05, 3)):
            up = [((s * 0.30, -0.09, 1.82), (s * 0.10, -0.05, 0.99), (-s * 0.10, -0.98, 0.0)) for s in (-1, 1)]
            lo = [((s * 0.20, -0.36, 1.05), (0, -0.90, 0.30), (-s * 0.95, 0.10, 0.0)) for s in (-1, 1)]
            big(p, x, y, PI + (-0.18 if p is mo else 0.05), z=jump(k, 0.07), hands=[mix3(a, b, ar) for a, b in zip(lo, up)], curl=(GRIP, GRIP), hint=(0.90, 0.10, -0.40), face=dict(smile=0.35 + 0.35 * ar, jaw=0.35 * ar, lids=1 - 0.2 * ar))
        for i in range(5):                                      # the threads have let go
            P = me.M @ V3((-0.245, -0.10, 1.665))
            wire(i, [P, P + V3((0.02 - 0.012 * i, 0.03, -0.22)), P + V3((0.05 - 0.03 * i, 0.07 + 0.02 * S(6 * t + i), -0.62)), V3((P.x + 0.16 - 0.08 * i, P.y + 0.12, 0.05)), V3((P.x + 0.32 - 0.16 * i, P.y + 0.26 + 0.05 * i, 0.012))])
        key(0, (0.0, 3.0, 1.3), 46, 0.45, 0.8, 1.8, 0.9), F(1, (-0.9, 3.9, 2.4), (0.1, 2.3, 1.3), 0.9, 24, PALE)
        hero, wide = (0.05, 3.1, 1.2), 3.4
    elif w in ("here", "got2"):
        evening(0.35)
        house(1.75, 0.0, couch=False, tied=2)
        v = ease(t, t0, t0 + 0.9) if w == "here" else 1.0
        z = max(0.0, min(1.0, (t - T("got2") - 0.55) / 1.0)) if w == "got2" else 0.0
        Mg = tr((0, 7.05 - 0.70 * v - 0.20 * z, -0.02))
        re = []
        for i in range(8):
            a, b = gu.shoulder(Mg, i)
            s, j = (-1 if i % 2 == 0 else 1), i // 2
            hold = [V3((s * (0.52 - 0.05 * j), 5.90, 1.45 - 0.34 * j)), V3((s * 0.44, 5.64, 1.52 - 0.38 * j)), V3((s * (0.36 + 0.03 * j), 5.42, 1.50 - 0.40 * j + 0.012 * S(2.2 * t + i)))]
            far = [a.lerp(b, 0.6) + V3((s * 0.12, -0.25, -0.10)), a + V3((s * 0.22, -0.45, -0.32)), a + V3((s * 0.16, -0.58, -0.62))]
            k = ease(t, t0 + 0.12 + 0.09 * i, t0 + 0.50 + 0.09 * i) if w == "here" else 1.0
            q = [p.lerp(o, k) for p, o in zip(far, hold)]
            if w == "got2" and i in (0, 1, 2, 3):               # and four of them come for us
                g_ = ease(t, T("got2") + 0.05 + 0.10 * i, T("got2") + 0.60 + 0.10 * i)
                tip = V3((cam.x + s * (0.16 + 0.10 * (j == 1)), cam.y + 0.95 - 0.55 * z, cam.z + (0.05 if j == 0 else -0.26) + 0.04 * S(3 * t + i)))
                to = [V3((s * 0.30, 5.55, 1.40 - 0.30 * j)), V3((s * 0.27, 4.75, 1.36 - 0.25 * j)), tip]
                q = [p.lerp(o, g_ * (0.55 + 0.45 * z)) for p, o in zip(q, to)]
            re.append([a, b, *q])
        gu.set(Mg, re, S(1.7 * t))
        me.wear(0.78, 0, 0)
        if w == "here":
            kid(me, -0.20, 3.25, PI + 0.10, lean=-0.10 * v, head=0.0, hands=(((-0.215, -0.235, 1.085), (-0.10, -0.55, 0.82), (0.30, -0.85, -0.40)), ((0.215, -0.235, 1.085), (0.10, -0.55, 0.82), (-0.30, -0.85, -0.40))), signs=("open", "open"))
        F(0, (0.7, 3.4, 2.1), (0.0, 6.0, 1.2), 0.8, 50, PALE), F(1, (0.6, 2.0, 2.3), (-0.2, 3.2, 1.0), 0.7, 12, PALE)
        hero, wide = (0.0, 5.7 - 1.6 * z, 1.25), 2.6

    # ================================================================ it is pulling on itself
    elif w in ("when", "clever2", "week"):
        evening()
        ph = 0.0
        if w == "when":
            loop = [(-0.07, 5.72, 0.888), (-0.075, 5.58, 0.895), (-0.20, 5.30, 0.30), (-0.42, 4.95, 0.018), (-0.72, 4.45, 0.012), (-0.55, 3.98, 0.012), (-0.10, 3.86, 0.012), (0.22, 4.15, 0.012), (0.20, 4.70, 0.012), (0.10, 5.15, 0.022), (0.10, 5.38, 0.32), (0.075, 5.58, 0.895), (0.07, 5.72, 0.888)]
            k = (t - t0) / (t1 - t0) * 1.12 - 0.04
            flap = 0.35 + 0.45 * max(0.0, 1 - abs(k - 0.06) / 0.10) + 0.45 * max(0.0, 1 - abs(k - 0.95) / 0.08)
        elif w == "clever2":
            loop = [(-0.07, 5.72, 0.888), (-0.075, 5.58, 0.895), (-0.13, 5.36, 0.50), (-0.20, 5.05, 0.022), (0.0, 4.60, 0.012), (0.20, 5.05, 0.022), (0.13, 5.36, 0.50), (0.075, 5.58, 0.895), (0.07, 5.72, 0.888)]
            k = -1.0
            flap = 0.18
            for d in (0.0, 1.17, 2.40):                         # it says so three times, a little further away each time
                v = t - T("clever2") - d
                flap += 0.55 * max(0.0, S(PI * v / 0.62)) * (0.75 + 0.25 * S(24 * v)) if 0 < v < 0.62 else 0.0
                if -0.35 < v < 0.95:
                    k = (v + 0.35) / 1.30
        else:
            loop = [(-0.07, 5.72, 0.888), (-0.075, 5.58, 0.895), (-0.35, 5.15, 0.10), (-1.10, 4.35, 0.018), (-1.52, 3.20, 0.018), (-1.30, 2.10, 0.018), (-0.55, 1.78, 0.020), (0.15, 1.72, 0.020), (0.85, 1.80, 0.020), (1.55, 2.15, 0.018), (1.75, 3.25, 0.018), (1.15, 4.45, 0.018), (0.35, 5.15, 0.10), (0.075, 5.58, 0.895), (0.07, 5.72, 0.888)]
            k = 1 - (0.28 + 0.40 * ease(t, t0 - 0.2, t1 + 0.3))
            flap = 0.30 + 0.08 * S(9 * t)
        house(0.0, flap, couch=False, tied=0)
        wire(0, loop, 2.2 * (t - t0) * (1 if w != "week" else -1))
        if 0.0 < k < 1.0:
            Y, *_ = M.along(loop, 300, 0, 1, 420)
            q = V3(Y[int(k * 299)])
            g["knot"].matrix_world = tr(q + V3((0, 0, 0.006))) @ rot(5 * k * 2, 4, "Z") @ rot(0.5 * S(9 * k), 4, "X") @ Matrix.Scale(1.25, 4)
            K = q
        else:
            K = V3((0, 5.6, 0.9))
        if w == "week":
            for c_, (x, y, a) in zip(g["ch"], ((-0.86, 3.02, 0.12), (0.98, 3.02, -0.12))):
                c_.location, c_.rotation_euler = (x, y, 0), (0, 0, a)
            see = lambda x, y, a: max(-0.75, min(0.75, math.atan2(K.x - x, y - K.y) - a))    # noqa: E731   everybody looks after it
            me.wear(0.78, 0, 0)
            kid(me, -0.27, 2.62, 0.0, how="kneel", head=0.8 * see(-0.27, 2.62, 0), nod=0.30, hands=[((s * 0.090, -0.215, 0.80), (-s * 0.25, -0.90, -0.30), (0, 0.30, -0.95)) for s in (-1, 1)], face=dict(gaze=(0.4 * see(-0.27, 2.62, 0), -0.4), smile=0.05))
            ph = (t * 0.9 + 0.3) % 1.0
            br.tied(False)
            kid(br, 0.42, 2.66, 0.0, how="kneel", head=0.8 * see(0.42, 2.66, 0), nod=0.28, hands=(((-0.105, -0.265, 0.97), (0.62, -0.42, 0.18), (0.15, 0.10, 0.98)), ((0.105, -0.265, 0.97), (-0.62, -0.42, 0.18), (-0.15, 0.10, 0.98))), signs=("hang", "hang"), face=dict(lids=0.8, gaze=(0.4 * see(0.42, 2.66, 0), -0.4), smile=0.0))
            bowl.matrix_world = tr(br.M @ V3((0, -0.300, 1.000))) @ rot(0.2, 4, "Z")
            ST = dict(drop=0.385, feet=((-0.12, -0.38, 0.0, 0.0), (0.12, -0.38, 0.0, 0.0)))
            LAP = (((-0.13, -0.34, 0.735), (0.12, -0.96, -0.12), (0, 0.10, -0.99)), ((0.13, -0.34, 0.735), (-0.12, -0.96, -0.12), (0, 0.10, -0.99)))
            big(da, -0.86, 3.02, 0.12, hands=LAP, hint=(0.75, 0.25, -0.55), face=dict(yaw=0.8 * see(-0.86, 3.02, 0.12), nod=0.22, gaze=(0, -0.3), smile=0.05), **ST)
            big(mo, 0.98, 3.02, -0.12, hands=LAP, hint=(0.75, 0.25, -0.55), face=dict(yaw=0.8 * see(0.98, 3.02, -0.12), nod=0.22, gaze=(0, -0.3), smile=0.05), **ST)
            F(0, (0.9, 0.5, 2.3), (0.1, 2.8, 0.9), 1.0, 48, PALE), F(1, (0.3, 4.0, 2.4), (0.0, 5.5, 0.8), 0.7, 10, PALE)
            hero, wide = (0.1, 2.6, 0.95), 3.4
        else:
            F(0, (0.8, 3.7, 2.1), (0.0, 5.3, 0.5), 0.7, 18, PALE)
            hero, wide = ((-0.1, 5.0, 0.4), 2.4) if w == "when" else ((0.0, 5.56, 0.90), 1.6)
    elif w == "itself":
        night()
        tug = S(6.2 * (t - t0))                                 # four sleeves against four sleeves
        ou.set(True, 0.0, 0.45 + 0.35 * abs(tug), 1.0, 0.0)
        V_ = lambda x, y, z: V3((M.OX + x, y, z))    # noqa: E731
        Mg = tr(V_(-0.05 + 0.05 * tug, -3.05, -0.18)) @ rot(PI + 0.24 * tug, 4, "Z") @ rot(-0.10, 4, "X")
        re, tips = [], {}
        for i in range(8):
            a, b = gu.shoulder(Mg, i)
            s, j = (1 if i % 2 == 0 else -1), i // 2            # it looks at the door: its sides are the other way round
            sl = V_(0.065 * s, -0.05, 0.895)
            back = V_(0.36 * s, -2.62 - 0.24 * tug * s, 1.06)
            tip = sl.lerp(back, 0.55 + 0.135 * (3 - j)) + V3((0.03 * s, 0, 0.012 * S(11 * t + 2 * i)))
            tips[i] = tip
            mid = b.lerp(tip, 0.48) + V3((s * (0.20 + 0.05 * j), 0, -0.10 - 0.03 * j))
            re.append([a, b, mid, tip.lerp(mid, 0.35) + V3((s * 0.03, -0.02, 0)), tip])
        gu.set(Mg, re, tug)
        for k, s in ((0, 1), (1, -1)):
            sl = V_(0.065 * s, -0.05, 0.895)
            far = V3(gu.tip[0 if s > 0 else 1])
            wire(k, [sl + V3((0, 0.12, 0)), sl, *[V3(gu.tip[q]) for q in ((6, 4, 2, 0) if s > 0 else (7, 5, 3, 1))], far + V3((0.02 * s, -0.10, -0.25)), V_(0.50 * s, -2.55, -0.10), V_(0.78 * s, -2.50, -0.165)], 0.4 * tug * s)
        F(0, (M.OX + 1.1, -0.5, 2.5), (M.OX - 0.0, -2.9, 1.1), 0.8, 26, PALE), F(1, (M.OX - 1.7, -5.0, 2.6), (M.OX + 0.0, -3.0, 1.4), 0.9, 60, PALE)
        hero, wide = (M.OX - 0.05, -2.5, 1.2), 2.6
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
    import skein as M
    import belfry as BF
    mesh = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(me=mesh(q["me"].objs()), bro=mesh(q["bro"].objs()), dad=mesh(q["dad"].objs()), mom=mesh(BF.objs_(q["mom"])), guest=mesh(q["guest"].objs()), couch=[q["couch"].o], man=mesh(M.fam(q["man"].e)), spider=mesh(M.fam(q["sp"].e)),
                sci=mesh(M.fam(q["sci"].e)), bowl=mesh(M.fam(q["cer"][0])), spoon=mesh(M.fam(q["cer"][1])), lamp=mesh(M.fam(q["lamp"].e))), ("fill", "yn_ty", "yn_tw", "yn_tie", "yn_knot", "yn_sw", "yn_sb", "yn_wat", "yn_fall", "yn_fo", "yn_dr")

CAPS = [("v2-0.10", "g1-0.25", 1650)]
RIDE = []
CHOICES = [dict(id="c1", title="WHAT DO YOU DO?", a="CUT IT", b="TIE IT TO THE COUCH", wrong="a", rewind="rw1", again="e1-0.10"),
           dict(id="c2", title="WHAT DO WE DO?", a="HOLD ON TIGHT", b="TIE THE ENDS TOGETHER", wrong="a", rewind="rw2", again="f1-0.10")]
BLACK = [("got1+1.60", "rw1"), ("got2+1.60", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+1.75", "rw2")]
PAIRS = [("me", "bro"), ("me", "mom"), ("me", "dad"), ("bro", "mom"), ("bro", "dad"), ("mom", "dad"), ("me", "sci"), ("me", "guest"), ("me", "couch"), ("man", "spider"), ("bro", "bowl"), ("bro", "spoon"), ("bowl", "spoon")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.4, fadein=0.01, **k):
    return ("tune109", at, to, vol, dict(loop=False, start=0.02 + 1.52 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.6, fadein=0.05, **k):
    return ("low109", at, to, vol, dict(loop=False, start=0.02 + 3.8 * bar, fade=fade, fadein=fadein, **k))


HOME = lambda a, b, v=0.20, start=0.0, **k: ("room109", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
FALL = lambda a, b, v=0.24, start=0.0, **k: ("brook109", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
OUT = lambda a, b, v=0.22, start=0.0, **k: ("night_plains", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
GOES = lambda n, a, b, v, start=0.0, **k: (n, a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MIX = [
    # I pulled a loose thread
    HOME("0", "o1-0.28", 0.20), tune("0", "back1-0.30", 0.24, 0, fade=0.2), one("undo109", "0.38", 0.92, 0.34), one("taut109", "back1-0.10", 1.2, 0.84, 0.0), low("back1+0.02", "b1-0.15", 0.22, 0),
    # across my room, down the stairs, out through the mail slot
    GOES("run109", "b1-0.18", "slot1+0.55", 0.34), low("b1-0.10", "slot1-0.60", 0.18, 1, fade=0.3), GOES("flaps109", "slot1-0.75", "b2-0.16", 0.26), tune("slot1-0.50", "b2-0.18", 0.20, 3, fade=0.3),
    # and my sweater's getting shorter
    one("undo109", "b2-0.10", 2.95, 0.46), tune("b2-0.05", "one1-0.10", 0.18, 4, fade=0.2), one("undo109", "b3-0.08", 1.05, 0.50, start=1.1), tune("two1+0.42", "o1-0.30", 0.26, 7, fade=0.2),
    # an old story from Japan
    FALL("o1-0.28", "c1-0.27", 0.30), tune("o1-0.10", "fall1-0.45", 0.17, 0), one("water_glide", "spider1-0.20", 1.2, 0.26), one("plop109", "spider1-0.18", 0.9, 0.42), GOES("paws109", "spider1+0.25", "foot1-0.80", 0.36),
    GOES("paws109", "foot1-0.74", "in1-0.42", 0.40, 0.3), one("tie109", "foot1+0.10", 0.8, 0.34), one("plop109", "in1+0.62", 0.9, 0.46), tune("in1-0.05", "cute1-0.80", 0.18, 4, fade=0.2),
    *[one("tie109", f"o2{0.62 + 0.94 * i:+.2f}", 0.5, 0.30, start=0.28) for i in range(3)], *[one("plop109", f"o2{1.18 + 0.94 * i:+.2f}", 0.6, 0.34) for i in range(2)], tune("cute1-0.72", "c1-0.30", 0.24, 8, fade=0.3),
    HOME("c1-0.26", "w1-0.10", 0.16, 1.0), tune("c1-0.24", "w1-0.10", 0.24, 0),
    # so I cut it
    HOME("w1-0.10", "rw1", 0.18, 4.0), one("snip109", "cut1", 0.55, 0.86, 0.12), one("whip109", "cut1+0.02", 0.75, 0.62), one("flap109", "quiet1-0.42", 0.5, 0.36), low("quiet1+0.45", "fix1-0.50", 0.20, 2, fade=0.2),
    one("open109", "breaks1-0.62", 1.7, 0.56), one("wool109", "fix1-0.48", 1.5, 0.66), one("shoot109", "got1+0.32", 1.28, 1.00, fade=0.05), one("wool109", "got1-0.02", 0.6, 0.40, start=0.5), ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE),
    # goodbye, couch
    HOME("e1-0.10", "e2-0.14", 0.20, 2.0), one("tie109", "e1-0.10", 0.8, 0.50), tune("e1+0.10", "bye1-0.25", 0.18, 4, fade=0.1), one("couch109", "bye1-0.24", 2.4, 0.98, 0.0, fade=0.4), one("flap109", "bye1+1.72", 0.5, 0.34),
    # a tree stump
    FALL("e2-0.14", "e3-0.23", 0.28, 5.0), tune("e2-0.05", "stump1-0.15", 0.17, 0, fade=0.3), one("wool_coat", "did1+0.70", 0.8, 0.20), one("stump109", "whole1-1.20", 3.5, 0.80), one("ring109", "v1-0.66", 1.8, 0.62), low("down1-1.10", "e3-0.30", 0.20, 3, fade=0.3),
    # that was the mail slot
    HOME("e3-0.22", "c2-0.28", 0.20, 6.0), low("wasnt1+0.60", "slot2-0.05", 0.22, 0, fade=0.05), one("flap109", "slot2+0.08", 0.55, 0.74),
    one("more109", "e4-0.22", 1.55, 0.58), GOES("flaps109", "e4-0.21", "c2-0.30", 0.22), one("lamp109", "lamp1+0.06", 1.0, 0.56), one("fridge109", "fridge1+0.10", 1.1, 0.60), one("slide109", "bro1+0.04", 1.15, 0.54), low("e4+0.90", "c2-0.32", 0.18, 1, fade=0.2),
    HOME("c2-0.29", "w2-0.10", 0.15, 3.0), tune("c2-0.27", "w2-0.10", 0.24, 0),
    # so we held on
    HOME("w2-0.10", "rw2", 0.16, 7.0), low("w2-0.05", "won1-0.28", 0.20, 2, fade=0.05), GOES("flaps109", "w2-0.10", "won1-0.28", 0.20), GOES("rope109", "pulled2-1.12", "won1-0.22", 0.60),
    one("won109", "won1-0.28", 1.5, 0.98), one("crowd_low", "won1-0.02", 1.2, 0.26, fade=0.4), tune("won1+0.05", "here1-0.42", 0.24, 8, fade=0.08), one("guest109", "here1-0.45", 1.9, 0.86), low("here1+0.30", "got2-0.05", 0.22, 0, fade=0.1),
    one("shoot109", "got2+0.32", 1.28, 1.00, fade=0.05), one("wool109", "got2+0.05", 0.7, 0.44, start=0.5), ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE),
    # this end, to that end
    HOME("f1-0.10", "itself1-0.16", 0.18, 5.0), tune("f1-0.08", "when1-1.30", 0.18, 0, fade=0.1), GOES("flaps109", "f1-0.10", "when1-1.40", 0.16), one("tie109", "end1+1.36", 0.9, 0.62, 0.0), one("slipk109", "when1-1.27", 0.9, 0.70),
    GOES("run109", "when1-0.55", "itself1-0.16", 0.38), one("clap109", "when1-0.20", 0.9, 0.52), one("flap109", "when1+1.62", 0.5, 0.46), tune("when1-0.26", "itself1-0.18", 0.18, 5, fade=0.1),
    OUT("itself1-0.16", "v2-0.10", 0.26), one("tug109", "itself1-0.14", 2.1, 0.62),
    HOME("v2-0.10", "g1-0.25", 0.18, 1.0), GOES("run109", "v2-0.10", "g1-0.25", 0.22, 1.0), one("clap109", "clever2-0.06", 0.8, 0.34), one("clap109", "clever2+1.11", 0.8, 0.30), one("clap109", "clever2+2.34", 0.7, 0.26),
    # all week
    HOME("g1-0.25", "g2-0.34", 0.20, 3.0), GOES("run109", "g1-0.25", "g2-0.34", 0.32, 2.0), tune("g1-0.22", "g2-0.36", 0.22, 6, fade=0.2),
    # a new sweater
    HOME("g2-0.34", "end", 0.20, 8.0), tune("g2-0.30", "loose1-0.30", 0.20, 0, fade=0.1), low("loose1-0.25", "end", 0.20, 1, fade=0.1), one("tie109", "loose1+0.02", 0.35, 0.26, fade=0.1),
]
SOUND = dict(drone=[("0", 0.04), ("b1", 0.06), ("o1", 0.03), ("c1", 0.05), ("w1", 0.03), ("quiet1", 0.08), ("rw1", 0.0), ("e1", 0.03), ("e2", 0.03), ("down1", 0.07), ("e3", 0.04), ("slot2", 0.07), ("c2", 0.05), ("w2", 0.08), ("won1", 0.02), ("here1", 0.10), ("rw2", 0.0), ("f1", 0.03), ("itself1", 0.05), ("g1", 0.02), ("loose1", 0.06), ("end", 0.06)],
             booms=[("back1", 0.20), ("quiet1+0.55", 0.20), ("fix1", 0.24), ("v1", 0.26), ("slot2+0.10", 0.24), ("here1-0.02", 0.30)], heart=[("c1", "w1-0.10"), ("c2", "w2-0.10")], sting=[])
EP = dict(
    slug="loosethread", look="mohair", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=CHOICES,
    gap=0.55,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="I pulled a loose thread on my sweater. ... It pulled back.", pre=0.35, post=0.50, marks={"pulled1": "pulled", "sweater1": "sweater", "back1": "back"}),
        dict(id="b1", text="It goes across my room. Down the stairs. And out through the mail slot.", post=0.45, marks={"room1": "room", "stairs1": "stairs", "slot1": "slot"}),
        dict(id="b2", text="And my sweater's getting shorter. ... That's one sleeve.", post=0.75, marks={"short1": "shorter", "one1": "one"}),
        dict(id="b3", text="That's two.", post=0.50, marks={"two1": "two"}),
        dict(id="o1", text="There's an old story from Japan, about a man who sat down by a waterfall. A little spider came out of the water, put a thread around his foot, and went back in.", post=0.40,
             marks={"old1": "old", "man1": "man", "fall1": "waterfall", "spider1": "spider", "foot1": "foot", "in1": "in"}),
        dict(id="o2", text="Then it came out again, with another one. And another one. ... He thought it was cute.", post=0.45, marks={"again1": "again", "another1": "another", "cute1": "cute"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="So I cut it. ... And everything went quiet. Do you know what a spider does, when a thread breaks? ... It comes to fix it.", pre=0.1, post=0.45,
             marks={"cut1": "cut", "quiet1": "quiet", "breaks1": "breaks", "fix1": "fix"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="I tied it to the couch. ... Goodbye, couch.", post=0.60, marks={"tied1": "tied", "couch1": "couch", "bye1": "Goodbye"}),
        dict(id="e2", text="That's what the man did. He tied his thread to a tree stump. And the whole stump went into the water. And then, something down there said,", post=0.25,
             marks={"did1": "did", "stump1": "stump", "whole1": "whole", "down1": "down", "said1": "said"}),
        dict(id="v1", voice="weave109", text="Clever.", post=0.80, marks={"clever1": "Clever"}),
        dict(id="e3", text="That wasn't the story. ... That was the mail slot.", post=0.50, marks={"wasnt1": "wasn't", "slot2": "slot"}),
        dict(id="e4", text="And then there were more of them. One on the lamp. One on the fridge. One on my brother.", post=0.40, marks={"more1": "more", "lamp1": "lamp", "fridge1": "fridge", "bro1": "brother"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="So we held on. All four of us. And we pulled, and we pulled, and we won! ... So now it's here.", pre=0.1, post=0.45, marks={"held1": "held", "four1": "four", "pulled2": "pulled", "won1": "won", "here1": "here"}),
        dict(id="got2", hold=2.4),
        dict(id="rw2", hold=1.7),
        dict(id="f1", text="I tied them all together. This end, to that end. ... So now, whenever it pulls, it's pulling on itself.", post=0.40, marks={"tied2": "tied", "end1": "end", "when1": "whenever", "itself1": "itself"}),
        dict(id="v2", voice="weave109", text="Clever! ... Clever! ... Clever!", post=0.45, marks={"clever2": "Clever"}),
        dict(id="g1", text="It's been at it all week.", post=0.55, gain=0.7, marks={"week1": "week"}),
        dict(id="g2", text="Mom got me a new sweater. ... It has a loose thread. And I know. I know. But", post=0.02, marks={"new1": "new", "loose1": "loose", "know1": "know", "but1": "But"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

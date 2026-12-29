"""Nightmare Minutes EP111, decision video: a very tall tailor stands by the beds of sick people. No gore, nobody dies in the pictures or in the words, and everybody in this film gets better.
Rule for the pictures: PERIWINKLE BLUE is only ever the coats he brings."""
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


SHOTS = (("0", "feet1-0.68", "hook"), ("feet1-0.68", "b1-0.22", "coat"), ("b1-0.22", "tailor1-0.40", "god"), ("tailor1-0.40", "tall1-0.56", "tailor"), ("tall1-0.56", "late1-0.40", "tall"),
         ("late1-0.40", "birth1-2.02", "late"), ("birth1-2.02", "b2-0.18", "party"), ("b2-0.18", "o1-0.18", "see"),
         ("o1-0.18", "better1-0.46", "sick"), ("better1-0.46", "feet2-0.46", "better"), ("feet2-0.46", "go1-0.46", "lady"), ("go1-0.46", "p1-0.20", "road"),
         ("p1-0.20", "feet3-0.74", "lesson"), ("feet3-0.74", "c1-0.26", "atfeet"),
         ("c1-0.26", "w1-0.10", "ask1"), ("w1-0.10", "angry1-0.70", "hide"), ("angry1-0.70", "size1-0.74", "another"), ("size1-0.74", "got1-0.10", "size"),
         ("got1-0.10", "rw1", "got1"), ("rw1", "e1-0.10", "ask1b"), ("e1-0.10", "head2-1.47", "turn"), ("head2-1.47", "e2-0.12", "athead"),
         ("e2-0.12", "e3-0.18", "soup"), ("e3-0.18", "f1-0.20", "low"), ("f1-0.20", "woke1-0.38", "sick2"), ("woke1-0.38", "small1-0.80", "woke"), ("small1-0.80", "c2-0.26", "small"),
         ("c2-0.26", "w2-0.10", "ask2"), ("w2-0.10", "did1-0.42", "other"), ("did1-0.42", "got2-0.10", "sodid"),
         ("got2-0.10", "rw2", "got2"), ("rw2", "g1-0.10", "ask2b"), ("g1-0.10", "one1-0.72", "owe"), ("one1-0.72", "wait1-0.46", "one"), ("wait1-0.46", "v2-0.24", "wait"),
         ("v2-0.24", "g2-0.14", "course"), ("g2-0.14", "told1-1.14", "sits"), ("told1-1.14", "h1-0.14", "facel"),
         ("h1-0.14", "tall2-1.60", "tell"), ("tall2-1.60", "morning1-0.60", "himself"), ("morning1-0.60", "h2-0.14", "morning"),
         ("h2-0.14", "bigger1-1.14", "age1"), ("bigger1-1.14", "three1-0.24", "age2"), ("three1-0.24", "i1-0.14", "hem"),
         ("i1-0.14", "i2-0.14", "old"), ("i2-0.14", "cant1-0.58", "best"), ("cant1-0.58", "this1-1.02", "wait2"), ("this1-1.02", "end", "loop"))
RX, PX = 90.0, 40.0                                             # as in bespoke.py
BX, BY = PX + 0.30, 0.45                                        # round this point her bed turns
KX = 0.06                                                       # where I lie
HEAD, HTURN = (0.80, 1.80), -0.85                               # where he stands when all will be well
A0 = ((-0.95, -0.55, 1.30), (0.36, 1.70, 1.14), 26)             # the first picture and the last
A1 = ((PX + 1.95, 1.95, 1.55), (PX - 0.50, -0.30, 0.95), 17)
A2 = ((1.32, -1.52, 1.64), (-0.22, 0.60, 0.98), 19)
A3 = ((-1.10, 0.05, 1.30), (0.42, 1.30, 0.94), 24)              # the same place, all my life
ME = (PX - 0.62, -0.42)                                         # where I stand when he measures me
SHIFT = -0.62                                                   # how far my bed stands in the room when he has to get behind it


def shot(T, t):
    for a, b, k in SHOTS:
        if t < T(b) or k == SHOTS[-1][2]:
            return k, T(a), T(b)


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="atyourfeet"))
    A = dict(
        hook=[("0", *A0), ("1", (-0.90, -0.40, 1.28), (0.38, 1.70, 1.16), 26)],
        coat=[("0", (KX - 0.03, 1.90, 1.25), (0.10, -0.42, 1.10), 20), ("1", (KX - 0.02, 1.80, 1.22), (0.12, -0.42, 1.14), 22)],
        god=[("0", (0.30, 0.02, 0.86), (-0.12, -1.86, 0.80), 30), ("1", (0.18, -0.12, 0.90), (-0.16, -1.86, 0.84), 31)],
        tailor=[("0", (-0.10, -1.96, 1.08), (0.88, -1.20, 0.98), 25), ("1", (-0.02, -1.90, 1.06), (0.88, -1.20, 1.00), 27)],
        tall=[("0", (-0.10, 0.10, 0.42), (-0.96, -2.05, 1.36), 23), ("1", (-0.16, -0.06, 0.40), (-0.98, -2.05, 1.40), 23)],
        late=[("0", (0.62, -1.02, 1.52), (0.60, -0.62, 1.265), 58), ("1", (0.62, -0.97, 1.49), (0.60, -0.62, 1.270), 62)],
        party=[("0", (-0.62, -1.86, 1.34), (0.60, -0.42, 0.74), 23), ("1", (-0.52, -1.76, 1.26), (0.78, -0.52, 0.68), 23.5)],
        see=[("0", (1.66, -0.52, 1.44), (-0.72, 1.12, 1.04), 22), ("1", (1.64, -0.48, 1.42), (-0.72, 1.12, 1.04), 22)],
        sick=[("0", (0.40, -1.10, 1.30), (-0.20, 1.52, 1.14), 25), ("1", (0.36, -0.98, 1.28), (-0.20, 1.52, 1.14), 25)],
        better=[("0", (-0.15, -1.25, 1.12), (-0.12, 1.20, 1.24), 24), ("1", (-0.13, -1.15, 1.12), (-0.12, 1.20, 1.26), 24)],
        lady=[("0", (-1.28, -1.02, 1.28), (0.66, -0.98, 1.10), 25), ("1", (-1.02, -1.02, 1.27), (0.66, -0.98, 1.14), 26)],
        road=[("0", (RX + 0.06, -2.05, 1.42), (RX + 0.02, 6.0, 1.36), 27), ("1", (RX + 0.06, -1.60, 1.60), (RX + 0.02, 6.0, 1.36), 27)],
        lesson=[("0", (PX + 1.72, 1.55, 1.30), (PX - 1.30, 0.46, 0.86), 27), ("1", (PX + 1.46, 1.46, 1.28), (PX - 1.34, 0.46, 0.90), 28)],
        atfeet=[("0", (BX + 0.05, 2.12, 1.42), (BX + 0.04, -1.15, 1.08), 22), ("1", (BX + 0.05, 1.86, 1.36), (BX + 0.04, -1.15, 1.14), 23)],
        ask1=[("0", (PX + 1.99, 1.98, 1.56), *A1[1:]), ("1", *A1)],
        ask1b=[("0", *A1), ("1", *A1)],
        hide=[("0", (PX - 0.42, -0.72, 1.62), (PX - 1.88, 0.62, 1.20), 27), ("1", (PX - 0.50, -0.62, 1.58), (PX - 1.90, 0.62, 1.20), 28)],
        another=[("0", (PX - 1.18, 0.02, 1.02), (BX - 0.02, -1.15, 1.40), 25), ("another1-0.10", (PX - 1.14, -0.02, 1.02), (BX - 0.02, -1.15, 1.36), 25), ("1", (PX - 1.02, -0.10, 1.04), (BX - 0.06, -1.15, 1.26), 25)],
        size=[("0", (PX + 0.62, -0.88, 1.16), (ME[0], ME[1], 0.96), 34), ("1", (PX + 0.46, -0.84, 1.14), (ME[0], ME[1], 0.99), 35)],
        got1=[("0", (PX + 0.40, -0.78, 1.14), (ME[0], ME[1], 1.06), 38), ("got1+1.55", (PX + 0.12, -0.68, 1.14), (ME[0], ME[1], 1.12), 40), ("1", (PX + 0.11, -0.68, 1.14), (ME[0], ME[1], 1.12), 40)],
        turn=[("0", (BX + 0.05, -0.16, 2.70), (BX, 0.30, 0.30), 15.5), ("1", (BX + 0.05, -0.16, 2.70), (BX, 0.30, 0.30), 15.5)],
        athead=[("0", (PX - 1.02, 1.12, 1.20), (BX + 0.0, -0.72, 1.14), 24), ("1", (PX - 0.90, 0.98, 1.18), (BX + 0.0, -0.72, 1.18), 25)],
        soup=[("0", (BX + 0.92, 1.62, 1.32), (BX - 0.06, -0.10, 0.98), 27), ("1", (BX + 0.84, 1.42, 1.28), (BX - 0.06, -0.12, 1.00), 28)],
        low=[("0", (BX - 0.60, -0.10, 0.98), (BX, -1.15, 1.74), 28), ("v1-0.30", (BX - 0.52, -0.22, 1.04), (BX, -1.15, 1.80), 31), ("v1", (BX - 0.52, -0.22, 1.04), (BX, -1.15, 1.80), 31), ("1", (BX - 0.50, -0.25, 1.05), (BX, -1.15, 1.80), 32)],
        sick2=[("0", (0.78, 0.46, 1.22), (KX, 1.62, 0.93), 33), ("1", (0.66, 0.60, 1.18), (KX, 1.62, 0.95), 35)],
        woke=[("0", (KX - 0.03, 1.84, 1.10), (0.06, -0.42, 1.10), 22), ("woke1+0.45", (KX - 0.03, 1.80, 1.22), (0.06, -0.42, 1.12), 22), ("1", (KX - 0.02, 1.70, 1.22), (0.06, -0.42, 1.16), 23)],
        small=[("0", (0.14, 1.02, 1.12), (0.38, -0.16, 1.00), 33), ("1", (0.16, 0.86, 1.10), (0.38, -0.16, 1.04), 34)],
        ask2=[("0", (1.36, -1.56, 1.65), *A2[1:]), ("1", *A2)],
        ask2b=[("0", *A2), ("1", *A2)],
        other=[("0", (1.02, 1.30, 1.42), (-0.04, 0.10, 0.84), 25), ("1", (0.92, 1.18, 1.38), (-0.04, 0.06, 0.86), 27)],
        sodid=[("0", (-0.02, -0.12, 1.20), (0.05, 2.00, 1.16), 23), ("1", (-0.02, 0.02, 1.18), (0.05, 2.00, 1.20), 24)],
        got2=[("0", (-0.02, 0.10, 1.18), (0.05, 2.00, 1.18), 25), ("got2+1.55", (-0.02, 0.42, 1.18), (0.02, 2.00, 1.12), 27), ("1", (-0.02, 0.44, 1.18), (0.02, 2.00, 1.12), 27)],
        owe=[("0", (0.40, 0.06, 1.26), (KX, 1.44, 1.10), 31), ("1", (0.36, 0.16, 1.25), (KX, 1.44, 1.12), 33)],
        one=[("0", (0.02, 0.36, 1.22), (KX, 1.44, 1.14), 36), ("1", (0.02, 0.42, 1.22), (KX, 1.44, 1.14), 37)],
        wait=[("0", (1.34, -1.48, 1.64), (-0.10, 0.70, 1.02), 21), ("1", (1.28, -1.40, 1.61), (-0.08, 0.74, 1.02), 21.5)],
        course=[("0", (0.44, 0.98, 1.06), (0.02, -0.42, 1.72), 27), ("1", (0.42, 0.86, 1.06), (0.02, -0.42, 1.76), 28)],
        sits=[("0", (-1.12, -0.42, 1.18), (0.86, 1.06, 1.20), 21), ("1", (-1.00, -0.34, 1.12), (0.86, 1.06, 0.98), 23)],
        facel=[("0", (-0.02, 0.60, 1.18), (0.72, 1.02, 1.16), 33), ("1", (0.05, 0.66, 1.18), (0.72, 1.02, 1.18), 36)],
        tell=[("0", (0.60, 0.24, 1.26), (0.04, 1.42, 1.06), 29), ("1", (0.56, 0.32, 1.25), (0.04, 1.42, 1.08), 30)],
        himself=[("0", (0.18, 0.44, 1.10), (0.88, 0.92, 1.08), 32), ("1", (0.24, 0.48, 1.10), (0.88, 0.92, 1.08), 33)],
        morning=[("0", *A3), ("1", *A3)], age1=[("0", *A3), ("1", *A3)], age2=[("0", *A3), ("1", *A3)],
        hem=[("0", (0.16, 0.36, 1.28), (0.66, 0.84, 0.64), 34), ("1", (0.20, 0.40, 1.22), (0.66, 0.84, 0.62), 36)],
        old=[("0", (0.66, 0.42, 1.24), (0.0, 1.62, 0.98), 31), ("1", (0.56, 0.60, 1.20), (0.0, 1.62, 1.01), 34)],
        best=[("0", (0.10, 0.36, 1.14), (0.88, 0.92, 1.00), 29), ("1", (0.17, 0.42, 1.14), (0.88, 0.92, 1.04), 31)],
        wait2=[("0", *A3), ("1", (-1.06, 0.10, 1.29), *A3[1:])],
        loop=[("0", (-1.02, -0.68, 1.31), (0.34, 1.70, 1.13), 26), ("1", *A0)],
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
    import bespoke as M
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
    st.make = dict(rm=lambda: M.Room(m), pa=lambda: M.Parlour(m), ro=lambda: M.Road(m), bd=lambda: M.Bed(m), bt=lambda: M.Bed(m, "be_q4", "be_brass"), la=lambda: M.Lamp(m), tl=lambda: M.Tailor(m), me=lambda: M.me_(m), gi=lambda: M.girl_(m),
                   m1=lambda: M.man_(m, 1), m2=lambda: M.man_(m, 2), m3=lambda: M.man_(m, 3), mo=lambda: M.mom_(m), te=lambda: M.teacher_(m), od=lambda: M.lady_(m), wo=lambda: M.Worn(m), c0=lambda: M.Coat(m), ct=lambda: M.Coat(m, "be_ct", 1.55),
                   lp=lambda: [M.Lap(m, f"be_lp{i}", s, n) for i, (s, n) in enumerate(((0.55, 0), (0.85, 1), (1.20, 2), (1.75, 3)))], ch=lambda: M.chair_(m), arm=lambda: M.arms_(m), tb=lambda: M.table_(m), ck=lambda: M.Cake(m),
                   hat=lambda: M.partyhat(m), bn=lambda: [M.balloon(m), M.balloon(m, "be_ball2", 0.95)], cd=lambda: M.card_(m), wt=lambda: M.Watch(m), nd=lambda: M.needle_(m), th=lambda: M.SN.Thread("be_thr", m["be_lin"]), so=lambda: M.soup_(m),
                   sp=lambda: M.spoon_(m), tm=lambda: M.thermo_(m), tp=lambda: M.bx("be_tp", (0, 0, 0), (0.022, 0.0016, 1.310), m["be_tape"], None, 0.0))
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


WARM, PALE, DIM = (1.0, 0.74, 0.46), (1.0, 0.88, 0.72), (1.0, 0.80, 0.58)
NIGHT, DUSK, DAWN, DAY = ((0.10, 0.07, 0.04), 0.6), ((0.62, 0.42, 0.22), 0.9), ((1.0, 0.72, 0.38), 2.4), ((0.86, 0.70, 0.46), 1.6)


def animate(st, f):
    import birch as BI
    import bespoke as M
    import biscuit as BC
    import boto as BT_
    import gloam as GM
    import gogae as GO
    from mathutils import Matrix, Vector as V3
    PI, S, C, G2 = math.pi, math.sin, math.cos, math.pi / 2
    tr, rot, B, I4 = Matrix.Translation, Matrix.Rotation, M.B, Matrix.Identity(4)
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
    rm, pa, ro, bd, bt, la, tl, me, gi, mo, te, od, wo, c0, ct, lp, ck, wt, th = (g[k] for k in ("rm", "pa", "ro", "bd", "bt", "la", "tl", "me", "gi", "mo", "te", "od", "wo", "c0", "ct", "lp", "ck", "wt", "th"))
    if not hasattr(st, "says"):
        st.says = {k: BI.words("atyourfeet", [k]) for k in ("v1", "g1", "v2", "h1", "h2", "i1", "i2")}
        for q in (g["m1"], g["m2"], g["m3"], te):               # what lies under a quilt
            M.show(q.lg, False)
    lips = lambda k: BI.talk(st.says[k], t)    # noqa: E731
    # ---- everything away
    me.hide(), gi.hide(), tl.hide(), wo.set(), c0.set(), ct.set(), ck.set(), wt.set(), th.lay(), la.set()
    for q in (g["m1"], g["m2"], g["m3"]):
        q.hide()
    for q in (mo, te):
        q.pose(M.FAR, dict(lids=1, smile=0, jaw=0, gaze=(0, 0)))
    od.pose(M.FAR, dict(lids=1, smile=0, jaw=0.0))
    for q in lp:
        q.set()
    tl.g.hands[1].nob.hide_render = False
    for q in (g["tb"], g["hat"], g["cd"], g["nd"], g["so"], g["sp"], g["tm"], g["tp"], *g["bn"], g["ch"]):
        q.matrix_world = M.FAR
    for q in g["arm"]:
        q.place()
    mine = w not in ("road", "lesson", "atfeet", "ask1", "ask1b", "hide", "another", "size", "got1", "turn", "athead", "soup", "low")
    AGE = dict(sick=4, better=4, lady=5, age1=1, age2=2, hem=3, old=3, best=3, wait2=3, loop=3)
    age = AGE.get(w, 0)
    if not mine:
        rm.set(False, 0)
    if w == "road" or mine:
        pa.set(False)
    if w != "road":
        ro.set(False)
    if not mine:
        bd.off()
    if mine or w == "road":
        bt.off()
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

    def indoors(e=70.0, x=0.55, b=1.0, body=True, sway=0.0, hook=(0.30, 0.55)):
        """One lamp. What is above its rim is dark."""
        st.sky((0.30, 0.21, 0.13), (0.16, 0.12, 0.09), 1.0)
        st.amb.default_value = b
        sun(0.0, (1, 1, 1), (0, 0, -1))
        sc.view_settings.exposure = x
        haze((0.22, 0.16, 0.10))
        la.set((*hook, M.HH) if mine else (BX, BY, M.PH), 1.72 if mine else 1.78, e, sway, body)

    def dusk(x=0.45):
        st.sky((0.34, 0.235, 0.145), (0.17, 0.125, 0.095), 1.0)
        st.amb.default_value = 1.0
        sun(0.4, (1.0, 0.84, 0.62), (0.35, 0.55, -0.75), 0.2)
        sc.view_settings.exposure = x
        haze((0.24, 0.17, 0.11))

    def key(k, q, e, side=0.7, up=0.7, dist=1.9, size=0.7, col=PALE):
        """A lamp beside the camera: side in radians (+ to the camera's right)."""
        q = V3(q)
        d = V3((cam.x - q.x, cam.y - q.y, 0)).normalized()
        s = V3((-d.y, d.x, 0))
        F(k, q + (d * C(side) + s * S(side)) * dist + V3((0, 0, up)), q, size, e, col)

    # ---- hands and people
    def own(L):
        """Hands in somebody's own frame, own right first: (wrist, fingers, palm)."""
        def put(X):
            R = X.to_3x3().normalized()
            return tuple(None if q is None else q if isinstance(q, Matrix) else B.grip(X @ V3(q[0]), (R @ V3(q[1])).normalized(), (R @ V3(q[2])).normalized()) for q in L)
        return put

    mir = lambda q: tuple((-p[0], p[1], p[2]) for p in q)    # noqa: E731
    both = lambda q: (q, mir(q))    # noqa: E731
    mix3 = lambda a, b, k: tuple(tuple(V3(p).lerp(V3(q), k)) for p, q in zip(a, b))    # noqa: E731
    SOFT, FLAT = ((0.26, 0.30, 0.34, 0.40), 0.25), ((0.05, 0.05, 0.06, 0.08), 0.20)

    def looks(p, s, face):
        fc = dict(lids=1 - blink(s), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(face or {})
        return fc

    def kid(p, x, y, turn=0.0, z=0.0, hands=None, signs=("rest", "rest"), how="stand", face=None, lean=0.0, **kw):
        for h, q in zip(p.g.hands, signs):
            h.sign(*(q if isinstance(q, tuple) else (q,)))
        kw.setdefault("hint", (0.55, 0.35, -0.60))
        X = tr((x, y, z)) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)
        if hands:
            kw["hands"] = own(hands)(X)
        (p.sit if how == "sit" else p.stand)(x, y, turn, z=z, face=looks(p, 0.0 if p is me else 1.3, face), lean=lean, **kw)
        BC.legs(p, True)
        return X

    def bedframe(at, other):
        return at @ tr((0, 2.375, 0)) @ rot(PI, 4, "Z") if other else at

    edge = lambda up: 1.40 - 0.24 * ease(up, 0.15, 0.75)        # and the quilt slides down as far    # noqa: E731
    quilt = lambda who, x, y: float(M.quilted(who)(x, y))    # noqa: E731

    def resting(who, x, dx, y=1.24):
        """Two hands on the quilt, in the bed's own frame."""
        sl = (quilt(who, x + dx, y + 0.02) - quilt(who, x + dx, y - 0.10)) / 0.12
        n = V3((0, sl, -1)).normalized()
        return tuple(((x + s * dx, y, quilt(who, x + s * dx, y) + 0.040), (-s * 0.28, -0.92, -0.92 * sl), tuple(n)) for s in (-1, 1))

    def lying(p, up=0.0, other=False, at=I4, hands="rest", signs=("rest", "rest"), mineown=False, hint=(0.85, -0.30, -0.40), nod=0.45, yaw=0.0, tilt=0.0, face=None):
        """A child in bed. hands in the bed's frame (mineown: in its own)."""
        s = ease(up, 0.15, 0.75)                                # who sits up comes out of the pillows
        Q = at @ M.propped(KX, 1.285 * p.k, up, other, 1.60 - 0.20 * s, 0.83 + 0.22 * s)
        bf = bedframe(at, other)
        if hands == "rest":
            hands = resting("kid", -KX if other else KX, 0.150, 1.24 - 0.12 * s)
        for h, q in zip(p.g.hands, signs):
            h.sign(*(q if isinstance(q, tuple) else (q,)))
        H = own(hands)(Q @ Matrix.Scale(p.k, 4) if mineown else bf) if hands else (None, None)
        a = bf.to_euler().z
        p.stand(Q.translation.x, Q.translation.y, a, z=Q.translation.z, lean=-(1.15 - up), nod=nod, head=yaw, tilt=tilt, hands=H, hint=hint, face=looks(p, 0.0 if p is me else 1.3, face))
        BC.legs(p, False)
        return Q @ Matrix.Scale(p.k, 4)

    def grown(p, up=0.0, at=I4, hands="rest", mineown=False, hint=(0.85, -0.30, -0.40), curl=None, face=None):
        """Somebody grown in bed."""
        k = getattr(p, "k", 1.0) if p is not te else 1.0
        s = ease(up, 0.15, 0.75)
        Q = at @ M.propped(0.0, 1.285 * k, up, 0.0, 1.60 - 0.20 * s, 0.83 + 0.22 * s)
        if hands == "rest":
            hands = resting("man", 0.0, 0.185, 1.20 - 0.10 * s)
        for h, c in zip(p.g.hands, curl or (SOFT, SOFT)):
            h.set(*c)
        fc = dict(dict(nod=0.45, yaw=0.0, tilt=0.0), **looks(p, 2.1, face))
        kw = dict(hands=own(hands)(Q @ Matrix.Scale(k, 4) if mineown else at) if hands else (None, None), hint=hint)
        if p is te:
            p.pose(Q, fc, **kw)
        else:
            p.pose(Q, fc, None, **kw)
        return Q @ Matrix.Scale(k, 4)

    def tall(x, y, a, hands=None, curl=(None, None), face=None, walk=None, z=0.0, **kw):
        """My godfather. hands: a function of nothing that is asked once his frame is known, or a list in his own metres."""
        X = tr((x, y, z)) @ rot(a, 4, "Z")
        tl.M = X @ Matrix.Scale(tl.k, 4)
        if walk is not None:
            kw = dict(BT_.stride(walk, tl.k), **kw)
        H = hands() if callable(hands) else own(hands)(tl.M) if hands else None
        for h, c in zip(tl.g.hands, curl):
            if c:
                h.set(*c)
        if H:
            kw["hands"] = H
        tl.pose(X, dict(dict(lids=0.86 * (1 - blink(0.9)), smile=0.10, jaw=0.0, gaze=(0.0, -0.1), nod=0.0, yaw=0.0, tilt=0.0), **(face or {})), **kw)
        return tl.M

    def seated(face=None, hands=None, curl=(None, None), lean=0.12, s=1.0, at=None, hint=(0.75, 0.55, -0.55)):
        x, y, a = at or M.CHAIR
        k = tl.k
        X = tl.seat(x, y, a) @ tr((0, 0.04, 0))
        return tall(X.translation.x, X.translation.y, a, hands, curl, face, drop=(0.86 - (M.SEAT + 0.085) / k) * s, lean=lean, feet=((-0.115, -0.350 * s, 0, 0), (0.115, -0.365 * s, 0, 0)), knees=(0.10 * s, 0.10 * s), hint=hint)

    def hold(i, P, out=(0.0, -0.55, -0.83)):
        """His fist round the hook of a hanger."""
        R = tl.M.to_3x3().normalized()
        return GO.clench(tl.g.hands[i], V3(P), R @ V3((1, 0, 0) if i == 0 else (-1, 0, 0)), R @ V3(out), (-1, 1)[i], tl.k, (1.02, 1.05, 1.08, 1.12), 0.85)

    def pin(i, P, F_, n_, gap=0.0024):
        """Something thin between his finger and thumb."""
        h = tl.g.hands[i]
        w_ = GM.pinch(h, V3(P), V3(F_), V3(n_), gap)
        R = B.grip(V3((0, 0, 0)), V3(F_), V3(n_)).to_3x3()
        return B.grip(V3(P) - (V3(P) - w_) * tl.k, V3(F_), V3(n_)) if R else None

    FOLD = both(((-0.100, -0.285, 0.920), (0.88, -0.25, -0.22), (0.12, 0.97, -0.10)))
    HANG1 = (((-0.262, -0.03, 0.80), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)), ((0.262, -0.03, 0.80), (-0.05, -0.12, -0.99), (-0.98, 0.05, -0.05)))
    KNEES = both(((-0.135, -0.262, 0.500), (-0.06, -0.90, -0.36), (0.0, 0.34, -0.94)))
    breath = 0.006 * S(1.7 * t)
    chair = lambda: setattr(g["ch"], "matrix_world", tr((M.CHAIR[0], M.CHAIR[1], 0.0)) @ rot(M.CHAIR[2], 4, "Z"))    # noqa: E731
    chair() if mine and age in (0, 1, 2, 3) else None

    def onquilt():
        """The small coat lies on my bed and waits as well."""
        c0.set(tr((-0.295, 1.08, 0.660)) @ rot(-G2 + 0.02, 4, "X"), False)

    def myhands(bf, up=0.0):
        """What I see of myself: two fists that hold on to the quilt."""
        R = bf.to_3x3()
        for q, s in zip(g["arm"], (1, -1)):                     # my left first
            x = (KX if bf is I4 else -KX) + s * 0.175
            q.h.set((0.62, 0.70, 0.78, 0.86), 0.55)
            W = bf @ V3((x, 1.470, quilt("kid", x, 1.40) + 0.075 + up))
            q.place(B.grip(W, R @ V3((-s * 0.16, -0.94, 0.02)), R @ V3((0.0, -0.10, -1.0))), bf @ V3((x + s * 0.02, 1.80, 0.92)), R @ V3((s * 0.80, 0.0, -0.45)), 0.27)

    def stitch(L, P, lift=1.0, sp=1.05):
        """He sews: right hand with the needle, left hand on the cloth. L: the coat in his lap, P: where the seam is (frame of the chair)."""
        X = tl.seat(*M.CHAIR) if w != "tailor" else tl.seat(0.90, -1.00, 0.0)
        R = X.to_3x3()
        c = (t * sp) % 1.0
        up = (ease(c, 0.10, 0.45) - ease(c, 0.62, 0.95)) * lift
        P = (P[0], P[1], L.high(P[0], P[1]) + 0.004)
        P0 = X @ V3(P)
        d = R @ V3((-0.34 - 0.20 * up, -0.10, 0.94)).normalized()
        N = P0 + d * 0.026 + (R @ V3((-0.100, -0.020, 0.215))) * up
        g["nd"].matrix_world = tr(N) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        eye = N + d * 0.026
        th.lay([P0, P0.lerp(eye, 0.33) - V3((0, 0, 0.030 * (1 - up))) - R @ V3((0.012, 0.0, 0.0)), P0.lerp(eye, 0.70) + R @ V3((0.022, -0.010, -0.010)), eye], 0.0011)
        tl.M = X @ tr((0, 0.04, 0)) @ Matrix.Scale(tl.k, 4)
        a_, b_ = V3((P[0] + 0.255, P[1] + 0.105, 0)), V3((P[0] + 0.035, P[1] + 0.020, 0))      # the other hand holds the cloth down: it lies on whatever is there
        a_.z, b_.z = L.high(a_.x, a_.y) + 0.058, L.high(b_.x, b_.y) + 0.034
        up_ = 0.0                                               # as high as the wool under every part of it, tips included
        for i in range(0, 12):
            q = a_.lerp(b_, i / 9)
            for d_ in (-0.045, 0.0, 0.045):
                up_ = max(up_, L.high(q.x, q.y + d_) + 0.047 - q.z)
        a_.z, b_.z = a_.z + up_, b_.z + up_
        return (pin(0, N + d * 0.008, R @ V3((0.62, -0.42, -0.66)), R @ V3((0.52, 0.10, -0.85))),
                B.grip(X @ a_, R @ (b_ - a_).normalized(), R @ V3((-0.10, -0.10, -0.99))))

    hero, wide = (0, 0, 1.3), 1.0
    # ================================================================ the rule
    if w in ("hook", "loop"):
        indoors(66 + 1.5 * S(2.1 * t))
        rm.set(True, age, NIGHT), bd.put(None, "man" if age else "kid", quilt="be_q3" if age else "be_q0")
        if age:
            grown(g["m3"], 0.06, face=dict(yaw=0.34, nod=0.36, tilt=0.05, smile=0.45, jaw=lips("i2") * 0.7, gaze=(0.30, 0.25)))
        else:
            lying(me, 0.05, yaw=0.50, nod=0.34, face=dict(gaze=(0.35, 0.30), smile=0.35))
        tall(*HEAD, HTURN, FOLD, (SOFT, SOFT), dict(nod=0.30, tilt=0.06 * S(0.9 * t)), lean=0.02 + breath)
        key(0, (0.45, 1.70, 1.05), 7, -0.5, 0.35, 1.9, 0.8, DIM)
        hero, wide = (KX + 0.05, 1.62, 1.05), 1.5
    elif w == "coat":
        indoors(48)
        rm.set(True, 0, NIGHT), bd.put(None, "kid", quilt="be_q0")
        k = ease(t, T("feet1") + 0.05, T("coat1") + 0.12)
        P = V3((0.56, -0.66, 1.14)).lerp(V3((0.42, -0.10, 1.43)), k) + V3((0.10 * S(PI * k), 0, 0))
        tall(0.02, -0.46, PI, lambda: (hold(0, P), own(HANG1)(tl.M)[1]), (None, SOFT), dict(nod=0.28, tilt=-0.05), lean=0.04 + breath)
        c0.hung(P, PI - 0.55 * (1 - k), 0.05 * S(2.6 * (t - t0)) * k, 0.04 * S(1.9 * t))
        myhands(I4)
        hero, wide = (0.3, -0.2, 1.1), 1.6
    # ================================================================ my godfather
    elif w == "god":
        indoors(64)
        rm.set(True, 0, NIGHT), bd.put(None, "", quilt="be_q0")
        kid(me, -0.30, -1.865, PI, hands=both(((-0.180, -0.020, 0.76), (0.02, -0.10, -0.99), (0.98, 0.05, 0.05))), signs=("rest", "rest"), head=-0.42, nod=-0.22, tilt=0.05, face=dict(smile=0.75, gaze=(-0.35, 0.35)))
        g["tp"].matrix_world = tr((-0.095, -1.985, 0.655))
        q = 1.312 + 0.02 * (1 - ease(u, 0.0, 0.35))
        tall(0.25, -1.47, -1.16, lambda: (own(HANG1)(tl.M)[0], B.grip(V3((-0.135, -1.835, q + 0.045)), V3((-0.98, -0.18, -0.06)), V3((-0.05, 0.0, -1.0)))), (SOFT, FLAT), dict(nod=0.35), lean=0.10)
        F(0, (0.9, 0.3, 1.5), (-0.2, -1.8, 0.8), 0.8, 26, DIM), F(1, (-1.2, -0.2, 1.2), (-0.2, -1.8, 0.8), 0.8, 10, DIM)
        hero, wide = (-0.25, -1.75, 1.1), 1.5
    elif w == "tailor":
        indoors(50)
        rm.set(True, 0, NIGHT), bd.put(None, "", quilt="be_q0")
        X = tl.seat(0.90, -1.00, 0.0)
        lp[1].set(X @ tr((0, 0.04, 0)))
        P = (0.075, -0.345, 0.748)
        H = stitch(lp[1], P)
        seated(dict(nod=0.50), lambda: H, (None, FLAT), 0.24, 1.0, (0.90, -1.00, 0.0), (0.95, 0.30, -0.12))
        F(0, (0.35, -2.0, 1.75), (0.92, -1.32, 0.75), 0.45, 9, PALE), F(1, (1.7, -1.7, 1.4), (0.92, -1.32, 0.75), 0.5, 5, DIM)
        hero, wide = X @ V3(P), 1.2
    elif w == "tall":
        indoors(64)
        rm.set(True, 0, NIGHT, 0.95), bd.put(None, "", quilt="be_q0")
        k = u / (t1 - t0)
        y = -3.10 + 0.86 * k
        lean = 0.20 + 0.46 * ease(k, 0.0, 0.30)
        tall(-0.97, y, PI, None, (None, None), dict(nod=0.10 - 0.42 * ease(k, 0.45, 0.85), yaw=0.10), 0.86 * k, lean=lean, drop=0.05)
        F(0, (0.10, -0.2, 0.9), (-0.97, -2.2, 1.5), 0.6, 20, DIM), F(1, (-0.4, -3.6, 1.6), (-0.97, -2.6, 1.5), 0.5, 7, WARM)
        hero, wide = (-0.97, y + 0.55, 1.8), 1.6
    elif w == "late":
        indoors(60)
        rm.set(True, 0, NIGHT), bd.put(None, "", quilt="be_q0")
        W_ = V3((0.60, -0.620, 1.268 + 0.004 * S(2 * t)))
        c = (V3((0.62, -1.00, 1.52)) - W_).normalized()
        fn = V3((-0.93, -0.10, 0.22))
        fn = (fn - c * fn.dot(c)).normalized()
        z_ = (V3((0.05, 0, 1)) - c * c.dot(V3((0.05, 0, 1)))).normalized()
        y_ = -c
        x_ = y_.cross(z_)
        wt.set(tr(W_) @ Matrix((x_, y_, z_)).transposed().to_4x4(), 8.9834 if t < T("late1") - 0.02 else 9.0)
        H1 = B.grip(W_ - fn * 0.140 - c * 0.052, fn, c)
        tall(0.56, -0.17, 0.0, lambda: (own(HANG1)(tl.M)[0], H1), (SOFT, ((0.34, 0.36, 0.40, 0.46), 0.42)), dict(nod=0.4), lean=0.02, hint=(0.75, 0.25, -0.70))
        tl.g.hands[1].nob.hide_render = True
        F(0, (0.10, -1.30, 1.95), W_, 0.35, 5.5, PALE), F(1, (1.2, -1.2, 1.5), W_, 0.4, 2.5, DIM)
        hero, wide = W_, 1.0
    elif w == "party":
        indoors(46, 0.60)
        rm.set(True, 0, NIGHT), bd.put(None, "", quilt="be_q0")
        g["tb"].matrix_world = tr((0.75, -0.55, 0))
        ck.set(tr((0.70, -0.50, 0.602)) @ rot(0.2, 4, "Z"), t, True, 2.2)
        g["ch"].matrix_world = tr((1.22, -1.04, 0)) @ rot(-2.40, 4, "Z")
        g["cd"].matrix_world = tr((0.955, -0.700, 0.603)) @ rot(-0.93, 4, "Z")
        for i, (q, (x, y, a)) in enumerate(zip(g["bn"], ((1.300, -1.130, 0.05), (1.300, -1.130, -0.16)))):
            q.matrix_world = tr((x, y, 0.58)) @ rot(a + 0.03 * S(1.3 * t + i), 4, "Y") @ rot(0.08 * (1 - 2 * i) + 0.02 * S(1.1 * t + 2 * i), 4, "X")
        k = ease(t, T("birth1") - 0.75, T("birth1") - 0.15)
        kid(me, 0.355, -0.105, 0.73, hands=both(((-0.105, -0.300, 0.800), (0.72, -0.62, -0.18), (0.05, 0.10, -0.99))), signs=("rest", "rest"), head=0.10 - 0.25 * k, nod=0.05 + 0.26 * k, face=dict(smile=0.25 - 0.45 * k, gaze=(0.1 * (1 - k), -0.25 * k), lids=(1 - blink()) * (1 - 0.18 * k)), lean=0.05)
        g["hat"].matrix_world = me.h.head.matrix_world @ tr((0.006, 0.014, 0.092)) @ rot(-0.10, 4, "X") @ rot(0.10, 4, "Y")
        F(0, (-0.9, -0.6, 1.6), (0.5, -0.3, 1.0), 0.6, 12, DIM), F(1, (0.2, -2.0, 1.5), (1.2, -1.0, 0.7), 0.6, 9, PALE)
        hero, wide = (0.8, -0.6, 0.8), 2.2
    elif w == "see":
        indoors(68)
        rm.set(True, 0, NIGHT, 0.9), bd.put(None, "kid", quilt="be_q0")
        lying(me, 0.10, yaw=-0.62, nod=0.32, face=dict(gaze=(-0.35, 0.10), smile=0.6))
        y = -1.02 + 1.02 * (t - t0)
        mo.pose(tr((-0.835, y, 0)) @ rot(PI, 4, "Z"), dict(lids=1 - blink(2.2), smile=0.30, jaw=0.0, gaze=(-0.2, -0.1), yaw=-0.45, nod=0.12), **dict(BT_.stride(1.02 * (t - t0), 1.0), hands=(None, None)))
        tall(-1.445, 0.46, G2, both(((-0.165, -0.165, 0.900), (0.0, 0.02, 1.0), (0.0, -1.0, 0.02))), (FLAT, FLAT), dict(nod=0.42, yaw=0.40 - 0.8 * ease(t, t0 + 0.5, t1 - 0.3)), lean=-0.05)
        key(0, (-0.9, 0.8, 1.2), 13, 0.4, 0.3, 2.3, 0.8, DIM)
        hero, wide = (-0.8, 0.5, 1.2), 2.4
    # ================================================================ when somebody's sick
    elif w in ("sick", "better"):
        indoors(66, hook=(0.45, 0.62))
        rm.set(True, 4, NIGHT), bd.put(None, "kid" if w == "sick" else "", 1.40 if w == "sick" else 0.95, quilt="be_q2")
        if w == "sick":
            lying(gi, 0.02, yaw=0.10, nod=0.40, face=dict(lids=0.42 * (1 - blink(1.3)), smile=-0.1), hint=(0.85, -0.2, -0.4))
            fc = dict(nod=0.38, yaw=-0.1)
        else:
            c = ((t - t0) / 0.60) % 1.0
            h = 4 * c * (1 - c)
            up = both(((-0.270, -0.080, 1.50 + 0.05 * h), (-0.30, -0.05, 0.95), (0.05, -1.0, 0.0)))
            kid(gi, 0.03, 1.08, 0.62, 0.592 + 0.40 * h, up, ("open", "open"), nod=-0.08, face=dict(smile=1.0, jaw=0.5, lids=1.0), hint=(0.75, 0.2, -0.3))
            fc = dict(nod=0.10 - 0.22 * h, yaw=-0.1, smile=0.3)
        tall(-0.90, 1.44, 1.10, FOLD, (SOFT, SOFT), fc, lean=0.02 + breath)
        key(0, (-0.1, 1.5, 1.1), 10, 0.5, 0.35, 2.1, 0.8, DIM)
        hero, wide = (0.0, 1.45, 1.05), 1.6
    elif w == "lady":
        indoors(66)
        rm.set(True, 5, DUSK), bd.put(None, "", quilt="be_q1")
        o = (0.66, -1.42)
        od.pose(tr((*o, 0)) @ rot(-2.80, 4, "Z"), dict(lids=1 - blink(0.4), smile=0.55, jaw=0.0, gaze=(0.0, 0.25), nod=-0.30, yaw=0.0))
        wo.set(od)
        k = ease(t, T("puton1") - 0.1, T("puton1") + 0.9)
        n = V3((0.66 - 0.03, -1.42 + 0.115, 1.335))
        tug = 0.010 * S(9 * (t - T("puton1"))) * k * (1 - ease(t, t1 - 0.7, t1 - 0.2))
        tall(0.60, -0.66, -0.16, lambda: (B.grip(n + V3((-0.150, 0.150, 0.030 + tug)), V3((0.42, -0.90, -0.08)), V3((0.80, 0.40, -0.35))), B.grip(n + V3((0.165, 0.150, 0.030 - tug)), V3((-0.42, -0.90, -0.08)), V3((-0.80, 0.40, -0.35)))),
             (((0.45, 0.50, 0.55, 0.60), 0.55),) * 2, dict(nod=0.50, smile=0.2), lean=0.10)
        F(0, (-1.2, -0.3, 1.5), (0.6, -1.2, 1.15), 0.8, 16, DIM), F(1, (-0.9, -1.8, 1.3), (0.6, -1.3, 1.15), 0.7, 11, PALE)
        hero, wide = (0.62, -1.3, 1.3), 1.8
    elif w == "road":
        dusk()
        y = 1.45 + 0.92 * u
        ro.set(True, 62, t, (y, y))
        X = tr((RX + 0.40, y, ro.high(0.40, y))) @ rot(PI, 4, "Z")
        sd = dict(BT_.stride(0.92 * u + 0.2, 1.0, 0.75))
        sd["hands"] = (None, B.grip(V3((RX + 0.090, y + 0.120, 1.385)), V3((-0.90, 0.42, -0.12)), V3((-0.05, 0.10, -1.0))))
        od.pose(X, dict(lids=1 - blink(0.4), smile=0.5, jaw=0.0, yaw=0.42, nod=-0.15), **sd)
        wo.set(od)
        z = ro.high(-0.34, y)
        tall(RX - 0.34, y, PI, lambda: own((((-0.120, -0.240, 0.905), (0.90, -0.34, 0.06), (0.08, 0.30, -0.95)), HANG1[1]))(tl.M), (SOFT, SOFT), dict(nod=0.12, yaw=-0.40), 0.92 * u, z, lean=0.02)
        F(0, (RX + 0.4, -2.6, 2.6), (RX, y, 1.1), 1.0, 60, PALE)
        hero, wide = (RX, y, 1.3), 2.6
    # ================================================================ my piano teacher
    elif w in ("lesson", "atfeet", "ask1", "ask1b", "hide", "another", "size", "got1", "turn", "athead", "soup", "low"):
        phi = 0.0
        if w == "turn":
            phi = PI * ease(t, T("turned1") - 0.02, t1 - 0.12)
        elif w in ("athead", "soup", "low"):
            phi = PI
        BQ = M.bedat(phi)
        indoors(dict(turn=82, low=40).get(w, 72), 0.55, 1.0, w != "turn")
        pa.set(True, NIGHT, (-1.46, 0.55) if w in ("hide", "another", "size", "got1") else (-1.33, 0.55), 0.10 * t)
        pa.pi.set()
        bt.put(BQ, "man", edge(0.10 + 0.62 * ease(t, T("sat1") - 0.35, T("sat1") + 0.45) if w == "soup" else 0.72 if w == "low" else 0.0))
        FT_ = (BX, -1.15)
        if w == "lesson":
            grown(te, 0.0, BQ, face=dict(lids=0.30 * (1 - blink(2.0)), nod=0.42, yaw=0.10))
            pa.pi.set(0.0, (14, 17) if int(2.5 * t) % 2 else (16, 19))
            H = tuple(B.grip(V3((PX - 1.640, 0.55 + s * 0.135, 0.785 + 0.008 * S(8 * t + s))), V3((-0.97, 0, -0.18)), V3((-0.16, 0, -0.98))) for s in (1, -1))
            kid(me, PX - 1.30, 0.55, -G2, 0.120, H, how="sit", head=-0.90 * ease(t, t0 + 0.2, T("piano1") + 0.4), nod=0.06, face=dict(gaze=(-0.30, 0.0)), hint=(0.60, 0.20, -0.70))
            key(0, (PX - 1.2, 0.5, 1.0), 14, -0.5, 0.4, 2.0, 0.8, DIM)
            hero, wide = (PX - 1.2, 0.55, 1.1), 2.2
        elif w in ("atfeet", "ask1", "ask1b"):
            grown(te, 0.0, BQ, face=dict(lids=0.55 * (1 - blink(2.0)), nod=0.42 - 0.08, yaw=0.0, smile=-0.1))
            k = ease(t, t0 + 0.15, T("feet3") + 0.25) if w == "atfeet" else 1.0
            P = V3((BX + 0.62, -1.42, 1.36)).lerp(V3((BX + 0.47, -0.84, 1.66)), k)
            tall(*FT_, PI, lambda: (hold(0, P), own(HANG1)(tl.M)[1]), (None, SOFT), dict(nod=0.28, tilt=-0.04), lean=0.03 + breath)
            ct.hung(P, PI - 0.5 * (1 - k), 0.03 * S(2.2 * t) * k, 0.02 * S(1.7 * t))
            if w != "atfeet":
                kid(me, PX - 0.86, -0.10, 0.86, hands=both(((-0.070, -0.262, 1.040), (0.46, 0.05, 0.88), (0.10, 0.99, 0.0))), signs=("rest", "rest"), head=0.05, nod=-0.10, face=dict(gaze=(0.05, 0.2)), hint=(0.60, 0.10, -0.80))
                key(0, (PX - 0.6, -0.4, 1.1), 15, -0.4, 0.4, 2.4, 0.8, DIM)
                hero, wide = (PX - 0.2, -0.4, 1.1), 3.0
            else:
                hero, wide = (BX + 0.2, -0.95, 1.2), 1.7
        elif w == "hide":
            q = u / (t1 - t0)
            push = 0.42 - 0.30 * ease(q, 0.0, 0.22) + 0.10 * abs(S(9.0 * u)) * (1 - ease(q, 0.35, 0.75))
            pa.pi.set(push, (), True)
            grown(te, 0.0, BQ, face=dict(lids=0.6, nod=0.4))
            th_ = 1.25 * push
            ex, ez = PX - M.PW + 0.012 + 0.330 * C(th_), 1.222 + 0.330 * S(th_) + 0.024
            H = tuple(B.grip(V3((ex + 0.060, 0.55 + s * 0.150, ez + 0.048)), V3((-0.96, 0, -0.10 + 0.6 * S(th_) * 0.6)), V3((-0.10, 0, -0.99))) for s in (1, -1))
            kid(me, PX - 1.46, 0.55, -G2, 0.487, H, ("open", "open"), head=0.95 * ease(q, 0.25, 0.45), nod=0.05, face=dict(gaze=(0.35, 0.05), jaw=0.10, smile=-0.05), lean=0.18, hint=(0.75, 0.30, -0.50))
            key(0, (PX - 1.6, 0.5, 1.4), 24, -0.4, 0.4, 1.9, 0.8, PALE)
            hero, wide = (PX - 1.55, 0.50, 1.45), 1.8
        elif w == "another":
            a = math.atan2(ME[0] - FT_[0], -(ME[1] - FT_[1]))
            k = ease(t, T("another1") - 0.45, T("another1") + 0.40)
            sh = 1 - ease(t, T("another1") - 0.85, T("another1") - 0.45)
            SHR = both(((-0.300, -0.200, 0.940 + 0.02 * S(2.5 * u)), (-0.55, -0.78, 0.22), (-0.10, -0.10, 0.99)))
            BACK = ((-0.150, 0.200, 0.82), (0.55, 0.30, -0.78), (0.2, 0.95, 0.1))
            tl.M = tr((*FT_, 0)) @ rot(a, 4, "Z") @ Matrix.Scale(tl.k, 4)
            P = tl.M @ (V3((-0.24, 0.30, 0.86)).lerp(V3((-0.27, -0.36, 1.00)), k) + V3((-0.16 * S(PI * k), 0, 0)))

            def H():
                q = own((mix3(BACK, SHR[0], sh), mix3(HANG1[1], SHR[1], sh)))(tl.M)
                return (hold(0, P) if k > 0.0 else q[0], q[1])
            tall(*FT_, a, H, (SOFT, SOFT), dict(nod=0.32, tilt=0.12 * sh, yaw=0.0), lean=0.03 + breath)
            if k > 0:
                c0.hung(P, a - 0.4 * (1 - k), 0.05 * S(3.0 * t) * k)
            pa.pi.set(0.10, (), True)
            grown(te, 0.0, BQ, face=dict(lids=0.6, nod=0.4))
            key(0, (*FT_, 1.4), 9, 0.4, 0.2, 1.7, 0.7, DIM)
            hero, wide = (FT_[0] - 0.1, -1.0, 1.3), 1.5
        elif w in ("size", "got1"):
            e = V3((BX - 0.12 - ME[0], -1.10 - ME[1], 0)).normalized()
            a = math.atan2(e.x, -e.y)
            H_ = V3((*ME, 0)) + e * 1.06
            k = ease(t, t0 + 0.0, T("size1") - 0.30) if w == "size" else 1.0
            CM = tr(V3((*ME, 1.058 - 0.10 * (1 - k))) + e * (0.175 + 0.16 * (1 - k))) @ rot(a, 4, "Z")
            c0.set(CM, False)
            X = tr((*ME, 0)) @ rot(a, 4, "Z")

            def H():
                R = CM.to_3x3()
                return tuple(B.grip(CM @ V3((s * 0.190, -0.105, 0.058)), R @ V3((-s * 0.30, 0.82, -0.48)), R @ V3((-s * 0.30, -0.42, -0.86))) for s in (1, -1))
            tall(H_.x, H_.y, a + PI, H, (((0.50, 0.55, 0.60, 0.66), 0.45),) * 2, dict(nod=0.45), lean=0.62, drop=0.05, hint=(0.90, 0.10, -0.40))
            dn = ease(t, T("size1") - 0.4, T("size1") + 0.05) * (1 - ease(t, T("got1") + 0.25, T("got1") + 0.70))
            kid(me, *ME, a, hands=both(((-0.190, 0.060, 0.80), (0.05, 0.02, -0.99), (0.98, 0.05, 0.05))), head=-0.30 * ease(t, T("got1") + 0.25, T("got1") + 0.70), nod=0.02 + 0.38 * dn, face=dict(gaze=(0.0, -0.35 * dn), lids=(1 - blink()) * (1.0 + 0.10 * (1 - dn)), jaw=0.12 * (1 - dn)))
            key(0, (*ME, 1.15), 13, 0.5, 0.35, 1.2, 0.6, PALE)
            hero, wide = X @ V3((0, -0.12, 1.12)), 1.1
        elif w == "turn":
            grown(te, 0.0, BQ, face=dict(lids=1.0, nod=0.30, yaw=0.25 * S(3 * t), jaw=0.25 * ease(t, T("turned1"), T("turned1") + 0.3)))
            X = BQ
            R = X.to_3x3()
            Q = X @ V3((-0.80, 0.33, 0))
            H = tuple(B.grip(X @ V3((-0.615, y, 0.640)), R @ V3((0.97, 0, -0.10)), R @ V3((0.10, 0, -0.99))) for y in (0.20, 0.46))
            kid(me, Q.x, Q.y, G2 + phi, 0.0, H, head=0.0, nod=0.15, step=1.25 * phi, lean=0.22, face=dict(smile=0.1))
            P = V3((BX + 0.44, -1.02, 1.60))
            tall(BX, -1.22, PI, lambda: (hold(0, P), own(HANG1)(tl.M)[1]), (None, SOFT), dict(nod=0.42, yaw=-0.7 * S(phi) + 0.1), lean=0.02)
            ct.hung(P, PI, 0.03 * S(2.2 * t))
            F(0, (BX - 0.4, 0.0, 2.65), (BX, 0.3, 0.4), 1.2, 26, PALE)
            hero, wide = (BX, 0.2, 0.8), 4.0
        elif w == "athead":
            grown(te, 0.10, BQ, face=dict(lids=1 - blink(2.0), nod=0.30, yaw=0.30, smile=0.3))
            q = u / (t1 - t0)
            P = V3((BX + 0.46, -0.98, 1.60 - 0.16 * ease(q, 0.35, 0.8)))
            tall(BX, -1.15, PI, lambda: (hold(0, P), own(HANG1)(tl.M)[1]), (None, SOFT), dict(nod=0.46, yaw=0.42 * S(5.2 * q) - 0.05, tilt=0.12 * ease(q, 0.4, 0.8), smile=-0.1), lean=0.05)
            ct.hung(P, PI, 0.05 * S(2.6 * t))
            key(0, (BX, -0.8, 1.2), 11, 0.5, 0.3, 2.0, 0.8, DIM)
            hero, wide = (BX, -0.95, 1.4), 1.8
        elif w == "soup":
            k = ease(t, T("sat1") - 0.35, T("sat1") + 0.45)
            up = 0.10 + 0.62 * k
            b = ease(t, T("soup1") - 0.40, T("soup1") + 0.25)
            Q = BQ @ M.propped(0.0, 1.285, up)
            bw = Q @ V3((0.0, -0.330, 1.010 + 0.075 * b))
            g["so"].matrix_world = tr(bw) if b > 0.02 else M.FAR
            q0 = bw + V3((0, 0, 0.030))
            CUP = tuple(B.grip(q0 + (BQ.to_3x3() @ V3((s * 0.108, 0.060, -0.020))), BQ.to_3x3() @ V3((-s * 0.22, -0.90, 0.10)), BQ.to_3x3() @ V3((-s * 0.86, -0.20, 0.42))) for s in (-1, 1))
            grown(te, up, BQ, CUP if b > 0.02 else "rest", False, (0.85, 0.10, -0.55), (((0.40, 0.44, 0.48, 0.54), 0.35),) * 2 if b > 0.02 else None, dict(nod=0.10 + 0.10 * b, smile=0.65, lids=1 - blink(2.0), yaw=-0.25))
            kid(me, BX - 0.84, -0.02, 1.15, hands=both(((-0.062, -0.262, 1.060), (0.30, -0.30, 0.90), (0.90, 0.10, -0.30))), signs=("open", "open"), head=0.10, nod=0.02, face=dict(smile=0.9, gaze=(0.1, 0.05)), hint=(0.70, 0.20, -0.65))
            P = V3((BX + 0.46, -1.02, 1.44))
            tall(BX, -1.15, PI, lambda: (hold(0, P), own(HANG1)(tl.M)[1]), (None, SOFT), dict(nod=0.50, tilt=0.10, smile=-0.1), lean=0.05)
            ct.hung(P, PI, 0.02 * S(2.6 * t))
            key(0, (BX - 0.2, 0.0, 1.1), 14, 0.5, 0.4, 1.9, 0.8, DIM)
            hero, wide = (BX - 0.1, 0.0, 1.1), 2.0
        else:                                                   # low: a very long time. And then he said
            up = ease(t, T("v1") - 0.42, T("v1") + 0.10) * (1 - ease(t, T("v1_e") + 0.55, t1))
            RAISE = ((-0.150, -0.330, 1.300), (0.08, -0.06, 0.99), (0.20, -0.97, -0.05))
            tall(BX, -1.15, PI - 0.30, own((mix3(HANG1[0], RAISE, up), HANG1[1])) and (lambda: own((mix3(HANG1[0], RAISE, up), HANG1[1]))(tl.M)), (((0.26 - 0.22 * up, 0.30 + 0.74 * up, 0.34 + 0.74 * up, 0.40 + 0.70 * up), 0.25 + 0.47 * up), SOFT),
                 dict(nod=0.34, yaw=0.0, jaw=lips("v1"), lids=0.92 * (1 - blink(0.9)), gaze=(0.0, -0.25)), lean=0.06 + breath)
            grown(te, 0.72, BQ, face=dict(smile=0.4))
            F(0, (BX - 0.9, 0.0, 1.3), (BX, -1.15, 1.9), 0.5, 5.0, DIM)
            hero, wide = (BX, -1.0, 1.95), 1.3
    # ================================================================ then I got sick
    elif w == "sick2":
        indoors(56)
        rm.set(True, 0, NIGHT), bd.put(None, "kid", quilt="be_q0")
        lying(me, 0.0, yaw=0.12 + 0.05 * S(0.8 * t), nod=0.44, face=dict(lids=(0.46 - 0.16 * ease(t, T("got2x"), t1)) * (1 - blink()), smile=-0.15, jaw=0.06, gaze=(0.1, -0.1)))
        g["tm"].matrix_world = me.h.head.matrix_world @ tr((0.010, -0.0835, -0.0400)) @ rot(0.16, 4, "Z") @ rot(0.10, 4, "X")
        key(0, (KX, 1.65, 1.0), 6, 0.6, 0.4, 1.4, 0.6, PALE)
        hero, wide = me.h.head.matrix_world @ V3((0, -0.08, 0)), 1.0
    elif w in ("woke", "small"):
        indoors(62)
        rm.set(True, 0, NIGHT), bd.put(None, "kid", quilt="be_q0")
        myhands(I4)
        k = ease(t, t0, T("small1") + 0.10) if w == "small" else 0.0
        P = V3((0.40, -0.12, 0.98 + 0.42 * k)) if w == "small" else None
        BACK = ((-0.140, 0.190, 0.80), (0.60, 0.25, -0.76), (0.15, 0.97, 0.1))
        tall(0.02, -0.46, PI, (lambda: (hold(0, P), own(HANG1)(tl.M)[1])) if P else [BACK, mir(BACK)], (None if P else SOFT, SOFT), dict(nod=0.34, tilt=0.05), lean=0.04 + breath, **({} if P else dict(hint=(0.85, 0.50, -0.30))))
        if P:
            c0.hung(P, PI + 0.10, 0.07 * S(3.0 * (t - t0)), 0.03 * S(2.3 * t))
        hero, wide = ((0.38, -0.15, 1.0) if w == "small" else (0.02, -0.5, 1.2)), 1.5
    elif w in ("ask2", "ask2b", "wait"):
        indoors(66)
        rm.set(True, 0, NIGHT), bd.put(None, "kid", edge(0.80 if w == "wait" else 0.12), quilt="be_q0")
        P = V3((0.42, -0.10, 1.36))
        if w == "wait":
            q = ease(t, T("wait1") - 0.2, T("wait1") + 0.5)
            lying(me, 0.80, hands=both(((-0.105, -0.300, 1.020 + 0.05 * q), (0.55, -0.45, 0.66), (0.80, 0.10, -0.55))), signs=("open", "open"), mineown=True, nod=-0.05, yaw=0.0, face=dict(jaw=lips("g1"), gaze=(0.0, 0.25), smile=0.1), hint=(0.70, 0.10, -0.70))
        else:
            lying(me, 0.12, yaw=0.0, nod=0.20, face=dict(gaze=(0.0, 0.25), lids=1.0 - blink()))
        tall(0.02, -0.46, PI, lambda: (hold(0, P), own(HANG1)(tl.M)[1]), (None, SOFT), dict(nod=0.30, tilt=-0.18 * ease(t, T("story1") - 0.3, T("story1") + 0.4) if w == "wait" else -0.04), lean=0.04 + breath)
        c0.hung(P, PI + 0.05, 0.03 * S(2.0 * t), 0.02 * S(1.6 * t))
        key(0, (0.0, 1.3, 1.0), 13, -0.35, 0.35, 2.4, 0.8, DIM)
        hero, wide = (0.05, 0.9, 1.0), 2.6
    elif w in ("other", "sodid", "got2"):
        indoors(66)
        rm.set(True, 0, NIGHT)
        at = tr((0, SHIFT, 0))
        bd.put(at, "kid", 1.40, True, "be_q0")
        BF_ = bedframe(at, True)
        if w == "other":
            k = ease(t, t0 + 0.05, T("turned2") + 0.55)
            lying(me, 0.62 * (1 - k) + 0.04, True, at, yaw=0.55 * (1 - k) + 0.30 * k, nod=0.30, face=dict(smile=0.35 + 0.45 * k, gaze=(0.25, 0.10), lids=1 - blink()))
            key(0, (0.0, 0.1, 1.0), 9, 0.4, 0.4, 1.7, 0.7, PALE)
            hero, wide = (0.0, 0.15, 1.0), 1.4
        else:
            myhands(BF_)
            k = ease(t, T("got2") - 0.05, T("got2") + 1.4) if w == "got2" else 0.0
            P = V3((-0.40 + 0.18 * k, 1.44 - 0.02 * k, 1.50 - 0.02 * k))
            tall(0.05, 1.96, 0.0, lambda: (hold(0, P), own(HANG1)(tl.M)[1]), (None, SOFT), dict(nod=0.34, tilt=0.08 * S(0.9 * t)), lean=0.04 + 0.20 * k + breath)
            c0.hung(P, 0.0, 0.05 * S(2.6 * t))
            F(0, (-0.9, 0.3, 1.5), (0.0, 1.9, 1.3), 0.7, 12, DIM)
            hero, wide = (0.0, 1.5, 1.2), 1.6
    elif w in ("owe", "one"):
        indoors(60)
        rm.set(True, 0, NIGHT), bd.put(None, "kid", edge(0.82), quilt="be_q0")
        DOWN = both(((-0.150, -0.330, 0.900), (0.20, -0.90, -0.20), (0.10, 0.10, -0.99)))
        if w == "owe":
            k = ease(t, T("nine1") - 0.42, T("nine1") - 0.02)
            H = mix3(DOWN[0], ((-0.170, -0.250, 1.190), (-0.06, -0.10, 0.99), (0.05, -0.99, -0.10)), k), mix3(DOWN[1], ((0.170, -0.250, 1.190), (0.06, -0.10, 0.99), (-0.05, -0.99, -0.10)), k)
            sg = ("open", "B") if k > 0.35 else ("rest", "rest")
        else:
            k = ease(t, t0, T("one1") - 0.10)
            H = mix3(((-0.170, -0.250, 1.190), (-0.06, -0.10, 0.99), (0.05, -0.99, -0.10)), ((-0.150, -0.285, 1.170), (0.02, -0.10, 0.99), (0.15, -0.98, -0.10)), k), mix3(((0.170, -0.250, 1.190), (0.06, -0.10, 0.99), (-0.05, -0.99, -0.10)), DOWN[1], k)
            sg = ("point", "rest")
        lying(me, 0.82, hands=H, signs=sg, mineown=True, nod=-0.10, yaw=0.0, tilt=0.05 * S(1.3 * t), face=dict(jaw=lips("g1"), smile=0.15, gaze=(0.0, 0.15), lids=1.04 - blink()), hint=(0.60, 0.15, -0.75))
        key(0, (KX, 1.45, 1.05), 7, 0.5, 0.35, 1.5, 0.6, PALE)
        hero, wide = me.h.head.matrix_world @ V3((0, -0.12, 0)), 1.2
    elif w == "course":
        indoors(46)
        rm.set(True, 0, NIGHT), bd.put(None, "kid", edge(0.80), quilt="be_q0")
        k = ease(t, T("course1") + 0.25, t1)
        P = V3((0.42, -0.14, 1.36 - 0.30 * k))
        tall(0.02, -0.46, PI - 0.18, lambda: (hold(0, P), own(HANG1)(tl.M)[1]), (None, SOFT), dict(nod=0.26 + 0.20 * S(PI * ease(t, T("course1") - 0.15, T("course1") + 0.65)), jaw=lips("v2"), lids=0.92 * (1 - blink(0.9)), gaze=(0.0, -0.25), smile=0.2), lean=0.05 + breath)
        c0.hung(P, PI, 0.03 * S(2.0 * t))
        F(0, (0.7, 1.2, 1.3), (0.02, -0.46, 1.8), 0.5, 6.0, DIM)
        hero, wide = (0.02, -0.35, 1.9), 1.3
    elif w in ("sits", "facel", "tell", "himself", "morning"):
        day = w == "morning"
        indoors(26 if day else 66, 0.62 if day else 0.55, 1.5 if day else 1.0)
        rm.set(True, 0, DAWN if day else NIGHT), bd.put(None, "kid", edge(0.80), quilt="be_q0")
        onquilt()
        if day:
            F(2, (1.88, 0.66, 1.75), (0.1, 1.5, 0.9), 0.8, 60, (1.0, 0.72, 0.40)), F(3, (1.80, 0.45, 1.55), (0.0, 0.4, 0.7), 0.8, 24, (1.0, 0.72, 0.40))
        if w == "sits":
            s = ease(t, T("sat2") - 0.20, T("sat2") + 1.00)
            seated(dict(nod=0.10 + 0.30 * S(PI * s), smile=0.15, yaw=-0.12), mix3(HANG1[0], KNEES[0], s) and [mix3(HANG1[0], KNEES[0], s), mix3(HANG1[1], KNEES[1], s)], (SOFT, SOFT), 0.12 + 0.42 * S(PI * s), s)
            lying(me, 0.70, yaw=0.45, nod=0.12, face=dict(gaze=(0.3, 0.1), smile=0.3))
            key(0, (0.9, 1.0, 1.0), 11, 0.4, 0.3, 1.9, 0.8, DIM)
            hero, wide = (0.90, 1.0, 1.25), 2.0
        elif w == "facel":
            k = ease(t, t0 + 0.2, T("told1") + 0.3)
            seated(dict(nod=0.02 - 0.06 * k, yaw=-0.24, tilt=0.10 * k, lids=(0.92 + 0.12 * k) * (1 - blink(0.9)), smile=0.10 + 0.25 * k, gaze=(-0.15, 0.05)), KNEES, (SOFT, SOFT), 0.18 + 0.16 * k)
            key(0, (0.85, 0.95, 1.15), 7, 0.5, 0.25, 1.3, 0.6, PALE)
            hero, wide = tl.eye, 1.2
        elif w == "tell":
            z = ease(t, T("told2") - 0.1, T("told2") + 0.5)
            H = ((-0.230 - 0.02 * S(3.1 * t), -0.265, 1.080 + 0.05 * S(4.3 * t)), (-0.30, -0.45, 0.80), (0.35, -0.55, 0.60)), ((0.230 + 0.02 * S(2.7 * t), -0.265, 1.080 + 0.05 * S(3.9 * t + 1.2)), (0.30, -0.45, 0.80), (-0.35, -0.55, 0.60))
            lying(me, 0.82, hands=H, signs=("open", "open"), mineown=True, nod=-0.02, yaw=0.50, face=dict(jaw=lips("h1"), smile=0.35 * z, gaze=(0.25, 0.05)), hint=(0.75, 0.10, -0.60))
            seated(dict(nod=0.05, yaw=-0.24, lids=1 - blink(0.9)), KNEES, (SOFT, SOFT), 0.20)
            key(0, (0.1, 1.5, 1.05), 9, -0.5, 0.4, 1.7, 0.7, PALE)
            hero, wide = me.h.head.matrix_world @ V3((0, -0.08, 0)), 1.6
        elif w == "himself":
            a = ease(t, T("tall2") + 0.75, T("tall2") + 1.25)   # he looks at his watch
            b = ease(t, T("tall2") + 1.75, T("tall2") + 2.35)   # and puts it away
            up = ease(t, T("tall2") - 0.15, T("tall2") + 0.30)  # he sits up straight: tall? he?
            lean = 0.24 - 0.16 * up + 0.10 * a - 0.04 * b
            LOOK = ((0.235, -0.300, 0.650), (-0.72, -0.62, 0.10), (-0.05, 0.10, 0.99))
            POCK = ((0.200, -0.170, 0.560), (-0.92, 0.10, -0.28), (-0.10, 0.98, 0.0))
            H1 = mix3(mix3(KNEES[1], LOOK, a), POCK, b)
            seated(dict(nod=0.02 - 0.05 * up + 0.42 * a * (1 - b), yaw=-0.24 + 0.30 * a * (1 - b), tilt=0.10 * (1 - up) + 0.08 * b, lids=(1.0 + 0.10 * up * (1 - a)) * (1 - blink(0.9)), smile=0.15 + 0.35 * b, gaze=(-0.15 * (1 - a), 0.05 - 0.45 * a * (1 - b))), [KNEES[0], H1], (SOFT, ((0.34, 0.36, 0.40, 0.46), 0.42)), lean)
            if 0.35 < a and b < 0.80:
                X = tl.g.hands[1].root.matrix_world
                R = X.to_3x3().normalized()
                wt.set(tr(X.translation + R @ V3((0.0, -0.052, 0.140))) @ R.to_4x4() @ rot(-G2, 4, "Y"), 6.0)
            key(0, (0.85, 0.95, 1.12), 7, 0.5, 0.25, 1.3, 0.6, PALE)
            hero, wide = tl.eye, 1.4
        else:
            k = ease(t, T("finished1") - 0.45, T("finished1") - 0.05)
            H0 = mix3(((-0.150, -0.330, 0.900), (0.20, -0.90, -0.20), (0.10, 0.10, -0.99)), ((-0.160, -0.285, 1.180), (0.02, -0.10, 0.99), (0.15, -0.98, -0.10)), k)
            lying(me, 0.78, hands=(H0, ((0.150, -0.330, 0.900), (-0.20, -0.90, -0.20), (-0.10, 0.10, -0.99))), signs=("point" if k > 0.3 else "rest", "rest"), mineown=True, nod=0.0, yaw=0.40, face=dict(smile=0.7, gaze=(0.25, 0.0), jaw=lips("h1") * k), hint=(0.60, 0.15, -0.75))
            seated(dict(nod=0.02, yaw=-0.24, smile=0.25, lids=1 - blink(0.9)), KNEES, (SOFT, SOFT), 0.22 + 0.06 * k)
            key(0, (0.4, 1.4, 1.05), 12, 0.3, 0.4, 1.9, 0.9, PALE)
            hero, wide = (0.35, 1.35, 1.05), 2.4
    # ================================================================ and I'm still not finished
    elif w in ("age1", "age2", "hem", "old", "best", "wait2"):
        day = age in (1, 2)
        rise = dict(age1=0.74, age2=0.74, hem=0.50, old=0.44 + 0.02 * S(1.6 * t), best=0.44, wait2=0.44 - 0.30 * ease(t, T("ends1") - 0.5, t1))[w]
        indoors(34 if day else 60, 0.60 if day else 0.55, 1.4 if day else 1.0)
        rm.set(True, age, {1: DAY, 2: ((0.90, 0.52, 0.24), 1.7), 3: NIGHT}[age]), bd.put(None, "man", edge(rise), quilt=f"be_q{age}")
        L = lp[age]
        L.set(tl.seat(*M.CHAIR) @ tr((0, 0.04, 0)))
        if day:
            F(2, (1.88, 0.66, 1.75), (0.1, 1.5, 0.9), 0.8, 46, (1.0, 0.82, 0.56) if age == 1 else (1.0, 0.62, 0.30)), F(3, (1.80, 0.45, 1.55), (0.0, 0.4, 0.7), 0.8, 18, (1.0, 0.80, 0.54))
        P = (0.115, -0.350, 0.758)
        H = stitch(L, P, 0.50 if w not in ("best", "wait2") else 0.25, 1.05 if w not in ("best", "wait2") else 0.45)
        fc = dict(nod=0.36, yaw=-0.10, smile=0.2, lids=0.9 * (1 - blink(0.9)))
        if w in ("best", "wait2"):
            q = ease(t, T("best1") - 0.2, T("best1") + 0.6)
            fc = dict(nod=0.0, yaw=-0.24, tilt=0.10 * S(0.8 * t), smile=0.25 + 0.25 * q, lids=1.06 - blink(0.9), gaze=(-0.15, 0.05))
        elif w == "age2":
            fc = dict(nod=0.05, yaw=-0.24, smile=0.35, lids=1 - blink(0.9), jaw=0.10)
        seated(fc, lambda: H, (None, FLAT), 0.24 + (0.06 if w in ("best", "wait2") else 0.0), hint=(0.70, 0.45, -0.62))
        who = g[f"m{age}"]
        TALK = ((-0.260 - 0.02 * S(2.9 * t), -0.300, 1.060 + 0.05 * S(3.7 * t)), (-0.25, -0.55, 0.78), (0.35, -0.50, 0.66)), ((0.260 + 0.03 * S(2.3 * t), -0.300, 1.080 + 0.05 * S(3.1 * t + 1.0)), (0.25, -0.55, 0.78), (-0.35, -0.50, 0.66))
        if w in ("age1", "age2"):
            grown(who, rise, hands=TALK if age == 1 else (TALK[0], ((0.200, -0.330, 0.880), (-0.25, -0.90, -0.15), (-0.05, 0.10, -0.99))), mineown=True, curl=(FLAT, FLAT), hint=(0.80, 0.10, -0.55), face=dict(nod=0.02, yaw=0.40, smile=0.55, jaw=max(0.0, 0.22 * S(9 * t)) if age == 1 else 0.18 * max(0.0, S(8 * t)), gaze=(0.25, 0.0)))
            key(0, (0.4, 1.4, 1.05), 12, 0.3, 0.4, 1.9, 0.9, PALE)
            hero, wide = (0.35, 1.35, 1.05), 2.4
        elif w == "hem":
            F(0, (0.05, 0.10, 1.70), (0.66, 0.84, 0.64), 0.45, 9, PALE)
            grown(who, rise, face=dict(nod=0.2, yaw=0.4))
            hero, wide = tl.seat(*M.CHAIR) @ V3(P), 1.6
        elif w == "old":
            q = ease(t, T("ninety1") - 0.6, T("ninety1") + 0.1)
            grown(who, rise, face=dict(nod=0.14, yaw=0.18 * (1 - q), tilt=0.05, smile=0.35 + 0.35 * q, jaw=lips("i1"), gaze=(0.12 * (1 - q), 0.0)))
            key(0, (0.0, 1.6, 1.05), 8, 0.5, 0.35, 1.5, 0.7, PALE)
            hero, wide = who.eye, 1.2
        elif w == "best":
            grown(who, rise, face=dict(nod=0.14, yaw=0.40, smile=0.4))
            key(0, (0.85, 0.95, 1.05), 8, 0.5, 0.25, 1.4, 0.6, PALE)
            hero, wide = tl.eye, 1.6
        else:
            grown(who, rise, face=dict(nod=0.16, yaw=0.40, smile=0.5, jaw=lips("i2") * 0.8, gaze=(0.25, 0.05)))
            key(0, (0.4, 1.4, 1.05), 11, 0.3, 0.4, 1.9, 0.9, PALE)
            hero, wide = (0.35, 1.35, 1.05), 2.4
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
    import bespoke as M
    import belfry as BF
    mesh = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(me=mesh(q["me"].objs()), girl=mesh(q["gi"].objs()), m1=mesh(q["m1"].objs()), m2=mesh(q["m2"].objs()), m3=mesh(q["m3"].objs()), mom=mesh(BF.objs_(q["mo"])), teacher=mesh(BF.objs_(q["te"])), lady=mesh(BF.objs_(q["od"])), worn=mesh(q["wo"].objs()), tailor=mesh(q["tl"].objs()),
                coat=mesh(q["c0"].all), long=mesh(q["ct"].all), chair=mesh(M.fam(q["ch"])), cake=mesh(M.fam(q["ck"].e)), table=mesh(M.fam(q["tb"])), hat=mesh(M.fam(q["hat"])), watch=mesh(M.fam(q["wt"].e)), bowl=mesh(M.fam(q["so"])), lap=mesh([o for L in q["lp"] for o in L.all]),
                bed2=mesh(q["bt"].all)), ("fill", "be_l", "be_tp", "be_thr", "be_nd", "be_pr", "af_tracks", "be_rfl", "be_pfl", "be_bn", "be_th")

CAPS = []
RIDE = []
CHOICES = [dict(id="c1", title="WHAT DO YOU DO?", a="HIDE THE COAT", b="TURN THE BED AROUND", wrong="a", rewind="rw1", again="e1-0.10"),
           dict(id="c2", title="WHAT DO YOU DO NOW?", a="LIE THE OTHER WAY AROUND", b="ASK FOR YOUR PRESENT", wrong="a", rewind="rw2", again="g1-0.10")]
BLACK = [("got1+1.60", "rw1"), ("got2+1.60", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+1.75", "rw2")]
PAIRS = [("me", "tailor"), ("me", "coat"), ("tailor", "lady"), ("tailor", "mom"), ("tailor", "chair"), ("tailor", "teacher"), ("tailor", "bed2"), ("me", "bed2"), ("long", "bed2"), ("me", "table"), ("me", "cake"), ("chair", "table"), ("me", "chair"), ("girl", "tailor"),
         ("m1", "tailor"), ("m2", "tailor"), ("m3", "tailor"), ("tailor", "worn"), ("teacher", "bowl"), ("lap", "chair")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.4, fadein=0.01, **k):
    return ("tune111", at, to, vol, dict(loop=False, start=0.02 + 1.62 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.6, fadein=0.05, **k):
    return ("low111", at, to, vol, dict(loop=False, start=0.02 + 3.8 * bar, fade=fade, fadein=fadein, **k))


HOME = lambda a, b, v=0.20, start=0.0, **k: ("room111", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
SEW = lambda a, b, v: ("sew111", a, b, v, dict(LOOP, start=0.0))    # noqa: E731
MIX = [
    # the rule
    HOME("0", "o1-0.18", 0.18), low("0", "feet1-0.68", 0.24, 0, 0.3), one("hook111", "feet1-0.10", 1.3, 0.42), one("step111", "feet1-0.55", 1.1, 0.34, lp=1400), one("little111", "coat1+0.02", 1.0, 0.20),
    tune("b1-0.22", "birth1-2.02", 0.21, 0, 0.35),
    one("tape111", "god1-0.42", 0.9, 0.34), SEW("tailor1-0.40", "tall1-0.56", 0.36), one("duck111", "tall1-0.56", 1.95, 0.46), one("watch111", "late1-0.42", 2.2, 0.30), one("nine111", "late1+0.02", 1.6, 0.26),
    low("birth1-2.02", "b2-0.10", 0.24, 1, 0.5), one("party111", "birth1-2.00", 3.2, 0.34), one("little111", "birth1+0.10", 1.8, 0.20),
    one("slip111", "b2-0.10", 2.4, 0.38), tune("b2-0.18", "o1-0.18", 0.18, 6, 0.3),
    # when somebody's sick
    HOME("o1-0.18", "go1-0.46", 0.16, 4.0), low("o1-0.18", "better1-0.46", 0.24, 0, 0.3), one("fever111", "o1+0.60", 2.4, 0.22),
    tune("better1-0.46", "feet2-0.46", 0.26, 2, 0.12), one("bounce111", "better1-0.46", 1.9, 0.46),
    low("feet2-0.46", "p1-0.20", 0.26, 2, 0.5), one("collar111", "feet2+0.10", 2.0, 0.40),
    ("snow_hush", "go1-0.46", "p1-0.20", 0.26, dict(LOOP)), one("snow111", "go1-0.44", 2.5, 0.40),
    # my piano teacher
    HOME("p1-0.20", "c1-0.28", 0.17, 1.0), one("piano111", "p1-0.16", 3.0, 0.42), one("step111", "feet3-0.70", 1.1, 0.46), low("feet3-0.74", "c1-0.20", 0.30, 0, 0.3), one("hook111", "feet3-0.10", 1.3, 0.46),
    HOME("c1-0.28", "w1-0.10", 0.15, 6.0), tune("c1-0.28", "w1-0.10", 0.24, 0),
    HOME("w1-0.10", "got1-0.10", 0.17, 3.0), one("stuff111", "w1-0.08", 2.6, 0.52), low("angry1-0.70", "got1-0.10", 0.24, 1, 0.3), one("another111", "another1-0.72", 1.6, 0.52), one("fit111", "size1-0.72", 1.2, 0.50),
    one("nine111", "size1+0.30", 1.4, 0.18), tune("got1-0.08", "rw1", 0.36, 9, 0.1), one("vhs_rewind", "rw1", 1.6, 0.5),
    HOME("rw1", "e1-0.10", 0.15, 6.0), tune("rw1+0.10", "e1-0.10", 0.20, 3, 0.2),
    HOME("e1-0.10", "f1-0.20", 0.17, 2.0), one("roll111", "turned1-0.16", 2.9, 0.62), one("nine111", "head2-0.02", 1.4, 0.26), low("head2-1.47", "e2-0.12", 0.22, 3, 0.3),
    tune("e2-0.12", "e3-0.18", 0.24, 6, 0.3), one("bed_creak", "sat1-0.30", 1.2, 0.26), one("soup111", "soup1+0.06", 1.5, 0.40),
    one("stare111", "e3-0.18", 3.6, 0.50), low("e3-0.18", "f1-0.20", 0.28, 0, 0.6),
    # then I got sick
    HOME("f1-0.20", "c2-0.28", 0.17, 5.0), one("fever111", "f1-0.10", 3.0, 0.34), low("f1-0.20", "woke1-0.38", 0.22, 2, 0.3), one("quilt111", "woke1-0.38", 1.5, 0.48), low("woke1-0.38", "c2-0.20", 0.30, 0, 0.3),
    one("step111", "feet4+0.02", 1.1, 0.42), one("hook111", "small1-0.72", 1.3, 0.46), one("little111", "small1+0.10", 2.0, 0.34),
    HOME("c2-0.28", "w2-0.10", 0.15, 7.0), tune("c2-0.28", "w2-0.10", 0.24, 5),
    HOME("w2-0.10", "got2-0.10", 0.17, 1.0), tune("w2-0.10", "did1-0.42", 0.24, 0, 0.08), one("around111", "turned2-0.30", 1.5, 0.52), one("so_did111", "did1-0.42", 1.5, 0.72),
    tune("got2-0.08", "rw2", 0.36, 9, 0.1), one("vhs_rewind", "rw2", 1.6, 0.5),
    HOME("rw2", "g1-0.10", 0.15, 7.0), tune("rw2+0.10", "g1-0.10", 0.20, 8, 0.2),
    # my present
    HOME("g1-0.10", "h1-0.14", 0.17, 3.0), tune("g1-0.10", "v2-0.24", 0.17, 0, 0.4), one("lean111", "story1-0.20", 1.2, 0.22), low("v2-0.24", "told1-1.14", 0.24, 0, 0.5), one("wool_coat", "course1+0.40", 0.9, 0.22),
    one("sit111", "sat2-0.10", 2.4, 0.56), tune("told1-1.14", "h1-0.14", 0.19, 2, 0.4),
    HOME("h1-0.14", "morning1-0.60", 0.15, 5.0), tune("h1-0.14", "morning1-0.60", 0.20, 0, 0.3), one("lean111", "tall2-0.15", 0.9, 0.28), one("watch111", "tall2+0.80", 1.5, 0.26), one("hm111", "tall2+1.95", 1.5, 0.40),
    ("dawn", "morning1-0.60", "h2-0.14", 0.30, dict(LOOP)), tune("morning1-0.60", "h2-0.14", 0.20, 6, 0.3),
    # and all the years
    HOME("h2-0.14", "0+126.10", 0.15, 1.0), one("years111", "h2-0.74", 1.3, 0.46), tune("h2-0.14", "three1-0.24", 0.21, 0, 0.3), SEW("h2+0.30", "bigger1-1.30", 0.26), one("years111", "bigger1-1.74", 1.3, 0.46), SEW("bigger1-0.60", "three1-0.30", 0.30),
    one("snip111", "three1-0.26", 0.8, 0.42), SEW("three1+0.40", "i1-0.14", 0.36), tune("three1-0.24", "i1-0.14", 0.21, 3, 0.4),
    low("i1-0.14", "i2-0.14", 0.24, 0, 0.5), one("years111", "i1-0.60", 1.0, 0.30), one("lean111", "best1-0.50", 1.4, 0.30), tune("i2-0.14", "this1-1.02", 0.19, 0, 0.3), one("lean111", "cant1+0.15", 1.4, 0.36),
    low("this1-1.02", "end", 0.26, 0, 0.05),
]
SOUND = dict(drone=[("0", 0.05), ("feet3-0.74", 0.09), ("e1-0.10", 0.05), ("woke1-0.38", 0.09), ("g1-0.10", 0.04), ("i1", 0.05)],
             booms=[("feet3-0.70", 0.24), ("another1-0.05", 0.22), ("feet4+0.02", 0.26), ("did1+0.05", 0.30)],
             heart=[("c1", "w1-0.10"), ("c2", "w2-0.10")], sting=[])
EP = dict(
    slug="atyourfeet", look="tweed", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=CHOICES,
    gap=0.55,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="If he stands at your head, you'll be fine. ... If he stands at your feet, he's brought your coat.", pre=0.30, post=0.50, marks={"head1": "head", "fine1": "fine", "feet1": "feet", "coat1": "coat"}),
        dict(id="b1", text="He's my godfather. He's a tailor. He's very tall, and he's never late. ... But he's missed every single one of my birthdays.", post=0.45,
             marks={"god1": "godfather", "tailor1": "tailor", "tall1": "tall", "late1": "late", "birth1": "birthdays"}),
        dict(id="b2", text="And nobody can see him but me.", post=0.50, marks={"see1": "see"}),
        dict(id="o1", text="When somebody's sick, he stands by the bed. At the head, and they get better. ... At the feet, and they put on the coat. And they go with him.", post=0.60,
             marks={"sick1": "sick", "better1": "better", "feet2": "feet", "puton1": "put", "go1": "go"}),
        dict(id="p1", text="Last winter, my piano teacher got sick. ... And he was at her feet.", post=0.45, marks={"piano1": "piano", "feet3": "feet"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="So I hid the coat. ... He wasn't even angry. He'd brought another one. ... It was my size.", pre=0.1, post=0.45, marks={"hid1": "hid", "angry1": "angry", "another1": "another", "size1": "size"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="So I turned the bed around. ... And now, he was at her head.", post=0.40, marks={"turned1": "turned", "around1": "around", "head2": "head"}),
        dict(id="e2", text="She sat up, and asked for soup.", post=0.50, marks={"sat1": "sat", "soup1": "soup"}),
        dict(id="e3", text="My godfather looked at me for a very long time. And then he said,", post=0.35, marks={"looked1": "looked", "said1": "said"}),
        dict(id="v1", voice="tail111", text="Once.", post=0.90, marks={"once1": "Once"}),
        dict(id="f1", gain=1.4, text="And then I got sick. ... And I woke up, and he was at my feet. ... It was a very small coat.", post=0.50, marks={"got2x": "got", "woke1": "woke", "feet4": "feet", "small1": "small"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="So I turned around. ... And so did he.", pre=0.1, post=0.55, marks={"turned2": "turned", "did1": "did"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="g1", text="So I said, you owe me nine birthday presents. ... I only want one. Could you wait, until I finish my story?", post=0.45,
             marks={"owe1": "owe", "nine1": "nine", "one1": "one", "wait1": "wait", "story1": "story"}),
        dict(id="v2", voice="tail111", text="Of course.", post=0.45, marks={"course1": "course"}),
        dict(id="g2", text="And he sat down. ... I don't think anybody had ever told him one before.", post=0.55, marks={"sat2": "sat", "told1": "told"}),
        dict(id="h1", text="So I told him about my godfather. He's a tailor. He's very tall, and he's never late. ... And by the morning, I felt fine. But I wasn't finished.", post=0.45,
             marks={"told2": "told", "tall2": "tall", "morning1": "morning", "fine2": "fine", "finished1": "finished"}),
        dict(id="h2", text="I'm still not finished. He's had to make the coat bigger. ... Three times.", post=0.55, marks={"still1": "still", "bigger1": "bigger", "three1": "Three"}),
        dict(id="i1", voice="old111", text="I was nine, back then. ... I'm ninety-three.", post=0.55, marks={"nine2": "nine", "ninety1": "ninety-three"}),
        dict(id="i2", voice="old111", text="He says it's the best story he's ever heard. And he can't wait to find out how it ends. ... It ends like this.", post=0.10,
             marks={"best1": "best", "cant1": "can't", "ends1": "ends", "this1": "this"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

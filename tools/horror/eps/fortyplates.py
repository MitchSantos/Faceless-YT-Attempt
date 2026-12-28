"""Nightmare Minutes EP100, told: the hill lends everything to everybody, as long as you give back exactly what you borrowed. We gave back thirty-nine plates and one of ours. No gore, nobody is hurt.
Rule for the pictures: blue, the thin cobalt line on white, belongs to the hill. Nothing of ours is blue."""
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


SHOTS = (("0", "thirty1-0.30", "hook"), ("thirty1-0.30", "b1-0.25", "reveal"), ("b1-0.25", "knock1-0.40", "up"), ("knock1-0.40", "sayneed-0.25", "knock"), ("sayneed-0.25", "bring1-0.30", "say"), ("bring1-0.30", "b2-0.20", "valley"),
         ("b2-0.20", "washed1-0.25", "morning"), ("washed1-0.25", "b3-0.20", "washed"), ("b3-0.20", "exactly1-0.45", "rule"), ("exactly1-0.45", "c1-0.25", "exact"), ("c1-0.25", "midnight-0.25", "wedding"), ("midnight-0.25", "c2-0.25", "count"),
         ("c2-0.25", "tell1-0.35", "drop"), ("tell1-0.35", "ours1-0.65", "tell"), ("ours1-0.65", "d1-0.25", "pile"), ("d1-0.25", "three1-0.45", "sunday"), ("three1-0.45", "k1-0.35", "three"), ("k1-0.35", "d2-0.20", "slot"),
         ("d2-0.20", "d3-0.20", "chair"), ("d3-0.20", "wednesday-0.25", "tue"), ("wednesday-0.25", "thursday-0.25", "wed"), ("thursday-0.25", "d4-0.25", "thu"), ("d4-0.25", "k2-0.35", "fri"), ("k2-0.35", "k3-0.40", "boy"),
         ("k3-0.40", "cake1+0.80", "cake"), ("cake1+0.80", "e1-0.15", "led"), ("e1-0.15", "counted2-0.75", "back"), ("counted2-0.75", "toes-0.55", "ten"), ("toes-0.55", "washed3-0.30", "toes"), ("washed3-0.30", "e2-0.20", "clean"),
         ("e2-0.20", "cake2-0.95", "stairs"), ("cake2-0.95", "touched-0.55", "nocake"), ("touched-0.55", "f1-0.25", "spoon"), ("f1-0.25", "gave-0.70", "one"), ("gave-0.70", "f2-0.25", "theirs"), ("f2-0.25", "g1-0.20", "glue"),
         ("g1-0.20", "knocked2-0.25", "climb"), ("knocked2-0.25", "told-0.40", "knock2"), ("told-0.40", "end", "truth"))
HX, WX = 400.0, 800.0
H = lambda x, y, z: (HX + x, y, z)    # noqa: E731
P_ = lambda x, y, z: (WX + x, y, z)    # noqa: E731
HOOK = ((1.02, 0.34, 1.17), (-0.17, -0.86, 0.95), 25)
HOOK2 = ((0.95, 0.27, 1.18), (-0.17, -0.86, 0.97), 27)
WEEK = (H(0.30, 4.55, 1.42), H(0.30, 1.20, 0.86), 25)
WEEK2 = (H(0.34, 4.45, 1.42), H(0.32, 1.20, 0.86), 25.5)


def shot(T, t):
    for a, b, w in SHOTS:
        if t < T(b) - 1e-6:
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T(SHOTS[-1][1])


def _camera():
    from dstage import Clock
    T = Clock(dict(slug="fortyplates"))
    A = dict(
        hook=[("0", *HOOK), ("1", *HOOK2)],
        reveal=[("0", (-1.45, -2.35, 1.45), (1.35, 2.4, 0.98), 27), ("1", (-1.30, -2.10, 1.42), (1.45, 2.6, 1.00), 29)],
        up=[("0", (0.95, -8.6, 0.10), (-0.05, 0.0, 1.35), 25), ("1", (0.55, -5.2, 0.62), (0.0, 0.0, 1.20), 27)],
        knock=[("0", (-0.62, -0.86, 1.16), (0.06, -0.24, 0.98), 30), ("1", (-0.55, -0.80, 1.14), (0.06, -0.24, 0.98), 33)],
        say=[("0", (-1.35, -1.55, 1.08), (0.02, -0.52, 1.00), 31), ("1", (-1.20, -1.42, 1.08), (0.03, -0.50, 1.02), 35)],
        valley=[("0", (2.6, 7.4, 6.6), (-0.6, -5.5, -1.2), 23), ("1", (2.9, 8.0, 7.2), (-0.8, -6.5, -1.4), 23)],
        morning=[("0", (-2.75, -2.55, 0.80), (-0.55, -0.35, 0.62), 27), ("1", (0.15, -3.75, 1.05), (0.85, -0.55, 0.60), 25)],
        washed=[("0", (-1.42, -1.55, 0.42), (-0.90, -0.62, 0.40), 34), ("1", (-1.36, -1.47, 0.42), (-0.90, -0.62, 0.40), 37)],
        rule=[("0", (-1.10, -2.95, 0.30), (0.20, -0.4, 1.16), 25), ("1", (-0.92, -2.55, 0.34), (0.20, -0.4, 1.14), 26)],
        exact=[("0", (-1.75, -2.10, 0.92), (-0.62, -0.72, 0.50), 28), ("1", (-1.60, -1.98, 0.86), (-0.62, -0.72, 0.46), 31)],
        wedding=[("0", P_(1.15, -4.55, 1.62), P_(-0.35, 1.6, 1.12), 25), ("1", P_(1.05, -3.75, 1.50), P_(-0.45, 2.2, 1.18), 28)],
        count=[("0", P_(1.10, -5.15, 1.42), P_(0.02, -3.35, 1.02), 30), ("1", P_(0.95, -4.95, 1.38), P_(0.02, -3.35, 1.04), 33)],
        drop=[("0", H(-0.25, 4.25, 1.02), H(0.95, 3.05, 0.60), 27), ("dropped+0.02", H(-0.25, 4.25, 0.95), H(0.95, 3.05, 0.50), 27), ("dropped+0.50", H(-0.10, 4.05, 0.62), H(0.95, 3.02, 0.10), 27), ("1", H(-0.05, 3.98, 0.60), H(0.95, 3.02, 0.09), 28)],
        tell=[("0", H(0.62, 4.60, 1.02), H(0.55, 2.0, 0.92), 28), ("1", H(0.62, 4.45, 1.00), H(0.55, 2.0, 0.90), 31)],
        pile=[("0", P_(0.62, -3.98, 1.02), P_(0.02, -3.20, 0.93), 36), ("1", P_(0.56, -3.90, 1.00), P_(0.02, -3.20, 0.92), 40)],
        sunday=[("0", H(1.45, 0.45, 1.20), H(-0.02, 1.95, 0.92), 30), ("1", H(1.35, 0.55, 1.18), H(-0.02, 1.95, 0.94), 33)],
        three=[("0", H(-0.15, 2.95, 1.20), H(0.62, 0.0, 1.08), 26), ("1", H(0.20, 1.95, 1.10), H(0.62, 0.0, 1.02), 28)],
        slot=[("0", H(0.80, 0.86, 0.96), H(0.62, 0.0, 0.992), 33), ("1", H(0.72, 0.64, 0.95), H(0.62, 0.0, 0.990), 37)],
        chair=[("0", H(2.75, -2.75, 1.10), H(0.72, -0.45, 0.80), 27), ("1", H(2.35, -2.40, 0.98), H(0.72, -0.48, 0.70), 30)],
        tue=[("0", *WEEK), ("1", *WEEK2)], wed=[("0", *WEEK), ("1", *WEEK2)], thu=[("0", *WEEK), ("1", *WEEK2)],
        fri=[("0", H(-0.25, 4.45, 1.70), H(0.52, 0.6, 0.45), 23), ("1", H(-0.15, 4.20, 1.62), H(0.56, 0.6, 0.42), 23.5)],
        boy=[("0", H(0.85, -0.35, 0.95), H(0.05, 2.35, 0.86), 27), ("1", H(0.78, -0.05, 0.95), H(0.05, 2.35, 0.86), 29)],
        cake=[("0", H(0.62, 1.02, 0.96), H(0.26, 2.06, 0.93), 36), ("1", H(0.58, 1.12, 0.96), H(0.26, 2.06, 0.94), 40)],
        led=[("0", H(0.10, 2.75, 1.05), H(0.66, -1.2, 0.78), 25), ("1", H(0.20, 2.45, 1.05), H(0.68, -1.6, 0.76), 26)],
        back=[("0", H(0.02, 2.95, 1.02), H(0.62, 0.0, 0.72), 27), ("1", H(0.18, 2.35, 0.95), H(0.62, 0.0, 0.70), 29)],
        ten=[("0", H(1.62, 2.15, 1.18), H(0.60, 1.25, 0.86), 31), ("fingers-0.35", H(1.45, 2.05, 1.12), H(0.60, 1.25, 0.84), 34), ("1", H(1.16, 1.88, 1.02), H(0.62, 1.32, 0.76), 40)],
        toes=[("0", H(0.86, 1.62, 0.42), H(0.62, 0.86, 0.05), 38), ("1", H(0.80, 1.55, 0.36), H(0.62, 0.88, 0.04), 42)],
        clean=[("0", H(0.80, 1.86, 0.98), H(0.62, 1.02, 0.90), 42), ("1", H(0.76, 1.76, 0.96), H(0.62, 1.02, 0.905), 47)],
        stairs=[("0", H(0.35, 0.55, 1.35), H(-1.95, 2.05, 1.12), 27), ("1", H(0.25, 0.55, 1.20), H(-1.95, 1.90, 1.00), 28)],
        nocake=[("0", H(-0.35, 3.75, 1.18), H(0.18, 1.95, 0.88), 32), ("1", H(-0.28, 3.60, 1.14), H(0.18, 1.95, 0.88), 34)],
        spoon=[("0", H(0.95, 2.72, 1.02), H(0.34, 1.92, 0.93), 37), ("1", H(0.88, 2.62, 1.00), H(0.33, 1.92, 0.94), 41)],
        one=[("0", (1.05, -2.35, 0.62), (0.0, -0.70, 0.20), 33), ("1", (0.80, -1.92, 0.48), (0.02, -0.72, 0.19), 38)],
        theirs=[("0", H(0.10, 4.35, 1.10), H(0.10, 0.9, 0.98), 25), ("1", H(0.10, 3.75, 1.05), H(0.10, 0.9, 0.96), 27)],
        glue=[("0", H(0.62, 3.62, 1.52), H(0.05, 2.18, 0.84), 28), ("1", H(0.50, 3.50, 1.46), H(0.05, 2.18, 0.86), 30)],
        climb=[("0", (3.1, -8.6, 0.10), (0.0, -2.6, 0.55), 25), ("1", (2.9, -8.2, 0.30), (0.0, -1.9, 0.80), 25)],
        knock2=[("0", (-0.62, -0.86, 1.16), (0.06, -0.24, 0.98), 30), ("1", (-0.55, -0.80, 1.14), (0.06, -0.24, 0.98), 33)],
        truth=[("0", (1.12, 0.44, 1.15), (-0.17, -0.86, 0.93), 24), ("0.9", *HOOK), ("1", *HOOK)],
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
    import numpy as np
    import dresser as M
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
    st.make = dict(hill=lambda: M.Hill(m), house=lambda: M.House(m), feast=lambda: M.Feast(m), me=lambda: M.me_(m), finn=lambda: M.finn_(m), chi=lambda: M.chinaboy(m), mom=lambda: M.mom_(m), pair=lambda: M.couple_(m), party=lambda: M.Party(m),
                   plates=lambda: M.Plates(m), pcs=lambda: M.Pieces(m), ours=lambda: M.Ours(m), slice=lambda: M.Slice(m), they=lambda: M.They(m), lent=lambda: M.Lent(m), spoon=lambda: M.spoon(m), drops=lambda: M.Drops(m),
                   arm=lambda: M.sleeve(m, "dr_arm", 1), arl=lambda: M.sleeve(m, "dr_arl", -1), glint=lambda: M.SA.Glint(m))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.slotl = M.BZ.lamp("dr_slotl", "POINT", (0.10, 0.35, 1.0), 0.0, 0.05)
    for q in (*st.area, st.slotl):
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.0))
    st.says = {k: BI.words("fortyplates", (k,)) for k in ("a1", "k1", "k2", "k3", "g1")}
    q = np.random.default_rng(100)
    st.rng = q.random((200, 6))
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


WARM, PALE, COLD = (1.0, 0.72, 0.42), (1.0, 0.90, 0.78), (0.62, 0.76, 1.0)


def animate(st, f):
    import gloam as GM
    import bpy
    import birch as BI
    import numpy as np
    import dresser as M
    from mathutils import Matrix, Vector as V3
    PI, S, C = math.pi, math.sin, math.cos
    tr, rot = Matrix.Translation, Matrix.Rotation
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = V3(f["cam"].translation)
    sc, m, B = st.sc, st.m, M.B

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            calm()
        return st.got[k]
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    gone = lambda p: p.pose(M.FAR, dict(lids=1, smile=0, jaw=0, gaze=(0, 0)))    # noqa: E731

    def noarm(q):
        q.place()
        q.h.set((0.35, 0.40, 0.46, 0.52), 0.25)
    away = dict(hill=lambda q: None, house=lambda q: None, feast=lambda q: None, me=lambda q: q.hide(), finn=lambda q: q.hide(), chi=lambda q: q.hide(), mom=gone, pair=lambda q: [gone(p) for p in q], party=lambda q: q.set(), plates=lambda q: q.set(),
                pcs=lambda q: q.hide(), ours=lambda q: q.set(), slice=lambda q: q.set(), they=lambda q: q.set(), lent=lambda q: q.set(), spoon=lambda q: setattr(q, "matrix_world", M.FAR), drops=lambda q: q.set(), arm=noarm, arl=noarm, glint=lambda q: q.set())
    where = "hill" if w in ("hook", "reveal", "up", "knock", "say", "valley", "morning", "washed", "rule", "exact", "one", "climb", "knock2", "truth") else "feast" if w in ("wedding", "count", "pile") else "house"
    hill, hs, fe = need("hill"), need("house"), need("feast")
    for k, q in st.got.items():
        away[k](q)
    for q in (*st.area, st.slotl):
        q.data.energy = 0.0
    m["_slot"].default_value = 0.0
    hill.set(where == "hill")
    fe.set(where == "feast")
    if where != "house":
        hs.set(False)
    blink = lambda s=0.0, per=3.3: max(0.0, 1 - abs(((t + s) % per) - 1.6) / 0.085)    # noqa: E731
    lips = lambda k: BI.talk(st.says[k], t)    # noqa: E731
    h_ = lambda x, y, z: V3((HX + x, y, z))    # noqa: E731
    g_ = lambda x, y, z: V3((WX + x, y, z))    # noqa: E731

    # ---- the light
    def light(top, low, mist, sun, col, d, amb, x, ang=0.03):
        st.sky(low, top, 1.0)
        if getattr(st, "mst", None) != (mist, len(BI.AIR)):
            BI.mist(mist)                                       # a hundred materials: only when the colour changes
            st.mst = (mist, len(BI.AIR))
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = sun, col, ang
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, sc.view_settings.exposure = amb, x
    dusk = lambda x=0.45, amb=0.80: light((0.120, 0.112, 0.190), (0.62, 0.36, 0.20), (0.20, 0.15, 0.16), 1.9, (1.0, 0.62, 0.36), (0.75, 0.42, -0.38), amb, x)    # noqa: E731
    dawn = lambda x=0.32, amb=0.85: light((0.22, 0.36, 0.56), (0.90, 0.66, 0.46), (0.55, 0.50, 0.46), 2.8, (1.0, 0.80, 0.56), (-0.80, 0.35, -0.36), amb, x)    # noqa: E731
    night = lambda x=0.35, amb=0.55: light((0.014, 0.022, 0.055), (0.060, 0.075, 0.150), (0.035, 0.045, 0.085), 0.55, (0.55, 0.68, 1.0), (0.45, 0.30, -0.65), amb, x)    # noqa: E731

    def room(kind="day", x=0.38, **kw):
        """The house: day, eve or night."""
        if kind == "day":
            light((0.22, 0.36, 0.56), (0.90, 0.72, 0.52), (0.50, 0.48, 0.46), 2.6, (1.0, 0.84, 0.62), (0.10, 0.80, -0.50), 0.55, x)
        elif kind == "eve":
            light((0.050, 0.085, 0.190), (0.66, 0.34, 0.17), (0.20, 0.15, 0.16), 3.2, (1.0, 0.58, 0.30), (-0.16, 0.95, -0.22), 0.34, x, 0.012)
        else:
            light((0.014, 0.022, 0.055), (0.060, 0.080, 0.160), (0.035, 0.045, 0.085), 0.4, (0.55, 0.68, 1.0), (0.30, 0.80, -0.50), 0.30, x)
        hs.set(True, **kw)

    # ---- people
    def hand(Mk, p, F_, n):
        R = Mk.to_3x3().normalized()
        return B.grip(Mk @ V3(p), (R @ V3(F_)).normalized(), (R @ V3(n)).normalized())

    def kid(p, x, y, a, z=0.0, hands=None, signs=("rest", "rest"), lean=0.0, sit=False, knee=False, **kw):
        off = p.off if sit else -0.248 * p.k if knee else 0.0
        Mk = tr((x, y, z + off)) @ rot(a, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)
        for h, q in zip(p.g.hands, signs):
            h.sign(q)
        H_ = tuple(None if q is None else q if isinstance(q, Matrix) else hand(Mk, *q) for q in (hands or (None, None)))
        fc = dict(lids=1 - blink(0.4 + 1.1 * (p.k < 0.7)), smile=0.15, jaw=0.0, gaze=(0, 0))
        fc.update(kw.pop("face", {}))
        (p.sit if sit else p.kneel if knee else p.stand)(x, y, a, z=z, hands=H_, face=fc, lean=lean, **kw)
        if sit:                                                 # feet that do not reach the floor
            for i, lg in enumerate(p.g.legs):
                lg.location.z += z / p.k
        return Mk

    def walk(x, y, a, s, v=1.0, z=None):
        """Bob of a small walker."""
        return dict(step=s)
    me = lambda *a, **kw: (need("me"), kid(need("me"), *a, **kw))    # noqa: E731
    finn = lambda *a, **kw: (need("finn"), kid(need("finn"), *a, **kw))    # noqa: E731

    def chi(x, y, a, z=0.0, hands=None, signs=("open", "open"), face=None, **kw):
        """What they gave us: it hardly moves, and it never blinks."""
        fc = dict(lids=1.0, smile=0.42, jaw=0.0, gaze=(0, 0))
        fc.update(face or {})
        p = need("chi")
        return p, kid(p, x, y, a, z, hands, signs, face=fc, **kw)

    def crumbs(on):
        q = need("finn").crumbs
        if q[0].hide_render == on:
            M.show(q, on)

    def mom(x, y, a, face=None, hands=(None, None), curls=((0.25, 0.28, 0.33, 0.40), 0.25), **kw):
        p = need("mom")
        Mk = tr((x, y, 0)) @ rot(a, 4, "Z")
        fc = dict(lids=1 - blink(2.1), smile=0.2, jaw=0.0, gaze=(0, 0))
        fc.update(face or {})
        for h in p.g.hands:
            h.set(*curls)
        p.pose(Mk, fc, hands=tuple(None if q is None else hand(Mk, *q) for q in hands), **kw)
        return p, Mk

    def upright(Mk, c, k, tip=0.36, turn=0.0):
        """A plate held up in front of somebody, its face away from them: world matrix."""
        X = Mk @ V3(c)
        R = Mk.to_3x3().normalized().to_4x4()
        return tr(X) @ R @ rot(PI / 2 - tip, 4, "X") @ rot(turn, 4, "Z")

    def both(c, k, r=M.RP, dz=-0.02):
        """Two hands at the edges of a plate held upright at c (own frame)."""
        return [((c[0] + s * (r / k + 0.036), c[1] + 0.030, c[2] - 0.075), (-s * 0.62, -0.22, 0.75), (-s * 0.40, -0.90, -0.15)) for s in (-1, 1)]

    def knuckles(a, n=3, gap=0.42):
        """How far the fist is from the stone: 0 touches."""
        d = 1.0
        for i in range(n):
            q = t - (a + gap * i)
            if -0.21 <= q <= 0.21:
                d = min(d, (abs(q) / 0.21) ** 1.6)
        return d

    def fist(Mk, d, k):
        """My right hand at the hollow of the stone."""
        at = V3((M.KNOCK.x, M.KNOCK.y - 0.052 - 0.085 * d, M.KNOCK.z - 0.030 + 0.018 * d))
        return B.grip(at, V3((0.02, 0.42 - 0.22 * d, 0.91)).normalized(), V3((0.05, -0.91, 0.42)).normalized())
    hero, wide = (0.0, 0.0, 1.0), 1.0
    crumbs(False)

    # ================================================================ on the hill, at the end
    if w in ("hook", "truth"):
        dusk(0.48, 0.85)
        tt = t if w == "hook" else t - T("end")                 # the last picture is the first one
        op = ease(t, T("brought") - 0.10, T("thirty1") - 0.35) if w == "hook" else 0.0
        hill.set(True, op if op > 0 else None)
        c = (0.0, -0.335, 1.035 - 0.05 * (1 - ease(tt, -1.6, -0.5)))
        up = 0.15 * op
        p, Mk = me(-0.06, -0.90, PI - 0.10, hands=both(c, 0.86), signs=("open", "open"), nod=0.02 - up, head=-0.25 * op, face=dict(jaw=lips("a1") if w == "hook" else 0.0, smile=-0.12 + 0.30 * op, gaze=(0.0, 0.05), lids=1 - blink(1.0)))
        need("pcs").set(upright(Mk, c, 0.86, 0.30, 0.06))
        chi(-0.50, -0.95, PI - 0.18, hands=(None, None), head=0.10 + 0.0 * op, face=dict(gaze=(0.10, 0.0)))
        F(0, (1.6, 0.6, 2.2), (-0.1, -0.9, 0.9), 1.0, 24, (1.0, 0.86, 0.72))
        F(1, (2.05, 2.8, 1.2), (-0.1, -0.9, 0.95), 0.9, 62 * op, WARM)
        F(2, (-2.4, -2.2, 1.6), (-0.2, -0.9, 0.9), 1.0, 26, (0.55, 0.70, 1.0))
        hero, wide = (-0.08, -0.72, 0.98), 0.8
    elif w == "reveal":
        dusk(0.48, 0.80)
        hill.set(True, 1.0)
        p, Mk = me(-0.06, -0.90, PI - 0.55, hands=both((0.0, -0.335, 1.035), 0.86), signs=("open", "open"), nod=-0.05, head=-0.25)
        need("pcs").set(upright(Mk, (0.0, -0.335, 1.035), 0.86, 0.30, 0.06))
        chi(-0.50, -0.95, PI - 0.40)
        s = ease(t, t0 - 0.2, t0 + 0.9)
        x, y = 2.02 - 0.12 * s, 3.42 - 0.85 * s
        crumbs(True)
        finn(x, y, -0.32, M.gz1(x, y) if y < 3.3 else 0.02, signs=("open", "open"), hands=(((-0.30, -0.16, 1.34 + 0.06 * S(9 * u)), (-0.35, -0.15, 0.92), (0.1, -0.98, 0.0)), None), hint=(0.70, 0.25, -0.70), step=0.62 * s, face=dict(smile=0.9, jaw=0.35), head=-0.15)
        F(0, (0.7, 0.9, 1.9), (2.0, 2.9, 0.8), 0.9, 22, PALE)
        F(1, (-2.6, -1.8, 2.0), (-0.3, -0.9, 0.9), 0.9, 20, (0.60, 0.74, 1.0))
        hero, wide = (1.95, 2.9, 0.9), 0.6

    # ================================================================ how it works
    elif w == "up":
        dusk(0.46, 0.85)
        F(0, (-3.0, -3.6, 3.2), (0, -0.1, 1.0), 1.6, 70, (0.70, 0.80, 1.0))
        hero, wide = (0, -0.2, 1.1), 0.5
    elif w in ("knock", "knock2"):
        dusk(0.48, 0.85)
        a = T("knock1") + 0.35 if w == "knock" else T("knocked2") + 0.12
        d = knuckles(a, 3, 0.44 if w == "knock" else 0.36)
        p, Mk = me(0.12, -0.66, PI, signs=("fist", "open"), hands=None, nod=0.02, head=0.10, lean=0.10)     # near enough for the arm to reach the hollow
        p, Mk = me(0.12, -0.66, PI, signs=("fist", "open"), hands=(fist(Mk, d, 0.86), None), nod=0.04, head=0.10, lean=0.10, hint=(0.60, 0.20, -0.75), face=dict(smile=0.05 if w == "knock" else -0.15, gaze=(0.15, -0.05)))
        if w == "knock2":
            need("pcs").set(tr((-0.02, -0.72, 0.80)) @ rot(-0.3, 4, "Z") @ rot(1.35, 4, "X") @ rot(0.4, 4, "Z"))
        F(0, (-1.7, -1.5, 1.9), (0.05, -0.4, 1.0), 0.8, 24, PALE)
        F(1, (1.9, -1.9, 1.4), (0.1, -0.6, 1.0), 0.8, 16, (0.55, 0.70, 1.0))
        hero, wide = (0.04, -0.30, 0.98), 0.9
    elif w == "say":
        dusk(0.46, 0.85)
        q = 0.5 + 0.5 * S(2 * PI * 2.6 * u) * S(2 * PI * 0.9 * u + 0.4)
        p, Mk = me(0.10, -0.68, PI - 0.05, signs=("open", "open"), hands=(((-0.105, -0.205, 1.360), (0.10, -0.35, 0.92), (0.85, -0.10, 0.10)), ((0.105, -0.205, 1.360), (-0.10, -0.35, 0.92), (-0.85, -0.10, 0.10))), hint=(0.62, 0.25, -0.72), lean=0.10, nod=0.10,
                   face=dict(jaw=0.10 + 0.40 * q, smile=0.1, lids=0.85 - 0.85 * blink(0.7)))
        F(0, (-2.2, -1.8, 1.9), (0.05, -0.5, 1.0), 0.8, 26, PALE)
        F(1, (1.6, -2.2, 1.4), (0.1, -0.6, 1.0), 0.8, 16, (0.55, 0.70, 1.0))
        hero, wide = (0.05, -0.62, 1.12), 0.8
    elif w == "valley":
        dusk(0.80, 1.15)
        me(0.05, -0.85, PI, nod=-0.05)
        hero, wide = (0.0, -0.8, 1.0), 0.4
    elif w in ("morning", "washed"):
        dawn()
        hill.set(True, None, 1.0)
        le = need("lent")
        for k, X in (("ladder", tr((0.62, -0.46, -0.03)) @ rot(-0.150, 4, "X") @ rot(0.06, 4, "Z")), ("kettle", tr((-0.90, -0.72, M.gz1(-0.90, -0.72) - 0.01)) @ rot(0.4, 4, "Z")), ("boat", tr((2.05, -1.05, M.gz1(2.05, -1.05) - 0.02)) @ rot(0.75, 4, "Z") @ rot(-0.10, 4, "Y"))):
            M.show(le.p[k], True)
            le.e[k].matrix_world = X
        z = M.gz1(-0.90, -0.72)
        L = [(-0.90 + 0.302 * C(a), -0.72 + 0.302 * S(a), z + 0.29, z + 0.02) for a in np.linspace(3.3, 5.9, 9)]
        L += [(0.62 + s * 0.21, -0.36 - 0.0 * i, 0.33 + 0.30 * i, 0.02) for s in (-1, 1) for i in range(2)]
        need("drops").set(L, t)
        F(0, (-2.8, -3.0, 2.6), (0, -0.6, 0.6), 1.6, 40 if w == "morning" else 26, PALE)
        if w == "washed":
            q = 1 - abs(t - T("washed1") - 0.16) / 0.30
            if q > 0:
                need("glint").set(V3((-1.045, -0.985, z + 0.548)), cam, 0.125 * q, 0.8 * u)
        hero, wide = ((0.0, -0.5, 0.6), 0.5) if w == "morning" else ((-0.95, -0.95, z + 0.40), 0.8)
    elif w == "rule":
        night(0.62, 0.95)
        me(0.32, -1.25, PI + 0.10, nod=-0.30, head=0.10)
        F(0, (-2.6, -2.8, 3.0), (0.1, -0.5, 1.0), 1.0, 62, (0.60, 0.74, 1.0))
        F(1, (2.6, -2.4, 0.8), (0.2, -0.9, 0.9), 0.8, 16, WARM)
        hero, wide = (0.05, -0.3, 1.0), 0.6
    elif w == "exact":
        dusk(0.46, 0.90)
        le = need("lent")
        d = ease(t, t0 + 0.05, T("exactly1") + 0.10)
        r = 0.55 * (1 - ease(t, T("exactly1") + 0.25, T("exactly1") + 1.20)) - 0.05 * S(PI * ease(t, T("exactly1") + 1.2, T("exactly1") + 1.7))
        c = V3((-0.72, -0.62, M.gz1(-0.72, -0.62) + 0.20 * (1 - d)))
        K_ = tr(c) @ rot(r, 4, "Z") @ Matrix.Scale(0.62, 4)
        le.set("kettle", K_)
        ln = 0.05 + 0.13 * d
        zk = M.gz1(-0.72, -1.13) - 0.01
        Mk = tr((-0.72, -1.13, zk - 0.248 * 0.86)) @ rot(PI, 4, "Z") @ rot(ln, 4, "X") @ Matrix.Scale(0.86, 4)
        hs_ = []
        for s in (-1, 1):                                       # both hands at the handle
            a = PI / 2 + s * 0.52
            q = K_ @ V3((0.29 * C(a), 0.0, 0.52 + 0.33 * S(a)))
            hs_.append(B.grip(q + V3((0.0, -0.062, 0.050)), V3((0.0, 0.60, -0.80)), V3((0.0, 0.80, 0.60))))
        hs_ = hs_[::1]
        me(-0.72, -1.13, PI, zk, knee=True, signs=("fist", "fist"), hands=tuple(hs_), lean=ln, nod=0.20, hint=(0.75, 0.10, -0.60), face=dict(gaze=(0, -0.2), smile=0.1))
        F(0, (-2.6, -2.4, 2.4), (-0.7, -0.8, 0.6), 0.9, 34, PALE)
        F(1, (1.2, -2.6, 1.4), (-0.7, -0.9, 0.6), 0.8, 16, (0.55, 0.70, 1.0))
        hero, wide = (-0.75, -0.85, 0.55), 0.8

    # ================================================================ the wedding
    elif w in ("wedding", "count", "pile"):
        night(0.42, 0.75)
        fe.set(True, 1.5)
        if w == "wedding":
            need("plates").set(fe.spots[:40])
            a = 0.85 * (t - T("married")) + 0.5                  # they turn, slowly
            c = V3((WX - 1.25, 3.2, 0.0))
            gr, br = need("pair")
            Xg, Xb = tr(c + V3((0.23 * S(a), -0.23 * C(a), 0))) @ rot(a + PI, 4, "Z"), tr(c - V3((0.21 * S(a), -0.21 * C(a), 0))) @ rot(a, 4, "Z")
            hold = c + V3((0.50 * C(a), 0.50 * S(a), 1.34))      # the hands held out to the side
            R = Matrix(((C(a), -S(a), 0), (S(a), C(a), 0), (0, 0, 1)))
            gr.pose(Xg, dict(lids=0.9 - 0.9 * blink(0.8), smile=0.7), None, hands=(hand(Xg, (0.02, -0.40, 1.06), (0.65, -0.70, 0.20), (0.70, 0.65, 0.0)), B.grip(hold + R @ V3((-0.02, -0.035, -0.01)), R @ V3((0.62, 0.10, 0.75)), R @ V3((0.1, 0.99, 0.0)))), nod=0.12)
            br.pose(Xb, dict(lids=0.9 - 0.9 * blink(1.9), smile=0.75), hands=(B.grip(hold + R @ V3((-0.02, 0.035, 0.0)), R @ V3((0.55, -0.10, 0.82)), R @ V3((0.1, -0.99, 0.0))), hand(Xb, (0.10, -0.30, 1.38), (-0.45, -0.85, 0.25), (0.0, -0.25, -0.95))), nod=-0.10)
            L = []
            for i, (x, y, k, a_) in enumerate(((-2.35, 4.6, 0, 0.55), (-1.55, 5.2, 3, 0.15), (-0.65, 5.0, 4, -0.35), (0.10, 4.35, 6, -0.75), (-2.55, 3.5, 2, 1.05), (1.35, 0.2, 1, 1.75), (1.38, 1.3, 3, 1.70), (-1.42, -1.0, 7, -1.65), (-1.40, 0.3, 5, -1.7))):
                b = abs(S(2 * PI * (0.9 * t + 0.21 * i)))
                L.append((k, tr((WX + x, y, 0.012 * b)) @ rot(a_ + 0.05 * S(2.1 * t + i), 4, "Z") @ rot(0.03 * S(2.6 * t + 1.7 * i), 4, "Y")))
            need("party").set(L)
            F(0, g_(2.2, 0.2, 3.0), g_(-1.2, 3.4, 1.1), 1.6, 70, WARM)
            F(1, g_(2.4, -4.4, 2.8), g_(0.2, -1.6, 0.8), 1.2, 34, PALE)
            hero, wide = g_(-0.9, 2.2, 1.1), 0.45
        else:                                                   # two piles at the end of the table
            z = fe.h + 0.004
            if w == "count":
                n = min(19, 14 + int(max(0.0, t - T("midnight")) / 0.30))
                pl = need("plates")
                pl.set(pl.pile(tr(g_(-0.17, -3.22, z)), 20) + pl.pile(tr(g_(0.17, -3.22, z)), n, 20))
                q = (t - T("midnight")) / 0.30 % 1.0
                tap = 0.018 * abs(S(PI * q)) if n < 19 else 0.10
                lk = ease(t, T("counted1") + 0.55, T("counted1") + 0.95)
                p, Mk = me(WX + 0.40, -2.52, 0.10, z=0.0, hands=(None, None))
                tip = g_(0.17, -3.165, z + pl.STEP * n + 0.030 + tap)
                me(WX + 0.36, -2.60, 0.18, signs=("point", "open"), hands=(B.grip(tip + V3((-0.02, 0.150, 0.075)), V3((0.05, -0.90, -0.42)), V3((0.05, 0.42, -0.90))), None), nod=0.28 - 0.20 * lk, head=0.50 * lk, face=dict(gaze=(0.35 * lk, -0.1), lids=1 - blink(0.2), smile=0.1 - 0.35 * lk, jaw=0.12 * abs(S(9 * t)) * (1 - lk)))
                mom(WX - 0.42, -2.50, -0.10, dict(yaw=0.30, nod=0.26, smile=0.15), hands=((((-0.115, -0.265, 1.105), (0.90, -0.20, 0.10), (0.10, 0.98, -0.1))), ((0.115, -0.265, 1.120), (-0.90, -0.20, 0.10), (-0.10, 0.98, -0.1))))
                F(0, g_(1.6, -5.0, 2.6), g_(0, -2.9, 1.1), 1.0, 34, PALE)
                hero, wide = g_(0.10, -2.95, 1.12), 0.7
            else:
                k = ease(t, T("ours1") + 0.05, T("pile") + 0.10)
                pl = need("plates")
                j = 9                                           # it goes in under the ten on top
                up = 0.030 * ease(t, T("ours1") - 0.35, T("ours1") + 0.10) * (1 - ease(t, T("pile") + 0.15, T("pile") + 0.45))
                A_ = pl.pile(tr(g_(0.02, -3.20, z)), j)
                X = pl.pile(tr(g_(0.02, -3.20, z + pl.STEP * (j + 1) + up)), 10, j)
                tip = tr(g_(0.02, -3.20, z + pl.STEP * (j + 1))) @ rot(-up * 3.0, 4, "Y") @ tr(-g_(0.02, -3.20, z + pl.STEP * (j + 1)))
                pl.set(A_ + [tip @ q for q in X])
                sl = 0.34 * (1 - k)
                need("ours").set([tr(g_(0.02 + sl, -3.20 + 0.10 * (1 - k), z + pl.STEP * j + 0.006 * (1 - k) + 0.3 * up * (k > 0.02) * (1 - k))) @ rot(0.75, 4, "Z")])
                a = need("arm")                                 # my hand, that pushes it in
                a.h.set((0.10, 0.12, 0.16, 0.22), 0.55)
                bk = 0.16 * ease(t, T("pile") + 0.25, T("pile") + 0.75)
                e = g_(0.02 + sl + 0.150 + bk, -3.205 + 0.10 * (1 - k), z + pl.STEP * j + 0.004)
                a.place(B.grip(e + V3((0.088, 0.02, 0.012)), V3((-0.97, -0.10, -0.05)), V3((0.0, 0.10, -0.99))), g_(0.62, -2.72, 1.12), V3((0.35, 0.5, -0.75)), 0.27)
                F(0, g_(1.2, -4.9, 2.2), g_(0, -3.2, 0.9), 0.7, 20, PALE)
                F(1, g_(-1.6, -4.2, 1.8), g_(0, -3.2, 0.9), 0.7, 14, COLD)
                hero, wide = g_(0.05, -3.28, 0.92), 0.7

    # ================================================================ what I did
    elif w == "drop":
        room("night", 0.42, gone=("chair0", "chair1"))   # they would stand in the way
        a = T("dropped") + 0.02
        z0, hit = 0.92, a + 0.40
        X = tr(h_(0.95, 3.02, 0.0))
        g = np.random.default_rng(17)
        rr = g.normal(size=(41, 4))
        q = need("pcs")
        if t < hit:
            k = max(0.0, (t - a) / 0.40)
            q.set(tr(h_(0.95, 3.02, z0 * (1 - k * k))) @ rot(0.9 * k + 0.35, 4, "Y") @ rot(1.1 * k, 4, "X"), glue=0.0)
        else:
            k = t - hit

            def fly(i):
                c = q.c[i]
                d = V3((c.x, c.y, 0))
                v = d.normalized() * (0.45 + 0.35 * abs(rr[i, 0])) + V3((0.10 * rr[i, 1], 0.10 * rr[i, 2], 0))
                s = 0.30 * (1 - math.exp(-k / 0.30))
                vz = 0.9 + 0.45 * abs(rr[i, 3])
                z = max(0.0, vz * k - 4.9 * k * k)
                spin = 1.0 if z > 0.004 else 0.0
                tm = 2 * vz / 9.8
                return q.loose(i, X.translation.x + c.x + v.x * s, X.translation.y + c.y + v.y * s, 0.0005 + z, rr[i, 1] * 2.2 * min(1.0, k / tm), 5.0 * rr[i, 2] * (min(k, tm) - tm) * spin)
            q.set(X, fly, 0.0)
        op = ease(t, a - 0.10, a + 0.05)
        ho = V3((HX + 0.95, 3.02, z0))
        up = 0.30 * ease(t, hit, hit + 0.25)
        cc = [B.grip(ho + V3((s * (0.166 + 0.05 * op), 0.045 - 0.04, -0.02 + up)), V3((-s * 0.75 * (1 - op) + s * 0.1 * op, 0.42, 0.45)).normalized(), V3((-s * 0.35, -0.70, 0.62)).normalized()) for s in (1, -1)]
        me(HX + 0.95, 2.66, PI, signs=("open", "open"), hands=tuple(cc), nod=0.30, face=dict(lids=1.15, jaw=0.75 * ease(t, a, a + 0.12), smile=-0.4 * ease(t, a, a + 0.12), gaze=(0, -0.3)))
        F(0, h_(-0.3, 4.4, 2.1), h_(0.95, 2.9, 0.5), 0.9, 24, PALE)
        hero, wide = h_(0.95, 2.95, 0.55), 0.6
    elif w == "tell":
        room("night", 0.42, gone=("chair0", "chair1"))
        k = ease(t, T("tell1") + 0.30, T("tell1") + 0.80)
        mom(HX - 0.10, 1.20, PI - 0.55 + 0.45 * k, dict(yaw=0.30 - 0.20 * k, nod=0.10, smile=0.05), hands=(((-0.205, 0.02, 0.915), (0.55, -0.72, -0.25), (0.72, 0.60, -0.1)), ((0.205, 0.02, 0.915), (-0.55, -0.72, -0.25), (-0.72, 0.60, -0.1))), hint=(0.92, -0.30, -0.25))
        p, Mk = me(HX + 0.62, 2.95, 0.02, signs=("fist", "fist"), hands=(((-0.075, 0.205, 0.905), (0.45, 0.10, -0.88), (0.10, 0.99, 0.10)), ((0.075, 0.225, 0.880), (-0.45, 0.10, -0.88), (-0.10, 0.99, 0.10))), hint=(0.80, 0.75, -0.35), head=0.0, nod=-0.10)
        q = need("pcs")
        for i, o in enumerate(q.o):                             # four pieces behind my back, the rest is gone
            if i in (3, 7, 12, 20):
                j = (3, 7, 12, 20).index(i)
                o.hide_render = o.hide_viewport = False
                o.matrix_world = Mk @ tr((-0.080 + 0.052 * j, 0.262 + 0.008 * (j % 2), 0.835 + 0.030 * (j % 2))) @ rot(PI / 2 + 0.1 * j, 4, "X") @ rot(0.9 * j, 4, "Z") @ tr(-q.c[i])
        F(0, h_(0.0, 4.4, 2.1), h_(0.6, 2.9, 0.9), 0.9, 24, PALE)
        F(1, h_(1.6, 2.4, 2.1), h_(0.0, 1.2, 1.4), 0.8, 16, PALE)
        hero, wide = h_(0.62, 3.10, 0.80), 0.55

    # ================================================================ a knock on the door
    elif w in ("sunday", "three", "slot"):
        k3 = [T("knocked1") + 0.10 + 0.40 * i for i in range(3)] if w == "sunday" else [T("three1") + 0.22 + 0.42 * i for i in range(3)]
        hit = max([math.exp(-14 * (t - a)) * C(60 * (t - a)) for a in k3 if t >= a] or [0.0])
        room("eve", 0.52, open_=0.0, flap=0.0)
        if w == "sunday":
            q = ease(t, k3[0] + 0.02, k3[0] + 0.22)
            j = 0.012 * max(0.0, hit)
            a = 9.0 * t
            p, Mk = me(HX + 0.02, 1.72, 2.10 - 0.25 * q, hands=(((-0.09, -0.330, 1.050), (0.50, -0.80, 0.20), (0.40, 0.10, -0.90)), ((0.135, -0.285, 0.985), (-0.55, -0.75, 0.25), (0.15, -0.10, 0.98))), signs=("open", "open"), nod=0.22 * (1 - q), head=-0.75 * q, face=dict(lids=1 + 0.15 * q, gaze=(-0.3 * q, 0), smile=0.2 - 0.3 * q), z=j)
            need("ours").set([Mk @ tr((0.0, -0.355, 1.010)) @ rot(0.25, 4, "X") @ rot(0.5 * a * (1 - q), 4, "Z") @ Matrix.Scale(1 / 0.86, 4)])
            F(0, h_(1.7, 0.6, 2.2), h_(0, 1.8, 1.0), 0.8, 24, PALE)
            hero, wide = h_(0.05, 1.68, 1.10), 0.7
        else:
            j = 0.010 * hit if w == "three" else 0.0
            hs.leaf.rotation_euler = (0, 0, abs(j))
            fl = ease(t, T("k1") - 0.75, T("k1") - 0.45) * 0.55
            if w == "slot":
                fl = 0.55 + 0.45 * lips("k1") - 0.55 * ease(t, T("k1_e") + 0.35, T("k1_e") + 0.50)
            hs.flap.rotation_euler = (1.35 * min(1.0, fl), 0, 0)
            m["_slot"].default_value = 1.1 * min(1.0, 1.6 * fl)
            st.slotl.location = h_(0.62, 0.16, 0.95)
            st.slotl.data.energy = 0.9 * min(1.0, 1.4 * fl)
            F(0, h_(0.0, 3.6, 2.2), h_(0.6, 0.0, 1.0), 1.0, 26 if w == "three" else 12, PALE)
            hero, wide = h_(0.62, 0.05, 0.99), 0.6
    elif w == "chair":
        op = 0.95 * ease(t, t0 + 0.25, t0 + 1.0)
        light((0.22, 0.36, 0.56), (0.90, 0.72, 0.52), (0.50, 0.48, 0.46), 3.0, (1.0, 0.86, 0.66), (-0.62, 0.55, -0.55), 0.85, 0.22)
        hs.set(True, open_=op, gone=("chair3",))
        hs.ch[2].matrix_local = tr((0.88, -0.66, -0.004)) @ rot(2.45, 4, "Z")
        q = ease(t, t0 + 0.8, t0 + 1.4)
        me(HX + 0.34, 0.42 - 0.20 * q, 0.35, hands=(None, None), nod=0.20 * q, head=0.0, face=dict(gaze=(0.2 * q, -0.2 * q), smile=0.1, lids=1 - blink(1.5)), lean=0.08 * q)
        L = [(HX + 0.88 + 0.17 * C(a), -0.66 + 0.17 * S(a), 0.44, 0.0) for a in np.linspace(0, 6.28, 8)[:-1]]
        need("drops").set(L, t)
        q = 1 - abs(t - T("washed2") - 0.16) / 0.30
        if q > 0:
            need("glint").set(h_(0.86, -0.72, 0.915), cam, 0.13 * q, 0.8 * u)
        F(0, h_(2.6, -3.2, 2.4), h_(0.6, -0.4, 0.8), 1.2, 30, PALE)
        F(1, h_(0.9, 2.2, 2.0), h_(0.4, 0.4, 1.0), 0.8, 18, WARM)
        hero, wide = h_(0.80, -0.60, 0.70), 0.6

    # ================================================================ the week
    elif w in ("tue", "wed", "thu"):
        go = dict(tue=("forks",), wed=("forks", "table"), thu=("forks", "table", "door"))[w]
        room("day" if w != "thu" else "eve", 0.44, gone=go + ("chair2", "chair3"))
        tb = w == "tue"
        z = M.TH + 0.002 if tb else 0.0
        hs.ch[0].matrix_local, hs.ch[1].matrix_local = tr((-0.32, 1.44, 0)) @ rot(PI, 4, "Z"), tr((0.52, 1.44, 0)) @ rot(PI, 4, "Z")
        ch = S(2 * PI * 1.9 * t)
        pl = []
        for i, (p, x, k) in enumerate(((need("me"), HX - 0.32, 0.86), (need("finn"), HX + 0.52, 0.68))):
            sz = 0.462 - M.SK.SEAT
            Mk = tr((x, 1.44, p.off + sz)) @ rot(PI, 4, "Z") @ Matrix.Scale(k, 4)
            y = -0.285 / 1.0
            if tb:                                              # eating with our fingers
                X = tr((x, 1.44 + 0.53, z)) @ rot(0.4 + 2 * i, 4, "Z")
                q = 0.5 + 0.5 * S(2 * PI * 0.62 * t + 2.0 * i)
                mo, pt = V3((-0.050, -0.165, 1.345)), Mk.inverted() @ V3((x + (0.05 if i else -0.05) * 0, 1.44 + 0.50, z + 0.075))
                e = pt.lerp(mo, q)
                hh = ((tuple(e + V3((-0.045, 0.03, -0.06 * q + 0.075 * (1 - q)))), (0.30 * q + 0.10, -0.55 - 0.2 * (1 - q), 0.75 * q - 0.75 * (1 - q)), (0.45, 0.75 * q + 0.65 * (1 - q), 0.15 - 0.75 * (1 - q))), None)
                sg = ("love", "rest") if False else ("hang", "rest")
                lk = 0.15 * (1 - q)
            else:                                               # the plates on our knees
                c = V3((0.0, -0.305, 0.795 if i == 0 else 0.80))
                X = Mk @ tr(c) @ rot(0.6 + i, 4, "Z") @ Matrix.Scale(1 / k, 4)
                hh = tuple(((s * (M.RP / k + 0.012), -0.255, c.z + 0.012), (-s * 0.30, -0.93, 0.10), (-s * 0.55, 0.10, 0.80)) for s in (-1, 1))
                sg, lk, q = ("open", "open"), 0.12, 0.0
            hd, no = 0.0, 0.06 + lk
            fc = dict(smile=0.10, jaw=0.0)
            if w == "tue":
                fc["jaw"] = 0.35 * ease(q, 0.80, 0.98) + 0.12 * abs(ch) * (q < 0.6)
            if w == "wed":
                hd, no = (0.55, 0.05) if i == 0 else (-0.45, 0.02)       # we look at each other
                hd *= ease(t, T("table1") - 0.15, T("table1") + 0.15)
                fc["smile"] = -0.05
            if w == "thu":
                a = ease(t, T("door1") + 0.10 + 0.08 * i, T("door1") + 0.42 + 0.08 * i)
                hd, no, fc["smile"], fc["gaze"] = (-1.0 if i == 0 else 1.0) * a, 0.05, -0.10, ((-0.3 if i == 0 else 0.3) * a, 0)
            kid(p, x, 1.44, PI, sz, hh, sg, sit=True, head=hd, nod=no, face=fc, hint=(0.60, 0.35, -0.70))
            pl.append(X)
        if tb:
            pl.append(tr(h_(-0.28, 2.66, z)))
        need("ours").set(pl, True)
        F(0, h_(0.1, 4.3, 2.2), h_(0.1, 1.6, 0.8), 1.2, 30, PALE)
        hero, wide = h_(0.10, 1.60, 1.0), 0.6

    # ================================================================ Friday
    elif w in ("fri", "boy", "cake", "led"):
        room("eve", 0.62, gone=("forks", "table", "door", "chair"), lamp=0.42 if w != "fri" else 0.22)
        st.sun.data.energy = 6.5
        if w == "fri":                                          # high enough for a shadow to reach the rug with its head
            st.sun.data.energy = 9.0
            st.sun.matrix_world = V3((0.10, 0.95, -0.57)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        n = ease(t, T("friday") + 0.10, T("nothing1") + 0.50) if w == "fri" else 1.0
        d = V3((-0.16, 0.95, -0.22)).normalized()
        L = []
        for i, (x, y) in enumerate(((0.78, -1.05), (0.42, -1.30), (1.02, -1.45))):
            sw = 0.02 * S(1.3 * t + 2.1 * i)
            L.append(tr(h_(x + sw, y - 4.6 * (1 - n) * (1 + 0.15 * i), -0.10)) @ rot(0.12 * S(0.9 * t + i), 4, "Z") @ Matrix.Scale(0.80, 4))
        need("they").set(L)
        if w in ("fri", "boy", "cake"):
            st_ = ease(t, T("k2") - 0.1, T("k2") + 0.3) if w != "fri" else 0.0
            tq = 1.0 if w != "fri" else ease(t, T("nothing1") + 0.05, T("nothing1") + 0.45)
            me(HX - 0.14, 2.12 - 0.10 * st_, 0.05 + 0.10 * tq, head=0.18 * tq, nod=0.02, signs=("open", "open"), hands=(None, ((0.270, -0.215, 0.905), (0.75, -0.55, -0.05), (0.10, 0.90, 0.20)) if w != "fri" else None), hint=(0.70, 0.20, -0.70), face=dict(lids=1.05 * (1 - blink(0.4)), smile=-0.2, gaze=(0, 0.1)))
            ck = w == "cake"
            finn(HX + 0.27, 2.10, 0.10 + 0.12 * tq, head=0.05 if not ck else 0.10, nod=-0.10 if not ck else -0.14, face=dict(lids=1.05 * (1 - blink(1.1)), smile=0.15 if not ck else 0.45, jaw=lips("k3") if ck else 0.0, gaze=(0, 0.15)))
            mom(HX - 0.85, 2.60, 0.32, dict(yaw=0.10, nod=0.05, smile=-0.10), hands=(((-0.115, -0.265, 1.105), (0.90, -0.20, 0.10), (0.10, 0.98, -0.1)), ((0.115, -0.265, 1.120), (-0.90, -0.20, 0.10), (-0.10, 0.98, -0.1))))
        else:
            s = 0.95 * (t - t0) + 0.30
            y = 0.72 - s
            finn(HX + 0.62, y, 0.0, -0.005 if y > -1.0 else -0.12, signs=("rest", "hang"), hands=(None, ((0.215, -0.03, 1.36), (0.10, -0.05, 0.98), (-0.2, 0.95, 0.05))), hint=(0.80, 0.15, 0.10), step=s, nod=-0.22, head=0.10)
        F(0, h_(0.62, -0.7, 1.5), h_(0.1, 2.2, 0.8), 0.8, 34 if w in ("boy", "cake") else 0, (1.0, 0.74, 0.50))
        F(1, h_(-0.6, 4.2, 2.3), h_(0.2, 1.8, 0.6), 1.2, dict(fri=9, led=34).get(w, 20), PALE)
        hero, wide = dict(fri=(h_(0.35, 1.2, 0.5), 0.45), boy=(h_(0.08, 2.0, 0.95), 0.6), cake=(h_(0.27, 1.98, 0.93), 0.8), led=(h_(0.62, -0.1, 0.7), 0.5))[w]

    # ================================================================ Monday
    elif w in ("back", "ten", "toes", "clean", "theirs"):
        room("day", 0.40, gone=("door", "chair3", "chair2") if w != "theirs" else ("door", "table", "forks", "chair"), lamp=0.6)
        if w == "back":
            chi(HX + 0.62, -0.02, PI, 0.012, signs=("open", "open"), hands=(None, None), nod=-0.03)
            L = [(HX + 0.62 + x, -0.02 + 0.02, z, 0.02) for x, z in ((-0.15, 0.50), (0.15, 0.50), (-0.16, 0.52), (0.09, 0.42), (-0.06, 0.42))]
            need("drops").set(L, t)
            F(0, h_(0.2, 2.6, 2.1), h_(0.6, 0.0, 0.7), 0.9, 26, PALE)
            hero, wide = h_(0.62, 0.0, 0.8), 0.55
        elif w == "ten":
            c = V3((0.02, -0.330, 0.985))                       # his hands lie in hers
            p, Mk = chi(HX + 0.62, 0.98, PI, signs=("open", "open"), hands=(((-0.075, -0.300, 1.060), (0.0, -0.97, 0.12), (0.10, -0.10, -0.98)), ((0.075, -0.300, 1.060), (0.0, -0.97, 0.12), (-0.10, -0.10, -0.98))), hint=(0.60, 0.20, -0.70), nod=-0.12)
            q, Mm = need("mom"), None
            i = int(max(0.0, t - T("counted2")) / 0.21)
            tch = Mk @ V3((-0.075 + 0.150 * (i // 5 % 2) + 0.014 * ((i % 5) - 2), -0.440, 1.085))
            tap = 0.014 * abs(S(PI * (t - T("counted2")) / 0.21))
            X = tr((HX + 0.62, 1.62, -0.36)) @ rot(0.0, 4, "Z")
            for k, h in enumerate(q.g.hands):
                h.set(*(((0.10, 0.12, 0.18, 0.26), 0.25) if k == 1 else ((0.05, 1.20, 1.30, 1.35), 0.75)))
            q.pose(X, dict(lids=1 - blink(2.1), smile=0.1, jaw=0.10 + 0.12 * abs(S(7.5 * t)), nod=0.42, yaw=0.0), hands=(B.grip(tch + V3((0.028, 0.150, 0.050 + tap)), V3((0.0, -0.94, -0.30)), V3((0.05, 0.30, -0.94))), B.grip(Mk @ V3((0.02, -0.360, 1.018)), V3((0.93, -0.30, 0.0)), V3((0.0, 0.05, 0.99)))), lean=0.12, hint=(0.75, 0.30, -0.60))
            F(0, h_(1.9, 2.4, 2.0), h_(0.6, 1.2, 0.8), 0.8, 22, PALE)
            hero, wide = h_(0.62, 1.27, 0.80), 0.8
        elif w == "toes":
            p, Mk = chi(HX + 0.62, 0.92, PI)
            i = min(9, int(max(0.0, t - T("toes") + 0.05) / 0.10))
            o = p.toes[9 - i if i > 4 else 4 - i]
            if t > T("toes") - 0.05:
                need("glint").set(o.matrix_world.translation + V3((0, 0.012, 0.012)), cam, 0.040 * (1 - ((t - T("toes") + 0.05) / 0.10) % 1.0 * 0.6), 0.5 * i)
            F(0, h_(1.4, 2.0, 1.4), h_(0.6, 1.0, 0.1), 0.6, 12, PALE)
            hero, wide = h_(0.62, 1.02, 0.03), 0.9
        elif w == "clean":
            p, Mk = chi(HX + 0.62, 0.92, PI, nod=-0.04, face=dict(smile=0.42 + 0.25 * ease(t, T("washed3") + 0.1, T("washed3") + 0.5)))
            q = (t - t0) / (t1 - t0)                            # one drop runs down his cheek
            a = p.h.head.matrix_world @ V3((0.050 - 0.004 * q, -0.081 + 0.020 * (q - 0.4) ** 2, 0.030 - 0.105 * ease(q, 0.0, 0.8)))
            need("drops").set([(a.x, a.y, a.z, a.z - 0.0001)], 0.0)
            q = 1 - abs(t - T("washed3") - 0.20) / 0.32
            if q > 0:
                need("glint").set(p.h.head.matrix_world @ V3((-0.052, -0.098, 0.062)), cam, 0.085 * q, 0.8 * u)
            F(0, h_(1.4, 2.4, 1.7), h_(0.6, 1.0, 0.9), 0.6, 13, PALE)
            hero, wide = h_(0.62, 1.00, 0.92), 0.9
        else:                                                   # the four of us, no, the three of us and one of theirs
            mom(HX - 0.40, 1.02, PI - 0.10, dict(smile=0.35, yaw=0.0), hands=(None, None))
            me(HX + 0.62, 1.00, PI + 0.08, head=0.42 * ease(t, T("theirs") - 0.3, T("theirs") + 0.15), face=dict(gaze=(0.35 * ease(t, T("theirs") - 0.4, T("theirs")), -0.15), smile=0.05))
            chi(HX + 0.12, 1.06, PI)
            F(0, h_(0.4, 4.2, 2.2), h_(0.1, 1.0, 0.9), 1.1, 34, PALE)
            hero, wide = h_(0.10, 1.0, 0.95), 0.6
    elif w == "stairs":
        room("day", 0.44, gone=("door",), lamp=0.6)
        per = 0.62
        n0 = 6
        s = (t - t0 + 0.10) / per
        i, q = int(s), ease(s % 1.0, 0.30, 0.95)
        z = lambda k: M.STH * (n0 - k) if k < n0 else 0.0    # noqa: E731
        y = lambda k: M.STY + M.STR * (n0 - k - 0.5)    # noqa: E731
        dn = max(0.0, min(1.0, (q - 0.45) / 0.55)) ** 2         # forward first, then down, very carefully
        X = V3((HX + M.STX + 0.14, y(i) + (y(i + 1) - y(i)) * min(1.0, q * 1.9), z(i) + (z(i + 1) - z(i)) * dn))
        rail = V3((HX + M.STX + 0.395, X.y - 0.10, X.z + 0.83 - 0.10 * M.STH / M.STR + 0.045))
        p, Mk = chi(X.x, X.y, 0.0, X.z, signs=("fist", "open"), hands=(None, None))
        p, Mk = chi(X.x, X.y, 0.0, X.z, signs=("open", "fist"), hands=(((-0.290, -0.10, 1.05), (-0.75, -0.30, 0.30), (0.10, -0.15, -0.98)), B.grip(rail + V3((0.0, 0.050, 0.035)), V3((0.0, -0.80, -0.55)), V3((0.0, 0.50, -0.86)))), hint=(0.80, 0.20, -0.55), nod=0.22, tilt=0.05 * S(PI * (s % 1.0)))
        F(0, h_(0.6, 0.7, 2.1), h_(-2.0, 1.9, 1.1), 0.9, 34, PALE)
        hero, wide = V3((X.x, X.y - 0.05, X.z + 0.75)), 0.6
    elif w in ("nocake", "spoon"):
        room("day", 0.42, gone=("door", "forks", "chair"), lamp=0.8)
        cx, cy = HX + 0.24, 1.76
        if w == "nocake":
            sh = 0.24 * ease(t, T("cake2") - 0.05, T("cake2") + 0.75)
            X = tr((cx, cy + 0.36 + sh, M.TH + 0.002)) @ rot(2.2, 4, "Z")
            need("ours").set([X]), need("slice").set(X)
            p, Mk = chi(cx, cy, PI, signs=("point", "open"), hands=(None, None))
            e = V3((cx, cy + 0.36 + sh - 0.150, M.TH + 0.030))
            far = 1.0 if t > T("cake2") - 0.35 else 0.0
            del far
            chi(cx, cy, PI, signs=("point", "open"), hands=(B.grip(e + V3((0.020, -0.160, 0.055)), V3((0.0, 0.93, -0.30)), V3((0.0, -0.30, -0.93))), None), hint=(0.70, 0.25, -0.60), nod=0.08, lean=0.04, face=dict(smile=0.42, gaze=(0, -0.1)))
            me(HX - 0.30, 1.98, PI - 0.70, head=0.35, nod=0.05, face=dict(gaze=(0.35, -0.1), smile=-0.05))
            F(0, h_(-0.9, 3.8, 2.1), h_(0.2, 1.9, 0.9), 0.8, 22, PALE)
            hero, wide = h_(0.22, 1.92, 0.92), 0.7
        else:
            a = T("e2_e") + 0.12                                # the spoon touches him: he rings
            q = ease(t, T("touched") - 0.10, a) - 0.55 * ease(t, a + 0.25, a + 0.70)
            rg = math.exp(-2.6 * (t - a)) if t > a else 0.0
            p, Mk = chi(cx + 0.0024 * rg * S(150 * (t - a)), cy, PI, head=0.0, face=dict(gaze=(-0.55 * ease(t, a + 0.55, a + 0.75), 0.0), smile=0.42))
            hm = p.h.head.matrix_world                          # his temple, on the side of the spoon
            fo, d = hm @ V3(p.temple[0]), V3((0.90, 0.02, 0.26)).normalized()
            tip = fo + d * (0.004 + 0.13 * (1 - q))
            z_ = -d
            x_ = V3((0, 0, 1)).cross(z_).normalized()
            R = Matrix((x_, z_.cross(x_), z_)).transposed()
            X = tr(tip - z_ * 0.053) @ R.to_4x4()
            need("spoon").matrix_world = X
            s = need("arm")
            G, F_ = X @ V3((0, 0, -0.085)), -d                  # held like a spoon: thumb and first finger, the palm down
            n_ = (V3((0, 0.25, -1)) - F_ * F_.dot(V3((0, 0.25, -1)))).normalized()
            wr = GM.pinch(s.h, G, F_, n_, 0.007)
            s.place(B.grip(wr, F_, n_), h_(1.02, 1.72, 0.98), V3((0.3, 0.1, -0.9)), 0.27)
            F(0, h_(1.2, 2.9, 1.8), h_(0.3, 1.9, 0.9), 0.6, 14, PALE)
            hero, wide = fo, 0.9

    # ================================================================ one of ours, one of theirs
    elif w == "one":
        dawn(0.34, 0.9)
        hill.set(True, None, 1.0)
        pl = need("plates")
        z = M.gz1(0.0, -0.74) + 0.004
        L = pl.pile(tr((-0.18, -0.74, z)), 20) + pl.pile(tr((0.18, -0.78, z)), 9, 20) + pl.pile(tr((0.18, -0.78, z + pl.STEP * 10)), 10, 29)
        pl.set(L)
        need("ours").set([tr((0.18, -0.78, z + pl.STEP * 9)) @ rot(2.1, 4, "Z")])
        F(0, (1.6, -2.6, 1.8), (0, -0.8, 0.2), 0.8, 14, PALE)
        hero, wide = (0.18, -0.90, 0.10), 0.7
    elif w == "glue":
        k = (t - t0) / (t1 - t0)
        room("night", 0.50, gone=("door", "forks", "chair"), lamp=0.50)
        dy = ease(k, 0.55, 1.0)                                 # the night goes by in the doorway
        st.sky((0.060 + 0.80 * dy, 0.080 + 0.55 * dy, 0.160 + 0.25 * dy), (0.014 + 0.20 * dy, 0.022 + 0.32 * dy, 0.055 + 0.44 * dy), 1.0)
        q = need("pcs")
        X = tr(h_(0.05, 2.26, M.TH + 0.003))
        n = min(41, int(4 + 38 * ease(k, 0.02, 0.86)))
        rk = {j: i for i, j in enumerate(q.order)}
        g = np.random.default_rng(23)
        rr = g.random((41, 3))

        def lie(i):
            if rk[i] < n:
                return None
            a = 2 * PI * rr[i, 0]
            r = 0.21 + 0.10 * rr[i, 1]
            return q.loose(i, HX + 0.05 + 1.45 * r * C(a), 2.24 + 0.80 * r * S(a), M.TH + 0.001, 6 * rr[i, 2])
        q.set(X, lie)
        b = int(t * 7.0)
        w_ = st.rng[b % 200]
        i = q.order[max(0, n - 1)]
        c = X.translation + V3((q.c[i].x, q.c[i].y, 0.0))
        nod = 0.36 + 0.10 * ease(k, 0.5, 0.9) * (0.5 + 0.5 * S(5 * t))
        me(HX + 0.05, 1.66, PI, lean=0.12, signs=("point", "point"), hands=(B.grip(c + V3((0.075, -0.125, 0.085 + 0.02 * w_[0])), V3((-0.35, 0.72, -0.55)), V3((-0.20, -0.62, -0.76))), B.grip(c + V3((-0.095, -0.125, 0.085 + 0.02 * w_[1])), V3((0.35, 0.72, -0.55)), V3((0.20, -0.62, -0.76)))), hint=(0.75, 0.25, -0.55), nod=nod, face=dict(gaze=(0, -0.35), lids=(0.85 - 0.30 * ease(k, 0.3, 0.8)) * (1 - blink(0.4)), smile=-0.05))
        chi(HX + 0.64, 1.80, PI + 0.55, hands=(None, None), nod=0.15, face=dict(gaze=(0.2, -0.2)))
        F(0, h_(0.9, 3.6, 1.9), h_(0.1, 2.0, 0.9), 0.9, 30, WARM)
        hero, wide = h_(0.05, 2.05, 0.92), 0.7

    # ================================================================ up the hill
    elif w == "climb":
        dusk(0.46, 0.90)
        s = 1.15 * u
        y = -3.7 + s * 0.98
        for p, dx, a in (("me", 0.16, 0.0), ("chi", -0.20, 1.3)):
            x = float(M.wayx(y)) + dx
            z = M.gz1(x, y) + 0.014 * abs(S(PI * s / 0.31))
            if p == "me":
                q, Mk = me(x, y, PI, z, step=s, signs=("rest", "hang"), hands=(None, None), nod=-0.05)
                me(x, y, PI, z, step=s, signs=("rest", "hang"), hands=(None, ((0.205, -0.02, 0.86), (0.10, -0.10, -0.98), (-0.95, 0.0, -0.10))), nod=-0.05)
                need("pcs").set(Mk @ tr((-0.265, -0.045, 0.735)) @ rot(PI / 2, 4, "Y") @ rot(0.4, 4, "Z") @ Matrix.Scale(1 / 0.86, 4))
            else:
                chi(x, y - 0.02, PI, z, step=s + 0.31, signs=("hang", "open"), hands=(((-0.250, -0.02, 1.03), (-0.20, -0.10, 0.96), (0.95, 0.0, 0.20)), None), hint=(0.75, 0.3, -0.5))
        F(0, (3.6, -5.6, 3.2), (0, -2.8, 0.7), 1.4, 90, (1.0, 0.80, 0.62))
        hero, wide = (0.0, -2.8, 0.6), 0.5
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * 1.5 / wide
    d.focus_distance = focus(st, f)


def movers(st):
    import bpy
    import dresser as M
    import belfry as BE
    for k in list(st.make):
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    ok = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    fam = lambda q: ok(M.fam(q))    # noqa: E731
    return dict(me=ok(g["me"].objs()), finn=ok(g["finn"].objs()), chi=ok(g["chi"].objs()), mom=ok(BE.objs_(g["mom"])), groom=ok(BE.objs_(g["pair"][0])), bride=ok(BE.objs_(g["pair"][1])), party=g["party"].o, plates=g["plates"].o, pcs=g["pcs"].o,
                ours=g["ours"].o, slice=g["slice"].o, spoon=fam(g["spoon"]), arm=fam(g["arm"].h.root) + [g["arm"].o], kettle=g["lent"].p["kettle"], ladder=g["lent"].p["ladder"], boat=g["lent"].p["boat"],
                stone=[g["hill"].st], **{k: L for k, L in g["house"].parts.items()}), ("fill", "dr_they", "dr_tb", "dr_th", "dr_ta2", "dr_tn", "dr_dew", "dr_drops", "dr_gl", "dr_grw", "dr_gr")

CAPS = []
RIDE = []
BLACK = []
PAIRS = (("me", "stone"), ("me", "chi"), ("me", "finn"), ("me", "mom"), ("me", "kettle"), ("mom", "chi"), ("groom", "bride"), ("chi", "table"), ("me", "table"), ("me", "chair0"), ("finn", "chair1"), ("mom", "table"))

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.5, fadein=0.01, **k):
    """The waltz on plates, bars 0..7 of 1.8 s."""
    return ("tune100", at, to, vol, dict(loop=False, start=0.02 + 1.8 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.9, fadein=0.05, **k):
    """The same at dusk, bars 0..3 of 3.6 s."""
    return ("low100", at, to, vol, dict(loop=False, start=0.02 + 3.6 * bar, fade=fade, fadein=fadein, **k))


HILL = lambda a, b, v=0.20, start=0.0, **k: ("hill100", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
DEWY = lambda a, b, v=0.20, start=0.0, **k: ("dew100", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
FEST = lambda a, b, v=0.30, start=0.0, **k: ("wed100", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
ROOM = lambda a, b, v=0.13, start=0.0, **k: ("clock_room", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
DRIP = lambda a, b, v=0.22, start=0.0, **k: ("drips100", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
LAY = ("laya100", "layb100", "layc100")

MIX = [
    # forty plates; thirty-nine
    HILL("0", "b1-0.25", 0.20, 1.0), tune("0", "brought-0.15", 0.16, 0, 0.3), one("open100", "brought-0.15", 2.7, 0.52, 0.05), tune("thirty1-0.10", "b1-0.10", 0.20, 4, 0.4), one("glint100", "0.14", 1.7, 0.16, 0.05),
    # a stone
    HILL("b1-0.25", "b2-0.20", 0.24, 5.0), low("b1-0.10", "knock1-0.10", 0.20, 0, 0.4), *[one("knock100", f"knock1+{0.35 + 0.44 * i:.2f}", 1.5, 0.92, 0.03) for i in range(3)], low("sayneed-0.10", "b2-0.10", 0.15, 1, 0.6),
    # in the morning, washed
    DEWY("b2-0.20", "b3-0.20", 0.26, 1.0), tune("b2-0.10", "b3-0.25", 0.22, 0, 0.4), DRIP("washed1-0.25", "b3-0.20", 0.24, 0.5), one("glint100", "washed1+0.16", 1.5, 0.46, 0.05),
    # one rule
    HILL("b3-0.20", "c1-0.25", 0.24, 8.0), low("b3-0.10", "exactly1-0.30", 0.20, 2, 0.4), one("set100", "exactly1+0.10", 1.4, 0.62, 0.05), one("set100", "exactly1+1.62", 1.0, 0.20, 0.05, rate=1.3),
    # the wedding
    FEST("c1-0.25", "midnight-0.25", 0.46, 0.02), FEST("midnight-0.25", "c2-0.25", 0.13, 3.0, lp=1200), *[one(LAY[i % 3], f"midnight{0.02 + 0.30 * i:+.2f}", 0.65, 0.42, 0.03) for i in range(5)],
    # number forty
    ROOM("c2-0.25", "ours1-0.65", 0.12, 1.0), one("crash100", "dropped+0.42", 2.9, 0.95, 0.05, fade=0.6), low("tell1+0.10", "ours1-0.60", 0.16, 3, 0.3), one("creak99", "tell1+0.45", 0.95, 0.20, 0.05),
    FEST("ours1-0.65", "d1-0.25", 0.09, 7.0, lp=900), one("push100", "ours1+0.06", 1.3, 0.72, 0.04), one("laya100", "pile+0.40", 0.65, 0.46, 0.03),
    # three knocks
    ROOM("d1-0.25", "k1-0.35", 0.14, 3.0), *[one(("kdoor100", "kdoorb100")[i % 2], f"knocked1+{0.10 + 0.40 * i:.2f}", 0.95, 0.80, 0.03) for i in range(3)], *[one(("kdoor100", "kdoorb100")[i % 2], f"three1+{0.22 + 0.42 * i:.2f}", 0.95, 0.98, 0.03) for i in range(3)],
    ROOM("k1-0.35", "d2-0.20", 0.10, 0.0), one("flap100", "k1-0.62", 1.0, 0.56, 0.04), ("near100", "k1-0.90", "d2-0.30", 0.17, dict(loop=False, fade=0.4, fadein=0.3)), one("flapd100", "k1_e+0.40", 0.85, 0.52, 0.04),
    # washed again
    DEWY("d2-0.20", "d3-0.20", 0.22, 4.0), one("home_door", "d2+0.05", 2.2, 0.36), tune("d2+0.60", "d3-0.25", 0.18, 4, 0.4), DRIP("washed2-0.70", "d3-0.20", 0.24, 2.0), one("glint100", "washed2+0.16", 1.4, 0.44, 0.05),
    # the week
    ROOM("d3-0.20", "wednesday-0.25", 0.13, 5.0), one("gone100", "d3-0.20", 1.1, 0.42, 0.10), tune("tuesday-0.05", "wednesday-0.27", 0.15, 0, 0.05), one("gone100", "wednesday-0.25", 1.1, 0.60, 0.10), ROOM("wednesday-0.25", "thursday-0.25", 0.13, 1.0),
    tune("wednesday+0.10", "thursday-0.27", 0.15, 2, 0.05), one("gone100", "thursday-0.25", 1.1, 0.70, 0.10), one("draft100", "thursday-0.20", 3.4, 0.22, 0.0, fade=1.2), HILL("thursday-0.25", "d4-0.25", 0.16, 2.0), low("thursday+0.10", "d4-0.20", 0.15, 1, 0.5),
    # nothing left to knock on
    HILL("d4-0.25", "e1-0.15", 0.20, 4.0), one("near100", "friday+0.30", 4.9, 0.38, 0.0), low("d4-0.10", "k2-0.30", 0.16, 2, 0.5), ("near100", "k2-0.50", "k3-0.30", 0.30, dict(loop=False, start=1.2, fade=0.5, fadein=0.3)),
    ("near100", "k3-0.45", "e1-0.15", 0.24, dict(loop=False, start=1.4, fade=0.7, fadein=0.2)), one("draft100", "cake1+0.55", 1.6, 0.24, 0.0, fade=0.6), one("glint100", "cake1+0.95", 0.9, 0.14, 0.05),
    # ten fingers, ten toes
    DEWY("e1-0.15", "e2-0.20", 0.18, 6.0), low("e1-0.05", "fingers-0.20", 0.15, 0, 0.4), DRIP("e1-0.15", "counted2-0.75", 0.22, 3.0), *[one(LAY[i % 3], f"counted2+{0.02 + 0.21 * i:.2f}", 0.4, 0.17, 0.03, rate=1.5 + 0.02 * i) for i in range(10)],
    *[one("gluea100", f"toes+{0.02 + 0.10 * i:.2f}", 0.35, 0.20, 0.03, rate=1.0 + 0.03 * i) for i in range(10)], one("glint100", "washed3+0.20", 1.6, 0.52, 0.05), DRIP("washed3-0.30", "e2-0.20", 0.18, 1.0),
    # very careful
    ROOM("e2-0.20", "cake2-0.95", 0.13, 2.0), *[one(("toea100", "toeb100")[i % 2], f"e2{-0.20 - 0.10 + 0.62 * (i + 0.95):+.3f}", 0.75, 0.66, 0.03) for i in range(3)], one("creak99", "careful+0.10", 0.9, 0.18, 0.05),
    ROOM("cake2-0.95", "f1-0.25", 0.13, 6.0), one("shove100", "cake2-0.05", 1.1, 0.34, 0.03), low("cake2-0.60", "touched-0.10", 0.13, 3, 0.4), one("ring100", "e2_e+0.12", 4.4, 0.78, 0.04, fade=1.6),
    # one of theirs
    DEWY("f1-0.25", "gave-0.70", 0.16, 9.0), one("glint100", "ours2+0.05", 1.3, 0.18, 0.05), ROOM("gave-0.70", "f2-0.25", 0.12, 1.0), low("f1-0.05", "f2-0.30", 0.18, 0, 0.5),
    # all night
    ROOM("f2-0.25", "g1-0.20", 0.18, 4.0), *[one(("gluea100", "glueb100", "gluec100")[i % 3], f"f2{0.02 + 0.335 * i:+.2f}", 0.55, 0.40, 0.03) for i in range(8)], tune("f2-0.10", "g1-0.20", 0.17, 4, 0.4),
    # and told the truth
    HILL("g1-0.20", "end", 0.22, 3.0), ("up100", "g1-0.20", "knocked2-0.20", 0.44, dict(LOOP, start=0.02)), tune("g1-0.10", "knocked2-0.15", 0.17, 6, 0.3), *[one("knock100", f"knocked2+{0.12 + 0.36 * i:.2f}", 1.4, 0.85, 0.03) for i in range(3)], tune("told-0.10", "end", 0.15, 0, 0.05),
]
SOUND = dict(drone=[("0", 0.05), ("b1", 0.08), ("b2", 0.03), ("b3", 0.08), ("c1", 0.02), ("c2", 0.06), ("d1", 0.09), ("d2", 0.03), ("d3", 0.06), ("d4", 0.12), ("k3", 0.09), ("e1", 0.06), ("e2", 0.08), ("f1", 0.10), ("f2", 0.05), ("g1", 0.05)],
             booms=[("three1+1.06", 0.20), ("wednesday-0.25", 0.16), ("thursday-0.25", 0.22), ("nothing1-0.10", 0.26), ("k2-0.40", 0.22), ("e2_e+0.14", 0.16), ("theirs-0.05", 0.26)], heart=[], sting=[])
EP = dict(
    slug="fortyplates", look="delft", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[],
    gap=0.66,
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="We borrowed forty plates from the hill. ... We brought back thirty-nine.", pre=0.40, post=0.55, marks={"borrowed": "borrowed", "hill1": "hill", "brought": "brought", "thirty1": "thirty-nine"}),
        dict(id="b1", text="There's a stone up there. If you need something, you knock three times. You say what you need. And you say when you'll bring it back.", post=0.45,
             marks={"stone1": "stone", "knock1": "knock", "sayneed": "say", "bring1": "bring"}),
        dict(id="b2", text="And in the morning, it's there. ... Washed.", post=0.50, marks={"morning1": "morning", "washed1": "Washed"}),
        dict(id="b3", text="There's only one rule. You give back exactly what you borrowed.", post=0.55, marks={"rule": "rule", "exactly1": "exactly"}),
        dict(id="c1", text="On Saturday, my sister got married. ... And at midnight, we counted the plates.", post=0.45, marks={"married": "married", "midnight": "midnight", "counted1": "counted"}),
        dict(id="c2", text="I'd dropped one. ... I didn't tell anybody. ... I just put one of ours in the pile.", post=0.75, marks={"dropped": "dropped", "tell1": "tell", "ours1": "ours", "pile": "pile"}),
        dict(id="d1", text="On Sunday, somebody knocked on our door. ... Three times.", post=0.55, marks={"sunday": "Sunday", "knocked1": "knocked", "three1": "Three"}),
        dict(id="k1", voice="hil100", text="We need a chair. Till Monday.", post=0.40, marks={"chair1": "chair", "till1": "Till"}),
        dict(id="d2", text="And on Monday, it was back. ... Washed.", post=0.40, marks={"monday1": "Monday", "washed2": "Washed"}),
        dict(id="d3", text="On Tuesday, they needed our forks. ... On Wednesday, the table. ... On Thursday, the door.", post=0.50, marks={"tuesday": "Tuesday", "forks": "forks", "wednesday": "Wednesday", "table1": "table", "thursday": "Thursday", "door1": "door"}),
        dict(id="d4", text="On Friday, they didn't knock. There was nothing left to knock on.", post=0.80, gain=1.35, marks={"friday": "Friday", "knock2": "knock", "nothing1": "nothing"}),
        dict(id="k2", voice="hil100", text="We need a boy. Till Monday.", post=0.75, marks={"boy1": "boy", "till2": "Till"}),
        dict(id="k3", voice="fin100", text="Will there be cake?", post=1.00, marks={"cake1": "cake"}),
        dict(id="e1", text="On Monday, my brother was back. Mom counted him. Ten fingers. Ten toes. ... Washed.", post=0.55, marks={"monday2": "Monday", "counted2": "counted", "fingers": "fingers", "toes": "toes", "washed3": "Washed"}),
        dict(id="e2", text="He's very careful on the stairs now. ... He doesn't like cake. ... And when I touched him with a spoon,", post=1.70, marks={"careful": "careful", "stairs": "stairs", "cake2": "cake", "touched": "touched", "spoon": "spoon"}),
        dict(id="f1", text="I'd given them one of ours. ... So they gave us one of theirs.", post=0.80, marks={"given": "given", "ours2": "ours", "gave": "gave", "theirs": "theirs"}),
        dict(id="f2", text="It took me all night to glue that plate.", post=0.45, marks={"night1": "night", "glue": "glue", "plate2": "plate"}),
        dict(id="g1", text="Then I went up the hill, and knocked three times, and told the truth.", post=0.55, marks={"went": "went", "knocked2": "knocked", "told": "told", "truth": "truth"}),
        dict(id="tip", hold=0.08),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

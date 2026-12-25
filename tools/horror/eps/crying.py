"""Nightmare Minutes EP39, decision: If You Hear a Baby Crying in the Woods, No You Didn't (Appalachian rules). No gore, nobody is hurt, there is no baby.
Folklore (docs/horror/SLATE.md, story 39): the rules people pass on for the mountains at night: if you heard it, no you didn't; if it called your name,
no it didn't; a voice you know is not always who you think. Foxes do scream like babies in winter. The dead chestnuts the blight left standing were
called gray ghosts, and rotten wood there really does glow. The tree that walks, the note and the key are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

FW, GX, YZ = 2.2, 60.0, -0.45                                   # as in ridge.py
THIRD, HOLE = (-1.45, 6.9), 1.52
BED, CROOK = (GX + 0.05, 6.0), (GX + 0.22, 7.75)
LATCH = (0.395, 2.165, 1.055)


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


SHOTS = (("0", "a2-0.25", "hook"), ("a2-0.25", "a3-0.30", "note"), ("a3-0.30", "just-0.25", "gran"), ("just-0.25", "a4-0.30", "two"), ("a4-0.30", "a5-0.30", "win"), ("a5-0.30", "c1-0.35", "out"), ("c1-0.35", "w1-0.10", "ask1"),
         ("w1-0.10", "blank-0.25", "go"), ("blank-0.25", "w1c-0.20", "stump"), ("w1c-0.20", "got1-0.04", "up"), ("got1-0.04", "rw1", "she1"),
         ("rw1", "b1-0.10", "ask1"), ("b1-0.10", "b2-0.30", "shut"), ("b2-0.30", "b3-0.30", "quiet"), ("b3-0.30", "b4-0.30", "count"), ("b4-0.30", "b5-0.30", "near"), ("b5-0.30", "v1-0.30", "door"), ("v1-0.30", "c2-0.35", "lock"), ("c2-0.35", "w2-0.10", "ask2"),
         ("w2-0.10", "v2-0.55", "open"), ("v2-0.55", "got2-0.04", "dark"), ("got2-0.04", "rw2", "she2"),
         ("rw2", "d1-0.10", "ask2"), ("d1-0.10", "d2-0.30", "line"), ("d2-0.30", "d3-0.30", "night"), ("d3-0.30", "v3-0.35", "key"), ("v3-0.35", "until-0.25", "morn"), ("until-0.25", "end+9", "last"))
WOOD = ("hook", "go", "stump", "up", "she1")
DAY = ("key", "morn", "last")
MOON, WARM, HONEY, FOX, SUN = (0.50, 0.72, 0.95), (1.0, 0.72, 0.42), (1.0, 0.82, 0.60), (0.30, 1.0, 0.65), (1.0, 0.80, 0.58)


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import nstage
    import ridge as A
    import timber as TI
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 400
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = A.mats()
    st.cabin, st.wild, st.flies = A.Cabin(m, random.Random(4)), A.Outdoors(m, random.Random(8)), A.Flies(m)
    st.cradle, st.dead, st.gran = A.Cradle(m), A.Dead(m), A.grandma(m)
    st.lantern = TI.Lantern(m, sc)
    st.hand = {k: A.E.myhand("me" + k, m, m["meskin"], m["nail"], m["sweater"], s, size=0.98) for k, s in (("l", -1), ("r", 1))}
    st.area = [A.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def hold(h, at, F, n, gap, k=1.0, rest=(0.62, 0.74, 0.84)):
    """Finger and thumb of a hand (scaled by k) on something thin. Returns the matrix of its wrist."""
    import bengal as B
    import gloam as Z
    from mathutils import Vector as V3
    Z.pinch(h, at, F, n, gap, rest)
    key = (h.name if hasattr(h, "name") else id(h), round(gap, 4))
    R = B.grip(V3((0, 0, 0)), V3(F), V3(n))
    return B.grip(V3(at) - R.to_3x3() @ Z._PIN[key][3] * k, V3(F), V3(n))


def animate(st, f):
    import bengal as B
    import birch as BI
    import ridge as A
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    cam = tuple(f["cam"].translation)
    day = w in DAY
    aim = lambda d: V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()    # noqa: E731
    if day:
        st.sky((0.62, 0.46, 0.34), (0.20, 0.27, 0.36), 1.0)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle, st.sun.matrix_world = 3.6, (1.0, 0.72, 0.46), 0.05, aim((0.35, -0.80, -0.36))
    else:
        st.sky((0.075, 0.120, 0.150), (0.020, 0.034, 0.056), 1.0)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle, st.sun.matrix_world = 4.0, MOON, 0.02, aim((0.50, 0.30, -0.62))
    BI.mist((0.0, 0.0, 0.0))
    st.sc.view_settings.exposure = 0.75 if w in WOOD else 1.0 if w == "last" else 0.60 if day else 0.65
    st.cam_o.data.dof.aperture_fstop = 5.6
    for a in st.area:
        a.data.energy = 0.0
    # ---- places
    wood = w in WOOD
    sash = 1.0
    if t > T("rw1") and w not in ("ask1",):
        sash = 1.0 - ease(t, T("b1+0.42"), T("b1+1.02")) ** 1.5 if w == "shut" else 0.0
    door, turn, shake, lamp = 0.0, 0.0, 0.0, 1.0
    if w == "gran":
        door = 82
    if w in ("dark", "she2"):
        door = 88
    if w == "open":
        turn = 1.5 * ease(t, T("open-0.15"), T("open+0.18"))
        door = 5.0 * ease(t, T("open+0.30"), t1)
    if w == "door":
        for q in (0.0, 0.50, 1.00):
            u = t - T("b5_e+0.35") - q
            if u > 0:
                shake += 0.0065 * math.exp(-u / 0.05) * C(80 * u)
    if w == "lock":
        for a, b in (("honey", 0.9), ("let", 0.8)):
            u = t - T(a) - 0.25
            if 0 < u < b:
                turn += 0.16 * S(21 * u) * S(PI * u / b)
                shake += 0.0020 * S(33 * u) * S(PI * u / b)
    if w in ("night",):
        lamp = 0.30
    if w == "ask2" or w == "line":
        lamp = 0.85
    if day:
        lamp = 0.10
    if w == "key":
        turn = 1.5 * ease(t, T("turns+0.05"), T("turns+0.45"))
        door = 16 * ease(t, T("turns+0.75"), t1 + 0.4)
    if w == "morn":
        door = 82
    st.cabin.set(not wood, sash, door, turn, lamp, t, shake)
    st.wild.set("wood" if wood else "yard", t, cam, (0.86, 0.62, 0.42) if day else (0.24, 0.36, 0.42), 0.85 if day else 1.0)
    fk = 1.0 if w in ("gran", "two", "win") else 1 - ease(t, T("cold-0.1"), T("cold+0.9")) if w == "out" else 0.0
    st.flies.set(t if fk > 0 else None, fk)
    # ---- everything that is only sometimes there
    st.gran.hide(), st.lantern.set(None), st.cradle.set(), st.dead.set(None)
    for h in st.hand.values():
        h.place()
    stand = lambda x, y, a=0.0: tr((x, y, A.yard_z(x, y) - 0.02)) @ rot(a, 4, "Z")    # noqa: E731
    if not wood and not day:
        fill(st, 2, (-6.0, 6.5, 6.0), (-1.0, 8.0, 0.5), 2.0, 900, MOON)
    # ---- shot by shot
    if wood:
        fill(st, 0, (GX - 1.6, 3.4, 3.2), (BED[0], BED[1], 0.6), 0.9, 90, MOON)
        gone = ease(t, T("empty-0.10"), T("empty+0.95")) if w == "stump" else 1.0 if w in ("up", "she1") else 0.0
        still = 1 - ease(t, T("empty-0.2"), T("empty+1.1")) if w == "stump" else 0.0 if w in ("up", "she1") else 1.0
        st.cradle.set(tr((BED[0], BED[1], A.wood_z(*BED) + 0.012)) @ rot(-0.62, 4, "Z"), 0.115 * S(2.7 * t) * still, gone, 0.05 * S(2.6 * t) * (1 - gone))
        z = A.wood_z(*CROOK) - 0.02
        if w != "hook":
            op, gl, wd = 0.0, 0.0, 0.0
            if w == "up":
                op, gl = 0.16 * ease(t, T("tree-0.3"), T("tree+0.5")), 0.10 * ease(t, T("tree-0.1"), T("tree+0.5"))
            if w == "she1":
                u = t - t0
                op, gl, wd = 0.16 + 0.84 * ease(u, 0.0, 0.16) + 0.05 * S(24 * u) * (u > 0.2), 0.10 + 0.90 * ease(u, 0.0, 0.14), 0.55 * ease(u, 0.05, 0.4)
                fill(st, 1, (GX - 0.5, 6.4, 1.9), (CROOK[0], CROOK[1], 1.5), 0.4, 11, MOON)
            if w == "up":
                fill(st, 1, (GX - 0.9, 6.3, 2.3), (CROOK[0], CROOK[1], 1.5), 0.5, 16, MOON)
            st.dead.set(tr((CROOK[0] + (0.02 * S(50 * (t - t0)) * math.exp(-3 * (t - t0)) if w == "she1" else 0.0), CROOK[1], z)), op, gl, wd)
    if w in ("note", "line"):
        fill(st, 0, (0.10, 1.25, 2.0), (0.70, 2.2, 1.40), 0.4, 8, WARM)
    if w in ("gran", "morn"):
        M = tr((0.70, 2.72, -0.012)) @ rot(-0.10, 4, "Z")
        br = 0.004 * S(1.6 * t)
        bl = 1 - 0.95 * math.exp(-((t - t0 - 1.05) / 0.07) ** 2)
        hs = None
        if w == "gran":
            sw = 0.05 * S(1.9 * t)
            wr = M @ V3((0.235, -0.115, 0.845 + br))
            h = st.gran.hands[1]
            h.set((0.98, 1.0, 1.0, 0.98), 0.75)
            hs = B.grip(wr, M.to_3x3() @ V3((0.0, -0.22, -1.0)), M.to_3x3() @ V3((-1.0, 0.0, 0.0)))
            top = wr + M.to_3x3() @ V3((-0.024, -0.020, -0.088))
            L = tr(top) @ rot(sw, 4, "X") @ tr((0, -0.045, -0.322))
            st.lantern.set(L, 16.0, t)
        u = ease(t, T("v3_e-0.1"), T("v3_e+0.6")) if w == "morn" else 0.0
        st.gran.pose(M, nod=0.05 + br, turn=0.10 - 0.06 * u, tilt=0.05 + 0.05 * u, hands=(None, hs))
        st.gran.look(-4, 1, 0.90 * bl, 0.60 + 0.25 * u)
        if w == "gran":
            fill(st, 0, (0.10, 1.0, 1.9), (0.68, 2.65, 1.3), 0.5, 15, WARM)
        else:
            fill(st, 0, (0.15, 0.8, 1.9), (0.68, 2.65, 1.3), 0.7, 30, HONEY), fill(st, 2, (-5.0, 5.0, 6.0), (-1.0, 9.0, 0.3), 2.5, 700, (1.0, 0.86, 0.66))
    if w in ("win", "ask1"):
        fill(st, 0, (-0.10, 0.3, 2.1), (-0.8, 2.2, 1.2), 0.5, 7, WARM)
    if w == "out":                                              # it was there all the time, at the edge of the woods
        st.dead.set(stand(-1.15, 15.6), 0.0)
    if w == "shut":
        zr = A.WIN[2] + 0.012 + 0.345 * sash + 0.415         # the top edge of the lower sash
        lv = ease(t, T("b1+1.30"), T("b1+1.75"))
        for s, k in ((-1, "l"), (1, "r")):
            h = st.hand[k]
            h.set((0.30, 0.26, 0.30, 0.36), 0.10)
            up = 0.55 * sash - 0.10
            h.place(B.grip(V3((-0.75 + s * (0.215 + 0.10 * lv), 2.125 - 0.40 * lv, zr + 0.042 - 0.09 * max(up, 0) + 0.03 * lv)), V3((-s * 0.26, 1.0, up)), V3((0.0, up, -1.0))))
        fill(st, 0, (-0.15, 0.8, 2.0), (-0.75, 2.2, 1.1), 0.5, 8, WARM)
    if w == "count":
        st.dead.set(stand(*THIRD, 0.06), 0.0)
    if w == "near":
        if t < T("blink+0.18"):
            st.dead.set(stand(*THIRD, 0.06), 0.0)
        else:
            st.dead.set(tr((-1.02, 4.72, YZ - 0.02)) @ rot(0.10, 4, "Z"), 0.22 * ease(t, T("closer"), T("closer+1.2")), 0.25 * ease(t, T("closer+0.2"), T("closer+1.2")))
            fill(st, 0, (0.35, 3.0, 1.95), (-1.0, 4.7, 1.0), 0.5, 26, MOON)
    if w in ("door", "ask2"):
        fill(st, 0, (-0.35, 0.0, 2.1), (0.6, 2.2, 1.2), 0.6, 30, WARM)
    if w in ("lock", "open", "key"):
        fill(st, 0, (-0.05, 1.30, 1.55), LATCH, 0.35, 8.0 if not day else 6.0, WARM if not day else HONEY)
    if w == "open":
        u = ease(t, t0 - 0.1, T("open-0.25"))
        h = st.hand["r"]
        at = V3(LATCH) + V3((0.0, -0.012, 0.0)) + V3((0.16, -0.20, -0.18)) * (1 - u)
        M = hold(h, at, V3((-0.42, 0.72, 0.36)), V3((-0.55, -0.62, -0.30)), 0.020)
        piv = V3(LATCH)
        q = tr(V3((1.14, 2.23, 0))) @ rot(math.radians(door), 4, "Z") @ tr(-V3((1.14, 2.23, 0)))
        h.place(q @ tr(piv) @ rot(0.42 * turn * u, 4, "Y") @ tr(-piv) @ M)
    if w in ("dark", "she2"):
        u = t - t0
        op, gl, wd = (0.10 + 0.05 * S(9 * t) * (T("v2") < t < T("v2_e")) + 0.10 * ease(t, T("v2"), T("v2_e")), 0.16 + 0.10 * ease(t, T("v2"), T("v2_e")), 0.75) if w == "dark" else (0.20 + 0.80 * ease(u, 0.0, 0.16) + 0.05 * S(24 * u) * (u > 0.2), 0.26 + 0.74 * ease(u, 0, 0.14), 0.75)
        push = 0.0 if w == "dark" else 0.16 * ease(u, 0.0, 0.35)
        st.dead.set(tr((0.70, 2.98 - push, -0.02)), op, gl, wd, False)
        fill(st, 0, (0.05, 1.0, 1.95), (0.7, 2.9, 1.45), 0.5, 15 if w == "dark" else 15, WARM)
    if w == "night":                                            # it waits at the window
        op = 0.28 * ease(t, t0 + 0.9, t1)
        st.dead.set(tr((-0.72 + 0.012 * S(0.9 * t), 2.98, -0.02)), op, 0.42 * ease(t, t0 + 0.7, t1 - 0.3), 0.35, False)
        fill(st, 0, (-0.35, 0.9, 1.9), (-0.72, 2.9, 1.5), 0.4, 9, WARM)
    if w == "last":
        k = ease(t, T("end-0.75"), T("end-0.35"))
        st.dead.set(tr((-0.98, 5.15, YZ - 0.02)) @ rot(-0.03, 4, "Z"), 0.42 * k, 0.55 * k, 0.55 * k)
        fill(st, 0, (-0.2, 2.6, 2.0), (-0.98, 5.1, 1.2), 0.6, 44, HONEY), fill(st, 2, (-5.0, 5.0, 6.0), (-1.0, 9.0, 0.3), 2.5, 700, (1.0, 0.86, 0.66))


FOCUS = dict(hook=(BED[0], BED[1], 0.6), note=(0.70, 2.2, 1.44), gran=(0.70, 2.60, 1.35), two=(-1.6, 10.0, 0.8), win=(-0.75, 2.2, 1.3), out=(-1.2, 11.0, 0.6), ask1=(-0.75, 2.2, 1.2), go=(BED[0], BED[1], 0.6), stump=(BED[0], BED[1] - 0.1, 0.62), up=(CROOK[0], CROOK[1] - 0.2, 1.5),
             she1=(CROOK[0], CROOK[1] - 0.2, 1.52), shut=(-0.75, 2.24, 1.15), quiet=(-0.75, 6.0, 1.0), near=(-1.02, 4.5, 1.1), door=(0.60, 2.2, 1.2), lock=LATCH, ask2=(0.60, 2.2, 1.3), open=LATCH, dark=(0.70, 2.75, 1.5), she2=(0.70, 2.62, 1.5), line=(0.70, 2.2, 1.28), night=(-0.72, 2.75, 1.5),
             key=LATCH, morn=(0.70, 2.60, 1.38), last=(-0.98, 5.0, 1.2))


def focus(st, f):
    from mathutils import Vector as V3
    w, t0, t1 = shot(st.T, f["t"])
    if w == "count":
        P = V3((-3.35, 9.6, 1.0)).lerp(V3((0.10, 11.2, 1.0)), ease(f["t"], st.T("two_-0.35"), st.T("two_"))).lerp(V3((*THIRD, 1.1)), ease(f["t"], st.T("three-0.45"), st.T("three-0.05")))
    else:
        P = V3(FOCUS[w])
    return max(0.12, -(f["cam"].inverted() @ P).z)


def movers(st):
    import ridge as A
    mesh = lambda *r: [o for q in r for o in A.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(handl=mesh(st.hand["l"].root), handr=mesh(st.hand["r"].root), gran=st.gran.parts(), dead=[o for o in st.dead.obs if o.type == "MESH"], lantern=mesh(st.lantern.root)), ("dead", "lantern")


ASK1 = [look((-0.52, 0.62, 1.44), (-0.80, 6.0, 0.72), 25), look((-0.54, 0.76, 1.43), (-0.80, 6.0, 0.74), 25)]
ASK2 = [look((0.22, 0.42, 1.44), (0.64, 2.2, 1.27), 27), look((0.24, 0.50, 1.43), (0.64, 2.2, 1.27), 27)]
CAMERA = [
    ("0.0", *look((GX - 0.42, 2.2, 1.05), (BED[0], BED[1], 0.72), 30)), ("a2-0.25", *look((GX - 0.16, 4.15, 1.12), (BED[0], BED[1], 0.62), 31)),
    ("a2-0.25", *look((0.56, 1.28, 1.56), (0.72, 2.2, 1.46), 39, "cut")), ("a3-0.30", *look((0.62, 1.42, 1.55), (0.72, 2.2, 1.49), 41)),
    ("a3-0.30", *look((0.30, 0.25, 1.40), (0.64, 2.6, 1.14), 29, "cut")), ("just-0.25", *look((0.33, 0.55, 1.40), (0.66, 2.6, 1.17), 30)),
    ("just-0.25", *look((-0.72, 2.42, 1.42), (-1.45, 10.0, 0.95), 23, "cut")), ("a4-0.30", *look((-0.78, 2.50, 1.42), (-1.45, 10.0, 0.95), 24)),
    ("a4-0.30", *look((-0.30, -0.35, 1.48), (-0.76, 3.0, 1.20), 25, "cut")), ("a5-0.30", *look((-0.52, 0.70, 1.46), (-0.79, 3.0, 1.15), 25)),
    ("a5-0.30", *look((-0.74, 2.44, 1.40), (-1.05, 13.0, 0.80), 34, "cut")), ("c1-0.35", *look((-0.76, 2.52, 1.40), (-1.08, 14.0, 0.95), 42)),
    ("c1-0.35", *ASK1[0], "cut"), ("c1_e", *ASK1[1]),
    ("w1-0.10", *look((GX - 0.05, -0.9, 1.42), (BED[0], BED[1], 0.80), 24, "cut")), ("w1+0.6", *look((GX - 0.10, -0.1, 1.45), (BED[0], BED[1], 0.80), 24)), ("w1+1.2", *look((GX - 0.05, 0.7, 1.41), (BED[0], BED[1], 0.78), 24)), ("blank-0.25", *look((GX - 0.12, 2.0, 1.44), (BED[0], BED[1], 0.74), 24)),
    ("blank-0.25", *look((GX - 0.30, 4.55, 1.30), (BED[0] + 0.01, BED[1] + 0.02, 0.62), 30, "cut")), ("w1c-0.20", *look((GX - 0.16, 4.90, 1.28), (BED[0], BED[1] + 0.02, 0.60), 33)),
    ("w1c-0.20", *look((GX - 0.10, 4.95, 1.18), (BED[0] + 0.02, BED[1] + 0.6, 0.70), 28, "cut")), ("tree-0.55", *look((GX - 0.10, 5.00, 1.18), (CROOK[0], CROOK[1], 0.95), 28)), ("got1-0.04", *look((GX - 0.08, 5.10, 1.20), (CROOK[0], CROOK[1], 1.55), 29)),
    ("got1-0.04", *look((GX + 0.02, 5.85, 1.46), (CROOK[0], CROOK[1], 1.60), 34, "cut")), ("got1+0.30", *look((GX + 0.05, 6.45, 1.50), (CROOK[0], CROOK[1], 1.62), 36)), ("rw1", *look((GX + 0.05, 6.55, 1.50), (CROOK[0], CROOK[1], 1.62), 37)),
    ("rw1", *ASK1[1], "cut"), ("b1-0.10", *look((-0.56, 0.90, 1.43), (-0.80, 6.0, 0.76), 25)),
    ("b1-0.10", *look((-0.62, 1.20, 1.50), (-0.75, 2.3, 1.20), 27, "cut")), ("b2-0.30", *look((-0.66, 1.26, 1.48), (-0.75, 2.3, 1.22), 28)),
    ("b2-0.30", *look((-0.86, 1.30, 1.42), (-0.70, 5.0, 1.02), 27, "cut")), ("b3-0.30", *look((-0.82, 1.52, 1.42), (-0.72, 5.0, 1.04), 28)),
    ("b3-0.30", *look((-0.74, 2.46, 1.42), (-3.05, 9.6, 1.15), 34, "cut")), ("two_-0.38", *look((-0.74, 2.46, 1.42), (-3.20, 9.6, 1.15), 35)), ("two_-0.05", *look((-0.74, 2.46, 1.42), (0.00, 11.2, 1.15), 35)), ("three-0.48", *look((-0.74, 2.46, 1.42), (0.08, 11.2, 1.15), 35)), ("three-0.08", *look((-0.74, 2.47, 1.42), (-1.42, 6.9, 1.12), 35)), ("b4-0.30", *look((-0.76, 2.54, 1.42), (-1.45, 6.9, 1.12), 38)),
    ("b4-0.30", *look((-0.60, 1.18, 1.42), (-0.86, 4.7, 1.10), 26, "cut")), ("b5-0.30", *look((-0.60, 1.40, 1.42), (-0.88, 4.7, 1.12), 28)),
    ("b5-0.30", *look((-0.18, -0.75, 1.46), (0.52, 2.3, 1.14), 25, "cut")), ("v1-0.30", *look((-0.06, -0.25, 1.45), (0.56, 2.3, 1.16), 26)),
    ("v1-0.30", *look((0.12, 1.20, 1.20), (0.44, 2.2, 1.06), 42, "cut")), ("c2-0.35", *look((0.18, 1.34, 1.18), (0.42, 2.2, 1.06), 46)),
    ("c2-0.35", *ASK2[0], "cut"), ("c2_e", *ASK2[1]),
    ("w2-0.10", *look((0.16, 1.28, 1.42), (0.44, 2.2, 1.08), 35, "cut")), ("v2-0.55", *look((0.20, 1.40, 1.38), (0.44, 2.2, 1.08), 37)),
    ("v2-0.55", *look((0.52, 0.62, 1.42), (0.70, 2.9, 1.42), 28, "cut")), ("got2-0.04", *look((0.56, 0.92, 1.44), (0.70, 2.9, 1.48), 30)),
    ("got2-0.04", *look((0.62, 1.22, 1.46), (0.70, 2.85, 1.58), 32, "cut")), ("got2+0.30", *look((0.64, 1.55, 1.50), (0.70, 2.80, 1.61), 34)), ("rw2", *look((0.64, 1.60, 1.50), (0.70, 2.80, 1.61), 35)),
    ("rw2", *ASK2[1], "cut"), ("d1-0.10", *look((0.26, 0.62, 1.43), (0.64, 2.2, 1.27), 27)),
    ("d1-0.10", *look((0.52, 1.38, 1.46), (0.72, 2.2, 1.42), 42, "cut")), ("have-0.35", *look((0.56, 1.46, 1.38), (0.72, 2.2, 1.33), 46)), ("d2-0.30", *look((0.61, 1.50, 1.31), (0.716, 2.2, 1.290), 39.5)),
    ("d2-0.30", *look((-0.40, 0.55, 1.42), (-0.74, 2.6, 1.40), 29, "cut")), ("d3-0.30", *look((-0.50, 0.95, 1.44), (-0.73, 2.6, 1.46), 31)),
    ("d3-0.30", *look((0.08, 1.22, 1.22), (0.44, 2.2, 1.06), 40, "cut")), ("v3-0.35", *look((0.14, 1.32, 1.20), (0.44, 2.2, 1.06), 42)),
    ("v3-0.35", *look((0.34, 0.45, 1.42), (0.66, 2.6, 1.20), 30, "cut")), ("until-0.25", *look((0.44, 1.05, 1.44), (0.67, 2.6, 1.32), 35)),
    ("until-0.25", *look((-0.72, 2.42, 1.42), (-1.40, 10.0, 0.95), 23, "cut")), ("end+0.1", *look((-0.78, 2.56, 1.42), (-1.30, 10.0, 1.05), 25)),
]

EP = dict(
    cap_y=[("4.29", "8.50", 300), ("91.0", "92.75", 1600)],                # never over the line on the note that matters
    slug="crying", look="ridge", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    black=[("blink+0.06", "blink+0.26"), ("got1+1.60", "rw1"), ("got2+1.60", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.75", "rw2")],
    choices=[dict(id="c1", title="THE BABY KEEPS CRYING", a="GO AND LOOK", b="SHUT THE WINDOW", wrong="a", rewind="rw1", again="b1-0.15"),
             dict(id="c2", title="IT'S GRANDMA'S VOICE", a="OPEN THE DOOR", b="DON'T ANSWER", wrong="a", rewind="rw2", again="d1-0.15")],
    pairs=[("gran", "lantern")], sheets=((), (0, 0, 0)), trunks=(),
    mix=[
        ("hollow_night", "0", "a2-0.25", 0.22, dict(fade=0.05, fadein=0.02)), ("baby_woods", "0.0", "a2-0.1", 0.34, dict(loop=False, fade=0.4, fadein=0.01, start=0.2)),
        ("night_plains", "a2-0.25", "got1+1.62", 0.15, dict(fade=0.05, fadein=0.05)),
        ("porch_steps", "a3-0.2", "just-0.2", 0.16, dict(loop=False, fade=0.4, fadein=0.02)), ("curtain_wind", "a4-0.30", "c1", 0.20, dict(loop=False, fade=0.3, fadein=0.05)),
        ("baby_woods", "a4_e+0.15", "a5+1.2", 0.42, dict(loop=False, fade=0.5, fadein=0.01, lp=2600)), ("baby_woods", "cold+0.1", "c1+4.6", 0.30, dict(loop=False, fade=0.6, fadein=0.01, lp=3000)),
        ("walk_leaves", "w1-0.10", "blank-0.1", 0.42, dict(loop=False, fade=0.2, fadein=0.02)), ("baby_woods", "w1+0.2", "empty-0.05", 0.34, dict(loop=False, fade=0.25, fadein=0.02, lp=4200)),
        ("wool_coat", "empty-0.1", "w1c", 0.42, dict(loop=False, fade=0.3, fadein=0.02)), ("trunk_creak", "tree-0.4", "got1", 0.50, dict(loop=False, fade=0.1, fadein=0.02)),
        ("tree_cry", "got1-0.05", "got1+1.62", 0.75, dict(loop=False, fade=0.05, fadein=0.004)),
        ("night_plains", "rw1", "stops-0.05", 0.15, dict(fade=0.06, fadein=0.05)), ("baby_woods", "rw1+0.1", "stops-0.05", 0.34, dict(loop=False, fade=0.04, fadein=0.05, lp=3200)),
        ("sash_down", "b1+0.40", "b2", 0.62, dict(loop=False, fade=0.2, fadein=0.004)), ("ward_quiet", "stops", "d3-0.3", 0.16, dict(fade=0.4, fadein=0.4)),
        ("trunk_creak", "three-0.25", "b4", 0.34, dict(loop=False, fade=0.3, fadein=0.02)), ("tree_step", "blink+0.06", "b5-0.2", 0.70, dict(loop=False, fade=0.3, fadein=0.003)),
        ("tree_step", "b5-0.05", "b5+1.9", 0.55, dict(loop=False, fade=0.3, fadein=0.003)), ("bone_knock", "b5_e+0.30", "v1", 0.75, dict(loop=False, fade=0.2, fadein=0.002)),
        ("latch_shut", "honey+0.20", "honey+1.1", 0.26, dict(loop=False, fade=0.3, fadein=0.01)), ("latch_shut", "let+0.20", "let+1.1", 0.30, dict(loop=False, fade=0.3, fadein=0.01)),
        ("kitchen_clock", "b6-0.2", "c2_e", 0.18, dict(fade=0.1, fadein=0.3)),
        ("latch_open", "open-0.15", "v2-0.6", 0.50, dict(loop=False, fade=0.2, fadein=0.01)), ("trunk_creak", "v2-0.55", "got2", 0.46, dict(loop=False, fade=0.05, fadein=0.02)),
        ("tree_cry", "got2-0.05", "got2+1.62", 0.80, dict(loop=False, fade=0.05, fadein=0.004)),
        ("kitchen_clock", "rw2", "d2+1.0", 0.18, dict(fade=0.4, fadein=0.05)), ("twig_glass", "d2+0.1", "d3-0.2", 0.44, dict(loop=False, fade=0.4, fadein=0.05)),
        ("dawn", "d3-0.30", "until+1.2", 0.24, dict(fade=0.8, fadein=0.4)), ("key_lock", "turns-0.05", "v3-0.4", 0.55, dict(loop=False, fade=0.2, fadein=0.005)), ("home_door", "turns+0.72", "v3+0.6", 0.34, dict(loop=False, fade=0.3, fadein=0.02)),
        ("trunk_creak", "end-1.05", "end", 0.40, dict(loop=False, fade=0.05, fadein=0.05)), ("baby_woods", "end-0.70", "end", 0.40, dict(loop=False, fade=0.02, fadein=0.05)),
    ],
    sound=dict(drone=[(0, 0.46), ("a3", 0.34), ("a4", 0.50), ("c1", 0.62), ("got1", 0.80), ("b1", 0.45), ("three", 0.66), ("b5", 0.62), ("c2", 0.66), ("got2", 0.85), ("d1", 0.50), ("d2", 0.58), ("d3", 0.24), ("until", 0.40), ("end", 0.62)], booms=[("got1-0.04", 0.9), ("three", 0.7), ("blink+0.2", 0.6), ("got2-0.04", 1.0), ("trees2+0.3", 0.6)],
               heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[]),
    say=[
        dict(id="a1", text="If you hear a baby crying in these woods... no, you didn't.", pre=0.45, post=0.55),
        dict(id="a2", text="That's Grandma's first rule. It's nailed to the door.", post=0.55),
        dict(id="a3", text="She's sitting up with a sick neighbor tonight. So it's just you... and the two trees in her yard.", post=0.6, marks={"just": "So", "two": "two"}),
        dict(id="a4", text="And at midnight, you hear it.", post=1.9),
        dict(id="a5", text="It's so close. And it sounds so cold.", post=0.7, marks={"cold": "cold"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="What if it's real? So you go. And you find a cradle, rocking all by itself.", pre=0.1, post=0.5, marks={"go": "So", "blank": "And"}),
        dict(id="w1b", text="But there's nobody in it.", post=0.7, marks={"empty": "nobody"}),
        dict(id="w1c", text="And the crying... is coming from the tree.", post=0.6, marks={"tree": "tree"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="So you shut the window. And the crying stops. Right away.", pre=1.7, post=0.5, marks={"stops": "stops"}),
        dict(id="b2", text="Like it saw you do it.", post=0.7),
        dict(id="b3", text="So you count the trees. One... Two... Three.", post=0.9, marks={"one": "One", "two_": "Two", "three": "Three"}),
        dict(id="b4", text="You blink. And it's closer.", post=1.0, marks={"blink": "blink", "closer": "closer"}),
        dict(id="b5", text="And now it's on the porch.", post=2.2),
        dict(id="v1", text="Honey? It's Grandma. I'm so cold. Let me in.", voice="notgran", post=0.5, marks={"honey": "Honey", "let": "Let"}),
        dict(id="b6", text="And it sounds exactly like her.", post=0.5),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="So you open the door.", pre=0.1, post=0.95, marks={"open": "open"}),
        dict(id="v2", text="There's my baby.", voice="notgran", post=0.35),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="But there's one more line on that note. I have my key.", pre=1.7, post=0.8, marks={"have": "I"}),
        dict(id="d2", text="So you don't answer. All night long.", post=1.1, marks={"night": "All"}),
        dict(id="d3", text="And in the morning, a key turns in the lock.", post=0.9, marks={"turns": "turns"}),
        dict(id="v3", text="Morning, sugar. Did you sleep all right?", voice="gran", post=0.5),
        dict(id="d4", text="You've never been so happy to see her. Until you count the trees.", post=1.7, marks={"until": "Until", "trees2": "trees"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

"""Nightmare Minutes EP119, decision video: every echo comes back a little late, mine comes early. No gore, nobody is hurt.
Rule for the pictures: LILAC belongs only to the echo: to the rings in which it travels."""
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


SHOTS = (("0", "a1-0.10", "help"), ("a1-0.10", "yet1-0.55", "thatwas"), ("yet1-0.55", "b1-0.15", "yet"),
         ("b1-0.15", "late1-0.55", "valley"), ("late1-0.55", "early1-0.50", "late"), ("early1-0.50", "b2-0.15", "early"),
         ("b2-0.15", "mountain1-0.30", "summer"), ("mountain1-0.30", "b3-0.15", "hello"), ("b3-0.15", "ten1-0.75", "winter"), ("ten1-0.75", "b4-0.15", "ten"),
         ("b4-0.15", "never1-0.50", "knows"), ("never1-0.50", "o1-0.20", "never"),
         ("o1-0.20", "watch1-0.65", "called"), ("watch1-0.65", "what1-0.60", "watch"), ("what1-0.60", "c1-0.26", "what"), ("c1-0.26", "w1-0.10", "ask1"),
         ("w1-0.10", "twice1-0.45", "scarf"), ("twice1-0.45", "w2-0.15", "twice"), ("w2-0.15", "couldnt1-0.45", "later"), ("couldnt1-0.45", "got1-0.10", "couldnt"), ("got1-0.10", "rw1", "got1"), ("rw1", "e1-0.10", "ask1b"),
         ("e1-0.10", "only1-0.30", "ask"), ("only1-0.30", "e2-0.20", "only"), ("e2-0.20", "where1-0.80", "promise"), ("where1-0.80", "e3-0.15", "where"), ("e3-0.15", "bridge2-0.40", "mountain"), ("bridge2-0.40", "f1-0.15", "points"),
         ("f1-0.15", "fine1-0.55", "run"), ("fine1-0.55", "f2-0.15", "fine"), ("f2-0.15", "heard1-0.30", "sister"), ("heard1-0.30", "running1-0.75", "heard"), ("running1-0.75", "f3-0.10", "running"), ("f3-0.10", "f4-0.25", "onto"),
         ("f4-0.25", "c2-0.26", "breath"), ("c2-0.26", "s1-0.10", "ask2"),
         ("s1-0.10", "w3-0.15", "shout"), ("w3-0.15", "got2-0.10", "exactly"), ("got2-0.10", "rw2", "got2"), ("rw2", "s2-0.10", "ask2b"),
         ("s2-0.10", "g1-0.10", "gohome"), ("g1-0.10", "already1-0.45", "empty"), ("already1-0.45", "g2-0.20", "already"),
         ("g2-0.20", "shouting1-1.10", "cereal"), ("shouting1-1.10", "weird1-0.90", "said"), ("weird1-0.90", "h1-0.15", "weird"),
         ("h1-0.15", "iheard1-0.55", "alone"), ("iheard1-0.55", "h2-0.20", "iheard"), ("h2-0.20", "night1-0.30", "day"), ("night1-0.30", "x3-0.35", "night"), ("x3-0.35", "i1-0.12", "who"), ("i1-0.12", "end", "havent"))
STZ, BX, BY, BZ, BL = 0.40, 62.0, -6.0, 1.10, 7.3               # as in alm
RX, RY, RZ = 104.0, -20.0, 2.42                                 # the middle of the floor of our room
MOUTH = (9.0, 353.0, 54.3)                                      # the mountain's mouth
HOLE = 1.2185                                                   # where my foot goes through the old bridge
HOLE2 = -1.218                                                   # and where hers does
NEAR = (53.35, -6.0)                                            # where I stand at the old bridge
A1 = ((0.42, -2.45, 2.02), (-1.6, 57.7, 4.0), 34)               # over my shoulder, the mountain's mouth, while we think
A2 = ((51.70, -6.44, 2.55), (61.2, -5.98, 0.86), 44)            # over my shoulder, my sister on the old bridge
IN = ("cereal", "said", "weird", "night", "who", "havent")


def shot(T, t):
    for a, b, k in SHOTS:
        if t < T(b) or k == SHOTS[-1][2]:
            return k, T(a), T(b)


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="myecho"))
    R = lambda x, y, z: (RX + x, RY + y, RZ + z)    # noqa: E731
    A = dict(
        help=[("0", (0.32, -2.35, 1.98), (-1.6, 57.7, 3.6), 34), ("1", (0.28, -2.05, 1.94), (-1.4, 57.7, 4.2), 37)],
        thatwas=[("0", (0.55, 1.95, 1.62), (0.02, 0.0, 1.50), 38), ("1", (0.48, 1.72, 1.61), (0.02, 0.0, 1.51), 41)],
        yet=[("0", (-0.62, 1.55, 1.58), (0.0, 0.0, 1.50), 40), ("1", (-0.50, 1.30, 1.58), (0.0, 0.0, 1.52), 44)],
        valley=[("0", (-1.0, -6.6, 2.75), (1.5, 60.0, -2.5), 24), ("1", (-0.85, -5.9, 2.60), (1.7, 60.0, -1.5), 25)],
        late=[("0", (0.34, -2.15, 1.74), (-1.6, 57.7, 1.6), 34), ("1", (0.32, -2.05, 1.72), (-1.6, 57.7, 1.9), 35)],
        early=[("0", (0.42, -2.35, 1.98), (-1.6, 57.7, 3.2), 34), ("1", (0.38, -2.15, 1.96), (-1.4, 57.7, 3.6), 36)],
        summer=[("0", (1.95, 2.9, 1.10), (0.0, 0.0, 1.02), 29), ("1", (1.55, 2.35, 1.28), (0.0, 0.0, 1.22), 31)],
        hello=[("0", (2.15, 1.75, 1.55), (0.0, 0.42, 1.46), 30), ("1", (1.95, 1.60, 1.55), (0.0, 0.36, 1.48), 31)],
        winter=[("0", (1.7, 2.6, 1.30), (0.0, 0.0, 1.12), 30), ("1", (1.45, 2.2, 1.36), (0.0, 0.0, 1.22), 32)],
        ten=[("0", (0.02, 0.27, 1.485), (0.02, 0.612, 1.250), 36), ("1", (0.02, 0.29, 1.470), (0.02, 0.612, 1.250), 37)],
        knows=[("0", (1.6, 3.0, 2.2), (MOUTH[0], MOUTH[1], MOUTH[2] - 4), 40), ("1", (1.9, 6.0, 2.6), MOUTH, 105)],
        never=[("0", (4.2, -0.70, 1.40), (0.0, -1.02, 1.02), 29), ("1", (4.0, -0.70, 1.40), (0.0, -1.02, 1.02), 29)],
        called=[("0", (-0.95, 2.35, 1.30), (0.02, 0.0, 1.40), 33), ("1", (-0.78, 1.95, 1.38), (0.02, 0.0, 1.46), 37)],
        watch=[("0", (0.05, 0.06, 1.74), (0.02, 0.36, 1.250), 50), ("1", (0.03, 0.12, 1.66), (0.02, 0.36, 1.252), 58)],
        what=[("0", (1.05, 1.95, 1.60), (0.0, 0.0, 1.48), 40), ("1", (0.90, 1.70, 1.60), (0.0, 0.0, 1.50), 44)],
        ask1=[("0", *A1), ("1", *A1)], ask1b=[("0", *A1), ("1", *A1)],
        scarf=[("0", (0.55, 1.95, 1.60), (0.0, 0.0, 1.44), 36), ("1", (0.45, 1.65, 1.60), (0.0, 0.0, 1.47), 40)],
        twice=[("0", (-0.40, 1.35, 1.60), (0.0, 0.0, 1.55), 42), ("1", (-0.30, 1.12, 1.60), (0.0, 0.0, 1.57), 46)],
        later=[("0", (BX + HOLE + 0.95, BY - 3.05, 0.10), (BX + HOLE, BY, 0.30), 28), ("1", (BX + HOLE + 0.75, BY - 2.65, 0.16), (BX + HOLE, BY, 0.36), 29)],
        couldnt=[("0", (BX + HOLE + 1.22, BY - 0.40, 0.98), (BX + HOLE, BY, 0.72), 38), ("1", (BX + HOLE + 1.00, BY - 0.34, 0.92), (BX + HOLE, BY, 0.74), 42)],
        got1=[("0", (55.2, -15.6, 4.6), (63.4, -5.6, 0.45), 48), ("0.75", (53.0, -18.0, 6.4), (63.5, -5.4, 0.30), 44), ("1", (53.0, -18.0, 6.4), (63.5, -5.4, 0.30), 44)],
        ask=[("0", (0.95, 2.05, 1.52), (0.0, 0.0, 1.46), 37), ("1", (0.85, 1.85, 1.53), (0.0, 0.0, 1.47), 39)],
        only=[("0", (0.40, -2.05, 1.90), (-1.4, 57.7, 1.6), 36), ("1", (0.36, -1.85, 1.86), (-1.3, 57.7, 2.0), 39)],
        promise=[("0", (-0.80, 2.45, 1.38), (0.0, 0.0, 1.30), 34), ("1", (-0.66, 2.05, 1.42), (0.0, 0.0, 1.36), 37)],
        where=[("0", (-0.52, -2.00, 0.78), (-0.35, 5.0, 2.60), 25), ("1", (-0.46, -1.80, 0.80), (-0.35, 5.0, 2.66), 26)],
        mountain=[("0", (1.6, 3.0, 2.2), (MOUTH[0], MOUTH[1], MOUTH[2] - 6), 58), ("1", (1.8, 5.0, 2.4), (MOUTH[0], MOUTH[1], MOUTH[2] - 2), 74)],
        points=[("0", (-1.35, 1.85, 1.62), (0.06, 0.0, 1.44), 36), ("1", (-1.20, 1.70, 1.62), (0.10, 0.0, 1.45), 37)],
        run=[("0", (29.6, -6.8, 1.50), (26.3, -8.7, 1.22), 38), ("1", (34.4, -6.2, 1.30), (31.1, -8.1, 0.92), 38)],
        fine=[("0", (50.3, -6.66, 2.98), (61.2, -5.98, 0.72), 37), ("1", (51.2, -6.52, 2.72), (61.2, -5.98, 0.72), 41)],
        sister=[("0", (55.3, -6.40, 2.34), (76.3, -7.45, 1.62), 105), ("1", (55.3, -6.40, 2.34), (74.2, -7.05, 1.66), 112)],
        heard=[("0", (97.3, -17.3, 3.62), (100.4, -19.2, 3.05), 30), ("1", (97.7, -17.55, 3.55), (100.4, -19.2, 3.08), 32)],
        running=[("0", (89.6, -13.6, 2.95), (92.6, -16.3, 2.72), 42), ("1", (83.0, -10.2, 2.05), (86.1, -12.9, 1.92), 42)],
        onto=[("0", (BX + BL - 1.95, BY - 0.16, 1.62), (BX + BL + 0.45, BY, 1.52), 28), ("1", (BX + BL - 2.95, BY - 0.16, 1.40), (BX + BL - 0.45, BY, 1.36), 28)],
        breath=[("0", (55.35, -5.62, 2.40), (53.35, -6.0, 2.17), 38), ("1", (55.00, -5.70, 2.38), (53.35, -6.0, 2.20), 42)],
        ask2=[("0", *A2), ("1", *A2)], ask2b=[("0", *A2), ("1", *A2)],
        shout=[("0", (55.1, -5.74, 2.34), (53.35, -6.0, 2.16), 39), ("1", (54.9, -5.78, 2.33), (53.35, -6.0, 2.17), 41)],
        exactly=[("0", (97.3, -17.3, 3.62), (100.4, -19.2, 3.05), 30), ("1", (97.7, -17.55, 3.55), (100.3, -19.1, 3.05), 32)],
        got2=[("0", (BX + HOLE2 - 1.25, BY - 2.15, 0.46), (BX + HOLE2, BY, 0.20), 29), ("0.75", (BX + HOLE2 - 1.10, BY - 1.90, 0.48), (BX + HOLE2, BY, 0.20), 30), ("1", (BX + HOLE2 - 1.10, BY - 1.90, 0.48), (BX + HOLE2, BY, 0.20), 30)],
        gohome=[("0", (55.35, -6.35, 2.28), (53.35, -6.0, 2.10), 35), ("1", (55.15, -6.32, 2.28), (53.35, -6.0, 2.11), 36)],
        empty=[("0", *A2), ("1", (51.86, -6.44, 2.53), (61.2, -5.98, 0.88), 45)],
        already=[("0", (97.3, -17.3, 3.62), (100.4, -19.2, 3.05), 30), ("1", (96.6, -16.9, 3.75), (100.4, -19.2, 3.10), 29)],
        cereal=[("0", R(-0.95, -1.05, 1.34), R(0.34, 0.75, 0.92), 28), ("1", R(-0.80, -0.90, 1.30), R(0.36, 0.75, 0.92), 30)],
        said=[("0", R(0.10, -0.62, 1.14), R(0.45, 0.80, 0.90), 34), ("1", R(0.16, -0.48, 1.12), R(0.45, 0.80, 0.91), 36)],
        weird=[("0", R(0.62, -0.42, 1.10), R(0.44, 0.80, 0.90), 36), ("1", R(0.58, -0.34, 1.10), R(0.44, 0.80, 0.91), 38)],
        alone=[("0", (-0.55, -4.6, 2.30), (1.6, 30.0, 2.0), 28), ("1", (-0.48, -4.1, 2.20), (1.6, 30.0, 2.4), 29)],
        iheard=[("0", (0.72, 1.80, 1.60), (0.0, 0.0, 1.52), 40), ("1", (0.60, 1.52, 1.60), (0.0, 0.0, 1.54), 44)],
        day=[("0", (-1.1, -7.4, 3.5), (2.2, 60.0, -1.5), 26), ("1", (-0.95, -6.7, 3.3), (2.2, 60.0, -0.5), 27)],
        night=[("0", R(0.30, -1.55, 1.48), R(0.0, 2.0, 1.22), 26), ("1", R(0.24, -1.20, 1.46), R(0.0, 2.0, 1.24), 28)],
        who=[("0", R(-0.16, 2.95, 1.44), R(0.05, 1.0, 1.20), 31), ("1", R(-0.14, 2.80, 1.43), R(0.05, 1.0, 1.21), 33)],
        havent=[("0", R(-0.14, 2.80, 1.43), R(0.05, 1.0, 1.21), 33), ("1", R(-0.10, 2.45, 1.40), R(0.08, 1.0, 1.22), 35)],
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
    import alm as M
    import drizzle as DZ
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 2600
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
    st.make = dict(ld=lambda: M.Land(m), br=lambda: M.OldBridge(m), rg=lambda: M.Rings(m, 16), me=lambda: M.me_(m), si=lambda: M.sis_(m), ni=lambda: M.night_(m), ar=lambda: M.arm_(m, "ar119", 1), al=lambda: M.arm_(m, "al119", -1),
                   wt=lambda: M.Watch(m), pg=lambda: M.Page(m), rm=lambda: M.Room(m), sp=lambda: M.spoon_(m), pc=lambda: DZ.pencil_(dict(m, dz_ink=m["al_dark"], dz_boati=m["al_raw"], dz_boat=m["al_teal"]), "pc119"), go=lambda: M.GT.Goat(m), fl=lambda: M.BA.Flocks("al_fl", 260, m["al_milk"], 0.013, 7))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(5)]
    for q in st.area:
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


WARM, PALE, COOL, SKY = (1.0, 0.74, 0.46), (1.0, 0.93, 0.82), (0.66, 0.77, 1.0), (0.84, 0.92, 1.0)
def animate(st, f):
    import birch as BI
    import numpy as np
    import alm as M
    from mathutils import Matrix, Vector as V3
    PI, S, C, G2 = math.pi, math.sin, math.cos, math.pi / 2
    tr, rot, B, TG, FAR = Matrix.Translation, Matrix.Rotation, M.B, M.TG, M.FAR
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
        for o in st.got["rm"].kobs:                             # her bowl stands near enough to eat from
            if o.name.startswith(("al_b0", "al_b1", "al_fls")) and not o.name.endswith("_one"):
                o.location.y = 0.115
        calm()
    if not hasattr(st, "says"):
        st.says = {k: BI.words(EP["slug"], (k,)) for k in ("s1", "s2")}
    g = st.got
    ld, br, rg, me, si, ni, ar, al, wt, pg, rm, sp, go, fl, pc = (g[k] for k in ("ld", "br", "rg", "me", "si", "ni", "ar", "al", "wt", "pg", "rm", "sp", "go", "fl", "pc"))
    # ---- everything away
    for q in (me, si, ni):
        q.hide()
    rg.hide(), ar.place(), al.place(), wt.set(), pg.set(), fl.set()
    sp.matrix_world = pc.matrix_world = FAR
    go.pose(FAR)
    inside = w in IN
    season = "summer" if w in ("summer", "hello") else "winter" if w in ("winter", "ten") else "spring"
    ld.set(True, season, house=not inside)
    rm.set(inside, "night" if w in ("night", "who", "havent") else "kitchen")
    br.set(t, 0.030)
    si.ring(w not in ("valley", "late", "heard", "exactly"))
    M.show(me.snow, w == "winter")
    me.scarf(2 if w in ("twice", "later", "couldnt", "got1") else 1 if season != "summer" else 0)
    for q in st.area:
        q.data.energy = 0.0
    m["_ring"].default_value, m["_lit"].default_value = 1.0, 0.0
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.3) - 1.7) / 0.085)    # noqa: E731
    mix = lambda a, b, k: a + (b - a) * k    # noqa: E731
    mix3 = lambda a, b, k: tuple(mix(p, q, k) for p, q in zip(a, b))    # noqa: E731
    X4 = lambda k: Matrix.Scale(k, 4)    # noqa: E731

    # ---- light
    MORN = ((0.46, 0.62, 0.80), (0.10, 0.26, 0.58), 4.2, (1.0, 0.93, 0.82), 0.12, 0.95, (0.44, 0.55, 0.68))
    SUMR = ((0.50, 0.68, 0.80), (0.08, 0.28, 0.64), 5.0, (1.0, 0.90, 0.72), 0.10, 0.95, (0.48, 0.60, 0.68))
    WINT = ((0.62, 0.66, 0.72), (0.40, 0.47, 0.56), 1.5, (0.92, 0.95, 1.0), 0.20, 0.70, (0.60, 0.64, 0.70))
    EVE = ((0.92, 0.56, 0.32), (0.20, 0.24, 0.42), 2.6, (1.0, 0.62, 0.36), 0.40, 0.80, (0.56, 0.42, 0.38))
    NITE = ((0.050, 0.075, 0.130), (0.010, 0.016, 0.040), 1.6, (0.55, 0.68, 1.0), 0.95, 1.60, (0.045, 0.066, 0.110))

    def light(a, d=(0.55, 0.38, -0.62), x=0.0, big=0.02):
        lo, hi, s_, col, ex, am, fog = a
        st.sky(lo, hi, 1.0)
        if st.__dict__.get("fog") != fog:
            st.fog = fog
            BI.mist(fog)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = s_, col, big
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        sc.view_settings.exposure, st.amb.default_value = ex + x, am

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
    SHOUT = both(((-0.172, -0.262, 1.258), (0.20, -0.34, 0.92), (0.92, 0.38, -0.06)))
    READY = both(((-0.215, -0.290, 1.060), (0.30, -0.52, 0.80), (0.86, 0.30, -0.10)))
    HUSH = (((-0.118, -0.212, 1.330), (0.97, -0.02, 0.16), (0.04, 0.98, 0.02)), ((0.128, -0.236, 1.352), (-0.97, -0.02, 0.10), (-0.04, 0.98, 0.02)))
    SHRUG = both(((-0.330, -0.210, 1.130), (-0.75, -0.55, 0.30), (0.15, 0.30, 0.94)))
    FLY = both(((-0.400, -0.120, 1.150), (-0.82, -0.36, 0.34), (0.05, -0.35, -0.90)))
    HOLD = both(((-0.362, -0.105, 1.042), (0.06, -0.90, -0.34), (0.42, -0.26, -0.86)))    # on her swimming ring
    HEART = ((-0.085, -0.268, 1.060), (0.78, -0.02, 0.52), (0.05, 0.98, -0.02))
    EAR = ((-0.205, -0.050, 1.335), (0.10, 0.06, 0.98), (0.25, -0.95, 0.02))

    def kid(p, x, y, turn=0.0, z=0.0, hands=HANG, signs=("rest", "rest"), how="stand", face=None, lean=0.0, blinks=0.0, **kw):
        for h, q in zip(p.g.hands, signs):
            h.sign(*(q if isinstance(q, tuple) else (q,)))
        kw.setdefault("hint", (0.55, 0.35, -0.60))
        X = tr((x, y, z + (p.off if how == "sit" else 0.0))) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ X4(p.k)
        kw["hands"] = own(hands(X) if callable(hands) else hands)(X)
        fc = dict(lids=1 - blink(blinks), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(face or {})
        getattr(p, how)(x, y, turn, z=z, face=fc, lean=lean, **kw)
        if p is si:
            p.hang()
        return X

    def run_(p, x, y, dx, dy, d, z, face=None, ring=False, lean=0.15, bob=0.030, **kw):
        """Somebody runs along (dx, dy); d: metres run so far."""
        ph = S(d / 0.31 * G2)
        hd = HOLD if ring else tuple(((sd * 0.225, -0.10 - 0.15 * ph * sd, 0.98 + 0.10 * ph * sd), (sd * -0.10, -0.62, 0.62), (sd * -0.95, 0.10, -0.12)) for sd in (-1, 1))
        kid(p, x, y, face_(dx, dy), z + bob * abs(C(d / 0.31 * G2)), hands=hd, signs=("hang", "hang") if ring else ("fist", "fist"), step=d, lean=lean, face=face, hint=(0.85, 0.30, -0.35) if ring else (0.18, 0.80, -0.55), **kw)

    def onwrist(H, k=1.0, back=0.034, up=0.022, **kw):
        """The watch round the wrist whose hand's matrix is H."""
        X, Z = H.to_3x3().normalized() @ V3((0, 0, 1)), H.to_3x3().normalized() @ V3((0, 1, 0))
        Y = Z.cross(X)
        R = Matrix((X, Y, Z)).transposed().to_4x4()
        wt.set(tr(V3(H.translation) - X * back + Z * up * k) @ R @ X4(k), **kw)

    way = lambda x: float(np.interp(x, [p[0] for p in M.PATH], [p[1] for p in M.PATH]))    # noqa: E731  (the path's y)
    says = lambda k: min(1.0, 1.15 * BI.talk(st.says[k], t))    # noqa: E731
    ME = lambda **kw: kid(me, 0.0, 0.0, PI, STZ, **kw)    # noqa: E731  (me on the stone, my face to the mountain)
    EARS = V3((0.0, 0.0, 1.52))
    CV = M.CAVE

    def past(at, a, n=3, q=None, first=0, k=0.85):
        """The echo goes by close to us: rings come from the mountain's side, close round a head and are gone."""
        q = V3(q or EARS)
        d = (CV - q).normalized()
        rg.fly(t, q + d * 7.5 + V3((0.12, 0, 0.35)), q, at, n, 0.13, 0.46, r0=2.2, r1=a, k=k, past=1.62, first=first, w=0.050, wave=0.022)

    def far(at, n=6, q=None, k=0.95, first=0, r1=1.1):
        rg.fly(t, CV, V3(q or EARS), at, n, 0.13, 0.95, r0=20.0, r1=r1, k=k, first=first, wave=0.028)

    hero, wide = (0, 0, 1.55), 1.0
    KEYH = V3((0, 0, 1.52))
    # ================================================================ it calls for help
    if w == "help":
        light(MORN)
        k = ease(t, 0.55, 0.95)
        ME(hands=mixh(HANG, READY, 0.25 * k), nod=-0.06 + 0.05 * k, lean=-0.05 * k, step=0.0)
        far(-0.55, 9)
        hero, wide = (0.0, 60.0, 5.0), 2.5
    elif w == "thatwas":
        light(MORN)
        s_ = ease(t, T("echo1") + 0.05, T("echo1") + 0.55)
        ME(face=dict(lids=1.0 - blink(-0.4), smile=-0.06, gaze=(0.35 * S(1.6 * t), 0.10)), head=0.18 * S(1.1 * t), nod=-0.02, hands=mixh(HANG, READY, 0.10 * s_))
        past(t0 - 0.12, 0.62, 5)
        key(0, KEYH, 15, 0.55, 0.5)
    elif w == "yet":
        light(MORN)
        k = ease(t, T("yet1") - 0.42, T("yet1") - 0.08)
        ME(hands=mixh(READY, HUSH, k), signs=(("rest", "hang", k), ("rest", "hang", k)), face=dict(lids=1.0 - blink(0.6), jaw=0.0, smile=-0.05, gaze=(-0.25 + 0.5 * ease(t, t1 - 0.65, t1 - 0.45), 0.02)), hint=(0.70, 0.10, -0.70), nod=0.04 * k)
        key(0, KEYH, 15, -0.55, 0.5)
    # ================================================================ our valley
    elif w == "valley":
        light(MORN)
        kid(me, -0.32, 0.0, PI, STZ, step=0.0, head=-0.10)
        kid(si, 0.40, 0.10, PI, STZ, head=0.12 + 0.06 * S(1.2 * t))
        hero, wide = (0.0, 30.0, 0.0), 3.5
    elif w == "late":
        light(MORN)
        a = T("late1") - 0.46                                   # she shouts, and it comes back a second later
        k, o = ease(t, t0 - 0.30, t0 + 0.02), ease(t, a, a + 0.08) * (1 - ease(t, a + 0.42, a + 0.55))
        d_ = ease(t, a + 0.60, a + 0.90)
        kid(si, 0.02, 0.10, PI, STZ, hands=mixh(mixh(READY, SHOUT, k), HANG, 0.75 * d_), signs=("hang", "hang"), lean=-0.05 + 0.13 * o - 0.10 * ease(t, a + 1.0, a + 1.15), nod=-0.12, face=dict(jaw=0.9 * o))
        far(a + 0.10, 4)
        hero, wide = (0.0, 60.0, 5.0), 2.5
    elif w == "early":
        light(MORN)
        a = t0 + 0.05
        k = ease(t, t0 - 0.1, t0 + 0.45) * (1 - ease(t, t0 + 1.02, t0 + 1.30))
        ME(hands=mixh(HANG, SHOUT, 0.92 * k), signs=("hang", "hang"), nod=-0.12 * k, lean=-0.06 * k + 0.02)
        far(a, 5)
        hero, wide = (0.0, 60.0, 5.0), 2.5
    # ================================================================ how it began
    elif w == "summer":
        light(SUMR, d=(0.62, -0.20, -0.76))
        k = ease(t, T("breath1") - 0.55, T("breath1") + 0.30)
        ME(hands=mixh(HANG, READY, k), nod=-0.16 * k, lean=-0.09 * k, face=dict(jaw=0.35 * k * (1 - ease(t, T("breath1") + 0.30, T("breath1") + 0.55)), smile=0.45 * (1 - k) + 0.12, lids=1.0 - 0.25 * k - blink(0.2)))
        key(0, KEYH, 16, 0.5, 0.5)
        hero = (0, -0.05, 1.50)
    elif w == "hello":
        light(SUMR, d=(-0.55, -0.42, -0.72))
        a = T("hello1") + 0.03
        k, b = ease(t, a - 0.02, a + 0.10), ease(t, a + 0.75, a + 1.05)
        ME(hands=mixh(mixh(READY, SHOUT, 1 - k), mixh(HANG, READY, 0.45), k * 0.9), signs=("hang", "hang"), lean=-0.04 - 0.17 * k * (1 - 0.6 * ease(t, a + 0.2, a + 0.7)), nod=-0.10 + 0.12 * k,
           face=dict(jaw=0.55 * k * (1 - 0.5 * b), smile=0.10, lids=1.0, gaze=(0.0, 0.1)))
        rg.fly(t, (0.05, 7.4, 2.30), (0.0, 0.0, 1.52), a - 0.40, 6, 0.12, 0.42, r0=1.35, r1=0.52, k=0.95, past=1.55, w=0.055, wave=0.022)
        key(0, (0.0, 0.0, 1.5), 15, 0.75, 0.4, 1.7)
        hero, wide = (0, 0.05, 1.50), 1.6
    elif w == "winter":
        light(WINT, d=(0.30, -0.30, -0.90))
        a = T("winter1") + 0.02
        k = ease(t, T("minute1") - 0.62, T("minute1") - 0.18) * (1 - ease(t, t1 - 0.55, t1 - 0.25))
        o = ease(t, t1 - 0.36, t1 - 0.28) * (1 - ease(t, t1 - 0.12, t1 - 0.02))
        LOOK = ((-0.262, -0.03, 0.800), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)), ((0.115, -0.300, 1.085), (-0.96, -0.14, 0.14), (0.06, 0.10, -0.99))
        ME(hands=mixh(HANG, LOOK, k), signs=("rest", ("rest", "fist", 0.6 * k)), hint=(0.60, 0.25, -0.55), nod=0.26 * k - 0.05, head=-0.04, face=dict(jaw=0.42 * o, smile=-0.05, lids=mix(0.86, 0.72, k) * (1 - blink(0.9)), gaze=(0.10 * k, -0.30 * k)))
        onwrist(me.g.hands[1].root.matrix_world, 1.75, 0.050, 0.020, minute=mix(20, 21, e_), second=(60 * e_) % 60)
        past(a - 0.45, 0.60, 4)
        r = np.random.default_rng(3)
        P = np.stack([r.uniform(-2.2, 2.2, 260), r.uniform(-1.6, 2.3, 260), r.uniform(0, 3.4, 260)], -1)
        P[:, 2] = (P[:, 2] - 0.55 * t * r.uniform(0.7, 1.2, 260)) % 3.4
        P[:, 0] += 0.10 * np.sin(1.3 * t + P[:, 2] * 3)
        fl.set(P)
        key(0, KEYH, 13, 0.5, 0.5)
    elif w == "ten":
        light(WINT, d=(0.30, 0.30, -0.90))
        X = tr((0.02, 0.600, 1.275)) @ rot(-0.60, 4, "X")
        pg.set(X, 3)
        u = 0.170 + 0.610 * ease(t, t0 - 0.15, t1 - 0.42)       # what is not written yet lies under a strip of empty page
        q = pg.p[2]
        q.hide_render = q.hide_viewport = False
        W2, H2, v1 = 0.150, 0.205, 0.165
        c = ((u, 0.0), (1.0, 0.0), (u, v1), (1.0, v1))
        for v, (a, b) in zip(q.data.vertices, c):
            v.co = ((a - 0.5) * W2, -0.0003, (b - 0.5) * H2)
        for lp in q.data.loops:
            q.data.uv_layers.active.data[lp.index].uv = c[lp.vertex_index]
        q.data.update()
        P_ = X @ V3(((u - 0.5) * W2, -0.0010, (0.118 - 0.5 + 0.018 * S(21 * t)) * H2))
        d = (X.to_3x3() @ V3((0.46, -0.76, -0.40))).normalized()
        pc.matrix_world = tr(P_) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        a = V3((-0.10, -0.465, -0.88)).normalized()
        b = (V3((1, 0, 0)) - a * a.x).normalized()
        A_ = Matrix((a, b, a.cross(b)))
        q_ = X.to_3x3() @ V3((-0.55, -0.20, 0.83))
        q_ = (q_ - d * q_.dot(d)).normalized()
        R = Matrix((d, q_, d.cross(q_))).transposed() @ A_
        F_, n_ = R @ V3((0, 0, 1)), R @ V3((0, -1, 0))
        import gloam as GM
        ar.place(B.grip(GM.pinch(ar.h, P_ + d * 0.030, F_, n_, 0.008), F_, n_), V3((0.02, 0.08, 1.40)) + V3((0.24, -0.05, -0.36)), (0.8, -0.45, -0.3), 0.27)
        al.h.set((0.06, 0.05, 0.06, 0.09), 0.40)
        R = X.to_3x3()
        al.place(B.grip(X @ V3((-0.150, 0.034, -0.035)), R @ V3((0.88, 0.04, 0.46)), R @ V3((0.05, -1.0, 0.03))), V3((-0.22, 0.03, 1.04)), (-0.75, -0.30, -0.6), 0.27)
        F(0, (-0.35, 0.05, 1.95), (0.02, 0.60, 1.28), 0.5, 2.0, PALE)
        hero, wide = tuple(X @ V3((0, 0, -0.03))), 1.2
    elif w == "knows":
        light(MORN)
        far(t1 - 0.95, 5, q=(1.9, 6.0, 2.5))
        hero, wide = tuple(CV), 3.0
    elif w == "never":
        light(MORN, d=(-0.60, 0.30, -0.74))
        h_ = T("never1") + 0.95                                 # the goat arrives
        k = ease(t, h_ - 0.02, h_ + 0.14)
        s_ = ease(t, t0 + 0.45, t0 + 0.65)
        o = ease(t, h_, h_ + 0.08) * (1 - 0.35 * ease(t, h_ + 0.5, h_ + 0.9))
        kid(me, 0.0, mix(-0.62, -0.40, k), PI, STZ, hands=mixh(mixh(HANG, READY, 0.15 * s_), FLY, k), signs=(("rest", "open", k), ("rest", "open", k)), lean=0.02 + 0.24 * k - 0.06 * ease(t, h_ + 0.3, h_ + 0.8), nod=0.05 * s_ - 0.22 * k, head=-0.35 * s_ * (1 - k),
            face=dict(jaw=0.85 * o, smile=-0.10 * s_ * (1 - k), lids=1.0 if k > 0 else 1 - blink(0.5), gaze=(-0.4 * s_ * (1 - k), 0.0)), step=0.25 * k)
        import maple as MP
        y = mix(-4.6, -1.50, ease(t, h_ - 0.95, h_ + 0.02)) - 0.42 * ease(t, h_ + 0.25, h_ + 0.80)
        MP.Goat.walk(go, tr((0.02, y, M.h1(0.0, y) + 0.01)) @ rot(PI, 4, "Z"), (y + 4.6) / 0.62, 0.10, 0.06, pitch=0.62 * ease(t, h_ - 0.45, h_ - 0.10) * (1 - 0.9 * ease(t, h_ + 0.25, h_ + 0.7)), lids=0.0, ears=(-0.3, -0.3))
        rg.fly(t, (0.05, 7.4, 2.10), (0.0, -0.60, 1.52), t0 + 0.02, 5, 0.12, 0.44, r0=1.35, r1=0.52, k=0.95, past=1.45, w=0.055, wave=0.022)
        key(0, (0.0, -0.5, 1.4), 12, 0.65, 0.5, 1.9)
        hero, wide = (0, -0.5, 1.45), 1.8
    # ================================================================ this morning
    elif w == "called":
        light(MORN)
        a = T("called1")
        k, l_ = ease(t, a - 0.02, a + 0.18), ease(t, t1 - 0.55, t1 - 0.05)
        ME(hands=mixh(HANG, READY, 0.18 * k), head=0.25 * S(0.8 * t) * (1 - k), nod=-0.05 + 0.26 * l_, lean=-0.05 * k * (1 - l_), face=dict(lids=1.0 if a - 0.1 < t < a + 0.9 else 1 - blink(0.3), smile=-0.06 * k, jaw=0.10 * k, gaze=(0.15 * l_, -0.35 * l_)))
        past(a - 0.50, 0.60, 5)
        key(0, KEYH, 15, -0.55, 0.4)
    elif w == "watch":
        light(MORN, x=0.05)
        c = V3((0.02, 0.36, 1.262))
        Z = V3((0.05, -0.55, 0.83)).normalized()
        X_ = (V3((1.0, 0.10, 0.02)) - Z * Z.dot(V3((1.0, 0.10, 0.02)))).normalized()
        al.h.set((0.55, 0.60, 0.66, 0.72), 0.5)
        H_ = B.grip(tuple(c + X_ * 0.048 - Z * 0.024), tuple(X_), tuple(-Z))
        al.place(H_, V3((-0.24, -0.02, 1.02)), (-0.80, 0.10, -0.55), 0.27)
        q = 10 * ease(t, T("ten2") - 0.32, T("ten2") + 0.40)
        onwrist(H_, 1.22, 0.048, 0.022, minute=12 + (t - t0) / 60, second=(20 + t - t0) % 60, wedge=q)
        F(0, (-0.30, 0.0, 1.95), c, 0.45, 1.6, PALE)
        hero, wide = tuple(c), 1.1
    elif w == "what":
        light(MORN)
        k = ease(t, T("what1") - 0.10, T("what1") + 0.35) * (1 - 0.6 * ease(t, t1 - 0.7, t1 - 0.1))
        ME(hands=mixh(HANG, SHRUG, k), signs=(("rest", "open", k), ("rest", "open", k)), head=-0.46, nod=0.02 * S(3 * t), tilt=0.06 * k, face=dict(lids=1 - blink(0.75), smile=-0.05, gaze=(0.06, 0.02)))
        key(0, KEYH, 15, 0.45, 0.45)
    elif w in ("ask1", "ask1b"):
        light(MORN)
        ME(hands=mixh(HANG, READY, 0.10), nod=-0.04)
        far(T("c1") - 1.12, 9, k=0.80)
        hero, wide = (0.0, 60.0, 5.0), 2.5
    # ================================================================ never say it
    elif w == "scarf":
        light(MORN)
        a = T("scarf1")
        no = S(9.5 * (t - T("decided1"))) * ease(t, T("decided1"), T("decided1") + 0.1) * (1 - ease(t, T("decided1") + 0.75, T("decided1") + 0.95))
        NECK = both(((-0.150, -0.235, 1.130), (0.50, 0.10, 0.86), (0.50, 0.82, -0.30)))
        OVER = both(((-0.150, -0.225, 1.300), (0.72, 0.04, 0.30), (0.10, 0.99, -0.02)))
        BEHD = both(((-0.215, 0.030, 1.345), (0.45, 0.86, 0.10), (0.86, -0.45, -0.05)))
        k1, k2, k3, k4 = ease(t, a - 0.75, a - 0.40), ease(t, a - 0.30, a + 0.02), ease(t, a + 0.10, a + 0.45), ease(t, a + 0.62, a + 0.95)
        H_ = mixh(mixh(mixh(mixh(HANG, NECK, k1), OVER, k2), BEHD, k3), OVER, k4)
        me.scarf(2 if t > a + 0.03 else 1)
        ME(hands=H_, signs=(("rest", "hang", k1), ("rest", "hang", k1)), hint=(0.80, 0.15, -0.45), head=0.30 * no, nod=0.03, face=dict(lids=1 - blink(1.0), smile=-0.05, gaze=(-0.2 * no, 0.0)))
        key(0, KEYH, 15, 0.5, 0.45)
    elif w == "twice":
        light(MORN)
        a = T("twice1")
        ok = S(8.0 * (t - a - 0.15)) * ease(t, a + 0.15, a + 0.25) * (1 - ease(t, a + 0.80, a + 1.0))
        ME(hands=HANG, nod=0.05 + 0.10 * ok, head=0.22, face=dict(lids=1 - blink(0.2) - 0.18 * ease(t, a + 0.1, a + 0.4), gaze=(0.0, 0.0)))
        key(0, KEYH, 15, -0.5, 0.45)
    elif w in ("later", "couldnt", "got1"):
        light(MORN, d=(0.45, 0.62, -0.62))
        a = T("needed1") - 0.42                                 # the board gives way
        k = ease(t, a, a + 0.16)
        bz = 0.05 * S(16 * (t - a)) * math.exp(-3.2 * max(0.0, t - a)) * (t > a)
        x = HOLE - 0.95 * (1 - ease(t, t0 - 0.9, a - 0.12)) if w == "later" else HOLE
        br.set(t, 0.050, load=((x, 0.18),), hole=HOLE if t > a + 0.04 else None, bounce=-bz)
        P = br.at(x)
        z = P.z - 0.530 * k + 0.010
        kick = 0.0 if w == "later" and t < a else 0.30 * S(6.3 * t) * ease(t, a + 0.2, a + 0.5)
        DOWN = both(((-0.300, -0.190, 0.765), (-0.30, -0.93, -0.10), (0.05, 0.02, -0.99)))
        k2 = ease(t, a + 0.18, a + 0.42)
        TUG = both(((-0.150, -0.245, 1.275), (0.72, 0.04, 0.36), (0.10, 0.99, -0.02)))
        if w == "couldnt":
            q = ease(t, T("couldnt1") - 0.25, T("couldnt1") + 0.10)
            H_ = mixh(DOWN, TUG, q)
            sh_ = 0.05 * S(24 * t) * q
        else:
            H_, sh_ = mixh(mixh(HANG, FLY, k), DOWN, k2), 0.0
        kid(me, P.x, P.y, G2, z, hands=H_, signs=(("rest", "open", k * (1 - 0.7 * k2)),) * 2, hint=(0.85, 0.10, -0.35), step=None if k > 0.01 else x - HOLE + 1.0, lean=0.03, nod=0.10 * k - 0.10 * (w == "couldnt"),
            head=sh_ + (0.35 if w == "later" else 0.0) * k2, face=dict(lids=1.0 if w != "got1" else 1 - blink(0.4), gaze=(0.0, 0.1)))
        if k > 0.5:
            for j, lg in enumerate(me.g.legs):
                lg.rotation_euler.x = (kick if j else -kick) - 0.10
        if w == "later":
            key(0, (P.x, P.y, P.z + 0.40), 24, 0.5, 0.4, 2.0)
        elif w == "couldnt":
            key(0, (P.x, P.y, P.z + 0.70), 14, 0.5, 0.3, 1.3)
        hero, wide = (P.x, P.y, P.z + 0.55), 1.6 if w != "got1" else 4.0
    # ================================================================ ask it where
    elif w == "ask":
        light(MORN)
        a = T("ask1") - 0.32
        o = ease(t, a, a + 0.08) * (1 - ease(t, a + 0.50, a + 0.64))
        d_ = ease(t, a + 0.72, a + 1.02)
        ME(hands=mixh(SHOUT, (EAR, HANG[1]), d_), signs=(("hang", "open", 0.5 * d_), ("hang", "rest", d_)), hint=(0.75, 0.20, -0.55), head=-0.12 - 0.26 * d_, tilt=0.10 * d_, lean=0.04 * o, nod=-0.08, face=dict(jaw=0.75 * o, lids=1 - blink(0.1), smile=0.0, gaze=(0.30 * d_, 0.12)))
        key(0, KEYH, 15, 0.45, 0.45)
    elif w == "only":
        light(MORN)
        d_ = ease(t, T("only1") + 0.55, T("only1") + 1.10)
        ME(hands=mixh((EAR, HANG[1]), HANG, d_), signs=(("open", "rest", d_), "rest"), hint=(0.75, 0.20, -0.55), nod=-0.04 + 0.16 * d_, head=0.0, tilt=-0.10 * (1 - d_))
        hero, wide = (0.0, 60.0, 5.0), 3.0
    elif w == "promise":
        light(MORN)
        k = ease(t, T("promise1") - 0.42, T("promise1") + 0.02)
        ME(hands=mixh(HANG, (HEART, HANG[1]), k), signs=(("rest", "open", 0.6 * k), "rest"), hint=(0.80, 0.10, -0.60), nod=-0.03, head=0.24, face=dict(lids=1 - blink(0.4), smile=0.10, gaze=(0.0, 0.05)))
        key(0, KEYH, 14, -0.5, 0.45)
        hero = (0, -0.05, 1.45)
    elif w == "where":
        light(MORN)
        k = ease(t, T("where1") - 0.50, T("where1") - 0.05)
        ME(hands=mixh(HANG, SHOUT, k), signs=("hang", "hang"), nod=-0.12 * k, lean=-0.05 * k, step=0.0)
        F(0, (-1.3, -2.1, 1.9), (0, 0, 1.1), 0.9, 22, PALE)
        hero, wide = (0, 0, 1.3), 2.0
    elif w == "mountain":
        light(MORN)
        far(T("help2") - 0.30, 9, q=(1.8, 5.0, 2.3), r1=1.6)
        hero, wide = tuple(CV), 3.0
    elif w == "points":
        light(MORN)
        k = ease(t, T("bridge2") + 0.02, T("bridge2") + 0.34)
        PT = ((-0.262, -0.03, 0.800), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)), ((0.500, 0.050, 1.185), (0.97, 0.20, -0.05), (0.02, -0.15, -0.98))
        ME(hands=mixh(mixh(HANG, READY, 0.2), HANG, k), signs=("rest", "rest"), head=-0.75 * k, nod=0.02, face=dict(lids=1.0 if k < 0.9 else 1 - blink(0.0), jaw=0.22 * k, smile=-0.05, gaze=(-0.45 * k, 0.0)))
        past(T("bridge2") - 0.62, 0.60, 5)
        key(0, KEYH, 15, 0.5, 0.45)
    elif w == "run":
        light(MORN)
        x = mix(26.2, 31.0, (t - t0) / (t1 - t0))
        run_(me, x, way(x), 0.97, 0.12, x - 26.2, M.h1(x, way(x)), face=dict(jaw=0.25, lids=1 - blink(0.0), smile=-0.05))
        key(0, (x + 0.2, way(x), M.h1(x, way(x)) + 1.1), 34, -0.4, 0.8, 2.3, 0.9)
        hero, wide = (x, way(x), M.h1(x, way(x)) + 1.1), 1.8
    elif w == "fine":
        light(MORN)
        d_ = ease(t, t0 - 0.35, t0 + 0.75)
        x = mix(51.9, NEAR[0], d_)
        kid(me, x, NEAR[1], G2, M.h1(x, NEAR[1]), step=x, head=0.42 * S(1.5 * (t - t0) - 0.6) * ease(t, t0 + 0.6, t0 + 1.0), lean=0.06 * (1 - d_))
        br.set(t, 0.045)
        hero, wide = (BX - 3.0, BY, 1.0), 2.5
    elif w == "sister":
        light(MORN)
        d = 1.9 * (t - t0)
        x = 77.4 - d
        run_(si, x, way(x), -0.975, 0.20, d, M.h1(x, way(x)), ring=True, face=dict(smile=0.0, jaw=0.2))
        br.set(t, 0.035)
        F(0, (x - 3.2, way(x) + 1.8, 3.4), (x, way(x), 1.7), 1.2, 60, PALE)
        hero, wide = (x, way(x), 1.7), 2.0
    elif w in ("heard", "exactly", "already"):
        light(MORN, d=(0.75, -0.25, -0.60))
        on = w == "already"
        a = T("heard1") + 0.25 if w == "heard" else T("exactly1") + 0.12 if w == "exactly" else T("already1") + 0.05
        gx, gy = 100.20, -19.10
        gz_ = M.h1(gx, gy)
        k = ease(t, a, a + 0.22)
        if w == "already":                                      # she had only just put it on
            b = ease(t, a + 1.15, a + 1.75)
            x = gx + 0.42 * ease(t, a + 1.55, a + 2.6)
            kid(si, x, gy, -G2 + 0.25 + (PI - 0.35) * b, gz_, hands=HOLD, signs=("hang", "hang"), hint=(0.85, 0.30, -0.35), head=-0.62 * k * (1 - b), nod=0.10 * S(7 * (t - a - 0.5)) * ease(t, a + 0.5, a + 0.6) * (1 - ease(t, a + 1.0, a + 1.1)), step=x - gx,
                face=dict(lids=1 - blink(0.4), smile=0.25 * ease(t, a + 0.5, a + 0.8), jaw=0.12 * k * (1 - b)))
        else:
            q = ease(t, a + 0.45, a + 0.80)
            kid(si, gx, gy, -G2 + 0.30, gz_, hands=mixh(HANG, HUSH, 0.0) if q < 0 else mixh(HANG, FLY, 0.55 * q), signs=(("rest", "open", q), ("rest", "open", q)), head=-0.55 * k, nod=-0.04 * k, lean=0.04 * q,
                face=dict(lids=1.0 if a - 0.1 < t < a + 1.2 else 1 - blink(0.7), smile=0.10 - 0.18 * k, jaw=0.10 * k + 0.30 * q, gaze=(-0.20 * k, 0.05)))
        past(a - 0.45, 0.52, 5, q=(gx, gy, gz_ + 0.99))
        key(0, (gx, gy, gz_ + 0.98), 15, -0.45, 0.4)
        hero, wide = (gx, gy, gz_ + 0.98), 1.3
    elif w == "running":
        light(MORN, d=(0.60, 0.45, -0.66))
        x = mix(92.6, 86.2, (t - t0) / (t1 - t0))
        sl = mix3((-0.857, 0.514), (-0.90, 0.437), ease(x, 87.0, 89.0))
        run_(si, x, way(x), sl[0], sl[1], 92.6 - x, M.h1(x, way(x)), ring=True, face=dict(jaw=0.18, lids=1 - blink(0.5), smile=-0.08))
        key(0, (x - 0.2, way(x) + 0.1, M.h1(x, way(x)) + 0.9), 30, -0.4, 0.7, 2.2, 0.9)
        hero, wide = (x, way(x), M.h1(x, way(x)) + 0.9), 1.7
    elif w == "onto":
        light(MORN, d=(0.60, 0.45, -0.66))
        x = BL + 0.55 - 2.05 * (t - t0) / (t1 - t0)
        br.set(t, 0.045, load=((x, 0.10 * ease(BL - x, 0.0, 0.6)),))
        P = br.at(min(x, BL - 0.02))
        up = P.z if x < BL else M.h1(BX + BL + 0.4, BY) + 0.02
        z = mix(M.h1(BX + BL + 0.4, BY), P.z, ease(BL + 0.30 - x, 0.0, 0.25)) if x > BL - 0.05 else up
        run_(si, BX + x, BY, -1.0, 0.0, BL + 0.55 - x, z, ring=True, lean=0.08, bob=0.015, face=dict(jaw=0.12, smile=-0.05, gaze=(0, -0.1)), nod=0.12)
        key(0, (BX + x, BY, z + 0.95), 22, 0.4, 0.5, 2.0, 0.8)
        hero, wide = (BX + x, BY, z + 0.8), 1.7
    # ================================================================ what do you shout
    elif w in ("breath", "ask2", "ask2b", "shout", "gohome", "empty"):
        light(MORN)
        nz = M.h1(*NEAR)
        on = w in ("breath", "ask2", "ask2b", "shout")
        x = max(-0.62, BL - 1.0 - 2.20 * (t - T("f4")))         # my sister comes towards me
        if on:
            br.set(t, 0.050, load=((x, 0.14),))
            P = br.at(x)
            if w in ("ask2", "ask2b"):
                run_(si, P.x, P.y, -1.0, 0.0, 6.3 - x, P.z, ring=True, lean=0.03, bob=0.012, face=dict(smile=0.1))
                F(1, (P.x - 2.6, BY - 1.6, 2.6), (P.x, BY, 0.9), 1.2, 70, PALE)
        else:
            br.set(t, 0.035)
        hands, signs, face, kw = HANG, ("hang", "hang"), {}, {}
        if w == "breath":
            k = ease(t, T("breath2") - 0.45, T("breath2") + 0.35)
            q = ease(t, T("what2") - 0.35, T("what2") + 0.05)
            hands = mixh(mixh(HANG, READY, k), SHOUT, q)
            face = dict(jaw=0.35 * k * (1 - ease(t, T("breath2") + 0.35, T("breath2") + 0.6)), lids=1 - blink(0.2) - 0.15 * k * (1 - q), smile=-0.05)
            kw = dict(nod=-0.14 * k * (1 - 0.6 * q), lean=-0.07 * k * (1 - q))
        elif w == "shout":
            hands, face, kw = SHOUT, dict(jaw=0.95 * says("s1"), lids=1.0, smile=0.0), dict(lean=0.03 + 0.05 * says("s1"), nod=-0.06)
        elif w == "gohome":
            k = ease(t, T("home1") - 0.30, T("home1") - 0.05)
            WAVE = ((-0.335, -0.215, 1.375), (-0.10 + 0.22 * S(11 * t), -0.14, 0.98), (-0.05, -0.99, -0.12))
            hands, signs = mixh(SHOUT, (WAVE, SHOUT[1]), k), (("hang", "open", k), "hang")
            face, kw = dict(jaw=0.95 * says("s2"), lids=1.0, smile=0.22), dict(lean=0.03 + 0.05 * says("s2"), nod=-0.06, hint=(0.70, 0.25, -0.65))
        elif w == "empty":
            k = ease(t, t0 + 0.10, t0 + 0.65)
            hands, kw = mixh(SHOUT, HANG, k), dict(nod=0.0, head=0.10 * S(1.4 * t) * k)
        else:
            hands, kw = SHOUT, dict(nod=-0.05)
        kid(me, NEAR[0], NEAR[1], G2, nz, hands=hands, signs=signs, face=face, **kw)
        q = V3((NEAR[0], NEAR[1], nz + 1.14))
        if w in ("breath", "shout", "gohome"):
            key(0, q, 15, -0.5 if w == "gohome" else 0.5, 0.45)
            hero = tuple(q)
        else:
            hero, wide = (BX - 1.0, BY, 0.8), 3.0
    elif w == "got2":
        light(MORN, d=(0.45, 0.62, -0.62))
        a = t0 + 0.26
        k = ease(t, a, a + 0.15)
        bz = 0.045 * S(16 * (t - a)) * math.exp(-3.4 * max(0.0, t - a)) * (t > a)
        x = mix(-0.98, HOLE2, ease(t, t0 - 0.35, a - 0.04))
        br.set(t, 0.050, load=((x, 0.16),), hole=HOLE2 if t > a + 0.03 else None, bounce=-bz)
        P = br.at(x)
        k2 = ease(t, a + 0.35, a + 0.62)
        kid(si, P.x, P.y, -G2, P.z - 0.566 * k + 0.006, hands=mixh(mixh(HOLD, UPW, k), HOLD, k2), signs=(("hang", "open", k * (1 - k2)),) * 2, hint=(0.85, 0.30, -0.35), step=None if k > 0.01 else x + 2.0, nod=0.22 * k2, head=0.0,
            face=dict(lids=1.0 if t < a + 0.9 else 1 - blink(0.1), jaw=0.55 * k * (1 - k2), smile=0.0, gaze=(0.0, -0.2 * k2)))
        if k > 0.5:
            for j, lg in enumerate(si.g.legs):
                lg.rotation_euler.x = 0.34 * S(7.0 * t + PI * j) * ease(t, a + 0.15, a + 0.4) - 0.05
        key(0, (P.x, P.y, P.z + 0.25), 20, 0.45, 0.4, 1.9, 0.7)
        hero, wide = (P.x, P.y, P.z + 0.35), 1.5
    # ================================================================ at home
    elif w in ("cereal", "said", "weird"):
        light(MORN, x=0.85)
        st.sun.data.energy = 3.0
        st.amb.default_value = 1.0
        O = V3((RX, RY, RZ))
        L_ = lambda x, y, z: O + V3((x, y, z))    # noqa: E731
        s_ = 0.462 * 0.92 - 0.365
        F(0, L_(0, 1.7, 1.5), L_(0.2, 0, 0.8), 0.9, 26, (0.85, 0.92, 1.0)), F(1, L_(1.2, -1.5, 2.1), L_(0.2, 0.5, 0.8), 1.0, 22, (1.0, 0.86, 0.66))
        key(2, L_(0.45, 0.85, 0.95), 8.0 if w == "cereal" else 5.0, 0.6, 0.55, 1.1, 0.5)
        SX = tr((RX + 0.45, RY + 0.90, RZ + s_ + si.off))
        BOWL, MTH = V3((0.0, -0.565, 1.118)), V3((0.0, -0.178, 1.352))
        u = 0.5 - 0.5 * C(2 * PI * (t - T("cereal1") + 0.75) / 1.9) if w == "cereal" else 0.0    # 0 in the bowl, 1 in the mouth
        if w == "said":
            u = 0.34 + 0.10 * S(2.7 * t)
        k = ease(t, T("weird1") - 0.12, T("weird1") + 0.28) * (1 - 0.7 * ease(t, t1 - 0.65, t1 - 0.15)) if w == "weird" else 0.0
        arc = V3((0, 0, 0.055 * S(PI * u)))
        Pb, dr = BOWL.lerp(MTH, u) + arc, V3((-0.38, 0.42, 0.82)).lerp(V3((-0.62, -0.74, 0.02)), ease(u, 0.0, 1.0)).normalized()
        LEFT = ((0.205, -0.345, 1.088), (-0.22, -0.97, -0.02), (0.02, 0.02, -0.99))
        if w == "weird":
            Pb, dr = V3((-0.030, -0.545, 1.125)), V3((-0.62, 0.05, 0.60)).normalized()
        X = SX @ X4(si.k)
        sp.matrix_world = tr(X @ Pb) @ dr.to_track_quat("Z", "Y").to_matrix().to_4x4()
        rt = TG.fist(0, tuple(Pb + dr * 0.165), tuple(-dr), (0.10, -0.95, 0.10), 0.95)
        rt = (tuple(rt.translation), tuple(rt.to_3x3() @ V3((0, 0, 1))), tuple(rt.to_3x3() @ V3((0, -1, 0))))
        H_ = (rt, LEFT) if w != "weird" else mixh((((-0.205, -0.345, 1.088), (0.22, -0.97, -0.02), (-0.02, 0.02, -0.99)), LEFT), SHRUG, k)
        ch_ = 0.16 * max(0.0, S(11 * t)) * ease(u, 0.0, 0.3) * (1 - ease(u, 0.5, 0.8)) if w == "cereal" else 0.0
        j_ = 0.45 * ease(u, 0.80, 0.97) + ch_ if w == "cereal" else 0.32 * (0.5 + 0.5 * S(13 * t)) * (0.6 + 0.4 * S(4.1 * t)) if w == "said" else 0.0
        kid(si, RX + 0.45, RY + 0.90, 0.0, RZ + s_, how="sit", hands=H_, signs=("fist" if w != "weird" else ("hang", "open", k), ("hang", "open", k)), hint=(0.70, 0.20, -0.55), lean=0.0, nod=0.10 * (1 - u) if w == "cereal" else 0.02, head=(-0.22 if w == "cereal" else 0.10 * S(1.9 * t) - 0.05), tilt=0.12 * k,
            face=dict(jaw=j_, smile=0.12 if w != "weird" else -0.05, lids=1 - blink(0.6) - 0.12 * k, gaze=(-0.1 if w == "cereal" else 0.0, 0.0)))
        for lg in si.g.legs:
            lg.location.z += (RZ + s_) / si.k
        hero = tuple(L_(0.45, 0.80, 0.98))
    # ================================================================ but I heard it
    elif w in ("alone", "iheard"):
        light(EVE, d=(0.80, 0.42, -0.26))
        if w == "alone":
            ME(hands=HANG, head=0.10 * S(0.9 * t), nod=0.02)
            F(0, (-1.9, -2.6, 2.2), (0, 0, 1.1), 1.0, 16, (1.0, 0.80, 0.62))
            hero, wide = (0, 0, 1.3), 3.0
        else:
            k = ease(t, T("iheard1") + 0.10, T("iheard1") + 0.55)
            ME(hands=HANG, head=-0.06 - 0.28 * k, nod=0.0, face=dict(lids=1 - blink(0.5), smile=-0.05, gaze=(0.25 - 0.30 * k, 0.03)))
            key(0, KEYH, 15, 0.55, 0.35, 1.4, 0.6, (1.0, 0.84, 0.68))
    elif w == "day":
        light(NITE, d=(0.35, 0.30, -0.85))
        m["_ring"].default_value = 0.75
        far(t0 + 0.35, 6, k=0.70)
        F(0, (-2.6, -3.2, 3.0), (0, 0, 0.4), 1.2, 9, COOL)
        hero, wide = (0.0, 40.0, 2.0), 3.0
    elif w in ("night", "who", "havent"):
        light(NITE, d=(0.35, 0.30, -0.85), x=0.55)
        m["_ring"].default_value = 0.70
        O = V3((RX, RY, RZ))
        L_ = lambda x, y, z: O + V3((x, y, z))    # noqa: E731
        op = ease(t, T("havent1") + 0.32, end_(T) - 0.35)
        rm.set(True, "night", back=0.30 * op if w == "havent" else 0.0, wings=0.80)
        k = ease(t, T("who1") - 0.10, T("who1") + 0.30)
        ey = ease(t, T("havent1") + 0.62, T("havent1") + 0.90) if w == "havent" else 0.0
        SILL = both(((-0.215, -0.330, 1.080), (0.16, -0.96, -0.08), (0.02, 0.08, -0.99)))
        kid(ni, RX - 0.02, RY + 1.36, PI, RZ, hands=SILL if w != "night" else mixh(HANG, SILL, 0.98), signs=("hang", "hang"), hint=(0.70, 0.15, -0.60), nod=0.02 - 0.03 * k, head=0.10 * S(0.8 * t) * (w == "night"), lean=0.03,
            face=dict(lids=1.0 if w == "havent" else 1 - blink(0.1), smile=-0.04, jaw=0.06 * k if w != "night" else 0.0, gaze=((-0.55 * ey, -0.02))))
        if w == "night":
            F(0, L_(0, 1.8, 1.6), L_(0.3, -1.0, 1.0), 0.9, 14, (0.62, 0.74, 1.0)), F(1, L_(1.3, -0.4, 1.7), L_(0, 1.2, 0.9), 0.5, 9, (0.84, 0.92, 1.0))
        else:
            F(0, L_(-0.75, 2.9, 1.75), L_(0, 1.3, 1.2), 0.6, 13, (0.74, 0.83, 1.0)), F(1, L_(1.2, 0.2, 1.4), L_(0.2, 0.6, 1.0), 0.3, 2.5, (1.0, 0.72, 0.42)), F(2, L_(-0.4, -0.6, 1.9), L_(0.95, -1.9, 1.0), 0.7, 5, (0.62, 0.72, 1.0))
        if w == "who":
            rg.fly(t, L_(-0.05, 5.6, 1.9), L_(-0.02, 1.36, 1.22), T("who1") - 0.42, 3, 0.20, 0.62, r0=0.80, r1=0.26, k=0.60, past=1.25, w=0.050, wave=0.04)
        hero, wide = tuple(L_(-0.02, 1.28, 1.20)), 1.4 if w != "night" else 2.0
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * 1.7 / wide
    d.focus_distance = focus(st, f)


UPW = (((-0.360, -0.150, 1.420), (-0.42, -0.20, 0.88), (0.20, -0.95, 0.10)), ((0.360, -0.150, 1.420), (0.42, -0.20, 0.88), (-0.20, -0.95, 0.10)))


def end_(T):
    return T(SHOTS[-1][1])


def movers(st):
    import bpy
    import alm as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    fam = lambda o: [q for q in M.fam(o) if q.type != "EMPTY"]    # noqa: E731
    d = {k: list(g[v].objs()) for k, v in (("me", "me"), ("sis", "si"), ("night", "ni"))}
    d["sis"] = [o for o in d["sis"] if not o.name.startswith("si119_rr")]
    d["ring"] = [o for o in fam(g["si"].rg)]
    d["arr"], d["arl"] = [g["ar"].h.ob, g["ar"].o], [g["al"].h.ob, g["al"].o]
    d["goat"] = fam(g["go"].root)
    return d, ("al_rg", "al_fl_", "al_blade", "al_w0", "al_w1", "al_w2", "al_w3", "al_w4", "al_w5", "al_w6", "al_pq", "al_pc", "al_pw", "al_ps", "al_sp", "pc119")

CAPS = [("ten1-0.75", "b4-0.15", 1730), ("shouting1-1.10", "h1-0.15", 1690)]                      # under the line he writes, under her bowl
RIDE = [("0", "e1-0.10", 0.0), ("e2-0.20", "w3-0.15", 0.35), ("w3-0.15", "end", 0.0)]
CHOICES = [dict(id="c1", title="WHAT DO YOU DO?", a="NEVER SAY IT", b="ASK IT WHERE", wrong="a", rewind="rw1", again="e1-0.10"),
           dict(id="c2", title="WHAT DO YOU SHOUT?", a="HELP! THE OLD BRIDGE!", b="I'M FINE! GO HOME!", wrong="a", rewind="rw2", again="s2-0.10")]
BLACK = [("got1+1.60", "rw1"), ("got2+1.60", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+1.75", "rw2")]
PAIRS = [("me", "sis"), ("me", "goat"), ("me", "ring")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.4, fadein=0.01, **k):
    """The zither: bars 0..11 of 1.6 s; every high note is heard before it is played."""
    return ("tune119", at, to, vol, dict(loop=False, start=0.02 + 1.6 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.6, fadein=0.05, **k):
    """The long horn, bars 0..3 of 3.8 s."""
    return ("low119", at, to, vol, dict(loop=False, start=0.02 + 3.8 * bar, fade=fade, fadein=fadein, **k))


AIR = lambda n, a, b, v, start=0.0, **k: (n, a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
RING = lambda at, vol, long=1.9, **k: one("ring119", at, long, vol, 0.26, **dict(dict(fade=0.6), **k))    # noqa: E731
MIX = [
    # it calls for help
    AIR("alp119", "0", "0+4.31", 0.20, 1.0), ("burst119", "0", "0+2.40", 0.60, dict(ONE, start=0.10, fade=0.8)), RING("0+0.42", 0.52, 1.5), low("a1-0.30", "b1-0.20", 0.22, 0, 0.4, 0.3), one("breath_cold", "yet1-0.30", 1.2, 0.20, 0.0, fade=0.4),
    # our valley
    AIR("alp119", "0+4.31", "0+9.93", 0.26, 4.0), tune("b1-0.12", "early1-0.45", 0.22, 0, 0.3), RING("late1+0.59", 0.44), low("early1-0.45", "b2-0.15", 0.24, 1, 0.3, 0.1), RING("early1+0.50", 0.50, 1.5),
    # last summer
    AIR("noon_field", "0+9.93", "0+15.14", 0.24, 1.0), tune("b2-0.10", "mountain1-0.35", 0.22, 4, 0.3), one("breath_in", "breath1-0.30", 1.6, 0.34, 0.0, fade=0.4), one("burst119", "hello1-0.55", 2.0, 0.36, 0.10, fade=0.6), RING("hello1+0.05", 0.66, 1.4),
    # by winter, by last week
    AIR("snow_hush", "0+15.14", "0+19.95", 0.30, 1.0), low("b3-0.10", "ten1-0.75", 0.20, 2, 0.4, 0.2), RING("winter1+0.04", 0.44, 1.6), one("write119", "ten1-0.78", 1.98, 0.40, 0.04, fade=0.1),
    AIR("alp119", "0+19.95", "0+25.57", 0.18, 2.0), low("b4-0.10", "never1-0.45", 0.28, 3, 0.3, 0.2), one("burst119", "never1-1.40", 1.6, 0.40, 0.10, fade=0.5), RING("never1-0.02", 0.46, 1.3), one("hoofs119", "never1+0.00", 1.0, 0.34, 0.04, fade=0.05),
    one("bump119", "never1+0.95", 1.4, 0.92, 0.06, fade=0.4), one("goat_bleat", "never1+1.38", 0.75, 0.30, 0.0, fade=0.15),
    # this morning
    AIR("alp119", "0+25.57", "0+34.06", 0.22, 5.0), tune("o1-0.10", "called1-0.10", 0.15, 0, 0.3), RING("called1-0.04", 0.56, 1.8), low("called1-0.05", "watch1-0.60", 0.22, 0, 0.3, 0.1), one("watch119", "ten2-0.30", 2.70, 0.52, 1.60, fade=0.15),
    tune("what1-0.40", "c1-0.30", 0.17, 6, 0.3), AIR("alp119", "0+34.06", "w1-0.10", 0.15, 1.0), RING("c1-0.16", 0.26, 1.6), tune("c1-0.28", "w1-0.10", 0.24, 4, 0.1), low("c1-0.10", "w1-0.20", 0.12, 1, 0.3, 0.4),
    # never say it
    AIR("alp119", "w1-0.10", "0+46.50", 0.22, 7.0), tune("w1-0.05", "scarf1-0.40", 0.17, 8, 0.4), one("wrap119", "scarf1-0.30", 2.0, 0.60, 0.05), one("wrap119", "twice1+0.05", 0.55, 0.30, 0.0, start=1.40),
    AIR("gorge119", "0+46.50", "rw1", 0.40, 1.0), one("sway119", "0+46.52", 1.2, 0.46, 0.02, fade=0.1), one("snap119", "needed1-0.40", 3.0, 0.98, 0.06, fade=0.6), low("needed1-0.20", "got1-0.10", 0.24, 3, 0.2, 0.2), one("mmf119", "couldnt1+0.36", 1.55, 0.44, 0.05),
    low("got1-0.08", "rw1", 0.34, 2, 0.1), one("vhs_rewind", "rw1", 1.6, 0.5),
    # ask it where
    AIR("alp119", "e1-0.10", "0+62.57", 0.18, 3.0), one("hush119", "ask1+0.45", 2.3, 0.50, 0.2, fade=0.5), low("only1-0.25", "e2-0.20", 0.17, 1, 0.4, 0.3), one("hush119", "only1+0.70", 2.2, 0.34, 0.2, fade=0.5), tune("e2-0.10", "where1-0.10", 0.20, 0, 0.5),
    AIR("alp119", "0+62.57", "0+67.73", 0.20, 6.0), one("breath_in", "where1+0.55", 1.1, 0.26, 0.0, fade=0.3), one("burst119", "help2-0.26", 2.6, 0.72, 0.10, fade=0.8), low("e3-0.05", "f1-0.20", 0.24, 0, 0.3, 0.3), RING("bridge2-0.14", 0.54, 1.3),
    # the old bridge
    AIR("alp119", "0+67.73", "0+70.68", 0.18, 2.0), AIR("path119", "f1-0.15", "fine1+0.05", 0.46, 0.1, fade=0.12), AIR("gorge119", "fine1-0.55", "0+75.76", 0.40, 4.0), one("sway119", "nobody1+0.30", 1.9, 0.38, 0.05, fade=0.3), low("nobody1-0.10", "f2-0.10", 0.18, 1, 0.4, 0.3),
    tune("f2-0.10", "heard1-0.30", 0.20, 8, 0.3), AIR("rubber119", "sister1-0.90", "heard1-0.30", 0.22, 0.1), AIR("alp119", "heard1-0.30", "0+81.88", 0.20, 1.0), RING("heard1+0.26", 0.56, 1.8), low("heard1+0.20", "running1-0.75", 0.24, 2, 0.4, 0.1),
    AIR("rubber119", "running1-0.75", "onto1-0.10", 0.50, 0.1), tune("running1-0.70", "f3-0.12", 0.18, 9, 0.2), AIR("gorge119", "0+81.88", "c2-0.26", 0.40, 7.0), one("boards119", "onto1+0.15", 1.95, 0.66, 0.04, fade=0.25), low("f3-0.05", "breath2-0.45", 0.26, 3, 0.4, 0.1),
    one("breath_in", "breath2-0.40", 1.7, 0.34, 0.0, fade=0.4),
    AIR("gorge119", "c2-0.26", "s1-0.10", 0.15, 2.0), tune("c2-0.28", "s1-0.10", 0.24, 4, 0.1), low("c2-0.10", "s1-0.20", 0.12, 3, 0.3, 0.4),
    # HELP! THE OLD BRIDGE!
    AIR("gorge119", "s1-0.10", "w3-0.15", 0.30, 5.0), AIR("alp119", "w3-0.15", "got2-0.10", 0.18, 3.0), RING("exactly1+0.13", 0.58, 1.6), low("w3-0.10", "got2-0.10", 0.24, 2, 0.1, 0.1),
    AIR("gorge119", "got2-0.10", "rw2", 0.40, 1.0), one("snap119", "got2+0.19", 1.7, 0.76, 0.06, fade=0.1), one("cork119", "got2+0.33", 1.4, 0.72, 0.05, fade=0.1), low("got2-0.08", "rw2", 0.30, 3, 0.1), one("vhs_rewind", "rw2", 1.6, 0.5),
    # I'M FINE! GO HOME!
    AIR("gorge119", "s2-0.10", "already1-0.45", 0.32, 6.0), one("sway119", "empty1+0.30", 1.4, 0.30, 0.05, fade=0.3), AIR("alp119", "already1-0.45", "0+108.80", 0.20, 4.0), RING("already1+0.07", 0.52, 1.8), tune("already1+0.70", "g2-0.25", 0.18, 8, 0.4, 0.05),
    # cereal
    AIR("kitchen_clock", "0+108.80", "0+116.57", 0.24, 1.0), one("spoon119", "cereal1-0.75", 1.62, 0.50, 0.05, fade=0.12), tune("g2-0.10", "weird1-0.60", 0.17, 4, 0.5), tune("weird1+0.15", "h1-0.20", 0.18, 2, 0.4, 0.02),
    # but I heard it
    AIR("moon119", "0+116.57", "0+120.61", 0.20, 1.0), low("h1-0.10", "h2-0.25", 0.26, 0, 0.5, 0.3), one("hush119", "nobody2+0.60", 1.6, 0.30, 0.2, fade=0.4), one("small119", "iheard1+0.32", 1.4, 0.24, 0.26, fade=0.5),
    AIR("moon119", "0+120.61", "night1-0.30", 0.36, 5.0), one("burst119", "day1-0.70", 2.2, 0.30, 0.10, fade=0.8), RING("day1+0.20", 0.30, 1.8), AIR("moon119", "night1-0.30", "end", 0.28, 7.5, lp=2600), low("h2-0.05", "quiet1+0.30", 0.22, 1, 0.5, 0.3),
    one("small119", "who1+0.22", 1.9, 0.62, 0.26, fade=0.6), low("i1-0.10", "end", 0.24, 3, 0.05, 0.2), one("back119", "havent1+0.30", 2.05, 0.50, 0.05, fade=0.06),
]
SOUND = dict(drone=[("0", 0.05), ("b1", 0.0), ("early1", 0.05), ("b2", 0.0), ("winter1", 0.03), ("b4", 0.08), ("never1", 0.0), ("called1", 0.06), ("w1", 0.02), ("later1", 0.07), ("got1", 0.10), ("e1", 0.02), ("e3", 0.08), ("f1", 0.03), ("heard1", 0.07), ("f3", 0.09),
                     ("s1", 0.05), ("got2", 0.08), ("s2", 0.0), ("cereal1", 0.0), ("nobody2", 0.05), ("day1", 0.08), ("who1", 0.10)],
             booms=[("0+0.05", 0.30), ("early1+0.50", 0.18), ("called1", 0.22), ("needed1-0.38", 0.32), ("help2-0.26", 0.34), ("onto1+1.45", 0.22), ("exactly1+0.13", 0.22), ("got2+0.21", 0.28), ("iheard1", 0.22), ("havent1+0.60", 0.24)],
             heart=[("c1", "w1-0.10"), ("c2", "s1-0.10")], sting=[])
EP = dict(
    slug="myecho", look="jodel", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=CHOICES,
    gap=0.55, steady=60.0,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="x0", voice="ech119", text="Help!", pre=0.35, post=0.45, marks={"help0": "Help"}),
        dict(id="a1", text="That was my echo. ... I hadn't said that yet.", post=0.55, marks={"echo1": "echo", "yet1": "yet"}),
        dict(id="b1", text="In our valley, every echo comes back a second late. ... Mine comes early.", post=0.45, marks={"valley1": "valley", "late1": "late", "early1": "early"}),
        dict(id="b2", text="It started last summer. I took a deep breath. ... And the mountain said:", post=0.25, marks={"summer1": "summer", "breath1": "breath", "mountain1": "mountain"}),
        dict(id="x1", voice="ech119", text="Hello!", post=0.50, marks={"hello1": "Hello"}),
        dict(id="b3", text="By winter, it was a whole minute early. By last week, it was ten.", post=0.40, marks={"winter1": "winter", "minute1": "minute", "ten1": "ten"}),
        dict(id="b4", text="Whatever I'm going to shout, it already knows. And it's never been wrong.", post=0.50, marks={"knows1": "knows", "never1": "never"}),
        dict(id="o1", text="So this morning, when it called for help, I looked at my watch. ... I had ten minutes. What would you do?", post=0.45, marks={"called1": "called", "watch1": "watch", "ten2": "ten", "what1": "What"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="So I decided not to say it. I wrapped my scarf around my mouth. Twice.", pre=0.1, post=0.50, marks={"decided1": "decided", "scarf1": "scarf", "twice1": "Twice"}),
        dict(id="w2", text="And ten minutes later, I really needed help. ... And I couldn't call.", post=0.30, marks={"later1": "later", "needed1": "needed", "couldnt1": "couldn't"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="You can't ask an echo a question. It only says what I'm going to shout.", post=0.40, marks={"ask1": "ask", "only1": "only"}),
        dict(id="e2", text="So I made myself a promise. Whatever happens, I'll shout where I am.", post=0.55, marks={"promise1": "promise", "where1": "where"}),
        dict(id="e3", text="And the mountain said:", post=0.25, marks={"mountain2": "mountain"}),
        dict(id="x2", voice="ech119", text="Help! ... The old bridge!", post=0.60, marks={"help2": "Help", "bridge2": "bridge"}),
        dict(id="f1", text="I got there in eight minutes. The bridge was fine. There was nobody on it.", post=0.50, marks={"eight1": "eight", "fine1": "fine", "nobody1": "nobody"}),
        dict(id="f2", text="And then I saw my sister. She'd heard me, calling for help, from the old bridge. ... So she came running, to save me.", post=0.40,
             marks={"sister1": "sister", "heard1": "heard", "running1": "running", "save1": "save"}),
        dict(id="f3", text="Right onto the old bridge.", post=0.85, marks={"onto1": "onto", "bridge3": "bridge"}),
        dict(id="f4", text="I took a deep breath. ... What do you shout?", post=0.35, marks={"breath2": "breath", "what2": "What"}),
        dict(id="c2", hold=6.0),
        dict(id="s1", voice="sho119", text="Help! The old bridge!", pre=0.1, post=0.35, marks={"help3": "Help", "bridge4": "bridge"}),
        dict(id="w3", text="And that was exactly what she'd heard.", post=0.35, marks={"exactly1": "exactly"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="s2", voice="sho119", text="I'm fine! Go home!", post=0.55, marks={"imfine1": "fine", "home1": "home"}),
        dict(id="g1", text="And the bridge was empty. ... My echo had already said it. Ten minutes ago.", post=0.55, marks={"empty1": "empty", "already1": "already", "ago1": "ago"}),
        dict(id="g2", text="She was at home, eating cereal. She said she'd heard me on the mountain, shouting that I was fine. ... She thought that was weird.", post=0.65,
             marks={"cereal1": "cereal", "shouting1": "shouting", "weird1": "weird"}),
        dict(id="h1", text="So nobody ever called for help. ... But I heard it.", post=0.65, marks={"nobody2": "nobody", "iheard1": "heard"}),
        dict(id="h2", text="My echo is a whole day early now. Last night, it was very quiet. It said:", post=0.35, marks={"day1": "day", "night1": "night", "quiet1": "quiet"}),
        dict(id="x3", voice="wis119", text="Who's there?", post=0.80, marks={"who1": "Who's"}),
        dict(id="i1", text="I haven't said that yet.", post=1.30, marks={"havent1": "haven't"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

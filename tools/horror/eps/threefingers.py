"""Nightmare Minutes EP115, decision video: a small wooden hand, three wishes, and a note about the last owner. No gore, nobody is hurt.
Rule for the pictures: COBALT BLUE belongs only to the rain and to every kind of water that comes from it."""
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


SHOTS = (("0", "forget1-0.55", "hand"), ("forget1-0.55", "b1-0.20", "forget"),
         ("b1-0.20", "desk1-0.40", "note"), ("desk1-0.40", "b2-0.20", "who"), ("b2-0.20", "o1-0.20", "up"),
         ("o1-0.20", "game1-0.45", "rain"), ("game1-0.45", "what1-0.60", "game"), ("what1-0.60", "c1-0.26", "what"),
         ("c1-0.26", "w1-0.10", "ask1"), ("w1-0.10", "got01-0.35", "wish1"), ("got01-0.35", "penny1-0.30", "one"), ("penny1-0.30", "w2-0.10", "pennies"), ("w2-0.10", "got1-0.10", "tons"),
         ("got1-0.10", "rw1", "got1"), ("rw1", "e1-0.10", "ask1b"),
         ("e1-0.10", "stopped1-0.32", "wish2"), ("stopped1-0.32", "before1-0.20", "stopped"), ("before1-0.20", "e2-0.20", "before"),
         ("e2-0.20", "best1-0.15", "won"), ("best1-0.15", "e3-0.20", "best"),
         ("e3-0.20", "october1-0.30", "march"), ("october1-0.30", "since1-0.40", "october"), ("since1-0.40", "e4-0.20", "street"),
         ("e4-0.20", "birds1-0.15", "lake"), ("birds1-0.15", "look1-0.55", "birds"), ("look1-0.55", "f1-0.20", "looking"),
         ("f1-0.20", "c2-0.26", "took"), ("c2-0.26", "w3-0.10", "ask2"),
         ("w3-0.10", "rained1-0.35", "first"), ("rained1-0.35", "rained2+0.32", "dance"), ("rained2+0.32", "forgot1+0.35", "flood"), ("forgot1+0.35", "got2-0.10", "sea"),
         ("got2-0.10", "rw2", "got2"), ("rw2", "g1-0.10", "ask2b"),
         ("g1-0.10", "again1-0.90", "undo"), ("again1-0.90", "rain2-0.35", "again"), ("rain2-0.35", "g2-0.20", "rain3"),
         ("g2-0.20", "h1-0.20", "happy"), ("h1-0.20", "night1-0.60", "still"), ("night1-0.60", "listen1-0.30", "lie"), ("listen1-0.30", "case1-0.30", "listen"), ("case1-0.30", "h2-0.20", "case"),
         ("h2-0.20", "h3-0.20", "onelast"), ("h3-0.20", "warn1-0.35", "write"), ("warn1-0.35", "h3_e+0.12", "warn"), ("h3_e+0.12", "forget2-0.55", "last"), ("forget2-0.55", "i2-0.20", "forget2"),
         ("i2-0.20", "who2-0.50", "desk2"), ("who2-0.50", "j1-0.20", "who2"), ("j1-0.20", "mine1-1.00", "funny"), ("mine1-1.00", "end", "mine"))
X, FX, LX, SEA = 60.0, 160.0, 260.0, 5.55                       # the street, the field, the lake; how high the sea stands
HAND = (0.26, 1.30, 0.740)
NOTE = (0.10, 1.44, 0.848)                                      # where the note leans
A1 = ((0.31, 0.68, 0.90), (0.25, 1.30, 0.850), 35)              # the hand in front of the window, while we think
A2 = ((0.20, 0.68, 0.90), (0.25, 1.30, 0.850), 35)
RAINY = ("hand", "forget", "note", "who", "up", "rain", "game", "what", "ask1", "ask1b", "wish1", "one", "pennies", "tons", "got1", "wish2", "rain3", "happy", "still", "forget2", "desk2", "who2", "funny", "mine")
DRY = ("won", "best", "march", "october", "street", "lake", "birds", "looking", "took", "ask2", "ask2b", "undo")
NIGHT = ("lie", "listen", "case", "onelast", "write", "warn")
ROOM = ("hand", "forget", "note", "who", "up", "rain", "game", "what", "ask1", "ask1b", "wish1", "one", "pennies", "got1", "wish2", "before", "march", "october", "took", "ask2", "ask2b", "flood", "undo", "again", "rain3",
        "lie", "listen", "case", "onelast", "write", "warn", "last", "forget2", "desk2", "who2", "funny", "mine")


def shot(T, t):
    for a, b, k in SHOTS:
        if t < T(b) or k == SHOTS[-1][2]:
            return k, T(a), T(b)


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="threefingers"))
    A = dict(
        hand=[("0", (0.38, 0.60, 0.81), (0.225, 1.40, 0.905), 37), ("1", (0.31, 0.78, 0.83), (0.220, 1.40, 0.900), 41)],
        forget=[("0", (0.20, 0.86, 0.90), (0.135, 1.44, 0.850), 46), ("1", (0.18, 0.90, 0.90), (0.130, 1.44, 0.848), 48)],
        note=[("0", (-0.02, 1.64, 1.19), (0.21, 0.92, 1.03), 25), ("1", (0.02, 1.62, 1.19), (0.21, 0.92, 1.05), 27)],
        who=[("0", (-1.30, -0.12, 0.110), (0.18, 0.96, 0.190), 24), ("1", (-1.23, -0.07, 0.105), (0.18, 0.96, 0.180), 27)],
        up=[("0", (0.06, 0.86, 0.90), (0.262, 1.30, 0.878), 46), ("1", (0.13, 0.90, 0.92), (0.262, 1.30, 0.895), 54)],
        rain=[("0", (0.26, 1.20, 1.12), (0.52, 1.80, 1.16), 27), ("1", (0.32, 1.30, 1.10), (0.53, 1.80, 1.10), 30)],
        game=[("0", (0.02, 2.62, 1.42), (0.30, 0.98, 1.16), 29), ("1", (0.08, 2.50, 1.38), (0.30, 0.98, 1.16), 31)],
        what=[("0", (0.64, 1.70, 1.12), (0.235, 1.02, 1.07), 25), ("1", (0.60, 1.68, 1.11), (0.235, 1.02, 1.09), 27)],
        ask1=[("0", *A1), ("1", *A1)], ask1b=[("0", *A1), ("1", *A1)],
        wish1=[("0", (0.44, 0.80, 0.92), (0.255, 1.30, 0.862), 42), ("1", (0.40, 0.84, 0.92), (0.255, 1.30, 0.868), 48)],
        one=[("0", (0.02, 0.74, 0.815), (0.185, 1.25, 0.830), 36), ("1", (0.05, 0.80, 0.800), (0.180, 1.25, 0.805), 42)],
        pennies=[("0", (1.30, -1.72, 1.35), (0.00, 0.75, 0.85), 20), ("1", (1.28, -1.68, 1.72), (0.02, 0.75, 1.00), 21)],
        tons=[("0", (X + 3.4, -15.2, 1.5), (X + 1.0, -2.0, 2.9), 22), ("1", (X + 2.7, -14.6, 1.7), (X + 1.0, -2.0, 3.1), 23)],
        got1=[("0", (0.70, -0.62, 1.34), (0.16, 0.50, 1.19), 25), ("got1+1.55", (0.62, -0.52, 1.33), (0.16, 0.50, 1.20), 26.5), ("1", (0.62, -0.52, 1.33), (0.16, 0.50, 1.20), 26.5)],
        wish2=[("0", (0.02, 0.80, 0.90), (0.270, 1.30, 0.880), 40), ("1", (0.08, 0.84, 0.91), (0.265, 1.30, 0.880), 46)],
        stopped=[("0", (X + 1.4, -12.4, 1.10), (X - 0.4, -4.0, 2.10), 26), ("1", (X + 1.1, -12.0, 1.10), (X - 0.4, -4.0, 2.20), 27)],
        before=[("0", (0.52, 2.55, 1.38), (0.26, 0.98, 1.17), 29), ("1", (0.44, 2.40, 1.34), (0.26, 0.98, 1.17), 32)],
        won=[("0", (FX - 1.0, -2.9, 0.70), (FX + 0.0, 2.6, 1.32), 23), ("1", (FX - 0.8, -2.3, 0.72), (FX + 0.0, 2.6, 1.30), 24)],
        best=[("0", (FX + 0.50, -0.75, 0.95), (FX + 0.02, 1.75, 1.13), 25), ("1", (FX + 0.42, -0.50, 0.97), (FX + 0.02, 1.75, 1.14), 27)],
        march=[("0", (0.92, 1.02, 1.56), (1.285, 1.80, 1.62), 38), ("1", (0.96, 1.08, 1.57), (1.29, 1.80, 1.62), 42)],
        october=[("0", (0.96, 1.08, 1.57), (1.29, 1.80, 1.62), 42), ("1", (1.00, 1.14, 1.58), (1.30, 1.80, 1.62), 45)],
        street=[("0", (X - 3.4, -14.4, 1.35), (X + 0.9, 0.0, 2.55), 23), ("1", (X - 2.9, -14.0, 1.35), (X + 0.9, 0.0, 2.55), 23.5)],
        lake=[("0", (LX - 4.4, -4.6, 3.3), (LX + 0.2, 2.6, 1.30), 24), ("1", (LX - 4.1, -4.4, 3.2), (LX + 0.2, 2.6, 1.32), 25)],
        birds=[("0", (X - 2.35, -5.95, 1.16), (X - 3.00, -4.72, 0.72), 33), ("1", (X - 2.42, -5.82, 1.12), (X - 3.00, -4.72, 0.73), 37)],
        looking=[("0", (X + 0.5, -10.9, 4.6), (X + 0.1, -9.3, 0.70), 23), ("1", (X + 0.3, -10.7, 4.1), (X + 0.0, -9.3, 0.80), 24)],
        took=[("0", (0.62, 1.69, 1.18), (0.20, 0.90, 1.06), 27), ("1", (0.52, 1.66, 1.16), (0.20, 0.90, 1.06), 30)],
        ask2=[("0", *A2), ("1", *A2)], ask2b=[("0", *A2), ("1", *A2)],
        first=[("0", (X + 0.80, -11.5, 0.92), (X - 0.02, -9.5, 1.10), 29), ("1", (X + 0.62, -11.1, 0.94), (X - 0.06, -9.5, 1.10), 32)],
        dance=[("0", (X - 1.5, -13.9, 0.95), (X + 0.15, -9.2, 1.22), 24), ("1", (X - 1.2, -13.4, 0.95), (X + 0.15, -9.2, 1.20), 25)],
        flood=[("0", (1.30, -1.70, 1.62), (-0.45, 0.85, 0.92), 21), ("1", (1.28, -1.66, 1.82), (-0.45, 0.85, 1.20), 22)],
        sea=[("0", (X - 4.6, -11.2, SEA + 1.15), (X + 0.25, 0.0, SEA + 2.10), 44), ("1", (X - 4.0, -10.6, SEA + 1.20), (X + 0.30, 0.0, SEA + 2.15), 50)],
        got2=[("0", (X - 1.05, -2.35, 8.20), (X + 0.22, -0.10, 8.12), 25), ("got2+1.55", (X - 0.90, -2.15, 8.22), (X + 0.22, -0.10, 8.14), 26.5), ("1", (X - 0.90, -2.15, 8.22), (X + 0.22, -0.10, 8.14), 26.5)],
        undo=[("0", (0.46, 0.80, 0.92), (0.255, 1.30, 0.866), 42), ("1", (0.41, 0.84, 0.92), (0.255, 1.30, 0.872), 48)],
        again=[("0", (1.32, -1.74, 1.36), (-0.02, 1.15, 1.02), 20), ("1", (1.24, -1.62, 1.35), (0.00, 1.15, 1.04), 21)],
        rain3=[("0", (0.06, 2.55, 1.36), (0.28, 0.98, 1.17), 30), ("1", (0.12, 2.40, 1.33), (0.28, 0.98, 1.17), 33)],
        happy=[("0", (X - 0.75, -12.9, 0.78), (X + 0.02, -9.6, 1.02), 25), ("1", (X - 0.60, -12.5, 0.78), (X + 0.02, -9.6, 1.04), 26)],
        still=[("0", (X - 0.30, -11.35, 1.02), (X + 0.01, -9.6, 1.10), 33), ("1", (X - 0.24, -11.10, 1.04), (X + 0.01, -9.6, 1.12), 37)],
        lie=[("0", (-0.52, 0.42, 2.10), (-1.10, 0.98, 0.58), 23), ("1", (-0.56, 0.48, 1.98), (-1.10, 1.00, 0.58), 24)],
        listen=[("0", (-0.46, 0.96, 1.14), (-1.08, 1.12, 0.86), 29), ("1", (-0.52, 0.98, 1.10), (-1.08, 1.12, 0.87), 32)],
        case=[("0", (-0.70, 0.62, 1.02), (0.34, 1.80, 1.34), 25), ("1", (-0.62, 0.72, 1.03), (0.32, 1.80, 1.32), 26)],
        onelast=[("0", (0.50, 0.78, 0.91), (0.235, 1.30, 0.870), 38), ("1", (0.45, 0.82, 0.91), (0.240, 1.30, 0.875), 43)],
        write=[("0", (0.075, 0.96, 1.14), (0.070, 1.190, 0.742), 28), ("1", (0.075, 0.98, 1.09), (0.070, 1.185, 0.742), 30)],
        warn=[("0", (0.66, 1.69, 1.18), (0.16, 0.92, 1.02), 24.5), ("1", (0.58, 1.67, 1.17), (0.17, 0.92, 1.04), 26.5)],
        last=[("0", (0.42, 0.50, 0.81), (0.230, 1.40, 0.905), 35.5), ("i1-0.10", (0.38, 0.60, 0.81), (0.225, 1.40, 0.905), 37), ("1", (0.31, 0.78, 0.83), (0.220, 1.40, 0.900), 41)],
        forget2=[("0", (0.20, 0.86, 0.90), (0.135, 1.44, 0.850), 46), ("1", (0.18, 0.90, 0.90), (0.130, 1.44, 0.848), 48)],
        desk2=[("0", (0.00, 1.63, 1.19), (0.21, 0.92, 1.06), 27), ("1", (0.04, 1.61, 1.19), (0.21, 0.92, 1.08), 30)],
        who2=[("0", (-1.26, -0.09, 0.108), (0.18, 0.96, 0.190), 25), ("who2+0.55", (-1.24, -0.08, 0.150), (-0.72, 0.56, 0.060), 28), ("1", (-1.22, 0.00, 0.265), (-0.965, 0.385, 0.020), 31)],
        funny=[("0", (0.52, 1.67, 1.19), (0.20, 0.92, 1.08), 31), ("1", (0.48, 1.64, 1.19), (0.20, 0.92, 1.09), 34)],
        mine=[("0", (0.515, 1.12, 1.36), (0.515, 1.300, 0.742), 26), ("mine1-0.10", (0.515, 1.13, 1.28), (0.515, 1.305, 0.742), 27), ("1", (0.515, 1.14, 1.20), (0.515, 1.310, 0.742), 28)],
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
    import drizzle as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 600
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
    st.make = dict(rm=lambda: M.Room(m), bed=lambda: M.BE.Bed(m, "dz_quilt", "dz_iron"), st=lambda: M.Street(m), fi=lambda: M.Field(m), lk=lambda: M.Lake(m), wi=lambda: M.Wish(m), nt=lambda: M.Note(m), hw=lambda: M.Note(m, "dz_homework", 0.095, "dz_hw"),
                   wn=lambda: M.Note(m, "dz_wnote", None, "dz_wn"), pc=lambda: M.pencil_(m), ra=lambda: M.Rain(m), rg=lambda: M.Rings(m), pn=lambda: M.Pennies(m), fl=lambda: M.Flood(m), um=lambda: M.Umbrella(m), bt=lambda: M.boat_(m),
                   gv=lambda: M.glove_(m), fe=lambda: M.feather_(m), me=lambda: M.me_(m), mp=lambda: M.pyj_(m), tm=lambda: M.team_(m), mo=lambda: M.mom_(m), da=lambda: M.dad_(m), ol=lambda: M.old_(m), ar=lambda: M.sleeve_(m, "dz_arr", 1),
                   dp=lambda: M.drop_(m))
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


WARM, PALE, COOL, GOLD_ = (1.0, 0.72, 0.42), (1.0, 0.90, 0.78), (0.80, 0.87, 1.0), (1.0, 0.76, 0.46)
def animate(st, f):
    import birch as BI
    import drizzle as M
    import numpy as np
    from mathutils import Matrix, Vector as V3
    PI, S, C, G2 = math.pi, math.sin, math.cos, math.pi / 2
    tr, rot, B, TG = Matrix.Translation, Matrix.Rotation, M.B, M.TG
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    if w in ("ask1", "ask1b"):
        t = min(t, T("c1")) if w == "ask1" else T("c1")         # the picture stands still while we think
    if w in ("ask2", "ask2b"):
        t = min(t, T("c2")) if w == "ask2" else T("c2")
    e_ = 1.0 if w in ("ask1b", "ask2b") else max(0.0, min(1.0, (t - t0) / (t1 - t0)))
    CM = f["cam"]
    cam = V3(CM.translation)
    ahead = CM.to_3x3() @ V3((0, 0, -1))
    ahead = V3((ahead.x, ahead.y, 0)).normalized()
    sc, m = st.sc, st.m
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
        calm()
    g = st.got
    rm, bed, street, field, lake, wi, nt, hw, wn, pc, ra, rg, pn, fl, um, bt, gv, fe, me, mp, tm, mo, da, ol, ar, dp = (g[k] for k in ("rm", "bed", "st", "fi", "lk", "wi", "nt", "hw", "wn", "pc", "ra", "rg", "pn", "fl", "um", "bt", "gv", "fe", "me", "mp", "tm", "mo", "da", "ol", "ar", "dp"))
    # ---- everything away
    for q in (me, mp, *tm):
        q.hide()
    if st.__dict__.get("bared"):                                # his legs, which are away while he lies in bed
        M.show(st.bared, True)
        st.bared = []
    field.set(w in ("won", "best")), lake.set(w == "lake")
    if w in ("won", "best", "lake"):
        street.put(None, on=False)
    mo.pose(M.FAR, {}), da.pose(M.FAR, {}, None), ol.pose(M.FAR, {}, None)
    for q in (wi, nt, hw, wn, um):
        q.set()
    for q in (pc, bt, gv, fe, dp):
        q.matrix_world = M.FAR
    ar.place(), ra.set(), rg.set(), pn.set(), fl.set(), bed.put(M.FAR, "", 1.40)
    m["_rain"].default_value, m["_drop"].default_value, m["_wrote"].default_value = 0.85, 0.45, 0.0
    m["_lit"].default_value = 1.0
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.3) - 1.7) / 0.085)    # noqa: E731
    mix = lambda a, b, k: a + (b - a) * k    # noqa: E731
    mix3 = lambda a, b, k: tuple(mix(p, q, k) for p, q in zip(a, b))    # noqa: E731

    # ---- light
    def haze(c):
        c = tuple(round(q, 3) for q in c)
        if st.__dict__.get("fog") != c:
            st.fog = c
            BI.mist(c)

    GREY = ((0.205, 0.215, 0.250), (0.110, 0.118, 0.145), (0.190, 0.200, 0.235), 0.0, (0.75, 0.82, 1.0), 0.45, 1.2)
    DUST = ((0.78, 0.58, 0.36), (0.48, 0.36, 0.25), (0.66, 0.48, 0.30), 4.0, (1.0, 0.84, 0.62), 0.10, 0.8)
    DARK = ((0.030, 0.034, 0.056), (0.010, 0.012, 0.026), (0.022, 0.025, 0.040), 0.35, (0.62, 0.74, 1.0), 0.85, 2.2)

    def light(a, b=None, k=0.0, d=(0.35, 0.30, -0.85), big=0.05, x=0.0, e=1.0):
        """One of the three lights, or something between two of them."""
        b = b or a
        lo, hi, fog, s_, col, ex, am = (mix3(p, q, k) if isinstance(p, tuple) else mix(p, q, k) for p, q in zip(a, b))
        st.sky(lo, hi, 1.0), haze(fog)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = s_ * e, col, big
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        sc.view_settings.exposure, st.amb.default_value = ex + x, am

    def key(k, q, e, side=0.7, up=0.5, dist=1.4, size=0.6, col=PALE):
        """A lamp beside the camera: side in radians (+ to the camera's right)."""
        q = V3(q)
        d = V3((cam.x - q.x, cam.y - q.y, 0)).normalized()
        s_ = V3((-d.y, d.x, 0))
        F(k, q + (d * C(side) + s_ * S(side)) * dist + V3((0, 0, up)), q, size, e, col)

    # ---- my room
    BM = tr((M.BEDX, M.BEDY, 0))
    HM = tr(HAND)
    LEAN = tr(NOTE) @ rot(-0.10, 4, "Z") @ rot(-0.16, 4, "X")
    PAGE = tr((0.605, 1.240, 0.7425)) @ rot(-0.05, 4, "Z") @ rot(-G2, 4, "X")

    def room(kind="grey", month=0, lamp=0.0, rain=1.0, left=3.0, quiver=0.0, note=LEAN, who="", bedm=BM, fills=1.0, window=1.0, hand=HM, page=PAGE, hang=0.0, tau=None):
        """My room, what stands in it and what is outside of its window."""
        rm.set(True, t if tau is None else tau, rain, lamp, month)
        bed.put(bedm, who, 1.40)
        street.put(M.VIEW, dict(grey="wet", dust="dry", dark="wet")[kind], mine=False, t=t)
        if hand is not None:
            wi.set(hand, left, quiver)
        if note is not None:
            nt.set(note)
        if page is not None:
            hw.set(page)
        pn.one.matrix_world = tr((0.52, 1.712, 0.9592)) @ rot(0.7, 4, "Z")
        F(0, (0.95, -0.10, 2.15), (0.20, 1.20, 0.80), 0.8, dict(grey=22, dust=16, dark=2.0)[kind] * fills, (1, 0.90, 0.80) if kind != "dark" else COOL)
        F(1, (M.CX, M.Y1 + 0.30, 1.60), (M.CX, 0.0, 0.7), 0.9, dict(grey=30, dust=26, dark=5.0)[kind] * window, dict(grey=(0.80, 0.88, 1.0), dust=GOLD_, dark=(0.62, 0.74, 1.0))[kind])
        if rain > 0:
            ra.set(cam, ahead, t if tau is None else tau, rain, keep=lambda P: P[:, 1] > M.Y1 + 0.14, hang=hang)
        if kind == "dark":
            m["_rain"].default_value, m["_drop"].default_value = 0.40, 0.22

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
    HANG = both(((-0.250, -0.03, 0.80), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)))
    UP = both(((-0.300, -0.080, 1.600), (-0.20, -0.05, 0.98), (0.08, -0.98, 0.02)))
    HIGH = both(((-0.250, -0.060, 1.715), (-0.10, -0.05, 0.99), (0.08, -0.98, 0.02)))
    WIDE = both(((-0.470, -0.150, 1.260), (-0.88, -0.22, 0.42), (-0.30, -0.42, 0.86)))
    DESKH = both(((-0.180, -0.345, 0.925), (0.22, -0.95, -0.10), (0.02, 0.10, -0.99)))
    CUP = both(((-0.062, -0.262, 1.040), (0.30, -0.90, 0.22), (0.42, 0.20, 0.88)))

    def kid(p, x, y, turn=0.0, z=0.0, hands=HANG, signs=("rest", "rest"), how="stand", face=None, lean=0.0, blinks=0.0, **kw):
        for h, q in zip(p.g.hands, signs):
            h.sign(*(q if isinstance(q, tuple) else (q,)))
        kw.setdefault("hint", (0.55, 0.35, -0.60))
        dz = p.off if how == "sit" else -0.248 * p.k if how == "kneel" else 0.0
        X = tr((x, y, z + dz)) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)
        kw["hands"] = own(hands(X) if callable(hands) else hands)(X)
        fc = dict(lids=1 - blink(blinks), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(face or {})
        getattr(p, dict(stand="stand", sit="sit", kneel="kneel")[how])(x, y, turn, z=z, face=fc, lean=lean, **kw)
        if how == "sit" and z > 0.2:
            for lg in p.g.legs:
                lg.location.z += z / p.k
        return X

    def cap(on):
        M.show(M.fam(me.capq), on)
    cap(w not in ("october", "looking", "took", "first", "dance", "flood", "sea", "got2", "undo", "again"))

    def grown(p, x, y, turn=0.0, z=0.0, hands=HANG, lean=0.0, face=None, curls=None, **kw):
        k = getattr(p, "k", 1.0)
        X = tr((x, y, z)) @ rot(turn, 4, "Z")
        fc = dict(lids=1 - blink(1.1), smile=0.0, jaw=0.0, nod=0.0, yaw=0.0)
        fc.update(face or {})
        for h in p.g.hands:
            h.set(*(curls or ((0.20, 0.22, 0.26, 0.30), 0.35)))
        kw.update(hands=own(hands)(X @ rot(lean, 4, "X") @ Matrix.Scale(k, 4)), lean=lean)
        p.pose(X, fc, **kw) if p is mo else p.pose(X, fc, None, **kw)
        return X

    def reading(p, x, y, c=(0.0, -0.345, 1.030), tilt=0.42, lean=0.04, nod=0.26, **kw):
        """The note in both hands."""
        X = tr((x, y, 0)) @ rot(PI, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)
        Mc = tr(X @ V3(c)) @ X.to_3x3().normalized().to_4x4() @ rot(PI, 4, "Z") @ rot(tilt, 4, "X")
        R = Mc.to_3x3()
        H_ = [B.grip(Mc @ V3((s * 0.128, 0.022, -0.062)), (R @ V3((-s * 0.86, 0.0, 0.50))).normalized(), (R @ V3((-s * 0.04, -1.0, 0.02))).normalized()) for s in (1, -1)]
        kid(p, x, y, PI, 0.0, H_, ("open", "open"), lean=lean, nod=nod, **kw)
        return Mc

    def hold(p_, turn=0.0, tilt=0.0):
        """The wooden hand, standing in somebody's hands."""
        return tr(p_) @ rot(turn, 4, "Z") @ rot(tilt, 4, "X")

    hero, wide = HAND, 1.0
    HAN = (HAND[0], HAND[1], 0.90)
    # ================================================================ on my desk this morning
    if w in ("hand", "forget", "last", "forget2"):
        if w == "last":
            a = T("h3_e")
            left = 1 - ease(t, a + 0.40, a + 0.80) if t < a + 0.95 else 3 * ease(t, a + 1.02, a + 1.45)
            k = ease(t, a + 0.95, a + 1.55)                     # the night is over, and so is what I knew
            light(DARK, GREY, k)
            room("grey", lamp=1 - k, left=left, fills=mix(0.10, 1.0, k), window=mix(0.15, 1.0, k))
            m["_rain"].default_value, m["_drop"].default_value = mix(0.40, 0.85, k), mix(0.22, 0.45, k)
            F(2, (0.02, 0.92, 1.10), HAN, 0.3, 1.2 * (1 - k), WARM)
        else:
            light(GREY), room("grey")
        F(3, (0.62, 0.72, 1.20), HAN, 0.4, 2.2, WARM)
        hero, wide = (HAN, 0.8) if w in ("hand", "last") else (NOTE, 0.9)
    elif w in ("note", "desk2", "funny"):
        light(GREY)
        if w == "funny":
            k = ease(t, T("funny1") - 0.05, T("funny1") + 0.35)
            Mc = reading(mp, 0.22, 0.90, c=(0.02, -0.345, 0.980), nod=0.34, head=-0.30 * k, tilt=0.10 * k, face=dict(gaze=(-0.35 * k, -0.35), lids=1.0 - blink(0.9), smile=0.10 + 0.18 * k))
        else:
            q = T("desk1") if w == "note" else T("who2")
            k = ease(t, q - 0.25, q + 0.10)
            Mc = reading(mp, 0.22, 0.90, nod=0.30 - 0.22 * k, head=0.0, face=dict(gaze=(0.0, -0.55 + 0.45 * k), lids=1.0 - blink(0.6), smile=-0.02))
        room("grey", note=Mc, window=0.22, fills=0.8)
        key(2, (0.22, 0.86, 1.20), 3.6, -0.75, 0.30, 0.9, 0.4, PALE)
        hero, wide = (0.22, 0.86, 1.20), 0.9
    elif w in ("who", "who2"):
        light(GREY, x=0.25)
        Mc = reading(mp, 0.22, 0.90)
        room("grey", note=Mc)
        F(2, (-0.40, -0.55, 0.42), (-1.05, 0.55, 0.0), 0.35, 5.0, PALE), F(3, (0.75, 0.10, 0.9), (0.22, 0.90, 0.25), 0.5, 7, PALE)
        k = 0.0 if w == "who" else ease(t, T("who2") - 0.30, T("who2") + 0.70)
        far, near = V3((0.22, 0.90, 0.2)), V3((-0.98, 0.36, 0.02))
        q = ease(t, T("who1") - 0.35, T("who1") + 0.25) if w == "who" else k
        hero, wide = far.lerp(V3((-1.0, 0.45, 0.05)) if w == "who" else near, q), 0.8
    elif w == "up":
        q = t - T("left1")
        light(GREY), room("grey", quiver=0.05 * math.exp(-3.0 * max(0.0, q)) * S(30 * q) if q > 0 else 0.0)
        F(3, (0.60, 0.80, 1.20), HAN, 0.4, 2.4, WARM)
        hero, wide = HAN, 0.8
    elif w == "rain":
        light(GREY), room("grey")
        F(3, (0.90, 1.10, 1.45), (0.52, 1.72, 0.96), 0.3, 2.0, WARM)
        hero, wide = (0.52, 1.75, 1.02), 0.9
    elif w in ("game", "before", "rain3"):                      # me, from outside
        p = mp if w == "rain3" else me
        if w == "game":
            light(GREY), room("grey", window=0.0)
            fc, nod, tilt = dict(smile=-0.14, lids=0.88 * (1 - blink(0.2)), gaze=(0.1, 0.05)), -0.02, 0.10
            HD = (((-0.180, -0.345, 0.925), (0.22, -0.95, -0.10), (0.02, 0.10, -0.99)), ((0.150, -0.215, 1.010), (-0.35, -0.30, 0.88), (-0.45, 0.85, 0.10)))
        elif w == "before":
            k = ease(t, t0 + 0.05, t0 + 1.5)
            light(GREY, DUST, k, d=(-0.30, -0.80, -0.46)), room("grey", left=2.0, rain=0.0, window=0.0)
            rm.pane.set(T("stopped1"), 0.8)
            q = ease(t, T("before1") + 0.55, T("before1") + 1.25)
            fc, nod, tilt, HD = dict(smile=mix(-0.05, 0.75, q), jaw=0.22 * q, lids=1.08 * (1 - blink(0.7)), gaze=(0.05, 0.25)), -0.06 - 0.06 * k, 0.0, DESKH
            F(3, (-0.5, 3.40, 2.60), (0.30, 0.95, 1.18), 0.8, 34 * k, GOLD_)
        else:
            k = ease(t, T("rain2") - 0.15, T("rain2") + 0.45)
            light(GREY), room("grey", left=1.0, window=0.0)
            fc, nod, tilt, HD = dict(smile=mix(0.10, 0.80, k), jaw=0.25 * k, lids=mix(1.05, 0.75, k) * (1 - blink(0.7)), gaze=(0.0, 0.15)), -0.05, 0.0, DESKH
        kid(p, 0.30, 0.95, PI, 0.0, HD, ("open", "fist" if w == "game" else "open"), lean=0.07, nod=nod, tilt=tilt, face=fc)
        if w == "game":
            gv.matrix_world = p.g.hands[1].root.matrix_world @ tr((0, 0, -0.012)) @ rot(PI, 4, "Z") @ Matrix.Scale(0.86, 4)
        F(1, (0.9, 3.60, 2.70), (0.30, 1.00, 1.10), 1.2, 80, PALE)
        m["_drop"].default_value = 1.1
        key(2, (0.30, 0.90, 1.19), 7, -0.5, 0.2, 0.75, 0.40, PALE)
        hero, wide = (0.30, 0.88, 1.18), 0.45
    elif w == "what":
        light(GREY), room("grey", note=None, window=0.75)
        k = ease(t, T("what1") - 0.1, T("what1") + 0.4)
        kid(me, 0.24, 0.93, PI, 0.0, DESKH, ("open", "open"), lean=0.09, nod=0.02, head=0.0, tilt=0.10 * k, face=dict(gaze=(0.0, -0.18), lids=1.05 * (1 - blink(0.4)), smile=0.05 + 0.30 * k))
        key(2, (0.24, 0.80, 1.15), 9, 0.6, 0.35, 0.9, 0.4, PALE)
        hero, wide = (0.24, 1.00, 1.16), 0.7
    # ================================================================ both questions
    elif w in ("ask1", "ask1b", "ask2", "ask2b"):
        if w[3] == "1":
            light(GREY), room("grey")
        else:
            light(DUST, d=(0.30, -0.75, -0.55), e=0.8), room("dust", 1, rain=0.0, left=2.0)
        F(3, (0.62, 0.72, 1.20), HAN, 0.4, 2.2, WARM)
        hero, wide = HAN, 0.8
    elif w in ("wish1", "wish2", "undo"):
        a = T(dict(wish1="million1", wish2="nomore1", undo="made1")[w]) + 0.22
        top = 2.0 if w == "undo" else 3.0
        if w == "undo":
            light(DUST, d=(0.30, -0.75, -0.55), e=0.8), room("dust", 1, rain=0.0, left=top - ease(t, a, a + 0.42))
        else:
            light(GREY), room("grey", left=top - ease(t, a, a + 0.42), quiver=0.02 * S(40 * t) * max(0.0, 1 - abs(t - a) / 0.25))
        F(3, (0.62, 0.72, 1.20) if w != "wish2" else (-0.15, 0.72, 1.20), HAN, 0.4, 2.4, WARM)
        hero, wide = HAN, 0.8
    # ================================================================ a million dollars
    elif w == "one":
        light(GREY), room("grey", left=2.0)
        a = T("got01") + 0.05
        s_, x, y = t - a, 0.165, 1.145
        if s_ < 0:
            z, A_ = 0.7416 + 4.9 * s_ * s_ + 0.010, rot(9 * s_, 4, "X") @ rot(5 * s_, 4, "Y")
        else:
            h = 0.055 * abs(S(PI * min(1.0, s_ / 0.30))) if s_ < 0.30 else 0.014 * abs(S(PI * min(1.0, (s_ - 0.30) / 0.16))) if s_ < 0.46 else 0.0
            tip_ = 1.25 * math.exp(-4.2 * max(0.0, s_ - 0.10)) if s_ < 1.1 else 0.0
            z, A_ = 0.7416 + h + 0.0118 * S(tip_), rot(26 * s_ * math.exp(-1.1 * s_), 4, "Z") @ rot(tip_, 4, "X")
        pn.one.matrix_world = tr((x, y, z)) @ A_
        F(3, (-0.10, 0.80, 1.10), (x, y, 0.76), 0.25, 1.9, WARM), F(2, (0.50, 1.20, 1.00), (x, y, 0.75), 0.15, 0.8, PALE)
        hero, wide = (x, y, min(z, 0.80)), 0.7
    elif w == "pennies":
        light(GREY, x=0.25)
        z = 0.06 + 0.66 * e_ ** 0.9
        room("grey", left=2.0, fills=1.7, note=None if z > 0.70 else LEAN, page=None if z > 0.72 else PAGE)
        pn.set(z, t, 1.0)
        k = 0.5 + 0.5 * S(9 * t)
        kid(me, 0.10, 0.30, face_(cam.x - 0.10, cam.y - 0.30) + 0.10, 0.0, mixh(WIDE, UP, 0.35 + 0.20 * k), ("open", "open"), nod=-0.24, face=dict(lids=1.10, jaw=0.45, smile=0.25, gaze=(0, 0.4)))
        key(2, (0.10, 0.25, 1.15), 22, 0.5, 0.5, 1.3, 0.6, PALE)
        hero, wide = (0.10, 0.25, 1.0), 1.8
    elif w == "tons":
        light(GREY, x=0.42)
        street.put(None, "wet", heap=True, t=t)
        ra.set(cam, ahead, t, 0.7)
        rg.set(t, (X - 4, X + 5, -12.4, -10.0), 0.022, 0.8, 0.2)
        F(0, (X - 5, -14.5, 5.5), (X + 1.5, -5.0, 1.5), 2.5, 620, PALE), F(1, (X + 7.5, -13, 5.0), (X + 1.5, -4.0, 3.0), 2.5, 320, WARM)
        hero, wide = (X + 1.2, -5.0, 2.2), 9.0
    elif w == "got1":
        light(GREY, x=0.20)
        room("grey", left=2.0, fills=1.5, note=None, page=None, hand=None)
        pn.set(0.885 + 0.012 * e_, t, 0.55)
        a = face_(cam.x - 0.16, cam.y - 0.50)
        fist = V3((-0.325, -0.085, 1.415))

        def hl(X):
            R = X.to_3x3().normalized()
            sh, p_ = X @ V3((-0.146, 0.004, 1.25)), X @ fist
            return (TG.fist(0, p_, R @ V3((0, 0, 1)), (p_ - sh).normalized(), me.k), ((0.300, -0.290, 1.075), (0.25, -0.95, 0.12), (0.05, 0.12, -0.99)))
        X_ = kid(me, 0.16, 0.50, a, 0.0, hl, ("fist", "open"), nod=-0.05, tilt=0.06 * S(1.3 * t), face=dict(lids=0.62 * (1 - blink(0.2)), smile=-0.16, gaze=(0, 0)))
        wi.set(hold(X_ @ fist - V3((0, 0, 0.040)), a), 2.0)
        key(2, (0.16, 0.45, 1.20), 11, 0.6, 0.35, 1.0, 0.45, PALE)
        hero, wide = (0.18, 0.40, 1.19), 1.0
    # ================================================================ no more rain
    elif w == "stopped":
        a = T("stopped1") + 0.02
        k = ease(t, a + 0.35, a + 1.15)
        light(GREY, DUST, 0.75 * k, d=(0.55, 0.45, -0.60), x=0.30 * (1 - k))
        street.put(None, "wet", t=t)
        tau = min(t, a)
        fall = max(0.0, t - a - 0.42)
        ra.set(cam, ahead, tau + 1.6 * fall * fall, 1.0 if fall <= 0 else max(0.0, 1 - fall / 0.40), hang=ease(t, a - 0.04, a + 0.10) * (1 - ease(t, a + 0.42, a + 0.50)))
        rg.set(tau, (X - 4, X + 4, -12, -7), 0.022, 1.0 if t < a + 0.12 else max(0.0, 1 - (t - a - 0.12) / 0.5), 0.2)
        F(0, (X - 5, -15, 5), (X, -4, 2), 2.5, 380, PALE)
        hero, wide = (X - 0.3, -4.5, 1.6), 5.0
    elif w in ("won", "best"):
        light(DUST, d=(0.55, 0.50, -0.62), x=0.05), field.set(True)
        P_ = ((me, 0.0, 1.9, 0.0), (tm[0], -1.02, 2.35, 1.1), (tm[1], 0.98, 2.30, 2.3), (tm[2], -0.52, 3.20, 3.0), (tm[3], 0.62, 3.25, 4.4))
        if w == "best":
            P_ = ((me, 0.0, 1.75, 0.0), (tm[1], -0.80, 2.55, 1.1), (tm[2], 0.74, 2.65, 2.3), (tm[0], -1.55, 3.6, 3.0), (tm[3], 1.45, 3.7, 4.4))
        for i, (p, x, y, s_) in enumerate(P_):
            j = abs(S(4.3 * t + s_)) * (0.30 if w == "won" else 0.12 if i else 0.03)
            kid(p, FX + x, y, face_(cam.x - FX - x, cam.y - y) + 0.10 * S(2 * t + s_), j, mixh(UP, HIGH, 0.65 + 0.35 * S(8.6 * t + s_)), ("open" if i % 2 else "fist", "open"), nod=-0.12, tilt=0.10 * S(4.3 * t + s_), blinks=s_,
                face=dict(smile=0.85, jaw=0.35 + 0.20 * S(11 * t + 2 * s_), lids=(0.22 if w == "best" and i == 0 else 0.85)))
        key(0, (FX, 1.9, 1.1), 120, 0.35, 0.7, 3.2, 1.2, PALE)
        hero, wide = (FX, 1.75, 1.15), 2.0
    elif w in ("march", "october"):
        light(DUST, d=(-0.10, -0.75, -0.50), e=0.8, x=0.0 if w == "march" else -0.06), room("dust", 0 if w == "march" else 1, rain=0.0, left=2.0)
        key(2, (1.30, 1.79, 1.62), 2.6, 0.7, 0.2, 0.8, 0.35, GOLD_)
        hero, wide = (1.29, 1.79, 1.62), 1.2
    elif w == "street":
        light(DUST, d=(0.50, 0.55, -0.58)), street.put(None, "dry", t=t, buckets=True)
        kid(tm[2], X + 1.35, -7.05, 0.35, 0.02, HANG, nod=-0.34, blinks=0.9, face=dict(lids=0.75, gaze=(0, 0.6)))
        grown(ol, X - 1.15, -4.9, 0.10, 0.02, nod=0.0, face=dict(nod=-0.36, smile=-0.05))
        hero, wide = (X, -5.5, 1.3), 6.0
    elif w == "lake":
        light(DUST, d=(0.55, 0.45, -0.58)), lake.set(True)
        kid(me, LX + 0.02, -0.50, PI - 0.05, 1.925, HANG, nod=0.10, face=dict())
        hero, wide = (LX, -0.5, 2.3), 4.0
    elif w == "birds":
        light(DUST, d=(0.50, 0.55, -0.58)), street.put(None, "dry", t=t)
        p = V3((X - 3.0, -4.7, 0.0))
        fe.matrix_world = tr((p.x - 0.03, p.y - 0.10, p.z + 0.688)) @ rot(0.6 + 0.10 * S(2.1 * t), 4, "Z") @ rot(0.05 + 0.10 * abs(S(3.7 * t)), 4, "X")
        hero, wide = (p.x, p.y - 0.1, p.z + 0.70), 1.6
    elif w == "looking":
        light(DUST, d=(0.35, 0.40, -0.80)), street.put(None, "dry", t=t, buckets=True)
        k = ease(t, T("look1") - 0.15, T("look1") + 0.35)
        for i, (p, x, y) in enumerate(((me, 0.02, -9.45), (tm[0], -0.95, -9.95), (tm[1], 0.98, -9.75), (tm[2], -0.42, -8.45), (tm[3], 0.55, -10.35))):
            kid(p, X + x, y, face_(cam.x - X - x, cam.y - y) * 0.8, 0.02, HANG, nod=-0.10 - 0.52 * ease(k, 0.06 * i, 0.7 + 0.06 * i), lean=-0.05 * k, blinks=0.7 * i, face=dict(lids=1.0, gaze=(0, 0.5), smile=-0.05))
        for p, x, y in ((mo, -1.30, -8.75), (da, 1.25, -8.55), (ol, 0.30, -7.65)):
            grown(p, X + x, y, face_(cam.x - X - x, cam.y - y) * 0.8, 0.02, lean=-0.05 * k, face=dict(nod=-0.08 - 0.46 * k, smile=-0.04))
        hero, wide = (X, -9.3, 1.2), 4.0
    elif w == "took":
        light(DUST, d=(0.10, -0.80, -0.50), e=0.7)
        k = ease(t, T("took1") - 0.30, T("took1") + 0.20)
        q = ease(t, T("two1") - 0.10, T("two1") + 0.40)
        p_ = V3((0.0, -0.352, mix(0.86, 1.045, k)))
        H_ = tuple((V3(a) + V3((0, 0, p_.z - 1.068)), b, c) for a, b, c in CUP)
        X_ = kid(me, 0.22, 0.88, PI, 0.0, H_, ("hang", "hang"), lean=0.03, nod=0.26 - 0.14 * q, face=dict(gaze=(0.0, -0.5 + 0.35 * q), lids=0.95 * (1 - blink(0.3)), smile=-0.04), hint=(0.78, 0.28, -0.48))
        room("dust", 1, rain=0.0, left=2.0, hand=hold(X_ @ p_, PI + 0.0), window=0.45)
        key(2, (0.22, 0.84, 1.18), 5.5, -0.5, 0.25, 0.9, 0.4, PALE)
        hero, wide = (0.22, 0.75, 1.10), 0.9
    # ================================================================ rain
    elif w in ("first", "dance"):
        a = T("wished3") + 0.62
        k = ease(t, a, a + 0.9) if w == "first" else 1.0
        light(DUST, GREY, 0.85 * k, d=(0.50, 0.55, -0.58), x=0.22 * k), street.put(None, "dry", t=t, buckets=True)
        if w == "first":
            OFF = ((-0.190, -0.440, 1.060), (0.05, -0.985, 0.14), (0.10, 0.12, 0.98))
            X_ = kid(me, X, -9.5, face_(cam.x - X, cam.y + 9.5) - 0.12, 0.0, (OFF, HANG[1]), ("open", "rest"), nod=-0.30 + 0.42 * ease(t, a + 0.02, a + 0.22), head=-0.10, face=dict(gaze=(0.0, 0.5 - 0.9 * ease(t, a, a + 0.15)), lids=1.05 * (1 - blink(0.2)), smile=0.05 + 0.6 * ease(t, a + 0.25, a + 0.8), jaw=0.18 * ease(t, a + 0.25, a + 0.8)))
            p = X_ @ V3((-0.180, -0.530, 1.100))
            s_ = t - a
            if s_ < 0:
                dp.matrix_world = tr((p.x, p.y, p.z + 4.9 * s_ * s_ + 1.2 * abs(s_)))
            elif s_ < 0.16:
                dp.matrix_world = tr((p.x, p.y, p.z + 0.002)) @ Matrix.Diagonal((1 + 9 * s_, 1 + 9 * s_, max(0.12, 1 - 6 * s_), 1))
            if t > a + 0.35:
                ra.set(cam, ahead, t, 0.9 * ease(t, a + 0.35, a + 1.0))
            hero, wide = X_ @ V3((-0.09, -0.35, 1.20)), 1.4
            key(0, (X, -9.5, 1.15), 55, 0.5, 0.5, 2.4, 0.9, PALE)
        else:
            ra.set(cam, ahead, t, 1.0), rg.set(t, (X - 3, X + 3, -13, -8), 0.022, 0.9, 0.16)
            for i, (p, x, y) in enumerate(((me, 0.0, -9.75), (tm[0], -1.05, -9.35), (tm[1], 1.02, -9.25), (tm[2], -0.52, -8.10), (tm[3], 0.62, -7.95))):
                s_ = 1.3 * i
                kid(p, X + x, y, face_(cam.x - X - x, cam.y - y) + 0.45 * S(3.1 * t + s_), 0.22 * abs(S(4.6 * t + s_)), mixh(WIDE, HIGH, 0.55 + 0.35 * S(6 * t + s_)), ("open", "open"), nod=-0.20, tilt=0.12 * S(4.6 * t + s_), blinks=s_, face=dict(smile=0.85, jaw=0.45, lids=0.75))
            for p, x, y, s_ in ((mo, -1.75, -8.25, 0.4), (da, 1.80, -8.05, 1.9)):
                grown(p, X + x, y, face_(cam.x - X - x, cam.y - y) + 0.3 * S(2.6 * t + s_), 0.08 * abs(S(4.6 * t + s_)), both(((-0.330, -0.120, 1.560), (-0.24, -0.10, 0.96), (0.08, -0.96, 0.05))), face=dict(nod=-0.18, smile=0.7, jaw=0.35, lids=0.8), curls=((0.06, 0.05, 0.07, 0.10), 0.2))
            hero, wide = (X, -9.6, 1.15), 3.0
            key(0, (X, -9.4, 1.1), 130, 0.4, 0.8, 3.6, 1.4, PALE)
    elif w == "flood":
        light(GREY, x=0.25)
        z = 0.62 + 0.42 * e_
        bz = z - 0.42 + 0.02 * S(2.3 * t)
        BF = tr((M.BEDX + 0.10, M.BEDY, bz)) @ rot(0.05 * S(1.7 * t), 4, "Y") @ rot(0.03 * S(2.1 * t + 1), 4, "X")
        room("grey", 1, left=1.0, fills=1.5, note=None, page=None, bedm=BF, hand=tr((0.55, 0.55, z - 0.055 + 0.012 * S(3 * t))) @ rot(0.4 + 0.3 * S(1.3 * t), 4, "Z") @ rot(0.45 + 0.12 * S(2.2 * t), 4, "Y"))
        street.put(M.VIEW, "sea", mine=False, t=t, sea=2.95 + z)
        fl.set(z), rg.set(t, (-0.40, 1.60, -1.6, 1.0), z + 0.008, 0.5, 0.12)
        nt.set(tr((0.20, -0.30, z + 0.010)) @ rot(0.9 + 0.2 * S(t), 4, "Z") @ rot(-G2, 4, "X"))
        p = BF @ V3((0.02, 1.02, 0.585))
        kid(me, p.x, p.y, face_(cam.x - p.x, cam.y - p.y) + 0.15, p.z, both(((-0.215, -0.300, 0.900), (0.10, -0.86, 0.42), (0.30, 0.30, 0.90))), ("open", "open"), "kneel", nod=0.08, face=dict(lids=1.12, smile=-0.12, jaw=0.22, gaze=(0, -0.2)))
        key(2, (p.x, p.y, p.z + 0.65), 18, 0.5, 0.4, 1.4, 0.6, PALE)
        hero, wide = (p.x, p.y, p.z + 0.6), 2.0
    elif w in ("sea", "got2"):
        light(GREY, x=0.40), street.put(None, "sea", t=t)
        ra.set(cam, ahead, t, 1.0), rg.set(t, (X - 5, X + 3, -9.5, -3.6), SEA + 0.012, 1.0, 0.24)
        zr = M.RIDGE - 0.255
        RA_ = math.atan2(2.3, 3.1)                              # how steep the roof is
        k = 0.0 if w == "sea" else e_

        def sits(p, x, turn, hands, signs, **kw):
            X_ = kid(p, X + x, -0.02, turn, zr, hands, signs, "sit", **kw)
            laps = sorted((o for o in p.g.root.children if o.name.startswith(p.nm + "_lap")), key=lambda o: o.data.vertices[0].co.x + o.data.vertices[18].co.x)
            for s, o, lg in zip((-1, 1), laps, p.g.legs):       # the soles on the shingles, whichever way they slope under this foot
                h_, a_ = V3((s * 0.084, 0.03, 0.70)), V3((s * 0.084, -0.333, -p.off / p.k + 0.075))
                lo, hi = -0.3, 1.1
                for _ in range(24):
                    q = (lo + hi) / 2
                    c_ = X_ @ (h_ + rot(-q, 3, "X") @ (a_ - h_))
                    lo, hi = (q, hi) if c_.z < 7.725 + math.tan(RA_) * c_.y + 0.082 * p.k / C(RA_) else (lo, q)
                o.matrix_basis = tr(h_) @ rot(-q, 4, "X") @ tr(-h_)
                f_ = math.atan(math.tan(RA_) * C(turn))
                v_ = h_ + rot(-q, 3, "X") @ (a_ - h_) - rot(f_, 3, "X") @ V3((0, 0, -0.625))
                lg.rotation_euler, lg.location = (f_, 0, 0), (0, v_.y, v_.z)
            return X_
        U_, W_ = V3((0.205, -0.270, 1.010)), V3((-0.235, -0.330, 1.000))
        a = 0.0 if w == "sea" else -0.42

        def grips(X):
            R = X.to_3x3().normalized()
            sl, sr = X @ V3((0.146, 0.004, 1.25)), X @ V3((-0.146, 0.004, 1.25))
            return (TG.fist(0, X @ W_, R @ V3((0, 0, 1)), (X @ W_ - sr).normalized(), me.k), TG.fist(1, X @ U_, R @ V3((0, 0, 1)), (X @ U_ - sl).normalized(), me.k))
        X_ = sits(me, 0.20, a, grips, ("fist", "fist"), nod=0.02 + 0.10 * k, head=0.0, face=dict(lids=0.62 * (1 - blink(0.5)), smile=-0.18, gaze=(0, 0)))
        um.set(tr(X_ @ U_) @ rot(0.06 * S(1.2 * t), 4, "Y"))
        wi.set(hold(X_ @ W_ - V3((0, 0, 0.040)), a), 1.0)
        sits(tm[1], 1.18, -0.20 if w == "sea" else -0.45, both(((-0.085, -0.285, 0.880), (0.10, -0.93, -0.22), (0.0, 0.22, -0.97))), ("rest", "rest"), nod=-0.05, blinks=1.2, face=dict(lids=0.8, smile=-0.10))
        sits(tm[2], -0.92, 0.1, both(((-0.085, -0.285, 0.880), (0.10, -0.93, -0.22), (0.0, 0.22, -0.97))), ("rest", "rest"), nod=-0.15, blinks=0.4)
        if w == "sea":
            bt.matrix_world = tr((X - 1.7 + 0.25 * e_, -5.6, SEA - 0.17 + 0.03 * S(1.9 * t))) @ rot(1.15, 4, "Z") @ rot(0.04 * S(1.6 * t), 4, "Y")
            F(0, (X - 5.5, -9, SEA + 5), (X, -1, SEA + 1.8), 2.0, 420, PALE)
        else:
            key(0, (X + 0.2, -0.15, 8.30), 26, -0.5, 0.2, 1.6, 0.7, PALE)
        hero, wide = X_ @ V3((0, -0.1, 1.40)), 5.0 if w == "sea" else 1.3
    # ================================================================ as if I had never
    elif w == "again":
        a = T("again1") + 0.02
        k = ease(t, a - 0.10, a + 0.42)
        light(DUST, GREY, k, d=(0.30, -0.75, -0.55), e=0.8, x=0.12 * k)
        room("dust" if k < 0.02 else "grey", 1 if t < a else 0, rain=k, left=1.0, note=None if t < a else LEAN, window=1.1)
        p = me if t < a else mp
        kid(p, 0.16, 0.72, PI + 0.42 - 0.55 * ease(t, a + 0.12, a + 0.60), 0.0, HANG, nod=-0.02 - 0.10 * k, head=0.0, face=dict(lids=1.05, smile=0.1))
        key(2, (0.16, 0.72, 1.10), 12, 0.5, 0.6, 1.6, 0.7, PALE)
        hero, wide = (0.18, 0.95, 1.05), 2.2
    elif w in ("happy", "still"):
        light(GREY, x=0.38), street.put(None, "wet", t=t)
        ra.set(cam, ahead, t, 1.0), rg.set(t, (X - 3, X + 3, -12.5, -7.5), 0.022, 1.0, 0.18)
        k = 0.0 if w == "happy" else ease(t, T("still1") - 0.45, T("still1") + 0.25)
        j = 0.10 * abs(S(4.4 * t)) if w == "happy" else 0.0
        H_ = mixh(WIDE, HIGH, 0.45 + 0.30 * S(5 * t)) if w == "happy" else mixh(WIDE, HANG, k)
        kid(me, X, -9.6, face_(cam.x - X, cam.y + 9.6) + (0.22 * S(2.4 * t) if w == "happy" else 0.0), 0.02 + j, H_, ("open", "open") if k < 0.6 else ("rest", "rest"), nod=(-0.26 if w == "happy" else mix(-0.20, 0.06, k)),
            face=dict(smile=mix(0.88, -0.12, k), jaw=mix(0.45, 0.0, k), lids=mix(0.30 if w == "happy" else 0.55, 0.98, k) * (1 - blink(0.4)), gaze=(0, mix(0.3, -0.05, k))))
        key(0, (X, -9.6, 1.12), 60 if w == "happy" else 30, 0.5, 0.5, 2.6 if w == "happy" else 1.7, 0.9, PALE)
        F(1, (X - 4, -15, 5), (X, -4, 2), 2.5, 300, COOL)
        hero, wide = (X, -9.68, 1.13), 1.8 if w == "happy" else 1.2
    # ================================================================ at night
    elif w in ("lie", "listen"):
        light(DARK), room("dark", who="kid", left=1.0)
        h = M.BE.quilted("kid")
        KX = M.BE.KX
        q = 0.0 if w == "lie" else 1.0
        Q_ = BM @ M.BE.propped(KX, 1.285 * mp.k, 0.12, 0.0, 1.60, 0.83)
        RH = tuple(((KX + s_ * 0.155, 1.235, float(h(KX + s_ * 0.155, 1.235)) + 0.040), (-s_ * 0.45, -0.88, -0.12), (0.0, 0.12, -0.99)) for s_ in (-1, 1))
        for hh in mp.g.hands:
            hh.sign("rest")
        k = 0.0 if w == "lie" else ease(t, T("listen1") - 0.20, T("listen1") + 0.45)
        mp.stand(Q_.translation.x, Q_.translation.y, 0.0, z=Q_.translation.z, lean=-1.03, nod=0.42, head=mix(0.10, 0.62, k), tilt=0.0, hands=own(RH)(BM), hint=(0.85, -0.30, -0.40), face=dict(lids=1.02 * (1 - blink(0.9)), smile=-0.05, gaze=(mix(0.0, 0.45, k), mix(0.25, 0.10, k))))
        st.bared = [o for q in mp.g.legs for o in M.fam(q) if o.type in ("MESH", "CURVE") and not o.hide_render]
        M.show(st.bared, False)
        e = Q_ @ V3((0, -0.02, 1.43 * mp.k))
        F(2, (-0.35, 1.15, 1.75), tuple(e), 0.35, 4.2, (0.70, 0.80, 1.0)), F(3, (-0.60, 0.45, 1.30), tuple(e), 0.4, 1.8, PALE)
        hero, wide = tuple(e), 1.4 if w == "lie" else 0.9
    elif w == "case":
        light(DARK, x=0.10), room("dark", left=1.0, window=1.4)
        F(2, (0.75, 0.95, 1.55), HAN, 0.3, 0.9, (0.70, 0.80, 1.0))
        hero, wide = (0.30, 1.76, 1.40), 1.3
    elif w == "onelast":
        light(DARK), room("dark", lamp=1.0, left=1.0)
        F(3, (0.62, 0.72, 1.15), HAN, 0.4, 1.6, WARM)
        hero, wide = HAN, 0.8
    elif w == "write":
        light(DARK), room("dark", lamp=1.0, left=1.0, note=None)
        W0 = V3((0.050, 1.210, 0.7425))
        wn.set(tr(W0) @ rot(0.03, 4, "Z") @ rot(-G2, 4, "X"))
        s_ = ease(t, t0 - 0.35, t1 + 0.10)
        q = mix(0.085, 0.600, s_)
        m["_wrote"].default_value = q
        P_ = tr(W0) @ rot(0.03, 4, "Z") @ V3(((-1 + 2 * q) * 0.090, (-1 + 2 * 0.186) * 0.1116 + 0.0035 * S(23 * t), 0.0015))
        d = V3((0.50, -0.38, 0.78)).normalized()
        pc.matrix_world = tr(P_) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        a = rot(0.0, 3, "Z") @ V3((-0.10, -0.465, -0.88)).normalized()
        b = (V3((1, 0, 0)) - a * a.x).normalized()
        A_ = Matrix((a, b, a.cross(b)))
        q_ = V3((-0.55, 0.10, 0.83))
        q_ = (q_ - d * q_.dot(d)).normalized()
        R = Matrix((d, q_, d.cross(q_))).transposed() @ A_
        F_, n_ = R @ V3((0, 0, 1)), R @ V3((0, -1, 0))
        import gloam as GM
        ar.place(B.grip(GM.pinch(ar.h, P_ + d * 0.030, F_, n_, 0.008), F_, n_), cam + V3((0.36, -0.34, -0.36)), (0.8, -0.45, -0.3), 0.27)
        F(3, (-0.25, 0.95, 1.25), (0.08, 1.18, 0.74), 0.3, 1.8, WARM)
        hero, wide = tuple(P_), 0.8
    elif w == "warn":
        light(DARK), room("dark", lamp=1.0, left=1.0)
        k = ease(t, T("warn1") + 0.55, T("warn1") + 1.15)
        kid(mp, 0.22, 0.90, PI, 0.0, DESKH, ("open", "open"), lean=0.10, nod=0.10 + 0.10 * k, head=0.0, face=dict(gaze=(0.0, -0.30), lids=mix(0.95, 0.04, k) * (1 - blink(0.0)), smile=-0.05))
        key(2, (0.22, 0.84, 1.18), 5.0, 0.55, 0.15, 0.9, 0.4, WARM), F(3, (-0.55, 1.35, 1.45), (0.22, 0.86, 1.18), 0.35, 2.4, WARM)
        hero, wide = (0.22, 0.80, 1.17), 0.9
    # ================================================================ whose hand
    elif w == "mine":
        light(GREY)
        room("grey", note=tr((0.505, 1.180, 0.7425)) @ rot(0.035, 4, "Z") @ rot(-G2, 4, "X"), page=tr((0.498, 1.435, 0.7425)) @ rot(-0.03, 4, "Z") @ rot(-G2, 4, "X"), window=0.8)
        F(3, (0.05, 1.05, 1.45), (0.52, 1.30, 0.74), 0.35, 3.0, WARM)
        hero, wide = (0.515, 1.300, 0.743), 0.9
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
    import belfry as BF
    import drizzle as M
    mesh = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    ob = lambda e: mesh(M.fam(e))    # noqa: E731
    grown = lambda p: mesh(BF.objs_(p) if not hasattr(p, "objs") else p.objs())    # noqa: E731
    return dict(me=mesh(q["me"].objs()), pyj=mesh(q["mp"].objs()), **{f"team{i}": mesh(p.objs()) for i, p in enumerate(q["tm"])}, mom=grown(q["mo"]), dad=mesh(q["da"].objs()), old=mesh(q["ol"].objs()),
                wish=ob(q["wi"].root) + mesh([q["wi"].h.ob]), note=[q["nt"].o], glove=ob(q["gv"]), umbrella=ob(q["um"].root), boat=ob(q["bt"]), bed=mesh(q["bed"].all)), ("fill", "dz_rn", "dz_ring", "dz_bead", "dz_trail", "dz_pn", "dz_pour", "dz_se", "dz_flood", "dz_pu", "dz_tide", "dz_crn", "dz_dp")

CAPS = [("forget1-0.55", "b1-0.20", 1690), ("got01-0.35", "penny1-0.30", 1690), ("forget2-0.55", "i2-0.20", 1690), ("mine1-1.00", "end", 1715)]
RIDE = []
CHOICES = [dict(id="c1", title="WHAT DO YOU WISH FOR?", a="A MILLION DOLLARS", b="NO MORE RAIN", wrong="a", rewind="rw1", again="e1-0.10"),
           dict(id="c2", title="TWO WISHES LEFT", a="RAIN", b="TO UNDO THE FIRST WISH", wrong="a", rewind="rw2", again="g1-0.10")]
BLACK = [("got1+1.60", "rw1"), ("got2+1.60", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+1.75", "rw2")]
PAIRS = [("me", "wish"), ("me", "bed"), ("me", "note"), ("me", "glove"), ("me", "umbrella"), ("me", "team0"), ("me", "team1"), ("me", "team2"), ("me", "team3"), ("team0", "team1"), ("team0", "team2"), ("team2", "team3"), ("team1", "umbrella"), ("team2", "umbrella"), ("pyj", "wish"), ("pyj", "bed"), ("pyj", "note"), ("mom", "dad"), ("me", "mom"), ("me", "dad"), ("team0", "mom"), ("note", "wish")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.4, fadein=0.01, **k):
    """Three wishes: bars 0..11 of 1.35 s."""
    return ("tune115", at, to, vol, dict(loop=False, start=0.02 + 1.35 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.6, fadein=0.05, **k):
    """What it costs, bars 0..3 of 3.8 s."""
    return ("low115", at, to, vol, dict(loop=False, start=0.02 + 3.8 * bar, fade=fade, fadein=fadein, **k))


AIR = lambda n, a, b, v, start=0.0, **k: (n, a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MIX = [
    # the hand and what is written about it
    AIR("window115", "0", "game1-0.20", 0.22), tune("0", "b1-0.20", 0.20, 0, 0.3), low("forget1-0.40", "b1-0.10", 0.16, 0, 0.4, 0.3), one("paper115", "b1-0.10", 1.0, 0.44, 0.04),
    tune("b1-0.10", "desk1-0.40", 0.16, 5, 0.4), one("balls115", "who1-0.35", 1.4, 0.34), low("desk1-0.30", "b2-0.10", 0.20, 1, 0.4, 0.3), tune("b2-0.20", "o1-0.10", 0.19, 0, 0.4),
    # a game at noon
    AIR("street115", "game1-0.20", "what1-0.20", 0.18, 2.0), AIR("window115", "what1-0.20", "c1-0.26", 0.20, 5.0), tune("o1-0.10", "c1-0.28", 0.16, 4, 0.1),
    AIR("window115", "c1-0.26", "w1-0.10", 0.15, 1.0), tune("c1-0.28", "w1-0.10", 0.24, 4, 0.1), low("c1-0.10", "w1-0.20", 0.12, 1, 0.3, 0.4),
    # a million, in pennies
    AIR("window115", "w1-0.10", "penny1-0.30", 0.18, 3.0), low("w1-0.08", "got01-0.40", 0.17, 2, 0.3, 0.2), one("fold115", "million1+0.22", 1.6, 0.74), one("penny115", "got01+0.05", 1.35, 0.78, 0.04, fade=0.1),
    one("pennies115", "penny1-0.30", 3.1, 0.62, 0.0, fade=0.3), one("tons115", "tons1-0.30", 3.3, 0.96, 0.0, fade=0.4), low("got1-0.08", "rw1", 0.36, 1, 0.1), one("vhs_rewind", "rw1", 1.6, 0.5),
    # no more rain
    AIR("window115", "rw1", "0+43.14", 0.16, 6.0), low("e1-0.05", "stopped1-0.40", 0.16, 0, 0.3, 0.3), one("fold115", "nomore1+0.22", 1.6, 0.74), AIR("street115", "0+43.14", "stopped1+0.02", 0.30, 4.0), one("stop115", "stopped1+0.02", 2.4, 0.86, 0.30, fade=0.3),
    tune("won1-0.40", "e3-0.20", 0.24, 8, 0.4, 0.05), AIR("dry115", "stopped1+1.30", "0+46.93", 0.07, 6.0), one("won115", "won1-0.44", 2.9, 0.44, 0.0, fade=0.5),
    # and none since
    AIR("dry115", "0+46.93", "f1-0.20", 0.20, 1.0), one("page115", "october1-0.62", 1.25, 0.60, 0.03), low("october1-0.10", "e4-0.10", 0.20, 2, 0.4, 0.2), low("e4-0.05", "f1-0.20", 0.24, 3, 0.4, 0.2),
    AIR("dry115", "f1-0.20", "c2-0.26", 0.13, 5.0), tune("f1-0.10", "c2-0.28", 0.17, 4, 0.2), one("breath_in", "two1-0.30", 1.4, 0.14),
    AIR("dry115", "c2-0.26", "w3-0.10", 0.11, 8.0), tune("c2-0.28", "w3-0.10", 0.24, 4, 0.1), low("c2-0.10", "w3-0.20", 0.12, 3, 0.3, 0.4),
    # rain
    AIR("dry115", "w3-0.10", "wished3+0.60", 0.14, 2.0), one("drop115", "wished3+0.62", 0.9, 0.86, 0.03), one("gush115", "wished3+0.92", 2.3, 0.62, 0.0, fade=0.5), AIR("street115", "wished3+1.60", "0+70.41", 0.26, 3.0), tune("rained1-0.20", "rained2+0.45", 0.24, 8, 0.2),
    one("kids86", "rained1-0.05", 1.3, 0.26, 0.0, fade=0.3), AIR("flood115", "0+70.41", "0+71.56", 0.32, 1.0), one("rise115", "0+70.41", 2.4, 0.54, 0.0, fade=0.4), low("0+70.41", "got2-0.05", 0.24, 3, 0.1, 0.2),
    AIR("flood115", "0+71.56", "rw2", 0.26, 4.0), AIR("silk115", "got2-0.10", "rw2", 0.36), low("got2-0.08", "rw2", 0.34, 1, 0.1), one("vhs_rewind", "rw2", 1.6, 0.5),
    # that morning again
    AIR("dry115", "rw2", "made1+0.60", 0.13, 3.0), low("g1-0.05", "again1-0.30", 0.17, 0, 0.3, 0.3), one("fold115", "made1+0.22", 1.6, 0.74), one("undo115", "again1+0.02", 2.8, 0.84, 1.40, fade=0.4),
    AIR("window115", "again1+0.02", "0+87.34", 0.22, 2.0), tune("rain2-0.30", "h1-0.20", 0.22, 8, 0.5, 0.2),
    # but I still knew
    low("h1-0.20", "night1-0.25", 0.18, 2, 0.4, 0.3), AIR("nightrain115", "0+87.34", "0+92.17", 0.22, 1.0), low("night1-0.20", "h2-0.20", 0.17, 3, 0.4, 0.3), one("bed_creak", "night1+0.10", 1.5, 0.18, 0.0, fade=0.4),
    # the last finger
    AIR("nightrain115", "0+92.17", "i1-0.20", 0.18, 6.0), tune("h2-0.20", "h3-0.20", 0.16, 4, 0.3), one("pencil115", "wrote1-0.30", 1.75, 0.46, 0.0, fade=0.2), low("h3-0.10", "h3_e+0.35", 0.16, 0, 0.3, 0.3),
    one("fold115", "h3_e+0.40", 1.05, 0.92, 0.0, fade=0.12), one("open115", "h3_e+1.02", 1.8, 0.80, 0.0),
    # they were on my desk this morning
    AIR("window115", "i1-0.20", "end", 0.22, 4.0), tune("i1-0.20", "i2-0.20", 0.20, 0, 0.4), low("forget2-0.40", "i2-0.10", 0.16, 1, 0.4, 0.3), one("balls115", "who2-0.35", 1.4, 0.40), low("i2-0.05", "who2+1.20", 0.19, 2, 0.4, 0.3),
    tune("j1-0.10", "mine1-0.42", 0.16, 4, 0.2), one("same115", "mine1+0.05", 1.80, 0.56, 0.04, fade=0.08), low("mine1+0.02", "end", 0.18, 3, 0.05, 0.3),
]
SOUND = dict(drone=[("0", 0.02), ("forget1", 0.06), ("b2", 0.03), ("o1", 0.0), ("w1", 0.05), ("got1", 0.10), ("e1", 0.05), ("stopped1", 0.0), ("october1", 0.07), ("f1", 0.05), ("w3", 0.05), ("forgot1", 0.10), ("g1", 0.06), ("again1", 0.0), ("still1", 0.06), ("h2", 0.05), ("i1", 0.03), ("who2", 0.07), ("mine1", 0.09)],
             booms=[("tons1+0.05", 0.36), ("stopped1+0.04", 0.20), ("october1+0.02", 0.20), ("forgot1-0.60", 0.30), ("again1+0.02", 0.24), ("mine1+0.05", 0.22)], heart=[("c1", "w1-0.10"), ("c2", "w3-0.10")], sting=[])
EP = dict(
    slug="threefingers", look="penny", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=CHOICES,
    gap=0.55,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="This hand grants three wishes. ... The last owner used his third one to forget the first two.", pre=0.30, post=0.45,
             marks={"hand1": "hand", "three1": "three", "last1": "last", "forget1": "forget"}),
        dict(id="b1", text="That's what the note says. ... They were on my desk this morning. I don't know who put them there.", post=0.45, marks={"note1": "note", "desk1": "desk", "who1": "who"}),
        dict(id="b2", text="Three fingers up. Three wishes left.", post=0.50, marks={"up1": "up", "left1": "left"}),
        dict(id="o1", text="It was raining. And I had a game at noon. ... So, what would you wish for?", post=0.45, marks={"rain1": "raining", "game1": "game", "what1": "what"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", gain=1.25, text="So I wished for a million dollars. ... And I got it. ... In pennies.", pre=0.1, post=0.35, marks={"million1": "million", "got01": "got", "penny1": "pennies"}),
        dict(id="w2", text="That's two hundred and fifty tons.", post=0.30, marks={"tons1": "tons"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="So I wished for no more rain. ... And it stopped. Before I'd even finished.", post=0.45, marks={"nomore1": "more", "stopped1": "stopped", "before1": "Before"}),
        dict(id="e2", text="We won. Best day of my life.", post=0.60, marks={"won1": "won", "best1": "Best"}),
        dict(id="e3", text="That was in March. ... Now, it's October. And it hasn't rained since.", post=0.50, marks={"march1": "March", "october1": "October", "since1": "since"}),
        dict(id="e4", text="The lake is gone. The birds are gone. And everybody keeps looking up.", post=0.55, marks={"lake1": "lake", "birds1": "birds", "look1": "looking"}),
        dict(id="f1", text="So I took it out again. Two fingers left.", post=0.45, marks={"took1": "took", "two1": "Two"}),
        dict(id="c2", hold=6.0),
        dict(id="w3", gain=1.2, text="So I wished for rain. ... And it rained. And it rained. ... And it forgot how to stop.", pre=0.1, post=0.35,
             marks={"wished3": "wished", "rained1": "rained", "rained2": "rained@2", "forgot1": "forgot"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="g1", text="So I wished that I had never made a wish. ... And it was that morning again. And it was raining.", post=0.45, marks={"made1": "made", "again1": "again", "rain2": "raining"}),
        dict(id="g2", text="I have never been so happy to miss a game.", post=0.80, marks={"happy1": "happy", "miss1": "miss"}),
        dict(id="h1", text="But I still knew. ... Every night, I lay awake, and listened. In case it stopped.", post=0.60, marks={"still1": "still", "night1": "night", "listen1": "listened", "case1": "case"}),
        dict(id="h2", text="And I had one finger left.", post=0.55, marks={"one1": "one"}),
        dict(id="h3", text="But first, I wrote a note. To warn the next owner.", post=1.70, marks={"first1": "first", "wrote1": "wrote", "warn1": "warn"}),
        dict(id="i1", text="This hand grants three wishes. ... The last owner used his third one to forget the first two.", post=0.45,
             marks={"hand2": "hand", "last2": "last", "forget2": "forget"}),
        dict(id="i2", text="They were on my desk this morning. ... I don't know who put them there.", post=0.75, marks={"desk2": "desk", "who2": "who"}),
        dict(id="j1", text="It's funny, though. ... That looks like my handwriting.", post=0.95, marks={"funny1": "funny", "mine1": "handwriting"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

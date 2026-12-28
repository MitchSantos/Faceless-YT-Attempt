"""Nightmare Minutes EP107, decision: the crooked man of the nursery rhyme, who is only crooked as long as you are straight, and the house he is waiting for. No gore, nobody is hurt.
Rule for the pictures: plum belongs to him: his coat, his hat, the ribbon of his cat. Nothing else is plum. And he is never bent, he only stands at another angle."""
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


# He stands at one and the same angle, always. Down is always down: the lamps, the peas and the three of us show it.
SHOTS = (("0", "only1-0.35", "hook"), ("only1-0.35", "b1-0.25", "only"), ("b1-0.25", "bent1-0.40", "coin"), ("bent1-0.40", "home1-0.35", "bent"), ("home1-0.35", "b2-0.25", "home"),
         ("b2-0.25", "level1-0.75", "pics"), ("level1-0.75", "d1-0.15", "dad"), ("d1-0.15", "b3-0.25", "looks"), ("b3-0.25", "peas1-0.45", "table"), ("peas1-0.45", "b4-0.35", "peas"),
         ("b4-0.35", "b5-0.30", "whole"), ("b5-0.30", "rack1-0.75", "hall"), ("rack1-0.75", "b6-0.25", "rack"), ("b6-0.25", "really1-0.40", "stood"), ("really1-0.40", "c1-0.30", "want"), ("c1-0.30", "w1-0.10", "ask1"),
         ("w1-0.10", "else1-0.35", "tilt"), ("else1-0.35", "me1-0.40", "else"), ("me1-0.40", "m1-0.25", "andme"), ("m1-0.25", "got1-0.10", "better"), ("got1-0.10", "rw1", "got1"), ("rw1", "e1-0.10", "ask1b"),
         ("e1-0.10", "more1-0.60", "kept"), ("more1-0.60", "wait1-1.25", "more"), ("wait1-1.25", "e2-0.25", "wait"), ("e2-0.25", "mouse1-0.55", "cat"), ("mouse1-0.55", "live1-0.75", "mouse"),
         ("live1-0.75", "house1-1.00", "live"), ("house1-1.00", "enough1-1.10", "ours"), ("enough1-1.10", "c2-0.25", "enough"), ("c2-0.25", "w2-0.10", "ask2"),
         ("w2-0.10", "stopped1-0.25", "push"), ("stopped1-0.25", "exact1-0.45", "stopd"), ("exact1-0.45", "m2-0.15", "exact"), ("m2-0.15", "got2-0.10", "justr"), ("got2-0.10", "rw2", "got2"), ("rw2", "f1-0.10", "ask2b"),
         ("f1-0.10", "jumped1-0.55", "low"), ("jumped1-0.55", "f2-0.20", "jump"), ("f2-0.20", "f3-0.25", "fell"), ("f3-0.25", "wrong1-1.05", "came"), ("wrong1-1.05", "cat2-0.60", "wrong"), ("cat2-0.60", "g1-0.25", "out"),
         ("g1-0.25", "used1-0.45", "wall"), ("used1-0.45", "g2-0.25", "used"), ("g2-0.25", "leans1-0.75", "still"), ("leans1-0.75", "do1-0.80", "leans"), ("do1-0.80", "end", "loop"))
HX, DX, FY = 60.0, 90.0, -4.2                                   # as in askew.py
HIS = math.radians(30)                                          # his angle
A5, A6, A7 = 0.35, 0.43, 0.47                                   # the house: when he comes, when he waits, when we have to decide
SPOT = (-0.95, -5.45)                                           # where he stands at the beginning and at the end
IN = (-0.18, 3.75)                                              # where he stands in our hall (in the hall's own frame)
START = ((-0.95, -9.05, 1.34), (0.10, -5.0, 1.24), 32)


def room(X, w, a, p):
    """A point of a leaning room in the world."""
    x, y, z = p[0] - w, p[1], p[2]
    return (X + w + x * math.cos(a) + z * math.sin(a), y, -x * math.sin(a) + z * math.cos(a))


def hall(a, *p):
    return room(HX, 1.0, a, p)


def din(a, *p):
    return room(DX, 1.75, a, p)


def his(base, p, a=HIS):
    """A point in his own frame (turned to us) in the world."""
    x = p[0] - 0.135 * 1.13
    return (base[0] + x * math.cos(a) + p[2] * math.sin(a), base[1] + p[1], base[2] - x * math.sin(a) + p[2] * math.cos(a))


HB = hall(A5, IN[0], IN[1], 0.0)
A1 = ((HX + 0.42, 1.02, 1.42), (HX + 0.62, 3.75, 1.36), 27, 5.0)        # where we stand when we have to decide
A2 = ((1.20, -8.90, 1.50), (1.12, 0.0, 1.95), 26, 0.0)
SEE = ((HX - 0.02, 2.62, 1.66), (HX - 0.05, 1.45, 1.55), 40)            # me, seen from where he stands


def shot(T, t):
    for a, b, k in SHOTS:
        if t < T(b) or k == SHOTS[-1][2]:
            return k, T(a), T(b)


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="notilt"))
    bc = hall(A5, -0.10, 2.35, 0.0)                             # he has come close
    eye, face = his(bc, (0.0, -1.00, 1.70)), his(bc, (0.0, 0.0, 1.70))
    rb = hall(A5, 0.02, 5.30, 0.0)                              # beside the coat rack
    A = dict(
        hook=[("0", *START), ("1", (-0.72, -8.45, 1.36), (0.02, -5.0, 1.30), 33, 2.0)],
        only=[("0", (-0.50, -7.75, 1.42), (-0.38, -5.4, 1.36), 36, 0.0), ("only1+0.10", (-0.48, -7.70, 1.42), (-0.38, -5.4, 1.36), 36, 0.0), ("straight1-0.35", (-0.42, -7.30, 1.48), (-0.34, -5.4, 1.42), 38, 21.0), ("straight1-0.05", (-0.42, -7.28, 1.48), (-0.34, -5.4, 1.42), 38, 21.5),
              ("straight1+0.32", (-0.42, -7.26, 1.48), (-0.30, -5.4, 1.42), 38, 0.0), ("1", (-0.40, -7.05, 1.52), (-0.20, -5.4, 1.48), 38, 0.0)],
        coin=[("0", (-0.98, -3.25, 1.20), (-1.30, -4.75, 1.09), 40), ("1", (-1.08, -3.45, 1.14), (-1.28, -4.75, 1.08), 44)],
        bent=[("0", (-1.25, -4.95, 1.22), (-1.05, -4.05, 0.92), 38), ("1", (-1.25, -4.93, 1.22), (-1.05, -4.05, 0.93), 40)],
        home=[("0", (-1.20, -8.40, 1.55), (0.62, -2.0, 1.42), 30), ("1", (-1.30, -8.80, 1.60), (0.55, -2.0, 1.45), 30)],
        pics=[("0", (DX + 0.35, -0.30, 1.42), (DX + 0.72, 3.4, 1.62), 33), ("1", (DX + 0.45, 0.05, 1.45), (DX + 0.74, 3.4, 1.62), 35)],
        dad=[("0", (DX + 0.55, 1.05, 1.58), (DX + 0.10, 3.4, 1.56), 36), ("1", (DX + 0.50, 1.22, 1.58), (DX + 0.12, 3.4, 1.56), 37)],
        looks=[("0", (DX + 0.36, 2.22, 1.56), (DX + 0.03, 3.35, 1.555), 40), ("1", (DX + 0.34, 2.32, 1.56), (DX + 0.05, 3.35, 1.55), 42)],
        table=[("0", (DX + 0.22, -1.42, 1.62), (DX + 0.15, 2.0, 1.12), 27), ("1", (DX + 0.22, -1.15, 1.56), (DX + 0.15, 2.0, 1.10), 28)],
        peas=[("0", (DX + 0.98, 0.72, 1.18), (DX + 0.42, 1.80, 0.93), 36), ("1", (DX + 1.08, 0.80, 1.14), (DX + 0.54, 1.80, 0.88), 38)],
        whole=[("0", (0.10, -10.8, 1.55), (0.95, 0.0, 2.25), 28), ("1", (0.20, -10.0, 1.55), (0.95, 0.0, 2.20), 28)],
        hall=[("0", (HX + 0.30, -0.95, 1.52), (HX + 0.55, 5.4, 1.42), 29), ("1", (HX + 0.36, 0.70, 1.56), (HX + 0.62, 5.4, 1.50), 32)],
        rack=[("0", (HX + 0.62, 2.95, 1.78), (HX + 0.86, 5.3, 1.66), 36), ("1", (HX + 0.70, 3.25, 1.80), (HX + 0.94, 5.3, 1.70), 38)],
        stood=[("0", (HX + 0.16, -0.10, 1.58), (HX + 0.58, 3.75, 1.36), 27), ("1", (HX + 0.22, 0.10, 1.56), (HX + 0.60, 3.75, 1.36), 28)],
        want=[("0", *SEE), ("1", (HX - 0.02, 2.44, 1.66), (HX - 0.05, 1.45, 1.56), 42, -4.0)],
        ask1=[("0", (HX + 0.38, 0.72, 1.44), *A1[1:3], 0.0), ("1", *A1)],
        ask1b=[("0", *A1), ("1", *A1)],
        tilt=[("0", *A1), ("w1+0.05", *A1), ("there1+0.85", (HX + 0.52, 1.15, 1.44), (HX + 0.62, 3.75, 1.38), 27, 30.0), ("1", (HX + 0.62, 1.75, 1.52), (HX + 0.68, 3.75, 1.46), 28, 30.0)],
        **{"else": [("0", (DX + 0.35, -1.42, 1.62), (DX + 0.52, 2.0, 1.32), 27, 30.0), ("1", (DX + 0.38, -1.20, 1.60), (DX + 0.52, 2.0, 1.30), 28, 30.0)]},
        andme=[("0", (HX - 0.02, 2.62, 1.66), (HX - 0.05, 1.45, 1.51), 37, -30.0), ("1", (HX - 0.02, 2.54, 1.66), (HX - 0.05, 1.45, 1.51), 38, -30.0)],
        better=[("0", eye, face, 27, 23.0), ("m1-0.05", eye, face, 27, 23.0), ("better1-0.12", eye, face, 27.5, 25.5), ("better1+0.16", eye, face, 28, 30.0), ("1", eye, face, 29, 30.0)],
        # seen from the crooked side of things: the room, the lamp and we are turned back by his angle, and the camera with them
        got1=[("0", (HX - 0.62, 0.55, 0.86), (HX - 0.05, 3.3, 0.92), 28, -30.0), ("1", (HX - 0.60, 0.95, 0.88), (HX - 0.05, 3.3, 0.94), 29, -30.0)],
        kept=[("0", (HX - 0.02, 2.62, 1.65), (HX - 0.05, 1.45, 1.55), 40), ("1", (HX - 0.02, 2.50, 1.65), (HX - 0.05, 1.45, 1.56), 41)],
        more=[("0", (HX + 0.44, 0.72, 1.42), (HX + 0.62, 3.75, 1.36), 27), ("1", (HX + 0.44, 0.95, 1.42), (HX + 0.70, 3.75, 1.30), 27)],
        wait=[("0", (-0.30, -10.6, 1.50), (0.75, -1.0, 1.75), 30), ("1", (-0.30, -10.2, 1.50), (0.65, -1.0, 1.70), 30)],
        cat=[("0", (-1.02, -7.05, 0.46), (-0.92, -5.35, 0.28), 38), ("1", (-1.04, -6.80, 0.42), (-0.94, -5.35, 0.26), 41)],
        mouse=[("0", (-1.02, -6.33, 0.17), (-0.985, -5.60, 0.075), 45), ("1", (-1.02, -6.24, 0.15), (-0.985, -5.60, 0.070), 47)],
        live=[("0", (-0.55, -8.55, 1.22), (-0.42, -5.4, 1.06), 33), ("1", (-0.52, -8.25, 1.24), (-0.40, -5.4, 1.08), 33)],
        ours=[("0", (0.55, -9.9, 1.50), (1.35, 0.0, 2.35), 28), ("house1+0.70", (0.62, -8.8, 1.45), (1.32, 0.0, 2.10), 28), ("1", (0.72, -5.6, 1.32), (1.12, 0.0, 1.45), 29)],
        enough=[("0", (-1.15, -9.55, 1.62), (0.45, -2.0, 1.75), 31), ("1", (-1.10, -9.25, 1.62), (0.48, -2.0, 1.76), 31)],
        ask2=[("0", (1.20, -9.30, 1.50), *A2[1:]), ("1", *A2)],
        ask2b=[("0", *A2), ("1", *A2)],
        push=[("0", (5.75, -3.20, 1.52), (3.02, 1.10, 1.22), 31), ("1", (5.60, -3.00, 1.48), (3.02, 1.10, 1.24), 32)],
        stopd=[("0", (4.70, -3.10, 1.40), (3.30, 0.90, 1.28), 33), ("1", (4.64, -3.00, 1.38), (3.30, 0.90, 1.30), 34)],
        exact=[("0", (0.75, -8.10, 1.42), (1.30, -0.6, 1.72), 30), ("1", (0.80, -7.40, 1.40), (1.32, -0.6, 1.66), 30)],
        justr=[("0", (0.95, -3.95, 1.52), (1.52, 0.0, 1.48), 33), ("1", (1.02, -3.55, 1.54), (1.54, 0.0, 1.52), 34)],
        got2=[("0", (0.30, -8.60, 1.60), (1.15, 0.0, 1.75), 28), ("1", (0.28, -9.00, 1.62), (1.15, 0.0, 1.78), 28)],
        low=[("0", (DX + 0.72, -1.42, 1.74), (DX + 1.02, 2.4, 1.42), 26), ("1", (DX + 0.80, -1.20, 1.70), (DX + 1.10, 2.4, 1.38), 27)],
        jump=[("0", (DX + 1.02, -0.55, 1.48), (DX + 1.42, 2.4, 1.20), 28), ("1", (DX + 1.02, -0.50, 1.48), (DX + 1.42, 2.4, 1.20), 28)],
        fell=[("0", (2.10, -11.6, 1.62), (2.95, 0.0, 2.05), 26), ("1", (2.20, -11.2, 1.60), (3.35, 0.0, 1.80), 26)],
        came=[("0", (HX + 2.42, 0.70, 1.22), (HX + 2.28, 4.9, 0.98), 27), ("1", (HX + 2.40, 1.05, 1.20), (HX + 2.30, 4.6, 0.98), 28)],
        wrong=[("0", (HX + 2.38, 1.45, 1.16), (HX + 2.34, 4.2, 0.96), 28), ("1", (HX + 2.36, 1.62, 1.12), (HX + 2.32, 4.2, 0.86), 28)],
        out=[("0", (0.88, -5.25, 1.36), (2.62, -1.2, 0.72), 24), ("mouse2-0.55", (0.86, -5.20, 1.30), (2.50, -1.4, 0.66), 24), ("mouse2+0.30", (0.82, -5.25, 1.25), (2.05, -1.5, 0.92), 24), ("1", (0.82, -5.15, 1.22), (2.00, -1.5, 0.92), 24.5)],
        wall=[("0", (DX + 3.02, -1.45, 1.80), (DX + 3.05, 2.0, 1.32), 25), ("1", (DX + 3.02, -1.15, 1.74), (DX + 3.05, 2.0, 1.28), 26)],
        used=[("0", (DX + 2.98, 0.60, 1.26), (DX + 3.10, 2.35, 1.10), 38), ("1", (DX + 2.99, 0.68, 1.26), (DX + 3.10, 2.35, 1.10), 39)],
        still=[("0", (-4.95, -9.9, 1.50), (-5.00, -5.0, 1.25), 29), ("1", (-4.00, -9.9, 1.50), (-4.00, -5.0, 1.25), 29)],
        leans=[("0", (-3.05, -7.55, 1.52), (-2.62, -5.4, 1.42), 36), ("1", (-2.98, -7.25, 1.54), (-2.60, -5.4, 1.46), 37)],
        loop=[("0", (-1.05, -9.35, 1.33), (0.10, -5.0, 1.22), 32), ("1", *START)],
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
    import askew as M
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
    st.make = dict(house=lambda: M.House(m), garden=lambda: M.Garden(m), hall=lambda: M.Hall(m), din=lambda: M.Dining(m), him=lambda: M.Him(m), me=lambda: M.me_(m), dad=lambda: M.dad_(m), mom=lambda: M.mom_(m), cat=lambda: M.cat_(m), mouse=lambda: M.mouse_(m),
                   level=lambda: M.level(m), coin=lambda: M.coin(m), jacket=lambda: M.jacket(m), al=lambda: M.sleeve(m, "ak_al", -1), ar=lambda: M.sleeve(m, "ak_ar", 1), glint=lambda: M.SA.Glint(m), puff=lambda: M.E.Puffs("ak_puff", 14, 1.2), smoke=lambda: M.E.Puffs("ak_smk", 7, 1.2))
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


WARM, PALE, COLD, HONEY = (1.0, 0.78, 0.52), (1.0, 0.92, 0.82), (0.62, 0.76, 1.0), (1.0, 0.62, 0.28)


def animate(st, f):
    import birch as BI
    import askew as M
    from mathutils import Matrix, Vector as V3
    PI, S, C, G2 = math.pi, math.sin, math.cos, math.pi / 2
    tr, rot, B = Matrix.Translation, Matrix.Rotation, M.B
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    if w in ("ask1", "ask1b"):
        t = min(t, T("c1")) if w == "ask1" else T("c1")         # the picture stands still while we think
    if w in ("ask2", "ask2b"):
        t = min(t, T("c2")) if w == "ask2" else T("c2")
    if w == "loop":                                             # the last picture is the one before the first
        t, w = t - T("end"), "hook"
    u = t - t0 if t >= 0 else t
    cam = V3(f["cam"].translation)
    sc, m = st.sc, st.m
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
        calm()
    if not hasattr(st, "says"):
        st.says = {k: BI.words("notilt", [k]) for k in ("d1", "m1", "m2")}
    g = st.got
    hs, gd, hl, dn, him, me, da, mo, ct, ms = (g[k] for k in ("house", "garden", "hall", "din", "him", "me", "dad", "mom", "cat", "mouse"))
    lev, bub = g["level"]
    # ---- everything away
    him.hide(), me.hide(), ms.set(), dn.peaset(), g["glint"].set(), g["puff"].hide(), g["smoke"].hide(), g["al"].place(), g["ar"].place()
    da.pose(M.FAR, dict(lids=1, smile=0, jaw=0), True), mo.pose(M.FAR, dict(lids=1, smile=0, jaw=0, gaze=(0, 0)))
    ct.pose(M.FAR, "sit")
    ct.bow.matrix_world = lev.matrix_world = g["coin"].matrix_world = g["jacket"].matrix_world = M.FAR
    hall_ = w in ("hall", "rack", "stood", "want", "ask1", "ask1b", "tilt", "andme", "better", "got1", "kept", "more", "came", "wrong")
    din_ = w in ("pics", "dad", "looks", "table", "peas", "else", "low", "jump", "wall", "used")
    hl.set(hall_), dn.set(din_), hs.set(not (hall_ or din_)), gd.set(not (hall_ or din_))
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.3) - 1.7) / 0.085)    # noqa: E731
    lips = lambda k: BI.talk(st.says[k], t) if T(k) - 0.05 <= t <= T(k + "_e") + 0.10 else 0.0    # noqa: E731

    # ---- light
    def haze(c):
        if st.__dict__.get("fog") != c:
            st.fog = c
            BI.mist(c)

    def sun(e, col, d, big=0.05):
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, col, big
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def dusk(x=0.35, e=2.6, d=(0.75, 0.45, -0.42)):
        """The sun is low; it comes from behind us on the left."""
        st.sky((0.92, 0.52, 0.30), (0.150, 0.190, 0.320), 1.0)
        st.amb.default_value = 1.0
        sun(e, (1.0, 0.66, 0.38), d, 0.04)
        sc.view_settings.exposure = x
        haze((0.55, 0.36, 0.27))

    def day(x=0.10):
        st.sky((0.80, 0.84, 0.84), (0.26, 0.46, 0.74), 1.0)
        st.amb.default_value = 0.85
        sun(4.2, (1.0, 0.93, 0.80), (0.62, 0.42, -0.62), 0.02)
        sc.view_settings.exposure = x
        haze((0.58, 0.66, 0.68))

    def indoors(x=0.50, b=0.75):
        st.sky((0.30, 0.28, 0.26), (0.30, 0.28, 0.26), 1.0)
        st.amb.default_value = b
        sun(0.0, (1, 1, 1), (0, 0, -1))
        sc.view_settings.exposure = x
        haze((0.30, 0.28, 0.25))

    def key(k, q, e, side=0.7, up=0.7, dist=1.9, size=0.7, col=PALE):
        """A lamp beside the camera: side in radians (+ to the camera's right)."""
        q = V3(q)
        d = V3((cam.x - q.x, cam.y - q.y, 0)).normalized()
        s = V3((-d.y, d.x, 0))
        F(k, q + (d * C(side) + s * S(side)) * dist + V3((0, 0, up)), q, size, e, col)

    # ---- hands and people
    def hand(X, p, F_, n):
        R = X.to_3x3().normalized()
        return B.grip(X @ V3(p), (R @ V3(F_)).normalized(), (R @ V3(n)).normalized())

    def own(L):
        """Hands in somebody's own frame, own right first."""
        return lambda X: tuple(None if q is None else q if isinstance(q, Matrix) else hand(X, *q) for q in L)

    def man(x, y, turn=0.0, a=HIS, z=None, **kw):
        z = M.gz1(x, y) if z is None else z
        kw.setdefault("lids", 1 - blink(0.9))
        him.set(x, y, turn, a, z, **kw)
        return him.M

    def indoor(x, y, turn=0.0, a=HIS, **kw):
        """He in the hall, on the floor as it is."""
        p = hl.at((x, y, 0))
        return man(p.x, p.y, turn, a, p.z, **kw)

    def kid(x, y, turn=0.0, z=None, hands=None, signs=("rest", "rest"), specs=0.13, sit=False, **kw):
        z = M.gz1(x, y) if z is None else z
        fc = dict(lids=1 - blink(), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(kw.pop("face", {}))
        for h, q in zip(me.g.hands, signs):
            h.sign(q)
        me.gl.rotation_euler.y = specs
        kw.setdefault("hint", (0.55, 0.35, -0.60))
        f_ = me.sit if sit else me.stand
        if hands:
            k = tr((x, y, z + (me.off if sit else 0.0))) @ rot(turn, 4, "Z") @ rot(kw.get("lean", 0.0), 4, "X") @ Matrix.Scale(me.k, 4)
            kw["hands"] = own(hands)(k)
        return f_(x, y, turn, z=z, face=fc, **kw)

    SEAT = dict(drop=0.40, feet=((-0.12, -0.38, 0.0, 0.0), (0.12, -0.38, 0.0, 0.0)))
    LAPS = (((-0.13, -0.36, 0.80), (0.12, -0.96, -0.12), (0, 0.10, -0.99)), ((0.13, -0.36, 0.80), (-0.12, -0.96, -0.12), (0, 0.10, -0.99)))

    def big(who, x, y, turn=0.0, z=None, hands=None, roll=0.0, walk=None, **kw):
        """Dad or Mom. roll: they lean against the slope."""
        z = M.gz1(x, y) if z is None else z
        X = tr((x, y, z)) @ rot(roll, 4, "Y") @ rot(turn, 4, "Z")
        fc = dict(lids=1 - blink(1.1 if who is da else 2.2), smile=0.1, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(kw.pop("face", {}))
        if walk is not None:
            kw = dict(M.BT.stride(walk, who.K if hasattr(who, "K") else 1.0), **kw)
        k = 1.02 if who is da else 1.0
        kw["hands"] = own(hands)(X @ Matrix.Scale(k, 4)) if hands else kw.get("hands", (None, None))
        for h, c in zip(who.g.hands if hasattr(who, "g") else who.hands, kw.pop("curl", (None, None))):
            h.set(*(c or ((0.22, 0.26, 0.30, 0.36), 0.25)))
        who.pose(X, fc, True, **kw) if who is da else who.pose(X, fc, **kw)
        return X

    def indin(who, x, y, turn=0.0, **kw):
        p = dn.at((x, y, 0))
        return big(who, p.x, p.y, turn, p.z, **kw)

    def cat(x, y, turn=0.0, z=None, a=HIS, how="sit", **kw):
        z = M.gz1(x, y) if z is None else z
        kw.setdefault("tail", 0.5 * S(1.7 * t))
        kw.setdefault("lids", 1 - blink(0.3))
        kw.setdefault("breath", 0.5 + 0.5 * S(2.2 * t))
        ct.pose(tr((x, y, z)) @ rot(a, 4, "Y") @ tr((-0.05, 0, 0)) @ rot(turn, 4, "Z"), how, **kw)
        ct.bow.matrix_world = ct.neck.matrix_world @ tr((0, 0, 0.03))

    def mouse(X, **kw):
        kw.setdefault("lids", 1 - blink(2.0))
        ms.set(X @ Matrix.Scale(0.115, 4), sway=0.4 * S(2.1 * t), **kw)

    def smoke(a, n=1.0):
        """The chimney does not mind either."""
        q0 = hs.M(a) @ V3((hs.ch.x, hs.ch.y, 5.82))
        for i in range(7):
            v = (0.22 * t + i / 7) % 1.0
            g["smoke"].set(i, q0 + V3((0.9 * v * v + 0.10 * S(9 * i + 2 * v), 0.2 * v, 2.1 * v)), cam, 0.10 + 0.50 * v, 0.20 * n * S(PI * v) ** 0.7, (0.86, 0.80, 0.78))
    creak = lambda a, b, p, q: p + (q - p) * ease(t, T(a) if isinstance(a, str) else a, T(b) if isinstance(b, str) else b)    # noqa: E731
    hero, wide = (0.0, 0.0, 1.3), 1.0
    OPENP = ((-0.30, -0.20, 1.30), (-0.45, -0.35, 0.82), (0.25, -0.95, 0.15))
    HIPS = tuple(((s * 0.205, 0.02, 0.915), (-s * 0.55, -0.72, -0.25), (-s * 0.72, 0.60, -0.1)) for s in (-1, 1))

    # ================================================================ don't tilt your phone
    if w == "hook":
        dusk()
        hs.set(True, G2, 0.0, 1.0), smoke(G2)
        # he takes off his hat to us, and puts it back
        q = ease(t, 0.55, 0.95) * (1 - ease(t, 2.05, 2.5))
        v = ease(t, 0.18, 0.55) * (1 - ease(t, 2.5, 2.95))
        X = him.frame(*SPOT, 0.12, HIS, M.gz1(*SPOT)) @ Matrix.Scale(him.k, 4)
        rest = hand(X, (-0.262, -0.03, 0.80), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05))
        brim = hand(X, (-0.215, -0.120, 1.545), (0.35, -0.05, 0.94), (0.75, 0.62, -0.20))
        HAT = X @ tr((0, 0.002, him.g.zs + 0.261)) @ rot(0.10, 4, "X")
        off = X @ tr((-0.105, -0.315, 1.135)) @ rot(0.98, 4, "X") @ rot(0.25, 4, "Z") @ HAT.inverted() @ brim
        mix = lambda A_, B_, k: tr(A_.translation.lerp(B_.translation, k)) @ A_.to_quaternion().slerp(B_.to_quaternion(), k).to_matrix().to_4x4()    # noqa: E731
        H0 = tr(X.to_3x3() @ V3((-0.05, -0.17, 0.03)) * S(PI * q)) @ mix(mix(rest, brim, v), off, q)      # round the nose, not through it
        him.set(*SPOT, 0.12, HIS, M.gz1(*SPOT), smile=0.45 + 0.35 * v, lids=1 - blink(0.9), gaze=(-0.05, 0.0), nod=0.07 * q, hands=lambda X_: (H0, None))
        him.g.hands[0].set((0.25 + 0.35 * v, 0.28 + 0.38 * v, 0.32 + 0.40 * v, 0.38 + 0.42 * v), 0.25 + 0.35 * v)
        if v > 0.98:                                            # the hat is in his hand
            him.p.hat.matrix_world = H0 @ brim.inverted() @ him.p.crown()
        cat(-1.62, -5.62, 0.25, head=(0.2 * S(0.9 * t), 0.0, 0.0))
        key(0, (-0.5, -5.4, 1.5), 130, 0.75, 1.0, 3.0, 1.0)
        F(1, (1.2, -7.6, 3.6), (4.2, 0.0, 1.6), 1.6, 190, PALE)
        hero, wide = (-0.35, -5.5, 1.6), 3.0
    elif w == "only":
        dusk()
        hs.set(True, G2, 0.0, 1.0), smoke(G2)
        q = ease(t, T("only1") + 0.2, T("straight1") - 0.35)
        r = ease(t, T("straight1") + 0.02, T("straight1") + 0.35)
        man(*SPOT, 0.12, smile=0.45 + 0.45 * q - 0.75 * r, lids=1.0 + 0.22 * q - 0.25 * r - blink(2.6), gaze=(-0.05, 0.0), nod=0.02 + 0.10 * r)
        key(0, (-0.4, -5.4, 1.6), 60, 0.75, 0.8, 1.9, 0.7), F(1, (1.2, -7.6, 3.6), (4.2, 0.0, 1.6), 1.6, 190, PALE)
        hero, wide = (0.0, -5.55, 1.62), 2.2

    # ================================================================ the coin
    elif w == "coin":
        day()
        hs.set(True, 0.0), gd.set(True, True)
        q = ease(t, T("coin1") + 0.15, T("coin1") + 0.75)
        c = M.COIN + V3((0, 0, M.gz1(-1.30, FY)))
        X = tr((-1.34, -4.74, M.gz1(-1.34, -4.74))) @ rot(PI - 0.12, 4, "Z") @ rot(0.12 + 0.05 * q, 4, "X") @ Matrix.Scale(me.k, 4)
        P_ = V3(c).lerp(X @ V3((-0.24, -0.20, 1.02)), 1 - q)
        d = V3((0.10, 0.96, -0.18)).normalized()
        H0 = B.grip(P_ - d * 0.150 + V3((0, 0, 0.018)), d, V3((0.0, -0.18, -0.98)))
        kid(-1.34, -4.74, PI - 0.12, hands=[None, None], signs=("point", "rest"), lean=0.12 + 0.05 * q, nod=0.22, face=dict(lids=1.12 - blink(), gaze=(0.0, -0.55), smile=0.15 + 0.3 * q, jaw=0.18 * q)) if q <= 0.0 else \
            kid(-1.34, -4.74, PI - 0.12, hands=[H0, None], signs=("point", "rest"), lean=0.12 + 0.05 * q, nod=0.22, face=dict(lids=1.12 - blink(), gaze=(0.0, -0.55), smile=0.15 + 0.3 * q, jaw=0.18 * q))
        v = t - T("coin1") + 0.15
        if 0 < v < 0.8:
            g["glint"].set(c + V3((0.006, 0.012, 0.012)), cam, 0.030 * S(PI * v / 0.8), 0.8 * v)
        F(0, (-0.3, -3.3, 2.1), (-1.3, -4.7, 1.2), 0.8, 22, PALE)
        hero, wide = (-1.27, -4.45, 1.06), 1.6
    elif w == "bent":
        day()
        hs.set(True, 0.0)
        h = g["ar"]
        R3 = f["cam"].to_3x3().normalized()
        c = cam + R3 @ V3((0.012 + 0.006 * S(2.1 * u), 0.010, -0.250))
        Fh, nh = R3 @ V3((-0.56, 0.66, -0.50)).normalized(), R3 @ V3((-0.66, -0.10, 0.74)).normalized()
        nh = (nh - Fh * nh.dot(Fh)).normalized()
        W_ = M.GM.pinch(h.h, c, Fh, nh, 0.004)
        Wm = B.grip(W_, Fh, nh)
        h.place(Wm, cam + R3 @ V3((0.26, -0.36, 0.06)), hint=tuple(R3 @ V3((0.6, -0.75, 0.2))), L=0.27)
        up = (R3 @ V3((0.10, 0.80, 0.58))).normalized()
        a = 0.35 * S(2.4 * u)
        Q_ = V3((0, 0, 1)).rotation_difference((R3 @ V3((S(a), 0.55, 0.80))).normalized()).to_matrix().to_4x4()
        g["coin"].matrix_world = tr(c + up * 0.010) @ Q_ @ rot(0.6, 4, "Z")
        v = t - T("bent1") + 0.05
        if 0 < v < 0.7:
            g["glint"].set(c + up * 0.018 + R3 @ V3((0.008, 0, 0.01)), cam, 0.012 * S(PI * v / 0.7), 0.8 * v)
        F(0, cam + R3 @ V3((-0.35, 0.35, 0.05)), c, 0.25, 0.45, PALE)
        hero, wide = tuple(c), 0.5
    elif w == "home":
        day()
        hs.set(True, 0.0), smoke(0.0)
        s_ = 1.05 * u + 0.15
        y = -3.55 + s_
        kid(M.wayx(y), y, PI, z=M.gz1(0.9, y) + 0.016 * abs(S(s_ / 0.31 * G2)), step=s_)
        man(-1.28, -5.35, PI - 0.55, lids=1.0, smile=0.4)      # he has seen it, too
        F(0, (-2.6, -8.4, 2.4), (-0.9, -5.3, 1.4), 1.0, 60, PALE)
        hero, wide = (M.wayx(y), y, 1.0), 3.0

    # ================================================================ first the pictures, then the table
    elif w in ("pics", "dad", "looks"):
        indoors()
        P_ = 0.20
        dn.set(True, 0.05, 34.0, 0.02 * S(1.8 * t), P_)
        nail = dn.at((0.06, M.DD - 0.004, 1.98))
        R_ = rot(0.05 + P_, 4, "Y")
        X = tr(nail) @ R_ @ tr((0, -0.018, -0.09 - 0.34 - 0.034))    # right under the first picture
        if w == "pics":
            q = ease(t, T("pictures1") + 0.1, T("crooked1") + 0.2)
            indin(mo, -0.62, 2.72, PI - 0.55, hands=HIPS, hint=(0.92, -0.30, -0.25), tilt=-0.22 * q, face=dict(smile=-0.1, yaw=0.30, gaze=(0.2, 0.3)))
            p = dn.at((0.98, 2.62, 0))
            kid(p.x, p.y, PI + 0.55, z=p.z, head=-0.25, nod=-0.16, tilt=0.30 * q, face=dict(smile=0.05, gaze=(0, 0.4)))
            key(0, (DX + 0.3, 2.7, 1.5), 32, -0.5, 0.8, 2.0, 1.0)
            hero, wide = (DX + 0.6, 3.2, 1.6), 3.0
        else:
            k = ease(t, t0 + 0.05, T("level1") + 0.10) if w == "dad" else 1.0
            X = tr((0, -0.55 * (1 - k), -0.22 * (1 - k))) @ X @ rot((1 - k) * 0.6, 4, "Y")
            lev.matrix_world = X
            bub.location.x = 0.024 * S(9 * (1 - k)) * (1 - k) + 0.0010 * S(3 * t)
            hd = [B.grip(X @ V3((s * 0.205 + (0.0 if s > 0 else 0.0), -0.085, -0.050)), (X.to_3x3() @ V3((-s * 0.10, 0.80, 0.55))).normalized(), (X.to_3x3() @ V3((-s * 0.80, -0.32, 0.42))).normalized()) for s in (-1, 1)]
            p = dn.at((-0.42, 2.86, 0))
            lk = 0.0 if w == "dad" else 1.0
            big(da, p.x, p.y, PI - 0.75, p.z, hands=(None, None), lean=0.05, face=dict(smile=0.15 + 0.75 * lk * (1 - 0.6 * lips("d1")), jaw=lips("d1"), yaw=0.18 - 1.05 * lk, nod=-0.02 if lk else 0.06, gaze=(-0.25 * lk, 0.0), lids=1 - blink(0.4) + 0.05), curl=(((0.50, 0.55, 0.60, 0.66), 0.45),) * 2) if False else None
            q = tr((p.x, p.y, p.z)) @ rot(PI - 0.75, 4, "Z")
            da.g.hands[0].set((0.62, 0.66, 0.70, 0.76), 0.45), da.g.hands[1].set((0.62, 0.66, 0.70, 0.76), 0.45)
            da.pose(q, dict(smile=0.15 + 0.60 * lk, jaw=lips("d1"), yaw=0.15 - 1.15 * lk, nod=-0.02, gaze=(-0.25 * lk, 0.0), lids=1.04 - blink(0.4)), True, hands=(hd[1], hd[0]), hint=(0.60, 0.25, -0.70), lean=0.03)
            if w == "dad":
                p = dn.at((0.86, 2.55, 0))
                kid(p.x, p.y, PI + 0.75, z=p.z, head=0.10, nod=-0.14, tilt=0.16, face=dict(smile=-0.1, gaze=(0, 0.3)))
            key(0, tuple(X @ V3((-0.25, 0, 0.1))), 14 if w == "dad" else 8, 0.55, 0.6, 1.5, 0.7)
            hero, wide = tuple(X.translation), 1.6 if w == "dad" else 1.1
    elif w in ("table", "peas"):
        indoors()
        a = 0.14
        dn.set(True, a, 34.0, 0.03 * S(1.6 * t), 0.24)
        F_ = dn.F
        seat = lambda x, y, r=0.0: F_ @ V3((x, y, 0))    # noqa: E731
        # peas: they leave the plate one after the other, roll down the table and over the edge
        L = []
        rg = random.Random(3)
        pl = (0.05, 0.14)
        go = T("table1") - 0.1
        for i in range(34):
            r, b = 0.062 * math.sqrt(rg.random()), 2 * PI * rg.random()
            x0, y0 = pl[0] + r * C(b), pl[1] + r * S(b)
            s = t - go - 0.115 * i
            if s <= 0:
                L.append(F_ @ V3((x0, y0, 0.756 + 0.0125 + 0.0104 * (i % 3 == 0))))
                continue
            d = 0.30 * s + 0.55 * s * s                         # how far it has rolled
            x, y = x0 + d, y0 + 0.35 * d * (rg.random() - 0.45)
            if x < 0.80:
                rim = 0.013 * max(0.0, 1 - abs(x - pl[0] - 0.115) / 0.03)
                L.append(F_ @ V3((x, y, 0.756 + 0.0066 + rim)))
            else:
                e_ = (-0.30 + math.sqrt(0.09 + 2.2 * (0.80 - x0))) / 1.10
                v = s - e_
                q = F_ @ V3((0.80, y0 + 0.35 * (0.80 - x0) * (y - y0) / max(d, 1e-6) / 0.35, 0.756)) + V3((1.15 * v, 0, -4.9 * v * v))
                L.append(q if q.z > 0.02 else V3((0, 0, -300)))
        dn.peaset(L)
        p = seat(0.05, 0.60)
        lk = ease(t, go, go + 0.5)
        ph = (t * 1.7) % 1.0                                    # his eyes go with them
        kid(p.x, p.y, 0.0, z=p.z + 0.085, sit=True, hands=(((-0.150, -0.300, 1.005), (0.35, -0.90, 0.10), (0.10, 0.10, -0.99)), ((0.150, -0.300, 1.005), (-0.35, -0.90, 0.10), (-0.10, 0.10, -0.99))),
            hint=(0.92, 0.25, -0.35), lean=0.06, nod=0.20 * lk + 0.04, head=(0.10 + 0.42 * ph) * lk, face=dict(gaze=(0.3 * lk * ph, -0.35 * lk), smile=-0.15 - 0.2 * lk, lids=1.05 - blink()))
        X = tr(seat(-0.90, 0.0)) @ rot(G2, 4, "Z")
        fk = 0.5 + 0.5 * S(3.1 * t)
        da.g.hands[0].set((0.30, 0.34, 0.38, 0.44), 0.35), da.g.hands[1].set((0.30, 0.34, 0.38, 0.44), 0.35)
        da.pose(X, dict(smile=0.35, jaw=0.10 * abs(S(5 * t)), lids=1 - blink(1.1), yaw=-0.30, nod=0.10), True, hands=own((((-0.20, -0.36, 0.83), (0.40, -0.90, 0.05), (0.05, 0.10, -0.99)), ((0.20, -0.36, 0.83), (-0.40, -0.90, 0.05), (-0.05, 0.10, -0.99))))(X), hint=(0.85, 0.2, -0.45), **SEAT)
        X = tr(seat(0.92, 0.0)) @ rot(-G2, 4, "Z")
        mo.pose(X, dict(smile=0.15, lids=1 - blink(2.2), yaw=0.35, nod=0.12, gaze=(0.2, -0.2)), hands=own((((-0.19, -0.36, 0.84), (0.40, -0.90, 0.05), (0.05, 0.10, -0.99)), ((0.19, -0.36, 0.84), (-0.40, -0.90, 0.05), (-0.05, 0.10, -0.99))))(X), hint=(0.85, 0.2, -0.45), **SEAT)
        key(0, (DX + 0.1, 1.9, 1.1), 34 if w == "table" else 16, -0.6, 0.9, 2.2, 1.0)
        hero, wide = (DX + 0.1, 1.95, 1.05) if w == "table" else (DX + 0.35, 1.75, 0.90), 2.6 if w == "table" else 1.3
    elif w == "whole":
        day()
        a = creak(T("whole1") - 0.25, T("whole1") + 0.55, 0.20, 0.25) + 0.004 * S(11 * t) * max(0.0, 1 - abs(t - T("whole1") - 0.6) / 0.5)
        hs.set(True, a), smoke(a)
        big(mo, -1.05, -2.35, 0.75, hands=(((-0.16, -0.36, 1.02), (0.30, -0.94, -0.10), (0.92, 0.25, 0.10)), HIPS[1]), hint=(0.85, 0.1, -0.45), face=dict(smile=0.35, yaw=0.25)) if False else None
        X = tr((-0.72, -2.55, M.gz1(-0.72, -2.55))) @ rot(PI - 0.55, 4, "Z")
        mo.pose(X, dict(smile=-0.1, lids=1.0, yaw=-0.2, tilt=0.20), hands=own(HIPS)(X), hint=(0.92, -0.30, -0.25))
        X = tr((0.05, -2.95, M.gz1(0.05, -2.95))) @ rot(PI - 0.20, 4, "Z")
        lev.matrix_world = X @ tr((0.0, -0.50, 1.46)) @ rot(-0.02, 4, "Y")     # Dad holds his level up to the house
        bub.location.x = 0.0
        da.g.hands[0].set((0.62, 0.66, 0.70, 0.76), 0.45), da.g.hands[1].set((0.62, 0.66, 0.70, 0.76), 0.45)
        da.pose(X, dict(smile=0.3, lids=1.0), True, hands=own([((s * 0.200, -0.475, 1.400), (-s * 0.10, -0.55, 0.83), (-s * 0.75, 0.50, 0.42)) for s in (-1, 1)])(X), hint=(0.70, 0.25, -0.65))
        kid(-1.45, -2.65, PI - 0.70, tilt=0.18, nod=-0.08)
        F(0, (-2.4, -8.0, 3.2), (0.3, -1.0, 1.6), 1.5, 130, PALE)
        hero, wide = (0.0, -1.5, 1.6), 4.5

    # ================================================================ a man in our hallway
    elif w in ("hall", "rack"):
        indoors(0.52)
        hl.set(True, A5, 0.0, 34.0, 0.03 * S(1.5 * t), 0.24)
        q = ease(t, T("rack1") - 0.05, T("rack1") + 0.12) * (1 - ease(t, T("rack1") + 0.20, T("rack1") + 0.36))
        lk = ease(t, T("rack1") + 0.42, T("rack1") + 0.62)
        X = indoor(0.02, 5.30, 0.0, smile=0.22, lids=1.0 - q, gaze=(-0.05 + 0.9 * lk * (1 - ease(t, T("rack1") + 0.95, T("rack1") + 1.10)), -0.25 * lk), hint=(0.90, 0.25, -0.30),
                   hands=own((None, ((0.505, -0.105, 1.235), (0.62, -0.30, 0.72), (-0.72, 0.10, 0.66)))))
        him.g.hands[1].set((0.55, 0.62, 0.68, 0.75), 0.55)
        h = him.g.hands[1].root.matrix_world
        g["jacket"].matrix_world = tr(h @ V3((-0.004, -0.028, 0.092))) @ rot(0.35 + 0.05 * S(1.9 * t), 4, "Z") @ rot(0.03 * S(1.9 * t), 4, "Y")
        if w == "hall":                                         # Mom walks past with the washing and says good evening to nobody
            key(0, hl.at((0.1, 3.2, 1.3)), 40, -0.4, 0.9, 2.2, 1.0), F(1, hl.at((0.35, 2.9, 2.2)), hl.at((0.1, 5.4, 1.2)), 0.6, 18, PALE)
        else:
            key(0, hl.at((0.3, 5.2, 1.6)), 22, -0.6, 0.7, 1.7, 0.8)
        hero, wide = tuple(him.M @ V3((0, -0.1, 1.45))), 3.0 if w == "hall" else 1.8
    elif w in ("stood", "ask1", "ask1b", "tilt", "more"):
        indoors(0.52)
        a = HIS
        kw = dict(smile=0.28, gaze=(0.0, 0.0), nod=0.04)
        if w == "stood":
            kw["lids"] = 1 - blink(0.4)
            q = ease(t, T("fall1") - 0.35, T("fall1") + 0.2)
            kw["tilt"] = 0.0
            p = hl.at((-0.62, 1.92, 0))
            kid(p.x, p.y, PI + 0.18, z=p.z, head=-0.10, nod=-0.10, tilt=0.0, lean=-0.03)
        elif w in ("ask1", "ask1b"):
            kw.update(smile=0.42, lids=1.10 - blink(1.2))
        elif w == "tilt":
            q = ease(t, T("there1") + 0.2, T("there1") + 1.0)
            v = ease(t, T("perfect1") - 0.30, T("perfect1") + 0.05)
            kw.update(smile=0.42 + 0.45 * q, lids=1.10 + 0.08 * q - blink(1.9), nod=0.04 - 0.05 * q)
            L_ = tuple(((s * 0.062, -0.215 - 0.02 * (1 - v), 1.165), (-s * 0.62, -0.30, 0.62), (-s * 0.30, 0.94, 0.08)) for s in (-1, 1))
            D_ = ((-0.262, -0.03, 0.80), (0.262, -0.03, 0.80))
            if v > 0:                                           # he straightens his coat
                tug = 0.018 * S(PI * max(0.0, min(1.0, (t - T("perfect1") - 0.05) / 0.35)))
                kw["hands"] = own([(tuple(p_ + (q_ - p_) * v - (tug if i == 2 else 0.0) for i, (p_, q_) in enumerate(zip(d_, l_[0]))), tuple(p_ + (q_ - p_) * v for p_, q_ in zip((0.05 * s, -0.12, -0.99), l_[1])), tuple(p_ + (q_ - p_) * v for p_, q_ in zip((-0.98 * s, 0.05, -0.05), l_[2]))) for s, d_, l_ in zip((-1, 1), D_, L_)])
                kw["hint"] = (0.85, 0.20, -0.50)
                for h in him.g.hands:
                    h.set((0.25 + 0.6 * v, 0.28 + 0.6 * v, 0.32 + 0.6 * v, 0.38 + 0.6 * v), 0.25 + 0.3 * v)
        else:
            a = HIS + 0.20 * ease(t, T("more1") - 0.45, T("more1") + 0.15) + 0.22 * ease(t, T("more2") - 0.45, T("more2") + 0.20)
            r = ease(t, T("more2") + 0.30, T("more2") + 0.60)
            kw.update(smile=0.42 + 0.30 * ease(t, T("more1") - 0.3, T("more1") + 0.1) - 0.5 * r, lids=1.15 - blink(1.0) - 0.15 * r, nod=0.0)
        hl.set(True, A5, 0.0, 34.0, 0.03 * S(1.5 * t), 0.24)
        X = indoor(IN[0] - (0.16 if w == "more" else 0.0), IN[1], 0.0, a, **kw)
        key(0, tuple(X @ V3((0, 0, 1.3))), 32, -0.55, 0.8, 2.0, 0.9), F(1, hl.at((0.0, 1.8, 2.3)), hl.at((0.0, 5.6, 0.9)), 0.7, 22, PALE)
        hero, wide = tuple(X @ V3((0, -0.1, 1.5))), 2.4
    elif w in ("want", "andme", "kept"):
        indoors(0.52)
        hl.set(True, A5, 0.0, 34.0, 0.03 * S(1.5 * t), 0.24)
        p = hl.at((-0.12, 1.45, 0))
        kw = dict(face=dict(gaze=(0.0, 0.18), lids=1.06 - blink(), smile=-0.05))
        if w == "want":
            q = ease(t, T("tilt2") - 0.65, T("tilt2") + 0.55)
            b = ease(t, T("tilt2") + 0.95, T("tilt2") + 1.12)    # no!
            kw.update(tilt=0.42 * q * (1 - b), nod=-0.05, face=dict(gaze=(0.0, 0.18), lids=1.05 + 0.18 * b - 0.10 * q * (1 - b) - blink(1.0), smile=0.10 * q * (1 - b) - 0.2 * b, jaw=0.10 * q * (1 - b)))
            sp = 0.13 + 0.05 * q * (1 - b)
        elif w == "andme":
            q = ease(t, T("me1") + 0.05, T("me1") + 0.45)
            kw.update(nod=-0.04 + 0.10 * q, face=dict(gaze=(0.0, 0.10 - 0.5 * q), lids=1.12 - blink(0.6), smile=-0.25 - 0.2 * q, jaw=0.16 * q))
            sp = 0.13
        else:                                                   # I hold my head with both hands
            sp = 0.10
            kw.update(nod=-0.04, tilt=0.030 * S(7 * t), hint=(0.90, 0.10, -0.55), signs=("open", "open"), hands=[((s * 0.150, -0.045, 1.300), (-s * 0.10, 0.10, 0.99), (-s * 0.98, 0.0, -0.12)) for s in (-1, 1)],
                      face=dict(gaze=(0.0, 0.18), lids=1.10 - blink(1.4), smile=-0.45))
        kid(p.x, p.y, PI, z=p.z, specs=sp, **kw)
        key(0, (p.x, p.y, p.z + 1.2), 36, 0.45, 0.5, 1.5, 0.7), F(1, hl.at((0.0, 0.9, 2.3)), hl.at((0.0, -1.0, 1.4)), 0.7, 10, PALE)
        hero, wide = (p.x, p.y + 0.08, p.z + 1.22), 1.5
    elif w == "else":
        indoors(0.52)
        dn.set(True, A5, 34.0, 0.03 * S(1.6 * t), 0.24)
        X = big(da, *dn.at((-0.35, 2.75, 0))[:2], 0.10, dn.at((-0.35, 2.75, 0)).z, hands=HIPS, hint=(0.92, -0.30, -0.25), face=dict(smile=0.30))
        X = big(mo, *dn.at((0.98, 2.62, 0))[:2], -0.25, dn.at((0.98, 2.62, 0)).z, face=dict(smile=0.20), hands=(((-0.335, -0.215, 1.375), (0.10 + 0.25 * S(9 * t), -0.14, 0.98), (0.05, -0.99, -0.12)), None), hint=(0.70, 0.25, -0.70))
        key(0, (DX + 0.5, 2.5, 1.5), 42, -0.5, 0.9, 2.3, 1.0), F(1, (DX + 0.6, 0.6, 2.3), (DX + 0.8, 3.4, 1.4), 0.7, 14, PALE)
        hero, wide = (DX + 0.5, 2.6, 1.5), 3.4
    elif w == "better":
        indoors(0.52)
        hl.set(True, A5, 0.0, 34.0, 0.03 * S(1.5 * t), 0.24)
        q = ease(t, T("m1") - 0.12, T("m1") + 0.22)
        v = ease(t, T("better1") - 0.12, T("better1") + 0.16)
        o_ = ease(t, T("better1") + 0.45, T("better1") + 0.75)
        # he takes the picture by its two edges and puts it straight
        L = [((s * (0.235 - 0.045 * q + 0.05 * o_), -0.36 - 0.12 * q + 0.10 * o_, 1.46 + 0.05 * q - 0.06 * o_), (-s * 0.12, -0.86, 0.48), (-s * 0.97, 0.10, -0.10)) for s in (-1, 1)]
        X = indoor(-0.10, 2.35, 0.0, smile=0.35 + 0.40 * v, jaw=lips("m1"), lids=1.0 - 0.30 * q * (1 - v) + 0.08 * v - blink(2.5), gaze=(0.10 * S(4 * t) * q * (1 - v), 0.0), nod=0.02, hands=own(L), hint=(0.90, 0.20, -0.35))
        for h in him.g.hands:
            h.set((0.18, 0.20, 0.24, 0.30), 0.30)
        key(0, tuple(X @ V3((0, -0.1, 1.5))), 24, 0.0, 0.30, 1.55, 0.6), F(1, hl.at((0.0, 3.0, 2.3)), hl.at((0.0, 5.6, 0.9)), 0.7, 22, PALE)
        hero, wide = tuple(X @ V3((0, -0.1, 1.53))), 1.5
    elif w == "got1":
        # everything here is turned back by his angle, the camera too: in the picture he and I lean, side by side
        indoors(0.52)
        a = A5 - HIS
        hl.set(True, a, 0.0, 34.0, -HIS + 0.03 * S(1.5 * t), 0.24 - HIS * 0.0)
        p = hl.at((-0.38, 3.20, 0))
        n = ease(t, T("got1") + 0.45, T("got1") + 0.75)
        kid(p.x, p.y, 0.0, z=p.z, specs=0.0, nod=0.02, face=dict(smile=0.30 + 0.35 * n, lids=1.0 - blink(0.4), gaze=(0, 0)))
        X = indoor(0.20, 3.34, 0.0, 0.0, smile=0.55, lids=1.0 - blink(1.4), gaze=(-0.5 * (1 - n), -0.35 * (1 - n)), yaw=-0.30 * (1 - n), hint=(0.20, 0.85, -0.45),
                   hands=lambda X_: (B.grip(p + V3((0.315, 0.030, 1.115)), V3((-0.95, -0.18, -0.16)).normalized(), V3((-0.16, 0.05, -0.98)).normalized()), None))
        him.g.hands[0].set((0.20, 0.22, 0.26, 0.32), 0.30)
        key(0, (HX - 0.1, 3.2, 1.2), 34, -0.5, 0.8, 2.0, 0.9), F(1, hl.at((0.0, 1.8, 2.2)), hl.at((0.0, 5.6, 0.9)), 0.7, 22, PALE)
        hero, wide = (HX - 0.05, 3.2, 1.2), 2.2

    # ================================================================ he waits outside
    elif w == "wait":
        dusk(0.42, 1.9)
        hs.set(True, A6 - 0.03, 0.0, 1.0, 8.0), smoke(A6 - 0.03)
        s_ = 1.15 * u
        k = min(1.0, s_ / 3.05)
        x, y = 0.95 - 1.55 * k, -1.65 - 3.05 * k
        X = man(x, y, -0.42 * (1 - ease(k, 0.75, 1.0)), step=s_ if k < 1 else None, smile=0.35, lids=1 - blink(0.6))
        cat(-1.52, -4.95, 0.3, head=(0.5, -0.1, 0.0))
        key(0, tuple(X @ V3((0, 0, 1.3))), 95, -0.6, 1.0, 2.8, 1.0), F(1, (-1.5, -8.0, 3.2), (0.6, 0, 2.2), 1.6, 160, PALE)
        hero, wide = tuple(X @ V3((0, 0, 1.4))), 3.0
    elif w in ("cat", "mouse", "live"):
        dusk(0.42, 1.9)
        hs.set(True, A6, 0.0, 1.0, 8.0), smoke(A6)
        x, y = SPOT
        z = M.gz1(x, y)
        if w == "live":
            q = ease(t, T("live1") - 0.1, T("live1") + 0.35)
            hd = ((-0.235, -0.360, 1.060), (-0.10, -0.98, 0.10), (0.05, 0.10, 0.99))
            X = man(x, y, 0.06, smile=0.45, lids=1 - blink(1.3), gaze=(-0.45 * (1 - q), -0.45 * (1 - q)), nod=0.10 * (1 - q), yaw=-0.20 * (1 - q), hands=own((hd, None)), hint=(0.80, 0.25, -0.55))
            him.g.hands[0].set((0.10, 0.12, 0.15, 0.20), 0.15)
            R = X.to_3x3().normalized().to_4x4()
            mouse(tr(X @ V3((-0.240, -0.440, 1.078))) @ R, nod=-0.05, hands=(None, None))
            cat(x - 0.44, y - 0.18, 0.18, head=(0.0, 0.0, 0.0))
            key(0, tuple(X @ V3((-0.1, 0, 1.2))), 80, -0.6, 0.9, 2.4, 0.9), F(1, (0.6, -8.0, 3.2), (1.6, 0, 2.2), 1.6, 160, PALE)
            hero, wide = tuple(X @ V3((-0.1, -0.2, 1.3))), 2.6
        else:
            man(x + 0.42, y + 0.30, 0.10, smile=0.4)
            cat(x - 0.04, y, 0.10, head=(0.35 * S(0.8 * u - 0.5), 0.0, 0.0) if w == "cat" else (-0.1, 0.20, 0.0), lids=(1 - blink(0.3)) if w == "cat" else 0.8)
            X = tr((x - 0.075, y - 0.255, z + 0.012)) @ rot(HIS, 4, "Y") @ rot(0.12, 4, "Z")
            v = ease(t, T("mouse1") + 0.10, T("mouse1") + 0.30) * (1 - ease(t, T("mouse1") + 0.75, T("mouse1") + 0.95))
            if w == "mouse":
                mouse(X, nod=0.10 * v, yaw=0.15 * S(1.6 * u), jaw=0.25 * abs(S(9 * t)) * (1 - v))
            F(0, (cam.x + 0.7, cam.y + 0.2, 1.1), (x, y, 0.2), 0.5, 26 if w == "cat" else 15, PALE)
            hero, wide = ((x, y - 0.08, z + 0.32), 1.1) if w == "cat" else (tuple(X.translation + V3((0, 0, 0.07))), 0.7)
    elif w == "ours":
        dusk(0.42, 1.9)
        a = A6 + 0.006 * S(5 * t) * max(0.0, 1 - abs(t - T("house1") - 0.5) / 0.5)
        hs.set(True, a, 0.0, 1.0, 8.0), smoke(a)
        q = ease(t, T("ours1") - 0.05, T("ours1") + 0.25)
        kid(0.62, -1.35, 0.0, head=0.0, nod=0.04, signs=("rest", "rest"), face=dict(smile=-0.30, lids=1.05 - 0.15 * q - blink(0.2), gaze=(0, 0)))
        key(0, (0.62, -1.3, 1.1), 60, -0.6, 0.8, 2.4, 0.8), F(1, (-1.0, -8.0, 3.2), (0.9, 0, 2.2), 1.6, 170, PALE)
        hero, wide = (0.62, -1.4, 1.1), 3.4
    elif w == "enough":
        dusk(0.42, 1.9)
        hs.set(True, A6, 0.0, 1.0, 8.0), smoke(A6)
        q = ease(t, T("enough1") - 0.95, T("enough1") - 0.45)
        r = ease(t, T("enough1") + 0.15, T("enough1") + 0.40)
        hd = ((0.17 + 0.09 * (1 - q), -0.06 - 0.44 * q, 0.80 + 0.70 * q), (-0.22, -0.25 - 0.45 * q, -0.97 + 1.55 * q), (-0.94, -0.10, -0.28))
        X = man(-0.98, -5.35, PI, HIS, smile=0.3)
        P_ = X @ V3((-0.10, -0.52, 1.52))
        S_ = X @ V3((-0.17, 0, 1.40))
        U_ = V3((S(HIS), 0, C(HIS)))                            # his thumb points where his head points
        W0, W1 = X @ V3((-0.262, -0.03, 0.80)), P_
        W = W0.lerp(W1, q)
        d = (W1 - S_).normalized()
        A_, B_ = hand(X, (-0.262, -0.03, 0.80), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)), B.grip(W1, d, d.cross(U_).normalized())
        H0 = tr(W) @ A_.to_quaternion().slerp(B_.to_quaternion(), q).to_matrix().to_4x4()
        man(-0.98, -5.35, PI, smile=0.3, yaw=0.10 * S(7 * t) * r, hands=lambda X_: (H0, None), hint=(0.80, 0.20, -0.55))
        him.g.hands[0].set((0.25 + 1.1 * q, 0.28 + 1.1 * q, 0.32 + 1.1 * q, 0.38 + 1.1 * q), 0.25 - 0.25 * q)
        cat(-1.58, -5.10, PI + 0.2)
        F(0, (-2.8, -8.6, 2.6), (-0.8, -5.2, 1.4), 1.0, 90, PALE), F(1, (0.8, -7.6, 3.2), (0.9, 0, 2.2), 1.6, 190, PALE)
        hero, wide = tuple(X @ V3((0, 0, 1.4))), 4.0

    # ================================================================ we push
    elif w in ("ask2", "ask2b", "push", "stopd"):
        dusk(0.40, 2.2)
        a = A7 + 0.015 * ease(t, T("c2") - 0.3, T("c2") + 0.1) if w in ("ask2", "ask2b") else A7 + 0.015 + (HIS - A7 - 0.015) * ease(t, T("w2") - 0.10, T("stopped1") - 0.05)
        kn = max(0.0, 1 - abs(t - T("stopped1") - 0.02) / 0.30)
        a += 0.006 * S(38 * t) * kn if w in ("push", "stopd") else 0.0
        hs.set(True, a, 0.0, 1.0, 8.0), smoke(a)
        n = V3((C(a), 0, -S(a)))                                # out of the wall
        wall = lambda y, h, d=0.030: hs.M(a) @ V3((d, y, h))    # noqa: E731
        shake = 0.008 * S(31 * t)
        if w in ("push",) or (w == "stopd" and t < T("stopped1") + 0.12) or w in ("ask2", "ask2b"):
            on = w != "ask2" and w != "ask2b"
            def on_wall(y, s, h):
                up = V3((S(a), 0, C(a)))
                F_ = (up * 0.94 + V3((0, 0.10 * s, 0))).normalized()
                return B.grip(wall(y, h) , F_, -n)
            if on:
                for who, y, ln, h, x0, sm in ((da, 1.62, 0.34, 1.18, 3.13, -0.65), (mo, 0.92, 0.30, 1.12, 3.05, -0.55)):
                    X = tr((x0 + 0.02 * S(5 * t + y), y, M.gz1(x0, y))) @ rot(-G2, 4, "Z")
                    for h_ in who.g.hands if hasattr(who, "g") else who.hands:
                        h_.set((0.02, 0.02, 0.02, 0.04), 0.15)
                    fc = dict(smile=sm, jaw=0.18 + 0.12 * S(9 * t + y), lids=0.55, nod=-0.10, gaze=(0, 0.2), yaw=0.30)
                    ft = ((-0.11, -0.12, 0.0, 0.0), (0.11, 0.36, 0.03, 0.45))
                    kw = dict(hands=(on_wall(y + 0.20, 1, h + shake), on_wall(y - 0.20, -1, h - shake)), hint=(0.75, 0.10, -0.60), lean=ln, feet=ft, drop=0.06)
                    who.pose(X, fc, True, **kw) if who is da else who.pose(X, fc, **kw)
                y = 0.26
                for h_ in me.g.hands:
                    h_.sign("open")
                me.gl.rotation_euler.y = 0.16
                me.stand(2.72, y, -G2, z=M.gz1(2.72, y), lean=0.20, head=0.35, nod=-0.05, hands=(on_wall(y + 0.15, 1, 0.98 + shake), on_wall(y - 0.15, -1, 0.98 - shake)), hint=(0.75, 0.10, -0.60), step=0.12, face=dict(smile=-0.7, jaw=0.25, lids=0.45, gaze=(0, 0)))
            else:
                look_ = 0.06 * S(1.1 * t)
                X = tr((3.30, -0.35, 0)) @ rot(-0.65, 4, "Z")
                da.pose(X, dict(smile=-0.35, lids=1.08, nod=-0.30 + look_, yaw=0.15, jaw=0.08), True, hands=own(((((0.080, -0.215, 1.330)), (-0.40, 0.02, 0.91), (-0.28, 0.94, -0.14)) and None, None))(X))
                X = tr((3.92, -0.95, 0)) @ rot(-0.75, 4, "Z")
                mo.pose(X, dict(smile=-0.35, lids=1.08, nod=-0.28 - look_, yaw=0.10), hands=own(HIPS)(X), hint=(0.92, -0.30, -0.25))
                kid(2.72, -1.55, -0.35, nod=-0.26, head=0.25 * S(0.9 * t), face=dict(smile=-0.2, lids=1.1 - blink(), jaw=0.10))
                X = man(-0.80, -3.62, 0.25, smile=0.45, lids=1.1 - blink(0.9), yaw=0.25)
                cat(-1.42, -3.95, 0.35, head=(0.3, 0, 0))
        else:                                                   # it holds!
            q = t - T("stopped1") - 0.12
            hop = 0.16 * abs(S(5.6 * q))
            up_ = ease(q, 0.0, 0.22)
            X = tr((3.46, 1.45, 0)) @ rot(-0.55 * up_ - G2 * (1 - up_), 4, "Z")
            hi = lambda s: ((s * 0.30, -0.10, 1.75), (s * 0.05, -0.10, 0.99), (0.0, -0.98, -0.1))    # noqa: E731
            for h_ in da.g.hands:
                h_.set((0.06, 0.05, 0.06, 0.10), 0.10)
            da.pose(X, dict(smile=0.85, jaw=0.40, lids=1.05, nod=-0.05), True, hands=own((hi(-1), hi(1)))(X), hint=(0.90, 0.20, 0.10))
            X = tr((3.10, 0.62, 0)) @ rot(-0.35 * up_ - G2 * (1 - up_), 4, "Z")
            mo.pose(X, dict(smile=0.80, jaw=0.30, lids=1.0), hands=own((((-0.05, -0.30, 1.17), (0.45, -0.35, 0.82), (0.82, 0.10, 0.50)), ((0.05, -0.30, 1.17), (-0.45, -0.35, 0.82), (-0.82, 0.10, 0.50))))(X), hint=(0.85, 0.15, -0.45))
            kid(3.05, -0.35, -0.30, z=M.gz1(3.05, -0.35) + hop, hands=(((-0.25, -0.06, 1.62), (-0.10, -0.05, 0.99), (0.1, -0.98, 0.0)), ((0.25, -0.06, 1.62), (0.10, -0.05, 0.99), (-0.1, -0.98, 0.0))), signs=("open", "open"), hint=(0.95, 0.10, 0.15), face=dict(smile=0.9, jaw=0.5, lids=1.05))
        if w in ("ask2", "ask2b"):
            key(0, (3.1, -0.9, 1.4), 150, 0.4, 1.2, 3.4, 1.2), F(1, (-0.6, -8.0, 3.2), (0.6, 0, 2.2), 1.6, 190, PALE), F(2, (-2.2, -6.2, 2.4), (-0.8, -3.6, 1.4), 0.8, 70, PALE)
            hero, wide = (2.4, -1.2, 1.4), 5.0
        else:
            key(0, (3.0, 0.8, 1.3), 95, 0.5, 0.9, 2.8, 1.0), F(1, (5.4, -4.2, 3.0), (2.2, 1.6, 1.8), 1.4, 120, PALE)
            hero, wide = (3.0, 0.6, 1.3), 3.4
    elif w == "exact":
        dusk(0.40, 2.2)
        hs.set(True, HIS, 1.25, 1.0, 8.0), smoke(HIS)
        s_ = 1.05 * u
        k = min(1.0, s_ / 1.75)
        x, y = 0.05 + 0.42 * k, -3.05 + 1.90 * k
        X = man(x, y, PI - 0.10 - 0.9 * ease(t, T("exact1") + 0.35, T("exact1") + 0.75) * 0, step=s_ if k < 1 else None, smile=0.4)
        cat(-0.55, -3.55 + 0.3 * u, PI, how="stand")
        F(0, (-1.6, -7.0, 2.8), (0.4, -2.0, 1.4), 1.0, 110, PALE), F(1, (1.8, -7.2, 3.2), (1.4, 0, 2.0), 1.4, 170, PALE)
        hero, wide = tuple(X @ V3((0, 0, 1.4))), 3.4
    elif w == "justr":
        dusk(0.40, 2.2)
        hs.set(True, HIS, 1.35, 1.0, 5.0)
        p = hs.at((-0.80, 0.12, 0.085))
        q = ease(t, T("m2") - 0.05, T("m2") + 0.25)
        D_ = [((s * (0.262 + 0.075 * q), -0.03 - 0.10 * q, 0.80 + 0.36 * q), (s * (0.05 + 0.35 * q), -0.12 - 0.30 * q, -0.99 + 1.75 * q), (-s * 0.98 * (1 - q) + s * 0.72 * q, 0.05 - 0.75 * q, -0.05 + 0.1 * q)) for s in (-1, 1)]
        X = man(p.x, p.y, 0.0, HIS, p.z, hat=False, smile=0.45 + 0.35 * q, jaw=lips("m2"), lids=1.0 + 0.05 * q - blink(2.2), gaze=(0, 0), yaw=0.35 * S(3.0 * (t - T("m2"))) * (1 - ease(t, T("right1"), T("right1") + 0.3)), hands=own(D_), hint=(0.85, 0.20, -0.50))
        key(0, tuple(X @ V3((0, 0, 1.4))), 62, -0.5, 0.7, 2.3, 0.9), F(1, (0.2, -4.6, 2.8), (1.4, 0, 1.9), 1.2, 70, PALE)
        hero, wide = tuple(X @ V3((0, -0.1, 1.5))), 2.4
    elif w == "got2":
        dusk(0.40, 2.2)
        q = ease(t, T("got2") + 0.05, T("got2") + 0.42)
        hs.set(True, HIS, 1.35 * (1 - q), 1.0, 8.0), smoke(HIS)
        for who, x, y, a in ((da, 1.62, -3.30, PI - 0.05), (mo, 0.35, -3.35, PI + 0.10)):
            X = tr((x, y, M.gz1(x, y))) @ rot(a, 4, "Z")
            r = ease(t, T("got2") + 0.75, T("got2") + 1.1)
            fc = dict(lids=1.0, smile=-0.3, yaw=(0.75 if who is da else -0.75) * r)
            who.pose(X, fc, True) if who is da else who.pose(X, fc)
        kid(1.00, -3.65, PI)
        F(0, (-1.0, -7.8, 3.0), (0.9, -3.3, 1.3), 1.2, 120, PALE), F(1, (2.4, -7.4, 3.4), (1.4, 0, 2.2), 1.6, 200, PALE)
        hero, wide = (1.0, -3.4, 1.3), 4.0

    # ================================================================ we tip it over
    elif w in ("low", "jump"):
        indoors(0.50)
        a = HIS
        T0 = T("jumped1")
        up = lambda s, h=0.22, d=0.52: 4 * h * max(0.0, min(1.0, s / d)) * (1 - max(0.0, min(1.0, s / d)))    # noqa: E731
        s1, s2 = t - T0 + 0.10, t - T0 - 0.62                    # two jumps
        hit = lambda s: 0.0 if s < 0.52 else math.exp(-5.0 * (s - 0.52)) * S(26 * (s - 0.52))    # noqa: E731
        if w == "jump":
            a += 0.030 * ease(s1, 0.50, 0.60) + 0.035 * ease(s2, 0.50, 0.60) + 0.020 * (hit(s1) + hit(s2))
        dn.set(True, a, 34.0, 0.03 * S(1.6 * t) + (0.16 * (hit(s1) + hit(s2)) if w == "jump" else 0.0), 0.10)
        g_ = ease(t, t0 - 0.2, T("low1") + 0.35) if w == "low" else 1.0
        for i, (who, x0, x1, y, trn) in enumerate(((da, 0.05, 1.30, 2.92, 0.15), (mo, -0.45, 0.80, 2.84, 0.10), (me, -0.10, 1.22, 2.25, 0.05))):
            x = x0 + (x1 - x0) * g_
            p = dn.at((x, y, 0))
            j = max(up(s1 - 0.02 * i), up(s2 - 0.02 * i)) if w == "jump" else 0.0
            cr = (max(0.0, 1 - abs(s1 + 0.04) / 0.13) + max(0.0, 1 - abs(s2 + 0.04) / 0.10)) if w == "jump" else 0.0
            mv = 0 < g_ < 1 and w == "low"
            if who is me:
                kid(p.x, p.y, trn + (0.9 * (1 - g_)), z=p.z + 0.03 + j, step=0.9 * (x - x0) if mv else None, signs=("fist", "fist"), hint=(0.85, 0.35, -0.40), hands=[((s * 0.235, -0.20, 0.98 + 0.5 * j), (-s * 0.15, -0.75, 0.62), (-s * 0.96, 0.10, -0.1)) for s in (-1, 1)],
                    face=dict(smile=0.55, jaw=0.35 * min(1.0, 6 * j), lids=1.05 - blink()))
            else:
                X = tr((p.x, p.y, p.z + 0.02 + j)) @ rot(-0.10, 4, "Y") @ rot(trn + 0.9 * (1 - g_), 4, "Z")
                fc = dict(smile=0.35, jaw=0.35 * min(1.0, 6 * j), lids=1.05 - blink(1.0 + i))
                hd = own([((s * 0.265, -0.20 - 0.10 * cr, 1.02 + 0.6 * j - 0.05 * cr), (-s * 0.10, -0.80, 0.55), (-s * 0.95, 0.10, -0.2)) for s in (-1, 1)])(X)
                for h_ in who.g.hands if hasattr(who, "g") else who.hands:
                    h_.set((1.02, 1.05, 1.08, 1.12), 0.85)
                kw = dict(hands=hd, hint=(0.85, 0.35, -0.40), drop=0.10 * cr, feet=((-0.12, 0.02 + 0.10 * min(1.0, 5 * j), 0.06, -0.3 * min(1.0, 5 * j)), (0.12, -0.02 + 0.08 * min(1.0, 5 * j), 0.0, -0.3 * min(1.0, 5 * j))))
                who.pose(X, fc, True, **kw) if who is da else who.pose(X, fc, **kw)
        key(0, (DX + 1.2, 2.5, 1.4), 46, -0.7, 0.9, 2.4, 1.0), F(1, (DX + 0.5, 0.6, 2.4), (DX + 0.9, 3.4, 1.4), 0.7, 16, PALE)
        hero, wide = (DX + 1.3, 2.6, 1.3), 3.6
    elif w == "fell":
        dusk(0.40, 2.2)
        q = max(0.0, min(1.0, (t - T("fell1") + 0.42) / 0.92))
        a = HIS + 0.07 + (G2 - HIS - 0.07) * q ** 2.6
        r = t - T("fell1") - 0.50                              # since it hit the ground
        if r > 0:
            a = G2 - 0.055 * math.exp(-5 * r) * abs(S(9.5 * r))
        hs.set(True, a, 0.0, 1.0, 0.0), smoke(a, 1 - q)
        if r > 0:                                               # dust all along the lower side
            for i in range(14):
                v = min(1.0, r / 1.4)
                g["puff"].set(i, V3((1.9 + 0.42 * i, -0.25 - 0.9 * v ** 0.6 - 0.1 * (i % 3), 0.15 + (0.35 + 0.18 * (i % 4)) * v ** 0.6)), cam, 0.30 + 0.75 * v ** 0.6, 0.50 * (1 - v) ** 1.2, (0.66, 0.52, 0.42))
        j = 0.10 * S(PI * min(1.0, max(0.0, r) / 0.22))
        X = him.frame(-0.05, -3.75, 0.45, HIS, M.gz1(-0.05, -3.75) + j) @ Matrix.Scale(him.k, 4)
        hd = ease(r, 0.0, 0.18)
        H0 = hand(X, (-0.215, -0.120, 1.545), (0.35, -0.05, 0.94), (0.75, 0.62, -0.20))
        him.set(-0.05, -3.75, 0.45, HIS, M.gz1(-0.05, -3.75) + j, smile=0.3 - 0.6 * hd, lids=1.0 + 0.25 * hd - blink(1.5), yaw=0.45, jaw=0.35 * hd, hands=(lambda X_: (H0, None)) if hd > 0.5 else None)
        cat(-0.80, -4.05, 0.55, z=M.gz1(-0.80, -4.05) + 0.6 * j, head=(0.35, 0, 0))
        F(0, (-2.6, -7.2, 2.6), (-0.4, -3.5, 1.4), 1.0, 100, PALE), F(1, (3.4, -9.0, 4.2), (3.4, 0, 1.8), 1.8, 330, PALE)
        hero, wide = (0.6, -2.0, 1.6), 5.5
    elif w in ("came", "wrong"):
        indoors(0.55)
        st.sky((0.92, 0.52, 0.30), (0.40, 0.36, 0.36), 1.0)     # the evening stands in the open door
        hl.set(True, G2, 1.45, 34.0, 0.04 * S(1.7 * t), 0.0, (-1.0, -0.40, 1.55))
        a, bx_, y = HIS, HX + 1.98, 4.25
        kw = dict(smile=0.35, lids=1 - blink(0.4))
        if w == "came":
            s_ = 0.85 * u
            y = max(4.25, 5.55 - s_)
            q = ease(t, T("came1") + 1.05, T("came1") + 1.45)
            kw.update(step=s_ if y > 4.25 else None, yaw=0.45 * S(2.2 * u) * q, gaze=(0.3 * q, 0.1))
        else:
            s0 = T("wrong1") - 0.55
            v = ease(t, s0, s0 + 0.55)
            wb = S(17 * (t - s0)) * max(0.0, 1 - abs(t - s0 - 0.25) / 0.35)
            q = max(0.0, min(1.0, (t - s0 - 0.55) / 0.50))
            a = HIS + 0.05 * wb + (G2 - HIS) * q ** 2.2
            bx_ -= 0.62 * q ** 1.6
            r = t - s0 - 1.05
            if r > 0:
                a = G2 - 0.10 * math.exp(-6 * r) * abs(S(12 * r))
                y += 0.55 * max(0.0, r - 0.25) ** 1.5           # and off he goes, feet first, towards the door
            kw.update(smile=0.35 - 0.45 * v, lids=1.05 + 0.25 * v, jaw=0.35 * S(PI * q), gaze=(0.6 * S(9 * (t - s0)) * v * (1 - q), 0.0), hat=q <= 0)
        X = him.frame(bx_, y, 0.0, a, 0.16 * S(a) ** 6)
        him.set(0, 0, 0, 0, 0, M=X, hint=(0.75, 0.35, -0.55), **kw)
        if w == "wrong" and kw["hat"] is False:                 # his hat stays where he was
            q_ = max(0.0, min(1.0, (t - s0 - 0.60) / 0.60))
            X0 = him.frame(HX + 1.98, 4.25, 0.0, HIS) @ Matrix.Scale(him.k, 4)
            P0, P1 = (X0 @ V3((0, 0, 1.55))), V3((HX + 2.45, 3.95, 0.0))
            b_ = 0.10 * abs(S(PI * q_ * 1.0)) if q_ < 1 else 0.0
            him.p.hat.matrix_world = tr(P0.lerp(P1, q_ ** 1.4) + V3((0, 0, b_ - 0.055 * him.k * q_ + 0.0))) @ rot(HIS * (1 - q_), 4, "Y") @ rot(2.4 * q_, 4, "Z") @ Matrix.Scale(him.k, 4)
        key(0, (HX + 2.1, 4.2, 1.0), 30, -0.5, 0.7, 2.0, 0.9), F(1, (HX + 2.3, 6.8, 0.75), (HX + 2.3, 4.0, 0.5), 0.8, 45, (1, 0.62, 0.36)), F(2, (HX + 2.3, 1.9, 1.75), (HX + 2.3, 5.6, 0.9), 0.7, 14, PALE)
        hero, wide = (HX + 2.3, 4.2, 1.1), 2.6
    elif w == "out":
        dusk(0.40, 2.2)
        hs.set(True, G2, 1.50, 1.0), smoke(G2)
        # he fits through the door lying down
        tm = lambda a_, d: max(0.0, min(1.0, (t - a_) / d))    # noqa: E731
        sl = lambda q: 1 - (1 - q) ** 2.2    # noqa: E731
        q = sl(tm(t0 - 0.12, 1.15))
        y = 0.9 - 2.75 * q
        z = 0.62 * (1 - ease(-y, 0.35, 1.05))
        gu = ease(t, T("mouse2") - 0.10, T("mouse2") + 0.12)   # up again, as if nothing had happened
        a = G2 + (HIS - G2) * gu
        X = him.frame(1.92 - 0.35 * gu, y, 0.12 * gu, a, M.gz1(1.9, y) + z + 0.16 * S(a) ** 6)
        him.set(0, 0, 0, 0, 0, M=X, hat=False, smile=0.15 + 0.25 * gu, lids=1.1 - blink(0.2), gaze=(0, 0))
        q = tm(t0 - 0.1, 1.25)                                  # the hat rolls after him
        P_ = V3((2.6 + 0.85 * q, 0.6 - 3.05 * sl(q), 0.17 + 0.62 * (1 - ease(3.05 * sl(q) - 0.6, 0.35, 1.05))))
        him.p.hat.matrix_world = tr(P_) @ rot(0.2, 4, "Z") @ rot(9.0 * sl(q), 4, "X") @ rot(G2, 4, "Y") @ tr((0, 0, -0.09)) @ Matrix.Scale(him.k, 4)
        c0 = T("cat2") - 0.42
        if t > c0:
            q = sl(tm(c0, 1.05))
            y = 0.8 - 3.25 * q
            cat(2.85, y, 0.0, z=M.gz1(2.8, y) + 0.62 * (1 - ease(-y, 0.35, 1.05)), head=(0.0, 0.0, 0.0), tail=0.0)
        c0 = T("mouse2") - 0.35
        if t > c0:
            q = sl(tm(c0, 1.35))
            y = 0.8 - 4.45 * q
            mouse(tr((2.30 - 0.62 * q, y, M.gz1(2.2, y) + 0.03 + 0.62 * (1 - ease(-y, 0.35, 1.05)))) @ rot(HIS, 4, "Y"), feet=((-0.09, 0.12, 0.0, 0.0), (0.09, -0.10, 0.0, 0.0)))
        F(0, (-0.6, -7.0, 2.6), (2.2, -2.6, 0.6), 1.2, 130, PALE), F(1, (3.8, -7.6, 3.6), (3.4, 0, 1.4), 1.6, 200, PALE)
        hero, wide = (2.3, -2.6, 0.6), 4.0

    # ================================================================ we live on the wall now
    elif w in ("wall", "used"):
        indoors(0.50)
        dn.set(True, G2, 30.0, 0.03 * S(1.6 * t), 0.0, True, hook=(-1.75, 1.75, 1.30))
        F_ = dn.F
        dn.sky.hide_render = False
        L = []
        rg = random.Random(5)
        for i in range(26):                                     # and the peas stay where they are
            r, b = 0.058 * math.sqrt(rg.random()), 2 * PI * rg.random()
            L.append(F_ @ V3((0.05 + r * C(b), 0.14 + r * S(b), 0.7685 + 0.0104 * (i % 3 == 0))))
        dn.peaset(L)
        p = F_ @ V3((0.05, 0.60, 0))
        q = ease(t, T("used1") - 0.10, T("used1") + 0.15) * (1 - ease(t, T("used1") + 0.45, T("used1") + 0.75))
        kid(p.x, p.y, 0.0, z=p.z + 0.085 , sit=True, specs=0.0, hands=(((-0.150, -0.300, 1.005 + 0.03 * q), (0.35, -0.90, 0.10), (0.10, 0.10, -0.99)), ((0.150, -0.300, 1.005 + 0.03 * q), (-0.35, -0.90, 0.10), (-0.10, 0.10, -0.99))),
            hint=(0.92, 0.25, -0.35), lean=0.04, nod=0.06 - 0.05 * q, tilt=0.16 * q, head=0.0, face=dict(gaze=(0, 0), smile=0.25 + 0.25 * q, jaw=0.14 * abs(S(6 * t)) * (1 - q), lids=1 - blink() - 0.12 * q))
        X = tr(F_ @ V3((-0.90, 0.0, 0))) @ rot(G2, 4, "Z")
        lev.matrix_world = F_ @ tr((-0.50, -0.27, 0.756 + 0.030)) @ rot(0.10, 4, "Z")
        bub.location.x = 0.0
        da.g.hands[0].set((1.35, 1.40, 1.45, 1.50), 0.0), da.g.hands[1].set((0.30, 0.34, 0.38, 0.44), 0.35)
        da.pose(X, dict(smile=0.75, lids=1 - blink(1.1), yaw=-0.75, nod=0.02), True, hands=own((((-0.24, -0.40, 1.03), (0.60, -0.80, 0.05), (0.80, 0.60, 0.0)), ((0.20, -0.36, 0.83), (-0.40, -0.90, 0.05), (-0.05, 0.10, -0.99))))(X), hint=(0.85, 0.2, -0.45), **SEAT)
        X = tr(F_ @ V3((0.92, 0.0, 0))) @ rot(-G2, 4, "Z")
        mo.pose(X, dict(smile=0.35, lids=1 - blink(2.2), yaw=0.45, nod=0.04, jaw=0.10 * abs(S(5 * t))), hands=own((((-0.19, -0.36, 0.84), (0.40, -0.90, 0.05), (0.05, 0.10, -0.99)), ((0.19, -0.36, 0.84), (-0.40, -0.90, 0.05), (-0.05, 0.10, -0.99))))(X), hint=(0.85, 0.2, -0.45), **SEAT)
        key(0, (DX + 3.0, 1.9, 1.1), 40 if w == "wall" else 16, -0.6, 0.9, 2.2, 1.0), F(1, (DX + 3.0, 0.6, 2.9), (DX + 3.0, 3.4, 1.6), 0.8, 16, PALE)
        hero, wide = (p.x, p.y - 0.1, 1.15), 3.0 if w == "wall" else 1.4

    # ================================================================ he is still looking
    elif w in ("still", "leans"):
        dusk(0.42, 1.7)
        hs.set(True, G2, 0.0, 1.0), smoke(G2)
        if w == "still":
            s_ = 0.62 * u
            x, y = -5.15 + s_, -5.75
            X = man(x, y, 0.95, step=s_, smile=0.25, yaw=-0.30 + 0.45 * S(1.3 * u + 0.6), lids=1 - blink(1.0))
            cat(x - 0.95, y - 0.10, G2 - 0.30, how="stand", swing=S(5.0 * t))
            mouse(tr((x - 1.62, y - 0.42, M.gz1(x - 1.62, y - 0.42) + 0.012 + 0.012 * abs(S(9 * t)))) @ rot(HIS, 4, "Y") @ rot(G2 - 0.3, 4, "Z"), feet=((-0.088, 0.14 * S(9 * t), 0.0, 0.0), (0.088, -0.14 * S(9 * t), 0.0, 0.0)))
            key(0, tuple(X @ V3((0, 0, 1.2))), 110, -0.6, 1.0, 3.2, 1.0), F(1, (x - 1.0, y - 2.4, 1.4), (x - 1.3, y, 0.2), 0.8, 30, PALE)
        else:                                                   # he measures us
            q = ease(t, T("leans1") - 0.55, T("leans1") - 0.10)
            r = ease(t, T("leans1") + 1.15, T("leans1") + 1.45)
            x, y = -3.10, -5.40
            X = him.frame(x, y, 0.0, HIS, M.gz1(x, y)) @ Matrix.Scale(him.k, 4)
            k = q * (1 - r)
            U_ = V3((S(HIS), 0, C(HIS)))
            S_, W0, W1 = X @ V3((-0.17, 0, 1.40)), X @ V3((-0.262, -0.03, 0.80)), X @ V3((-0.085, -0.50, 1.44))
            d = (W1 - S_).normalized()
            d = (d - U_ * d.dot(U_)).normalized()
            A_, B_ = hand(X, (-0.262, -0.03, 0.80), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)), B.grip(W1, d, d.cross(U_).normalized())
            H0 = tr(W0.lerp(W1, k) + X.to_3x3() @ V3((0, -0.10 * S(PI * k), 0))) @ A_.to_quaternion().slerp(B_.to_quaternion(), k).to_matrix().to_4x4()
            him.set(x, y, 0.0, HIS, M.gz1(x, y), smile=0.15 + 0.60 * r, lids=1.0 - 0.45 * k + 0.10 * r - blink(0.7), gaze=(0, 0), nod=0.02, hands=lambda X_: (H0, None), hint=(0.80, 0.20, -0.55))
            him.g.hands[0].set((0.25 + 1.1 * k, 0.28 + 1.1 * k, 0.32 + 1.1 * k, 0.38 + 1.1 * k), 0.25 - 0.25 * k)
            key(0, tuple(X @ V3((0, 0, 1.4))), 60, -0.7, 0.8, 2.0, 0.8)
        hero, wide = tuple(X @ V3((0, -0.1, 1.45))), 3.0 if w == "still" else 1.9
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
    import askew as M
    mesh = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    import belfry as BF
    sam = mesh(BF.objs_(q["mom"]))
    return dict(him=mesh(q["him"].objs()), me=mesh(q["me"].objs()), dad=mesh(q["dad"].objs()), mom=sam, mouse=mesh(M.fam(q["mouse"].root)) if hasattr(q["mouse"], "root") else [], cat=mesh(M.fam(q["cat"].body)) if hasattr(q["cat"], "body") else [], house=q["house"].obs, level=mesh(M.fam(q["level"][0])),
                jacket=mesh(M.fam(q["jacket"])), ar=mesh(M.fam(q["ar"].h.root)) + [q["ar"].o]), ("fill", "ak_gr", "ak_puff", "ak_smk", "sa_glint", "ak_peas", "ak_coin", "ak_land")

CAPS = []
RIDE = []
CHOICES = [dict(id="c1", title="WHAT DO YOU DO?", a="TILT YOUR PHONE", b="KEEP IT STRAIGHT", wrong="a", rewind="rw1", again="e1-0.10"),
           dict(id="c2", title="WHAT DO WE DO?", a="PUSH IT BACK UP", b="TIP IT OVER", wrong="a", rewind="rw2", again="f1-0.10")]
BLACK = [("got1+1.60", "rw1"), ("got2+1.60", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+1.75", "rw2")]
PAIRS = [("him", "me"), ("him", "dad"), ("him", "mom"), ("me", "dad"), ("me", "mom"), ("dad", "mom"), ("him", "cat"), ("him", "mouse"), ("cat", "mouse"), ("him", "jacket")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.5, fadein=0.01, **k):
    return ("tune107", at, to, vol, dict(loop=False, start=0.02 + 1.38 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.9, fadein=0.05, **k):
    return ("low107", at, to, vol, dict(loop=False, start=0.02 + 3.7 * bar, fade=fade, fadein=fadein, **k))


DUSK = lambda a, b, v=0.22, start=0.0, **k: ("dusk105", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
DAYS = lambda a, b, v=0.18, start=0.0, **k: ("noon_field", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
HOME = lambda a, b, v=0.20, start=0.0, **k: ("clock_room", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
FEET = lambda n, a, b, v, start=0.0, **k: (n, a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MIX = [
    # don't tilt your phone
    DUSK("0", "b1-0.25", 0.24), tune("0", "only1-0.20", 0.26, 0, fade=0.25), one("straw107", "0.46", 0.5, 0.40), one("straw107", "2.42", 0.5, 0.34),
    one("creak107", "only1+0.02", 1.20, 0.52, fade=0.25), low("only1-0.15", "straight1+0.12", 0.22, 0, fade=0.08), one("snap107", "straight1+0.08", 0.7, 0.66),
    # the coin
    DAYS("b1-0.25", "b2-0.25", 0.20), tune("b1-0.20", "b2-0.30", 0.22, 4, fade=0.4), one("coin107", "coin1+0.62", 1.2, 0.46), one("coin107", "bent1+0.02", 1.2, 0.36), FEET("steps_shingle", "home1-0.33", "b2-0.27", 0.22),
    # first the pictures, then the table
    HOME("b2-0.25", "b4-0.35", 0.22), low("b2-0.20", "d1-0.20", 0.18, 1, fade=0.4), one("creak107", "pictures1-0.10", 1.5, 0.30), one("frame107", "level1-0.30", 0.7, 0.34), one("bubble107", "level1+0.62", 0.6, 0.46),
    tune("d1+0.05", "b4-0.45", 0.18, 8, fade=0.4), one("creak107", "table1-0.10", 1.5, 0.28), one("peas107", "peas1-0.20", 2.2, 0.58),
    DAYS("b4-0.35", "b5-0.30", 0.18, 5.0), one("groan107", "b4-0.25", 2.5, 0.66),
    # the coat rack
    HOME("b5-0.30", "c1-0.30", 0.20, 3.0), low("b5-0.25", "rack1-0.12", 0.24, 2, fade=0.12), one("blink107", "rack1-0.02", 0.35, 0.60), one("tug107", "rack1+0.42", 0.5, 0.24),
    low("b6-0.10", "tilt2+0.95", 0.20, 3, fade=0.10), one("creak107", "tilt2-0.62", 1.55, 0.50, fade=0.08), one("snap107", "tilt2+0.84", 0.5, 0.30),
    HOME("c1-0.30", "w1-0.10", 0.16, 1.0), tune("c1-0.28", "w1-0.10", 0.24, 0),
    # everything turns, he does not
    HOME("w1-0.10", "rw1", 0.18, 4.0), one("roll107", "w1-0.04", 1.65, 0.86, start=0.50), one("tug107", "perfect1+0.02", 0.6, 0.52), tune("there1+0.95", "else1-0.30", 0.22, 4, fade=0.2),
    low("else1-0.25", "m1-0.20", 0.22, 1, fade=0.2), one("creak107", "else1-0.20", 1.5, 0.30), one("wool_coat", "m1-0.20", 0.9, 0.30), one("frame107", "better1+0.16", 0.9, 0.78, 0.40),
    tune("got1-0.08", "rw1", 0.36, 0, fade=0.1), ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE),
    # I kept my head straight
    HOME("e1-0.10", "wait1-1.25", 0.20, 2.0), low("e1-0.05", "wait1-1.20", 0.22, 0, fade=0.3), one("creak107", "more1-0.45", 1.0, 0.46, fade=0.3), one("creak107", "more2-0.45", 1.2, 0.58, fade=0.3, rate=0.86),
    DUSK("wait1-1.25", "c2-0.25", 0.22, 2.0), FEET("limp107", "wait1-1.22", "e2-0.75", 0.42), tune("wait1-1.20", "ours1-0.12", 0.22, 0, fade=0.12), one("cat107", "cat1+0.14", 0.9, 0.44), one("mouse107", "mouse1+0.24", 0.55, 0.46),
    low("ours1-0.05", "c2-0.30", 0.22, 2, fade=0.3), one("groan107", "ours1+0.28", 2.2, 0.50), one("thumb107", "enough1-0.52", 0.7, 0.44),
    DUSK("c2-0.25", "w2-0.10", 0.16, 6.0), tune("c2-0.23", "w2-0.10", 0.24, 6),
    # we push
    DUSK("w2-0.10", "rw2", 0.18, 1.0), one("heave107", "stopped1-0.05", 2.7, 0.82, 1.62), low("w2-0.05", "stopped1-0.08", 0.20, 3, fade=0.05), FEET("limp107", "exact1-0.43", "m2-0.45", 0.34), tune("exact1-0.40", "m2-0.20", 0.18, 8, fade=0.2),
    one("latch_open", "m2-0.55", 1.0, 0.40), one("latch_shut", "got2+0.40", 1.0, 0.60), tune("got2-0.05", "rw2", 0.32, 0, fade=0.1), ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE),
    # to the low side
    HOME("f1-0.10", "f2-0.20", 0.18, 5.0), FEET("steps_shingle", "f1-0.08", "low1+0.35", 0.22, 1.0), low("f1-0.05", "jumped1+0.36", 0.22, 1, fade=0.05), one("creak107", "low1-0.10", 1.4, 0.36), one("jump107", "jumped1+0.42", 0.70, 0.86, fade=0.1), one("jump107", "jumped1+1.14", 1.2, 0.98),
    DUSK("f2-0.20", "f3-0.25", 0.18, 9.0), one("fall107", "fell1+0.50", 3.2, 1.00, 1.18, fade=0.5),
    # the wrong kind of crooked
    DUSK("f3-0.25", "cat2-0.60", 0.14, 3.0, lp=1800), FEET("limp107", "f3-0.22", "came1+1.05", 0.44), tune("f3-0.20", "wrong1-0.58", 0.20, 0, fade=0.08), one("plank107", "wrong1+0.50", 1.4, 0.90, 1.02),
    DUSK("cat2-0.60", "g1-0.25", 0.20, 6.0), one("slide107", "cat2-0.64", 1.2, 0.66), one("cat107", "cat2-0.30", 0.9, 0.40, rate=0.92), one("slide107", "cat2-0.40", 0.9, 0.26, rate=1.3), one("mouse107", "mouse2-0.28", 0.55, 0.42), one("up107", "mouse2", 0.9, 0.60, 0.12),
    # we live on the wall now
    HOME("g1-0.25", "g2-0.25", 0.22, 1.0), tune("g1-0.20", "g2-0.30", 0.26, 0, fade=0.3),
    # and he is still looking
    DUSK("g2-0.25", "end", 0.24, 4.0), FEET("limp107", "g2-0.22", "leans1-0.77", 0.40), low("g2-0.20", "do1-0.80", 0.22, 0, fade=0.4), one("thumb107", "leans1-0.08", 0.7, 0.38), one("creak107", "leans1+0.95", 1.4, 0.34), tune("do1-0.78", "end", 0.22, 11, fade=0.1),
]
SOUND = dict(drone=[("0", 0.05), ("straight1", 0.0), ("b2", 0.03), ("whole1", 0.07), ("man1", 0.08), ("c1", 0.05), ("w1", 0.07), ("rw1", 0.0), ("more1", 0.07), ("wait1", 0.03), ("ours1", 0.08), ("c2", 0.05), ("w2", 0.08), ("rw2", 0.0), ("low1", 0.06), ("fell1", 0.0), ("still1", 0.05), ("do1", 0.05)],
             booms=[("whole1+0.05", 0.22), ("man1", 0.20), ("there1+0.88", 0.28), ("better1+0.16", 0.20), ("more2+0.20", 0.22), ("house1", 0.24), ("stopped1-0.05", 0.26), ("leans1", 0.18)], heart=[("c1", "w1-0.10"), ("c2", "w2-0.10")], sting=[])
EP = dict(
    slug="notilt", look="prune", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=CHOICES,
    gap=0.60,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="Don't tilt your phone. ... I mean it. ... He's only crooked as long as you're straight.", pre=0.40, post=0.60, marks={"tilt1": "tilt", "mean1": "mean", "only1": "only", "straight1": "straight"}),
        dict(id="b1", text="I found a coin on an old fence. ... It was bent. And I took it home.", post=0.45, marks={"coin1": "coin", "bent1": "bent", "home1": "home"}),
        dict(id="b2", text="The next morning, our pictures were crooked. So Dad got his level.", post=0.25, marks={"pictures1": "pictures", "crooked1": "crooked", "level1": "level"}),
        dict(id="d1", voice="dad107", text="Looks straight to me.", post=0.50, marks={"looks1": "Looks"}),
        dict(id="b3", text="On Tuesday, it was the table. ... I had peas.", post=0.75, marks={"tuesday1": "Tuesday", "table1": "table", "peas1": "peas"}),
        dict(id="b4", text="On Friday, it was the whole house.", post=0.60, marks={"friday1": "Friday", "whole1": "whole"}),
        dict(id="b5", text="And then there was a man in our hallway. ... I thought he was the coat rack.", post=0.55, marks={"man1": "man", "hall1": "hallway", "rack1": "coat"}),
        dict(id="b6", text="He stood there like he was about to fall over. ... And I really wanted to tilt my head.", post=0.40, marks={"stood1": "stood", "fall1": "fall", "really1": "really", "tilt2": "tilt"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="And there he was. Perfectly straight. ... It was everything else that was crooked. ... And me.", pre=0.10, post=0.35, marks={"there1": "there", "perfect1": "Perfectly", "else1": "everything", "me1": "me"}),
        dict(id="m1", voice="crk107", text="There. That's better.", marks={"better1": "better"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="e1", text="I kept my head straight. ... So he leaned a little more. ... And a little more. ... And then he went outside, to wait.", post=0.55, marks={"kept1": "kept", "more1": "more", "more2": "more@2", "wait1": "wait"}),
        dict(id="e2", text="There's a rhyme about him. He has a crooked cat, and a crooked mouse. ... And they all live together, in a little crooked house.", post=0.55, marks={"rhyme1": "rhyme", "cat1": "cat", "mouse1": "mouse", "live1": "live", "house1": "house"}),
        dict(id="e3", text="Ours. ... It just wasn't crooked enough yet.", post=0.50, marks={"ours1": "Ours", "enough1": "enough", "yet1": "yet"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="So we pushed. All three of us. And it stopped! ... Exactly as crooked as he is.", pre=0.10, post=0.40, marks={"pushed1": "pushed", "stopped1": "stopped", "exact1": "Exactly"}),
        dict(id="m2", voice="crk107", text="Just right.", marks={"right1": "right"}),
        dict(id="got2", hold=2.4),
        dict(id="rw2", hold=1.7),
        dict(id="f1", text="So we all went to the low side. ... And we jumped.", post=0.70, marks={"low1": "low", "jumped1": "jumped"}),
        dict(id="f2", text="And the house fell over.", post=0.60, marks={"fell1": "fell", "over1": "over"}),
        dict(id="f3", text="He came in anyway. ... But now he was the wrong kind of crooked. ... And his cat. ... And his mouse.", post=0.80, marks={"came1": "came", "wrong1": "wrong", "cat2": "cat", "mouse2": "mouse"}),
        dict(id="g1", text="We live on the wall now. ... You get used to it.", post=0.65, marks={"wall1": "wall", "used1": "used"}),
        dict(id="g2", text="But he's still looking for a house. One that leans just enough. ... So whatever you do,", post=0.06, marks={"still1": "still", "leans1": "leans", "do1": "do"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

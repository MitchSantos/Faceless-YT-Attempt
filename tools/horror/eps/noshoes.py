"""Nightmare Minutes EP92, told, for Lunar New Year's Day: the Nian, met by the child who plays the drum for the lion dance. No gore, nobody is touched.
Rule for the pictures: red belongs to people (paper on the doors, lanterns, the drum, the ribbon on our lion's horn). It has no red on it anywhere, not even its tongue."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

import nianbeat as NB    # noqa: E402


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


SHOTS = (("0", "keep1-0.14", "hook"), ("keep1-0.14", "a2-0.20", "keep"), ("a2-0.20", "k1-0.20", "gift"), ("k1-0.20", "noise-0.16", "red"), ("noise-0.16", "a3-0.20", "noise"), ("a3-0.20", "b1-0.25", "wink"),
         ("b1-0.25", "cousins1-0.20", "street"), ("cousins1-0.20", "follows1-0.15", "two"), ("follows1-0.15", "always-0.20", "follows"), ("always-0.20", "b2-0.20", "always"),
         ("b2-0.20", "chews-0.15", "hang"), ("chews-0.15", "spits-0.10", "chew"), ("spits-0.10", "luck-0.20", "spit"), ("luck-0.20", "b3-0.30", "luck"),
         ("b3-0.30", "didnt-0.15", "last"), ("didnt-0.15", "swallow-0.20", "nospit"), ("swallow-0.20", "c1-0.20", "swallow"), ("c1-0.20", "c2-0.20", "down"), ("c2-0.20", "eating-0.25", "across"), ("eating-0.25", "d1-0.20", "eating"),
         ("d1-0.20", "dancing-0.18", "kept"), ("dancing-0.18", "d2-0.20", "dancing"), ("d2-0.20", "looked2-0.30", "slow"), ("looked2-0.30", "sped-0.15", "baby"), ("sped-0.15", "d3-0.20", "sped"), ("d3-0.20", "e1-0.25", "broke"),
         ("e1-0.25", "three1-0.20", "ending"), ("three1-0.20", "played1-0.25", "three"), ("played1-0.25", "bows-0.05", "played"), ("bows-0.05", "gone-0.20", "bows"), ("gone-0.20", "f1-0.35", "gone"),
         ("f1-0.35", "k2-0.20", "carried"), ("k2-0.20", "f2-0.20", "why"), ("f2-0.20", "k3-0.25", "told"), ("k3-0.25", "k3_e-0.10", "eyes"), ("k3_e-0.10", "g1-0.15", "behind"),
         ("g1-0.15", "paper-0.30", "cant"), ("paper-0.30", "leave-0.30", "paper"), ("leave-0.30", "got-0.30", "leave"), ("got-0.30", "g2-0.20", "got"), ("g2-0.20", "k4-0.20", "long"), ("k4-0.20", "means-0.45", "called"), ("means-0.45", "end", "year"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b) or w == "year":
            return w, T(a), T(b)


HX, RX, LAST = 1000.0, 2000.0, 13.0                             # the hall, my room (tangren.py); the last door on the street, on the right at x = 3.6
FIRST = ((RX - 0.16, 2.28, 0.42), (RX + 0.02, -1.40, 0.36), 74)     # the first picture, and the last one
UP1 = ((RX - 0.16, 2.28, 0.64), (RX + 0.0, -0.90, 1.32), 60)
VS = 0.52                                                       # metres a second along the street


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="noshoes"))
    X, Y, D = HX, LAST, 3.6
    A = dict(
        hook=[("0", *FIRST), ("shoes1+0.30", (RX - 0.16, 2.26, 0.42), (RX + 0.02, -1.40, 0.37), 74), ("shoes1+0.72", *UP1), ("1", (RX - 0.15, 2.22, 0.64), (RX, -0.90, 1.33), 61)],
        keep=[("0", (RX - 0.16, 3.40, 1.70), (RX + 0.04, 0.2, 0.86), 25), ("1", (RX - 0.14, 3.36, 1.68), (RX + 0.04, 0.2, 0.88), 26)],
        gift=[("0", (X - 0.75, -2.30, 1.22), (X - 0.62, 0.10, 1.06), 32), ("1", (X - 0.72, -2.05, 1.18), (X - 0.60, 0.10, 1.02), 33)],
        red=[("0", (X - 0.50, -1.62, 1.50), (X + 0.27, 0.20, 1.40), 36), ("1", (X - 0.46, -1.48, 1.50), (X + 0.27, 0.20, 1.42), 38)],
        noise=[("0", (X - 1.05, -2.20, 1.28), (X - 0.20, 0.0, 0.92), 33), ("1", (X - 1.00, -2.10, 1.26), (X - 0.20, 0.0, 0.94), 34)],
        wink=[("0", (X - 0.42, -1.75, 1.16), (X + 0.0, 0.20, 1.09), 42), ("1", (X - 0.32, -1.32, 1.12), (X + 0.0, 0.20, 1.09), 46)],
        street=[("0", (-0.55, 9.35, 4.45), (0.05, 0.0, 2.30), 25), ("every1+0.3", (-0.60, 9.1, 2.35), (0.05, 1.6, 1.50), 27), ("1", (-0.60, 8.9, 1.55), (0.10, 3.0, 1.12), 29)],
        two=[("0", (-0.75, 9.45, 1.32), (0.05, 6.20, 1.40), 38), ("one1-0.05", (-0.74, 9.40, 1.32), (0.05, 6.20, 1.36), 38), ("1", (-0.70, 9.10, 1.28), (0.05, 6.20, 1.12), 38)],
        luck=[("0", (-1.05, 5.95, 1.55), (-2.72, 5.27, 1.46), 31), ("1", (-1.13, 5.92, 1.57), (-2.72, 5.27, 1.48), 33)],
        last=[("0", (1.55, 16.6, 1.45), (2.30, 13.0, 1.42), 27), ("1", (1.65, 16.3, 1.45), (2.42, 13.0, 1.45), 28)],
        nospit=[("0", (3.12, 11.95, 1.42), (1.35, 13.05, 1.40), 27), ("1", (3.02, 12.10, 1.44), (1.35, 13.05, 1.42), 29)],
        swallow=[("0", (1.75, 16.2, 1.35), (1.62, 13.0, 1.22), 30), ("1", (1.65, 16.0, 1.35), (1.40, 13.0, 1.20), 31)],
        down=[("0", (2.62, 14.35, 1.28), (1.98, 13.05, 1.44), 28), ("looked+0.10", (2.62, 14.35, 1.28), (1.96, 13.05, 1.38), 28), ("noshoes-0.10", (2.55, 14.25, 1.10), (1.52, 13.02, 0.10), 36), ("1", (2.50, 14.15, 1.02), (1.52, 13.02, 0.08), 39)],
        across=[("0", (2.80, 11.72, 1.45), (1.95, 13.0, 1.22), 30), ("cousins2+0.15", (2.80, 11.72, 1.45), (1.80, 13.0, 1.20), 30), ("cousins2+0.95", (2.80, 11.72, 1.45), (-2.95, 11.55, 0.88), 42), ("1", (2.72, 11.72, 1.44), (-2.95, 11.55, 0.86), 54)],
        eating=[("0", (-0.52, 11.95, 1.12), (-3.0, 11.52, 0.80), 25), ("1", (-0.66, 11.92, 1.10), (-3.0, 11.52, 0.82), 26)],
        kept=[("0", (-0.95, 12.45, 1.30), (0.34, 14.30, 0.93), 34), ("1", (-0.80, 12.62, 1.24), (0.34, 14.30, 0.95), 36)],
        dancing=[("0", (1.05, 16.3, 1.55), (0.25, 12.2, 1.00), 31), ("1", (1.15, 16.0, 1.50), (0.25, 12.2, 1.02), 32)],
        slow=[("0", (0.70, 12.95, 1.36), (0.30, 13.90, 0.70), 46), ("1", (0.66, 12.98, 1.32), (0.30, 13.90, 0.72), 49)],
        baby=[("0", (-1.05, 14.35, 1.40), (1.05, 12.72, 1.16), 26), ("1", (-0.90, 14.20, 1.38), (1.10, 12.75, 1.17), 27)],
        sped=[("0", (-0.20, 12.75, 0.92), (0.33, 14.20, 0.90), 34), ("1", (-0.12, 12.85, 0.92), (0.33, 14.20, 0.93), 37)],
        broke=[("0", (0.92, 13.00, 1.32), (0.30, 13.95, 0.86), 38), ("1", (0.88, 13.05, 1.30), (0.30, 13.95, 0.88), 40)],
        ending=[("0", (-2.75, 13.70, 1.20), (0.32, 13.36, 1.00), 28), ("1", (-2.50, 13.68, 1.18), (0.32, 13.36, 1.01), 29)],
        three=[("0", (X - 1.55, -2.30, 1.30), (X - 0.05, 1.20, 0.90), 26), ("1", (X - 1.40, -2.20, 1.30), (X - 0.05, 1.20, 1.00), 27)],
        played=[("0", (-0.42, 12.72, 1.18), (0.31, 13.98, 0.86), 38), ("1", (-0.36, 12.82, 1.14), (0.31, 13.98, 0.87), 40)],
        bows=[("0", (0.95, 15.35, 1.22), (0.22, 12.3, 0.92), 28), ("1", (0.85, 15.10, 1.12), (0.22, 12.3, 0.80), 29)],
        gone=[("0", (1.45, 16.3, 1.60), (0.20, 12.6, 0.72), 26), ("1", (1.50, 16.7, 1.90), (0.20, 12.6, 0.72), 26)],
        carried=[("0", (-0.35, 10.0, 1.05), (0.30, 4.4, 1.62), 27), ("1", (-0.30, 9.9, 1.05), (0.30, 4.8, 1.60), 27)],
        why=[("0", (1.62, 12.72, 1.32), (3.9, 13.02, 1.62), 33), ("1", (1.74, 12.74, 1.34), (3.9, 13.02, 1.64), 35)],
        told=[("0", (4.05, 13.42, 1.62), (1.70, 12.98, 1.12), 32), ("went-0.10", (3.98, 13.40, 1.60), (1.70, 12.98, 1.16), 33), ("1", (3.92, 13.38, 1.58), (1.60, 12.98, 1.26), 34)],
        eyes=[("0", (2.62, 12.72, 1.62), (3.85, 13.02, 1.86), 45), ("1", (2.72, 12.74, 1.62), (3.85, 13.02, 1.88), 49)],
        behind=[("0", (6.3, 13.05, 1.42), (1.4, 13.0, 1.50), 30), ("1", (6.5, 13.05, 1.42), (1.4, 13.0, 1.52), 30)],
        cant=[("0", (RX - 0.80, 2.30, 1.25), (RX + 0.10, -0.2, 0.98), 26), ("1", (RX - 0.74, 2.15, 1.22), (RX + 0.10, -0.2, 1.00), 27)],
        paper=[("0", (RX - 0.10, 1.10, 1.42), (RX + 0.62, 0.35, 1.48), 25), ("paper+1.10", (RX - 0.10, 1.10, 1.42), (RX + 0.62, 0.35, 1.48), 26), ("paper+2.00", (RX + 0.12, 1.35, 1.36), (RX - 0.40, -0.3, 1.32), 28), ("1", (RX + 0.12, 1.32, 1.36), (RX - 0.40, -0.3, 1.32), 29)],
        leave=[("0", (RX - 0.42, 0.62, 1.36), (RX - 0.16, -0.7, 1.36), 42), ("1", (RX - 0.40, 0.52, 1.36), (RX - 0.17, -0.7, 1.37), 46)],
        got=[("0", (RX - 0.62, 0.62, 1.22), (RX + 0.12, 2.66, 0.84), 36), ("1", (RX - 0.55, 0.78, 1.18), (RX + 0.12, 2.66, 0.86), 38)],
        long=[("0", (RX - 0.55, 0.45, 1.12), (RX + 0.42, 2.75, 0.92), 32), ("1", (RX - 0.48, 0.62, 1.12), (RX + 0.42, 2.75, 0.94), 33)],
        called=[("0", (RX - 0.12, 1.15, 1.10), (RX + 0.66, 2.80, 1.10), 42), ("1", (RX - 0.08, 1.22, 1.10), (RX + 0.66, 2.80, 1.11), 44)],
        year=[("0", (RX - 0.16, 2.20, 0.50), (RX + 0.02, -1.40, 0.47), 60), ("1", *FIRST)],
    )
    b1 = T("b1") - 0.25
    MOVE = {"follows": lambda t, t0: ((0.55, 5.25 + VS * (t - t0), 1.14), (-0.02, 1.9 + VS * (t - t0), 1.00), 27),
            "always": lambda t, t0: ((-2.72, 2.62 + VS * (t - t0), 0.36), (0.05, 2.36 + VS * (t - t0), 0.46), 21),
            "hang": lambda t, t0: ((-1.10 - 0.12 * ease(t, t0, t0 + 2.3), 3.10, 1.50), (-2.88, 5.05, 1.50), 27 + 1.5 * ease(t, t0, t0 + 2.3)),
            "chew": lambda t, t0: ((-2.98, 3.10, 1.40), (-2.72, 5.02, 1.28), 33 + 3 * (t - t0)),
            "spit": lambda t, t0: ((-2.55 + 0.05 * (t - t0), 2.05, 1.38), (-2.52, 5.00, 1.22), 27)}
    del b1
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        n0 = len(out)
        if w in MOVE:
            n = max(2, int((t1 - t0) / 0.2) + 1)
            for i in range(n):
                t = t0 + (t1 - 0.002 - t0) * i / (n - 1)
                p, q_, ln = MOVE[w](t, t0)
                out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 else ()))))
            turn_(out, n0)
            continue
        for i, (k, p, q_, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
        turn_(out, n0)
    return out


def turn_(out, n0):
    """Inside a shot the camera turns the short way round."""
    for i in range(n0 + 1, len(out)):
        k, p, y, *z = out[i]
        out[i] = (k, p, y - 360 * round((y - out[i - 1][2]) / 360), *z)


def build(st):
    import bpy
    import birch as BI
    import nstage
    import tangren as M
    from mathutils import Vector as V3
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
    m = st.m = M.allmats()
    import numpy as np
    st.got = {}
    st.make = dict(
        tame=lambda: M.Lion(m, "tl"), wild=lambda: M.Lion(m, "wl", True), me=lambda: M.Player(m), unc=lambda: M.uncle_(m), cua=lambda: M.cousin(m, "cua", 0.96, "boy", False), cub=lambda: M.cousin(m, "cub", 0.98, "boy", True),
        aunt=lambda: M.aunt_(m), lady=lambda: M.lady_(m), mr=lambda: M.mister_(m), baby=lambda: M.Bundle(m), street=lambda: M.Street(m, sc, np.random.default_rng(1)), hall=lambda: M.Hall(m, sc), room=lambda: M.Room(m, sc),
        let=lambda: M.Lettuce(m, "ltA"), leaves=lambda: M.Leaves(m), lunch=lambda: M.Lunch(m), bench=lambda: M.bench(m, "bnch"), swirl=lambda: M.E.Specks("sw_bits", 420, m["ti_bits"], 0.026, 5, 0.42), puf=lambda: M.E.Puffs("ti_puf", 14, True))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(5)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.0))
    st.says = {k: BI.words("noshoes", (k,)) for k in ("k1", "k2", "k3", "k4", "g2")}
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 40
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


DAYL, WARM, ICE, HALLC = (1.0, 0.97, 0.90), (1.0, 0.72, 0.44), (0.62, 0.76, 1.0), (1.0, 0.80, 0.56)
WS = (0.30, 11.75)                                              # where it dances in front of me
MS = (0.30, 14.35)                                              # where I stand
KW, KN = 1.14, 1.30                                             # how big it is by day, and at night


def animate(st, f):
    import bpy
    import birch as BI
    import numpy as np
    import tangren as M
    from mathutils import Matrix, Vector as V3
    PI, S, C = math.pi, math.sin, math.cos
    tr, rot = Matrix.Translation, Matrix.Rotation
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = V3(f["cam"].translation)
    P = lambda *q: V3(q)    # noqa: E731
    sc, m = st.sc, st.m
    used = set()

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            calm()
        used.add(k)
        return st.got[k]
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    away = dict(tame=lambda q: q.set(), wild=lambda q: q.set(), me=lambda q: q.hide(), unc=lambda q: q.hide(), cua=lambda q: q.hide(), cub=lambda q: q.hide(), aunt=lambda q: q.hide(), lady=lambda q: q.hide(), mr=lambda q: q.hide(), baby=lambda q: q.set(),
                street=lambda q: q.set(False), hall=lambda q: q.set(False), room=lambda q: q.set(False), let=lambda q: (setattr(q.root, "matrix_world", M.FAR), M.show(q.obs, False)), leaves=lambda q: q.hide(), lunch=lambda q: q.hide(),
                bench=lambda q: setattr(q, "matrix_world", M.FAR), swirl=lambda q: q.set(), puf=lambda q: q.hide())
    for k, q in st.got.items():
        away[k](q)
    for q in st.area:
        q.data.energy, q.visible_glossy = 0.0, False
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.1) - 1.5) / 0.085)    # noqa: E731
    lips = lambda k: BI.talk(st.says[k], t)    # noqa: E731
    lift = (NB.stick(t, 1), NB.stick(t, 0))
    b = NB.phase(t)
    AT = lambda x, y, a=0.0, k=1.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z") @ Matrix.Scale(k, 4)    # noqa: E731

    # ---- the light
    def sun(e, d, col, ang=0.03):
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, col, ang
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def day(e=3.9, amb=1.05, x=0.12, d=(0.20, -0.34, -0.92)):
        st.sky((0.62, 0.70, 0.72), (0.19, 0.34, 0.54), 1.0), BI.mist((0.55, 0.62, 0.62))
        st.amb.default_value, sc.view_settings.exposure = amb, x
        sun(e, d, (1.0, 0.94, 0.84))

    def dusk(x=0.62):
        st.sky((0.300, 0.175, 0.200), (0.030, 0.048, 0.120), 1.0), BI.mist((0.10, 0.08, 0.12))
        st.amb.default_value, sc.view_settings.exposure = 0.75, x
        sun(0.30, (0.30, 0.45, -0.84), (0.55, 0.62, 1.0), 0.2)

    def night(x=0.55):
        st.sky((0.020, 0.030, 0.060), (0.006, 0.010, 0.026), 1.0), BI.mist((0.02, 0.03, 0.05))
        st.amb.default_value, sc.view_settings.exposure = 0.6, x
        sun(0.0, (0.3, 0.3, -0.9), (0.6, 0.7, 1.0))

    def smile_(p, x, y, a, face, clap=None, k=1.0, z=0.0, hands=None, **kw):
        """A grown-up who stands there; clap: a number that runs with the beat."""
        M_ = AT(x, y, a, 1.0, z)
        if clap is not None:
            c = 0.030 + 0.085 * (0.5 - 0.5 * C(2 * PI * clap)) ** 0.7
            hands = tuple(M.world(M_, p.k, (s * (c + 0.012), -0.330, 1.180), (s * 0.10, -0.42, 0.90), (-s, -0.05, 0.05)) for s in (-1, 1))
            kw.setdefault("hint", (0.62, 0.45, -0.62))
        if hands is not None:
            kw["hands"] = hands
        return p.pose(M_, face, **kw)

    def aunty(x, y, a, face, look_=(0, 0), wake=1.0, bob=0.0):
        """Auntie with the baby on her arm."""
        q = need("aunt")
        M_ = AT(x, y, a, 1.0, 0.006 * S(2.0 * t))
        W = lambda p, f_, n: M.world(M_, 1.0, p, f_, n)    # noqa: E731
        q.pose(M_, face, hands=(W((-0.185, -0.235, 1.030), (0.86, -0.36, 0.12), (0.05, 0.30, 0.95)), W((0.215, -0.265, 1.115), (-0.72, -0.62, 0.10), (-0.30, 0.90, 0.10))), hint=(0.70, 0.50, -0.55))
        B_ = need("baby")
        B_.h.set(look_[0], look_[1], 0.0, lids=wake, smile=0.45)
        B_.set(M_ @ tr((0.045, -0.250, 1.205 + bob)) @ rot(0.62, 4, "Y") @ rot(-0.10, 4, "X"))

    def crowd(k=1.0, bow=0.0, still=0.0):
        """Who came to look: behind them our street."""
        cl = None if still else b
        smile_(need("mr"), 2.55, 12.05, -1.75, dict(lids=0.92 - blink(0.7), smile=0.62, jaw=0.18 * k, gaze=(0, 0)), cl, lean=0.03 + 0.55 * bow, nod=0.2 * bow)
        smile_(need("lady"), -2.05, 12.75, 1.45, dict(lids=1.0 - blink(1.9), smile=0.60, jaw=0.12 * k), cl if cl is None else cl + 0.02, lean=0.02 + 0.50 * bow, nod=0.2 * bow)

    def cousins(eat=0.0, wave=0.0, near=False):
        """Across the street, on the bench, with our lion's head between them."""
        x, y = -3.02, 11.50
        e = need("bench")
        e.matrix_world = tr((x, y, 0)) @ rot(PI / 2, 4, "Z")
        L = need("tame")
        L.set()
        L.h.set(tr((x + 0.02, y + 0.02, 0.400 + 0.335)) @ rot(PI / 2 + 0.12, 4, "Z") @ rot(-0.06, 4, "X") @ Matrix.Scale(0.98, 4), 0.02, (0.55, 0.45), 0.0)
        n = L.NU                                                # its body lies on the ground beside the bench, like a blanket
        s_ = np.linspace(0, 1, n)
        pts = np.stack([x + 0.50 + 0.10 * np.sin(5 * s_), y - 1.65 + 1.75 * s_ - 0.55, 0.205 + 0.018 * np.sin(11 * s_)], 1)
        L.b.set(pts, (0, 0, 1), np.full(n, 0.27), 0.085 + 0.018 * np.sin(17 * s_), None, 0.0, 1.0)
        a, c = need("cua"), need("cub")
        M.BC.legs(a, True), M.BC.legs(c, True)                  # inside the lion they had none
        ln = need("lunch")
        # the one on the right of the picture eats, the other one waves with the chopsticks
        ya, yc = y - 0.66, y + 0.70
        Ma, k = tr((x + 0.02, ya, 0.035)) @ rot(PI / 2, 4, "Z"), a.k
        cyc = (t * 0.62) % 1.0
        up = ease(cyc, 0.30, 0.55) * (1 - ease(cyc, 0.72, 0.95))
        zz = a.off / k
        Bw = Ma @ P(0.075 * k, -0.300 * k, (1.010 + zz) * k + 0.0)
        mo = Ma @ P(-0.010, (-0.135) * k, (1.445 + zz) * k)
        tip = (Bw + P(0, 0, 0.060)).lerp(mo + P(0.030, 0, -0.012), up)
        dr = (Ma.to_3x3() @ V3((0.62, 0.42, -0.10 + 0.05 * up))).normalized()
        G_ = tip - dr * 0.150
        fw = Ma.to_3x3() @ V3((0.55, -0.55, 0.35))
        chew = 0.10 * max(0.0, S(11 * t)) * (1 - up) + 0.30 * ease(cyc, 0.48, 0.55) * (1 - ease(cyc, 0.60, 0.68))
        a.sit(x + 0.02, ya, PI / 2, 0.035, hands=(M.fist(0, tuple(G_), tuple(dr), tuple(fw), k), M.fist(1, tuple(Bw + P(0, 0, 0.026)), (0, 0, 1), tuple(Ma.to_3x3() @ V3((-0.80, -0.75, 0))), k)), hint=(0.60, 0.45, -0.60), head=0.30 * (1 - wave) * S(0.6 * t) * 0.3 + 0.25 * wave, nod=0.12 - 0.05 * up, face=dict(lids=0.9 - blink(0.4), smile=0.35, jaw=chew))
        a.g.hands[0].sign("fist"), a.g.hands[1].sign("hang")
        Mq = lambda at, d: tr(at) @ V3(d).to_track_quat("Z", "Y").to_matrix().to_4x4()    # noqa: E731
        ln.set(tr(Bw), Mq(G_, dr), tr(tip) @ rot(1.2, 4, "Z") if 0.30 < cyc < 0.60 else None)
        Mc = tr((x + 0.02, yc, 0.035)) @ rot(PI / 2, 4, "Z")
        k2, z2 = c.k, c.off / c.k
        wv = 0.09 * S(8.5 * t) * wave
        wr = M.world(Mc, k2, (-0.300 + wv * 0.4, -0.200, 1.02 + z2 + 0.42 * wave), (-0.12 + 2.2 * wv, -0.14 - 0.5 * (1 - wave), 0.98 * wave + 0.05), (0.05, -0.95, -0.12)) if wave > 0.02 else M.world(Mc, k2, (-0.120, -0.300, 0.775 + z2), (0.10, -0.95, -0.12), (0.0, 0.10, -1.0))
        c.sit(x + 0.02, yc, PI / 2, 0.035, hands=(wr, M.world(Mc, k2, (0.120, -0.300, 0.775 + z2), (-0.10, -0.95, -0.12), (0.0, 0.10, -1.0))), hint=(0.65, 0.40, -0.60), head=-0.20 + 0.25 * wave, face=dict(lids=1 - blink(1.1), smile=0.75, jaw=0.05 + 0.20 * wave))
        c.g.hands[0].sign("open" if wave > 0.02 else "rest"), c.g.hands[1].sign("rest")

    def lettuce(own, dy=0.0, turn=0.0, cut=0.0):
        """It hangs from the lintel of that house."""
        q = need("let")
        M.show(q.obs, True)
        q.root.matrix_world = own @ tr((0, dy, 0)) @ rot(0.05 * S(1.7 * t) + turn, 4, "X") @ rot(0.04 * S(1.3 * t), 4, "Y")
        return q

    hero, wide = P(0, 0, 1), 6.0

    # ---- at night, in my room
    def home(leaf=1.0, lamp=1.0, hall=1.0, near=26.0, x=0.55):
        night(x)
        need("room").set(True, lamp, hall, leaf, 1.0, near)
        st.m["_shade"].inputs["Emission Strength"].default_value = 4.0

    def out_there(y=-1.42, k=KN, at=(0, -0.34, 1.02), e=1.0, **kw):
        """In the hallway, dancing on the spot, its face to my door."""
        q = need("wild")
        q.set(AT(RX, y, PI, k), b, e, at=at, **kw)
        return q
    if w in ("hook", "year"):
        home(near=20.0)
        q = out_there(e=0.80, at=(0, -0.34, 1.00), look=(0, 0.02, 0), jaw=0.10 + 0.05 * S(b), gaze=(0, -9 * ease(t, T("shoes1") + 0.3, T("shoes1") + 0.8) if w == "hook" else 0))
        a = ease(t, T("shoes1") + 0.40, T("shoes1") + 0.80) if w == "hook" else 0.0
        F(0, (RX - 0.55, 0.30, 1.05), (RX, -1.30, 0.25 + 1.05 * a), 0.35, 30.0 - 12 * a, HALLC), F(1, (RX + 0.55, 0.10, 1.2 + 0.7 * a), (RX, -1.3, 0.2 + 0.7 * a), 0.3, 20.0 - 9 * a, HALLC)
        st.area[0].visible_glossy = True
        hero, wide = P(RX, -1.30 + 0.45 * a, 0.2 + 1.1 * a), 5.0
    elif w == "keep":
        home(near=30.0)
        out_there(look=(0, 0.06, 0))
        need("me").play(RX + 0.12, 2.70, 0.0, 0.0, lift, sit=True, face=dict(lids=1), nod=0.10)
        F(0, (RX - 0.30, 0.30, 1.9), (RX, -1.1, 1.2), 0.4, 13.0, HALLC), F(1, (RX - 1.0, 2.5, 1.5), (RX + 0.12, 2.3, 0.8), 0.4, 5.0, WARM)
        hero, wide = P(RX, -0.7, 1.2), 9.0
    elif w == "cant":
        home(near=30.0)
        k = ease(t, T("cant") - 0.20, T("cant") + 0.35) * (1 - ease(t, T("cant") + 0.85, T("cant") + 1.35))      # one paw comes over the threshold, and goes back
        y = -1.30 + 0.0 * k
        q = need("wild")
        fr = (-0.190, -0.080 - 0.86 * k, 0.17 * S(PI * min(1, k)) + 0.05 * k, -0.25 * k)
        q.set(AT(RX, y, PI, KN), b, 0.75 * (1 - 0.6 * k), at=(0, -0.34, 1.02 - 0.05 * k), look=(0.10 * k, 0.10 + 0.12 * k, 0.12 * k), jaw=0.12, ear=(0.7 * k, 0.7 * k) if k > 0.02 else None, feet=(fr if k > 0.01 else None, None, None, None), gaze=(0, -10 * k))
        need("me").play(RX + 0.12, 2.70, 0.0, 0.0, lift, sit=True, face=dict(lids=1), nod=0.05)
        F(0, (RX - 0.45, 0.45, 1.85), (RX, -0.9, 1.1), 0.4, 15.0, HALLC)
        hero, wide = P(RX, -0.35, 1.0), 7.0
    elif w == "paper":
        home(near=30.0)
        k = ease(t, T("paper") + 1.35, T("paper") + 2.05)
        j = ease(t, T("paper") + 2.10, T("paper") + 2.45) * (1 - 0.35 * ease(t, T("paper") + 2.5, T("paper") + 3.0))      # it smells the paper, and shrinks back
        need("wild").set(AT(RX, -1.40 - 0.10 * j, PI, KN), b, 0.45, at=(0.12 * k * (1 - j), -0.42 * (1 - 0.3 * j), 1.04), look=(0.42 * k * (1 - 1.7 * j), 0.05 - 0.10 * j, 0.15 * k), jaw=0.05 + 0.25 * j, lids=1.0 - 0.45 * j, ear=(0.9 * j, 0.9 * j), gaze=(18 * k * (1 - j), 0))
        F(0, (RX - 0.30, 1.30, 1.75), (RX + 0.62, 0.45, 1.5), 0.4, 9.0 * (1 - k) + 3, WARM), F(1, (RX + 0.35, 0.50, 1.80), (RX - 0.2, -0.7, 1.35), 0.35, 11.0, HALLC)
        hero, wide = P(RX + 0.66, 0.42, 1.5).lerp(P(RX - 0.30, -0.50, 1.35), k), 6.0
    elif w == "leave":
        home(near=26.0)
        out_there(-1.30, KN, (0, -0.36, 1.02), 0.32, look=(0, 0.0, 0), jaw=0.06, lids=1 - max(0.0, 1 - abs(t - T("leave") - 0.75) / 0.16), gaze=(8, 0))
        F(0, (RX - 0.62, 0.30, 1.65), (RX - 0.15, -0.8, 1.35), 0.30, 9.0, HALLC), F(1, (RX + 0.2, 0.2, 2.0), (RX - 0.15, -0.9, 1.4), 0.2, 4.0, WARM)
        st.area[0].visible_glossy = True
        hero, wide = P(RX - 0.18, -0.66, 1.38), 4.5
    elif w in ("got", "long", "called"):
        home(leaf=1.0, near=16.0)
        kd = need("me")
        tired = 0.42 if w == "got" else 0.30
        dz = max(0.0, S(1.1 * (t - t0) + 0.4)) if w == "got" else 0.0
        F(0, (RX - 0.35, 0.70, 1.75), (RX + 0.3, 2.6, 0.9), 0.5, 21.0, HALLC), F(1, (RX - 1.15, 1.9, 1.3), (RX + 0.3, 2.6, 0.9), 0.4, 11.0, WARM)
        if w == "got":
            kd.play(RX + 0.12, 2.70, 0.0, 0.0, lift, sit=True, face=dict(lids=1 - tired - 0.35 * dz, smile=-0.10), nod=0.10 + 0.16 * dz, tilt=0.06)
            hero, wide = P(RX + 0.12, 2.55, 0.98), 6.0
        else:
            q = need("unc")
            ask = w == "long"
            g = ease(t, T("asked") - 0.30, T("asked") + 0.40) if ask else 1.0
            kd.play(RX + 0.12, 2.70, 0.0, 0.0, lift, sit=True, face=dict(lids=1 - 0.25 - 0.6 * blink(0.3), smile=-0.05, jaw=lips("g2") if ask else 0.0, gaze=(0, 4 * g)), nod=0.06 - 0.06 * g, head=0.55 * g)
            # he sits beside me on the bed, with a new pair of sticks on his knees
            zs, kf = 0.775 * q.k, 0.0
            dr = 0.775 - (0.47 + 0.115) / q.k
            Ms = AT(RX + 0.78, 2.72, -0.10, 1.0)
            ty = ease(t, T("called") - 0.35, T("called") + 0.15) if not ask else ease(t, T("asked") + 0.20, T("asked") + 0.80) * 0.6
            W = lambda p, f_, n: M.world(Ms, q.k, (p[0], p[1], p[2] - dr), f_, n)    # noqa: E731
            q.pose(Ms, dict(lids=0.86 - blink(0.9), smile=0.10, jaw=lips("k4") if not ask else 0.0, yaw=-0.75 * ty if ask else -0.75 + 0.75 * ease(t, T("called") + 0.45, T("called") + 0.95), nod=0.12), None, drop=dr, feet=((-0.115, -0.430, 0, 0), (0.115, -0.400, 0, 0)), lean=0.10,
                   hands=(W((-0.130, -0.330, 0.905), (0.30, -0.93, -0.18), (0.0, 0.12, -0.99)), W((0.130, -0.320, 0.905), (-0.30, -0.93, -0.18), (0.0, 0.12, -0.99))), hint=(0.70, 0.30, -0.65))
            hero, wide = (P(RX + 0.30, 2.60, 1.05), 7.0) if ask else (P(RX + 0.74, 2.66, 1.18), 6.0)

    # ---- in the hall, that morning
    elif w in ("gift", "red", "noise", "wink", "three"):
        day(3.2, 0.55, 0.22, (0.75, 0.20, -0.62))
        need("hall").set(True)
        X = HX
        L = need("tame")
        if w != "three":
            hit, hard = NB.last(t) if w in ("noise", "wink") else (9.0, 0)
            jog = hard * math.exp(-hit / 0.12) * S(hit * 60) if hit < 1 else 0.0
            wk = ease(t, T("it1") + 0.42, T("it1") + 0.54)                       # one lid falls shut, by itself
            ld = (0.34, 0.34) if w in ("gift", "red") else ((0.34 + 0.16 * jog, 0.34 - 0.16 * jog) if w == "noise" else (0.40, 0.40 * (1 - wk)))
            tug = 0.03 * S(9 * t) * (w == "red")
            L.set(AT(X + 0.05, 0.62, 0.0), 0.0, 0.0, at=(0, -0.42, 1.02 + 0.006 * jog), rump=(0, 1.75, 0.72), legs=False, lids=ld, look=(0.0, 0.10 + tug * 0.5, tug), jaw=0.04 + 0.02 * jog, ear=0.0, sway=0.35, wag=0.4 * jog)
        if w == "gift":
            # he hands it down to me
            k = ease(t, T("gave") - 0.55, T("gave") + 0.45)
            q, kd = need("unc"), need("me")
            Mu = AT(X - 1.28, -0.05, PI / 2 - 0.15)
            Mk = tr((X - 0.42, -0.12, 0)) @ rot(-PI / 2 + 0.10, 4, "Z")
            D0 = Mu @ P(0.0, -0.455, 1.120)
            D1 = Mk @ (M.Player.UP * kd.k)
            dp = D0.lerp(D1, k) + P(0, 0, 0.02 * S(PI * k))
            Md = tr(dp) @ rot(PI / 2 * 0.95, 4, "Z") @ rot(0.05, 4, "X")
            go = ease(t, T("drum1") + 0.10, T("drum1") + 0.60)                   # and lets go
            R_ = 0.222
            un = []
            for s in (-1, 1):
                sdv = Mu.to_3x3() @ V3((s, 0, 0))
                at = dp + sdv * (R_ + 0.012 + 0.10 * go) + P(0, 0, -0.17 + 0.05 * go) - (Mu.to_3x3() @ V3((0, -1, 0))) * (0.085 + 0.12 * go)
                un.append(M.B.grip(tuple(at), tuple(Mu.to_3x3() @ V3((-s * 0.12, -0.98, 0.10))), tuple(sdv * -1.0)))
            q.pose(Mu, dict(lids=0.86 - blink(0.5), smile=0.30, nod=0.26, yaw=0.0), None, lean=0.16 + 0.10 * k, hands=tuple(un), hint=(0.72, 0.30, -0.65))
            kh = []
            for s in (-1, 1):
                sdv = Mk.to_3x3() @ V3((s, 0, 0))
                r_ = 1 - 0.65 * ease(t, T("gave") - 0.75, T("gave") + 0.05)
                at = dp + sdv * (R_ + 0.010 + 0.05 * r_) + P(0, 0, -0.215 - 0.10 * r_) - (Mk.to_3x3() @ V3((0, -1, 0))) * (0.065 + 0.20 * r_)
                kh.append(M.B.grip(tuple(at), tuple(Mk.to_3x3() @ V3((-s * 0.12, -0.97, 0.16))), tuple(sdv * -1.0)))
            kd.play(X - 0.42, -0.12, -PI / 2 + 0.10, 0.0, sticks=(False, False), hands=tuple(kh), drum=True, wear=k > 0.985, hint=(0.75, 0.35, -0.55), nod=-0.16 + 0.26 * k, face=dict(lids=1 - blink(1.4), smile=0.45 + 0.2 * k))
            kd.d.set(Md)
            F(0, (X - 1.3, -2.1, 2.2), (X - 0.7, 0, 1.0), 0.9, 55, DAYL)
            hero, wide = P(X - 0.80, -0.08, 1.15), 9.0
        elif w == "red":
            q = need("unc")
            Mu = AT(X + 0.60, 0.20, -1.36)                                       # beside its head
            bow = L.h.at((0, -0.12, 0.445))
            pull = ease(t, T("red1") + 0.05, T("red1") + 0.45) * (1 - 0.6 * ease(t, T("red1") + 0.70, T("red1") + 1.0))
            hs = []
            for i, s in enumerate((-1, 1)):
                at = bow + P(0.040 + 0.030 * pull, -s * (0.045 + 0.030 * pull), 0.004)
                fdir = V3((-0.92, s * 0.18, 0.10)).normalized()
                hs.append(M.B.grip(tuple(at - fdir * 0.150), tuple(fdir), (0.0, s * 0.95, -0.20)))
            q.pose(Mu, dict(lids=0.80 - blink(0.2) * 0.7, smile=0.20, nod=0.20, yaw=-0.12, jaw=lips("k1")), None, lean=0.08, hands=tuple(hs), hint=(0.75, 0.35, -0.55))
            F(0, (X - 1.1, -1.7, 2.1), (X + 0.15, 0.3, 1.4), 0.7, 42, DAYL)
            hero, wide = tuple(bow), 7.0
        elif w == "noise":
            q, kd = need("unc"), need("me")
            bang = [T("noise"), T("noise") + 0.24, T("noise") + 0.48]
            j = max((math.exp(-(t - h) / 0.10) if t >= h else 0.0) for h in bang)
            kd.play(X - 0.62, -0.55, 0.55, 0.0, lift, face=dict(lids=1 - 0.9 * min(1.0, j * 1.3), smile=0.55, jaw=0.15), nod=0.08, head=-0.2)
            Mu = AT(X + 0.62, 0.05, -0.55)
            q.pose(Mu, dict(lids=0.86 - blink(0.5), smile=0.18, nod=0.14, yaw=-0.25, jaw=lips("k1")), None, hint=(0.75, 0.35, -0.55), hands=(M.world(Mu, q.k, (-0.100, -0.285, 1.110), (0.55, -0.45, 0.45), (0.10, 0.92, 0.25)), M.world(Mu, q.k, (0.110, -0.300, 1.135), (-0.80, -0.40, 0.25), (-0.10, 0.92, 0.25))))
            F(0, (X - 1.5, -2.0, 2.2), (X - 0.4, -0.2, 1.0), 0.9, 60, DAYL)
            hero, wide = P(X - 0.60, -0.62, 1.0), 10.0
        elif w == "wink":
            F(0, (X - 1.0, -1.7, 1.9), (X, 0.2, 1.1), 0.7, 30, DAYL)
            hero, wide = tuple(L.h.at((0, -0.38, 0.09))), 6.0
        else:
            # three bows, and the lion goes home: how it ought to be
            up = ease(t, T("home1") - 0.25, T("home1") + 0.35)
            n = [T("three1") - 0.05, T("three1") + 0.42, T("three1") + 0.89]
            bk = max(max(0.0, 1 - abs(t - h - 0.18) / 0.26) for h in n)
            bk = bk * bk * (3 - 2 * bk)
            bb = (t - t0) * 2.1
            cu, cv = need("cua"), need("cub")
            z = 1.24 - 0.62 * bk + 0.76 * up
            L.set(AT(X + 0.05, 0.75, 0.0), bb, 0.35 * (1 - up), at=(0, -0.34 + 0.30 * up, z), look=(0, 0.50 * bk - 0.40 * up, 0), jaw=0.10 + 0.2 * bk, lids=1 - 0.7 * bk, low=0.34 * bk, rump=(0, 1.55, 0.96), feet=((-0.12, 0.02, 0, 0), (0.12, 0.06, 0, 0), None, None) if up > 0.01 else None, hips=((-0.080, 0.150, 0.925), (0.080, 0.150, 0.925), None, None) if up > 0.25 else None, step=False)
            if up > 0.25:
                G_ = lambda s: M.B.grip((X + 0.05 + s * 0.235, 0.75 - 0.06, z - 0.285), (s * 0.10, 0.05, 1), (0, -1, 0.05))    # noqa: E731
                cu.stand(X + 0.05, 0.80, 0.0, -0.05 * (1 - up), hands=(G_(-1), G_(1)), hint=(0.8, 0.1, -0.4), face=dict(lids=1 - blink(0.2), smile=0.85, jaw=0.30))
                M.BC.legs(cu, False)
            kd = need("me")
            kd.play(X - 1.02, -0.20, 0.75, 0.0, (0.12 * abs(S(bb * PI)), 0.12 * abs(C(bb * PI))), face=dict(lids=1, smile=0.5), nod=0.05)
            Mu = AT(X + 1.15, 0.55, -0.65)
            smile_(need("unc"), X + 1.15, 0.55, -0.65, dict(lids=0.85, smile=0.35, nod=0.10), None, hands=(M.world(Mu, 1.0, (-0.100, -0.285, 1.110), (0.55, -0.45, 0.45), (0.10, 0.92, 0.25)), M.world(Mu, 1.0, (0.110, -0.300, 1.135), (-0.80, -0.40, 0.25), (-0.10, 0.92, 0.25))), hint=(0.75, 0.35, -0.55))
            F(0, (X - 1.5, -2.0, 2.4), (X, 0.6, 1.0), 1.0, 70, DAYL)
            hero, wide = P(X, 0.3, 1.1), 11.0

    # ---- in the street: our lion
    elif w in ("street", "two", "follows", "always", "hang", "chew", "spit", "luck"):
        day()
        need("street").set(True, 0.0, None, 0.0, t)
        L = need("tame")
        if w in ("street", "follows", "always"):
            y = {"street": 0.35, "follows": 1.15, "always": 2.05}[w]
            yl = y + VS * u                                      # where its middle is; I am in front of it
            wx = lambda t_: 0.22 * S(0.9 * t_)    # noqa: E731
            pth = lambda q: AT(wx(t + (q - b) * NB.STREET), y + VS * (u + (q - b) * NB.STREET), PI + 0.10 * C(0.9 * (t + (q - b) * NB.STREET)))    # noqa: E731
            L.set(pth(b), b, 0.9, path=pth, cyc=2.0, look=(-0.18 * S(0.9 * t - 0.6), 0.02, 0))
            need("me").play(wx(t + 1.6) - 0.05, yl + 1.95, PI + 0.06 * S(1.1 * t), 0.0, lift, step=VS * u, face=dict(lids=1 - blink(0.3), smile=0.55, jaw=0.08), nod=0.02, head=0.12 * S(1.3 * t))
            if w == "street":
                aunty(-2.15, 3.55, PI / 2 + 0.55, dict(lids=1 - blink(0.9), smile=0.6), (-0.2, 0.0))
                smile_(need("mr"), 2.30, 4.60, -PI / 2 - 0.65, dict(lids=0.9 - blink(0.1), smile=0.6, jaw=0.15), b)
                smile_(need("lady"), -2.40, 5.10, PI / 2 + 0.80, dict(lids=1 - blink(1.7), smile=0.6), b + 0.03)
                F(0, (0.2, 9.0, 3.6), (0, 2.4, 1.0), 2.0, 210, DAYL)
                hero, wide = P(0, yl + 1.3, 1.1), 16.0
            elif w == "follows":
                smile_(need("mr"), 2.45, 2.2, -PI / 2 - 0.5, dict(lids=0.9 - blink(0.1), smile=0.6, jaw=0.15), b)
                F(0, (0.6, yl + 5.0, 2.6), (0, yl + 1.4, 1.0), 1.2, 95, DAYL)
                hero, wide = P(0, yl + 1.9, 1.0), 8.0
            else:                                               # boots, and behind them two pairs of shoes
                F(0, (-2.4, yl + 1.2, 1.5), (0, yl + 0.4, 0.3), 1.0, 90, DAYL)
                hero, wide = P(-0.05, yl + 0.3, 0.12), 14.0
        elif w == "two":
            up = 1 - ease(t, T("one1") - 0.30, T("one1") + 0.10)
            z = 1.24 + 0.76 * up
            X0, Y0 = 0.05, 6.05
            cx, cy = 0.50 * up, 0.66 + 0.80 * (1 - up)
            L.set(AT(X0, Y0, PI), b, 0.85 * (1 - up), at=(0, -0.34 + 0.30 * up, z), look=(0, -0.36 * up, 0.05 * S(3 * t) * up), rump=(0, 1.50, 0.97), jaw=0.18 if up > 0.5 else None, lids=1 - 1.0 * max(0.0, 1 - abs(t - T("one1") - 0.42) / 0.14), feet=((-0.12, 0.02, 0, 0), (0.12, 0.05, 0, 0), (cx - 0.12, cy, 0, 0), (cx + 0.12, cy - 0.04, 0, 0)) if up > 0.01 else None, step=up < 0.5, hips=((-0.080, 0.150, 0.925), (0.080, 0.150, 0.925), (cx - 0.080, cy + 0.120, 0.925), (cx + 0.080, cy + 0.120, 0.925)) if up > 0.01 else None)
            if up > 0.22:
                cu, cv = need("cua"), need("cub")
                Mw = AT(X0, Y0, PI)
                G_ = lambda s: M.B.grip(tuple(Mw @ P(s * 0.235, -0.04 - 0.30 * (1 - up), z - 0.285)), tuple(Mw.to_3x3() @ V3((s * 0.10, 0.05, 1))), tuple(Mw.to_3x3() @ V3((0, -1, 0.05))))    # noqa: E731
                q_ = Mw @ P(0, 0.05, 0)
                cu.stand(q_.x, q_.y, PI, -0.10 * (1 - up), hands=(G_(-1), G_(1)), hint=(0.8, 0.1, -0.4), face=dict(lids=1 - blink(0.6), smile=0.9, jaw=0.35), nod=-0.03, tilt=0.04 * S(3 * t))
                M.BC.legs(cu, False)
                q_ = Mw @ P(cx, cy + 0.02, 0)
                cv.stand(q_.x, q_.y, PI, -0.12 * (1 - up), lean=0.10, hands=(M.world(Mw, 1.0, (cx - 0.30, cy - 0.16, 1.42), (-0.55, -0.25, 0.75), (0.1, -0.95, 0.1)), None), face=dict(lids=1 - blink(1.0), smile=0.9, jaw=0.30), nod=-0.06, tilt=-0.10)
                M.BC.legs(cv, False)
            F(0, (-1.2, 9.3, 2.4), (X0, 6.4, 1.3), 1.1, 110, DAYL)
            hero, wide = P(X0, 6.55, 1.45), 9.0
        else:
            # the lettuce over a green door on the left side of the street
            st_ = need("street")
            dd = st_.door[(-1, 0)]
            own = tr(dd + P(0.42, 0, 2.02))
            Y0 = dd.y
            a = ease(t, T("lettuce") + 0.55, T("chews") - 0.20) if w == "hang" else 1.0
            Mw = AT(-1.95 - 0.38 * a, Y0, -PI / 2)
            hd = dict(at=(0, -0.42 - 0.13 * a, 1.24 + 0.20 * a), look=(0.12 * S(1.1 * t) * (1 - a), -0.12 - 0.12 * a, 0.10 * S(2.2 * t) * (1 - a)))
            if w == "hang":
                L.set(Mw, b, 0.7 * (1 - 0.75 * a), jaw=0.10 + 0.75 * ease(t, T("chews") - 0.75, T("chews") - 0.22), gaze=(0, -14), **hd)
                lettuce(own)
                need("me").play(-1.75, Y0 + 1.45, 0.35, 0.0, lift, face=dict(lids=1 - blink(0.3), smile=0.5), nod=-0.03)
                F(0, (-0.6, Y0 - 1.9, 2.3), (-2.8, Y0, 1.5), 0.9, 70, DAYL)
                hero, wide = P(-2.85, Y0, 1.62), 8.0
            else:
                ch = 0.5 + 0.5 * S((t - T("chews")) * 2 * PI * 3.1)
                go = T("spits") + 0.02
                op = ease(t, go - 0.10, go + 0.06) * (1 - ease(t, go + 0.75, go + 1.1))
                L.set(Mw, b, 0.30 if w != "luck" else 0.8, jaw=(0.10 + 0.30 * ch) if t < go - 0.10 else (0.10 + 0.85 * op if t < go + 1.1 else None), lids=(0.55 + 0.45 * (1 - ch)) if w == "chew" else None, gaze=(0, 0), look=(0.85 + 0.15 * (w == "spit"), 0.06 * ch, 0.06 * S(9 * t) * (w == "chew")), at=(0, -0.42, 1.28))
                lv = need("leaves")
                mth = L.h.at((0, -0.40, -0.135))
                fw = (L.h.root.matrix_world.to_3x3() @ V3((0, -1, 0))).normalized()
                r = random.Random(12)
                for i in range(26):
                    q3 = [r.uniform(-1, 1) for _ in range(6)]
                    if w == "chew":
                        if i < 7:                               # what still hangs out of the mouth
                            p = L.h.at((0.25 * (i / 3 - 1), -0.415 + 0.05 * abs(i / 3 - 1) ** 2, -0.150 - 0.030 * ch))
                            lv.set(i, tr(p) @ L.h.root.matrix_world.to_quaternion().to_matrix().to_4x4() @ rot(1.95 + 0.25 * q3[0] + 0.25 * ch, 4, "X") @ rot(0.8 * q3[1], 4, "Z") @ Matrix.Scale(0.62, 4))
                        continue
                    s_ = t - go - 0.05 - 0.30 * (i / 26)
                    if s_ < 0:
                        continue
                    v = fw * (2.0 + 1.5 * abs(q3[0])) + P(1.15 * q3[1], 0.9 * q3[1], 1.5 + 1.3 * q3[2])
                    dg = 1.6
                    p = mth + v * ((1 - math.exp(-dg * s_)) / dg) - P(0, 0, 1) * (1.55 * s_ * s_ if s_ < 3 else 0)
                    if i == 3 and w == "luck":
                        continue
                    fl = max(0.012, p.z)
                    on = p.z <= 0.012
                    lv.set(i, tr((p.x, p.y, fl)) @ rot(q3[3] * 3 + (3.0 * s_ * q3[4] if not on else 0), 4, "Z") @ rot(PI / 2 * 0.95 if on else q3[5] * 2 + 6 * s_ * q3[2], 4, "X") @ rot(0 if on else 5 * s_ * q3[0], 4, "Y") @ Matrix.Scale(0.80, 4))
                if w == "luck":
                    # one has landed on his cap
                    M1 = smile_(need("mr"), -2.62, 5.54, 1.95, dict(lids=0.75 - blink(0.9) * 0.6, smile=0.75, jaw=0.35 + 0.12 * S(13 * t), nod=-0.05), b)
                    bpy.context.view_layer.update()
                    H_ = need("mr").hat.matrix_world
                    lv.set(3, H_ @ tr((0.02, -0.055, 0.112)) @ rot(-0.35, 4, "Z") @ rot(1.35, 4, "X") @ Matrix.Scale(1.05, 4))
                    smile_(need("lady"), -2.92, 4.82, 1.90, dict(lids=0.8 - 0.6 * blink(1.9), smile=0.65, jaw=0.30 + 0.12 * S(12 * t + 1)), b + 0.04)
                    L.set()
                    for i in range(26):
                        if i != 3:
                            lv.set(i, tr((-2.0 + 0.9 * S(i * 2.4), 5.1 + 1.0 * C(i * 1.7), 0.014)) @ rot(i, 4, "Z") @ rot(PI / 2 * 0.95, 4, "X") @ Matrix.Scale(0.8, 4))
                    F(0, (-0.7, 6.2, 1.9), (-2.7, 5.3, 1.5), 1.2, 48, DAYL)
                    hero, wide = P(-2.55, 5.50, 1.56), 7.0
                    del M1
                else:
                    F(0, (-2.0, Y0 - 2.4, 2.2), (-2.7, Y0, 1.30), 0.9, 62, DAYL)
                    hero, wide = tuple(mth), (6.0 if w == "chew" else 9.0)

    # ---- in the street: the other one
    elif w in ("last", "nospit", "swallow", "down", "across", "eating", "kept", "dancing", "slow", "baby", "sped", "broke", "ending", "played", "bows", "gone"):
        day()
        need("street").set(True, 0.0, None, 0.0, t)
        Lw = need("wild") if w in ("last", "nospit", "swallow", "down", "across", "dancing", "baby", "ending", "bows") else None
        Y = LAST
        if w in ("last", "nospit", "swallow", "down", "across"):
            Mw = AT(1.42, Y, PI / 2, KW)
            kd = need("me") if w in ("last", "swallow") else None
            if w == "last":
                a = ease(t, T("last1") - 0.2, T("last1") + 1.0)
                pth = lambda q: AT(1.05 + 1.03 * ease(t + (q - b) * NB.STREET, t0 - 0.6, t0 + 1.35), Y, PI / 2, KW)    # noqa: E731
                Lw.set(pth(b), b, 0.75, path=pth, cyc=2.0, at=(0, -0.40, 1.02 + 0.24 * a), look=(0, -0.24 * a, 0), jaw=0.15 + 0.4 * a, gaze=(0, -10))
                dd = need("street").door[(1, 1)]
                lettuce(tr(dd + P(-0.42, 0, 1.92)))
                kd.play(1.05, Y - 1.35, PI - 0.55, 0.0, lift, face=dict(lids=1 - blink(0.3), smile=0.35), nod=-0.03)
                F(0, (1.0, 16.2, 2.8), (2.4, 13.0, 1.3), 1.4, 110, DAYL)
                hero, wide = P(2.2, Y, 1.5), 12.0
            elif w == "nospit":
                still_ = ease(t, t0, t0 + 0.25)
                Lw.set(Mw, b, 0.22 * (1 - still_) + 0.05, at=(0, -0.42, 1.06), look=(-0.30, 0.0, 0.04 * S(1.1 * t)), jaw=0.0, lids=1 - max(0.0, 1 - abs(u - 0.75) / 0.13), gaze=(-20, 0), step=False)
                cousins()
                F(0, (3.0, 11.0, 2.3), (1.6, Y, 1.4), 0.7, 34, DAYL), F(1, (-1.2, 11.4, 2.2), (-3.0, 11.5, 0.9), 0.8, 26, DAYL)
                st.area[0].visible_glossy = True
                hero, wide = tuple(Lw.h.at((0, -0.36, 0.05))), 4.0
            elif w == "swallow":
                g = ease(t, T("swallow") - 0.02, T("swallow") + 0.80)
                nd = ease(t, t0 - 0.2, t0 + 0.25)
                Lw.set(Mw, b, 0.05, at=(0, -0.40, 1.08 + 0.10 * nd), look=(0, -0.42 * nd + 0.30 * ease(t, T("swallow") + 0.75, T("swallow") + 1.1), 0), jaw=0.02, lids=1 - 0.9 * ease(t, t0, t0 + 0.2) * (1 - ease(t, T("swallow") + 0.7, T("swallow") + 0.95)), gulp=g if 0.0 < g < 1 else None, step=False)
                kd.play(2.45, Y - 1.55, PI + 0.55, 0.0, lift, face=dict(lids=1, smile=-0.2), nod=0.0)
                F(0, (0.2, 15.6, 2.6), (1.4, Y, 1.2), 1.0, 85, DAYL)
                hero, wide = P(1.5, Y + 0.3, 1.25), 8.0
            elif w == "down":
                # its face; then its beard; then what stands under it
                k = ease(t, T("looked") + 0.10, T("noshoes") - 0.10)
                sp = max(0.0, S(PI * min(1.0, max(0.0, (t - T("noshoes") - 0.35) / 0.5))))     # the claws feel the stone
                Lw.set(AT(1.36, Y, PI / 2 + 0.50, KW), b, 0.75, at=(0, -0.32, 1.04), look=(0.35 * (1 - k), 0.0, 0), jaw=0.05, gaze=(14 * (1 - k), 0), ear=None)
                F(0, (3.0, 12.3, 1.8), (1.7, Y, 0.9), 0.6, 26, DAYL), F(1, (2.6, 15.0, 0.9), (1.6, Y, 0.1), 0.6, 26 * k, DAYL)
                hero, wide = P(1.95, 13.1, 1.35).lerp(P(1.60, 13.05, 0.10), k), 8.0
                del sp
            else:
                Lw.set(Mw, b, 0.8, at=(0, -0.38, 1.04), look=(0, 0.02, 0))
                k = ease(t, T("cousins2") + 0.40, T("cousins2") + 1.10)
                cousins()
                F(0, (-0.8, 12.6, 2.4), (-3.0, 11.5, 0.8), 1.0, 60, DAYL), F(1, (3.2, 11.6, 2.2), (1.6, Y, 1.1), 0.9, 58, DAYL)
                hero, wide = P(1.0, 13.2, 1.1).lerp(P(-2.95, 11.55, 0.85), k), 8.0
        elif w == "eating":
            cousins(1.0, ease(t, T("eating") + 0.30, T("eating") + 0.65), True)
            F(0, (-0.9, 13.0, 2.0), (-3.0, 11.5, 0.8), 0.8, 48, DAYL)
            hero, wide = P(-2.85, 11.5, 0.85), 9.0
        elif w in ("kept", "dancing", "slow", "baby", "sped", "broke", "ending", "played", "bows"):
            kd = need("me") if w != "baby" else None
            Mw = AT(WS[0], WS[1], PI, KW)
            brk = T("broke")
            scared = dict(lids=1.12 - 0.9 * blink(0.8), smile=-0.25, jaw=0.06, gaze=(0, 6))
            half = t >= brk - 1e-4
            sticks = (True, True)
            if w == "kept":
                kd.play(*MS, 0.0, 0.0, lift, face=scared, nod=-0.05, lean=-0.04)
                aunty(2.05, 13.55, -1.95, dict(lids=1 - blink(0.9), smile=0.6), (0.3, 0.0))
                smile_(need("mr"), 1.55, 15.05, -0.75, dict(lids=0.92 - blink(0.7), smile=0.62, jaw=0.18), b)
                F(0, (-1.6, 12.6, 2.2), (0.3, 14.3, 1.0), 0.9, 62, DAYL)
                hero, wide = P(MS[0], MS[1] - 0.1, 1.12), 7.0
            elif w == "dancing":
                kd.play(*MS, 0.0, 0.0, lift, face=scared, nod=-0.05)
                Lw.set(Mw, b, 1.25, at=(0.10 * S(b * PI / 4), -0.36, 1.06), low=0.06 + 0.06 * S(b * PI / 2))
                crowd()
                aunty(1.95, 13.30, -1.45, dict(lids=1 - blink(0.9), smile=0.6), (0.2, 0.0), 1.0, 0.012 * abs(S(b * PI)))
                F(0, (-0.8, 15.8, 3.0), (0.3, 12.0, 1.0), 1.4, 130, DAYL)
                hero, wide = P(WS[0], WS[1] + 0.8, 1.1), 12.0
            elif w == "slow":
                kd.play(*MS, 0.0, 0.0, lift, face=scared, nod=0.10)
                F(0, (1.4, 12.9, 2.1), (0.3, 13.9, 0.8), 0.7, 32, DAYL)
                hero, wide = P(MS[0], MS[1] - 0.38, 0.78), 7.0
            elif w == "baby":
                k = ease(t, T("looked2") - 0.30, T("looked2") + 0.42)
                bk = 1 - ease(t, T("sped") - 0.25, T("sped"))
                Lw.set(Mw, b, 0.30 - 0.22 * k, at=(-0.10 * k, -0.36 - 0.10 * k, 1.06 - 0.02 * k), look=(-1.02 * k * bk, 0.02, 0.10 * k), jaw=0.06 + 0.22 * ease(t, T("baby"), T("baby") + 0.8), lids=1.0, gaze=(-8 * k, 0), ear=(0, 0))
                aunty(1.95, 13.10, -1.75, dict(lids=1 - blink(0.9), smile=0.55), (-0.55 * k, 0.05), 1.0, 0.010 * S(3 * t))
                F(0, (-0.9, 14.6, 2.6), (1.0, 12.8, 1.2), 0.9, 62, DAYL)
                hero, wide = tuple(Lw.h.at((0, -0.36, 0.06))), 9.0
            elif w == "sped":
                kd.play(*MS, 0.0, 0.0, lift, face=dict(lids=1.05, smile=-0.35, jaw=0.10, gaze=(0, 8)), nod=-0.04, lean=0.03, head=0.05 * S(11 * t))
                smile_(need("mr"), 1.45, 15.35, -0.55, dict(lids=0.92 - blink(0.7), smile=0.62, jaw=0.25), b)
                F(0, (-0.9, 12.7, 1.9), (0.3, 14.3, 1.0), 0.7, 40, DAYL)
                hero, wide = P(MS[0], MS[1] - 0.1, 1.05), 7.0
            elif w == "broke":
                sh = math.exp(-max(0, t - brk) / 0.10) * (t >= brk)
                fz = ease(t, brk, brk + 0.12)
                lf = lift if t < brk else (0.03 + 0.05 * ease(t, brk, brk + 0.25), 0.05 + 0.05 * ease(t, brk, brk + 0.3))
                kd.play(*MS, 0.0, 0.0, lf, half=half, face=dict(lids=1.05 + 0.12 * fz, smile=-0.45, jaw=0.10 + 0.35 * fz, gaze=(0, -14)), nod=0.14, lean=-0.02 * sh)
                if half:                                        # the other half turns over in the air
                    s_ = t - brk
                    d0 = kd.d.root.matrix_world
                    p = d0 @ P(-0.05, -0.02, 0.03) + P(0.55, -0.85, 1.75) * s_ - P(0, 0, 4.9) * s_ * s_
                    if p.z < 0.012:
                        p.z = 0.012
                    kd.top.set(tr(p) @ rot(min(s_, 0.62) * 17, 4, "X") @ rot(0.8, 4, "Y") @ tr((0, 0, -0.16)))
                F(0, (1.5, 12.9, 2.1), (0.3, 13.9, 0.9), 0.7, 34, DAYL)
                hero, wide = P(MS[0], MS[1] - 0.32, 0.88), 8.0
            elif w == "ending":
                a = ease(t, t0 - 0.2, t0 + 1.0)
                idea = ease(t, T("ending1") - 0.10, T("ending1") + 0.25)
                Lw.set(AT(WS[0], WS[1] + 0.34 + 0.24 * a, PI, KW), 0.2 * t, 0.05, at=(0, -0.44 - 0.08 * a, 1.04 - 0.02 * a), look=(0, 0.03, 0.05 * S(0.9 * t)), jaw=0.04 + 0.05 * S(1.3 * t), gaze=(0, 0), lids=1 - blink(1.35), step=False)
                kd.play(*MS, 0.0, 0.0, (0.07, 0.10), half=True, face=dict(lids=1.12 - 0.9 * blink(2.0), smile=-0.30 + 0.25 * idea, jaw=0.08, gaze=(0, 3 - 14 * idea * (1 - ease(t, T("ending1") + 0.6, T("ending1") + 0.9)))), nod=-0.06 + 0.12 * idea * (1 - ease(t, T("ending1") + 0.6, T("ending1") + 0.9)), lean=-0.07)
                F(0, (-2.2, 13.3, 2.6), (0.3, 13.4, 1.1), 1.0, 80, DAYL)
                hero, wide = P(MS[0], MS[1] - 0.25, 1.15), 10.0
            elif w == "played":
                kd.play(*MS, 0.0, 0.0, (0.05, lift[1]), half=True, face=dict(lids=1.0, smile=-0.10, gaze=(0, 5)), nod=0.0)
                F(0, (-1.0, 12.8, 2.0), (0.3, 14.1, 0.9), 0.7, 38, DAYL)
                hero, wide = P(MS[0], MS[1] - 0.25, 0.90), 7.0
            else:
                B3 = NB.bows()
                bk = 0.0
                for i, h in enumerate(B3):
                    hold = 0.30 if i < 2 else 9.0
                    bk = max(bk, (0.72 + 0.14 * i) * ease(t, h - 0.10, h + 0.16) * (1 - (ease(t, h + hold, h + hold + 0.26) if i < 2 else 0.0)))
                Lw.set(Mw, 0.0, 0.0, at=(0, -0.38 - 0.04 * bk, 1.04 - 0.64 * bk), look=(0, 0.52 * bk, 0), jaw=0.04, lids=1 - 0.95 * bk, low=0.38 * bk, ear=(0.9 * bk, 0.9 * bk), step=False)
                kd.play(*MS, 0.0, 0.0, (0.05, lift[1]), half=True, face=scared, nod=0.0)
                cb = max(ease(t, h, h + 0.25) * (1 - ease(t, h + 0.42, h + 0.7)) for h in B3)
                crowd(0.4, 0.55 * cb, 1.0)
                pf = ease(t, B3[2] + 0.12, B3[2] + 0.95)
                if pf > 0:                                      # the smoke of all the crackers of that day
                    q = need("puf")
                    for i in range(14):
                        aa = i * 2.4
                        q.set(i, P(WS[0] + 1.0 * C(aa) * (0.4 + 0.6 * pf), WS[1] + 0.6 + 0.85 * S(aa) * (0.4 + 0.6 * pf), 0.25 + 1.5 * pf * ((i * 0.37) % 1.0)), cam, 0.5 + 1.0 * pf, 0.80 * pf, (0.62, 0.58, 0.54), 0.0)
                    sw = need("swirl")
                    g = np.random.default_rng(3).random((420, 4))
                    aa, rr = g[:, 0] * 6.28 + 2.6 * pf * (1.2 - g[:, 1]), 0.3 + 1.35 * g[:, 1]
                    sw.set(np.stack([WS[0] + rr * np.cos(aa), WS[1] + 0.6 + rr * np.sin(aa), 0.02 + 1.9 * pf * g[:, 2]], 1), 0.35 * pf)
                F(0, (-0.6, 15.2, 2.6), (0.3, 12.2, 0.9), 1.2, 95, DAYL)
                hero, wide = P(WS[0], WS[1] + 0.9, 0.9), 9.0
        else:                                                   # gone: paper, and I
            kd = need("me")
            kd.play(*MS, 0.0, 0.0, (0.05, 0.05), half=True, face=dict(lids=1), nod=0.0, head=0.25 * S(1.6 * u))
            crowd(0.4, 0.0, 1.0)
            k = ease(t, t0 - 0.6, t0 + 1.7)
            sw = need("swirl")
            g = np.random.default_rng(3).random((420, 4))
            aa, rr = g[:, 0] * 6.28 + 2.6 + 2.0 * k, 0.3 + 1.35 * g[:, 1] + 0.5 * k
            sw.set(np.stack([WS[0] + rr * np.cos(aa), WS[1] + 0.6 + rr * np.sin(aa), np.maximum(0.012, 0.02 + 1.9 * g[:, 2] * (1.05 - 1.1 * k * (0.5 + 0.6 * g[:, 3])))], 1), 0.35 + 0.8 * k)
            q = need("puf")
            for i in range(14):
                aa_ = i * 2.4
                q.set(i, P(WS[0] + 1.0 * C(aa_) + 0.5 * k, WS[1] + 0.6 + 0.85 * S(aa_), 0.45 + 1.5 * ((i * 0.37) % 1.0) + 0.9 * k), cam, 1.4 + 0.8 * k, 0.42 * (1 - k) ** 1.5, (0.62, 0.58, 0.54), 0.0)
            F(0, (-0.6, 15.6, 2.8), (0.3, 12.8, 0.7), 1.2, 95, DAYL)
            hero, wide = P(WS[0], WS[1] + 1.2, 0.5), 12.0

    # ---- at dusk
    else:
        dusk()
        s_ = need("street")
        if w == "carried":
            ym = 4.55 + 0.85 * u
            yl = -6.0 + 4.6 * u                                 # what comes behind me, under the lanterns
            s_.set(True, 1.0, lambda y: 0.42 * ease(yl, y - 0.3, y + 0.9) * math.exp(-0.10 * max(0.0, yl - y)), 0.0, t)
            kd = need("me")
            Mk = tr((0.18, ym, 0)) @ rot(PI, 4, "Z")
            hs = tuple(M.world(Mk, kd.k, (sd * 0.290, -0.330, 0.860), (-sd * 0.30, -0.85, -0.15), (-sd * 0.92, 0.10, -0.25)) for sd in (-1, 1))
            kd.play(0.18, ym, PI, 0.0, sticks=(False, False), hands=hs, step=0.85 * u, face=dict(lids=0.92 - blink(0.4), smile=0.05), nod=0.10, hint=(0.75, 0.35, -0.55))
            F(0, (-0.8, ym + 2.8, 2.2), (0.2, ym, 0.9), 0.8, 26, (1.0, 0.62, 0.36)), F(1, (1.8, ym - 1.6, 3.0), (0.2, ym, 1.0), 0.7, 40, (1.0, 0.36, 0.20))
            hero, wide = P(0.18, ym - 0.1, 1.05), 14.0
        else:
            s_.set(True, 1.0, (lambda y: 0.10), 1.0, t)
            Y = LAST
            kd, q = need("me"), need("unc")
            up = ease(t, T("follows2") - 0.05, T("follows2") + 0.45) if w in ("eyes", "behind") else 0.0
            Mu = AT(3.98, Y + 0.03, -PI / 2, 1.0, 0.30)
            q.pose(Mu, dict(lids=0.88 - blink(1.2) + 0.16 * up, smile=-0.12, jaw=lips("k2") if w == "why" else (lips("k3") if w in ("eyes", "behind") else 0.0), nod=0.30 - 0.52 * up, gaze=(0, 7 * up), yaw=0.0), None, hint=(0.30, 0.80, -0.45),
                   hands=(M.world(Mu, 1.0, (-0.262, -0.03, 0.80), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)), M.world(Mu, 1.0, (0.262, -0.03, 0.80), (-0.05, -0.12, -0.99), (-0.98, 0.05, -0.05))))
            tk = ease(t, T("went") + 0.05, T("went") + 0.50)
            xk = 2.32
            Mk = tr((xk, Y - 0.02, 0)) @ rot(PI / 2, 4, "Z")
            hs = tuple(M.world(Mk, kd.k, (sd * 0.290, -0.330, 0.860), (-sd * 0.30, -0.85, -0.15), (-sd * 0.92, 0.10, -0.25)) for sd in (-1, 1))
            kd.play(xk, Y - 0.02, PI / 2, 0.0, sticks=(False, False), hands=hs, face=dict(lids=1 - blink(0.5), smile=0.15, jaw=0.0), nod=-0.20, head=0.0, hint=(0.75, 0.35, -0.55))
            F(0, (3.55, Y - 0.55, 2.3), (xk, Y, 1.05), 0.3, 13, WARM)
            if w == "why":
                F(1, (2.3, Y - 0.7, 2.0), (3.95, Y, 1.8), 0.35, 12, (1.0, 0.60, 0.36))
                hero, wide = P(3.88, Y, 1.86), 6.0
            elif w == "eyes":
                F(1, (2.4, Y - 0.8, 2.1), (3.95, Y, 1.85), 0.35, 14, (1.0, 0.60, 0.36))
                hero, wide = P(3.86, Y, 1.88), 5.0
            else:
                # it was there all the time
                Lw = need("wild")
                br = 0.25 * S(1.5 * t)
                near = 1.0 if w == "behind" else 0.0
                k = 1.48
                Lw.set(AT(0.42 + 0.12 * near, Y, PI / 2, k), 0.0, 0.0, at=(0.0, -0.36, 1.10 + 0.006 * br), look=(0, 0.20, 0.0), jaw=0.05 + 0.03 * br, lids=(1.0 if w == "behind" else ease(t, T("went") + 0.15, T("went") + 0.75)) * (1 - 0.0), gaze=(0, -4), step=False)
                if w == "told":
                    F(1, (3.0, Y + 0.9, 2.5), (1.1, Y, 1.6), 0.30, 2.5 + 13.0 * tk, WARM)
                    st.area[1].visible_glossy = True
                    hero, wide = P(xk + 0.12, Y, 1.10), 9.0
                else:
                    F(1, (3.2, Y + 0.7, 2.4), (1.0, Y, 1.7), 0.35, 26, WARM)
                    st.area[1].visible_glossy = True
                    q.hide()
                    hero, wide = P(1.6, Y, 1.4), 12.0
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide * 1.5
    d.focus_distance = focus(st, f)


def movers(st):
    import bpy
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    import tangren as M
    g = st.got
    ok = lambda obs: [o for o in obs if o.type in ("MESH", "CURVE")]    # noqa: E731
    fur = lambda L: [o for o in ok(L.obs) if not any(q in o.name for q in ("_f0", "_f1", "_f2", "_f3", "_f4", "_f5", "_f6", "_f7", "_brow", "_chk", "_lip", "_jlip", "_beard", "_mane", "_hornf", "_coat", "_earf", "_lash", "_pomf", "_pelt"))]    # noqa: E731
    return dict(me=ok(g["me"].p.objs()), drum=ok(g["me"].d.obs), stick=ok(g["me"].s[0].obs + g["me"].s[1].obs + g["me"].half.obs + g["me"].top.obs), unc=ok(g["unc"].objs()), cua=ok(g["cua"].objs()), cub=ok(g["cub"].objs()), aunt=ok(g["aunt"].objs()), lady=ok(g["lady"].objs()), mr=ok(g["mr"].objs()), baby=ok(g["baby"].obs),
                tame=fur(g["tame"]), wild=fur(g["wild"]), lunch=ok(g["lunch"].obs)), ("fill", "lamp", "ti_puf", "sw_bits", "lv_", "tg_bits")

CAPS = []
RIDE = [("b1-0.25", "cousins1-0.20", 0.35), ("follows1-0.15", "chews-0.15", 0.35)]
BLACK = []
PAIRS = (("me", "drum"), ("me", "unc"), ("me", "wild"), ("me", "tame"), ("drum", "wild"), ("drum", "tame"), ("drum", "unc"), ("stick", "wild"), ("unc", "tame"), ("unc", "wild"), ("cua", "tame"), ("cub", "tame"), ("cua", "cub"), ("aunt", "baby"), ("aunt", "wild"), ("mr", "wild"), ("lady", "wild"), ("mr", "tame"), ("lady", "mr"), ("me", "aunt"), ("me", "mr"), ("cua", "lunch"))
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
_Q = NB.marks()
_T = lambda s: (lambda m, d: _Q[m] + float(d or 0))(*((s, 0) if not any(c in s for c in "+-") else (s[:max(s.find("+"), s.find("-"))], s[max(s.find("+"), s.find("-")):]))) if not s.replace(".", "").replace("+", "").isdigit() else float(eval(s))    # noqa: E731


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def track(name, at, to, vol, **k):
    """A sound that is as long as the film: it is taken from the place where it belongs."""
    return (name, at, to, vol, dict(dict(loop=False, start=round(max(0.0, _T(at)), 4), fade=0.03, fadein=0.012), **k))


DRUM = lambda a, b, v, **k: track("drum92", a, b, v, **k)    # noqa: E731
PAWS = lambda a, b, v, **k: track("paws92", a, b, v, **k)    # noqa: E731
CLAP = lambda a, b, v, **k: track("clap92", a, b, v, **k)    # noqa: E731


def tune(at, to, vol, bar=0, fade=0.6, fadein=0.01, **k):
    """The strings of the morning; bar: 0..7, 2.0 s each."""
    return ("zith92", at, to, vol, dict(loop=False, start=0.02 + 2.0 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.9, fadein=0.05, **k):
    """The same at night; bar: 0..3, 4.48 s each."""
    return ("low92", at, to, vol, dict(loop=False, start=0.02 + 4.48 * bar, fade=fade, fadein=fadein, **k))


DAY = lambda a, b, v=0.22, start=0.0, **k: ("street92", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
DUSK = lambda a, b, v=0.22, start=0.0, **k: ("dusk92", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
HOME = lambda a, b, v=0.13, start=0.0, **k: ("home92", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
BELLS = lambda a, b, v=0.16, start=0.0, **k: ("bells92", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731

MIX = [
    # it isn't wearing shoes
    HOME("0", "a2-0.20", 0.12, 1.0), DRUM("0", "a2-0.20", 0.46), PAWS("0", "a2-0.20", 0.42), one("huff92", "shoes1+0.55", 2.0, 0.24, 1.10, start=1.0), one("wet92", "keep1+0.62", 0.7, 0.30, 0.05),
    # my uncle's drum
    tune("a2-0.20", "k1_e+0.20", 0.24, 0, 0.8), one("give92", "gave-0.05", 1.7, 0.42, 0.10),
    one("ribbon92", "red1+0.05", 1.0, 0.40, 0.10), DRUM("noise-0.10", "noise+1.30", 0.92, fade=0.25), one("lid92", "it1+0.50", 0.65, 0.60, 0.03), tune("a3-0.10", "b1-0.35", 0.18, 6, 0.4),
    # New Year's Day
    one("crack92", "b1-0.25", 2.6, 0.50, 0.05, fade=0.5), DAY("b1-0.25", "didnt-0.15", 0.17, 0.5), DRUM("b1-0.25", "b2-0.20", 0.40), CLAP("b1-0.25", "b2-0.20", 0.16), tune("b1-0.29", "cousins1-0.30", 0.18, 0, 0.5),
    BELLS("cousins1-0.20", "one1-0.10", 0.10, 0.5), one("girl_giggle", "cousins1+0.35", 1.6, 0.13, fade=0.4), one("lid92", "one1+0.42", 0.6, 0.46, 0.03), BELLS("one1-0.10", "b2-0.20", 0.18, 1.5), tune("follows1-0.10", "b2-0.10", 0.15, 4, 0.5),
    # a lettuce for luck
    DRUM("b2-0.20", "luck-0.20", 0.28), CLAP("b2-0.20", "luck-0.20", 0.10), BELLS("b2-0.20", "chews-0.15", 0.14, 0.0), one("chew92", "chews-0.02", 1.8, 0.60, 0.05), one("spit92", "spits+0.02", 1.65, 0.66, 0.05), one("all_laugh", "luck-0.30", 2.0, 0.24, fade=0.6),
    DRUM("luck-0.20", "b3-0.30", 0.30), tune("luck-0.10", "b3-0.35", 0.16, 7, 0.4),
    # the last door
    DRUM("b3-0.30", "didnt-0.15", 0.32), CLAP("b3-0.30", "didnt-0.30", 0.12), PAWS("b3-0.30", "didnt-0.15", 0.20), one("chew92", "last1+0.62", 0.75, 0.40, 0.05, fade=0.12),
    DRUM("didnt-0.15", "looked-0.06", 0.20, lp=700), DAY("didnt-0.15", "c1-0.20", 0.07, 5.0, lp=500), one("hush92", "didnt+0.25", 2.0, 0.34, 0.86), one("wet92", "didnt+0.72", 0.7, 0.36, 0.05), one("gulp92", "swallow-0.02", 1.6, 0.78, 0.10),
    # no shoes
    one("huff92", "looked+0.10", 1.8, 0.28, 0.05, fade=0.4), PAWS("looked", "cousins2-0.10", 0.40), one("rise92", "noshoes-0.10", 2.0, 0.20, 0.0, fade=0.5), DAY("c1-0.20", "c2-0.20", 0.05, 8.0, lp=400),
    # eating dumplings
    DAY("c2-0.20", "d1-0.20", 0.17, 2.0), one("eat92", "eating-0.25", 2.2, 0.46, 0.05),
    # so I kept drumming
    DAY("d1-0.20", "looked2-0.30", 0.13, 6.0), DRUM("kept1-0.63", "dancing-0.18", 0.46), CLAP("d1-0.20", "looked2-0.20", 0.14), DRUM("dancing-0.18", "d2-0.20", 0.42), PAWS("d1-0.20", "d2-0.20", 0.48),
    DRUM("d2-0.20", "sped-0.15", 0.52), PAWS("d2-0.20", "looked2+0.05", 0.36), DAY("looked2-0.30", "sped-0.15", 0.05, 9.0, lp=600), one("huff92", "baby-0.05", 1.9, 0.34, 0.10, fade=0.4),
    DAY("sped-0.15", "broke", 0.14, 1.0), DRUM("sped-0.15", "broke-0.02", 0.46), CLAP("sped-0.15", "broke-0.10", 0.16), PAWS("sped-0.15", "broke", 0.44),
    # one of my sticks broke
    one("snap92", "broke", 1.8, 0.90, 0.03), DAY("broke+0.02", "three1-0.20", 0.05, 4.0, lp=450), one("hush92", "broke+1.05", 1.9, 0.26, 0.86), one("huff92", "e1+0.05", 2.2, 0.36, 1.10, start=1.0),
    # every lion dance has an ending
    tune("three1-0.20", "played1-0.30", 0.26, 3, 0.5), BELLS("three1-0.20", "home1+0.30", 0.14, 2.0), one("bow92", "three1+0.13", 0.55, 0.20, 0.20), one("bow92", "three1+0.60", 0.55, 0.20, 0.20), one("bow92", "three1+1.07", 1.0, 0.20, 0.20),
    DAY("played1-0.25", "bows-0.05", 0.05, 7.0, lp=450), DRUM("played1+0.05", "gone-0.40", 0.72, fade=0.2),
    one("bow92", "bows+0.12", 0.80, 0.52, 0.10), one("bow92", "bows+1.03", 0.80, 0.56, 0.10), one("bow92", "bows+1.94", 1.4, 0.60, 0.10), one("gone92", "bows+2.10", 3.1, 0.50, 0.10, fade=0.6),
    # gone
    DAY("gone-0.20", "f1-0.35", 0.12, 3.0), one("huff92", "gone+0.35", 1.0, 0.05, 0.0),
    # I carried my drum home
    DUSK("f1-0.35", "k2-0.20", 0.24, 1.0), one("stone92", "f1-0.25", 1.95, 0.24, 0.06, fade=0.15), one("lant92", "f1-0.20", 2.05, 0.46, 0.0, start=1.80, fade=0.1), low("f1-0.20", "k2+0.10", 0.20, 0, 0.5),
    # why did you stop?
    DUSK("k2-0.20", "g1-0.15", 0.17, 6.0), one("lamp_on", "k2-0.18", 0.6, 0.10), low("f2-0.10", "went-0.20", 0.18, 2, 0.4), one("wet92", "went+0.36", 0.7, 0.52, 0.05), one("rise92", "went+0.20", 3.2, 0.46, 1.60, start=0.9, fade=0.3),
    one("huff92", "k3_e+0.15", 1.75, 0.50, 1.10, start=1.0, fade=0.3), one("rise92", "k3_e-0.10", 1.5, 0.30, 0.0, start=2.2, fade=0.3),
    # my door
    HOME("g1-0.15", "end", 0.12, 4.0), DRUM("g1-0.15", "g2-0.20", 0.36), PAWS("g1-0.15", "leave-0.30", 0.40), one("board92", "cant+0.10", 2.1, 0.44, 0.42), one("snort92", "paper+1.95", 1.7, 0.52, 0.05), one("wet92", "leave+0.72", 0.7, 0.36, 0.05),
    PAWS("leave-0.30", "g2-0.20", 0.26), DRUM("g2-0.20", "end", 0.32), PAWS("g2-0.20", "end", 0.26), low("g1-0.15", "end", 0.24, 0, 0.6), one("year92", "means+0.30", 2.4, 0.30, 0.01, fade=0.5),
]
SOUND = dict(drone=[("0", 0.05), ("a2-0.20", 0.0), ("didnt-0.10", 0.10), ("c2-0.20", 0.0), ("looked2-0.10", 0.08), ("sped-0.10", 0.0), ("broke", 0.09), ("three1-0.20", 0.0), ("played1", 0.08), ("gone-0.30", 0.0), ("went-0.10", 0.10), ("g1", 0.04), ("end", 0.05)],
             booms=[("swallow+0.90", 0.30), ("noshoes", 0.26), ("went+0.36", 0.36), ("k3_e-0.10", 0.30)], heart=[("broke+0.90", "three1-0.30")], sting=[])
EP = dict(
    slug="noshoes", look="wushi", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[],
    spoken={"Nian": "Nyen"}, gap=0.66,
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="If the lion isn't wearing shoes, ... keep drumming.", pre=0.45, post=0.60, marks={"lion1": "lion", "shoes1": "shoes", "keep1": "keep"}),
        dict(id="a2", text="My uncle told me that, the day he gave me his drum.", post=0.35, marks={"uncle1": "uncle", "gave": "gave", "drum1": "drum"}),
        dict(id="k1", voice="unc92", gain=1.72, text="Red keeps it out. ... Noise keeps it busy.", post=0.50, marks={"red1": "Red", "noise": "Noise"}),
        dict(id="a3", text="He never said what, it, was.", post=0.65, marks={"never1": "never", "it1": "it"}),
        dict(id="b1", text="On New Year's Day, our lion visits every door on the street. ... Two cousins. ... One lion. ... It follows the drum. ... Always.", post=0.45, marks={"every1": "every", "cousins1": "cousins", "one1": "One", "follows1": "follows", "always": "Always"}),
        dict(id="b2", text="You hang up a lettuce. ... The lion chews it up, ... and spits it back at you. ... That's good luck.", post=0.60, marks={"lettuce": "lettuce", "chews": "chews", "spits": "spits", "luck": "luck"}),
        dict(id="b3", text="At the last door, ... it didn't spit. ... It swallowed.", post=0.80, marks={"last1": "last", "didnt": "didn't", "swallow": "swallowed"}),
        dict(id="c1", text="I looked down. ... No shoes.", post=0.75, marks={"looked": "looked", "noshoes": "No"}),
        dict(id="c2", text="My cousins were across the street. ... Eating dumplings.", post=0.75, marks={"cousins2": "cousins", "eating": "Eating"}),
        dict(id="d1", text="So I kept drumming. ... And it kept dancing.", post=0.45, marks={"kept1": "kept", "dancing": "dancing"}),
        dict(id="d2", text="When I slowed down, ... it looked at the baby. ... I sped up.", post=0.55, marks={"slowed": "slowed", "looked2": "looked", "baby": "baby", "sped": "sped"}),
        dict(id="d3", text="Then one of my sticks broke.", post=0.75, marks={"sticks": "sticks", "broke": "broke"}),
        dict(id="e1", text="But every lion dance has an ending. ... Three bows, and the lion goes home. ... So I played the ending.", post=0.30, marks={"ending1": "ending", "three1": "Three", "home1": "home", "played1": "played"}),
        dict(id="bows", hold=2.70),
        dict(id="e2", text="And it was gone.", post=0.85, gain=0.75, marks={"gone": "gone"}),
        dict(id="f1", text="I carried my drum home.", post=0.35, gain=1.2, marks={"carried": "carried", "home2": "home"}),
        dict(id="k2", voice="unc92", gain=1.72, text="Why did you stop?", post=0.45, marks={"stop": "stop"}),
        dict(id="f2", text="I played the ending, I said. ... It went home.", post=0.50, marks={"played2": "played", "went": "went"}),
        dict(id="k3", voice="unc92", gain=1.72, text="It follows the drum.", post=1.15, marks={"follows2": "follows"}),
        dict(id="g1", text="It can't come into my room. ... There's red paper on my door. ... But it won't leave, either. ... I've got the drum.", post=0.65, gain=1.3, marks={"cant": "can't", "paper": "paper", "leave": "leave", "got": "got"}),
        dict(id="g2", text="How long do I have to keep drumming, I asked.", post=0.45, marks={"long1": "long", "asked": "asked"}),
        dict(id="k4", voice="unc92", gain=1.72, text="It's called Nian. ... It means, year.", post=1.05, marks={"called": "called", "means": "means"}),
        dict(id="tip", hold=0.15),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

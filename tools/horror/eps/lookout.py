"""Nightmare Minutes EP76, told: Eleven on the Ridge (after the Dark Watchers of the Santa Lucia mountains, California). No gore.
Clue for the eyes: every lookout's logbook opens with the same line and one more person. There are two hats on the pegs and one empty peg.
In the first picture there is a gap at the end of the row, just wide enough."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

EYE = (0.55, 1.35, 6.32)                                        # my place at the window
RY, RZ = 150.0, 6.30                                            # the ridge
MID, MX = 0.05, 6.20                                            # the middle of the row; the place at its end
DESK = 4.55 + 0.86                                              # the top of the desk
B10, B11, B9 = (0.16, 1.81), (-0.47, 1.79), (0.20, 1.80)        # where the logbooks lie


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


def way(u):
    """The path from my tower up to the ridge, 0..1."""
    import mirador as M
    x, y = M.trail(u)
    return float(x), float(y)


SHOTS = (("0", "a2-0.25", "hook"), ("a2-0.25", "dark-0.30", "stay"), ("dark-0.30", "b1-0.30", "gone"), ("b1-0.30", "b2-0.30", "tower"), ("b2-0.30", "day10-0.15", "desk"), ("day10-0.15", "lastp-0.35", "page"),
         ("lastp-0.35", "going-0.10", "flip"), ("going-0.10", "c1-0.30", "hello"), ("c1-0.30", "know1-0.20", "nine"), ("know1-0.20", "looking-0.30", "know"), ("looking-0.30", "had-0.10", "looking"), ("had-0.10", "e1-0.30", "leave"),
         ("e1-0.30", "there-0.30", "walk"), ("there-0.30", "boot-0.30", "empty"), ("boot-0.30", "more-0.25", "prints"), ("more-0.25", "size-0.45", "twelfth"), ("size-0.45", "everything-0.30", "stood"),
         ("everything-0.30", "day12-0.30", "round"), ("day12-0.30", "day12+1.60", "write"), ("day12+1.60", "end", "twelve"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b) or w == "twelve":
            return w, T(a), T(b)


HOOK = (EYE, (MID, RY, 9.35), 206)


def _camera():
    import dstage
    import numpy as np
    T = dstage.Clock(dict(slug="lookout"))
    g = lambda x, y: 6.30 - 0.020 * max(0.0, RY - y)    # noqa: E731  the shelf in front of the row
    b10, b9 = (B10[0] + 0.10, B10[1]), (B9[0] + 0.10, B9[1])
    A = dict(
        hook=[("0", *HOOK), ("1", EYE, (MID, RY, 8.90), 222)],
        stay=[("0", EYE, (-2.4, RY, 8.10), 470), ("never-0.55", EYE, (-0.70, RY, 8.35), 640), ("1", EYE, (-0.52, RY, 8.42), 700)],
        gone=[("0", EYE, (MID, RY, 9.20), 206), ("1", EYE, (MID, RY, 9.60), 196)],
        tower=[("0", (9.0, -13.5, 2.6), (0.0, 0.0, 5.5), 27), ("0+0.7", (9.6, -15.0, 2.7), (0.1, 0.0, 5.4), 27), ("1", (54.0, -116.0, 13.0), (7.0, 12.0, 2.0), 25)],
        desk=[("0", (0.20, 1.30, 6.12), (B10[0] + 0.02, 1.80, DESK), 27), ("1", (0.21, 1.40, 6.04), (B10[0] + 0.05, 1.80, DESK), 30)],
        page=[("0", (0.262, 1.56, 5.93), (b10[0] - 0.008, b10[1] + 0.045, DESK), 38), ("1", (0.262, 1.62, 5.845), (b10[0] - 0.008, b10[1] + 0.055, DESK), 41)],
        flip=[("0", (0.24, 1.36, 5.98), (b10[0] - 0.03, b10[1], DESK), 31), ("1", (0.25, 1.42, 5.94), (b10[0] - 0.02, b10[1] + 0.01, DESK), 33)],
        hello=[("0", (0.262, 1.60, 5.86), (b10[0] - 0.008, b10[1] + 0.055, DESK), 40), ("hello+0.10", (0.262, 1.59, 5.84), (b10[0] - 0.008, b10[1] + 0.045, DESK), 41), ("1", (0.262, 1.49, 5.86), (b10[0] - 0.008, b10[1] - 0.045, DESK), 41)],
        nine=[("0", (0.25, 1.28, 6.10), (B9[0] + 0.03, 1.78, DESK), 27), ("nine-0.35", (0.30, 1.42, 5.98), (b9[0] - 0.01, b9[1] + 0.02, DESK), 32), ("nine+0.15", (0.302, 1.61, 5.83), (b9[0] - 0.008, b9[1] + 0.058, DESK), 42),
              ("1", (0.302, 1.63, 5.815), (b9[0] - 0.008, b9[1] + 0.060, DESK), 43)],
        know=[("0", (0.42, 0.55, 6.30), (0.22, 12.0, 6.55), 25), ("know2-0.2", (0.44, 0.72, 6.31), (0.24, 12.0, 6.62), 27), ("1", (0.45, 0.80, 6.32), (0.25, 12.0, 6.62), 28)],
        looking=[("0", EYE, (-3.2, RY, 7.95), 430), ("0+0.5", EYE, (-2.7, RY, 7.95), 440), ("1-0.35", EYE, (4.35, RY, 7.55), 560), ("1", EYE, (4.45, RY, 7.50), 590)],
        leave=[("0", (0.50, -0.78, 6.02), (0.74, -1.86, 5.20), 22), ("1", (0.52, -0.92, 5.98), (0.76, -1.86, 5.20), 23)],
        empty=[("0", (2.6, 136.6, 6.60), (0.6, 150.0, 7.20), 25), ("1", (2.2, 141.2, 7.95), (0.0, 152.0, 7.45), 24)],
        prints=[("0", (-6.42, 148.95, 7.12), (-6.08, 149.98, 6.32), 26), ("pairs-0.30", (-6.48, 148.92, 7.16), (-6.00, 149.98, 6.32), 26), ("pairs+0.75", (-6.60, 148.62, 7.34), (-4.55, 150.02, 6.30), 24), ("1", (2.30, 148.60, 7.36), (4.40, 150.02, 6.30), 24)],
        twelfth=[("0", (4.70, 148.60, 7.34), (5.60, 150.0, 6.32), 25), ("newone-0.10", (5.86, 148.72, 7.16), (MX, 150.0, 6.32), 27), ("1", (6.04, 148.98, 6.98), (MX, 149.99, 6.32), 30)],
        stood=[("0", (MX + 0.24, RY - 0.12, 7.98), (MX + 0.22, RY - 0.40, 6.30), 23), ("stood-0.45", (MX + 0.22, RY - 0.12, 7.95), (MX + 0.20, RY - 0.40, 6.30), 24), ("second", (MX, RY - 0.12, 7.97), (MX, RY - 0.40, 6.30), 24), ("1", (MX, RY - 0.12, 7.95), (MX, RY - 0.41, 6.30), 25)],
        write=[("0", (0.31, 1.52, 5.93), (0.262, 1.835, DESK), 34), ("1", (0.30, 1.56, 5.89), (0.262, 1.840, DESK), 36)],
        twelve=[("0", EYE, (4.75, RY, 7.90), 560), ("twelve", EYE, (4.55, RY, 7.95), 520), ("1", *HOOK)],
    )
    # the way up: at eye height over the path, looking down at the ground ahead of me, where my shadow is
    ks, t0, t1 = [], T("e1-0.30"), T("there-0.30")
    import mirador as M
    for k in range(13):
        u = k / 12
        a = 0.60 + 0.115 * u
        x, y = way(a)
        x2, y2 = way(a + 0.036)
        ks.append((str(t0 + (t1 - t0) * u), (x, y, M.gz1(x, y) + 1.64 + 0.022 * abs(math.sin(math.pi * 1.9 * u * 2.47))), (x2, y2, M.gz1(x2, y2) + 0.25), 23))
    A["walk"] = ks
    # round: one slow turn to the right, from the ocean over the fog to my tower, and on to whoever stands beside me
    P, rs = (MX, RY - 0.03, RZ + 1.66), []
    turn = [("0", 23, -1.0, 27), ("ocean+0.75", 32, -1.5, 27), ("fog+0.20", 104, -8.0, 27), ("mytower-0.35", 112, -8.0, 27), ("mytower+0.75", 183.2, -0.4, 40), ("light-0.10", 182.45, -0.1, 104), ("light+0.90", 182.45, -0.1, 112), ("light+1.70", 281.0, -1.0, 24), ("1", 283.0, -0.8, 24)]
    for u, yaw, pit, ln in turn:
        P = (MX, RY - 0.03 - (0.42 if yaw > 270 else 0.0), RZ + 1.66)
        a, b = math.radians(yaw), math.radians(pit)
        rs.append((u, P, (P[0] + 10 * math.sin(a) * math.cos(b), P[1] + 10 * math.cos(a) * math.cos(b), P[2] + 10 * math.sin(b)), ln))
    A["round"] = rs
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        for i, (u, p, q, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(u) if u in ("0", "1") else t1 - float(u[2:]) if u.startswith("1-") else t0 + float(u[2:]) if u.startswith("0+") else T(u)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
    return out


def build(st):
    import bpy
    import birch as BI
    import mirador as M
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 2600
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}
    st.make = dict(
        hills=lambda: M.Hills(m, random.Random(4)), ranges=lambda: M.Ranges(m, random.Random(6)), fog=lambda: M.Fog(m), ocean=lambda: M.Ocean(m), dusk=lambda: M.Evening(m), they=lambda: M.Watchers(m), prints=lambda: M.Prints(m), tower=lambda: M.Tower(m),
        b9=lambda: M.Book(m, "bk9", "cloth9"), b10=lambda: M.Book(m, "bk10", "cloth10"), b11=lambda: M.Book(m, "bk11", "cloth11"), b12=lambda: M.Book(m, "bk12", "roof6"), mask=lambda: M.Glasses(m), binocs=lambda: M.Binocs(m), raven=lambda: M.Raven(m),
        right=lambda: M.MySleeve("rt", m, 1), left=lambda: M.MySleeve("lf", m, -1), hers=lambda: M.herarm(m), pen=lambda: M.pencil(m), boots=lambda: M.Boots(m), me=lambda: M.Walker(m), motes=lambda: M.E.Specks("mi_motes", 70, m["leaf6"], 0.0011, 3, 0.8))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.lamp = M.BZ.lamp("room", "POINT", (1.0, 0.76, 0.46), 0.0, 0.06)
    for q in st.area + [st.lamp]:
        q.visible_glossy = False
    st.hero = V3((0, 0, 1.0))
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


WARM, PALE, BLUE, GOLD, ROSE = (1.0, 0.78, 0.50), (0.88, 0.94, 1.0), (0.55, 0.70, 1.0), (1.0, 0.66, 0.34), (1.0, 0.60, 0.48)


def animate(st, f):
    import bpy
    import birch as BI
    import mirador as M
    import numpy as np
    from mathutils import Matrix, Vector as V3
    T, t, m = st.T, f["t"], st.m
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.GT.B.grip if hasattr(M.GT, "B") else None
    import bengal
    G = bengal.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = f["cam"].translation.copy()
    c3 = f["cam"].to_3x3()
    L = lambda x, y, z: f["cam"] @ V3((x, y, z))    # noqa: E731
    Dv = lambda x, y, z: c3 @ V3((x, y, z))    # noqa: E731
    nil, off_ = (lambda q: q.set()), (lambda q: q.set(False))    # noqa: E731
    away = dict(hills=off_, ranges=off_, fog=nil, ocean=off_, dusk=nil, they=lambda q: q.set(0, 0.0), prints=nil, tower=off_, b9=nil, b10=nil, b11=nil, b12=nil, mask=nil, binocs=nil, raven=nil, right=lambda q: q.place(), left=lambda q: q.place(),
                hers=lambda q: q.place(), pen=lambda q: setattr(q, "matrix_world", M.FAR), boots=nil, me=nil, motes=nil)
    for k, q in st.got.items():
        away[k](q)

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            away[k](st.got[k])
            calm()
        return st.got[k]
    for a in st.area:
        a.data.energy = 0
    st.lamp.data.energy = 0
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731
    mix = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b))    # noqa: E731

    def light(sun, d, col, amb, exp, lo, hi, mist, soft=0.03):
        st.sky(lo, hi, 1.0), BI.mist(mist)
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = sun, col, soft
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.amb.default_value, st.sc.view_settings.exposure = amb, exp

    def evening(k=0.0, e=3.2, d=(0.10, -0.985, -0.09), amb=0.55, exp=0.0, sun=1.15, at=(-2.4, 900.0), r=24.0, eye=None, near=True, wind=1.0, ocean=True, clouds=0.62, back=True, long=False, lift=0.0):
        """The land and the sky at sunset; k: how far into the night."""
        light(e * (1 - k) ** 2 + 0.35 * k, d if k < 0.55 else (0.35, 0.42, -0.82), mix((1.0, 0.55, 0.26), (0.55, 0.70, 1.0), k), amb + (1.5 - amb) * k, exp + 0.25 * k, mix((0.95, 0.50, 0.30), (0.055, 0.075, 0.130), k), mix((0.24, 0.22, 0.42), (0.012, 0.020, 0.046), k),
              mix((0.80, 0.42, 0.30), (0.040, 0.058, 0.100), k))
        need("hills").set(True, near, wind, t), need("dusk").set(1.0, k, sun if k < 0.9 else None, cam if eye is None else eye, at, r, clouds * (1 - k), 0.30 * (1 - k))
        need("fog").set(t, mix((0.30, 0.20, 0.30), (0.055, 0.070, 0.120), k), mix((0.95, 0.62, 0.42), (0.170, 0.205, 0.300), k), 0.35 - 0.20 * k, lift)
        need("ranges").set(back, mix((0.130, 0.090, 0.135), (0.020, 0.026, 0.044), k), mix((0.420, 0.240, 0.270), (0.050, 0.066, 0.105), k))
        need("ocean").set(ocean, at, cam if eye is None else eye, 1.0, k)
        if long:                                                # through a long lens: a deeper sky, a burning sun
            m["duskk"].default_value, m["sunk"].default_value = 0.78 + 0.22 * k, 1.42 * (1 - k)
    m["theyr"].default_value = 0.0
    hero, wide = V3((0, RY, 8.0)), 1.0
    long_ = lambda: 6.0 * (f["lens"] / 230.0) ** 2    # noqa: E731  a long lens: the whole row sharp
    Z_ = DESK

    def desk(k=0.0, lamp=1.0):
        """My room above the fog in the evening, the lamp lit."""
        evening(k, amb=0.75, exp=0.15, near=False, eye=EYE, lift=2.6)
        need("tower").set(True, 0.40 * lamp, True)
        st.lamp.data.energy, st.lamp.location = 46 * lamp, (0.0, 0.35, 6.42)

    def turn(book, xy, a, k, right, left="leaf6"):
        """A logbook at xy turned by a, opened k by my right hand, which pushes the cover over from inside."""
        B = tr((*xy, Z_)) @ rot(a, 4, "Z")
        book.set(B, k, right, left)
        return B

    def opener(B, k, gone):
        """My right hand behind the cover of a book lying at B."""
        b = PI * (1 - k)
        e = V3((-C(b), 0, S(b)))                                # from the spine to the edge of the cover
        n = V3((-S(b), 0, -C(b)))                               # from its inner face through it
        c = e * 0.150 + V3((0, -0.050, 0.010)) - n * 0.022
        F_ = (V3((-0.38, 0.88, 0.10)) + e * 0.25)
        F_ = (F_ - n * F_.dot(n)).normalized()
        R3 = B.to_3x3()
        h = need("right")
        h.set((0.10, 0.06, 0.08, 0.14), 0.18)
        P = B @ (c - F_ * 0.105)
        P = P.lerp(L(0.22, -0.30, -0.46), gone)
        h.place(G(P + V3((0, 0, 0.05 * S(PI * gone))), R3 @ F_, (R3 @ n).lerp(V3((0, 0, -1)), gone).normalized()), L(0.36, -0.52, -0.02), Dv(0.8, -0.6, 0.1), 0.33)
        return h
    if w in ("hook", "twelve"):
        tt = t if w == "hook" else t - T("end")
        evening(0.0, eye=EYE, long=True)
        need("they").set(12 if w == "twelve" else 11, 1.0)
        need("fog").set(tt, (0.30, 0.20, 0.30), (0.95, 0.62, 0.42), 0.35)
        need("hills").set(True, True, 1.0, tt)
        hero, wide = V3((MID, RY, 8.0)), long_()
    if w == "stay":
        evening(0.0, eye=EYE, long=True)
        q = need("they")
        q.set(11, 1.0)
        need("mask").set(f["cam"], f["lens"], 0.93)
        # a raven comes and sits down on a hat; he does not move
        x, h, _ = M.ROW[5]
        top = V3((x, RY - 0.02, M.gz1(x, RY) + 0.01 + 2.735 * h / 3.0 + 0.27))
        k = ease(t, T("never") - 0.95, T("never") + 0.10)
        fly = 1 - ease(t, T("never") - 0.10, T("never") + 0.30)
        p = top + V3((3.6 * (1 - k), -0.6 * (1 - k), 2.3 * (1 - k) ** 1.6 + 0.20 + 0.05 * S(15 * t) * fly * (1 - k)))
        need("raven").set(tr(p) @ rot(-0.5 - 0.5 * (1 - k), 4, "Z") @ rot(0.35 + 0.65 * fly * (k < 0.98), 4, "Y") @ Matrix.Scale(1.10, 4), fly, t)
        hero, wide = V3((x, RY, 8.0)), 260 * (f["lens"] / 700.0) ** 2
    if w == "gone":
        k = ease(t, t0 + 0.05, T("gone") - 0.05)
        evening(k, eye=EYE, long=True, sun=1.15 - 3.2 * ease(t, t0 - 0.2, T("gone") - 0.15), wind=1.0 + 1.6 * S(PI * k))
        need("they").set(11, 1 - ease(t, T("gone") - 0.12, T("gone") + 0.42))
        hero, wide = V3((MID, RY, 8.0)), long_()
    if w == "tower":
        evening(0.10, e=2.6, amb=0.85, exp=0.05, sun=2.0, at=(-150.0, 900.0), r=20.0)
        need("tower").set(True, 1.0, False, cam)
        hero, wide = V3((0, 0, 5.0)), 3.0
    if w == "desk":
        desk(0.12)
        need("b11").set(tr((*B11, Z_)) @ rot(-0.13, 4, "Z"), 1.0, "pg_mine")
        k = 0.20 + 0.80 * ease(t, t0 + 0.10, T("log") + 0.10)
        B = turn(need("b10"), B10, 0.05, k, "pg_ten")
        opener(B, k, ease(t, T("log") + 0.12, T("log") + 0.75))
        F(0, (0.35, 0.95, 6.45), (0.15, 1.8, Z_), 0.5, 9, WARM)
        hero, wide = V3((0.20, 1.80, Z_)), 1.6
    if w in ("page", "flip", "hello"):
        desk(0.14)
        B, bk = tr((*B10, Z_)) @ rot(0.05, 4, "Z"), need("b10")
        F(0, (0.05, 1.15, 6.40), (0.25, 1.8, Z_), 0.4, 7, WARM)
        if w == "page":
            bk.set(B, 1.0, "pg_ten")
            k = path(t, (T("day10") - 0.1, 0.10), (T("day10") + 0.55, 0.42), (T("ten") - 0.25, 0.10), (T("ten") + 0.9, 0.66))
            v = path(t, (T("day10") + 0.60, 0.845), (T("ten") - 0.25, 0.772), (T("ten") + 0.5, 0.772), (T("ten") + 0.9, 0.765))
            tip = bk.at(k, v) + V3((0, -0.004, 0.0075 + 0.012 * S(PI * ease(t, T("day10") + 0.60, T("ten") - 0.25))))
            F_, n_ = Dv(-0.38, 0.60, -0.70).normalized(), Dv(-0.30, -0.76, -0.55)
            n_ = (n_ - F_ * n_.dot(F_)).normalized()
            h = need("right")
            h.set((0.10, 0.92, 1.02, 1.06), 0.70)
            h.place(G(tip - F_ * 0.176, F_, n_), L(0.34, -0.46, -0.04), Dv(0.8, -0.6, 0.1), 0.33)
            hero = bk.at(0.4, 0.8)
        if w == "flip":
            v_ = 5.6 * (u + 0.05)
            i, k = int(v_), v_ % 1.0
            end = v_ >= 8.0
            bk.set(B, 1.0, "pg_hello" if v_ >= 7.0 else "pg_mid", "leaf6", None if end else k ** 0.85, "pg_ten" if i == 0 else "pg_mid")
            h = need("right")                                   # my thumb lets the pages go one by one
            j = 0.0 if end else 0.006 * S(2 * PI * k)
            h.set((0.42, 0.40, 0.44, 0.50), 0.42)
            c = B @ V3((0.222 + j + 0.06 * ease(t, t1 - 0.30, t1), -0.070, 0.020 + j))
            F_, n_ = V3((-0.30, 0.93, -0.12)).normalized(), V3((-0.93, -0.30, 0.10))
            n_ = (n_ - F_ * n_.dot(F_)).normalized()
            h.place(G(c - F_ * 0.085 - n_ * 0.030, F_, n_), L(0.36, -0.50, -0.05), Dv(0.8, -0.6, 0.1), 0.33)
            hero = bk.at(0.5, 0.6)
        if w == "hello":
            bk.set(B, 1.0, "pg_hello")
            hero = bk.at(0.4, 0.7)
        wide = 2.6
    if w == "nine":
        desk(0.16)
        s = ease(t, t0 + 0.02, T("him") - 0.05)
        k = 0.02 + 0.98 * ease(t, T("him") - 0.02, T("nine") - 0.12)
        xy = (B9[0] + 0.34 * (1 - s), B9[1] - 0.26 * (1 - s))
        B = turn(need("b9"), xy, 0.08 + 0.30 * (1 - s), k, "pg_nine")
        need("b10").set(tr((-0.36, 1.83, Z_)) @ rot(-0.10, 4, "Z"), 1.0, "pg_hello")
        g = ease(t, T("nine") - 0.10, T("nine") + 0.45)
        if k < 0.16:                                            # I push it into the light, my hand on the shut cover
            c = B @ V3((0.120, -0.060, 0.052))
            F_, n_ = (B.to_3x3() @ V3((-0.36, 0.93, -0.04))).normalized(), V3((0.0, 0.0, -1.0))
            n_ = (n_ - F_ * n_.dot(F_)).normalized()
            h = need("right")
            h.set((0.10, 0.08, 0.10, 0.16), 0.20)
            h.place(G(c - F_ * 0.105, F_, n_), L(0.36, -0.52, -0.02), Dv(0.8, -0.6, 0.1), 0.33)
        else:
            opener(B, k, g)
        F(0, (0.05, 1.10, 6.42), (0.25, 1.8, Z_), 0.4, 8, WARM)
        hero, wide = need("b9").at(0.4, 0.8), 1.8
    if w == "know":
        desk(0.05, 0.6)
        need("hills").set(True, True, 1.0, t)
        need("they").set(11, 1.0)
        need("tower").set(True, 0.22, True)
        F(0, (0.9, -0.5, 6.5), (0.1, 2.0, 5.8), 0.8, 12, WARM)
        k = ease(t, T("know2") - 0.35, t1 - 0.02)
        c = L(0.0, -0.30 + 0.278 * k, -0.46 + 0.33 * k)          # up come the binoculars
        Mb = tr(c) @ (f["cam"].to_quaternion().to_matrix().to_4x4() @ rot(-PI / 2 - 0.25 * (1 - k), 4, "X"))
        need("binocs").set(Mb)
        R3 = Mb.to_3x3()
        for s, nm in ((1, "right"), (-1, "left")):
            F_, n_ = (R3 @ V3((-s * 0.42, 0.62, 0.66))).normalized(), R3 @ V3((-s * 0.90, 0.0, -0.42))
            n_ = (n_ - F_ * n_.dot(F_)).normalized()
            g = Mb @ V3((s * 0.064, 0.085, 0.004))
            h = need(nm)
            h.set((0.62, 0.66, 0.70, 0.76), 0.35)
            h.place(G(g - F_ * 0.075 - n_ * 0.030, F_, n_), L(s * 0.30, -0.62, -0.02), Dv(s * 0.8, -0.7, 0.1), 0.33)
        hero, wide = V3((0.0, 2.3, 6.3)).lerp(V3((0, RY, 8)), 0.6), 5.0
    if w == "looking":
        evening(0.12, eye=EYE, sun=0.55, long=True)
        need("they").set(11, 1.0)
        need("mask").set(f["cam"], f["lens"], 0.93 + 0.5 * (1 - ease(u, 0, 0.25)))
        hero, wide = V3((2, RY, 8.0)), 260 * (f["lens"] / 700.0) ** 2
    if w == "leave":
        light(3.6, (0.30, 0.93, -0.22), (1.0, 0.86, 0.66), 1.0, 0.05, (0.92, 0.74, 0.56), (0.26, 0.42, 0.62), (0.74, 0.66, 0.60))
        need("hills").set(True, False, 1.0, t), need("fog").set(t, (0.42, 0.46, 0.60), (1.0, 0.86, 0.70), 0.30), need("ranges").set(True, (0.20, 0.24, 0.34), (0.58, 0.56, 0.60))
        tw = need("tower")
        tw.set(True, 0.0, True)
        P0 = V3((0.86, -M.HALF + 0.34, M.FL + 0.02))
        a, b = T("had") + 0.62, T("had") + 1.08                 # packed and tied: two pats on the bedroll
        pat = lambda p: math.exp(-max(0.0, t - p) * 14) * S(PI * min(1.0, max(0.0, (t - p + 0.02) / 0.10))) if t > p - 0.02 else 0.0    # noqa: E731
        dip = 0.004 * (pat(a) + pat(b))
        tw.pack.matrix_world = tr(P0 + V3((0, 0, -dip)))
        up = 0.055 * (1 - ease(t, a - 0.16, a)) + 0.055 * ease(t, a + 0.10, a + 0.26) * (1 - ease(t, b - 0.14, b))
        r = 1 - ease(t, t0 + 0.02, a - 0.18)
        F_ = V3((0.66, -0.74, -0.10 + 3.0 * up)).normalized()
        n_ = V3((0.02, -0.10 - 2.0 * up, -1.0)).normalized()
        h = need("right")
        h.set((0.30 - 2.6 * up, 0.33 - 2.6 * up, 0.35 - 2.6 * up, 0.40 - 2.6 * up), 0.16)
        h.place(G(V3((0.800, -1.800, 5.302 + up - dip)) - F_ * 0.082 + V3((-0.26, 0.30, 0.02)) * r, F_, n_), L(0.34, -0.44, -0.28), Dv(0.8, -0.6, 0.1), 0.34)
        F(0, (-0.6, 0.9, 6.5), (0.7, -1.7, 5.0), 0.9, 30, PALE), F(1, (0.2, -3.0, 6.4), (0.6, -1.5, 5.0), 0.8, 26, GOLD)
        hero, wide = V3((0.86, -1.8, 5.1)), 1.8
    if w != "leave" and "tower" in st.got:
        st.got["tower"].pack.matrix_world = tr((0.86, -M.HALF + 0.34, M.FL + 0.02))
    if w == "walk":
        k = u / (t1 - t0)                                       # the whole day in one walk: my shadow gets short
        el = math.radians(19 + 30 * ease(k, 0.0, 1.0) ** 1.15)
        (xa, ya), (xb, yb) = way(0.655), way(0.690)
        b_ = math.atan2(xb - xa, yb - ya) + 0.16 - 0.30 * k
        light(4.0, (S(b_) * C(el), C(b_) * C(el), -S(el)), mix((1.0, 0.74, 0.44), (1.0, 0.93, 0.82), k), 0.8, -0.62 - 0.10 * k, (0.80, 0.72, 0.62), (0.20, 0.38, 0.62), (0.70, 0.66, 0.62), 0.012)
        need("hills").set(True, True, 1.2, t), need("fog").set(t, (0.42, 0.46, 0.60), (1.0, 0.92, 0.82), 0.30)
        a = 0.60 + 0.115 * k
        x, y = way(a)
        x2, y2 = way(a + 0.01)
        h_ = math.atan2(x2 - x, -(y2 - y))
        s = 0.0
        for i in range(24):
            (xa, ya), (xb, yb) = way(0.60 + (a - 0.60) * i / 24), way(0.60 + (a - 0.60) * (i + 1) / 24)
            s += math.hypot(xb - xa, yb - ya)
        need("me").set(tr((x, y, M.gz1(x, y) + 0.05)) @ rot(h_, 4, "Z"), s)
        hero, wide = V3((x2, y2, M.gz1(x2, y2))), 2.4
        x3, y3 = way(a + 0.02)
        hero = V3((x3, y3, M.gz1(x3, y3)))
    if w in ("empty", "prints", "twelfth"):
        evening(0.0, e=4.4, d=(0.20, -0.93, -0.22), amb=0.85, exp=-0.08, sun=3.2, at=(-110.0, 900.0), r=20.0, wind=1.0 if w == "empty" else 0.7)
        need("prints").set(w != "empty", w != "empty")
        hero, wide = V3((0.4, RY, 7.0)), 1.6
        if w == "empty":                                        # the prints lie there already, too low to be noticed
            need("prints").set(True, True)
        else:
            d = min(2.6, (cam.z - 6.33) / max(0.2, -(c3 @ V3((0, 0, -1))).z))
            hero, wide = L(0, 0, -d), 2.0
    if w == "stood":
        calm_ = ease(t, T("second") - 0.1, T("second") + 0.6)
        evening(0.0, e=4.4, d=(0.30, -0.90, -0.30), amb=0.95, exp=-0.05, sun=None, wind=0.7 * (1 - calm_))
        need("prints").set(True, True)
        X0 = MX + 0.40
        gz = lambda x, y=RY: M.gz1(x, y) + 0.043    # noqa: E731
        feet = []
        for s, (a, b), lift0 in ((-1, (T("stood") - 0.42, T("stood") + 0.06), 0.16), (1, (T("stood") + 0.24, T("second") + 0.02), 0.0)):
            k = ease(t, a, b)
            x = X0 + s * 0.115 + (MX - X0) * k
            z = gz(x) + 0.085 * S(PI * k) + lift0 * (1 - ease(t, t0 - 0.05, T("size") + 0.05))
            y = RY + 0.004 + 0.05 * S(PI * k)
            feet.append(tr((x, y, z)) @ rot(0.09 * s, 4, "Z") @ rot(0.16 * S(PI * k), 4, "X"))
        need("boots").set(feet[0], feet[1], tr((cam.x, RY + 0.150, 6.30 + 0.80)))
        F(0, (cam.x + 0.5, RY - 0.9, 7.6), (MX, RY - 0.1, 6.4), 0.6, 9, ROSE)
        hero, wide = V3((MX, RY - 0.08, 6.36)), 1.6
    if w == "round":
        q = 0.42 * ease(t, t0 + 1.5, T("light"))
        evening(q, e=3.0, amb=0.75, exp=0.10, sun=2.2 - 1.4 * ease(t, t0, T("fog")), at=(330.0, 900.0), r=20.0, wind=0.0)
        k = 1.0 if t >= T("light") else 0.0
        k = k * (1 - 0.5 * max(0.0, 1 - abs(t - T("light") - 0.12) / 0.05))
        need("tower").set(True, 1.25 * k, False, cam)
        far = (f["cam"].to_3x3() @ V3((0, 0, -1)))
        if far.x < -0.30:                                       # they are there again
            need("they").set(11, 1.0)
            m["theyr"].default_value = 1.6
        k = ease(t, T("light") + 0.95, T("light") + 1.6)
        hero, wide = V3((0, 0, 5.5)).lerp(V3((5.1, RY, 7.6)), k), 1.2 + 4.0 * (1 - k)
    if w == "write":
        desk(0.45)
        bk = need("b12")
        B = tr((*B10, Z_)) @ rot(0.05, 4, "Z")
        bk.set(B, 1.0, "pg_her")
        need("b11").set(tr((-0.36, 1.84, Z_)) @ rot(-0.10, 4, "Z"), 1.0, "pg_mine")
        k = ease(t, t0 + 0.02, T("day12") + 1.05)
        ux = 0.10 + 0.33 * (0.12 * k + 0.88 * (u / max(0.01, T("day12") + 1.05 - t0)) if u < T("day12") + 1.05 - t0 else 1.0)
        m["pg_herk"].default_value = ux
        tip = bk.at(ux, 0.872 + 0.016 * S(23 * t) * (k < 0.999)) + V3((0, 0, 0.0012))
        up = ease(t, T("day12") + 1.10, T("day12") + 1.45)
        tip = tip + V3((0.02, -0.02, 0.03)) * up
        A_ = Dv(0.40, -0.30, 0.86).normalized()                 # the pencil, from its point upwards
        pn = need("pen")
        pn.matrix_world = tr(tip) @ A_.to_track_quat("Z", "Y").to_matrix().to_4x4()
        h = need("hers")
        F_ = Dv(-0.46, 0.62, -0.62).normalized()
        n_ = Dv(-0.62, -0.30, -0.60)
        n_ = (n_ - F_ * n_.dot(F_)).normalized()
        h.set((0.56, 0.62, 0.86, 1.0), 0.52)
        h.place(G(tip + A_ * 0.040 - F_ * 0.128 - n_ * 0.052, F_, n_), L(0.34, -0.46, -0.04), Dv(0.8, -0.6, 0.1), 0.33)
        F(0, (0.05, 1.15, 6.40), (0.25, 1.8, Z_), 0.4, 7, WARM)
        hero, wide = tip, 2.2
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide * 1.5
    d.focus_distance = focus(st, f)


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


def movers(st):
    import bpy
    import mirador as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(right=g["right"].objs(), left=g["left"].objs(), hers=g["hers"].objs(), boots=g["boots"].objs(), binocs=g["binocs"].ob, raven=g["raven"].ob, b9=g["b9"].ob, b10=g["b10"].ob, b11=g["b11"].ob, b12=g["b12"].ob, pack=mesh(g["tower"].pack), pen=mesh(g["pen"]),
                room=g["tower"].inn), ("mi_me", "mi_wp", "mi_wroll", "h_", "l_", "mi_dusk", "mi_star", "mi_fogsea", "mi_glasses", "mi_motes")


STEADY = 45.0
PAIRS = (("right", "b10"), ("right", "b9"), ("right", "left"), ("hers", "b12"), ("b10", "b11"), ("b9", "b10"), ("right", "room"), ("left", "room"), ("binocs", "room"), ("pack", "room"), ("hers", "pen"))
BLACK = []

CAPS = [("a2-0.25", "dark-0.30", 1590), ("b2-0.30", "know1-0.20", 262), ("looking-0.30", "had-0.10", 1590), ("day12-0.30", "day12+1.60", 262)]

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


MIX = [
    # the ridge at sunset, from very far away
    ("wind76", "0", "b1-0.30", 0.24, dict(LOOP, fadein=0.10)), one("raven76", "never-0.92", 2.5, 0.40, 0.04, fade=0.3),
    one("gone76", "gone-1.86", 2.9, 0.50, 0.0, fade=0.3),
    # my tower
    ("wind76", "b1-0.30", "b2-0.30", 0.20, dict(LOOP, start=5.0)), one("ridge76", "b1-0.35", 8.9, 0.40, 0.02, fade=1.4), one("lamp_on", "b1-0.22", 0.9, 0.16),
    # the logbooks
    ("tower76", "b2-0.30", "looking-0.30", 0.17, LOOP), one("book76", "log-0.50", 1.7, 0.42, fade=0.3), one("finger76", "day10-0.10", 1.45, 0.24), one("finger76", "ten-0.20", 1.3, 0.24),
    one("pages76", "lastp-0.35", 1.65, 0.46), one("book76", "him-0.42", 1.75, 0.46, fade=0.3),
    # they are looking at something
    one("wheel76", "looking-0.55", 1.15, 0.30), ("wind76", "looking-0.30", "had-0.10", 0.22, dict(LOOP, start=2.0)),
    # all day
    ("pass_day", "had-0.10", "e1-0.30", 0.13, LOOP), one("pats76", "had+0.62", 1.0, 0.52, 0.05), ("trail76", "e1-0.30", "there-0.30", 0.31, dict(LOOP, fadein=0.05)),
    ("pass_day", "e1-0.30", "there-0.30", 0.14, dict(LOOP, start=3.0)), one("ridge76", "e1-0.30", 4.2, 0.24, 0.02, start=8.64, fade=0.5),
    # nobody
    ("wind76", "there-0.30", "size-0.45", 0.28, dict(LOOP, fadein=0.3, start=1.0)), ("wind76", "size-0.45", "second+0.10", 0.22, dict(LOOP, start=8.0, fade=0.5)),
    one("stand76", "stood+0.02", 2.3, 0.56, 0.05), ("tower76", "second-0.10", "everything-0.30", 0.05, dict(LOOP, lp=600, fadein=0.3)),
    # you can see everything from there
    ("wind76", "everything-0.30", "light", 0.18, dict(LOOP, fadein=0.5, start=4.0)), one("ridge76", "everything-0.10", 7.0, 0.32, 0.02, start=8.64, fade=0.9), one("fog_horn", "fog+0.10", 3.4, 0.09, lp=700, fade=1.0),
    one("light76", "light+0.02", 3.2, 0.40, 0.03, fade=0.6), ("wind76", "light+0.30", "day12-0.30", 0.08, dict(LOOP, lp=700, start=2.0, fadein=0.3)),
    # day one
    ("tower76", "day12-0.30", "day12+1.60", 0.17, dict(LOOP, start=3.0)), one("pencil76", "day12-0.24", 1.4, 0.42, 0.04), ("wind76", "day12+1.60", "end", 0.26, dict(LOOP, start=11.0)),
]
SOUND = dict(drone=[("0", 0.26), ("come", 0.16), ("gone", 0.34), ("b1-0.30", 0.0), ("b2", 0.10), ("day10", 0.22), ("going", 0.34), ("nine", 0.40), ("looking", 0.46), ("had", 0.10), ("there", 0.24), ("more", 0.38), ("size", 0.46),
                    ("everything", 0.04), ("light", 0.50), ("day12", 0.22), ("twelve", 0.44)],
             booms=[("hello+0.62", 0.16), ("size+0.10", 0.24), ("light+0.06", 0.26), ("twelve+0.10", 0.24)], heart=[("newone", "everything-0.30"), ("light+0.90", "day12-0.30")], sting=[])
EP = dict(
    slug="lookout", look="dusk12", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, steady=STEADY, choices=[],
    spoken={},
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="There are eleven people on that ridge.", pre=0.45, post=0.55, marks={"eleven": "eleven", "ridge": "ridge"}),
        dict(id="a2", text="They come at sunset. ... They never move. ... And when it's dark, they're gone.", post=0.70, marks={"come": "come", "never": "never", "dark": "dark", "gone": "gone"}),
        dict(id="b1", text="I'm the fire lookout. ... One summer, one tower, and nobody for twenty miles.", post=0.70, marks={"fire": "fire", "tower": "tower", "nobody": "nobody"}),
        dict(id="b2", text="The man before me left his logbook.", post=0.45, marks={"before": "before", "log": "logbook"}),
        dict(id="k1", voice="log10", text="Day one. There are ten people on that ridge.", post=0.55, marks={"day10": "Day", "ten": "ten"}),
        dict(id="b3", text="Then, on the last page:", post=0.35, marks={"lastp": "last"}),
        dict(id="k2", voice="log10", text="Going up there to say hello.", post=0.75, marks={"going": "Going", "hello": "hello"}),
        dict(id="c1", text="And the one before him?", post=0.45, marks={"him": "him"}),
        dict(id="k3", voice="log9", text="Nine.", post=0.85, marks={"nine": "Nine"}),
        dict(id="d1", gain=1.75, text="I know. ... I know. ... But they're all looking at something. ... And I had to see what it was.", post=0.75, marks={"know1": "know", "know2": "know@2", "looking": "looking", "had": "had"}),
        dict(id="e1", text="It took me all day. ... And there was nobody up there.", post=0.70, marks={"allday": "day", "there": "nobody"}),
        dict(id="e2", gain=1.65, text="Just boot prints. ... Eleven pairs, side by side.", post=0.60, marks={"boot": "boot", "pairs": "Eleven"}),
        dict(id="e3", text="And then one more. ... A new one. ... It was my size.", post=0.80, marks={"more": "more", "newone": "new", "size": "size"}),
        dict(id="f1", text="I only stood in it for a second.", post=0.80, marks={"stood": "stood", "second": "second"}),
        dict(id="f2", text="You can see everything from there. ... The ocean. ... The fog. ... My tower.", post=0.70, marks={"everything": "everything", "ocean": "ocean", "fog": "fog", "mytower": "My"}),
        dict(id="f3", text="And somebody had just turned on the light.", post=2.30, marks={"somebody": "somebody", "light": "light"}),
        dict(id="k4", voice="log12", text="Day one. ... There are twelve people on that ridge.", post=0.10, marks={"day12": "Day", "twelve": "twelve"}),
        dict(id="tip", hold=1.0),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)
